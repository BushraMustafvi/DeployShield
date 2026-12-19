import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

IMAGE = "deployshield/payments:1.1.0"
SAMPLES = 30

PROBE = """
import httpx
import json
import time
import statistics

url = "http://127.0.0.1:8000"

with httpx.Client(timeout=5) as client:
    for attempt in range(30):
        try:
            if client.get(url + "/health").status_code == 200:
                break
        except httpx.HTTPError:
            pass
        time.sleep(1)
    else:
        raise RuntimeError("Service did not become healthy")

    version = client.get(url + "/version").json()["version"]
    results = []

    for i in range(30):
        started = time.perf_counter()
        health = client.get(url + "/health")

        payment = client.post(
            url + "/payments",
            json={
                "order_id": f"benchmark-{i}",
                "amount": "500"
            }
        )

        results.append({
            "health": health.status_code == 200,
            "http": payment.status_code == 201,
            "business": (
                payment.status_code == 201
                and payment.json().get("payment_status") == "success"
            ),
            "latency_ms": (time.perf_counter()-started)*1000
        })

n = len(results)

print(json.dumps({
    "version": version,
    "samples": n,
    "health_success_rate": sum(r["health"] for r in results)/n*100,
    "http_success_rate": sum(r["http"] for r in results)/n*100,
    "business_success_rate": sum(r["business"] for r in results)/n*100,
    "average_probe_latency_ms": round(
        statistics.mean(r["latency_ms"] for r in results), 2
    )
}))
"""

def docker(*args):
    return subprocess.check_output(
        ["docker", *args],
        text=True
    )

results = []

for version in ["v1", "v2", "v3"]:
    name = f"deployshield-benchmark-{version}"

    print(f"===== TESTING {version} =====", flush=True)

    subprocess.run(
        ["docker", "rm", "-f", name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        docker(
            "run", "-d",
            "--name", name,
            "--memory", "192m",
            "--cpus", "0.5",
            IMAGE,
            f"{version}:app",
            "--host", "0.0.0.0",
            "--port", "8000"
        )

        metrics = json.loads(
            docker("exec", name, "python", "-c", PROBE)
        )

        for signal, decision in [
            ("health_success_rate", "infrastructure_decision"),
            ("http_success_rate", "http_only_decision"),
            ("business_success_rate", "business_aware_decision")
        ]:
            metrics[decision] = (
                "PROMOTE" if metrics[signal] == 100
                else "REJECT"
            )

        results.append(metrics)
        print(json.dumps(metrics, indent=2))

    finally:
        docker("rm", "-f", name)

report = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "environment": "Isolated local Docker containers",
    "total_transactions": sum(r["samples"] for r in results),
    "results": results
}

Path("benchmarks/validation-results.json").write_text(
    json.dumps(report, indent=2) + "\n"
)

print("===== BENCHMARK COMPLETE =====")
print(json.dumps(report, indent=2))

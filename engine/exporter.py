import time
import threading
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from decision import evaluate

app = FastAPI(title="DeployShield Metrics Exporter")

lock = threading.Lock()
latest = None
evaluations = 0

def collect():
    global latest, evaluations

    while True:
        try:
            result = evaluate(samples=3)

            with lock:
                latest = result
                evaluations += 1

        except Exception as error:
            print(f"Collection error: {error}", flush=True)

        time.sleep(15)

@app.on_event("startup")
def startup():
    threading.Thread(
        target=collect,
        daemon=True
    ).start()

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/metrics")
def metrics():
    with lock:
        data = latest
        count = evaluations

    lines = [
        "# TYPE deployshield_evaluations_total counter",
        f"deployshield_evaluations_total {count}"
    ]

    if data:
        lines.extend([
            "# TYPE deployshield_business_success_rate gauge",
            'deployshield_business_success_rate{version="stable"} '
            + str(data["stable_success_rate"]),
            'deployshield_business_success_rate{version="canary"} '
            + str(data["canary_success_rate"]),
            "# TYPE deployshield_decision gauge"
        ])

        for decision in ["PROMOTE", "PAUSE", "ROLLBACK"]:
            value = int(data["decision"] == decision)
            lines.append(
                f'deployshield_decision{{action="{decision}"}} {value}'
            )

        lines.append(
            "# TYPE deployshield_transaction_latency_ms gauge"
        )

        for version in ["stable", "canary"]:
            results = data[f"{version}_results"]

            latencies = [
                item["latency_ms"]
                for item in results
                if "latency_ms" in item
            ]

            if latencies:
                average = sum(latencies) / len(latencies)

                lines.append(
                    f'deployshield_transaction_latency_ms'
                    f'{{version="{version}"}} {average:.2f}'
                )

    return PlainTextResponse(
        "\n".join(lines) + "\n",
        media_type="text/plain"
    )

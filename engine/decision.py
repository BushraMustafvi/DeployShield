import httpx
import json
import time
from datetime import datetime, timezone

STABLE_URL = "http://127.0.0.1:18002/orders"
CANARY_URL = "http://127.0.0.1:28002/orders"

PAYLOAD = {
    "product_id": "LAPTOP",
    "quantity": 2
}

def probe(url):
    started = time.perf_counter()

    try:
        response = httpx.post(
            url,
            json=PAYLOAD,
            timeout=15
        )

        body = response.json()

        success = (
            response.status_code == 201
            and body.get("order_status") == "confirmed"
            and bool(body.get("payment_id"))
            and body.get("product_id") == "LAPTOP"
            and body.get("quantity") == 2
            and body.get("amount") == "2000"
        )

        return {
            "success": success,
            "status_code": response.status_code,
            "latency_ms": round(
                (time.perf_counter() - started) * 1000, 2
            ),
            "response": body
        }

    except (httpx.HTTPError, ValueError) as error:
        return {
            "success": False,
            "error": str(error)
        }


def evaluate(samples=3):
    stable = []
    canary = []

    for _ in range(samples):
        stable.append(probe(STABLE_URL))
        canary.append(probe(CANARY_URL))
        time.sleep(1)

    stable_rate = sum(
        x["success"] for x in stable
    ) / samples

    canary_rate = sum(
        x["success"] for x in canary
    ) / samples

    if stable_rate < 1:
        decision = "PAUSE"
        reason = "Stable baseline is unreliable"

    elif canary_rate < 1:
        decision = "ROLLBACK"
        reason = "Candidate business regression suspected"

    else:
        decision = "PROMOTE"
        reason = "Stable and candidate transactions passed"

    return {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "decision": decision,
        "reason": reason,
        "stable_success_rate": stable_rate,
        "canary_success_rate": canary_rate,
        "samples_per_version": samples,
        "stable_results": stable,
        "canary_results": canary
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))

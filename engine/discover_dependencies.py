import json
import httpx
from pathlib import Path

JAEGER = "http://127.0.0.1:16686"

def discover():
    graph = {}

    response = httpx.get(
        f"{JAEGER}/api/traces",
        params={"service": "gateway", "limit": 100},
        timeout=30
    )
    response.raise_for_status()

    traces = response.json()["data"]

    for trace in traces:
        processes = trace["processes"]

        spans = {
            span["spanID"]: span
            for span in trace["spans"]
        }

        for span in spans.values():
            child = processes[
                span["processID"]
            ]["serviceName"]

            graph.setdefault(child, set())

            for ref in span.get("references", []):
                if ref.get("refType") != "CHILD_OF":
                    continue

                parent = spans.get(ref["spanID"])

                if not parent:
                    continue

                parent_service = processes[
                    parent["processID"]
                ]["serviceName"]

                if parent_service != child:
                    graph.setdefault(
                        parent_service, set()
                    ).add(child)

    return {
        "traces_analyzed": len(traces),
        "dependencies": {
            key: sorted(value)
            for key, value in sorted(graph.items())
        }
    }

if __name__ == "__main__":
    result = discover()

    Path("logs").mkdir(exist_ok=True)

    Path("logs/discovered-dependencies.json").write_text(
        json.dumps(result, indent=2)
    )

    print(json.dumps(result, indent=2))

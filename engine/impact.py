import json
import argparse
from discover_dependencies import discover


def analyze_impact(graph, failed_service):
    if failed_service not in graph:
        raise ValueError(
            f"Service not found in discovered graph: {failed_service}"
        )

    affected = {failed_service}

    while True:
        previous = affected.copy()

        for service, dependencies in graph.items():
            if any(dep in affected for dep in dependencies):
                affected.add(service)

        if previous == affected:
            break

    checkout_at_risk = "gateway" in affected

    return {
        "failed_service": failed_service,
        "affected_services": sorted(affected),
        "blast_radius": len(affected),
        "business_transaction": "checkout",
        "business_at_risk": checkout_at_risk,
        "severity": (
            "CRITICAL" if checkout_at_risk else "WARNING"
        )
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--service", default="payments")
    args = parser.parse_args()

    discovered = discover()

    if not discovered["dependencies"]:
        raise SystemExit(
            "No trace dependencies available. Generate transactions first."
        )

    result = analyze_impact(
        discovered["dependencies"],
        args.service
    )

    result["traces_analyzed"] = discovered["traces_analyzed"]
    result["dependency_source"] = "OpenTelemetry/Jaeger"

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

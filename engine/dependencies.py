import json
import sys

DEPENDENCIES = {
    "gateway": ["orders"],
    "orders": ["inventory", "payments"],
    "inventory": [],
    "payments": []
}

def blast_radius(failed_service):
    if failed_service not in DEPENDENCIES:
        raise ValueError("Unknown service")

    affected = {failed_service}

    while True:
        previous = affected.copy()

        for service, dependencies in DEPENDENCIES.items():
            if any(dep in affected for dep in dependencies):
                affected.add(service)

        if previous == affected:
            break

    return {
        "failed_service": failed_service,
        "affected_services": sorted(affected),
        "affected_service_count": len(affected),
        "customer_checkout_at_risk": "gateway" in affected
    }

if __name__ == "__main__":
    service = sys.argv[1] if len(sys.argv) > 1 else "payments"
    print(json.dumps(blast_radius(service), indent=2))

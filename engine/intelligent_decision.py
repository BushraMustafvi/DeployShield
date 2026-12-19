import json

from decision import evaluate
from discover_dependencies import discover
from impact import analyze_impact


def intelligent_evaluate(samples=3):
    result = evaluate(samples=samples)

    result["engine"] = "DeployShield Dependency-Aware Engine"

    try:
        discovered = discover()
        graph = discovered["dependencies"]

        if not graph:
            raise ValueError("No dependency traces available")

        result["dependency_analysis"] = {
            "source": "OpenTelemetry/Jaeger",
            "traces_analyzed": discovered["traces_analyzed"],
            "graph": graph
        }

        result["candidate_change_impact"] = analyze_impact(
            graph, "payments"
        )

        if result["decision"] == "ROLLBACK":
            result["business_risk"] = "CRITICAL"
            result["diagnosis"] = (
                "Candidate regression suspected. "
                "Payment changes can affect checkout."
            )

        elif result["decision"] == "PAUSE":
            result["business_risk"] = "CRITICAL"
            result["diagnosis"] = (
                "Stable baseline unreliable. "
                "Investigate shared dependencies."
            )

        else:
            result["business_risk"] = "LOW"
            result["diagnosis"] = (
                "Stable and candidate business transactions passed."
            )

    except Exception as error:
        result["dependency_analysis"] = {
            "status": "unavailable",
            "error": str(error)
        }

        if result["decision"] == "PROMOTE":
            result["decision"] = "PAUSE"
            result["reason"] = (
                "Promotion blocked because dependency evidence is unavailable"
            )

    return result


if __name__ == "__main__":
    print(json.dumps(intelligent_evaluate(), indent=2))

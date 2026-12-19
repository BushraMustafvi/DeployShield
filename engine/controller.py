import argparse
import json
import subprocess
from pathlib import Path
from intelligent_decision import intelligent_evaluate as evaluate

NAMESPACE = "deployshield"
CONTEXT = "kind-deployshield"
DEPLOYMENT = "payments-canary"

def kubectl(*args):
    return subprocess.check_output(
        ["kubectl", "--context", CONTEXT,
         "-n", NAMESPACE, *args],
        text=True
    )

def rollback():
    patch = {
        "spec": {
            "template": {
                "spec": {
                    "containers": [{
                        "name": "payments-canary",
                        "image": "deployshield/payments:1.1.0",
                        "args": [
                            "main:app",
                            "--host", "0.0.0.0",
                            "--port", "8000"
                        ]
                    }]
                }
            }
        }
    }

    print(kubectl(
        "patch", "deployment", DEPLOYMENT,
        "--type=strategic",
        "-p", json.dumps(patch)
    ))

    print(kubectl(
        "rollout", "status",
        f"deployment/{DEPLOYMENT}",
        "--timeout=120s"
    ))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    result = evaluate()
    result["action_executed"] = False

    if args.apply and result["decision"] == "ROLLBACK":
        rollback()
        result["action_executed"] = True
        result["action"] = "Candidate restored to stable v1"

    elif result["decision"] == "PAUSE":
        result["action"] = "Release held for investigation"

    elif result["decision"] == "PROMOTE":
        result["action"] = "Candidate approved for promotion"

    else:
        result["action"] = "Dry run only"

    Path("logs").mkdir(exist_ok=True)

    with open("logs/deployment-audit.jsonl", "a") as file:
        file.write(json.dumps(result) + "\n")

    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

import os
import decision
from fastapi import FastAPI
from intelligent_decision import intelligent_evaluate

decision.STABLE_URL = os.getenv(
    "STABLE_URL",
    "http://127.0.0.1:38002/orders"
)

decision.CANARY_URL = os.getenv(
    "CANARY_URL",
    "http://127.0.0.1:48002/orders"
)

app = FastAPI(title="DeployShield Release Gate")

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/evaluate")
def evaluate():
    return intelligent_evaluate(samples=3)

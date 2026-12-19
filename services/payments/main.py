
from fastapi import FastAPI
from pydantic import BaseModel, Field
from uuid import uuid4
from decimal import Decimal

app = FastAPI(title="DeployShield Payment Service")

VERSION = "1.0.0"


class PaymentRequest(BaseModel):
    order_id: str = Field(min_length=1)
    amount: Decimal = Field(gt=0, decimal_places=2)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/version")
def version():
    return {"version": VERSION}


@app.post("/payments", status_code=201)
def process_payment(payment: PaymentRequest):
    return {
        "payment_id": str(uuid4()),
        "order_id": payment.order_id,
        "amount": str(payment.amount),
        "payment_status": "success",
        "service_version": VERSION
    }


from telemetry import setup_telemetry
setup_telemetry(app, "payments")

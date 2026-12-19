
import os
import httpx

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from decimal import Decimal
from uuid import uuid4

app = FastAPI(title="DeployShield Order Service")

VERSION = "1.0.0"

PAYMENT_URL = os.getenv(
    "PAYMENT_URL", "http://127.0.0.1:8000"
)

INVENTORY_URL = os.getenv(
    "INVENTORY_URL", "http://127.0.0.1:8001"
)

PRICES = {
    "LAPTOP": Decimal("1000"),
    "PHONE": Decimal("500"),
    "TABLET": Decimal("300")
}


class OrderRequest(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/version")
def version():
    return {"version": VERSION}


@app.post("/orders", status_code=201)
def create_order(order: OrderRequest):

    order_id = str(uuid4())

    if order.product_id not in PRICES:
        raise HTTPException(404, "Unknown product")

    try:
        with httpx.Client(timeout=5.0) as client:

            inventory = client.post(
                f"{INVENTORY_URL}/inventory/check",
                json=order.model_dump()
            )

            inventory.raise_for_status()

            if not inventory.json()["available"]:
                raise HTTPException(
                    409, "Insufficient stock"
                )

            amount = PRICES[order.product_id] * order.quantity

            payment = client.post(
                f"{PAYMENT_URL}/payments",
                json={
                    "order_id": order_id,
                    "amount": str(amount)
                }
            )

            payment.raise_for_status()
            result = payment.json()

            if result.get("payment_status") != "success":
                raise HTTPException(
                    502, "Payment processing failed"
                )

            return {
                "order_id": order_id,
                "product_id": order.product_id,
                "quantity": order.quantity,
                "amount": str(amount),
                "payment_id": result["payment_id"],
                "payment_version": result["service_version"],
                "order_status": "confirmed"
            }

    except httpx.TimeoutException:
        raise HTTPException(504, "Dependency timeout")

    except httpx.RequestError:
        raise HTTPException(503, "Dependency unavailable")

    except httpx.HTTPStatusError:
        raise HTTPException(502, "Dependency returned an error")


from telemetry import setup_telemetry
setup_telemetry(app, "orders")

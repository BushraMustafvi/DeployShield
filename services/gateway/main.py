
import os
import httpx

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="DeployShield API Gateway")

ORDER_URL = os.getenv(
    "ORDER_URL", "http://127.0.0.1:8002"
)


class OrderRequest(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/checkout")
def checkout(order: OrderRequest):

    try:
        response = httpx.post(
            f"{ORDER_URL}/orders",
            json=order.model_dump(),
            timeout=15.0
        )

        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )

    except httpx.TimeoutException:
        raise HTTPException(504, "Order service timeout")

    except httpx.RequestError:
        raise HTTPException(503, "Order service unavailable")


from telemetry import setup_telemetry
setup_telemetry(app, "gateway")

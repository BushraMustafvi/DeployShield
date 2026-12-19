
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="DeployShield Inventory Service")

VERSION = "1.0.0"

PRODUCTS = {
    "LAPTOP": 50,
    "PHONE": 100,
    "TABLET": 75
}


class InventoryRequest(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/version")
def version():
    return {"version": VERSION}


@app.get("/products")
def products():
    return PRODUCTS


@app.post("/inventory/check")
def check_inventory(request: InventoryRequest):

    if request.product_id not in PRODUCTS:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    stock = PRODUCTS[request.product_id]

    return {
        "product_id": request.product_id,
        "requested_quantity": request.quantity,
        "available_stock": stock,
        "available": stock >= request.quantity
    }


from telemetry import setup_telemetry
setup_telemetry(app, "inventory")

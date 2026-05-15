from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Task 10.1 — Custom Exception Handling")

# ---------- Error response model ----------

class ErrorResponse(BaseModel):
    status_code: int
    error: str
    detail: str


# ---------- Custom exceptions ----------

class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id
        self.status_code = 404
        self.detail = f"Item with id={item_id} not found"


class InsufficientStockError(Exception):
    def __init__(self, item_id: int, requested: int, available: int):
        self.item_id = item_id
        self.requested = requested
        self.available = available
        self.status_code = 409
        self.detail = (
            f"Not enough stock for item id={item_id}: "
            f"requested {requested}, available {available}"
        )


# ---------- Exception handlers ----------

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    print(f"[ERROR] ItemNotFoundError: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error="ItemNotFoundError",
            detail=exc.detail,
        ).model_dump(),
    )


@app.exception_handler(InsufficientStockError)
async def insufficient_stock_handler(request: Request, exc: InsufficientStockError):
    print(f"[ERROR] InsufficientStockError: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error="InsufficientStockError",
            detail=exc.detail,
        ).model_dump(),
    )


# ---------- In-memory store ----------

inventory: dict[int, dict] = {
    1: {"name": "Laptop", "stock": 5},
    2: {"name": "Mouse", "stock": 0},
}


# ---------- Endpoints ----------

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in inventory:
        raise ItemNotFoundError(item_id)
    return {"id": item_id, **inventory[item_id]}


@app.post("/items/{item_id}/buy")
def buy_item(item_id: int, quantity: int = 1):
    if item_id not in inventory:
        raise ItemNotFoundError(item_id)
    item = inventory[item_id]
    if item["stock"] < quantity:
        raise InsufficientStockError(item_id, quantity, item["stock"])
    item["stock"] -= quantity
    return {"message": "Purchase successful", "remaining_stock": item["stock"]}

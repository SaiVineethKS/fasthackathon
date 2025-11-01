from fastapi import APIRouter, Depends, HTTPException

router = APIRouter()

@router.post("/orders/")
def create_order():
    return {"msg": "Create order stub"}

@router.get("/orders/{order_id}")
def get_order(order_id: int):
    return {"msg": f"Get order {order_id} stub"}

@router.get("/orders/")
def list_orders():
    return {"msg": "List orders stub"}

@router.put("/orders/{order_id}")
def update_order(order_id: int):
    return {"msg": f"Update order {order_id} stub"}

@router.delete("/orders/{order_id}")
def delete_order(order_id: int):
    return {"msg": f"Delete order {order_id} stub"}

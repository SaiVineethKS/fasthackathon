from fastapi import APIRouter, Depends, HTTPException

router = APIRouter()

@router.post("/products/")
def create_product():
    return {"msg": "Create product stub"}

@router.get("/products/{product_id}")
def get_product(product_id: int):
    return {"msg": f"Get product {product_id} stub"}

@router.get("/products/")
def list_products():
    return {"msg": "List products stub"}

@router.put("/products/{product_id}")
def update_product(product_id: int):
    return {"msg": f"Update product {product_id} stub"}

@router.delete("/products/{product_id}")
def delete_product(product_id: int):
    return {"msg": f"Delete product {product_id} stub"}

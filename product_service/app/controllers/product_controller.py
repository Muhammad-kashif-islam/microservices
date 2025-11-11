from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import os
from pydantic import BaseModel
from app.models.product import Product  # Your separate models file
from tortoise.exceptions import DoesNotExist

product_router = APIRouter(tags=["Products"])


http_bearer = HTTPBearer()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

class ProductIn(BaseModel):
    name: str
    price: float
    description: str | None = None
    quantity: int = 0



@product_router.post("/create")
async def create_product(product: ProductIn):
    p = await Product.create(
        name=product.name,
        price=product.price,
        description=product.description,
        quantity=product.quantity
    )
    return {"id": p.id, "name": p.name, "price": p.price, "description": p.description, "quantity": p.quantity}

@product_router.get("/list")
async def list_products():
    products = await Product.all()
    result = []
    for p in products:
        result.append({
            "id": p.id,
            "name": p.name,
            "price": p.price,
            "description": getattr(p, "description", None),
            "quantity": getattr(p, "quantity", None)
        })
    return result

@product_router.get("/{product_id}")
async def get_product(product_id: int):
    try:
        p = await Product.get(id=product_id)
    except DoesNotExist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return {
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "description": getattr(p, "description", None),
        "quantity": getattr(p, "quantity", None)
    }

@product_router.put("/{product_id}")
async def update_product(product_id: int, product: ProductIn):
    try:
        p = await Product.get(id=product_id)
    except DoesNotExist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    p.name = product.name
    p.price = product.price
    p.description = product.description
    p.quantity = product.quantity
    await p.save()
    return {"message": "Product updated"}

@product_router.delete("/{product_id}")
async def delete_product(product_id: int):
    try:
        p = await Product.get(id=product_id)
    except DoesNotExist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    await p.delete()
    return {"message": "Product deleted"}

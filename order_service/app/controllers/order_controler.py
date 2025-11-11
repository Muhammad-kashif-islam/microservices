from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.models.order import Order, OrderItem
import os
from pydantic import BaseModel
from typing import List


class OrderItemIn(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int

class OrderCreate(BaseModel):
    items: List[OrderItemIn]

class OrderOutItem(OrderItemIn):
    id: int

class OrderOut(BaseModel):
    id: int
    user_phone: str
    total_amount: float
    status: str
    created_at: str
    items: List[OrderOutItem]

order_router = APIRouter(prefix="/orders", tags=["Orders"])
http_bearer = HTTPBearer()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(http_bearer)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    phone = payload.get("sub")
    role = payload.get("role")
    if not phone or not role:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    return {"phone": phone, "role": role}

def require_admin(token_data = Depends(verify_token)):
    if token_data["role"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    return token_data

@order_router.post("/", response_model=dict)
async def place_order(order_data: OrderCreate, token_data=Depends(verify_token)):
    total = sum(item.price * item.quantity for item in order_data.items)
    order = await Order.create(user_phone=token_data["phone"], total_amount=total)
    for item in order_data.items:
        await OrderItem.create(
            order=order,
            product_id=item.product_id,
            product_name=item.product_name,
            quantity=item.quantity,
            price=item.price
        )
    return {"message": "Order placed", "order_id": order.id}

@order_router.get("/", response_model=list[OrderOut])
async def get_user_orders(token_data=Depends(verify_token)):
    orders = await Order.filter(user_phone=token_data["phone"]).prefetch_related("items")
    return [{
        "id": o.id,
        "user_phone": o.user_phone,
        "total_amount": float(o.total_amount),
        "status": o.status,
        "created_at": o.created_at.isoformat(),
        "items": [{
            "id": i.id,
            "product_id": i.product_id,
            "product_name": i.product_name,
            "quantity": i.quantity,
            "price": float(i.price)
        } for i in o.items]
    } for o in orders]

@order_router.get("/all", dependencies=[Depends(require_admin)], response_model=list[OrderOut])
async def get_all_orders():
    orders = await Order.all().prefetch_related("items")
    return [{
        "id": o.id,
        "user_phone": o.user_phone,
        "total_amount": float(o.total_amount),
        "status": o.status,
        "created_at": o.created_at.isoformat(),
        "items": [{
            "id": i.id,
            "product_id": i.product_id,
            "product_name": i.product_name,
            "quantity": i.quantity,
            "price": float(i.price)
        } for i in o.items]
    } for o in orders]

@order_router.put("/{order_id}/status", dependencies=[Depends(require_admin)])
async def update_order_status(order_id: int, status_data: dict):
    order = await Order.get_or_none(id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = status_data.get("status", order.status)
    await order.save()
    return {"message": "Status updated", "status": order.status}

@order_router.delete("/{order_id}", dependencies=[Depends(require_admin)])
async def delete_order(order_id: int):
    order = await Order.get_or_none(id=order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    await OrderItem.filter(order=order).delete()
    await order.delete()
    return {"message": "Order deleted"}

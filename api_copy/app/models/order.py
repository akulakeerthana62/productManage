from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class OrderItem(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)

class ShippingAddress(BaseModel):
    address: str
    city: str
    postal_code: str
    country: str

class OrderCreate(BaseModel):
    items: List[OrderItem]
    shipping_address: ShippingAddress

class OrderResponse(BaseModel):
    id: str
    items: List[dict]
    total: float
    status: OrderStatus
    created_at: datetime
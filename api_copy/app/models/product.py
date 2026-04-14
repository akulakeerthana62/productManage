from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum
 
class ProductStatus(str, Enum):
    ACTIVE = "active"
    DRAFT = "draft"
    ARCHIVED = "archived"
    OUT_OF_STOCK = "out_of_stock"
 
class Category(BaseModel):
    name: str
    slug: str
 
class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    price: float = Field(..., gt=0)
    compare_at_price: Optional[float] = Field(None, gt=0)
    cost: Optional[float] = Field(None, ge=0)
    sku: str = Field(..., min_length=1, max_length=50)
    barcode: Optional[str] = None
    quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=10, ge=0)
    category: str
    tags: List[str] = []
    status: ProductStatus = ProductStatus.DRAFT
    
    @validator('compare_at_price')
    def compare_price_must_be_higher(cls, v, values):
        if v and 'price' in values and v <= values['price']:
            raise ValueError('compare_at_price must be greater than price')
        return v
 
class ProductCreate(ProductBase):
    pass
class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    compare_at_price: Optional[float] = None
    cost: Optional[float] = None
    quantity: Optional[int] = Field(None, ge=0)
    low_stock_threshold: Optional[int] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[ProductStatus] = None
 
class ProductResponse(ProductBase):
    id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    
    profit_margin: Optional[float] = None
    is_low_stock: bool = False

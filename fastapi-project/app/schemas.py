from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Category
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class CategoryOut(CategoryBase):
    id: int
    class Config:
        from_attributes = True

# Chocolate
class ChocolateBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int
    category_id: int

class ChocolateCreate(ChocolateBase):
    pass

class ChocolateOut(ChocolateBase):
    id: int
    class Config:
        from_attributes = True

# Customer
class CustomerBase(BaseModel):
    name: str
    email: str

class CustomerCreate(CustomerBase):
    pass

class CustomerOut(CustomerBase):
    id: int
    class Config:
        from_attributes = True

# Order
class OrderItemBase(BaseModel):
    chocolate_id: int
    quantity: int

class OrderCreate(BaseModel):
    customer_id: int
    items: List[OrderItemBase]

class OrderOut(BaseModel):
    id: int
    customer_id: int
    status: str
    created_at: datetime
    class Config:
        from_attributes = True
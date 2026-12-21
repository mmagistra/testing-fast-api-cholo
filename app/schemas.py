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


# --- Schemas for analytics endpoints ---

class ChocolateStatsOut(BaseModel):
    """Response for /chocolates/avg-price endpoint."""
    average_price: float
    total_chocolates: int
    category_id: Optional[int] = None


class StockStatsOut(BaseModel):
    """Response for /chocolates/total-stock endpoint."""
    total_stock: int


class ChocolateStatsSingleOut(BaseModel):
    """Response for /chocolates/expensive and /chocolates/cheap endpoints."""
    id: int
    name: str
    price: float


class CategoryStatsOut(BaseModel):
    """Response for /categories/{category_id}/stock-value endpoint."""
    category_id: int
    total_stock_value: float
    chocolates_count: int


class OrderTotalOut(BaseModel):
    """Response for /orders/{order_id}/total endpoint."""
    order_id: int
    total_amount: float
    items_count: int


class RevenueStatsOut(BaseModel):
    """Response for /orders/total-revenue endpoint."""
    total_revenue: float
    status_filter: Optional[str] = None


class OrdersByStatusOut(BaseModel):
    """Response for /stats/orders-by-status endpoint."""
    status: str
    count: int


class TopCustomerOut(BaseModel):
    """Response for /customers/top endpoint."""
    customer_id: int
    customer_name: str
    total_spent: float


class PopularChocolateOut(BaseModel):
    """Response for /chocolates/popular endpoint."""
    chocolate_id: int
    chocolate_name: str
    total_quantity_sold: int
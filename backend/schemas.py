from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    token: str
    name: str
    role: str

class ProductBase(BaseModel):
    name: str
    barcode: Optional[str] = None
    category: str = ""
    sell_price: float = 0
    cost_price: float = 0
    stock: int = 0
    min_stock: int = 5

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: int
    stock_status: str = "ok"
    class Config:
        from_attributes = True

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int
    price: float

class SaleCreate(BaseModel):
    customer_id: Optional[int] = None
    items: List[SaleItemCreate]
    discount: float = 0
    payment_method: str = "cash"
    cashier: str = ""

class SaleOut(BaseModel):
    id: int
    customer_id: Optional[int]
    total: float
    discount: float
    payment_method: str
    cashier: str
    created_at: datetime
    class Config:
        from_attributes = True

class CustomerBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerOut(CustomerBase):
    id: int
    tier: str = "Base"
    loyalty_points: int = 0
    total_spent: float = 0
    last_visit: Optional[datetime] = None
    class Config:
        from_attributes = True

class CustomerDetail(CustomerOut):
    recent_sales: List = []

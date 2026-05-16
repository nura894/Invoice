from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime


class CustomerBase(BaseModel):
    name:         str         = Field(..., max_length=100)
    phone:        str         = Field(..., max_length=15)
    email:        EmailStr
    company_name: str         = Field(..., max_length=150)
    gst_number:   Optional[str] = Field(None, max_length=20)
    address:      str
    city:         str         = Field(..., max_length=50)
    state:        str         = Field(..., max_length=50)
    pincode:      Optional[str] = Field(None, max_length=10)

class CustomerCreate(CustomerBase):
    password: str = Field(..., min_length=6)

class CustomerUpdate(BaseModel):
    name:         Optional[str]      = Field(None, max_length=100)
    phone:        Optional[str]      = Field(None, max_length=15)
    email:        Optional[EmailStr] = None
    company_name: Optional[str]      = Field(None, max_length=150)
    gst_number:   Optional[str]      = Field(None, max_length=20)
    address:      Optional[str]      = None
    city:         Optional[str]      = Field(None, max_length=50)
    state:        Optional[str]      = Field(None, max_length=50)
    pincode:      Optional[str]      = Field(None, max_length=10)
    is_active:    Optional[bool]     = None

class CustomerOut(BaseModel):
    id:         int
    name:       str
    is_active:  bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# CATEGORY
# ─────────────────────────────────────────

class CategoryBase(BaseModel):
    name:        str           = Field(..., max_length=100)
    description: Optional[str] = None

class CategoryCreate(CategoryBase):
    pass  # created_by injected from current user in the route

class CategoryUpdate(BaseModel):
    name:        Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None

class CategoryOut(CategoryBase):
    id:         int
    created_by: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# PRODUCT
# ─────────────────────────────────────────

class ProductBase(BaseModel):
    category_id: int
    name:        str           
    description: str
    price:       float        
    unit:        str           
    stock:       float        
    gst_rate:    float         


class ProductCreate(ProductBase):
    pass # created_by injected from current user in the route


class ProductUpdate(BaseModel):
    category_id: Optional[int]   = None
    name:        Optional[str]   = Field(None, max_length=150)
    description: Optional[str]   = None
    price:       Optional[float] = Field(None, gt=0)
    unit:        Optional[str]   = Field(None, max_length=20)
    stock:       Optional[float] = Field(None, ge=0)
    gst_rate:    Optional[float] = Field(None, ge=0, le=100)


class ProductOut(ProductBase):
    id:         int
    image_url:  str
    created_by: int
    category:   CategoryOut

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# ORDER ITEM
# ─────────────────────────────────────────

class OrderItemBase(BaseModel):
    product_id: Optional[int] = None   # nullable (SET NULL on delete)
    quantity:   float         = Field(..., gt=0)
    

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemOut(OrderItemBase):
    id:      int
    product_id: int
    quantity:   float
    price:      float       
    gst_rate:   float         
    total:      float         

    model_config = {"from_attributes": True}



# ORDER

class OrderCreate(BaseModel):
    items: list[OrderItemCreate]

class OrderUpdate(BaseModel):
    status: Optional[str] = Field(None, max_length=20)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        allowed = {"pending", "confirmed", "shipped", "delivered", "cancelled"}
        if v and v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v




class OrderOut(BaseModel):
    id:         int
    customer_id : int
    total : float
    gst_total: float
    grand_total: float
    status:     str
    created_at: datetime
    items:      list[OrderItemOut]
    customer:   CustomerOut

    model_config = {"from_attributes": True}



# INVOICE

class InvoiceOut(BaseModel):
    id:         int
    invoice_no : str
    total: float
    gst_total : float
    grand_total : float
    created_at: datetime
    order_id:      OrderOut
    customer_id:   CustomerOut

    model_config = {"from_attributes": True}



import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    sku: str
    name: str
    category: str
    description: Optional[str] = None
    technical_specifications: Dict[str, Any] = Field(default_factory=dict)
    unit_of_measurement: str = "PCS"
    base_selling_price: Decimal
    currency: str = "INR"
    hsn_code: Optional[str] = None
    tax_rate_percent: Decimal = Decimal("18.00")
    stock_status: str = "in_stock"
    stock_quantity: int = 100
    lead_time_days: int = 7
    is_active: bool = True
    is_demo_data: bool = False


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    sku: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    technical_specifications: Optional[Dict[str, Any]] = None
    unit_of_measurement: Optional[str] = None
    base_selling_price: Optional[Decimal] = None
    currency: Optional[str] = None
    hsn_code: Optional[str] = None
    tax_rate_percent: Optional[Decimal] = None
    stock_status: Optional[str] = None
    stock_quantity: Optional[int] = None
    lead_time_days: Optional[int] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: uuid.UUID
    organization_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

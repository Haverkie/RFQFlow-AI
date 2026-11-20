import uuid
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


from app.schemas.customer import CustomerResponse


class QuotationLineItemCreate(BaseModel):
    product_id: Optional[uuid.UUID] = None
    rfq_line_item_id: Optional[uuid.UUID] = None
    line_number: int = 1
    item_name: str
    description: Optional[str] = None
    specifications: Dict[str, Any] = Field(default_factory=dict)
    hsn_code: Optional[str] = None
    quantity: Decimal = Decimal("1.0")
    unit: str = "PCS"
    unit_price: Decimal
    discount_percent: Decimal = Decimal("0.00")
    tax_rate_percent: Decimal = Decimal("18.00")


class QuotationLineItemResponse(BaseModel):
    id: uuid.UUID
    quotation_id: uuid.UUID
    rfq_line_item_id: Optional[uuid.UUID] = None
    product_id: Optional[uuid.UUID] = None
    line_number: int
    item_name: str
    description: Optional[str] = None
    specifications: Dict[str, Any]
    hsn_code: Optional[str] = None
    quantity: Decimal
    unit: str
    unit_price: Decimal
    discount_percent: Decimal
    line_subtotal: Decimal
    line_discount: Decimal
    taxable_amount: Decimal
    tax_rate_percent: Decimal
    cgst_rate: Decimal
    cgst_amount: Decimal
    sgst_rate: Decimal
    sgst_amount: Decimal
    igst_rate: Decimal
    igst_amount: Decimal
    line_total: Decimal

    class Config:
        from_attributes = True


class QuotationCreate(BaseModel):
    rfq_id: Optional[uuid.UUID] = None
    customer_id: uuid.UUID
    place_of_supply: str = "Maharashtra"
    is_interstate: bool = False
    payment_terms: str = "30 days net"
    delivery_terms: str = "Ex-works warehouse"
    validity_days: int = 30
    shipping_amount: Decimal = Decimal("0.00")
    internal_notes: Optional[str] = None
    customer_notes: Optional[str] = None
    line_items: List[QuotationLineItemCreate] = Field(default_factory=list)


class QuotationUpdate(BaseModel):
    place_of_supply: Optional[str] = None
    is_interstate: Optional[bool] = None
    payment_terms: Optional[str] = None
    delivery_terms: Optional[str] = None
    validity_days: Optional[int] = None
    shipping_amount: Optional[Decimal] = None
    internal_notes: Optional[str] = None
    customer_notes: Optional[str] = None
    line_items: Optional[List[QuotationLineItemCreate]] = None


class QuotationApprovalRequest(BaseModel):
    comments: Optional[str] = None


class QuotationRejectRequest(BaseModel):
    reason: str


class QuotationRevisionResponse(BaseModel):
    id: uuid.UUID
    quotation_id: uuid.UUID
    revision_number: int
    total_amount: Decimal
    change_summary: str
    pdf_path: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QuotationResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    rfq_id: Optional[uuid.UUID] = None
    customer_id: uuid.UUID
    customer: Optional[CustomerResponse] = None
    quotation_number: str
    status: str
    current_revision_number: int
    currency: str
    subtotal_amount: Decimal
    discount_amount: Decimal
    taxable_amount: Decimal
    cgst_amount: Decimal
    sgst_amount: Decimal
    igst_amount: Decimal
    total_tax_amount: Decimal
    shipping_amount: Decimal
    grand_total_amount: Decimal
    place_of_supply: str
    is_interstate: bool
    payment_terms: str
    delivery_terms: str
    validity_days: int
    valid_until_date: Optional[date] = None
    internal_notes: Optional[str] = None
    customer_notes: Optional[str] = None
    approved_by_id: Optional[uuid.UUID] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    line_items: List[QuotationLineItemResponse] = Field(default_factory=list)
    revisions: List[QuotationRevisionResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

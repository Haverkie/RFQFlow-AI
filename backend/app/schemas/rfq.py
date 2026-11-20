import uuid
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class RFQLineItemCreate(BaseModel):
    item_number: int = 1
    requested_product_name: str
    requested_description: Optional[str] = None
    specifications: Dict[str, Any] = Field(default_factory=dict)
    quantity: Decimal = Decimal("1.0")
    unit: str = "PCS"
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    extraction_confidence: Decimal = Decimal("1.00")
    confidence_notes: Optional[str] = None
    source_page_ref: Optional[str] = None


class RFQLineItemUpdate(BaseModel):
    requested_product_name: Optional[str] = None
    requested_description: Optional[str] = None
    specifications: Optional[Dict[str, Any]] = None
    quantity: Optional[Decimal] = None
    unit: Optional[str] = None
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    review_status: Optional[str] = None  # pending, reviewed, edited


class ProductMatchResponse(BaseModel):
    id: uuid.UUID
    rfq_line_item_id: uuid.UUID
    product_id: Optional[uuid.UUID] = None
    match_type: str  # exact_match, possible_equivalent, no_suitable_match, requires_clarification
    confidence_score: Decimal
    compatibility_notes: Optional[str] = None
    missing_specifications: List[str] = Field(default_factory=list)
    suggested_substitute: Optional[str] = None
    is_selected: bool
    is_manually_overridden: bool
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    product_price: Optional[Decimal] = None

    class Config:
        from_attributes = True


class RFQLineItemResponse(BaseModel):
    id: uuid.UUID
    rfq_id: uuid.UUID
    item_number: int
    requested_product_name: str
    requested_description: Optional[str] = None
    specifications: Dict[str, Any]
    quantity: Decimal
    unit: str
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    extraction_confidence: Decimal
    confidence_notes: Optional[str] = None
    source_page_ref: Optional[str] = None
    review_status: str
    matches: List[ProductMatchResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


class RFQDocumentResponse(BaseModel):
    id: uuid.UUID
    rfq_id: uuid.UUID
    file_name: str
    file_size_bytes: int
    mime_type: str
    page_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class RFQCreateManual(BaseModel):
    customer_name: str
    company_name: str
    customer_email: str
    customer_phone: Optional[str] = None
    enquiry_date: Optional[date] = None
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    special_instructions: Optional[str] = None
    line_items: List[RFQLineItemCreate] = Field(default_factory=list)


class RFQCreateEmail(BaseModel):
    email_text: str
    customer_email: Optional[str] = None


class RFQUpdate(BaseModel):
    customer_name: Optional[str] = None
    company_name: Optional[str] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    enquiry_date: Optional[date] = None
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    special_instructions: Optional[str] = None
    status: Optional[str] = None


class RFQResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    customer_id: Optional[uuid.UUID] = None
    rfq_number: str
    customer_name: str
    company_name: str
    customer_email: str
    customer_phone: Optional[str] = None
    enquiry_date: Optional[date] = None
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[date] = None
    special_instructions: Optional[str] = None
    raw_text: Optional[str] = None
    source_channel: str
    status: str
    missing_information: List[str] = Field(default_factory=list)
    extraction_metadata: Dict[str, Any] = Field(default_factory=dict)
    documents: List[RFQDocumentResponse] = Field(default_factory=list)
    line_items: List[RFQLineItemResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

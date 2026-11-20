from typing import Optional, List, Dict, Any
from decimal import Decimal
from pydantic import BaseModel, Field


class ExtractedField(BaseModel):
    value: Optional[str] = None
    confidence: float = 1.0
    source_reference: Optional[str] = None


class ExtractedLineItem(BaseModel):
    item_number: int = 1
    requested_product_name: str
    requested_description: Optional[str] = None
    specifications: Dict[str, Any] = Field(default_factory=dict)
    quantity: float = 1.0
    unit: str = "PCS"
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[str] = None
    confidence: float = 1.0
    confidence_notes: Optional[str] = None
    source_page_ref: Optional[str] = None


class RFQExtractionResult(BaseModel):
    customer_name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    rfq_reference_number: Optional[str] = None
    enquiry_date: Optional[str] = None
    delivery_location: Optional[str] = None
    requested_delivery_date: Optional[str] = None
    special_instructions: Optional[str] = None
    requested_products: List[ExtractedLineItem] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    overall_confidence: float = 1.0


class ProductMatchCandidate(BaseModel):
    product_sku: str
    product_name: str
    match_type: str  # exact_match, possible_equivalent, no_suitable_match, requires_clarification
    confidence_score: float
    compatibility_explanation: str
    missing_specifications: List[str] = Field(default_factory=list)
    suggested_substitute: Optional[str] = None


class ProductMatchingResult(BaseModel):
    line_item_number: int
    matches: List[ProductMatchCandidate] = Field(default_factory=list)


class CustomerEmailDraftRequest(BaseModel):
    quotation_id: Optional[str] = None
    rfq_id: Optional[str] = None
    intent: str = "quotation_delivery"  # quotation_delivery, clarification_request, follow_up


class CustomerEmailDraftResponse(BaseModel):
    subject: str
    body_text: str
    body_html: str


class ContextualChatRequest(BaseModel):
    rfq_id: str
    message: str


class ContextualChatResponse(BaseModel):
    answer: str
    facts_referenced: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)

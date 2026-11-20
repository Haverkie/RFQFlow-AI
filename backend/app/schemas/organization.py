import uuid
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    logo_url: Optional[str] = None
    business_address: Optional[str] = None
    gstin: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    state: Optional[str] = "Maharashtra"
    state_code: Optional[str] = "27"
    default_quotation_terms: Optional[str] = None
    quotation_number_prefix: str = "QT-"
    quotation_next_number: int = 1001
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    logo_url: Optional[str] = None
    business_address: Optional[str] = None
    gstin: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    state: Optional[str] = None
    state_code: Optional[str] = None
    default_quotation_terms: Optional[str] = None
    quotation_number_prefix: Optional[str] = None

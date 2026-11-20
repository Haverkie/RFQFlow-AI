import uuid
from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel


class FollowUpCreate(BaseModel):
    quotation_id: uuid.UUID
    scheduled_date: date
    title: str = "Quotation follow-up"
    notes: Optional[str] = None
    assigned_to_id: Optional[uuid.UUID] = None


class FollowUpUpdate(BaseModel):
    scheduled_date: Optional[date] = None
    title: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None  # pending, completed, overdue, cancelled
    customer_response: Optional[str] = None
    outcome_notes: Optional[str] = None
    assigned_to_id: Optional[uuid.UUID] = None


class FollowUpResponse(BaseModel):
    id: uuid.UUID
    quotation_id: uuid.UUID
    organization_id: uuid.UUID
    assigned_to_id: Optional[uuid.UUID] = None
    scheduled_date: date
    status: str
    title: str
    notes: Optional[str] = None
    customer_response: Optional[str] = None
    outcome_notes: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

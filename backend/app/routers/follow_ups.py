import uuid
from datetime import datetime, timezone, date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.follow_up import FollowUp
from app.models.quotation import Quotation
from app.schemas.follow_up import FollowUpCreate, FollowUpUpdate, FollowUpResponse
from app.dependencies import get_current_user
from app.services.audit_service import AuditService

router = APIRouter(prefix="/follow-ups", tags=["Follow-ups"])


@router.get("", response_model=List[FollowUpResponse])
def list_follow_ups(
    status: Optional[str] = Query(None),
    quotation_id: Optional[uuid.UUID] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FollowUp).filter(FollowUp.organization_id == current_user.organization_id)
    if status:
        query = query.filter(FollowUp.status == status)
    if quotation_id:
        query = query.filter(FollowUp.quotation_id == quotation_id)

    # Automatically check for overdue items
    today = date.today()
    items = query.order_by(FollowUp.scheduled_date.asc()).all()
    for it in items:
        if it.status == "pending" and it.scheduled_date < today:
            it.status = "overdue"
    db.commit()

    return items


@router.post("", response_model=FollowUpResponse, status_code=status.HTTP_201_CREATED)
def create_follow_up(
    data: FollowUpCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == data.quotation_id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    status_val = "overdue" if data.scheduled_date < date.today() else "pending"

    follow_up = FollowUp(
        organization_id=current_user.organization_id,
        quotation_id=data.quotation_id,
        scheduled_date=data.scheduled_date,
        title=data.title,
        notes=data.notes,
        status=status_val,
        assigned_to_id=data.assigned_to_id or current_user.id
    )
    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="create_follow_up",
        entity_type="follow_up",
        entity_id=str(follow_up.id),
        change_summary=f"Scheduled follow-up for Quotation {quote.quotation_number} on {follow_up.scheduled_date}"
    )
    return follow_up


@router.put("/{id}", response_model=FollowUpResponse)
def update_follow_up(
    id: uuid.UUID,
    data: FollowUpUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    follow_up = db.query(FollowUp).filter(
        FollowUp.id == id,
        FollowUp.organization_id == current_user.organization_id
    ).first()
    if not follow_up:
        raise HTTPException(status_code=404, detail="Follow-up not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(follow_up, field, val)

    if data.status == "completed" and not follow_up.completed_at:
        follow_up.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(follow_up)
    return follow_up


@router.post("/{id}/complete", response_model=FollowUpResponse)
def complete_follow_up(
    id: uuid.UUID,
    outcome: Optional[str] = Query(None, description="Outcome notes"),
    quotation_status: Optional[str] = Query(None, description="Optional update to quotation status: accepted, rejected"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    follow_up = db.query(FollowUp).filter(
        FollowUp.id == id,
        FollowUp.organization_id == current_user.organization_id
    ).first()
    if not follow_up:
        raise HTTPException(status_code=404, detail="Follow-up not found")

    follow_up.status = "completed"
    follow_up.completed_at = datetime.now(timezone.utc)
    if outcome:
        follow_up.outcome_notes = outcome

    if quotation_status and quotation_status in ["accepted", "rejected"]:
        quote = follow_up.quotation
        quote.status = quotation_status

    db.commit()
    db.refresh(follow_up)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="complete_follow_up",
        entity_type="follow_up",
        entity_id=str(follow_up.id),
        change_summary=f"Completed follow-up for Quotation {follow_up.quotation.quotation_number}"
    )
    return follow_up

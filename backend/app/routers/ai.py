import uuid
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.rfq import RFQ
from app.models.quotation import Quotation
from app.schemas.ai import (
    CustomerEmailDraftRequest,
    CustomerEmailDraftResponse,
    ContextualChatRequest,
    ContextualChatResponse
)
from app.dependencies import get_current_user
from app.services.gemini_service import GeminiService

router = APIRouter(prefix="/ai", tags=["AI Engine"])


@router.post("/chat", response_model=ContextualChatResponse)
def rfq_contextual_chat(
    data: ContextualChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        rfq_uuid = uuid.UUID(data.rfq_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid RFQ ID")

    rfq = db.query(RFQ).filter(
        RFQ.id == rfq_uuid,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    # Build rich contextual snapshot from real database records
    quotation = db.query(Quotation).filter(
        Quotation.rfq_id == rfq.id,
        Quotation.organization_id == current_user.organization_id
    ).first()

    context: Dict[str, Any] = {
        "rfq_number": rfq.rfq_number,
        "customer_name": rfq.customer_name,
        "company_name": rfq.company_name,
        "customer_email": rfq.customer_email,
        "delivery_location": rfq.delivery_location,
        "missing_information": rfq.missing_information,
        "special_instructions": rfq.special_instructions,
        "line_items": [
            {
                "item_number": l.item_number,
                "requested_product_name": l.requested_product_name,
                "requested_description": l.requested_description,
                "specifications": l.specifications,
                "quantity": float(l.quantity),
                "unit": l.unit,
                "selected_match": next((m.compatibility_notes for m in l.matches if m.is_selected), None)
            }
            for l in rfq.line_items
        ]
    }

    if quotation:
        context["quotation"] = {
            "quotation_number": quotation.quotation_number,
            "status": quotation.status,
            "revision": quotation.current_revision_number,
            "grand_total": float(quotation.grand_total_amount),
            "taxable_amount": float(quotation.taxable_amount),
            "currency": quotation.currency,
            "line_items": [
                {
                    "item_name": ql.item_name,
                    "quantity": float(ql.quantity),
                    "unit_price": float(ql.unit_price),
                    "line_total": float(ql.line_total)
                }
                for ql in quotation.line_items
            ]
        }

    gemini = GeminiService()
    return gemini.answer_contextual_query(context, data.message)


@router.post("/draft-email", response_model=CustomerEmailDraftResponse)
def draft_email_endpoint(
    data: CustomerEmailDraftRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    gemini = GeminiService()

    if data.quotation_id:
        try:
            q_uuid = uuid.UUID(data.quotation_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid quotation ID")

        quote = db.query(Quotation).filter(
            Quotation.id == q_uuid,
            Quotation.organization_id == current_user.organization_id
        ).first()
        if not quote:
            raise HTTPException(status_code=404, detail="Quotation not found")

        return gemini.draft_customer_email(
            customer_name=quote.customer.contact_person or quote.customer.company_name,
            company_name=quote.customer.company_name,
            quotation_number=quote.quotation_number,
            grand_total=f"{quote.grand_total_amount:,.2f}",
            currency=quote.currency,
            valid_until=str(quote.valid_until_date),
            intent=data.intent
        )

    raise HTTPException(status_code=400, detail="Quotation ID required to draft quotation email")

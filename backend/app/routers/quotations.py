import os
import uuid
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.organization import Organization
from app.models.customer import Customer
from app.models.rfq import RFQ, RFQLineItem, ProductMatch
from app.models.product import Product
from app.models.quotation import (
    Quotation,
    QuotationLineItem,
    QuotationRevision,
    Approval,
    EmailDelivery
)
from app.schemas.quotation import (
    QuotationCreate,
    QuotationUpdate,
    QuotationResponse,
    QuotationLineItemCreate,
    QuotationApprovalRequest,
    QuotationRejectRequest,
    QuotationRevisionResponse
)
from app.dependencies import get_current_user, get_current_admin
from app.services.pricing_engine import PricingEngine
from app.services.pdf_service import PDFService
from app.services.email_service import EmailService
from app.services.audit_service import AuditService

router = APIRouter(prefix="/quotations", tags=["Quotations"])


def _generate_quotation_number(db: Session, org: Organization) -> str:
    next_num = org.quotation_next_number
    org.quotation_next_number += 1
    db.flush()
    return f"{org.quotation_number_prefix}{next_num}"


@router.get("", response_model=List[QuotationResponse])
def list_quotations(
    status: Optional[str] = Query(None),
    customer_id: Optional[uuid.UUID] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Quotation).filter(Quotation.organization_id == current_user.organization_id)
    if status:
        query = query.filter(Quotation.status == status)
    if customer_id:
        query = query.filter(Quotation.customer_id == customer_id)
    return query.order_by(Quotation.created_at.desc()).all()


@router.post("", response_model=QuotationResponse, status_code=status.HTTP_201_CREATED)
def create_quotation(
    data: QuotationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org = db.query(Organization).filter(Organization.id == current_user.organization_id).first()
    customer = db.query(Customer).filter(
        Customer.id == data.customer_id,
        Customer.organization_id == current_user.organization_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    quotation_number = _generate_quotation_number(db, org)

    # Determine GST parameters
    is_interstate = (org.state_code != customer.state_code) or data.is_interstate

    # Prepare lines for deterministic pricing calculation
    line_dicts = [item.model_dump() for item in data.line_items]
    calc_result = PricingEngine.calculate_quotation_totals(
        line_items=line_dicts,
        shipping_amount=data.shipping_amount,
        supplier_state_code=org.state_code or "27",
        place_of_supply_state_code=customer.state_code or "27",
        is_interstate_override=is_interstate
    )

    valid_until = datetime.now().date() + timedelta(days=data.validity_days)

    quote = Quotation(
        organization_id=org.id,
        rfq_id=data.rfq_id,
        customer_id=customer.id,
        quotation_number=quotation_number,
        status="draft",
        current_revision_number=1,
        currency="INR",
        subtotal_amount=calc_result["subtotal_amount"],
        discount_amount=calc_result["discount_amount"],
        taxable_amount=calc_result["taxable_amount"],
        cgst_amount=calc_result["cgst_amount"],
        sgst_amount=calc_result["sgst_amount"],
        igst_amount=calc_result["igst_amount"],
        total_tax_amount=calc_result["total_tax_amount"],
        shipping_amount=calc_result["shipping_amount"],
        grand_total_amount=calc_result["grand_total_amount"],
        place_of_supply=data.place_of_supply or customer.state or "Maharashtra",
        is_interstate=calc_result["is_interstate"],
        payment_terms=data.payment_terms,
        delivery_terms=data.delivery_terms,
        validity_days=data.validity_days,
        valid_until_date=valid_until,
        internal_notes=data.internal_notes,
        customer_notes=data.customer_notes or org.default_quotation_terms,
        created_by_id=current_user.id
    )
    db.add(quote)
    db.flush()

    # Save line items
    for idx, c_item in enumerate(calc_result["calculated_line_items"], start=1):
        q_line = QuotationLineItem(
            quotation_id=quote.id,
            product_id=c_item.get("product_id"),
            rfq_line_item_id=c_item.get("rfq_line_item_id"),
            line_number=idx,
            item_name=c_item["item_name"],
            description=c_item.get("description"),
            specifications=c_item.get("specifications", {}),
            hsn_code=c_item.get("hsn_code", "8481"),
            quantity=c_item["quantity"],
            unit=c_item.get("unit", "PCS"),
            unit_price=c_item["unit_price"],
            discount_percent=c_item["discount_percent"],
            line_subtotal=c_item["line_subtotal"],
            line_discount=c_item["line_discount"],
            taxable_amount=c_item["taxable_amount"],
            tax_rate_percent=c_item["tax_rate_percent"],
            cgst_rate=c_item["cgst_rate"],
            cgst_amount=c_item["cgst_amount"],
            sgst_rate=c_item["sgst_rate"],
            sgst_amount=c_item["sgst_amount"],
            igst_rate=c_item["igst_rate"],
            igst_amount=c_item["igst_amount"],
            line_total=c_item["line_total"],
        )
        db.add(q_line)

    # Save initial Revision snapshot
    snapshot = {
        "quotation_number": quote.quotation_number,
        "revision_number": 1,
        "grand_total": str(quote.grand_total_amount),
        "items": [
            {"item_name": l["item_name"], "qty": str(l["quantity"]), "unit_price": str(l["unit_price"])}
            for l in calc_result["calculated_line_items"]
        ]
    }
    revision = QuotationRevision(
        quotation_id=quote.id,
        revision_number=1,
        snapshot_data=snapshot,
        total_amount=quote.grand_total_amount,
        change_summary="Initial quotation draft generated",
        created_by_id=current_user.id
    )
    db.add(revision)

    # If linked to RFQ, update RFQ status
    if data.rfq_id:
        rfq = db.query(RFQ).filter(RFQ.id == data.rfq_id).first()
        if rfq:
            rfq.status = "quoting"

    db.commit()
    db.refresh(quote)

    AuditService.log(
        db,
        organization_id=org.id,
        user_id=current_user.id,
        action="create_quotation",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Created Quotation {quote.quotation_number} totaling ₹{quote.grand_total_amount:,.2f}"
    )
    return quote


@router.post("/from-rfq/{rfq_id}", response_model=QuotationResponse, status_code=status.HTTP_201_CREATED)
def create_quotation_from_rfq(
    rfq_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Convenience endpoint: builds a complete quotation directly from verified RFQ matches.
    """
    rfq = db.query(RFQ).filter(
        RFQ.id == rfq_id,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    customer = rfq.customer
    if not customer:
        customer = db.query(Customer).filter(Customer.organization_id == current_user.organization_id).first()
        if not customer:
            customer = Customer(
                organization_id=current_user.organization_id,
                company_name=rfq.company_name,
                contact_person=rfq.customer_name,
                email=rfq.customer_email,
                phone=rfq.customer_phone
            )
            db.add(customer)
            db.flush()

    line_items_data = []
    for line in rfq.line_items:
        # Check selected match
        selected_match = next((m for m in line.matches if m.is_selected), None)
        product = selected_match.product if (selected_match and selected_match.product) else None

        unit_price = Decimal(str(product.base_selling_price)) if product else Decimal("12500.00")
        hsn = product.hsn_code if product else "8481"
        tax_pct = product.tax_rate_percent if product else Decimal("18.00")

        line_items_data.append(
            QuotationLineItemCreate(
                product_id=product.id if product else None,
                rfq_line_item_id=line.id,
                line_number=line.item_number,
                item_name=product.name if product else line.requested_product_name,
                description=line.requested_description or (product.description if product else None),
                specifications=line.specifications,
                hsn_code=hsn,
                quantity=line.quantity,
                unit=line.unit,
                unit_price=unit_price,
                discount_percent=Decimal("0.00"),
                tax_rate_percent=tax_pct
            )
        )

    quotation_create = QuotationCreate(
        rfq_id=rfq.id,
        customer_id=customer.id,
        place_of_supply=customer.state or "Maharashtra",
        is_interstate=False,
        payment_terms="30 days net",
        delivery_terms="Ex-works warehouse",
        validity_days=30,
        shipping_amount=Decimal("1500.00"),
        customer_notes=rfq.special_instructions,
        line_items=line_items_data
    )
    return create_quotation(quotation_create, db, current_user)


@router.get("/{id}", response_model=QuotationResponse)
def get_quotation(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")
    return quote


@router.put("/{id}", response_model=QuotationResponse)
def update_quotation(
    id: uuid.UUID,
    data: QuotationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    org = quote.organization
    customer = quote.customer

    # If already approved or sent, editing commercial terms triggers a new revision requiring approval!
    is_commercial_revision = quote.status in ["approved", "sent", "accepted"]

    if data.line_items is not None:
        line_dicts = [item.model_dump() for item in data.line_items]
        calc_result = PricingEngine.calculate_quotation_totals(
            line_items=line_dicts,
            shipping_amount=data.shipping_amount if data.shipping_amount is not None else quote.shipping_amount,
            supplier_state_code=org.state_code or "27",
            place_of_supply_state_code=customer.state_code or "27",
            is_interstate_override=data.is_interstate if data.is_interstate is not None else quote.is_interstate
        )

        quote.subtotal_amount = calc_result["subtotal_amount"]
        quote.discount_amount = calc_result["discount_amount"]
        quote.taxable_amount = calc_result["taxable_amount"]
        quote.cgst_amount = calc_result["cgst_amount"]
        quote.sgst_amount = calc_result["sgst_amount"]
        quote.igst_amount = calc_result["igst_amount"]
        quote.total_tax_amount = calc_result["total_tax_amount"]
        quote.shipping_amount = calc_result["shipping_amount"]
        quote.grand_total_amount = calc_result["grand_total_amount"]
        quote.is_interstate = calc_result["is_interstate"]

        # Clear old lines and insert new
        for old_line in quote.line_items:
            db.delete(old_line)
        db.flush()

        for idx, c_item in enumerate(calc_result["calculated_line_items"], start=1):
            q_line = QuotationLineItem(
                quotation_id=quote.id,
                product_id=c_item.get("product_id"),
                rfq_line_item_id=c_item.get("rfq_line_item_id"),
                line_number=idx,
                item_name=c_item["item_name"],
                description=c_item.get("description"),
                specifications=c_item.get("specifications", {}),
                hsn_code=c_item.get("hsn_code", "8481"),
                quantity=c_item["quantity"],
                unit=c_item.get("unit", "PCS"),
                unit_price=c_item["unit_price"],
                discount_percent=c_item["discount_percent"],
                line_subtotal=c_item["line_subtotal"],
                line_discount=c_item["line_discount"],
                taxable_amount=c_item["taxable_amount"],
                tax_rate_percent=c_item["tax_rate_percent"],
                cgst_rate=c_item["cgst_rate"],
                cgst_amount=c_item["cgst_amount"],
                sgst_rate=c_item["sgst_rate"],
                sgst_amount=c_item["sgst_amount"],
                igst_rate=c_item["igst_rate"],
                igst_amount=c_item["igst_amount"],
                line_total=c_item["line_total"],
            )
            db.add(q_line)

    if data.place_of_supply is not None:
        quote.place_of_supply = data.place_of_supply
    if data.payment_terms is not None:
        quote.payment_terms = data.payment_terms
    if data.delivery_terms is not None:
        quote.delivery_terms = data.delivery_terms
    if data.validity_days is not None:
        quote.validity_days = data.validity_days
        quote.valid_until_date = datetime.now().date() + timedelta(days=data.validity_days)
    if data.internal_notes is not None:
        quote.internal_notes = data.internal_notes
    if data.customer_notes is not None:
        quote.customer_notes = data.customer_notes

    if is_commercial_revision:
        quote.current_revision_number += 1
        quote.status = "pending_approval"
        quote.approved_by_id = None
        quote.approved_at = None

        rev = QuotationRevision(
            quotation_id=quote.id,
            revision_number=quote.current_revision_number,
            snapshot_data={"total": str(quote.grand_total_amount)},
            total_amount=quote.grand_total_amount,
            change_summary=f"Commercial terms modified. Revision {quote.current_revision_number} submitted for approval.",
            created_by_id=current_user.id
        )
        db.add(rev)

    db.commit()
    db.refresh(quote)

    AuditService.log(
        db,
        organization_id=quote.organization_id,
        user_id=current_user.id,
        action="update_quotation",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Updated Quotation {quote.quotation_number} (Rev {quote.current_revision_number})"
    )
    return quote


@router.post("/{id}/submit")
def submit_for_approval(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    quote.status = "pending_approval"
    approval_entry = Approval(
        quotation_id=quote.id,
        revision_number=quote.current_revision_number,
        approver_id=current_user.id,
        action="submitted",
        comments="Submitted for managerial approval"
    )
    db.add(approval_entry)
    db.commit()

    AuditService.log(
        db,
        organization_id=quote.organization_id,
        user_id=current_user.id,
        action="submit_approval",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Submitted Quotation {quote.quotation_number} for approval"
    )
    return {"message": "Quotation submitted for approval"}


@router.post("/{id}/approve")
def approve_quotation(
    id: uuid.UUID,
    data: QuotationApprovalRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_admin.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    quote.status = "approved"
    quote.approved_by_id = current_admin.id
    quote.approved_at = datetime.now(timezone.utc)
    quote.rejection_reason = None

    approval_entry = Approval(
        quotation_id=quote.id,
        revision_number=quote.current_revision_number,
        approver_id=current_admin.id,
        action="approved",
        comments=data.comments or "Approved by management"
    )
    db.add(approval_entry)
    db.commit()

    # Automatically pre-generate certified PDF
    PDFService.generate_quotation_pdf(quote, quote.customer, quote.organization)

    AuditService.log(
        db,
        organization_id=quote.organization_id,
        user_id=current_admin.id,
        action="approve_quotation",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Approved Quotation {quote.quotation_number} by {current_admin.full_name}"
    )
    return {"message": "Quotation approved successfully"}


@router.post("/{id}/reject")
def reject_quotation(
    id: uuid.UUID,
    data: QuotationRejectRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_admin.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    quote.status = "rejected"
    quote.rejection_reason = data.reason

    approval_entry = Approval(
        quotation_id=quote.id,
        revision_number=quote.current_revision_number,
        approver_id=current_admin.id,
        action="rejected",
        comments=data.reason
    )
    db.add(approval_entry)
    db.commit()

    AuditService.log(
        db,
        organization_id=quote.organization_id,
        user_id=current_admin.id,
        action="reject_quotation",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Rejected Quotation {quote.quotation_number}: {data.reason}"
    )
    return {"message": "Quotation rejected"}


@router.post("/{id}/generate-pdf")
def generate_pdf_endpoint(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    pdf_path = PDFService.generate_quotation_pdf(quote, quote.customer, quote.organization)
    return {"pdf_path": pdf_path, "filename": os.path.basename(pdf_path)}


@router.get("/{id}/download-pdf")
def download_pdf(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    pdf_path = PDFService.generate_quotation_pdf(quote, quote.customer, quote.organization)
    filename = f"Quotation_{quote.quotation_number}.pdf"
    return FileResponse(
        path=pdf_path,
        filename=filename,
        media_type="application/pdf"
    )


@router.post("/{id}/send-email")
def send_quotation_email(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = db.query(Quotation).filter(
        Quotation.id == id,
        Quotation.organization_id == current_user.organization_id
    ).first()
    if not quote:
        raise HTTPException(status_code=404, detail="Quotation not found")

    customer = quote.customer
    org = quote.organization

    # 1. Generate PDF
    pdf_path = PDFService.generate_quotation_pdf(quote, customer, org)

    # 2. Draft email text
    subject = f"Official Quotation {quote.quotation_number} from {org.name} for {customer.company_name}"
    body_text = (
        f"Dear {customer.contact_person or customer.company_name},\n\n"
        f"Thank you for your business. Please find attached formal quotation {quote.quotation_number} "
        f"amounting to {quote.currency} {quote.grand_total_amount:,.2f}.\n\n"
        f"This quotation is valid until {quote.valid_until_date}.\n\n"
        f"Best regards,\n{org.name} Sales Team"
    )
    body_html = (
        f"<p>Dear {customer.contact_person or customer.company_name},</p>"
        f"<p>Thank you for your business. Please find attached formal quotation <strong>{quote.quotation_number}</strong> "
        f"amounting to <strong>{quote.currency} {quote.grand_total_amount:,.2f}</strong>.</p>"
        f"<p>This quotation is valid until <strong>{quote.valid_until_date}</strong>.</p>"
        f"<p>Best regards,<br><strong>{org.name} Sales Team</strong></p>"
    )

    # 3. Deliver email (Mailpit local SMTP in development)
    result = EmailService.send_quotation_email(
        recipient_email=customer.email,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        pdf_path=pdf_path,
        from_email=org.email,
        from_name=org.name
    )

    # 4. Record email delivery
    delivery = EmailDelivery(
        quotation_id=quote.id,
        organization_id=org.id,
        recipient_email=customer.email,
        recipient_name=customer.contact_person or customer.company_name,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        pdf_attachment_path=pdf_path,
        status="sent" if result["success"] else "failed",
        smtp_response=result["smtp_response"],
        error_message=result["error"],
        sent_by_id=current_user.id,
        sent_at=datetime.now(timezone.utc) if result["success"] else None
    )
    db.add(delivery)

    if result["success"]:
        quote.status = "sent"

    db.commit()

    AuditService.log(
        db,
        organization_id=org.id,
        user_id=current_user.id,
        action="send_quotation_email",
        entity_type="quotation",
        entity_id=str(quote.id),
        change_summary=f"Sent Quotation {quote.quotation_number} to {customer.email} (Status: {delivery.status})"
    )

    return {
        "success": result["success"],
        "status": delivery.status,
        "recipient": customer.email,
        "smtp_response": result["smtp_response"],
        "error": result["error"]
    }

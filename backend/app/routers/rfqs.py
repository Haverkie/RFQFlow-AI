import os
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.customer import Customer
from app.models.rfq import RFQ, RFQDocument, RFQLineItem, ProductMatch
from app.models.product import Product
from app.schemas.rfq import (
    RFQCreateManual,
    RFQCreateEmail,
    RFQUpdate,
    RFQResponse,
    RFQLineItemUpdate,
    ProductMatchResponse
)
from app.dependencies import get_current_user
from app.services.document_parser import DocumentParser
from app.services.gemini_service import GeminiService
from app.services.matching_service import MatchingService
from app.services.audit_service import AuditService
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/rfqs", tags=["RFQs"])


def _generate_rfq_number(db: Session, org_id: uuid.UUID) -> str:
    count = db.query(RFQ).filter(RFQ.organization_id == org_id).count()
    return f"RFQ-{datetime.now().strftime('%Y%m')}-{count + 1:04d}"


def _find_or_create_customer(db: Session, org_id: uuid.UUID, company_name: str, email: str, name: str, phone: Optional[str] = None) -> Customer:
    customer = db.query(Customer).filter(
        Customer.organization_id == org_id,
        (Customer.email == email) | (Customer.company_name.ilike(company_name))
    ).first()
    if not customer:
        customer = Customer(
            organization_id=org_id,
            company_name=company_name or "Unknown Company",
            contact_person=name,
            email=email or f"contact@{company_name.lower().replace(' ', '')}.com",
            phone=phone
        )
        db.add(customer)
        db.flush()
    return customer


@router.get("", response_model=List[RFQResponse])
def list_rfqs(
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(RFQ).filter(RFQ.organization_id == current_user.organization_id)
    if status:
        query = query.filter(RFQ.status == status)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (RFQ.rfq_number.ilike(pattern)) |
            (RFQ.company_name.ilike(pattern)) |
            (RFQ.customer_name.ilike(pattern))
        )
    return query.order_by(RFQ.created_at.desc()).all()


@router.post("", response_model=RFQResponse, status_code=status.HTTP_201_CREATED)
def create_rfq_manual(
    data: RFQCreateManual,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org_id = current_user.organization_id
    customer = _find_or_create_customer(
        db, org_id, data.company_name, data.customer_email, data.customer_name, data.customer_phone
    )

    rfq_number = _generate_rfq_number(db, org_id)

    rfq = RFQ(
        organization_id=org_id,
        customer_id=customer.id,
        rfq_number=rfq_number,
        customer_name=data.customer_name,
        company_name=data.company_name,
        customer_email=data.customer_email,
        customer_phone=data.customer_phone,
        enquiry_date=data.enquiry_date,
        delivery_location=data.delivery_location,
        requested_delivery_date=data.requested_delivery_date,
        special_instructions=data.special_instructions,
        source_channel="manual_form",
        status="new",
        created_by_id=current_user.id
    )
    db.add(rfq)
    db.flush()

    for item in data.line_items:
        line_item = RFQLineItem(
            rfq_id=rfq.id,
            item_number=item.item_number,
            requested_product_name=item.requested_product_name,
            requested_description=item.requested_description,
            specifications=item.specifications,
            quantity=item.quantity,
            unit=item.unit,
            delivery_location=item.delivery_location or data.delivery_location,
            requested_delivery_date=item.requested_delivery_date or data.requested_delivery_date,
            extraction_confidence=item.extraction_confidence,
            confidence_notes=item.confidence_notes or "Manual entry",
            source_page_ref="Manual Entry",
            review_status="reviewed"
        )
        db.add(line_item)

    db.commit()
    db.refresh(rfq)

    # Automatically run product matching
    matcher = MatchingService(db)
    for line in rfq.line_items:
        matcher.match_rfq_line_item(line, org_id)

    rfq.status = "matched"
    db.commit()
    db.refresh(rfq)

    AuditService.log(
        db,
        organization_id=org_id,
        user_id=current_user.id,
        action="create_rfq",
        entity_type="rfq",
        entity_id=str(rfq.id),
        change_summary=f"Created manual RFQ {rfq.rfq_number} for {rfq.company_name}"
    )
    return rfq


@router.post("/email", response_model=RFQResponse, status_code=status.HTTP_201_CREATED)
def create_rfq_from_email(
    data: RFQCreateEmail,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org_id = current_user.organization_id
    gemini = GeminiService()

    # AI Extraction
    extraction = gemini.extract_rfq_data(data.email_text)

    cust_email = data.customer_email or extraction.email or "customer@inquiry.com"
    cust_company = extraction.company_name or "Industrial Client"
    cust_name = extraction.customer_name or "Procurement Manager"

    customer = _find_or_create_customer(
        db, org_id, cust_company, cust_email, cust_name, extraction.phone
    )

    rfq_number = extraction.rfq_reference_number or _generate_rfq_number(db, org_id)

    rfq = RFQ(
        organization_id=org_id,
        customer_id=customer.id,
        rfq_number=rfq_number,
        customer_name=cust_name,
        company_name=cust_company,
        customer_email=cust_email,
        customer_phone=extraction.phone,
        enquiry_date=datetime.now().date(),
        delivery_location=extraction.delivery_location,
        special_instructions=extraction.special_instructions,
        raw_text=data.email_text,
        source_channel="email_text",
        status="extracted",
        missing_information=extraction.missing_information,
        extraction_metadata={
            "overall_confidence": extraction.overall_confidence,
            "model_used": gemini.model_name
        },
        created_by_id=current_user.id
    )
    db.add(rfq)
    db.flush()

    for idx, item in enumerate(extraction.requested_products, start=1):
        line = RFQLineItem(
            rfq_id=rfq.id,
            item_number=item.item_number or idx,
            requested_product_name=item.requested_product_name,
            requested_description=item.requested_description,
            specifications=item.specifications,
            quantity=Decimal(str(item.quantity)),
            unit=item.unit or "PCS",
            delivery_location=item.delivery_location or extraction.delivery_location,
            extraction_confidence=Decimal(str(item.confidence)),
            confidence_notes=item.confidence_notes or "AI Extracted from customer email",
            source_page_ref=item.source_page_ref or "Email Body",
            review_status="pending"
        )
        db.add(line)

    db.commit()
    db.refresh(rfq)

    # Match catalogue products
    matcher = MatchingService(db, gemini)
    for line in rfq.line_items:
        matcher.match_rfq_line_item(line, org_id)

    rfq.status = "matched"
    db.commit()
    db.refresh(rfq)

    AuditService.log(
        db,
        organization_id=org_id,
        user_id=current_user.id,
        action="create_rfq_email",
        entity_type="rfq",
        entity_id=str(rfq.id),
        change_summary=f"Extracted RFQ {rfq.rfq_number} from customer email"
    )
    return rfq


@router.post("/upload", response_model=RFQResponse, status_code=status.HTTP_201_CREATED)
async def upload_rfq_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    org_id = current_user.organization_id
    storage_dir = os.path.abspath(os.path.join(settings.STORAGE_PATH, "rfq_uploads"))
    os.makedirs(storage_dir, exist_ok=True)

    filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(storage_dir, filename)

    contents = await file.read()
    with open(file_path, "wb") as f:
        f.write(contents)

    # Parse PDF using PyMuPDF and handle page count & limits
    try:
        raw_text, page_count, page_images = DocumentParser.parse_pdf(file_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=400, detail=str(e))

    # Gemini extraction
    gemini = GeminiService()
    extraction = gemini.extract_rfq_data(raw_text, page_images)

    cust_email = extraction.email or "procurement@apexindustrial.com"
    cust_company = extraction.company_name or "Apex Industrial Machinery Ltd."
    cust_name = extraction.customer_name or "Rajesh Sharma"

    customer = _find_or_create_customer(
        db, org_id, cust_company, cust_email, cust_name, extraction.phone
    )

    rfq_number = extraction.rfq_reference_number or _generate_rfq_number(db, org_id)

    rfq = RFQ(
        organization_id=org_id,
        customer_id=customer.id,
        rfq_number=rfq_number,
        customer_name=cust_name,
        company_name=cust_company,
        customer_email=cust_email,
        customer_phone=extraction.phone,
        enquiry_date=datetime.now().date(),
        delivery_location=extraction.delivery_location,
        special_instructions=extraction.special_instructions,
        raw_text=raw_text,
        source_channel="pdf_upload",
        status="extracted",
        missing_information=extraction.missing_information,
        extraction_metadata={
            "overall_confidence": extraction.overall_confidence,
            "page_count": page_count,
            "model_used": gemini.model_name
        },
        created_by_id=current_user.id
    )
    db.add(rfq)
    db.flush()

    # Save Document record
    doc_record = RFQDocument(
        rfq_id=rfq.id,
        organization_id=org_id,
        file_name=file.filename,
        file_path=file_path,
        file_size_bytes=len(contents),
        mime_type=file.content_type or "application/pdf",
        page_count=page_count,
        extracted_text=raw_text[:5000]
    )
    db.add(doc_record)

    # Save Line Items
    for idx, item in enumerate(extraction.requested_products, start=1):
        line = RFQLineItem(
            rfq_id=rfq.id,
            item_number=item.item_number or idx,
            requested_product_name=item.requested_product_name,
            requested_description=item.requested_description,
            specifications=item.specifications,
            quantity=Decimal(str(item.quantity)),
            unit=item.unit or "PCS",
            delivery_location=item.delivery_location or extraction.delivery_location,
            extraction_confidence=Decimal(str(item.confidence)),
            confidence_notes=item.confidence_notes or "AI Extracted from PDF document",
            source_page_ref=item.source_page_ref or "Page 1",
            review_status="pending"
        )
        db.add(line)

    db.commit()
    db.refresh(rfq)

    # Auto Match catalogue products
    matcher = MatchingService(db, gemini)
    for line in rfq.line_items:
        matcher.match_rfq_line_item(line, org_id)

    rfq.status = "matched"
    db.commit()
    db.refresh(rfq)

    AuditService.log(
        db,
        organization_id=org_id,
        user_id=current_user.id,
        action="upload_rfq_pdf",
        entity_type="rfq",
        entity_id=str(rfq.id),
        change_summary=f"Processed uploaded RFQ PDF '{file.filename}' -> RFQ {rfq.rfq_number}"
    )
    return rfq


@router.get("/{id}", response_model=RFQResponse)
def get_rfq(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rfq = db.query(RFQ).filter(
        RFQ.id == id,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="RFQ not found")

    return rfq


@router.put("/{id}", response_model=RFQResponse)
def update_rfq(
    id: uuid.UUID,
    data: RFQUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rfq = db.query(RFQ).filter(
        RFQ.id == id,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="RFQ not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(rfq, field, val)

    db.commit()
    db.refresh(rfq)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="update_rfq",
        entity_type="rfq",
        entity_id=str(rfq.id),
        change_summary=f"Updated RFQ {rfq.rfq_number}"
    )
    return rfq


@router.put("/{id}/line-items/{item_id}")
def update_rfq_line_item(
    id: uuid.UUID,
    item_id: uuid.UUID,
    data: RFQLineItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rfq = db.query(RFQ).filter(
        RFQ.id == id,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    line_item = db.query(RFQLineItem).filter(
        RFQLineItem.id == item_id,
        RFQLineItem.rfq_id == id
    ).first()
    if not line_item:
        raise HTTPException(status_code=404, detail="Line item not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(line_item, field, val)
    line_item.review_status = "edited"

    db.commit()
    db.refresh(line_item)
    return {"message": "Line item updated successfully"}


@router.post("/{id}/matches/{match_id}/select")
def select_product_match(
    id: uuid.UUID,
    match_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Selects or manually overrides a product match for an RFQ line item.
    """
    match_record = db.query(ProductMatch).join(RFQLineItem).filter(
        ProductMatch.id == match_id,
        RFQLineItem.rfq_id == id
    ).first()
    if not match_record:
        raise HTTPException(status_code=404, detail="Match not found")

    # Deselect other matches for this line item
    all_line_matches = db.query(ProductMatch).filter(
        ProductMatch.rfq_line_item_id == match_record.rfq_line_item_id
    ).all()
    for m in all_line_matches:
        m.is_selected = (m.id == match_id)
        if m.id == match_id:
            m.is_manually_overridden = True

    db.commit()
    return {"message": "Product match updated successfully"}


@router.post("/{id}/match")
def rematch_rfq_products(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rfq = db.query(RFQ).filter(
        RFQ.id == id,
        RFQ.organization_id == current_user.organization_id
    ).first()
    if not rfq:
        raise HTTPException(status_code=404, detail="RFQ not found")

    matcher = MatchingService(db)
    for line in rfq.line_items:
        matcher.match_rfq_line_item(line, current_user.organization_id)

    rfq.status = "matched"
    db.commit()
    return {"message": "Product matching completed successfully"}

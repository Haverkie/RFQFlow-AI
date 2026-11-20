import uuid
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from sqlalchemy import String, Text, Numeric, Integer, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin


class Quotation(Base, TimestampMixin):
    __tablename__ = "quotations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    rfq_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rfqs.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    quotation_number: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    status: Mapped[str] = mapped_column(
        String(50),
        default="draft",
        nullable=False,
        index=True
    )  # draft, pending_approval, approved, sent, accepted, rejected, expired
    current_revision_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="INR", nullable=False)

    # Deterministic Decimal Financials
    subtotal_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    discount_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    taxable_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    cgst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    sgst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    igst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    total_tax_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    shipping_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    grand_total_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)

    # GST Treatment & Terms
    place_of_supply: Mapped[str] = mapped_column(String(100), default="Maharashtra", nullable=False)
    is_interstate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    payment_terms: Mapped[str] = mapped_column(String(255), default="30 days net", nullable=False)
    delivery_terms: Mapped[str] = mapped_column(String(255), default="Ex-works warehouse", nullable=False)
    validity_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    valid_until_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    internal_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    customer_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Approval state
    approved_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    organization: Mapped["Organization"] = relationship("Organization", back_populates="quotations")
    rfq: Mapped[Optional["RFQ"]] = relationship("RFQ", back_populates="quotations")
    customer: Mapped["Customer"] = relationship("Customer", back_populates="quotations")
    line_items: Mapped[List["QuotationLineItem"]] = relationship(
        "QuotationLineItem",
        back_populates="quotation",
        cascade="all, delete-orphan",
        order_by="QuotationLineItem.line_number"
    )
    revisions: Mapped[List["QuotationRevision"]] = relationship(
        "QuotationRevision",
        back_populates="quotation",
        cascade="all, delete-orphan",
        order_by="QuotationRevision.revision_number"
    )
    approvals: Mapped[List["Approval"]] = relationship("Approval", back_populates="quotation", cascade="all, delete-orphan")
    email_deliveries: Mapped[List["EmailDelivery"]] = relationship("EmailDelivery", back_populates="quotation", cascade="all, delete-orphan")
    follow_ups: Mapped[List["FollowUp"]] = relationship("FollowUp", back_populates="quotation", cascade="all, delete-orphan")


class QuotationRevision(Base, TimestampMixin):
    __tablename__ = "quotation_revisions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    quotation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("quotations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot_data: Mapped[Dict[str, Any]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        nullable=False
    )
    total_amount: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    change_summary: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    created_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    quotation: Mapped["Quotation"] = relationship("Quotation", back_populates="revisions")


class QuotationLineItem(Base, TimestampMixin):
    __tablename__ = "quotation_line_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    quotation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("quotations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    rfq_line_item_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rfq_line_items.id", ondelete="SET NULL"),
        nullable=True
    )
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True
    )
    line_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    item_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    specifications: Mapped[Dict[str, Any]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        default=dict,
        nullable=False
    )
    hsn_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Line Item Money Breakdown
    quantity: Mapped[float] = mapped_column(Numeric(12, 3), default=1.0, nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS", nullable=False)
    unit_price: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    discount_percent: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00, nullable=False)
    
    line_subtotal: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    line_discount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    taxable_amount: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    
    tax_rate_percent: Mapped[float] = mapped_column(Numeric(5, 2), default=18.00, nullable=False)
    cgst_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00, nullable=False)
    cgst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    sgst_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00, nullable=False)
    sgst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    igst_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00, nullable=False)
    igst_amount: Mapped[float] = mapped_column(Numeric(14, 2), default=0.00, nullable=False)
    line_total: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)

    quotation: Mapped["Quotation"] = relationship("Quotation", back_populates="line_items")
    product: Mapped[Optional["Product"]] = relationship("Product")


class Approval(Base, TimestampMixin):
    __tablename__ = "approvals"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    quotation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("quotations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False)
    approver_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # submitted, approved, rejected, revision_requested
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    quotation: Mapped["Quotation"] = relationship("Quotation", back_populates="approvals")
    approver: Mapped["User"] = relationship("User")


class EmailDelivery(Base, TimestampMixin):
    __tablename__ = "email_deliveries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    quotation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("quotations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    recipient_email: Mapped[str] = mapped_column(String(255), nullable=False)
    recipient_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    body_text: Mapped[str] = mapped_column(Text, nullable=False)
    body_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    pdf_attachment_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)  # pending, sent, failed, simulated
    smtp_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    sent_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    quotation: Mapped["Quotation"] = relationship("Quotation", back_populates="email_deliveries")

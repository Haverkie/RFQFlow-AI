import uuid
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from sqlalchemy import String, Text, Numeric, Integer, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin


class RFQ(Base, TimestampMixin):
    __tablename__ = "rfqs"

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
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    rfq_number: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_email: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    enquiry_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    delivery_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    requested_delivery_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    special_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_channel: Mapped[str] = mapped_column(String(50), default="manual_form", nullable=False)  # pdf_upload, email_text, manual_form
    status: Mapped[str] = mapped_column(String(50), default="new", nullable=False)  # new, extracting, extracted, matching, matched, quoting, quoted, closed
    
    # Missing info & AI extraction metadata
    missing_information: Mapped[List[str]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        default=list,
        nullable=False
    )
    extraction_metadata: Mapped[Dict[str, Any]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        default=dict,
        nullable=False
    )

    created_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    organization: Mapped["Organization"] = relationship("Organization", back_populates="rfqs")
    customer: Mapped[Optional["Customer"]] = relationship("Customer", back_populates="rfqs")
    documents: Mapped[List["RFQDocument"]] = relationship("RFQDocument", back_populates="rfq", cascade="all, delete-orphan")
    line_items: Mapped[List["RFQLineItem"]] = relationship("RFQLineItem", back_populates="rfq", cascade="all, delete-orphan", order_by="RFQLineItem.item_number")
    quotations: Mapped[List["Quotation"]] = relationship("Quotation", back_populates="rfq")


class RFQDocument(Base, TimestampMixin):
    __tablename__ = "rfq_documents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    rfq_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rfqs.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), default="application/pdf", nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    rfq: Mapped["RFQ"] = relationship("RFQ", back_populates="documents")


class RFQLineItem(Base, TimestampMixin):
    __tablename__ = "rfq_line_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    rfq_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rfqs.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    item_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    requested_product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    requested_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    specifications: Mapped[Dict[str, Any]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        default=dict,
        nullable=False
    )
    quantity: Mapped[float] = mapped_column(Numeric(12, 3), default=1.0, nullable=False)
    unit: Mapped[str] = mapped_column(String(20), default="PCS", nullable=False)
    delivery_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    requested_delivery_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    
    # Extraction Confidence & Auditability
    extraction_confidence: Mapped[float] = mapped_column(Numeric(4, 2), default=1.0, nullable=False)
    confidence_notes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_page_ref: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    review_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)  # pending, reviewed, edited

    rfq: Mapped["RFQ"] = relationship("RFQ", back_populates="line_items")
    matches: Mapped[List["ProductMatch"]] = relationship("ProductMatch", back_populates="rfq_line_item", cascade="all, delete-orphan")


class ProductMatch(Base, TimestampMixin):
    __tablename__ = "product_matches"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    rfq_line_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rfq_line_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    match_type: Mapped[str] = mapped_column(String(50), default="no_suitable_match", nullable=False)  # exact_match, possible_equivalent, no_suitable_match, requires_clarification
    confidence_score: Mapped[float] = mapped_column(Numeric(4, 2), default=0.0, nullable=False)
    compatibility_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    missing_specifications: Mapped[List[str]] = mapped_column(
        JSONB().with_variant(JSON, "sqlite"),
        default=list,
        nullable=False
    )
    suggested_substitute: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_selected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_manually_overridden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    rfq_line_item: Mapped["RFQLineItem"] = relationship("RFQLineItem", back_populates="matches")
    product: Mapped[Optional["Product"]] = relationship("Product")

    @property
    def product_sku(self) -> Optional[str]:
        return self.product.sku if self.product else None

    @property
    def product_name(self) -> Optional[str]:
        return self.product.name if self.product else None

    @property
    def product_price(self) -> Optional[float]:
        return float(self.product.base_selling_price) if self.product else None

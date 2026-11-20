import uuid
from typing import List, Optional
from sqlalchemy import String, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    business_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    gstin: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), default="Maharashtra")
    state_code: Mapped[Optional[str]] = mapped_column(String(10), default="27")

    default_quotation_terms: Mapped[Optional[str]] = mapped_column(
        Text,
        default="1. Validity: 30 days from quotation date.\n2. Payment: 30 days net.\n3. Taxes: GST as applicable.\n4. Delivery: Ex-works warehouse.",
        nullable=True
    )
    quotation_number_prefix: Mapped[str] = mapped_column(String(20), default="QT-", nullable=False)
    quotation_next_number: Mapped[int] = mapped_column(Integer, default=1001, nullable=False)

    users: Mapped[List["User"]] = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    customers: Mapped[List["Customer"]] = relationship("Customer", back_populates="organization", cascade="all, delete-orphan")
    products: Mapped[List["Product"]] = relationship("Product", back_populates="organization", cascade="all, delete-orphan")
    rfqs: Mapped[List["RFQ"]] = relationship("RFQ", back_populates="organization", cascade="all, delete-orphan")
    quotations: Mapped[List["Quotation"]] = relationship("Quotation", back_populates="organization", cascade="all, delete-orphan")

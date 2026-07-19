from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CompanyIdentity(Base):
    """
    Company Identity / Official Profile - Full Identity Implementation
    Separated from Organization to maintain clear domain boundaries
    """
    __tablename__ = "company_identities"
    __table_args__ = (UniqueConstraint("organization_id", name="uq_company_identities_organization_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True, unique=True)
    
    # Basic Identity Information
    commercial_register_no: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    tax_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    
    # Official Address
    address_line1: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address_line2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Contact Information
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fax: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Branding and Document Identity
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    primary_color: Mapped[str | None] = mapped_column(String(7), nullable=True)  # Hex color
    secondary_color: Mapped[str | None] = mapped_column(String(7), nullable=True)  # Hex color
    
    # Official Signatories
    authorized_signatory_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    authorized_signatory_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    authorized_signatory_signature_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Official Stamp/Seal
    official_seal_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Legal and Compliance
    legal_form: Mapped[str | None] = mapped_column(String(100), nullable=True)
    industry_sector: Mapped[str | None] = mapped_column(String(100), nullable=True)
    establishment_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Additional Notes
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Status and Timestamps
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    organization = relationship("Organization", back_populates="identity")


# Add the back-reference to Organization model
# This should be added to organization.py models
# identity = relationship("CompanyIdentity", back_populates="organization", uselist=False)

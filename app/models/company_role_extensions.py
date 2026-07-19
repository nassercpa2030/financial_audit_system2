from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CompanyRoleExtension(Base):
    """
    Company-specific extensions for static core roles.
    This model is aligned to the persisted PostgreSQL schema created by migrations.
    """

    __tablename__ = "company_role_extensions"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "base_role_id",
            "extension_code",
            name="uq_company_role_extensions_org_role_code",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    base_role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False, index=True)

    extension_code: Mapped[str] = mapped_column(String(100), nullable=False)
    extension_name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    extension_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    extension_level: Mapped[str] = mapped_column(String(50), nullable=False)
    custom_permissions: Mapped[str | None] = mapped_column(Text, nullable=True)
    access_scope: Mapped[str | None] = mapped_column(String(100), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_default_extension: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship("Organization")
    base_role = relationship("Role", back_populates="company_extensions")
    created_by = relationship("User", foreign_keys=[created_by_user_id])


class UserCompanyRoleExtension(Base):
    """
    Link between users and company-specific role extensions.
    This model is aligned to the persisted PostgreSQL schema created by migrations.
    """

    __tablename__ = "user_company_role_extensions"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "company_role_extension_id",
            name="uq_user_company_role_extensions_user_extension",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    company_role_extension_id: Mapped[int] = mapped_column(
        ForeignKey("company_role_extensions.id"), nullable=False, index=True
    )
    assigned_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    assigned_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user = relationship("User", foreign_keys=[user_id])
    company_role_extension = relationship("CompanyRoleExtension")
    assigned_by = relationship("User", foreign_keys=[assigned_by_user_id])

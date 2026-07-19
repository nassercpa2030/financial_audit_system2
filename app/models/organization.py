from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Organization(Base):
    __tablename__ = "organizations"
    __table_args__ = (UniqueConstraint("code", name="uq_organizations_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    users = relationship("User", back_populates="organization")
    teams = relationship("AuditTeam", back_populates="organization")
    clients = relationship("Client", back_populates="organization")
    files = relationship("EngagementFile", back_populates="organization")
    subscriptions = relationship("OrganizationSubscription", back_populates="organization", cascade="all, delete-orphan")
    identity = relationship("CompanyIdentity", back_populates="organization", uselist=False, cascade="all, delete-orphan")


class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    __table_args__ = (UniqueConstraint("code", name="uq_subscription_plans_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    name_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Package Features and Limits
    max_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_active_files: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_storage_gb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Billing Information (Annual with Monthly Option)
    annual_price: Mapped[int | None] = mapped_column(Integer, nullable=True)  # in cents/units
    monthly_price: Mapped[int | None] = mapped_column(Integer, nullable=True)  # in cents/units
    billing_cycle: Mapped[str] = mapped_column(String(20), nullable=False, default="annual")  # annual, monthly
    
    # Package Features (JSON for flexibility but limited scope)
    features: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string of features
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)  # Visible to organizations
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    subscriptions = relationship("OrganizationSubscription", back_populates="plan")


class OrganizationSubscription(Base):
    __tablename__ = "organization_subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    plan_id: Mapped[int | None] = mapped_column(ForeignKey("subscription_plans.id"), nullable=True, index=True)
    
    # Subscription Status and Dates
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="trial")  # trial, active, suspended, cancelled, expired
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    
    # Billing Information (Annual with Monthly Option)
    billing_cycle: Mapped[str] = mapped_column(String(20), nullable=False, default="annual")  # annual, monthly
    price: Mapped[int | None] = mapped_column(Integer, nullable=True)  # in cents/units
    
    # Payment Status and Foundation
    payment_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # pending, paid, overdue, failed
    last_payment_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_payment_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    payment_method: Mapped[str | None] = mapped_column(String(50), nullable=True)  # bank_transfer, credit_card, etc.
    
    # Usage Tracking
    current_users: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_active_files: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_storage_gb: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Entitlement Logic
    is_entitled_to_service: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)  # Based on payment_status
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship("Organization", back_populates="subscriptions")
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CodePrefixRegistry(Base):
    __tablename__ = 'code_prefix_registry'
    __table_args__ = (
        UniqueConstraint('entity_name', name='uq_code_prefix_registry_entity_name'),
        UniqueConstraint('prefix', name='uq_code_prefix_registry_prefix'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_key: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    entity_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    prefix: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class TechnicalChangeLog(Base):
    __tablename__ = 'technical_change_logs'
    __table_args__ = (UniqueConstraint('public_code', name='uq_technical_change_logs_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    entity_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    entity_public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    action_key: Mapped[str] = mapped_column(String(50), nullable=False, default='update')
    field_name: Mapped[str] = mapped_column(String(100), nullable=False)
    old_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_by_label: Mapped[str | None] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditEvent(Base):
    __tablename__ = 'audit_events'
    __table_args__ = (UniqueConstraint('public_code', name='uq_audit_events_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'), nullable=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    engagement_file_id: Mapped[int | None] = mapped_column(ForeignKey('engagement_files.id'), nullable=True, index=True)
    file_public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    area_key: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    action_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    summary: Mapped[str] = mapped_column(String(255), nullable=False)
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    request_method: Mapped[str | None] = mapped_column(String(10), nullable=True)
    request_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, index=True)

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TrialBalanceVersion(Base):
    __tablename__ = "trial_balance_versions"
    __table_args__ = (UniqueConstraint('public_code', name='uq_trial_balance_versions_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    file_id: Mapped[int] = mapped_column(ForeignKey('engagement_files.id'), nullable=False, index=True)
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'), nullable=True, index=True)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    original_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    stored_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    uploaded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    selected_sheet: Mapped[str | None] = mapped_column(String(255), nullable=True)
    header_row_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mapping_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    row_decisions_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    account_tabs_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    manual_rows_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    auto_tab_matches_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    carry_forward_source_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    carry_forward_source_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    storage_mode: Mapped[str | None] = mapped_column(String(50), nullable=True, default="live")
    archived_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    engagement_file = relationship('EngagementFile', back_populates='trial_balance_versions')
    organization = relationship('Organization')

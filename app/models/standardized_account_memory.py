from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class StandardizedAccountMemory(Base):
    __tablename__ = "standardized_account_memories"
    __table_args__ = (UniqueConstraint("public_code", name="uq_standardized_account_memory_public_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    client_id: Mapped[int | None] = mapped_column(ForeignKey("clients.id"), nullable=True, index=True)
    file_id: Mapped[int | None] = mapped_column(ForeignKey("engagement_files.id"), nullable=True, index=True)
    trial_balance_version_id: Mapped[int | None] = mapped_column(ForeignKey("trial_balance_versions.id"), nullable=True, index=True)
    source_json_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    account_name_sample: Mapped[str | None] = mapped_column(String(255), nullable=True)
    account_code_sample: Mapped[str | None] = mapped_column(String(100), nullable=True)
    normalized_account_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    statement_tab: Mapped[str] = mapped_column(String(100), nullable=False, default="غير مبوب")
    main_tab: Mapped[str] = mapped_column(String(100), nullable=False)
    sub_tab: Mapped[str] = mapped_column(String(100), nullable=False)
    detail_tab: Mapped[str] = mapped_column(String(100), nullable=False, default="غير محدد")
    classification_path_id: Mapped[int | None] = mapped_column(ForeignKey("classification_paths.id"), nullable=True, index=True)
    is_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    usage_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    accepted_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    corrected_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    row_snapshot_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    client = relationship("Client")
    engagement_file = relationship("EngagementFile")
    trial_balance_version = relationship("TrialBalanceVersion")
    classification_path = relationship("ClassificationPath")

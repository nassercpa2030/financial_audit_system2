from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ClassificationPath(Base):
    __tablename__ = 'classification_paths'
    __table_args__ = (
        UniqueConstraint('statement_name', 'main_tab', 'sub_tab', 'detail_tab', name='uq_classification_paths_path'),
        UniqueConstraint('public_code', name='uq_classification_paths_public_code'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    statement_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    main_tab: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    sub_tab: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    detail_tab: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    display_main_tab_ar: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_sub_tab_ar: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_detail_tab_ar: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_main_tab_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_sub_tab_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    display_detail_tab_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    standard_code_override: Mapped[str | None] = mapped_column(String(30), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

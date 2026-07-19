from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClassificationMemory(Base):
    __tablename__ = "classification_memories"
    __table_args__ = (UniqueConstraint('public_code', name='uq_classification_memory_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    normalized_account_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    classification_path_id: Mapped[int | None] = mapped_column(ForeignKey('classification_paths.id'), nullable=True, index=True)
    account_name_sample: Mapped[str | None] = mapped_column(String(255), nullable=True)
    main_tab: Mapped[str] = mapped_column(String(100), nullable=False)
    sub_tab: Mapped[str] = mapped_column(String(100), nullable=False)
    detail_tab: Mapped[str] = mapped_column(String(100), nullable=False, default='غير محدد')
    client_id: Mapped[int | None] = mapped_column(ForeignKey('clients.id'), nullable=True, index=True)
    usage_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    accepted_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    corrected_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    client = relationship('Client')
    classification_path = relationship('ClassificationPath')

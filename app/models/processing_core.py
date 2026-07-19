from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class FileImport(Base):
    """
    File Import - File-based Import Implementation
    Implements the decision: File-based Import
    """
    __tablename__ = "file_imports"
    __table_args__ = (UniqueConstraint('file_id', name='uq_file_imports_file_id'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True, unique=True)
    
    # Import Information
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)  # excel, csv
    
    # Import Processing
    sheet_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    header_row_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Import Status
    import_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # pending, processing, completed, failed
    processing_started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    processing_completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Import Results
    total_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    processed_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_rows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Error Information
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with detailed errors
    
    # User Context
    uploaded_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="file_import")
    uploaded_by_user = relationship("User", foreign_keys=[uploaded_by_user_id])
    validation_results = relationship("ImportValidation", back_populates="file_import", cascade="all, delete-orphan")


class ImportValidation(Base):
    """
    Import Validation - Validation Gates Implementation
    """
    __tablename__ = "import_validations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_import_id: Mapped[int] = mapped_column(ForeignKey("file_imports.id"), nullable=False, index=True)
    
    # Validation Information
    validation_type: Mapped[str] = mapped_column(String(50), nullable=False)  # structure, data, format
    validation_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # pending, passed, failed, warning
    
    # Validation Rules
    rule_code: Mapped[str] = mapped_column(String(100), nullable=False)
    rule_description: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Validation Results
    validation_result: Mapped[str] = mapped_column(String(50), nullable=False)  # pass, fail, warning
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Affected Data
    affected_row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    affected_rows: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with row indices
    
    # Timestamps
    validated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    file_import = relationship("FileImport", back_populates="validation_results")


class PriorYearLink(Base):
    """
    Prior Year Link - Prior Year Linking Implementation
    """
    __tablename__ = "prior_year_links"
    __table_args__ = (UniqueConstraint('current_file_id', 'prior_file_id', name='uq_prior_year_links_current_prior'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    current_file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    prior_file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    
    # Link Information
    linkage_type: Mapped[str] = mapped_column(String(50), nullable=False, default="comparative")  # comparative, carry_forward
    linkage_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # pending, linked, failed
    
    # Link Configuration
    account_mapping_method: Mapped[str] = mapped_column(String(50), nullable=False, default="code")  # code, name, manual
    mapping_confidence: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 0-100 percentage
    
    # Link Results
    linked_accounts_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_accounts_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # User Context
    linked_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    linked_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    current_file = relationship("EngagementFile", foreign_keys=[current_file_id])
    prior_file = relationship("EngagementFile", foreign_keys=[prior_file_id])
    linked_by_user = relationship("User", foreign_keys=[linked_by_user_id])


class ClassificationMapping(Base):
    """
    Classification Mapping - Rule-based Classification Implementation
    Implements the decision: Rule-based Classification
    """
    __tablename__ = "classification_mappings"
    __table_args__ = (UniqueConstraint('file_id', 'account_code', name='uq_classification_mappings_file_account'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    
    # Account Information
    account_code: Mapped[str] = mapped_column(String(50), nullable=False)
    account_name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Classification Information
    classification_path: Mapped[str] = mapped_column(String(500), nullable=False)  # Dot-separated path
    classification_level: Mapped[str] = mapped_column(String(50), nullable=False)  # main, sub, detail
    
    # Classification Method
    classification_method: Mapped[str] = mapped_column(String(50), nullable=False, default="rule")  # rule, manual, override
    confidence_score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 0-100 percentage
    
    # Rule Applied (if rule-based)
    rule_applied: Mapped[str | None] = mapped_column(String(100), nullable=True)
    rule_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Override Information
    is_override: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    original_classification: Mapped[str | None] = mapped_column(String(500), nullable=True)
    override_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # User Context
    classified_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    override_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    
    # Timestamps
    classified_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    overridden_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="classification_mappings")
    classified_by_user = relationship("User", foreign_keys=[classified_by_user_id])
    override_by_user = relationship("User", foreign_keys=[override_by_user_id])


class ProcessingReadiness(Base):
    """
    Processing Readiness - Processing Readiness Markers Implementation
    """
    __tablename__ = "processing_readiness"
    __table_args__ = (UniqueConstraint('file_id', name='uq_processing_readiness_file_id'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True, unique=True)
    
    # Readiness Status
    overall_readiness: Mapped[str] = mapped_column(String(50), nullable=False, default="not_ready")  # not_ready, ready, warning
    
    # Component Readiness
    import_ready: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    validation_ready: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    classification_ready: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    prior_year_ready: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)  # Optional
    
    # Readiness Issues
    blocking_issues: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with issues
    warning_issues: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with warnings
    
    # Metrics
    total_accounts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    classified_accounts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    validation_errors: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # User Context
    assessed_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    assessed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    ready_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="processing_readiness")
    assessed_by_user = relationship("User", foreign_keys=[assessed_by_user_id])

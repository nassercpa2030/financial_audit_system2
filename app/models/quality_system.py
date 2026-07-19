from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class QualityCycle(Base):
    """
    Quality Cycle - Separate Tables Implementation
    Implements the decision: Separate Tables for Quality Cycle
    """
    __tablename__ = "quality_cycles"
    __table_args__ = (UniqueConstraint('file_id', 'cycle_number', name='uq_quality_cycles_file_cycle'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    cycle_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Sequential cycle number
    
    # Cycle Information
    cycle_type: Mapped[str] = mapped_column(String(50), nullable=False, default="review")  # review, quality, final
    cycle_status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")  # active, completed, cancelled
    
    # Cycle Configuration
    required_reviewers: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    auto_close_on_approval: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    
    # Cycle Results
    total_notes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    open_notes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    resolved_notes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Quality Assessment
    quality_score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 0-100 scale
    quality_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with assessment details
    
    # User Context
    initiated_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    completed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    initiated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="quality_cycles")
    initiated_by_user = relationship("User", foreign_keys=[initiated_by_user_id])
    completed_by_user = relationship("User", foreign_keys=[completed_by_user_id])
    quality_notes = relationship("QualityNote", back_populates="quality_cycle", cascade="all, delete-orphan")


class QualityNote(Base):
    """
    Quality Note - Relational Structure Implementation
    Implements the decision: Relational Structure for Notes
    """
    __tablename__ = "quality_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quality_cycle_id: Mapped[int] = mapped_column(ForeignKey("quality_cycles.id"), nullable=False, index=True)
    
    # Note Information
    note_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Sequential within cycle
    note_type: Mapped[str] = mapped_column(String(50), nullable=False)  # finding, observation, recommendation
    note_category: Mapped[str] = mapped_column(String(50), nullable=False)  # financial, operational, compliance
    
    # Note Content - Relational fields instead of JSON blob
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    impact_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Note Status
    note_status: Mapped[str] = mapped_column(String(50), nullable=False, default="open")  # open, in_progress, resolved, closed
    
    # Priority and Severity
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")  # low, medium, high, critical
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")  # low, medium, high, critical
    
    # Account References - TODO: Consider separate tables for complex structures
    affected_accounts: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON array of account codes
    financial_statement_impact: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with statement impacts
    
    # User Context
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    assigned_to_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    assigned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    quality_cycle = relationship("QualityCycle", back_populates="quality_notes")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])
    assigned_to_user = relationship("User", foreign_keys=[assigned_to_user_id])
    responses = relationship("QualityResponse", back_populates="quality_note", cascade="all, delete-orphan")


class QualityResponse(Base):
    """
    Quality Response - Separate from Notes for Clear Domain Separation
    """
    __tablename__ = "quality_responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quality_note_id: Mapped[int] = mapped_column(ForeignKey("quality_notes.id"), nullable=False, index=True)
    
    # Response Information
    response_type: Mapped[str] = mapped_column(String(50), nullable=False)  # acknowledgment, action, clarification
    response_status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")  # draft, submitted, reviewed
    
    # Response Content
    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    action_taken: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_evidence: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with evidence references
    
    # Response Assessment
    reviewer_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_decision: Mapped[str | None] = mapped_column(String(50), nullable=True)  # accepted, rejected, needs_revision
    
    # User Context
    responded_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    responded_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    quality_note = relationship("QualityNote", back_populates="responses")
    responded_by_user = relationship("User", foreign_keys=[responded_by_user_id])
    reviewed_by_user = relationship("User", foreign_keys=[reviewed_by_user_id])


class FileSnapshot(Base):
    """
    File Snapshot - Data Integrity and Traceability
    """
    __tablename__ = "file_snapshots"
    __table_args__ = (UniqueConstraint('file_id', 'snapshot_type', 'created_at', name='uq_file_snapshots_file_type_time'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    
    # Snapshot Information
    snapshot_type: Mapped[str] = mapped_column(String(50), nullable=False)  # processing, quality, final, manual
    snapshot_reason: Mapped[str] = mapped_column(String(100), nullable=False)  # milestone, issue, review
    
    # Data Integrity
    data_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # SHA-256 hash of data
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)  # Number of records in snapshot
    
    # Snapshot Content - Limited JSON for specific data
    snapshot_metadata: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with metadata
    snapshot_summary: Mapped[str | None] = mapped_column(Text, nullable=True)  # Summary of changes
    
    # Storage Information
    storage_path: Mapped[str | None] = mapped_column(String(500), nullable=True)  # Path to stored snapshot data
    storage_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Size in bytes
    
    # User Context
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Relationships
    file = relationship("EngagementFile", back_populates="snapshots")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])


class ReportTraceability(Base):
    """
    Report Traceability - Linking Reports to Source Data and Quality
    """
    __tablename__ = "report_traceability"
    __table_args__ = (UniqueConstraint('report_id', 'component_type', 'component_id', name='uq_report_traceability_report_component'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("report_assemblies.id"), nullable=False, index=True)
    
    # Component Information
    component_type: Mapped[str] = mapped_column(String(50), nullable=False)  # data, note, snapshot, response
    component_id: Mapped[int] = mapped_column(Integer, nullable=False)  # ID of component
    
    # ARCHITECTURAL DECISION: Polymorphic Reference Pattern
    # 
    # This field implements a deliberate polymorphic reference without database-level FK constraints.
    # This is an intentional architectural choice, not a workaround or temporary solution.
    #
    # VALIDATED COMPONENT TYPES AND TARGETS:
    # - data: ClassificationMapping (processing_core.classification_mappings)
    # - note: QualityNote (quality_system.quality_notes)  
    # - snapshot: FileSnapshot (quality_system.file_snapshots)
    # - response: QualityResponse (quality_system.quality_responses)
    #
    # ENFORCEMENT STRATEGY:
    # - Database level: No FK constraint on component_id (allows polymorphic flexibility)
    # - Application level: Validation in business logic to ensure component_type matches target table
    # - Referential integrity: Maintained through application code, not database constraints
    #
    # RATIONALE:
    # - Enables traceability across different component types within a single table
    # - Maintains query performance while providing architectural flexibility
    # - Avoids complex multi-table inheritance or junction table patterns
    
    # Traceability Information
    trace_type: Mapped[str] = mapped_column(String(50), nullable=False)  # source, reference, evidence
    trace_description: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Impact Assessment
    impact_level: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")  # low, medium, high
    page_reference: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Page/section in report
    
    # Verification
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    verified_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # User Context
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    report = relationship("ReportAssembly", back_populates="traceability")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])
    verified_by_user = relationship("User", foreign_keys=[verified_by_user_id])

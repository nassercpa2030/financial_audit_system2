from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class FileWorkflowState(Base):
    """
    File Workflow States - Structured Workflow with Controlled Backtracking
    Implements the decision: Structured Workflow with Controlled Backtracking
    """
    __tablename__ = "file_workflow_states"
    __table_args__ = (UniqueConstraint('code', name='uq_file_workflow_states_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Workflow Properties
    phase: Mapped[str] = mapped_column(String(50), nullable=False)  # setup, processing, review, quality, output
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)  # Order within phase
    
    # Backtracking Control
    allows_backtrack: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    backtrack_to_states: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON array of state codes
    
    # State Properties
    is_initial: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_final: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    
    # Required Actions
    required_role: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Role required to transition
    required_permission: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Permission required
    
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file_transitions = relationship(
        "FileWorkflowTransition", 
        primaryjoin="FileWorkflowState.id == FileWorkflowTransition.to_state_id",
        back_populates="to_state"
    )


class FileWorkflowTransition(Base):
    """
    File Workflow Transitions - History of all state changes
    Separated from file entity to maintain clear domain boundaries
    """
    __tablename__ = "file_workflow_transitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    from_state_id: Mapped[int | None] = mapped_column(ForeignKey("file_workflow_states.id"), nullable=True, index=True)
    to_state_id: Mapped[int] = mapped_column(ForeignKey("file_workflow_states.id"), nullable=False, index=True)
    
    # Transition Context
    transition_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    transition_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Transition Control
    is_backtrack: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_automatic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    
    # User Context
    triggered_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    triggered_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Relationships
    file = relationship("EngagementFile", back_populates="workflow_transitions")
    from_state = relationship("FileWorkflowState", foreign_keys=[from_state_id])
    to_state = relationship("FileWorkflowState", foreign_keys=[to_state_id], back_populates="file_transitions")
    triggered_by_user = relationship("User", foreign_keys=[triggered_by_user_id])
    approved_by_user = relationship("User", foreign_keys=[approved_by_user_id])


class FileAssignment(Base):
    """
    File Assignment - Manual Assignment Implementation
    Implements the decision: Manual Assignment
    Separated from file entity to maintain clear domain boundaries
    """
    __tablename__ = "file_assignments"
    __table_args__ = (UniqueConstraint('file_id', 'user_id', 'role', name='uq_file_assignments_file_user_role'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    team_id: Mapped[int | None] = mapped_column(ForeignKey("audit_teams.id"), nullable=True, index=True)
    
    # Assignment Role - Clear separation from system roles
    role: Mapped[str] = mapped_column(String(50), nullable=False)  # reviewer, manager, quality, secretary
    
    # Assignment Context
    assigned_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    assignment_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Assignment Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # Primary assignee
    
    # Timestamps
    assigned_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    unassigned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    unassigned_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    # Relationships
    file = relationship("EngagementFile", back_populates="assignments")
    user = relationship("User", foreign_keys=[user_id], back_populates="file_assignments")
    team = relationship("AuditTeam", foreign_keys=[team_id])
    assigned_by_user = relationship("User", foreign_keys=[assigned_by_user_id])
    unassigned_by_user = relationship("User", foreign_keys=[unassigned_by_user_id])


class FileContext(Base):
    """
    File Context - Client/File Context Gate Implementation
    Separated from file entity to maintain clear domain boundaries
    """
    __tablename__ = "file_contexts"
    __table_args__ = (UniqueConstraint('file_id', name='uq_file_contexts_file_id'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True, unique=True)
    
    # Context Information
    engagement_type: Mapped[str] = mapped_column(String(50), nullable=False)  # audit, review, compilation
    service_level: Mapped[str] = mapped_column(String(50), nullable=False)  # full, limited, agreed_procedures
    
    # Client Context
    client_industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    client_size: Mapped[str | None] = mapped_column(String(50), nullable=True)  # small, medium, large
    
    # Regulatory Context
    regulatory_framework: Mapped[str] = mapped_column(String(50), nullable=False, default="SOCPA")
    compliance_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON array
    
    # Risk Context
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False, default="medium")  # low, medium, high
    materiality_threshold: Mapped[int | None] = mapped_column(Integer, nullable=True)  # In currency units
    
    # Context Notes
    context_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Status
    is_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # Lock context after setup
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    locked_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    # Relationships
    file = relationship("EngagementFile", back_populates="context")
    locked_by_user = relationship("User", foreign_keys=[locked_by_user_id])

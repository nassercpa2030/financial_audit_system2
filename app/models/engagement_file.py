from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class EngagementFile(Base):
    __tablename__ = "engagement_files"
    __table_args__ = (UniqueConstraint('public_code', name='uq_engagement_files_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'), nullable=True, index=True)
    client_id: Mapped[int | None] = mapped_column(ForeignKey('clients.id'), nullable=True, index=True)
    client_name: Mapped[str] = mapped_column(String(255), nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    fiscal_year_label: Mapped[str] = mapped_column(String(50), nullable=False)
    # file_status removed - source of truth is now FileWorkflowState/FileWorkflowTransition
    report_language: Mapped[str] = mapped_column(String(20), nullable=False, default="ar")
    system_language: Mapped[str] = mapped_column(String(20), nullable=False, default="ar")
    country_code: Mapped[str] = mapped_column(String(10), nullable=False, default="SA")
    reporting_framework: Mapped[str] = mapped_column(String(50), nullable=False, default="SOCPA_IFRS")
    tax_profile: Mapped[str] = mapped_column(String(50), nullable=False, default="zakat")
    retained_earnings_method: Mapped[str] = mapped_column(String(100), nullable=False, default="after_zakat_direct")
    zakat_period_mode: Mapped[str] = mapped_column(String(30), nullable=False, default="normal")
    zakat_period_start_override: Mapped[date | None] = mapped_column(Date, nullable=True)
    external_system: Mapped[str | None] = mapped_column(String(50), nullable=True)
    external_reference_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    external_reference_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    external_service_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    external_sync_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    external_last_sync_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    progress_percent: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    external_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    audit_manager_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    partner_entries_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_team_id: Mapped[int | None] = mapped_column(ForeignKey('audit_teams.id'), nullable=True, index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    trial_balance_original_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_stored_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_uploaded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    trial_balance_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    trial_balance_selected_sheet: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_header_row_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trial_balance_mapping_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    trial_balance_row_decisions_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    trial_balance_account_tabs_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    trial_balance_manual_rows_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    show_comparative_columns: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    trial_balance_archive_status: Mapped[str | None] = mapped_column(String(50), nullable=True, default="live")
    trial_balance_archived_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    trial_balance_archive_manifest_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_final_json_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_supporting_archive_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_retained_versions_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trial_balance_standardized_excel_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    trial_balance_standardized_generated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    trial_balance_validation_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_materiality_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_scope_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_notes_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    review_documents_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    working_adjustments_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    working_adjustments_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    working_adjustments_counter: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    review_transitioned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    review_transitioned_by_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    organization = relationship('Organization', back_populates='files')
    client = relationship('Client', foreign_keys=[client_id], back_populates='files')
    owner_team = relationship('AuditTeam', foreign_keys=[owner_team_id], back_populates='files')
    created_by_user = relationship('User', foreign_keys=[created_by_user_id], back_populates='created_files')
    review_transitioned_by_user = relationship('User', foreign_keys=[review_transitioned_by_user_id])
    trial_balance_versions = relationship('TrialBalanceVersion', back_populates='engagement_file', cascade='all, delete-orphan', order_by='desc(TrialBalanceVersion.version_number)')
    
    # Workflow relationships
    context = relationship('FileContext', back_populates='file', uselist=False, cascade='all, delete-orphan')
    assignments = relationship('FileAssignment', back_populates='file', cascade='all, delete-orphan')
    workflow_transitions = relationship('FileWorkflowTransition', back_populates='file', cascade='all, delete-orphan')
    
    # Processing relationships
    file_import = relationship('FileImport', back_populates='file', uselist=False, cascade='all, delete-orphan')
    classification_mappings = relationship('ClassificationMapping', back_populates='file', cascade='all, delete-orphan')
    processing_readiness = relationship('ProcessingReadiness', back_populates='file', uselist=False, cascade='all, delete-orphan')
    
    # Prior year links (both directions)
    prior_year_links_as_current = relationship('PriorYearLink', foreign_keys='PriorYearLink.current_file_id', back_populates='current_file')
    prior_year_links_as_prior = relationship('PriorYearLink', foreign_keys='PriorYearLink.prior_file_id', back_populates='prior_file')
    
    # Quality and reporting relationships
    quality_cycles = relationship('QualityCycle', back_populates='file', cascade='all, delete-orphan')
    snapshots = relationship('FileSnapshot', back_populates='file', cascade='all, delete-orphan')
    report_assemblies = relationship('ReportAssembly', back_populates='file', cascade='all, delete-orphan')
    report_settings = relationship('EngagementReportSettings', back_populates='file', uselist=False, cascade='all, delete-orphan')
    composite_packages = relationship('CompositePackage', back_populates='file', cascade='all, delete-orphan')

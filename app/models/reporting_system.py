from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ReportAssembly(Base):
    """
    Report Assembly - Final Report System Implementation
    """
    __tablename__ = "report_assemblies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    
    # Report Information
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)  # financial, notes, combined
    report_title: Mapped[str] = mapped_column(String(255), nullable=False)
    report_status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")  # draft, review, final, archived
    
    # Assembly Configuration
    include_financial_statements: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    include_notes: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    include_quality_summary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    
    # Assembly Components - JSON but limited scope
    components_json: Mapped[str | None] = mapped_column(Text, nullable=True)  # Limited JSON with component list
    assembly_order: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with order information
    
    # Branding and Document Identity
    use_company_branding: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    custom_header: Mapped[str | None] = mapped_column(Text, nullable=True)
    custom_footer: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # User Context
    assembled_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    assembled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="report_assemblies")
    assembled_by_user = relationship("User", foreign_keys=[assembled_by_user_id])
    approved_by_user = relationship("User", foreign_keys=[approved_by_user_id])
    dynamic_notes = relationship("DynamicNote", back_populates="report_assembly", cascade="all, delete-orphan")
    export_jobs = relationship("ExportJob", back_populates="report_assembly", cascade="all, delete-orphan")
    traceability = relationship("ReportTraceability", back_populates="report", cascade="all, delete-orphan")


class DynamicNote(Base):
    """
    Dynamic Note System - Template-based with Dynamic Data Binding
    Implements the decision: Template-based with Dynamic Data Binding
    """
    __tablename__ = "dynamic_notes"
    __table_args__ = (UniqueConstraint('report_assembly_id', 'note_number', name='uq_dynamic_notes_assembly_number'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    report_assembly_id: Mapped[int] = mapped_column(ForeignKey("report_assemblies.id"), nullable=False, index=True)
    
    # Note Information
    note_number: Mapped[int] = mapped_column(Integer, nullable=False)  # Sequential within report
    note_title: Mapped[str] = mapped_column(String(255), nullable=False)
    note_category: Mapped[str] = mapped_column(String(50), nullable=False)  # accounting, disclosure, policy
    
    # Template Information
    template_code: Mapped[str] = mapped_column(String(100), nullable=False)  # Template identifier
    template_version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0")
    
    # Dynamic Content - Template with Data Binding
    template_content: Mapped[str] = mapped_column(Text, nullable=False)  # Template with placeholders
    bound_content: Mapped[str] = mapped_column(Text, nullable=False)  # Content with data bound
    
    # Data Binding Information - TODO: Consider separate tables for complex structures
    data_bindings: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with binding information
    bound_accounts: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with account references
    
    # Note Status
    note_status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")  # draft, review, final
    
    # User Context
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    bound_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    report_assembly = relationship("ReportAssembly", back_populates="dynamic_notes")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])
    reviewed_by_user = relationship("User", foreign_keys=[reviewed_by_user_id])


class ExportJob(Base):
    """
    Export Job - Multi-format Export System
    """
    __tablename__ = "export_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    report_assembly_id: Mapped[int] = mapped_column(ForeignKey("report_assemblies.id"), nullable=False, index=True)
    
    # Export Information
    export_type: Mapped[str] = mapped_column(String(50), nullable=False)  # excel, word, pdf, composite
    export_format: Mapped[str] = mapped_column(String(50), nullable=False)  # xlsx, docx, pdf, zip
    
    # Export Configuration
    export_options: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with export options
    template_used: Mapped[str | None] = mapped_column(String(100), nullable=True)  # Template identifier
    
    # Export Status
    export_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")  # pending, processing, completed, failed
    
    # Output Information
    output_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    output_path: Mapped[str] = mapped_column(String(500), nullable=False)
    output_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Size in bytes
    
    # Processing Information
    processing_started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    processing_completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    processing_duration: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Duration in seconds
    
    # Error Information
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with detailed errors
    
    # User Context
    requested_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    requested_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    report_assembly = relationship("ReportAssembly", back_populates="export_jobs")
    requested_by_user = relationship("User", foreign_keys=[requested_by_user_id])
    package_export_jobs = relationship("PackageExportJob", back_populates="export_job", cascade="all, delete-orphan")


class CompositePackage(Base):
    """
    Composite Output Package - Structured Package Implementation
    Implements the decision: Structured Package
    """
    __tablename__ = "composite_packages"
    __table_args__ = (UniqueConstraint('package_code', name='uq_composite_packages_package_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)
    
    # Package Information
    package_code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)  # Unique package identifier
    package_name: Mapped[str] = mapped_column(String(255), nullable=False)
    package_type: Mapped[str] = mapped_column(String(50), nullable=False, default="standard")  # standard, custom
    
    # Package Status
    package_status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")  # draft, assembled, issued, archived
    version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0")
    
    # Package Components - JSON but limited scope - TODO: Consider separate tables for complex structures
    component_list: Mapped[str] = mapped_column(Text, nullable=False)  # JSON with component list
    package_structure: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON with folder structure
    
    # Issuance Information
    issued_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    issued_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    
    # Package Security
    is_encrypted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    access_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Package Metrics
    total_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Size in bytes
    component_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # User Context
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    assembled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    file = relationship("EngagementFile", back_populates="composite_packages")
    created_by_user = relationship("User", foreign_keys=[created_by_user_id])
    issued_by_user = relationship("User", foreign_keys=[issued_by_user_id])
    package_export_jobs = relationship("PackageExportJob", back_populates="composite_package", cascade="all, delete-orphan")


# Association table for CompositePackage and ExportJob many-to-many relationship
class PackageExportJob(Base):
    """
    Association table for Composite Package Export Jobs
    """
    __tablename__ = "package_export_jobs"
    __table_args__ = (UniqueConstraint('composite_package_id', 'export_job_id', name='uq_package_export_jobs_package_job'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    composite_package_id: Mapped[int] = mapped_column(ForeignKey("composite_packages.id"), nullable=False, index=True)
    export_job_id: Mapped[int] = mapped_column(ForeignKey("export_jobs.id"), nullable=False, index=True)
    
    # Association Information
    component_role: Mapped[str] = mapped_column(String(50), nullable=False)  # primary, secondary, appendix
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Timestamps
    added_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    composite_package = relationship("CompositePackage", back_populates="package_export_jobs")
    export_job = relationship("ExportJob", back_populates="package_export_jobs")



class ReportLibraryItem(Base):
    """
    Reusable report text/library item for the approved Word report structure.

    The initial approved structure is:
    company_financial_statements_ar_two_years
    """
    __tablename__ = "report_library_items"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "template_code",
            "item_type",
            "code",
            name="uq_report_library_item_scope_code",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    organization_id: Mapped[int | None] = mapped_column(ForeignKey("organizations.id"), nullable=True, index=True)

    template_code: Mapped[str] = mapped_column(String(100), nullable=False, default="company_financial_statements_ar_two_years")
    item_type: Mapped[str] = mapped_column(String(50), nullable=False)
    section_code: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(120), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(255), nullable=False)
    body_ar: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class EngagementReportSettings(Base):
    """
    Report settings selected per engagement file.

    This does not change the approved Word structure; it stores the variable
    choices that will later drive the auditor opinion, policies, notes, and
    similar sections inside the current Word template.
    """
    __tablename__ = "engagement_report_settings"
    __table_args__ = (UniqueConstraint("file_id", name="uq_engagement_report_settings_file"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("engagement_files.id"), nullable=False, index=True)

    template_code: Mapped[str] = mapped_column(String(100), nullable=False, default="company_financial_statements_ar_two_years")
    opinion_code: Mapped[str | None] = mapped_column(String(120), nullable=True)
    opinion_basis_code: Mapped[str | None] = mapped_column(String(120), nullable=True)
    selected_policy_codes_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    selected_note_codes_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    custom_overrides_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    file = relationship("EngagementFile", back_populates="report_settings")

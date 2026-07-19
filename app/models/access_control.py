from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Table, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', ForeignKey('permissions.id'), primary_key=True),
)


class AuditTeam(Base):
    """
    Flat Teams Structure Implementation
    Simple, non-hierarchical team organization suitable for audit firms
    """
    __tablename__ = 'audit_teams'
    __table_args__ = (UniqueConstraint('code', name='uq_audit_teams_code'), UniqueConstraint('public_code', name='uq_audit_teams_public_code'))

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    name_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    
    # Flat Structure - Organization and Manager only
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'), nullable=True, index=True)
    manager_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    
    # Team Type for clarity (Quality, Audit, Secretariat, etc.)
    team_type: Mapped[str] = mapped_column(String(50), nullable=False, default="audit")  # audit, quality, secretariat
    
    # Team Capacity and Limits
    max_members: Mapped[int | None] = mapped_column(Integer, nullable=True)
    current_member_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship('Organization', back_populates='teams')
    manager = relationship('User', foreign_keys=[manager_user_id], back_populates='managed_team', post_update=True)
    members = relationship('User', foreign_keys='User.team_id', back_populates='team')
    files = relationship('EngagementFile', foreign_keys='EngagementFile.owner_team_id', back_populates='owner_team')
    clients = relationship('Client', foreign_keys='Client.audit_team_id', back_populates='audit_team')


class Role(Base):
    """
    Static Core Roles with Company-Specific Extensions Support
    Core roles remain static, extensions handled through CompanyRoleExtension model
    """
    __tablename__ = 'roles'
    __table_args__ = (UniqueConstraint('public_code', name='uq_roles_public_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Role Classification for Static Core Roles
    role_category: Mapped[str] = mapped_column(String(50), nullable=False, default="audit")  # audit, quality, secretariat, accountant, system
    role_level: Mapped[str] = mapped_column(String(20), nullable=False, default="user")  # admin, manager, user
    
    # Core Role Properties
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)  # System-defined vs custom
    is_core: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)  # Core role vs extension role
    allows_extensions: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # Can have company extensions
    
    # Scope Limitations (for Accountant Role - Subscription Only)
    scope_limitation: Mapped[str | None] = mapped_column(String(100), nullable=True)  # subscription_only, full_access, etc.
    
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    permissions = relationship('Permission', secondary=role_permissions, back_populates='roles')
    users = relationship('User', back_populates='role')
    company_extensions = relationship('CompanyRoleExtension', back_populates='base_role')


class Permission(Base):
    """
    Permission Model with Visibility Rules and Organization Context
    Supports role-based access with organization-level visibility controls
    """
    __tablename__ = 'permissions'
    __table_args__ = (UniqueConstraint('code', name='uq_permissions_code'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    name_ar: Mapped[str] = mapped_column(String(150), nullable=False)
    
    # Permission Grouping and Organization
    group_key: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    group_label: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Visibility Rules - Who can see/use this permission
    visibility_scope: Mapped[str] = mapped_column(String(50), nullable=False, default="organization")  # system, organization, team, user
    requires_organization_context: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    
    # Permission Scope and Limitations
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)  # company, file, user, team, subscription, etc.
    action_type: Mapped[str] = mapped_column(String(50), nullable=False)  # create, read, update, delete, manage, etc.
    
    # Permission Properties
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # System-level permission
    is_sensitive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)  # Requires special approval
    
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    roles = relationship('Role', secondary=role_permissions, back_populates='permissions')


class User(Base):
    __tablename__ = 'users'
    __table_args__ = (UniqueConstraint('username', name='uq_users_username'),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    public_code: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    organization_id: Mapped[int | None] = mapped_column(ForeignKey('organizations.id'), nullable=True, index=True)
    role_id: Mapped[int] = mapped_column(ForeignKey('roles.id'), nullable=False, index=True)
    team_id: Mapped[int | None] = mapped_column(ForeignKey('audit_teams.id'), nullable=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship('Organization', back_populates='users')
    role = relationship('Role', back_populates='users')
    team = relationship('AuditTeam', foreign_keys=[team_id], back_populates='members')
    managed_team = relationship('AuditTeam', foreign_keys=[AuditTeam.manager_user_id], back_populates='manager', uselist=False)
    created_files = relationship('EngagementFile', foreign_keys='EngagementFile.created_by_user_id', back_populates='created_by_user')
    file_assignments = relationship('FileAssignment', back_populates='user', foreign_keys='FileAssignment.user_id')

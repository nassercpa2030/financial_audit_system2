"""access_control sub-package — split from monolithic AccessControlService."""
from __future__ import annotations

from app.repositories.access_control_repository import AccessControlRepository

from app.services.access_control.roles import RoleManagementMixin
from app.services.access_control.users import UserManagementMixin
from app.services.access_control.teams import TeamManagementMixin
from app.services.access_control.classification_paths import ClassificationPathManagementMixin


class AccessControlService(
    RoleManagementMixin,
    UserManagementMixin,
    TeamManagementMixin,
    ClassificationPathManagementMixin,
):
    def __init__(self, repository: AccessControlRepository) -> None:
        self.repository = repository

    def _organization_id_for(self, current_user=None) -> int | None:
        return getattr(current_user, 'organization_id', None)

    def _default_organization_for(self, current_user=None):
        return getattr(current_user, 'organization', None) or self.repository.get_default_organization()


__all__ = ["AccessControlService"]

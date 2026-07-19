from .base import AccessControlRepositoryBase
from .classification_paths import AccessControlClassificationPathsMixin
from .organization import AccessControlOrganizationMixin
from .roles_permissions import AccessControlRolesPermissionsMixin
from .users_teams import AccessControlUsersTeamsMixin


class AccessControlRepository(
    AccessControlRepositoryBase,
    AccessControlRolesPermissionsMixin,
    AccessControlUsersTeamsMixin,
    AccessControlClassificationPathsMixin,
    AccessControlOrganizationMixin,
):
    pass


__all__ = ["AccessControlRepository"]

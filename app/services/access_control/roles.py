"""Role and permission management extracted from AccessControlService."""
from __future__ import annotations

from collections import defaultdict

from app.core.access_control import PERMISSION_GROUPS, ROLE_SYSTEM_ADMIN
from app.models.access_control import User


class RoleManagementMixin:
    """Methods for role listing, permission checks, and permission matrix."""

    def list_roles(self):
        return self.repository.list_roles()

    def get_roles_with_permissions_matrix(self) -> list[dict]:
        roles = self.repository.list_roles()
        return [{'role': role, 'permission_codes': {permission.code for permission in role.permissions}} for role in roles]

    def get_permission_groups(self) -> list[dict]:
        permissions = self.repository.list_permissions()
        by_group = defaultdict(list)
        group_labels = {}
        for permission in permissions:
            by_group[permission.group_key].append(permission)
            group_labels[permission.group_key] = permission.group_label

        result = []
        for group in PERMISSION_GROUPS:
            result.append({'key': group['key'], 'label': group_labels.get(group['key'], group['label']), 'permissions': by_group.get(group['key'], [])})
        return result

    def has_permission(self, user: User | None, permission_code: str) -> bool:
        if user is None or user.role is None:
            return False
        if user.role.code == ROLE_SYSTEM_ADMIN:
            return True
        return any(permission.code == permission_code for permission in user.role.permissions)

    def update_role_permissions(self, *, role_code: str, selected_permission_codes: set[str]):
        role = self.repository.get_role_by_code(role_code)
        if role is None: raise ValueError('الدور المطلوب غير موجود.')
        permissions = [permission for permission in self.repository.list_permissions() if permission.code in selected_permission_codes]
        role.permissions = permissions
        return self.repository.save_role(role)

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.access_control import Permission, Role
from app.core.runtime_safety import managed_write, persist_entity


class AccessControlRolesPermissionsMixin:
    def list_roles(self) -> Sequence[Role]:
        statement = select(Role).options(selectinload(Role.permissions)).order_by(Role.id.asc())
        return self.session.scalars(statement).all()

    def list_permissions(self) -> Sequence[Permission]:
        statement = select(Permission).order_by(Permission.group_key.asc(), Permission.id.asc())
        return self.session.scalars(statement).all()

    def get_role_by_code(self, role_code: str) -> Role | None:
        statement = select(Role).options(selectinload(Role.permissions)).where(Role.code == role_code)
        return self.session.scalars(statement).first()

    def save_role(self, role: Role) -> Role:
        with managed_write(self.session, operation='access_control_repository.save_role'):
            return persist_entity(self.session, role)

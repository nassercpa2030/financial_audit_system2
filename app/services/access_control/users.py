"""User management extracted from AccessControlService."""
from __future__ import annotations

from app.core.access_control import ROLE_AUDIT_MANAGER
from app.core.security import hash_password
from app.models.access_control import User


class UserManagementMixin:
    """Methods for user CRUD and form helpers."""

    def list_users(self, current_user=None):
        return self.repository.list_users(organization_id=self._organization_id_for(current_user))

    def get_user_form_defaults(self) -> dict:
        return {'id': '', 'username': '', 'full_name': '', 'role_code': 'reviewer', 'password': '', 'team_id': ''}

    def get_user_for_edit(self, user_id: int | None, current_user=None) -> User | None:
        if user_id is None: return None
        return self.repository.get_user_by_id(user_id, organization_id=self._organization_id_for(current_user))

    def get_user_form_data(self, user: User) -> dict:
        return {'id': str(user.id), 'username': user.username, 'full_name': user.full_name, 'role_code': user.role.code, 'password': '', 'team_id': str(user.team_id or '')}

    def get_manager_candidates(self, current_user=None):
        users = self.list_users(current_user=current_user)
        return [user for user in users if user.role.code == ROLE_AUDIT_MANAGER]

    def create_user(self, *, username: str, full_name: str, password: str, role_code: str, team_id: str | None = None, current_user=None) -> User:
        username = username.strip(); full_name = full_name.strip()
        if not username: raise ValueError('اسم المستخدم مطلوب.')
        if not full_name: raise ValueError('الاسم الكامل مطلوب.')
        if not password.strip(): raise ValueError('كلمة المرور مطلوبة.')
        if len(password.strip()) < 4: raise ValueError('كلمة المرور يجب ألا تقل عن 4 أحرف.')
        if self.repository.get_user_by_username(username, organization_id=self._organization_id_for(current_user)) is not None:
            raise ValueError('اسم المستخدم مستخدم بالفعل داخل نفس المنشأة.')
        role = self._resolve_role(role_code)
        team = self._resolve_team(team_id, current_user=current_user)
        organization = (team.organization if team and team.organization else self._default_organization_for(current_user))
        user = User(organization=organization, username=username, full_name=full_name, password_hash=hash_password(password.strip()), role=role, team=team, is_active=True)
        return self.repository.create_user(user)

    def update_user(self, *, user_id: str, username: str, full_name: str, password: str, role_code: str, team_id: str | None = None, current_user=None) -> User:
        try: parsed_user_id = int(str(user_id).strip())
        except ValueError as exc: raise ValueError('معرّف المستخدم غير صحيح.') from exc
        user = self.repository.get_user_by_id(parsed_user_id, organization_id=self._organization_id_for(current_user))
        if user is None: raise ValueError('المستخدم المطلوب غير موجود أو خارج نطاق المنشأة الحالية.')
        username = username.strip(); full_name = full_name.strip()
        if not username: raise ValueError('اسم المستخدم مطلوب.')
        if not full_name: raise ValueError('الاسم الكامل مطلوب.')
        existing_user = self.repository.get_user_by_username(username, organization_id=user.organization_id)
        if existing_user is not None and existing_user.id != user.id: raise ValueError('اسم المستخدم مستخدم بالفعل داخل نفس المنشأة.')
        user.username = username; user.full_name = full_name; user.role = self._resolve_role(role_code); user.team = self._resolve_team(team_id, current_user=current_user)
        if user.team and user.team.organization: user.organization = user.team.organization
        if password.strip():
            if len(password.strip()) < 4: raise ValueError('كلمة المرور يجب ألا تقل عن 4 أحرف.')
            user.password_hash = hash_password(password.strip())
        return self.repository.save_user(user)

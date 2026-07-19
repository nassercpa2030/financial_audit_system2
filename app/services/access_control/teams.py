"""Team management extracted from AccessControlService."""
from __future__ import annotations

from app.core.access_control import ROLE_AUDIT_MANAGER
from app.models.access_control import AuditTeam, User


class TeamManagementMixin:
    """Methods for team CRUD and form helpers."""

    def list_teams(self, current_user=None):
        return self.repository.list_teams(organization_id=self._organization_id_for(current_user))

    def get_team_form_defaults(self) -> dict:
        return {'id': '', 'name_ar': '', 'code': '', 'manager_user_id': '', 'member_ids': []}

    def get_team_for_edit(self, team_id: int | None, current_user=None) -> AuditTeam | None:
        if team_id is None: return None
        return self.repository.get_team_by_id(team_id, organization_id=self._organization_id_for(current_user))

    def get_team_form_data(self, team: AuditTeam) -> dict:
        return {'id': str(team.id), 'name_ar': team.name_ar, 'code': team.code, 'manager_user_id': str(team.manager_user_id or ''), 'member_ids': [str(member.id) for member in team.members]}

    def _resolve_team(self, team_id: str | None, current_user=None) -> AuditTeam | None:
        if not team_id or not str(team_id).strip(): return None
        try: parsed_team_id = int(str(team_id).strip())
        except ValueError as exc: raise ValueError('الفريق المختار غير صحيح.') from exc
        team = self.repository.get_team_by_id(parsed_team_id, organization_id=self._organization_id_for(current_user))
        if team is None: raise ValueError('الفريق المختار غير موجود أو خارج نطاق المنشأة الحالية.')
        return team

    def _resolve_role(self, role_code: str):
        role = self.repository.get_role_by_code(role_code)
        if role is None: raise ValueError('الدور المختار غير موجود.')
        return role

    def _resolve_manager(self, manager_user_id: str | None, current_user=None) -> User | None:
        if not manager_user_id or not str(manager_user_id).strip(): return None
        try: parsed_manager_id = int(str(manager_user_id).strip())
        except ValueError as exc: raise ValueError('مدير الفريق المختار غير صحيح.') from exc
        manager = self.repository.get_user_by_id(parsed_manager_id, organization_id=self._organization_id_for(current_user))
        if manager is None: raise ValueError('مدير الفريق المختار غير موجود أو خارج نطاق المنشأة الحالية.')
        if manager.role.code != ROLE_AUDIT_MANAGER: raise ValueError('مدير الفريق يجب أن يكون بدور مدير المراجعة.')
        return manager

    def _normalize_member_ids(self, member_ids: list[str] | None) -> list[int]:
        parsed_ids: list[int] = []
        for value in member_ids or []:
            text = str(value).strip()
            if not text: continue
            try: parsed_ids.append(int(text))
            except ValueError as exc: raise ValueError('قائمة أعضاء الفريق تحتوي قيمة غير صحيحة.') from exc
        return list(dict.fromkeys(parsed_ids))

    def create_team(self, *, name_ar: str, code: str, manager_user_id: str | None = None, current_user=None) -> AuditTeam:
        name_ar = name_ar.strip(); code = code.strip().lower()
        if not name_ar: raise ValueError('اسم الفريق مطلوب.')
        if not code: raise ValueError('رمز الفريق مطلوب.')
        if self.repository.get_team_by_code(code, organization_id=self._organization_id_for(current_user)) is not None:
            raise ValueError('رمز الفريق مستخدم بالفعل داخل نفس المنشأة.')
        manager = self._resolve_manager(manager_user_id, current_user=current_user)
        team = AuditTeam(organization=self._default_organization_for(current_user), name_ar=name_ar, code=code, manager=manager, is_active=True)
        return self.repository.create_team(team)

    def update_team(self, *, team_id: str, name_ar: str, code: str, manager_user_id: str | None = None, member_ids: list[str] | None = None, current_user=None) -> AuditTeam:
        try: parsed_team_id = int(str(team_id).strip())
        except ValueError as exc: raise ValueError('معرّف الفريق غير صحيح.') from exc
        team = self.repository.get_team_by_id(parsed_team_id, organization_id=self._organization_id_for(current_user))
        if team is None: raise ValueError('الفريق المطلوب غير موجود أو خارج نطاق المنشأة الحالية.')
        name_ar = name_ar.strip(); code = code.strip().lower()
        if not name_ar: raise ValueError('اسم الفريق مطلوب.')
        if not code: raise ValueError('رمز الفريق مطلوب.')
        existing_team = self.repository.get_team_by_code(code, organization_id=team.organization_id)
        if existing_team is not None and existing_team.id != team.id: raise ValueError('رمز الفريق مستخدم بالفعل داخل نفس المنشأة.')
        manager = self._resolve_manager(manager_user_id, current_user=current_user)
        selected_member_ids = set(self._normalize_member_ids(member_ids))
        if manager is not None: selected_member_ids.add(manager.id)
        users = self.list_users(current_user=current_user)
        selected_members = [user for user in users if user.id in selected_member_ids]
        if len(selected_members) != len(selected_member_ids): raise ValueError('بعض أعضاء الفريق المحددين غير موجودين أو خارج نطاق المنشأة الحالية.')
        team.name_ar = name_ar; team.code = code
        if team.organization is None: team.organization = self._default_organization_for(current_user)
        return self.repository.save_team_fields(
            team_id=team.id,
            organization_id=team.organization_id,
            name_ar=name_ar,
            code=code,
            manager_user_id=manager.id if manager is not None else None,
            member_ids=[member.id for member in selected_members],
        )

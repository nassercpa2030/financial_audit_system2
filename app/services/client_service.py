from __future__ import annotations

from app.models.client import Client
from app.repositories.access_control_repository import AccessControlRepository
from app.repositories.client_repository import ClientRepository


class ClientService:
    def __init__(self, repository: ClientRepository, access_repository: AccessControlRepository) -> None:
        self.repository = repository
        self.access_repository = access_repository

    def list_clients(self, current_user=None):
        return self.repository.list_clients(current_user=current_user)

    def list_teams(self, current_user=None):
        return self.access_repository.list_teams(organization_id=getattr(current_user, 'organization_id', None))

    def get_client(self, client_id: int, current_user=None) -> Client | None:
        return self.repository.get_client_by_id(client_id, organization_id=getattr(current_user, 'organization_id', None))

    def get_form_defaults(self) -> dict:
        return {'id': '', 'name_ar': '', 'unified_number': '', 'phone': '', 'audit_team_id': ''}

    def get_form_data(self, client: Client) -> dict:
        return {'id': str(client.id), 'name_ar': client.name_ar, 'unified_number': client.unified_number, 'phone': client.phone or '', 'audit_team_id': str(client.audit_team_id or '')}

    def _resolve_team(self, audit_team_id: str | None, current_user=None):
        text = str(audit_team_id or '').strip()
        if not text:
            return None
        try:
            parsed = int(text)
        except ValueError as exc:
            raise ValueError('مجموعة المراجعة المختارة غير صحيحة.') from exc
        team = self.access_repository.get_team_by_id(parsed, organization_id=getattr(current_user, 'organization_id', None))
        if team is None:
            raise ValueError('مجموعة المراجعة المختارة غير موجودة أو خارج نطاق المنشأة الحالية.')
        return team

    def create_client(self, *, name_ar: str, unified_number: str, phone: str | None, audit_team_id: str | None, current_user=None):
        clean_name = name_ar.strip()
        clean_unified = unified_number.strip()
        clean_phone = (phone or '').strip() or None
        if not clean_name:
            raise ValueError('اسم العميل بالعربية مطلوب.')
        if not clean_unified:
            raise ValueError('الرقم الموحد مطلوب.')
        organization_id = getattr(current_user, 'organization_id', None)
        if self.repository.get_client_by_unified_number(clean_unified, organization_id=organization_id) is not None:
            raise ValueError('الرقم الموحد مسجل لعميل آخر بالفعل داخل نفس المنشأة.')
        team = self._resolve_team(audit_team_id, current_user=current_user)
        default_org = self.access_repository.get_default_organization()
        organization = (team.organization if team and team.organization else getattr(current_user, 'organization', None) or default_org)
        client = Client(name_ar=clean_name, unified_number=clean_unified, phone=clean_phone, audit_team=team, organization=organization, is_active=True)
        return self.repository.create_client(client)

    def update_client(self, *, client_id: str, name_ar: str, unified_number: str, phone: str | None, audit_team_id: str | None, current_user=None):
        try:
            parsed_client_id = int(str(client_id).strip())
        except ValueError as exc:
            raise ValueError('معرّف العميل غير صحيح.') from exc
        client = self.repository.get_client_by_id(parsed_client_id, organization_id=getattr(current_user, 'organization_id', None))
        if client is None:
            raise ValueError('العميل المطلوب غير موجود أو خارج نطاق المنشأة الحالية.')
        clean_name = name_ar.strip()
        clean_unified = unified_number.strip()
        clean_phone = (phone or '').strip() or None
        if not clean_name:
            raise ValueError('اسم العميل بالعربية مطلوب.')
        if not clean_unified:
            raise ValueError('الرقم الموحد مطلوب.')
        organization_id = client.organization_id or getattr(current_user, 'organization_id', None)
        existing = self.repository.get_client_by_unified_number(clean_unified, organization_id=organization_id)
        if existing is not None and existing.id != client.id:
            raise ValueError('الرقم الموحد مسجل لعميل آخر بالفعل داخل نفس المنشأة.')
        client.name_ar = clean_name
        client.unified_number = clean_unified
        client.phone = clean_phone
        client.audit_team = self._resolve_team(audit_team_id, current_user=current_user)
        if client.audit_team and client.audit_team.organization:
            client.organization = client.audit_team.organization
        return self.repository.save_client(client)

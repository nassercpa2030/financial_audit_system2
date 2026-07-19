from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity

from app.models.access_control import User
from app.models.client import Client
from app.models.engagement_file import EngagementFile


class ClientRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_clients(self, current_user: User | None = None) -> Sequence[Client]:
        statement = (
            select(Client)
            .options(selectinload(Client.audit_team), selectinload(Client.organization))
            .order_by(Client.created_at.desc(), Client.id.desc())
        )
        if current_user is not None and current_user.organization_id is not None:
            statement = statement.where(Client.organization_id == current_user.organization_id)
        return self.session.scalars(statement).all()

    def get_client_by_id(self, client_id: int, organization_id: int | None = None) -> Client | None:
        statement = (
            select(Client)
            .options(
                selectinload(Client.organization),
                selectinload(Client.audit_team),
                selectinload(Client.files).selectinload(EngagementFile.owner_team),
                selectinload(Client.files).selectinload(EngagementFile.created_by_user),
            )
            .where(Client.id == client_id)
        )
        if organization_id is not None:
            statement = statement.where(Client.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def get_client_by_unified_number(self, unified_number: str, organization_id: int | None = None) -> Client | None:
        statement = select(Client).where(Client.unified_number == unified_number)
        if organization_id is not None:
            statement = statement.where(Client.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def create_client(self, client: Client) -> Client:
        with managed_write(self.session, operation='client_repository.create_client'):
            return persist_entity(self.session, client, assign_public_code_fn=assign_public_code)

    def save_client(self, client: Client) -> Client:
        with managed_write(self.session, operation='client_repository.save_client'):
            return persist_entity(self.session, client, assign_public_code_fn=assign_public_code)

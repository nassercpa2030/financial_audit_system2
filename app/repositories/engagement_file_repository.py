from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity

from app.models.access_control import User
from app.models.client import Client
from app.models.engagement_file import EngagementFile


class EngagementFileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self, organization_id: int | None = None) -> Sequence[EngagementFile]:
        statement = (
            select(EngagementFile)
            .options(
                selectinload(EngagementFile.organization),
                selectinload(EngagementFile.client),
                selectinload(EngagementFile.owner_team),
                selectinload(EngagementFile.created_by_user),
            )
            .order_by(EngagementFile.created_at.desc(), EngagementFile.id.desc())
        )
        if organization_id is not None:
            statement = statement.where(EngagementFile.organization_id == organization_id)
        return self.session.scalars(statement).all()

    def list_visible_for_user(self, current_user: User | None) -> Sequence[EngagementFile]:
        statement = (
            select(EngagementFile)
            .options(
                selectinload(EngagementFile.organization),
                selectinload(EngagementFile.client),
                selectinload(EngagementFile.owner_team),
                selectinload(EngagementFile.created_by_user),
            )
            .order_by(EngagementFile.created_at.desc(), EngagementFile.id.desc())
        )

        if current_user is None:
            return []

        if current_user.organization_id is not None:
            statement = statement.where(EngagementFile.organization_id == current_user.organization_id)

        role_code = current_user.role.code if current_user.role else ''
        if role_code == 'system_admin':
            pass
        elif role_code == 'reviewer':
            statement = statement.where(EngagementFile.created_by_user_id == current_user.id)
        else:
            if current_user.team_id is None:
                return []
            statement = statement.where(EngagementFile.owner_team_id == current_user.team_id)

        return self.session.scalars(statement).all()

    def list_by_client_id(self, client_id: int, organization_id: int | None = None):
        statement = (
            select(EngagementFile)
            .options(
                selectinload(EngagementFile.organization),
                selectinload(EngagementFile.client),
                selectinload(EngagementFile.owner_team),
                selectinload(EngagementFile.created_by_user),
            )
            .where(EngagementFile.client_id == client_id)
            .order_by(EngagementFile.created_at.desc(), EngagementFile.id.desc())
        )
        if organization_id is not None:
            statement = statement.where(EngagementFile.organization_id == organization_id)
        return self.session.scalars(statement).all()

    def get_by_id(self, file_id: int, organization_id: int | None = None) -> EngagementFile | None:
        statement = (
            select(EngagementFile)
            .options(
                selectinload(EngagementFile.organization),
                selectinload(EngagementFile.client),
                selectinload(EngagementFile.owner_team),
                selectinload(EngagementFile.created_by_user),
            )
            .where(EngagementFile.id == file_id)
        )
        if organization_id is not None:
            statement = statement.where(EngagementFile.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def get_client_by_id(self, client_id: int, organization_id: int | None = None) -> Client | None:
        statement = select(Client).where(Client.id == client_id)
        if organization_id is not None:
            statement = statement.where(Client.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def create(self, engagement_file: EngagementFile) -> EngagementFile:
        with managed_write(self.session, operation='engagement_file_repository.create'):
            return persist_entity(self.session, engagement_file, assign_public_code_fn=assign_public_code)

    def save(self, engagement_file: EngagementFile) -> EngagementFile:
        with managed_write(self.session, operation='engagement_file_repository.save'):
            return persist_entity(self.session, engagement_file, assign_public_code_fn=assign_public_code)

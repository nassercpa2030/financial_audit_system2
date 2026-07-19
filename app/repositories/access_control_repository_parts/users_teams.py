from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity
from app.models.access_control import AuditTeam, User


class AccessControlUsersTeamsMixin:
    def list_users(self, organization_id: int | None = None) -> Sequence[User]:
        statement = (
            select(User)
            .options(selectinload(User.role), selectinload(User.team), selectinload(User.managed_team), selectinload(User.organization))
            .order_by(User.created_at.desc(), User.id.desc())
        )
        if organization_id is not None:
            statement = statement.where(User.organization_id == organization_id)
        return self.session.scalars(statement).all()

    def list_teams(self, organization_id: int | None = None) -> Sequence[AuditTeam]:
        statement = (
            select(AuditTeam)
            .options(
                selectinload(AuditTeam.organization),
                selectinload(AuditTeam.manager),
                selectinload(AuditTeam.members).selectinload(User.role),
            )
            .order_by(AuditTeam.created_at.desc(), AuditTeam.id.desc())
        )
        if organization_id is not None:
            statement = statement.where(AuditTeam.organization_id == organization_id)
        return self.session.scalars(statement).all()

    def get_user_by_username(self, username: str, organization_id: int | None = None) -> User | None:
        statement = select(User).options(selectinload(User.role), selectinload(User.team), selectinload(User.organization)).where(User.username == username)
        if organization_id is not None:
            statement = statement.where(User.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def get_user_by_id(self, user_id: int, organization_id: int | None = None) -> User | None:
        statement = (
            select(User)
            .options(selectinload(User.role), selectinload(User.team), selectinload(User.managed_team), selectinload(User.organization))
            .where(User.id == user_id)
        )
        if organization_id is not None:
            statement = statement.where(User.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def get_team_by_code(self, team_code: str, organization_id: int | None = None) -> AuditTeam | None:
        statement = select(AuditTeam).options(selectinload(AuditTeam.organization)).where(AuditTeam.code == team_code)
        if organization_id is not None:
            statement = statement.where(AuditTeam.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def get_team_by_id(self, team_id: int, organization_id: int | None = None) -> AuditTeam | None:
        statement = (
            select(AuditTeam)
            .options(
                selectinload(AuditTeam.organization),
                selectinload(AuditTeam.manager),
                selectinload(AuditTeam.members).selectinload(User.role),
            )
            .where(AuditTeam.id == team_id)
        )
        if organization_id is not None:
            statement = statement.where(AuditTeam.organization_id == organization_id)
        return self.session.scalars(statement).first()

    def create_user(self, user: User) -> User:
        with managed_write(self.session, operation='access_control_repository.create_user'):
            return persist_entity(self.session, user, assign_public_code_fn=assign_public_code)

    def create_team(self, team: AuditTeam) -> AuditTeam:
        with managed_write(self.session, operation='access_control_repository.create_team'):
            return persist_entity(self.session, team, assign_public_code_fn=assign_public_code)

    def save_user(self, user: User) -> User:
        with managed_write(self.session, operation='access_control_repository.save_user'):
            return persist_entity(self.session, user, assign_public_code_fn=assign_public_code)

    def save_team(self, team: AuditTeam) -> AuditTeam:
        staged_manager_id = team.manager.id if team.manager is not None else team.manager_user_id
        staged_member_ids = [member.id for member in list(team.members)]
        return self.save_team_fields(
            team_id=team.id,
            organization_id=team.organization_id,
            name_ar=team.name_ar,
            code=team.code,
            manager_user_id=staged_manager_id,
            member_ids=staged_member_ids,
        )

    def save_team_fields(
        self,
        *,
        team_id: int,
        organization_id: int | None,
        name_ar: str,
        code: str,
        manager_user_id: int | None,
        member_ids: list[int],
    ) -> AuditTeam:
        with managed_write(self.session, operation='access_control_repository.save_team_fields'):
            self.session.execute(
                update(AuditTeam)
                .where(AuditTeam.id == team_id)
                .values(name_ar=name_ar, code=code, manager_user_id=manager_user_id)
            )
            self.session.execute(update(User).where(User.team_id == team_id).values(team_id=None))
            if member_ids:
                self.session.execute(update(User).where(User.id.in_(member_ids)).values(team_id=team_id))
            self.session.flush()
            refreshed = self.get_team_by_id(team_id, organization_id=organization_id)
            if refreshed is None:
                raise ValueError('تعذر إعادة تحميل الفريق بعد الحفظ.')
            return refreshed

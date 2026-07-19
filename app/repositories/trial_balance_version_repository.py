from collections.abc import Sequence

from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from app.models.engagement_file import EngagementFile
from sqlalchemy.orm import Session

from app.core.public_codes import assign_public_code
from app.core.runtime_safety import managed_write, persist_entity

from app.models.trial_balance_version import TrialBalanceVersion


class TrialBalanceVersionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_file(self, file_id: int) -> Sequence[TrialBalanceVersion]:
        statement = (
            select(TrialBalanceVersion)
            .where(TrialBalanceVersion.file_id == file_id)
            .order_by(TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        return self.session.scalars(statement).all()

    def get_by_id(self, version_id: int) -> TrialBalanceVersion | None:
        return self.session.get(TrialBalanceVersion, version_id)

    def get_current_for_file(self, file_id: int) -> TrialBalanceVersion | None:
        statement = (
            select(TrialBalanceVersion)
            .where(TrialBalanceVersion.file_id == file_id, TrialBalanceVersion.is_current == True)
            .order_by(TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        return self.session.scalars(statement).first()

    def get_latest_for_file(self, file_id: int) -> TrialBalanceVersion | None:
        statement = (
            select(TrialBalanceVersion)
            .where(TrialBalanceVersion.file_id == file_id)
            .order_by(TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        return self.session.scalars(statement).first()

    def get_latest_before_version(self, file_id: int, version_number: int) -> TrialBalanceVersion | None:
        statement = (
            select(TrialBalanceVersion)
            .where(TrialBalanceVersion.file_id == file_id, TrialBalanceVersion.version_number < version_number)
            .order_by(TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        return self.session.scalars(statement).first()


    def list_latest_versions_for_client(self, client_id: int, *, exclude_file_id: int | None = None, limit: int = 25) -> Sequence[TrialBalanceVersion]:
        statement = (
            select(TrialBalanceVersion)
            .join(EngagementFile, EngagementFile.id == TrialBalanceVersion.file_id)
            .options(selectinload(TrialBalanceVersion.engagement_file).selectinload(EngagementFile.client))
            .where(EngagementFile.client_id == client_id)
            .order_by(TrialBalanceVersion.uploaded_at.desc(), TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        if exclude_file_id is not None:
            statement = statement.where(TrialBalanceVersion.file_id != exclude_file_id)
        if limit:
            statement = statement.limit(limit)
        return self.session.scalars(statement).all()


    def list_recent_versions_global(self, *, exclude_file_id: int | None = None, limit: int = 40) -> Sequence[TrialBalanceVersion]:
        statement = (
            select(TrialBalanceVersion)
            .join(EngagementFile, EngagementFile.id == TrialBalanceVersion.file_id)
            .options(selectinload(TrialBalanceVersion.engagement_file).selectinload(EngagementFile.client))
            .order_by(TrialBalanceVersion.uploaded_at.desc(), TrialBalanceVersion.version_number.desc(), TrialBalanceVersion.id.desc())
        )
        if exclude_file_id is not None:
            statement = statement.where(TrialBalanceVersion.file_id != exclude_file_id)
        if limit:
            statement = statement.limit(limit)
        return self.session.scalars(statement).all()

    def get_next_version_number(self, file_id: int) -> int:
        latest = self.get_latest_for_file(file_id)
        return 1 if latest is None else int(latest.version_number) + 1

    def clear_current_for_file(self, file_id: int) -> None:
        self.session.execute(
            update(TrialBalanceVersion)
            .where(TrialBalanceVersion.file_id == file_id)
            .values(is_current=False)
        )
        self.session.flush()

    def create(self, version: TrialBalanceVersion) -> TrialBalanceVersion:
        with managed_write(self.session, operation='trial_balance_version_repository.create'):
            return persist_entity(self.session, version, assign_public_code_fn=assign_public_code)

    def save(self, version: TrialBalanceVersion) -> TrialBalanceVersion:
        with managed_write(self.session, operation='trial_balance_version_repository.save'):
            return persist_entity(self.session, version, assign_public_code_fn=assign_public_code)

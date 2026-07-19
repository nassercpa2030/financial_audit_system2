from __future__ import annotations

from sqlalchemy import select

from app.models.organization import Organization


class AccessControlOrganizationMixin:
    def get_default_organization(self) -> Organization | None:
        statement = select(Organization).where(Organization.code == 'local_default_firm')
        return self.session.scalars(statement).first()

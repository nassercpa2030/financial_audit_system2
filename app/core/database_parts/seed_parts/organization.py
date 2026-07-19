from __future__ import annotations

from datetime import date

from sqlalchemy import select

from ..base import SessionLocal


def seed_organization_foundation() -> None:
    from app.models.organization import Organization, OrganizationSubscription, SubscriptionPlan
    from app.models.access_control import AuditTeam, User
    from app.models.client import Client
    from app.models.engagement_file import EngagementFile
    from app.models.trial_balance_version import TrialBalanceVersion

    session = SessionLocal()
    try:
        default_org = session.scalars(select(Organization).where(Organization.code == 'local_default_firm')).first()
        if default_org is None:
            default_org = Organization(code='local_default_firm', name_ar='المنشأة الافتراضية المحلية', is_active=True)
            session.add(default_org)
            session.flush()

        starter_plan = session.scalars(select(SubscriptionPlan).where(SubscriptionPlan.code == 'starter')).first()
        if starter_plan is None:
            starter_plan = SubscriptionPlan(code='starter', name_ar='الباقة الأساسية', max_users=10, max_active_files=100, is_active=True)
            session.add(starter_plan)
            session.flush()

        active_subscription = session.scalars(select(OrganizationSubscription).where(OrganizationSubscription.organization_id == default_org.id)).first()
        if active_subscription is None:
            session.add(OrganizationSubscription(organization=default_org, plan=starter_plan, status='active', start_date=date.today()))

        for user in session.scalars(select(User).where(User.organization_id.is_(None))).all():
            user.organization = default_org
        for team in session.scalars(select(AuditTeam).where(AuditTeam.organization_id.is_(None))).all():
            team.organization = default_org
        for client in session.scalars(select(Client).where(Client.organization_id.is_(None))).all():
            client.organization = default_org
        for item in session.scalars(select(EngagementFile).where(EngagementFile.organization_id.is_(None))).all():
            item.organization = item.client.organization if item.client and item.client.organization else default_org
        for version in session.scalars(select(TrialBalanceVersion).where(TrialBalanceVersion.organization_id.is_(None))).all():
            version.organization_id = version.engagement_file.organization_id if version.engagement_file else default_org.id

        session.commit()
    finally:
        session.close()

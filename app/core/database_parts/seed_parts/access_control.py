from __future__ import annotations

from sqlalchemy import select

from app.core.access_control import ALL_PERMISSIONS, DEFAULT_ROLE_PERMISSION_CODES, DEFAULT_ROLES
from app.core.security import hash_password, needs_password_upgrade

from ..base import SessionLocal


def _infer_resource_type(permission_code: str, group_key: str) -> str:
    """Infer a stable permission resource type from permission metadata.

    The permissions model requires resource_type to be non-null. Older seed data
    only defined code/name/group values, so this keeps the seed compatible with
    the stricter schema without changing the public permission codes.
    """
    code = (permission_code or "").lower()
    group = (group_key or "").lower()

    if "permission" in code:
        return "permission"
    if "role" in code:
        return "role"
    if "user" in code:
        return "user"
    if "team" in code:
        return "team"
    if "client" in code:
        return "client"
    if "organization" in code or "company" in code:
        return "organization"
    if "trial_balance" in code or "tb" in code:
        return "trial_balance"
    if "mapping" in code or "classification" in code:
        return "classification"
    if "statement" in code or "financial" in code:
        return "financial_statement"
    if "note" in code or "disclosure" in code:
        return "note"
    if "zakat" in code or "tax" in code:
        return "tax"
    if "report" in code or "export" in code or "pdf" in code or "excel" in code:
        return "report"
    if "review" in code or "audit" in code:
        return "review"
    if "quality" in code:
        return "quality"
    if "workflow" in code or "transition" in code:
        return "workflow"
    if "setting" in code or "admin" in code or "system" in code:
        return "system"
    if "file" in code or group == "files":
        return "file"

    group_to_resource = {
        "files": "file",
        "clients": "client",
        "users": "user",
        "teams": "team",
        "roles": "role",
        "permissions": "permission",
        "admin": "system",
        "settings": "system",
        "reports": "report",
        "review": "review",
        "quality": "quality",
        "mapping": "classification",
        "statements": "financial_statement",
        "notes": "note",
        "zakat": "tax",
        "tax": "tax",
    }
    return group_to_resource.get(group, group or "system")


def _infer_action_type(permission_code: str) -> str:
    """Infer a stable permission action type from the permission code."""
    code = (permission_code or "").lower()

    if code.startswith(("view_", "read_", "show_", "list_", "open_")) or "_view_" in code:
        return "view"
    if code.startswith(("create_", "add_", "new_")) or "_create_" in code:
        return "create"
    if code.startswith(("edit_", "update_", "modify_")) or "_edit_" in code or "_update_" in code:
        return "update"
    if code.startswith(("delete_", "remove_")) or "_delete_" in code or "_remove_" in code:
        return "delete"
    if code.startswith(("approve_", "accept_")) or "_approve_" in code:
        return "approve"
    if code.startswith(("reject_", "decline_")) or "_reject_" in code:
        return "reject"
    if code.startswith(("export_", "download_", "print_")) or "_export_" in code:
        return "export"
    if code.startswith(("import_", "upload_")) or "_import_" in code or "_upload_" in code:
        return "import"
    if code.startswith(("assign_", "reassign_")) or "_assign_" in code:
        return "assign"
    if code.startswith(("archive_", "restore_")) or "_archive_" in code or "_restore_" in code:
        return "archive"
    if code.startswith(("review_", "check_", "validate_")) or "_review_" in code or "_validate_" in code:
        return "review"
    if code.startswith(("manage_", "admin_")) or "_manage_" in code:
        return "manage"
    if code.startswith(("run_", "execute_", "process_")) or "_process_" in code:
        return "execute"

    return "manage"


def _permission_payload(item: dict) -> dict:
    code = item["code"]
    group_key = item["group_key"]

    return {
        "code": code,
        "name_ar": item["name_ar"],
        "group_key": group_key,
        "group_label": item["group_label"],
        "resource_type": item.get("resource_type") or _infer_resource_type(code, group_key),
        "action_type": item.get("action_type") or _infer_action_type(code),
        "visibility_scope": item.get("visibility_scope", "organization"),
        "requires_organization_context": item.get("requires_organization_context", True),
        "is_system": item.get("is_system", False),
        "is_sensitive": item.get("is_sensitive", False),
    }


def seed_access_control() -> None:
    from app.models.access_control import Permission, Role, User

    session = SessionLocal()
    try:
        existing_permissions = {
            permission.code: permission
            for permission in session.scalars(select(Permission)).all()
        }

        for item in ALL_PERMISSIONS:
            payload = _permission_payload(item)
            permission = existing_permissions.get(payload["code"])

            if permission is None:
                permission = Permission(**payload)
                session.add(permission)
                existing_permissions[payload["code"]] = permission
            else:
                permission.name_ar = payload["name_ar"]
                permission.group_key = payload["group_key"]
                permission.group_label = payload["group_label"]
                permission.resource_type = payload["resource_type"]
                permission.action_type = payload["action_type"]
                permission.visibility_scope = payload["visibility_scope"]
                permission.requires_organization_context = payload["requires_organization_context"]
                permission.is_system = payload["is_system"]
                permission.is_sensitive = payload["is_sensitive"]

        session.flush()

        existing_roles = {
            role.code: role
            for role in session.scalars(select(Role)).all()
        }

        for item in DEFAULT_ROLES:
            role = existing_roles.get(item["code"])
            if role is None:
                role = Role(
                    code=item["code"],
                    name_ar=item["name_ar"],
                    description=item["description"],
                    is_system=True,
                )
                session.add(role)
                existing_roles[item["code"]] = role
            else:
                role.name_ar = item["name_ar"]
                role.description = item["description"]
                role.is_system = True

        session.flush()

        for role_code, permission_codes in DEFAULT_ROLE_PERMISSION_CODES.items():
            role = existing_roles[role_code]
            role.permissions = [
                existing_permissions[code]
                for code in sorted(permission_codes)
            ]

        admin_user = session.scalars(select(User).where(User.username == "admin")).first()
        default_org = None

        try:
            from app.models.organization import Organization

            default_org = session.scalars(
                select(Organization).where(Organization.code == "local_default_firm")
            ).first()
        except Exception:
            default_org = None

        if admin_user is None:
            session.add(
                User(
                    username="admin",
                    full_name="مسؤول النظام الافتراضي",
                    password_hash=hash_password("admin"),
                    organization=default_org,
                    role=existing_roles["system_admin"],
                    is_active=True,
                )
            )
        elif admin_user.organization_id is None and default_org is not None:
            admin_user.organization = default_org

        if admin_user is not None and needs_password_upgrade(admin_user.password_hash):
            admin_user.password_hash = (
                hash_password("admin")
                if str(admin_user.password_hash or "").strip() in {"admin123", ""}
                else hash_password(admin_user.password_hash or "admin")
            )

        session.commit()
    finally:
        session.close()
        
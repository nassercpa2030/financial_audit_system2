from __future__ import annotations

from typing import Any

PREFIX_BY_MODEL: dict[str, str] = {
    "User": "USR",
    "Role": "ROL",
    "AuditTeam": "TEM",
    "Client": "CLI",
    "EngagementFile": "FIL",
    "TrialBalanceVersion": "TBL",
    "ClassificationPath": "DEF",
    "ClassificationMemory": "MEM",
    "CodePrefixRegistry": "PFX",
    "TechnicalChangeLog": "CHG",
    "AuditEvent": "AUD",
}


def build_public_code(prefix: str, id_value: int | None) -> str | None:
    if not id_value:
        return None
    return f"{prefix}-{int(id_value):06d}"


def assign_public_code(instance: Any, *, prefix: str | None = None) -> Any:
    if instance is None:
        return None
    model_name = instance.__class__.__name__
    chosen_prefix = prefix or PREFIX_BY_MODEL.get(model_name)
    if not chosen_prefix:
        return instance
    if getattr(instance, "id", None) and not getattr(instance, "public_code", None):
        setattr(instance, "public_code", build_public_code(chosen_prefix, getattr(instance, "id", None)))
    return instance

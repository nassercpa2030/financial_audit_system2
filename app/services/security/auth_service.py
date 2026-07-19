from __future__ import annotations

from app.core.security import hash_password, needs_password_upgrade, verify_password
from app.models.access_control import User
from app.repositories.access_control_repository import AccessControlRepository


class AuthService:
    def __init__(self, repository: AccessControlRepository) -> None:
        self.repository = repository

    def authenticate(self, username: str, password: str, organization_id: int | None = None) -> User | None:
        cleaned_username = str(username or "").strip()
        if not cleaned_username or not str(password or ""):
            return None
        user = self.repository.get_user_by_username(cleaned_username, organization_id=organization_id)
        if user is None or not bool(getattr(user, "is_active", True)):
            return None
        if not verify_password(password, user.password_hash):
            return None
        if needs_password_upgrade(user.password_hash):
            user.password_hash = hash_password(password)
            self.repository.save_user(user)
        return user

    def hash_for_storage(self, password: str) -> str:
        return hash_password(password)

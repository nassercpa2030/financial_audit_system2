from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from typing import Final

PBKDF2_ROUNDS: Final[int] = 240_000
HASH_PREFIX: Final[str] = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    if not isinstance(password, str) or not password.strip():
        raise ValueError("كلمة المرور مطلوبة.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ROUNDS)
    salt_b64 = base64.b64encode(salt).decode("ascii")
    digest_b64 = base64.b64encode(digest).decode("ascii")
    return f"{HASH_PREFIX}${PBKDF2_ROUNDS}${salt_b64}${digest_b64}"


def is_password_hashed(stored_value: str | None) -> bool:
    return str(stored_value or "").startswith(f"{HASH_PREFIX}$")


def verify_password(password: str, stored_value: str | None) -> bool:
    stored_text = str(stored_value or "")
    if not stored_text:
        return False
    if not is_password_hashed(stored_text):
        return hmac.compare_digest(stored_text, password)
    try:
        prefix, rounds_text, salt_b64, digest_b64 = stored_text.split("$", 3)
        if prefix != HASH_PREFIX:
            return False
        rounds = int(rounds_text)
        salt = base64.b64decode(salt_b64.encode("ascii"))
        expected = base64.b64decode(digest_b64.encode("ascii"))
    except Exception:
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, rounds)
    return hmac.compare_digest(actual, expected)


def needs_password_upgrade(stored_value: str | None) -> bool:
    stored_text = str(stored_value or "")
    if not stored_text:
        return False
    return not is_password_hashed(stored_text)

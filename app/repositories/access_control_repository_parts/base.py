from __future__ import annotations

from sqlalchemy.orm import Session


class AccessControlRepositoryBase:
    def __init__(self, session: Session) -> None:
        self.session = session

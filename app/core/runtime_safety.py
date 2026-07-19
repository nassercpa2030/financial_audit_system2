from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from typing import Callable, Iterator, TypeVar

try:
    from sqlalchemy.orm import Session
except Exception:  # pragma: no cover
    Session = object  # type: ignore[assignment]

from app.core.database import SessionLocal

LOGGER_NAME = 'financial_draft.runtime'

T = TypeVar('T')


_WRITE_DEPTH_KEY = "_runtime_write_depth"


@contextmanager
def managed_write(session: Session, *, operation: str, logger: logging.Logger | None = None) -> Iterator[Session]:
    log = logger or get_runtime_logger()
    started = time.perf_counter()
    depth = int(session.info.get(_WRITE_DEPTH_KEY, 0) or 0)
    is_root = depth == 0
    session.info[_WRITE_DEPTH_KEY] = depth + 1
    try:
        yield session
        if is_root:
            if hasattr(session, 'commit'):
                session.commit()
                log.debug('Committed write transaction for %s', operation)
    except Exception:
        if is_root:
            if hasattr(session, 'rollback'):
                session.rollback()
        log.exception('Write transaction failed during %s', operation)
        raise
    finally:
        remaining = int(session.info.get(_WRITE_DEPTH_KEY, 1) or 1) - 1
        if remaining <= 0:
            session.info.pop(_WRITE_DEPTH_KEY, None)
        else:
            session.info[_WRITE_DEPTH_KEY] = remaining
        duration_ms = (time.perf_counter() - started) * 1000
        log.debug('Completed write transaction scope for %s in %.2f ms', operation, duration_ms)


def persist_entity(session: Session, entity, *, assign_public_code_fn: Callable | None = None, refresh: bool = True):
    session.add(entity)
    session.flush()
    if assign_public_code_fn is not None:
        assign_public_code_fn(entity)
        session.flush()
    if refresh:
        session.refresh(entity)
    return entity


def configure_app_logging() -> None:
    root_logger = logging.getLogger()
    if root_logger.handlers:
        return
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    )


def get_runtime_logger(name: str | None = None) -> logging.Logger:
    configure_app_logging()
    return logging.getLogger(name or LOGGER_NAME)


def _looks_like_session(candidate) -> bool:
    return candidate is not None and all(hasattr(candidate, attr) for attr in ('close',))


def _extract_session(target):
    if isinstance(target, Session):
        return target
    session = getattr(target, 'session', None)
    if isinstance(session, Session) or _looks_like_session(session):
        return session
    repository = getattr(target, 'repository', None)
    session = getattr(repository, 'session', None)
    if isinstance(session, Session) or _looks_like_session(session):
        return session
    raise RuntimeError(f'Could not resolve a SQLAlchemy session for target {type(target)!r}.')


@contextmanager
def managed_session(*, operation: str, commit_on_success: bool = False, logger: logging.Logger | None = None) -> Iterator[Session]:
    session = SessionLocal()
    log = logger or get_runtime_logger()
    started = time.perf_counter()
    try:
        yield session
        if commit_on_success:
            if hasattr(session, 'commit'):
                session.commit()
                log.debug('Committed database session for %s', operation)
    except Exception:
        if hasattr(session, 'rollback'):
            session.rollback()
        log.exception('Database session failed during %s', operation)
        raise
    finally:
        if hasattr(session, 'close'):
            session.close()
        duration_ms = (time.perf_counter() - started) * 1000
        log.debug('Closed database session for %s in %.2f ms', operation, duration_ms)


@contextmanager
def managed_service(factory: Callable[[], T], *, operation: str, commit_on_success: bool = False, logger: logging.Logger | None = None) -> Iterator[T]:
    target = factory()
    session = _extract_session(target)
    log = logger or get_runtime_logger()
    started = time.perf_counter()
    try:
        yield target
        if commit_on_success:
            if hasattr(session, 'commit'):
                session.commit()
                log.debug('Committed service session for %s', operation)
    except Exception:
        if hasattr(session, 'rollback'):
            session.rollback()
        log.exception('Service execution failed during %s', operation)
        raise
    finally:
        if hasattr(session, 'close'):
            session.close()
        duration_ms = (time.perf_counter() - started) * 1000
        log.debug('Closed service session for %s in %.2f ms', operation, duration_ms)


def request_log_message(method: str, path: str, status_code: int, duration_ms: float) -> str:
    return f'{method} {path} -> {status_code} in {duration_ms:.2f} ms'

from __future__ import annotations

from datetime import datetime

import pytest
from fastapi import HTTPException

from app.core.concurrency_guard import assert_entity_write_freshness, build_entity_concurrency_token


class DummyEntity:
    def __init__(self, updated_at):
        self.updated_at = updated_at


def test_build_entity_concurrency_token_returns_isoformat() -> None:
    entity = DummyEntity(datetime(2026, 4, 2, 12, 30, 45))
    assert build_entity_concurrency_token(entity) == '2026-04-02T12:30:45'


def test_assert_entity_write_freshness_accepts_matching_token() -> None:
    entity = DummyEntity(datetime(2026, 4, 2, 12, 30, 45))
    token = '2026-04-02T12:30:45'
    assert assert_entity_write_freshness(entity, token, entity_label='الملف') == token


def test_assert_entity_write_freshness_rejects_missing_token_when_entity_has_updated_at() -> None:
    entity = DummyEntity(datetime(2026, 4, 2, 12, 30, 45))
    with pytest.raises(HTTPException) as exc_info:
        assert_entity_write_freshness(entity, '', entity_label='الملف')
    assert exc_info.value.status_code == 409


def test_assert_entity_write_freshness_rejects_stale_token() -> None:
    entity = DummyEntity(datetime(2026, 4, 2, 12, 30, 45))
    with pytest.raises(HTTPException) as exc_info:
        assert_entity_write_freshness(entity, '2026-04-02T12:30:44', entity_label='الملف')
    assert exc_info.value.status_code == 409

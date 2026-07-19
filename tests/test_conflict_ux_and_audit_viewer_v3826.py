from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.core.audit_trail import _json_or_none
from app.core.concurrency_guard import assert_entity_write_freshness
from app.models.engagement_file import EngagementFile
from main import app


def test_audit_trail_json_serializer_handles_none_and_dict() -> None:
    assert _json_or_none(None) is None
    assert '"row_uid": "r1"' in _json_or_none({'row_uid': 'r1'})


def test_conflict_redirects_html_post_requests() -> None:
    @app.post('/files/__test_conflict')
    def _raise_conflict():
        raise HTTPException(status_code=409, detail='رسالة تعارض تجريبية')

    client = TestClient(app)
    response = client.post(
        '/files/__test_conflict',
        headers={'accept': 'text/html', 'referer': 'http://testserver/files/1/history'},
        data={},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert 'conflict_message=' in response.headers['location']

    app.router.routes.pop()


def test_conflict_guard_still_rejects_stale_tokens() -> None:
    file = EngagementFile(client_name='x', period_end=datetime(2026, 1, 1).date(), fiscal_year_label='2025')
    file.updated_at = datetime(2026, 4, 2, 12, 0, 0)
    try:
        assert_entity_write_freshness(file, '2026-04-02T11:59:59', entity_label='الملف')
    except HTTPException as exc:
        assert exc.status_code == 409
    else:
        raise AssertionError('Expected HTTPException for stale token')

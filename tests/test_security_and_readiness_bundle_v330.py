from __future__ import annotations

from app.core.security import hash_password, needs_password_upgrade, verify_password
from app.services.validation.readiness_service import ReadinessService


def test_password_hashing_and_verification_roundtrip():
    hashed = hash_password('secret123')
    assert hashed != 'secret123'
    assert verify_password('secret123', hashed) is True
    assert verify_password('wrong', hashed) is False
    assert needs_password_upgrade(hashed) is False


def test_readiness_service_detects_blockers_and_sources():
    service = ReadinessService()
    readiness = service.build_standardized_model_readiness(
        [
            {'classification_status': 'none', 'classification_origin': ''},
            {'classification_status': 'partial', 'classification_origin': 'manual'},
            {'classification_status': 'full', 'classification_origin': 'system'},
            {'classification_status': 'full', 'classification_origin': 'imported'},
        ]
    )
    assert readiness['status'] == 'not_ready'
    assert readiness['summary']['unclassified_count'] == 1
    assert readiness['summary']['partial_count'] == 1
    assert readiness['summary']['full_count'] == 2
    assert readiness['summary']['system_count'] == 1
    assert readiness['summary']['imported_count'] == 1
    assert readiness['summary']['manual_count'] == 1
    assert len(readiness['blockers']) == 2

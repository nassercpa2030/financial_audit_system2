from __future__ import annotations

from app.models.trial_balance_version import TrialBalanceVersion
from app.services.carry_forward_service import CarryForwardService


class _DummyClassificationService:
    def normalize_account_lookup_name(self, value: str) -> str:
        return str(value or '').strip().lower()

    def normalize_account_code_lookup(self, value: str) -> str:
        return str(value or '').strip()


class _DummyFileService:
    classification_service = _DummyClassificationService()

    def get_trial_balance_preview(self, engagement_file):
        return {
            "standardized_preview": {
                "available": True,
                "standard_model": {
                    "rows": [
                        {"row_uid": "r1", "account_name": "Cash", "account_code": "100"},
                    ]
                },
            }
        }


def test_build_version_standardized_snapshot_uses_today_without_name_error():
    service = CarryForwardService(_DummyFileService())
    version = TrialBalanceVersion(
        file_id=1,
        version_number=1,
        is_current=True,
        stored_filename="tb.xlsx",
        mapping_json="{}",
    )

    snapshot = service._build_version_standardized_snapshot(version)

    assert snapshot["name"]["cash"]["row_uid"] == "r1"
    assert snapshot["code"]["100"]["row_uid"] == "r1"

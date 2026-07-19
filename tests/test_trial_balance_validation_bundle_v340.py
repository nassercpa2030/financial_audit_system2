from app.services.validation.trial_balance_validation_service import TrialBalanceValidationService


def test_trial_balance_validation_flags_invalid_rows_and_totals():
    service = TrialBalanceValidationService()
    rows = [
        {
            "row_uid": "r1",
            "account_display": "النقدية",
            "opening_debit": 100,
            "opening_credit": 0,
            "period_debit": 50,
            "period_credit": 0,
            "closing_debit": 140,
            "closing_credit": 0,
        },
        {
            "row_uid": "r2",
            "account_display": "الموردون",
            "opening_debit": 0,
            "opening_credit": 80,
            "period_debit": 0,
            "period_credit": 20,
            "closing_debit": 0,
            "closing_credit": 100,
        },
    ]
    result = service.validate_rows(rows)
    assert result["invalid_count"] == 1
    assert result["invalid_rows"][0]["row_uid"] == "r1"
    assert result["totals"]["difference_value"] == 10

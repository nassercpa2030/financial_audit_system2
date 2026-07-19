from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from app.services.statements.cross_checks.service import StatementCrossCheckService


def _sample_income_statement():
    return {
        "available": True,
        "summary": {
            "net_profit_value": 50000.0,
            "net_profit": "50,000.00",
        }
    }


def _sample_equity_statement_with_row_code():
    return {
        "available": True,
        "rows": [
            {
                "label": "رصيد بداية العام",
                "row_code": "opening-balance",
                "raw_values": {"retained_earnings": 30000.0},
                "total_value": 30000.0,
            },
            {
                "label": "صافي ربح / (خسارة) السنة",
                "row_code": "net-profit-for-year",
                "raw_values": {"retained_earnings": 50000.0},
                "total_value": 50000.0,
            },
            {
                "label": "رصيد نهاية العام",
                "row_code": "closing-balance",
                "raw_values": {"retained_earnings": 80000.0},
                "total_value": 80000.0,
            },
        ]
    }


def _sample_equity_statement_without_row_code():
    return {
        "available": True,
        "rows": [
            {
                "label": "رصيد بداية العام",
                "raw_values": {"retained_earnings": 30000.0},
                "total_value": 30000.0,
            },
            {
                "label": "صافي ربح / (خسارة) السنة",
                "raw_values": {"retained_earnings": 50000.0},
                "total_value": 50000.0,
            },
            {
                "label": "رصيد نهاية العام",
                "raw_values": {"retained_earnings": 80000.0},
                "total_value": 80000.0,
            },
        ]
    }


def test_income_to_equity_check_uses_row_code_primarily():
    service = StatementCrossCheckService()
    
    # Test with row_code present - should find and pass
    result = service._income_to_equity_check(
        _sample_income_statement(),
        _sample_equity_statement_with_row_code()
    )
    
    assert result["status"] == "passed"
    assert result["expected_value"] == 50000.0
    assert result["actual_value"] == 50000.0
    assert result["difference_value"] == 0.0


def test_income_to_equity_check_falls_back_to_label_when_row_code_missing():
    service = StatementCrossCheckService()
    
    # Test without row_code - should fallback to label and pass
    result = service._income_to_equity_check(
        _sample_income_statement(),
        _sample_equity_statement_without_row_code()
    )
    
    assert result["status"] == "passed"
    assert result["expected_value"] == 50000.0
    assert result["actual_value"] == 50000.0
    assert result["difference_value"] == 0.0


def test_income_to_equity_check_detects_mismatch_with_row_code():
    service = StatementCrossCheckService()
    
    # Create equity statement with wrong profit amount
    equity_wrong = _sample_equity_statement_with_row_code()
    for row in equity_wrong["rows"]:
        if row["row_code"] == "net-profit-for-year":
            row["raw_values"]["retained_earnings"] = 45000.0
            row["total_value"] = 45000.0
            break
    
    result = service._income_to_equity_check(
        _sample_income_statement(),
        equity_wrong
    )
    
    assert result["status"] == "failed"
    assert result["expected_value"] == 50000.0
    assert result["actual_value"] == 45000.0
    assert result["difference_value"] == -5000.0


def test_income_to_equity_check_missing_row_with_row_code():
    service = StatementCrossCheckService()
    
    # Create equity statement without net profit row
    equity_missing = _sample_equity_statement_with_row_code()
    equity_missing["rows"] = [
        row for row in equity_missing["rows"] 
        if row["row_code"] != "net-profit-for-year"
    ]
    
    result = service._income_to_equity_check(
        _sample_income_statement(),
        equity_missing
    )
    
    assert result["status"] == "missing"
    assert result["expected_value"] == 50000.0
    assert result["actual_value"] is None

"""Materiality calculation and persistence extracted from ReviewService."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from app.models.access_control import User
from app.models.engagement_file import EngagementFile


class MaterialityMixin:
    """Methods for materiality calculation, benchmarks, and saving."""

    BENCHMARK_PERCENTAGES: dict[str, list[float]] = {
        "profit_before_tax": [5.0, 7.5, 10.0],
        "revenue": [0.5, 1.0],
        "assets": [1.0, 1.5, 2.0],
        "expenses": [0.5, 1.0, 2.0],
        "manual": [],
    }

    QUALITATIVE_FLAGS = [
        ("turn_loss_to_profit", "قد يحول الخسارة إلى ربح"),
        ("loan_covenants", "يؤثر على متطلبات القروض البنكية"),
        ("related_parties", "يتعلق بأطراف ذات علاقة"),
        ("regulatory", "له أثر تنظيمي أو نظامي"),
        ("high_risk", "مرتبط بمخاطر مرتفعة أو حساسية خاصة"),
    ]

    def get_materiality(self, engagement_file: EngagementFile, *, statements_workspace: dict[str, Any] | None = None) -> dict[str, Any]:
        stored = self._loads(getattr(engagement_file, "review_materiality_json", None), {})
        benchmarks = self._build_benchmarks(statements_workspace or {})
        selected_benchmark = str(stored.get("benchmark") or "profit_before_tax")
        benchmark_value = float(benchmarks.get(selected_benchmark, {}).get("value") or 0.0)
        percentage = float(stored.get("percentage") or (self.BENCHMARK_PERCENTAGES.get(selected_benchmark) or [0])[0] or 0.0)
        manual_base = float(stored.get("manual_base") or 0.0)
        base_value = manual_base if selected_benchmark == "manual" else benchmark_value
        overall_materiality = float(stored.get("overall_materiality") or (base_value * percentage / 100.0 if base_value and percentage else 0.0))
        performance_percent = float(stored.get("performance_percent") or 75.0)
        performance_materiality = float(stored.get("performance_materiality") or (overall_materiality * performance_percent / 100.0 if overall_materiality else 0.0))
        qualitative = stored.get("qualitative") if isinstance(stored.get("qualitative"), dict) else {}
        return {
            "benchmark": selected_benchmark,
            "percentage": percentage,
            "manual_base": manual_base,
            "overall_materiality": overall_materiality,
            "performance_percent": performance_percent,
            "performance_materiality": performance_materiality,
            "approval_note": str(stored.get("approval_note") or "").strip(),
            "qualitative": {key: bool(qualitative.get(key)) for key, _label in self.QUALITATIVE_FLAGS},
            "qualitative_note": str(stored.get("qualitative_note") or "").strip(),
            "approved_at": str(stored.get("approved_at") or "").strip(),
            "approved_by": str(stored.get("approved_by") or "").strip(),
            "benchmark_cards": benchmarks,
            "benchmark_percentage_options": self.BENCHMARK_PERCENTAGES,
            "qualitative_options": self.QUALITATIVE_FLAGS,
            "is_approved": bool(overall_materiality > 0),
        }

    def save_materiality(
        self,
        engagement_file: EngagementFile,
        *,
        benchmark: str,
        percentage: float,
        manual_base: float,
        performance_percent: float,
        overall_materiality: float,
        performance_materiality: float,
        approval_note: str,
        qualitative_flags: dict[str, bool],
        qualitative_note: str,
        current_user: User | None,
    ) -> EngagementFile:
        payload = {
            "benchmark": benchmark,
            "percentage": float(percentage or 0.0),
            "manual_base": float(manual_base or 0.0),
            "overall_materiality": float(overall_materiality or 0.0),
            "performance_percent": float(performance_percent or 0.0),
            "performance_materiality": float(performance_materiality or 0.0),
            "approval_note": str(approval_note or "").strip(),
            "qualitative": {key: bool(value) for key, value in (qualitative_flags or {}).items()},
            "qualitative_note": str(qualitative_note or "").strip(),
            "approved_at": datetime.utcnow().isoformat(timespec="seconds"),
            "approved_by": getattr(current_user, "full_name", None) or getattr(current_user, "username", None) or "",
        }
        engagement_file.review_materiality_json = self._dumps(payload)
        return self.repository.save(engagement_file)

    def _build_benchmarks(self, workspace: dict[str, Any]) -> dict[str, dict[str, Any]]:
        income_summary = ((workspace or {}).get("income_statement") or {}).get("summary") or {}
        balance_sheet = (workspace or {}).get("balance_sheet") or {}
        total_assets_value = float((balance_sheet.get("summary") or {}).get("assets_total_value") or 0.0)
        revenue_value = abs(float(income_summary.get("revenues_value") or 0.0))
        profit_before_tax_value = abs(float(income_summary.get("profit_before_tax_value") or 0.0))
        expenses_value = 0.0
        for bucket_key in ["operating", "investing", "financing", "taxes", "discontinued"]:
            bucket = (workspace.get("income_statement") or {}).get(bucket_key) or {}
            for line in bucket.get("rows") or []:
                if line.get("line_type") == "detail" and str(line.get("classification_kind") or "") == "expense":
                    try:
                        expenses_value += abs(float(line.get("closing_value") or 0.0))
                    except Exception:
                        pass
        cards = {
            "profit_before_tax": {"label": "صافي الربح قبل الضريبة/الزكاة", "value": profit_before_tax_value},
            "revenue": {"label": "إجمالي الإيرادات", "value": revenue_value},
            "assets": {"label": "إجمالي الأصول", "value": total_assets_value},
            "expenses": {"label": "إجمالي المصروفات", "value": expenses_value},
            "manual": {"label": "أساس يدوي", "value": 0.0},
        }
        for key, card in cards.items():
            card["display_value"] = f"{float(card['value']):g}"
            card["percentage_options"] = self.BENCHMARK_PERCENTAGES.get(key, [])
        return cards

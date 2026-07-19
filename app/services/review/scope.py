"""Scope context building and row management extracted from ReviewService."""
from __future__ import annotations

from typing import Any

from app.models.engagement_file import EngagementFile


class ScopeMixin:
    """Methods for building and updating the review scope context."""

    def _load_scope_state(self, engagement_file: EngagementFile) -> dict[str, Any]:
        return self._loads(getattr(engagement_file, "review_scope_json", None), {})

    def _save_scope_state(self, engagement_file: EngagementFile, payload: dict[str, Any]) -> EngagementFile:
        engagement_file.review_scope_json = self._dumps(payload)
        return self.repository.save(engagement_file)

    def build_scope_context(self, engagement_file: EngagementFile, *, standard_model: dict[str, Any] | None, statements_workspace: dict[str, Any] | None = None) -> dict[str, Any]:
        rows = list((standard_model or {}).get("rows") or [])
        materiality = self.get_materiality(engagement_file, statements_workspace=statements_workspace)
        threshold = float(materiality.get("performance_materiality") or 0.0)
        selected_benchmark = str(materiality.get("benchmark") or "profit_before_tax")
        scope_state = self._load_scope_state(engagement_file)
        scope_rows: list[dict[str, Any]] = []
        must_review_count = 0
        completed_count = 0
        notes_state = self._load_notes_state(engagement_file)
        documents_state = self._load_documents_state(engagement_file)
        account_notes = notes_state.get("accounts") if isinstance(notes_state.get("accounts"), dict) else {}
        account_documents = documents_state.get("accounts") if isinstance(documents_state.get("accounts"), dict) else {}
        for row in rows:
            row_uid = str(row.get("row_uid") or "")
            state = scope_state.get(row_uid) if isinstance(scope_state.get(row_uid), dict) else {}
            measure_value = self._measure_row_value(row, selected_benchmark)
            auto_included = bool(threshold and measure_value >= threshold)
            qualitative_trigger = bool(self._row_is_qualitatively_sensitive(row))
            if qualitative_trigger:
                auto_included = True
            inclusion_mode = str(state.get("inclusion_mode") or "")
            if inclusion_mode == "manual_include":
                included = True
                reason = str(state.get("reason") or "إضافة يدوية إلى الفحص")
            elif inclusion_mode == "manual_exclude":
                included = False
                reason = str(state.get("reason") or "استبعاد يدوي من الفحص")
            else:
                included = auto_included
                if qualitative_trigger:
                    reason = "عامل نوعي / حساب حساس"
                elif auto_included:
                    reason = "تجاوز أهمية الأداء"
                else:
                    reason = "خارج النطاق التلقائي"
            review_status = str(state.get("review_status") or ("completed" if not included else "pending"))
            note_count = len(account_notes.get(row_uid) or []) if isinstance(account_notes.get(row_uid), list) else 0
            document_count = len(account_documents.get(row_uid) or []) if isinstance(account_documents.get(row_uid), list) else 0
            if included:
                must_review_count += 1
            if review_status == "completed":
                completed_count += 1
            scope_rows.append({
                "row_uid": row_uid,
                "account_display": row.get("account_display") or row.get("account_name") or row.get("account_code") or "—",
                "account_code": row.get("account_code") or "",
                "account_name": row.get("account_name") or "",
                "statement_tab": row.get("statement_tab") or "",
                "main_tab": row.get("main_tab") or "",
                "sub_tab": row.get("sub_tab") or "",
                "detail_tab": row.get("detail_tab") or "",
                "closing_net_value": float(row.get("closing_debit") or 0.0) - float(row.get("closing_credit") or 0.0),
                "period_net_value": float(row.get("period_debit") or 0.0) - float(row.get("period_credit") or 0.0),
                "measure_value": measure_value,
                "measure_display": f"{measure_value:g}",
                "must_review": included,
                "review_status": review_status,
                "review_status_label": "تم الفحص" if review_status == "completed" else "بانتظار الفحص" if included else "خارج النطاق",
                "reason": reason,
                "manual_override": inclusion_mode in {"manual_include", "manual_exclude"},
                "note_count": note_count,
                "document_count": document_count,
                "row_class": "review-row-complete" if review_status == "completed" else "review-row-alert" if included else "",
                "notes": account_notes.get(row_uid) or [],
                "documents": account_documents.get(row_uid) or [],
            })
        return {
            "materiality": materiality,
            "rows": scope_rows,
            "summary": {
                "row_count": len(scope_rows),
                "must_review_count": must_review_count,
                "completed_count": completed_count,
                "pending_count": max(must_review_count - completed_count, 0),
                "threshold": threshold,
                "threshold_display": f"{threshold:g}",
            },
        }

    def _measure_row_value(self, row: dict[str, Any], benchmark: str) -> float:
        if benchmark in {"profit_before_tax", "revenue", "expenses", "manual"}:
            return max(
                abs(float(row.get("period_debit") or 0.0)),
                abs(float(row.get("period_credit") or 0.0)),
                abs((float(row.get("period_debit") or 0.0) - float(row.get("period_credit") or 0.0))),
            )
        return max(
            abs(float(row.get("closing_debit") or 0.0)),
            abs(float(row.get("closing_credit") or 0.0)),
            abs((float(row.get("closing_debit") or 0.0) - float(row.get("closing_credit") or 0.0))),
        )

    def _row_is_qualitatively_sensitive(self, row: dict[str, Any]) -> bool:
        haystack = " ".join(str(row.get(key) or "") for key in ["account_display", "account_name", "statement_tab", "main_tab", "sub_tab", "detail_tab"])
        keywords = ["ذمم", "أطراف", "زكاة", "ضريبة", "قرض", "مخصص", "نقد", "بنك"]
        return any(keyword in haystack for keyword in keywords)

    def update_scope_row(self, engagement_file: EngagementFile, *, row_uid: str, inclusion_mode: str | None = None, reason: str | None = None, review_status: str | None = None) -> EngagementFile:
        state = self._load_scope_state(engagement_file)
        row_state = state.get(row_uid) if isinstance(state.get(row_uid), dict) else {}
        if inclusion_mode is not None:
            row_state["inclusion_mode"] = inclusion_mode
        if reason is not None:
            row_state["reason"] = reason
        if review_status is not None:
            row_state["review_status"] = review_status
        state[row_uid] = row_state
        return self._save_scope_state(engagement_file, state)

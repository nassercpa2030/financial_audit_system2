from __future__ import annotations

from typing import Any
import math


class StandardizedModelPreliminaryMixin:
        def _build_preliminary_statements(self, hierarchy_grouped: dict[tuple[str, str, str, str], dict[str, float | int | str]]) -> dict[str, Any]:
            def get_bucket(statement_name: str, main_tab: str = "", sub_tab: str = "", detail_tab: str = "") -> dict[str, Any] | None:
                return hierarchy_grouped.get((statement_name, main_tab, sub_tab, detail_tab))

            def build_sheet_line(bucket: dict[str, Any], level: str, label: str, *, note_no: int, main_tab: str, sub_tab: str = "", detail_tab: str = "") -> dict[str, Any]:
                opening_net = float(bucket.get("opening_net", 0.0) or 0.0)
                closing_net = float(bucket.get("closing_net", 0.0) or 0.0)
                return {
                    "level": level,
                    "label": label,
                    "note_no": str(note_no),
                    "main_tab": main_tab,
                    "sub_tab": sub_tab,
                    "detail_tab": detail_tab,
                    "row_count": int(bucket.get("row_count", 0) or 0),
                    "opening_net": self._format_numeric_value(abs(opening_net)),
                    "opening_side": "مدين" if opening_net > 0 else "دائن" if opening_net < 0 else "متعادل",
                    "opening_description": "رصيد افتتاحي" if not math.isclose(opening_net, 0.0, abs_tol=0.005) else "متعادل",
                    "closing_net": self._format_numeric_value(abs(closing_net)),
                    "closing_side": "مدين" if closing_net > 0 else "دائن" if closing_net < 0 else "متعادل",
                    "closing_description": "رصيد ختامي" if not math.isclose(closing_net, 0.0, abs_tol=0.005) else "متعادل",
                    "indent_class": f"pivot-level-{level}",
                    "is_summary": level in {"main", "sub"},
                    "is_total": level == "main",
                }

            def build_statement_lines(statement_name: str, allowed_main_tabs: list[str]) -> list[dict[str, Any]]:
                lines: list[dict[str, Any]] = []
                note_no = 1
                for main_tab in allowed_main_tabs:
                    main_bucket = get_bucket(statement_name, main_tab, "", "")
                    if not main_bucket:
                        continue
                    lines.append(build_sheet_line(main_bucket, "main", main_tab, note_no=note_no, main_tab=main_tab))
                    note_no += 1
                    sub_candidates = sorted(
                        [key[2] for key in hierarchy_grouped.keys() if key[0] == statement_name and key[1] == main_tab and key[2]],
                        key=lambda value: value,
                    )
                    sub_candidates = list(dict.fromkeys(sub_candidates))
                    for sub_tab in sub_candidates:
                        sub_bucket = get_bucket(statement_name, main_tab, sub_tab, "")
                        if not sub_bucket:
                            continue
                        lines.append(build_sheet_line(sub_bucket, "sub", sub_tab, note_no=note_no, main_tab=main_tab, sub_tab=sub_tab))
                        note_no += 1
                        detail_candidates = sorted(
                            [key[3] for key in hierarchy_grouped.keys() if key[0] == statement_name and key[1] == main_tab and key[2] == sub_tab and key[3]],
                            key=lambda value: value,
                        )
                        detail_candidates = list(dict.fromkeys(detail_candidates))
                        for detail_tab in detail_candidates:
                            detail_bucket = get_bucket(statement_name, main_tab, sub_tab, detail_tab)
                            if not detail_bucket:
                                continue
                            lines.append(build_sheet_line(detail_bucket, "detail", detail_tab, note_no=note_no, main_tab=main_tab, sub_tab=sub_tab, detail_tab=detail_tab))
                            note_no += 1
                return lines

            def abs_bucket_total(statement_name: str, main_tab: str) -> tuple[float, float]:
                bucket = get_bucket(statement_name, main_tab, "", "") or {}
                return (
                    abs(float(bucket.get("opening_net", 0.0) or 0.0)),
                    abs(float(bucket.get("closing_net", 0.0) or 0.0)),
                )

            assets_opening, assets_closing = abs_bucket_total("المركز المالي", "الأصول")
            liabilities_opening, liabilities_closing = abs_bucket_total("المركز المالي", "الخصوم")
            equity_opening, equity_closing = abs_bucket_total("المركز المالي", "حقوق الملكية")
            revenues_opening, revenues_closing = abs_bucket_total("قائمة الدخل", "الإيرادات")
            expenses_opening, expenses_closing = abs_bucket_total("قائمة الدخل", "المصروفات")

            balance_lines = build_statement_lines("المركز المالي", ["الأصول", "الخصوم", "حقوق الملكية"])
            income_lines = build_statement_lines("قائمة الدخل", ["الإيرادات", "المصروفات"])

            balance_sheet = {
                "statement_name": "المركز المالي",
                "sections": [
                    {"title": "الأصول", "lines": [line for line in balance_lines if line["main_tab"] == "الأصول"]},
                    {"title": "الخصوم", "lines": [line for line in balance_lines if line["main_tab"] == "الخصوم"]},
                    {"title": "حقوق الملكية", "lines": [line for line in balance_lines if line["main_tab"] == "حقوق الملكية"]},
                ],
                "sheet_lines": balance_lines,
                "summary": {
                    "assets_opening": self._format_numeric_value(assets_opening),
                    "assets_closing": self._format_numeric_value(assets_closing),
                    "liabilities_equity_opening": self._format_numeric_value(liabilities_opening + equity_opening),
                    "liabilities_equity_closing": self._format_numeric_value(liabilities_closing + equity_closing),
                    "opening_difference": self._format_numeric_value(assets_opening - (liabilities_opening + equity_opening)),
                    "closing_difference": self._format_numeric_value(assets_closing - (liabilities_closing + equity_closing)),
                    "opening_status": "متوازن" if math.isclose(assets_opening, liabilities_opening + equity_opening, abs_tol=0.005) else "غير متوازن",
                    "closing_status": "متوازن" if math.isclose(assets_closing, liabilities_closing + equity_closing, abs_tol=0.005) else "غير متوازن",
                },
            }

            income_statement = {
                "statement_name": "قائمة الدخل",
                "sections": [
                    {"title": "الإيرادات", "lines": [line for line in income_lines if line["main_tab"] == "الإيرادات"]},
                    {"title": "المصروفات", "lines": [line for line in income_lines if line["main_tab"] == "المصروفات"]},
                ],
                "sheet_lines": income_lines,
                "summary": {
                    "revenues_opening": self._format_numeric_value(revenues_opening),
                    "revenues_closing": self._format_numeric_value(revenues_closing),
                    "expenses_opening": self._format_numeric_value(expenses_opening),
                    "expenses_closing": self._format_numeric_value(expenses_closing),
                    "net_result_opening": self._format_numeric_value(revenues_opening - expenses_opening),
                    "net_result_closing": self._format_numeric_value(revenues_closing - expenses_closing),
                    "opening_result_label": "ربح" if (revenues_opening - expenses_opening) >= 0 else "خسارة",
                    "closing_result_label": "ربح" if (revenues_closing - expenses_closing) >= 0 else "خسارة",
                },
            }

            overview_cards = [
                {"title": "الأصول", "opening": self._format_numeric_value(assets_opening), "closing": self._format_numeric_value(assets_closing), "status": balance_sheet["summary"]["closing_status"]},
                {"title": "الخصوم وحقوق الملكية", "opening": self._format_numeric_value(liabilities_opening + equity_opening), "closing": self._format_numeric_value(liabilities_closing + equity_closing), "status": balance_sheet["summary"]["closing_status"]},
                {"title": "الإيرادات", "opening": self._format_numeric_value(revenues_opening), "closing": self._format_numeric_value(revenues_closing), "status": income_statement["summary"]["closing_result_label"]},
                {"title": "المصروفات", "opening": self._format_numeric_value(expenses_opening), "closing": self._format_numeric_value(expenses_closing), "status": income_statement["summary"]["closing_result_label"]},
            ]

            return {
                "available": True,
                "overview_cards": overview_cards,
                "balance_sheet": balance_sheet,
                "income_statement": income_statement,
                "notes": [
                    "هذه الشيتات ما زالت داخلية للمراجعة وليست مخرجات نهائية للطباعة.",
                    "أرقام الإيضاحات الحالية تمهيدية فقط لتهيئة شكل العرض داخل شيتات القوائم.",
                    "القيم الظاهرة تعتمد على الصافي الافتتاحي والصافي الختامي لكل مسار تبويب، وهي مخصصة للمراجعة الداخلية قبل بناء القوائم والإيضاحات النهائية.",
                ],
            }

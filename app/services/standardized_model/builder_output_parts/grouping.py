from __future__ import annotations

from typing import Any


class StandardizedModelOutputGroupingMixin:
    def _group_standardized_rows(self, standardized_rows: list[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[tuple[str, str, str, str], dict[str, Any]]]:
        grouped: dict[str, dict[str, Any]] = {}
        hierarchy_grouped: dict[tuple[str, str, str, str], dict[str, Any]] = {}

        def ensure_hierarchy_bucket(statement_tab: str, main_tab: str, sub_tab: str, detail_tab: str) -> dict[str, Any]:
            key = (statement_tab, main_tab, sub_tab, detail_tab)
            bucket = hierarchy_grouped.get(key)
            if bucket is None:
                bucket = {
                    "statement_tab": statement_tab,
                    "main_tab": main_tab,
                    "sub_tab": sub_tab,
                    "detail_tab": detail_tab,
                    "row_count": 0,
                    "opening_debit": 0.0,
                    "opening_credit": 0.0,
                    "period_debit": 0.0,
                    "period_credit": 0.0,
                    "closing_debit": 0.0,
                    "closing_credit": 0.0,
                    "opening_net": 0.0,
                    "closing_net": 0.0,
                }
                hierarchy_grouped[key] = bucket
            return bucket

        def accumulate_bucket(bucket: dict[str, Any], row: dict[str, Any]) -> None:
            bucket["row_count"] += 1
            for key in ["opening_debit", "opening_credit", "period_debit", "period_credit", "closing_debit", "closing_credit"]:
                bucket[key] += float(row[key])
            bucket["opening_net"] += float(row["opening_debit"]) - float(row["opening_credit"])
            bucket["closing_net"] += float(row["closing_debit"]) - float(row["closing_credit"])

        for row in standardized_rows:
            group_key = f"{row['statement_tab']}||{row['main_tab']}||{row['sub_tab']}||{row['detail_tab']}"
            bucket = grouped.setdefault(group_key, {
                "statement_tab": row["statement_tab"],
                "main_tab": row["main_tab"],
                "sub_tab": row["sub_tab"],
                "detail_tab": row["detail_tab"],
                "account_tab": row["account_tab"],
                "row_count": 0,
                "opening_debit": 0.0,
                "opening_credit": 0.0,
                "period_debit": 0.0,
                "period_credit": 0.0,
                "closing_debit": 0.0,
                "closing_credit": 0.0,
            })
            bucket["row_count"] += 1
            for key in ["opening_debit", "opening_credit", "period_debit", "period_credit", "closing_debit", "closing_credit"]:
                bucket[key] += float(row[key])

            accumulate_bucket(ensure_hierarchy_bucket(row["statement_tab"], "", "", ""), row)
            accumulate_bucket(ensure_hierarchy_bucket(row["statement_tab"], row["main_tab"], "", ""), row)
            accumulate_bucket(ensure_hierarchy_bucket(row["statement_tab"], row["main_tab"], row["sub_tab"], ""), row)
            accumulate_bucket(ensure_hierarchy_bucket(row["statement_tab"], row["main_tab"], row["sub_tab"], row["detail_tab"]), row)

        return grouped, hierarchy_grouped

    def _build_standardized_categorized_results(self, grouped: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        results = []
        for bucket in grouped.values():
            results.append({
                "statement_tab": bucket["statement_tab"],
                "main_tab": bucket["main_tab"],
                "sub_tab": bucket["sub_tab"],
                "detail_tab": bucket["detail_tab"],
                "account_tab": bucket["account_tab"],
                "row_count": bucket["row_count"],
                "opening_debit": self._format_numeric_value(bucket["opening_debit"]),
                "opening_credit": self._format_numeric_value(bucket["opening_credit"]),
                "period_debit": self._format_numeric_value(bucket["period_debit"]),
                "period_credit": self._format_numeric_value(bucket["period_credit"]),
                "closing_debit": self._format_numeric_value(bucket["closing_debit"]),
                "closing_credit": self._format_numeric_value(bucket["closing_credit"]),
            })
        results.sort(key=lambda item: (item["statement_tab"] == "غير مبوب", item["statement_tab"], item["main_tab"], item["sub_tab"], item["detail_tab"]))
        return results

    def _build_standardized_pivot_rows(self, hierarchy_grouped: dict[tuple[str, str, str, str], dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
        def hierarchy_sort_key(item: dict[str, Any]) -> tuple:
            level_order = {"statement": 0, "main": 1, "sub": 2, "detail": 3}
            return (
                item["statement_tab"] == "غير مبوب",
                item["statement_tab"],
                item["main_tab"] or "",
                item["sub_tab"] or "",
                item["detail_tab"] or "",
                level_order.get(item["level"], 9),
            )

        pivot_rows: list[dict[str, Any]] = []
        for bucket in hierarchy_grouped.values():
            statement_tab = str(bucket["statement_tab"])
            main_tab = str(bucket["main_tab"])
            sub_tab = str(bucket["sub_tab"])
            detail_tab = str(bucket["detail_tab"])
            if not main_tab:
                level = "statement"
                label = statement_tab
            elif not sub_tab:
                level = "main"
                label = main_tab
            elif not detail_tab:
                level = "sub"
                label = sub_tab
            else:
                level = "detail"
                label = detail_tab
            opening_net = float(bucket["opening_net"])
            closing_net = float(bucket["closing_net"])
            pivot_rows.append({
                "level": level,
                "level_label": label,
                "statement_tab": statement_tab,
                "main_tab": main_tab,
                "sub_tab": sub_tab,
                "detail_tab": detail_tab,
                "row_count": int(bucket["row_count"]),
                "opening_net": self._format_numeric_value(opening_net),
                "opening_net_side": "مدين" if opening_net > 0 else "دائن" if opening_net < 0 else "متعادل",
                "closing_net": self._format_numeric_value(closing_net),
                "closing_net_side": "مدين" if closing_net > 0 else "دائن" if closing_net < 0 else "متعادل",
                "opening_debit": self._format_numeric_value(bucket["opening_debit"]),
                "opening_credit": self._format_numeric_value(bucket["opening_credit"]),
                "closing_debit": self._format_numeric_value(bucket["closing_debit"]),
                "closing_credit": self._format_numeric_value(bucket["closing_credit"]),
                "indent_class": f"pivot-level-{level}",
            })
        pivot_rows.sort(key=hierarchy_sort_key)
        pivot_summary = {
            "statement_count": len([row for row in pivot_rows if row["level"] == "statement"]),
            "main_count": len([row for row in pivot_rows if row["level"] == "main"]),
            "sub_count": len([row for row in pivot_rows if row["level"] == "sub"]),
            "detail_count": len([row for row in pivot_rows if row["level"] == "detail"]),
        }
        return pivot_rows, pivot_summary

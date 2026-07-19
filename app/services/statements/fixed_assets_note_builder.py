from __future__ import annotations

from collections import defaultdict
from typing import Any

from .base import StatementFormattingMixin


class FixedAssetsNoteBuilder(StatementFormattingMixin):
    ASSET_DETAIL_TABS = {"أصول ثابتة", "مجمع إهلاك"}

    def _normalize_asset_class(self, value: str) -> str:
        cleaned = str(value or "").strip()
        if not cleaned:
            return "إجمالي الأصول الثابتة"
        prefixes = ["مجمع إهلاك ", "مجمع الاستهلاك ", "استهلاك متراكم ", "اهلاك متراكم "]
        for prefix in prefixes:
            if cleaned.startswith(prefix):
                candidate = cleaned[len(prefix):].strip()
                if candidate:
                    return candidate
        return cleaned

    def build(self, standard_model: dict[str, Any] | None, notes_payload: dict[str, Any]) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        asset_map: dict[str, dict[str, float]] = defaultdict(lambda: {
            "opening_cost": 0.0,
            "closing_cost": 0.0,
            "depreciation_opening": 0.0,
            "depreciation_closing": 0.0,
            "source_rows": 0.0,
        })

        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() != "الأصول":
                continue
            if str(row.get("sub_tab") or "").strip() != "غير متداولة":
                continue
            detail_tab = str(row.get("detail_tab") or "").strip()
            if detail_tab not in self.ASSET_DETAIL_TABS:
                continue
            raw_name = str(row.get("account_name") or row.get("account_display") or "إجمالي الأصول الثابتة").strip() or "إجمالي الأصول الثابتة"
            asset_class = self._normalize_asset_class(raw_name)
            opening_value = self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))
            closing_value = self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))
            asset_map[asset_class]["source_rows"] += 1
            if detail_tab == "مجمع إهلاك":
                asset_map[asset_class]["depreciation_opening"] += abs(opening_value)
                asset_map[asset_class]["depreciation_closing"] += abs(closing_value)
            else:
                asset_map[asset_class]["opening_cost"] += opening_value
                asset_map[asset_class]["closing_cost"] += closing_value

        rendered_rows = []
        total_cost_opening = total_additions = total_disposals = total_cost_closing = 0.0
        total_dep_opening = total_dep_period = total_dep_closing = 0.0
        total_nbv_opening = total_nbv_closing = 0.0

        for asset_class, totals in sorted(asset_map.items()):
            opening_cost = totals["opening_cost"]
            closing_cost = totals["closing_cost"]
            depreciation_opening = totals["depreciation_opening"]
            depreciation_closing = totals["depreciation_closing"]
            if all(abs(value) < 1e-9 for value in [opening_cost, closing_cost, depreciation_opening, depreciation_closing]):
                continue
            additions = max(closing_cost - opening_cost, 0.0)
            disposals = max(opening_cost - closing_cost, 0.0)
            depreciation_period = max(depreciation_closing - depreciation_opening, 0.0)
            net_book_opening = opening_cost - depreciation_opening
            net_book_closing = closing_cost - depreciation_closing
            total_cost_opening += opening_cost
            total_additions += additions
            total_disposals += disposals
            total_cost_closing += closing_cost
            total_dep_opening += depreciation_opening
            total_dep_period += depreciation_period
            total_dep_closing += depreciation_closing
            total_nbv_opening += net_book_opening
            total_nbv_closing += net_book_closing
            rendered_rows.append({
                "asset_class": asset_class,
                "source_row_count": int(totals["source_rows"]),
                "cost_opening": self.format_amount(abs(opening_cost)),
                "additions": self.format_amount(abs(additions)),
                "disposals": self.format_amount(abs(disposals)),
                "cost_closing": self.format_amount(abs(closing_cost)),
                "depreciation_opening": self.format_amount(abs(depreciation_opening)),
                "depreciation_period": self.format_amount(abs(depreciation_period)),
                "depreciation_closing": self.format_amount(abs(depreciation_closing)),
                "net_book_opening": self.format_amount(abs(net_book_opening)),
                "net_book_closing": self.format_amount(abs(net_book_closing)),
                "cost_opening_value": opening_cost,
                "additions_value": additions,
                "disposals_value": disposals,
                "cost_closing_value": closing_cost,
                "depreciation_opening_value": depreciation_opening,
                "depreciation_period_value": depreciation_period,
                "depreciation_closing_value": depreciation_closing,
                "net_book_opening_value": net_book_opening,
                "net_book_closing_value": net_book_closing,
            })

        return {
            "available": notes_payload.get("available", False),
            "title": "إيضاح الأصول الثابتة",
            "description": "يعرض هذا الإيضاح التكلفة ومجمع الإهلاك والقيمة الدفترية اعتمادًا على التبويب النهائي للحسابات غير المتداولة.",
            "rows": rendered_rows,
            "summary": {
                "cost_opening": self.format_amount(abs(total_cost_opening)),
                "additions": self.format_amount(abs(total_additions)),
                "disposals": self.format_amount(abs(total_disposals)),
                "cost_closing": self.format_amount(abs(total_cost_closing)),
                "depreciation_opening": self.format_amount(abs(total_dep_opening)),
                "depreciation_period": self.format_amount(abs(total_dep_period)),
                "depreciation_closing": self.format_amount(abs(total_dep_closing)),
                "net_book_opening": self.format_amount(abs(total_nbv_opening)),
                "net_book_closing": self.format_amount(abs(total_nbv_closing)),
                "net_book_opening_value": total_nbv_opening,
                "net_book_closing_value": total_nbv_closing,
                "source_row_count": sum(int(row["source_row_count"]) for row in rendered_rows),
            },
            "notes": [
                "عنوان الإيضاح يأتي من المستوى الثالث، بينما تفاصيله تأتي من الحسابات الواقعة تحته في النموذج المعياري.",
                'الحسابات المصنفة تحت "مجمع إهلاك" تعامل كبند مقابل للأصول وتخصم من تكلفة الأصول للوصول إلى الصافي.',
                "الإضافات والاستبعادات المعروضة هنا تمثل صافي التغير المستنتج من أول الفترة وآخرها ما لم تتوفر حركة أصلية تفصيلية مستقلة.",
            ],
        }

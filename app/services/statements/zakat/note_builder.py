from __future__ import annotations

from typing import Any

from ..base import StatementFormattingMixin


class ZakatNoteBuilder(StatementFormattingMixin):
    def build(self, engagement_file, notes_payload: dict[str, Any], adjusted_profit: dict[str, Any] | None = None, zakat_base: dict[str, Any] | None = None) -> dict[str, Any]:
        tax_profile = getattr(engagement_file, "tax_profile", "zakat") or "zakat"
        if tax_profile not in {"zakat", "mixed"}:
            return {
                "available": False,
                "title": "إيضاح الزكاة",
                "period_start": "",
                "period_end": "",
                "day_count": 0,
                "zakat_ratio": "",
                "zakat_base": "",
                "zakat_due": "",
                "provision_opening": "",
                "provision_closing": "",
                "notes": [
                    "الملف الضريبي الحالي لا يفعّل إيضاح الزكاة لهذا الملف.",
                    "يمكن تغيير ذلك من بيانات الملف عند الحاجة.",
                ],
            }
        zakat_base = zakat_base or {}
        note = next((item for item in notes_payload.get("financial_position", []) if item.get("key") == "zakat-provision"), None) or {}
        opening_provision = self.to_float(note.get("opening_total_value"))
        closing_provision = self.to_float(note.get("closing_total_value"))
        return {
            "available": bool(notes_payload.get("available", False)),
            "title": "إيضاح الزكاة",
            "period_start": zakat_base.get("period_start") or "",
            "period_end": zakat_base.get("period_end") or "",
            "day_count": zakat_base.get("day_count") or 0,
            "zakat_ratio": zakat_base.get("zakat_rate") or "",
            "zakat_base": zakat_base.get("zakat_base_final") or "",
            "zakat_due": zakat_base.get("zakat_due") or "",
            "zakat_due_recognized_in_bs": zakat_base.get("zakat_due_recognized_in_bs") or "",
            "provision_opening": self.format_amount(abs(opening_provision)),
            "provision_closing": self.format_amount(abs(closing_provision)),
            "adjusted_profit": adjusted_profit.get("adjusted_profit") if adjusted_profit else "",
            "notes": [
                "يبين هذا الإيضاح الربط بين الربح المعدل والوعاء الزكوي والزكاة المستحقة للفترة.",
                "عند كون الزكاة المحسوبة أقل من أو تساوي صفرًا، يُعرض أثر المركز المالي بصفر التزام زكوي.",
                "فروق القيمة العادلة والدخل الشامل الآخر تستبعد زكويًا حتى تتحقق عند البيع أو الإقفال المحقق.",
            ],
        }

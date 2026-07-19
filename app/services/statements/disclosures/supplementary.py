from __future__ import annotations

from datetime import date
from typing import Any

from ..base import StatementFormattingMixin


class SupplementaryDisclosuresBuilder(StatementFormattingMixin):
    EOS_KEYWORDS = ("نهاية الخدمة", "مكافأة", "ترك الخدمة")
    RELATED_PARTY_KEYWORDS = ("طرف ذو علاقة", "أطراف ذات علاقة", "شريك", "شركاء", "جاري شريك")
    CONTINGENCY_KEYWORDS = ("ضمان", "خطاب ضمان", "كفالة", "قضية", "دعوى", "مطالبة")
    CAPITAL_KEYWORDS = ("رأس المال", "علاوة الإصدار", "أسهم خزينة", "احتياطي")

    def _amount_pair(self, row: dict[str, Any]) -> tuple[float, float]:
        opening_side = str(row.get("opening_side") or "").strip()
        closing_side = str(row.get("closing_side") or "").strip()
        opening_balance = self.to_float(row.get("opening_balance"))
        closing_balance = self.to_float(row.get("closing_balance"))
        if not opening_side and abs(opening_balance) < 1e-9:
            opening_value = self.to_float(row.get("opening_debit")) - self.to_float(row.get("opening_credit"))
        else:
            opening_value = opening_balance if opening_side == "مدين" else -opening_balance if opening_side == "دائن" else opening_balance
        if not closing_side and abs(closing_balance) < 1e-9:
            closing_value = self.to_float(row.get("closing_debit")) - self.to_float(row.get("closing_credit"))
        else:
            closing_value = closing_balance if closing_side == "مدين" else -closing_balance if closing_side == "دائن" else closing_balance
        return opening_value, closing_value

    def _pool(self, row: dict[str, Any]) -> str:
        return " | ".join(str(row.get(key) or "") for key in ("statement_tab", "main_tab", "sub_tab", "detail_tab", "account_name", "account_display")).lower()

    def _build_end_of_service(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        opening_total = 0.0
        closing_total = 0.0
        for row in rows:
            pool = self._pool(row)
            if not any(token.lower() in pool for token in self.EOS_KEYWORDS):
                continue
            opening_value, closing_value = self._amount_pair(row)
            opening_total += abs(opening_value)
            closing_total += abs(closing_value)
        additions = max(closing_total - opening_total, 0.0)
        paid = max(opening_total - closing_total, 0.0)
        return {
            "key": "end-of-service-benefits",
            "note_number": 11,
            "title": "مخصص مكافأة نهاية الخدمة",
            "available": any(abs(v) > 1e-9 for v in (opening_total, closing_total, additions, paid)),
            "rows": [
                {"label": "الرصيد أول الفترة", "amount": self.format_amount(opening_total), "amount_value": opening_total},
                {"label": "المكون خلال الفترة", "amount": self.format_amount(additions), "amount_value": additions},
                {"label": "المسدد خلال الفترة", "amount": self.format_amount(paid), "amount_value": paid},
                {"label": "الرصيد آخر الفترة", "amount": self.format_amount(closing_total), "amount_value": closing_total},
            ],
            "notes": [
                "يبنى هذا الإيضاح آليًا من الحسابات المبوبة ذات الصلة بمكافأة نهاية الخدمة وحقوق الموظفين طويلة الأجل.",
                "عند غياب حسابات مخصصة لهذا البند سيظهر الإيضاح فارغًا حتى يستكمل التبويب أو تضاف قيود العمل ذات العلاقة.",
            ],
        }

    def _build_related_parties(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        detail_rows = []
        opening_total = 0.0
        closing_total = 0.0
        for row in rows:
            pool = self._pool(row)
            if not any(token.lower() in pool for token in self.RELATED_PARTY_KEYWORDS):
                continue
            opening_value, closing_value = self._amount_pair(row)
            movement = closing_value - opening_value
            opening_total += opening_value
            closing_total += closing_value
            detail_rows.append({
                "account_display": row.get("account_display") or row.get("account_name") or "-",
                "nature": "طرف ذو علاقة / شريك",
                "relationship_type": "تمويل / جاري",
                "opening_amount": self.format_signed_amount(opening_value),
                "movement_amount": self.format_signed_amount(movement),
                "closing_amount": self.format_signed_amount(closing_value),
            })
        return {
            "key": "related-parties",
            "note_number": 18,
            "title": "الأطراف ذات العلاقة",
            "available": bool(detail_rows),
            "rows": detail_rows,
            "opening_total": self.format_signed_amount(opening_total),
            "closing_total": self.format_signed_amount(closing_total),
            "notes": [
                "يعرض الإيضاح الحسابات التي تتضمن مؤشرات على وجود أرصدة أو معاملات مع الشركاء أو الأطراف ذات العلاقة وفق التبويب النهائي.",
                "يلزم الحكم المهني للمراجع لتأكيد ما إذا كانت جميع البنود الملتقطة تمثل أطرافًا ذات علاقة فعليًا أو تحتاج إعادة تبويب أدق.",
            ],
        }

    def _build_tax_position(self, engagement_file, zakat_payload: dict[str, Any] | None) -> dict[str, Any]:
        period_end = getattr(engagement_file, "period_end", None)
        period_label = period_end.strftime("%d/%m/%Y") if isinstance(period_end, date) else (getattr(engagement_file, "fiscal_year_label", "") or "")
        tax_profile = getattr(engagement_file, "tax_profile", "zakat") or "zakat"
        due = (zakat_payload or {}).get("zakat_due_recognized_in_bs") or (zakat_payload or {}).get("zakat_due") or ""
        return {
            "key": "tax-position",
            "note_number": 19,
            "title": "الموقف الزكوي والضريبي",
            "available": True,
            "sections": [
                {"heading": "الملف الضريبي", "text": tax_profile},
                {"heading": "نهاية الفترة", "text": period_label or "بحسب بيانات الملف"},
                {"heading": "الرصيد المرتبط بالزكاة/الضريبة", "text": due or "يظهر وفق المخصصات والحسابات المبوبة ذات العلاقة في القوائم."},
                {"heading": "الوضع النظامي", "text": "تعرض هذه المسودة الرصيد المحاسبي فقط، ويستكمل الموقف النهائي وفق الربوط أو الشهادات أو المستجدات النظامية الفعلية."},
            ],
        }

    def _build_capital_structure(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        detail_rows = []
        total = 0.0
        for row in rows:
            if str(row.get("statement_tab") or "").strip() != "المركز المالي":
                continue
            if str(row.get("main_tab") or "").strip() != "حقوق الملكية":
                continue
            pool = self._pool(row)
            if not any(token.lower() in pool for token in self.CAPITAL_KEYWORDS):
                continue
            _opening, closing = self._amount_pair(row)
            closing_abs = abs(closing)
            if abs(closing_abs) < 1e-9:
                continue
            total += closing_abs
            detail_rows.append({
                "label": row.get("account_display") or row.get("account_name") or row.get("detail_tab") or "بند حقوق ملكية",
                "amount": self.format_amount(closing_abs),
                "amount_value": closing_abs,
            })
        return {
            "key": "capital-structure",
            "note_number": 20,
            "title": "هيكل رأس المال وحقوق الملكية",
            "available": bool(detail_rows),
            "rows": detail_rows,
            "total": self.format_amount(total),
            "total_value": total,
            "notes": [
                "يعرض هذا الإيضاح البنود الرئيسة لحقوق الملكية كما ظهرت في قائمة المركز المالي وقائمة التغيرات في حقوق الملكية.",
                "قد تحتاج بعض البنود إلى إعادة تسمية أو دمج بحسب سياسة العرض النهائية للمنشأة.",
            ],
        }

    def _build_contingencies(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        flagged = []
        for row in rows:
            pool = self._pool(row)
            if not any(token.lower() in pool for token in self.CONTINGENCY_KEYWORDS):
                continue
            _opening, closing = self._amount_pair(row)
            flagged.append({
                "label": row.get("account_display") or row.get("account_name") or row.get("detail_tab") or "بند محتمل",
                "amount": self.format_signed_amount(closing),
                "amount_value": closing,
            })
        return {
            "key": "contingencies",
            "note_number": 21,
            "title": "الالتزامات المحتملة والضمانات",
            "available": True,
            "rows": flagged,
            "notes": [
                "تُعرض هنا البنود التي تحمل مؤشرات على وجود ضمانات أو مطالبات أو التزامات محتملة وفق التبويب الحالي.",
                "غياب بنود في هذا الإيضاح لا يعني بالضرورة عدم وجود التزام محتمل؛ بل قد يتطلب الأمر استكمال الإفصاح النصي من المراجع.",
            ],
        }

    def _build_subsequent_events(self, engagement_file) -> dict[str, Any]:
        updated_at = getattr(engagement_file, "updated_at", None)
        updated_label = updated_at.strftime("%Y-%m-%d %H:%M") if hasattr(updated_at, "strftime") else "غير متاح"
        return {
            "key": "subsequent-events",
            "note_number": 22,
            "title": "الأحداث اللاحقة واعتماد القوائم",
            "available": True,
            "sections": [
                {"heading": "آخر تحديث معروف", "text": updated_label},
                {"heading": "الأحداث اللاحقة", "text": "تتطلب هذه المسودة تأكيد المراجع حول وجود أحداث لاحقة معدلة أو غير معدلة قبل اعتماد النسخة النهائية."},
                {"heading": "اعتماد القوائم", "text": "هذه النسخة تمثل مسودة عمل داخلية حتى يتم اعتمادها نهائيًا وفق إجراءات المراجعة والجودة المعمول بها."},
            ],
        }

    def _build_risk_management(self, notes_payload: dict[str, Any]) -> dict[str, Any]:
        cash_note = next((item for item in notes_payload.get("financial_position", []) if item.get("key") == "cash-and-cash-equivalents"), {})
        receivables_note = next((item for item in notes_payload.get("financial_position", []) if item.get("key") == "trade-receivables"), {})
        payables_note = next((item for item in notes_payload.get("financial_position", []) if item.get("key") == "trade-payables"), {})
        return {
            "key": "financial-risk-management",
            "note_number": 23,
            "title": "إدارة مخاطر الأدوات المالية",
            "available": True,
            "sections": [
                {"heading": "مخاطر الائتمان", "text": f"يرتبط التعرض الرئيس بمخاطر الائتمان ببنود الذمم المدينة التي بلغ رصيدها الظاهر في الإيضاحات {receivables_note.get('closing_total') or '-'} ."},
                {"heading": "مخاطر السيولة", "text": f"يرتبط التعرض الرئيس بمخاطر السيولة بالذمم الدائنة والأرصدة الأخرى، ويظهر رصيدها المجمع في الإيضاحات بمبلغ {payables_note.get('closing_total') or '-'} ."},
                {"heading": "مخاطر النقدية", "text": f"يرتبط بند النقد وما في حكمه المعروض في الإيضاحات بمبلغ {cash_note.get('closing_total') or '-'} بقدرة المنشأة على إدارة السيولة اليومية والالتزامات قصيرة الأجل."},
            ],
        }

    def build(self, engagement_file, standard_model: dict[str, Any] | None, zakat_payload: dict[str, Any] | None = None, notes_payload: dict[str, Any] | None = None) -> dict[str, Any]:
        rows = (standard_model or {}).get("rows", []) if standard_model else []
        notes_payload = notes_payload or {"financial_position": [], "income_statement": []}
        notes = [
            self._build_end_of_service(rows),
            self._build_related_parties(rows),
            self._build_tax_position(engagement_file, zakat_payload),
            self._build_capital_structure(rows),
            self._build_contingencies(rows),
            self._build_subsequent_events(engagement_file),
            self._build_risk_management(notes_payload),
        ]
        visible_notes = [note for note in notes if note.get("available")]
        return {
            "available": bool(standard_model and standard_model.get("available")),
            "notes": notes,
            "summary": {
                "count": len(visible_notes),
            },
        }

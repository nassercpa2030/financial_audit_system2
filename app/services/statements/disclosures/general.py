from __future__ import annotations

from datetime import date
from typing import Any

from ..base import StatementFormattingMixin


FRAMEWORK_LABELS = {
    "SOCPA_IFRS": "المعايير الدولية للتقرير المالي المعتمدة في المملكة العربية السعودية (SOCPA IFRS)",
    "IFRS_FOR_SMES": "المعيار الدولي للتقرير المالي للمنشآت الصغيرة والمتوسطة المعتمد في المملكة العربية السعودية",
    "SOCPA_LOCAL": "المعايير المحاسبية المحلية المعتمدة",
}


class GeneralDisclosuresBuilder(StatementFormattingMixin):
    def _format_period_end(self, engagement_file) -> str:
        period_end = getattr(engagement_file, "period_end", None)
        if isinstance(period_end, date):
            return period_end.strftime("%d/%m/%Y")
        return getattr(engagement_file, "fiscal_year_label", "") or ""

    def _text(self, obj: Any, *attrs: str, default: str = "-") -> str:
        for attr in attrs:
            value = getattr(obj, attr, None)
            if value not in {None, ""}:
                return str(value)
        return default

    def build(self, engagement_file, standard_model: dict[str, Any] | None, notes_payload: dict[str, Any]) -> dict[str, Any]:
        client = getattr(engagement_file, "client", None)
        client_name = self._text(engagement_file, "client_name", default="")
        if client_name == "" or client_name == "-":
            client_name = self._text(client, "name_ar", "name", default="المنشأة")
        period_end_label = self._format_period_end(engagement_file)
        framework_code = getattr(engagement_file, "reporting_framework", "SOCPA_IFRS") or "SOCPA_IFRS"
        framework_label = FRAMEWORK_LABELS.get(framework_code, framework_code)
        tax_profile = getattr(engagement_file, "tax_profile", "zakat") or "zakat"
        country_code = getattr(engagement_file, "country_code", "SA") or "SA"
        comparative_enabled = bool(getattr(engagement_file, "show_comparative_columns", False))
        reviewer_name = getattr(engagement_file, "reviewer_name", "") or "-"
        manager_name = getattr(engagement_file, "audit_manager_name", "") or "-"
        legal_form = self._text(client, "legal_form", "legal_form_ar", default="بحسب السجل والبيانات المتاحة")
        commercial_registration = self._text(client, "commercial_registration", "commercial_registration_number", default="غير متاح")
        activity = self._text(client, "activity", "activity_ar", default="وفق نشاط المنشأة وبيانات الملف")

        notes = [
            {
                "key": "general-information",
                "note_number": 1,
                "title": "المعلومات العامة عن المنشأة",
                "sections": [
                    {"heading": "اسم المنشأة", "text": client_name},
                    {"heading": "الشكل القانوني", "text": legal_form},
                    {"heading": "السجل التجاري", "text": commercial_registration},
                    {"heading": "النشاط", "text": activity},
                    {"heading": "تاريخ القوائم", "text": period_end_label or "بحسب نهاية الفترة المحددة في بيانات الملف"},
                    {"heading": "الدولة / البيئة النظامية", "text": country_code},
                ],
            },
            {
                "key": "basis-of-preparation",
                "note_number": 2,
                "title": "أسس الإعداد والسياسات المحاسبية الهامة",
                "sections": [
                    {"heading": "بيان الالتزام", "text": f"أُعدت القوائم المالية وفق {framework_label}، وبالاعتماد على التبويب النهائي للحسابات والإيضاحات المرتبطة به."},
                    {"heading": "أساس القياس", "text": "أُعدت القوائم على أساس الاستحقاق، وبوجه عام على أساس التكلفة التاريخية ما لم يقتضِ الإفصاح خلاف ذلك."},
                    {"heading": "الاستمرارية", "text": "أُعدت القوائم المالية على فرض الاستمرارية ما لم تظهر مؤشرات جوهرية تستدعي خلاف ذلك."},
                    {"heading": "عملة العرض", "text": "تعرض القوائم المالية بالريال السعودي ما لم يحدد الملف خلاف ذلك."},
                    {"heading": "الأرقام المقارنة", "text": "تم تفعيل الأعمدة المقارنة في هذا الملف ويُستخدم رصيد المقارنة من أعمدة الافتتاحي/المقارن في النموذج المعياري." if comparative_enabled else "الأعمدة المقارنة غير مفعلة حاليًا في هذا الملف."},
                ],
            },
            {
                "key": "significant-policies-and-estimates",
                "note_number": 3,
                "title": "الأحكام والتقديرات والافتراضات المحاسبية الهامة",
                "sections": [
                    {"heading": "الإيرادات", "text": "يعرض الإيراد وفق التبويب النهائي للحسابات مع دعم هيكل IFRS 18 لفصل نتائج التشغيل والاستثمار والتمويل."},
                    {"heading": "الأصول الثابتة", "text": "تعرض الأصول الثابتة بصافي القيمة الدفترية، ويُبنى إيضاحها الحركي من أرصدة التكلفة ومجمع الإهلاك في النموذج المعياري."},
                    {"heading": "الذمم والمخصصات", "text": "تصنف الذمم والمخصصات وفق التبويب النهائي للحسابات، ويعتمد تكوين المخصصات والأحكام الجوهرية على التقدير المهني للمراجع والبيانات المساندة."},
                    {"heading": "الزكاة والضريبة", "text": f"يعالج الملف الضريبي الحالي على أساس: {tax_profile}، وتُحتسب الزكاة/الضريبة وفق إعدادات الملف وفترته المعتمدة."},
                    {"heading": "الأحكام والتقديرات", "text": "تعتمد بعض البنود على حكم مهني وتقديرات مثل تصنيف الذمم، تقييم الحاجة إلى المخصصات، وربط بنود الإيضاحات ذات العلاقة."},
                    {"heading": "إدارة الملف", "text": f"المراجع المسؤول: {reviewer_name} | مدير المراجعة: {manager_name}"},
                ],
            },
        ]
        return {
            "available": bool(standard_model and standard_model.get("available")),
            "notes": notes,
            "summary": {
                "count": len(notes),
                "framework": framework_code,
                "framework_label": framework_label,
                "comparative_enabled": comparative_enabled,
            },
        }

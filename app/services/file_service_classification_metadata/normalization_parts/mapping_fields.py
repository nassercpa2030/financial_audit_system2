from __future__ import annotations


class ClassificationMappingFieldsMixin:
    def get_mapping_fields(self) -> list[dict[str, str | list[dict[str, str]]]]:
        return [
            {
                "group_key": "account",
                "group_label": "بيانات الحساب",
                "fields": [
                    {"key": "account_display", "label": "الحساب كما يظهر"},
                    {"key": "account_code", "label": "رقم الحساب"},
                    {"key": "account_name", "label": "اسم الحساب"},
                ],
            },
            {
                "group_key": "opening",
                "group_label": "الرصيد الافتتاحي",
                "fields": [
                    {"key": "opening_debit", "label": "مدين"},
                    {"key": "opening_credit", "label": "دائن"},
                ],
            },
            {
                "group_key": "period",
                "group_label": "حركات الفترة",
                "fields": [
                    {"key": "period_debit", "label": "مدين"},
                    {"key": "period_credit", "label": "دائن"},
                ],
            },
            {
                "group_key": "closing",
                "group_label": "الرصيد الختامي",
                "fields": [
                    {"key": "closing_debit", "label": "مدين"},
                    {"key": "closing_credit", "label": "دائن"},
                    {"key": "closing_balance", "label": "صافي / رصيد واحد"},
                ],
            },
            {
                "group_key": "classification",
                "group_label": "أعمدة التبويب الجاهز (اختياري)",
                "fields": [
                    {"key": "statement_tab", "label": "تبويب القائمة"},
                    {"key": "main_tab", "label": "التبويب الرئيسي"},
                    {"key": "sub_tab", "label": "المستوى الثاني"},
                    {"key": "detail_tab", "label": "المستوى الثالث"},
                ],
            },
        ]

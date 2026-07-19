from __future__ import annotations


class BalanceSheetHelperConstants:
    MAIN_ALIASES = {"الموجودات": "الأصول", "المطلوبات": "الخصوم"}
    MAIN_ORDER = ["الأصول", "الخصوم", "حقوق الملكية"]
    SUB_ORDERS = {
        "الأصول": ["متداولة", "غير متداولة"],
        "الخصوم": ["متداولة", "غير متداولة"],
        "حقوق الملكية": ["رأس المال", "احتياطيات", "أرباح مبقاة", "تسويات حقوق الملكية"],
    }
    TAX_DETAIL_LABEL = "زكاة وضريبة"
    RETAINED_GROUP_TITLE = "أرباح مبقاة"
    RETAINED_LINE_LABEL = "أرباح (خسائر) مبقاة"

from __future__ import annotations


class EquityColumnMixin:
    COLUMN_ORDER = [
        ("capital", "رأس المال"),
        ("share_premium", "علاوة الإصدار"),
        ("statutory_reserve", "الاحتياطي النظامي"),
        ("other_reserves", "الاحتياطيات الأخرى"),
        ("retained_earnings", "الأرباح المبقاة"),
        ("treasury_shares", "أسهم الخزينة"),
        ("fair_value_reserve", "احتياطي القيمة العادلة"),
    ]

    def _display_value(self, column_key: str, source_value: float) -> float:
        if column_key == "treasury_shares":
            return -abs(source_value)
        return -source_value

    def _classify_column(self, pool: str) -> str:
        normalized = pool.lower()
        if "علاوة الإصدار".lower() in normalized:
            return "share_premium"
        if "أسهم خزينة".lower() in normalized:
            return "treasury_shares"
        if any(token in normalized for token in ["قيمة عادلة".lower(), "القيمة العادلة".lower(), "إعادة تقييم".lower()]):
            return "fair_value_reserve"
        if "احتياطي نظامي".lower() in normalized:
            return "statutory_reserve"
        if "احتياطي".lower() in normalized:
            return "other_reserves"
        if any(token in normalized for token in ["أرباح مبقاة".lower(), "أرباح مرحلة".lower(), "نتائج سابقة".lower(), "أرباح (خسائر) مبقاة".lower()]):
            return "retained_earnings"
        return "capital"

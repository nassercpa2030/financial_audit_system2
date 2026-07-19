from __future__ import annotations

from .helpers import claim, contains_any


def classify_side(*, indices: list[int], field_sequence: list[str], normalized_headers: list[str], suggestions: dict[str, str], used_indices: set[int]) -> None:
    remaining = list(indices)
    explicit_rules = [
        (field_sequence[0], ['افتتاح', 'أول الفترة', 'اول الفترة', 'opening']),
        (field_sequence[1], ['حركة', 'الحركة', 'العمليات', 'period', 'movement']),
        (field_sequence[2], ['ختام', 'إغلاق', 'اغلاق', 'نهائي', 'الرصيد', 'closing']),
    ]
    for field_key, keywords in explicit_rules:
        for index in list(remaining):
            if contains_any(normalized_headers[index], keywords):
                claim(suggestions, used_indices, normalized_headers, field_key, index)
                remaining.remove(index)
                break
    for field_key in field_sequence:
        if field_key in suggestions:
            continue
        if remaining:
            claim(suggestions, used_indices, normalized_headers, field_key, remaining.pop(0))

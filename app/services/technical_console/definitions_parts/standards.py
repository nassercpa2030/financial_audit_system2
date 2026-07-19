from __future__ import annotations

from ..constants import DETAIL_STANDARD_HINTS, STANDARD_REFERENCES, STATEMENT_STANDARD_MAP


def list_standards(service) -> list[dict[str, object]]:
    return [
        {"id": index + 1, "public_code": f"STD-{index + 1:06d}", "code": item.code, "name_ar": item.name_ar, "scope": item.scope, "note": item.note}
        for index, item in enumerate(STANDARD_REFERENCES)
    ]


def resolve_standard_code(service, statement_name: str | None, main_tab: str | None, sub_tab: str | None, detail_tab: str | None) -> str:
    for candidate in [detail_tab, sub_tab, main_tab]:
        clean = str(candidate or "").strip()
        if not clean:
            continue
        for keywords, standard in DETAIL_STANDARD_HINTS:
            if any(keyword in clean for keyword in keywords):
                return standard
    for candidate in [statement_name, main_tab]:
        clean = str(candidate or "").strip()
        if clean and clean in STATEMENT_STANDARD_MAP:
            return STATEMENT_STANDARD_MAP[clean]
    return "IAS 1"

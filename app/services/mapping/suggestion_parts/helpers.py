from __future__ import annotations


def contains_any(header: str, keywords: list[str]) -> bool:
    return any(keyword in header for keyword in keywords)


def claim(suggestions: dict[str, str], used_indices: set[int], normalized_headers: list[str], field_key: str, index: int | None, *, reserve: bool = True) -> None:
    if index is None:
        return
    if index < 0 or index >= len(normalized_headers):
        return
    if reserve and index in used_indices:
        return
    suggestions[field_key] = str(index)
    if reserve:
        used_indices.add(index)

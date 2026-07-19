from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NoteGroupDefinition:
    key: str
    title: str
    detail_tabs: tuple[str, ...] = field(default_factory=tuple)
    sub_tabs: tuple[str, ...] = field(default_factory=tuple)
    main_tabs: tuple[str, ...] = field(default_factory=tuple)
    statement_name: str = ""
    account_keywords: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class NoteDefinition:
    key: str
    title: str
    statement_key: str
    note_number: int
    note_type: str = "aggregated"
    groups: tuple[NoteGroupDefinition, ...] = field(default_factory=tuple)
    description: str = ""

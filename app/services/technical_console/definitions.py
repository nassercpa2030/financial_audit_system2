from __future__ import annotations

from typing import Any

from .definitions_parts import classification_paths, standards, tree


class TechnicalConsoleDefinitionsMixin:
    def get_classification_path_for_edit(self, path_id: int | None):
        return classification_paths.get_classification_path_for_edit(self, path_id)

    def update_classification_path_overrides(self, path_id: int, payload: dict[str, Any], *, changed_by_label: str | None = None):
        return classification_paths.update_classification_path_overrides(self, path_id, payload, changed_by_label=changed_by_label)

    def list_classification_paths(self) -> list[dict[str, Any]]:
        return classification_paths.list_classification_paths(self)

    def list_definition_lines(self) -> list[dict[str, Any]]:
        return tree.list_definition_lines(self)

    def list_standards(self) -> list[dict[str, Any]]:
        return standards.list_standards(self)

    def resolve_standard_code(self, statement_name: str | None, main_tab: str | None, sub_tab: str | None, detail_tab: str | None) -> str:
        return standards.resolve_standard_code(self, statement_name, main_tab, sub_tab, detail_tab)

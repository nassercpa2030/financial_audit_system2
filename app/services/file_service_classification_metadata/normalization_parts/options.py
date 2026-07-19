from __future__ import annotations


class ClassificationOptionMapsMixin:
    def get_account_statement_options(self) -> list[str]:
        options = ['غير مبوب']
        for item in self._list_active_classification_paths():
            if item.statement_name not in options:
                options.append(item.statement_name)
        return options

    def get_account_main_tab_options(self) -> list[str]:
        options = ['غير مبوب']
        for item in self._list_active_classification_paths():
            if item.main_tab not in options:
                options.append(item.main_tab)
        return options

    def get_account_main_tab_map(self) -> dict[str, list[str]]:
        mapping: dict[str, list[str]] = {}
        for item in self._list_active_classification_paths():
            mapping.setdefault(item.statement_name, [])
            if item.main_tab not in mapping[item.statement_name]:
                mapping[item.statement_name].append(item.main_tab)
        mapping.setdefault("غير مبوب", ["غير مبوب"])
        return mapping

    def get_account_sub_tab_map(self) -> dict[str, list[str]]:
        mapping: dict[str, list[str]] = {}
        for item in self._list_active_classification_paths():
            mapping.setdefault(item.main_tab, ["غير محدد"])
            if item.sub_tab not in mapping[item.main_tab]:
                mapping[item.main_tab].append(item.sub_tab)
        mapping.setdefault("غير مبوب", ["غير محدد"])
        return mapping

    def _build_detail_key(self, main_tab: str, sub_tab: str) -> str:
        return f"{(main_tab or '').strip()}||{(sub_tab or '').strip()}"

    def get_account_detail_tab_map(self) -> dict[str, list[str]]:
        mapping: dict[str, list[str]] = {}
        for item in self._list_active_classification_paths():
            key = self._build_detail_key(item.main_tab, item.sub_tab)
            mapping.setdefault(key, ["غير محدد"])
            if item.detail_tab not in mapping[key]:
                mapping[key].append(item.detail_tab)
        mapping.setdefault(self._build_detail_key("غير مبوب", "غير محدد"), ["غير محدد"])
        return mapping

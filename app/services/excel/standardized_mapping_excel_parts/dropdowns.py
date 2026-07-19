from __future__ import annotations

from openpyxl.worksheet.datavalidation import DataValidation


def _build_dropdown_map_sheet(self, ws) -> None:
    statement_options = self.file_service.get_account_statement_options() if hasattr(self.file_service, "get_account_statement_options") else ["المركز المالي", "قائمة الدخل", "خارج القوائم"]
    main_options = self.file_service.get_account_main_tab_options() if hasattr(self.file_service, "get_account_main_tab_options") else ["الأصول", "الخصوم", "حقوق الملكية", "الإيرادات", "المصروفات"]
    sub_map = self.file_service.get_account_sub_tab_map() if hasattr(self.file_service, "get_account_sub_tab_map") else {}
    detail_map = self.file_service.get_account_detail_tab_map() if hasattr(self.file_service, "get_account_detail_tab_map") else {}
    settings_context = self.file_service.get_classification_settings_context() if hasattr(self.file_service, 'get_classification_settings_context') else {}
    hierarchy_rows = list(settings_context.get('paths') or [])

    ws.append(["قائمة", "رئيسي", "ثانٍ", "ثالث", "المفتاح الهرمي", "الحالة", "خيارات القائمة", "خيارات الرئيسي", "خيارات الثاني", "خيارات الثالث"])

    all_subs = []
    seen_subs = set()
    for values in sub_map.values():
        for value in values:
            if value not in seen_subs:
                seen_subs.add(value)
                all_subs.append(value)

    all_details = []
    seen_details = set()
    for values in detail_map.values():
        for value in values:
            if value not in seen_details:
                seen_details.add(value)
                all_details.append(value)

    max_len = max(len(hierarchy_rows), len(statement_options), len(main_options), len(all_subs), len(all_details), 1)
    for idx in range(max_len):
        path_row = hierarchy_rows[idx] if idx < len(hierarchy_rows) else {}
        main_value = str(path_row.get('main_tab') or '').strip()
        sub_value = str(path_row.get('sub_tab') or '').strip()
        ws.append([
            path_row.get('statement_name', ''),
            main_value,
            sub_value,
            path_row.get('detail_tab', ''),
            f"{main_value}||{sub_value}" if main_value and sub_value else '',
            'نشط' if path_row.get('is_active', True) else 'معطل',
            statement_options[idx] if idx < len(statement_options) else '',
            main_options[idx] if idx < len(main_options) else '',
            all_subs[idx] if idx < len(all_subs) else '',
            all_details[idx] if idx < len(all_details) else '',
        ])
    ws.freeze_panes = "A2"
    for col in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]:
        ws.column_dimensions[col].width = 22


def _attach_dropdowns(self, ws, total_row_index: int) -> None:
    statement_validation = DataValidation(type="list", formula1="='خريطة القوائم المنسدلة'!$G$2:$G$500", allow_blank=True)
    main_validation = DataValidation(type="list", formula1="='خريطة القوائم المنسدلة'!$H$2:$H$500", allow_blank=True)
    sub_validation = DataValidation(type="list", formula1="='خريطة القوائم المنسدلة'!$I$2:$I$800", allow_blank=True)
    detail_validation = DataValidation(type="list", formula1="='خريطة القوائم المنسدلة'!$J$2:$J$1200", allow_blank=True)
    ws.add_data_validation(statement_validation)
    ws.add_data_validation(main_validation)
    ws.add_data_validation(sub_validation)
    ws.add_data_validation(detail_validation)
    statement_validation.add(f"J2:J{max(total_row_index - 1, 2)}")
    main_validation.add(f"K2:K{max(total_row_index - 1, 2)}")
    sub_validation.add(f"L2:L{max(total_row_index - 1, 2)}")
    detail_validation.add(f"M2:M{max(total_row_index - 1, 2)}")


def _hide_metadata_columns(self, ws) -> None:
    ws.column_dimensions["O"].hidden = True

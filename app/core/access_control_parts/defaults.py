from .permission_groups import PERMISSION_GROUPS
from .role_codes import ROLE_AUDIT_MANAGER, ROLE_QUALITY, ROLE_REVIEWER, ROLE_SECRETARY, ROLE_SYSTEM_ADMIN

ALL_PERMISSIONS = [
    {'code': code, 'name_ar': name, 'group_key': group['key'], 'group_label': group['label']}
    for group in PERMISSION_GROUPS
    for code, name in group['permissions']
]

DEFAULT_ROLE_PERMISSION_CODES = {
    ROLE_REVIEWER: {
        'view_files_list','create_file','edit_file_basic','view_file_detail',
        'upload_trial_balance','replace_trial_balance','select_sheet','edit_header_row','approve_file_structure','view_trial_balance_preview',
        'view_mapping_screen','edit_mapping','use_auto_mapping','approve_mapping','reset_mapping',
        'view_initial_analysis','edit_row_exclusions','approve_row_exclusions','view_balance_summary',
        'view_standardized_model','edit_standardized_accounts','edit_main_tab','edit_sub_tab',
        'view_reviewer_notes','add_reviewer_note','edit_reviewer_note','view_manager_directions','view_quality_notes',
        'view_events','add_event','edit_event','link_event_to_item',
        'view_project_log','receive_notifications','play_notification_sound','show_popup_notifications',
        'view_reports','print_reports','export_pdf','export_excel'
    },
    ROLE_AUDIT_MANAGER: {
        'view_files_list','view_file_detail','view_trial_balance_preview','view_mapping_screen','view_initial_analysis','view_balance_summary',
        'view_standardized_model','approve_tabs','rebuild_standardized_model',
        'view_reviewer_notes','view_manager_directions','add_manager_direction','edit_manager_direction','close_manager_direction','view_quality_notes',
        'view_events','add_event','edit_event','close_event','link_event_to_item',
        'view_project_log','view_full_log','filter_log','receive_notifications','send_notifications','show_popup_notifications',
        'view_reports','print_reports','export_pdf','export_excel'
    },
    ROLE_QUALITY: {
        'view_files_list','view_file_detail','view_trial_balance_preview','view_initial_analysis','view_balance_summary','view_standardized_model',
        'view_reviewer_notes','view_manager_directions','view_quality_notes','add_quality_note','edit_quality_note','close_quality_note','reopen_quality_note',
        'view_events','add_event','edit_event','link_event_to_item',
        'view_project_log','view_full_log','filter_log','receive_notifications','send_notifications','show_popup_notifications',
        'view_reports','print_reports','export_pdf','export_excel'
    },
    ROLE_SECRETARY: {
        'view_files_list','create_file','edit_file_basic','view_file_detail',
        'view_reports','print_reports','export_pdf','export_excel'
    },
    ROLE_SYSTEM_ADMIN: {permission['code'] for permission in ALL_PERMISSIONS},
}

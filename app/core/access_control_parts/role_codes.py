ROLE_REVIEWER = 'reviewer'
ROLE_AUDIT_MANAGER = 'audit_manager'
ROLE_QUALITY = 'quality'
ROLE_SECRETARY = 'secretary'
ROLE_SYSTEM_ADMIN = 'system_admin'

DEFAULT_ROLES = [
    {'code': ROLE_REVIEWER, 'name_ar': 'مراجع', 'description': 'المستخدم التشغيلي الأساسي على الملف.'},
    {'code': ROLE_AUDIT_MANAGER, 'name_ar': 'مدير المراجعة', 'description': 'الإشراف والتوجيه واعتماد بعض المراحل.'},
    {'code': ROLE_QUALITY, 'name_ar': 'الجودة', 'description': 'فحص الجودة وإضافة الملاحظات وإعادة الفتح.'},
    {'code': ROLE_SECRETARY, 'name_ar': 'السكرتارية', 'description': 'العمل الإداري وطباعة التقارير لاحقًا.'},
    {'code': ROLE_SYSTEM_ADMIN, 'name_ar': 'مسؤول النظام', 'description': 'إدارة المستخدمين والأدوار والصلاحيات والإعدادات.'},
]

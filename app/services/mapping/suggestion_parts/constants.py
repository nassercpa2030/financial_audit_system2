COLUMN_MAPPING_FIELDS = [
    ("account_display", "عمود الحساب كما يظهر"),
    ("account_code", "عمود رقم الحساب"),
    ("account_name", "عمود اسم الحساب"),
    ("opening_debit", "عمود الرصيد الافتتاحي المدين"),
    ("opening_credit", "عمود الرصيد الافتتاحي الدائن"),
    ("period_debit", "عمود حركة الفترة المدين"),
    ("period_credit", "عمود حركة الفترة الدائن"),
    ("closing_debit", "عمود الرصيد النهائي المدين"),
    ("closing_credit", "عمود الرصيد النهائي الدائن"),
    ("closing_balance", "عمود الرصيد النهائي الصافي"),
    ("statement_tab", "عمود تبويب القائمة"),
    ("main_tab", "عمود التبويب الرئيسي"),
    ("sub_tab", "عمود المستوى الثاني"),
    ("detail_tab", "عمود المستوى الثالث"),
]

REQUIRED_ACCOUNTING_FIELDS = {
    "account_display",
    "account_code",
    "account_name",
    "opening_debit",
    "opening_credit",
    "period_debit",
    "period_credit",
    "closing_debit",
    "closing_credit",
    "closing_balance",
}

CLASSIFICATION_FIELDS = {"statement_tab", "main_tab", "sub_tab", "detail_tab"}

STATEMENT_NAME_EN_MAP = {
    "غير مبوب": "Unclassified",
    "المركز المالي": "Statement of Financial Position",
    "قائمة الدخل": "Statement of Profit or Loss",
    "قائمة الربح أو الخسارة": "Statement of Profit or Loss",
    "خارج القوائم": "Off-Statements",
}

MAIN_TAB_EN_MAP = {
    "غير مبوب": "Unclassified",
    "الأصول": "Assets",
    "الخصوم": "Liabilities",
    "حقوق الملكية": "Equity",
    "الإيرادات": "Revenue",
    "المصروفات": "Expenses",
    "حسابات خارجية": "Off-Balance Accounts",
}

SUB_TAB_EN_MAP = {
    "غير محدد": "Unspecified",
    "متداولة": "Current",
    "غير متداولة": "Non-current",
    "رأس المال": "Capital",
    "احتياطيات": "Reserves",
    "أرباح مبقاة": "Retained Earnings",
    "تسويات حقوق الملكية": "Equity Adjustments",
    "إيرادات تشغيلية": "Operating Revenue",
    "إيرادات أخرى": "Other Revenue",
    "تكلفة المبيعات": "Cost of Sales",
    "مصروفات تشغيلية": "Operating Expenses",
    "مصروفات إدارية وعمومية": "General and Administrative Expenses",
    "مصروفات تمويلية": "Finance Costs",
    "مصروفات أخرى": "Other Expenses",
    "مذكرات": "Memo Accounts",
    "تسويات": "Adjustments",
    "حسابات رقابية": "Control Accounts",
}

DETAIL_TAB_EN_MAP = {
    "غير محدد": "Unspecified",
    "نقدية": "Cash",
    "بنوك": "Banks",
    "عملاء": "Trade Receivables",
    "ذمم مدينة أخرى": "Other Receivables",
    "مخزون": "Inventory",
    "مصروفات مدفوعة مقدمًا": "Prepaid Expenses",
    "أصول متداولة أخرى": "Other Current Assets",
    "أصول ثابتة": "Property, Plant and Equipment",
    "مجمع إهلاك": "Accumulated Depreciation",
    "مشروعات تحت التنفيذ": "Projects Under Construction",
    "استثمارات": "Investments",
    "أصول غير ملموسة": "Intangible Assets",
    "أصول غير متداولة أخرى": "Other Non-current Assets",
    "موردون": "Trade Payables",
    "مصروفات مستحقة": "Accrued Expenses",
    "إيرادات مؤجلة": "Deferred Revenue",
    "زكاة وضريبة": "Zakat and Tax",
    "التزامات متداولة أخرى": "Other Current Liabilities",
    "قروض طويلة الأجل": "Long-term Loans",
    "مخصصات": "Provisions",
    "مكافأة نهاية الخدمة": "End-of-Service Benefits",
    "التزامات غير متداولة أخرى": "Other Non-current Liabilities",
    "رأس المال": "Capital",
    "احتياطي نظامي": "Statutory Reserve",
    "احتياطيات أخرى": "Other Reserves",
    "أرباح مبقاة": "Retained Earnings",
    "تعديلات سنوات سابقة": "Prior Years Adjustments",
    "تغيرات أخرى في حقوق الملكية": "Other Equity Changes",
    "مبيعات": "Sales",
    "إيرادات خدمات": "Service Revenue",
    "إيرادات عقود": "Contract Revenue",
    "إيرادات تشغيلية أخرى": "Other Operating Revenue",
    "أرباح بيع أصل": "Gain on Asset Disposal",
    "إيرادات استثمار": "Investment Income",
    "إيرادات أخرى": "Other Income",
    "تكلفة مباشرة": "Direct Cost",
    "تكلفة غير مباشرة": "Indirect Cost",
    "رواتب وأجور": "Salaries and Wages",
    "إيجارات": "Rent",
    "استهلاك": "Depreciation",
    "صيانة": "Maintenance",
    "تشغيل أخرى": "Other Operating Expenses",
    "رواتب إدارية": "Administrative Salaries",
    "إيجارات إدارية": "Administrative Rent",
    "قرطاسية واتصالات": "Stationery and Communications",
    "مهنية واستشارية": "Professional and Consulting Fees",
    "إدارية أخرى": "Other Administrative Expenses",
    "فوائد وتمويل": "Interest and Finance Costs",
    "رسوم بنكية": "Bank Charges",
    "خسائر بيع أصل": "Loss on Asset Disposal",
    "خسائر أخرى": "Other Losses",
    "حسابات مذكرية": "Memo Accounts",
    "تسويات معلقة": "Pending Adjustments",
    "حسابات رقابية": "Control Accounts",
}

def _translate(value: str | None, mapping: dict[str, str]) -> str | None:
    text = str(value or "").strip()
    return mapping.get(text) if text else None

def translate_statement_name_ar_to_en(value: str | None) -> str | None:
    return _translate(value, STATEMENT_NAME_EN_MAP)

def translate_main_tab_ar_to_en(value: str | None) -> str | None:
    return _translate(value, MAIN_TAB_EN_MAP)

def translate_sub_tab_ar_to_en(value: str | None) -> str | None:
    return _translate(value, SUB_TAB_EN_MAP)

def translate_detail_tab_ar_to_en(value: str | None) -> str | None:
    return _translate(value, DETAIL_TAB_EN_MAP)

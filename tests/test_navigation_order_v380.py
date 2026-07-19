from app.ui.file_navigation import FILE_NAV_ITEMS


def test_preliminary_statements_navigation_order_matches_spec():
    group = next(item for item in FILE_NAV_ITEMS if item["key"] == "preliminary-statements")
    labels = [child["label"] for child in group["children"]]
    assert labels == [
        "قائمة المركز المالي",
        "قائمة الربح أو الخسارة",
        "قائمة التدفقات النقدية",
        "قائمة التغيرات في حقوق الملكية",
        "إيضاحات المركز المالي",
        "إيضاحات قائمة الدخل",
        "إيضاح الأصول الثابتة",
        "إيضاح الزكاة",
        "تبويب الربح",
        "تبويب الربح المعدل",
    ]

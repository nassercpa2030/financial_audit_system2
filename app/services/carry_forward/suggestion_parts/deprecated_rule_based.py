from __future__ import annotations

import json

from app.models.engagement_file import EngagementFile


def get_rule_based_tab_suggestion_deprecated(service, account_name: str) -> dict[str, str] | None:
        normalized_name = service.classification_service.normalize_account_lookup_name(account_name)
        if not normalized_name:
            return None

        keyword_groups = [
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الأصول',
                'sub_tab': 'متداولة',
                'detail_tab': 'بنوك',
                'keywords': ['بنك', 'البنك', 'حساب جاري', 'جاري', 'مصرف'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'عالٍ',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الأصول',
                'sub_tab': 'متداولة',
                'detail_tab': 'نقدية',
                'keywords': ['صندوق', 'نقديه', 'نقدية', 'خزينه', 'خزينة'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الأصول',
                'sub_tab': 'متداولة',
                'detail_tab': 'عملاء',
                'keywords': ['عملاء', 'ذمم مدينه', 'ذمم مدينة', 'مدينون', 'مدينين'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الخصوم',
                'sub_tab': 'متداولة',
                'detail_tab': 'موردون',
                'keywords': ['موردون', 'موردين', 'ذمم دائنه', 'ذمم دائنة', 'دائنون', 'دائنين'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الخصوم',
                'sub_tab': 'غير متداولة',
                'detail_tab': 'مكافأة نهاية الخدمة',
                'keywords': ['مكافاه نهايه الخدمه', 'مكافأة نهاية الخدمة', 'نهايه الخدمه', 'نهاية الخدمة'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الخصوم',
                'sub_tab': 'متداولة',
                'detail_tab': 'زكاة وضريبة',
                'keywords': ['زكاه', 'زكاة', 'ضريبه', 'ضريبة', 'قيمه مضافه', 'قيمة مضافة', 'vat'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'عالٍ',
                'statement_tab': 'المركز المالي',
                'main_tab': 'الأصول',
                'sub_tab': 'غير متداولة',
                'detail_tab': 'أصول ثابتة',
                'keywords': ['اثاث', 'أثاث', 'سيارات', 'معدات', 'اجهزه', 'أجهزة', 'الات', 'آلات', 'مباني', 'اراضي', 'أراضي', 'اصول ثابته', 'أصول ثابتة', 'حاسب الي', 'حاسب آلي'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'الإيرادات',
                'sub_tab': 'إيرادات تشغيلية',
                'detail_tab': 'مبيعات',
                'keywords': ['مبيعات', 'ايرادات', 'إيرادات', 'دخل', 'مبيعات محليه', 'مبيعات محلية'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'المصروفات',
                'sub_tab': 'مصروفات تشغيلية',
                'detail_tab': 'استهلاك',
                'keywords': ['اهلاك', 'إهلاك', 'استهلاك'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'المصروفات',
                'sub_tab': 'مصروفات تمويلية',
                'detail_tab': 'رسوم بنكية',
                'keywords': ['رسوم بنكيه', 'رسوم بنكية', 'عمولات بنكيه', 'عمولات بنكية'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'متوسط',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'المصروفات',
                'sub_tab': 'مصروفات تمويلية',
                'detail_tab': 'فوائد وتمويل',
                'keywords': ['فوائد', 'تمويل', 'مرابحه', 'مرابحة'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'منخفض',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'المصروفات',
                'sub_tab': 'مصروفات إدارية وعمومية',
                'detail_tab': 'رواتب إدارية',
                'keywords': ['رواتب', 'اجور', 'أجور', 'مرتبات'],
            },
            {
                'source_label': 'قواعد تبويب ابتدائية',
                'confidence': 'منخفض',
                'statement_tab': 'قائمة الدخل',
                'main_tab': 'المصروفات',
                'sub_tab': 'مصروفات إدارية وعمومية',
                'detail_tab': 'إدارية أخرى',
                'keywords': ['مصروف', 'مصاريف'],
            },
        ]

        for rule in keyword_groups:
            if any(keyword in normalized_name for keyword in rule['keywords']):
                return service._normalize_account_tab_payload({
                    'statement_tab': rule['statement_tab'],
                    'main_tab': rule['main_tab'],
                    'sub_tab': rule['sub_tab'],
                    'detail_tab': rule['detail_tab'],
                    'suggestion_source': 'rule_based',
                    'suggestion_source_label': rule['source_label'],
                    'suggestion_confidence': rule['confidence'],
                })
        return None


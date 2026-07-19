# Session 071 Summary

## Version
- Base: V.3.6.0_working-adjustments-and-heavy-file-splitting-foundation
- Output: V.3.7.0_unified-notes-zakat-and-cache-performance-fixes

## Package tranche delivered
1. إزالة زر **فتح إعدادات التبويب العامة** من صفحات الملف حتى لا تبقى اختصارات لإعدادات عامة داخل شاشة الملف.
2. إعادة تحسين عرض **مصدر الاقتراح** و**الثقة** في شاشة تبويب الحسابات عبر قيم fallback واضحة حتى لا تظهر فارغة بعد الاستيراد أو التعديل أو النقل من الذاكرة/النظام.
3. إصلاح بناء إيضاح **النقد وما في حكمه** بحيث لا تسقط حسابات البنوك مثل "مصرف الإنماء / الراجحي" إلى بند "بنود أخرى" فقط بسبب اختلاف كلمات الحساب، مع تجميع fallback حسب `detail_tab` بدل بند عام واحد.
4. تعديل محرك الوعاء الزكوي ليعتمد **صافي الأصول غير المتداولة من الرصيد الختامي** بدل الرصيد الافتتاحي، لتقليل التباين غير المبرر بين المركز المالي والوعاء الزكوي.
5. إضافة **Cache على مستوى الملف** لـ:
   - `standard_model`
   - `statements_workspace`
   مع invalidation عند أي تغيير في الربط/التبويب/الصفوف/الاستيراد، لتقليل إعادة قراءة Excel وبناء القوائم في كل شاشة.
6. جعل قيود العمل المعتمدة تقوم أيضًا بعمل invalidation للكاش حتى تنعكس آثارها فورًا على القوائم والإيضاحات بعد الاعتماد.

## Technical work completed
- تحديث `templates/files/screens/file/overview.html` و`templates/files/partials/overview_section.html` لإزالة زر اختصار إعدادات التبويب العامة من شاشة الملف.
- تحديث `app/services/standardized_model_service.py` لإضافة fallback labels/confidence لمصدر الاقتراح.
- تحديث `app/services/statements/note_mapping_registry.py` لتوسيع كلمات مجموعة البنوك لتشمل "مصرف" و"جاري".
- تحديث `app/services/statements/notes_builder.py` لتجميع fallback rows بحسب `detail_tab` بدل بند واحد عام.
- تحديث `app/services/statements/zakat/base_builder.py` لاستخدام الرصيد الختامي للأصول غير المتداولة في الحسومات الوعائية.
- تحديث `app/services/file_service_trial_balance_ops_mixin.py` لإضافة cache helpers وحفظ/تحميل كاش النموذج المعياري وworkspace القوائم مع invalidation منظم.
- تحديث `app/services/working_adjustment_service.py` لجعل أي حفظ/اعتماد لقيد عمل يقوم أيضًا بعمل invalidation للكاش.

## Validation
- `python -m compileall app templates` ناجح.
- `pytest -q tests/test_notes_and_zakat_v370.py tests/test_working_adjustments_v360.py tests/test_file_detail_context_lazy_loading_v350.py tests/test_mapping_ui_and_roundtrip_fix_v351.py` → **8 passed**

## Notes
- هذه الدفعة تعالج الملاحظات الأحدث حول: زر إعدادات التبويب داخل الملف، مصدر الاقتراح والثقة، اختلاف تجميع الإيضاحات، والتباين غير المفسر في الوعاء الزكوي، مع أول طبقة cache عملية لتحسين الأداء.
- لم تُغلق الحزمة الكبرى بالكامل بعد؛ ما زالت البنود الأكبر مثل تفكيك كامل شاشة تبويب الحسابات، التحقق الشامل لمعادلة المركز المالي، واستكمال التدفقات النقدية ضمن الدفعات التالية.

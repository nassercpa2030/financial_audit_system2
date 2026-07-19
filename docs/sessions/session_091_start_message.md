ابدأ من النسخة V.3.8.24_transaction-boundaries-and-write-safety.

ما تم:
- توحيد commit/rollback في الطبقات الكتابية المستهدفة عبر managed_write في runtime_safety.
- إزالة commit/rollback اليدوية من repositories/services المستهدفة ونقلها إلى طبقة مركزية.
- الحفاظ على توافق اختبارات patch الخاصة بـ files_runtime.get_file_service.
- نتيجة الاختبارات: 33 passed / 1 failed، والفشل الوحيد المتبقي هو اختبار زكاة عددي قديم.

نقطة المتابعة التالية:
- البدء في V.3.8.25_concurrency-and-audit-foundation أو معالجة فشل الزكاة إذا أردنا سجل اختبارات أخضر بالكامل.

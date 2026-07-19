ابدأ من النسخة V.3.8.23_runtime-safety-foundation.

آخر ما تم:
- إضافة `app/core/runtime_safety.py`.
- تحويل طبقة API بالكامل لاستخدام managed session/service scopes.
- إضافة logging middleware في `main.py`.
- إزالة جميع `session.close()` اليدوية من `app/api`.
- compileall ناجح واختبارات موجهة ناجحة.

الخطوة التالية المنطقية:
- استكمال حزمة runtime safety داخل طبقات services/repositories، خصوصًا commit/rollback boundaries.

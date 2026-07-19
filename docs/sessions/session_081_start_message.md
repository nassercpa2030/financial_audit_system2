نريد استكمال مشروع **financial-draft-system** من آخر نقطة توقفنا عندها، وليس البدء من الصفر.

**آخر نسخة نعمل عليها الآن:**
**V.3.8.14_structural-closeout-pass**

**آخر ما تم إنجازه في الجلسة السابقة:**
- استكمال جولة إغلاق التفكيك البنيوي بعد V.3.8.13.
- تفكيك `app/api/file_routes_overview_parts/pages.py` إلى حزمة داخلية أصغر.
- تفكيك `app/api/file_routes_trial_balance.py` إلى حزمة actions + registration مع بقاء wrapper القديم.
- تفكيك `app/services/technical_console/listings.py` و `definitions.py` إلى أجزاء داخلية أصغر.
- تفكيك `app/services/file_service_archive/retention.py` إلى helpers/actions/reopen.
- فصل الدوال القديمة في `app/services/carry_forward/suggestions.py` إلى أجزاء داخلية.
- تفكيك القوالب الثقيلة المتبقية في:
  - `initial_analysis/exclusions_panel.html`
  - `mapping/accounts_tab.html`
  - `mapping/exceptions_tab.html`
- نجح `compileall`.
- نجح تحميل القوالب المعدلة عبر Jinja2.
- تعذر تشغيل pytest داخل الحاوية الحالية بسبب غياب `sqlalchemy` من البيئة، وليس بسبب خطأ syntax في المشروع.

**مهم جدًا:**
- نريد الآن:
  1. مراجعة سريعة هل بقي شيء فعلاً يستحق تفكيكًا بنيويًا
  2. وإذا كان المتبقي بسيطًا نعلن إغلاق مرحلة التفكيك رسميًا
  3. ثم ننتقل مباشرة إلى حزمة السلامة التشغيلية

**قيود ثابتة يجب الالتزام بها:**
- عدم كسر أي Route حالي
- عدم تغيير مسارات الاستيراد القديمة
- الإبقاء على التوافق الخارجي الكامل قدر الإمكان
- أي تفكيك يتم داخليًا مع استخدام ملفات غلاف توافق
- الترجمة ليست ضمن هذه المرحلة، لكن البنية يجب أن تبقى مهيأة لها لاحقًا

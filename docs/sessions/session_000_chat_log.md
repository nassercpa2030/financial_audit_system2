# session_000_chat_log.md

## سجل تراكمي للمشروع حتى الآن

هذا الملف هو سجل تراكمي موجز ومنظم لجميع ما تم الاتفاق عليه حتى الآن عبر الجلسات، بهدف:
- استئناف العمل في أي محادثة جديدة
- حفظ الخلفية المهنية والتقنية للمشروع
- توفير مرجع شامل بجانب `session_000_summary.md`

---

## 1) تعريف المشروع كما استقر
المشروع هو نظام ويب محلي لإعداد ومراجعة القوائم المالية من ميزان المراجعة داخل مكتب مراجعة، على أن:
- يبدأ محليًا على جهاز المستخدم
- ثم قد يُنقل لاحقًا إلى سيرفر داخلي
- ثم لاحقًا إلى سحابة
- ثم لاحقًا قد يُربط بـ Odoo

النسخة الأولى لا تعتمد على النقل أو الربط، بل على إثبات الكفاءة والاستقرار أولًا.

---

## 2) المشكلة المهنية الأصلية
في الواقع الحالي:
- يرسل العميل ميزان المراجعة
- يستلمه المراجع
- يبوّب الحسابات
- ينشئ مسودة
- يطبعها
- يراجعها مدير المراجعة
- ثم الجودة
- ثم الشريك
- مع تعديلات متكررة ونسخ مطبوعة متعددة

المشروع يهدف إلى رقمنة هذه الدورة بطريقة أكثر انضباطًا.

---

## 3) التحول المهم في فلسفة النظام
في البداية طُرحت فكرة تعدد نسخ المسودة، ثم استقر الرأي على ما يلي:
- لا نريد داخل النظام مسودات متعددة كملفات منفصلة
- نريد **ملفًا واحدًا حيًا**
- مع **سجل كامل بالتعديلات والأحداث**
- ومع **ملاحظات مرتبطة بالبند**
- ومع تتبع واضح لمن عدل ومتى ولماذا

هذا القرار غيّر اتجاه التصميم بالكامل لصالح:
**Single Live File + Audit Trail**

---

## 4) الصلاحيات المعتمدة
- المراجع: الوحيد الذي يملك التعديل المباشر
- المدير: يكتب ملاحظات ويراجع ويعتمد مرحليًا
- الجودة: تكتب ملاحظات وتراجع وتعتمد مرحليًا
- الشريك: صلاحيات مفتوحة
- مدير النظام: صلاحيات إدارية

كما تم الاتفاق على:
- أن يرى المراجع ملفاته فقط
- أن الملفات المغلقة تختفي من شاشة الملفات الجارية
- أن تظهر الملفات المغلقة في صفحة مستقلة عند المدير

---

## 5) عناصر تظهر في التقرير
تم اعتماد أن التقرير النهائي يجب أن يُظهر:
- اسم المراجع
- اسم مدير المراجعة

كما يوجد حقل مرجعي خارجي داخل الملف مثل:
- رقم أمر البيع في Odoo
- أو أي رقم ملف في النظام المحاسبي

---

## 6) سبب القلق من التبويب
تمت مراجعة عينات حقيقية من ملفات ميزان مرفوعة، واتضح أن القلق من “كيف سيفهم البرنامج تبويب الحسابات؟” مبرر جدًا، لأن الملفات:
- ليست على قالب موحد
- فيها صفوف عنوانية وتجميعية
- تختلف أعمدتها
- تختلف طريقة عرض الرصيد النهائي فيها
- بعض تصنيفاتها الجاهزة غير موثوقة بالكامل

ومن هنا نشأ القرار بأن النظام يجب أن يحتوي على:
1. محرك استيعاب وتحليل للميزان
2. محرك تطبيع للبيانات
3. ثم محرك تبويب

---

## 7) منطق الثقة
بعد رفع الميزان وتحليله:
- يعرض النظام الحسابات بالألوان
- أخضر / أصفر / أحمر
- ويعرض عدد كل فئة ونسبتها
- ويعطي توصية عامة

كما تم اعتماد أن من أهم ما يرفع الثقة:
- معرفة طبيعة الحساب
- صحة التجميع بعد التبويب
- الاتزان المنطقي بعد التجميع

---

## 8) النموذج المعياري
تم الاتفاق على حل بديل ذكي:
إذا كانت الثقة غير كافية، يمكن للمراجع تحميل نموذج معياري ثابت، يعبئه من الميزان الأصلي، ثم يرفعه مرة أخرى ليقرأه النظام بسهولة.

العناوين المعتمدة حاليًا:
- رقم الحساب
- اسم الحساب
- افتتاحي مدين
- افتتاحي دائن
- حركة مدين
- حركة دائن

ثم ينشئ النظام:
- رصيد مدين
- رصيد دائن

كما طُرحت فكرة تقسيمه إلى أوراق بحسب التصنيف الرئيسي، وتم اعتماد الإبقاء على هذه الفكرة بشكل أولي دون توسع زائد لحين مناقشة الفريق.

---

## 9) تعدد اللغات
تم اعتماد مبدأ مهم جدًا:
- لغة النظام مستقلة عن لغة التقرير
- يمكن العمل على واجهة عربية
- مع إخراج التقرير النهائي بالإنجليزية

وهذا يجب أن يؤخذ في الاعتبار من البداية في:
- الواجهة
- البنود
- القوالب
- التقرير

---

## 10) الكيانات الأساسية
تم تحديد الكيانات الرئيسية للنظام:
- الملف
- المستخدم
- الدور
- الصلاحية
- حالة الملف
- عملية استيراد الميزان
- سطر الميزان
- البند المالي
- ربط الحساب بالبند
- الملاحظة
- الحدث
- التقرير
- النصوص متعددة اللغات

ثم تم تحويلها إلى علاقات واضحة بين بعضها.

---

## 11) قاعدة البيانات
تم وضع تصميم أولي منطقي لقاعدة البيانات، يشمل جداول مثل:
- users
- roles
- role_permissions
- engagement_files
- file_statuses
- tb_imports
- tb_lines
- financial_items
- tb_line_mappings
- notes
- audit_events
- reports
- translations

كما تم اعتماد SQLite للنسخة الأولى مع تصميم يسمح لاحقًا بالانتقال إلى PostgreSQL.

---

## 12) هيكل المشروع البرمجي
تم الاتفاق على أن المشروع لن يكون ملفًا واحدًا، بل سيكون Modular:
- app
- config
- data
- docs
- reports
- static
- templates
- tests
- uploads
- main.py

وداخل app:
- api
- core
- localization
- models
- repositories
- schemas
- services
- ui
- utils
- workflows

---

## 13) التقنية المختارة
تم اختيار:
- Python
- FastAPI
- Jinja2
- SQLite

كأفضل خيار للنسخة الأولى، لأنه:
- مناسب للمبتدئ
- مناسب لتطبيق ويب محلي
- قابل للتوسع لاحقًا

---

## 14) الشاشات
تم تصميم تصور واضح للشاشات التالية:
- تسجيل الدخول
- لوحة التحكم
- شاشة الملفات
- إنشاء ملف جديد
- صفحة الملف الرئيسية
- رفع وتحليل الميزان
- شاشة التبويب
- شاشة القوائم
- شاشة الملاحظات
- شاشة السجل
- شاشة التقرير
- الملفات المغلقة
- إدارة البنود
- الإعدادات
- شاشة الترجمات

وتم تفصيل ما يظهر في كل شاشة ووظيفة كل دور فيها.

---

## 15) الـ Workflows
تم تحديد مسارات العمل لكل من:
- المراجع
- مدير المراجعة
- الجودة
- الشريك

وكذلك:
- دورة الملف
- دورة الملاحظة
- دورة التقرير

كما تم رسم خرائط مبسطة لهذه الرحلات.

---

## 16) خطة التنفيذ
تم الاتفاق على تنفيذ المشروع على مراحل:
1. تأسيس المشروع
2. المستخدمون والملفات
3. رفع الميزان وقراءته
4. الثقة
5. التبويب
6. القوائم
7. الملاحظات والسجل
8. التقرير

---

## 17) ما تم تنفيذه فعليًا
تم تنفيذ المرحلة الأولى بنجاح على جهاز المستخدم:
- فتح المشروع في VS Code
- إنشاء البيئة الافتراضية
- تفعيل البيئة
- تثبيت الحزم
- تشغيل `uvicorn`
- فتح الصفحة الرئيسية في المتصفح بنجاح

وقد تم التأكد أن التطبيق يعمل محليًا على:
- `http://127.0.0.1:8000`

---

## 18) التشغيل اليومي
تم تبسيط التشغيل اليومي إلى:
1. فتح المشروع
2. تفعيل البيئة
3. تشغيل uvicorn
4. فتح المتصفح

كما تم توضيح أن:
- إنشاء البيئة وتثبيت الحزم لا يعادان كل يوم
- بل مرة واحدة عادة

---

## 19) نظام التوثيق
تم اعتماد نظام توثيق من أربع طبقات:
### ملفات كل جلسة
- session_XXX_summary.md
- session_XXX_chat_log.md

### الملفات التراكمية الثابتة
- session_000_summary.md
- session_000_chat_log.md

وظيفة الملفين `000`:
- لا تتغير أسماؤهما
- يتغير محتواهما باستمرار
- يضمان الجلسات السابقة والحالية
- يتم رفعهما مع بداية كل محادثة جديدة
- مع رسالة افتتاحية مختصرة
- دون إلغاء ملفات كل جلسة المستقلة

---

## 20) آخر حالة للمشروع
الحالة الحالية للمشروع:
- المرحلة الأولى ناجحة فعليًا على جهاز المستخدم
- التطبيق يعمل محليًا
- كانت الخطوة التالية هي بدء المرحلة الثانية

### المرحلة الثانية المقترحة
- المستخدمون
- الأدوار
- الحالات
- شاشة تسجيل الدخول
- شاشة الملفات
- إنشاء ملف جديد
- صفحة الملف الرئيسية

---

## 21) ملاحظة مهمة للمحادثات الجديدة
الطريقة المعتمدة لاستئناف العمل في محادثة جديدة:
1. رفع `session_000_summary.md`
2. رفع `session_000_chat_log.md`
3. رفع ملفات المشروع الحالية أو zip
4. إرسال رسالة افتتاحية واضحة

وبهذا يمكن استئناف العمل بسرعة ودقة دون إعادة الشرح من الصفر.

---

## Session 002 — ملخص تراكمي سريع
- تم استئناف المشروع من نهاية المرحلة الأولى وبداية المرحلة الثانية.
- جرى إصلاح بيئة التشغيل محليًا باستخدام `.venv` والتشغيل المباشر عبر `python.exe` بدل الاعتماد على `Activate.ps1`.
- تم إنشاء شاشات الملفات، وإنشاء ملف جديد، وصفحة ملف داخلية.
- تم تفعيل رفع ميزان المراجعة داخل الملف.
- تم اعتماد هوية بصرية جديدة بنظام ثيمات وقائمة جانبية 25% / 75%.
- تم تأجيل ضبط الارتفاعات النهائية إلى مرحلة التشطيب النهائي.
- أصبحت الخطوة التالية هي قراءة ميزان المراجعة وعرض معاينة أولية له.


---

## إضافة تراكمية — الجلسة 003
- راجعنا نسخة المشروع الحالية وملفات الجلسات داخل `docs/sessions/`.
- ثبت أن آخر نقطة توقف كانت بعد نجاح رفع ميزان المراجعة وقبل تنفيذ القراءة الأولية.
- أضيفت قراءة فعلية لملف الميزان المرفوع داخل `FileService`.
- أضيفت معاينة خام وملخص أولي داخل صفحة الملف.
- أضيف دعم لتبديل الورقة في ملفات Excel متعددة الأوراق.
- فُعّل قسم `التحليل الأولي` ليعرض نفس القراءة الخام تمهيدًا للمرحلة التالية.


## إضافة الجلسة 004
- تمت مراجعة نتيجة النسخة السابقة بصريًا من خلال صور الشاشة.
- تأكد نجاح قراءة الملف وعرض المعاينة الخام.
- تم تنفيذ خطوة اكتشاف صف الهيدر المحتمل تلقائيًا.
- تمت إضافة معاينة ثانية معاد بناؤها بعد صف الهيدر، مع إبقاء المعاينة الخام للمقارنة.
- أصبحت الخطوة التالية الواضحة: اعتماد الهيدر يدويًا ثم اختيار الأعمدة الأساسية.

---

# session_005_chat_log.md

## سجل الجلسة 005 — مختصر تنفيذي

### مدخل الجلسة
طلب المستخدم الانتقال مباشرة إلى الخطوة التالية بعد نجاح قراءة الملف واكتشاف الهيدر.

### القرار التنفيذي في هذه الجلسة
تم تنفيذ الخطوة التالية دون إعادة بناء المشروع من الصفر:
- اعتماد الورقة وصف العناوين يدويًا
- حفظ الاختيار داخل الملف
- إتاحة ربط أعمدة الحسابات والأرصدة
- عرض معاينة مختصرة للأعمدة المرتبطة

### التنفيذ البرمجي
تم توسيع نموذج الملف والخدمة والمسارات والقالب بحيث أصبحت الصفحة تدعم:
- حفظ الورقة المعتمدة
- حفظ صف العناوين
- تخزين ربط الأعمدة
- عرض اقتراحات أولية
- عرض معاينة مرتبطة لتأكيد صحة الاختيارات

### ملاحظة تنظيمية
اعتمدنا من هذه الجلسة تسمية أوضح لملفات النسخ المرسلة بصيغة:
`financial-draft-system_Vx.x.x_<change-label>.zip`

### نتيجة الجلسة
أصبح المشروع الآن يمر بالمراحل التالية داخل صفحة الملف نفسها:
- رفع الملف
- قراءة خام
- اكتشاف هيدر
- اعتماد يدوي للهيدر
- ربط أعمدة الحسابات والأرصدة

وهذا يمهد مباشرة لمرحلة بناء نموذج ميزان مراجعة معياري داخلي.


## تحديث الجلسة 006
- المستخدم أبلغ عن مشكلة فعلية في شاشة الربط مع ملف حساباته في عمود واحد.
- تم إعادة تصميم الربط وظيفيًا وبصريًا بدل الاكتفاء بالاقتراحات السابقة.
- النسخة الجديدة أصبحت تعرض إصدارًا محدثًا وتمنع تعارض خيارات الرصيد الختامي.

- جلسة 007: تم إصلاح قفل حقول الرصيد الختامي، وبدء Tailwind CSS في صفحة التفاصيل، وتحديث رقم الإصدار إلى V-1.2.0.


---

## session_008
- المستخدم طلب البدء في Tailwind لشاشة الربط وبناء standard model معًا.
- تم تنفيذ المسارين في نفس النسخة.


## Session 009
طلب المستخدم تصغير المقاسات والخطوط والمسافات بعد اعتماد Tailwind CSS. تم ضبط صفحة التفاصيل وشاشة الربط والمعاينات بصريًا دون تغيير المنطق.


---

# session_010_chat_log

- المستخدم لاحظ أن النموذج المعياري يعرض الرصيد الختامي كعمود واحد بدل مدين/دائن، وأن اسم الحساب مكرر، وأن اختيار الأعمدة غير واضح.
- طُلب أيضًا إظهار مجموع الرصيد الختامي المدين والدائن، وإضافة خانة توضّح هل المدين والدائن متطابقان أم لا وأي جانب أكبر.
- كما أشار المستخدم إلى أن بعض المجاميع تشمل رؤوس مجموعات الحسابات.
- تم تعديل الخدمة والقالب لمعالجة هذه النقاط مع الحفاظ على المسار الحالي للمشروع.


- [session_011] إعادة ترتيب شاشة الربط وإضافة حالات فرق مستقلة للرصيد الافتتاحي وحركات الفترة والرصيد الختامي في الإصدار V-1.3.3.


---

## session_012
- المستخدم أبلغ أن تعديل الأعمدة غير ممكن.
- تم تتبع السبب إلى شرط العرض الخاص بقسم mapping.
- تم تعديل القالب والخدمة ثم رفع نسخة جديدة.


## session_013
- مراجعة نسخة المشروع الحالية بعد V-1.3.4.
- اكتشاف أن المجاميع قد تتضخم بسبب إدخال الصفوف الهرمية وصفوف الصافي ضمن النموذج المعياري.
- تعديل file_service.py ليقوم باستخراج أكواد الحسابات بصورة أفضل ثم استبعاد الحسابات الأم المتكررة والصفوف الاشتقاقية.
- تجهيز النسخة التالية باسم: financial-draft-system_V-1.3.5_standardized-parent-filter.


## session_014_chat_log
- المستخدم جرّب V-1.3.5 وأرسل لقطة شاشة أوضحت أن المجاميع ما زالت غير صحيحة.
- تم تحليل شكل الأعمدة الظاهر في المعاينة ولاحظنا أن عمود الحساب المعروض كان هو رمز الحساب نفسه، بينما بقي عمود رقم الحساب فارغًا؛ وهذا عطّل كشف البنية الهرمية للأكواد.
- جرى تعديل file_service.py لإسناد account_display الرقمي إلى account_code تلقائيًا عندما يوجد account_name منفصل، مع إعادة بناء display المركب وتحسين اقتراحات ومعاينة الربط.
- تم تجهيز نسخة جديدة للمراجعة العملية باسم financial-draft-system_V-1.3.6_mapping-code-inference-fix.


---

## session_015
- طلب المستخدم تصغير الارتفاعات والأيقونات والأشكال بنسبة 25% في النسخة الحالية.
- تم تنفيذ تعديل بصري شامل من ملف التنسيق المركزي بدل تعديل كل شاشة يدويًا، مع تقليص الحشوات والحدود والزوايا والحد الأدنى للارتفاعات.
- تم تجهيز نسخة جديدة باسم: financial-draft-system_V-1.3.7_visual-compact-25.


## session_016
- المستخدم أبلغ عن مشكلتين: الأولى أن اختيار ورقة غير الورقة الأولى في ميزان متعدد الأوراق لا يحدّث النتائج وفق الورقة المختارة، والثانية رغبته في إضافة زر لاعتماد عناوين/اختيارات الأعمدة المقترحة تلقائيًا.
- تم تحليل السبب واتضح أن صف الهيدر المخزن كان قد يُعاد استخدامه عند الانتقال إلى ورقة مختلفة، مما يربك المعاينة، كما أن الواجهة لم تكن توفر زرًا مباشرًا لإرجاع وربط الأعمدة المقترحة تلقائيًا ثم حفظها.
- جرى تحديث صفحة التفاصيل لتفريغ رقم صف العناوين عند تغيير الورقة إذا كانت مختلفة عن الورقة المعتمدة سابقًا، مع زر واضح لتحديث النتائج حسب الورقة المختارة.
- جرى أيضًا تحديث مسارات POST الخاصة باعتماد الورقة/الهيدر وربط الأعمدة لتعيد التوجيه إلى صفحة الملف القياسية بعد النجاح مع تمرير section وsheet_name وheader_row_number في الرابط.
- أضيف زر داخل نموذج الربط لإعادة تطبيق الاختيارات التلقائية المقترحة على القوائم المنسدلة ثم إرسال النموذج مباشرة.
- تم تجهيز النسخة الناتجة باسم: financial-draft-system_V-1.3.8-sheet-sync-auto-column-accept.


---

# session_016_chat_log

- طلب المستخدم بدء تنفيذ الحزمة التالية: إصلاح تحديث الورقة والهيدر، تثبيت القائمة الجانبية، فصل صفحة الرفع، إنشاء صفحة التحليل الأولي بتبويبين، وإنشاء صفحة النموذج المعياري بتبويبين مع استبعاد الصفوف وإعادة إدراجها.
- تم تنفيذ أفضل جهد على نفس النسخة الحالية دون البدء من الصفر.


- تمت إضافة قرار معماري جديد: اعتماد Tabler كأساس كامل للواجهة، مع إصلاح خطأ submit_action وتحسينات شاشة التحليل الأولي.


---

# session_018_chat_log

- أبلغ المستخدم عن بقاء مشكلة عرض الجدول بعرض مبالغ فيه داخل صفحة رفع الميزان/التحليل الأولي، مع اقتراح أن تكون جداول العرض أصغر كثافة ويظل صف الهيدر فقط ملتفًا وواضحًا.
- ظهر خطأ جديد عند فتح التحليل الأولي في النسخة 1.4.1: jinja2.exceptions.UndefinedError بسبب عدم وجود suggested_mapping في بعض الحالات.
- طلب المستخدم البدء مباشرة في الإصلاح مع التأكيد على تحديث السجل.


---

# session_019_chat_log

- راجع المستخدم النسخة الحالية بصريًا بعد تشغيلها محليًا، وظهرت ملاحظات على الفراغ الجانبي، وصغر الخط قياسًا إلى المساحة المتاحة، وعدم ظهور الاقتراحات التلقائية للأعمدة بالشكل المتوقع.
- طُلب اعتماد قاعدة أكثر عملية لاكتشاف الأعمدة اعتمادًا على ترتيب ظهور أعمدة المدين/الدائن: افتتاحي ثم حركة ثم ختامي.
- تبيّن أن زر اعتماد الأعمدة التلقائي لا يحفظ فعليًا، وأن صفحة استبعاد الصفوف تعرض عددًا محدودًا فقط من الصفوف.
- طُلب أيضًا تبسيط صفحة الحسابات المعيارية لتقتصر على رقم الحساب واسم الحساب، مع إضافة تبويب رئيسي وتبويب فرعي بدل تصنيف واحد.
- نُفذت التعديلات البرمجية المقابلة داخل الواجهة والخدمة والمسارات، وتم إعداد نسخة تالية تحمل هذه المعالجات.


## session_020
استكملنا بعد التأكد أن التطبيق يعمل محليًا بدون أخطاء تشغيلية. ركزنا على تحويل زر الاعتماد التلقائي من تعبئة بصرية فقط إلى حفظ فعلي، ثم أعدنا بطاقات المجاميع والفروقات لتظهر في كل الصفحات المطلوبة من خلال كتلة موحدة قابلة لإعادة الاستخدام.


---

# Session 021 Chat Log

- بدأ العمل على أول طبقة برمجية حقيقية للأدوار والصلاحيات.
- تم اعتماد أن البداية الصحيحة ليست في الواجهة النهائية، بل في نماذج قاعدة البيانات أولًا.
- تم تنفيذ جداول المستخدمين والأدوار والصلاحيات وربطها بقاعدة البيانات الحالية.
- تم اعتماد الأدوار الخمسة:
  - مراجع
  - مدير المراجعة
  - الجودة
  - السكرتارية
  - مسؤول النظام
- تم إدخال جميع الصلاحيات الأساسية المتفق عليها في مرجع ثابت داخل المشروع.
- تم إنشاء شاشة إدارية أولية تسمح بعرض المستخدمين وإنشائهم، وعرض صلاحيات كل دور وتعديلها.
- تم تأجيل تسجيل الدخول والحماية الفعلية للمرحلة التالية حتى يبقى البناء تدريجيًا وواضحًا.


## 14) فرق المراجعة ونطاق رؤية الملفات
- تم الاتفاق على أن الشركة تعمل من خلال مجموعات مراجعة منفصلة.
- لكل مجموعة مدير مراجعة، ولكل مدير فريق من المراجعين.
- لا نريد أن يرى مدير فريق ملفات فريق آخر.
- لا نريد أن يرى المراجع إلا ملفاته هو فقط.
- تم اعتماد كيان مستقل باسم Audit Team داخل قاعدة البيانات.
- تم اعتماد ربط المستخدمين بالفرق، وربط الملفات بالفريق المالك والمنشئ.
- تم تنفيذ فلترة أولية لقائمة الملفات بحسب المستخدم التشغيلي المختار مؤقتًا إلى أن يتم بناء تسجيل الدخول الكامل.


---

# Session 023
- إضافة تعديل المستخدم وتعديل الفريق داخل شاشة الإدارة.
- أصبحت شاشة الفريق تدعم تعيين مدير الفريق وأعضاء الفريق من نفس الصفحة.
- تم إصلاح تكرار داخل مسار تفاصيل الملف وتحديث الإصدار إلى V-1.4.8.


---

## Session 024
تم تنفيذ خطوة الجلسة المحلية للمستخدم التشغيلي الحالي، مع إضافة مسارات بسيطة لاختيار المستخدم ومسحه، وتحديث الصفحات الأساسية لتستخدم الجلسة بدل الاعتماد الكامل على المعاملات في الروابط.


## Session 026
# Session 026 Chat Log

- طلب المستخدم بدء الحزمة التالية بعد سجل العملاء.
- تم الاتفاق على أن تكون الحزمة التالية: إصدارات ميزان المراجعة مع الاحتفاظ بالنسخ وربطها بنفس الملف.
- تم أيضًا تضمين بداية عملية إعادة تعبئة التبويب تلقائيًا من النسخة السابقة داخل نفس الملف.
- أُضيف سجل نسخ داخل صفحة رفع الميزان مع زر اعتماد نسخة سابقة كنسخة حالية.



---

# Session 027 Chat Log

- طلب المستخدم البدء في الحزمة التالية بعد الانتهاء من حزمة إصدارات ميزان المراجعة.
- تم اعتماد توسيع النقل التلقائي للتبويب ليشمل ملفات العميل السابقة، لا النسخة السابقة داخل الملف فقط.
- تم الإبقاء على اسم الحساب بعد التطبيع العربي كأساس للمطابقة، مع السماح باستخدام رقم الحساب فقط داخل نفس العميل كعامل مساعد.
- تم تحديث سجل الإصدارات لإظهار مصدر النقل التلقائي.

- Session 029: تحويل استثناءات التبويب إلى شاشة عمل، وإضافة ذاكرة تعلم للتبويب مع حفظ قرارات المراجع واستخدامها لاحقًا في الاقتراح.

## Session 030
- تنفيذ شجرة التبويب الرسمية متعددة المستويات داخل شاشة الحسابات المعيارية واستثناءات التبويب ونتائج التبويب.
- أصبحت بنية التبويب الحالية: القائمة، التصنيف الرئيسي، المستوى الثاني، المستوى الثالث.
- تم الحفاظ على التوافق مع التبويبات القديمة ومحركات الاقتراح السابقة قدر الإمكان.


## Session 031
- طلب المستخدم إمكانية تبويب مجموعة حسابات معًا.
- تم تنفيذ التبويب الجماعي للحسابات المحددة، مع إضافة قواعد تبويب ابتدائية قابلة للتعديل قبل الاعتماد.

- Session 033: بناء إدارة شجرة التبويب من لوحة الإدارة وربطها بالتبويب متعدد المستويات.


## Session 038
- User approved starting the internal refactor work.
- Implemented first structural step: TB parser extraction + detail partials + cache-file ignore rules.

---

## تحديثات لاحقة مهمة
- استقر العمل على نسخة المشروع `financial-draft-system_V-1.6.6_service-wiring-fix` باعتبارها المرجع الحالي الوحيد.
- بعد المراجعة السريعة، تبين أن أكبر نقطة تحتاج تفكيك لاحقًا هي `app/services/file_service.py`، تليها `app/api/file_routes.py`، ثم استكمال تنظيم شاشة `detail` والـ partials.
- تمت الموافقة مبدئيًا على فكرة تنفيذ التفكيك لاحقًا كحزمة مجمعة ومنظمة داخل إصدار واحد، دون إعادة بناء من الصفر.
- قبل بدء حزمة التفكيك، طُلب إضافة ملف تشغيل تلقائي داخل النسخة نفسها.
- تم تنفيذ ذلك بإضافة `run_local.cmd` في جذر المشروع، ويستخدم نفس تسلسل أوامر التشغيل المعتمد.

## Session 040
- Approved and started the bundled decomposition package.
- Split the monolithic FileService into focused mixins with a small facade service.
- Split file routes into overview/detail routes and trial balance action routes, with a lightweight router aggregator.
- Extracted shared file page context building into `app/ui/file_view_context.py`.
- Cleaned cache artifacts and prepared the project for packaging.



## 2026-03-18 — 1.6.9 selective integration package
- دمج أفكار مفيدة من نسخة خارجية داخل النسخة المستقرة الحالية دون نسخ مباشر للكود المكسور.
- إضافة MappingService مستقل وربطه بـ TBParserService.
- إضافة ClassificationService مستقل وتجميع منطق التطبيع والاقتراحات وقت التشغيل.
- إضافة CarryForwardService و StandardizedModelService مع إبقاء FileService واجهة موحدة.
- إضافة run.bat كغلاف بسيط لتشغيل run_local.cmd.
- تنظيف __pycache__ وملفات pyc قبل تجهيز الحزمة.

- Session 041: إصلاح خطأ فتح صفحة الملف بعد الإنشاء + إضافة foundation للمنشآت والاشتراكات وحقول organization_id على الكيانات الأساسية.

- Session 042: تنفيذ حزمة تأسيس متكاملة تشمل organization + session auth + access control + workflow مع توسيع نطاق المنظمة إلى الإصدارات وتحسين ملفات التشغيل المحلية.


- 2026-03-18: Fixed CircularDependencyError when updating audit teams where the manager is also selected among team members. Persistence now saves team-manager linkage first, then applies membership assignments in a second transaction.


### Session 043
تم تنفيذ حزمة إعادة هيكلة صفحات العمل والتنقل. أضيفت طبقة file_navigation مع روابط رئيسية وفرعية، وتم تعديل file_view_context لبناء navigation state وpage title. كما أضيفت مسارات مستقلة لواجهات الملف، وتم تحديث التحويلات بعد عمليات trial balance لتعود إلى الصفحة الفرعية المناسبة.


### Session 044
- اعتماد حزمة V.2.1.0 لتأسيس الإيضاحات والقوائم الأولية.
- تنفيذ architecture جديدة للقوائم والإيضاحات وربطها بصفحات مستقلة في الملف.
- تضمين إصلاح مشكلة تعديل فرق الإدارة/المبيعات داخل نفس الحزمة بدل تركها patch منفصل.


### Session 045
- اعتماد بدء تنفيذ شاشة تقنية جديدة خاصة بالمشروع، شبيهة بروح Odoo Technical.
- الاتفاق على قابلية دعم التعديل اليدوي مستقبلًا على تعريفات البنود والأسماء والمعايير.
- تنفيذ foundation أولى لعرض الكيانات الأساسية والأكواد المرجعية ومسارات التبويب وذاكرة التصنيف والمعايير.


## V.2.2.1
- بعد اعتماد V.2.2.0 ونجاح اختباره، بدأ تنفيذ مرحلة التعديل اليدوي للتعريفات الفنية داخل شاشة التقنية.


## Session 046
User approved proceeding with full IDs/Codes installation first, postponing legacy code cleanup. User also requested English names for all items for future bilingual use. Implemented public_code foundation and bilingual classification labels.


---

# Session 047 Chat Log

- User requested a single comprehensive coding package before returning to statements.
- Package scope agreed to include full identity refactor, technical registry unification, replacing dependence on labels with IDs where feasible, bilingual definitions, and route/link validation.
- Implemented registry and change-log foundation plus partial internal shift from label signatures toward `classification_path_id`.
- Performed smoke tests for primary UI routes and technical-console tabs successfully.
- Session 048 focused on comparative-year visibility control and statement/note rendering changes.


---

# Session 049 Chat Log

- طلب المستخدم تخزين بيانات ميزان مراجعة مبوب ومتوازن داخل التطبيق كخريطة مؤكدة لتسريع التبويب في النسخة التالية.
- تمت مراجعة ملف `ميزان مبوب.xlsx`.
- تم استخراج الحسابات ذات التبويب المؤكد وتحويلها إلى سجلات في `classification_memory`.
- تم حفظ الاستيراد كسجل تقني في `technical_change_logs`.

- Session 048: started statement layout refinement package, refactored balance sheet grouping and income statement IFRS 18 presentation.


# Session 050 Chat Log
- Added archive/retention workflow foundation and overview action.


## Session 051
- Added archive visibility and archive downloads.
- Added standardized account memory from archived JSON.
- Added bulk exclusions and row scroll preservation.
- Added zebra rows and home buttons.


### Session 052
- Added reporting profile fields and UI.
- Rebuilt balance sheet and income statement builders around standardized-model hierarchy and IFRS 18 categories.


## Session 053
- Added display-label mapping for profile/archive values.
- Added external integration foundation fields and profile UI for future Odoo workflow linkage.
- Updated home/technical pages to use dynamic phase/version text.
- Tightened spacing and strengthened statement/table visual hierarchy.


---

# Session 054 Chat Log

- Agreed to return to the core accounting output instead of continuing secondary UI cleanup.
- Confirmed the correct build order should be:
  1. income statement
  2. income-statement notes
  3. financial position
  4. financial-position notes
- Implemented the first pass of that order in code by improving the IFRS 18 builder, note fallback grouping, and financial-position follow-through.

---

# Session 055 Chat Log

- Continued from V.2.7.1 without restarting the project.
- Fixed comparative liabilities and equity total rendering and payload generation.
- Collapsed retained earnings into one line and stabilized the income-statement → balance-sheet linkage.
- Added a practical ODT engine, default template, download route, and reports-page integration.
- Added regression tests and validated ODT generation.


---

# Session 056 Chat Log

- User requested starting the integrated large package immediately while preserving all working links.
- Added modular refactor with compatibility wrappers instead of breaking old import paths.
- Added profit/adjusted-profit tabs, practical zakat-base logic, a stronger equity bridge, and extended ODT output blocks.
- Added new tests and re-ran the regression suite successfully.


---

## Session 057
User requested immediate implementation of a package including gross-profit placement, provision-created logic, zakat period correction, equity-page review, and zero-row hiding. The package was implemented in code and tests were updated and passed.


## Session 058
- Added partners tab and assets tab as requested.
- Partners tab now stores manual rows (name + ratio) and enforces a 100% total before save.
- Assets tab is created as a prepared placeholder for the later Excel depreciation schedule step.

- [session_059] تنفيذ حزمة تشغيلية تشمل bulk edit فعّال، reopen/unarchive، opening comparison tab، standardized model Excel export، وsidebar accordion.

## Session 060
- User reported that the standardized-model Excel export button returned HTTP 200 but no file download occurred in the browser.
- Export was fixed by saving the workbook to a stable uploads export path instead of a temporary file, adding explicit XLSX media type and attachment headers, and adding the download attribute to the export link.


### Session 061
- Added file-level classification settings page and handlers.
- Added saved standardized workbook artifacts with dropdown-map sheet and hidden External ID.
- Added standardized Excel import-update flow.
- Added automatic reading of uploaded tab columns and level-3 path creation.
- Added row source labels and row state colors.
- Refreshed project colors toward blue/purple.


## Session 062
- المستخدم أبلغ عن خلل عملي في صفحة النموذج المعياري: بقاء التحديد، عدم تغير الألوان، رجوع الحسابات غير مبوبة، وتصدير HTML بدل Excel.
- تم تصحيح بنية الصفحة وJS وحفظ بيانات التبويب اليدوي لتثبيت السلوك قبل استكمال بقية الحزمة.
- V.3.2.2: fixed standardized Excel export so `/mapping/export-standardized-excel` is handled by the specific export route, downloads only a saved `.xlsx` artifact, and shows a normal page error if no saved workbook exists.

## Session 064
- Continued directly on top of V.3.2.2.
- Strengthened classification settings management so inactive paths remain visible and classification paths can be added/edited/toggled from the settings page.
- Added canonical normalization for imported classification labels and support for reading classified columns from saved mapping even when source headers are custom.
- Improved the standardized Excel dropdown map sheet and added regression coverage for the new classification/import behavior.


## Session 065
- Restarted from the user-uploaded final ZIP rather than older generated copies.
- Implemented the first layer of the integrated package: security hardening, login flow, standardized-model readiness panel, and JS modularization.
- Added session docs and prepared the next step around deeper validation/blocking and broader refactor coverage.


---

# Session 066 Chat Log

User reported a server crash when creating a new file and uploading a trial balance.

Observed traceback:
- POST `/files/1/trial-balance` -> 500
- `carry_forward_service.py` -> `_build_version_standardized_snapshot()`
- `period_end=date.today()`
- `NameError: name 'date' is not defined`

Action taken:
- Patched `app/services/carry_forward_service.py` to import `date`.
- Added regression test covering the failing path.
- Repackaged project as V.3.3.1.


## session_067
- تنفيذ الحزمة على النسخة الحالية مع تثبيت login admin/admin وتحسين الأداء وإضافة مسار المراجعة.


## Session 068
- تنفيذ بداية حزمة فصل الشاشات وتحسين الأداء عبر سجل شاشات مستقل وlazy loading لسياق شاشة الملف، مع فصل شاشات الملف الأساسية وشاشتي المراجعة إلى قوالب مستقلة وتقسيم JavaScript حسب المهمة.


---

# Session 069 Chat Log

- المستخدم سجّل ملاحظات على نسخة V.3.5.0:
  - الفلاتر في شاشة النموذج المعياري لا تعمل.
  - لا يمكنه التبويب بسهولة داخل نفس الشاشة.
  - ملف Excel المصدّر من البرنامج في نسخة سابقة لا يعيد قراءة التبويبات عند إعادة رفعه.
- تم تحليل القوالب وملفات JS ومسارات الاستيراد، واتضح أن شاشات المابنج بعد فصل الشاشات لم تعد تحمل ملفات JS الخاصة بالنموذج المعياري، كما أن `FDS_STANDARDIZED_CONFIG` لم يعد يُحقن في الصفحة، ولم يكن هناك إرسال تلقائي لنموذج استيراد Excel.
- تم تنفيذ إصلاحات الواجهة + التطبيع + تحسين الاستيراد العكسي + اختبارات تغطي هذه النقاط.


## Session 070
- المستخدم طلب بدء التنفيذ الفعلي للحزمة الكبيرة، مع تثبيت `admin/admin` مؤقتًا وبدون مجلد داخلي زائد في الحزمة.
- تم تنفيذ أول دفعة مؤثرة: قيود العمل + اقتراح قيد فروقات + تقسيم ملفات ثقيلة + إصلاح `assign_public_code`.
- القيود المعتمدة أصبحت تؤثر على الحركات ثم يعاد احتساب الرصيد النهائي داخل نسخة العمل.


---

# Session 071 Chat Log

- طلب المستخدم تنفيذ الحزمة الكبيرة كاملة بعد تجميع جميع الملاحظات.
- أثناء التنفيذ ظهر أن الإشكالات الأشد إلحاحًا في النسخة الحالية هي:
  1. ظهور زر إعدادات التبويب العامة داخل صفحة الملف رغم الاتفاق على نقلها بالكامل للإعدادات العامة.
  2. عدم ظهور مصدر الاقتراح والثقة بوضوح في شاشة تبويب الحسابات.
  3. اختلاف تجميع بعض حسابات البنوك بين شاشة التبويب وإيضاح النقد وما في حكمه.
  4. اختلاف رقم الأصول غير المتداولة بين المركز المالي والوعاء الزكوي بشكل غير مفسر.
  5. بطء متكرر ناتج عن إعادة قراءة Excel وبناء القوائم والإيضاحات مرارًا.
- تم تنفيذ دفعة عملية لمعالجة هذه النقاط مباشرة مع إضافة cache وinvalidation منظم.

---

# Session 072 Chat Log

- طلب المستخدم بدء تنفيذ ملاحظات قيود العمل.
- تم اعتماد تقسيم القيود إلى نوعين مستقلين: قيود افتتاحية وقيود حركة.
- تم تنفيذ واجهة فعلية داخل شاشة قيود العمل لإنشاء القيدين مباشرة من الواجهة.
- تم تعديل منطق القيود التلقائية ليقترح فروقات الافتتاحي والحركات كلٌّ على حدة.
- تم تحديث منطق تأثير القيود بحيث يسجل الافتتاحي في أعمدة الافتتاحي، والحركات في أعمدة الحركات، ثم يعاد احتساب الختامي المعدل.


---

# session_073_chat_log

- راجعنا النسخة الأخيرة المرفوعة من المستخدم وبدأنا من أعلى الملاحظات أثرًا.
- ثبّتنا أن سبب عدم اتزان المركز المالي يرجع إلى تصميم اقتراح قيد الفروقات باستخدام SYS-DIFF، وأن صافي الأصول غير المتداولة زكويًا كان يُحسب جمعًا بالقيم المطلقة.
- نُفذت معالجة مباشرة لهذين المحورين مع تحسينات مرافقة في PDF العربي والتحميل والتنظيم العام لشاشة قيود العمل.

---

## session_046

# session_046_chat_log

- المستخدم اعتمد بدء الحزمة الكبرى كحزمة واحدة مرتبة داخليًا مع الحفاظ على جميع الروابط الحالية وعدم كسرها، والتفكير في التوسع المستقبلي وتأجيل الترجمة لمرحلة لاحقة.
- تم الاتفاق على بدء التنفيذ فورًا.
- أثناء التنفيذ تم اختيار بداية عملية تشمل: تفكيك أولي لمسارات القوائم والإيضاحات، تحسينات بصرية في القائمة الجانبية والملصقات، وتجهيز أفضل لتصدير PDF/Excel دون إظهار SYS-DIFF في المخرجات.
- تم الالتزام بعدم تغيير روابط القوائم والإيضاحات الظاهرة للمستخدم.
- تم اعتماد ترتيب عناصر `القوائم الأولية` كما طلب المستخدم.
- تم إدخال تحسين بصري للقائمة الجانبية ليكون الفتح عند الاقتراب والإغلاق بعد الاختيار على سطح المكتب.
- تم إدخال ملفات CSS منفصلة جديدة لبدء تفكيك ملف التنسيق الكبير مع تحسين عرض الملصقات وبطاقات الملخص.
- تم تعديل خدمة تصدير قيود العمل لتستخدم font stack متعدد المنصات بدل الاعتماد على مسار Linux ثابت للخط داخل PDF.
- تم تعقيم سطور التصدير القديمة التي تحمل `SYS-DIFF` بحيث لا تظهر في PDF/Excel، مع الإبقاء على البيانات الأصلية في العينة الحالية لحين مرحلة تنظيف أوسع.
- تم تنفيذ اختبارات موجهة للتعديلات الجديدة ونجحت.
- suite كامل لم يكتمل داخل بيئة التحليل لأن البيئة نفسها لا تحتوي على `sqlalchemy`.

- session_074: تم تفكيك carry_forward_service و technical_console_service إلى حزم داخلية أصغر مع الحفاظ على مسارات الاستيراد الحالية، ونجحت 12 اختبارًا موجها.


---

# Session 075 Chat Log

- Continued the large internal restructuring package.
- Split database core file into an internal package while preserving public imports.
- Split notes builder into an internal package while preserving public imports.
- Ran focused tests and compile checks successfully.

- تم تفكيك financial_position builder و income builder وتقسيم style.css إلى ملفات استيراد مستقلة.
Session 076: split statement builders and CSS imports; compileall passed; one existing zakat test mismatch remains.


---

# Session 077 Chat Log

- Continued from the previous structural split package.
- Focus shifted to the remaining large service files and heavy UI partials.
- Executed additional internal splitting while preserving external compatibility and existing routes/import paths.

# session_078_chat_log

- طلب المستخدم: "اكمل".
- تم الاستمرار في الحزمة نفسها والتركيز على القوالب وملفات JS الثقيلة بعد الدفعات السابقة في services/routes.
- تم تنفيذ تفكيك فعلي للقوالب الثقيلة وشاشة detail shell JS مع الحفاظ على نفس الروابط ونفس مخرجات التصفح الحالية.
- تم التحقق من سلامة التحميل النحوي للقوالب والملفات البرمجية ونجاح اختبارات موجهة بعد تثبيت `sqlalchemy` في بيئة التحليل.


# session_079_chat_log

- تابعنا من V.3.8.10 وأكملنا الحزمة نفسها دون تغيير الروابط الحالية.
- فُككت قوالب overview / trial balance / pivot إلى includes أصغر، ووُحدت أجزاء profile و archive بين الشاشات المستقلة والـ legacy detail partials.
- فُككت خدمة structured ODT إلى structured_odt_parts مع بقاء structured_odt.py كغلاف توافق.
- فُككت standardized chart JS إلى أجزاء أصغر، ووُحد تعريف bundle داخل file_screen_registry.
- نجح Jinja parse و compileall ومجموعة اختبارات موجهة بعد تثبيت sqlalchemy في بيئة التحليل.


---

## تحديث جلسة 080
- متابعة من نسخة V.3.8.12.
- تفكيك إضافي لـ settings/archive routes + mapping support + difference entries + file detail context + standardized mapping excel + detail template.
- استعادة route registration لشاشات الملف وعمليات ميزان المراجعة.
- الوصول إلى 31/32 في الاختبارات الكاملة مع بقاء انحراف عددي واحد في اختبار الزكاة.


## session_081
- تفكيك `pages.py` و`file_routes_trial_balance.py` وخدمات `Technical Console` و`retention.py` وقوالب exclusions/accounts/exceptions إلى أجزاء داخلية أصغر مع بقاء wrappers متوافقة.
- نجاح compileall وتحميل القوالب عبر Jinja2، وتعذر pytest داخل الحاوية بسبب نقص `sqlalchemy` في البيئة.

---

المستخدم طلب الاستمرار في التفكيك بشرط أن لا يبقى ملف يجمع أكثر من وظيفة واحدة حتى لا يتأثر الأداء مع زيادة المستخدمين.
تم اختيار ثلاث مناطق ما زالت تحمل أكثر من مسؤولية داخلية: seeding في قاعدة البيانات، normalization الخاصة بالتبويب، ومخرجات/صفوف النموذج المعياري.
تم تنفيذ التقسيم إلى حزم فرعية صغيرة مع الإبقاء على الملفات الأصلية كأغلفة توافق.
بعدها تم تشغيل compileall ثم تثبيت المتطلبات ثم تمرير باقة اختبارات موجهة ونجحت كلها (19 passed).
النتيجة الحالية: مرحلة التفكيك أصبحت على وشك الإغلاق الرسمي، والمتبقي إن وجد فهو هامشي جدًا.


[Session 083] Continued decomposition with wrapper-safe split of medium-heavy files.


[Session 084] Continued strict closeout by splitting navigation, carry-forward, balance-sheet helper utilities, and remaining overview/mapping route modules into smaller wrapper-safe parts. Restored backward-compatible test patch points and passed 14 targeted tests.

Session 085: Continued strict decomposition to reduce mixed-responsibility files in registry/repository/core route parsing layers, then fixed two compatibility regressions and verified with compileall, smoke imports, and targeted pytest.

## Session 086
- User requested a full analysis of a peer-modified V.3.8.12 branch to identify what changed and whether it was useful.
- Produced a branch comparison judgment: useful as an ideas branch, not suitable for direct merge.
- Added a permanent salvage reference file under `docs/reference/salvage_from_peer_branch.md` documenting what can be reused conceptually, what must be rewritten, and what must be rejected.


## Session 087
- Final strict decomposition pass executed on the last obvious multi-responsibility files.
- Added focused parts for ODT rendering, equity statement building, trial balance cache/preview, mapping persistence, balance-sheet scenarios, file view context composition, and carry-forward comparison.
- Backward-compatible wrappers were preserved.
- Targeted regression tests passed.


---

# session_088_chat_log

- طلب المستخدم حزمة تعيد بناء routes نظيفة وتحذف routes القديمة.
- تم تنفيذ إعادة تنظيم لمسار التسجيل الرسمي للـ routes مع الإبقاء على نفس URLs العامة للمستخدم لتفادي كسر الواجهة.
- تم حذف ملفات route القديمة من المشروع الرسمي، وإنشاء router جديد مباشر مبني على ملفات split الحالية.
- تم التحقق من نجاح تسجيل الدخول وفتح قائمة الملفات بعد التعديل.


### session_089
تم تنفيذ حزمة تنظيف لمسارات uploads وتطبيع قاعدة البيانات وإضافة اختبارات للمراجع القديمة بنمط Windows.


---

# session_090_chat_log

- الهدف: البدء في حزمة runtime safety بعد اكتمال التفكيك وتنظيف المسارات.
- التنفيذ: إضافة طبقة `runtime_safety`، تحويل API routes إلى scopes موحدة، وإضافة logging middleware في `main.py`.
- التحقق: `compileall` ناجح، واختبارات موجهة ناجحة (11 passed).
- ملاحظة: ما تبقى لاحقًا هو نقل منطق `commit/rollback` المبعثر داخل repositories/services إلى طبقة أكثر مركزية.


---

# Session 091 Chat Log

- Started V.3.8.24 transaction-boundaries-and-write-safety from V.3.8.23.
- Added centralized nested-aware write scope in runtime safety helpers.
- Replaced manual commit/rollback in targeted repositories and services.
- Preserved compatibility for route patch points used by tests.
- Verified compileall, targeted tests, then full test suite.
- Confirmed only remaining failure is the old zakat numeric test.


## Session 092
- تمت مراجعة تقرير خارجي عن الأداء والتعددية وتخزين أفكاره للحزم اللاحقة.
- بدأ تنفيذ حزمة concurrency and audit.
- أضيف concurrency token + audit event logging في أهم مسارات الكتابة على الملف.


## Session 093
- Built a real V.3.8.26 release after correcting the mistaken version reuse.
- Added conflict UX redirect and audit history viewer.
- Verified focused tests and full suite except the known zakat numeric failure.


## Session 094
- Start of version line 3.9.
- Implemented a financial statement completeness foundation package using existing builders.
- Added general disclosures, supplementary disclosures, validator, and improved cash flow reconciliation.


## Session 095
- Built statement linkage and hardened validation.
- Added per-note linkage health in the statements UI.
- Full suite result: 42 passed / 1 failed (legacy zakat numeric test).


## Session 096
- Built V.3.9.2 statement consistency and cross-check hardening.
- Added cross-check service for income/equity, cash-flow/balance-sheet notes, and zakat/balance-sheet/equity consistency.
- Integrated cross-check results into workspace output, validator summaries, and the statements overview UI.
- Full suite result: 44 passed / 1 failed (same legacy zakat numeric test).


### Session 097
- Investigated the remaining failing zakat test.
- Corrected fair value reserve classification order in zakat base builder.
- Switched fair value reserve and treasury share exclusions to closing balances.
- Added regression coverage and completed with 46/46 tests passing.


## Session 098
- Built V.3.9.4 as a large integrated statement-depth bundle.
- Enhanced cash flow, disclosures, fixed-assets note, validation, and statements UI using lessons from the uploaded reference files.
- Added direct test coverage and finished with 48/48 tests passing.

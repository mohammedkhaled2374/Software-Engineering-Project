# QuizzoGrade — مشروع Flask بنظام MVC

## تشغيل المشروع على Windows

افتح PowerShell داخل مجلد `QuizzoGrade_MVC` ثم نفّذ:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed_demo.py
python run.py
```

افتح `http://127.0.0.1:5000/`.

لو PowerShell منع التفعيل:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## حسابات التجربة

- Instructor: `instructor@quizzo.test` / `Instructor123`
- Student: `student@quizzo.test` / `Student123`
- Join code: `QZ2026`

الحسابات دي للتجربة المحلية فقط.

## تقسيم المشروع

- `app/controllers/`: Flask Blueprints ومسارات التطبيق.
- `app/models/`: كيانات النظام.
- `app/repositories/`: الاتصال والاستعلامات المعزولة جزئيًا.
- `app/services/`: منطق المصادقة والاختبارات والتصحيح.
- `app/templates/`: واجهات Jinja2.
- `app/static/`: CSS وJavaScript.
- `database/schema.sql`: SQLite schema.
- `tests/`: اختبارات التطبيق.

## الاختبارات

```powershell
pytest -q
```

## ملاحظات مهمة

- قاعدة البيانات المستخدمة في هذه النسخة هي SQLite، وليست MySQL.
- التصحيح النصي يعتمد على exact normalized match.
- المؤقت يُعرض في المتصفح، لكن التحقق النهائي من الوقت يتم على السيرفر.
- أُضيف CSRF token لنماذج POST.
- لا توجد حاليًا وظائف مكتملة للـ autosave، appeals، manual grading، analytics، أو import/export.
- راجع `PHASE4_IMPLEMENTATION_REPORT.md` لمعرفة حالة كل Requirement بدقة، وما يلزم إكماله قبل التسليم.
- غيّر `SECRET_KEY` في متغيرات البيئة قبل أي نشر، ولا تستخدم بيانات التجربة في الإنتاج.

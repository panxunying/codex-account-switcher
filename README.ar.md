# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · **العربية** · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [البنية المعمارية](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%D8%A7%D9%84%D9%85%D9%86%D8%AA%D8%AF%D9%89-ff9900?style=flat-square" alt="منتدى Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/ar/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="دليل أرصدة AI Coding المجانية"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.ar.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="مستودع ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ar.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="إضافة الحضور التلقائي"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 لغة"></a>
</p>

أداة محلية خالية من الاعتماديات لتبديل الحسابات المتعددة ومراقبة الحصص الحية والتبديل التلقائي/استئناف الجلسة لـ **Codex CLI** وتطبيق **macOS ChatGPT.app (Codex Desktop)**، موطّنة بـ **16 لغة** تطابق [**دليل أرصدة AI Coding المجانية**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ar.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

دون خادم وكيل عكسي محلي، ودون إعادة توقيع التطبيق، ودون اعتماديات Python خارجية (المكتبة القياسية لـ Python 3 فقط): سجّل الدخول إلى كل حساب ChatGPT Plus / Team / Business مرة واحدة عبر OAuth الرسمي، وراقب **حصص 5h / 7d والعدّ التنازلي للتجدد** لحظياً، وبدّل الخانات بأمر واحد، أو بدّل الحساب تلقائياً وواصل محادثتك المتوقفة عند بلوغ حد الاستخدام.

---

## أبرز المزايا

- **أداة CLI خالية من الاعتماديات (`cx`)**: مكتبة Python 3 القياسية فقط + أداة `curl` الموجودة في النظام. تعمل مباشرة دون تعديل الوكيل أو إعدادات API المخصصة لديك.
- **لوحة حصص 5h / 7d حية**: تستعلم عن جميع الخانات بالتوازي عبر نقطة نهاية الاستخدام الرسمية؛ وتوفر `cx watch` لوحة عدّ تنازلي حية كل ثانية مع تحديث وتبديل الخانات بمفتاح واحد.
- **حفظ `refresh_token` دون فقدان**: قبل التبديل، تغلق `cx` تطبيق `ChatGPT.app` بأمان (ما لم يُمرَّر `-n`)، وتعيد كتابة أي `refresh_token` مُدوَّر من `~/.codex/auth.json` إلى خانته الأصلية، ثم تثبّت الخانة المستهدفة ذرياً.
- **مصادقة OAuth معزولة بالتصفح المتخفي (`cx add` / `cx login`)**: تشغّل `codex app-server` الرسمي داخل `CODEX_HOME` مؤقت وتفتح نافذة تصفح متخفٍ—دون أي تداخل مع `ChatGPT.app` الجاري أو ملفات تعريف الارتباط في متصفحك المعتاد.
- **مساعد RFC 6238 TOTP (2FA) مدمج**: يحفظ اختيارياً بيانات الدخول وأسرار TOTP في ملفات محلية محمية بـ `0600`؛ اضغط `e` / `p` / `t` أثناء الدخول لنسخ البريد أو كلمة المرور (دون عرضها) أو رمز 2FA الحي من 6 أرقام إلى الحافظة.
- **تبديل تلقائي عند نفاد الحصة + استئناف في نفس الجلسة**:
  - **وضع الطرفية (`cx exec`)**: يغلّف `codex exec`؛ وعند بلوغ حد الاستخدام أو المعدّل، يختار تلقائياً الخانة ذات أكبر هامش متاح ويبدّل بيانات الاعتماد ويستأنف نفس الـ `thread_id` تماماً.
  - **جسر macOS `ChatGPT.app` (اختياري)**: يرتبط بـ `ChatGPT.app` عبر متغير البيئة الرسمي `CODEX_CLI_PATH` باستخدام جسر stdio JSON-RPC شفاف. يكتشف `usageLimitExceeded` / `rateLimitExceeded` المتحقّق منه، ويبدّل إلى أفضل خانة متاحة، ويعيد تشغيل التطبيق، ويحقن دورة متابعة مباشرة في **نفس الـ `threadId`**.

---

## مثال على المخرجات

```text
$ cx --lang ar
   ‎الخانة‎ ‎الباقة‎ ‎استهلاك 5h‎ ‎تجدد 5h             ‎ ‎استهلاك 7d   ‎ البريد الإلكتروني
------------------------------------------------------------------------------------------------
   ‎1     ‎ ‎plus  ‎ ‎0%        ‎ ‎حصة كاملة           ‎ ‎34% (12/19)  ‎ alice@example.com
   ‎2     ‎ ‎plus  ‎ ‎0%        ‎ ‎حصة كاملة           ‎ ‎16% (12/19)  ‎ bob@example.com
   ‎3     ‎ ‎plus  ‎ ‎100% ممتلئ‎ ‎14:28 (بعد 2س15د)   ‎ ‎22% (12/19)  ‎ charlie@example.com
*  ‎4     ‎ ‎team  ‎ ‎18%       ‎ ‎16:40 (بعد 4س27د)   ‎ ‎12% (12/20)  ‎ team-dev@example.com
------------------------------------------------------------------------------------------------
النشط: الخانة 4 | متاح 3/4 | ChatGPT.app: قيد التشغيل
```

---

## المتطلبات

- ‏**Python 3.11+** (يعمل 3.10 أيضاً؛ وتستخدم فحوصات `config.toml` المكتبة القياسية `tomllib` في 3.11+)
- **Codex CLI** (`codex` في `PATH`، أو `/Applications/ChatGPT.app` على macOS)
- `curl` (يقرأ `HTTPS_PROXY`/`ALL_PROXY` بالإضافة إلى وكيل نظام macOS عبر `scutil --proxy`)
- **أنظمة التشغيل المدعومة**:
  - **macOS**: دعم كامل لتبديل Codex CLI و`ChatGPT.app` وإشعارات سطح المكتب وجسر التبديل التلقائي JSON-RPC
  - **Linux**: دعم كامل لتبديل Codex CLI واستعلامات الحصة الحية و`cx watch` و`cx add` و`cx exec` وTOTP (`wl-copy` / `xclip` / `xsel`)

---

## التثبيت

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. تثبيت ملفات CLI والجسر في ~/.local/bin
./install.sh

# 2. (اختياري، macOS فقط) تسجيل CODEX_CLI_PATH LaunchAgent للتبديل التلقائي في ChatGPT.app
./install.sh --enable-desktop-bridge
```

تأكد من وجود `~/.local/bin` في `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

إلغاء التثبيت (يحافظ على خانات الحسابات المحفوظة تحت `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## البدء السريع

### 1. تسجيل الحسابات (مرة واحدة لكل حساب)

```bash
cx save 1                 # حفظ الحساب المسجّل دخوله حالياً (~/.codex/auth.json) في الخانة 1
cx add bob@example.com    # إضافة حسابات أخرى (يفتح مصادقة OAuth معزولة بالتصفح المتخفي)
cx add
```

### 2. فحص الحصص وتبديل الخانات

```bash
cx                 # حصص 5h/7d الحية وأوقات التجدد بالتوازي
cx -o              # عرض فوري للحالة دون اتصال
cx watch           # لوحة عدّ تنازلي حية كل ثانية ([r] تحديث، [b] الأفضل، [1-9] تبديل، [q] خروج)
cx best            # اختيار الخانة ذات أقل استهلاك 5h (ثم 7d) تلقائياً
cx 2               # التبديل إلى الخانة 2 (حفظ الرمز السابق + إعادة تشغيل ChatGPT.app)
cx 2 -n            # تبديل ~/.codex/auth.json فقط (دون إعادة تشغيل ChatGPT.app)
cx next            # الانتقال إلى الخانة الجاهزة التالية
```

### 3. التبديل التلقائي والاستئناف في نفس الجلسة

#### وضع CLI ‏(macOS وLinux)

```bash
cx exec "Run the test suite and fix all failing tests"
```

#### وضع سطح مكتب macOS ‏(`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

يمكنك أيضاً تشغيل التبديل والاستئناف يدوياً لأحدث محادثة على سطح المكتب:

```bash
cx resume               # اختيار أفضل خانة واستئناف أحدث محادثة سطح مكتب
cx resume 2             # التبديل إلى الخانة 2 والاستئناف
```

---

## دعم اللغات المتعددة

يطابق نطاق اللغات الـ 16 لمشروعي [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ar.md) و[`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ar.md) (راجع [I18N.md](I18N.md)):

```bash
cx lang ar              # حفظ العربية كلغة CLI افتراضية (~/.codex/accounts/lang)
cx lang auto            # اتباع متغيرات بيئة لغة النظام (LC_ALL / LC_MESSAGES / LANG)
cx --lang ja            # تجاوز اللغة لأمر واحد (أو ضبط CX_LANG=de)
```

---

## الأمان والخصوصية

- **تخزين محلي فقط**: تبقى جميع الخانات وبيانات الاعتماد والسجلات محلية بالكامل في `~/.codex/accounts/` (مجلد `0700` وملفات `0600`) مع كتابة ذرية (`mkstemp` + `fsync` + `os.replace`) وقفل `flock`.
- **بدون خوادم طرف ثالث**: تتجه طلبات الشبكة حصراً إلى نقاط نهاية OpenAI الرسمية (`https://chatgpt.com/backend-api/wham/usage` ومصادقة `codex app-server` OAuth الرسمية).
- **لا ترفع بيانات الاعتماد أبداً**: أبقِ `~/.codex/accounts/` و`auth.json` خارج مستودعات git. يحظر `.gitignore` أسماء ملفات بيانات الاعتماد الشائعة افتراضياً.
- **عدم التداخل**: إذا ضبط `~/.codex/config.toml` قيماً مخصصة لـ `model_provider` (أي شيء غير `openai`)، يتوقف التبديل التلقائي لسطح المكتب تلقائياً.

---

## تشغيل الاختبارات

تعمل جميع الاختبارات في مجلدات مؤقتة معزولة باستخدام بيانات تجريبية ولا تمس `~/.codex/` الحقيقي لديك أبداً:

```bash
python3 -m unittest discover -s tests -v
```

---

## الرخصة

[MIT](LICENSE)

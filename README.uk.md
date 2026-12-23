# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · **Українська** · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Архітектура](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%D0%A4%D0%BE%D1%80%D1%83%D0%BC-ff9900?style=flat-square" alt="Форум Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/uk/"><img src="https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3-AI%20Coding%20%D0%9A%D1%80%D0%B5%D0%B4%D0%B8%D1%82%D0%B8-22d3ee?style=flat-square" alt="Каталог безкоштовних кредитів AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.uk.md"><img src="https://img.shields.io/badge/%D0%A1%D1%83%D0%BF%D1%83%D1%82%D0%BD%D1%96%D0%B9%20%D1%80%D0%B5%D0%BF%D0%BE%D0%B7%D0%B8%D1%82%D0%BE%D1%80%D1%96%D0%B9-ai--coding--welfare-7c5cff?style=flat-square" alt="Репозиторій ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.uk.md"><img src="https://img.shields.io/badge/%D0%A0%D0%BE%D0%B7%D1%88%D0%B8%D1%80%D0%B5%D0%BD%D0%BD%D1%8F-%D0%90%D0%B2%D1%82%D0%BE%D1%87%D0%B5%D0%BA--%D1%96%D0%BD-10b981?style=flat-square" alt="Розширення авточек-іну"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 мов"></a>
</p>

Локальний перемикач кількох акаунтів без залежностей, монітор квот у реальному часі та помічник автоматичного перемикання з продовженням сесії для **Codex CLI** та **macOS ChatGPT.app (Codex Desktop)**, локалізований **16 мовами** відповідно до [**Каталогу безкоштовних кредитів AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.uk.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Без локального зворотного проксі, без перепідписування застосунків і без сторонніх Python-залежностей (чиста стандартна бібліотека Python 3): авторизуйте кожен акаунт ChatGPT Plus / Team / Business один раз через офіційний OAuth, відстежуйте в реальному часі **5г / 7д квоти та зворотний відлік до скидання**, перемикайте слоти однією командою або автоматично перемикайтеся в разі досягнення ліміту з продовженням перерваного діалогу.

---

## Основні можливості

- **CLI без залежностей (`cx`)**: чиста стандартна бібліотека Python 3 + системний `curl`. Працює «з коробки» без зміни ваших налаштувань проксі чи сторонніх API.
- **Монітор 5г / 7д квот у реальному часі**: паралельно опитує всі слоти через офіційний ендпоїнт використання; `cx watch` надає інтерактивну панель із щосекундним відліком, миттєвим оновленням і перемиканням слотів однією клавішею.
- **Збереження `refresh_token` без втрат**: перед перемиканням `cx` безпечно закриває `ChatGPT.app` (якщо не передано `-n`), записує оновлений `refresh_token` із `~/.codex/auth.json` назад у його слот і атомарно встановлює цільовий слот.
- **Ізольований OAuth у режимі інкогніто (`cx add` / `cx login`)**: запускає офіційний `codex app-server` у тимчасовій теці `CODEX_HOME` і відкриває вікно інкогніто браузера — жодного впливу на запущений `ChatGPT.app` чи звичайні cookie браузера.
- **Вбудований помічник RFC 6238 TOTP (2FA)**: за бажанням зберігає облікові дані та секрети TOTP локально з правами `0600`; під час входу клавіші `e` / `p` / `t` копіюють у буфер email, пароль (без виведення на екран) або актуальний 6-значний код 2FA.
- **Автоматичне перемикання за лімітом + продовження тієї самої сесії**:
  - **CLI (`cx exec`)**: обгортає `codex exec`; у разі досягнення ліміту використання чи частоти автоматично вибирає слот із найбільшим запасом, перемикає облікові дані й продовжує точно той самий `thread_id`.
  - **Міст для macOS `ChatGPT.app` (опційно)**: підключається до `ChatGPT.app` через офіційну змінну середовища `CODEX_CLI_PATH` як прозорий stdio JSON-RPC міст. Виявляє `usageLimitExceeded` / підтверджений `rateLimitExceeded`, перемикається на найкращий доступний слот, перезапускає застосунок і надсилає крок продовження прямо в **той самий `threadId`**.

---

## Приклад виводу

```text
$ cx --lang uk
   Слот Тариф 5г вик.   Скидання 5г            7д вик.       Email
------------------------------------------------------------------------------------------------
   1    plus  0%        Повна квота            34% (12/19)   alice@example.com
   2    plus  0%        Повна квота            16% (12/19)   bob@example.com
   3    plus  100% Ліміт 14:28 (за 2г15хв)     22% (12/19)   charlie@example.com
*  4    team  18%       16:40 (за 4г27хв)      12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Активний: Слот 4 | Доступно 3/4 | ChatGPT.app: Запущено
```

---

## Вимоги

- **Python 3.11+** (працює також 3.10; перевірка `config.toml` використовує вбудований `tomllib` у 3.11+)
- **Codex CLI** (`codex` у `PATH` або macOS `/Applications/ChatGPT.app`)
- `curl` (читає `HTTPS_PROXY`/`ALL_PROXY`, а також системний проксі macOS через `scutil --proxy`)
- **Підтримка ОС**:
  - **macOS**: повна підтримка перемикання Codex CLI + `ChatGPT.app`, системних сповіщень і JSON-RPC моста автоперемикання
  - **Linux**: повна підтримка перемикання Codex CLI, онлайн-запитів квот, `cx watch`, `cx add`, `cx exec` і TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Встановлення

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Встановити виконувані файли CLI та моста до ~/.local/bin
./install.sh

# 2. (Опційно, лише macOS) Зареєструвати LaunchAgent CODEX_CLI_PATH для автоперемикання ChatGPT.app
./install.sh --enable-desktop-bridge
```

Переконайтеся, що `~/.local/bin` додано до вашого `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Видалення (збережені слоти акаунтів у `~/.codex/accounts/` залишаються недоторканими):

```bash
./uninstall.sh
```

---

## Швидкий старт

### 1. Додавання акаунтів (одноразово для кожного акаунта)

```bash
# Зберегти поточний авторизований ~/.codex/auth.json як слот 1:
cx save 1

# Додати інші акаунти (запускає ізольований OAuth у режимі інкогніто):
cx add bob@example.com
cx add
```

### 2. Перевірка квот і перемикання слотів

```bash
cx                 # Паралельний запит актуальних 5г/7д квот і часу скидання
cx -o              # Миттєвий офлайн-перегляд локального статусу
cx watch           # Монітор із щосекундним відліком ([r] оновити, [b] найкращий, [1-9] слот, [q] вихід)
cx best            # Автовибір слота з найменшою витратою за 5г (потім за 7д)
cx 2               # Перемкнутися на слот 2 (зворотний запис старого токена + перезапуск ChatGPT.app)
cx 2 -n            # Перемкнути лише ~/.codex/auth.json (без перезапуску ChatGPT.app)
cx next            # Перейти до наступного готового слота
```

### 3. Автоматичне перемикання та продовження сесії

#### Режим CLI (macOS і Linux)

```bash
cx exec "Запусти набір тестів і виправ усі тести, що не проходять"
```

#### Десктопний режим macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Також можна вручну запустити перемикання та продовження для останнього десктопного діалогу:

```bash
cx resume               # Вибрати найкращий слот і продовжити останню десктопну гілку
cx resume 2             # Перемкнутися на слот 2 і продовжити
```

---

## Підтримка 16 мов

Відповідає 16-мовному охопленню [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.uk.md) та [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.uk.md) (див. [I18N.md](I18N.md)):

```bash
cx lang uk              # Зберегти українську як мову CLI за замовчуванням (~/.codex/accounts/lang)
cx lang auto            # Дотримуватися системної локалі (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # Перевизначити мову для однієї команди (або задати CX_LANG=en)
```

---

## Безпека та конфіденційність

- **Лише локальне зберігання**: усі слоти, облікові дані та журнали зберігаються суворо локально в `~/.codex/accounts/` (тека `0700`, файли `0600`) з атомарним записом (`mkstemp` + `fsync` + `os.replace`) і блокуванням `flock`.
- **Жодних сторонніх серверів**: мережеві запити надсилаються виключно на офіційні ендпоїнти OpenAI (`https://chatgpt.com/backend-api/wham/usage` та офіційний OAuth `codex app-server`).
- **Не комітьте облікові дані**: тримайте `~/.codex/accounts/` та `auth.json` поза git-репозиторіями. `.gitignore` за замовчуванням блокує типові імена файлів із обліковими даними.
- **Невтручання**: якщо в `~/.codex/config.toml` задано сторонній `model_provider` (відмінний від `openai`), десктопне автоперемикання автоматично зупиняється.

---

## Запуск тестів

Усі тести виконуються в ізольованих тимчасових теках на синтетичних фікстурах і ніколи не зачіпають ваш справжній `~/.codex/`:

```bash
python3 -m unittest discover -s tests -v
```

---

## Ліцензія

[MIT](LICENSE)

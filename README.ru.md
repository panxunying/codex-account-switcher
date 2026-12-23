# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · **Русский** · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Архитектура](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%D0%A4%D0%BE%D1%80%D1%83%D0%BC-ff9900?style=flat-square" alt="Форум Tokenhub FREE"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/ru/"><img src="https://img.shields.io/badge/%D0%9A%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3-AI%20Coding%20%D0%9A%D1%80%D0%B5%D0%B4%D0%B8%D1%82%D1%8B-22d3ee?style=flat-square" alt="Каталог бесплатных кредитов AI Coding"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.ru.md"><img src="https://img.shields.io/badge/%D0%A1%D0%B2%D1%8F%D0%B7%D0%B0%D0%BD%D0%BD%D1%8B%D0%B9%20%D1%80%D0%B5%D0%BF%D0%BE%D0%B7%D0%B8%D1%82%D0%BE%D1%80%D0%B8%D0%B9-ai--coding--welfare-7c5cff?style=flat-square" alt="Репозиторий ai-coding-welfare"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D0%B0%D1%81%D1%88%D0%B8%D1%80%D0%B5%D0%BD%D0%B8%D0%B5-%D0%90%D0%B2%D1%82%D0%BE%D1%87%D0%B5%D0%BA--%D0%B8%D0%BD-10b981?style=flat-square" alt="Расширение авточек-ина"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 языков"></a>
</p>

Локальный переключатель нескольких аккаунтов без зависимостей, монитор квот в реальном времени и помощник автоматического переключения с продолжением сессии для **Codex CLI** и **macOS ChatGPT.app (Codex Desktop)**, локализованный на **16 языков** в соответствии с [**Каталогом бесплатных кредитов AI Coding**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ru.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

Без локального обратного прокси, без переподписи приложений и без сторонних Python-зависимостей (чистая стандартная библиотека Python 3): авторизуйте каждый аккаунт ChatGPT Plus / Team / Business один раз через официальный OAuth, отслеживайте в реальном времени **5ч / 7д квоты и обратный отсчёт до сброса**, переключайте слоты одной командой или автоматически переключайтесь при достижении лимита с продолжением прерванного диалога.

---

## Ключевые возможности

- **CLI без зависимостей (`cx`)**: чистая стандартная библиотека Python 3 + системный `curl`. Работает «из коробки» без изменения ваших настроек прокси или сторонних API.
- **Монитор 5ч / 7д квот в реальном времени**: параллельно опрашивает все слоты через официальный эндпоинт использования; `cx watch` показывает интерактивную панель с посекундным отсчётом, мгновенным обновлением и переключением слотов одной клавишей.
- **Сохранение `refresh_token` без потерь**: перед переключением `cx` безопасно закрывает `ChatGPT.app` (если не передан `-n`), записывает обновлённый `refresh_token` из `~/.codex/auth.json` обратно в его слот и атомарно устанавливает целевой слот.
- **Изолированный OAuth в режиме инкогнито (`cx add` / `cx login`)**: запускает официальный `codex app-server` во временном каталоге `CODEX_HOME` и открывает окно инкогнито браузера — никакого влияния на запущенный `ChatGPT.app` или обычные cookie браузера.
- **Встроенный помощник RFC 6238 TOTP (2FA)**: по желанию хранит учётные данные и секреты TOTP локально с правами `0600`; во время входа клавиши `e` / `p` / `t` копируют в буфер email, пароль (без вывода на экран) или актуальный 6-значный код 2FA.
- **Автоматическое переключение при лимите + продолжение той же сессии**:
  - **CLI (`cx exec`)**: оборачивает `codex exec`; при достижении лимита использования/частоты автоматически выбирает слот с наибольшим запасом, переключает учётные данные и продолжает точно тот же `thread_id`.
  - **Мост для macOS `ChatGPT.app` (опционально)**: подключается к `ChatGPT.app` через официальную переменную среды `CODEX_CLI_PATH` в виде прозрачного stdio JSON-RPC моста. Обнаруживает `usageLimitExceeded` / подтверждённый `rateLimitExceeded`, переключается на лучший доступный слот, перезапускает приложение и отправляет шаг продолжения прямо в **тот же `threadId`**.

---

## Пример вывода

```text
$ cx --lang ru
   Слот Тариф 5ч исп.   Сброс 5ч               7д исп.       Email
------------------------------------------------------------------------------------------------
   1    plus  0%        Полная квота           34% (12/19)   alice@example.com
   2    plus  0%        Полная квота           16% (12/19)   bob@example.com
   3    plus  100% Лимит 14:28 (через 2ч15м)   22% (12/19)   charlie@example.com
*  4    team  18%       16:40 (через 4ч27м)    12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Активен: Слот 4 | Доступно 3/4 | ChatGPT.app: Запущен
```

---

## Требования

- **Python 3.11+** (подходит и 3.10; проверка `config.toml` использует встроенный `tomllib` в 3.11+)
- **Codex CLI** (`codex` в `PATH` или macOS `/Applications/ChatGPT.app`)
- `curl` (читает `HTTPS_PROXY`/`ALL_PROXY`, а также системный прокси macOS через `scutil --proxy`)
- **Поддержка ОС**:
  - **macOS**: полная поддержка переключения Codex CLI + `ChatGPT.app`, системных уведомлений и JSON-RPC моста автопереключения
  - **Linux**: полная поддержка переключения Codex CLI, онлайн-проверки квот, `cx watch`, `cx add`, `cx exec` и TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Установка

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Установить бинарные файлы CLI и моста в ~/.local/bin
./install.sh

# 2. (Опционально, только macOS) Зарегистрировать LaunchAgent CODEX_CLI_PATH для автопереключения ChatGPT.app
./install.sh --enable-desktop-bridge
```

Убедитесь, что `~/.local/bin` добавлен в ваш `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Удаление (сохранённые слоты аккаунтов в `~/.codex/accounts/` не удаляются):

```bash
./uninstall.sh
```

---

## Быстрый старт

### 1. Добавление аккаунтов (один раз на аккаунт)

```bash
# Сохранить текущий авторизованный ~/.codex/auth.json как слот 1:
cx save 1

# Добавить дополнительные аккаунты (запускает изолированный OAuth в инкогнито):
cx add bob@example.com
cx add
```

### 2. Проверка квот и переключение слотов

```bash
cx                 # Параллельный запрос актуальных 5ч/7д квот и времени сброса
cx -o              # Мгновенный офлайн-просмотр локального статуса
cx watch           # Монитор с посекундным отсчётом ([r] обновить, [b] лучший, [1-9] слот, [q] выход)
cx best            # Автовыбор слота с минимальным расходом за 5ч (затем за 7д)
cx 2               # Переключиться на слот 2 (обратная запись старого токена + перезапуск ChatGPT.app)
cx 2 -n            # Переключить только ~/.codex/auth.json (без перезапуска ChatGPT.app)
cx next            # Перейти к следующему готовому слоту
```

### 3. Автоматическое переключение и продолжение сессии

#### Режим CLI (macOS и Linux)

```bash
cx exec "Запусти набор тестов и исправь все падающие тесты"
```

#### Десктопный режим macOS (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

Также можно вручную запустить переключение и продолжение для последнего десктопного диалога:

```bash
cx resume               # Выбрать лучший слот и продолжить последнюю десктопную ветку
cx resume 2             # Переключиться на слот 2 и продолжить
```

---

## Поддержка 16 языков

Соответствует 16-языковому охвату [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ru.md) и [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ru.md) (см. [I18N.md](I18N.md)):

```bash
cx lang ru              # Сохранить русский как язык CLI по умолчанию (~/.codex/accounts/lang)
cx lang auto            # Следовать системной локали (LC_ALL / LC_MESSAGES / LANG)
cx --lang en            # Переопределить язык для одной команды (или задать CX_LANG=en)
```

---

## Безопасность и конфиденциальность

- **Только локальное хранение**: все слоты, учётные данные и журналы хранятся строго локально в `~/.codex/accounts/` (каталог `0700`, файлы `0600`) с атомарной записью (`mkstemp` + `fsync` + `os.replace`) и блокировкой `flock`.
- **Никаких сторонних серверов**: сетевые запросы отправляются исключительно на официальные эндпоинты OpenAI (`https://chatgpt.com/backend-api/wham/usage` и официальный OAuth `codex app-server`).
- **Не коммитьте учётные данные**: держите `~/.codex/accounts/` и `auth.json` вне git-репозиториев. Файл `.gitignore` по умолчанию блокирует типовые имена файлов с учётными данными.
- **Невмешательство**: если в `~/.codex/config.toml` задан сторонний `model_provider` (отличный от `openai`), десктопное автопереключение автоматически приостанавливается.

---

## Запуск тестов

Все тесты выполняются в изолированных временных каталогах на синтетических фикстурах и никогда не затрагивают ваш настоящий `~/.codex/`:

```bash
python3 -m unittest discover -s tests -v
```

---

## Лицензия

[MIT](LICENSE)

# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · **English** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-Forum-ff9900?style=flat-square" alt="Tokenhub FREE Forum"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/en/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Free Credits Directory"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.en.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare repository"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.en.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Auto Check-in Extension"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

Zero-dependency local multi-account switcher, live quota monitor, and automatic failover/session-resume assistant for **Codex CLI** and **macOS ChatGPT.app (Codex Desktop)**, localized in **16 languages** matching [**AI Coding Free Credits Directory**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.en.md) (简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

No local reverse proxy, no app re-signing, and no third-party Python dependencies (pure Python 3 standard library): authenticate each ChatGPT Plus / Team / Business account once via official OAuth, monitor real-time **5h / 7d quotas & reset countdowns**, switch slots in one command, or automatically failover and continue your interrupted conversation when a slot hits its usage limit.

---

## Highlights

- **Zero-dependency CLI (`cx`)**: Pure Python 3 stdlib + system `curl`. Works out of the box without modifying your proxy or custom API setup.
- **Live 5h / 7d Quota Dashboard**: Queries all slots in parallel via the official usage endpoint; `cx watch` provides a live per-second countdown dashboard with single-key refresh & slot switching.
- **Lossless `refresh_token` Write-Back**: Before switching, `cx` safely stops `ChatGPT.app` (unless `-n` is passed), writes any rotated `refresh_token` from `~/.codex/auth.json` back to its owning slot, and atomically installs the target slot.
- **Isolated Incognito OAuth (`cx add` / `cx login`)**: Spawns official `codex app-server` inside a temporary `CODEX_HOME` and opens an incognito browser window—zero interference with your running `ChatGPT.app` or normal browser cookies.
- **Built-in RFC 6238 TOTP (2FA) Helper**: Optionally stores credentials/TOTP secrets in `0600`-protected local files; press `e` / `p` / `t` during login to copy email, password (never echoed), or live 6-digit 2FA codes to clipboard.
- **Automatic Quota Failover + Same-Session Resume**:
  - **CLI (`cx exec`)**: Wraps `codex exec`; on hitting a usage/rate limit, automatically picks the slot with the most headroom, switches credentials, and resumes the exact same `thread_id`.
  - **macOS `ChatGPT.app` Bridge (Optional)**: Hooks into `ChatGPT.app` via the official `CODEX_CLI_PATH` environment variable using a transparent stdio JSON-RPC bridge. Detects `usageLimitExceeded` / verified `rateLimitExceeded`, switches to the best available slot, restarts the app, and injects a continuation turn directly into the **same `threadId`**.

---

## Example Output

```text
$ cx --lang en
   Slot Plan  5h Used  5h Reset             7d Used       Email
------------------------------------------------------------------------------------------------
   1    plus  0%       Full (idle)          34% (12/19)   alice@example.com
   2    plus  0%       Full (idle)          16% (12/19)   bob@example.com
   3    plus  100% Full 14:28 (in 2h15m)    22% (12/19)   charlie@example.com
*  4    team  18%      16:40 (in 4h27m)     12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
Active: Slot 4 | Available 3/4 | ChatGPT.app: Running
```

---

## Requirements

- **Python 3.11+** (3.10 works as well; `config.toml` checks use stdlib `tomllib` on 3.11+)
- **Codex CLI** (`codex` on `PATH`, or macOS `/Applications/ChatGPT.app`)
- `curl` (reads `HTTPS_PROXY`/`ALL_PROXY`, plus macOS system proxy via `scutil --proxy`)
- **OS support**:
  - **macOS**: Full support for Codex CLI + `ChatGPT.app` switching, desktop notifications, and the JSON-RPC auto-failover bridge
  - **Linux**: Full support for Codex CLI switching, live quota queries, `cx watch`, `cx add`, `cx exec`, and TOTP (`wl-copy` / `xclip` / `xsel`)

---

## Installation

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. Install CLI and bridge binaries into ~/.local/bin
./install.sh

# 2. (Optional, macOS only) Register CODEX_CLI_PATH LaunchAgent for ChatGPT.app auto-failover
./install.sh --enable-desktop-bridge
```

Make sure `~/.local/bin` is on your `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Uninstall (preserves saved account slots under `~/.codex/accounts/`):

```bash
./uninstall.sh
```

---

## Quick Start

### 1. Enroll Accounts (One-Time Per Account)

```bash
# Save your currently logged-in ~/.codex/auth.json as slot 1:
cx save 1

# Add more accounts (launches isolated incognito OAuth):
cx add bob@example.com
cx add
```

### 2. Inspect Quotas & Switch Slots

```bash
cx                 # Parallel live 5h/7d quota & reset times
cx -o              # Instant offline status view
cx watch           # Live 1-second countdown TUI ([r] refresh, [b] best, [1-9] switch, [q] quit)
cx best            # Auto-pick slot with lowest 5h (then 7d) usage
cx 2               # Switch to slot 2 (write-back old token + restart ChatGPT.app)
cx 2 -n            # Switch ~/.codex/auth.json only (do not restart ChatGPT.app)
cx next            # Rotate to next ready slot
```

### 3. Automatic Failover & Same-Session Resume

#### CLI Mode (macOS & Linux)

```bash
cx exec "Run the test suite and fix all failing tests"
```

#### macOS Desktop Mode (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

You can also trigger a manual switch-and-resume on the latest desktop conversation:

```bash
cx resume               # Pick best slot and resume latest desktop thread
cx resume 2             # Switch to slot 2 and resume
```

---

## Multi-Language Support

Matches the 16-language scope of [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.en.md) and [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.en.md) (see [I18N.md](I18N.md)):

```bash
cx lang en              # Persist English as default CLI language (~/.codex/accounts/lang)
cx lang auto            # Follow system locale env (LC_ALL / LC_MESSAGES / LANG)
cx --lang ja            # Override language for a single command (or set CX_LANG=de)
```

---

## Security & Privacy

- **Local-only storage**: All slots, credentials, and logs remain strictly local in `~/.codex/accounts/` (`0700` directory, `0600` files) with atomic writes (`mkstemp` + `fsync` + `os.replace`) and `flock` locking.
- **No third-party servers**: Network calls go exclusively to official OpenAI endpoints (`https://chatgpt.com/backend-api/wham/usage` and official `codex app-server` OAuth).
- **Never commit credentials**: Keep `~/.codex/accounts/` and `auth.json` outside git repos. `.gitignore` blocks common credential filenames by default.
- **Non-interference**: If `~/.codex/config.toml` sets a custom `model_provider` (anything other than `openai`), desktop auto-failover automatically stands down.

---

## Running Tests

All tests run in isolated temporary directories using synthetic fixtures and never touch your real `~/.codex/`:

```bash
python3 -m unittest discover -s tests -v
```

---

## License

[MIT](LICENSE)

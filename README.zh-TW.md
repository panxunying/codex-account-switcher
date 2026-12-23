# Codex Account Switcher (`cx`)

[简体中文](README.md) · **繁體中文** · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [架構與原理](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%E8%AB%96%E5%A3%87-ff9900?style=flat-square" alt="Tokenhub FREE 社群"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/zh-TW/"><img src="https://img.shields.io/badge/%E5%B0%8E%E8%A6%BD-AI%20Coding%20%E5%85%8D%E8%B2%BB%E9%A1%8D%E5%BA%A6-22d3ee?style=flat-square" alt="AI Coding 免費額度導覽"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.zh-TW.md"><img src="https://img.shields.io/badge/%E9%85%8D%E5%A5%97%E5%84%B2%E5%AD%98%E5%BA%AB-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare 儲存庫"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.zh-TW.md"><img src="https://img.shields.io/badge/%E9%85%8D%E5%A5%97%E6%93%B4%E5%85%85%E5%8A%9F%E8%83%BD-%E5%A4%9A%E7%AB%99%E8%87%AA%E5%8B%95%E7%B0%BD%E5%88%B0-10b981?style=flat-square" alt="多站自動簽到擴充功能"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

專為 **Codex CLI** 與 **macOS ChatGPT.app（Codex 桌面版）** 打造的零相依性本機多帳號切換器、即時額度監控面板與自動容錯切號／原對話續跑助手，完整支援與 [**AI Coding 免費額度導覽**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.zh-TW.md) 一致的 **16 種語言**（简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia）。

無須本機反向代理、無須重新簽署應用程式，也不需任何第三方 Python 套件（純 Python 3 標準函式庫）：每個 ChatGPT Plus / Team / Business 帳號只需透過官方 OAuth 一次性登入並匯入槽位，即可隨時監控即時 **5h / 7d 額度與重置倒數**、一行指令快速切換槽位，或在單一帳號達到額度上限時**自動切換至最充裕帳號並於原對話無縫續跑**。

---

## 核心特色

- **零相依性 CLI（`cx`）**：僅採用 Python 3 標準函式庫 + 系統 `curl`，預設不更動你既有的代理伺服器或自訂 API 設定。
- **即時 5h / 7d 額度看板**：透過官方用量端點並行查詢所有槽位；`cx watch` 提供每秒更新的終端機倒數看板，並支援單鍵立即更新與快速切換槽位。
- **無損回寫 `refresh_token`**：切號前會先安全關閉 `ChatGPT.app`（除非加上 `-n`），自動將 `~/.codex/auth.json` 中最新輪替的 OAuth `refresh_token` 回寫至原屬槽位，再以原子方式套用目標槽位。
- **隔離無痕 OAuth 登入（`cx add` / `cx login`）**：在臨時隔離的 `CODEX_HOME` 中啟動官方 `codex app-server` 並開啟無痕瀏覽器視窗，完全不干擾執行中的 `ChatGPT.app` 或一般瀏覽器 Cookie。
- **內建 RFC 6238 TOTP（2FA）助手**：可選擇將信箱／密碼／2FA 金鑰儲存在 `0600` 權限的本機清單中；登入過程中按單鍵 `e` / `p` / `t` 即可複製信箱、密碼（終端機不顯示明文）或即時 6 位數驗證碼至剪貼簿。
- **額度耗盡自動切號 + 原對話無縫續跑**：
  - **CLI 模式（`cx exec`）**：封裝 `codex exec`，於達到用量／頻率上限時自動挑選額度最充裕的槽位、切換憑證，並沿用同一個 `thread_id` 繼續執行。
  - **macOS `ChatGPT.app` 橋接（選用）**：透過官方支援的 `CODEX_CLI_PATH` 環境變數掛載透明 stdio JSON-RPC 橋接。偵測到 `usageLimitExceeded` 或經二次核驗的 `rateLimitExceeded` 時，自動切換至最佳可用槽位、重啟應用程式，並直接向**同一 `threadId`** 注入續跑指令。

---

## 終端機輸出範例

```text
$ cx --lang zh-TW
   槽位 方案  5h已用   5h重置時間           7d已用        信箱
------------------------------------------------------------------------------------------------
   1    plus  0%       滿額待用             34% (12/19)   alice@example.com
   2    plus  0%       滿額待用             16% (12/19)   bob@example.com
   3    plus  100% 滿  14:28 (2h15m後)      22% (12/19)   charlie@example.com
*  4    team  18%      16:40 (4h27m後)      12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
目前生效：槽位 4 | 可用 3/4 | ChatGPT.app：執行中
```

---

## 環境需求

- **Python 3.11+**（Python 3.10 亦可執行；3.11+ 下將使用標準函式庫 `tomllib` 檢查 `config.toml`）
- **Codex CLI**（`PATH` 中的 `codex`，或 macOS 的 `/Applications/ChatGPT.app`）
- `curl`（自動讀取 `HTTPS_PROXY`/`ALL_PROXY`，以及透過 `scutil --proxy` 讀取 macOS 系統代理）
- **支援作業系統**：
  - **macOS**：完整支援 Codex CLI + `ChatGPT.app` 切換、桌面通知與 JSON-RPC 自動切號橋接
  - **Linux**：完整支援 Codex CLI 切換、即時額度查詢、`cx watch`、`cx add`、`cx exec` 與 TOTP（剪貼簿支援 `wl-copy` / `xclip` / `xsel`）

---

## 安裝方式

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. 將 CLI 與橋接執行檔安裝至 ~/.local/bin
./install.sh

# 2. （選用，僅限 macOS）為 ChatGPT.app 自動切號註冊 CODEX_CLI_PATH LaunchAgent
./install.sh --enable-desktop-bridge
```

確認 `~/.local/bin` 已加入 `PATH`：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

移除安裝（保留 `~/.codex/accounts/` 下已儲存的帳號槽位）：

```bash
./uninstall.sh
```

---

## 快速上手

### 1. 登入並匯入帳號（每個帳號只需執行一次）

```bash
# 將目前已登入的 ~/.codex/auth.json 儲存為槽位 1：
cx save 1

# 新增更多帳號（啟動隔離無痕 OAuth）：
cx add bob@example.com
cx add
```

### 2. 檢視額度與切換槽位

```bash
cx                 # 並行查詢即時 5h/7d 額度與重置時間
cx -o              # 離線快速檢視本機槽位狀態
cx watch           # 每秒更新倒數 TUI（[r] 更新、[b] 最充裕、[1-9] 切槽位、[q] 離開）
cx best            # 自動選取 5h（次選 7d）已用最低的可用槽位
cx 2               # 切換至槽位 2（回寫舊權杖 + 重啟 ChatGPT.app）
cx 2 -n            # 僅切換 ~/.codex/auth.json（不重啟 ChatGPT.app）
cx next            # 輪替至下一個已就緒槽位
```

### 3. 自動切號與原對話續跑

#### CLI 模式（macOS 與 Linux）

```bash
cx exec "執行測試套件並修復所有失敗的測試"
```

#### macOS 桌面模式（`ChatGPT.app`）

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

你也可以隨時針對最新的桌面對話手動觸發切號並續跑：

```bash
cx resume               # 自動挑選最充裕槽位並續跑最新桌面對話
cx resume 2             # 切換至槽位 2 並續跑
```

---

## 多語言支援

與 [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.zh-TW.md) 及 [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.zh-TW.md) 保持一致的 16 種語言範圍（詳見 [I18N.md](I18N.md)）：

```bash
cx lang zh-TW           # 永久將預設 CLI 語言設為繁體中文（寫入 ~/.codex/accounts/lang）
cx lang auto            # 自動跟隨系統語系環境變數（LC_ALL / LC_MESSAGES / LANG）
cx --lang en            # 單次指令指定其他語言（或設定環境變數 CX_LANG=zh-TW）
```

支援語系代碼：`zh-CN` / `zh-TW` / `en` / `es` / `pt-BR` / `de` / `fr` / `ja` / `ko` / `hi` / `ar` / `ru` / `uk` / `tr` / `th` / `id` / `auto`。

---

## 安全與隱私

- **純本機儲存**：所有槽位、憑證與日誌皆嚴格保存在本機 `~/.codex/accounts/`（目錄權限 `0700`、檔案權限 `0600`），採用原子寫入（`mkstemp` + `fsync` + `os.replace`）與 `flock` 檔案鎖定。
- **不含第三方伺服器**：所有網路連線僅直接存取 OpenAI 官方端點（`https://chatgpt.com/backend-api/wham/usage` 與官方 `codex app-server` OAuth）。
- **切勿提交憑證**：請將 `~/.codex/accounts/` 與 `auth.json` 保留於 Git 儲存庫之外；`.gitignore` 預設已封鎖常見憑證檔名。
- **不干擾自訂設定**：若 `~/.codex/config.toml` 設定了非 `openai` 的自訂 `model_provider`，桌面版自動切號會自動略過。

---

## 執行測試

所有測試均於獨立臨時目錄搭配模擬資料執行，絕不會觸及你真實的 `~/.codex/`：

```bash
python3 -m unittest discover -s tests -v
```

---

## 授權條款

[MIT](LICENSE)

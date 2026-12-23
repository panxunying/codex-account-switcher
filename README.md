# Codex Account Switcher (`cx`)

**简体中文** · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [架构与原理](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%E8%AE%BA%E5%9D%9B-ff9900?style=flat-square" alt="Tokenhub FREE 论坛"></a>
  <a href="https://ai.6659993.xyz/guide/"><img src="https://img.shields.io/badge/%E7%A6%8F%E5%88%A9%E7%AB%99-%E5%9B%BD%E5%86%85%E7%9B%B4%E8%BF%9E%E9%95%9C%E5%83%8F-22d3ee?style=flat-square" alt="福利站国内直连镜像"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare"><img src="https://img.shields.io/badge/%E9%85%8D%E5%A5%97%E5%AF%BC%E8%88%AA-ai--coding--welfare-7c5cff?style=flat-square" alt="AI Coding 福利站导航"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin"><img src="https://img.shields.io/badge/%E9%85%8D%E5%A5%97%E6%89%A9%E5%B1%95-%E5%A4%9A%E7%AB%99%E8%87%AA%E5%8A%A8%E7%AD%BE%E5%88%B0-10b981?style=flat-square" alt="多站自动签到扩展"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 语言支持"></a>
</p>

面向 **Codex CLI** 与 **macOS ChatGPT.app（Codex 桌面端）** 的零依赖本地多账号管理与自动切号续跑工具，支持与 [**AI Coding 福利站导航**](https://github.com/panxunying/ai-coding-welfare) 一致的 **16 种语言**（简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia）。

无需反代、无需修改应用签名、无需第三方依赖（纯 Python 3 标准库）：每个 ChatGPT Plus / Team / Business 账号只需通过官方 OAuth 一次性登录录入槽位，即可随时查看实时 **5h / 7d 额度与刷新倒计时**，支持 **一键切号**、**选最充裕账号**，以及在额度用尽时**自动切号并在原会话无缝续跑**。

---

## 核心特性

- **零依赖单文件 CLI（`cx`）**：仅使用 Python 3 标准库 + 系统 `curl`，默认不修改你的任何网络代理或中转配置。
- **实时 5h / 7d 额度看板**：并行拉取全部槽位的官方 5 小时 / 7 天额度与精确刷新时间；`cx watch` 提供每秒跳动的终端实时倒计时面板，支持单键刷新 / 切号。
- **无损回写 `refresh_token`**：切号前先安全关闭 `ChatGPT.app`（可选 `-n` 仅切 CLI），自动将当前 `~/.codex/auth.json` 最新轮换过的 OAuth `refresh_token` 回写回原槽位，再原子替换目标槽位，防止旧快照失效。
- **隔离无痕登录（`cx add` / `cx login`）**：在临时隔离 `CODEX_HOME` 启动官方 `codex app-server` OAuth 流程并拉起无痕浏览器窗口，不打断当前 `ChatGPT.app` 会话，也不和默认浏览器 Cookie 串号。
- **内置 RFC 6238 TOTP（2FA）助手**：可选在本地 `600` 权限清单中记录账号邮箱/密码/2FA 密钥，登录过程中按单键 `e`/`p`/`t` 直接复制到剪贴板（密码终端不回显）。
- **额度耗尽自动切号 + 原会话无缝续跑**：
  - **终端 `cx exec`**：封装 `codex exec`，运行中撞到 `usageLimitExceeded` / 限额时自动切换至最充裕账号，并用同一 `thread_id` 自动续跑原会话。
  - **macOS `ChatGPT.app` 桌面端桥接（可选）**：通过官方支持的 `CODEX_CLI_PATH` 环境变量挂载轻量 JSON-RPC 透明桥接，监听额度耗尽事件 → 二次核验防误切 → 自动切最满账号并重启应用 → 向**同一 `threadId`** 自动注入续跑指令，同时弹出 macOS 桌面通知。

---

## 终端效果示例

```text
$ cx
   槽位 计划  5h已用   5h刷新时间           7d已用        邮箱
------------------------------------------------------------------------------------------------
   1    plus  0%       满额待用             34% (12/19)   alice@example.com
   2    plus  0%       满额待用             16% (12/19)   bob@example.com
   3    plus  100% 满  14:28 (2h15m后)      22% (12/19)   charlie@example.com
*  4    team  18%      16:40 (4h27m后)      12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
当前生效: 槽位 4 | 可用 3/4 | ChatGPT.app: 运行中
```

> 注：尚未发出本轮首条消息的槽位会显示 `满额待用`（5h 计时器在发出第一条请求后才启动）。

---

## 环境要求

- **Python 3.11+**（Python 3.10 亦可运行，部分 `config.toml` 检测在 3.11+ 的 `tomllib` 下自动生效）
- 已安装 **Codex CLI**（`codex` 在 `PATH` 中，或已安装 macOS `/Applications/ChatGPT.app`）
- `curl`（用于请求官方额度接口，自动读取 `HTTPS_PROXY`/`ALL_PROXY` 或 macOS 系统代理）
- **操作系统**：
  - **macOS**：完整支持 Codex CLI + `ChatGPT.app` 桌面端切换、系统通知与自动切号续跑桥接
  - **Linux**：支持 Codex CLI 切号、实时额度查询、看板、`cx add`、`cx exec` 与 TOTP（剪贴板自动适配 `wl-copy` / `xclip` / `xsel`）

---

## 快速安装

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. 基础安装（将 cx 等脚本安装到 ~/.local/bin）
./install.sh

# 2.（可选，仅 macOS）同时注册 ChatGPT.app 自动切号续跑桥接
./install.sh --enable-desktop-bridge
```

如果 `~/.local/bin` 不在 `PATH` 中，请在 `~/.zshrc` 或 `~/.bashrc` 中加入：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

卸载方式（默认保留 `~/.codex/accounts/` 下已保存的账号凭证）：

```bash
./uninstall.sh
```

---

## 快速上手

### 1. 录入账号（每个号仅需 1 次）

```bash
# 如果当前 ~/.codex/auth.json 已经登录了 1 个 ChatGPT 账号，直接保存为槽位 1：
cx save 1

# 添加第 2、3、4... 个账号（自动分配空槽位，拉起无痕浏览器完成官方 OAuth）：
cx add bob@example.com
cx add                        # 也可以省略邮箱，授权完成后自动识别
```

> 如果目标账号带有 2FA（TOTP），可传入 `--totp <BASE32_SECRET>`（以及可选 `--password`），登录界面按单键 `e` / `p` / `t` 即可直接复制邮箱 / 密码 / 实时 6 位验证码。

### 2. 日常查看与切号

```bash
cx                 # 并行查看所有槽位实时 5h / 7d 额度与刷新时间
cx -o              # 离线秒看本地槽位状态（不联网）
cx watch           # 打开每秒跳动的倒计时看板（支持按键 r 刷新 / b 切最满 / 1-9 切号 / q 退出）
cx best            # 自动挑 5h 已用最少（次选 7d 已用最少）的可用账号一键切换
cx 2               # 一键切到槽位 2（自动回写旧号最新令牌 + 重启 ChatGPT.app）
cx 2 -n            # 仅切换 ~/.codex/auth.json，不重启 ChatGPT.app（适合纯终端使用）
cx next            # 顺延轮换到下一个已就绪槽位
```

### 3. 开启自动切号 + 原会话续跑

#### 方式 A：终端任务（macOS & Linux 通用，无需桌面桥接）

```bash
cx exec "运行测试并修复所有失败用例"
cx exec -- --full-auto "重构支付模块并补齐单元测试"
```

当 `codex exec` 执行过程中撞到额度上限时，`cx exec` 会自动选出下一个额度最充裕的槽位、完成切换，并调用 `codex exec resume <thread_id>` 在**原会话**继续完成任务。

#### 方式 B：macOS `ChatGPT.app` 桌面端无感自动切号续跑

1. 安装并注册桌面端桥接（通过 `launchctl setenv CODEX_CLI_PATH` + `LaunchAgent`，不修改 `/Applications/ChatGPT.app` 本体）：
   ```bash
   ./install.sh --enable-desktop-bridge
   ```
2. 开启自动切号并重载一次 `ChatGPT.app`：
   ```bash
   cx auto on
   cx auto reload
   cx auto status
   ```
3. 之后正常在 `ChatGPT.app` 中工作即可。当当前账号触发 `usageLimitExceeded` / 限额时，桥接层会自动：
   - 记录当前中断会话的 `threadId`、工作目录、模型与推理配置；
   - 并行检测其余槽位实时额度（偶发限流会二次核验，避免误切）；
   - 自动切换至最充裕槽位并重启 `ChatGPT.app`；
   - 重启完成后自动向**原 `threadId`** 注入续跑指令继续干活（发送瞬间撞限额则会原样重放你的原消息）。

也可以随时手动切号并在桌面端最近会话自动续跑：

```bash
cx resume               # 自动选最充裕槽位并在最近会话续跑
cx resume 2             # 切到槽位 2 并在最近会话续跑
cx resume --switch-away # 强制避开当前槽位
```

---

## 命令速查表

| 命令 | 说明 |
| :--- | :--- |
| `cx` / `cx ls` / `cx q` | 并行查询所有槽位实时 5h / 7d 额度与刷新时间（`-o` 离线查看） |
| `cx watch [间隔秒数]` | 实时每秒倒计时看板（默认 60s 同步云端；按键 `r`/`b`/`1-9`/`q`） |
| `cx best [-n]` | 自动切换到 5h 额度最充裕（次选 7d 最少）的槽位 |
| `cx <槽位号> [-n] [-f]` | 切换到指定槽位（简写等同 `cx use <槽位号>`） |
| `cx next [-n]` | 轮换到下一个已就绪槽位 |
| `cx add [邮箱]` | 新增槽位并通过隔离 `app-server` + 无痕浏览器完成一次性 OAuth |
| `cx login <槽位号>` | 重新登录或刷新已有槽位凭证 |
| `cx save [槽位号] [-f]` | 将当前 `~/.codex/auth.json` 保存到对应槽位 |
| `cx sync` | 手动将当前 `~/.codex/auth.json` 最新令牌回写回所属槽位 |
| `cx rm <槽位号>` | 移除指定槽位及其本地凭证 |
| `cx totp <槽位号>` | 计算并复制该槽位的实时 6 位 2FA 验证码 |
| `cx copy <槽位号> [e\|p\|t]` | 交互式或单项复制邮箱 / 密码 / 2FA 码到剪贴板 |
| `cx auto [on\|off\|status\|reload\|log]` | 管理桌面端额度耗尽自动切号续跑与日志 |
| `cx resume [槽位号]` | 手动切换槽位并在桌面端最近会话继续工作 |
| `cx exec [参数...] <提示词>` | 终端封装 `codex exec`，撞限额自动换号续跑原会话 |
| `cx lang [语种\|auto]` | 查看或设置 CLI 默认语言（`zh-CN`/`en`/`hi`/`pt-BR`/`ja`/`de`/`auto`） |

---

## 多语言支持

与主站 [`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare) 和 [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin) 保持一致的 16 语言本地化（详见 [I18N.md](I18N.md)）：

```bash
cx lang zh-CN          # 永久切换为简体中文（写入 ~/.codex/accounts/lang）
cx lang auto           # 恢复自动跟随系统环境变量（LC_ALL / LC_MESSAGES / LANG）
cx --lang ja           # 单次以日语输出（也可使用环境变量 CX_LANG=en）
```

---

## 环境变量（可选）

| 变量 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `CX_LANG` | 自动检测系统语言 | 覆盖 CLI 输出语言（`zh-CN`/`en`/`hi`/`pt-BR`/`ja`/`de`/`auto`） |
| `CODEX_HOME` | `~/.codex` | 自定义 Codex 数据目录 |
| `CX_CODEX_BIN` | 自动探测 `codex` | 指定 `codex` 可执行文件路径 |
| `CX_CHATGPT_APP` | `/Applications/ChatGPT.app` | 指定 macOS 桌面应用路径（亦自动探测 `Codex.app`） |
| `CX_REAL_CODEX_BIN` | 自动探测应用内置 CLI | 供 `cx-codex-bridge` 指定真实底层 `codex` 路径 |
| `HTTPS_PROXY` / `ALL_PROXY` | macOS 自动读取系统代理 | 额度接口请求代理 |

---

## 隐私与安全说明

- **纯本地存储**：所有账号清单与 OAuth 凭证仅保存在本机 `~/.codex/accounts/`，目录权限强制 `0700`，凭证/清单/状态文件强制 `0600`，写入全部采用 `mkstemp` + `fsync` + `os.replace` 原子落盘并配合 `flock` 文件锁。
- **不上传任何数据**：本工具仅在本地操作 `~/.codex/auth.json`，联网请求只直接访问 OpenAI 官方接口（`https://chatgpt.com/backend-api/wham/usage` 与官方 `codex app-server` OAuth 流程），不含任何第三方遥测或中转服务器。
- **保护好你的凭证**：切勿将 `~/.codex/accounts/`、`auth.json` 或 `roster.json` 提交到任何 Git 仓库。仓库 `.gitignore` 已默认屏蔽所有凭证与运行时文件。
- **合规提醒**：请遵守 OpenAI / ChatGPT 的服务条款，仅将本工具用于管理你本人合法持有的账号；如在 `~/.codex/config.toml` 中配置了自定义 `model_provider`，自动切号桥接会自动跳过，不会干扰自定义 API 端点。

---

## 运行测试

项目自带完全隔离的单元测试与模拟 JSON-RPC 端到端测试（全部使用临时目录与虚拟测试数据，不会读写你真实的 `~/.codex/`）：

```bash
python3 -m unittest discover -s tests -v
```

---

## License

[MIT](LICENSE)

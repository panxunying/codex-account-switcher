# Architecture & Design (`cx`)

本文档说明 `codex-account-switcher` 的底层实现机制与安全边界，便于二次开发与代码审计。

---

## 1. 凭证槽位与无损轮换机制

Codex CLI 与 macOS `ChatGPT.app` 共用 `$CODEX_HOME/auth.json`（默认 `~/.codex/auth.json`）。本工具在 `$CODEX_HOME/accounts/`（`0700` 权限）下维护独立槽位：

```text
~/.codex/accounts/
├── .cx.lock               # flock 排他锁，防止并发读写冲突
├── roster.json            # 槽位索引（slot / email / 可选 password / 可选 totp_secret，0600）
├── slot-1.auth.json       # 各槽位完整 OAuth auth.json 快照（0600）
├── slot-2.auth.json
├── auto.json              # 自动切号配置（开关、冷却、10 分钟上限、续跑提示词）
├── auto-history.json      # 最近 50 条自动切号历史（用于防死循环限频）
├── .bridge-pid.json       # 当前活跃桌面桥接进程 PID 与协议版本
└── .pending-resume.json   # 一次性跨重启续跑交接文件（消费即删除，TTL 180s）
```

### 为什么切换前必须「先关应用再回写」

OpenAI OAuth 的 `refresh_token` 采用单次轮换（rotation）策略。如果只把旧快照覆盖到 `~/.codex/auth.json` 而不把当前账号刷新过的新令牌回写回原槽位，下次切回该槽位时就会触发 `token_revoked` / `401`。

因此 `switch_to_slot()` 严格执行以下步骤：
1. 获取 `.cx.lock` 排他锁；
2. 若未传 `-n` 且桌面端正在运行，通过 `osascript` 优雅退出 `ChatGPT.app` 并等待底层 `app-server` 退出，避免退出时写盘竞态；
3. 解析当前 `~/.codex/auth.json` 的 JWT 声明（`email`、`last_refresh`、`iat`），若比对应槽位快照更新，则原子回写至 `slot-<N>.auth.json`；
4. 使用 `mkstemp` + `fchmod(0o600)` + `fsync` + `os.replace` 原子写入目标槽位至 `~/.codex/auth.json`；
5. 若此前桌面端在运行，重新拉起 `ChatGPT.app`。

---

## 2. 隔离无痕登录流程（`cx add` / `cx login`）

直接运行 `codex login` 会覆写当前的 `~/.codex/auth.json`，并调用默认浏览器复用已登录的 ChatGPT Cookie，容易导致串号或打断正在进行的桌面端任务。

`cx` 采用隔离的官方 JSON-RPC 登录协议：
1. 在 `~/.codex/accounts/.login-slot-<N>-xxxx/` 创建临时 `CODEX_HOME`（`0700`）；
2. 以 `cli_auth_credentials_store="file"` 启动子进程 `codex app-server`；
3. 发送 `initialize` → `initialized` → `account/login/start`（`type="chatgpt"`），获取官方 `authUrl` 并附加 `prompt=login`；
4. 用独立无痕浏览器窗口打开 `authUrl`（终端保持 cbreak 单键监听 `e`/`p`/`t`/`i`/`q`）；
5. 监听 `account/login/completed`，校验生成的临时 `auth.json` 中的 `email` 与目标槽位一致后，原子落盘到目标 `slot-<N>.auth.json`，最后清理临时目录。

---

## 3. 并行实时 5h / 7d 额度探测

- 使用 `ThreadPoolExecutor`（最多 8 并发）并行请求 `https://chatgpt.com/backend-api/wham/usage`。
- Bearer Token 通过 `curl -K -` 经 stdin 传递，**绝不出现在进程命令行参数（`ps`）中**。
- 代理自动检测优先级：`HTTPS_PROXY` / `https_proxy` / `ALL_PROXY` / `all_proxy` → macOS `scutil --proxy`。
- 空闲窗口判定：当 `used_percent == 0`、`limit_reached == false` 且 `reset_after_seconds >= limit_window_seconds - 5` 时，识别为「满额待用」，避免误展示无意义的 5 小时倒计时。
- `pick_best_slot()` 排序键：`(5h_used_percent, 7d_used_percent, slot_number)`，自动跳过已限流或请求失败槽位。

---

## 4. macOS `ChatGPT.app` 无感自动切号与原会话续跑

Codex 的会话历史持久化在本机 `~/.codex/sessions/rollout-*.jsonl` 与本地 SQLite 中，不强绑定单一 OAuth `account_id`；而 `app-server` 运行时不会热切换账号，必须重启进程以加载新 `auth.json`。

### 架构链路

```text
ChatGPT.app (UI)
   │  stdio JSON-RPC (通过 launchd 环境变量 CODEX_CLI_PATH 启动)
   ▼
cx-codex-bridge  ──▶  cx_desktop_bridge.py (AutoFailoverController)
   │  透明透传所有业务消息，旁路观测 turn/thread/error
   ▼
bundled codex app-server
```

### 状态机细节

1. **客户端请求观测**：记录每个活跃 `threadId` 最近一次 `turn/start` 的可复用参数（`cwd`、`model`、`effort`、`sandboxPolicy`、`approvalPolicy` 等）与用户输入；若收到 `turn/interrupt`，标记该线程为人工中断，防止误判。
2. **服务端错误捕获**：监听三种限额信号：
   - `turn/start` 的 JSON-RPC error 响应（发送瞬间撞限额 → 标记 `pre_turn_failure=True`，重启后原样重放用户的原始 `input`）；
   - `turn/completed`（`status` 为 `failed` / `interrupted` 且 `error` 命中 `usageLimitExceeded` / `rateLimitExceeded` / `sessionBudgetExceeded` 或限额文案）；
   - `error` 通知（`willRetry == false`）。
3. **防抖与后台切换**：合并 1.5s 内并发撞限额的多个线程写入 `.pending-resume.json`，以 `start_new_session=True` 独立进程拉起 `cx _failover`。
4. **二次核验与防循环**：
   - 若错误类型仅为 `rateLimitExceeded`，先拉取当前槽位实时额度：若 `allowed == true` 且 `5h used < 95%`，视为瞬时抖动，直接放弃切换；
   - 强制执行冷却时间（默认 15s）与 10 分钟切换次数上限；
   - 若所有槽位均满额，发系统通知提示最快刷新时间并终止，不死循环；
   - 否则在 `.pending-resume.json` 中写入 `from_slot` / `to_slot` 并执行原子切号 + 重启 `ChatGPT.app`。
5. **重启后双路径原会话续跑**：
   - 新桥接进程在 `initialize` 握手返回成功时（兼容 `initialized` 通知，并以首个业务请求作为兜底），**立即原子 `unlink` 并读取** `.pending-resume.json`（过期 > 180s 自动丢弃，绝不重放）；
   - **路径 A（客户端自动恢复会话）**：监听到客户端发出 `thread/resume` 且返回成功后，等待 1s UI 稳定，注入合成的 `turn/start`（使用内部 ID `__cx_auto_turn_<N>`）；
   - **路径 B（兜底定时器）**：若 7s 内客户端未自动恢复该会话，桥接层主动向 `app-server` 注入内部 `thread/resume`，成功后再注入 `turn/start`；
   - **响应屏蔽**：桥接层拦截并吸收所有 `__cx_auto_*` 内部请求的 JSON-RPC 响应，同时正常放行 `turn/started`、`item/*`、`turn/completed` 等通知，使桌面端 UI 自然渲染续跑进度而不出现未知 `id` 报错。

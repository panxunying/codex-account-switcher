# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **日本語** · [한국어](README.ko.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [Architecture](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%E3%83%95%E3%82%A9%E3%83%BC%E3%83%A9%E3%83%A0-ff9900?style=flat-square" alt="Tokenhub FREE フォーラム"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/ja/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding Free Credits Directory"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.ja.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare repository"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ja.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="Auto Check-in Extension"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

**Codex CLI** と **macOS ChatGPT.app（Codex デスクトップ）** 向けのゼロ依存ローカルマルチアカウント切替・リアルタイム残量監視・自動フェイルオーバー＆同一セッション再開ツール。[**AI Coding Free Credits Directory**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ja.md) と統一された **16 言語**（简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia）に対応しています。

ローカルリバースプロキシ不要・アプリ再署名不要・外部 Python 依存パッケージ不要（Python 3 標準ライブラリのみ）：各 ChatGPT Plus / Team / Business アカウントを公式 OAuth で一度だけ登録すれば、**5h / 7d 枠のリアルタイム残量とリセット時刻**の確認、ワンコマンド切替、上限到達時の**自動切替＆同一スレッド再開**が行えます。

---

## 主な機能

- **ゼロ依存 CLI（`cx`）**：Python 3 標準ライブラリ + システム `curl` のみ。既存のプロキシ設定やカスタム API 設定を変更せずに動作します。
- **リアルタイム 5h / 7d 残量ボード**：全スロットの公式利用枠を並列取得。`cx watch` で毎秒更新のカウントダウン看板を表示し、単キーで更新・切替できます。
- **無損失 `refresh_token` 書き戻し**：切替前に `ChatGPT.app` を安全終了（`-n` で省略可）し、現在の `~/.codex/auth.json` にある最新のローテーション済み `refresh_token` を元のスロットへ書き戻してから目的スロットをアトミック反映します。
- **隔離シークレット OAuth（`cx add` / `cx login`）**：一時 `CODEX_HOME` で公式 `codex app-server` を起動しシークレットウィンドウを開くため、稼働中の `ChatGPT.app` や通常ブラウザの Cookie に干渉しません。
- **RFC 6238 TOTP（2FA）ヘルパー内蔵**：ローカル `0600` 権限ファイルにメール／パスワード／2FA シークレットを任意保存し、ログイン中に `e` / `p` / `t` キーでクリップボードへ即コピーできます。
- **上限到達時の自動切替＋同一セッション再開**：
  - **CLI（`cx exec`）**：`codex exec` をラップし、上限到達時に最も余裕のあるスロットへ切り替えて同じ `thread_id` のまま作業を続行します。
  - **macOS `ChatGPT.app` ブリッジ（任意）**：公式サポートの `CODEX_CLI_PATH` 経由で軽量 JSON-RPC 透過ブリッジを接続し、残量枯渇を検証後に最適スロットへ切替・アプリ再起動し、**同一の `threadId`** へ続行指示を自動注入します。

---

## 出力例

```text
$ cx --lang ja
   スロット プラン 5h使用    5hリセット時刻       7d使用        メール
------------------------------------------------------------------------------------------------
   1        plus   0%        未使用・満額         34% (12/19)   alice@example.com
   2        plus   0%        未使用・満額         16% (12/19)   bob@example.com
   3        plus   100% 上限 14:28 (あと2h15m)    22% (12/19)   charlie@example.com
*  4        team   18%       16:40 (あと4h27m)    12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
現在: スロット 4 | 利用可能 3/4 | ChatGPT.app: 起動中
```

---

## 動作要件

- **Python 3.11+**（3.10 でも動作。3.11+ では `tomllib` で `config.toml` を検査）
- **Codex CLI**（`PATH` 上の `codex`、または macOS の `/Applications/ChatGPT.app`）
- `curl`（`HTTPS_PROXY`/`ALL_PROXY` および macOS システムプロキシを自動認識）
- **対応 OS**：
  - **macOS**：Codex CLI + `ChatGPT.app` 切替・デスクトップ通知・JSON-RPC 自動切替ブリッジに完全対応
  - **Linux**：Codex CLI 切替・リアルタイム残量確認・`cx watch`・`cx add`・`cx exec`・TOTP（`wl-copy` / `xclip` / `xsel`）に対応

---

## インストール

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. CLI とブリッジを ~/.local/bin にインストール
./install.sh

# 2. （任意・macOS のみ）ChatGPT.app 自動切替用 LaunchAgent を登録
./install.sh --enable-desktop-bridge
```

`~/.local/bin` が `PATH` に含まれていることを確認してください：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

アンインストール（`~/.codex/accounts/` に保存済みのスロットは保持されます）：

```bash
./uninstall.sh
```

---

## クイックスタート

### 1. アカウントを登録（1 アカウントにつき初回のみ）

```bash
# 現在ログイン中の ~/.codex/auth.json をスロット 1 に保存:
cx save 1

# 別アカウントを追加（隔離シークレット OAuth を起動）:
cx add bob@example.com
cx add
```

### 2. 残量確認とスロット切替

```bash
cx                 # 全スロットのリアルタイム 5h/7d 残量とリセット時刻を並列取得
cx -o              # オフラインでローカル状態を即表示
cx watch           # 1 秒更新カウントダウン看板（[r] 更新、[b] 最適、[1-9] 切替、[q] 終了）
cx best            # 5h（次点 7d）使用率が最も低いスロットへ自動切替
cx 2               # スロット 2 へ切替（旧トークン書き戻し＋ChatGPT.app 再起動）
cx 2 -n            # ~/.codex/auth.json のみ切替（ChatGPT.app は再起動しない）
cx next            # 次の準備完了スロットへローテーション
```

### 3. 自動切替＆同一セッション再開

#### CLI モード（macOS / Linux）

```bash
cx exec "失敗している単体テストをすべて修正して"
```

#### macOS デスクトップモード（`ChatGPT.app`）

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

手動でスロットを切り替えて最新のデスクトップ会話を続行することもできます：

```bash
cx resume               # 最適スロットを選んで最新スレッドを再開
cx resume 2             # スロット 2 へ切り替えて再開
```

---

## 多言語対応

[`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ja.md) および [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ja.md) と統一された 16 言語に対応（詳細：[I18N.md](I18N.md)）：

```bash
cx lang ja              # デフォルト CLI 言語を日本語に設定（~/.codex/accounts/lang）
cx lang auto            # システム言語（LC_ALL / LC_MESSAGES / LANG）に自動追従
cx --lang en            # 1 回の実行のみ別言語を指定（または環境変数 CX_LANG=ja）
```

---

## セキュリティとプライバシー

- **完全ローカル保存**：スロット・認証情報・ログは `~/.codex/accounts/`（ディレクトリ `0700`・ファイル `0600`）にのみ保存され、アトミック書き込みと `flock` ロックで保護されます。
- **第三者サーバー不使用**：通信先は OpenAI 公式エンドポイント（`https://chatgpt.com/backend-api/wham/usage` および公式 `codex app-server` OAuth）のみです。
- **認証情報をコミットしない**：`~/.codex/accounts/` や `auth.json` を Git リポジトリに含めないでください。
- **カスタムプロバイダ非干渉**：`~/.codex/config.toml` に `openai` 以外の `model_provider` が設定されている場合、デスクトップ自動切替は自動的に待機します。

---

## テスト実行

```bash
python3 -m unittest discover -s tests -v
```

---

## ライセンス

[MIT](LICENSE)

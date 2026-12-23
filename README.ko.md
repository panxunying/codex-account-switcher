# Codex Account Switcher (`cx`)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md) · **한국어** · [हिन्दी](README.hi.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Türkçe](README.tr.md) · [ภาษาไทย](README.th.md) · [Bahasa Indonesia](README.id.md) · [아키텍처](docs/ARCHITECTURE.md)

<p>
  <a href="https://ai.6659993.xyz/"><img src="https://img.shields.io/badge/Tokenhub%20FREE-%ED%8F%AC%EB%9F%BC-ff9900?style=flat-square" alt="Tokenhub FREE 포럼"></a>
  <a href="https://panxunying.github.io/ai-coding-welfare/ko/"><img src="https://img.shields.io/badge/Directory-AI%20Coding%20Free%20Credits-22d3ee?style=flat-square" alt="AI Coding 무료 크레딧 디렉터리"></a>
  <a href="https://github.com/panxunying/ai-coding-welfare/blob/main/README.ko.md"><img src="https://img.shields.io/badge/Companion%20Repo-ai--coding--welfare-7c5cff?style=flat-square" alt="ai-coding-welfare 저장소"></a>
  <a href="https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ko.md"><img src="https://img.shields.io/badge/Companion%20Ext-Auto%20Check--in-10b981?style=flat-square" alt="자동 출석 확장 프로그램"></a>
  <a href="I18N.md"><img src="https://img.shields.io/badge/i18n-16%20Languages-f59e0b?style=flat-square" alt="16 Languages"></a>
</p>

**Codex CLI** 및 **macOS ChatGPT.app(Codex 데스크톱)**용 무의존성 로컬 멀티 계정 전환기, 실시간 할당량 모니터 및 자동 전환·동일 세션 이어하기 도우미입니다. [**AI Coding 무료 크레딧 디렉터리**](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ko.md)와 동일한 **16개 언어**로 현지화되어 있습니다(简体中文 / 繁體中文 / English / Español / Português (Brasil) / Deutsch / Français / 日本語 / 한국어 / हिन्दी / العربية / Русский / Українська / Türkçe / ภาษาไทย / Bahasa Indonesia).

로컬 리버스 프록시, 앱 재서명, 외부 Python 패키지 설치 없이(순수 Python 3 표준 라이브러리) 동작합니다. 각 ChatGPT Plus / Team / Business 계정을 공식 OAuth로 한 번만 등록해 두면 실시간 **5h / 7d 할당량 및 초기화 카운트다운**을 모니터링하고, 명령어 하나로 슬롯을 전환하거나, 사용 한도에 도달했을 때 자동으로 계정을 전환하고 중단된 대화를 그대로 이어갈 수 있습니다.

---

## 주요 기능

- **무의존성 CLI (`cx`)**: 순수 Python 3 표준 라이브러리 + 시스템 `curl`만으로 동작하며, 기존 프록시나 사용자 지정 API 설정을 건드리지 않습니다.
- **실시간 5h / 7d 할당량 대시보드**: 공식 사용량 엔드포인트로 모든 슬롯을 병렬 조회합니다. `cx watch`는 1초 단위 카운트다운 대시보드와 단축키 새로고침·슬롯 전환을 제공합니다.
- **무손실 `refresh_token` 재저장**: 전환 전 `ChatGPT.app`을 안전하게 종료하고(`-n` 지정 시 생략), `~/.codex/auth.json`에서 갱신된 `refresh_token`을 원래 슬롯에 저장한 뒤 대상 슬롯을 원자적으로 적용합니다.
- **격리된 시크릿 OAuth (`cx add` / `cx login`)**: 임시 `CODEX_HOME` 내부에서 공식 `codex app-server`를 실행하고 시크릿 브라우저 창을 열어, 실행 중인 `ChatGPT.app`이나 일반 브라우저 쿠키에 전혀 영향을 주지 않습니다.
- **내장 RFC 6238 TOTP (2FA) 도우미**: `0600` 권한의 로컬 파일에 자격 증명/TOTP 시크릿을 선택적으로 저장할 수 있으며, 로그인 중 `e` / `p` / `t` 키를 눌러 이메일, 비밀번호(화면 미표시), 실시간 6자리 2FA 코드를 클립보드에 즉시 복사합니다.
- **할당량 소진 시 자동 전환 + 동일 세션 이어하기**:
  - **CLI (`cx exec`)**: `codex exec`를 감싸서 사용량/속도 제한에 도달하면 가장 여유로운 슬롯을 자동 선택·전환하고 동일한 `thread_id`에서 작업을 계속합니다.
  - **macOS `ChatGPT.app` 브리지 (선택)**: 공식 `CODEX_CLI_PATH` 환경 변수를 통해 투명한 stdio JSON-RPC 브리지를 연결합니다. `usageLimitExceeded` 또는 검증된 `rateLimitExceeded`를 감지하면 최적 슬롯으로 전환하고 앱을 재시작한 뒤 **동일한 `threadId`**로 이어하기 턴을 자동 주입합니다.

---

## 출력 예시

```text
$ cx --lang ko
   슬롯 요금제 5h 사용    5h 초기화            7d 사용       이메일
------------------------------------------------------------------------------------------------
   1    plus   0%         여유 (미사용)        34% (12/19)   alice@example.com
   2    plus   0%         여유 (미사용)        16% (12/19)   bob@example.com
   3    plus   100% 소진  14:28 (2h15m 후)     22% (12/19)   charlie@example.com
*  4    team   18%        16:40 (4h27m 후)     12% (12/20)   team-dev@example.com
------------------------------------------------------------------------------------------------
현재 활성: 슬롯 4 | 사용 가능 3/4 | ChatGPT.app: 실행 중
```

---

## 요구 사항

- **Python 3.11+** (3.10에서도 동작하며, 3.11+에서는 표준 라이브러리 `tomllib`로 `config.toml` 검사)
- **Codex CLI** (`PATH`의 `codex` 또는 macOS `/Applications/ChatGPT.app`)
- `curl` (`HTTPS_PROXY`/`ALL_PROXY` 및 `scutil --proxy`를 통한 macOS 시스템 프록시 자동 인식)
- **지원 OS**:
  - **macOS**: Codex CLI + `ChatGPT.app` 전환, 데스크톱 알림, JSON-RPC 자동 전환 브리지 전체 지원
  - **Linux**: Codex CLI 전환, 실시간 할당량 조회, `cx watch`, `cx add`, `cx exec`, TOTP (`wl-copy` / `xclip` / `xsel`) 전체 지원

---

## 설치

```bash
git clone https://github.com/panxunying/codex-account-switcher.git
cd codex-account-switcher

# 1. CLI 및 브리지 바이너리를 ~/.local/bin에 설치
./install.sh

# 2. (선택, macOS 전용) ChatGPT.app 자동 전환용 CODEX_CLI_PATH LaunchAgent 등록
./install.sh --enable-desktop-bridge
```

`~/.local/bin`이 `PATH`에 포함되어 있는지 확인하세요:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

제거 (`~/.codex/accounts/`에 저장된 계정 슬롯은 보존됩니다):

```bash
./uninstall.sh
```

---

## 빠른 시작

### 1. 계정 등록 (계정당 최초 1회)

```bash
# 현재 로그인된 ~/.codex/auth.json을 슬롯 1로 저장:
cx save 1

# 계정 추가 (격리된 시크릿 OAuth 실행):
cx add bob@example.com
cx add
```

### 2. 할당량 확인 및 슬롯 전환

```bash
cx                 # 실시간 5h/7d 할당량 및 초기화 시각 병렬 조회
cx -o              # 오프라인 로컬 상태 즉시 확인
cx watch           # 실시간 1초 카운트다운 TUI ([r] 새로고침, [b] 최적, [1-9] 전환, [q] 종료)
cx best            # 5h(그다음 7d) 사용률이 가장 낮은 슬롯 자동 선택
cx 2               # 슬롯 2로 전환 (기존 토큰 재저장 + ChatGPT.app 재시작)
cx 2 -n            # ~/.codex/auth.json만 전환 (ChatGPT.app 재시작 안 함)
cx next            # 다음 준비된 슬롯으로 순환 전환
```

### 3. 자동 전환 및 동일 세션 이어하기

#### CLI 모드 (macOS & Linux)

```bash
cx exec "테스트 스위트를 실행하고 실패하는 테스트를 모두 수정해 줘"
```

#### macOS 데스크톱 모드 (`ChatGPT.app`)

```bash
./install.sh --enable-desktop-bridge
cx auto on
cx auto reload
cx auto status
```

최근 데스크톱 대화에서 수동으로 슬롯 전환 및 이어하기를 실행할 수도 있습니다:

```bash
cx resume               # 최적 슬롯을 선택해 최근 데스크톱 스레드 이어하기
cx resume 2             # 슬롯 2로 전환하고 이어하기
```

---

## 다국어 지원

[`ai-coding-welfare`](https://github.com/panxunying/ai-coding-welfare/blob/main/README.ko.md) 및 [`anyrouter-auto-checkin`](https://github.com/panxunying/anyrouter-auto-checkin/blob/main/README.ko.md)과 동일한 16개 언어 범위를 지원합니다([I18N.md](I18N.md) 참고):

```bash
cx lang ko              # 기본 CLI 언어를 한국어로 저장 (~/.codex/accounts/lang)
cx lang auto            # 시스템 로캘 환경 변수(LC_ALL / LC_MESSAGES / LANG) 따르기
cx --lang en            # 이번 명령에만 다른 언어 사용 (또는 CX_LANG=ko 설정)
```

지원 로캘: `zh-CN` / `zh-TW` / `en` / `es` / `pt-BR` / `de` / `fr` / `ja` / `ko` / `hi` / `ar` / `ru` / `uk` / `tr` / `th` / `id` / `auto`.

---

## 보안 및 개인정보

- **로컬 전용 저장**: 모든 슬롯, 자격 증명, 로그는 `~/.codex/accounts/`(`0700` 디렉터리, `0600` 파일)에만 로컬로 저장되며 원자적 쓰기(`mkstemp` + `fsync` + `os.replace`)와 `flock` 잠금을 사용합니다.
- **제3자 서버 없음**: 네트워크 요청은 공식 OpenAI 엔드포인트(`https://chatgpt.com/backend-api/wham/usage` 및 공식 `codex app-server` OAuth)로만 직접 전송됩니다.
- **자격 증명 커밋 금지**: `~/.codex/accounts/`와 `auth.json`을 Git 저장소 밖에 보관하세요. `.gitignore`가 주요 자격 증명 파일명을 기본 차단합니다.
- **비간섭 설계**: `~/.codex/config.toml`에 `openai` 이외의 사용자 지정 `model_provider`가 설정된 경우 데스크톱 자동 전환은 자동으로 건너뜁니다.

---

## 테스트 실행

모든 테스트는 가상 픽스처를 사용해 격리된 임시 디렉터리에서 실행되며 실제 `~/.codex/`를 건드리지 않습니다:

```bash
python3 -m unittest discover -s tests -v
```

---

## 라이선스

[MIT](LICENSE)

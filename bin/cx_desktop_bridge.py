"""Transparent JSON-RPC bridge for Codex Desktop / ChatGPT.app automatic quota failover & session resume."""
from __future__ import annotations

import copy
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

_BIN_DIR = str(Path(__file__).resolve().parent)
if _BIN_DIR not in sys.path:
    sys.path.insert(0, _BIN_DIR)
import cx_i18n  # noqa: E402

try:
    import tomllib
except ImportError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]

REUSABLE_THREAD_RESUME_KEYS = (
    "approvalPolicy",
    "approvalsReviewer",
    "cwd",
    "model",
    "personality",
    "sandbox",
    "serviceTier",
)
POST_INIT_CLIENT_METHODS = {
    "thread/resume",
    "thread/list",
    "thread/read",
    "account/read",
    "turn/start",
    "model/list",
}
REUSABLE_TURN_KEYS = (
    "approvalPolicy",
    "approvalsReviewer",
    "cwd",
    "disabledPluginIds",
    "effort",
    "model",
    "personality",
    "sandboxPolicy",
    "serviceTier",
    "serviceTierForTurn",
    "summary",
)
QUOTA_ERROR_INFOS = {
    "usageLimitExceeded",
    "rateLimitExceeded",
    "sessionBudgetExceeded",
}
QUOTA_MSG_RE = re.compile(
    r"usage[ _-]?limit|out of credits|credits?[ _-]?depleted|hit your .*limit|"
    r"rate[ _-]?limit.*(reached|exceeded)|quota.*(exceeded|exhausted)|"
    r"you(?:'ve| have) reached your .*limit",
    re.IGNORECASE,
)

CODEX_HOME = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex")).expanduser()
ACCOUNTS_DIR = CODEX_HOME / "accounts"
AUTO_CONFIG_FILE = ACCOUNTS_DIR / "auto.json"
PENDING_RESUME_FILE = ACCOUNTS_DIR / ".pending-resume.json"
BRIDGE_PID_FILE = ACCOUNTS_DIR / ".bridge-pid.json"
LANG_FILE = ACCOUNTS_DIR / "lang"
FAILOVER_LOG_FILE = CODEX_HOME / "log" / "cx-autofailover.log"


def _tr(key: str, **kwargs: object) -> str:
    return cx_i18n.t(key, _lang_file=LANG_FILE, **kwargs)


def _resolve_cx_bin() -> Path:
    env_bin = os.environ.get("CX_BIN")
    if env_bin:
        return Path(env_bin).expanduser()
    sibling = Path(__file__).resolve().parent / "cx"
    if sibling.is_file():
        return sibling
    which_cx = shutil.which("cx")
    if which_cx:
        return Path(which_cx)
    return Path.home() / ".local" / "bin" / "cx"


CX_BIN = _resolve_cx_bin()

DEFAULT_RESUME_PROMPT = cx_i18n.t("default_resume_prompt", _locale="zh-CN")
PENDING_TTL_SECONDS = 180.0
DEBOUNCE_SECONDS = 1.5
RESUME_FALLBACK_DELAY = 7.0
UI_SETTLE_DELAY = 1.0


def _log(msg: str) -> None:
    try:
        FAILOVER_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(FAILOVER_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] [rpc:{os.getpid()}] {msg}\n")
    except OSError:
        pass


def _notify(title: str, subtitle: str, body: str) -> None:
    if sys.platform != "darwin":
        return
    try:
        esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
        script = f'display notification "{esc(body)}" with title "{esc(title)}" subtitle "{esc(subtitle)}"'
        subprocess.Popen(
            ["/usr/bin/osascript", "-e", script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception:
        pass


def _atomic_write_json(dest: Path, obj: object, mode: int = 0o600) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.tmp-", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, dest)
        os.chmod(dest, mode)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _load_auto_config() -> dict:
    if not AUTO_CONFIG_FILE.is_file():
        return {"enabled": False}
    try:
        data = json.loads(AUTO_CONFIG_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"enabled": False}
    except Exception:
        return {"enabled": False}


def _using_official_chatgpt_provider(config_path: Path) -> bool:
    if tomllib is None or not config_path.is_file():
        return True
    try:
        cfg = tomllib.loads(config_path.read_text(encoding="utf-8"))
    except Exception:
        return True
    provider = cfg.get("model_provider")
    return not provider or provider == "openai"


def extract_quota_error_kind(error_obj: object) -> str | None:
    """Return 'usageLimitExceeded', 'rateLimitExceeded', 'sessionBudgetExceeded', or None."""
    if not error_obj:
        return None
    if isinstance(error_obj, dict):
        info = error_obj.get("codexErrorInfo")
        if isinstance(info, str) and info in QUOTA_ERROR_INFOS:
            return info
        if isinstance(info, dict):
            for k in info.keys():
                if k in QUOTA_ERROR_INFOS:
                    return k
        msg = " ".join(
            str(error_obj.get(k) or "")
            for k in ("message", "additionalDetails", "detail")
        )
        if msg and QUOTA_MSG_RE.search(msg):
            if "rate" in msg.lower() and "usage" not in msg.lower() and "credit" not in msg.lower():
                return "rateLimitExceeded"
            return "usageLimitExceeded"
    elif isinstance(error_obj, str) and QUOTA_MSG_RE.search(error_obj):
        return "usageLimitExceeded"
    return None


class AutoFailoverController:
    """Tracks active threads, triggers account failover on quota exhaustion, and resumes threads post-restart."""

    def __init__(self, config_path: Path, send_to_server):
        self.config_path = config_path
        self.send_to_server = send_to_server
        self.lock = threading.Lock()

        # In-memory tracking of active thread turn parameters & recent client requests
        self.thread_turn_params: dict[str, dict] = {}
        self.thread_resume_params: dict[str, dict] = {}
        self.thread_last_input: dict[str, list] = {}
        self.thread_has_started_turn: dict[str, bool] = {}
        self.pending_initialize_reqs: set[object] = set()
        self.pending_turn_start_reqs: dict[object, str] = {}  # req_id -> thread_id
        self.interrupted_threads: set[str] = set()

        # Failover debounce batch (handles concurrent threads hitting quota together)
        self.last_failover_launch_ts: float = 0.0
        self.failover_timer: threading.Timer | None = None
        self.failover_threads: dict[str, dict] = {}
        self.failover_reason: str = "usageLimitExceeded"

        # Post-restart auto-resume state
        self.internal_req_callbacks: dict[str, object] = {}
        self.internal_seq = 0
        self.watched_client_resumes: dict[object, str] = {}  # client req_id -> thread_id
        self.pending_resume_threads: dict[str, dict] = {}
        self.pending_resume_meta: dict = {}
        self.initialized_seen = False

    def _next_internal_id(self, prefix: str) -> str:
        with self.lock:
            self.internal_seq += 1
            return f"__cx_auto_{prefix}_{self.internal_seq}"

    def _send_internal(self, method: str, params: dict, prefix: str, callback) -> None:
        req_id = self._next_internal_id(prefix)
        with self.lock:
            self.internal_req_callbacks[req_id] = callback
        payload = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
        line = (json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        self.send_to_server(line)

    # ---- Client -> Server inspection ----

    def observe_client_message(self, msg: dict) -> None:
        if not isinstance(msg, dict):
            return
        method = msg.get("method")
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
        req_id = msg.get("id")

        if method == "initialize":
            if req_id is not None:
                with self.lock:
                    self.pending_initialize_reqs.add(req_id)
            return

        if method == "initialized":
            self._on_client_initialized("client initialized notification")
            return

        if not self.initialized_seen and method in POST_INIT_CLIENT_METHODS:
            self._on_client_initialized(f"first post-init client method ({method})")

        if method == "thread/resume":
            tid = params.get("threadId")
            if isinstance(tid, str) and tid:
                saved_resume = {
                    k: copy.deepcopy(params[k])
                    for k in REUSABLE_THREAD_RESUME_KEYS
                    if k in params and params[k] is not None
                }
                with self.lock:
                    if saved_resume:
                        self.thread_resume_params[tid] = saved_resume
                    if tid in self.pending_resume_threads and req_id is not None:
                        self.watched_client_resumes[req_id] = tid
                        _log(f"observed client thread/resume for pending thread {tid}")
            return

        if method == "turn/interrupt":
            tid = params.get("threadId")
            if isinstance(tid, str) and tid:
                with self.lock:
                    self.interrupted_threads.add(tid)
            return

        if method == "turn/start":
            tid = params.get("threadId")
            if isinstance(tid, str) and tid:
                saved_params = {
                    k: copy.deepcopy(params[k])
                    for k in REUSABLE_TURN_KEYS
                    if k in params and params[k] is not None
                }
                with self.lock:
                    self.interrupted_threads.discard(tid)
                    self.thread_turn_params[tid] = saved_params
                    if isinstance(params.get("input"), list):
                        self.thread_last_input[tid] = copy.deepcopy(params["input"])
                    self.thread_has_started_turn[tid] = False
                    if req_id is not None:
                        self.pending_turn_start_reqs[req_id] = tid
                        if len(self.pending_turn_start_reqs) > 64:
                            oldest = next(iter(self.pending_turn_start_reqs))
                            self.pending_turn_start_reqs.pop(oldest, None)

    def _on_client_initialized(self, trigger: str = "initialized") -> None:
        with self.lock:
            if self.initialized_seen:
                return
            self.initialized_seen = True

        # Consume .pending-resume.json only once the real desktop session finishes handshake
        if not PENDING_RESUME_FILE.is_file():
            return
        _log(f"handshake ready via {trigger}; loading pending-resume file")
        try:
            raw = PENDING_RESUME_FILE.read_text(encoding="utf-8")
            data = json.loads(raw)
        except Exception as exc:
            _log(f"failed reading pending-resume file: {exc}")
            PENDING_RESUME_FILE.unlink(missing_ok=True)
            return

        # Atomically unlink immediately so no second process or future restart can replay it
        try:
            PENDING_RESUME_FILE.unlink()
        except FileNotFoundError:
            return
        except OSError:
            return

        created_at = float(data.get("created_at") or 0)
        age = time.time() - created_at
        if age > PENDING_TTL_SECONDS or age < -30:
            _log(f"discarded stale pending-resume (age={age:.1f}s)")
            return

        threads = data.get("threads") or []
        if not isinstance(threads, list) or not threads:
            return

        with self.lock:
            self.pending_resume_meta = {
                "from_slot": data.get("from_slot"),
                "to_slot": data.get("to_slot"),
            }
            for item in threads:
                tid = item.get("thread_id") if isinstance(item, dict) else None
                if isinstance(tid, str) and tid:
                    self.pending_resume_threads[tid] = item

        _log(
            f"armed post-restart auto-resume for {len(self.pending_resume_threads)} thread(s) "
            f"(slot {data.get('from_slot')} -> {data.get('to_slot')})"
        )
        t = threading.Timer(RESUME_FALLBACK_DELAY, self._fallback_resume_remaining)
        t.daemon = True
        t.start()

    def _fallback_resume_remaining(self) -> None:
        with self.lock:
            remaining = list(self.pending_resume_threads.items())
            self.pending_resume_threads.clear()
        for tid, item in remaining:
            _log(f"client did not auto-resume {tid} within {RESUME_FALLBACK_DELAY}s; injecting thread/resume + turn/start")
            saved_resume = copy.deepcopy(item.get("resume_params") or {})
            resume_params: dict = {**saved_resume, "threadId": tid}
            cwd = (item.get("turn_params") or {}).get("cwd")
            if cwd and "cwd" not in resume_params:
                resume_params["cwd"] = cwd

            def _after_resume(resp: dict, _tid=tid, _item=item) -> None:
                if "error" in resp:
                    _log(f"fallback thread/resume failed for {_tid}: {resp.get('error')}")
                    return
                threading.Timer(0.5, self._inject_continuation_turn, args=(_tid, _item)).start()

            self._send_internal("thread/resume", resume_params, "resume", _after_resume)

    def _inject_continuation_turn(self, tid: str, item: dict) -> None:
        turn_params = copy.deepcopy(item.get("turn_params") or {})
        resume_input = item.get("input")
        if not isinstance(resume_input, list) or not resume_input:
            cfg = _load_auto_config()
            prompt = str(cfg.get("resume_prompt") or _tr("default_resume_prompt"))
            resume_input = [{"type": "text", "text": prompt}]

        params = {**turn_params, "threadId": tid, "input": resume_input}
        meta = self.pending_resume_meta
        to_slot = meta.get("to_slot")

        def _after_turn_start(resp: dict, _tid=tid, _to=to_slot) -> None:
            if "error" in resp:
                _log(f"auto turn/start failed for {_tid}: {resp.get('error')}")
                _notify(
                    _tr("notif_resume_fail_title"),
                    _tr("notif_resume_fail_sub", slot=_to or "?"),
                    _tr("notif_resume_fail_body", tid=_tid[:8]),
                )
            else:
                _log(f"auto turn/start succeeded for {_tid} on slot {_to}")
                _notify(
                    _tr("notif_resume_ok_title"),
                    _tr("notif_resume_ok_sub", slot=_to or "?"),
                    _tr("notif_resume_ok_body"),
                )

        _log(f"injecting continuation turn/start for {tid} (slot {to_slot})")
        self._send_internal("turn/start", params, "turn", _after_turn_start)

    # ---- Server -> Client inspection ----

    def observe_server_message(self, msg: dict) -> bool:
        """Inspect a server JSON-RPC message. Returns True if message should be ABSORBED (not forwarded)."""
        if not isinstance(msg, dict):
            return False

        # 1. Absorb responses to our own synthetic internal requests
        if "id" in msg and "method" not in msg:
            req_id = msg.get("id")
            cb = None
            init_completed = False
            watched_tid = None
            failed_start_tid = None
            with self.lock:
                if isinstance(req_id, str) and req_id in self.internal_req_callbacks:
                    cb = self.internal_req_callbacks.pop(req_id)
                elif req_id in self.pending_initialize_reqs:
                    self.pending_initialize_reqs.discard(req_id)
                    if "error" not in msg:
                        init_completed = True
                elif req_id in self.watched_client_resumes:
                    watched_tid = self.watched_client_resumes.pop(req_id)
                elif req_id in self.pending_turn_start_reqs:
                    tid = self.pending_turn_start_reqs.pop(req_id)
                    if "error" in msg:
                        failed_start_tid = tid

            if cb is not None:
                threading.Thread(target=cb, args=(msg,), daemon=True).start()
                return True  # absorb internal response

            if init_completed:
                self._on_client_initialized(f"initialize response (id={req_id})")

            if watched_tid is not None and "error" not in msg:
                with self.lock:
                    item = self.pending_resume_threads.pop(watched_tid, None)
                if item is not None:
                    _log(f"client thread/resume succeeded for {watched_tid}; scheduling auto turn/start in {UI_SETTLE_DELAY}s")
                    t = threading.Timer(UI_SETTLE_DELAY, self._inject_continuation_turn, args=(watched_tid, item))
                    t.daemon = True
                    t.start()

            if failed_start_tid is not None:
                kind = extract_quota_error_kind(msg.get("error"))
                if kind:
                    _log(f"turn/start JSON-RPC error matched {kind} on thread {failed_start_tid}")
                    self._schedule_failover(failed_start_tid, kind, pre_turn_failure=True)

            return False

        # 2. Observe notifications
        method = msg.get("method")
        params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

        if method == "turn/started":
            tid = params.get("threadId")
            if isinstance(tid, str) and tid:
                with self.lock:
                    self.thread_has_started_turn[tid] = True
            return False

        if method == "turn/completed":
            tid = params.get("threadId")
            turn = params.get("turn") if isinstance(params.get("turn"), dict) else {}
            status = turn.get("status")
            err = turn.get("error")
            if isinstance(tid, str) and tid and status in ("failed", "interrupted") and err:
                kind = extract_quota_error_kind(err)
                if kind:
                    with self.lock:
                        manually_stopped = tid in self.interrupted_threads
                    if not manually_stopped:
                        _log(f"turn/completed status={status} matched {kind} on thread {tid}")
                        self._schedule_failover(tid, kind, pre_turn_failure=False)
            return False

        if method == "error":
            tid = params.get("threadId")
            will_retry = params.get("willRetry", True)
            err = params.get("error")
            if isinstance(tid, str) and tid and will_retry is False and err:
                kind = extract_quota_error_kind(err)
                if kind:
                    with self.lock:
                        manually_stopped = tid in self.interrupted_threads
                    if not manually_stopped:
                        _log(f"error notification (willRetry=false) matched {kind} on thread {tid}")
                        self._schedule_failover(tid, kind, pre_turn_failure=False)
            return False

        return False

    def _schedule_failover(self, thread_id: str, reason: str, *, pre_turn_failure: bool) -> None:
        cfg = _load_auto_config()
        if not cfg.get("enabled"):
            return
        if not _using_official_chatgpt_provider(self.config_path):
            _log(f"skipping auto-failover for {thread_id}: custom model_provider active")
            return

        with self.lock:
            if time.time() - self.last_failover_launch_ts < 20.0:
                return
            turn_params = copy.deepcopy(self.thread_turn_params.get(thread_id) or {})
            resume_params = copy.deepcopy(self.thread_resume_params.get(thread_id) or {})
            if pre_turn_failure and not self.thread_has_started_turn.get(thread_id, False) and thread_id in self.thread_last_input:
                resume_input = copy.deepcopy(self.thread_last_input[thread_id])
            else:
                prompt = str(cfg.get("resume_prompt") or _tr("default_resume_prompt"))
                resume_input = [{"type": "text", "text": prompt}]

            self.failover_threads[thread_id] = {
                "thread_id": thread_id,
                "resume_params": resume_params,
                "turn_params": turn_params,
                "input": resume_input,
            }
            if reason == "usageLimitExceeded":
                self.failover_reason = "usageLimitExceeded"
            elif self.failover_reason != "usageLimitExceeded":
                self.failover_reason = reason

            if self.failover_timer is None:
                self.failover_timer = threading.Timer(DEBOUNCE_SECONDS, self._launch_failover_helper)
                self.failover_timer.daemon = True
                self.failover_timer.start()

    def _launch_failover_helper(self) -> None:
        with self.lock:
            now = time.time()
            if now - self.last_failover_launch_ts < 20.0:
                self.failover_timer = None
                return
            self.last_failover_launch_ts = now
            threads = list(self.failover_threads.values())
            self.failover_threads.clear()
            reason = self.failover_reason
            self.failover_reason = "usageLimitExceeded"
            self.failover_timer = None

        if not threads:
            return

        pending_payload = {
            "version": 1,
            "created_at": time.time(),
            "reason": reason,
            "threads": threads,
        }
        try:
            _atomic_write_json(PENDING_RESUME_FILE, pending_payload, mode=0o600)
        except Exception as exc:
            _log(f"failed writing pending-resume file: {exc}")
            return

        _log(f"spawning detached cx _failover for {len(threads)} thread(s), reason={reason}")
        try:
            subprocess.Popen(
                [str(CX_BIN), "_failover", "--reason", reason],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        except Exception as exc:
            _log(f"failed launching cx _failover: {exc}")
            PENDING_RESUME_FILE.unlink(missing_ok=True)


def run_bridge(command: list[str], config_path: Path) -> int:
    """Spawn `codex app-server` and transparently proxy JSON-RPC lines with AutoFailoverController."""
    child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert child.stdin is not None and child.stdout is not None

    try:
        _atomic_write_json(
            BRIDGE_PID_FILE,
            {"pid": os.getpid(), "child_pid": child.pid, "version": 2, "started_at": time.time()},
            mode=0o600,
        )
    except Exception:
        pass

    stdin_lock = threading.Lock()
    stdout_lock = threading.Lock()

    def write_child_stdin(data: bytes) -> None:
        with stdin_lock:
            try:
                child.stdin.write(data)
                child.stdin.flush()
            except (BrokenPipeError, OSError):
                pass

    def write_parent_stdout(data: bytes) -> None:
        with stdout_lock:
            try:
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
            except (BrokenPipeError, OSError):
                pass

    controller = AutoFailoverController(Path(config_path), write_child_stdin)

    def forward_signal(signum, _frame):
        if child.poll() is None:
            child.send_signal(signum)

    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(signum, forward_signal)

    def stdin_pump() -> None:
        try:
            for line in iter(sys.stdin.buffer.readline, b""):
                try:
                    message = json.loads(line)
                    controller.observe_client_message(message)
                except (ValueError, TypeError):
                    pass
                write_child_stdin(line)
        except (BrokenPipeError, OSError):
            pass
        finally:
            try:
                with stdin_lock:
                    child.stdin.close()
            except OSError:
                pass

    def stdout_pump() -> None:
        try:
            for line in iter(child.stdout.readline, b""):
                absorb = False
                try:
                    message = json.loads(line)
                    absorb = controller.observe_server_message(message)
                except (ValueError, TypeError):
                    pass
                if not absorb:
                    write_parent_stdout(line)
        except (BrokenPipeError, OSError):
            pass

    t_in = threading.Thread(target=stdin_pump, daemon=True)
    t_out = threading.Thread(target=stdout_pump, daemon=True)
    t_in.start()
    t_out.start()

    rc = child.wait()
    t_out.join(timeout=1.0)
    return rc

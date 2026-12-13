"""Isolated tests for bin/cx_desktop_bridge.py (JSON-RPC failover & post-restart auto-resume)."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
BRIDGE_PATH = REPO_ROOT / "bin" / "cx_desktop_bridge.py"


def load_bridge_module():
    spec = importlib.util.spec_from_file_location("cx_desktop_bridge_under_test", str(BRIDGE_PATH))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestDesktopBridge(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.rpc = load_bridge_module()
        self.rpc.CODEX_HOME = self.root
        self.rpc.ACCOUNTS_DIR = self.root / "accounts"
        self.rpc.AUTO_CONFIG_FILE = self.rpc.ACCOUNTS_DIR / "auto.json"
        self.rpc.PENDING_RESUME_FILE = self.rpc.ACCOUNTS_DIR / ".pending-resume.json"
        self.rpc.BRIDGE_PID_FILE = self.rpc.ACCOUNTS_DIR / ".bridge-pid.json"
        self.rpc.FAILOVER_LOG_FILE = self.root / "log" / "cx-autofailover.log"
        self.rpc.DEBOUNCE_SECONDS = 0.15
        self.rpc.UI_SETTLE_DELAY = 0.08
        self.rpc.RESUME_FALLBACK_DELAY = 0.3
        self.rpc._notify = lambda *a, **kw: None

        self.fake_cx_log = self.root / "fake_cx.log"
        self.fake_cx = self.root / "fake_cx"
        self.fake_cx.write_text(f'#!/bin/sh\necho "$@" >> "{self.fake_cx_log}"\n', encoding="utf-8")
        os.chmod(self.fake_cx, 0o755)
        self.rpc.CX_BIN = self.fake_cx

        self.rpc._atomic_write_json(
            self.rpc.AUTO_CONFIG_FILE,
            {"enabled": True, "resume_prompt": "AUTO_CONTINUE_PROMPT"},
        )
        self.config_toml = self.root / "config.toml"
        self.config_toml.write_text('model = "gpt-5"\n', encoding="utf-8")

    def _wait_for_file(self, path: Path, timeout: float = 2.0) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if path.is_file() and path.stat().st_size > 0:
                return True
            time.sleep(0.05)
        return path.is_file()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_extract_quota_error_kind(self) -> None:
        self.assertEqual(
            self.rpc.extract_quota_error_kind({"codexErrorInfo": "usageLimitExceeded"}),
            "usageLimitExceeded",
        )
        self.assertEqual(
            self.rpc.extract_quota_error_kind({"codexErrorInfo": {"rateLimitExceeded": {}}}),
            "rateLimitExceeded",
        )
        self.assertEqual(
            self.rpc.extract_quota_error_kind({"message": "You have reached your usage limit"}),
            "usageLimitExceeded",
        )
        self.assertEqual(
            self.rpc.extract_quota_error_kind({"message": "rate limit exceeded, try again"}),
            "rateLimitExceeded",
        )
        self.assertIsNone(self.rpc.extract_quota_error_kind({"message": "network timeout"}))

    def test_mid_turn_usage_limit_triggers_failover_and_writes_pending(self) -> None:
        sent: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: sent.append(json.loads(b)))

        ctrl.observe_client_message({
            "jsonrpc": "2.0",
            "id": 10,
            "method": "turn/start",
            "params": {
                "threadId": "thr-mid-1",
                "cwd": "/tmp/demo-project",
                "model": "gpt-5",
                "effort": "high",
                "input": [{"type": "text", "text": "original user request"}],
            },
        })
        ctrl.observe_server_message({"method": "turn/started", "params": {"threadId": "thr-mid-1"}})
        ctrl.observe_server_message({
            "method": "turn/completed",
            "params": {
                "threadId": "thr-mid-1",
                "turn": {
                    "id": "turn-1",
                    "status": "failed",
                    "error": {"codexErrorInfo": "usageLimitExceeded", "message": "Usage limit reached"},
                },
            },
        })
        self.assertTrue(self._wait_for_file(self.fake_cx_log, timeout=2.0))
        self.assertTrue(self.rpc.PENDING_RESUME_FILE.is_file())
        pending = json.loads(self.rpc.PENDING_RESUME_FILE.read_text(encoding="utf-8"))
        self.assertEqual(pending["reason"], "usageLimitExceeded")
        self.assertEqual(pending["threads"][0]["thread_id"], "thr-mid-1")
        self.assertEqual(pending["threads"][0]["turn_params"]["cwd"], "/tmp/demo-project")
        self.assertEqual(pending["threads"][0]["input"], [{"type": "text", "text": "AUTO_CONTINUE_PROMPT"}])
        self.assertIn("_failover --reason usageLimitExceeded", self.fake_cx_log.read_text(encoding="utf-8"))

    def test_pre_turn_failure_replays_original_user_input(self) -> None:
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: None)
        ctrl.observe_client_message({
            "jsonrpc": "2.0",
            "id": 22,
            "method": "turn/start",
            "params": {
                "threadId": "thr-pre-1",
                "cwd": "/tmp/demo-project",
                "input": [{"type": "text", "text": "exact original message"}],
            },
        })
        ctrl.observe_server_message({
            "jsonrpc": "2.0",
            "id": 22,
            "error": {"codexErrorInfo": "usageLimitExceeded", "message": "Usage limit reached"},
        })
        self.assertTrue(self._wait_for_file(self.fake_cx_log, timeout=2.0))
        pending = json.loads(self.rpc.PENDING_RESUME_FILE.read_text(encoding="utf-8"))
        self.assertEqual(pending["threads"][0]["input"], [{"type": "text", "text": "exact original message"}])

    def test_manual_interrupt_and_custom_provider_do_not_trigger(self) -> None:
        # Manual interrupt suppressed
        ctrl1 = self.rpc.AutoFailoverController(self.config_toml, lambda b: None)
        ctrl1.observe_client_message({"jsonrpc": "2.0", "id": 1, "method": "turn/interrupt", "params": {"threadId": "thr-int"}})
        ctrl1.observe_server_message({
            "method": "turn/completed",
            "params": {
                "threadId": "thr-int",
                "turn": {"status": "interrupted", "error": {"codexErrorInfo": "usageLimitExceeded"}},
            },
        })
        time.sleep(0.25)
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())

        # Custom non-openai model_provider suppressed
        custom_cfg = self.root / "custom.toml"
        custom_cfg.write_text('model_provider = "custom-proxy"\n', encoding="utf-8")
        ctrl2 = self.rpc.AutoFailoverController(custom_cfg, lambda b: None)
        ctrl2.observe_server_message({
            "method": "turn/completed",
            "params": {
                "threadId": "thr-custom",
                "turn": {"status": "failed", "error": {"codexErrorInfo": "usageLimitExceeded"}},
            },
        })
        time.sleep(0.25)
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())

    def test_post_restart_path_a_client_resume_and_response_absorption(self) -> None:
        self.rpc._atomic_write_json(self.rpc.PENDING_RESUME_FILE, {
            "version": 1,
            "created_at": time.time(),
            "from_slot": 1,
            "to_slot": 2,
            "threads": [{
                "thread_id": "thr-resume-a",
                "turn_params": {"cwd": "/tmp/p1", "model": "gpt-5"},
                "input": [{"type": "text", "text": "CONTINUE_A"}],
            }],
        })
        injected: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: injected.append(json.loads(b)))

        ctrl.observe_client_message({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())

        ctrl.observe_client_message({"jsonrpc": "2.0", "id": 99, "method": "thread/resume", "params": {"threadId": "thr-resume-a"}})
        self.assertFalse(ctrl.observe_server_message({"jsonrpc": "2.0", "id": 99, "result": {"thread": {"id": "thr-resume-a"}}}))
        time.sleep(0.2)

        self.assertEqual(len(injected), 1)
        self.assertEqual(injected[0]["method"], "turn/start")
        self.assertEqual(injected[0]["params"]["threadId"], "thr-resume-a")
        self.assertEqual(injected[0]["params"]["input"], [{"type": "text", "text": "CONTINUE_A"}])

        # Synthetic response absorbed; real turn/started notification forwarded
        synth_id = injected[0]["id"]
        self.assertTrue(ctrl.observe_server_message({"jsonrpc": "2.0", "id": synth_id, "result": {"turn": {"id": "t2"}}}))
        self.assertFalse(ctrl.observe_server_message({"method": "turn/started", "params": {"threadId": "thr-resume-a"}}))

    def test_post_restart_path_b_fallback_resume(self) -> None:
        self.rpc._atomic_write_json(self.rpc.PENDING_RESUME_FILE, {
            "version": 1,
            "created_at": time.time(),
            "from_slot": 1,
            "to_slot": 3,
            "threads": [{
                "thread_id": "thr-resume-b",
                "turn_params": {"cwd": "/tmp/p2"},
                "input": [{"type": "text", "text": "CONTINUE_B"}],
            }],
        })
        injected: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: injected.append(json.loads(b)))
        ctrl.observe_client_message({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        time.sleep(0.45)

        self.assertEqual(len(injected), 1)
        self.assertEqual(injected[0]["method"], "thread/resume")
        res_id = injected[0]["id"]
        self.assertTrue(ctrl.observe_server_message({"jsonrpc": "2.0", "id": res_id, "result": {"thread": {"id": "thr-resume-b"}}}))
        time.sleep(0.65)

        self.assertEqual(len(injected), 2)
        self.assertEqual(injected[1]["method"], "turn/start")
        self.assertEqual(injected[1]["params"]["threadId"], "thr-resume-b")
        self.assertTrue(ctrl.observe_server_message({"jsonrpc": "2.0", "id": injected[1]["id"], "result": {"turn": {"id": "t3"}}}))

    def test_post_restart_via_initialize_response_without_initialized_notification(self) -> None:
        """ChatGPT.app sends `initialize` and acts directly on its result without sending `initialized`."""
        self.rpc._atomic_write_json(self.rpc.PENDING_RESUME_FILE, {
            "version": 1,
            "created_at": time.time(),
            "from_slot": 5,
            "to_slot": 2,
            "threads": [{
                "thread_id": "thr-desktop-real",
                "resume_params": {"cwd": "/tmp/p-real", "sandbox": "danger-full-access"},
                "turn_params": {"model": "gpt-5", "effort": "high"},
                "input": [{"type": "text", "text": "CONTINUE_DESKTOP"}],
            }],
        })
        injected: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: injected.append(json.loads(b)))

        # Desktop client sends `initialize` (without jsonrpc field and without subsequent `initialized`)
        ctrl.observe_client_message({"id": "__codex_initialize__", "method": "initialize", "params": {}})
        self.assertTrue(self.rpc.PENDING_RESUME_FILE.is_file())
        self.assertFalse(
            ctrl.observe_server_message({"id": "__codex_initialize__", "result": {"userAgent": "desktop"}})
        )
        # Consumed immediately on initialize response!
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())

        # Desktop client immediately sends thread/resume -> bridge observes and injects turn/start
        ctrl.observe_client_message({"id": 7, "method": "thread/resume", "params": {"threadId": "thr-desktop-real"}})
        self.assertFalse(ctrl.observe_server_message({"id": 7, "result": {"thread": {"id": "thr-desktop-real"}}}))
        time.sleep(0.2)

        self.assertEqual(len(injected), 1)
        self.assertEqual(injected[0]["method"], "turn/start")
        self.assertEqual(injected[0]["params"]["threadId"], "thr-desktop-real")
        self.assertEqual(injected[0]["params"]["input"], [{"type": "text", "text": "CONTINUE_DESKTOP"}])

    def test_post_restart_safety_net_on_first_post_init_method(self) -> None:
        self.rpc._atomic_write_json(self.rpc.PENDING_RESUME_FILE, {
            "version": 1,
            "created_at": time.time(),
            "from_slot": 1,
            "to_slot": 2,
            "threads": [{
                "thread_id": "thr-safety-net",
                "turn_params": {"cwd": "/tmp/p-safe"},
                "input": [{"type": "text", "text": "CONTINUE_SAFE"}],
            }],
        })
        injected: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: injected.append(json.loads(b)))
        # Even if initialize wasn't seen, first thread/resume arms and hooks the same message
        ctrl.observe_client_message({"id": 11, "method": "thread/resume", "params": {"threadId": "thr-safety-net"}})
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())
        self.assertFalse(ctrl.observe_server_message({"id": 11, "result": {"thread": {"id": "thr-safety-net"}}}))
        time.sleep(0.2)
        self.assertEqual(len(injected), 1)
        self.assertEqual(injected[0]["method"], "turn/start")
        self.assertEqual(injected[0]["params"]["threadId"], "thr-safety-net")

    def test_stale_pending_resume_is_discarded(self) -> None:
        self.rpc._atomic_write_json(self.rpc.PENDING_RESUME_FILE, {
            "version": 1,
            "created_at": time.time() - 600,
            "from_slot": 1,
            "to_slot": 2,
            "threads": [{"thread_id": "thr-stale", "turn_params": {}, "input": [{"type": "text", "text": "OLD"}]}],
        })
        injected: list[dict] = []
        ctrl = self.rpc.AutoFailoverController(self.config_toml, lambda b: injected.append(json.loads(b)))
        ctrl.observe_client_message({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        time.sleep(0.4)
        self.assertFalse(self.rpc.PENDING_RESUME_FILE.exists())
        self.assertEqual(injected, [])


if __name__ == "__main__":
    unittest.main()

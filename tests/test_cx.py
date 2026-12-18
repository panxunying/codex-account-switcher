"""Isolated unit and workflow tests for bin/cx (uses temp dirs and synthetic fixtures only)."""
from __future__ import annotations

import base64
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import time
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
CX_PATH = REPO_ROOT / "bin" / "cx"


def load_cx_module():
    loader = importlib.machinery.SourceFileLoader("cx_under_test", str(CX_PATH))
    spec = importlib.util.spec_from_loader("cx_under_test", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def fake_jwt(payload: dict) -> str:
    header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode("ascii")
    body = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).rstrip(b"=").decode("ascii")
    return f"{header}.{body}.signature"


def fake_auth(email: str, plan: str, refresh_token: str, last_refresh: str) -> dict:
    return {
        "auth_mode": "chatgpt",
        "OPENAI_API_KEY": None,
        "tokens": {
            "id_token": fake_jwt({
                "email": email,
                "https://api.openai.com/auth": {"chatgpt_plan_type": "free"},
            }),
            "access_token": fake_jwt({
                "iat": 1797094800,
                "exp": 1797958800,
                "https://api.openai.com/auth": {
                    "chatgpt_plan_type": plan,
                    "chatgpt_account_id": f"acc-{email.split('@')[0]}",
                },
            }),
            "refresh_token": refresh_token,
            "account_id": f"acc-{email.split('@')[0]}",
        },
        "last_refresh": last_refresh,
    }


class TestCxCore(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cx = load_cx_module()
        self.cx.CODEX_HOME = self.root
        self.cx.AUTH_FILE = self.root / "auth.json"
        self.cx.CONFIG_FILE = self.root / "config.toml"
        self.cx.ACCOUNTS_DIR = self.root / "accounts"
        self.cx.ROSTER_FILE = self.cx.ACCOUNTS_DIR / "roster.json"
        self.cx.LOCK_FILE = self.cx.ACCOUNTS_DIR / ".cx.lock"
        self.cx.AUTO_CONFIG_FILE = self.cx.ACCOUNTS_DIR / "auto.json"
        self.cx.AUTO_HISTORY_FILE = self.cx.ACCOUNTS_DIR / "auto-history.json"
        self.cx.PENDING_RESUME_FILE = self.cx.ACCOUNTS_DIR / ".pending-resume.json"
        self.cx.BRIDGE_PID_FILE = self.cx.ACCOUNTS_DIR / ".bridge-pid.json"
        self.cx.LANG_FILE = self.cx.ACCOUNTS_DIR / "lang"
        self.cx.FAILOVER_LOG_FILE = self.root / "log" / "cx-autofailover.log"
        self.cx.set_locale("zh-CN")
        self.cx.original_chatgpt_pids = lambda: []
        self.cx.send_macos_notification = lambda *a, **kw: None

    def tearDown(self) -> None:
        self.cx.set_locale(None)
        self.tmp.cleanup()

    def test_totp_rfc6238_vector(self) -> None:
        # RFC 6238 / RFC 4226 SHA-1 test secret "12345678901234567890" -> Base32
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
        code, rem = self.cx.generate_totp(secret, interval=30, digits=6, now=59)
        self.assertEqual(code, "287082")
        self.assertEqual(rem, 1)

    def test_switch_writes_back_rotated_refresh_token_and_permissions(self) -> None:
        self.cx.save_roster([
            {"slot": 1, "email": "alice@example.com", "password": "", "totp_secret": "JBSWY3DPEHPK3PXP"},
            {"slot": 2, "email": "bob@example.com", "password": "", "totp_secret": ""},
        ])
        self.cx.atomic_write_json(
            self.cx.slot_auth_path(1),
            fake_auth("alice@example.com", "plus", "rt-alice-old", "2026-12-12T10:00:00Z"),
        )
        self.cx.atomic_write_json(
            self.cx.slot_auth_path(2),
            fake_auth("bob@example.com", "team", "rt-bob-old", "2026-12-12T10:00:00Z"),
        )
        # Live auth.json is slot 1 with a newer rotated refresh token
        self.cx.atomic_write_json(
            self.cx.AUTH_FILE,
            fake_auth("alice@example.com", "plus", "rt-alice-ROTATED", "2026-12-12T12:00:00Z"),
        )

        rc = self.cx.switch_to_slot(2, no_restart=True)
        self.assertEqual(rc, 0)

        s1 = json.loads(self.cx.slot_auth_path(1).read_text(encoding="utf-8"))
        live = json.loads(self.cx.AUTH_FILE.read_text(encoding="utf-8"))
        self.assertEqual(s1["tokens"]["refresh_token"], "rt-alice-ROTATED")
        self.assertEqual(live["tokens"]["refresh_token"], "rt-bob-old")
        self.assertEqual(stat.S_IMODE(self.cx.ACCOUNTS_DIR.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.cx.AUTH_FILE.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.cx.slot_auth_path(1).stat().st_mode), 0o600)

        # `cx next -n` wraps back to slot 1 with the rotated token intact
        self.assertEqual(self.cx.main(["next", "-n"]), 0)
        live_after = json.loads(self.cx.AUTH_FILE.read_text(encoding="utf-8"))
        self.assertEqual(live_after["tokens"]["refresh_token"], "rt-alice-ROTATED")

    def test_save_and_remove_slot(self) -> None:
        self.cx.atomic_write_json(
            self.cx.AUTH_FILE,
            fake_auth("charlie@example.com", "plus", "rt-charlie", "2026-12-12T12:00:00Z"),
        )
        self.assertEqual(self.cx.main(["save", "1"]), 0)
        slots = self.cx.load_roster()
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["email"], "charlie@example.com")
        self.assertTrue(self.cx.slot_auth_path(1).is_file())

        self.assertEqual(self.cx.main(["rm", "1"]), 0)
        self.assertEqual(self.cx.load_roster(), [])
        self.assertFalse(self.cx.slot_auth_path(1).exists())

    def test_pick_best_slot_and_window_formatting(self) -> None:
        slots = [
            {"slot": 1, "email": "alice@example.com"},
            {"slot": 2, "email": "bob@example.com"},
            {"slot": 3, "email": "charlie@example.com"},
        ]
        now = 1797200000.0
        usage_map = {
            1: {
                "ok": True,
                "limit_reached": False,
                "primary": {"used_percent": 0, "limit_window_seconds": 18000, "reset_after_seconds": 18000, "reset_at": now + 18000},
                "secondary": {"used_percent": 40, "reset_at": now + 300000},
            },
            2: {
                "ok": True,
                "limit_reached": False,
                "primary": {"used_percent": 0, "limit_window_seconds": 18000, "reset_after_seconds": 18000, "reset_at": now + 18000},
                "secondary": {"used_percent": 15, "reset_at": now + 300000},
            },
            3: {
                "ok": True,
                "limit_reached": True,
                "primary": {"used_percent": 100, "limit_window_seconds": 18000, "reset_after_seconds": 3600, "reset_at": now + 3600},
                "secondary": {"used_percent": 20, "reset_at": now + 300000},
            },
        }
        best, soonest = self.cx.pick_best_slot(slots, usage_map)
        self.assertEqual(best, 2)
        self.assertEqual(soonest, (now + 3600, 3))

        u5_idle, r5_idle, _ = self.cx.describe_5h_window(usage_map[2], now_ts=now)
        self.assertEqual(u5_idle, "0%")
        self.assertEqual(r5_idle, "满额待用")

        u5_full, r5_full, _ = self.cx.describe_5h_window(usage_map[3], now_ts=now, exact_hms=True)
        self.assertEqual(u5_full, "100% 满")
        self.assertIn("01:00:00", r5_full)

    def test_failover_internal_transient_guard_and_selection(self) -> None:
        self.cx.save_roster([
            {"slot": 1, "email": "alice@example.com", "password": "", "totp_secret": ""},
            {"slot": 2, "email": "bob@example.com", "password": "", "totp_secret": ""},
            {"slot": 3, "email": "charlie@example.com", "password": "", "totp_secret": ""},
        ])
        self.cx.save_auto_config({"enabled": True, "cooldown_seconds": 15, "max_switches_per_10m": 5})
        self.cx.sync_live_auth_to_slot = lambda slots, quiet=True: 3
        switched: list[int] = []
        self.cx.switch_to_slot = lambda slot, no_restart=False, force=False: (switched.append(slot), 0)[1]

        # Case A: transient rateLimitExceeded while slot 3 is only 20% used -> must NOT switch
        self.cx.atomic_write_json(self.cx.PENDING_RESUME_FILE, {"threads": [{"thread_id": "thr-1"}]})
        self.cx.fetch_all_usage = lambda slots: {
            1: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 0}, "secondary": {"used_percent": 34}},
            2: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 0}, "secondary": {"used_percent": 16}},
            3: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 20}, "secondary": {"used_percent": 5}},
        }
        args_rate = type("Args", (), {"reason": "rateLimitExceeded"})()
        self.assertEqual(self.cx.cmd_failover_internal(args_rate), 0)
        self.assertEqual(switched, [])
        self.assertFalse(self.cx.PENDING_RESUME_FILE.exists())

        # Case B: real usageLimitExceeded on slot 3 -> must pick slot 2 (0% 5h, 16% 7d < 34% 7d)
        self.cx.atomic_write_json(self.cx.PENDING_RESUME_FILE, {"threads": [{"thread_id": "thr-1"}]})
        self.cx.fetch_all_usage = lambda slots: {
            1: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 0}, "secondary": {"used_percent": 34}},
            2: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 0}, "secondary": {"used_percent": 16}},
            3: {"ok": True, "allowed": False, "limit_reached": True, "primary": {"used_percent": 100}, "secondary": {"used_percent": 25}},
        }
        args_usage = type("Args", (), {"reason": "usageLimitExceeded"})()
        self.assertEqual(self.cx.cmd_failover_internal(args_usage), 0)
        self.assertEqual(switched, [2])
        pending = json.loads(self.cx.PENDING_RESUME_FILE.read_text(encoding="utf-8"))
        self.assertEqual(pending["from_slot"], 3)
        self.assertEqual(pending["to_slot"], 2)

        # Case C: immediate second trigger inside cooldown window -> aborted
        self.cx.atomic_write_json(self.cx.PENDING_RESUME_FILE, {"threads": [{"thread_id": "thr-2"}]})
        self.assertEqual(self.cx.cmd_failover_internal(args_usage), 0)
        self.assertEqual(switched, [2])
        self.assertFalse(self.cx.PENDING_RESUME_FILE.exists())

    def test_cx_exec_auto_failover_and_resume(self) -> None:
        self.cx.save_roster([
            {"slot": 1, "email": "alice@example.com", "password": "", "totp_secret": ""},
            {"slot": 2, "email": "bob@example.com", "password": "", "totp_secret": ""},
        ])
        self.cx.atomic_write_json(
            self.cx.slot_auth_path(1),
            fake_auth("alice@example.com", "plus", "rt-1", "2026-12-12T10:00:00Z"),
        )
        self.cx.atomic_write_json(
            self.cx.slot_auth_path(2),
            fake_auth("bob@example.com", "plus", "rt-2", "2026-12-12T10:00:00Z"),
        )
        self.cx.atomic_write_json(
            self.cx.AUTH_FILE,
            fake_auth("alice@example.com", "plus", "rt-1", "2026-12-12T10:00:00Z"),
        )

        # Fake codex binary: fails with usageLimitExceeded on first call, succeeds on resume call
        fake_codex = self.root / "fake_codex"
        invocations_log = self.root / "invocations.log"
        fake_codex.write_text(
            f"#!{sys.executable}\n"
            "import json, pathlib, sys\n"
            f"log = pathlib.Path({str(invocations_log)!r})\n"
            "with log.open('a') as f:\n"
            "    f.write(json.dumps(sys.argv[1:]) + '\\n')\n"
            "if 'resume' not in sys.argv:\n"
            "    print(json.dumps({'type': 'thread.started', 'thread_id': 'thr-exec-001'}))\n"
            "    print(json.dumps({'type': 'turn.failed', 'error': {'message': 'usageLimitExceeded'}}))\n"
            "    sys.exit(1)\n"
            "print(json.dumps({'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'RESUMED_OK'}}))\n"
            "sys.exit(0)\n",
            encoding="utf-8",
        )
        os.chmod(fake_codex, 0o755)
        self.cx.CODEX_BIN = str(fake_codex)
        self.cx.fetch_all_usage = lambda slots: {
            1: {"ok": True, "allowed": False, "limit_reached": True, "primary": {"used_percent": 100}, "secondary": {"used_percent": 20}},
            2: {"ok": True, "allowed": True, "limit_reached": False, "primary": {"used_percent": 5}, "secondary": {"used_percent": 10}},
        }

        rc = self.cx.main(["exec", "finish unit tests"])
        self.assertEqual(rc, 0)

        live_after = json.loads(self.cx.AUTH_FILE.read_text(encoding="utf-8"))
        self.assertEqual(live_after["tokens"]["refresh_token"], "rt-2")
        calls = [json.loads(line) for line in invocations_log.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(calls), 2)
        self.assertIn("resume", calls[1])
        self.assertIn("thr-exec-001", calls[1])


if __name__ == "__main__":
    unittest.main()

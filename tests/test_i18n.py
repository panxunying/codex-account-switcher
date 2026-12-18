"""Tests for 6-language i18n parity, locale resolution, CLI output, and README links."""
from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
BIN_DIR = REPO_ROOT / "bin"
if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))

import cx_i18n  # noqa: E402
from test_cx import fake_auth, load_cx_module  # noqa: E402


PLACEHOLDER_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)(?:[^}]*)\}")


def _placeholders(template: str) -> list[str]:
    return sorted(PLACEHOLDER_RE.findall(template))


class TestCxI18n(unittest.TestCase):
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
        self.cx.original_chatgpt_pids = lambda: []
        self.cx.send_macos_notification = lambda *a, **kw: None
        self.cx.set_locale(None)

    def tearDown(self) -> None:
        self.cx.set_locale(None)
        self.tmp.cleanup()

    def test_all_six_catalogs_have_identical_keys_and_placeholders(self) -> None:
        expected_locales = ("zh-CN", "en", "hi", "pt-BR", "ja", "de")
        self.assertEqual(cx_i18n.SUPPORTED_LOCALES, expected_locales)
        self.assertEqual(set(cx_i18n.MESSAGES.keys()), set(expected_locales))
        self.assertEqual(set(cx_i18n.LOCALE_LABELS.keys()), set(expected_locales))

        ref = cx_i18n.MESSAGES["en"]
        ref_keys = set(ref.keys())
        for loc in expected_locales:
            catalog = cx_i18n.MESSAGES[loc]
            self.assertEqual(set(catalog.keys()), ref_keys, f"{loc} key mismatch")
            for key, ref_val in ref.items():
                val = catalog[key]
                self.assertIsInstance(val, str, f"{loc}.{key} must be str")
                self.assertTrue(val.strip(), f"{loc}.{key} must be non-empty")
                self.assertEqual(
                    _placeholders(val),
                    _placeholders(ref_val),
                    f"{loc}.{key} placeholder mismatch: {val!r} vs {ref_val!r}",
                )

    def test_locale_normalization_and_resolution_priority(self) -> None:
        cases = {
            "zh": "zh-CN",
            "zh_CN.UTF-8": "zh-CN",
            "zh-Hans": "zh-CN",
            "en_US.UTF-8": "en",
            "hi_IN": "hi",
            "pt_BR.UTF-8": "pt-BR",
            "pt": "pt-BR",
            "ja_JP.UTF-8": "ja",
            "de_DE@euro": "de",
            "auto": None,
            "C": None,
            "POSIX": None,
            "fr_FR": None,
        }
        for raw, expected in cases.items():
            self.assertEqual(cx_i18n.normalize_locale(raw), expected, raw)

        lang_file = self.root / "lang"
        lang_file.write_text("ja\n", encoding="utf-8")

        # Priority: cli_lang > CX_LANG > saved file > LC_ALL/LC_MESSAGES/LANG > default en
        self.assertEqual(
            cx_i18n.resolve_locale(cli_lang="de", lang_file=lang_file, env={"CX_LANG": "hi", "LANG": "zh_CN.UTF-8"}),
            "de",
        )
        self.assertEqual(
            cx_i18n.resolve_locale(lang_file=lang_file, env={"CX_LANG": "hi", "LANG": "zh_CN.UTF-8"}),
            "hi",
        )
        self.assertEqual(
            cx_i18n.resolve_locale(lang_file=lang_file, env={"LANG": "zh_CN.UTF-8"}),
            "ja",
        )
        self.assertEqual(
            cx_i18n.resolve_locale(lang_file=self.root / "missing", env={"LANG": "pt_BR.UTF-8"}),
            "pt-BR",
        )
        self.assertEqual(
            cx_i18n.resolve_locale(lang_file=self.root / "missing", env={"LANG": "C"}),
            "en",
        )
        with self.assertRaises(ValueError):
            cx_i18n.resolve_locale(cli_lang="xx-INVALID")

    def test_cli_lang_command_and_flag_across_all_locales(self) -> None:
        # Save a slot so status rendering exercises live & offline paths in every locale
        self.cx.save_roster([{"slot": 1, "email": "alice@example.com", "password": "", "totp_secret": ""}])
        self.cx.atomic_write_json(
            self.cx.slot_auth_path(1),
            fake_auth("alice@example.com", "plus", "rt-1", "2026-12-12T10:00:00Z"),
        )
        self.cx.atomic_write_json(
            self.cx.AUTH_FILE,
            fake_auth("alice@example.com", "plus", "rt-1", "2026-12-12T10:00:00Z"),
        )

        # Persist language via `cx lang ja`
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.cx.main(["lang", "ja"])
        self.assertEqual(rc, 0)
        self.assertEqual(self.cx.LANG_FILE.read_text(encoding="utf-8").strip(), "ja")
        self.assertEqual(stat.S_IMODE(self.cx.LANG_FILE.stat().st_mode), 0o600)
        self.assertIn("日本語", out.getvalue())

        # Reset to auto via `cx lang auto`
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.cx.main(["lang", "auto"])
        self.assertEqual(rc, 0)
        self.assertFalse(self.cx.LANG_FILE.exists())

        # Render offline status + help in every supported locale via --lang
        for loc in cx_i18n.SUPPORTED_LOCALES:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = self.cx.main(["--lang", loc, "-o"])
            self.assertEqual(rc, 0, f"{loc} offline status failed")
            text = buf.getvalue()
            self.assertIn(cx_i18n.MESSAGES[loc]["col_slot"], text)
            self.assertIn(cx_i18n.MESSAGES[loc]["status_ready"], text)

            help_buf = io.StringIO()
            with contextlib.redirect_stdout(help_buf):
                with self.assertRaises(SystemExit) as cm:
                    self.cx.main(["--lang", loc, "--help"])
            self.assertEqual(cm.exception.code, 0)
            self.assertIn(cx_i18n.MESSAGES[loc]["cli_desc"], help_buf.getvalue())

        # Unknown --lang returns exit code 2
        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            rc = self.cx.main(["--lang", "klingon", "-o"])
        self.assertEqual(rc, 2)

    def test_all_six_readmes_and_i18n_doc_exist_and_cross_link(self) -> None:
        self.assertTrue((REPO_ROOT / "I18N.md").is_file())
        readme_files = {
            "zh-CN": ("README.md", "**简体中文**", "https://github.com/panxunying/ai-coding-welfare"),
            "en": ("README.en.md", "**English**", "https://github.com/panxunying/ai-coding-welfare/blob/main/README.en.md"),
            "hi": ("README.hi.md", "**हिन्दी**", "https://github.com/panxunying/ai-coding-welfare/blob/main/README.hi.md"),
            "pt-BR": ("README.pt-BR.md", "**Português (Brasil)**", "https://github.com/panxunying/ai-coding-welfare/blob/main/README.pt-BR.md"),
            "ja": ("README.ja.md", "**日本語**", "https://github.com/panxunying/ai-coding-welfare/blob/main/README.ja.md"),
            "de": ("README.de.md", "**Deutsch**", "https://github.com/panxunying/ai-coding-welfare/blob/main/README.de.md"),
        }
        for loc, (filename, bold_label, welfare_url) in readme_files.items():
            path = REPO_ROOT / filename
            self.assertTrue(path.is_file(), f"Missing {filename}")
            text = path.read_text(encoding="utf-8")
            self.assertIn(bold_label, text, f"{filename} should highlight its own language")
            self.assertIn(welfare_url, text, f"{filename} should link to matching ai-coding-welfare README")
            self.assertIn("I18N.md", text, f"{filename} should reference I18N.md")
            for other_loc, (other_file, _, _) in readme_files.items():
                if other_loc != loc:
                    self.assertIn(f"({other_file})", text, f"{filename} missing link to {other_file}")


if __name__ == "__main__":
    unittest.main()

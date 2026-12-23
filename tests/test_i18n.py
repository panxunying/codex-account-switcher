"""Tests for 16-language i18n parity, locale resolution, CLI output, and README links."""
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


EXPECTED_LOCALES = (
    "zh-CN", "zh-TW", "en", "es", "pt-BR", "de", "fr", "ja",
    "ko", "hi", "ar", "ru", "uk", "tr", "th", "id",
)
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

    def test_all_catalogs_have_identical_keys_and_placeholders(self) -> None:
        expected_locales = EXPECTED_LOCALES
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
            "zh_SG.UTF-8": "zh-CN",
            "zh_TW.UTF-8": "zh-TW",
            "zh_HK": "zh-TW",
            "zh-Hant": "zh-TW",
            "zh-Hant-MO": "zh-TW",
            "es_MX.UTF-8": "es",
            "fr_FR": "fr",
            "ko_KR.UTF-8": "ko",
            "kr": "ko",
            "jp": "ja",
            "ar_EG.UTF-8": "ar",
            "ru_RU.UTF-8": "ru",
            "uk_UA.UTF-8": "uk",
            "tr_TR": "tr",
            "th_TH": "th",
            "id_ID": "id",
            "in_ID": "id",
            "en_US.UTF-8": "en",
            "hi_IN": "hi",
            "pt_BR.UTF-8": "pt-BR",
            "pt": "pt-BR",
            "ja_JP.UTF-8": "ja",
            "de_DE@euro": "de",
            "auto": None,
            "C": None,
            "POSIX": None,
            "sv_SE": None,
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
            # Direction marks keep Arabic columns in order; nobody else should get invisible characters.
            row = next(line for line in text.splitlines() if "alice@example.com" in line)
            self.assertEqual(row.count("\u200e"), 10 if loc == "ar" else 0, loc)

            help_buf = io.StringIO()
            with contextlib.redirect_stdout(help_buf):
                with self.assertRaises(SystemExit) as cm:
                    self.cx.main(["--lang", loc, "--help"])
            self.assertEqual(cm.exception.code, 0)
            help_text = help_buf.getvalue()
            self.assertIn(cx_i18n.MESSAGES[loc]["cli_desc"].split()[0], help_text)
            self.assertIn("/".join(EXPECTED_LOCALES), help_text, f"{loc} help must list every locale")
            self.assertNotRegex(help_text, r"\{[a-z_]+\}", f"{loc} help left a placeholder unfilled")
            self.assertNotIn("==SUPPRESS==", help_text)

        # Unknown --lang returns exit code 2
        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            rc = self.cx.main(["--lang", "klingon", "-o"])
        self.assertEqual(rc, 2)

    def test_catalogs_are_really_translated(self) -> None:
        """A copied English (or Simplified Chinese) catalog would pass the parity test, so check the content too."""
        ref = cx_i18n.MESSAGES["en"]
        prose = [k for k, v in ref.items() if len(re.findall(r"[a-z]{3,}", PLACEHOLDER_RE.sub("", v))) >= 4]
        for loc in EXPECTED_LOCALES:
            if loc == "en":
                continue
            same = [k for k in prose if cx_i18n.MESSAGES[loc][k] == ref[k]]
            self.assertEqual(same, [], f"{loc} still has English text")
        simplified = set("设额贴证续账时间网络显错误选择认复户个这进运开关闭启动录号换")
        for key, val in cx_i18n.MESSAGES["zh-TW"].items():
            self.assertFalse(simplified & set(val), f"zh-TW.{key} contains Simplified characters: {val}")

    def test_all_readmes_and_i18n_doc_exist_and_cross_link(self) -> None:
        i18n_doc = (REPO_ROOT / "I18N.md").read_text(encoding="utf-8")
        filename = lambda loc: "README.md" if loc == "zh-CN" else f"README.{loc}.md"
        for loc in EXPECTED_LOCALES:
            name = filename(loc)
            path = REPO_ROOT / name
            self.assertTrue(path.is_file(), f"Missing {name}")
            text = path.read_text(encoding="utf-8")
            switcher = next(line for line in text.splitlines() if f"**{cx_i18n.LOCALE_LABELS[loc]}**" in line)
            welfare = "https://github.com/panxunying/ai-coding-welfare" + ("" if loc == "zh-CN" else f"/blob/main/{name}")
            self.assertIn(welfare, text, f"{name} should link to matching ai-coding-welfare README")
            self.assertIn("I18N.md", text, f"{name} should reference I18N.md")
            self.assertIn("i18n-16%20Languages", text, f"{name} badge should say 16 languages")
            self.assertIn(f"({name})", i18n_doc, f"I18N.md should list {name}")
            for other in EXPECTED_LOCALES:
                if other != loc:
                    self.assertIn(f"[{cx_i18n.LOCALE_LABELS[other]}]({filename(other)})", switcher, f"{name} missing link to {other}")


if __name__ == "__main__":
    unittest.main()

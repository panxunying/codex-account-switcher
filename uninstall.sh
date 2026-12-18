#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="${CX_INSTALL_DIR:-$HOME/.local/bin}"
PLIST_PATH="$HOME/Library/LaunchAgents/com.codex-account-switcher.bridge.plist"

rm -f "$INSTALL_DIR/cx" "$INSTALL_DIR/cx-codex-bridge" "$INSTALL_DIR/cx_desktop_bridge.py" "$INSTALL_DIR/cx_i18n.py"
echo "✅ Removed cx binaries from: $INSTALL_DIR"

if [[ "$(uname -s)" == "Darwin" ]]; then
  if [[ -f "$PLIST_PATH" ]]; then
    /bin/launchctl bootout "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || /bin/launchctl unload "$PLIST_PATH" 2>/dev/null || true
    rm -f "$PLIST_PATH"
    echo "✅ Removed LaunchAgent: $PLIST_PATH"
  fi
  CURRENT_CLI_PATH="$(/bin/launchctl getenv CODEX_CLI_PATH 2>/dev/null || true)"
  if [[ "$CURRENT_CLI_PATH" == "$INSTALL_DIR/cx-codex-bridge" ]]; then
    /bin/launchctl unsetenv CODEX_CLI_PATH || true
    echo "✅ Unset CODEX_CLI_PATH from launchd GUI environment"
  fi
fi

echo "ℹ️  Your saved account slots in ~/.codex/accounts/ were preserved."
echo "   Delete them manually if you also want to wipe local credentials."

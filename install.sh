#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${CX_INSTALL_DIR:-$HOME/.local/bin}"
ENABLE_BRIDGE=0
FORCE_BRIDGE=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Install cx (Codex / ChatGPT.app multi-account switcher) into ~/.local/bin.

Options:
  --prefix <dir>            Install directory (default: ~/.local/bin)
  --enable-desktop-bridge   (macOS) Register CODEX_CLI_PATH LaunchAgent for ChatGPT.app auto-failover
  --force-bridge            Overwrite an existing CODEX_CLI_PATH if already configured
  -h, --help                Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prefix)
      INSTALL_DIR="${2:?missing directory for --prefix}"
      shift 2
      ;;
    --enable-desktop-bridge)
      ENABLE_BRIDGE=1
      shift
      ;;
    --force-bridge)
      ENABLE_BRIDGE=1
      FORCE_BRIDGE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

mkdir -p "$INSTALL_DIR"
install -m 755 "$SCRIPT_DIR/bin/cx" "$INSTALL_DIR/cx"
install -m 755 "$SCRIPT_DIR/bin/cx-codex-bridge" "$INSTALL_DIR/cx-codex-bridge"
install -m 644 "$SCRIPT_DIR/bin/cx_desktop_bridge.py" "$INSTALL_DIR/cx_desktop_bridge.py"
install -m 644 "$SCRIPT_DIR/bin/cx_i18n.py" "$INSTALL_DIR/cx_i18n.py"

echo "✅ Installed cx, cx-codex-bridge, cx_desktop_bridge.py, and cx_i18n.py to: $INSTALL_DIR"

case ":$PATH:" in
  *":$INSTALL_DIR:"*) ;;
  *)
    echo "⚠️  $INSTALL_DIR is not in your PATH. Add this to ~/.zshrc or ~/.bashrc:"
    echo "    export PATH=\"$INSTALL_DIR:\$PATH\""
    ;;
esac

if [[ "$ENABLE_BRIDGE" -eq 1 ]]; then
  if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "ℹ️  --enable-desktop-bridge is only needed for macOS ChatGPT.app; skipping on $(uname -s)."
    exit 0
  fi

  BRIDGE_PATH="$INSTALL_DIR/cx-codex-bridge"
  CURRENT_CLI_PATH="$(/bin/launchctl getenv CODEX_CLI_PATH 2>/dev/null || true)"
  if [[ -n "$CURRENT_CLI_PATH" && "$CURRENT_CLI_PATH" != "$BRIDGE_PATH" && "$FORCE_BRIDGE" -ne 1 ]]; then
    echo "⚠️  CODEX_CLI_PATH is already set to: $CURRENT_CLI_PATH"
    echo "   Refusing to overwrite it automatically. Re-run with --force-bridge if you want to replace it."
    exit 1
  fi

  LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
  PLIST_PATH="$LAUNCH_AGENTS_DIR/com.codex-account-switcher.bridge.plist"
  mkdir -p "$LAUNCH_AGENTS_DIR"
  sed "s|__BRIDGE_PATH__|$BRIDGE_PATH|g" \
    "$SCRIPT_DIR/contrib/com.codex-account-switcher.bridge.plist.template" > "$PLIST_PATH"

  /bin/launchctl setenv CODEX_CLI_PATH "$BRIDGE_PATH"
  /bin/launchctl bootout "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || true
  /bin/launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null || /bin/launchctl load "$PLIST_PATH" 2>/dev/null || true

  echo "✅ Registered macOS CODEX_CLI_PATH bridge: $BRIDGE_PATH"
  echo "   LaunchAgent saved to: $PLIST_PATH"
  echo "   Next: run 'cx auto on && cx auto reload' to activate in ChatGPT.app."
fi

echo ""
echo "Quick start:"
echo "  cx save 1        # Save your currently logged-in ~/.codex/auth.json as slot 1"
echo "  cx add           # Log in a new account via isolated incognito OAuth"
echo "  cx               # Check live 5h / 7d quotas across all slots"

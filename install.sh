#!/usr/bin/env bash
# chaos control installer — Kali / Ubuntu / Arch (x86_64)
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_NAME="chaos-ctl"
ALIAS_NAME="cc"
INSTALL_DIR="/usr/local/bin"
PYTHON_BIN="${PYTHON:-python3}"

say()  { printf '\033[1;36m[*]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m[+]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[!]\033[0m %s\n' "$*"; }
die()  { printf '\033[1;31m[!]\033[0m %s\n' "$*" >&2; exit 1; }

# --- python check -----------------------------------------------------------
command -v "$PYTHON_BIN" >/dev/null 2>&1 || die "python3 not found. Install Python 3.11+."
"$PYTHON_BIN" - <<'PY' || die "Python 3.11 or newer is required."
import sys
raise SystemExit(0 if sys.version_info >= (3, 11) else 1)
PY
ok "Python $("$PYTHON_BIN" -c 'import platform; print(platform.python_version())')"

# --- pip dependencies -------------------------------------------------------
say "Installing Python dependencies..."
"$PYTHON_BIN" -m pip install --quiet --upgrade -r "$PROJECT_DIR/requirements.txt" \
    || "$PYTHON_BIN" -m pip install --quiet --break-system-packages -r "$PROJECT_DIR/requirements.txt" \
    || die "pip install failed. Try: pip install -r requirements.txt"
ok "Python dependencies installed"

# --- system tools (optional, warn only) -------------------------------------
missing_tools=()
for tool in nmap whois nc gcc curl git; do
    command -v "$tool" >/dev/null 2>&1 || missing_tools+=("$tool")
done
if [ "${#missing_tools[@]}" -gt 0 ]; then
    warn "Optional system tools missing: ${missing_tools[*]}"
    warn "  Debian/Kali/Ubuntu: sudo apt install nmap whois netcat-openbsd gcc curl git"
    warn "  Arch:               sudo pacman -S nmap whois gcc curl git"
fi

# --- config and data directories --------------------------------------------
mkdir -p "$HOME/.config/chaoscontrol"
mkdir -p "$HOME/.local/share/chaoscontrol"/{logs,scans,loot,state,payloads,worms}
ok "Directories ready under $HOME/.config and $HOME/.local/share"

# --- symlink binaries -------------------------------------------------------
say "Linking $BIN_NAME and $ALIAS_NAME ..."
LINK_DIR="$INSTALL_DIR"
SUDO=""
if [ "$(id -u)" -ne 0 ]; then
    if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
        SUDO="sudo"
    else
        LINK_DIR="$HOME/.local/bin"
        mkdir -p "$LINK_DIR"
        warn "No root/sudo access; installing to $LINK_DIR (ensure it is on your PATH)"
    fi
fi

chmod +x "$PROJECT_DIR/$BIN_NAME"
$SUDO ln -sf "$PROJECT_DIR/$BIN_NAME" "$LINK_DIR/$BIN_NAME"
$SUDO ln -sf "$PROJECT_DIR/$BIN_NAME" "$LINK_DIR/$ALIAS_NAME"
ok "Installed: $LINK_DIR/$BIN_NAME and $LINK_DIR/$ALIAS_NAME"

# --- verify -----------------------------------------------------------------
say "Verifying installation..."
"$LINK_DIR/$BIN_NAME" --version || die "Installed binary failed to run"
ok "Done. Run 'cc --check' to verify dependencies and 'cc --help' for modules."

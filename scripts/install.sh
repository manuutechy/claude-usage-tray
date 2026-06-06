#!/usr/bin/env bash
# Claude Usage Tray — one-line installer
# Usage: curl -fsSL https://raw.githubusercontent.com/manuutechy/claude-usage-tray/main/scripts/install.sh | bash

set -e

REPO="https://github.com/manuutechy/claude-usage-tray"
INSTALL_DIR="$HOME/.local/share/claude-usage-tray"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'

info()    { echo -e "${BLUE}[claude-tray]${NC} $*"; }
success() { echo -e "${GREEN}[claude-tray]${NC} $*"; }
warn()    { echo -e "${YELLOW}[claude-tray]${NC} $*"; }
error()   { echo -e "${RED}[claude-tray]${NC} $*" >&2; exit 1; }

# Always run from home to avoid getcwd issues
cd "$HOME"

echo ""
echo -e "${BLUE}╔══════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Claude Usage Tray Installer      ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════╝${NC}"
echo ""

# ── Detect distro ──────────────────────────────────────────────────────────
if [ -f /etc/os-release ]; then
    . /etc/os-release
    DISTRO=$ID
else
    DISTRO="unknown"
fi
info "Detected distro: $DISTRO"

# ── System dependencies ────────────────────────────────────────────────────
install_system_deps() {
    case "$DISTRO" in
        ubuntu|debian|pop|linuxmint|elementary)
            info "Installing system dependencies..."
            sudo apt-get update -qq
            sudo apt-get install -y \
                python3 python3-pip python3-gi python3-gi-cairo \
                gir1.2-gtk-3.0 gir1.2-appindicator3-0.1 \
                libgirepository1.0-dev gcc libcairo2-dev pkg-config \
                python3-dev gir1.2-notify-0.7
            ;;
        fedora|rhel|centos|rocky)
            info "Installing system dependencies..."
            sudo dnf install -y \
                python3 python3-pip python3-gobject \
                gtk3 libappindicator-gtk3 \
                gobject-introspection-devel cairo-devel
            ;;
        arch|manjaro|endeavouros|cachyos)
            info "Installing system dependencies..."
            sudo pacman -Sy --noconfirm --needed \
                python python-pip python-gobject \
                gtk3 libappindicator-gtk3
            ;;
        opensuse*|sles)
            info "Installing system dependencies..."
            sudo zypper install -y \
                python3 python3-pip python3-gobject \
                typelib-1_0-AppIndicator3-0_1 typelib-1_0-Gtk-3_0
            ;;
        *)
            warn "Unknown distro '$DISTRO' — attempting apt-get fallback..."
            sudo apt-get install -y python3 python3-gi gir1.2-appindicator3-0.1 || true
            ;;
    esac
}

install_system_deps

# ── Clone or update ────────────────────────────────────────────────────────
if [ -d "$INSTALL_DIR/.git" ]; then
    info "Updating existing installation..."
    git -C "$INSTALL_DIR" pull --ff-only
else
    info "Cloning repository..."
    git clone --depth=1 "$REPO" "$INSTALL_DIR"
fi

# ── Install Python package ─────────────────────────────────────────────────
info "Installing Python package..."

# Detect if --break-system-packages is needed (Arch, newer Debian/Ubuntu)
PIP_FLAGS="--user --quiet"
if pip3 install --user --quiet --dry-run setuptools 2>&1 | grep -q "externally-managed"; then
    PIP_FLAGS="--user --quiet --break-system-packages"
fi

pip3 install $PIP_FLAGS -e "$INSTALL_DIR"

# ── Fix PATH ───────────────────────────────────────────────────────────────
LOCAL_BIN="$HOME/.local/bin"
add_to_path() {
    local FILE="$1"
    if [ -f "$FILE" ] && ! grep -q '.local/bin' "$FILE"; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$FILE"
        info "Added ~/.local/bin to PATH in $FILE"
    fi
}

add_to_path "$HOME/.bashrc"
add_to_path "$HOME/.zshrc"

export PATH="$LOCAL_BIN:$PATH"

# ── Desktop + autostart entries ────────────────────────────────────────────
DESKTOP_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
mkdir -p "$DESKTOP_DIR" "$AUTOSTART_DIR"

DESKTOP_ENTRY="[Desktop Entry]
Name=Claude Usage Tray
Comment=Monitor your Anthropic Claude API usage
Exec=$LOCAL_BIN/claude-tray
Icon=dialog-information
Type=Application
Categories=Utility;Network;
Keywords=claude;anthropic;ai;usage;tray;
StartupNotify=false"

echo "$DESKTOP_ENTRY" > "$DESKTOP_DIR/claude-usage-tray.desktop"
echo "$DESKTOP_ENTRY" > "$AUTOSTART_DIR/claude-usage-tray.desktop"

# ── Done ───────────────────────────────────────────────────────────────────
echo ""
success "✓ Claude Usage Tray installed!"
echo ""
echo -e "  ${YELLOW}Set your API key (pick one):${NC}"
echo -e "  ${BLUE}export ANTHROPIC_API_KEY=sk-ant-...${NC}  ← add to ~/.bashrc"
echo -e "  Or open Settings from the tray icon after launch."
echo ""
echo -e "  ${YELLOW}Start now:${NC}"
echo -e "  ${BLUE}$LOCAL_BIN/claude-tray${NC}"
echo ""
echo -e "  ${YELLOW}Or restart your terminal then:${NC}"
echo -e "  ${BLUE}claude-tray${NC}"
echo ""
echo -e "  ${YELLOW}Autostart on login:${NC} ✓ added to ~/.config/autostart"
echo -e "  ${YELLOW}Uninstall:${NC} bash $INSTALL_DIR/scripts/uninstall.sh"
echo ""

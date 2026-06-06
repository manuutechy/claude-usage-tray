#!/usr/bin/env bash
# Claude Usage Tray — one-line installer
# Usage: curl -fsSL https://raw.githubusercontent.com/manuutechy/claude-usage-tray/main/scripts/install.sh | bash

set -e

REPO="https://github.com/manuutechy/claude-usage-tray"
REPO_RAW="https://raw.githubusercontent.com/manuutechy/claude-usage-tray/main"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'

info()    { echo -e "${BLUE}[claude-tray]${NC} $*"; }
success() { echo -e "${GREEN}[claude-tray]${NC} $*"; }
warn()    { echo -e "${YELLOW}[claude-tray]${NC} $*"; }
error()   { echo -e "${RED}[claude-tray]${NC} $*" >&2; exit 1; }

echo ""
echo -e "${BLUE}╔══════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Claude Usage Tray Installer      ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════╝${NC}"
echo ""

# Detect distro
if [ -f /etc/os-release ]; then
    . /etc/os-release
    DISTRO=$ID
else
    DISTRO="unknown"
fi

info "Detected distro: $DISTRO"

# Install system deps
install_system_deps() {
    case "$DISTRO" in
        ubuntu|debian|pop|linuxmint|elementary)
            info "Installing GTK + AppIndicator dependencies..."
            sudo apt-get update -qq
            sudo apt-get install -y \
                python3 python3-pip python3-gi python3-gi-cairo \
                gir1.2-gtk-3.0 gir1.2-appindicator3-0.1 \
                libgirepository1.0-dev gcc libcairo2-dev pkg-config \
                python3-dev gir1.2-notify-0.7
            ;;
        fedora|rhel|centos|rocky)
            info "Installing GTK + AppIndicator dependencies..."
            sudo dnf install -y \
                python3 python3-pip python3-gobject \
                gtk3 libappindicator-gtk3 \
                gobject-introspection-devel cairo-devel
            ;;
        arch|manjaro|endeavouros)
            info "Installing GTK + AppIndicator dependencies..."
            sudo pacman -Sy --noconfirm \
                python python-pip python-gobject \
                gtk3 libappindicator-gtk3
            ;;
        opensuse*|sles)
            info "Installing GTK + AppIndicator dependencies..."
            sudo zypper install -y \
                python3 python3-pip python3-gobject \
                typelib-1_0-AppIndicator3-0_1 typelib-1_0-Gtk-3_0
            ;;
        *)
            warn "Unknown distro '$DISTRO'. Trying apt-get (may fail)..."
            sudo apt-get install -y python3 python3-gi gir1.2-appindicator3-0.1 || true
            ;;
    esac
}

install_system_deps

# Clone or update repo
INSTALL_DIR="$HOME/.local/share/claude-usage-tray"

if [ -d "$INSTALL_DIR/.git" ]; then
    info "Updating existing installation..."
    git -C "$INSTALL_DIR" pull --ff-only
else
    info "Cloning repository..."
    git clone --depth=1 "$REPO" "$INSTALL_DIR"
fi

# Install Python package (editable so updates via git pull work)
info "Installing Python package..."
pip3 install --user -e "$INSTALL_DIR" --quiet

# Install .desktop launcher (for app menus + autostart)
DESKTOP_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"
mkdir -p "$DESKTOP_DIR" "$AUTOSTART_DIR"

DESKTOP_ENTRY="[Desktop Entry]
Name=Claude Usage Tray
Comment=Monitor your Anthropic Claude API usage
Exec=$HOME/.local/bin/claude-tray
Icon=$HOME/.local/share/claude-usage-tray/assets/claude-tray.png
Type=Application
Categories=Utility;Network;
Keywords=claude;anthropic;ai;usage;tray;
StartupNotify=false
"

echo "$DESKTOP_ENTRY" > "$DESKTOP_DIR/claude-usage-tray.desktop"
echo "$DESKTOP_ENTRY" > "$AUTOSTART_DIR/claude-usage-tray.desktop"
chmod +x "$DESKTOP_DIR/claude-usage-tray.desktop"
chmod +x "$AUTOSTART_DIR/claude-usage-tray.desktop"

success ""
success "✓ Claude Usage Tray installed!"
success ""
echo -e "  ${YELLOW}Next step:${NC} Set your API key"
echo -e "  ${BLUE}export ANTHROPIC_API_KEY=sk-ant-...${NC}"
echo -e "  Or open Settings from the tray icon after launch."
echo ""
echo -e "  ${YELLOW}Start now:${NC}  ${BLUE}claude-tray${NC}"
echo -e "  ${YELLOW}Autostart:${NC}  Added to ~/.config/autostart ✓"
echo ""
echo -e "  ${YELLOW}Uninstall:${NC}  ${BLUE}bash $INSTALL_DIR/scripts/uninstall.sh${NC}"
echo ""

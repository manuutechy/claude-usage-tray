#!/usr/bin/env bash
# Claude Usage Tray — uninstaller

set -e
GREEN='\033[0;32m'; BLUE='\033[0;34m'; NC='\033[0m'

echo -e "${BLUE}[claude-tray]${NC} Uninstalling…"

pip3 uninstall -y claude-usage-tray 2>/dev/null || true
rm -f "$HOME/.local/share/applications/claude-usage-tray.desktop"
rm -f "$HOME/.config/autostart/claude-usage-tray.desktop"
rm -rf "$HOME/.local/share/claude-usage-tray"

# Leave config intact (API key) — user can delete manually
echo -e "${GREEN}[claude-tray]${NC} Uninstalled. Config kept at ~/.config/claude-usage-tray/"
echo "  To fully remove: rm -rf ~/.config/claude-usage-tray"

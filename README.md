# Claude Usage Tray

A native Linux system tray app that shows your **Anthropic Claude API usage** — tokens used, messages sent, estimated cost, and per-model breakdown — right in your taskbar. Updates every minute automatically.

---

## Quick install

```bash
cd ~ && curl -fsSL https://raw.githubusercontent.com/manuutechy/claude-usage-tray/main/scripts/install.sh | bash
```

> **Important:** Run from your home directory (`cd ~` first). Running from inside VS Code's folder or a deleted directory will cause a `getcwd` error.

Then launch it:

```bash
claude-tray
```

> If `claude-tray` isn't found after install, either restart your terminal or run it directly: `~/.local/bin/claude-tray`

---

## What it shows

- Token count (input + output) live in the menu bar
- Estimated cost in USD based on current Anthropic pricing
- Total messages sent this month
- Per-model breakdown (Sonnet, Opus, Haiku, etc.)
- One-click refresh
- Auto-refreshes every 60 seconds

---

## Requirements

| Requirement | Notes |
|---|---|
| Linux (X11 or XWayland) | Wayland native tray varies by desktop |
| Python 3.10+ | Usually pre-installed |
| GTK 3 | Installed automatically by the installer |
| AppIndicator3 | Installed automatically by the installer |
| Anthropic API key | [console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys) |

---

## Distro support

| Distro | Status |
|---|---|
| Arch / Manjaro / EndeavourOS | ✅ Tested |
| Ubuntu / Debian / Pop!\_OS | ✅ Supported |
| Fedora / RHEL | ✅ Supported |
| openSUSE | ✅ Supported |

---

## Desktop environment support

| Desktop | Status | Notes |
|---|---|---|
| KDE Plasma | ✅ Works out of the box | |
| XFCE | ✅ Works out of the box | |
| Cinnamon | ✅ Works out of the box | |
| Budgie | ✅ Works out of the box | |
| GNOME | ⚠️ Needs extension | Install [AppIndicator Support](https://extensions.gnome.org/extension/615/appindicator-support/) |
| Hyprland / Sway | ⚠️ Partial | Use with `waybar` custom module |

**GNOME users** — install the AppIndicator extension first:

```bash
sudo apt install gnome-shell-extension-appindicator   # Ubuntu/Debian
# then enable it in the GNOME Extensions app
```

---

## Setting your API key

**Option A — environment variable** (recommended):

```bash
echo 'export ANTHROPIC_API_KEY=sk-ant-...' >> ~/.bashrc
source ~/.bashrc
claude-tray
```

**Option B — GUI settings dialog**:

Click the tray icon → **Settings…** → paste your key → OK.

The key is saved to `~/.config/claude-usage-tray/config.json` with `chmod 600` (only you can read it).

---

## Manual install (if the one-liner fails)

```bash
# 1. Install system deps (Arch)
sudo pacman -Sy --needed python python-pip python-gobject gtk3 libappindicator-gtk3

# 1. Install system deps (Ubuntu/Debian)
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-appindicator3-0.1

# 2. Clone
git clone https://github.com/manuutechy/claude-usage-tray ~/.local/share/claude-usage-tray

# 3. Install (use --break-system-packages on Arch and newer distros)
pip install --user --break-system-packages -e ~/.local/share/claude-usage-tray

# 4. Add to PATH if needed
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc

# 5. Run
claude-tray
```

---

## Autostart on login

The installer automatically adds a `.desktop` file to `~/.config/autostart/` so the tray starts when you log in. To disable it:

```bash
rm ~/.config/autostart/claude-usage-tray.desktop
```

---

## Updating

```bash
git -C ~/.local/share/claude-usage-tray pull
```

---

## Uninstall

```bash
bash ~/.local/share/claude-usage-tray/scripts/uninstall.sh
```

To also remove your saved API key:

```bash
rm -rf ~/.config/claude-usage-tray
```

---

## Troubleshooting

**`claude-tray: command not found`**
```bash
export PATH="$HOME/.local/bin:$PATH"
# or run directly:
~/.local/bin/claude-tray
```

**`getcwd: cannot access parent directories`**
```bash
cd ~
# then re-run the install command
```

**`externally-managed-environment` pip error**
```bash
pip install --user --break-system-packages -e ~/.local/share/claude-usage-tray
```

**Tray icon not showing on GNOME**
Install the [AppIndicator extension](https://extensions.gnome.org/extension/615/appindicator-support/) and log out/in.

---

## Contributing

PRs welcome! Ideas:

- [ ] Desktop notifications when cost crosses a threshold
- [ ] Usage graph popover window
- [ ] `--waybar` JSON output mode for tiling WM users
- [ ] i3blocks / polybar output mode
- [ ] macOS port (`rumps`)

---

## License

MIT — see [LICENSE](LICENSE).

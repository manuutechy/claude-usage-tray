# Claude Usage Tray

A native Linux system tray app that shows your **Anthropic Claude API usage** — tokens, messages, estimated cost, and model breakdown — right in your taskbar.

![screenshot placeholder](assets/screenshot.png)

---

## Features

- **Live token counter** in the menu bar — input + output tokens, updated every minute
- **Estimated cost** based on current Anthropic pricing
- **Model breakdown** — see usage split across Sonnet, Opus, Haiku, etc.
- **One-click refresh** and configurable polling interval
- **Secure API key storage** in `~/.config/claude-usage-tray/config.json` (chmod 600)
- **Autostart** on login via `.desktop` entry
- Works on **GNOME, KDE (with KStatusNotifierItem), XFCE, Budgie, Cinnamon**

---

## Quick install

```bash
curl -fsSL https://raw.githubusercontent.com/manuutechy/claude-usage-tray/main/scripts/install.sh | bash
```

Then launch:

```bash
claude-tray
```

> The tray icon appears in your system panel. Click it to see usage.

---

## Requirements

| Requirement | Notes |
|---|---|
| Linux (X11 or XWayland) | Wayland native tray support varies by desktop |
| Python 3.10+ | Usually pre-installed |
| GTK 3 | `python3-gi`, `gir1.2-gtk-3.0` |
| AppIndicator3 | `gir1.2-appindicator3-0.1` |
| Anthropic API key | [console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys) |

The installer handles all system deps automatically on Ubuntu/Debian, Fedora, Arch, and openSUSE.

---

## Manual install

```bash
# 1. Install system deps (Ubuntu/Debian)
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-appindicator3-0.1

# 2. Clone
git clone https://github.com/manuutechy/claude-usage-tray
cd claude-usage-tray

# 3. Install
pip3 install --user -e .

# 4. Run
export ANTHROPIC_API_KEY=sk-ant-...
claude-tray
```

---

## Setting your API key

**Option A — Environment variable** (recommended for devs):
```bash
export ANTHROPIC_API_KEY=sk-ant-...
claude-tray
```

**Option B — GUI Settings dialog**:
Click the tray icon → **Settings…** → paste your key → OK.

The key is saved to `~/.config/claude-usage-tray/config.json` with `chmod 600`.

---

## Desktop / distro compatibility

| Desktop | Status | Notes |
|---|---|---|
| GNOME | ✅ | Needs [AppIndicator extension](https://extensions.gnome.org/extension/615/appindicator-support/) |
| KDE Plasma | ✅ | Works out of the box |
| XFCE | ✅ | Works out of the box |
| Cinnamon | ✅ | Works out of the box |
| Budgie | ✅ | Works out of the box |
| GNOME (Wayland) | ⚠️ | Needs XWayland + AppIndicator extension |
| Sway / Hyprland | ⚠️ | Use with `waybar` custom module instead |

### GNOME users

Install the AppIndicator extension first:

```bash
# Ubuntu 22.04+
sudo apt install gnome-shell-extension-appindicator
# then enable it in GNOME Extensions app, or:
gnome-extensions enable appindicatorsupport@rgcjonas.gmail.com
```

---

## Autostart

The installer adds a `.desktop` file to `~/.config/autostart/` so the tray starts on login automatically. To disable:

```bash
rm ~/.config/autostart/claude-usage-tray.desktop
```

---

## Uninstall

```bash
bash ~/.local/share/claude-usage-tray/scripts/uninstall.sh
```

---

## Usage endpoint

This app uses the Anthropic `/v1/usage` API endpoint. Make sure your API key has the **usage:read** permission. Keys created after June 2025 have this by default.

---

## Contributing

PRs welcome! Ideas for contribution:

- [ ] Desktop notifications when cost crosses a threshold
- [ ] Weekly/daily usage graphs in a GTK popover window
- [ ] Waybar custom module JSON output mode (`claude-tray --waybar`)
- [ ] i3blocks / polybar output mode
- [ ] macOS port (using `rumps`)
- [ ] Windows port (using `pystray`)

---

## License

MIT — see [LICENSE](LICENSE).

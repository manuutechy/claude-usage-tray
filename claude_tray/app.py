#!/usr/bin/env python3
"""
Claude Usage Tray — main application.

Requires: python3-gi, gir1.2-appindicator3-0.1, gir1.2-gtk-3.0
Install:  sudo apt install python3-gi gir1.2-appindicator3-0.1 gir1.2-gtk-3.0
"""

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")

from gi.repository import Gtk, AppIndicator3, GLib

import os
import threading
import webbrowser
from datetime import datetime

from claude_tray.api import ClaudeUsageClient
from claude_tray.config import Config
from claude_tray.popup import UsagePopup
from claude_tray.icons import get_icon_path


REFRESH_INTERVAL_MS = 60 * 1000  # 1 minute


class ClaudeTrayApp:
    def __init__(self):
        self.config = Config()
        self.client = ClaudeUsageClient(self.config.api_key)
        self.usage_data = None
        self.popup = None

        # --- Indicator ---
        self.indicator = AppIndicator3.Indicator.new(
            "claude-usage-tray",
            get_icon_path("claude-idle"),
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_label("Claude  ", "Claude  ")

        # --- Menu ---
        self.menu = Gtk.Menu()

        self.item_usage = Gtk.MenuItem(label="Loading usage…")
        self.item_usage.set_sensitive(False)
        self.menu.append(self.item_usage)

        self.menu.append(Gtk.SeparatorMenuItem())

        self.item_open = Gtk.MenuItem(label="Open usage dashboard ↗")
        self.item_open.connect("activate", self._open_dashboard)
        self.menu.append(self.item_open)

        self.item_refresh = Gtk.MenuItem(label="Refresh now")
        self.item_refresh.connect("activate", lambda _: self._trigger_refresh())
        self.menu.append(self.item_refresh)

        self.item_settings = Gtk.MenuItem(label="Settings…")
        self.item_settings.connect("activate", self._open_settings)
        self.menu.append(self.item_settings)

        self.menu.append(Gtk.SeparatorMenuItem())

        self.item_quit = Gtk.MenuItem(label="Quit")
        self.item_quit.connect("activate", self._quit)
        self.menu.append(self.item_quit)

        self.menu.show_all()
        self.indicator.set_menu(self.menu)

        # --- Initial fetch + periodic refresh ---
        self._trigger_refresh()
        GLib.timeout_add(REFRESH_INTERVAL_MS, self._periodic_refresh)

    # ------------------------------------------------------------------
    # Refresh logic (runs in background thread, updates UI in main thread)
    # ------------------------------------------------------------------

    def _trigger_refresh(self):
        self.indicator.set_label("Claude ⟳ ", "Claude ⟳ ")
        thread = threading.Thread(target=self._fetch_and_update, daemon=True)
        thread.start()

    def _periodic_refresh(self):
        self._trigger_refresh()
        return True  # keep the GLib timer alive

    def _fetch_and_update(self):
        data = self.client.fetch_usage()
        GLib.idle_add(self._apply_update, data)

    def _apply_update(self, data):
        self.usage_data = data

        if data.get("error"):
            self.indicator.set_label("Claude ✗ ", "Claude ✗ ")
            self.item_usage.set_label(f"Error: {data['error']}")
            return

        total_tokens = data.get("total_tokens", 0)
        cost = data.get("estimated_cost_usd", 0.0)
        label = f"{_fmt_tokens(total_tokens)}  ${cost:.2f}"
        self.indicator.set_label(f"Claude  {label} ", f"Claude  {label} ")
        self.item_usage.set_label(
            f"{data.get('total_requests', 0):,} messages · {_fmt_tokens(total_tokens)} tokens"
        )

        # Refresh popup if it's open
        if self.popup and self.popup.window and self.popup.window.is_visible():
            self.popup.update(data)

        return False  # GLib.idle_add one-shot

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _open_dashboard(self, _):
        webbrowser.open("https://console.anthropic.com/settings/billing")

    def _open_settings(self, _):
        dlg = SettingsDialog(self.config, parent=None)
        if dlg.run() == Gtk.ResponseType.OK:
            self.config.save()
            self.client = ClaudeUsageClient(self.config.api_key)
            self._trigger_refresh()
        dlg.destroy()

    def _quit(self, _):
        Gtk.main_quit()

    def run(self):
        Gtk.main()


# ---------------------------------------------------------------------------
# Settings dialog
# ---------------------------------------------------------------------------

class SettingsDialog(Gtk.Dialog):
    def __init__(self, config: "Config", parent):
        super().__init__(title="Claude Usage Tray — Settings", transient_for=parent)
        self.config = config
        self.set_default_size(420, 180)
        self.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                         Gtk.STOCK_OK, Gtk.ResponseType.OK)

        box = self.get_content_area()
        box.set_spacing(12)
        box.set_margin_top(16)
        box.set_margin_bottom(16)
        box.set_margin_start(20)
        box.set_margin_end(20)

        lbl = Gtk.Label(label="Anthropic API Key")
        lbl.set_halign(Gtk.Align.START)
        box.add(lbl)

        self.entry = Gtk.Entry()
        self.entry.set_text(config.api_key or "")
        self.entry.set_placeholder_text("sk-ant-…")
        self.entry.set_visibility(False)  # password field
        self.entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        self.entry.connect("activate", lambda _: self.response(Gtk.ResponseType.OK))
        box.add(self.entry)

        hint = Gtk.Label()
        hint.set_markup(
            '<small><a href="https://console.anthropic.com/settings/keys">'
            "Get your API key from console.anthropic.com</a></small>"
        )
        hint.set_halign(Gtk.Align.START)
        box.add(hint)

        box.show_all()

    def do_response(self, response_id):
        if response_id == Gtk.ResponseType.OK:
            self.config.api_key = self.entry.get_text().strip()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _fmt_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def main():
    app = ClaudeTrayApp()
    app.run()


if __name__ == "__main__":
    main()

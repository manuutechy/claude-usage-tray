"""
Persistent configuration stored in ~/.config/claude-usage-tray/config.json
"""

import json
import os
from pathlib import Path


CONFIG_DIR  = Path.home() / ".config" / "claude-usage-tray"
CONFIG_FILE = CONFIG_DIR / "config.json"


class Config:
    def __init__(self):
        self.api_key: str = ""
        self._load()

    def _load(self):
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text())
                self.api_key = data.get("api_key", "")
            except Exception:
                pass
        # Also check env var as fallback
        if not self.api_key:
            self.api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    def save(self):
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps({"api_key": self.api_key}, indent=2))
        CONFIG_FILE.chmod(0o600)  # owner read/write only

#!/usr/bin/env python3
"""
Claude Usage Tray — Linux system tray app for monitoring Anthropic API usage.
"""

import sys
import os

# Ensure the package root is importable when run as __main__
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from claude_tray.app import main

if __name__ == "__main__":
    main()

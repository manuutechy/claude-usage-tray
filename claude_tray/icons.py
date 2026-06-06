"""
Icon management.
Generates a minimal SVG icon and converts it to PNG for the tray indicator.
Falls back to a named icon from the system theme if available.
"""

import os
import tempfile
from pathlib import Path


ICON_DIR = Path.home() / ".local" / "share" / "claude-usage-tray" / "icons"

_SVG_CLAUDE = """\
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <circle cx="12" cy="12" r="11" fill="#534AB7"/>
  <text x="12" y="16.5" font-size="12" font-family="sans-serif"
        text-anchor="middle" fill="white" font-weight="bold">C</text>
</svg>
"""


def get_icon_path(name: str = "claude-idle") -> str:
    """
    Returns an absolute path to a PNG icon, generating it if necessary.
    Falls back to 'dialog-information' system icon if generation fails.
    """
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    png_path = ICON_DIR / f"{name}.png"

    if not png_path.exists():
        _generate_icon(png_path)

    if png_path.exists():
        return str(png_path)

    # Last resort: use a system icon name (GTK will resolve it)
    return "dialog-information"


def _generate_icon(dest: Path):
    """Try cairosvg → PIL → skip."""
    svg_bytes = _SVG_CLAUDE.encode()

    # Method 1: cairosvg (best quality)
    try:
        import cairosvg  # type: ignore
        cairosvg.svg2png(bytestring=svg_bytes, write_to=str(dest), output_width=24, output_height=24)
        return
    except ImportError:
        pass

    # Method 2: PIL with a drawn circle
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore

        img = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse([1, 1, 22, 22], fill=(83, 74, 183, 255))
        draw.text((8, 5), "C", fill=(255, 255, 255, 255))
        img.save(str(dest), "PNG")
        return
    except ImportError:
        pass

    # Method 3: write a raw 1×1 transparent PNG (tray will use theme fallback)
    dest.write_bytes(
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
        b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
        b"\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )

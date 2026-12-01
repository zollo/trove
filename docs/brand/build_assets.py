#!/usr/bin/env python3
"""Build Trove's logo SVGs and app icons (`make brand`; needs cairosvg and pillow)."""

from __future__ import annotations

import io
import json
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "docs" / "brand"
PUBLIC = ROOT / "frontend" / "public"

GRADIENT = [("0", "#2b1b80"), ("0.55", "#5b1fb0"), ("1", "#7c1fc8")]
THEME_COLOR = "#2b1b80"
BG_DARK = "#0e0f14"

FACETS = {
    "table": "#ffffff",
    "crown_l": "#f3ecff",
    "crown_r": "#ddd6fe",
    "pav_l": "#ede9fe",
    "pav_m": "#ffffff",
    "pav_r": "#c4b5fd",
}


def _gradient(gid: str) -> str:
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in GRADIENT)
    return f'<linearGradient id="{gid}" x1="0" y1="1" x2="1" y2="0">{stops}</linearGradient>'


SPARKLE_BIG = "M410 62 L420 90 L448 100 L420 110 L410 138 L400 110 L372 100 L400 90 Z"
SPARKLE_SMALL = "M112 330 L118 346 L134 352 L118 358 L112 374 L106 358 L90 352 L106 346 Z"
FONT_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def gem(mono: str | None = None) -> str:

    def f(key: str) -> str:
        return mono or FACETS[key]

    lines = "#2b1b80" if mono is None else "none"
    return f"""
  <g stroke="{lines}" stroke-opacity=".18" stroke-width="3" stroke-linejoin="round">
    <polygon points="186,128 326,128 288,200 224,200" fill="{f("table")}"/>
    <polygon points="118,200 186,128 224,200" fill="{f("crown_l")}"/>
    <polygon points="326,128 394,200 288,200" fill="{f("crown_r")}"/>
    <polygon points="118,200 224,200 256,398" fill="{f("pav_l")}"/>
    <polygon points="224,200 288,200 256,398" fill="{f("pav_m")}"/>
    <polygon points="288,200 394,200 256,398" fill="{f("pav_r")}"/>
  </g>
  <path d="{SPARKLE_BIG}" fill="{mono or "#ffffff"}"/>
  <path d="{SPARKLE_SMALL}" fill="{mono or "#ffffff"}" opacity=".7"/>"""


def icon_svg(radius: int = 112, glow: bool = True) -> str:
    shine = (
        '<radialGradient id="shine" cx=".22" cy=".12" r=".9">'
        '<stop offset="0" stop-color="#fff" stop-opacity=".22"/>'
        '<stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    )
    overlay = f'<rect width="512" height="512" rx="{radius}" fill="url(#shine)"/>' if glow else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>{_gradient("tile")}{shine}</defs>
  <rect width="512" height="512" rx="{radius}" fill="url(#tile)"/>{overlay}{gem()}
</svg>
"""


def maskable_svg() -> str:
    # Maskable icons get cropped to a circle: keep the gem in the 80% safe zone.
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>{_gradient("tile")}</defs>
  <rect width="512" height="512" fill="url(#tile)"/>
  <g transform="translate(256 256) scale(.74) translate(-256 -256)">{gem()}</g>
</svg>
"""


def mono_svg(color: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{gem(color)}
</svg>
"""


def lockup_svg(dark: bool) -> str:
    word = (
        '<linearGradient id="word" x1="0" y1="1" x2="1" y2="0">'
        '<stop offset="0" stop-color="#a78bfa"/>'
        '<stop offset="1" stop-color="#e9d5ff"/></linearGradient>'
        if dark
        else _gradient("word")
    )
    bg = f'<rect width="1200" height="400" fill="{BG_DARK}"/>' if dark else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400">
  <defs>{_gradient("tile")}{word}</defs>{bg}
  <g transform="translate(80 72) scale(.5)">
    <rect width="512" height="512" rx="112" fill="url(#tile)"/>{gem()}
  </g>
  <text x="380" y="262" fill="url(#word)" font-family="{FONT_STACK}"
        font-size="190" font-weight="800" letter-spacing="-6">Trove</text>
</svg>
"""


def png(svg: str, size: int) -> Image.Image:
    data = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def main() -> None:
    BRAND.mkdir(parents=True, exist_ok=True)
    (PUBLIC / "icons").mkdir(parents=True, exist_ok=True)

    icon = icon_svg()
    masters = {
        "trove-icon.svg": icon,
        "trove-icon-square.svg": icon_svg(radius=0, glow=False),
        "trove-icon-maskable.svg": maskable_svg(),
        "trove-mark-white.svg": mono_svg("#ffffff"),
        "trove-mark-violet.svg": mono_svg("#6d28d9"),
        "trove-lockup-light.svg": lockup_svg(dark=False),
        "trove-lockup-dark.svg": lockup_svg(dark=True),
    }
    for name, svg in masters.items():
        (BRAND / name).write_text(svg)

    (PUBLIC / "favicon.svg").write_text(icon)
    png(icon, 32).save(PUBLIC / "icons" / "favicon-32.png")
    png(icon, 256).save(PUBLIC / "icons" / "logo-256.png")
    png(icon, 192).save(PUBLIC / "icons" / "icon-192.png")
    png(icon, 512).save(PUBLIC / "icons" / "icon-512.png")
    png(maskable_svg(), 512).save(PUBLIC / "icons" / "icon-maskable-512.png")
    png(maskable_svg(), 192).save(PUBLIC / "icons" / "icon-maskable-192.png")
    # iOS rounds the corners itself and shows transparency as black.
    png(icon_svg(radius=0), 180).save(PUBLIC / "apple-touch-icon.png")
    png(icon, 256).save(PUBLIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    manifest = {
        "name": "Trove",
        "short_name": "Trove",
        "description": "Your job search, organised with your headhunter.",
        "start_url": "/",
        "display": "standalone",
        "background_color": BG_DARK,
        "theme_color": THEME_COLOR,
        "icons": [
            {"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {
                "src": "/icons/icon-maskable-192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "maskable",
            },
            {
                "src": "/icons/icon-maskable-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "maskable",
            },
        ],
    }
    (PUBLIC / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"wrote {len(masters)} masters to {BRAND} and icons to {PUBLIC}")


if __name__ == "__main__":
    main()

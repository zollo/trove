#!/usr/bin/env python3
"""Build Trove's logo SVGs and app icons (`make brand`; needs cairosvg, pillow and shapely)."""

from __future__ import annotations

import io
import json
import math
import re
from pathlib import Path

import cairosvg
from PIL import Image
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "docs" / "brand"
PUBLIC = ROOT / "frontend" / "public"

GRADIENT = [("0", "#2b1b80"), ("0.55", "#5b1fb0"), ("1", "#7c1fc8")]
WORD_DARK = [("0", "#a78bfa"), ("1", "#e9d5ff")]
VIOLET = "#6d28d9"
INDIGO = "#2b1b80"
LAVENDER = "#ddd6fe"
BG_DARK = "#0e0f14"


def sparkle(cx: float, cy: float, r: float, k: float = 0.2989) -> Polygon:
    pts = []
    for i in range(4):
        a = math.radians(90 * i - 90)
        b = math.radians(90 * i - 45)
        pts += [
            (cx + r * math.cos(a), cy + r * math.sin(a)),
            (cx + r * k * math.cos(b), cy + r * k * math.sin(b)),
        ]
    return Polygon(pts)


def rrect(x0: float, y0: float, x1: float, y1: float, r: float) -> Polygon:
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16)


def chest_t(small: bool = False) -> tuple[Polygon, Polygon]:
    # The T is the chest lid plus its latch; `small` drops the sparkle and opens the gaps.
    gap = 16 if small else 12
    lid = unary_union([rrect(40, 52, 216, 112, 30), box(40, 82, 216, 112)])
    t = unary_union([lid, box(106, 100, 150, 212)])
    if not small:
        t = t.difference(sparkle(128, 76, 20))
    top = 112 + gap
    left = unary_union(
        [
            rrect(52, top, 106 - gap, 212, 14),
            box(52, top, 106 - gap, top + 26),
            box(92 - gap, top, 106 - gap, 212),
        ]
    )
    sides = unary_union([left, affinity.scale(left, -1, 1, origin=(128, 0))])
    # Centre the footprint optically (2 units above the geometric centre).
    dy = 126 - (t.bounds[1] + 212) / 2
    return affinity.translate(t, 0, dy), affinity.translate(sides, 0, dy)


def svg_path(geom) -> str:
    out = []
    for g in getattr(geom, "geoms", [geom]):
        for ring in [g.exterior, *g.interiors]:
            out.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in list(ring.coords)[:-1]) + "Z")
    return "".join(out)


def grad(gid: str, stops=GRADIENT) -> str:
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="1" x2="1" y2="0">{s}</linearGradient>'


def mark(t_fill: str, side_fill: str, small: bool = False) -> str:
    t, sides = chest_t(small)
    return (
        f'<path fill="{t_fill}" d="{svg_path(t)}"/><path fill="{side_fill}" d="{svg_path(sides)}"/>'
    )


def tile(radius: int = 56, scale: float = 0.8, small: bool = False) -> str:
    """App tile on a 256 grid with the mark scaled into it."""
    rect = f'<rect width="256" height="256" rx="{radius}" fill="url(#tile)"/>'
    inner = (
        f'<g transform="translate(128 128) scale({scale}) translate(-128 -128)">'
        f"{mark('#ffffff', LAVENDER, small)}</g>"
    )
    return rect + inner


def svg(body: str, view: str = "0 0 256 256", defs: str = "", title: str = "Trove") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}"><title>{title}</title>'
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def wordmark_path() -> str:
    return re.search(r' d="([^"]+)"', (BRAND / "trove-wordmark.svg").read_text()).group(1)


def lockup(dark: bool, mono: str | None = None) -> str:
    """Horizontal lockup: tile + Inter ExtraBold wordmark, cap height = 45% of the tile."""
    s = 116 / 145.5
    word_fill = mono or "url(#word)"
    icon = (
        f'<g transform="translate(128 128) scale(.8) translate(-128 -128)">{mark(mono, mono)}</g>'
        if mono
        else tile()
    )
    bg = f'<rect width="784" height="256" fill="{BG_DARK}"/>' if dark and not mono else ""
    place = f"translate(320 186) scale({s:.4f})"
    word = f'<path fill="{word_fill}" transform="{place}" d="{wordmark_path()}"/>'
    defs = grad("tile") + ("" if mono else grad("word", WORD_DARK if dark else GRADIENT))
    return svg(bg + icon + word, "0 0 784 256", defs, "Trove logo")


def png(content: str, size: int) -> Image.Image:
    data = cairosvg.svg2png(bytestring=content.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def main() -> None:
    (PUBLIC / "icons").mkdir(parents=True, exist_ok=True)
    defs = grad("tile")
    icon = svg(tile(), defs=defs)
    small = svg(tile(scale=0.86, small=True), defs=defs)
    square = svg(tile(radius=0), defs=defs)
    maskable = svg(tile(radius=0, scale=0.62), defs=defs)
    masters = {
        "trove-icon.svg": icon,
        "trove-icon-small.svg": small,
        "trove-icon-square.svg": square,
        "trove-icon-maskable.svg": maskable,
        "trove-mark.svg": svg(mark(INDIGO, VIOLET)),
        "trove-mark-black.svg": svg(mark("#000000", "#000000")),
        "trove-mark-white.svg": svg(mark("#ffffff", "#ffffff")),
        "trove-lockup-light.svg": lockup(dark=False),
        "trove-lockup-dark.svg": lockup(dark=True),
        "trove-lockup-black.svg": lockup(dark=False, mono="#000000"),
        "trove-lockup-white.svg": lockup(dark=True, mono="#ffffff"),
    }
    for name, content in masters.items():
        (BRAND / name).write_text(content)
    for stale in ("trove-mark-violet.svg",):
        (BRAND / stale).unlink(missing_ok=True)

    (PUBLIC / "favicon.svg").write_text(icon)
    png(small, 32).save(PUBLIC / "icons" / "favicon-32.png")
    png(icon, 256).save(PUBLIC / "icons" / "logo-256.png")
    png(icon, 192).save(PUBLIC / "icons" / "icon-192.png")
    png(icon, 512).save(PUBLIC / "icons" / "icon-512.png")
    png(maskable, 192).save(PUBLIC / "icons" / "icon-maskable-192.png")
    png(maskable, 512).save(PUBLIC / "icons" / "icon-maskable-512.png")
    # iOS rounds the corners itself and shows transparency as black.
    png(square, 180).save(PUBLIC / "apple-touch-icon.png")
    # Below 32px the sparkle closes up, so the .ico uses the small cut.
    png(small, 256).save(PUBLIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    icons = [
        {"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
    ] + [
        {
            "src": f"/icons/icon-maskable-{n}.png",
            "sizes": f"{n}x{n}",
            "type": "image/png",
            "purpose": "maskable",
        }
        for n in (192, 512)
    ]
    manifest = {
        "name": "Trove",
        "short_name": "Trove",
        "description": "Your job search, organised with your headhunter.",
        "start_url": "/",
        "display": "standalone",
        "background_color": BG_DARK,
        "theme_color": INDIGO,
        "icons": icons,
    }
    (PUBLIC / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"wrote {len(masters)} masters to {BRAND} and icons to {PUBLIC}")


if __name__ == "__main__":
    main()

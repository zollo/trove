# Trove brand kit

![Trove brand kit](brand-kit.png)

Trove shares the Zollo look with [Navi](https://navi.zollo.net): the same violet
gradient tile, palette, system font stack and header. Trove's mark is a faceted
gem with a sparkle (a *trove* of good openings), drawn white on the tile.

## Files

| File | Use |
|---|---|
| `trove-icon.svg` | Master app icon (rounded tile). Also `frontend/public/favicon.svg`. |
| `trove-icon-square.svg` | Square tile, for places that round corners themselves. |
| `trove-icon-maskable.svg` | Full-bleed tile, gem inside the 80% safe zone (PWA maskable). |
| `trove-mark-white.svg` / `trove-mark-violet.svg` | Gem alone, one colour, for use on the gradient or on light backgrounds. |
| `trove-lockup-light.svg` / `trove-lockup-dark.svg` | Icon + "Trove" wordmark, for light and dark backgrounds. |

Web icons in `frontend/public/`: `favicon.ico` (16/32/48), `icons/favicon-32.png`,
`apple-touch-icon.png` (180), `icons/icon-192.png`, `icons/icon-512.png`,
`icons/icon-maskable-192.png`, `icons/icon-maskable-512.png`, `icons/logo-256.png`, and `site.webmanifest`.

All of them come from `build_assets.py`; edit the shapes or colours there and run
`make brand` (needs `pip install cairosvg pillow`), then commit the output.

## Colour

| Token | Light | Dark |
|---|---|---|
| Brand gradient (45°) | `#2b1b80 → #5b1fb0 55% → #7c1fc8` | same |
| Wordmark gradient | brand gradient | `#a78bfa → #e9d5ff` |
| `--primary` | `#6d28d9` | `#c4b5fd` |
| `--primary-soft` | `#f3ecff` | `rgba(196,181,253,.14)` |
| `--bg` / `--surface` | `#f4f5f8` / `#ffffff` | `#0e0f14` / `#171922` |
| `--text` / `--muted` | `#16171d` / `#646877` | `#e8e9f0` / `#9a9db0` |
| `--border` | `#e1e3eb` | `#2a2d3b` |
| `--accent` (fit stars) | `#d97706` | `#fbbf24` |

Status badge colours are unchanged; they live with the rest of the tokens at
the top of `frontend/src/index.css`.

## Type and UI

- System font stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, …`), as on Navi.
- Wordmark: weight 800, letter-spacing -0.02em, gradient text (`.wordmark`).
- Header: 56px sticky bar on `--surface` with a bottom border; the 30px icon (8px radius,
  violet shadow) sits beside the gradient wordmark (`components/Brand.tsx`).
- Primary buttons and active filter pills use the brand gradient and brighten on hover.
- Sign-in screens sit on the soft violet glow (`.brand-backdrop`).
- Don't recolour the gem, stretch the tile, or put the gradient tile on a busy photo.

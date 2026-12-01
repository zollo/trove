# Trove brand kit

![Trove brand kit](brand-kit.png)

Trove shares the Zollo look with [Navi](https://navi.zollo.net): the same violet
gradient tile, palette, system font stack and header.

**The mark: Chest T.** A T whose crossbar is a treasure-chest lid and whose stem is
the latch, with the chest body split either side and a sparkle cut into the lid: the
name's letter and the "trove" in one shape. On the tile the T is white and the chest
sides lavender (`#ddd6fe`); every one-colour version keeps the same shapes.

## Files

| File | Use |
|---|---|
| `trove-icon.svg` | Master app icon (rounded violet tile). Also `frontend/public/favicon.svg`. |
| `trove-icon-small.svg` | Small-size cut for 16 to 32 px: no sparkle, wider gaps. Used for `favicon.ico` and `favicon-32.png`. |
| `trove-icon-square.svg` | Square tile, for places that round corners themselves (iOS). |
| `trove-icon-maskable.svg` | Full-bleed tile, mark inside the 80% safe zone (PWA maskable). |
| `trove-mark.svg` | Mark alone in brand colours (indigo T, violet sides) for light backgrounds. |
| `trove-mark-black.svg` / `trove-mark-white.svg` | One-colour mark. |
| `trove-lockup-light.svg` / `trove-lockup-dark.svg` | Tile + gradient wordmark, for light and dark backgrounds. |
| `trove-lockup-black.svg` / `trove-lockup-white.svg` | One-colour lockups (print, embroidery, single-ink). |
| `trove-wordmark.svg` | "Trove" in Inter ExtraBold, outlined to paths (SIL OFL, fine for logo use). |

Web icons in `frontend/public/`: `favicon.ico` (16/32/48), `icons/favicon-32.png`,
`apple-touch-icon.png` (180), `icons/icon-192.png`, `icons/icon-512.png`,
`icons/icon-maskable-192.png`, `icons/icon-maskable-512.png`, `icons/logo-256.png`, and
`site.webmanifest`.

All of them come from `build_assets.py`, which draws the mark with shapely; edit the
geometry or colours there and run `make brand` (needs `pip install cairosvg pillow shapely`),
then commit the output.

## Usage

- **Clear space:** the height of the lid (a quarter of the mark) on every side.
- **Minimum size:** 16 px for the icon (use the small cut below 32 px), 96 px wide for the lockup.
- **Lockup:** wordmark cap height is 45% of the tile, with a quarter-tile gap between them.
- Don't recolour the T and sides into different hues, stretch the tile, add effects, or set
  the wordmark in another font.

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

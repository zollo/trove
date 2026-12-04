# Trove brand kit

![Trove brand kit](brand-kit.png)

Trove uses its own teal palette with the Zollo layout it shares with
[Navi](https://navi.zollo.net): the same system font stack and header.

**The mark: Chest T.** A T whose crossbar is a treasure-chest lid and whose stem is
the latch, with the chest body split either side and a sparkle cut into the lid: the
name's letter and the "trove" in one shape. On the tile the T is white and the chest
sides mint (`#99f6e4`); every one-colour version keeps the same shapes.

## Files

| File | Use |
|---|---|
| `trove-icon.svg` | Master app icon (rounded teal tile). Also `frontend/public/favicon.svg`. |
| `trove-icon-small.svg` | Small-size cut for 16 to 32 px: no sparkle, wider gaps. Used for `favicon.ico` and `favicon-32.png`. |
| `trove-icon-square.svg` | Square tile, for places that round corners themselves (iOS). |
| `trove-icon-maskable.svg` | Full-bleed tile, mark inside the 80% safe zone (PWA maskable). |
| `trove-mark.svg` | Mark alone in brand colours (deep teal T, teal sides) for light backgrounds. |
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
| Brand gradient (45°) | `#134e4a → #0f766e 55% → #0d9488` | same |
| Wordmark gradient | brand gradient | `#2dd4bf → #99f6e4` |
| `--primary` | `#0f766e` | `#2dd4bf` |
| `--primary-soft` | `#e6f4f2` | `rgba(45,212,191,.12)` |
| `--bg` / `--surface` | `#f5f7f7` / `#ffffff` | `#0b1416` / `#13201f` |
| `--text` / `--muted` | `#17252a` / `#5f7175` | `#e3eeec` / `#93a8a5` |
| `--border` | `#dfe6e6` | `#263a39` |
| `--accent` (fit stars) | `#d97706` | `#fbbf24` |

Status badge colours are unchanged; they live with the rest of the tokens at
the top of `frontend/src/index.css`.

## Type and UI

- System font stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, …`), as on Navi.
- Wordmark: weight 800, letter-spacing -0.02em, gradient text (`.wordmark`).
- Header: 56px sticky bar on `--surface` with a bottom border; the 30px icon (8px radius,
  teal shadow) sits beside the gradient wordmark (`components/Brand.tsx`).
- Primary buttons and active filter pills use the brand gradient and brighten on hover.
- Sign-in screens sit on the soft teal glow (`.brand-backdrop`).

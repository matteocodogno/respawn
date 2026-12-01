# respawn logo

An extra life: a pixel heart with a play button, then `RESPAWN` with a 1UP badge on its
shoulder. The text is outlined as paths, so the SVGs show the same everywhere with no fonts.

| File | Use |
| --- | --- |
| `respawn-logo-dark.svg` | full logo on dark backgrounds |
| `respawn-logo-light.svg` | full logo on light backgrounds |
| `respawn-logo-black.svg` / `-white.svg` | one colour: print, embossing, photos, stickers |
| `respawn-wordmark-*.svg` | the text alone, where the heart is already on screen |
| `respawn-icon.svg` | the heart, on any background (it carries its own outline) |
| `respawn-icon-black.svg` / `-white.svg` | the heart in one colour (Safari pinned tab, stamps) |
| `respawn-app-icon.svg` | the heart on the night tile: avatars, home screens |
| `png/respawn-icon-{16…256}.png` | the heart drawn pixel for pixel, no blur at any size |
| `png/respawn-app-icon-{180,512}.png` | `apple-touch-icon` (180), avatars and stores (512) |
| `png/respawn-social.png` | social preview, 1280×640 (GitHub, Slack, LinkedIn) |

The deck's favicon, `assets/favicon.ico`, holds the 16, 32, 48 and 64 pixel hearts.

## Colours

| | |
| --- | --- |
| heart | `#ff2e7e` |
| play, badge | `#ffd21f` |
| outline, ink | `#0b0610` |
| shine | `#f3e7c8` |
| text on dark | `#f6efe0` |
| night (background, text on light) | `#1c0b26` |

The same colours as the comic-book theme. Type: Barlow Semi Condensed ExtraBold, leaning
10°; JetBrains Mono SemiBold in the badge.

## Rules

- Scale it, never stretch it; keep the heart's pixels square.
- Dark version on dark backgrounds, light version on light ones.
- Below 64 px use the PNG hearts, not the SVG: they land on whole pixels.

## Rebuild

```sh
python3 -m venv .venv && .venv/bin/pip install fonttools brotli uharfbuzz
.venv/bin/python scripts/logo.py   # with Chrome, also the app icon and social PNGs
```

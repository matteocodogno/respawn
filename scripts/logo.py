"""Build the respawn logo ("extra life": a pixel heart with a play button) in every variant.

    python3 -m venv .venv && .venv/bin/pip install fonttools brotli uharfbuzz
    .venv/bin/python scripts/logo.py

Writes branding/*.svg (text outlined as paths, no fonts needed to show them),
branding/png/*.png (pixel-exact small icons) and assets/favicon.ico. With Chrome installed
(RESPAWN_CHROME=/path/to/browser picks one) it also renders the app icon (180, 512) and the
social preview (1280×640) to PNG.
"""
import io
import math
import os
import shutil
import subprocess
import tempfile
import struct
import zlib

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'branding')
INK, Y, M, PAPER, TEXT, NIGHT = '#0b0610', '#ffd21f', '#ff2e7e', '#f3e7c8', '#f6efe0', '#1c0b26'

HEART = ['..XXX...XXX..', '.XXXXX.XXXXX.', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX',
         '.XXXXXXXXXXX.', '..XXXXXXXXX..', '...XXXXXXX...', '....XXXXX....', '.....XXX.....',
         '......X......']
CELLS = {(r, c) for r, row in enumerate(HEART) for c, ch in enumerate(row) if ch == 'X'}
OUTLINE = {(r + dr, c + dc) for r, c in CELLS for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
PLAY = {(3, 5), (4, 5), (4, 6), (5, 5), (5, 6), (5, 7), (6, 5), (6, 6), (7, 5)}
SHINE = {(1, 2), (1, 3), (2, 1)}
S = 13            # one pixel of the heart, in SVG units
SHADOW = 0.6      # drop shadow, in pixels


# ── text as paths ──────────────────────────────────────────────────────────────
class Font:
    def __init__(self, name):
        tt = TTFont(os.path.join(ROOT, 'assets', 'fonts', name))
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        self.hb = hb.Font(hb.Face(buf.getvalue()))
        self.glyphs, self.upem, self.order = tt.getGlyphSet(), tt['head'].unitsPerEm, tt.getGlyphOrder()

    def path(self, text, size, spacing=0.0):
        """Path data with the baseline at y=0 and the text starting at x=0, plus its bounds and advance."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {})
        k, x, d, bounds = size / self.upem, 0.0, [], BoundsPen(self.glyphs)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = self.order[info.codepoint]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, -pos.y_offset * k)))
            self.glyphs[name].draw(TransformPen(bounds, (k, 0, 0, -k, x + pos.x_offset * k, -pos.y_offset * k)))
            d.append(pen.getCommands())
            x += pos.x_advance * k + spacing
        return ''.join(d), bounds.bounds, x - spacing


BARLOW, MONO = Font('barlow-sc-800.woff2'), Font('jetbrains-mono-600.woff2')


# ── the heart ─────────────────────────────────────────────────────────────────
def cells_path(cells):
    # a hair of overlap so neighbouring pixels never show a seam
    return ''.join(f'M{(c + 1) * S - .25:g} {(r + 1) * S - .25:g}h{S + .5:g}v{S + .5:g}h-{S + .5:g}z'
                   for r, c in sorted(cells))


def heart(mono=None):
    if mono:
        return f'<path fill="{mono}" d="{cells_path((CELLS | OUTLINE) - PLAY)}"/>'
    o = SHADOW * S
    body = CELLS - PLAY - SHINE
    return (f'<path fill="{INK}" transform="translate({o:g} {o:g})" d="{cells_path(OUTLINE)}"/>'
            f'<path fill="{INK}" d="{cells_path(OUTLINE)}"/>'
            f'<path fill="{M}" d="{cells_path(body)}"/>'
            f'<path fill="{Y}" d="{cells_path(PLAY)}"/>'
            f'<path fill="{PAPER}" d="{cells_path(SHINE)}"/>')


HEART_W, HEART_H = 15 * S + SHADOW * S, 13 * S + SHADOW * S   # outline 15×13 pixels, plus the shadow


# ── the wordmark: RESPAWN, leaning, with a 1UP badge on its shoulder ──────────
SKEW = math.tan(math.radians(10))
WORD, WORD_BOUNDS, WORD_ADV = BARLOW.path('RESPAWN', 128, 2)
UP, UP_BOUNDS, UP_ADV = MONO.path('1UP', 30)
BADGE_W, BADGE_H, BADGE_ROT = 86, 40, 6


def wordmark(x, base, word, badge_fill, badge_line, badge_text):
    bx = x + WORD_ADV - 30
    by = base - 112
    up_x = (BADGE_W - UP_ADV) / 2
    fill = f'fill="{badge_fill}"' if badge_fill else 'fill="none"'
    place = f'translate({bx:g} {by:g}) rotate({BADGE_ROT})'
    svg, mask = '', ''
    if not badge_fill:
        # single colour: the badge is only an outline, so cut the word away behind it
        svg = (f'<mask id="badge-cut" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="6000" height="6000">'
               f'<rect x="-2000" y="-2000" width="6000" height="6000" fill="#fff"/>'
               f'<rect transform="{place}" x="-6" y="-6" width="{BADGE_W + 12}" height="{BADGE_H + 12}" rx="10"/></mask>')
        mask = ' mask="url(#badge-cut)"'
    svg += (f'<g{mask}><path fill="{word}" transform="translate({x:g} {base:g}) skewX(-10)" d="{WORD}"/></g>'
           f'<g transform="{place}">'
           f'<rect x="2.5" y="2.5" width="{BADGE_W - 5}" height="{BADGE_H - 5}" rx="6" {fill} stroke="{badge_line}" stroke-width="5"/>'
           f'<path fill="{badge_text}" transform="translate({up_x:g} 31)" d="{UP}"/></g>')
    # bounds: the slanted word, and the badge's rotated corners
    x0, y0, x1, y1 = WORD_BOUNDS
    pts = [(x + px - SKEW * py, base + py) for px in (x0, x1) for py in (y0, y1)]
    a = math.radians(BADGE_ROT)
    pts += [(bx + px * math.cos(a) - py * math.sin(a), by + px * math.sin(a) + py * math.cos(a))
            for px in (0, BADGE_W) for py in (0, BADGE_H)]
    return svg, pts


def svg(viewbox, body, title='respawn'):
    vb = ' '.join(f'{v:g}' for v in viewbox)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


def fit(pts, pad=6):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0 = math.floor(min(xs) - pad), math.floor(min(ys) - pad)
    return x0, y0, math.ceil(max(xs) + pad) - x0, math.ceil(max(ys) + pad) - y0


# Colour sets: for dark backgrounds, for light ones, and single-colour black / white.
VARIANTS = {
    'dark': dict(heart=None, word=TEXT, badge=(Y, INK, INK)),
    'light': dict(heart=None, word=NIGHT, badge=(Y, INK, INK)),
    'black': dict(heart=INK, word=INK, badge=(None, INK, INK)),
    'white': dict(heart='#ffffff', word='#ffffff', badge=(None, '#ffffff', '#ffffff')),
}


def write(name, text):
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(text)


def build_svgs():
    os.makedirs(OUT, exist_ok=True)
    heart_pts = [(0, 0), (HEART_W, HEART_H)]
    for v, p in VARIANTS.items():
        word, pts = wordmark(HEART_W + 30, 128, p['word'], *p['badge'])
        write(f'respawn-logo-{v}.svg', svg(fit(heart_pts + pts), heart(p['heart']) + word))
        word, pts = wordmark(0, 128, p['word'], *p['badge'])
        write(f'respawn-wordmark-{v}.svg', svg(fit(pts), word))
    side = math.ceil(HEART_W) + 8
    square = (-4, -(side - HEART_H) / 2, side, side)
    write('respawn-icon.svg', svg(square, heart()))
    write('respawn-icon-black.svg', svg(square, heart(INK)))
    write('respawn-icon-white.svg', svg(square, heart('#ffffff')))
    # app icon: the heart on the night background, for home screens and avatars
    k = 0.72 * 512 / HEART_W
    write('respawn-app-icon.svg', svg((0, 0, 512, 512),
          f'<rect width="512" height="512" rx="112" fill="{NIGHT}"/>'
          f'<g transform="translate({(512 - HEART_W * k) / 2:.2f} {(512 - HEART_H * k) / 2 + 8:.2f}) scale({k:.4f})">{heart()}</g>'))
    # social preview (GitHub, Slack, LinkedIn): the logo and the one-line pitch
    word, pts = wordmark(HEART_W + 30, 128, TEXT, Y, INK, INK)
    x, y, w, h = fit([(0, 0), (HEART_W, HEART_H)] + pts, 0)
    k = 880 / w
    tag, (tx0, _, tx1, _), _ = MONO.path('comic-book slide decks as code', 46, 1)
    write('respawn-social.svg', svg((0, 0, 1280, 640),
          f'<rect width="1280" height="640" fill="{NIGHT}"/>'
          f'<g transform="translate({(1280 - w * k) / 2 - x * k:.2f} {180 - y * k:.2f}) scale({k:.4f})">{heart()}{word}</g>'
          f'<path fill="#c9b8d6" transform="translate({(1280 - (tx1 - tx0)) / 2 - tx0:.2f} {262 + h * k:.2f})" d="{tag}"/>'))


# ── pixel-exact small icons: one heart pixel per image pixel (×n) ─────────────
def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def grid16():
    """16×16 RGBA grid: the 15×13 outlined heart, its 1-pixel shadow, centred vertically."""
    g = [[(0, 0, 0, 0)] * 16 for _ in range(16)]
    top = 1
    for layer, colour in ((({(r + 1, c + 1) for r, c in OUTLINE}), INK), (OUTLINE, INK)):
        for r, c in layer:
            g[top + r + 1][c + 1] = hexrgb(colour)
    for r, c in CELLS:
        g[top + r + 1][c + 1] = hexrgb(Y if (r, c) in PLAY else PAPER if (r, c) in SHINE else M)
    return g


def png(grid, n):
    size = len(grid) * n
    raw = b''.join(b'\0' + b''.join(bytes(grid[y // n][x // n]) for x in range(size)) for y in range(size))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def build_pngs():
    os.makedirs(os.path.join(OUT, 'png'), exist_ok=True)
    g, images = grid16(), {}
    for n in (1, 2, 3, 4, 8, 16):
        images[16 * n] = png(g, n)
        with open(os.path.join(OUT, 'png', f'respawn-icon-{16 * n}.png'), 'wb') as f:
            f.write(images[16 * n])
    sizes = (16, 32, 48, 64)
    head = struct.pack('<HHH', 0, 1, len(sizes))
    offset, entries, data = 6 + 16 * len(sizes), b'', b''
    for s in sizes:
        entries += struct.pack('<BBBBHHII', s, s, 0, 0, 1, 32, len(images[s]), offset + len(data))
        data += images[s]
    with open(os.path.join(ROOT, 'assets', 'favicon.ico'), 'wb') as f:
        f.write(head + entries + data)


def chrome():
    for c in (os.environ.get('RESPAWN_CHROME'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')):
        if c and os.path.exists(c):
            return c


def render(browser, src, out, w, h):
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, 'page.html')
        with open(page, 'w') as f:
            f.write(f'<style>html,body{{margin:0;background:transparent}}img{{display:block}}</style>'
                    f'<img src="file://{os.path.abspath(src)}" width="{w}" height="{h}">')
        subprocess.run([browser, '--headless', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={tmp}/p',
                        '--default-background-color=00000000', f'--window-size={w},{h}',
                        f'--screenshot={os.path.abspath(out)}', f'file://{page}'],
                       check=True, capture_output=True)


def build_renders():
    browser = chrome()
    if not browser:
        print('no Chrome: skipped the app icon and social preview PNGs')
        return
    for src, out, w, h in (('respawn-app-icon.svg', 'respawn-app-icon-180.png', 180, 180),
                           ('respawn-app-icon.svg', 'respawn-app-icon-512.png', 512, 512),
                           ('respawn-social.svg', 'respawn-social.png', 1280, 640)):
        render(browser, os.path.join(OUT, src), os.path.join(OUT, 'png', out), w, h)


if __name__ == '__main__':
    build_svgs()
    build_pngs()
    build_renders()

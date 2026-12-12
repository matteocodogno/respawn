#!/usr/bin/env python3
"""Pixel art for the respawn theme "pixel": the WellD "D" as an 8-bit sprite.

Writes, in assets/images/themes/pixel/:
  d.svg              the D standing (the cover), d-night.svg with a witch hat (Halloween);
  h.svg              the "h" scene: D runs in, jumps, knocks a coin and a heart out of a
                     crate, waves, and runs off;
  h-halloween.svg    the same scene at night: moon, bats, pumpkins, a candy for the coin;
  backdrop.svg       the slide background (sky, clouds, hills, ground), backdrop-night.svg;
  h-christmas.svg    the scene in the snow: D in a Santa hat, a present for the crate;
  d-xmas.svg, backdrop-xmas.svg   D and the background for Christmas.

Every pixel is a <rect> (runs of a row merged), crisp at any size, animated with CSS
steps() so it moves the way 8-bit sprites move. All of it original: no sprite, block,
tune or character from any game.

    python3 scripts/pixel-scene.py
"""
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'themes', 'pixel')

# ---------------------------------------------------------------- the D, 22 x 26
# '.' nothing, K outline, W white, S shade, E eye, H eye light, the hat: P purple, B band
HEAD = [
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "......................",
    "...KKK..........KKK...",
    "..KWWWK........KWWWK..",
    "..KWWWWKKKKKKKKWWWWK..",
    "..KWWWWWWWWWWWWWWWWK..",
    "..KWWWWWWWWWWWWWWWWK..",
    "..KWWWWWWWWWWWWWWWWK..",
    "..KWWWWWWWWWWWWWWWWK..",
    "..KWWWWWWWWWWWWWWWWK..",
    "..KWWWWWWWWWWWWWWWSK..",
    "...KWWWWWWWWWWWWWSK...",
    "....KKWWWWWWWWWWKK....",
    "......KWWWWWWWWK......",
    ".....KWWWWWWWWWWK.....",
    ".....KWWWWWWWWWWK.....",
    "....KWWWWWWWWWWSSK....",
    "....KWWWWWWWWWWSSK....",
    ".....KWWWWWWWWSSK.....",
    "......................",
    "......................",
    "......................",
]
# the big oval eyes, with two lights each, as on the D
EYE = [".EE.", "EHEE", "EEEE", "EEHE", ".EE."]
SHUT = ["....", "....", "EEEE", "....", "...."]


def _eyes(rows, eye):
    rows = [list(r) for r in rows]
    for i, line in enumerate(eye):
        for x0 in (5, 13):
            for j, ch in enumerate(line):
                if ch != '.':
                    rows[10 + i][x0 + j] = ch
    return [''.join(r) for r in rows]


BLINK = {10 + i: r for i, r in enumerate(_eyes(HEAD, SHUT)[10:15])}
HEAD = _eyes(HEAD, EYE)
FEET = {
    'stand': ["......KWWK..KWWK......", "......KKKK..KKKK......", "......................"],
    'runa':  ["....KWWK......KWWK....", "....KKKK......KKKK....", "......................"],
    'runb':  [".......KWWKKWWK.......", ".......KKKKKKKK.......", "......................"],
    'jump':  [".......KWWKKWWK.......", "........KK..KK........", "......................"],
}
# arms: (row, string) pairs drawn over the body
ARMS = {
    'stand': [(18, "....KW..........WK...."), (19, "....KW..........WK...."), (20, "....KK..........KK....")],
    'runa':  [(18, "...KWW..........WWK..."), (19, "..KWK............KK..."), (20, "..KK..................")],
    'runb':  [(18, "....KWW........WWK...."), (19, ".....KK........KWK...."), (20, "................KK....")],
    'jump':  [(14, "...................KK."), (15, "..................KWK."), (16, ".................KWK.."),
              (17, "................KWK..."), (18, "...KWW.........WK....."), (19, "..KWK................."),
              (20, "..KK..................")],
    'wavea': [(9, "....................KK"), (10, "...................KWK"), (11, "...................KWK"),
              (12, "...................KWK"), (13, "..................KWK."), (14, "..................KWK."),
              (15, ".................KWK.."), (16, "................KWK..."), (17, "................WK...."),
              (18, "....KW................"), (19, "....KW................"), (20, "....KK................")],
    'waveb': [(10, "......................"), (11, ".....................K"), (12, "....................KW"),
              (13, "...................KWK"), (14, "..................KWK."), (15, ".................KWK.."),
              (16, "................KWK..."), (17, "................WK...."),
              (18, "....KW................"), (19, "....KW................"), (20, "....KK................")],
}
HAT = [
    (0, "..........KK.........."), (1, ".........KPPK........."), (2, "........KPPPK........."),
    (3, ".......KPPPPPK........"), (4, "......KBBBBBBBK......."), (5, "...KKKPPPPPPPPPKKK...."),
    (6, "...KPPPPPPPPPPPPPPK..."),
]

SANTA = [
    (0, "................KK...."), (1, "...............KTTK..."), (2, "...........KKKKKTTK..."),
    (3, ".........KKRRRRRKKK..."), (4, "........KRRRRRRRK....."), (5, ".......KRRRRRRRRRK...."),
    (6, "....KKKRRRRRRRRRRRKK.."), (7, "...KTTTTTTTTTTTTTTTTK."), (8, "...KTTTTTTTTTTTTTTTTK."),
]
DAY = dict(K='#1b1630', W='#ffffff', S='#d6d0e6', E='#1b1630', H='#ffffff', P='#6a3fb5', B='#ff8a1f', R='#e8303a', T='#f4efe6')


def sprite(feet='stand', arms='stand', blink=False, hat=False):
    g = [list(r) for r in HEAD]
    if blink:
        for r, s in BLINK.items():
            g[r] = list(s)
    for i, s in enumerate(FEET[feet]):
        g[23 + i] = list(s)
    for r, s in ARMS[arms]:
        for c, ch in enumerate(s):
            if ch != '.':
                g[r][c] = ch
    if hat:
        for r, s in (SANTA if hat == 'santa' else HAT):
            for c, ch in enumerate(s):
                if ch != '.':
                    g[r][c] = ch
    return [''.join(r) for r in g]


def rects(grid, pal, ox=0, oy=0):
    """Rows of a pixel grid as merged <rect> runs, grouped by colour."""
    by = {}
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch == '.' or ch not in pal:
                x += 1
                continue
            n = 1
            while x + n < len(row) and row[x + n] == ch:
                n += 1
            by.setdefault(pal[ch], []).append(f'M{ox + x} {oy + y}h{n}v1h-{n}z')
            x += n
    return ''.join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by.items())


# ---------------------------------------------------------------- small things
COIN = ["..KKKK..", ".KYYYYK.", "KYYLYYOK", "KYYLYYOK", "KYYLYYOK", "KYYLYYOK", ".KYYYOK.", "..KKKK.."]
CANDY = ["K..KKKK..K", "KK.KOOOK.KK", "KOKOWOOOKOK", "KK.KOOOK.KK", "K..KKKK..K"]
CANDY = [r.ljust(11, '.') for r in CANDY]
HEART = [".KK.KK.", "KRRKRRK", "KRLRRRK", "KRRRRRK", ".KRRRK.", "..KRK..", "...K..."]
CRATE = [
    "KKKKKKKKKKKKKK",
    "KNWWWWWWWWWWNK",
    "KWNOOOOOOOONWK",
    "KWONOOOOOONOWK",
    "KWOONOOOONOOWK",
    "KWOOONOONOOOWK",
    "KWOOOONNOOOOWK",
    "KWOOOONNOOOOWK",
    "KWOOONOONOOOWK",
    "KWOONOOOONOOWK",
    "KWONOOOOOONOWK",
    "KWNOOOOOOOONWK",
    "KNWWWWWWWWWWNK",
    "KKKKKKKKKKKKKK",
]
BAT = ["K.......K", "KK.KKK.KK", "KKKKRKRKKK"[:9], ".KKKKKKK.", "..K...K.."]
PUMPKIN = ["....GG....", "..KKGKKK..", ".KOOKOOOK.", "KOYOOOYOOK", "KOOOKOOOOK", "KOYYYYYOOK", ".KOOOOOOK.", "..KKKKKK.."]
PINE = [
    ".....KK.....", "....KWWK....", "...KWGGWK...", "..KGGGGGGK..", "...KWWWWK...", "..KWGGGGWK..",
    ".KGGGGGGGGK.", "..KWWWWWWK..", ".KWGGGGGGWK.", "KGGGGGGGGGGK", "KKKKKKKKKKKK", ".....BB.....",
    ".....BB.....",
]
PINE_PAL = {'K': '#0e2a1e', 'G': '#1f8a4a', 'W': '#f4f8ff', 'B': '#6a4028'}
GIFTBOX = [
    "KKKKKKKKKKKKKK",
    "KWWWWWNNWWWWWK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KNNNNNNNNNNNNK",
    "KNNNNNNNNNNNNK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KOOOOONNOOOOOK",
    "KKKKKKKKKKKKKK",
]


def snowfall(n=26, h=90):
    """Pixel snow that falls in steps, each flake on its own loop."""
    out, css = [], []
    for i in range(n):
        x = (i * 37 + 11) % 160
        d = 6 + (i * 7) % 6
        delay = -((i * 13) % 100) / 100 * d
        out.append(f'<rect class="sn" x="{x}" y="-2" width="1" height="1" fill="#fff" style="animation-duration:{d}s;animation-delay:{delay:.2f}s"/>')
    return '<g class="snow">' + ''.join(out) + '</g>'


SNOW_CSS = ".sn{animation:sn 8s steps(46,end) infinite}@keyframes sn{0%{transform:translate(0,0)}25%{transform:translate(2px,23px)}50%{transform:translate(0,46px)}75%{transform:translate(2px,69px)}100%{transform:translate(0,92px)}}"

FONT = {
    '+': [".....", "..X..", ".XXX.", "..X..", "....."],
    '0': ["XXX", "X.X", "X.X", "X.X", "XXX"], '1': [".X.", "XX.", ".X.", ".X.", "XXX"],
    'U': ["X.X", "X.X", "X.X", "X.X", "XXX"], 'P': ["XX.", "X.X", "XX.", "X..", "X.."],
}


def text(s, x, y, color, shadow='#1b1630'):
    out, cx = [], x
    for ch in s:
        g = FONT[ch]
        out.append(rects(g, {'X': shadow}, cx + 1, y + 1))
        out.append(rects(g, {'X': color}, cx, y))
        cx += len(g[0]) + 1
    return ''.join(out)


def cloud(x, y, w, fill, shade):
    rows = [
        "." * 3 + "X" * (w - 10) + "." * 7,
        ".." + "X" * (w - 6) + "." * 4,
        "." + "X" * (w - 2) + ".",
        "X" * w,
        "S" * w,
    ]
    rows = [r[:w].ljust(w, '.') for r in rows]
    return rects(rows, {'X': fill, 'S': shade}, x, y)


def hill(x, base, w, h, fill, dark):
    rows = []
    for i in range(h):
        inset = max(0, int((h - i) ** 1.6 / h ** .6) - 1) if i < h else 0
        inset = min(inset, w // 2 - 1)
        row = '.' * inset + 'D' + 'X' * (w - 2 * inset - 2) + 'D' + '.' * inset
        rows.append(row)
    return rects(rows, {'X': fill, 'D': dark}, x, base - h)


def ground(y0, grass, grass2, dirt, dirt2, line):
    out = [f'<rect x="0" y="{y0}" width="160" height="{90 - y0}" fill="{dirt}"/>',
           f'<rect x="0" y="{y0}" width="160" height="2" fill="{grass}"/>',
           f'<rect x="0" y="{y0 + 2}" width="160" height="1" fill="{grass2}"/>']
    d = []
    for row in range(2):
        yy = y0 + 3 + row * 8
        d.append(f'M0 {yy + 7}h160v1h-160z')
        for c in range(0, 168, 16):
            off = 8 if row % 2 else 0
            d.append(f'M{c + off} {yy}h1v8h-1z')
            d.append(f'M{c + off + 4} {yy + 3}h1v1h-1z')
            d.append(f'M{c + off + 11} {yy + 5}h1v1h-1z')
    out.append(f'<path fill="{dirt2}" d="{"".join(d)}"/>')
    out.append(f'<rect x="0" y="{y0 + 3}" width="160" height="0" fill="{line}"/>')
    return ''.join(out)


def scene(night=False, xmas=False):
    pal = dict(DAY)
    hat = 'santa' if xmas else night
    night = night and not xmas
    run = [sprite('runa', 'runa', hat=hat), sprite('runb', 'runb', hat=hat)]
    jump = sprite('jump', 'jump', hat=hat)
    wave = [sprite('stand', 'wavea', hat=hat), sprite('stand', 'waveb', hat=hat)]
    blink = sprite('stand', 'wavea', blink=True, hat=hat)

    if night:
        sky = ['#1a1038', '#24154a', '#30195c', '#3d1f68']
        cloud_c = ('#4a3380', '#3a2770')
        hills = ('#2a1a4f', '#20133f')
        grd = ('#4f8a3a', '#3a6e2b', '#4a2f2a', '#35201c', '#000')
    elif xmas:
        sky = ['#1d2f6b', '#26408a', '#3156a6', '#3f6cbd']
        cloud_c = ('#c9d8f0', '#a9bde0')
        hills = ('#eef5ff', '#c6d8f0')
        grd = ('#ffffff', '#dbe8f8', '#8a5a3a', '#6a4028', '#000')
    else:
        sky = ['#5fb4f5', '#74c1f8', '#8ccdfa', '#a6dafb']
        cloud_c = ('#ffffff', '#cfe9fb')
        hills = ('#46b562', '#2f9a4f')
        grd = ('#62d45a', '#3fae3c', '#c9773a', '#9a5523', '#000')

    bg = [f'<rect x="0" y="{i * 18}" width="160" height="{18 if i < 3 else 36}" fill="{c}"/>' for i, c in enumerate(sky)]
    if night:
        moon = ["...KKKK...", ".KYYYYYYK.", ".KYYLYYYK."[:10], "KYYYYYLYYK", "KYLYYYYYYK", "KYYYYYYYYK", "KYYYYLYYYK", ".KYYYYYYK.", ".KYYYYYYK.", "...KKKK..."]
        bg.append(rects(moon, {'K': '#c9b46a', 'Y': '#fff1b0', 'L': '#e9d78c'}, 136, 6))
        stars = ''.join(f'<rect class="tw t{i % 3}" x="{x}" y="{y}" width="1" height="1" fill="#fff"/>'
                        for i, (x, y) in enumerate([(12, 8), (30, 20), (52, 6), (70, 16), (96, 9), (118, 22), (22, 34), (150, 30), (84, 30)]))
        bg.append(stars)
    bg.append(f'<g class="drift">{cloud(14, 14, 22, *cloud_c)}{cloud(96, 8, 26, *cloud_c)}</g>')
    bg.append(hill(-4, 74, 46, 16, *hills) + hill(104, 74, 36, 11, *hills) + hill(36, 74, 30, 8, hills[1], hills[1]))
    bg.append(ground(74, *grd))
    if night:
        bg.append(rects(PUMPKIN, {'K': '#1b1630', 'O': '#ff7a1a', 'Y': '#ffd84a', 'G': '#3f7a1c'}, 12, 66))
        bg.append(rects(PUMPKIN, {'K': '#1b1630', 'O': '#ff7a1a', 'Y': '#ffd84a', 'G': '#3f7a1c'}, 140, 66))
        for i, (x, y) in enumerate([(20, 30), (118, 40), (60, 12)]):
            bg.append(f'<g class="bat b{i}">{rects(BAT, {"K": "#0b0614", "R": "#ff9a1f"}, x, y)}</g>')
    if xmas:
        bg.append(rects(PINE, PINE_PAL, 6, 52) + rects(PINE, PINE_PAL, 132, 52) + rects(PINE, PINE_PAL, 146, 58))
        bg.append(snowfall())

    crate_pal = {'K': '#1b1630', 'N': '#7a4a1c', 'W': '#e0a35a', 'O': '#c4823d'}
    if night:
        crate_pal = {'K': '#1b1630', 'N': '#3f2a5e', 'W': '#8a6bc0', 'O': '#6a4f99'}
    if xmas:
        crate_pal = {'K': '#1b1630', 'N': '#ffd23f', 'W': '#ff5a5a', 'O': '#e8303a'}
    crate = f'<g class="crate">{rects(GIFTBOX if xmas else CRATE, crate_pal, 73, 22)}</g>'
    if night:
        prize = rects(CANDY, {'K': '#1b1630', 'O': '#ff7a1a', 'W': '#fff3e0'}, 74, 14)
    else:
        prize = rects(COIN, {'K': '#7a4a00', 'Y': '#ffd23f', 'L': '#fff6b0', 'O': '#e09a00'}, 76, 14)
    heart = rects(HEART, {'K': '#1b1630', 'R': '#ff3d6a', 'L': '#ffc2d1'}, 77, 14)

    def sp(grid, cls):
        return f'<g class="{cls}">{rects(grid, pal)}</g>'

    d = (f'<g class="d">'
         f'<g class="f-run"><g class="ra">{rects(run[0], pal)}</g><g class="rb">{rects(run[1], pal)}</g></g>'
         f'{sp(jump, "f-jump")}'
         f'<g class="f-wave"><g class="wa">{rects(wave[0], pal)}</g><g class="wb">{rects(wave[1], pal)}</g>'
         f'<g class="bl">{rects(blink, pal)}</g></g>'
         f'</g>')

    style = """
svg{shape-rendering:crispEdges}
.d{animation:d-move 8s steps(1,end) infinite}
.f-run{animation:show-run 8s steps(1,end) infinite}
.f-jump{animation:show-jump 8s steps(1,end) infinite}
.f-wave{animation:show-wave 8s steps(1,end) infinite}
.ra{animation:flip .3s steps(1,end) infinite}.rb{animation:flip .3s steps(1,end) infinite reverse}
.wa{animation:flip .6s steps(1,end) infinite}.wb{animation:flip .6s steps(1,end) infinite reverse}
.bl{opacity:0;animation:blink 8s steps(1,end) infinite}
.crate{animation:bump 8s steps(1,end) infinite}
.prize{opacity:0;animation:prize 8s steps(1,end) infinite}
.spin{transform-box:fill-box;transform-origin:center;animation:spin .4s steps(4,end) infinite}
.heart{opacity:0;animation:heart 8s steps(1,end) infinite}
.score{opacity:0;animation:score 8s steps(1,end) infinite}
.oneup{opacity:0;animation:oneup 8s steps(1,end) infinite}
.drift{animation:drift 16s steps(32,end) infinite alternate}
.bat{animation:bat 1.2s steps(2,end) infinite}.b1{animation-delay:-.4s}.b2{animation-delay:-.8s}
.tw{animation:tw 1.6s steps(1,end) infinite}.t1{animation-delay:-.5s}.t2{animation-delay:-1.1s}
@keyframes flip{0%{opacity:1}50%{opacity:0}}
@keyframes show-run{0%{opacity:1}37.5%{opacity:0}87.5%{opacity:1}}
@keyframes show-jump{0%{opacity:0}37.5%{opacity:1}52.5%{opacity:0}}
@keyframes show-wave{0%{opacity:0}52.5%{opacity:1}87.5%{opacity:0}}
@keyframes blink{0%{opacity:0}62%{opacity:1}64%{opacity:0}78%{opacity:1}80%{opacity:0}}
@keyframes bump{0%{transform:none}41%{transform:translateY(-3px)}43%{transform:translateY(-1px)}45%{transform:none}}
@keyframes prize{0%{opacity:0;transform:none}41%{opacity:1;transform:translateY(-4px)}43%{transform:translateY(-8px)}45%{transform:translateY(-11px)}
 47%{transform:translateY(-13px)}49%{transform:translateY(-12px)}51%{transform:translateY(-10px)}53%{opacity:0}}
@keyframes score{0%{opacity:0;transform:none}49%{opacity:1;transform:translateY(0)}52%{transform:translateY(-2px)}55%{transform:translateY(-4px)}58%{transform:translateY(-6px)}61%{opacity:0}}
@keyframes heart{0%{opacity:0;transform:none}53%{opacity:1;transform:translate(0,-2px)}55%{transform:translate(3px,-5px)}57%{transform:translate(6px,-7px)}
 59%{transform:translate(9px,-8px)}61%{transform:translate(11px,-8px)}66%{transform:translate(11px,-9px)}71%{transform:translate(11px,-8px)}76%{transform:translate(11px,-9px)}
 81%{transform:translate(11px,-8px)}86%{opacity:1}87.5%{opacity:0}}
@keyframes oneup{0%{opacity:0}61%{opacity:1}87.5%{opacity:0}}
@keyframes spin{0%{transform:scaleX(1)}25%{transform:scaleX(.5)}50%{transform:scaleX(.15)}75%{transform:scaleX(.5)}}
@keyframes drift{to{transform:translateX(16px)}}
@keyframes bat{50%{transform:translateY(-2px)}}
@keyframes tw{50%{opacity:.2}}
""" + SNOW_CSS
    # D's path: the sprite is 22 wide, its feet at row 24; ground at y 74 -> sprite y 49
    frames = []
    for i in range(0, 31):            # 0 .. 3s: run from x -22 to x 69, a step every .1s
        frames.append((i * 1.25, f'translate({-22 + i * 3}px,49px)'))
    jy = [49, 41, 35, 31, 30, 30, 31, 35, 41, 49]   # 3.0 .. 4.2s: jump, head on the crate
    for i, y in enumerate(jy):
        frames.append((37.5 + i * 1.5, f'translate(69px,{y}px)'))
    frames.append((52.5, 'translate(69px,49px)'))
    for i in range(0, 13):            # 7 .. 8s: off to the right
        frames.append((87.5 + i * 1.0, f'translate({69 + i * 9}px,49px)'))
    kf = ''.join(f'{p:.2f}%{{transform:{t}}}' for p, t in frames)
    style += '@keyframes d-move{' + kf + '}'

    body = (''.join(bg) + crate
            + f'<g class="prize"><g class="spin">{prize}</g></g>'
            + f'<g class="score">{text("+100", 54, 10, "#ffffff")}</g>'
            + f'<g class="heart">{heart}</g>'
            + f'<g class="oneup">{text("1UP", 98, 8, "#ffe14d")}</g>'
            + d)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90" width="640" height="360">'
            f'<style>{style}</style>{body}</svg>')


def backdrop(night=False, xmas=False):
    """The slide background: sky in bands, clouds, low hills and a strip of ground."""
    if night:
        sky = ['#1a1038', '#21134a', '#2a1858', '#331d63', '#3b2270']
        cloud_c = ('#3d2a6e', '#33235f')
        hills = ('#2a1a4f', '#20133f')
        grd = ('#4f8a3a', '#3a6e2b', '#4a2f2a', '#35201c', '#000')
    elif xmas:
        sky = ['#1d2f6b', '#233a7e', '#2a4692', '#3255a6', '#3c64b6']
        cloud_c = ('#b9cbea', '#9db3dc')
        hills = ('#eef5ff', '#c6d8f0')
        grd = ('#ffffff', '#dbe8f8', '#8a5a3a', '#6a4028', '#000')
    else:
        sky = ['#4ea6ee', '#5fb2f2', '#70bdf6', '#82c8f8', '#95d2fa']
        cloud_c = ('#ffffff', '#d4ecfc')
        hills = ('#46b562', '#2f9a4f')
        grd = ('#62d45a', '#3fae3c', '#c9773a', '#9a5523', '#000')
    out = [f'<rect x="0" y="{i * 16}" width="160" height="{16 if i < 4 else 30}" fill="{c}"/>' for i, c in enumerate(sky)]
    if night:
        moon = ["...KKKK...", ".KYYYYYYK.", ".KYYLYYYK.", "KYYYYYLYYK", "KYLYYYYYYK", "KYYYYYYYYK", "KYYYYLYYYK", ".KYYYYYYK.", ".KYYYYYYK.", "...KKKK..."]
        out.append(rects(moon, {'K': '#c9b46a', 'Y': '#fff1b0', 'L': '#e9d78c'}, 140, 5))
        out.append(''.join(f'<rect class="tw t{i % 3}" x="{x}" y="{y}" width="1" height="1" fill="#fff"/>'
                           for i, (x, y) in enumerate([(12, 8), (30, 20), (52, 5), (70, 14), (96, 9), (118, 24), (22, 40), (154, 30), (84, 32), (6, 60), (128, 52)])))
        for i, (x, y) in enumerate([(26, 26), (112, 40)]):
            out.append(f'<g class="bat b{i}">{rects(BAT, {"K": "#0b0614", "R": "#ff9a1f"}, x, y)}</g>')
    out.append(f'<g class="drift">{cloud(8, 6, 20, *cloud_c)}{cloud(92, 3, 24, *cloud_c)}{cloud(58, 16, 14, *cloud_c)}</g>')
    out.append(hill(-6, 83, 36, 8, *hills) + hill(118, 83, 30, 6, *hills) + hill(26, 83, 20, 4, hills[1], hills[1]))
    g = list(grd)
    out.append(f'<rect x="0" y="83" width="160" height="7" fill="{g[2]}"/>'
               f'<rect x="0" y="83" width="160" height="1" fill="{g[0]}"/><rect x="0" y="84" width="160" height="1" fill="{g[1]}"/>'
               + '<path fill="' + g[3] + '" d="' + ''.join(f'M{c} 85h1v5h-1zM{c + 4} 87h1v1h-1z' for c in range(0, 160, 8)) + '"/>')
    if night:
        out.append(rects(PUMPKIN, {'K': '#1b1630', 'O': '#ff7a1a', 'Y': '#ffd84a', 'G': '#3f7a1c'}, 4, 75))
    if xmas:
        out.append(rects(PINE, PINE_PAL, 2, 71) + rects(PINE, PINE_PAL, 14, 74))
        out.append(snowfall(34))
    style = ("svg{shape-rendering:crispEdges}.drift{animation:drift 40s steps(40,end) infinite alternate}"
             "@keyframes drift{to{transform:translateX(18px)}}.bat{animation:bat 1.2s steps(2,end) infinite}.b1{animation-delay:-.6s}"
             "@keyframes bat{50%{transform:translateY(-2px)}}.tw{animation:tw 1.6s steps(1,end) infinite}.t1{animation-delay:-.5s}"
             ".t2{animation-delay:-1.1s}@keyframes tw{50%{opacity:.2}}" + SNOW_CSS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90" preserveAspectRatio="none">'
            f'<style>{style}</style>{"".join(out)}</svg>')


def figure(hat=False):
    g = sprite('stand', 'stand', hat=hat)
    top = 0 if hat else 6
    g = g[top:26 - 0]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 {len(g)}" width="{22 * 8}" height="{len(g) * 8}" '
            f'shape-rendering="crispEdges">{rects(g, DAY)}</svg>')


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {'h.svg': scene(), 'h-halloween.svg': scene(night=True), 'd.svg': figure(), 'd-night.svg': figure(hat=True),
             'backdrop.svg': backdrop(), 'backdrop-night.svg': backdrop(night=True),
             'h-christmas.svg': scene(xmas=True), 'd-xmas.svg': figure(hat='santa'), 'backdrop-xmas.svg': backdrop(xmas=True)}
    for name, svg in files.items():
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(svg + '\n')
        print(name, len(svg))


if __name__ == '__main__':
    main()

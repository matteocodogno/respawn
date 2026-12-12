"""D writes code at a laptop: an animated SVG (CSS animations inside, so it plays in <img>).

    python3 scripts/welld-h-scene.py assets/images/themes/welld/d-hello.svg assets/images/themes/welld/h.svg
    python3 scripts/welld-h-scene.py assets/images/themes/welld/d-hello.svg assets/images/themes/welld/h-halloween.svg night

The night one is the Halloween edition: D in a witch hat, a moon, a bat, a pumpkin for the mug;
'christmas' instead of 'night' gives D in a Santa hat, snow, a small tree and cocoa."""
import re
import sys

src = open(sys.argv[1]).read()
head = re.search(r'<path id="RSP-head" d="([^"]+)"', src).group(1)
eyes = {}
for side in ('eye-l', 'eye-r'):
    g = re.search(r'<g data-part="' + side + r'"[^>]*>(.*?)</g>', src).group(1)
    eyes[side] = g
body = re.search(r'<g data-part="body"[^>]*>(.*?)</g>', src).group(1)

NIGHT = len(sys.argv) > 3 and sys.argv[3] == 'night'
XMAS = len(sys.argv) > 3 and sys.argv[3] == 'christmas'
RED, VIOLET, TEAL = '#E50339', '#7F3BED', '#03A59A'
if NIGHT:
    RED = '#FF7A1A'   # pumpkin takes the red's place in the code
code = [  # (indent, [(width, color)]) one line of "code" as coloured bars
    (0, [(46, RED), (70, '#f4f2f6'), (30, VIOLET)]),
    (1, [(34, TEAL), (88, '#f4f2f6')]),
    (1, [(28, RED), (40, VIOLET), (56, '#aaa4b0')]),
    (2, [(60, '#f4f2f6'), (36, TEAL)]),
    (1, [(22, RED), (74, '#f4f2f6')]),
    (0, [(14, VIOLET)]),
]
lines, styles = [], []
x0, y0, lh = 360, 182, 19
T = 7.0  # seconds per loop
for i, (ind, segs) in enumerate(code):
    x = x0 + ind * 16
    bars = ''
    for w, c in segs:
        bars += f'<rect x="{x}" y="{y0 + i * lh}" width="{w}" height="8" rx="4" fill="{c}"/>'
        x += w + 7
    total = x - (x0 + ind * 16)
    start = 0.4 + i * 0.75
    a, b = start / T * 100, (start + 0.6) / T * 100
    styles.append(f'#l{i} {{ animation: l{i} {T}s steps(1, end) infinite; }}'
                  f'@keyframes l{i} {{ 0%, {a:.1f}% {{ clip-path: inset(0 100% 0 0); }} {b:.1f}%, 90% {{ clip-path: inset(0 0 0 0); }} 96%, 100% {{ clip-path: inset(0 100% 0 0); }} }}')
    lines.append(f'<g id="l{i}" class="line" style="--n:{len(segs)}">{bars}</g>')
# smooth typing: replace steps by linear for a "typed" look
styles = [s.replace('steps(1, end)', 'linear') for s in styles]

MUG = """<!-- coffee -->
<g>
  <path d="M40 300 h40 v30 a8 8 0 0 1 -8 8 h-24 a8 8 0 0 1 -8 -8 z" fill="#E50339"/>
  <path d="M80 308 a8 8 0 0 1 0 16" fill="none" stroke="#E50339" stroke-width="5"/>
  <g class="steam"><path d="M52 290 c-6 -8 6 -12 0 -20" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M66 290 c-6 -8 6 -12 0 -20" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>
</g>"""
HAT = NIGHT_BG = ''
if NIGHT:
    MUG = """<!-- a lit pumpkin -->
<g>
  <path d="M60 296 c2 -8 8 -12 14 -12" fill="none" stroke="#03A59A" stroke-width="5" stroke-linecap="round"/>
  <ellipse cx="48" cy="318" rx="20" ry="20" fill="#e2620f"/><ellipse cx="80" cy="318" rx="20" ry="20" fill="#e2620f"/>
  <ellipse cx="64" cy="318" rx="20" ry="22" fill="#FF7A1A"/>
  <g class="flame"><path d="M50 312 l6 -8 l4 9 z M78 312 l-6 -8 l-4 9 z" fill="#ffd36b"/>
  <path d="M48 324 q16 12 32 0 l-5 2 l-4 5 l-4 -4 l-3 4 l-4 -4 l-4 5 l-4 -5 z" fill="#ffd36b"/></g>
</g>"""
    HAT = """
  <g class="hat">
    <path d="M78 112 C 110 92, 200 88, 236 104 C 210 112, 120 118, 78 112 Z" fill="#5b25b8"/>
    <path d="M118 104 C 132 70, 150 40, 196 22 C 178 42, 176 70, 188 100 Z" fill="#7F3BED"/>
    <path d="M122 96 C 145 92, 170 92, 190 95 L 188 104 C 165 101, 142 101, 119 104 Z" fill="#FF7A1A"/>
  </g>"""
    NIGHT_BG = """
<circle cx="560" cy="62" r="54" fill="#fff" fill-opacity=".06"/><circle cx="560" cy="62" r="34" fill="#f4f2f6"/>
<circle cx="548" cy="54" r="6" fill="#ddd8e3"/><circle cx="570" cy="74" r="8" fill="#ddd8e3"/>
<g class="bat"><path d="M0 0 C -4 -8 -10 -9 -12 -4 C -18 -9 -28 -8 -36 -2 C -28 0 -26 4 -26 8 C -20 4 -14 6 -12 10 C -8 6 -4 6 0 12 C 4 6 8 6 12 10 C 14 6 20 4 26 8 C 26 4 28 0 36 -2 C 28 -8 18 -9 12 -4 C 10 -9 4 -8 0 0 Z" fill="#0d0b10"/></g>"""
    STYLE_NIGHT = """
  .bat { animation: bat 9s linear infinite; }
  .bat path { animation: flap .25s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: center; }
  .flame { animation: flicker 1.3s ease-in-out infinite; }
  @keyframes bat { 0% { transform: translate(-60px, 120px); } 50% { transform: translate(320px, 70px); } 100% { transform: translate(700px, 110px); } }
  @keyframes flap { from { transform: scaleY(1); } to { transform: scaleY(.45); } }
  @keyframes flicker { 0%, 100% { opacity: 1; } 40% { opacity: .7; } 60% { opacity: .9; } }"""
    styles.append(STYLE_NIGHT)
if XMAS:
    HAT = """
  <g class="hat">
    <path d="M86 112 C 100 70, 150 30, 214 34 C 232 36, 240 52, 236 70 C 226 58, 214 54, 204 58 C 196 76, 200 96, 206 108 Z" fill="#E50339"/>
    <path d="M78 110 C 120 96, 190 94, 226 106 C 230 112, 228 120, 222 124 C 186 112, 122 114, 82 126 C 74 122, 72 114, 78 110 Z" fill="#f4f2f6"/>
    <circle cx="238" cy="74" r="13" fill="#f4f2f6"/>
  </g>"""
    MUG = """<!-- cocoa and a small tree -->
<g>
  <path d="M40 300 h40 v30 a8 8 0 0 1 -8 8 h-24 a8 8 0 0 1 -8 -8 z" fill="#E50339"/>
  <path d="M80 308 a8 8 0 0 1 0 16" fill="none" stroke="#E50339" stroke-width="5"/>
  <rect x="44" y="295" width="9" height="8" rx="2" fill="#fff"/><rect x="56" y="293" width="9" height="8" rx="2" fill="#f4dfe6"/><rect x="66" y="296" width="8" height="7" rx="2" fill="#fff"/>
  <g class="steam"><path d="M52 286 c-6 -8 6 -12 0 -20" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M66 286 c-6 -8 6 -12 0 -20" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>
</g>
<g transform="translate(620 336) scale(.72) translate(-610 -336)">
  <rect x="606" y="312" width="8" height="24" fill="#5a3a24"/>
  <path d="M610 220 L 636 274 L 584 274 Z M610 244 L 640 312 L 580 312 Z" fill="#03A59A"/>
  <path d="M610 206 l4 8 l9 0 l-7 6 l3 9 l-9 -5 l-9 5 l3 -9 l-7 -6 l9 0 z" fill="#ffd36b"/>
  <g class="lights"><circle cx="600" cy="262" r="3.5" fill="#E50339"/><circle cx="618" cy="270" r="3.5" fill="#ffd36b"/><circle cx="596" cy="296" r="3.5" fill="#7F3BED"/><circle cx="624" cy="302" r="3.5" fill="#E50339"/><circle cx="610" cy="286" r="3.5" fill="#fff"/></g>
</g>"""
    flakes = ''.join(f'<circle class="fl" cx="{(i * 53 + 17) % 640}" cy="-8" r="{2 + i % 3}" fill="#fff" fill-opacity=".8" style="animation-duration:{5 + i % 4}s;animation-delay:-{(i * 0.7) % 5:.1f}s"/>' for i in range(22))
    NIGHT_BG = f'<g class="snow">{flakes}</g>'
    styles.append("""
  .fl { animation: fall 6s linear infinite; }
  .lights circle { animation: tw 1.2s steps(1, end) infinite; }
  .lights circle:nth-child(2n) { animation-delay: -.6s; }
  @keyframes fall { from { transform: translate(0, 0); } to { transform: translate(18px, 420px); } }
  @keyframes tw { 50% { opacity: .35; } }""")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400" width="640" height="400">
<title>D writes code</title>
<defs>
  <path id="h" d="{head}"/>
  <mask id="face" maskUnits="userSpaceOnUse" x="-50" y="-50" width="511" height="617">
    <rect x="-50" y="-50" width="511" height="617" fill="white"/>
    <g class="eyes">{eyes['eye-l']}{eyes['eye-r']}</g>
  </mask>
  <radialGradient id="glow" cx="72%" cy="45%" r="60%"><stop offset="0" stop-color="{'#2e1648' if NIGHT else '#10302a' if XMAS else '#3a1822'}"/><stop offset="1" stop-color="#141218"/></radialGradient>
  <linearGradient id="screenlight" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#7F3BED" stop-opacity=".35"/><stop offset="1" stop-color="#7F3BED" stop-opacity="0"/></linearGradient>
  <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#fff" fill-opacity=".07"/></pattern>
</defs>
<style>
  .d {{ animation: bob 0.5s ease-in-out infinite alternate; transform-origin: 170px 340px; }}
  .eyes {{ transform: translate(16px, 14px); animation: blink {T}s infinite; transform-box: view-box; transform-origin: 190px 140px; }}
  .arm {{ transform-box: view-box; }}
  .arm.l {{ transform-origin: 128px 282px; animation: tapl .18s ease-in-out infinite alternate; }}
  .arm.r {{ transform-origin: 222px 262px; animation: tapr .18s ease-in-out .09s infinite alternate; }}
  .cursor {{ animation: cur .8s steps(1) infinite; }}
  .ok {{ opacity: 0; animation: ok {T}s infinite; transform-box: view-box; transform-origin: 548px 128px; }}
  .steam path {{ animation: steam 2.4s ease-in-out infinite; }}
  .steam path:nth-child(2) {{ animation-delay: .8s; }}
  @keyframes bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-2px); }} }}
  @keyframes tapl {{ from {{ transform: rotate(0); }} to {{ transform: rotate(-2.5deg); }} }}
  @keyframes tapr {{ from {{ transform: rotate(0); }} to {{ transform: rotate(-2.5deg); }} }}
  @keyframes blink {{ 0%, 60%, 63%, 100% {{ transform: translate(16px, 14px) scaleY(1); }} 61.5% {{ transform: translate(16px, 14px) scaleY(.08); }} }}
  @keyframes cur {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
  @keyframes ok {{ 0%, 68% {{ opacity: 0; transform: scale(.6); }} 72% {{ opacity: 1; transform: scale(1.08); }} 75%, 90% {{ opacity: 1; transform: scale(1); }} 95%, 100% {{ opacity: 0; transform: scale(1); }} }}
  @keyframes steam {{ 0% {{ opacity: 0; transform: translateY(6px); }} 40% {{ opacity: .5; }} 100% {{ opacity: 0; transform: translateY(-14px); }} }}
  {''.join(styles)}
</style>
<rect width="640" height="400" fill="url(#glow)"/>
<rect width="640" height="400" fill="url(#dots)"/>{NIGHT_BG}
<path d="M-40 330 C 140 250, 300 380, 420 300 S 600 140, 700 190" fill="none" stroke="#fff" stroke-opacity=".05" stroke-width="44" stroke-linecap="round"/>

<!-- D -->
<g class="d">
  <g transform="translate(62 96) scale(.5)">
    <use href="#h" fill="#fff" mask="url(#face)"/>
    {body}
  </g>{HAT}
</g>

<!-- desk -->
<rect x="0" y="336" width="640" height="64" fill="#1f1c24"/>
<rect x="0" y="336" width="640" height="3" fill="#2a2630"/>

<!-- laptop -->
<path d="M300 336 L 608 336 L 590 326 L 318 326 Z" fill="#c9c6cf"/>
<rect x="296" y="334" width="316" height="5" rx="2.5" fill="#a9a6b0"/>
<rect x="330" y="150" width="262" height="176" rx="10" fill="#2a2630"/>
<rect x="338" y="158" width="246" height="160" rx="4" fill="#0e0d11"/>
<circle cx="350" cy="168" r="3" fill="#ff5f57"/><circle cx="360" cy="168" r="3" fill="#febc2e"/><circle cx="370" cy="168" r="3" fill="#28c840"/>
{''.join(lines)}
<rect class="cursor" x="{x0}" y="{y0 + len(code) * lh}" width="7" height="10" fill="#f4f2f6"/>

<!-- arms on the keyboard -->
<g class="arm l"><path d="M128 282 C 170 318, 260 338, 352 332" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round"/><circle cx="354" cy="331" r="10" fill="#fff"/></g>
<g class="arm r"><path d="M222 262 C 280 282, 350 328, 420 332" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round"/><circle cx="422" cy="331" r="10" fill="#fff"/></g>

<!-- tests passed -->
<g class="ok">
  <rect x="482" y="112" width="132" height="32" rx="16" fill="{'#FF7A1A' if NIGHT else '#E50339' if XMAS else '#03A59A'}"/>
  <path d="M498 128 l6 6 l12 -12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="524" y="133" font-family="Ubuntu, Segoe UI, sans-serif" font-size="14" font-weight="700" fill="#fff">{'no bugs!' if NIGHT else 'shipped!' if XMAS else 'tests pass'}</text>
</g>

{MUG}
</svg>
'''
open(sys.argv[2], 'w').write(svg)
print(len(svg))

"""Generates every animated SVG used by the profile README.

Edit the text below, then run:  python build_assets.py
No third-party packages needed.
"""
import math
import random
import re
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]  # the repository root
ASSETS = ROOT / "assets"

# carbon black with commit green; amber and rust as the other syntax colours
BG0, BG1 = "#0A0C0B", "#141916"
INK, MUTED = "#E2E9E4", "#8B968F"
GREEN, TEAL, AMBER, RUST, STEEL = "#2EA043", "#178A74", "#C98A1C", "#C4533A", "#6C7872"
BRIGHT = "#3FC95F"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"
C30 = math.cos(math.radians(30))


# ---------------------------------------------------------------- helpers
def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, size=18, fill=INK, weight=400, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def poly(points, fill, stroke="none", sw=1, extra=""):
    return f'<polygon points="{pts(points)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def iso(x, y, z=0, cx=0, cy=0):
    return (cx + (x - y) * C30, cy + (x + y) * 0.5 - z)


def svg(w, h, body, css="", defs="", label="", panel=True):
    bg = ""
    if panel:
        defs += (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
                 f'<stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/></linearGradient>'
                 f'<clipPath id="panel"><rect width="{w}" height="{h}" rx="22"/></clipPath>')
        body = (f'<g clip-path="url(#panel)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{body}</g>'
                f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="21.5" fill="none" '
                f'stroke="#FFFFFF" stroke-opacity="0.10" stroke-width="1.5"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}" font-family="{FONT}">'
            f'<title>{esc(label)}</title><defs>{defs}</defs>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'{body}</svg>')


def save(name, content, folder=ASSETS):
    folder.mkdir(parents=True, exist_ok=True)
    minidom.parseString(content)  # fail loudly on malformed XML
    (folder / name).write_text(content, encoding="utf-8")


def glow(i, color, opacity=0.35):
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{color}" stop-opacity="{opacity}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def stars(w, h, n, seed):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        out.append(f'<circle class="tw" cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" '
                   f'r="{r.uniform(0.7, 1.9):.1f}" fill="{r.choice([INK, INK, GREEN, AMBER])}" '
                   f'style="animation-delay:-{r.uniform(0, 5):.2f}s"/>')
    return "".join(out)


TWINKLE = ".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.12}50%{opacity:.75}}"


# ---------------------------------------------------------------- hero: a pixel-art developer room
# Everything is drawn on a small "art pixel" grid and scaled up 2.5 times.
CYCLE = 14  # seconds: write the code, run the tests, deploy
WALL, BRICK = "#0E1311", "#161E1A"
WOOD, WOOD_HI, WOOD_LO = "#432A1B", "#7A5031", "#27170D"
METAL, METAL_HI, METAL_LO = "#2C3632", "#4E5C55", "#141A17"
SCREEN, NIGHT = "#060908", "#0B221E"
SKIN, SKIN_LO = "#B57D55", "#8A5A3A"
HAIR, HAIR_HI = "#2B1B11", "#53371F"
DGREEN, DDGREEN, NEON = "#1B6B31", "#0C3318", "#7BEA98"

_GLYPHS = """
A .###. #...# #...# ##### #...# #...# #...#
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .###.
H #...# #...# #...# ##### #...# #...# #...#
I ##### ..#.. ..#.. ..#.. ..#.. ..#.. #####
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# ##..# #.#.# #..## #..## #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
a ..... ..... .###. ....# .#### #...# .####
b #.... #.... #.##. ##..# #...# #...# ####.
c ..... ..... .###. #.... #.... #...# .###.
d ....# ....# .##.# #..## #...# #...# .####
e ..... ..... .###. #...# ##### #.... .###.
f ..##. .#..# .#... ###.. .#... .#... .#...
g ..... ..... .#### #...# #...# .#### ....# .###.
h #.... #.... #.##. ##..# #...# #...# #...#
i ..#.. ..... .##.. ..#.. ..#.. ..#.. .###.
l .##.. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
m ..... ..... ##.#. #.#.# #.#.# #...# #...#
n ..... ..... #.##. ##..# #...# #...# #...#
o ..... ..... .###. #...# #...# #...# .###.
p ..... ..... ####. #...# #...# ####. #.... #....
r ..... ..... #.##. ##..# #.... #.... #....
s ..... ..... .#### #.... .###. ....# ####.
t .#... .#... ###.. .#... .#... .#..# ..##.
u ..... ..... #...# #...# #...# #..## .##.#
v ..... ..... #...# #...# #...# .#.#. ..#..
w ..... ..... #...# #...# #.#.# #.#.# .#.#.
x ..... ..... #...# .#.#. ..#.. .#.#. #...#
y ..... ..... #...# #...# #...# .#### ....# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
{ ...## ..#.. ..#.. .#... ..#.. ..#.. ...##
} ##... ..#.. ..#.. ...#. ..#.. ..#.. ##...
" .#.#. .#.#. .#.#. ..... ..... ..... .....
; ..... ..... ..#.. ..... ..... ..#.. ..#.. .#...
, ..... ..... ..... ..... ..... ..#.. ..#.. .#...
. ..... ..... ..... ..... ..... .##.. .##..
: ..... .##.. .##.. ..... .##.. .##.. .....
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
= ..... ..... ##### ..... ##### ..... .....
- ..... ..... ..... ##### ..... ..... .....
B ####. #...# #...# ####. #...# #...# ####.
Q .###. #...# #...# #...# #.#.# #..#. .##.#
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Z ##### ....# ...#. ..#.. .#... #.... #####
j ...#. ..... ..##. ...#. ...#. ...#. #..#. .##..
k #.... #.... #..#. #.#.. ##... #.#.. #..#.
q ..... ..... .##.# #..## #...# .#### ....# ....#
z ..... ..... ##### ...#. ..#.. .#... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
' ..#.. ..#.. ..... ..... ..... ..... .....
/ ....# ....# ...#. ..#.. .#... #.... #....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
"""
PIXEL_FONT = {line[0]: line[2:].split() for line in _GLYPHS.strip().splitlines()}
PIXEL_FONT[" "] = []


def shape(pixels, color, extra=""):
    rows = {}
    for x, y in pixels:
        rows.setdefault(y, set()).add(x)
    d = []
    for y in sorted(rows):
        xs, start = sorted(rows[y]), 0
        for i in range(1, len(xs) + 1):
            if i == len(xs) or xs[i] != xs[i - 1] + 1:
                width = xs[i - 1] - xs[start] + 1
                d.append(f"M{xs[start]} {y}h{width}v1h-{width}z")
                start = i
    return f'<path d="{"".join(d)}" fill="{color}" {extra}/>'


def B(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def sprite(art, colors, x, y):
    """art: rows separated by spaces; each letter is a colour key, '.' is empty."""
    buckets = {}
    for j, row in enumerate(art.split()):
        for i, c in enumerate(row):
            if c != ".":
                buckets.setdefault(colors[c], set()).add((x + i, y + j))
    return "".join(shape(p, color) for color, p in buckets.items())


def letters(s, x, y, scale=1):
    pixels = set()
    for i, char in enumerate(s):
        for j, row in enumerate(PIXEL_FONT[char]):
            for k, c in enumerate(row):
                if c == "#":
                    for dx in range(scale):
                        for dy in range(scale):
                            pixels.add((x + (i * 6 + k) * scale + dx, y + j * scale + dy))
    return pixels


def ptext(s, x, y, color, scale=1, extra=""):
    return shape(letters(s, x, y, scale), color, extra)


def text_width(s, scale=1):
    return len(s) * 6 * scale - scale


def centred(s, cx, y, color, scale=1, shadow=None):
    x = cx - text_width(s, scale) // 2
    under = ptext(s, x + 1, y + 1, shadow, scale) if shadow else ""
    return under + ptext(s, x, y, color, scale)


def disc(cx, cy, r):
    return {(x, y) for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * .6}


def stroke_px(x0, y0, x1, y1, t):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    return {(round(x0 + (x1 - x0) * i / steps) + dx, round(y0 + (y1 - y0) * i / steps) + dy)
            for i in range(steps + 1) for dx in range(t) for dy in range(t)}


def timeline(attr, frames, tag="animate", extra=""):
    """frames: (time 0..1, value) pairs across one CYCLE."""
    times = ";".join(f"{t:.4f}" for t, _ in frames)
    values = ";".join(str(v) for _, v in frames)
    return (f'<{tag} attributeName="{attr}" {extra} values="{values}" keyTimes="{times}" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/>')


def shown(at, until=0.955):
    return timeline("opacity", [(0, 0), (at, 1), (until, 0)], extra='calcMode="discrete"')


def two_frames(a, b, period=.5, delay=0):
    style = f'style="animation-duration:{period}s;animation-delay:-{delay}s"'
    return f'<g class="fa" {style}>{a}</g><g class="fb" {style}>{b}</g>'


# ---------- wall decorations
def bricks(w, h):
    r = random.Random(3)
    pixels = set()
    for row, y in enumerate(range(8, h, 9)):
        for x in range((row % 2) * 10, w, 21):
            if r.random() < .2:
                pixels |= {(x + i, y) for i in range(13)} | {(x, y - j) for j in range(1, 5)}
    return B(0, 0, w, h, WALL) + shape(pixels, BRICK)


def string_lights(y):
    out, wire = [], set()
    for x in range(480):
        wire.add((x, y + round(5 * math.sin(math.pi * (x % 60) / 60))))
    out.append(shape(wire, METAL))
    colors = (BRIGHT, AMBER, RUST, TEAL)
    for i, x in enumerate(range(8, 480, 15)):
        by = y + round(5 * math.sin(math.pi * (x % 60) / 60)) + 1
        color = colors[i % 4]
        out.append(f'<g class="bulb" style="animation-delay:-{(i % 6) * .4:.1f}s">'
                   f'<circle cx="{x + 1}" cy="{by + 2}" r="6" fill="{color}" opacity=".16"/>'
                   + B(x, by, 2, 1, METAL_HI) + B(x - 1, by + 1, 4, 3, color) + B(x, by + 4, 2, 1, color) + "</g>")
    return "".join(out)


def neon_code(x, y):
    strokes = ((18, 0, 2, 15), (2, 15, 18, 30), (41, -2, 28, 32), (51, 0, 67, 15), (67, 15, 51, 30))
    tube, core = set(), set()
    for x0, y0, x1, y1 in strokes:
        tube |= stroke_px(x + x0, y + y0, x + x1, y + y1, 4)
        core |= stroke_px(x + x0 + 1, y + y0 + 1, x + x1 + 1, y + y1 + 1, 1)
    return (f'<ellipse cx="{x + 36}" cy="{y + 17}" rx="62" ry="40" fill="url(#neonglow)"/>'
            f'<g class="neon">{shape(tube, BRIGHT)}{shape(core, NEON)}</g>')


def shelf(x, y, w):
    out = B(x, y, w, 1, WOOD_HI) + B(x, y + 1, w, 3, WOOD) + B(x, y + 4, w, 1, WOOD_LO)
    for bx in (x + 7, x + w - 10):
        out += B(bx, y + 5, 3, 5, METAL) + B(bx + 3, y + 5, 2, 2, METAL)
    return out


ROBOT = (".....a..... .....m..... ..mmmmmmm.. ..mGGmGGm.. ..mGGmGGm.. ..mmmmmmm.. ..mkkkkkm.. ....mmm.... "
         ".MMMMMMMMM. .M.MaaaM.M. .M.MMMMM.M. ...MM.MM... ...MM.MM... ..kkk.kkk..")
BUG = ("..k.......k.. ...k.....k... ....rrrrr.... .krrwrrrwrrk. ..rrkrrrkrr.. .krrrrrrrrrk. ..rRrrrrrRr.. "
       ".k.RRRRRRR.k. .....k.k.....")
FLOPPY = ("ttttttttt.. ttwwwwwwtt. ttwwwwkwttt ttwwwwwwttt ttttttttttt ttttttttttt ttwwwwwwwtt ttwaaaaawtt "
          "ttwwwwwwwtt ttwaaaaawtt ttwwwwwwwtt")
CACTUS = ("....g.... ...gGg... .g.gGg... gGggGg.g. gGgGGgGg. .ggGGgGg. ...GGgg.. ...GGg... ...gGg... "
          ".rrrrrrr. .RRRRRRR. ..rrrrr.. ..rrrrr.. ..RRRRR..")
PLANT = ("......g........ ..g..gGg...g... .gGg.gGg..gGg.. .gGGggGg.gGGg.. ..gGGgGggGGg... ...gGGGGGGg..g. "
         ".g..gGGGGg..gG. gGg..gGGg..gGg. .gGGggGGggGGg.. ..ggGGGGGGgg... ....gGGGg...... ..aaaaaaaaaaa.. "
         "..AAAAAAAAAAA.. ...aaaaaaaaa... ...aaaaaaaaa... ....AAAAAAA....")
TROPHY = ("aaaaaaaaaaa a.aaaaaaa.a a.aawaaaa.a .aaawaaaaa. ...aaaaa... ....aaa.... .....a..... .....a..... "
          "....aaa.... ...AAAAA... ..kkkkkkk.. ..kkaaakk.. ..kkkkkkk..")


def figure_colors():
    return {"a": AMBER, "A": "#8A5E12", "m": METAL_HI, "M": METAL, "G": BRIGHT, "g": GREEN, "k": "#050706",
            "r": RUST, "R": "#7C3224", "t": TEAL, "w": INK}


def shelves():
    c = figure_colors()
    cactus = dict(c, g=BRIGHT, G=GREEN)
    out = [shelf(96, 150, 104), sprite(ROBOT, c, 101, 136), sprite(BUG, c, 119, 141),
           sprite(FLOPPY, c, 140, 139), sprite(CACTUS, cactus, 158, 136)]
    for i, (bw, color) in enumerate(((20, RUST), (18, TEAL), (16, AMBER))):
        out.append(B(172 + i, 147 - i * 3, bw, 3, color) + B(174 + i, 148 - i * 3, bw - 4, 1, INK, 'opacity=".25"'))
    out += [shelf(276, 146, 76), sprite(PLANT, dict(c, g=GREEN, G=DGREEN, a=RUST, A="#7C3224"), 279, 130),
            sprite(TROPHY, c, 297, 133)]
    x = 312
    for bw, bh, color in ((4, 15, GREEN), (5, 17, RUST), (3, 13, AMBER), (5, 16, METAL_HI), (4, 14, TEAL)):
        out.append(B(x, 146 - bh, bw, bh, color) + B(x, 148 - bh, bw, 1, "#000000", 'opacity=".45"'))
        x += bw + 1
    # a little colour cube
    for i, color in enumerate((GREEN, RUST, AMBER, TEAL, GREEN, RUST, AMBER, TEAL, GREEN)):
        out.append(B(339 + (i % 3) * 3, 137 + (i // 3) * 3, 3, 3, color) + B(341 + (i % 3) * 3, 137 + (i // 3) * 3, 1, 3, "#050706"))
    return "".join(out)


def drone(x, y):
    body = sprite("..k...........k.. ..k...........k.. .kkmmmmmmmmmmmkk. ....mMMMMMMMm.... ....mMGGGGGMm.... "
                  "....mMGwGGGMm.... ....mMMMMMMMm.... .....mmmmmmm..... .......a.a.......", figure_colors(), x, y)
    wide = B(x - 1, y - 1, 8, 1, MUTED) + B(x + 11, y - 1, 8, 1, MUTED)
    slim = B(x + 1, y - 1, 4, 1, MUTED) + B(x + 13, y - 1, 4, 1, MUTED)
    return f'<g class="hover">{body}{two_frames(wide, slim, .18)}</g>'


def poster(x, y):
    rocket = ("....w.... ...www... ..wwwww.. ..wtttw.. ..wtttw.. ..wwwww.. ..wwwww.. .rwwwwwr. rrwwwwwrr "
              "rr.kkk.rr")
    flame_a = sprite("aaa .a.", figure_colors(), x + 24, y + 23)
    flame_b = sprite("a.a a.a", figure_colors(), x + 24, y + 23)
    return (B(x - 1, y - 1, 56, 33, "#050706") + B(x, y, 54, 31, METAL_HI) + B(x + 1, y + 1, 52, 29, DDGREEN)
            + centred("SHIP IT!", x + 27, y + 3, INK, 1, "#04180A")
            + sprite(rocket, figure_colors(), x + 21, y + 13) + two_frames(flame_a, flame_b, .3))


def night_window(cx, cy, r):
    inside = disc(cx, cy, r)
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{r + 26}" ry="{r + 22}" fill="url(#moonglow)"/>',
           shape(disc(cx, cy, r + 4), METAL_LO), shape(disc(cx, cy, r + 2), METAL_HI), shape(inside, NIGHT)]
    out.append(shape(disc(cx - 12, cy - 13, 7) - disc(cx - 8, cy - 16, 7), "#D6A23E"))
    rnd = random.Random(12)
    for _ in range(18):
        x, y = rnd.randint(cx - r + 5, cx + r - 5), rnd.randint(cy - r + 5, cy)
        out.append(B(x, y, 1, 1, INK, f'class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s"'))
    out.append(f'<g class="shoot">{shape(stroke_px(cx + 22, cy - 22, cx + 30, cy - 26, 1), NEON)}</g>')
    city, lit, blink = set(), set(), set()
    x = cx - r
    for width, height in ((9, 17), (8, 28), (11, 20), (7, 34), (10, 23), (9, 30), (12, 16)):
        top = cy + r - height
        city |= {(i, j) for i in range(x, x + width) for j in range(top, cy + r + 1)} & inside
        for i in range(x + 1, x + width - 2, 4):
            for j in range(top + 3, cy + r - 2, 5):
                if rnd.random() < .42:
                    target = blink if rnd.random() < .25 else lit
                    target |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)} & inside
        x += width
    out += [shape(city, "#06100E"), shape(lit, AMBER), shape(blink, AMBER, 'class="bulb"')]
    bars = {(i, j) for i in (cx, cx + 1) for j in range(cy - r, cy + r + 1)}
    bars |= {(i, j) for j in (cy, cy + 1) for i in range(cx - r, cx + r + 1)}
    out.append(shape(bars & inside, METAL_HI))
    out.append(B(cx - r - 8, cy + r + 3, 2 * r + 16, 2, WOOD_HI) + B(cx - r - 8, cy + r + 5, 2 * r + 16, 3, WOOD))
    return "".join(out)


def cat(x, y):
    """x, y: top left; the cat sits on the window sill and swishes its tail."""
    c = {"a": "#C07A22", "A": "#8A5214", "k": "#0A0D0B", "p": RUST, "w": INK, "G": BRIGHT}
    body = sprite(".a.......a. .aa.....aa. .aaaAaAaaa. .aaaaAaaaa. .aGkaaaGka. .aaaapaaaa. ..aawwwaa.. "
                  "...aaaaa... ..aAaaaAa.. .aaAaaaAaa. .aaaaaaaaa. .aAaaaaaAa. .wwaaaaaww.", c, x, y)
    lids = B(x + 2, y + 4, 2, 1, "#8A5214") + B(x + 7, y + 4, 2, 1, "#8A5214")
    tail_a = sprite("aa... .aa.. .aa.. .Aa.. ..aa. ..aa. ...Aa ...aa ..aa. .aa..", c, x + 9, y + 12)
    tail_b = sprite("aa... .aa.. .aa.. .Aa.. .aa.. .aa.. .Aa.. aa... .aa.. ..aa.", c, x + 9, y + 12)
    return body + f'<g class="blinkeye">{lids}</g>' + two_frames(tail_a, tail_b, 1.6)


# ---------- screens
CODE = [
    [("async function ", RUST), ("myDay", BRIGHT), ("() {", MUTED)],
    [("  await ", RUST), ("make", BRIGHT), ("(", MUTED), ('"coffee"', AMBER), (");", MUTED)],
    [("  const ", RUST), ("app = ", INK), ("build", BRIGHT), ("(idea, ai);", MUTED)],
    [("  const ", RUST), ("ctx = ", INK), ("await ", RUST), ("retrieve", BRIGHT), ("(app);", MUTED)],
    [("  await ", RUST), ("test", BRIGHT), ("(app, ctx);", MUTED)],
    [("  ", INK), ("ship", BRIGHT), ("(app, { fast: ", MUTED), ("true", AMBER), (" });", MUTED)],
    [("}", MUTED)],
]

# a 3x5 font for the code on the monitor (a sixth row holds descenders)
_SMALL = """
a ... ##. .## #.# ###
b #.. ##. #.# #.# ##.
c ... .## #.. #.. .##
d ..# .## #.# #.# .##
e ... .## ### #.. .##
f .## .#. ### .#. .#.
g ... .## #.# .## ..# ##.
h #.. ##. #.# #.# #.#
i .#. ... .#. .#. .#.
k #.. #.# ##. ##. #.#
l ##. .#. .#. .#. ###
m ... ### ### #.# #.#
n ... ##. #.# #.# #.#
o ... .#. #.# #.# .#.
p ... ##. #.# #.# ##. #..
r ... #.# ##. #.. #..
s ... .## ##. .## ##.
t .#. ### .#. .#. .##
u ... #.# #.# #.# ###
v ... #.# #.# #.# .#.
w ... #.# #.# ### ###
x ... #.# .#. .#. #.#
y ... #.# #.# .## ..# ##.
D ##. #.# #.# #.# ##.
1 .#. ##. .#. .#. ###
2 ##. ..# .#. #.. ###
3 ##. ..# .#. ..# ##.
4 #.# #.# ### ..# ..#
5 ### #.. ##. ..# ##.
6 .## #.. ### #.# ###
7 ### ..# .#. .#. .#.
( .#. #.. #.. #.. .#.
) .#. ..# ..# ..# .#.
{ .## .#. #.. .#. .##
} ##. .#. ..# .#. ##.
" #.# #.# ... ... ...
; ... .#. ... .#. #..
, ... ... ... .#. #..
. ... ... ... ... .#.
: ... .#. ... .#. ...
= ... ### ... ### ...
> #.. .#. ..# .#. #..
"""
SMALL_FONT = {line[0]: line[2:].split() for line in _SMALL.strip().splitlines()}
SMALL_FONT[" "] = []


def small(s, x, y, color):
    pixels = {(x + i * 4 + k, y + j) for i, char in enumerate(s)
              for j, row in enumerate(SMALL_FONT[char]) for k, c in enumerate(row) if c == "#"}
    return shape(pixels, color)


def main_monitor():
    x, y, w, h = 130, 156, 220, 80
    defs, out = [], []
    out.append(f'<ellipse cx="240" cy="196" rx="185" ry="92" fill="url(#screenglow)"/>')
    out.append(B(232, 236, 16, 6, METAL) + B(244, 236, 4, 6, METAL_LO) + B(214, 242, 52, 2, METAL_HI))
    out.append(B(x + 1, y - 1, w - 2, h + 2, "#050706") + B(x, y, w, h, METAL) + B(x + 1, y, w - 2, 1, METAL_HI)
               + B(x, y + h - 2, w, 2, METAL_LO) + B(x + 4, y + 4, w - 8, h - 10, SCREEN))
    # title bar with two tabs
    out.append(B(134, 160, 212, 9, "#141B17"))
    out += [B(137 + i * 6, 163, 3, 3, color) for i, color in enumerate((RUST, AMBER, GREEN))]
    out.append(B(172, 161, 49, 8, SCREEN) + small("himanshu.ts", 175, 162, INK) + B(172, 168, 49, 1, BRIGHT)
               + small("agent.ts", 227, 162, "#55635B"))
    # file explorer
    out.append(B(134, 169, 38, 50, "#0B100E") + B(134, 198, 38, 7, "#16261C"))
    for i, (indent, name) in enumerate(((0, "src"), (3, "agent"), (3, "rag"), (3, "graph"), (3, "himanshu"),
                                        (0, "tests"), (0, "readme"))):
        out.append(small(name, 136 + indent, 171 + i * 7, BRIGHT if name == "himanshu" else "#66756C"))
    # code, typed line by line
    left, pitch = 183, 7
    total = sum(len(s) for line in CODE for s, _ in line)
    t, span = 0.02, 0.54
    cursor_x, cursor_y = [(0, left)], [(0, 171)]
    for i, line in enumerate(CODE):
        ly, chars = 171 + i * pitch, sum(len(s) for s, _ in line)
        step = span / total
        widths = [(0, 0)] + [(t + step * (k + 1), 4 * (k + 1)) for k in range(chars)] + [(.965, 0)]
        defs.append(f'<clipPath id="ln{i}"><rect x="{left}" y="{ly}" width="{4 * chars}" height="6">'
                    + timeline("width", widths, extra='calcMode="discrete"') + "</rect></clipPath>")
        col, coloured = 0, []
        for s, color in line:
            coloured.append(small(s, left + col * 4, ly, color))
            col += len(s)
        out.append(small(str(i + 1), 176, ly, "#3F4B45") + f'<g clip-path="url(#ln{i})">{"".join(coloured)}</g>')
        if i:
            cursor_x.append((t, left))
            cursor_y.append((t, ly))
        cursor_x += [(t + step * (k + 1), left + 4 * (k + 1)) for k in range(chars - 1)]
        cursor_x.append((t + step * chars - .0002, left + 4 * chars))
        t += step * chars
    out.append(f'<rect class="cur" x="{left + 4}" y="{171 + 6 * pitch}" width="3" height="5" fill="{BRIGHT}">'
               + timeline("x", cursor_x, extra='calcMode="discrete"')
               + timeline("y", cursor_y, extra='calcMode="discrete"') + "</rect>")
    # minimap
    out.append(B(325, 171, 20, 24, "#FFFFFF", 'opacity=".05"'))
    for i, line in enumerate(CODE):
        col = 0
        for s, color in line:
            if s.strip():
                out.append(B(327 + col // 2, 173 + i * 3, max(1, len(s) // 2), 2, color, 'opacity=".75"'))
            col += len(s)
    # terminal
    out.append(B(134, 219, 212, 1, METAL))
    out.append(f'<g>{shown(.62)}{small("> tests passed. deploying...", 176, 222, BRIGHT)}</g>')
    out.append(B(134, 160, 212, 70, "url(#scan)"))
    out.append(B(238, 232, 4, 2, BRIGHT, 'class="bulb"'))
    return "".join(defs), "".join(out)


def logs_screen():
    r = random.Random(9)
    rows = []
    pattern = []
    for i in range(12):
        x, bits = 18 + r.choice((0, 0, 4)), []
        while x < 48:
            width = r.randint(3, 11)
            bits.append((x, min(width, 52 - x), r.choice((MUTED, MUTED, BRIGHT, GREEN, AMBER, RUST, TEAL))))
            x += width + 3
        pattern.append(bits)
    for i in range(30):
        for x, width, color in pattern[i % 12]:
            rows.append(B(x, 192 + i * 4, width, 2, color))
    return (B(11, 177, 48, 66, "#050706") + B(12, 178, 46, 64, METAL) + B(13, 178, 44, 1, METAL_HI)
            + B(15, 181, 40, 58, SCREEN) + B(15, 181, 40, 7, "#141B17") + B(18, 183, 3, 3, BRIGHT, 'class="bulb"')
            + B(24, 184, 18, 1, MUTED) + B(31, 242, 8, 2, METAL_HI)
            + '<clipPath id="logclip"><rect x="15" y="190" width="40" height="48"/></clipPath>'
            + f'<g clip-path="url(#logclip)"><g class="scroll">{"".join(rows)}</g></g>'
            + B(15, 181, 40, 58, "url(#scan)"))


def game_tv():
    """An original little platform game: a robot hopping over bugs."""
    c = figure_colors()
    out = [shape(stroke_px(84, 204, 74, 192, 1) | stroke_px(98, 204, 110, 190, 1), METAL_HI),
           B(73, 191, 2, 2, RUST), B(109, 189, 2, 2, RUST),
           B(63, 203, 60, 41, "#050706"), B(64, 204, 58, 40, "#5B3522"), B(65, 204, 56, 1, "#8A5537"),
           B(67, 207, 44, 33, "#1A100A"), B(69, 209, 40, 29, NIGHT)]
    for ky in (211, 219):
        out.append(B(113, ky, 6, 6, METAL_LO) + B(115, ky + 1, 2, 3, METAL_HI))
    out += [B(113, 229 + i * 3, 6, 1, "#2A170D") for i in range(4)]
    clip = '<clipPath id="tvclip"><rect x="69" y="209" width="40" height="29"/></clipPath>'
    hills = shape(disc(79, 236, 9) | disc(102, 238, 12), "#10362F")
    cloud = B(95, 213, 8, 2, "#1F4A41") + B(97, 211, 4, 2, "#1F4A41")
    coin = two_frames(B(90, 215, 4, 5, AMBER) + B(91, 216, 2, 3, "#8A5E12"), B(91, 215, 2, 5, AMBER), .5)
    ground = [B(69, 232, 48, 6, WOOD), B(69, 231, 48, 1, BRIGHT)]
    ground += [B(69 + i * 8, 233, 1, 5, WOOD_LO) + B(73 + i * 8, 235, 2, 1, WOOD_HI) for i in range(6)]
    hero_bot = sprite("..G.... .mmmmm. .mGmGm. .mmmmm. ..aaa.. .aaaaa. ..a.a.. ..k.k..", c, 74, 223)
    bug = sprite("k...k .rrr. rwrwr rrrrr k.k.k", c, 108, 226)
    out.append(clip + f'<g clip-path="url(#tvclip)">{hills}{cloud}{coin}<g class="ground">{"".join(ground)}</g>'
                      f'<g class="obstacle">{bug}</g><g class="jump">{hero_bot}</g>{B(69, 209, 40, 29, "url(#scan)")}</g>')
    return "".join(out)


# ---------- things on the desk
def keyboard():
    r = random.Random(5)
    out = [B(235, 243, 66, 8, "#050706"), B(236, 243, 64, 7, METAL), B(237, 243, 62, 1, METAL_HI)]
    for row in range(2):
        for k in range(19):
            x, y = 239 + k * 3 + row, 245 + row * 2
            out.append(B(x, y, 2, 1, MUTED))
            if r.random() < .28:
                out.append(B(x, y, 2, 1, BRIGHT, f'class="bulb" style="animation-duration:.9s;animation-delay:-{r.random():.2f}s"'))
    out.append(B(257, 249, 24, 1, MUTED))
    return "".join(out)


def developer():
    hoodie, hoodie_hi, hoodie_lo = DGREEN, GREEN, "#10431F"
    out = []
    # torso and hood
    for y, half in ((232, 9), (233, 12), (234, 14), (235, 15), (236, 16)):
        out.append(B(326 - half, y, half * 2, 1, hoodie))
    out.append(B(309, 237, 34, 32, hoodie) + B(309, 237, 2, 32, hoodie_hi) + B(341, 237, 2, 32, hoodie_lo)
               + B(317, 232, 18, 6, hoodie_lo) + B(319, 238, 14, 2, hoodie_lo) + B(317, 232, 18, 1, hoodie_hi))
    # arm reaching to the keyboard, two typing frames
    arm = stroke_px(309, 238, 303, 252, 5) | stroke_px(303, 251, 291, 245, 4)
    edge = stroke_px(309, 237, 303, 251, 1) | stroke_px(303, 250, 292, 244, 1)
    hand_a = sprite(".ss. ssss Ssss", {"s": SKIN, "S": SKIN_LO}, 287, 243)
    hand_b = sprite(".... .ss. ssss", {"s": SKIN, "S": SKIN_LO}, 287, 243)
    out.append(shape(arm, hoodie) + shape(edge, hoodie_hi) + two_frames(hand_a, hand_b, .34))
    # head: messy hair, glasses, headphones
    head = ("........hhhh..hh........ ......hhhhhhhhhhhh...... ....hhhhHHhhhhhhhhhh.... ...hhhHHHhhhhhhhHhhhh... "
            "..hhhHHhhhhhhhhhHHhhhh.. ..hhHhhhhhhhhhhhhHhhhh.. .hhhhhhhhhHHhhhhhhhhhhh. .hhhhhhhhHHhhhhhhhhhhhh. "
            ".hhhHhhhhhhhhhhhhhHhhhh. .hhHHhhhhhhhhhhhhHHhhhh. .shhhhhhhhhhhhhhhhhhhhs. gsshhhhhhhhhhhhhhhhhhss. "
            ".sshhhhhhhhHhhhhhhhhhss. ..shhhhhhhhhhhhhhhhhhs.. ...hhhhhhhhhhhhhhhhhh... ....shhhhhhhhhhhhhhs.... "
            "......hhhhhhhhhhhh...... ........sssssssss....... ........SSSSSSSSS.......")
    c = {"h": HAIR, "H": HAIR_HI, "s": SKIN, "S": SKIN_LO, "g": INK}
    hx, hy = 314, 212
    hair = {(hx + i, hy + j) for j, row in enumerate(head.split()[:16]) for i, ch in enumerate(row) if ch in "hH"}
    rim = shape({(x, y) for x, y in hair if (x, y - 1) not in hair}, "#5E8F62")  # light from the screen
    phones = shape(stroke_px(313, 224, 313, 214, 2) | stroke_px(313, 214, 319, 208, 2)
                   | stroke_px(319, 208, 331, 208, 2) | stroke_px(331, 208, 337, 214, 2)
                   | stroke_px(337, 214, 337, 224, 2), METAL_HI)
    cups = "".join(B(x, 219, 5, 11, METAL) + B(x, 219, 5, 1, METAL_HI) + B(x + 2, 221, 1, 7, BRIGHT, 'class="bulb"')
                   for x in (311, 336))
    out.append(f'<g class="nod">{sprite(head, c, hx, hy)}{rim}{phones}{cups}</g>')
    # chair, nearest to the viewer
    out.append(B(310, 248, 32, 1, METAL_HI) + B(308, 249, 36, 27, "#171E1B") + B(310, 276, 32, 2, "#171E1B")
               + B(308, 249, 2, 27, METAL_HI) + B(342, 249, 2, 27, METAL_LO)
               + B(314, 252, 2, 24, GREEN) + B(336, 252, 2, 24, GREEN) + B(319, 254, 14, 8, METAL_LO))
    out += [B(x, y, 1, 1, METAL) for x in range(319, 334, 3) for y in range(265, 275, 3)]
    out.append(B(304, 268, 8, 3, METAL_HI) + B(340, 268, 8, 3, METAL_HI) + B(306, 271, 3, 7, METAL)
               + B(343, 271, 3, 7, METAL) + B(306, 278, 40, 4, METAL) + B(323, 282, 6, 10, METAL_HI)
               + shape(stroke_px(324, 290, 309, 295, 2) | stroke_px(326, 290, 341, 295, 2), METAL)
               + B(306, 296, 5, 3, METAL_HI) + B(341, 296, 5, 3, METAL_HI) + B(324, 294, 4, 4, METAL_HI))
    return "".join(out)


def mug():
    steam = "".join(
        f'<g class="steam" style="animation-delay:-{i * .8}s">{sprite(".w w. .w w. .w", {"w": "#7D8A83"}, x, 224)}</g>'
        for i, x in enumerate((392, 395, 398)))
    return (B(390, 233, 11, 11, RUST) + B(390, 233, 11, 1, "#E06A4E") + B(391, 234, 9, 2, "#2A170D")
            + B(398, 236, 3, 8, "#8E3826") + B(401, 235, 3, 1, RUST) + B(403, 236, 1, 4, RUST) + B(401, 240, 2, 1, RUST)
            + ptext("{", 392, 236, INK) + steam)


def duck():
    art = (".....aaaa.... ....aaaaaa... ....aakaaaoo. ....aaaaaaooo .....aaaa.... a...aaaaaa... aaaaaAAaaaa.. "
           ".aaaAAAAaaaa. .aaaaAAaaaaa. ..aaaaaaaaa.. ...AAAAAAA...")
    return f'<g class="duck">{sprite(art, {"a": "#D29A1E", "A": "#9A6C0E", "k": "#050706", "o": RUST}, 410, 233)}</g>'


def handheld():
    ball = f'<g class="bounce">{B(362, 234, 2, 2, BRIGHT)}</g>'
    return (B(367, 242, 10, 2, METAL_HI) + B(357, 231, 30, 12, METAL) + B(357, 231, 30, 1, METAL_HI)
            + B(357, 232, 5, 10, RUST) + B(382, 232, 5, 10, TEAL) + B(362, 233, 20, 8, SCREEN) + ball
            + B(358, 234, 3, 1, INK) + B(359, 233, 1, 3, INK) + B(384, 234, 1, 1, INK) + B(384, 238, 1, 1, INK)
            + B(364, 239, 6, 1, AMBER))


def lamp():
    arm = stroke_px(461, 242, 468, 216, 2) | stroke_px(468, 216, 451, 203, 2)
    head = sprite("......mm ....mmMm ..mmMMMm mmMMMMMm mMMMMMMm .mMMMMm. ..aaaa..",
                  {"m": METAL_HI, "M": METAL, "a": "#F0B648"}, 444, 200)
    return (B(452, 242, 18, 2, METAL_HI) + B(456, 240, 10, 2, METAL) + shape(arm, METAL_HI)
            + B(467, 215, 3, 3, MUTED) + head)


def desk():
    r = random.Random(21)
    grain = []
    for _ in range(46):
        x, y = r.randint(0, 470), r.randint(246, 251)
        grain.append(B(x, y, r.randint(8, 34), 1, r.choice((WOOD_LO, "#56361F"))))
    return (B(0, 244, 480, 8, WOOD) + "".join(grain) + B(0, 244, 480, 1, WOOD_HI) + B(0, 252, 480, 6, WOOD_LO)
            + B(0, 252, 480, 1, "#5A3A24"))


def under_desk():
    out = [B(0, 258, 480, 42, "#080B09"), B(0, 297, 480, 3, "#151B18"), B(4, 258, 6, 40, WOOD_LO),
           B(470, 258, 6, 40, WOOD_LO)]
    for path, color in ((((34, 258), (40, 268), (64, 272)), METAL), (((250, 258), (240, 282), (212, 296)), METAL),
                        (((380, 258), (388, 276), (372, 284)), METAL)):
        cable = set()
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            cable |= stroke_px(x0, y0, x1, y1, 1)
        out.append(shape(cable, color))
    # tower with two fans
    out.append(B(17, 263, 34, 35, METAL) + B(17, 263, 34, 1, METAL_HI) + B(20, 266, 24, 29, "#070A08")
               + B(46, 266, 2, 29, BRIGHT, 'class="bulb"'))
    for cy in (274, 287):
        out.append(shape(disc(32, cy, 6), DGREEN) + shape(disc(32, cy, 5), "#0B1410"))
        plus = shape(stroke_px(28, cy, 36, cy, 1) | stroke_px(32, cy - 4, 32, cy + 4, 1), METAL_HI)
        cross = shape(stroke_px(29, cy - 3, 35, cy + 3, 1) | stroke_px(29, cy + 3, 35, cy - 3, 1), METAL_HI)
        out.append(two_frames(plus, cross, .2))
    # server rack
    out.append(B(62, 262, 46, 36, METAL_LO) + B(62, 262, 46, 1, METAL_HI))
    r = random.Random(31)
    for i in range(5):
        y = 265 + i * 6
        out.append(B(65, y, 40, 5, METAL) + B(68, y + 2, 14, 1, METAL_LO))
        for k in range(4):
            color = r.choice((BRIGHT, BRIGHT, AMBER, TEAL))
            out.append(B(88 + k * 4, y + 2, 2, 1, color,
                         f'class="bulb" style="animation-duration:{r.uniform(.7, 2.2):.1f}s;animation-delay:-{r.random():.2f}s"'))
    # books, crate, bin
    for i, (w, color) in enumerate(((38, TEAL), (34, RUST), (36, METAL_HI), (30, AMBER))):
        out.append(B(118 + i * 2, 292 - i * 5, w, 5, color) + B(121 + i * 2, 294 - i * 5, w - 8, 1, "#000000", 'opacity=".4"'))
    out.append(B(166, 275, 24, 23, "#8A5E12") + B(167, 276, 22, 21, AMBER) + B(169, 278, 18, 17, "#8A5E12")
               + ptext("git", 170, 282, INK))
    out.append(B(196, 282, 16, 16, METAL) + B(195, 280, 18, 3, METAL_HI) + B(199, 284, 1, 12, METAL_LO)
               + B(204, 284, 1, 12, METAL_LO) + B(209, 284, 1, 12, METAL_LO) + shape(disc(218, 295, 2), MUTED))
    # right side: console, cartridges, backpack
    out.append(B(356, 284, 40, 14, METAL) + B(356, 284, 40, 1, METAL_HI) + B(361, 289, 14, 2, METAL_LO)
               + B(386, 289, 3, 3, BRIGHT, 'class="bulb"'))
    out.append(B(406, 280, 38, 18, WOOD))
    for i, color in enumerate((GREEN, RUST, AMBER, TEAL, METAL_HI, GREEN, RUST)):
        out.append(B(408 + i * 5, 275 + (i % 3), 4, 18, color) + B(409 + i * 5, 278 + (i % 3), 2, 5, INK, 'opacity=".35"'))
    out.append(B(406, 290, 38, 8, WOOD) + B(406, 290, 38, 1, WOOD_HI))
    out.append(B(450, 276, 18, 22, "#7C3224") + B(453, 273, 12, 3, "#7C3224") + B(453, 286, 12, 9, RUST)
               + B(455, 288, 8, 1, INK, 'opacity=".4"'))
    return "".join(out)


def deployed_popup(x, y):
    bubble = (B(x + 1, y - 1, 60, 17, BRIGHT) + B(x, y, 62, 15, BRIGHT) + B(x + 1, y, 60, 15, "#0D2716")
              + sprite("..b b.b .bb", {"b": BRIGHT}, x + 4, y + 15) + ptext("DEPLOYED!", x + 5, y + 4, INK))
    r = random.Random(44)
    confetti = []
    for i in range(22):
        dx, dy = r.randint(-38, 38), r.randint(-30, -6)
        move = timeline("transform", [(0, "0 0"), (.70, "0 0"), (.76, f"{dx} {dy}"),
                                      (.86, f"{dx + dx // 3} {dy + 26}"), (1, "0 0")],
                        "animateTransform", 'type="translate"')
        fade = timeline("opacity", [(0, 0), (.70, 1), (.86, 0)], extra='calcMode="discrete"')
        confetti.append(f'<rect x="{x + 31}" y="{y}" width="2" height="2" fill="{r.choice((BRIGHT, AMBER, RUST, TEAL))}" '
                        f'opacity="0">{fade}{move}</rect>')
    return "".join(confetti) + f'<g opacity="0">{shown(.70)}{bubble}</g>'


ROOM_DEFS = (glow("neonglow", BRIGHT, .34) + glow("screenglow", GREEN, .27) + glow("moonglow", TEAL, .30)
             + glow("lamp", "#E09A2E", .34)
             + '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F0A93C" stop-opacity=".30"/>'
               '<stop offset="1" stop-color="#F0A93C" stop-opacity="0"/></linearGradient>'
             + '<pattern id="scan" width="2" height="2" patternUnits="userSpaceOnUse">'
               '<rect width="2" height="1" fill="#000000" opacity=".22"/></pattern>')


def room(popup=(352, 186), tv=True):
    defs, monitor = main_monitor()
    motes = "".join(f'<rect class="mote" x="{x}" y="{y}" width="1" height="1" fill="#F0B648" style="animation-delay:-{d}s"/>'
                    for x, y, d in ((438, 226, 0), (448, 234, 2), (430, 238, 4), (455, 222, 6), (442, 216, 7)))
    body = (string_lights(112) + neon_code(14, 127) + shelves() + drone(188, 121) + poster(216, 120)
            + night_window(420, 152, 30) + cat(432, 171) + under_desk() + desk() + logs_screen() + (game_tv() if tv else "")
            + monitor + keyboard() + handheld() + mug() + duck() + lamp()
            + '<polygon points="444,207 452,207 478,244 414,244" fill="url(#cone)"/>'
            + '<ellipse cx="447" cy="244" rx="46" ry="9" fill="url(#lamp)"/>' + motes
            + developer() + deployed_popup(*popup))
    return ROOM_DEFS + defs, body


def big_name(word, x, y, scale):
    face = letters(word, x, y, scale)
    extrusion = {(a + k, b + k) for a, b in face for k in (1, 2, 3)} - face
    upper = {(a, b) for a, b in face if b < y + 4 * scale}
    edge = {(a, b) for a, b in face if (a, b - 1) not in face}
    return face, shape(extrusion, DDGREEN) + shape(upper, BRIGHT) + shape(face - upper, GREEN) + shape(edge, NEON)


def name_block(lines):
    """lines: (word, x, y, scale). Returns (defs, body) with a light sweeping across."""
    faces, bodies = set(), []
    for line in lines:
        face, body = big_name(*line)
        faces |= face
        bodies.append(body)
    top = min(line[2] for line in lines)
    bottom = max(line[2] + 7 * line[3] for line in lines)
    defs = f'<clipPath id="nmclip">{shape(faces, "#000")}</clipPath>'
    sweep = (f'<g clip-path="url(#nmclip)"><g class="sweep"><polygon fill="{INK}" opacity=".55" '
             f'points="-40,{top} -24,{top} -44,{bottom} -60,{bottom}"/></g></g>')
    return defs, "".join(bodies) + sweep


def status_sign(cx, y):
    return (B(cx - 81, y, 162, 15, GREEN) + B(cx - 80, y + 1, 160, 13, DDGREEN)
            + B(cx - 74, y + 5, 5, 5, BRIGHT, 'class="bulb" style="animation-duration:1.4s"')
            + ptext("OPEN TO FULL-TIME ROLES", cx - 63, y + 4, INK))


HERO_CSS = (TWINKLE +
            ".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
            ".fa{animation:fa .5s steps(1) infinite}@keyframes fa{0%{opacity:1}50%{opacity:0}}"
            ".fb{opacity:0;animation:fb .5s steps(1) infinite}@keyframes fb{0%{opacity:0}50%{opacity:1}}"
            ".bulb{animation:bulb 2.4s steps(1) infinite}@keyframes bulb{0%{opacity:1}55%{opacity:.25}}"
            ".neon{animation:neon 6s steps(1) infinite}@keyframes neon{0%{opacity:1}40%{opacity:.4}42%{opacity:1}45%{opacity:.4}47%,100%{opacity:1}}"
            ".hover{animation:hover 2.4s steps(6) infinite alternate}@keyframes hover{to{transform:translateY(6px)}}"
            ".steam{animation:steam 2.4s steps(10) infinite}@keyframes steam{0%{transform:translateY(0);opacity:.85}100%{transform:translateY(-11px);opacity:0}}"
            ".scroll{animation:scroll 5s steps(12) infinite}@keyframes scroll{to{transform:translateY(-48px)}}"
            ".ground{animation:ground .8s steps(8) infinite}@keyframes ground{to{transform:translateX(-8px)}}"
            ".obstacle{animation:obstacle 2s steps(48) infinite}@keyframes obstacle{to{transform:translateX(-46px)}}"
            ".jump{animation:jump 2s steps(20) infinite}@keyframes jump{0%,44%,88%,100%{transform:translateY(0)}66%{transform:translateY(-10px)}}"
            ".nod{animation:nod 1.4s steps(1) infinite}@keyframes nod{50%{transform:translateY(1px)}}"
            ".duck{animation:duck 2.2s steps(1) infinite}@keyframes duck{50%{transform:translateY(-1px)}}"
            ".bounce{animation:bounce 1.8s steps(16) infinite alternate}@keyframes bounce{0%{transform:translate(1px,0)}50%{transform:translate(9px,4px)}100%{transform:translate(17px,1px)}}"
            ".blinkeye{opacity:0;animation:wink 4.2s steps(1) infinite}@keyframes wink{0%{opacity:0}93%{opacity:1}97%{opacity:0}}"
            ".shoot{opacity:0;animation:shoot 7s linear infinite}@keyframes shoot{0%,84%{opacity:0;transform:translate(0,0)}86%{opacity:1}95%,100%{opacity:0;transform:translate(-26px,14px)}}"
            ".mote{animation:mote 8s steps(24) infinite}@keyframes mote{0%,100%{transform:translate(0,0);opacity:0}50%{transform:translate(5px,-12px);opacity:.85}}"
            ".sweep{animation:sweep 7s linear infinite}@keyframes sweep{0%{transform:translateX(0)}40%,100%{transform:translateX(620px)}}")

HERO_LABEL = ("Himanshu Gupta, full stack AI developer, open to full-time roles. A pixel-art developer room at night: "
              "code typing on the main monitor, a developer in headphones, a little platform game, a neon code sign, "
              "shelves of collectibles, a cat on the window sill and a coffee mug.")


def pixel_svg(w, h, defs, body):
    return svg(int(w * 2.5), int(h * 2.5), f'<g transform="scale(2.5)" shape-rendering="crispEdges">{body}</g>',
               HERO_CSS, defs, HERO_LABEL)


def hero():
    w, h = 480, 300
    name = "HIMANSHU GUPTA"
    nd, nb = name_block([(name, (w - text_width(name, 5)) // 2, 25, 5)])
    rd, rb = room()
    body = (bricks(w, h) + status_sign(240, 5) + nb
            + centred("FULL STACK AI DEVELOPER", 240, 68, INK, 2, "#000000")
            + centred("I build what surrounds the model: retrieval, context and the agent harness.", 240, 89, MUTED)
            + centred("Junior product developer at VEGAH, based in India", 240, 100, INK) + rb)
    save("hero.svg", pixel_svg(w, h, nd + rd, body))


def hero_mobile():
    w, h = 240, 374
    nd, nb = name_block([("HIMANSHU", (w - text_width("HIMANSHU", 4)) // 2, 26, 4),
                         ("GUPTA", (w - text_width("GUPTA", 4)) // 2, 59, 4)])
    rd, rb = room(popup=(212, 134), tv=False)
    header = (status_sign(120, 5) + nb
              + centred("FULL STACK AI", 120, 96, INK, 2, "#000000") + centred("DEVELOPER", 120, 113, INK, 2, "#000000")
              + centred("I build what surrounds the model:", 120, 134, MUTED)
              + centred("retrieval, context and the", 120, 144, MUTED) + centred("agent harness.", 120, 154, MUTED)
              + centred("Junior product developer at VEGAH,", 120, 167, INK)
              + centred("based in India", 120, 177, INK))
    body = bricks(w, h) + f'<g transform="translate(-117,76)">{rb}</g>' + header
    save("hero-mobile.svg", pixel_svg(w, h, nd + rd, body))


# ---------------------------------------------------------------- pixel panels (same 2.5x grid as the header)
PANEL_CSS = (HERO_CSS +
             ".march{animation:march .6s steps(6) infinite}@keyframes march{to{transform:translateX(6px)}}"
             ".scanline{animation:scanline 3s steps(29) infinite alternate}@keyframes scanline{to{transform:translateY(29px)}}"
             ".bubble{animation:bubble 2s steps(12) infinite}@keyframes bubble{0%{transform:translateY(0);opacity:1}100%{transform:translateY(-16px);opacity:0}}"
             ".rank{opacity:0;animation:rank 4.5s steps(1) infinite}@keyframes rank{0%{opacity:1}33%{opacity:0}}"
             ".press{animation:press 6s steps(1) infinite}@keyframes press{0%{transform:translateY(2px)}6%{transform:translateY(0)}}"
             ".glint{opacity:0;animation:glint 6s steps(1) infinite}@keyframes glint{0%{opacity:1}6%{opacity:0}}"
             ".launch{animation:launch 9s linear infinite}@keyframes launch{0%,40%{transform:translateY(0)}100%{transform:translateY(-170px)}}")


def slab(x, y, w, h, color, extra=""):
    """A rectangle with stepped pixel corners."""
    return (f'<path d="M{x + 2} {y}h{w - 4}v1h1v1h1v{h - 4}h-1v1h-1v1h-{w - 4}v-1h-1v-1h-1v-{h - 4}h1v-1h1z" '
            f'fill="{color}" {extra}/>')


def wall(w, h, accent, seed):
    r = random.Random(seed)
    pixels = set()
    for row, y in enumerate(range(12, h - 4, 9)):
        for x in range(8 + (row % 2) * 10, w - 22, 21):
            if r.random() < .14:
                pixels |= {(x + i, y) for i in range(13)} | {(x, y - j) for j in range(1, 5)}
    return (slab(0, 0, w, h, METAL) + slab(1, 1, w - 2, h - 2, WALL) + shape(pixels, BRICK)
            + B(8, 0, 40, 1, accent) + B(w - 48, h - 1, 40, 1, accent))


def pixel_panel(name, w, h, body, label, defs="", framed=False):
    save(name, svg(int(w * 2.5), int(h * 2.5), f'<g transform="scale(2.5)" shape-rendering="crispEdges">{body}</g>',
                   PANEL_CSS, defs, label, panel=framed))


# ---------- official logos (files in ./logos, sources listed in logos/SOURCES.tsv)
LOGOS = Path(__file__).parent / "logos"
ON_DARK = {"github": {"#181616": INK}, "react-router": {"#121212": INK}, "aws": {"#252f3e": INK},
           "pandas": {"#130754": INK}}  # near-black marks use their light version on dark keys
TINT = {"vercel": INK, "expressjs": INK, "react-query": "#FF4154"}  # files that carry no colour of their own
SAFE_TAGS = {"g", "path", "circle", "ellipse", "rect", "polygon", "polyline", "line", "defs", "linearGradient",
             "radialGradient", "stop", "clipPath", "mask", "use"}
_uses = [0]


def logo_slug(name):
    name = {"Context API": "React"}.get(name, name)  # part of React, so it shares the React mark
    return name.lower().replace("+", "p").replace(".", "").replace(" ", "-")


def has_logo(name):
    return (LOGOS / f"{logo_slug(name)}.svg").is_file()


def logo(name, x, y, size):
    """Inline one logo, keeping only drawing elements and giving its ids a unique prefix."""
    slug = logo_slug(name)
    root = ET.parse(LOGOS / f"{slug}.svg").getroot()
    _uses[0] += 1
    prefix = f"l{_uses[0]}-"

    def clean(element):
        tag = element.tag.split("}")[-1]
        if tag not in SAFE_TAGS:
            return ""
        attrs = []
        for key_, value in element.attrib.items():
            local = key_.split("}")[-1]
            if local.startswith("on") or (key_.startswith("{") and local != "href"):
                continue
            if local == "href":
                if not value.startswith("#"):
                    continue
                value = "#" + prefix + value[1:]
            elif local == "id":
                value = prefix + value
            elif "url(" in value:
                value = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}{m[1]})", value)
            for dark, light in ON_DARK.get(slug, {}).items():
                value = value.replace(dark, light)
            attrs.append(f'{local}="{esc(value)}"')
        if slug == "nextjs" and tag == "circle":
            attrs.append(f'stroke="{INK}" stroke-width="7"')
        return f"<{tag} {' '.join(attrs)}>{''.join(clean(child) for child in element)}</{tag}>"

    inner = "".join(clean(child) for child in root)
    paint = root.get("fill") or TINT.get(slug)
    fill = f'fill="{paint}"' if paint else ""
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{root.get("viewBox")}" '
            f'overflow="visible" shape-rendering="geometricPrecision" {fill}>{inner}</svg>')


# ---------- project cards (art is drawn around 0,0 inside 180 x 116)
def dots(x0, x1, y, color):
    clip_id = f"c{x0}{y}".replace("-", "n")
    squares = "".join(B(x, y, 2, 2, color) for x in range(x0 - 6, x1, 6))
    return (f'<clipPath id="{clip_id}"><rect x="{x0}" y="{y}" width="{x1 - x0}" height="2"/></clipPath>'
            f'<g clip-path="url(#{clip_id})"><g class="march">{squares}</g></g>')


def art_rag():
    out = []
    for i in range(3):  # a stack of documents with a scanner passing over it
        x, y = -88 + i * 4, -38 + i * 5
        out.append(B(x, y, 24, 32, METAL_HI) + B(x + 1, y + 1, 22, 30, "#18211D"))
    for k in range(6):
        out.append(B(-77, -24 + k * 4, 17 - (k % 3) * 3, 2, MUTED if k % 3 else BRIGHT))
    out.append(B(-83, -28, 28, 1, NEON, 'class="scanline"'))
    out.append(dots(-52, -32, -4, BRIGHT) + dots(10, 24, -4, BRIGHT))
    # the lab flask
    out.append(B(-18, -34, 14, 2, METAL_HI) + B(-16, -32, 2, 16, METAL_HI) + B(-8, -32, 2, 16, METAL_HI))
    for row in range(26):
        half = 5 + row * 13 // 26
        y = -16 + row
        out.append(B(-11 - half, y, 1, 1, METAL_HI) + B(-11 + half, y, 1, 1, METAL_HI))
        if row >= 10:
            out.append(B(-10 - half, y, 2 * half - 1, 1, GREEN if row < 20 else DGREEN))
    out.append(B(-24, 10, 27, 2, METAL_HI) + B(-19, -6, 17, 1, NEON))
    for i, (x, y) in enumerate(((-16, 2), (-9, 6), (-5, 0), (-13, -2))):
        out.append(f'<g class="bubble" style="animation-delay:-{i * .5}s">{B(x, y, 2, 2, NEON)}</g>')
    # ranked results
    for i, width in enumerate((44, 33, 22)):
        y = -30 + i * 18
        out.append(slab(28, y, 62, 14, METAL) + slab(29, y + 1, 60, 12, "#111916")
                   + slab(28, y, 62, 14, BRIGHT, f'class="rank" style="animation-delay:{i * 1.5}s" fill-opacity=".35"')
                   + ptext(str(i + 1), 32, y + 3, BRIGHT) + B(41, y + 5, width, 4, GREEN))
    out.append(centred("docs", -72, 34, MUTED) + centred("lab", -11, 34, MUTED) + centred("ranked", 59, 34, MUTED))
    return "".join(out)


def padlock(x, y):
    return sprite(".mmm. m...m m...m mmmmm mmkmm mmmmm", {"m": MUTED, "k": "#050706"}, x, y)


def art_graph():
    allowed = [((-72, -38), (-40, -22), (0, -4)), ((-58, 22), (-30, 6), (0, -4)), ((58, -38), (34, -16), (0, -4)),
               ((70, 6), (36, 14), (0, -4)), ((-14, -44), (0, -4)), ((18, 28), (0, -4))]
    blocked = [((-84, -6), (-40, -22)), ((78, 32), (36, 14)), ((-26, 34), (-30, 6))]
    out = []
    for path in blocked:
        (x0, y0), (x1, y1) = path
        line = sorted(stroke_px(x0, y0, x1, y1, 1))
        out.append(shape([p for i, p in enumerate(line) if i % 5 < 2], METAL_HI))
    for i, path in enumerate(allowed):
        line = set()
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            line |= stroke_px(x0, y0, x1, y1, 1)
        route = "M" + " L".join(f"{x} {y}" for x, y in path)
        out.append(shape(line, "#7A5410") + f'<rect x="-1.5" y="-1.5" width="3" height="3" fill="#FFD27A">'
                   f'<animateMotion path="{route}" dur="2.4s" begin="-{i * .4}s" repeatCount="indefinite"/></rect>')
    for path in allowed:
        for x, y in path[:-1]:
            out.append(slab(x - 5, y - 5, 11, 11, AMBER) + B(x - 2, y - 2, 5, 5, "#4A340C"))
    for path in blocked:
        x, y = path[0]
        out.append(slab(x - 5, y - 6, 11, 13, METAL_HI) + slab(x - 4, y - 5, 9, 11, WALL) + padlock(x - 2, y - 3))
    for k in (-6, 0, 6):
        out.append(B(k - 1, -19, 2, 3, AMBER) + B(k - 1, 8, 2, 3, AMBER) + B(-15, k - 5, 3, 2, AMBER)
                   + B(12, k - 5, 3, 2, AMBER))
    out.append(slab(-12, -16, 24, 24, AMBER) + slab(-10, -14, 20, 20, "#2A1E08") + ptext("AI", -5, -7, INK))
    out.append(B(-64, 49, 5, 5, AMBER) + ptext("allowed", -55, 48, MUTED) + padlock(6, 48)
               + ptext("blocked", 15, 48, MUTED))
    return "".join(out)


def art_harness():
    route = "M -58 -34 H 58 V 34 H -58 Z"
    track = [(x, y) for x in range(-58, 59, 4) for y in (-34, 34)] + [(x, y) for y in range(-30, 34, 4) for x in (-58, 58)]
    out = [shape(track, "#8E3826")]
    out.append(f'<rect x="-3" y="-3" width="6" height="6" fill="#FFB199"><animateMotion path="{route}" dur="6s" repeatCount="indefinite"/></rect>')
    perimeter = 2 * (116 + 68)
    for label, x, y, distance in (("plan", 0, -34, 58), ("tools", 58, 0, 150), ("check", 0, 34, 242),
                                  ("memory", -58, 0, 334)):
        w = text_width(label) + 10
        at = distance / perimeter
        lit = timeline("opacity", [(0, 0), (at - .06, 1), (at + .06, 0)], extra='calcMode="discrete"').replace(
            f'dur="{CYCLE}s"', 'dur="6s"')
        out.append(slab(x - w // 2, y - 8, w, 16, RUST) + slab(x - w // 2 + 1, y - 7, w - 2, 14, "#2A130D")
                   + f'<g opacity="0">{lit}{slab(x - w // 2 + 1, y - 7, w - 2, 14, RUST)}</g>'
                   + centred(label, x, y - 4, INK))
    robot = sprite(ROBOT, figure_colors(), 0, 0)
    out.append(f'<g transform="translate(-11,-19) scale(2)"><g class="nod">{robot}</g></g>')
    out.append(centred("model", 0, 13, MUTED))
    return "".join(out)


PROJECTS = [
    ("rag", "RAG-Labs", "The laboratory for RAG engineering", GREEN, art_rag,
     "Experiment with retrieval, reranking, query transformation and agentic loops, then benchmark them on one "
     "dataset with every stage visible.", ["TypeScript", "Next.js"]),
    ("context", "Context-Graph", "Decides what the model gets to know", AMBER, art_graph,
     "Enterprise context intelligence: graph traversal, rule engines and permission-aware filtering assemble "
     "knowledge before it reaches the AI.", ["NestJS", "Next.js", "PostgreSQL", "Prisma"]),
    ("orqestra", "Orqestra", "Not another agent builder", RUST, art_harness,
     "Engineer, run, evaluate and evolve AI-agent harnesses: how an agent reasons, uses tools, manages memory, "
     "loops and recovers from failure.", ["TypeScript", "Agent runtime", "Evals"]),
]


def chips(x, y, items, color, right):
    out, cx = [], x
    for item in items:
        mark = has_logo(item)
        w = text_width(item) + 10 + (12 if mark else 0)
        if cx + w > right:
            cx, y = x, y + 18
        out.append(slab(cx, y, w, 15, mix(color, WALL, .45)) + slab(cx + 1, y + 1, w - 2, 13, mix(color, WALL, .86)))
        if mark:
            out.append(logo(item, cx + 5, y + 3, 9))
        out.append(ptext(item, cx + (17 if mark else 5), y + 4, INK))
        cx += w + 4
    return "".join(out), y + 15


def title_block(title, tag, color, x, y, scale):
    return (ptext(title, x + 1, y + 1, mix(color, BG0, .45), scale) + ptext(title, x, y, INK, scale)
            + ptext(tag, x, y + 7 * scale + 7, mix(color, INK, .18)))


def projects():
    for i, (slug, title, tag, color, art, description, tech) in enumerate(PROJECTS):
        label = f"{title}: {tag}. {description}"
        defs = glow("g", color, .24)

        w, h = 480, 140
        lines = textwrap.wrap(description, 44)
        body = (wall(w, h, color, 50 + i) + f'<ellipse cx="382" cy="70" rx="100" ry="66" fill="url(#g)"/>'
                + B(7, 14, 3, h - 28, color) + title_block(title, tag, color, 18, 13, 3)
                + "".join(ptext(s, 18, 59 + k * 11, MUTED) for k, s in enumerate(lines))
                + chips(18, 112, tech, color, 290)[0] + f'<g transform="translate(380,72)">{art()}</g>')
        pixel_panel(f"{slug}.svg", w, h, body, label, defs)

        w = 240
        lines = textwrap.wrap(description, 37)
        top = 47 + len(lines) * 10 + 5
        tags, bottom = chips(10, top, tech, color, 232)
        centre = bottom + 66
        h = centre + 66
        body = (wall(w, h, color, 60 + i) + f'<ellipse cx="120" cy="{centre}" rx="112" ry="68" fill="url(#g)"/>'
                + B(10, 5, 30, 2, color) + title_block(title, tag, color, 10, 13, 2)
                + "".join(ptext(s, 10, 47 + k * 10, MUTED) for k, s in enumerate(lines))
                + tags + f'<g transform="translate(120,{centre})">{art()}</g>')
        pixel_panel(f"{slug}-mobile.svg", w, h, body, label, defs)


# ---------------------------------------------------------------- toolkit: keycaps with official logos
STACK = [
    ("Languages", GREEN, ["TypeScript", "JavaScript", "Python", "Java", "C++", "Go", "Dart"]),
    ("Interface", TEAL, ["React", "Next.js", "Flutter", "Vite", "Tailwind CSS", "Redux", "React Query", "React Router",
                         "Context API", "Chakra UI", "MUI", "Bootstrap", "Sass", "HTML5", "CSS3", "Chart.js"]),
    ("Server", AMBER, ["Node.js", "Express.js", "NestJS", "Nodemon"]),
    ("Data", RUST, ["PostgreSQL", "MySQL", "MongoDB", "NumPy", "Pandas", "Matplotlib"]),
    ("Cloud and tools", STEEL, ["Docker", "AWS", "Vercel", "Netlify", "Firebase", "Git", "GitHub", "npm", "Yarn"]),
]
LEARNING = ["System Design", "Agentic AI", "DevOps"]
LEARNING_ICONS = [
    "wwww..... w..w..... wwww..... .w....... .wwwwwww. .......w. .....wwww .....w..w .....wwww",
    "....w.... ..wwwww.. .w.....w. .w.w.w.w. .w.....w. .w.www.w. ..wwwww.. ...w.w... ..ww.ww..",
    "......... ......... .www.www. w...w...w w...w...w w...w...w .www.www. ......... .........",
]
KEY_W, KEY_H, KEY_PITCH, ROW = 74, 31, 77, 35


def tool_key(x, y, name, color, delay):
    base, edge, face = mix(color, BG0, .62), mix(color, WALL, .42), mix(color, WALL, .87)
    timing = f'style="animation-delay:-{6 - delay % 6:.2f}s"'
    return (slab(x, y + 2, KEY_W, KEY_H, base) + f'<g class="press" {timing}>'
            + slab(x, y, KEY_W, KEY_H, edge) + slab(x + 1, y + 1, KEY_W - 2, KEY_H - 2, face)
            + slab(x, y, KEY_W, KEY_H, mix(color, INK, .25), f'class="glint" fill-opacity=".3" {timing}')
            + logo(name, x + KEY_W // 2 - 8, y + 3, 16) + centred(name, x + KEY_W // 2, y + 22, INK) + "</g>")


def group_header(name, color, x, y, width):
    light = mix(color, INK, .25)
    end = x + 10 + text_width(name)
    return B(x, y + 2, 3, 3, light) + ptext(name, x + 6, y, light) + B(end, y + 3, x + width - end, 1, mix(color, WALL, .6))


def key_group(index, x, y, delay):
    name, color, items = STACK[index]
    out = [group_header(name, color, x, y, 3 * KEY_PITCH - 3)]
    y += 12
    for i, item in enumerate(items):
        out.append(tool_key(x + (i % 3) * KEY_PITCH, y + (i // 3) * ROW, item, color,
                            delay + (i % 3) * .12 + (i // 3) * .18))
    return "".join(out), y + -(-len(items) // 3) * ROW + 3


def ghost_key(x, y, w, i):
    border = ([(x + k, y) for k in range(2, w - 2)] + [(x + w - 1, y + k) for k in range(2, 22)]
              + [(x + k, y + 23) for k in range(w - 3, 1, -1)] + [(x, y + k) for k in range(21, 1, -1)])
    first = [p for k, p in enumerate(border) if k % 6 < 3]
    second = [p for k, p in enumerate(border) if k % 6 >= 3]
    name = LEARNING[i]
    left = x + (w - text_width(name) - 13) // 2
    return (slab(x + 1, y + 1, w - 2, 22, "#141F19", f'class="bulb" style="animation-delay:-{i * .8}s"')
            + two_frames(shape(first, MUTED), shape(second, MUTED), .8)
            + sprite(LEARNING_ICONS[i], {"w": BRIGHT}, left, y + 7) + ptext(name, left + 13, y + 8, INK))


def stack_label():
    return ("Tech stack. " + " ".join(f"{n}: {', '.join(i)}." for n, _, i in STACK)
            + " Currently learning: " + ", ".join(LEARNING) + ".")


def stack_desktop():
    w = 480
    body, left, right = [], 9, 9
    for index in (0, 3, 4):  # languages, data, cloud
        part, left = key_group(index, 7, left, index * .7)
        body.append(part)
    for index in (1, 2):  # interface, server
        part, right = key_group(index, 245, right, index * 1.1)
        body.append(part)
    y = max(left, right) + 2
    body.append(group_header("Learning now", STEEL, 7, y, w - 14))
    body += [ghost_key(7 + i * 157, y + 12, 152, i) for i in range(3)]
    h = y + 45
    pixel_panel("stack.svg", w, h, wall(w, h, BRIGHT, 70) + "".join(body), stack_label())


def stack_mobile():
    w = 240
    body, y = [], 9
    for index in range(len(STACK)):
        part, y = key_group(index, 6, y, index * .8)
        body.append(part)
    body.append(group_header("Learning now", STEEL, 6, y + 2, 228))
    y += 14
    body += [ghost_key(6, y, 112, 0), ghost_key(122, y, 112, 1), ghost_key(64, y + 28, 112, 2)]
    h = y + 61
    pixel_panel("stack-mobile.svg", w, h, wall(w, h, BRIGHT, 71) + "".join(body), stack_label())


# ---------------------------------------------------------------- link buttons and footer
BUTTONS = [
    ("portfolio", "Portfolio", GREEN,
     "..wwwww.. .w..w..w. w..w.w..w wwwwwwwww w..w.w..w wwwwwwwww w..w.w..w .w..w..w. ..wwwww.."),
    ("email", "Email me", AMBER,
     "......... wwwwwwwww ww.....ww w.w...w.w w..w.w..w w...w...w w.......w wwwwwwwww ........."),
    ("linkedin", "LinkedIn", TEAL,
     "...www... ...w.w... wwwwwwwww w.......w wwwwwwwww w...w...w w.......w wwwwwwwww ........."),
    ("x", "X / Twitter", STEEL,
     ".wwwwwww. w.......w w.w.w.w.w w.......w .wwwwwww. ..ww..... ..w...... ......... ........."),
    ("hashnode", "Hashnode", RUST,
     "......ww. .....wwww ....w.ww. ...w...w. ..w...w.. .w...w... ww..w.... wwww..... ww......."),
]


def buttons():
    for i, (slug, label, color, icon) in enumerate(BUTTONS):
        w, h = 84, 28
        light = mix(color, INK, .35)
        left = (w - text_width(label) - 13) // 2
        timing = f'style="animation-delay:-{6 - i * .25:.2f}s"'
        body = (slab(1, 4, 82, 23, mix(color, BG0, .55)) + f'<g class="press" {timing}>'
                + slab(1, 1, 82, 23, mix(color, WALL, .3)) + slab(2, 2, 80, 21, mix(color, WALL, .84))
                + slab(1, 1, 82, 23, light, f'class="glint" fill-opacity=".3" {timing}')
                + sprite(icon, {"w": light}, left, 8) + ptext(label, left + 13, 9, INK) + "</g>")
        pixel_panel(f"btn-{slug}.svg", w, h, body, label)


def skyline(w, ground, seed):
    r = random.Random(seed)
    city, lit, blink = [], set(), set()
    x = 4
    while x < w - 10:
        width, height = r.randint(12, 26), r.randint(14, 40)
        width = min(width, w - 4 - x)
        top = ground - height
        city.append(B(x, top, width, height, "#121B17") + B(x, top, width, 1, METAL))
        for i in range(x + 2, x + width - 3, 5):
            for j in range(top + 3, ground - 3, 6):
                if r.random() < .3:
                    target = blink if r.random() < .2 else lit
                    target |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
        x += width + r.randint(1, 3)
    return "".join(city) + shape(lit, "#8A5E12") + shape(blink, AMBER, 'class="bulb"')


def rooftop_dev(x, ground):
    art = ("......hhhhhh...... ....hhhhHHhhhh.... ...hhHHhhhhhhhh... ..mhhhhhhhhhhhhm.. .mmhhhhhhhhhhhhmm. "
           ".mmhhhhhhhhhhhhmm. ..mshhhhhhhhhhsm.. ....hhhhhhhhhh.... ......ssssss...... ......SSSSSS...... "
           "...gGGGggggGGGg... ..gGggggggggggGg.. .gGggggggggggggGg. .gGggddddddddggGg. .gGggggggggggggGg. "
           ".gGggggggggggggGg. .gggggggggggggggg. ..kkkkkkkkkkkkkk.. .kkkkkk....kkkkkk.")
    colors = {"h": HAIR, "H": HAIR_HI, "m": BRIGHT, "s": SKIN, "S": SKIN_LO, "g": DGREEN, "G": GREEN,
              "d": DDGREEN, "k": "#2A3A33"}
    rows = art.split()
    hair = {(x + i, ground - len(rows) + j) for j, row in enumerate(rows[:8]) for i, c in enumerate(row) if c in "hH"}
    rim = shape({(px, py) for px, py in hair if (px, py - 1) not in hair}, "#6FA874")
    laptop = (B(x - 17, ground - 11, 14, 10, METAL_HI) + B(x - 16, ground - 10, 12, 8, SCREEN)
              + B(x - 14, ground - 9, 6, 1, BRIGHT) + B(x - 13, ground - 7, 8, 1, AMBER)
              + B(x - 14, ground - 5, 5, 1, BRIGHT, 'class="bulb"') + B(x - 19, ground - 1, 18, 1, MUTED))
    return (f'<ellipse cx="{x}" cy="{ground - 6}" rx="30" ry="18" fill="url(#g)"/>' + laptop
            + sprite(art, colors, x, ground - len(rows)) + rim)


def footer_scene(w, h, heading, fact, dev_x):
    ground = h - 16
    r = random.Random(w)
    stars_ = "".join(B(r.randint(4, w - 5), r.randint(4, ground - 30), 1, 1, r.choice((INK, BRIGHT, AMBER)),
                       f'class="tw" style="animation-delay:-{r.uniform(0, 5):.1f}s"') for _ in range(w // 8))
    rocket_art = ("....w.... ...www... ..wwwww.. ..wtttw.. ..wtttw.. ..wwwww.. ..wwwww.. .rwwwwwr. rrwwwwwrr "
                  "rr.kkk.rr")
    rx = w - 26
    flames = two_frames(sprite("aaa .a. .a.", figure_colors(), rx + 3, ground - 1),
                        sprite("a.a a.a .a.", figure_colors(), rx + 3, ground - 1), .25)
    rocket = f'<g class="launch">{flames}{sprite(rocket_art, figure_colors(), rx, ground - 11)}</g>'
    moon = shape(disc(20, 16, 6) - disc(23, 13, 6), "#D6A23E")
    shooting = f'<g class="shoot">{shape(stroke_px(w - 70, 10, w - 60, 6, 1), NEON)}</g>'
    text_ = "".join(centred(s, w // 2, y, INK, 2, DDGREEN) for s, y in heading)
    text_ += "".join(centred(s, w // 2, y, mix(BRIGHT, INK, .25)) for s, y in fact)
    ledge = (B(2, ground, w - 4, 14, "#1A231F") + B(2, ground, w - 4, 1, METAL_HI)
             + "".join(B(x, ground + 6, 1, 6, METAL) for x in range(14, w - 10, 24)) + B(2, ground + 6, w - 4, 1, METAL))
    label = "Let's build something ambitious. Fun fact: I'm a good prompt engineer too."
    body = (wall(w, h, BRIGHT, 80) + stars_ + moon + shooting + skyline(w, ground, w) + ledge
            + rooftop_dev(dev_x, ground) + cat(dev_x + 21, ground - 13) + rocket + text_)
    return body, label


def footer():
    body, label = footer_scene(480, 118, [("Let's build something ambitious", 14)],
                               [("Fun fact: I'm a good prompt engineer too.", 36)], 92)
    pixel_panel("footer.svg", 480, 118, body, label, glow("g", BRIGHT, .25))
    body, label = footer_scene(240, 150, [("Let's build", 12), ("something ambitious", 31)],
                               [("Fun fact: I'm a good prompt", 54), ("engineer too.", 65)], 48)
    pixel_panel("footer-mobile.svg", 240, 150, body, label, glow("g", BRIGHT, .25))


# ---------------------------------------------------------------- placeholder until the first workflow run
if __name__ == "__main__":
    hero()
    hero_mobile()
    projects()
    stack_desktop()
    stack_mobile()
    buttons()
    footer()
    for f in sorted(ROOT.rglob("*.svg")):
        print(f"{f.relative_to(ROOT)!s:40} {f.stat().st_size / 1024:7.1f} KB")

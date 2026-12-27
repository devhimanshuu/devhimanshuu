"""Generates every animated SVG used by the profile README.

Edit the text below, then run:  python build_assets.py
No third-party packages needed.
"""
import math
import random
import re
import sys
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]  # the repository root
ASSETS = ROOT / "assets"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
from skyline import adaptive_svg, set_theme as set_sky_theme, world  # the same wall the live stats and skyline are drawn on

# dark mode (night developer room) and light mode (sunlit daytime studio)
PALETTES = {
    "dark": {
        "BG0": "#0A0C0B", "BG1": "#141916",
        "INK": "#E2E9E4", "MUTED": "#8B968F", "WHITE": "#E2E9E4",
        "GREEN": "#2EA043", "TEAL": "#178A74", "AMBER": "#C98A1C", "RUST": "#C4533A", "STEEL": "#6C7872",
        "BRIGHT": "#3FC95F",
        "WALL": "#0E1311", "BRICK": "#161E1A",
        "WOOD": "#432A1B", "WOOD_HI": "#7A5031", "WOOD_LO": "#27170D",
        "METAL": "#2C3632", "METAL_HI": "#4E5C55", "METAL_LO": "#141A17",
        "SCREEN": "#060908", "NIGHT": "#0B221E",
        "DGREEN": "#1B6B31", "DDGREEN": "#0C3318", "NEON": "#7BEA98",
    },
    "light": {
        "BG0": "#E6EEE9", "BG1": "#DCE6E0",
        "INK": "#152019", "MUTED": "#536459", "WHITE": "#F7FAF8",
        "GREEN": "#1F883D", "TEAL": "#0E7C6B", "AMBER": "#B8740F", "RUST": "#C0452B", "STEEL": "#57665E",
        "BRIGHT": "#269B47",
        "WALL": "#F3F6F4", "BRICK": "#E1EAE4",
        "WOOD": "#8A5834", "WOOD_HI": "#B57D52", "WOOD_LO": "#59351C",
        "METAL": "#8C9B92", "METAL_HI": "#B4C1B9", "METAL_LO": "#596860",
        "SCREEN": "#FAFCFB", "NIGHT": "#7EC8EA",
        "DGREEN": "#1B7A38", "DDGREEN": "#124B23", "NEON": "#68E37B",
    },
}

LIGHT_MODE = False
BG0, BG1 = "#0A0C0B", "#141916"
INK, MUTED, WHITE = "#E2E9E4", "#8B968F", "#E2E9E4"
GREEN, TEAL, AMBER, RUST, STEEL = "#2EA043", "#178A74", "#C98A1C", "#C4533A", "#6C7872"
BRIGHT = "#3FC95F"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif"
C30 = math.cos(math.radians(30))


def use_theme(mode="dark"):
    global LIGHT_MODE, BG0, BG1, INK, MUTED, WHITE, GREEN, TEAL, AMBER, RUST, STEEL, BRIGHT
    global WALL, BRICK, WOOD, WOOD_HI, WOOD_LO, METAL, METAL_HI, METAL_LO, SCREEN, NIGHT, DGREEN, DDGREEN, NEON
    LIGHT_MODE = (mode == "light")
    set_sky_theme(mode)
    globals().update(PALETTES[mode])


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
    cord = "#4A5850" if LIGHT_MODE else METAL
    socket = "#6E7E75" if LIGHT_MODE else METAL_HI
    out.append(shape(wire, cord))
    colors = ("#28A745", "#E59819", "#D64D31", "#14967F") if LIGHT_MODE else (BRIGHT, AMBER, RUST, TEAL)
    halo_op = ".12" if LIGHT_MODE else ".16"
    for i, x in enumerate(range(8, 480, 15)):
        by = y + round(5 * math.sin(math.pi * (x % 60) / 60)) + 1
        color = colors[i % 4]
        out.append(f'<g class="bulb" style="animation-delay:-{(i % 6) * .4:.1f}s">'
                   f'<circle cx="{x + 1}" cy="{by + 2}" r="6" fill="{color}" opacity="{halo_op}"/>'
                   + B(x, by, 2, 1, socket) + B(x - 1, by + 1, 4, 3, color) + B(x, by + 4, 2, 1, color) + "</g>")
    return "".join(out)


def neon_code(x, y):
    strokes = ((18, 0, 2, 15), (2, 15, 18, 30), (41, -2, 28, 32), (51, 0, 67, 15), (67, 15, 51, 30))
    tube, core, shadow = set(), set(), set()
    for x0, y0, x1, y1 in strokes:
        tube |= stroke_px(x + x0, y + y0, x + x1, y + y1, 4)
        core |= stroke_px(x + x0 + 1, y + y0 + 1, x + x1 + 1, y + y1 + 1, 1)
        if LIGHT_MODE:
            shadow |= stroke_px(x + x0 + 1, y + y0 + 1, x + x1 + 1, y + y1 + 1, 4)
    under = shape(shadow - tube, "#C6D6CC") if LIGHT_MODE else ""
    core_col = "#8CF59D" if LIGHT_MODE else NEON
    return (f'<ellipse cx="{x + 36}" cy="{y + 17}" rx="62" ry="40" fill="url(#neonglow)"/>'
            f'{under}<g class="neon">{shape(tube, BRIGHT)}{shape(core, core_col)}</g>')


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
    if LIGHT_MODE:
        return {"a": "#E0961A", "A": "#945F0D", "m": "#9AA8A0", "M": "#6B7B72", "G": "#3FD463", "g": GREEN,
                "k": "#18221C", "r": "#D44D32", "R": "#8A3322", "t": "#14947E", "w": WHITE}
    return {"a": AMBER, "A": "#8A5E12", "m": METAL_HI, "M": METAL, "G": BRIGHT, "g": GREEN, "k": "#050706",
            "r": RUST, "R": "#7C3224", "t": TEAL, "w": WHITE}


def shelves():
    c = figure_colors()
    cactus = dict(c, g="#39C85C" if LIGHT_MODE else BRIGHT, G=GREEN)
    out = [shelf(96, 150, 104), sprite(ROBOT, c, 101, 136), sprite(BUG, c, 119, 141),
           sprite(FLOPPY, c, 140, 139), sprite(CACTUS, cactus, 158, 136)]
    for i, (bw, color) in enumerate(((20, RUST), (18, TEAL), (16, AMBER))):
        out.append(B(172 + i, 147 - i * 3, bw, 3, color) + B(174 + i, 148 - i * 3, bw - 4, 1, WHITE, 'opacity=".32"'))
    out += [shelf(276, 146, 76), sprite(PLANT, dict(c, g="#2DA44E" if LIGHT_MODE else GREEN, G=DGREEN, a=RUST, A="#7C3224"), 279, 130),
            sprite(TROPHY, c, 297, 133)]
    x = 312
    band_op = ".24" if LIGHT_MODE else ".45"
    for bw, bh, color in ((4, 15, GREEN), (5, 17, RUST), (3, 13, AMBER), (5, 16, METAL_HI), (4, 14, TEAL)):
        out.append(B(x, 146 - bh, bw, bh, color) + B(x, 148 - bh, bw, 1, "#000000", f'opacity="{band_op}"'))
        x += bw + 1
    # a little colour cube
    seam = "#222E27" if LIGHT_MODE else "#050706"
    for i, color in enumerate((GREEN, RUST, AMBER, TEAL, GREEN, RUST, AMBER, TEAL, GREEN)):
        out.append(B(339 + (i % 3) * 3, 137 + (i // 3) * 3, 3, 3, color) + B(341 + (i % 3) * 3, 137 + (i // 3) * 3, 1, 3, seam))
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
    rim = "#6E7F75" if LIGHT_MODE else "#050706"
    canvas = "#123D22" if LIGHT_MODE else DDGREEN
    return (B(x - 1, y - 1, 56, 33, rim) + B(x, y, 54, 31, METAL_HI) + B(x + 1, y + 1, 52, 29, canvas)
            + centred("SHIP IT!", x + 27, y + 3, WHITE, 1, "#04180A")
            + sprite(rocket, figure_colors(), x + 21, y + 13) + two_frames(flame_a, flame_b, .3))


def day_window(cx, cy, r):
    inside = disc(cx, cy, r)
    upper_sky = {(x, y) for x, y in inside if y < cy - 8}
    lower_sky = {(x, y) for x, y in inside if y > cy + 4}
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{r + 26}" ry="{r + 22}" fill="url(#moonglow)"/>',
           shape(disc(cx, cy, r + 4), METAL_LO), shape(disc(cx, cy, r + 2), METAL_HI),
           shape(inside, "#82CCF0"), shape(upper_sky, "#67B8E3"), shape(lower_sky, "#AEE3FA")]
    # golden morning sun and drifting fluffy clouds
    out.append(shape(disc(cx - 12, cy - 13, 8) & inside, "#FCE38A")
               + shape(disc(cx - 12, cy - 13, 5) & inside, "#F5A623")
               + shape(disc(cx - 12, cy - 13, 3) & inside, "#FFF2AA"))
    cloud_top = ({(cx + 3 + i, cy - 17 + j) for i in range(10) for j in range(2)}
                 | {(cx + 1 + i, cy - 15 + j) for i in range(14) for j in range(3)}
                 | {(cx - 22 + i, cy - 1 + j) for i in range(9) for j in range(2)}
                 | {(cx - 24 + i, cy + 1 + j) for i in range(13) for j in range(2)})
    cloud_base = ({(cx + 1 + i, cy - 13) for i in range(14)}
                  | {(cx - 24 + i, cy + 3) for i in range(13)})
    out += [shape(cloud_top & inside, "#FFFFFF"), shape(cloud_base & inside, "#D5ECF7")]
    rnd = random.Random(12)
    city, glass, glint = set(), set(), set()
    x = cx - r
    for width, height in ((9, 17), (8, 28), (11, 20), (7, 34), (10, 23), (9, 30), (12, 16)):
        top = cy + r - height
        city |= {(i, j) for i in range(x, x + width) for j in range(top, cy + r + 1)} & inside
        for i in range(x + 1, x + width - 2, 4):
            for j in range(top + 3, cy + r - 2, 5):
                if rnd.random() < .52:
                    target = glint if rnd.random() < .25 else glass
                    target |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)} & inside
        x += width
    out += [shape(city, "#4E6E82"), shape(glass, "#CBE7F5"), shape(glint, "#FFF1B8")]
    bars = {(i, j) for i in (cx, cx + 1) for j in range(cy - r, cy + r + 1)}
    bars |= {(i, j) for j in (cy, cy + 1) for i in range(cx - r, cx + r + 1)}
    out.append(shape(bars & inside, "#D2DDD6"))
    out.append(B(cx - r - 8, cy + r + 3, 2 * r + 16, 2, WOOD_HI) + B(cx - r - 8, cy + r + 5, 2 * r + 16, 3, WOOD))
    return "".join(out)


def night_window(cx, cy, r):
    if LIGHT_MODE:
        return day_window(cx, cy, r)
    inside = disc(cx, cy, r)
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{r + 26}" ry="{r + 22}" fill="url(#moonglow)"/>',
           shape(disc(cx, cy, r + 4), METAL_LO), shape(disc(cx, cy, r + 2), METAL_HI), shape(inside, NIGHT)]
    out.append(shape(disc(cx - 12, cy - 13, 7) - disc(cx - 8, cy - 16, 7), "#D6A23E"))
    rnd = random.Random(12)
    for _ in range(18):
        x, y = rnd.randint(cx - r + 5, cx + r - 5), rnd.randint(cy - r + 5, cy)
        out.append(B(x, y, 1, 1, WHITE, f'class="tw" style="animation-delay:-{rnd.uniform(0, 5):.1f}s"'))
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
    c = {"a": "#CC8225" if LIGHT_MODE else "#C07A22", "A": "#8A5214", "k": "#0A0D0B",
         "p": RUST, "w": WHITE, "G": "#36C958" if LIGHT_MODE else BRIGHT}
    body = sprite(".a.......a. .aa.....aa. .aaaAaAaaa. .aaaaAaaaa. .aGkaaaGka. .aaaapaaaa. ..aawwwaa.. "
                  "...aaaaa... ..aAaaaAa.. .aaAaaaAaa. .aaaaaaaaa. .aAaaaaaAa. .wwaaaaaww.", c, x, y)
    lids = B(x + 2, y + 4, 2, 1, "#8A5214") + B(x + 7, y + 4, 2, 1, "#8A5214")
    tail_a = sprite("aa... .aa.. .aa.. .Aa.. ..aa. ..aa. ...Aa ...aa ..aa. .aa..", c, x + 9, y + 12)
    tail_b = sprite("aa... .aa.. .aa.. .Aa.. .aa.. .aa.. .Aa.. aa... .aa.. ..aa.", c, x + 9, y + 12)
    return body + f'<g class="blinkeye">{lids}</g>' + two_frames(tail_a, tail_b, 1.6)


# ---------- screens
def code_lines():
    kw = "#C23A22" if LIGHT_MODE else RUST
    fn = "#167D33" if LIGHT_MODE else BRIGHT
    lit = "#A66308" if LIGHT_MODE else AMBER
    return [
        [("async function ", kw), ("myDay", fn), ("() {", MUTED)],
        [("  await ", kw), ("make", fn), ("(", MUTED), ('"coffee"', lit), (");", MUTED)],
        [("  const ", kw), ("app = ", INK), ("build", fn), ("(idea, ai);", MUTED)],
        [("  const ", kw), ("ctx = ", INK), ("await ", kw), ("retrieve", fn), ("(app);", MUTED)],
        [("  await ", kw), ("test", fn), ("(app, ctx);", MUTED)],
        [("  ", INK), ("ship", fn), ("(app, { fast: ", MUTED), ("true", lit), (" });", MUTED)],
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
    code = code_lines()
    rim = "#45544B" if LIGHT_MODE else "#050706"
    titlebar = "#E2EBE5" if LIGHT_MODE else "#141B17"
    inactive_tab = "#6A7B70" if LIGHT_MODE else "#55635B"
    sidebar = "#ECF2EE" if LIGHT_MODE else "#0B100E"
    active_row = "#D1ECDC" if LIGHT_MODE else "#16261C"
    tree_fg = "#5D6F64" if LIGHT_MODE else "#66756C"
    line_no = "#94A59B" if LIGHT_MODE else "#3F4B45"
    dots = ("#D94E34", "#E5A01D", "#28A745") if LIGHT_MODE else (RUST, AMBER, GREEN)
    out.append(f'<ellipse cx="240" cy="196" rx="185" ry="92" fill="url(#screenglow)"/>')
    out.append(B(232, 236, 16, 6, METAL) + B(244, 236, 4, 6, METAL_LO) + B(214, 242, 52, 2, METAL_HI))
    out.append(B(x + 1, y - 1, w - 2, h + 2, rim) + B(x, y, w, h, METAL) + B(x + 1, y, w - 2, 1, METAL_HI)
               + B(x, y + h - 2, w, 2, METAL_LO) + B(x + 4, y + 4, w - 8, h - 10, SCREEN))
    # title bar with two tabs
    out.append(B(134, 160, 212, 9, titlebar))
    out += [B(137 + i * 6, 163, 3, 3, color) for i, color in enumerate(dots)]
    out.append(B(172, 161, 49, 8, SCREEN) + small("himanshu.ts", 175, 162, INK) + B(172, 168, 49, 1, BRIGHT)
               + small("agent.ts", 227, 162, inactive_tab))
    # file explorer
    out.append(B(134, 169, 38, 50, sidebar) + B(134, 198, 38, 7, active_row))
    for i, (indent, name) in enumerate(((0, "src"), (3, "agent"), (3, "rag"), (3, "graph"), (3, "himanshu"),
                                        (0, "tests"), (0, "readme"))):
        out.append(small(name, 136 + indent, 171 + i * 7, BRIGHT if name == "himanshu" else tree_fg))
    # code, typed line by line
    left, pitch = 183, 7
    total = sum(len(s) for line in code for s, _ in line)
    t, span = 0.02, 0.54
    cursor_x, cursor_y = [(0, left)], [(0, 171)]
    for i, line in enumerate(code):
        ly, chars = 171 + i * pitch, sum(len(s) for s, _ in line)
        step = span / total
        widths = [(0, 0)] + [(t + step * (k + 1), 4 * (k + 1)) for k in range(chars)] + [(.965, 0)]
        defs.append(f'<clipPath id="ln{i}"><rect x="{left}" y="{ly}" width="{4 * chars}" height="6">'
                    + timeline("width", widths, extra='calcMode="discrete"') + "</rect></clipPath>")
        col, coloured = 0, []
        for s, color in line:
            coloured.append(small(s, left + col * 4, ly, color))
            col += len(s)
        out.append(small(str(i + 1), 176, ly, line_no) + f'<g clip-path="url(#ln{i})">{"".join(coloured)}</g>')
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
    mm_bg = ("#000000", ".04") if LIGHT_MODE else ("#FFFFFF", ".05")
    out.append(B(325, 171, 20, 24, mm_bg[0], f'opacity="{mm_bg[1]}"'))
    for i, line in enumerate(code):
        col = 0
        for s, color in line:
            if s.strip():
                out.append(B(327 + col // 2, 173 + i * 3, max(1, len(s) // 2), 2, color, 'opacity=".75"'))
            col += len(s)
    # terminal
    out.append(B(134, 219, 212, 1, "#CFDAD3" if LIGHT_MODE else METAL))
    out.append(f'<g>{shown(.62)}{small("> tests passed. deploying...", 176, 222, BRIGHT)}</g>')
    out.append(B(134, 160, 212, 70, "url(#scan)"))
    out.append(B(238, 232, 4, 2, "#35C958" if LIGHT_MODE else BRIGHT, 'class="bulb"'))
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
    rim = "#45544B" if LIGHT_MODE else "#050706"
    bar = "#E2EBE5" if LIGHT_MODE else "#141B17"
    return (B(11, 177, 48, 66, rim) + B(12, 178, 46, 64, METAL) + B(13, 178, 44, 1, METAL_HI)
            + B(15, 181, 40, 58, SCREEN) + B(15, 181, 40, 7, bar) + B(18, 183, 3, 3, "#35C958" if LIGHT_MODE else BRIGHT, 'class="bulb"')
            + B(24, 184, 18, 1, MUTED) + B(31, 242, 8, 2, METAL_HI)
            + '<clipPath id="logclip"><rect x="15" y="190" width="40" height="48"/></clipPath>'
            + f'<g clip-path="url(#logclip)"><g class="scroll">{"".join(rows)}</g></g>'
            + B(15, 181, 40, 58, "url(#scan)"))


def game_tv():
    """An original little platform game: a robot hopping over bugs."""
    c = figure_colors()
    rim = "#4A2E1E" if LIGHT_MODE else "#050706"
    cab = "#73462C" if LIGHT_MODE else "#5B3522"
    cab_hi = "#9E6544" if LIGHT_MODE else "#8A5537"
    bezel = "#2D1C12" if LIGHT_MODE else "#1A100A"
    sky_col = "#A8E0F7" if LIGHT_MODE else NIGHT
    hill_col = "#66BA78" if LIGHT_MODE else "#10362F"
    cloud_col = "#FFFFFF" if LIGHT_MODE else "#1F4A41"
    out = [shape(stroke_px(84, 204, 74, 192, 1) | stroke_px(98, 204, 110, 190, 1), "#607067" if LIGHT_MODE else METAL_HI),
           B(73, 191, 2, 2, RUST), B(109, 189, 2, 2, RUST),
           B(63, 203, 60, 41, rim), B(64, 204, 58, 40, cab), B(65, 204, 56, 1, cab_hi),
           B(67, 207, 44, 33, bezel), B(69, 209, 40, 29, sky_col)]
    for ky in (211, 219):
        out.append(B(113, ky, 6, 6, METAL_LO) + B(115, ky + 1, 2, 3, METAL_HI))
    out += [B(113, 229 + i * 3, 6, 1, "#3D2416" if LIGHT_MODE else "#2A170D") for i in range(4)]
    clip = '<clipPath id="tvclip"><rect x="69" y="209" width="40" height="29"/></clipPath>'
    hills = shape(disc(79, 236, 9) | disc(102, 238, 12), hill_col)
    cloud = B(95, 213, 8, 2, cloud_col) + B(97, 211, 4, 2, cloud_col)
    coin_col = "#F0A824" if LIGHT_MODE else AMBER
    coin = two_frames(B(90, 215, 4, 5, coin_col) + B(91, 216, 2, 3, "#8A5E12"), B(91, 215, 2, 5, coin_col), .5)
    ground = [B(69, 232, 48, 6, WOOD), B(69, 231, 48, 1, "#35C958" if LIGHT_MODE else BRIGHT)]
    ground += [B(69 + i * 8, 233, 1, 5, WOOD_LO) + B(73 + i * 8, 235, 2, 1, WOOD_HI) for i in range(6)]
    hero_bot = sprite("..G.... .mmmmm. .mGmGm. .mmmmm. ..aaa.. .aaaaa. ..a.a.. ..k.k..", c, 74, 223)
    bug = sprite("k...k .rrr. rwrwr rrrrr k.k.k", c, 108, 226)
    out.append(clip + f'<g clip-path="url(#tvclip)">{hills}{cloud}{coin}<g class="ground">{"".join(ground)}</g>'
                      f'<g class="obstacle">{bug}</g><g class="jump">{hero_bot}</g>{B(69, 209, 40, 29, "url(#scan)")}</g>')
    return "".join(out)


# ---------- things on the desk
def keyboard():
    r = random.Random(5)
    rim = "#4A5950" if LIGHT_MODE else "#050706"
    plate = "#B8C5BD" if LIGHT_MODE else METAL
    hi = "#DFE7E2" if LIGHT_MODE else METAL_HI
    cap = "#4C5D53" if LIGHT_MODE else MUTED
    led = "#39D35E" if LIGHT_MODE else BRIGHT
    out = [B(235, 243, 66, 8, rim), B(236, 243, 64, 7, plate), B(237, 243, 62, 1, hi)]
    for row in range(2):
        for k in range(19):
            x, y = 239 + k * 3 + row, 245 + row * 2
            out.append(B(x, y, 2, 1, cap))
            if r.random() < .28:
                out.append(B(x, y, 2, 1, led, f'class="bulb" style="animation-duration:.9s;animation-delay:-{r.random():.2f}s"'))
    out.append(B(257, 249, 24, 1, cap))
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
    c = {"h": HAIR, "H": HAIR_HI, "s": SKIN, "S": SKIN_LO, "g": WHITE}
    hx, hy = 314, 212
    hair = {(hx + i, hy + j) for j, row in enumerate(head.split()[:16]) for i, ch in enumerate(row) if ch in "hH"}
    rim = shape({(x, y) for x, y in hair if (x, y - 1) not in hair}, "#72A878" if LIGHT_MODE else "#5E8F62")
    band_col = "#68786F" if LIGHT_MODE else METAL_HI
    cup_col = "#4E5D54" if LIGHT_MODE else METAL
    led_col = "#39D35E" if LIGHT_MODE else BRIGHT
    phones = shape(stroke_px(313, 224, 313, 214, 2) | stroke_px(313, 214, 319, 208, 2)
                   | stroke_px(319, 208, 331, 208, 2) | stroke_px(331, 208, 337, 214, 2)
                   | stroke_px(337, 214, 337, 224, 2), band_col)
    cups = "".join(B(x, 219, 5, 11, cup_col) + B(x, 219, 5, 1, METAL_HI) + B(x + 2, 221, 1, 7, led_col, 'class="bulb"')
                   for x in (311, 336))
    out.append(f'<g class="nod">{sprite(head, c, hx, hy)}{rim}{phones}{cups}</g>')
    # chair, nearest to the viewer
    chair_back = "#2B3630" if LIGHT_MODE else "#171E1B"
    chair_vent = "#1D2621" if LIGHT_MODE else METAL_LO
    out.append(B(310, 248, 32, 1, METAL_HI) + B(308, 249, 36, 27, chair_back) + B(310, 276, 32, 2, chair_back)
               + B(308, 249, 2, 27, METAL_HI) + B(342, 249, 2, 27, METAL_LO)
               + B(314, 252, 2, 24, "#28A745" if LIGHT_MODE else GREEN) + B(336, 252, 2, 24, "#28A745" if LIGHT_MODE else GREEN)
               + B(319, 254, 14, 8, chair_vent))
    out += [B(x, y, 1, 1, METAL) for x in range(319, 334, 3) for y in range(265, 275, 3)]
    out.append(B(304, 268, 8, 3, METAL_HI) + B(340, 268, 8, 3, METAL_HI) + B(306, 271, 3, 7, METAL)
               + B(343, 271, 3, 7, METAL) + B(306, 278, 40, 4, METAL) + B(323, 282, 6, 10, METAL_HI)
               + shape(stroke_px(324, 290, 309, 295, 2) | stroke_px(326, 290, 341, 295, 2), METAL)
               + B(306, 296, 5, 3, METAL_HI) + B(341, 296, 5, 3, METAL_HI) + B(324, 294, 4, 4, METAL_HI))
    return "".join(out)


def mug():
    steam_col = "#93A39A" if LIGHT_MODE else "#7D8A83"
    steam = "".join(
        f'<g class="steam" style="animation-delay:-{i * .8}s">{sprite(".w w. .w w. .w", {"w": steam_col}, x, 224)}</g>'
        for i, x in enumerate((392, 395, 398)))
    return (B(390, 233, 11, 11, RUST) + B(390, 233, 11, 1, "#E06A4E") + B(391, 234, 9, 2, "#2A170D")
            + B(398, 236, 3, 8, "#8E3826") + B(401, 235, 3, 1, RUST) + B(403, 236, 1, 4, RUST) + B(401, 240, 2, 1, RUST)
            + ptext("{", 392, 236, WHITE) + steam)


def duck():
    art = (".....aaaa.... ....aaaaaa... ....aakaaaoo. ....aaaaaaooo .....aaaa.... a...aaaaaa... aaaaaAAaaaa.. "
           ".aaaAAAAaaaa. .aaaaAAaaaaa. ..aaaaaaaaa.. ...AAAAAAA...")
    body_col = ("#E6AB22", "#AD7B0F") if LIGHT_MODE else ("#D29A1E", "#9A6C0E")
    return f'<g class="duck">{sprite(art, {"a": body_col[0], "A": body_col[1], "k": "#050706", "o": RUST}, 410, 233)}</g>'


def handheld():
    lcd = "#121D17" if LIGHT_MODE else SCREEN
    ball = f'<g class="bounce">{B(362, 234, 2, 2, "#46E368" if LIGHT_MODE else BRIGHT)}</g>'
    return (B(367, 242, 10, 2, METAL_HI) + B(357, 231, 30, 12, METAL) + B(357, 231, 30, 1, METAL_HI)
            + B(357, 232, 5, 10, "#D44D32" if LIGHT_MODE else RUST) + B(382, 232, 5, 10, "#14947E" if LIGHT_MODE else TEAL)
            + B(362, 233, 20, 8, lcd) + ball
            + B(358, 234, 3, 1, WHITE) + B(359, 233, 1, 3, WHITE) + B(384, 234, 1, 1, WHITE) + B(384, 238, 1, 1, WHITE)
            + B(364, 239, 6, 1, "#F0A824" if LIGHT_MODE else AMBER))


def lamp():
    arm_col = "#68786F" if LIGHT_MODE else METAL_HI
    shade_hi = "#98A79E" if LIGHT_MODE else METAL_HI
    shade_lo = "#627269" if LIGHT_MODE else METAL
    arm = stroke_px(461, 242, 468, 216, 2) | stroke_px(468, 216, 451, 203, 2)
    head = sprite("......mm ....mmMm ..mmMMMm mmMMMMMm mMMMMMMm .mMMMMm. ..aaaa..",
                  {"m": shade_hi, "M": shade_lo, "a": "#F5BE4F"}, 444, 200)
    return (B(452, 242, 18, 2, shade_hi) + B(456, 240, 10, 2, shade_lo) + shape(arm, arm_col)
            + B(467, 215, 3, 3, MUTED) + head)


def desk():
    r = random.Random(21)
    grain_cols = (WOOD_LO, "#9D6840") if LIGHT_MODE else (WOOD_LO, "#56361F")
    lip_hi = "#744828" if LIGHT_MODE else "#5A3A24"
    grain = []
    for _ in range(46):
        x, y = r.randint(0, 470), r.randint(246, 251)
        grain.append(B(x, y, r.randint(8, 34), 1, r.choice(grain_cols)))
    return (B(0, 244, 480, 8, WOOD) + "".join(grain) + B(0, 244, 480, 1, WOOD_HI) + B(0, 252, 480, 6, WOOD_LO)
            + B(0, 252, 480, 1, lip_hi))


def under_desk():
    alcove = "#DCE5DF" if LIGHT_MODE else "#080B09"
    floor = "#C9D5CD" if LIGHT_MODE else "#151B18"
    cable_col = "#6E7F75" if LIGHT_MODE else METAL
    pc_glass = "#222E27" if LIGHT_MODE else "#070A08"
    fan_well = "#16241C" if LIGHT_MODE else "#0B1410"
    led_green = "#39D35E" if LIGHT_MODE else BRIGHT
    out = [B(0, 258, 480, 42, alcove), B(0, 297, 480, 3, floor)]
    if LIGHT_MODE:
        out.append(B(0, 258, 480, 3, "#C6D2CA"))  # cast shadow directly beneath the desk
    out += [B(4, 258, 6, 40, WOOD_LO), B(470, 258, 6, 40, WOOD_LO)]
    for path in (((34, 258), (40, 268), (64, 272)), ((250, 258), (240, 282), (212, 296)),
                 ((380, 258), (388, 276), (372, 284))):
        cable = set()
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            cable |= stroke_px(x0, y0, x1, y1, 1)
        out.append(shape(cable, cable_col))
    # tower with two fans
    out.append(B(17, 263, 34, 35, METAL) + B(17, 263, 34, 1, METAL_HI) + B(20, 266, 24, 29, pc_glass)
               + B(46, 266, 2, 29, led_green, 'class="bulb"'))
    for cy in (274, 287):
        out.append(shape(disc(32, cy, 6), DGREEN) + shape(disc(32, cy, 5), fan_well))
        plus = shape(stroke_px(28, cy, 36, cy, 1) | stroke_px(32, cy - 4, 32, cy + 4, 1), METAL_HI)
        cross = shape(stroke_px(29, cy - 3, 35, cy + 3, 1) | stroke_px(29, cy + 3, 35, cy - 3, 1), METAL_HI)
        out.append(two_frames(plus, cross, .2))
    # server rack
    out.append(B(62, 262, 46, 36, METAL_LO) + B(62, 262, 46, 1, METAL_HI))
    r = random.Random(31)
    led_choices = ("#39D35E", "#39D35E", "#F0A824", "#1AB298") if LIGHT_MODE else (BRIGHT, BRIGHT, AMBER, TEAL)
    for i in range(5):
        y = 265 + i * 6
        out.append(B(65, y, 40, 5, METAL) + B(68, y + 2, 14, 1, METAL_LO))
        for k in range(4):
            color = r.choice(led_choices)
            out.append(B(88 + k * 4, y + 2, 2, 1, color,
                         f'class="bulb" style="animation-duration:{r.uniform(.7, 2.2):.1f}s;animation-delay:-{r.random():.2f}s"'))
    # books, crate, bin
    for i, (w, color) in enumerate(((38, TEAL), (34, RUST), (36, METAL_HI), (30, AMBER))):
        out.append(B(118 + i * 2, 292 - i * 5, w, 5, color)
                   + B(121 + i * 2, 294 - i * 5, w - 8, 1, "#000000", 'opacity=".25"' if LIGHT_MODE else 'opacity=".4"'))
    crate_hi = "#D8921C" if LIGHT_MODE else AMBER
    out.append(B(166, 275, 24, 23, "#8A5E12") + B(167, 276, 22, 21, crate_hi) + B(169, 278, 18, 17, "#8A5E12")
               + ptext("git", 170, 282, WHITE))
    paper = "#FFFFFF" if LIGHT_MODE else MUTED
    out.append(B(196, 282, 16, 16, METAL) + B(195, 280, 18, 3, METAL_HI) + B(199, 284, 1, 12, METAL_LO)
               + B(204, 284, 1, 12, METAL_LO) + B(209, 284, 1, 12, METAL_LO) + shape(disc(218, 295, 2), paper))
    # right side: console, cartridges, backpack
    out.append(B(356, 284, 40, 14, METAL) + B(356, 284, 40, 1, METAL_HI) + B(361, 289, 14, 2, METAL_LO)
               + B(386, 289, 3, 3, led_green, 'class="bulb"'))
    out.append(B(406, 280, 38, 18, WOOD))
    for i, color in enumerate((GREEN, RUST, AMBER, TEAL, METAL_HI, GREEN, RUST)):
        out.append(B(408 + i * 5, 275 + (i % 3), 4, 18, color) + B(409 + i * 5, 278 + (i % 3), 2, 5, WHITE, 'opacity=".45"'))
    out.append(B(406, 290, 38, 8, WOOD) + B(406, 290, 38, 1, WOOD_HI))
    out.append(B(450, 276, 18, 22, "#8A3626" if LIGHT_MODE else "#7C3224")
               + B(453, 273, 12, 3, "#8A3626" if LIGHT_MODE else "#7C3224") + B(453, 286, 12, 9, RUST)
               + B(455, 288, 8, 1, WHITE, 'opacity=".5"'))
    return "".join(out)


def deployed_popup(x, y):
    fill = "#E6F7EC" if LIGHT_MODE else "#0D2716"
    fg = DDGREEN if LIGHT_MODE else WHITE
    bubble = (B(x + 1, y - 1, 60, 17, BRIGHT) + B(x, y, 62, 15, BRIGHT) + B(x + 1, y, 60, 15, fill)
              + sprite("..b b.b .bb", {"b": BRIGHT}, x + 4, y + 15) + ptext("DEPLOYED!", x + 5, y + 4, fg))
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


def room_defs():
    if LIGHT_MODE:
        return (glow("neonglow", BRIGHT, .20) + glow("screenglow", GREEN, .10) + glow("moonglow", "#F5B942", .26)
                + glow("lamp", "#F0A93C", .16)
                + '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F5B942" stop-opacity=".16"/>'
                  '<stop offset="1" stop-color="#F5B942" stop-opacity="0"/></linearGradient>'
                + '<pattern id="scan" width="2" height="2" patternUnits="userSpaceOnUse">'
                  '<rect width="2" height="1" fill="#000000" opacity=".03"/></pattern>')
    return (glow("neonglow", BRIGHT, .34) + glow("screenglow", GREEN, .27) + glow("moonglow", TEAL, .30)
            + glow("lamp", "#E09A2E", .34)
            + '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F0A93C" stop-opacity=".30"/>'
              '<stop offset="1" stop-color="#F0A93C" stop-opacity="0"/></linearGradient>'
            + '<pattern id="scan" width="2" height="2" patternUnits="userSpaceOnUse">'
              '<rect width="2" height="1" fill="#000000" opacity=".22"/></pattern>')


def room(popup=(352, 186), tv=True):
    defs, monitor = main_monitor()
    mote_col = "#E8A830" if LIGHT_MODE else "#F0B648"
    motes = "".join(f'<rect class="mote" x="{x}" y="{y}" width="1" height="1" fill="{mote_col}" style="animation-delay:-{d}s"/>'
                    for x, y, d in ((438, 226, 0), (448, 234, 2), (430, 238, 4), (455, 222, 6), (442, 216, 7)))
    body = (string_lights(112) + neon_code(14, 127) + shelves() + drone(188, 121) + poster(216, 120)
            + night_window(420, 152, 30) + cat(432, 171) + under_desk() + desk() + logs_screen() + (game_tv() if tv else "")
            + monitor + keyboard() + handheld() + mug() + duck() + lamp()
            + '<polygon points="444,207 452,207 478,244 414,244" fill="url(#cone)"/>'
            + '<ellipse cx="447" cy="244" rx="46" ry="9" fill="url(#lamp)"/>' + motes
            + developer() + deployed_popup(*popup))
    return room_defs() + defs, body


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
    sweep_op = ".65" if LIGHT_MODE else ".55"
    sweep = (f'<g clip-path="url(#nmclip)"><g class="sweep"><polygon fill="{WHITE}" opacity="{sweep_op}" '
             f'points="-40,{top} -24,{top} -44,{bottom} -60,{bottom}"/></g></g>')
    return defs, "".join(bodies) + sweep


def status_sign(cx, y):
    led = "#55E873" if LIGHT_MODE else BRIGHT
    return (B(cx - 81, y, 162, 15, GREEN) + B(cx - 80, y + 1, 160, 13, DDGREEN)
            + B(cx - 74, y + 5, 5, 5, led, 'class="bulb" style="animation-duration:1.4s"')
            + ptext("OPEN TO FULL-TIME ROLES", cx - 63, y + 4, WHITE))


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
    return svg(int(w * 2.5), int(h * 2.5),
               f'<g transform="scale(2.5)" shape-rendering="crispEdges">{world(w, h, 1, body, top=True)}</g>',
               HERO_CSS, defs, HERO_LABEL, panel=False)


def hero_doc():
    w, h = 480, 300
    name = "HIMANSHU GUPTA"
    nd, nb = name_block([(name, (w - text_width(name, 5)) // 2, 25, 5)])
    rd, rb = room()
    role_sh = "#C9D8CF" if LIGHT_MODE else "#000000"
    body = (bricks(w, h) + status_sign(240, 5) + nb
            + centred("FULL STACK AI DEVELOPER", 240, 68, INK, 2, role_sh)
            + centred("I build what surrounds the model: retrieval, context and the agent harness.", 240, 89, MUTED)
            + centred("Junior product developer at VEGAH, based in India", 240, 100, INK) + rb)
    return pixel_svg(w, h, nd + rd, body)


def hero_mobile_doc():
    w, h = 240, 374
    nd, nb = name_block([("HIMANSHU", (w - text_width("HIMANSHU", 4)) // 2, 26, 4),
                         ("GUPTA", (w - text_width("GUPTA", 4)) // 2, 59, 4)])
    rd, rb = room(popup=(212, 134), tv=False)
    role_sh = "#C9D8CF" if LIGHT_MODE else "#000000"
    header = (status_sign(120, 5) + nb
              + centred("FULL STACK AI", 120, 96, INK, 2, role_sh) + centred("DEVELOPER", 120, 113, INK, 2, role_sh)
              + centred("I build what surrounds the model:", 120, 134, MUTED)
              + centred("retrieval, context and the", 120, 144, MUTED) + centred("agent harness.", 120, 154, MUTED)
              + centred("Junior product developer at VEGAH,", 120, 167, INK)
              + centred("based in India", 120, 177, INK))
    body = bricks(w, h) + f'<g transform="translate(-117,76)">{rb}</g>' + header
    return pixel_svg(w, h, nd + rd, body)


def hero():
    use_theme("dark")
    save("hero.svg", hero_doc())
    use_theme("light")
    save("hero-light.svg", hero_doc())
    use_theme("dark")


def hero_mobile():
    use_theme("dark")
    dark_doc = hero_mobile_doc()
    use_theme("light")
    light_doc = hero_mobile_doc()
    use_theme("dark")
    save("hero-mobile.svg", adaptive_svg(dark_doc, light_doc))


# ---------------------------------------------------------------- pixel panels (same 2.5x grid as the header)
PANEL_CSS = (HERO_CSS +
             ".march{animation:march .6s steps(6) infinite}@keyframes march{to{transform:translateX(6px)}}"
             ".scanline{animation:scanline 3s steps(29) infinite alternate}@keyframes scanline{to{transform:translateY(29px)}}"
             ".bubble{animation:bubble 2s steps(12) infinite}@keyframes bubble{0%{transform:translateY(0);opacity:1}100%{transform:translateY(-16px);opacity:0}}"
             ".rank{opacity:0;animation:rank 4.5s steps(1) infinite}@keyframes rank{0%{opacity:1}33%{opacity:0}}"
             ".press{animation:press 6s steps(1) infinite}@keyframes press{0%{transform:translateY(2px)}6%{transform:translateY(0)}}"
             ".glint{opacity:0;animation:glint 6s steps(1) infinite}@keyframes glint{0%{opacity:1}6%{opacity:0}}"
             ".launch{animation:launch 9s linear infinite}@keyframes launch{0%,40%{transform:translateY(0)}100%{transform:translateY(-170px)}}"
             ".type{animation:type .3s steps(1) backwards}@keyframes type{from{opacity:0}}")


def slab(x, y, w, h, color, extra=""):
    """A rectangle with stepped pixel corners."""
    return (f'<path d="M{x + 2} {y}h{w - 4}v1h1v1h1v{h - 4}h-1v1h-1v1h-{w - 4}v-1h-1v-1h-1v-{h - 4}h1v-1h1z" '
            f'fill="{color}" {extra}/>')


def panel_doc(w, h, body, label, defs="", framed=False):
    return svg(int(w * 2.5), int(h * 2.5), f'<g transform="scale(2.5)" shape-rendering="crispEdges">{body}</g>',
               PANEL_CSS, defs, label, panel=framed)


def pixel_panel(name, w, h, body, label, defs="", framed=False):
    save(name, panel_doc(w, h, body, label, defs=defs, framed=framed))


def save_themed_pair(stem, desktop_fn, mobile_fn):
    """Writes <stem>.svg (dark), <stem>-light.svg (light) and <stem>-mobile.svg (adaptive)."""
    use_theme("dark")
    save(f"{stem}.svg", desktop_fn())
    dark_m = mobile_fn()
    use_theme("light")
    save(f"{stem}-light.svg", desktop_fn())
    light_m = mobile_fn()
    use_theme("dark")
    save(f"{stem}-mobile.svg", adaptive_svg(dark_m, light_m))


# ---------- official logos (files in ./logos, sources listed in logos/SOURCES.tsv)
LOGOS = Path(__file__).parent / "logos"
ON_DARK = {"github": "#181616", "react-router": "#121212", "aws": "#252f3e",
           "pandas": "#130754"}  # near-black marks use their light version on dark keys only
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
            if not LIGHT_MODE and slug in ON_DARK:
                value = value.replace(ON_DARK[slug], INK)
            attrs.append(f'{local}="{esc(value)}"')
        if not LIGHT_MODE and slug == "nextjs" and tag == "circle":
            attrs.append(f'stroke="{INK}" stroke-width="7"')
        return f"<{tag} {' '.join(attrs)}>{''.join(clean(child) for child in element)}</{tag}>"

    inner = "".join(clean(child) for child in root)
    tints = {"vercel": INK, "expressjs": INK, "react-query": "#FF4154"}
    paint = root.get("fill") or tints.get(slug)
    fill = f'fill="{paint}"' if paint else ""
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{root.get("viewBox")}" '
            f'overflow="visible" shape-rendering="geometricPrecision" {fill}>{inner}</svg>')


# ---------- toolkit stack
def stack_groups():
    return [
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
    if LIGHT_MODE:
        base, edge, face = mix(color, "#5D7065", .62), mix(color, "#8EA095", .45), mix(color, "#FFFFFF", .88)
        glint_col, glint_op = "#FFFFFF", ".55"
    else:
        base, edge, face = mix(color, BG0, .62), mix(color, WALL, .42), mix(color, WALL, .87)
        glint_col, glint_op = mix(color, INK, .25), ".3"
    timing = f'style="animation-delay:-{6 - delay % 6:.2f}s"'
    return (slab(x, y + 2, KEY_W, KEY_H, base) + f'<g class="press" {timing}>'
            + slab(x, y, KEY_W, KEY_H, edge) + slab(x + 1, y + 1, KEY_W - 2, KEY_H - 2, face)
            + slab(x, y, KEY_W, KEY_H, glint_col, f'class="glint" fill-opacity="{glint_op}" {timing}')
            + logo(name, x + KEY_W // 2 - 8, y + 3, 16) + centred(name, x + KEY_W // 2, y + 22, INK) + "</g>")


def group_header(name, color, x, y, width):
    light = mix(color, INK, .20 if LIGHT_MODE else .25)
    end = x + 10 + text_width(name)
    rule = mix(color, WALL, .66 if LIGHT_MODE else .6)
    return B(x, y + 2, 3, 3, light) + ptext(name, x + 6, y, light) + B(end, y + 3, x + width - end, 1, rule)


def key_group(index, x, y, delay):
    name, color, items = stack_groups()[index]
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
    fill = "#E2F0E6" if LIGHT_MODE else "#141F19"
    return (slab(x + 1, y + 1, w - 2, 22, fill, f'class="bulb" style="animation-delay:-{i * .8}s"')
            + two_frames(shape(first, MUTED), shape(second, MUTED), .8)
            + sprite(LEARNING_ICONS[i], {"w": BRIGHT}, left, y + 7) + ptext(name, left + 13, y + 8, INK))


def stack_label():
    return ("Tech stack. " + " ".join(f"{n}: {', '.join(i)}." for n, _, i in stack_groups())
            + " Currently learning: " + ", ".join(LEARNING) + ".")


def stack_desktop_doc():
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
    return panel_doc(w, h, world(w, h, 70, "".join(body)), stack_label())


def stack_mobile_doc():
    w = 240
    body, y = [], 9
    for index in range(len(stack_groups())):
        part, y = key_group(index, 6, y, index * .8)
        body.append(part)
    body.append(group_header("Learning now", STEEL, 6, y + 2, 228))
    y += 14
    body += [ghost_key(6, y, 112, 0), ghost_key(122, y, 112, 1), ghost_key(64, y + 28, 112, 2)]
    h = y + 61
    return panel_doc(w, h, world(w, h, 71, "".join(body)), stack_label())


def stack_desktop():
    save_themed_pair("stack", stack_desktop_doc, stack_mobile_doc)


def stack_mobile():
    pass  # written by stack_desktop via save_themed_pair


# ---------------------------------------------------------------- link buttons and footer
def button_specs():
    return [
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


SHORT = {"portfolio": "web", "email": "mail", "linkedin": "in", "x": "x", "hashnode": "blog"}
ABOUT = ("Hi, I'm Himanshu. I believe AI-driven development is how good products reach the market quickly, and I'm "
         "looking for a full-time role where I can grow into a great engineer and contribute to ambitious tech products.")


def buttons():
    """Five slices, each a fifth of the page, that line up into one row of keys."""
    total = len(button_specs())
    for i in range(total):
        def make_btn(mobile=False, idx=i):
            slug, label, color, icon = button_specs()[idx]
            w, key = (48, 42) if mobile else (96, 86)
            h, x = 38, (w - key) // 2
            icon_col = mix(color, INK, .12 if LIGHT_MODE else .35)
            timing = f'style="animation-delay:-{6 - idx * .25:.2f}s"'
            if mobile:
                face = sprite(icon, {"w": icon_col}, w // 2 - 4, 8) + centred(SHORT[slug], w // 2, 19, INK)
            else:
                left = (w - text_width(label) - 13) // 2
                face = sprite(icon, {"w": icon_col}, left, 13) + ptext(label, left + 13, 14, INK)
            if LIGHT_MODE:
                base, edge, top_face = mix(color, "#5D7065", .60), mix(color, "#8EA095", .42), mix(color, "#FFFFFF", .87)
                glint_col, glint_op = "#FFFFFF", ".55"
            else:
                base, edge, top_face = mix(color, BG0, .55), mix(color, WALL, .3), mix(color, WALL, .84)
                glint_col, glint_op = icon_col, ".3"
            body = (slab(x, 8, key, 25, base) + f'<g class="press" {timing}>'
                    + slab(x, 5, key, 25, edge) + slab(x + 1, 6, key - 2, 23, top_face)
                    + slab(x, 5, key, 25, glint_col, f'class="glint" fill-opacity="{glint_op}" {timing}') + face + "</g>")
            return panel_doc(w, h, world(w, h, 20 + idx, body, left=idx == 0, right=idx == total - 1), label)

        slug = button_specs()[i][0]
        save_themed_pair(f"btn-{slug}", lambda i_=i: make_btn(False, i_), lambda i_=i: make_btn(True, i_))


def bulbs(w, y):
    """The header's string lights, reused as the line between parts of the page."""
    wire = {(x, y + round(3 * math.sin(math.pi * (x % 60) / 60))) for x in range(2, w - 2)}
    cord = "#4A5850" if LIGHT_MODE else METAL_HI
    socket = "#6E7E75" if LIGHT_MODE else METAL_HI
    colors = ("#28A745", "#E59819", "#D64D31", "#14967F") if LIGHT_MODE else (BRIGHT, AMBER, RUST, TEAL)
    out = [shape(wire, cord)]
    for i, x in enumerate(range(9, w - 8, 15)):
        top = y + round(3 * math.sin(math.pi * (x % 60) / 60)) + 1
        out.append(f'<g class="bulb" style="animation-delay:-{(i % 6) * .4:.1f}s">' + B(x, top, 2, 1, socket)
                   + B(x - 1, top + 1, 4, 3, colors[i % 4]) + B(x, top + 4, 2, 1, colors[i % 4]) + "</g>")
    return "".join(out)


def sign(slug, title):
    def make_sign(w):
        h, plate = 38, text_width(title, 2) + 32
        x = w // 2 - plate // 2
        chain = "#6A7A71" if LIGHT_MODE else METAL_HI
        led = "#55E873" if LIGHT_MODE else BRIGHT
        body = (bulbs(w, 5) + B(x + 9, 7, 1, 9, chain) + B(x + plate - 10, 7, 1, 9, chain)
                + slab(x, 15, plate, 20, GREEN) + slab(x + 1, 16, plate - 2, 18, DDGREEN)
                + B(x + 7, 22, 5, 5, led, 'class="bulb" style="animation-duration:1.4s"')
                + centred(title, w // 2 + 5, 18, WHITE, 2, "#06200D" if LIGHT_MODE else "#000000"))
        return panel_doc(w, h, world(w, h, len(title), body), title.capitalize())

    save_themed_pair(f"sign-{slug}", lambda: make_sign(480), lambda: make_sign(240))


def about():
    """The introduction, printed in a terminal window."""
    def make_about(w):
        x, inner = 8, w - 16
        lines = textwrap.wrap(ABOUT, (inner - 20) // 6)
        h = 47 + (len(lines) + 1) * 11
        border = "#98A79E" if LIGHT_MODE else METAL_HI
        bar = "#E2EBE5" if LIGHT_MODE else METAL_LO
        dots = ("#D94E34", "#E5A01D", "#28A745") if LIGHT_MODE else (RUST, AMBER, GREEN)
        out = [slab(x, 5, inner, h - 10, border), slab(x + 1, 6, inner - 2, h - 12, SCREEN),
               B(x + 3, 8, inner - 6, 11, bar), B(x + 7, 12, 3, 3, dots[0]), B(x + 13, 12, 3, 3, dots[1]),
               B(x + 19, 12, 3, 3, dots[2]), ptext("about.md", x + 28, 10, MUTED), ptext("> cat about.md", x + 10, 24, BRIGHT)]
        y = 24
        for i, line in enumerate(lines):
            y += 11
            out.append(f'<g class="type" style="animation-delay:{.4 + i * .3:.1f}s">{ptext(line, x + 10, y, INK)}</g>')
        y += 11
        out.append(ptext(">", x + 10, y, BRIGHT) + B(x + 19, y, 5, 7, BRIGHT, 'class="cur"'))
        return panel_doc(w, h, world(w, h, 31, "".join(out)), ABOUT)

    save_themed_pair("about", lambda: make_about(480), lambda: make_about(240))


def skyline(w, ground, seed):
    r = random.Random(seed)
    city, lit, blink = [], set(), set()
    bldg = "#C4D3CA" if LIGHT_MODE else "#121B17"
    roof = "#92A399" if LIGHT_MODE else METAL
    win_a = "#EBF3EE" if LIGHT_MODE else "#8A5E12"
    win_b = "#F2B84B" if LIGHT_MODE else AMBER
    x = 4
    while x < w - 10:
        width, height = r.randint(12, 26), r.randint(14, 40)
        width = min(width, w - 4 - x)
        top = ground - height
        city.append(B(x, top, width, height, bldg) + B(x, top, width, 1, roof))
        for i in range(x + 2, x + width - 3, 5):
            for j in range(top + 3, ground - 3, 6):
                if r.random() < (.42 if LIGHT_MODE else .3):
                    target = blink if r.random() < .2 else lit
                    target |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
        x += width + r.randint(1, 3)
    return "".join(city) + shape(lit, win_a) + shape(blink, win_b, 'class="bulb"')


def rooftop_dev(x, ground):
    art = ("......hhhhhh...... ....hhhhHHhhhh.... ...hhHHhhhhhhhh... ..mhhhhhhhhhhhhm.. .mmhhhhhhhhhhhhmm. "
           ".mmhhhhhhhhhhhhmm. ..mshhhhhhhhhhsm.. ....hhhhhhhhhh.... ......ssssss...... ......SSSSSS...... "
           "...gGGGggggGGGg... ..gGggggggggggGg.. .gGggggggggggggGg. .gGggddddddddggGg. .gGggggggggggggGg. "
           ".gGggggggggggggGg. .gggggggggggggggg. ..kkkkkkkkkkkkkk.. .kkkkkk....kkkkkk.")
    colors = {"h": HAIR, "H": HAIR_HI, "m": "#35C958" if LIGHT_MODE else BRIGHT, "s": SKIN, "S": SKIN_LO,
              "g": DGREEN, "G": GREEN, "d": DDGREEN, "k": "#2A3A33"}
    rows = art.split()
    hair = {(x + i, ground - len(rows) + j) for j, row in enumerate(rows[:8]) for i, c in enumerate(row) if c in "hH"}
    rim = shape({(px, py) for px, py in hair if (px, py - 1) not in hair}, "#6FA874")
    lid_rim = "#6E7F75" if LIGHT_MODE else METAL_HI
    laptop = (B(x - 17, ground - 11, 14, 10, lid_rim) + B(x - 16, ground - 10, 12, 8, SCREEN)
              + B(x - 14, ground - 9, 6, 1, BRIGHT) + B(x - 13, ground - 7, 8, 1, AMBER)
              + B(x - 14, ground - 5, 5, 1, BRIGHT, 'class="bulb"') + B(x - 19, ground - 1, 18, 1, MUTED))
    return (f'<ellipse cx="{x}" cy="{ground - 6}" rx="30" ry="18" fill="url(#g)"/>' + laptop
            + sprite(art, colors, x, ground - len(rows)) + rim)


def footer_scene(w, h, heading, fact, dev_x):
    ground = h - 16
    r = random.Random(w)
    if LIGHT_MODE:
        sky_deco = (shape(disc(20, 16, 9), "#F8E3A3") + shape(disc(20, 16, 6), "#F5A623")
                    + shape(disc(20, 16, 3), "#FFD460")
                    + B(20, 5, 1, 2, "#F0AD2E", 'class="tw"') + B(20, 26, 1, 2, "#F0AD2E", 'class="tw"')
                    + B(9, 16, 2, 1, "#F0AD2E", 'class="tw"') + B(30, 16, 2, 1, "#F0AD2E", 'class="tw"'))
        cloud_spots = ((56, 16), (w - 86, 18), (w - 150, 11)) if w > 300 else ((44, 78), (w - 66, 82))
        for cx, cy in cloud_spots:
            sky_deco += (B(cx + 3, cy, 10, 2, "#FFFFFF") + B(cx + 1, cy + 2, 15, 3, "#FFFFFF")
                         + B(cx, cy + 4, 17, 2, "#DDE8E1"))
    else:
        stars_ = "".join(B(r.randint(4, w - 5), r.randint(4, ground - 30), 1, 1, r.choice((WHITE, BRIGHT, AMBER)),
                           f'class="tw" style="animation-delay:-{r.uniform(0, 5):.1f}s"') for _ in range(w // 8))
        moon = shape(disc(20, 16, 6) - disc(23, 13, 6), "#D6A23E")
        shooting = f'<g class="shoot">{shape(stroke_px(w - 70, 10, w - 60, 6, 1), NEON)}</g>'
        sky_deco = stars_ + moon + shooting
    rocket_art = ("....w.... ...www... ..wwwww.. ..wtttw.. ..wtttw.. ..wwwww.. ..wwwww.. .rwwwwwr. rrwwwwwrr "
                  "rr.kkk.rr")
    rx = w - 26
    flames = two_frames(sprite("aaa .a. .a.", figure_colors(), rx + 3, ground - 1),
                        sprite("a.a a.a .a.", figure_colors(), rx + 3, ground - 1), .25)
    rocket = f'<g class="launch">{flames}{sprite(rocket_art, figure_colors(), rx, ground - 11)}</g>'
    head_sh = "#C5D8CC" if LIGHT_MODE else DDGREEN
    fact_col = GREEN if LIGHT_MODE else mix(BRIGHT, INK, .25)
    text_ = "".join(centred(s, w // 2, y, INK, 2, head_sh) for s, y in heading)
    text_ += "".join(centred(s, w // 2, y, fact_col) for s, y in fact)
    ledge_fill = "#CFDAD3" if LIGHT_MODE else "#1A231F"
    ledge = (B(2, ground, w - 4, 14, ledge_fill) + B(2, ground, w - 4, 1, METAL_HI)
             + "".join(B(x, ground + 6, 1, 6, METAL) for x in range(14, w - 10, 24)) + B(2, ground + 6, w - 4, 1, METAL))
    label = "Let's build something ambitious. Fun fact: I'm a good prompt engineer too."
    body = world(w, h, 80, sky_deco + skyline(w, ground, w) + ledge
                 + rooftop_dev(dev_x, ground) + cat(dev_x + 21, ground - 13) + rocket + text_, bottom=True)
    return body, label


def footer():
    def desktop_doc():
        body, label = footer_scene(480, 118, [("Let's build something ambitious", 14)],
                                   [("Fun fact: I'm a good prompt engineer too.", 36)], 92)
        return panel_doc(480, 118, body, label, glow("g", BRIGHT, .14 if LIGHT_MODE else .25))

    def mobile_doc():
        body, label = footer_scene(240, 150, [("Let's build", 12), ("something ambitious", 31)],
                                   [("Fun fact: I'm a good prompt", 54), ("engineer too.", 65)], 48)
        return panel_doc(240, 150, body, label, glow("g", BRIGHT, .14 if LIGHT_MODE else .25))

    save_themed_pair("footer", desktop_doc, mobile_doc)


if __name__ == "__main__":
    hero()
    hero_mobile()
    about()
    sign("toolkit", "TOOLKIT")
    sign("stats", "GITHUB STATS")
    sign("3d", "MY YEAR IN 3D")
    stack_desktop()
    stack_mobile()
    buttons()
    footer()
    for f in sorted(ROOT.rglob("*.svg")):
        print(f"{f.relative_to(ROOT)!s:40} {f.stat().st_size / 1024:7.1f} KB")

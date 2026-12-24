"""Draws this year's GitHub contributions as a pixel-art 3D city.

Writes assets/skyline.svg and assets/skyline-mobile.svg. The workflow in
.github/workflows/profile-3d.yml runs it once a day. No third-party packages.
"""
import json
import os
import random
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[2]
LOGIN = os.environ.get("GITHUB_LOGIN") or "devhimanshuu"
IST = timezone(timedelta(hours=5, minutes=30))  # "today" and the new year follow India time
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()

# the same colours as the rest of the profile
BG0, INK, MUTED = "#0A0C0B", "#E2E9E4", "#8B968F"
GREEN, AMBER, RUST, BRIGHT, NEON = "#2EA043", "#C98A1C", "#C4533A", "#3FC95F", "#7BEA98"
WALL, METAL, METAL_HI, DDGREEN = "#0E1311", "#2C3632", "#4E5C55", "#0C3318"
TOPS = {1: "#1A5C31", 2: "#259349", 3: "#38C25D", 4: "#86F5A2"}  # quiet day to busiest day
GROUND, FUTURE = "#1A231F", "#141B17"
BRICK = "#161E1A"


# ---------------------------------------------------------------- contribution data
def request(url, data=None, headers=None):
    head = {"User-Agent": "profile-skyline", **(headers or {})}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=head), timeout=60) as response:
        return response.read().decode("utf-8")


def parse_api(payload):
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    levels = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    return {date.fromisoformat(d["date"][:10]): (d["contributionCount"], levels[d["contributionLevel"]])
            for week in calendar["weeks"] for d in week["contributionDays"]}


def from_api(year, token):
    query = ("query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection("
             "from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount "
             "contributionLevel}}}}}}")
    body = {"query": query, "variables": {"login": LOGIN, "from": f"{year}-01-01T00:00:00Z",
                                          "to": f"{year}-12-31T23:59:59Z"}}
    return parse_api(json.loads(request("https://api.github.com/graphql", json.dumps(body).encode(),
                                        {"Authorization": f"bearer {token}"})))


def parse_page(html, year):
    counts = {}
    for target, text in re.findall(r'<tool-tip[^>]*?\sfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        first = text.split()[0].replace(",", "")
        counts[target] = int(first) if first.isdigit() else 0
    days = {}
    for cell in re.findall(r"<td[^>]*\sdata-date=[^>]*>", html):
        day = date.fromisoformat(re.search(r'data-date="([^"]+)"', cell)[1])
        ident = re.search(r'\sid="([^"]+)"', cell)[1]
        level = int(re.search(r'data-level="(\d)"', cell)[1])
        days[day] = (counts.get(ident, 0), level)
    total = re.search(r"<h2[^>]*>\s*([\d,]+)\s+contributions?\s+in\s+" + str(year), html)
    found = sum(c for d, (c, _) in days.items() if d.year == year)
    if not total or int(total[1].replace(",", "")) != found:
        raise RuntimeError(f"the public page did not add up (heading {total and total[1]}, days {found})")
    return days


def load(year, today):
    token = os.environ.get("GITHUB_TOKEN")
    try:  # the public page first: it shows exactly what visitors see on the profile
        days = parse_page(request(f"https://github.com/users/{LOGIN}/contributions?from={year}-01-01&to={year}-12-31",
                                  headers={"X-Requested-With": "XMLHttpRequest"}), year)
    except Exception as error:
        if not token:
            raise
        print("public page failed, asking the API instead:", error)
        days = from_api(year, token)
    past = (today - date(year, 1, 1)).days
    if sum(1 for d in days if d.year == year and d < today) < past * .95:
        raise RuntimeError("too many days are missing; keeping the old picture")
    return days


def summarise(days, year, today):
    start, total, active, longest, run, months = date(year, 1, 1), 0, 0, 0, 0, [0] * 12
    best_day, best = None, 0
    day = start
    while day <= today:
        count = days.get(day, (0, 0))[0]
        total += count
        months[day.month - 1] += count
        active += count > 0
        run = run + 1 if count else 0
        longest = max(longest, run)
        if count > best:
            best_day, best = day, count
        day += timedelta(1)
    day = today if days.get(today, (0, 0))[0] else today - timedelta(1)  # today may not have started yet
    current = 0
    while day >= start and days.get(day, (0, 0))[0]:
        current += 1
        day -= timedelta(1)
    return {"total": total, "active": active, "longest": longest, "current": current,
            "best": best, "best_day": best_day, "months": months}


# ---------------------------------------------------------------- pixel drawing
def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


_GLYPHS = """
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
, ..... ..... ..... ..... ..... ..#.. ..#.. .#...
. ..... ..... ..... ..... ..... .##.. .##..
j ...#. ..... ..##. ...#. ...#. ...#. #..#. .##..
k #.... #.... #..#. #.#.. ##... #.#.. #..#.
q ..... ..... .##.# #..## #...# .#### ....# ....#
z ..... ..... ##### ...#. ..#.. .#... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
' ..#.. ..#.. ..... ..... ..... ..... .....
"""
FONT = {line[0]: line[2:].split() for line in _GLYPHS.strip().splitlines()}
FONT[" "] = []
DIGITS = dict(zip("0123456789", (
    "###|#.#|#.#|#.#|###", ".#.|##.|.#.|.#.|###", "##.|..#|.#.|#..|###", "##.|..#|.#.|..#|##.", "#.#|#.#|###|..#|..#",
    "###|#..|##.|..#|##.", ".##|#..|###|#.#|###", "###|..#|.#.|.#.|.#.", "###|#.#|###|#.#|###", "###|#.#|###|..#|##.")))


def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def B(x, y, w, h, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def run_path(runs, color, extra=""):
    """runs: (x, y, width, height) blocks of one colour, as a single path."""
    d = "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in runs)
    return f'<path d="{d}" fill="{color}" {extra}/>'


def width_of(s, scale=1):
    return len(s) * 6 * scale - scale


def ptext(s, x, y, color, scale=1):
    runs = [(x + (i * 6 + k) * scale, y + j * scale, scale, scale) for i, char in enumerate(s)
            for j, row in enumerate(FONT[char]) for k, c in enumerate(row) if c == "#"]
    return run_path(runs, color) if runs else ""


def centred(s, cx, y, color, scale=1, shadow=None):
    x = cx - width_of(s, scale) // 2
    return (ptext(s, x + 1, y + 1, shadow, scale) if shadow else "") + ptext(s, x, y, color, scale)


def small_number(n, cx, y, color):
    s = str(n)
    x = cx - (len(s) * 4 - 1) // 2
    runs = [(x + i * 4 + k, y + j, 1, 1) for i, char in enumerate(s)
            for j, row in enumerate(DIGITS[char].split("|")) for k, c in enumerate(row) if c == "#"]
    return run_path(runs, color)


def slab(x, y, w, h, color, extra=""):
    return (f'<path d="M{x + 2} {y}h{w - 4}v1h1v1h1v{h - 4}h-1v1h-1v1h-{w - 4}v-1h-1v-1h-1v-{h - 4}h1v-1h1z" '
            f'fill="{color}" {extra}/>')


def cube(cx, cy, height, footprint, top, left, right):
    """A pixel-perfect isometric block. footprint: (row, half width) of its top face."""
    out = [run_path([(cx - half, cy - height + dy, 2 * half, 1) for dy, half in footprint], top)]
    if height:
        widest = max(half for _, half in footprint)
        columns = []
        for dx in range(-widest, widest):
            bottom = max(dy for dy, half in footprint if -half <= dx < half)
            side = dx >= 0
            if columns and columns[-1][2:] == [bottom, side]:
                columns[-1][1] += 1
            else:
                columns.append([dx, 1, bottom, side])
        for side, color in ((False, left), (True, right)):
            out.append(run_path([(cx + dx, cy - height + bottom + 1, w, height)
                                 for dx, w, bottom, s in columns if s == side], color))
    return "".join(out)


BIG = ((-3, 1), (-2, 3), (-1, 5), (0, 5), (1, 3), (2, 1))  # on a 16 x 8 cell
SMALL = ((-2, 1), (-1, 3), (0, 3), (1, 1))  # on a 12 x 6 cell


def world(w, h, seed, content, top=False, bottom=False, left=True, right=True):
    """One slice of a single tall wall. Every picture uses the same bricks and side rails,
    so stacked with no gap the README reads as one scene. Only the first and last slice are rounded."""
    r = random.Random(seed)
    bricks = []
    for row, y in enumerate(range(12, h - 2, 9)):
        for x in range(8 + (row % 2) * 10, w - 14, 21):
            if r.random() < .14:
                bricks += [(x, y, 13, 1), (x, y - 4, 1, 4)]
    out = B(0, 0, w, h, WALL) + run_path(bricks, BRICK) + content
    out += (B(0, 0, 2, h, METAL) if left else "") + (B(w - 2, 0, 2, h, METAL) if right else "")
    if not (top or bottom):
        return out
    if top:
        outline = f"M4 0H{w - 4}v1h2v1h1v2h1V{h}H0V4h1V2h1V1h2z"
        out += B(2, 0, w - 4, 2, METAL) + B(10, 0, 40, 1, BRIGHT)
    else:
        outline = f"M0 0H{w}V{h - 4}h-1v2h-1v1h-2v1H4v-1H2v-1H1v-2H0z"
        out += B(2, h - 2, w - 4, 2, METAL) + B(w - 50, h - 1, 40, 1, BRIGHT)
    return f'<clipPath id="edge"><path d="{outline}"/></clipPath><g clip-path="url(#edge)">{out}</g>'


class City:
    def __init__(self, days, stats, year, today):
        self.days, self.stats, self.year, self.today = days, stats, year, today
        jan = date(year, 1, 1)
        self.sunday = jan - timedelta((jan.weekday() + 1) % 7)
        self.weeks = (date(year, 12, 31) - self.sunday).days // 7 + 1
        self.peak = max(stats["best"], 1)

    def block(self, weeks, x0, y0, step, footprint, tallest, out_top):
        """Draws a run of weeks, back to front. Returns the markers that sit above everything."""
        r = random.Random(self.year)
        sx, sy = step
        for w in weeks:
            column = []
            for d in range(7):
                day = self.sunday + timedelta(w * 7 + d)
                if day.year != self.year:
                    continue
                cx, cy = x0 + (w - weeks[0] - d) * sx, y0 + (w - weeks[0] + d) * sy
                count, level = self.days.get(day, (0, 0))
                if day > self.today:
                    column.append(cube(cx, cy, 0, footprint, FUTURE, FUTURE, FUTURE))
                    column.append(B(cx - 1, cy - 1, 2, 1, METAL))
                    height = 0
                elif not count:
                    height = 1
                    column.append(cube(cx, cy, height, footprint, GROUND, mix(GROUND, BG0, .4), mix(GROUND, BG0, .6)))
                else:
                    height = 3 + round((tallest - 3) * (count / self.peak) ** .72)
                    top = TOPS[max(level, 1)]
                    column.append(cube(cx, cy, height, footprint, top, mix(top, BG0, .42), mix(top, BG0, .64)))
                    if height >= tallest * .34 and sx >= 8:  # lit windows on the taller towers
                        for k in range(4, height - 3, 6):
                            for wx, wy in ((cx - 4, cy - height + k + 1), (cx + 2, cy - height + k + 2)):
                                if r.random() < .45:
                                    blink = f'class="bulb" style="animation-delay:-{r.random() * 3:.1f}s"' if r.random() < .2 else ""
                                    column.append(B(wx, wy, 2, 2, "#F0B648", blink))
                if day == self.today:
                    out_top["today"] = (cx, cy - height)
                if day == self.stats["best_day"]:
                    out_top["best"] = (cx, cy - height)
            out_top["body"].append(f'<g class="wk" style="animation-delay:{w * .06:.2f}s">{"".join(column)}</g>')

    def months(self, weeks, x0, y0, step):
        sx, sy, out = step[0], step[1], []
        for m in range(12):
            w = (date(self.year, m + 1, 1) - self.sunday).days // 7
            if w in weeks:
                i = w - weeks[0]
                x, y = x0 + (i - 6) * sx - 14, y0 + (i + 6) * sy + (9 if sy == 4 else 7)
                color = INK if m + 1 == self.today.month else MUTED
                out.append(ptext(MONTHS[m], max(3, x), y, color))
        return "".join(out)

    def markers(self, spots):
        out = []
        if "best" in spots:
            x, y = spots["best"]
            flag = B(x + 1, y - 17, 9, 6, AMBER) + B(x + 3, y - 15, 3, 2, "#FFE2A0")
            wave = B(x + 1, y - 17, 8, 6, AMBER) + B(x + 9, y - 16, 2, 6, AMBER) + B(x + 3, y - 14, 3, 2, "#FFE2A0")
            out.append(B(x, y - 18, 1, 17, INK) + f'<g class="fa">{flag}</g><g class="fb">{wave}</g>')
        if "today" in spots:
            x, y = spots["today"]
            if spots.get("best") == spots["today"]:
                y -= 18  # sit above the flag
            out.append(B(x, y - 9, 1, 8, MUTED) + B(x - 1, y - 11, 3, 3, "#FF6B4A", 'class="bulb"')
                       + slab(x - 18, y - 24, 35, 11, "#2A130D") + ptext("today", x - 15, y - 22, INK))
        return "".join(out)

    def tiles(self, x, y, width, gap):
        s = self.stats
        best_on = f'best, {s["best_day"].day} {MONTHS[s["best_day"].month - 1]}' if s["best_day"] else "best day"
        items = (("longest streak", plural(s["longest"], "day"), GREEN), ("current streak", plural(s["current"], "day"), BRIGHT),
                 (best_on, str(s["best"]), AMBER), ("active days", str(s["active"]), RUST))
        out = []
        for i, (label, value, color) in enumerate(items):
            left, top = x + (i % 2) * (width + gap), y + (i // 2) * 34
            out.append(slab(left, top, width, 30, mix(color, WALL, .45)) + slab(left + 1, top + 1, width - 2, 28, mix(color, WALL, .88))
                       + centred(value, left + width // 2, top + 4, INK, 2) + centred(label, left + width // 2, top + 20, mix(color, INK, .35)))
        return "".join(out)

    def chart(self, x, base, pitch, tall):
        values = self.stats["months"]
        peak = max(max(values), 1)
        out = [ptext("by month", x, base - tall - 18, INK)]
        for i, value in enumerate(values):
            left = x + i * pitch
            height = max(2, round(tall * value / peak)) if value else 1
            future = i + 1 > self.today.month
            now = i + 1 == self.today.month
            color = FUTURE if future else (BRIGHT if now else GREEN)
            out.append(B(left, base - height, pitch - 4, height, color))
            if value:
                out.append(B(left, base - height, pitch - 4, 1, NEON) + small_number(value, left + (pitch - 4) // 2, base - height - 7, INK if now else MUTED))
            out.append(B(left, base, pitch - 4, 1, METAL_HI) + ptext(MONTHS[i][0], left + (pitch - 9) // 2, base + 4, INK if now else MUTED))
        return "".join(out)

    def legend(self, x, y):
        out = [ptext("less", x, y, MUTED), B(x + 28, y, 7, 7, GROUND)]
        out += [B(x + 28 + 9 * level, y, 7, 7, TOPS[level]) for level in range(1, 5)]
        out.append(ptext("more", x + 75, y, MUTED))
        return "".join(out)

    def header(self, cx, y):
        return (centred(f'{self.stats["total"]:,}', cx, y, BRIGHT, 5, DDGREEN)
                + centred(f"contributions in {self.year}", cx, y + 41, INK))

    def backdrop(self, w, h, lane):
        r = random.Random(w + self.year)
        stars = "".join(B(r.randint(4, w - 5), r.randint(4, h - 6), 1, 1, r.choice((INK, BRIGHT, AMBER)),
                          f'class="tw" style="animation-delay:-{r.uniform(0, 5):.1f}s"') for _ in range(w * h // 2600))
        moon = run_path([(x, y, 1, 1) for x in range(17, 32) for y in range(13, 28)
                         if (x - 24) ** 2 + (y - 20) ** 2 <= 45 and (x - 28) ** 2 + (y - 17) ** 2 > 40], "#D6A23E")
        drone = (B(0, 0, 7, 1, MUTED, 'class="fa"') + B(11, 0, 7, 1, MUTED, 'class="fa"') + B(2, 0, 3, 1, MUTED, 'class="fb"')
                 + B(13, 0, 3, 1, MUTED, 'class="fb"') + B(3, 1, 1, 2, METAL_HI) + B(14, 1, 1, 2, METAL_HI)
                 + B(3, 3, 12, 1, METAL_HI) + B(5, 4, 8, 5, METAL) + B(7, 5, 4, 2, BRIGHT) + B(8, 9, 2, 1, AMBER, 'class="bulb"'))
        return (stars + moon
                + f'<g transform="translate(0,{lane[2]})"><g class="fly" style="--from:{lane[0]}px;--to:{lane[1]}px">{drone}</g></g>')

    def desktop(self):
        w, step = 480, (8, 4)
        x0, y0 = (w - (self.weeks + 5) * 8 - 10) // 2 + 53, 68
        h = y0 + (self.weeks + 5) * 4 + 26
        spots = {"body": []}
        weeks = list(range(self.weeks))
        self.block(weeks, x0, y0, step, BIG, 48, spots)
        body = (self.backdrop(w, h, (60, 240, 30)) + "".join(spots["body"]) + self.months(weeks, x0, y0, step)
                + self.header(374, 12) + self.tiles(279, 66, 93, 6)
                + self.chart(12, h - 22, 13, 68) + self.legend(w - 112, h - 14) + self.markers(spots))
        return self.document(w, h, body)

    def mobile(self):
        w, step = 240, (6, 3)
        first = (self.weeks + 1) // 2
        halves = [list(range(first)), list(range(first, self.weeks))]
        x0, tops = (w - (first + 7) * 6) // 2 + 42, (176, 290)
        spots = {"body": []}
        for weeks, y0 in zip(halves, tops):
            self.block(weeks, x0, y0, step, SMALL, 36, spots)
        h = 490
        body = (self.backdrop(w, h, (8, w - 26, 134)) + "".join(spots["body"])
                + "".join(self.months(weeks, x0, y0, step) for weeks, y0 in zip(halves, tops))
                + self.header(120, 10) + self.tiles(8, 66, 109, 6)
                + self.chart(12, h - 24, 18, 52) + self.legend(132, h - 101) + self.markers(spots))
        return self.document(w, h, body)

    def document(self, w, h, body):
        s = self.stats
        label = (f'{s["total"]} GitHub contributions in {self.year}, drawn as a 3D pixel city with one tower per day. '
                 f'Longest streak {s["longest"]} days, {s["active"]} active days.')
        css = (".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.1}50%{opacity:.7}}"
               ".bulb{animation:bulb 2.4s steps(1) infinite}@keyframes bulb{0%{opacity:1}55%{opacity:.25}}"
               ".fa{animation:fa .5s steps(1) infinite}@keyframes fa{0%{opacity:1}50%{opacity:0}}"
               ".fb{opacity:0;animation:fb .5s steps(1) infinite}@keyframes fb{0%{opacity:0}50%{opacity:1}}"
               ".wk{animation:hop 7s steps(1) infinite}@keyframes hop{0%{transform:translateY(-4px)}3%{transform:translateY(-2px)}6%{transform:translateY(0)}}"
               ".fly{transform:translateX(var(--from));animation:fly 14s ease-in-out infinite alternate}@keyframes fly{from{transform:translateX(var(--from))}to{transform:translateX(var(--to))}}"
               "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * 5 // 2} {h * 5 // 2}" width="{w * 5 // 2}" '
               f'height="{h * 5 // 2}" role="img" aria-label="{label}"><title>{label}</title><style>{css}</style>'
               f'<g transform="scale(2.5)" shape-rendering="crispEdges">{world(w, h, self.year, body)}</g></svg>')
        minidom.parseString(svg)  # never save a broken picture
        return svg


def draw(days, year, today):
    city = City(days, summarise(days, year, today), year, today)
    return city.desktop(), city.mobile(), city.stats


def main():
    today = datetime.now(IST).date()
    desktop, mobile, stats = draw(load(today.year, today), today.year, today)
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "skyline.svg").write_text(desktop, encoding="utf-8")
    (ROOT / "assets" / "skyline-mobile.svg").write_text(mobile, encoding="utf-8")
    print(today.year, {k: str(v) for k, v in stats.items()})


if __name__ == "__main__":
    main()

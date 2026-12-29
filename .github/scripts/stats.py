"""Draws the GitHub stats panels in the same pixel style as the skyline.

Writes assets/stats.svg and assets/stats-mobile.svg. The workflow in
.github/workflows/profile-3d.yml runs it once a day. No third-party packages.
"""
import http.client
import json
import math
import os
import random
import time
import urllib.error
from collections import Counter
from datetime import date, datetime, timedelta
from xml.dom import minidom
from xml.sax.saxutils import escape

import skyline as sky
from skyline import (B, LOGIN, ROOT, adaptive_svg, centred, cube, mix, ptext, run_path, set_theme,
                     small_number, tile_card, tower_sides, width_of, world)

AMBER = BG0 = BRIGHT = DDGREEN = GREEN = INK = METAL = METAL_HI = MUTED = RUST = WALL = WHITE = ""
TEAL, STEEL = "#178A74", "#6C7872"
SLICES = ()


def use_stats_theme(mode="dark"):
    global AMBER, BG0, BRIGHT, DDGREEN, GREEN, INK, METAL, METAL_HI, MUTED, RUST, WALL, WHITE, TEAL, STEEL, SLICES
    set_theme(mode)
    AMBER, BG0, BRIGHT, DDGREEN, GREEN = sky.AMBER, sky.BG0, sky.BRIGHT, sky.DDGREEN, sky.GREEN
    INK, METAL, METAL_HI, MUTED, RUST, WALL, WHITE = (
        sky.INK, sky.METAL, sky.METAL_HI, sky.MUTED, sky.RUST, sky.WALL, sky.WHITE
    )
    TEAL, STEEL = ("#0E7C6B", "#57665E") if sky.LIGHT_MODE else ("#178A74", "#6C7872")
    SLICES = (GREEN, AMBER, RUST, TEAL, STEEL)  # the toolkit's group colours


use_stats_theme("dark")
WIDE = ((-4, 2), (-3, 4), (-2, 6), (-1, 8), (0, 8), (1, 6), (2, 4), (3, 2))  # a chunkier tower top
sky.FONT.update({
    "#": ".#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.".split(),
    "+": "..... ..#.. ..#.. ##### ..#.. ..#.. .....".split(),
    "%": "##..# ##.#. ...#. ..#.. .#... .#.## #..##".split(),
    "-": "..... ..... ..... ##### ..... ..... .....".split(),
    "*": "..... #.#.# .###. #.#.# ..... ..... .....".split(),
})


# ---------------------------------------------------------------- data
def api(path):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"bearer {os.environ['GITHUB_TOKEN']}"
    incomplete_retries = 0
    for attempt in range(6):
        if path.startswith("/search/"):
            time.sleep(2.2)  # stay comfortably below GitHub's search burst limits
        try:
            data = json.loads(sky.request("https://api.github.com" + path, headers=headers))
        except urllib.error.HTTPError as error:
            retry, reset = error.headers.get("retry-after"), error.headers.get("x-ratelimit-reset")
            spent = error.headers.get("x-ratelimit-remaining") == "0"
            slow_down = error.code == 429 or (error.code == 403 and bool(
                retry or spent or b"rate limit" in error.read().lower()))
            transient = 500 <= error.code < 600
            if not slow_down and not transient:
                if error.code in (401, 403, 422) and headers.pop("Authorization", None):
                    continue  # this token may not do that; try without it
                raise
            wait = (5 * (attempt + 1) if transient
                    else int(retry) if retry else int(reset or 0) - int(time.time()) + 2 if spent else 60)
            if wait > 120:
                raise
            time.sleep(max(wait, 5))
            continue
        except (urllib.error.URLError, http.client.HTTPException, OSError, json.JSONDecodeError):
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))
            continue
        if path.startswith("/search/") and isinstance(data, dict) and data.get("incomplete_results") and incomplete_retries < 3:
            incomplete_retries += 1
            time.sleep(3 * incomplete_retries)
            continue
        return data
    raise RuntimeError(f"GitHub kept refusing {path}")


def search_total(query):
    return api(f"/search/issues?q=author:{LOGIN}+{query}&per_page=1")["total_count"]


def search_commits(first, last, depth=0):
    url = f"/search/commits?q=author:{LOGIN}+author-date:{first}..{last}&sort=author-date&per_page=100&page="
    page = api(url + "1")
    total, items = page["total_count"], list(page["items"])
    incomplete = bool(page.get("incomplete_results"))
    if total > 1000 and first < last:  # one search only hands out 1,000 results
        middle = first + (last - first) // 2
        return search_commits(first, middle, depth) + search_commits(middle + timedelta(1), last, depth)
    number = 1
    while len(items) < min(total, 1000) and page["items"]:
        number += 1
        page = api(url + str(number))
        incomplete = incomplete or bool(page.get("incomplete_results"))
        items += page["items"]
    if incomplete or len(items) < min(total, 1000) * .95:
        if first < last and depth < 3:
            middle = first + (last - first) // 2
            return search_commits(first, middle, depth + 1) + search_commits(middle + timedelta(1), last, depth + 1)
        if len(items) < min(total, 1000) * .95 or (incomplete and not items):
            raise RuntimeError("some commits are missing; keeping the old picture")
    return items


def year_total(year, today):
    days = sky.load(year, min(today, date(year, 12, 31)))
    return sum(count for day, (count, _) in days.items() if day.year == year)


def gather(today):
    user = api(f"/users/{LOGIN}")
    repos, number = [], 1
    while True:
        batch = api(f"/users/{LOGIN}/repos?type=owner&per_page=100&page={number}")
        repos += batch
        if len(batch) < 100:
            break
        number += 1
    own = [r for r in repos if not r["fork"]]

    commits, start = [], today - timedelta(364)
    while start <= today:  # a quarter at a time
        end = min(start + timedelta(91), today)
        commits += search_commits(start, end)
        start = end + timedelta(1)
    commits = list({c["sha"]: c for c in commits}.values())
    hours = [0] * 24
    for commit in commits:
        hours[datetime.fromisoformat(commit["commit"]["author"]["date"]).astimezone(sky.IST).hour] += 1

    by_repo = Counter(c["repository"]["full_name"] for c in commits)
    language = {r["full_name"]: r["language"] for r in repos}
    for name in [n for n, _ in by_repo.most_common() if n not in language][:20]:  # other people's repos
        language[name] = api(f"/repos/{name}")["language"]
    commit_languages = Counter()
    for name, count in by_repo.items():
        commit_languages[language.get(name) or "other"] += count

    joined = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00")).date()
    return {
        "followers": user["followers"], "repos": len(own), "stars": sum(r["stargazers_count"] for r in own),
        "prs": search_total("is:pull-request"), "merged": search_total("is:pull-request+is:merged"), "issues": search_total("is:issue"),
        "joined": joined.isoformat(), "years": {str(y): year_total(y, today) for y in range(joined.year, today.year + 1)},
        "repo_languages": dict(Counter(r["language"] or "other" for r in own)),
        "commit_languages": dict(commit_languages), "commits": len(commits), "hours": hours,
    }


def slices(counts):
    """Top four languages plus 'other', with whole percentages that add up to 100."""
    total = sum(counts.values())
    if not total:
        return [], 0
    parts = sorted(((n, c) for n, c in counts.items() if n != "other" and c >= total * .005), key=lambda p: (-p[1], p[0]))[:4]
    rest = total - sum(c for _, c in parts)
    if rest:
        parts.append(("other", rest))
    exact = [c * 100 / total for _, c in parts]
    whole = [int(e) for e in exact]
    for i in sorted(range(len(parts)), key=lambda i: whole[i] - exact[i])[:100 - sum(whole)]:
        whole[i] += 1
    return [(n, c, p) for (n, c), p in zip(parts, whole)], total


def clean(name):
    return "".join(ch if ch in sky.FONT else " " for ch in name.lower())[:16]


def hour_name(hour):
    return f"{hour % 12 or 12} {'am' if hour < 12 else 'pm'}"


# ---------------------------------------------------------------- drawing
def divider(y, w):
    """A dashed wire between two groups, instead of a box around each."""
    return run_path([(x, y, 4, 1) for x in range(10, w - 13, 7)], METAL_HI)


def stars(x, y, w, h, seed):
    if sky.LIGHT_MODE:
        clouds = (B(175, 11, 10, 2, "#FFFFFF") + B(173, 13, 15, 3, "#FFFFFF") + B(172, 15, 17, 2, "#DDE8E1")
                  + B(217, 21, 8, 2, "#FFFFFF") + B(215, 23, 12, 2, "#FFFFFF") + B(214, 25, 14, 1, "#DDE8E1"))
        return clouds
    r = random.Random(seed)
    return "".join(B(r.randint(x + 4, x + w - 5), r.randint(y + 4, y + h - 5), 1, 1, r.choice((INK, BRIGHT, AMBER)),
                     f'class="tw" style="animation-delay:-{r.uniform(0, 5):.1f}s"') for _ in range(max(3, w * h // 1500)))


def tiles(data, x, y, width, gap):
    items = (("followers", data["followers"], GREEN), ("stars earned", data["stars"], AMBER),
             ("public repos", data["repos"], TEAL), ("pull requests", data["prs"], BRIGHT),
             ("prs merged", data["merged"], STEEL), ("issues", data["issues"], RUST))
    out = []
    for i, (label, value, color) in enumerate(items):
        left, top = x + (i % 2) * (width + gap), y + (i // 2) * 34
        out.append(tile_card(left, top, width, 30, color)
                   + centred(f"{value:,}", left + width // 2, top + 4, INK, 2)
                   + centred(label, left + width // 2, top + 20, mix(color, INK, .35)))
    return "".join(out)


def year_towers(data, cx, base, pitch, tall):
    """One tower per year, heights to scale."""
    items = sorted((int(y), n) for y, n in data["years"].items())[-6:]
    peak = max(max(n for _, n in items), 1)
    r = random.Random(len(items))
    out = []
    win_color = "#FFF2BD" if sky.LIGHT_MODE else "#F0B648"
    for i, (year, count) in enumerate(items):
        x = cx - pitch * (len(items) - 1) // 2 + i * pitch
        height = max(2, round(tall * count / peak)) if count else 1
        newest = i == len(items) - 1
        top = sky.TOPS[4] if newest else sky.TOPS[2]
        l_side, r_side = tower_sides(top)
        tower = cube(x, base, height, WIDE, top, l_side, r_side)
        for k in range(6, height - 3, 7):  # lit windows
            for wx, wy in ((x - 6, base - height + k), (x - 3, base - height + k + 2), (x + 2, base - height + k + 2), (x + 5, base - height + k)):
                if r.random() < .4:
                    tower += B(wx, wy, 2, 2, win_color, f'class="bulb" style="animation-delay:-{r.random() * 3:.1f}s"' if r.random() < .25 else "")
        out.append(f'<g class="hop" style="animation-delay:{i * .25:.2f}s">{tower}{centred(str(count), x, base - height - 13, INK)}</g>')
        out.append(centred(str(year), x, base + 8, INK if newest else MUTED))
    return "".join(out)


def donut(cx, cy, outer, inner, parts, total):
    runs = {}
    for y in range(-outer, outer):
        for x in range(-outer, outer):
            dx, dy = x + .5, y + .5
            if not inner * inner <= dx * dx + dy * dy <= outer * outer:
                continue
            turn, upto, color = (math.atan2(dx, -dy) / (2 * math.pi)) % 1, 0, METAL
            for i, (_, count, _) in enumerate(parts):
                upto += count / total
                if turn <= upto + 1e-9:
                    color = SLICES[i]
                    break
            row = runs.setdefault(color, [])
            if row and row[-1][1] == cy + y and row[-1][0] + row[-1][2] == cx + x:
                row[-1][2] += 1
            else:
                row.append([cx + x, cy + y, 1, 1])
    return "".join(run_path(blocks, color) for color, blocks in runs.items())


def languages(x, y, w, title, counts):
    parts, total = slices(counts)
    out = [ptext(title, x + 6, y + 6, INK),
           donut(x + 36, y + 56, 29, 18, parts, total), centred(f"{total}", x + 36, y + 53, INK)]
    for i, (name, _, percent) in enumerate(parts):
        row = y + 25 + i * 13
        figure = f"{percent}%"
        out.append(B(x + 74, row, 7, 7, SLICES[i]) + ptext(clean(name), x + 86, row, INK)
                   + ptext(figure, x + w - 6 - width_of(figure), row, MUTED))
    return "".join(out)


def clock(data, x, y, w, pitch, bar, every_value):
    """Commits for each hour of the day."""
    hours, h, tall = data["hours"], 110, 54
    peak = max(hours)
    base = y + h - 18
    left = x + (w - 24 * pitch) // 2 + (pitch - bar) // 2
    out = [ptext("when i commit", x + 6, y + 6, INK)]
    if peak:
        best = f"peak {hour_name(hours.index(peak))}"
        out.append(ptext(best, x + w - 6 - width_of(best), y + 6, AMBER))
    out.append(ptext("last 12 months, india time", x + 6, y + 17, MUTED))
    for i, count in enumerate(hours):
        bx = left + i * pitch
        height = max(2, round(tall * count / max(peak, 1))) if count else 1
        color = AMBER if count and count == peak else (GREEN if 6 <= i < 18 else TEAL)
        out.append(B(bx, base - height, bar, height, color))
        out.append(B(bx, base - height, bar, 2, mix(color, WHITE, .45), f'class="hop" style="animation-delay:{i * .12:.2f}s"'))
        if count and (every_value or count == peak):
            out.append(small_number(count, bx + bar // 2, base - height - 8, INK if count == peak else MUTED))
        out.append(B(bx, base, bar, 1, METAL_HI))
        if i % (3 if every_value else 6) == 0:
            out.append(small_number(i, bx + bar // 2, base + 5, MUTED))
    return "".join(out)


def since(data):
    joined = date.fromisoformat(data["joined"])
    return f"since {sky.MONTHS[joined.month - 1]} {joined.year}"


def document(w, h, body, label):
    body = world(w, h, w, body)
    css = (".tw{animation:tw 5s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.1}50%{opacity:.7}}"
           ".bulb{animation:bulb 2.4s steps(1) infinite}@keyframes bulb{0%{opacity:1}55%{opacity:.25}}"
           ".hop{animation:hop 7s steps(1) infinite}@keyframes hop{0%{transform:translateY(-4px)}3%{transform:translateY(-2px)}6%{transform:translateY(0)}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    label = escape(label, {'"': "&quot;"})
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * 5 // 2} {h * 5 // 2}" width="{w * 5 // 2}" '
           f'height="{h * 5 // 2}" role="img" aria-label="{label}"><title>{label}</title><style>{css}</style>'
           f'<g transform="scale(2.5)" shape-rendering="crispEdges">{body}</g></svg>')
    minidom.parseString(svg)  # never save a broken picture
    return svg


def draw(data, mode="dark"):
    use_stats_theme(mode)
    total = sum(data["years"].values())
    number = f"{total:,}"
    top = ", ".join(f"{n} {p}%" for n, _, p in slices(data["commit_languages"])[0][:3])
    label = (f"GitHub stats: {number} contributions {since(data)}, {data['followers']} followers, {data['stars']} stars, "
             f"{data['repos']} public repositories, {data['prs']} pull requests, {data['issues']} issues. "
             f"{data['commits']} commits in the last 12 months, mostly {top}.")

    wide = [stars(0, 0, 250, 40, 7), ptext("contributions, all time", 12, 8, INK),
            ptext(number, 13, 24, DDGREEN, 4), ptext(number, 12, 23, BRIGHT, 4), ptext(since(data), 12, 58, MUTED),
            year_towers(data, 186, 106, 30, 62), tiles(data, 262, 10, 104, 4),
            divider(122, 480),
            languages(6, 126, 228, "languages by repo", data["repo_languages"]),
            languages(246, 126, 228, "languages by commit", data["commit_languages"]),
            divider(222, 480),
            clock(data, 6, 226, 468, 18, 12, True)]

    phone = [centred("contributions, all time", 120, 8, INK),
             centred(number, 120, 23, BRIGHT, 4, DDGREEN), centred(since(data), 120, 57, MUTED),
             year_towers(data, 120, 148, 36, 60), tiles(data, 10, 170, 108, 4),
             divider(274, 240),
             languages(4, 278, 232, "languages by repo", data["repo_languages"]),
             languages(4, 376, 232, "languages by commit", data["commit_languages"]),
             divider(476, 240),
             clock(data, 4, 480, 232, 9, 7, False)]

    return document(480, 338, "".join(wide), label), document(240, 592, "".join(phone), label)


def draw_all(data):
    dark_desktop, dark_mobile = draw(data, "dark")
    light_desktop, light_mobile = draw(data, "light")
    use_stats_theme("dark")
    return dark_desktop, light_desktop, adaptive_svg(dark_mobile, light_mobile)


def save(desktop, desktop_light, mobile):
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "stats.svg").write_text(desktop, encoding="utf-8")
    (ROOT / "assets" / "stats-light.svg").write_text(desktop_light, encoding="utf-8")
    (ROOT / "assets" / "stats-mobile.svg").write_text(mobile, encoding="utf-8")


def main():
    data = gather(datetime.now(sky.IST).date())
    save(*draw_all(data))
    print(json.dumps(data))


if __name__ == "__main__":
    main()

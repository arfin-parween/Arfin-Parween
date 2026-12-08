"""Builds assets/commit-log.svg: the past year of GitHub contributions with
totals, active days, longest streak, busiest day, and a snake that eats the
squares. Runs daily in .github/workflows/commit-log.yml.

Needs a GitHub token in GITHUB_TOKEN (or GH_TOKEN); any token can read public
contribution data. Locally:  GITHUB_TOKEN=$(gh auth token) python scripts/commit_log.py
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import (ACCENT, ACCENT2, BG0, DEEP, FG, LINE, ROW, SOFT, OUT, e, svg)  # noqa: E402

LOGIN = os.environ.get("GH_USERNAME", "arfin-parween")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
SHADES = [ROW, "#5A1F5C", DEEP, "#C063B8", ACCENT2]


def fetch():
    q = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
         "weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "commit-log"},
    )
    src = os.environ.get("CONTRIB_FILE")      # optional: a saved GraphQL response, for local testing
    data = json.loads(Path(src).read_text()) if src else json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in data:
        raise SystemExit(data["errors"])
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[{"date": date.fromisoformat(d["date"]), "n": d["contributionCount"],
              "lvl": LEVEL[d["contributionLevel"]], "wd": d["weekday"]} for d in w["contributionDays"]] for w in weeks]


def stats(days):
    total = sum(d["n"] for d in days)
    active = sum(1 for d in days if d["n"])
    best, cur, best_end = 0, 0, None
    for d in days:
        cur = cur + 1 if d["n"] else 0
        if cur > best:
            best, best_end = cur, d["date"]
    busiest = max(days, key=lambda d: d["n"])
    best_start = date.fromordinal(best_end.toordinal() - best + 1) if best else None
    return total, active, best, best_start, best_end, busiest


def fmt(d):
    return f"{d.day} {d.strftime('%b %Y')}"


def render(weeks):
    days = [d for w in weeks for d in w]
    total, active, streak, s0, s1, busiest = stats(days)
    X0, Y0, C, G = 150, 236, 15, 3          # grid origin, cell size, gap
    P = C + G
    cx = lambda wi: X0 + wi * P               # noqa: E731
    cy = lambda wd: Y0 + wd * P               # noqa: E731

    # The snake walks the grid column by column, down then up (serpentine).
    route = []
    for wi, w in enumerate(weeks):
        col = sorted(w, key=lambda d: d["wd"])
        route += [(wi, d) for d in (col if wi % 2 == 0 else col[::-1])]
    step = 0.07
    dur = len(route) * step + 3               # 3 s pause before the next lap
    path = "M" + " L".join(f"{cx(wi) + C / 2:.1f} {cy(d['wd']) + C / 2:.1f}" for wi, d in route)

    cells = []
    for i, (wi, d) in enumerate(route):
        x, y = cx(wi), cy(d["wd"])
        base = f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="3.5" fill="{SHADES[0]}"/>'
        if d["lvl"] == 0:
            cells.append(base)
            continue
        t = (i * step + .1) / dur              # the moment the head reaches this square
        cells.append(base + f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="3.5" fill="{SHADES[d["lvl"]]}">'
                     f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{t:.4f};{min(t + .002, .999):.4f};1" '
                     f'dur="{dur:.1f}s" repeatCount="indefinite"/><title>{d["n"]} on {fmt(d["date"])}</title></rect>')

    snake = []
    for k in range(6):                         # head first, then a fading tail
        r = 6.5 - k * .7
        sid = 'id="snk" ' if k == 0 else ""
        snake.append(f'<circle r="{r:.1f}" fill="{FG if k == 0 else ACCENT2}" fill-opacity="{1 - k * .13:.2f}">'
                     f'<animateMotion path="{path}" dur="{dur - 3:.1f}s" begin="{k * step * 1.4:.2f}s;snk.end+{k * step * 1.4 + 3:.2f}s" '
                     f'{sid}fill="freeze" calcMode="linear"/></circle>')

    months, last = [], None
    for wi, w in enumerate(weeks):
        m = w[0]["date"].month
        if m != last and (wi == 0 or w[0]["date"].day <= 7):
            months.append(f'<text class="mono" x="{cx(wi)}" y="{Y0 - 12}" font-size="12" fill="{SOFT}">{w[0]["date"].strftime("%b")}</text>')
        last = m
    if len(months) > 1 and weeks[0][0]["date"].day > 7:
        months = months[1:]
    wdays = "".join(f'<text class="mono" x="{X0 - 12}" y="{cy(i) + 11}" text-anchor="end" font-size="11.5" fill="{SOFT}">{n}</text>'
                    for i, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")))

    streak_bar = ""
    if streak:
        w0 = next(i for i, w in enumerate(weeks) if any(d["date"] == s0 for d in w))
        w1 = next(i for i, w in enumerate(weeks) if any(d["date"] == s1 for d in w))
        x0, x1 = cx(w0), cx(w1) + C
        yb = Y0 + 7 * P + 10
        streak_bar = (f'<path d="M{x0} {yb} V{yb + 8} H{x1} V{yb}" fill="none" stroke="{ACCENT}" stroke-opacity=".8"/>'
                      f'<text class="mono" x="{(x0 + x1) / 2}" y="{yb + 30}" text-anchor="middle" font-size="12" letter-spacing="2" fill="{ACCENT2}">'
                      f'LONGEST STREAK · {streak} DAYS · {e(fmt(s0).upper())} – {e(fmt(s1).upper())}</text>')

    first, end = days[0]["date"], days[-1]["date"]
    blocks = [
        ("CONTRIBUTIONS", f"{total:,}", f"{first.strftime('%b %Y')} – {end.strftime('%b %Y')}"),
        ("ACTIVE DAYS", f"{active}", f"of {len(days)} days"),
        ("LONGEST STREAK", f"{streak}", "consecutive days"),
        ("BUSIEST DAY", f"{busiest['n']}", fmt(busiest["date"])),
    ]
    stat_svg = "".join(
        f'<g class="in" style="animation-delay:{.2 + i * .12:.2f}s"><text class="mono" x="{700 + i * 125}" y="66" font-size="10.5" letter-spacing="2" fill="{ACCENT}">{a}</text>'
        f'<text class="serif" x="{700 + i * 125}" y="112" font-size="40" font-weight="300" fill="{FG}">{e(b)}</text>'
        f'<text class="mono" x="{700 + i * 125}" y="134" font-size="10.5" fill="{SOFT}">{e(c)}</text></g>'
        for i, (a, b, c) in enumerate(blocks))

    legend = "".join(f'<rect x="{1058 + i * 18}" y="{Y0 + 7 * P + 70}" width="13" height="13" rx="3" fill="{s}"/>' for i, s in enumerate(SHADES))
    body = f"""
    <g class="in">
      <text class="mono" x="56" y="72" font-size="12" letter-spacing="2.6" fill="{ACCENT}">COMMIT LOG · GITHUB ACTIVITY</text>
      <text class="serif" x="56" y="118" font-size="30" fill="{FG}">A year of building, <tspan font-style="italic" fill="{ACCENT2}">one square</tspan> at a time.</text>
    </g>
    {stat_svg}
    <line x1="56" y1="170" x2="1144" y2="170" stroke="{LINE}"/>
    {"".join(months)}{wdays}
    {"".join(cells)}
    {"".join(snake)}
    {streak_bar}
    <text class="mono" x="56" y="{Y0 + 7 * P + 81}" font-size="11.5" fill="{SOFT}">Source: public GitHub contribution calendar for @{e(LOGIN)} · snapshot {e(fmt(end))} · refreshed daily</text>
    <text class="mono" x="1048" y="{Y0 + 7 * P + 81}" text-anchor="end" font-size="11.5" fill="{SOFT}">Less</text>{legend}
    <text class="mono" x="{1058 + 5 * 18 + 4}" y="{Y0 + 7 * P + 81}" font-size="11.5" fill="{SOFT}">More</text>"""
    svg("commit-log.svg", 1200, Y0 + 7 * P + 112,
        f"GitHub activity for @{LOGIN}, {first} to {end}: {total} contributions on {active} active days; "
        f"longest streak {streak} days; busiest day {busiest['n']} on {busiest['date']}. A snake eats the squares.", body)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set GITHUB_TOKEN (locally: GITHUB_TOKEN=$(gh auth token) python scripts/commit_log.py)")
    OUT.mkdir(exist_ok=True)
    render(fetch())
    print("wrote", OUT / "commit-log.svg")

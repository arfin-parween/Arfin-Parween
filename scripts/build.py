"""Builds every SVG panel in assets/ for the GitHub profile README.

Edit the numbers and text in the DATA section, then run:
    python scripts/build.py
Only the Python standard library is needed.
"""
import base64
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ---------------------------------------------------------------- DATA
SUBSCRIBERS = "300K+"
SKILLS_SHIPPED = 5          # days of the 30 Days of Claude Skills series that are live
PLAYLISTS = [               # (name, lessons) from the Start Practicing channel
    ("Operation Research", 90),
    ("Data Structures & Algorithms", 69),
    ("Numerical Methods", 68),
    ("LeetCode Top SQL 50", 50),
    ("Operating Systems", 33),
    ("Probability", 25),
    ("Recurrence Relations", 14),
    ("MS Excel", 14),
    ("Time & Space Complexity", 11),
]

# ---------------------------------------------------------------- PALETTE (from arfin-parween.github.io)
BG0, BG1, PANEL, ROW, LINE = "#14081B", "#2A1034", "#1F0E29", "#2C1538", "#4A2552"
FG, SOFT, ACCENT, ACCENT2, DEEP, RED = "#FBF2F8", "#CDB2CC", "#E39BDF", "#F6D3F0", "#8E2C85", "#FF5A6E"

FONTS = """
    .serif { font-family: Georgia, "Iowan Old Style", "Palatino Linotype", "Times New Roman", serif; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace; }
    .sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }
    .in { animation: in 1.1s cubic-bezier(.16,1,.3,1) both; }
    .d1 { animation-delay: .15s; } .d2 { animation-delay: .35s; } .d3 { animation-delay: .55s; } .d4 { animation-delay: .75s; }
    .chip { animation: chip .7s cubic-bezier(.34,1.56,.64,1) both; }
    .draw { stroke-dasharray: 1400; stroke-dashoffset: 1400; animation: draw 1.8s cubic-bezier(.65,0,.35,1) .4s forwards; }
    @keyframes in { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
    @keyframes chip { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
    @keyframes draw { to { stroke-dashoffset: 0; } }
    @media (prefers-reduced-motion: reduce) { .in, .chip { animation: none; } .draw { animation: none; stroke-dashoffset: 0; } }
"""


def e(s):
    return html.escape(str(s), quote=True)


def svg(name, w, h, label, body, extra_defs="", extra_css=""):
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{e(label)}">
  <title>{e(label)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG0}"/></linearGradient>
    <radialGradient id="glow" cx="85%" cy="20%" r="70%"><stop offset="0" stop-color="{DEEP}" stop-opacity=".7"/><stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></radialGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{ACCENT}" stroke-opacity=".06"/></pattern>
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    {extra_defs}
  </defs>
  <style>{FONTS}{extra_css}</style>
  <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <rect width="{w}" height="{h}" fill="url(#glow)"/>
{body}
  </g>
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>
"""
    (OUT / name).write_text(doc, encoding="utf-8")


def chips(x, y, items, delay=1.0, size=12.5):
    """Pill tags in a row; widths estimated from monospace character width."""
    out, cx = [], x
    for i, t in enumerate(items):
        w = int(len(t) * size * 0.61 + 28)
        out.append(
            f'<g class="chip" style="animation-delay:{delay + i * .1:.2f}s"><rect x="{cx}" y="{y}" width="{w}" height="28" rx="14" fill="{ROW}" stroke="{ACCENT}" stroke-opacity=".35"/>'
            f'<text class="mono" x="{cx + w / 2}" y="{y + 18.5}" text-anchor="middle" font-size="{size}" fill="{ACCENT2}">{e(t)}</text></g>'
        )
        cx += w + 8
    return "\n".join(out)


def stat(x, y, big, small, size=36):
    return (f'<g transform="translate({x} {y})"><text class="serif" font-size="{size}" font-weight="300" fill="{FG}">{e(big)}</text>'
            f'<text class="sans" y="26" font-size="15" fill="{SOFT}">{e(small)}</text></g>')


# ---------------------------------------------------------------- HERO
ARCH = "M885 370 V205 A105 105 0 0 1 1095 205 V370 Z"   # photo frame: 210 wide, rounded top
INNER = "M909 350 V203 A81 81 0 0 1 1071 203 V350 Z"   # the photo itself: inset 24px inside the frame
GOLD = "#E8BE8E"


def hero():
    photo = base64.b64encode((ROOT / "assets" / "photo.webp").read_bytes()).decode()
    defs = f"""
    <linearGradient id="name" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="460" y2="0"><stop offset="0" stop-color="{FG}"/><stop offset=".6" stop-color="{ACCENT2}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
    <linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="-40" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;800 0;800 0" keyTimes="0;.35;1" dur="8s" begin="2.5s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".7" stop-color="{DEEP}" stop-opacity="0"/><stop offset="1" stop-color="{BG1}" stop-opacity=".9"/></linearGradient>
    <linearGradient id="rule2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".25" stop-color="{ACCENT2}"/><stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></linearGradient>
    <radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".35"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
    <radialGradient id="warm" cx="25%" cy="90%" r="60%"><stop offset="0" stop-color="{DEEP}" stop-opacity=".45"/><stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></radialGradient>
    <clipPath id="photo"><path d="{INNER}"/></clipPath>
    <linearGradient id="mat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3C2E6" stop-opacity=".22"/><stop offset="1" stop-color="{DEEP}" stop-opacity=".35"/></linearGradient>
    <linearGradient id="tint" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F0B4E2"/><stop offset=".55" stop-color="#E9A9D9" stop-opacity=".55"/><stop offset="1" stop-color="#C77BB8" stop-opacity=".3"/></linearGradient>"""
    css = """
    .live, .cursor { animation: live 1.1s steps(1) infinite; }
    @keyframes live { 50% { opacity: 0; } }
    .spin { transform-origin: 990px 232px; animation: spin 60s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    @media (prefers-reduced-motion: reduce) { .live, .cursor, .spin { animation: none; } }"""
    orbit_labels = "\n".join(
        f'<g><circle cx="{x}" cy="{y}" r="3.5" fill="{ACCENT2}"/><text class="mono" x="{x + (12 if a == "start" else -12)}" y="{y + 4}" '
        f'text-anchor="{a}" font-size="11.5" letter-spacing="2" fill="{SOFT}">{t}</text></g>'
        for t, x, y, a in [("YOUTUBE", 866, 108, "end"), ("AI", 1142, 145, "start"), ("DATA", 1133, 332, "start"), ("TEDx", 821, 277, "end")])
    body = f"""
    <rect width="1200" height="520" fill="url(#warm)"/>
    <rect x="760" width="440" height="470" fill="url(#grid)" opacity=".8"/>
    <g class="in">
      <rect x="60" y="40" width="300" height="36" rx="18" fill="{BG0}" fill-opacity=".55" stroke="{LINE}"/>
      <circle cx="80" cy="58" r="4" fill="{ACCENT}"/>
      <text class="mono" x="94" y="63" font-size="13.5" fill="{SOFT}">~/arfin $ <tspan fill="{FG}" font-weight="700">teach --simply</tspan></text>
      <rect class="cursor" x="338" y="49" width="7" height="18" fill="{ACCENT2}"/>
    </g>
    <g class="in d1"><line x1="62" y1="121" x2="96" y2="121" stroke="{ACCENT}"/>
      <text class="mono" x="108" y="126" font-size="13" letter-spacing="3.5" fill="{ACCENT}">SOFTWARE &amp; AI ENGINEER  ·  YOUTUBER  ·  TEDx SPEAKER</text></g>
    <g class="in d2"><text class="serif" x="58" y="212" font-size="92" font-weight="300" letter-spacing="-3" fill="{FG}">Arfin</text></g>
    <g class="in d3"><text class="serif" x="58" y="300" font-size="92" font-style="italic" font-weight="300" letter-spacing="-3" fill="url(#name)">Parween.</text></g>
    <text class="serif" x="58" y="300" font-size="92" font-style="italic" font-weight="300" letter-spacing="-3" fill="url(#sheen)">Parween.</text>
    <line class="draw" x1="62" y1="336" x2="760" y2="336" stroke="url(#rule2)" stroke-width="1.5"/>
    <g class="in d4">
      <text class="serif" x="62" y="380" font-size="25" font-style="italic" fill="{ACCENT2}">Learn it. Build it. Explain it.</text>
      <text class="sans" x="62" y="418" font-size="18" fill="{SOFT}">I build software and AI systems, and teach computer science free on YouTube.</text>
    </g>

    <circle cx="990" cy="232" r="190" fill="url(#halo)"/>
    <path d="M760 318 C 810 312, 850 300, 885 292" fill="none" stroke="{ACCENT}" stroke-opacity=".45"/>
    <g class="spin">
      <circle cx="990" cy="232" r="175" fill="none" stroke="{ACCENT}" stroke-opacity=".3" stroke-dasharray="2 6"/>
      <circle cx="990" cy="57" r="4" fill="{ACCENT2}"/>
    </g>
    <circle cx="990" cy="232" r="140" fill="none" stroke="{ACCENT}" stroke-opacity=".2"/>
    {orbit_labels}
    <path d="M1105 215 V380 H895" fill="none" stroke="{GOLD}" stroke-opacity=".75"/>
    <path d="M884 282 H870 V304" fill="none" stroke="{ACCENT2}" stroke-opacity=".7"/>
    <path d="M1092 392 H1116 V370" fill="none" stroke="{GOLD}" stroke-opacity=".6"/>
    <path d="{ARCH}" fill="url(#mat)"/>
    <g clip-path="url(#photo)">
      <image href="data:image/webp;base64,{photo}" x="802" y="108" width="300" height="300"/>
      <rect x="909" y="122" width="162" height="228" fill="url(#tint)" style="mix-blend-mode:multiply"/>
      <rect x="909" y="122" width="162" height="228" fill="url(#fade)"/>
    </g>
    <path d="{INNER}" fill="none" stroke="{ACCENT2}" stroke-opacity=".5"/>
    <path d="{ARCH}" fill="none" stroke="{ACCENT2}" stroke-opacity=".55"/>
    <g transform="translate(874 396)">
      <rect width="232" height="32" rx="16" fill="{BG0}" fill-opacity=".7" stroke="{LINE}"/>
      <circle class="live" cx="18" cy="16" r="4.5" fill="{RED}"/>
      <text class="mono" x="32" y="21" font-size="12.5" fill="{FG}">youtube.com/@StartPracticing</text>
    </g>

    <line x1="40" y1="468" x2="1160" y2="468" stroke="{LINE}"/>
    <text class="mono" x="62" y="498" font-size="12" letter-spacing="2.2" fill="{SOFT}">{e(SUBSCRIBERS)} SUBSCRIBERS  ·  370+ FREE LESSONS  ·  BENGALURU</text>
    <text class="mono" x="1140" y="498" text-anchor="end" font-size="12" letter-spacing="2.2" fill="{ACCENT}">TEDxKARE 2026  ·  IELEKTRON  ·  EX-TCS</text>"""
    svg("hero-v2.svg", 1200, 520,
        "Arfin Parween: software and AI engineer in Bengaluru. Teaches computer science free on the YouTube channel Start Practicing "
        f"({SUBSCRIBERS} subscribers). TEDx speaker. Photo with the YouTube Silver Play Button behind her.",
        body, defs, css)


# ---------------------------------------------------------------- SECTION TITLES
def title(n, kicker, plain, italic, right):
    defs = f"""
    <linearGradient id="rule" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1160" y2="0"><stop offset="0" stop-color="{ACCENT}"/><stop offset=".6" stop-color="{DEEP}"/><stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></linearGradient>
    <radialGradient id="pulse"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".6"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>"""
    body = f"""
    <g class="in"><text class="mono" x="40" y="38" font-size="13" letter-spacing="3" fill="{ACCENT}"><tspan fill="{ACCENT2}">{n:02d}</tspan>   {e(kicker.upper())}</text></g>
    <g class="in d1"><text class="serif" x="38" y="88" font-size="44" font-weight="300" letter-spacing="-1" fill="{FG}">{e(plain)} <tspan font-style="italic" fill="{ACCENT2}">{e(italic)}</tspan></text></g>
    <g class="in d2"><text class="mono" x="1160" y="38" text-anchor="end" font-size="12" letter-spacing="2.4" fill="{SOFT}">{e(right.upper())}</text></g>
    <path class="draw" d="M40 108 H1160" stroke="url(#rule)"/>
    <circle cx="40" cy="108" r="7" fill="url(#pulse)" opacity="0">
      <animate attributeName="cx" values="40;1160" dur="6s" begin="2.2s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".45 0 .55 1"/>
      <animate attributeName="opacity" values="0;1;0" keyTimes="0;.15;1" dur="6s" begin="2.2s" repeatCount="indefinite"/>
    </circle>"""
    svg(f"title-{n:02d}.svg", 1200, 128, f"{n:02d} {kicker}: {plain} {italic}", body, defs)


# ---------------------------------------------------------------- ABOUT
def about():
    lines = [
        "I'm Arfin, a software engineer in Bengaluru. At Ielektron",
        "Technologies I work on Gen-7 self-driving software for a",
        "Mercedes-Benz client, built on the NVIDIA stack. Before that I",
        "spent two years at TCS on data platforms for Nielsen Media",
        "and Disney+ Hotstar.",
        "",
        "Outside work I run Start Practicing, a YouTube channel where",
        "I teach B.Tech computer science step by step, for free.",
        "Lately I build AI tools: agents, LLM apps and Claude skills.",
    ]
    text = "\n".join(
        f'<text class="sans" x="56" y="{88 + i * 29}" font-size="18.5" fill="{FG if i < 5 else SOFT}">{e(l)}</text>'
        for i, l in enumerate(lines) if l)
    facts = [
        ("NOW", "Software Engineer, Ielektron"),
        ("BEFORE", "Data engineering at TCS"),
        ("TEACHING", f"Start Practicing, {SUBSCRIBERS} subs"),
        ("SPEAKING", "TEDxKARE · Microsoft Reactor"),
        ("MENTORING", "Topmate, 4.6/5 from 26 reviews"),
        ("STUDIED", "B.Tech CSE, MAKAUT 2021"),
    ]
    rows = "\n".join(
        f'<g class="in" style="animation-delay:{.3 + i * .1:.2f}s"><text class="mono" x="780" y="{94 + i * 46}" font-size="12" letter-spacing="2" fill="{ACCENT}">{k}</text>'
        f'<text class="sans" x="780" y="{116 + i * 46}" font-size="17" fill="{FG}">{e(v)}</text></g>'
        for i, (k, v) in enumerate(facts))
    body = f"""
    <rect x="740" width="460" height="400" fill="url(#grid)"/>
    <line x1="740" y1="40" x2="740" y2="360" stroke="{LINE}"/>
    <g class="in"><text class="mono" x="56" y="54" font-size="12" letter-spacing="2.6" fill="{ACCENT}">README.md</text></g>
    <g class="in d1">{text}</g>
    <g class="in"><text class="mono" x="780" y="54" font-size="12" letter-spacing="2.6" fill="{SOFT}">QUICK FACTS</text></g>
    {rows}"""
    svg("about.svg", 1200, 400,
        "About: Software engineer at Ielektron Technologies working on Gen-7 self-driving software for a Mercedes-Benz client on NVIDIA. "
        "Previously two years at TCS on data platforms for Nielsen Media and Disney+ Hotstar. Runs the Start Practicing YouTube channel. "
        "TEDxKARE and Microsoft Reactor speaker. Topmate mentor rated 4.6 out of 5. B.Tech CSE, 2021.",
        body)


# ---------------------------------------------------------------- RECOGNITION
def recognition():
    cards = [
        (SUBSCRIBERS, "YouTube subscribers", "Silver Play Button", RED),
        ("TEDx", "TEDxKARE talk", "Krishnankoil, Oct 2026", ACCENT),
        ("4.6/5", "Topmate mentor rating", "26 reviews", ACCENT),
        ("72★", "SQL 50 LeetCode repo", "with video solutions", ACCENT),
    ]
    out = []
    for i, (big, a, b, dot) in enumerate(cards):
        x = 40 + i * 284
        out.append(f"""<g class="in" style="animation-delay:{.1 + i * .15:.2f}s">
      <rect x="{x}" y="40" width="268" height="190" rx="16" fill="{PANEL}" stroke="{LINE}"/>
      <circle cx="{x + 28}" cy="70" r="5" fill="{dot}"/>
      <text class="serif" x="{x + 24}" y="146" font-size="54" font-weight="300" letter-spacing="-1.5" fill="{FG}">{e(big)}</text>
      <text class="sans" x="{x + 26}" y="186" font-size="17" fill="{FG}">{e(a)}</text>
      <text class="sans" x="{x + 26}" y="210" font-size="15" fill="{SOFT}">{e(b)}</text>
    </g>""")
    also = ("Also: speaker at a Microsoft Reactor women-in-tech event  ·  writer on Medium  ·  "
            "open-source contributor to OpenSearch MCP")
    body = "\n".join(out) + f"""
    <g class="in d4"><text class="sans" x="42" y="272" font-size="16" fill="{SOFT}">{e(also)}</text></g>"""
    svg("recognition.svg", 1200, 300,
        f"{SUBSCRIBERS} YouTube subscribers with a Silver Play Button; TEDxKARE talk, October 2026; Topmate mentor rated 4.6 out of 5 "
        "from 26 reviews; SQL 50 LeetCode repo with 72 stars. Also a Microsoft Reactor speaker, Medium writer and OpenSearch MCP contributor.",
        body)


# ---------------------------------------------------------------- TEACHING
def teaching():
    total = sum(n for _, n in PLAYLISTS)
    top = max(n for _, n in PLAYLISTS)
    bars = []
    for i, (name, n) in enumerate(PLAYLISTS):
        y = 132 + i * 38
        w = int(n / top * 520)
        bars.append(f"""<text class="sans" x="56" y="{y + 15}" font-size="16" fill="{FG}">{e(name)}</text>
      <rect x="330" y="{y}" width="520" height="20" rx="4" fill="{ROW}"/>
      <rect x="330" y="{y}" width="{w}" height="20" rx="4" fill="url(#bar)">
        <animate attributeName="width" from="0" to="{w}" dur="1.2s" begin="{.3 + i * .08:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".16 1 .3 1"/>
      </rect>
      <text class="mono" x="{330 + w + 12}" y="{y + 15}" font-size="13" fill="{ACCENT2}">{n}</text>""")
    defs = f'<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{DEEP}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>'
    h = 132 + len(PLAYLISTS) * 38 + 30
    body = f"""
    <g class="in">
      <text class="mono" x="56" y="58" font-size="12" letter-spacing="2.6" fill="{ACCENT}">START PRACTICING · LESSONS PER PLAYLIST</text>
      <text class="sans" x="56" y="94" font-size="18" fill="{SOFT}">Exam-focused B.Tech courses, explained step by step. Free on YouTube.</text>
    </g>
    {"".join(bars)}
    <g class="in d3">
      <text class="serif" x="1144" y="200" text-anchor="end" font-size="84" font-weight="300" letter-spacing="-3" fill="{FG}">{total}</text>
      <text class="sans" x="1144" y="232" text-anchor="end" font-size="16" fill="{SOFT}">lessons across these</text>
      <text class="sans" x="1144" y="254" text-anchor="end" font-size="16" fill="{SOFT}">{len(PLAYLISTS)} playlists</text>
      <text class="serif" x="1144" y="360" text-anchor="end" font-size="84" font-weight="300" letter-spacing="-3" fill="{FG}">{SUBSCRIBERS}</text>
      <text class="sans" x="1144" y="392" text-anchor="end" font-size="16" fill="{SOFT}">subscribers learning</text>
      <text class="sans" x="1144" y="414" text-anchor="end" font-size="16" fill="{SOFT}">for free</text>
    </g>"""
    svg("teaching.svg", 1200, h,
        f"Start Practicing playlists: " + ", ".join(f"{a} {b} lessons" for a, b in PLAYLISTS)
        + f". {total} lessons in total, free, for {SUBSCRIBERS} subscribers.", body, defs)


# ---------------------------------------------------------------- PROJECTS
def project(name, kicker, heading, line, built, stats, tags, visual, label):
    body = f"""
    <rect x="720" width="480" height="380" fill="url(#grid)"/>
    <g class="in d1">
      <text class="mono" x="56" y="62" font-size="12.5" letter-spacing="2.6" fill="{ACCENT}">{e(kicker)}</text>
      <text class="serif" x="54" y="124" font-size="50" font-weight="300" letter-spacing="-1.5" fill="{FG}">{e(heading)}</text>
      <text class="sans" x="56" y="164" font-size="17.5" fill="{SOFT}">{e(line)}</text>
      <text class="mono" x="56" y="198" font-size="13" fill="{ACCENT2}"><tspan fill="{ACCENT}">BUILT ›</tspan> {e(built)}</text>
      <line class="draw" x1="56" y1="224" x2="680" y2="224" stroke="{ACCENT}" stroke-opacity=".3"/>
      {"".join(stat(56 + i * 215, 266, a, b, 32) for i, (a, b) in enumerate(stats))}
    </g>
    {chips(56, 322, tags)}
    {visual}"""
    svg(name, 1200, 380, label, body)


def companion_visual():
    msgs = [("Good morning! Big demo today, ready?", "ai", 0.6), ("Almost. Nervous.", "me", 2.0),
            ("You've rehearsed it twice. You've got this.", "ai", 3.2), ("Lunch check-in: how did it go?", "ai", 4.6)]
    out, y = [], 60
    for i, (t, who, d) in enumerate(msgs):
        w = int(len(t) * 8.1 + 32)
        x = 760 if who == "ai" else 1160 - w
        fill, col = (ROW, FG) if who == "ai" else (ACCENT, "#190D33")
        out.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.06;.92;1" dur="9s" begin="{d}s" repeatCount="indefinite"/>'
                   f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="14" fill="{fill}" stroke="{LINE}"/>'
                   f'<text class="sans" x="{x + 16}" y="{y + 25}" font-size="14.5" fill="{col}">{e(t)}</text></g>')
        y += 62
    out.append(f'<text class="mono" x="760" y="340" font-size="12" letter-spacing="2" fill="{SOFT}">IT MESSAGES FIRST ↑</text>')
    return "\n".join(out)


def skills_visual():
    cells = []
    for i in range(30):
        x, y = 770 + (i % 6) * 62, 58 + (i // 6) * 54
        lit = i < SKILLS_SHIPPED
        anim = (f'<animate attributeName="fill-opacity" values="1;.55;1" dur="2.4s" begin="{i * .2:.1f}s" repeatCount="indefinite"/>' if lit else "")
        cells.append(f'<rect x="{x}" y="{y}" width="50" height="42" rx="8" fill="{ACCENT if lit else ROW}" stroke="{LINE}">{anim}</rect>'
                     f'<text class="mono" x="{x + 25}" y="{y + 26}" text-anchor="middle" font-size="12" fill="{"#190D33" if lit else SOFT}">{i + 1}</text>')
    cells.append(f'<text class="mono" x="770" y="346" font-size="12" letter-spacing="2" fill="{SOFT}">DAY {SKILLS_SHIPPED} OF 30 SHIPPED</text>')
    return "\n".join(cells)


def oss_visual():
    rows = [("MERGED", "opensearch-project/opensearch-mcp-server-py", "#357"),
            ("IN REVIEW", "simonw/llm", "#2006"),
            ("IN REVIEW", "apache/airflow", "#78101")]
    out = []
    for i, (st, repo, pr) in enumerate(rows):
        y = 70 + i * 86
        col = ACCENT if st == "MERGED" else SOFT
        out.append(f'<g class="in" style="animation-delay:{.4 + i * .15:.2f}s"><rect x="756" y="{y}" width="404" height="70" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
                   f'<text class="mono" x="776" y="{y + 27}" font-size="11.5" letter-spacing="2" fill="{col}">● {st}  {pr}</text>'
                   f'<text class="sans" x="776" y="{y + 52}" font-size="15" fill="{FG}">{e(repo)}</text></g>')
    return "\n".join(out)


# ---------------------------------------------------------------- EXPERIENCE
def experience():
    items = [
        ("NOV 2024 – NOW", "Software Engineer", "Ielektron Technologies", "Gen-7 self-driving for a Mercedes-Benz client, NVIDIA stack"),
        ("JUN 2024 – NOW", "Mentor", "Topmate", "Career guidance, resume reviews, mock interviews"),
        ("OCT 2021 – OCT 2023", "Assistant System Engineer", "Tata Consultancy Services", "Data projects for Nielsen Media and Disney+ Hotstar"),
        ("2017 – 2021", "B.Tech, Computer Science", "MAKAUT, Kolkata", "West Bengal University of Technology"),
    ]
    out = [f'<line class="draw" x1="80" y1="56" x2="80" y2="{56 + (len(items) - 1) * 96}" stroke="{ACCENT}" stroke-opacity=".4"/>']
    for i, (when, role, org, note) in enumerate(items):
        y = 56 + i * 96
        out.append(f"""<g class="in" style="animation-delay:{.2 + i * .15:.2f}s">
      <circle cx="80" cy="{y}" r="{8 if i == 0 else 6}" fill="{ACCENT if i < 2 else BG0}" stroke="{ACCENT}" stroke-width="2"/>
      <text class="mono" x="116" y="{y - 12}" font-size="12" letter-spacing="2" fill="{ACCENT}">{e(when)}</text>
      <text class="serif" x="116" y="{y + 20}" font-size="27" font-weight="300" fill="{FG}">{e(role)} <tspan font-style="italic" fill="{ACCENT2}">· {e(org)}</tspan></text>
      <text class="sans" x="116" y="{y + 46}" font-size="16" fill="{SOFT}">{e(note)}</text>
    </g>""")
    if True:
        out.append(f'<circle cx="80" cy="56" r="8" fill="none" stroke="{ACCENT}"><animate attributeName="r" values="8;20" dur="2s" repeatCount="indefinite"/>'
                   f'<animate attributeName="stroke-opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')
    svg("experience.svg", 1200, 56 + (len(items) - 1) * 96 + 80,
        "Experience: " + "; ".join(f"{r}, {o}, {w}" for w, r, o, _ in items), "\n".join(out))


# ---------------------------------------------------------------- TOOLKIT
def toolkit():
    groups = [
        ("LANGUAGES", ["Python", "Java", "Scala", "SQL"]),
        ("DATA", ["Apache Spark", "PySpark", "Airflow", "Hadoop", "PostgreSQL"]),
        ("AI", ["LLMs", "Fine-tuning", "Agents", "Claude skills", "Llama 3.3"]),
        ("BACKEND & CLOUD", ["FastAPI", "SQLAlchemy", "AWS", "Linux", "Git"]),
    ]
    out = []
    for i, (g, items) in enumerate(groups):
        y = 52 + i * 66
        out.append(f'<g class="in" style="animation-delay:{i * .12:.2f}s"><text class="mono" x="56" y="{y + 19}" font-size="12" letter-spacing="2.4" fill="{ACCENT}">{e(g)}</text></g>')
        out.append(chips(260, y, items, delay=.3 + i * .2, size=14))
    svg("toolkit.svg", 1200, 52 + len(groups) * 66 + 14,
        "Toolkit: " + "; ".join(f"{g.title()}: {', '.join(i)}" for g, i in groups), "\n".join(out))


# ---------------------------------------------------------------- FOOTER
def footer():
    defs = f'<linearGradient id="sig" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="900" y2="0"><stop offset="0" stop-color="{FG}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>'
    body = f"""
    <rect width="1200" height="220" fill="url(#grid)" opacity=".6"/>
    <g class="in"><text class="serif" x="600" y="98" text-anchor="middle" font-size="40" font-style="italic" font-weight="300" fill="url(#sig)">If you can't explain it simply,</text></g>
    <g class="in d1"><text class="serif" x="600" y="146" text-anchor="middle" font-size="40" font-style="italic" font-weight="300" fill="url(#sig)">you don't understand it well enough.</text></g>
    <g class="in d3"><text class="mono" x="600" y="190" text-anchor="middle" font-size="12.5" letter-spacing="3" fill="{SOFT}">ARFIN  ·  LEARN IT  ·  BUILD IT  ·  EXPLAIN IT</text></g>"""
    svg("footer.svg", 1200, 220, "If you can't explain it simply, you don't understand it well enough. Arfin: learn it, build it, explain it.", body, defs)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero()
    for n, k, p, it, r in [
        (1, "About", "Hello, I'm", "Arfin.", "who I am"),
        (2, "Recognition", "On the", "record.", "numbers, not adjectives"),
        (3, "Teaching", "Hard subjects,", "made simple.", "start practicing"),
        (4, "Selected work", "Things I've", "built.", "projects"),
        (5, "Experience", "Where I've", "worked.", "career"),
        (6, "Toolkit", "The tools I", "reach for.", "stack"),
        (7, "Commit log", "A year of", "building.", "updated daily"),
        (8, "Supporters", "The people who keep it", "free.", "github sponsors"),
        (9, "Connect", "Let's make something", "worth explaining.", "talks · collabs"),
    ]:
        title(n, k, p, it, r)
    about()
    recognition()
    teaching()
    project("project-companion.svg", "01 · AI · AGENTS · 2026", "Proactive AI Companion",
            "A chat companion that writes to you first, instead of waiting.",
            "check-ins + memory + push notifications on your phone (PWA)",
            [("4×", "check-ins a day"), ("5 min", "then one follow-up"), ("PWA", "push to your phone")],
            ["FastAPI", "SQLAlchemy", "Llama 3.3", "PWA", "Web Push"], companion_visual(),
            "Proactive AI Companion: a chat companion that messages you first, four check-ins a day, one follow-up after five minutes "
            "of silence and then stops. Remembers conversation history and sends push notifications via an installable PWA. "
            "FastAPI, SQLAlchemy, Llama 3.3.")
    project("project-skills.svg", "02 · AI TOOLING · DEC 2026", "30 Days of Claude Skills",
            "One new Claude skill a day, each fixing one thing AI gets wrong.",
            "every skill ships a runnable script + a before/after demo",
            [("8,188 → 0", "wrong orders"), ("$725 → $152", "daily AI bill"), ("10 → 0", "time-zone fails")],
            ["Python", "Claude Code", "Skills", "Testing"], skills_visual(),
            "30 Days of Claude Skills: one Claude skill a day. tests-that-bite, bill-shock, penny-drift, migration-rehearsal and "
            "works-in-my-timezone. penny-drift took 8,188 of 10,000 wrong orders to 0; bill-shock cut a $725 day to $152; "
            "works-in-my-timezone took 10 failing time-zone runs to 0.")
    project("project-oss.svg", "03 · OPEN SOURCE", "Upstream contributions",
            "Fixes sent to the tools I use every day.",
            "docs, packaging and Unicode fixes for AI and data tooling",
            [("1", "merged"), ("2", "in review"), ("3", "projects")],
            ["OpenSearch MCP", "llm", "Apache Airflow"], oss_visual(),
            "Open source: merged PR #357 to opensearch-project/opensearch-mcp-server-py; PRs in review to simonw/llm (#2006) "
            "and apache/airflow (#78101).")
    experience()
    toolkit()
    footer()
    print("built", len(list(OUT.glob("*.svg"))), "SVGs in", OUT)

#!/usr/bin/env python3
"""Builds every SVG in assets/ for the GitHub profile README.

Edit the data near the top, then run:  python3 build.py
No dependencies beyond the Python standard library.
"""
import hashlib
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "assets"

# ───────────────────────────── data ─────────────────────────────
GH = "https://github.com/roystondz"
HOST = "royston@dz"

NOW = [
    "building agentic apps: MCP servers, AI-in-the-loop workflows",
    "last stop: SWE intern @ HPE, NetSA backend (Python + Go)",
    "full-stack by habit: Next.js on top, Go + data pipelines below",
]

INFO = [
    ("Name", "Royston Akash Dsouza"),
    ("Role", "Software Engineer"),
    ("Location", "India (Asia/Kolkata)"),
    ("Recent", "SWE Intern @ Hewlett Packard Enterprise · NetSA"),
    ("Previously", "AI/ML @ Zephyr · Cloud & IT @ Siemens Energy"),
    ("Languages", "Go · Python · JavaScript · C++ · SQL"),
    ("Frontend", "React · Next.js · React Native · Tailwind · Motion"),
    ("Backend", "Node.js · Express · PostgreSQL · MongoDB · Prisma"),
    ("Data & AI", "PySpark · Airflow · Kafka · Elasticsearch · TensorFlow · MCP"),
    ("Infra", "Docker · Kubernetes · Azure · GH Actions · Hyperledger · Linux"),
]

PROJECTS = [
    dict(slug="lisiere", title="Lisière", kind="Full-stack commerce", year="2026",
         summary="An editorial, monochrome luxury fashion storefront with a real Postgres catalogue, accounts and a shopping bag that follows you across devices. Built with agentic AI in the loop.",
         stack=["Next.js 16", "React 19", "Neon Postgres", "Better Auth", "Playwright"],
         repo=f"{GH}/Lisi-re-Luxury"),
    dict(slug="ehr-hyperledger", title="Interoperable EHRs", kind="Blockchain · Healthcare", year="2025",
         summary="A permissioned-blockchain platform for sharing health records across hospitals, labs, pharmacies and insurers: role-based access, immutable audit trails, IPFS for large files.",
         stack=["Hyperledger Fabric", "Go", "Node.js", "IPFS", "React"],
         repo=f"{GH}/Interoperability-of-EHRs-using-Hyperledger-Fabric-based-Blockchain-Network",
         live="https://blockchain-frontend-cyan.vercel.app"),
    dict(slug="docs-mcp", title="Docs MCP Server", kind="AI tooling", year="2026",
         summary="A Model Context Protocol server with a get_docs tool that searches official docs, strips pages to clean text and hands an LLM grounded context for LangChain, Chroma, OpenAI and more.",
         stack=["Python", "MCP", "Serper", "trafilatura", "Groq"],
         repo=f"{GH}/mcp-server"),
    dict(slug="ev-finder", title="EV Station Finder", kind="Algorithms · Maps", year="2025",
         summary="Finds the best nearby EV charging station by racing four strategies against each other: Dijkstra, A*, a genetic algorithm and a machine-learning ranker.",
         stack=["Graph search", "Genetic algorithms", "ML"],
         repo=f"{GH}/EV-Charging_Location_Finder",
         live="https://ev-clf-location-finder-royston.vercel.app/"),
    dict(slug="spark-airflow", title="Spark × Airflow", kind="Data engineering", year="2026",
         summary="An orchestrated pipeline that validates input, runs a PySpark cleaning and feature-engineering job from Airflow, summarises insights and archives results on a custom Astro runtime.",
         stack=["Apache Airflow", "PySpark", "Docker", "Astro CLI"],
         repo=f"{GH}/spark-airflow"),
    dict(slug="termi-notes", title="Termi-Notes", kind="Terminal app", year="2026",
         summary="A fast, good-looking TUI for notes without leaving the terminal. Plain Markdown in a local vault, fuzzy search, timestamps and keyboard-first controls.",
         stack=["Go", "Bubble Tea", "Lip Gloss"],
         repo=f"{GH}/CLI-notesapp"),
    dict(slug="cache-sim", title="Distributed Cache Sim", kind="Systems · Visualisation", year="2025",
         summary="An interactive in-memory cache that visualises LRU, LFU, FIFO and MRU eviction in real time, with live hit-rate stats, an eviction log and capacity you can change on the fly.",
         stack=["React", "Data structures"],
         repo=f"{GH}/Distributed-Cache-Simulator"),
    dict(slug="sign-language", title="Sign Language Recognition", kind="Computer vision", year="2026",
         summary="Real-time ASL hand-gesture recognition from a webcam: MediaPipe for hand detection, a Keras classifier for letters, plus a tool for collecting data to train new gestures.",
         stack=["Python", "MediaPipe", "TensorFlow", "OpenCV"],
         repo=f"{GH}/Sign-Language-Recognition"),
]

CAREER = [
    dict(when="Mar 2026 → Aug 2026", role="Software Engineering Intern", org="Hewlett Packard Enterprise",
         note="NetSA backend: sustainability goal tracking, proactive alerting, quarterly reporting",
         skills=["Python", "Go"], head=True),
    dict(when="Jun 2025 → Aug 2025", role="AI/ML Intern", org="Zephyr Technologies & Solutions",
         note="Data cleaning and preprocessing, feature encoding, model evaluation (F1, confusion matrices)",
         skills=["Python", "Pandas", "NumPy", "ML"]),
    dict(when="May 2024 → Jun 2024", role="Intern", org="Siemens Energy · Kuwait",
         note="IT ticketing and support, Microsoft Azure administration, developer onboarding",
         skills=["Azure", "ITSM"]),
]

# ──────────────────────────── styling ───────────────────────────
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
C = dict(bg="#0b0f14", bar="#141a22", border="#232c38", chip="#161d27",
         text="#c9d1d9", bright="#f0f6fc", dim="#6e7681",
         green="#7ee787", cyan="#79c0ff", purple="#d2a8ff", orange="#ffa657",
         pink="#ff7b72", yellow="#e3b341")
ACCENTS = ["cyan", "purple", "green", "orange", "pink", "yellow"]
CW = 0.6  # monospace advance width, as a fraction of font size

BASE_CSS = f"""
text{{font-family:{FONT};}}
.on{{opacity:0;animation:on .01s linear forwards;}}
.fade{{opacity:0;animation:fade .45s ease-out forwards;}}
.blink{{animation:blink 1.05s steps(1) infinite;}}
@keyframes on{{to{{opacity:1}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion: reduce){{.on,.fade{{animation-duration:0s!important;animation-delay:0s!important}}.blink{{animation:none}}}}
"""

DEFS = f"""<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{C['cyan']}"/><stop offset=".55" stop-color="{C['purple']}"/><stop offset="1" stop-color="{C['pink']}"/></linearGradient>
<radialGradient id="glow" cx=".88" cy=".05" r=".75"><stop offset="0" stop-color="{C['purple']}" stop-opacity=".16"/><stop offset="1" stop-color="{C['purple']}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx=".05" cy="1" r=".6"><stop offset="0" stop-color="{C['cyan']}" stop-opacity=".08"/><stop offset="1" stop-color="{C['cyan']}" stop-opacity="0"/></radialGradient>
</defs>"""


def esc(s):
    return escape(s, quote=True)


def svg(w, h, label, body, chrome_title=None, css="", title_size=14):
    chrome = ""
    if chrome_title is not None:
        chrome = f"""<path d="M1 44V15A14 14 0 0 1 15 1H{w-15}A14 14 0 0 1 {w-1} 15V44Z" fill="{C['bar']}"/>
<line x1="1" x2="{w-1}" y1="44.5" y2="44.5" stroke="{C['border']}"/>
<circle cx="26" cy="22.5" r="6.5" fill="#ff5f57"/><circle cx="48" cy="22.5" r="6.5" fill="#febc2e"/><circle cx="70" cy="22.5" r="6.5" fill="#28c840"/>
<text x="{w/2}" y="27.5" text-anchor="middle" font-size="{title_size}" fill="{C['dim']}">{esc(chrome_title)}</text>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
<title>{esc(label)}</title>
<style>{BASE_CSS}{css}</style>
{DEFS}
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{C['bg']}" stroke="{C['border']}"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="url(#glow)"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="url(#glow2)"/>
{chrome}
{body}
</svg>
"""


def spans(parts):
    """parts: list of (text, color_key, extra_attrs)."""
    out = []
    for p in parts:
        text, color = p[0], p[1]
        extra = p[2] if len(p) > 2 else ""
        fill = C.get(color, color)
        out.append(f'<tspan fill="{fill}" {extra}>{esc(text)}</tspan>')
    return "".join(out)


def text(x, y, size, parts, cls="", delay=None, anchor=None):
    style = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    a = f' text-anchor="{anchor}"' if anchor else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" xml:space="preserve"{c}{style}{a}>{spans(parts)}</text>'


def prompt_parts(path="~"):
    return [(HOST, "green", 'font-weight="700"'), (":", "text"), (path, "cyan", 'font-weight="700"'), ("$ ", "text")]


class Typer:
    """Types a command one character at a time (each char is its own element)."""

    def __init__(self, start=0.3, speed=0.065):
        self.t = start
        self.speed = speed

    def wait(self, s):
        self.t += s

    def prompt(self, x, y, size, cmd, path="~"):
        out = [text(x, y, size, prompt_parts(path), "on", self.t)]
        plen = len(HOST) + 1 + len(path) + 2
        self.t += 0.35
        cx = x + plen * size * CW
        for ch in cmd:
            if ch != " ":
                out.append(text(round(cx, 2), y, size, [(ch, "bright")], "on", self.t))
            cx += size * CW
            self.t += self.speed
        self.t += 0.3
        return "\n".join(out)


def chips(x, y, items, size=13, accent="cyan", gap=8, max_x=None):
    out, cx = [], x
    for it in items:
        w = len(it) * size * CW + 20
        if max_x and cx + w > max_x:
            break
        out.append(f'<rect x="{cx:.1f}" y="{y - size - 6}" width="{w:.1f}" height="{size + 13}" rx="{(size + 13) / 2}" fill="{C["chip"]}" stroke="{C[accent]}" stroke-opacity=".35"/>')
        out.append(text(round(cx + 10, 1), y, size, [(it, "text")]))
        cx += w + gap
    return "\n".join(out)


# ─────────────────────────── builders ───────────────────────────
def header():
    w, h, x = 1200, 430, 40
    ty = Typer()
    b = [ty.prompt(x, 92, 20, "whoami")]
    b.append(text(x, 158, 50, [("Royston Akash Dsouza", "url(#g)", 'font-weight="800"')], "fade", ty.t))
    ty.wait(0.25)
    b.append(text(x, 196, 19, [("Software Engineer", "text"), ("  ·  ", "dim"), ("full-stack", "text"), ("  ·  ", "dim"),
                               ("distributed systems", "text"), ("  ·  ", "dim"), ("agentic AI", "text")], "fade", ty.t))
    ty.wait(0.5)
    b.append(ty.prompt(x, 252, 20, "cat now.md"))
    for i, line in enumerate(NOW):
        b.append(text(x, 288 + i * 32, 19, [("▸ ", ACCENTS[i]), (line, "text")], "fade", ty.t))
        ty.wait(0.18)
    ty.wait(0.3)
    y = 398
    b.append(text(x, y, 20, prompt_parts(), "on", ty.t))
    cx = x + (len(HOST) + 4) * 20 * CW
    b.append(f'<g class="on" style="animation-delay:{ty.t:.2f}s"><rect class="blink" x="{cx}" y="{y - 17}" width="11" height="22" fill="{C["green"]}"/></g>')
    # decorative monogram
    b.append(f'<text x="{w - 48}" y="300" text-anchor="end" font-size="210" font-weight="800" fill="url(#g)" opacity=".10">{{rd}}</text>')
    return svg(w, h, "Royston Akash Dsouza: software engineer. Full-stack, distributed systems and agentic AI.",
               "\n".join(b), f"{HOST}: ~ — zsh")


ART = [
    "██████╗ ██████╗ ",
    "██╔══██╗██╔══██╗",
    "██████╔╝██║  ██║",
    "██╔══██╗██║  ██║",
    "██║  ██║██████╔╝",
    "╚═╝  ╚═╝╚═════╝ ",
]


def neofetch():
    w = 1200
    size, lh, ix, iy = 17, 29, 420, 132
    rows = len(INFO) + 4
    h = iy + rows * lh + 10
    b = [text(40, 86, 18, prompt_parts() + [("neofetch", "bright")])]
    # ascii monogram, gradient filled
    art_size = 30
    art_top = iy + (rows * lh - len(ART) * art_size * 1.0) / 2 - 10
    for i, line in enumerate(ART):
        b.append(text(48, round(art_top + i * art_size * 1.0, 1), art_size, [(line, "url(#g)")], "fade", 0.1 + i * 0.06))
    b.append(text(48 + len(ART[0]) * art_size * CW / 2, round(art_top + len(ART) * art_size * 1.0 + 26, 1), 15,
                  [("github.com/roystondz", "dim")], "fade", 0.5, "middle"))
    # info
    d = 0.15
    b.append(text(ix, iy, size, [("royston", "cyan", 'font-weight="700"'), ("@", "text"), ("github", "cyan", 'font-weight="700"')], "fade", d))
    b.append(text(ix, iy + lh, size, [("─" * 17, "dim")], "fade", d))
    for i, (k, v) in enumerate(INFO):
        d += 0.06
        b.append(text(ix, iy + (i + 2) * lh, size, [(f"{k}:".ljust(12), ACCENTS[i % len(ACCENTS)], 'font-weight="700"'), (v, "text")], "fade", d))
    sy = iy + (len(INFO) + 2) * lh + 6
    for i, c in enumerate(["#30363d", "pink", "green", "yellow", "cyan", "purple", "orange", "bright"]):
        b.append(f'<rect class="fade" style="animation-delay:{d + 0.1 + i * 0.04:.2f}s" x="{ix + i * 38}" y="{sy}" width="34" height="20" rx="3" fill="{C.get(c, c)}"/>')
    return svg(w, h, "About Royston: " + "; ".join(f"{k}: {v}" for k, v in INFO), "\n".join(b), f"{HOST}: ~ — neofetch")


# Project cards are one narrow design used everywhere: two fit side by side in
# GitHub's widest README column (846px), and they stack on laptops and phones.
CARD_W, CARD_CHARS = 400, 39


def chip_rows(items, size, avail):
    rows, cur, used = [], [], 0
    for it in items:
        w = len(it) * size * CW + 20
        if cur and used + w > avail:
            rows.append(cur)
            cur, used = [], 0
        cur.append(it)
        used += w + 8
    if cur:
        rows.append(cur)
    return rows


def chip_block(x, y, items, size, accent, avail, row_h=30):
    """Chips that wrap onto new rows. Returns (svg, baseline of the last row)."""
    rows = chip_rows(items, size, avail)
    out = [chips(x, y + r * row_h, row, size, accent) for r, row in enumerate(rows)]
    return "\n".join(out), y + (len(rows) - 1) * row_h


def card_height(p):
    n = len(textwrap.wrap(p["summary"], CARD_CHARS))
    r = len(chip_rows(p["stack"], 12, CARD_W - 44))
    return 126 + (n - 1) * 22 + 40 + (r - 1) * 30 + 24


def project_card(p, i, height):
    w, x = CARD_W, 24
    acc = ACCENTS[i % len(ACCENTS)]
    b = [f'<rect x="1" y="22" width="4" height="{height - 44}" rx="2" fill="{C[acc]}"/>']
    b.append(text(x, 36, 12, [("~/projects/", "dim"), (p["slug"], acc)]))
    b.append(text(x, 70, 22, [(p["title"], "bright", 'font-weight="800"')]))
    b.append(text(w - 20, 70, 18, [("↗", "dim")], anchor="end"))
    b.append(text(x, 94, 12, [(f'{p["kind"]} · {p["year"]}', "dim")]))
    if p.get("live"):
        b.append(f'<circle cx="{w - 58}" cy="90" r="4" fill="{C["green"]}"><animate attributeName="opacity" values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>')
        b.append(text(w - 20, 94, 12, [("live", "green")], anchor="end"))
    for j, line in enumerate(textwrap.wrap(p["summary"], CARD_CHARS)):
        b.append(text(x, 126 + j * 22, 15, [(line, "text")]))
    rows = len(chip_rows(p["stack"], 12, w - 44))
    chip_svg, _ = chip_block(x, height - 24 - (rows - 1) * 30, p["stack"], 12, acc, w - 44)
    b.append(chip_svg)
    return svg(w, height, f'{p["title"]}: {p["summary"]} Stack: {", ".join(p["stack"])}.', "\n".join(b))


def gitlog():
    w = 1200
    top, gap = 140, 108
    h = top + len(CAREER) * gap + 46
    gx = 58
    b = [text(40, 86, 18, prompt_parts("~/career") + [("git log --graph --decorate", "bright")])]
    b.append(f'<line x1="{gx}" x2="{gx}" y1="{top - 12}" y2="{top + len(CAREER) * gap - 8}" stroke="{C["border"]}" stroke-width="3"/>')
    for i, c in enumerate(CAREER):
        y = top + i * gap
        acc = ACCENTS[i % len(ACCENTS)]
        d = 0.15 + i * 0.22
        sha = hashlib.sha1(c["org"].encode()).hexdigest()[:7]
        dot = f'<circle cx="{gx}" cy="{y - 6}" r="8" fill="{C["bg"]}" stroke="{C[acc]}" stroke-width="3"/>'
        if c.get("head"):
            dot += f'<circle cx="{gx}" cy="{y - 6}" r="14" fill="none" stroke="{C[acc]}" stroke-opacity=".5"><animate attributeName="r" values="9;18;9" dur="2.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0;.6" dur="2.4s" repeatCount="indefinite"/></circle>'
        b.append(f'<g class="fade" style="animation-delay:{d:.2f}s">{dot}')
        parts = [(sha, "yellow"), ("  ", "text")]
        if c.get("head"):
            parts += [("(", "yellow"), ("HEAD -> ", "cyan", 'font-weight="700"'), ("main", "green", 'font-weight="700"'), (")", "yellow"), ("  ", "text")]
        parts += [(c["role"], "bright", 'font-weight="700"'), (" @ ", "dim"), (c["org"], acc, 'font-weight="700"')]
        b.append(text(gx + 30, y, 17, parts))
        b.append(text(gx + 30, y + 28, 15, [(c["when"], "dim"), ("   ", "dim"), (c["note"], "text")]))
        b.append(chips(gx + 30, y + 62, c["skills"], 12, acc))
        b.append("</g>")
    yb = top + len(CAREER) * gap - 2
    b.append(f'<g class="fade" style="animation-delay:{0.15 + len(CAREER) * 0.22:.2f}s"><circle cx="{gx}" cy="{yb - 6}" r="5" fill="{C["dim"]}"/>')
    b.append(text(gx + 30, yb, 15, [("0000001", "yellow"), ("  initial commit: hello, world", "dim")]) + "</g>")
    label = "Career: " + "; ".join(f'{c["role"]} at {c["org"]} ({c["when"]}): {c["note"]}' for c in CAREER)
    return svg(w, h, label, "\n".join(b), f"{HOST}: ~/career — git log")


def footer():
    w, h, x, y = 1200, 92, 40, 56
    ty = Typer(start=0.4, speed=0.09)
    b = [ty.prompt(x, y, 19, "exit")]
    b.append(text(x + 22 * 19 * CW, y, 19, [("logout", "dim"), ("  ·  ", "dim"), ("thanks for stopping by ", "text"), ("✦", "purple")], "fade", ty.t + 0.1))
    b.append(text(w - 40, y, 15, [("[process completed]", "dim")], "fade", ty.t + 0.5, "end"))
    return svg(w, h, "logout: thanks for stopping by", "\n".join(b))


# ─────────────────────── phone layouts ──────────────────────────
# GitHub's README column is ~293px wide on a 375px phone. These are drawn on a
# 380px canvas so text lands around 12px on screen, instead of ~5px when the
# 1200px desktop art is squeezed down. The README swaps them in below 768px.
MW, MX = 380, 20


def header_m():
    ty = Typer(speed=0.06)
    b = [ty.prompt(MX, 78, 15, "whoami")]
    b.append(text(MX, 128, 36, [("Royston Akash", "url(#g)", 'font-weight="800"')], "fade", ty.t))
    b.append(text(MX, 170, 36, [("Dsouza", "url(#g)", 'font-weight="800"')], "fade", ty.t + 0.1))
    ty.wait(0.3)
    b.append(text(MX, 204, 16, [("Software Engineer", "bright", 'font-weight="700"')], "fade", ty.t))
    b.append(text(MX, 228, 14, [("full-stack", "text"), (" · ", "dim"), ("systems", "text"), (" · ", "dim"), ("agentic AI", "text")], "fade", ty.t + 0.1))
    ty.wait(0.5)
    b.append(ty.prompt(MX, 274, 15, "cat now.md"))
    y = 304
    for i, line in enumerate(NOW):
        for j, seg in enumerate(textwrap.wrap(line, 36)):
            b.append(text(MX, y, 14, [("▸ " if j == 0 else "  ", ACCENTS[i]), (seg, "text")], "fade", ty.t))
            y += 21
        y += 7
        ty.wait(0.18)
    y += 20
    b.append(text(MX, y, 15, prompt_parts(), "on", ty.t))
    cx = MX + (len(HOST) + 4) * 15 * CW
    b.append(f'<g class="on" style="animation-delay:{ty.t:.2f}s"><rect class="blink" x="{cx}" y="{y - 13}" width="9" height="17" fill="{C["green"]}"/></g>')
    return svg(MW, y + 28, "Royston Akash Dsouza: software engineer. Full-stack, distributed systems and agentic AI.",
               "\n".join(b), "~ — zsh", title_size=12)


def neofetch_m():
    b = [text(MX, 76, 14, prompt_parts() + [("neofetch", "bright")])]
    art_size = 20
    ax = (MW - len(ART[0]) * art_size * CW) / 2
    for i, line in enumerate(ART):
        b.append(text(round(ax, 1), 116 + i * art_size, art_size, [(line, "url(#g)")], "fade", 0.1 + i * 0.06))
    b.append(text(MW / 2, 116 + len(ART) * art_size + 22, 13, [("github.com/roystondz", "dim")], "fade", 0.5, "middle"))
    y, d = 296, 0.15
    b.append(text(MX, y, 15, [("royston", "cyan", 'font-weight="700"'), ("@", "text"), ("github", "cyan", 'font-weight="700"')], "fade", d))
    b.append(text(MX, y + 22, 15, [("─" * 17, "dim")], "fade", d))
    y += 58
    for i, (k, v) in enumerate(INFO):
        d += 0.05
        g = [text(MX, y, 12, [(k.upper(), ACCENTS[i % len(ACCENTS)], 'font-weight="700" letter-spacing="1"')])]
        for j, seg in enumerate(textwrap.wrap(v, 38)):
            g.append(text(MX, y + 21 + j * 20, 14, [(seg, "text")]))
        b.append(f'<g class="fade" style="animation-delay:{d:.2f}s">' + "".join(g) + "</g>")
        y += 21 + 20 * len(textwrap.wrap(v, 38)) + 14
    for i, c in enumerate(["#30363d", "pink", "green", "yellow", "cyan", "purple", "orange", "bright"]):
        b.append(f'<rect class="fade" style="animation-delay:{d + 0.1 + i * 0.04:.2f}s" x="{MX + i * 36}" y="{y - 6}" width="32" height="18" rx="3" fill="{C.get(c, c)}"/>')
    return svg(MW, y + 36, "About Royston: " + "; ".join(f"{k}: {v}" for k, v in INFO), "\n".join(b), "~ — neofetch", title_size=12)


def gitlog_m():
    gx, cx = 26, 50
    avail = MW - cx - 18
    b = [text(MX, 76, 14, prompt_parts("~/career") + [("git log --graph", "bright")])]
    y, first = 124, None
    for i, c in enumerate(CAREER):
        acc = ACCENTS[i % len(ACCENTS)]
        sha = hashlib.sha1(c["org"].encode()).hexdigest()[:7]
        first = first or y
        g = [f'<circle cx="{gx}" cy="{y - 5}" r="7" fill="{C["bg"]}" stroke="{C[acc]}" stroke-width="3"/>']
        if c.get("head"):
            g.append(f'<circle cx="{gx}" cy="{y - 5}" r="12" fill="none" stroke="{C[acc]}"><animate attributeName="r" values="8;15;8" dur="2.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0;.6" dur="2.4s" repeatCount="indefinite"/></circle>')
        parts = [(sha, "yellow")]
        if c.get("head"):
            parts += [("  (", "yellow"), ("HEAD -> ", "cyan", 'font-weight="700"'), ("main", "green", 'font-weight="700"'), (")", "yellow")]
        g.append(text(cx, y, 13, parts))
        g.append(text(cx, y + 25, 16, [(c["role"], "bright", 'font-weight="700"')]))
        g.append(text(cx, y + 47, 14, [("@ ", "dim"), (c["org"], acc, 'font-weight="700"')]))
        g.append(text(cx, y + 69, 13, [(c["when"], "dim")]))
        ny = y + 93
        for seg in textwrap.wrap(c["note"], 38):
            g.append(text(cx, ny, 13, [(seg, "text")]))
            ny += 19
        chip_svg, last = chip_block(cx, ny + 14, c["skills"], 12, acc, avail)
        g.append(chip_svg)
        b.append(f'<g class="fade" style="animation-delay:{0.15 + i * 0.22:.2f}s">' + "".join(g) + "</g>")
        y = last + 50
    b.insert(1, f'<line x1="{gx}" x2="{gx}" y1="{first - 5}" y2="{y - 5}" stroke="{C["border"]}" stroke-width="3"/>')
    b.append(f'<g class="fade" style="animation-delay:{0.15 + len(CAREER) * 0.22:.2f}s"><circle cx="{gx}" cy="{y - 5}" r="5" fill="{C["dim"]}"/>')
    b.append(text(cx, y, 13, [("0000001", "yellow"), (" initial commit", "dim")]) + "</g>")
    label = "Career: " + "; ".join(f'{c["role"]} at {c["org"]} ({c["when"]}): {c["note"]}' for c in CAREER)
    return svg(MW, y + 30, label, "\n".join(b), "~/career — git log", title_size=12)


def footer_m():
    ty = Typer(start=0.4, speed=0.09)
    b = [ty.prompt(MX, 44, 15, "exit")]
    b.append(text(MX, 74, 14, [("logout", "dim"), (" · ", "dim"), ("thanks for stopping by ", "text"), ("✦", "purple")], "fade", ty.t + 0.1))
    return svg(MW, 100, "logout: thanks for stopping by", "\n".join(b))


def main():
    (OUT / "projects").mkdir(parents=True, exist_ok=True)
    (OUT / "mobile").mkdir(parents=True, exist_ok=True)
    built = {
        "header.svg": header(), "neofetch.svg": neofetch(), "career.svg": gitlog(), "footer.svg": footer(),
        "mobile/header.svg": header_m(), "mobile/neofetch.svg": neofetch_m(),
        "mobile/career.svg": gitlog_m(), "mobile/footer.svg": footer_m(),
    }
    height = max(card_height(p) for p in PROJECTS)
    for i, p in enumerate(PROJECTS):
        built[f'projects/{p["slug"]}.svg'] = project_card(p, i, height)
    for name, content in built.items():
        (OUT / name).write_text(content)
    print(f"built {len(built)} SVGs in {OUT}")


if __name__ == "__main__":
    main()

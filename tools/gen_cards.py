import math
import os
import random
import sys

random.seed(11)

CYAN, VIOLET, PINK, AMBER, GREEN = "#ff2b3a", "#c4142a", "#ff6a4d", "#ffb066", "#ff5a66"
TITLE, DESC, LABEL = "#f6eeee", "#b8a3a5", "#7d5d61"

STYLE = """
.s{font-family:-apple-system,BlinkMacSystemFont,'Inter','Segoe UI',Helvetica,Arial,sans-serif}
.m{font-family:ui-monospace,'JetBrains Mono',SFMono-Regular,Menlo,Consolas,monospace}
"""


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def card(w, h, tag, status, title, desc, tags, demo, alt, subtitle=None):
    top, gap, size = (126, 20, 14) if subtitle else (112, 22, 15)
    lines = "".join(
        f'<text x="32" y="{top + i * gap}" class="s" font-size="{size}" fill="{DESC}">{esc(l)}</text>'
        for i, l in enumerate(desc)
    )
    if subtitle:
        lines = f'<text x="32" y="100" class="m" font-size="12" letter-spacing="1" fill="{CYAN}">{esc(subtitle)}</text>' + lines
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(alt)}">
<style>{STYLE}</style>
<defs>
<linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#140809"/><stop offset="1" stop-color="#060304"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".7"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/></linearGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#cbg)" stroke="#3a1a1e" stroke-width="1.5"/>
<rect x="24" y="1" width="{w - 48}" height="1.5" fill="url(#edge)"/>
<text x="32" y="42" class="m" font-size="11" letter-spacing="2.5" fill="{LABEL}">{esc(tag)}</text>
<text x="32" y="80" class="s" font-size="28" font-weight="700" fill="{TITLE}">{esc(title)}</text>
{lines}
<text x="32" y="{h - 30}" class="m" font-size="11.5" letter-spacing="2" fill="{LABEL}">{esc(tags)}</text>
<circle cx="{w - 32 - len(status) * 8.8 - 12}" cy="38" r="3.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>
<text x="{w - 32}" y="42" text-anchor="end" class="m" font-size="11" letter-spacing="2" fill="{GREEN}" fill-opacity=".85">{esc(status)}</text>
{demo}
</svg>
'''


def screen(x, y, w, h, cid):
    return (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#030202" stroke="#2e1418"/>'
    )


def onoff(windows, dur):
    kt, vals = [0.0], ["0"]
    for a, b in windows:
        kt += [a, a + 0.015, b - 0.015, b]
        vals += ["0", "1", "1", "0"]
    kt.append(1.0)
    vals.append("0")
    kt = [round(min(max(t, 0), 1), 4) for t in kt]
    for i in range(1, len(kt)):
        if kt[i] < kt[i - 1]:
            kt[i] = kt[i - 1]
    return f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(map(str, kt))}" dur="{dur}s" repeatCount="indefinite"/>'


def cursor_magic():
    import importlib.util
    spec = importlib.util.spec_from_file_location("sim_cursor", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim_cursor.py"))
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    W, H = 1200, 260
    X, Y, DW, DH = 600, 58, 568, 176
    out = [screen(X, Y, DW, DH, "scr"), '<g clip-path="url(#scr)">']
    for gx in range(X, X + DW, 24):
        out.append(f'<line x1="{gx}" y1="{Y}" x2="{gx}" y2="{Y + DH}" stroke="#ff4d5e" stroke-opacity=".04"/>')
    for gy in range(Y, Y + DH, 24):
        out.append(f'<line x1="{X}" y1="{gy}" x2="{X + DW}" y2="{gy}" stroke="#ff4d5e" stroke-opacity=".04"/>')
    out.append(sim.demo(X, Y, DW, DH))
    labels = [
        ("jelly.frag", "soft blob · smin(body, tail) · squash"),
        ("comet.frag", "speed × 0.08 tail · 12 Hz sparkles · moon"),
        ("orb.h", "3 tilted 3D orbits · 10 ghosts + 3 particles"),
    ]
    for s, (name, desc) in enumerate(labels):
        out.append(
            f'<g>{sim.window_opacity(s, len(labels))}<text x="{X + 16}" y="{Y + DH - 14}" class="m" font-size="11" fill="{LABEL}">styles/<tspan fill="{CYAN}">{name}</tspan>  <tspan fill="{LABEL}">{esc(desc)}</tspan></text></g>'
        )
    out.append(f'<text x="{X + DW - 16}" y="{Y + 22}" text-anchor="end" class="m" font-size="10.5" fill="{LABEL}">spring k=260 c=14 · motion.h</text>')
    out.append("</g>")
    return card(
        W, H, "01 / FEATURED · KWIN EFFECT", "PRIVATE · ACTIVE", "Cursor Magic",
        ["Replaces your actual mouse pointer on KDE Plasma",
         "with living, animated cursors. Drawn inside KWin",
         "in the same frame as everything else: GPU shaders,",
         "spring physics, moods, zero added lag."],
        "C++ · GLSL · KWIN · QT QUICK · WAYLAND", "".join(out),
        "Cursor Magic: animated, reactive mouse cursors for KDE Plasma, drawn inside KWin with no added lag. The demo is simulated from the project's own Jelly, Comet and Orb code.",
    )


def half_demo_box():
    return 340, 58, 232, 128


def besa():
    X, Y, DW, DH = half_demo_box()
    D = 8
    out = [screen(X, Y, DW, DH, "scr"), '<g clip-path="url(#scr)">']
    px, py, pw, ph = X + 46, Y + 14, 140, 26
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="13" fill="#1c0d0f" stroke="#4a1c22"/>')
    out.append(f'<circle cx="{px + 15}" cy="{py + 13}" r="4.5" fill="{PINK}"><animate attributeName="opacity" values="1;.35;1" dur="1s" repeatCount="indefinite"/></circle>')
    n = 20
    for i in range(n):
        bx = px + 28 + i * 5.3
        hs = [random.uniform(2, 18) for _ in range(6)]
        talk = ";".join(fmt(v) for v in hs)
        vals = f"2;{talk};2;2"
        kt = "0;" + ";".join(f"{0.02 + 0.08 * k:.2f}" for k in range(6)) + ";0.52;1"
        ys = ";".join(fmt(py + 13 - v / 2) for v in [2] + hs + [2, 2])
        out.append(
            f'<rect x="{fmt(bx)}" width="2.6" rx="1.3" fill="{CYAN}" y="{py + 12}" height="2">'
            f'<animate attributeName="height" values="{vals}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ys}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/></rect>'
        )
    raw = ["uh so fix the auth", "module, I mean the", "user module"]
    for i, line in enumerate(raw):
        a = 0.06 + i * 0.14
        b = a + 0.13
        cid = f"tv{i}"
        out.append(
            f'<clipPath id="{cid}"><rect x="{X + 16}" y="{Y + 50 + i * 16}" height="16" width="0">'
            f'<animate attributeName="width" values="0;0;200;200;200" keyTimes="0;{a:.2f};{b:.2f};.99;1" dur="{D}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<g clip-path="url(#{cid})">{onoff([(0.0, 0.6)], D)}<text x="{X + 18}" y="{Y + 62 + i * 16}" class="m" font-size="11" fill="{DESC}">{esc(line)}</text></g>'
        )
    out.append(
        f'<g>{onoff([(0.6, 0.99)], D)}<text x="{X + 18}" y="{Y + 66}" class="s" font-size="15" font-weight="600" fill="{TITLE}">Fix the user module.</text></g>'
    )
    out.append(
        f'<g>{onoff([(0.7, 0.99)], D)}<text x="{X + 18}" y="{Y + 92}" class="m" font-size="11" fill="{GREEN}">✓ end of turn · 0.5 s</text></g>'
    )
    out.append(
        f'<g>{onoff([(0.82, 0.99)], D)}<text x="{X + 18}" y="{Y + 110}" class="m" font-size="11" fill="{LABEL}">typed into focused window</text></g>'
    )
    out.append("</g>")
    return card(
        600, 220, "02 / VOICE AGENT", "PRIVATE · ACTIVE", "Besa",
        ["A voice agent for Linux, local or", "via API. Knows when you're done", "talking; dictates, chats, calls tools."],
        "PYTHON · QML · PARAKEET · OLLAMA", "".join(out),
        "Besa: a voice agent for Linux that runs locally or through an API, with semantic end-of-turn detection, conversation and tool calling.",
    )


def osm():
    X, Y, DW, DH = half_demo_box()
    D = 9
    out = [screen(X, Y, DW, DH, "scr"), '<g clip-path="url(#scr)">']
    rows = [
        ("api-tests", [(0, 0.55, "Working", AMBER), (0.55, 1, "New result", CYAN)]),
        ("ui-polish", [(0, 0.25, "Working", AMBER), (0.25, 0.7, "Needs you", PINK), (0.7, 1, "Working", AMBER)]),
        ("docs", [(0, 0.4, "Idle", LABEL), (0.4, 1, "Working", AMBER)]),
        ("migrate-db", [(0, 0.8, "Working", AMBER), (0.8, 1, "Idle", LABEL)]),
    ]
    for i, (name, states) in enumerate(rows):
        ry = Y + 14 + i * 27
        out.append(f'<rect x="{X + 10}" y="{ry}" width="{DW - 20}" height="22" rx="6" fill="#140a0b"/>')
        out.append(f'<text x="{X + 34}" y="{ry + 15}" class="m" font-size="11" fill="{TITLE}">{name}</text>')
        for a, b, label, col in states:
            pulse = '<animate attributeName="r" values="3.5;5;3.5" dur=".9s" repeatCount="indefinite"/>' if label in ("Working", "Needs you") else ""
            out.append(
                f'<g>{onoff([(a, b)], D)}'
                f'<circle cx="{X + 22}" cy="{ry + 11}" r="3.5" fill="{col}" filter="url(#glow)">{pulse}</circle>'
                f'<text x="{X + DW - 18}" y="{ry + 15}" text-anchor="end" class="m" font-size="10.5" fill="{col}">{label}</text></g>'
            )
    y1, y3 = Y + 25, Y + 79
    out.append(
        f'<circle r="3" fill="{VIOLET}" filter="url(#glow)" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.5;.52;.6;.62;1" dur="{D}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{y1};{y1};{y1};{y3};{y3};{y3}" keyTimes="0;.5;.52;.6;.62;1" dur="{D}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cx" values="{X + 22};{X + 22};{X + 22};{X + 22};{X + 22};{X + 22}" dur="{D}s" repeatCount="indefinite"/></circle>'
    )
    out.append(
        f'<g>{onoff([(0.27, 0.45)], D)}<rect x="{X + 60}" y="{Y + DH - 20}" width="{DW - 70}" height="16" rx="5" fill="{PINK}" fill-opacity=".14" stroke="{PINK}" stroke-opacity=".4"/>'
        f'<text x="{X + 68}" y="{Y + DH - 8.5}" class="m" font-size="9.5" fill="{PINK}">ui-polish needs you</text></g>'
    )
    out.append(
        f'<g>{onoff([(0.5, 0.64)], D)}<text x="{X + 18}" y="{Y + DH - 8}" class="m" font-size="9.5" fill="{VIOLET}">osm send docs …</text></g>'
    )
    out.append("</g>")
    return card(
        600, 220, "03 / AGENTS", "AT ONAZA", "OSM",
        ["A terminal for running many AI", "agent sessions at once. Shows who", "needs you; survives reboots."],
        "RUST · TYPESCRIPT · CLAUDE CODE", "".join(out),
        "OSM (Open Session Manager): a terminal for running many AI agent sessions at once.",
        subtitle="Open Session Manager",
    )


def glass():
    X, Y, DW, DH = half_demo_box()
    D = 10
    blobs = (
        f'<g id="blobs">'
        f'<circle cx="{X + 50}" cy="{Y + 40}" r="55" fill="{VIOLET}"><animate attributeName="cx" values="{X + 50};{X + 120};{X + 50}" dur="{D}s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{X + 190}" cy="{Y + 90}" r="60" fill="#ff1f2f"><animate attributeName="cy" values="{Y + 90};{Y + 40};{Y + 90}" dur="{D * 0.8}s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{X + 110}" cy="{Y + 130}" r="45" fill="{PINK}"><animate attributeName="cx" values="{X + 110};{X + 40};{X + 110}" dur="{D * 1.2}s" repeatCount="indefinite"/></circle>'
        f"</g>"
    )
    out = [
        screen(X, Y, DW, DH, "scr"),
        '<filter id="wall" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>',
        '<filter id="frost" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>',
        '<g clip-path="url(#scr)">',
        f'<rect x="{X}" y="{Y}" width="{DW}" height="{DH}" fill="#0a0405"/>',
        f'<g filter="url(#wall)" opacity=".75">{blobs}</g>',
    ]
    bx, by, bw, bh = X + 34, Y + DH - 34, DW - 68, 26
    out.append(f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10"/></clipPath>')
    out.append(f'<g clip-path="url(#bar)"><g filter="url(#frost)"><use href="#blobs"/></g><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#fff" fill-opacity=".14"/></g>')
    out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="none" stroke="#fff" stroke-opacity=".35"/>')
    cols = [CYAN, VIOLET, PINK, AMBER, GREEN]
    for i, c in enumerate(cols):
        cx = bx + 26 + i * 30
        cy = by + bh / 2
        a = 0.1 + i * 0.12
        out.append(
            f'<g transform="translate({cx} {cy})"><g>'
            f'<animateTransform attributeName="transform" type="scale" values="1;1;1.35;1;1" keyTimes="0;{a:.2f};{a + 0.05:.2f};{a + 0.12:.2f};1" dur="{D}s" repeatCount="indefinite"/>'
            f'<rect x="-7" y="-7" width="14" height="14" rx="4" fill="{c}" fill-opacity=".85"/></g></g>'
        )
    cx0, cx1 = bx + 26, bx + 26 + 4 * 30
    out.append(
        f'<path d="M0 0 L0 13 L3.6 9.8 L5.8 14.8 L7.9 13.9 L5.8 9 L10.3 9 Z" fill="#fff" stroke="#030202" stroke-width="1">'
        f'<animateMotion path="M {cx0 - 20} {by + 30} L {cx0} {by + 10} L {cx1} {by + 10} L {cx1 + 30} {by - 40} L {cx0 - 20} {by + 30}" keyPoints="0;.1;.65;.85;1" keyTimes="0;.1;.65;.85;1" dur="{D}s" repeatCount="indefinite"/></path>'
    )
    kx, ky, kw, kh = X + DW - 96, Y + 12, 84, 50
    out.append(f'<clipPath id="card"><rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="10"/></clipPath>')
    out.append(
        f'<g>{onoff([(0.15, 0.95)], D)}'
        f'<g clip-path="url(#card)"><g filter="url(#frost)"><use href="#blobs"/></g><rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" fill="#fff" fill-opacity=".14"/></g>'
        f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="10" fill="none" stroke="#fff" stroke-opacity=".35"/>'
        f'<text x="{kx + 12}" y="{ky + 26}" class="s" font-size="17" font-weight="600" fill="#fff">14:02</text>'
        f'<text x="{kx + 12}" y="{ky + 41}" class="m" font-size="9" fill="#fff" fill-opacity=".75">mon · dec 7</text></g>'
    )
    out.append("</g>")
    return card(
        600, 220, "04 / DESKTOP", "PRIVATE · DAILY DRIVER", "Glass Theme",
        ["A frosted-glass look for KDE", "Plasma 6, all generated from one", "set of design tokens."],
        "QML · C++ · PYTHON · PLASMA 6", "".join(out),
        "Glass Theme: a frosted-glass theme, widgets and wallpaper for KDE Plasma 6.",
    )


def leads():
    X, Y, DW, DH = half_demo_box()
    D = 9
    out = [screen(X, Y, DW, DH, "scr"), '<g clip-path="url(#scr)">']
    mx, my, mw, mh = X + 10, Y + 10, 78, DH - 20
    out.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="6" fill="#140a0b"/>')
    for d in [f"M{mx} {my + 30} Q {mx + 40} {my + 50} {mx + mw} {my + 20}", f"M{mx + 25} {my} L {mx + 35} {my + mh}", f"M{mx} {my + 85} L {mx + mw} {my + 70}"]:
        out.append(f'<path d="{d}" stroke="#4a1c22" stroke-width="3" fill="none"/>')
    pins = [(mx + 18, my + 22), (mx + 55, my + 40), (mx + 38, my + 66), (mx + 62, my + 92)]
    for i, (x, y) in enumerate(pins):
        a = 0.05 + i * 0.08
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.2f};{a + 0.03:.2f};.95;1" dur="{D}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 -14;0 -14;0 0;0 0;0 0" keyTimes="0;{a:.2f};{a + 0.04:.2f};.95;1" dur="{D}s" repeatCount="indefinite"/>'
            f'<path d="M{x} {y} c -6 -7 -6 -14 0 -14 c 6 0 6 7 0 14 z" fill="{PINK}" filter="url(#glow)"/><circle cx="{x}" cy="{y - 9}" r="2" fill="#030202"/></g>'
        )
    names = [("Joe's Pizza", 0.82, GREEN), ("Lakeside Dental", 0.64, CYAN), ("Ace Plumbing", 0.31, AMBER), ("Bloom Florist", 0.9, GREEN)]
    lx = X + 98
    for i, (n, s, c) in enumerate(names):
        ry = Y + 16 + i * 22
        a = 0.38 + i * 0.07
        bw = 50
        out.append(
            f'<g>{onoff([(a, 0.97)], D)}<text x="{lx}" y="{ry + 9}" class="m" font-size="9.5" fill="{TITLE}">{esc(n)}</text>'
            f'<rect x="{lx}" y="{ry + 13}" width="{bw}" height="3" rx="1.5" fill="#2e1418"/>'
            f'<rect x="{lx}" y="{ry + 13}" width="0" height="3" rx="1.5" fill="{c}"><animate attributeName="width" values="0;0;{bw * s:.0f};{bw * s:.0f}" keyTimes="0;{a:.2f};{a + 0.08:.2f};1" dur="{D}s" repeatCount="indefinite"/></rect>'
            f'<text x="{lx + bw + 6}" y="{ry + 17}" class="m" font-size="9" fill="{c}">{int(s * 100)}</text></g>'
        )
    ex, ey = lx, Y + DH - 22
    out.append(
        f'<g>{onoff([(0.7, 0.97)], D)}<rect x="{ex}" y="{ey}" width="88" height="15" rx="5" fill="{CYAN}" fill-opacity=".15" stroke="{CYAN}" stroke-opacity=".5">'
        f'<animate attributeName="fill-opacity" values=".15;.4;.15" dur="1s" repeatCount="indefinite"/></rect>'
        f'<text x="{ex + 44}" y="{ey + 11}" text-anchor="middle" class="m" font-size="9" fill="{CYAN}">export → CSV</text></g>'
    )
    out.append("</g>")
    return card(
        600, 220, "05 / WEB APP", "PRIVATE · HOSTED", "Lead Puller",
        ["Pulls local businesses from Google", "Maps for any niche and region,", "scores each lead, exports it."],
        "PYTHON · FASTAPI · REACT", "".join(out),
        "Lead Puller: pulls local business listings from Google Maps, scores each lead and exports to CSV or Google Sheets.",
    )


def toolchain():
    W = 1200
    groups = [
        ("LANGUAGES", ["C++", "Rust", "Python", "TypeScript", "QML", "GLSL", "Shell"], CYAN),
        ("DESKTOP", ["Qt 6 / Qt Quick", "KDE Plasma", "KWin", "Wayland", "D-Bus"], VIOLET),
        ("WEB", ["React", "FastAPI", "Supabase", "Node"], PINK),
        ("AI", ["Claude Code", "Whisper", "Parakeet", "Ollama", "Groq"], AMBER),
        ("TOOLS", ["Git", "CMake", "Docker", "Tailscale", "CachyOS / Arch"], GREEN),
    ]
    rows = []
    y = 70
    k = 0
    for label, items, col in groups:
        rows.append(f'<text x="40" y="{y + 19}" class="m" font-size="11.5" letter-spacing="2.5" fill="{LABEL}">{label}</text>')
        x = 190
        for it in items:
            w = len(it) * 7.6 + 28
            d = k * 0.05
            rows.append(
                f'<g style="animation:pop .6s {d:.2f}s cubic-bezier(.2,.8,.2,1) both">'
                f'<rect x="{x}" y="{y}" width="{w:.0f}" height="28" rx="14" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-opacity=".45"/>'
                f'<text x="{x + w / 2:.0f}" y="{y + 18.5}" text-anchor="middle" class="m" font-size="12.5" fill="{TITLE}">{esc(it)}</text></g>'
            )
            x += w + 10
            k += 1
        y += 44
    H = y + 26
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Toolchain. {"; ".join(g[0].title() + ": " + ", ".join(g[1]) for g in groups)}.">
<style>{STYLE}@keyframes pop{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}</style>
<defs><linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#140809"/><stop offset="1" stop-color="#060304"/></linearGradient>
<linearGradient id="scan" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="url(#cbg)" stroke="#3a1a1e" stroke-width="1.5"/>
<text x="40" y="44" class="m" font-size="12" letter-spacing="2.5" fill="{LABEL}">$ <tspan fill="{CYAN}">ls</tspan> ~/toolchain</text>
{"".join(rows)}
<g clip-path="url(#f)"><rect x="-300" y="0" width="260" height="{H}" fill="url(#scan)"><animate attributeName="x" values="-300;{W + 40}" dur="6s" repeatCount="indefinite"/></rect></g>
</svg>
'''


if __name__ == "__main__":
    out = sys.argv[1]
    files = {
        "card-cursor-magic.svg": cursor_magic(),
        "card-besa.svg": besa(),
        "card-osm.svg": osm(),
        "card-glass.svg": glass(),
        "card-lead-puller.svg": leads(),
        "toolchain.svg": toolchain(),
    }
    for name, body in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(body)

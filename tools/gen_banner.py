import math
import random

W, H = 1200, 380
LOOP = 12.0
SPIN = 16.0
SAMPLES = 32
random.seed(7)

CX, CY, R = 930, 190, 118
TILT = -18


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def globe():
    out = []
    lats = [-70, -50, -30, -10, 10, 30, 50, 70]
    for lat in lats:
        rl = R * math.cos(math.radians(lat))
        y = CY - R * math.sin(math.radians(lat))
        n = max(8, int(28 * math.cos(math.radians(lat))))
        for i in range(n):
            lon0 = 2 * math.pi * i / n
            xs, rs, os_ = [], [], []
            for s in range(SAMPLES + 1):
                a = lon0 + 2 * math.pi * s / SAMPLES
                z = math.cos(a)
                xs.append(fmt(CX + rl * math.sin(a)))
                rs.append(fmt(1.1 + 1.5 * (z + 1) / 2))
                os_.append(f"{0.12 + 0.88 * ((z + 1) / 2) ** 1.6:.2f}")
            hue = "url(#dotA)" if (i + int(lat)) % 3 else "url(#dotB)"
            out.append(
                f'<circle cy="{fmt(y)}" fill="{hue}">'
                f'<animate attributeName="cx" values="{";".join(xs)}" dur="{SPIN}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="{";".join(rs)}" dur="{SPIN}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{";".join(os_)}" dur="{SPIN}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
    return f'<g transform="rotate({TILT} {CX} {CY})">' + "".join(out) + "</g>"


def rings():
    specs = [
        (R + 34, 26, 14, "#7cf7ff", 7.0, 0),
        (R + 58, 40, -28, "#b78cff", 11.0, 1),
        (R + 20, 70, 62, "#ff7ad9", 9.0, 2),
    ]
    out = []
    for rx, ry, rot, col, dur, k in specs:
        p = f"M {CX - rx} {CY} a {rx} {ry} 0 1 0 {2 * rx} 0 a {rx} {ry} 0 1 0 {-2 * rx} 0"
        out.append(f'<g transform="rotate({rot} {CX} {CY})">')
        out.append(f'<path id="ring{k}" d="{p}" fill="none" stroke="{col}" stroke-opacity=".18" stroke-width="1"/>')
        for j in range(7):
            out.append(
                f'<circle r="{fmt(3.6 - j * 0.45)}" fill="{col}" opacity="{1 - j * 0.13:.2f}" filter="url(#glow)">'
                f'<animateMotion dur="{dur}s" repeatCount="indefinite" begin="-{j * 0.06 + k:.2f}s" keyPoints="0;1" keyTimes="0;1">'
                f'<mpath href="#ring{k}"/></animateMotion></circle>'
            )
        out.append("</g>")
    return "".join(out)


def stars():
    out = []
    for _ in range(70):
        x, y = random.uniform(0, W), random.uniform(0, H)
        r = random.choice([0.6, 0.8, 1.0, 1.3])
        d = random.uniform(2.5, 6)
        b = random.uniform(0, d)
        out.append(
            f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="#cfe6ff">'
            f'<animate attributeName="opacity" values=".1;.8;.1" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)


WORDS = ["Cursor Magic", "VoiceType", "OSM", "Glass Theme"]


def rotator():
    out = []
    n = len(WORDS)
    seg = 1 / n
    for i, w in enumerate(WORDS):
        a = i * seg
        kt = [0, a, a + 0.02, a + seg - 0.03, a + seg - 0.01, 1]
        kt = [min(max(t, 0), 1) for t in kt]
        kt = sorted(set(round(t, 4) for t in kt))
        vals_o, vals_y = [], []
        for t in kt:
            on = a + 0.02 <= t <= a + seg - 0.03
            vals_o.append("1" if on else "0")
            vals_y.append("0" if on else ("10" if t <= a + 0.02 else "-10"))
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" values="{";".join(vals_o)}" keyTimes="{";".join(map(str, kt))}" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join("0 " + v for v in vals_y)}" keyTimes="{";".join(map(str, kt))}" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<text x="236" y="262" class="mono word">{w}</text>'
            f'<rect x="{240 + len(w) * 12.1:.0f}" y="245" width="11" height="22" fill="#7cf7ff" class="caret" opacity=".8"/></g>'
        )
    return "".join(out)


SEGS = [
    ((1260, 340), (1060, 370), (700, 360), (600, 280)),
    ((600, 280), (520, 216), (500, 120), (600, 96)),
    ((600, 96), (700, 72), (780, 130), (842, 168)),
    ((842, 168), (900, 204), (1010, 250), (1120, 190)),
    ((1120, 190), (1200, 146), (1260, 110), (1290, 30)),
]
CLICK_SEG = 3
CLICK = SEGS[CLICK_SEG][0]
CURSOR_PATH = f"M {SEGS[0][0][0]} {SEGS[0][0][1]} " + " ".join(
    f"C {a[0]} {a[1]} {b[0]} {b[1]} {c[0]} {c[1]}" for _, a, b, c in SEGS
)


def seg_len(seg, n=400):
    p0, p1, p2, p3 = seg
    tot, prev = 0.0, p0
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        pt = tuple(u**3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t**3 * p3[k] for k in range(2))
        tot += math.dist(prev, pt)
        prev = pt
    return tot


LENS = [seg_len(s) for s in SEGS]
FRAC = sum(LENS[:CLICK_SEG]) / sum(LENS)


def cursor():
    kp = f"0;{FRAC:.4f};{FRAC:.4f};1"
    kt = "0;0.42;0.58;1"
    out = [f'<path id="cpath" d="{CURSOR_PATH}" fill="none"/>']
    for j in range(14, 0, -1):
        out.append(
            f'<circle r="{fmt(7 - j * 0.4)}" fill="url(#trail)" opacity="{0.95 - j * 0.055:.2f}">'
            f'<animateMotion dur="{LOOP}s" repeatCount="indefinite" begin="{j * 0.045:.3f}s" keyPoints="{kp}" keyTimes="{kt}" calcMode="spline" keySplines=".45 0 .25 1;0 0 1 1;.6 0 .4 1"><mpath href="#cpath"/></animateMotion></circle>'
        )
    cx, cy = CLICK
    t0, t1 = 0.42 * LOOP, 0.58 * LOOP
    kt_r = f"0;{0.43:.2f};{0.52:.2f};1"
    for d, col in ((0, "#7cf7ff"), (0.25, "#ff7ad9")):
        out.append(
            f'<circle cx="{cx}" cy="{cy}" fill="none" stroke="{col}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="0;0;44;44" keyTimes="{kt_r}" dur="{LOOP}s" begin="{d}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="{kt_r}" dur="{LOOP}s" begin="{d}s" repeatCount="indefinite"/></circle>'
        )
    arrow = "M0 0 L0 24 L6.5 18 L10.5 27.5 L14.5 25.8 L10.6 16.6 L19 16.6 Z"
    out.append(
        f'<g filter="url(#glow)"><g>'
        f'<animateMotion dur="{LOOP}s" repeatCount="indefinite" keyPoints="{kp}" keyTimes="{kt}" calcMode="spline" keySplines=".45 0 .25 1;0 0 1 1;.6 0 .4 1"><mpath href="#cpath"/></animateMotion>'
        f'<g><animateTransform attributeName="transform" type="scale" values="1;1;.82;1;1" keyTimes="0;.42;.44;.47;1" dur="{LOOP}s" repeatCount="indefinite"/>'
        f'<path d="{arrow}" fill="#fff" stroke="#0b0f1a" stroke-width="1.6" stroke-linejoin="round"/></g></g></g>'
    )
    return "".join(out)


def svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset=".55" stop-color="#0c1022"/><stop offset="1" stop-color="#140b24"/></linearGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#6b5cff" stop-opacity=".35"/><stop offset=".6" stop-color="#2ad1ff" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="dotA"><stop offset="0" stop-color="#e8fbff"/><stop offset="1" stop-color="#7cf7ff"/></radialGradient>
<radialGradient id="dotB"><stop offset="0" stop-color="#f4e8ff"/><stop offset="1" stop-color="#b78cff"/></radialGradient>
<radialGradient id="trail"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#7cf7ff"/><stop offset="1" stop-color="#ff7ad9" stop-opacity="0"/></radialGradient>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
<stop offset="0" stop-color="#7cf7ff"/><stop offset=".35" stop-color="#ffffff"/><stop offset=".65" stop-color="#b78cff"/><stop offset="1" stop-color="#ff7ad9"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="6s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity=".015"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#8fb4ff" stroke-opacity=".05"/></pattern>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<style>
.sans{{font-family:'Inter','Segoe UI','SF Pro Display',Helvetica,Arial,sans-serif}}
.mono{{font-family:'JetBrains Mono','Fira Code','SF Mono',Consolas,monospace}}
.title{{font-size:64px;font-weight:800;letter-spacing:-1.5px}}
.sub{{font-size:21px;fill:#a9b6d6}}
.label{{font-size:20px;fill:#5d6b8f}}
.word{{font-size:20px;font-weight:700;fill:#7cf7ff}}
.caret{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.rise{{animation:rise 1.2s cubic-bezier(.2,.8,.2,1) both}}
.rise2{{animation:rise 1.2s .25s cubic-bezier(.2,.8,.2,1) both}}
.rise3{{animation:rise 1.2s .5s cubic-bezier(.2,.8,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
</style>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
{stars()}
<circle cx="{CX}" cy="{CY}" r="{R + 110}" fill="url(#halo)"><animate attributeName="r" values="{R + 100};{R + 125};{R + 100}" dur="5s" repeatCount="indefinite"/></circle>
{globe()}
{rings()}
<rect x="60" y="78" width="560" height="224" rx="18" fill="url(#glass)" stroke="#fff" stroke-opacity=".08"/>
<g class="rise"><text x="92" y="128" class="mono label">~/leonardo $</text></g>
<g class="rise2">
<text x="88" y="196" class="sans title" fill="#7cf7ff" opacity=".35" filter="url(#soft)">Leonardo Gjinaj</text>
<text x="88" y="196" class="sans title" fill="url(#name)">Leonardo Gjinaj</text>
</g>
<g class="rise3">
<text x="92" y="232" class="sans sub">making Linux desktops feel alive</text>
<text x="92" y="262" class="mono label">building ›</text>
{rotator()}
</g>
{cursor()}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#9fb8ff" stroke-opacity=".12"/>
</svg>
'''


if __name__ == "__main__":
    import sys
    open(sys.argv[1], "w").write(svg())

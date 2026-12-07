import math
import random

SIZE = 2.4
BASE_RADIUS = 10.0
U_SIZE = BASE_RADIUS * SIZE
MAX_LAG = BASE_RADIUS * SIZE * 3.0
FPS = 30
SEG = 4.0
STYLES = ["jelly", "comet", "orb"]
LOOP = SEG * len(STYLES)

ACCENT = (1.0, 0.17, 0.23)


def smoothstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def mix3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def hexc(c):
    return "#" + "".join(f"{int(min(max(v, 0), 1) * 255 + 0.5):02x}" for v in c)


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


WAYPOINTS = [
    (0.0, (70, 120)), (0.4, (70, 120)), (0.72, (330, 40)), (1.05, (150, 136)),
    (1.5, (440, 58)), (1.8, (452, 66)), (3.0, (452, 66)), (3.35, (170, 112)), (3.6, (70, 120)), (4.0, (70, 120)),
]
BUTTON = (400, 46, 104, 38)
PRESS = (2.25, 2.42)


def catmull(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return tuple(
        0.5 * (2 * p1[i] + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t2 + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t3)
        for i in range(2)
    )


def pointer_at(t):
    t = t % SEG
    w = WAYPOINTS
    for i in range(len(w) - 1):
        if w[i][0] <= t <= w[i + 1][0]:
            u = (t - w[i][0]) / (w[i + 1][0] - w[i][0])
            p0 = w[max(i - 1, 0)][1]
            p3 = w[min(i + 2, len(w) - 1)][1]
            if w[i][1] == w[i + 1][1]:
                return w[i][1]
            return catmull(p0, w[i][1], w[i + 1][1], p3, u)
    return w[-1][1]


class Motion:
    def __init__(self):
        self.pointer = self.mass = None
        self.velocity = (0.0, 0.0)
        self.mass_v = (0.0, 0.0)
        self.energy = 0.0
        self.press = 0.0
        self.phase = 0.0
        self.time = 0.0
        self.since_click = 99.0
        self.hover_t = 99.0
        self.hover = False
        self.prev_hover = False
        self.idle = 0.0

    def step(self, dt, nxt, pressed, hovering):
        if self.pointer is None:
            self.pointer = self.mass = nxt
        delta = (nxt[0] - self.pointer[0], nxt[1] - self.pointer[1])
        self.pointer = nxt
        inst = (delta[0] / dt, delta[1] / dt)
        self.idle = 0.0 if math.hypot(*delta) > 0.01 else self.idle + dt
        a = 1 - math.exp(-dt * 18.0)
        self.velocity = tuple(self.velocity[i] + (inst[i] - self.velocity[i]) * a for i in range(2))
        acc = tuple((self.pointer[i] - self.mass[i]) * 260.0 - self.mass_v[i] * 14.0 for i in range(2))
        self.mass_v = tuple(self.mass_v[i] + acc[i] * dt for i in range(2))
        self.mass = tuple(self.mass[i] + self.mass_v[i] * dt for i in range(2))
        off = (self.mass[0] - self.pointer[0], self.mass[1] - self.pointer[1])
        lag = math.hypot(*off)
        if lag > MAX_LAG:
            self.mass = (self.pointer[0] + off[0] * MAX_LAG / lag, self.pointer[1] + off[1] * MAX_LAG / lag)
        target = min(max(math.hypot(*self.velocity) / 1500.0, 0.0), 1.0)
        rate = 8.0 if target > self.energy else 1.2
        self.energy += (target - self.energy) * (1 - math.exp(-dt * rate))
        was = self.press
        self.press += ((1.0 if pressed else 0.0) - self.press) * (1 - math.exp(-dt * 25.0))
        if pressed and was < 0.05:
            self.since_click = 0.0
        if hovering != self.hover:
            self.prev_hover, self.hover, self.hover_t = self.hover, hovering, 0.0
        self.phase += dt * (0.35 + 2.2 * self.energy)
        self.time += dt
        self.since_click += dt
        self.hover_t += dt

    def lag(self):
        return (self.mass[0] - self.pointer[0], self.mass[1] - self.pointer[1])

    def pointer_blend(self):
        now = 1.0 if self.hover else 0.0
        before = 1.0 if self.prev_hover else 0.0
        return before + (now - before) * smoothstep(0, 0.25, self.hover_t)


def simulate():
    m = Motion()
    sub = 4
    dt = 1.0 / (FPS * sub)
    frames = []
    total = int(LOOP * FPS)
    warm = int(SEG * FPS * sub)
    t = -SEG
    for i in range(warm):
        t += dt
        p = pointer_at(t)
        m.step(dt, p, PRESS[0] <= t % SEG <= PRESS[1], in_button(p))
    t = 0.0
    for fi in range(total + 1):
        for _ in range(sub if fi else 0):
            t += dt
            p = pointer_at(t)
            m.step(dt, p, PRESS[0] <= t % SEG <= PRESS[1], in_button(p))
        frames.append(dict(
            t=t, p=m.pointer, v=m.velocity, lag=m.lag(), energy=m.energy, press=m.press,
            phase=m.phase, time=m.time, click=m.since_click, hover=m.pointer_blend(),
        ))
    return frames


def in_button(p):
    x, y, w, h = BUTTON
    return x <= p[0] <= x + w and y <= p[1] <= y + h


class Track:
    def __init__(self, frames, idx):
        self.frames = frames
        self.idx = idx

    def anim(self, attr, fn, fmt=f1, tag="animate", extra=""):
        vals = [fmt(fn(self.frames[i])) for i in self.idx]
        n = len(self.frames) - 1
        kt = [i / n for i in self.idx]
        if self.idx[0] > 0:
            vals = [vals[0]] + vals
            kt = [0.0] + kt
        if self.idx[-1] < n:
            vals = vals + [vals[-1]]
            kt = kt + [1.0]
        return f'<{tag} attributeName="{attr}" {extra}values="{";".join(vals)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" dur="{LOOP}s" repeatCount="indefinite"/>'


def window_opacity(seg, n):
    a, b = seg / n, (seg + 1) / n
    kt, vals = [0.0], ["0"]
    e = 0.012
    if seg == 0:
        kt, vals = [0.0, b - e, b], ["1", "1", "0"]
        kt.append(1.0)
        vals.append("0")
    else:
        kt += [a, a + e, b - e if seg < n - 1 else 1.0]
        vals += ["0", "1", "1"]
        if seg < n - 1:
            kt += [b, 1.0]
            vals += ["0", "0"]
    return f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" dur="{LOOP}s" repeatCount="indefinite"/>'


def hotspot(tr, strength):
    return (
        f'<circle r="2.3" fill="#000" fill-opacity="{0.55 * strength:.2f}">{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}</circle>'
        f'<circle r="1.4" fill="#fff" fill-opacity="{strength:.2f}">{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}</circle>'
    )


def ripple(tr, color):
    def r(f):
        t = f["click"] / 0.6
        return U_SIZE * (0.8 + min(t, 1) * 1.5)

    def op(f):
        t = f["click"] / 0.6
        return 0.0 if t >= 1 else 0.7 * (1 - t)

    def sw(f):
        t = min(f["click"] / 0.6, 1)
        return 2.8 * (1 - t) + 0.3

    return (
        f'<circle fill="none" stroke="{color}">{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}'
        f'{tr.anim("r", r)}{tr.anim("stroke-opacity", op, lambda v: f"{v:.2f}")}{tr.anim("stroke-width", sw)}</circle>'
    )


def jelly(tr):
    def radius(f):
        r = U_SIZE * 0.72
        r *= 1 + 0.03 * math.sin(f["time"] * 2.4)
        r *= 1 + 0.3 * f["hover"]
        r *= 1 - 0.15 * f["press"]
        return r

    def squash(f):
        s = math.hypot(*f["v"])
        return min(max(s / 4000.0, 0), 0.35) if s >= 1 else 0.0

    def ang(f):
        s = math.hypot(*f["v"])
        return math.degrees(math.atan2(f["v"][1], f["v"][0])) if s >= 1 else 0.0

    base = ACCENT
    body = (
        f'<ellipse cx="0" cy="0" fill="{hexc(base)}">'
        f'{tr.anim("rx", lambda f: radius(f) * (1 + squash(f)))}{tr.anim("ry", lambda f: radius(f) / (1 + 0.6 * squash(f)))}'
        f'{tr.anim("transform", lambda f: f["p"], lambda v: f1(v[0]) + " " + f1(v[1]), "animateTransform", 'type="translate" additive="sum" ')}'
        f'{tr.anim("transform", ang, f1, "animateTransform", 'type="rotate" additive="sum" ')}'
        f"</ellipse>"
    )
    tail = (
        f'<circle fill="{hexc(base)}">'
        f'{tr.anim("cx", lambda f: f["p"][0] + f["lag"][0])}{tr.anim("cy", lambda f: f["p"][1] + f["lag"][1])}{tr.anim("r", lambda f: radius(f) * 0.62)}</circle>'
    )
    shade = (
        f'<circle fill="url(#jshade)">'
        f'{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}{tr.anim("r", lambda f: radius(f))}</circle>'
    )
    spec = (
        f'<circle fill="#fff" fill-opacity=".55" filter="url(#spec)">'
        f'{tr.anim("cx", lambda f: f["p"][0] - 0.35 * radius(f))}{tr.anim("cy", lambda f: f["p"][1] - 0.4 * radius(f))}{tr.anim("r", lambda f: radius(f) * 0.3)}</circle>'
    )
    return f'<g filter="url(#goo)">{body}{tail}</g>{shade}{spec}{ripple(tr, hexc(ACCENT))}{hotspot(tr, 1.0)}'


def comet(tr, seed=3):
    hot = mix3(ACCENT, (1, 1, 1), 0.35)
    core_c = mix3(hot, (1, 1, 1), 0.6)

    def radius(f):
        r = U_SIZE * 0.42
        r *= 1 + 0.35 * f["hover"]
        r *= 1 - 0.2 * f["press"]
        return r

    def tail(f):
        s = math.hypot(*f["v"])
        px, py = f["p"]
        if s <= 20:
            return f"M{f1(px)} {f1(py)}Z"
        dx, dy = -f["v"][0] / s, -f["v"][1] / s
        ln = min(s * 0.08, 120.0)
        nx, ny = -dy, dx
        r = radius(f)
        ex, ey = px + dx * ln, py + dy * ln
        return (
            f"M{f1(px + nx * r)} {f1(py + ny * r)}"
            f"Q{f1(px + dx * ln * 0.45 + nx * r * 0.6)} {f1(py + dy * ln * 0.45 + ny * r * 0.6)} {f1(ex + nx * 0.4)} {f1(ey + ny * 0.4)}"
            f"L{f1(ex - nx * 0.4)} {f1(ey - ny * 0.4)}"
            f"Q{f1(px + dx * ln * 0.45 - nx * r * 0.6)} {f1(py + dy * ln * 0.45 - ny * r * 0.6)} {f1(px - nx * r)} {f1(py - ny * r)}Z"
        )

    def gx(f, end):
        s = math.hypot(*f["v"])
        if s <= 20:
            return f["p"][0] + (1 if end else 0)
        return f["p"][0] - f["v"][0] / s * min(s * 0.08, 120.0) * end

    def gy(f, end):
        s = math.hypot(*f["v"])
        if s <= 20:
            return f["p"][1]
        return f["p"][1] - f["v"][1] / s * min(s * 0.08, 120.0) * end

    grad = (
        f'<linearGradient id="ctail" gradientUnits="userSpaceOnUse">'
        f'{tr.anim("x1", lambda f: gx(f, 0))}{tr.anim("y1", lambda f: gy(f, 0))}{tr.anim("x2", lambda f: gx(f, 1))}{tr.anim("y2", lambda f: gy(f, 1))}'
        f'<stop offset="0" stop-color="{hexc(hot)}" stop-opacity=".75"/><stop offset="1" stop-color="{hexc(tuple(c * 0.8 for c in ACCENT))}" stop-opacity="0"/></linearGradient>'
    )
    out = [grad, f'<path fill="url(#ctail)">{tr.anim("d", tail, str)}</path>']
    rnd = random.Random(seed)
    for k in range(9):
        def sp(f, k=k, axis=0):
            s = math.hypot(*f["v"])
            if s <= 20:
                return f["p"][axis]
            bucket = math.floor(f["time"] * 12.0)
            r = random.Random(bucket * 31 + k)
            t = r.random() ** 1.5
            ln = min(s * 0.08, 120.0)
            d = (-f["v"][0] / s, -f["v"][1] / s)
            n = (-d[1], d[0])
            w = radius(f) * (1 - t) * 1.8 * (r.random() * 2 - 1)
            return f["p"][axis] + d[axis] * ln * t + n[axis] * w

        def so(f, k=k):
            s = math.hypot(*f["v"])
            if s <= 120:
                return 0.0
            r = random.Random(math.floor(f["time"] * 12.0) * 31 + k)
            t = r.random() ** 1.5
            return 0.8 * (1 - t) if r.random() > 0.25 else 0.0

        out.append(
            f'<circle r="1.3" fill="#fff">{tr.anim("cx", lambda f, k=k: sp(f, k, 0))}{tr.anim("cy", lambda f, k=k: sp(f, k, 1))}'
            f'{tr.anim("opacity", so, lambda v: f"{v:.2f}")}</circle>'
        )

    def glow(f):
        return 0.45 + 0.25 * math.sin(f["time"] * 3.0)

    out.append(
        f'<circle fill="{hexc(hot)}" filter="url(#halo)">{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}'
        f'{tr.anim("r", lambda f: radius(f) * 1.6)}{tr.anim("opacity", glow, lambda v: f"{v:.2f}")}</circle>'
    )
    out.append(
        f'<circle fill="{hexc(core_c)}">{tr.anim("cx", lambda f: f["p"][0])}{tr.anim("cy", lambda f: f["p"][1])}{tr.anim("r", radius)}</circle>'
    )

    def moon(f, axis):
        a = f["phase"] * 3.0
        return f["p"][axis] + (math.cos(a) if axis == 0 else math.sin(a)) * radius(f) * 2.4

    out.append(
        f'<circle r="1.6" fill="{hexc(ACCENT)}">{tr.anim("cx", lambda f: moon(f, 0))}{tr.anim("cy", lambda f: moon(f, 1))}'
        f'{tr.anim("opacity", lambda f: min(max(f["energy"] * 0.8, 0), 1), lambda v: f"{v:.2f}")}</circle>'
    )
    out.append(ripple(tr, hexc(hot)))
    out.append(hotspot(tr, 0.6))
    return "".join(out)


def orb_hash(a, b):
    h = math.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return h - math.floor(h)


def orb(tr):
    small_orbits, ghosts_large, ghosts_small, particles = 3, 40, 10, 3
    stride = ghosts_large // ghosts_small
    speed = 3.9
    size_mul = 2.4
    tint = mix3(ACCENT, (1, 1, 1), 0.25)

    def frame_px(f):
        fr = 24.0
        fr *= 1 + 0.2 * f["hover"]
        fr *= 1 - 0.14 * f["press"]
        sc = f["click"]
        fr *= 1 + 0.25 * math.exp(-sc * 7.0) * min(1.0, sc * 12.0)
        return fr

    def dots(f):
        S = frame_px(f) * SIZE
        R = S / 2 * 0.82
        rs = (S / 300.0) ** 0.6
        clock = f["time"] * speed
        yaw = clock * 0.12
        tilt = 0.3
        sy, cy, st, ct = math.sin(yaw), math.cos(yaw), math.sin(tilt), math.cos(tilt)
        res = []
        for o in range(small_orbits):
            h1, h2, h3 = orb_hash(o, 1.7), orb_hash(o, 5.2), orb_hash(o, 8.9)
            ro = R * (0.45 + 0.52 * h1)
            th = h1 * 2 * math.pi
            phi = math.acos(2 * h2 - 1)
            nx, ny, nz = math.sin(phi) * math.cos(th), math.cos(phi), math.sin(phi) * math.sin(th)
            ux, uy, uz = -ny, nx, 0.0
            ul = max(1e-6, math.hypot(ux, uy))
            ux, uy = ux / ul, uy / ul
            vx, vy, vz = ny * uz - nz * uy, nz * ux - nx * uz, nx * uy - ny * ux
            osp = (0.25 + 0.55 * h3) * (1 if h3 > 0.5 else -1)

            def at(a):
                x = (ux * math.cos(a) + vx * math.sin(a)) * ro
                y = (uy * math.cos(a) + vy * math.sin(a)) * ro
                z = (uz * math.cos(a) + vz * math.sin(a)) * ro
                x1 = x * cy + z * sy
                z1 = -x * sy + z * cy
                y1 = y * ct - z1 * st
                z2 = y * st + z1 * ct
                return x1, -y1, (z2 / max(ro, 1e-3) + 1) / 2

            for k in range(0, ghosts_large, stride):
                x, y, depth = at(k / ghosts_large * 2 * math.pi)
                res.append((x, y, max(0.9 * size_mul * rs, 0.3 * SIZE), 0.28, 0.5 * (0.4 + 0.6 * depth)))
            for p in range(particles):
                x, y, depth = at(clock * osp + p / particles * 2 * math.pi + h2 * 6.0)
                res.append((x, y, (1.2 * size_mul + 1.6 * size_mul * depth) * rs, 1 - (0.3 - 0.22 * depth), 1.0))
        return res

    n = len(dots(tr.frames[0]))
    per_orbit = ghosts_small + particles
    ghost_fill = hexc(tuple(c * 0.55 for c in tint))
    part_fill = hexc(tint)
    out = []
    for i in range(n):
        fill = ghost_fill if i % per_orbit < ghosts_small else part_fill
        out.append(
            f'<circle fill="{fill}">'
            f'{tr.anim("cx", lambda f, i=i: f["p"][0] + dots(f)[i][0])}{tr.anim("cy", lambda f, i=i: f["p"][1] + dots(f)[i][1])}'
            f'{tr.anim("r", lambda f, i=i: dots(f)[i][2] * 1.25, lambda v: f"{v:.2f}")}'
            f'{tr.anim("fill-opacity", lambda f, i=i: dots(f)[i][4], lambda v: f"{v:.2f}")}'
            f"</circle>"
        )
    return f'<g filter="url(#dotglow)">{"".join(out)}</g>{ripple(tr, hexc(tint))}'


def demo(ox, oy, w, h):
    frames = simulate()
    per = int(SEG * FPS)
    parts = []
    builders = {"jelly": jelly, "comet": comet, "orb": orb}
    for s, name in enumerate(STYLES):
        idx = list(range(s * per, (s + 1) * per + 1))
        tr = Track(frames, idx)
        parts.append(f"<g>{window_opacity(s, len(STYLES))}{builders[name](tr)}</g>")
    bx, by, bw, bh = BUTTON
    defs = (
        f'<defs>'
        f'<filter id="goo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{U_SIZE * 0.22:.1f}" result="b"/>'
        f'<feColorMatrix in="b" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 22 -9"/></filter>'
        f'<radialGradient id="jshade" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>'
        f'<filter id="spec" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3"/></filter>'
        f'<filter id="halo" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="{U_SIZE * 0.45:.1f}"/></filter>'
        f'<filter id="dotglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f"</defs>"
    )
    button = (
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="9" fill="#1c0d0f" stroke="#ff2b3a">'
        f'{Track(frames, list(range(len(frames)))).anim("stroke-opacity", lambda f: 0.25 + 0.6 * f["hover"], lambda v: f"{v:.2f}")}</rect>'
        f'<text x="{bx + bw / 2}" y="{by + bh / 2 + 4.5}" text-anchor="middle" class="m" font-size="12.5" fill="#f6eeee">deploy</text>'
    )
    return defs + f'<g transform="translate({ox} {oy})">{button}{"".join(parts)}</g>'

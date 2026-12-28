"""Seated girl (seen from behind) with a natural, frame-by-frame left-arm motion:
types -> reaches for the iced coffee on the grass -> lifts -> sips -> sets it down -> back to typing.

Layering does the hiding (no fading): her forearm, hand and the cup sit BEHIND her back and head,
her upper arm/shoulder sleeve sits in front. Joint angles are interpolated with easing, the elbow lags
the shoulder slightly, and her upper body leans toward the cup, so the motion reads as human."""
import math

DUR = 20.0          # seconds per loop
N = 161             # samples (every 0.125 s); last sample == first for a seamless loop
L1, L2 = 14.0, 11.0  # upper arm, forearm (to palm centre)
SHOULDER = (-11.0, -27.0)
CUP_AT = (-23.5, -6.5)   # palm/grip point when the cup stands on the grass
LAG = 0.22               # elbow follows the shoulder by this many seconds


def rot_pt(p, deg, c=(0.0, 0.0)):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def ik(shoulder, target, side="in", l1=L1, l2=L2):
    """Absolute angles (deg) of upper arm and forearm reaching target.
    side='in'  -> elbow stays close to her body; side='out' -> elbow lifts out to her left."""
    dx, dy = target[0] - shoulder[0], target[1] - shoulder[1]
    d = max(abs(l1 - l2) + 1e-6, min(math.hypot(dx, dy), l1 + l2 - 1e-6))
    th = math.degrees(math.atan2(dy, dx))
    al = math.degrees(math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))))
    cands = []
    for a1 in (th + al, th - al):
        ex = shoulder[0] + l1 * math.cos(math.radians(a1))
        cands.append((ex, a1))
    a1 = min(cands)[1] if side == "out" else max(cands)[1]
    ex, ey = shoulder[0] + l1 * math.cos(math.radians(a1)), shoulder[1] + l1 * math.sin(math.radians(a1))
    a2 = math.degrees(math.atan2(target[1] - ey, target[0] - ex))
    return a1, a2


def unwrap(prev, ang):
    while ang - prev > 180:
        ang -= 360
    while ang - prev < -180:
        ang += 360
    return ang


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)   # smootherstep


# ---- key poses --------------------------------------------------------------------------------------
# (time s, kind, hand target or angles, lean deg, head tilt deg, shoulder lift, cup tilt deg, wrist deg)
# (time s, elbow side / "W", hand target, lean, head tilt, shoulder lift, cup tilt, wrist, [upper len, forearm len])
# For the sip the elbow stays down by her side and the forearm folds straight up to her face; the arm is drawn
# shorter there because it points towards her face (away from us), so it never swings round over the top.
POSES = [
    (0.0,  "W", None,            1.0,  3,  0.0,  0, 0),
    (8.0,  "W", None,            1.0,  3,  0.0,  0, 0),
    (9.6,  "in~", (-24.6, -11.8), -3.0,  1, -0.3,  0, 18),   # reach out, hand hovering over the cup
    (10.3, "in", CUP_AT,         -3.5,  0,  0.0,  0, 4),    # hand closes round the cup
    (10.7, "in", CUP_AT,         -3.5,  0,  0.0,  0, 0),
    (12.0, "in~", (-24.0, -19.5), -2.0, -2, -0.3,  0, -8),   # lifting along her side, elbow close to her
    (13.3, "out", (-12.8, -31.2), -1.0, -8, -0.6, 14, 0, 9.8, 12.7),   # forearm folded up, straw at her lips
    (15.1, "out", (-12.8, -31.2), -1.0, -8, -0.6, 14, 0, 9.8, 12.7),
    (16.3, "in~", (-24.0, -19.5), -2.0, -2, -0.3,  0, -8),
    (17.4, "in", CUP_AT,         -3.5,  0,  0.0,  0, 0),    # cup back on the grass
    (17.8, "in", CUP_AT,         -3.5,  0,  0.0,  0, 6),    # let go
    (18.6, "in~", (-23.8, -11.6), -2.5,  1, -0.2,  0, 18),   # hand lifts off the cup
    (19.6, "W", None,            1.0,  3,  0.0,  0, 0),     # back to the laptop (hand slides behind her)
    (20.0, "W", None,            1.0,  3,  0.0,  0, 0),
]
IN_HAND = (10.5, 17.6)

# The mug is held by its handle. On the grass the handle faces her, so the mug body sits to the left of
# her hand. As she lifts it she turns the mug so its body ends up in front of her face (hidden by her
# head) while she sips, then turns it back on the way down. BODY_DX is where the body sits relative to
# her hand; the handle is redrawn every frame between the body and her hand.
BODY_DX = 5.6
TURN = ((10.8, 13.0, -1, 1), (15.3, 17.3, 1, -1))   # (start, end, from side, to side)


def body_side(t):
    for t0, t1, a, b in TURN:
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * u * (u * (u * 6 - 15) + 10)
            return a + (b - a) * u
    return 1 if TURN[0][1] < t < TURN[1][0] else -1


def handle_d(dx):
    """The handle as a loop from the mug's edge out past her grip point (0,0)."""
    if abs(dx) < 4.1:                      # handle turned toward us: her hand covers it
        return "M0,-.4 C0,-.4 0,.4 0,.4"
    s = 1 if dx < 0 else -1
    e, o = dx + 3.9 * s, 1.0 * s
    return f"M{e:.2f},-2.4 C{o + .6 * s:.2f},-2.6 {o + .6 * s:.2f},3.4 {e:.2f},3.2"   # cup swaps from grass to hand (and back) while her hand is holding it still


def pose_angles():
    out, prev1, prev2 = [], 96.0, -20.0
    for pose in POSES:
        t, kind, tgt, lean, head, lift, tilt, wrist = pose[:8]
        l1, l2 = (pose[8], pose[9]) if len(pose) > 8 else (L1, L2)
        s = rot_pt(SHOULDER, lean)
        s = (s[0], s[1] + lift)
        if kind == "W":
            a1, a2 = 96.0 + lean, -20.0 + lean
        else:
            a1, a2 = ik(s, tgt, kind.rstrip("~"), l1, l2)
        a1 = unwrap(prev1, a1)
        if kind != "W":
            # keep the forearm on the 'downward' side of the circle: it swings out past her hip (not over her back)
            a2 = a2 % 360
            if a2 < 90:
                a2 += 360
        prev1, prev2 = a1, a2
        out.append(dict(t=t, a1=a1, a2=a2, lean=lean, head=head, lift=lift, tilt=tilt, wrist=wrist, l1=l1, l2=l2,
                        pass_=kind.endswith("~")))
    return out


KP = pose_angles()


def sample(t, key, lag=0.0):
    """Value of a channel at time t. Each movement (between two still moments) is one smooth stroke:
    a single ease over the whole stroke and a smooth curve through the in-between waypoints, so the arm
    only slows to a stop where she actually pauses (typing, gripping the cup, sipping)."""
    t = (t - lag) % DUR
    i = next((k for k in range(len(KP) - 1) if KP[k]["t"] <= t <= KP[k + 1]["t"]), len(KP) - 2)
    a = i
    while a > 0 and KP[a]["pass_"]:
        a -= 1
    b = i + 1
    while b < len(KP) - 1 and KP[b]["pass_"]:
        b += 1
    ts = [KP[k]["t"] for k in range(a, b + 1)]
    vs = [KP[k][key] for k in range(a, b + 1)]
    span = ts[-1] - ts[0]
    if span <= 0:
        return vs[-1]
    tau = ts[0] + ease((t - ts[0]) / span) * span
    j = next((k for k in range(len(ts) - 1) if ts[k] <= tau <= ts[k + 1]), len(ts) - 2)

    def slope(k):
        if k == 0:
            return (vs[1] - vs[0]) / (ts[1] - ts[0])
        if k == len(ts) - 1:
            return (vs[-1] - vs[-2]) / (ts[-1] - ts[-2])
        return 0.5 * ((vs[k + 1] - vs[k]) / (ts[k + 1] - ts[k]) + (vs[k] - vs[k - 1]) / (ts[k] - ts[k - 1]))

    h = ts[j + 1] - ts[j]
    u = (tau - ts[j]) / h
    h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
    return h00 * vs[j] + h10 * h * slope(j) + h01 * vs[j + 1] + h11 * h * slope(j + 1)


def state(t):
    lean, lift = sample(t, "lean"), sample(t, "lift")
    s = rot_pt(SHOULDER, lean)
    s = (s[0], s[1] + lift)
    a1 = sample(t, "a1")
    a2 = sample(t, "a2", LAG)          # elbow/forearm follows a beat later
    l1, l2 = sample(t, "l1"), sample(t, "l2", LAG)
    e = (s[0] + l1 * math.cos(math.radians(a1)), s[1] + l1 * math.sin(math.radians(a1)))
    h = (e[0] + l2 * math.cos(math.radians(a2)), e[1] + l2 * math.sin(math.radians(a2)))
    return dict(s=s, e=e, h=h, a1=a1, a2=a2, lean=lean, head=sample(t, "head"),
                tilt=sample(t, "tilt"), wrist=sample(t, "wrist", LAG * 1.6))


def f2(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def sleeve(p0, p1, w0, w1, bulge=1.06, back=1.2):
    """Soft tapered limb from p0 to p1 with rounded ends (same command layout every time so it can morph)."""
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    nx, ny = -uy, ux
    a0 = (p0[0] - ux * back, p0[1] - uy * back)

    def at(f, side, w):
        cx, cy = a0[0] + (p1[0] - a0[0]) * f, a0[1] + (p1[1] - a0[1]) * f
        return (cx + nx * side * w / 2, cy + ny * side * w / 2)

    wm = (w0 + (w1 - w0) * .35) * bulge
    A, B = at(0, 1, w0), at(1, 1, w1)
    C1, C2 = at(.35, 1, wm), at(.75, 1, (w0 + w1) / 2)
    D, E = at(1, -1, w1), at(0, -1, w0)
    D1, D2 = at(.75, -1, (w0 + w1) / 2), at(.35, -1, wm)
    p = lambda q: f"{f2(q[0])},{f2(q[1])}"
    return (f"M{p(A)} C{p(C1)} {p(C2)} {p(B)} A{f2(w1/2)},{f2(w1/2)} 0 0 0 {p(D)} "
            f"C{p(D1)} {p(D2)} {p(E)} A{f2(w0/2)},{f2(w0/2)} 0 0 0 {p(A)} Z")


def crease(e, u_ang):
    a = math.radians(u_ang)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    p0 = (e[0] - ux * 4.2 + nx * 1.1, e[1] - uy * 4.2 + ny * 1.1)
    c = (e[0] - ux * 2.4 + nx * .1, e[1] - uy * 2.4 + ny * .1)
    p1 = (e[0] - ux * 3.6 - nx * 1.3, e[1] - uy * 3.6 - ny * 1.3)
    return f"M{f2(p0[0])},{f2(p0[1])} Q{f2(c[0])},{f2(c[1])} {f2(p1[0])},{f2(p1[1])}"


def build(begin_unused=None, outfit=None, sip_tilt=14):
    col = outfit or dict(upper="#CC8E92", ucrease="#B4767B", fore="#D29599", cuff="#E6B3B6")
    times = [DUR * i / (N - 1) for i in range(N)]
    states = [state(t) for t in times]
    states[-1] = states[0]
    kt = ";".join(f2(i / (N - 1)) for i in range(N))

    def anim(attr, vals, extra=""):
        return f'<animate attributeName="{attr}" values="{";".join(vals)}" keyTimes="{kt}" dur="{DUR:g}s" repeatCount="indefinite"{extra}/>'

    def anim_t(kind, vals):
        return (f'<animateTransform attributeName="transform" type="{kind}" values="{";".join(vals)}" keyTimes="{kt}" '
                f'dur="{DUR:g}s" repeatCount="indefinite"/>')

    upper_d = [sleeve(st["s"], st["e"], 5.3, 4.5, back=.8) for st in states]
    fore_d = [sleeve(st["e"], st["h"], 4.5, 3.3, bulge=1.08, back=.6) for st in states]
    crease_d = [crease(st["e"], st["a1"]) for st in states]
    hand_pos = [f"{f2(st['h'][0])} {f2(st['h'][1])}" for st in states]
    hand_rot = [f2(st["a2"] + st["wrist"]) for st in states]
    cuff_rot = [f2(st["a2"]) for st in states]
    cup_rot = [f2(st["tilt"] * sip_tilt / 14.0) for st in states]
    sides = [body_side(t) for t in times]
    sides[-1] = sides[0]
    body_pos = [f"{f2(BODY_DX * sd)} 0" for sd in sides]
    handle_ds = [handle_d(BODY_DX * sd) for sd in sides]
    lean = [f"{f2(st['lean'])} 0 0" for st in states]
    head = [f"{f2(st['head'])} 0 -34" for st in states]

    t_on, t_off = IN_HAND[0] / DUR, IN_HAND[1] / DUR
    in_hand = f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{f2(t_on)};{f2(t_off)};1" dur="{DUR:g}s" repeatCount="indefinite" calcMode="discrete"/>'
    on_grass = f'<animate attributeName="opacity" values="1;0;1;1" keyTimes="0;{f2(t_on)};{f2(t_off)};1" dur="{DUR:g}s" repeatCount="indefinite" calcMode="discrete"/>'

    return dict(
        upper=(f'<path d="{upper_d[0]}" fill="{col["upper"]}">{anim("d", upper_d)}</path>'
               f'<path d="{crease_d[0]}" stroke="{col["ucrease"]}" stroke-width=".7" fill="none" stroke-linecap="round" opacity=".8">{anim("d", crease_d)}</path>'),
        fore=f'<path d="{fore_d[0]}" fill="{col["fore"]}">{anim("d", fore_d)}</path>',
        cuff=(f'<g>{anim_t("translate", hand_pos)}<g>{anim_t("rotate", cuff_rot)}'
              f'<rect x="-3.6" y="-1.8" width="1.6" height="3.6" rx=".7" fill="{col["cuff"]}"/></g></g>'),
        hand=(f'<g>{anim_t("translate", hand_pos)}<g>{anim_t("rotate", hand_rot)}'
              '<ellipse cx=".3" cy="0" rx="2.5" ry="1.95" fill="#E5B08F"/>'
              '<ellipse cx="-.3" cy="-1.55" rx="1.3" ry=".75" fill="#DFA684" transform="rotate(-25 -.3 -1.55)"/>'
              '<path d="M1.6,-1.3 Q2.6,0 1.6,1.3" stroke="#D49C7C" stroke-width=".45" fill="none"/></g></g>'),
        cup_in_hand=lambda d: (f'<g opacity="0">{in_hand}<g>{anim_t("translate", hand_pos)}<g>{anim_t("rotate", cup_rot)}'
                               f'<path d="{handle_ds[0]}" stroke="{d["handle"]}" stroke-width="{d["hw"]}" fill="none" stroke-linecap="round">{anim("d", handle_ds)}</path>'
                               f'<g>{anim_t("translate", body_pos)}{d["body"]}</g></g></g></g>'),
        cup_on_grass=lambda d: (f'<g opacity="1">{on_grass}<ellipse cx="{CUP_AT[0] - BODY_DX}" cy="0.4" rx="4.4" ry="1.1" fill="#2F5236" opacity=".35"/>'
                                f'<g transform="translate({CUP_AT[0]},{CUP_AT[1]})">'
                                f'<path d="{handle_d(-BODY_DX)}" stroke="{d["handle"]}" stroke-width="{d["hw"]}" fill="none" stroke-linecap="round"/>'
                                f'<g transform="translate({-BODY_DX},0)">{d["body"]}</g></g></g>'),
        lean=lambda: anim_t("rotate", lean),
        head=lambda: anim_t("rotate", head),
    )

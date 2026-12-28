"""'A day on the hill': header + footer that cycle morning -> night, plus section banners, dressed for the season.
Original artwork for Ramneek's GitHub profile.
Usage: build_day.py [OUTDIR] [MONTH]   (MONTH 1-12; defaults to the current month, or $SEASON_MONTH)"""
import datetime, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seasons as SE

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
MONTH = int(sys.argv[2]) if len(sys.argv) > 2 else int(os.environ.get("SEASON_MONTH") or datetime.date.today().month)
S = SE.config(MONTH)
SEASON = S["season"]
HILL = S["hills"]
TMAP = SE.tmap_factory(S["sunset"])
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(HERE, "fonts") if os.path.isdir(os.path.join(HERE, "fonts")) else "/home/claude/fonts"
B64 = {k: open(f"{FONTS}/{k}.b64").read() for k in ("corm600", "corm500i", "mont500")}
FONTFACE = ("@font-face { font-family: 'Corm'; font-weight: 600; font-display: swap; src: url(data:font/woff2;base64,%s) format('woff2'); }"
            "@font-face { font-family: 'CormI'; font-style: italic; font-weight: 500; font-display: swap; src: url(data:font/woff2;base64,%s) format('woff2'); }"
            "@font-face { font-family: 'Mont'; font-weight: 500; font-display: swap; src: url(data:font/woff2;base64,%s) format('woff2'); }"
            % (B64["corm600"], B64["corm500i"], B64["mont500"]))
SPARK = "M0,-10 C1.2,-2 2,-1.2 10,0 C2,1.2 1.2,2 0,10 C-1.2,2 -2,1.2 -10,0 C-2,-1.2 -1.2,-2 0,-10Z"

DUR = "40s"
# phases:   dawn  morning midday golden dusk  night night  dawn
KT = ";".join(f"{TMAP(x):.3f}" for x in (0, .1, .28, .5, .62, .72, .9, 1))

BASE_CSS = """
  .tw { animation: tw 4s ease-in-out infinite; }
  @keyframes tw { 0%,100% { opacity: .25; } 50% { opacity: 1; } }
  .drift { animation: drift 46s ease-in-out infinite alternate; }
  @keyframes drift { from { transform: translateX(0); } to { transform: translateX(34px); } }
  .drift2 { animation: drift 60s ease-in-out infinite alternate-reverse; }
  .sway { animation: sway 6s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom center; }
  @keyframes sway { 0%,100% { transform: rotate(-3deg); } 50% { transform: rotate(3deg); } }
  .fly { animation: fly 7s ease-in-out infinite; }
  @keyframes fly { 0%,100% { transform: translate(0,0); opacity: 0; } 20% { opacity: 1; } 50% { transform: translate(10px,-16px); opacity: .9; } 80% { opacity: .2; } }
  .glyph { animation: glyph 10s linear infinite; opacity: 0; }
  @keyframes glyph { 0% { transform: translate(0,0); opacity: 0; } 8% { opacity: .95; }
                     33% { transform: translate(9px,-50px); } 66% { transform: translate(-7px,-100px); opacity: .75; }
                     100% { transform: translate(5px,-150px); opacity: 0; } }
  .glow { animation: glowp 3.5s ease-in-out infinite; }
  @keyframes glowp { 0%,100% { opacity: .75; } 50% { opacity: 1; } }
  .shoot { animation: shoot 9s ease-in infinite; opacity: 0; }
  @keyframes shoot { 0% { transform: translateX(0); opacity: 0; } 2% { opacity: 1; } 11% { transform: translateX(260px); opacity: 0; } 100% { transform: translateX(260px); opacity: 0; } }
  .flap { animation: flap .5s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: center; }
  @keyframes flap { from { transform: scaleY(1); } to { transform: scaleY(.45); } }
  .steam { animation: steam 3s ease-out infinite; opacity: 0; }
  @keyframes steam { 0% { transform: translateY(0); opacity: 0; } 25% { opacity: .7; } 100% { transform: translateY(-9px); opacity: 0; } }
  .rise { animation: rise 2s ease-out both; }
  @keyframes rise { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  .code { font: 500 11px 'Mont', 'Montserrat', monospace; }
  .phys { font: italic 500 15px 'CormI', Georgia, 'Times New Roman', serif; }
"""


BASE_CSS += SE.CSS


def kt_of(*xs):
    """Key times of the original cycle, moved to this month's day length."""
    return ";".join(f"{TMAP(x):.3f}" for x in xs)


def anim(attr, values, begin, kt=KT, extra=""):
    return (f'<animate attributeName="{attr}" values="{";".join(values)}" keyTimes="{kt}" dur="{DUR}" '
            f'begin="{begin}" repeatCount="indefinite" calcMode="linear"{extra}/>')


def phase_opacity(vals, begin):
    return anim("opacity", [str(v) for v in vals], begin)


# --------------------------------------------------------------------------- palettes
SKY = {  # 6 stops at offsets 0,.3,.5,.63,.72,1  for each of the 8 phase keyframes
    "dawn":    ["#6F86B8", "#A9B8D8", "#D9C6D6", "#F2D2C8", "#F9DDC6", "#FCEBD2"],
    "morning": ["#7FB0E0", "#A8CCEE", "#C9E0F3", "#E2EEF5", "#EEF2EA", "#F5F1E0"],
    "midday":  ["#4F93D6", "#79B2E6", "#A3CCEF", "#C6E1F4", "#DDEDF5", "#EAF3F2"],
    "golden":  ["#1F2D52", "#34507F", "#7C98C4", "#E9C2AE", "#F6CFA0", "#F8E2B2"],
    "dusk":    ["#17223F", "#2A3D68", "#566A9A", "#A88BA0", "#C99486", "#D9A98C"],
    "night":   ["#0E162E", "#182446", "#253762", "#334872", "#3E537C", "#4A5E86"],
}
ORDER = ["dawn", "morning", "midday", "golden", "dusk", "night", "night", "dawn"]
OFFS = [0, .3, .5, .63, .72, 1]
CLOUD = {
    "dawn":    ["#E7D7E2", "#F6D8D2", "#F9D3BC", "#FCDDB8"],
    "morning": ["#FFFFFF", "#F7F9FC", "#E9EFF6", "#DCE4EE"],
    "midday":  ["#FFFFFF", "#FAFCFF", "#EEF3F9", "#E0E8F1"],
    "golden":  ["#C5CDE3", "#F1CFC6", "#FAC8A8", "#FFDCA4"],
    "dusk":    ["#8E93B5", "#B7909F", "#C98F86", "#D69C7E"],
    "night":   ["#46577C", "#3A4A6C", "#30405F", "#283652"],
}
RIM = {"dawn": "#FFE7CF", "morning": "#FFFFFF", "midday": "#FFFFFF", "golden": "#FFE2B0", "dusk": "#E8B49A", "night": "#5A6D94"}
HAZE = {"dawn": "#FFE4D0", "morning": "#FFFFFF", "midday": "#FFFFFF", "golden": "#FFE9C6", "dusk": "#D9A99A", "night": "#3A4C70"}
SUNC = {"dawn": "#FFE0B0", "morning": "#FFF6D8", "midday": "#FFFCEE", "golden": "#FFF3CF", "dusk": "#FFD49A", "night": "#FFD49A"}


def sky_gradient(gid, begin):
    stops = ""
    for i, off in enumerate(OFFS):
        vals = [SKY[p][i] for p in ORDER]
        stops += f'<stop offset="{off}" stop-color="{vals[0]}">{anim("stop-color", vals, begin)}</stop>'
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'


def cloud_gradient(begin):
    stops = ""
    for i, off in enumerate([0, .45, .8, 1]):
        vals = [CLOUD[p][i] for p in ORDER]
        stops += f'<stop offset="{off}" stop-color="{vals[0]}">{anim("stop-color", vals, begin)}</stop>'
    return f'<linearGradient id="cloudShade" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'


def common_defs(begin, W, H):
    haze_vals = [HAZE[p] for p in ORDER]
    return f'''
  {cloud_gradient(begin)}
  <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9C6" stop-opacity="0"/>
    <stop offset=".6" stop-color="{haze_vals[0]}" stop-opacity=".35">{anim("stop-color", haze_vals, begin)}</stop>
    <stop offset="1" stop-color="#FFE9C6" stop-opacity="0"/></linearGradient>
  <linearGradient id="hillFar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HILL['far'][0]}"/><stop offset="1" stop-color="{HILL['far'][1]}"/></linearGradient>
  <linearGradient id="hillMid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HILL['mid'][0]}"/><stop offset="1" stop-color="{HILL['mid'][1]}"/></linearGradient>
  <linearGradient id="hillNear" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HILL['near'][0]}"/><stop offset="1" stop-color="{HILL['near'][1]}"/></linearGradient>
  <radialGradient id="screenGlow"><stop offset="0" stop-color="#D8F6FF" stop-opacity=".85"/><stop offset="1" stop-color="#D8F6FF" stop-opacity="0"/></radialGradient>
  <radialGradient id="windowGlow"><stop offset="0" stop-color="#FFD98A" stop-opacity=".7"/><stop offset="1" stop-color="#FFD98A" stop-opacity="0"/></radialGradient>
  <radialGradient id="sunGlow"><stop offset="0" stop-color="#FFF4CF" stop-opacity=".75"/><stop offset=".4" stop-color="#FFE7B0" stop-opacity=".35"/><stop offset="1" stop-color="#FFE7B0" stop-opacity="0"/></radialGradient>
  <radialGradient id="moonGlow"><stop offset="0" stop-color="#FFF3D6" stop-opacity=".5"/><stop offset="1" stop-color="#FFF3D6" stop-opacity="0"/></radialGradient>
  <linearGradient id="tail" x1="0" x2="1"><stop offset="0" stop-color="#FFF6E0" stop-opacity="0"/><stop offset="1" stop-color="#FFF6E0"/></linearGradient>
  <filter id="painted" x="-10%" y="-20%" width="120%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="12"/><feGaussianBlur stdDeviation=".7"/></filter>
  <filter id="brush" x="-5%" y="-10%" width="110%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="2" seed="8" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter>
  <filter id="blur3"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="blur6"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="2"/>
    <feColorMatrix values="0 0 0 0 .35  0 0 0 0 .28  0 0 0 0 .2  0 0 0 .09 0"/></filter>
  <filter id="nightText" x="-10%" y="-40%" width="120%" height="180%">
    <feDropShadow dx="0" dy="0" stdDeviation="1.6" flood-color="#14203D" flood-opacity=".7"/>
    <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#14203D" flood-opacity=".5"/>
    <feDropShadow dx="0" dy="0" stdDeviation="9" flood-color="#FFD9A0" flood-opacity=".3"/></filter>
  <filter id="dayText" x="-10%" y="-40%" width="120%" height="180%">
    <feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#FFFFFF" flood-opacity=".75"/></filter>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>'''


# --------------------------------------------------------------------------- scene pieces
def stars(n, ymax, rnd, x0=10, x1=990):
    out = ""
    for _ in range(n):
        y = rnd.uniform(8, ymax)
        op = max(0.15, 1 - y / (ymax + 15))
        out += (f'<circle class="tw" cx="{rnd.uniform(x0, x1):.0f}" cy="{y:.0f}" r="{rnd.choice([.7, .9, 1.1, 1.4])}" fill="#FFF6E0" '
                f'opacity="{op:.2f}" style="animation-delay:{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(3, 6):.1f}s"/>')
    return out


def cloud(x, y, s, cls, begin, delay=0, n=13, w=230, seed=0):
    rnd = random.Random(seed)
    puffs = []
    for i in range(n):
        t = i / (n - 1)
        bulge = math.sin(t * math.pi)
        r = 16 + 30 * bulge + rnd.uniform(-5, 6)
        puffs.append((-20 + t * w + rnd.uniform(-8, 8), -r * 0.55 - 18 * bulge + rnd.uniform(-6, 4), r))
    tops = [(px + rnd.uniform(-6, 6), py - r * .45, r * .55) for px, py, r in puffs[2:-2:2]]
    body = "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}"/>' for px, py, r in puffs + tops)
    base = f'<rect x="-30" y="-14" width="{w+20}" height="26" rx="13"/>'
    rim = "".join(f'<circle cx="{px:.1f}" cy="{py+r*.35:.1f}" r="{r*.7:.1f}"/>' for px, py, r in puffs[1:-1:2])
    rim_vals = [RIM[p] for p in ORDER]
    return (f'<g class="{cls}" style="animation-delay:{delay}s"><g transform="translate({x},{y}) scale({s})">'
            f'<g fill="#9FAACB" opacity=".45" transform="translate(4,6)" filter="url(#painted)">{body}{base}</g>'
            f'<g fill="url(#cloudShade)" filter="url(#painted)">{body}{base}</g>'
            f'<g fill="{rim_vals[0]}" opacity=".55" filter="url(#painted)">{anim("fill", rim_vals, begin)}{rim}</g></g></g>')


def grass_blades(n, y1, colours, rnd, hmin=9, hmax=26):
    out = ""
    for _ in range(n):
        x = rnd.uniform(0, 1000)
        h = rnd.uniform(hmin, hmax)
        lean = rnd.uniform(-5, 5)
        out += (f'<path d="M{x:.1f},{y1} q{lean*.4:.1f},{-h*.55:.1f} {lean:.1f},{-h:.1f}" stroke="{rnd.choice(colours)}" '
                f'stroke-width="1.3" fill="none" stroke-linecap="round"/>')
    return out


def wildflowers(n, y0, y1, rnd):
    out = ""
    cols = [("#FFF8EC", "#F8C74A"), ("#F6B6C3", "#FCE7A8"), ("#F8D66D", "#E9A23B"), ("#F9C9B6", "#FFF3D6")]
    for _ in range(n):
        x, y = rnd.uniform(10, 990), rnd.uniform(y0, y1)
        petal, centre = rnd.choice(cols)
        r = rnd.uniform(1.8, 3.0)
        out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s">'
                f'<path d="M{x:.1f},{y+12:.1f} L{x:.1f},{y:.1f}" stroke="#4E7F55" stroke-width=".9"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{petal}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.4:.1f}" fill="{centre}"/></g>')
    return out


def fireflies(n, y0, y1, rnd, begin):
    flies = "".join(
        f'<g transform="translate({rnd.uniform(20, 980):.0f},{rnd.uniform(y0, y1):.0f})"><g class="fly" style="animation-delay:{rnd.uniform(0, 7):.1f}s;animation-duration:{rnd.uniform(5, 9):.1f}s">'
        f'<circle r="5" fill="#FFF2A8" opacity=".4" filter="url(#blur3)"/><circle r="1.6" fill="#FFF7C8"/></g></g>' for _ in range(n))
    return f'<g opacity="0">{phase_opacity([0, 0, 0, .25, .8, 1, 1, 0], begin)}{flies}</g>'


def observatory(x, y, s, begin):
    return f'''
  <g transform="translate({x},{y}) scale({s})">
    <g opacity=".3">{phase_opacity([.25, 0, 0, .45, .9, 1, 1, .25], begin)}<ellipse cx="0" cy="-8" rx="40" ry="26" fill="url(#windowGlow)"/></g>
    <rect x="-17" y="-20" width="34" height="20" fill="#E9E2D5"/><rect x="5" y="-20" width="12" height="20" fill="#CFC5B4"/>
    <path d="M-19,-20 A19,19 0 0,1 19,-20 Z" fill="#C9705A"/><path d="M4,-38.4 A19,19 0 0,1 19,-20 L6,-20 Z" fill="#A9563F"/>
    <path d="M-2,-38 L4,-38.6 L6,-20 L-1,-20 Z" fill="#33405A"/>
    <line x1="1" y1="-30" x2="13" y2="-47" stroke="#8C93A3" stroke-width="3.4" stroke-linecap="round"/>
    <rect x="-9" y="-15" width="8" height="9" rx="1" fill="#C9C1B0"/>
    <rect x="-9" y="-15" width="8" height="9" rx="1" fill="#FFD47E" opacity="0">{phase_opacity([.3, 0, 0, .6, 1, 1, 1, .3], begin)}</rect>
    <rect x="-1" y="-9" width="6" height="9" fill="#9C8B74"/>
  </g>'''


def tree(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-2" y="-16" width="4" height="16" fill="#5C4535"/>'
            f'<circle cx="0" cy="-26" r="14" fill="#4E7E58"/><circle cx="-10" cy="-20" r="10" fill="#4A7753"/><circle cx="10" cy="-21" r="10" fill="#557F5C"/>'
            f'<path d="M-12,-32 A14,14 0 0,1 10,-37" stroke="#F6D08A" stroke-width="2" fill="none" opacity=".45"/></g>')


def sun(path_pts, begin, r=22):
    """Sun travelling along path_pts [(t,(x,y)),...] over the 40s loop."""
    kt = ";".join(f"{t:.3f}" for t, _ in path_pts)
    vals = ";".join(f"{x:.1f} {y:.1f}" for _, (x, y) in path_pts)
    sun_vals = [SUNC[p] for p in ORDER]
    return (f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" dur="{DUR}" begin="{begin}" repeatCount="indefinite"/>'
            f'<circle r="{r*2.5}" fill="url(#sunGlow)"/><circle r="{r*1.5:.0f}" fill="#FFF3CF" opacity=".45" filter="url(#blur6)"/>'
            f'<circle r="{r}" fill="{sun_vals[0]}" filter="url(#blur3)">{anim("fill", sun_vals, begin)}</circle></g>')


def sun_arc(x0, x1, y_horizon, height, ymax_hidden):
    def at(u):
        return (x0 + (x1 - x0) * u, y_horizon - height * math.sin(math.pi * u))
    ctrl = [(TMAP(t), u) for t, u in [(0, 0), (.1, .2), (.28, .5), (.5, .93), (.56, 1.0)]]
    pts = []
    for i in range(len(ctrl) - 1):
        (t0, u0), (t1, u1) = ctrl[i], ctrl[i + 1]
        steps = 6
        for k in range(steps):
            f = k / steps
            pts.append((t0 + (t1 - t0) * f, at(u0 + (u1 - u0) * f)))
    pts.append((TMAP(.56), at(1.0)))
    pts += [(TMAP(.62), (x1 + 50, ymax_hidden)), (TMAP(.95), (x0 - 30, ymax_hidden)), (1.0, at(0))]
    return pts


def moon(begin, kt_pts, r=24):
    kt = ";".join(f"{TMAP(t):.3f}" for t, _ in kt_pts)
    harvest = MONTH == 9                       # September: big, warm-orange harvest moon
    face, crater = ("#FFD9A6", "#F2C089") if harvest else ("#FFF3D6", "#EFE2C2")
    r = r * 1.25 if harvest else r
    vals = ";".join(f"{x:.1f} {y:.1f}" for _, (x, y) in kt_pts)
    op = anim("opacity", ["0", "0", "1", "1", "0", "0"], begin, kt=kt_of(0, .6, .66, .94, .985, 1))
    return (f'<g opacity="0">{op}<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" dur="{DUR}" begin="{begin}" repeatCount="indefinite"/>'
            f'<circle r="{r*3}" fill="url(#moonGlow)"/>' + (f'<circle r="{r*2}" fill="#FFB866" opacity=".18" filter="url(#blur6)"/>' if harvest else "") +
            f'<circle r="{r}" fill="{face}"/>'
            f'<circle cx="{-r*.3:.1f}" cy="{-r*.25:.1f}" r="{r*.2:.1f}" fill="{crater}" opacity=".7"/><circle cx="{r*.3:.1f}" cy="{r*.3:.1f}" r="{r*.14:.1f}" fill="{crater}" opacity=".6"/>'
            f'<circle cx="{r*.35:.1f}" cy="{-r*.35:.1f}" r="{r*.1:.1f}" fill="{crater}" opacity=".6"/></g>')


def birds(begin, y=70):
    flock = "".join(f'<g transform="translate({dx},{dy})"><path class="flap" d="M0,0 q4,-4 8,0 q4,-4 8,0" stroke="#3B4660" stroke-width="1.3" fill="none" '
                    f'stroke-linecap="round" style="animation-delay:{d}s"/></g>' for dx, dy, d in [(0, 0, 0), (18, 8, .2), (36, 2, .35), (-16, 10, .1)])
    move = (f'<animateTransform attributeName="transform" type="translate" values="-80 {y};-80 {y};1080 {y-40};1080 {y-40}" keyTimes="{kt_of(0, .04, .32, 1)}" '
            f'dur="{DUR}" begin="{begin}" repeatCount="indefinite"/>')
    op = anim("opacity", ["0", "1", "1", "0", "0"], begin, kt=kt_of(0, .06, .28, .32, 1))
    return f'<g opacity="0">{op}<g>{move}{flock}</g></g>'


def star_drift(begin, dist=60):
    """The night sky creeps slowly left -> right (east -> west); it resets during the day while the stars are invisible."""
    return (f'<animateTransform attributeName="transform" type="translate" values="{dist-5} 0;{dist} 0;-5 0;-5 0;{dist-5} 0" '
            f'keyTimes="{kt_of(0, .1, .13, .48, 1)}" dur="{DUR}" begin="{begin}" repeatCount="indefinite"/>')


def light_overlays(W, H, begin):
    night = f'<rect width="{W}" height="{H}" fill="#0B1730" opacity="0">{phase_opacity([.12, 0, 0, .05, .32, .62, .62, .12], begin)}</rect>'
    warm = f'<rect width="{W}" height="{H}" fill="#FFB070" opacity="0">{phase_opacity([.07, 0, 0, .08, .06, 0, 0, .07], begin)}</rect>'
    return warm + night


def day_night_text(x, y, text, cls, begin, day_fill="#22325A", night_fill="#FFF4E2", anchor="middle"):
    kt = kt_of(0, .36, .41, .93, .97, 1)
    day = anim("opacity", ["1", "1", "0", "0", "1", "1"], begin, kt=kt)
    night = anim("opacity", ["0", "0", "1", "1", "0", "0"], begin, kt=kt)
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" fill="{day_fill}" filter="url(#dayText)">{day}{text}</text>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" fill="{night_fill}" filter="url(#nightText)" opacity="0">{night}{text}</text>')


MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
MONTH_NAME = MONTH_NAMES[MONTH - 1]


def month_label(begin, x=968, y=46):
    """The month, written small in the top-right corner like a storybook page heading."""
    star = "M0,-5 L1.2,-1.2 L5,0 L1.2,1.2 L0,5 L-1.2,1.2 L-5,0 L-1.2,-1.2Z"
    kt = kt_of(0, .36, .41, .93, .97, 1)
    return (f'<g class="rise" style="animation-delay:1.1s">'
            f'{day_night_text(x - 14, y, MONTH_NAME, "month", begin, "#2B3A67", "#F7E8D2", anchor="end")}'
            f'<g transform="translate({x},{y - 7})">'
            f'<path d="{star}" fill="#2B3A67" opacity=".75">{anim("opacity", [".75", ".75", "0", "0", ".75", ".75"], begin, kt=kt)}</path>'
            f'<g opacity="0">{anim("opacity", ["0", "0", ".9", ".9", "0", "0"], begin, kt=kt)}<path class="tw" d="{star}" fill="#F7E8D2"/></g></g></g>')


# --------------------------------------------------------------------------- seasonal layers
def night_op(begin):
    return phase_opacity([.3, 0, 0, .5, 1, 1, 1, .3], begin)


def season_layers(begin, W, H, rnd, scale=1.0, foot=False):
    """Returns (behind_hills, midground, before_overlays, after_overlays) markup for this month."""
    behind, mid, before, after = "", "", "", ""
    m = MONTH
    if m == 4:                                    # April showers and a rainbow
        rr = rain_bits = SE.rain_and_rainbow(W, H, TMAP, DUR, begin, rnd)
        bow, rain = rr.split("</g></g>", 1)[0] + "</g></g>", rr.split("</g></g>", 1)[1]
        behind += bow
        before += rain
    if m == 11:                                   # November fog over the hills
        mid += SE.fog(W, H * (.66 if not foot else .62), rnd, 4 if not foot else 3)
    if SEASON == "summer":
        before += SE.dragonflies(2 if not foot else 1, rnd, H * .7, H * .86)
        if not foot:
            before += SE.sunflowers([(40, 336, 62, 7), (78, 336, 50, 6), (930, 336, 66, 7.5), (968, 336, 52, 6)])
    if SEASON == "spring":
        before += SE.butterflies(3 if not foot else 2, rnd, H * .74, H * .88)
    if m == 10:                                   # October lanterns in the grass
        pos = [(140, 312), (470, 318), (610, 316), (760, 312)] if not foot else [(220, 192), (640, 194), (900, 190)]
        after += SE.lanterns(pos, night_op(begin))
    if m == 12:                                   # December fairy lights on the observatory
        after += SE.fairy_lights(852, 211, 19, 1, night_op(begin)) if not foot else SE.fairy_lights(860, 126, 19, .85, night_op(begin))
    # drifting particles
    if SEASON == "winter":                        # frosty sparkle on the snow
        y0, y1 = (H * .84, H * .98) if not foot else (H * .86, H * .98)
        mid += "".join(f'<g transform="translate({rnd.uniform(10, W-10):.0f},{rnd.uniform(y0, y1):.0f}) scale(.22)"><path class="tw" d="{SPARK}" fill="#FFFFFF" '
                       f'style="animation-delay:{rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(2, 4):.1f}s"/></g>' for _ in range(14 if MONTH == 1 else 8))
        after += SE.snow(70 if not foot else 45, W, H, rnd, 2.2 if m == 12 else 1.8)
    elif SEASON == "spring" and m != 3:
        after += SE.petals(26 if not foot else 14, W, rnd)
    elif SEASON == "spring":
        after += SE.petals(8 if not foot else 4, W, rnd)
    elif SEASON == "autumn":
        after += SE.leaves(18 if not foot else 10, W, rnd)
    return behind, mid, before, after


FIREFLIES = {12: 0, 1: 0, 2: 0, 3: 0, 4: 4, 5: 10, 6: 16, 7: 18, 8: 16, 9: 10, 10: 4, 11: 0}   # no fireflies in the cold months


def perseids(begin):
    """August: the Perseid meteor shower, many shooting stars at night."""
    if MONTH != 8:
        return ""
    out = ""
    for i, (x, y, d) in enumerate([(120, 20, .5), (260, 40, 2.1), (520, 14, 3.4), (680, 30, 5.2), (820, 18, 6.6), (380, 50, 7.8)]):
        out += (f'<g transform="translate({x},{y}) rotate({14 + i*3})"><g class="shoot" style="animation-delay:{d}s;animation-duration:{8 + i*.5:.1f}s">'
                f'<rect x="-70" y="-.6" width="70" height="1.2" fill="url(#tail)"/><circle r="1.6" fill="#FFF6E0"/></g></g>')
    return out


# --------------------------------------------------------------------------- the girl
def girl(begin):
    """Girl seen from behind. Arm motion is computed frame by frame in girl_motion.py."""
    import girl_motion as gm
    outfit = SE.OUTFITS[S["outfit"]]
    M = gm.build(outfit=outfit, sip_tilt=SE.SIP_TILT[S["drink"]])
    cup_gfx = SE.DRINKS[S["drink"]]
    _unused = '''
          <path d="M1,-2 L4.2,-13.2" stroke="#F3A6B8" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M1.5,-3.6 L1.9,-5 M2.4,-6.8 L2.8,-8.2 M3.3,-10 L3.7,-11.4" stroke="#FFFFFF" stroke-width="1.3" opacity=".85"/>
          <path d="M-2.8,6 L-3.7,-5 L3.7,-5 L2.8,6 Z" fill="#C8996A"/>
          <path d="M-3.55,-3.2 L-3.7,-5 L3.7,-5 L3.55,-3.2 Z" fill="#EAD7BF"/>
          <path d="M-3.2,1.2 L-3.0,3.6 L3.0,3.6 L3.2,1.2 Z" fill="#A9774C" opacity=".55"/>
          <rect x="-2.6" y="-4.6" width="2.2" height="2" rx=".5" fill="#FFFFFF" opacity=".6"/>
          <rect x=".4" y="-3.8" width="2" height="1.9" rx=".5" fill="#FFFFFF" opacity=".5"/>
          <path d="M-2.8,6 L-3.7,-5 L3.7,-5 L2.8,6 Z" fill="#EAF5FA" fill-opacity=".18" stroke="#F4FAFD" stroke-width=".6" stroke-opacity=".85"/>
          <path d="M-2.6,4 L-3.3,-3" stroke="#FFFFFF" stroke-width=".7" opacity=".55" stroke-linecap="round"/>
          <circle cx="2.2" cy="1" r=".35" fill="#FFFFFF" opacity=".8"/><circle cx="1.6" cy="3.2" r=".3" fill="#FFFFFF" opacity=".7"/>'''
    glow_op = phase_opacity([.55, .4, .35, .75, .9, 1, 1, .55], begin)
    markup = f'''
  <g transform="translate(300,269) scale(1.2)">
    <ellipse cx="0" cy="1" rx="26" ry="4" fill="#2F5236" opacity=".35"/>
    <g transform="translate(-47,0)">
      <rect x="-9" y="-4.2" width="18" height="4.2" rx=".8" fill="#9DB89A"/><rect x="-9" y="-4.2" width="18" height="1" fill="#F7F1E6" opacity=".8"/>
      <rect x="-8" y="-8" width="16" height="3.8" rx=".8" fill="#E9B4B8" transform="rotate(-4 0 -6)"/>
      <rect x="-7" y="-11.4" width="14" height="3.4" rx=".8" fill="#EFE3C8" transform="rotate(3 0 -10)"/>
      <path d="M3,-8.6 L3,-3.4 L4.2,-4.4 L5.4,-3.4 L5.4,-8.6" fill="#C4848A" transform="rotate(3 0 -10)"/>
    </g>
    <g opacity=".5">{glow_op}<ellipse cx="0" cy="-17" rx="26" ry="20" fill="url(#screenGlow)" class="glow"/></g>
    <g transform="rotate(8 14 -20)">
      <rect x="9" y="-27" width="12" height="13" rx="1.5" fill="#E9FBFF" opacity=".97"/>
      <rect x="14.6" y="-25.2" width="3.4" height=".9" rx=".45" fill="#E879A9"/><rect x="18.4" y="-25.2" width="1.8" height=".9" rx=".45" fill="#4F8FD8"/>
      <rect x="15.4" y="-23.2" width="4.2" height=".9" rx=".45" fill="#8E7CE0"/>
      <rect x="15.4" y="-21.2" width="2" height=".9" rx=".45" fill="#3FA7C0"/><rect x="17.8" y="-21.2" width="2.4" height=".9" rx=".45" fill="#D49A1F"/>
      <rect x="14.6" y="-19.2" width="4.6" height=".9" rx=".45" fill="#E879A9"/>
      <rect x="15.4" y="-17.2" width="2.6" height=".9" rx=".45" fill="#4FA37A"/><rect x="18.4" y="-17.2" width="1.6" height=".9" rx=".45" fill="#4F8FD8"/>
      <rect x="14.6" y="-15.4" width=".7" height="1.2" fill="#1E2A44" class="tw" style="animation-duration:1.1s"/>
    </g>
    <path d="M-20,0.6 C-20.5,-3 -17,-5.2 -13,-4.6 C-11,-4.2 -10.5,-1.5 -11.5,0.6 Z" fill="#7C8DB5"/>
    <path d="M20,0.6 C20.5,-3 17,-5.2 13,-4.6 C11,-4.2 10.5,-1.5 11.5,0.6 Z" fill="#6E7FA6"/>
    {M["cup_on_grass"](cup_gfx)}
    <!-- behind her body: the cup in her hand, her forearm and hand (her back and head hide them when they are in front of her) -->
    {M["cup_in_hand"](cup_gfx)}
    {M["fore"]}
    {M["cuff"]}
    {M["hand"]}
    <g>{M["lean"]()}
      <path d="M-7,-31 C-10,-31 -12.6,-30 -13.2,-27.4 C-13.6,-22 -12.2,-17 -11.6,-13 C-11.6,-9 -15,-5 -16.4,-1.6
               Q-16.6,0.6 -14,0.6 L14,0.6 Q16.6,0.6 16.4,-1.6 C15,-5 11.6,-9 11.6,-13 C12.2,-17 13.6,-22 13.2,-27.4
               C12.6,-30 10,-31 7,-31 Z" fill="#D99A9C"/>
      <path d="M7,-31 C10,-31 12.6,-30 13.2,-27.4 C13.6,-22 12.2,-17 11.6,-13 C11.6,-9 15,-5 16.4,-1.6 Q16.6,0.6 14,0.6
               L8,0.6 C10,-6 8.6,-12 8.6,-16 C8.6,-22 8.4,-27 5.4,-31 Z" fill="#C98A8E" opacity=".85"/>
      <path d="M0,-29 L0,-3.6" stroke="#C4848A" stroke-width=".6" opacity=".45"/>
      <path d="M-15.6,-3.4 Q0,-1.6 15.6,-3.4" stroke="#C4848A" stroke-width=".8" fill="none" opacity=".55"/>
      <path d="M-6.2,-30.6 Q0,-27.8 6.2,-30.6" stroke="#EDC0C1" stroke-width="1.4" fill="none" stroke-linecap="round"/>
      <path d="M9.6,-29.2 C13.8,-29.4 15.6,-24.6 15.7,-19.4 C15.8,-16.6 15.1,-14.4 13.7,-13.7 C12.4,-13.2 11.6,-14.8 11.6,-17
               C11.6,-21.4 11,-25.4 9.6,-29.2 Z" fill="#BF8086"/>
      <path d="M12.6,-27 C13.6,-23 13.6,-18 12.8,-14.6" stroke="#AD6F75" stroke-width=".7" fill="none" opacity=".7"/>
    </g>
    <!-- in front of her body: her left upper arm and shoulder -->
    {M["upper"]}
    <g>{M["lean"]()}
      <rect x="-2.6" y="-35" width="5.2" height="6" rx="2" fill="#E5B08F"/>
      <g>{M["head"]()}
        <ellipse cx="-8.6" cy="-41" rx="1.6" ry="2.4" fill="#E5B08F"/>
        <circle cx="0" cy="-42" r="8.6" fill="#141414"/>
        <path d="M-7,-38 C-9,-33 -8,-30 -6,-28" stroke="#141414" stroke-width="1.6" fill="none" stroke-linecap="round"/>
        <circle cx="1.5" cy="-52" r="4.6" fill="#141414"/>
        <path d="M-0.6,-55.2 C1.4,-56.4 3.6,-55.8 4.6,-53.8" stroke="#3A3A3E" stroke-width=".9" fill="none" stroke-linecap="round"/>
        <path d="M-2.5,-49 Q1.5,-47 5.5,-49" stroke="#E9A9B4" stroke-width="1.6" fill="none" stroke-linecap="round"/>
        <path d="M-5,-48 C-2,-50 3,-50 6,-47" stroke="#38383C" stroke-width=".8" fill="none" opacity=".9"/>
      </g>
    </g>
  </g>
  <g transform="translate(354,269) scale(1.15)" stroke="#5B6474" stroke-width="1.4" fill="none" stroke-linecap="round">
    <line x1="0" y1="-14" x2="-7" y2="0"/><line x1="0" y1="-14" x2="7" y2="0"/><line x1="0" y1="-14" x2="0" y2="0"/>
    <line x1="-6" y1="-11" x2="14" y2="-27" stroke="#C9CED8" stroke-width="4"/><line x1="12" y1="-25.5" x2="16" y2="-28.7" stroke="#E7ECF3" stroke-width="5"/>
  </g>'''
    for key, old in SE.OLD_GIRL.items():           # her clothes for the season
        markup = markup.replace(f'fill="{old}"', f'fill="{outfit[key]}"').replace(f'stroke="{old}"', f'stroke="{outfit[key]}"')
    if SEASON == "winter":                          # cosy knitted scarf
        scarf = ('<path d="M-7.4,-31 Q0,-27.4 7.4,-31 L7.2,-34.4 Q0,-31.2 -7.2,-34.4 Z" fill="#B5534B"/>'
                 '<path d="M-6,-32.6 Q0,-29.6 6,-32.6" stroke="#F3E7D3" stroke-width=".7" fill="none"/>'
                 '<path d="M-4.2,-31 L-6,-19.5 L-2.2,-19.2 L-.6,-30.2 Z" fill="#A9473F"/>'
                 '<path d="M-5.3,-24 L-1.7,-23.8 M-5.6,-22 L-2,-21.8" stroke="#F3E7D3" stroke-width=".6"/>'
                 '<path d="M-5.8,-19.4 L-6.2,-17.8 M-4.8,-19.3 L-5,-17.6 M-3.8,-19.3 L-3.8,-17.6 M-2.8,-19.2 L-2.6,-17.6" stroke="#A9473F" stroke-width=".6"/>')
        markup = markup.replace('<rect x="-2.6" y="-35" width="5.2" height="6" rx="2" fill="#E5B08F"/>',
                                '<rect x="-2.6" y="-35" width="5.2" height="6" rx="2" fill="#E5B08F"/>' + scarf)
        markup = markup.replace('<ellipse cx="0" cy="1" rx="26" ry="4" fill="#2F5236" opacity=".35"/>',
                                '<ellipse cx="0" cy="1" rx="26" ry="4" fill="#8FA3B4" opacity=".35"/>')
    return markup


def glyphs(begin, rnd):
    extra = SE.hearts(4, rnd, 314, 226) if MONTH == 2 else ""
    return extra + _glyphs(begin, rnd)


def _glyphs(begin, rnd):
    items = [("&lt;/&gt;", "code", "#2E4A7A", "#EAFBFF"), ("ψ", "phys", "#7A4A2E", "#FFF1C9"), ("{ }", "code", "#2E4A7A", "#EAFBFF"),
             ("λ", "phys", "#7A4A2E", "#FFF1C9"), ("01", "code", "#2E4A7A", "#EAFBFF"), ("∞", "phys", "#7A4A2E", "#FFF1C9"),
             ("Δ", "phys", "#7A4A2E", "#FFF1C9"), ("=&gt;", "code", "#2E4A7A", "#EAFBFF")]
    out = ""
    for i, (g, cls, dayc, nightc) in enumerate(items):
        fill_vals = [dayc, dayc, dayc, nightc, nightc, nightc, nightc, dayc]
        out += (f'<g transform="translate({314 + rnd.uniform(-6, 10):.0f},{226 - rnd.uniform(0, 6):.0f})"><text class="glyph {cls}" fill="{dayc}" '
                f'style="animation-delay:{i*1.25:.2f}s;animation-duration:{rnd.uniform(9, 11.5):.1f}s">{anim("fill", fill_vals, begin)}{g}</text></g>')
    return out


# --------------------------------------------------------------------------- HEADER
def build_header(begin="0s"):
    W, H = 1000, 330
    rnd = random.Random(21)
    cpts, cedges, cbig = SE.constellation(MONTH)
    const = ("".join(f'<line x1="{cpts[a][0]}" y1="{cpts[a][1]}" x2="{cpts[b][0]}" y2="{cpts[b][1]}" stroke="#FFF1D6" stroke-width=".7" opacity=".4"/>' for a, b in cedges)
             + "".join(f'<circle cx="{x}" cy="{y}" r="{cbig.get(k, ("#FFF6E0", 1.9))[1]}" fill="{cbig.get(k, ("#FFF6E0", 1.9))[0]}"/>'
                       f'<circle class="tw" cx="{x}" cy="{y}" r="4.5" fill="#FFF6E0" opacity=".2" style="animation-delay:{i*.8}s"/>'
                       for i, (k, (x, y)) in enumerate(cpts.items())))
    orbit = "M650,62 a150,26 -6 1,0 300,0 a150,26 -6 1,0 -300,0"
    orbit_svg = (f'<path d="{orbit}" fill="none" stroke="#FFF1D6" stroke-width=".7" stroke-dasharray="2 5" opacity=".4" transform="rotate(-6 800 62)"/>'
                 f'<g transform="rotate(-6 800 62)"><circle r="3" fill="#F9C9B6"><animateMotion dur="24s" repeatCount="indefinite" path="{orbit}"/></circle></g>'
                 f'<circle cx="800" cy="62" r="5" fill="#FFE7B0" opacity=".9"/><circle cx="800" cy="62" r="10" fill="#FFE7B0" opacity=".18"/>')
    night_sky = (f'<g opacity="0">{phase_opacity([.2, 0, 0, .5, .85, 1, 1, .2], begin)}<g>{star_drift(begin, 60)}{stars(110, 170, rnd, -80, 990)}{const}{orbit_svg}'
                 f'<g transform="translate(450,26) rotate(16)"><g class="shoot" style="animation-delay:2s"><rect x="-80" y="-.7" width="80" height="1.4" fill="url(#tail)"/>'
                 f'<circle r="1.8" fill="#FFF6E0"/></g></g>{perseids(begin)}</g></g>')
    rays = "".join(f'<polygon points="700,214 {700+math.cos(math.radians(a-2.4))*190:.0f},{214-math.sin(math.radians(a-2.4))*190:.0f} '
                   f'{700+math.cos(math.radians(a+2.4))*190:.0f},{214-math.sin(math.radians(a+2.4))*190:.0f}" fill="#FFE7B5"/>' for a in (24, 44, 66, 92, 118, 142, 162))
    rays_g = f'<g opacity="0" filter="url(#blur6)">{phase_opacity([0, 0, 0, .13, .04, 0, 0, 0], begin)}{rays}</g>'
    sun_pts = sun_arc(90, 712, 236, 220, 420)
    moon_pts = [(0, (60, 420)), (.6, (60, 420)), (.66, (95, 212)), (.76, (250, 62)), (.84, (430, 18)), (.92, (650, 40)), (.97, (865, 205)), (1, (905, 420))]
    hills = f'''
  <g filter="url(#brush)">
    <path d="M-40,206 L0,206 C60,196 110,186 170,194 C230,202 270,184 330,188 C400,193 440,204 520,198 C600,192 640,180 700,190 C770,201 830,188 900,186 C950,185 980,192 1040,190 L1040,340 L-40,340Z" fill="{HILL['far2']}" opacity=".9"/>
    <path d="M-40,220 L0,220 C80,210 160,204 250,212 C340,220 420,206 520,208 C620,210 690,200 780,206 C860,211 940,202 1040,206 L1040,340 L-40,340Z" fill="url(#hillFar)"/>
    <rect x="0" y="190" width="1000" height="40" fill="url(#haze)"/>
    <path d="M-40,252 L0,250 C150,232 300,238 430,246 C560,254 640,226 760,214 C850,206 930,212 1040,222 L1040,340 L-40,340Z" fill="url(#hillMid)"/>
    <path d="M430,246 C560,254 640,226 760,214 C850,206 930,212 1000,220" stroke="{HILL['rim']}" stroke-width="2.2" fill="none" opacity=".45"/>
  </g>'''
    near = f'''
  <g filter="url(#brush)">
    <path d="M-40,284 L0,282 C120,266 230,260 330,265 C430,270 520,283 640,287 C760,291 880,281 1040,285 L1040,340 L-40,340Z" fill="url(#hillNear)"/>
    <path d="M0,282 C120,266 230,260 330,265 C430,270 520,283 640,287" stroke="{HILL['rim']}" stroke-width="2" fill="none" opacity=".4"/>
  </g>'''
    behind, mid, before, after = season_layers(begin, W, H, random.Random(MONTH * 7))
    css = FONTFACE + BASE_CSS + """
  .name { font: 600 62px 'Corm', 'Cormorant Garamond', Georgia, serif; letter-spacing: 1px; }
  .tag { font: 500 12px 'Mont', 'Montserrat', 'Helvetica Neue', Arial, sans-serif; letter-spacing: 4px; }
  .month { font: italic 500 21px 'CormI', 'Cormorant Garamond', Georgia, serif; letter-spacing: 1.5px; }
"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ramneek Kaur: girl who codes, stargazer, physics and space lover. A girl with a laptop, coffee and books sits on a hill while the day turns from morning to night. It is {MONTH_NAME} on the hill.">
<style>{css}</style>
<defs>{sky_gradient("sky", begin)}{common_defs(begin, W, H)}</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {night_sky}
  {rays_g}
  {sun(sun_pts, begin)}
  {moon(begin, moon_pts)}
  {birds(begin, 92)}
  {cloud(730, 206, 1.05, "drift", begin, 0, 15, 250, 4)}
  {cloud(60, 190, .75, "drift2", begin, 3, 11, 200, 9)}
  <g class="drift" style="animation-delay:6s"><ellipse cx="470" cy="176" rx="120" ry="5" fill="#F7D3BF" opacity=".5" filter="url(#blur3)"/></g>
  {behind}
  {hills}
  {mid}
  {observatory(852, 211, 1, begin)}
  {SE.tree(SEASON, 784, 214, 1.0, MONTH)}
  {near}
  {girl(begin)}
  <g>{grass_blades(120 if SEASON == "winter" else 260, 332, HILL["grass"], rnd)}</g>
  {SE.flowers(SEASON, MONTH, 55, 300, 326, rnd)}
  {before}
  {light_overlays(W, H, begin)}
  {after}
  {glyphs(begin, rnd)}
  {fireflies(FIREFLIES[MONTH], 250, 320, rnd, begin) if FIREFLIES[MONTH] else ""}
  <rect width="{W}" height="{H}" filter="url(#paper)"/>
  <g class="rise">{day_night_text(500, 92, "Ramneek Kaur", "name", begin)}</g>
  {month_label(begin)}
  <g class="rise" style="animation-delay:.6s">{day_night_text(500, 124, "GIRL WHO CODES · STARGAZER · PHYSICS &amp; SPACE LOVER", "tag", begin, "#2B3A67", "#F7E8D2")}</g>
</g>
</svg>'''


# --------------------------------------------------------------------------- FOOTER
def build_footer(begin="-8s"):
    W, H = 1000, 200
    rnd = random.Random(33)
    night_sky = (f'<g opacity="0">{phase_opacity([.2, 0, 0, .5, .85, 1, 1, .2], begin)}<g>{star_drift(begin, 60)}{stars(125, 118, rnd, -80, 990)}'
                 f'<g transform="translate(450,18) rotate(14)"><g class="shoot" style="animation-delay:3s"><rect x="-80" y="-.7" width="80" height="1.4" fill="url(#tail)"/>'
                 f'<circle r="1.8" fill="#FFF6E0"/></g></g>{perseids(begin)}</g></g>')
    sun_pts = sun_arc(110, 760, 150, 120, 300)
    behind, mid, before, after = season_layers(begin, W, H, random.Random(MONTH * 11), foot=True)
    moon_pts = [(0, (80, 300)), (.6, (80, 300)), (.66, (112, 120)), (.78, (300, 36)), (.86, (470, 22)), (.93, (680, 38)), (.97, (875, 120)), (1, (900, 300))]
    css = FONTFACE + BASE_CSS + """
  .msg { font: italic 500 26px 'CormI', 'Cormorant Garamond', Georgia, serif; letter-spacing: .5px; }
"""
    hills = f'''
  <g filter="url(#brush)">
    <path d="M-40,132 L0,130 C110,118 220,112 330,120 C440,128 540,114 650,116 C760,118 880,108 1040,114 L1040,210 L-40,210Z" fill="url(#hillFar)"/>
    <rect x="0" y="108" width="1000" height="34" fill="url(#haze)"/>
    <path d="M-40,152 L0,150 C150,136 300,140 430,146 C560,152 640,132 760,124 C850,118 930,124 1040,130 L1040,210 L-40,210Z" fill="url(#hillMid)"/>
    <path d="M430,146 C560,152 640,132 760,124 C850,118 930,124 1000,130" stroke="{HILL['rim']}" stroke-width="1.6" fill="none" opacity=".4"/>
  </g>'''
    near = '''<g filter="url(#brush)"><path d="M-40,176 L0,174 C120,164 230,160 330,163 C430,166 520,174 640,177 C760,180 880,172 1040,175 L1040,210 L-40,210Z" fill="url(#hillNear)"/></g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="The same hills as the day turns from morning to night. See you among the stars.">
<style>{css}</style>
<defs>{sky_gradient("sky", begin)}{common_defs(begin, W, H)}</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {night_sky}
  {sun(sun_pts, begin, 18)}
  {moon(begin, moon_pts, 22)}
  {birds(begin, 60)}
  {cloud(140, 100, .55, "drift2", begin, 2, 11, 200, 12)}
  {cloud(560, 92, .45, "drift", begin, 5, 10, 180, 15)}
  {behind}
  {hills}
  {mid}
  {observatory(860, 126, .85, begin)}
  {near}
  <g>{grass_blades(100 if SEASON == "winter" else 220, 202, HILL["grass"], rnd, 8, 22)}</g>
  {SE.flowers(SEASON, MONTH, 40, 178, 194, rnd)}
  {before}
  {light_overlays(W, H, begin)}
  {after}
  {fireflies(int(FIREFLIES[MONTH] * 1.5), 120, 190, rnd, begin) if FIREFLIES[MONTH] else ""}
  <rect width="{W}" height="{H}" filter="url(#paper)"/>
  {day_night_text(500, 78, "see you among the stars", "msg", begin)}
</g>
</svg>'''


# --------------------------------------------------------------------------- SECTION BANNERS
BANNERS = [
    ("about", "About me", "MORNING", ["#8DB8E4", "#CFE3F3", "#F8E4CE"], "#22325A", "sun", (330, 60)),
    ("growing", "What's growing", "MIDDAY", ["#5C9BDA", "#9CC7EE", "#DDEEF7"], "#1E2E55", "sun", (500, 18)),
    ("projects", "Projects", "GOLDEN HOUR", ["#34507F", "#E2B9A6", "#F7D8A6"], "#FFF4E2", "sunset", (700, 64)),
    ("toolkit", "Toolkit", "DUSK", ["#22355E", "#6A6F9C", "#C9988C"], "#FFF4E2", "none", None),
    ("curiosities", "Curiosities", "NIGHT", ["#0F1932", "#1E2E55", "#33497A"], "#FFF4E2", "moon", (790, 24)),
    ("trail", "Firefly trail", "MIDNIGHT", ["#0B1228", "#16223F", "#22335A"], "#FFF4E2", "flies", None),
]


def build_banner(key, title, label, cols, txt, deco, pos):
    W, H = 1000, 70
    rnd = random.Random(sum(map(ord, key)))
    night = label in ("DUSK", "NIGHT", "MIDNIGHT", "GOLDEN HOUR")
    st = "".join(f'<circle class="tw" cx="{rnd.uniform(20, 980):.0f}" cy="{rnd.uniform(6, 50):.0f}" r="{rnd.choice([.6, .8, 1.1])}" fill="#FFF6E0" '
                 f'style="animation-delay:{rnd.uniform(0, 4):.1f}s"/>' for _ in range(45 if label in ("NIGHT", "MIDNIGHT") else 18)) if night else ""
    d = ""
    if deco == "sun":
        d = f'<circle cx="{pos[0]}" cy="{pos[1]}" r="40" fill="#FFF4CF" opacity=".45" filter="url(#b6)"/><circle cx="{pos[0]}" cy="{pos[1]}" r="12" fill="#FFF8E1"/>'
    elif deco == "sunset":
        d = f'<circle cx="{pos[0]}" cy="{pos[1]}" r="44" fill="#FFE7B0" opacity=".5" filter="url(#b6)"/><circle cx="{pos[0]}" cy="{pos[1]}" r="13" fill="#FFF0C8"/>'
    elif deco == "moon":
        d = (f'<circle cx="{pos[0]}" cy="{pos[1]}" r="30" fill="#FFF3D6" opacity=".25" filter="url(#b6)"/><circle cx="{pos[0]}" cy="{pos[1]}" r="11" fill="#FFF3D6"/>'
             f'<circle cx="{pos[0]-3}" cy="{pos[1]-2}" r="2.2" fill="#EFE2C2"/>')
    elif deco == "flies":
        d = "".join(f'<g transform="translate({rnd.uniform(40, 960):.0f},{rnd.uniform(30, 62):.0f})"><g class="fly" style="animation-delay:{rnd.uniform(0, 6):.1f}s">'
                    f'<circle r="4" fill="#FFF2A8" opacity=".45" filter="url(#b3)"/><circle r="1.4" fill="#FFF7C8"/></g></g>' for _ in range(14))
    order = ["MORNING", "MIDDAY", "GOLDEN HOUR", "DUSK", "NIGHT", "MIDNIGHT"]
    hill_cols = {"summer": ["#8DB48E", "#7FAA80", "#5E8C66", "#3E5E57", "#24403B", "#1B3330"],
                 "spring": ["#9CCB8A", "#8DC07F", "#6FA26C", "#4A6B57", "#2A4A40", "#1E3832"],
                 "autumn": ["#C2B06A", "#B4A35C", "#9C8A4A", "#6B5E3E", "#3E3A2C", "#2E2B22"],
                 "winter": ["#E8EEF2", "#E2E9EE", "#C9D4DC", "#8F9DAA", "#4F5D6E", "#3A4656"]}
    hill_col = hill_cols[SEASON][order.index(label)]
    prng = random.Random(len(key) * 13 + MONTH)
    if SEASON == "winter":
        d += "".join(f'<circle cx="{prng.uniform(200, 990):.0f}" cy="{prng.uniform(6, 56):.0f}" r="{prng.uniform(.8, 1.8):.1f}" fill="#FFFFFF" opacity=".85"/>' for _ in range(26))
    elif SEASON == "spring":
        d += "".join(f'<ellipse cx="{prng.uniform(220, 990):.0f}" cy="{prng.uniform(8, 56):.0f}" rx="2.2" ry="1.2" fill="{prng.choice(["#F6C1D0", "#F2A9BF", "#FFFFFF"])}" '
                     f'transform="rotate({prng.uniform(0, 180):.0f})" transform-origin="center" opacity=".9"/>' for _ in range(12))
    elif SEASON == "autumn":
        d += "".join((lambda x, y, c: f'<path d="M{x:.0f},{y:.0f} q3,-3 6,0 q-3,3 -6,0 Z" fill="{c}" opacity=".9"/>')(prng.uniform(220, 990), prng.uniform(8, 56), prng.choice(["#E08A3C", "#C9512F", "#E8B04A"])) for _ in range(12))
    shadow = "#14203D" if txt.startswith("#F") else "#FFFFFF"
    css = FONTFACE.split("@font-face { font-family: 'CormI'")[0] + "@font-face { font-family: 'Mont'" + FONTFACE.split("@font-face { font-family: 'Mont'")[1] + BASE_CSS.split(".drift")[0] + """
  .fly { animation: fly 7s ease-in-out infinite; }
  @keyframes fly { 0%,100% { transform: translate(0,0); opacity: 0; } 20% { opacity: 1; } 50% { transform: translate(8px,-8px); opacity: .9; } 80% { opacity: .2; } }
  .t { font: 600 34px 'Corm', 'Cormorant Garamond', Georgia, serif; letter-spacing: .5px; }
  .l { font: 500 10.5px 'Mont', 'Montserrat', 'Helvetica Neue', Arial, sans-serif; letter-spacing: 3.6px; }
"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<style>{css}</style>
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cols[0]}"/><stop offset=".6" stop-color="{cols[1]}"/><stop offset="1" stop-color="{cols[2]}"/></linearGradient>
  <filter id="b6"><feGaussianBlur stdDeviation="7"/></filter><filter id="b3"><feGaussianBlur stdDeviation="2.5"/></filter>
  <filter id="brush" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="2" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="4"/></filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .28  0 0 0 0 .2  0 0 0 .08 0"/></filter>
  <filter id="ts" x="-10%" y="-40%" width="120%" height="180%"><feDropShadow dx="0" dy="1" stdDeviation="2.5" flood-color="{shadow}" flood-opacity=".55"/></filter>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#g)"/>
  {st}{d}
  <g filter="url(#brush)"><path d="M-30,62 C120,54 260,58 420,60 C600,62 760,52 1030,58 L1030,80 L-30,80Z" fill="{hill_col}" opacity=".85"/></g>
  <rect width="{W}" height="{H}" filter="url(#paper)"/>
  <text x="40" y="44" class="t" fill="{txt}" filter="url(#ts)">{title.replace("'", "&#8217;")}</text>
</g>
</svg>'''


open(f"{OUT}/header.svg", "w").write(build_header())
open(f"{OUT}/footer.svg", "w").write(build_footer())
for b in BANNERS:
    open(f"{OUT}/section-{b[0]}.svg", "w").write(build_banner(*b))
print("built header, footer and", len(BANNERS), "banners in", OUT)

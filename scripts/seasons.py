"""Seasons and monthly details for 'A day on the hill' (northern hemisphere, Germany).

build_day.py asks for config(month) and draws the scene with it. Every season changes the hills, grass,
tree, flowers, drifting particles, her outfit and her drink; every month adds one small detail and sets the
day length (share of the 40-second cycle that is daytime)."""
import math
import random

# ---------------------------------------------------------------- day length (sunset as a share of the cycle)
# Germany: ~8 h of daylight in December, ~16.5 h in June. 0.56 is the original 'equal-ish' cycle.
SUNSET = {1: .42, 2: .47, 3: .52, 4: .58, 5: .62, 6: .66, 7: .64, 8: .60, 9: .54, 10: .49, 11: .44, 12: .40}

SEASON_OF = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
             6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}

HILLS = {  # far top/bottom, mid top/bottom, near top/bottom, grass blade colours, rim highlight
    "summer": dict(far=("#8FAAB0", "#7896A0"), mid=("#7FAA80", "#5E8C66"), near=("#5F9163", "#40694A"),
                   grass=["#3E6B45", "#4E8053", "#5C9160", "#355E3D"], rim="#FBD891", far2="#A8BEC6"),
    "spring": dict(far=("#9DB8B8", "#86A3A6"), mid=("#93C08A", "#6FA26C"), near=("#77AA6E", "#4F8452"),
                   grass=["#4C8350", "#5E9A5C", "#72AE68", "#3F7446"], rim="#FFF0B8", far2="#B1C8CC"),
    "autumn": dict(far=("#A9A99A", "#8E9189"), mid=("#B4A863", "#8E8649"), near=("#9C8A4A", "#6E6234"),
                   grass=["#8C7A3E", "#A8924F", "#C2A65E", "#6F6233"], rim="#FFD38A", far2="#BDB9A8"),
    "winter": dict(far=("#C9D4DC", "#B3C2CC"), mid=("#E6ECF1", "#CBD7DF"), near=("#EEF2F5", "#D3DDE5"),
                   grass=["#8E9A94", "#A9B3AE", "#7E8A84", "#B9C2BE"], rim="#FFFFFF", far2="#D5DEE5"),
}
BANNER_HILL = {"summer": None, "spring": "#8FBF86", "autumn": "#A8964F", "winter": "#DCE5EC"}

OUTFITS = {
    # torso, shade, seam/hem, collar, highlight, right sleeve, right crease | upper arm, arm crease, forearm, cuff
    "cardigan": dict(torso="#D99A9C", shade="#C98A8E", seam="#C4848A", collar="#EDC0C1", hi="#F3C6C1",
                     rsleeve="#BF8086", rcrease="#AD6F75", upper="#CC8E92", ucrease="#B4767B", fore="#D29599", cuff="#E6B3B6"),
    "coat": dict(torso="#C49A74", shade="#AD8460", seam="#9C7552", collar="#D8B694", hi="#E2C6A4",
                 rsleeve="#B48761", rcrease="#9A6F4C", upper="#BA8E68", ucrease="#9C7552", fore="#C59C77", cuff="#DCBC99"),
    "summer": dict(torso="#F2E6D8", shade="#E0D0BD", seam="#CFBBA2", collar="#FBF5EC", hi="#FFFFFF",
                   rsleeve="#E9DAC8", rcrease="#D3C1AA", upper="#EADBC9", ucrease="#D3C1AA", fore="#E5B08F", cuff="#E5B08F"),
}
# one colour per month: (kind, main colour, scarf colour in winter)
MONTH_STYLE = {
    12: ("coat", "#5E7F64", "#B5534B"),      # forest-green coat, red scarf
    1: ("coat", "#C49A74", "#B5534B"),       # camel coat, red scarf
    2: ("coat", "#C2444E", "#F2B8C6"),       # Valentine's red coat, pink scarf
    3: ("cardigan", "#A9C29A", None),        # sage
    4: ("cardigan", "#EBC673", None),        # butter yellow
    5: ("cardigan", "#B7A1D6", None),        # lilac
    6: ("summer", "#F2E6D8", None),          # cream
    7: ("summer", "#A9C8E8", None),          # sky blue
    8: ("summer", "#F4B39A", None),          # peach
    9: ("cardigan", "#D99A9C", None),        # dusty rose
    10: ("cardigan", "#4F8A8B", None),       # deep teal
    11: ("cardigan", "#8E4A5A", None),       # wine
}


def _mix(c, to, k):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(to[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(a, b))


def outfit_for(month):
    """All the shades of her clothes, worked out from the month's one colour."""
    kind, c, _ = MONTH_STYLE[month]
    dk = lambda k: _mix(c, "#2A1E24", k)
    lt = lambda k: _mix(c, "#FFFFFF", k)
    o = dict(torso=c, shade=dk(.09), seam=dk(.13), collar=lt(.3), hi=lt(.38), rsleeve=dk(.15), rcrease=dk(.25),
             upper=dk(.06), ucrease=dk(.2), fore=dk(.03), cuff=lt(.25))
    if kind == "summer":                       # short sleeves: bare forearm
        o.update(fore="#E5B08F", cuff="#E5B08F")
    return o


OLD_GIRL = dict(torso="#D99A9C", shade="#C98A8E", seam="#C4848A", collar="#EDC0C1", hi="#F3C6C1",
                rsleeve="#BF8086", rcrease="#AD6F75")


def config(month):
    season = SEASON_OF[month]
    return dict(month=month, season=season, sunset=SUNSET[month], hills=HILLS[season],
                outfit={"winter": "coat", "summer": "summer"}.get(season, "cardigan"),
                outfit_colours=outfit_for(month), scarf=MONTH_STYLE[month][2],
                drink={"winter": "cocoa", "summer": "iced"}.get(season, "tea"),
                banner_hill=BANNER_HILL[season])


def tmap_factory(sunset):
    """Maps a moment of the original cycle (sunset at .56) to this month's cycle."""
    base = .56

    def tmap(x):
        if x <= base:
            return x * sunset / base
        return sunset + (x - base) * (1 - sunset) / (1 - base)
    return tmap


# ---------------------------------------------------------------- drinks (grip point at 0,0; bottom at y=+6)
DRINKS = {   # mug bodies centred on x=0, bottom at y=+6; the handle is drawn separately so it can turn
    "iced": dict(handle="#F4FAFD", hw=1.3, body='''
          <path d="M1,-2 L4.2,-13.2" stroke="#F3A6B8" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M1.5,-3.6 L1.9,-5 M2.4,-6.8 L2.8,-8.2 M3.3,-10 L3.7,-11.4" stroke="#FFFFFF" stroke-width="1.3" opacity=".85"/>
          <rect x="-3.9" y="-3.8" width="7.8" height="9.8" rx="1.3" fill="#C8996A"/>
          <rect x="-3.9" y="-3.8" width="7.8" height="2.2" rx="1" fill="#EAD7BF"/>
          <rect x="-3.6" y="2.2" width="7.2" height="3.2" fill="#A9774C" opacity=".5"/>
          <rect x="-2.6" y="-3.4" width="2.2" height="2" rx=".5" fill="#FFFFFF" opacity=".6"/>
          <rect x=".4" y="-2.6" width="2" height="1.9" rx=".5" fill="#FFFFFF" opacity=".5"/>
          <rect x="-3.9" y="-3.8" width="7.8" height="9.8" rx="1.3" fill="#EAF5FA" fill-opacity=".15" stroke="#F4FAFD" stroke-width=".6" stroke-opacity=".9"/>
          <path d="M-2.7,4.4 L-2.7,-2.6" stroke="#FFFFFF" stroke-width=".7" opacity=".55" stroke-linecap="round"/>
          <circle cx="2.2" cy="1.4" r=".35" fill="#FFFFFF" opacity=".8"/><circle cx="1.6" cy="3.4" r=".3" fill="#FFFFFF" opacity=".7"/>'''),
    "tea": dict(handle="#F1F6F8", hw=1.1, body='''
          <rect x="-3.7" y="-3.6" width="7.4" height="9.6" rx="1.4" fill="#C98A3E" opacity=".9"/>
          <rect x="-3.7" y="-3.6" width="7.4" height="9.6" rx="1.4" fill="#EAF5FA" fill-opacity=".15" stroke="#F4FAFD" stroke-width=".6"/>
          <path d="M-2.4,-3.6 Q-3.4,-1 -2.6,1.4" stroke="#FFFFFF" stroke-width=".5" fill="none"/>
          <rect x="-3.6" y="1.2" width="2" height="2.4" fill="#F7E8C8" stroke="#E2CFA6" stroke-width=".3"/>
          <path d="M-2.6,1.2 L-2.6,-3.6" stroke="#FFFFFF" stroke-width=".3"/>
          <path class="steam" d="M-1,-5 q-1.5,-2 0,-4 q1.5,-2 0,-4" stroke="#FFFFFF" stroke-width=".8" fill="none" stroke-linecap="round"/>
          <path class="steam" style="animation-delay:1.4s" d="M1.4,-5 q1.5,-2 0,-4 q-1.5,-2 0,-4" stroke="#FFFFFF" stroke-width=".8" fill="none" stroke-linecap="round"/>'''),
    "cocoa": dict(handle="#EDE4D8", hw=1.5, body='''
          <rect x="-3.9" y="-3.6" width="7.8" height="9.6" rx="1.6" fill="#F4EEE6"/>
          <rect x="-3.9" y="1" width="7.8" height="1.6" fill="#C9705A"/>
          <path d="M2.6,-3 L2.6,5.4" stroke="#DED3C4" stroke-width="1.2" opacity=".6"/>
          <ellipse cx="0" cy="-3.6" rx="3.9" ry="1.1" fill="#6B4129"/>
          <rect x="-2.4" y="-4.6" width="1.8" height="1.4" rx=".5" fill="#FFFFFF"/><rect x=".4" y="-4.3" width="1.6" height="1.3" rx=".5" fill="#FFF6F0"/>
          <path class="steam" d="M-1,-6 q-1.5,-2 0,-4 q1.5,-2 0,-4" stroke="#FFFFFF" stroke-width=".8" fill="none" stroke-linecap="round"/>
          <path class="steam" style="animation-delay:1.4s" d="M1.4,-6 q1.5,-2 0,-4 q-1.5,-2 0,-4" stroke="#FFFFFF" stroke-width=".8" fill="none" stroke-linecap="round"/>'''),
}
SIP_TILT = {"iced": 14, "tea": 22, "cocoa": 22}


# ---------------------------------------------------------------- CSS for seasonal motion
CSS = """
  .flake { animation: flake 12s linear infinite; }
  @keyframes flake { 0% { transform: translate(0,0); } 50% { transform: translate(9px,175px); } 100% { transform: translate(-5px,350px); } }
  .petal { animation: petal 11s linear infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes petal { 0% { transform: translate(0,0) rotate(0deg); opacity: 0; } 8% { opacity: .95; } 100% { transform: translate(170px,340px) rotate(620deg); opacity: .9; } }
  .leaf { animation: leaf 14s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes leaf { 0% { transform: translate(0,0) rotate(0deg); opacity: 0; } 6% { opacity: 1; } 30% { transform: translate(40px,100px) rotate(160deg); }
                    60% { transform: translate(-10px,210px) rotate(320deg); } 100% { transform: translate(60px,345px) rotate(520deg); opacity: .9; } }
  .wing { animation: wing .28s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: center; }
  @keyframes wing { from { transform: scaleX(1); } to { transform: scaleX(.25); } }
  .flutter { animation: flutter 9s ease-in-out infinite; }
  @keyframes flutter { 0%,100% { transform: translate(0,0); } 25% { transform: translate(28px,-14px); } 50% { transform: translate(52px,4px); } 75% { transform: translate(20px,10px); } }
  .dart { animation: dart 7s ease-in-out infinite; }
  @keyframes dart { 0%,100% { transform: translate(0,0); } 20% { transform: translate(60px,-8px); } 30% { transform: translate(60px,-8px); } 55% { transform: translate(-30px,6px); } 70% { transform: translate(-30px,6px); } }
  .rain { animation: rain .55s linear infinite; }
  @keyframes rain { from { transform: translate(0,0); } to { transform: translate(-8px,34px); } }
  .fog { animation: fog 50s ease-in-out infinite alternate; }
  @keyframes fog { from { transform: translateX(-60px); } to { transform: translateX(80px); } }
  .lantern { animation: lantern 4s ease-in-out infinite; transform-box: fill-box; transform-origin: top center; }
  @keyframes lantern { 0%,100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }
  .heart { animation: glyph 10s linear infinite; opacity: 0; }
"""


def snow(n, w, h, rnd, rmax=2.0):
    return "".join(
        f'<circle class="flake" cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(-30, -5):.0f}" r="{rnd.uniform(.7, rmax):.1f}" fill="#FFFFFF" stroke="#AFC0D1" stroke-width=".35" '
        f'opacity="{rnd.uniform(.6, .95):.2f}" style="animation-duration:{rnd.uniform(9, 17):.1f}s;animation-delay:-{rnd.uniform(0, 17):.1f}s"/>'
        for _ in range(n))


def petals(n, w, rnd, cols=("#F6C1D0", "#F2A9BF", "#FAD6E0", "#FFFFFF")):
    return "".join(
        f'<ellipse class="petal" cx="{rnd.uniform(-150, w - 60):.0f}" cy="{rnd.uniform(-20, -5):.0f}" rx="2.3" ry="1.3" fill="{rnd.choice(cols)}" '
        f'style="animation-duration:{rnd.uniform(9, 15):.1f}s;animation-delay:-{rnd.uniform(0, 15):.1f}s"/>' for _ in range(n))


def leaves(n, w, rnd, cols=("#E08A3C", "#C9512F", "#E8B04A", "#A8432C", "#D9773A")):
    out = ""
    for _ in range(n):
        x, s = rnd.uniform(-60, w - 40), rnd.uniform(.8, 1.3)
        out += (f'<path class="leaf" d="M{x:.0f},-12 q{3*s:.1f},{-3*s:.1f} {6*s:.1f},0 q{-3*s:.1f},{3*s:.1f} {-6*s:.1f},0 Z" fill="{rnd.choice(cols)}" '
                f'style="animation-duration:{rnd.uniform(11, 18):.1f}s;animation-delay:-{rnd.uniform(0, 18):.1f}s"/>')
    return out


TREE_COLS = {   # shadow, middle, light, specks (and a second middle for mixed crowns)
    4: ("#C9849C", "#F2A9BF", "#FBD3DE", "#FFFFFF", "#8DC07F"),        # blossom with fresh leaves
    5: ("#E08AA6", "#F2A9BF", "#FBD6E0", "#FFFFFF", "#F7BFD0"),        # full bloom
    6: ("#3E6A48", "#5B8C5E", "#86B477", "#A9D08F", None),
    7: ("#3B6545", "#56875A", "#82B073", "#B6D99A", None),
    8: ("#40664A", "#5E8A5A", "#8BB06F", "#C9D88A", None),
    9: ("#4D7A4C", "#78984A", "#D2BD58", "#E8B04A", "#C9A848"),        # starting to turn
    10: ("#A3402A", "#D46F36", "#EDB04C", "#F6D08A", "#C9512F"),       # full autumn
}


def _limbs(rnd, x, y, ang, length, width, depth, segs, tips):
    x2 = x + length * math.cos(math.radians(ang))
    y2 = y + length * math.sin(math.radians(ang))
    bend = rnd.uniform(-1, 1) * length * .14
    cx = (x + x2) / 2 - bend * math.sin(math.radians(ang))
    cy = (y + y2) / 2 + bend * math.cos(math.radians(ang))
    segs.append((x, y, cx, cy, x2, y2, width, ang))
    if depth == 0:
        tips.append((x2, y2))
        return
    n = 2 if depth > 1 else rnd.choice([2, 3])
    spread = rnd.uniform(20, 32)
    for i in range(n):
        a = ang - spread + 2 * spread * i / (n - 1) + rnd.uniform(-8, 8)
        _limbs(rnd, x2, y2, a, length * rnd.uniform(.66, .78), width * .66, depth - 1, segs, tips)


def _in_ellipse(rnd, cx, cy, rx, ry, where=None):
    while True:
        a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random())
        px, py = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        if where == "low" and py < cy - ry * .15:
            continue
        if where == "high" and not (py < cy + ry * .1 and px < cx + rx * .35):
            continue
        return px, py


def tree(kind, x, y, s=1.0, month=None):
    """A painted tree that changes every month: bare and snowy in winter, budding in March, blossom in April
    and May, deep green in summer, turning in September, flame-coloured in October, nearly bare in November."""
    month = month or 6
    rnd = random.Random(month * 31 + 7)
    bare = month in (12, 1, 2, 3, 11)
    bark, bark_lt = "#5C4535", "#7A5C47"
    out = [f'<g transform="translate({x},{y}) scale({s})">']
    out.append('<ellipse cx="0" cy="1" rx="24" ry="2.6" fill="#2F3A30" opacity=".16"/>')
    out.append(f'<path d="M-3.8,1 C-3.2,-7 -2.6,-14 -2.2,-20 L2.2,-20 C2.6,-14 3.2,-7 3.8,1 Z" fill="{bark}"/>'
               f'<path d="M-3.8,1 Q-6.4,1.4 -8,2 M3.8,1 Q6.2,1.3 7.6,2" stroke="{bark}" stroke-width="1.5" stroke-linecap="round" fill="none"/>'
               f'<path d="M1,-1 C1.6,-8 1.6,-14 1.3,-19" stroke="{bark_lt}" stroke-width=".9" fill="none" opacity=".7"/>')
    segs, tips = [], []
    depth = 4 if bare else 2
    for ang, ln in ((-132, 13), (-92, 15), (-52, 13)):
        _limbs(rnd, 0, -19.5, ang + rnd.uniform(-6, 6), ln, 2.6, depth, segs, tips)
    for (x0, y0, cx, cy, x2, y2, w, ang) in segs:
        out.append(f'<path d="M{x0:.1f},{y0:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" stroke="{bark}" '
                   f'stroke-width="{max(w, .35):.2f}" stroke-linecap="round" fill="none"/>')
    if month in (12, 1, 2):                       # snow resting on the branches and round the roots
        for (x0, y0, cx, cy, x2, y2, w, ang) in segs:
            if w > .45 and abs(math.cos(math.radians(ang))) > .45:
                out.append(f'<path d="M{x0:.1f},{y0 - w * .45:.1f} Q{cx:.1f},{cy - w * .45:.1f} {x2:.1f},{y2 - w * .45:.1f}" '
                           f'stroke="#FFFFFF" stroke-width="{w * .6:.2f}" stroke-linecap="round" fill="none" opacity=".95"/>')
        out.append('<ellipse cx="0" cy="0.6" rx="12" ry="2.2" fill="#FFFFFF" opacity=".85"/>')
    elif month == 3:                              # first buds and the first few blossoms
        for i, (tx, ty) in enumerate(tips):
            if i % 3 == 0:
                out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="1.7" fill="#F6C1D0"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r=".6" fill="#FFF3D6"/>')
            else:
                out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="1.2" fill="#9CCB8A"/>')
    elif month == 11:                             # the last leaves, and the fallen ones round the roots
        cols = ["#B5652F", "#8E5A2B", "#C9873A", "#A0462E"]
        for i, (tx, ty) in enumerate(tips):
            if i % 3 != 1:
                out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{rnd.uniform(1.6, 2.6):.1f}" fill="{rnd.choice(cols)}"/>')
        for _ in range(16):
            lx = rnd.uniform(-22, 22)
            out.append(f'<path d="M{lx:.1f},{rnd.uniform(-.5, 2):.1f} q1.5,-1.5 3,0 q-1.5,1.5 -3,0 Z" fill="{rnd.choice(cols)}" '
                       f'transform="rotate({rnd.uniform(0, 180):.0f} {lx + 1.5:.1f} 0)"/>')
    else:                                         # a full crown of leaves or blossom
        dark, mid, light, speck, mid2 = TREE_COLS[month]
        cx, cy, rx, ry = 0, -40, 25, 17
        crown = ['<g filter="url(#brush)">']
        for _ in range(15):
            px, py = _in_ellipse(rnd, cx, cy, rx, ry, "low")
            crown.append(f'<circle cx="{px + 1.5:.1f}" cy="{py + 2:.1f}" r="{rnd.uniform(7, 10):.1f}" fill="{dark}"/>')
        for i in range(20):
            px, py = _in_ellipse(rnd, cx, cy, rx * .95, ry * .95)
            c = mid2 if (mid2 and i % 3 == 0) else mid
            crown.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rnd.uniform(6.5, 9.5):.1f}" fill="{c}"/>')
        for _ in range(11):
            px, py = _in_ellipse(rnd, cx - 3, cy - 3, rx * .8, ry * .8, "high")
            crown.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rnd.uniform(4, 6.5):.1f}" fill="{light}"/>')
        crown.append('</g>')
        for _ in range(55):
            px, py = _in_ellipse(rnd, cx, cy, rx + 2, ry + 2)
            crown.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rnd.uniform(.6, 1.3):.1f}" fill="{speck}" opacity="{rnd.uniform(.6, 1):.2f}"/>')
        # a few twigs showing through the bottom of the crown
        for (x0, y0, c1, c2, x2, y2, w, ang) in segs[:6]:
            crown.append(f'<path d="M{x0:.1f},{y0:.1f} Q{c1:.1f},{c2:.1f} {x2:.1f},{y2:.1f}" stroke="{bark}" stroke-width="{w * .7:.2f}" '
                         f'stroke-linecap="round" fill="none" opacity=".55"/>')
        out += crown
    out.append('</g>')
    return "".join(out)


def flowers(season, month, n, y0, y1, rnd):
    out = ""
    if season == "winter":
        for _ in range(int(n * .7)):   # snowdrops
            x, y = rnd.uniform(10, 990), rnd.uniform(y0, y1)
            out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s"><path d="M{x:.1f},{y+12:.1f} Q{x:.1f},{y:.1f} {x+2:.1f},{y+1:.1f}" '
                    f'stroke="#5E7F68" stroke-width=".8" fill="none"/><ellipse cx="{x+2:.1f}" cy="{y+3:.1f}" rx="1.4" ry="2.2" fill="#FFFFFF"/>'
                    f'<path d="M{x+1.2:.1f},{y+1.4:.1f} L{x+2.8:.1f},{y+1.4:.1f}" stroke="#8FBF86" stroke-width=".6"/></g>')
        return out
    if season == "autumn":
        for _ in range(int(n * .6)):   # little mushrooms and fallen leaves
            x, y = rnd.uniform(10, 990), rnd.uniform(y0 + 4, y1 + 4)
            if rnd.random() < .45:
                cap = rnd.choice(["#C9512F", "#B07A4F", "#D9A066"])
                out += (f'<rect x="{x-.8:.1f}" y="{y-3:.1f}" width="1.6" height="3.4" fill="#F3E7D3"/>'
                        f'<path d="M{x-3:.1f},{y-2.6:.1f} Q{x:.1f},{y-7:.1f} {x+3:.1f},{y-2.6:.1f} Z" fill="{cap}"/>'
                        f'<circle cx="{x-1:.1f}" cy="{y-4:.1f}" r=".5" fill="#FFF6E8"/>')
            else:
                c = rnd.choice(["#E08A3C", "#C9512F", "#E8B04A"])
                out += f'<path d="M{x:.1f},{y:.1f} q2,-2 4,0 q-2,2 -4,0 Z" fill="{c}" transform="rotate({rnd.uniform(0, 180):.0f} {x+2:.1f} {y:.1f})"/>'
        return out
    if season == "spring":
        count = int(n * (3.2 if month == 5 else 1.0))
        for _ in range(count):
            x, y = rnd.uniform(10, 990), rnd.uniform(y0, y1)
            if rnd.random() < .45:   # tulips
                c = rnd.choice(["#E85D6A", "#F29BB0", "#F7C948", "#F6B6C3"])
                out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s"><path d="M{x:.1f},{y+12:.1f} L{x:.1f},{y:.1f}" stroke="#4E7F55" stroke-width="1"/>'
                        f'<path d="M{x-2.2:.1f},{y:.1f} L{x-2.2:.1f},{y-3:.1f} L{x-1:.1f},{y-1.8:.1f} L{x:.1f},{y-3.2:.1f} L{x+1:.1f},{y-1.8:.1f} L{x+2.2:.1f},{y-3:.1f} L{x+2.2:.1f},{y:.1f} Q{x:.1f},{y+2:.1f} {x-2.2:.1f},{y:.1f} Z" fill="{c}"/></g>')
            else:
                petal, centre = rnd.choice([("#FFF8EC", "#F8C74A"), ("#F6B6C3", "#FCE7A8"), ("#FFFFFF", "#F8C74A")])
                r = rnd.uniform(1.8, 2.8)
                out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s"><path d="M{x:.1f},{y+12:.1f} L{x:.1f},{y:.1f}" stroke="#4E7F55" stroke-width=".9"/>'
                        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{petal}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.4:.1f}" fill="{centre}"/></g>')
        if month == 5:
            out += may_meadow(n, y0, y1, rnd)
        return out
    # summer: wildflowers (the original look)
    cols = [("#FFF8EC", "#F8C74A"), ("#F6B6C3", "#FCE7A8"), ("#F8D66D", "#E9A23B"), ("#F9C9B6", "#FFF3D6")]
    for _ in range(n):
        x, y = rnd.uniform(10, 990), rnd.uniform(y0, y1)
        petal, centre = rnd.choice(cols)
        r = rnd.uniform(1.8, 3.0)
        out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s"><path d="M{x:.1f},{y+12:.1f} L{x:.1f},{y:.1f}" stroke="#4E7F55" stroke-width=".9"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{petal}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.4:.1f}" fill="{centre}"/></g>')
    return out


def may_meadow(n, y0, y1, rnd):
    """May: clumps of flowers in the foreground and a carpet of tiny blooms over the hill behind her."""
    out = ""
    header = y0 > 250
    cols = ["#F6B6C3", "#FFFFFF", "#F8D66D", "#E85D6A", "#C8B6FF", "#FFF8EC"]
    for _ in range(int(n * .45)):                 # clumps
        cx, cy = rnd.uniform(15, 985), rnd.uniform(y0 + 4, y1 + 2)
        for _ in range(rnd.randint(4, 7)):
            x, y = cx + rnd.uniform(-7, 7), cy + rnd.uniform(-3, 3)
            c = rnd.choice(cols)
            out += (f'<g class="sway" style="animation-delay:{rnd.uniform(0, 6):.1f}s"><path d="M{x:.1f},{y+8:.1f} L{x:.1f},{y:.1f}" stroke="#4E7F55" stroke-width=".8"/>'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.4, 2.4):.1f}" fill="{c}"/><circle cx="{x:.1f}" cy="{y:.1f}" r=".6" fill="#F8C74A"/></g>')
    top, bottom = (y0 - 62, y0 - 2) if header else (y0 - 26, y0 - 2)
    for _ in range(n * 7):                        # tiny blooms on the hill, smaller further away
        x, y = rnd.uniform(5, 995), rnd.uniform(top, bottom)
        if header and 222 < x < 392 and y < y0 + 4:   # keep clear of her, her books and her mug
            continue
        k = (y - top) / (bottom - top)
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{.6 + k * 1.1:.2f}" fill="{rnd.choice(cols)}" opacity="{.65 + k * .35:.2f}"/>'
    return out


def sunflowers(positions):
    out = ""
    for x, base, h, r in positions:
        top = base - h
        petals_ = "".join(f'<ellipse cx="0" cy="{-r:.1f}" rx="{r*.35:.1f}" ry="{r*.7:.1f}" fill="#F6C63B" transform="rotate({a})"/>' for a in range(0, 360, 30))
        out += (f'<g class="sway" style="transform-origin:{x}px {base}px;animation-duration:8s">'
                f'<path d="M{x},{base} C{x-3},{base-h*.4} {x+3},{base-h*.7} {x},{top}" stroke="#4E7F55" stroke-width="2" fill="none"/>'
                f'<path d="M{x},{base-h*.45:.0f} q-9,-3 -12,-10 q9,1 12,10" fill="#5E9A5C"/>'
                f'<g transform="translate({x},{top})">{petals_}<circle r="{r*.55:.1f}" fill="#6B4129"/><circle r="{r*.3:.1f}" fill="#8A5A36"/></g></g>')
    return out


def butterflies(n, rnd, y0, y1):
    out = ""
    for i in range(n):
        x, y = rnd.uniform(80, 900), rnd.uniform(y0, y1)
        c = rnd.choice(["#F6B6C3", "#FDE68A", "#C8B6FF", "#FFFFFF"])
        out += (f'<g transform="translate({x:.0f},{y:.0f})"><g class="flutter" style="animation-delay:-{rnd.uniform(0, 9):.1f}s;animation-duration:{rnd.uniform(7, 11):.1f}s">'
                f'<g class="wing" style="animation-delay:-{rnd.uniform(0, .3):.2f}s"><ellipse cx="-2" cy="-1" rx="2.2" ry="1.6" fill="{c}"/><ellipse cx="2" cy="-1" rx="2.2" ry="1.6" fill="{c}"/>'
                f'<ellipse cx="-1.4" cy="1.2" rx="1.4" ry="1.1" fill="{c}"/><ellipse cx="1.4" cy="1.2" rx="1.4" ry="1.1" fill="{c}"/></g>'
                f'<rect x="-.35" y="-2" width=".7" height="4" rx=".35" fill="#4A3B33"/></g></g>')
    return out


def dragonflies(n, rnd, y0, y1):
    out = ""
    for i in range(n):
        x, y = rnd.uniform(150, 850), rnd.uniform(y0, y1)
        out += (f'<g transform="translate({x:.0f},{y:.0f})"><g class="dart" style="animation-delay:-{rnd.uniform(0, 7):.1f}s">'
                f'<rect x="-6" y="-.5" width="9" height="1" rx=".5" fill="#3F8E8C"/><circle cx="3.5" cy="0" r="1.1" fill="#2F6F6D"/>'
                f'<g class="wing"><ellipse cx="1" cy="-2" rx="3.4" ry=".9" fill="#E6F6FA" opacity=".8"/><ellipse cx="1" cy="2" rx="3.4" ry=".9" fill="#E6F6FA" opacity=".8"/></g></g></g>')
    return out


def rain_and_rainbow(w, h, tmap, dur, begin, rnd):
    drops = "".join(f'<path class="rain" style="animation-delay:-{rnd.uniform(0, .55):.2f}s" d="M{rnd.uniform(0, w + 40):.0f},{rnd.uniform(-10, h):.0f} l-3,11" '
                    f'stroke="#DDE8F2" stroke-width=".9" opacity=".55" stroke-linecap="round"/>' for _ in range(140))
    t = [0, tmap(.12), tmap(.14), tmap(.21), tmap(.23), 1]
    rain_op = f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{";".join(f"{v:.3f}" for v in t)}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
    r = [0, tmap(.2), tmap(.24), tmap(.34), tmap(.38), 1]
    bow_op = f'<animate attributeName="opacity" values="0;0;.55;.55;0;0" keyTimes="{";".join(f"{v:.3f}" for v in r)}" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
    bands = ["#E85D6A", "#F29B4B", "#F7C948", "#6FBF73", "#5B9BD5", "#8E7CE0"]
    bow = "".join(f'<path d="M560,{h} A{220-i*6},{170-i*5} 0 0 1 {1000-(i*12)},{h}" stroke="{c}" stroke-width="5" fill="none"/>' for i, c in enumerate(bands))
    return (f'<g opacity="0">{bow_op}<g filter="url(#blur3)">{bow}</g></g>'
            f'<g opacity="0">{rain_op}{drops}</g>')


def fog(w, y, rnd, n=4):
    return "".join(f'<g class="fog" style="animation-delay:-{rnd.uniform(0, 50):.0f}s"><ellipse cx="{rnd.uniform(0, w):.0f}" cy="{y + rnd.uniform(-12, 12):.0f}" '
                   f'rx="{rnd.uniform(160, 260):.0f}" ry="{rnd.uniform(10, 18):.0f}" fill="#FFFFFF" opacity="{rnd.uniform(.35, .55):.2f}" filter="url(#blur6)"/></g>'
                   for _ in range(n))


LANTERN_DEFS = ('<defs><radialGradient id="lanternGlow"><stop offset="0" stop-color="#FFE7AE" stop-opacity=".8"/>'
                '<stop offset=".35" stop-color="#FFCB73" stop-opacity=".32"/><stop offset="1" stop-color="#FFB85C" stop-opacity="0"/>'
                '</radialGradient></defs>')


def lanterns(positions, night_op):
    """Paper lanterns hanging from little shepherd's hooks. After dark they glow softly and light the grass
    (a round gradient, so no hard edges)."""
    out = LANTERN_DEFS
    for x, y in positions:
        out += (f'<g transform="translate({x},{y})">'
                f'<g opacity="0">{night_op}<ellipse cx="3.4" cy=".6" rx="9" ry="1.8" fill="url(#lanternGlow)" opacity=".7"/>'
                f'<circle cx="3.4" cy="-12" r="15" fill="url(#lanternGlow)"/></g>'
                f'<path d="M0,1.5 L0,-17.6 Q0,-20.2 2.2,-20.2 Q3.4,-20.2 3.4,-18.8" stroke="#4A3B33" stroke-width=".8" fill="none" stroke-linecap="round"/>'
                f'<g class="lantern"><path d="M3.4,-18.8 L3.4,-16.6" stroke="#4A3B33" stroke-width=".4"/>'
                f'<ellipse cx="3.4" cy="-12.4" rx="3.3" ry="3.9" fill="#E8955A"/>'
                f'<ellipse cx="3.4" cy="-12.4" rx="3.3" ry="3.9" fill="#FFDFA0" opacity="0">{night_op}</ellipse>'
                f'<ellipse cx="3.4" cy="-11.8" rx="1.5" ry="1.9" fill="#FFF6DA" opacity="0">{night_op}</ellipse>'
                f'<path d="M3.4,-16.3 Q.9,-12.4 3.4,-8.5 M3.4,-16.3 Q5.9,-12.4 3.4,-8.5" stroke="#B8663A" stroke-width=".35" fill="none" opacity=".6"/>'
                f'<rect x="2" y="-16.9" width="2.8" height="1" rx=".35" fill="#5C4535"/><rect x="2.2" y="-8.9" width="2.4" height=".9" rx=".35" fill="#5C4535"/>'
                f'<path d="M3.4,-8 L3.4,-6.4" stroke="#C9512F" stroke-width=".6" stroke-linecap="round"/></g></g>')
    return out


def fairy_lights(cx, cy, r, s, night_op):
    """Tiny twinkling lights along the edge of the observatory dome."""
    out = f'<g transform="translate({cx},{cy}) scale({s})"><path d="M-19,-20 A19,19 0 0,1 19,-20" stroke="#4A3B33" stroke-width=".5" fill="none"/>'
    cols = ["#FFD27A", "#F6B6C3", "#A5F3FC", "#FDE68A", "#C8B6FF"]
    for i in range(11):
        a = math.radians(180 + i * 18)
        x, y = 19 * math.cos(a), -20 + 19 * math.sin(a)
        out += f'<circle class="tw" cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="{cols[i % 5]}" style="animation-duration:{1.2 + (i % 4) * .4:.1f}s"/>'
    out += f'<g opacity=".2">{night_op}<path d="M-19,-20 A19,19 0 0,1 19,-20" stroke="#FFE7B0" stroke-width="5" fill="none" filter="url(#blur3)"/></g></g>'
    return out


def constellation(month):
    """Night-sky constellation: Orion in January, the Summer Triangle in July, the original little pattern otherwise."""
    if month == 1:   # Orion: Betelgeuse, Bellatrix, belt, Saiph, Rigel
        pts = {"bet": (70, 40), "bel": (128, 46), "b1": (92, 74), "b2": (102, 77), "b3": (112, 80), "sai": (80, 112), "rig": (136, 108)}
        edges = [("bet", "b1"), ("bel", "b3"), ("b1", "b2"), ("b2", "b3"), ("b1", "sai"), ("b3", "rig"), ("bet", "bel")]
        big = {"bet": ("#FFC9A0", 2.6), "rig": ("#CFE3FF", 2.5)}
        return pts, edges, big
    if month == 7:   # Summer Triangle: Vega, Deneb, Altair
        pts = {"vega": (80, 42), "deneb": (190, 34), "altair": (140, 118)}
        edges = [("vega", "deneb"), ("deneb", "altair"), ("altair", "vega")]
        big = {"vega": ("#DDEBFF", 2.8), "deneb": ("#FFFFFF", 2.4), "altair": ("#FFF6E0", 2.5)}
        return pts, edges, big
    pts = {i: p for i, p in enumerate([(60, 44), (96, 70), (132, 50), (168, 76), (204, 52)])}
    return pts, [(0, 1), (1, 2), (2, 3), (3, 4)], {}


def hearts(n, rnd, x0, y0):
    path = "M0,1.6 C-3,-1 -1.6,-3.6 0,-1.8 C1.6,-3.6 3,-1 0,1.6 Z"
    return "".join(f'<g transform="translate({x0 + rnd.uniform(-8, 14):.0f},{y0 - rnd.uniform(0, 6):.0f})"><path class="heart" d="{path}" fill="#F29BB0" '
                   f'style="animation-delay:{.6 + i*2.5:.1f}s;animation-duration:{rnd.uniform(9, 12):.1f}s"/></g>' for i in range(n))

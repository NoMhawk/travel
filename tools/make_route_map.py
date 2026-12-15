"""Draw the 11-week route map (img/route-map/route-map.svg).

Usage: python tools/make_route_map.py path/to/ne_10m_admin_1_states_provinces.geojson
The GeoJSON is Natural Earth (public domain):
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson
"""
import json
import math
import os
import sys

W, H = 1600, 1220
LON0, LON1 = 112.5, 166.0
LAT0 = -9.0  # top edge
COSLAT = math.cos(math.radians(27))
K = W / ((LON1 - LON0) * COSLAT)

SEA = "#dce8ea"
LAND = "#f6f1e6"
LAND_EDGE = "#b9ad93"
STATE_LINE = "#d6cbb3"
OTHER_LAND = "#e9e8e2"
ROUTE = "#d0562a"
INK = "#2b2a27"
GREEN = "#2f4a3a"
MUTED = "#6b675f"
FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"


def xy(lon, lat):
    return ((lon - LON0) * COSLAT * K, (LAT0 - lat) * K)


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1e-9
        best, idx = 0.0, None
        for i in range(a + 1, b):
            x0, y0 = pts[i]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / n
            if d > best:
                best, idx = d, i
        if idx is not None and best > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def area(pts):
    return abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2


def ring_path(ring, tol=0.7, min_area=6):
    pts = [xy(lon, lat) for lon, lat in ring]
    if not any(-50 < x < W + 50 and -50 < y < H + 50 for x, y in pts):
        return ""
    mid = len(pts) // 2
    pts = simplify(pts[:mid + 1], tol) + simplify(pts[mid:], tol)[1:]
    if len(pts) < 4 or area(pts) < min_area:
        return ""
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def feature_path(f):
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return "".join(ring_path(p[0]) for p in polys)


# Stops, in the order I travelled. (name, lon, lat)
P = {
    "Sydney": (151.21, -33.87),
    "Blue Mountains": (150.31, -33.71),
    "Hobart": (147.33, -42.88),
    "Bruny Island": (147.33, -43.30),
    "Port Arthur": (147.85, -43.14),
    "Freycinet": (148.28, -42.12),
    "Bay of Fires": (148.28, -41.20),
    "Launceston": (147.14, -41.44),
    "Cradle Mountain": (145.95, -41.68),
    "Strahan": (145.33, -42.15),
    "Mt Field": (146.70, -42.68),
    "Gold Coast": (153.43, -28.00),
    "Byron Bay": (153.61, -28.64),
    "Brisbane": (153.03, -27.47),
    "Sunshine Coast": (153.09, -26.65),
    "Noosa": (153.09, -26.39),
    "K'gari": (153.15, -25.25),
    "Airlie Beach": (148.72, -20.27),
    "Townsville": (146.82, -19.26),
    "Magnetic Island": (146.84, -19.13),
    "Mission Beach": (146.10, -17.87),
    "Cairns": (145.77, -16.92),
    "Port Douglas": (145.46, -16.48),
}

# Ground legs (car, coach, train, ferry, tour), drawn solid.
GROUND = [
    ["Sydney", "Blue Mountains"],
    ["Hobart", "Bruny Island"],
    ["Hobart", "Port Arthur", "Freycinet", "Bay of Fires", "Launceston",
     "Cradle Mountain", "Strahan", "Mt Field", "Hobart"],
    ["Gold Coast", "Byron Bay", "Brisbane", "Sunshine Coast", "Noosa", "K'gari"],
    ["Noosa", "Brisbane"],
    ["Airlie Beach", "Townsville", "Magnetic Island"],
    ["Townsville", "Mission Beach", "Cairns", "Port Douglas"],
]
# Flights, drawn dashed and curved.
FLIGHTS = [("Sydney", "Hobart", -1), ("Hobart", "Gold Coast", 1),
           ("Brisbane", "Airlie Beach", 1), ("Cairns", "Sydney", 1)]

# Labels: (text, anchor stop, label x, label y, text-anchor, sub-label)
LABELS = [
    ("Port Douglas", "Port Douglas", 1180, 238, "start", "and the Daintree"),
    ("Cairns", "Cairns", 1180, 300, "start", None),
    ("Mission Beach", "Mission Beach", 1180, 352, "start", None),
    ("Magnetic Island", "Magnetic Island", 1210, 412, "start", "and Townsville"),
    ("The Whitsundays", "Airlie Beach", 1260, 488, "start", "Airlie Beach"),
    ("K'gari", "K'gari", 1350, 600, "start", "3-day 4WD tour"),
    ("Noosa", "Noosa", 1350, 664, "start", "and the Sunshine Coast"),
    ("Brisbane", "Brisbane", 1350, 728, "start", None),
    ("Gold Coast", "Gold Coast", 1350, 780, "start", None),
    ("Byron Bay", "Byron Bay", 1350, 832, "start", None),
    ("Sydney", "Sydney", 1330, 960, "start", "start and finish"),
    ("Blue Mountains", "Blue Mountains", 1080, 860, "end", None),
    ("Tasmania", "Freycinet", 1300, 1150, "start", "12-day loop by car"),
]


def main(src):
    d = json.load(open(src, encoding="utf-8"))
    au, other = [], []
    for f in d["features"]:
        admin = f["properties"].get("admin")
        if admin == "Australia":
            if f["properties"]["name"] not in ("Macquarie Island", "Lord Howe Island"):
                au.append(f)
        elif admin in ("Papua New Guinea", "Indonesia", "East Timor", "Timor-Leste",
                       "New Zealand", "Solomon Islands", "New Caledonia", "Vanuatu"):
            other.append(f)

    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
      f'role="img" aria-labelledby="t"><title id="t">Map of my 11-week route down Australia\'s east coast and '
      f'around Tasmania, from Port Douglas in the north to Hobart in the south</title>')
    a(f'<rect width="{W}" height="{H}" fill="{SEA}"/>')
    a(f'<path d="{"".join(feature_path(f) for f in other)}" fill="{OTHER_LAND}" stroke="#cfcdc4" stroke-width="1"/>')
    # Land with a soft outline, then state borders on top.
    a(f'<path d="{"".join(feature_path(f) for f in au)}" fill="{LAND}" stroke="{LAND_EDGE}" '
      f'stroke-width="5" stroke-linejoin="round"/>')
    a(f'<path d="{"".join(feature_path(f) for f in au)}" fill="{LAND}" stroke="{STATE_LINE}" '
      f'stroke-width="1.5" stroke-linejoin="round"/>')

    def text(x, y, s, size, fill, anchor="middle", weight="normal", family=FONT, extra=""):
        a(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{family}" font-size="{size}" fill="{fill}" '
          f'text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>')

    # Place names on the map.
    text(*xy(133.5, -24.2), "AUSTRALIA", 64, "#a99c7f", family=SERIF, extra='letter-spacing="14"')
    for name, lon, lat in [("Queensland", 144.0, -22.5), ("New South Wales", 146.0, -31.8),
                           ("Western Australia", 122.0, -26.0),
                           ("Northern Territory", 133.5, -19.5), ("South Australia", 134.5, -29.5)]:
        text(*xy(lon, lat), name, 22, "#b3a78c", extra='letter-spacing="1"')
    text(*xy(124.0, -38.5), "Southern Ocean", 24, "#8fa6ab", extra='font-style="italic"')
    text(*xy(160.5, -14.0), "Coral Sea", 24, "#8fa6ab", extra='font-style="italic"')
    text(*xy(158.0, -40.5), "Tasman Sea", 24, "#8fa6ab", extra='font-style="italic"')

    # Flights: dashed arcs.
    for s, e, side in FLIGHTS:
        (x1, y1), (x2, y2) = xy(*P[s]), xy(*P[e])
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy)
        bend = 0.12 * n * side
        cx, cy = mx - dy / n * bend, my + dx / n * bend
        a(f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{ROUTE}" '
          f'stroke-width="3.5" stroke-dasharray="1 9" stroke-linecap="round" opacity=".85"/>')

    # Ground legs: solid.
    for leg in GROUND:
        pts = " ".join("%.1f,%.1f" % xy(*P[s]) for s in leg)
        a(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" '
          f'stroke-linecap="round" opacity=".8"/>')
        a(f'<polyline points="{pts}" fill="none" stroke="{ROUTE}" stroke-width="5" stroke-linejoin="round" '
          f'stroke-linecap="round"/>')

    # Leader lines and labels.
    for name, stop, lx, ly, anchor, sub in LABELS:
        sx, sy = xy(*P[stop])
        ex = lx - 10 if anchor == "start" else lx + 10
        a(f'<path d="M{sx:.1f},{sy:.1f} L{ex:.0f},{ly - 8:.0f}" stroke="{MUTED}" stroke-width="1.2" '
          f'fill="none" opacity=".55"/>')
        text(lx, ly, name, 30, INK, anchor, "600")
        if sub:
            text(lx, ly + 26, sub, 21, MUTED, anchor)

    # Stop dots.
    for name, (lon, lat) in P.items():
        x, y = xy(lon, lat)
        r = 9 if name in ("Sydney",) else 6.5
        a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{ROUTE}" stroke-width="3.5"/>')

    # Title block and legend.
    a(f'<rect x="36" y="36" width="560" height="196" rx="14" fill="#fff" opacity=".93"/>')
    text(64, 92, "My route, March to June 2026", 36, GREEN, "start", "bold", SERIF)
    text(64, 130, "11 weeks on Australia's east coast and Tasmania", 22, MUTED, "start")
    a(f'<line x1="66" y1="170" x2="130" y2="170" stroke="{ROUTE}" stroke-width="5" stroke-linecap="round"/>')
    text(146, 178, "Road, rail and boat", 22, INK, "start")
    a(f'<line x1="66" y1="206" x2="130" y2="206" stroke="{ROUTE}" stroke-width="3.5" '
      f'stroke-dasharray="1 9" stroke-linecap="round"/>')
    text(146, 214, "Flight", 22, INK, "start")
    a("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    dest = os.path.join(here, "..", "img", "route-map", "route-map.svg")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(main(sys.argv[1]))
    print("wrote", os.path.normpath(dest), os.path.getsize(dest), "bytes")

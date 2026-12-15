"""Draw the 11-week route map (img/route-map/route-map.svg).

Usage: python tools/make_route_map.py path/to/ne_10m_admin_1_states_provinces.geojson
The GeoJSON is Natural Earth (public domain):
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson
"""
import json
import math
import os
import sys

W = H = LON0 = LAT0 = COSLAT = K = 0


def set_view(w, h, lon0, lon1, lat0, mid_lat):
    """Equirectangular view: lon0..lon1 across the width, lat0 at the top edge."""
    global W, H, LON0, LAT0, COSLAT, K
    W, H, LON0, LAT0 = w, h, lon0, lat0
    COSLAT = math.cos(math.radians(mid_lat))
    K = W / ((lon1 - lon0) * COSLAT)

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

# Which page each stop opens.
PAGES = {
    "Sydney": "sydney", "Blue Mountains": "blue-mountains",
    "Hobart": "hobart-bruny-mt-field", "Bruny Island": "hobart-bruny-mt-field",
    "Mt Field": "hobart-bruny-mt-field", "Port Arthur": "tasman-peninsula-port-arthur",
    "Freycinet": "freycinet-bay-of-fires", "Bay of Fires": "freycinet-bay-of-fires",
    "Launceston": "launceston-cradle-mountain", "Cradle Mountain": "launceston-cradle-mountain",
    "Strahan": "strahan-west-coast",
    "Gold Coast": "gold-coast", "Byron Bay": "byron-bay", "Brisbane": "brisbane",
    "Sunshine Coast": "sunshine-coast-noosa", "Noosa": "sunshine-coast-noosa", "K'gari": "kgari",
    "Airlie Beach": "whitsundays", "Townsville": "magnetic-island-mission-beach",
    "Magnetic Island": "magnetic-island-mission-beach", "Mission Beach": "magnetic-island-mission-beach",
    "Cairns": "cairns", "Port Douglas": "port-douglas-daintree",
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


def load(src):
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
    return au, other


def main(au, other):
    set_view(1600, 1220, 112.5, 166.0, -9.0, 27)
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

    # Leader lines and labels, each a link to its trip page.
    for name, stop, lx, ly, anchor, sub in LABELS:
        a(f'<a href="/{"tasmania" if name == "Tasmania" else PAGES[stop]}/" class="map-link">')
        sx, sy = xy(*P[stop])
        ex = lx - 10 if anchor == "start" else lx + 10
        a(f'<path d="M{sx:.1f},{sy:.1f} L{ex:.0f},{ly - 8:.0f}" stroke="{MUTED}" stroke-width="1.2" '
          f'fill="none" opacity=".55"/>')
        text(lx, ly, name, 30, INK, anchor, "600")
        if sub:
            text(lx, ly + 26, sub, 21, MUTED, anchor)
        wid = max(len(name) * 17, len(sub or "") * 11) + 10
        x0 = lx - 5 if anchor == "start" else lx - wid
        a(f'<rect x="{x0:.0f}" y="{ly - 30:.0f}" width="{wid:.0f}" height="{62 if sub else 40}" '
          f'fill="transparent"/></a>')

    # Stop dots.
    for name, (lon, lat) in P.items():
        x, y = xy(lon, lat)
        r = 9 if name in ("Sydney",) else 6.5
        a(f'<a href="/{PAGES[name]}/" class="map-link"><title>{name}</title>'
          f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="transparent"/>'
          f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{ROUTE}" stroke-width="3.5"/></a>')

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


# Tasmania loop. (lon, lat)
T = {
    "Hobart": (147.33, -42.88),
    "Kettering": (147.25, -43.13),
    "Bruny Island": (147.33, -43.30),
    "Sorell": (147.56, -42.78),
    "Dunalley": (147.81, -42.89),
    "Eaglehawk Neck": (147.93, -43.01),
    "Fortescue Bay": (147.96, -43.13),
    "Port Arthur": (147.85, -43.14),
    "Orford": (147.87, -42.56),
    "Swansea": (148.06, -42.12),
    "Coles Bay": (148.24, -42.12),
    "Wineglass Bay": (148.30, -42.16),
    "Bicheno": (148.30, -41.87),
    "St Helens": (148.24, -41.32),
    "Bay of Fires": (148.28, -41.20),
    "Scottsdale": (147.52, -41.16),
    "Hollybank": (147.22, -41.32),
    "Launceston": (147.14, -41.44),
    "Deloraine": (146.66, -41.52),
    "Sheffield": (146.33, -41.38),
    "Cradle Mountain": (145.95, -41.65),
    "Tullah": (145.61, -41.73),
    "Queenstown": (145.55, -42.08),
    "Strahan": (145.33, -42.15),
    "Derwent Bridge": (146.23, -42.14),
    "Mt Field": (146.66, -42.68),
    "New Norfolk": (147.06, -42.78),
}
T_ROAD = [
    ["Hobart", "Kettering", "Bruny Island"],
    ["Hobart", "Sorell", "Dunalley", "Eaglehawk Neck", "Fortescue Bay"],
    ["Eaglehawk Neck", "Port Arthur"],
    ["Dunalley", "Sorell", "Orford", "Swansea", "Coles Bay", "Wineglass Bay"],
    ["Swansea", "Bicheno", "St Helens", "Bay of Fires"],
    ["St Helens", "Scottsdale", "Hollybank", "Launceston", "Deloraine", "Sheffield",
     "Cradle Mountain", "Tullah", "Queenstown", "Strahan"],
    ["Queenstown", "Derwent Bridge", "Mt Field", "New Norfolk", "Hobart"],
]
T_STOPS = ["Hobart", "Bruny Island", "Fortescue Bay", "Port Arthur", "Wineglass Bay",
           "Bay of Fires", "Hollybank", "Launceston", "Cradle Mountain", "Queenstown",
           "Strahan", "Mt Field"]
# (part number, name, anchor stop, label x, y, text-anchor, sub-label)
T_LABELS = [
    (1, "Hobart", "Hobart", 720, 885, "end", "28 Mar, and 6–8 Apr"),
    (1, "Bruny Island", "Bruny Island", 1000, 975, "start", "29 Mar"),
    (1, "Mt Field", "Mt Field", 560, 760, "end", "and Mount Wellington, 6 Apr"),
    (2, "Tasman Peninsula", "Fortescue Bay", 1150, 800, "start", "kayaking and Port Arthur, 30–31 Mar"),
    (3, "Freycinet", "Wineglass Bay", 1150, 560, "start", "Wineglass Bay, 31 Mar"),
    (3, "Bay of Fires", "Bay of Fires", 1150, 300, "start", "1 Apr"),
    (4, "Launceston", "Hollybank", 900, 150, "start", "and Hollybank, 2 Apr"),
    (4, "Cradle Mountain", "Cradle Mountain", 430, 330, "end", "3 Apr"),
    (5, "Strahan", "Strahan", 370, 560, "end", "and the west coast, 4–5 Apr"),
]


T_PAGES = {1: "hobart-bruny-mt-field", 2: "tasman-peninsula-port-arthur",
           3: "freycinet-bay-of-fires", 4: "launceston-cradle-mountain", 5: "strahan-west-coast"}
T_STOP_PART = {"Hobart": 1, "Bruny Island": 1, "Mt Field": 1, "Fortescue Bay": 2, "Port Arthur": 2,
               "Wineglass Bay": 3, "Bay of Fires": 3, "Hollybank": 4, "Launceston": 4,
               "Cradle Mountain": 4, "Queenstown": 5, "Strahan": 5}


def tasmania(au, other):
    set_view(1600, 1060, 143.0, 150.8, -40.15, 42)
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
      f'role="img" aria-labelledby="t"><title id="t">Map of my 12-day loop around Tasmania by car: Hobart, '
      f'Bruny Island, the Tasman Peninsula, Freycinet, the Bay of Fires, Launceston, Cradle Mountain, '
      f'Strahan, Mt Field and back to Hobart</title>')
    a(f'<rect width="{W}" height="{H}" fill="{SEA}"/>')
    land = "".join(feature_path(f) for f in au)
    a(f'<path d="{land}" fill="{LAND}" stroke="{LAND_EDGE}" stroke-width="5" stroke-linejoin="round"/>')
    a(f'<path d="{land}" fill="{LAND}" stroke="{STATE_LINE}" stroke-width="1.5" stroke-linejoin="round"/>')

    def text(x, y, s, size, fill, anchor="middle", weight="normal", family=FONT, extra=""):
        a(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{family}" font-size="{size}" fill="{fill}" '
          f'text-anchor="{anchor}" font-weight="{weight}" stroke="{LAND}" stroke-width="6" '
          f'paint-order="stroke" stroke-linejoin="round" {extra}>{s}</text>')

    def sea_text(lon, lat, s):
        x, y = xy(lon, lat)
        a(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{FONT}" font-size="26" fill="#8fa6ab" '
          f'text-anchor="middle" font-style="italic">{s}</text>')

    sea_text(146.4, -40.45, "Bass Strait")
    sea_text(149.7, -42.9, "Tasman Sea")
    sea_text(144.0, -43.4, "Southern Ocean")
    x, y = xy(147.0, -41.95)
    a(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{SERIF}" font-size="44" fill="#b3a78c" '
      f'text-anchor="middle" letter-spacing="10">TASMANIA</text>')

    for leg in T_ROAD:
        pts = " ".join("%.1f,%.1f" % xy(*T[s]) for s in leg)
        a(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="10" stroke-linejoin="round" '
          f'stroke-linecap="round" opacity=".8"/>')
        a(f'<polyline points="{pts}" fill="none" stroke="{ROUTE}" stroke-width="5.5" stroke-linejoin="round" '
          f'stroke-linecap="round"/>')

    for num, name, stop, lx, ly, anchor, sub in T_LABELS:
        a(f'<a href="/{T_PAGES[num]}/" class="map-link">')
        sx, sy = xy(*T[stop])
        ex = lx - 12 if anchor == "start" else lx + 12
        a(f'<path d="M{sx:.1f},{sy:.1f} L{ex:.0f},{ly - 9:.0f}" stroke="{MUTED}" stroke-width="1.3" '
          f'fill="none" opacity=".6"/>')
        # Number badge before (start) or after (end) the name.
        w = len(name) * 16.5
        bx = lx + 18 if anchor == "start" else lx - w - 18
        tx = lx + 44 if anchor == "start" else lx - 4
        sub_x = tx if anchor == "start" else lx - 4
        a(f'<circle cx="{bx:.0f}" cy="{ly - 10:.0f}" r="17" fill="{GREEN}"/>')
        a(f'<text x="{bx:.0f}" y="{ly - 2:.0f}" font-family="{FONT}" font-size="22" fill="#fff" '
          f'text-anchor="middle" font-weight="bold" class="num">{num}</text>')
        name_x = tx if anchor == "start" else lx - 4
        text(name_x if anchor == "start" else bx + 26, ly, name, 30, INK, "start", "600")
        text(tx if anchor == "start" else bx - 17, ly + 30, sub, 21, MUTED,
             "start" if anchor == "start" else "start")
        # Invisible box so the whole label is easy to tap.
        x0 = bx - 22
        x1 = max(name_x + len(name) * 17 if anchor == "start" else bx + 26 + len(name) * 17,
                 (tx if anchor == "start" else bx - 17) + len(sub) * 11)
        a(f'<rect x="{x0:.0f}" y="{ly - 36:.0f}" width="{x1 - x0:.0f}" height="76" fill="transparent"/>')
        a('</a>')

    for name in T_STOPS:
        x, y = xy(*T[name])
        r = 10 if name == "Hobart" else 7
        a(f'<a href="/{T_PAGES[T_STOP_PART[name]]}/" class="map-link"><title>{name}</title>'
          f'<circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="transparent"/>'
          f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{ROUTE}" stroke-width="3.5"/></a>')

    a(f'<rect x="36" y="36" width="520" height="150" rx="14" fill="#fff" opacity=".93"/>')
    a(f'<text x="64" y="90" font-family="{SERIF}" font-size="34" fill="{GREEN}" font-weight="bold">'
      f'My Tasmania loop</text>')
    a(f'<text x="64" y="128" font-family="{FONT}" font-size="22" fill="{MUTED}">'
      f'12 days by hire car, 28 March to 8 April 2026</text>')
    a(f'<text x="64" y="162" font-family="{FONT}" font-size="22" fill="{MUTED}">'
      f'2,400 km, anticlockwise from Hobart</text>')
    a("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    au, other = load(sys.argv[1])
    folder = os.path.join(here, "..", "img", "route-map")
    os.makedirs(folder, exist_ok=True)
    for name, fn in [("route-map.svg", main), ("tasmania-map.svg", tasmania)]:
        dest = os.path.join(folder, name)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(fn(au, other))
        print("wrote", os.path.normpath(dest), os.path.getsize(dest), "bytes")
    # Pages carry their map inline so its places can be clicked.
    for rel, marker, fn in [("tasmania/index.html", "tasmania-map", tasmania),
                            ("index.html", "route-map", main),
                            ("my-full-route/index.html", "route-map", main)]:
        page = os.path.join(here, "..", rel)
        html = open(page, encoding="utf-8").read()
        start, end = f"<!-- {marker} -->", f"<!-- /{marker} -->"
        if start not in html:
            continue
        svg = fn(au, other).replace(f' width="{W}" height="{H}"', "", 1)
        i, j = html.index(start) + len(start), html.index(end)
        html = html[:i] + "\n" + svg + "\n" + html[j:]
        open(page, "w", encoding="utf-8").write(html)
        print("updated", os.path.normpath(page))

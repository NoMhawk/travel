"""Draw a clickable map for one area page (first one: the Blue Mountains).

Usage: python tools/make_area_map.py path/to/ne_10m_admin_1_states_provinces.geojson
Same look as tools/make_route_map.py. Each numbered place is a link to
#place-N on the page, so the SVG is meant to be pasted inline into the page
(an <img> can't follow links). Place positions are approximate.
"""
import json
import math
import os
import sys

SEA = "#dce8ea"
LAND = "#f6f1e6"
LAND_EDGE = "#b9ad93"
ROUTE = "#d0562a"
INK = "#2b2a27"
GREEN = "#2f4a3a"
MUTED = "#6b675f"
VALLEY = "#a9b89a"
FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"


class View:
    def __init__(self, x0, y0, w, h, lon0, lon1, lat0, mid_lat):
        self.x0, self.y0, self.w, self.h, self.lon0, self.lat0 = x0, y0, w, h, lon0, lat0
        self.c = math.cos(math.radians(mid_lat))
        self.k = w / ((lon1 - lon0) * self.c)

    def xy(self, lon, lat):
        return (self.x0 + (lon - self.lon0) * self.c * self.k, self.y0 + (self.lat0 - lat) * self.k)


def nsw_rings(src):
    d = json.load(open(src, encoding="utf-8"))
    for f in d["features"]:
        p = f["properties"]
        if p.get("admin") == "Australia" and p.get("name") in ("New South Wales", "Australian Capital Territory", "Victoria", "Queensland"):
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                yield poly[0]


# The Blue Mountains page
BM_PLACES = [
    # num, name, lon, lat, label dx, label dy, anchor, sub
    (1, "Three Sisters", 150.3123, -33.7320, -30, 70, "end", "Echo Point, 25 Mar and 28 May"),
    (2, "Scenic World", 150.3018, -33.7287, -40, -10, "end", "Giant Stairway, 27 May"),
    (3, "Govetts Leap", 150.3108, -33.6283, 40, 40, "start", "Walk and rock pool, 25 Mar"),
    (4, "Anvil Rock", 150.3236, -33.6106, 40, -6, "start", "25 Mar"),
    (5, "Wentworth Falls", 150.3747, -33.7266, 50, 55, "start", "Walk to the bottom, 26 Mar"),
    (6, "Olympian Rock", 150.3420, -33.7240, 26, 150, "start", "Lookout, 26 Mar and 28 May"),
]
BM_TOWNS = [("Blackheath", 150.2850, -33.6350), ("Katoomba", 150.3110, -33.7125),
            ("Leura", 150.3310, -33.7110), ("Wentworth Falls", 150.3740, -33.7095)]
BM_ROAD = [(150.2850, -33.6350), (150.2810, -33.6740), (150.2950, -33.6990),
           (150.3110, -33.7125), (150.3310, -33.7110), (150.3560, -33.7130), (150.3740, -33.7095),
           (150.4100, -33.7160), (150.4700, -33.7300)]
BM_VALLEYS = [("Grose Valley", 150.37, -33.665),
              ("Megalong Valley", 150.230, -33.700)]


def blue_mountains(src):
    W, H = 1600, 1100
    v = View(0, 0, W, H, 150.19, 150.47, -33.598, -33.68)
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="area-map" role="img" '
      f'aria-labelledby="map-title"><title id="map-title">Map of the places I went in the Blue Mountains: '
      f'the Three Sisters, Scenic World, Govetts Leap, Anvil Rock, Wentworth Falls and Olympian Rock</title>')
    a(f'<rect width="{W}" height="{H}" fill="{LAND}"/>')

    def text(x, y, s, size, fill, anchor="middle", weight="normal", family=FONT, extra=""):
        a(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{family}" font-size="{size}" fill="{fill}" '
          f'text-anchor="{anchor}" font-weight="{weight}" stroke="{LAND}" stroke-width="6" '
          f'paint-order="stroke" stroke-linejoin="round" {extra}>{s}</text>')

    for name, lon, lat in BM_VALLEYS:
        x, y = v.xy(lon, lat)
        text(x, y, name, 28, VALLEY, extra='font-style="italic" letter-spacing="2"')

    pts = " ".join("%.1f,%.1f" % v.xy(*p) for p in BM_ROAD)
    a(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>')
    a(f'<polyline points="{pts}" fill="none" stroke="{ROUTE}" stroke-width="6" stroke-linejoin="round" '
      f'stroke-linecap="round" stroke-dasharray="2 14"/>')
    ex, ey = v.xy(150.455, -33.7265)
    text(ex - 10, ey - 112, "To Sydney →", 26, ROUTE, "end", "600")
    text(ex - 10, ey - 82, "1.5–2 hours by car, or the train", 21, MUTED, "end")

    for name, lon, lat in BM_TOWNS:
        x, y = v.xy(lon, lat)
        a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{MUTED}"/>')
        if name == "Blackheath":
            text(x - 16, y + 8, name, 22, MUTED, "end", "600", extra='letter-spacing="1"')
        else:
            text(x + 4, y - 16, name, 22, MUTED, "middle", "600", extra='letter-spacing="1"')

    for num, name, lon, lat, dx, dy, anchor, sub in BM_PLACES:
        x, y = v.xy(lon, lat)
        lx, ly = x + dx, y + dy
        a(f'<a href="#place-{num}" class="map-pin">')
        a(f'<path d="M{x:.1f},{y:.1f} L{lx:.0f},{ly - 10:.0f}" stroke="{MUTED}" stroke-width="1.3" opacity=".6"/>')
        a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#fff" stroke="{ROUTE}" stroke-width="4"/>')
        w = len(name) * 16.5 + 60
        bx = lx + 18 if anchor == "start" else lx - 18
        # Invisible hit area so the whole label is easy to tap.
        hx = lx - 6 if anchor == "start" else lx - w - 6
        a(f'<rect x="{hx:.0f}" y="{ly - 36:.0f}" width="{w + 30:.0f}" height="78" fill="transparent"/>')
        a(f'<circle cx="{bx:.0f}" cy="{ly - 10:.0f}" r="18" fill="{GREEN}"/>')
        a(f'<text x="{bx:.0f}" y="{ly - 2:.0f}" font-family="{FONT}" font-size="22" fill="#fff" '
          f'text-anchor="middle" font-weight="bold">{num}</text>')
        if anchor == "start":
            text(lx + 44, ly, name, 30, INK, "start", "600")
            text(lx + 44, ly + 30, sub, 21, MUTED, "start")
        else:
            text(lx - 44, ly, name, 30, INK, "end", "600")
            text(lx - 44, ly + 30, sub, 21, MUTED, "end")
        a('</a>')

    # Locator: where this is, relative to Sydney and the coast.
    lx0, ly0, lw, lh = W - 456, 36, 420, 300
    lv = View(lx0, ly0, lw, lh, 149.7, 151.7, -33.05, -33.7)
    a(f'<clipPath id="loc"><rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" rx="12"/></clipPath>')
    a(f'<g clip-path="url(#loc)"><rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="{SEA}"/>')
    d = ""
    for ring in nsw_rings(src):
        if not any(149.5 < p[0] < 152 and -34.6 < p[1] < -32.8 for p in ring):
            continue
        d += "M" + "L".join("%.1f,%.1f" % lv.xy(*p) for p in ring) + "Z"
    a(f'<path d="{d}" fill="{LAND}" stroke="{LAND_EDGE}" stroke-width="2.5" stroke-linejoin="round"/></g>')
    a(f'<rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" rx="12" fill="none" stroke="{LAND_EDGE}" stroke-width="2"/>')
    bx0, by0 = lv.xy(150.19, -33.598)
    bx1, by1 = lv.xy(150.47, -33.757)
    a(f'<rect x="{bx0:.0f}" y="{by0:.0f}" width="{bx1 - bx0:.0f}" height="{by1 - by0:.0f}" fill="{ROUTE}" '
      f'fill-opacity=".12" stroke="{ROUTE}" stroke-width="2.5"/>')
    sx, sy = lv.xy(151.2093, -33.8688)
    a(f'<line x1="{bx1:.0f}" y1="{(by0 + by1) / 2:.0f}" x2="{sx - 8:.0f}" y2="{sy - 4:.0f}" stroke="{ROUTE}" '
      f'stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>')
    a(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="9" fill="#fff" stroke="{ROUTE}" stroke-width="4"/>')
    text(sx - 4, sy + 36, "Sydney", 22, INK, "middle", "600")
    text((bx0 + bx1) / 2, by0 - 10, "This map", 19, ROUTE, "middle", "600")
    tx, ty = lv.xy(151.25, -33.25)
    a(f'<text x="{tx:.0f}" y="{ty:.0f}" font-family="{FONT}" font-size="19" fill="#8fa6ab" '
      f'text-anchor="middle" font-style="italic">Tasman Sea</text>')

    # Title card
    a(f'<rect x="36" y="36" width="540" height="150" rx="14" fill="#fff" opacity=".94"/>')
    a(f'<text x="64" y="90" font-family="{SERIF}" font-size="34" fill="{GREEN}" font-weight="bold">'
      f'My Blue Mountains</text>')
    a(f'<text x="64" y="128" font-family="{FONT}" font-size="22" fill="{MUTED}">'
      f'5 days on two visits, March and May 2026</text>')
    a(f'<text x="64" y="162" font-family="{FONT}" font-size="22" fill="{MUTED}">'
      f'Tap a number to read about that place</text>')
    a("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(here, "..", "img", "area-maps")
    os.makedirs(folder, exist_ok=True)
    dest = os.path.join(folder, "blue-mountains.svg")
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(blue_mountains(sys.argv[1]))
    print("wrote", os.path.normpath(dest), os.path.getsize(dest), "bytes")

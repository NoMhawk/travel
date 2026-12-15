"""One-off (Dec 2026, second pass): reorder the map-first area pages.

Order after the map: the places (with a placeholder where there's no
photo), "Planning it" as icon tiles, "Day by day", then everything else
(days to allow, getting there, costs, weather, verdicts, stays) inside a
separate "The details" panel. The facts move from the title band into the
planning tiles. Usage: python tools/restructure_area_pages.py slug ...
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
V = "20261215d"

ICONS = {
    "time": '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
    "route": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h6a4 4 0 000-8H10a4 4 0 010-8h6"/>',
    "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.2c3 .2 5.5 2.6 5.5 5.8"/>',
    "ticket": '<path d="M3 8a2 2 0 002-2h14a2 2 0 002 2v2a2 2 0 000 4v2a2 2 0 00-2 2H5a2 2 0 00-2-2v-2a2 2 0 000-4z"/><path d="M14 6v12" stroke-dasharray="2 2"/>',
    "cost": '<circle cx="12" cy="12" r="8.5"/><path d="M14.5 9c-.4-1-1.4-1.5-2.5-1.5-1.5 0-2.5.8-2.5 2s1 1.7 2.5 2 2.5.8 2.5 2-1 2-2.5 2c-1.2 0-2.2-.6-2.6-1.6M12 6v1.5M12 16.5V18"/>',
    "weather": '<path d="M7 17a4 4 0 01-.4-8A5.5 5.5 0 0117.3 8.6 3.7 3.7 0 0117 17z"/><path d="M9 20l-1 2M13 20l-1 2M17 20l-1 2"/>',
    "bed": '<path d="M3 18V7M3 14h18v4M21 14v-2a3 3 0 00-3-3h-7v5"/><circle cx="7" cy="11" r="1.8"/>',
}
PH = ('<div class="photo-ph" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M3 18l5-7 4 5 3-4 6 6H3z" fill="none" '
      'stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="16.5" cy="7.5" r="1.8" fill="none" '
      'stroke="currentColor" stroke-width="1.6"/></svg><span>Photo to come</span></div>')


def icon(name):
    return (f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def slugify(t):
    t = re.sub(r"<[^>]+>", "", t).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def tile(ic, label, strong, href=None, p=None):
    inner = f'{icon(ic)}<span class="t-label">{label}</span><strong>{strong}</strong>' + (f"<p>{p}</p>" if p else "")
    if href:
        return f'      <a class="plan-tile" href="{href}">{inner}<span class="t-more">More →</span></a>'
    return f'      <div class="plan-tile">{inner}</div>'


def planning(facts, ids):
    """Tiles from the page's facts list, each linking to the detail section."""
    def h(name):
        return "#" + name if name in ids else None
    labels = [("time", "Time", "days-to-allow"), ("route", "Getting around", "getting-there-and-away"),
              ("people", "Who and where", "where-i-stayed"), ("ticket", "Booked", "day-by-day")]
    tiles = []
    cost_fact = None
    for i, f in enumerate(facts):
        if i < 4:
            ic, lab, target = labels[i]
            tiles.append(tile(ic, lab, f, h(target)))
        else:
            cost_fact = f
    tiles.append(tile("cost", "What it cost", cost_fact or "Every price I paid, in the currency I paid it",
                      h("what-it-really-cost")))
    tiles.append(tile("weather", "If the weather turns", "What I swapped in, and what still ran",
                      h("weather-plan-b") or h("if-it-rains")))
    return "\n".join(tiles)


def restructure(slug):
    path = os.path.join(ROOT, slug, "index.html")
    s = open(path, encoding="utf-8").read()
    if "details-band" in s:
        print(slug, "already done")
        return
    s = re.sub(r"style\.css\?v=[0-9a-z]+", f"style.css?v={V}", s, count=1)
    s = re.sub(r'<script src="/site\.js\?v=[0-9a-z]+"></script>',
               f'<script src="/site.js?v={V}"></script>\n  <script src="/area-page.js?v={V}"></script>', s, count=1)
    s = s.replace('<script src="/area-map.js"></script>', f'<script src="/area-map.js?v={V}"></script>')

    # Places without a photo get a placeholder, so the cards line up.
    s = re.sub(r'(<li class="place) no-photo("[^>]*>)', r"\1\2\n        " + PH.replace("\\", "\\\\"), s)

    # Facts leave the title band.
    facts = []
    chips = re.search(r'\s*<ul class="chips">(.*?)</ul>', s, re.S)
    if chips:
        facts = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r"<li>(.*?)</li>", chips.group(1), re.S)]
        s = s.replace(chips.group(0), "", 1)

    start = s.index("    <h2>The places on the map</h2>")
    end = s.index('    <div id="builder-slot"></div>')
    block = s[start:end]
    parts = re.split(r"\n(?=    <h2>)", block)
    sections = []
    for p in parts:
        title = re.match(r"    <h2>(.*?)</h2>", p).group(1)
        sections.append([title, p.rstrip() + "\n"])

    # The "one of the trips" note moves into the details panel.
    intro = ""
    places = sections[0]
    m = re.search(r"\n\s*<p><em>One of the trips.*?</em></p>\n", places[1], re.S)
    if m:
        intro = m.group(0).strip()
        places[1] = places[1].replace(m.group(0), "\n", 1)

    ids = {slugify(t) for t, _ in sections}
    order_first = ["The places on the map", "Planning it", "Day by day"]
    first = [x for x in sections if x[0] in order_first]
    rest = [x for x in sections if x[0] not in order_first]

    out = [places[1]]
    plan = [x for x in sections if x[0] == "Planning it"]
    if plan:
        out.append(plan[0][1])
    else:
        out.append(f'    <h2 id="planning-it">Planning it</h2>\n    <div class="plan-grid">\n{planning(facts, ids)}\n    </div>\n')
    day = [x for x in first if x[0] == "Day by day"]
    if day:
        out.append(day[0][1].replace("<h2>Day by day</h2>", '<h2 id="day-by-day">Day by day</h2>\n    <p class="section-note">Tap a day to open it and see all its photos.</p>', 1))

    det = ['    <section class="details-band" aria-labelledby="details-title">',
           '      <p class="details-kicker">More detail</p>',
           '      <h2 id="details-title" class="details-title">The details</h2>',
           '      <p class="details-sub">Getting there, what it really cost, the weather, my verdicts and where I stayed.</p>']
    if intro:
        det.append("    " + intro)
    for title, html in rest:
        html = html.replace(f"<h2>{title}</h2>", f'<h2 id="{slugify(title)}">{title}</h2>', 1)
        det.append(html.rstrip())
    det.append("    </section>\n\n")
    out.append("\n".join(det))

    s = s[:start] + "\n".join(out) + s[end:]
    open(path, "w", encoding="utf-8").write(s)
    print(slug, "done:", [t for t, _ in rest])


if __name__ == "__main__":
    for slug in sys.argv[1:]:
        restructure(slug)

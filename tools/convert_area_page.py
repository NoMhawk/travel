"""One-off: move an area page to the map-first layout (Dec 2026).

Usage: python tools/convert_area_page.py sydney gold-coast ...
Title, verdict and facts go into a short title band, then the topographic
map and the numbered places (from tools/area_places.py). The rest of the
page keeps its order. The affiliate note moves to just above "Where I
stayed", and Build your own trip goes to the bottom (#builder-slot).
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from area_places import PLACES  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CSS_V = "20261215c"


def esc(s):
    return html.escape(s, quote=True)


def places_html(slug):
    out = ['    <h2>The places on the map</h2>', '    <ol class="places">']
    for i, (name, lat, lng, side, when, note, photo, day) in enumerate(PLACES[slug], 1):
        cls = "place" if photo else "place no-photo"
        out.append(f'      <li class="{cls}" id="place-{i}" data-n="{i}" data-name="{esc(name)}" data-lat="{lat}" '
                   f'data-lng="{lng}" data-label="{side}" data-note="{esc(when + ". " + note)}">')
        if photo:
            out.append(f'        <img src="../img/{photo}" alt="{esc(name)}" loading="lazy">')
        out.append('        <div>')
        out.append(f'          <h3><span class="n">{i}</span> {esc(name)}</h3>')
        out.append(f'          <p class="when">{esc(when)} · <a href="#day-{day}">read the day</a></p>')
        out.append(f'          <p>{esc(note)}</p>')
        out.append('        </div>')
        out.append('      </li>')
    out.append('    </ol>')
    return "\n".join(out)


def convert(slug):
    path = os.path.join(ROOT, slug, "index.html")
    s = open(path, encoding="utf-8").read()
    if 'class="area-page"' in s:
        print(slug, "already converted")
        return

    # Head: new stylesheet version, Leaflet styles.
    s = re.sub(r'style\.css(\?v=[^"]*)?"', f'style.css?v={CSS_V}"', s, count=1)
    s = s.replace("  <!-- search-appearance -->",
                  '  <link rel="stylesheet" href="/vendor/leaflet/leaflet.css">\n  <!-- search-appearance -->', 1)
    s = s.replace("<body>", '<body class="area-page">', 1)

    hero = re.search(r'\n  <section class="hero-photo".*?</section>\n', s, re.S)
    h1 = re.search(r"<h1>(.*?)</h1>", hero.group(0), re.S).group(1)
    s = s.replace(hero.group(0), "\n", 1)

    main = re.search(r'  <main class="wrap">\n(.*?)\n  </main>', s, re.S)
    body = main.group(1)

    verdict = re.search(r'\s*<div class="verdict">.*?</div>\n', body, re.S)
    facts = re.search(r'\s*<ul class="facts">.*?</ul>\n', body, re.S)
    ad = re.search(r'\s*<p class="ad-note">.*?</p>\n', body, re.S)
    for m in (verdict, facts, ad):
        if m:
            body = body.replace(m.group(0), "\n", 1)
    chips = facts.group(0).strip().replace('<ul class="facts">', '<ul class="chips">') if facts else ""

    # Number the days so place cards can link to them.
    n = [0]

    def day_id(m):
        n[0] += 1
        return f'<div class="day" id="day-{n[0]}">'
    body = re.sub(r'<div class="day">', day_id, body)

    # Affiliate note goes just above where the booking links are.
    if ad:
        note = "\n" + ad.group(0).strip("\n") + "\n"
        if "<h2>Where I stayed</h2>" in body:
            body = body.replace("    <h2>Where I stayed</h2>", "    <h2>Where I stayed</h2>" + note.rstrip("\n"), 1)
        else:
            body = re.sub(r'(\n\s*<p class="trip-nav">)', note.rstrip("\n") + r"\1", body, count=1)

    # Build your own trip near the bottom.
    if '<p class="trip-nav">' in body:
        body = body.replace('    <p class="trip-nav">', '    <div id="builder-slot"></div>\n\n    <p class="trip-nav">', 1)
    else:
        body += '\n    <div id="builder-slot"></div>\n'

    nav = re.search(r'<p class="trip-nav">(.*?)</p>', body, re.S)
    crumbs = '<a href="../index.html#trips">All trips</a>'
    if nav:
        links = re.findall(r'<a href="([^"]+)">([^<]+)</a>', nav.group(1))
        if len(links) == 2:
            crumbs += f' · <a href="{links[0][0]}">← {links[0][1].split(": ", 1)[-1]}</a> · <a href="{links[1][0]}">{links[1][1].split(": ", 1)[-1]} →</a>'
        elif len(links) == 1:
            crumbs += f' · <a href="{links[0][0]}">{links[0][1].split(": ", 1)[-1]} →</a>'

    top = f"""  <main>

    <section class="title-band">
      <div class="wrap">
        <p class="crumbs">{crumbs}</p>
        <h1>{h1}</h1>
        {verdict.group(0).strip() if verdict else ''}
        {chips}
      </div>
    </section>

    <section class="map-band" aria-label="Map of the places I went">
      <div class="wrap">
        <div id="area-map"></div>
        <p class="map-caption">Tap a number or a name for my note on that place. Drag and zoom to explore. Positions are approximate.</p>
      </div>
    </section>

    <div class="wrap">

{places_html(slug)}
"""
    s = s.replace(main.group(0), top + body + "\n    </div>\n  </main>", 1)

    s = s.replace("and every page that has them says so at the top.", "and pages that have them say so next to the links.")
    s = s.replace("<p>All photos on this site are my own, taken on the trip.</p>",
                  "<p>All photos on this site are my own, taken on the trip. Map tiles © Esri and others.</p>")
    s = s.replace('  <script src="/site.js"></script>',
                  '  <script src="/vendor/leaflet/leaflet.js"></script>\n  <script src="/area-map.js"></script>\n'
                  f'  <script src="/site.js?v={CSS_V}"></script>', 1)
    open(path, "w", encoding="utf-8").write(s)
    print(slug, "converted,", len(PLACES[slug]), "places,", n[0], "days")


if __name__ == "__main__":
    for slug in sys.argv[1:]:
        convert(slug)

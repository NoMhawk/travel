"""Turn the Booking.com buttons in the hotel tables into affiliate links.

Reads tools/affiliate-links.json and rewrites every page in place. Safe to run
again: buttons already turned into links are updated, so switching network
(Stay22 to CJ, say) means editing the JSON and rerunning this.

    python tools/apply_affiliate_links.py
"""
import html
import json
import pathlib
import re
import sys
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "tools" / "affiliate-links.json").read_text(encoding="utf-8"))
net, hotels = cfg["network"], cfg["hotels"]

PENDING = '<span class="book pending">Booking.com (link coming)</span>'
LINK_RE = re.compile(r'<a class="book" data-hotel="[^"]*"[^>]*>Booking\.com</a>')
ROW_RE = re.compile(r"<tr>.*?</tr>", re.S)


def hotel_key(row):
    cells = re.findall(r"<td>(.*?)</td>", row, re.S)
    if len(cells) < 2:
        return None
    name = html.unescape(re.sub(r"<[^>]+>", "", cells[1]))
    for key in hotels:
        if name.startswith(key) or key in name:
            return key
    return None


def button(key, campaign):
    url = hotels[key]
    if not url:
        return PENDING
    href = net["booking_template"].format(
        aid=quote(net["aid"]), campaign=quote(campaign), url=quote(url, safe=""))
    return (f'<a class="book" data-hotel="{html.escape(key)}" href="{html.escape(href)}" '
            f'rel="sponsored nofollow noopener" target="_blank">Booking.com</a>')


changed, missing = 0, []
for page in sorted(ROOT.glob("*/index.html")):
    text = page.read_text(encoding="utf-8")
    campaign = page.parent.name.replace("-", "_")

    def fix_row(m):
        row = m.group(0)
        if PENDING not in row and not LINK_RE.search(row):
            return row
        key = hotel_key(row)
        if key is None:
            missing.append(f"{page.parent.name}: {re.sub('<[^>]+>', ' ', row)[:80]}")
            return row
        new = button(key, campaign)
        return LINK_RE.sub(lambda _: new, row.replace(PENDING, new))

    new_text = ROW_RE.sub(fix_row, text)
    if new_text != text:
        page.write_text(new_text, encoding="utf-8")
        changed += 1

print(f"Updated {changed} pages.")
for m in missing:
    print("No hotel match:", m)
sys.exit(1 if missing else 0)

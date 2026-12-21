#!/usr/bin/env python3
"""Generate per-event SEO/share pages + sitemap for MMA Bridge.

GitHub Pages serves static files only, so event-review.html?id=... has one
generic OG card for every event. This writes events/<id>.html — a tiny page
with the event's real title/poster in OG/Twitter/canonical meta that
redirects humans to the live event-review page — plus a fresh sitemap.xml
covering static pages and every event.

Run from repo root after events.json changes (wire into ufc-sync workflow):
    python3 scripts/generate-seo-pages.py
"""
import html
import json
import os
from datetime import date

BASE = "https://mmabridge.com"
STATIC_PAGES = [
    ("index.html", "1.0", "daily"), ("reviews.html", "0.9", "daily"),
    ("events.html", "0.8", "daily"), ("picks.html", "0.8", "daily"),
    ("leaderboard.html", "0.7", "daily"), ("pfp.html", "0.7", "weekly"),
    ("results.html", "0.7", "weekly"), ("fantasy.html", "0.6", "weekly"),
    ("about.html", "0.4", "monthly"),
]
# NOTE: lucas.html deliberately omitted (Lucas Bot being removed).

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title} — Rate the Card | MMA Bridge</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title} — Rate the Card | MMA Bridge">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{poster}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} — Rate the Card | MMA Bridge">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{poster}">
<meta http-equiv="refresh" content="0;url={target}">
<script>location.replace({target_js});</script>
</head>
<body><p>Opening <a href="{target}">{title} on MMA Bridge</a>…</p></body>
</html>
"""


def main():
    with open("events.json", encoding="utf-8") as f:
        events = json.load(f)
    os.makedirs("events", exist_ok=True)
    today = date.today().isoformat()
    urls = [(f"{BASE}/{p}", today, pri, freq) for p, pri, freq in STATIC_PAGES]

    for ev in events:
        eid, name = ev.get("id"), ev.get("name")
        if not eid or not name:
            continue
        target = f"{BASE}/event-review.html?id={eid}"
        canonical = f"{BASE}/events/{eid}.html"
        main_event = ""
        card = ev.get("mainCard") or []
        if card and card[0].get("a") and card[0].get("b"):
            main_event = f"{card[0]['a']} vs {card[0]['b']}. "
        desc = (f"{main_event}Rate and review {name} on MMA Bridge — "
                f"Letterboxd for MMA. Community ratings, picks and Fight of the Night votes.")
        page = PAGE.format(
            title=html.escape(name), desc=html.escape(desc),
            canonical=canonical, target=target,
            target_js=json.dumps(target),
            poster=html.escape(ev.get("poster") or f"{BASE}/images/mma-bridge-logo.png"),
        )
        with open(f"events/{eid}.html", "w", encoding="utf-8") as f:
            f.write(page)
        urls.append((canonical, ev.get("isoDate") or today, "0.8", "weekly"))

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, pri, freq in urls:
        lines.append(f"  <url><loc>{html.escape(loc)}</loc><lastmod>{lastmod}</lastmod>"
                     f"<priority>{pri}</priority><changefreq>{freq}</changefreq></url>")
    lines.append("</urlset>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {len(urls)} sitemap URLs, {len(events)} event pages.")


if __name__ == "__main__":
    main()

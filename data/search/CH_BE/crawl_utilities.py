#!/usr/bin/env python3
"""Fetch the website of each Bern municipality's water supply (URL from the AWA supply list) and keep the sentences
that say where the water comes from — "Herkunft", Quellwasser, Grundwasser, Seewasser, See, Brunnen, Fassung.

Nothing is downloaded into the repository: pages go to /tmp/opencode/sites/, and the script prints a report with, per
municipality, the URL and the matching sentences, which are then read by hand and quoted in the CSV.

Usage: python3 crawl_utilities.py [max_municipalities]
Output: /tmp/opencode/sites/report.txt (and one .txt per municipality)
"""
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse

import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/opencode/sites")
OUT.mkdir(parents=True, exist_ok=True)
HEAD = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}
KEY = re.compile(r"(Herkunft|Quellwasser|Quellfassung|Grundwasser|Seewasser|Seewasserwerk|Trinkwasser|Wasserfassung|"
                 r"Pumpwerk|Brunnenfeld|Grundwasservorkommen|eau potable|eau de source|nappe phréatique|lac)", re.I)
LINK = re.compile(r"(wasser|trinkwasser|versorgung|eau|water|umwelt|energie)", re.I)


def text_of(html):
    h = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>", "\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    h = (h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&auml;", "ä").replace("&ouml;", "ö")
         .replace("&uuml;", "ü").replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
         .replace("&szlig;", "ss").replace("&quot;", '"').replace("&#39;", "'").replace("&eacute;", "é")
         .replace("&egrave;", "è").replace("&agrave;", "à").replace("&ccedil;", "ç"))
    h = re.sub(r"[ \t\xa0]+", " ", h)
    return "\n".join(l.strip() for l in h.splitlines() if l.strip())


def get(url, timeout=20):
    try:
        r = requests.get(url, timeout=timeout, headers=HEAD, verify=False)
        if r.status_code == 200 and "text/html" in r.headers.get("content-type", "html"):
            return r.text
    except Exception:
        return None
    return None


def sentences(txt):
    parts = re.split(r"(?<=[.!?])\s+|\n", txt)
    return [p.strip() for p in parts if KEY.search(p) and 40 < len(p.strip()) < 400]


def one(row):
    muni, base = row
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", muni)
    f = OUT / f"{safe}.txt"
    if f.exists():
        return safe
    cands = [base if base.startswith("http") else "https://" + base,
             base if base.startswith("http") else "http://" + base]
    slug = re.sub(r"[^a-z0-9]", "", muni.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue"))
    cands += [f"https://www.{slug}.ch", f"https://{slug}.ch"]
    urls = []
    for u in cands:
        h = get(u)
        if h:
            urls.append((u, h))
            break
    if urls:
        base_url, html = urls[0]
        links = []
        for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', html, flags=re.S | re.I):
            href, label = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
            if LINK.search(href) or LINK.search(label):
                links.append(urljoin(base_url, href))
        seen, keep = set(), []
        for l in links:
            if l not in seen and urlparse(l).netloc == urlparse(base_url).netloc:
                seen.add(l)
                keep.append(l)
        for l in keep[:6]:
            hh = get(l)
            if hh:
                urls.append((l, hh))
            if len(urls) >= 9:
                break
    out = []
    for u, h in urls:
        s = sentences(text_of(h))
        if s:
            out.append(f"### {u}\n" + "\n".join(f"- {x}" for x in s[:12]))
    f.write_text("\n\n".join(out) if out else "(nothing found)\n", encoding="utf-8")
    return safe


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    m = pd.read_csv(HERE / "municipalities.csv", dtype={"LAU_ID": str})
    m = m[m.POP_2021 > 0].sort_values("POP_2021", ascending=False).head(n)
    awa = pd.read_csv(HERE / "awa_supplies_ch_be.csv", dtype=str).fillna("")
    key = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue"))
    awa["k"] = awa.place.map(key)
    m["k"] = m.LAU_NAME.map(key)
    j = m.merge(awa[["k", "supply", "url"]].drop_duplicates("k"), on="k", how="left")
    j = j[j.url.notna() & (j.url != "")]
    print(len(j), "municipalities with a utility website;", m.POP_2021.sum(), "in the top", n)
    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(one, [(a, b) for a, b in zip(j.LAU_NAME, j.url) if isinstance(b, str)]))
    print("done")


if __name__ == "__main__":
    main()

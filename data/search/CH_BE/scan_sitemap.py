#!/usr/bin/env python3
"""Discovery helper: read a site's sitemap, pick the URLs about drinking water, and keep the sentences
about where the water comes from.  Many Bern commune sites (GOViS, TYPO3, WordPress) publish a
sitemap.xml even when their navigation is JavaScript-only.

usage: python3 scan_sitemap.py targets.txt     # "<home-url> # <municipality> <population>"
Writes /tmp/opencode/chbe2/sitemap_scan.txt; nothing is committed.
"""
import hashlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

CACHE = Path("/tmp/opencode/chbe2/pages")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research"}
WANT = re.compile(r"versorgung|entsorgung|umwelt|werke|bauwesen|wasser|trinkwasser|eau[-_ ]?potable|/eau|water|brunnen|quelle", re.I)
SENT = re.compile(r"quelle|quellwasser|grundwasser|seewasser|herkunft|fassung|pumpwerk|nappe|captage|"
                  r"source|eau du lac|provient|stammt|trinkwasser", re.I)


def get(url):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if f.exists() and f.stat().st_size > 200:
        return f.read_text(encoding="utf-8", errors="replace"), "cache"
    r = requests.get(url, timeout=20, headers=UA, allow_redirects=True)
    f.write_text(r.text, encoding="utf-8", errors="replace")
    return r.text, str(r.status_code)


def text_of(h):
    h = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>|</div>|</tr>|</td>", "\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    for a, b in [("&nbsp;", " "), ("&amp;", "&"), ("&auml;", "ä"), ("&ouml;", "ö"), ("&uuml;", "ü"),
                 ("&Auml;", "Ä"), ("&Ouml;", "Ö"), ("&Uuml;", "Ü"), ("&szlig;", "ss"),
                 ("&eacute;", "é"), ("&egrave;", "è"), ("&agrave;", "à"), ("&quot;", '"')]:
        h = h.replace(a, b)
    return re.sub(r"[ \t]+", " ", h)


def scan(item):
    home, name, pop = item
    out = [f"\n===== {name} ({pop})  {home}"]
    roots = [urljoin(home, "/sitemap.xml")]
    urls = []
    for sm in roots:
        try:
            h, st = get(sm)
        except Exception as e:  # noqa: BLE001
            out.append(f"  sitemap {sm} FAILED {e}")
            continue
        if st == "404" or "<" not in h[:200]:
            continue
        subs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", h)
        if any(s.endswith(".xml") for s in subs):
            for s in subs[:6]:
                try:
                    h2, _ = get(s)
                    subs += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", h2)
                except Exception:  # noqa: BLE001
                    pass
        urls += subs
    hits = [u for u in dict.fromkeys(urls) if WANT.search(urlparse(u).path)]
    out.append(f"  sitemap urls: {len(set(urls))}, water-ish: {len(hits)}")
    for u in hits[:4]:
        try:
            hh, st2 = get(u)
        except Exception as e:  # noqa: BLE001
            out.append(f"  -- {u} FAILED {e}")
            continue
        t = text_of(hh)
        keep = []
        for l in t.splitlines():
            l = re.sub(r"\s+", " ", l).strip()
            if 30 < len(l) < 500 and SENT.search(l):
                keep.append(l)
        if keep:
            out.append(f"  -- {u} [{st2}]")
            out += [f"     {l}" for l in keep[:6]]
    return "\n".join(out)


def main():
    items = []
    for line in Path(sys.argv[1]).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        url, _, rest = line.partition("#")
        name, _, pop = rest.strip().partition(" ")
        items.append((url.strip(), name, pop))
    with ThreadPoolExecutor(max_workers=5) as pool:
        txt = "\n".join(pool.map(scan, items))
    Path("/tmp/opencode/chbe2/sitemap_scan.txt").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()

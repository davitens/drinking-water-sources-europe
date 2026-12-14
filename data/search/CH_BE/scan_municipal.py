#!/usr/bin/env python3
"""Discovery helper: for a list of municipality websites, find the drinking-water page(s) and keep the
sentences about the origin of the water.

usage:  python3 scan_municipal.py targets.txt        # lines: "<url> # <municipality> <population>"
Writes /tmp/opencode/chbe2/scan.txt and prints the same; nothing is committed.
"""
import hashlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin

import requests

CACHE = Path("/tmp/opencode/chbe2/pages")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research"}
LINK = re.compile(r"wasser|trinkwasser|eau potable|eau-|/eau|water|werk|qualit|herkunft", re.I)
SENT = re.compile(r"quelle|quellwasser|grundwasser|seewasser|see |herkunft|fassung|pumpwerk|"
                  r"nappe|captage|source|eau du lac|distribution d'eau", re.I)


def get(url):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if f.exists() and f.stat().st_size > 500:
        return f.read_text(encoding="utf-8", errors="replace"), "cache"
    r = requests.get(url, timeout=30, headers=UA, allow_redirects=True)
    f.write_text(r.text, encoding="utf-8", errors="replace")
    return r.text, str(r.status_code)


def text_of(h):
    h = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>|</div>|</tr>|</td>", "\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    for a, b in [("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&#39;", "'"),
                 ("&auml;", "ä"), ("&ouml;", "ö"), ("&uuml;", "ü"), ("&Auml;", "Ä"),
                 ("&Ouml;", "Ö"), ("&Uuml;", "Ü"), ("&szlig;", "ss"), ("&eacute;", "é"),
                 ("&egrave;", "è"), ("&agrave;", "à"), ("&laquo;", "«"), ("&raquo;", "»")]:
        h = h.replace(a, b)
    h = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), h)
    return h


def scan_one(item):
    url, name, pop = item
    out = [f"\n===== {name} ({pop})  {url}"]
    try:
        h, st = get(url)
    except Exception as e:  # noqa: BLE001
        out.append(f"  HOME FAILED: {e}")
        return "\n".join(out)
    cands = []
    for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', h, re.S | re.I):
        href, label = m.group(1), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2))).strip()
        if href.startswith(("mailto:", "javascript:", "tel:")):
            continue
        if LINK.search(label) or LINK.search(href):
            u = urljoin(url, href)
            if u not in cands:
                cands.append(u)
    out.append(f"  home {st}, {len(cands)} candidate links")
    for u in cands[:6]:
        try:
            hh, st2 = get(u)
        except Exception as e:  # noqa: BLE001
            out.append(f"  -- {u} FAILED {e}")
            continue
        t = text_of(hh)
        hits = []
        for l in t.splitlines():
            l = re.sub(r"\s+", " ", l).strip()
            if 30 < len(l) < 500 and SENT.search(l):
                hits.append(l)
        if hits:
            out.append(f"  -- {u} [{st2}]")
            for l in hits[:8]:
                out.append(f"     {l}")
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
        txt = "\n".join(pool.map(scan_one, items))
    Path("/tmp/opencode/chbe2/scan.txt").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()

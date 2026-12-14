#!/usr/bin/env python3
"""Discovery helper: fetch a page, keep the sentences that talk about where the drinking water
comes from. Writes only to /tmp/opencode/chbe2/pages/ (never committed).

usage: python3 dig_page.py <url> [<url> ...]
"""
import hashlib
import re
import sys
from pathlib import Path

import requests

CACHE = Path("/tmp/opencode/chbe2/pages")
CACHE.mkdir(parents=True, exist_ok=True)
KEY = re.compile(r"quelle|quellwasser|grundwasser|seewasser|see |herkunft|trinkwasser|fassung|"
                 r"pumpwerk|water.?capt|nappe|sources?", re.I)


def text_of(h):
    h = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>|</div>|</tr>", "\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    h = (h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
          .replace("&#39;", "'").replace("&laquo;", "«").replace("&raquo;", "»")
          .replace("&auml;", "ä").replace("&ouml;", "ö").replace("&uuml;", "ü")
          .replace("&Auml;", "Ä").replace("&Ouml;", "Ö").replace("&Uuml;", "Ü")
          .replace("&szlig;", "ss").replace("&eacute;", "é").replace("&egrave;", "è"))
    h = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), h)
    return re.sub(r"[ \t]+", " ", h)


def get(url):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".txt")
    if f.exists():
        return f.read_text(encoding="utf-8")
    r = requests.get(url, timeout=45, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
    t = text_of(r.text)
    f.write_text(f"URL: {url}\nSTATUS: {r.status_code}\n\n{t}", encoding="utf-8")
    return f.read_text(encoding="utf-8")


for url in sys.argv[1:]:
    try:
        t = get(url)
    except Exception as e:  # noqa: BLE001
        print(f"\n##### {url}\nFETCH FAILED: {e}")
        continue
    status = re.search(r"STATUS: (\d+)", t).group(1)
    print(f"\n##### {url}  [{status}]")
    lines = [re.sub(r"\s+", " ", l).strip() for l in t.splitlines()]
    for l in lines:
        if 25 < len(l) < 600 and KEY.search(l):
            print("  -", l)

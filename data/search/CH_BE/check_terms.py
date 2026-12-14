#!/usr/bin/env python3
"""Discovery helper: try to open a site's Impressum / mentions légales and print the copyright or
licence sentence, so that a reuse row can be written with a real quote.

usage: python3 check_terms.py <url> [<url> ...]
Nothing is committed.
"""
import re
import sys
from urllib.parse import urlparse

import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research"}
PATHS = ["/impressum", "/impressum/", "/impressum.html", "/de/impressum", "/de/impressum/",
         "/mentions-legales", "/mentions-legales/", "/fr/mentions-legales", "/legal", "/legals",
         "/rechtliches", "/nutzungsbedingungen", "/disclaimer"]
KEY = re.compile(r"urheberrecht|copyright|©|rechte vorbehalten|droits réservés|tous droits|"
                 r"reproduction|wiedergabe|vervielfältigung|zustimmung|lizenz|licence|"
                 r"quelle|source", re.I)


def text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", h)
    h = re.sub(r"<[^>]+>", " ", h)
    h = (h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&laquo;", "«")
          .replace("&raquo;", "»").replace("&auml;", "ä").replace("&ouml;", "ö")
          .replace("&uuml;", "ü").replace("&szlig;", "ss").replace("&eacute;", "é"))
    return re.sub(r"[ \t]+", " ", h)


for url in sys.argv[1:]:
    p = urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    candidates = [root + path for path in PATHS]
    # the footer link is often not at a guessed path: read the home page and follow it
    try:
        home = requests.get(root, timeout=20, headers=UA).text
        for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>([^<]{0,60})</a>', home, re.I):
            href, label = m.group(1), m.group(2)
            if re.search(r"impressum|mentions|legal|rechtlich|disclaimer|nutzung|cgu", href + " " + label, re.I):
                u = href if href.startswith("http") else root + "/" + href.lstrip("/")
                if u not in candidates:
                    candidates.append(u)
    except Exception:  # noqa: BLE001
        pass
    found = False
    for cu in candidates:
        try:
            r = requests.get(cu, timeout=20, headers=UA)
        except Exception:  # noqa: BLE001
            continue
        if r.status_code != 200 or len(r.text) < 500:
            continue
        hits = [re.sub(r"\s+", " ", l).strip() for l in text(r.text).splitlines()]
        hits = [l for l in hits if 40 < len(l) < 700 and KEY.search(l)]
        if hits:
            print(f"\n### {cu}")
            for l in hits[:6]:
                print("   ", l)
            found = True
            break
    if not found:
        print(f"\n### {root}  — no Impressum found")

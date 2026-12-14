#!/usr/bin/env python3
"""Scan one municipal site for pages that state where its drinking water comes from.

Discovery only: it lists the pages whose text contains the origin keywords, with the sentence, so
the researcher can then open the one page that matters and quote it. Works for both i-web CMS sites
(navigation JSON -> content ids) and ordinary sites (sitemap.xml -> urls).

    python data/search/CH_SH/scan.py https://hallau.ch
"""
import re
import subprocess
import sys
from urllib.parse import urljoin, urlparse

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
PAGE_WORDS = ["wasser", "trinkwasser", "versorg", "quelle", "brunnen", "werk"]
HIT = re.compile(r"(herkunft|quellwasser|quellfassung|grundwasser|seewasser|see ?wasser|pumpwerk|"
                 r"brunnenstube|wasserfassung|aus dem (see|rhein)|vom (see|rhein)|bez(e|ü)g|"
                 r"uferfiltrat|aufbereitet)", re.I)


def get(url):
    r = subprocess.run(["curl", "-skL", "--max-time", "40", "-A", UA, url],
                       capture_output=True, text=True, errors="replace")
    return r.stdout or ""


def text(html):
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = re.sub(r"&nbsp;?", " ", t).replace("&amp;", "&")
    t = re.sub(r"&(auml|ouml|uuml|Auml|Ouml|Uuml);",
               lambda m: {"auml": "ä", "ouml": "ö", "uuml": "ü",
                          "Auml": "Ä", "Ouml": "Ö", "Uuml": "Ü"}[m.group(1)], t)
    t = re.sub(r"&(szlig|quot|laquo|raquo|ndash|mdash|#\d+);", lambda m: {"szlig": "ß", "quot": '"',
               "laquo": '"', "raquo": '"', "ndash": "-", "mdash": "-"}.get(m.group(1), " "), t)
    return re.sub(r"\s+", " ", t)


def main():
    base = sys.argv[1]
    host = urlparse(base).netloc
    home = get(base)
    urls = set()
    pairs = set(re.findall(r'\{"contentid":"(\d+)","label":"((?:[^"\\]|\\.)*)"\}', home))
    if not pairs:
        pairs = set(re.findall(r'\{\\"contentid\\":\\"(\d+)\\",\\"label\\":\\"((?:[^"\\]|\\.)*?)\\"\}', home))
    for i, lb in pairs:
        if any(w in lb.lower() for w in PAGE_WORDS):
            urls.add(f"https://{host}/CMS/Webseite/x-{i}-DE.html")
    for sm in ("/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml"):
        x = get(urljoin(base, sm))
        for u in re.findall(r"<loc>([^<]+)</loc>", x):
            if re.search(r"wasser|trink|versorg|quelle|brunnen", u, re.I):
                urls.add(u.strip())
        if urls and sm != "/sitemap.xml":
            break
    if not urls:
        for u in re.findall(r'href="([^"]+)"', home):
            if re.search(r"wasser|trink|versorg|quelle", u, re.I):
                urls.add(urljoin(base, u))
    print(f"# {base}: {len(urls)} candidate pages", file=sys.stderr)
    for u in sorted(urls)[:14]:
        t = text(get(u))
        hits = [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if HIT.search(s)]
        if hits:
            print(f"\n== {u}")
            for h in hits[:4]:
                print("   ", h[:400])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Print the first results (title + URL) of a DuckDuckGo query.

Only used to FIND candidate pages; every URL cited in the CSV is opened and read
separately (the search-result page itself is never cited).

    python data/search/CH_JU/ddg.py "Courroux eau potable provenance"
"""
import re
import sys
import urllib.parse
import urllib.request

q = " ".join(sys.argv[1:])
url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q)
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
items = re.findall(r'<a rel="nofollow" class="result__a" href="([^"]+)"[^>]*>(.*?)</a>', html)
for href, title in items[:12]:
    href = urllib.parse.unquote(re.sub(r"^//duckduckgo\.com/l/\?uddg=", "", href))
    href = href.split("&amp;rut=")[0]
    title = re.sub(r"<[^>]+>", "", title)
    print(f"{title.strip()[:110]}\n  {href}")

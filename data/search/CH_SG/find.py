#!/usr/bin/env python3
"""Search the web for a municipality's water supply pages and print the candidate links.

    python data/search/CH_SG/find.py "Wil (SG)" "Widnau" ...

Read-only helper: nothing is written. DuckDuckGo HTML endpoint; the pages it returns are opened separately with
`probe.py`, because a search snippet is never evidence.
"""
import sys
import time
import urllib.parse

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


def search(q, n=8):
    r = requests.post("https://html.duckduckgo.com/html/", data={"q": q}, timeout=45,
                      headers={"User-Agent": UA})
    out = []
    for m in __import__("re").finditer(
            r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', r.text, __import__("re").S):
        url = urllib.parse.unquote(m.group(1))
        url = url.split("uddg=", 1)[1].split("&rut=", 1)[0] if "uddg=" in url else url
        title = __import__("re").sub(r"<[^>]+>", "", m.group(2))
        out.append((url, title))
        if len(out) >= n:
            break
    return out


def main():
    for name in sys.argv[1:]:
        print(f"\n### {name}")
        for q in (f"{name} Wasserversorgung Trinkwasser Herkunft",
                  f"{name} Trinkwasser Qualität Quelle Grundwasser Seewasser"):
            try:
                for u, t in search(q):
                    print("  ", u, "|", t)
            except Exception as e:                                # noqa: BLE001
                print("  search failed:", e)
            time.sleep(1.5)


if __name__ == "__main__":
    main()

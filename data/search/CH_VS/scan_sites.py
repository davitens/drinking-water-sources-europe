#!/usr/bin/env python3
"""Find the drinking-water pages of Valais commune and utility websites.

    python data/search/CH_VS/scan_sites.py MARTIGNY MONTHEY ...

For each name a few candidate hosts are tried (the name, with and without hyphens, with www.); sitemap.xml and the
home page are read and every URL whose path segment mentions water is printed. Discovery only: each page is opened
and read with probe.py before anything is quoted in the CSV.
"""
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
SEG = re.compile(r"(^|[/_.\-])(eau|eaux|wasser|water|source|sources|captage|quell|brunnen|trink|fontaine|"
                 r"qualit|reseau|versorgung)", re.I)
BAD = re.compile(r"ressources|nouveau|bureau|chateau|beauty|niveau|renouvel|eau-de-vie|waterproof|"
                 r"wasserburg|waterloo|bordeaux|beaute|quebec|aquarium|eau-energie-environnement$", re.I)


def get(url, timeout=25):
    return requests.get(url, timeout=timeout, headers={"User-Agent": UA}, allow_redirects=True)


def hosts(name):
    base = re.sub(r"\s*\(.*?\)", "", name).lower().strip()
    base = (base.replace(" ", "-").replace("'", "-").replace("è", "e").replace("é", "e")
            .replace("ô", "o").replace("î", "i").replace("ç", "c").replace("ä", "a").replace("ü", "u"))
    out = [f"{base}.ch", f"www.{base}.ch", f"{base.replace('-', '')}.ch"]
    return list(dict.fromkeys(out))


def main():
    for name in sys.argv[1:]:
        print(f"\n######## {name}")
        for h in hosts(name):
            try:
                r = get("https://" + h + "/")
            except Exception:  # noqa: BLE001
                continue
            if r.status_code >= 400 or len(r.text) < 300:
                continue
            print(f"  host: {r.url} [{r.status_code}] {len(r.text)}b")
            found = set()
            for sm in ("sitemap.xml", "sitemap_index.xml", "sitemap-index.xml", "wp-sitemap.xml"):
                try:
                    s = get(r.url.rstrip("/") + "/" + sm)
                    if s.status_code == 200 and "<" in s.text:
                        locs = re.findall(r"<loc>(.*?)</loc>", s.text) or re.findall(r"https?://[^<\s]+", s.text)
                        found |= {u for u in locs if SEG.search(u) and not BAD.search(u)}
                except Exception:  # noqa: BLE001
                    pass
            found |= {u for u in re.findall(r'href="([^"#]+)"', r.text)
                      if SEG.search(u) and not BAD.search(u)}
            for u in sorted(found)[:15]:
                print("   ", u)
            break


if __name__ == "__main__":
    main()

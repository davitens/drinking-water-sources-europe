#!/usr/bin/env python3
"""Fetch a commune/utility web page and print the sentences that talk about the origin of the drinking water.

    python data/search/CH_VD/probe.py URL [URL ...]
    python data/search/CH_VD/probe.py --links URL      # also list candidate links on the page

Read-only helper: nothing is written to disk. Used while searching; the wording that is finally quoted in the CSV
is re-checked on the live page.
"""
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
KEYS = ("provient", "provenance", "origine", "captage", "source", "sources", "nappe", "phréatique", "puits",
        "lac ", "Léman", "eau du lac", "eau potable", "approvisionnement", "Grundwasser", "Quell", "See",
        "Trinkwasser", "pompage", "galerie", "forage", "fontaine")


def text(url, timeout=45):
    r = requests.get(url, timeout=timeout, headers={"User-Agent": UA, "Accept-Language": "fr-CH,fr;q=0.9,en;q=0.7"})
    html = r.text
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", html)
    t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"').replace("&#039;", "'") \
         .replace("&rsquo;", "'").replace("&eacute;", "é").replace("&agrave;", "à").replace("&egrave;", "è")
    t = re.sub(r"\s+", " ", t)
    return r.status_code, t


def main():
    args = sys.argv[1:]
    show_links = "--links" in args
    urls = [a for a in args if a != "--links"]
    for u in urls:
        print(f"\n=== {u}")
        try:
            code, t = text(u)
        except Exception as e:
            print("  FAILED", e)
            continue
        print(f"  status {code} | {len(t)} chars")
        hits = 0
        for m in re.finditer(r"[^.]{0,240}(?:%s)[^.]{0,240}\." % "|".join(KEYS), t):
            s = m.group(0).strip()
            if len(s) < 40:
                continue
            print("  *", s[:500])
            hits += 1
            if hits >= 12:
                break
        if show_links:
            links = sorted(set(re.findall(r'href="([^"]*(?:eau|water|wasser|environnement|services-?industriels)[^"]*)"',
                                          requests.get(u, headers={"User-Agent": UA}, timeout=45).text, re.I)))
            print("  links:", *links[:40], sep="\n    ")


if __name__ == "__main__":
    main()

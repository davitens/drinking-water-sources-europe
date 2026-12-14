#!/usr/bin/env python3
"""Fetch a Valais commune/utility page and print the sentences that talk about the origin of the drinking water.

    python data/search/CH_VS/probe.py URL [URL ...]
    python data/search/CH_VS/probe.py --links URL      # also list candidate links on the page
    python data/search/CH_VS/probe.py --sitemap URL    # list water-related URLs of the site's sitemap

Read-only helper: nothing is written to disk. Used while searching; the wording that is finally quoted in the CSV is
re-checked on the live page. For hosts that refuse this machine, prefix the URL with https://r.jina.ai/ (text reader);
the CSV notes say when a page was read that way.
"""
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
KEYS = ("provenance", "provient", "origine", "captage", "source", "sources", "nappe", "phréatique", "puits",
        "lac ", "Léman", "eau du lac", "eau potable", "approvisionnement", "Grundwasser", "Quell", "See",
        "Trinkwasser", "pompage", "galerie", "forage", "fontaine", "réservoir", "filtration", "Rhône", "Rhone",
        "Gewässer", "Wasserfassung", "Brunnenstube", "percent", "pour cent", "Prozent", "Anteil", "dureté")


def text(url, timeout=60):
    full = url if url.startswith("https://r.jina.ai/") else url
    r = requests.get(full, timeout=timeout,
                     headers={"User-Agent": UA, "Accept-Language": "fr-CH,fr;q=0.9,de;q=0.8,en;q=0.6"})
    html = r.text
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", html)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&#039;", "'"), ("&rsquo;", "'"),
                 ("&eacute;", "é"), ("&agrave;", "à"), ("&egrave;", "è"), ("&ecirc;", "ê"),
                 ("&ocirc;", "ô"), ("&icirc;", "î"), ("&ucirc;", "û"), ("&ccedil;", "ç"),
                 ("&auml;", "ä"), ("&ouml;", "ö"), ("&uuml;", "ü"), ("&szlig;", "ss")):
        t = t.replace(a, b)
    t = re.sub(r"\s+", " ", t)
    return r.status_code, t


def sentences(t, n=16):
    out = []
    for m in re.finditer(r"[^.\n]{0,280}(?:%s)[^.\n]{0,280}\." % "|".join(KEYS), t):
        s = re.sub(r"\s+", " ", m.group(0)).strip()
        if len(s) < 40:
            continue
        out.append(s[:600])
        if len(out) >= n:
            break
    return out


def links(url):
    r = requests.get(url, timeout=45, headers={"User-Agent": UA})
    return sorted({u for u in re.findall(r'href="([^"]+)"', r.text)
                   if re.search(r"eau|wasser|water|source|quell|brunnen|captage|trink", u, re.I)})


def sitemap(url):
    r = requests.get(url, timeout=45, headers={"User-Agent": UA})
    locs = re.findall(r"<loc>(.*?)</loc>", r.text)
    if not locs:
        locs = re.findall(r"https?://[^<\s]+", r.text)
    return sorted({u for u in locs
                   if re.search(r"eau|wasser|water|source|quell|brunnen|captage|trink|qualit", u, re.I)})


def main():
    args = sys.argv[1:]
    if "--sitemap" in args:
        for u in [a for a in args if a != "--sitemap"]:
            print(f"\n=== sitemap {u}")
            try:
                for l in sitemap(u):
                    print(" ", l)
            except Exception as e:  # noqa: BLE001
                print("  ERR", e)
        return
    show_links = "--links" in args
    for u in [a for a in args if a != "--links"]:
        print(f"\n=== {u}")
        try:
            code, t = text(u)
            print(f"[{code}] {len(t)} chars")
            for s in sentences(t):
                print("  *", s)
            if show_links:
                for l in links(u):
                    print("   link:", l)
        except Exception as e:  # noqa: BLE001
            print("  ERR", e)


if __name__ == "__main__":
    main()

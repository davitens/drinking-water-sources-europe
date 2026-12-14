#!/usr/bin/env python3
"""Probe common water-page paths on a municipality site and report the ones that load
and mention a source (Grundwasser/Quellwasser/Seewasser/Trinkwasser).

Usage: python3 probe_paths.py <domain> [<domain> ...]
Discovery only: every printed URL was fetched and its content inspected.
"""
import re
import sys

import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
PATHS = ["/wasser", "/wasserversorgung", "/trinkwasser", "/verwaltung/wasserversorgung",
         "/dienstleistungen/wasserversorgung", "/leben/wasserversorgung",
         "/unsere-gemeinde/wasserversorgung", "/verwaltung/wasser", "/versorgung/wasser",
         "/angebote/wasserversorgung", "/gemeinde/wasserversorgung", "/de/wasserversorgung",
         "/wasser/trinkwasser", "/infrastruktur/wasserversorgung"]
KEYS = ("grundwasser", "quellwasser", "seewasser", "trinkwasser", "wasserfassung")


def main():
    for d in sys.argv[1:]:
        base = ("https://" + d) if not d.startswith("http") else d
        print(f"### {d}")
        for p in PATHS:
            try:
                r = requests.get(base.rstrip("/") + p, headers=UA, timeout=10, allow_redirects=True)
            except Exception:
                continue
            if r.status_code != 200 or len(r.content) < 800:
                continue
            t = re.sub(r"<[^>]+>", " ", r.text).lower()
            hits = [k for k in KEYS if k in t]
            if hits:
                print(f"   200 {r.url[:150]} {len(r.content)} {hits}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fetch a page and print the sentences that contain any of the given words (CH-UR helper).

    python3 data/search/CH_UR/check.py <url> <word> [<word> ...]

Uses getpage.py's fetch (direct, then the r.jina.ai text proxy) and its /tmp cache. Nothing is written to the
repository; use it to re-open a URL before quoting it in CH_UR.csv.
"""
import re
import sys

from getpage import fetch


def sentences(txt, words):
    txt = re.sub(r"\s+", " ", txt)
    out = []
    for m in re.finditer(r"[^.!?\n]{0,300}", txt):
        s = m.group(0).strip()
        if s and any(w.lower() in s.lower() for w in words):
            out.append(s)
    seen, res = set(), []
    for s in out:
        if s not in seen:
            seen.add(s)
            res.append(s)
    return res


def main():
    url, words = sys.argv[1], sys.argv[2:] or ["wasser"]
    txt, how = fetch(url)
    print(f"# {url}  ({how}, {len(txt)} chars)", file=sys.stderr)
    for s in sentences(txt, words):
        print("-", s[:400])


if __name__ == "__main__":
    main()

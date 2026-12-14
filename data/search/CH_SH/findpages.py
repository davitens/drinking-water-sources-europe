#!/usr/bin/env python3
"""List the candidate water pages of one i-web CMS municipal site.

Most Schaffhausen municipal sites run on the i-web CMS, which loads its navigation from JSON
embedded in the home page: {"contentid":"1218693","label":"Wasseranschluss"}. A content id maps to
https://<host>/CMS/Webseite/x-<id>-DE.html (the slug is ignored). This script prints every label
matching the water keywords with its URL, so getpage.py can open the real page.

    python data/search/CH_SH/findpages.py https://thayngen.ch [Wort ...]
"""
import re
import subprocess
import sys

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
DEFAULT = ["wasser", "trinkwasser", "versorg", "quelle", "brunnen", "grundwasser"]


def main():
    base = sys.argv[1].rstrip("/")
    words = sys.argv[2:] or DEFAULT
    host = re.sub(r"^https?://", "", base).split("/")[0]
    html = subprocess.run(["curl", "-skL", "--max-time", "45", "-A", UA, base],
                          capture_output=True, text=True, errors="replace").stdout
    # the JSON sits inside an HTML attribute, so its quotes are often escaped
    pairs = set(re.findall(r'\{"contentid":"(\d+)","label":"((?:[^"\\]|\\.)*)"\}', html))
    if not pairs:
        pairs = set(re.findall(r'\{\\"contentid\\":\\"(\d+)\\",\\"label\\":\\"((?:[^"\\]|\\.)*?)\\"\}', html))
    hits = [(int(i), lb) for i, lb in pairs if any(w in lb.lower() for w in words)]
    for i, lb in sorted(hits, key=lambda x: x[1]):
        print(f"{lb[:45]:45s} https://{host}/CMS/Webseite/x-{i}-DE.html")
    print(f"# {len(pairs)} content ids, {len(hits)} matching", file=sys.stderr)


if __name__ == "__main__":
    main()

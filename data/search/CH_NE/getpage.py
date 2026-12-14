#!/usr/bin/env python3
"""Print the readable text of a web page or PDF (helper for the CH-NE search).

    python data/search/CH_NE/getpage.py <url> [max_chars]

No dependency: standard library only. For HTML it strips tags and collapses whitespace; for PDF it
falls back to `pdftotext` when that is installed. The page is not saved.
"""
import re
import subprocess
import sys
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/122.0 Safari/537.36")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr,de;q=0.8,en;q=0.5"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get("content-type", "")


def html_text(raw):
    s = raw.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|noscript|svg|head)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h[1-6]>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
          .replace("&quot;", '"').replace("&#39;", "'").replace("&rsquo;", "'").replace("&laquo;", '"')
          .replace("&raquo;", '"').replace("&eacute;", "é").replace("&egrave;", "è").replace("&agrave;", "à")
          .replace("&icirc;", "î").replace("&ocirc;", "ô").replace("&uuml;", "ü").replace("&ouml;", "ö")
          .replace("&auml;", "ä").replace("&euml;", "ë").replace("&ccedil;", "ç"))
    s = re.sub(r"[ \t\xa0]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return "\n".join(line.strip() for line in s.splitlines() if line.strip())


def main():
    url = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
    raw, ctype = fetch(url)
    if "pdf" in ctype or url.lower().endswith(".pdf"):
        try:
            txt = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True,
                                 timeout=180).stdout.decode("utf-8", "replace")
        except FileNotFoundError:
            sys.exit("pdftotext is not installed")
    else:
        txt = html_text(raw)
    print(txt[:limit])


if __name__ == "__main__":
    main()

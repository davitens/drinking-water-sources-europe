#!/usr/bin/env python3
"""Fetch a URL and print its readable text (nav/script stripped) or grep for keywords.

Usage:
  python3 t.py <url> [keyword ...]        # print paragraphs; if keywords given, only
                                          # paragraphs containing one of them
  python3 t.py <url> --all                # print the whole text
Helper for the HU_HU23 search; not part of the build.
"""
import re
import sys
import html
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")


def text_of(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept-Language": "hu,en;q=0.8"})
    raw = urllib.request.urlopen(req, timeout=60).read()
    for enc in ("utf-8", "iso-8859-2", "cp1250"):
        try:
            t = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        t = raw.decode("utf-8", "replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", t, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</h[1-6]>|</tr>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    lines = [ln.strip() for ln in t.split("\n")]
    out, prev = [], None
    for ln in lines:
        if not ln:
            continue
        if ln == prev:          # collapse repeated menu entries
            continue
        if len(ln) < 3 and not ln.isdigit():
            continue
        out.append(ln)
        prev = ln
    return "\n".join(out)


if __name__ == "__main__":
    url = sys.argv[1]
    kw = [k.lower() for k in sys.argv[2:] if k != "--all"]
    txt = text_of(url)
    if not kw:
        print(txt)
    elif kw == ["--all"]:
        print(txt)
    else:
        for para in txt.split("\n"):
            if any(k in para.lower() for k in kw):
                print(para)

#!/usr/bin/env python3
"""Fetch a page (HTML or PDF) and print the sentences that talk about the origin of the drinking water.

    python data/search/CH_SG/probe.py URL [URL ...]
    python data/search/CH_SG/probe.py --links URL      # also list candidate links on the page

Read-only helper used while searching; the wording finally quoted in the CSV is re-checked on the live page.
German keywords for St. Gallen (Quellwasser, Grundwasser, Seewasser, Pumpwerk, Fassung).
"""
import io
import re
import sys

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
KEYS = ("Quell", "Grundwasser", "Seewasser", "Bodensee", "Zürichsee", "Walen", "Pumpwerk", "Fassung",
        "Trinkwasser", "Wasserversorgung", "bezieht", "stammt", "Herkunft", "Prozent", "Anteil",
        "Brunnen", "Grundwasserpumpwerk", "Seewasserwerk", "Rhein", "Linth", "Thur", "See ")


def html_text(html):
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", html)
    for a, b in (("&nbsp;", " "), ("&amp;", "&"), ("&quot;", '"'), ("&#039;", "'"), ("&rsquo;", "'"),
                 ("&auml;", "ä"), ("&ouml;", "ö"), ("&uuml;", "ü"), ("&Auml;", "Ä"), ("&Ouml;", "Ö"),
                 ("&Uuml;", "Ü"), ("&szlig;", "ss"), ("&eacute;", "é"), ("&agrave;", "à")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def proxy(url, timeout=90):
    """Several St. Gallen commune sites (195.65.10.x hosting) do not answer this machine at all.

    A text reader is used only for those, and the CSV says so in `notes`.
    """
    r = requests.get("https://r.jina.ai/" + url, timeout=timeout, headers={"User-Agent": UA})
    return r.status_code, re.sub(r"\s+", " ", r.text)


def text(url, timeout=60):
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": UA, "Accept-Language": "de-CH,de;q=0.9"})
    except requests.RequestException as e:
        code, t = proxy(url)
        return code, f"(via text proxy: direct request failed: {type(e).__name__}) " + t
    if r.content[:5] == b"%PDF-":
        try:
            import pdfminer.high_level
            return r.status_code, re.sub(r"\s+", " ", pdfminer.high_level.extract_text(io.BytesIO(r.content)))
        except Exception as e:                                    # noqa: BLE001
            return r.status_code, f"(PDF, no text layer: {e})"
    return r.status_code, html_text(r.text)


def main():
    args = sys.argv[1:]
    show_links = "--links" in args
    urls = [a for a in args if a != "--links"]
    for u in urls:
        print(f"\n=== {u}")
        try:
            code, t = text(u)
        except Exception as e:                                    # noqa: BLE001
            print("  FAILED", e)
            continue
        print(f"  status {code} | {len(t)} chars")
        hits = 0
        for m in re.finditer(r"[^.]{0,260}(?:%s)[^.]{0,260}\." % "|".join(KEYS), t):
            s = m.group(0).strip()
            if len(s) < 40:
                continue
            print("  *", s[:560])
            hits += 1
            if hits >= 14:
                break
        if show_links:
            try:
                links = sorted(set(re.findall(
                    r'href="([^"]*(?:wasser|trink|quelle|grundwasser|umwelt|werke|versorg)[^"]*)"',
                    requests.get(u, headers={"User-Agent": UA}, timeout=45).text, re.I)))
                print("  links:", *links[:40], sep="\n    ")
            except Exception:                                     # noqa: BLE001
                pass


if __name__ == "__main__":
    main()

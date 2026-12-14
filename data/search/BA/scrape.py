#!/usr/bin/env python3
"""Helper: search DuckDuckGo for each BA municipality and extract sentences that
name a drinking-water source (spring / well / surface water).

Writes data/search/BA/pages/<lau_id>.json with the search hits, the text of the
pages that were fetched, and the candidate sentences. Nothing here is evidence
until a human reads it; this only shortens the search.
"""
import json, os, re, subprocess, sys, time, hashlib
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages")
os.makedirs(PAGES, exist_ok=True)

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "bs,hr,sr,en;q=0.8"})

KW = re.compile(r"(izvori|izvor|vrel|bunar|bu[šs]otin|zdenac|akumulacij|jezer|rijek|"
                r"vodozahvat|crpili|podzemn|vodovod|vodosnabd)", re.I)
SKIP = re.compile(r"(facebook|instagram|youtube|twitter|wikipedia|linkedin|tiktok|"
                  r"olx|kupujem|posao|recept|vijesti\.ba/vijesti/svijet)", re.I)


def ddg(q, n=15):
    out = []
    for base in ("https://html.duckduckgo.com/html/?q=", "https://lite.duckduckgo.com/lite/?q="):
        try:
            r = S.post(base, data={"q": q}, timeout=25) if "html" in base else S.get(base + requests.utils.quote(q), timeout=25)
            t = r.text
        except Exception:
            continue
        re1 = re.compile(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S)
        re2 = re.compile(r'class="result__snippet"[^>]*>(.*?)</a>', re.S)
        links = re1.findall(t)
        snips = re2.findall(t)
        for i, (u, title) in enumerate(links[:n]):
            m = re.search(r"uddg=([^&]+)", u)
            if m:
                from urllib.parse import unquote
                u = unquote(m.group(1))
            sn = re.sub(r"<[^>]+>", "", snips[i]).strip() if i < len(snips) else ""
            out.append({"url": u, "title": re.sub(r"<[^>]+>", "", title).strip(), "snippet": sn})
        if out:
            break
    return out


def fetch_text(url):
    try:
        r = S.get(url, timeout=25, allow_redirects=True)
    except Exception as e:
        return None, str(e)
    ct = r.headers.get("content-type", "")
    if "pdf" in ct or url.lower().endswith(".pdf"):
        p = "/tmp/ba_doc.pdf"
        open(p, "wb").write(r.content)
        try:
            txt = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, timeout=60).stdout.decode("utf-8", "ignore")
        except Exception as e:
            return None, str(e)
        return txt, "pdf"
    if "html" not in ct and "text" not in ct:
        return None, "not text: " + ct
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    txt = soup.get_text("\n")
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    return txt, "html"


def sentences(txt, name):
    txt = re.sub(r"\s+", " ", txt)
    sents = re.split(r"(?<=[.!?;])\s+", txt)
    hits = []
    for s in sents:
        if not KW.search(s):
            continue
        if len(s) < 25 or len(s) > 600:
            continue
        hits.append(s.strip())
    # prefer sentences that also name the municipality
    first = name.split(" (")[0].lower()
    hits.sort(key=lambda s: (first not in s.lower(), len(s)))
    return hits[:25]


def run(rows, force=False, maxpages=4):
    for row in rows:
        lid, name, entity = row["lau_id"], row["municipality"], row["entity"]
        out = os.path.join(PAGES, lid + ".json")
        if os.path.exists(out) and not force:
            continue
        q = f'"{name}" vodovod izvorište vodosnabdijevanje'
        hits = ddg(q)
        cand = [h for h in hits if not SKIP.search(h["url"])]
        # prefer utility / municipal / institutional pages
        def score(h):
            u = h["url"].lower()
            s = 0
            if "vodovod" in u or "vik" in u: s -= 5
            if ".gov.ba" in u or ".ba/" in u: s -= 2
            if "pdf" in u: s -= 1
            return s
        cand.sort(key=score)
        pages = []
        for h in cand[:maxpages]:
            txt, kind = fetch_text(h["url"])
            if not txt:
                pages.append({"url": h["url"], "error": kind})
                continue
            pages.append({"url": h["url"], "title": h["title"], "kind": kind,
                          "len": len(txt), "hits": sentences(txt, name)})
            if sum(len(p.get("hits", [])) for p in pages) >= 12:
                break
        rec = {"lau_id": lid, "municipality": name, "entity": entity,
               "query": q, "search": hits, "pages": pages}
        json.dump(rec, open(out, "w"), ensure_ascii=False, indent=1)
        n = sum(len(p.get("hits", [])) for p in pages)
        print(f"{lid:32s} hits={n}")


if __name__ == "__main__":
    import csv
    rows = list(csv.DictReader(open(os.path.join(BASE, "municipalities.csv"))))
    args = sys.argv[1:]
    if args and args[0] == "all":
        run(rows)
    else:
        n = int(args[0]) if args else 10
        start = int(args[1]) if len(args) > 1 else 0
        run(rows[start:start + n])

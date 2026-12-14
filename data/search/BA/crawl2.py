#!/usr/bin/env python3
"""Second discovery pass: guess utility (vodovod/ViK) domains only, crawl deeper.

Writes data/search/BA/crawl2.json. Raw material, judged by hand.
"""
import csv, json, re, os, unicodedata
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "bs,hr,sr,en;q=0.8"})
KW = re.compile(r"(izvori|izvor|vrel|bunar|bu[šs]otin|zdenac|akumulacij|jezer|rijek|vodozahvat|crpili)", re.I)


def slugs(name):
    n = name.split(" (")[0]
    subs = {"č": "c", "ć": "c", "š": "s", "ž": "z", "đ": "d"}
    s = "".join(subs.get(c.lower(), c) for c in n)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    a = re.sub(r"[^a-z0-9]", "", s.lower())
    h = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return list(dict.fromkeys([a, h]))


def get(url, timeout=12):
    try:
        r = S.get(url, timeout=timeout, allow_redirects=True)
        if r.status_code != 200:
            return None
        if "text/html" not in r.headers.get("content-type", ""):
            return None
        if len(r.content) < 1200:
            return None
        return r.text
    except Exception:
        return None


def text_of(h):
    soup = BeautifulSoup(h, "html.parser")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        t.decompose()
    return re.sub(r"\s+", " ", soup.get_text("\n"))


def harvest(url, name):
    h = get(url)
    if not h:
        return None
    root = re.match(r"https?://[^/]+", url).group(0)
    pages = [(url, text_of(h), h)]
    seen = {url}
    queue = []
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,100}?)</a>', h, re.I):
        href = m.group(1)
        label = re.sub(r"<[^>]+>", " ", m.group(2))
        if href.startswith("/"):
            href = root + href
        elif not href.startswith("http"):
            href = root + "/" + href
        if not href.startswith(root) or href in seen:
            continue
        if re.search(r"(izvor|voda|vodovod|djelatnost|uslug|o-nama|onama|sistem|pogon|kvalitet|proizvod|o-nama)", href + label, re.I):
            queue.append(href)
    for q in queue[:10]:
        if q in seen:
            continue
        seen.add(q)
        hh = get(q)
        if hh:
            pages.append((q, text_of(hh), hh))
    nm = name.split(" (")[0].lower()
    hits = []
    for u, t, _ in pages:
        for s in re.split(r"(?<=[.!?;])\s+", t):
            if 40 < len(s) < 400 and KW.search(s) and (nm in s.lower() or "vodovod" in s.lower() or "izvorišt" in s.lower()):
                hits.append({"url": u, "s": s.strip()[:300]})
    return hits[:6] or None


def domains(name):
    out = []
    for s in slugs(name):
        for d in (f"https://www.vodovod-{s}.ba", f"https://vodovod-{s}.ba", f"https://www.vodovod{s}.ba",
                  f"https://vodovod{s}.ba", f"https://www.vik-{s}.ba", f"https://vik-{s}.ba",
                  f"https://www.vik{s}.ba", f"https://vik{s}.ba", f"https://www.vodovod-{s}.com",
                  f"https://vodovod-{s}.com", f"https://www.jkp-{s}.ba", f"https://jkp-{s}.ba",
                  f"https://www.komunalno-{s}.ba", f"https://komunalno-{s}.ba",
                  f"https://www.komunalno{s}.ba", f"https://komunalno{s}.ba",
                  f"https://www.vodovod-{s}.rs.ba", f"https://vodovod-{s}.rs.ba",
                  f"https://www.vodovod{s}.com", f"https://www.vodovod-{s}.net"):
            out.append(d)
    return list(dict.fromkeys(out))


def work(row):
    name = row["municipality"]
    for d in domains(name):
        hits = harvest(d, name)
        if hits:
            return row["lau_id"], {"name": name, "site": d, "hits": hits}
    return row["lau_id"], {"name": name, "site": None, "hits": []}


if __name__ == "__main__":
    rows = list(csv.DictReader(open(os.path.join(BASE, "municipalities.csv"))))
    out = {}
    with ThreadPoolExecutor(max_workers=14) as ex:
        for lid, rec in ex.map(work, rows):
            out[lid] = rec
    json.dump(out, open(os.path.join(BASE, "crawl2.json"), "w"), ensure_ascii=False, indent=1)
    print("with hits:", sum(1 for v in out.values() if v["hits"]))

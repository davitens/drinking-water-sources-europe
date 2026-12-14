#!/usr/bin/env python3
"""Discovery pass for BA municipalities without a web search engine.

Guesses official municipal / utility domains, crawls a couple of levels and keeps
sentences that name a drinking-water intake (spring, well, reservoir, river).
Results are written to data/search/BA/crawl.json - raw material only, to be read
and judged by hand before anything goes into BA.csv.
"""
import csv, json, re, os, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "bs,hr,sr,en;q=0.8"})

KW = re.compile(r"(izvori|izvor|vrel|bunar|bu[šs]otin|zdenac|akumulacij|jezer|rijek|vodozahvat|crpili)", re.I)
BAD_HOST = re.compile(r"(facebook|wikipedia|instagram|youtube|twitter|scribd|nabavke|daibau|kopanjebunara|"
                      r"rks-gov|bizarhiva|researchgate|mindat|webmineral|spomenicinob|urbancityradio)", re.I)


def slug_variants(name):
    n = name.split(" (")[0]
    subs = {"č": "c", "ć": "c", "š": "s", "ž": "z", "đ": "d", "Č": "c", "Ć": "c", "Š": "s", "Ž": "z", "Đ": "d"}
    s = "".join(subs.get(c, c) for c in n)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    alnum = re.sub(r"[^a-z0-9]", "", s.lower())
    hyph = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return list(dict.fromkeys([alnum, hyph]))


def get(url, timeout=20):
    try:
        r = S.get(url, timeout=timeout, allow_redirects=True)
        if r.status_code != 200:
            return None
        ct = r.headers.get("content-type", "")
        if "text/html" not in ct and "text/plain" not in ct:
            return None
        if len(r.content) < 1500:
            return None
        return r.text
    except Exception:
        return None


def text_of(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        t.decompose()
    t = soup.get_text("\n")
    return re.sub(r"\s+", " ", t)


def links_of(html, base):
    out = []
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,120}?)</a>', html, re.I):
        href, label = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        if href.startswith(("mailto:", "tel:", "#", "javascript:")):
            continue
        if href.startswith("/"):
            href = base.rstrip("/") + href
        elif not href.startswith("http"):
            href = base.rstrip("/") + "/" + href
        out.append((href, label.strip()))
    return out


def mine_site(base, name):
    html = get(base)
    if not html:
        return None
    root = re.match(r"https?://[^/]+", base).group(0)
    nm = name.split(" (")[0].lower()
    pages = [(base, text_of(html), html)]
    cands = []
    for href, label in links_of(html, base):
        if not href.startswith(root):
            continue
        if re.search(r"(vodovod|vik|komunal|voda|izvor|o-nama|onama|djelatnost|uslug|sistem|pogon|preduze)", href + " " + label, re.I):
            if href not in [c for c in cands]:
                cands.append(href)
    for c in cands[:10]:
        h = get(c)
        if h:
            pages.append((c, text_of(h), h))
    hits = []
    for url, txt, _ in pages:
        for s in re.split(r"(?<=[.!?;])\s+", txt):
            if 40 < len(s) < 400 and KW.search(s):
                low = s.lower()
                if nm in low or "vodovod" in low or "vodosnabd" in low:
                    hits.append({"url": url, "s": s.strip()[:300]})
    seen, uniq = set(), []
    for h in hits:
        k = h["s"][:80]
        if k not in seen:
            seen.add(k)
            uniq.append(h)
    return uniq[:8] if uniq else None


def patterns(name):
    sv = slug_variants(name)
    urls = []
    for s in sv:
        for p in (f"https://www.vodovod-{s}.ba", f"https://vodovod-{s}.ba", f"https://www.vik-{s}.ba",
                  f"https://vik-{s}.ba", f"https://www.jkp-{s}.ba", f"https://jkp-{s}.ba",
                  f"https://{s}.gov.ba", f"https://www.{s}.gov.ba", f"https://{s}.ba", f"https://www.{s}.ba",
                  f"https://www.opcina-{s}.ba", f"https://www.opstina-{s}.com", f"https://www.{s}.rs.ba",
                  f"https://{s}.rs.ba", f"https://www.opcina-{s}.com", f"https://www.opstina-{s}.org"):
            urls.append(p)
    return list(dict.fromkeys(urls))


def work(row):
    name = row["municipality"]
    best = None
    used = None
    if os.path.exists(os.path.join(BASE, "crawl.json")):
        prev = json.load(open(os.path.join(BASE, "crawl.json")))
        if row["lau_id"] in prev and prev[row["lau_id"]].get("hits"):
            return row["lau_id"], prev[row["lau_id"]]
    for u in patterns(name):
        html = get(u, timeout=12)
        if not html:
            continue
        txt = text_of(html)
        if len(txt) < 400:
            continue
        hits = mine_site(u if u.endswith("/") else u, name)
        if hits:
            best, used = hits, u
            break
        if used is None:
            used = u  # reachable but nothing found yet
    return row["lau_id"], {"name": name, "site": used, "hits": best or []}


if __name__ == "__main__":
    rows = list(csv.DictReader(open(os.path.join(BASE, "municipalities.csv"))))
    out = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        for lid, rec in ex.map(work, rows):
            out[lid] = rec
    json.dump(out, open(os.path.join(BASE, "crawl.json"), "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for v in out.values() if v["hits"])
    print("municipalities:", len(out), "with hits:", ok)

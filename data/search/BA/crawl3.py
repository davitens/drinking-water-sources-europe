#!/usr/bin/env python3
"""Third pass: for every municipality website that answered, use its own on-site
search (?s=) and its public-company pages to reach water-supply statements.
Writes data/search/BA/crawl3.json.
"""
import csv, json, re, os
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
                  "Accept-Language": "bs,hr,sr,en;q=0.8"})
KW = re.compile(r"(izvori|izvor|vrel|bunar|bu[šs]otin|zdenac|akumulacij|jezer|rijek|vodozahvat|crpili)", re.I)


def get(u, timeout=15):
    try:
        r = S.get(u, timeout=timeout, allow_redirects=True)
        if r.status_code != 200 or "text/html" not in r.headers.get("content-type", ""):
            return None
        return r.text
    except Exception:
        return None


def txt(h):
    soup = BeautifulSoup(h, "html.parser")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        t.decompose()
    return re.sub(r"\s+", " ", soup.get_text("\n"))


def links(h, base):
    out = []
    root = re.match(r"https?://[^/]+", base).group(0)
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]{0,120}?)</a>', h, re.I):
        hr = m.group(1)
        if hr.startswith("/"):
            hr = root + hr
        elif not hr.startswith("http"):
            continue
        out.append((hr, re.sub(r"<[^>]+>", " ", m.group(2)).strip()))
    return out


def scan(url, name, depth=1):
    h = get(url)
    if not h:
        return []
    nm = name.split(" (")[0].lower()
    res = []
    for s in re.split(r"(?<=[.!?;])\s+", txt(h)):
        if 40 < len(s) < 400 and KW.search(s) and (nm in s.lower() or "vodovod" in s.lower()):
            res.append({"url": url, "s": s.strip()[:300]})
    return res


def search_site(base, term):
    """WordPress/joomla on-site search, then read the first few result pages."""
    nm = term
    urls = [f"{base}/?s={requests.utils.quote(nm)}", f"{base}/pretraga?q={requests.utils.quote(nm)}",
            f"{base}/search?q={requests.utils.quote(nm)}"]
    for u in urls:
        h = get(u)
        if not h:
            continue
        ls = [x for x in links(h, u) if re.search(r"(izvor|vodovod|voda)", x[0] + x[1], re.I)]
        # drop the search page itself and pagination
        ls = [x for x in ls if "?s=" not in x[0] and "/page/" not in x[0]]
        if ls:
            return [x[0] for x in ls[:6]]
    return []


def work(item):
    lid, name, site = item
    hits = []
    if not site:
        return lid, {"name": name, "hits": []}
    base = site.rstrip("/")
    hits += scan(base, name)
    for term in ("izvorište", "vodovod"):
        for u in search_site(base, term):
            hits += scan(u, name)
            if len(hits) >= 4:
                break
        if len(hits) >= 4:
            break
    # follow "javna preduzeća" style pages once
    if len(hits) < 2:
        h = get(base)
        if h:
            for u, label in links(h, base):
                if re.search(r"(javna?-?preduze|jp-|vodovod|komunal)", (u + " " + label).lower()):
                    hits += scan(u, name)
                    if len(hits) >= 3:
                        break
    seen, out = set(), []
    for x in hits:
        k = x["s"][:70]
        if k in seen:
            continue
        seen.add(k)
        out.append(x)
    return lid, {"name": name, "site": site, "hits": out[:6]}


if __name__ == "__main__":
    rows = {r["lau_id"]: r for r in csv.DictReader(open(os.path.join(BASE, "municipalities.csv")))}
    sites = {}
    for f in ("crawl.json", "crawl2.json"):
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            for lid, v in json.load(open(p)).items():
                if v.get("site") and lid not in sites:
                    sites[lid] = v["site"]
    items = [(lid, rows[lid]["municipality"], s) for lid, s in sites.items() if lid in rows]
    out = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        for lid, rec in ex.map(work, items):
            out[lid] = rec
    json.dump(out, open(os.path.join(BASE, "crawl3.json"), "w"), ensure_ascii=False, indent=1)
    print("sites:", len(items), "with hits:", sum(1 for v in out.values() if v["hits"]))

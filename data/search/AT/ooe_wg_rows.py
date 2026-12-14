#!/usr/bin/env python3
"""Oberösterreich: the water cooperatives' own plant descriptions (ooewasser.at).

``ooewasser.at`` (the Oberösterreich water association's portal) publishes one page
per member water cooperative: its ``Gemeinde``, its purpose ("Trinkwasserversorgung"
or "Abwasserbeseitigung") and an "Anlagenbeschreibung" that many cooperatives fill
with their intake ("Die Versorgung der WV-Anlage erfolgt durch 4 Quellen in 2
Quellgruppen", "Filterbohrbrunnen mit Förderpumpe", "2 Quellen: Hausruckquelle …").
The portal publishes no index, but its sitemap lists every page
(``/api/seositemap/sitemap.xml?sitelang=de``, 307 cooperative pages).

Reading rules, applied here:

  * only pages whose ``Zweck`` is "Trinkwasserversorgung" are read;
  * the page must name the municipality (``Gemeinde``) that is still open;
  * the "Anlagenbeschreibung" must name an intake: a Quelle/Quellfassung/Quellschacht
    or a Brunnen (Bohr-, Schacht-, Filter-, Tiefbrunnen) or Grundwasser is
    groundwater; an intake from a river, lake, pond or a Uferfiltrat is surface
    water;
  * a page that names a surface-water intake makes the row ``needs check`` rather
    than typing it — a cooperative serves part of a municipality and the portal
    publishes no share;
  * the row is ``low`` with "utility-level" in ``notes``: a cooperative is one
    supplier among the municipality's suppliers, and the description is the
    cooperative's own account of its plant, not a measured share of the
    municipality's water.

Rows are written to ``AT/ooe_wg_evidence.py`` for ``AT/build_at.py``; the pages are
cached outside the repository (``/tmp/opencode/ooe_wg``).

Usage: python ooe_wg_rows.py [--fetch]
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("AT_WORK", "/tmp/opencode")
CACHE = os.path.join(WORK, "ooe_wg")
SITEMAP = "https://www.ooewasser.at/api/seositemap/sitemap.xml?sitelang=de"
OUT = os.path.join(HERE, "ooe_wg_evidence.py")
AT = os.path.join(HERE, "..", "AT.csv")
SRC = "OÖ Wasser, Wassergenossenschaften online (ooewasser.at)"
YEAR = "2026"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126 Safari/537.36")

GW = re.compile(r"quell|brunnen|grundwasser", re.I)
SW = re.compile(r"fließgewässer|oberflächenwasser|uferfiltrat|"
                r"wasserentnahme aus (dem |der |einem )?(see|fluss|bach)|"
                r"aus dem see|aus der traun|aus der donau", re.I)


def norm(s):
    s = s.lower().replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def lines_of(fn):
    t = open(fn, encoding="utf-8", errors="replace").read()
    s = re.sub(r"<(script|style).*?</\1>", " ", t, flags=re.S)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</(div|p|h\d|li|tr|td)>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\u00ad", "").replace("\xa0", " ")
    return [re.sub(r"[ \t]+", " ", l).strip() for l in s.split("\n") if l.strip()]


def fetch(url):
    os.makedirs(CACHE, exist_ok=True)
    slug = url.rstrip("/").split(".")[-1]
    fn = os.path.join(CACHE, slug + ".html")
    if not os.path.exists(fn):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as fh:
            data = fh.read()
        open(fn, "wb").write(data)
    return fn


def parse(fn):
    L = lines_of(fn)
    d = {}
    for i, l in enumerate(L[:-1]):
        if l == "Zweck" and "zweck" not in d:
            d["zweck"] = L[i + 1]
        if l == "Gemeinde" and "gem" not in d:
            d["gem"] = L[i + 1]
    try:
        i = next(k for k, l in enumerate(L) if l.startswith("Anlagenbeschreibung"))
    except StopIteration:
        d["anl"] = ""
        return d
    seg = []
    for l in L[i + 1:]:
        if l.startswith("Trinkwasser") or l == "Messergebnisse":
            break
        seg.append(l)
    d["anl"] = " ".join(seg).strip()
    return d


def open_munis(prefix):
    """Municipalities that were open when this pass started.

    The frozen list (``AT/open_before_pass19.txt``) lets the script be re-run after
    ``AT.csv`` has been rebuilt with its rows.
    """
    path = os.path.join(HERE, "open_before_pass19.txt")
    out = {}
    if os.path.exists(path):
        for line in open(path):
            lid, nm = line.rstrip("\n").split("\t")
            if lid.startswith(prefix):
                out[lid] = nm
        return out
    return {r["lau_id"]: r["municipality"] for r in csv.DictReader(open(AT))
            if r["lau_id"].startswith(prefix) and r["status"] != "found"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()

    openooe = open_munis("4")

    if args.fetch:
        req = urllib.request.Request(SITEMAP, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as fh:
            sm = fh.read().decode("utf-8", "replace")
        urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm)
                if "/de/wassergenossenschaft/" in u]
        print("%d cooperative pages in the sitemap" % len(urls), flush=True)
        for u in urls:
            try:
                fetch(u)
            except Exception as e:
                print("  err", u, repr(e)[:60], flush=True)
        print("cached in %s" % CACHE, flush=True)

    # The page URL is taken from the portal's own sitemap, never composed: a page
    # that the sitemap no longer lists cannot be cited and is dropped.
    urlmap = json.load(open(os.path.join(WORK, "ooe_wg_urls.json")))
    pages, drop = {}, []
    for f in sorted(os.listdir(CACHE)):
        if not f.endswith(".html"):
            continue
        slug = f[:-5].lower()
        if slug not in urlmap:
            drop.append(slug)
            continue
        d = parse(os.path.join(CACHE, f))
        d["url"] = urlmap[slug]
        pages[f] = d
    if drop:
        print("dropped %d page(s) no longer in the sitemap: %s"
              % (len(drop), ", ".join(drop[:5])), flush=True)

    bymuni = {}
    for f, d in pages.items():
        if (d.get("zweck") or "") != "Trinkwasserversorgung":
            continue
        g = d.get("gem")
        if not g:
            continue
        n = norm(g)
        hit = [lid for lid, nm in openooe.items() if norm(nm) == n]
        if not hit:
            # the portal sometimes writes the short name ("Ampflwang", "St.Georgen")
            hit = [lid for lid, nm in openooe.items()
                   if len(n) > 5 and norm(nm).startswith(n)]
        for lid in hit:
            bymuni.setdefault(lid, []).append(d)

    rows, skipped = [], []
    for lid in sorted(bymuni):
        name = openooe[lid]
        good, sw, nom = [], [], []
        for d in bymuni[lid]:
            a = d.get("anl") or ""
            if not a or not GW.search(a):
                nom.append(d)
                continue
            if SW.search(a):
                sw.append(d)
                continue
            good.append(d)
        if not good:
            skipped.append((lid, name, "no cooperative page with an intake description"))
            continue
        if sw:
            d = sw[0]
            rows.append(dict(muni=name, lau_id=lid, cat="", conf="low",
                             ev=('OÖ Wasser, cooperative page of the municipality: the '
                                 '"Anlagenbeschreibung" names a surface-water intake: '
                                 '"%s"' % snippet(d["anl"], SW)),
                             src=SRC, url=d["url"], status="needs check",
                             note=("needs check: one of the municipality's water "
                                   "cooperatives describes an intake from a river, lake or "
                                   "bank filtration and the portal publishes no share, so "
                                   "no majority kind can be derived.")))
            continue
        d = good[0]
        quote = snippet(d["anl"], GW)
        ev = ('OÖ Wasser, page of the water cooperative of the municipality: '
              '"%s" — the cooperative\'s own "Anlagenbeschreibung". Springs and wells '
              'are groundwater.' % quote)
        note = ("utility-level: %d cooperative page(s) of the municipality describe their "
                "intake, all of them springs or wells. A cooperative is one supplier "
                "among the municipality's suppliers (the municipal plant and further "
                "cooperatives may add water), and the portal publishes no share, so the "
                "row is low." % len(good))
        if nom:
            note += (" %d further cooperative page(s) of the municipality state no "
                     "intake." % len(nom))
        rows.append(dict(muni=name, lau_id=lid, cat="Groundwater", conf="low", ev=ev,
                         src=SRC, url=d["url"], note=note, status="found"))

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write('"""Oberösterreich water cooperatives (ooewasser.at), generated by '
                 'ooe_wg_rows.py - do not edit."""\n\nYEAR = %r\nSRC = %r\n\nROWS = [\n'
                 % (YEAR, SRC))
        for r in rows:
            fh.write("    dict(muni=%r, lau_id=%r, cat=%r, conf=%r, ev=%r, src=%r, "
                     "url=%r, note=%r, status=%r),\n"
                     % (r["muni"], r["lau_id"], r["cat"], r["conf"], r["ev"],
                        r["src"], r["url"], r["note"], r.get("status", "found")))
        fh.write("]\n")
    print("wrote %d rows to %s" % (len(rows), OUT))
    for s in skipped:
        print("  skip", s)


def snippet(text, rx, width=220):
    t = re.sub(r"\s+", " ", text).strip()
    m = rx.search(t)
    if not m:
        return t[:width].rsplit(" ", 1)[0]
    start = max(0, m.start() - 80)
    if start:
        sp = t.find(" ", start)
        start = sp + 1 if sp > 0 else start
    end = min(len(t), start + width)
    seg = t[start:end]
    if end < len(t):
        seg = seg.rsplit(" ", 1)[0] + " …"
    return seg


if __name__ == "__main__":
    main()

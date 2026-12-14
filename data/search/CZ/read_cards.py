"""Read the crawled PRVK municipality cards of all regions into one table (one row per card).

    python3 data/search/CZ/read_cards.py RAWDIR OUT.csv

RAWDIR (git-ignored, not committed) holds:
  cz_prvk/<region>/<id>.txt   HTML cards of the regional PRVK web apps (crawl_prvk_cards.py), section C.4
  cz_pdf/kv/<card>.txt        Karlovarský kraj card PDFs (pdftotext -layout), section D.2
  cz_doc/stc/<card>.txt       Středočeský kraj .doc cards (doc_text.py), section "VODOVODY – zásobování pitnou vodou"
  stc_cards.json, ruian_zsj_ku.json   Středočeský card list (kraj ArcGIS layer) and RÚIAN ZSJ -> k.ú. -> obec codes
Output columns: region, card, lau_id, name, connected, text, url.
"""
import collections, csv, json, pathlib, re, sys

raw, out = pathlib.Path(sys.argv[1]), sys.argv[2]
BASE = {"khk": "https://prvk.khk.cz/prvk", "ust": "https://prvk.kr-ustecky.cz/prvk", "plz": "https://prvk.plzensky-kraj.cz/prvk",
        "vys": "https://prvk.kr-vysocina.cz/prvk", "msk": "https://prvk.msk.cz/prvkuk/prvk"}
rows = []


def cut(s, a, ends):
    i = s.find(a)
    if i < 0:
        return ""
    s = s[i + len(a):]
    js = [s.find(e) for e in ends if s.find(e) >= 0]
    return s[:min(js)] if js else s


# 1. web-app cards
for d in sorted((raw / "cz_prvk").iterdir()):
    for f in sorted(d.glob("*.txt")):
        s = f.read_text()
        code = re.search(r"Kód obce\s+(\d{6})", s) or re.search(r"\nObec\n[^\n]+\n(\d{6})\n", s)  # Plzeň layout
        if d.name == "plz":
            c1 = cut(s, "C.1 - Počet obyvatel připojených na vodovod", ["C.2"])
            m = re.search(r"\nCelkem\n((?:[^\n]+\n){7})", c1)
            vals = [(y, v.strip().replace(" ", "")) for y, v in zip([2002, 2005, 2010, 2015, 2020, 2025, 2030], m.group(1).splitlines())] if m else []
            vals = [(y, int(v)) for y, v in vals if v.isdigit() and y <= 2025]
            text = cut(s, "Popis stávajícího stavu", ["C.3", "C.4"])
            rows.append({"region": d.name, "card": f.stem, "lau_id": code.group(1) if code else "",
                         "name": s.splitlines()[0].split(" - ")[0].strip() if s else "",
                         "connected": vals[-1][1] if vals else "", "text": re.sub(r"\s+", " ", text).strip(),
                         "url": f"{BASE[d.name]}/karty/nahled?id={f.stem}"})
            continue
        c1 = cut(s, "C.1 Počet obyvatel připojených na vodovod", ["C.2"])
        lines = [l.strip() for l in c1.splitlines() if l.strip()]
        ys = [int(l) for l in lines if re.fullmatch(r"(19|20)\d\d", l)]
        rest, total = (lines[lines.index(str(ys[-1])) + 1:] if ys else []), {}
        while rest:
            name, vals, rest = rest[0], rest[1:1 + len(ys)], rest[1 + len(ys):]
            if name.lower().startswith("celkem"):
                continue
            for y, v in zip(ys, vals):
                v = v.replace(" ", "").replace("\xa0", "")
                if v.isdigit():
                    total[y] = total.get(y, 0) + int(v)
        use = [y for y in total if y <= 2025]
        text = cut(s, "C.4 Vodovody – popis stávajícího stavu", ["C.5", "C.6"])
        text = re.split(r"Bodové objekty|Liniové objekty", text)[0]
        rows.append({"region": d.name, "card": f.stem, "lau_id": code.group(1) if code else "",
                     "name": s.splitlines()[0].split(" - ")[0].strip() if s else "",
                     "connected": total[max(use)] if use else "", "text": re.sub(r"\s+", " ", text).strip(),
                     "url": f"{BASE[d.name]}/karty/nahled?id={f.stem}"})

# 2. Karlovarský kraj PDFs
for f in sorted((raw / "cz_pdf" / "kv").glob("*.txt")):
    s = f.read_text()
    code = re.search(r"Kód obce \(IČOB\):\s*\d+\s*\((\d{6})\)", s)
    name = re.search(r"Název části obce \(ZSJ\):\s*(.+)", s)
    nz = re.search(r"Počet všech zásobených obyvatel\s+Nz\s+obyvatel\s+([\d\s]+)", s)
    conn = nz.group(1).split()[-1] if nz else ""
    text = cut(s, "POPIS SOUČASNÉHO ZÁSOBOVÁNÍ PITNOU VODOU", ["D.3", "D.4", "E. KANALIZACE", "E.1"])
    text = re.sub(r"Zpracovatel PRVK:.*|Stránka \d+ z \d+|Aktualizováno:.*|Plán rozvoje vodovodů a kanalizací Karlovarského kraje|.*\(karta obce: CZ041_\S+\)", " ", text)
    rows.append({"region": "kv", "card": f.stem, "lau_id": code.group(1) if code else "", "name": name.group(1).strip() if name else "",
                 "connected": conn, "text": re.sub(r"\s+", " ", text).strip(),
                 "url": f"https://webmap.kr-karlovarsky.cz/prvk/PDF/KARTY/{f.stem}.pdf"})

# 3. Středočeský kraj .doc cards; obec code from the card's ZSJ via RÚIAN (ZSJ -> katastrální území -> obec)
r = json.load(open(raw / "ruian_zsj_ku.json"))
ku = {k["kod"]: k["obec"] for k in r["ku"]}
z5 = collections.defaultdict(set)
for z in r["zsj"]:
    z5[z["kod"] // 10].add(ku.get(z["katastralniuzemi"]))
cards = {c["ODKAZ"].rsplit("/", 1)[1].rsplit(".", 1)[0]: c for c in json.load(open(raw / "stc_cards.json")) if c.get("ODKAZ")}
for f in sorted((raw / "cz_doc" / "stc").glob("*.txt")):
    s, c = f.read_text(), cards.get(f.stem, {})
    k = (c.get("KODZSJ") or "").strip()
    ob = z5.get(int(k)) if k.isdigit() else None
    text = cut(s, "VODOVODY – zásobování pitnou vodou", ["×××××", "Odvedení a čištění", "KANALIZACE"])
    rows.append({"region": "stc", "card": f.stem, "lau_id": str(next(iter(ob))) if ob and len(ob) == 1 else "",
                 "name": c.get("LOKALITA", ""), "obec_name": c.get("OBEC", ""), "connected": "",
                 "text": re.sub(r"\s+", " ", text).strip(), "url": c.get("ODKAZ", "")})

# 4. Zlínský kraj card PDFs (geoportal layer prvkuk_ZK/6 gives each part's obec code and card URL)
zl = {c["OD_V_TEXT"].rsplit("/", 1)[1].rsplit(".", 1)[0]: c for c in json.load(open(raw / "zl_cards.json")) if c.get("OD_V_TEXT")}
for f in sorted((raw / "cz_pdf" / "zl").glob("*.txt")):
    s, c = f.read_text(), zl.get(f.stem, {})
    text = cut(s, "Popis současného zásobování pitnou vodou", ["Rozvoj vodovodů", "Vymezení zdrojů", "Varianty nouzového"])
    rows.append({"region": "zl", "card": f.stem, "lau_id": c.get("KOD_OBCE", ""), "name": c.get("NAZ_CAST", ""),
                 "obec_name": c.get("NAZ_OBCE", ""), "connected": "", "text": re.sub(r"\s+", " ", text).strip(),
                 "url": c.get("OD_V_TEXT", "")})

# 5. Liberecký kraj card PDFs (list from the geoportal "Karty obcí" page); obec code by unique LAU name
lbc = {}
for c in json.load(open(raw / "lbc_cards.json")):
    lbc.setdefault(c["url"].rsplit("/", 1)[1].rsplit(".", 1)[0], c)
for f in sorted((raw / "cz_pdf" / "lbc").glob("*.txt")):
    s, c = f.read_text(), lbc.get(f.stem, {})
    text = cut(s, "\nVODOVOD", ["\nKANALIZACE", "\nNOUZOVÉ", "Nouzové zásobování"])
    text = re.sub(r"Plán rozvoje vodovodů a kanalizací Libereckého kraje.*|A\.3\. Popis vodovodů.*", " ", text)
    rows.append({"region": "lbc", "card": f.stem, "lau_id": "", "name": c.get("lokalita", ""), "obec_name": c.get("obec", ""),
                 "connected": "", "text": re.sub(r"\s+", " ", text).strip(), "url": c.get("url", "")})

cols = ["region", "card", "lau_id", "name", "obec_name", "connected", "text", "url"]
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for x in rows:
        w.writerow({k: x.get(k, "") for k in cols})
print(len(rows), "cards;", sum(1 for x in rows if x["lau_id"]), "with LAU code;", sum(1 for x in rows if x["text"]), "with text")

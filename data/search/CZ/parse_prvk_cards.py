"""Parse crawled PRVK municipality cards (karty obcí) into one row per card.

python3 data/search/CZ/parse_prvk_cards.py CARDDIR OUT.csv

CARDDIR holds <region>/<card id>.txt as written by crawl_prvk_cards.py. For every card: the municipality code (Kód obce),
the part name, people connected to the public supply (C.1, latest year with a value up to 2025) and the text of
"C.4 Vodovody – popis stávajícího stavu" (current state of the water supply).
"""
import csv, re, sys, pathlib

def section(s, a, b):
    i = s.find(a)
    if i < 0:
        return ""
    j = s.find(b, i)
    return s[i + len(a): j if j > 0 else None]

rows = []
for f in sorted(pathlib.Path(sys.argv[1]).glob("*/*.txt")):
    s = f.read_text()
    code = re.search(r"Kód obce\s+(\d{6})", s)
    title = s.splitlines()[0] if s else ""
    c1 = section(s, "C.1 Počet obyvatel připojených na vodovod", "C.2")
    lines = [l.strip() for l in c1.splitlines() if l.strip()]
    ys = [int(l) for l in lines if re.fullmatch(r"(19|20)\d\d", l)]
    rest = lines[lines.index(str(ys[-1])) + 1:] if ys else []
    total = {}
    while rest:  # blocks: part name, then one value per year
        name, vals, rest = rest[0], rest[1:1 + len(ys)], rest[1 + len(ys):]
        if name.lower().startswith("celkem"):
            continue
        for y, v in zip(ys, vals):
            v = v.replace(" ", "").replace("\xa0", "")
            if v.isdigit():
                total[y] = total.get(y, 0) + int(v)
    usable = [y for y in total if y <= 2025]
    conn = str(total[max(usable)]) if usable else ""
    c4 = section(s, "C.4 Vodovody – popis stávajícího stavu", "C.5")
    c4 = re.split(r"Bodové objekty|Liniové objekty", c4)[0]
    rows.append({"region": f.parent.name, "card": f.stem, "lau_id": code.group(1) if code else "",
                 "title": title.split(" - ")[0].strip(), "stav": (re.search(r"stav (\d+\. \d+\. \d{4})", title) or [None, ""])[1],
                 "connected": conn, "c4": re.sub(r"\s+", " ", c4).strip()})
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(len(rows), "cards", sum(1 for r in rows if r["lau_id"]), "with code", sum(1 for r in rows if r["connected"]), "with connected", sum(1 for r in rows if r["c4"]), "with C.4")

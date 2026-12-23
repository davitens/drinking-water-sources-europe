"""Candidate sources for each Irish electoral area not yet found, from two local inputs (not committed):

  1. the EPA register DrinkingWater_All_Data_2024.xlsx, sheet "4. All schemes by County" (exported to CSV), and
  2. the EPA audit reports (epa.ie/publications/compliance--enforcement/drinking-water/audit-reports/<council>/),
     first pages of each PDF, one JSON line per audit page (page, pdf, title, text).

    python data/search/IE/match_schemes.py <schemes.csv> <audits.jsonl> <out.csv>

A public scheme (Supply Type PWS, no end date) is a candidate for an electoral area when it belongs to the area's
council and its name contains a place word of the area's name (e.g. "Navan Mid-Meath Liscarton PWS" for Navan). Its
kind is the register's source type (GR, SP: groundwater; SU: surface water); for "Mixture" schemes the kind is read from
the newest audit of the scheme whose text states the source ("The source of the water is the River Slaney", "two
groundwater boreholes"). The output lists the candidates per area with the quotes; make_csv.py decides the rows.
"""
import csv
import json
import re
import sys
import unicodedata

COUNCIL = {  # LAU_ID prefix: (register Organisation Name, audit index slugs)
    "013104": ("Carlow County Council", ["carlow"]), "013204": ("Cavan County Council", ["cavan"]),
    "013304": ("Clare County Council", ["clare"]), "013404": ("Cork County Council", ["cork-county", "cork-city"]),
    "013504": ("Donegal County Council", ["donegal"]), "013604": ("Galway County Council", ["galway"]),
    "013704": ("Kerry County Council", ["kerry"]), "013804": ("Kildare County Council", ["kildare"]),
    "013904": ("Kilkenny County Council", ["kilkenny"]), "131004": ("Laois County Council", ["laois"]),
    "131104": ("Leitrim County Council", ["leitrim"]), "131204": ("Limerick City and County Council", ["limerick-county", "limerick-city"]),
    "131304": ("Longford County Council", ["longford"]), "131404": ("Louth County Council", ["louth"]),
    "131504": ("Mayo County Council", ["mayo"]), "131604": ("Meath County Council", ["meath"]),
    "131704": ("Monaghan County Council", ["monaghan"]), "131804": ("Offaly County Council", ["offaly"]),
    "131904": ("Roscommon County Council", ["roscommon"]), "132004": ("Sligo County Council", ["sligo"]),
    "132104": ("Tipperary County Council", ["tipperary"]), "132204": ("Waterford City and County Council", ["waterford-county", "waterford-city"]),
    "132304": ("Westmeath County Council", ["westmeath"]), "132404": ("Wexford County Council", ["wexford"]),
    "132504": ("Wicklow County Council", ["wicklow"]),
}
STOP = {"west", "east", "north", "south", "rural", "urban", "city", "central", "cork", "town", "regional", "public",
        "water", "supply", "scheme", "pws", "the", "and", "on", "in"}
GW = r"borehole|groundwater|ground water|\bwells?\b|spring|wellfield|artesian"
SW = r"\briver\b|\blough\b|\blake\b|impound|\bdam\b|\bstream\b|surface water|reservoir at|upper reservoir|canal"
SRC = re.compile(r"[^.]{0,160}(?:source|sourced|abstract|abstrat|water taken from|water from|served by|supplied from|"
                 r"supplied by)[^.]{0,220}\.", re.I)


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def words(s):
    return {w for w in re.findall(r"[a-z]{4,}", fold(s)) if w not in STOP}


def kind_of(sentence):
    s = fold(sentence)
    s = re.sub(r"(treated|service|storage|high level|clear water|final water)[a-z ]{0,20}reservoirs?", " ", s)
    g, w = bool(re.search(GW, s)), bool(re.search(SW, s))
    return "both" if g and w else "Groundwater" if g else "Surface water" if w else ""


def main(schemes_csv, audits_jsonl, out_csv):
    sch = [r for r in csv.DictReader(open(schemes_csv, encoding="utf-8")) if r["Supply Type"].strip() == "PWS"
           and not r["Scheme End Date"]]
    audits = [json.loads(l) for l in open(audits_jsonl, encoding="utf-8")]
    for a in audits:
        a["date"] = (re.findall(r"(\d{8})\.php$|(\d{2}\.?\d{2}\.?\d{2,4})", a["page"]) or [("", "")])[0]
        a["flat"] = re.sub(r"\s+", " ", a.get("text", ""))
    lea = [r for r in csv.DictReader(open("data/search/IE.csv", encoding="utf-8")) if r["status"] != "found"]
    rows = []
    for r in lea:
        org, slugs = COUNCIL[r["lau_id"][:6]]
        aw = words(r["municipality"])
        cands = {}
        for s in sch:
            if s["Organisation Name"].strip() == org and aw & words(s["Scheme Name"]):
                cands[s["Scheme Code"]] = (s, "named after the area")
        for a in audits:  # an audit introduction that names the area's town: its scheme serves the town
            intro = re.search(r"Introduction (.{0,700})", a["flat"])
            if a["council"] not in slugs or not intro or not aw & words(intro.group(1)):
                continue
            tw = words(a.get("title", ""))
            for s in sch:
                sw = words(s["Scheme Name"]) - {"rwss", "regional", "supply"}
                if s["Organisation Name"].strip() == org and sw and sw <= tw and s["Scheme Code"] not in cands:
                    cands[s["Scheme Code"]] = (s, "town named in audit: " + intro.group(1)[:300])
        for s, via in cands.values():
            st = s["Source Type"].strip()
            kind = {"GR": "Groundwater", "SP": "Groundwater", "SU": "Surface water"}.get(st, "")
            sw = words(s["Scheme Name"]) - {"rwss", "regional", "supply"}
            # audits of this scheme: every distinctive word of the scheme name is in the audit title
            hits = [a for a in audits if a["council"] in slugs and a["flat"] and sw and sw <= words(a.get("title", ""))]
            hits.sort(key=lambda a: a["page"], reverse=True)
            found = []  # (kind, sentence, audit) for every source sentence of the matching audits
            for a in hits:
                for m in SRC.finditer(a["flat"]):
                    k = kind_of(m.group(0))
                    if k and not re.search(r"not (been )?(visited|inspected)|should|recommend", m.group(0), re.I):
                        found.append((k, m.group(0).strip(), a))
            kinds = {k for k, _, _ in found}
            audit_kind = "" if not found else found[0][0] if len(kinds) == 1 else "both"
            quote = " | ".join(dict.fromkeys(x for _, x, _ in found))[:900]
            page = "; ".join(dict.fromkeys(a["page"] for _, _, a in found))
            pdf = "; ".join(dict.fromkeys(a.get("pdf", "") for _, _, a in found))
            rows.append({"lau_id": r["lau_id"], "municipality": r["municipality"], "population": r["population"],
                         "scheme": s["Scheme Name"].strip(), "code": s["Scheme Code"].strip(), "register_type": st,
                         "scheme_pop": s["Population Served"], "kind": kind or audit_kind,
                         "audit_kind": audit_kind, "audits": len(hits), "via": via, "quote": quote, "audit_page": page, "pdf": pdf})
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "candidates for", len({r["lau_id"] for r in rows}), "of", len(lea), "areas")


if __name__ == "__main__":
    main(*sys.argv[1:4])

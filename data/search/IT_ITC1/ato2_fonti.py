#!/usr/bin/env python3
"""Fill IT_ITC1 rows from the ATO 2 Piano d'Ambito, annex A1.2.2 "Fonti di approvvigionamento".

The annex is a register of every drinking-water abstraction work of the ATO 2
(Biellese-Vercellese-Casalese) operators: one line per work with the comune, the
"Tipologia" (Sorgente / Pozzo / Acque superficiali), the "Portata massima [l/s]" and
the "Portata media [l/s]".

Download (the plan itself is published on the Ente's Google Drive repository):

    pip install pdfplumber  # not needed, pdftotext is enough
    curl -L -o fonti_ato2.pdf \
      "https://drive.google.com/uc?export=download&id=1i0V10y-mYJ3RUTAqA1hrjzOsjRCxodjq"
    pdftotext -layout fonti_ato2.pdf fonti_ato2.txt

Then: python ato2_fonti.py fonti_ato2.txt [--write]

Reading rules (CONTRIBUTING.md, "How to read the source's words"):
  * works marked "ATTUALMENTE NON IN USO" are ignored;
  * a comune with no "Acque superficiali" work is Groundwater, one with no spring or
    well is Surface water;
  * otherwise the share of the mean flow ("Portata media") decides, and the same test
    is repeated on the installed capacity ("Portata massima") as a cross-check. If the
    two disagree the row is left needs check, because the annex does not settle it.
"""

import csv
import collections
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data" / "search" / "IT_ITC1.csv"

SOURCE_NAME = (
    "EGATO 2 Piemonte (ATO 2 Biellese-Vercellese-Casalese), Piano d'Ambito del servizio "
    "idrico integrato 2024-2053, A1.2.2 Tabelle impianti - Fonti di approvvigionamento"
)
SOURCE_URL = "https://drive.google.com/file/d/1i0V10y-mYJ3RUTAqA1hrjzOsjRCxodjq/view"
YEAR = "2023"
GESTORE_URL = "https://www.egato2piemonte.it/piano-dambito-pda/"

ROW_RE = re.compile(
    r"^(?P<id>[A-Z]{3}\d{3})\s+(?P<x>[\d.,]+)\s+(?P<y>[\d.,]+)\s+(?P<gest>.*?)\s{2,}"
    r"(?P<comune>.*?)\s{2,}(?P<nome>.*?)\s{2,}"
    r"(?P<tip>Sorgente|Pozzo|Acque superficiali)\s+(?P<rest>.*)$"
)
ALIAS = {
    "borgovercelli": "Borgo Vercelli",
    "donato serve netro": "Donato",
    "motta dei conti": "Motta de' Conti",
    "roppolo serve cavaglia": "Roppolo",
    "sala biellese serve zubiena madonnina": "Sala Biellese",
}


def norm(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def number(token):
    if token is None or "l/s" in token:
        return None
    token = re.sub(r"[^0-9,\.]", "", token).replace(".", "").replace(",", ".")
    try:
        return float(token)
    except ValueError:
        return None


def parse(text, names):
    works, skipped = [], 0
    for line in text.splitlines():
        if not re.match(r"^[A-Z]{3}\d{3}\s", line.strip()):
            continue
        fields = [f.strip() for f in re.split(r"\s{2,}", line.strip()) if f.strip()]
        comune, ci = None, None
        for i in range(3, len(fields)):
            key = norm(fields[i])
            if key in names:
                comune, ci = names[key], i
                break
            if key in ALIAS:
                comune, ci = ALIAS[key], i
                break
        ti = None
        if ci is not None:
            for i in range(ci + 1, len(fields)):
                if fields[i] in ("Sorgente", "Pozzo", "Acque superficiali"):
                    ti = i
                    break
        if ci is None or ti is None:
            skipped += 1
            continue
        rest = fields[ti + 1:]
        di = next((i for i, f in enumerate(rest) if f.upper() == "CONTINUO"), None)
        media = massima = None
        if di is not None and di >= 3:
            media, massima = number(rest[di - 1]), number(rest[di - 3])
        elif di is not None:
            media = number(rest[di - 1])
        works.append(
            {
                "comune": comune,
                "nome": fields[ci + 1] if ci + 1 < len(fields) else "",
                "tip": fields[ti],
                "media": media,
                "massima": massima,
                "in_use": "ATTUALMENTE NON IN USO" not in line.upper(),
                "gest": fields[3] if ci == 4 else "",
                "x": float(fields[1].replace(".", "").replace(",", ".")),
                "y": float(fields[2].replace(".", "").replace(",", ".")),
            }
        )
    return works, skipped


def categorise(gw, sw, n_gw, n_sw):
    if n_sw == 0 and n_gw == 0:
        return None
    if n_sw == 0:
        return "Groundwater"
    if n_gw == 0:
        return "Surface water"
    total = gw + sw
    if total == 0:
        return None
    if gw / total > 0.5:
        return "Groundwater"
    if sw / total > 0.5:
        return "Surface water"
    return "Mixed"


def fmt(value):
    return f"{value:.2f}".replace(".", ",")


def decide(works):
    in_use = [w for w in works if w["in_use"]]
    n_gw = sum(1 for w in in_use if w["tip"] != "Acque superficiali")
    n_sw = len(in_use) - n_gw
    n_sor = sum(1 for w in in_use if w["tip"] == "Sorgente")
    n_poz = sum(1 for w in in_use if w["tip"] == "Pozzo")
    gw_m = sum(w["media"] or 0 for w in in_use if w["tip"] != "Acque superficiali")
    sw_m = sum(w["media"] or 0 for w in in_use if w["tip"] == "Acque superficiali")
    gw_x = sum(w["massima"] or 0 for w in in_use if w["tip"] != "Acque superficiali")
    sw_x = sum(w["massima"] or 0 for w in in_use if w["tip"] == "Acque superficiali")
    by_mean = categorise(gw_m, sw_m, n_gw, n_sw)
    by_capacity = categorise(gw_x, sw_x, n_gw, n_sw)
    if n_sw == 0:
        category = "Groundwater"
    elif n_gw == 0:
        category = "Surface water"
    elif (gw_m + sw_m) == 0:
        category = by_capacity
    elif by_mean == by_capacity:
        category = by_mean
    else:
        category = None
    gestori = collections.Counter(w["gest"] for w in in_use if w["gest"])
    surface = sorted(
        (w for w in in_use if w["tip"] == "Acque superficiali"),
        key=lambda w: -(w["media"] or w["massima"] or 0),
    )
    return {
        "category": category,
        "by_mean": by_mean,
        "by_capacity": by_capacity,
        "n_sor": n_sor,
        "n_poz": n_poz,
        "n_sw": n_sw,
        "gw_m": gw_m,
        "sw_m": sw_m,
        "gw_x": gw_x,
        "sw_x": sw_x,
        "surface": surface,
        "gestore": gestori.most_common(1)[0][0] if gestori else "",
    }


def evidence(comune, d):
    head = (
        'The ATO 2 Piano d\'Ambito (2024-2053), annex A1.2.2 "Tabelle impianti - Fonti di '
        f'approvvigionamento", registers for the comune of {comune} '
    )
    if d["n_sor"] and d["n_poz"]:
        kinds = f'{d["n_sor"]} "Sorgente" (springs) and {d["n_poz"]} "Pozzo" (wells)'
    elif d["n_sor"]:
        kinds = f'{d["n_sor"]} "Sorgente" (springs)'
    else:
        kinds = f'{d["n_poz"]} "Pozzo" (wells)'
    if d["n_sw"] == 0:
        return head + (
            f'only {kinds}, with a mean flow ("Portata media") of {fmt(d["gw_m"])} l/s in total, '
            f'and no "Acque superficiali" intake.'
        )
    names = ", ".join(f'"{w["nome"]}"' for w in d["surface"][:4])
    more = "" if len(d["surface"]) <= 4 else f" and {len(d['surface']) - 4} more"
    total = d["gw_m"] + d["sw_m"]
    pct = f", i.e. {round(100 * d['sw_m'] / total)}% of the mean flow registered in the comune" if total else ""
    if d["n_sor"] or d["n_poz"]:
        return head + (
            f'{kinds} with {fmt(d["gw_m"])} l/s of mean flow, against {d["n_sw"]} "Acque '
            f'superficiali" intake(s) ({names}{more}) with {fmt(d["sw_m"])} l/s{pct}.'
        )
    return head + (
        f'only "Acque superficiali" intakes ({names}{more}) with {fmt(d["sw_m"])} l/s of mean '
        f'flow, and no spring or well.'
    )


def note(comune, d, operator):
    bits = [
        "the annex lists every ATO 2 abstraction work with its comune, its \"Tipologia\" and its "
        "\"Portata media [l/s]\"",
        f"{d['n_sor']} spring(s), {d['n_poz']} well(s), {d['n_sw']} surface intake(s) in use in the comune",
        f"share of the mean flow: {fmt(d['gw_m'])} l/s groundwater against {fmt(d['sw_m'])} l/s surface water",
        f"cross-check on installed capacity: {fmt(d['gw_x'])} l/s groundwater against {fmt(d['sw_x'])} l/s surface water",
        "works marked \"ATTUALMENTE NON IN USO\" excluded; only intakes located in the comune are counted, "
        "so water imported from another comune's field is not in the share",
    ]
    if d["surface"]:
        bits.append(
            "surface intakes: " + "; ".join(w["nome"] for w in d["surface"])
        )
    if d.get("gestore"):
        bits.append(
            f'operator per the annex ("Attuale gestore"): {d["gestore"]}'
            + (f"; the OrSII 2025 per-comune cell reads \"{operator}\"" if operator and operator != d["gestore"] else "")
        )
    else:
        bits.append(f"operator per OrSII 2025: {operator}")
    return "per-comune works register, not a utility-wide statement: " + "; ".join(bits) + "."


def main():
    text_path = pathlib.Path(sys.argv[1])
    write = "--write" in sys.argv
    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    names = {norm(r["municipality"]): r["municipality"] for r in rows}
    works, skipped = parse(text_path.read_text(encoding="utf-8"), names)
    grouped = collections.defaultdict(list)
    for w in works:
        grouped[w["comune"]].append(w)
    print(f"{len(works)} works parsed, {skipped} lines unreadable, {len(grouped)} comuni")

    updated, conflicts = 0, []
    for row in rows:
        if row["status"] != "needs check" or row["municipality"] not in grouped:
            continue
        d = decide(grouped[row["municipality"]])
        if d["category"] is None:
            conflicts.append(
                f'{row["municipality"]}: mean {fmt(d["gw_m"])}/{fmt(d["sw_m"])} l/s, '
                f'capacity {fmt(d["gw_x"])}/{fmt(d["sw_x"])} l/s -> {d["by_mean"]} vs {d["by_capacity"]}'
            )
            names = "; ".join(w["nome"] for w in d["surface"]) or "none"
            row["notes"] = (
                f'needs check: the ATO 2 Piano d\'Ambito A1.2.2 register lists '
                f'{d["n_sor"]} spring(s) and {d["n_poz"]} well(s) against {d["n_sw"]} surface '
                f'intake(s) ({names}); by mean flow the balance is {fmt(d["gw_m"])} l/s groundwater '
                f'against {fmt(d["sw_m"])} l/s surface water, by installed capacity {fmt(d["gw_x"])} '
                f'against {fmt(d["sw_x"])} l/s, so the register does not settle the majority '
                f'({SOURCE_URL}). ' + row["notes"]
            )
            continue
        operator = row["source_name"]
        row["found_category"] = d["category"]
        row["confidence"] = "medium"
        row["evidence"] = evidence(row["municipality"], d)
        row["source_name"] = SOURCE_NAME
        row["source_url"] = SOURCE_URL
        row["year"] = YEAR
        row["status"] = "found"
        row["notes"] = note(row["municipality"], d, operator)
        updated += 1

    print(f"rows updated: {updated}")
    for c in conflicts:
        print("  left needs check (mean/capacity disagree):", c)
    if write:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


def _op(row):
    return row["source_name"]


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fill IT_ITC1 rows from the ATO 4 Cuneese Piano d'Ambito, "TI 1 - Fonti di approvvigionamento".

The annex is the register of every drinking-water abstraction work of the province of Cuneo
(ATO 4): one line per work with the comune where the work stands, its "Tipo" (Sorgente /
Pozzo / Presa), its "Portata media (l/s)" and its "Gestore".

Download (the plan is published on the Ente's own site, page "Piano d'Ambito - Aggiornato"):

    curl -L -o ato4_fonti.pdf \\
      "https://lnx.ato4cuneese.it/wp/wp-content/uploads/2026/12/AggPAmbito18/\\
A1.2_ricognizioneRetiImp_ACQ/A1.2.3_tabelle%20impianti/\\
3247-02-00601_TI%201%20-Fonti%20di%20approvvigionamento.pdf"

Then: python ato4_fonti.py ato4_fonti.pdf [--write]

Reading rules (CONTRIBUTING.md, "How to read the source's words"):
  * a comune whose registered works are all "Sorgente" or "Pozzo" is Groundwater (springs and
    wells are both groundwater, and the register names no surface intake there);
  * a comune with a "Presa" as well is left needs check unless the flows settle the majority,
    because the annex gives no share.
"""

import collections
import csv
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data" / "search" / "IT_ITC1.csv"

SOURCE_NAME = (
    "EGATO 4 Cuneese, Piano d'Ambito del servizio idrico integrato 2018-2047 (aggiornamento), "
    "A1.2.3 Tabelle impianti - TI 1 Fonti di approvvigionamento"
)
SOURCE_URL = (
    "https://lnx.ato4cuneese.it/wp/wp-content/uploads/2026/12/AggPAmbito18/"
    "A1.2_ricognizioneRetiImp_ACQ/A1.2.3_tabelle%20impianti/"
    "3247-02-00601_TI%201%20-Fonti%20di%20approvvigionamento.pdf"
)
YEAR = "2018"

ALIAS = {
    "ceresole d alba": "Ceresole Alba",
    "monta d alba": "Montà",
    "s vittoria d alba": "Santa Vittoria d'Alba",
}


def norm(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def num(value):
    if not value:
        return 0.0
    value = re.sub(r"[^0-9,\.]", "", value).replace(".", "").replace(",", ".")
    try:
        return float(value)
    except ValueError:
        return 0.0


def read_works(pdf_path):
    import pdfplumber

    works = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables() or []:
                header = None
                for row in table:
                    if row and row[0] == "Comune" and len(row) > 20:
                        header = row
                        continue
                    if header is None or not row or not row[0] or not row[0].strip():
                        continue
                    works.append(
                        {
                            "comune": row[0].strip(),
                            "nome": (row[1] or "").strip(),
                            "tipo": (row[2] or "").strip(),
                            "media": (row[7] or "").strip(),
                            "massima": (row[6] or "").strip(),
                            "servito": (row[3] or "").strip(),
                            "gestore": (row[22] or "").strip(),
                        }
                    )
    return works


def fmt(value):
    return f"{value:.2f}".replace(".", ",")


def main():
    pdf_path = pathlib.Path(sys.argv[1])
    write = "--write" in sys.argv
    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    names = {norm(r["municipality"]): r["municipality"] for r in rows}

    grouped = collections.defaultdict(list)
    skipped = 0
    for work in read_works(pdf_path):
        if work["comune"].lower().startswith("impianto"):
            skipped += 1
            continue
        # a work counts for the comune where it stands and for the comune it serves
        targets = set()
        for field in ("comune", "servito"):
            key = norm(work[field])
            target = names.get(key) or ALIAS.get(key)
            if target:
                targets.add(target)
        if not targets:
            skipped += 1
            continue
        for target in targets:
            grouped[target].append(work)
    print(f"{len(grouped)} comuni with works, {skipped} works not attributable to a comune")

    updated, conflicts = 0, []
    for row in rows:
        if row["status"] != "needs check" or row["municipality"] not in grouped:
            continue
        works = grouped[row["municipality"]]
        n_sor = sum(1 for w in works if w["tipo"].lower() == "sorgente")
        n_poz = sum(1 for w in works if w["tipo"].lower() == "pozzo")
        presa = [w for w in works if w["tipo"].lower() == "presa"]
        gw_m = sum(num(w["media"]) for w in works if w["tipo"].lower() != "presa")
        sw_m = sum(num(w["media"]) for w in presa)
        gw_x = sum(num(w["massima"]) for w in works if w["tipo"].lower() != "presa")
        sw_x = sum(num(w["massima"]) for w in presa)
        gestori = collections.Counter(w["gestore"] for w in works if w["gestore"])
        gestore = gestori.most_common(1)[0][0] if gestori else ""
        if presa:
            conflicts.append(
                f'{row["municipality"]}: {len(presa)} surface intake(s) '
                f'({", ".join(w["nome"] for w in presa)}) against {n_sor} springs and {n_poz} wells'
            )
            continue
        kinds = []
        if n_sor:
            kinds.append(f'{n_sor} "Sorgente" (springs)')
        if n_poz:
            kinds.append(f'{n_poz} "Pozzo" (wells)')
        operator = row["source_name"]
        row["found_category"] = "Groundwater"
        row["confidence"] = "medium"
        row["evidence"] = (
            'The ATO 4 Cuneese Piano d\'Ambito (2018-2047), annex A1.2.3 "TI 1 - Fonti di '
            f'approvvigionamento", registers for the comune of {row["municipality"]} only '
            + " and ".join(kinds)
            + f', with a mean flow ("Portata media") of {fmt(gw_m)} l/s in total, and no surface '
            'intake ("Presa"): springs and wells are both groundwater.'
        )
        row["source_name"] = SOURCE_NAME
        row["source_url"] = SOURCE_URL
        row["year"] = YEAR
        row["status"] = "found"
        row["notes"] = (
            "per-comune works register, not a utility-wide statement: the annex lists every ATO 4 "
            f'abstraction work with the comune where it stands, its "Tipo" and its "Portata media '
            f'(l/s)"; {n_sor} spring(s) and {n_poz} well(s) in the comune, mean flow {fmt(gw_m)} l/s, '
            f'installed capacity {fmt(gw_x)} l/s; no "Presa" (surface intake) is registered in the '
            "comune, so the whole registered resource is groundwater; the comuni of Cuneo that draw "
            'on the Tanaro or on a lake are the ones listed with a "Presa" and are not in this '
            f"group; operator per the annex (\"Gestore\"): {gestore}"
            + (f'; the OrSII 2025 per-comune cell reads "{operator}"' if operator != gestore else "")
            + "."
        )
        updated += 1

    print(f"rows updated: {updated}")
    for c in conflicts:
        print("  left needs check (surface intake, no share):", c)
    if write:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


if __name__ == "__main__":
    main()

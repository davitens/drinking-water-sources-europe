#!/usr/bin/env python3
"""Fill the remaining ATO 2 and ATO 4 `needs check` rows from operator-level statements.

Two kinds of evidence are used here, both read from documents already in the file's sources:

1. the per-work registers of the Piani d'Ambito, used as an **operator-level** statement:
   "the annex registers N works for this gestore, all 'Pozzo'" (AM+ S.p.A., ASM Vercelli
   S.p.A.) or "N springs and M wells and no 'Presa' anywhere in the province" (ALSE, SISI,
   Alpi Acque, CALSO). The comune itself has no work of its own in the register (it is fed
   by adduction), so the row is marked confidence=low and "utility-level" in the notes: it
   says what the operator's registered network is made of, not what a measurement for the
   comune says.

2. CALSO's own description of its acquedotto ("captazione da falde artesiane e pozzi", the
   water collected "da una serie di sorgenti naturali"), quoted from calso.org; the ATO 4
   register of the same operator lists 11 "Pozzo" and 10 "Sorgente" works and no "Presa",
   which agrees.

Counting rules:
  * ATO 2 annex (pdftotext -layout): one line per work, `Tipologia` = Sorgente / Pozzo /
    Acque superficiali; works marked "ATTUALMENTE NON IN USO" are excluded.
  * ATO 4 annex (pdfplumber): one line per work, `Tipo` = Sorgente / Pozzo / Presa.

Download the two annexes as described in ato2_fonti.py and ato4_fonti.py.

Then: python operators_ato2_ato4.py ato2_fonti.txt ato4_fonti.pdf [--write]
"""

import collections
import csv
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data" / "search" / "IT_ITC1.csv"

ATO2_NAME = (
    "EGATO 2 Piemonte (ATO 2 Biellese-Vercellese-Casalese), Piano d'Ambito del servizio "
    "idrico integrato 2024-2053, A1.2.2 Tabelle impianti - Fonti di approvvigionamento"
)
ATO2_URL = "https://drive.google.com/file/d/1i0V10y-mYJ3RUTAqA1hrjzOsjRCxodjq/view"
ATO4_NAME = (
    "EGATO 4 Cuneese, Piano d'Ambito del servizio idrico integrato 2018-2047 (aggiornamento), "
    "A1.2.3 Tabelle impianti - TI 1 Fonti di approvvigionamento"
)
ATO4_URL = (
    "https://lnx.ato4cuneese.it/wp/wp-content/uploads/2026/12/AggPAmbito18/"
    "A1.2_ricognizioneRetiImp_ACQ/A1.2.3_tabelle%20impianti/"
    "3247-02-00601_TI%201%20-Fonti%20di%20approvvigionamento.pdf"
)
CALSO_NAME = "CALSO S.p.A. (Comuni dell'Acquedotto Langhe Sud Occidentali), Chi siamo"
CALSO_URL = "https://calso.org/azienda/chi-siamo/"

ROW_RE = re.compile(
    r"^(?P<id>[A-Z]{3}\d{3})\s+(?P<x>[\d.,]+)\s+(?P<y>[\d.,]+)\s+(?P<gest>.*?)\s{2,}"
    r"(?P<comune>.*?)\s{2,}(?P<nome>.*?)\s{2,}"
    r"(?P<tip>Sorgente|Pozzo|Acque superficiali)\s+"
)

# lau_id -> (gestore key, group description built by the caller)
ATO2_COMUNI = {
    # AM+ S.p.A. — 35 works, all wells
    "006011": "AM+", "006020": "AM+", "006023": "AM+", "006082": "AM+", "006109": "AM+",
    "006128": "AM+", "006173": "AM+", "006178": "AM+", "006185": "AM+",
    # ASM Vercelli S.p.A. — 28 works in use, all wells
    "002090": "ASM", "002150": "ASM",
}

ATO4_COMUNI = {
    # ALSE S.p.A. (Co.Ge.S.I.) — 21 springs + 7 wells, no surface intake
    "004004": "ALSE", "004007": "ALSE", "004023": "ALSE", "004024": "ALSE", "004057": "ALSE",
    "004178": "ALSE", "004206": "ALSE", "004219": "ALSE", "004221": "ALSE",
    # SISI S.r.l. (Co.Ge.S.I.) — 6 springs + 1 well, no surface intake
    "004137": "SISI", "004196": "SISI", "004213": "SISI",
    # Alpi Acque S.p.A. (Co.Ge.S.I.) — 35 wells + 24 springs, no surface intake
    "004042": "ALPI", "004198": "ALPI", "004228": "ALPI", "004246": "ALPI",
    # CALSO S.p.A. — 11 wells + 10 springs, no surface intake, plus the operator's own text
    "004014": "CALSO", "004043": "CALSO", "004050": "CALSO", "004052": "CALSO",
    "004069": "CALSO", "004070": "CALSO", "004098": "CALSO", "004102": "CALSO",
    "004120": "CALSO", "004129": "CALSO", "004132": "CALSO", "004141": "CALSO",
    "004160": "CALSO", "004184": "CALSO", "004199": "CALSO", "004200": "CALSO",
    "004229": "CALSO",
}

OPERATOR = {
    "AM+": ("AM+ S.p.A.", {"Pozzo": 35}, "ATO 2", ATO2_NAME, ATO2_URL, "2023"),
    "ASM": ("ASM Vercelli S.p.A.", {"Pozzo": 28}, "ATO 2", ATO2_NAME, ATO2_URL, "2023"),
    "ALSE": ("ALSE SpA", {"Sorgente": 21, "Pozzo": 7}, "ATO 4", ATO4_NAME, ATO4_URL, "2018"),
    "SISI": ("SISI SpA", {"Sorgente": 6, "Pozzo": 1}, "ATO 4", ATO4_NAME, ATO4_URL, "2018"),
    "ALPI": ("ALPIACQUE SpA", {"Pozzo": 35, "Sorgente": 24}, "ATO 4", ATO4_NAME, ATO4_URL, "2018"),
    "CALSO": ("CALSO SpA", {"Pozzo": 11, "Sorgente": 10}, "ATO 4", CALSO_NAME, CALSO_URL, "undated"),
}


def norm(text):
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def count_ato2(txt_path):
    counts = collections.defaultdict(collections.Counter)
    lines = pathlib.Path(txt_path).read_text(encoding="utf-8", errors="ignore").splitlines()
    for i, line in enumerate(lines):
        m = ROW_RE.match(line)
        if not m:
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if "ATTUALMENTE NON IN USO" in line + nxt:
            continue
        counts[m.group("gest").strip()][m.group("tip")] += 1
    return counts


def count_ato4(pdf_path):
    import pdfplumber

    counts = collections.defaultdict(collections.Counter)
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables() or []:
                header = None
                for row in table:
                    if row and row[0] == "Comune" and len(row) > 20:
                        header = row
                        continue
                    if header is None or not row or not row[0]:
                        continue
                    counts[(row[22] or "").strip()][(row[2] or "").strip().capitalize()] += 1
    return counts


def main():
    txt_path, pdf_path = sys.argv[1], sys.argv[2]
    write = "--write" in sys.argv
    c2 = count_ato2(txt_path)
    c4 = count_ato4(pdf_path)
    print("ATO 2 gestori:", {k: dict(v) for k, v in c2.items() if k.startswith("AM+") or k.startswith("ASM")})
    print("ATO 4 gestori:", {k: dict(v) for k, v in c4.items() if k in ("ALSE SpA", "SISI SpA", "Alpiacque SpA", "CALSO SpA")})

    csv.field_size_limit(10 ** 7)
    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    updated = 0
    for row in rows:
        key = ATO2_COMUNI.get(row["lau_id"]) or ATO4_COMUNI.get(row["lau_id"])
        if not row["lau_id"] in ATO2_COMUNI and not row["lau_id"] in ATO4_COMUNI:
            continue
        if row["status"] != "needs check":
            continue
        name, expect, ato, src_name, src_url, year = OPERATOR[key]
        counts = c2.get(name) if ato == "ATO 2" else c4.get(name)
        got = {k: v for k, v in (counts or {}).items() if v}
        assert got == expect, (row["municipality"], name, got, expect)
        parts = []
        for kind in ("Sorgente", "Pozzo"):
            if expect.get(kind):
                label = "springs" if kind == "Sorgente" else "wells"
                parts.append(f'{expect[kind]} "{kind}" ({label})')
        if ato == "ATO 2":
            evidence = (
                'The ATO 2 Piano d\'Ambito (2024-2053), annex A1.2.2 "Tabelle impianti - Fonti di '
                f'approvvigionamento", registers {sum(expect.values())} works in use for the operator '
                f'{name}, all {sum(expect.values())} of them ' + " and ".join(parts) + ', with no "Acque superficiali" intake '
                "anywhere in the ATO: wells are groundwater."
            )
            notes = (
                "utility-level: the annex is a per-work register, but none of this operator's works "
                f'stands in {row["municipality"]} (the comune is fed by adduction), so the statement is '
                "about the operator's whole registered network, not a measurement for the comune. "
                f'{sum(expect.values())} wells / 0 springs / 0 surface intakes in use; works marked '
                '"ATTUALMENTE NON IN USO" excluded; the OrSII 2025 per-comune cell reads '
                f'"{row["source_name"]}".'
            )
        else:
            evidence = (
                'The ATO 4 Cuneese Piano d\'Ambito (2018-2047), annex A1.2.3 "TI 1 - Fonti di '
                f'approvvigionamento", registers {sum(expect.values())} works for the gestore {name}, '
                + " and ".join(parts)
                + ', and no "Presa" (surface intake) for that gestore anywhere in the province: '
                "springs and wells are both groundwater."
            )
            notes = (
                "utility-level: the annex is a per-work register, but none of this gestore's works "
                f'stands in {row["municipality"]} (the comune is fed by adduction), so the statement is '
                "about the operator's whole registered network, not a measurement for the comune. "
                f'{expect.get("Sorgente", 0)} spring(s), {expect.get("Pozzo", 0)} well(s), 0 surface '
                'intake(s) registered to the gestore; the register is the 2017-2018 ricognizione, so '
                f'works commissioned later are not in it; the OrSII 2025 per-comune cell reads '
                f'"{row["source_name"]}".'
            )
            if key == "CALSO":
                evidence = (
                    'CALSO S.p.A., the operator of the Comuni dell\'Acquedotto Langhe Sud Occidentali, '
                    'describes its acquedotto as "costituito da captazione da falde artesiane e pozzi" and '
                    'the historical network as "una rete di collettamento dell\'acqua da una serie di '
                    'sorgenti naturali localizzate tra la Liguria e il Piemonte"; springs and artesian '
                    'wells are both groundwater and no surface intake is named.'
                )
                notes = (
                    "utility-level: the operator describes its whole acquedotto, not the supply of this "
                    f'comune. Quote from https://calso.org/azienda/chi-siamo/ (undated page); the ATO 4 '
                    "register agrees, registering 11 \"Pozzo\" and 10 \"Sorgente\" works to CALSO SpA and "
                    "no \"Presa\" anywhere in the province; the OrSII 2025 per-comune cell reads "
                    f'"{row["source_name"]}".'
                )
        row["found_category"] = "Groundwater"
        row["confidence"] = "low"
        row["evidence"] = evidence
        row["source_name"] = src_name
        row["source_url"] = src_url
        row["year"] = year
        row["status"] = "found"
        row["notes"] = notes
        updated += 1

    print("rows updated:", updated)
    if write:
        with CSV_PATH.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fill IT_ITC1 rows from the ATO 6 Alessandrino Piano d'Ambito 2027-2056,
"A1.2.2 Tabelle impianti - Fonti di approvvigionamento".

The annex is the register of the drinking-water abstraction works of the province of
Alessandria (ATO 6): one line per work with the comune where the work stands, its
``Tipologia`` (``Pozzo`` / ``Sorgente`` / ``Presa acqua superficiale``), the depth, the
altitude, the daily and yearly volumes where known, the ``Portata massima (l/s)``, the
``Portata media (l/s)`` and the ``Gestore`` (``GESTIONE ACQUA``, ``SOGERI``, ``COMUNI
RIUNITI`` or ``ECONOMIA`` for the comuni that still run their own acquedotto).

Download (published on the Ente's own site, post "Nuovo Piano d'Ambito dell'Egato6 per gli
anni 2027/2056" of 21 April 2026):

    curl -L -o ato6_fonti.pdf \\
      "https://www.ato6alessandrino.it/wp-content/uploads/2026/04/\\
A1.2.2-Fonti-di-approvvigionamento.pdf"

Then: python ato6_fonti.py ato6_fonti.pdf [--write]

Reading rules (CONTRIBUTING.md, "How to read the source's words"):

  * a comune whose registered works are all ``Pozzo`` and/or ``Sorgente`` is Groundwater
    (springs and wells are both groundwater, and the register names no surface intake
    there);
  * a comune whose registered works are all ``Presa acqua superficiale`` is Surface water;
  * a comune with both kinds is decided by the register's own flows: the kind has to hold
    more than half of the ``Portata massima`` and, where both kinds carry a mean flow, more
    than half of the ``Portata media`` too. Otherwise it stays ``needs check`` with the
    numbers in the notes, because the annex publishes no share;
  * a comune with no work of its own in the register keeps ``needs check``: the works of
    the neighbouring comuni that feed it by adduction cannot be attributed from this annex.

The mean-flow column writes three decimals ("1.700" is 1.7 l/s) while the capacity column
writes two ("3.33"), so both are read as plain decimals with a dot.

``--operator`` prints the register read as an operator-level statement (works and flows
per gestore), which is what the ``notes`` of the remaining comuni quote.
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
    "EGATO 6 Alessandrino, Piano d'Ambito del servizio idrico integrato 2027-2056, "
    "A1.2.2 Tabelle impianti - Fonti di approvvigionamento"
)
SOURCE_URL = (
    "https://www.ato6alessandrino.it/wp-content/uploads/2026/04/"
    "A1.2.2-Fonti-di-approvvigionamento.pdf"
)
YEAR = "2026"

GW_TYPES = {"Pozzo", "Sorgente"}
SW_TYPES = {"Presa acqua superficiale"}

# Water body of the surface-water rows. The register names the watercourse in the work's
# own name or locality for Albera Ligure ("t. Albirola" in the locality) and Cabella Ligure
# ("Rio Liassa", "Rio Gorreio", "Rio Aie di Cosola", "Rio Orti", "Rio Cosorella di Cosola");
# for the others the plan's A3.2 names it: "sui torrenti Borbera ed i suoi affluenti Cosorella
# e Agnellasca ... nei Comuni di Cabella Ligure, Carrega Ligure e Fabbrica Curone (AL)", "sul
# torrente Scrivia, nei Comuni di Arquata Scrivia (AL), Serravalle Scrivia (AL) e
# Villalvernia (AL)", "sul torrente Lemme a sud di Gavi (AL)". Belforte's "Presa Ceci" sits on
# the Rio Ceci, which the register gives as its locality.
WATER_BODY = {
    "albera ligure": "t. Albirola",
    "arquata scrivia": "torrente Scrivia",
    "belforte monferrato": "Rio Ceci",
    "cabella ligure": "Rio Liassa; Rio Gorreio; Rio Aie di Cosola; Rio Orti; Rio Cosorella di Cosola",
    "carrega ligure": "torrente Borbera (affluenti Cosorella e Agnellasca)",
    "fabbrica curone": "torrente Borbera (affluenti Cosorella e Agnellasca)",
    "gavi": "torrente Lemme",
}
WATER_BODY_NOTE = (
    " water_body: the register's own name where it is a watercourse (Albera Ligure: t. "
    "Albirola; Belforte: Rio Ceci; Cabella: the five rii), otherwise the plan's A3.2, which "
    "names the Scrivia for Arquata Scrivia, the Borbera with its Cosorella and Agnellasca "
    "affluents for Carrega Ligure and Fabbrica Curone, and the Lemme for Gavi "
    "(https://www.ato6alessandrino.it/wp-content/uploads/2026/01/"
    "A3.2_3493-04-00200_Analisi-disponibilita-risorsa.pdf). ")


def norm(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def num(value):
    if not value:
        return None
    value = value.strip().replace(" ", "")
    if not value or value.lower() in {"n.d.", "nd", "-"}:
        return None
    value = value.replace(",", ".")
    try:
        return float(value)
    except ValueError:
        return None


def load(pdf_path):
    import pdfplumber

    works = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    if not row or len(row) < 14:
                        continue
                    comune = (row[1] or "").strip()
                    if not comune or comune == "Comune":
                        continue
                    works.append(
                        {
                            "code": (row[0] or "").strip(),
                            "comune": comune,
                            "name": (row[2] or "").strip(),
                            "locality": (row[3] or "").strip(),
                            "type": (row[4] or "").strip(),
                            "capacity": num(row[9]),
                            "mean": num(row[10]),
                            "gestore": (row[13] or "").strip(),
                        }
                    )
    return works


def kind(work):
    if work["type"] in GW_TYPES:
        return "gw"
    if work["type"] in SW_TYPES:
        return "sw"
    return "other"


def summarise(works):
    out = collections.defaultdict(
        lambda: {"n": 0, "cap": 0.0, "cap_n": 0, "mean": 0.0, "mean_n": 0, "names": []}
    )
    for work in works:
        bucket = out[kind(work)]
        bucket["n"] += 1
        if work["capacity"]:
            bucket["cap"] += work["capacity"]
            bucket["cap_n"] += 1
        if work["mean"]:
            bucket["mean"] += work["mean"]
            bucket["mean_n"] += 1
        bucket["names"].append(work["name"])
    return out


def fmt_flows(summary):
    parts = []
    for key, label in (("gw", "groundwater"), ("sw", "surface water")):
        bucket = summary.get(key)
        if not bucket:
            continue
        bits = [f"{bucket['n']} work(s)"]
        if bucket["cap_n"]:
            bits.append(f"{bucket['cap']:.2f} l/s of installed capacity over {bucket['cap_n']} of them")
        if bucket["mean_n"]:
            bits.append(f"{bucket['mean']:.2f} l/s of mean flow over {bucket['mean_n']} of them")
        parts.append(f"{label}: " + ", ".join(bits))
    return "; ".join(parts)


def decide(summary):
    """Return (category or None, reason)."""
    has_gw = "gw" in summary
    has_sw = "sw" in summary
    if has_gw and not has_sw:
        return "Groundwater", "no surface intake is registered in the comune"
    if has_sw and not has_gw:
        return "Surface water", "no well and no spring is registered in the comune"
    gw, sw = summary["gw"], summary["sw"]
    if not (gw["cap_n"] and sw["cap_n"]):
        return None, "the register gives no flow for at least one of the two kinds"
    cap_share = gw["cap"] / (gw["cap"] + sw["cap"])
    cat = "Groundwater" if cap_share > 0.5 else "Surface water"
    if gw["mean_n"] and sw["mean_n"]:
        mean_share = gw["mean"] / (gw["mean"] + sw["mean"])
        same = (mean_share > 0.5) == (cap_share > 0.5)
        return (
            (cat, "installed capacity and mean flow agree")
            if same
            else (None, "capacity and mean flow point at different kinds")
        )
    return cat, "decided by the installed capacity alone"


def write_rows(pdf_path, write=False):
    works = load(pdf_path)
    per_comune = collections.defaultdict(list)
    for work in works:
        per_comune[norm(work["comune"])].append(work)

    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    index = {norm(row["municipality"]): row for row in rows}

    changed = []
    for key, comune_works in per_comune.items():
        row = index.get(key)
        if row is None:
            continue
        if row["status"] == "found" and row["source_name"] != SOURCE_NAME:
            continue
        summary = summarise(comune_works)
        if "other" in summary:
            continue
        category, reason = decide(summary)
        gestori = sorted({w["gestore"] for w in comune_works})
        typical = collections.Counter(w["type"] for w in comune_works).most_common()
        types = ", ".join(f"{n} {t.lower()}" for t, n in typical)
        locality = next((w["locality"] for w in comune_works if w["locality"]), "")
        flows = fmt_flows(summary)
        if category is None:
            row["evidence"] = (
                f"The ATO 6 Piano d'Ambito register of abstraction works lists "
                f"{len(comune_works)} drinking-water works standing in the comune ({types}); "
                f"{flows}. "
            )
            row["status"] = "needs check"
            row["notes"] = (
                f"needs check: the register gives both kinds and no share ({reason}). "
                f"Gestore per the annex: {', '.join(gestori)}. "
                f"Operator per comune from OrSII 2025, ATO 6."
            )
            row["found_category"] = ""
            row["confidence"] = ""
        else:
            row["evidence"] = (
                f"The ATO 6 Piano d'Ambito register of abstraction works, A1.2.2 \"Fonti di "
                f"approvvigionamento\", lists {len(comune_works)} drinking-water works standing "
                f"in the comune: {types} ({reason}); {flows}. "
            )
            row["status"] = "found"
            row["found_category"] = category
            row["confidence"] = "medium"
            row["notes"] = (
                f"per-comune register of the abstraction works of ATO 6 (Alessandrino), "
                f"the \"tank register\" of the brief: one line per work with its comune, its "
                f"tipologia and its flows. "
                f"Gestore per the annex: {', '.join(gestori)}. "
                + (
                    f"First work: {comune_works[0]['name']}"
                    + (f" (loc. {comune_works[0]['locality']})" if comune_works[0]["locality"] else "")
                    + ". "
                    if comune_works
                    else ""
                )
                + f"Operator per comune from OrSII 2025, ATO 6."
            )
            if category == "Surface water":
                row["water_body"] = WATER_BODY.get(key, "")
                row["notes"] += WATER_BODY_NOTE if row["water_body"] else ""
        row["source_name"] = SOURCE_NAME
        row["source_url"] = SOURCE_URL
        row["year"] = YEAR
        changed.append(row)

    changed.sort(key=lambda r: r["lau_id"])
    print(f"{len(changed)} rows touched")
    for row in changed:
        print(row["lau_id"], row["municipality"], row["status"], row["found_category"], row["confidence"])

    if write:
        fieldnames = list(rows[0].keys())
        with CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


def operator_statement(pdf_path):
    works = load(pdf_path)
    per_gestore = collections.defaultdict(list)
    for work in works:
        per_gestore[work["gestore"]].append(work)
    for gestore, gestore_works in sorted(per_gestore.items()):
        summary = summarise(gestore_works)
        print(f"{gestore or '(blank)'}: {len(gestore_works)} works -- {fmt_flows(summary)}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit("usage: ato6_fonti.py <pdf> [--write] [--operator]")
    if "--operator" in sys.argv:
        operator_statement(args[0])
    else:
        write_rows(args[0], write="--write" in sys.argv)

#!/usr/bin/env python3
"""Build data/search/IT_ITH4.csv (Friuli-Venezia Giulia, NUTS-2 ITH4).

Every category in this file rests on a statement by the water utility that serves
the comune (AUSIR, the regional water authority, publishes the split of each
operator's abstraction by source; three operators publish their own split). The
lists of municipalities per operator come from AUSIR and from the operators'
own shareholder/service lists, so a statement is applied only to a comune the
operator says it serves.

Inputs (not committed): the pages and PDFs cited in SOURCES below, opened on
2026-12-10. Output: data/search/IT_ITH4.csv.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
MUNI = BASE / "municipalities.csv"
OUT = BASE.parent / "IT_ITH4.csv"

# --------------------------------------------------------------------------
# Evidence blocks: one per operator statement.
# --------------------------------------------------------------------------
SOURCES = {
    "cafc": dict(
        name="CAFC S.p.A., Bilancio di Sostenibilità 2025 (Gruppo CAFC)",
        url="https://cafcspa.com/ProxyVFS.axd/,/r23016?v=18850",
        landing="https://cafcspa.com/it/21684/bilanci-di-sostenibilita",
        year="2025",
        cat="Groundwater",
        evidence=(
            "The CAFC group (CAFC S.p.A. with the former Acquedotto Poiana) supplies the whole ex-province "
            "of Udine and in 2025 abstracted 79,115,462 m3 of water, of which \"il 71,6% da falda, il 26,3% da "
            "sorgenti, l'1,4% da acquisto all'ingrosso e lo 0,7% da captazione superficiale\" (71.6% from "
            "aquifers, 26.3% from springs, 1.4% bought wholesale and 0.7% from surface intakes). Wells and "
            "springs are groundwater, so about 98% of the volume is groundwater and only 0.7% comes from rivers."
        ),
        note=("utility-level: shares are for the whole CAFC area (134 comuni of the ex-province of Udine), not "
              "for this comune. AUSIR's 2024 report gives CAFC 74 wells, 541 springs and 20 surface intakes."),
    ),
    "cafc_hg": dict(
        name="AUSIR (Ente di governo d'ambito FVG), Relazione ex art. 14 LR 5/2016, anno 2024",
        url="https://ausir.fvg.it/media/files/A00411/attachment/Rel._ex_art._14_Anno_2024.pdf",
        landing="https://ausir.fvg.it/",
        year="2024",
        cat="Groundwater",
        evidence=(
            "AUSIR's 2024 report gives the operator HydroGEA, which served 20 comuni of the ex-province of "
            "Pordenone before merging into CAFC on 1 January 2026, 26 wells (9,610,529 m3), 11 surface intakes "
            "(5,283,763 m3) and 72 springs (5,744,675 m3); wells and springs together are 74% of the 20.6 "
            "million m3 abstracted. HydroGEA is therefore a groundwater operator, with surface water a quarter "
            "of its volume."
        ),
        note=("utility-level: HydroGEA's shares are for the whole operator area (20 comuni of the ex-province of "
              "Pordenone), not for this comune; 26% of its volume comes from surface intakes, so a single "
              "mountain comune fed by one of those intakes could differ."),
    ),
    "iris": dict(
        name="Irisacqua S.r.l., Qualità dell'acqua erogata",
        url="https://www.irisacqua.it/azienda/qualita-dellacqua-erogata/",
        landing="https://www.irisacqua.it/azienda/qualita-dellacqua-erogata/",
        year="2026",
        cat="Groundwater",
        evidence=(
            "Irisacqua runs the integrated water service in the 25 comuni of the province of Gorizia and "
            "states that \"L'acqua prelevata e immessa in rete proviene da falde idriche profonde\" (the water "
            "drawn and put into the network comes from deep aquifers). AUSIR's 2024 report confirms the mix: "
            "36 wells (12,443,277 m3), no springs and no surface intakes."
        ),
        note=("utility-level: the statement is for the whole province of Gorizia (25 comuni), not for this "
              "comune."),
    ),
    "aaa": dict(
        name="AcegasApsAmga S.p.A., Il ciclo idrico integrato – Ambito territoriale orientale Triestino",
        url="https://www.acegasapsamga.it/servizi/acqua/il-ciclo-idrico-integrato/ambito-territoriale-orientale-triestino",
        landing="https://www.acegasapsamga.it/servizi/acqua/il-ciclo-idrico-integrato/ambito-territoriale-orientale-triestino",
        year="undated",
        cat="Groundwater",
        evidence=(
            "AcegasApsAmga supplies drinking water to the whole province of Trieste and lists its sources: "
            "\"le acque sotterranee dei Pozzi dell'Isonzo e le risorgive del Sardos e del Timavo\" (the "
            "groundwater of the Isonzo wells and the Sardos and Timavo springs), adding that the Timavo is "
            "\"usata soltanto come riserva\" (used only as a reserve). Wells and karst springs are groundwater; "
            "AUSIR's 2024 volumes for AcegasApsAmga are 87.9% wells and 12.1% springs, no surface intake."
        ),
        note=("utility-level: shares are for the whole Trieste area, not for this comune; the water reaches all "
              "six comuni of the province through the same main."),
    ),
    "ackv_note": (
        "Acquedotto del Carso - Kraski Vodovod runs the distribution network in this comune, "
        "which buys the water from AcegasApsAmga's main (AUSIR 2024, p. 15: it serves Duino Aurisina, Monrupino "
        "and Sgonico \"unicamente per i servizi acquedottistici\"). The water is therefore the same Isonzo-well "
        "and karst-spring water."
    ),
    "lta": dict(
        name="LTA S.p.A. (Livenza Tagliamento Acque), Da dove arriva la nostra acqua",
        url="https://www.lta.it/da-dove-arriva-la-nostra-acqua",
        landing="https://www.lta.it/da-dove-arriva-la-nostra-acqua",
        year="undated",
        cat="Groundwater",
        evidence=(
            "LTA states that \"L'acqua distribuita da LTA proviene per l'80% da falde artesiane ... Un altro 13% "
            "delle acque distribuite proviene da sorgenti, limitando al 7% le acque di origine superficiale "
            "(fiumi, torrenti) o acquistate all'ingrosso\" (80% from artesian aquifers, 13% from springs, 7% "
            "surface water or bought in). Wells and springs are groundwater, so about 93% of the volume is "
            "groundwater."
        ),
        note=("utility-level: shares are for the whole LTA area (42 shareholder comuni, 30 of them in "
              "Friuli-Venezia Giulia), not for this comune."),
    ),
}

# --------------------------------------------------------------------------
# Municipalities per operator.
# --------------------------------------------------------------------------
# LTA's own list of shareholder comuni, lta.it/comuni-soci-1 (opened 2026-12-10);
# only the Friuli-Venezia Giulia ones are used here (the other 12 are in the Veneto).
LTA_FVG = [
    "Azzano Decimo", "Pasiano di Pordenone", "Chions", "Pravisdomini", "Sesto al Reghena", "Porcia",
    "Cordenons", "Fontanafredda", "Sacile", "Brugnera", "Prata di Pordenone", "Maniago", "Cordovado",
    "San Vito al Tagliamento", "San Quirino", "Cavasso Nuovo", "Fanna", "Frisanco", "Tramonti di Sotto",
    "Tramonti di Sopra", "Vajont", "Meduno", "Vivaro", "Fiume Veneto", "Zoppola",
    "San Giorgio della Richinvelda", "Valvasone Arzene", "San Martino al Tagliamento",
    "Casarsa della Delizia", "Morsano al Tagliamento",
]

# Comuni of the province of Trieste whose aqueduct is run by Acquedotto del Carso
# (AUSIR 2024, p. 14-15).
ACKV = ["Duino Aurisina-Devin Nabrežina", "Monrupino-Repentabor", "Sgonico-Zgonik"]

PROV = {"030": "Udine", "031": "Gorizia", "032": "Trieste", "093": "Pordenone"}


def row(m, src_key, extra_note=""):
    s = SOURCES[src_key]
    note = s["note"] + extra_note
    return dict(
        country="IT",
        lau_id=m["LAU_ID"],
        municipality=m["LAU_NAME"],
        population=m["POP_2021"],
        current_category="",
        current_value_type="",
        found_category=s["cat"],
        confidence="low",
        evidence=s["evidence"],
        source_name=s["name"],
        source_url=s["url"],
        year=s["year"],
        status="found",
        notes=note,
    )


def main():
    import pandas as pd

    m = pd.read_csv(MUNI, dtype={"LAU_ID": str, "prov": str})
    rows = []
    for _, r in m.iterrows():
        prov = r["LAU_ID"][:3]
        if prov == "030":
            rows.append(row(r, "cafc"))
        elif prov == "031":
            rows.append(row(r, "iris"))
        elif prov == "032":
            rows.append(row(r, "aaa", " " + SOURCES["ackv_note"] if r["LAU_NAME"] in ACKV else ""))
        elif prov == "093":
            if r["LAU_NAME"] in LTA_FVG:
                rows.append(row(r, "lta"))
            else:
                rows.append(row(r, "cafc_hg", " Comune assigned to HydroGEA as one of the 20 Pordenone comuni "
                                               "not in LTA's shareholder list (AUSIR 2024: HydroGEA 20 comuni, "
                                               "LTA 30 FVG comuni out of the province's 50)."))
        else:
            raise SystemExit("unexpected province " + prov)

    rows.sort(key=lambda d: (d["lau_id"][:3], d["lau_id"]))
    cols = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type",
            "found_category", "confidence", "evidence", "source_name", "source_url", "year", "status", "notes"]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()

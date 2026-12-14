#!/usr/bin/env python3
"""Build data/search/IT_ITF4.csv from data/search/lau_2021_list.csv.

Puglia (NUTS 2 ITF4): provinces of Foggia (071), Bari (072), Taranto (073),
Brindisi (074), Lecce (075) and Barletta-Andria-Trani (110).

The whole region is served by one operator, Acquedotto Pugliese (AQP), which
blends spring water (Sele-Calore, Campania), artificial reservoirs (Sinni,
Pertusillo, Conza, Occhito, Locone) and about 200 wells.  No per-comune or
per-supply-zone source breakdown is published, so the rows below use the
finest statements that exist: for Lecce, Taranto and Foggia the operator or the
health/environment agencies publish a *provincial* share; for Bari, Brindisi and
Barletta-Andria-Trani only the kinds are named, without a share ("needs check").

Run:  python data/search/IT_ITF4/make_csv.py
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "IT_ITF4.csv"
LIST = BASE / "IT_ITF4" / "municipalities.csv"
PROVINCES = {"071", "072", "073", "074", "075", "110"}

COLS = [
    "country", "lau_id", "municipality", "population", "current_category",
    "current_value_type", "found_category", "confidence", "evidence",
    "source_name", "source_url", "year", "status", "notes",
]

# --- sources -------------------------------------------------------------
AQP_CRISI = ("https://web.archive.org/web/20260311044853/"
             "https://www.aqp.it/crisi-idrica")
AQP_CRISI_NAME = "Acquedotto Pugliese, 'Crisi idrica: conosciamola e affrontiamola' (FAQ)"
LECCE_REPORT = ("https://www.snpambiente.it/wp-content/uploads/2021/07/"
                "REPORT-AMBIENTESALUTE-IN-PROVINCIA-DI-LECCE_2020.pdf")
LECCE_NAME = ("ASL Lecce with ARPA Puglia, 'Report Ambiente e Salute in provincia "
              "di Lecce - Aggiornamento 2020'")
BR_PTCP = ("http://sit.provincia.brindisi.it/ptcp/elaborati-del-ptcp/schema-ptcp/"
           "relazioni-di-settore/relazione-idrogeologica/RELAZIONE%20SETTORE%20IDROGEOLOGIA.pdf")
BR_PTCP_NAME = ("Provincia di Brindisi, PTCP - Relazione di settore: Geologia e idrogeologia")
PDA = ("https://dati.puglia.it/ckan/dataset/04ca61f4-f857-4a31-98b9-eeb3b68ab821/"
       "resource/91833f1c-2619-4797-b57f-b2738a9ad861/download/pda.zip")
PDA_NAME = ("Autorita' Idrica Pugliese, Piano d'Ambito Puglia 2020-2045 "
            "(ZIP: Relazione, 23/11/2021)")
PDA_FILE = ("file PdA+VAS/PdA/Relazioni/Relazione_PDA_agg_23112021.pdf inside the ZIP, "
            "section 2.2 (pp. 88-93) and section 2.5 (pp. 149-151)")

LECCE_EV = (
    "The 2020 environment-and-health report for the province of Lecce, produced by the "
    "local health authority with ARPA Puglia, states that 80% of the drinking water "
    "supplied to the province's residents comes from the local deep aquifer and that the "
    "province draws 80% of its drinking-water needs from that deep groundwater body "
    "[original: l'80% dell'acqua potabile fornita ai cittadini della provincia di Lecce "
    "proviene dalla nostra falda; ... si approvvigiona dalla falda autoctona sotterranea "
    "profonda per l'80% delle proprie esigenze di acqua potabile]."
)
LECCE_NOTES = (
    "Province-level share, not a per-comune measurement: the report gives 80% deep "
    "groundwater for the whole province of Lecce and this row applies that provincial "
    "figure to the comune. The same report describes AQP wells as the potable supply for "
    "the comuni of the province. Operator: Acquedotto Pugliese, sole gestore of the "
    "Puglia integrated water service."
)

TARANTO_EV = (
    "Acquedotto Pugliese states that the province of Taranto 'is at present fed mainly by "
    "the extra-regional Sinni-Pertusillo water scheme', i.e. by two artificial reservoirs, "
    "and that the desalination plant under construction will make the area more resilient "
    "and reduce abstraction from wells [original: La provincia di Taranto ... attualmente "
    "e' alimentata prevalentemente dallo schema idrico extraregionale Sinni-Pertusillo]."
)
TARANTO_NOTES = (
    "Province-level statement: AQP says 'prevalently' (mainly) but publishes no share, so "
    "the category rests on that word only. Wells are a secondary, declining source in the "
    "same area (AQP: the desalinator will 'reduce abstraction from wells'). Applied to "
    "every comune of the province of Taranto."
)

FOGGIA_EV = (
    "Acquedotto Pugliese states that the province of Foggia is today 'fed 75% by the "
    "Occhito reservoir and 25% by the Sele-Calore scheme, by the Locone/Ofanto scheme and "
    "by wells' [original: La provincia di Foggia, oggi alimentata per il 75% dall'invaso "
    "di Occhito e per il 25% dallo schema Sele-Calore, da quello del Locone/Ofanto e dai "
    "pozzi]. Occhito is an artificial reservoir on the Fortore, so three quarters of the "
    "supply is surface water."
)
FOGGIA_NOTES = (
    "Province-level share (75% surface water, AQP 2025/2026 crisis FAQ), not a "
    "per-comune measurement; applied to every comune of the province of Foggia except the "
    "sixteen listed with their own arrangements (see those rows)."
)

BARI_EV = (
    "The regional water plan describes two different kinds of water reaching Bari: the "
    "spring-fed Canale Principale of the Sele-Calore scheme has 'the branch for Bari' and "
    "feeds the Nord Barese, Alta Murgia and southern-Barese groups of towns, while part of "
    "the Pertusillo reservoir water is sent 'towards the capital through the Gioia-Bari "
    "pipeline' [original: la diramazione per Bari ... la restante portata viene addotta, "
    "in parte, verso il capoluogo attraverso la Gioia-Bari]. Springs (groundwater) and a "
    "reservoir (surface water) are both named, with no share."
)
BARI_NOTES = (
    "needs check: both a spring-fed and a reservoir-fed line are documented for the "
    "Bari area, and neither AQP nor the plan publishes a per-comune or per-zone share, so "
    "the kind cannot be settled. Province-level evidence applied to the comune. "
    "Source detail: " + PDA_FILE + "."
)

BAT_EV = (
    "The regional water plan describes the trunk mains that cross this area but never "
    "assigns comuni to them: the Sele-Calore Canale Principale carries 'the primary branch "
    "for the Capitanata (near Venosa)', the Ofanto aqueduct 'mainly supplies the Barese and "
    "Foggiano areas', and the Locone reservoir water is 'conveyed into the "
    "Casamassima-Canosa main to serve central Puglia and the Cerignola area' [original: la "
    "diramazione primaria per la Capitanata (presso Venosa); ... vengono convogliate nella "
    "Casamassima-Canosa, per servire la Puglia centrale e l'area di Cerignola]. Spring "
    "water and reservoir water both pass through the area and no kind or share is given "
    "for this province."
)
BAT_NOTES = (
    "needs check: the plan documents both a spring-fed and a reservoir-fed trunk main "
    "crossing this area, but gives neither the kind nor a share for the province or the "
    "comune." + " Source detail: " + PDA_FILE + "."
)

BRINDISI_EV = (
    "The province of Brindisi's landscape-plan hydrogeology report states that the "
    "province's drinking-water demand 'is met with water derived from the Sele and "
    "Pertusillo aqueducts, the latter integrated with water from the Sinni aqueduct' "
    "[original: Il fabbisogno idropotabile della Provincia di Brindisi e' soddisfatto "
    "attraverso le acque derivate dagli acquedotti del Sele e del Pertusillo, quest'ultimo "
    "integrato con le acque dell'Acquedotto del Sinni]. The Sele is a spring scheme "
    "(groundwater) and Pertusillo/Sinni are reservoirs (surface water); no share is given."
)
BRINDISI_NOTES = (
    "needs check: springs and reservoirs are both named for the province and neither the "
    "report nor AQP publishes a share, so the kind cannot be settled. Province-level "
    "evidence applied to the comune. Source: section 7.2 of the report (2011)."
)

# Comuni whose supply is not the province-wide AQP mix (Piano d'Ambito 2020-2045,
# section 2.5): autonomous municipal management, or networks still municipal /
# fed by the 'Schema Molisano Destro'.
OWN_ARRANGEMENT = {
    "Biccari": "Biccari and Volturara Appula manage the integrated water service "
               "autonomously, outside AQP [original: le Amministrazioni comunali di "
               "Biccari e Volturara Appula gestiscono in forma autonoma il Servizio Idrico "
               "Integrato]",
    "Volturara Appula": "Biccari and Volturara Appula manage the integrated water service "
                        "autonomously, outside AQP [original: le Amministrazioni comunali "
                        "di Biccari e Volturara Appula gestiscono in forma autonoma il "
                        "Servizio Idrico Integrato]",
    "Accadia": "the comune had signed the agreement for AQP to take over its aqueduct and "
               "sewer networks but no handover record existed at June 2020",
    "Volturino": "the comune had signed the agreement for AQP to take over its networks "
                 "but no handover record existed at June 2020",
    "Carlantino": "the comune had not signed the agreement for AQP to take over its "
                  "aqueduct and sewer networks (June 2020)",
    "Celenza Valfortore": "the comune had not signed the agreement for AQP to take over "
                          "its networks and had asked to keep managing them itself",
    "San Marco La Catola": "the comune had not signed the agreement for AQP to take over "
                           "its aqueduct and sewer networks (June 2020)",
    "Panni": "the comune (under 1,000 inhabitants) had signed the agreement for AQP to "
             "take over its networks",
    "Alberona": "the comune is supplied through the 'Schema Molisano Destro, ramo "
                "settentrionale' and its networks were being handed to AQP",
    "Celle di San Vito": "the comune is supplied through the 'Schema Molisano Destro, ramo "
                         "settentrionale' and its networks were being handed to AQP",
    "Faeto": "the comune is supplied through the 'Schema Molisano Destro, ramo "
             "settentrionale' and its networks were being handed to AQP",
    "Castelluccio Valmaggiore": "the comune is supplied through the 'Schema Molisano "
                                "Destro, ramo settentrionale' and asked to pass its "
                                "networks to AQP",
    "Roseto Valfortore": "the comune is supplied through the 'Schema Molisano Destro, ramo "
                         "settentrionale' and asked to pass its networks to AQP",
    "Motta Montecorvino": "the comune asked to pass its water and sewer networks to AQP",
    "Anzano di Puglia": "the comune is supplied through the 'Schema Molisano Destro, ramo "
                        "meridionale', a bulk scheme separate from the Fortore one",
    "Monteleone di Puglia": "the comune is supplied through the 'Schema Molisano Destro, "
                            "ramo meridionale', a bulk scheme separate from the Fortore one",
}

OWN_EV = (
    "The regional water plan (PdA 2020-2045) singles this comune out from the ordinary AQP "
    "arrangement: {why}. The plan does not state the kind or the share of water reaching it."
)
OWN_NOTES = (
    "needs check: the plan documents that this comune is not on the ordinary provincial "
    "AQP mix, but names no source type and no share for it. Not searched further (time "
    "box). Source detail: " + PDA_FILE + "."
)


def row(lau_id, name, pop, cat, conf, ev, sname, url, year, status, notes):
    return {
        "country": "IT", "lau_id": lau_id, "municipality": name, "population": pop,
        "current_category": "", "current_value_type": "", "found_category": cat,
        "confidence": conf, "evidence": ev, "source_name": sname, "source_url": url,
        "year": year, "status": status, "notes": notes,
    }


def main():
    m = pd.read_csv(LIST, dtype={"LAU_ID": str})
    rows = []
    for _, r in m.iterrows():
        lid, name, pop = r["LAU_ID"], r["LAU_NAME"], int(r["POP_2021"])
        prov = lid[:3]
        if name in OWN_ARRANGEMENT:
            rows.append(row(lid, name, pop, "", "", OWN_EV.format(why=OWN_ARRANGEMENT[name]),
                            PDA_NAME, PDA, 2021, "needs check", OWN_NOTES))
        elif prov == "071":
            rows.append(row(lid, name, pop, "Surface water", "low", FOGGIA_EV,
                            AQP_CRISI_NAME, AQP_CRISI, 2026, "found", FOGGIA_NOTES))
        elif prov == "075":
            rows.append(row(lid, name, pop, "Groundwater", "medium", LECCE_EV,
                            LECCE_NAME, LECCE_REPORT, 2020, "found", LECCE_NOTES))
        elif prov == "073":
            rows.append(row(lid, name, pop, "Surface water", "low", TARANTO_EV,
                            AQP_CRISI_NAME, AQP_CRISI, 2026, "found", TARANTO_NOTES))
        elif prov == "072":
            rows.append(row(lid, name, pop, "", "", BARI_EV, PDA_NAME, PDA, 2021,
                            "needs check", BARI_NOTES))
        elif prov == "074":
            rows.append(row(lid, name, pop, "", "", BRINDISI_EV, BR_PTCP_NAME, BR_PTCP,
                            2011, "needs check", BRINDISI_NOTES))
        elif prov == "110":
            rows.append(row(lid, name, pop, "", "", BAT_EV, PDA_NAME, PDA, 2021,
                            "needs check", BAT_NOTES))
        else:
            raise SystemExit(f"unexpected province {prov} for {name}")
    out = pd.DataFrame(rows, columns=COLS)
    out.to_csv(OUT, index=False)
    print(out.groupby(["status", "found_category"]).size())
    print(len(out), out["lau_id"].is_unique)


if __name__ == "__main__":
    main()

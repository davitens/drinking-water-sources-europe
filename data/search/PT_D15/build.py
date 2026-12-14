#!/usr/bin/env python3
"""Build data/search/PT_D15.csv for the Setúbal district (LAU_ID prefix 15).

One row per GISCO LAU 2021 freguesia. Portugal's water supply is run at concelho
(municipality) level, so most values are the concelho water service's own statement,
applied to the freguesias of that concelho (confidence low/medium, noted in `notes`).
Barreiro publishes a zone-per-freguesia table, which is freguesia-level.

Sources were opened and read on 2026-12-10. Run: python data/search/PT_D15/build.py
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "PT_D15.csv"
COLS = [
    "country", "lau_id", "municipality", "population", "current_category",
    "current_value_type", "found_category", "confidence", "evidence",
    "source_name", "source_url", "year", "status", "notes",
]

# concelho (unit_id) -> row fields. `level` says how the value was applied.
CONCELHO = {
    "PT-1502": dict(  # Alcochete
        cat="Groundwater", conf="low", year="2026",
        name="Câmara Municipal de Alcochete — Qualidade da Água",
        url="https://www.cm-alcochete.pt/Detalhe/qualidade-da-agua",
        ev=("The municipality, as the water-service operator, says its operational control plan covers the sampling "
            "points 'at the abstraction boreholes and the reservoirs associated with the distribution zones' "
            "['os pontos dos furos de captação e reservatórios associados às zonas de distribuição'] and refers to the "
            "quality of the 'groundwater' it must monitor ['qualidade das águas subterrâneas']."),
        notes=("concelho-level value (Alcochete, PT-1502), applied to its freguesias; the page names boreholes as the "
               "abstraction points but does not give the groundwater share or exclude bulk purchases"),
    ),
    "PT-1503": dict(  # Almada
        cat="Groundwater", conf="medium", year="2026",
        name="SMAS Almada — Abastecimento de Água (system characteristics)",
        url="https://www.smasalmada.pt/web/guest/abastecimento-de-agua",
        ev=("The Almada municipal water service's system table gives 'Water origin: Groundwater' ['Origem de água: "
            "Subterrânea'], 32 abstraction boreholes and 18,522,000 m3 abstracted per year; the text says the water is "
            "'extracted from abstraction boreholes in the Tejo-Sado aquifer' ['A água é extraída de furos de captação "
            "no aquífero Tejo-Sado'] and that distribution 'covers the needs of 100% of the concelho's consumers'."),
        notes=("concelho-level value (Almada, PT-1503), applied to its freguesias; the utility serves the whole concelho; "
               "93% of its boreholes lie in the neighbouring concelho of Seixal; page updated 2026-07-24, data year not given"),
    ),
    "PT-1504": dict(  # Barreiro — freguesia-level zone table
        cat="Groundwater", conf="medium", year="2026",
        name="Câmara Municipal do Barreiro — Controlo de qualidade da água (supply zones by freguesia)",
        url="https://www.cm-barreiro.pt/viver/aguas-e-higiene-urbana/aguas-e-saneamento/controlo-de-qualidade-da-agua/",
        ev=("The municipality's table 'Supply data by freguesia in Barreiro' lists, for every supply zone, only "
            "'Groundwater abstractions' ['Captações Subterrâneas'] and 'Disinfection with sodium hypochlorite' as the "
            "treatment: zone Z1 Alto da Paiva (AC6, FR4, FR6, FR8, RA1), Z2 Sete Portais (AC3, AC5, RA3), Z3 Vila Chã "
            "(FR3, RA2), Z4 Penalva (FR5) and Z5 Coina (FR7), totalling 58,198 inhabitants supplied."),
        notes=("freguesia-level: the municipality maps each zone to the freguesias it supplies; the same page also "
               "publishes 'bulk supply' ['abastecimento em alta'] quality results, so a small purchased share cannot "
               "be excluded"),
    ),
    "PT-1506": dict(  # Moita
        cat="Groundwater", conf="high", year="2026",
        name="Câmara Municipal da Moita — Rede de abastecimento público de água",
        url="https://www.cm-moita.pt/viver/agua-e-ambiente/agua/rede-de-abastecimento-publico-de-agua",
        ev=("'In the concelho of Moita, all water for human consumption is of groundwater origin, abstracted from 13 "
            "boreholes that reach several hundred metres depth' ['No concelho da Moita, toda a água para consumo humano "
            "é de origem subterrânea, sendo captada em 13 furos que atingem várias centenas de metros de profundidade']; "
            "the abstracted volume is about 5 million m3 a year."),
        notes="concelho-level value (Moita, PT-1506), applied to its freguesias; explicit 'all water' statement",
    ),
    "PT-1507": dict(  # Montijo
        cat="Groundwater", conf="high", year="2026",
        name="Câmara Municipal do Montijo / SMAS — Água de consumo humano",
        url="https://www.mun-montijo.pt/municipio/smas/agua-de-consumo-humano",
        ev=("'The concelho of Montijo is entirely supplied by groundwater which, given its quality, only needs "
            "disinfection' ['O Concelho de Montijo é totalmente abastecido por água subterrânea que, pelas suas "
            "características de qualidade, é apenas sujeita a desinfeção']; ten supply zones serve 97% of the concelho's "
            "population."),
        notes="concelho-level value (Montijo, PT-1507), applied to its freguesias; explicit 'entirely groundwater' statement",
    ),
    "PT-1508": dict(  # Palmela
        cat="Groundwater", conf="high", year="2026",
        name="Câmara Municipal de Palmela — Sistemas de abastecimento de água",
        url="https://www.cm-palmela.pt/viver/ambiente/agua/sistemas-de-abastecimento-de-agua",
        ev=("'Water supply is ensured by 42 groundwater abstractions spread over the whole concelho' ['O abastecimento "
            "de água é assegurado pela existência de 42 captações de água subterrâneas dispersas por todo o concelho'], "
            "22 water-treatment facilities and 27 reservoirs; the municipality's intake table ('Origens') lists only "
            "borehole codes (e.g. Palmela AC2, Marquesas CBR1-CBR6)."),
        notes="concelho-level value (Palmela, PT-1508), applied to its freguesias; the municipality is the water-service operator",
    ),
    "PT-1510": dict(  # Seixal
        cat="Groundwater", conf="medium", year="2026",
        name="Câmara Municipal do Seixal — Água para consumo humano",
        url="https://www.cm-seixal.pt/agua/agua",
        ev=("'In Seixal, the water abstracted for public supply is of groundwater origin, in the Península de Setúbal "
            "aquifer' ['No Seixal, a água captada para o abastecimento público tem origem subterrânea, no Aquífero da "
            "Península de Setúbal']; the supply network consists of '28 groundwater abstractions' ['28 captações "
            "subterrâneas'], 6 distribution centres, 15 reservoirs and 5 pumping stations."),
        notes="concelho-level value (Seixal, PT-1510), applied to its freguesias; the municipality is the water-service operator",
    ),
    "PT-1511": dict(  # Sesimbra
        cat="Groundwater", conf="low", year="2026",
        name="Câmara Municipal de Sesimbra — Qualidade da água",
        url="https://www.sesimbra.pt/viver/agua-e-saneamento/agua/qualidade-da-agua",
        ev=("'Sampling is done at the abstraction boreholes, to analyse the quality of the water at source, and in the "
            "distribution network' ['A recolha das amostras é feita nos furos de captação, para analisar a qualidade da "
            "água na origem, e na rede de distribuição']; results are published for the freguesias of Santiago, Castelo "
            "and Quinta do Conde."),
        notes=("concelho-level value (Sesimbra, PT-1511), applied to its freguesias; the page names boreholes as the origin "
               "but does not state the groundwater share or exclude bulk purchases"),
    ),
    "PT-1512": dict(  # Setúbal
        cat="Groundwater", conf="low", year="2018",
        name="Águas do Sado, S.A. — Quem somos (infrastructure and data)",
        url="https://www.aguasdosado.pt/pages/5?locale=pt",
        ev=("Águas do Sado holds the 25-year concession for abstraction, treatment and distribution 'in the concelho of "
            "Setúbal'; its drinking-water infrastructure list gives '20 Groundwater abstractions' ['20 Captações de água "
            "subterrânea'], 18 reservoirs and 116,341 inhabitants served (data for 2018), with no surface-water intake listed."),
        notes=("utility-level: intake counts, not volumes; the concession covers the whole concelho of Setúbal (PT-1512), "
               "applied to its freguesias; page data year 2018"),
    ),
    "PT-150907": dict(  # Santo André (Santiago do Cacém) — AdSA serves Vila Nova de Santo André
        cat="Groundwater", conf="low", year="2026",
        name="Águas de Santo André, S.A. — Água Potável",
        url="https://www.adsa.pt/atividade/agua-potavel",
        ev=("The AdSA drinking-water system 'consists of 6 groundwater abstractions' ['6 captações subterrâneas']; 'the "
            "abstraction is made in a borehole field north of Vila Nova de Santo André, in the so-called Sines basin "
            "aquifer system' ['A captação é feita num campo de furos localizada a Norte de Vila Nova de Santo André, no "
            "designado sistema Aquífero da Bacia de Sines'], treated only by chlorination."),
        notes=("utility-level: AdSA supplies Vila Nova de Santo André (freguesia of Santo André) and the Sines industrial "
               "zone; the statement does not cover the other freguesias of Santiago do Cacém"),
    ),
}

NOSOURCE = {
    "PT-1501": ("Alcácer do Sal: municipal water company site (alcacer-aguaseresiduos.pt) opened, no statement on the "
                "origin of the water found; the bulk supplier is Águas Públicas do Alentejo (AgdA), whose own page gives "
                "only a system-wide count (307 groundwater and 17 surface abstractions for 20 concelhos) that cannot be "
                "attributed to this concelho. Not searched further (time box)."),
    "PT-1505": ("Grândola: the municipal water pages list the supply systems (Grândola, Carvalhal, Melides, Pego/Lagoa "
                "Formosa, Santa Margarida da Serra, etc.) but give no origin; the bulk supplier is Águas Públicas do "
                "Alentejo (AgdA), whose public page only gives a system-wide groundwater/surface count for 20 concelhos. "
                "Not searched further (time box)."),
    "PT-1509": ("Santiago do Cacém: only the Santo André freguesia is covered (Águas de Santo André); no statement found "
                "for the rest of the concelho, supplied by the municipality and Águas Públicas do Alentejo. Not searched "
                "further (time box)."),
    "PT-1513": ("Sines: the municipal site (cm-sines.pt) could not be loaded from this machine (TLS/connection failure) "
                "and no other page stating the origin of the concelho's water was found; a news item reports that the "
                "municipality supplies the concelho from 14 abstraction points without naming their type. "
                "Not searched further (time box)."),
}


def main():
    m = pd.read_csv(BASE / "municipalities.csv", dtype={"LAU_ID": str})
    rows = []
    for _, r in m.iterrows():
        lau = r["LAU_ID"]
        unit = "PT-" + lau[:4]
        freg = r["LAU_NAME"]
        base = dict(country="PT", lau_id=lau, municipality=freg,
                    population=int(r["POP_2021"]) if pd.notna(r["POP_2021"]) else "",
                    current_category="", current_value_type="")
        if "PT-" + lau in CONCELHO:  # single-freguesia source (AdSA, Santo André)
            c = CONCELHO["PT-" + lau]
            rows.append({**base, "found_category": c["cat"], "confidence": c["conf"], "evidence": c["ev"],
                         "source_name": c["name"], "source_url": c["url"], "year": c["year"],
                         "status": "found", "notes": c["notes"]})
        elif lau in CONCELHO:
            c = CONCELHO[lau]
            notes = c["notes"]
            rows.append({**base, "found_category": c["cat"], "confidence": c["conf"], "evidence": c["ev"],
                         "source_name": c["name"], "source_url": c["url"], "year": c["year"],
                         "status": "found", "notes": notes})
        elif unit in CONCELHO:
            c = CONCELHO[unit]
            rows.append({**base, "found_category": c["cat"], "confidence": c["conf"], "evidence": c["ev"],
                         "source_name": c["name"], "source_url": c["url"], "year": c["year"],
                         "status": "found", "notes": c["notes"] + zone_note(lau)})
        else:
            rows.append({**base, "found_category": "", "confidence": "", "evidence": "", "source_name": "",
                         "source_url": "", "year": "", "status": "no source found",
                         "notes": NOSOURCE.get(unit, "not searched (time box)")})
    d = pd.DataFrame(rows)[COLS]
    d.to_csv(OUT, index=False)
    pop = pd.to_numeric(d["population"], errors="coerce").fillna(0)
    print(f"wrote {OUT} rows={len(d)}")
    print(d["status"].value_counts().to_string())
    print(f"sourced population: {pop[d.status == 'found'].sum() / pop.sum():.0%}")


def zone_note(lau):
    """Barreiro: name the supply zone(s) that serve each freguesia (from the same page)."""
    zones = {
        "150407": "Z3 Vila Chã and Z4 Penalva",
        "150409": "Z1 Alto da Paiva, Z2 Sete Portais and Z3 Vila Chã",
        "150410": "Z1 Alto da Paiva and Z2 Sete Portais",
        "150411": "Z3 Vila Chã, Z4 Penalva and Z5 Coina",
    }
    if lau in zones:
        return f"; supply zone(s) serving this freguesia: {zones[lau]}"
    return ""


if __name__ == "__main__":
    main()

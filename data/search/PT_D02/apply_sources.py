"""Write PT_D02/units_result.csv (Beja district, 14 concelhos) and PT_D02/municipalities.csv.

Sources: ERSAR's 2024 sheet per retail utility and ERSAR's 2023 base data (as for Leiria, D10); AgdA's 2025 report,
p.52, intakes per concelho and system; Observador/Lusa (2022) on the Roxo dam.
Run from the repository root: python data/search/PT_D02/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
AGDA_URL = "https://www.agda.pt/images/Relat%C3%B3rios/AgdA_RC_2025.pdf"
AGDA_NAME = "Águas Públicas do Alentejo (AgdA), Relatório e Contas 2025"
OBS = "https://observador.pt/2022/09/07/alqueva-transferiu-100-milhoes-de-metros-cubicos-de-agua-para-outras-barragens/"
ROXO = ('Observador/Lusa (2022): "A barragem do Roxo, cuja água serve para rega e abastecimento público às populações '
        'dos concelhos de Aljustrel e Beja"')
AGDA = "Águas Públicas do Alentejo, S.A."
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def agda(row):
    return f'AgdA R&C 2025, p.52, table "N.º captações do SPPIAAlentejo" (surface, groundwater, total): "{row}"'


R = {}
for uid, cat, conf, f, alta, sub, sup, ev, url, src, wb, note in [
        ("PT-0205", "Surface water", "low", "EMAS%20Beja2024AAb.pdf", AGDA, 3, 0,
         f'{ROXO}; "Évora e Beja, as duas maiores cidades do Alentejo, este ano, estão a beber água e a tomar banho com '
         f'água 100% de Alqueva". {agda("Beja 1 21 22")}. ERSAR base data 2023 ({DADOS}), EMAS Beja: water entering the '
         'system (dAA048b) 2,725,883 m3, imported (dAA049b) 2,724,067 m3.',
         OBS, "Observador/Lusa; AgdA R&C 2025; ERSAR", "Albufeira do Roxo (reinforced from Alqueva)",
         "EMAS buys almost all its water from AgdA's Magra/Roxo system; the city is supplied from the Roxo dam "
         "(ETA do Roxo), refilled from Alqueva. AgdA also has 21 wells in the concelho, mostly for villages; shares "
         "not given."),
        ("PT-0201", "Surface water", "medium", "CM%20Aljustrel2024AAb.pdf", AGDA, 3, 0,
         f'{agda("Aljustrel 1 0 1")}. {ROXO}. ERSAR base data 2023: water entering the system (dAA048b) 1,302,195 m3, '
         'all imported (dAA049b) 1,302,195 m3.',
         AGDA_URL, AGDA_NAME, "Albufeira do Roxo",
         "The council buys all its water from AgdA, whose only intake for Aljustrel is surface (Roxo dam); its 3 own "
         "wells abstracted nothing in 2023."),
        ("PT-0204", "Surface water", "medium", "CM%20Barrancos2024AAb.pdf", AGDA, 0, 0,
         f'{agda("Barrancos 1 0 1")}. ERSAR base data 2023 ({DADOS}): water entering the system (dAA048b) 139,525 m3, '
         'all imported.',
         AGDA_URL, AGDA_NAME, "",
         "The council has no intakes and buys all its water from AgdA, whose only intake for Barrancos is surface."),
        ("PT-0211", "Surface water", "low", "CM%20Odemira2024AAb.pdf", AGDA, 12, 0,
         f'{agda("Odemira 7 3 10")}; p.4: "captações do sistema de abastecimento de Santa Clara, em Odemira". ERSAR base '
         f'data 2023 ({DADOS}): water entering the system (dAA048b) 2,472,003 m3, imported (dAA049b) 2,433,192 m3.',
         AGDA_URL, AGDA_NAME, "Albufeira de Santa Clara",
         "The council buys 98% from AgdA's Santa Clara system, 7 of whose 10 intakes in Odemira are surface; volumes "
         "per intake not given."),
        ("PT-0208", "Groundwater", "medium", "CM%20FAlentejo2024AAb.pdf", "NA", 19, 0,
         f'ERSAR base data 2023 ({DADOS}): water entering the system (dAA048b) 910,090 m3, all own abstraction '
         '(dAA064b) 910,090 m3.',
         None, ERSAR_NAME, "",
         "The council uses only its own 19 wells; it buys and imports no water. Intake counts include unused intakes.")]:
    R[uid] = dict(found_category=cat, confidence=conf, year="2025" if url else "2024", status="found", water_body=wb,
                  evidence=ev + " " + ersar(alta, "NA", sub, sup) + ".", source_name=src,
                  source_url=url or ERSAR + f, notes=f"ERSAR sheet: {ERSAR}{f} . {note}")

CHECK = {
    "PT-0202": ("CM%20Almod%C3%B4var2024AAb.pdf", "92% bought from AgdA's Monte da Rocha system (AgdA intakes in "
                "Almodôvar: 1 surface, 3 wells); shares not given."),
    "PT-0206": ("CM%20CVerde2024AAb.pdf", "94% from AgdA's Monte da Rocha system; AgdA's 7 intakes in Castro Verde are "
                "wells, but the system also draws on the Monte da Rocha dam; share not given."),
    "PT-0212": ("CM%20Ourique2024AAb.pdf", "94% from AgdA's Monte da Rocha system (AgdA intakes in Ourique: 2 surface, "
                "3 wells); shares not given."),
    "PT-0203": ("CM%20Alvito2024AAb.pdf", "All water from AgdA's Alvito system, whose intakes are wells plus one surface "
                "intake (listed under Cuba); share not given."),
    "PT-0207": ("CM%20Cuba2024AAb.pdf", "All water from AgdA's Alvito system (intakes in Cuba: 1 surface, 2 wells); "
                "shares not given."),
    "PT-0214": ("CM%20Vidigueira2024AAb.pdf", "All water from AgdA's Alvito system (intakes in Vidigueira: 6 wells; the "
                "system also has a surface intake); share not given."),
    "PT-0210": ("CM%20Moura2024AAb.pdf", "All water from AgdA's Guadiana Sul system (intakes in Moura: 8 wells; the "
                "system also has surface intakes); share not given."),
    "PT-0213": ("CM%20Serpa2024AAb.pdf", "All water from AgdA's Guadiana Sul system (intakes in Serpa: 1 surface, "
                "probably Enxoé, 11 wells); shares not given."),
    "PT-0209": ("CM%20M%C3%A9rtola2024AAb.pdf", "85% from AgdA's Guadiana Sul system (intakes in Mértola: 3 wells) plus "
                "89 own wells and 1 surface intake; shares not given."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility; AgdA R&C 2025 p.52.", source_name=ERSAR_NAME,
                  source_url=ERSAR + f, notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-02")].drop_duplicates("unit_id")
out = pd.DataFrame({"country": "PT", "lau_id": u.unit_id, "municipality": u.unit_name, "population": u.unit_pop})
for c in COLS[4:]:
    out[c] = ""
for uid, vals in R.items():
    for k, v in vals.items():
        out.loc[out.lau_id == uid, k] = v
missing = set(out.lau_id) - set(R)
assert not missing, missing
out[COLS].to_csv(HERE / "units_result.csv", index=False)

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("02")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

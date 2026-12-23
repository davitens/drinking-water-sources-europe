"""Write PT_D31/units_result.csv (Madeira: island D31 and Porto Santo D32, 11 concelhos) and PT_D31/municipalities.csv.

ERSAR does not cover the autonomous regions. Sources: ARM (Águas e Resíduos da Madeira), Relatório e Contas 2024,
pp.27-29; DRAM, Relatório Anual da Qualidade da Água para Consumo Humano na RAM 2024 (supply zones per concelho).
Run from the repository root: python data/search/PT_D31/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ARM_URL = ("https://www.madeira.gov.pt//Portals/30/Documentos/SERAM/"
           "R%26C%202024_CLC_RPCF%20ARM%20(parte%201).pdf")
ARM_NAME = "ARM - Águas e Resíduos da Madeira, S.A., Relatório e Contas 2024"
DRAM_URL = ("https://www.madeira.gov.pt//Portals/12/Users/198/54/454/"
            "Relat%C3%B3rio%20da%20Qualidade%20da%20%C3%81gua%20para%20Consumo%20Humano%20-%202024.pdf")
DRAM_NAME = "DRAM, Relatório Anual da Qualidade da Água para Consumo Humano na RAM 2024"
ARM_ALTA = ('ARM R&C 2024, p.27: "a ARM, S.A., desenvolve as suas atividades em alta em toda a Região, com exceção dos '
            'concelhos de São Vicente e Porto Moniz"')
ARM_SRC = ('p.29: "Com exceção da ilha do Porto Santo que é abastecida com água dessalinizada, a maioria da água '
           'fornecida para abastecimento público na ilha da Madeira provém de captações subterrâneas"')
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]

R = {}
R["PT-3201"] = dict(  # Porto Santo
    found_category="Desalinated seawater", confidence="medium", water_body="",
    evidence=f"{ARM_ALTA}; {ARM_SRC}.", source_name=ARM_NAME, source_url=ARM_URL,
    notes="ARM supplies Porto Santo from its desalination plant fed by seawater galleries (4 saltwater galleries, "
          "1 desalination plant, p.28).")
R["PT-3110"] = dict(  # São Vicente
    found_category="Groundwater", confidence="medium", water_body="",
    evidence='DRAM 2024, p.55: "concelho de São Vicente é constituída por 15 zonas de abastecimento"; every zone is '
             'named after springs or a gallery, e.g. "1017 - Zona de abastecimento da nascente das sete fontes" and '
             '"1028 - ZA da Galeria da Fonte das Paredes".',
    source_name=DRAM_NAME, source_url=DRAM_URL,
    notes=f"The council runs its own network outside ARM's bulk system ({ARM_URL}, p.27); 14 zones fed by springs, "
          "1 by a gallery.")
for uid in ["PT-3101", "PT-3102", "PT-3103", "PT-3104", "PT-3105", "PT-3107", "PT-3108", "PT-3109"]:
    R[uid] = dict(
        found_category="Groundwater", confidence="low", water_body="",
        evidence=f"{ARM_ALTA}; {ARM_SRC}.", source_name=ARM_NAME, source_url=ARM_URL,
        notes="Region-level statement: ARM's bulk system (21 boreholes, 8 freshwater galleries, springs carried by "
              "levadas) supplies this concelho. Some water is treated at ETAs (e.g. Covão) that take levada water, "
              "which may include stream water; shares per concelho not given. Funchal also uses its own springs "
              f"(DRAM 2024 supply zones, {DRAM_URL}).")
R["PT-3106"] = dict(  # Porto Moniz
    found_category="", confidence="", water_body="", status="needs check",
    evidence='DRAM 2024, p.36: "concelho do Porto Moniz é constituída por 9 zonas de abastecimento".',
    source_name=DRAM_NAME, source_url=DRAM_URL,
    notes="Outside ARM's bulk system; its 9 supply zones are named by place (one by the ETA Porto Moniz), not by "
          "source.")
for v in R.values():
    v.setdefault("status", "found")
    v["year"] = "2024"

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.match(r"PT-3[12]")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.match(r"3[12]")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

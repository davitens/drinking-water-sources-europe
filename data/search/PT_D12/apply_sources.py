"""Write PT_D12/units_result.csv (Portalegre district, 15 concelhos) and PT_D12/municipalities.csv.

Sources: ERSAR's 2024 sheet per retail utility and ERSAR's 2023 base data (as for Leiria, D10); Observador/Lusa
(2024) naming the concelhos supplied by the Caia and Apartadura dams.
Run from the repository root: python data/search/PT_D12/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
OBS = "https://observador.pt/2024/02/09/barragem-do-caia-em-elvas-efetua-descargas-pelo-2-o-ano-consecutivo/"
CAIA = ('Observador/Lusa (9 Feb 2024): the Caia dam has "capacidade para armazenar 190 milhões de m3 de água, '
        'abastecendo os concelhos de Elvas, Campo Maior, Arronches e Monforte"')
APART = 'Observador/Lusa (9 Feb 2024): "A Barragem da Apartadura abastece os concelhos de Castelo de Vide, Marvão e Portalegre."'
ADVT = "Águas do Vale do Tejo, S.A."
ADAA = ("AdAAlentejo2024AAb.pdf", 49,
        f"ERSAR base data 2023 ({DADOS}), Águas do Alto Alentejo (10 concelhos): water entering the system (dAA048b) "
        "5,178,996 m3, imported (dAA049b) 4,704,432 m3 [91% bought from Águas do Vale do Tejo].")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(sub):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {ADVT} Entidades gestoras das quais importa água '
            f'NA"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) 0"')


R = {}
for uid, dam, conf, f, sub, vol, note in [
        ("PT-1207", CAIA, "medium", "Aquaelvas2024AAb.pdf", 12,
         f"ERSAR base data 2023 ({DADOS}), Aquaelvas: water entering the system (dAA048b) 1,653,855 m3, imported "
         "(dAA049b) 1,548,235 m3 [94% bought].", "Aquaelvas buys 94% from AdVT; 12 own wells give the rest."),
        ("PT-1204", CAIA, "medium", "Aquamaior2024AAb.pdf", 0,
         f"ERSAR base data 2023 ({DADOS}), Aquamaior: water entering the system (dAA048b) 480,328 m3, all imported.",
         "Aquamaior has no intakes and buys all its water from AdVT."),
        ("PT-1202", CAIA, "low", *ADAA, "Águas do Alto Alentejo buys 91% overall from AdVT and has 49 wells across "
         "its 10 concelhos; split per concelho not given."),
        ("PT-1211", CAIA, "low", "CM%20Monforte2024AAb.pdf", 15,
         f"ERSAR base data 2023 ({DADOS}), CM Monforte: treated water imported (dAA049b) 124,958 m3; own abstraction "
         "not reported.", "Monforte also has 15 own wells; their volume is not reported."),
        ("PT-1214", APART, "medium", "SMAT%20Portalegre2024AAb.pdf", 0,
         f"ERSAR base data 2023 ({DADOS}), SMAT Portalegre: water entering the system (dAA048b) 2,471,782 m3, all "
         "imported.", "SMAT has no intakes and buys all its water from AdVT."),
        ("PT-1205", APART, "low", *ADAA, "Águas do Alto Alentejo buys 91% overall from AdVT; split per concelho not "
         "given."),
        ("PT-1210", APART, "low", *ADAA, "Águas do Alto Alentejo buys 91% overall from AdVT; split per concelho not "
         "given.")]:
    wb = "Albufeira do Caia" if dam is CAIA else "Albufeira da Apartadura"
    R[uid] = dict(found_category="Surface water", confidence=conf, year="2024", status="found", water_body=wb,
                  evidence=f"{dam}. {vol} {ersar(sub)}.", source_name="Observador/Lusa; ERSAR 2024 sheet",
                  source_url=OBS, notes=f"ERSAR sheet: {ERSAR}{f} . {note}")

POVOA = ("Bulk water from Águas do Vale do Tejo; news (RR, 30 Oct 2022) tied supply in Gavião, Nisa, Crato, Alter do "
         "Chão, Fronteira, Ponte de Sor and Avis to the Póvoa e Meadas plant, but the article could not be opened "
         "(403).")
CHECK = {uid: ("AdAAlentejo2024AAb.pdf", POVOA) for uid in ["PT-1201", "PT-1206", "PT-1208", "PT-1209", "PT-1212",
                                                             "PT-1213"]}
CHECK["PT-1203"] = ("CM%20Avis2024AAb.pdf", POVOA)
CHECK["PT-1215"] = ("AdAAlentejo2024AAb.pdf", "Águas do Alto Alentejo concelho buying from Águas do Vale do Tejo; "
                    "which plant supplies Sousel not found.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-12")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("12")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

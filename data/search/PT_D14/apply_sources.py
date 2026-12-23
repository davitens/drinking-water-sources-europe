"""Write PT_D14/units_result.csv (Santarém district, 21 concelhos) and PT_D14/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility (bulk supplier, own intakes by kind) and ERSAR's 2023 base data per utility
(Relatorio_Indicadores_Dados_2023.xlsx, sheet Dados_2023: water entering the system dAA048b, treated water imported
dAA049b, own abstraction dAA064b); for Constância, EPAL's presentation on Castelo do Bode.
Same rule as Leiria (D10): Groundwater when own abstraction is more than half of the water and every own intake is a well.
Run from the repository root: python data/search/PT_D14/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
EPAL = "https://www.aprh.pt/images/stories/pdf/181018_Benoliel.pdf"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
EPAL_ALTA = "EPAL - Empresa Portuguesa das Águas Livres, S.A."


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported, own):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3, own abstraction (dAA064b) {own:,} m3 "
            f"[{own / entered:.0%} own abstraction].")


R = {}
RIBATEJO = ("Águas do Ribatejo", "AdRibatejo2024AAb.pdf", EPAL_ALTA, "NA", 88, 0, 12696139, 1692567, 11003572)
GW = {  # unit: (utility, sheet, bulk, imports from, wells, surface, entered, imported, own), confidence, note
    "PT-1416": (("Águas de Santarém", "AdSantar%C3%A9m2024AAb.pdf", EPAL_ALTA, "CM de Golegã Aquanena", 38, 0,
                 5796475, 134773, 5661702), "medium", ""),
    "PT-1406": (("Cartágua", "Cart%C3%A1gua2024AAb.pdf", EPAL_ALTA, "NA", 5, 0, 1976158, 165465, 1810693), "medium", ""),
    "PT-1402": (("Aquanena", "Aquanena2024AAb.pdf", EPAL_ALTA, "Águas de Santarém", 6, 0, 1149207, 275237, 873970),
                "medium", ""),
    "PT-1412": (("CM de Golegã", "CM%20Goleg%C3%A32024AAb.pdf", "NA", "NA", 2, 0, 875124, 0, 875124), "medium", ""),
    "PT-1421": (("Águas de Ourém", "AdOur%C3%A9m2024AAb.pdf", EPAL_ALTA, "APIN", 19, 0, 3485659, 1465513, 2020146),
                "low", "part of the concelho is served by Tejo Ambiente, which buys almost all its water"),
    "PT-1419": (RIBATEJO, "low", "Águas do Ribatejo serves 7 concelhos; its EPAL purchases (13%) may go mostly to Torres "
                "Novas, which borders the EPAL Alviela and Castelo do Bode mains"),
}
for uid in ["PT-1403", "PT-1404", "PT-1405", "PT-1407", "PT-1409", "PT-1415"]:
    GW[uid] = (RIBATEJO, "medium", "Águas do Ribatejo serves 7 concelhos; split per concelho not given")
for uid, ((who, f, alta, imp, sub, sup, entered, imported, own), conf, note) in GW.items():
    R[uid] = dict(found_category="Groundwater", confidence=conf, year="2024", status="found", water_body="",
                  evidence=ersar(alta, imp, sub, sup) + ". " + dados(who, entered, imported, own),
                  source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"{own / entered:.0%} of the water is the utility's own abstraction from wells (ERSAR 2023)"
                        + (f"; {note}" if note else "") + ". Intake counts include intakes not used that year.")
R["PT-1408"] = dict(  # Constância
    found_category="Surface water", confidence="low", year="2024", status="found", water_body="Albufeira de Castelo do Bode",
    evidence=(ersar(EPAL_ALTA, "NA", 0, 0) + ". " + dados("CM de Constância", 327545, 327545, 0).replace(
        "own abstraction].", "own abstraction; all bought from EPAL].")
              + f' EPAL presentation (APRH, 2018, {EPAL}): "Albufeira de Castelo de Bode - 86,5% do total de água captada".'),
    source_name=ERSAR_NAME, source_url=ERSAR + "CM%20Const%C3%A2ncia2024AAb.pdf",
    notes="All water bought from EPAL, whose main source is the Castelo do Bode reservoir (86.5% of water captured); "
          "Constância lies next to the reservoir and the Asseiceira treatment plant, but the main serving it is not stated.")

TEJO = "TAmbiente2024AAb.pdf"
CHECK = {
    "PT-1401": ("SM%20Abrantes2024AAb.pdf", "All own abstraction (ERSAR 2023) from 26 wells and 3 surface intakes; shares not given."),
    "PT-1410": ("CM%20Entroncamento2024AAb.pdf", "All water bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source "
                "for Entroncamento not found."),
    "PT-1414": ("CM%20RMaior2024AAb.pdf", "35% own wells, 65% bought from Águas do Vale do Tejo and Caldas da Rainha (ERSAR 2023)."),
}
for uid in ["PT-1411", "PT-1413", "PT-1417", "PT-1418", "PT-1420"]:
    CHECK[uid] = (TEJO, "Tejo Ambiente concelho: buys 99.6% of its water from Águas do Vale do Tejo and EPAL (ERSAR 2023); "
                  "the source per concelho is not given.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-14")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("14")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

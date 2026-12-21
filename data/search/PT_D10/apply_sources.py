"""Write PT_D10/units_result.csv (Leiria district, 16 concelhos) and PT_D10/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility (bulk supplier, own intakes by kind) and ERSAR's 2023 base data per utility
(Relatorio_Indicadores_Dados_2023.xlsx, sheet Dados_2023: water entering the system dAA048b, treated water imported
dAA049b, own abstraction dAA064b); for Leiria, Águas do Centro Litoral's statement on the water it supplies there.
A concelho is Groundwater when its own abstraction is more than half of its water and all its own intakes are wells.
Run from the repository root: python data/search/PT_D10/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
RTP = "https://www.rtp.pt/noticias/pais/abastecimento-de-agua-ao-municipio-de-leiria-assegurado_n1716789"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported, own):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3, own abstraction (dAA064b) {own:,} m3 "
            f"[{own / entered:.0%} own abstraction].")


R = {}
# (unit, utility, sheet, bulk, imports from, wells, surface intakes, entered, imported, own, confidence, note)
GW = [
    ("PT-1010", "CM de Marinha Grande", "CM%20MGrande2024AAb.pdf", "NA", "NA", 11, 0, 3829559, 0, 3829559, "medium", ""),
    ("PT-1015", "CM de Pombal", "CM%20Pombal2024AAb.pdf", "NA", "Águas de Ourém", 8, 0, 4661856, 8693, 4653163,
     "medium", ""),
    ("PT-1004", "Águas da Batalha", "AdBatalha2024AAb.pdf", "EPAL - Empresa Portuguesa das Águas Livres, S.A.", "NA",
     8, 0, 1288978, 286068, 1002910, "medium", "the rest is EPAL water"),
    ("PT-1016", "CM de Porto de Mós", "CM%20PM%C3%B3s2024AAb.pdf", "EPAL - Empresa Portuguesa das Águas Livres, S.A.",
     "Águas da Batalha Águas de Santarém Aquanena", 13, 0, 2098938, 719904, 1379034, "medium",
     "the rest is bought from EPAL and three neighbouring utilities"),
    ("PT-1006", "SMAS de Caldas da Rainha", "SMAS%20CRainha2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 38, 0,
     5354943, 2145006, 3209937, "medium", "the rest is Águas do Vale do Tejo water"),
    ("PT-1011", "SM de Nazaré", "SM%20Nazar%C3%A92024AAb.pdf", "Águas do Vale do Tejo, S.A.", "SM de Alcobaça", 10, 0,
     2273234, 912245, 1360989, "medium", "the rest is Águas do Vale do Tejo and Alcobaça water"),
    ("PT-1001", "SM de Alcobaça", "SM%20Alcoba%C3%A7a2024AAb.pdf", "Águas do Vale do Tejo, S.A.",
     "SMAS de Caldas da Rainha", 12, 1, 5694590, 2356113, 3338477, "low",
     "one of its 13 own intakes is surface water (volume not given); the rest is Águas do Vale do Tejo water"),
]
for uid, who, f, alta, imp, sub, sup, entered, imported, own, conf, note in GW:
    R[uid] = dict(found_category="Groundwater", confidence=conf, year="2024", status="found", water_body="",
                  evidence=ersar(alta, imp, sub, sup) + ". " + dados(who, entered, imported, own),
                  source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"{own / entered:.0%} of the water is the utility's own abstraction from wells (ERSAR 2023)"
                        + (f"; {note}" if note else "") + ". Intake counts include intakes not used that year.")
R["PT-1009"] = dict(  # Leiria
    found_category="Groundwater", confidence="low", year="2026", status="found", water_body="",
    evidence=('Águas do Centro Litoral, quoted by RTP/Lusa (6 Feb 2026): "a água fornecida ao Município de Leiria é, '
              'exclusivamente, captada em furos subterrâneos". '
              + ersar("Águas do Centro Litoral, S.A. e EPAL - Empresa Portuguesa das Águas Livres, S.A.", "Águas de Ourém",
                      17, 0) + ". " + dados("SMAS de Leiria", 10286653, 7206855, 3079798)),
    source_name="RTP / Lusa, Águas do Centro Litoral statement (2026)", source_url=RTP,
    notes=f"ERSAR sheet: {ERSAR}SMAS%20Leiria2024AAb.pdf . 30% own wells, 70% bought from AdCL (boreholes only, per "
          "AdCL) and EPAL; the EPAL share (Castelo do Bode, surface) is not given.")

CHECK = {
    "PT-1005": ("CM%20Bombarral2024AAb.pdf", "All water bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source for "
                "the Oeste not found."),
    "PT-1012": ("CM%20%C3%93bidos2024AAb.pdf", "All water bought from Águas do Vale do Tejo, Bombarral and Peniche (ERSAR "
                "2023); AdVT's source for the Oeste not found."),
    "PT-1014": ("SMAS%20Peniche2024AAb.pdf", "46% own abstraction (8 wells, 1 surface intake), 54% Águas do Vale do Tejo "
                "(ERSAR 2023); AdVT's source for the Oeste not found."),
}
for uid in ["PT-1002", "PT-1003", "PT-1007", "PT-1008", "PT-1013"]:
    CHECK[uid] = ("APIN2024AAb.pdf", "APIN concelho: APIN buys 87% of its water from Águas do Vale do Tejo and Águas do "
                  "Centro Litoral (ERSAR 2023) and has 193 wells and 6 surface intakes; source per concelho not given.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-10")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("10")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

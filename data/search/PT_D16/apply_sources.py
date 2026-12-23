"""Write PT_D16/units_result.csv (Viana do Castelo district, 10 concelhos) and PT_D16/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); Arcos de
Valdevez council papers (the S. Jorge intake and treatment plant serve the bulk system of six concelhos) and RTP/Lusa
quoting Águas do Norte (the Touvedo/São Jorge dam on the Lima).
Run from the repository root: python data/search/PT_D16/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
CMAV = "https://www.cmav.pt/cmarcos/uploads/document/file/2515/Ponto10.pdf"
RTP = "https://www.rtp.pt/noticias/pais/seis-barragens-em-risco-de-contaminacao-por-cinzas-e-uma-foi-intervencionada_n1681663"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADN = "Águas do Norte, S.A."


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3 [{imported / entered:.0%} bought in].")


SJORGE = ('Arcos de Valdevez council, agreement with Águas do Noroeste (Ponto 10): "Em 2007 ficou concluída a captação e '
          'ETA de S. Jorge, que serve o sistema em alta de Arcos de Valdevez, Ponte da Barca, Ponte de Lima, Viana do '
          f'Castelo, Caminha e Vila Nova de Cerveira." RTP/Lusa ({RTP}) quoting Águas do Norte: the dams that may be '
          'contaminated by ash include "Touvedo/São Jorge (Arcos Valdevez)".')
R = {}
for uid, who, f, sub, sup, entered, imported in [
        *[(u, "Águas do Alto Minho", "AdAMinho2024AAb.pdf", 158, 0, 13960630, 12987474)
          for u in ["PT-1601", "PT-1602", "PT-1607", "PT-1609", "PT-1610"]],
        ("PT-1606", "CM de Ponte da Barca", "CM%20PBarca2024AAb.pdf", 35, 0, 1157547, 626758)]:
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found",
                  water_body="Rio Lima (Touvedo reservoir, S. Jorge intake)",
                  evidence=SJORGE + " " + ersar(ADN, "NA", sub, sup) + ". " + dados(who, entered, imported),
                  source_name="CM Arcos de Valdevez (Ponto 10); RTP/Lusa; ERSAR 2024 sheet and 2023 base data",
                  source_url=CMAV,
                  notes=f"ERSAR sheet: {ERSAR}{f} . {imported / entered:.0%} of the water bought from Águas do Norte "
                        "(ERSAR 2023), whose S. Jorge subsystem serves this concelho; the rest from own wells. "
                        + ("Utility-level: Águas do Alto Minho serves 7 concelhos." if f.startswith("AdAM") else ""))

CHECK = {
    "PT-1605": ("AdAMinho2024AAb.pdf", "Águas do Alto Minho concelho not on the S. Jorge list; AdN's source for Paredes de "
                "Coura not found."),
    "PT-1608": ("AdAMinho2024AAb.pdf", "Águas do Alto Minho concelho not on the S. Jorge list; AdN's source for Valença not found."),
    "PT-1603": ("CM%20Melga%C3%A7o2024AAb.pdf", "50% bought from Águas do Norte, 50% own (49 wells), ERSAR 2023."),
    "PT-1604": ("CM%20Mon%C3%A7%C3%A3o2024AAb.pdf", "74% own abstraction from 35 wells and 6 surface intakes (ERSAR 2023); "
                "shares not given."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-16")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("16")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

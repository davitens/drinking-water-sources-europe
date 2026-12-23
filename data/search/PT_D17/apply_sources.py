"""Write PT_D17/units_result.csv (Vila Real district, 14 concelhos) and PT_D17/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); RTP/Lusa (2017)
on the Pinhão and Sordo dams; the Torre de Pinhão dam EIA summary (2004); ECO/Lusa (2022) on Chaves and the Alto
Rabagão reservoir.
Run from the repository root: python data/search/PT_D17/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
RTP17 = "https://www.rtp.pt/noticias/pais/seca-norte-sem-motivos-para-alarme-no-abastecimento-de-agua-para-consumo_n1040864"
EIA = "https://www.eib.org/attachments/pipeline/20050125_nts_barragem_de_torre_de_pinhao.pdf"
ECO = "https://eco.sapo.pt/2022/07/08/seca-chaves-prepara-medidas-de-contingencia-para-enfrentar-escassez-de-agua/"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADN = "Águas do Norte, S.A."
AIN = ("Águas do Interior Norte", "AdINorte2024AAb.pdf", 139, 1, 7661876, 6885431)


def ersar(sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {ADN} Entidades gestoras das quais importa água NA"; '
            f'"Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3 [{imported / entered:.0%} bought in from Águas do Norte].")


SORDO = ('RTP/Lusa (2017): "No concelho de Vila Real, o sistema do Alvão funciona, neste momento, só como reserva de água '
         'e o abastecimento ao concelho passou a ser feito pela barragem do Pinhão, em detrimento do Sordo, que canaliza a '
         'água para os municípios de Santa Marta de Penaguião, Peso da Régua e Mesão Frio."')
PINHAO = (f'Torre de Pinhão dam EIA summary (2004, {EIA}): "O subsistema de Pinhão, que integra a barragem de Torre de '
          'Pinhão, permite fazer o abastecimento de água a uma parte desta região, ou seja, a freguesias dos concelhos de '
          'Vila Real, Peso da Régua, Sabrosa e Alijó."')
CHAVES = ('ECO/Lusa (8 Jul 2022): "Neste concelho do distrito de Vila Real, a água da rede pública é fornecida pela '
          'empresa Águas do Norte, através da barragem do Alto Rabagão"')
R = {}
for uid, wb, ev, url, util in [
        ("PT-1714", "Albufeira de Torre de Pinhão (rio Pinhão)", SORDO + " " + PINHAO, RTP17, AIN),
        ("PT-1711", "Albufeira do Sordo (rio Sordo)", SORDO, RTP17, AIN),
        ("PT-1708", "Albufeira do Sordo (rio Sordo); Torre de Pinhão", SORDO + " " + PINHAO, RTP17, AIN),
        ("PT-1704", "Albufeira do Sordo (rio Sordo)", SORDO, RTP17, AIN),
        ("PT-1710", "Albufeira de Torre de Pinhão (rio Pinhão)", PINHAO, EIA, AIN),
        ("PT-1701", "Albufeira de Torre de Pinhão (rio Pinhão)", PINHAO, EIA,
         ("CM de Alijó", "CM%20Alij%C3%B32024AAb.pdf", 22, 1, 949855, 839104)),
        ("PT-1703", "Albufeira do Alto Rabagão", CHAVES, ECO,
         ("CM de Chaves", "CM%20Chaves2024AAb.pdf", 193, 0, 3575055, 2960999))]:
    who, f, sub, sup, entered, imported = util
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found", water_body=wb,
                  evidence=ev + " " + ersar(sub, sup) + ". " + dados(who, entered, imported),
                  source_name="News / EIA summary on Águas do Norte's dams; ERSAR 2024 sheet and 2023 base data",
                  source_url=url,
                  notes=f"ERSAR sheet: {ERSAR}{f} . Most water bought from Águas do Norte, whose supply here is the "
                        "named reservoir; the rest from own wells and springs."
                        + (" Utility-level: Águas do Interior Norte serves 6 concelhos." if f.startswith("AdI") else ""))

for uid, who, f, sub, sup, conf, note in [
        ("PT-1709", "CM de Ribeira de Pena", "CM%20RPena2024AAb.pdf", 111, 0, "medium", "no surface intakes"),
        ("PT-1705", "CM de Mondim de Basto", "CM%20MBasto2024AAb.pdf", 115, 1, "low",
         "1 of 116 intakes is surface water; all water own abstraction (ERSAR 2023: 586,353 m3, none bought)"),
        ("PT-1713", "CM de Vila Pouca de Aguiar", "CM%20VPAguiar2024AAb.pdf", 107, 1, "low",
         "1 of 108 intakes is surface water; no water bought (ERSAR 2023)")]:
    R[uid] = dict(found_category="Groundwater", confidence=conf, year="2024", status="found", water_body="",
                  evidence=ersar(sub, sup) + ".", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"Águas do Norte is listed as bulk supplier but {who} bought no water in 2023 (ERSAR base data); "
                        f"own intakes are wells and springs; {note}. Intake counts include intakes not used that year.")

CHECK = {
    "PT-1707": ("AdINorte2024AAb.pdf", "Águas do Interior Norte concelho (Murça); the EIA says the Douro Norte region is "
                "served by the Pinhão, Sordo, Campeã and Vila Chã subsystems, but not which one serves Murça."),
    "PT-1712": ("CM%20Valpa%C3%A7os2024AAb.pdf", "82% bought from Águas do Norte (ERSAR 2023); AdN's source for Valpaços not found."),
    "PT-1706": ("CM%20Montalegre2024AAb.pdf", "44% bought from Águas do Norte, the rest from 248 wells and 13 surface intakes "
                "(ERSAR 2023)."),
    "PT-1702": ("CM%20Boticas2024AAb.pdf", "118 own wells and springs, Águas do Norte as bulk supplier; no 2023 volumes."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-17")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("17")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

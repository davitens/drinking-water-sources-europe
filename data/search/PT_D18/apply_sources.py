"""Write PT_D18/units_result.csv (Viseu district, 24 concelhos) and PT_D18/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); ECO (Dec 2024)
on the Fagilde dam (river Dão), which serves Viseu, Nelas, Mangualde, Penalva do Castelo and Sátão; APA's 2015
environmental-review opinion on the Pretarouca dam (river Balsemão, Águas do Norte), the source for Armamar, Tarouca,
Lamego and Resende.
Run from the repository root: python data/search/PT_D18/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
ECO = "https://eco.sapo.pt/2024/12/09/nova-barragem-de-fagilde-estara-construida-ate-2029"
APA = "https://siaia.apambiente.pt/AIADOC/AIA2587/ParecerCA_2587.pdf"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADN = "Águas do Norte, S.A."


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported, own=None):
    own_txt = f", own abstraction (dAA064b) {own:,} m3" if own is not None else ""
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3{own_txt} [{imported / entered:.0%} bought in].")


R = {}
FAGILDE = ('ECO (9 Dec 2024): "A barragem de Fagilde, que atualmente serve os municípios de Viseu, Nelas, Mangualde, '
           'Penalva do Castelo e Sátão"')
for uid, who, f, alta, imp, sub, sup, entered, imported, own, note in [
        ("PT-1823", "SMAS de Viseu", "SMAS%20Viseu2024AAb.pdf", "NA", "Águas do Planalto", 10, 4, 9634552, 2122, 9632430,
         "Viseu's own abstraction includes 4 surface intakes (Fagilde) and 10 wells; shares not given."),
        ("PT-1806", "CM de Mangualde", "CM%20Mangualde2024AAb.pdf", "NA", "SMAS de Viseu CM de Penalva do Castelo", 22, 1,
         2999095, 2302641, 696454, "77% bought, mainly from SMAS de Viseu (Fagilde)."),
        ("PT-1809", "CM de Nelas", "CM%20Nelas2024AAb.pdf", "NA", "CM de Mangualde", 0, 0, 1300557, 1300557, 0,
         "All water bought from Mangualde, which buys from Viseu (Fagilde).")]:
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found",
                  water_body="Albufeira de Fagilde (rio Dão)",
                  evidence=FAGILDE + ". " + ersar(alta, imp, sub, sup) + ". " + dados(who, entered, imported, own),
                  source_name="ECO (2024); ERSAR 2024 sheet and 2023 base data", source_url=ECO,
                  notes=f"ERSAR sheet: {ERSAR}{f} . {note}")

BALSEMAO = (f'APA, environmental-review opinion on the Pretarouca dam (2015, {APA}): "A Barragem de Pretarouca, a '
            'funcionar desde o outono-inverno de 2009/2010, situada no concelho de Lamego, distrito de Viseu, é atualmente '
            'destinada exclusivamente a abastecimento urbano de água"; the Balsemão source was created for "o '
            'abastecimento de água às populações dos concelhos de Armamar, Tarouca, Lamego, Resende, e parte dos concelhos '
            'de Castro Daire, Vila Nova de Paiva e Cinfães".')
for uid, who, f, imp, sub, sup, entered, imported in [
        ("PT-1805", "CM de Lamego", "CM%20Lamego2024AAb.pdf", "NA", 10, 0, 2324882, 2196240),
        ("PT-1813", "CM de Resende", "CM%20Resende2024AAb.pdf", "NA", 20, 0, 821131, 506136),
        ("PT-1820", "CM de Tarouca", "CM%20Tarouca2024AAb.pdf", "CM de Lamego", 11, 1, 793447, 409562)]:
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found",
                  water_body="Albufeira de Pretarouca (rio Balsemão)",
                  evidence=BALSEMAO + " " + ersar(ADN, imp, sub, sup) + ". " + dados(who, entered, imported),
                  source_name="APA, parecer da Comissão de Avaliação, AIA 2587; ERSAR 2024 sheet and 2023 base data",
                  source_url=APA,
                  notes=f"ERSAR sheet: {ERSAR}{f} . {imported / entered:.0%} of the water bought from Águas do Norte "
                        "(ERSAR 2023), whose Balsemão subsystem draws on Pretarouca; the rest from own wells.")

GW = [  # unit, utility, sheet, wells, surface, entered, own, confidence, note
    ("PT-1817", "CM de Sátão", "CM%20S%C3%A1t%C3%A3o2024AAb.pdf", "CM de Penalva do Castelo", 27, 0, 913452, 890955, "medium",
     "ECO counts Sátão among the Fagilde concelhos, but its imports are 2% of its water"),
    ("PT-1824", "CM de Vouzela", "CM%20Vouzela2024AAb.pdf", "NA", 71, 0, None, None, "medium",
     "no bulk supplier and no imports; 2023 volumes not reported"),
    ("PT-1810", "CM de Oliveira de Frades", "CM%20OFrades2024AAb.pdf", "NA", 21, 1, 635845, 635845, "low",
     "one of its 22 intakes is surface water (volume not given)"),
    ("PT-1816", "CM de São Pedro do Sul", "CM%20SPSul2024AAb.pdf", "NA", 100, 3, 732936, 732936, "low",
     "3 of its 103 intakes are surface water (volumes not given)"),
    ("PT-1803", "CM de Castro Daire", "CM%20CDaire2024AAb.pdf", "NA", 71, 4, None, None, "low",
     "4 of 75 intakes are surface water; no imports; 2023 volumes not reported"),
    ("PT-1822", "CM de Vila Nova de Paiva", "CM%20VNPaiva2024AAb.pdf", "NA", 32, 2, None, None, "low",
     "2 of 34 intakes are surface water; no imports; 2023 volumes not reported"),
    ("PT-1812", "CM de Penedono", "CM%20Penedono2024AAb.pdf", "CM de Penedono", 9, 1, None, None, "low",
     "1 of 10 intakes is surface water; 2023 volumes not reported"),
]
for uid, who, f, imp, sub, sup, entered, own, conf, note in GW:
    vol = (f" ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, own "
           f"abstraction (dAA064b) {own:,} m3 [{own / entered:.0%} own].") if entered else ""
    R[uid] = dict(found_category="Groundwater", confidence=conf, year="2024", status="found", water_body="",
                  evidence=ersar("NA", imp, sub, sup) + "." + vol, source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"Own intakes, nearly all wells or springs; {note}. Intake counts include intakes not used that year.")

CHECK = {
    "PT-1801": ("CM%20Armamar2024AAb.pdf", "87% bought from Águas do Norte (ERSAR 2023), delivered at the Lumiares plant; "
                "Pretarouca was planned for Armamar too, but Lumiares' source not confirmed."),
    "PT-1811": ("CM%20PCastelo2024AAb.pdf", "63% own abstraction (10 wells, 2 surface intakes), 37% from Viseu (Fagilde), "
                "ERSAR 2023; shares of the own intakes not given."),
    "PT-1804": ("AdNorte%20(PEM)2024AAb.pdf", "90% bought from Águas do Norte and AdDP (ERSAR 2023); source not given."),
}
for uid, who, f, pct in [("PT-1815", "São João da Pesqueira", "CM%20SJPesqueira2024AAb.pdf", "100%"),
                         ("PT-1818", "Sernancelhe", "CM%20Sernancelhe2024AAb.pdf", "68%"),
                         ("PT-1819", "Tabuaço", "CM%20Tabua%C3%A7o2024AAb.pdf", "74%"),
                         ("PT-1807", "Moimenta da Beira", "CM%20MBeira2024AAb.pdf", "69%")]:
    CHECK[uid] = (f, f"{pct} bought from Águas do Norte (ERSAR 2023); AdN's source for {who} not found.")
for uid in ["PT-1802", "PT-1808", "PT-1814", "PT-1821"]:
    CHECK[uid] = ("AdPlanalto2024AAb.pdf", "Águas do Planalto (Carregal do Sal, Mortágua, Santa Comba Dão, Tábua, Tondela): "
                  "99.6% own abstraction (ERSAR 2023) from 33 wells and 6 surface intakes; shares not given.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-18")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("18")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

"""Write PT_D06/units_result.csv (Coimbra district, 17 concelhos) and PT_D06/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); for the
concelhos fed by Águas do Centro Litoral's Boavista plant, AdCL's statement (RTP/Lusa, Feb 2026) and AdCL's 2019
presentation (Boavista: 3 horizontal-drain wells in the Mondego alluvium; a spill upstream would contaminate the river
water they draw). Treated like the Carvoeiro wells in Aveiro (D01): Bank filtration, low.
Run from the repository root: python data/search/PT_D06/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
RTP = "https://www.rtp.pt/noticias/especiais/qualidade-da-agua-fornecida-aos-municipios-do-centro-litoral-esta-assegurada_e1718585"
ADCL19 = "https://www.aprh.pt/images/stories/pdf/12jun2019_IsabelSaMarques.pdf"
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
BMG = ("Águas do Baixo Mondego e Gândara", "AdBMGandara2024AAb.pdf", "NA", "INOVA APIN CM de Pombal", 34, 0,
       6126756, 540765, 5585991)
GW = {
    "PT-0602": (("INOVA", "Inova2024AAb.pdf", "NA", "NA", 3, 0, 4202727, 0, 4202727), "medium", ""),
    "PT-0605": (("Águas da Figueira", "AdFigueira2024AAb.pdf", "NA", "CM de Pombal", 17, 1, 4291117, 8543, 4282574),
                "low", "one of its 18 intakes is surface water (volume not given)"),
}
for uid in ["PT-0608", "PT-0610", "PT-0615"]:
    GW[uid] = (BMG, "medium", "the utility serves Mira, Montemor-o-Velho and Soure; split per concelho not given")
for uid, ((who, f, alta, imp, sub, sup, entered, imported, own), conf, note) in GW.items():
    R[uid] = dict(found_category="Groundwater", confidence=conf, year="2024", status="found", water_body="",
                  evidence=ersar(alta, imp, sub, sup) + ". " + dados(who, entered, imported, own),
                  source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"{own / entered:.0%} of the water is the utility's own abstraction (ERSAR 2023)"
                        + (f"; {note}" if note else "") + ". Intake counts include intakes not used that year.")

BOAVISTA = ('Águas do Centro Litoral, quoted by RTP/Lusa (12 Feb 2026): "A água fornecida aos municípios de Coimbra, '
            'Condeixa-a-Nova, Lousã, Mealhada, Miranda do Corvo e Penela, a partir da Estação de Tratamento de Água (ETA) '
            f'da Boavista". AdCL presentation (APRH 2019, {ADCL19}): "Boavista: 3 Poços de Drenos Horizontais"; '
            'hazard listed for them: "Derrame a montante das captações Contaminação biológica e/ ou química do rio Mondego".')
for uid, who, f, entered, imported, own, conf, extra in [
        ("PT-0603", "Águas de Coimbra", "AdCoimbra2024AAb.pdf", 12752987, 12752987, 0, "low",
         ersar("Águas do Centro Litoral, S.A.", "INOVA CM de Condeixa-a-Nova", 0, 0)),
        ("PT-0604", "CM de Condeixa-a-Nova", "CM%20CNova2024AAb.pdf", 1758799, 1758799, 0, "low",
         ersar("Águas do Centro Litoral, S.A.", "NA", 5, 0)),
        ("PT-0609", "CM de Miranda do Corvo", "CM%20MCorvo2024AAb.pdf", 995186, 813301, None, "low",
         ersar("Águas do Centro Litoral, S.A.", "Águas de Coimbra", 19, 6)),
        ("PT-0607", None, None, None, None, None, "low", ""),
        ("PT-0614", None, None, None, None, None, "low", "")]:
    vol = ""
    if who:
        vol = (f" ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated "
               f"water imported (dAA049b) {imported:,} m3 [{imported / entered:.0%} bought in].")
    R[uid] = dict(found_category="Bank filtration", confidence=conf, year="2026", status="found",
                  water_body="Rio Mondego (horizontal-drain wells at Boavista, Coimbra)",
                  evidence=BOAVISTA + (" " + extra + "." if extra else "") + vol,
                  source_name="RTP / Lusa, Águas do Centro Litoral statement (2026); AdCL presentation (APRH 2019)",
                  source_url=RTP,
                  notes=("AdCL names this concelho among those fed from the Boavista plant, whose water it calls "
                         "'exclusivamente captada em furos subterrâneos': 3 horizontal-drain (collector) wells in the "
                         "Mondego alluvium, treated here as bank filtration as for Carvoeiro (Aveiro). "
                         + ("" if who else "Retail by APIN, which has its own wells too; shares not given.")))

CHECK = {
    "PT-0601": ("CM%20Arganil2024AAb.pdf", "91% bought from Águas do Centro Litoral (ERSAR 2023), whose Arganil centre's "
                "source is not given; 103 own wells and 1 surface intake."),
    "PT-0611": ("APSEstrela2024AAb.pdf", "Águas Públicas da Serra da Estrela buys 88% of its water from Águas do Vale do "
                "Tejo (ERSAR 2023); source per concelho not given."),
    "PT-0613": ("CM%20Penacova2024AAb.pdf", "Buys from Águas do Centro Litoral and neighbours; 4 wells and 2 surface "
                "intakes; no 2023 volumes."),
}
for uid in ["PT-0606", "PT-0612", "PT-0617"]:
    CHECK[uid] = ("APIN2024AAb.pdf", "APIN concelho: APIN buys 87% of its water from Águas do Vale do Tejo and Águas do "
                  "Centro Litoral (ERSAR 2023); source per concelho not given.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)
R["PT-0616"] = dict(found_category="", confidence="", year="", status="no source found", water_body="", evidence="",
                    source_name="", source_url="", notes="Tábua: no ERSAR 2024 sheet found.")

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-06")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("06")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

"""Write PT_D05/units_result.csv (Castelo Branco district, 11 concelhos) and PT_D05/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); Agroportal/Lusa
on the Santa Águeda (Marateca) reservoir, which supplies Castelo Branco, Fundão, Idanha-a-Nova and Vila Velha de Ródão;
APA's 2017 fire report (Santa Águeda supplies Castelo Branco city); APRH 2011 on the Cova da Beira scheme (Meimoa and
Sabugal dams), which supplies Penamacor, Belmonte and Fundão among others.
Run from the repository root: python data/search/PT_D05/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
AGRO = "https://bo.agroportal.pt/seca-albufeira-de-castelo-branco-esta-com-87-da-capacidade-de-armazenamento"
APA = ("https://apambiente.pt/sites/default/files/_SNIAMB_Agua/DRH/Acoes/Reabilitacao/ProtecaoRHIncendios/"
       "Relatorio_IncendiosAgoOut2017_05Dez2017.pdf")
APRH = "https://www.aprh.pt/jt-out-2011/pdf/10.pdf"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADVT = "Águas do Vale do Tejo, S.A."


def ersar(alta, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água NA"; '
            f'"Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3 [{imported / entered:.0%} bought from Águas do Vale do Tejo].")


SAGUEDA = ('Agroportal/Lusa: "A albufeira de Santa Águeda é responsável pelo abastecimento público de água a quatro '
           'concelhos: Castelo Branco, Fundão, Idanha-a-Nova e Vila Velha de Ródão."')
APA_Q = (f' APA, 2017 fire report ({APA}): "albufeira de Santa Águeda cuja água abastece a cidade de Castelo Branco".')
MEIMOA = (f'APRH 2011 ({APRH}), Cova da Beira scheme (Sabugal and Meimoa dams): "permite o abastecimento público das '
          'populações dos concelhos de Sabugal, Almeida, Pinhel, Penamacor, Belmonte e Fundão".')
R = {}
for uid, who, f, sub, sup, entered, imported, conf, ev, url, wb in [
        ("PT-0502", "SM de Castelo Branco", "SM%20CBranco2024AAb.pdf", 6, 0, 4457805, 4442374, "medium",
         SAGUEDA + APA_Q, AGRO, "Albufeira de Santa Águeda (Marateca), ribeira da Ocreza"),
        ("PT-0505", "CM de Idanha-a-Nova", "CM%20INova2024AAb.pdf", 1, 0, 1427329, 1417675, "low", SAGUEDA, AGRO,
         "Albufeira de Santa Águeda (Marateca)"),
        ("PT-0511", "CM de Vila Velha de Ródão", "CM%20VVR%C3%B3d%C3%A3o2024AAb.pdf", 0, 0, 347573, 347573, "low",
         SAGUEDA, AGRO, "Albufeira de Santa Águeda (Marateca)"),
        ("PT-0504", "Aquafundalia", "Aquafundalia2024AAb.pdf", 88, 2, 2006088, 1609591, "low", SAGUEDA + " " + MEIMOA,
         AGRO, "Albufeira de Santa Águeda (Marateca); Albufeira da Meimoa"),
        ("PT-0507", "CM de Penamacor", "CM%20Penamacor2024AAb.pdf", 0, 0, 713307, 713307, "low", MEIMOA, APRH,
         "Albufeiras da Meimoa e do Sabugal"),
        ("PT-0501", "CM de Belmonte", "CM%20Belmonte2024AAb.pdf", 0, 0, 725169, 725169, "low", MEIMOA, APRH,
         "Albufeiras da Meimoa e do Sabugal")]:
    R[uid] = dict(found_category="Surface water", confidence=conf, year="2024", status="found", water_body=wb,
                  evidence=ev + " " + ersar(ADVT, sub, sup) + ". " + dados(who, entered, imported),
                  source_name="News / APA / APRH on Águas do Vale do Tejo's reservoirs; ERSAR 2024 sheet and 2023 base data",
                  source_url=url,
                  notes=f"ERSAR sheet: {ERSAR}{f} . {imported / entered:.0%} of the water bought from Águas do Vale do "
                        "Tejo (ERSAR 2023), whose supply here is the named reservoir."
                        + (" The Meimoa source is a 2011 description." if url == APRH else ""))
R["PT-0510"] = dict(  # Vila de Rei
    found_category="Surface water", confidence="medium", year="2024", status="found", water_body="",
    evidence=ersar("NA", 0, 1) + ". ERSAR base data 2023: water entering the system (dAA048b) 324,123 m3, all own "
             "abstraction (dAA064b) 324,123 m3, none bought.",
    source_name=ERSAR_NAME, source_url=ERSAR + "CM%20VRei2024AAb.pdf",
    notes="The only own intake is surface water and no water is bought (ERSAR 2023); water body not named.")

CHECK = {
    "PT-0503": ("AdCovilh%C3%A32024AAb.pdf", "Águas da Covilhã buys all its water from ICOVI (30 wells, 1 surface intake: "
                "the Cova do Viriato reservoir); a 2010 figure was 31% surface, 69% groundwater; current split not given."),
    "PT-0509": ("CM%20Sert%C3%A32024AAb.pdf", "96% bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source for Sertã "
                "(Cabril or Santa Luzia reservoirs?) not confirmed."),
    "PT-0506": ("CM%20Oleiros2024AAb.pdf", "75% bought from Águas do Vale do Tejo, 25% from 87 own wells (ERSAR 2023); AdVT's "
                "source for Oleiros not confirmed."),
    "PT-0508": ("CM%20PNova2024AAb.pdf", "98% bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source for "
                "Proença-a-Nova not found."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-05")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("05")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

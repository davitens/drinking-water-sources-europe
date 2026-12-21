"""Write PT_D09/units_result.csv (Guarda district, 14 concelhos) and PT_D09/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); Agroportal/Lusa on
the Caldeirão dam (Guarda); APRH 2011 on the Cova da Beira scheme (Sabugal and Meimoa dams); Mêda council's 2024
description of its supply system and Foz Côa council's 2022 water plan (Ranhados dam).
Run from the repository root: python data/search/PT_D09/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
AGRO = "https://www.agroportal.pt/seca-guarda-prepara-plano-de-acao-para-reduzir-consumos-de-agua-em-caso-de-necessidade/"
APRH = "https://www.aprh.pt/jt-out-2011/pdf/10.pdf"
MEDA = "https://cdn.cm-meda.pt/Documentos/agua-saneamento-e-residuos-solidos/CaracterizacaoSistemaAbastecimentoAguaMeda2024.pdf"
FOZ = ("https://www.cm-fozcoa.pt/images/noticias/2022/gestao-eficiente-do-abastecimento-de-agua/"
       "Plano-de-Acao-para-a-Gestao-Eficiente-do-Abastecimento-de-Agua.pdf")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADVT = "Águas do Vale do Tejo, S.A."


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported):
    return (f" ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3 [{imported / entered:.0%} bought in].")


CALDEIRAO = ('Agroportal/Lusa: "a barragem do Caldeirão, que abastece a cidade e grande parte do concelho, “está '
             'praticamente no máximo da sua cota”"')
MEIMOA = (f'APRH 2011 ({APRH}), Cova da Beira scheme (Sabugal and Meimoa dams): "permite o abastecimento público das '
          'populações dos concelhos de Sabugal, Almeida, Pinhel, Penamacor, Belmonte e Fundão".')
RANH_MEDA = 'Mêda council (2024): "Sistemas com origem de água superficial A BARRAGEM DE RANHADOS".'
RANH_FOZ = (f'Foz Côa council water plan (2022, {FOZ}): "Saídas Clientes da ETA Ranhados - ano 2022 Saida Mêda Saida '
            'S. J. Pesqueira Saida V. N. Foz Côa".')
APA_ALT = ("Águas Públicas em Altitude", "APAltitude2024AAb.pdf")
R = {}
for uid, (who, f), alta, imp, sub, sup, vol, ev, url, wb, note in [
        ("PT-0907", APA_ALT, ADVT, "NA", 43, 0, None, CALDEIRAO, AGRO, "Barragem do Caldeirão (rio Caldeirão, Mondego basin)",
         "Águas Públicas em Altitude (Celorico da Beira, Guarda, Manteigas, Sabugal) buys from AdVT and has 43 wells; "
         "no 2023 volumes; the Caldeirão dam supplies the city and most of the concelho."),
        ("PT-0911", APA_ALT, ADVT, "NA", 43, 0, None, MEIMOA, APRH, "Albufeiras do Sabugal e da Meimoa",
         "Águas Públicas em Altitude concelho; the Sabugal dam is in the concelho; 2011 description."),
        ("PT-0902", ("CM de Almeida", "CM%20Almeida2024AAb.pdf"), ADVT, "NA", 0, 0, (800657, 800657), MEIMOA, APRH,
         "Albufeiras do Sabugal e da Meimoa", "All water bought from AdVT; 2011 description of the scheme."),
        ("PT-0910", ("CM de Pinhel", "CM%20Pinhel2024AAb.pdf"), ADVT, "NA", 0, 1, (791925, 769973), MEIMOA, APRH,
         "Albufeiras do Sabugal e da Meimoa", "97% bought from AdVT; 2011 description of the scheme."),
        ("PT-0909", ("CM de Mêda", "CM%20M%C3%AAda2024AAb.pdf"), ADVT, "CM de Penedono", 5, 0, (440336, 428777),
         RANH_MEDA + " " + RANH_FOZ, MEDA, "Albufeira de Ranhados (ribeira de Teja)", "97% bought from AdVT (Ranhados)."),
        ("PT-0914", ("CM de Vila Nova de Foz Coa", "CM%20VNFCoa2024AAb.pdf"), "Águas do Norte, S.A.", "NA", 0, 1,
         (838077, 792948), RANH_FOZ, FOZ, "Albufeira de Ranhados (ribeira de Teja)", "95% bought from Águas do Norte (Ranhados).")]:
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found", water_body=wb,
                  evidence=ev + " " + ersar(alta, imp, sub, sup) + "." + (dados(who, *vol) if vol else ""),
                  source_name="Agroportal / APRH / council documents on the bulk reservoir; ERSAR 2024 sheet and 2023 base data",
                  source_url=url, notes=f"ERSAR sheet: {ERSAR}{f} . {note}")

CHECK = {
    "PT-0903": ("APAltitude2024AAb.pdf", "Águas Públicas em Altitude concelho (Celorico da Beira); AdVT's source here not confirmed."),
    "PT-0908": ("APAltitude2024AAb.pdf", "Águas Públicas em Altitude concelho (Manteigas); AdVT's source here not confirmed."),
    "PT-0913": ("AdTeja2024AAb.pdf", "Águas da Teja: all own abstraction (ERSAR 2023) from 6 wells and 1 surface intake; shares not given."),
    "PT-0904": ("CM%20FCRodrigo2024AAb.pdf", "99.8% bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source here not found."),
    "PT-0901": ("CM%20ABeira2024AAb.pdf", "85% bought from Águas do Vale do Tejo (ERSAR 2023); possibly Ranhados, not confirmed."),
    "PT-0905": ("CM%20FAlgodres2024AAb.pdf", "90% bought from Águas do Vale do Tejo (ERSAR 2023); AdVT's source here not found."),
}
for uid in ["PT-0906", "PT-0912"]:
    CHECK[uid] = ("APSEstrela2024AAb.pdf", "Águas Públicas da Serra da Estrela buys 88% of its water from Águas do Vale do "
                  "Tejo (ERSAR 2023); source per concelho not given.")
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-09")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("09")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

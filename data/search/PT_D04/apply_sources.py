"""Write PT_D04/units_result.csv (Bragança district, 12 concelhos) and PT_D04/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility and ERSAR's 2023 base data per utility (as for Leiria, D10); news and council
documents naming the reservoirs: Serra Serrada and Veiguinhas (Bragança city), ETA do Azibo (Macedo de Cavaleiros),
Fontelonga (Carrazeda de Ansiães), Bastelos (Mogadouro), Ferradosa (Freixo de Espada à Cinta).
Run from the repository root: python data/search/PT_D04/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
RTPB = "https://www.rtp.pt/noticias/ambiente/braganca-quer-construir-charcas-e-barragens-para-armazenar-agua_n1042958"
RNT = "https://siaia.apambiente.pt/AIADOC/AIA1162/RNT1162.pdf"
AZIBO = "https://www.cm-macedodecavaleiros.pt/cmmacedocavaleiros/uploads/document/file/12591/eta_do_azibo.pdf"
DN = ("https://www.dn.pt/arquivo/diario-de-noticias/"
      "sao-joao-da-pesqueira-admite-que-pode-ficar-sem-agua-ate-meados-de-setembro-15068529.html")
MOG = "https://www.noticiasaominuto.com/casa/1944607/abastecimento-de-agua-equipamento-vai-minimizar-impacto-do-manganes"
RTPA = "https://www.rtp.pt/noticias/pais/seis-barragens-em-risco-de-contaminacao-por-cinzas-e-uma-foi-intervencionada_n1681663"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADN = "Águas do Norte, S.A."


def ersar(alta, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água NA"; '
            f'"Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


R = {}
for uid, f, alta, sub, sup, conf, ev, url, wb, note in [
        ("PT-0402", "CM%20Bragan%C3%A7a2024AAb.pdf", ADN, 185, 1, "low",
         'RTP/Lusa: "O abastecimento de água para consumo da população da cidade está assegurado depois da construção da '
         f'barragem de Veiguinhas". Origem de água EIA summary (2004, {RNT}): "O abastecimento de água à cidade de Bragança '
         'e áreas limítrofes tem sido assegurado a partir de recursos hídricos armazenados na barragem de Serra Serrada". '
         f'DN/Lusa ({DN}): "a maior parte da população está concentrada na cidade abastecida por duas barragens".',
         RTPB, "Albufeiras de Serra Serrada e Veiguinhas (rio Sabor)",
         "The city (most of the population) is supplied from the Serra Serrada and Veiguinhas dams; the 114 villages "
         "use 185 local wells and springs."),
        ("PT-0405", "CM%20MCavaleiros2024AAb.pdf", ADN, 15, 0, "medium",
         'Macedo de Cavaleiros council water-quality notice (3rd quarter 2022): "ZONA DE ABASTECIMENTO: ETA DO AZIBO (Ala, '
         'Meles, Carrapatinha"; the list includes the town, "Macedo de Cavaleiros".',
         AZIBO, "Albufeira do Azibo",
         "The ETA do Azibo (Azibo reservoir) supplies the town and about 38 villages; 2023 volumes not reported."),
        ("PT-0403", "AdCarrazeda2024AAb.pdf", "NA", 12, 1, "low",
         'DN/Lusa: "A barragem de Fotelonga é a única reserva para abastecimento deste e de algumas aldeias do concelho '
         'vizinho de Vila Flor". ERSAR base data 2023, Águas de Carrazeda: water entering the system (dAA048b) 497,814 m3, '
         'all own abstraction.',
         DN, "Albufeira da Fontelonga", "Its own intakes are 12 wells and the Fontelonga surface intake; the reservoir is "
         "the concelho's only reserve; volumes per intake not given."),
        ("PT-0408", "CM%20Mogadouro2024AAb.pdf", ADN, 14, 2, "low",
         'Notícias ao Minuto/Lusa (2 Mar 2022): "todas as análises efetuadas à qualidade da água proveniente da barragem '
         'de Bastelos"; the new Bastelos plant "foi programada de acordo com os consumos médios do concelho".',
         MOG, "Albufeira de Bastelos", "The Bastelos reservoir is the main source of the concelho's network; 2023 "
                                       "volumes not reported."),
        ("PT-0404", "AdINorte2024AAb.pdf", ADN, 139, 1, "low",
         'RTP/Lusa quoting Águas do Norte: its dams at risk from ash include "Ferradosa (Freixo de Espada à Cinta)". '
         f'ERSAR base data 2023 ({DADOS}), Águas do Interior Norte: water entering the system (dAA048b) 7,661,876 m3, '
         'treated water imported (dAA049b) 6,885,431 m3 [90% bought from Águas do Norte].',
         RTPA, "Albufeira da Ferradosa",
         "Águas do Interior Norte (6 concelhos) buys 90% from Águas do Norte; the Ferradosa dam is AdN's supply dam in "
         "Freixo, but no document says outright that it supplies the concelho.")]:
    R[uid] = dict(found_category="Surface water", confidence=conf, year="2024", status="found", water_body=wb,
                  evidence=ev + " " + ersar(alta, sub, sup) + ".",
                  source_name="News / council documents naming the reservoir; ERSAR 2024 sheet", source_url=url,
                  notes=f"ERSAR sheet: {ERSAR}{f} . {note}")

CHECK = {
    "PT-0407": ("CM%20Mirandela2024AAb.pdf", "94% bought from Águas do Norte (ERSAR 2023); AdN's source for Mirandela not found."),
    "PT-0401": ("CM%20AF%C3%A92024AAb.pdf", "97% bought from Águas do Norte (ERSAR 2023); news calls the Serra de Bornes "
                "'a fonte do concelho'; source type not confirmed."),
    "PT-0410": ("CM%20VFlor2024AAb.pdf", "96% bought from Águas do Norte and Águas de Carrazeda (ERSAR 2023); source not confirmed."),
    "PT-0409": ("AdINorte2024AAb.pdf", "Águas do Interior Norte concelho; a 2004 EIA named the Vale de Ferreiros dam and "
                "wells for the town; current source not confirmed."),
    "PT-0406": ("CM%20MDouro2024AAb.pdf", "All own abstraction from 4 wells and 2 surface intakes (ERSAR 2023); shares not given."),
    "PT-0411": ("CM%20Vimioso2024AAb.pdf", "All own abstraction from 19 wells and 2 surface intakes (a weir on the Angueira); "
                "shares not given."),
    "PT-0412": ("CM%20Vinhais2024AAb.pdf", "109 own wells and springs plus water bought from Águas do Norte; shares not given."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence="ERSAR 2024 sheet of the retail utility.", source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-04")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("04")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

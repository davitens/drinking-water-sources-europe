"""Write PT_D01/units_result.csv (Aveiro district, 19 concelhos) and PT_D01/municipalities.csv.

Sources: ERSAR's 2024 sheet per utility (bulk supplier, own intakes by kind), ERSAR's 2023 base data per utility
(Relatorio_Indicadores_Dados_2023.xlsx, sheet Dados_2023: water entering the system dAA048b, treated water imported
dAA049b, own abstraction dAA064b, exported dAA067a), AdDP's 2024 report (Lever on the Douro) and two documents on the
Carvoeiro regional system (wells and boreholes in the Vouga alluvium).
Run from the repository root: python data/search/PT_D01/apply_sources.py
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
DADOS = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
         "Relatorio_Indicadores_Dados_2023.xlsx")
ADDP = "https://www.addp.pt/content/uploads/2025/04/AdDP-RC-2024-1.pdf"
APRH = "https://www.aprh.pt/congressoagua98/files/com/058.pdf"
ESTARREJA = ("https://www.cm-estarreja.pt/media/Documentos/Ambiente/Plano%20Municipal%20de%20agua/"
             "Diagnostico_Plano_Municipal_agua.pdf")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def dados(who, entered, imported, own):
    return (f"ERSAR base data 2023 ({DADOS}), {who}: water entering the system (dAA048b) {entered:,} m3, treated water "
            f"imported (dAA049b) {imported:,} m3, own abstraction (dAA064b) {own:,} m3 "
            f"[{imported / entered:.0%} bought in].")


LEVER = ('AdDP R&C 2024 p.51: "A principal origem de água deste subsistema é o rio Douro" [Lever subsystem]; the Lever '
         'intakes gave about 85% of all water AdDP captured in 2024.')
R = {}
# all or nearly all water bought from Águas do Douro e Paiva (Lever, river Douro)
for uid, who, f, entered, imported, own, sub in [
        ("PT-0109", "Indaqua Feira", "Ind.%20Feira2024AAb.pdf", 5146964, 5146964, 0, 0),
        ("PT-0113", "Indaqua Oliveira de Azeméis", "Ind.%20OAzem%C3%A9is2024AAb.pdf", 2355806, 2306144, 49662, 7),
        ("PT-0107", "CM de Espinho", "CM%20Espinho2024AAb.pdf", 2255264, 2255264, 0, 0),
        ("PT-0106", "CM de Castelo de Paiva", "CM%20CPaiva2024AAb.pdf", 1938708, 1905218, 33490, 7)]:
    imp = "CM de Vale de Cambra" if uid == "PT-0113" else "NA"
    R[uid] = dict(found_category="Surface water", confidence="low", year="2024", status="found", water_body="Douro",
                  evidence=ersar("Águas do Douro e Paiva, S.A.", imp, sub, 0) + ". " + dados(who, entered, imported, own)
                           + " " + LEVER,
                  source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes=f"{who} buys {imported / entered:.0%} of its water from AdDP (ERSAR 2023); AdDP's main source is "
                        f"the Douro at Lever ({ADDP}). Utility-level: which AdDP subsystem feeds the concelho not stated.")
R["PT-0116"] = dict(  # São João da Madeira
    found_category="Mixed", confidence="medium", year="2024", status="found", water_body="Douro",
    evidence=ersar("Águas do Douro e Paiva, S.A.", "NA", 4, 0) + ". " + dados("Águas de S. João", 1594534, 799175, 795359),
    source_name=ERSAR_NAME, source_url=ERSAR + "AdSJoao2024AAb.pdf",
    notes="Half bought from AdDP (Douro, surface), half from 4 own wells (groundwater), ERSAR 2023 volumes.")
R["PT-0103"] = dict(  # Anadia
    found_category="Groundwater", confidence="medium", year="2024", status="found", water_body="",
    evidence=ersar("NA", "NA", 15, 0) + ". " + dados("CM de Anadia", 3771404, 0, 3771404)
             + " [only groundwater intakes; buys and imports no water].",
    source_name=ERSAR_NAME, source_url=ERSAR + "CM%20Anadia2024AAb.pdf",
    notes="Intake counts include intakes not used that year (ERSAR guide).")
# Carvoeiro regional system: wells and boreholes in the Vouga alluvium (bank filtration), bulk supplier of ADRA
CARVOEIRO = (f'APRH 1998 ({APRH}): the Sistema Regional do Carvoeiro supplies "6 Concelhos do Baixo Vouga: Águeda, '
             'Albergaria-a-Velha, Aveiro, Estarreja, Ilhavo e Murtosa"; its intakes are "dois poços e três furos nos '
             'aluviões do rio Vouga". ' + ersar("Águas do Douro e Paiva, S.A. e Águas do Vouga, S.A.", "NA", 58, 12)
             + " [ADRA]. " + dados("Águas da Região de Aveiro (ADRA)", 22298078, 17961790, 4336288)
             + " ERSAR base data 2023, Águas do Vouga: treated water exported (dAA067a) 14,954,614 m3 [about 83% of "
               "ADRA's purchases, two thirds of the water it distributes].")
for uid in ["PT-0101", "PT-0102", "PT-0105", "PT-0108", "PT-0110", "PT-0112"]:
    extra = (f' Estarreja municipal water plan diagnosis (2006, {ESTARREJA}): "A água do sistema de abastecimento de '
             'Estarreja tem origem, na sua totalidade, no Sistema Regional do Carvoeiro (SRC)."') if uid == "PT-0108" else ""
    R[uid] = dict(found_category="Bank filtration", confidence="low", year="2023", status="found",
                  water_body="Rio Vouga (alluvial wells at Carvoeiro)", evidence=CARVOEIRO + extra,
                  source_name="APRH congress paper 1998; ERSAR 2024 sheet and 2023 base data (ADRA, Águas do Vouga)",
                  source_url=APRH,
                  notes=f"ADRA sheet: {ERSAR}AdRAveiro2024AAb.pdf . Utility-level: ADRA serves 10 concelhos; about two "
                        "thirds of its water is Carvoeiro water (wells and boreholes in the Vouga alluvium, river-fed), "
                        "the rest AdDP (Douro) and 58 own wells / 12 surface intakes; split per concelho not given.")

CHECK = {
    "PT-0115": ("AdRAveiro2024AAb.pdf", "ADRA concelho (Ovar), not in the Carvoeiro system; ADRA mixes AdDP, Carvoeiro "
                "and own intakes, no split per concelho. AdDP lists Ovar as a user."),
    "PT-0114": ("AdRAveiro2024AAb.pdf", "ADRA concelho (Oliveira do Bairro), not in the Carvoeiro system; no split per concelho."),
    "PT-0118": ("AdRAveiro2024AAb.pdf", "ADRA concelho (Vagos), not in the Carvoeiro system; no split per concelho."),
    "PT-0117": ("AdRAveiro2024AAb.pdf", "ADRA concelho (Sever do Vouga); its 2006 water plan says supply was 'predominantemente "
                "subterrânea' from small local intakes, before ADRA; current split not given."),
    "PT-0111": ("CM%20Mealhada2024AAb.pdf", "72% bought from Águas do Centro Litoral (ERSAR 2023), 10 own wells; AdCL's "
                "source for Mealhada not found."),
    "PT-0119": ("CM%20VCambra2024AAb.pdf", "94% own abstraction (ERSAR 2023) from 6 wells and 2 surface intakes; shares "
                "not given."),
    "PT-0104": ("", "Arouca: no ERSAR 2024 sheet found; AdDP lists Arouca as a user; municipal intakes not checked."),
}
for uid, (f, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024" if f else "", status="needs check" if f else
                  "no source found", water_body="", evidence="ERSAR 2024 sheet of the retail utility." if f else "",
                  source_name=ERSAR_NAME if f else "", source_url=ERSAR + f if f else "", notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-01")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("01")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

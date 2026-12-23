"""Write PT_D08/units_result.csv (Faro district, 16 concelhos) and PT_D08/municipalities.csv."""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
ADA_URL = "https://www.aguasdoalgarve.pt/sites/aguasdoalgarve.pt/files/publicacoes/rc_2024_ada_final.pdf"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
ADA = ('Águas do Algarve, Relatório e Contas 2024, p.48: "foram captados nas diversas origens de água do SMAASA, cerca '
       'de 69,8 hm3 de água, com recurso a origens superficiais (59,5 hm3) e origens de água subterrâneas (10,3hm3)" '
       '[85% of the bulk water came from reservoirs (Odelouca, Odeleite-Beliche, Funcho, Bravura)].')


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


R = {}  # unit_id -> filled columns
FOUND = {  # unit_id: (entity, sheet, imports, note on imports)
    "PT-0805": ("Fagar (Faro)", "Fagar2024AAb.pdf", "CM de Loulé",
                "Also imports from CM de Loulé (itself a bulk user of Águas do Algarve with 34 own wells); share not given."),
    "PT-0807": ("CM de Lagos", "CM%20Lagos2024AAb.pdf", "NA", ""),
    "PT-0810": ("Ambiolhão (Olhão)", "Ambiolh%C3%A3o2024AAb.pdf", "NA", ""),
    "PT-0813": ("CM de Silves", "CM%20Silves2024AAb.pdf", "CM de Albufeira",
                "Also imports from CM de Albufeira (bulk user of Águas do Algarve with 12 own wells); share not given."),
    "PT-0816": ("Águas de Vila Real de Santo António", "AdVRSAntonio2024AAb.pdf", "NA", ""),
}
for uid, (who, f, imp, extra) in FOUND.items():
    R[uid] = dict(
        found_category="Surface water", confidence="low", year="2024", status="found", water_body="",
        evidence=ersar("Águas do Algarve, S.A.", imp, 0, 0) + f" [{who} has no own intakes]. " + ADA,
        source_name=ERSAR_NAME, source_url=ERSAR + f,
        notes="Utility-level: all water bought from Águas do Algarve, whose 2024 intake was 85% surface "
              f"(Relatório e Contas 2024, p.47-48: {ADA_URL} ). Which reservoir feeds this concelho is not stated. "
              + extra)

CHECK = {
    "PT-0801": ("CM de Albufeira", "CM%20Albufeira2024AAb.pdf", "NA", 12),
    "PT-0802": ("CM de Alcoutim", "CM%20Alcoutim2024AAb.pdf", "NA", 28),
    "PT-0803": ("CM de Aljezur", "CM%20Aljezur2024AAb.pdf", "NA", 4),
    "PT-0804": ("CM de Castro Marim", "CM%20CMarim2024AAb.pdf", "NA", 4),
    "PT-0806": ("CM de Lagoa", "CM%20Lagoa2024AAb.pdf", "NA", 5),
    "PT-0808": ("CM de Loulé", "CM%20Loul%C3%A92024AAb.pdf", "CM de Albufeira CM de São Brás de Alportel CM de Silves", 34),
    "PT-0809": ("CM de Monchique", "CM%20Monchique2024AAb.pdf", "NA", 39),
    "PT-0811": ("EMARP (Portimão)", "Emarp2024AAb.pdf", "NA", 4),
    "PT-0812": ("CM de São Brás de Alportel", "CM%20SBAlportel2024AAb.pdf", "NA", 1),
    "PT-0814": ("Taviraverde (Tavira)", "Taviraverde2024AAb.pdf", "Águas de Vila Real de Santo António", 14),
    "PT-0815": ("CM de Vila do Bispo", "CM%20VBispo2024AAb.pdf", "NA", 5),
}
for uid, (who, f, imp, sub) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence=ersar("Águas do Algarve, S.A.", imp, sub, 0) + ".", source_name=ERSAR_NAME,
                  source_url=ERSAR + f,
                  notes=f"{who}: {sub} own groundwater intakes plus Águas do Algarve bulk water (85% surface in 2024); "
                        "shares not given." + (" Loulé is also served by Inframoura, Infralobo and Infraquinta "
                                               "(0 own intakes, Águas do Algarve)." if uid == "PT-0808" else ""))

# Second pass (2026-12-22): ERSAR base data 2023 per utility ("dados de base", sheet Dados_2023) gives water entering
# the system (dAA048b) and treated water imported (dAA049b). Where the import share times AdA's lowest surface share
# of 2020-2024 (83%) is above 50%, the concelho is typed Surface water (low).
DADOS_URL = ("https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/dados_indicadores/"
             "Relatorio_Indicadores_Dados_2023.xlsx")
DADOS_NAME = "ERSAR, dados de base 2023 (Relatorio_Indicadores_Dados_2023.xlsx) and Águas do Algarve, Relatório e Contas 2024"
SHARE = {  # unit_id: (ERSAR entity name, Água entrada no sistema, Água tratada importada) in m3, 2023
    "PT-0801": ("CM de Albufeira", 12677207, 12653289),
    "PT-0802": ("CM de Alcoutim", 313865, 272299),
    "PT-0803": ("CM de Aljezur", 1063255, 1063255),
    "PT-0804": ("CM de Castro Marim", 1493617, 1489489),
    "PT-0806": ("CM de Lagoa", 6535600, 6292560),
    "PT-0808": ("CM de Loulé", 8092653, 7294430),
    "PT-0811": ("EMAR de Portimão", 7496402, 7496402),
    "PT-0812": ("CM de São Brás de Alportel", 1498255, 1491435),
    "PT-0814": ("Taviraverde", 2660847, 2640606),
}
for uid, (who, entra, imp) in SHARE.items():
    share = imp / entra
    assert share * 0.83 > 0.5, uid
    R[uid].update(
        found_category="Surface water", confidence="low", status="found", year="2023", source_name=DADOS_NAME,
        source_url=DADOS_URL,
        evidence=(f'ERSAR base data 2023, entity "{who}": "Água entrada no sistema" {entra} m3/ano, "Água tratada '
                  f'importada" {imp} m3/ano [{share:.0%} of the water is bought from Águas do Algarve]. ' + ADA),
        notes=(f"Utility-level: {share:.0%} of the water entering the system in 2023 was bought from Águas do Algarve, "
               f"whose intake was 85% surface in 2024 (83-95% in 2020-2024; {ADA_URL} ); so at least "
               f"{share * 0.83:.0%} of the supply is surface water. " + R[uid]["notes"]))

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-08")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("08")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;", f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%}",
      "of population;", len(m), "LAU rows")

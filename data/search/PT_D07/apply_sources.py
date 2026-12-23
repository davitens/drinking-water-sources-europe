"""Write PT_D07/units_result.csv (Évora district, 14 concelhos) and PT_D07/municipalities.csv."""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
AGDA_URL = "https://www.agda.pt/images/Relat%C3%B3rios/AgdA_RC_2025.pdf"
AGDA_NAME = "Águas Públicas do Alentejo (AgdA), Relatório e Contas 2025"
PUE_URL = "https://www.cm-evora.pt/wp-content/uploads/2025/02/Relatorio-7_Infraestruturas.pdf"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


def agda(mun, sub):
    return (f'AgdA R&C 2025, p.52, table "N.º captações do SPPIAAlentejo": "{mun} 0 {sub} {sub}" '
            f"[AgdA's intakes for {mun}: 0 surface, {sub} groundwater].")


R = {}
R["PT-0705"] = dict(  # Évora
    found_category="Surface water", confidence="medium", year="2025", status="found", water_body="Albufeira do Monte Novo",
    evidence='Plano de Urbanização de Évora, Infraestruturas, p.4: "O abastecimento de água à cidade de Évora é efetuado '
             'a partir de uma origem de água, albufeira do Monte Novo, cujo volume captado é tratado na estação de '
             'tratamento de água do Monte Novo" [the city is supplied from one source, the Monte Novo reservoir].',
    source_name="Câmara Municipal de Évora, Plano de Urbanização de Évora, Relatório 7 Infraestruturas",
    source_url=PUE_URL,
    notes="The city's parishes (Bacelo e Senhora da Saúde, Malagueira e Horta das Figueiras, Évora centro, Canaviais) "
          "hold about 80% of the concelho's population. p.11: scattered rural areas use wells. ERSAR 2024 sheet "
          "(CM%20%C3%89vora2024AAb.pdf): bulk user of Águas do Vale do Tejo (operates ETA Monte Novo), 3 own wells.")
for uid, who, f, sub in [("PT-0707", "CM de Mora", "CM%20Mora2024AAb.pdf", 6),
                         ("PT-0714", "CM de Vila Viçosa", "CM%20VVi%C3%A7osa2024AAb.pdf", 8)]:
    R[uid] = dict(found_category="Groundwater", confidence="medium", year="2024", status="found", water_body="",
                  evidence=ersar("NA", "NA", sub, 0) + f" [{who}: only groundwater intakes, buys and imports no water].",
                  source_name=ERSAR_NAME, source_url=ERSAR + f,
                  notes="Intake counts include intakes not used that year (ERSAR guide).")
for uid, mun, f, own in [("PT-0712", "Vendas Novas", "CM%20VNovas2024AAb.pdf", 0),
                         ("PT-0706", "Montemor-o-Novo", "CM%20MNovo2024AAb.pdf", 51)]:
    sub = {"Vendas Novas": 12, "Montemor-o-Novo": 30}[mun]
    R[uid] = dict(found_category="Groundwater", confidence="medium", year="2025", status="found", water_body="",
                  evidence=agda(mun, sub) + " " + ersar("Águas Públicas do Alentejo, S.A.", "NA", own, 0)
                           + " [the municipal utility has no surface intake and buys only from AgdA].",
                  source_name=AGDA_NAME, source_url=AGDA_URL,
                  notes=f"All intakes serving {mun}, municipal and AgdA, are groundwater; its AgdA system (Bica Fria / Minutos: "
                        "Arraiolos, Montemor-o-Novo, Vendas Novas) has no surface intake. ERSAR sheet: {ERSAR}{f} . "
                        "AgdA notes about 110 of its wells are low-yield reserve wells.")

CHECK = {
    "PT-0701": ("CM%20Alandroal2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 5, 0,
                "5 own wells plus Águas do Vale do Tejo bulk water; AdVT plant and shares not given."),
    "PT-0702": ("CM%20Arraiolos2024AAb.pdf", "Águas Públicas do Alentejo, S.A.", "NA", 12, 1,
                "1 own surface intake, 12 own wells, AgdA water (21 AgdA wells, AgdA R&C 2025 p.52); shares not given."),
    "PT-0713": ("CM%20VAlentejo2024AAb.pdf", "Águas Públicas do Alentejo, S.A.", "NA", 0, 0,
                "All water from AgdA. AgdA R&C 2025 p.52 lists 2 groundwater AgdA intakes in Viana, but Viana is in "
                "AgdA's Alvito system, which also has a surface intake (listed under Cuba); share not given."),
    "PT-0703": ("CM%20Borba2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 0, 0,
                "All water from Águas do Vale do Tejo; which plant supplies Borba not found."),
    "PT-0704": ("CM%20Estremoz2024AAb.pdf", "NA", "NR", "NR", "NR", "ERSAR sheet does not report intakes (NR)."),
    "PT-0708": ("CM%20Mour%C3%A3o2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 0, 0,
                "All water from Águas do Vale do Tejo; which plant supplies Mourão not confirmed (a 2008 plan tied "
                "Mourão to Monte Novo/Alqueva)."),
    "PT-0709": ("CM%20Portel2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 0, 0,
                "All water from Águas do Vale do Tejo; which plant supplies Portel not found."),
    "PT-0710": ("CM%20Redondo2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 0, 0,
                "All water from Águas do Vale do Tejo; which plant supplies Redondo not found."),
    "PT-0711": ("CM%20RMonsaraz2024AAb.pdf", "Águas do Vale do Tejo, S.A.", "NA", 3, 0,
                "3 own wells plus Águas do Vale do Tejo bulk water; shares not given."),
}
for uid, (f, alta, imp, sub, sup, note) in CHECK.items():
    R[uid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence=ersar(alta, imp, sub, sup) + ".", source_name=ERSAR_NAME, source_url=ERSAR + f, notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-07")].drop_duplicates("unit_id")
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
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("07")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
found = out[out.status == "found"]
print(len(out), "units;", len(found), "found;",
      f"{found.population.astype(int).sum() / out.population.astype(int).sum():.0%} of population")

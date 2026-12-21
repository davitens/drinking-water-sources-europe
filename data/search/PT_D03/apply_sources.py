"""Write PT_D03/units_result.csv (Braga district, 14 concelhos) and PT_D03/municipalities.csv."""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
SEARCH = HERE.parent
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
ERSAR_NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def ersar(alta, imp, sub, sup):
    return (f'ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta {alta} Entidades gestoras das quais importa água '
            f'{imp}"; "Captações de água subterrânea (n.º) {sub} Captações de água superficial (n.º) {sup}"')


R = {}  # lau_id -> dict of filled columns
R["PT-0303"] = dict(  # Braga
    found_category="Surface water", confidence="medium", year="2024", status="found", water_body="Cávado",
    evidence=ersar("NA", "NA", 0, 1) + " [AGERE has one surface intake, no wells, buys and imports no water]. "
             'Braga presentation (2019), p.5: "Captação Cávado".',
    source_name=ERSAR_NAME + ": AGERE", source_url=ERSAR + "Agere2024AAb.pdf",
    notes="All supply from AGERE's own single surface intake. River named in the AGERE/Braga presentation "
          "https://ambiente.cascais.pt/sites/default/files/anexos/7_painel_2_boaspraticasnac_braga_ruimorais.pdf .")
R["PT-0302"] = dict(  # Barcelos
    found_category="Surface water", confidence="medium", year="2026", status="found", water_body="Cávado",
    evidence='Operator page: "A água distribuída provém, na sua quase totalidade, da Estação de Tratamento de Água de '
             'Areias de Vilar, gerida pela Águas do Norte." [almost all water comes from the Areias de Vilar plant]. '
             'Esposende Ambiente: water "proveniente do Rio Cávado, captada e tratada em Areias de Vilar".',
    source_name="Águas de Barcelos, atividade", source_url="https://aguasdebarcelos.pt/atividade/",
    notes="ERSAR 2024 sheet (AdBarcelos2024AAb.pdf): bulk user of Águas do Norte; 2 own groundwater intakes, 0 surface. "
          "Areias de Vilar intake on the Cávado: https://esposendeambiente.pt/informacao/rede-de-abastecimento-de-agua/ .")
R["PT-0306"] = dict(  # Esposende
    found_category="Surface water", confidence="medium", year="2026", status="found", water_body="Cávado",
    evidence='Operator page: "A Esposende Ambiente assegura o abastecimento de água proveniente do Rio Cávado, captada e '
             'tratada em Areias de Vilar pela Águas do Norte." ' + ersar("Águas do Norte, S.A.", "NA", 0, 0)
             + " [no own intakes].",
    source_name="Esposende Ambiente, rede de abastecimento de água",
    source_url="https://esposendeambiente.pt/informacao/rede-de-abastecimento-de-agua/",
    notes="All water bought from Águas do Norte (Areias de Vilar). ERSAR sheet: " + ERSAR + "Eamb2024AAb.pdf .")
R["PT-0304"] = dict(  # Cabeceiras de Basto
    found_category="Groundwater", confidence="medium", year="2024", status="found", water_body="",
    evidence=ersar("NA", "NA", 94, 0) + " [94 groundwater intakes, no surface intake, buys and imports no water].",
    source_name=ERSAR_NAME + ": CM de Cabeceiras de Basto", source_url=ERSAR + "CM%20CabBasto2024AAb.pdf",
    notes="Intake counts include intakes not used that year (ERSAR guide). Only groundwater intakes, so all supply "
          "is groundwater.")
R["PT-0312"] = dict(  # Vila Nova de Famalicão
    found_category="Surface water", confidence="low", year="2024", status="found", water_body="Cávado",
    evidence=ersar("Águas do Norte, S.A.", "Indaqua Santo Tirso/Trofa", 0, 0) + " [no own intakes]. Águas do Cávado "
             '(1998) on Areias de Vilar: the system "dele participam os municípios de Barcelos, Esposende, Famalicão"; '
             '"A tomada de água (EE01) é superficial, directamente no rio Cávado".',
    source_name=ERSAR_NAME + ": CM de Vila Nova de Famalicão", source_url=ERSAR + "CM%20VNFamalic%C3%A3o2024AAb.pdf",
    notes="Utility-level: Águas do Norte bulk supply (Famalicão is a current user per the Águas do Norte Relatório e "
          "Contas 2025, p.20). Subsystem from a 1998 paper: https://www.aprh.pt/congressoagua98/files/com/119.pdf . "
          "Part bought from Indaqua Santo Tirso/Trofa, origin not given.")

CHECK = {
    "PT-0308": ("Vimágua", "Vim%C3%A1gua2024AAb.pdf", "NA", "NA", 32, 2,
                "Guimarães: Vimágua has 2 surface and 32 groundwater intakes; no shares given."),
    "PT-0314": ("Vimágua", "Vim%C3%A1gua2024AAb.pdf", "NA", "NA", 32, 2,
                "Vizela: Vimágua has 2 surface and 32 groundwater intakes; no shares given."),
    "PT-0307": ("Águas de Fafe", "AdFafe2024AAb.pdf", "Águas do Norte, S.A.", "NA", 0, 0,
                "All water bought from Águas do Norte; which of its plants supplies Fafe not found."),
    "PT-0313": ("CM de Vila Verde", "CM%20VVerde2024AAb.pdf", "NA", "NA", 37, 1,
                "1 surface intake and treatment plant on the Homem plus 37 groundwater intakes; no shares given."),
    "PT-0309": ("CM de Póvoa de Lanhoso", "CM%20PLanhoso2024AAb.pdf", "Águas do Norte, S.A.", "AGERE", 1, 0,
                "Buys from Águas do Norte and AGERE, 1 own well; shares not given."),
    "PT-0301": ("CM de Amares", "CM%20Amares2024AAb.pdf", "NA", "NA", 67, 1,
                "1 surface and 67 groundwater intakes; no shares given."),
    "PT-0311": ("CM de Vieira do Minho", "CM%20VMinho2024AAb.pdf", "Águas do Norte, S.A.", "NA", 11, 0,
                "11 own wells plus Águas do Norte bulk water; shares not given."),
    "PT-0310": ("CM de Terras de Bouro", "CM%20TBouro2024AAb.pdf", "NA", "NA", 128, 3,
                "3 surface and 128 groundwater intakes; no shares given."),
    "PT-0305": ("Águas do Norte (PEM)", "AdNorte%20(PEM)2024AAb.pdf", "Águas do Norte, S.A. e Águas do Douro e Paiva, "
                "S.A", "NA", 136, 1, "Celorico de Basto: retail by Águas do Norte (PEM, 8 municipalities); 136 "
                "groundwater and 1 surface intake plus bulk water; no shares given."),
}
for lid, (who, f, alta, imp, sub, sup, note) in CHECK.items():
    R[lid] = dict(found_category="", confidence="", year="2024", status="needs check", water_body="",
                  evidence=ersar(alta, imp, sub, sup) + ".", source_name=f"{ERSAR_NAME}: {who}",
                  source_url=ERSAR + f, notes=note)

u = pd.read_csv(SEARCH / "units" / "PT.csv", dtype=str)
u = u[u.unit_id.str.startswith("PT-03")].drop_duplicates("unit_id")
out = pd.DataFrame({"country": "PT", "lau_id": u.unit_id, "municipality": u.unit_name, "population": u.unit_pop})
for c in COLS[4:]:
    out[c] = ""
for lid, vals in R.items():
    for k, v in vals.items():
        out.loc[out.lau_id == lid, k] = v
out["source_name"] = out.source_name.str.replace(r"^(ERSAR.*?\)): .*$", r"\1", regex=True)  # entity is in the URL
missing = set(out.lau_id) - set(R)
assert not missing, missing
out[COLS].to_csv(HERE / "units_result.csv", index=False)

lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
m = lau[(lau.CNTR_CODE == "PT") & lau.LAU_ID.str.startswith("03")]
pd.DataFrame({"country": "PT", "lau_id": m.LAU_ID, "municipality": m.LAU_NAME, "population": m.POP_2021}).to_csv(
    HERE / "municipalities.csv", index=False)
print(len(out), "units;", (out.status == "found").sum(), "found;", len(m), "LAU rows available")

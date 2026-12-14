"""Re-type the Porto concelhos from AdDP's Relatório e Contas 2024 (pp. 51-52) and Marco's zone populations."""
import pandas as pd
from pathlib import Path

P = Path(__file__).parent / "units_result.csv"
d = pd.read_csv(P, dtype=str).fillna("")
for c in ["water_body", "water_body_lat", "water_body_lon"]:
    if c not in d.columns:
        d[c] = ""

NAME = "Águas do Douro e Paiva (AdDP), Relatório e Contas 2024"
URL = "https://www.addp.pt/content/uploads/2025/04/AdDP-RC-2024-1.pdf"
LEVER = ('AdDP R&C 2024 p.51: the Lever {sub} subsystem supplies {who}; "A principal origem de água deste subsistema é o '
         'rio Douro" [the main source is the Douro river]; the Lever intakes gave about 85% of all water captured in 2024.')
SOUSA = ('AdDP R&C 2024 p.52: the Vale do Sousa system supplies {who}; "As origens de água deste subsistema incluem os rios '
         'Ferro e Vizela [...], o rio Paiva [...], o rio Ferreira [...] e o rio Douro" [all origins are rivers].')

rows = {}
for lid, who in [("PT-1312", "Porto"), ("PT-1308", "Matosinhos"), ("PT-1306", "Maia"), ("PT-1304", "Gondomar")]:
    rows[lid] = (LEVER.format(sub="Norte", who=who), "Douro", "Lever Norte; includes sub-alluvial wells beside the Douro at Lever")
rows["PT-1317"] = (LEVER.format(sub="Sul", who="Vila Nova de Gaia"), "Douro",
                   "Lever; includes sub-alluvial wells beside the Douro at Lever")
for lid, who in [("PT-1311", "Penafiel"), ("PT-1303", "Felgueiras"), ("PT-1309", "Paços de Ferreira"),
                 ("PT-1301", "Amarante"), ("PT-1305", "Lousada")]:
    rows[lid] = (SOUSA.format(who=who), "Douro; Paiva; Ferro; Vizela; Ferreira", "Vale do Sousa system")
rows["PT-1310"] = (LEVER.format(sub="Norte", who="part of Paredes") + " p.52: the rest of Paredes is on the Vale do Sousa "
                   "system, whose origins are all rivers.", "Douro; Paiva; Ferro; Vizela; Ferreira",
                   "Paredes is split between Lever Norte and Vale do Sousa; both river-fed")
rows["PT-1302"] = ('AdDP R&C 2024 p.52: "O sistema do Baixo Tâmega é responsável pelo abastecimento ao município de Baião, '
                   'com origem de água no rio Ovil" [Baião is supplied from the Ovil river].', "Ovil", "Baixo Tâmega system")

for lid, (ev, wb, note) in rows.items():
    d.loc[d.lau_id == lid, ["found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
                            "notes", "water_body"]] = ["Surface water", "low", ev, NAME, URL, "2024", "found",
                            f"Utility-level: AdDP bulk supply. {note}.", wb]

d.loc[d.lau_id == "PT-1307", ["found_category", "confidence", "evidence", "notes", "water_body"]] = [
    "Surface water", "medium",
    'Operator page: the Tâmega zone ("A captação é realizada na Albufeira do Torrão") serves 24147 inhabitants; the other '
    '13 zones (12 groundwater, 1 bought from Águas do Norte) serve 5190.',
    "Share computed from the page's zone populations: 24147 of 29337 (82%) from the Torrão reservoir.",
    "Albufeira do Torrão (Tâmega)"]
d.loc[d.lau_id == "PT-1315", "water_body"] = "Douro"
d.to_csv(P, index=False)

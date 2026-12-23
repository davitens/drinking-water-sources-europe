"""Vila do Conde and Póvoa de Varzim: no own intakes, all water from Águas do Norte (ERSAR 2024); Areias de Vilar system."""
import pandas as pd
from pathlib import Path

P = Path(__file__).parent / "units_result.csv"
d = pd.read_csv(P, dtype=str).fillna("")
ERSAR = "https://ersarwebsitedocsstorage.blob.core.windows.net/documents/docs/pequisa-por-entidade/"
NAME = "ERSAR, avaliação da qualidade do serviço 2024 (ficha da entidade gestora)"
PAPER = ('Águas do Cávado (1998) on Areias de Vilar: the system "dele participam os municípios de Barcelos, Esposende, '
         'Famalicão, S.to Tirso, Vila do Conde, Póvoa do Varzim e Maia (Norte)"; "A tomada de água (EE01) é superficial, '
         'directamente no rio Cávado".')
EV = ('ERSAR 2024 sheet: "Utilizador do(s) sistema(s) em alta Águas do Norte, S.A. Entidades gestoras das quais importa '
      'água NA"; "Captações de água subterrânea (n.º) 0 Captações de água superficial (n.º) 0" [no own intakes]. ')
NOTE = ("Utility-level: Águas do Norte bulk supply (current user per Águas do Norte Relatório e Contas 2025, p.20). "
        "Subsystem from a 1998 paper: https://www.aprh.pt/congressoagua98/files/com/119.pdf .")
for lid, f, extra in [("PT-1316", "Ind.%20VConde2024AAb.pdf",
                       ' INDAQUA Vila do Conde: "A água fornecida é captada e tratada pela empresa Águas do Norte S.A."'),
                      ("PT-1313", "CM%20PVarzim2024AAb.pdf", "")]:
    d.loc[d.lau_id == lid, ["found_category", "confidence", "evidence", "source_name", "source_url", "year", "status",
                            "notes", "water_body"]] = [
        "Surface water", "low", EV + PAPER + extra, NAME, ERSAR + f, "2024", "found", NOTE, "Cávado"]
d.to_csv(P, index=False)
print(d.status.value_counts().to_dict())

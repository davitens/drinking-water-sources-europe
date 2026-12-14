#!/usr/bin/env python3
"""Read the canton's list of active water distributors per commune.

    python data/search/CH_VD/parse_fournisseurs.py

Source: "Tableau des distributeurs actifs par districts et communes (état juin 2022)", Office de la consommation
(OFCO) / État de Vaud, published on
https://www.vd.ch/environnement/eaux/eau-potable/organisation-de-la-distribution-deau-dans-le-canton-de-vaud
file http://vd.ch/fileadmin/user_upload/organisation/dse/scav/sire/Fournisseur_par_Commune.xlsx

The sheet lists every water distributor (commune, intercommunal association, local supplier) with its status and
the communes it is a member for / that granted it a concession. It says WHO supplies each commune, not where the
water comes from; it is used here only to know which utility's own statement may be applied to which commune
(BRIEF.md: a utility statement applies to a municipality only if the utility serves it).

The downloaded XLSX is not committed (git-ignored). Set FOURNISSEURS to a local copy.
"""
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/tmp/opencode/chvd/fournisseurs.xlsx")
OUT = HERE / "commune_distributors.csv"


def commune_names(text):
    if not isinstance(text, str):
        return []
    names = re.findall(r"Commune(?:s)? d[eu']\s*([^,\n]+)", text)
    return [n.strip() for n in names]


def main():
    d = pd.read_excel(RAW, header=None).iloc[2:, :8]
    d.columns = ["dist", "type", "statut", "ofs", "membre_de", "pour_membre", "concession_par", "en_faveur_de"]
    d = d[d["dist"].notna()]
    rows = []
    # communes that granted their concession to another distributor
    for _, r in d.iterrows():
        if r["type"] in ("Concession", "Organisme intercommunal", "Commune & Collaboration intercommunale") \
                and isinstance(r["concession_par"], str):
            for c in commune_names(r["concession_par"]):
                rows.append({"commune": c, "distributor": r["dist"], "status": r["statut"],
                             "relation": "concession granted to this distributor"})
    # members of an association / intercommunal body
    for _, r in d.iterrows():
        for c in commune_names(r["pour_membre"]):
            rows.append({"commune": c, "distributor": r["dist"], "status": r["statut"],
                         "relation": "member commune of this distributor"})
    out = pd.DataFrame(rows).drop_duplicates()
    out.to_csv(OUT, index=False)
    print(f"{len(out)} commune-distributor links | {out['commune'].nunique()} communes | "
          f"{out['distributor'].nunique()} distributors")
    print(out.groupby("distributor").size().sort_values(ascending=False).head(15).to_string())


if __name__ == "__main__":
    main()

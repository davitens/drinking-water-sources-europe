"""Norway, municipality by municipality, from Statistics Norway (SSB) KOSTRA table 11786.

    python scripts/build_no.py

For each municipality SSB gives the residents on municipal waterworks and how many of them get groundwater or
disinfected surface water as the main source (reported by the municipalities to the waterworks register). The year is
2023, the last year on the 2020 municipality codes that GISCO LAU 2021 uses. A municipality takes the kind that serves
more than half of its residents on municipal supply, and "Mixed" otherwise. Residents on private wells are not counted.

Output: data/places_no_communes.csv
"""
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "no_ssb" / "11786_2023.csv"
API = "https://data.ssb.no/api/v0/no/table/11786"
URL = "https://www.ssb.no/statbank/table/11786/"
CODES = {"KOSVREGAntperson0000": "connected", "KOSVREGoverflate0000": "surface", "KOSVREGgrunnvann0000": "ground"}


def download():
    q = {"query": [{"code": "ContentsCode", "selection": {"filter": "item", "values": list(CODES)}},
                   {"code": "Tid", "selection": {"filter": "item", "values": ["2023"]}}],
         "response": {"format": "csv3"}}
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_bytes(requests.post(API, json=q, timeout=120).content)


def main():
    if not RAW.exists():
        download()
    d = pd.read_csv(RAW, dtype=str)
    d.columns = ["kommune", "year", "var", "value"]
    d["value"] = pd.to_numeric(d["value"], errors="coerce")        # "." and ".." are missing
    w = d.pivot_table(index="kommune", columns="var", values="value", aggfunc="first").rename(columns=CODES)
    w = w[w["connected"] > 0].fillna(0)
    rows = []
    for k, r in w.iterrows():
        share_g, share_s = r["ground"] / r["connected"], r["surface"] / r["connected"]
        cat = "Groundwater" if share_g > 0.5 else "Surface water" if share_s > 0.5 else "Mixed"
        rows.append({"country": "NO", "lau_id": k, "category": cat,
                     "evidence": f"Residents on municipal supply {int(r['connected'])}: groundwater {int(r['ground'])}, "
                                 f"surface water {int(r['surface'])} (main source)",
                     "year": 2023, "basis": "SSB KOSTRA 11786, residents by main source of their waterworks",
                     "source_url": URL})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "places_no_communes.csv", index=False)
    print("municipalities:", len(out))
    print(out["category"].value_counts().to_string())


if __name__ == "__main__":
    main()

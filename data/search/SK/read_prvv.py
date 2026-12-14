"""Read the annexes of the national public water-supply plan 2021-2027 (MŽP SR, PRVV) into tables.

    python3 data/search/SK/read_prvv.py RAWDIR

RAWDIR/prvv holds the annexes from https://www.minzp.sk/files/prvvavk_final_8_3_2021_1.zip (not committed):
p1.xlsx (Príloha 1: every obec with district, population, people supplied, public supply yes/no, owner, operator) and
p6.xls (Príloha 6: water sources used for drinking water, per water company and supply system: kind, permitted l/s).
Writes RAWDIR/sk_obce.csv and RAWDIR/sk_sources.csv.
"""
import re, sys, pathlib
import pandas as pd

raw = pathlib.Path(sys.argv[1])

# Príloha 6: sources. Kind codes: pr. spring, st. well, vrt borehole -> groundwater; PO surface intake, VN reservoir,
# presaky (seepage into a mine adit) -> surface. Anything else stays unknown.
def kind(code):
    c = str(code).lower()
    if re.search(r"\bvn\b|\bpo\b", c):
        return "Surface water"
    if re.search(r"\bpr\b|\bpr\.|\bst\b|\bst\.|\bvrt|\bvr\b|\bpresak", c):
        return "Groundwater" if "presak" not in c else "Surface water"
    return ""

rows = []
for sheet, df in pd.read_excel(raw / "prvv" / "p6.xls", sheet_name=None, header=None).items():
    company, system = str(df.iloc[0, 0]).strip(), None
    for i in range(3, len(df)):
        if pd.notna(df.iloc[i, 0]) and str(df.iloc[i, 0]).strip():
            system = re.sub(r"\s+", " ", str(df.iloc[i, 0])).strip()
        src = re.sub(r"\s+", " ", str(df.iloc[i, 2])).strip()
        if src in ("nan", "") and pd.isna(df.iloc[i, 6]):
            continue
        rows.append({"sheet": sheet.strip(), "company": company, "system": system, "source": src,
                     "code": re.sub(r"\s+", " ", str(df.iloc[i, 3])).strip(),
                     "kind": kind(df.iloc[i, 3]) or ("Surface water" if re.match(r"(VN|ÚV)\s", src) and pd.isna(df.iloc[i, 3]) else ""),
                     "cadastre": df.iloc[i, 4], "district": df.iloc[i, 5], "permitted_ls": pd.to_numeric(df.iloc[i, 6], errors="coerce")})
pd.DataFrame(rows).to_csv(raw / "sk_sources.csv", index=False)

# Príloha 1: municipalities
p1 = pd.read_excel(raw / "prvv" / "p1.xlsx", header=None).iloc[1:]
p1.columns = ["n", "name", "pop", "supplied", "vv", "build", "owner", "operator"]
kraj = okres = None
out = []
for _, r in p1.iterrows():
    nm = str(r["name"]).strip()
    if pd.isna(r["pop"]):
        if nm.endswith("kraj"):
            kraj = nm
        elif nm.lower().startswith("okres"):
            okres = nm[6:].strip()
        continue
    if nm == "SR":
        continue
    out.append({"kraj": kraj, "okres": okres, "name": nm, "pop_2018": r["pop"], "supplied_2018": r["supplied"],
                "public_supply": str(r["vv"]).strip(), "owner": r["owner"], "operator": r["operator"]})
pd.DataFrame(out).to_csv(raw / "sk_obce.csv", index=False)
print(len(rows), "sources;", len(out), "municipalities")

"""Write data/search/ES_ES11.csv: Galicia municipalities left unresolved by the SINAC pass.

Source: Augas de Galicia, Plan Hidrolóxico de Galicia-Costa (ciclo 2021-2027):
- Anexo 3 (Usos e demandas), Apéndice 3.1 "Unidades de demanda urbana (UDU)": one row per concello with its INE code,
  its UDU and its "Fonte de abastecemento" (rivers, regos, encoros, transfers, groundwater bodies "MAS").
- Anexo 5 (Sistemas de explotación e balances): for some UDUs, "Superficial x% … Subterránea y%".
A municipality takes the kind with more than 50% where Anexo 5 gives the shares; otherwise the kind of its sources when
they are all of one kind (rivers, regos, encoros, lagoas and transfers that name a river are surface; MAS, wells and
springs are groundwater; a transfer between exploitation systems "Trasvase SEn" counts as neither). Concellos of the
Miño-Sil basin (most of Ourense and inland Lugo) are not in the Galicia-Costa tables and stay `needs check`: the
Miño-Sil plan gives the origin only per exploitation system.
Run from the repository root (needs pypdf): python data/search/ES_ES11/apply_sources.py   (downloads about 65 MB)
"""
import io
import difflib
import re
import unicodedata
import urllib.request
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).parent
SEARCH = HERE.parent
ROOT = SEARCH.parent.parent
PROV = ["15", "27", "32", "36"]
BASE = "https://augasdegalicia.xunta.gal/c/document_library/get_file?file_path=/portal-augas-de-galicia/plans/" \
       "planHidroloxicoGC/2021_2027/"
A3, A5 = BASE + "Anexo_03_Usos_DD_gal.pdf", BASE + "Anexo_05_SSEE_Bal_gal.pdf"
NAME = "Augas de Galicia, Plan Hidrolóxico de Galicia-Costa 2021-2027, Anexo 3 (Apéndice 3.1, UDU)"
NAME5 = "Augas de Galicia, Plan Hidrolóxico de Galicia-Costa 2021-2027, Anexo 5 (sistemas de explotación e balances)"
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
SURFACE = r"\bR[íi]o\b|\bRego\b|Encoro|Lagoa|Trasvase (?:del |do )?r[íi]o"
GROUND = r"\bMAS\b|[Pp]ozo|[Mm]anancial|[Ss]ondaxe"
WATER = r"((?:R[íi]o|Rego|Encoro)(?: d[aeo]s?)? (?:Santa )?(?!R[íi]o\b)[A-ZÁÉÍÓÚÑ][\wáéíóúñ-]*)"  # one-word names; the EDAR/ETAP names follow


def text(url):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=900).read()
    return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(raw)).pages)


# Apéndice 3.1: "Culleredo 15031 ES014UDU1107 11 RT 2,93 Río Barcés e Río Mero Bens Telva e Carral" (+ wrapped lines)
L = text(A3).split("\n")
start = next(i for i, x in enumerate(L) if "Fonte de abastecemento" in x) - 60
row = re.compile(r"^(.*?)\s*(\d{5}) (ES014UDU\d+) (\d+) ([A-Z]{2}) (\d+,\d+)\s*(.*)$")
udu, cur = {}, None
for x in L[start:]:
    if "Apéndice 3.2" in x or "APÉNDICE 3.2" in x:
        break
    m = row.match(x)
    if m:
        cur = m.group(2)
        udu[cur] = {"udu": m.group(3), "line": x.strip(), "fonte": m.group(7).strip()}
    elif cur and x.strip() and not x.startswith(("===", " PLAN", "Nome", " Apéndice")) and len(x.split()) > 3:
        udu[cur]["fonte"] += " " + x.strip()  # ponytail: wrapped name fragments (<= 3 words) are dropped, not parsed
# Anexo 5: "UDU0517 Pobra do Caramiñal 0,814 0,776 0,74 0,705 Superficial 92% 55-61-62 0 28 Subterránea 8% 110"
T5 = text(A5)
# Anexo 5 numbers its UDUs differently from Anexo 3, so match by name (cutoff 0.85 absorbs typos like "Mazaraicos")
def norm(s):
    s = re.sub(r"^(.*), (\w+)$", r"\2 \1", s.strip())  # "Grove, O" -> "O Grove"
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


share = {norm(m.group(1)): (float(m.group(2).replace(",", ".")), " ".join(m.group(0).split())) for m in re.finditer(
    r"^UDU\d{4}\s+(.+?)\*?\s+[\d,]+\s+[\d,]+\s+[\d,]+\s+[\d,]+\s+Superficial\s+([\d,]+)%.*$", T5, re.M)}

es = pd.read_csv(ROOT / "data" / "places_es_communes.csv", dtype={"lau_id": str})
todo = es.loc[es.category.isna() & es.lau_id.str[:2].isin(PROV), "lau_id"]
lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[(lau.CNTR_CODE == "ES") & lau.LAU_ID.isin(todo)]
out = lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                          "POP_2021": "population"}).copy()
out["population"] = out["population"].astype(float).astype(int)
for c in COLS[4:]:
    out[c] = ""
out[["status", "notes"]] = ["needs check", "Not in the Galicia-Costa UDU table (Miño-Sil basin; that plan gives the "
                                           "origin per exploitation system only). Unresolved in SINAC."]
for i, r in out.iterrows():
    u = udu.get(r.lau_id)
    if not u:
        continue
    out.loc[i, ["source_name", "source_url", "year"]] = [NAME, A3, "2021"]
    out.loc[i, "evidence"] = f'Apéndice 3.1 (Nome, INE, UDU, sistema, tipo, demanda 2019 hm³, fonte, EDAR, ETAP): "{u["line"]}"'
    sur, gro = bool(re.search(SURFACE, u["fonte"])), bool(re.search(GROUND, u["fonte"]))
    hit = difflib.get_close_matches(norm(r.municipality), share, n=1, cutoff=0.85)
    s = share[hit[0]] if hit else None
    kind, how = None, ""
    if s and s[0] != 50:
        kind = "Surface water" if s[0] > 50 else "Groundwater"
        how = f"Anexo 5 share: {s[0]:g}% surface"
        out.loc[i, "evidence"] += f'; Anexo 5: "{s[1]}"'
        out.loc[i, ["source_name", "source_url"]] = [NAME5, A5]
        how += f" (UDU sources from Anexo 3: {A3})"
    elif sur != gro:
        kind = "Surface water" if sur else "Groundwater"
        how = "all listed sources of one kind"
    if kind:
        out.loc[i, ["found_category", "confidence", "status"]] = [kind, "medium", "found"]
        out.loc[i, "notes"] = (f"region-wide: Galicia-Costa plan 2021-2027 UDU sources; {how}. Overrides the SINAC "
                               "intake counts.")
        if kind == "Surface water":
            out.loc[i, "water_body"] = "; ".join(dict.fromkeys(re.findall(WATER, u["fonte"])))
    else:
        out.loc[i, "notes"] = "Sources of both kinds (or none listed) and no share in Anexo 5."
out[COLS].sort_values("lau_id").to_csv(SEARCH / "ES_ES11.csv", index=False)
lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                    "POP_2021": "population"}).to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "municipalities;", len(f), "found;", f.population.sum(), "people;",
      f.found_category.value_counts().to_dict())

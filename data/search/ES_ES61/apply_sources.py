"""Write data/search/ES_ES61.csv: Andalucía municipalities left unresolved by the SINAC pass.

Sources, the Junta de Andalucía basin plans 2022-2027, Anejo VI "Asignación y reserva de recursos a usos":
- Cuencas Mediterráneas Andaluzas (CMA): one table per subsystem, "Balance del abastecimiento en situación actual en el
  subsistema ...", gives each urban demand unit (UDU, named after its municipality; code = INE code) its current supply
  in hm³ by origin: Total, Superficiales regulados, Superficiales fluyentes, Subterráneos, Regenerados, Desalados,
  Transferencias. Parsed from the PDF.
- Guadalete y Barbate (GB), "Balance del abastecimiento en situación actual": five UDUs read by hand (GB_ROWS); the
  script checks that each row's text is in the PDF.
A municipality takes a kind when it has more than 50% of the total volume (surface = regulados + fluyentes). Desalados
are seawater: the CMA plan's Anejo III lists them as "instalaciones de desalación de agua de mar", and the one brackish
plant (El Atabal) serves Málaga city, which is not in this file.
Run from the repository root (needs pypdf): python data/search/ES_ES61/apply_sources.py   (downloads about 30 MB)
"""
import io
import re
import urllib.request
from pathlib import Path

import pandas as pd
import pypdf

HERE = Path(__file__).parent
SEARCH = HERE.parent
ROOT = SEARCH.parent.parent
PROV = ["04", "11", "14", "18", "21", "23", "29", "41"]
CMA = ("https://www.juntadeandalucia.es/medioambiente/portal/documents/20151/107104154/PH-CMA-Anejo-VI.pdf/"
       "38962535-3ee4-3673-565f-451db74f991e")
CMA_NAME = "Junta de Andalucía, Plan Hidrológico DH Cuencas Mediterráneas Andaluzas 2022-2027, Anejo VI"
GB = "https://www.juntadeandalucia.es/sites/default/files/2021-12/GB6_Anejo_VI_y_Apendices.pdf"
GB_NAME = "Junta de Andalucía, Plan Hidrológico DH Guadalete y Barbate 2021-2027 (consulta pública), Anejo VI"
# lau_id: (UDU row as printed, kind, share, note); columns Total, Sup. regulados, Sup. fluyentes, Subterráneos
GB_ROWS = {
    "11007": ("Vejer-Barbate 3,37 3,22  0,15", "Surface water", 3.22 / 3.37, "UDU Vejer-Barbate"),
    "11035": ("Tarifa 3,15 1,92  1,23", "Surface water", 1.92 / 3.15, "UDU Tarifa, Almodóvar reservoir"),
    "11901": ("Benalup 0,63 0,63", "Surface water", 1.0, "UDU Benalup"),
    "11001": ("Gazules 0,50 0,50", "Surface water", 1.0, "UDU Alcalá de los Gazules"),
    "11019": ("Grazalema-Prado del Rey  3,69   3,69", "Groundwater", 1.0,
              "UDU Grazalema-Prado del Rey; the 3,69 is in the Subterráneos column (that column's total, 13,18, is "
              "the sum of the single-column rows Algodonales-Coripe, Arcos-Espera-Bornos, Grazalema-Prado del Rey, "
              "Jerez desde Tempul, Olvera, Puerto Serrano, S. José del Valle and Setenil)"),
}
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]
NUM = r"(\d+,\d+)"
ROW = re.compile(r"^(.+?) " + " ".join([NUM] * 7) + r"\s*$")


def pdf_lines(url):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=600).read()
    return "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(raw)).pages).split("\n")


L = pdf_lines(CMA)
codes = {}
for i, line in enumerate(L):  # "UDU 29070 Mijas 15,27 15,98 17,05" (demand table); names may wrap onto the next line
    m = re.match(r"^UDU (\d{5}(?:-[a-z])?) (.+?) [\d,]+ [\d,]+ [\d,]+\s*$", line)
    m1 = re.match(r"^UDU (\d{5}(?:-[a-z])?) ([^\d]+)$", line.strip())
    m2 = re.match(r"^(.+?) [\d,]+ [\d,]+ [\d,]+\s*$", L[i + 1].strip()) if m1 and i + 1 < len(L) else None
    if m:
        codes.setdefault(m.group(2).strip(), m.group(1))
    elif m1 and m2:
        codes.setdefault(f"{m1.group(2)} {m2.group(1)}".strip(), m1.group(1))
rows = []
for i, line in enumerate(L):
    if i > 2000 and "Balance del abastecimiento en situación actual" in line:  # skip the table of contents
        ss = line.split("subsistema")[-1].strip()
        j = i - 1
        while j > 0 and "Total Superficiales" not in L[j]:
            j -= 1
        for k in range(j + 1, i):
            m = ROW.match(L[k].strip())
            if m and not m.group(1).startswith("Total"):
                name = m.group(1).strip()
                if name not in codes and not ROW.match(L[k - 1].strip()) and "Total Superficiales" not in L[k - 1]:
                    name = f"{L[k - 1].strip()} {name}"
                rows.append([ss, name, L[k].strip()] + [float(x.replace(",", ".")) for x in m.groups()[1:]])
b = pd.DataFrame(rows, columns=["ss", "udu", "text", "total", "sreg", "sflu", "sub", "regen", "desal", "transf"])
b["lau_id"] = b.udu.map(codes).str[:5]
b = b.dropna(subset=["lau_id"])

es = pd.read_csv(ROOT / "data" / "places_es_communes.csv", dtype={"lau_id": str})
todo = es.loc[es.category.isna() & es.lau_id.str[:2].isin(PROV), "lau_id"]
lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[(lau.CNTR_CODE == "ES") & lau.LAU_ID.isin(todo)]
out = lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                          "POP_2021": "population"}).copy()
out["population"] = out["population"].astype(float).astype(int)
for c in COLS[4:]:
    out[c] = ""
out["status"] = "needs check"
out["notes"] = ("Not in the CMA or Guadalete-Barbate balance tables (mostly the Guadalquivir basin, whose demand-unit "
                "layers need a login); unresolved in SINAC (networks with several intake kinds).")
for i, r in out.iterrows():
    m = b[b.lau_id == r.lau_id]
    if len(m):
        t = m[["total", "sreg", "sflu", "sub", "desal"]].sum()
        share = {"Surface water": (t.sreg + t.sflu) / t.total, "Groundwater": t["sub"] / t.total,
                 "Desalinated seawater": t.desal / t.total}
        kind = max(share, key=share.get)
        rowtxt = "; ".join(f'subsystem {x.ss}: "{x.text}"' for x in m.itertuples())
        out.loc[i, ["source_name", "source_url", "year"]] = [CMA_NAME, CMA, "2022"]
        out.loc[i, "evidence"] = ("Anejo VI, 'Balance del abastecimiento en situación actual' (hm³/year: Total, "
                                  "Superficiales regulados, Superficiales fluyentes, Subterráneos, Regenerados, "
                                  f"Desalados, Transferencias): {rowtxt}.")
        if share[kind] > 0.5:
            out.loc[i, ["found_category", "confidence", "status"]] = [kind, "medium", "found"]
            out.loc[i, "notes"] = (f"region-wide: CMA plan 2022-2027 Anejo VI supply balances; {share[kind]:.0%} of "
                                   "the current supply volume. Overrides the SINAC intake counts.")
        else:
            out.loc[i, "notes"] = "No origin above 50% of the current supply volume in the CMA balance."
    elif r.lau_id in GB_ROWS:
        text, kind, share, note = GB_ROWS[r.lau_id]
        out.loc[i, ["source_name", "source_url", "year", "found_category", "confidence", "status"]] = \
            [GB_NAME, GB, "2021", kind, "medium", "found"]
        out.loc[i, "evidence"] = ("Anejo VI, 'Balance del abastecimiento en situación actual' (hm³/year: Total, "
                                  f"Superficiales regulados, Superficiales fluyentes, Subterráneos): \"{text}\" ({note}).")
        out.loc[i, "notes"] = (f"region-wide: Guadalete-Barbate plan Anejo VI supply balance; {share:.0%} of the "
                               "current supply volume. Overrides the SINAC intake counts.")
gb_text = re.sub(r"\s+", " ", "\n".join(pdf_lines(GB)))
missing = [k for k, v in GB_ROWS.items() if re.sub(r"\s+", " ", v[0]) not in gb_text]
assert not missing, f"GB rows not found in the PDF: {missing}"
out[COLS].sort_values("lau_id").to_csv(SEARCH / "ES_ES61.csv", index=False)
lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                    "POP_2021": "population"}).to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "municipalities;", len(f), "found;", f.population.sum(), "people;",
      f.found_category.value_counts().to_dict())

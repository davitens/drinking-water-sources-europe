"""Write data/search/ES_ES41.csv: Castilla y León municipalities left unresolved by the SINAC pass.

Source: Confederación Hidrográfica del Duero (CHD), Plan Hidrológico 2022-2027 urban demand units (UDU):
- "Demandas urbanas" open data (datos.gob.es ea0043420-demandas-urbanas): per UDU the origin ("Origen agua") and its
  intakes with the share of the demand each one takes ("Reparto tomas/retornos [%]", by water body type);
- the CHD map server layers Unidades_Elementales_Demanda_Urbana (settlement -> UDU, with the settlement's INE code) and
  Nucleos_Poblacion (settlement population, "pob_permament").
A UDU takes the kind of its intakes when one kind has more than 50% of the intake shares, else the UDU's own origin label;
"Mixto" stays unresolved. A municipality takes a kind when settlements supplied by UDUs of that kind hold more than 50%
of its population (the larger of the LAU 2021 population and the CHD settlements' total). Municipalities outside the
Duero basin have no CHD settlements and stay `needs check`.
Run from the repository root: python data/search/ES_ES41/apply_sources.py   (downloads about 2.5 MB)
"""
import io
import json
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SEARCH = HERE.parent
ROOT = SEARCH.parent.parent
PROV = ["05", "09", "24", "34", "37", "40", "42", "47", "49"]  # Ávila … Zamora
DU = "https://datos.chduero.es/data-integration/Demandas%20urbanas/Demandas%20urbanas.json"
WFS = ("https://mirame.chduero.es/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&outputFormat=csv"
       "&typeNames=mirame:{layer}&propertyName={props}")
PAGE = "https://datos.gob.es/es/catalogo/ea0043420-demandas-urbanas"
NAME = "Confederación Hidrográfica del Duero, Plan Hidrológico 2022-2027: unidades de demanda urbana"
SURFACE = ("Masa río", "Masa embalse", "Masa canal", "Masa lago")
COLS = ["country", "lau_id", "municipality", "population", "current_category", "current_value_type", "found_category",
        "confidence", "evidence", "source_name", "source_url", "year", "status", "notes", "water_body",
        "water_body_lat", "water_body_lon"]


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=300).read()


du = json.loads(get(DU).decode("utf-8-sig"), strict=False)
blocks = {list(b)[0]: pd.DataFrame(b[list(b)[0]]) for b in du}
units = blocks["Datos generales"].set_index("Código")
intakes = blocks["Tomas, retornos e infraestructu"]
intakes = intakes[intakes["Relación"] == "Toma"].assign(
    pct=lambda d: pd.to_numeric(d["Reparto tomas/retornos [%]"], errors="coerce").fillna(0),
    surface=lambda d: d["Tipo de elemento"].isin(SURFACE))
uedu = pd.read_csv(io.BytesIO(get(WFS.format(layer="Unidades_Elementales_Demanda_Urbana",
                                             props="udu,nombre_udu,nucleo,cod_ine"))), dtype={"cod_ine": str})
nuc = pd.read_csv(io.BytesIO(get(WFS.format(layer="Nucleos_Poblacion", props="idm,pob_permament"))))


def unit_kind(code):
    t = intakes[intakes["Código"] == code]
    if t.pct.sum() > 0:
        share = t.loc[t.surface, "pct"].sum() / t.pct.sum()
        if share != 0.5:
            main = t[t.surface == (share > 0.5)].sort_values("pct", ascending=False).iloc[0]
            kind = "Surface water" if share > 0.5 else "Groundwater"
            return kind, f"{share:.0%} of intake shares surface", main["Nombre elemento"] if share > 0.5 else ""
    label = units["Origen agua"].get(code, "")
    kind = {"Superficial": "Surface water", "Subterráneo": "Groundwater"}.get(label)
    return kind, f"origin '{label}'", ""


k = {c: unit_kind(c) for c in uedu.udu.unique()}
s = uedu.merge(nuc, left_on="nucleo", right_on="idm").assign(
    lau_id=lambda d: d.cod_ine.str[:5], kind=lambda d: d.udu.map(lambda c: k[c][0]))

es = pd.read_csv(ROOT / "data" / "places_es_communes.csv", dtype={"lau_id": str})
todo = es.loc[es.category.isna() & es.lau_id.str[:2].isin(PROV), "lau_id"]
lau = pd.read_csv(SEARCH / "lau_2021_list.csv", dtype=str)
lau = lau[(lau.CNTR_CODE == "ES") & lau.LAU_ID.isin(todo)]
out = lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                          "POP_2021": "population"}).copy()
out["population"] = out["population"].astype(float).astype(int)
for c in COLS[4:]:
    out[c] = ""
out[["source_name", "source_url", "year"]] = [NAME, PAGE, "2022"]
for i, r in out.iterrows():
    m = s[s.lau_id == r.lau_id]
    if m.empty:
        out.loc[i, ["status", "notes"]] = ["needs check", "No CHD settlement: outside the Duero basin (Ebro, Tajo or "
                                           "Miño-Sil plan). Unresolved in SINAC (networks with several intake kinds)."]
        continue
    base = max(r.population, m.pob_permament.sum())
    by = m.groupby("kind", dropna=False).pob_permament.sum()
    win = by[by > base / 2]
    parts = "; ".join(f"UDU {u} '{n}' ({k[u][1]}): {int(p)} inhabitants"
                      for (u, n), p in m.groupby(["udu", "nombre_udu"]).pob_permament.sum().sort_values(
                          ascending=False).items())
    out.loc[i, "evidence"] = (f"CHD settlements of this municipality (layer Unidades_Elementales_Demanda_Urbana, "
                              f"population from Nucleos_Poblacion, {int(m.pob_permament.sum())} inhabitants): {parts}.")
    if len(win) and pd.notna(win.index[0]):
        kind = win.index[0]
        main = m[m.kind == kind].groupby("udu").pob_permament.sum().idxmax()
        out.loc[i, ["found_category", "confidence", "status"]] = [kind, "medium", "found"]
        out.loc[i, "water_body"] = k[main][2] if kind == "Surface water" else ""
        out.loc[i, "notes"] = (f"region-wide: CHD urban demand units (PHD 2022-2027); {by.get(kind, 0) / base:.0%} of "
                               f"the population in {kind.lower()} units. Overrides the SINAC intake counts.")
    else:
        out.loc[i, ["status", "notes"]] = ["needs check", "No kind above 50% of the population in the CHD units."]
out[COLS].sort_values("lau_id").to_csv(SEARCH / "ES_ES41.csv", index=False)
lau.rename(columns={"CNTR_CODE": "country", "LAU_ID": "lau_id", "LAU_NAME": "municipality",
                    "POP_2021": "population"}).to_csv(HERE / "municipalities.csv", index=False)
f = out[out.status == "found"]
print(len(out), "municipalities;", len(f), "found;", f.population.sum(), "people;",
      f.found_category.value_counts().to_dict())

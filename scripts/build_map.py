"""Map of Europe painted municipality by municipality, from the per-country tables data/places_*_communes.csv.

    python scripts/build_map.py

Every table has country, lau_id, category, source_url, value_type (original or average) and averaging. Municipalities are
GISCO LAU 2021 polygons, rasterized to the 1 km (30 arc-second) grid. Land without a value stays grey. No buffers.
Averages (value_type "average", from build_it_average.py and build_national_average.py) fill only where no original exists.
Where nothing at all is known, the Eurostat national figure (build_eurostat_average.py) is the last fallback, also paler.

Municipalities listed in data/region_pass.csv (filled from one region-wide database or statement rather than searched
place by place) get a thin dark hatch, so that pass can be told apart on the map; so do rows of the search files
data/search/<CC>*.csv whose notes start with "region-wide:".

Outputs: output/map_europe_lau.png, data/places_communes.gpkg (polygons with source and URL), data/coverage.csv.
"""
import re
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
import rasterio
from rasterio import features
from rasterio.transform import from_origin
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
LAU = ROOT / "data" / "raw" / "gisco_lau" / "LAU_RG_01M_2021_4326.shp"
LAU_URL = "https://gisco-services.ec.europa.eu/distribution/v2/lau/shp/LAU_RG_01M_2021_4326.shp.zip"
# small copies kept in the repository so the map can be rebuilt anywhere (GitHub Actions): Natural Earth 10m admin 1
# for the European countries, and GHS-POP 2020 30ss cut to BOX, float32 rounded to 0.1 person
NE = ROOT / "data" / "inputs" / "ne_admin1_europe.gpkg"
POP = ROOT / "data" / "inputs" / "ghs_pop_2020_europe.tif"
BOX = (-12, 34, 33, 72)            # lon0, lat0, lon1, lat1
RES = 1 / 120                      # 30 arc-seconds, ~1 km
COLOR = {"Groundwater": (38, 84, 124), "Bank filtration": (122, 190, 186), "Surface water": (214, 104, 72),
         "Mixed": (236, 196, 112), "Desalinated seawater": (122, 92, 160)}
NO_DATA = (228, 225, 219)
EUROPE = {"AL", "AT", "BA", "BE", "BG", "BY", "CH", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GB", "GR", "HR",
          "HU", "IE", "IS", "IT", "LI", "LT", "LU", "LV", "ME", "MD", "MK", "MT", "NL", "NO", "PL", "PT", "RO", "RS",
          "SE", "SI", "SK", "UA", "XK"}
OUT_OF_SCOPE = {"BY", "MD", "UA"}  # drawn, but not in the dataset's scope (EU27, GB, CH, NO, IS, LI, Western Balkans)


def load_tables():
    # a supply register wins over a single-city statement, which wins over withdrawal-by-location statistics,
    # which wins over a regional average, which wins over a national average (value_type "average", used only where
    # nothing else is known); ties are broken by file name so the order does not depend on the filesystem
    rank = lambda f: 4 if "national_average" in f.name else 3 if "average" in f.name else 2 if "withdrawal" in f.name \
        else 1 if "cities" in f.name else 0
    files = sorted((ROOT / "data").glob("places_*_communes.csv"), key=lambda f: (rank(f), f.name))
    t = pd.concat([pd.read_csv(f, dtype={"lau_id": str}).assign(table=f.name) for f in files], ignore_index=True)
    t = t[t["category"].notna()]  # a row without a value (SINAC unresolved) must not block a lower-ranked one
    t["value_type"] = t["value_type"].fillna("original")
    t["averaging"] = t["averaging"].fillna("")
    t["GISCO_ID"] = t["country"].replace({"GR": "EL"}) + "_" + t["lau_id"]
    return t.drop_duplicates("GISCO_ID")


def add_water_bodies(keep):
    """Water body a surface-water value is taken from: the search file's own columns first, then the agents' files
    data/search/water_bodies/<CC>.csv, then data/water_bodies.csv; the last two apply only when the map's value comes
    from the same table (their `table` column)."""
    for c in ("water_body", "water_body_lat", "water_body_lon"):
        if c not in keep.columns:
            keep[c] = None
    keep["intake"] = None
    # agents' files (data/search/water_bodies/<CC>.csv) first, then the maintainer's table
    wb_files = sorted((ROOT / "data" / "search" / "water_bodies").glob("*.csv")) + [ROOT / "data" / "water_bodies.csv"]
    wb_files = [f for f in wb_files if f.exists()]
    if wb_files:
        wb = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in wb_files], ignore_index=True).fillna("")
        wb["GISCO_ID"] = wb["country"].replace({"GR": "EL"}) + "_" + wb["lau_id"]
        wb = wb.drop_duplicates(["GISCO_ID", "table"]).set_index(["GISCO_ID", "table"])
        key = pd.MultiIndex.from_arrays([keep["GISCO_ID"], keep["table"]])
        for c in ("water_body", "water_body_lat", "water_body_lon", "intake"):
            v = pd.Series(wb[c].reindex(key).to_numpy(), index=keep.index).replace("", None)
            keep[c] = keep[c].replace("", None).fillna(v) if c != "intake" else v
    surf = keep["category"].isin(["Surface water", "Bank filtration", "Mixed"]) & keep["value_type"].eq("original")
    print(f"surface, bank-filtration or mixed units with a sourced value: {int(surf.sum())} | water body named: "
          f"{int((surf & keep['water_body'].notna()).sum())} | intake only: "
          f"{int((surf & keep['water_body'].isna() & keep['intake'].notna()).sum())}")
    # France (plant-to-intake link not open) and district abstraction statistics cannot be named: not in the queue
    queue = surf & keep["water_body"].isna() & keep["CNTR_CODE"].ne("FR") & ~keep["table"].str.contains("withdrawal")
    gaps = keep[queue].sort_values("POP_2021", ascending=False).assign(lau_id=lambda d: d["GISCO_ID"].str[3:])
    gaps[["GISCO_ID", "CNTR_CODE", "lau_id", "LAU_NAME", "POP_2021", "category", "table", "intake", "source_url"]].to_csv(
        ROOT / "data" / "water_body_gaps.csv", index=False)   # the to-do list for naming water bodies, largest first
    return keep


def load_zones():
    parts = [gpd.read_file(f) for f in sorted((ROOT / "data").glob("places_*_zones.gpkg"))]
    return pd.concat(parts, ignore_index=True) if parts else gpd.GeoDataFrame()


def read_pop(shape):
    with rasterio.open(POP) as s:
        win = from_bounds(*BOX, transform=s.transform)
        pop = s.read(1, window=win, boundless=True, fill_value=0, out_shape=shape).astype("float64")
    return np.where(pop > 0, pop, 0)


def fetch_lau():
    if not LAU.exists():
        import io, urllib.request, zipfile
        LAU.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(LAU_URL) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(LAU.parent)


def write_readme_progress(area_original, pop_original):
    """Rewrite the progress line in README.md (between the area-done markers) after every rebuild."""
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    line = (f"<!-- area-done -->**Europe done: {area_original:.0%} of the surface** has a sourced value "
            f"({pop_original:.0%} of the population); the rest shows a labelled average or no data yet. "
            "Updated automatically after every merged region.<!-- /area-done -->")
    new = re.sub(r"<!-- area-done -->.*?<!-- /area-done -->", line, text, flags=re.S)
    if new != text:
        readme.write_text(new, encoding="utf-8")


def main():
    t = load_tables()
    fetch_lau()
    lau = gpd.read_file(LAU)
    g = lau.merge(t, on="GISCO_ID", how="left")
    print("table rows:", len(t), "| matched to a polygon:", int(t["GISCO_ID"].isin(lau["GISCO_ID"]).sum()))
    # last fallback: the Eurostat national figure (build_eurostat_average.py) on LAU units with no other value, except in
    # countries with zone layers, where it fills only what the zones leave (outline fill below)
    zones = load_zones()
    zone_c = set(zones["country"]) if len(zones) else set()
    eu = pd.read_csv(ROOT / "data" / "eurostat_national_average.csv").set_index("country")
    cc = g["CNTR_CODE"].replace({"EL": "GR"})
    gap = g["category"].isna() & cc.isin(eu.index) & ~cc.isin(zone_c)
    for col in ["category", "evidence", "year", "basis", "source_url", "value_type", "averaging"]:
        g.loc[gap, col] = cc[gap].map(eu[col]).to_numpy()
    print("LAU units filled with the Eurostat national figure:", int(gap.sum()),
          cc[gap].value_counts().to_dict())

    keep = add_water_bodies(g[g["category"].notna()].copy())
    keep[["GISCO_ID", "CNTR_CODE", "LAU_NAME", "POP_2021", "category", "evidence", "value_type", "averaging", "year",
          "basis", "source_url", "water_body", "intake", "water_body_lat", "water_body_lon", "geometry"]].to_file(ROOT / "data" / "places_communes.gpkg", layer="communes", driver="GPKG")

    orig = g["value_type"].eq("original") & g["category"].notna()
    avg = g["value_type"].eq("average") & g["category"].notna()
    cov = (g.assign(orig=orig, avg=avg, pop=g["POP_2021"].fillna(0))
           .groupby("CNTR_CODE").apply(lambda d: pd.Series({
               "communes": len(d), "with_source": int(d["category"].notna().sum()),
               "original": int(d["orig"].sum()), "average": int(d["avg"].sum()),
               "population": d["pop"].sum(),
               "population_original": d.loc[d["orig"], "pop"].sum(),
               "population_average": d.loc[d["avg"], "pop"].sum()}),
               include_groups=False))
    cov.loc["ALL"] = cov.sum()
    cov["population_original_share"] = (cov["population_original"] / cov["population"]).round(3)
    cov["population_with_average_share"] = ((cov["population_original"] + cov["population_average"])
                                            / cov["population"]).round(3)
    cov.to_csv(ROOT / "data" / "coverage.csv")

    shape = (round((BOX[3] - BOX[1]) / RES), round((BOX[2] - BOX[0]) / RES))
    tr = from_origin(BOX[0], BOX[3], RES, RES)
    ne = gpd.read_file(NE).dissolve("iso_a2")
    ne = ne[ne.index.isin(EUROPE)]
    # land is drawn from the LAU polygons where a country has them, so the coast matches the municipalities and no
    # sliver between two coastlines stays grey; Natural Earth only for countries without LAU units
    in_lau = set(lau["CNTR_CODE"].replace({"EL": "GR"}))
    ne_only = ne[~ne.index.isin(in_lau)]
    land = features.rasterize(((geom, 1) for geom in ne_only.geometry), out_shape=shape, transform=tr, fill=0,
                              dtype="uint8")
    land |= features.rasterize(((geom, 1) for geom in lau.geometry), out_shape=shape, transform=tr, fill=0,
                               dtype="uint8")
    codes = {k: i + 1 for i, k in enumerate(COLOR)}
    cat = features.rasterize(((geom, codes[c]) for geom, c in zip(keep.geometry, keep["category"])),
                             out_shape=shape, transform=tr, fill=0, dtype="uint8")
    if len(zones):
        land |= features.rasterize(((geom, 1) for geom in zones.geometry), out_shape=shape, transform=tr, fill=0,
                                   dtype="uint8")
        z = zones[zones["category"].notna()]
        zcat = features.rasterize(((geom, codes[c]) for geom, c in zip(z.geometry, z["category"])),
                                  out_shape=shape, transform=tr, fill=0, dtype="uint8")
        cat = np.where(cat == 0, zcat, cat)
    # Eurostat on the country outline where the land has no value yet: countries without LAU units (GB outside the
    # England zones, BA, ME) and the gaps between zones (DK, NL)
    out_c = ne[ne.index.isin(eu.index) & ~ne.index.isin(OUT_OF_SCOPE)
               & (~ne.index.isin(in_lau) | ne.index.isin(zone_c))]
    ecat = features.rasterize(((geom, codes[eu.loc[k, "category"]]) for k, geom in zip(out_c.index, out_c.geometry)),
                              out_shape=shape, transform=tr, fill=0, dtype="uint8")
    efill = (cat == 0) & (ecat > 0) & (land == 1)
    cat = np.where(efill, ecat, cat)
    print("Eurostat outline fill:", sorted(out_c.index))
    pop = read_pop(shape)
    outside = features.rasterize(((geom, 1) for geom in ne[ne.index.isin(OUT_OF_SCOPE)].geometry), out_shape=shape,
                                 transform=tr, fill=0, dtype="uint8")
    scope = (land == 1) & (outside == 0)
    grid_share = float(pop[(cat > 0) & scope].sum() / pop[scope].sum())
    orig_cat = features.rasterize(((geom, 1) for geom in g[orig].geometry), out_shape=shape, transform=tr, fill=0,
                                  dtype="uint8")
    if len(zones):  # zone layers are sourced statements, so they count as original
        orig_cat = orig_cat | (zcat > 0).astype("uint8")
    grid_original = float(pop[(orig_cat == 1) & scope].sum() / pop[scope].sum())
    avg_cat = features.rasterize(((geom, 1) for geom in g[avg].geometry), out_shape=shape, transform=tr, fill=0,
                                 dtype="uint8")
    averaged = ((avg_cat == 1) | efill) & (orig_cat == 0) & (cat > 0)  # averages are drawn paler, so they read apart
    eu_lau = features.rasterize(((geom, 1) for geom in g[gap].geometry), out_shape=shape, transform=tr, fill=0,
                                dtype="uint8")
    eu_share = float(pop[((eu_lau == 1) & (orig_cat == 0) | efill) & scope].sum() / pop[scope].sum())

    img = np.full(shape + (3,), 255, np.uint8)
    img[land == 1] = NO_DATA
    for name, code in codes.items():
        img[cat == code] = COLOR[name]
    img[averaged] = (img[averaged] * 0.5 + 127).astype(np.uint8)
    rp_file = ROOT / "data" / "region_pass.csv"
    region_pass = 0
    rp_parts = [pd.read_csv(rp_file, dtype={"lau_id": str})[["country", "lau_id"]]] if rp_file.exists() else []
    # search files: rows whose notes start with "region-wide:" came from one database read for the whole region
    for f in sorted((ROOT / "data" / "search").glob("[A-Z][A-Z]*.csv")):
        s = pd.read_csv(f, dtype=str, keep_default_na=False)
        if {"country", "lau_id", "notes"} <= set(s.columns):
            rp_parts.append(s.loc[s["notes"].str.lower().str.startswith("region-wide:"), ["country", "lau_id"]])
    if rp_parts:
        rp = pd.concat(rp_parts)
        rp_ids = set(rp["country"].replace({"GR": "EL"}) + "_" + rp["lau_id"])
        rp_r = features.rasterize(((geom, 1) for geom in g[g["GISCO_ID"].isin(rp_ids) & g["category"].notna()].geometry),
                                  out_shape=shape, transform=tr, fill=0, dtype="uint8")
        rows, cols = np.indices(shape)
        hatch = (rp_r == 1) & ((rows + cols) % 5 == 0) & (cat > 0)
        img[hatch] = (img[hatch] * 0.45).astype(np.uint8)
        region_pass = int(rp_r.sum())

    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(img, extent=(BOX[0], BOX[2], BOX[1], BOX[3]), interpolation="nearest", origin="upper")
    ne.boundary.plot(ax=ax, color="#8a8a8a", linewidth=0.3)
    ax.set_xlim(BOX[0], BOX[2])
    ax.set_ylim(BOX[1], BOX[3])
    ax.set_aspect(1.6)
    ax.set_axis_off()
    present = [k for k, code in codes.items() if (cat == code).any()]
    handles = [Patch(facecolor=np.array(COLOR[k]) / 255, edgecolor="none", label=k) for k in present]
    handles.append(Patch(facecolor=np.array(NO_DATA) / 255, edgecolor="none", label="No data yet"))
    if region_pass:
        handles.append(Patch(facecolor="white", edgecolor="#555555", hatch="////", linewidth=0.3,
                             label="Hatched: from a region-wide database"))
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=8)
    ax.set_title(f"Main drinking-water source by municipality or supply zone ({grid_original:.0%} of population "
                 f"with a sourced value; {grid_share:.0%} with averages, shown paler)", loc="left", fontsize=9)
    search_cc = sorted(set(pd.read_csv(ROOT / "data" / "places_search_communes.csv")["country"])
                       | {f.name.split("_")[1].upper() for f in (ROOT / "data").glob("places_*_search_zones.gpkg")})
    fig.text(0.01, 0.02, "Municipalities (GISCO LAU 2021): France SISE-Eaux, Spain SINAC, Norway SSB KOSTRA 11786, "
             "Switzerland trinkwasser.ch, Finland SYKE VEETI 2024, Ireland EPA 2024 (17 areas named after a scheme),\n"
             "large cities from utility statements; place-by-place search (utility, regulator and supply-area reports) "
             f"for {', '.join(search_cc)};\n"
             "by place of abstraction: Germany Regionaldatenbank 32211-01-02-4 (district), Poland GUS BDL P3928 (gmina).\n"
             "Averages, not measured per municipality (paler): Italy by region (ISTAT 2020), Sweden by county (SCB 2020), "
             "Czechia by kraj (ČSÚ 2025), Bulgaria by region (NSI 2024),\n"
             "Serbia by region (RZS 2025), Ireland by county (EPA 2024), Catalonia by comarca (ACA 2014); nationally or by "
             "region for AT, BE, CH, CY, EE, ES, FI, GR, HR, HU, IS, "
             "LT, LU, LV, MK, MT, PT, RO, SI, SK (each row's averaging column says how).\n"
             f"Where nothing else is known ({eu_share:.0%} of population): Eurostat env_wat_abs national figure "
             "(groundwater vs surface water abstracted for public supply, latest year), also paler.\n"
             "Zones: England water resource zones (Environment Agency), Denmark supply areas (Schullehner 2022), "
             "Netherlands source areas (RIVM 2026), Montenegro and Bosnia and Herzegovina municipalities (geoBoundaries).\n"
             "Population: GHS-POP 2020. Sources and value_type in data/places_communes.gpkg and data/places_*_zones.gpkg.",
             fontsize=6.5, color="#444444")
    out = ROOT / "output" / "map_europe_lau.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    print(cov.loc[cov["with_source"] > 0].to_string())
    print(f"population covered on the 1 km grid (dataset scope, UK included): {grid_share:.1%} "
          f"of {pop[scope].sum() / 1e6:.0f} M")
    print(f"population with an original (sourced) value: {grid_original:.1%}")
    print(f"population on the Eurostat fallback: {eu_share:.1%}")
    cell_area = np.cos(np.radians(np.linspace(BOX[3] - RES / 2, BOX[1] + RES / 2, shape[0])))[:, None] * np.ones(shape)
    print(f"surface covered (area-weighted, dataset scope): {float((cell_area * ((cat > 0) & scope)).sum() / (cell_area * scope).sum()):.1%}")
    area_original = float((cell_area * ((orig_cat == 1) & scope)).sum() / (cell_area * scope).sum())
    print(f"surface with an original (sourced) value: {area_original:.1%}")
    write_readme_progress(area_original, grid_original)
    print("written:", out)


if __name__ == "__main__":
    main()

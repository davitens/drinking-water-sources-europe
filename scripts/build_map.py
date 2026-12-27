"""Map of Europe painted municipality by municipality, from the per-country tables data/places_*_communes.csv.

    python scripts/build_map.py

Every table has country, lau_id, category, source_url, value_type (original or average) and averaging. Municipalities are
GISCO LAU 2021 polygons, rasterized to the 1 km (30 arc-second) grid. Land without a value stays grey. No buffers.
Averages (value_type "average", from build_it_average.py and build_national_average.py) fill only where no original exists.
Where nothing at all is known, the Eurostat national figure (build_eurostat_average.py) is the last fallback, also paler.

The statistics also count OUTER_REGIONS, the parts of the dataset scope outside the map's box (Iceland, the Azores,
Madeira, the Canary Islands and eastern Cyprus), each on its own 1 km grid; the map itself does not draw them.

Outputs: output/map_europe_lau.png, data/places_communes.csv.gz (every typed LAU unit with source and URL, keyed by
GISCO_ID, without geometry), data/coverage.csv. The LAU polygons are used here only to draw the map and count the
statistics: the GISCO terms do not allow passing them on, so the polygons are joined to the table on the user's side
by scripts/attach_boundaries.py.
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
# for the European countries, and GHS-POP 2020 30ss cut to BOX (and to each of OUTER_REGIONS), float32 rounded to
# 0.1 person
NE = ROOT / "data" / "inputs" / "ne_admin1_europe.gpkg"
POP = ROOT / "data" / "inputs" / "ghs_pop_2020_europe.tif"
BOX = (-12, 34, 33, 72)            # lon0, lat0, lon1, lat1
RES = 1 / 120                      # 30 arc-seconds, ~1 km
# parts of the dataset scope outside BOX, counted in the statistics but not drawn: each is a GHS-POP 2020 30ss cut-out
# data/inputs/ghs_pop_2020_<name>.tif; extents (lon0, lat0, lon1, lat1) are whole multiples of RES and overlap neither
# BOX nor each other (eastern Cyprus starts where BOX stops, at 33 E)
OUTER_REGIONS = {"iceland": (-25, 63, -13, 67), "azores": (-31.5, 36.5, -24.5, 40),
                 "madeira": (-17.5, 29.8, -15.7, 33.4), "canaries": (-18.5, 27.4, -13, 29.8),
                 "cyprus_east": (33, 34.4, 34.8, 35.8)}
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


def write_table(keep):
    """The dataset's municipality table: the value the map uses for each LAU unit, without the GISCO polygon, name or
    population (scripts/attach_boundaries.py adds those from GISCO)."""
    out = keep.assign(country=keep["CNTR_CODE"].replace({"EL": "GR"}), lau_id=keep["GISCO_ID"].str[3:])
    out = out[["GISCO_ID", "country", "lau_id", "name", "category", "evidence", "value_type", "averaging", "year",
               "basis", "source_url", "water_body", "intake", "water_body_lat", "water_body_lon"]]
    # gzip with a fixed timestamp, so that a rebuild with the same values writes the same file
    out.sort_values("GISCO_ID").to_csv(ROOT / "data" / "places_communes.csv.gz", index=False,
                                       compression={"method": "gzip", "mtime": 0})


def load_zones():
    parts = [gpd.read_file(f) for f in sorted((ROOT / "data").glob("places_*_zones.gpkg"))]
    return pd.concat(parts, ignore_index=True) if parts else gpd.GeoDataFrame()


def grid(box=BOX):
    """Shape and transform of the RES grid over box."""
    return (round((box[3] - box[1]) / RES), round((box[2] - box[0]) / RES)), from_origin(box[0], box[3], RES, RES)


def read_pop(shape, box=BOX, path=POP):
    with rasterio.open(path) as s:
        win = from_bounds(*box, transform=s.transform)
        pop = s.read(1, window=win, boundless=True, fill_value=0, out_shape=shape).astype("float64")
    return np.where(pop > 0, pop, 0)


def outer_grids():
    """(name, box, population, transform, shape) for each of OUTER_REGIONS."""
    for name, box in OUTER_REGIONS.items():
        shape, tr = grid(box)
        yield name, box, read_pop(shape, box, ROOT / "data" / "inputs" / f"ghs_pop_2020_{name}.tif"), tr, shape


def el(cc):
    """Natural Earth and the tables write Greece GR, the LAU units EL; the coverage table uses the LAU codes."""
    return "EL" if cc == "GR" else cc


def burn(geoms, shape, tr, values=None):
    """Rasterize geometries (with values, default 1) to uint8; an empty list gives zeros instead of an error."""
    pairs = [(geom, v) for geom, v in zip(geoms, values if values is not None else [1] * len(geoms))]
    if not pairs:
        return np.zeros(shape, "uint8")
    return features.rasterize(pairs, out_shape=shape, transform=tr, fill=0, dtype="uint8")


def paint(box, lay):
    """The map's layers on the RES grid over box: category codes and the masks the statistics count. lay holds the
    GeoDataFrames prepared in main(); the same precedence is applied on the main grid and on every outer region."""
    shape, tr = grid(box)
    clip = lambda d: d.cx[box[0]:box[2], box[1]:box[3]] if len(d) else d
    codes = lay["codes"]
    # land is drawn from the LAU polygons where a country has them, so the coast matches the municipalities and no
    # sliver between two coastlines stays grey; Natural Earth only for countries without LAU units
    land = burn(list(clip(lay["ne_only"]).geometry), shape, tr) | burn(list(clip(lay["lau"]).geometry), shape, tr)
    keep = clip(lay["keep"])
    cat = burn(list(keep.geometry), shape, tr, [codes[c] for c in keep["category"]])
    zcat = np.zeros(shape, "uint8")
    if len(lay["zones"]):
        land |= burn(list(clip(lay["zones"]).geometry), shape, tr)
        z = clip(lay["zones"][lay["zones"]["category"].notna()])
        zcat = burn(list(z.geometry), shape, tr, [codes[c] for c in z["category"]])
        cat = np.where(cat == 0, zcat, cat)
    # Eurostat on the country outline where the land has no value yet: countries without LAU units (GB outside the
    # England zones, BA, ME) and the gaps between zones (DK, NL)
    out_c = clip(lay["out_c"])
    ecat = burn(list(out_c.geometry), shape, tr, [codes[lay["eu"].loc[k, "category"]] for k in out_c.index])
    efill = (cat == 0) & (ecat > 0) & (land == 1)
    cat = np.where(efill, ecat, cat)
    outside = burn(list(clip(lay["ne_out"]).geometry), shape, tr)
    g = lay["g"]
    orig_cat = burn(list(clip(g[lay["orig"]]).geometry), shape, tr) | (zcat > 0).astype("uint8")
    avg_cat = burn(list(clip(g[lay["avg"]]).geometry), shape, tr)
    eu_lau = burn(list(clip(g[lay["gap"]]).geometry), shape, tr)
    # country of each cell (index into lay["countries"], 0 = none): LAU units, then zones, then Natural Earth outlines
    ci = {k: i + 1 for i, k in enumerate(lay["countries"])}
    lau = clip(lay["lau"])
    country = burn(list(lau.geometry), shape, tr, [ci[k] for k in lau["CNTR_CODE"]])
    if len(lay["zones"]):
        zc = clip(lay["zones"])
        country = np.where(country == 0, burn(list(zc.geometry), shape, tr,
                                              [ci[el(k)] for k in zc["country"]]), country)
    ne = clip(lay["ne"])
    country = np.where(country == 0, burn(list(ne.geometry), shape, tr, [ci[el(k)] for k in ne.index]), country)
    top = box[3] - RES / 2
    return {"shape": shape, "land": land, "cat": cat, "efill": efill,
            "scope": (land == 1) & (outside == 0), "orig": orig_cat == 1,
            "averaged": ((avg_cat == 1) | efill) & (orig_cat == 0) & (cat > 0),  # drawn paler, so they read apart
            "eurostat": (eu_lau == 1) & (orig_cat == 0) | efill, "country": country,
            "cell_area": np.cos(np.radians(np.linspace(top, box[1] + RES / 2, shape[0])))[:, None] * np.ones(shape)}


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
    write_table(keep)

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

    ne = gpd.read_file(NE).dissolve("iso_a2")
    ne = ne[ne.index.isin(EUROPE)]
    in_lau = set(lau["CNTR_CODE"].replace({"EL": "GR"}))
    lay = {"codes": {k: i + 1 for i, k in enumerate(COLOR)}, "lau": lau, "keep": keep, "zones": zones, "eu": eu,
           "g": g, "orig": orig, "avg": avg, "gap": gap, "ne": ne, "ne_only": ne[~ne.index.isin(in_lau)],
           "ne_out": ne[ne.index.isin(OUT_OF_SCOPE)],
           "out_c": ne[ne.index.isin(eu.index) & ~ne.index.isin(OUT_OF_SCOPE)
                       & (~ne.index.isin(in_lau) | ne.index.isin(zone_c))]}
    print("Eurostat outline fill:", sorted(lay["out_c"].index))
    lay["countries"] = sorted(set(lau["CNTR_CODE"]) | {el(k) for k in ne.index}
                              | ({el(k) for k in zones["country"]} if len(zones) else set()))
    codes = lay["codes"]
    m = paint(BOX, lay)
    cat, land, averaged, shape = m["cat"], m["land"], m["averaged"], m["shape"]
    # the statistics add the outer regions, painted the same way on their own grids
    grids = [("europe", m, read_pop(shape))] + [(name, paint(box, lay), pop) for name, box, pop, _, _ in outer_grids()]
    tot = lambda key, w="pop": sum(float(((p if w == "pop" else x["cell_area"]) * (x[key] & x["scope"])).sum())
                                   for _, x, p in grids)
    for x in (x for _, x, _ in grids):
        x["covered"] = x["cat"] > 0
        x["all"] = np.ones(x["shape"], bool)
    pop_scope = tot("all")
    grid_share, grid_original = tot("covered") / pop_scope, tot("orig") / pop_scope
    eu_share = tot("eurostat") / pop_scope
    area_original = tot("orig", "area") / tot("all", "area")
    area_covered = tot("covered", "area") / tot("all", "area")
    for name, x, p in grids[1:]:
        print(f"outer region {name}: {p[x['scope']].sum() / 1e3:.0f} k people in scope, "
              f"{p[x['orig'] & x['scope']].sum() / p[x['scope']].sum():.0%} with an original value")
    # per country on the 1 km grids (dataset scope): the population the shares above are counted on; Iceland's LAU
    # units carry no POP_2021, so these are its only population figures
    per = {}
    for _, x, p in grids:
        for col, key in (("grid_population", "all"), ("grid_population_original", "orig"),
                         ("grid_population_average", "averaged")):
            sel = x[key] & x["scope"] & (x["country"] > 0)
            s = pd.Series(np.bincount(x["country"][sel], weights=p[sel], minlength=len(lay["countries"]) + 1)[1:],
                          index=lay["countries"])
            per[col] = per.get(col, 0) + s
    per = pd.DataFrame(per)
    per = per[per["grid_population"] > 0]
    per.loc["ALL"] = per.sum()
    cov = cov.join(per.round(), how="outer")
    cov = cov.loc[[k for k in cov.index if k != "ALL"] + ["ALL"]]
    cov.index.name = "CNTR_CODE"
    cov.to_csv(ROOT / "data" / "coverage.csv")

    img = np.full(shape + (3,), 255, np.uint8)
    img[land == 1] = NO_DATA
    for name, code in codes.items():
        img[cat == code] = COLOR[name]
    img[averaged] = (img[averaged] * 0.5 + 127).astype(np.uint8)

    # the README figure: the two headline numbers stacked in the Atlantic, top left of the map, the categories as the
    # only legend
    fig, ax = plt.subplots(figsize=(10, 11))
    ax.set_title("Main source of drinking water in Europe", fontsize=24, fontweight="bold", loc="left", pad=12)
    # placed so that no text touches land: between Jan Mayen (71 N) and Shetland (60.9 N), west of Norway
    for lat, share, label in [(70.5, area_original, "of the surface"), (65.3, grid_original, "of the population")]:
        ax.text(-11.6, lat, f"{share:.0%}", fontsize=36, fontweight="bold", color="#26547c", va="top", zorder=5)
        ax.text(-11.6, lat - 2.75, f"{label}\nwith a sourced value", fontsize=11, color="#333333", va="top",
                linespacing=1.15, zorder=5)
    ax.imshow(img, extent=(BOX[0], BOX[2], BOX[1], BOX[3]), interpolation="nearest", origin="upper")
    ne.boundary.plot(ax=ax, color="#8a8a8a", linewidth=0.3)
    ax.set_xlim(BOX[0], BOX[2])
    ax.set_ylim(BOX[1], BOX[3])
    ax.set_aspect(1.6)
    ax.set_axis_off()
    present = [k for k, code in codes.items() if (cat == code).any()]
    handles = [Patch(facecolor=np.array(COLOR[k]) / 255, edgecolor="none", label=k) for k in present]
    handles.append(Patch(facecolor=np.array(NO_DATA) / 255, edgecolor="none", label="No data yet"))
    handles.append(Patch(facecolor=(np.array(COLOR["Groundwater"]) * 0.5 + 127) / 255, edgecolor="none",
                         label="Paler: average, not measured"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=15,
              handlelength=1.4, handleheight=1.1, columnspacing=1.5)
    # the GISCO terms ask for this notice wherever the boundaries are shown
    ax.text(0.5, -0.155, "Administrative boundaries: \u00a9 EuroGeographics (Eurostat GISCO LAU 2021); "
            "country outlines: Natural Earth", transform=ax.transAxes, ha="center", va="top", fontsize=9,
            color="#555555")
    out = ROOT / "output" / "map_europe_lau.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    print(cov.loc[cov["with_source"] > 0].to_string())
    print(f"population covered on the 1 km grids (dataset scope, UK and outer regions included): {grid_share:.1%} "
          f"of {pop_scope / 1e6:.0f} M")
    print(f"population with an original (sourced) value: {grid_original:.1%}")
    print(f"population on the Eurostat fallback: {eu_share:.1%}")
    print(f"surface covered (area-weighted, dataset scope): {area_covered:.1%}")
    print(f"surface with an original (sourced) value: {area_original:.1%}")
    write_readme_progress(area_original, grid_original)
    print("written:", out)


if __name__ == "__main__":
    main()

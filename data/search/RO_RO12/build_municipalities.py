"""Build the RO12 (Centru) municipality list = GISCO LAU 2021 units inside NUTS 2 RO12.

RO12 covers the counties Alba (RO121), Brasov (RO122), Covasna (RO123), Harghita
(RO124), Mures (RO125), Sibiu (RO126).  The Romanian LAU_IDs are SIRUTA codes and
do not encode the county, so the region has to be built by a spatial join.

Inputs (not in the repository):
  * GISCO LAU 2021 shapefile, LAU_RG_01M_2021_4326.shp
    https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units/local-administrative-units
  * GISCO NUTS 2021 level 3 GeoJSON
    https://gisco-services.ec.europa.eu/distribution/v2/nuts/nuts-2021-files.html
      NUTS_RG_01M_2021_4326_LEVL_3.geojson

Each LAU is assigned to a county by its representative point (an `intersects`
join also catches 79 neighbouring units that only touch the region outline).

Run:  python data/search/RO_RO12/build_municipalities.py
"""
import geopandas as gpd

LAU = "/home/davitens/Documents/phd/repos/source_dataset/data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp"
NUTS3 = "/tmp/opencode/ro12/nuts3.geojson"
OUT = "data/search/RO_RO12/municipalities.csv"
COUNTIES = ["RO121", "RO122", "RO123", "RO124", "RO125", "RO126"]

nuts = gpd.read_file(NUTS3)
nuts = nuts[nuts["NUTS_ID"].isin(COUNTIES)][["NUTS_ID", "NAME_LATN", "geometry"]]

lau = gpd.read_file(LAU)
lau = lau[lau["CNTR_CODE"] == "RO"].copy()
lau["geometry"] = lau.representative_point()          # centroid join
j = gpd.sjoin(lau, nuts, predicate="within", how="left")

j = j.drop(columns=["geometry", "index_right"])
j = j.rename(columns={"NUTS_ID": "county_code", "NAME_LATN": "county"})
j = j[j["county_code"].notna()]
j = j[["CNTR_CODE", "LAU_ID", "LAU_NAME", "POP_2021", "county_code", "county"]]
j = j.sort_values(["county_code", "POP_2021"], ascending=[True, False])
j.to_csv(OUT, index=False)

print(len(j), "LAU units,", int(j["POP_2021"].sum()), "people")
print(j.groupby("county")["POP_2021"].agg(["count", "sum"]))

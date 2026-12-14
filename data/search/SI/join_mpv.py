"""Join NLZOH/NIJZ drinking-water monitoring supply areas (mpv.si, 2025) to
GURS municipalities via the recorded sampling-point coordinates (D96/TM, x=N, y=E).
Point-in-polygon only: no buffers, no interpolation."""
import re
import pandas as pd
import geopandas as gpd
from pyproj import Transformer

d = pd.read_excel('mpv2025.xlsx', dtype=str)
d = d[d['OO ID'].notna()].copy()

def parse(s):
    if not isinstance(s, str):
        return (None, None)
    m = re.findall(r'[xy]=([0-9.]+)', s)
    if len(m) != 2:
        return (None, None)
    return (float(m[0]), float(m[1]))

d[['nx', 'ey']] = d['Koordinate'].apply(lambda s: pd.Series(parse(s)))
d = d.dropna(subset=['nx', 'ey'])

t = Transformer.from_crs('EPSG:3794', 'EPSG:4326', always_xy=True)
lon, lat = t.transform(d['ey'].values, d['nx'].values)
pts = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(lon, lat), crs='EPSG:4326')

lau = gpd.read_file('../../../data/raw/gisco_lau/LAU_RG_01M_2021_4326.shp', where="CNTR_CODE='SI'")
lau = lau.to_crs('EPSG:4326')[['LAU_ID', 'LAU_NAME', 'POP_2021', 'geometry']]

j = gpd.sjoin(pts, lau, how='left', predicate='within')
j = j.drop(columns=['index_right'])
print('sites:', len(pts), 'matched:', j['LAU_ID'].notna().sum())

# per (supply area, municipality): how many sampling points
area_cols = ['OO ID', 'Območje', 'Upravljavec', 'Vodovod', 'Uporabnikov', 'Izvor']
j['Uporabnikov'] = pd.to_numeric(j['Uporabnikov'], errors='coerce')
a = (j.groupby(area_cols + ['LAU_ID', 'LAU_NAME'], dropna=False)
       .size().rename('n_sites').reset_index())
a.to_csv('area_municipality_2025.csv', index=False)
print('area-municipality pairs:', len(a))
print('municipalities with >=1 area:', a['LAU_ID'].nunique())
a.to_csv('area_municipality_2025.csv', index=False)
print(a.head(20).to_string())

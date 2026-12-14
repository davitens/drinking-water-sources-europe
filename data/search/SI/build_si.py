"""Build data/search/SI.csv: main drinking-water source per Slovenian municipality.

Primary dataset: NLZOH/NIJZ national drinking-water monitoring (Monitoring pitne vode,
mpv.si), results file 2025. Each supply area ("oskrbovalno območje", OO) carries the
register's own water-source type ("Izvor"), the number of users and the coordinates of
its sampling points (D96/TM). A supply area is attributed to a municipality when its
sampling points fall inside the LAU polygon (point-in-polygon, no buffers).
"""
import re, json
import pandas as pd
import geopandas as gpd
from pyproj import Transformer

SRC_URL = "https://mpv.si/rezultati"
SRC_NAME = "NLZOH/NIJZ — Monitoring pitne vode, rezultati 2025 (mpv.si)"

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
j = gpd.sjoin(pts, lau, how='inner', predicate='within')

per = (j.groupby(['LAU_ID', 'LAU_NAME', 'OO ID', 'Območje', 'Upravljavec', 'Izvor'], dropna=False)
         .size().rename('n_sites').reset_index())
per['Uporabnikov'] = pd.to_numeric(
    per.merge(j[['OO ID', 'Uporabnikov']].drop_duplicates('OO ID'), on='OO ID', how='left')['Uporabnikov'],
    errors='coerce')
area_treat = d.drop_duplicates('OO ID').set_index('OO ID')['Priprava'].to_dict()
per['Priprava'] = per['OO ID'].map(area_treat)
per.to_csv('SIlper_municipality_area.csv', index=False)

BUCKET = {
    'Podzemna - brez vpliva površinske vode': 'GW',
    'pod vplivom površinske vode': 'GWSI',
    'Izviri podzemne vode s površinskim dotokom': 'SPRIN',
    'nedoločeno': 'UNK',
}
per['bucket'] = per['Izvor'].map(BUCKET)

rows = []
for (lid, lname), g in per.groupby(['LAU_ID', 'LAU_NAME']):
    g = g.sort_values('n_sites', ascending=False)
    top = g.iloc[0]
    shares = g.groupby('bucket')['n_sites'].sum()
    ushares = g.groupby('bucket')['Uporabnikov'].sum()
    rows.append(dict(lau_id=lid, municipality=lname,
                     n_areas=len(g), sites=int(g['n_sites'].sum()),
                     top_area=top['Območje'], top_operator=top['Upravljavec'],
                     top_bucket=top['bucket'], top_users=top['Uporabnikov'],
                     top_treat=top['Priprava'],
                     site_share=json.dumps({k: int(v) for k, v in shares.items()}, ensure_ascii=False),
                     user_share=json.dumps({k: float(v) for k, v in ushares.items()}, ensure_ascii=False),
                     areas='; '.join(f"{r['Območje']} [{r['bucket']}]" for _, r in g.iterrows())))
summ = pd.DataFrame(rows)
summ.to_csv('SI_municipality_summary.csv', index=False)
print(summ['top_bucket'].value_counts().to_string())
print()
print(summ[summ.top_bucket != 'GW'][['municipality', 'top_area', 'top_operator', 'top_bucket', 'n_areas']].to_string())

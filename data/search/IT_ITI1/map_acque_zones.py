import json, csv, os
from shapely.geometry import Polygon
from shapely import wkt

d = json.load(open('/tmp/opencode/iti1/acque_comuni.json'))
feats = [f for f in d['features'] if f.get('geometry') and f['geometry'].get('rings')]
print('comuni with geom', len(feats))

com = {}
for f in feats:
    rings = f['geometry']['rings']
    try:
        geom = Polygon(rings[0], rings[1:])
        if not geom.is_valid:
            geom = geom.buffer(0)
    except Exception:
        continue
    if not geom.is_valid or geom.is_empty:
        continue
    com[f['attributes']['DENOM']] = {'istat': f['attributes']['CODICE_ISTAT'], 'geom': geom}

if not os.path.exists('/tmp/opencode/iti1/acque_zone_geom.json'):
    z = json.load(open('/tmp/opencode/iti1/acque_zones.csv') and open('/dev/null')) if False else None

rows = []
import urllib.request
zones = json.loads(urllib.request.urlopen(urllib.request.Request(
    'https://qualita.acque.net/portaleutentiallacci/server/appservices/ApplicationWS.asmx/GetBasins',
    data=b'{}', headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode())['d']['Rows']
zpoly = []
for z in zones:
    try:
        zpoly.append((z['CODICE'], z['DENOM'], wkt.loads(z['SHAPE']['WKT'])))
    except Exception as e:
        print('skip', z['CODICE'], e)
print('zones', len(zpoly))

for name, c in sorted(com.items()):
    overlapping = []
    for code, denom, g in zpoly:
        try:
            a = c['geom'].intersection(g).area
        except Exception:
            continue
        if a > 0:
            overlapping.append((a, code, denom))
    overlapping.sort(reverse=True)
    rows.append({'comune': name, 'istat': c['istat'], 'n_zones': len(overlapping),
                 'main_code': overlapping[0][1] if overlapping else '',
                 'main_denom': overlapping[0][2] if overlapping else '',
                 'main_share': round(overlapping[0][0] / c['geom'].area, 3) if overlapping else '',
                 'zones': '|'.join(f'{c2}:{d2}:{round(a / c["geom"].area, 3)}' for a, c2, d2 in overlapping)})

with open('/tmp/opencode/iti1/acque_comune_zones.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print('written', len(rows))

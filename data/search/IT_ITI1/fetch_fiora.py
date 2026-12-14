import json, re, time, urllib.parse, urllib.request, csv
from concurrent.futures import ThreadPoolExecutor

KML = open('/tmp/opencode/iti1/fiora.kml', encoding='utf-8', errors='replace').read()
pm = re.findall(r'<Placemark>(.*?)</Placemark>', KML, re.S)
sec = '301977fe4f'
UA = 'Mozilla/5.0 Chrome/120'

def zid_of(p):
    m = re.search(r'<description>\s*<!\[CDATA\[\s*(\w+)', p, re.S)
    return m.group(1).strip() if m else ''

items = []
for p in pm:
    name = re.search(r'<name>(.*?)</name>', p, re.S)
    items.append((name.group(1).strip() if name else '', zid_of(p)))

def get(item):
    name, zid = item
    data = urllib.parse.urlencode({'action': 'get_info_layer', 'security': sec, 'id_layer': zid}).encode()
    req = urllib.request.Request('https://www.fiora.it/wp-admin/admin-ajax.php', data=data,
                                 headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode())
        html = d.get('data') or ''
    except Exception as e:
        html = ''
    m = re.search(r'<strong>(.*?)</strong><br>(.*?)</center>', html, re.S)
    comune = m.group(1).strip() if m else ''
    zona = m.group(2).strip() if m else ''
    md = re.search(r'Descrizione del sistema idrico</strong><br>(.*?)</p>', html, re.S)
    descr = re.sub(r'\s+', ' ', md.group(1)).strip() if md else ''
    return {'id': zid, 'placemark': name, 'comune': comune, 'zona': zona, 'descrizione': descr}

rows = []
with ThreadPoolExecutor(max_workers=8) as ex:
    for r in ex.map(get, items):
        rows.append(r)

with open('/tmp/opencode/iti1/fiora_zones.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'placemark', 'comune', 'zona', 'descrizione'])
    w.writeheader()
    w.writerows(rows)

print('zones', len(rows), 'with descr', sum(1 for r in rows if r['descrizione']))
import collections
c = collections.Counter(r['comune'] for r in rows)
print('comuni', len(c))
print(c.most_common(20))

import json, urllib.request, csv, re, time
from concurrent.futures import ThreadPoolExecutor

BASE = 'https://qualita.acque.net/portaleutentiallacci/server/appservices/ApplicationWS.asmx/'
UA = 'Mozilla/5.0'

def post(ep, payload):
    req = urllib.request.Request(BASE + ep, data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json', 'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

b = post('GetBasins', {})
rows = b['d']['Rows']
print('zones', len(rows))

def get(z):
    try:
        d = post('GetRISDescription', {'idgis': z['IDGIS']})
        html = d.get('d') or ''
    except Exception as e:
        html = ''
    t = re.sub('<[^>]+>', '\n', html)
    t = re.sub(r'\n\s*\n+', '\n', t).strip()
    return z['CODICE'], z['DENOM'], t

out = []
with ThreadPoolExecutor(max_workers=6) as ex:
    for code, denom, text in ex.map(get, rows):
        m = re.search(r"Origine e metodo di produzione dell[’']acqua\s*\n(.*?)(?:\nFrequenza|\Z)", text, re.S)
        origine = re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
        m2 = re.search(r'serviti circa ([\d\.]+) utenti', text)
        utenti = m2.group(1) if m2 else ''
        out.append({'codice': code, 'denom': denom, 'utenti': utenti, 'origine': origine, 'full': text})
        print(code, denom, '|', utenti, '|', origine[:110], flush=True)

with open('/tmp/opencode/iti1/acque_zones.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['codice', 'denom', 'utenti', 'origine', 'full'])
    w.writeheader()
    w.writerows(out)
print('done', len(out), 'with origine', sum(1 for o in out if o['origine']))

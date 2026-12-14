import csv, json, re, html, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

mun = list(csv.DictReader(open('/home/davitens/Documents/phd/repos/source_dataset-it-iti1/data/search/IT_ITI1/municipalities.csv', encoding='utf-8')))
UA = 'Mozilla/5.0 (X11; Linux x86_64) Chrome/120'


def get(m):
    url = 'https://www.publiacqua.it/ajax/qualita/get/scheda?' + urllib.parse.urlencode(
        {'comune': m['LAU_NAME'], 'indirizzo': ''})
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'X-Requested-With': 'XMLHttpRequest'})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            d = json.loads(r.read().decode())
    except Exception as e:
        return m['LAU_ID'], m['LAU_NAME'], '', '', ''
    code = d.get('code') or ''
    s = d.get('scheda') or ''
    mm = re.search(r'<div class="annotazioni">(.*?)</div>', s, re.S)
    txt = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', mm.group(1)))).strip() if mm else ''
    txt = re.sub(r'\s*\*\s*Clicca qui.*$', '', txt)
    return m['LAU_ID'], m['LAU_NAME'], code, d.get('comune') or '', txt


rows = []
with ThreadPoolExecutor(max_workers=6) as ex:
    for r in ex.map(get, mun):
        rows.append(r)
        if r[2]:
            print(r[0], r[1], '|', r[2], '|', r[4][:80], flush=True)

with open('/tmp/opencode/iti1/publiacqua_ajax.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['lau_id', 'name', 'code', 'comune', 'annotazioni'])
    w.writerows(rows)
print('publiacqua comuni', sum(1 for r in rows if r[2]))

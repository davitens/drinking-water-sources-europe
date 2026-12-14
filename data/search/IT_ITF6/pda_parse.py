#!/usr/bin/env python3
"""Parse the per-comune spring/well tables of the ARRICAL Piano d'Ambito
Allegato A1-A5 (text extracted from Allegati_A1-A5.pdf with pdftotext -layout)."""
import re, json, sys

LINES = open('Allegati_A1-A5.txt (pdftotext -layout output)', encoding='utf-8').read().split('\n')

def num(s):
    s = s.strip().replace('.', '').replace(',', '.')
    if not s or s == 'N.D.':
        return None
    try:
        return float(s)
    except ValueError:
        return None

# a row: optional index, NAME, then 1-3 numeric-ish tokens
ROW = re.compile(r'^\s*(\d{1,3})?\s+([A-ZÀ-Ü][A-ZÀ-Ü\.\'’ ()/-]{2,60}?)\s{1,}((?:N\.D\.|[\d\.]+(?:,\d+)?)(?:\s+(?:N\.D\.|[\d\.]+(?:,\d+)?)){0,2})\s*$')

def parse(start, end, kind, area):
    out = {}
    for ln in LINES[start-1:end]:
        if not ln.strip() or 'COMUNE' in ln or 'Tabella' in ln or 'Area ' in ln:
            continue
        m = ROW.match(ln)
        if not m:
            continue
        name = re.sub(r'\s+', ' ', m.group(2)).strip()
        vals = m.group(3).split()
        parsed = [num(v) for v in vals]
        if kind == 'sorgenti' and len(parsed) == 3:
            count, q, vol = parsed
        elif kind in ('pozzi', 'sorgenti') and len(parsed) == 2:
            count, vol = parsed
        elif kind == 'sorgenti' and len(parsed) == 1:
            count, vol = None, parsed[0]
        else:
            continue
        out[name] = {'area': area, 'count': count, 'vol': vol}
    return out

blocks = [
    ('sorgenti', 'CS', 54, 156),
    ('pozzi',    'CS', 266, 358),
    ('sorgenti', 'RC', 2526, 2594),
    ('pozzi',    'RC', 2679, 2773),
    ('sorgenti', 'CZ', 4239, 4300),
    ('pozzi',    'CZ', 4440, 4490),
    ('sorgenti', 'VV', 5867, 5901),
    ('pozzi',    'VV', 6036, 6072),
    ('sorgenti', 'KR', 7229, 7240),
]

data = {}
for kind, area, s, e in blocks:
    got = parse(s, e, kind, area)
    for k, v in got.items():
        d = data.setdefault(k, {'area': area, 'sorg_n': 0, 'sorg_vol': 0.0, 'pozz_n': 0, 'pozz_vol': 0.0})
        if kind == 'sorgenti':
            d['sorg_n'] += int(v['count'] or 0)
            d['sorg_vol'] += v['vol'] or 0.0
        else:
            d['pozz_n'] += int(v['count'] or 0)
            d['pozz_vol'] += v['vol'] or 0.0

json.dump(data, open('/tmp/opencode/itf6/pda_assets.json', 'w'), indent=1)
print(len(data), 'comuni parsed')
for k in sorted(data, key=lambda k: -(data[k]['sorg_vol'] + data[k]['pozz_vol']))[:15]:
    print(k, data[k])

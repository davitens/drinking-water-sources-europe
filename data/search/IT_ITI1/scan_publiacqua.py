import csv, os, re, sys, time, unicodedata
import urllib.request, urllib.error

rows = list(csv.DictReader(open('/home/davitens/Documents/phd/repos/source_dataset-it-iti1/data/search/IT_ITI1/municipalities.csv')))
os.makedirs('/tmp/opencode/iti1/publiacqua', exist_ok=True)

def slug(name):
    n = name.lower()
    n = n.replace("'", "").replace("\u2019", "")
    n = re.sub(r'\s+', '-', n.strip())
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode()
    return n

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
out = []
for r in rows:
    name = r['LAU_NAME']
    s = slug(name)
    url = f'https://www.publiacqua.it/qualita/{s}'
    code = 0
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'it-IT,it'})
        with urllib.request.urlopen(req, timeout=40) as resp:
            code = resp.status
            body = resp.read()
        if code == 200:
            open(f'/tmp/opencode/iti1/publiacqua/{r["LAU_ID"]}.html', 'wb').write(body)
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        code = -1
    out.append((r['LAU_ID'], name, s, code))
    print(r['LAU_ID'], name, s, code, flush=True)
    time.sleep(0.25)

with open('/tmp/opencode/iti1/publiacqua_scan.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['lau_id', 'name', 'slug', 'http'])
    w.writerows(out)
print('200s:', sum(1 for o in out if o[3] == 200))

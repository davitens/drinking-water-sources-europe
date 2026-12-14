import csv, re, unicodedata, collections, json

BASE = '/home/davitens/Documents/phd/repos/source_dataset-it-iti1/data/search/IT_ITI1/'
mun = list(csv.DictReader(open(BASE + 'municipalities.csv', encoding='utf-8')))


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = s.replace("'", '').replace('\u2019', '')
    return re.sub(r'[^a-z]', '', s)


by_norm = collections.defaultdict(list)
for m in mun:
    by_norm[norm(m['LAU_NAME'])].append(m)


def lookup(name, alias=None):
    key = alias or name
    k = norm(key)
    if k in by_norm:
        return by_norm[k][0]['LAU_ID'], by_norm[k][0]['LAU_NAME']
    return None, None


pub = {}
for r in csv.DictReader(open('/tmp/opencode/iti1/publiacqua_scan.csv', encoding='utf-8')):
    if r['http'] in ('200', '403'):
        pub[r['lau_id']] = r['name']
for r in csv.DictReader(open('/tmp/opencode/iti1/publiacqua_ajax.csv', encoding='utf-8')):
    if r['code']:
        pub[r['lau_id']] = r['name']

ACQUE = ["Altopascio","Bientina","Buggiano","Buti","Calci","Calcinaia","Capannoli","Capannori",
"Capraia e Limite","Casciana Terme Lari","Cascina","Castelfiorentino","Castelfranco di Sotto",
"Cerreto Guidi","Certaldo","Chiesina Uzzanese","Chianni","Crespina Lorenzana","Empoli","Fauglia",
"Fucecchio","Gambassi Terme","Lajatico","Lamporecchio","Larciano","Marliana","Massa e Cozzile",
"Monsummano Terme","Montaione","Montecarlo","Montecatini-Terme","Montelupo Fiorentino","Montespertoli",
"Montopoli in Val d'Arno","Palaia","Peccioli","Pescia","Pieve a Nievole","Pisa","Poggibonsi","Ponsacco",
"Ponte Buggianese","Pontedera","Porcari","San Gimignano","San Giuliano Terme","San Miniato",
"Santa Croce sull'Arno","Santa Maria a Monte","Terricciola","Uzzano","Vecchiano","Vicopisano",
"Villa Basilica","Vinci"]
acque = {}
for n in ACQUE:
    lid, nm = lookup(n)
    if lid:
        acque[lid] = nm
    else:
        print('ACQUE NOT FOUND', n)

NA = """SANSEPOLCRO ANGHIARI AREZZO BADIA_TEDALDA BIBBIENA BUCINE CAPOLONA CAPRESE_MICHELANGELO CASTEL_FOCOGNANO
CASTEL_SAN_NICCOLO CASTIGLION_FIBOCCHI CASTIGLION_FIORENTINO CHIANCIANO_TERME CHITIGNANO CHIUSI
CHIUSI_DELLA_VERNA CIVITELLA_IN_VAL_DI_CHIANA CORTONA FOIANO_DELLA_CHIANA LATERINA LUCIGNANO
MARCIANO_DELLA_CHIANA MONTE_SAN_SAVINO MONTEMIGNAIO MONTEPULCIANO MONTERCHI ORTIGNANO_RAGGIOLO
PERGINE_VALDARNO PIEVE_SANTO_STEFANO POPPI PRATOVECCHIO_SANSEPOLCRO SESTINO SINALUNGA STIA SUBBIANO
TALLA TORRITA_DI_SIENA""".replace("\n"," ").split()
ALIAS = {
    'CASTEL_SAN_NICCOLO': 'Castel San Niccolò',
    'CIVITELLA_IN_VAL_DI_CHIANA': 'Civitella in Val di Chiana',
    'MONTE_SAN_SAVINO': 'Monte San Savino',
    'PERGINE_VALDARNO': 'Laterina Pergine Valdarno',
    'LATERINA': 'Laterina Pergine Valdarno',
    'PRATOVECCHIO_SANSEPOLCRO': 'Pratovecchio Stia',
    'STIA': 'Pratovecchio Stia',
}
nuove = {}
for n in NA:
    lid, nm = lookup(n, ALIAS.get(n))
    if lid:
        nuove[lid] = nm
    else:
        print('NA NOT FOUND', n, ALIAS.get(n))

ASA = {'Bibbona', 'Campiglia Marittima', "Campo nell'Elba", 'Capoliveri', 'Capraia Isola',
       'Casale Marittimo', 'Castagneto Carducci', 'Castellina Marittima', 'Castelnuovo di Val di Cecina',
       'Cecina', 'Collesalvetti', 'Guardistallo', 'Livorno', 'Marciana', 'Marciana Marina',
       'Montecatini Val di Cecina', 'Montescudaio', 'Monteverdi Marittimo', 'Orciano Pisano',
       'Piombino', 'Pomarance', 'Porto Azzurro', 'Portoferraio', 'Radicondoli', 'Rio',
       'Riparbella', 'Rosignano Marittimo', 'San Vincenzo', 'Santa Luce',
       'Sassetta', 'Suvereto', 'Volterra'}
asa = {}
for n in ASA:
    lid, nm = lookup(n)
    if lid:
        asa[lid] = nm
    else:
        print('ASA NOT FOUND', n)

fiora = {}
for r in csv.DictReader(open('/tmp/opencode/iti1/fiora_zones.csv', encoding='utf-8')):
    c = r['comune']
    if c:
        lid, nm = lookup(c)
        if lid:
            fiora[lid] = nm
        else:
            print('FIORA NOT FOUND', c)
fiora[lookup('Siena')[0]] = 'Siena'

gaiac = {}
for m in mun:
    p = m['LAU_ID'][:3]
    if p == '045' and m['LAU_NAME'] != 'Zeri':
        gaiac[m['LAU_ID']] = m['LAU_NAME']
for m in mun:
    if m['LAU_ID'][:3] == '046' and m['LAU_NAME'] not in {'Lucca', 'Capannori', 'Porcari', 'Altopascio',
                                                          'Montecarlo', 'Villa Basilica'}:
        gaiac[m['LAU_ID']] = m['LAU_NAME']
for nm in ('Abetone Cutigliano', 'San Marcello Piteglio'):
    lid, nm2 = lookup(nm)
    gaiac[lid] = nm2

geal = {}
lid, nm = lookup('Lucca')
geal[lid] = nm

assign = {}
for src, d in (('Publiacqua', pub), ('Acque', acque), ('Nuove Acque', nuove), ('Fiora', fiora),
               ('ASA', asa), ('Gaia', gaiac), ('Geal', geal)):
    for lid in d:
        assign.setdefault(lid, src)

print(len(pub), len(acque), len(nuove), len(fiora), len(asa), len(gaiac), len(geal))
print(collections.Counter(assign.values()), 'assigned', len(assign), 'of', len(mun))
missing = [m for m in mun if m['LAU_ID'] not in assign]
print('UNASSIGNED (%d):' % len(missing))
for m in missing:
    print('  ', m['LAU_ID'], m['LAU_NAME'], int(float(m['POP_2021'])))
json.dump({'assign': assign, 'pub': pub}, open('/tmp/opencode/iti1/assign.json', 'w'))

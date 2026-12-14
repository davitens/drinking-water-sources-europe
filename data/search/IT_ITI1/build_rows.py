import csv, json, re, collections, unicodedata
from pub_table import PUB

BASE = '/home/davitens/Documents/phd/repos/source_dataset-it-iti1/data/search/IT_ITI1/'
mun = list(csv.DictReader(open(BASE + 'municipalities.csv', encoding='utf-8')))
bylid = {m['LAU_ID']: m for m in mun}
pop = {m['LAU_ID']: (int(float(m['POP_2021'])) if m['POP_2021'] else '') for m in mun}
assign = json.load(open('/tmp/opencode/iti1/assign.json'))['assign']
assign['053013'] = 'Fiora'
assign.setdefault('051002', 'Nuove Acque')


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', s.replace("'", ''))


# ---------------- Publiacqua ----------------
legacy = {}
import glob, os
for f in glob.glob('/tmp/opencode/iti1/publiacqua/*.html'):
    lid = os.path.basename(f)[:-5]
    h = open(f, encoding='utf-8', errors='replace').read()
    i = h.find('Link sito web')
    seg = h[:i] if i > 0 else h
    m = re.search(r'property="content:encoded">(.*?)</div>', seg, re.S)
    if m:
        import html as H
        txt = H.unescape(re.sub('<[^>]+>', ' ', m.group(1)))
        legacy[lid] = re.sub(r'\s+', ' ', txt).strip()
    else:
        legacy[lid] = ''

ajax = {}
for r in csv.DictReader(open('/tmp/opencode/iti1/publiacqua_ajax.csv', encoding='utf-8')):
    if r['code']:
        ajax[r['lau_id']] = r['annotazioni']

pub_ids = set(ajax) | {k for k, v in legacy.items() if v}
PUB_SLUG = {r['lau_id']: r['slug'] for r in csv.DictReader(open('/tmp/opencode/iti1/publiacqua_scan.csv', encoding='utf-8'))}
print('publiacqua with evidence', len(pub_ids))

SURF = ['fiume', 'invaso', 'lago', 'torrente', 'diga', 'canale', 'acque superficiali']
GROUND = ['pozzo', 'pozzi', 'sorgent', 'falda', 'galleria']


def classify_pub(text):
    t = text.lower()
    s = [k for k in SURF if k in t]
    g = [k for k in GROUND if k in t]
    return s, g


def pub_row(lid):
    text = legacy.get(lid) or ajax.get(lid) or ''
    t = text.lower()
    s, g = classify_pub(text)
    notes = ''
    cat = ''
    if not text:
        return '', '', '', 'no narrative'
    if 'circa il 90%' in t:
        cat, conf = 'Surface water', 'high'
        ev = ("Publiacqua: 'The water supply of the municipality of Florence is ensured for about 90% by the "
              "Anconella plant, which makes the water of the Arno river drinkable; the Mantignano plant also treats "
              "Arno water and serves the remaining 10% of the municipal territory.' [L'approvvigionamento idrico nel "
              "comune di Firenze è assicurato per circa il 90% dall'impianto dell'Anconella, che rende potabile "
              "l'acqua del fiume Arno ... anche l'impianto di Mantignano tratta l'acqua dell'Arno e serve il rimanente "
              "10% circa del territorio comunale]")
        return cat, conf, ev, 'whole-municipality statement; small springs at Cercina and wells at San Donnino'
    if lid == '100005':  # Prato
        return ('Surface water', 'medium',
                "Publiacqua's 2025 sustainability report: 'While the Arno river remains the primary source of supply, "
                "in recent years significant investments have been made to increase abstraction from the Prato "
                "aquifer, in order to give the system redundancy and preserve the stored resource of Lake Bilancino.' "
                "[Pur restando il fiume Arno la fonte primaria di approvvigionamento, da alcuni anni sono stati "
                "effettuati investimenti significativi per incrementare il prelievo dalla falda pratese]",
                'utility report for the Prato system; the Arno/Bilancino surface system is called the primary source')
    if lid == '048024':  # Lastra a Signa
        return ('Mixed', 'low',
                "Publiacqua's zone sheet for Lastra a Signa: 'The supply zone is served by the Marzoppina, Pesa Nuova "
                "and Mantignano treatment plants.' [La zona di approvvigionamento è servita dagli impianti di "
                "potabilizzazione Marzoppina, Pesa Nuova e Mantignano] The sheet does not name the raw water; the "
                "same operator's Florence and Scandicci sheets describe Mantignano as an Arno-water plant and "
                "Marzoppina as a wellfield.",
                'plant-level only; category inferred from the operator\'s descriptions of the same plants elsewhere')
    if lid == '048033':  # Pontassieve
        return ('needs check', '', "Publiacqua's zone sheet: 'The supply zone is fed by the Pontassieve plant.' "
                "[La zona di approvvigionamento è alimentata dall'impianto di Pontassieve] The sheet does not say "
                "whether the raw water is ground or surface water.", 'plant named, kind not stated')
    if 'anconella' in t or 'fiume arno' in t:
        if g and not lid == '048044':
            cat = 'Mixed'
        else:
            cat = 'Surface water'
        conf = 'medium'
    elif 'bilancino' in t or 'laghi di fabbrica' in t:
        cat, conf = 'Surface water', 'medium'
    elif 'torrente' in t and not g:
        cat, conf = 'Surface water', 'medium'
    elif s and g:
        cat, conf = 'Mixed', 'medium'
    elif g:
        cat, conf = 'Groundwater', 'medium'
    elif s:
        cat, conf = 'Surface water', 'medium'
    else:
        cat, conf = '', ''
    return cat, conf, text, ''


# ---------------- Acque ----------------
acq_zones = {r['codice']: r for r in csv.DictReader(open('/tmp/opencode/iti1/acque_zones.csv', encoding='utf-8'))}
acq_map = list(csv.DictReader(open('/tmp/opencode/iti1/acque_comune_zones.csv', encoding='utf-8')))
acq_by_norm = {norm(r['comune']): r for r in acq_map}


def kind_of(origine):
    m = re.search(r'prevalentemente da ([^.]*)\.', origine or '')
    if not m:
        return ''
    p = m.group(1)
    if 'sotterranea' in p:
        return 'G'
    if 'superficiale' in p:
        return 'S'
    return ''


def acque_row(lid):
    name = bylid[lid]['LAU_NAME']
    r = acq_by_norm.get(norm(name))
    if not r or not r['main_code']:
        return '', '', '', 'no zone'
    zs = []
    for part in r['zones'].split('|'):
        code, denom, share = part.split(':')
        share = float(share)
        if share < 0.05:
            continue
        z = acq_zones.get(code, {})
        zs.append((code, denom, share, kind_of(z.get('origine', '')), z.get('origine', '')))
    kinds = {k for _, _, _, k, _ in zs if k}
    main = zs[0]
    if not kinds:
        return '', '', '', 'no origin text'
    if kinds == {'G'}:
        cat = 'Groundwater'
    elif kinds == {'S'}:
        cat = 'Surface water'
    else:
        cat = 'Mixed'
    conf = 'high' if len(zs) == 1 else 'medium'
    phrases = {'G': 'prevalently groundwater from wells or springs',
               'S': 'prevalently surface water from a river or lake'}
    ng = sum(1 for z in zs if z[3] == 'G')
    ns = sum(1 for z in zs if z[3] == 'S')
    ev = ("Acque S.p.A.'s data sheet for the homogeneous supply zone " + main[0] + " (" + main[1] +
          ") says the resource distributed in that zone is '" + phrases.get(main[3], 'of unstated origin') +
          "'. The municipality lies in " + str(len(zs)) + " of Acque's supply zones, the largest covering " +
          str(round(main[2] * 100)) + "% of its area" +
          ("; in the operator's sheet " + str(ng) + " are described as groundwater and " + str(ns) + " as surface water."
           if len(zs) > 1 else '.'))
    notes = ("supply-zone geometry from Acque's public zone map; the origin text is the operator's own "
             "per-zone data sheet")
    return cat, conf, ev, notes


# ---------------- Fiora ----------------
fz = collections.defaultdict(list)
for r in csv.DictReader(open('/tmp/opencode/iti1/fiora_zones.csv', encoding='utf-8')):
    c = r['comune']
    if c:
        fz[norm(c)].append(r)


def fiora_parse(d):
    dl = d.lower()
    comp = {'gw': [], 'sw': [], 'unknown': []}
    for name, en in (('fiora', 'the Fiora adduction main (springs of Santa Fiora on Monte Amiata)'),
                     ('vivo', 'the Vivo adduction main (Ermicciolo spring at Vivo d\'Orcia)'),
                     ('arbure', "the Arbure adduction main (Arbure and Bugnano springs at Castel del Piano)")):
        if 'dorsale di adduzione ' + name in dl:
            comp['gw'].append(en)
    loc = re.search(r'fonti locali costituit[ie] da ([a-zà-ù, ]+?)\.', dl)
    if loc:
        x = loc.group(1)
        if 'sorgenti' in x:
            comp['gw'].append('local springs')
        if 'pozzi' in x:
            comp['gw'].append('local wells')
        if 'invasi' in x:
            comp['sw'].append('local reservoirs')
    if 'dissalatore' in dl:
        comp['sw'] = []
        comp['gw'] = []
        comp['des'] = True
    if 'adduttrici gestite da altro ente' in dl:
        comp['unknown'].append('adduction mains managed by another body')
    return comp


def fiora_kind(d):
    c = fiora_parse(d)
    if c.get('des'):
        return 'D'
    if c['sw'] and c['gw']:
        return 'M'
    if c['sw']:
        return 'S'
    if c['gw']:
        return 'G'
    return ''


def fiora_row(lid):
    name = bylid[lid]['LAU_NAME']
    rows = [r for r in fz.get(norm(name), []) if r['descrizione'] and r['descrizione'].strip() != '#N/A']
    if not rows:
        return '', '', '', 'no zone text'
    kinds = [fiora_kind(r['descrizione']) for r in rows]
    ks = {k for k in kinds if k}
    if ks == {'D'}:
        cat = 'Desalinated seawater'
    elif ks == {'G'}:
        cat = 'Groundwater'
    elif ks == {'S'}:
        cat = 'Surface water'
    else:
        cat = 'Mixed'
    main = rows[0]
    c = fiora_parse(main['descrizione'])
    parts = []
    if c.get('des'):
        where = 'Cala Maestra' if 'maestra' in main['descrizione'].lower() else 'Giglio Porto'
        parts.append(f"a seawater desalination plant near {where}")
    parts += c['gw'] + c['sw'] + c['unknown']
    if len(parts) == 1:
        feed = parts[0]
    else:
        feed = ', '.join(parts[:-1]) + ' and ' + parts[-1]
    ev = (f"Acquedotto del Fiora's data sheet for the supply zone '{main['zona']}' ({name}) states that the water "
          f"system is fed by {feed}. " +
          (f"All {len(rows)} supply zones of the municipality in AdF's map are spring- or well-fed."
           if cat == 'Groundwater' else
           f"The municipality has {len(rows)} supply zones in AdF's map: "
           f"{sum(1 for k in kinds if k == 'G')} exclusively spring- or well-fed and "
           f"{sum(1 for k in kinds if k in ('M', 'S', 'D'))} with a surface-water or desalinated component."
           if cat == 'Mixed' else
           f"The municipality has {len(rows)} supply zones in AdF's map, all of them fed by the sea."
           if cat == 'Desalinated seawater' else ''))
    conf = 'high' if len(rows) == 1 else 'medium'
    notes = ("zone sheet from AdF's quality map (zone name quoted); the Fiora, Vivo and Arbure adduction mains carry "
             "spring water from the Monte Amiata aquifer, so they count as groundwater")
    return cat, conf, ev, notes


# ---------------- Nuove Acque, ASA, Gaia, Geal ----------------
NA_SURFACE = {'051002': 'Arezzo'}
NA_EV_SURF = ("TTV (23 January 2025) on the PFAS sampling in Arezzo: 'the public fountain where the sample was "
              "taken is, like the whole of the Arezzo distribution network, fed with water from Montedoglio' "
              "[il fontanello pubblico dove è stato raccolto il campione è, come tutta la rete di distribuzione "
              "aretina, alimentato dall'acqua di Montedoglio]. Nuove Acque buys the raw water from EAUT, the body "
              "that manages the Montedoglio reservoir.")
NA_EV_MIX = ("Nuove Acque's 2025 annual report: 'the 374 aqueduct systems are fed by 306 wells (19.6% of the volumes "
             "put into the network) and 580 springs (10.6%); the remaining 69.8% of the treated volumes come from 15 "
             "surface intakes ... and from 2 other adduction systems (the Vivo aqueduct and the Montedoglio dam)' "
             "[306 pozzi (19,6%) e 580 sorgenti (10,6%) ... il restante 69,8% ... da 15 captazioni superficiali ... e "
             "da altri 2 sistemi di adduzione (Acquedotto del Vivo e Diga di Montedoglio)]")
GAIA_EV = ("GAIA's 2025 sustainability report: 'In 2025 the aqueduct systems are fed by 1,153 supply sources: 997 "
           "springs, 19 surface intakes and 137 active wells ... By volume, abstraction from springs is about 46% of "
           "the total while wells are 52.3%.' [1.153 fonti ... 997 sorgenti, 19 captazioni superficiali e 137 pozzi "
           "attivi ... il prelievo da sorgenti si attesta a circa il 46% del totale, mentre quello da pozzi al 52,3%]")
ASA_EV = ("ASA's territory page: 'ASA manages the integrated water service in a territory of 32 municipalities ... "
          "including the main islands of the Tuscan archipelago, Elba and Capraia' and its figures list '329 wells, "
          "153 springs, 5 surface intakes'. [329 Pozzi / 153 Sorgenti / 5 Captazioni superficiali]")
GEAL_EV = ''


def utility_row(lid, gestore):
    if gestore == 'Nuove Acque':
        if lid in NA_SURFACE:
            return ('Surface water', 'medium', NA_EV_SURF,
                    'local news naming the intake; the reservoir is a surface source (artificial lake on the Tiber)')
        return ('Mixed', 'low', NA_EV_MIX,
                'utility-level: the operator publishes only a company-wide split; the imported volumes mix the Vivo '
                'spring aqueduct (groundwater) and the Montedoglio reservoir (surface), so no kind can be shown above 50%')
    if gestore == 'ASA':
        return ('Groundwater', 'low', ASA_EV,
                'utility-level: 482 of the 487 intake points are wells or springs; applied to every municipality the '
                'operator serves')
    if gestore == 'Gaia':
        return ('Groundwater', 'low', GAIA_EV,
                'utility-level: about 98% of the supply sources and about 98% of the volume are springs and wells; '
                'applied to every municipality the operator serves')
    return ('', '', '', '')


rows = []
for m in mun:
    lid = m['LAU_ID']
    src = assign.get(lid)
    cat = conf = ev = notes = ''
    if src == 'Publiacqua':
        if lid in PUB:
            cat, conf, ev = PUB[lid]
            notes = ''
        else:
            cat, conf, ev, notes = pub_row(lid)
            print('PUB FALLBACK', lid, bylid[lid]['LAU_NAME'], cat)
    elif src == 'Acque':
        cat, conf, ev, notes = acque_row(lid)
    elif src == 'Fiora':
        if lid == '053013':
            cat, conf = 'Groundwater', 'medium'
            ev = ("Acquedotto del Fiora's data sheet for the supply zone 'Magliano - Montiano - Pereta' states that the "
                  "water system is fed solely by the Fiora adduction main (springs of Santa Fiora on Monte Amiata). "
                  "[Il sistema idrico è alimentato unicamente dalla risorsa della Dorsale di adduzione FIORA]")
            notes = ("the sheet is filed under Grosseto, but the zone name lists Magliano, Montiano and Pereta, all "
                     "localities of Magliano in Toscana; the municipality partly overlaps the Grosseto sheets")
        elif lid == '052032':
            cat, conf = 'Groundwater', 'high'
            ev = ("Acquedotto del Fiora, Le vie dell'acqua: 'Today the water distribution network serving the "
                  "municipality of Siena and the wide neighbouring territories is managed by AdF, and is fed by the "
                  "Vivo adduction main and by the Luco spring.' [Oggi la rete di distribuzione idrica a servizio del "
                  "Comune di Siena ... è alimentata dalla Dorsale del Vivo e dalla Sorgente del Luco]")
            notes = 'both the Vivo main (Ermicciolo spring) and the Luco spring are springs on Monte Amiata'
        else:
            cat, conf, ev, notes = fiora_row(lid)
    elif src in ('Nuove Acque', 'ASA', 'Gaia'):
        cat, conf, ev, notes = utility_row(lid, src)
    elif src == 'Geal':
        cat, conf = 'Groundwater', 'high'
        ev = ("Geal S.p.A. on its aqueduct page for Lucca: 'The whole of the network managed by GEAL S.p.A. is supplied "
              "from deep abstractions, with a strong imbalance towards wells compared with springs.' "
              "[La totalità della rete gestita da GEAL S.p.A. viene approvvigionata da captazioni profonde, con forte "
              "sbilanciamento per i pozzi rispetto alle sorgenti]")
        notes = 'Geal is the operator of the Lucca aqueduct (ATO1 Toscana Nord)'
    url, year = '', ''
    if src == 'Publiacqua' and cat:
        if lid in legacy and legacy[lid]:
            url = 'https://www.publiacqua.it/qualita/' + PUB_SLUG[lid]
            year = 'undated'
        else:
            url = ('https://www.publiacqua.it/ajax/qualita/get/scheda?comune='
                   + bylid[lid]['LAU_NAME'].replace(' ', '%20') + '&indirizzo=')
            year = '2026'
            notes = (notes + '; ' if notes else '') + ("zone sheet served by Publiacqua's quality web service, first semester 2026")
    elif src == 'Acque' and cat:
        url = 'https://qualita.acque.net/PortaleUtentiAllacci/Client/qualita-acqua'
        year = 'undated'
    elif src == 'Fiora' and cat:
        url = 'https://www.fiora.it/azienda/acqua-e-territorio/qualita-dellacqua/'
        year = '2026'
    elif src == 'Nuove Acque' and cat:
        if lid in NA_SURFACE:
            url = ('https://www.ttv.it/ambiente/pfas-lacqua-potabile-di-arezzo-proveniente-da-montedoglio-'
                   'e-la-piu-contaminata-ditalia')
            year = '2025'
        else:
            url = 'https://nuoveacque.it/allegati/bilanci/bilancio-esercizio-integrato-05-05-2026-DEF.pdf'
            year = '2025'
    elif src == 'ASA' and cat:
        url = 'https://www.asaspa.it/territorio-e-sostenibilita/territorio/'
        year = 'undated'
    elif src == 'Gaia' and cat:
        url = ('https://www.gaia-spa.it/images/GESTORE/Bilanci/doc-pdf/Bilancio_2025/'
               'Bilancio_di_Sostenibilit%C3%A0_2025.pdf')
        year = '2025'
    elif src == 'Geal' and cat:
        url = 'https://www.geal-lucca.it/acquedotto-lucca/'
        year = 'undated'
    if not cat:
        status = 'needs check' if ev else 'no source found'
    else:
        status = 'found'
    if status != 'found':
        cat = conf = ev = ''
        if not notes:
            notes = 'not searched (time box)'
    rows.append({'country': 'IT', 'lau_id': lid, 'municipality': m['LAU_NAME'], 'population': pop[lid],
                 'current_category': '', 'current_value_type': '', 'found_category': cat, 'confidence': conf,
                 'evidence': ev, 'source_name': {'Publiacqua': 'Publiacqua S.p.A.', 'Acque': 'Acque S.p.A.',
                                                 'Fiora': 'Acquedotto del Fiora S.p.A.',
                                                 'Nuove Acque': 'Nuove Acque S.p.A.', 'ASA': 'ASA S.p.A.',
                                                 'Gaia': 'GAIA S.p.A.', 'Geal': 'Geal S.p.A.'}.get(src, ''),
                 'source_url': url, 'year': year, 'status': status, 'notes': notes})

json.dump(rows, open('/tmp/opencode/iti1/rows_stage1.json', 'w'))
print(collections.Counter(r['status'] for r in rows))
print(collections.Counter(r['found_category'] for r in rows))
for r in rows:
    if r['status'] != 'found':
        print('NOT FOUND:', r['lau_id'], r['municipality'], r['notes'][:60])

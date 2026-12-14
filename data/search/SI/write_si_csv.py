import csv, json
import pandas as pd

SRC = "NLZOH/NIJZ — Monitoring pitne vode, rezultati 2025"
URL = "https://mpv.si/rezultati"
ARSO_URL = "https://kazalci.arso.gov.si/sl/content/dostopnost-do-pitne-vode-2"

summary = pd.read_csv('SI_municipality_summary.csv', dtype=str)
areas = pd.read_csv('SIlper_municipality_area.csv', dtype=str)
areas['n_sites'] = areas['n_sites'].astype(int)
areas['Uporabnikov'] = pd.to_numeric(areas['Uporabnikov'], errors='coerce')
munis = pd.read_csv('municipalities.csv', dtype=str)

BUCKET_TXT = {
    'GW': 'Podzemna - brez vpliva površinske vode',
    'GWSI': 'pod vplivom površinske vode',
    'SPRIN': 'Izviri podzemne vode s površinskim dotokom',
    'UNK': 'nedoločeno',
}

# area -> (category, confidence, extra sentence, extra source name, extra url, extra note)
OVR = {
 'RIŽANSKI VODOVOD': ('Groundwater', 'high',
   "Rižanski vodovod Koper: “osnovni zajem surove vode se vrši na izviru reke Rižane z gravitacijskim odvzemom vode iz zajetja Zvroček”, with wells in the Rižana karst aquifer as backup — a karst spring, i.e. groundwater.",
   'Rižanski vodovod Koper', 'https://www.rvk.si/si/za-uporabnike/uredba-o-pitni-vodi-priloga-4', ''),
 'KRANJ': ('Groundwater', 'high',
   "Komunala Kranj lists the sources as “viri Bašelj (zajetja in vrtine), zajetje Nova vas, viri pod Krvavcem (vrtine in zajetja), viri Čemšenik (zajetja in vrtine), vrtina Olševek” — spring intakes and wells only.",
   'Komunala Kranj', 'https://www.komunala-kranj.si/oskrba-s-pitno-vodo/vodovodni-sistemi-in-vodni-viri', ''),
 'Celje  - osrednje območje': ('Groundwater', 'high',
   "Vo-Ka Celje: “Vodni vir Medlog je v tehničnem pogledu zajetje podtalnice, ki se nahaja v rečnem nanosu proda v Spodnji Savinjski dolini … sedem vodnjakov” — a gravel-aquifer wellfield.",
   'Vodovod Kanalizacija Celje (Vo-Ka)', 'https://www.vo-ka-celje.si/wp-content/uploads/2025/02/Brosura_VodniViri_Voka_A4_web-2.pdf', ''),
 'R1 Velenje': ('Groundwater', 'high',
   "The water is prepared from “vodnega vira Ljubija, ki je zaradi odprtosti in kraškega izvira podvržen pogostim” turbidity events — a karst spring.",
   'Mestna občina Velenje / KP Velenje', 'https://www.velenje.si/app/uploads/2022/08/Pitna-voda-SD-brosura-opt.pdf', ''),
 'Grmov vrh': ('Groundwater', 'high',
   "KP Velenje: raw water from “zajetja Ljubija” (a karst spring) is treated at the Grmov vrh plant.",
   'Komunalno podjetje Velenje', 'https://www.kp-velenje.si/index.php/717-naprava-za-pripravo-pitne-vode-grmov-vrh-raba-energetskega-potenciala-vode-za-proizvodnjo-elektricne-energije', ''),
 'Osrednji del VS Postojna-Pivka': ('Groundwater', 'high',
   "“Glavni vir pitne vode na območju občin Postojna in Pivka je kraški vodni vir Malenščica” (karst spring); Kovod also operates the Malni and Korotan intakes.",
   'Kovod Postojna / Univerza v Novi Gorici', 'http://repozitorij.ung.si/IzpisGradiva.php?id=4031', ''),
 'NOVO MESTO - STOPIČE': ('Groundwater', 'medium',
   "Komunala Novo mesto: “vodni vir je izvir potoka Težka voda. Vodo črpamo iz dveh vrtin” — a spring feeding two wells.",
   'Komunala Novo mesto', 'https://www.komunala-nm.si/Komunala/Novice/ArtMID/561/ArticleID/1700/Ali-veste-od-kod-prite%C4%8De-voda-iz-va%C5%A1e-pipe', ''),
 'NOVO MESTO - JEZERO': ('Groundwater', 'medium',
   "The Novo mesto system is supplied from the Jezero and Stopiče water sources; Komunala Novo mesto describes the Težka voda spring and its wells as the town’s water source.",
   'Komunala Novo mesto', 'https://www.komunala-nm.si/Pitna-voda/Vodovodno-omre%C5%BEje', ''),
 'SLOV. BISTRICA- KIDRIČEVO': ('Groundwater', 'medium',
   "Komunala Slovenska Bistrica’s programme lists only spring intakes and wells for this system (Zajetje Vauharica, Velenik, Vrtina Trnovec, Vrtine Šikole, Zajetje vodarna Zg. Bistrica).",
   'Komunala Slovenska Bistrica — Program oskrbe s pitno vodo 2026-2029', 'https://www.komunala-slb.si/uploads/1/3/5/4/13544879/program_oskrbe_s_pitno_vodo_v_ob%C4%8Cini_slovenska_bistrica_2026-2029-min.pdf', ''),
 'OPLOTNICA- KEBELJ': ('Groundwater', 'medium',
   "Komunala Slovenska Bistrica lists spring intakes and wells only for the Oplotnica-Kebelj system.",
   'Komunala Slovenska Bistrica — Program oskrbe s pitno vodo 2026-2029', 'https://www.komunala-slb.si/uploads/1/3/5/4/13544879/program_oskrbe_s_pitno_vodo_v_ob%C4%8Cini_slovenska_bistrica_2026-2029-min.pdf', ''),
 'ZADLAŠČICA': ('Groundwater', 'high',
   "Komunala Tolmin: “Izvir je varovan z Odlokom o določitvi varstvenih pasov in ukrepov za zavarovanje vodnega zajetja Zadlaščica” — the intake is a spring (izvir).",
   'Komunala Tolmin', 'https://www.komunala-tolmin.si/pitna-voda/vodovodni-sistemi', ''),
 'BOVEC - ČEZSOČA': ('Groundwater', 'medium',
   "Komunala Tolmin: “Sistem se napaja iz vodnega vira Tomažejk in po potrebi še iz dveh vodnjakov v Čezsoči” — a spring plus two wells.",
   'Komunala Tolmin', 'https://www.komunala-tolmin.si/pitna-voda/vodovodni-sistemi', ''),
 'ZAJETJE OTOK': ('Surface water', 'high',
   "KP Ormož obtains the water “s črpanjem podtalnice na območju Mihovcev pri Veliki Nedelji in z umetnim bogatenjem podtalnice iz kanala reke Drave”, i.e. 16 wells recharged with water diverted from the Drava canal — artificial recharge, which counts as surface water.",
   'Komunalno podjetje Ormož, via Svet24', 'https://svet24.si/lokalno/podravje/novice/gospodarstvo/ormoz-pitna-voda-podtalnica-kanal-drava-1911286',
   'Artificial recharge of the wellfield from the Drava canal; the register itself classes the area only as “pod vplivom površinske vode”.'),
 'DRAVOGRAD - ČRNEČE': ('Groundwater', 'medium',
   "“Voda v vodovodnem sistemu Dravograd−Črneče se zagotavlja z gravitacijskimi vodnimi viri in enim črpališčem – vrtina Črneče” — springs and one well.",
   'Občina Dravograd / JKP Dravograd', 'https://www.dravograd.si/Files/eMagazine/43/169611/159557informator_26.pdf', ''),
 'HUBELJ Ajdovščina': ('Groundwater', 'high',
   "KSD Ajdovščina: “Najizdatnejši izvir je izvir Hubelj, kjer se zajame” most of the 3.5 million m3 of raw water taken each year, and “najpomembnejši vodni vir za preskrbo prebivalcev občine Ajdovščina … predstavlja vodni vir Hubelj” — a karst spring.",
   'KSD Ajdovščina / Občina Ajdovščina', 'https://www.lokalne-ajdovscina.si/novice/2025073019333994/pitna-voda-dar-narave-ki-zahteva-preudarnost/', ''),
 'HUBELJ NG': ('Groundwater', 'medium',
   "VIK Nova Gorica supplies Renče-Vogrsko from the Hubelj system; Hubelj is the karst spring that is the main water source of the lower Vipava valley.",
   'KSD Ajdovščina / Občina Ajdovščina', 'https://www.ajdovscina.si/evropski_projekti/2022030311380952/Celovito%20hidravli%C4%8Dno%20uravnote%C5%BEenje%20vodooskrbnega%20sistema%20Hubelj%20-%20Skuk%20/', ''),
 'JESENICE - PERIČNIK': ('Groundwater', 'medium',
   "JEKO draws from the Peričnik intake and the Završnica spring intakes; water is only disinfected (UV, hypochlorite), no filtration of a river intake.",
   'JEKO Jesenice / Občina Jesenice', 'https://www.jesenice.si/pomembni-projekti', ''),
}

# municipalities with no sampling area inside: manual rows
MANUAL = {
 '213': ('Ankaran', 'Groundwater', 'low',
   "Ankaran is one of the four coastal municipalities supplied by Rižanski vodovod Koper from a single system whose raw water is taken at the Rižana spring (zajetje Zvroček) and from wells in the Rižana karst aquifer.",
   'Rižanski vodovod Koper', 'https://www.rvk.si/si/za-uporabnike/uredba-o-pitni-vodi-priloga-4',
   'UTILITY-LEVEL: no sampling area of the national register falls inside Ankaran; attributed from the operator’s service area.'),
 '125': ('Šmartno ob Paki', 'Groundwater', 'low',
   "KP Velenje supplies “MO Velenje ter občin Šoštanj in Šmartno ob Paki”; the system’s water comes from the Ljubija karst spring.",
   'Komunalno podjetje Velenje', 'https://www.velenje.si/app/uploads/2022/08/Pitna-voda-SD-brosura-opt.pdf',
   'UTILITY-LEVEL: no sampling area falls inside the municipality.'),
 '075': ('Miren - Kostanjevica', 'Groundwater', 'medium',
   "VIK Nova Gorica is the service provider; the programme lists the Mrzlek water source (VS 1682 “Mrzlek”, 3,242 inhabitants supplied) for the municipality — a karst spring of the Vipava/Soča system.",
   'Vodovodi in kanalizacija Nova Gorica — Program oskrbe s pitno vodo, oktober 2025', 'https://www.miren-kostanjevica.si/wp-content/uploads/2026/01/Program-oskrbe-s-pitno-vodo-oktober-2025.pdf',
   'Utility document; no sampling point of the national register lies inside the municipality.'),
 '029': ('Gornja Radgona', 'Groundwater', 'medium',
   "The register’s supply area is named “VODARNA PODGRAD - SEGOVCI (OMREŽJE APAČE, GORNJA RADGONA)” and is typed “Podzemna - brez vpliva površinske vode”.",
   SRC, URL, 'Area name names the municipality; its sampling points lie in neighbouring municipalities.'),
 '024': ('Dornava', 'Groundwater', 'medium',
   "The register’s supply area “OO5- Juršinci, Dornava, Gorišnica” (Komunala Ptuj, 9,300 users) is typed “Podzemna - brez vpliva površinske vode” and names the municipality.",
   SRC, URL, 'Area name names the municipality; its sampling points lie in neighbouring municipalities.'),
 '186': ('Trzin', 'Groundwater', 'medium',
   "The register’s supply area “DOMŽALE - TRZIN - MENGEŠ” (Prodnik, 36,909 users) is typed “Podzemna - brez vpliva površinske vode” and names the municipality.",
   SRC, URL, 'Area name names the municipality; its sampling points lie in neighbouring municipalities.'),
 '184': ('Tabor', 'Groundwater', 'medium',
   "The register’s supply area “TABOR” (JKP Žalec, 4,086 users) is typed “Podzemna - brez vpliva površinske vode”.",
   SRC, URL, 'Attribution by supply-area name; verify against JKP Žalec.'),
 '045': ('Kidričevo', 'Groundwater', 'low',
   "Komunala Slovenska Bistrica provides the public water service for Kidričevo; its register area “SLOV. BISTRICA- KIDRIČEVO” is typed “pod vplivom površinske vode”, and the operator lists only spring intakes and wells (Vauharica, Velenik, Trnovec, Šikole).",
   'Komunala Slovenska Bistrica — Program oskrbe s pitno vodo za občino Kidričevo 2026-2029', 'https://www.komunala-slb.si/uploads/1/3/5/4/13544879/program_oskrbe_s_pitno_vodo_v_ob%C4%8Cini_kidri%C4%8Devo_2026-2029.pdf',
   'UTILITY-LEVEL; Komunala Ptuj also supplies part of the municipality.'),
 '055': ('Kungota', 'Groundwater', 'low',
   "Mariborski vodovod is the service provider for Kungota (its 2009 programme covers Kungota; Mariborski vodovod issues Kungota’s water price list). All Mariborski vodovod supply areas in the national register are typed “Podzemna - brez vpliva površinske vode” (Dravsko polje gravel aquifer).",
   'Mariborski vodovod', 'https://www.mb-vodovod.si/wp-content/uploads/2022/07/Cenik-pitna-voda-kungota_1-7-22.pdf',
   'UTILITY-LEVEL: no sampling area of the national register falls inside Kungota.'),
}
PTUJ = ['168', '172', '185', '204', '210']
PTUJ_NAMES = {'168': 'Markovci', '172': 'Podlehnik', '185': 'Trnovska vas',
              '204': 'Sveta Trojica v Slov. goricah', '210': 'Sveti Jurij v Slov. goricah'}
for lid, nm in PTUJ_NAMES.items():
    MANUAL[lid] = (nm, 'Groundwater', 'low',
      "Komunala Ptuj states that its water-supply system covers 23 municipalities, “v celoti za … %s” among them; every Komunala Ptuj supply area in the national register is typed “Podzemna - brez vpliva površinske vode” (Dravsko polje / Ptujsko polje gravel aquifer)." % nm,
      'Komunala Ptuj — Program oskrbe s pitno vodo 2022', 'https://www.lex-localis.info/files/bc034583-c84c-4e70-827b-c8f2881a26e3/3188676422442942940_4.%20priloga%20Program%20oskrbe%20s%20pitno%20vodo%202022.pdf',
      'UTILITY-LEVEL: no sampling area of the national register falls inside the municipality.')
NOSRC = ['015', '086', '176', '166', '188', '156', '158', '047', '208', '183']
NOSRC_NOTE = {
 '015': 'Črenšovci', '086': 'Odranci', '176': 'Razkrižje', '166': 'Križevci',
 '188': 'Veržej', '156': 'Dobrovnik/Dobronak', '158': 'Grad', '047': 'Kobilje',
 '208': 'Log - Dragomer', '183': 'Šempeter - Vrtojba'}

rows = []
seen = set()

def muni_row(lid, name, pop, cat, conf, evid, sname, surl, year, status, notes):
    rows.append(dict(country='SI', lau_id=lid, municipality=name, population=pop,
                     current_category='', current_value_type='', found_category=cat,
                     confidence=conf, evidence=evid, source_name=sname, source_url=surl,
                     year=year, status=status, notes=notes))

for _, r in summary.iterrows():
    lid, name = r['lau_id'], r['municipality']
    pop = munis.loc[munis.lau_id == lid, 'population'].iloc[0]
    pop = '' if pd.isna(pop) else str(int(float(pop)))
    g = areas[areas.LAU_ID == lid]
    total_sites = g['n_sites'].sum()
    g_sorted = g.sort_values(['n_sites', 'Uporabnikov'], ascending=False)
    top = g_sorted.iloc[0]
    if top['Izvor'] == 'nedoločeno':
        typed = g_sorted[g_sorted['Izvor'] != 'nedoločeno']
        if len(typed):
            top = typed.iloc[0]
            unk = g[g['Izvor'] == 'nedoločeno']
            unk_users = pd.to_numeric(unk['Uporabnikov'], errors='coerce').sum()
    area, izvor, users = top['Območje'], top['Izvor'], top['Uporabnikov']
    bucket = {'Podzemna - brez vpliva površinske vode': 'GW',
              'pod vplivom površinske vode': 'GWSI',
              'Izviri podzemne vode s površinskim dotokom': 'SPRIN',
              'nedoločeno': 'UNK'}[izvor]
    users_s = '' if pd.isna(users) else str(int(float(users)))
    cover = ''
    if users_s:
        cov_pct = 100 * float(users) / float(pop) if pop else 0
        if cov_pct > 200:
            cover = (f"largest sampled area {users_s} users vs population {pop} — a regional system "
                     f"serving several municipalities")
        else:
            cover = f"largest sampled area {users_s} users vs population {pop} ({cov_pct:.0f}%)"
    base = (f"National drinking-water monitoring register (NLZOH, 2025): supply area "
            f"“{area}” ({users_s} users) — {int(top['n_sites'])} of {total_sites} sampling points "
            f"in the municipality — is typed “{izvor}”.")
    extra_sname, extra_url, extra_note = '', '', ''
    if area in OVR:
        cat, conf, extra, extra_sname, extra_url, extra_note = OVR[area]
        if cat == 'Groundwater':
            evid = base + ' ' + extra
        else:
            evid = extra
            sname, surl = extra_sname, extra_url
    else:
        cat = 'Groundwater' if bucket in ('GW', 'GWSI', 'SPRIN') else ''
        conf = 'high' if bucket == 'GW' else ('medium' if bucket in ('GWSI', 'SPRIN') else '')
        if bucket == 'GWSI':
            evid = base + (" The register’s class name is the one ARSO reports as “Podzemna - pod vplivom "
                           "površinske vode” (groundwater under the influence of surface water, e.g. karst "
                           "springs), and the municipality’s remaining supply areas are karst springs or wells.")
        elif bucket == 'SPRIN':
            evid = base + " Spring water with surface inflow; springs count as groundwater."
        elif bucket == 'UNK':
            evid = base + " The register gives no source type for this supply area."
        else:
            evid = base
    sname = extra_sname if (area in OVR and OVR[area][0] != 'Groundwater') else SRC
    surl = extra_url if (area in OVR and OVR[area][0] != 'Groundwater') else URL
    if area in OVR and OVR[area][0] == 'Groundwater':
        sname = SRC + ' + ' + extra_sname
        surl = extra_url
        extra_note = (extra_note + '; ' if extra_note else '') + 'Register table: ' + URL
    status = 'found' if cat else 'needs check'
    notes = []
    notes.append(f"{len(g)} supply area(s) sampled in the municipality; " + cover)
    if 'unk_users' in dir():
        notes.append(f"{len(g[g['Izvor'] == 'nedoločeno'])} small area(s) with an undefined source type in the register "
                     f"({int(unk_users)} users) were not used")
        del unk_users
    if bucket == 'GWSI' and cat == 'Groundwater':
        if area in OVR:
            notes.append('Register class “pod vplivom površinske vode” is ambiguous (true surface intake vs karst spring); '
                         'counted as groundwater because the operator describes the intake as a spring or well.')
        else:
            notes.append('Register class “pod vplivom površinske vode” is ambiguous (true surface intake vs karst spring); '
                         'no operator statement for this intake was checked, so groundwater rests on ARSO’s own class '
                         'name and on the national picture (SURS 2024: 166 of 169 mio m3 of public-supply water from '
                         'groundwater, 56 mio m3 of that from springs).')
    if extra_note:
        notes.append(extra_note)
    if bucket == 'UNK':
        notes.append('No source type in the register; needs a municipal programme oskrbe s pitno vodo.')
    if bucket == 'GWSI' and cat == 'Groundwater':
        notes.append('ARSO indicator table labels this register class “Podzemna - pod vplivom površinske vode” '
                     '(groundwater under surface influence): https://kazalci.arso.gov.si/sl/content/dostop-do-pitne-vode-0')
    if conf != 'high':
        notes.append('confidence limited by register class / thin sampling coverage')
    covpct = None
    if users_s and pop:
        covpct = 100 * float(users) / float(pop)
    if conf in ('high', 'medium') and covpct is not None and covpct < 25:
        conf = 'low'
        notes.append('the supply area sampled here is small relative to the population, so the rest of the '
                     'municipality is probably served by a regional system whose sampling points fall in a '
                     'neighbouring municipality')
    muni_row(lid, name, pop, cat, conf, evid, sname, surl, '2025', status, '; '.join(notes))
    seen.add(lid)

for lid, (nm, cat, conf, evid, sname, surl, note) in MANUAL.items():
    if lid in seen:
        continue
    pop = munis.loc[munis.lau_id == lid, 'population'].iloc[0]
    pop = '' if pd.isna(pop) else str(int(float(pop)))
    yr = {'055': '2022', '125': '2022', '168': '2022', '172': '2022', '185': '2022',
          '204': '2022', '210': '2022', '213': 'undated'}.get(lid, '2025')
    muni_row(lid, nm, pop, cat, conf, evid, sname, surl, yr, 'found', note)
    seen.add(lid)

for lid in NOSRC:
    if lid in seen:
        continue
    nm = NOSRC_NOTE[lid]
    pop = munis.loc[munis.lau_id == lid, 'population'].iloc[0]
    pop = '' if pd.isna(pop) else str(int(float(pop)))
    muni_row(lid, nm, pop, '', '', 'No supply area of the national drinking-water monitoring register (NLZOH/NIJZ, 2025) has a sampling point in this municipality, and no municipal or utility statement naming its water source was found in this pass.',
             SRC, URL, '2025', 'no source found',
             'Documented negative. The register covers 926 supply areas (92.3% of the population); the rest is small systems and own supply. Not researched individually.')
    seen.add(lid)

# any remaining municipality not yet covered
for _, m in munis.iterrows():
    if m['lau_id'] in seen:
        continue
    print('MISSING', m['lau_id'], m['municipality'])

order = list(munis['lau_id'])
rows.sort(key=lambda r: order.index(r['lau_id']))
cols = ['country','lau_id','municipality','population','current_category','current_value_type',
        'found_category','confidence','evidence','source_name','source_url','year','status','notes']
with open('../SI.csv','w',newline='',encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    w.writerows(rows)
print('rows', len(rows))

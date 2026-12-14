#!/usr/bin/env python3
"""Fill the Fribourg follow-up rows in data/search/CH_FR.csv (2026-12-10 second pass).
Only rows listed in UPDATES are touched; every other row is written back unchanged."""
import csv
from pathlib import Path

P = Path('data/search/CH_FR.csv')
COLS = ['country', 'lau_id', 'municipality', 'population', 'current_category', 'current_value_type',
        'found_category', 'confidence', 'evidence', 'source_name', 'source_url', 'year', 'status', 'notes',
        'water_body', 'water_body_lat', 'water_body_lon']

TAFERS_URL = 'https://www.eaupotable.ch/fr/distributeur/1629/tafers/3961/100-01-tafers-reservoir-r-teli'
TAF_READ = ("trinkwasser.ch supply areas of the commune of Tafers (supplier 'Tafers', 2026): spring 24%, "
            "ground 55%, lake 0%, bought in 21%; the area's water balance gives 186,000 m3 from springs and "
            "420,000 m3 from groundwater of 763,000 m3 consumed, plus 157,000 m3 bought (Sodbach, Plasselb)")
CEFREN_URL = 'https://www.eaupotable.ch/fr/distributeur/1469/cefren/3394/zone-de-distribution'
CEF_EV = ("CEFREN supply area 'Zone de distribution' (2025 reading): spring 1%, groundwater 75%, lake 24%, "
          "bought in 76%; the area page lists the association's members")
CEF_NOTE = ("utility-level: CEFREN's area page names this commune as a member; 75% of CEFREN's own production "
            "is groundwater and 24% lake water, while 76% of the distributed volume is bought in (the platform "
            "gives no origin for that part). Member list on the same page.")
GAME_URL = 'https://game-le-mouret.ch/installations/puits-de-captage/'
GAME_EV = ("GAME (Groupement d'adduction d'eau Le Mouret et Environs), 'Puits de captage': 'Le puits de captage "
           "du GAME se situe ... sur la commune de Le Mouret ... la seconde [nappe], que le GAME exploite, se "
           "trouve entre 17 m et 36 m de profondeur'; the installations page describes the network as running "
           "'du puits de captage en passant par la station de pompage, les reservoirs'")
GAME_NOTE = ("The GAME supplies Le Mouret, Bois-d'Amont, Ferpicloz and Villarsel-sur-Marly "
             "(https://le-mouret.ch/environnement-constructions/eau-potable); its whole network starts from this "
             "single well, so every member commune gets groundwater.")
RUE_URL = 'https://rue.ch/wp-content/uploads/2026/09/2025_tableau-qualite-des-eaux-1.pdf'

UPDATES = {
 'Düdingen': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Düdingen, Wasserversorgung: 'Das Trinkwasser von Düdingen stammt zum grösseren Teil aus "
              "Quellen (Niedermonten, Junkerngraben und Grossholz) und der Grundwasserfassung \"Moos\" im Gebiet "
              "der Gemeinde St. Antoni. Der restliche Teil stammt aus den Grundwasserfassungen im Gebiet Horia, "
              "Mariahilf und Jetschwil' (most of the water comes from springs and the Moos well, the rest from the "
              "Horia, Mariahilf and Jetschwil wells)."),
    source_name='Gemeinde Düdingen — Wasserversorgung (WVD AG)',
    source_url='https://www.duedingen.ch/wasserversorgung', year='undated', status='found',
    notes=("Every intake the commune names is a spring or a groundwater well; all of them are mixed in the "
           "Jetschwil reservoirs. The page was read through the r.jina.ai text proxy because duedingen.ch does "
           "not answer this machine.")),
 'Châtel-Saint-Denis': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Châtel-St-Denis, Service des eaux: 'Le réseau se compose de 3 sources et captages "
              "communaux d'une production moyenne de 1'730'000 m3/an' (three municipal springs/catchments: Villard "
              "Bonny, Incrota, Rosalys); the provenance map on the same page assigns every sector to these three "
              "springs and marks the SIGE and AVGG connections as 'alimentation de secours' (emergency supply)."),
    source_name='Commune de Châtel-Saint-Denis — Service des eaux',
    source_url=('https://www.chatel-st-denis.ch/fr/administration-et-autorites/administration/services-communaux/'
                'services-techniques/service-des-eaux'),
    year='2023', status='found',
    notes=("Provenance map 'Provenance et qualité de l'eau' (STC/LB, May 2023) linked on the same page: all "
           "sectors are fed by the Villard Bony, Incrota and Rosalys springs; SIGE and AVGG are emergency supply "
           "only.")),
 'Wünnewil-Flamatt': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Wünnewil-Flamatt, 'Das Trinkwasser in Wünnewil-Flamatt' 2026: Flamatt is fed by "
              "'UV-behandeltes Quellwasser von Geretsried' and 'Grundwasser vom Auwald'; Wünnewil by "
              "'UV-behandeltes Quellwasser von Tuntela' plus bought water from Ueberstorf; Elswil buys from "
              "Wünnewil."),
    source_name='Gemeinde Wünnewil-Flamatt — Trinkwasser 2026',
    source_url=('https://wuennewil-flamatt.ch/wp-content/uploads/bsk-pdf-manager/2026/07/Trinkwasser-2026.pdf'),
    year='2026', status='found',
    notes=("Springs and wells only; the bought water comes from Ueberstorf's Lischerli and Silberrad well "
           "fields (groundwater, see https://www.ueberstorf.ch/wasserversorgung).")),
 'Kerzers': dict(
    found_category='Groundwater', confidence='low',
    evidence=("trinkwasser.ch supply area 'Druckzone Arnen' of WAGROM Wasserverbund Grosses Moos: 'Versorgt die "
              "Gemeinde Kerzers und den Vertragspartner Ried b. Kerzers mit Trinkwasser'; 2022 reading spring 1%, "
              "groundwater 99%, lake 0%, bought in 0%."),
    source_name='trinkwasser.ch (SVGW) — supply-area page of Kerzers (WAGROM)',
    source_url=('https://www.eaupotable.ch/fr/distributeur/844/wagrom-wasserverbund-grosses-moos/725/'
                'druckzone-arnen'),
    year='2022', status='found',
    notes=("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform). utility-level: the "
           "area description of WAGROM names Kerzers and Ried b. Kerzers; the 99% figure is the utility's own "
           "reading.")),
 'Schmitten (FR)': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Schmitten, 'Information zum Trinkwasser und dessen Qualität im Jahr 2023': 'Das "
              "Trinkwasser im Verteilnetz Schmitten setzt sich wie folgt zusammen: Quellwasser Fassung Sodbach via "
              "Reservoir Holzacher; Quellwasser Wilerholz via Reservoir Lanthemannsgut' (spring water from the "
              "Sodbach and Wilerholz catchments)."),
    source_name='Gemeinde Schmitten — Wasser',
    source_url='https://www.schmitten.ch/wasser', year='2023', status='found',
    notes='Springs only (Sodbach and Wilerholz).'),
 'Plaffeien': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Plaffeien, Trinkwasserversorgung: 'Das Rohwasser wird aus 7 Quellgebieten und 2 "
              "Grundwasservorkommen gewonnen' (the raw water comes from 7 spring areas and 2 groundwater bodies); "
              "it supplies the Schwarzsee valley, Plaffeien-Heimland, Oberschrot and Zumholz from 3 independent "
              "networks."),
    source_name='Gemeinde Plaffeien — Trinkwasserversorgung',
    source_url='https://www.plaffeien.ch/umweltwasser', year='undated', status='found',
    notes='Springs and groundwater only; no surface-water intake is named.'),
 'Tafers': dict(
    found_category='Groundwater', confidence='high',
    evidence=TAF_READ + '.',
    source_name='trinkwasser.ch (SVGW) — supply-area page of Tafers',
    source_url=TAFERS_URL, year='2026', status='found',
    notes=("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform), supply areas placed "
           "in the commune that contains the area's point. Tafers, Alterswil and St. Antoni form one supply whose "
           "2026 balance is 79% spring and groundwater (24% + 55%). Tafers absorbed St. Antoni and Alterswil in "
           "2026.")),
 'St. Antoni': dict(
    found_category='Groundwater', confidence='high',
    evidence=("The Tafers utility's 2026 water balance, which covers Tafers, Alterswil and St. Antoni: spring 24%, "
              "groundwater 55%, lake 0%, bought in 21%; St. Antoni's own consumption is 225,000 m3 of the "
              "763,000 m3, and its own production is the 'Grundwasser Moos' and 'Grundwasser Letti' wells."),
    source_name='trinkwasser.ch (SVGW) — supply-area page of Tafers',
    source_url=TAFERS_URL, year='2026', status='found',
    notes=("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform). St. Antoni merged "
           "into Tafers in 2026; the LAU row is kept.")),
 'Bösingen': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Bösingen, Informationen zum Trinkwasser: 'Herkunft des Wassers: Grundwasserfassung "
              "Pumpstation Sodbach' (origin of the water: the Sodbach groundwater pumping station), serving about "
              "3,300 inhabitants of the commune."),
    source_name='Gemeinde Bösingen — Informationen zum Trinkwasser',
    source_url='https://www.boesingen.ch/verwwasserqualitaet', year='undated', status='found',
    notes=("The commune's own Gertholz springs and the Sodbach well; both are groundwater.")),
 'Le Mouret': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found', notes=GAME_NOTE),
 'Montagny (FR)': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Montagny, Service des eaux: the supply is 'alimenté à plus de 75% par les sources de la "
              "Commune et est complété selon les besoins par l'ENTENTE Payerne' (more than 75% from the commune's "
              "own springs, completed as needed by the Entente Payerne)."),
    source_name='Commune de Montagny — Service des eaux',
    source_url='https://www.montagny-fr.ch/servicedeseaux', year='undated', status='found',
    notes="'plus de 75%' from springs is a majority statement."),
 'Ueberstorf': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Ueberstorf, Wasserversorgung: 'Das Trinkwasser im Verteilernetz der Wasserversorgung "
              "Ueberstorf besteht aus Grundwasser aus den Grundwasserfassungen Lischerli und Silberrad' (the water "
              "consists of groundwater from the Lischerli and Silberrad well fields)."),
    source_name='Gemeinde Ueberstorf — Wasserversorgung',
    source_url='https://www.ueberstorf.ch/wasserversorgung', year='undated', status='found',
    notes=("Supplies Ueberstorf, Rain (Wünnewil-Flamatt) and Albligen (Schwarzenburg); groundwater only.")),
 'Granges-Paccot': dict(
    found_category='Groundwater', confidence='low',
    evidence=("Commune de Granges-Paccot, Eau potable: 'La commune de Granges-Paccot a une source communale qui "
              "couvre environ 50% des besoins en eau potable de la commune. L'autre partie de l'eau est livrée par "
              "le CEFREN' (an own spring covers about 50%, the CEFREN delivers the rest); CEFREN's 2025 reading "
              "is 75% groundwater and 24% lake water."),
    source_name='Commune de Granges-Paccot — Eau potable',
    source_url='https://granges-paccot.ch/eau-potable/', year='undated', status='found',
    notes=("utility-level: own spring about 50% plus CEFREN water; CEFREN's 2025 reading is 1% spring, 75% "
           "groundwater and 24% lake water of its production (76% of its volume bought in), so spring and "
           "groundwater stay above half of the commune's supply.")),
 'Avry': dict(
    found_category='Groundwater', confidence='low',
    evidence=(CEF_EV + ": Belfaux, Corminboeuf, Courtepin, Fribourg, Givisiez, Granges-Paccot, Marly, Matran, La "
              "Sonnaz, Villars-sur-Glâne, Neyruz, Avry, Cottens, Hauterive, Prez, La Brillaz, Misery-Courtion, "
              "Grolley-Ponthaux. The commune's own page adds that it founded the AESO and joined the CEFREN."),
    source_name='CEFREN — Zone de distribution (eaupotable.ch / trinkwasser.ch)',
    source_url=CEFREN_URL, year='2025', status='found',
    notes=CEF_NOTE + " The commune's AESO well (Sonnaz) is groundwater (https://www.avry.ch/serviceeaux)."),
 'Cottens (FR)': dict(
    found_category='Groundwater', confidence='low',
    evidence=CEF_EV + "; the member list names Cottens.",
    source_name='CEFREN — Zone de distribution (eaupotable.ch / trinkwasser.ch)',
    source_url=CEFREN_URL, year='2025', status='found', notes=CEF_NOTE),
 'La Brillaz': dict(
    found_category='Groundwater', confidence='low',
    evidence=CEF_EV + "; the member list names La Brillaz.",
    source_name='CEFREN — Zone de distribution (eaupotable.ch / trinkwasser.ch)',
    source_url=CEFREN_URL, year='2025', status='found', notes=CEF_NOTE),
 'Grolley': dict(
    found_category='Groundwater', confidence='low',
    evidence=CEF_EV + "; the member list names Grolley-Ponthaux.",
    source_name='CEFREN — Zone de distribution (eaupotable.ch / trinkwasser.ch)',
    source_url=CEFREN_URL, year='2025', status='found',
    notes=CEF_NOTE + " Grolley and Ponthaux merged into Grolley-Ponthaux after the LAU 2021 snapshot."),
 'Ried bei Kerzers': dict(
    found_category='Groundwater', confidence='low',
    evidence=("trinkwasser.ch supply area 'Druckzone Arnen' of WAGROM Wasserverbund Grosses Moos: 'Versorgt die "
              "Gemeinde Kerzers und den Vertragspartner Ried b. Kerzers mit Trinkwasser'; 2022 reading spring 1%, "
              "groundwater 99%."),
    source_name='trinkwasser.ch (SVGW) — supply-area page of Kerzers (WAGROM)',
    source_url=('https://www.eaupotable.ch/fr/distributeur/844/wagrom-wasserverbund-grosses-moos/725/'
                'druckzone-arnen'),
    year='2022', status='found',
    notes=("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform). utility-level: WAGROM "
           "names Ried b. Kerzers as its contract partner.")),
 'Arconciel': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found',
    notes=GAME_NOTE + " Arconciel merged into Bois-d'Amont after the LAU 2021 snapshot."),
 'Ependes (FR)': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found',
    notes=GAME_NOTE + " Ependes merged into Bois-d'Amont after the LAU 2021 snapshot."),
 'Ferpicloz': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found', notes=GAME_NOTE),
 'Senèdes': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found',
    notes=GAME_NOTE + " Senèdes merged into Bois-d'Amont after the LAU 2021 snapshot."),
 'Villarsel-sur-Marly': dict(
    found_category='Groundwater', confidence='high',
    evidence=GAME_EV + '.',
    source_name="GAME (Groupement d'adduction d'eau Le Mouret et Environs)",
    source_url=GAME_URL, year='undated', status='found', notes=GAME_NOTE),
 'Siviriez': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Siviriez, Qualité de l'eau: 'Provenance de l'eau: Eau de source 80%, Eau souterraine "
              "20%' (80% spring water, 20% groundwater), state of 15 January 2026."),
    source_name='Commune de Siviriez — Qualité de l\'eau',
    source_url=('https://www.siviriez.ch/constructions-amenagement-du-territoire-et-energie/eaux'),
    year='2026', status='found', notes='Springs and groundwater only.'),
 'Broc': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Broc, analyses d'eau 2025 of the two distribution zones (Réservoir de la Dent 'Zone "
              "Haute' and Réservoir des Cibleries 'Zone basse'): 'Provenance : (eau de source des marches)' - "
              "spring water from the Marches."),
    source_name='Commune de Broc — Service des eaux, analyses 2025',
    source_url=('https://www.broc.ch/sites/default/files/2026-03/Zone%20Haute%202025%20%281%29.pdf'),
    year='2025', status='found',
    notes=("Second zone: https://www.broc.ch/sites/default/files/2026-03/Zone%20basse%202025.pdf (same "
           "provenance line).")),
 'Giffers': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Gemeinde Giffers, Wasser: 'Die Gemeinde Giffers bezieht das Wasser aus folgenden Quellen: Bächler, "
              "Matta, Mattenweiher, Masshard, Neuhaus, Spitz, Wald' (the commune draws its water from these seven "
              "springs)."),
    source_name='Gemeinde Giffers — Wasser',
    source_url='https://www.giffers.ch/wasser', year='undated', status='found',
    notes='Springs only.'),
 'Rue': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Rue, 'Information relative à la qualité de l'eau (année 2025)', tableau 3 (Rue): "
              "'Provenance de l'eau: Rue et Ursy (eaux de nappe et de source)' (water table and spring water)."),
    source_name='Commune de Rue — Information relative à la qualité de l\'eau 2025',
    source_url=RUE_URL, year='2025', status='found',
    notes=("Tableau 1 gives the other sectors of the commune (Promasens, Ecublens) 99.6% EauSud water from the "
           "Charmey and Grandvillard water tables. Rue absorbed Chapelle (Glâne), Ecublens and Auboranges after "
           "the LAU 2021 snapshot.")),
 'Chapelle (Glâne)': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Rue, 'Information relative à la qualité de l'eau (année 2025)', tableau 1 (Chapelle, "
              "Gillarens, Promasens, Ecublens): 'Provenance de l'eau, secteur Gillarens: EauSud: Charmey et "
              "Grandvillard (eaux de nappe) 100%' (water-table water)."),
    source_name='Commune de Rue — Information relative à la qualité de l\'eau 2025',
    source_url=RUE_URL, year='2025', status='found',
    notes="Chapelle merged into Rue after the LAU 2021 snapshot; the whole sector is fed from the Charmey and Grandvillard water tables."),
 'Ecublens (FR)': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Rue, 'Information relative à la qualité de l'eau (année 2025)', tableau 1: 'Provenance "
              "de l'eau, secteur Promasens et Ecublens: EauSud: Charmey et Grandvillard (eaux de nappe) 99.6%' "
              "(water-table water)."),
    source_name='Commune de Rue — Information relative à la qualité de l\'eau 2025',
    source_url=RUE_URL, year='2025', status='found',
    notes="Ecublens merged into Rue after the LAU 2021 snapshot."),
 'Auboranges': dict(
    found_category='Groundwater', confidence='high',
    evidence=("Commune de Rue, 'Information relative à la qualité de l'eau (année 2025)', tableau 4 (Auboranges): "
              "'Provenance de l'eau: AIESFE (source)' - spring water from the AIESFE association."),
    source_name='Commune de Rue — Information relative à la qualité de l\'eau 2025',
    source_url=RUE_URL, year='2025', status='found',
    notes="Auboranges merged into Rue after the LAU 2021 snapshot."),
}

ES_NOTE = ("region-wide: trinkwasser.ch / eaupotable.ch supplier readings (SVGW platform), supply areas placed in "
           "the commune that contains the area's point. Four separate zones: the town network (GRAC, 'Ville "
           "d'Estavayer-le-Lac et villages raccordés au GRAC') is 100% lake water, the hamlet zones Franex "
           "(springs 91%), Montborget/La Vounaise (ARRIBRU: 40% spring, 60% lake) and Vuissens (Menthue, 100% "
           "spring) are spring or mixed. The commune's own water page confirms the lake plant for the town/GRAC "
           "(https://www.estavayer.ch/services-techniques-et-infrastructures/eau-potable) but publishes no volume "
           "per zone, so no kind can be shown above 50% of the commune's volume. Set to needs check for that reason.")

def main():
    with P.open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 134, len(rows)
    seen = set()
    for r in rows:
        m = r['municipality']
        if m in UPDATES:
            seen.add(m)
            u = UPDATES[m]
            for k, v in u.items():
                r[k] = v
            r['water_body'] = r['water_body_lat'] = r['water_body_lon'] = ''
        elif m == 'Estavayer':
            r['notes'] = ES_NOTE
    missing = set(UPDATES) - seen
    assert not missing, missing
    with P.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n', quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print('updated', len(seen), 'rows + Estavayer notes')

if __name__ == '__main__':
    main()

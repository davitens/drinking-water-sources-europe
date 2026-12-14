# Slovakia (SK): leads checked

Slovakia has no open register that types each public supply by source, but the national public water-supply plan
2021-2027 (PRVV) comes with annex tables for the whole country: every obec with its operator (Príloha 1) and every water
source of the 14 water companies with its supply system, kind and permitted abstraction (Príloha 6). The search reads them
by script (`SK/read_prvv.py`, `SK/build_sk.py`).

| Lead | URL | Checked | Verdict | What it gives |
|---|---|---|---|---|
| MŽP SR, Plán rozvoja verejných vodovodov pre územie SR 2021-2027 (ZIP with text and annexes) | https://www.minzp.sk/files/prvvavk_final_8_3_2021_1.zip | 2026-12-10 | usable | Príloha 1: all 2,890 obce with district, population and people supplied (2018), public supply yes/no, owner and operator. Príloha 6: 1,315 sources of the 14 water companies by supply system, with kind (pr. spring, st. well, vrt borehole, PO surface intake, VN reservoir) and permitted abstraction (l/s). Main text: obce without a public supply use household wells. Used for all rows |
| MŽP SR, Verejné vodovody a verejné kanalizácie (page listing the plan) | https://www.minzp.sk/voda/verejne-vodovody-verejne-kanalizacie/ | 2026-12-10 | usable | Entry page of the ZIP above |
| Okresný úrad Prešov, Plán rozvoja verejných vodovodov pre územie Prešovského kraja 2021-2027 (main text) | https://www.minv.sk/swift_data/source/miestna_statna_sprava/okres_presov/odbor_starostlivosti_o_zivotne_prostredie/statna_vodna_sprava/navrh_panu_rozvoja_verejnych_vodovodov_pre_uzemie_presovskeho_kraja_na_obdobie_2021_2027/PO_VV_vlastny%20material.pdf | 2026-12-10 | partial | Regional text; its annexes (per company, per system) are the regional cut of the national annexes, not attached to this file |
| Okresný úrad Trnava, Plán rozvoja verejných vodovodov Trnavského kraja | https://www.minv.sk/swift_data/source/miestna_statna_sprava/ou_trnava/zivotne/vodovody_kanal/vodovody/Plan_vodovodov_TT.pdf | 2026-12-10 | partial | Narrative per district ("Región Dunajskej Stredy je zásobovaný výlučne zdrojmi podzemnej vody"); no per-obec table |
| Plán rozvoja verejných vodovodov pre územie Žilinského kraja (EIA record, main text) | https://www.enviroportal.sk/eia/dokument/351032 | 2026-12-10 | partial | Same structure as the national plan; annexes listed but not in this file |
| Plán rozvoja verejných vodovodov pre územie Nitrianskeho kraja (EIA record, main text) | https://www.enviroportal.sk/eia/dokument/356652 | 2026-12-10 | partial | As above |
| SAŽP Enviroportál indicator "Connection of the population to public water supplies" | https://enviroportal.sk/indicator/detail?id=5713 | 2026-12-10 | no source type | Share of people on public supply (90.27% in 2022) and consumption; no ground/surface split per area |
| VÚVH, Zásobovanie pitnou vodou - Obce pripojené na verejný vodovod (ZberVaK 2023, NIPI service) | https://data.slovensko.sk/datasety/7fc5ab3c-71c3-4e68-bea2-0863c220604e | 2026-12-10 | no source type | Per obec: public supply yes/no (layer 1 of https://geoserver.vuvh.sk/arcgis/rest/services/NIPI/PitnaVoda/MapServer); layer 0 is the schematic pipe network, which would be location matching |
| Národný katalóg otvorených dát, search "vodovod" | https://data.slovensko.sk/datasety?query=vodovod | 2026-12-10 | no source type | 17 datasets: the VÚVH layers above, district supply rates (Atlas krajiny 1999) and health-office registers of trained staff; nothing on source kind |

# Małopolskie (PL21): gminy without a value

`PL_PL21.csv` covers only Małopolskie gminy that the map leaves blank: they have no public-supply intake of their own,
so GUS BDL P3928 (the layer the rest of Poland comes from) shows 0 for them. 32 such gminy, about 413,000 people.
Method as in `PL_PL22_README.md`; built by `PL_PL21/build_pl21.py`, which asserts every quote; leads in `PL/leads.md`.

- 10 gminy found (about 144,000 people):
  - Powiat tarnowski (PSSE Tarnów area assessments 2025): Lisia Góra groundwater (Łęg Tarnowski wells); Rzepiennik
    Strzyżewski and Ryglice surface water (Tuchów works on the river Biała; 1,560 people in Zalasowa on Tarnów water);
    Zakliczyn surface water (Łukanowice–Brzesko works, bank intake on the Dunajec, typed "ujęcie powierzchniowe").
  - Brzesko and Dębno: surface water, medium. A 2017 notice of the Brzesko inspector names their villages on the
    Brzesko-Łukanowice waterworks; PSSE Tarnów types that waterworks.
  - Bochnia (rural gmina), Rzezawa, Drwinia: surface water from the MPWiK Bochnia station on the river Raba (PSSE
    Bochnia 2024).
  - Tokarnia: nobody on a supervised waterworks (PSSE Myślenice 2025), counted as groundwater (household wells), low.
- Not typed yet: Kęty, Brzeszcze, Osiek (Oświęcim county), Libiąż, Gorlice, Moszczenica, Korzenna, Mogilany, Świątniki
  Górne, Igołomia-Wawrzeńczyce, Siepraw, Biskupice (three suppliers), Dąbrowa Tarnowska, Olesno, Radgoszcz, Gręboszów,
  Bolesław (both), Borzęcin, Gnojnik, Pleśna, Lipnica Wielka.

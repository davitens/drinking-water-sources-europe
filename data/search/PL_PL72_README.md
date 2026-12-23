# Świętokrzyskie (PL72) and Dolnośląskie (PL51): gminy without a value

`PL_PL72.csv` and `PL_PL51.csv` cover only gminy that the map leaves blank because they have no public-supply intake
of their own (GUS BDL P3928 shows 0). Both regions are in one build, `PL_PL72/build_pl_small.py`, because neither has
five sourceable gminy on its own. Method as in `PL_PL22_README.md`; every quote is asserted; leads in `PL/leads.md`.

- Świętokrzyskie (7 such gminy, about 86,000 people), 3 found:
  - Starachowice (high): NIK audit, the Trębowiec deep-well intake lies in Mazowieckie.
  - Połaniec (high), Osiek (medium): PSSE Staszów 2025, all 13 intakes of the county are groundwater and both gminy
    are on Wiązownica supply zones. Osiek also has a zone on an intake in Sandomierz county whose kind is not stated.
  - Not typed: Oleśnica (water from Pacanów and Radzików, no type found), Tuczępy, Obrazów (partly Romanówka, share
    unknown), Opatowiec (Nida 2000 intake, kind not stated).
- Dolnośląskie (8 such gminy, about 75,000 people), 2 found:
  - Legnickie Pole, Miłkowice (medium): PSSE Legnica 2025 lists both on the LPWiK Legnica network; the Legnica city
    report says that network is fed by a surface intake on the Kaczawa. Medium because four Miłkowice villages are on
    the Okmiany waterworks and the county report does not give the source for every village.
  - Not typed: Dzierżoniów (Lubachów reservoir plus wells, no shares), Szczawno-Zdrój, Stare Bogaczowice (Wałbrzych
    system, mixed), Prusice, Jerzmanowa, Wądroże Wielkie.

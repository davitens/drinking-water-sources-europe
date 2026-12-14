#!/usr/bin/env python3
"""Second Abruzzo pass: fill 22 of the `needs check` comuni of data/search/IT_ITF1.csv.

Run after build_it_itf1.py:  python data/search/IT_ITF1/round2.py
It only rewrites the rows listed in UPDATES; every other row is left byte-identical.

Evidence used (all opened and read on 2026-12-14)
  1. Regione Abruzzo / AUBAC, "Rapporto sulla situazione idrica - aggiornamento 28 maggio 2026",
     Osservatorio permanente sugli utilizzi delle risorse idriche del Distretto dell'Appennino
     Centrale. Its "SUBAMBITO TERAMANO: INTERVENTI E AZIONI DI CONTRASTO" slide carries the Ruzzo
     Reti table for 01.03.2026-30.04.2026 whose column "Attivazioni fonti integrative:
     potabilizzatore di Colle di Croce per una portata media a marzo pari a 508 litri/s ed aprile
     pari a 239 litri/s" names the comuni fed by the plant: Alba Adriatica, Giulianova,
     Martinsicuro, Pineto, Roseto degli Abruzzi, Tortoreto - exactly the six coastal comuni that
     the first pass had left `needs check`. The same report describes the plant as fed by the
     Vomano river scheme and the rest of the Ruzzo scheme as spring-fed.
  2. SASI S.p.A., "Qualità dell'acqua - Le nostre sorgenti sono... Dati 2026" and "Dati 2025",
     i.e. one public Google Drive folder per comune, each holding "Controlli Interni SASI SpA"
     and "Controlli Esterni ASL2" lab reports. The internal reports give the origin of the sample
     ("Descrizione: Comune di X - sorgente Y", or "Luogo prelievo: Comune di X - Loc. ... -
     Sorgente Y - Acquedotto ex comunale") and the sampling point ("Uscita Serbatoio").
     Folders are listed by sasi_folders.py.
  3. ACA S.p.A., per-comune quality archive embedded in
     https://www.aca.pescara.it/informazioni-sulla-qualita-dell-acqua.html : one folder per comune,
     split into "Sorgenti" and "Serbatoi"; the laboratory report names the spring and the
     pre-chlorination sampling point ("Punto di prelievo: Sorgente pre clorazione Fonte Matrice").
"""
import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "IT_ITF1.csv"

AUBAC26 = ("https://cms.aubac.it/sites/default/files/2026-05/"
           "Contributo_Abruzzo_28_05_2026.pdf")
AUBAC_NAME = "Regione Abruzzo, Rapporto sulla situazione idrica (28 May 2026)"
SASI_NAME = ("SASI S.p.A., Qualità dell'acqua - rapporti di prova dei controlli interni "
             "e delle sorgenti, archivio per comune")
ACA_NAME = ("ACA S.p.A., Qualità dell'acqua per comune - archivio dei rapporti di prova "
            "sulle sorgenti e sui serbatoi")

# --- the six coastal comuni fed by the Colle di Croce potabilisation plant (Ruzzo Reti) --------
COASTAL = {
    "067001": ("Alba Adriatica", "12.122"),
    "067025": ("Giulianova", "13.788"),
    "067047": ("Martinsicuro", "13.791"),
    "067035": ("Pineto", "9.611"),
    "067037": ("Roseto degli Abruzzi", "14.025"),
    "067044": ("Tortoreto", "10.886"),
}

COASTAL_EVIDENCE = (
    "The regional water report's Ruzzo Reti table for 01.03.2026-30.04.2026 lists this comune "
    "in the column headed \"Attivazioni fonti integrative: potabilizzatore di Colle di Croce "
    "per una portata media a marzo pari a 508 litri/s ed aprile pari a 239 litri/s\" "
    "({users} utenti), so in that "
    "period the comune was fed with potabilised Vomano river water; the same report says the "
    "Ruzzo scheme is \"alimentato in parte dalle acque derivate dalla sorgente del Traforo del "
    "Gran Sasso ... ed in parte dal gruppo Fossaceca-Mescatore e dalle due Vacelliere\" and that "
    "\"L'impianto di potabilizzazione di Colle di Croce alimenta prevalentemente la parte dello "
    "schema idrico Ruzzo relativo ai comuni litoranei\". Both a surface-water and a groundwater "
    "source therefore reach the comune."
)
COASTAL_NOTES = (
    "Mixed with no published share: the per-comune table names this comune among those receiving "
    "the Colle di Croce potabilisation plant in March-April 2026, while the base of the Ruzzo "
    "scheme is spring water; the report calls the plant an integrative source and gives no "
    "proportion. Zone-level evidence for the share, per-comune for the fact that both kinds are "
    "delivered. water_body: the utility describes the plant as \"alimentato con acque provenienti "
    "dallo schema idraulico dell'asta idroelettrica Enel del Vomano\" "
    "(https://www.ruzzo.it/servizi/fonti-di-approvvigionamento/26-26.html); no intake coordinates "
    "are given, so those columns stay blank."
)
VOMANO = "fiume Vomano"

# --- SASI comuni: the internal-control report names the spring and the reservoir outlet -------
SASI = {
    "069006": dict(
        muni="Bomba", folder="1tp5jw2nk4ka6v5QpDMQbWy8ggZsjgcfB", year="2026",
        quote="\"Descrizione: Comune di Bomba - sorgente Cannella\" and \"Comune di Bomba - "
              "sorgente Sambuceto\", with the sampling points \"069006-1 - Uscita Serbatoio\" and "
              "\"069006-2 - Uscita Serbatoio\"",
        extra=""),
    "069019": dict(
        muni="Castelguidone", folder="19lvYKQhAFOwDjolz7_FD1FTQUj4dlyJl", year="2026",
        quote="\"Descrizione: Comune di Castelguidone - sorgente Crocielli\", with the sampling "
              "point \"069019-1 - Uscita Serbatoio\"",
        extra=""),
    "069020": dict(
        muni="Castiglione Messer Marino", folder="1Y1u1iyIDgPFUMap8vXFuh6uSAwP1Fb21", year="2026",
        quote="\"Descrizione: Comune di Castiglione M.M. - sorgente Pie della Costa e Fonte\" and "
              "\"... - sorgente Coltricina Alta e Bassa\", with the sampling points "
              "\"069020-1 - Uscita Serbatoio\" and \"069020-2 - Uscita Serbatoio\", and "
              "\"Luogo prelievo: Comune di Castiglione Messer Marino (CH) - Loc. Selva Grande - "
              "Sorgente Sega dell'Acqua - Acquedotto ex comunale\"",
        extra=""),
    "069023": dict(
        muni="Civitaluparella", folder="1PylRt_5HqRY39imK6juuNKy-VOtPG8fu", year="2026",
        quote="\"Descrizione: Comune di Civitaluparella - sorgente Colicieli\", with the sampling "
              "point \"069023-1 Uscita Serbatoio\"",
        extra=""),
    "069025": dict(
        muni="Colledimacine", folder="10PhweV4pjBES_G2S6HLLhTByDtufrlgK", year="2026",
        quote="\"Descrizione: Comune di Colledimacine - sorgente La Cavallina\" and \"... - "
              "sorgente Fonte La Brocca\", with the sampling points \"069025-1 - Uscita "
              "Serbatoio\" and \"069025-2 - Uscita Serbatoio\"",
        extra=""),
    "069034": dict(
        muni="Fraine", folder="1Io6UUNaU9CVU8blTc7HoxJgjceuR93Hw", year="2026",
        quote="\"Descrizione: Comune di Fraine - sorgente Olmi\" and \"... - sorgente Olmi e "
              "Iannetti\", with the sampling points \"069034-1 - Uscita Serbatoio\" and "
              "\"FRN1.2/1 - Fontanino Pubblico\"",
        extra=""),
    "069039": dict(
        muni="Gamberale", folder="1-ZWwFPwlwSfuTlvRV7Z73p6kZBoTR4hq", year="2026",
        quote="\"Descrizione: Comune di Gamberale - sorgente Capodacqua, Santissimo\", with the "
              "sampling point \"069039-1 - Uscita Serbatoio\"",
        extra=""),
    "069051": dict(
        muni="Montazzoli", folder="1vkCsDCJmOrraUrCs_oiknJUn-BgymUCh", year="2026",
        quote="\"Descrizione: Comune di Montazzoli - sorgente La Civita\" and \"... - sorgente "
              "Canali - loc. Lago Negro\", with the sampling points \"069051-1 - Uscita "
              "Serbatoio\" and \"069051-2 - Uscita Serbatoio\"",
        extra=""),
    "069066": dict(
        muni="Pizzoferrato", folder="1edzliC_v_A3FYcYmYa9MJ5jDCZo3W1yw", year="2026",
        quote="\"Luogo prelievo: Comune di Pizzoferrato (CH) - Loc. Basso - Sorgente Vicenne - "
              "Acquedotto ex comunale\", \"... Loc. Centrale - Sorgente Chiarenza, Maiolina - "
              "Acquedotto ex comunale\", \"... Loc. Rietta - Sorgente Rietta - Acquedotto ex "
              "comunale\" and \"... Loc. Collalto - Sorgente Rietta - Acquedotto ex comunale\"",
        extra=""),
    "069070": dict(
        muni="Quadri", folder="18N7SRrieTBtvEFa5ylY1dsmqCj3L2omo", year="2026",
        quote="\"Luogo prelievo: Comune di Quadri (CH) - Loc. Capoluogo - Sorgente Paolucci - "
              "Acquedotto extra comunale\", and \"Punti di prelievo: Uscita serbatoio\"",
        extra=""),
    "069088": dict(
        muni="Schiavi di Abruzzo", folder="1_5LXZtftiRvt1aFP1Qkcuc0hzDROyvdi", year="2026",
        quote="\"Descrizione: Comune di Schiavi D'Abruzzo - sorgente Acquaviva - Centrale\" and "
              "\"... - sorgente Agrifoglio\", with the sampling points \"069088-1 - Uscita "
              "Serbatoio\" and \"069088-3 - Uscita Serbatoio\"",
        extra=""),
    "069093": dict(
        muni="Torrebruna", folder="1-Ihn6L9sn4VOwFG_00-Yy8V1E7Y6o1B0", year="2026",
        quote="\"Descrizione: Comune di Torrebruna - sorgente Fonte del Melo - Centrale\" and "
              "\"... - sorgente San Silvestro 1,2,3\", with the sampling points \"069093-1 - "
              "Uscita Serbatoio\" and \"069093-2 - Uscita Serbatoio\"",
        extra=""),
    "069103": dict(
        muni="Pietraferrazzana", folder="1XGyd6dNwfC3lAyuAO6aBEO8dFrvi5BhY", year="2025",
        quote="\"Descrizione: Comune di Pietraferrazzana - sorgente Fonte S. Angelo\", with the "
              "sampling point \"069103-1 - Uscita Serbatoio\"",
        extra=" The 2026 folder of this comune holds the ASL external controls only, so the "
              "2025 internal control is used."),
    "069078": dict(
        muni="Rosello", folder="1EujTwhe2GcpI_6YOFSJpx1uJr_AoZ8O6", year="2025",
        quote="\"Descrizione: Comune di Rosello - sorgente Volpuna, Turcano - Capoluogo\", with "
              "the sampling point \"069078-2 - Uscita Serbatoio\", and \"Luogo prelievo: Comune "
              "di Rosello(CH) - Località Giuliopoli - Sorgente Vallone - Acquedotto ex Comunale\"",
        extra=" The 2026 folder of this comune holds the ASL external controls only, so the 2025 "
              "internal controls are used."),
}

SASI_EVIDENCE = (
    "The lab report that the operator publishes for this comune ({year}) gives the origin "
    "of the sample as {quote}, i.e. the water leaving the reservoir that serves the comune comes from "
    "the named spring. Springs only; the comune is one of those SASI lists as fed by local "
    "aqueducts rather than by the consortium's main schemes."
)
SASI_NOTES = (
    "per-comune: the report names the spring and samples the outlet of the reservoir of the "
    "comune; no volume share is published.{extra}"
)

# --- ACA comuni: the per-comune archive files the controls under "Sorgenti" -------------------
ACA = {
    "068007": dict(
        muni="Caramanico Terme", folder="1-jHxbSKIWaDwAaSpG_mtTMqqKAuMgzL_", year="2026",
        evidence=(
            "ACA's per-comune quality archive files the controls of this comune under "
            "\"Sorgenti\", with six springs: Fonte Cantarella, Fonte dello Zingaro, Fonte grande "
            "alta, Fonte La Valle, Fonte Matrice and San Benedetto. The laboratory report reads "
            "\"Punto di prelievo: Sorgente pre clorazione Fonte Matrice\" (codice CAR4) for "
            "\"Comune : Caramanico Terme\", i.e. the water is sampled at the spring, before "
            "chlorination. No surface-water intake is registered for the comune, although ACA's "
            "per-comune acquisition table gives the Orfento aqueduct as its main source without "
            "classifying it."
        ),
    ),
    "068036": dict(
        muni="Salle", folder="1AtKArX61qP4q3XqWc08gwl1LP8Z9AvgL", year="2026",
        evidence=(
            "ACA's per-comune quality archive files the controls of this comune under "
            "\"Sorgenti\": the only source registered is \"Sorgente Le Fratte\", beside "
            "\"Serbatoio Capoluogo\", i.e. the reservoir of the capoluogo is fed by that one "
            "spring. No surface-water intake is registered for the comune, although ACA's "
            "per-comune acquisition table gives the Orfento aqueduct as its main source without "
            "classifying it."
        ),
    ),
}

ACA_NOTES = (
    "per-comune: every sampling point registered for the comune is a spring or the reservoir it "
    "feeds; no volume share is published."
)


def main():
    rows = list(csv.DictReader(CSV.open()))
    fields = list(rows[0].keys())
    # CONTRIBUTING.md, "Surface water: name the water body": add the three columns when the file
    # is edited. The six Mixed rows name the water body; every other row leaves them blank.
    for col in ("water_body", "water_body_lat", "water_body_lon"):
        if col not in fields:
            fields.append(col)
            for r in rows:
                r[col] = ""
    by_id = {r["lau_id"]: r for r in rows}
    before = Counter(r["status"] for r in rows)
    pop_before = sum(int(r["population"]) for r in rows if r["status"] == "found")

    def patch(lau, **kw):
        row = by_id[lau]
        assert row["status"] == "needs check", (lau, row["status"])
        row.update(kw)
        row["status"] = "found"

    for lau, (muni, users) in COASTAL.items():
        assert by_id[lau]["municipality"] == muni, (lau, by_id[lau]["municipality"])
        patch(lau, found_category="Mixed", confidence="low",
              evidence=COASTAL_EVIDENCE.format(users=users),
              source_name=AUBAC_NAME, source_url=AUBAC26, year="2026",
              notes=COASTAL_NOTES, water_body=VOMANO)

    for lau, d in SASI.items():
        patch(lau, found_category="Groundwater", confidence="medium",
              evidence=SASI_EVIDENCE.format(year=d["year"], quote=d["quote"]),
              source_name=SASI_NAME,
              source_url=f"https://drive.google.com/drive/folders/{d['folder']}",
              year=d["year"], notes=SASI_NOTES.format(extra=d["extra"]))

    for lau, d in ACA.items():
        patch(lau, found_category="Groundwater", confidence="medium",
              evidence=d["evidence"],
              source_name=ACA_NAME,
              source_url=f"https://drive.google.com/drive/folders/{d['folder']}",
              year=d["year"], notes=ACA_NOTES)

    with CSV.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    after = Counter(r["status"] for r in rows)
    pop_after = sum(int(r["population"]) for r in rows if r["status"] == "found")
    print("before", dict(before), pop_before)
    print("after ", dict(after), pop_after)


if __name__ == "__main__":
    main()

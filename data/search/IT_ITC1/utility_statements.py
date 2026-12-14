#!/usr/bin/env python3
"""Fill the IT_ITC1 rows that rest on a utility- or ATO-level statement.

Every group below is one published statement and the comuni it names; none of them is a
measurement for the single comune, so all of them are `confidence=low` with
"utility-level" in the notes, exactly like the 786 earlier utility-level rows.

Groups (2026-12-14 pass):

  * Alba — the comune's own page lists the three sources of the municipal network with
    their flows (ACALAC 47 l/s, Tanaro potabilisation plant 140 l/s, Roero well field
    55 l/s): surface water holds 140 of 242 l/s, so Surface water. `medium`.
  * the other 29 Egea/Aeta comuni — Tecnoedil, the Egea company that runs the acquedotto
    of the Alba-Bra-Langhe-Roero area, gives its own split: 60% Roero and municipal wells,
    20% Tanaro, 20% Acquedotto delle Langhe → Groundwater.
  * the 16 Idrablu comuni — the operator's ISO 14001 scope is "captazione sorgenti e
    distribuzione acque per uso potabile" over the list of comuni it serves, and the ATO 1
    report names the val Bondolero springs scheme feeding five of them → Groundwater.
  * Montaldeo and Mornese — the ATO 6 register read as an operator statement: Comuni
    Riuniti's 51 registered works are 35 wells/springs (226.18 l/s of capacity, 60.50 l/s
    mean flow) against 16 surface intakes (12.38 l/s, 11.13 l/s) → Groundwater.
  * the 16 Gestione Acqua comuni with no work of their own — the ATO 6 plan's own volume
    balance for 2023 is "quasi equamente" split between wells (24 Mm3) and watercourses
    and basins (25.5 Mm3), with springs "una quota parte molto limitata", i.e. no kind
    above half → Mixed.
  * the 17 ATO 2 comuni with no work of their own — the ATO 2 plan's census counts 929
    springs, 196 wells and 45 surface intakes in use (Tabella 7) and says that "meno del
    4% degli acquedotti analizzati utilizza acque superficiali trattate" → Groundwater.

Reading rules: CONTRIBUTING.md, "How to read the source's words" (a bulk supplier's
statement applies to every municipality it names as served; "main" statements count as a
majority; shares with no kind above half are Mixed).

    python utility_statements.py [--write]
"""

import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data" / "search" / "IT_ITC1.csv"

ALBA_SOURCE = "Comune di Alba, \"Acquedotto\" (Lavori pubblici)"
ALBA_URL = "https://www.comune.alba.cn.it/it/page/acquedotto-4"

EGEA_SOURCE = "Gazzetta d'Alba, \"Aeta (partner industriale Egea), Acda (società pubblica), due sistemi a confronto\""
EGEA_URL = (
    "https://www.gazzettadalba.it/2018/03/"
    "aeta-partner-industriale-egea-acda-societa-pubblica-due-sistemi-a-confronto/"
)

IDRABLU_SOURCE = "Idrablu S.p.A., \"Informazioni ambientali\" (scope of the ISO 14001 certificate)"
IDRABLU_URL = "https://idrablu.it/informazioni-ambientali/"
ATO1_SOURCE = (
    "Autorità d'Ambito n. 1 Verbano Cusio Ossola e Pianura Novarese, "
    "\"Relazione relativa alla situazione gestionale del servizio idrico integrato - Anno 2024\""
)
ATO1_URL = (
    "https://www.ato1acquepiemonte.it/Allegati/News/"
    "Relazione%20tecnico-gestionale%20SII%202024.pdf"
)

ATO6_REGISTER_SOURCE = (
    "EGATO 6 Alessandrino, Piano d'Ambito del servizio idrico integrato 2027-2056, "
    "A1.2.2 Tabelle impianti - Fonti di approvvigionamento"
)
ATO6_REGISTER_URL = (
    "https://www.ato6alessandrino.it/wp-content/uploads/2026/04/"
    "A1.2.2-Fonti-di-approvvigionamento.pdf"
)

ATO6_BALANCE_SOURCE = (
    "EGATO 6 Alessandrino, Piano d'Ambito del servizio idrico integrato 2027-2056, "
    "A3.2 Analisi della disponibilità della risorsa idrica"
)
ATO6_BALANCE_URL = (
    "https://www.ato6alessandrino.it/wp-content/uploads/2026/01/"
    "A3.2_3493-04-00200_Analisi-disponibilita-risorsa.pdf"
)

ATO2_SOURCE = (
    "EGATO 2 Piemonte, Piano d'Ambito del servizio idrico integrato 2024-2053, "
    "A3.2 Disponibilità attuale e futura della risorsa idrica"
)
ATO2_URL = "https://drive.google.com/file/d/1JBv0T7MXorB4AZKETxDcv94-3Dy5JibW/view"

ALBA = ["Alba"]

EGEA_29 = [
    "Baldissero d'Alba", "Barolo", "Canale", "Castagnito", "Castellinaldo d'Alba",
    "Castiglione Falletto", "Castiglione Tinella", "Corneliano d'Alba", "Govone",
    "Grinzane Cavour", "Guarene", "La Morra", "Magliano Alfieri", "Montaldo Roero",
    "Monteu Roero", "Monticello d'Alba", "Neviglie", "Novello", "Piobesi d'Alba",
    "Priocca", "Roddino", "Santo Stefano Roero", "Serralunga d'Alba", "Sinio",
    "Sommariva Perno", "Treiso", "Trezzo Tinella", "Verduno", "Vezza d'Alba",
]

IDRABLU_16 = [
    "Bognanco", "Calasca-Castiglione", "Craveggia", "Crevoladossola", "Crodo",
    "Domodossola", "Malesco", "Masera", "Montecrestese", "Premia", "Re",
    "Santa Maria Maggiore", "Toceno", "Trontano", "Varzo", "Villette",
]

# Named in the ATO 1 report as the comuni just connected to the val Bondolero spring
# scheme ("il collegamento dell'acquedotto di Valle alle reti di distribuzione dei Comuni
# di ...").
IDRABLU_BONDOLERO = ["Domodossola", "Montecrestese", "Masera", "Crodo", "Premia"]

BELFORTE_2 = ["Montaldeo", "Mornese"]

GESTIONE_ACQUA_16 = [
    "Berzano di Tortona", "Carbonara Scrivia", "Carezzano", "Castellania Coppi",
    "Castelletto d'Orba", "Fraconalto", "Paderna", "Parodi Ligure", "Pozzolo Formigaro",
    "Rocca Grimalda", "San Cristoforo", "San Sebastiano Curone", "Serravalle Scrivia",
    "Spineto Scrivia", "Tassarolo", "Vignole Borbera",
]

ATO2_17 = [
    # Cordar Biella, minus Biella and Sordevolo (their own register mixes the two kinds)
    "Camburzano", "Magnano", "Miagliano", "Occhieppo Inferiore", "Piatto",
    "Ronco Biellese", "Quaregna Cerreto",
    # SII, minus Donato
    "San Germano Vercellese", "Masserano", "Sostegno", "Villanova Biellese",
    # Cordar Valsesia, minus Ailoche
    "Guardabosone", "Crevacuore",
    # the four comuni whose OrSII operator cell is garbled ("ECONOMIA (ex comma 5, art.
    # 148, D.lgs. 152/2006)"), all in the Valsesia
    "Campertogno", "Carcoforo", "Civiasco", "Rassa",
]


CHIAVERANO_SOURCE = (
    "La Sentinella del Canavese, \"Chiaverano, l'acquedotto gestito dalla cooperativa "
    "regge contro la siccità\" (19 May 2023)"
)
CHIAVERANO_URL = (
    "https://lasentinella.it/cronaca/2023/05/19/"
    "chiaverano_lacquedotto_gestito_dalla_cooperativa_regge_contro_la_siccita-12816630/"
)

ANVCO_SOURCE = (
    "Acqua Novara.VCO S.p.A., \"Chi siamo: storia e valori\" (network statement and the 2026 "
    "takeover of Druogno and Miazzina)"
)
ANVCO_URL = "https://acquanovaravco.eu/la-nostra-societa/"

CCAM_SOURCE = (
    "ATO 5 Astigiano Monferrato, Piano d'Ambito, scheda monografica "
    "\"Acquedotto del Monferrato\""
)
CCAM_URL = (
    "https://www.ato5astigiano.it/attivita/programmazione/piano_ambito/"
    "schede_monografiche/ccam.pdf"
)
ORSII_ATO5_SOURCE = (
    "Regione Piemonte, Osservatorio regionale SII, Relazione 2025 - Allegato 5 (ATO 5 "
    "Astigiano Monferrato)"
)
ORSII_ATO5_URL = "https://www.regione.piemonte.it/web/media/40431/download"


def apply(rows, names, **fields):
    seen = 0
    for row in rows:
        if row["municipality"] in names:
            row.update(fields)
            seen += 1
    missing = set(names) - {r["municipality"] for r in rows}
    if missing:
        raise SystemExit(f"not in the CSV: {sorted(missing)}")
    return seen


def main(write=False):
    rows = list(csv.DictReader(CSV_PATH.open(newline="", encoding="utf-8")))
    touched = 0

    touched += apply(
        rows,
        ALBA,
        status="found",
        found_category="Surface water",
        confidence="medium",
        evidence=(
            "The comune's own page on the municipal network states that it \"è alimentato dalle "
            "seguenti fonti di approvvigionamento\": ACALAC (Acquedotto delle Langhe) for 47 l/s, "
            "\"Impianto di potabilizzazione delle acque del fiume Tanaro in località San Cassiano, "
            "della portata complessiva di 140 lt/s\" and \"Campo pozzi zona Roero, per una portata "
            "di 55 lt/s\". "
        ),
        source_name=ALBA_SOURCE,
        source_url=ALBA_URL,
        year="2023",
        notes=(
            "The Tanaro potabilisation plant alone carries 140 of the 242 l/s the page lists "
            "(58%), more than the 55 l/s of the Roero well field and the 47 l/s bought from "
            "ACALAC together, so surface water is the majority by the page's own flows. Share "
            "computed from the three capacities, not from a measured volume. The page is dated "
            "\"Ultimo aggiornamento: 26 luglio 2023\". Operator per comune from OrSII 2025, ATO 4 "
            "(the plant is Tecnoedil's, the Egea company)."
        ),
        water_body="fiume Tanaro",
        water_body_lat="",
        water_body_lon="",
    )

    touched += apply(
        rows,
        EGEA_29,
        status="found",
        found_category="Groundwater",
        confidence="low",
        evidence=(
            "Aeta (the consorzio of Alpi Acque, Alse and Tecnoedil, the Egea group) answers a "
            "question on its sources: \"Nello specifico di \"Tecnoedil\", l'acqua che distribuisce "
            "proviene per il 20 per cento dal fiume Tanaro, per il 60 per cento dai pozzi del Roero "
            "ed altri pozzi comunali e per il 20 per il cento dall'Acquedotto delle Langhe\". "
        ),
        source_name=EGEA_SOURCE,
        source_url=EGEA_URL,
        year="2018",
        notes=(
            "utility-level: the split is Tecnoedil's for the whole Alba-Bra-Langhe-Roero network "
            "(2,200 km, 150,000 residents), not a measurement for this comune. Wells alone are "
            "60% of the water it distributes, above half, so Groundwater. The share is the "
            "operator's own; no volume for the comune is published. Tecnoedil is the Egea/Aeta "
            "company that runs the acquedotto here (the ATO 4 register names it as the gestore of "
            "the Roero well fields); Egea Acque was merged into Ireti S.p.A. on 1 December 2026. "
            "Operator per comune from OrSII 2025, ATO 4."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    for name in IDRABLU_16:
        bondolero = name in IDRABLU_BONDOLERO
        touched += apply(
            rows,
            [name],
            status="found",
            found_category="Groundwater",
            confidence="low",
            evidence=(
                "Idrablu's certified environmental scope, which the operator declares for every "
                "comune it manages (this one included), is \"Erogazione del servizio idrico "
                "integrato: captazione sorgenti e distribuzione acque per uso potabile, raccolta "
                "acque reflue e depurazione\"; the ATO 1 2024 report adds that the val Bondolero "
                "scheme \"adduce l'acqua prelevata da sorgenti in quota in val Bondolero (comune di "
                "Baceno) alimentando per caduta le reti acquedottistiche poste a valle e limitando "
                "l'estrazione di acqua dai pozzi\". "
            ),
            source_name=IDRABLU_SOURCE,
            source_url=IDRABLU_URL,
            year="2025",
            notes=(
                "utility-level: the operator names the kind of its captures (springs) over the "
                "whole Val d'Ossola network, not a measurement for this comune; no share is "
                "published. "
                + (
                    "The ATO 1 2024 report names this comune among those connected to the val "
                    "Bondolero spring scheme ("
                    + ATO1_URL
                    + "). "
                    if bondolero
                    else ""
                )
                + "ATO 1 abstracted 14.39 Mm3 from springs + 50.39 Mm3 from wells against 5.08 "
                "Mm3 from watercourses, lakes and basins in 2024 (OrSII 2025, ATO 1 annex), i.e. "
                "93% groundwater. Operator per comune from OrSII 2025, ATO 1."
            ),
            water_body="",
            water_body_lat="",
            water_body_lon="",
        )

    touched += apply(
        rows,
        BELFORTE_2,
        status="found",
        found_category="Groundwater",
        confidence="low",
        evidence=(
            "The ATO 6 register of abstraction works, read for the operator, holds 51 works of "
            "Comuni Riuniti Belforte Monferrato: 35 wells and springs (226.18 l/s of installed "
            "capacity over the 25 that carry a flow, 60.50 l/s of mean flow over 9) against 16 "
            "surface intakes (12.38 l/s of capacity, 11.13 l/s of mean flow), i.e. 95% of the "
            "operator's capacity is groundwater. "
        ),
        source_name=ATO6_REGISTER_SOURCE,
        source_url=ATO6_REGISTER_URL,
        year="2026",
        notes=(
            "utility-level: the register lists no work standing in this comune, so the works of "
            "the operator's whole network are the evidence, not a measurement for the comune. "
            "Capacity and mean flow agree (95% and 84% groundwater). The operator serves 12 "
            "comuni (OrSII 2025, ATO 6)."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    touched += apply(
        rows,
        GESTIONE_ACQUA_16,
        status="found",
        found_category="Mixed",
        confidence="low",
        evidence=(
            "The comune has no abstraction work of its own in the ATO 6 register, and the plan's "
            "own volume balance for the ATO states that the water abstracted in 2023 \"si attesta "
            "intorno ai 50.800.000 m3, suddivisi quasi equamente tra i prelievi da pozzi (24 M m3) "
            "e da corsi d'acqua e bacini (25,5 M m3), mentre le sorgenti ... rappresentano una "
            "quota parte molto limitata\". "
        ),
        source_name=ATO6_BALANCE_SOURCE,
        source_url=ATO6_BALANCE_URL,
        year="2026",
        notes=(
            "utility-level: the ATO 6 balance for 2023 (wells 24 Mm3, watercourses and basins "
            "25.5 Mm3, springs a very small part) is the only share available for a comune whose "
            "network is fed by adduction, and no kind reaches half, so Mixed. The source itself "
            "writes \"quasi equamente\" (\"almost equally\"). The operator, Gestione Acqua "
            "(Gruppo ACOS), publishes no per-comune source. Operator per comune from OrSII 2025, "
            "ATO 6."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    touched += apply(
        rows,
        ATO2_17,
        status="found",
        found_category="Groundwater",
        confidence="low",
        evidence=(
            "The comune has no abstraction work of its own in the ATO 2 register, and the plan's "
            "census of the ATO counts, in use, 929 springs (prelievo in continuo), 196 wells and "
            "45 surface intakes out of 1,167 works, adding that \"Per quanto riguarda l'ATO2, si "
            "osserva come meno del 4% degli acquedotti analizzati utilizzi acque superficiali "
            "trattate\". "
        ),
        source_name=ATO2_SOURCE,
        source_url=ATO2_URL,
        year="2023",
        notes=(
            "utility-level: the census is ATO-wide (Tabella 7, \"Captazioni idropotabili in "
            "ATO2\"), 96% of the works are springs and wells and under 4% of the aqueducts use "
            "treated surface water, but nothing is measured for this comune. Since 1 May 2026 the "
            "ATO 2 service passed to BCV Acque S.p.A. (EGATO 2 deliberation 1057/2025). Operator "
            "per comune from OrSII 2025, ATO 2."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    touched += apply(
        rows,
        ["Chiaverano"],
        status="found",
        found_category="Groundwater",
        confidence="medium",
        evidence=(
            "The president of the Società Cooperativa Acqua Potabile di Chiaverano, the only "
            "operator of the municipal acquedotto, states that \"le nostre risorse idriche che "
            "derivano da una decina di sorgenti nel versante della Serra non registrano segnali di "
            "sofferenza\". "
        ),
        source_name=CHIAVERANO_SOURCE,
        source_url=CHIAVERANO_URL,
        year="2023",
        notes=(
            "The cooperative serves Chiaverano capoluogo only (the frazione Bienca has its own "
            "Cooperative Acqua Potabile di Bienca, named in the same article), so this is a "
            "per-comune statement of the operator, made of springs only. No flow or share is "
            "published: \"una decina di sorgenti\" is the whole resource, so Groundwater. "
            "Operator per comune from OrSII 2025, ATO 3."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    touched += apply(
        rows,
        ["Druogno"],
        status="found",
        found_category="Groundwater",
        confidence="low",
        evidence=(
            "Druogno ran its acquedotto in economia until 31 December 2025 and Acqua Novara.VCO "
            "took over the network on 1 January 2026 (\"Acqua Novara.VCO diventa gestore a Druogno "
            "e Miazzina - Subentro nella gestione della rete idrica integrata nei territori dei "
            "Comuni di Druogno e Miazzina\"); the operator's network is \"442 sorgenti naturali\", "
            "\"275 pozzi\" and \"39 punti di prelievo (derivazioni) da torrenti e laghi\", 717 of "
            "756 works groundwater. "
        ),
        source_name=ANVCO_SOURCE,
        source_url=ANVCO_URL,
        year="2026",
        notes=(
            "utility-level: the operator's ATO 1 network statement, not a measurement for this "
            "comune; Druogno is now one of the 138 comuni it serves. The OrSII 2025 cell for "
            "Druogno was truncated in the PDF (\"Consiglio Comunale n. 37 del\"); the ATO 1 annex "
            "reads in full \"ECONOMIA (ex comma 5, art. 148, D.lgs. 152/2006) deliberazione "
            "Consiglio Comunale n. 37 del 24/12/2024 gestione Acqua Novara VCO S.p.A. dal "
            "01/01/2026\" (https://www.regione.piemonte.it/web/sites/default/files/media/"
            "documenti/2026-02/02-allegato_ato_1.pdf). ATO 1 abstracted 14.39 Mm3 from springs + "
            "50.39 Mm3 from wells against 5.08 Mm3 from surface in 2024."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    for name in ("Moransengo", "Tonengo"):
        touched += apply(
            rows,
            [name],
            status="found",
            found_category="Groundwater",
            confidence="low",
            evidence=(
                "The comune buys its water from the Consorzio dei Comuni per l'Acquedotto del "
                "Monferrato, whose own plan sheet states that \"L'acqua necessaria ad alimentare la "
                "sua rete acquedottistica, viene emunta dal campo pozzi ubicato in Cascina Giarrea, "
                "nel Comune di Saluggia (VC)\", a field of eleven wells. "
            ),
            source_name=CCAM_SOURCE,
            source_url=CCAM_URL,
            year="undated",
            notes=(
                "utility-level: the Consorzio's statement for its whole network (101 comuni of "
                "ATO 5), not a measurement for this comune; the same sheet lists the Consorzio's "
                "reservoirs at "
                + ("Moransengo (capoluogo, Cappa, Gerbole)" if name == "Moransengo" else "Tonengo (capoluogo, Cerabello)")
                + " and the volumes delivered, so the comune is on that network. All of it is well "
                "water, no spring and no surface intake. The 2025 OrSII cell was unreadable "
                "(\"not legible\", \"unknown\"); the ATO 5 annex names the Consorzio dei Comuni per "
                "l'Acquedotto del Monferrato for \"Moransengo Tonengo\" ("
                + ORSII_ATO5_URL
                + "). The two comuni merged into Moransengo-Tonengo on 1 January 2023."
            ),
            water_body="",
            water_body_lat="",
            water_body_lon="",
        )

    touched += apply(
        rows,
        ["Biella"],
        status="found",
        found_category="Groundwater",
        confidence="low",
        evidence=(
            "The acquedotto of Biella is fed by the group of springs at Valle Oropa: the regional "
            "acts define the safeguard areas \"di ventiquattro sorgenti potabili ... ubicate nel "
            "Comune di Biella (località Valle Oropa), gestite dal CO.R.D.A.R. S.p.A. Biella Servizi "
            "e a servizio dell'acquedotto del medesimo comune\" (DD 567/A1604C/2023) and grant "
            "Cordar the \"Concessione di derivazione d'acqua ad uso Potabile, da un gruppo di 24 "
            "sorgenti del torrente Oropa in Comune di Biella\" (DD 1231 of 01/08/2024). "
        ),
        source_name=(
            "Regione Piemonte, Determinazione dirigenziale 567/A1604C/2023 - aree di salvaguardia "
            "di ventiquattro sorgenti potabili in località Valle Oropa, Comune di Biella"
        ),
        source_url="https://trasparenza.regione.piemonte.it/media/8443/download",
        year="2023",
        notes=(
            "The ATO 2 register (A1.2.2) gives this comune 30 springs and 2 surface intakes "
            "(Presa Torrente Oropa; Presa Torrente Furia): by mean flow 29.82 l/s from springs "
            "against 6.50 l/s from the two intakes, i.e. 82% groundwater, while the installed "
            "capacity column (52.09 against 71.50 l/s) leans the other way because the 65 l/s "
            "Oropa intake carries no mean flow. The regional acts name the Valle Oropa springs as "
            "the source serving the acquedotto, and the second concession of the same springs is "
            "for drinking water, so Groundwater; low because the two columns of the register "
            "disagree. The Furia intake is a \"licenza di attingimento ... a integrazione delle "
            "portate provenienti dalle sorgenti\" (B.U. 31/2026). Operator per comune from OrSII "
            "2025, ATO 2 (Cordar Biella; BCV Acque S.p.A. from 1 May 2026)."
        ),
        water_body="",
        water_body_lat="",
        water_body_lon="",
    )

    print(f"{touched} rows updated")
    if write:
        fieldnames = list(rows[0].keys())
        with CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("written", CSV_PATH)


if __name__ == "__main__":
    main(write="--write" in sys.argv)

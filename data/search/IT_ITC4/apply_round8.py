#!/usr/bin/env python3
"""Round 8 of the Lombardia (ITC4) search: the seven comuni left with a per-comune
statement outside PGTWEB's four componenti.

Round 7 ran out of PGTWEB text. This round goes to what the earlier rounds had not
opened for these comuni: the comune's own PGT portal (Besozzo, Gavirate), the
provincial PGT archive (Inarzo, already in the PGTWEB cache but never read for the
supply chapter), the ATO Brescia determinations (Calvisano), the Gazzetta Ufficiale
drinking-water concessions (Bione) and two Piano dei Servizi texts of PGTWEB that
round 7's title filter had skipped (Polaveno, Carpenedolo).

Each decision carries a `text` file and a `quote`; the script refuses to write a row
when the quote is not found in that file. Rows are only moved from `needs check` to
`found`; no `found` row is modified or deleted.

    python data/search/IT_ITC4/apply_round8.py
"""
import csv
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV = BASE.parent / "IT_ITC4.csv"
PGT = ("Regione Lombardia, PGTWEB - archivio dei PGT comunali "
       "(elaborati del PGT: componente geologica, documento di piano, piano dei servizi)")
PGTURL = "https://www.multiplan.servizirl.it/pgtwebn/#/public/dettaglio-piano/{}/dati-generali"

D = {}

D["012013"] = dict(
    cat="Groundwater", year=2011,
    text="/tmp/opencode/bz_rel.txt",
    quote="Il comune di Besozzo possiede tre pozzi pubblici, la gestione degli acquedotti e dei pozzi è garantita dallo stesso Comune. I pozzi attualmente in funzione sono tre",
    en="The geological relation of the PGT states that the comune owns three public wells, all in "
       "operation (Pozzo 4, 5 and 6 at Fornace Cappè), and that the comune itself ran the aqueducts "
       "and the wells; the same water system is also fed by the Nord Campo dei Fiori springs, which "
       "Alfa recorded as feeding Besozzo",
    src="Comune di Besozzo (VA), PGT 2011 - componente geologica, relazione generale",
    url="https://mycity.s3.sbg.io.cloud.ovh.net/3956150/2007-2011-PGT-BESOZZO_RELAZ-GENER.pdf",
    notes="comune-level: the geological relation of Besozzo's PGT gives the three municipal wells "
          "(Pozzo 4 Fornace Cappè 32 m, Pozzo 5 54 m, Pozzo 6 50 m) that feed the acquedotto; the "
          "Nord Campo dei Fiori springs are the other source of the same system (ATO Varese, accordo "
          "2020: Besozzo is one of the 'comuni alimentati dalle sorgenti Nord Campo dei Fiori'), and "
          "springs and wells are both groundwater, so no share is needed. No lake or river intake "
          "serves Besozzo: the Leggiuno lake intake of the ATO scheme belongs to Leggiuno alone "
          "(round 5). ATO Varese Piano d'Ambito Tabella 49 lists 8 wells + 2 springs + 1 surface "
          "intake for the Besozzo-Gavirate-Leggiuno scheme as a whole, which is why the scheme alone "
          "could not settle the comune.")


D["012072"] = dict(
    cat="Groundwater", year=2018,
    text="/tmp/opencode/gav_ra.txt",
    quote="L’acquedotto comunale, gestito dalla Società Metanifera di Gavirate s.p.a., viene alimentato tramite quattro pozzi (n. 3, 5, 6 e 7) e alcune sorgenti del Consorzio Nord Campo dei Fiori",
    en="The environmental report of the PGT variant, quoting the comune's geological study, states "
       "that the municipal aqueduct is fed by four wells (n. 3, 5, 6 and 7) and by springs of the "
       "Consorzio Nord Campo dei Fiori in Castello Cabiaglio, and that no spring inside the comune is "
       "used; the same report gives the volumes: the two main wells 65% and the consortium springs "
       "19% of the water put into the network",
    src="Comune di Gavirate (VA), VAS della variante al PGT - Rapporto ambientale, §1.9 (che trascrive "
        "lo Studio della componente geologica, idrogeologica e sismica del PGT, Studio Congeo 2012)",
    url="https://www.hlservizicloud.it/pgt/sites/default/files/users/012072/APPROVAZIONE%20VARIANTE%20GENERALE%202019/Documentazione%20completa/RAPPORTO%20AMBIENTALE.pdf",
    notes="comune-level: the comune's own PGT studies state the composition of the aqueduct - four "
          "wells plus the Nord Campo dei Fiori springs, no lake or river intake; wells 65% and springs "
          "19% of the volume released into the network (the remaining 16% is not attributed in the "
          "report). Wells and springs are both groundwater, so the category does not depend on that "
          "share. The ATO Varese scheme Besozzo-Gavirate-Leggiuno carries a lake intake, but it is the "
          "Leggiuno one (round 5), not Gavirate's.")


D["012082"] = dict(
    cat="Groundwater", year=2014,
    text="/tmp/opencode/pgt7/cache/264119.txt",
    quote="Il Comune non ha sul suo territorio pozzi o sorgenti ad uso idropotabile, e nemmeno ne è prevista una loro futura realizzazione. Il Comune di Inarzo è collegato all’acquedotto provinciale del “Barza”, con gestione degli impianti comunali da parte di ASPEM S.p.a.",
    en="The geological relation of Inarzo's PGT states that the comune has no drinking-water well or "
       "spring on its territory, none is planned, and that the comune is connected to the provincial "
       "\"Barza\" aqueduct, whose municipal plants are run by ASPEM",
    src=PGT,
    url=PGTURL.format(67440),
    notes="comune-level: Inarzo's own PGT states the comune has no well or spring and is fed by the "
          "provincial Barza aqueduct; ATO Varese Piano d'Ambito Tabella 49 gives 'ACQUEDOTTO "
          "PROVINCIALE BARZA' 6 wells, no spring and no surface intake, the same inference round 6 "
          "used for Bodio Lomnago, Ranco, Cazzago Brabbia and Galliate Lombardo. Elaborato "
          "'RELAZIONE' (componente geologica) in PGTWEB, piano 67440.")


D["017034"] = dict(
    cat="Groundwater", year=2024,
    text="/tmp/opencode/calv.txt",
    quote="il Comune di Calvisano è privo della rete acquedottistica (l’approvvigionamento idrico avviene tramite pozzi privati)",
    en="The determination of the ATO Brescia states that the comune of Calvisano has no aqueduct "
       "network and that its drinking water comes from private wells; the aqueduct under construction "
       "is to be fed by three new municipal wells (Viadana, Mezzane and the capoluogo) with their "
       "reservoirs",
    src="Ufficio d'Ambito di Brescia, Determinazione dirigenziale n. 8 del 2024 (rete fognaria ed "
        "acquedottistica nel Comune di Calvisano - lotto VII stralcio 1)",
    url="https://www.aato.brescia.it/wp-content/uploads/2024/03/Determinazione-Dirigenziale-n.-8-2024.pdf",
    notes="comune-level: the ATO's own determination describes Calvisano as a comune without an "
          "aqueduct where supply happens through private wells; the new municipal network (A2A Ciclo "
          "Idrico, in construction) is fed by three new wells and reservoirs. Wells only, no spring or "
          "surface intake is named for the comune. ATS Brescia lists Calvisano among its six comuni in "
          "autogestione, which is consistent with this state of fact.")


D["017019"] = dict(
    cat="Groundwater", year=1998,
    text="/tmp/opencode/gu_bione.txt",
    quote="il comune di Bione ha chiesto la concessione trentennale a sanatoria per derivare dalle sorgenti di Pore, Pae, Salt de Carne', Santellina, Quabba e Sopaello in comune di Bione, complessivi mod. medi 0,0521 (l/s 5,21) di acqua ad uso potabile",
    en="The Gazzetta Ufficiale publishes the comune of Bione's application for a thirty-year "
       "concession, granted as a sanatoria, to derive drinking water from six springs in the comune - "
       "Pore, Pae, Salt de Carné, Santellina, Quabba and Sopaello - for a mean 5.21 l/s",
    src="Gazzetta Ufficiale della Repubblica Italiana, Parte Seconda n. 298 del 22-12-1998 (Regione "
        "Lombardia, Servizio Tecnico Amministrativo Provinciale di Brescia) - derivazione ad uso "
        "potabile, comune di Bione",
    url="https://www.gazzettaufficiale.it/atto/parte_seconda/caricaDettaglioAtto/originario?atto.codiceRedazionale=C-33045&atto.dataPubblicazioneGazzetta=1998-12-22",
    notes="comune-level: the drinking-water derivation of Bione is the six springs named in the "
          "concession (5.21 l/s for 30 years from 1997); the comune also runs a well at località Piano "
          "di Lò (procurement for the pump replacement, 2023, CIG Z253AB31A8). Springs and well are "
          "both groundwater and no surface intake is named. The concession text dates from 1998: it "
          "establishes the source type, not the 2026 volumes.")


D["017144"] = dict(
    cat="Groundwater", year=2009,
    text="/tmp/opencode/pgt7/cache/57045.txt",
    quote="Le sorgenti captate sono 2 (Savino e Madonnina); 3 sorgenti invece risultano dismesse.",
    en="The Piano dei Servizi relation of Polaveno, in the chapter on the aqueduct network (run by A2A "
       "and ASVT), lists the captured springs of the municipal aqueduct: two in use (Savino and "
       "Madonnina), three disused, and reports the quantitative shortfall of those springs in summer",
    src=PGT,
    url=PGTURL.format(10652),
    notes="comune-level: the 'Captazioni ed acquedotto' section of the Piano dei Servizi describes the "
          "municipal aqueduct (25.82 km of mains, A2A and ASVT) and names its captured springs - two in "
          "use, Savino and Madonnina - with no well or surface intake; the same page mentions the 2010 "
          "Accordo di Programma for an interconnection with Ome, Rodengo Saiano, Gussago and Brione to "
          "pump drinking water in summer, which does not change the kind (groundwater). Elaborato "
          "'PS 9_Relazione servizi' in PGTWEB, piano 10652.")


D["017039"] = dict(
    cat="Groundwater", year=2015,
    text="/tmp/opencode/pgt7/cache/286978.txt",
    quote="La rete dell’acquedotto è gestita da “Garda Uno S.p.A.”. L’ente gestore ha fornito al Comune di Carpenedolo il tracciato della rete dell’acquedotto dello stato di fatto con l’individuazione dei pozzi e dei serbatoi.",
    en="The Piano dei Servizi relation of Carpenedolo, in the 'Rete acquedotto' chapter, states that "
       "the network is run by Garda Uno and that the operator supplied the trace of the aqueduct with "
       "the wells and the reservoirs marked on it",
    src=PGT,
    url=PGTURL.format(80780),
    notes="comune-level: the Piano dei Servizi reproduces the operator's (Garda Uno) state-of-fact "
          "aqueduct network for Carpenedolo, made of wells and reservoirs, with no spring or surface "
          "intake named anywhere in the relation; Carpenedolo does not face Lake Garda. Elaborato "
          "'PIANO DEI SERVIZI - Relazione' in PGTWEB, piano 80780.")


def flat(text):
    t = re.sub(r"[ \t]+", " ", text)
    t = re.sub(r"\s*\n\s*", " ", t)
    return re.sub(r"\s+", " ", t)


def has(haystack, needle):
    return flat(needle).lower() in haystack.lower()


def main():
    rows = list(csv.DictReader(CSV.open()))
    header = list(rows[0].keys())
    moved = skipped = 0
    for r in rows:
        d = D.get(r["lau_id"])
        if not d:
            continue
        if r["status"] != "needs check":
            print("SKIP (already found)", r["lau_id"], r["municipality"])
            skipped += 1
            continue
        text = flat(Path(d["text"]).read_text(errors="ignore"))
        if not has(text, d["quote"]):
            print("QUOTE NOT FOUND", r["lau_id"], d["text"], d["quote"][:80])
            skipped += 1
            continue
        r["status"] = "found"
        r["found_category"] = d["cat"]
        r["confidence"] = "medium"
        r["evidence"] = f'{d["en"]} ["{d["quote"]}"]'
        r["source_name"] = d["src"]
        r["source_url"] = d["url"]
        r["year"] = str(d["year"])
        r["notes"] = d["notes"]
        r["water_body"] = ""
        r["water_body_lat"] = ""
        r["water_body_lon"] = ""
        moved += 1
        print("moved", r["lau_id"], r["municipality"], d["cat"])
    with CSV.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"moved {moved}, skipped {skipped}")
    return 0 if skipped == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

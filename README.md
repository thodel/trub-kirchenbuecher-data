# Kirchenbücher Trub: Personen

Tauf-, Ehe- und Totenrodel der Pfarrei Trub (Emmental), Staatsarchiv des Kantons Bern, K Trub 1–32,
1588–1875. Bilder: Transkribus-Sammlung 23824 «StABE_Kirchenbücher-Trub» (32 Dokumente, 5528 Aufnahmen).

Eine **Leseprobe**, dazu die Bände 18, 19, 20, 26 und 27 ganz: maschinell gelesen, von niemandem geprüft. Der Viewer (`site/`) folgt dem der
Thuner Missiven, stellt aber die Personen ins Zentrum. Stand 1.1.2027.

Seite: https://thodel.github.io/trub-kirchenbuecher-data/ (ohne Seitenbilder, weil deren Rechte nicht geklärt
sind; liegen sie lokal in `site/img/`, zeigt der Viewer sie unter `localhost` an).

## Gelesen

- 164 Halbseiten mit Einträgen: eine Stichprobe über fast alle Bände, dazu zusammenhängend Taufen
  1838–40 und 1859–62 (K Trub 11) und Todesfälle 1861–63 (K Trub 30).
- **K Trub 26 und 27 vollständig** (597 Halbseiten, 4245 Ehen): Eherodel 1853–1875, mit Heimatort, Wohnort,
  Taufdatum, Eltern, Verkündung und Trauort. Geprüft am Register und an den Trautagen, die die Bände 18 bis 20 nennen.
- **K Trub 18, 19 und 20 vollständig** (1508 Halbseiten, 9521 Taufen): Taufrodel der auswärts getauften Bürger von Trub,
  1842–1852 (2567), Januar 1853 bis August 1865 (3409) und 1865–1875 (3545), mit Taufort; einzelne Taufen sind erst
  später nachgetragen. Dazu die Namensregister am Schluss der Bände (125 Halbseiten), unabhängig gelesen und nur als
  Prüfung verwendet (`scripts/index19.py`).
- 252 Halbseiten Namensregister der Eherodel 1835–1875 (K Trub 25–27), vollständig.

## Aufbau

| Ort | Inhalt |
|---|---|
| `readings/` | Lesungen (Claude Opus 5.6; Gegenlesung Sonnet 5.6; Kraken), Ausschnitte `halves.json` |
| `prompts/` | Anweisungen für Einträge und Register |
| `scripts/build_data.py` | Einträge, Personen, Beziehungen, Prüfungen → `site/data/` |
| `scripts/index19.py` | Taufen der Bände 18–20 gegen das Namensregister des jeweiligen Bandes |
| `scripts/measure19.py` | wie oft die lockerere Regel für Elternpaare falsch läge |
| `scripts/measure_rare.py` | ob ein seltenes Paar von Familiennamen als Beleg genügt |
| `scripts/measure_weddings.py` | Ehen gegen die Trautage in den Bänden 18–20, unmögliche Lebensläufe |
| `scripts/compare.py` | zwei Leser im Vergleich (Abweichung, nie Qualität) |
| `scripts/link_vs.py` | Treffer in Vernetzte Schweiz → `links/vernetzte_schweiz.json` |
| `scripts/link_faelle.py` | einzeln geprüfte Fälle aus dem Vergleich der Taufen mit den Adressbüchern (Beruf, Haushalt, anderer Heimatort), ergänzt dieselbe Datei |
| `scripts/link_gericht.py` | Einträge der Turmbücher und Chorgerichtsmanuale, die einen Ort nennen (Orte, keine Personen) → `site/data/gericht.json` |
| `scripts/genealogie.py` | Stammbäume ab drei Generationen; ergänzte Verbindungen mit Stufe und Probe → `genealogy.json` |
| `scripts/finish.py` | `vs.json`, `quality.json` |
| `scripts/images.py` | Seitenbilder für den Viewer → `site/img/` (nicht im Repo, Rechte ungeklärt) |
| `ops/fetch_transkribus.py` | Abruf der Aufnahmen auf tei |

    python scripts/build_data.py
    python scripts/compare.py
    python scripts/link_vs.py ../vernetzte-schweiz
    python scripts/link_faelle.py ../vernetzte-schweiz
    python scripts/link_gericht.py ../vernetzte-vormoderne
    python scripts/finish.py
    python tests/test_data.py

`images.py` braucht Pillow, alles andere nur die Standardbibliothek.

## Zusammenführen von Personen

Nie nach dem Namen allein. Der Grund steht bei jeder Person (`why`):

1. Tod ↔ Taufe: Das Alter führt auf den Geburts- oder Tauftag, die Eltern stimmen.
2. Trauung ↔ Taufe: angegebenes Taufdatum und Name.
3. Eltern mehrerer Kinder: beide Namen und beide Grossväter, oder ein Grossvater und der Hof oder Taufort,
   oder derselbe Trautag. Nur in den Bänden 18–20 genügen beide Namen und ein Grossvater oder der Taufort, wenn nichts
   widerspricht; wo beide Grossväter genannt sind, bestätigt sich das in 97 % der Paare (`measure19.py`).
4. Trauung ↔ Taufe eines Kindes: beide Namen und mindestens ein Vater (bei den Bänden 18–20 auch Trautag oder Ort),
   kein Widerspruch.
5. Gleiches Paar mit seltener Verbindung der Familiennamen (höchstens einmal im Register 1835–1875): alle vier Namen,
   kein Widerspruch. Wo die Väter genannt sind, bestätigen sie das in 98,6 % der Vergleiche (`measure_rare.py`).

Widersprechen sich genannte Eltern, auch über mehrere Generationen, wird nicht zusammengeführt.

Schwächeres erscheint als «möglich». Paten bleiben getrennt.
In Band 19 ist «Blumer/Blumier» zu Blunier berichtigt (am Bild geprüft, so auch das Register); im Text steht die Lesung.
Paare, die nur im Register stehen, haben ein nach der Seitenzahl geschätztes Jahr.

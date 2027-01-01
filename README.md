# Kirchenbücher Trub: Personen

Tauf-, Ehe- und Totenrodel der Pfarrei Trub (Emmental), Staatsarchiv des Kantons Bern, K Trub 1–32,
1588–1875. Bilder: Transkribus-Sammlung 23824 «StABE_Kirchenbücher-Trub» (32 Dokumente, 5528 Aufnahmen).

Eine **Leseprobe**, dazu Band 19 ganz: maschinell gelesen, von niemandem geprüft. Der Viewer (`site/`) folgt dem der
Thuner Missiven, stellt aber die Personen ins Zentrum. Stand 31.12.2026.

Seite: https://thodel.github.io/trub-kirchenbuecher-data/ (ohne Seitenbilder, weil deren Rechte nicht geklärt
sind; liegen sie lokal in `site/img/`, zeigt der Viewer sie unter `localhost` an).

## Gelesen

- 191 Halbseiten mit Einträgen: eine Stichprobe über fast alle Bände, dazu zusammenhängend Taufen
  1838–40 und 1859–62 (K Trub 11), Todesfälle 1861–63 (K Trub 30) und Ehen 1862/63 (K Trub 26).
- **K Trub 19 vollständig** (490 Halbseiten, 3409 Taufen): Taufrodel der auswärts getauften Bürger von Trub,
  Januar 1853 bis August 1865, mit Taufort. Dazu das Namensregister am Schluss des Bandes (28 Halbseiten),
  unabhängig gelesen und nur als Prüfung verwendet (`scripts/index19.py`).
- 252 Halbseiten Namensregister der Eherodel 1835–1875 (K Trub 25–27), vollständig.

## Aufbau

| Ort | Inhalt |
|---|---|
| `readings/` | Lesungen (Claude Opus 5.6; Gegenlesung Sonnet 5.6; Kraken), Ausschnitte `halves.json` |
| `prompts/` | Anweisungen für Einträge und Register |
| `scripts/build_data.py` | Einträge, Personen, Beziehungen, Prüfungen → `site/data/` |
| `scripts/index19.py` | Taufen von Band 19 gegen das Namensregister des Bandes |
| `scripts/measure19.py` | wie oft die lockerere Regel für Elternpaare falsch läge |
| `scripts/compare.py` | zwei Leser im Vergleich (Abweichung, nie Qualität) |
| `scripts/link_vs.py` | Treffer in Vernetzte Schweiz → `links/vernetzte_schweiz.json` |
| `scripts/finish.py` | `vs.json`, `quality.json` |
| `scripts/images.py` | Seitenbilder für den Viewer → `site/img/` (nicht im Repo, Rechte ungeklärt) |
| `ops/fetch_transkribus.py` | Abruf der Aufnahmen auf tei |

    python scripts/build_data.py
    python scripts/compare.py
    python scripts/link_vs.py ../vernetzte-schweiz
    python scripts/finish.py
    python tests/test_data.py

`images.py` braucht Pillow, alles andere nur die Standardbibliothek.

## Zusammenführen von Personen

Nie nach dem Namen allein. Der Grund steht bei jeder Person (`why`):

1. Tod ↔ Taufe: Das Alter führt auf den Geburts- oder Tauftag, die Eltern stimmen.
2. Trauung ↔ Taufe: angegebenes Taufdatum und Name.
3. Eltern mehrerer Kinder: beide Namen und beide Grossväter, oder ein Grossvater und der Hof oder Taufort,
   oder derselbe Trautag. Nur in Band 19 genügen beide Namen und ein Grossvater oder der Taufort, wenn nichts
   widerspricht; wo beide Grossväter genannt sind, bestätigt sich das in 97 bzw. 98 % der Paare (`measure19.py`).
4. Trauung ↔ Taufe eines Kindes: beide Namen und mindestens ein Vater (bei Band 19 auch Trautag oder Ort),
   kein Widerspruch.

Widersprechen sich genannte Eltern, auch über mehrere Generationen, wird nicht zusammengeführt.

Schwächeres erscheint als «möglich». Paten bleiben getrennt.
In Band 19 ist «Blumer/Blumier» zu Blunier berichtigt (am Bild geprüft, so auch das Register); im Text steht die Lesung.
Paare, die nur im Register stehen, haben ein nach der Seitenzahl geschätztes Jahr.

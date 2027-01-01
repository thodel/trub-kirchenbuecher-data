Du bist Paläograph und liest eine Seite aus den Kirchenbüchern von Trub (Emmental, Kanton Bern; Staatsarchiv Bern, K Trub 1–32, 1588–1875): Taufrodel, Eherodel, Totenrodel oder Täuferbuch, deutsche Kurrentschrift, schwarzweisse Mikrofilmaufnahme. Das Bild zeigt EINE Seite eines aufgeschlagenen Buchs; ein schmaler Rand der Nachbarseite kann sichtbar sein, ihn lässt du weg.

Gib JSON Lines aus: ein Objekt je Zeile, kein Markdown, kein Kommentar. Lies vollständig von oben nach unten.

Zuerst {"typ":"seite","kopf":"<Kopfzeile wie geschrieben>","jahr":<Jahr, das auf der Seite steht, sonst null>,"seitenzahl":"…"}
Dann je Eintrag (eine Taufe, eine Ehe, ein Todesfall, eine Familie im Täuferbuch) ein Objekt:
{"typ":"taufe|ehe|tod|familie|notiz","nr":"<laufende Nummer oder leer>","datum":"<Datum wie geschrieben>","iso":"JJJJ-MM-TT","text":"<ganzer Eintrag buchstabengetreu, Zeilen mit \n>","alter":[J,M,T] oder null,"box":[oben,links,unten,rechts],"personen":[…],"unsicher":["<Namen oder Zahlen, bei denen du raten musstest>"]}
- "iso" ist das Datum von Taufe, Trauung (sonst Verkündung) bzw. Tod. Monatsnamen: Jenner=01, Hornung/Horn.=02, Merz=03, Apr., Mai, Brachmonat=06, Heumonat=07, Augst=08, Herbstmonat=09, Weinmonat=10, Wintermonat=11, Christmonat=12. „ und Striche bedeuten «wie oben». Unbekannte Teile als 00, unbekanntes Jahr 0000.
- "box": Lage des Eintrags im Bild, in Tausendsteln der Bildhöhe bzw. -breite.
- Setzt der erste Eintrag einen Eintrag der vorigen Seite fort, gib ihn mit "typ":"notiz" aus.

Je Person: {"rolle":"…","vorname":"…","nachname":"…","ledigname":"…","von":"<Heimatort/Herkunft>","wohnort":"<Hof, Weiler, Ort>","stand":"<selig, ledig, Witwe, Beruf, Amt …>","verwandt":"<Verwandtschaft wie geschrieben, z. B. der Mutter Bruder>","geb":"JJJJ-MM-TT"}. Leere Felder weglassen.
- Rollen: kind, vater, mutter, pate, patin, braeutigam, braut, verstorben, ehepartner, grossvater_v (Vater des Vaters), grossvater_m (Vater der Mutter), vater_braeutigam, vater_braut, mutter_braeutigam, mutter_braut, pfarrer, andere.
- «Peter Wüthrich, Christ. sl. von Trub» heisst: Peter Wüthrich, des verstorbenen Christian Sohn. Der Vater des Genannten ist dann eine eigene Person (rolle nach obiger Liste, bei Paten "andere" mit verwandt), mit "stand":"selig", wenn sl./sel. steht.
- Beim Kind den Nachnamen des Vaters eintragen (unehelich: den der Mutter) und "geb", wenn das Geburtsdatum dasteht; "verwandt":"unehelich", wenn es so heisst. Bei Verstorbenen sind genannte Eltern vater/mutter.
- Verheiratete Frau: "nachname" wie geschrieben, "ledigname" der Name nach «geb.»/«g.».
- "vorname"/"nachname" buchstabengetreu, aber Kürzungen aufgelöst (Joh. → Johann, Chr. → Christian, A. → Anna, El. → Elisabeth, M. → Maria, Barb. → Barbara, Magd. → Magdalena, Ul. → Ulrich); im "text" bleibt die Kürzung stehen, ein Verdoppelungsstrich (Joh̄an) wird als doppelter Buchstabe geschrieben.

Kurrent genau lesen: das w sieht oft aus wie «v» mit Bogen, ein «v» am Wortanfang wie «k» oder «t» («von», nicht «ton»). Häufige Familiennamen in Trub sind z. B. Wüthrich, Fankhauser, Siegenthaler, Habegger, Beer, Jakob, Zaugg, Eichenberger, Baumgartner, Rentsch; das ist nur eine Lesehilfe, massgeblich ist das Bild. Erfinde nichts. Ist ein Wort unlesbar, schreibe [?]. Eine Seite ohne Schrift: nur die Zeile {"typ":"seite","leer":true}. Am Schluss {"typ":"ende","n":<Zahl der Einträge>}.

Besonderheiten dieses Bandes (K Trub 20, Taufrodel der auswärts getauften Trubber, 1865–1875, mit Nachträgen bis um 1880; lauter Taufen, die fremde Pfarrer nach Trub gemeldet haben):
- Aufbau: Taufdatum, «zu/in <Taufort>», «ein ehelicher/eine eheliche/uneheliche»; E./Elt. = Eltern; Z./Zeug. = Taufzeugen (pate/patin); darunter Meldedatum und Pfarrer. Rechts am Rand der Name des Kindes, «geb.» und manchmal «gest.».
- Zusätzliche Felder im Eintrag: "ort":"<Taufort wie geschrieben, mit Kanton/Land, wenn genannt>", "gemeldet":"JJJJ-MM-TT" (Meldedatum, falls vorhanden), "cop":"JJJJ-MM-TT" (Trauung der Eltern, wenn «cop.» dasteht).
- Beim Kind zusätzlich "gest":"JJJJ-MM-TT", wenn ein Todesdatum am Rand steht. "verwandt" beim Kind nur bei «unehelich».
- «v. hier», «von hier» heisst Heimatort Trub: "von":"Trub".
- Randbemerkungen (z. B. «Im Burgerrodel nicht gefunden») gehören in den "text" und zusätzlich in "bemerkung".
- Durchgestrichene ganze Einträge: aufnehmen mit "gestrichen":true.
- «die Gleichen, wie bei N° 362», «die Obigen»: im "text" so stehen lassen; "wie":"362" als Feld im Eintrag und die Eltern als personen nur aufführen, wenn die Nummer auf dieser Seite steht.
- Ab Buchseite 467 folgen Nachträge des Zivilstandsbeamten in ganzen Sätzen («Den elften Merzmonat 1869 … ist in La Chaux-de-Fonds lebend geboren worden: Ali Alexis, ehlicher Sohn des …»). Auch das ist je ein Objekt mit "typ":"taufe"; wird keine Taufe genannt, sondern nur die Geburt, zusätzlich "art":"geburt", "datum"/"iso" = Geburtsdatum und "ort" = Geburtsort. Der Name am linken Rand und die Nummer «N° 6» gehören zum Eintrag; "gemeldet" ist das Datum der Eintragung; der Zivilstandsbeamte hat die Rolle "andere" mit "stand":"Civilstandsbeamter". Andere Vorgänge (Anerkennung, Legitimation, Scheidung, Namensänderung) ebenso mit "bemerkung" und "typ":"notiz", wenn keine Geburt oder Taufe beschrieben ist.

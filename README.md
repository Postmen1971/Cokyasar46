# Invasion Bodenfeld

Ein Regime will Freiheit und Demokratie abschaffen. Ali und sein Team stellen sich ihm in den Weg. 3D-Actionspiel für Handy, Tablet und PC. Läuft im Browser, ohne Installation.

**Online spielen:** https://postmen1971.github.io/Cokyasar46/ (großes C in der Adresse). Am Handy im Querformat.
Lokal braucht es einen kleinen Webserver, zum Beispiel `python3 -m http.server` im Ordner. Ein Doppelklick auf `index.html` reicht nicht.

## Inhalt

- 30 Aufträge, davon 18 in Göppingen rund um die Karl-Schurz-Straße, die übrigen in Wald, Gebirge, Schnee, Wüste und Industrie, bei Tag, Nacht, Nebel, Regen, Sturm und Sandsturm
- 7 Sturmangriffe mit großem Team, 8 Sturmwaffen von der Pistole bis zur Panzerfaust, dazu ein Artillerieschlag nach 7 Treffern in Serie
- Überraschungen im Sturmangriff: Wachhunde und ein Hubschrauber, der Gegner am Seil absetzt und abgeschossen werden kann (`js/ueberraschung.js`)
- Scharfes, ruhiges Bild durch zeitliche Hochrechnung (`js/bild.js`), federnde Kamera und Waffe, Hülsen und Einschusslöcher (`js/gefuehl.js`), Schlachtkulisse mit Rauchsäulen, Leuchtspuren und Flugzeugen (`js/stimmung.js`)
- Lebendiges Bodenfeld: plastische Fenster mit Spiegelung des Himmels, Klappläden, vereinzelt ein Blumenkasten, abends beleuchtete Fenster (`js/pracht.js`)
- Sieben Autoformen mit spiegelndem Lack (`tools/blender/autos2.py`), vier Sorten Gegner (`sold3.py`)
- Mittendrin: Anflug im Hubschrauber, Erwachen nach einer Explosion, Ausbruch aus der Deckung, umgeworfen werden, Zweikampf Mann gegen Mann (`js/szene.js`)
- Geschichte und Gespräche: rund 300 aufgenommene Sätze von Wolf, Bär, Falke, Luchs, Kommando, General Voss und den Gegnern, ohne ständige Wiederholung (`js/drehbuch.js`, `js/funk.js`)
- Gefangene Wesen bewachen Punkte. Wer das Halsband zerstört, befreit sie, dann kämpfen sie für Ali. Endgegner ist der Drache, der Phönix rettet Ali einmal (`js/waechter.js`, `js/fabel.js`)
- Musik, die mit dem Gefecht mitgeht, live im Gerät erzeugt (`js/musik.js`)
- Ungeheuer auf echtem Menschenkörper (Grundkörper MakeHuman, CC0), in Blender geformt und gebacken (`tools/blender/mensch`)
- Trümmer, Autos und Hausteile fallen mit Jolt Physics (`js/physik.js`, `lib/jolt`, MIT)
- HDR-Licht mit automatischer Belichtung, filmisches Tone Mapping, weiche Schatten, Wolkenschatten und Oberflächen aus prozeduralem Rauschen
- Punkte mit Serien, Medaillen und Bestenliste, gespeichert auf dem jeweiligen Gerät
- Eigenes Team in Grün mit blauen Armbinden, Gegner in Schwarz mit roten
- Karl-Schurz-Straße von Nr. 22 bis zur Kurve vor der Bank: über 20 Häuser einzeln nach dem Straßenbild gebaut (`js/ksstr.js`)
- Das übrige Bodenfeld nach dem Luftbild: rund 240 Gebäude, 20 Straßen und etwa 1100 Bäume und Büsche an ihrem echten Platz, dazu Ulmer Straße, Fuchseckstraße mit den Neubauten und die Werkhöfe (`js/bodenfeld.js`, Karte in `js/karte.js`)
- Funkstimmen als Aufnahmen (`assets/stimme`), erzeugt mit dem offenen Modell Supertonic 3, Skripte in `tools/stimme`
- Einsatzarten: Aufklärung, Zielperson, Sabotage, Konvoi, Geiselbefreiung, Unterlagen, Gegenscharfschütze, eigenen Trupp schützen
- Ballistik mit Geschossabfall, Luftwiderstand und Seitenwind, abschaltbare Zielhilfe
- Gegner sehen, hören, suchen, gehen in Deckung und lösen Alarm aus
- 12 Dienstgrade, 4 Gewehre, 3 Optiken, Schalldämpfer, Tarnanzug, Nachtsicht, Wärmebild, Schutzweste

## Steuerung am PC

| Taste | Wirkung |
|---|---|
| W A S D | laufen |
| Shift | rennen, im Zielfernrohr Atem anhalten |
| C / X | ducken / hinlegen |
| Leertaste | springen |
| V / G | Messer / Handgranate |
| J | Artillerieschlag |
| Q, 1 bis 9 | Waffe wechseln |
| C im Rennen | rutschen |
| K | Kamera: automatisch, immer hinten, immer Ich-Sicht |
| H | Wolf und Luchs: folgen oder Auftrag ausführen |
| Maus links / rechts | schießen / Zielfernrohr |
| Mausrad | Vergrößerung |
| R, B, M, E | nachladen, Fernglas, Karte, benutzen |
| N / T | Nachtsicht / Wärmebild |
| Esc | Pause |

Handy und Tablet: Laufknopf unten links (weit nach vorn: rennen), rechts umsehen, Knöpfe am rechten Rand. Niedrige Mauern und Hecken werden von selbst übersprungen. Vom Startdach geht es am Seil hinunter.

## Aufbau

- `js/world.js` Gelände, Wald, Himmel, Wetter, Kollision
- `js/stadt.js` Göppingen: Häuser, Straßen, Autos, Schilder; `js/karte.js` Grundrisse und Straßenverlauf
- `js/punkte.js` Punkte, Rekorde, Medaillen
- `js/trees.js` Bäume
- `js/build.js` Gebäude, Fahrzeuge und die Einsatzorte
- `js/soldier.js` Soldaten und ihr Verhalten
- `js/gun.js` Gewehr und Arme, `js/sound.js` Geräusche und Funk
- `js/data.js` Aufträge, Dienstgrade, Ausrüstung
- `js/game.js` Spielablauf, Steuerung, Anzeige
- `js/blender.js` lädt die in Blender gebauten Fahrzeuge, Autos und Waffen; `assets/models/bewegung.json` enthält Gang, Anschlag und simulierte Stürze der Soldaten
- `tools/blender/` Werkstatt für Blender 5.3 (`pip install bpy`): Kanten runden, Schatten und Abnutzung backen, Körperphysik für Stürze, Fenster, Türen, Dachziegel, Soldatenausrüstung, Zweige, Mülltonnen, Sandsäcke
- `tools/` Skripte, mit denen Texturen und Modelle aufbereitet wurden

## Verwendetes Material

- Bäume, Farne, Ruinen: „Pine Forest“ von Poly Haven, über BabylonJS/Assets (CC0)
- Himmel: Poly Haven HDRIs (CC0)
- Bodentexturen: 0 A.D., © Wildfire Games, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), bearbeitet. Die bearbeiteten Texturen stehen unter derselben Lizenz.
- Soldaten und Bewegungen: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), © Microsoft, MIT (Lizenztext in `LICENSE-Rocketbox.md`), bearbeitet
- Ziegeltextur: aus dem three.js-Repository
- Blatt- und Rindenfotos: [ez-tree](https://github.com/dgreenheck/ez-tree), © 2024 Daniel Greenheck, MIT (`LICENSE-ez-tree.md`), bearbeitet
- Karte von Göppingen: © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright), ODbL. Die daraus abgeleiteten Daten in `js/karte.js` stehen unter derselben Lizenz. Häuser sind vereinfacht nachgebaut, Schule, Kirchen und Spielplatz sind weggelassen. Die Handlung ist erfunden.
- Schriftzug: Anton und Permanent Marker (Schriften unter SIL Open Font License und Apache 2.0)
- Titelbild: eigene Szene aus dem Spiel, in Blender gerendert (`tools/blender/titelbild.py`)
- three.js r170 (MIT)

## Simulator

`tools/simulator/` spielt die Aufträge auf einem nachgebildeten Handy (844×390, Fingerbedienung). Der Testspieler benutzt nur Stick, Wischen und Knöpfe und misst Kamera, Steuerung, Kameraden und Ergebnis.

    python3 -m http.server 8123
    python3 tools/simulator/simulator.py 0-29 --befehl beide --bilder 4 --aus /tmp/simulator

## Leistung

`js/leistung.js` misst die Bildzeit und wählt eine von vier Grafikstufen. Fest einstellbar unter Einstellungen, Grafik.

## Sturmangriff

`js/angriff.js`: Ali stürmt mit einem Team aus sechs bis neun Soldaten Punkt für Punkt durch die Karte. Sechs Angriffe, Gegnernachschub in Wellen, Nahkampf, vier Leben.
Waffen: Kalaschnikow, G-7, MG-5, MP-9, Flinte, P-17, Vorschlaghammer (modelliert in `tools/blender/waffen2.py`) und das gewählte Scharfschützengewehr. Werte stehen in `js/data.js`.

## Heldenkräfte und zerstörbare Welt

- **Heilen** (Taste L): einmal je Einsatz, sobald Ali verletzt ist.
- **Schutzschild** (Taste U): unter 65 Leben, hält 9 Sekunden, lädt danach 30 Sekunden.
- **Superbombe** (Taste O): einmal je Einsatz nach dem sechsten Gegner, reißt mindestens drei Häuser um, wo so viele beieinander stehen.
- **Zerstörung** (`js/zerstoerung.js`): Häuser, Fenster, Autos, Zäune, Hecken, Laternen, Tonnen. Jedes Ding merkt sich beim Bauen seine Dreiecke in den gemeinsamen Netzen.

## Umdrehen

Stick ganz nach unten ziehen: Ali dreht sich um und rennt zurück (in den Einstellungen abschaltbar). Halb nach unten: rückwärts gehen. Dazu ein Umdrehen-Knopf neben dem Stick, am PC Taste Y.

## Jeder Start ist anders (`js/vielfalt.js`)

Tageszeit, Wetter, Stellungen, Gegnertypen, Zusatzaufgabe und Angriffsweg werden bei jedem Start gewürfelt. Im Sturmangriff wechseln die Aufgaben je Punkt (einnehmen, Munition sprengen, Anführer, Unterlagen, Gefangener, Gegenangriff) und die Überraschungen (Artillerie, Panzerwagen, Hinterhalt, Nebel, Versorgungskiste, Hunde, Hubschrauber, Monster).

## Trolle (`js/troll.js`, Modelle: `tools/blender/troll.py`)

Drei Arten (Brocken, Steinriese, Hornbestie), 2,7 bis 7,4 m groß, auf beiden Seiten. Besonderheiten: Feuer, Panzer, Heilung. Ankunft im Rollkäfig, aus dem Hubschrauber oder aus dem Boden.

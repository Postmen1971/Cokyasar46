# Ali: Scharfschütze

3D-Scharfschützenspiel für Handy, Tablet und PC. Läuft im Browser, ohne Installation.

**Online spielen:** in GitHub unter *Settings → Pages* den Branch `main` auswählen. Danach ist das Spiel unter `https://postmen1971.github.io/Cokyasar46/` erreichbar.
Lokal braucht es einen kleinen Webserver, zum Beispiel `python3 -m http.server` im Ordner. Ein Doppelklick auf `index.html` reicht nicht.

## Inhalt

- 30 Aufträge in Wald, Gebirge, Schnee, Wüste, Stadt und Industrie, bei Tag, Nacht, Nebel, Regen, Sturm und Sandsturm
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
| Maus links / rechts | schießen / Zielfernrohr |
| Mausrad | Vergrößerung |
| R, B, M, E | nachladen, Fernglas, Karte, benutzen |
| N / T | Nachtsicht / Wärmebild |
| Esc | Pause |

Handy und Tablet: links laufen, rechts umsehen, Knöpfe am rechten Rand.

## Aufbau

- `js/world.js` Gelände, Wald, Himmel, Wetter, Kollision
- `js/build.js` Gebäude, Fahrzeuge und die Einsatzorte
- `js/soldier.js` Soldaten und ihr Verhalten
- `js/gun.js` Gewehr und Arme, `js/sound.js` Geräusche und Funk
- `js/data.js` Aufträge, Dienstgrade, Ausrüstung
- `js/game.js` Spielablauf, Steuerung, Anzeige
- `tools/` Skripte, mit denen Texturen und Modelle aufbereitet wurden

## Verwendetes Material

- Bäume, Farne, Ruinen: „Pine Forest“ von Poly Haven, über BabylonJS/Assets (CC0)
- Himmel: Poly Haven HDRIs (CC0)
- Bodentexturen: 0 A.D., © Wildfire Games, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), bearbeitet. Die bearbeiteten Texturen stehen unter derselben Lizenz.
- Soldaten und Bewegungen: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), © Microsoft, MIT (Lizenztext in `LICENSE-Rocketbox.md`), bearbeitet
- Ziegeltextur: aus dem three.js-Repository
- three.js r170 (MIT)

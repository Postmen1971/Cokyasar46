# Çokyaşar Bike

Mountainbike-Spiel im Browser: Abfahrt vom Berg durch das Dorf Çokyaşar bei Kahramanmaraş.

**Starten:** `index.html` öffnen, oder über GitHub Pages (Settings → Pages → Branch `main`).

## Steuerung

| | Handy / Tablet | Computer |
|---|---|---|
| Lenken | links wischen | Pfeile oder A / D |
| Springen | Knopf „Springen“ | Leertaste |
| Turbo | Knopf „Turbo“ halten | Pfeil hoch oder W |
| Bremsen | – | Pfeil runter oder S |
| Anhalten und umschauen | Knopf „Schauen“ | Enter |

Getreten wird von allein. Beim Umschauen stehen Uhr und Gegner still.

## Dateien

- `map.js`: Straßen, Häuser und Wald in Metern
- `terrain.js`: Höhen und Bodenflächen
- `world.js`: baut Gelände, Häuser, Kaffeehaus, Friedhof, Bäume und Menschen
- `game.js`: Fahren, Gegner, Kamera, Steuerung, Ton
- `tools/`: damit wurden Karten- und Geländedaten erzeugt
- `lib/three.min.js`: three.js r160 (MIT)

## Quellen

Straßen, Häuser und Wald: © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright), ODbL.
Höhen: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (SRTM u. a.).
Bodenflächen: [Sentinel-2 cloudless 2016](https://s2maps.eu) von EOX IT Services GmbH (enthält veränderte Copernicus-Sentinel-Daten 2016 und 2017), CC BY 4.0, umgefärbt.

Die Häuser an der Hauptstraße sind dem echten Dorf nachempfunden, alle anderen in ähnlichem Stil frei gestaltet. Es sind keine Fotos von Google enthalten.

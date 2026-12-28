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

- `map.js`: Straßen, Häuser, Wald und Höhen in Metern
- `world.js`: baut Gelände, Häuser, Kaffeehaus, Friedhof, Bäume und Menschen
- `game.js`: Fahren, Gegner, Kamera, Steuerung, Ton
- `tools/extract.py`: damit wurden die Kartendaten erzeugt
- `lib/three.min.js`: three.js r160 (MIT)

## Quellen

Straßen, Häuser und Wald: © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright), ODbL.
Höhen: SRTM (NASA), abgerufen über Open Topo Data. Häuser und Menschen sind nachempfunden.

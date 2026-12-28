# MenuBouwer

Maakt het dvd-menu voor een USB-stick: één `index.html` die de ontvanger gewoon
dubbelklikt, met hoofdstukken, posters, een speler en een fotoboek. Geen installatie,
geen internet.

De MenuBouwer zelf is een klein programma zonder extra pakketten (alleen de
Python-standaardbibliotheek). Je start het, het scherm opent in je browser en daarin:

1. vul je de naam van de reis in en kies je de map op de USB-stick;
2. wijs je een map met video's aan (of losse bestanden) - de bouwer zoekt ze en neemt
   een poster met dezelfde naam automatisch mee;
3. doe je hetzelfde voor de foto's;
4. klik je op **Menu op de stick zetten**: de bouwer schrijft `index.html`,
   `afspeellijst.js` en `LEES-MIJ.txt` en kopieert je bestanden naar `videos\`,
   `posters\` en `fotos\`.

Daarnaast kun je **Downloaden als één HTML-bestand**: één `index.html` met alle
gegevens erin, zonder losse `afspeellijst.js`.

## Draaien vanaf de broncode

```bash
python main.py                  # scherm opent in de browser
python main.py --poort 8765     # vaste poort
python main.py --geen-browser   # alleen de server
python main.py --selftest rapport.json
```

Vereist Python 3.10 of nieuwer; er zijn geen extra pakketten nodig.

## Windows-versie bouwen

```bat
build_windows.bat
```

Levert `dist\MenuBouwer\MenuBouwer.exe` (map meeleveren als ZIP, niet als los
bestand). De bouwpijplijn in `.github/workflows/build.yml` doet hetzelfde op
`windows-latest` en zet de ZIP als release.

## Wat er in de uitvoer zit

| bestand | wat |
| --- | --- |
| `index.html` | het menuscherm (ook los te gebruiken, één bestand) |
| `afspeellijst.js` | titels, video's en foto's - met de hand aan te passen |
| `videos/`, `posters/`, `fotos/` | het materiaal, met relatieve paden |
| `LEES-MIJ.txt` | uitleg voor wie de stick krijgt |

## Huisstijl

Het scherm staat in de huisstijl van Werdens Media: licht, wit met veel ruimte, blauw accent.
Logo linksboven: het **officiele vectorbestand** uit de merkmap
(`werdens-kantoor/docs/brand/werdensmedia-logo.svg`, hier ook als `branding/werdensmedia-logo.svg`),
letterlijk en ongewijzigd in `bouwer/merk.py` ingebakken. Vector, dus scherp in het venster en op
papier, en geen los bestand dat in de verpakte versie kan ontbreken. De proef controleert dat de
ingebakken versie gelijk is aan de merkmap. De merken zijn handelsmerken van Werdens Media: niet
herkleuren en niet in delen gebruiken. Tagline `WERDENS MEDIA · HULPMIDDEL`, en deze tokens:

| rol | kleur |
| --- | --- |
| achtergrond | `#f4f7fb` |
| kaarten | `#ffffff` |
| lijn | `#e3eaf4` |
| tekst | `#0f172a` |
| accent | `#2ea3f2` |
| diep blauw | `#1e73be` |
| merkgradient | `#5ff0e8 → #2ea3f2 → #1e73be` |

De tabel met stijlen staat in `bouwer/ui.py` (één `<style>`-blok, geen losse CSS-bestanden);
`scripts/huisstijl.py` is de omzetting die het scherm van het donkere filmthema naar deze
huisstijl bracht en dient als naslag. Het exe-bestand krijgt het Werdens Media-icoon mee (`branding/app.ico`, gerasterd uit
hetzelfde vectorbestand op 16 t/m 256 pixels, via `--icon`).

## Ontwerpkeuzes

- **Alles relatief.** De stick krijgt op elke pc een andere stationsletter; paden
  buiten de doelmap worden alleen als `file://`-verwijzing opgenomen en dat levert
  een waarschuwing op.
- **Geen `fetch` in het menu.** Op `file://` blokkeert de browser dat; de gegevens
  staan daarom in een `<script>` of in `afspeellijst.js`.
- **Alleen `127.0.0.1`.** Verzoeken met een andere Host-regel worden geweigerd, zodat
  een willekeurige website in de browser geen bestanden op de stick kan laten schrijven.
- **Scherm in de browser in plaats van een eigen vensterkit**: daardoor is er geen
  Qt/tkinter nodig, blijft de exe klein en is de interface end-to-end te testen.

## Controles

```bash
python -m unittest discover -s tests -v      # kern
python main.py --selftest rapport.json       # server, zoeken, schrijven, exporteren
```

De selftest schrijft stap voor stap een rapport weg (met een sha256 van het scherm)
zodat een verpakte versie op Windows te vergelijken is met de proef op de
ontwikkelmachine.

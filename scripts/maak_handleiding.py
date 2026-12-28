"""Bouwt de handleiding van de MenuBouwer als HTML (A4-pagina's) klaar om naar PDF te printen.

Gebruik:  python scripts/maak_handleiding.py
Daarna:   chrome --headless --print-to-pdf=docs/Handleiding-MenuBouwer.pdf docs/handleiding.html
"""
from __future__ import annotations

import base64
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bouwer import merk  # noqa: E402

WORTEL = Path(__file__).resolve().parent.parent
BRON = WORTEL / "scratch"
DOCS = WORTEL / "docs"
BEELDEN = DOCS / "beelden"
# de schermafbeeldingen staan ook in docs/bron, zodat de handleiding uit de repo te maken is
BRONNEN = [DOCS / "bron", BRON]

HUISSTIJL = {
    "achtergrond": "#f4f7fb",
    "kaart": "#ffffff",
    "lijn": "#e3eaf4",
    "tekst": "#0f172a",
    "gedempt": "#5b6b80",
    "zwak": "#8a99ab",
    "accent": "#2ea3f2",
    "diep": "#1e73be",
    "accent-zacht": "#e8f4fe",
}


BADGES = {
    # nummer en het punt in de schermafbeelding (pixels), gemeten uit de levende pagina
    "bouwer-stap1": [(1, 30, 271), (2, 30, 350), (3, 30, 399), (4, 970, 470)],
    "bouwer-kiezer": [(1, 332, 151), (2, 332, 205), (3, 1262, 715)],
}


def teken_badges(img, punten):
    """Zet genummerde cirkels op de schermafbeelding (rood met witte rand)."""
    from PIL import ImageDraw, ImageFont

    tekening = ImageDraw.Draw(img)
    straal = 19
    rand = 3
    try:
        letter = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    except OSError:
        letter = ImageFont.load_default()
    for nummer, x, y in punten:
        tekening.ellipse([x - straal - rand, y - straal - rand, x + straal + rand, y + straal + rand],
                         fill="#ffffff")
        tekening.ellipse([x - straal, y - straal, x + straal, y + straal], fill="#e94f37")
        tekst = str(nummer)
        doos = tekening.textbbox((0, 0), tekst, font=letter)
        tekening.text((x - (doos[2] - doos[0]) / 2 - doos[0], y - (doos[3] - doos[1]) / 2 - doos[1]),
                      tekst, font=letter, fill="#ffffff")
    return img


def maak_beelden() -> dict[str, str]:
    """Screenshots verkleinen tot JPEG (houdt de PDF klein), pijlen erop, en namen teruggeven."""
    from PIL import Image

    BEELDEN.mkdir(parents=True, exist_ok=True)
    te_doen = [
        (BRON / "beelden/b1-leeg.png", "bouwer-stap1", 1600),
        (BRON / "beelden/b2-kiezer.png", "bouwer-kiezer", 1600),
        (BRON / "beelden/b3-ingevuld.png", "bouwer-ingevuld", 1600),
        (BRON / "beelden/b5-klaar.png", "bouwer-klaar", 1600),
        (BRON / "menu-beelden/1-startscherm.png", "menu-start", 1400),
        (BRON / "menu-beelden/2-menu.png", "menu-hoofdstukken", 1400),
        (BRON / "menu-beelden/3-speler.png", "menu-speler", 1200),
        (BRON / "menu-beelden/4-volgend-hoofdstuk.png", "menu-volgende", 1200),
        (BRON / "menu-beelden/6-galerij.png", "menu-fotos", 1200),
        (BRON / "menu-beelden/7-grote-foto.png", "menu-grote-foto", 1200),
        (BRON / "menu-beelden/8-smal-menu.png", "menu-smal", 620),
    ]
    uit: dict[str, str] = {}
    for pad, naam, breedte in te_doen:
        if not pad.is_file():                              # ook in docs/bron kijken
            for basis in BRONNEN:
                kandidaat = basis / pad.relative_to(BRON)
                if kandidaat.is_file():
                    pad = kandidaat
                    break
        if not pad.is_file():
            raise FileNotFoundError(f"schermafbeelding ontbreekt: {pad}")
        img = Image.open(pad).convert("RGB")
        if naam in BADGES:
            origineel = img.width
            img = teken_badges(img, BADGES[naam])
            if origineel != 1600:                     # coördinaten horen bij 1600 px breed
                img = img.resize((1600, round(img.height * 1600 / origineel)), Image.LANCZOS)
        if img.width > breedte:
            img = img.resize((breedte, round(img.height * breedte / img.width)), Image.LANCZOS)
        doel = BEELDEN / f"{naam}.jpg"
        img.save(doel, "JPEG", quality=88, optimize=True, progressive=True)
        uit[naam] = base64.b64encode(doel.read_bytes()).decode("ascii")
        print(f"  {naam}: {img.width}x{img.height}, {doel.stat().st_size // 1024} kB")
    return uit


def beeld(beelden: dict[str, str], naam: str, alt: str, klasse: str = "") -> str:
    return (f'<img class="scherm {klasse}" alt="{alt}" '
            f'src="data:image/jpeg;base64,{beelden[naam]}">')


def bouw_html(beelden: dict[str, str]) -> str:
    logo_uri = merk.logo_data_uri()     # het kleurverloop-merk uit de merkmap

    def voet(nummer: int, hoofdstuk: str) -> str:
        return (f'<div class="voet"><span>MenuBouwer &middot; Handleiding</span>'
                f'<span>{hoofdstuk}</span><span>pagina {nummer}</span></div>')

    return f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8">
<title>Handleiding MenuBouwer</title>
<style>
@page {{ size:A4; margin:0; }}
:root{{
  --achtergrond:{HUISSTIJL['achtergrond']}; --kaart:{HUISSTIJL['kaart']};
  --lijn:{HUISSTIJL['lijn']}; --tekst:{HUISSTIJL['tekst']}; --gedempt:{HUISSTIJL['gedempt']};
  --zwak:{HUISSTIJL['zwak']}; --accent:{HUISSTIJL['accent']}; --diep:{HUISSTIJL['diep']};
  --accent-zacht:{HUISSTIJL['accent-zacht']};
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,"DejaVu Sans",Arial,sans-serif;
}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;background:#fff;color:var(--tekst);font-family:var(--sans)}}
.pagina{{
  position:relative;width:210mm;height:297mm;padding:16mm 16mm 20mm;background:#fff;
  page-break-after:always;overflow:hidden;font-size:10.6pt;line-height:1.55;
}}
.pagina:last-child{{page-break-after:auto}}
h1{{font-size:26pt;line-height:1.1;margin:0;letter-spacing:-.01em}}
h2{{font-size:15pt;margin:0 0 3mm;letter-spacing:-.01em}}
h3{{font-size:11.5pt;margin:6mm 0 2mm}}
p{{margin:0 0 3mm;color:var(--gedempt)}}
p.lead{{color:var(--tekst);font-size:11.4pt}}
b,strong{{color:var(--tekst)}}
ul,ol{{margin:0 0 3mm;padding-left:6mm;color:var(--gedempt)}}
li{{margin-bottom:1.4mm}}
li b{{color:var(--tekst)}}
.merk{{font-size:8pt;letter-spacing:.22em;text-transform:uppercase;color:var(--diep);font-weight:700}}
.streep{{height:3px;width:34mm;background:linear-gradient(90deg,#5ff0e8,#2ea3f2,#1e73be);border-radius:3px;margin:3mm 0 6mm}}
.logo{{width:36mm;height:36mm;flex:none;align-self:flex-start;display:block;margin-bottom:7mm}}
.logo img{{width:100%;height:100%;object-fit:contain;display:block}}
.kop{{display:flex;align-items:center;gap:6mm;border-bottom:1px solid var(--lijn);padding-bottom:4mm;margin-bottom:6mm}}
.kop .logo{{width:13mm;height:13mm;flex:none;align-self:center;margin:0}}
.kop .logo img{{width:100%;height:100%;object-fit:contain;display:block}}
.kop .t{{font-size:9pt;color:var(--zwak)}}
.kop .t b{{display:block;font-size:12pt;color:var(--tekst);font-weight:600}}
.kader{{background:var(--kaart);border:1px solid var(--lijn);border-radius:4mm;padding:5mm;margin:0 0 4mm}}
.kader.zacht{{background:var(--accent-zacht);border-color:#cfe8fb}}
.kader h3{{margin-top:0}}
.stappen{{counter-reset:s;list-style:none;padding:0;margin:0}}
.stappen>li{{position:relative;padding-left:11mm;margin-bottom:3.4mm}}
.stappen>li::before{{
  counter-increment:s;content:counter(s);position:absolute;left:0;top:.2mm;width:7mm;height:7mm;
  border-radius:50%;background:linear-gradient(135deg,#2ea3f2,#1e73be);color:#fff;font-weight:700;
  font-size:9.5pt;display:flex;align-items:center;justify-content:center;
}}
.scherm{{display:block;width:100%;height:auto;border:1px solid var(--lijn);border-radius:3mm;background:#fff}}
.beeldvak{{position:relative;margin:0 0 4mm}}
.bijschrift{{font-size:8.6pt;color:var(--zwak);margin-top:1.6mm}}
.twee{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}
.twee .bijschrift{{margin-top:1.2mm}}
table{{width:100%;border-collapse:collapse;font-size:9.6pt}}
th{{text-align:left;font-size:8.4pt;letter-spacing:.1em;text-transform:uppercase;color:var(--zwak);
  border-bottom:1px solid var(--lijn);padding:0 2mm 1.6mm 0}}
td{{border-bottom:1px solid var(--lijn);padding:2.2mm 2mm 2.2mm 0;color:var(--gedempt);vertical-align:top}}
td b{{color:var(--tekst)}}
code,.code{{font-family:ui-monospace,Consolas,"DejaVu Sans Mono",monospace;font-size:9.4pt;
  background:var(--accent-zacht);border-radius:1.6mm;padding:.4mm 1.4mm;color:#144d80}}
.toets{{display:inline-block;border:1px solid #cbd8e8;border-bottom-width:2px;border-radius:1.6mm;
  padding:.4mm 2mm;font-size:9.2pt;color:var(--tekst);background:#fff;margin-right:1.2mm}}
.pijl{{position:absolute;border-radius:50%;background:#e94f37;color:#fff;font-weight:700;
  width:6.6mm;height:6.6mm;display:flex;align-items:center;justify-content:center;font-size:9.6pt;
  border:1.4px solid #fff;box-shadow:0 0 0 .8mm rgba(233,79,55,.28)}}
.tag{{position:absolute;background:#e94f37;color:#fff;font-size:8.6pt;font-weight:700;
  padding:.8mm 2.2mm;border-radius:99px;white-space:nowrap;box-shadow:0 1px 3px rgba(15,23,42,.25)}}
.voet{{position:absolute;left:16mm;right:16mm;bottom:9mm;display:flex;justify-content:space-between;
  gap:4mm;border-top:1px solid var(--lijn);padding-top:2.4mm;font-size:8.4pt;color:var(--zwak)}}
.donker{{position:relative;border-radius:3mm;overflow:hidden}}
.cover{{background:linear-gradient(160deg,#ffffff 55%,#eaf4fd);display:flex;flex-direction:column}}
.cover .onder{{margin-top:auto}}
.groot{{font-size:11.5pt;color:var(--gedempt)}}
.merkblok{{display:flex;align-items:center;gap:5mm;margin-top:6mm;padding-top:5mm;border-top:1px solid var(--lijn)}}
.merkblok .logo{{height:13mm;margin:0}}
.smal{{max-width:120mm}}
</style></head>
<body>

<!-- ================= 1. omslag ================= -->
<section class="pagina cover">
  <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
  <div class="merk">Werdens media &middot; hulpmiddel</div>
  <h1>Handleiding<br>MenuBouwer</h1>
  <div class="streep"></div>
  <p class="lead smal">Een dvd-menu voor op een USB-stick maken: naam van de reis, video's en foto's
  aanwijzen, en de stick is klaar om weg te geven.</p>
  <div class="beeldvak" style="margin-top:4mm">
    {beeld(beelden, 'menu-hoofdstukken', 'Het hoofdstukkenmenu op de stick')}
    <div class="bijschrift">Zo ziet het eindresultaat eruit: het hoofdstukkenmenu dat je rijsgenoten
    openslaan. Alles speelt rechtstreeks van de stick, zonder internet.</div>
  </div>
  <div class="kader" style="margin-top:6mm;padding:4mm 5mm">
    <h3 style="margin-bottom:1.6mm">In deze handleiding</h3>
    <ul style="margin:0">
      <li>Wat de MenuBouwer doet en wat je nodig hebt &mdash; <b>pagina 2</b></li>
      <li>Stap 1: naam van de reis en de map op de stick &mdash; <b>pagina 3</b></li>
      <li>Stap 2: video's erin, met posters &mdash; <b>pagina 4</b></li>
      <li>Stap 3 en 4: foto's en het menu wegschrijven &mdash; <b>pagina 5 en 6</b></li>
      <li>Hoe het eindresultaat op de stick eruitziet &mdash; <b>pagina 7 en 8</b></li>
      <li>De stick weggeven en als iets niet werkt &mdash; <b>pagina 9 en 10</b></li>
    </ul>
  </div>
  {voet(1, "Versie 1.0 &middot; Werdens Media")}
</section>

<!-- ================= 2. wat is het ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>MenuBouwer</b>Handleiding</div>
  </div>
  <h2>Wat is de MenuBouwer?</h2>
  <p>De MenuBouwer is een klein programma op je eigen computer. Je vult de naam van de reis in,
  wijst de video's en foto's aan, en het programma zet een menuscherm op de USB-stick. Wie de stick
  in een computer steekt en op <b>index.html</b> dubbelklikt, krijgt een menu zoals op een dvd:
  hoofdstukken met een poster, een afspeelknop en een fotoboek.</p>
  <p>Er is <b>geen internet</b> nodig, er hoeft <b>niets geïnstalleerd</b> te worden en er wordt
  <b>niets verwijderd</b>. De bestanden die je aanwijst worden naar de stick gekopieerd; op je eigen
  computer verandert niets.</p>

  <div class="kader">
    <h3>Wat heb je nodig</h3>
    <ul>
      <li>Een Windows-computer (het programma werkt ook op Mac en Linux, maar is als Windows-exe geleverd).</li>
      <li>Een USB-stick met genoeg ruimte voor je video's, bijvoorbeeld 32 GB of meer.</li>
      <li>Je video's en foto's, het liefst als <b>.mp4</b> (zie de tip op stap 2).</li>
      <li>Windows 10 of 11. De applicatie opent in een <b>eigen venster</b>; het onderdeel dat
      daarvoor nodig is (WebView2) zit al in Windows. Een browser of internet is niet nodig.</li>
    </ul>
  </div>

  <h3>In het kort: vier stappen</h3>
  <ol class="stappen">
    <li><b>De reis en de stick</b> &mdash; naam invullen, map op de USB-stick kiezen.</li>
    <li><b>Video's</b> &mdash; een map met video's aanwijzen; posters met dezelfde naam gaan mee.</li>
    <li><b>Foto's</b> &mdash; hetzelfde voor het fotoboek.</li>
    <li><b>Menu op de stick zetten</b> &mdash; klaar. Of downloaden als één los HTML-bestand.</li>
    <li><b>Bijwerken</b> &mdash; de applicatie houdt zichzelf bij; daar hoef je niets voor te doen.</li>
  </ol>

  <div class="kader zacht">
    <h3>De eerste keer starten</h3>
    <p style="margin:0">Er wordt niets ge&iuml;nstalleerd: pak de ZIP uit waar je wilt (bijvoorbeeld
    in <span class="code">Documenten\\MenuBouwer</span>) en dubbelklik op
    <span class="code">MenuBouwer.exe</span>. Windows vertrouwt gedownloade programma's niet
    automatisch: klik bij de waarschuwing op <b>Meer informatie</b> en dan op <b>Toch uitvoeren</b>.
    Doe je dat liever vooraf: rechtermuisknop op de ZIP &rarr; <b>Eigenschappen</b> &rarr;
    <b>Blokkering opheffen</b> &rarr; OK, en pak hem daarna pas uit. Laat de map
    <span class="code">_internal</span> en het bestand
    <span class="code">MenuBouwer.exe.config</span> naast <span class="code">MenuBouwer.exe</span>
    staan.</p>
  </div>

  {voet(2, "Wat is het")}
</section>

<!-- ================= 3. stap 1 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Stap 1</b>De reis en de stick</div>
  </div>
  <div class="beeldvak">
    {beeld(beelden, 'bouwer-stap1', 'Het startscherm van de MenuBouwer met stap 1')}
    <div class="bijschrift">Het scherm van de MenuBouwer. Links staan de stappen, rechts het
    voorbeeld van je menu.</div>
  </div>
  <ol class="stappen">
    <li><b>Naam van de reis</b> &mdash; die komt groot op het startscherm van het menu te staan.
    De ondertitel eronder mag je leeglaten.</li>
    <li><b>Map op de USB-stick</b> &mdash; klik op <b>Bladeren…</b>, klik door naar je stick
    (bijvoorbeeld <span class="code">E:\\</span>) en klik onderin op <b>Deze map kiezen</b>.
    Maak eventueel eerst een mapje <span class="code">Groepsreis</span> op de stick.</li>
    <li><b>Bestanden kopiëren</b> &mdash; laat dit vinkje aanstaan. Dan neemt de MenuBouwer je
    video's en foto's mee naar de stick, ook als ze nu nog in Downloads of Afbeeldingen staan.</li>
    <li>In de rechterkolom zie je meteen hoe het menu eruit komt te zien.</li>
  </ol>
  <div class="kader zacht">
    <p style="margin:0"><b>Let op bij het kiezen:</b> staat het vinkje uit en staat een film ergens
    anders dan op de stick, dan werkt die film alleen op jouw computer. De MenuBouwer zegt dat na
    het wegschrijven, dus je ziet het meteen.</p>
  </div>
  {voet(3, "Stap 1 &middot; de stick")}
</section>

<!-- ================= 4. stap 2 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Stap 2</b>Video's erin</div>
  </div>
  <div class="beeldvak">
    {beeld(beelden, 'bouwer-kiezer', 'De mappenkiezer van de MenuBouwer')}
    <div class="bijschrift">De mappenkiezer: klik door de mappen, kies de map met je video's en klik
    onderin op <b>Deze map doorzoeken</b>.</div>
  </div>
  <ol class="stappen">
    <li><b>Klik door naar de map</b> met je video's. Met <b>… een map hoger</b> ga je terug; de
    balk bovenaan laat zien waar je bent.</li>
    <li><b>Vink bestanden aan</b> als je losse video's wilt toevoegen in plaats van een hele map.
    De knop onderin wordt dan <b>Toevoegen (…)</b>.</li>
    <li><b>Deze map doorzoeken</b> &mdash; de MenuBouwer zoekt de hele map af naar video's en zet ze
    als hoofdstukken in het menu.</li>
  </ol>
  <div class="kader">
    <h3>Twee tips die veel schelen</h3>
    <ul>
      <li><b>Posters:</b> zet een plaatje met dezelfde naam naast de video
      (<span class="code">01-rome.mp4</span> en <span class="code">01-rome.jpg</span>). Dat plaatje
      wordt automatisch de poster bij dat hoofdstuk. Zonder poster krijgt het hoofdstuk een effen
      gekleurd vak.</li>
      <li><b>Formaat:</b> gebruik <b>mp4 met H.264</b>. Video's van een iPhone (<span class="code">.mov</span>)
      of met H.265 spelen in de meeste browsers niet. Omzetten kan met VLC:
      <b>Media</b> &rarr; <b>Converteren/Opslaan</b> &rarr; profiel <b>Video &ndash; H.264 + MP3 (MP4)</b>.</li>
    </ul>
  </div>
  <p>Titels, dagen en omschrijvingen pas je daarna aan in de lijst zelf: wat je typt komt meteen in
  het voorbeeld rechts.</p>
  {voet(4, "Stap 2 &middot; video's")}
</section>

<!-- ================= 5. stap 3 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Stap 3</b>Foto's erin</div>
  </div>
  <h2>Stap 3 &mdash; foto's</h2>
  <p>Voor het fotoboek in het menu. Precies zoals bij de video's: <b>Foto's zoeken in een map…</b>
  en de map met je foto's aanwijzen, of losse bestanden aanvinken. Per foto vul je een
  <b>bijschrift</b> in; dat komt onder de foto te staan in het fotoboek. De volgorde in de lijst is
  de volgorde in het fotoboek, en met de knopjes <b>&uarr;</b> en <b>&darr;</b> schuif je een foto
  naar voren of naar achteren.</p>
  <div class="beeldvak">
    {beeld(beelden, 'bouwer-ingevuld', 'De MenuBouwer met video’s en foto’s erin')}
    <div class="bijschrift">Zes video's en zes foto's ingevuld. Rechts zie je de hoofdstukken zoals ze
    in het menu komen, met de posters die automatisch zijn meegenomen.</div>
  </div>
  <div class="kader">
    <h3>Titels en beschrijvingen</h3>
    <p style="margin:0">Wat je in de lijst typt, komt meteen in het voorbeeld rechts. Is een titel
    nog niet ingevuld, dan gebruikt het menu de bestandsnaam als naam van het hoofdstuk. Met de
    knop <b>Lijst leegmaken</b> begin je opnieuw met de video's of met de foto's.</p>
  </div>
  <div class="kader zacht">
    <p style="margin:0"><b>Weet je niet waar je video's staan?</b> Kijk in <span class="code">Downloads</span>,
    <span class="code">Video's</span> of <span class="code">Afbeeldingen</span>, of in de map die je
    telefoon aanmaakt als je hem met de kabel aansluit.</p>
  </div>
  {voet(5, "Stap 3 &middot; foto's")}
</section>

<!-- ================= 6. stap 4 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Stap 4</b>De stick klaarzetten</div>
  </div>
  <h2>Stap 4 &mdash; menu op de stick zetten</h2>
  <p>Klik onderin op <b>Menu op de stick zetten</b>. De MenuBouwer schrijft dan
  <span class="code">index.html</span>, <span class="code">afspeellijst.js</span> en
  <span class="code">LEES-MIJ.txt</span> op de stick en kopieert je video's en foto's naar de mappen
  <span class="code">videos</span>, <span class="code">posters</span> en <span class="code">fotos</span>.</p>
  <div class="beeldvak smal">
    {beeld(beelden, 'bouwer-klaar', 'Melding dat het menu op de stick staat')}
    <div class="bijschrift">In de rechterkolom zie je wat er op de stick is gezet en welke bestanden
    zijn meegekopieerd.</div>
  </div>
  <div class="kader">
    <h3>Eén los HTML-bestand in plaats van losse bestanden</h3>
    <p style="margin:0">Wil je het menu als &eacute;&eacute;n bestand? Gebruik dan
    <b>Downloaden als één HTML-bestand</b>: dat is dezelfde <span class="code">index.html</span> met
    alle gegevens erin, zonder losse <span class="code">afspeellijst.js</span>. Zet hem op de stick
    naast de mappen <span class="code">videos</span>, <span class="code">posters</span> en
    <span class="code">fotos</span>. De knop <b>afspeellijst.js</b> is er voor als je de
    gegevens los wilt bewaren; voor de stick zelf heb je hem niet nodig.</p>
  </div>
  <div class="kader">
    <h3>Bijwerken</h3>
    <p style="margin:0 0 2mm">De MenuBouwer kijkt bij het starten zelf of er een nieuwe versie is.
    Is die er, dan verschijnt bovenin een balk met <b>Nu bijwerken</b>: de nieuwe versie wordt
    opgehaald, nagemeten en geplaatst, waarna de applicatie opnieuw opent. Handmatig controleren kan
    altijd met de knop <b>Controleren op updates</b> rechtsboven.</p>
    <p style="margin:0">De applicatie haalt die informatie uit een apart project op GitHub
    (<span class="code">menu-bouwer-updates</span>). Je sticks en de bestanden op je computer blijven
    bij het bijwerken gewoon staan; alleen het programma zelf wordt vernieuwd.</p>
  </div>

  <h3>De stick controleren</h3>
  <p>Open de map van de stick in Verkenner en dubbelklik op <b>index.html</b>. Het menu opent in je
  browser: klopt de naam, spelen de films, staat alles in de goede volgorde? Pas je iets aan in de
  MenuBouwer, klik dan opnieuw op <b>Menu op de stick zetten</b>; hij werkt de bestanden bij zonder
  iets weg te gooien.</p>
  {voet(6, "Stap 4 &middot; de stick")}
</section>

<!-- ================= 6. eindresultaat 1 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Het eindresultaat</b>Op de stick, bij je rijsgenoot</div>
  </div>
  <p class="lead">Dit is wat je rijsgenoot ziet als hij op <b>index.html</b> dubbelklikt.</p>
  <div class="beeldvak">
    {beeld(beelden, 'menu-start', 'Het startscherm van het reismenu')}
    <div class="bijschrift">Het startscherm: de naam van de reis, de ondertitel en de knoppen.
    Rechtsboven staat het beeld dat meebeweegt met het gekozen hoofdstuk.</div>
  </div>
  <div class="beeldvak" style="margin-top:4mm">
    {beeld(beelden, 'menu-hoofdstukken', 'Het hoofdstukkenmenu met posters')}
    <div class="bijschrift">De hoofdstukken: pijltjes links en rechts kiezen, Enter speelt af.
    Een bekeken hoofdstuk krijgt een vinkje, zodat je weet waar je gebleven was.</div>
  </div>
  {voet(7, "Eindresultaat")}
</section>

<!-- ================= 7. eindresultaat 2 ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Het eindresultaat</b>Films kijken en foto's</div>
  </div>
  <div class="twee">
    <div>
      <div class="beeldvak">{beeld(beelden, 'menu-speler', 'De speler met een film')}
      <div class="bijschrift">De film speelt in het menu zelf. Met <b>Esc</b> ga je terug naar de
      hoofdstukken.</div></div>
    </div>
    <div>
      <div class="beeldvak">{beeld(beelden, 'menu-volgende', 'Aftellen naar het volgende hoofdstuk')}
      <div class="bijschrift">Na een film telt het menu af naar het volgende hoofdstuk; je kunt ook
      meteen doorklikken.</div></div>
    </div>
  </div>
  <div class="twee" style="margin-top:4mm">
    <div>
      <div class="beeldvak">{beeld(beelden, 'menu-fotos', 'De fotogalerij')}
      <div class="bijschrift">Het fotoboek met de bijschriften die je hebt ingevuld.</div></div>
    </div>
    <div>
      <div class="beeldvak">{beeld(beelden, 'menu-grote-foto', 'Een foto groot bekijken')}
      <div class="bijschrift">Een foto groot bekijken: pijltjes voor de volgende, <b>Esc</b> om te
      sluiten.</div></div>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:52mm 1fr;gap:6mm;margin-top:5mm;align-items:start">
    <div>
      {beeld(beelden, 'menu-smal', 'Het menu op een smal scherm')}
      <div class="bijschrift">Ook op een telefoon of een smal venster blijft het menu bruikbaar.</div>
    </div>
    <div>
      <div class="kader zacht" style="margin-top:0">
        <h3>Zoeken in een film</h3>
        <p style="margin:0">Tijdens het afspelen kun je met de cijfers <span class="toets">0</span> t/m
        <span class="toets">9</span> in de film springen (bijvoorbeeld <span class="toets">5</span> voor
        de helft).</p>
      </div>
      <div class="kader" style="margin-bottom:0">
        <h3>Wat het menu onthoudt</h3>
        <p style="margin:0">Een hoofdstuk dat bekeken is krijgt een <b>vinkje</b> in het menu. Sluit
        je de pagina en open je hem later opnieuw, dan zie je nog steeds waar je gebleven was.</p>
      </div>
    </div>
  </div>
  {voet(8, "Eindresultaat")}
</section>

<!-- ================= 8. de stick weggeven ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>De stick weggeven</b>Wat je rijsgenoot moet weten</div>
  </div>
  <h2>Wat staat er op de stick?</h2>
  <table>
    <tr><th style="width:38mm">Op de stick</th><th>Wat het is</th></tr>
    <tr><td><b>index.html</b></td><td>Het menu. Hier dubbelklikt je rijsgenoot op.</td></tr>
    <tr><td><b>afspeellijst.js</b></td><td>Titels, dagen en omschrijvingen. Later aan te passen met Kladblok.</td></tr>
    <tr><td><b>LEES-MIJ.txt</b></td><td>Korte uitleg voor wie de stick krijgt.</td></tr>
    <tr><td><b>videos\\</b></td><td>De filmpjes van de reis.</td></tr>
    <tr><td><b>posters\\</b></td><td>De plaatjes bij de hoofdstukken.</td></tr>
    <tr><td><b>fotos\\</b></td><td>De foto's van het fotoboek.</td></tr>
  </table>
  <p style="margin-top:4mm">Deze indeling moet zo blijven staan: verplaats of hernoem
  <b>index.html</b> en <b>afspeellijst.js</b> niet, anders vindt het menu de bestanden niet meer.</p>

  <div class="kader">
    <h3>Bediening om aan je rijsgenoten te geven</h3>
    <p style="margin:0 0 2mm">
      <span class="toets">pijltjes links/rechts</span> hoofdstuk kiezen &nbsp;
      <span class="toets">Enter</span> afspelen &nbsp;
      <span class="toets">spatie</span> pauzeren &nbsp;
      <span class="toets">Esc</span> terug &nbsp;
      <span class="toets">F</span> volledig scherm
    </p>
    <p style="margin:0">Het menu opent in de browser van je rijsgenoot; er is geen internet en geen
    installatie nodig. Werkt met Chrome, Edge en Firefox op Windows, Mac en Linux.</p>
  </div>

  <div class="kader">
    <h3>Formaat van de stick</h3>
    <ul style="margin-bottom:0">
      <li>Op een <b>FAT32</b>-stick past geen bestand groter dan 4 GB. Is een film groter, kies dan
      <b>exFAT</b> bij het formatteren.</li>
      <li>Houd ongeveer 10% van de stick vrij; dan loopt het afspelen soepeler.</li>
      <li>Verwijder de stick altijd met <b>Veilig verwijderen</b> voordat je hem losmaakt.</li>
      <li>Wil je meerdere sticks weggeven? Kopieer de <b>hele map</b> op de stick naar de andere
      sticks; dan heb je overal hetzelfde menu.</li>
    </ul>
  </div>
  {voet(9, "De stick weggeven")}
</section>

<!-- ================= 9. als iets niet werkt ================= -->
<section class="pagina">
  <div class="kop">
    <span class="logo"><img src="{logo_uri}" alt="Werdens Media"></span>
    <div class="t"><b>Als iets niet werkt</b>Veelgestelde vragen</div>
  </div>
  <table>
    <tr><th style="width:62mm">Wat je ziet</th><th>Wat je doet</th></tr>
    <tr><td><b>Windows blokkeert MenuBouwer.exe</b></td>
      <td>Bij de waarschuwing <b>Meer informatie</b> &rarr; <b>Toch uitvoeren</b>. Of eerst
      rechtermuisknop op de ZIP &rarr; Eigenschappen &rarr; <b>Blokkering opheffen</b>.</td></tr>
    <tr><td><b>Er opent geen venster</b></td>
      <td>Mogelijk ontbreekt het onderdeel WebView2. Haal dat gratis op bij Microsoft
      (&bdquo;WebView2 Runtime&ldquo;) en start de MenuBouwer opnieuw. Lukt het dan nog niet, start
      hem dan met <span class="code">MenuBouwer.exe --geen-venster</span>: het scherm opent dan in
      je browser.</td></tr>
    <tr><td><b>Bijwerken mislukt</b></td>
      <td>Bijwerken kan alleen als je de versie als <b>.exe</b> gebruikt (niet vanuit de broncode).
      Controleer je internetverbinding en probeer het opnieuw. Er wordt niets vervangen als de
      controle niet klopt; je huidige versie blijft werken.</td></tr>
    <tr><td><b>De stick staat niet in de lijst</b></td>
      <td>Klik op <b>Bladeren…</b> en zoek de stick zelf op (<span class="code">D:\\</span>,
      <span class="code">E:\\</span> …). Staat hij daar ook niet? Steek hem in een andere USB-poort.</td></tr>
    <tr><td><b>Een film speelt niet (&eacute;&eacute;n zwart beeld)</b></td>
      <td>Dat bestand is geen mp4 met H.264 (bijvoorbeeld <span class="code">.mov</span> of H.265).
      Zet het om met VLC en zet de nieuwe versie op de stick.</td></tr>
    <tr><td><b>Het menu zegt: bestand niet gevonden</b></td>
      <td>Er staat een film of foto niet (meer) in de map <span class="code">videos</span> of
      <span class="code">fotos</span>. Zet het bestand terug, of haal die regel uit
      <span class="code">afspeellijst.js</span>.</td></tr>
    <tr><td><b>De foto's zijn niet zichtbaar</b></td>
      <td>Stonden de foto's nog op je computer? Zet het vinkje <b>Bestanden kopiëren</b> aan en klik
      opnieuw op <b>Menu op de stick zetten</b>.</td></tr>
    <tr><td><b>Ik wil een titel of bijschrift veranderen</b></td>
      <td>Open <span class="code">afspeellijst.js</span> op de stick met Kladblok, pas de tekst aan,
      sla op en ververs de pagina met <span class="toets">F5</span>.</td></tr>
    <tr><td><b>De MenuBouwer sluiten</b></td>
      <td>Klik rechtsboven op <b>Afsluiten</b>, of sluit het zwarte venster. Je menu op de stick
      blijft gewoon staan.</td></tr>
  </table>

  <div class="kader zacht" style="margin-top:5mm">
    <h3>Opnieuw beginnen met een andere reis</h3>
    <p style="margin:0">Start de MenuBouwer opnieuw, vul de nieuwe naam in en wijs de nieuwe map op
    de stick aan. Er wordt niets van je computer verwijderd. Met
    <b>Bewaar mijn invullingen…</b> zet je je lijst met titels als bestand apart, zodat je later
    verder kunt werken met <b>Eerdere invullingen openen…</b>.</p>
  </div>
  {voet(10, "Als iets niet werkt")}
</section>

</body></html>
"""


def beeld_noot() -> str:
    return "Werdens Media"


def main() -> int:
    print("Schermafbeeldingen klaarzetten:")
    beelden = maak_beelden()
    html = bouw_html(beelden)
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "handleiding.html").write_text(html, encoding="utf-8")
    print(f"handleiding.html: {len(html) // 1024} kB, {html.count('<section class=\"pagina')} pagina's")
    return 0


if __name__ == "__main__":
    sys.exit(main())

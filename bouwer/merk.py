"""Merkbestanden en kleurtokens van Werdens Media.

Beide bestanden komen letterlijk uit de merkmap (Werdens Kantoor, `docs/brand/`):

* `LOGO_MERK`  - `werdensmedia-mark.svg`: het merk zelf, effen blauw en transparant. Dit staat
  linksboven in het scherm en op de handleiding. Vector, dus scherp op elke grootte.
* `LOGO_TEGEL` - `werdensmedia-logo.svg`: hetzelfde merk, wit op een tegel met de merkgradient.
  Dit is het app-icoon van het exe-bestand.

Ze staan hier in de code (niet als los bestand) zodat de verpakte Windows-versie ze altijd heeft:
PyInstaller neemt .py mee en losse afbeeldingen niet.

De merken zijn handelsmerken van Werdens Media; niet herkleuren en niet in delen gebruiken.
"""
from __future__ import annotations

from pathlib import Path

# --------------------------------------------------------------------------- kleuren
# Huisstijl Werdens Media (gelijk aan Werdens Monitor - licht thema, blauw accent)
ACHTERGROND = "#f4f7fb"
KAART = "#ffffff"
LIJN = "#e3eaf4"
TEKST = "#0f172a"
GEDEMPT = "#5b6b80"
ACCENT = "#2ea3f2"
DIEP = "#1e73be"
GRADIENT = "linear-gradient(90deg,#5ff0e8,#2ea3f2,#1e73be)"

TAGLINE = "WERDENS MEDIA &middot; HULPMIDDEL"

# --------------------------------------------------------------------------- merk
LOGO_MERK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <!-- werdens-media-artwork: traced from the Werdens Media logo -->
  <g fill="#2E6BFF">
  <polygon points="108.7,147.0 107.5,148.8 108.1,239.4 118.6,250.5 250.5,360.9 258.6,360.3 309.2,315.6 309.2,309.8 307.4,307.4 116.2,149.9 113.3,147.6"/>
  <polygon points="399.8,147.6 345.2,193.5 342.9,196.4 342.9,201.1 398.7,248.7 403.9,249.3 404.5,148.2"/>
  <polygon points="256.3,151.1 253.4,152.3 205.7,193.5 202.2,197.6 202.8,203.4 398.7,364.4 403.9,365.0 404.5,273.1 403.3,270.2 264.4,153.4 260.4,151.1"/>
  <polygon points="108.1,263.3 107.5,363.2 108.1,364.4 112.2,364.4 166.2,319.1 169.1,315.6 169.1,312.1 166.8,308.6 118.0,267.3 112.8,263.3"/>
  </g>
</svg>"""

LOGO_TEGEL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <!-- werdens-media-artwork: traced from the Werdens Media logo -->
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#41DBE9"/>
      <stop offset="0.55" stop-color="#2E6BFF"/>
      <stop offset="1" stop-color="#3B3BF5"/>
    </linearGradient>
    <clipPath id="body">
      <rect x="0" y="0" width="512" height="512" rx="112.0"/>
    </clipPath>
  </defs>
  <g clip-path="url(#body)">
    <rect x="0" y="0" width="512" height="512" fill="url(#tile)"/>
    <g fill="#ffffff">
  <polygon points="108.7,147.0 107.5,148.8 108.1,239.4 118.6,250.5 250.5,360.9 258.6,360.3 309.2,315.6 309.2,309.8 307.4,307.4 116.2,149.9 113.3,147.6"/>
  <polygon points="399.8,147.6 345.2,193.5 342.9,196.4 342.9,201.1 398.7,248.7 403.9,249.3 404.5,148.2"/>
  <polygon points="256.3,151.1 253.4,152.3 205.7,193.5 202.2,197.6 202.8,203.4 398.7,364.4 403.9,365.0 404.5,273.1 403.3,270.2 264.4,153.4 260.4,151.1"/>
  <polygon points="108.1,263.3 107.5,363.2 108.1,364.4 112.2,364.4 166.2,319.1 169.1,315.6 169.1,312.1 166.8,308.6 118.0,267.3 112.8,263.3"/>
    </g>
  </g>
</svg>"""

MERKMAP = Path("/home/hermes/werdens-kantoor/docs/brand")


def logo_svg() -> str:
    """Het merk (effen blauw, transparant): voor scherm en handleiding."""
    return LOGO_MERK


def tegel_svg() -> str:
    """Het merk op de merktegel: voor het app-icoon."""
    return LOGO_TEGEL


def _gelijk(ingebakken: str, bestand: str) -> bool:
    inhoud = MERKMAP / bestand
    if not inhoud.is_file():
        return True                      # geen merkmap op deze machine: niets te vergelijken
    return "".join(inhoud.read_text(encoding="utf-8").split()) == "".join(ingebakken.split())


def logo_klopt_met_merkmap() -> bool:
    """False als een van de twee ingebakken merktekens afwijkt van de merkmap."""
    return _gelijk(LOGO_MERK, "werdensmedia-mark.svg") and _gelijk(LOGO_TEGEL, "werdensmedia-logo.svg")

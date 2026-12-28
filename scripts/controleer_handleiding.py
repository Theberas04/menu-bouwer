"""Controleert of elke pagina van de handleiding compleet is (niets weggeknipt achter de voettekst).

Elke pagina heeft een kenmerkende zin; als die niet in de uitgelezen tekst staat, is de pagina te
vol en is de onderkant weggesneden.
"""
import sys
from pathlib import Path

import pypdf

def _schoon(tekst: str) -> str:
    """Ligaturen uit de tekstlaag halen (de PDF schrijft 'fi' als één teken)."""
    for oud, nieuw in (("\ufb01", "fi"), ("\ufb02", "fl"), ("\ufb00", "ff"), ("\ufb03", "ffi")):
        tekst = tekst.replace(oud, nieuw)
    return tekst


KENMERKEN = {
    1: ["Handleiding", "MenuBouwer", "In deze handleiding"],
    2: ["Wat is de MenuBouwer", "Wat heb je nodig", "De eerste keer starten", "Bijwerken"],
    3: ["Stap 1", "Naam van de reis", "Map op de USB-stick", "Let op bij het kiezen"],
    4: ["Stap 2", "Klik door naar de map", "Twee tips die veel schelen", "Formaat"],
    5: ["Stap 3", "Titels en beschrijvingen", "Weet je niet waar je video's staan"],
    6: ["Stap 4", "Eén los HTML-bestand", "Bijwerken", "menu-bouwer-updates", "De stick controleren",
        "zonder iets weg te gooien"],
    7: ["Het eindresultaat", "startscherm", "De hoofdstukken", "bekeken hoofdstuk"],
    8: ["Films kijken", "Ook op een telefoon", "Zoeken in een film", "Wat het menu onthoudt"],
    9: ["Wat staat er op de stick", "Bediening", "exFAT", "meerdere sticks"],
    10: ["Wat je ziet", "Windows blokkeert", "Bijwerken mislukt", "Opnieuw beginnen"],
}


def main(pad: str) -> int:
    lezer = pypdf.PdfReader(pad)
    fout = 0
    for nummer, verwacht in KENMERKEN.items():
        if nummer > len(lezer.pages):
            print(f"[FOUT] pagina {nummer} bestaat niet ({len(lezer.pages)} pagina's)")
            fout += 1
            continue
        tekst = _schoon(lezer.pages[nummer - 1].extract_text())
        ontbreekt = [zin for zin in verwacht if zin.lower() not in tekst.lower()]
        if ontbreekt:
            print(f"[FOUT] pagina {nummer}: niet gevonden -> {ontbreekt}")
            fout += 1
        else:
            print(f"[goed] pagina {nummer}: compleet ({len(verwacht)} kenmerken)")
    print(f"\n{len(KENMERKEN) - fout} van {len(KENMERKEN)} pagina's compleet")
    return 1 if fout else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "docs/Handleiding-MenuBouwer.pdf"))

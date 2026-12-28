"""Kern van de MenuBouwer: bestanden zoeken, gegevens omzetten naar een afspeellijst en wegschrijven.

Deze module doet niets met een scherm of een server, zodat alles testbaar blijft.
"""
from __future__ import annotations

import json
import os
import shutil
import string
import sys
from pathlib import Path

from . import sjabloon

VIDEO_EXT = {".mp4", ".m4v", ".webm", ".mkv", ".mov", ".avi", ".mpg", ".mpeg", ".wmv", ".mts", ".m2ts", ".3gp"}
FOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".heic", ".heif", ".avif"}
POSTER_EXT = {".jpg", ".jpeg", ".png", ".webp"}
ALLES_EXT = FOTO_EXT | POSTER_EXT | {".tif", ".tiff"}

OVERGESLAGEN_MAPPEN = {
    "$recycle.bin", "system volume information", "windows", "program files", "program files (x86)",
    "programdata", "$windows.~bt", "$windows.~ws", "appdata", "node_modules", ".git", ".cache",
    "temp", "tmp", "__pycache__", "config.msi", "intel", "nvidia", "recovery", "perflogs",
}


# --------------------------------------------------------------------------- hulpmiddelen

def _veilige_naam(naam: str) -> str:
    """Bestandsnaam zonder tekens die op Windows of in een URL misgaan."""
    schoon = "".join(c for c in naam if c not in '<>:"/\\|?*' and ord(c) >= 32).strip(" .")
    return schoon or "bestand"


def _uniek(pad: Path) -> Path:
    """Voegt -2, -3 ... toe zolang het doel al bestaat."""
    if not pad.exists():
        return pad
    for n in range(2, 1000):
        kandidaat = pad.with_name(f"{pad.stem}-{n}{pad.suffix}")
        if not kandidaat.exists():
            return kandidaat
    raise RuntimeError(f"kon geen vrije naam maken voor {pad}")


def _in_doel(bestand: Path, doel: Path) -> bool:
    try:
        bestand.resolve().relative_to(doel.resolve())
        return True
    except ValueError:
        return False


def _url(pad: Path) -> str:
    """Absolute bestands-URL, voor bestanden die buiten de doelmap blijven staan."""
    tekst = pad.resolve().as_posix()
    if not tekst.startswith("/"):
        tekst = "/" + tekst
    return "file://" + tekst


# --------------------------------------------------------------------------- verkennen

def schijven() -> list[dict]:
    """Beschikbare stations (Windows) of gebruikelijke aankoppelpunten (Linux/macOS)."""
    gevonden: list[dict] = []
    if sys.platform.startswith("win"):
        for letter in string.ascii_uppercase:
            pad = Path(f"{letter}:\\")
            try:
                if pad.exists():
                    soort = "schijf"
                    if (pad / "DCIM").exists() or (pad / "System Volume Information").exists():
                        soort = "verwisselbare schijf"
                    gevonden.append({"naam": f"{letter}:  ({soort})", "pad": str(pad)})
            except OSError:
                continue
    else:
        thuis = Path.home()
        kandidaten = [thuis]
        for basis in (Path("/media") / os.environ.get("USER", ""), Path("/run/media") / os.environ.get("USER", ""),
                      Path("/mnt"), Path("/Volumes")):
            if basis.is_dir():
                kandidaten.append(basis)
                try:
                    kandidaten.extend(sorted(p for p in basis.iterdir() if p.is_dir() and not p.name.startswith(".")))
                except OSError:
                    pass
        for pad in kandidaten:
            try:
                if pad.is_dir():
                    gevonden.append({"naam": str(pad), "pad": str(pad)})
            except OSError:
                continue
    # dubbelen eruit, volgorde behouden
    uniek, gezien = [], set()
    for s in gevonden:
        if s["pad"] not in gezien:
            gezien.add(s["pad"])
            uniek.append(s)
    return uniek


def startmap() -> str:
    for s in schijven():
        if sys.platform.startswith("win"):
            if not s["pad"].startswith("C:"):
                return s["pad"]
    return str(Path.home())


def lees_map(pad: str) -> dict:
    """Inhoud van één map, voor de mappenkiezer in het scherm."""
    p = Path(pad).expanduser()
    if not p.is_dir():
        raise FileNotFoundError(f"Deze map bestaat niet: {pad}")
    mappen, bestanden = [], []
    verberg = {"system volume information", "$recycle.bin", "config.msi", "$windows.~bt", "$windows.~ws"}
    try:
        for kind in sorted(p.iterdir(), key=lambda k: k.name.lower()):
            try:
                if kind.is_dir() and not kind.name.startswith((".", "$")) \
                        and kind.name.lower() not in verberg:
                    mappen.append({"naam": kind.name, "pad": str(kind)})
                elif kind.is_file():
                    st = kind.stat()
                    bestanden.append({"naam": kind.name, "pad": str(kind), "grootte": st.st_size})
            except (OSError, PermissionError):
                continue
    except PermissionError as fout:
        raise PermissionError(f"Geen toegang tot {pad}") from fout
    boven = str(p.parent) if p.parent != p else ""
    return {"pad": str(p), "boven": boven, "mappen": mappen, "bestanden": bestanden}


def zoek_bestanden(basis: str, soort: str, max_diepte: int = 5) -> list[dict]:
    """Zoekt video's of foto's onder een map, met hun pad. Slaat systeemmappen over."""
    wortel = Path(basis).expanduser()
    if not wortel.is_dir():
        raise FileNotFoundError(f"Deze map bestaat niet: {basis}")
    extensies = VIDEO_EXT if soort == "video" else FOTO_EXT
    gevonden: list[dict] = []
    wortel_delen = len(wortel.parts)
    for huidige, mappen, bestanden in os.walk(wortel):
        diepte = len(Path(huidige).parts) - wortel_delen
        mappen[:] = [m for m in mappen if m.lower() not in OVERGESLAGEN_MAPPEN and not m.startswith(".")]
        if diepte >= max_diepte:
            mappen[:] = []
        for naam in sorted(bestanden):
            if Path(naam).suffix.lower() in extensies:
                pad = Path(huidige) / naam
                try:
                    grootte = pad.stat().st_size
                except OSError:
                    continue
                rel = pad.relative_to(wortel).as_posix()
                regel = {"pad": str(pad), "naam": naam, "relatief": rel, "grootte": grootte}
                if soort == "video":
                    regel["poster"] = poster_bij_video(str(pad))
                gevonden.append(regel)
    return gevonden


def poster_bij_video(pad: str) -> str:
    """Zoekt een plaatje met dezelfde naam als de video (01-film.mp4 -> 01-film.jpg)."""
    video = Path(pad)
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        for kandidaat in (video.with_suffix(ext), video.with_suffix(ext.upper())):
            if kandidaat.is_file():
                return str(kandidaat)
    return ""


def leesbare_grootte(aantal: int) -> str:
    for grens, naam in ((1024 ** 3, "GB"), (1024 ** 2, "MB"), (1024, "kB")):
        if aantal >= grens:
            return f"{aantal / grens:.1f} {naam}"
    return f"{aantal} B"


# --------------------------------------------------------------------------- gegevens

def leeg_project(doel: str = "") -> dict:
    return {"titel": "Groepsreis", "ondertitel": "", "achtergrond": "", "doel": doel,
            "kopieer": True, "videos": [], "fotos": []}


def nieuw_item(pad: str, soort: str = "video") -> dict:
    naam = Path(pad).stem.replace("_", " ").replace("-", " ").strip()
    if soort == "video":
        return {"pad": pad, "titel": naam.capitalize(), "dag": "", "duur": "", "omschrijving": "",
                "poster": poster_bij_video(pad)}
    return {"pad": pad, "bijschrift": naam.capitalize(), "miniatuur": ""}


# --------------------------------------------------------------------------- omzetten

def _regel(bestand: Path, doel: Path, submap: str, kopieer: bool, rapport: dict) -> str:
    """Bepaalt het pad dat in de afspeellijst komt; kopieert het bestand als dat nodig is."""
    if _in_doel(bestand, doel):
        return bestand.resolve().relative_to(doel.resolve()).as_posix()
    if kopieer:
        map_doel = doel / submap
        map_doel.mkdir(parents=True, exist_ok=True)
        einddoel = _uniek(map_doel / _veilige_naam(bestand.name))
        if bestand.resolve() != einddoel.resolve():
            shutil.copy2(bestand, einddoel)
            rapport["gekopieerd"].append(f"{submap}/{einddoel.name}")
        return f"{submap}/{einddoel.name}"
    rapport["waarschuwingen"].append(
        f"{bestand.name} staat niet op de stick maar op {bestand.parent}; "
        "dat werkt alleen op deze computer. Zet 'bestanden kopiëren' aan om hem mee te nemen."
    )
    return _url(bestand)


def bouw_afspeellijst(gegevens: dict, kopieer: bool | None = None, uitvoeren: bool = True) -> tuple[dict, dict]:
    """Zet de gegevens om in de structuur die het menuscherm verwacht.

    uitvoeren=False rekent alleen de paden uit (zonder iets te kopiëren of te schrijven).
    """
    doel = Path(gegevens.get("doel") or ".").expanduser()
    if kopieer is None:
        kopieer = bool(gegevens.get("kopieer", True))
    rapport = {"gekopieerd": [], "waarschuwingen": [], "video_ontbreekt": [], "foto_ontbreekt": []}

    if uitvoeren:
        (doel / "videos").mkdir(parents=True, exist_ok=True)
        (doel / "posters").mkdir(parents=True, exist_ok=True)
        (doel / "fotos").mkdir(parents=True, exist_ok=True)
        (doel / "fotos" / "miniaturen").mkdir(parents=True, exist_ok=True)

    videos = []
    for item in gegevens.get("videos", []):
        bron = Path(str(item.get("pad", ""))).expanduser()
        if uitvoeren and not bron.is_file():
            rapport["video_ontbreekt"].append(str(item.get("pad", "")))
            continue
        regel = {"bestand": str(item.get("pad", "")).replace("\\", "/"), "poster": "",
                 "titel": item.get("titel", "") or bron.stem, "dag": item.get("dag", ""),
                 "duur": item.get("duur", ""), "omschrijving": item.get("omschrijving", "")}
        if uitvoeren:
            regel["bestand"] = _regel(bron, doel, "videos", kopieer, rapport)
        poster = item.get("poster") or poster_bij_video(str(bron))
        posterpad = Path(str(poster)).expanduser() if poster else None
        if posterpad is not None and posterpad.is_file():
            regel["poster"] = _regel(posterpad, doel, "posters", kopieer, rapport) if uitvoeren \
                else posterpad.as_posix()
        videos.append(regel)

    fotos = []
    for item in gegevens.get("fotos", []):
        bron = Path(str(item.get("pad", ""))).expanduser()
        if uitvoeren and not bron.is_file():
            rapport["foto_ontbreekt"].append(str(item.get("pad", "")))
            continue
        regel = {"bestand": str(item.get("pad", "")).replace("\\", "/"),
                 "miniatuur": "", "bijschrift": item.get("bijschrift", "") or bron.stem}
        if uitvoeren:
            regel["bestand"] = _regel(bron, doel, "fotos", kopieer, rapport)
            mini = item.get("miniatuur")
            minipad = Path(str(mini)).expanduser() if mini else None
            if minipad is not None and minipad.is_file():
                regel["miniatuur"] = _regel(minipad, doel, "fotos/miniaturen", kopieer, rapport)
        fotos.append(regel)

    achtergrond = gegevens.get("achtergrond", "") or (videos[0]["poster"] if videos else "")
    afspeellijst = {"titel": gegevens.get("titel", "") or "Reisverslag",
                    "ondertitel": gegevens.get("ondertitel", ""),
                    "achtergrond": achtergrond, "videos": videos, "fotos": fotos}
    return afspeellijst, rapport


def afspeellijst_js(afspeellijst: dict) -> str:
    """De inhoud van afspeellijst.js, met uitleg erboven zodat het later aan te passen is."""
    body = json.dumps(afspeellijst, ensure_ascii=False, indent=2)
    return (
        "/* ============================================================================\n"
        "   AFSPEELLIJST - gemaakt met de MenuBouwer.\n"
        "   Je mag dit bestand met de hand aanpassen: zet video's in de map videos\\ en\n"
        "   foto's in de map fotos\\. Vergeet de komma's tussen de regels niet.\n"
        "   ========================================================================= */\n\n"
        "window.REIS = " + body + ";\n"
    )


def menu_html(afspeellijst: dict, inline: bool = False) -> str:
    """Het menuscherm. inline=True zet de gegevens ín het bestand (één enkel bestand)."""
    if not inline:
        return sjabloon.MENU_SJABLOON.replace(sjabloon.PLEK, '<script src="afspeellijst.js"></script>')
    gegevens = json.dumps(afspeellijst, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return sjabloon.MENU_SJABLOON.replace(
        sjabloon.PLEK, "<script>\nwindow.REIS = " + gegevens + ";\n</script>")


LEES_MIJ = """LEES-MIJ  -  {titel}
{streep}

Dit is een reismenu voor de USB-stick. Dubbelklik op index.html en het menu opent
in de browser (Chrome, Edge of Firefox). Er is geen internet en geen installatie
voor nodig.

Wat staat er in deze map?
  index.html        het menu - dit bestand open je
  afspeellijst.js   titels, video's en foto's (aan te passen met Kladblok)
  videos\\           de videobestanden
  posters\\          de plaatjes bij de hoofdstukken
  fotos\\            de foto's van de fotogalerij

Bediening
  pijltjes links/rechts   hoofdstuk kiezen
  Enter of spatie         afspelen / pauzeren
  Esc                     terug naar het menu
  F                       volledig scherm
  cijfers 0 t/m 9         springen in de film

Tips
  * Houd de mapstructuur intact; hernoem index.html en afspeellijst.js niet.
  * Op een FAT32-stick past geen bestand groter dan 4 GB; gebruik dan exFAT.
  * Een film die niet afspeelt is meestal geen mp4/H.264 (bijvoorbeeld .mov of
    H.265). Zet hem om met VLC (Media -> Converteren/Opslaan).
  * Verwijder de stick altijd netjes voordat je hem losmaakt.

Gemaakt met de MenuBouwer.
"""


def schrijf_menu(gegevens: dict, kopieer: bool | None = None) -> dict:
    """Schrijft index.html, afspeellijst.js en LEES-MIJ.txt naar de doelmap."""
    doel = Path(gegevens.get("doel") or "").expanduser()
    if not str(doel) or doel == Path("."):
        raise ValueError("Kies eerst de map op de USB-stick.")
    if not doel.is_dir():
        raise FileNotFoundError(f"De doelmap bestaat niet: {doel}")

    afspeellijst, rapport = bouw_afspeellijst(gegevens, kopieer=kopieer, uitvoeren=True)
    (doel / "index.html").write_text(menu_html(afspeellijst, inline=False), encoding="utf-8")
    (doel / "afspeellijst.js").write_text(afspeellijst_js(afspeellijst), encoding="utf-8")
    (doel / "LEES-MIJ.txt").write_text(
        LEES_MIJ.format(titel=afspeellijst["titel"], streep="=" * (14 + len(afspeellijst["titel"]))),
        encoding="utf-8")
    rapport.update({"ok": True, "doel": str(doel), "aantal_videos": len(afspeellijst["videos"]),
                    "aantal_fotos": len(afspeellijst["fotos"]),
                    "geschreven": ["index.html", "afspeellijst.js", "LEES-MIJ.txt"]})
    return rapport


def opslaan_als_bestand(gegevens: dict, soort: str = "html") -> str:
    """Tekst voor de downloadknoppen: één html-bestand of losse afspeellijst.js."""
    afspeellijst, _ = bouw_afspeellijst(gegevens, uitvoeren=False)
    if soort == "js":
        return afspeellijst_js(afspeellijst)
    return menu_html(afspeellijst, inline=True)


def controleer(gegevens: dict) -> dict:
    """Waarschuwingen voordat er iets geschreven wordt."""
    meldingen: list[dict] = []
    if not str(gegevens.get("doel", "")).strip():
        meldingen.append({"soort": "fout", "tekst": "Kies de map op de USB-stick (stap 1)."})
    else:
        doel = Path(str(gegevens["doel"])).expanduser()
        if not doel.is_dir():
            meldingen.append({"soort": "fout", "tekst": f"De map {doel} bestaat niet."})
        elif sys.platform.startswith("win") and doel.drive.upper().startswith("C"):
            meldingen.append({"soort": "let", "tekst":
                "De doelmap staat op de C-schijf, niet op een USB-stick. Klopt dat?"})
    if not gegevens.get("titel", "").strip():
        meldingen.append({"soort": "let", "tekst": "De reis heeft nog geen naam (stap 1)."})
    if not gegevens.get("videos"):
        meldingen.append({"soort": "let", "tekst": "Er staan nog geen video's in het menu."})
    for item in gegevens.get("videos", []):
        pad = str(item.get("pad", ""))
        if not Path(pad).expanduser().is_file():
            meldingen.append({"soort": "let", "tekst": f"Niet gevonden: {pad}"})
        elif Path(pad).suffix.lower() in {".mov", ".mkv", ".avi", ".mts", ".m2ts", ".wmv", ".heic", ".heif"}:
            meldingen.append({"soort": "let", "tekst":
                f"{Path(pad).name} is geen mp4/H.264. In veel browsers speelt dit niet af; "
                "zet het om met VLC."})
    for item in gegevens.get("fotos", []):
        if not Path(str(item.get("pad", ""))).expanduser().is_file():
            meldingen.append({"soort": "let", "tekst": f"Niet gevonden: {item.get('pad')}"})
    return {"meldingen": meldingen}

"""Bijwerken van de MenuBouwer.

De applicatie downloadt de nieuwe versie naar een tijdelijke map, controleert de vingerafdruk
(sha256) en laat daarna een klein opdrachtbestand (.bat) het werk afmaken: dat wacht tot deze
applicatie gestopt is, pakt de nieuwe bestanden over de installatiemap heen en start de nieuwste
versie. Windows laat een draaiend .exe-bestand niet overschrijven, vandaar deze omweg.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

from . import versie

MAX_BYTES = 400 * 1024 * 1024          # 400 MB: ruim voor de ZIP, klein genoeg om te weigeren


# --------------------------------------------------------------------------- hulp

def _log(pad: Path, regel: str) -> None:
    try:
        pad.parent.mkdir(parents=True, exist_ok=True)
        with pad.open("a", encoding="utf-8") as bestand:
            bestand.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {regel}\n")
    except OSError:
        pass


def logmap() -> Path:
    basis = os.environ.get("APPDATA") or os.environ.get("XDG_STATE_HOME") or str(Path.home())
    return Path(basis) / "MenuBouwer"


def installatiemap() -> Path:
    """De map waarin de applicatie staat (bij een verpakte versie: naast het .exe-bestand)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def vingerafdruk(pad: Path) -> str:
    hasher = hashlib.sha256()
    with pad.open("rb") as bestand:
        for brok in iter(lambda: bestand.read(1024 * 1024), b""):
            hasher.update(brok)
    return hasher.hexdigest()


# --------------------------------------------------------------------------- downloaden

def haal_zip(url: str, doelmap: Path, verwacht_sha256: str = "", logbestand: Path | None = None,
             tijdslimiet: int = 120) -> Path:
    """Downloadt de nieuwe versie en controleert de vingerafdruk. Gooit op bij twijfel."""
    if not url.lower().startswith(("https://", "http://")):
        raise ValueError("De downloadlink in de update-informatie klopt niet.")
    doelmap.mkdir(parents=True, exist_ok=True)
    doel = doelmap / "MenuBouwer-nieuw.zip"
    verzoek = urllib.request.Request(url, headers={"User-Agent": f"MenuBouwer/{versie.VERSIE}"})
    with urllib.request.urlopen(verzoek, timeout=tijdslimiet) as antwoord, doel.open("wb") as uit:
        lengte = int(antwoord.headers.get("Content-Length") or 0)
        if lengte > MAX_BYTES:
            raise ValueError(f"Het bestand is te groot ({lengte // (1024 * 1024)} MB).")
        geschreven = 0
        while True:
            brok = antwoord.read(1024 * 256)
            if not brok:
                break
            geschreven += len(brok)
            if geschreven > MAX_BYTES:
                uit.close()
                doel.unlink(missing_ok=True)
                raise ValueError("Het bestand is groter dan verwacht; niets is bijgewerkt.")
            uit.write(brok)
    if logbestand:
        _log(logbestand, f"gedownload: {url} -> {geschreven} bytes")
    if geschreven < 1024 or not zipfile.is_zipfile(doel):
        doel.unlink(missing_ok=True)
        raise ValueError("Het gedownloade bestand is geen geldig ZIP-bestand; niets is bijgewerkt.")
    if verwacht_sha256:
        gevonden = vingerafdruk(doel)
        if gevonden.lower() != verwacht_sha256.lower():
            doel.unlink(missing_ok=True)
            raise ValueError("De vingerafdruk van het gedownloade bestand klopt niet; "
                             "niets is bijgewerkt.")
        if logbestand:
            _log(logbestand, "vingerafdruk klopt")
    return doel


def _uitpakken(zipbestand: Path, doelmap: Path) -> Path:
    """Pakt de ZIP uit; schrijft de bestanden op één niveau lager weg als de ZIP een map bevat."""
    if doelmap.exists():
        shutil.rmtree(doelmap, ignore_errors=True)
    doelmap.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zipbestand) as zak:
        for lid in zak.infolist():
            naam = Path(lid.filename)
            if naam.is_absolute() or ".." in naam.parts:
                raise ValueError("Het ZIP-bestand bevat een onveilig pad; niets is bijgewerkt.")
        zak.extractall(doelmap)
    # zit alles in één tussenmap? dan die map als bron nemen
    kinderen = [k for k in doelmap.iterdir() if k.name != "__MACOSX"]
    if len(kinderen) == 1 and kinderen[0].is_dir():
        return kinderen[0]
    return doelmap


def maak_bijwerk_bestand(pid: int, bron: Path, doel: Path, exe: str, logbestand: Path) -> Path:
    """Schrijft het .bat-bestand dat na het afsluiten de bestanden overneemt en herstart."""
    werkmap = Path(tempfile.gettempdir())
    bestand = werkmap / "menubouwer-bijwerken.bat"
    bestand.write_text(
        "@echo off\r\n"
        "chcp 65001 >nul\r\n"
        f'title MenuBouwer bijwerken\r\n'
        f'echo De nieuwe versie wordt geplaatst. Dit venster sluit vanzelf.\r\n'
        f':wacht\r\n'
        f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul\r\n'
        f'if not errorlevel 1 (\r\n'
        f'  timeout /t 2 /nobreak >nul\r\n'
        f'  goto wacht\r\n'
        f')\r\n'
        f'robocopy "{bron}" "{doel}" /E /NFL /NDL /NJH /NJS /R:2 /W:1 >nul\r\n'
        f'if errorlevel 8 (\r\n'
        f'  echo De bestanden konden niet worden overgenomen.\r\n'
        f'  echo Zie {logbestand}\r\n'
        f'  pause\r\n'
        f'  exit /b 1\r\n'
        f')\r\n'
        f'del /q "{bron.parent}\\MenuBouwer-nieuw.zip" >nul 2>&1\r\n'
        f'start "" "{doel}\\{exe}"\r\n'
        f'(goto) 2>nul & del "%~f0"\r\n',
        encoding="utf-8")
    return bestand


# --------------------------------------------------------------------------- hoofdingang

def werk_bij(url: str = versie.FEED_URL, logbestand: Path | None = None) -> dict:
    """Controleert, downloadt en zet klaar; start daarna het opdrachtbestand dat overneemt."""
    logbestand = logbestand or (logmap() / "bijwerken.log")
    _log(logbestand, f"bijwerken gestart, huidige versie {versie.VERSIE}, bevroren={getattr(sys, 'frozen', False)}")

    if not getattr(sys, "frozen", False):
        return {"ok": False, "melding": "Bijwerken kan alleen in de versie die als .exe is "
                                        f"geinstalleerd. Haal de nieuwste versie op via {versie.PROJECT}/releases."}

    uitkomst = versie.controleer(url)
    if not uitkomst.get("ok"):
        return {"ok": False, "melding": uitkomst.get("melding", "Geen update-informatie.")}
    if not uitkomst.get("beschikbaar"):
        return {"ok": True, "bijgewerkt": False, "nieuw": uitkomst.get("nieuw", versie.VERSIE),
                "melding": uitkomst["melding"]}
    if not uitkomst.get("url"):
        return {"ok": False, "melding": "De update-informatie bevat geen downloadlink."}

    werkmap = Path(tempfile.gettempdir()) / "menubouwer-bijwerken"
    try:
        pakket = haal_zip(uitkomst["url"], werkmap, uitkomst.get("sha256", ""), logbestand)
        bron = _uitpakken(pakket, werkmap / "nieuw")
    except Exception as fout:                                  # noqa: BLE001 - altijd doorgeven
        _log(logbestand, f"mislukt: {fout}")
        return {"ok": False, "melding": f"Bijwerken mislukt: {fout}"}

    doel = installatiemap()
    exe = Path(sys.executable).name
    if not (bron / exe).is_file():
        _log(logbestand, f"mislukt: {exe} zit niet in het pakket")
        return {"ok": False, "melding": "Het gedownloade pakket hoort niet bij deze applicatie; "
                                        "niets is bijgewerkt."}
    script = maak_bijwerk_bestand(os.getpid(), bron, doel, exe, logbestand)
    _log(logbestand, f"overdracht voorbereid: {script} -> {doel}")

    if sys.platform.startswith("win"):
        try:
            subprocess.Popen(["cmd", "/c", "start", "", str(script)],
                             creationflags=0x00000010 | 0x08000000, close_fds=True)
        except OSError as fout:
            _log(logbestand, f"kon het opdrachtbestand niet starten: {fout}")
            return {"ok": False, "melding": f"Het bijwerken kon niet worden gestart: {fout}"}
    return {"ok": True, "bijgewerkt": True, "nieuw": uitkomst.get("nieuw"),
            "melding": f"Versie {uitkomst.get('nieuw')} wordt geplaatst; de applicatie start "
                       "daarna opnieuw. Je mag dit venster sluiten."}


def lees_versiebestand(pad: Path) -> dict:
    try:
        return json.loads(pad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

"""MenuBouwer - start het scherm in de browser waarmee je het dvd-menu voor een USB-stick maakt.

Gebruik:
    MenuBouwer.exe                     normaal gebruik
    MenuBouwer.exe --poort 8765        vaste poort
    MenuBouwer.exe --geen-browser      alleen de server starten
    MenuBouwer.exe --selftest bestand  alles natrekken (voor de bouwpijplijn)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from bouwer import core, merk
from bouwer.server import VERSIE, Bouwer



def _open_browser(adres: str) -> bool:
    try:
        if webbrowser.open(adres):
            return True
    except Exception:
        pass
    if sys.platform.startswith("win"):
        try:
            os.startfile(adres)          # noqa: S606 - het standaardprogramma van Windows
            return True
        except Exception:
            return False
    return False


def _tekst(*stukken) -> None:
    for stuk in stukken:
        try:
            print(stuk, flush=True)
        except Exception:
            pass


def _vraag(adres: str, pad: str, gegevens: dict | None = None) -> tuple[int, bytes]:
    verzoek = urllib.request.Request(adres.rstrip("/") + pad,
                                     data=json.dumps(gegevens).encode() if gegevens is not None else None,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(verzoek, timeout=60) as antwoord:
            return antwoord.status, antwoord.read()
    except urllib.error.HTTPError as fout:
        return fout.code, fout.read()


# --------------------------------------------------------------------------- selftest

def selftest(rapportpad: str) -> int:
    """Natrekken wat de verpakte app moet kunnen: server, zoeken, schrijven en exporteren."""
    stappen: list[str] = []
    meldingen: list[dict] = []
    code = 1

    def schrijf(naam: str, goed: bool, extra: str = "") -> None:
        meldingen.append({"stap": naam, "goed": bool(goed), "extra": extra})
        Path(rapportpad).write_text(json.dumps({"versie": VERSIE, "meldingen": meldingen},
                                               ensure_ascii=False, indent=2), encoding="utf-8")
        _tekst(f"[{'goed' if goed else 'FOUT'}] {naam} {extra}")

    probeer = Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / "menubouwer-selftest"
    if probeer.exists():
        import shutil
        shutil.rmtree(probeer, ignore_errors=True)
    (probeer / "videos").mkdir(parents=True, exist_ok=True)
    (probeer / "posters").mkdir(parents=True, exist_ok=True)
    # nagemaakt materiaal: de bouwer leest de bestanden niet, hij neemt ze over
    (probeer / "videos" / "01-test.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"0" * 512)
    (probeer / "videos" / "01-test.jpg").write_bytes(b"\xff\xd8\xff\xdb" + b"0" * 64 + b"\xff\xd9")
    (probeer / "videos" / "02-test.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"0" * 256)
    (probeer / "fotos").mkdir(exist_ok=True)
    (probeer / "fotos" / "01-foto.jpg").write_bytes(b"\xff\xd8\xff\xdb" + b"0" * 64 + b"\xff\xd9")
    uit = probeer / "stick"
    uit.mkdir(exist_ok=True)

    bouwer = Bouwer(poort=0, open_browser=False)
    adres = bouwer.start()
    schrijf("server gestart", True, adres)

    try:
        schrijf("voorbereiding", probeer.is_dir(), str(probeer))

        status, inhoud = _vraag(adres, "/")
        schrijf("scherm opgehaald", status == 200 and b"MenuBouwer" in inhoud and b"/api/zoek" in inhoud,
                f"{status}, {len(inhoud)} bytes, sha256 {hashlib.sha256(inhoud).hexdigest()[:16]}")
        merk_brok = merk.logo_data_uri().encode()
        schrijf("logo in het scherm", merk_brok in inhoud and b"WERDENS MEDIA" in inhoud,
                f"{len(inhoud)} bytes pagina, merk {len(merk_brok) // 1024} kB")
        schrijf("logo gelijk aan het merkmateriaal", merk.logo_klopt_met_merkbestand(),
                "ongewijzigd bestand uit de merkmap")

        status, inhoud = _vraag(adres, "/api/omgeving")
        omgeving = json.loads(inhoud)
        schrijf("omgeving gelezen", status == 200 and "schijven" in omgeving,
                f"{len(omgeving.get('schijven', []))} schijven, startmap {omgeving.get('startmap')}")

        status, inhoud = _vraag(adres, "/api/zoek", {"pad": str(probeer), "soort": "video"})
        gevonden = json.loads(inhoud).get("bestanden", [])
        met_poster = [g for g in gevonden if g.get("poster")]
        schrijf("video's zoeken", len(gevonden) == 2 and len(met_poster) == 1,
                f"{len(gevonden)} video's, {len(met_poster)} met poster")

        status, inhoud = _vraag(adres, "/api/beeld?pad=" + urllib.parse.quote(str(probeer / "videos" / "01-test.jpg")))
        schrijf("plaatje voor het voorbeeld", status == 200 and inhoud.startswith(b"\xff\xd8"),
                f"{status}, {len(inhoud)} bytes")

        gegevens = {"titel": "Proefreis 2026", "ondertitel": "selftest",
                    "doel": str(uit), "kopieer": True,
                    "videos": [{"pad": str(probeer / "videos" / "01-test.mp4"), "titel": "Eerste dag",
                                "dag": "Dag 1", "duur": "", "omschrijving": "proef", "poster": ""},
                               {"pad": str(probeer / "videos" / "02-test.mp4"), "titel": "Tweede dag",
                                "dag": "Dag 2", "duur": "", "omschrijving": "", "poster": ""}],
                    "fotos": [{"pad": str(probeer / "fotos" / "01-foto.jpg"), "bijschrift": "Groepsfoto"}]}

        status, inhoud = _vraag(adres, "/api/controleer", gegevens)
        schrijf("controle", status == 200 and "meldingen" in json.loads(inhoud), f"{status}")

        status, inhoud = _vraag(adres, "/api/maak", gegevens)
        rapport = json.loads(inhoud)
        kopie = uit / "videos" / "01-test.mp4"
        schrijf("menu weggeschreven", status == 200 and rapport.get("aantal_videos") == 2,
                f"{status}, {rapport.get('aantal_videos')} video's, gekopieerd {len(rapport.get('gekopieerd', []))}")

        html = (uit / "index.html").read_text(encoding="utf-8")
        js = (uit / "afspeellijst.js").read_text(encoding="utf-8")
        schrijf("index.html + afspeellijst.js", "Proefreis 2026" in js and 'src="afspeellijst.js"' in html,
                f"{len(html)} en {len(js)} tekens")
        schrijf("bestanden gekopieerd naar de stick", kopie.is_file() and kopie.stat().st_size > 512
                and (uit / "posters" / "01-test.jpg").is_file() and (uit / "fotos" / "01-foto.jpg").is_file(),
                f"{kopie.name} {kopie.stat().st_size if kopie.is_file() else 0} bytes")
        schrijf("LEES-MIJ geschreven", (uit / "LEES-MIJ.txt").is_file() and
                "Proefreis 2026" in (uit / "LEES-MIJ.txt").read_text(encoding="utf-8"), "")
        schrijf("paden in de afspeellijst staan relatief", '"videos/01-test.mp4"' in js
                and str(uit) not in js, "")

        status, brok = _vraag(adres, "/api/download", {"soort": "html", **gegevens})
        tekst = brok.decode("utf-8")
        schrijf("downloaden als één html-bestand", status == 200 and "window.REIS" in tekst
                and 'src="afspeellijst.js"' not in tekst and "Proefreis 2026" in tekst,
                f"{status}, {len(tekst)} tekens")
        los = probeer / "los" / "index.html"
        los.parent.mkdir(exist_ok=True)
        los.write_text(tekst, encoding="utf-8")
        schrijf("los bestand weggeschreven", los.is_file() and len(tekst) > 20000 and "<script" in tekst,
                f"{los.stat().st_size} bytes")

        status, brok = _vraag(adres, "/api/download", {"soort": "js", **gegevens})
        schrijf("afspeellijst.js los te downloaden", status == 200 and b"window.REIS" in brok, f"{status}")

        status, brok = _vraag(adres, "/api/zoek", {"pad": str(probeer / "bestaat-niet"), "soort": "video"})
        schrijf("nette foutmelding bij onbekende map", status == 404 and b"fout" in brok,
                f"{status}: {brok.decode('utf-8', 'replace')[:80]}")
        code = 0 if all(m["goed"] for m in meldingen) else 1
    except Exception as fout:                          # nooit stil blijven hangen
        import traceback
        schrijf("onverwachte fout", False, f"{type(fout).__name__}: {fout}")
        _tekst(traceback.format_exc())
    finally:
        bouwer.stop()
        schrijf("afgesloten", True, "")
    return code


# --------------------------------------------------------------------------- hoofdlus

def main(argv: list[str] | None = None) -> int:
    ontleder = argparse.ArgumentParser(prog="MenuBouwer", add_help=True,
                                       description="Maakt het dvd-menu voor een USB-stick.")
    ontleder.add_argument("--poort", type=int, default=0, help="vaste poort (standaard: een vrije poort)")
    ontleder.add_argument("--geen-browser", action="store_true", help="het scherm niet automatisch openen")
    ontleder.add_argument("--selftest", metavar="RAPPORT", help="alles natrekken en stoppen")
    ontleder.add_argument("--versie", action="version", version=f"MenuBouwer {VERSIE}")
    gekozen = ontleder.parse_args(argv)

    if gekozen.selftest:
        return selftest(gekozen.selftest)

    bouwer = Bouwer(poort=gekozen.poort, open_browser=not gekozen.geen_browser)
    try:
        adres = bouwer.start()
    except OSError as fout:
        _tekst(f"  Poort {gekozen.poort} is bezet ({fout}); ik pak een vrije poort.")
        bouwer = Bouwer(poort=0, open_browser=not gekozen.geen_browser)
        adres = bouwer.start()

    _tekst("")
    _tekst("  MenuBouwer " + VERSIE + " - dvd-menu voor de USB-stick")
    _tekst("  " + "-" * 58)
    _tekst("  Het scherm opent in je browser: " + adres)
    _tekst("  Gebeurt er niets? Open dat adres dan zelf in Chrome, Edge of Firefox.")
    _tekst("")
    _tekst("  Laat dit venster openstaan terwijl je werkt.")
    _tekst("  Sluit dit venster (of klik 'Afsluiten' in het scherm) om te stoppen.")
    _tekst("")

    if not gekozen.geen_browser and not _open_browser(adres):
        _tekst("  (De browser kon niet automatisch openen; gebruik het adres hierboven.)")

    def stoppen(*_):
        bouwer.stoppen.set()

    for signaal in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(signaal, stoppen)
        except (ValueError, AttributeError):
            pass

    try:
        bouwer.wacht()
    except KeyboardInterrupt:
        pass
    bouwer.stop()
    _tekst("  Gestopt. Je menu staat op de stick.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

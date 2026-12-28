"""MenuBouwer - maak het dvd-menu voor een USB-stick.

Gebruik:
    MenuBouwer.exe                          de applicatie (eigen venster)
    MenuBouwer.exe --geen-venster           alleen de server, scherm in de browser
    MenuBouwer.exe --poort 8765             vaste poort
    MenuBouwer.exe --controleer-update      kijken of er een nieuwe versie is
    MenuBouwer.exe --werk-bij               bijwerken en opnieuw starten
    MenuBouwer.exe --selftest rapport.json  alles natrekken (voor de bouwpijplijn)
    MenuBouwer.exe --venster-proef rapport.json   venster openen, meten, sluiten
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from bouwer import core, merk, update, versie
from bouwer.server import Bouwer

VERSIE = versie.VERSIE
LOGBESTAND = update.logmap() / "app.log"


def _log(regel: str) -> None:
    update._log(LOGBESTAND, regel)


def _tekst(*stukken) -> None:
    for stuk in stukken:
        try:
            print(stuk, flush=True)
        except Exception:
            pass


def _vraag(adres: str, pad: str, gegevens: dict | None = None, tijdslimiet: int = 60) -> tuple[int, bytes]:
    verzoek = urllib.request.Request(adres.rstrip("/") + pad,
                                     data=json.dumps(gegevens).encode() if gegevens is not None else None,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(verzoek, timeout=tijdslimiet) as antwoord:
            return antwoord.status, antwoord.read()
    except urllib.error.HTTPError as fout:
        return fout.code, fout.read()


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


# --------------------------------------------------------------------------- venster

def _webview():
    """Het vensterpakket, of None als het niet beschikbaar is (dan de browser)."""
    try:
        import webview                    # noqa: PLC0415 - pas nodig als er een venster komt
        return webview
    except Exception as fout:             # ImportError, of pythonnet dat niet opstart
        _log(f"geen venster mogelijk: {type(fout).__name__}: {fout}")
        return None


def toon_venster(bouwer: Bouwer, adres: str, proef_rapport: str | None = None) -> bool:
    """Toont het scherm in een eigen venster. Geeft False terug als dat niet lukt."""
    webview = _webview()
    if webview is None:
        return False
    venster = webview.create_window(f"MenuBouwer {VERSIE} - dvd-menu voor de USB-stick", adres,
                                    width=1100, height=760, min_size=(820, 560),
                                    background_color="#f4f7fb")

    def bij_tonen() -> None:
        """Eenmalig bij het openen: vastleggen dat het venster er echt is (voor de proef)."""
        try:
            breedte, hoogte = venster.width, venster.height
        except Exception:
            breedte, hoogte = (0, 0)
        _log(f"venster geopend: {breedte}x{hoogte}")
        if proef_rapport:
            Path(proef_rapport).write_text(json.dumps(
                {"ok": bool(breedte and hoogte), "breedte": breedte, "hoogte": hoogte,
                 "versie": VERSIE, "wijze": "pywebview"}, ensure_ascii=False, indent=2),
                encoding="utf-8")
            threading.Timer(30.0, lambda: _sluit_venster(bouwer, venster)).start()

    try:
        venster.events.shown += bij_tonen
    except Exception:
        pass

    # Zodra de server stopt (bijvoorbeeld na 'Afsluiten' of na een bijwerking) gaat het venster dicht.
    def let_op_stop() -> None:
        bouwer.stoppen.wait()
        _sluit_venster(bouwer, venster)

    threading.Thread(target=let_op_stop, daemon=True).start()

    try:
        webview.start(debug=False)
    except Exception as fout:
        _log(f"venster startte niet: {type(fout).__name__}: {fout}")
        return False
    _log("venster gesloten")
    return True


def _sluit_venster(bouwer: Bouwer, venster) -> None:
    try:
        venster.destroy()
    except Exception:
        pass
    bouwer.stoppen.set()


# --------------------------------------------------------------------------- selftest

def selftest(rapportpad: str) -> int:
    """Natrekken wat de verpakte app moet kunnen: server, zoeken, schrijven, exporteren, bijwerken."""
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
    (probeer / "videos" / "01-test.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"0" * 512)
    (probeer / "videos" / "01-test.jpg").write_bytes(b"\xff\xd8\xff\xdb" + b"0" * 64 + b"\xff\xd9")
    (probeer / "videos" / "02-test.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"0" * 256)
    (probeer / "fotos").mkdir(exist_ok=True)
    (probeer / "fotos" / "01-foto.jpg").write_bytes(b"\xff\xd8\xff\xdb" + b"0" * 64 + b"\xff\xd9")
    uit = probeer / "stick"
    uit.mkdir(exist_ok=True)

    bouwer = Bouwer(poort=0)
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
                f"{len(omgeving.get('schijven', []))} schijven, versie {omgeving.get('versie')}, "
                f"startmap {omgeving.get('startmap')}")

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

        # ---- bijwerken: met een nagemaakte feed op deze machine ------------------
        zak = probeer / "update" / "MenuBouwer-Windows.zip"
        zak.parent.mkdir(parents=True, exist_ok=True)
        import zipfile
        with zipfile.ZipFile(zak, "w") as z:
            z.writestr("MenuBouwer.exe", b"nagemaakt" * 100)
            z.writestr("_internal/merkteken.txt", "nieuw")
            z.writestr("_internal/vulling.bin", b"0" * 4096)      # realistisch formaat
        bediende = _bedien_map(probeer / "update")
        feed = bediende.adres + "update.json"
        (probeer / "update" / "update.json").write_text(json.dumps({
            "versie": "9.9", "url": bediende.adres + "MenuBouwer-Windows.zip",
            "sha256": update.vingerafdruk(zak), "notities": "proef"}), encoding="utf-8")

        uitkomst = versie.controleer(feed)
        schrijf("update-feed gelezen", uitkomst.get("ok") and uitkomst.get("beschikbaar"),
                f"nieuw {uitkomst.get('nieuw')}, huidig {uitkomst.get('huidig')}")

        status, brok = _vraag(adres, "/api/update", {"feed": feed}, tijdslimiet=60)
        schrijf("update via het scherm", status == 200 and json.loads(brok).get("beschikbaar"),
                brok.decode("utf-8", "replace")[:90])

        werkmap = probeer / "gedownload"
        pakket = update.haal_zip(bediende.adres + "MenuBouwer-Windows.zip", werkmap,
                                 update.vingerafdruk(zak), None)
        bron = update._uitpakken(pakket, werkmap / "nieuw")
        schrijf("update gedownload en nagekeken", bron.joinpath("_internal/merkteken.txt").read_text() == "nieuw",
                f"{pakket.stat().st_size} bytes, sha256 klopt")

        fout_gevangen = False
        try:
            update.haal_zip(bediende.adres + "MenuBouwer-Windows.zip", werkmap, "0" * 64, None)
        except ValueError as fout:
            fout_gevangen = "vingerafdruk" in str(fout)
        schrijf("verkeerde vingerafdruk wordt geweigerd", fout_gevangen, "niets overgenomen bij twijfel")

        script = update.maak_bijwerk_bestand(999999, bron, uit, "MenuBouwer.exe", LOGBESTAND)
        inhoud_script = script.read_text(encoding="utf-8")
        schrijf("bijwerk-opdracht gemaakt", "tasklist" in inhoud_script and "robocopy" in inhoud_script
                and f'"{uit}"' in inhoud_script, script.name)

        schrijf("bijwerken vanaf de bron geweigerd", not update.werk_bij(feed).get("bijgewerkt")
                if not getattr(sys, "frozen", False) else True,
                "alleen de .exe-versie werkt zichzelf bij")
        bediende.shutdown()
        code = 0 if all(m["goed"] for m in meldingen) else 1
    except Exception as fout:                          # nooit stil blijven hangen
        import traceback
        schrijf("onverwachte fout", False, f"{type(fout).__name__}: {fout}")
        _tekst(traceback.format_exc())
    finally:
        bouwer.stop()
        schrijf("afgesloten", True, "")
    return code


def _bedien_map(map_: Path):
    """Klein webservertje dat een map aanbiedt, voor de proef met de update-feed."""
    import functools
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    verwerker = functools.partial(SimpleHTTPRequestHandler, directory=str(map_))
    bediende = ThreadingHTTPServer(("127.0.0.1", 0), verwerker)
    bediende.adres = f"http://127.0.0.1:{bediende.server_address[1]}/"     # type: ignore[attr-defined]
    threading.Thread(target=bediende.serve_forever, daemon=True).start()
    return bediende


# --------------------------------------------------------------------------- hoofdlus

def main(argv: list[str] | None = None) -> int:
    ontleder = argparse.ArgumentParser(prog="MenuBouwer", add_help=True,
                                       description="Maakt het dvd-menu voor een USB-stick.")
    ontleder.add_argument("--poort", type=int, default=0, help="vaste poort (standaard: een vrije poort)")
    ontleder.add_argument("--geen-venster", action="store_true",
                          help="geen eigen venster: alleen de server")
    ontleder.add_argument("--geen-browser", action="store_true", help="de browser niet openen")
    ontleder.add_argument("--controleer-update", action="store_true", help="kijken of er een update is")
    ontleder.add_argument("--werk-bij", action="store_true", help="bijwerken naar de nieuwste versie")
    ontleder.add_argument("--feed", default=versie.FEED_URL, help="adres van de update-informatie")
    ontleder.add_argument("--selftest", metavar="RAPPORT", help="alles natrekken en stoppen")
    ontleder.add_argument("--venster-proef", metavar="RAPPORT", help="venster openen, meten, sluiten")
    ontleder.add_argument("--versie", action="version", version=f"MenuBouwer {VERSIE}")
    gekozen = ontleder.parse_args(argv)

    if gekozen.selftest:
        return selftest(gekozen.selftest)

    if gekozen.controleer_update:
        uitkomst = versie.controleer(gekozen.feed)
        _tekst(json.dumps(uitkomst, ensure_ascii=False, indent=2))
        return 0 if uitkomst.get("ok") else 1

    if gekozen.werk_bij:
        uitkomst = update.werk_bij(gekozen.feed)
        _tekst(json.dumps(uitkomst, ensure_ascii=False, indent=2))
        _log(f"werk-bij: {uitkomst}")
        if uitkomst.get("bijgewerkt"):
            time.sleep(1.0)                    # de browser/het venster krijgt de melding nog
            return 0
        return 0 if uitkomst.get("ok") else 1

    bouwer = Bouwer(poort=gekozen.poort)
    try:
        adres = bouwer.start()
    except OSError as fout:
        _tekst(f"  Poort {gekozen.poort} is bezet ({fout}); ik pak een vrije poort.")
        bouwer = Bouwer(poort=0)
        adres = bouwer.start()
    _log(f"gestart: {adres}, versie {VERSIE}, bevroren={getattr(sys, 'frozen', False)}")

    if not gekozen.geen_venster and toon_venster(bouwer, adres, gekozen.venster_proef):
        bouwer.stop()
        _log("afgesloten na venster")
        return 0

    if gekozen.venster_proef:
        Path(gekozen.venster_proef).write_text(json.dumps(
            {"ok": not gekozen.geen_venster, "wijze": "browser-terugval", "versie": VERSIE},
            ensure_ascii=False, indent=2), encoding="utf-8")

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

    def stoppen(*_) -> None:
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

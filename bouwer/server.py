"""Lokale server: levert het scherm van de MenuBouwer en de bijbehorende opdrachten.

De server luistert alleen op 127.0.0.1 en accepteert uitsluitend verzoeken waarvan de
Host-regel naar deze computer wijst, zodat een willekeurige website in de browser geen
bestanden op de stick kan laten schrijven.
"""
from __future__ import annotations

import json
import mimetypes
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import core, merk, ui, update, versie

VERSIE = versie.VERSIE
_MAX_LIJF = 8 * 1024 * 1024


class Bouwer:
    """Houdt de status bij die het scherm nodig heeft (poort, laatste rapport, afsluiten)."""

    def __init__(self, poort: int = 0):
        self.poort = poort
        self.stoppen = threading.Event()
        self.laatste_rapport: dict | None = None
        self.server: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None

    # ---- levensloop ------------------------------------------------------
    def _handler(self):
        bouwer = self

        class Handler(BaseHTTPRequestHandler):
            server_version = f"MenuBouwer/{VERSIE}"
            protocol_version = "HTTP/1.1"

            # ---- helpers ----
            def _host_ok(self) -> bool:
                host = (self.headers.get("Host") or "").split(":")[0].strip("[]").lower()
                return host in {"127.0.0.1", "localhost", "::1", ""}

            def _stuur(self, inhoud: bytes, soort: str = "text/html; charset=utf-8", code: int = 200,
                       extra: dict | None = None) -> None:
                self.send_response(code)
                self.send_header("Content-Type", soort)
                self.send_header("Content-Length", str(len(inhoud)))
                self.send_header("Cache-Control", "no-store")
                for sleutel, waarde in (extra or {}).items():
                    self.send_header(sleutel, waarde)
                self.end_headers()
                try:
                    self.wfile.write(inhoud)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def _json(self, gegevens: dict, code: int = 200) -> None:
                self._stuur(json.dumps(gegevens, ensure_ascii=False).encode("utf-8"),
                            "application/json; charset=utf-8", code)

            def _tekst(self, inhoud: str, soort: str, bestandsnaam: str) -> None:
                self._stuur(inhoud.encode("utf-8"), soort,
                            extra={"Content-Disposition": f'attachment; filename="{bestandsnaam}"'})

            def _lijk(self) -> dict:
                lengte = int(self.headers.get("Content-Length") or 0)
                if lengte <= 0:
                    return {}
                if lengte > _MAX_LIJF:
                    raise ValueError("verzoek te groot")
                return json.loads(self.rfile.read(lengte).decode("utf-8") or "{}")

            def _beeld(self, pad: str) -> None:
                """Miniatuur in het scherm: alleen plaatjes, alleen van deze computer."""
                bestand = Path(pad).expanduser()
                if bestand.suffix.lower() not in core.ALLES_EXT or not bestand.is_file():
                    return self._json({"fout": "geen plaatje"}, 404)
                if bestand.stat().st_size > 25 * 1024 * 1024:
                    return self._json({"fout": "plaatje te groot voor het voorbeeld"}, 413)
                soort = mimetypes.guess_type(bestand.name)[0] or "application/octet-stream"
                self._stuur(bestand.read_bytes(), soort, extra={
                    "X-Content-Type-Options": "nosniff",
                    "Cross-Origin-Resource-Policy": "same-origin",
                })

            def _sluit_af(self) -> None:
                """Na een geslaagde bijwerking: server stoppen, zodat het opdrachtbestand kan overnemen."""
                bouwer.stoppen.set()
                bouwer.stop()

            def log_message(self, *args) -> None:      # geen regels in het zwarte venster
                pass

            # ---- routes ----
            def do_GET(self) -> None:
                if not self._host_ok():
                    return self._json({"fout": "ongeldige host"}, 403)
                pad = urllib.parse.urlparse(self.path)
                vraag = urllib.parse.parse_qs(pad.query)
                try:
                    if pad.path in ("/", "/index.html"):
                        pagina = (ui.SCHERM.replace("__VERSIE__", VERSIE)
                                  .replace("__LOGO__", merk.logo_data_uri())
                                  .replace("__TAGLINE__", merk.TAGLINE))
                        return self._stuur(pagina.encode("utf-8"))
                    if pad.path == "/api/omgeving":
                        return self._json({"schijven": core.schijven(), "startmap": core.startmap(),
                                           "project": core.leeg_project(core.startmap()),
                                           "versie": VERSIE,
                                           "feed": versie.FEED_URL,
                                           "project_url": versie.PROJECT})
                    if pad.path == "/api/map":
                        return self._json(core.lees_map(vraag.get("pad", [core.startmap()])[0]))
                    if pad.path == "/api/beeld":
                        return self._beeld(vraag.get("pad", [""])[0])
                    if pad.path == "/api/update":
                        return self._json(versie.controleer(vraag.get("feed", [versie.FEED_URL])[0]))
                    if pad.path == "/api/afsluiten":
                        self._json({"ok": True})
                        bouwer.stoppen.set()
                        threading.Thread(target=bouwer.stop, daemon=True).start()
                        return
                    return self._json({"fout": "onbekend adres"}, 404)
                except FileNotFoundError as fout:
                    return self._json({"fout": str(fout)}, 404)
                except PermissionError as fout:
                    return self._json({"fout": str(fout)}, 403)
                except Exception as fout:                       # nooit stil hangen
                    return self._json({"fout": f"{type(fout).__name__}: {fout}"}, 500)

            def do_POST(self) -> None:
                if not self._host_ok():
                    return self._json({"fout": "ongeldige host"}, 403)
                pad = urllib.parse.urlparse(self.path).path
                try:
                    gegevens = self._lijk()
                    if pad == "/api/zoek":
                        soort = gegevens.get("soort", "video")
                        gevonden = core.zoek_bestanden(gegevens.get("pad", ""), soort)
                        return self._json({"bestanden": gevonden, "aantal": len(gevonden)})
                    if pad == "/api/controleer":
                        return self._json(core.controleer(gegevens))
                    if pad == "/api/maak":
                        rapport = core.schrijf_menu(gegevens)
                        bouwer.laatste_rapport = rapport
                        return self._json(rapport)
                    if pad == "/api/download":
                        soort = gegevens.get("soort", "html")
                        naam = "index.html" if soort == "html" else "afspeellijst.js"
                        tekst = core.opslaan_als_bestand(gegevens, soort)
                        return self._tekst(tekst, "text/html; charset=utf-8" if soort == "html"
                                           else "text/javascript; charset=utf-8", naam)
                    if pad == "/api/update":
                        return self._json(versie.controleer(gegevens.get("feed") or versie.FEED_URL))
                    if pad == "/api/bijwerken":
                        uitkomst = update.werk_bij(gegevens.get("feed") or versie.FEED_URL)
                        if uitkomst.get("bijgewerkt"):
                            threading.Timer(2.5, self._sluit_af).start()
                        return self._json(uitkomst)
                    if pad == "/api/project":
                        return self._json({"project": gegevens})
                    return self._json({"fout": "onbekend adres"}, 404)
                except FileNotFoundError as fout:
                    return self._json({"fout": str(fout)}, 404)
                except ValueError as fout:
                    return self._json({"fout": str(fout)}, 400)
                except PermissionError as fout:
                    return self._json({"fout": f"Geen schrijfrechten in deze map: {fout}"}, 403)
                except Exception as fout:
                    return self._json({"fout": f"{type(fout).__name__}: {fout}"}, 500)

        return Handler

    def start(self) -> str:
        self.server = ThreadingHTTPServer(("127.0.0.1", self.poort), self._handler())
        self.poort = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        return self.adres

    @property
    def adres(self) -> str:
        return f"http://127.0.0.1:{self.poort}/"

    def wacht(self) -> None:
        self.stoppen.wait()

    def stop(self) -> None:
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass

"""Natrekken of de hele updateketen werkt: feed -> download -> vingerafdruk -> pakket.

Draait op deze machine (Linux) tegen de echte, gepubliceerde bestanden; dat is het enige bewijs
dat de update werkt zonder Windows. Gebruik:  python scripts/controleer_updateketen.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bouwer import versie  # noqa: E402

RELEASE_JSON = "https://github.com/Theberas04/menu-bouwer/releases/latest/download/version.json"


def haal(url: str, tijdslimiet: int = 180, pogingen: int = 5) -> bytes:
    """Haalt een adres op; GitHub heeft na een upload even nodig, vandaar de herhaallus."""
    laatste: Exception | None = None
    for poging in range(1, pogingen + 1):
        verzoek = urllib.request.Request(url, headers={"User-Agent": "MenuBouwer-ketencontrole",
                                                       "Cache-Control": "no-cache"})
        try:
            with urllib.request.urlopen(verzoek, timeout=tijdslimiet) as antwoord:
                return antwoord.read()
        except Exception as fout:                       # noqa: BLE001 - net zolang tot het lukt
            laatste = fout
            print(f"  (poging {poging} mislukt: {fout})")
            time.sleep(10)
    raise RuntimeError(f"{url} is niet te lezen: {laatste}")


def main() -> int:
    goed, fout = 0, 0

    def check(naam: str, voorwaarde: bool, extra: str = "") -> None:
        nonlocal goed, fout
        if voorwaarde:
            goed += 1
            print(f"[goed] {naam} {extra}")
        else:
            fout += 1
            print(f"[FOUT] {naam} {extra}")

    # 1. versie-informatie bij de release
    gegevens = json.loads(haal(RELEASE_JSON).decode("utf-8"))
    print("versie-informatie:", json.dumps(gegevens, ensure_ascii=False))
    check("versie-informatie gelezen", bool(gegevens.get("versie")), gegevens.get("versie", ""))
    check("downloadlink aanwezig", str(gegevens.get("url", "")).startswith("https://"))
    check("vingerafdruk is een sha256", len(str(gegevens.get("sha256", ""))) == 64)

    # 2. de versievergelijking zoals de applicatie die doet
    nieuw = str(gegevens["versie"])
    check("deze versie is de nieuwste", not versie.is_nieuwer(nieuw, versie.VERSIE),
          f"nieuw={nieuw} huidig={versie.VERSIE}")
    check("een oudere installatie ziet de update", versie.is_nieuwer(nieuw, "1.0"),
          f"{nieuw} > 1.0")

    # 3. het pakket ophalen en narekenen
    with tempfile.TemporaryDirectory() as tijdelijk:
        doel = Path(tijdelijk) / "pakket.zip"
        doel.write_bytes(haal(gegevens["url"]))
        gevonden = hashlib.sha256(doel.read_bytes()).hexdigest()
        check("gedownloade pakket klopt met de vingerafdruk", gevonden == gegevens["sha256"],
              f"{doel.stat().st_size // 1024} kB")
        check("het is een ZIP-bestand", zipfile.is_zipfile(doel))
        with zipfile.ZipFile(doel) as zak:
            namen = zak.namelist()
        check("MenuBouwer.exe zit erin", "MenuBouwer.exe" in namen)
        check("de configuratie voor het venster zit erin", "MenuBouwer.exe.config" in namen)
        check("de hulpmiddelen zitten erin", any(n.startswith("_internal/") for n in namen),
              f"{len(namen)} bestanden")
        check("LEES-MIJ zit erin", any("LEES-MIJ" in n for n in namen))

    # 4. de feed in het aparte update-project
    feed = versie.controleer(versie.FEED_URL)
    if not feed.get("ok"):
        print(f"[let] de feed in het update-project is nog niet te lezen: {feed.get('melding')}")
    else:
        check("de feed in het update-project is te lezen", True,
              f"versie {feed.get('nieuw')}, bron {feed.get('bron')}")
        if feed.get("nieuw") != nieuw:
            print(f"[let] het update-project loopt achter: {feed.get('nieuw')} tegen {nieuw} "
                  "(de workflow neemt het binnen een kwartier over)")

    print(f"\n{goed} goed, {fout} fout")
    return 1 if fout else 0


if __name__ == "__main__":
    sys.exit(main())

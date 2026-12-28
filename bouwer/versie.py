"""Versie en update-feed van de MenuBouwer.

De update-informatie staat in een **apart** GitHub-project: `menu-bouwer-updates`. De applicatie
leest daar één klein bestand (`update.json`) en downloadt de nieuwe versie van de opgegeven URL.
Zo hoeft de applicatie niets te weten van de indeling van het bouwproject.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

VERSIE = "1.1"

# Het aparte update-project (openbaar, zodat de applicatie het zonder inloggegevens kan lezen).
FEED_REPO = "Theberas04/menu-bouwer-updates"
FEED_URL = f"https://raw.githubusercontent.com/{FEED_REPO}/main/update.json"

# Terugval als het update-project even niet bereikbaar is: de release van het bouwproject zelf.
TERUGVAL_URL = ("https://github.com/Theberas04/menu-bouwer/releases/latest/download/version.json")

PROJECT = "https://github.com/Theberas04/menu-bouwer"
TIJDSLIMIET = 20          # seconden


def _delen(versie: str) -> tuple:
    """'1.2.3' -> (1, 2, 3); niet-numerieke delen tellen als 0."""
    delen = []
    for stuk in str(versie).strip().lstrip("vV").split("."):
        cijfers = "".join(c for c in stuk if c.isdigit())
        delen.append(int(cijfers) if cijfers else 0)
    while len(delen) < 3:
        delen.append(0)
    return tuple(delen)


def is_nieuwer(nieuw: str, huidig: str = VERSIE) -> bool:
    return _delen(nieuw) > _delen(huidig)


def lees_feed(url: str = FEED_URL, tijdslimiet: int = TIJDSLIMIET) -> dict:
    """Leest update.json. Geeft een leeg dict terug als het niet lukt (geen internet, 404)."""
    verzoek = urllib.request.Request(url, headers={"User-Agent": f"MenuBouwer/{VERSIE}",
                                                   "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(verzoek, timeout=tijdslimiet) as antwoord:
            gegevens = json.loads(antwoord.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, OSError):
        return {}
    return gegevens if isinstance(gegevens, dict) else {}


def controleer(url: str = FEED_URL) -> dict:
    """Kijkt of er een nieuwere versie is. Valt terug op de release van het bouwproject."""
    feed = lees_feed(url)
    bron = url
    if not feed and url != TERUGVAL_URL:
        feed = lees_feed(TERUGVAL_URL)
        bron = TERUGVAL_URL
    if not feed or not feed.get("versie"):
        return {"ok": False, "huidig": VERSIE, "bron": bron,
                "melding": "De update-informatie is niet te lezen. Controleer je internetverbinding."}
    nieuw = str(feed["versie"])
    return {
        "ok": True,
        "huidig": VERSIE,
        "nieuw": nieuw,
        "beschikbaar": is_nieuwer(nieuw),
        "url": feed.get("url", ""),
        "sha256": feed.get("sha256", ""),
        "datum": feed.get("datum", ""),
        "notities": feed.get("notities", ""),
        "bron": bron,
        "melding": (f"Versie {nieuw} is beschikbaar." if is_nieuwer(nieuw)
                    else f"Je hebt de nieuwste versie ({VERSIE})."),
    }

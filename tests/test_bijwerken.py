"""Controles op versie en bijwerken (draaien ook in de bouwpijplijn)."""
import hashlib
import json
import shutil
import sys
import tempfile
import threading
import unittest
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import partial

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bouwer import update, versie  # noqa: E402


def maak_pakket(map_: Path, versie_tekst: str = "9.9") -> Path:
    """Een nagemaakt releasepakket met een merkteken, groot genoeg om realistisch te zijn."""
    map_.mkdir(parents=True, exist_ok=True)
    zak = map_ / "MenuBouwer-Windows.zip"
    with zipfile.ZipFile(zak, "w") as z:
        z.writestr("MenuBouwer.exe", b"nagemaakt" * 100)
        z.writestr("_innerlijk/merkteken.txt", versie_tekst)
        z.writestr("_innerlijk/vulling.bin", b"0" * 8192)
    return zak


def bedien(map_: Path):
    verwerker = partial(SimpleHTTPRequestHandler, directory=str(map_))
    bediende = ThreadingHTTPServer(("127.0.0.1", 0), verwerker)
    bediende.adres = f"http://127.0.0.1:{bediende.server_address[1]}/"
    threading.Thread(target=bediende.serve_forever, daemon=True).start()
    return bediende


class VersieTest(unittest.TestCase):
    def test_vergelijken(self):
        self.assertTrue(versie.is_nieuwer("1.2", "1.1"))
        self.assertTrue(versie.is_nieuwer("2.0", "1.9"))
        self.assertTrue(versie.is_nieuwer("1.10", "1.9"))
        self.assertFalse(versie.is_nieuwer("1.1", "1.1"))
        self.assertFalse(versie.is_nieuwer("1.0", "1.1"))
        self.assertTrue(versie.is_nieuwer("v1.2.1", "1.1.9"))

    def test_feed_lezen_en_controleren(self):
        map_ = Path(tempfile.mkdtemp(prefix="menubouwer-feed-"))
        zak = maak_pakket(map_)
        (map_ / "update.json").write_text(json.dumps({
            "versie": "9.9", "url": "http://voorbeeld/MenuBouwer-Windows.zip",
            "sha256": update.vingerafdruk(zak), "notities": "proef"}), encoding="utf-8")
        bediende = bedien(map_)
        try:
            uitkomst = versie.controleer(bediende.adres + "update.json")
            self.assertTrue(uitkomst["ok"])
            self.assertTrue(uitkomst["beschikbaar"])
            self.assertEqual(uitkomst["nieuw"], "9.9")
            self.assertEqual(uitkomst["notities"], "proef")

            (map_ / "update.json").write_text(json.dumps({"versie": versie.VERSIE}), encoding="utf-8")
            uitkomst = versie.controleer(bediende.adres + "update.json")
            self.assertFalse(uitkomst["beschikbaar"])
        finally:
            bediende.shutdown()

    def test_onleesbare_feed_geeft_nette_melding(self):
        """Ook de terugval moet onbereikbaar zijn, anders leest deze proef de echte release."""
        echt = versie.TERUGVAL_URL
        versie.TERUGVAL_URL = "http://127.0.0.1:1/version.json"
        try:
            uitkomst = versie.controleer("http://127.0.0.1:1/update.json")
        finally:
            versie.TERUGVAL_URL = echt
        self.assertFalse(uitkomst["ok"])
        self.assertIn("niet te lezen", uitkomst["melding"])

    def test_terugval_op_de_release_als_de_feed_ontbreekt(self):
        """Het aparte update-project onbereikbaar, maar de release wel: dan die gebruiken."""
        map_ = Path(tempfile.mkdtemp(prefix="menubouwer-terugval-"))
        (map_ / "version.json").write_text(json.dumps({"versie": "9.9", "url": "http://x/y.zip",
                                                       "sha256": "a" * 64}), encoding="utf-8")
        bediende = bedien(map_)
        echt = versie.TERUGVAL_URL
        versie.TERUGVAL_URL = bediende.adres + "version.json"
        try:
            uitkomst = versie.controleer("http://127.0.0.1:1/update.json")
        finally:
            versie.TERUGVAL_URL = echt
            bediende.shutdown()
        self.assertTrue(uitkomst["ok"])
        self.assertTrue(uitkomst["beschikbaar"])
        self.assertEqual(uitkomst["nieuw"], "9.9")


class BijwerkenTest(unittest.TestCase):
    def test_download_en_vingerafdruk(self):
        map_ = Path(tempfile.mkdtemp(prefix="menubouwer-update-"))
        zak = maak_pakket(map_)
        bediende = bedien(map_)
        try:
            pakket = update.haal_zip(bediende.adres + zak.name, map_ / "gedownload",
                                     update.vingerafdruk(zak), None)
            self.assertEqual(update.vingerafdruk(pakket), update.vingerafdruk(zak))
            bron = update._uitpakken(pakket, map_ / "uitgepakt")
            self.assertTrue((bron / "_innerlijk" / "merkteken.txt").is_file())

            with self.assertRaises(ValueError) as gevangen:
                update.haal_zip(bediende.adres + zak.name, map_ / "gedownload2", "0" * 64, None)
            self.assertIn("vingerafdruk", str(gevangen.exception))
            self.assertFalse((map_ / "gedownload2" / "MenuBouwer-nieuw.zip").exists())

            (map_ / "geenzip.zip").write_text("dit is geen zip", encoding="utf-8")
            with self.assertRaises(ValueError) as gevangen:
                update.haal_zip(bediende.adres + "geenzip.zip", map_ / "gedownload3", "", None)
            self.assertIn("ZIP", str(gevangen.exception))
        finally:
            bediende.shutdown()

    def test_uitpakken_weigert_onveilige_paden(self):
        map_ = Path(tempfile.mkdtemp(prefix="menubouwer-veilig-"))
        zak = map_ / "kwaad.zip"
        with zipfile.ZipFile(zak, "w") as z:
            z.writestr("../buiten.txt", "fout")
            z.writestr("vulling.bin", b"0" * 4096)
        with self.assertRaises(ValueError) as gevangen:
            update._uitpakken(zak, map_ / "uit")
        self.assertIn("onveilig", str(gevangen.exception))
        self.assertFalse((map_.parent / "buiten.txt").exists())

    def test_bijwerk_bestand_wacht_en_herstart(self):
        map_ = Path(tempfile.mkdtemp(prefix="menubouwer-bat-"))
        bron = map_ / "nieuw"
        bron.mkdir()
        bestand = update.maak_bijwerk_bestand(4242, bron, map_ / "doel", "MenuBouwer.exe",
                                              map_ / "log.txt")
        inhoud = bestand.read_text(encoding="utf-8")
        self.assertIn("tasklist", inhoud)
        self.assertIn("4242", inhoud)
        self.assertIn("robocopy", inhoud)
        self.assertIn("MenuBouwer.exe", inhoud)
        self.assertIn(f'"{bron}"', inhoud)          # de nieuwe bestanden komen uit de tijdelijke map
        self.assertIn("del", inhoud)                      # ruimt zichzelf op
        self.assertTrue(inhoud.startswith("@echo off"))

    def test_bijwerken_vanaf_de_bron_wordt_geweigerd(self):
        uitkomst = update.werk_bij()
        self.assertFalse(uitkomst["ok"])
        self.assertIn(".exe", uitkomst["melding"])

    def test_installatiemap_en_logmap(self):
        self.assertTrue(update.installatiemap().is_dir())
        self.assertTrue(str(update.logmap()).endswith("MenuBouwer"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

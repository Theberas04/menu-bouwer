"""Kleine controles op de kern (draait ook in de bouwpijplijn op Windows)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bouwer import core  # noqa: E402


def maak_bronmap() -> Path:
    bron = Path(tempfile.mkdtemp(prefix="menubouwer-test-"))
    (bron / "videos").mkdir()
    (bron / "fotos").mkdir()
    (bron / "videos" / "01-rome.mp4").write_bytes(b"\x00" * 2048)
    (bron / "videos" / "01-rome.jpg").write_bytes(b"\xff\xd8\xff\xd9")   # poster met dezelfde naam
    (bron / "videos" / "02-milaan.mov").write_bytes(b"\x00" * 1024)
    (bron / "fotos" / "a.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    return bron


class KernTest(unittest.TestCase):
    def test_zoeken_vindt_videos_met_poster(self):
        bron = maak_bronmap()
        gevonden = core.zoek_bestanden(str(bron / "videos"), "video")
        namen = sorted(g["naam"] for g in gevonden)
        self.assertEqual(namen, ["01-rome.mp4", "02-milaan.mov"])
        met_poster = [g for g in gevonden if g["poster"]]
        self.assertEqual(len(met_poster), 1)
        self.assertTrue(met_poster[0]["poster"].endswith("01-rome.jpg"))

    def test_paden_worden_relatief_en_bestanden_gekopieerd(self):
        bron = maak_bronmap()
        uit = Path(tempfile.mkdtemp(prefix="menubouwer-stick-"))
        gegevens = core.leeg_project(str(uit))
        gegevens["titel"] = "Proefreis"
        gegevens["kopieer"] = True
        gegevens["videos"] = [{"pad": str(bron / "videos" / "01-rome.mp4"), "titel": "Rome",
                               "dag": "Dag 1", "duur": "", "omschrijving": "", "poster": ""}]
        gegevens["fotos"] = [{"pad": str(bron / "fotos" / "a.jpg"), "bijschrift": "Groepsfoto",
                              "miniatuur": ""}]
        rapport = core.schrijf_menu(gegevens)
        self.assertTrue(rapport["ok"])
        self.assertEqual(rapport["aantal_videos"], 1)
        self.assertEqual(rapport["aantal_fotos"], 1)
        self.assertTrue((uit / "videos" / "01-rome.mp4").is_file())
        self.assertTrue((uit / "posters" / "01-rome.jpg").is_file())      # poster automatisch
        self.assertTrue((uit / "fotos" / "a.jpg").is_file())
        self.assertTrue((uit / "LEES-MIJ.txt").is_file())

        js = json.loads((uit / "afspeellijst.js").read_text(encoding="utf-8")
                        .split("window.REIS = ", 1)[1].rstrip(";\n"))
        self.assertEqual(js["titel"], "Proefreis")
        self.assertEqual(js["videos"][0]["bestand"], "videos/01-rome.mp4")
        self.assertEqual(js["videos"][0]["poster"], "posters/01-rome.jpg")
        self.assertEqual(js["videos"][0]["dag"], "Dag 1")
        self.assertEqual(js["fotos"][0]["bestand"], "fotos/a.jpg")
        self.assertNotIn(str(uit), (uit / "afspeellijst.js").read_text(encoding="utf-8"))

    def test_bestand_buiten_de_stick_geeft_waarschuwing(self):
        bron = maak_bronmap()
        uit = Path(tempfile.mkdtemp(prefix="menubouwer-stick-"))
        gegevens = core.leeg_project(str(uit))
        gegevens["kopieer"] = False
        gegevens["videos"] = [{"pad": str(bron / "videos" / "01-rome.mp4"), "titel": "Rome",
                               "dag": "", "duur": "", "omschrijving": "", "poster": ""}]
        rapport = core.schrijf_menu(gegevens)
        self.assertTrue(any("niet op de stick" in w for w in rapport["waarschuwingen"]))
        self.assertFalse((uit / "videos" / "01-rome.mp4").exists())

    def test_ontbrekend_bestand_wordt_overgeslagen(self):
        uit = Path(tempfile.mkdtemp(prefix="menubouwer-stick-"))
        gegevens = core.leeg_project(str(uit))
        gegevens["videos"] = [{"pad": str(uit / "bestaat-niet.mp4"), "titel": "Weg",
                               "dag": "", "duur": "", "omschrijving": "", "poster": ""}]
        rapport = core.schrijf_menu(gegevens)
        self.assertEqual(rapport["aantal_videos"], 0)
        self.assertEqual(len(rapport["video_ontbreekt"]), 1)

    def test_los_bestand_bevat_de_gegevens(self):
        gegevens = core.leeg_project("")
        gegevens["titel"] = "Losse reis"
        gegevens["videos"] = [{"pad": "videos/x.mp4", "titel": "X", "dag": "Dag 1", "duur": "",
                               "omschrijving": "", "poster": ""}]
        html = core.opslaan_als_bestand(gegevens, "html")
        self.assertIn("window.REIS", html)
        self.assertIn("Losse reis", html)
        self.assertNotIn('src="afspeellijst.js"', html)
        self.assertIn("</html>", html)
        js = core.opslaan_als_bestand(gegevens, "js")
        self.assertIn("window.REIS", js)
        self.assertNotIn("<html", js)

    def test_kontrole_meldt_niet_gevonden_bestanden(self):
        gegevens = core.leeg_project("")
        gegevens["videos"] = [{"pad": "/bestaat/echt/niet.mp4", "titel": "Weg", "dag": "",
                               "duur": "", "omschrijving": "", "poster": ""}]
        meldingen = core.controleer(gegevens)["meldingen"]
        teksten = " ".join(m["tekst"] for m in meldingen)
        self.assertIn("Kies de map op de USB-stick", teksten)
        self.assertIn("Niet gevonden", teksten)

    def test_mappenlijst_toont_ook_tmp(self):
        """Een filter dat /tmp verborg maakte de mappenkiezer onbruikbaar."""
        inhoud = core.lees_map(tempfile.gettempdir())
        self.assertEqual(inhoud["pad"], tempfile.gettempdir())
        self.assertIn("boven", inhoud)

    @unittest.skipUnless(sys.platform.startswith("win"), "stationsletters bestaan alleen op Windows")
    def test_windows_schijven(self):
        self.assertTrue(any(s["pad"].startswith("C:") for s in core.schijven()))


if __name__ == "__main__":
    unittest.main(verbosity=2)

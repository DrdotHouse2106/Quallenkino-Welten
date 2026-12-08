"""Prüft die echte regeln.json auf Formfehler (ohne Netz): python3 -m unittest discover -s scripts"""
import contextlib
import io
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aktualisieren as a  # noqa: E402

LOGO = re.compile(r"^(fanart:(collection|movie|tv)/\d+|https://\S+)$")


class RegelnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regeln = json.loads(a.REGELN.read_text(encoding="utf-8"))
        cls.welten = cls.regeln["welten"]

    def test_namen_und_ids_sind_eindeutig(self):
        gesehen = {}
        for welt in self.welten:
            self.assertTrue(welt.get("name"), "Welt ohne Namen")
            for kennung in [welt.get("id") or welt["name"]] + list(welt.get("aliase", [])):
                wid = a.welt_id(kennung)
                self.assertTrue(wid, f"{welt['name']}: leere ID")
                self.assertNotIn(wid, gesehen, f"ID {wid} bei {welt['name']} und {gesehen.get(wid)}")
                gesehen[wid] = welt["name"]

    def test_logos_sind_quellen_oder_vorhandene_dateien(self):
        for welt in self.welten:
            logos = welt.get("logo", [])
            for logo in [logos] if isinstance(logos, str) else logos:
                if not LOGO.match(logo):
                    self.assertTrue((a.ROOT / logo).is_file(), f"{welt['name']}: Logo {logo} fehlt")

    def test_bibliotheksregeln_sind_textlisten(self):
        for welt in self.welten:
            for feld in ("studios", "sammlungen"):
                werte = welt.get(feld, [])
                self.assertIsInstance(werte, list, f"{welt['name']}: {feld}")
                self.assertTrue(all(isinstance(w, str) and w.strip() for w in werte), f"{welt['name']}: {feld}")

    def test_tmdb_quellen(self):
        for welt in self.welten:
            quelle, ort = welt.get("tmdb", {}), welt["name"]
            for feld in ("firmen", "serien_firmen", "personen"):
                for eintrag in quelle.get(feld, []):
                    self.assertIsInstance(eintrag.get("id"), int, f"{ort}: tmdb.{feld} braucht eine Zahl als id")
            self.assertTrue(all(isinstance(s, int) for s in quelle.get("sammlungen", [])), f"{ort}: tmdb.sammlungen")
            self.assertTrue(all(isinstance(s, str) and s for s in quelle.get("sammlungen_suche", [])), f"{ort}: tmdb.sammlungen_suche")
            for eintrag in quelle.get("firmen_suche", []):
                self.assertTrue(eintrag.get("name"), f"{ort}: tmdb.firmen_suche ohne name")
            for eintrag in quelle.get("suche", []):
                self.assertTrue(eintrag.get("titel"), f"{ort}: tmdb.suche ohne titel")
                self.assertIn(eintrag.get("typ"), ("film", "serie"), f"{ort}: tmdb.suche {eintrag.get('titel')}")
            for muster in quelle.get("ausschluss_muster", []):
                re.compile(muster)

    def test_titel_und_ausschluesse_haben_id_und_typ(self):
        for welt in self.welten:
            for feld in ("titel", "ausschluss"):
                for eintrag in welt.get(feld, []):
                    ort = f"{welt['name']}, {feld}: {eintrag}"
                    if feld == "ausschluss" and eintrag.get("sammlung"):
                        continue
                    self.assertIsNotNone(a.schluessel(eintrag), ort)
                    if eintrag.get("tmdb"):
                        # TMDB-IDs von Filmen und Serien überschneiden sich
                        self.assertIn(eintrag.get("typ"), ("film", "serie"), ort)

    def test_abschnitte(self):
        for welt in self.welten:
            namen = [r.get("name") for r in welt.get("abschnitte", [])]
            self.assertTrue(all(namen), f"{welt['name']}: Abschnitt ohne Namen")
            self.assertEqual(len(namen), len(set(namen)), f"{welt['name']}: Abschnitt doppelt")
            for regel in welt.get("abschnitte", []):
                self.assertIn(regel.get("typ"), (None, "film", "serie"), f"{welt['name']}: {regel['name']}")
                re.compile(regel.get("name_muster", ""))
                for eintrag in regel.get("titel_suche", []):
                    self.assertTrue(eintrag.get("titel"), f"{welt['name']}: {regel['name']}")

    def test_erzeugen_laeuft_ohne_tmdb_durch(self):
        # Wie die Action ohne Schlüssel; prüft dabei auch jede "chronologie" (Formfehler brechen ab)
        alt = json.loads(a.WELTEN.read_text(encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            dokument, _ = a.erzeugen(self.regeln, alt)
        self.assertEqual([w["name"] for w in dokument["welten"]], [w["name"] for w in self.welten])
        json.dumps(dokument)


if __name__ == "__main__":
    unittest.main()

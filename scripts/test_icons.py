"""Tests für icons/icons.json (ohne Netz): python3 -m unittest discover -s scripts"""
import json
import re
import struct
import unittest
from pathlib import Path

ICONS = Path(__file__).resolve().parent.parent / "icons"
KATALOG = ICONS / "icons.json"
MAX_BYTES = 2 * 1024 * 1024


class IconKatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Bricht bei ungültigem JSON ab – damit schlägt jeder Test dieser Klasse fehl
        cls.katalog = json.loads(KATALOG.read_text(encoding="utf-8"))
        cls.icons = [(k, i) for k in cls.katalog["categories"] for i in k["icons"]]

    def test_farben_sind_hex_werte(self):
        self.assertTrue(self.katalog["colors"])
        for farbe in self.katalog["colors"]:
            self.assertRegex(farbe, r"^#[0-9a-fA-F]{6}$")

    def test_kategorien_und_icons_haben_id_und_name(self):
        kategorien = [k["id"] for k in self.katalog["categories"]]
        self.assertEqual(len(kategorien), len(set(kategorien)), "Kategorie-IDs doppelt")
        for kategorie in self.katalog["categories"]:
            self.assertTrue(kategorie["id"] and kategorie["name"] and kategorie["icons"], kategorie.get("id"))
            ids = [i["id"] for i in kategorie["icons"]]
            self.assertEqual(len(ids), len(set(ids)), f"Icon-IDs doppelt in {kategorie['id']}")
            for icon in kategorie["icons"]:
                self.assertTrue(icon["id"] and icon["name"], icon)
                self.assertIn(icon.get("fit", "contain"), ("contain", "cover"), icon["id"])

    def test_jeder_eintrag_zeigt_auf_eine_vorhandene_datei(self):
        for _, icon in self.icons:
            if "file" not in icon:
                self.assertRegex(icon.get("url", ""), r"^https://", icon["id"])
                continue
            pfad = (ICONS / icon["file"]).resolve()
            self.assertTrue(pfad.is_relative_to(ICONS), f"{icon['file']} liegt außerhalb von icons/")
            self.assertTrue(pfad.is_file(), f"{icon['file']} fehlt")

    def test_keine_datei_doppelt_eingetragen(self):
        dateien = [i["file"] for _, i in self.icons if "file" in i]
        self.assertEqual(len(dateien), len(set(dateien)))

    def test_keine_verwaisten_bilder(self):
        eingetragen = {i["file"] for _, i in self.icons if "file" in i}
        vorhanden = {p.relative_to(ICONS).as_posix() for p in ICONS.rglob("*.png")}
        self.assertEqual(vorhanden - eingetragen, set(), "Bilder ohne Eintrag in icons.json")

    def test_bilder_sind_png_256_mit_transparenz(self):
        for _, icon in self.icons:
            if "file" not in icon:
                continue
            daten = (ICONS / icon["file"]).read_bytes()
            self.assertEqual(daten[:8], b"\x89PNG\r\n\x1a\n", icon["file"])
            breite, hoehe = struct.unpack(">II", daten[16:24])
            self.assertEqual((breite, hoehe), (256, 256), icon["file"])
            self.assertIn(daten[25], (4, 6), f"{icon['file']}: kein Alphakanal")
            self.assertLessEqual(len(daten), MAX_BYTES, icon["file"])

    def test_jede_figur_nennt_ihre_herkunft(self):
        # Lizenz (icons/LIZENZ.md): OpenMoji-Kennung oder "quelle": "eigen"
        for _, icon in self.icons:
            if "openmoji" in icon:
                self.assertRegex(icon["openmoji"], r"^[0-9A-F]+(-[0-9A-F]+)*$", icon["id"])
            else:
                self.assertEqual(icon.get("quelle"), "eigen", icon["id"])

    def test_eigene_zeichnungen_haben_eine_svg_quelle(self):
        liste = json.loads((ICONS / "quellen" / "svg" / "liste.json").read_text(encoding="utf-8"))
        quellen = {i["id"] for i in liste["icons"]}
        eigene = {i["id"] for _, i in self.icons if i.get("quelle") == "eigen"}
        self.assertEqual(eigene, quellen)
        for eintrag in liste["icons"]:
            self.assertTrue((ICONS / "quellen" / "svg" / eintrag["kategorie"] / (eintrag["id"] + ".svg")).is_file(), eintrag["id"])


if __name__ == "__main__":
    unittest.main()

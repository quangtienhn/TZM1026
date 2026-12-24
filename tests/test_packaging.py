"""Packaging sanity checks (Wave 4 A4, evidence-limited).

No HA runtime needed: parses manifest.json and translations as data and
checks the version sync between manifest.json and const.VERSION.
Deliberately does NOT assert any minimum HA version: none is declared and
none has been verified (see Wave 3 report).
Run from the repository root:  python -B -m unittest discover -s tests -t .
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _pkgloader import INTEGRATION_DIR, load  # noqa: E402

BASE = INTEGRATION_DIR
const = load("const")
DOMAIN = const.DOMAIN
VERSION = const.VERSION


class PackagingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
        cls.vi = json.loads((BASE / "translations" / "vi.json").read_text(encoding="utf-8"))
        cls.en = json.loads((BASE / "translations" / "en.json").read_text(encoding="utf-8"))

    def test_manifest_required_keys(self):
        for key in ("domain", "name", "config_flow", "version", "iot_class"):
            self.assertIn(key, self.manifest)
        self.assertEqual(self.manifest["domain"], DOMAIN)
        self.assertTrue(self.manifest["config_flow"])

    def test_hacs_manifest_keys(self):
        # HACS integration requirements; this is a local layout check, not a
        # substitute for running HACS/hassfest.
        for key in ("domain", "documentation", "issue_tracker", "codeowners", "name", "version"):
            self.assertIn(key, self.manifest)

    def test_hacs_brand_icon_present(self):
        # Brand spec: icon.png exactly 256x256, icon@2x.png exactly 512x512.
        for name, size in (("icon.png", 256), ("icon@2x.png", 512)):
            icon = BASE / "brand" / name
            self.assertTrue(icon.is_file(), icon)
            data = icon.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(data[12:16], b"IHDR")
            width = int.from_bytes(data[16:20], "big")
            height = int.from_bytes(data[20:24], "big")
            self.assertEqual((width, height), (size, size), name)

    def test_version_sync(self):
        self.assertEqual(self.manifest["version"], VERSION)

    def test_translations_cover_flows(self):
        for tr in (self.vi, self.en):
            self.assertIn("device_id", tr["config"]["step"]["user"]["data"])
            self.assertIn("no_entities", tr["config"]["error"])
            self.assertIn("device_id", tr["options"]["step"]["init"]["data"])
            self.assertIn("no_entities", tr["options"]["error"])

    def test_no_homeassistant_min_declared(self):
        # Guard: nobody may silently declare a min version without evidence.
        self.assertNotIn("homeassistant", self.manifest)


if __name__ == "__main__":
    unittest.main()

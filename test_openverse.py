"""Offline tests for openverse.py (no network: HTTP calls are replaced)."""

import json
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

import openverse as ov

ITEM = {
    "id": "0a1b2c3d-1111-2222-3333-444455556666",
    "title": "Big | Roar",
    "creator": "Jane Doe",
    "creator_url": "https://example.org/jane",
    "license": "by",
    "license_version": "4.0",
    "license_url": "https://creativecommons.org/licenses/by/4.0/",
    "provider": "freesound",
    "foreign_landing_url": "https://freesound.org/s/1/",
    "url": "https://cdn.example.org/roar.wav",
    "filetype": "wav",
    "duration": 4200,
}


class TempRoot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.patches = [
            mock.patch.object(ov, "ROOT", root),
            mock.patch.object(ov, "DOWNLOADS", root / "downloads"),
            mock.patch.object(ov, "RESULTS", root / "results"),
            mock.patch.object(ov, "CREDITS", root / "CREDITS.md"),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()


class TestUrls(unittest.TestCase):
    def test_default_filters_commercial_and_modification(self):
        url = ov.build_search_url("audio", "dragon roar", 5, None, ov.DEFAULT_LICENSE_TYPE)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.assertTrue(url.startswith("https://api.openverse.org/v1/audio/?"))
        self.assertEqual(q["q"], ["dragon roar"])
        self.assertEqual(q["license_type"], ["commercial,modification"])
        self.assertNotIn("license", q)

    def test_explicit_license_overrides_type(self):
        url = ov.build_search_url("images", "volcano", 3, "cc0", ov.DEFAULT_LICENSE_TYPE)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.assertEqual(q["license"], ["cc0"])
        self.assertNotIn("license_type", q)


class TestLabels(unittest.TestCase):
    def test_license_labels(self):
        self.assertEqual(ov.license_label(ITEM), "CC BY 4.0")
        self.assertEqual(ov.license_label({"license": "cc0", "license_version": "1.0"}), "CC0")

    def test_extension(self):
        self.assertEqual(ov.extension_for(ITEM, "audio"), "wav")
        self.assertEqual(ov.extension_for({"url": "https://x/y/pic.PNG"}, "images"), "png")
        self.assertEqual(ov.extension_for({}, "audio"), "mp3")


class TestSearchAndDownload(TempRoot):
    def test_search_saves_results(self):
        with mock.patch.object(ov, "get_json", return_value={"results": [ITEM]}):
            results = ov.search("audio", "Dragon Roar!", 5, None, ov.DEFAULT_LICENSE_TYPE)
        self.assertEqual(len(results), 1)
        saved = json.loads((ov.RESULTS / "audio-dragon-roar.json").read_text())
        self.assertEqual(saved[0]["id"], ITEM["id"])
        self.assertIn("id: " + ITEM["id"], ov.format_result(1, ITEM, "audio"))

    def test_download_writes_file_meta_and_credit_once(self):
        with mock.patch.object(ov, "get_json", return_value=ITEM), \
             mock.patch.object(ov, "http_get", return_value=b"RIFFdata"):
            dest = ov.download("audio", ITEM["id"], "DRG_TEST_01")
            ov.download("audio", ITEM["id"], "DRG_TEST_01")
        self.assertEqual(dest.name, "DRG_TEST_01.wav")
        self.assertEqual(dest.read_bytes(), b"RIFFdata")
        self.assertTrue((ov.DOWNLOADS / "DRG_TEST_01.json").exists())
        credits = ov.CREDITS.read_text()
        self.assertEqual(credits.count("| DRG_TEST_01 |"), 1)
        self.assertIn("Big \\| Roar", credits)
        self.assertIn("[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)", credits)

    def test_download_rejects_bad_asset_id(self):
        with self.assertRaises(ov.OpenverseError):
            ov.download("audio", ITEM["id"], "../evil")

    def test_cli_reports_errors(self):
        with mock.patch.object(ov, "get_json", side_effect=ov.OpenverseError("boom")):
            self.assertEqual(ov.main(["search", "audio", "x"]), 1)


if __name__ == "__main__":
    unittest.main()

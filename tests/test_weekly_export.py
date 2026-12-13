import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from utils.weekly_export import collect_closed, freeze, validate, weekly


def fixture():
    data = {"daily":{"2026-12-07":{"followers":{"instagram":120}},
                     "2026-11-30":{"followers":{"instagram":132}}},
            "inventory":[{"posted_at":1796356800,"media_id":str(i),"title":"secreto",
                          "content_type":"reel" if i < 11 else "image"} for i in range(20)]}
    return weekly(date(2026,12,7), data)


class ExportTests(unittest.TestCase):
    def test_privacidad(self):
        row = fixture()
        current = row["windows"][0]["current"]
        self.assertEqual(current["ig_net"], -12)
        self.assertEqual(current["ig_pieces"], 20)
        self.assertIsNone(current["ig_reels"])
        self.assertNotIn("secreto", json.dumps(row))
        for patch_data in [{"ip":"x"},{"wa_sent":{"token":"x"}},{"wa_sent":True},
                           {"ig_reels":11},{"page_views":float("nan")},{"ig_net":"x"*262145}]:
            candidate = fixture()
            candidate["windows"][0]["current"].update(patch_data)
            with self.assertRaises(ValueError):
                validate(candidate)

    def test_recuperacion(self):
        with tempfile.TemporaryDirectory() as folder:
            target = freeze(fixture(),folder)
            self.assertEqual(target,freeze(fixture(),folder))
            different = fixture()
            different["windows"][0]["current"]["ig_net"] = 25
            with self.assertRaises(FileExistsError):
                freeze(different,folder)
            self.assertTrue((target/"READY").exists())

    def test_lectura_aislada(self):
        with tempfile.TemporaryDirectory() as folder, patch("utils.ops_report.data_dir",return_value=Path(folder)), \
                patch("utils.growth_measurement.load_inventory",return_value=[]):
            target = collect_closed(date(2026,12,7),folder,page_views=[{
                "v":1,"source":"PageView","method":"rows_v1","zone":"America/Argentina/La_Rioja",
                "from":"2026-11-30T00:00:00-03:00","to":"2026-12-07T00:00:00-03:00","views":55}])
            self.assertEqual(json.loads((target/"snapshot.json").read_text())["windows"][0]["current"]["page_views"],55)

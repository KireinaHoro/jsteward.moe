import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import markdown

from . import DATA, TripExtension, load_trip, selection


class TripTests(unittest.TestCase):
    def setUp(self):
        self.data, self.index = load_trip("kansai-2026")

    def test_selection(self):
        self.assertEqual(selection("overview", self.index), [])
        self.assertEqual(selection("arrival, arrival-leg-1", self.index), [0, 1])
        self.assertEqual(selection("2026-12-10", self.index), [0, 1])
        self.assertEqual(selection("namba-umeda..portliner-outbound", self.index),
                         [2, 3, 4, 5, 6])
        for expr in ("typo", "namba-umeda..arrival"):
            with self.assertRaises(ValueError):
                selection(expr, self.index)

    def test_article(self):
        with tempfile.TemporaryDirectory() as output:
            html = markdown.markdown(
                "Trip: kansai-2026\n\n[trip-map]\n\n[trip: arrival]\n\n`[trip: typo]`",
                extensions=["meta", TripExtension(output)])
            self.assertIn('data-trip-legs="[0, 1]"', html)
            self.assertIn('<code>[trip: typo]</code>', html)
            path = Path(output) / "trips/kansai-2026.json"
            self.assertEqual(json.loads(path.read_text()), self.data)

    def test_broken_reference(self):
        name = "kansai-2026.trip.zip"
        with tempfile.TemporaryDirectory() as tmp:
            with ZipFile(DATA / name) as source, ZipFile(Path(tmp) / name, "w") as dest:
                for key in source.namelist():
                    obj = json.loads(source.read(key))
                    if key == "itinerary.json":
                        obj["days"][0]["legs"][0]["shape"] = "missing"
                    dest.writestr(key, json.dumps(obj))
            with self.assertRaisesRegex(ValueError, "shape reference"):
                load_trip("kansai-2026", Path(tmp))

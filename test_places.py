import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json

from fastapi.testclient import TestClient
from build_demo import build
from hosted import index_catalog, main


def rows(key, count):
    return [dict(AttractionId=key, Attraction="Park", AttractionType="Garden",
                 UserId=str(j), TransactionId="1", Rating="4", VisitModeLabel="Solo")
            for j in range(count)]


class Places(unittest.TestCase):
    def test_cutoffs(self):
        for n in [9, 10, 11]:
            data = rows("a", 11) + rows("b", n)
            if n == 9:
                self.assertEqual(list(build(data)), ["Park"])
                data.append(dict(data[-1], UserId="101"))
            catalog = build(data + [data[0], dict(data[0], Rating="")])
            self.assertEqual(len(catalog), 2)
            self.assertEqual(catalog["Park [a]"]["count"], 11)
            self.assertEqual(bool(catalog["Park [a]"]["scores"]), n >= 10)
        with self.assertRaises(ValueError):
            build(data + [dict(data[0], AttractionType="Museum")])

    def test_service(self):
        data = json.loads(Path("demo/data.js").read_text(encoding="utf8").strip()[13:-1])
        with TemporaryDirectory() as directory, patch.object(main, "root", Path(directory)):
            dest = Path(directory) / "visits.db"
            index_catalog.publish(data, dest)
            client = TestClient(main.app)
            for place in data:
                for mode in range(3):
                    params = dict(place=place, mode=mode)
                    matches = client.get("/api/recommend", params=params).json()["matches"]
                    names = {k for k, _ in matches}
                    self.assertEqual(len(names), len(matches))
                    self.assertNotIn(place, names)
                    self.assertLessEqual(len(names), 5)
                    self.assertEqual(matches, sorted(matches, key=lambda x: (-x[1], x[0])))
            self.assertEqual(client.get("/api/recommend?place=missing").status_code, 404)
            self.assertEqual(client.get("/api/recommend?place=a&mode=3").status_code, 422)
            for bad in ["unknown", place]:
                data[place]["scores"][bad] = 0.3
                with self.assertRaises(ValueError):
                    index_catalog.publish(data, dest)
                del data[place]["scores"][bad]
            index_catalog.publish(build(rows("a", 10)), dest)
            self.assertEqual(client.get("/api/recommend?place=Park").json()["matches"], [])

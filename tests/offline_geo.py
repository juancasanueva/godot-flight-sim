"""Exercise the fixed map frame and Geofabrik records without a download."""
import math
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scenery/region"))
import geo


class RegionalData(unittest.TestCase):
    def test_map(self):
        for x, y in [(0, 0), (19, 40), (39, 55)]:
            lon = (653 * 8 + x + .5) * 360 / 32768 - 180
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (1580 * 8 + y + .5) / 32768))))
            self.assertEqual(geo.cell(*geo.project(lon, lat)), (x, y))
        self.assertTrue(geo.airfield(8500, 22500))
        for end in [(7465, 21252), (10652, 22940), (9776, 21407), (8551, 23740)]:
            self.assertTrue(geo.airfield(*end))
        self.assertFalse(geo.airfield(18212, 1725))

    def test_local_features(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "area.gpkg"
            db = sqlite3.connect(path)
            db.execute("create table gis_osm_roads_free (geom blob, fclass text)")
            for lon in (-122.27, -118.0):
                bounds = struct.pack("<4d", lon, lon + .001, 37.8, 37.8)
                line = struct.pack("<BII4d", 1, 2, 2, lon, 37.8, lon + .001, 37.8)
                db.execute("insert into gis_osm_roads_free values (?, 'primary')",
                           (b"GP\x00\x03" + struct.pack("<I", 100000) + bounds + line,))
            db.commit()
            db.close()
            ((attributes, points),) = geo.features(path, "roads", ("fclass",))
            self.assertEqual(attributes, ("primary",))
            self.assertAlmostEqual(points[1][0] - points[0][0], 87.94, delta=.2)
            self.assertEqual(points[0][1], points[1][1])


if __name__ == "__main__":
    unittest.main()

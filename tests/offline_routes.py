"""Check drivable road joins without the regional GeoPackage or Godot."""
from pathlib import Path
import sys
import unittest
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scenery/region"))
import bake_roads as roads


class RoadJoins(unittest.TestCase):
    def setUp(self):
        # A district street and an isolated freeway deck sample.
        csv = "-60,0,60,0,10\n0,100,0,100,15\n"
        with patch("builtins.open", mock_open(read_data=csv)):
            self.mask = roads.street_mask("mask.csv")

    def routes(self, *line):
        return [points for strip in roads.strips(self.mask, line)
                for points, _ in roads.sections(strip)]

    def test_t_junction(self):
        # The source road turns onto a street already rendered by the district.
        approach, = self.routes((0, -42), (0, 0), (42, 0))
        self.assertEqual((approach[0], approach[-1]), ((0, -42), (0, 0)))

    def test_through_crossing(self):
        crossing, = self.routes((-18, -36), (18, 36))
        self.assertEqual((crossing[0], crossing[-1]), ((-18, -36), (18, 36)))

    def test_parallel_duplicate_in_either_direction(self):
        for x in (-48, 48):
            self.assertEqual(self.routes((x, 3), (-x, 3)), [])

    def test_end_to_end_continuation(self):
        continuation, = self.routes((0, 0), (60, 0), (90, 0))
        self.assertEqual((continuation[0], continuation[-1]), ((60, 0), (90, 0)))

    def test_dead_end(self):
        approach, = self.routes((0, -48), (0, -9))
        self.assertEqual(approach[-1], (0, -9))

    def test_hard_exclusions(self):
        left, right = self.routes((0, 70), (0, 130))
        self.assertLess(left[-1][1], 85)
        self.assertGreater(right[0][1], 115)
        self.assertEqual(self.routes((8500, 22500), (8600, 22500)), [])
        self.assertEqual(self.routes((roads.geo.WEST + 5, 0), (roads.geo.WEST + 5, 30)), [])


if __name__ == "__main__":
    unittest.main()

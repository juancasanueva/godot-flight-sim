"""Check the shipped SFO chart without a network connection or a Godot import."""
import json
import math
from pathlib import Path
import struct
import subprocess
import unittest

CHART = Path(__file__).resolve().parents[1] / "scenery/airport/sfo"
STRIPS = [(10652.54 + 22940.07j, 7464.87 + 21252.11j),
          (10546.40 + 23141.88j, 7490.02 + 21523.46j),
          (8384.68 + 23566.14j, 9468.05 + 21503.70j),
          (8550.79 + 23739.86j, 9776.35 + 21407.11j)]
HANGARS = [(158, 202), (208, 183), (265, 166), (143, 256),
           (177, 403), (396, 344), (164, 368), (170, 229)]


class SfoChart(unittest.TestCase):
    def test_survey(self):
        plan = json.loads((CHART / "airside.json").read_text())
        png = CHART / "airside.png"
        width, height = struct.unpack(">II", png.read_bytes()[16:24])
        self.assertEqual((width, height), (4608, 4096))
        alpha = subprocess.check_output(["magick", png, "-alpha", "extract", "-depth", "8", "gray:-"])

        def paved(p):
            x, z = int(p.real) - 6400, int(p.imag) - 19968
            self.assertTrue(0 <= x < width and 0 <= z < height, p)
            return alpha[z * width + x] > 115

        for water in (8260 + 20800j, 10200 + 23500j, 10000 + 22100j):
            self.assertFalse(paved(water))

        paths = [[complex(*p) for p in path] for path in plan["lines"]]
        segments = set()
        for path in paths:
            for a, b in zip(path, path[1:]):
                self.assertTrue(paved(a) and paved((a + b) / 2) and paved(b), (a, b))
                self.assertNotEqual(a, b)
                segment = frozenset((a, b))
                self.assertNotIn(segment, segments)
                segments.add(segment)

        a, b = STRIPS[1]
        entry, exit = a + .03 * (b - a), a + .495 * (b - a)
        offset = 99j * (b - a) / abs(b - a)
        circuit = [entry, entry + offset, exit + offset, exit]
        self.assertTrue(any(len(path) == 4 and max(abs(p - q) for p, q in zip(path, circuit)) < .01
                            for path in paths))

        lamps = [complex(*lamp) for lamp in plan["lights"]]
        self.assertGreater(len(lamps), 500)
        for i, p in enumerate(lamps):
            self.assertTrue(all(abs(p - q) >= 8 for q in lamps[:i]), p)
            self.assertTrue(paved(p), p)
            for a, b in STRIPS:
                local = (p - a) / (b - a)
                self.assertFalse(0 <= local.real <= 1 and abs(local.imag) * abs(b - a) <= 30.5, p)

        parked = []
        self.assertGreaterEqual(len(plan["signs"]), len(plan["stands"]))
        # Each signed lead-in runs from the stop to a vertex on the taxi spine.
        split = len(paths) - len(plan["signs"])
        spine = {p for path in paths[:split] for p in path}
        for (x, z, yaw, label), path in zip(plan["signs"], paths[split:]):
            self.assertEqual(complex(x, z), path[0])
            self.assertIn(path[-1], spine)
            self.assertTrue(label.isalnum())
        self.assertGreaterEqual(len(plan["stands"]), 12)
        for x, z, yaw, bridge in plan["stands"]:
            p = complex(x, z)
            back = complex(math.sin(yaw), math.cos(yaw))
            for offset in (0, 19, -19, 20j, -20j):
                self.assertTrue(paved(p + back * offset), p)
            self.assertEqual(bridge, 0)
            self.assertTrue(all(abs(p - q) >= 50 for q in parked), p)
            for u, v in HANGARS:
                center = 6035.21 + 18998.73j + complex(u, v) * 7.2457
                self.assertGreater(abs(p - center), 125)
            for path in paths[:split]:
                for a, b in zip(path, path[1:]):
                    along = min(1, max(0, ((p - a) / (b - a)).real))
                    self.assertGreater(abs(p - a - along * (b - a)), 37)
            parked.append(p)


if __name__ == "__main__":
    unittest.main()

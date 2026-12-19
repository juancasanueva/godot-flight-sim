"""Exercise both road bake operations without overwriting game data."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RoadCommand(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        (self.project / "project.godot").write_text("config_version=5\n")
        # Use the project's imported dependencies, but isolate the output folder.
        region = self.project / "scenery/region"
        region.mkdir(parents=True)
        for source in [ROOT / ".godot", ROOT / "models", *(ROOT / "scenery").iterdir()]:
            if source.name != "region":
                (self.project / source.relative_to(ROOT)).symlink_to(source, source.is_dir())
        shutil.copy(ROOT / "scenery/region/bake_roads.gd", region)
        self.output = region / "roads.res"
        self.output.write_bytes(b"existing roads")
        self.routes = self.project / "routes.bin"
        self.routes.write_bytes(struct.pack("<III6f", 1, 2, 24, 2, 4, 0, 0, 10, 0))

    def bake(self, *args):
        return subprocess.run(
            ["godot", "--headless", "--path", self.project, "-s",
             "scenery/region/bake_roads.gd", "--", *args],
            capture_output=True, text=True, timeout=30)

    def test_unknown_operation(self):
        result = self.bake("pak", self.routes)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Usage:", result.stderr)
        self.assertEqual(self.output.read_bytes(), b"existing roads")

    def test_pack(self):
        result = self.bake("pack", self.routes)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.output.read_bytes().startswith(b"RSCC"))

    def test_mask(self):
        mask = self.project / "mask.csv"
        result = self.bake("mask", mask)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(mask.read_text().splitlines()[0].split(",")), 5)
        self.assertEqual(self.output.read_bytes(), b"existing roads")


if __name__ == "__main__":
    unittest.main()

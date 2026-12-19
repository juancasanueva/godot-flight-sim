"""Exercise the road and building commands without overwriting game data."""
from pathlib import Path
import shutil
import signal
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BakeCommand(unittest.TestCase):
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
        shutil.copy(ROOT / "scenery/region/bake_blocks.gd", region)
        self.blocks = region / "blocks.res"
        self.blocks.write_bytes(b"existing blocks")
        self.buildings = self.project / "buildings.bin"
        self.buildings.write_bytes(struct.pack("<III10f", 1, 2, 40, 4, 8, 0, 0, 20, 0, 20, 20, 0, 20))
        self.output = region / "roads.res"
        self.output.write_bytes(b"existing roads")
        self.routes = self.project / "routes.bin"
        self.routes.write_bytes(struct.pack("<III6f", 1, 2, 24, 2, 4, 0, 0, 10, 0))

    def bake(self, *args, script="bake_roads.gd", preexec_fn=None):
        return subprocess.run(
            ["godot", "--headless", "--path", self.project, "-s",
             f"scenery/region/{script}", "--", *args],
            capture_output=True, text=True, timeout=30, preexec_fn=preexec_fn)

    def test_building_arguments(self):
        alt = self.project / "other.res"
        for args in [(self.buildings, alt), ()]:
            with self.subTest(args=args):
                result = self.bake(*args, script="bake_blocks.gd")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("Usage:", result.stderr)
                self.assertEqual(self.blocks.read_bytes(), b"existing blocks")
                self.assertFalse(alt.exists())

    def test_building_pack(self):
        result = self.bake(self.buildings, script="bake_blocks.gd")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 buildings in 1 cells", result.stdout)
        self.assertTrue(self.blocks.read_bytes().startswith(b"RSCC"))

    def test_mask_open_failure(self):
        mask = self.project / "missing" / "mask.csv"
        result = self.bake("mask", mask)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(str(mask), result.stderr)
        self.assertFalse(mask.exists())
        self.assertEqual(self.output.read_bytes(), b"existing roads")

    @unittest.skipUnless(hasattr(signal, "SIGXFSZ"), "requires POSIX file limits")
    def test_mask_write_failure(self):
        def limit_output():
            import resource
            signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
            resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))

        mask = self.project / "mask.csv"
        self.assertEqual(self.bake("mask", mask).returncode, 0)
        # Fail both mid-stream and on the final buffered write.
        for limit in (8192, mask.stat().st_size - 1):
            with self.subTest(limit=limit):
                result = self.bake("mask", mask, preexec_fn=limit_output)
                self.assertLessEqual(mask.stat().st_size, limit)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(str(mask), result.stderr)
                self.assertEqual(self.output.read_bytes(), b"existing roads")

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

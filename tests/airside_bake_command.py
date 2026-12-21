"""Both airport exporters must reject a mismatched survey without replacing the mask."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AirsideBakeCommand(unittest.TestCase):
    def test_wrong_airport(self):
        for city, other in [("nyc", "rio/airports/galeao.png"), ("rio", "nyc/airports/jfk.png")]:
            with self.subTest(city=city), tempfile.TemporaryDirectory() as temp:
                project = Path(temp)
                (project / "project.godot").write_text("config_version=5\n")
                airport = Path("scenery") / city / "airports"
                (project / airport).mkdir(parents=True)
                for name in [".godot", "models", "flight", "sky", f"scenery/{city}/geo.gd"]:
                    (project / name).symlink_to(ROOT / name)
                for source in (ROOT / "scenery").iterdir():
                    if source.name != city:
                        (project / "scenery" / source.name).symlink_to(source)
                mask = project / airport / "road_mask.res"
                for source in (ROOT / airport).iterdir():
                    if source.name != mask.name:
                        (mask.parent / source.name).symlink_to(source)
                mask.write_bytes(b"existing mask")
                if city == "nyc":
                    result = subprocess.run(
                        ["godot", "--headless", "--path", project, "-s",
                         airport / "bake_road_mask.gd"],
                        capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("ERROR: Expected -- /path/to/airside.png", result.stderr.splitlines())
                    self.assertIn("[0] _initialize (res://scenery/nyc/airports/bake_road_mask.gd:13)",
                                  result.stderr)
                    self.assertEqual(mask.read_bytes(), b"existing mask")
                    bad = project / "missing.png"
                    result = subprocess.run(
                        ["godot", "--headless", "--path", project, "-s",
                         airport / "bake_road_mask.gd", "--", bad],
                        capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("[1] _initialize (res://scenery/nyc/airports/bake_road_mask.gd:28)",
                                  result.stderr)
                    self.assertEqual(mask.read_bytes(), b"existing mask")
                chart = ROOT / "scenery" / other
                result = subprocess.run(
                    ["godot", "--headless", "--path", project, "-s",
                     airport / "bake_road_mask.gd", "--", chart],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(f"ERROR: Missing or incompatible pavement chart: {chart}",
                              result.stderr.splitlines())
                self.assertEqual(mask.read_bytes(), b"existing mask")


if __name__ == "__main__":
    unittest.main()

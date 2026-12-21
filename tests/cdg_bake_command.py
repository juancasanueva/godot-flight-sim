"""Exercise the CDG road mask command without touching the shipped chart or mask."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CdgBakeCommand(unittest.TestCase):
    def test_unusable_chart(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "project.godot").write_text("config_version=5\n")
            airport = Path("scenery/paris/airports")
            (project / airport).mkdir(parents=True)
            for name in [".godot", "models", "flight", "sky", "scenery/paris/geo.gd"]:
                (project / name).symlink_to(ROOT / name)
            for source in (ROOT / "scenery").iterdir():
                if source.name != "paris":
                    (project / "scenery" / source.name).symlink_to(source)
            for source in (ROOT / airport).iterdir():
                if source.name not in ("cdg.png", "road_mask.res"):
                    (project / airport / source.name).symlink_to(source)

            mask = project / airport / "road_mask.res"
            mask.write_bytes(b"existing mask")
            chart = project / airport / "cdg.png"
            small_png = (ROOT / "scenery/terrain/micro.png").read_bytes()
            for data in (None, b"not a PNG", small_png):
                with self.subTest(size=len(data) if data else None):
                    if data is not None:
                        chart.write_bytes(data)
                    result = subprocess.run(
                        ["godot", "--headless", "--path", project, "-s",
                         airport / "bake_road_mask.gd"],
                        capture_output=True, text=True, timeout=30)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn("ERROR: Missing or incompatible CDG pavement chart",
                                  result.stderr.splitlines())
                    self.assertEqual(mask.read_bytes(), b"existing mask")


if __name__ == "__main__":
    unittest.main()

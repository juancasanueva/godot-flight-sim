"""Check provider-specific diagnostics without writing to shipped imagery."""
from base64 import b64decode
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
# A decodable PNG, but only 1x1 instead of 256x256.
TINY = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


class PhotoCommand(unittest.TestCase):
    def test_tile_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text("config_version=5\n")
            for city, source, area, core in [
                ("nyc", "USGS", "4812-6148.jpg", "19288-24616.core"),
                ("paris", "IGN", "8284-5620.jpg", "33180-22532.core"),
            ]:
                command = f"scenery/{city}/terrain/photos.gd"
                output = (project / command).parent
                output.mkdir(parents=True)
                shutil.copy(ROOT / command, output)
                existing = output / "region.jpg"
                existing.write_bytes(b"existing")
                for error in ("Missing", "Invalid"):
                    with self.subTest(city=city, error=error):
                        if error == "Invalid":
                            for tile in (area, core):
                                (project / tile).write_bytes(TINY)
                        result = subprocess.run(
                            ["godot", "--headless", "--path", tmp, "-s", command, "--", tmp],
                            capture_output=True, text=True, timeout=30)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertEqual(existing.read_bytes(), b"existing")
                        self.assertEqual(result.stderr, "".join(
                            f"{error} {source} tile: {project / tile}\n" for tile in (area, core)))


if __name__ == "__main__":
    unittest.main()

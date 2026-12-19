"""Audit baked canopy and streetlight candidates on protected terrain."""
from pathlib import Path
import subprocess
import numpy as np


def audit():
    step = 32 * 30.19036
    root = Path(__file__).resolve().parents[1] / "scenery" / "region"
    for mask in ("canopy", "glow"):
        pixels = subprocess.check_output(["magick", root / (mask + ".png"), "-depth", "8", "gray:-"])
        grid = np.frombuffer(pixels, np.uint8).reshape((56 * 128, 40 * 128))
        if mask == "canopy":
            assert not grid[1280:4096,768:1920].any()
        area = grid[39*128:47*128,18*128:25*128]
        j, i = np.nonzero(area)
        codes = area[j,i]
        dx = .25 + .5 * (codes & 1) if mask == "canopy" else .5
        dz = .25 + .5 * ((codes >> 1) & 1) if mask == "canopy" else .5
        x = ((i + dx) / 128 + 18 - 40 * .293824) * step
        z = ((j + dz) / 128 + 39 - 40 * .508361092) * step
        protected = ((6850 < x) & (x < 11100) & (20700 < z) & (z < 24200)
                     & (15850 < z - .53 * x) & (z - .53 * x < 19800) & (z + .6 * x > 25400))
        print(mask, len(i), "near SFO;", protected.sum(), "intrusions")
        assert len(i) > 1000 and not protected.any()


if __name__ == "__main__":
    audit()

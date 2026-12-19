"""Bake the offline vegetation survey and distant road light density."""
from pathlib import Path
import subprocess
import sys

import cairo
import numpy as np

from bake_roads import HALF_WIDTH
import geo

HERE = Path(__file__).parent
TERRAIN = HERE.parent / "terrain"
SCALE = 256 / geo.STEP
WIDTH, HEIGHT = 40 * 256, 56 * 256


def raster(divisor=1):
    pixels = np.zeros((HEIGHT//divisor, WIDTH//divisor), dtype=np.uint8)
    surface = cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_A8, pixels.shape[1], pixels.shape[0])
    ctx = cairo.Context(surface)
    ctx.scale(SCALE/divisor, SCALE/divisor)
    ctx.translate(geo.OX, geo.OZ)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    return pixels, ctx


def path(ctx, points):
    ctx.move_to(*points[0])
    for point in points[1:]:
        ctx.line_to(*point)


def masks(db):
    buildings, clear = raster()
    glow, street = raster(2)
    clear.set_line_width(3)
    for _, points in geo.features(db, "buildings_a", ("type",)):
        path(clear, points)
        clear.close_path()
        clear.fill_preserve()
        clear.stroke()

    for (kind, tunnel, bridge), points in geo.features(db, "roads", ("fclass", "tunnel", "bridge")):
        if tunnel == "T" or kind not in (*HALF_WIDTH, "service"):
            continue
        width = HALF_WIDTH.get(kind, 3)
        path(clear, points)
        clear.set_line_width(2 * width + 3)
        clear.stroke()
        if bridge == "T" or kind == "service":
            continue
        path(street, points)
        street.set_line_width(width)
        street.set_source_rgba(1, 1, 1, .52 if width > 5 else .32)
        street.stroke()
    clear.get_target().flush()
    street.get_target().flush()
    # Do not place trees or fictitious street lamps on the authored airfield.
    for j in range(int((20700 + geo.OZ) * SCALE), int((24200 + geo.OZ) * SCALE) + 1):
        for i in range(int((6850 + geo.OX) * SCALE), int((11100 + geo.OX) * SCALE) + 1):
            if geo.airfield((i + .5) / SCALE - geo.OX, (j + .5) / SCALE - geo.OZ):
                buildings[j, i] = 255
                glow[j//2, i//2] = 0
    buildings[10*256:32*256, 6*256:15*256] = 255  # existing relief groves
    return buildings, glow


def coverage():
    shade = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)

    def sample(file, x, y, w=4, h=4):
        width, height = w * 128, h * 128
        raw = subprocess.check_output(["magick", str(file), "-resize", f"{width}x{height}!",
                                       "-depth", "8", "rgb:-"])
        rgb = np.frombuffer(raw, np.uint8).reshape(height, width, 3).astype(np.int32)
        r, g, b = rgb.transpose(2, 0, 1)
        green = (g < 115) & (g * 100 > r * 102) & (b * 100 < g * 86)
        shade[y*128:y*128+height, x*128:x*128+width] = np.where(green, (116-g).clip(1, 63), 0)

    for file in sorted((TERRAIN / "cache").glob("*.jpg")):
        sample(file, *map(int, file.stem.split("_")))
    sample(TERRAIN / "marin.jpg", 12, 28, 16, 12)
    sample(TERRAIN / "presidio.jpg", 16, 42, 16, 12)
    sample(TERRAIN / "downtown.jpg", 32, 42, 12, 12)
    sample(HERE.parent / "waterfront/strait.jpg", 29, 37, 15, 5)
    sample(HERE.parent / "waterfront/port.jpg", 44, 37, 16, 15)
    sample(HERE.parent / "airport/sfo.jpg", 36, 80, 12, 12)
    return shade


def write(name, values):
    h, w = values.shape
    subprocess.run(["magick", "-size", f"{w}x{h}", "-depth", "8", "gray:-",
                    "-strip", "-type", "Grayscale", str(HERE / name)],
                   input=values.tobytes(), check=True)


if __name__ == "__main__":
    blocked, lights = masks(sys.argv[1])
    write("glow.png", lights)
    shade = coverage()
    # Supplement the inferred cover with mapped street trees, including
    # small specimens that disappear in the downsampled imagery.
    for (kind,), points in geo.features(sys.argv[1], "natural", ("fclass",)):
        if kind == "tree":
            x, z = points[0]
            shade[int((z + geo.OZ) * SCALE), int((x + geo.OX) * SCALE)] = 40
    shade[blocked > 64] = 0
    # Keep one crown per 7.55 m square. The two low bits retain its subcell.
    quad = shade.reshape(HEIGHT//2, 2, WIDTH//2, 2).transpose(0, 2, 1, 3).reshape(HEIGHT//2, WIDTH//2, 4)
    packed = quad.max(axis=2) * 4 + quad.argmax(axis=2).astype(np.uint8)
    # Break up regular spacing in solid forest, preserving isolated urban crowns.
    occupied = packed != 0
    dense = occupied & np.roll(occupied, 1, 0) & np.roll(occupied, 1, 1)
    rng = np.random.default_rng(1873)
    packed[dense & (rng.random(packed.shape, dtype=np.float32) < .42)] = 0
    write("canopy.png", packed)
    print("Crown candidates:", np.count_nonzero(packed))

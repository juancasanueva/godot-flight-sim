"""Pack the scans' pictures into the few sheets that the hangar's shaders read.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/hangar/hall_sheets.py -- /path/to/scans /path/of/layers.json

Every sheet is a pile of layers, one under the other or in a grid. Colour sheets carry 1 - metal in alpha;
relief sheets carry the two sides of the normal in red and green and the roughness in blue.
"""
import json
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

SCANS, LAYERS = sys.argv[sys.argv.index("--") + 1:]
HOME = "models/hangar/hall/"
os.makedirs(HOME, exist_ok=True)
GREY = np.array([.2126, .7152, .0722], np.float32)


def read(path, size):
    """A picture at a size that divides its own, rows from the top."""
    image = bpy.data.images.load(path)
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    px = px.reshape(h, w, 4)[::-1, :, :3]
    k = w // size
    return px[:size * k, :size * k].reshape(size, k, size, k, 3).mean((1, 3)) if k > 1 else px


def write(name, px, quality):
    h, w = px.shape[:2]
    if name.endswith("jpg"):       # Blender's own leaves out the full colour that a relief needs.
        spec = oiio.ImageSpec(w, h, 3, "uint8")
        spec.attribute("CompressionQuality", quality)
        spec.attribute("jpeg:subsampling", "4:4:4")
        out = oiio.ImageOutput.create(HOME + name)
        out.open(HOME + name, spec)
        out.write_image(np.ascontiguousarray(px[..., :3], np.float32))
        out.close()
        print("#", name, w, h, os.path.getsize(HOME + name) // 1024, "KiB")
        return
    image = bpy.data.images.new(name, w, h, alpha=True)
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(np.clip(px[::-1], 0, 1).astype(np.float32).ravel())
    image.file_format = "WEBP"
    image.filepath_raw = HOME + name
    image.save(quality=quality)
    print("#", name, w, h, os.path.getsize(HOME + name) // 1024, "KiB")


def pack(name, layers, size, columns, rows, quality=(86, 90)):
    """The import settings of the game cut the sheet into these columns and rows: spare cells stay empty."""
    assert len(layers) <= columns * rows, "Too many layers for the sheet %s: change the slices of its import too." % name
    colour = np.ones((rows * size, columns * size, 4), np.float32)
    relief = np.ones((rows * size, columns * size, 4), np.float32) * np.array([.5, .5, .8, 1], np.float32)
    for i, (diff, corner, normal, rough, metal) in enumerate(layers):
        at = slice(i // columns * size, (i // columns + 1) * size), slice(i % columns * size, (i % columns + 1) * size)
        # Corners the light sheet is too coarse for are darkened here.
        colour[at][..., :3] = diff * (.35 + .65 * corner[..., None])
        colour[at][..., 3] = 1 - .98 * metal
        seen = colour[at][..., :3]
        linear = np.where(seen <= .04045, seen / 12.92, ((seen + .055) / 1.055) ** 2.4) @ GREY
        print("# %s %d mean %.4f rough %.2f" % (name, i, linear.mean(), rough.mean()))
        relief[at][..., :2], relief[at][..., 2] = normal[..., :2], rough
    write(name + "_colour.webp", colour, quality[0])
    write(name + "_relief.jpg", relief, quality[1])


scans = []
for model, material in json.load(open(LAYERS)):
    folder = os.path.join(SCANS, model)
    gltf = json.load(open(os.path.join(folder, model + ".gltf")))
    m = next(m for m in gltf["materials"] if m["name"] == material)
    uri = lambda slot: os.path.join(folder, gltf["images"][gltf["textures"][slot["index"]]["source"]]["uri"])
    pbr = m["pbrMetallicRoughness"]
    arm = read(uri(pbr["metallicRoughnessTexture"]), 512) if "metallicRoughnessTexture" in pbr else np.ones((512, 512, 3), np.float32) * (1, .6, 0)
    scans.append((read(uri(pbr["baseColorTexture"]), 512), arm[..., 0], read(uri(m["normalTexture"]), 512), arm[..., 1], arm[..., 2]))
    print("#", len(scans) - 1, model, material)
pack("scans", scans, 512, 6, 6)


def surface(name, size, metal=0.0):
    p = lambda title: os.path.join(SCANS, name, title + ".jpg")
    return read(p("Diffuse"), size), read(p("AO"), size)[..., 0], read(p("nor_gl"), size), read(p("Rough"), size)[..., 0], np.full((size, size), metal, np.float32)


pack("surfaces", [surface(n, 1024) for n in ("concrete_wall_008", "box_profile_metal_sheet", "painted_metal_shutter", "green_metal_rust", "metal_plate")], 1024, 1, 5)
pack("floor", [surface("concrete_floor_worn_001", 2048)], 2048, 1, 1, (88, 90))

# Plain noise, one value per texel: read between the texels it makes clouds of any size.
spots = np.random.default_rng(7).random((256, 256), np.float32)
write("grain.webp", np.dstack([spots, spots, spots, np.ones_like(spots)]), 100)

# The band of the airfield that can be seen from inside: 12 degrees below the horizon to 40 above it, brightest parts held back.
image = bpy.data.images.load(os.path.join(SCANS, "derelict_airfield_01", "derelict_airfield_01.hdr"))
w, h = image.size
px = np.empty(w * h * 4, np.float32)
image.pixels.foreach_get(px)
band = px.reshape(h, w, 4)[::-1][round(h * 50 / 180):round(h * 102 / 180), :, :3]
band = band / np.percentile(band @ GREY, 60) * .32
band = np.where(band > .6, .6 + .4 * (1 - np.exp(-(band - .6) / .4)), band)
band = np.where(band <= .0031308, band * 12.92, 1.055 * np.maximum(band, 1e-6) ** (1 / 2.4) - .055)
write("outside.webp", np.dstack([band, np.ones(band.shape[:2], np.float32)]), 84)

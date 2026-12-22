"""Rig bohmerang's Mirage 2000 for Skyline Flight. See models/README.md."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_lightning import split
from import_raptor import extract
from import_typhoon import join

OUTPUT = MODELS / "local" / "mirage.glb"
# The donor is already in metres. Rotate +X to Blender +Y (Godot -Z),
# centre the fuselage and seat all three wheels on the studio floor.
ALIGN = Matrix(((0, -1, 0, 0), (1, 0, 0, -3.3954),
                (0, 0, 1, -2), (0, 0, 0, 1)))
PARTS = {
    "Mirage2000-airframe_0": "Skin", "Mirage2000-canopy_1": "Glass",
    "Mirage2000-cockpit_2": "Cockpit", "Mirage2000-hud_3": "Hud",
    "Mirage2000-instrGlass_4": "Lenses", "Mirage2000-landingOff_5": "MirageClosed",
    "Mirage2000-landingOn_6": "Open", "mr2k-landingOnLight_7": "NoseLamp",
    "Mirage2000-rails_8": "Rails",
}
HINGES = {
    "NoseGear": (0, 3.29, -.35), "NoseDoor": (0, 2.98, -.525),
    "MirageRudder": (0, -5.737, 1.175),
}
for side, sign in (("Port", -1), ("Starboard", 1)):
    HINGES[side + "Gear"] = (sign * 1.8, -1.80, -.25)
    HINGES[side + "Door"] = (sign * .22, -1.34, -.50)
    HINGES["Mirage" + side + "Elevon"] = (sign * .87, -4.147, -.215)


def pivot(part):
    part.location = HINGES[part.name]
    part.data.transform(Matrix.Translation(-part.location))
    return part


def gear_part(x, y, z):
    if min(y) > 0:
        if min(z) < -1.95 or (min(map(abs, x)) > .12 and max(z) < -1.75):
            return "NoseWheel"  # Twin tires and outboard hubs
        if max(y) < 3 or (min(map(abs, x)) > .17 and min(z) > -.66):
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95 or (min(map(abs, x)) > 1.72 and max(z) < -1.5):
        return leg + "Wheel"
    # The long outboard covers travel with the legs, not the inboard leaves.
    return leg + ("Door" if max(map(abs, x)) < 1.12 else "Gear")


def landing_gear(objects):
    parts = split(objects["Open"], gear_part)
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(a) + max(a)) / 2 for a in axes]
            part.data.transform(Matrix.Translation(-part.location))
            yield part
        else:
            yield pivot(part)
    lamp = objects["NoseLamp"]
    lamp.parent = parts["NoseGear"]
    lamp.location = -lamp.parent.location
    yield lamp


def flight_part(x, y, z):
    if 1.17 < min(z) < 1.18 and max(z) > 2.63 and min(y) < -6.68 and max(y) < -5.73:
        return "MirageRudder"
    # Moving halves of the four actuator fairings beneath each wing.
    if min(map(abs, x)) > 1 and max(y) < -4.05 and min(y) < -4.38:
        return "MiragePortElevon" if max(x) < 0 else "MirageStarboardElevon"
    return "Fixed"


def airframe(objects):
    surfaces = split(objects["Skin"], flight_part)
    fixed = surfaces.pop("Fixed")
    vertices = fixed.data.vertices
    faces = set(range(len(fixed.data.polygons)))
    # The elevon skins share vertices with the wing. Follow the trailing
    # edge from the root to the tip, leaving the adjacent tail fairing fixed.
    for side, sign in (("Port", -1), ("Starboard", 1)):
        ribs = {v.index for v in vertices
                if .869 < sign * v.co.x < 4.521 and -5.09 < v.co.y < -4.146}
        edge = {v.index for v in vertices
                if v.co.y < -5 or (sign * v.co.x > 4.5 and v.co.y < -4.88)}
        panels = {f.index for f in fixed.data.polygons
                  if ribs.issuperset(f.vertices) and not edge.isdisjoint(f.vertices)}
        if len(panels) != 18:
            raise ValueError(f"Unexpected {side} elevon seam: {len(panels)} faces")
        join(surfaces["Mirage" + side + "Elevon"], extract(fixed, side + "Panels", panels))
        faces -= panels
    for part in surfaces.values():
        yield pivot(part)

    # Split the outer bows and painted sill along the sloping windshield seam.
    rim = {v.index for v in vertices if abs(v.co.x) < .405 and v.co.z > .4
           and 2.296 < v.co.y < 3.105 + .55 * v.co.z}
    bows = {f.index for f in fixed.data.polygons if rim.issuperset(f.vertices)}
    if len(bows) != 246:
        raise ValueError("Unexpected Mirage canopy seam")
    body = extract(fixed, "MirageBody", faces - bows)
    yield join(body, objects["Rails"], objects["Lenses"])
    yield from cockpit(objects, extract(fixed, "OuterFrame", bows))


def cockpit_part(x, y, z):
    surround = max(x) - min(x) > .78 and min(z) > .4
    fittings = min(y) > 3.43 and max(y) < 3.61 and min(z) > .75
    handles = min(map(abs, x)) > .28 and min(z) > .41 and 3.13 < min(y) < 3.42
    return "MirageFrame" if surround or fittings or handles else "MirageDeck"


def cockpit(objects, frame):
    glass = split(objects["Glass"], lambda x, y, z: (
        "MirageWindscreen" if max(y) > 4 else "MirageCanopy"))
    yield from glass.values()
    parts = split(objects["Cockpit"], cockpit_part)
    yield join(parts["MirageDeck"], objects["Hud"])
    yield join(parts["MirageFrame"], frame)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 3.095, .475)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        objects[name].location += offset
        yield objects[name]


def convert(source):
    if not bpy.app.background or bpy.data.filepath or source == OUTPUT.resolve():
        raise ValueError("Run in a fresh background session with the original Mirage GLB")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the Mirage GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["MirageClosed"], *landing_gear(objects), *airframe(objects)]
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder) / OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', use_selection=True,
                                  export_animations=False, export_tangents=True,
                                  export_cameras=False, export_lights=False)
        staged.replace(OUTPUT)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

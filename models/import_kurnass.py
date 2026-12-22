"""Fit both Kurnass variants and the Phantom gear to Skyline Flight. See models/README.md."""
from collections import defaultdict
from functools import partial
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_flagon import RAW
from import_lightning import split

OUTPUT = MODELS / "local" / "kurnass.glb"
# Ignore the Sketchfab presentation transforms. Both Kurnass variants point
# down -Y; the gear donor points down +X, in decimetres and with Z down.
ALIGN = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, .80), (0, 0, 0, 1)))
GEAR = Matrix(((0, .1, 0, 0), (.1, 0, 0, .50), (0, 0, -.1, 0), (0, 0, 0, 1)))
HINGES = {
    "NoseGear": (0, 6.27, -.40), "NoseDoor": (.23, 5.12, -.235),
    "PortGear": (-2.61, -.85, -.10), "PortDoor": (-2.67, -.85, -.09),
    "StarboardGear": (2.61, -.85, -.10), "StarboardDoor": (2.67, -.85, -.09),
}


def meshes(path, indices, samples):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    # Blender suffixes duplicate node names on the second and later imports.
    parts = {}
    for obj in set(bpy.context.scene.objects) - before:
        if obj.type == "MESH":
            index = int(obj.name.split(".")[0].removeprefix("Object_"))
            obj.parent = None
            obj.matrix_world = Matrix.Identity(4)
            obj.data.transform(RAW)
            parts[index] = obj
    if set(parts) != set(indices) or any(
            len(parts[i].data.polygons) != n for i, n in samples.items()):
        raise ValueError(f"Expected the original {path.name} described in models/README.md")
    return {i: parts[i] for i in indices}


def aircraft_part(index, x, y, z):
    # Retracted nose doors, including the two lamps and their fittings.
    if index in (3, 8, 21) and min(y) > -6.58 and max(y) < -4.18 and max(map(abs, x)) < .24:
        if min(z) < -1.04:
            return "KurnassClosed"
    if index == 8:
        if max(z) > .9 and min(y) < -4.5:
            return "KurnassCanopy"
        if max(z) > .9 and max(y) < -3.2:
            return "KurnassRearCanopy"
        if min(z) > 0 and (min(y) < -6.5 or -4.7 < min(y) < -4.6):
            return "KurnassWindscreen"
    if index == 12:
        return "KurnassFrame" if min(y) < -4.47 else "KurnassRearFrame"
    if index == 13:
        # Mirror backs share the fixed cockpit material.
        if -5.93 < min(y) and max(y) < -5.70 and min(z) > .36:
            return "KurnassFrame"
        if -4.46 < min(y) and max(y) < -4 and min(z) > .60:
            return "KurnassRearFrame"
    if index == 23 and min(z) > .19 and max(y) < -3:
        return "KurnassFrame" if min(y) < -4.47 else "KurnassRearFrame"
    if index in (23, 27) and -.09 < min(y) < -.08 and 1.03 < max(y) < 1.05:
        return "KurnassClosed"  # Main covers, not the adjacent speed brakes.
    return "KurnassBody" if 16 <= index <= 27 else "KurnassDeck"


def airframe(groups, source):
    parts = meshes(source, range(2, 29), {4: 504, 5: 6917, 6: 6917})
    for index, obj in parts.items():
        if index in (3, 8, 12, 13, 21, 23, 27):
            for name, piece in split(obj, partial(aircraft_part, index)).items():
                groups[name].append(piece)
        elif index in (4, 5, 6):
            groups["KurnassGBU15"].append(obj)
        elif 16 <= index <= 27:
            groups["KurnassBody"].append(obj)
        else:
            groups["KurnassDeck"].append(obj)
    for pieces in groups.values():
        for piece in pieces:
            piece.data.transform(ALIGN)


def stores(groups, paveway, walleye):
    # One Paveway in its own local frame. Keep the lugs up on both wings.
    for obj in meshes(paveway, range(2, 5), {2: 1782, 3: 384, 4: 7020}).values():
        for station in (-2.04, 2.04):
            mount = Matrix(((0, -1, 0, station), (1, 0, 0, 1.66),
                            (0, 0, 1, -.53), (0, 0, 0, 1)))
            data = obj.data.copy()
            data.transform(mount)
            piece = bpy.data.objects.new("Paveway", data)
            bpy.context.scene.collection.objects.link(piece)
            groups["KurnassGBU24"].append(piece)

    # The second Kurnass is already aligned. Only take its outer racks and
    # stores; the four seeker lenses are combined in one source mesh.
    parts = meshes(walleye, range(2, 32), {4: 1296, 6: 9194, 30: 7266})
    for i, name in [(6, "KurnassOuterWalleye"), (7, "KurnassWalleye"),
                    (8, "KurnassWalleye"), (9, "KurnassOuterWalleye"),
                    (30, "KurnassOuterPylons")]:
        parts[i].data.transform(ALIGN)
        groups[name].append(parts[i])
    lenses = split(parts[4], lambda x, y, z: (
        "KurnassOuterWalleye" if min(map(abs, x)) > 3 else "KurnassWalleye"))
    for name, lens in lenses.items():
        lens.data.transform(ALIGN)
        groups[name].append(lens)


def gear_part(x, y, z):
    if min(x) > 30:
        if max(z) > 20:
            return "NoseWheel"
        if min(x) < 38:
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(y) < 0 else "Starboard"
    if max(z) > 18:
        return leg + "Wheel"
    if max(map(abs, y)) > 29 or 10 < max(map(abs, y)) < 16:
        return leg + "Door"
    return leg + "Gear"


def landing_gear(groups, donor):
    parts = meshes(donor, range(4, 21, 2), {16: 13232, 18: 202})
    gear = split(parts[16], gear_part)
    for name, part in gear.items():
        part.data.transform(GEAR)
        groups[name].append(part)
    parts[18].data.transform(GEAR)
    groups["NoseGear"].append(parts[18])
    for leg, side in (("Nose", 0), ("Port", -1), ("Starboard", 1)):
        wheel = gear[leg + "Wheel"]
        shift = -2 - min(v.co.z for v in wheel.data.vertices)
        for suffix in ("Gear", "Wheel", "Door"):
            for v in gear[leg + suffix].data.vertices:
                # Match the narrower wells and level the tires. Extend only
                # the lower strut, not the hinge, door or tire itself.
                if abs(v.co.x) > 2:
                    v.co.x -= side * .15
                if suffix == "Wheel":
                    v.co.z += shift
                elif suffix == "Gear":
                    v.co.z += shift * min(1, max(0, (-v.co.z - .94) / .23))
                elif not side:
                    # Seat the long edge just inside the sloping nose well.
                    v.co.z -= .06
                else:
                    v.co.z += .10


def assemble(name, pieces):
    bpy.ops.object.select_all(action='DESELECT')
    for piece in pieces:
        piece.select_set(True)
    part = pieces[0]
    bpy.context.view_layer.objects.active = part
    if len(pieces) > 1:
        bpy.ops.object.join()
    part.name = part.data.name = name
    if name.endswith("Wheel"):
        axes = zip(*(v.co for v in part.data.vertices))
        part.location = [(min(a) + max(a)) / 2 for a in axes]
    elif name in HINGES:
        part.location = HINGES[name]
    part.data.transform(Matrix.Translation(-part.location))
    return part


def crew():
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    objects = bpy.context.scene.objects
    origin = objects["Pilot"].location.copy()
    for name in ("Pilot", "Helmet"):
        front = objects[name]
        rear = front.copy()
        rear.name = "Rear" + name
        bpy.context.scene.collection.objects.link(rear)
        front.location += Vector((0, 5.44, 1.0)) - origin
        rear.location += Vector((0, 4.02, 1.19)) - origin
        yield front
        yield rear


def convert(source, paveway, donor, walleye):
    if not bpy.app.background or bpy.data.filepath or OUTPUT.resolve() in (source, paveway, donor, walleye):
        raise ValueError("Run in a fresh background session with the four original GLBs")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = defaultdict(list)
    airframe(groups, source)
    stores(groups, paveway, walleye)
    landing_gear(groups, donor)
    parts = [assemble(name, pieces) for name, pieces in sorted(groups.items())]
    parts.extend(crew())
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
    convert(*(Path(path).resolve() for path in sys.argv[sys.argv.index("--") + 1:]))

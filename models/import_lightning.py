"""Rig bohmerang's F-35 Lightning II GLB for Skyline Flight. See models/README.md."""
from collections import defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, islands
from import_raptor import extract

OUTPUT = MODELS / "local" / "lightning.glb"
# +X nose to Blender +Y (Godot -Z), centered on the fuselage midpoint.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.185935),
                (0, 0, .1, .5651045), (0, 0, 0, 1)))
PARTS = {
    "F-35-airframe_0": "LightningBody",
    "F-35-canopy_1": "LightningCanopy",
    "F-35-cockpit_2": "Cockpit",
    "F-35-instrGlass-nav_3": "Nav",
    "F-35-instrGlass-sensor_4": "Sensor",
    "F-35-landingOff_5": "LightningClosed",
    "F-35-landingOn_6": "Open",
    "F-35-landingOnLight_7": "NoseLamp",
}
HINGES = {
    "NoseGear": (0, 3.78, -.05), "NoseDoor": (0, 3.62, -.08),
    "PortGear": (-1.85, -2.32, .1), "PortDoor": (-2.16, -1.58, .22),
    "StarboardGear": (1.85, -2.32, .1), "StarboardDoor": (2.16, -1.58, .22),
}


def cockpit_part(x, y, z):
    # The outer sill, inner bow and crossbar span both sides of the seat.
    # Take the two pairs of fittings with them, but not the headrest.
    bow = max(x) - min(x) > 1 and min(z) > .8
    fittings = min(map(abs, x)) > .32 and min(z) > .99
    return "LightningFrame" if bow or fittings else "LightningDeck"


def gear_part(x, y, z):
    inboard = min(map(abs, x))
    if min(y) > 2:
        if min(z) < -2 or (inboard > .26 and max(z) < -1.7):
            return "NoseWheel"  # Twin tires and outboard hubcaps
        if (inboard > .2 and min(z) > -.7) or (max(y) < 3.5 and max(x) - min(x) > .7):
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95 or inboard > 2.25:
        return leg + "Wheel"
    # Both the forward and outboard leaves move independently of the leg.
    if min(y) > -1.6 or inboard > 2.1:
        return leg + "Door"
    return leg + "Gear"


def split(obj, classify):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    # Connect UV seams for classification only; extract original faces.
    seams = bmesh.ops.find_doubles(mesh, verts=list(mesh.verts), dist=.00001)
    for vertex, target in seams["targetmap"].items():
        if not mesh.edges.get((vertex, target)):
            mesh.edges.new((vertex, target))
    groups = defaultdict(set)
    for group in islands(mesh):
        name = classify(*zip(*(v.co for v in group)))
        groups[name].update(f.index for v in group for f in v.link_faces)
    mesh.free()
    if sum(map(len, groups.values())) != len(obj.data.polygons):
        raise ValueError(f"Unexpected F-35 topology in {obj.name}")
    return {name: extract(obj, name, faces) for name, faces in sorted(groups.items())}


def rig_gear(objects):
    parts = split(objects["Open"], gear_part)
    if set(parts) != set(HINGES) | {"NoseWheel", "PortWheel", "StarboardWheel"}:
        raise ValueError("Unexpected F-35 landing gear")
    for leg in ("Nose", "Port", "Starboard"):
        wheel = parts[leg + "Wheel"]
        # The nose wheels sit 82 mm low; compress the oleo below the lamp,
        # moving the entire fork with the axle. Level the mains the same way.
        shift = -2 - min(v.co.z for v in wheel.data.vertices)
        wheel.data.transform(Matrix.Translation((0, 0, shift)))
        for v in parts[leg + "Gear"].data.vertices:
            v.co.z += shift * min(1, max(0, (-v.co.z - .52) / .86))
        axes = zip(*(v.co for v in wheel.data.vertices))
        wheel.location = [(min(axis) + max(axis)) / 2 for axis in axes]
    for name, location in HINGES.items():
        parts[name].location = location
    for part in parts.values():
        part.data.transform(Matrix.Translation(-part.location))
    lamp = objects["NoseLamp"]
    lamp.parent = parts["NoseGear"]
    lamp.location = -lamp.parent.location
    return [*parts.values(), lamp]


def rig_cockpit(objects):
    parts = split(objects["Cockpit"], cockpit_part)
    if len(parts["LightningFrame"].data.polygons) != 985:
        raise ValueError("Unexpected F-35 canopy surround")
    bpy.ops.object.select_all(action='DESELECT')
    deck = parts["LightningDeck"]
    for piece in (deck, objects["Nav"], objects["Sensor"]):
        piece.select_set(True)
    bpy.context.view_layer.objects.active = deck
    bpy.ops.object.join()
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 4.47, 1.10)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        parts[name] = objects[name]
        parts[name].location += offset
    return parts.values()


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original F-35 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the eight-part F-35 GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["LightningBody"], objects["LightningCanopy"], objects["LightningClosed"]]
    parts.extend(rig_gear(objects))
    parts.extend(rig_cockpit(objects))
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

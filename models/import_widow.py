"""Rig bohmerang's YF-23 Black Widow II GLB for Skyline Flight. See models/README.md."""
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

OUTPUT = MODELS / "local" / "widow.glb"
# Rotate the artist's +X nose to Blender +Y (Godot -Z), center the
# 20.55 m aircraft and put the main tires on the studio floor.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -.609996),
                (0, 0, .1, .27454), (0, 0, 0, 1)))
PARTS = {
    "yf23-airframe_0": "WidowBody",
    "yf23-canopy_1": "Glass",
    "yf23-cockpit_2": "Cockpit",
    "yf23-hud_3": "Hud",
    "yf23-instrGlass_4": "Lenses",
    "yf23-landingOff_5": "WidowClosed",
    "yf23-landingOn_6": "Open",
}
HINGES = {
    "NoseGear": (0, 5.7, -.17), "NoseDoor": (.20, 6.43, -.31),
    "PortGear": (-1.992, -1.57, -.17), "PortDoor": (-2.34, -2.40, -.05),
    "StarboardGear": (1.992, -1.57, -.17), "StarboardDoor": (2.34, -2.40, -.05),
}


def gear_part(x, y, z):
    if min(y) > 5:
        if min(z) < -1.9:
            return "NoseWheel"
        # The single nose door and its hinges run along the starboard sill.
        if min(y) > 6.2 or min(x) > .105 and min(z) > -.8:
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.9:
        return leg + "Wheel"
    if min(map(abs, x)) > 2.18 and min(z) > -.8:
        return leg + "Door"
    return leg + "Gear"


def on_frame(p):
    # Follow the raked bow and rising rails where they meet the fixed
    # windscreen and sill in the welded cockpit surround.
    return p.y - .25 * p.z < 6.18 and p.z > .867 + .20 * (6.18 - p.y)


def classify(source, group, faces):
    x, y, z = zip(*(v.co for v in group))
    if source == "Open":
        yield gear_part(x, y, z), faces
    elif source == "Glass":
        yield "WidowCanopy" if max(y) < 6.49 else "WidowWindscreen", faces
    elif min(y) < 4.6 and max(y) > 7.7:
        frame = {f for f in faces if all(on_frame(v.co) for v in f.verts)}
        yield "WidowFrame", frame
        yield "WidowDeck", faces - frame
    else:
        # Handles and mirrors travel with the bow; the seat and HUD stay put.
        trim = min(y) > 6.25 and max(y) < 6.55 and min(z) > .98
        yield "WidowFrame" if trim else "WidowDeck", faces


def split(obj):
    # Join coincident vertices only for island discovery. Extract from
    # the untouched mesh to retain split normals and UV seams.
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    seams = bmesh.ops.find_doubles(mesh, verts=list(mesh.verts), dist=.00001)
    for vertex, target in seams["targetmap"].items():
        if not mesh.edges.get((vertex, target)):
            mesh.edges.new((vertex, target))
    groups = defaultdict(set)
    for group in islands(mesh):
        faces = {f for v in group for f in v.link_faces}
        for name, subset in classify(obj.name, group, faces):
            groups[name].update(face.index for face in subset)
    mesh.free()
    if sum(map(len, groups.values())) != len(obj.data.polygons):
        raise ValueError(f"Unexpected YF-23 topology in {obj.name}")
    return {name: extract(obj, name, faces) for name, faces in sorted(groups.items())}


def rig_gear(objects):
    parts = split(objects["Open"])
    if set(parts) != set(HINGES) | {"NoseWheel", "PortWheel", "StarboardWheel"}:
        raise ValueError("Unexpected YF-23 landing gear")
    # The nose tire sits 7.6 cm high. Extend the oleo between its collars
    # so the fork descends with the tire but the bay mounts stay fixed.
    drop = -2 - min(v.co.z for v in parts["NoseWheel"].data.vertices)
    parts["NoseWheel"].data.transform(Matrix.Translation((0, 0, drop)))
    for v in parts["NoseGear"].data.vertices:
        v.co.z += drop * min(1, max(0, (-v.co.z - 1.0) / .26))
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(axis) + max(axis)) / 2 for axis in axes]
        else:
            part.location = HINGES[name]
        part.data.transform(Matrix.Translation(-part.location))
    return parts.values()


def rig_cockpit(objects):
    parts = split(objects["Cockpit"]) | split(objects["Glass"])
    bpy.ops.object.select_all(action='DESELECT')
    for piece in (parts["WidowDeck"], objects["Hud"], objects["Lenses"]):
        piece.select_set(True)
    bpy.context.view_layer.objects.active = parts["WidowDeck"]
    bpy.ops.object.join()
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 6.06, 1.05)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        parts[name] = objects[name]
        parts[name].location += offset
    return parts.values()


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original YF-23 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the seven-part YF-23 GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["WidowBody"], objects["WidowClosed"]]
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

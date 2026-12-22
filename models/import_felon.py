"""Rig bohmerang's Su-57 Felon GLB for Skyline Flight. See models/README.md."""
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

OUTPUT = MODELS / "local" / "felon.glb"
# Rotate the artist's +X nose to Blender +Y (Godot -Z), center the
# 19.59 m fuselage and put the main tires on the studio floor.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -1.0989),
                (0, 0, .1, .420507), (0, 0, 0, 1)))
PARTS = {
    "SU57-airframe_0": "FelonBody",
    "SU57-canopy_1": "Glass",
    "SU57-cockpit_2": "Cockpit",
    "SU57-hud_3": "Hud",
    "SU57-instrGlass_4": "Lenses",
    "SU57-landingOff_5": "FelonClosed",
    "SU57-landingOn_6": "Open",
    "SU57-landingOnLight_7": "NoseLamp",
}
HINGES = {
    "NoseGear": (0, 3.52, 0), "NoseDoor": (.31, 3.65, -.05),
    "PortGear": (-2.125, -2.65, .10), "PortDoor": (-2.44, -1.6, .18),
    "StarboardGear": (2.125, -2.65, .10), "StarboardDoor": (2.44, -1.6, .18),
}


def gear_part(x, y, z):
    if min(y) > 2:
        if min(z) < -1.65:
            return "NoseWheel"
        # Forward hatch, side leaves and their hinges, but not the mudguard.
        if min(y) > 3.9 or min(map(abs, x)) > .18 and min(z) > -.4:
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95:
        return leg + "Wheel"
    if min(map(abs, x)) > 2.37 and min(z) > -.8:
        return leg + "Door"
    return leg + "Gear"


def on_frame(p):
    # The moving bow is welded to the windshield. Follow its rake and
    # the rising side rails, leaving the rear bulkhead and tub in place.
    return p.y - .43 * p.z < 5.275 and p.z > 1.125 + .25 * (5.73 - p.y)


def classify(source, group, faces):
    x, y, z = zip(*(v.co for v in group))
    if source == "Open":
        yield gear_part(x, y, z), faces
    elif source == "Glass":
        yield "FelonCanopy" if max(y) < 6 else "FelonWindscreen", faces
    elif source == "Lenses":
        yield "FelonTailLens" if max(y) < 0 else "FixedLenses", faces
    elif max(y) > 7 and min(y) < 5:
        frame = {f for f in faces if all(on_frame(v.co) for v in f.verts)}
        yield "FelonFrame", frame
        yield "FelonDeck", faces - frame
    else:
        # Attach the mirrored handles, mirrors and trim, not the ejection seat.
        trim = min(map(abs, x)) > .27 and min(z) > 1.1 and max(y) < 5.9
        yield "FelonFrame" if trim else "FelonDeck", faces


def split(obj):
    # Bridge UV seams only for island discovery. Export original faces
    # so the paint coordinates and split normals survive.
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
        raise ValueError(f"Unexpected Su-57 topology in {obj.name}")
    return {name: extract(obj, name, faces) for name, faces in sorted(groups.items())}


def rig_gear(objects):
    parts = split(objects["Open"])
    if set(parts) != set(HINGES) | {"NoseWheel", "PortWheel", "StarboardWheel"}:
        raise ValueError("Unexpected Su-57 landing gear")
    # The twin nose tires sit 30 cm high. Extend the oleo between the
    # lamp assembly and the fork, keeping the bay mounts and lights fixed.
    drop = -2 - min(v.co.z for v in parts["NoseWheel"].data.vertices)
    parts["NoseWheel"].data.transform(Matrix.Translation((0, 0, drop)))
    for v in parts["NoseGear"].data.vertices:
        v.co.z += drop * min(1, max(0, (-v.co.z - .75) / .33))
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(axis) + max(axis)) / 2 for axis in axes]
        else:
            part.location = HINGES[name]
        part.data.transform(Matrix.Translation(-part.location))
    lamp = objects["NoseLamp"]
    lamp.parent = parts["NoseGear"]
    lamp.location = -lamp.parent.location
    return [*parts.values(), lamp]


def rig_cockpit(objects):
    parts = split(objects["Cockpit"]) | split(objects["Glass"]) | split(objects["Lenses"])
    bpy.ops.object.select_all(action='DESELECT')
    for piece in (parts["FelonDeck"], objects["Hud"], parts.pop("FixedLenses")):
        piece.select_set(True)
    bpy.context.view_layer.objects.active = parts["FelonDeck"]
    bpy.ops.object.join()
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 5.51, 1.18)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        parts[name] = objects[name]
        parts[name].location += offset
    return parts.values()


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original Su-57 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the eight-part Su-57 GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["FelonBody"], objects["FelonClosed"]]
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

"""Rig bohmerang's F-22 Raptor GLB for Skyline Flight. See models/README.md."""
from collections import defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, islands

OUTPUT = MODELS / "local" / "raptor.glb"
# Rotate the artist's +X nose to Blender +Y (Godot -Z), center the
# 18.92 m fuselage and put the main tires on the studio floor.
SCALE = .0996
ALIGN = Matrix(((0, -SCALE, 0, 0), (SCALE, 0, 0, -4.02861),
                (0, 0, SCALE, .043335), (0, 0, 0, 1)))
PARTS = {
    "F-22-airframe_0": "RaptorBody",
    "F-22-canopy_1": "RaptorCanopy",
    "F-22-cockpit_2": "Cockpit",
    "F-22-hud_3": "Hud",
    "F-22-instrGlass_4": "WingLenses",
    "F-22-landingOff_5": "RaptorClosed",
    "F-22-landingOn_6": "Open",
    "F-22-landingOnLight_7": "NoseLamp",
}
HINGES = {
    "NoseGear": (0, 3.72, -.70), "NoseDoor": (0, 4.13, -.67),
    "PortGear": (-1.29, -2.208, -.61), "PortDoor": (-2.45, -2.2, .02),
    "StarboardGear": (1.29, -2.208, -.61), "StarboardDoor": (2.45, -2.2, .02),
}


def extract(obj, name, faces):
    # Split the untouched source faces so UV seams and corner normals survive.
    data = obj.data.copy()
    mesh = bmesh.new()
    mesh.from_mesh(data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.index not in faces], context='FACES')
    mesh.to_mesh(data)
    mesh.free()
    part = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(part)
    return part


def gear_part(group):
    x, y, z = zip(*(v.co for v in group))
    if min(y) > 3:
        if min(z) < -1.85:
            return "NoseWheel"
        # Both bay leaves, their trim and fasteners flank the lamp assembly.
        if min(map(abs, x)) > .10 and min(z) > -.9:
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95:
        return leg + "Wheel"
    # The inboard fairing travels with the strut; the outer door has its own hinge.
    if min(map(abs, x)) > 2:
        return leg + "Door"
    return leg + "Gear"


def split_gear(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    seams = bmesh.ops.find_doubles(mesh, verts=list(mesh.verts), dist=.00001)
    for vertex, target in seams["targetmap"].items():
        if not mesh.edges.get((vertex, target)):
            mesh.edges.new((vertex, target))
    groups = defaultdict(set)
    for group in islands(mesh):
        groups[gear_part(group)].update(f.index for v in group for f in v.link_faces)
    mesh.free()
    if len(groups) != 9 or sum(map(len, groups.values())) != len(obj.data.polygons):
        raise ValueError("Unexpected F-22 landing gear topology")

    parts = {name: extract(obj, name, faces) for name, faces in sorted(groups.items())}
    # The donor's nose tire sits 9.5 cm high. Lower the whole fork, not just
    # the wheel, and keep the lights attached to the corrected strut.
    drop = -2 - min(v.co.z for v in parts["NoseWheel"].data.vertices)
    for name in ("NoseGear", "NoseWheel"):
        parts[name].data.transform(Matrix.Translation((0, 0, drop)))
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(axis) + max(axis)) / 2 for axis in axes]
        else:
            part.location = HINGES[name]
        part.data.transform(Matrix.Translation(-part.location))
    lamp = bpy.context.scene.objects["NoseLamp"]
    lamp.parent = parts["NoseGear"]
    lamp.location = Vector((0, 0, drop)) - lamp.parent.location
    return [*parts.values(), lamp]


def split_cockpit(objects):
    # The surround is welded to the tub. Follow the shared glass boundary
    # and include the short rear cap, leaving the headrest and HUD fixed.
    glass = {tuple(round(t, 4) for t in v.co) for v in objects["RaptorCanopy"].data.vertices}
    cockpit = objects["Cockpit"]
    frame = set()
    for face in cockpit.data.polygons:
        points = [cockpit.data.vertices[i].co for i in face.vertices]
        if (any(tuple(round(t, 4) for t in p) in glass for p in points)
                or all(p.y < 4.23 and p.z > 1.07 for p in points)):
            frame.add(face.index)
    surround = extract(cockpit, "RaptorFrame", frame)
    deck = extract(cockpit, "RaptorDeck", set(range(len(cockpit.data.polygons))) - frame)
    bpy.ops.object.select_all(action='DESELECT')
    for piece in (deck, objects["Hud"], objects["WingLenses"]):
        piece.select_set(True)
    bpy.context.view_layer.objects.active = deck
    bpy.ops.object.join()
    return [surround, deck]


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original F-22 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the eight-part F-22 GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        # All maps use UV0. Extra donor UVs become Godot custom channels.
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["RaptorBody"], objects["RaptorCanopy"], objects["RaptorClosed"]]
    parts.extend(split_gear(objects["Open"]))
    parts.extend(split_cockpit(objects))
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 5.36, .88)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        crew = objects[name]
        crew.location += offset
        parts.append(crew)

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

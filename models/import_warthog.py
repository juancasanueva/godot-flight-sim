"""Rig bohmerang's A-10 Thunderbolt II GLB for Skyline Flight. See models/README.md."""
from collections import defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, islands

OUTPUT = MODELS / "local" / "warthog.glb"
# Rotate the artist's +X nose to Blender +Y (Godot -Z). The 17.53 m span,
# centered fuselage and -2 m tire floor also locate the pylons and hinges.
SCALE = .0994815339181
ALIGN = Matrix(((0, -SCALE, 0, 0), (SCALE, 0, 0, -.8149452696),
                (0, 0, SCALE, .18415068935), (0, 0, 0, 1)))
PARTS = {
    "airframe_0": "WarthogBody",
    "canopy_1": "Glass",
    "cockpit_2": "Cockpit",
    "hud_3": "Hud",
    "instrGlass_4": "Lenses",
    "landingOff_5": "WarthogClosed",
    "landingOn_6": "Open",
    "landingOnLight_7": "NoseLamp",
}
HINGES = {
    # The rig identifies the nose leg by x=0, not by the offset wheel.
    "NoseGear": (0, 5.04, .08), "NoseDoor": (.56, 5.65, .02),
    "PortGear": (-2.36, -.23, -.09), "PortDoor": (-2.65, -.71, -.10),
    "StarboardGear": (2.36, -.23, -.09), "StarboardDoor": (2.65, -.71, -.10),
}


def gear_part(x, y, z):
    if min(y) > 4:
        if min(z) < -1.95:
            return "NoseWheel"
        # Forward panel and hinges, plus the aft panel behind the oleo.
        if min(y) > 5.6 or (max(y) < 4.74 and min(z) < -1):
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95:
        return leg + "Wheel"
    if max(y) < -.65:
        return leg + "Door"
    return leg + "Gear"


def on_bow(p):
    # The inner front arch is welded to the windshield. Follow its rake
    # and the rising side rails, stopping before the fixed turtledeck.
    return p.y - .38 * p.z < 4.73 and p.y > 3.38 and p.z > 1.39 + .20 * (5.23 - p.y)


def classify(source, group, faces):
    x, y, z = zip(*(v.co for v in group))
    if source == "Open":
        yield gear_part(x, y, z), faces
    elif source == "Glass":
        yield "WarthogCanopy" if max(y) < 5.4 else "WarthogDeck", faces
    elif max(y) > 6 and min(y) < 3.4:
        frame = {f for f in faces if all(on_bow(v.co) for v in f.verts)}
        yield "WarthogFrame", frame
        yield "WarthogDeck", faces - frame
    else:
        mirrors = 5.23 < min(y) and max(y) < 5.4 and min(z) > 1.78
        strip = max(map(abs, x)) < .04 and min(z) > 1.74
        yield "WarthogFrame" if mirrors or strip else "WarthogDeck", faces


def split(obj):
    # As in the Su-15TM converter, bridge seams only for island discovery.
    # Split the untouched source faces so the donor's normals and UVs survive.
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
        raise ValueError(f"Unexpected A-10 topology in {obj.name}")
    for name, keep in sorted(groups.items()):
        data = obj.data.copy()
        mesh = bmesh.new()
        mesh.from_mesh(data)
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.index not in keep], context='FACES')
        mesh.to_mesh(data)
        mesh.free()
        part = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(part)
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in data.vertices))
            pivot = Vector([(min(axis) + max(axis)) / 2 for axis in axes])
            data.transform(Matrix.Translation(-pivot))
            pivot.z = -2 - min(v.co.z for v in data.vertices)
            part.location = pivot
        elif name in HINGES:
            part.location = HINGES[name]
            data.transform(Matrix.Translation(-part.location))
        yield part


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original A-10 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != {
            "A-10-" + key for key in PARTS}:
        raise ValueError("Expected the eight-part A-10 GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name.removeprefix("A-10-")]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        # All maps use UV0. Extra donor UVs become Godot custom channels.
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["WarthogBody"], objects["WarthogClosed"]]
    parts.extend(split(objects["Open"]))
    lamp = objects["NoseLamp"]
    lamp.parent = objects["NoseGear"]
    lamp.location = -lamp.parent.location
    parts.append(lamp)

    # Keep fixed glass, cockpit, HUD and lenses in one stationary node.
    deck = [objects["Hud"], objects["Lenses"]]
    for key in ("Cockpit", "Glass"):
        for part in split(objects[key]):
            if part.name.startswith("WarthogDeck"):
                deck.append(part)
            else:
                parts.append(part)
    bpy.ops.object.select_all(action='DESELECT')
    for piece in deck:
        piece.select_set(True)
    bpy.context.view_layer.objects.active = objects["WarthogDeck"]
    bpy.ops.object.join()
    parts.append(objects["WarthogDeck"])

    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 4.88, 1.55)) - objects["Pilot"].location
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

"""Rig Tim Samedov's Sukhoi Su-15TM GLB for Skyline Flight. See models/README.md."""
from collections import defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, islands

OUTPUT = MODELS / "local" / "flagon.glb"
# Ignore the Sketchfab presentation transforms. Undo Blender's glTF axis
# conversion, then turn the artist's -Y nose to +Y, scaling to a 9.34 m span.
RAW = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
ALIGN = Matrix(((-3.825, 0, 0, 0), (0, -3.825, 0, 0),
                (0, 0, 3.825, -.294), (0, 0, 0, 1)))
HINGES = {
    "NoseGear": (0, 4.33, -.48), "NoseDoor": (0, 5.2, -.45),
    "PortGear": (-2.26, -1.75, -.44), "PortDoor": (-2.34, -1.75, -.45),
    "StarboardGear": (2.28, -1.75, -.44), "StarboardDoor": (2.36, -1.75, -.45),
}


def classify(material, group):
    x, y, z = zip(*(v.co for v in group))
    center = (min(x) + max(x)) / 2
    if material == "upk":
        return "FlagonGunPods"
    if material in ("roket", "Material #7281 Slot #10"):
        return "FlagonMissiles"
    if material == "plastik" and max(z) < 0:
        # Pod fairings and missile exhaust rings share a cockpit material.
        return "FlagonGunPods" if abs(center) < .3 else "FlagonMissiles"
    if material in ("nab", "body"):
        if -1.56 < min(y) and max(y) < -1 and min(z) < -.02 and abs(center) < .1:
            if min(z) < -.42:
                return "NoseWheel"
            return "NoseDoor" if abs(center) > .05 else "NoseGear"
        if .37 < min(y) and max(y) < .66 and .55 < abs(center) < .65 and min(z) < -.03:
            leg = "Port" if center > 0 else "Starboard"
            if min(z) < -.42:
                return leg + "Wheel"
            return leg + ("Door" if min(map(abs, x)) > .603 else "Gear")
        if min(z) > .297 and min(y) > -1.22 and max(y) < -1 and abs(center) > .08:
            return "FlagonFrame"
        if min(z) > .31 and -1.282 < min(y) < max(y) < -1.244 and len(group) == 12:
            return "FlagonFrame"
        return "FlagonBody"
    if material == "green" and min(y) < -1.85:
        return "FlagonRadome"
    if material in ("glass", "plastik") and min(y) > -1.28 and max(y) < -1 and max(z) > .4:
        return "FlagonCanopy" if material == "glass" else "FlagonFrame"
    return "FlagonDeck"


def split(obj, material):
    # Bridge normal and UV seams on a scratch copy to find whole parts.
    # Split the unmodified original by face, keeping its corner data intact.
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    seams = bmesh.ops.find_doubles(mesh, verts=list(mesh.verts), dist=.000001)
    for vertex, target in seams["targetmap"].items():
        if not mesh.edges.get((vertex, target)):
            mesh.edges.new((vertex, target))
    groups = defaultdict(set)
    for group in islands(mesh):
        name = classify(material, group)
        frame = (material in ("nab", "int_cab") and min(v.co.z for v in group) > .25
                 and min(v.co.y for v in group) < -1.28 and max(v.co.y for v in group) > -.9)
        for face in {f for v in group for f in v.link_faces}:
            part = name
            # The canopy bow and sill are welded to the fixed windscreen
            # and spine. Follow the sloping front seam and aft hoop.
            if frame and all(-1.288 + 3.8 * v.co.x ** 2 <= v.co.y <= -1.003
                             and v.co.z > .271 for v in face.verts):
                part = "FlagonFrame"
            groups[part].add(face.index)
    mesh.free()
    if sum(map(len, groups.values())) != len(obj.data.polygons):
        raise ValueError(f"Unexpected topology in {material}")
    for name, keep in sorted(groups.items()):
        data = obj.data.copy()
        mesh = bmesh.new()
        mesh.from_mesh(data)
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.index not in keep], context='FACES')
        mesh.to_mesh(data)
        mesh.free()
        part = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(part)
        yield name, part


def closed_covers():
    # The donor has only the open pose. Trace the underside rims in artist
    # coordinates to cover the recessed wells when the gear retracts.
    nose = [(0, -1.5495, -.0547), (.0674, -1.5482, -.0329),
            (.0674, -1.1933, -.0531), (.0504, -1.1933, -.0531),
            (.0504, -1.0957, -.0586), (0, -1.0963, -.07)]
    main = [(.3634, .2229, -.0506), (.4938, .2752, -.0536),
            (.6049, .4171, -.0555), (.6342, .433, -.0564),
            (.6464, .4865, -.0595), (.4512, .4807, -.0653),
            (.45, .4308, -.0624), (.4914, .4235, -.062),
            (.4609, .3724, -.0591), (.4353, .3737, -.0592)]
    vertices, faces = [], []
    for side in (-1, 1):
        for rim in (nose, main):
            start = len(vertices)
            vertices.extend((side * x, y, z) for x, y, z in rim)
            face = list(range(start, len(vertices)))
            faces.append(face if side < 0 else face[::-1])
    data = bpy.data.meshes.new("Covers")
    data.from_pydata(vertices, [], faces)
    metal = bpy.data.materials.new("Underside")
    metal.diffuse_color = (.35, .37, .39, 1)
    metal.metallic = .65
    data.materials.append(metal)
    covers = bpy.data.objects.new("FlagonClosed", data)
    bpy.context.scene.collection.objects.link(covers)
    return covers


def assemble(name, pieces):
    bpy.ops.object.select_all(action='DESELECT')
    for piece in pieces:
        piece.select_set(True)
    part = pieces[0]
    bpy.context.view_layer.objects.active = part
    if len(pieces) > 1:
        bpy.ops.object.join()
    part.name = name
    part.data.name = name
    part.data.transform(ALIGN)
    pivot = Vector(HINGES.get(name, (0, 0, 0)))
    if name.endswith("Wheel"):
        x, y, z = zip(*(v.co for v in part.data.vertices))
        pivot = Vector([(min(axis) + max(axis)) / 2 for axis in (x, y, z)])
        if name == "NoseWheel":
            pivot.x = 0
        part.data.transform(Matrix.Translation(-pivot))
        pivot.z += -2 - min(z)
    else:
        part.data.transform(Matrix.Translation(-pivot))
    part.location = pivot
    return part


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original Su-15TM GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != 18 or not all(obj.name.startswith("si15tm_") for obj in meshes):
        raise ValueError("Expected the Sukhoi Su-15TM GLB described in models/README.md")
    groups = defaultdict(list)
    for obj in meshes:
        obj.data.transform(RAW)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])
        material = obj.name.removeprefix("si15tm_").removesuffix("_0")
        for name, part in split(obj, material):
            groups[name].append(part)
    groups["FlagonClosed"].append(closed_covers())
    parts = [assemble(name, pieces) for name, pieces in groups.items()]
    for name, expected in (("FlagonMissiles", 508), ("FlagonGunPods", 1228)):
        if len(objects[name].data.polygons) != expected:
            raise ValueError(f"Unexpected geometry for {name}")

    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 4.28, .66)) - objects["Pilot"].location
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

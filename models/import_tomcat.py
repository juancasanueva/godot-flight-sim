"""Install the local Grumman F-14 GLB as a rigged, optional hangar aircraft."""
from collections import defaultdict
from math import pi
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent
# The OBJ conversion is already in metres, nose along -X. Turn toward
# Blender +Y (Godot -Z) and centre the -11.94 ... +7.51 m silhouette.
ALIGN = Matrix.Translation((0, -2.215, -2)) @ Matrix.Rotation(-pi / 2, 4, 'Z')
BODY = "TomcatBody"
DECK = "TomcatDeck"


def assembly(index, center):
    """Classify connected pieces in source coordinates, before alignment."""
    x, y, z = center
    side = "Port" if y < 0 else "Starboard"
    if index == 9:
        return "BodyArt" if abs(y) < 1 else "WingArt"
    if index in (53, 54):
        return "RailArt"
    if index == 48 and 1 < abs(y) < 2 and z < 1.33:
        return "Tanks"
    if index == 56:
        if abs(y) > 3 and z < 1.7:
            return "WingArt"
        if x < -4 and z > 2.7:
            return "TomcatCanopy"
        return "TomcatLights"
    if index == 3:
        return "TomcatCanopy"
    if index == 44 and x < -6 and z < 1.7:
        return "NoseDoor"
    if index == 43 and abs(y) < 2.8 and -.99 < x < .81 and z < 2.37:
        return side + "Door"
    if index == 58:
        return "NoseWheel" if z < .61 and abs(y) > .13 else "NoseGear"
    if index in (61, 62):
        return side + ("Wheel" if abs(y) > 2.26 else "Gear")
    if index in (55, 59, 60, 63, 64):
        if z > 2.5:
            return DECK
        return ("Nose" if x < -4 else side) + "Gear"
    if index in (65, 66) and -6.9 < x < -5.6 and z < 1.78:
        return "NoseGear"
    if 41 <= index <= 52:
        return BODY
    return DECK


def split(obj, index):
    obj.data.transform(obj.matrix_world)
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    if index not in (9, 43, 44, 48, 55, 56, 58, 59, 60, 61, 62, 63, 64, 65, 66):
        yield assembly(index, obj.data.vertices[0].co), obj
        return

    # Weld only in a lookup mesh: material batches contain disconnected
    # islands with split normals and UV seams that the export must retain.
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    original = mesh.verts.layers.int.new("source_index")
    for v in mesh.verts:
        v[original] = v.index
    weld = bmesh.ops.find_doubles(mesh, verts=list(mesh.verts), dist=.0002)["targetmap"]
    neighbors = defaultdict(list)
    for a, b in weld.items():
        neighbors[a].append(b)
        neighbors[b].append(a)
    labels = {}
    for vertex in mesh.verts:
        if vertex.tag:
            continue
        queue = [vertex]
        vertex.tag = True
        for v in queue:
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if not other.tag:
                    other.tag = True
                    queue.append(other)
            for other in neighbors[v]:
                if not other.tag:
                    other.tag = True
                    queue.append(other)
        center = [(min(axis) + max(axis)) / 2 for axis in zip(*(v.co for v in queue))]
        name = assembly(index, center)
        for v in queue:
            labels[v[original]] = name
    mesh.free()
    names = [labels[p.vertices[0]] for p in obj.data.polygons]
    for name in sorted(set(names)):
        part = obj.copy()
        part.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(part)
        mesh = bmesh.new()
        mesh.from_mesh(part.data)
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if names[f.index] != name], context='FACES')
        mesh.to_mesh(part.data)
        mesh.free()
        yield name, part


def combine(name, group):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in group:
        obj.select_set(True)
    part = group[0]
    bpy.context.view_layer.objects.active = part
    if len(group) > 1:
        bpy.ops.object.join()
    part.name = name
    part.data.transform(ALIGN)
    return part


def pivot(part, point, drop=0):
    part.data.transform(Matrix.Translation(-point))
    part.location = point
    part.location.z -= drop


def convert(source):
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Run in a fresh background session")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    if sum(o.type == "MESH" for o in objects) != 65 or not any(
            o.name.startswith("Grumman F-14 Tomcat Fighter Jet.obj") for o in objects):
        raise ValueError("Expected the 65-part Tomcat GLB documented in models/README.md")
    groups = defaultdict(list)
    for index in range(2, 67):
        for name, part in split(objects[f"Object_{index}"], index):
            groups[name].append(part)
    parts = {name: combine(name, items) for name, items in groups.items()}
    bpy.context.view_layer.update()
    for leg, side in (("Nose", 0), ("Port", -1), ("Starboard", 1)):
        wheel = parts[leg + "Wheel"]
        low, high = (Vector(wheel.bound_box[i]) for i in (0, 6))
        drop = low.z + 2
        pivot(wheel, (low + high) / 2, drop)
        hinge = (.45, side * 2.15, 2.05) if side else (-7, 0, 1.77)
        door = (-.13, side * 2.73, 2.34) if side else (-7.7, -.34, 1.55)
        pivot(parts[leg + "Gear"], ALIGN @ Vector(hinge), drop)
        pivot(parts[leg + "Door"], ALIGN @ Vector(door))

    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    for name in ("Pilot", "Helmet"):
        front = objects[name]
        rear = front.copy()
        rear.name = "Rear" + name
        bpy.context.scene.collection.objects.link(rear)
        front.location += Vector((0, 1.20, .43))
        rear.location += Vector((0, -.45, .49))
        parts[name], parts[rear.name] = front, rear
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts.values():
        part.select_set(True)
    output = MODELS / "local" / "tomcat.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_lights=False, export_cameras=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

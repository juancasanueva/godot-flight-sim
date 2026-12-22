"""Install the McDonnell Douglas Eagle GLB as Skyline Flight's local F-15E."""
from collections import defaultdict
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent
SCALE = 19.4 / 18.72
# The source is already nose-forward. Centre its 18.72-unit silhouette
# and seat the extended landing gear on the hangar floor.
ALIGN = Matrix.Translation((0, -1.95 * SCALE, -2)) @ Matrix.Scale(SCALE, 4)
BODY = "StrikeBody"
DECK = "StrikeDeck"


def batch(index, point):
    """Split the source's material batches into rigid visual assemblies."""
    x, y, z = point
    label = "Nose" if y > 3 else ("Port" if x < 0 else "Starboard")
    if index in (72, 73):
        return label + "Wheel"
    if index in (10, 18, 21, 24) or (index == 31 and z < 1.4):
        return label + "Gear"
    if index == 44:
        return "TankCenter"
    if index == 45:
        if abs(x) < 1.5:
            return label + "Gear"
        return "TankLeft" if x < 0 else "TankRight"
    if index == 69:
        # This material spans two separate layers of the source artwork.
        return "WingArt" if z > 1.95 else "BodyArt"
    if index == 70:
        return "PodArt"
    if index == 20 or (index == 36 and y < .51 and z < 1.56):
        return label + "Door"
    if index == 34 or (index == 17 and y > 4.5 and z < 1.78) or (index == 19 and y > 5.9 and z < 1.81):
        return "NoseDoor"
    if index == 61:
        if z < 2:
            return "NoseGear" if abs(x) < .3 else None
        return "StrikeCanopy"
    if index in (0, 1, 5, 6, 11, 12, 71) or 37 <= index <= 42 or 46 <= index <= 63 or 66 <= index <= 68:
        return DECK
    if index in (8, 9, 64, 65):
        return "StrikeDetails"
    return BODY


def split(obj, index):
    # Keep UV seams and custom normals by deleting unrelated faces from
    # copies only when a source material spans more than one assembly.
    obj.data.transform(obj.matrix_world)
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    if index not in (17, 19, 20, 31, 36, 45, 61, 69, 72, 73):
        yield batch(index, obj.data.vertices[0].co), obj
        return
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    labels = [batch(index, f.calc_center_median()) for f in mesh.faces]
    mesh.free()
    for name in sorted(set(labels) - {None}):
        part = obj.copy()
        part.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(part)
        mesh = bmesh.new()
        mesh.from_mesh(part.data)
        remove = [f for f in mesh.faces if labels[f.index] != name]
        bmesh.ops.delete(mesh, geom=remove, context='FACES')
        mesh.to_mesh(part.data)
        mesh.free()
        yield name, part


def combine(name, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    part = objects[0]
    bpy.context.view_layer.objects.active = part
    if len(objects) > 1:
        bpy.ops.object.join()
    part.name = name
    part.data.transform(ALIGN)
    return part


def place_gear(parts, label, hinge, door):
    wheel = parts[label + "Wheel"]
    low, high = (Vector(wheel.bound_box[i]) for i in (0, 6))
    # The source rests slightly tilted. Centre the rolling axis on each
    # tire and compensate for the different contact heights.
    axle = (low + high) / 2
    drop = low.z + 2
    for suffix, origin in [("Wheel", axle), ("Gear", ALIGN @ Vector(hinge)),
                           ("Door", ALIGN @ Vector(door))]:
        part = parts[label + suffix]
        part.data.transform(Matrix.Translation(-origin))
        part.location = origin
        if suffix != "Door":
            part.location.z -= drop


def convert(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    if sum(o.type == "MESH" for o in objects) != 74 or not any(
            o.name.startswith("McDonnell Douglas F-15 Eagle Fighter Jet.obj") for o in objects):
        raise ValueError("Expected the 74-part McDonnell Douglas Eagle GLB in models/README.md")
    groups = defaultdict(list)
    for i in range(74):
        if i == 7:
            continue  # Stray reference triangle.
        for name, part in split(objects[f"Object_{i + 2}"], i):
            if name:
                groups[name].append(part)
    parts = {name: combine(name, group) for name, group in groups.items()}
    bpy.context.view_layer.update()
    place_gear(parts, "Nose", (0, 5.2, 1.76), (-.24, 5.25, 1.78))
    for label, side in (("Port", -1), ("Starboard", 1)):
        place_gear(parts, label, (1.2 * side, -.31, 1.65), (.7 * side, 0, 1.55))

    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    for name in ("Pilot", "Helmet"):
        front = objects[name]
        rear = front.copy()
        rear.name = "Rear" + name
        bpy.context.scene.collection.objects.link(rear)
        front.location += Vector((0, 1.05, .83))
        rear.location += Vector((0, -.46, .83))
        parts[name], parts[rear.name] = front, rear
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts.values():
        part.select_set(True)
    output = MODELS / "local" / "strike.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

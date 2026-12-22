"""Convert the static Eagle II artwork to Skyline Flight's local presentation rig."""
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent
# The source is already in game metres. Reverse its heading, centre the
# nose and tail, and lower the belly onto the game's landing assemblies.
ALIGN = Matrix(((-1, 0, 0, 0), (0, -1, 0, -.96),
                (0, 0, 1, -.35), (0, 0, 0, 1)))


def shell(name, indices):
    """Collapse the artist's material batches without flattening the UV maps."""
    bpy.ops.object.select_all(action='DESELECT')
    parts = [bpy.data.objects[f"Object_{i + 2}"] for i in indices]
    for part in parts:
        transform = ALIGN @ part.matrix_world
        part.parent = None
        part.data.transform(transform)
        part.matrix_world = Matrix.Identity(4)
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


def rig():
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    objects = bpy.context.scene.objects
    for name in ("Pilot", "Helmet"):
        front = objects[name]
        rear = front.copy()
        rear.name = "Rear" + name
        bpy.context.scene.collection.objects.link(rear)
        front.location += Vector((0, 1.17, .54))
        rear.location += Vector((0, -.40, .54))
        yield front
        yield rear
    for label, side in (("Nose", 0), ("Port", -1), ("Starboard", 1)):
        for suffix in ("Gear", "Wheel", "Door"):
            part = objects[label + suffix]
            if side:
                part.location += Vector((side * .67, -.15, 0))
            else:
                part.location.y += 1.36
                # Stretch only the upper strut; retain the axle, tire and
                # hinge origins used by the game's folding animation.
                if suffix == "Gear":
                    for v in part.data.vertices:
                        v.co.z += .72 * max(0, min(1, (v.co.z + .55) / .55))
                    part.data.transform(Matrix.Translation((0, 0, -.72)))
                    part.location.z += .72
                elif suffix == "Door":
                    part.location.z += .68
            yield part


def convert(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    if sum(o.type == "MESH" for o in objects) != 68 or "Object_69" not in objects \
            or not any(o.name.startswith("F-15EX.obj") for o in objects):
        raise ValueError("Expected the 68-part Eagle II GLB described in models/README.md")
    # Keep the clean exterior, glass, cockpit and lights. The studio and
    # flight scenes supply their own animated crew and landing gear.
    parts = [shell("EagleBody", range(21, 61)), shell("EagleCanopy", [8]),
             shell("EagleDeck", [19, 20, 61, 62, 63, 64]),
             shell("EagleDetails", [0, 1, 4, 5, 7])]
    parts.extend(rig())
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    output = MODELS / "local" / "eagle.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

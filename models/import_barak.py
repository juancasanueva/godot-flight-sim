"""Fit the original F-16C Barak II and its stores to Skyline Flight's local rig."""
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent
OUTPUT = MODELS / "local" / "barak.glb"
# Donor metres, nose -Y. Turn to Blender +Y (Godot -Z) and seat the belly
# on the bundled F-16 landing gear, without changing any station spacing.
ALIGN = Matrix.Translation((0, -.43, -.10)) @ Matrix.Rotation(pi, 4, 'Z')
GROUPS = {
    "BarakBody": range(13, 38),
    "BarakCanopy": [5],
    "BarakDeck": [39],
    "BarakGlass": [10],  # Fixed rear pane and lamp lenses share one material.
    "BarakTip": [8, 9, 43],
    "BarakOuter": [49, 50, 51, 52, 42],
    "BarakTanks": [11, 12, 44],
    "BarakCenter": [2, 3],
    "BarakDetails": [4, 6, 7, 38, 40, 41, 45, 46, 47, 48],
}


def assembly(name, indices):
    """Keep the original material slots and bake one common aircraft origin."""
    bpy.ops.object.select_all(action='DESELECT')
    parts = [bpy.context.scene.objects[f"Object_{i}"] for i in indices]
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
    # This donor has a seat but no crew or deployed landing assemblies.
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    objects = bpy.context.scene.objects
    for name in ("Pilot", "Helmet"):
        crew = objects[name]
        # Clear the sloping seat back and keep the original neck pivot.
        crew.location += Vector((0, .07, -.04))
        yield crew
    for leg in ("Nose", "Port", "Starboard"):
        for suffix in ("Gear", "Wheel", "Door"):
            yield objects[leg + suffix]


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original Barak II, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    if ({obj.name for obj in objects if obj.type == 'MESH'} !=
            {f"Object_{i}" for i in range(2, 53)}
            or not any(obj.name.startswith("F-16C Barak II.obj") for obj in objects)):
        raise ValueError("Expected the 51-part F-16C Barak II GLB described in models/README.md")

    parts = [assembly(name, indices) for name, indices in GROUPS.items()]
    parts.extend(rig())
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    OUTPUT.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

"""Extract the original Eagle II wing hardware, excluding tanks and weapons."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_eagle import MODELS, shell


def convert(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    # shell takes zero-based mesh indices, not the Object_N suffixes.
    # Each wing shares a saddle (68/69) between two side rails (11–14).
    parts = {68: 6707, 69: 6707, 11: 7444, 12: 7444, 13: 7444, 14: 7444}
    if not any(o.name.startswith("F-15EX.obj") for o in objects):
        raise ValueError("Expected the Eagle II GLB described in models/README.md")
    for number, triangles in parts.items():
        obj = objects.get(f"Object_{number}")
        if not obj or obj.type != 'MESH' or len(obj.data.polygons) != triangles:
            raise ValueError(f"Unexpected Eagle II mount: Object_{number}")
    hardware = shell("EaglePylons", [number - 2 for number in parts])
    bpy.ops.object.select_all(action='DESELECT')
    hardware.select_set(True)
    output = MODELS / "local" / "eagle_pylons.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

"""Export the two intake pods without replacing the Falcon or its wing hardware."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_blk52_pylons import assembly


def convert(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    port = assembly("ASQ213", [
        (469, "us_an_asq213_pod#", 5550),
        (470, "us_an_asq213_pod#", 3851),
    ], Vector((-.60, 2.25, -.75)))
    starboard = assembly("Sniper", [
        (476, "vehicle#pylon_lantirn", 996),
        (478, "vehicle#optic3_turret", 2700),
        (479, "vehicle#optic3_turret", 4),
        (480, "vehicle#optic3_turret", 37),
        (482, "vehicle#an_aaq_33_sniper_atp", 11089),
        (483, "vehicle#an_aaq_33_sniper_atp", 10),
    ], Vector((.58, 2.11, -.74)))
    bpy.ops.object.select_all(action='DESELECT')
    for pod in (port, starboard):
        # The local intake sits slightly higher relative to the wing than the donor's.
        pod.location.z += .04
        pod.select_set(True)
    output = Path(__file__).resolve().parent / "local" / "falcon_blk52_pods.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

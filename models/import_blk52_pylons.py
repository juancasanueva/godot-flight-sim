"""Fit the F-16C Block 52 underwing pylons, rails and tanks to the local Falcon."""
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


# Align the leading edges and wing undersides once for all six pylons.
# The donor nose is -Y, the local Falcon nose is +Y.
ALIGN = Matrix.Translation((0, -.45, -.062)) @ Matrix.Diagonal((-1, -1, 1, 1))


def assembly(name, parts, pivot):
    align = Matrix.Translation(-pivot) @ ALIGN
    bpy.ops.object.select_all(action='DESELECT')
    for number, parent_prefix, triangles in parts:
        part = bpy.context.scene.objects.get(f"Object_{number}")
        if (not part or part.type != 'MESH' or not part.parent
                or not part.parent.name.startswith(parent_prefix)
                or len(part.data.polygons) != triangles):
            raise ValueError(f"Unexpected Block 52 geometry for {name}: Object_{number}")
        transform = align @ part.matrix_world
        part.parent = None
        part.data = part.data.copy()
        part.data.transform(transform)
        part.matrix_world = Matrix.Identity(4)
        part.select_set(True)
    bpy.context.view_layer.objects.active = part
    if len(parts) > 1:
        bpy.ops.object.join()
    part.name = name
    part.location = pivot
    return part


def convert(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    mounts = []
    for side, label, outer, middle, saddle, tank in [
            (-1, "Port", 435, 457, 449, 451), (1, "Starboard", 433, 455, 447, 453)]:
        mounts.append(assembly(
            "Outer" + label,
            [(outer, "vehicle#pylon", 590), (outer + 4, "vehicle#launcher_aim9", 2517)],
            Vector((side * 4.056, -2.101925, -.4107))))
        mounts.append(assembly(
            "Middle" + label,
            [(middle, "vehicle#pylon", 4558), (middle + 10, "us_lau118_launcher#", 5679)],
            Vector((side * 3.094, -1.572, -.6786))))
        # A shared pivot lets either the tank or another store use this saddle.
        pivot = Vector((side * 1.845, -1.043, -.429))
        mounts.append(assembly("Inner" + label, [(saddle, "vehicle#us_370gal_drop_tank_pylon", 3709)], pivot))
        mounts.append(assembly("Tank" + label, [(tank, "us_370gal_drop_tank#", 12865)], pivot))
    bpy.ops.object.select_all(action='DESELECT')
    for mount in mounts:
        mount.select_set(True)
    output = Path(__file__).resolve().parent / "local" / "falcon_blk52_pylons.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

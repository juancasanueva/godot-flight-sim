"""Extract the four original underwing mounts without rewriting F-16.blend or falcon.glb."""
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import ALIGN, MODELS, islands


def pylon(source, name, pivot):
    mesh = bmesh.new()
    mesh.from_mesh(source.data)
    mesh.transform(ALIGN @ source.matrix_world)
    parts = [group for group in islands(mesh) if abs(group[0].co.x - pivot.x) < .15]
    # Two guide strips, two fittings, the saddle and the launcher.
    if sorted(map(len, parts)) != [8, 8, 10, 10, 40, 46]:
        raise ValueError(f"Unexpected F-16 rail assembly: {name}")
    keep = {v for group in parts for v in group}
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v not in keep], context='VERTS')
    mesh.transform(Matrix.Translation(-pivot))
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pivot
    obj.select_set(True)


if __name__ == "__main__":
    bpy.ops.object.select_all(action='DESELECT')
    rails = bpy.context.scene.objects["F-16-rails"]
    for side, label in [(-1, "Port"), (1, "Starboard")]:
        # Midpoint of the two lower guide strips in aligned Blender coordinates.
        pylon(rails, "Mid" + label, Vector((side * 3.9833, -1.706925, -.43034)))
        pylon(rails, "Inner" + label, Vector((side * 3.0380, -1.0952, -.43734)))
    output = MODELS / "local" / "falcon_pylons.glb"
    output.parent.mkdir(exist_ok=True)
    # Keep UVs and tangents; the installed Falcon already provides the paint maps.
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True, export_materials='NONE')

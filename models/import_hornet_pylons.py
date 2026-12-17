"""Extract the single-store mounts from F-18.blend without replacing hornet.glb."""
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, islands
from import_hornet import ALIGN


def pylon(source, station, side, contact):
    mesh = bmesh.new()
    mesh.from_mesh(source.data)
    mesh.transform(ALIGN @ source.matrix_world)
    # The source has both middle saddles but only a port inner saddle.
    mirror = station == "Inner" and side == 1
    keep = set()
    for group in islands(mesh):
        # One saddle, two contact pads and six fittings. Exclude the twin
        # launcher beneath the middle saddle and the unused outboard rails.
        if len(group) not in (176, 52, 24):
            continue
        x = group[0].co.x * (-1 if mirror else 1)
        if abs(x - side * contact.x) < .35:
            keep.update(group)
    if len(keep) != 424:
        raise ValueError(f"Unexpected {station} pylon geometry: {len(keep)} vertices")
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v not in keep], context='VERTS')
    if mirror:
        mesh.transform(Matrix.Diagonal((-1, 1, 1, 1)))
        bmesh.ops.reverse_faces(mesh, faces=list(mesh.faces))
    pivot = Vector((side * contact.x, contact.y, contact.z))
    mesh.transform(Matrix.Translation(-pivot))
    name = station + ("Port" if side < 0 else "Starboard")
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    # Preserve the source UVs. Godot reuses the installed Hornet's paint maps.
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pivot
    obj.select_set(True)


if __name__ == "__main__":
    bpy.ops.object.select_all(action='DESELECT')
    rails = bpy.context.scene.objects["F18-rails"]
    for side in (-1, 1):
        # Midpoints of the contact pads in aligned Blender coordinates.
        pylon(rails, "Mid", side, Vector((3.4747, -.9491, -.0991)))
        pylon(rails, "Inner", side, Vector((2.296, -.738, -.059)))
    output = MODELS / "local" / "hornet_pylons.glb"
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_animations=False, export_tangents=True, export_materials='NONE')

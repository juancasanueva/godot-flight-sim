"""Export independently animated meshes while retaining the whole-model UVs."""
import bpy
from mathutils import Vector


def _part(name, ids, pivot, uv, verts, faces, paint, palette):
    bpy.ops.object.select_all(action='DESELECT')
    mesh = bpy.data.meshes.new(name)
    indices = {index:i for i,index in enumerate(ids)}
    selected = [(tuple(indices[i] for i in face), finish)
                for face,finish in zip(faces,paint) if face[0] in indices]
    points = [Vector(verts[i])-Vector(pivot) for i in ids]
    mesh.from_pydata([(x, -y, z) for x,y,z in points], [], [face for face,_ in selected])
    for mat in palette:
        mesh.materials.append(mat)
    for face, (_, (color, smooth)) in zip(mesh.polygons, selected):
        face.material_index = color
        face.use_smooth = smooth
    assert not mesh.validate(), 'Invalid geometry'
    obj = bpy.data.objects.new(name, mesh)
    obj.location = pivot[0], -pivot[1], pivot[2]
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    layer = mesh.uv_layers.new(name='Paint')
    for face in mesh.polygons:
        for i in face.loop_indices:
            u,v = uv(ids[mesh.loops[i].vertex_index],face.normal,face.center.y)
            layer.data[i].uv = (u/2048,v/2048)
    mesh.calc_loop_triangles()
    print(name, len(mesh.loop_triangles), "triangles; bounds", obj.bound_box[0][:], obj.bound_box[6][:])
    return obj


def export_jet(verts, faces, paint, palette, uv, moving):
    name = "jet"
    animated = {i for _, ids, _ in moving for i in ids}
    fixed = [i for i in range(len(verts)) if i not in animated]
    objects = [_part(name, fixed, (0,0,0), uv, verts, faces, paint, palette)]
    for label, ids, pivot in moving:
        objects.append(_part(label, ids, pivot, uv, verts, faces, paint, palette))
    for obj in objects:
        obj.select_set(True)
    result = bpy.ops.export_scene.gltf(filepath='models/'+name+'.glb', export_format='GLB',
                                       use_selection=True, export_yup=True)
    assert 'FINISHED' in result
    for batch in (verts, faces, paint, palette):
        batch.clear()

"""From collected shapes to one GLB for a family of vehicles of the invader.

Every triangle knows its piece of the sheet by a key; copies (twins) share it, and the first copy that
survives owns the texels. Faces that nobody can see from outside go before the sheet is packed.
"""
import json
from math import pi, sqrt, tau

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

GAP = 30. # Metres between two models while they are measured.


# Where a triangle is looked at: its middle, then its corners and edges, which may stand out alone.
SAMPLES = [(1/3, 1/3, 1/3), *((a, b, 1-a-b) for a, b in ((.8, .1), (.1, .8), (.1, .1), (.96, .02), (.02, .96),
        (.02, .02), (.49, .49), (.02, .49), (.49, .02),
                                                       (.75, .235), (.235, .75), (.015, .75), (.015, .25), (.75,
                                                               .015), (.25, .015)))]


def rays(count=40):
    """Even directions, the most open ones first; then a ring of low ones, for what shows from under a deck."""
    out = []
    for i in range(count):
        z = 1-2*(i+.5)/count
        r, a = sqrt(1-z*z), pi*(3-sqrt(5))*i
        out.append(Vector((r*np.cos(a), r*np.sin(a), z)))
    low = [Vector((np.cos(a)*c, np.sin(a)*c, z)) for z, c in ((.05, .999), (.14, .990))
            for a in np.arange(20)*tau/20+z*3]
    return sorted(out, key=lambda d: -d.z)+low


def spots(a, b, c):
    """Places on a triangle and how many of the directions to try; on a large one also close to its edges, where a rim
    may show beside something that covers it."""
    for w in SAMPLES:
        yield a*w[0]+b*w[1]+c*w[2], 1
    middle = (a+b+c)/3
    for p, q in ((a, b), (b, c), (c, a)):
        count = int((q-p).length/.14)
        for i in range(count if count > 2 else 0):
            at = p.lerp(q, (i+.5)/count)
            yield at+(middle-at).normalized()*.008, 6


def cull(node, hollow):
    """Which triangles light can leave to the sky from. hollow: rooms with small openings need more tries."""
    directions = rays(220 if hollow else 96)
    verts, tris = node['v'], node['tri']
    size = 60
    floor = [Vector((-size, -size, -.03)), Vector((size, -size, -.03)), Vector((size, size, -.03)),
            Vector((-size, size, -.03))]
    base = len(verts)
    tree = BVHTree.FromPolygons(verts+floor, tris+[(base, base+1, base+2), (base, base+2, base+3)], epsilon=0.)
    keep = []
    for (a, b, c), flip in zip(tris, node['flip']):
        a, b, c = verts[a], verts[b], verts[c]
        n = (b-a).cross(c-a)*(-1 if flip else 1)
        if n.length < 1e-7:
            keep.append(False)
            continue
        n.normalize()
        seen = False
        way = [d for d in directions if d.dot(n) > .08]
        for p, step in spots(a, b, c):
            p = p+n*.004
            for d in way[::step]:
                _, _, hit, far = tree.ray_cast(p, d)
                if hit is None or hit >= len(tris) and far > 8: # Far out on the ground: a low camera looks in.
                    seen = True
                    break
            if seen:
                break
        keep.append(seen)
    return keep


def assemble(v, family, out, work, side):
    """Objects in the scene, the packed sheet, what the bake needs, and the file."""
    bpy.context.preferences.edit.use_global_undo = False
    names = v.order[1:]
    owner = {}
    for name in names:
        node = v.nodes[name]
        keep = cull(node, (v.nodes[node['parent']] if node['parent'] else node)['wreck'])
        for k in ('tri', 'key', 'flip'):
            node[k] = [x for x, ok in zip(node[k], keep) if ok]
        node['lost'] = len(keep)-len(node['tri'])
        for i, key in enumerate(node['key']):
            owner.setdefault(key, (name, i))
    place, density = pack(v, sorted(owner), side)
    mat = bpy.data.materials.new(family)
    objects = {}
    for name in names:
        node = v.nodes[name]
        root = v.nodes[node['parent']] if node['parent'] else node
        shift = root['shift']
        used, back = np.unique(np.array(node['tri']), return_inverse=True)
        co = np.array([node['v'][i] for i in used], np.float64)-np.array(shift)
        tri = back.reshape(-1, 3)
        flip = np.array(node['flip'])
        order = np.where(flip[:, None], [[0, 2, 1]], [[0, 1, 2]])
        tri = np.take_along_axis(tri, order, 1)
        uv = np.take_along_axis(place[np.array(node['key'])], order[..., None], 1)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(co.tolist(), [], tri.tolist())
        mesh.uv_layers.new(name='Sheet').data.foreach_set('uv', uv.astype(np.float32).ravel())
        mesh.materials.append(mat)
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=.30 if root['wreck'] else .62) # Dents end in creases.
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new('Even', 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
        mod.mode = 'FACE_AREA_WITH_ANGLE'
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        bpy.data.meshes.remove(mesh)
        ob.data.name = name
        assert len(ob.data.polygons) == len(tri), name
        node.update(tris=tri, uv=uv, order=order, co=co)
        objects[name] = ob
    target(v, names, objects, owner, density, work, family)
    for name in names:
        node, ob = v.nodes[name], objects[name]
        if node['parent']:
            pivot = Vector(node['at'])-Vector(v.nodes[node['parent']]['shift'])
            ob.data.transform(Matrix.Translation(-pivot))
            ob.parent = objects[node['parent']]
            ob.location = pivot
        low, high = node['co'].min(0), node['co'].max(0)
        print('# %-24s %6d triangles, %5d hidden ones gone, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
            name, len(node['tri']), node['lost'], *(c for k in range(3) for c in (low[k], high[k]))))
    for ob in bpy.context.scene.objects:
        ob.select_set(not ob.name.startswith('_'))
    bpy.ops.export_scene.gltf(filepath=str(out/f'{family}.glb'), export_format='GLB', export_yup=True, use_selection=True,
                              export_tangents=True, export_image_format='NONE', export_animations=False, export_extras=False)


def pieces(flat, isle):
    """Islands as they are left: faces that hang together by an edge. What only touches at a corner is apart."""
    spots = np.round(flat*5e3).astype(np.int64).tolist()
    head, edges = list(range(len(isle))), {}
    def top(i):
        while head[i] != i:
            head[i] = head[head[i]]
            i = head[i]
        return i
    for t, k in enumerate(isle):
        ring = [tuple(p) for p in spots[t*3:t*3+3]]
        for a, b in zip(ring, ring[1:]+ring[:1]):
            other = edges.setdefault((k, min(a, b), max(a, b)), t)
            head[top(t)] = top(other)
    return [top(t) for t in range(len(isle))]


def pack(v, keys, side):
    """Where the corners of every kept triangle lie on the sheet."""
    flat = np.array([v.table[k]['uv'] for k in keys], np.float64).reshape(-1, 2)
    isle = np.repeat(pieces(flat, [v.table[k]['isle'] for k in keys]), 3)
    marks = np.column_stack([isle, np.round(flat*5e3).astype(np.int64)])
    unique, first, back = np.unique(marks, axis=0, return_index=True, return_inverse=True)
    back = back.reshape(-1, 3)
    good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2])
    mesh = bpy.data.meshes.new('_pack')
    # Islands apart in height, or faces of different islands would count as one place.
    mesh.from_pydata(np.column_stack([flat[first], unique[:, 0]*.01]).tolist(), [], back[good].tolist())
    layer = mesh.uv_layers.new(name='Sheet')
    vertex = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', vertex)
    layer.data.foreach_set('uv', flat[first][vertex].astype(np.float32).ravel())
    ob = bpy.data.objects.new('_pack', mesh)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=2.2/side,
                            shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    done = np.zeros(len(mesh.loops)*2, np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', done)
    spot = np.zeros((len(unique), 2), np.float32)
    spot[vertex] = done.reshape(-1, 2)
    bpy.data.objects.remove(ob, do_unlink=True)
    corners = spot[back]
    def area(t):
        a, b = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
        return np.abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]).sum()/2
    scale = sqrt(area(corners[good])/area(flat.reshape(-1, 3, 2)[good]))
    print(f'# sheet: {len(np.unique(isle))} islands, {area(corners)*100:.0f} % used, {scale*side:.0f} texels to the metre')
    place = np.zeros((len(v.table), 3, 2), np.float32)
    place[keys] = corners
    return place, scale


def target(v, names, objects, owner, density, work, family):
    """One mesh of all triangles that own their texels, and one with everything that shades them."""
    roots = [n for n in names if not v.nodes[n]['parent']]
    verts, local, normals, uvs, info, own, others = [], [], [], [], [], [], []
    for i, name in enumerate(names):
        node, mesh = v.nodes[name], objects[name].data
        shift = np.array([GAP*roots.index(node['parent'] or name), 0, 0])
        n = np.zeros(len(mesh.loops)*3, np.float32)
        mesh.corner_normals.foreach_get('vector', n)
        p = node['co'][node['tris']]
        mine = np.array([owner[k] == (name, j) for j, k in enumerate(node['key'])])
        rows = [v.table[k] for k in node['key']]
        verts.append((p[mine]+shift).reshape(-1, 3))
        local.append(p[mine].reshape(-1, 3))
        normals.append(n.reshape(-1, 3, 3)[mine].reshape(-1, 3))
        uvs.append(node['uv'][mine].reshape(-1, 2))
        info.append(np.array([(r['finish']+64*i, r['part'], 1/(density*r['density'])) for r, ok in zip(rows, mine)
                if ok]).reshape(-1, 3))
        flat = np.array([r['uv'] for r in rows])/np.array([r['density'] for r in rows])[:, None, None]
        flat = np.take_along_axis(flat, node['order'][..., None], 1)
        own.append(np.pad(flat[mine].reshape(-1, 2), ((0, 0), (0, 1))))
        others.append((p[~mine]+shift).reshape(-1, 3))
    def mesh_of(label, points):
        points = np.concatenate(points)
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(points.tolist(), [], np.arange(len(points)).reshape(-1, 3).tolist())
        ob = bpy.data.objects.new(label, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob
    mesh = mesh_of('_target', verts).data
    mesh.uv_layers.new(name='Sheet').data.foreach_set('uv', np.concatenate(uvs).astype(np.float32).ravel())
    mesh.attributes.new('info', 'FLOAT_VECTOR', 'FACE').data.foreach_set('vector',
            np.concatenate(info).astype(np.float32).ravel())
    for key, data in (('local', local), ('own', own)):
        mesh.attributes.new(key, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector',
                np.concatenate(data).astype(np.float32).ravel())
    mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
    mesh.normals_split_custom_set(np.concatenate(normals).tolist())
    mesh_of('_shade', others)
    ground = bpy.data.meshes.new('_ground')
    far = GAP*len(roots)
    ground.from_pydata([(-GAP, -GAP, -.01), (far, -GAP, -.01), (far, GAP, -.01), (-GAP, GAP, -.01)], [], [(0, 1, 2, 3)])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('_ground', ground))
    # Prints and spots were noted in the frame of building; the sheet counts from the middle of the footprint.
    def moved(name, p):
        node = v.nodes[name]
        return list(Vector(p)-Vector((v.nodes[node['parent']] if node['parent'] else node)['shift']))
    def plain(a):
        return {k: list(x) if isinstance(x, Vector) else x for k, x in a.items()}
    text = dict(nodes=names, schemes=[(v.nodes[v.nodes[n]['parent']] if v.nodes[n]['parent'] else v.nodes[n])['scheme']
            for n in names],
                art=[plain({**a, 'at': Vector(moved(a['node'], a['at']))}) for a in v.art], pictures=v.pictures,
                spots=[(n, k, moved(n, p), s, w) for n, k, p, s, w in v.spots], extent={str(k): w
                        for k, w in v.extent.items()})
    (work/f'{family}.json').write_text(json.dumps(text))

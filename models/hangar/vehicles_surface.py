"""Texture sheets of the ground vehicles.

Cycles measures the finished shapes once: where every texel lies, which way it faces, how deep it
sits and how near an edge. The paint is then worked out in numpy from these and from scans of real
metal, so a look can change in seconds. Colours in here are linear.

Scans, all CC0 from ambientCG at 1K: see SCANS.
"""
import json
import subprocess

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

SIDE = 2048
SCANS = {
    'chips': 'PaintedMetal002_1K-JPG_Opacity.jpg', 'streaks': 'SurfaceImperfections003_1K-JPG_Opacity.jpg',
    'dust': 'SurfaceImperfections012_1K-JPG_Opacity.jpg', 'flakes': 'SurfaceImperfections013_1K-JPG_Opacity.jpg',
    'hairs': 'Scratches002_1K-JPG_Opacity.jpg', 'brushed': 'Scratches004_1K-JPG_Opacity.jpg',
    'smear': 'Smear004_1K-JPG_Roughness.jpg', 'metal': 'Metal038_1K-JPG_Color.jpg', 'rust': 'Rust004_1K-JPG_Color.jpg',
    'rubber': 'Rubber004_1K-JPG_Displacement.jpg', 'cloth': 'Fabric034_1K-JPG_Displacement.jpg',
    'plate': 'DiamondPlate008C_1K-JPG_Displacement.jpg',
}
# colour, roughness, metal, what it is, how worn, how dirty.
FINISHES = {
    'yellow': ((.52, .295, .030), .36, 0, 'paint', 1., 1.), 'white': ((.56, .55, .50), .38, 0, 'paint', .7, 1.),
    'black': ((.026, .027, .029), .48, 0, 'paint', .9, 1.), 'grey': ((.17, .185, .19), .45, 0, 'paint', .8, .9),
    'red': ((.36, .022, .015), .35, 0, 'paint', .7, .7), 'hazard': ((.52, .295, .030), .45, 0, 'paint', 1.5, 1.2),
    'wheel': ((.50, .49, .44), .45, 0, 'paint', .9, 1.8), 'cast': ((.040, .038, .037), .60, 0, 'paint', 1.4, 1.2),
    'zinc': ((.56, .56, .54), .42, 1, 'metal', .5, .8), 'steel': ((.50, .49, .47), .30, 1, 'metal', .6, .8),
    'chrome': ((.66, .66, .66), .10, 1, 'metal', .2, .5), 'mirror': ((.86, .87, .87), .03, 1, 'metal', 0, .15),
    'aluminium': ((.74, .74, .73), .36, 1, 'metal', .4, .7), 'brass': ((.68, .47, .20), .38, 1, 'metal', .4, .8),
    'tread': ((.60, .60, .59), .40, 1, 'metal', 1., 1.3), 'step': ((.48, .48, .47), .48, 1, 'metal', 1., 1.4),
    'chequer': ((.024, .025, .027), .50, 0, 'paint', 1.8, 1.4), 'rust': ((.16, .075, .035), .85, 0, 'rust', 0, .6),
    'grime': ((.036, .032, .028), .62, 0, 'paint', .5, 1.6),
    'rubber': ((.022, .022, .022), .72, 0, 'rubber', .4, 1.), 'tyre': ((.024, .0235, .023), .82, 0, 'tyre', .4, 1.4),
    'grey rubber': ((.125, .124, .118), .78, 0, 'tyre', .4, 1.6), 'hose': ((.019, .019, .019), .55, 0, 'rubber', .3, .8),
    'plastic': ((.030, .031, .033), .55, 0, 'plastic', .3, .7), 'dark': ((.017, .017, .018), .48, 0, 'plastic', .3, .8),
    'grip': ((.020, .020, .020), .58, 0, 'rubber', .8, .4), 'floor': ((.026, .026, .027), .70, 0, 'mat', .6, 1.6),
    'vinyl': ((.032, .033, .036), .46, 0, 'vinyl', .7, .7), 'piping': ((.05, .05, .052), .5, 0, 'vinyl', .3, .5),
    'webbing': ((.055, .056, .06), .88, 0, 'cloth', 0, .6), 'canvas': ((.105, .092, .055), .93, 0, 'cloth', 0, 1.),
    'lining': ((.38, .37, .34), .90, 0, 'cloth', 0, .8), 'nylon': ((.50, .47, .38), .5, 0, 'plastic', .4, 1.5),
    'cable red': ((.30, .02, .015), .5, 0, 'plastic', .2, .9), 'paper': ((.62, .60, .54), .85, 0, 'plastic', 0, .4),
    'cup': ((.55, .53, .47), .6, 0, 'plastic', 0, .3), 'radiator': ((.016, .016, .017), .55, 0, 'fins', .2, 1.),
    'punched': ((.62, .62, .61), .40, 1, 'metal', .7, 1.2), 'coat': ((.46, .27, .045), .66, 0, 'coat', 1.5, 1.4),
    'rope': ((.30, .27, .20), .92, 0, 'cloth', 0, 1.6),
    'plate': ((.60, .59, .55), .42, 0, 'plastic', .3, .6),
    'amber': ((.56, .15, .008), .14, 0, 'lens', 0, .5), 'clear': ((.60, .60, .58), .12, 0, 'lens', 0, .5),
    'reflector': ((.34, .012, .010), .16, 0, 'lens', 0, .5),
    'stop': ((.30, .008, .006), .14, 0, 'lens', 0, .5), 'reverse': ((.60, .60, .58), .13, 0, 'lens', 0, .5),
    'lens': ((1, 1, 1), .05, 0, 'glass', 0, 0), 'bulb': ((1, 1, 1), .2, 0, 'light', 0, 0), 'beacon': ((.8, .25, .01), .1, 0, 'light', 0, 0),
}
NAMES = list(FINISHES)
# These have materials of their own; the first two still use the sheet.
OWN = {'stop': 'Stop lamp', 'reverse': 'Reversing lamp', 'lens': 'Glass', 'bulb': 'Headlamp', 'beacon': 'Beacon'}
UNBAKED = [NAMES.index(n) for n in ('lens', 'bulb', 'beacon')]
GLASS_SIDE, GLASS_WIDE = 1024, 1.80 # Pixels and metres of the sheet of glass.
# Nodes that shade each other, and where they stand while they are measured. All others stand apart.
STAND = {'Tractor': (0, 0, 0), 'Body': (0, 0, 0), 'Lift': (0, 0, 0)}
INWARD = set() # Nodes that keep the sides of their faces, such as the walls of a bay.
TREAD = (.317, .198) # Radius of the black and of the grey tyres.


# -- meshes -----------------------------------------------------------------------------------

def assemble(v, instances, name, out, work, export):
    objects = {}
    mats = {n: bpy.data.materials.new(n) for n in ('Paint', *dict.fromkeys(OWN.values()))}
    for key in v.order[1:]:
        node = v.nodes[key]
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata([tuple(p) for p in node['v']], [], node['f'])
        uv = mesh.uv_layers.new(name='Sheet')
        uv.data.foreach_set('uv', [c for f in node['uv'] for p in f for c in p])
        for kind in ('finish', 'part', 'twin', 'flat'):
            mesh.attributes.new(kind, 'INT', 'FACE').data.foreach_set('value', [int(x) for x in node[kind]])
        used = ['Paint']+[m for m in dict.fromkeys(OWN[NAMES[f]] for f in node['finish'] if NAMES[f] in OWN)]
        if any(p[0] == key for p in v.panes) and 'Glass' not in used:
            used.append('Glass')
        for m in used:
            mesh.materials.append(mats[m])
        mesh.polygons.foreach_set('material_index', [used.index(OWN.get(NAMES[f], 'Paint')) for f in node['finish']])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        if key not in INWARD:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=.72)
        ob = bpy.data.objects.new(key, mesh)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new('Even', 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
        mod.mode = 'FACE_AREA_WITH_ANGLE'
        graph = bpy.context.evaluated_depsgraph_get()
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(graph))
        ob.modifiers.clear()
        ob.data.name = key
        objects[key] = ob
    pack(objects)
    target(v, objects, work, name)
    glass(v, objects, work, name)
    for key, ob in objects.items():
        node = v.nodes[key]
        ob.matrix_local = Matrix.Translation(node['at'])@node['axes']
        if node['parent']:
            ob.parent = objects[node['parent']]
    for key, source, at, axes in instances:
        twin = bpy.data.objects.new(key, objects[source].data)
        bpy.context.scene.collection.objects.link(twin)
        twin.parent = objects[v.nodes[source]['parent']]
        twin.matrix_local = Matrix.Translation(at)@axes
    if name == 'tractor':
        import vehicles_tractor
        empty = bpy.data.objects.new('Seat', None)
        bpy.context.scene.collection.objects.link(empty)
        empty.parent = objects['Body']
        empty.matrix_local = Matrix.Translation(vehicles_tractor.HIP)@Matrix.Rotation(np.pi, 4, 'Z') # Its +Z in the game looks ahead.
    total = 0
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and not ob.name.startswith('_'):
            total += len(ob.data.polygons)
            print(f'# {ob.name}: {len(ob.data.polygons)} triangles')
    print(f'# {name}: {total} triangles')
    if export:
        for ob in bpy.context.scene.objects:
            ob.select_set(not ob.name.startswith('_'))
            if ob.type == 'MESH':
                for a in [a.name for a in ob.data.attributes if a.name in ('finish', 'part', 'twin', 'flat', 'size')]:
                    ob.data.attributes.remove(ob.data.attributes[a])
        out.mkdir(exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out/f'{name}.glb'), export_format='GLB', export_yup=True, use_selection=True,
                                  export_tangents=True, export_image_format='NONE', export_animations=False, export_extras=False)


def values(mesh, kind):
    out = np.zeros(len(mesh.polygons), np.int32)
    mesh.attributes[kind].data.foreach_get('value', out)
    return out


def twice(t):
    """Doubled areas of flat triangles."""
    a, b = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
    return np.abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0])


def pack(objects):
    """Pack the islands of all nodes on one sheet. Twins follow the first of their kind."""
    uvs, owners = [], {}
    for ob in objects.values():
        mesh = ob.data
        uv = np.zeros(len(mesh.loops)*2, np.float32)
        mesh.uv_layers[0].data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 3, 2) # Every face is a triangle by now.
        own = (values(mesh, 'twin') == 0) & ~np.isin(values(mesh, 'finish'), UNBAKED)
        owners[ob.name] = uv
        uvs.append(uv[own])
    flat = np.concatenate(uvs)
    # Corners at the same place of the sheet are one vertex, so islands stay whole.
    keys = np.round(flat.reshape(-1, 2)*2e4).astype(np.int64)
    unique, back = np.unique(keys, axis=0, return_inverse=True)
    back = back.reshape(-1, 3)
    good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2])
    mesh = bpy.data.meshes.new('_pack')
    mesh.from_pydata(np.column_stack([unique/2e4, np.zeros(len(unique))]).tolist(), [], back[good].tolist())
    layer = mesh.uv_layers.new(name='Sheet')
    vertex = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', vertex)
    layer.data.foreach_set('uv', (unique[vertex]/2e4).astype(np.float32).ravel())
    ob = bpy.data.objects.new('_pack', mesh)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=1.6/SIDE,
                            shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    done = np.zeros(len(mesh.loops)*2, np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', done)
    place = np.zeros((len(unique), 2), np.float32)
    place[vertex] = done.reshape(-1, 2)
    bpy.data.objects.remove(ob, do_unlink=True)
    order = {tuple(k): i for i, k in enumerate(unique.tolist())}
    lost = 0
    for name, uv in owners.items():
        keys = np.round(uv.reshape(-1, 2)*2e4).astype(np.int64)
        # Rounding may put a twin's corner next to that of the first of its kind.
        beside = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]
        where = np.array([next((order[a+i, b+j] for i, j in beside if (a+i, b+j) in order), -1) for a, b in keys.tolist()])
        lost += int((where.reshape(-1, 3)[~np.isin(values(objects[name].data, 'finish'), UNBAKED)] < 0).sum())
        objects[name].data.uv_layers[0].data.foreach_set('uv', np.where(where[:, None] < 0, 0, place[where]).astype(np.float32).ravel())
    area = twice(place[back]).sum()/2
    print(f'# sheet: {area*100:.0f} % used, {lost} corners without a place')
    assert not lost, 'a twin differs from the first of its kind'


def target(v, objects, work, name):
    """One mesh of all faces that own their texels, and one with everything that shades them."""
    verts, normals, uvs, info, local, others = [], [], [], [], [], []
    for i, (key, ob) in enumerate(objects.items()):
        mesh = ob.data
        shift = np.array(STAND.get(key, (14.*(i+1), 0, 0)))
        co = np.zeros(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        tri = np.zeros(len(mesh.loops), np.int32)
        mesh.loops.foreach_get('vertex_index', tri)
        n = np.zeros(len(mesh.loops)*3, np.float32)
        mesh.corner_normals.foreach_get('vector', n)
        uv = np.zeros(len(mesh.loops)*2, np.float32)
        mesh.uv_layers[0].data.foreach_get('uv', uv)
        tri, n, uv = tri.reshape(-1, 3), n.reshape(-1, 3, 3), uv.reshape(-1, 3, 2)
        finish, part, twin = values(mesh, 'finish'), values(mesh, 'part'), values(mesh, 'twin')
        solid = ~np.isin(finish, UNBAKED)
        p = co[tri]
        area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        flat = twice(uv)
        own = solid & (twin == 0) & (flat > 1e-12)
        verts.append((p[own]+shift).reshape(-1, 3))
        local.append(p[own].reshape(-1, 3))
        normals.append(n[own].reshape(-1, 3))
        uvs.append(uv[own].reshape(-1, 2))
        info.append(np.column_stack([finish[own]+64*i, part[own], np.sqrt(area[own]/np.maximum(flat[own], 1e-12))]))
        rest = solid & ~own
        others.append((p[rest]+shift).reshape(-1, 3))
    def mesh_of(label, points):
        points = np.concatenate(points)
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(points.tolist(), [], np.arange(len(points)).reshape(-1, 3).tolist())
        ob = bpy.data.objects.new(label, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob
    ob = mesh_of('_target', verts)
    mesh = ob.data
    mesh.uv_layers.new(name='Sheet').data.foreach_set('uv', np.concatenate(uvs).astype(np.float32).ravel())
    mesh.attributes.new('info', 'FLOAT_VECTOR', 'FACE').data.foreach_set('vector', np.concatenate(info).astype(np.float32).ravel())
    mesh.attributes.new('local', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(local).astype(np.float32).ravel())
    mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
    mesh.normals_split_custom_set(np.concatenate(normals).tolist())
    mesh_of('_shade', others)
    ground = bpy.data.meshes.new('_ground')
    ground.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('_ground', ground))
    text = dict(nodes=list(objects), art=[{k: list(x) if isinstance(x, Vector) else x for k, x in a.items()} for a in v.art],
                spots=[(n, k, list(p), s, w) for n, k, p, s, w in v.spots])
    (work/f'{name}.json').write_text(json.dumps(text))


def glass(v, objects, work, name):
    """Panes laid out on their own sheet; the look step paints the dirt from this list."""
    if not v.panes:
        return
    laid, rows = [], [] # Each row: how far it is filled, its height above the bottom, how tall it is.
    for node, corners, kind in sorted(v.panes, key=lambda p: (-(p[1][1]-p[1][0]).length)):
        a, b, _, d = corners
        u = (b-a).normalized()
        w = ((d-a)-u*(d-a).dot(u)).normalized()
        flat = np.array([[(p-a).dot(u), (p-a).dot(w)] for p in corners])
        low, size = flat.min(0), np.ptp(flat, axis=0)
        row = next((r for r in rows if r[0]+size[0] <= GLASS_WIDE and size[1] <= r[2]+.12), None)
        if not row:
            row = [0., sum(r[2]+.13 for r in rows), size[1]]
            rows.append(row)
        x, y = row[:2]
        spot = (flat-low+[x, y])
        laid.append(dict(kind=kind, at=[x, y], size=size.tolist(), low=low.tolist(), a=list(a), u=list(u), w=list(w), flat=flat.tolist()))
        row[0] += size[0]+.012
        ob = objects[node]
        mesh = ob.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        layer = bm.loops.layers.uv[0]
        face = bm.faces.new([bm.verts.new(p) for p in corners])
        face.material_index = mesh.materials.find('Glass')
        for loop, at in zip(face.loops, spot):
            loop[layer].uv = tuple(at/GLASS_WIDE)
        face.normal_update()
        bmesh.ops.triangulate(bm, faces=[face])
        bm.to_mesh(mesh)
        bm.free()
    assert sum(r[2]+.13 for r in rows) < GLASS_WIDE-.08, 'glass does not fit'
    (work/f'{name}_glass.json').write_text(json.dumps(laid))
    # Lamp lenses use a clean corner of the sheet.
    for ob in objects.values():
        mesh = ob.data
        finish = values(mesh, 'finish')
        for p in mesh.polygons:
            if p.material_index == mesh.materials.find('Glass') and finish[p.index] == NAMES.index('lens'):
                for i in p.loop_indices:
                    mesh.uv_layers[0].data[i].uv = (.97, .97)


# -- measuring with Cycles --------------------------------------------------------------------

def bake(name, work, reach=(.035, .7), edges=(.006, .0028), more=()):
    """reach: how far corners are felt, near and far; edges: widths of worn and of rounded edges;
    more: further attributes of the target to write down."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    for ob in scene.objects:
        ob.hide_render = not ob.name.startswith('_')
        ob.select_set(False)
    ob = bpy.data.objects['_target']
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    mat = bpy.data.materials.new('Measure')
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    new, link = tree.nodes.new, tree.links.new
    out, glow, body = new('ShaderNodeOutputMaterial'), new('ShaderNodeEmission'), new('ShaderNodeBsdfDiffuse')
    image = bpy.data.images.new('Bake', SIDE, SIDE, float_buffer=True, alpha=True)
    image.colorspace_settings.name = 'Non-Color'
    tex = new('ShaderNodeTexImage')
    tex.image = image
    tree.nodes.active = tex
    scene.render.bake.margin = 0
    scene.render.bake.use_clear = True

    def attribute(key):
        n = new('ShaderNodeAttribute')
        n.attribute_name = key
        return n.outputs['Vector']

    def run(label, samples, kind='EMIT', keep=3):
        image.generated_color = (0, 0, 0, 0)
        scene.cycles.samples = samples
        scene.cycles.use_denoising = False
        bpy.ops.object.bake(type=kind, margin=0)
        px = np.zeros(SIDE*SIDE*4, np.float32)
        image.pixels.foreach_get(px)
        np.save(work/f'{name}_{label}.npy', px.reshape(SIDE, SIDE, 4)[..., :keep])
        print('# baked', label)

    link(glow.outputs[0], out.inputs['Surface'])
    link(attribute('info'), glow.inputs['Color'])
    run('info', 1)
    # One sample is taken anywhere in a texel, so its place is averaged over a few.
    link(attribute('local'), glow.inputs['Color'])
    run('place', 4)
    for key in more:
        link(attribute(key), glow.inputs['Color'])
        run(key, 4)
    geometry = new('ShaderNodeNewGeometry')
    link(geometry.outputs['Normal'], glow.inputs['Color'])
    run('facing', 1)
    near, far, edge, mix = new('ShaderNodeAmbientOcclusion'), new('ShaderNodeAmbientOcclusion'), new('ShaderNodeBevel'), new('ShaderNodeCombineXYZ')
    near.inputs['Distance'].default_value, far.inputs['Distance'].default_value = reach
    near.samples = far.samples = 1
    edge.samples = 4
    edge.inputs['Radius'].default_value = edges[0]
    dot = new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    link(edge.outputs[0], dot.inputs[0])
    link(geometry.outputs['Normal'], dot.inputs[1])
    link(near.outputs['AO'], mix.inputs[0])
    link(far.outputs['AO'], mix.inputs[1])
    link(dot.outputs['Value'], mix.inputs[2])
    link(mix.outputs[0], glow.inputs['Color'])
    run('depth', 40)
    fine = new('ShaderNodeBevel')
    fine.samples = 4
    fine.inputs['Radius'].default_value = edges[1]
    link(fine.outputs[0], body.inputs['Normal'])
    link(body.outputs[0], out.inputs['Surface'])
    scene.render.bake.normal_space = 'TANGENT'
    run('normal', 24, 'NORMAL')


# -- painting ---------------------------------------------------------------------------------

def smooth(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def mix(a, b, t):
    t = np.asarray(t)
    return a+(b-a)*(t[..., None] if np.ndim(a) > np.ndim(t) else t)


class Scan:
    """A tileable picture, sampled at the size of a texel."""

    def __init__(self, path, wrap=True, alpha=False):
        image = bpy.data.images.load(str(path))
        image.colorspace_settings.name = 'Non-Color'
        w, h = image.size
        px = np.zeros(w*h*4, np.float32)
        image.pixels.foreach_get(px)
        bpy.data.images.remove(image)
        px = px.reshape(h, w, 4)
        if alpha:
            px[..., :3] = np.where(px[..., :3] <= .04045, px[..., :3]/12.92, ((px[..., :3]+.055)/1.055)**2.4)
            px[..., :3] *= px[..., 3:]
        else:
            px = px[..., :1] if wrap else px
        self.levels, self.wrap = [px], wrap
        while min(px.shape[:2]) >= 8:
            h, w = px.shape[0]//2*2, px.shape[1]//2*2
            px = (px[:h:2, :w:2]+px[1:h:2, :w:2]+px[:h:2, 1:w:2]+px[1:h:2, 1:w:2])/4
            self.levels.append(px)

    def at(self, u, v, texel):
        """u and v count pictures, texel is the size of a texel in pictures."""
        level = int(np.clip(np.round(np.log2(max(texel*max(self.levels[0].shape[:2]), 1e-6))), 0, len(self.levels)-1))
        px = self.levels[level]
        h, w = px.shape[:2]
        x, y = u*w-.5, v*h-.5
        x0, y0 = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
        fx, fy = (x-x0)[:, None].astype(np.float32), (y-y0)[:, None].astype(np.float32)
        side = (lambda i, n: i % n) if self.wrap else (lambda i, n: np.clip(i, 0, n-1))
        a, b, c, d = side(x0, w), side(x0+1, w), side(y0, h), side(y0+1, h)
        return ((px[c, a]*(1-fx)+px[c, b]*fx)*(1-fy)+(px[d, a]*(1-fx)+px[d, b]*fx)*fy)


def rusty_near(s):
    """Where bare spots have been wet for long."""
    return .35+.35*s.cloud(.30, 21)


class Sheet:
    def __init__(self, name, work, scans):
        info = np.load(work/f'{name}_info.npy', mmap_mode='r')
        self.used = np.asarray(info[..., 2] > 0)
        def take(label):
            return np.asarray(np.load(work/f'{name}_{label}.npy', mmap_mode='r'))[self.used].astype(np.float32)
        info = take('info')
        code = np.round(info[:, 0]).astype(np.int32)
        self.finish, self.node, self.part = code % 64, code//64, np.round(info[:, 1]).astype(np.int32)
        self.texel = info[:, 2]/SIDE # Metres.
        self.p, self.n, depth, self.normal = take('place'), take('facing'), take('depth'), take('normal')*2-1
        self.n /= np.maximum(np.linalg.norm(self.n, axis=1, keepdims=True), 1e-6)
        self.near, self.far = depth[:, 0], depth[:, 1]
        self.edge = smooth(1-depth[:, 2], .012, .10)*smooth(self.near, .72, .93)
        self.text = json.loads((work/f'{name}.json').read_text())
        self.scans = {k: Scan(next(scans.glob(f'*/{f}'))) for k, f in SCANS.items()}
        weight = np.abs(self.n)**6
        self.weight = weight/weight.sum(1, keepdims=True)
        rng = np.random.default_rng(7)
        self.shift = rng.random((self.part.max()+1, 3)).astype(np.float32)*7
        self.dice = rng.random(self.part.max()+1).astype(np.float32)
        self.size = float(np.median(self.texel))

    def scan(self, key, wide, turn=False, own=True):
        """A scan projected along the axes, wide metres to the picture."""
        out = np.zeros(len(self.p), np.float32)
        p = (self.p+(self.shift[self.part] if own else 0))/wide
        for axis, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))):
            here = self.weight[:, axis] > .04
            if turn:
                a, b = b, a
            out[here] += self.scans[key].at(p[here, a], p[here, b], self.size/wide)[:, 0]*self.weight[here, axis]
        return out

    def cloud(self, wide, seed=0):
        """Soft noise in space, around 0 with a spread of about 1."""
        out = np.zeros(len(self.p), np.float32)
        rng = np.random.default_rng(seed)
        for octave in range(3):
            for _ in range(5):
                k = rng.normal(size=3)
                k *= 2**octave/wide*2*np.pi/np.linalg.norm(k)*rng.uniform(.7, 1.3)
                out += np.sin(self.p@k.astype(np.float32)+rng.uniform(0, 6.3))*.63/2**octave
        return out*.6

    def image(self, values, empty=0.):
        out = np.full((SIDE, SIDE)+values.shape[1:], empty, np.float32)
        out[self.used] = values
        return out


def look(name, out, work, scans, pictures=None):
    """pictures: the artwork, when it is not that of the ground vehicles."""
    s = Sheet(name, work, scans)
    table = [FINISHES[n] for n in NAMES]
    colour = np.array([t[0] for t in table], np.float32)[s.finish]
    rough = np.array([t[1] for t in table], np.float32)[s.finish]
    metal = np.array([t[2] for t in table], np.float32)[s.finish]
    wear = np.array([t[4] for t in table], np.float32)[s.finish]
    dirt = np.array([t[5] for t in table], np.float32)[s.finish]
    kinds = [t[3] for t in table]
    def of(kind):
        return np.isin(s.finish, [i for i, k in enumerate(kinds) if k == kind])
    def named(*names):
        return np.isin(s.finish, [NAMES.index(n) for n in names])
    paint = of('paint')
    p, n = s.p, s.n
    height = np.zeros(len(p), np.float32) # Metres above the shape.
    up = np.clip(n[:, 2], 0, 1)
    nodes = s.text['nodes']
    # Links and wheels are measured in their own frame: their height above the floor is not p.z.
    ground = np.isin(s.node, [nodes.index(k) for k in nodes if k in ('Tractor', 'Body', 'Lift', 'Chock', 'Feet')])
    above = np.where(ground, p[:, 2], .9)

    # Stripes, and what else is painted in a pattern.
    hazard = named('hazard')
    along = np.where(np.abs(n[:, 0]) > np.maximum(np.abs(n[:, 1]), .55), p[:, 1], p[:, 0])
    band = np.abs(((along+p[:, 2])/.145) % 1-.5)
    colour = mix(colour, np.array([.020, .020, .021], np.float32), hazard*smooth(band, .266, .234))

    # Relief of plates, mats, fins and cloth.
    chequer = named('chequer', 'tread')
    lifted = s.scan('plate', .36, own=False)
    lifted = smooth(lifted, .42, .62)*chequer*(up > .7)
    height += lifted*.0014
    mat = named('floor')*(up > .7)
    height += mat*.0016*smooth(np.abs((p[:, 0]/.012) % 1-.5), .18, .32)
    fins = of('fins')
    colour = mix(colour, colour*3.2, fins*smooth(np.abs((p[:, 0]/.011) % 1-.5), .30, .46))
    # Punched steps: raised rings round holes, in staggered rows.
    punched = named('punched')*(up > .7)
    row = np.round(p[:, 0]/.028)
    away = np.hypot(p[:, 0]-row*.028, (p[:, 1]/.034+.5*(row % 2)+.5) % 1*.034-.017)
    ring = punched*smooth(-np.abs(away-.0098), -.0034, -.0010)
    hole = punched*smooth(-away, -.0085, -.0068)
    height += ring*.0011-hole*.0016
    cloth = of('cloth')
    height += cloth*(s.scan('cloth', .10)-.5)*.0012
    vinyl = of('vinyl')
    grain = s.scan('rubber', .16)
    height += vinyl*((grain-.5)*.00045+np.where(up+np.abs(n[:, 1]) > .8, -.0022*np.exp(-((np.abs(p[:, 0]) % .34-.34/2)/.0035)**2)*0, 0))
    rubber = of('rubber')|of('tyre')|of('plastic')
    height += rubber*(grain-.5)*.00030

    # What lies under the paint shows first on edges, then where things rub.
    chips = s.scan('chips', .85)
    fine = s.scan('chips', .37, turn=True)
    flakes = s.scan('flakes', .60)
    hairs = s.scan('hairs', .80)
    cloudy = s.cloud(.55, 1)
    rubbed = np.zeros(len(p), np.float32)
    grease = np.zeros(len(p), np.float32)
    soot = np.zeros(len(p), np.float32)
    for node, kind, at, size, strength in s.text['spots']:
        here = s.node == nodes.index(node)
        d = np.linalg.norm(p[here]-np.array(at, np.float32), axis=1)/size
        field = {'wear': rubbed, 'grease': grease, 'soot': soot}[kind]
        field[here] = np.maximum(field[here], strength*np.clip(1.25-d, 0, 1))
    # Worn plates shine on their raised pattern, and edges near the floor and steps suffer most.
    low = np.exp(-np.clip(above-.25, 0, None)/.22)
    broken = .62*chips+.38*fine
    # Only faces that something can reach get knocked.
    reach = smooth(s.near, .55, .9)*(.45+.55*smooth(s.far, .15, .6))
    want = wear*(.74+.60*rubbed+.38*low+.30*np.clip(cloudy, -1, 1))*reach
    bare = s.edge*(.60+.80*want)*(.72+.75*np.clip(flakes*1.5+broken, 0, 1))+broken*(.80+.62*want)+lifted*.55*want+rubbed*.22*want
    primer = smooth(bare, .86, .93)*(want > .02)
    steel = smooth(bare, .97, 1.05)*(want > .02)
    hair = smooth(fine+.4*chips, .30, .62)*smooth(want, .35, .9)*.60
    here = paint.astype(np.float32)
    primer, steel, hair = primer*here, steel*here, hair*here
    # Paint fades on top, varies a little from panel to panel, and has gone milky with washing.
    tone = 1+.13*(s.dice[s.part]-.5)+.035*np.clip(s.cloud(.8, 2), -1.5, 1.5)
    colour = colour*tone[:, None]
    grey = colour.mean(1, keepdims=True)
    faded = up*.24*here
    colour = mix(colour, grey*.45+colour*.62+.028, faded)
    rough = rough+here*(.10*up+.10*(s.scan('smear', .9)-.25)+.05*np.clip(cloudy, -1, 1))
    under = mix(np.array([[.20, .19, .165]], np.float32), np.array([[.16, .060, .030]], np.float32), smooth(rusty_near(s), .2, .5))
    colour = mix(colour, under, primer*.92)
    rough = mix(rough, .72, primer)
    raw = s.scan('metal', .5)
    rusty = s.scan('rust', .45)
    rusted = smooth(rusty+.35*flakes+.25*np.clip(cloudy, -1, 1), .12, .42)*.75
    bareness = np.stack([.36+.25*raw]*3, 1)*np.array([1, .97, .93], np.float32)
    brown = np.stack([.15+.35*rusty, .062+.16*rusty, .026+.05*rusty], 1)
    colour = mix(colour, mix(bareness, brown, rusted), steel)
    metal = mix(metal, 1-rusted, steel)
    rough = mix(rough, .38+.42*rusted, steel)
    colour = mix(colour, colour*1.35+.03, hair)
    rough = mix(rough, .6, hair)
    height -= primer*.00009+steel*.00007+hair*.00004

    # Metals: tool marks, dull skin, stains and a little rust in the corners.
    metals = of('metal')
    marks = s.scan('brushed', .30)
    rough = rough+metals*(.35*(raw-.35)+.55*marks+.22*s.scan('smear', .6)*wear)
    colour = colour*(1-metals*(.30*(1-raw)*np.minimum(1, wear+.2)))[:, None]
    dull = metals*smooth(rusty+.4*(1-s.near)+.3*np.clip(cloudy, -1, 1), .42, .75)*np.clip(dirt-.45, 0, 1)
    colour = mix(colour, brown, dull*.7)
    metal, rough = metal*(1-dull*.8), mix(rough, .75, dull*.8)
    height += metals*(marks*.00002-.00004*hairs)
    # A tread plate is dull in the valleys, polished on its lugs.
    valley = chequer*(up > .7)*(1-lifted)
    rough = rough+valley*.16*metals
    colour = colour*(1-valley*metals*.35)[:, None]
    rust = of('rust')
    burnt = smooth(rusty+.4*flakes+.28*np.clip(s.cloud(.16, 12), -1.2, 1.2), .05, .60)
    colour = mix(colour, brown*(.30+.85*burnt)[:, None], rust)
    colour = mix(colour, np.array([.07, .066, .062], np.float32), rust*(1-burnt)*.75)
    height += rust*(rusty-.3)*.0006
    colour, metal = mix(colour, np.array([.006, .006, .006], np.float32), hole), metal*(1-hole)
    rough = mix(rough-ring*.10, .9, hole)
    # Paint on rubber cracks off the edges down to the black.
    coat = of('coat')*smooth(s.edge*.75+broken*1.1+.25*rubbed+.14*cloudy, .52, .68)
    colour = mix(colour, np.array([.024, .024, .023], np.float32), coat)
    rough = mix(rough, .8, coat)
    height -= coat*.0002

    # Rubber goes grey with dust and age, and tyres keep the floor in their grooves.
    tyre = of('tyre')
    round_ = np.hypot(p[:, 1], p[:, 2])
    outer = tyre*smooth(round_/np.where(named('grey rubber'), TREAD[1], TREAD[0]), .955, .985)
    colour = mix(colour, colour*1.6+.010, (tyre|of('rubber'))*np.clip(.35+.4*cloudy+.5*(grain-.5), 0, 1)*.6)
    rough = rough-outer*.10
    colour = mix(colour, np.array([.075, .066, .055], np.float32), tyre*(1-outer)*np.clip(.20+.55*(1-s.near)+.18*np.clip(cloudy, -1, 1)+.35*s.scan('dust', .5), 0, .75)*np.where(named('grey rubber'), .62, .80))
    scuff = (of('rubber')|of('plastic'))*smooth(broken+.5*s.edge*wear, .55, .95)*.5
    colour = mix(colour, colour*1.8+.02, scuff)
    # Seats and grips are polished where hands and trousers go.
    polish = (vinyl*smooth(up+n[:, 1]*.6, .5, 1.)+named('grip'))*.10
    rough = rough-polish
    cracks = vinyl*smooth(hairs, .5, .8)*.5
    colour = mix(colour, colour*2+.01, cracks)

    # Lamp lenses are pressed in small ribs.
    height += of('lens')*.0005*np.abs((p[:, 0]/.0135+p[:, 1]/.0135) % 2-1)
    # Dark scrapes of tyres and boxes that brushed along the paint.
    scrape = here*smooth(s.scan('chips', 1.9, turn=True)+.25*rubbed+.20*low, .34, .62)*smooth(want, .45, 1.1)*(1-up)
    colour = mix(colour, np.array([.050, .046, .040], np.float32), scrape*.42)

    # Artwork goes on the paint and wears with it.
    covered = art(s, work, colour, rough, height, np.maximum(primer, steel), broken, pictures)
    metal *= 1-covered

    # Dirt: soot-brown in the corners, streaks down the sides, spray near the floor, dust on top.
    streaks = s.scan('streaks', .75, own=False)
    corner = smooth(1-s.near, .10, .60)
    deep = smooth(1-s.far, .45, .95)
    spray = smooth(s.scan('dust', .55)+.35*streaks, .18, .75)
    side = 1-np.abs(n[:, 2])
    film = dirt*(.88*corner*(.55+.9*streaks)+.18*deep+low*(.42+.75*spray)+side*1.25*np.clip(streaks-.08, 0, 1)*(.65+.45*np.clip(cloudy, -1, 1)))
    film = np.clip(film, 0, .88)*np.where(of('lens'), .45, 1)*(1-.55*rubbed)
    oily = np.array([.030, .024, .018], np.float32)
    dusty = np.array([.125, .108, .086], np.float32)
    soil = mix(np.broadcast_to(oily, colour.shape), dusty, np.clip(.30+.5*spray+.25*np.clip(cloudy, -1, 1)-.3*corner, 0, 1))
    colour = mix(colour, soil, film)
    rough = mix(rough, .84, film*.85)
    metal = metal*(1-film*.9)
    settled = dirt*up*np.clip(.12+.28*smooth(s.scan('dust', .7), .1, .6)+.18*corner+.08*np.clip(cloudy, -1, 1), 0, .5)*(1-.8*rubbed)*(~of('tyre'))
    colour = mix(colour, np.array([.20, .18, .15], np.float32), settled)
    rough = mix(rough, .92, settled*.9)
    metal = metal*(1-settled*.8)
    # Grease round the pins: black, wet, with dust stuck at its rim.
    wet = smooth(grease+.32*(s.scan('smear', .25)-.2)+.12*np.clip(s.cloud(.10, 5), -1, 1)+.35*corner*(grease > 0), .42, .85)*np.where(grease > 0, 1, 0)
    colour = mix(colour, np.array([.018, .014, .010], np.float32), wet*.86)
    rough = mix(rough, .30+.25*s.scan('smear', .4), wet*.85)
    metal = metal*(1-wet*.9)
    black = np.clip(soot*1.2-.15+.3*(streaks-.2), 0, .95)*(soot > 0)
    colour = mix(colour, np.array([.010, .010, .010], np.float32), black)
    rough = mix(rough, .95, black)

    # Sheet metal is never flat: slow waves, and the orange peel of thick paint.
    height += here*(.00016*s.cloud(.42, 8)+.000020*s.cloud(.030, 9))
    height += wet*.00008

    save(name, s, out, colour, np.clip(rough, .04, 1), np.clip(metal, 0, 1), height)
    if (work/f'{name}_glass.json').exists():
        paint_glass(name, s, out, work)


def art(s, work, colour, rough, height, gone, broken, pictures=None):
    import vehicles_art
    covered = np.zeros(len(s.p), np.float32)
    files = vehicles_art.draw(dict.fromkeys(a['picture'] for a in s.text['art']), work, all_=pictures)
    cache = {}
    for a in s.text['art']:
        at, right, up = (np.array(a[k], np.float32) for k in ('at', 'right', 'up'))
        out = np.cross(right, up)
        here = np.flatnonzero(s.node == s.text['nodes'].index(a['node']))
        q = s.p[here]-at
        u, v, w = q@right/a['size'][0]+.5, q@up/a['size'][1]+.5, q@out
        ok = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (np.abs(w) < a['depth']) & (s.n[here]@out > .45)
        if a.get('only'):
            ok &= s.finish[here] == NAMES.index(a['only'])
        here, u, v = here[ok], u[ok], v[ok]
        if not len(here):
            print('# nothing under', a['picture'], a['at'])
            continue
        picture = cache.setdefault(a['picture'], Scan(files[a['picture']], wrap=False, alpha=True))
        texel = float(np.median(s.texel[here]))
        got = picture.at(u, v, texel/max(a['size'])*.8)
        alpha = got[:, 3]
        if a.get('relief'):
            height[here] += alpha*a['relief']
            continue
        ink = got[:, :3]/np.maximum(alpha, 1e-3)[:, None]
        alpha = alpha*(1-gone[here])*(1-.6*smooth(broken[here], .35, .8))*.95
        colour[here] = mix(colour[here], ink*.92+.006, alpha)
        rough[here] = mix(rough[here], .45, alpha)
        covered[here] = np.maximum(covered[here], alpha)
    return covered


def spread(image, used, rounds=6):
    """Carry the rims of the islands outwards, so smaller levels stay clean."""
    image, used = image.copy(), used.copy()
    for _ in range(rounds):
        total, count = np.zeros_like(image), np.zeros(used.shape, np.float32)
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            u = np.roll(used, step, axis)
            total += np.roll(image, step, axis)*u[..., None]
            count += u
        rim = ~used & (count > 0)
        image[rim] = total[rim]/count[rim][:, None]
        used |= rim
    return image, used


def fill(image, used):
    """The rest takes the colour of its surroundings from ever smaller pictures."""
    image, used = spread(image, used)
    levels = [(image*used[..., None], used.astype(np.float32))]
    while levels[-1][0].shape[0] > 1:
        a, b = levels[-1]
        levels.append(tuple((x[::2, ::2]+x[1::2, ::2]+x[::2, 1::2]+x[1::2, 1::2])/4 for x in (a, b)))
    below = levels[-1][0]/np.maximum(levels[-1][1], 1e-6)[..., None]
    for a, b in reversed(levels[:-1]):
        below = below.repeat(2, 0).repeat(2, 1)
        below = np.where(b[..., None] > .02, a/np.maximum(b, 1e-6)[..., None], below)
    return np.where(used[..., None], image, below)


def write(path, image, quality):
    """Rows of the arrays run from the bottom; WebP by way of a lossless file."""
    data = (np.clip(image, 0, 1)*255+.5).astype(np.uint8)[::-1]
    h, w, c = data.shape
    subprocess.run(['magick', '-size', f'{w}x{h}', '-depth', '8', ('rgba' if c == 4 else 'rgb')+':-', '-quality', str(quality),
                    '-define', 'webp:method=6', *(['-define', 'webp:lossless=false', '-define', 'webp:use-sharp-yuv=1']), str(path)],
                   input=data.tobytes(), check=True)
    print(f'# {path.name}: {path.stat().st_size/1e6:.2f} MB')


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x < .0031308, x*12.92, 1.055*x**(1/2.4)-.055)


def slope(s, height):
    """Slopes of the relief along both directions of the sheet."""
    h, m = s.image(height), s.image(s.texel, 1.)
    out = []
    for axis in (1, 0):
        ahead, behind = np.roll(h, -1, axis), np.roll(h, 1, axis)
        a, b = np.roll(s.used, -1, axis) & s.used, np.roll(s.used, 1, axis) & s.used
        rise = np.where(a, ahead-h, 0)+np.where(b, h-behind, 0)
        out.append((rise/np.maximum(a.astype(np.int8)+b, 1)/m)[s.used])
    return out


def save(name, s, out, colour, rough, metal, height):
    du, dv = slope(s, height)
    z = np.maximum(s.normal[:, 2], .25)
    x, y = s.normal[:, 0]-du*z, s.normal[:, 1]-dv*z
    normal = np.stack([x, y, z], 1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    # Light from around reaches a corner by way of its neighbours too: not all of it is lost.
    ao = np.clip(.25+.75*s.far**.8, 0, 1)*np.clip(.45+.55*s.near, 0, 1)
    write(out/f'{name}.webp', fill(s.image(srgb(colour)), s.used), 94)
    write(out/f'{name}_normal.webp', fill(s.image(normal*.5+.5), s.used), 95)
    write(out/f'{name}_orm.webp', fill(s.image(np.stack([ao, rough, metal], 1)), s.used), 90)


def paint_glass(name, s, out, work):
    """Dust that gathers at the seals, wiped fans, smears and a few drops that have dried."""
    size = GLASS_SIDE
    image = np.zeros((size, size, 4), np.float32)
    image[..., :3] = srgb(np.array([.012, .016, .015]))
    image[..., 3] = .07
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    u, v = (xs+.5)/size*GLASS_WIDE, (ys+.5)/size*GLASS_WIDE
    def scan(key, wide):
        return s.scans[key].at(u.ravel()/wide, v.ravel()/wide, GLASS_WIDE/size/wide)[:, 0].reshape(size, size)
    dust, smear, streaks = scan('dust', .55), scan('smear', .8), scan('streaks', .7)
    for pane in json.loads((work/f'{name}_glass.json').read_text()):
        (x, y), (w, h) = pane['at'], pane['size']
        here = (u >= x-.006) & (u < x+w+.006) & (v >= y-.006) & (v < y+h+.006)
        a, b = u-x, v-y
        rim = np.minimum(np.minimum(a, w-a), np.minimum(b, h-b))
        soil = .05+.34*np.exp(-np.clip(rim-.012, 0, None)/.030)+.10*np.exp(-b/.10)+.30*np.clip(dust-.12, 0, 1)+.20*np.clip(smear-.18, 0, 1)+.12*streaks
        if pane['kind'] == 'front':
            # The wiper turns about a foot near the middle of the lower edge.
            for foot in (w*.62, w*.38):
                r = np.hypot(a-foot, b+.02)
                angle = np.arctan2(b+.02, a-foot)
                fan = smooth(r, .10, .13)*smooth(-r, -.56, -.545)*smooth(np.abs(angle-np.pi/2), 1.05, .98)
                soil = soil*(1-.55*fan)+.22*np.exp(-((r-.553)/.006)**2)*(np.abs(angle-np.pi/2) < 1.02)
        soil = np.clip(soil, 0, .62)
        image[here, :3] = srgb(np.array([.012, .016, .015])+(np.array([.23, .215, .19])-np.array([.012, .016, .015]))*np.clip(soil*3, 0, 1)[..., None])[here]
        image[here, 3] = (.07+.62*soil)[here]
    write(out/f'{name}_glass.webp', image, 90)

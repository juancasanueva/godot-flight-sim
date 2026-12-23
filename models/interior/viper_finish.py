"""Bake cockpit finishes in Blender. All coordinates and wear widths are in metres."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

# Leave glass, live faces, warning lamps and printed legends out of the paint bake.
COATINGS = {
    'Cast magnesium', 'Parkerized', 'Gunmetal', 'Brushed steel', 'Instrument rubber',
    'Powder coat', 'Glare shield', 'Bakelite', 'Opal', 'Instrument dial',
    'Cockpit enamel', 'Anodized sill', 'Phosphate', 'Console', 'Rubber', 'Nickel',
    'Molded resin', 'Knobs', 'Guards', 'Rescue', 'Seat castings', 'Machined edges',
    'Seat frame', 'Floor', 'Black enamel', 'Rescue yellow', 'Oxygen green',
}
CLOTH = {'Sage cushion', 'Rolled cushion edge', 'Cushion crease', 'Headrest'}


def noise(rng, shape, spacing):
    """Smooth variation at a chosen scale, with a repeatable seed per finish."""
    h, w = shape
    field = rng.standard_normal((h//spacing+2, w//spacing+2), dtype=np.float32)
    for axis, count in enumerate((h, w)):
        t = np.arange(count, dtype=np.float32) / spacing
        i = t.astype(int)
        f = (t-i).astype(np.float32)
        f = f*f*(3-2*f)
        if axis == 0:
            f = f[:, None]
        field = field.take(i, axis) * (1-f) + field.take(i+1, axis) * f
    return field


def paint_map(mesh, station, size, origin, scale, axes, patch):
    # Project the finished assembly, not just individual panels. A high screw
    # or switch leaves a dark contact ring on the recessed plate beneath it.
    u, v, depth = axes
    points = [(p.co[u], p.co[v], p.co[depth]) for p in mesh.vertices]
    faces = [list(p.vertices) for p in mesh.polygons
             if mesh.materials[p.material_index].name in COATINGS]
    tree = BVHTree.FromPolygons(points, faces)
    w, h = size
    xs = [origin[0] + (i+.5)*scale for i in range(w)]
    ys = [origin[1] + (i+.5)*scale for i in range(h)]
    top = station == 'sides'
    start, direction = (1.1, (0,0,-1)) if top else (0, (0,0,1))
    hits = (tree.ray_cast((x,y,start), direction)[3] for y in ys for x in xs)
    z = np.fromiter(hits, np.float32, w*h).reshape(h,w)
    z = np.nan_to_num(z, nan=3.0)

    # Recesses accumulate dirt across a wider band than polished edges.
    dirt = np.zeros_like(z)
    lip = np.zeros_like(z)
    for radius, weight in [(1,.35), (3,.32), (8,.21), (18,.12)]:
        for axis in (0,1):
            for step in (radius,-radius):
                delta = (z - np.roll(z,step,axis)) / (scale*radius)
                dirt += weight*np.clip(delta-.18,0,1)
                if radius <= 3:
                    lip = np.maximum(lip, np.clip(-delta-.35,0,1)/radius)
    rng = np.random.default_rng(16)
    mottling = noise(rng,z.shape,39)
    scuff = noise(rng,z.shape,5)
    grit = rng.standard_normal(z.shape, dtype=np.float32)
    # Fine, interrupted rub marks following the direction of the panel.
    hairline = noise(rng,(h,w//8+1),1).repeat(8,axis=1)[:,:w]
    wear = np.clip(.42 + .36*scuff + .26*grit,0,1)
    finish = .44 + .033*mottling + .03*scuff + .049*grit
    finish += .15*np.clip(hairline-1.9,0,1) + lip * (.12 + .59*wear)
    finish *= np.exp(-.84*dirt)
    # Leave an unoccluded patch for faces perpendicular to the bake.
    empty = z == 3
    finish[empty] = (.43 + .04*grit + .028*scuff)[empty]
    # The unoccupied margin needs no detailed grain outside the UV patch.
    x,y = int(w*patch[0]),int(h*patch[1])
    empty[y-h//9:y+h//9,x-w//9:x+w//9] = False
    finish[empty] = .44
    return finish


def textile(webbing):
    # Narrow longitudinal ribs on the belts; diagonal twill on the cushions.
    y,x = np.indices((512,512),dtype=np.float32)
    rng = np.random.default_rng(52)
    phase = x * np.pi/2
    if webbing:
        weave = .11*np.sin(phase) + .065*np.cos(x*np.pi/8) + .04*np.sin(y*np.pi/3.2)
        hem = np.abs(np.abs(x-256)-224)
        weave += np.where(hem < 5, np.where(y%42 < 28,.28,-.15),0)
    else:
        weave = .09*np.cos(phase-y*np.pi/4) + .057*np.sin((x+y)*np.pi/2)
    return .46 + weave + .058*noise(rng,x.shape,2) + .043*noise(rng,x.shape,24)


def texture(name, values):
    h,w = values.shape
    image = bpy.data.images.new(name, width=w, height=h, alpha=False)
    rgba = np.ones((h,w,4),dtype=np.float32)
    # Blender byte images store sRGB; glTF base color factors are linear.
    linear = np.clip(values, .035, 1)
    rgba[:,:,:3] = (1.055 * linear**(1/2.4) - .055)[:,:,None]
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def bind(mat, image):
    # glTF stores the tint as baseColorFactor; all painted parts share a map.
    nodes = mat.node_tree.nodes
    color = nodes['Principled BSDF'].inputs['Base Color']
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image
    mix = nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    # Blender's RGBA A/B sockets follow the float and vector pairs.
    mix.inputs[6].default_value = [min(1,c*2.15) for c in color.default_value[:3]] + [1]
    mat.node_tree.links.new(tex.outputs['Color'],mix.inputs[7])
    mat.node_tree.links.new(mix.outputs[2],color)


def export(mesh, name, parts, path):
    """Write one GLB with the fixed mesh and every moving part as its own node.

    A part is (name, frame, first face, end face): the frame holds its pivot, with
    local Z along the axis. Split after the bake, so all of them share one texture set.
    """
    import bmesh
    body = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(body)
    layers = [(layer.name, layer.data) for layer in mesh.uv_layers]
    objects = [body]
    for title, frame, first, end in parts:
        inverse = frame.inverted()
        points, polygons, corners, looks = [], [], [], []
        index = {}
        for poly in mesh.polygons[first:end]:
            for v in poly.vertices:
                if v not in index:
                    index[v] = len(points)
                    points.append(inverse @ mesh.vertices[v].co)
            polygons.append([index[v] for v in poly.vertices])
            corners.extend(poly.loop_indices)
            looks.append((poly.material_index, poly.use_smooth))
        part = bpy.data.meshes.new(title)
        part.from_pydata(points, [], polygons)
        used = sorted({look[0] for look in looks})
        for slot in used:
            part.materials.append(mesh.materials[slot])
        for poly, (slot, smooth) in zip(part.polygons, looks):
            poly.material_index = used.index(slot)
            poly.use_smooth = smooth
        for label, source in layers:
            target = part.uv_layers.new(name=label).data
            for loop, i in zip(target, corners):
                loop.uv = source[i].uv
        node = bpy.data.objects.new(title, part)
        node.matrix_world = frame
        bpy.context.collection.objects.link(node)
        objects.append(node)
    cut = bmesh.new()
    cut.from_mesh(mesh)
    cut.faces.ensure_lookup_table()
    doomed = [cut.faces[i] for _, _, first, end in parts for i in range(first, end)]
    bmesh.ops.delete(cut, geom=doomed, context='FACES')
    cut.to_mesh(mesh)
    cut.free()
    bpy.ops.object.select_all(action='DESELECT')
    for node in objects:
        node.select_set(True)
    bpy.context.view_layer.objects.active = body
    result = bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True)
    assert 'FINISHED' in result


def bake(mesh, station, label='Viper', origin=None):
    """Paint a station: 'front', 'sides', or 'seat' for parts that share a plain grain."""
    uv = mesh.uv_layers.new(name='Surface')
    # The front panel faces the pilot along -Y. The side panels face up.
    # Both trays use one sheet with a common scale across the centreline.
    if station == 'front':
        size, base, scale, axes = (2048,2048), (-.512,-.88), .0005, (0,2,1)
    elif station == 'sides':
        size, base, scale, axes = (1536,2048), (-.576,-.53), .00075, (0,1,2)
    if station != 'seat':
        origin = origin or base
    images = {}
    if station != 'seat':
        patch = (.135,.86) if station == 'front' else (.5,.5)
        images['paint'] = texture(label+'_'+station+'_patina',
                                  paint_map(mesh,station,size,origin,scale,axes,patch))
    if station == 'seat':
        images['cloth'] = texture(label+'_twill',textile(False))
        images['belt'] = texture(label+'_webbing',textile(True))
    rng = np.random.default_rng(23)
    grain = .43 + .06*noise(rng,(512,512),2) + .045*noise(rng,(512,512),31)
    images['grain'] = texture(label+'_'+station+'_grain',grain)
    kinds = {}
    for index, mat in enumerate(mesh.materials):
        if mat.name in CLOTH:
            kind = 'cloth'
        elif mat.name == 'Harness webbing':
            kind = 'belt'
        elif mat.name in COATINGS:
            kind = 'grain' if station == 'seat' or mat.name in {
                'Molded resin', 'Anodized sill', 'Rubber', 'Nickel', 'Brushed steel'} else 'paint'
        else:
            continue
        bind(mat,images[kind])
        kinds[index] = kind

    for poly in mesh.polygons:
        kind = kinds.get(poly.material_index)
        if not kind:
            continue
        normal_axis = max(range(3), key=lambda j: abs(poly.normal[j]))
        a,b = [i for i in range(3) if i != normal_axis]
        # Do not project vertical walls down onto a line. Map them into
        # empty space above the brow or between the two side consoles.
        wall = kind == 'paint' and abs(poly.normal[axes[2]]) < .55
        if wall:
            mid = poly.center
            radius = max((mesh.vertices[i].co-mid).length for i in poly.vertices)
            density = min(1.0, .105/max(radius, .001))
        for i in poly.loop_indices:
            p = mesh.vertices[mesh.loops[i].vertex_index].co
            if wall:
                coords = (patch[0]+(p[a]-mid[a])*density, patch[1]+(p[b]-mid[b])*density)
            elif kind == 'paint':
                coords = ((p[axes[0]]-origin[0])/(scale*size[0]),
                          (p[axes[1]]-origin[1])/(scale*size[1]))
            elif kind == 'belt':
                center = np.interp(p.y,[-.042,.11,.269,.305],[.172,.158,.141,.137])
                coords = (.5+(abs(p.x)-center)/.038, p.y/.104)
            else:
                repeat = .17 if kind == 'cloth' else .26
                coords = (p[a]/repeat,p[b]/repeat)
            uv.data[i].uv = coords

"""The texture sheet of the pilot's gear: meshes, their places on the sheet, and its paint."""
import json

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import vehicles_surface as surface

# colour (linear), roughness, metal, what it is, how worn.
FINISHES = {
    'g-suit': ((.066, .076, .046), .88, 0, 'cloth', .8), 'vest': ((.060, .064, .043), .90, 0, 'mesh', .7),
    'pouch': ((.072, .076, .050), .86, 0, 'cordura', .9), 'float': ((.047, .054, .034), .72, 0, 'cloth', .8),
    'webbing': ((.098, .102, .066), .84, 0, 'web', .8), 'riser': ((.165, .172, .160), .86, 0, 'web', 1.),
    'strap': ((.024, .024, .025), .84, 0, 'web', .7), 'elastic': ((.026, .027, .028), .88, 0, 'web', .5),
    'zip': ((.040, .043, .030), .75, 0, 'zip', .6), 'cord': ((.028, .029, .030), .60, 0, 'plain', .4),
    'steel': ((.47, .47, .46), .30, 1, 'metal', .8), 'alloy': ((.62, .62, .61), .36, 1, 'metal', .8),
    'black metal': ((.030, .031, .032), .42, 0, 'coated', 1.), 'plastic': ((.028, .029, .031), .50, 0, 'plain', .6),
    'bead': ((.62, .40, .035), .45, 0, 'plain', .6), 'hose': ((.024, .025, .026), .52, 0, 'hose', .6),
    'shell': ((.235, .240, .232), .46, 0, 'shell', 1.), 'roll': ((.018, .018, .018), .62, 0, 'leather', .8),
    'liner': ((.040, .041, .042), .92, 0, 'foam', .3), 'trim': ((.020, .020, .021), .48, 0, 'plain', .5),
    'face piece': ((.030, .032, .032), .60, 0, 'rubber', .5), 'cover': ((.265, .270, .258), .44, 0, 'plain', .9),
    'knit': ((.022, .023, .024), .92, 0, 'cloth', .4),
    'badge': ((.050, .055, .040), .88, 0, 'badge', .4), 'tag': ((.030, .024, .019), .50, 0, 'leather', .6),
    'paper': ((.72, .71, .66), .88, 0, 'paper', .4),
}
NAMES = list(FINISHES)


def meshes(kit):
    """One object for each node of the kit, triangles, with what the sheet needs to know."""
    out = {}
    for name in kit.order[1:]:
        node = kit.nodes[name]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(p) for p in node['v']], [], node['f'])
        for layer, key in (('Sheet', 'uv'), ('Raw', 'raw')):
            mesh.uv_layers.new(name=layer).data.foreach_set('uv', [c for f in node[key] for p in f for c in p[:2]])
        for kind in ('finish', 'part'):
            mesh.attributes.new(kind, 'INT', 'FACE').data.foreach_set('value', [int(x) for x in node[kind]])
        mesh.attributes.new('group', 'INT', 'POINT').data.foreach_set('value', node['group'])
        mesh.attributes.new('bend', 'FLOAT', 'POINT').data.foreach_set('value', node['bend'])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        part = bm.faces.layers.int['part']
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f[part] not in kit.settled])
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f[part] in kit.turned])
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=.75)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        even = ob.modifiers.new('Even', 'WEIGHTED_NORMAL')
        even.keep_sharp = True
        even.mode = 'FACE_AREA_WITH_ANGLE'
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        ob.data.name = name
        out[name] = ob
    return out


def read(mesh, name, domain, wide, kind=np.float32, field='value'):
    data = np.empty(domain*wide, kind)
    mesh.attributes[name].data.foreach_get(field, data)
    return data.reshape(domain, wide) if wide > 1 else data


def pack(objects):
    """All islands of all objects on one sheet."""
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
        ob.data.uv_layers.active = ob.data.uv_layers['Sheet']
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=1.6/surface.SIDE, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')


def corners(mesh, layer=None):
    n = len(mesh.loops)
    if layer:
        data = np.empty(n*2, np.float32)
        mesh.uv_layers[layer].data.foreach_get('uv', data)
        return data.reshape(-1, 3, 2)
    points, index, normal = np.empty(len(mesh.vertices)*3, np.float32), np.empty(n, np.int32), np.empty(n*3, np.float32)
    mesh.vertices.foreach_get('co', points)
    mesh.loops.foreach_get('vertex_index', index)
    mesh.corner_normals.foreach_get('vector', normal)
    return points.reshape(-1, 3)[index].reshape(-1, 3, 3), normal.reshape(-1, 3, 3)


def bake(kit, objects, others, work, name):
    """Measure the gear with Cycles, shaded by the person who wears it."""
    pack(objects)
    where, normals, sheets, raws, info = [], [], [], [], []
    for i, ob in enumerate(objects):
        mesh = ob.data
        p, n = corners(mesh)
        uv, raw = corners(mesh, 'Sheet'), corners(mesh, 'Raw')
        count = len(p)
        area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        flat = surface.twice(uv)
        good = flat > 1e-12
        finish, part = (read(mesh, k, count, 1, np.int32) for k in ('finish', 'part'))
        size = np.sqrt(area/np.maximum(flat, 1e-12))
        for into, what in ((where, p), (normals, n), (sheets, uv), (raws, np.concatenate([raw, np.zeros((count, 3, 1), np.float32)], 2)),
                           (info, np.stack([finish+64*i, part, size], 1))):
            into.append(what[good])
    where, normals, sheets, raws, info = (np.concatenate(x) for x in (where, normals, sheets, raws, info))
    mesh = bpy.data.meshes.new('_target')
    mesh.from_pydata(where.reshape(-1, 3).tolist(), [], np.arange(len(where)*3).reshape(-1, 3).tolist())
    target = bpy.data.objects.new('_target', mesh)
    bpy.context.scene.collection.objects.link(target)
    mesh.uv_layers.new(name='Sheet').data.foreach_set('uv', sheets.ravel())
    mesh.attributes.new('info', 'FLOAT_VECTOR', 'FACE').data.foreach_set('vector', info.astype(np.float32).ravel())
    mesh.attributes.new('local', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', where.ravel())
    mesh.attributes.new('raw', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', raws.ravel())
    mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
    mesh.normals_split_custom_set(normals.reshape(-1, 3).tolist())
    for ob in others:
        shade = bpy.data.objects.new('_shade', ob.data)
        bpy.context.scene.collection.objects.link(shade)
    surface.bake(name, work, reach=(.012, .22), edges=(.0022, .0011), more=('raw',))
    for ob in [o for o in bpy.data.objects if o.name.startswith('_')]:
        bpy.data.objects.remove(ob)
    for ob in bpy.context.scene.objects:
        ob.hide_render = False
    size = [kit.size.get(i, (0, 0)) for i in range(kit.parts+1)]
    art = [{k: list(x) if isinstance(x, Vector) else x for k, x in a.items()} for a in kit.art]
    (work/f'{name}.json').write_text(json.dumps(dict(size=size, art=art, nodes=[o.name for o in objects])))
    print(f'# sheet: {surface.twice(sheets).sum()/2*100:.0f} % used, a texel is {np.median(info[:, 2])/surface.SIDE*1000:.2f} mm')


def paint(out, work, scans, name):
    """The gear's sheets. Blue of the last one: up to a half how much weave shows, above that metal."""
    s = surface.Sheet(name, work, scans)
    smooth, mix = surface.smooth, surface.mix
    raw = np.load(work/f'{name}_raw.npy')[s.used]
    x, y = raw[:, 0], raw[:, 1]
    size = np.array(s.text['size'], np.float32)
    wide, tall = size[s.part, 0], size[s.part, 1]
    table = [FINISHES[n] for n in NAMES]
    colour, rough, metal, wear = (np.array([t[i] for t in table], np.float32)[s.finish] for i in (0, 1, 2, 4))
    kinds = [t[3] for t in table]
    def of(*names):
        return np.isin(s.finish, [i for i, k in enumerate(kinds) if k in names])
    def named(*names):
        return np.isin(s.finish, [NAMES.index(n) for n in names])
    p, n = s.p, s.n
    height = np.zeros(len(p), np.float32)
    weave = np.zeros(len(p), np.float32)
    up = np.clip(n[:, 2], 0, 1)
    laid = wide > 0 # Shapes that know their own width.
    rim = np.where(laid, np.minimum(np.minimum(x, wide-x), np.minimum(y, tall-y)), 9.)
    side = np.where(laid, np.minimum(x, wide-x), 9.)
    fold = 1-np.abs(np.clip(s.cloud(.055, 31), -1, 1)) # Ridges of creased cloth.
    crease = 1-np.abs(np.clip(s.cloud(.022, 32), -1, 1))
    chips, hairs, dusty, streaks = s.scan('chips', .30), s.scan('hairs', .30), s.scan('dust', .30), s.scan('streaks', .30, own=False)
    grain = s.scan('rubber', .07)
    cloudy = np.clip(s.cloud(.16, 1), -1.5, 1.5)
    tone = 1+.16*(s.dice[s.part]-.5)

    # -- cloth: creases, double rows of stitches along the rims, faded where the sun and hands reach
    cloth = of('cloth', 'mesh', 'cordura')
    soft = named('g-suit')*1.+named('float')*1.1+named('vest')*.7+named('pouch')*.55+named('knit')*.4
    height += soft*(fold**3*.0011+crease**4*.0005)
    weave += np.where(named('knit'), .8, np.where(named('pouch'), 1., .85))*cloth
    def stitches(where, offset, long=.0034):
        run = np.where(np.abs(side-offset) < np.abs(np.minimum(y, tall-y)-offset), y, x)
        return where*smooth(np.abs(rim-offset), .0010, .0004)*smooth(np.abs((run/long) % 1-.5), .42, .30)
    seams = cloth & laid & ~named('knit')
    rows = stitches(seams, .0062)+stitches(seams & named('g-suit', 'vest'), .0098)
    puckered = seams*np.exp(-((rim-.0062)/.0030)**2)
    height += puckered*(-.0007+.0004*np.sin(np.where(side < rim+1e-5, y, x)*900+cloudy*2))
    binding = named('vest', 'pouch')*laid*smooth(rim, .0048, .0040)
    colour = mix(colour, np.array([.088, .092, .062], np.float32), binding*.8)
    height += binding*.0004
    colour = mix(colour, np.array([.16, .165, .115], np.float32), rows*.8)
    height += rows*.0003
    # The lacing cover and the zip of the G-suit's legs.
    lace = named('g-suit')*laid*(wide > .3)
    zipper = lace*smooth(np.minimum(x, wide-x), .0050, .0035)
    colour = mix(colour, np.array([.030, .031, .028], np.float32), zipper*.8)
    # The zip in front: brass teeth between its tapes.
    front = of('zip')
    teeth = front*smooth(np.abs(x-wide/2), .0034, .0026)
    tooth = smooth(np.abs((y/.0032+.5*(x > wide/2)) % 1-.5), .18, .30)
    colour = mix(colour, np.array([.42, .33, .17], np.float32)*(.25+.75*tooth)[:, None], teeth)
    metal, rough, height = mix(metal, tooth, teeth), mix(rough, .38, teeth), height+teeth*tooth*.0005
    weave += front*(1-teeth)*.6

    # -- webbing: lines along it, a ladder of ribs, box stitches near the ends
    web = of('web')
    weave += web*1.
    ribs = web*(.5+.5*np.cos(y*2*np.pi/.0031))
    height += ribs*.00018
    lines = web*smooth(np.abs(side-np.maximum(wide*.22, .003)), .0014, .0006)
    colour = colour*(1-.22*lines*(wide > .02))[:, None]
    end = np.minimum(y, tall-y)
    box = web*(wide > .03)*laid*(end < .062)*(end > .010)
    a, b = (side-.005)/np.maximum(wide-.010, .01), (end-.012)/.046
    full = (x-.005)/np.maximum(wide-.010, .01)
    cross = smooth(np.minimum(np.abs(full-b), np.abs(1-full-b)), .035, .018)*(b > 0)*(b < 1)
    frame = smooth(np.minimum(np.abs(a), np.minimum(np.abs(b), np.abs(b-1))), .030, .014)*(b > -.03)*(b < 1.03)
    sewn = box*np.clip(cross+frame, 0, 1)*smooth(np.abs((end/.0036) % 1-.5), .45, .30)
    colour = mix(colour, colour*1.9+.02, sewn*.7)
    height -= sewn*.0003
    fuzz = web*smooth(side, .0030, .0006)
    colour = mix(colour, colour*1.45+.012, fuzz*(.4+.4*dusty)*.8)

    # -- faded and soiled cloth
    fabric = np.clip(weave, 0, 1)
    colour = colour*(tone*(1+.10*cloudy))[:, None]
    grey = colour.mean(1, keepdims=True)
    colour = mix(colour, grey*1.35+.006, fabric*np.clip(.10+.22*up+.18*s.edge+.25*smooth(fold, .75, 1.)*soft, 0, .6)*wear)
    dirty = fabric*np.clip(smooth(streaks+.5*dusty, .25, .8)*.30+.25*(1-s.near), 0, .5)
    colour = mix(colour, colour*np.array([.55, .50, .44], np.float32), dirty)

    # -- metal and plastic
    metals = of('metal')
    bright = s.edge*metals
    marks = s.scan('brushed', .10)
    rough = rough+metals*(.30*marks+.10*cloudy-.08*bright)
    colour = colour*(1-metals*(.45*(1-s.near)+.12*marks))[:, None]
    coated = of('coated')
    bare = coated*smooth(s.edge*(.62+.6*chips)+.16*cloudy, .42, .62)*wear
    colour, metal, rough = mix(colour, np.array([.42, .42, .41], np.float32), bare), np.maximum(metal, bare), mix(rough, .34, bare)
    plain = of('plain')
    scuffed = plain*wear*smooth(s.edge*.55+chips*.8+hairs*.35, .55, .95)
    colour = mix(colour, colour*1.5+.022, scuffed*.6)
    rough = rough+plain*(.10*cloudy+.12*(s.scan('smear', .2)-.25))
    height += plain*(grain-.5)*.00006

    # -- the hard mask: a grey shell with hair cracks and rubbed corners
    cover = named('cover')
    colour = mix(colour, colour*np.array([.72, .68, .62], np.float32), cover*np.clip(.9*(1-s.near)+.35*smooth(streaks+.4*dusty, .3, .9), 0, .8))
    colour = mix(colour, np.array([.16, .16, .155], np.float32), cover*smooth(hairs+.4*chips, .55, .9)*.55)

    # -- hose: soot between the ribs, polished on them
    hose = of('hose')
    ridge = hose*smooth(s.near, .45, .85)
    colour = mix(colour, colour*1.7+.006, ridge*(.35+.4*dusty))
    rough = rough-ridge*.08+hose*(1-ridge)*.2
    height += hose*(grain-.5)*.00012

    # -- painted shell: matt grey with broken bands, scratched down to white and dark
    shell = of('shell')
    q = p-np.array([0, .046, .378], np.float32)
    turn = np.arctan2(q[:, 0], q[:, 1])
    wobble = .10*s.cloud(.16, 41)+.05*s.cloud(.05, 42)
    band = np.sin(turn*2.1+.9+q[:, 2]*7.5+wobble*4)
    brown = shell*smooth(band, .42, .50)
    light = shell*smooth(-band, .55, .63)
    colour = mix(colour, np.array([.150, .132, .108], np.float32), brown)
    colour = mix(colour, np.array([.330, .328, .305], np.float32), light)
    line = shell*np.exp(-((np.abs(band-.46)/.05)**2))+shell*np.exp(-((np.abs(-band-.59)/.05)**2))
    height -= line*.00005
    worn = shell*smooth(chips*.95+s.edge*.55+.18*np.clip(cloudy, -1, 1)+.20*up, .62, .92)
    colour = mix(colour, np.array([.50, .50, .47], np.float32), worn*.75)
    scratched = shell*smooth(hairs+.25*dusty, .42, .75)
    colour = mix(colour, colour*1.6+.03, scratched*.65)
    rough = rough+shell*(.12*cloudy*.5+.18*worn+.16*(s.scan('smear', .25)-.25)-.06*scratched)
    film = shell*np.clip(.55*(1-s.near)+.25*smooth(streaks, .2, .7)*(1-up)+.10*dusty, 0, .6)
    colour = mix(colour, np.array([.070, .062, .050], np.float32), film)
    height += shell*(.00005*s.cloud(.012, 43)-.00006*worn)

    # -- leather, rubber, foam, badges
    leather = of('leather')
    height += leather*((grain-.5)*.00035+crease**4*.00025)
    colour = mix(colour, colour*2.3+.012, leather*np.clip(s.edge*.5+smooth(chips+.3*dusty, .4, .9)*.6, 0, .7))
    rubber = of('rubber')
    height += rubber*(grain-.5)*.00012
    colour = mix(colour, colour*1.8+.01, rubber*np.clip(.2+.5*dusty, 0, .6))
    height += of('foam')*(grain-.5)*.0006
    badge = of('badge')
    weave += badge*.9
    fibres = badge*smooth(rim, .0035, .0022)
    height += badge*(np.sin(p[:, 2]*2*np.pi/.0011)*.00004)+fibres*.0006
    painted(s, work, colour, rough, height)
    paper = of('paper')
    colour = mix(colour, colour*np.array([.80, .74, .62], np.float32), paper*np.clip(.20+.5*smooth(streaks+.3*dusty, .2, .8), 0, .6))
    height += paper*fold**4*.0004

    # -- dirt in the corners and dust on top
    corner = smooth(1-s.near, .25, .95)
    colour = colour*(1-.34*corner*(1-metals))[:, None]
    settled = np.clip(up-.35, 0, 1)*(.10+.20*smooth(dusty, .1, .6))*(~metals)*np.where(shell, .6, 1)
    colour = mix(colour, np.array([.17, .155, .13], np.float32), settled*.6)
    rough = np.where(metals, rough, np.maximum(rough, .22))
    height *= .8
    s.weave = np.where(metal > .5, .5+.5*metal, .46*np.clip(weave, 0, 1))
    surface.save(name, s, out, colour, np.clip(rough, .05, 1), s.weave, height)


def painted(s, work, colour, rough, height):
    """Artwork on badges, tag and card, and the marks on the shell."""
    import art
    import vehicles_art
    pictures = art.pictures()
    files = vehicles_art.draw(dict.fromkeys(a['picture'] for a in s.text['art']), work, 5000, pictures)
    for a in s.text['art']:
        at, right, up = (np.array(a[k], np.float32) for k in ('at', 'right', 'up'))
        out = np.cross(right, up)
        here = np.flatnonzero(s.finish == NAMES.index(a['only']))
        q = s.p[here]-at
        u, v, w = q@right/a['size'][0]+.5, q@up/a['size'][1]+.5, q@out
        ok = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (np.abs(w) < a['depth']) & (s.n[here]@out > .1)
        here, u, v = here[ok], u[ok], v[ok]
        picture = surface.Scan(files[a['picture']], wrap=False, alpha=True)
        got = picture.at(u, v, float(np.median(s.texel[here]))/max(a['size'])*.7)
        alpha = got[:, 3]
        ink = got[:, :3]/np.maximum(alpha, 1e-3)[:, None]
        colour[here] = surface.mix(colour[here], ink*.85+.008, alpha*.94)
        if a['only'] in ('badge', 'tag'):
            level = ink.mean(1)
            height[here] += alpha*np.where(level > .16, .0004, 0)

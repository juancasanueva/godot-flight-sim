"""Build the ground crew of the hangar from scanned people.

blender -b --factory-startup -P models/hangar/crew.py -- ROCKETBOX SCANS [part ...]

ROCKETBOX is a folder with the needed files of the Microsoft Rocketbox avatars
(MIT licence), in the layout of that repository. SCANS holds the CC0 models
ratchet_wrench, flathead_screwdriver and clipboard, one folder each with
model.gltf. Without parts everything is built: the five roles and "kit".
Writes models and textures to models/hangar/crew/.
"""
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError('Run in a new background Blender process.')

ARGS = sys.argv[sys.argv.index('--')+1:]
PEOPLE = Path(ARGS[0])/'Assets/Avatars/Professions'
MOTION = Path(ARGS[0])/'Assets/Animations/all_animations_max_motextr_static'
SCANS = Path(ARGS[1]) if len(ARGS) > 1 else None # Only for the tools; models/pilot does without.
OUT = Path(__file__).resolve().parent/'crew'
SIZE = 2048

# Colours are linear reflectance. Real cloth, even a dark one, stays above .03.
NAVY = (.038, .052, .088)
OLIVE = (.082, .088, .050)
GREY = (.105, .112, .120)
SLATE = (.052, .066, .078)
LIME = (.58, .74, .055)
ORANGE = (.80, .165, .022)
ROLES = {
    'marshaller': dict(scan='Male_08', cloth=NAVY, vest=LIME, shirt=(.26, .27, .28), boots=.36,
        grease=.35, back='MARSHALLER', clip='m_idle_neutral_02', cut=(20, 440), shell=(.55, .10, .012)),
    'inspector': dict(scan='Female_01', cloth=GREY, vest=ORANGE, shirt=(.10, .12, .17), boots=.35,
        grease=.15, back='INSPECTOR', clip='f_idle_neutral_01', cut=(20, 440), shell=(.03, .033, .036),
        glasses=True),
    'mechanic': dict(scan='Male_03', cloth=OLIVE, shirt=(.09, .10, .07), boots=.4, grease=1.0,
        clip='m_sit_chair_breathe_01', cut=(10, 370), shell=(.035, .06, .03), headlamp=True, forehead=.7825),
    'driver': dict(scan='Male_02', cloth=SLATE, shirt=(.30, .30, .29), boots=.6, grease=.3,
        clip='m_sit_chair_idle_look_around', cut=(5, 255), shell=(.50, .36, .02), cap=(.045, .055, .080)),
    'fitter': dict(scan='Male_06', cloth=GREY, shirt=(.045, .055, .075), boots=.45, grease=.7,
        clip='m_work_table', cut=(60, 285), shell=(.20, .022, .018), glasses=True, forehead=.7825),
}


# ---------------------------------------------------------------- pictures

def step(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def linear(c):
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def encoded(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)


def read(path, size=None):
    """Raw 0..1 values, RGB, first row at the bottom like the UV space."""
    picture = bpy.data.images.load(str(path))
    if size and picture.size[0] != size:
        picture.scale(size, size)
    w, h = picture.size
    data = np.empty(w*h*4, np.float32)
    picture.pixels.foreach_get(data)
    bpy.data.images.remove(picture)
    return data.reshape(h, w, 4)[:, :, :3]


def write(name, rgb, quality):
    h, w = rgb.shape[:2]
    data = np.ones((h, w, 4), np.float32)
    data[:, :, :3] = np.clip(rgb, 0, 1)
    picture = bpy.data.images.new(name, w, h)
    picture.colorspace_settings.name = 'Non-Color'
    picture.pixels.foreach_set(data.ravel())
    picture.filepath_raw = str(OUT/f'{name}.webp')
    picture.file_format = 'WEBP'
    picture.save(quality=quality)
    bpy.data.images.remove(picture)


def half(a):
    return (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4


def blur(a, n):
    """Box filter, three times: close to a Gaussian of sigma n."""
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0)]*a.ndim
            pad[axis] = (n+1, n)
            total = np.cumsum(np.pad(a, pad, 'edge'), axis, dtype=np.float64)
            a = np.take(total, range(2*n+1, total.shape[axis]), axis)-np.take(total, range(total.shape[axis]-2*n-1), axis)
            a = (a/(2*n+1)).astype(np.float32)
    return a


def noise(points, scale, seed):
    """Smooth value noise in space, so that stains run across the seams of the texture."""
    lattice = np.random.default_rng(seed).random((32, 32, 32), np.float32)
    q = points*scale
    base = np.floor(q)
    f = q-base
    f = f*f*(3-2*f)
    i = base.astype(np.int32)
    out = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = (f[..., 0] if x else 1-f[..., 0])*(f[..., 1] if y else 1-f[..., 1])*(f[..., 2] if z else 1-f[..., 2])
                out = out+w*lattice[(i[..., 0]+x) & 31, (i[..., 1]+y) & 31, (i[..., 2]+z) & 31]
    return out


def clouds(points, scale, seed):
    points = points[::2, ::2] # Two millimetres are fine enough for stains.
    fog = (noise(points, scale, seed)*4+noise(points, scale*2.1, seed+1)*2+noise(points, scale*4.3, seed+2))/7
    return blur(fog.repeat(2, 0).repeat(2, 1), 1)


def raster(uv, values, size, bleed=6):
    """Paint per-corner values of triangles into a texture. Returns the picture and its coverage."""
    out = np.zeros((size, size, values.shape[2]), np.float32)
    seen = np.zeros((size, size), bool)
    for t, v in zip(uv*size-.5, values):
        lo = np.maximum(np.floor(t.min(0)).astype(int), 0)
        hi = np.minimum(np.ceil(t.max(0)).astype(int)+1, size)
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        d = (t[1, 1]-t[2, 1])*(t[0, 0]-t[2, 0])+(t[2, 0]-t[1, 0])*(t[0, 1]-t[2, 1])
        if abs(d) < 1e-9:
            continue
        a = ((t[1, 1]-t[2, 1])*(x-t[2, 0])+(t[2, 0]-t[1, 0])*(y-t[2, 1]))/d
        b = ((t[2, 1]-t[0, 1])*(x-t[2, 0])+(t[0, 0]-t[2, 0])*(y-t[2, 1]))/d
        c = 1-a-b
        inside = (a > -.02) & (b > -.02) & (c > -.02)
        block = out[lo[1]:hi[1], lo[0]:hi[0]]
        block[inside] = (a[..., None]*v[0]+b[..., None]*v[1]+c[..., None]*v[2])[inside]
        seen[lo[1]:hi[1], lo[0]:hi[0]] |= inside
    for _ in range(bleed): # Bleed over the border of the islands for the mipmaps.
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            other = np.roll(seen, by, axis) & ~seen
            out[other] = np.roll(out, by, axis)[other]
            seen |= other
    return out, seen


def lettering(text, width):
    """Coverage of a printed word, as a function of metres from its centre."""
    curve = bpy.data.curves.new('word', 'FONT')
    curve.body = text
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    curve.offset = .006
    curve.space_character = 1.12
    word = bpy.data.objects.new('word', curve)
    bpy.context.scene.collection.objects.link(word)
    bpy.context.view_layer.update()
    mesh = word.to_mesh()
    mesh.calc_loop_triangles()
    points = np.array([v.co.xy for v in mesh.vertices], np.float32)
    points *= .92/np.ptp(points[:, 0])
    triangles = points[np.array([t.vertices for t in mesh.loop_triangles])]
    word.to_mesh_clear()
    bpy.data.objects.remove(word)
    print_, _ = raster(triangles+.5, np.ones((*triangles.shape[:2], 1), np.float32), 1024, 0)
    print_ = blur(print_[:, :, 0], 1)

    def look(x, z):
        i = ((x/width+.5)*1024).astype(np.int32)
        j = ((z/width+.5)*1024).astype(np.int32)
        inside = (i >= 0) & (i < 1024) & (j >= 0) & (j < 1024)
        return np.where(inside, print_[np.clip(j, 0, 1023), np.clip(i, 0, 1023)], 0)
    return look


def cloth_tile():
    """Twill, 32 threads across a tile that repeats: slope in red and green, height in blue."""
    n = 512
    v, u = np.mgrid[0:n, 0:n]/n
    threads = 32
    warp, weft = u*threads, v*threads
    over = ((np.floor(warp)+np.floor(weft)).astype(int) % 4) < 2
    a, b = np.abs(warp % 1-.5)*2, np.abs(weft % 1-.5)*2
    rng = np.random.default_rng(8)
    uneven = blur(np.tile(rng.random((n, n), np.float32), (1, 1)), 3)
    uneven = (uneven-uneven.mean())/uneven.std()
    fibre = rng.random((n, n), np.float32)
    yarn = np.where(over, (1-a**2.2)*(1-.35*b**2), (1-b**2.2)*(1-.35*a**2)*.86)
    height = blur((yarn+.10*uneven+.16*fibre).astype(np.float32), 1)
    dx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*1.5
    dy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*1.5
    level = np.clip((height-height.min())/np.ptp(height), 0, 1)
    write('cloth', np.dstack((.5-dx*.5, .5-dy*.5, level)), 90)


# ---------------------------------------------------------------- the person

def select(*objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def person(scan):
    """The scan in metres, at the origin, without its construction helmet."""
    path = PEOPLE/f'Construction_{scan}/Export/Construction_{scan}.fbx'
    bpy.ops.import_scene.fbx(filepath=str(path))
    skeleton = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
    for o in (skeleton, body):
        o.animation_data_clear()
    world = body.matrix_world.copy()
    body.parent = None
    body.matrix_world = world
    for o in (body, skeleton):
        select(o)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.context.scene.objects):
        if o not in (body, skeleton):
            bpy.data.objects.remove(o)
    slots = [s.material.name.split('_')[1] for s in body.material_slots]
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if slots[f.material_index] == 'helmet'], context='FACES')
    mesh.to_mesh(body.data)
    mesh.free()
    unused = slots.index('helmet')
    index = np.empty(len(body.data.polygons), np.int32)
    body.data.polygons.foreach_get('material_index', index)
    body.data.materials.pop(index=unused)
    body.data.polygons.foreach_set('material_index', np.where(index > unused, index-1, index))
    slots.pop(unused)
    return skeleton, body, slots


def settle_bones(skeleton, body):
    """Keep eyes and lids; the rest of the face moves with the head."""
    keep = ('Eye', 'EyeBlink')
    face = [b.name for b in skeleton.data.bones['Bip01 Head'].children_recursive
            if not b.name.endswith('REye') and not b.name.endswith('LEye') and keep[1] not in b.name]
    index = {body.vertex_groups[n].index for n in face if n in body.vertex_groups}
    head = body.vertex_groups['Bip01 Head']
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in index)
        if w:
            head.add([v.index], w, 'ADD')
    for n in face:
        if n in body.vertex_groups:
            body.vertex_groups.remove(body.vertex_groups[n])
    select(skeleton)
    bpy.ops.object.mode_set(mode='EDIT')
    for n in face:
        skeleton.data.edit_bones.remove(skeleton.data.edit_bones[n])
    bpy.ops.object.mode_set(mode='OBJECT')


def corners(body, slot):
    """UV and rest position of the corners of all triangles of one material."""
    mesh = body.data
    mesh.calc_loop_triangles()
    uv = np.empty(len(mesh.loops)*2, np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)
    points = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', points)
    points = points.reshape(-1, 3)
    chosen = [t for t in mesh.loop_triangles if t.material_index == slot]
    return uv[np.array([t.loops for t in chosen])], points[np.array([t.vertices for t in chosen])]


def refine(body):
    """One subdivision whose surface still passes through the scanned points.

    Plain subdivision shrinks noses and fingers, so the cage is moved out by
    the error until the smooth surface meets the original points again.
    """
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.join_triangles(mesh, faces=mesh.faces[:], cmp_uvs=True, cmp_materials=True,
        angle_face_threshold=radians(38), angle_shape_threshold=radians(42))
    mesh.to_mesh(body.data)
    mesh.free()
    count = len(body.data.vertices)
    goal = np.empty(count*3, np.float32)
    body.data.vertices.foreach_get('co', goal)
    armature = next(m for m in body.modifiers if m.type == 'ARMATURE')
    armature.show_viewport = False
    smooth = body.modifiers.new('smooth', 'SUBSURF')
    smooth.levels = 1
    smooth.boundary_smooth = 'ALL'
    smooth.uv_smooth = 'PRESERVE_BOUNDARIES'
    cage = goal.copy()
    for _ in range(4):
        body.data.vertices.foreach_set('co', cage)
        body.data.update()
        bpy.context.view_layer.update()
        done = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        now = np.empty(len(done.vertices)*3, np.float32)
        done.vertices.foreach_get('co', now)
        cage += .75*(goal-now[:count*3])
    body.data.vertices.foreach_set('co', cage)
    select(body)
    while body.modifiers[0] != smooth:
        bpy.ops.object.modifier_move_up(modifier=smooth.name)
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    next(m for m in body.modifiers if m.type == 'ARMATURE').show_viewport = True
    if 'custom_normal' in body.data.attributes:
        body.data.attributes.remove(body.data.attributes['custom_normal'])
    body.data.shade_smooth()


def occlusion(body, slots):
    """Ambient occlusion of the standing figure, one 1024 picture per material."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.render.bake.margin = 6
    if not scene.world:
        scene.world = bpy.data.worlds.new('sky')
    scene.world.light_settings.distance = .25
    pictures = []
    for i, slot in enumerate(body.material_slots):
        slot.material = bpy.data.materials.new(slots[i])
        slot.material.use_nodes = True
        node = slot.material.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.new('ao_'+slots[i], 1024, 1024, float_buffer=True)
        node.image.generated_color = (1, 1, 1, 1)
        slot.material.node_tree.nodes.active = node
        pictures.append(node.image)
    select(body)
    bpy.ops.object.bake(type='AO')
    out = {}
    for name, picture in zip(slots, pictures):
        data = np.empty(1024*1024*4, np.float32)
        picture.pixels.foreach_get(data)
        out[name] = blur(data.reshape(1024, 1024, 4)[:, :, 0], 2)
    return out


# ---------------------------------------------------------------- surfaces

def dress(role, look, body, slots, skeleton, shade):
    """Colour, normal and roughness of the clothes and hands."""
    source = PEOPLE/f"Construction_{look['scan']}/Textures"
    prefix = next(source.glob('*_body_color.tga')).name.split('_')[0]
    raw = read(source/f'{prefix}_body_color.tga')
    shine = read(source/f'{prefix}_body_specular.tga')[:, :, 0]
    colour = linear(raw)
    r, g, b = raw[..., 0], raw[..., 1], raw[..., 2]
    top = raw.max(2)
    at, seen = raster(*corners(body, slots.index('body')), SIZE)
    x, y, z = at[..., 0], at[..., 1], at[..., 2]
    joint = {n: skeleton.data.bones['Bip01 '+n].head_local for n in
        ('L Hand', 'R Hand', 'L Calf', 'R Calf', 'L Foot', 'R Foot', 'L Forearm', 'R Forearm', 'Pelvis', 'Neck', 'L Finger2')}
    chroma = top-raw.min(2)

    cloth = step(.10, .30, (b-r)/np.maximum(top, .06))*step(.0, .04, chroma)
    tag = step(1.9, 2.6, r/np.maximum(g, .02))*step(.25, .35, r)*(z > .5)*(np.abs(x) < .4)*seen
    tag = np.clip(blur(tag.astype(np.float32), 3)*3, 0, 1)
    tape = step(.52, .62, shine)*(z > .8)*(np.abs(x) < .30) if 'vest' in look else np.zeros_like(r)
    hivis = np.zeros_like(r)
    if 'vest' in look:
        hivis = step(.42, .60, chroma/np.maximum(top, .05))*step(.74, .80, g/np.maximum(r, .02))*step(.35, .45, r)
        hivis *= (1-cloth)*(1-tape)
    wrist = np.minimum(*(np.linalg.norm(at-np.array(joint[s+' Hand']), axis=2) for s in 'LR'))
    arm = joint['L Hand']-joint['L Finger2']
    hands = seen & (np.abs(x) > abs(joint['L Hand'].x)-.02) & (z < joint['L Hand'].z+.10) & (cloth < .5)
    boots = seen & (z < joint['L Foot'].z+.05) & (np.abs(x) < .35) & (cloth < .5)
    shirt = seen & (z > joint['Pelvis'].z+.12) & (cloth < .3) & (chroma < .22) & (tape < .3) & (hivis < .3) & (tag < .2) & (np.abs(x) < .2)
    shirt = blur((shirt & (g > .30)).astype(np.float32), 1)

    # Photographed folds stay: only the ratio to the average brightness is kept.
    light = colour@np.array((.2, .5, .3), np.float32)
    def dye(mask, hue, contrast):
        middle = np.median(light[(mask > .6) & seen])
        ratio = np.clip(light/middle, .12, 2.6)**contrast
        return np.array(hue, np.float32)*ratio[..., None]
    mix = lambda base, other, m: base+(other-base)*m[..., None]
    faded = clouds(at, 9, 3)
    fabric = dye(np.maximum(cloth, 0), look['cloth'], .95)
    grey = fabric.mean(2, keepdims=True)
    # Sun and washing bleach the cloth unevenly.
    fabric = (fabric+(grey*1.15-fabric)*(.10+.35*step(.42, .68, faded))[..., None])*(.86+.32*faded)[..., None]
    out = mix(colour, fabric, np.maximum(cloth, tag))
    if 'vest' in look:
        out = mix(out, dye(hivis, look['vest'], .8), hivis)
        # Glass bead tape: a fine lattice on silver grey, creased and dull in places.
        u, v = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
        lattice = .90+.10*(((u+v)//3 % 2) ^ ((u-v)//3 % 2))
        crease = clouds(at, 38, 11)
        out = mix(out, np.array((.46, .47, .48), np.float32)*(lattice*(.72+.5*crease))[..., None], tape)
        word = lettering(look['back'], .27)
        print_ = word(-x, z-1.335)*(y > .03)*hivis*seen
        out = mix(out, np.full(3, .035, np.float32)*(1+faded)[..., None], print_*(.80+.2*step(.3, .5, crease)))
    if shirt.max() > .5:
        out = mix(out, dye(shirt, look['shirt'], 1), shirt)
    # The radio carries a brand: only its dark plastic stays.
    radio = seen & (z > 1.2) & (light < .06) & (cloth < .3)
    if 'vest' in look:
        region = np.zeros_like(seen)
        region[:int(.15*SIZE), int(.40*SIZE):int(.62*SIZE)] = True
        out[region] = np.minimum(out[region], .022)+.012
    hide = out*np.array((.62, .50, .40), np.float32)*look['boots']*1.6
    if 'polish' in look: # Black leather.
        hide = out.mean(2, keepdims=True)*np.array(look['polish'], np.float32)
    out = mix(out, hide, blur(boots.astype(np.float32), 1))

    # Grease where a mechanic wipes, kneels and sits.
    fine, blot = clouds(at, 60, 21), clouds(at, 17, 31)
    where = np.zeros_like(r)
    for s in 'LR':
        knee, hand, foot = joint[s+' Calf'], joint[s+' Hand'], joint[s+' Foot']
        side = np.sign(knee.x)
        d = ((x-knee.x)/.085)**2+((z-knee.z-.01)/.13)**2+(np.maximum(y+.03, 0)/.03)**2
        where = np.maximum(where, np.exp(-d))
        d = np.linalg.norm(at-np.array(hand), axis=2)
        where = np.maximum(where, .8*np.exp(-(d/.085)**2))
        # Wiped fingers on the thigh.
        d = ((x-side*.17)/.05)**2+((z-.74)/.09)**2+(np.minimum(y+.02, 0)/.10)**2
        where = np.maximum(where, .75*np.exp(-d))
        d = ((z-foot.z-.01)/.07)**2
        where = np.maximum(where, .7*np.exp(-d)*(np.abs(x) < .35))
    seat = ((np.abs(x)-.085)/.075)**2+((z-.86)/.09)**2+(np.maximum(.04-y, 0)/.03)**2
    where = np.maximum(where, .8*np.exp(-seat))
    belly = (x/.13)**2+((z-1.12)/.13)**2+(np.maximum(y+.06, 0)/.03)**2
    where = np.maximum(where, .45*np.exp(-belly))
    stain = where*step(.36, .62, blot*.65+fine*.45)+.35*step(.63, .74, blot)*step(.4, .6, fine)
    stain = np.clip(stain*look['grease'], 0, 1)*seen
    dust = step(.45, .75, clouds(at, 24, 41))*step(.55, .10, z)*.30*seen
    keep = np.maximum(np.maximum(cloth, hivis), np.maximum(tape, shirt))
    out = mix(out, out*np.array((.42, .38, .34), np.float32)+.004, stain*.72*keep)
    out = mix(out, np.full_like(out, .16)*np.array((1.05, 1, .92), np.float32), dust*keep)
    skin = hands & (np.abs(r/np.maximum(g, .02)-1.45) < .40)
    skin = blur(skin.astype(np.float32), 1) if 'vest' not in look else np.zeros_like(r)
    grime = step(.40, .62, fine)*look['grease']
    out = mix(out, out*np.array((.50, .46, .43), np.float32), skin*grime*.75)
    gloves = blur(hands.astype(np.float32), 1) if 'vest' in look or 'gloves' in look else np.zeros_like(r)
    if 'gloves' in look:
        # Bare hands of the scan become gloves: cloth on the dark back of the hand, leather on the pale palm.
        back, palm = look['gloves']
        leather = blur(step(.16, .24, light), 3)[..., None]
        assert (hands & (leather[..., 0] > .8)).any() and (hands & (leather[..., 0] < .2)).any(), 'back and palm look alike'
        inside = np.median(light[hands & (leather[..., 0] > .8)])
        ratio = np.where(leather > .5, np.clip(light/inside, .5, 1.3)[..., None], np.clip(light/np.median(light[hands & (leather[..., 0] < .2)]), .5, 1.25)[..., None])
        out = mix(out, (np.array(back, np.float32)*(1-leather)+np.array(palm, np.float32)*leather)*ratio**.45, gloves)
        skin = np.zeros_like(r)
    out = mix(out, out*np.array((.62, .60, .58), np.float32), gloves*step(.35, .6, fine))
    scuff = step(.60, .75, clouds(at, 90, 51))*boots*(y < 0)
    out = mix(out, np.full_like(out, .22), scuff*(.15 if 'polish' in look else .55))

    rough = .84-.10*step(.3, 1.5, light/np.maximum(np.median(light[cloth > .6]), 1e-4))
    rough = rough+(.70-rough)*np.maximum(hivis, 0)
    rough = rough+(.36+.22*fine-rough)*tape
    rough = rough+(.56+.12*fine-rough)*np.maximum(boots*1., region if 'vest' in look else 0)
    rough = rough+(.50+.18*fine-rough)*np.maximum(skin, 0)
    rough = rough+(.62-rough)*gloves
    rough = rough-.26*stain*step(.5, .7, blot)
    metal_like = step(.32, .5, shine)*(1-tape)*(cloth < .4)*(1-hivis)*(1-skin)*(1-gloves)*seen*(1-shirt)
    rough = rough+(.38-rough)*metal_like
    weave = np.clip(cloth+.45*hivis+.45*shirt, 0, 1)*(1-tape)*(1-boots)*(1-metal_like)
    weave = np.maximum(weave, .5*gloves)
    ao = shade['body']
    orm = np.dstack((ao, half(rough.astype(np.float32)), half(weave.astype(np.float32))))
    write(f'{role}_body', encoded(out), 86)
    relief = read(source/f'{prefix}_body_normal.tga')
    if 'gloves' in look: # Nails and wrinkles do not show through.
        relief = mix(relief, blur(relief, 5), .75*gloves)
    write(f'{role}_body_normal', relief, 88)
    write(f'{role}_body_orm', orm, 88)
    return prefix, source


def face(role, look, prefix, source, body, slots, shade):
    raw = read(source/f'{prefix}_head_color.tga')
    shine = read(source/f'{prefix}_head_specular.tga')[:, :, 0]
    colour = linear(raw)
    if 'forehead' in look:
        # The scan was shaded where the helmet sat. Bring that skin back to the brow's colour.
        row = int(look['forehead']*SIZE)
        a, b_ = int(.42*SIZE), int(.58*SIZE)
        below = np.median(colour[row-46:row-14, a:b_], axis=(0, 1))
        above = np.median(colour[row+14:row+46, a:b_], axis=(0, 1))
        gain = below/above
        height = np.arange(SIZE)[:, None]
        across = np.arange(SIZE)[None, :]/SIZE
        skin = step(.10, .22, raw[..., 0])*step(1.12, 1.22, raw[..., 0]/np.maximum(raw[..., 2], .02))
        m = step(row-7, row+7, height)*step(.30, .34, across)*step(.70, .66, across)*blur(skin, 2)
        colour = colour*(1+(gain-1)*m[..., None])
        print(f'# {role} forehead gain', gain.round(2))
    v, u = np.mgrid[0:SIZE, 0:SIZE]/SIZE
    eye = ((u-.27)**2+(v-.07)**2 < .075**2) & (u > .19)
    r, g, b = raw[..., 0], raw[..., 1], raw[..., 2]
    # The white of an eye is far from white.
    ball = eye & (raw.max(2)-raw.min(2) < .25) & (g > .45)
    colour = np.where((ball)[..., None], colour*np.array((.80, .74, .70)), colour)
    # Between the lips only a dark line should show.
    colour = np.where(((u < .235) & (v < .41) & ~eye)[..., None], colour*.22, colour)
    grain = clouds(np.dstack((u, v, np.zeros_like(u)))*8, 9, 5)
    rough = np.clip(.63-.42*(shine-np.median(shine[(v > .55)])), .46, .74)+.10*(grain-.5)
    # Dark hair is matte beside skin.
    rough = np.maximum(rough, .74*step(.38, .22, raw.max(2)))
    lips = step(.0, .1, r-g)*step(1.28, 1.5, r/np.maximum(g, .02))
    lips = lips*(np.abs(u-.5) < .06)*(np.abs(v-.595) < .03)
    rough = rough-.12*lips
    rough = np.where(eye, .07, rough)
    orm = np.dstack((shade['head'], half(rough.astype(np.float32)), np.zeros((1024, 1024), np.float32)))
    write(f'{role}_head', encoded(colour), 88)
    write(f'{role}_head_normal', half(read(source/f'{prefix}_head_normal.tga')), 90)
    write(f'{role}_head_orm', orm, 88)


def tools(role, prefix, source, shade):
    colour = linear(read(source/f'{prefix}_tools_color.tga', 1024))
    grey = colour.mean(2, keepdims=True)
    # Leather that has seen some years.
    out = (colour*.45+grey*.30)*np.array((.92, .80, .70))
    shine = read(source/f'{prefix}_tools_specular.tga', 1024)[:, :, 0]
    rough = np.clip(.74-.45*shine, .3, .8)
    write(f'{role}_tools', encoded(out), 86)
    write(f'{role}_tools_normal', read(source/f'{prefix}_tools_normal.tga', 1024), 88)
    write(f'{role}_tools_orm', np.dstack((shade['tools'], rough, np.zeros_like(rough))), 86)


# ---------------------------------------------------------------- equipment

class Gear:
    """Hard parts in one surface: colour and roughness per vertex, metal and weave in the second UV."""

    def __init__(self):
        self.mesh = bmesh.new()
        self.paint = self.mesh.verts.layers.float_color.new('Color')
        self.uv = self.mesh.loops.layers.uv.new('UVMap')
        self.kind = self.mesh.loops.layers.uv.new('Kind')

    def add(self, part, colour, rough, metal=0., weave=0., at=None, slot=0, sharp=38):
        if at:
            part.transform(at)
            if at.determinant() < 0:
                bmesh.ops.reverse_faces(part, faces=part.faces[:])
        part.normal_update()
        paint = (*encoded(np.array(colour)), rough)
        points = {}
        for v in part.verts:
            points[v] = self.mesh.verts.new(v.co)
            points[v][self.paint] = paint
        for f in part.faces:
            face = self.mesh.faces.new([points[v] for v in f.verts])
            face.smooth = True
            face.material_index = slot
            axis = max(range(3), key=lambda i: abs(f.normal[i]))
            a, b = [i for i in range(3) if i != axis]
            for loop in face.loops:
                loop[self.uv].uv = (loop.vert.co[a], loop.vert.co[b])
                loop[self.kind].uv = (metal, weave)
        for e in part.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > radians(sharp):
                self.mesh.edges.get([points[v] for v in e.verts]).smooth = False
        part.free()

    def object(self, name, materials):
        data = bpy.data.meshes.new(name)
        self.mesh.to_mesh(data)
        self.mesh.free()
        for m in materials:
            data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        data.color_attributes.active_color_index = 0
        data.color_attributes.render_color_index = 0
        o = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(o)
        return o


def lathe(profile, segments=32):
    """Turn (radius, z) points around Z. Radius 0 closes the end."""
    part = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([part.verts.new((0, 0, z))])
        else:
            rings.append([part.verts.new((r*cos(tau*i/segments), r*sin(tau*i/segments), z)) for i in range(segments)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i+1) % segments
            loop = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            loop = list(dict.fromkeys(loop))
            if len(loop) > 2:
                part.faces.new(loop)
    bmesh.ops.recalc_face_normals(part, faces=part.faces[:])
    return part


def sweep(path, section, ups, closed=False):
    """Carry a section, given as (across, up) points, along a path."""
    part = bmesh.new()
    path = [Vector(p) for p in path]
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        a = path[(i-1) % n] if closed else path[max(i-1, 0)]
        b = path[(i+1) % n] if closed else path[min(i+1, n-1)]
        along = (b-a).normalized()
        up = Vector(ups[i] if isinstance(ups, list) else ups)
        across = along.cross(up).normalized()
        up = across.cross(along)
        rings.append([part.verts.new(p+across*u+up*v) for u, v in section])
    m = len(section)
    for i in range(n if closed else n-1):
        a, b = rings[i], rings[(i+1) % n]
        for j in range(m):
            part.faces.new((a[j], a[(j+1) % m], b[(j+1) % m], b[j]))
    if not closed:
        part.faces.new(rings[0])
        part.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(part, faces=part.faces[:])
    return part


def round_(radius, segments=10):
    return [(radius*cos(tau*i/segments), radius*sin(tau*i/segments)) for i in range(segments)]


def flat(width, thick, edge=.3):
    """A strap with rounded edges."""
    w, t = width/2, thick/2
    e = min(t, w)*edge*2
    return [(-w, -t+e), (-w+e, -t), (w-e, -t), (w, -t+e), (w, t-e), (w-e, t), (-w+e, t), (-w, t-e)]


def block(size, bevel, segments=2):
    part = bmesh.new()
    bmesh.ops.create_cube(part, size=1, matrix=Matrix.Diagonal((*size, 1)))
    if bevel:
        bmesh.ops.bevel(part, geom=part.edges[:], offset=bevel, segments=segments, profile=.5, affect='EDGES')
    return part


def place(at, x=0., y=0., z=0., scale=(1, 1, 1)):
    turn = Matrix.Rotation(z, 4, 'Z')@Matrix.Rotation(y, 4, 'Y')@Matrix.Rotation(x, 4, 'X')
    return Matrix.Translation(at)@turn@Matrix.Diagonal((*scale, 1))


BLACK = (.020, .021, .023)
STEEL = (.46, .47, .48)
LENS = 1
GLOW = 2


def head_gear(role, look, skeleton, body, slots):
    """Ear defenders for everyone, cap, glasses and lamp where the role has them."""
    bones = skeleton.data.bones
    eyes = [bones[f'Bip01 {s}Eye'].head_local for s in 'LR']
    eye = (eyes[0]+eyes[1])/2
    mesh = body.data
    index = slots.index('head')
    faces = [p.vertices[:] for p in mesh.polygons if p.material_index == index]
    points = [v.co.copy() for v in mesh.vertices]
    skull = BVHTree.FromPolygons(points, faces)
    used = [points[i] for i in {i for f in faces for i in f}]
    middle = Vector((0, eye.y+.075, eye.z+.03))
    gear = Gear()

    def out(origin, way, lift):
        hit = skull.ray_cast(origin+way*.35, -way, .35)
        return (hit[0]-origin).length+lift if hit[0] else None

    if 'cap' in look:
        around, up = 64, 14
        rim = lambda a: eye.z+.047-.030*(.5-.5*cos(a))-.008*sin(a)**2
        radius = np.zeros((up+1, around))
        for j in range(up+1):
            t = j/up*pi/2
            for i in range(around):
                a = tau*i/around
                centre = Vector((0, middle.y, rim(a)))
                way = Vector((sin(a)*cos(t), -cos(a)*cos(t), sin(t)))
                radius[j, i] = out(centre, way, .006) or .1
        limit = radius.copy()
        for _ in range(14):
            soft = (np.roll(radius, 1, 1)+np.roll(radius, -1, 1)+radius[np.r_[0, 0:up]]+radius[np.r_[1:up+1, up]])/4
            radius = np.maximum(soft, limit)
        part = bmesh.new()
        rows = []
        for j in range(up+1):
            t = j/up*pi/2
            row = []
            for i in range(around):
                a = tau*i/around
                front = max(cos(a), 0)**2*sin(2*t)*.014
                r = radius[j, i]+front
                if j == up:
                    r = radius[j].mean()
                p = Vector((0, middle.y, rim(a) if j < up else rim(0)-.014))+Vector((sin(a)*cos(t), -cos(a)*cos(t), sin(t)))*r
                row.append(p)
            rows.append(row)
        top = sum(rows[up], Vector())/around
        verts = [[part.verts.new(p) for p in row] for row in rows[:up]]
        peak = part.verts.new(top)
        inner = [part.verts.new(p-Vector((p.x, p.y-middle.y, 0)).normalized()*.004-Vector((0, 0, .0))) for p in rows[0]]
        lower = [part.verts.new(p-Vector((p.x, p.y-middle.y, 0)).normalized()*.005+Vector((0, 0, .03))) for p in rows[0]]
        loops = [lower, inner]+verts
        for a, b in zip(loops, loops[1:]):
            for i in range(around):
                part.faces.new((a[i], a[(i+1) % around], b[(i+1) % around], b[i]))
        for i in range(around):
            part.faces.new((verts[-1][i], verts[-1][(i+1) % around], peak))
        gear.add(part, look['cap'], .86, weave=1, sharp=70)
        for a in range(6): # Seams between the panels.
            i = a*around//6+around//12
            line = [rows[j][i % around] for j in range(up)]+[top]
            gear.add(sweep(line, flat(.005, .0016), [(p-middle).normalized() for p in line]), [c*.8 for c in look['cap']], .88, weave=1)
        gear.add(lathe([(.006, -.001), (.0055, .002), (0, .004)], 14), look['cap'], .8, at=place(top))
        # The peak bends down at both sides.
        part = bmesh.new()
        grid = []
        span = 17
        for k in range(9):
            f = k/8
            row = []
            for i in range(span):
                s = (i/(span-1)*2-1)
                a = s*radians(66)
                base = Vector((0, middle.y, rim(a)))+Vector((sin(a), -cos(a), 0))*(radius[0, int(round(a/tau*around)) % around]-.001)
                reach = .072*max(1-abs(s)**2.6, 0)**.5
                p = base+Vector((s*.006, -1, 0)).normalized()*reach*f
                p.z += -.010*f-.020*s*s*f+.002
                row.append(p)
            grid.append(row)
        tops = [[part.verts.new(p+Vector((0, 0, .0016))) for p in row] for row in grid]
        lows = [[part.verts.new(p-Vector((0, 0, .0016))) for p in row] for row in grid]
        for k in range(8):
            for i in range(span-1):
                part.faces.new((tops[k][i], tops[k][i+1], tops[k+1][i+1], tops[k+1][i]))
                part.faces.new((lows[k][i], lows[k+1][i], lows[k+1][i+1], lows[k][i+1]))
        for i in range(span-1):
            part.faces.new((tops[8][i], tops[8][i+1], lows[8][i+1], lows[8][i]))
        bmesh.ops.remove_doubles(part, verts=part.verts[:], dist=.00005)
        bmesh.ops.recalc_face_normals(part, faces=part.faces[:])
        gear.add(part, look['cap'], .84, weave=1, sharp=70)
        for v in gear.mesh.verts:
            used.append(v.co.copy())
        whole = [tuple(v.index for v in f.verts) for f in (gear.mesh.verts.index_update(), gear.mesh.faces)[1]]
        base = len(points)
        skull = BVHTree.FromPolygons(points+[v.co.copy() for v in gear.mesh.verts],
            faces+[tuple(base+i for i in f) for f in whole])

    # Ear defenders. The cup closes around the ear.
    ears = [p for p in used if eye.z-.045 < p.z < eye.z+.02 and eye.y+.05 < p.y < eye.y+.14]
    ear = max(ears, key=lambda p: abs(p.x))
    wide = abs(ear.x)
    # Its widest point is the rear edge of the shell.
    centre = Vector((0, ear.y-.021, eye.z-.017))
    shell = look['shell']
    for s in (-1, 1):
        # Profile along the outward axis: cushion, seat plate, bowl.
        turn = Matrix.Translation((s*(wide-.020), centre.y, centre.z))@Matrix.Rotation(s*radians(-4), 4, 'Y')@ \
            Matrix(((0, 0, s, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        oval = Matrix.Diagonal((.90, 1.20, 1, 1))
        cushion = [(.021, .004), (.022, .0), (.026, -.003), (.032, -.0025), (.0365, .002), (.0375, .008), (.036, .013), (.033, .0155), (.024, .0155)]
        gear.add(lathe(cushion, 36), BLACK, .58, at=turn@oval)
        plate = [(.030, .015), (.0385, .0155), (.0395, .017), (.0395, .020), (.0385, .0215), (.036, .022)]
        gear.add(lathe(plate, 36), BLACK, .5, at=turn@oval)
        bowl = [(.0365, .0215), (.0372, .024), (.0365, .031), (.0335, .037), (.028, .0405), (.027, .0400), (.018, .0425), (.008, .0434), (0, .0436)]
        gear.add(lathe(bowl, 36), shell, .42, at=turn@oval)
        # Two wire arms from the cup to the band.
        hold = Vector((s*(wide+.021), centre.y, centre.z))
        gear.add(lathe([(.0065, -.004), (.0065, .003), (.005, .005), (0, .0052)], 16), BLACK, .45,
            at=place(hold+Vector((s*.002, 0, .010)), y=s*pi/2))
    # The band follows the head from cup to cup, lifted to a smooth arch.
    n = 41
    arch = []
    origin = Vector((0, centre.y, centre.z+.025))
    for i in range(n):
        a = pi*i/(n-1)
        way = Vector((cos(a), .10*sin(a), sin(a))).normalized()
        arch.append(out(origin, way, .009) or wide)
    arch = np.array(arch)
    floor_ = arch.copy()
    arch[:4] = np.maximum(arch[:4], wide+.016)
    arch[-4:] = np.maximum(arch[-4:], wide+.016)
    for _ in range(60):
        arch[1:-1] = np.maximum((arch[:-2]+arch[2:])/2, floor_[1:-1])
    line, ups = [], []
    for i in range(n):
        a = pi*i/(n-1)
        way = Vector((cos(a), .10*sin(a), sin(a))).normalized()
        line.append(origin+way*arch[i])
        ups.append(way)
    gear.add(sweep(line, flat(.030, .006), ups), BLACK, .62)
    gear.add(sweep(line[9:-9], flat(.036, .011), [u for u in ups[9:-9]]), (.028, .029, .031), .72, weave=.3)
    for end, up in ((line[0], ups[0]), (line[-1], ups[-1])):
        s = 1 if end.x > 0 else -1
        for f in (-1, 1):
            path = [Vector((s*(wide+.023), centre.y+f*.020, centre.z+.004)), Vector((s*(wide+.024), centre.y+f*.019, centre.z+.018)),
                Vector((end.x+s*.001, end.y+f*.010, end.z+.003)), Vector((end.x*.997, end.y+f*.010, end.z+.020))]
            gear.add(sweep(path, round_(.0016, 8), (0, 1, 0)), STEEL, .3, 1)
        gear.add(sweep([Vector((s*(wide+.023), centre.y-.021, centre.z+.004)), Vector((s*(wide+.0235), centre.y+.021, centre.z+.004))], round_(.0016, 8), (0, 0, 1)), STEEL, .3, 1)

    if 'glasses' in look:
        near = [p for p in used if abs(p.x) < .05 and eye.z-.012 < p.z < eye.z+.026]
        front = min(p.y for p in near)-.004
        half_ = min(wide-.004, .073)
        rows = []
        curve = lambda x: front+5.4*x*x+42*x**4
        part = bmesh.new()
        grid = []
        for i in range(33):
            s = i/32*2-1
            x = s*half_
            hi, lo = .021-.006*abs(s)**3, -.022+.010*abs(s)**2.2
            lo += .013*np.exp(-(s/.13)**2)
            grid.append([part.verts.new((x, curve(x)+.008*abs(lo+(hi-lo)*k/5), eye.z-.006+lo+(hi-lo)*k/5)) for k in range(6)])
        for a, b in zip(grid, grid[1:]):
            for k in range(5):
                part.faces.new((a[k], b[k], b[k+1], a[k+1]))
        topline = [c[5].co.copy() for c in grid]
        gear.add(part, (.8, .82, .82), .05, slot=LENS)
        gear.add(sweep(topline, round_(.0016, 8), (0, 0, 1)), BLACK, .35)
        for s in (-1, 1):
            corner = topline[-1 if s > 0 else 0]
            side = [corner, corner+Vector((s*.004, .012, .001)), Vector((s*(wide-.008), ear.y-.045, eye.z+.012)), Vector((s*(wide-.010), ear.y-.010, eye.z+.010))]
            gear.add(sweep(side, flat(.002, .0075), (0, 0, 1)), BLACK, .35)

    if 'headlamp' in look:
        ring, ups = [], []
        turns = 48
        reach = []
        for i in range(turns):
            a = tau*i/turns
            origin = Vector((0, middle.y, eye.z+.056-.022*(.5-.5*cos(a))))
            way = Vector((sin(a), -cos(a), 0))
            reach.append(out(origin, way, .0025) or .09)
        reach = np.array(reach)
        low = reach.copy()
        for _ in range(12):
            reach = np.maximum((np.roll(reach, 1)+np.roll(reach, -1))/2, low)
        for i in range(turns):
            a = tau*i/turns
            way = Vector((sin(a), -cos(a), 0))
            ring.append(Vector((0, middle.y, eye.z+.056-.022*(.5-.5*cos(a))))+way*reach[i])
            ups.append(way)
        gear.add(sweep(ring, flat(.026, .0024), ups, True), (.030, .032, .036), .9, weave=1)
        lamp = ring[0]
        tilt = radians(28)
        gear.add(block((.050, .010, .036), .003), BLACK, .5, at=place(lamp+Vector((0, -.006, 0))))
        head = place(lamp+Vector((0, -.022, -.002)), x=pi/2+tilt)
        gear.add(lathe([(0, -.014), (.018, -.014), (.0215, -.010), (.0215, .008), (.0235, .010), (.0235, .017), (.022, .0185), (.0195, .0185), (.0195, .015)], 32), (.050, .052, .055), .38, at=head.copy())
        gear.add(lathe([(.0195, .0155), (.010, .0165), (0, .0170)], 24), (.8, .85, .9), .08, slot=GLOW, at=head.copy())
        back = ring[turns//2]
        gear.add(block((.062, .022, .034), .006, 3), BLACK, .5, at=place(back+Vector((0, .010, 0))))
    return gear, centre, eye


def attach(gear, body, bone, materials):
    """Join hard parts to the figure, moving with one bone."""
    o = gear.object('gear', materials)
    group = o.vertex_groups.new(name=bone)
    group.add(range(len(o.data.vertices)), 1, 'REPLACE')
    return o


# ---------------------------------------------------------------- movement

def motion(skeleton, look, standing):
    """Copy recorded movement onto the figure and close it to a loop."""
    old = set(bpy.data.objects)
    actions = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=str(MOTION/f"{look['clip']}.max.fbx"))
    actor = next(o for o in set(bpy.data.objects)-old if o.type == 'ARMATURE')
    names = [b.name for b in skeleton.data.bones if b.name in actor.data.bones and 'Eye' not in b.name]
    first, last = look['cut']
    scene = bpy.context.scene
    turns = np.empty((last-first, len(names), 4))
    where = np.empty((last-first, 3))
    rest = {}
    for n in names:
        b = skeleton.data.bones[n]
        m = b.matrix_local.to_3x3()
        rest[n] = (b.parent.matrix_local.to_3x3().inverted()@m if b.parent else m).inverted()
    length = lambda o, scale: sum((o.data.bones[f'Bip01 L {a}'].head_local-o.data.bones[f'Bip01 L {b}'].head_local).length
        for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot')))*scale
    ratio = length(skeleton, 1)/length(actor, actor.matrix_world.to_scale()[0])
    pelvis = skeleton.data.bones[names[0]]
    for f in range(first, last):
        scene.frame_set(f)
        world = actor.matrix_world
        for i, n in enumerate(names):
            p = actor.pose.bones[n]
            if p.parent:
                m = p.parent.matrix.to_3x3().normalized().inverted()@p.matrix.to_3x3().normalized()
            else:
                m = (world@p.matrix).to_3x3().normalized()
                where[f-first] = (world@p.matrix).translation*ratio
            q = (rest[n]@m).to_quaternion()
            turns[f-first, i] = q
    for f in range(1, len(turns)): # Quaternions of neighbours must not flip sign.
        flip = (turns[f]*turns[f-1]).sum(1) < 0
        turns[f][flip] *= -1
    where[:, :2] -= where[:, :2].mean(0)
    for o in set(bpy.data.objects)-old:
        bpy.data.objects.remove(o)
    for a in set(bpy.data.actions)-actions:
        bpy.data.actions.remove(a)

    # The end of the loop melts into the frames that come before its start.
    fade = 40
    count = len(turns)-fade
    loop, path = turns[fade:].copy(), where[fade:].copy()
    for k in range(fade):
        s = step(0, 1, (k+1)/(fade+1))
        lead = turns[k]*np.where((turns[k]*loop[count-fade+k]).sum(1) < 0, -1, 1)[:, None]
        q = loop[count-fade+k]*(1-s)+lead*s
        loop[count-fade+k] = q/np.linalg.norm(q, axis=1, keepdims=True)
        path[count-fade+k] = path[count-fade+k]*(1-s)+where[k]*s

    soles = {}
    if standing:
        body = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and 'Bip01 L Foot' in o.vertex_groups)
        for n in ('Bip01 L Foot', 'Bip01 R Foot', 'Bip01 L Toe0', 'Bip01 R Toe0'):
            g = body.vertex_groups[n].index
            soles[n] = [v.co.copy() for v in body.data.vertices if v.co.z < .02
                and any(w.group == g and w.weight > .6 for w in v.groups)][::3]
    for p in skeleton.pose.bones:
        p.rotation_mode = 'QUATERNION'
    action = bpy.data.actions.new('life')
    skeleton.animation_data_create().action = action
    drop = []
    turn_back = pelvis.matrix_local.to_3x3().inverted()
    for pass_ in range(2 if standing else 1):
        for f in range(count+1):
            k = f % count
            for i, n in enumerate(names):
                skeleton.pose.bones[n].rotation_quaternion = loop[k, i]
            skeleton.pose.bones[names[0]].location = turn_back@(Vector(path[k])-pelvis.head_local)
            if pass_ == 0 and standing:
                bpy.context.view_layer.update()
                low = min((skeleton.pose.bones[n].matrix@skeleton.data.bones[n].matrix_local.inverted()@p).z
                    for n, ps in soles.items() for p in ps)
                drop.append(low)
                continue
            for i, n in enumerate(names):
                skeleton.pose.bones[n].keyframe_insert('rotation_quaternion', frame=f)
            skeleton.pose.bones[names[0]].keyframe_insert('location', frame=f)
        if pass_ == 0 and standing:
            print('# floor correction', round(min(drop), 4), round(max(drop), 4))
            path[:, 2] -= np.array(drop[:count])
            path[:, 2] = path[:, 2]
    scene.frame_start, scene.frame_end = 0, count
    print('# loop frames', count, 'leg ratio', round(ratio, 3))


def export(name, objects, moving):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/f'{name}.glb'), export_format='GLB', use_selection=True,
        export_image_format='NONE', export_materials='EXPORT', export_tangents=False, export_yup=True,
        export_animations=moving, export_animation_mode='ACTIVE_ACTIONS', export_skins=True,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_optimize_animation_size=True,
        export_def_bones=False, export_morph=False, export_apply=False)


def scan(name, slot, faces, at, size):
    """A scanned tool with fewer faces; its pictures go beside the models."""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SCANS/name/'model.gltf'))
    new = set(bpy.data.objects)-old
    o = next(o for o in new if o.type == 'MESH')
    o.data.transform(at@o.matrix_world)
    o.parent = None
    o.matrix_world = Matrix()
    for other in new-{o}:
        bpy.data.objects.remove(other)
    o.data.calc_loop_triangles()
    if len(o.data.loop_triangles) > faces:
        o.modifiers.new('fewer', 'DECIMATE').ratio = faces/len(o.data.loop_triangles)
        select(o)
        bpy.ops.object.modifier_apply(modifier='fewer')
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.new(slot))
    for kind, suffix, quality in (('diff', '', 86), ('nor_gl', '_normal', 88), ('arm', '_orm', 86)):
        write(slot+suffix, read(SCANS/name/f'textures/{name}_{kind}_1k.jpg', size), quality)
    return o


def join(name, *objects):
    select(*objects)
    bpy.ops.object.join()
    objects[0].name = name
    objects[0].data.name = name
    return objects[0]


def checklist():
    """A filled in inspection sheet, 512 by 704."""
    w, h = 512, 704
    page = np.full((h, w), .80, np.float32)
    rng = np.random.default_rng(4)
    ink = np.zeros((h, w), np.float32)
    def word(text, x, y, size):
        curve = bpy.data.curves.new('word', 'FONT')
        curve.body, curve.size = text, size
        o = bpy.data.objects.new('word', curve)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        mesh = o.to_mesh()
        mesh.calc_loop_triangles()
        points = np.array([(v.co.x+x, h-y+v.co.y) for v in mesh.vertices], np.float32)
        triangles = points[np.array([t.vertices for t in mesh.loop_triangles])]
        o.to_mesh_clear()
        bpy.data.objects.remove(o)
        square = raster(triangles/704, np.ones((*triangles.shape[:2], 1), np.float32), 704, 0)[1]
        ink[square[:, :w]] = .9
    word('AIRCRAFT INSPECTION', 40, 60, 30)
    word('Sheet 2 of 4      Hangar 07', 40, 90, 19)
    rows = ['Intake and compressor face', 'Nose gear, tyre and strut', 'Main gear, brakes, wear pins', 'Hydraulic lines, leaks', 'Panels and fasteners',
        'Pylons and launchers', 'Control surfaces', 'Tail hook and fairing', 'Exhaust and nozzle', 'Canopy and seal', 'Covers and pins removed', 'Oil and oxygen level']
    for i, row in enumerate(rows):
        y = 142+i*40
        word(row, 84, y, 21)
        ink[h-y-10:h-y-8, 40:470] = .45
        for a, b in ((0, 2), (20, 22)):
            ink[h-y-3:h-y+19, 44+a:44+b] = .8
            ink[h-y-3+a:h-y-3+b, 44:66] = .8
        if i < 7: # Ticked by hand.
            for k in range(26):
                t = k/25
                x = 46+t*24+rng.normal(0, .3)
                v = h-y+8-t*14 if t < .3 else h-y+4+(t-.3)*30
                ink[int(v):int(v)+3, int(x):int(x)+3] = 1
    page = page*(1-ink*.86)
    page = page*(1-.10*blur(rng.random((h, w), np.float32), 9)/.5*step(300, 0, np.arange(h))[:, None])
    write('paper', encoded(np.dstack((page, page*.985, page*.94))), 90)


def kit():
    """What the people hold and sit on. A grip is at the origin with the thumb towards +Z."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cloth_tile()
    checklist()
    made = []

    # Marshalling wand: torch body, clip ring and a long translucent cone.
    wand = Gear()
    wand.add(lathe([(0, -.088), (.012, -.088), (.0175, -.085), (.0172, -.080), (.0172, -.070), (.0158, -.067)]
        + [(.0158+(.0011 if k % 2 else 0), -.066+k*.0055) for k in range(22)]
        + [(.0158, .057), (.0185, .061), (.0215, .066), (.0245, .072), (.0245, .092), (.0235, .094), (.021, .094)], 28), BLACK, .55)
    wand.add(block((.007, .022, .012), .002), (.05, .05, .05), .4, at=place((-.0185, 0, .045)))
    wand.add(lathe([(.0215, .090), (.0222, .095), (.0215, .20), (.0195, .33), (.0172, .372), (.012, .384), (0, .387)], 28), (.8, .10, .02), .35, slot=1)
    made.append(wand.object('Wand', ['gear', 'glow']))

    # Long extension bar and impact socket along the axle; the ratchet of the scan behind them.
    bar = Gear()
    turn = Matrix.Rotation(-pi/2, 4, 'X') # Turned parts point from the wheel (origin) to the mechanic.
    bar.add(lathe([(.0145, .003), (.0165, 0), (.0175, .002), (.0175, .034), (.0150, .042), (.0125, .046), (.0125, .058), (.009, .060)], 28), (.055, .055, .058), .42, .8, at=turn)
    six = lathe([(0, .018), (.0135, .018), (.0145, .002)], 6)
    bar.add(six, (.03, .03, .03), .6, .5, at=turn)
    bar.add(lathe([(.009, .056), (.0066, .066), (.0066, .272), (.0098, .280), (.0102, .286), (.0102, .300), (.0085, .303)], 20), STEEL, .24, 1, at=turn)
    made.append(join('Wrench', bar.object('bar', ['gear']), scan('ratchet_wrench', 'ratchet', 5200,
        place((0, .316, 0))@Matrix.Rotation(pi, 4, 'Y')@Matrix.Rotation(-pi/2, 4, 'Z')@Matrix.Scale(1.36, 4)@Matrix.Translation((-.008, 0, -.098)), 1024)))

    board = scan('clipboard', 'board', 3000, Matrix(), 1024)
    sheet = bpy.data.meshes.new('sheet')
    grid = [(x*.0985*2-.0985, y*.262-.150, .0052+.0012*sin(x*pi)+(.010*max(0, .16-y)**1.5*6 if x > .5 else 0)*(x-.5)*2) for y in np.linspace(0, 1, 9) for x in np.linspace(0, 1, 7)]
    sheet.from_pydata(grid, [], [(j*7+i, j*7+i+1, j*7+i+8, j*7+i+7) for j in range(8) for i in range(6)])
    layer = sheet.uv_layers.new(name='UVMap')
    for loop in sheet.loops:
        k = loop.vertex_index
        layer.data[loop.index].uv = (k % 7/6, k//7/8)
    sheet.materials.append(bpy.data.materials.new('paper'))
    sheet.shade_smooth()
    paper = bpy.data.objects.new('sheet', sheet)
    bpy.context.scene.collection.objects.link(paper)
    # Standing board, its face towards the reader at +Y.
    for o in (board, paper):
        o.data.transform(Matrix.Rotation(pi, 4, 'Z')@Matrix.Rotation(pi/2, 4, 'X'))
    made.append(join('Board', board, paper))

    pen = Gear()
    pen.add(lathe([(0, -.075), (.0035, -.075), (.0042, -.072), (.0042, .045), (.0036, .056), (.0012, .068), (0, .069)], 14), (.03, .05, .16), .3)
    pen.add(sweep([(0, .0045, -.072), (0, .0068, -.070), (0, .0068, -.035)], flat(.003, .001), (0, 1, 0)), STEEL, .25, 1)
    made.append(pen.object('Pen', ['gear']))

    made.append(scan('flathead_screwdriver', 'driver_tool', 1800, Matrix.Translation((0, 0, -.004)), 512))
    made[-1].name = 'Screwdriver'

    # A valve housing on the bench, held while it is taken apart.
    valve = Gear()
    alloy = (.40, .41, .42)
    valve.add(lathe([(0, -.082), (.026, -.082), (.028, -.080), (.028, -.044), (.0235, -.042), (.0235, .020), (.031, .022), (.0325, .024), (.0325, .032), (.031, .034), (.014, .034), (.014, .046), (.010, .046), (.010, .036), (0, .036)], 32), alloy, .38, 1)
    for k in range(6):
        a = tau*k/6
        valve.add(lathe([(.0032, .033), (.0032, .037), (.0022, .038), (.0022, .036), (0, .036)], 12), (.10, .10, .10), .4, 1, at=place((.024*cos(a), .024*sin(a), 0)))
    valve.add(lathe([(.009, .015), (.009, .036), (.012, .037), (.012, .048), (.006, .048), (.006, .038), (0, .038)], 20), (.42, .33, .16), .34, 1, at=place((0, 0, -.062), y=-pi/2))
    made.append(valve.object('Valve', ['gear']))

    # Low rolling stool: padded seat, steel column, five legs with castors.
    stool = Gear()
    vinyl = (.030, .031, .034)
    stool.add(lathe([(0, .334), (.150, .334), (.166, .336), (.176, .344), (.180, .356), (.179, .368), (.172, .379), (.155, .386), (.11, .3895), (.05, .388), (0, .387)], 56), vinyl, .50)
    stool.add(sweep([(.1805*cos(tau*k/56), .1805*sin(tau*k/56), .352) for k in range(56)], round_(.0034, 8), (0, 0, 1), True), (.045, .046, .05), .45)
    stool.add(lathe([(0, .322), (.13, .322), (.158, .326), (.162, .333), (0, .334)], 48), (.06, .062, .065), .45, .6)
    stool.add(lathe([(.030, .325), (.030, .300), (.0165, .296), (.0165, .19), (.026, .188), (.026, .120), (.040, .116), (.044, .108), (.044, .088), (.036, .084), (0, .084)], 32), STEEL, .30, 1)
    red = (.36, .030, .022)
    for k in range(5):
        a = tau*k/5+.3
        turn = Matrix.Rotation(a, 4, 'Z')
        stool.add(sweep([(.030, 0, .100), (.11, 0, .097), (.185, 0, .086), (.205, 0, .083)], flat(.030, .020, .35), (0, 0, 1)), red, .40, .1, at=turn)
        stool.add(lathe([(0, .092), (.015, .092), (.0165, .088), (.0165, .064), (.010, .062), (0, .062)], 20), red, .40, .1, at=turn@Matrix.Translation((.203, 0, 0)))
        steer = turn@Matrix.Translation((.203, 0, 0))@Matrix.Rotation(k*1.9+.4, 4, 'Z')
        stool.add(lathe([(.006, .066), (.006, .056), (.013, .055), (.013, .051), (0, .051)], 14), STEEL, .3, 1, at=steer)
        for f in (-1, 1):
            stool.add(block((.030, .0025, .036), .001), (.40, .41, .42), .35, 1, at=steer@place((.006, f*.0135, .037), y=.25))
        stool.add(block((.024, .029, .003), .001), (.40, .41, .42), .35, 1, at=steer@place((.001, 0, .0525)))
        stool.add(lathe([(0, -.0105), (.018, -.0105), (.0235, -.0085), (.0255, -.004), (.0255, .004), (.0235, .0085), (.018, .0105), (0, .0105)], 28), (.045, .044, .043), .62, at=steer@place((.014, 0, .0255), x=pi/2))
        stool.add(lathe([(0, -.016), (.005, -.016), (.005, .016), (0, .016)], 10), STEEL, .3, 1, at=steer@place((.014, 0, .0255), x=pi/2))
    made.append(stool.object('Stool', ['gear']))
    export('kit', made, False)
    print('# kit', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in made}, (OUT/'kit.glb').stat().st_size//1024, 'KB')


def build(role, painting=True):
    look = ROLES[role]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    skeleton, body, slots = person(look['scan'])
    settle_bones(skeleton, body)
    charts = body.copy()
    charts.data = body.data.copy()
    refine(body)
    if painting:
        shade = occlusion(body, slots)
        prefix, source = dress(role, look, charts, slots, skeleton, shade)
        face(role, look, prefix, source, charts, slots, shade)
        if 'tools' in slots:
            tools(role, prefix, source, shade)
    bpy.data.objects.remove(charts)
    gear, _, _ = head_gear(role, look, skeleton, body, slots)
    gear = attach(gear, body, 'Bip01 Head', ['gear', 'lens', 'glow'])
    motion(skeleton, look, role in ('marshaller', 'inspector', 'fitter'))
    body.name = 'Body'
    skeleton.name = 'Skeleton'
    gear.name = 'Gear'
    gear.parent = skeleton
    body.parent = skeleton
    gear.modifiers.new('Armature', 'ARMATURE').object = skeleton
    for i, s in enumerate(slots):
        body.material_slots[i].material = bpy.data.materials.get(s) or bpy.data.materials.new(s)
    export(role, [skeleton, body, gear], True)
    count = sum(len(p.vertices)-2 for o in (body, gear) for p in o.data.polygons)
    print(f'# {role}: {count} triangles, {(OUT/f"{role}.glb").stat().st_size//1024} KB')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name in ARGS[2:] or [*ROLES, 'kit']:
        # "driver:shape" leaves the textures of the driver as they are.
        role, _, only = name.partition(':')
        if role in ROLES:
            build(role, only != 'shape')
        elif role == 'kit':
            kit()

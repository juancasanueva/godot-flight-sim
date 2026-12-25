"""Paints and shapes shared by the scripts of the ships, the ferry, the helicopter and the deck equipment."""
import bpy
import bmesh
from math import cos, sin, tau, pi
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0


def paint(name, rgb, rough=.42, metal=0, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    rgba = tuple((v / 255)**2.2 for v in bytes.fromhex(rgb)) + (1,)
    m.diffuse_color = rgba
    bs = m.node_tree.nodes.get("Principled BSDF").inputs
    bs["Base Color"].default_value = rgba
    bs["Metallic"].default_value = metal
    bs["Roughness"].default_value = rough
    if glow:
        bs["Emission Color"].default_value = rgba
        bs["Emission Strength"].default_value = glow
    return m


gold = paint("Ramp yellow", "ffad19", .31, .19)
red = paint("Signal red", "c32b20", .28, .23)
white = paint("Ivory", "e2e5df", .28, .16)
steel = paint("Satin alloy", "a6b0bd", .29, .72)
charcoal = paint("Powder coat", "303841", .34, .34)
rubber = paint("Graphite rubber", "141721", .73)
glass = paint("Smoked blue", "234359", .14, .45)
amber = paint("Beacon", "ff7907", .24, 0, 3)
led = paint("Running light", "c9ecff", .2, 0, 2)
tail = paint("Red lens", "ff3017", .24, 0, 1.6)
orange = paint("Dayglow", "ff5c0b", .57, 0, .13)
lime = paint("Citron", "d5ef2f", .61, 0, .1)
silver = paint("Reflective tape", "e7efe4", .36, .12, .23)
navy = paint("Ripstop", "2c4059", .8)
cloth = paint("Pocket trim", "405774", .73)
leather = paint("Gloves", "704f38", .68)
sides = (-1, 1)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# Work in metres: lateral, depth, height. Each rigid part gets one mesh,
# with its own local pivot and material slots shared across the kit.
verts, faces, finish = [], [], []


def part(name, at=(0, 0, 0), parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -d, h) for x, d, h in verts], [], faces)
    materials = list(dict.fromkeys(m for m, smooth in finish))
    for m in materials:
        mesh.materials.append(m)
    for p, (m, smooth) in zip(mesh.polygons, finish):
        p.material_index = materials.index(m)
        p.use_smooth = smooth
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    verts.clear()
    faces.clear()
    finish.clear()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (at[0], -at[1], at[2])
    return ob


def loft(m, rings, smooth=True):
    start, n = len(verts), len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for i in range(start, len(verts)-n, n):
        for j in range(n):
            k = i+(j+1) % n
            faces.append((i+j, k, k+n, i+j+n))
            finish.append((m, smooth))
    faces.extend([tuple(range(start, start+n)), tuple(range(len(verts)-n, len(verts)))])
    finish.extend([(m, False)]*2)


def box(m, center, size, bevel=0, angle=0):
    a, b, c = (i/2 for i in size)
    r = min(bevel, a*.5, b*.5, c*.87)
    rings = []
    levels = [(-c, r), (-c+r, 0), (c-r, 0), (c, r)] if r else [(-c, 0), (c, 0)]
    for h, inset in levels:
        ring = []
        for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            for j in range(2 if r else 1):
                x = u*(a-inset-r*(j == (u == v))*.78)
                y = v*(b-inset-r*(j != (u == v))*.78)
                ring.append((center[0]+x, center[1]+y*cos(angle)-h*sin(angle),
                             center[2]+h*cos(angle)+y*sin(angle)))
        rings.append(ring)
    loft(m, rings, False)


def ellipse(center, u, v, count=16):
    return [Vector(center)+u*cos(tau*i/count)+v*sin(tau*i/count) for i in range(count)]


def form(m, sections):
    loft(m, [ellipse((x, d, h), X*w, Y*b, 24) for x, d, h, w, b in sections])


def rod(m, a, b, r, end=None, n=12):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Z if abs(axis.z) < .9 else Y).normalized()
    v = axis.cross(u)
    e = end if end is not None else r
    loft(m, [ellipse(a, u*r, v*r, n), ellipse(b, u*e, v*e, n)])


def pipe(m, r, *points):
    for a, b in zip(points, points[1:]):
        rod(m, a, b, r)


def label(text, at, size, m, right=X):
    font = bpy.data.curves.new("Stencil", "FONT")
    font.body, font.size, font.align_x, font.align_y = text, size, 'CENTER', 'CENTER'
    font.offset = .012*size
    font.fill_mode = 'FRONT'
    ob = bpy.data.objects.new("Type", font)
    scene.collection.objects.link(ob)
    geo = ob.to_mesh()
    start = len(verts)
    verts.extend(Vector(at)+right*v.co.x+Z*v.co.y for v in geo.vertices)
    for p in geo.polygons:
        faces.append(tuple(start+i for i in p.vertices))
        finish.append((m, False))
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(font)


def wheel(radius, width, bolts, hub):
    def disc(m, x, end, size):
        rod(m, (x, 0, 0), (end, 0, 0), radius*size, n=32)
    loft(rubber, [ellipse((x*width, 0, 0), Y*radius*r, Z*radius*r, 40)
                  for x, r in [(-.5, .76), (-.46, .92), (-.32, .982), (.32, .982), (.46, .92), (.5, .76)]])
    for i in range(32):
        a = i*tau/32
        box(charcoal, (0, -sin(a)*.98*radius, cos(a)*.98*radius), (width*.72, radius*.13, radius*.04), angle=a)
    disc(hub, -.52*width, .52*width, .63)
    for s in sides:
        x = s*width
        disc(charcoal, x*.52, x*.54, .51)
        disc(hub, x*.54, x*.57, .39)
        disc(steel, x*.57, x*.64, .19)
        for i in range(bolts):
            a = tau*i/bolts
            y, z = radius*.3*cos(a), radius*.3*sin(a)
            rod(steel, (x*.57, y, z), (x*.63, y, z), radius*.052, n=6)


def stripes(d, h, width, count):
    pitch = width/count
    box(rubber, (0, d, h), (width, .018, .15))
    for j in range(count):
        x = (j-count/2)*pitch
        loft(gold, [[(x+u*pitch, d+e, h+v) for u, v in ((0, -.074), (.5, -.074), (1, .074), (.5, .074))]
                    for e in (-.011, .011)], False)


def glove(at):
    x, d, h = at
    box(leather, at, (.092, .112, .109), .033)
    for i in range(4):
        rod(rubber, (x-.042, d+.045, h-.037+i*.025), (x+.031, d+.053, h-.037+i*.025), .013)
    rod(leather, (x-.035, d, h+.031), (x-.047, d+.062, h+.011), .021)


def baton(at, tip):
    def point(t):
        return Vector(at).lerp(Vector(tip), t)
    rod(rubber, point(-.23), point(.22), .023)
    rod(silver, point(.18), point(.25), .033)
    rod(tail, point(.25), tip, .031, .025)
    rod(white, point(.97), tip, .026)

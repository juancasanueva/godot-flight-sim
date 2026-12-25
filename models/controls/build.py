"""Model the controllers of the joystick page: a flight stick on its base, and a gamepad.

    blender -b --factory-startup -P models/controls/build.py

Measures are in millimetres: x to the right, y away from the player, z up. The file uses one unit
for 100 mm. Every part that moves is an object of its own, with its origin where it turns, its
z axis out of the housing (y in Godot) and its y axis toward its own "up".
"""
import bpy
import bmesh
from math import cos, sin, tau, pi, radians
from pathlib import Path
from mathutils import Matrix, Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")
bpy.ops.wm.read_factory_settings(use_empty=True)
HERE = Path(__file__).parent
SCALE = .01


def paint(name, rgb, rough, metal=0.0, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    colour = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    s = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    s['Base Color'].default_value = colour
    s['Roughness'].default_value = rough
    s['Metallic'].default_value = metal
    if glow:
        s['Emission Color'].default_value = colour
        s['Emission Strength'].default_value = glow
    return m


shell = paint('Moulded shell', '1d1f21', .52)
plate = paint('Control plate', '151719', .46)
soft = paint('Soft rubber', '121314', .8)
grey = paint('Grey cap', '9b9fa1', .40)
red = paint('Red cap', 'b3120f', .30)
trigger = paint('Trigger', '8f1512', .38)
steel = paint('Bright steel', 'b9bcc0', .28, .9)
dark = paint('Shadow gap', '08090a', .9)
ink = paint('White print', 'd9dcdd', .6)
lamps = [paint('Red lamp', 'ff2a18', .25, 0, 1.2), paint('Yellow lamp', 'ffb400', .25, 0, 1.2), paint('Green lamp', '27e05a', .25, 0, 1.2)]
letters = {k: paint('Letter '+k, c, .35) for k, c in (('A', '4fbf4a'), ('B', 'd8423a'), ('X', '3f7fd9'), ('Y', 'e0b32e'))}


class Shape:
    """Vertices in millimetres and faces with a paint."""
    def __init__(self):
        self.v, self.f, self.paints = [], [], []

    def add(self, points, faces, coat, smooth=True, at=Matrix()):
        n = len(self.v)
        self.v += [at @ Vector(p) for p in points]
        self.f += [(tuple(n+i for i in f), coat, smooth) for f in faces]
        return self

    def loft(self, rings, coat, smooth=True, caps=(True, True), at=Matrix()):
        n = len(rings[0])
        points = [p for r in rings for p in r]
        faces = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(rings)-1) for i in range(n)]
        self.add(points, faces, coat, smooth, at)
        if caps[0]:
            self.add(rings[0], [tuple(reversed(range(n)))], coat, False, at)
        if caps[1]:
            self.add(rings[-1], [tuple(range(n))], coat, False, at)
        return self

    def lathe(self, profile, coat, n=56, at=Matrix(), wave=None, caps=(True, True)):
        """Profile as (radius, height), upward."""
        wave = wave or (lambda a, r: r)
        return self.loft([[(wave(tau*i/n, r)*cos(tau*i/n), wave(tau*i/n, r)*sin(tau*i/n), z) for i in range(n)] for r, z in profile],
            coat, True, caps, at)

    def slab(self, outline, z0, z1, coat, bevel=1.0, steps=4, at=Matrix()):
        """Plate over an outline with a rounded upper edge."""
        rings = [[(x, y, z0) for x, y in outline]]
        for k in range(steps+1):
            a = pi/2*k/steps
            rings.append([(x, y, z1-bevel+bevel*sin(a)) for x, y in inset(outline, bevel*(1-cos(a)))])
        return self.loft(rings, coat, True, at=at)

    def mesh(self, name, sharp=35):
        m = bpy.data.meshes.new(name)
        m.from_pydata([p*SCALE for p in self.v], [], [f for f, _, _ in self.f])
        coats = list(dict.fromkeys(c for _, c, _ in self.f))
        for c in coats:
            m.materials.append(c)
        for p, (_, c, s) in zip(m.polygons, self.f):
            p.material_index = coats.index(c)
            p.use_smooth = s
        b = bmesh.new()
        b.from_mesh(m)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=.00002)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        for e in b.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < radians(sharp)
        b.to_mesh(m)
        b.free()
        return m


def inset(outline, d):
    """Move a convex outline inward."""
    out, n = [], len(outline)
    for i in range(n):
        a, p, b = (Vector(outline[(i+k) % n]) for k in (-1, 0, 1))
        u, v = (p-a).normalized(), (b-p).normalized()
        m = Vector((-u.y-v.y, u.x+v.x))
        m = m.normalized() if m.length > 1e-6 else Vector((-u.y, u.x))
        out.append(tuple(p+m*d/max(.35, m.dot(Vector((-u.y, u.x))))))
    return out


def rounded(corners, r, n=7):
    """Convex outline with its corners rounded, counterclockwise."""
    out = []
    for i, c in enumerate(corners):
        a, p, b = Vector(corners[i-1]), Vector(c), Vector(corners[(i+1) % len(corners)])
        u, v = (a-p).normalized(), (b-p).normalized()
        half = u.angle(v)/2
        t = min(r/max(.05, abs(sin(half)/cos(half))), (a-p).length*.49, (b-p).length*.49)
        s, e = p+u*t, p+v*t
        out += [tuple(s.lerp(p, k/n).lerp(p.lerp(e, k/n), k/n)) for k in range(n+1)]
    return out


def box(w, h, r=0, x=0, y=0):
    pts = [(x-w/2, y-h/2), (x+w/2, y-h/2), (x+w/2, y+h/2), (x-w/2, y+h/2)]
    return rounded(pts, r) if r else pts


def oval(a, b, power=2.0, n=64):
    out = []
    for i in range(n):
        c, s = cos(tau*i/n), sin(tau*i/n)
        out.append((a*abs(c)**(2/power)*(1 if c >= 0 else -1), b*abs(s)**(2/power)*(1 if s >= 0 else -1)))
    return out


def frame(at, out, up):
    """Place of a part: its z axis goes out of the housing and its y axis toward `up`."""
    z = Vector(out).normalized()
    y = (Vector(up)-z*Vector(up).dot(z)).normalized()
    x = y.cross(z)
    return Matrix.Translation(Vector(at)) @ Matrix((x, y, z)).transposed().to_4x4()


def put(name, shape, at=Matrix(), parent=None, sharp=35):
    data = shape.mesh(name, sharp) if isinstance(shape, Shape) else shape
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    place = at.copy()
    place.translation = place.translation*SCALE
    o.parent = parent
    o.matrix_world = place
    return o


def moulded(name, shape, coat, voxel=1.1, rounds=14, keep=.34):
    """Melt overlapping solids into one moulding: the joints between them become fillets."""
    o = put(name, shape)
    for kind, values in (('REMESH', {'mode': 'VOXEL', 'voxel_size': voxel*SCALE}), ('SMOOTH', {'factor': .5, 'iterations': rounds}),
            ('DECIMATE', {'ratio': keep})):
        m = o.modifiers.new(kind, kind)
        for k, v in values.items():
            setattr(m, k, v)
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    done.name = name
    done.materials.clear()
    done.materials.append(coat)
    for p in done.polygons:
        p.use_smooth = True
        p.material_index = 0
    bpy.data.objects.remove(o)
    return done


def word(text, size, at, coat=ink):
    c = bpy.data.curves.new('Word', 'FONT')
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = text, size, 'CENTER', 'CENTER', 3
    o = bpy.data.objects.new('Word', c)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    s = Shape().add([v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons], coat, False, at)
    bpy.data.objects.remove(o)
    return s


# --- Caps -------------------------------------------------------------------------------------------

def hat_pov():
    """Large 8-way hat: a stepped cone with a dished top."""
    s = Shape().lathe([(9.4, -3), (9.4, 0), (8.6, 1.2)], dark, 40)
    s.lathe([(5, 0), (6.4, 1.6), (10.6, 3.2), (11, 4.2), (10.6, 5), (9.4, 5.3), (9.2, 6.1), (8, 6.4), (7.8, 7.3), (6.6, 7.6), (6.4, 8.5),
        (5.2, 8.8), (5, 9.7), (3.8, 10), (2, 9.6), (.4, 9.4)], grey, 64)
    return s


def hat_ribbed():
    """Hat with a drum on top, ribbed across, that the thumb rolls."""
    s = Shape().lathe([(8.8, -3), (8.8, 0), (8, 1)], dark, 40)
    s.lathe([(5, 0), (6, 1.4), (9, 2.6), (9.3, 3.6), (8.8, 4.4), (4, 5)], grey, 56)
    drum = []
    for i in range(73):
        a = pi*i/72
        r = 6.4+(.55 if i//4 % 2 else 0)
        drum.append((r*cos(a), 3.4+r*sin(a)))
    s.loft([[(x, y, z) for y, z in drum] for x in (-5.6, 5.6)], grey)
    return s


def hat_cross():
    """Hat like a castle: four towers around a dimple."""
    s = Shape().lathe([(8.8, -3), (8.8, 0), (8, 1)], dark, 40)
    s.lathe([(5, 0), (6, 1.4), (9, 2.6), (9.3, 3.8), (8.8, 4.6), (3, 4.4), (.4, 4)], grey, 56)
    for k in range(4):
        turn = Matrix.Rotation(k*tau/4, 4, 'Z')
        s.slab(rounded([(-2.7, 3.2), (2.7, 3.2), (3.4, 8.6), (-3.4, 8.6)], 1), 3.6, 9.4, grey, .8, at=turn)
    return s


def hat_thumb():
    """Pointed hat for the thumb, with grooves above its ridge."""
    s = Shape().lathe([(10.6, -4), (10.6, 0), (9.8, 1)], dark, 40)
    s.lathe([(6, 0), (7, 1.6), (10.4, 3), (10.8, 4.4), (10.2, 5.6), (7, 7)], grey, 56)
    s.loft([[(-8.6*k, -4.4*k, z), (8.6*k, -4.4*k, z), (8.6*k, 1.2, z), (5.5*k, 7.6*k, z), (-5.5*k, 7.6*k, z), (-8.6*k, 1.2, z)]
        for z, k in ((5, 1), (8, .82), (10.8, .5))], grey, False)
    for i in range(3):
        s.slab(box(10.6-i*1.8, 1, .4, 0, 2.6+i*1.7), 6.6, 10.4-i*.9, grey, .4)
    return s


def button(r, tall, coat, dome=.32):
    s = Shape().lathe([(r+1.9, -2), (r+1.9, .5), (r+1.2, 1), (r+.4, .9)], plate, 48)
    s.lathe([(r+.4, .9), (r+.3, -1)], dark, 48, caps=(False, True))
    s.lathe([(r, -2), (r, tall-1.4), (r-.3, tall-.6), (r-1, tall)]+[(max(.05, (r-1)*cos(a)), tall+dome*r*sin(a)) for a in [pi/2*k/6 for k in range(1, 7)]], coat, 48)
    return s


# --- Stick ------------------------------------------------------------------------------------------

def stick():
    root = put('Stick', Shape().add([(0, 0, 0), (0, .1, 0), (.1, 0, 0)], [(0, 1, 2)], dark))
    w = 196
    base = Shape()
    foot = box(w, w, 24)
    base.loft([[(x, y, z) for x, y in inset(foot, d)] for z, d in ((6, 7), (8, 3), (12, 1), (18, 0), (34, 0))], shell, caps=(True, False))
    base.loft([[(x, y, z) for x, y in inset(foot, d)] for z, d in ((34, 0), (34, 1.8), (36, 1.8), (36, .4))], dark, caps=(False, False))
    base.loft([[(x, y, z) for x, y in inset(foot, d)] for z, d in ((36, .4), (40, .5), (47, 2.4), (52, 5.2), (55, 9), (56.4, 14), (56.8, 20), (56.8, 30))], shell, caps=(False, True))
    # Grained field on top, sunk by a groove, and the four feet.
    base.slab(box(w-34, w-34, 13), 56.2, 57.8, plate, .8)
    for x in (-1, 1):
        for y in (-1, 1):
            base.lathe([(12, 0), (13, 1), (13, 6), (11, 9)], soft, 36, Matrix.Translation((x*78, y*78, 0)))
    # Saddle over the gimbal: ribs from left to right in an arched housing.
    arch = [(48*cos(a), 57+27*sin(a)) for a in [pi*i/32 for i in range(33)]]
    base.loft([[(x, y*k, 57+(z-57)*k) for y, z in arch] for x, k in ((-47, .82), (-45.6, .93), (-42, 1), (42, 1), (45.6, .93), (47, .82))], shell)
    for i in range(13):
        a = radians(24+i*11)
        y, z = 49*cos(a), 57+28*sin(a)
        base.loft([[(x, y+u*sin(a)*1.4+v*cos(a), z-u*cos(a)*1.4+v*sin(a)) for u, v in ((-1, -1), (1, -1), (.7, .5), (-.7, .5))] for x in (-40, 40)], shell, False)
    # Plate with the three lamps at the far left.
    base.slab(box(44, 15, 2.5, -56, 78), 57.6, 58.8, dark, .5)
    for i in range(3):
        base.lathe([(4, 57.8), (4, 59.6), (3.2, 60)], shell, 28, Matrix.Translation((-70+i*14, 78, 0)))
    for x, y, ww, h in ((-78, 0, 13, 40), (0, -78, 40, 13), (78, 0, 13, 40)): # Slots of the three wheels.
        base.slab(box(ww, h, 3, x, y), 57.6, 58.4, dark, .3)
    put('Base', base, parent=root)
    for i, lamp in enumerate(lamps):
        put('Lamp%d' % (i+1), Shape().lathe([(2.7, 0), (2.7, 1.6), (2.2, 2.8), (1.2, 3.5), (.1, 3.8)], lamp, 24), Matrix.Translation((-70+i*14, 78, 58.2)), root)

    def wheel(name, at, out, up, r=17, wide=9):
        s = Shape()
        s.lathe([(r-2.4, -wide/2), (r-.6, -wide/2+.4), (r, -wide/2+1.4), (r, wide/2-1.4), (r-.6, wide/2-.4), (r-2.4, wide/2)], soft, 144,
            Matrix.Rotation(pi/2, 4, 'Y'), lambda a, q: q-(.9 if q > r-1 and int(a/tau*144+.5) % 4 < 2 else 0))
        put(name, s, frame(at, out, up), root)
    wheel('Wheel', (-78, 0, 47), (0, 0, 1), (0, 1, 0), 18.5, 10)
    wheel('TrimBank', (0, -78, 46), (0, 0, 1), (1, 0, 0), 15.5, 9)
    wheel('TrimPitch', (78, 0, 46), (0, 0, 1), (0, 1, 0), 15.5, 9)

    # The grip turns about the gimbal. From here on, heights are above its flange.
    pivot = put('Grip', Shape().add([(0, 0, 0), (0, .1, 0), (.1, 0, 0)], [(0, 1, 2)], dark), Matrix.Translation((0, 0, 60)), root)
    lift = Matrix.Translation((0, 0, 112))
    neck = Shape()
    neck.lathe([(27, -38), (26, -32), (19, -20), (15, -14), (14, -8)], soft, 56, lift)
    neck.lathe([(14, -13), (24, -11), (35, -5.5), (38, -2), (38.4, 0), (37.6, 1.4), (35, 1.6), (29, .6), (26, .4)], shell, 72, lift)
    put('Neck', neck, parent=pivot)

    body = Shape()
    def section(y, z, a, b, lean, power=2.4):
        """Horizontal cut of the column, its plane leaning forward."""
        t = radians(lean)
        return [(p, y+q*cos(t), z-q*sin(t)) for p, q in oval(a, b, power)]
    body.loft([section(*r) for r in ((3, -3, 22, 24, 0), (3, 8, 21.5, 23.5, 0), (4, 28, 20, 21.5, 2), (7, 44, 19.5, 21.5, 6), (14, 60, 20, 23.5, 12),
        (23, 77, 21, 26.5, 18), (31, 95, 22, 25.5, 23), (39, 112, 22.5, 23, 28), (49, 130, 22, 19, 32), (60, 146, 18, 13, 32))], shell)
    # Head: from the control plate, which faces the pilot, forward and down to the nose.
    axis = Vector((0, .84, -.543)).normalized()
    rise = Vector((0, .543, .84)).normalized()
    middle = Vector((0, 32, 152))
    def slice_(d, a, b, up=0.0, power=3.2):
        return [middle+axis*d+Vector((1, 0, 0))*p+rise*(q+up) for p, q in oval(a, b, power)]
    body.loft([slice_(*r) for r in ((0, 27.5, 32.5), (10, 28, 32.5), (30, 27, 29, 2), (52, 25, 24.5, 4), (70, 23, 21.5, 4), (82, 19, 17.5, 3.5), (88, 13, 12, 3), (90, 6, 6, 3))], shell)
    # Pod of the thumb hat, on the left.
    pod = (Vector((-13, 10, 38)), Vector((-31, 13, 88)))
    way = (pod[1]-pod[0]).normalized()
    side, front = way.cross(Vector((0, 1, 0))).normalized(), None
    front = side.cross(way)
    body.loft([[pod[0].lerp(pod[1], k)+(side*cos(tau*i/48)+front*sin(tau*i/48))*r for i in range(48)] for k, r in ((0, 9), (.35, 12.8), (.7, 15.2), (1, 15.8))], shell)
    handle = moulded('Handle', body, shell)
    put('Handle', handle, lift, pivot)

    # Control plate, with a seam around it.
    out = -axis
    face = lift @ frame(middle+out*.4, out, rise)
    outline = rounded([(-12, -29), (12, -29), (23, -14), (23, 19), (15.5, 28.5), (-15.5, 28.5), (-23, 19), (-23, -14)], 7)
    s = Shape()
    s.slab(inset(outline, -.9), -4, .1, dark, .3)
    s.slab(outline, -4, 1.4, plate, .9)
    put('ControlPlate', s, face, pivot)

    def on_plate(name, shape, x, y):
        put(name, shape, face @ Matrix.Translation((x, y, 1.4)), pivot)
    on_plate('Red', button(6.2, 5.2, red), -12.5, 17)
    on_plate('HatPov', hat_pov(), 11.5, 16)
    on_plate('HatLeft', hat_ribbed(), -11.5, -6.5)
    on_plate('HatRight', hat_cross(), 11.5, -7.5)
    put('HatSide', hat_thumb(), lift @ frame(pod[1]+way*1.2, way, Vector((0, 1, .2))), pivot)
    put('Side', button(5.6, 4, red), lift @ frame(middle+axis*50+Vector((25.6, 0, 5)), (1, 0, .08), rise), pivot)
    put('Pinky', button(5.4, 4.4, red), lift @ frame((0, 26, 17), (0, 1, .02), (0, 0, 1)), pivot)

    # Trigger, hung under the head: a curved blade.
    s = Shape()
    rings = []
    for i in range(15):
        t = i/14
        y, z = 5.5*sin(t*pi*.92)*-1+t*7, -34*t
        half = 6.4-1.2*t
        rings.append([(p, y+q, z) for p, q in [(-half, 5.2), (-half*.6, 6.6), (half*.6, 6.6), (half, 5.2), (half, -4.5+2*t), (half*.6, -5.6+2*t), (-half*.6, -5.6+2*t), (-half, -4.5+2*t)]])
    s.loft(rings, trigger)
    put('Trigger', s, lift @ Matrix.Translation((0, 66, 111)), pivot, 50)
    return root


# --- Gamepad ----------------------------------------------------------------------------------------

def gamepad():
    root = put('Gamepad', Shape().add([(0, 0, 0), (0, .1, 0), (.1, 0, 0)], [(0, 1, 2)], dark))
    body = Shape()
    # Flat body, and two grips that reach toward the player and down.
    body.loft([[(p, q+4, z) for p, q in oval(a, b, 2.9)] for z, a, b in ((-15, 40, 18), (-12, 58, 29), (-4, 66, 35), (6, 66, 36), (12, 62, 33), (15, 50, 26))], shell)
    for s in (-1, 1):
        rings = []
        for y, x, z, a, b in ((32, 46, 1, 18, 11), (16, 50, 0, 25, 16), (-4, 55, -2, 26, 18.5), (-22, 60, -6, 24, 18.5), (-38, 64.5, -11, 21, 17.5), (-51, 67.5, -15, 17, 15), (-59, 69, -17.5, 11, 10.5), (-62.5, 69.6, -18.5, 4.5, 4.5)):
            rings.append([(s*x+p, y, z+q) for p, q in oval(a, b, 2.2)])
        body.loft(rings, shell)
    put('Handle', moulded('Handle', body, shell, 1.2, 18, .55), Matrix.Translation((0, 0, 60)), root)
    top = Matrix.Translation((0, 0, 60))

    def on_top(name, shape, x, y, z, lean=0.0):
        put(name, shape, top @ frame((x, y, z), (0, lean, 1), (0, 1, 0)), root)
    for name, x, y in (('StickLeft', -47, 14), ('StickRight', 24, -14)):
        s = Shape().lathe([(16.5, -2), (16.5, 1.2), (15.4, 2), (14.4, 1.6)], plate, 56).lathe([(14.6, 1.8), (13, -1), (6, -2)], dark, 56, caps=(False, True))
        on_top(name+'Well', s, x, y, 14.2)
        cap = Shape().lathe([(6, -1), (5.4, 6), (6, 8), (11, 10), (12.4, 11), (12.6, 13), (12, 14), (10.6, 14.2), (9.6, 13), (6, 12), (.2, 11.7)], soft, 64)
        on_top(name, cap, x, y, 14.2)
    cross = Shape()
    for turn in range(2):
        cross.slab(box(9.6, 27, 1.6), -1, 5, plate, 1.1, at=Matrix.Rotation(turn*pi/2, 4, 'Z'))
    cross.lathe([(3.4, 4), (3.4, 5.05), (2.8, 5.1), (.2, 5.02)], shell, 32)
    on_top('Cross', cross, -24, -14, 14.6)
    on_top('CrossWell', Shape().lathe([(17.4, -2), (17.4, 1), (16.4, 1.6), (15, .8), (.2, .4)], shell, 56), -24, -14, 14.2)
    for k, x, y in (('A', 47, 1), ('B', 60, 14), ('X', 34, 14), ('Y', 47, 27)):
        s = Shape().lathe([(7, -2), (7, .8), (6.4, 1.2)], dark, 40)
        s.lathe([(5.9, 0), (5.9, 4), (5.4, 5), (4.4, 5.5), (.1, 6)], plate, 48)
        letter = word(k, 7.4, Matrix.Translation((0, 0, 6.05)), letters[k])
        s.add(letter.v, [f for f, _, _ in letter.f], letters[k], False)
        on_top(k, s, x, y, 13.4 if k in 'XA' else 12.4)
    for name, x in (('Back', -13), ('Start', 13)):
        s = Shape().slab(box(10, 6, 2.9), -1, 3, plate, .9)
        for i in (-1, 0, 1):
            s.slab(box(4.6 if name == 'Start' or i else 3, .7, 0, 0, i*1.5), 2.9, 3.15, ink, .05)
        on_top(name, s, x, 15, 14.6)
    on_top('Guide', button(6.4, 2.6, steel, .2), 0, 27, 14)
    for s, name in ((-1, 'Left'), (1, 'Right')):
        bumper = Shape().loft([[(s*x, y+q, z+p) for p, q in oval(5.2, 4.6, 3, 28)] for x, y, z in ((19, 40.4, 6), (20, 41.6, 6), (30, 41.8, 6), (42, 39.8, 5.2), (52, 35.6, 4.2), (60, 29.6, 3), (64, 24, 2))], plate)
        put('Shoulder'+name, bumper, top, root)
        pull = Shape()
        pull.loft([[(p, q*.9+4*sin(t*2.6), -20*t+3) for p, q in oval(10.5-3*t, 7.4-2.4*t, 2.8, 36)] for t in [i/10 for i in range(11)]], plate)
        put('Trigger'+name, pull, top @ Matrix.Translation((s*45, 36.5, -5)) @ Matrix.Rotation(-s*.28, 4, 'Z'), root)
    return root


for make, file in ((stick, 'stick.glb'), (gamepad, 'gamepad.glb')):
    top_ = make()
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/file), use_selection=True, export_apply=True, export_yup=True, export_texcoords=False)
    print(file, sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in bpy.context.scene.objects), 'faces', (HERE/file).stat().st_size//1024, 'KB')
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)

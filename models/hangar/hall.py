"""Hangar 07: the building and the equipment along its walls.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/hangar/hall.py -- /path/to/scans /path/to/hall.blend

The scans come from sources.py. hall_light.py bakes the light of the saved file and writes the game's files.
Metres as in the game: x to starboard, y up from the floor at -2, z towards the tail.
"""
import json
import os
import sys
from math import atan2, ceil, cos, pi, radians, sin, tau

import bmesh
import bpy
from mathutils import Matrix, Vector

SCANS, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
FLOOR, EAVES, RIDGE = -2.0, 10.7, 13.7
HALF, FRONT, REAR = 20.0, -23.4, 24.0
FRAMES = [-21.6 + 5.6 * i for i in range(9)]
SIDES = (-1, 1)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def roof(x):
    return RIDGE - (RIDGE - EAVES) * abs(x) / HALF


def paint(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


class Part:
    """One mesh of the game, gathered face by face."""

    def __init__(self, name):
        self.name, self.verts, self.faces, self.mats, self.slots, self.smooth = name, [], [], [], [], []
        self.charts = []

    def slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, mat, points, smooth=False):
        start = len(self.verts)
        self.verts.extend(Vector(p) for p in points)
        self.faces.append(tuple(range(start, start + len(points))))
        self.slots.append(self.slot(mat))
        self.smooth.append(smooth)

    def rings(self, mat, rings, smooth=False, caps=True):
        start, n, k = len(self.verts), len(rings[0]), self.slot(mat)
        for ring in rings:
            self.verts.extend(Vector(p) for p in ring)
        for i in range(len(rings) - 1):
            for j in range(n):
                a, b = start + i * n + j, start + i * n + (j + 1) % n
                self.faces.append((a, b, b + n, a + n))
                self.slots.append(k)
                self.smooth.append(smooth)
        if caps:
            last = start + (len(rings) - 1) * n
            for face in (tuple(range(start, start + n))[::-1], tuple(range(last, last + n))):
                self.faces.append(face)
                self.slots.append(k)
                self.smooth.append(False)

    def beam(self, mat, a, b, wide, deep, up=Y, step=1.4, off=(0, 0)):
        """A bar with cuts every step, so that light at its corners can vary along it."""
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        side = way.cross(up).normalized()
        high = side.cross(way)
        n = max(1, ceil((b - a).length / step))
        self.rings(mat, [[a.lerp(b, i / n) + side * (off[0] + s * wide / 2) + high * (off[1] + h * deep / 2)
                          for s, h in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for i in range(n + 1)])

    def box(self, mat, low, high, step=1.4):
        low, high = Vector(low), Vector(high)
        size = high - low
        axis = max(range(3), key=lambda i: size[i])
        middle = (low + high) / 2
        a, b = middle.copy(), middle.copy()
        a[axis], b[axis] = low[axis], high[axis]
        up = Z if axis == 1 else Y
        way = (b - a).normalized()
        side = way.cross(up)
        self.beam(mat, a, b, abs(size.dot(side)), abs(size.dot(up)), up, step)

    def tube(self, mat, a, b, r, n=10, step=1.4, caps=True):
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        u = way.orthogonal().normalized()
        v = way.cross(u)
        k = max(1, ceil((b - a).length / step))
        self.rings(mat, [[a.lerp(b, i / k) + (u * cos(tau * j / n) + v * sin(tau * j / n)) * r for j in range(n)]
                         for i in range(k + 1)], True, caps)

    def pipe(self, mat, points, r, n=8):
        for a, b in zip(points, points[1:]):
            self.tube(mat, a, b, r, n)

    def ibeam(self, mat, a, b, deep, wide, up=Y, thick=.016, step=1.4):
        for s in SIDES:
            self.beam(mat, a, b, wide, thick, up, step, (0, s * (deep - thick) / 2))
        self.beam(mat, a, b, thick * .7, deep - 2 * thick, up, step)

    def corner(self, mat, a, b, size, up=Y, thick=.01, flip=1):
        """An angle section."""
        self.beam(mat, a, b, size, thick, up, 1.4, (0, 0))
        self.beam(mat, a, b, thick, size, up, 1.4, (flip * (size - thick) / 2, -size / 2))

    def panel(self, mat, origin, u, v, cuts_u, cuts_v, holes=(), chart=True, back=False):
        """A flat sheet with openings. It gets one rectangle of the sheet of light."""
        origin, u, v = Vector(origin), Vector(u), Vector(v)
        first = len(self.faces)
        for i, (a, b) in enumerate(zip(cuts_u, cuts_u[1:])):
            for j, (c, d) in enumerate(zip(cuts_v, cuts_v[1:])):
                if (i, j) in holes:
                    continue
                self.face(mat, [origin + u * p + v * q for p, q in ((a, c), (b, c), (b, d), (a, d))[::-1 if back else 1]])
        if chart:
            self.charts.append((first, len(self.faces), origin, u, v,
                                cuts_u[0], cuts_v[0], cuts_u[-1] - cuts_u[0], cuts_v[-1] - cuts_v[0]))

    def build(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([(p.x, -p.z, p.y) for p in self.verts], [], self.faces)
        for m in self.mats:
            mesh.materials.append(paint(m))
        mesh.polygons.foreach_set("material_index", self.slots)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        ob = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(ob)
        if self.charts:
            self.unwrap(mesh)
        return ob

    def unwrap(self, mesh):
        """Lay the panels on one square sheet, tallest first, all at the same scale."""
        def lay(scale):
            pad, x, y, shelf, places = .004, .004, .004, 0, {}
            for i in sorted(range(len(self.charts)), key=lambda i: -min(self.charts[i][7:9])):
                w, h = self.charts[i][7] * scale, self.charts[i][8] * scale
                turned = h > w
                if turned:
                    w, h = h, w
                if x + w + pad > 1:
                    x, y, shelf = pad, y + shelf + pad, 0
                if x + w + pad > 1 or y + h + pad > 1:
                    return None
                places[i] = (x, y, turned)
                x += w + pad
                shelf = max(shelf, h)
            return places
        scale = .2
        while not lay(scale):
            scale *= .985
        places = lay(scale)
        print("#", self.name, "%.1f cm per texel of 2048" % (100 / (2048 * scale)))
        mesh.uv_layers.new(name="UVMap")
        light = mesh.uv_layers.new(name="Light")
        for i, (first, last, origin, u, v, u0, v0, w, h) in enumerate(self.charts):
            x, y, turned = places[i]
            for f in range(first, last):
                poly = mesh.polygons[f]
                for loop, k in zip(poly.loop_indices, self.faces[f]):
                    d = self.verts[k] - origin
                    p, q = (d.dot(u) - u0) * scale, (d.dot(v) - v0) * scale
                    light.data[loop].uv = (x + q, y + p) if turned else (x + p, y + q)


def words(part, mat, text, at, size, right=X, up=Y, font=None, align="CENTER"):
    curve = bpy.data.curves.new("Type", "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y, curve.fill_mode = text, size, align, "CENTER", "FRONT"
    if font:
        curve.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new("Type", curve)
    scene.collection.objects.link(ob)
    mesh = ob.to_mesh()
    for p in mesh.polygons:
        part.face(mat, [Vector(at) + right * mesh.vertices[i].co.x + up * mesh.vertices[i].co.y for i in p.vertices])
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)


# ---- The shell -------------------------------------------------------------------------------------------------

SOLE = .75            # Top of the masonry.
GLASS = (5.2, 7.9)    # The glazed strip of the side walls.
LEAF_TOP, LEAF = 8.3, 10.0
DOOR_GLASS = (1.3, 2.9)
floor, shell = Part("Floor"), Part("Shell")
glass, frames = Part("Glass"), Part("Frames")

floor.panel("Floor", (0, FLOOR, 0), X, -Z, [-HALF, 0, HALF], [-REAR, -12, 0, 12, -FRONT])
apron = Part("Apron")
for i in range(12):
    for j in range(8):
        a, b = -60 + 10 * i, FRONT - .05 - 7.5 * j
        apron.face("Apron", [(a, FLOOR - .03, b - 7.5), (a, FLOOR - .03, b), (a + 10, FLOOR - .03, b), (a + 10, FLOOR - .03, b - 7.5)])


def glaze(part, origin, u, v, a, b, c, d, across, rows=2):
    """Panes in a steel frame with glazing bars."""
    origin, u, v = Vector(origin), Vector(u), Vector(v)
    out = u.cross(v)
    glass.face("Glass", [origin + u * p + v * q for p, q in ((a, c), (b, c), (b, d), (a, d))])
    n = max(1, round((b - a) / across))
    for i in range(n + 1):
        t = a + (b - a) * i / n
        wide = .07 if i in (0, n) else .035
        part.beam("Window frame", origin + u * t + v * c, origin + u * t + v * d, wide, .06, out)
    for j in range(rows + 1):
        t = c + (d - c) * j / rows
        part.beam("Window frame", origin + u * a + v * t, origin + u * b + v * t, .07 if j in (0, rows) else .035, .06, out)


for s in SIDES:
    x = s * HALF
    u = Z * s     # Faces look inwards.
    cuts = sorted([FRONT * s, REAR * s] + [s * (z + d) for z in FRAMES for d in (-.45, .45) if z + d < REAR and z + d > FRONT])
    bays = {i for i in range(len(cuts) - 1) if cuts[i + 1] - cuts[i] > 3}
    shell.panel("Masonry", (x - s * .12, 0, 0), u, Y, [FRONT * s, REAR * s][::s], [FLOOR, SOLE])
    shell.panel("Cladding", (x, 0, 0), u, Y, cuts, [SOLE, GLASS[0], GLASS[1], EAVES], {(i, 1) for i in bays})
    frames.box("Coping", (min(x, x - s * .16), SOLE, FRONT), (max(x, x - s * .16), SOLE + .05, REAR))
    for i in bays:
        glaze(frames, (x + s * .03, 0, 0), u, Y, cuts[i], cuts[i + 1], *GLASS, 1.16, 2)
        frames.box("Window frame", (min(x, x - s * .11), GLASS[0] - .05, min(cuts[i] * s, cuts[i + 1] * s)),
                   (max(x, x - s * .11), GLASS[0], max(cuts[i] * s, cuts[i + 1] * s)))

    # The roof, with a strip of roof lights in every other bay.
    run = (HALF ** 2 + (RIDGE - EAVES) ** 2) ** .5
    slope = Vector((-s * HALF / run, (RIDGE - EAVES) / run, 0))
    cut_z = sorted([FRONT, REAR] + [z + d for z in FRAMES[1:8:2] for d in (2.1, 3.5)])
    lights = {(i, j) for i in range(1, len(cut_z) - 1, 2) for j in (1, 3)}
    lines = [0, 4.2, 9.0, 12.2, 17.0, run]
    shell.panel("Roof sheet", (x, EAVES, 0), Z * -s, slope, [c * -s for c in cut_z][::-s], lines,
                {(i if s < 0 else len(cut_z) - 2 - i, j) for i, j in lights}, back=True)
    for i, j in lights:
        glass.face("Roof light", [Vector((x, EAVES + .02, 0)) + slope * p + Z * q for q, p in
                                  ((cut_z[i], lines[j]), (cut_z[i + 1], lines[j]), (cut_z[i + 1], lines[j + 1]), (cut_z[i], lines[j + 1]))][::s])

# The rear gable.
for low, high, mat, z in ((FLOOR, SOLE, "Masonry", REAR - .12), (SOLE, EAVES, "Cladding", REAR)):
    shell.panel(mat, (0, 0, z), -X, Y, [-HALF, 0, HALF], [low, high])
for s in SIDES:
    first = len(shell.faces)
    shell.face("Cladding", [(0, EAVES, REAR), (s * HALF, EAVES, REAR), (0, RIDGE, REAR)][::-s])
    shell.charts.append((first, first + 1, Vector((0, EAVES, REAR)), X * s, Y, 0, 0, HALF, RIDGE - EAVES))
    first = len(shell.faces)
    shell.face("Cladding", [(0, EAVES, FRONT), (s * HALF, EAVES, FRONT), (0, RIDGE, FRONT)][::s])
    shell.charts.append((first, first + 1, Vector((0, EAVES, FRONT)), X * s, Y, 0, 0, HALF, RIDGE - EAVES))
    # Beside the opening, and over it.
    lo, hi = sorted((s * (LEAF + .05), s * HALF))
    shell.panel("Masonry", (0, 0, FRONT + .12), X, Y, [lo, hi], [FLOOR, SOLE])
    shell.panel("Cladding", (0, 0, FRONT), X, Y, [lo, hi], [SOLE, EAVES])
shell.panel("Cladding", (0, 0, FRONT), X, Y, [-LEAF - .05, LEAF + .05], [LEAF_TOP, EAVES])
frames.box("Coping", (-HALF, SOLE, REAR - .16), (HALF, SOLE + .05, REAR))

# Sliding leaves: two trussed panels each, with windows and a hazard stripe at the foot.
leaves = []
for s, name in ((-1, "Port"), (1, "Starboard")):
    leaf = Part("Door" + name)
    z = FRONT + .62
    lo, hi = sorted((s * .02, s * LEAF))
    cuts = [lo] + [lo + (hi - lo) * k for k in (.045, .49, .51, .955)] + [hi]
    # Corners stay beside the bars: under one they would know no light.
    fine_u = sorted(set(cuts) | {lo + t + d for t in range(1, 10) if t != 5 for d in (-.16, .16)} | {lo + t + .5 for t in range(10)})
    fine_v = sorted({FLOOR + .06, LEAF_TOP + .1, DOOR_GLASS[0], DOOR_GLASS[1], -.95, -.4, .15, .7, 3.7, 5.5, 7.35}
                    | {h + d for h in (FLOOR + .5, 4.6, 6.4) for d in (-.16, .16)} | {DOOR_GLASS[0] - .16, DOOR_GLASS[1] + .16, LEAF_TOP - .16})
    leaf.panel("Door sheet", (0, 0, z), X, Y, fine_u, fine_v,
               {(i, fine_v.index(DOOR_GLASS[0])) for i, a in enumerate(fine_u[:-1]) if any(b - .01 < a < c - .01 for b, c in ((cuts[1], cuts[2]), (cuts[3], cuts[4])))},
               chart=False)
    for a, b in ((cuts[1], cuts[2]), (cuts[3], cuts[4])):
        keep = len(glass.faces)
        glaze(leaf, (0, 0, z - .02), X, Y, a, b, *DOOR_GLASS, .9, 2)
        # The panes ride on their leaf.
        points = [glass.verts[i] for i in glass.faces[keep]]
        for store in (glass.faces, glass.slots, glass.smooth):
            store.pop()
        del glass.verts[-4:]
        leaf.face("Glass", points)
    for t in (lo + .04, (lo + hi) / 2 - .04, (lo + hi) / 2 + .04, hi - .04):
        leaf.box("Door frame", (t - .045, FLOOR + .06, z), (t + .045, LEAF_TOP + .1, z + .14))
    for t in range(1, 10):
        if t != 5:
            leaf.box("Door frame", (lo + t - .025, DOOR_GLASS[1], z), (lo + t + .025, LEAF_TOP, z + .08))
            leaf.box("Door frame", (lo + t - .025, FLOOR + .5, z), (lo + t + .025, DOOR_GLASS[0], z + .08))
    for h in (FLOOR + .5, DOOR_GLASS[0], DOOR_GLASS[1], 4.6, 6.4, LEAF_TOP):
        leaf.box("Door frame", (lo, h - .045, z), (hi, h + .045, z + .12))
    for a in (lo, (lo + hi) / 2):
        for f in SIDES:
            c, d = (a, a + 5)[::f]
            leaf.beam("Door frame", (c, DOOR_GLASS[1], z + .05), (d, LEAF_TOP, z + .05), .06, .05, Z)
    leaf.box("Hazard", (lo, FLOOR + .06, z + .001), (hi, FLOOR + .36, z + .035))
    leaf.box("Rubber", (s * .0 - .03, FLOOR + .05, z - .05), (s * .0 + .03, LEAF_TOP, z + .1))
    for t in (.6, 4.4, 5.6, 9.4):       # Rollers in the rail of the floor.
        leaf.tube("Bare steel", (s * t, FLOOR + .06, z - .04), (s * t, FLOOR + .06, z + .06), .075, 14)
        leaf.box("Door frame", (s * t - .1, FLOOR + .06, z - .02), (s * t + .1, FLOOR + .24, z + .1))
    # Wicket door, handle and closer in the inner panel.
    if s > 0:
        leaf.box("Door grey", (6.3, FLOOR + .1, z + .02), (7.25, FLOOR + 2.2, z + .07))
        leaf.box("Bare steel", (6.42, -1.0, z + .07), (6.46, -.72, z + .13))
        leaf.box("Bare steel", (6.38, -.98, z + .13), (6.5, -.955, z + .15))
        for h in (-1.7, -.85, 0):
            leaf.tube("Bare steel", (7.27, h, z + .08), (7.27, h + .1, z + .08), .014)
    leaves.append(leaf)
steel = Part("Steel")
for dz in (.52, .72):
    steel.box("Bare steel", (-HALF + .2, FLOOR - .02, FRONT + dz - .02), (HALF - .2, FLOOR + .012, FRONT + dz + .02))
steel.box("Structure", (-HALF, LEAF_TOP, FRONT + .72), (HALF, LEAF_TOP + .3, FRONT + .78))
steel.box("Structure", (-HALF, LEAF_TOP + .12, FRONT + .3), (HALF, LEAF_TOP + .34, FRONT + .56))
for x in range(-19, 20, 2):
    steel.box("Structure", (x - .04, LEAF_TOP, FRONT + .05), (x + .04, LEAF_TOP + .42, FRONT + .76))

# ---- Steelwork -------------------------------------------------------------------------------------------------

CHORD = 9.98
for f, z in enumerate(FRAMES):
    for s in SIDES:
        x = s * (HALF - .34)
        steel.ibeam("Structure", (x, FLOOR + .35, z), (x, EAVES - .1, z), .44, .24, X, .02)
        steel.box("Plinth", (x - .34, FLOOR, z - .27), (x + .34 if s < 0 else x + .34, FLOOR + .33, z + .27))
        steel.box("Structure", (x - .28, FLOOR + .33, z - .2), (x + .28, FLOOR + .36, z + .2))
        for a in SIDES:
            for b in SIDES:
                steel.tube("Bare steel", (x + a * .23, FLOOR + .36, z + b * .15), (x + a * .23, FLOOR + .41, z + b * .15), .02, 6)
        # Impact guard in warning colours.
        steel.box("Hazard", (x - s * .26 - .012, FLOOR + .36, z - .125), (x - s * .26 + .012, FLOOR + 1.5, z + .125))
        steel.beam("Structure", (x - s * .1, EAVES - 1.5, z), (x - s * 1.4, CHORD, z), .1, .1)
        # Truss: chords of two angles, webs between them.
        top = lambda t: Vector((s * (HALF - .3) * (1 - t), roof(s * (HALF - .3) * (1 - t)) - .26, z))
        low = lambda t: Vector((s * (HALF - .3) * (1 - t), CHORD, z))
        for d in SIDES:
            steel.corner("Structure", top(0) + Z * d * .06, top(1) + Z * d * .06, .1, Y, .012, d)
            steel.corner("Structure", low(0) + Z * d * .06, low(1) + Z * d * .06, .1, -Y, .012, d)
        n = 8
        for i in range(n):
            a, b, m = i / n, (i + 1) / n, (i + .5) / n
            steel.beam("Structure", low(a), top(m), .06, .06, Z, 1.8)
            steel.beam("Structure", top(m), low(b), .06, .06, Z, 1.8)
            if i % 2:
                steel.beam("Structure", low(b), top(b), .05, .05, Z, 1.8)
            steel.box("Structure", low(b) + Vector((-.13, -.02, -.012)), low(b) + Vector((.13, .2, .012)))
    if f in (0, 3, 4, 7):       # Crossed tie rods in the plane of the roof.
        for s in SIDES:
            for a, b in ((19.4, 10), (10, 19.4), (9.8, .3), (.3, 9.8)):
                steel.tube("Bare steel", (s * a, roof(a) - .2, z), (s * b, roof(b) - .2, z + 5.6), .011, 6, 2.5)
            for a, b in ((-1.2, 4.9), (4.9, -1.2)):
                steel.tube("Bare steel", (s * (HALF - .14), a, z), (s * (HALF - .14), b, z + 5.6), .011, 6, 2.5)
for s in SIDES:
    for i in range(10):       # Purlins.
        x = s * (1 + 2.08 * i)
        steel.beam("Structure", (x, roof(x) - .1, FRONT), (x, roof(x) - .1, REAR), .012, .18, Y, 2.8)
        for e in SIDES:
            steel.beam("Structure", (x + e * .03, roof(x) - .1 + e * .085, FRONT), (x + e * .03, roof(x) - .1 + e * .085, REAR), .06, .012, Y, 2.8)
    for h in (2.6, 4.75, 8.35, 9.6):       # Sheeting rails.
        steel.box("Structure", (s * HALF - .12 if s > 0 else -HALF, h - .08, FRONT), (HALF if s > 0 else -HALF + .12, h + .08, REAR), 2.8)
    for h in (2.6, 4.75, 6.9, 9.2):
        lo, hi = sorted((s * .4, s * HALF))
        steel.box("Structure", (lo, h - .08, REAR - .12), (hi, h + .08, REAR), 2.8)
        lo, hi = sorted((s * (LEAF + .3), s * HALF))
        steel.box("Structure", (lo, h - .08, FRONT), (hi, h + .08, FRONT + .12), 2.8)
for x in (-13.3, -6.7, 0, 6.7, 13.3):       # Wind posts of the gable.
    steel.ibeam("Structure", (x, FLOOR, REAR - .2), (x, roof(x) - .2, REAR - .2), .3, .18, Z, .014)
for x in (-10.4, 10.4):
    steel.ibeam("Structure", (x, FLOOR, FRONT + .2), (x, roof(x) - .2, FRONT + .2), .34, .24, Z, .018)

# Ducts, sprinkler mains, cable trays and conduits under the roof.
for s in SIDES:
    x = s * 9.2
    y = 10.62
    steel.tube("Duct", (x, y, -20), (x, y, 21), .33, 24, 1.9)
    for i in range(22):
        z = -20 + i * 1.95
        steel.tube("Duct", (x, y, z - .02), (x, y, z + .02), .345, 24)
        if i % 3 == 1:
            steel.box("Duct", (x - .16, y - .47, z + .6), (x + .16, y - .3, z + 1.1))
            steel.beam("Bare steel", (x - .3, y, z + .3), (x - .3, 11.9, z + .3), .012, .012, Z)
            steel.beam("Bare steel", (x + .3, y, z + .3), (x + .3, 11.9, z + .3), .012, .012, Z)
    for x, r in ((s * 4.6, .055), (s * 14.7, .055)):
        steel.tube("Sprinkler", (x, 10.32, -22), (x, 10.32, 23), r, 10, 2.8)
        for i in range(15):
            steel.tube("Sprinkler", (x, 10.32, -21 + 3 * i), (x, 10.12, -21 + 3 * i), .014, 6)
            steel.tube("Brass", (x, 10.12, -21 + 3 * i), (x, 10.07, -21 + 3 * i), .022, 6)
    x = s * 12.1
    for e in SIDES:
        steel.box("Galvanized", (x + e * .15 - .006, 10.12, -22), (x + e * .15 + .006, 10.2, 23), 2.8)
    for i in range(60):
        steel.box("Galvanized", (x - .15, 10.12, -21.9 + .75 * i), (x + .15, 10.132, -21.87 + .75 * i))
    for i, r in enumerate((.02, .014, .024, .016, .012)):
        steel.tube("Cable", (x - .1 + i * .05, 10.14 + r, -22), (x - .1 + i * .05, 10.14 + r, 23), r, 6, 2.8)

# ---- Galleries: they fade away on the side of a distant camera. ---------------------------------------------------

DECK, INNER, OUTER = 2.1, 17.55, 19.35
sides = {}
for s, name in ((-1, "Port"), (1, "Starboard")):
    g = sides[s] = Part("Gallery" + name)
    lo, hi = sorted((s * INNER, s * OUTER))
    for k in range(16):
        a = FRONT + .9 + k * 2.88
        g.face("Grating", [(lo, DECK, a), (lo, DECK, a + 2.86), (hi, DECK, a + 2.86), (hi, DECK, a)])
        for x0, x1 in ((lo + .06, (lo + hi) / 2), ((lo + hi) / 2, hi - .06)):       # Clear of the beams, that would hide its corners from the light.
            for z0 in (a, a + 1.43):
                g.face("Grating", [(x0, DECK - .03, z0), (x1, DECK - .03, z0), (x1, DECK - .03, z0 + 1.43), (x0, DECK - .03, z0 + 1.43)])
    for x in (INNER, OUTER):
        g.ibeam("Structure", (s * x, DECK - .13, FRONT + .8), (s * x, DECK - .13, REAR - 1), .2, .1, Y, .012)
    g.box("Rail yellow", (s * INNER - .004, DECK + .02, FRONT + .8), (s * INNER + .004, DECK + .13, REAR - 1), 1.9)
    for h, r in ((1.1, .024), (.6, .019)):
        g.tube("Rail yellow", (s * INNER, DECK + h, FRONT + .8), (s * INNER, DECK + h, REAR - 1), r, 10, 1.9)
        g.tube("Rail yellow", (s * INNER, DECK + h, FRONT + .8), (s * OUTER, DECK + h, FRONT + .8), r, 10)
    for k in range(25):
        z = FRONT + .8 + k * 1.9
        g.tube("Rail yellow", (s * INNER, DECK - .1, z), (s * INNER, DECK + 1.1, z), .022, 10, .7)
        g.box("Rail yellow", (s * INNER - .012, DECK - .2, z - .05), (s * INNER + .012, DECK - .04, z + .05))
    for z in FRAMES:
        g.beam("Structure", (s * (INNER - .03), DECK - .17, z), (s * (HALF - .5), DECK - .17, z), .1, .14)
        g.beam("Structure", (s * (INNER + .25), DECK - .24, z), (s * (HALF - .5), DECK - 1.35, z), .08, .08)
        # A conduit runs down every column.
        g.tube("Galvanized", (s * (HALF - .6), DECK - .3, z + .16), (s * (HALF - .6), FLOOR + 1.6, z + .16), .012, 8)
    for k, (h, r) in enumerate(((3.9, .03), (4.02, .022), (4.12, .022))):       # Pipes along the wall.
        g.tube(("Air line", "Galvanized", "Galvanized")[k], (s * (HALF - .2), h, FRONT + .3), (s * (HALF - .2), h, REAR - .3), r, 8, 2.8)

# Stairs up to the port gallery, along the wall.
g = sides[-1]
low, high = Vector((-18.45, FLOOR, 13.2)), Vector((-18.45, DECK, 17.6))
for e in SIDES:
    x = X * (e * .42)
    g.beam("Structure", low + x, high + x, .05, .24)
    g.pipe("Rail yellow", [low + x, low + x + Y * 1.0, high + x + Y * 1.1, high + x], .021, 10)
    g.tube("Rail yellow", low + x + Y * .55, high + x + Y * .6, .016, 8)
    for t in (.33, .66):
        m = low.lerp(high, t) + x
        g.tube("Rail yellow", m, m + Y * 1.03, .02, 8)
for i in range(1, 20):
    m = low.lerp(high, i / 20)
    g.box("Grating", m + Vector((-.4, -.015, -.12)), m + Vector((.4, .015, .12)))
    g.box("Rail yellow", m + Vector((-.4, .012, -.13)), m + Vector((.4, .018, -.09)))

# ---- Benches, doors, signs --------------------------------------------------------------------------------------


def bench(g, s, z, length=2.4, x=18.15):
    a, b = z - length / 2, z + length / 2
    top = FLOOR + .95
    g.box("Bench top", (s * x - .36, top - .055, a), (s * x + .36, top, b), .6)
    g.box("Bare steel", (s * x - s * .365 - .006, top - .06, a), (s * x - s * .365 + .006, top + .004, b), .6)
    for e in (a + .06, b - .06):
        for w in (-.31, .31):
            g.box("Bench green", (s * x + w - .03, FLOOR, e - .03), (s * x + w + .03, top - .055, e + .03))
        g.box("Bench green", (s * x - .3, FLOOR + .14, e - .02), (s * x + .3, FLOOR + .2, e + .02))
    g.box("Bench green", (s * x - .34, FLOOR + .2, a + .04), (s * x + .34, FLOOR + .225, b - .04), .6)
    g.box("Bench green", (s * x - .33, top - .13, a + .08), (s * x + .33, top - .06, b - .08), .6)
    for k in range(2):       # Drawers at one end.
        g.box("Bench green", (s * x - .34, top - .36 - k * .22, b - .72), (s * x + .3, top - .15 - k * .22, b - .1))
        g.box("Bare steel", (s * x - s * .355 - .008, top - .27 - k * .22, b - .5), (s * x - s * .355 + .008, top - .25 - k * .22, b - .32))
    # Perforated board with tools on the wall behind.
    wall = s * (HALF - .52)
    g.box("Board", (wall - .012, top + .25, a), (wall + .012, top + 1.15, b), .6)
    for e in (a + .1, b - .1):
        g.box("Bench green", (wall + s * .012 - .02, FLOOR, e - .02), (wall + s * .012 + .02, top + 1.15, e + .02))


signs = Part("Signs")
FONT = next((p for p in ("/usr/share/fonts/liberation/LiberationSansNarrow-Bold.ttf", "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
                         "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf") if os.path.exists(p)), None)
print("# font", FONT)
for s in SIDES:
    words(signs, "Sign blue", "07", (s * 16.4, 5.9, REAR - .06), 4.4, -X, Y, FONT)
    words(signs, "Sign blue", "07", (s * 15.2, 5.6, FRONT + .06), 3.6, X, Y, FONT)
words(signs, "Sign blue", "HANGAR 07", (-3.35, 8.02, REAR - .06), .95, -X, Y, FONT)
words(signs, "Sign red", "NO SMOKING", (10.0, 1.75, REAR - .16), .34, -X, Y, FONT)
for s in SIDES:
    for z in FRAMES[1:8:3]:
        words(signs, "Sign blue", "%d" % (FRAMES.index(z) + 1), (s * (HALF - .585), 1.25, z), .34, Z * s, Y, FONT)
back = Part("Rear")
# Roller shutter and a personnel door in the gable.
lo, hi = -13.05, -8.4
z = REAR - .19
back.box("Shutter", (lo, FLOOR, z), (hi, FLOOR + 3.7, z + .04), .8)
back.box("Structure", (lo - .14, FLOOR, z - .09), (lo, FLOOR + 3.9, z + .06))
back.box("Structure", (hi, FLOOR, z - .09), (hi + .14, FLOOR + 3.9, z + .06))
back.box("Structure", (lo - .14, FLOOR + 3.68, z - .3), (hi + .14, FLOOR + 4.25, z + .06), .8)
back.box("Hazard", (lo, FLOOR, z - .02), (hi, FLOOR + .16, z + .02), .8)
back.box("Door grey", (8.9, FLOOR + .02, z), (9.95, FLOOR + 2.12, z + .05), .5)
for a, b in (((8.8, 0), (8.9, 2.2)), ((9.95, 0), (10.05, 2.2)), ((8.8, 2.12), (10.05, 2.22))):
    back.box("Structure", (a[0], FLOOR + a[1], z - .04), (b[0], FLOOR + b[1], z + .06), .5)
back.box("Bare steel", (9.02, FLOOR + .95, z - .1), (9.8, FLOOR + 1.0, z - .06))
for x in (9.05, 9.77):
    back.box("Bare steel", (x - .03, FLOOR + .9, z - .08), (x + .03, FLOOR + 1.05, z))
back.box("Exit sign", (9.1, FLOOR + 2.34, z - .06), (9.75, FLOOR + 2.56, z))
words(signs, "Sign white", "EXIT", (9.425, FLOOR + 2.45, z - .066), .17, -X, Y, FONT)
back.box("Board", (2.2, -.75, z + .02), (4.6, .72, z + .045), .5)       # Notices.
for i, (a, b, w, h) in enumerate(((2.35, -.6, .3, .42), (2.75, -.55, .21, .3), (3.05, -.62, .42, .3), (3.6, -.5, .3, .42),
                                  (4.05, -.58, .42, .6), (2.4, .02, .42, .5), (2.95, .1, .3, .42), (3.4, .12, .42, .3))):
    back.box("Paper", (a, b, z + .012), (a + w, b + h, z + .018))

work = {s: Part("Work" + n) for s, n in ((-1, "Port"), (1, "Starboard"))}
bench(work[1], 1, -11.0, 2.8)
bench(work[-1], -1, -6.0, 2.4)
# Spill pallet for the drums, pallets, and a rack for bottles.
for s, z in ((1, -15.6),):
    g = work[s]
    g.box("Rail yellow", (16.7, FLOOR, z - .72), (18.1, FLOOR + .22, z + .72), .5)
    g.box("Grating", (16.75, FLOOR + .2, z - .67), (18.05, FLOOR + .235, z + .67), .5)
for s, x, z in ((-1, 16.9, 9.3), (1, 17.2, 15.4), (1, 17.2, 16.9)):
    g = work[s]
    for e in (-.5, 0, .5):
        g.box("Pallet", (s * x - .6, FLOOR, z + e - .05), (s * x + .6, FLOOR + .1, z + e + .05), .5)
    for k in range(6):
        g.box("Pallet", (s * x - .6 + k * .22, FLOOR + .1, z - .55), (s * x - .5 + k * .22, FLOOR + .122, z + .55), .5)



def corner_of(o, right, out):
    """Boxes told as: along the wall, up from the floor, and out from the wall."""
    o = Vector((o[0], FLOOR, o[1]))

    def place(g, mat, a, h, d, step=.6):
        p, q = (o + right * a[k] + Y * h[k] + out * d[k] for k in (0, 1))
        g.box(mat, [min(v) for v in zip(p, q)], [max(v) for v in zip(p, q)], step)
    return place


WALLS = {1: lambda z: ((HALF - .36, z), Z, -X), -1: lambda z: ((-HALF + .36, z), Z, X), 0: lambda x: ((x, REAR - .3), X, -Z)}


def cabinet(g, where, paint_, drawers=(.09, .09, .12, .12, .16, .2), wide=1.1, off=.02):
    """A roller cabinet: drawers with a pull along their upper edge, a rubber top, castors."""
    b = corner_of(*where)
    b(g, paint_, (0, wide), (.13, .98), (off, off + .52))
    b(g, "Rubber", (-.01, wide + .01), (.98, 1.0), (off - .01, off + .56))
    b(g, "Bare steel", (-.012, wide + .012), (.955, .98), (off - .012, off + .562))
    h = .94
    for size in drawers:
        for a, c in ((.02, wide / 2 - .008), (wide / 2 + .008, wide - .02)):
            b(g, paint_, (a, c), (h - size + .01, h), (off + .52, off + .538))
            b(g, "Bare steel", (a + .01, c - .01), (h - .02, h - .004), (off + .538, off + .556))
        h -= size + .012
    b(g, "Rubber", (.0, wide), (.1, .13), (off, off + .54))
    for a in (.09, wide - .09):
        for d in (.08, .46):
            b(g, "Rubber", (a - .018, a + .018), (0, .1), (off + d - .05, off + d + .05))
    b(g, "Bare steel", (wide + .02, wide + .045), (.84, .865), (off + .06, off + .46))
    for d in (.06, .44):
        b(g, "Bare steel", (wide, wide + .04), (.84, .865), (off + d, off + d + .02))


def lockers(g, where, n=3):
    b = corner_of(*where)
    for i in range(n):
        a = i * .39
        b(g, "Locker", (a, a + .385), (.1, 1.9), (.01, .5), .5)
        b(g, "Locker", (a + .012, a + .373), (.13, 1.87), (.5, .515), .45)
        for h in (.3, .33, .36, 1.62, 1.65, 1.68):       # Slots for air.
            b(g, "Cable", (a + .1, a + .28), (h, h + .008), (.5145, .5165))
        b(g, "Bare steel", (a + .32, a + .34), (1.0, 1.1), (.515, .535))
        b(g, "Sign white", (a + .14, a + .25), (1.74, 1.79), (.515, .517))
    b(g, "Cable", (0, n * .39), (0, .1), (.03, .46))


def pallet_rack(g, where, wide=2.4, levels=(.95, 1.95), high=3.0):
    b = corner_of(*where)
    for a in (0, wide):
        for d in (.02, .92):
            b(g, "Rack blue", (a - .04, a + .04), (0, high), (d, d + .07), .5)
            b(g, "Rack blue", (a - .07, a + .07), (0, .012), (d - .03, d + .1))
        for k in range(5):
            b(g, "Rack blue", (a - .015, a + .015), (.25 + k * .62, .29 + k * .62), (.06, .95))
    for h in levels:
        for d in (.03, .93):
            b(g, "Rack orange", (.04, wide - .04), (h, h + .12), (d, d + .045), .5)
        for k in range(8):       # Boards.
            b(g, "Pallet", (.05, wide - .05), (h + .12, h + .14), (.05 + k * .115, .15 + k * .115), .6)


def notice(g, where, mat, text, a, h, w=.42, t=.3, size=.075):
    o, right, out = where
    b = corner_of(o, right, out)
    b(g, mat, (a, a + w), (h, h + t), (.0, .008))
    middle = Vector((o[0], FLOOR + h + t / 2, o[1])) + right * (a + w / 2) + out * .0095
    way = right if right.cross(Y).dot(out) > 0 else -right
    for k, line in enumerate(text.split("/")):
        rows = text.count("/") + 1
        words(signs, "Sign white" if mat != "Sign yellow" else "Cable", line, middle + Y * ((rows - 1) / 2 - k) * size * 1.25, size, way, Y, FONT)


cabinet(work[1], WALLS[1](-7.7), "Cabinet blue")
cabinet(work[1], WALLS[1](-6.5), "Cabinet blue", (.12, .12, .12, .12, .3))
cabinet(work[1], ((15.75, 6.9), Z, -X), "Cabinet red")
cabinet(work[1], WALLS[1](9.35), "Cabinet red", (.09, .09, .09, .12, .12, .25))
lockers(work[1], WALLS[1](10.7), 3)
pallet_rack(work[1], WALLS[1](17.75))
cabinet(work[-1], WALLS[-1](-3.7), "Cabinet red")
cabinet(work[-1], WALLS[-1](-2.45), "Cabinet red", (.12, .12, .12, .12, .3))
cabinet(work[-1], ((-15.75, -.9), Z, X), "Cabinet blue")
lockers(work[-1], WALLS[-1](2.75), 3)
pallet_rack(work[-1], WALLS[-1](18.55))
pallet_rack(back, WALLS[0](-17.6))
lockers(back, WALLS[0](.6), 4)
cabinet(back, WALLS[0](11.0), "Cabinet blue")
for s in SIDES:
    notice(work[s], WALLS[s](-20.6), "Sign red", "FIRE/POINT", 0, 1.75)
    notice(work[s], WALLS[s](-9.2), "Sign yellow", "EYE/PROTECTION", 0, 1.95, .5, .34, .062)
notice(work[1], WALLS[1](12.2), "Sign green", "FIRST AID", 0, 1.5, .44, .3)
notice(back, WALLS[0](7.9), "Sign red", "FIRE/POINT", 0, 1.75)
notice(back, WALLS[0](-7.9), "Sign yellow", "KEEP/CLEAR", 0, 1.9)

for part in (floor, apron, shell, glass, frames, steel, back, signs, *leaves, *sides.values(), *work.values()):
    part.build()

# ---- Scans ------------------------------------------------------------------------------------------------------

library, layers = {}, []       # Layers: scans and their materials, in the order of the sheets that hall_sheets.py packs.


def scan(name, budget, keep=None):
    """Bring in a scan once, joined, on the floor at its centre and within its budget of triangles."""
    key = (name, keep)
    if key in library:
        return library[key]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SCANS, name, name + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    pieces = [o for o in new if o.type == "MESH" and o.data.materials and (not keep or o.name.split(".")[0] in keep)]
    bm = bmesh.new()
    kind = bm.faces.layers.int.new("kind")
    for o in pieces:
        m = o.data.copy()
        m.transform(o.matrix_world)
        n = len(bm.faces)
        bm.from_mesh(m)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            title = o.data.materials[f.material_index].name
            title = title[:-4] if title[-4:-3] == "." else title
            if title.endswith("_glass"):       # Small panes of gauges and lamps: the parts behind them stay.
                f[kind] = -1
            else:
                if (name, title) not in layers:
                    layers.append((name, title))
                f[kind] = layers.index((name, title))
            f.material_index = 0
        bpy.data.meshes.remove(m)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[kind] < 0], context="FACES")
    mesh = bpy.data.meshes.new(name)
    if len(bm.loops.layers.uv) > 1:
        bm.loops.layers.uv.remove(bm.loops.layers.uv[1])
    sheet = bm.loops.layers.uv.new("Layer")
    for f in bm.faces:
        for corner in f.loops:
            corner[sheet].uv = (f[kind], 1)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.clear()
    mesh.materials.append(paint("Scan"))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    lo = Vector([min(v.co[i] for v in mesh.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in mesh.vertices) for i in range(3)])
    mesh.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    mesh.calc_loop_triangles()
    count = len(mesh.loop_triangles)
    if count > budget:
        ob = bpy.data.objects.new("Thin", mesh)
        scene.collection.objects.link(ob)
        m = ob.modifiers.new("Thin", "DECIMATE")
        m.ratio, m.use_collapse_triangulate = budget / count, True
        thin = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob, do_unlink=True)
        mesh = thin
    # Light is kept at the corners: wide plates need some away from their edges, or a shelf is as dark as its corners.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for _ in range(3):
        wide = [e for e in bm.edges if e.calc_length() > .26]
        if not wide:
            break
        bmesh.ops.subdivide_edges(bm, edges=wide, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(mesh)
    bm.free()
    library[key] = mesh
    return mesh


groups = {}
# Triangles per scan: enough for a visitor in the aisle, five metres away.
BUDGETS = {
    "hanging_industrial_lamp": 700, "cardboard_box_01": 500, "tool_cart": 5000, "metal_tool_chest": 4500,
    "industrial_storage_cart": 4500, "metal_jerrycan_green": 1800, "portable_generator": 7000, "portable_welding_cart": 7000,
    "old_military_compressor": 10000, "drill_press_01": 7000, "ladder_sectioned_01": 4000, "korean_fire_extinguisher_01": 2200, "barrel_03": 1500,
    "old_tyre": 1100, "worn_metal_rack": 2200, "hand_truck": 3000, "power_box_01": 3000, "utility_box_01": 1200, "metal_toolbox": 2200,
    "plastic_crate_03": 1600, "industrial_pastic_container": 1600, "lubricant_spray": 700, "combination_wrench": 500, "adjustable_wrench": 800,
    "bench_vice_01": 4000, "metal_stool_02": 2000, "metal_trash_can": 2500, "fire_alarm": 700, "WetFloorSign_01": 600,
}


def put(group, name, x, z, turn=0, y=FLOOR, size=1.0, tilt=(0, 0), keep=None):
    """Stand a scan at a place. turn: degrees about the vertical. tilt: degrees about its own x and depth."""
    mesh = scan(name, BUDGETS[name], keep).copy()
    m = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Rotation(radians(tilt[0]), 4, "X") \
        @ Matrix.Rotation(radians(tilt[1]), 4, "Y") @ Matrix.Scale(size, 4)
    mesh.transform(m)
    groups.setdefault(group, []).append(mesh)


R, L, B = "EquipmentStarboard", "EquipmentPort", "EquipmentRear"
TOP = FLOOR + .95
# Starboard, from the doors to the tail.
put(R, "korean_fire_extinguisher_01", 18.9, -20.4, -90)
put(R, "korean_fire_extinguisher_01", 18.9, -19.95, -80)
put(R, "portable_welding_cart", 17.6, -18.3, -70)
for i, (x, z, a) in enumerate(((17.1, -15.95, 10), (17.75, -15.9, 80), (17.1, -15.25, 200), (17.72, -15.22, 300))):
    put(R, "barrel_03", x, z, a, FLOOR + .235)
put(R, "bench_vice_01", 17.95, -12.05, -90, TOP, keep=("bench_vice_bar", "bench_vice_clamp", "bench_vice_dial", "bench_vice_frame"))
put(R, "drill_press_01", 18.2, -9.95, -90, TOP)
put(R, "metal_toolbox", 18.3, -10.8, -75, TOP)
put(R, "lubricant_spray", 18.35, -11.45, 20, TOP)
put(R, "lubricant_spray", 18.38, -11.56, 160, TOP)
put(R, "combination_wrench", 17.95, -11.2, 70, TOP)
put(R, "adjustable_wrench", 17.98, -11.4, 105, TOP, tilt=(90, 0))
put(R, "metal_stool_02", 17.0, -9.5, 15)
put(R, "metal_trash_can", 18.5, -13.2, 10, keep=("metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right", "metal_trash_can_lid"))
put(R, "tool_cart", 16.0, -7.0, 82)
put(R, "metal_tool_chest", 15.95, -7.15, -95, FLOOR + .955, .95)
put(R, "tool_cart", 17.7, -4.0, 88)
put(R, "metal_tool_chest", 17.75, -4.1, -92, FLOOR + .955, .95)
for i, z in enumerate((-1.2, .1, 1.4)):
    put(R, "worn_metal_rack", 18.75, z, 90)
for i, (z, y, name, a) in enumerate(((-1.35, .5, "industrial_pastic_container", 90), (-.95, .5, "plastic_crate_03", 0), (.15, .5, "industrial_pastic_container", 92),
                                     (1.3, .5, "cardboard_box_01", 85), (-1.2, .97, "cardboard_box_01", 96), (.2, .97, "metal_toolbox", -90),
                                     (1.55, .97, "plastic_crate_03", 3), (1.2, .06, "metal_jerrycan_green", 80), (.95, .06, "metal_jerrycan_green", 95), (-.05, 1.44, "cardboard_box_01", 88))):
    put(R, name, 18.75, z, a, FLOOR + y)
for i in range(5):
    put(R, "old_tyre", 18.4 + .02 * (i % 2), 4.3, i * 50, FLOOR + .16 * i, tilt=(90, 0))
for i in range(4):
    put(R, "old_tyre", 17.7, 4.55 + .02 * (i % 2), i * 70, FLOOR + .16 * i, tilt=(90, 0))
put(R, "portable_generator", 17.4, 6.4, -80)
put(R, "metal_jerrycan_green", 18.2, 6.9, 30)
put(R, "ladder_sectioned_01", 19.1, 8.5, -90, size=1.55, tilt=(-8, 0), keep=("ladder_section_01", "ladder_section_02", "ladder_section_03"))
put(R, "tool_cart", 15.9, 9.6, 95)
put(R, "metal_toolbox", 15.9, 9.35, -60, FLOOR + .955)
put(R, "hand_truck", 18.85, 12.6, -90, tilt=(-12, 0))
put(R, "utility_box_01", 19.0, 14.0, -90, size=1.5)
for x, z, y, a in ((17.05, 15.2, .125, 5), (17.45, 15.6, .125, 95), (17.1, 15.75, .125, 12), (17.2, 15.4, .46, 40), (17.0, 16.8, .125, 88), (17.45, 17.0, .125, 2)):
    put(R, "cardboard_box_01", x, z, a, FLOOR + y)
put(R, "korean_fire_extinguisher_01", 18.9, 21.4, -95)
put(R, "WetFloorSign_01", 14.6, 19.6, 160)
# Port.
put(L, "korean_fire_extinguisher_01", -18.9, -20.4, 90)
put(L, "old_military_compressor", -17.2, -17.6, 160)
put(L, "portable_generator", -17.5, -14.6, 95)
for x, z, a in ((-18.5, -12.6, 40), (-17.8, -12.75, 130), (-18.3, -11.95, 220)):
    put(L, "barrel_03", x, z, a)
put(L, "tool_cart", -16.1, -10.1, 94)
put(L, "metal_tool_chest", -16.05, -10.2, 92, FLOOR + .955, .95)
put(L, "bench_vice_01", -17.95, -6.9, 90, TOP, keep=("bench_vice_bar", "bench_vice_clamp", "bench_vice_dial", "bench_vice_frame"))
put(L, "metal_toolbox", -18.25, -5.6, 100, TOP)
put(L, "metal_jerrycan_green", -18.35, -5.05, 60, TOP)
put(L, "lubricant_spray", -18.2, -6.2, 60, TOP)
put(L, "combination_wrench", -17.95, -6.05, 100, TOP)
put(L, "metal_stool_02", -17.1, -4.6, 60)
for i, z in enumerate((.6, 1.9)):
    put(L, "worn_metal_rack", -18.75, z, -90)
for z, y, name, a in ((.45, .5, "plastic_crate_03", 5), (.8, .97, "cardboard_box_01", 80), (1.7, .5, "industrial_pastic_container", 270), (2.15, .97, "plastic_crate_03", 90), (1.8, .06, "metal_toolbox", 90)):
    put(L, name, -18.75, z, a, FLOOR + y)
for i in range(4):
    put(L, "old_tyre", -18.35, 4.4, i * 50, FLOOR + .16 * i, tilt=(90, 0))
put(L, "portable_welding_cart", -17.7, 7.0, 110)
for x, z, y, a in ((-16.7, 9.1, .125, 5), (-17.1, 9.5, .125, 95), (-16.9, 9.3, .46, 30)):
    put(L, "cardboard_box_01", x, z, a, FLOOR + y)
put(L, "utility_box_01", -19.0, 11.3, 90, size=1.5)
put(L, "metal_trash_can", -18.6, 12.5, 80, keep=("metal_trash_can", "metal_trash_can_handle_left", "metal_trash_can_handle_right", "metal_trash_can_lid"))
put(L, "korean_fire_extinguisher_01", -18.9, 21.9, 95)
# On the cabinets, the pallet racks and the boards.
put(R, "metal_toolbox", 19.3, -7.2, -80, FLOOR + 1.0)
put(R, "lubricant_spray", 19.25, -6.3, 10, FLOOR + 1.0)
put(R, "lubricant_spray", 19.33, -6.18, 200, FLOOR + 1.0)
put(R, "metal_toolbox", 15.45, 7.3, 85, FLOOR + 1.0)
put(R, "adjustable_wrench", 15.4, 7.75, 40, FLOOR + 1.0)
put(L, "metal_toolbox", -19.3, -3.2, 100, FLOOR + 1.0)
put(L, "metal_jerrycan_green", -19.3, -2.0, 80, FLOOR + 1.0)
put(L, "metal_toolbox", -15.45, -.4, -95, FLOOR + 1.0)
put(B, "metal_toolbox", 11.6, 23.4, 175, FLOOR + 1.0)
for g, x, z, along in ((R, 19.1, 17.75, 0), (L, -19.1, 18.55, 0), (B, -17.6, 23.2, 1)):
    for d, h, name, a in ((.45, .14, "old_military_compressor" if g is R else "portable_generator", 8), (1.6, .0, "barrel_03", 20), (2.05, .0, "barrel_03", 200),
                          (.4, 1.09, "cardboard_box_01", 4), (.85, 1.09, "cardboard_box_01", 92), (.6, 1.36, "cardboard_box_01", 30), (1.35, 1.09, "industrial_pastic_container", 0),
                          (1.95, 1.09, "plastic_crate_03", 88), (.5, 2.09, "plastic_crate_03", 2), (1.0, 2.09, "plastic_crate_03", 95), (1.6, 2.09, "cardboard_box_01", 12),
                          (2.0, 2.09, "cardboard_box_01", 80)):
        put(g, name, x + d * along, z + d * (1 - along), a + 90 * (1 - along), FLOOR + h)


def hang(group, name, s, z, y, size=1.0):
    """A tool on a board of a side wall: longest side upright, thinnest to the wall."""
    mesh = scan(name, BUDGETS[name]).copy()
    box = [max(v.co[i] for v in mesh.vertices) - min(v.co[i] for v in mesh.vertices) for i in range(3)]
    order = sorted(range(3), key=lambda i: box[i])
    turn = Matrix.Identity(3)
    turn[0], turn[1], turn[2] = [Vector([float(i == k) for i in range(3)]) for k in order]
    if turn.determinant() < 0:
        turn[1] = -turn[1]
    mesh.transform(Matrix.Translation((s * (HALF - .545), -z, y)) @ turn.to_4x4() @ Matrix.Scale(size, 4))
    groups.setdefault(group, []).append(mesh)


for g, s, z in ((R, 1, -11.0), (L, -1, -6.0)):
    for i in range(7):
        hang(g, "combination_wrench", s, z - 1.0 + .13 * i, TOP + .62 + .012 * i, 1.35 - .1 * i)
    for i in range(3):
        hang(g, "adjustable_wrench", s, z + .15 + .17 * i, TOP + .6, 1.15 - .15 * i)
# On the walls and under the galleries.
for g, s in ((R, 1), (L, -1)):
    put(g, "power_box_01", s * (HALF - .3), -8.0 + 1.4 * s, 90 * s if s < 0 else -90, FLOOR + 1.35, 1.25)
    put(g, "fire_alarm", s * (HALF - .585), FRAMES[1], -90 * s, FLOOR + 1.45, 1.2)
# Along the gable.
for x, a in ((-4.9, 178), (-3.6, 181), (-2.3, 179)):
    put(B, "worn_metal_rack", x, 23.3, a)
for x, y, name, a in ((-4.9, .5, "cardboard_box_01", 3), (-3.8, .5, "industrial_pastic_container", 92), (-3.35, .97, "plastic_crate_03", 90), (-2.3, .5, "cardboard_box_01", 100), (-2.4, .97, "cardboard_box_01", 5), (-4.8, .97, "metal_toolbox", 180)):
    put(B, name, x, 23.3, a, FLOOR + y)
put(B, "tool_cart", -.4, 22.9, 3)
put(B, "metal_tool_chest", -.45, 22.95, 182, FLOOR + .955, .95)
put(B, "hand_truck", 6.4, 23.4, 180, tilt=(-10, 0))
put(B, "barrel_03", 7.3, 23.2, 60)
put(B, "korean_fire_extinguisher_01", 8.2, 23.4, 180)
put(B, "korean_fire_extinguisher_01", -7.6, 23.4, 175)
put(B, "fire_alarm", 8.45, 23.83, 180, FLOOR + 1.45, 1.2)
put(B, "plastic_crate_03", 13.2, 23.1, 8)
put(B, "portable_generator", 14.6, 22.7, 172)
put(B, "old_military_compressor", 17.3, 22.4, 215)
# High-bay lamps hang from the trusses.
lamps = []
for x in (-13.6, -6.8, 0, 6.8, 13.6):
    for z in [-18.8 + 5.6 * i for i in range(8)]:
        put("Lamps", "hanging_industrial_lamp", x, z, (x * 7 + z * 13) % 360, 9.42)
        lamps.append((x, 9.5, z))
lens = Part("Lenses")
for x, y, z in lamps:
    ring = [(x + .235 * cos(tau * i / 20), y, z + .235 * sin(tau * i / 20)) for i in range(20)]
    lens.face("Lens", ring)
lens.build()
with open(os.path.join(os.path.dirname(OUT), "layers.json"), "w") as f:
    json.dump(layers, f)
scene["lamps"] = [c for p in lamps for c in p]

for group, meshes in groups.items():
    bm = bmesh.new()
    names, slot = [], bm.faces.layers.int.new("kind")
    for mesh in meshes:
        title = mesh.materials[0].name
        if title not in names:
            names.append(title)
        n = len(bm.faces)
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f.material_index = names.index(title)
    joined = bpy.data.meshes.new(group)
    bm.to_mesh(joined)
    bm.free()
    for title in names:
        joined.materials.append(paint(title))
    scene.collection.objects.link(bpy.data.objects.new(group, joined))
for mesh in [m for m in bpy.data.meshes if m.users == 0]:
    bpy.data.meshes.remove(mesh)
total = 0
for o in scene.objects:
    o.data.calc_loop_triangles()
    total += len(o.data.loop_triangles)
    print("#", o.name, len(o.data.loop_triangles), len(o.data.materials))
print("# total", total)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)

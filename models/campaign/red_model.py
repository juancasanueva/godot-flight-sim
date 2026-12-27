"""Collects the shapes of the invader's vehicles. Metres; x right, y forward, z up, ground at 0.

Builds on the shapes of the hangar vehicles. New here: triangles with keys for red_mesh.py, places that
stack up, copies without naming each part, and the state of a wreck, which bends whatever is added.
"""
import sys
from contextlib import contextmanager
from math import cos, sin, tau
from pathlib import Path
from zlib import crc32

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(Path(__file__).parents[1]/'hangar'))
from vehicles_shapes import X, Y, Z, Vehicle, facing, fillet, turned # The builders take X, Y, Z and turned from here.

SIDES = (-1, 1)
MIRROR = Matrix.Diagonal((-1, 1, 1, 1))
# What fire makes of a finish.
BURNT = {
    'steel': 'scorched', 'track': 'scorched', 'tyre': 'cinder', 'tread': 'cinder', 'rubber': 'cinder',
    'canvas': 'cinder', 'wood': 'cinder', 'glass': 'void', 'lens': 'void', 'amber': 'void', 'red lens': 'void',
    'void': 'void', 'mesh': 'mesh burnt', 'louvre': 'louvre burnt', 'array': 'array burnt', 'slats': 'slats burnt',
    'under': 'soot', 'soot': 'soot', 'white': 'ash', 'radome': 'ash', 'ash': 'ash', 'scorched': 'scorched',
    'cinder': 'cinder'}


class Model(Vehicle):
    def __init__(self, finishes):
        super().__init__(finishes)
        self.table, self.pictures, self.extent = [], {}, {}
        self.stack, self.auto, self.bend, self.burnt = [Matrix()], None, None, False

    # -- nodes and places ---------------------------------------------------------------------

    def model(self, name, scheme=0, wreck=False, bend=None, shift=None):
        """A vehicle of its own. bend moves every point of a wreck; shift: middle of the footprint."""
        self.node(name)
        self.now.update(tri=[], key=[], flip=[], scheme=scheme, shift=shift, parent=None, wreck=wreck)
        self.burnt, self.bend = wreck, bend

    def child(self, name, pivot, parent):
        self.node(name, pivot, parent)
        self.now.update(tri=[], key=[], flip=[])

    def back(self, name):
        self.now = self.nodes[name]

    def centre(self, name, low, high):
        """The ground under the middle of the footprint, from the ends of the hull along y."""
        self.nodes[name]['shift'] = (0, (low+high)/2, 0)

    @contextmanager
    def placed(self, *matrices):
        m = self.stack[-1].copy()
        for k in matrices:
            m = m@k
        self.stack.append(m)
        yield
        self.stack.pop()

    @contextmanager
    def twinned(self, key):
        """Everything inside shares the sheet with the last time this key was used."""
        before, self.auto = self.auto, [f'{key} {self.burnt}', 0, f'{key} {self.burnt} 0' in self.twins]
        yield
        self.auto = before

    def pair(self, key):
        """Both sides, the left one mirrored: for s in v.pair('step'): ..."""
        for s in (1, -1):
            with self.placed(Matrix() if s > 0 else MIRROR), self.twinned(key):
                yield s

    @contextmanager
    def straight(self):
        """Parts that a wreck does not bend."""
        before, self.bend = self.bend, None
        yield
        self.bend = before

    # -- shapes -------------------------------------------------------------------------------

    def add(self, verts, faces, uvs, finish, density=1., twin=None, place=None, smooth=True):
        if self.burnt:
            finish, density = BURNT.get(finish, 'burnt'), density*.72
        if self.auto:
            twin = f'{self.auto[0]} {self.auto[1]}'
            self.auto[1] += 1
        elif twin:
            twin = f'{twin} {self.burnt}'
        now, base = self.now, len(self.now['v'])
        place = self.stack[-1]@(place or Matrix())
        plain = [Vector(p) for p in verts]
        verts = [place@p for p in plain]
        # Which way is out is settled before the shape is bent.
        bm = bmesh.new()
        own = [bm.verts.new(p) for p in verts]
        made = []
        for f in faces:
            try:
                made.append(bm.faces.new([own[i] for i in f]))
            except ValueError: # A face that folds onto another.
                made.append(None)
        for i, f in enumerate(made):
            if f:
                f.index = i
        bm.normal_update()
        before = [f.normal.copy() if f else None for f in made]
        if all(len(e.link_faces) == 2 for e in bm.edges): # Open skins are right as they were made, or mirrored.
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in made if f])
            turned_ = [bool(f and f.normal.dot(b) < 0) for f, b in zip(made, before)]
        else:
            turned_ = [place.to_3x3().determinant() < 0]*len(made)
        gone = [f is None for f in made]
        bm.free()
        verts = [self.bend(p) for p in verts] if self.bend else verts
        if self.burnt: # What lies on the ground is squashed, not sunk.
            verts = [Vector((p.x, p.y, max(p.z, 0))) for p in verts]
        now['v'] += verts
        self.parts += 1
        corners, isles = {}, {}
        for k, island in enumerate(uvs):
            for i, uv in island.items():
                corners[i], isles[i] = uv, k
        known = self.twins.get(twin)
        keys = known if known is not None else []
        n = 0
        for i, f in enumerate(faces):
            uv = corners[i]
            if len(f) == 3:
                split = [(0, 1, 2)]
            elif len(f) == 4:
                a, b = [(Vector(uv[j])-Vector(uv[j+2])).length for j in (0, 1)]
                if self.burnt and .8 < a/max(b, 1e-9) < 1.25: # Both sides of a bent sheet fold along the same line.
                    b, a = [abs((plain[f[j]]-plain[f[j+2]]).dot(Vector((.37, .59, .72)))) for j in (0, 1)]
                split = [(0, 1, 2), (0, 2, 3)] if a <= b+1e-6 else [(0, 1, 3), (1, 2, 3)]
            else:
                split = tessellate_polygon([[Vector((*c, 0)) for c in uv]])
                turn = sum(uv[j-1][0]*uv[j][1]-uv[j][0]*uv[j-1][1] for j in range(len(uv)))
                split = [t if sum(uv[t[j-1]][0]*uv[t[j]][1]-uv[t[j]][0]*uv[t[j-1]][1] for j in range(3))*turn > 0
                        else t[::-1] for t in split]
            for t in split:
                if known is None:
                    keys.append(len(self.table))
                    self.table.append(dict(uv=[(uv[j][0]*density, uv[j][1]*density) for j in t], isle=self.slots+isles[i],
                                           finish=self.finishes.index(finish), part=self.parts, density=density))
                if not gone[i]:
                    now['tri'].append(tuple(base+f[j] for j in t))
                    now['key'].append(keys[n])
                    now['flip'].append(turned_[i])
                n += 1
        if known is None:
            self.slots += len(uvs)
            if twin:
                self.twins[twin] = keys
        assert n == len(keys), f'a copy of {twin} differs from the first'

    def solid(self, bm, finish, density=1., twin=None, place=None, warp=None, hide=None):
        if self.bend: # Long faces need corners to bend at.
            for axis in range(3):
                low, high = min(p.co[axis] for p in bm.verts), max(p.co[axis] for p in bm.verts)
                count = int((high-low)/1.15)
                for i in range(1, count+1):
                    at, along = Vector(), Vector()
                    at[axis], along[axis] = low+(high-low)*i/(count+1), 1
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=at, plane_no=along)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        super().solid(bm, finish, density, twin, place, warp, hide)

    def hull(self, finish, points, r=0., **more):
        """The tightest faceted body round some points: armour."""
        bm = bmesh.new()
        for p in points:
            bm.verts.new(p)
        out = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        loose = [e for e in out['geom_interior'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if r:
            sharp = [e for e in bm.edges if e.calc_face_angle(0) > .3]
            bmesh.ops.bevel(bm, geom=sharp, offset=r, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
        self.solid(bm, finish, **more)

    def shell(self, finish, profile, width, holes, wall=.05, warp=None):
        """A hollow body of sheet metal with openings: a burnt cab. profile: side view (y, z); holes: outlines and the
        way they are pushed through."""
        def pushed(outline, way):
            bm = bmesh.new()
            ends = [[bm.verts.new(Vector(p)+Vector(way)*k) for p in outline] for k in (-1, 1)]
            for ring_ in ends:
                bm.faces.new(ring_)
            for i in range(len(outline)):
                j = (i+1) % len(outline)
                bm.faces.new((ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            mesh = bpy.data.meshes.new('cut')
            bm.to_mesh(mesh)
            bm.free()
            ob = bpy.data.objects.new('cut', mesh)
            bpy.context.scene.collection.objects.link(ob)
            return ob
        across = lambda line, half: pushed([(0, a, b) for a, b in line], (half, 0, 0)) # noqa: E731
        whole = across(profile, width/2)
        cuts = [pushed(*hole) for hole in holes]+[across(inset(profile, wall), width/2-wall)]
        for cut in cuts:
            step = whole.modifiers.new('cut', 'BOOLEAN')
            step.operation, step.solver, step.object = 'DIFFERENCE', 'MANIFOLD', cut
        bm = bmesh.new()
        bm.from_mesh(whole.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
        for ob in [whole]+cuts:
            bpy.data.meshes.remove(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.001)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.001)
        self.solid(bm, finish, warp=warp)

    def loft(self, finish, rings, **more):
        """A closed skin over rings of equal count, with flat ends."""
        bm = bmesh.new()
        rows = [[bm.verts.new(p) for p in ring] for ring in rings]
        count = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(count):
                j = (i+1) % count
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        self.solid(bm, finish, **more)

    def lathe(self, finish, line, at=(0, 0, 0), axis=X, n=16, **more):
        super().lathe(finish, line, at, axis, max(6, round(n*.62)) if self.burnt else n, **more)

    def tube(self, finish, points, r, n=6, **more):
        if self.bend and len(points) == 2 and not more.get('bend'):
            a, b = Vector(points[0]), Vector(points[1])
            count = int((b-a).length/1.3)+1
            points = [a.lerp(b, i/count) for i in range(count+1)]
        elif len(points) > 3: # Between two sharp bends the frame of the bar needs a step to turn.
            line = [Vector(p) for p in points]
            way = [(b-a).normalized() for a, b in zip(line, line[1:])]
            points = line[:2]
            for i in range(1, len(way)-1):
                if (way[i-1]+way[i]).normalized().dot((way[i]+way[i+1]).normalized()) < .4:
                    points.append((line[i]+line[i+1])/2)
                points.append(line[i+1])
            points.append(line[-1])
        super().tube(finish, points, r, max(4, round(n*.62)) if self.burnt else n, **more)

    def belt(self, finish, line, thick, x0, x1, key):
        """A closed band round wheels. line: (y, z) of its inner side."""
        count = len(line)
        line = [Vector(p) for p in line]
        out = []
        for i, p in enumerate(line):
            a, b = (p-line[i-1]).normalized(), (line[(i+1) % count]-p).normalized()
            t = (a+b).normalized()
            out.append(p+Vector((t.y, -t.x))*thick/max(.6, t.dot(a)))
        if sum(a.x*b.y-b.x*a.y for a, b in zip(line, line[1:]+line[:1])) < 0:
            out = [p*2-q for p, q in zip(line, out)]
        verts = [(x, p.x, p.y) for ring in (line, out) for x in (x0, x1) for p in ring]
        far = [0.]
        for i in range(count):
            far.append(far[-1]+(out[(i+1) % count]-out[i]).length)
        faces, islands = [], []
        for a, b, wide in ((0, 1, x1-x0), (2, 3, x1-x0), (0, 2, thick), (1, 3, thick)):
            island = {}
            for i in range(count):
                j = (i+1) % count
                island[len(faces)] = [(far[i], 0), (far[i+1], 0), (far[i+1], wide), (far[i], wide)]
                faces.append([a*count+i, a*count+j, b*count+j, b*count+i])
            islands.append(island)
        self.extent[self.parts+1] = x1-x0
        self.add(verts, faces, islands, finish, 1., key)

    # -- what is painted on -------------------------------------------------------------------

    def draw(self, body, at, right, up, size, depth=.05, **look):
        """A drawing in millimetres from its upper left corner, projected on what lies under it.
        relief: metres that white stands out and black lies deep; else colour, with a roughness."""
        if self.auto and self.auto[2]:
            return
        m = self.stack[-1]
        at, right, up = m@Vector(at), (m.to_3x3()@Vector(right)).normalized(), (m.to_3x3()@Vector(up)).normalized()
        if m.determinant() < 0: # Seen in a mirror it would face the wrong way.
            right = -right
        if self.bend:
            at, depth = self.bend(at), depth+.10
        wide, high = size[0]*1000, size[1]*1000
        name = f'{crc32(body.encode()):08x}_{wide:.0f}_{high:.0f}'
        self.pictures[name] = (round(wide), round(high), body)
        self.art.append(dict(node=self.now['name'], picture=name, at=at, right=right, up=up, size=size, depth=depth, **look))

    def relief(self, body, at, right, up, size, high=.012, depth=.05):
        w, h = size[0]*1000, size[1]*1000
        self.draw(f"<rect width='{w}' height='{h}' fill='#808080'/>"+body, at, right, up, size, depth, relief=high)

    def window(self, corners, frame=.04, depth=.05):
        """Glass with a rubber seal, painted on a flat face. Corners from low left on, seen from outside."""
        c = [Vector(p) for p in corners]
        right = (c[1]-c[0]).normalized()
        out = right.cross(c[-1]-c[0]).normalized()
        up = out.cross(right)
        middle = sum(c, Vector())/len(c)
        flat = [((p-middle).dot(right)*1000, (p-middle).dot(up)*1000) for p in c]
        w, h = [2*max(abs(q[k]) for q in flat)+160 for k in (0, 1)]
        path = 'M'+' L'.join(f'{w/2+a:.0f} {h/2-b:.0f}' for a, b in flat)+' z'
        size = (w/1000, h/1000)
        if self.burnt:
            self.draw(f"<path d='{path}' fill='#050505' stroke='#0a0908' stroke-width='40' stroke-linejoin='round'/>",
                    middle, right, up, size, depth, rough=1.)
            return
        rim = frame*1000
        self.relief(f"<path d='{path}' fill='#4c4c4c' stroke='#c4c4c4' stroke-width='{rim}' stroke-linejoin='round'/>",
                middle, right, up, size, .012, depth)
        self.draw(f"<path d='{path}' fill='none' stroke='#1b1b1b' stroke-width='{rim}' stroke-linejoin='round'/>",
                middle, right, up, size, depth, rough=.75)
        self.draw(f"<path d='{path}' fill='#141a1b' stroke='none'/>", middle, right, up, size, depth, rough=.07, glass=1)

    def gash(self, at, way, size, seed=0):
        """A hole torn by a hit: a black mouth between bent tongues of metal."""
        place = facing(at, way)
        n, verts, faces, flat = 9, [], [], {}
        # Out over the tips and back down behind them.
        rings = ((.62, .045), (1., .050), (1.12, .16), (1.16, .15), (1.10, -.02))
        for i, (r, h) in enumerate(rings):
            for k in range(n):
                a = tau*k/n
                j = 1+.32*sin(k*2.4+seed*1.7)
                verts.append((size*r*j*cos(a), size*r*j*sin(a), size*h*(1 if i in (0, 1, 4) else 1+sin(k*1.9+seed))))
        self.add([verts[k] for k in range(n)], [list(range(n))], [{0: [(verts[k][0], verts[k][1]) for k in range(n)]}],
                'void', .5, place=place)
        # Closed behind, for a hole that reaches over the edge of its plate.
        back = verts[-n:]+[(0, 0, -size*.25)]
        fan = [((k+1) % n, k, n) for k in range(n)]
        self.add(back, fan, [{i: [back[k][:2] for k in f] for i, f in enumerate(fan)}], 'scorched', .4, place=place)
        for a in range(len(rings)-1):
            for k in range(n):
                j = (k+1) % n
                f = [a*n+k, a*n+n+k, a*n+n+j, a*n+j]
                flat[len(faces)] = [(verts[i][0]*(1+.2*(i//n)), verts[i][1]*(1+.2*(i//n))) for i in f]
                faces.append(f)
        self.add(verts, faces, [flat], 'scorched', .8, place=place)


def inset(outline, by):
    """An outline moved inwards."""
    line = [Vector(p) for p in outline]
    turn = 1 if sum(a.x*b.y-b.x*a.y for a, b in zip(line, line[1:]+line[:1])) > 0 else -1
    out = []
    for i, p in enumerate(line):
        a, b = (p-line[i-1]).normalized(), (line[(i+1) % len(line)]-p).normalized()
        m = Vector((-a.y-b.y, a.x+b.x)).normalized()
        out.append(p+m*turn*by/max(.35, m.dot(Vector((-a.y, a.x)))))
    return out


def crumple(size, wide, seed=0.):
    """Dents all over: how far, and how wide."""
    def push(p):
        q = p/wide+Vector((seed*3.1, seed*7.7, seed))
        return Vector((noise.noise(q), noise.noise(q+Vector((31, 7, 3))), noise.noise(q+Vector((5, 57, 11)))*.8))*size*1.6
    return push


def ring(r, n, z=0., start=0.):
    return [(r*cos(tau*(k/n+start)), r*sin(tau*(k/n+start)), z) for k in range(n)]


def box_ring(x, z0, z1, y, r, n=3):
    """A rounded rectangle across the vehicle at y."""
    flat = fillet([(-x, z0), (x, z0), (x, z1), (-x, z1)], r, n)
    return [(a, y, b) for a, b in flat]

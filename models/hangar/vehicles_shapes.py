"""Shapes for the ground vehicles. Metres; x right, y forward, z up.

Every shape brings its own flat islands in metres, so that all of a vehicle shares one texture
sheet with an even scale. Shapes with the same `twin` key also share their piece of that sheet.
"""
from math import cos, pi, sin, sqrt, tan, tau

import bmesh
from mathutils import Matrix, Vector

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


class Vehicle:
    """Collects shapes per node, and the artwork, grease and wear that belong to them."""

    def __init__(self, finishes):
        self.finishes = finishes
        self.nodes, self.order = {}, []
        self.twins, self.slots, self.parts = {}, 0, 0
        self.art, self.spots, self.panes = [], [], []
        self.node('Root')

    def node(self, name, at=(0, 0, 0), parent=None, axes=None):
        """Shapes that follow belong to this node, in its own coordinates."""
        if name not in self.nodes:
            self.nodes[name] = dict(name=name, at=Vector(at), parent=parent, axes=axes or Matrix(),
                                    v=[], f=[], uv=[], finish=[], part=[], twin=[], flat=[])
            self.order.append(name)
        self.now = self.nodes[name]

    def add(self, verts, faces, uvs, finish, density=1., twin=None, place=None, smooth=True):
        """uvs: list of islands, each {face index: [uv per corner]}."""
        now, base = self.now, len(self.now['v'])
        place = place or Matrix()
        flip = place.to_3x3().determinant() < 0
        now['v'] += [place@Vector(v) for v in verts]
        self.parts += 1
        again = twin in self.twins
        slot = self.twins.get(twin, self.slots)
        corners = [None]*len(faces)
        for k, island in enumerate(uvs):
            shift = Vector(((slot+k) % 64*8., (slot+k)//64*8.))
            for i, uv in island.items():
                corners[i] = [(c[0]*density+shift.x, c[1]*density+shift.y) for c in uv]
        if not again:
            if twin:
                self.twins[twin] = slot
            self.slots += len(uvs)
        for face, uv in zip(faces, corners):
            if flip:
                face, uv = face[::-1], uv[::-1]
            now['f'].append([base+i for i in face])
            now['uv'].append(uv)
            now['finish'].append(self.finishes.index(finish))
            now['part'].append(self.parts)
            now['twin'].append(again)
            now['flat'].append(not smooth)

    # -- solids made of flat and rounded faces ------------------------------------------------

    def solid(self, bm, finish, density=1., twin=None, place=None, warp=None, hide=None):
        """Charts of nearly level faces, projected along their mean direction. hide: directions of
        faces that nothing shows."""
        if hide:
            gone = [f for f in bm.faces if any(f.normal.dot(d) > .99 for d in hide)]
            bmesh.ops.delete(bm, geom=gone, context='FACES')
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        bm.verts.index_update()
        bm.faces.index_update()
        charts, seen = [], set()
        for seed in sorted(bm.faces, key=lambda f: (-round(f.calc_area(), 6), f.index)):
            if seed.index in seen:
                continue
            seen.add(seed.index)
            n, group, edge = seed.normal.copy(), [seed], [seed]
            while edge:
                for e in edge.pop().edges:
                    for f in e.link_faces:
                        if f.index not in seen and f.normal.dot(n) > .6:
                            seen.add(f.index)
                            group.append(f)
                            edge.append(f)
            u = (Z.cross(n) if abs(n.z) < .8 else Vector((1, 0, 0))).normalized()
            w = n.cross(u)
            u = w.cross(n)
            flat = {f.index: [(v.co.dot(u), v.co.dot(w)) for v in f.verts] for f in group}
            # Counted from a corner of its own, a chart is the same wherever the shape was made.
            low = [min(c[k] for corners in flat.values() for c in corners) for k in (0, 1)]
            charts.append({i: [(a-low[0], b-low[1]) for a, b in corners] for i, corners in flat.items()})
        verts = [warp(v.co.copy()) if warp else v.co.copy() for v in bm.verts]
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        self.add(verts, faces, charts, finish, density, twin, place)

    def box(self, finish, center, size, r=0., n=2, cuts=None, place=None, warp=None, **more):
        """warp works on places inside the box, before it is put at its centre."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if r:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(size)*.499), segments=n, profile=.5,
                            affect='EDGES', clamp_overlap=True)
        for axis, count in enumerate(cuts or ()):
            for i in range(1, count):
                at = Vector((0, 0, 0))
                at[axis] = size[axis]*(i/count-.5)
                along = Vector((0, 0, 0))
                along[axis] = 1
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=at, plane_no=along)
        self.solid(bm, finish, place=(place or Matrix())@Matrix.Translation(center), warp=warp, **more)

    def prism(self, finish, outline, low, high, axis='x', r=0., n=2, corners=False, **more):
        """An outline pushed along an axis. Pairs of the outline: (y,z), (x,z) or (x,y).
        r rounds the rims, corners also the edges between the ends."""
        spot = {'x': lambda a, b, c: (c, a, b), 'y': lambda a, b, c: (a, c, b), 'z': lambda a, b, c: (a, b, c)}[axis]
        bm = bmesh.new()
        ends = [[bm.verts.new(spot(a, b, c)) for a, b in outline] for c in (low, high)]
        caps = [bm.faces.new(ring) for ring in ends]
        count = len(outline)
        for i in range(count):
            j = (i+1) % count
            bm.faces.new((ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if r:
            rims = {e for f in caps for e in f.edges}
            if corners:
                rims |= {e for e in bm.edges if e.calc_face_angle(0) > .7}
            bmesh.ops.bevel(bm, geom=list(rims), offset=r, segments=n, profile=.5, affect='EDGES', clamp_overlap=True)
        self.solid(bm, finish, **more)

    def frame(self, finish, outer, inner, low, high, axis='x', r=0., n=1, **more):
        """A flat ring between two outlines with the same number of corners."""
        spot = {'x': lambda a, b, c: (c, a, b), 'y': lambda a, b, c: (a, c, b), 'z': lambda a, b, c: (a, b, c)}[axis]
        bm = bmesh.new()
        rings = [[bm.verts.new(spot(a, b, c)) for a, b in line] for c in (low, high) for line in (outer, inner)]
        count, rims = len(outer), []
        for i in range(count):
            j = (i+1) % count
            for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
                bm.faces.new((rings[a][i], rings[a][j], rings[b][j], rings[b][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if r:
            rims = [e for e in bm.edges if e.calc_face_angle(0) > 1.2]
            bmesh.ops.bevel(bm, geom=rims, offset=r, segments=n, profile=.5, affect='EDGES', clamp_overlap=True)
        self.solid(bm, finish, **more)

    def sheet(self, finish, line, thick, low, high, axis='x', **more):
        """Bent sheet metal: a line of pairs with a thickness, pushed along an axis."""
        self.prism(finish, thicken(line, thick), low, high, axis, **more)

    # -- round shapes with unrolled islands ---------------------------------------------------

    def tube(self, finish, points, r, n=12, bend=0., steps=5, caps=True, taper=None, density=1., twin=None, place=None):
        """A round bar along points with rounded bends."""
        line = rounded([Vector(p) for p in points], bend, steps) if bend else [Vector(p) for p in points]
        verts, faces, uv = [], [], {}
        t = (line[1]-line[0]).normalized()
        u = t.cross(Z if abs(t.z) < .9 else X).normalized()
        size = [r]*len(line) if taper is None else [r+(taper-r)*i/(len(line)-1) for i in range(len(line))]
        length = [0.]
        for i, p in enumerate(line):
            ahead = (line[min(i+1, len(line)-1)]-p).normalized() if i < len(line)-1 else t
            behind = (p-line[i-1]).normalized() if i else ahead
            t = (ahead+behind).normalized()
            u = (u-t*u.dot(t)).normalized()
            w = t.cross(u)
            wide = 1/max(.5, t.dot(ahead)) # Mitred corners keep their thickness.
            side = ahead-behind
            side = side.normalized() if side.length > 1e-4 else None
            for k in range(n):
                d = u*cos(tau*k/n)+w*sin(tau*k/n)
                if side:
                    d = d+side*d.dot(side)*(wide-1)
                verts.append(p+d*size[i])
            if i:
                length.append(length[-1]+(p-line[i-1]).length)
        round_ = tau*r
        for i in range(len(line)-1):
            for k in range(n):
                j = (k+1) % n
                a, b = i*n, i*n+n
                uv[len(faces)] = [(k/n*round_, length[i]), ((k+1)/n*round_, length[i]),
                                  ((k+1)/n*round_, length[i+1]), (k/n*round_, length[i+1])]
                faces.append([a+k, a+j, b+j, b+k])
        islands = [uv]
        if caps:
            for at, way in ((0, -1), (len(line)-1, 1)):
                ring = [at*n+k for k in range(n)]
                flat = {len(faces): [(size[at]*cos(tau*k/n), size[at]*sin(tau*k/n)) for k in range(n)]}
                if way < 0:
                    ring = ring[::-1]
                    flat = {len(faces): list(flat.values())[0][::-1]}
                faces.append(ring)
                islands.append(flat)
        self.add(verts, faces, islands, finish, density, twin, place)

    def lathe(self, finish, line, at=(0, 0, 0), axis=X, n=32, density=1., twin=None, place=None, turn=0.):
        """line: (radius, height along the axis), from one end to the other with the outside to the
        left of the way. Flat runs become discs, the others strips."""
        axis = Vector(axis).normalized()
        u = axis.cross(Z if abs(axis.z) < .9 else Y).normalized()
        w = axis.cross(u)
        verts = []
        for radius, height in line:
            for k in range(n):
                a = turn+tau*k/n
                verts.append(Vector(at)+axis*height+(u*cos(a)+w*sin(a))*radius)
        runs = [] # Neighbours along the line that lie equally flat share an island.
        for i in range(len(line)-1):
            dr, dh = line[i+1][0]-line[i][0], line[i+1][1]-line[i][1]
            kind = 'disc' if abs(dr) > abs(dh) else 'strip'
            way = (dr > 0) if kind == 'disc' else 0
            if runs and runs[-1][0] == (kind, way):
                runs[-1][1].append(i)
            else:
                runs.append(((kind, way), [i]))
        faces, islands = [], []
        for (kind, way), rows in runs:
            island, far = {}, 0.
            wide = max(line[i][0] for r in rows for i in (r, r+1))
            for i in rows:
                (r0, h0), (r1, h1) = line[i], line[i+1]
                step = sqrt((r1-r0)**2+(h1-h0)**2)
                for k in range(n):
                    j = (k+1) % n
                    ring = [i*n+k, i*n+j, i*n+n+j, i*n+n+k]
                    if kind == 'strip':
                        flat = [(k*tau/n*wide, far), ((k+1)*tau/n*wide, far), ((k+1)*tau/n*wide, far+step), (k*tau/n*wide, far+step)]
                    else:
                        s = -1 if way else 1
                        flat = [(r*cos(tau*q/n), s*r*sin(tau*q/n)) for r, q in ((r0, k), (r0, k+1), (r1, k+1), (r1, k))]
                    if r0 < 1e-6:
                        ring, flat = ring[1:], flat[1:]
                        ring[0], flat[0] = i*n, (0, 0)
                        ring = [i*n, ring[1], ring[2]]
                    elif r1 < 1e-6:
                        ring, flat = ring[:3], flat[:3]
                    island[len(faces)] = flat
                    faces.append(ring)
                far += step
            islands.append(island)
        self.add(verts, faces, islands, finish, density, twin, place)

    # -- small parts --------------------------------------------------------------------------

    def bolt(self, at, way, r=.009, finish='zinc', washer=True):
        """Hexagon head on a washer. All bolts share their piece of the sheet."""
        place = facing(at, way)@Matrix.Scale(r, 4)
        if washer:
            self.lathe(finish, [(1.55, 0), (1.55, .22), (.9, .22)], axis=Z, n=10, density=.02, twin='washer '+finish, place=place)
        self.lathe(finish, [(1.08, .2), (1.08, .8), (.92, .95), (0, .95)], axis=Z, n=6, density=.02, twin='head '+finish, place=place)

    def rivet(self, at, way, r=.006, finish='yellow'):
        self.lathe(finish, [(1, 0), (.8, .4), (0, .62)], axis=Z, n=8, density=.012, twin='rivet '+finish,
                   place=facing(at, way)@Matrix.Scale(r, 4))

    def pane(self, corners, name):
        """A sheet of glass, corners from low left on, seen from outside."""
        self.panes.append((self.now['name'], [Vector(c) for c in corners], name))

    # -- artwork, grease and wear -------------------------------------------------------------

    def print(self, picture, at, right, up, size, depth=.012, **look):
        """Paint or a sticker projected on whatever lies under it."""
        right, up = Vector(right).normalized(), Vector(up).normalized()
        self.art.append(dict(node=self.now['name'], picture=picture, at=Vector(at), right=right, up=up,
                             size=size, depth=depth, **look))

    def plate(self, picture, at, right, up, size, thick=.0015, density=2.6, finish='plate', **look):
        """A small sign of its own with finer artwork."""
        right, up = Vector(right).normalized(), Vector(up).normalized()
        place = Matrix.Translation(at)@Matrix((right, up, right.cross(up))).transposed().to_4x4()
        self.box(finish, (0, 0, thick/2), (*size, thick), place=place, density=density, hide=[-Z])
        self.print(picture, at, right, up, size, depth=.004, **look)

    def spot(self, kind, at, size, strength=1.):
        """Grease, oil, soot or wear round a place."""
        self.spots.append((self.now['name'], kind, Vector(at), size, strength))


def facing(at, way):
    way = Vector(way).normalized()
    return Matrix.Translation(at)@way.to_track_quat('Z', 'Y').to_matrix().to_4x4()


def turned(at, angle, axis='X'):
    return Matrix.Translation(at)@Matrix.Rotation(angle, 4, axis)


def rounded(points, radius, steps=5):
    """Arcs in the corners of a line in space."""
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, w = (a-b), (c-b)
        angle = u.angle(w)
        if angle > pi-.02:
            out.append(b)
            continue
        cut = min(radius/tan(angle/2), u.length*.499, w.length*.499)
        r = cut*tan(angle/2)
        middle = b+(u.normalized()+w.normalized()).normalized()*(r/sin(angle/2))
        p, q = b+u.normalized()*cut-middle, b+w.normalized()*cut-middle
        whole = p.angle(q)
        for i in range(steps+1):
            t = i/steps
            out.append(middle+(p*sin((1-t)*whole)+q*sin(t*whole))/sin(whole))
    return out+[points[-1]]


def fillet(points, radius, steps=4):
    """Arcs in the corners of a closed flat outline. radius: one, or one per corner."""
    out, count = [], len(points)
    radii = radius if isinstance(radius, (list, tuple)) else [radius]*count
    for i in range(count):
        a, b, c = (Vector(points[(i+k) % count]) for k in (-1, 0, 1))
        if radii[i] <= 0:
            out.append(tuple(b))
            continue
        line = rounded([Vector((*p, 0)) for p in (a, b, c)], radii[i], steps)[1:-1]
        out += [(p.x, p.y) for p in line]
    return out


def slab(x0, x1, y0, y1, r=0., steps=4):
    points = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return fillet(points, r, steps) if r else points


def arc(center, r, start, end, n):
    """Points on a circle; angles in turns."""
    return [(center[0]+r*cos(tau*(start+(end-start)*i/n)), center[1]+r*sin(tau*(start+(end-start)*i/n))) for i in range(n+1)]


def thicken(line, thick):
    line = [Vector(p) for p in line]
    left, right = [], []
    for i, p in enumerate(line):
        a = (p-line[i-1]).normalized() if i else (line[1]-p).normalized()
        b = (line[i+1]-p).normalized() if i < len(line)-1 else a
        n = Vector((-a.y-b.y, a.x+b.x)).normalized()
        n /= max(.35, n.dot(Vector((-a.y, a.x))))
        left.append(tuple(p+n*thick/2))
        right.append(tuple(p-n*thick/2))
    return left+right[::-1]

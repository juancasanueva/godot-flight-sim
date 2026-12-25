"""Shapes that lie on a person: webbing, padded cloth, badges, hoses.

Metres in pilot space: +X right, +Y ahead, +Z up. Every shape brings flat islands in metres,
like those of the ground vehicles, and remembers where on itself each corner lies, so that
seams and weaves can follow it when the sheet is painted.
"""
from contextlib import contextmanager
from math import cos, sin

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from vehicles_shapes import Vehicle

DIVE = .002 # The rim of a layer goes this far into what it lies on.


class Ground:
    """What a layer lies on. Layers join it for those that follow."""

    def __init__(self, points, faces):
        self.points, self.faces, self.tree = list(points), list(faces), None

    def add(self, points, faces):
        base = len(self.points)
        self.points += [Vector(p) for p in points]
        self.faces += [tuple(base+i for i in f) for f in faces]
        self.tree = None

    def hit(self, at, out, reach=.22, depth=.10):
        """Height of the outermost surface above a point, along a way out."""
        self.tree = self.tree or BVHTree.FromPolygons(self.points, self.faces)
        found = self.tree.ray_cast(at+out*reach, -out, reach+depth)
        return reach-found[3] if found[0] else None


class Both:
    """Several grounds at once."""

    def __init__(self, *grounds):
        self.grounds = grounds

    def add(self, points, faces):
        for g in self.grounds:
            g.add(points, faces)

    def hit(self, *ray):
        found = [h for g in self.grounds if (h := g.hit(*ray)) is not None]
        return max(found) if found else None


def catmull(points, step):
    """A smooth curve through points, with one every step."""
    points = [Vector(p) for p in points]
    ends = [2*points[0]-points[1], *points, 2*points[-1]-points[-2]]
    fine = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for k in range(16):
            t = k/16
            fine.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    fine.append(points[-1])
    return even(fine, step)


def even(line, step):
    """The same line with points at even distances."""
    p = np.array(line, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, s[-1], max(int(round(s[-1]/step)), 2)+1)
    return [Vector(q) for q in np.stack([np.interp(at, s, p[:, i]) for i in range(p.shape[1])], 1)]


def samples(cells, size, rim):
    """Places from 0 to 1, close together at both rims, where a layer rolls over its edge."""
    edge = [k*rim/size for k in (0, .25, .6, 1.1)]
    inner = np.linspace(1.9*rim/size, 1-1.9*rim/size, cells)
    return np.array([*edge, *inner, *(1-e for e in reversed(edge))])


def ease(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def heal(h):
    """Fill places without ground from their neighbours."""
    h = h.copy()
    while np.isnan(h).any():
        near = np.stack([np.pad(h, 1, 'edge')[1+a:h.shape[0]+1+a, 1+b:h.shape[1]+1+b] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))])
        count = (~np.isnan(near)).sum(0)
        mean = np.nansum(near, 0)/np.maximum(count, 1)
        rim = np.isnan(h) & (count > 0)
        assert rim.any(), 'a layer without any ground'
        h[rim] = mean[rim]
    return h


class Kit(Vehicle):
    def __init__(self, finishes):
        self.group, self.groups, self.bending, self.size, self.settled, self.turned = 0, 0, None, {}, set(), set()
        super().__init__(finishes)

    @contextmanager
    def rigid(self):
        """Shapes made inside stay stiff together when the figure moves."""
        self.groups += 1
        self.group = self.groups
        yield
        self.group = 0

    def add(self, verts, faces, uvs, finish, density=1., twin=None, place=None, smooth=True, size=(0, 0), away=None):
        """away: a point that all faces look away from; without it, closed shapes are turned outwards later."""
        if away is not None:
            v = [Vector(p) for p in verts]
            tell = sum((v[f[1]]-v[f[0]]).cross(v[f[2]]-v[f[0]]).dot(v[f[0]]-Vector(away)) for f in faces)
            if tell < 0:
                faces = [f[::-1] for f in faces]
                uvs = [{i: uv[::-1] for i, uv in island.items()} for island in uvs]
        super().add(verts, faces, uvs, finish, density, twin, place, smooth)
        raw = [None]*len(faces)
        for island in uvs:
            for i, uv in island.items():
                raw[i] = uv
        if place and place.to_3x3().determinant() < 0:
            raw = [uv[::-1] for uv in raw]
        now = self.now
        now.setdefault('raw', []).extend(raw)
        now.setdefault('group', []).extend([self.group]*len(verts))
        placed = now['v'][-len(verts):]
        now.setdefault('bend', []).extend([self.bending(p) if self.bending else 0. for p in placed])
        self.size[self.parts] = size
        if away is not None or size[0]:
            self.settled.add(self.parts)

    def _grid(self, finish, points, x, y, out, ground, density, closed=False):
        """Faces over a grid of points[i][j]; x and y are metres along both ways."""
        n, m = len(points), len(points[0])
        verts = [Vector(p) for row in points for p in row]
        faces, island = [], {}
        middle = (n//2*m+m//2)
        a, b, c = verts[middle], verts[(n//2-1)*m+m//2], verts[middle-1]
        turned = (b-a).cross(c-a).dot(Vector(out)) < 0
        for i in range(n if closed else n-1):
            k = (i+1) % n
            for j in range(m-1):
                ring = [i*m+j, k*m+j, k*m+j+1, i*m+j+1]
                flat = [(x[i], y[j]), (x[i+1], y[j]), (x[i+1], y[j+1]), (x[i], y[j+1])]
                if turned:
                    ring, flat = ring[::-1], flat[::-1]
                island[len(faces)] = flat
                faces.append(ring)
        self.add(verts, faces, [island], finish, density, size=(float(x[-1]), float(y[-1])))
        if ground:
            ground.add(verts, faces)

    def lay(self, finish, ground, rays, size, cells=(14, 14), lift=.003, rim=.004, smooth=8, puff=None, closed=False,
            density=1., onto=True):
        """A layer of cloth. rays(u, v) gives a point inside and the way out; size is about how
        large the layer is. puff(x, y, wide, tall) lifts it further, in metres."""
        us = np.linspace(0, 1, cells[0]+1)[:-1] if closed else samples(cells[0], size[0], rim)
        vs = samples(cells[1], size[1], rim)
        ray = [[rays(u, v) for v in vs] for u in us]
        height = heal(np.array([[np.nan if (h := ground.hit(Vector(c), Vector(d))) is None else h for c, d in row] for row in ray]))
        centre, out = (np.array([[r[i] for r in row] for row in ray], float) for i in (0, 1))
        low = height.copy()
        for _ in range(smooth):
            soft = np.pad(height, 1, 'edge')
            if closed:
                soft[0, 1:-1], soft[-1, 1:-1] = height[-1], height[0]
            height = np.maximum((soft[:-2, 1:-1]+soft[2:, 1:-1]+soft[1:-1, :-2]+soft[1:-1, 2:])/4, low)
        base = centre+out*height[..., None]
        def run(p, loop):
            if loop:
                p = np.concatenate([p, p[:1]])
            return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        x = run(base.mean(1) if not closed else base[:, len(vs)//2], closed)
        y = np.mean([run(base[i], False) for i in range(0, len(us), max(len(us)//6, 1))], 0)
        gx, gy = np.meshgrid(x[:len(us)], y, indexing='ij')
        inside = np.minimum(gy, y[-1]-gy)
        if not closed:
            inside = np.minimum(inside, np.minimum(gx, x[-1]-gx))
        up = lift*(.45+.55*ease(inside, 0, rim))
        if puff:
            up = up+np.array(puff(gx, gy, x[-1], y[-1]))
        done = centre+out*(height+up)[..., None]
        foot = centre+out*(low-DIVE)[..., None]
        done = np.concatenate([foot[:, :1], done, foot[:, -1:]], 1)
        y = np.concatenate([[-.001], y, [y[-1]+.001]])
        if not closed:
            rim_ = lambda i: np.concatenate([foot[i, :1], foot[i], foot[i, -1:]])[None]
            done = np.concatenate([rim_(0), done, rim_(-1)], 0)
            x = np.concatenate([[-.001], x, [x[-1]+.001]])
        middle = out[len(us)//2, len(vs)//2]
        self._grid(finish, done.tolist(), x, y, middle, ground if onto else None, density, closed)
        return lambda u, v: Vector(done[int(round(u*(done.shape[0]-1))), int(round(v*(done.shape[1]-1)))])

    def panel(self, finish, ground, at, out, up, size, round_=0., **more):
        """A flat piece laid on from one side: size is (wide, tall); round_ 1 makes it a disc."""
        out = Vector(out).normalized()
        up = Vector(up)
        up = (up-out*up.dot(out)).normalized()
        right = up.cross(out)
        def rays(u, v):
            a, b = u*2-1, v*2-1
            if round_:
                a, b = a*(1-round_*b*b/2)**.5, b*(1-round_*a*a/2)**.5
            return Vector(at)+right*(a*size[0]/2)+up*(b*size[1]/2), out
        self.lay(finish, ground, rays, size, **more)
        return Vector(at), right, up, out

    def wrap(self, finish, ground, a, b, ahead, shape, size, cells, **more):
        """Cloth round the line a-b. shape(u, v): angle from `ahead` and share of the way to b."""
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        ahead = Vector(ahead)
        ahead = (ahead-axis*ahead.dot(axis)).normalized()
        side = axis.cross(ahead)
        def rays(u, v):
            angle, t = shape(u, v)
            return a.lerp(b, t), ahead*cos(angle)+side*sin(angle)
        return self.lay(finish, ground, rays, size, cells, **more)

    def strip(self, finish, ground, path, width, thick=.0022, lift=.0004, step=.011, taut=16, dome=0., ends=0., onto=True,
              density=1.):
        """Webbing pulled over what lies below, or a padded roll with a dome. path: (point near the
        surface, way out). Returns a function of the share of its length: place, along and out."""
        spots = guided(path, step)
        p = np.array([s[0] for s in spots])
        out = np.array([s[1] for s in spots])
        n = len(p)
        along = np.gradient(p, axis=0)
        along /= np.linalg.norm(along, axis=1, keepdims=True)
        out -= along*(out*along).sum(1, keepdims=True)
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        across = np.cross(along, out)
        reach = np.linspace(-.5, .5, 7)*width
        if ground:
            h = heal(np.array([[np.nan if (g := ground.hit(Vector(p[i]+across[i]*x), Vector(out[i]))) is None else g for x in reach] for i in range(n)]))
        else:
            h = np.zeros((n, 7))
        tilt = (h*reach).sum(1)/(reach**2).sum()
        for _ in range(8):
            tilt = np.convolve(np.pad(tilt, 1, 'edge'), (.25, .5, .25), 'valid')
        low = (h-tilt[:, None]*reach).max(1)
        c = low.copy()
        for _ in range(taut if ground else 0):
            c[1:-1] = np.maximum((c[:-2]+c[2:])/2, low[1:-1])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p+out*c[:, None], axis=0), axis=1))])
        full = np.ones(n)
        if ends:
            near = np.minimum(s, s[-1]-s)
            full = np.sqrt(1-np.clip(1-near/ends, 0, 1)**2)
        if dome:
            xs = np.array([-1, -.96, -.84, -.62, -.32, 0, .32, .62, .84, .96, 1])
            hs = [(-DIVE if abs(x) == 1 else dome*max(1-abs(x)**2.4, 0)**.55) for x in xs]
        else:
            e = min(.0011/width*2, .3)
            xs, hs = np.array([-1, -1, -1+e, 1-e, 1, 1]), [-.0014, thick*.62, thick, thick, thick*.62, -.0014]
        rows = []
        for i in range(n):
            wide = width/2*(.30+.70*full[i])
            rows.append([p[i]+across[i]*(x*wide)+out[i]*(c[i]+lift+tilt[i]*x*wide+(k*(full[i] if dome else 1))) for x, k in zip(xs, hs)])
        x = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs*width/2), np.diff(hs)))])
        # Along the strip first, so that its island lies flat.
        self._grid(finish, rows, s, x, out[n//2], ground if onto else None, density)
        top = p+out*(c+lift+(dome or thick))[:, None]
        def at(share):
            i = min(int(round(share*(n-1))), n-1)
            return Vector(top[i]), Vector(along[i]), Vector(out[i]-across[i]*tilt[i]).normalized()
        return at

    def cord(self, finish, points, r, n=10, step=.010, **more):
        """A hose or cable through points."""
        self.tube(finish, catmull(points, step), r, n, **more)

    def hose(self, finish, points, r, deep=.0022, pitch=.0078, n=16):
        """A corrugated hose through points: rings of it bulge by deep."""
        line = catmull(points, pitch/3)
        way = (line[1]-line[0]).normalized()
        u = way.cross(Vector((0, 0, 1)) if abs(way.z) < .9 else Vector((1, 0, 0))).normalized()
        rows, y = [], [0.]
        for i, p in enumerate(line):
            way = (line[min(i+1, len(line)-1)]-line[max(i-1, 0)]).normalized()
            u = (u-way*u.dot(way)).normalized()
            w = way.cross(u)
            size = r-(deep if i % 3 == 0 else 0)
            rows.append([p+(u*cos(2*np.pi*k/n)+w*sin(2*np.pi*k/n))*size for k in range(n)])
            if i:
                y.append(y[-1]+(p-line[i-1]).length)
        x = np.linspace(0, 2*np.pi*r, n+1)
        middle = len(line)//2
        self._grid(finish, [[row[k] for row in rows] for k in range(n)], x, np.array(y), rows[middle][n//2]-line[middle], None, 1., True)

    def set(self, at, along, out, turn=0.):
        """Frame of a part that sits on a strap: X across it, Y along it, Z out."""
        out = Vector(out).normalized()
        along = Vector(along)
        along = (along-out*along.dot(out)).normalized()
        across = along.cross(out)
        return Matrix.Translation(at)@Matrix((across, along, out)).transposed().to_4x4()@Matrix.Rotation(turn, 4, 'Z')


def guided(path, step):
    """Smooth curve of places with their ways out."""
    p = [Vector(a) for a, _ in path]
    fine = catmull(p, step)
    s = [0.]
    for a, b in zip(p, p[1:]):
        s.append(s[-1]+(b-a).length)
    outs = np.array([Vector(o).normalized() for _, o in path])
    at = np.linspace(0, s[-1], len(fine))
    mixed = np.stack([np.interp(at, s, outs[:, i]) for i in range(3)], 1)
    for _ in range(3):
        mixed[1:-1] = (mixed[:-2]+2*mixed[1:-1]+mixed[2:])/4
    return [(np.array(f), m/np.linalg.norm(m)) for f, m in zip(fine, mixed)]


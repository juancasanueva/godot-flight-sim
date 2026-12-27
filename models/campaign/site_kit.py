"""What the installations (site) and the defenders' vehicles (blue) of the campaign share: shapes, one large sheet
for many models, and its measuring in tiles. The base is the pipeline of the hangar vehicles.

Metres; x right, y forward, z up, all in the coordinates of the model, also for the parts that turn.
"""
import json
import os
import random
import sys
from contextlib import contextmanager
from math import cos, hypot, pi, sin, tau
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.geometry import tessellate_polygon

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent/'hangar'))
import vehicles_surface as surface # noqa: E402
from vehicles_shapes import X, Y, Z, Vehicle, rounded # noqa: E402

SIDE, TILES = int(os.environ.get('SIDE', 4096)), int(os.environ.get('TILES', 2))
KEPT = 'finish', 'part', 'twin', 'slot', 'open', 'hard' # Numbers that faces carry until the export.
APART = 90. # Metres between the models while Cycles measures them.


def at(x, y, z=0., turn=0., axis='Z'):
    return Matrix.Translation((x, y, z))@Matrix.Rotation(turn, 4, axis)


def wall_at(place, out=Y):
    """Frame of a wall seen from outside: x to the right, y up, z out of it."""
    out = Vector(out).normalized()
    side = Z.cross(out).normalized()
    return Matrix.Translation(place)@Matrix((side, out.cross(side), out)).transposed().to_4x4()


def between(a, b, up=Z):
    """Frame with z from a to b and y as near to up as it can be."""
    way = (b-a).normalized()
    side = Vector(up).cross(way)
    side = side.normalized() if side.length > 1e-3 else X.copy()
    return Matrix.Translation((a+b)/2)@Matrix((side, way.cross(side), way)).transposed().to_4x4()


class Kit(Vehicle):
    """Several models on one sheet. Small parts take their surface from a stock: a flat piece of each finish."""

    STOCK = (5., 1.2, 1.) # Wide, high, density.

    def __init__(self, finishes, seed=1):
        super().__init__(finishes)
        self.stocks, self.sizes, self.thin = {}, {}, {} # thin: finishes that get fewer pixels.
        self.burn, self.bend, self.frame_, self.mark, self.scale = None, None, Matrix(), '', 1.
        self.dice = random.Random(seed)
        self.titles, self.sure, self.hard = [], False, False # hard: every edge of these faces stays sharp.

    # -- models and their state ---------------------------------------------------------------

    def model(self, name):
        self.titles.append(name)
        self.node(name)
        self.mark, self.dice = '', random.Random(name)

    def child(self, name, pivot):
        self.node(name, pivot, self.titles[-1])

    @contextmanager
    def wreck(self, burn, bend=None, scale=.7):
        """Burnt: finishes are exchanged by the table burn, places moved by bend."""
        old = self.burn, self.bend, self.mark, self.scale
        self.burn, self.bend, self.mark, self.scale = burn, bend, 'burnt ', scale
        yield
        self.burn, self.bend, self.mark, self.scale = old

    @contextmanager
    def moved(self, *places):
        old = self.frame_
        for m in places:
            self.frame_ = self.frame_@m
        yield
        self.frame_ = old

    # -- the one way in -----------------------------------------------------------------------

    def add(self, verts, faces, uvs, finish, density=1., twin=None, place=None, smooth=True, open_=False):
        now, base = self.now, len(self.now['v'])
        place = self.frame_@(place or Matrix())
        flip = place.to_3x3().determinant() < 0
        names = [finish]*len(faces) if isinstance(finish, str) else list(finish)
        if self.burn is not None:
            names = [n if n in self.burn.values() else self.burn.get(n, self.burn['*']) for n in names]
        spots = [place@Vector(p) for p in verts]
        if self.bend:
            spots = [self.bend(p) for p in spots]
        now['v'] += [p-now['at'] for p in spots]
        self.parts += 1
        corners, slots = [None]*len(faces), [0]*len(faces)
        stock = twin == 'stock'
        if stock:
            for island in uvs:
                slot, wide, high = self.stock(names[next(iter(island))])
                for i, uv in self.fit(island, density, wide, high).items():
                    corners[i], slots[i] = uv, slot
            again = True
        else:
            uvs = [part for island in uvs for part in pieces(faces, island)]
            flat = []
            for island in uvs:
                dense = density*self.scale*self.thin.get(names[next(iter(island))], 1)
                flat.append({i: [(c[0]*dense, c[1]*dense) for c in uv] for i, uv in island.items()})
            slot, again = self.shared((self.mark, names[0], twin), names, flat) if twin else (self.slots, False)
            for k, island in enumerate(flat):
                for i, uv in island.items():
                    corners[i], slots[i] = uv, slot+k
            if not again:
                self.slots += len(flat)
        for face, uv, name, slot in zip(faces, corners, names, slots):
            if flip:
                face, uv = face[::-1], uv[::-1]
            now['f'].append([base+i for i in face])
            now['uv'].append(uv)
            now['finish'].append(self.finishes.index(name))
            now['part'].append(self.parts)
            now['twin'].append(again)
            now.setdefault('slot', []).append(slot)
            now.setdefault('open', []).append(open_ or self.sure)
            now.setdefault('hard', []).append(self.hard)

    def shared(self, key, names, islands):
        """Where an equal shape lies on the sheet. One a little larger is pressed into that place, one with other pieces
        gets a place of its own: over the edge it would show what lies beside it."""
        mine = []
        for island in islands:
            points = np.array([c for uv in island.values() for c in uv])
            mine.append((names[next(iter(island))], points.min(0), np.ptp(points, axis=0)))
        for slot, first in self.twins.setdefault(key, []):
            if len(first) != len(mine) or any(a[0] != b[0] or (b[2] > a[2]*1.5+.02).any() for a, b in zip(first, mine)):
                continue
            for island, (_, low, size), (_, at, had) in zip(islands, first, mine):
                if (at < low-1e-4).any() or (at+had > low+size+1e-4).any():
                    press = np.minimum(1, size/np.maximum(had, 1e-9))
                    for i, uv in island.items():
                        island[i] = [tuple(low+(np.array(c)-at)*press) for c in uv]
            return slot, True
        self.twins[key].append((self.slots, mine))
        return self.slots, False

    def stock(self, finish):
        if finish not in self.stocks:
            wide, high, density = self.sizes.get(finish, self.STOCK)
            self.stocks[finish] = (self.slots, wide*density, high*density)
            self.slots += 1
            row = len(self.stocks)*2.
            old = self.now
            if 'Stock' not in self.nodes:
                self.node('Stock')
            now = self.now = self.nodes['Stock']
            base = len(now['v'])
            now['v'] += [Vector((x, row, z)) for x, z in ((0, 2), (wide, 2), (wide, 2+high), (0, 2+high))]
            now['f'].append([base+i for i in range(4)])
            now['uv'].append([(a*density, b*density) for a, b in ((0, 0), (wide, 0), (wide, high), (0, high))])
            self.parts += 1
            for key, value in dict(finish=self.finishes.index(finish), part=self.parts, twin=False,
                                   slot=self.stocks[finish][0], open=True, hard=False).items():
                now.setdefault(key, []).append(value)
            self.now = old
        return self.stocks[finish]

    def fit(self, island, density, wide, high):
        """Lay an island anywhere on a stock; what is too long is pressed together along it."""
        points = np.array([c for uv in island.values() for c in uv])*density
        low, size = points.min(0), np.maximum(np.ptp(points, axis=0), 1e-6)
        turn = size[1] > size[0]
        if turn:
            size = size[::-1]
        k = np.minimum(1, np.array([wide, high])*.96/size)
        shift = [self.dice.uniform(.02*n, max(.021*n, n*.98-s*f)) for n, s, f in zip((wide, high), size, k)]
        out = {}
        for i, uv in island.items():
            flat = [((c[0]*density-low[0]), (c[1]*density-low[1])) for c in uv]
            flat = [(b, points[:, 0].max()-low[0]-a) for a, b in flat] if turn else flat
            out[i] = [(a*k[0]+shift[0], b*k[1]+shift[1]) for a, b in flat]
        return out

    def solid(self, *rest, **more):
        self.sure = True # These know their outside; asking Blender goes wrong where faces were left out.
        super().solid(*rest, **more)
        self.sure = False

    def tube(self, finish, points, r, n=12, bend=0., steps=5, caps=True, density=1., twin=None, place=None):
        """A round bar as in Vehicle, but with true mitres, so that thin bars do not twist at sharp corners."""
        self.sure = True
        with self.along(points) as line:
            line = [Vector(p) for p in line]
            line = rounded(line, bend, steps) if bend else line
            ways = [(b-a).normalized() for a, b in zip(line, line[1:])]
            u = ways[0].cross(Z if abs(ways[0].z) < .9 else X).normalized()
            verts, faces, long, strip = [], [], 0., {}
            for i, p in enumerate(line):
                ahead, behind = ways[min(i, len(ways)-1)], ways[max(i-1, 0)]
                t, w = (ahead+behind).normalized(), behind.cross(u)
                for k in range(n):
                    d = u*cos(tau*k/n)+w*sin(tau*k/n)
                    verts.append(p+(d-behind*d.dot(t)/max(.35, behind.dot(t)))*r)
                u = behind.rotation_difference(ahead)@u
                if i:
                    far = long+(p-line[i-1]).length
                    for k in range(n):
                        a, b, k0, k1 = i*n-n, i*n, k/n*tau*r, (k+1)/n*tau*r
                        strip[len(faces)] = [(k0, long), (k1, long), (k1, far), (k0, far)]
                        faces.append([a+k, a+(k+1) % n, b+(k+1) % n, b+k])
                    long = far
            islands, ring = [strip], [(r*cos(tau*k/n), r*sin(tau*k/n)) for k in range(n)]
            if caps:
                islands += [{len(faces): ring[::-1]}, {len(faces)+1: ring}]
                faces += [list(range(n))[::-1], list(range(len(verts)-n, len(verts)))]
            self.add(verts, faces, islands, finish, density, twin, place)
        self.sure = False

    def lathe(self, *rest, **more):
        old, self.sure = self.sure, True
        super().lathe(*rest, **more)
        self.sure = old

    @contextmanager
    def along(self, points):
        """Bars bend by their axis only, so that they keep their section."""
        bend, frame = self.bend, self.frame_
        if bend:
            points, self.bend, self.frame_ = [bend(frame@Vector(p)) for p in points], None, Matrix()
        yield points
        self.bend, self.frame_ = bend, frame

    # -- shapes with their own direction ------------------------------------------------------

    def panel(self, finish, loops, thick=.1, place=None, rim=None, back=None, density=1., twin=None, smooth=False,
              front=True, outer=True):
        """A flat plate with holes, seen from the front, which looks to +z at z = 0. loops: outline, then the holes.
        back: finish of the far side, False to leave it out; rim: finish of the edges, likewise; outer: False when other
        walls cover the outline, 'top' to leave out its foot, or a function of both ends of an edge."""
        if isinstance(loops[0][0], (int, float)):
            loops = [loops]
        loops = [list(l) for l in loops]
        for k, l in enumerate(loops):
            area = sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(l, l[1:]+l[:1]))
            if (area < 0) == (k == 0):
                l.reverse()
        flat = [p for l in loops for p in l]
        count, low = len(flat), [min(p[k] for p in flat) for k in (0, 1)]
        verts = [(a, b, 0) for a, b in flat]+[(a, b, -thick) for a, b in flat]
        faces, names, one, two, islands = [], [], {}, {}, []
        for t in tessellate_polygon([[Vector((*p, 0)) for p in l] for l in loops]):
            (ax, ay), (bx, by), (cx, cy) = (flat[i] for i in t)
            area = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(area) < 1e-8:
                continue
            t = list(t) if area > 0 else list(t)[::-1]
            if front:
                one[len(faces)] = [(flat[i][0]-low[0], flat[i][1]-low[1]) for i in t]
                faces.append(t)
                names.append(finish)
            if back is not False:
                two[len(faces)] = [(low[0]-flat[i][0], flat[i][1]-low[1]) for i in t[::-1]]
                faces.append([i+count for i in t[::-1]])
                names.append(back or finish)
        islands = [i for i in (one, two) if i]
        self.add(verts, faces, islands, names, density, twin, place, open_=True)
        if rim is False:
            return
        if outer == 'top':
            foot = min(p[1] for p in loops[0])
            outer = lambda a, b: max(a[1], b[1]) > foot+.02
        rims, faces, base = [], [], 0
        for k, l in enumerate(loops):
            for i in range(len(l)):
                j = (i+1) % len(l)
                if k == 0 and (not outer or callable(outer) and not outer(l[i], l[j])):
                    continue
                long = hypot(l[j][0]-l[i][0], l[j][1]-l[i][1])
                rims.append({len(faces): [(0, 0), (0, thick), (long, thick), (long, 0)]})
                faces.append([base+i, base+i+count, base+j+count, base+j])
            base += len(l)
        self.add(verts, faces, rims, rim or finish, density, 'stock', place, open_=True)

    def skin(self, finish, rows, thick=0., under=None, rim=None, keep=None, loop=False, split=(1, 1), density=1.,
             twin=None, place=None, top=False):
        """A surface through rows of points; it looks to (next in the row) x (next row). thick: a second one
        behind it, with rims round it and round the holes that keep(i, j) leaves. finish may be a function of (i, j);
        top: the sheet is laid on from above, for what lies nearly flat."""
        rows = [[Vector(p) for p in row] for row in rows]
        if thick and self.bend: # Bent first and thickened after, or strong bends would turn it inside out.
            with self.along([(place or Matrix())@p for row in rows for p in row]) as bent:
                rows = [bent[i*len(rows[0]):(i+1)*len(rows[0])] for i in range(len(rows))]
                self.skin(finish, rows, thick, under, rim, keep, loop, split, density, twin, None, top)
            return
        m, n = len(rows), len(rows[0])
        wide = n if loop else n-1
        along = np.zeros((m, wide+1))
        for i, row in enumerate(rows):
            for j in range(wide):
                along[i, j+1] = along[i, j]+(row[(j+1) % n]-row[j]).length
        u = along.mean(0)
        steps = [np.mean([(rows[i+1][j]-rows[i][j]).length for j in range(n)]) for i in range(m-1)]
        w = np.concatenate([[0], np.cumsum(steps)])
        cells = {(i, j) for i in range(m-1) for j in range(wide) if keep is None or keep(i, j)}
        verts = [p for row in rows for p in row]
        ring = lambda i, j: [i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j]
        # Both sides of a sheet are cut along the same diagonal, or a twisted cell would pierce itself.
        cuts = ((0, 1, 2), (0, 2, 3)) if thick else ((0, 1, 2, 3),)
        tiles = {}
        for i, j in sorted(cells):
            tiles.setdefault((i*split[0]//(m-1), j*split[1]//wide), []).append((i, j))
        def lay(offset, back, name):
            faces, islands = [], []
            for tile in tiles.values():
                island = {}
                for i, j in tile:
                    ids, uv = ring(i, j), [(u[j], w[i]), (u[j+1], w[i]), (u[j+1], w[i+1]), (u[j], w[i+1])]
                    if top:
                        uv = [verts[k][:2] for k in ids]
                    for cut in cuts:
                        cut = cut[::-1] if back else cut
                        island[len(faces)] = [(-uv[k][0], uv[k][1]) if back else uv[k] for k in cut]
                        faces.append([offset+ids[k] for k in cut])
                islands.append(island)
            return faces, islands
        faces, islands = lay(0, False, finish)
        order = [cell for tile in tiles.values() for cell in tile for _ in cuts]
        names = [finish(*cell) for cell in order] if callable(finish) else finish
        self.add(verts, faces, islands, names, density, twin, place, open_=True)
        if not thick:
            return
        normals = [Vector() for _ in verts]
        for i, j in sorted(cells):
            a, b, c, d = (verts[k] for k in ring(i, j))
            way = (c-a).cross(d-b)
            for k in ring(i, j):
                normals[k] += way.normalized() if way.length > 1e-9 else way
        inner = [p-q.normalized()*thick for p, q in zip(verts, normals)]
        faces, islands = lay(0, True, under)
        self.add(inner, faces, islands, under or finish, density*.55, twin and twin+' under', place, open_=True)
        rims, faces, count = [], [], len(verts)
        for i, j in sorted(cells):
            a, b, c, d = ring(i, j)
            for (p, q), beside in zip(((a, b), (b, c), (c, d), (d, a)),
                                      ((i-1, j), (i, (j+1) % wide if loop else j+1), (i+1, j),
                                       (i, (j-1) % wide if loop else j-1))):
                if beside not in cells:
                    long = (verts[p]-verts[q]).length
                    rims.append({len(faces): [(0, 0), (0, thick), (long, thick), (long, 0)]})
                    faces.append([p, p+count, q+count, q])
        if rim is not False:
            self.add(verts+inner, faces, rims, rim or under or finish, density, 'stock', place, open_=True)

    def beam(self, finish, a, b, wide, high=None, up=Z, twin='stock', ends=True, density=1.):
        with self.along((a, b)) as (a, b):
            a, b = Vector(a), Vector(b)
            self.box(finish, (0, 0, 0), (wide, high or wide, (b-a).length), place=between(a, b, up), twin=twin,
                     density=density,
                     hide=None if ends else [Z, -Z])

    def girder(self, finish, a, b, high, wide, web=.05, up=Z, twin='stock'):
        """A rolled beam with two flanges."""
        with self.along((a, b)) as (a, b):
            a, b = Vector(a), Vector(b)
            place, long = between(a, b, up), (b-a).length
            for s in (-1, 1):
                self.box(finish, (0, s*(high-web)/2, 0), (wide, web, long), place=place, twin=twin)
            self.box(finish, (0, 0, 0), (web, high-2*web, long), place=place, twin=twin, hide=[Z, -Z, Y, -Y])

    def rod(self, finish, points, r, n=4, caps=False, twin='stock', bend=0., steps=3):
        self.tube(finish, points, r, n, bend, steps, caps, twin=twin)

    def rail(self, finish, line, high=1.05, r=.03, gap=1.8, rows=2, closed=False, post=None):
        """A handrail along a line on the ground of it."""
        line = [Vector(p) for p in line]
        for k in range(rows):
            up = Z*high*(k+1)/rows
            self.rod(finish, [p+up for p in line+(line[:1] if closed else [])], r, 3)
        for a, b in zip(line, line[1:]+(line[:1] if closed else [])):
            if not closed and b is line[0]:
                break
            count = max(1, round((b-a).length/gap))
            for i in range(count):
                p = a.lerp(b, i/count)
                self.rod(post or finish, [p, p+Z*high], r, 3)
        if not closed:
            self.rod(post or finish, [line[-1], line[-1]+Z*high], r, 3)

    def lattice(self, finish, legs, levels, leg=.12, brace=.06, cross=True, rings=True):
        """A tower of four or three legs. legs: corners at t from 0 to 1; levels: the values of t with a ring.
        cross: two braces in every field, otherwise one."""
        for turn, (a, b) in enumerate(zip(levels, levels[1:])):
            low, high = legs(a), legs(b)
            count = len(low)
            for i in range(count):
                j = (i+1) % count
                self.beam(finish, low[i], high[i], leg, ends=False)
                self.rod(finish, [low[i], high[j]] if (i+turn) % 2 or cross else [low[j], high[i]], brace*.62, 3)
                if cross:
                    self.rod(finish, [low[j], high[i]], brace*.62, 3)
                if rings:
                    self.rod(finish, [high[i], high[j]], brace*.7, 3)

    # -- ruins --------------------------------------------------------------------------------

    def chunk(self, finish, place, size, kind=None, rim='broken'):
        """A lump of a broken slab. All lumps are one of eight."""
        kind = self.dice.randrange(8) if kind is None else kind
        dice = random.Random(kind)
        count = 5+kind % 3
        ring = [(dice.uniform(.36, .52)*cos(tau*(i+dice.uniform(-.3, .3))/count),
                 dice.uniform(.36, .52)*sin(tau*(i+dice.uniform(-.3, .3))/count))
                for i in range(count)]
        verts = [(a, b, dice.uniform(.42, .5)) for a, b in ring]
        verts += [(a*dice.uniform(1, 1.3), b*dice.uniform(1, 1.3), dice.uniform(-.25, .2)) for a, b in ring]
        verts += [(a*dice.uniform(.7, 1.05), b*dice.uniform(.7, 1.05), -.5) for a, b in ring]
        faces, islands, names = [list(range(count))], [{0: ring}], [finish]
        strip = {}
        for r in (1, 0):
            for i in range(count):
                j = (i+1) % count
                strip[len(faces)] = [(i*.6, (1-r)*.5), (i*.6+.6, (1-r)*.5), (i*.6+.6, (1-r)*.5+.5), (i*.6, (1-r)*.5+.5)]
                faces.append([(r+1)*count+i, (r+1)*count+j, r*count+j, r*count+i])
                names.append(rim)
        islands.append(strip)
        islands.append({len(faces): [(-a, b) for a, b in ring[::-1]]})
        faces.append(list(range(2*count, 3*count))[::-1])
        names.append(rim)
        self.add(verts, faces, islands, names, 1.2, f'chunk {kind} {rim}', place@Matrix.Diagonal((*size, 1)),
                 open_=True)

    def rubble(self, finish, spots, sizes=(.3, 1.6), flat=.35, rim='broken', deep=.25):
        """Lumps at places on the ground; deep: how far they are sunk, in parts of their height."""
        for p in spots:
            s = self.dice.triangular(*sizes, sizes[0])
            size = (s, s*self.dice.uniform(.6, 1), s*self.dice.uniform(flat*.6, flat*1.4))
            lean = Matrix.Rotation(self.dice.uniform(-.5, .5), 4, 'X')
            lean = lean@Matrix.Rotation(self.dice.uniform(-.5, .5), 4, 'Y')
            self.chunk(finish, Matrix.Translation(Vector(p)+Z*size[2]*(.5-deep))@
                       Matrix.Rotation(self.dice.uniform(0, tau), 4, 'Z')@lean, size, rim=rim)

    def bars(self, p, count=5, long=1.2, finish='rust', way=Z, r=.02, spread=.6):
        """Bent reinforcement that sticks out of a break."""
        for _ in range(count):
            a = Vector(p)+Vector([self.dice.uniform(-spread, spread) for _ in range(3)])*.6
            b = a+Vector(way)*long*self.dice.uniform(.3, .5)+Vector([self.dice.uniform(-.2, .2) for _ in range(3)])
            c = b+Vector(way)*long*self.dice.uniform(.1,
                                                     .4)+Vector([self.dice.uniform(-.5, .5) for _ in range(3)])*long*.6
            self.rod(finish, [a, b, c], r, 3)

    def heap(self, finish, middle, rx, ry, high, rings=5, n=18, rough=.25, skirt=.3, density=1., low=0., power=1.5,
             shape=None):
        """A pile that runs out on the ground."""
        seed = Vector([self.dice.uniform(0, 90) for _ in range(3)])
        rows = []
        for i in range(rings+1):
            t = 1-i/rings
            row = []
            for j in range(n):
                a = tau*j/n
                wave = 1+.22*noise.noise(seed+Vector((cos(a), sin(a),
                                                      0))*1.3)+.15*t*noise.noise(seed+Vector((cos(a), sin(a), 3))*4.)
                x, y = middle[0]+rx*t*wave*cos(a), middle[1]+ry*t*wave*sin(a)
                z = high*(1-t**power)**1.2 if shape is None else shape(t, a)
                z *= 1+rough*2*noise.noise(seed+Vector((x, y, 0))*.8)*(t < 1)
                row.append((x, y, low+z if t < 1 else low-skirt))
            rows.append(row if i < rings else [(middle[0], middle[1], low+z)]*n)
        self.skin(finish, rows, loop=True, density=density, top=True)


def pieces(faces, island):
    """Islands with holes may hang together no more; every part gets a place of its own."""
    if len(island) == 1:
        return [island]
    home = {}
    def root(k):
        while home[k] != k:
            k = home[k]
        return k
    edges = {}
    for f in island:
        home[f] = f
        ring = [(faces[f][k], round(p[0], 3), round(p[1], 3)) for k, p in enumerate(island[f])]
        for a, b in zip(ring, ring[1:]+ring[:1]):
            other = edges.setdefault((min(a, b), max(a, b)), f)
            if other != f:
                home[root(f)] = root(other)
    out = {}
    for f, uv in island.items():
        out.setdefault(root(f), {})[f] = uv
    return list(out.values())


def ragged(points, dice, depth=.4, step=.8, ends=False):
    """A broken edge along a flat line."""
    out = [points[0]] if ends else []
    for a, b in zip(points, points[1:]):
        long = hypot(b[0]-a[0], b[1]-a[1])
        count = max(1, round(long/step))
        nx, ny = -(b[1]-a[1])/long, (b[0]-a[0])/long
        for i in range(1 if ends else 0, count):
            t, d = (i+dice.uniform(-.35, .35)*(i > 0))/count, dice.uniform(-depth, depth)
            out.append((a[0]+(b[0]-a[0])*t+nx*d, a[1]+(b[1]-a[1])*t+ny*d))
    return out+([points[-1]] if ends else [points[-1]])


def crumple(amount, size, seed=0, sag=None):
    """Bends sheet metal and frames; sag(p) moves places on top of it."""
    shift = Vector((seed*7.3, seed*3.1, seed*5.7))
    def bend(p):
        q = p+noise.noise_vector(p/size+shift)*amount
        return q+Vector(sag(p)) if sag else q
    return bend


def turned_about(point, angle, axis='X'):
    return Matrix.Translation(point)@Matrix.Rotation(angle, 4, axis)@Matrix.Translation(-Vector(point))


# -- from shapes to one sheet and a file ------------------------------------------------------

def assemble(v, family, out, work, export):
    objects = {}
    mat = bpy.data.materials.new(family)
    mat.use_backface_culling = True
    for key in v.order[1:]:
        node = v.nodes[key]
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata([tuple(p) for p in node['v']], [], node['f'])
        uv = mesh.uv_layers.new(name='Sheet')
        uv.data.foreach_set('uv', [c for f in node['uv'] for p in f for c in p])
        for kind in KEPT:
            mesh.attributes.new(kind, 'INT', 'FACE').data.foreach_set('value', [int(x) for x in node[kind]])
        mesh.materials.append(mat)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        layer = bm.faces.layers.int['open']
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if not f[layer]])
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context='FACES')
        stiff = bm.faces.layers.int['hard']
        strong = np.array([len(e.link_faces) == 2 and any(f[stiff] for f in e.link_faces) and e.calc_face_angle(0) > .12
                           for e in bm.edges])
        bm.to_mesh(mesh)
        bm.free()
        mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=.72)
        if strong.any():
            sharp = mesh.attributes.get('sharp_edge') or mesh.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
            old = np.zeros(len(strong), bool)
            sharp.data.foreach_get('value', old)
            sharp.data.foreach_set('value', old | strong)
        ob = bpy.data.objects.new(key, mesh)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new('Even', 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
        mod.mode = 'FACE_AREA_WITH_ANGLE'
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        ob.data.name = key
        objects[key] = ob
    raw = pack(objects)
    target(v, objects, raw, work, family)
    for key, ob in objects.items():
        ob.matrix_local = Matrix.Translation(v.nodes[key]['at'])
        if v.nodes[key]['parent']:
            ob.parent = objects[v.nodes[key]['parent']]
    for title in v.titles:
        parts = [title]+[k for k in v.order if v.nodes[k]['parent'] == title]
        co = np.array([p+v.nodes[k]['at'] for k in parts for p in v.nodes[k]['v']])
        low, high = co.min(0), co.max(0)
        print(f'# {title}: {sum(len(objects[k].data.polygons) for k in parts)} triangles, '
              f'x {low[0]:.2f} {high[0]:.2f}  '
              f'y {low[1]:.2f} {high[1]:.2f}  z {low[2]:.2f} {high[2]:.2f}  {[k for k in parts[1:]]}')
    if export:
        for key, ob in objects.items():
            ob.select_set(key != 'Stock')
            for name in [a.name for a in ob.data.attributes if a.name in KEPT]:
                ob.data.attributes.remove(ob.data.attributes[name])
        bpy.ops.export_scene.gltf(filepath=str(out/f'{family}.glb'), export_format='GLB', export_yup=True,
                                  use_selection=True,
                                  export_tangents=True, export_image_format='NONE', export_animations=False,
                                  export_extras=False)


def pack(objects):
    """Pack the islands of all nodes. Whatever shares an island follows the turn, scale and shift of its first owner."""
    uvs, slots, owns = {}, {}, {}
    for key, ob in objects.items():
        mesh = ob.data
        uv = np.zeros(len(mesh.loops)*2, np.float32)
        mesh.uv_layers[0].data.foreach_get('uv', uv)
        uvs[key] = uv.reshape(-1, 3, 2).astype(np.float64)
        slots[key], owns[key] = surface.values(mesh, 'slot'), surface.values(mesh, 'twin') == 0
    flat = np.concatenate([uvs[k][owns[k]] for k in objects])
    slot = np.concatenate([slots[k][owns[k]] for k in objects])
    keys = np.column_stack([np.repeat(slot, 3), np.round(flat.reshape(-1, 2)*5e3).astype(np.int64)])
    unique, back = np.unique(keys, axis=0, return_inverse=True)
    back = back.reshape(-1, 3)
    good = (back[:, 0] != back[:, 1]) & (back[:, 1] != back[:, 2]) & (back[:, 0] != back[:, 2])
    raw = unique[:, 1:]/5e3
    # Islands wait side by side, so that none lies on another.
    cell = 64
    shift = np.column_stack([unique[:, 0] % cell, unique[:, 0]//cell])*float(np.ptp(raw, axis=0).max()+1)-raw.min(0)
    mesh = bpy.data.meshes.new('_pack')
    mesh.from_pydata(np.column_stack([raw+shift, np.zeros(len(raw))]).tolist(), [], back[good].tolist())
    layer = mesh.uv_layers.new(name='Sheet')
    vertex = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', vertex)
    layer.data.foreach_set('uv', (raw+shift)[vertex].astype(np.float32).ravel())
    ob = bpy.data.objects.new('_pack', mesh)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION',
                            margin=1.8/SIDE,
                            shape_method=os.environ.get('PACK', 'CONCAVE'))
    bpy.ops.object.mode_set(mode='OBJECT')
    done = np.zeros(len(mesh.loops)*2, np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', done)
    place = np.zeros((len(unique), 2))
    seen = np.zeros(len(unique), bool)
    # The packer sometimes lets an island stick out of the sheet by some pixels: all of them shrink a little then.
    low, high = done.min(), done.max()
    if low < 0 or high > 1:
        done = (done-low+1/SIDE)/(high-low+2/SIDE)
    place[vertex], seen[vertex] = done.reshape(-1, 2), True
    bpy.data.objects.remove(ob, do_unlink=True)
    # Turn and scale as a complex factor, one for each island.
    count = int(max(s.max() for s in slots.values()))+1
    a, b = raw[:, 0]+1j*raw[:, 1], place[:, 0]+1j*place[:, 1]
    ids, a, b = unique[seen, 0], a[seen], b[seen]
    size = np.maximum(np.bincount(ids, minlength=count), 1)
    mean = lambda x: (np.bincount(ids, x.real, count)+1j*np.bincount(ids, x.imag, count))/size
    ma, mb = mean(a), mean(b)
    turn = mean((b-mb[ids])*np.conj(a-ma[ids]))/np.maximum(mean(np.abs(a-ma[ids])**2+0j).real, 1e-12)
    move = mb-turn*ma
    away = np.abs(turn[ids]*a+move[ids]-b)
    error = away.max()
    if error*SIDE > 1:
        for k in np.unique(ids[away*SIDE > 1])[:12]:
            print('# apart', k, [(key, np.unique(surface.values(ob.data, 'finish')[slots[key] == k]),
                                  (slots[key] == k).sum()) for key, ob in objects.items() if (slots[key] == k).any()])
    for key, ob in objects.items():
        z = uvs[key][..., 0]+1j*uvs[key][..., 1]
        z = turn[slots[key]][:, None]*z+move[slots[key]][:, None]
        ob.data.uv_layers[0].data.foreach_set('uv', np.stack([z.real, z.imag], -1).astype(np.float32).ravel())
    area = surface.twice(place[back]).sum()/2
    if os.environ.get('SHARES'): # Who takes how much of the sheet, in percent.
        total = {}
        for key, ob in objects.items():
            size = surface.twice(ob.data.uv_layers[0].uv
                                 and np.array([c.vector
                                               for c in ob.data.uv_layers[0].uv]).reshape(-1, 3, 2))/2*owns[key]
            total[key] = size.sum()*100
        print('# shares', '  '.join(f'{k} {x:.1f}' for k, x in sorted(total.items(), key=lambda t: -t[1])))
    print(f'# sheet: {area*100:.0f} % used by {len(np.unique(ids))} islands, '
          f'{np.median(np.abs(turn[np.unique(ids)]))*SIDE:.1f} pixels per metre, off by {error*SIDE:.2f} pixels')
    assert error*SIDE < 1, 'an island came apart'
    return uvs


def target(v, objects, raw, work, family):
    """One mesh of all faces that own their texels, and one with everything that shades them."""
    verts, normals, uvs, info, local, flats, others, spots = ([] for _ in range(8))
    for i, (key, ob) in enumerate(objects.items()):
        mesh, node = ob.data, v.nodes[key]
        home = v.titles.index(node['parent'] or key) if key != 'Stock' else len(v.titles)
        shift = np.array([(home % 8)*APART, home//8*APART, 0])
        pivot = np.array(node['at'])
        co = np.zeros(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)+pivot
        tri = np.zeros(len(mesh.loops), np.int32)
        mesh.loops.foreach_get('vertex_index', tri)
        n = np.zeros(len(mesh.loops)*3, np.float32)
        mesh.corner_normals.foreach_get('vector', n)
        uv = np.zeros(len(mesh.loops)*2, np.float32)
        mesh.uv_layers[0].data.foreach_get('uv', uv)
        tri, n, uv = tri.reshape(-1, 3), n.reshape(-1, 3, 3), uv.reshape(-1, 3, 2)
        finish, part, twin = (surface.values(mesh, k) for k in ('finish', 'part', 'twin'))
        p = co[tri]
        area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        flat = surface.twice(uv)
        own = (twin == 0) & (flat > 1e-12)
        verts.append((p[own]+shift).reshape(-1, 3))
        local.append(p[own].reshape(-1, 3))
        flats.append(np.pad(raw[key][own].reshape(-1, 2), ((0, 0), (0, 1)))) # Places on the shape before the packing.
        normals.append(n[own].reshape(-1, 3))
        uvs.append(uv[own].reshape(-1, 2))
        info.append(np.column_stack([finish[own]+64*i, part[own], np.sqrt(area[own]/np.maximum(flat[own], 1e-12))]))
        others.append((p[~own]+shift).reshape(-1, 3))
        if key != 'Stock' and not node['parent']:
            spots.append(shift)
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
    row = mesh.attributes.new('info', 'FLOAT_VECTOR', 'FACE').data
    row.foreach_set('vector', np.concatenate(info).astype(np.float32).ravel())
    for key, spots_ in (('local', local), ('flat', flats)):
        row = mesh.attributes.new(key, 'FLOAT_VECTOR', 'POINT').data
        row.foreach_set('vector', np.concatenate(spots_).astype(np.float32).ravel())
    mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
    mesh.normals_split_custom_set(np.concatenate(normals).tolist())
    mesh_of('_shade', others)
    mesh_of('_ground', [np.array([(-40, -40, -.03), (40, -40, -.03), (40, 40, -.03), (-40, -40, -.03), (40, 40, -.03),
                                  (-40, 40, -.03)])+s for s in spots])
    text = dict(nodes=list(objects), art=[{k: list(x) if isinstance(x, Vector) else x for k,
                                           x in a.items()} for a in v.art],
                spots=[(n, k, list(p), s, w) for n, k, p, s, w in v.spots])
    (work/f'{family}.json').write_text(json.dumps(text))


def bake(family, work, reach, edges, more):
    """Measured tile by tile: the whole sheet at once would not fit in the memory allowed here."""
    layer = bpy.data.objects['_target'].data.uv_layers[0].data
    whole = np.zeros(len(layer)*2, np.float32)
    layer.foreach_get('uv', whole)
    whole = whole.reshape(-1, 2)
    surface.SIDE = SIDE//TILES
    for row in range(TILES):
        for column in range(TILES):
            layer.foreach_set('uv', (whole*TILES-[column, row]).astype(np.float32).ravel())
            bpy.context.view_layer.update()
            surface.bake(f'{family}_{row}{column}', work, reach, edges, more)
            for image in list(bpy.data.images):
                bpy.data.images.remove(image)


def run(family, parts, finishes, look, reach, edges, sizes=None, thin=None, more=()):
    """parts: functions that build models into the kit, by the names one can ask for. more: also measure 'flat'."""
    steps = sys.argv[sys.argv.index('--')+1:]
    only = [s for s in steps if s in parts]
    out, work = Path(os.environ.get('OUT', HERE)), Path(os.environ['WORK'])
    if 'mesh' in steps or 'bake' in steps:
        bpy.ops.wm.read_homefile(use_empty=True)
        kit = Kit(list(finishes))
        kit.sizes, kit.thin = sizes or {}, thin or {}
        for name in only or parts:
            parts[name](kit)
        assemble(kit, family, out, work, 'mesh' in steps)
        if 'bake' in steps:
            bake(family, work, reach, edges, more)
    if 'look' in steps:
        look(family, out, work, Path(os.environ['SCANS']), SIDE, TILES)

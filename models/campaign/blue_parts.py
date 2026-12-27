"""Parts that the defenders' vehicles share: lofted armour, running gear, tyres, guns, sights and stowage.

Sides: s = 1 is the right one (+x). Everything that comes twice shares its piece of the sheet through 'twin'.
"""
from contextlib import contextmanager
from math import cos, pi, radians, sin, tau

import bmesh
from mathutils import Matrix, Vector

from site_kit import X, Y, Z, at, between, crumple

SIDES = (1, -1)
# What the fire makes of every finish.
CHAR = {'tan': 'charred tan', 'green': 'charred green', 'camouflage': 'charred green', 'canvas green': 'charcoal',
        'canvas tan': 'charcoal',
        'bags': 'charcoal', 'glass': 'void', 'prism': 'void', 'mirror': 'void', 'tyre': 'burnt tyre',
        'tyre wall': 'burnt tyre', 'track': 'burnt',
        'tan grille': 'burnt grille', 'green grille': 'burnt grille', 'pad': 'burnt tyre', 'void': 'void', 'ash': 'ash',
        '*': 'burnt'}


@contextmanager
def trusted(v):
    """Shapes that know their outside; asking Blender goes wrong on open ones."""
    old, v.sure = v.sure, True
    yield
    v.sure = old


def lathe(v, *rest, **more):
    with trusted(v):
        v.lathe(*rest, **more)


# -- armour -----------------------------------------------------------------------------------

def both(half):
    """A closed ring from its right half, given from below to above."""
    return [tuple(p) for p in half]+[(-p[0], p[1], p[2]) for p in reversed(half)]


def loft(v, finish, rings, r=0., n=1, cuts=(), **more):
    """A closed body through rings of equally many corners; r rounds its strong edges. cuts: steps along x and y in
    which it is divided, so that a fire can bend it."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i+1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if r:
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=edges, offset=r, segments=n, profile=.5, affect='EDGES', clamp_overlap=True)
    for axis, step in enumerate(cuts):
        reach = max(abs(c.co[axis]) for c in bm.verts)
        for i in range(int(reach/step)+1):
            for side in SIDES:
                place, way = Vector(), Vector()
                place[axis], way[axis] = side*(i+.5)*step, 1
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=place, plane_no=way)
    v.hard = True
    v.solid(bm, finish, **more)
    v.hard = False


def leaf(v, finish, corners, thick=.02, **more):
    """A plate of flat corners in space, seen from its outside against the clock."""
    corners = [Vector(p) for p in corners]
    way = Vector()
    for a, b in zip(corners, corners[1:]+corners[:1]):
        way += a.cross(b)
    way.normalize()
    loft(v, finish, [[p-way*thick for p in corners], corners], **more)


def wedge(v, finish, low, high, z0, z1, **more):
    """A block between two flat outlines."""
    loft(v, finish, [[(x, y, z0) for x, y in low], [(x, y, z1) for x, y in high]], **more)


def mark(v, picture, p, right, up, size, depth, **more):
    """Artwork that follows the frame in which its plate was made."""
    turn = v.frame_.to_3x3()
    v.print(picture, v.frame_@Vector(p), turn@Vector(right), turn@Vector(up), size, depth, **more)


def pipe(v, finish, a, way, line, n=12, **more):
    """Round, thick and thin along a direction: gun barrels, exhausts, sights. line: (radius, distance)."""
    lathe(v, finish, line, a, way, n, **more)


# -- tracks -----------------------------------------------------------------------------------

def hull_of(points):
    """Convex outline, against the clock."""
    points = sorted(set(points))
    def half(row):
        out = []
        for p in row:
            while len(out) > 1 and (out[-1][0]-out[-2][0])*(p[1]-
                                                            out[-2][1])-(out[-1][1]-out[-2][1])*(p[0]-out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(points)+half(points[::-1])


def path_of(circles, pitch, chunk):
    """The way of a track round (y, z, radius), in steps of about the pitch."""
    line = hull_of([(round(y+r*cos(tau*k/40), 5), round(z+r*sin(tau*k/40), 5)) for y, z,
                    r in circles for k in range(40)])
    line = [Vector(p) for p in line]
    long = [(b-a).length for a, b in zip(line, line[1:]+line[:1])]
    count = round(sum(long)/pitch/chunk)*chunk
    out, k, gone = [], 0, 0.
    for i in range(count):
        want = sum(long)*i/count
        while gone+long[k] < want:
            gone += long[k]
            k += 1
        out.append(line[k].lerp(line[(k+1) % len(line)], (want-gone)/long[k]))
    return out


def track(v, name, circles, x, wide, pitch=.19, show=lambda y, z: True, chunk=6, thick=.03, cut=None):
    """An endless belt with rubber pads. show: where the pads are worth their triangles; cut(i, y, z): links that
    are gone."""
    line = path_of(circles, pitch, chunk)
    count = len(line)
    ways = []
    for i in range(count):
        way = (line[(i+1) % count]-line[i-1]).normalized()
        ways.append(Vector((way.y, -way.x))) # Outward, for the way runs against the clock.
    kept = lambda i: not cut or not cut(i % count, *line[i % count])
    for start in range(0, count, chunk):
        verts, faces, top, low, sides = [], [], {}, {}, []
        for i in range(chunk+1):
            k = (start+i) % count
            for off in (0, thick):
                p = line[k]+ways[k]*off
                verts += [(x-wide/2, p.x, p.y), (x+wide/2, p.x, p.y)]
        for i in range(chunk):
            if not kept(start+i):
                continue
            a, b = i*4, i*4+4
            u, w = i*pitch, (i+1)*pitch
            top[len(faces)] = [(w, 0), (w, wide), (u, wide), (u, 0)]
            faces.append([b+2, b+3, a+3, a+2])
            low[len(faces)] = [(u, 0), (u, wide), (w, wide), (w, 0)]
            faces.append([a, a+1, b+1, b])
            for ring in ([a+1, a+3, b+3, b+1], [a, b, b+2, a+2]):
                sides.append({len(faces): [(0, 0), (0, thick), (pitch, thick), (pitch, 0)] if ring[1] == a+3 else
                              [(0, 0), (pitch, 0), (pitch, thick), (0, thick)]})
                faces.append(ring)
        if faces:
            whole = all(kept(start+i) for i in range(chunk))
            v.add(verts, faces, [top, low, *sides], 'track', .75, f'belt {name}' if whole else None, open_=True)
    for i in range(count):
        a, b = line[i], line[(i+1) % count]
        middle, way = (a+b)/2, (b-a).normalized()
        out = Vector((way.y, -way.x))
        if not kept(i) or not show(*middle):
            continue
        q = middle+out*(thick+.017)
        place = Matrix.Translation((x, q.x, q.y))@Matrix((X, (0, way.x, way.y),
                                                          (0, out.x, out.y))).transposed().to_4x4()
        v.box('pad', (0, 0, 0), (wide*.93, pitch*.74, .034), place=place, twin=f'pad {name}', hide=[-Z])


def road_wheel(v, finish, x, y, z, r, wide, s, n=16, dish=.07, rubber=True, twin='road'):
    """A pair of rubber-tyred discs, seen from outside."""
    place = Matrix.Translation((x, y, z))@Matrix.Rotation(0 if s > 0 else pi, 4, 'Z')
    h, t = wide/2, .045
    if rubber:
        lathe(v, 'wheel rubber', [(r-t, -h), (r, -h), (r, h), (r-t, h)], n=n, place=place, twin=twin+' tyre')
    else:
        lathe(v, finish, [(r-t-.02, -h), (r-t, -h), (r-t, h), (r-t-.012, h)], n=n, place=place, twin=twin+' rim')
    lathe(v, finish, [(r-t, h-.004), (r*.66, h-dish), (r*.36, h-dish), (r*.31, h+.03), (0, h+.03)], n=n, place=place,
          twin=twin)
    # Its back is seen from low in front, under the hull; the corners of this plain disc hide in the rim.
    lathe(v, finish, [(0, -h+.01), ((r-t)*1.04, -h+.01)], n=8, place=place, twin=twin+' back')


def sprocket(v, finish, x, y, z, r, wide, s, teeth=11, twin='sprocket'):
    place = Matrix.Translation((x, y, z))@Matrix.Rotation(0 if s > 0 else pi, 4, 'Z')
    h = wide/2
    lathe(v, finish, [(r*.9, h-.05), (r*.9, h), (r*.55, h), (r*.5, h-.05), (r*.36, h-.05), (r*.33, h+.03), (0, h+.03)],
          n=16 if teeth else 10, place=place, twin=twin)
    lathe(v, 'track', [(0, -h), (r*.9, -h), (r*.9, h-.05)], n=11, place=place, twin=twin+' drum')
    for k in range(teeth):
        a = tau*(k+.5)/teeth
        v.box('track', (h-.025, r*.96*cos(a), r*.96*sin(a)), (.045, .075, .14), twin='stock', hide=None,
              place=place@Matrix.Translation((h-.025, r*.96*cos(a), r*.96*sin(a)))@Matrix.Rotation(a, 4, 'X')
              @Matrix.Translation((-h+.025, -r*.96*cos(a), -r*.96*sin(a))))


# -- wheels -----------------------------------------------------------------------------------

def tyre(v, x, y, z, r, wide, s, rim, finish, n=22, hub='hub', lean=0., flat=False):
    """A cross-country tyre on its rim. flat: burnt, only wires on the rim."""
    place = Matrix.Translation((x, y, z))@Matrix.Rotation((0 if s > 0 else pi)+lean, 4, 'Z')
    h = wide/2
    if flat:
        lathe(v, 'burnt tyre', [(rim, -h*.7), (rim+.03, -h*.75), (rim+.05, 0), (rim+.03, h*.75), (rim, h*.7)], n=n-6,
              place=place, twin=f'wire {rim}')
    else:
        tread = [(r*.94, -h), (r, -h*.80), (r, h*.80), (r*.94, h)]
        lathe(v, 'tyre', tread, n=n, place=place, twin=f'tread {r}')
        wall = [(r*.94, h), (r*.80, h*1.06), (rim, h*.86)]
        lathe(v, 'tyre wall', wall, n=n, place=place, twin=f'wall {r}')
        lathe(v, 'tyre wall', [(rim*.6, -h*.86), (rim, -h*.86), (r*.94, -h)], n=n, place=place, twin=f'inner wall {r}')
    m = n-6
    if flat:
        line = [(rim*1.02, h*.6), (rim*1.02, h*.86), (rim*.92, h*.80), (rim*.80, h*.40), (rim*.40, h*.55), (0, h*.60)]
        lathe(v, finish, line, n=m, place=place, twin=f'{hub} burnt {rim}')
        lathe(v, finish, [(0, -h*.6), (rim, -h*.7), (rim, -h*.4)], n=m, place=place, twin=f'{hub} back {rim}')
        return
    lathe(v, finish, [(rim*1.02, h*.86), (rim*.97, h*.93), (rim*.90, h*.86), (rim*.84, h*.42), (rim*.52, h*.36),
                      (rim*.48, h*.62), (rim*.30, h*.72), (0, h*.72)],
          n=m, place=place, twin=f'{hub} {rim}')
    lathe(v, finish, [(0, -h*.83), (rim*.66, -h*.83)], n=8, place=place, twin=f'{hub} back {rim}')


def axle(v, y, z, half, finish='chassis'):
    """Beam axle with its gear housing."""
    v.rod(finish, [(-half, y, z), (half, y, z)], .06, 6)
    if v.burn:
        return
    lathe(v, finish, [(0, -.17), (.12, -.15), (.18, 0), (.12, .15), (0, .17)], (.05, y, z), X, 10, twin='gear housing')


# -- guns and sights --------------------------------------------------------------------------

def barrel(v, finish, a, way, line, bore=.06, n=14, twin=None):
    """A gun tube with an open muzzle. line: (radius, distance) from the turret on."""
    long = line[-1][1]
    pipe(v, finish, a, way, line+[(bore, long)], n, twin=twin)
    pipe(v, 'void', a, way, [(bore, long), (bore*.98, long-.35), (0, long-.35)], n, twin='bore')


def heavy_gun(v, place, finish='gunmetal', box='green steel'):
    """Machine gun of 12.7 mm on its pintle, the muzzle toward +y."""
    with v.moved(place):
        v.box(finish, (0, -.16, 0), (.07, .52, .12), .006, 1, twin='gun body')
        pipe(v, finish, (0, .10, .012), Y, [(.032, 0), (.032, .26), (.020, .27), (.016, 1.02), (.024, 1.04),
                                            (.024, 1.10), (0, 1.10)], 7, twin='gun barrel')
        v.box(finish, (0, -.45, 0), (.14, .05, .05), twin='stock')
        for s in SIDES:
            v.rod(finish, [(s*.06, -.47, .02), (s*.06, -.47, -.10)], .014, 4)
        v.box(box, (-.15, -.10, -.01), (.16, .30, .20), .01, 1, twin='ammunition box '+box)
        v.box(finish, (0, .02, -.12), (.05, .16, .12), twin='stock')
        v.rod(finish, [(0, .02, -.40), (0, .02, -.10)], .035, 6)


def light_gun(v, place, finish='gunmetal'):
    with v.moved(place):
        v.box(finish, (0, -.12, 0), (.055, .42, .10), .005, 1, twin='light gun body')
        v.box(finish, (0, -.42, -.02), (.04, .22, .09), twin='stock')
        pipe(v, finish, (0, .09, .012), Y, [(.018, 0), (.013, .05), (.013, .50), (.020, .51), (.020, .58), (0, .58)], 6,
             twin='light gun barrel')
        v.box('green steel', (-.12, -.12, -.04), (.13, .22, .15), twin='stock')
        v.rod(finish, [(0, 0, -.30), (0, 0, -.05)], .022, 5)


def hatch(v, finish, p, r, high=.05, n=14, twin='hatch'):
    """A round lid with its handle."""
    n = 10 if v.burn else n
    lathe(v, finish, [(r, -.01), (r, high*.6), (r*.88, high), (0, high)], p, Z, n, twin=f'{twin} {r}')
    if not v.burn:
        v.rod(finish, [Vector(p)+Vector(q) for q in ((-r*.4, 0, high), (-r*.4, 0, high+.05), (r*.1, 0, high+.05),
                                                     (r*.1, 0, high))], .010, 4)


def periscope(v, finish, place, wide=.22, high=.10, deep=.12):
    """A block with coated glass on its +y side."""
    if v.burn:
        return
    with v.moved(place):
        v.box(finish, (0, 0, high/2), (wide, deep, high), .008, 1, hide=[-Z], twin=f'periscope {finish}')
        v.box('prism', (0, deep/2+.002, high*.52), (wide*.80, .006, high*.58), hide=[-Y], twin='stock')


def cupola(v, finish, x, y, z, r=.42, high=.14, ports=7, open_=False):
    """A ring of sights round the hatch of the commander."""
    lathe(v, finish, [(r*1.12, 0), (r*1.04, high*.8), (r*.9, high), (r*.74, high)]+[(r*.74, 0)]*open_, (x, y, z), Z, 16,
          twin=f'cupola {finish}')
    for k in range(ports):
        a = tau*(k/ports)
        with v.moved(at(x, y, z+high*.15)@Matrix.Rotation(a, 4, 'Z')@at(0, r*1.03)):
            v.box('prism', (0, .012, high*.32), (r*.62, .05, high*.50), twin='stock')
    lid = turned_lid(x, y-r*.7, z+high) if open_ else at(x, y, z+high)
    with v.moved(lid):
        hatch(v, finish, (0, 0, 0), r*.74, twin='cupola lid')


def turned_lid(x, y, z, angle=-1.35, r=.32):
    """Frame of an open lid that stands on its hinge."""
    return at(x, y, z)@Matrix.Rotation(angle, 4, 'X')@at(0, r)


def smoke(v, finish, place, rows=2, columns=3, r=.036):
    """Launchers for smoke grenades: a fan of short tubes, muzzles toward +y. The fire takes them."""
    if v.burn:
        return
    with v.moved(place):
        v.box(finish, (0, -.05, 0), (columns*r*2.5, .03, rows*r*2.6), twin='stock')
        for i in range(columns):
            for j in range(rows):
                p = Vector(((i-(columns-1)/2)*r*2.35, -.04, (j-(rows-1)/2)*r*2.35))
                pipe(v, 'green steel', p, Vector(((i-(columns-1)/2)*.09, 1, .12)), [(r, 0), (r, .20), (0, .13)], 7,
                     twin='smoke tube')


def antenna(v, p, high=2.6, lean=(0, 0), finish='green steel'):
    p = Vector(p)
    pipe(v, finish, p, Z, [(.05, 0), (.05, .05), (.028, .08), (.028, .26), (.012, .30)], 6, twin='antenna foot '+finish)
    v.rod('gunmetal', [p+Z*.28, p+Z*high*.6+Vector((*lean, 0))*.35, p+Z*high+Vector((*lean, 0))], .0075, 3)


# -- fittings and stowage ---------------------------------------------------------------------

def lamp(v, p, way, r=.09, finish='tan', glass='lens', n=10):
    way = Vector(way).normalized()
    pipe(v, finish, Vector(p)-way*.09, way, [(0, 0), (r*.55, 0), (r*1.05, .05), (r*1.08, .10), (r*.92, .10)], n,
         twin=f'lamp {finish} {r}')
    pipe(v, glass, Vector(p)-way*.09, way, [(r*.92, .100), (0, .108)], n, twin=f'{glass} {r}')


def eye(v, finish, p, way=Y, r=.09, thick=.045):
    """A towing eye that stands on a plate."""
    with v.moved(Matrix.Translation(p)@Matrix.Rotation(0 if abs(Vector(way).y) > .5 else pi/2, 4, 'Z')):
        ring = [(r*cos(tau*k/7), r*sin(tau*k/7)) for k in range(7)]
        v.frame(finish, ring, [(a*.5, b*.5) for a, b in ring], -thick/2, thick/2, 'x', twin='towing eye '+finish)


def handle(v, finish, a, b, way, high=.06, r=.011):
    a, b, way = Vector(a), Vector(b), Vector(way).normalized()*high
    v.rod(finish, [a, a+way, b+way, b], r, 4)


def rack(v, finish, posts, levels, r=.013, foot=0.):
    """Rails of bar round a basket. posts: corners at the ground of it; levels: heights of the rails."""
    posts = [Vector(p) for p in posts]
    for z in levels:
        v.rod(finish, [p+Z*z for p in posts], r, 4)
    for p in posts:
        v.rod(finish, [p+Z*foot, p+Z*levels[-1]], r, 4)


def jerrycan(v, place, finish='green steel'):
    with v.moved(place):
        v.box(finish, (0, 0, .235), (.17, .34, .47), .03, 1, twin='jerrycan '+finish)
        v.rod(finish, [(0, -.10, .47), (0, -.10, .50), (0, .06, .50), (0, .06, .47)], .012, 4)


def pack(v, place, size, finish='bags'):
    """A rucksack or a bundle: a soft box, one of three shapes."""
    kind = v.dice.randrange(3)
    bend = crumple(.12, .5, kind+3)
    with v.moved(place@Matrix.Diagonal((*size, 1))):
        v.box(finish, (0, 0, .5), (1, 1, 1), .24, 2, warp=lambda p: bend(p), twin=f'pack {kind}')


def roll(v, a, b, r=.10, finish='bags', n=8):
    """A rolled tarpaulin with two straps."""
    a, b = Vector(a), Vector(b)
    way = (b-a)
    pipe(v, finish, a, way, [(0, 0), (r*.85, .01), (r, .06), (r, way.length-.06), (r*.85, way.length-.01),
                             (0, way.length)], n,
         twin=f'roll {round(way.length, 1)}')
    for t in (.25, .75):
        p = a.lerp(b, t)
        pipe(v, 'strap', p, way, [(r*1.0, -.02), (r*1.07, -.02), (r*1.07, .02), (r*1.0, .02)], n, twin='stock')


def cable(v, points, r=.014, finish='wire', n=5):
    v.rod(finish, points, r, n, bend=.12, steps=3)


def mirror(v, a, b, finish='chassis', wide=.18, high=.34):
    """From the door out to a mirror."""
    a, b = Vector(a), Vector(b)
    v.rod(finish, [a, b+Z*high*.4], .012, 4)
    v.rod(finish, [a-Z*.25, b-Z*high*.4], .012, 4)
    v.box(finish, b, (wide, .045, high), .012, 1, twin='mirror '+finish)
    v.box('mirror', b-Y*.0235, (wide*.84, .006, high*.88), hide=[Y], twin='stock')


def flap(v, x, y, z0, z1, wide, lean=.05):
    leaf(v, 'mud flap', [(x+wide/2, y, z1), (x-wide/2, y, z1), (x-wide/2, y-lean, z0), (x+wide/2, y-lean, z0)], .015,
         twin=f'flap {wide}')


def ground_burn(v, size=(2.6, 4.6), high=.05):
    """Ash and burnt rubber under a wreck."""
    v.heap('ash', (v.dice.uniform(-.2, .2), 0), *size, high, 2, 18, .5, .04, power=3.)


def scraps(v, finish, count, rx, ry, sizes=(.15, .6)):
    """Bent pieces of sheet round a wreck."""
    for _ in range(count):
        a = v.dice.uniform(0, tau)
        k = v.dice.uniform(.75, 1.15)
        w, h = v.dice.uniform(*sizes), v.dice.uniform(*sizes)*.7
        bend = crumple(.18, .4, v.dice.randrange(9))
        place = at(rx*k*cos(a), ry*k*sin(a), .06, v.dice.uniform(0, 6))@Matrix.Rotation(v.dice.uniform(-.3, .3), 4, 'X')
        v.skin(finish, [[bend(Vector((w*(i/2-.5), h*(j/2-.5), 0))) for i in range(3)] for j in range(3)], .012,
               place=place, twin='stock')


def side_view(v, finish, outline, half, narrow=lambda y, z: 1, cuts=(), **more):
    """A body given by its side view (y, z); narrow: how much of its half width it has at a place."""
    loft(v, finish, [[(s*half*narrow(y, z), y, z) for y, z in outline] for s in SIDES], cuts=cuts, **more)


def arch(y, z, r, start=160, end=20, n=5):
    """Corners of a wheel arch from behind to before, seen from the right side."""
    return [(y+r*cos(radians(start+(end-start)*i/(n-1))), z+r*sin(radians(start+(end-start)*i/(n-1))))
            for i in range(n)]


def window(v, corners, name='pane', frame='gunmetal', glass='glass', wide=.03):
    """A pane that lies on a wall, within a frame of rubber; corners from outside against the clock."""
    corners = [Vector(p) for p in corners]
    middle = sum(corners, Vector())/len(corners)
    out = (corners[1]-corners[0]).cross(corners[2]-corners[1]).normalized()*.004
    if v.burn: # Only a black hole is left; it stands off, for the sheet around it is bent.
        leaf(v, 'void', [p+(middle-p).normalized()*.03+out*8 for p in corners], .06)
        return
    leaf(v, frame, [p+out for p in corners], .02, twin=name and name+' frame')
    inner = [p+(middle-p).normalized()*wide*1.4+out*2 for p in corners]
    leaf(v, glass, inner, .006, twin=name)

"""The wells of the MiG-21bis: the walls of the supplied model in new paint, and what hangs on them."""
from math import cos, pi, sin, tau

import numpy as np
from mathutils import Matrix, Vector
from vehicles_shapes import X, Y, Z, facing, fillet, slab, turned

# Inner wall of the wheel well, (x, z): the round intake above, the side of fuel tank 3 below.
ARCH = [(.325, .24), (.325, .15), (.325, .10), (.321, .05), (.315, 0), (.307, -.05), (.294, -.10), (.280, -.15), (.262, -.195)]
TANK = ((.263, -.255), (.284, -.515))
AFT, FORE = .131, 1.041


def dark(p, picture):
    """Faces of the bays: the whole inner wall, and near it what the skin leaves black in patches of some size."""
    near, wall = set(), set()
    for i, f in enumerate(p.f):
        c = sum((p.v[k] for k in f), Vector())/len(f)
        if .2 < abs(c.x) < .34 and AFT-.005 < c.y < FORE+.005 and -.535 < c.z < .25:
            a, b, d = (p.v[k] for k in f[:3])
            if (b-a).cross(d-a).normalized().x*c.x > .1 or c.z > -.5 and c.y > AFT+.005 and c.y < FORE-.005:
                wall.add(i)
                continue
        main = .2 < abs(c.x) < 1.72 and -.45 < c.y < 1.1 and c.z < .28 and (abs(c.x) > .55 or AFT-.02 < c.y)
        nose = abs(c.x) < .35 and 4.2 < c.y < 5.96 and c.z < .05
        if (main or nose) and picture.at(p.uv[i]).mean() < .16:
            near.add(i)
    edges = {}
    for i in near:
        f = p.f[i]
        for a, b in zip(f, f[1:]+f[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(i)
    beside = {i: set() for i in near}
    for shared in edges.values():
        for i in shared:
            beside[i].update(shared)
    out, left = set(), set(near)
    while left:
        stack, group = [left.pop()], set()
        while stack:
            i = stack.pop()
            group.add(i)
            new = beside[i] & left
            left -= new
            stack += new
        area = 0.
        for i in group:
            a, b, c = (p.v[k] for k in p.f[i][:3])
            area += (b-a).cross(c-a).length/2
        if area > .01:
            out |= group
    return out | wall


def colour(c, n):
    if c.y > 3:
        return 'bay' if abs(c.x) < .36 else None
    if c.x < .36 and n.x > .15 and AFT < c.y < FORE:
        return 'duct' if c.z > -.222 else 'tank'
    return 'bay'


def walls(v, found, picture, take):
    v.node('Walls')
    for p in found:
        faces = {i for i in dark(p, picture) if p.v[p.f[i][0]].y > 3 or p.v[p.f[i][0]].x > 0}
        if faces:
            take(v, p, colour, Matrix(), set(range(len(p.f)))-faces, density=.55)


def along(y, off=0., part=ARCH):
    """A line down the intake at one frame, lifted off the wall."""
    return [Vector((x+off, y, z)) for x, z in part]


def furnish(v):
    v.node('Wells')
    wheel_well(v)
    wing_bay(v)
    nose_bay(v)
    v.node('Marks')
    marks(v)


def tank_place(y, z, off=.0):
    (x0, z0), (x1, z1) = TANK
    t = (z0-z)/(z0-z1)
    return turned((x0+(x1-x0)*t+off, y, z), -np.arctan2(x1-x0, z0-z1), 'Y')


def band(v, at, way, r, wide=.014, finish='zinc'):
    at, way = Vector(at), Vector(way).normalized()
    v.lathe(finish, [(r, -wide/2), (r+.0025, -wide/2), (r+.0025, wide/2), (r, wide/2)], at, way, 18)
    side = way.orthogonal().normalized()
    v.box(finish, (0, 0, 0), (.014, .010, wide*.8), .002, 1, place=facing(at+side*(r+.005), way))


def union(v, at, way, r=.011, finish='zinc'):
    """A pipe union: two nuts on a sleeve."""
    at, way = Vector(at), Vector(way).normalized()
    v.lathe(finish, [(r*.7, -.020), (r, -.018), (r, -.008), (r*.7, -.007), (r*.7, .007), (r, .008), (r, .018), (r*.7, .020)], at, way, 6)


def bottle(v, at, r, finish, way):
    """A pressure sphere with its neck and weld."""
    at, way = Vector(at), Vector(way).normalized()
    n = 14
    line = [(r*sin(pi*i/n), -r*cos(pi*i/n)) for i in range(n+1)]
    v.lathe(finish, line, at, way, 28)
    v.lathe(finish, [(r, -.003), (r+.002, -.002), (r+.002, .002), (r, .003)], at, way, 28)
    v.lathe('zinc', [(r*.28, r*.95), (r*.28, r*1.12), (r*.20, r*1.15), (r*.20, r*1.35), (0, r*1.36)], at, way, 12)


def wheel_well(v):
    # Hoops of the intake: close together aft, wider apart forward.
    frames = [.185+.0415*i for i in range(11)]+[.66, .735, .81, .885]
    for i, y in enumerate(frames):
        v.tube('duct', along(y, .0005), .0100 if i < 11 else .012, 8, caps=False, density=.8)
    for y in (.6425, .70, .77, .85):
        for x, z in ARCH[1:]:
            v.rivet((x+.0005, y, z), X+Z*.2, .0045, 'duct')
    # The joint between intake and tank, with its row of screws.
    v.box('duct', (.262, (AFT+FORE)/2, -.228), (.010, FORE-AFT-.01, .034), .003, 1, density=.8)
    for i in range(16):
        v.bolt((.267, .18+i*.055, -.228), X, .0048, 'zinc', washer=False)
    v.box('tank', (.287, (AFT+FORE)/2, -.524), (.040, FORE-AFT-.01, .012), .002, 1, density=.8) # Its foot, down to the sill.
    # Pressed covers of fuel tank 3, with their studs and bonding wires.
    for i, y in enumerate((.245, .395, .545, .695, .845)):
        ring = [(a, b) for a, b in fillet(slab(-.062, .062, -.088, .088), .050, 6)]
        hole = [(a*.80, b*.86) for a, b in ring]
        v.frame('tank', ring, hole, -.002, .0055, 'x', .003, 2, place=tank_place(y, -.385), density=1.)
        v.prism('tank', [(a*.74, b*.82) for a, b in ring], -.002, .0022, 'x', .001, 1, place=tank_place(y, -.385), density=1.)
        if i in (1, 2, 4):
            q = tank_place(y, -.335)@Vector((.002, .012, 0))
            v.lathe('zinc', [(.013, 0), (.013, .003), (.007, .004), (.007, .014), (0, .015)], q, X, 16)
            v.lathe('brass', [(.0045, .014), (.0045, .022), (0, .023)], q, X, 8)
    for y in (.17, .32, .47, .62, .77, .92):
        v.sheet('tank', [(-.004, -.11), (.006, -.10), (.006, .10), (-.004, .11)], .003, -.006, .006, 'y',
                place=tank_place(y, -.385)) if y in (.17, .92) else None
    for y, z in ((.90, -.35), (.215, -.36)):
        q = tank_place(y, z)@Vector((.006, 0, 0))
        v.box('tag', q+Vector((.004, 0, 0)), (.006, .016, .024), .002, 1)
        v.tube('silver hose', [q, q+Vector((.014, .004, -.05)), q+Vector((.020, -.008, -.11)), q+Vector((.006, -.02, -.165))], .0022, 6, bend=.03)
    # The yellow air duct at the front of the well: clamps and its rubber sleeve.
    for z in (-.115, -.145, -.235):
        band(v, (.305 if z > -.2 else .270, .958, z), Z, .0475, .015)
    for h, r in ((.10, .048),):
        v.tube('zinc', [(.330, .905, h), (.372, .935, h), (.385, .975, h)], .004, 8, bend=.02)
    # Pipes down the aft end, held in pairs.
    for y, r, off, finish in ((.228, .0095, .020, 'pipe'), (.206, .0065, .018, 'pipe'), (.172, .0070, .024, 'silver hose'), (.158, .0050, .046, 'zinc')):
        line = along(y, off+r)+[Vector((.292+off, y-.004, -.30)), Vector((.305+off, y-.012, -.41))]
        v.tube(finish, line, r, 10, bend=.03, density=1.)
        union(v, line[-1], Z, r*1.7)
        union(v, line[5], line[6]-line[5], r*1.6)
    for z in (1, 4, 7):
        x, h = ARCH[z]
        v.box('tag' if z == 4 else 'zinc', (x+.024, .212, h), (.012, .058, .012), .003, 1)
    # Valves, a pressure switch and cables in the corners that the wheel leaves free.
    v.box('aluminium', (.322, .705, -.196), (.050, .062, .038), .004, 2)
    v.box('aluminium', (.322, .760, -.196), (.026, .048, .026), .003, 1)
    for s in (-1, 1):
        v.bolt((.348, .705+s*.022, -.186), X, .004, 'zinc')
    union(v, (.322, .796, -.196), Y, .010, 'brass')
    v.tube('silver hose', [(.322, .80, -.196), (.325, .86, -.205), (.318, .905, -.26), (.300, .93, -.34), (.300, .965, -.42)], .006, 8, bend=.04)
    valve = Vector((.335, .178, -.400))
    v.lathe('aluminium', [(0, -.030), (.034, -.030), (.034, -.018), (.026, -.014), (.026, .016), (.036, .020), (.036, .030), (.014, .034), (.014, .052), (0, .054)], valve, X+Y*.3, 24)
    for i in range(6):
        a = tau*i/6
        v.bolt(valve+Vector((.030, cos(a)*.029, sin(a)*.029)), X+Y*.3, .0035, 'zinc', washer=False)
    v.tube('wrap', [valve+Vector((.01, .03, .02)), valve+Vector((.03, .07, .05)), valve+Vector((.045, .03, .13)), valve+Vector((.06, -.005, .24))], .010, 10, bend=.05)
    v.tube('hose', [valve+Vector((0, .02, -.02)), valve+Vector((.05, .05, -.05)), valve+Vector((.10, .02, .02)), valve+Vector((.13, -.01, .16)), valve+Vector((.13, -.02, .34))], .0065, 8, bend=.05)
    for x, z, r, finish in ((.400, -.05, .008, 'zinc'), (.425, -.05, .006, 'hose'), (.448, -.05, .008, 'zinc'), (.474, -.05, .005, 'hose'), (.500, -.05, .007, 'pipe')):
        v.tube(finish, [(x, .145, .20), (x, .143, .02), (x-.010, .143, -.12), (x-.022, .143, -.30), (x-.05, .150, -.40)], r, 8, bend=.05)
        union(v, (x-.005, .143, -.05+(x*37 % 1)*.1), Z, r*1.6)
    for z in (.11, -.20):
        v.box('zinc', (.445, .156, z), (.13, .004, .012), .001, 1)
    bottle(v, (.375, .190, .165), .036, 'red', Z*-1+Y*.3)
    v.lathe('aluminium', [(0, -.05), (.021, -.05), (.021, .05), (.014, .054), (.014, .070), (0, .071)], (.455, .185, .150), Z, 20)
    # Forward bulkhead: lines to the door ram and its lock.
    v.tube('zinc', [(.330, 1.022, .15), (.332, 1.022, -.10), (.318, 1.020, -.19)], .006, 8, bend=.03)
    v.tube('hose', [(.420, 1.026, .17), (.420, 1.026, -.08), (.440, 1.024, -.25), (.418, 1.022, -.36)], .007, 8, bend=.05)
    v.tube('silver hose', [(.445, 1.026, .17), (.446, 1.026, -.05), (.466, 1.024, -.22)], .005, 8, bend=.05)
    v.box('leg', (.470, 1.016, -.235), (.050, .022, .060), .006, 2)
    v.box('zinc', (.430, 1.030, .03), (.050, .004, .012), .001, 1)
    v.spot('grease', (.285, 1.005, -.185), .05, 1.)


def wing_bay(v):
    """Above and beside the folded leg."""
    def at(t, s, z): # t: in along the leg from its trunnion, s: forward across it.
        return Vector((1.552-.7071*t+.7071*s, -.345+.7071*t+.7071*s, z))
    # Cables and pipes along the roof, in clips.
    def roof(t):
        return -.014+.057*t
    for k, (s, r, finish) in enumerate(((-.150, .009, 'hose'), (-.129, .007, 'hose'), (-.112, .006, 'zinc'), (.136, .008, 'silver hose'), (.153, .006, 'hose'))):
        line = [at(t, s+.004*sin(3*t+k), roof(t)-r-.004) for t in (.20, .34, .48, .62, .76, .90, 1.04)]
        line = [line[0]-Z*.03+OUTWARD*.03]+line+[line[-1]-Z*.05-OUTWARD*.03]
        v.tube(finish, line, r, 8, bend=.06)
    for t in (.27, .55, .83, 1.0):
        v.box('zinc', at(t, -.130, roof(t)-.018), (.045, .020, .004), .001, 1, place=None)
        v.box('zinc', at(t, .145, roof(t)-.018), (.030, .020, .004), .001, 1, place=None)
    # Air bottles in a row aft of the leg.
    for t, r in ((.42, .050), (.56, .056), (.71, .060)):
        bottle(v, at(t, -.195, -.050), r, 'bottle', OUTWARD)
        v.tube('zinc', [at(t-r*1.3/1, -.195, -.050), at(t-r*1.5, -.165, -.02), at(t-r*1.4, -.135, .006)], .004, 8, bend=.02)
    v.lathe('aluminium', [(0, -.045), (.022, -.045), (.022, .045), (.012, .050), (.012, .064), (0, .065)], at(.25, -.17, -.05), OUTWARD, 20)
    v.box('leg', at(.90, -.17, -.045), (.07, .05, .05), .006, 2)
    union(v, at(.97, -.15, -.03), OUTWARD*-1, .012, 'brass')
    # Trunnion bearings in the wing.
    for s in (-1, 1):
        q = at(0, s*.214, -.068)
        v.lathe('leg', [(.040, -.020), (.066, -.020), (.066, .020), (.040, .020)], q, Vector((1, 1, 0)), 28)
        v.spot('grease', q, .08, 1.)


OUTWARD = Vector((.7071, -.7071, 0))


def nose_bay(v):
    for s in (-1, 1):
        # Lines along the side walls, and their clips.
        for k, (z, r, finish) in enumerate(((-.300, .007, 'zinc'), (-.322, .005, 'pipe'), (-.345, .008, 'hose'))):
            x = s*(.180-r)
            v.tube(finish, [(x, 4.28, z), (x, 4.62, z+.012), (x, 4.90, z), (x-s*.02, 5.06, z-.015), (x-s*.006, 5.24, z)], r, 8, bend=.08)
        for y in (4.38, 4.72, 5.12):
            v.box('zinc', (s*.172, y, -.322), (.012, .014, .066), .002, 1)
        v.sheet('bay', [(.190, -.44), (.176, -.43), (.176, -.41), (.190, -.40)], .003, 4.27, 5.60, 'y', place=Matrix.Diagonal((s, 1, 1, 1)))
    v.box('black', (.120, 4.335, -.315), (.070, .090, .060), .005, 2)
    v.box('leg', (-.115, 4.345, -.300), (.080, .100, .080), .006, 2)
    for k in range(3):
        v.tube('hose', [(-.09-.02*k, 4.395, -.30), (-.085-.02*k, 4.47, -.285), (-.060-.02*k, 4.60, -.262), (-.055-.02*k, 4.80, -.262)], .006, 8, bend=.05)
    bottle(v, (.105, 4.68, -.300), .040, 'bottle', Y)
    v.spot('grease', (0, 4.514, -.576), .10, 1.)


def marks(v):
    """Lettering. The port side gets the same plates turned, not mirrored: see models/import_fishbed.py."""
    place = tank_place(.60, -.278, .0075)
    right, up, out = (place.to_3x3()@d for d in (Y, Z, X))
    v.plate('tank3', place.translation, right, up, (.300, .034), .0009, density=2.2, finish='tank')
    place = tank_place(.245, -.385, .0025)
    v.plate('pressure', place.translation, right, up, (.092, .034), .0009, density=2.2, finish='tank')
    v.plate('data', (.266, .46, -.228), Y, Z, (.070, .030), .0012, density=2.2, finish='black')

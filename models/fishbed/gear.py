"""Landing gear of the MiG-21bis, lowered from the folded pieces of the supplied model and finished with
what those leave out: tyres, hoses, clamps, bolts, chrome and furnished wells.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/fishbed/gear.py -- <model.glb> step ...
Steps: mesh  <WORK>/gear.glb, everything that is painted anew, starboard side and nose
       bake  places, normals, corners and edges of the texture sheets
       look  paints them: gear and wells, each .webp, _normal.webp and _orm.webp in <WORK>
SCANS names the directory with the scans that models/hangar/vehicles_surface.py lists, WORK one for what
comes between. models/import_fishbed.py adds the port side and joins all to the airframe.

Every moving part is a node of its own whose origin is its hinge, in the pose of a parked aircraft.
"""
import os
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import source # noqa: E402
import paint # noqa: E402
import wells # noqa: E402
import vehicles_surface as surface # noqa: E402
from vehicles_shapes import X, Y, Z, Vehicle, arc, facing # noqa: E402

OUT = Vector((.5**.5, -.5**.5, 0)) # Out along the folded leg.
TRUNNION = Vector((1.552, -.345, -.068))
TRUNNION_AXIS = Vector((.5**.5, .5**.5, 0))
LEG = Matrix.Translation(TRUNNION)@Matrix.Rotation(-pi/2, 4, TRUNNION_AXIS)@Matrix.Translation(-TRUNNION)
HEEL_FOLDED = Vector((.629, .571, -.112)) # The pin that carries the axle.
HEEL = LEG@HEEL_FOLDED
CARRY = Matrix.Translation(HEEL-HEEL_FOLDED) # The wheel stays upright all the way.
WHEEL_FOLDED = Vector((.410, .600, -.088))
WHEEL = CARRY@WHEEL_FOLDED
RADIUS, HALF = .40, .10
RAM = Vector((.916, .425, -.085))
RAM_LUG_FOLDED = Vector((1.384, -.043, -.135))
RAM_LUG = LEG@RAM_LUG_FOLDED

DOOR = Vector((.290, .586, -.530))
DOOR_POSE = Matrix.Translation(DOOR)@Matrix.Rotation(radians(125), 4, 'Y')@Matrix.Translation(-DOOR)
DOOR_RAM = Vector((.285, 1.005, -.185))
DOOR_LUG_FOLDED = Vector((.340, 1.005, -.460))
DOOR_LUG = DOOR_POSE@DOOR_LUG_FOLDED

NOSE = Vector((0, 4.514, -.576))
NOSE_POSE = Matrix.Translation(NOSE)@Matrix.Rotation(radians(-114), 4, 'X')@Matrix.Translation(-NOSE)
NOSE_RADIUS, NOSE_HALF = .25, .088
NOSE_WHEEL_FOLDED = Vector((0, 5.4037, -.3783))
GROUND = WHEEL.z-RADIUS
NOSE_SLIDE = Matrix.Translation((0, 0, GROUND+NOSE_RADIUS-(NOSE_POSE@NOSE_WHEEL_FOLDED).z))
NOSE_WHEEL = NOSE_SLIDE@NOSE_POSE@NOSE_WHEEL_FOLDED
NOSE_RAM = Vector((0, 4.840, -.270))
NOSE_LUG_FOLDED = Vector((0, 4.398, -.598))
NOSE_LUG = NOSE_POSE@NOSE_LUG_FOLDED
NOSE_DOOR = Vector((.181, 5.064, -.595))
NOSE_DOOR_POSE = Matrix.Translation(NOSE_DOOR)@Matrix.Rotation(radians(-95), 4, 'Y')@Matrix.Translation(-NOSE_DOOR)

# Name: where its hinge lies, and the node that carries it.
NODES = {
    'StarboardGear': (TRUNNION, None), 'StarboardPiston': (HEEL, 'StarboardGear'),
    'StarboardUpperLink': (None, 'StarboardGear'), 'StarboardLowerLink': (None, 'StarboardPiston'),
    'StarboardCarrier': (HEEL, 'StarboardPiston'), 'StarboardWheel': (WHEEL, 'StarboardCarrier'),
    'StarboardRam': (RAM, None), 'StarboardRod': (RAM_LUG, 'StarboardGear'),
    'StarboardDoor': (DOOR, None), 'StarboardDoorRam': (DOOR_RAM, None), 'StarboardDoorRod': (DOOR_LUG, 'StarboardDoor'),
    'NoseGear': (NOSE, None), 'NosePiston': (NOSE_WHEEL, 'NoseGear'), 'NoseWheel': (NOSE_WHEEL, 'NosePiston'),
    'NoseRam': (NOSE_RAM, None), 'NoseRod': (NOSE_LUG, 'NoseGear'), 'NoseDoor': (NOSE_DOOR, None),
    'Walls': (Vector(), None), 'Wells': (Vector(), None), 'Marks': (Vector(), None),
}
LINK_TOP = LEG@Vector((.905, .300, -.132))
LINK_KNEE = LEG@Vector((.786, .419, -.132))
LINK_HEEL = LEG@Vector((.622, .583, -.132))
NODES['StarboardUpperLink'] = (LINK_TOP, 'StarboardGear')
NODES['StarboardLowerLink'] = (LINK_HEEL, 'StarboardPiston')


def aimed(pin, lug0, lug1, slide):
    """From folded to lowered: a ram turns about its pin, and its rod slides along."""
    a, b = lug0-pin, lug1-pin
    turn = Matrix.Translation(pin)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-pin)
    return Matrix.Translation(lug1-turn@lug0)@turn if slide else turn


def near(p, *at, reach=.004):
    return all(abs(p.low[i]-a) < reach for i, a in enumerate(at))


def classify(p):
    """Node and pose of one loose piece of the gear, or None for the walls of the well and port pieces."""
    zone, n = source.zone(p), p.count
    x0, y0, z0 = p.low
    if zone == 'Starboard':
        if n in (742, 84, 599) or n == 74 and x0 < .3:
            return 'Wells' if n == 74 else None
        if n in (80, 82, 256, 156, 150, 30) or n == 60 and x0 > .6 and p.high[0] < .65:
            return 'Wells'
        if n in (939, 79, 70, 112) or n == 60 and x0 < .53:
            return 'StarboardDoor'
        if n in (122, 98, 20):
            return 'StarboardDoorRod'
        if n == 320:
            return 'StarboardDoorRam'
        if n == 5216:
            return 'StarboardWheel'
        if n == 406:
            return 'StarboardRam'
        if n in (224, 38) or n == 124 and x0 > 1 or n in (60, 46) and x0 > 1:
            return 'StarboardRod'
        if n == 488:
            return 'StarboardUpperLink'
        if n == 528 and x0 < .7:
            return 'StarboardLowerLink'
        if n in (178, 110, 252, 132, 612) or p.high[0] < .68 and n in (64, 46, 16):
            return 'StarboardCarrier'
        if n in (490, 242, 152, 192, 200, 264, 144, 24) or n == 124 or n == 16 and p.high[0] < .84:
            return 'StarboardPiston'
        if n == 64 and near(p, .782):
            return 'StarboardLowerLink'
        return 'StarboardGear'
    if zone == 'Nose':
        if n in (144, 24):
            return None # A probe on the skin.
        if n in (1792, 258, 238) or n == 16 and p.name.startswith('Object_36'):
            return 'NoseWheel'
        if n in (353, 276, 48, 344):
            return 'NoseDoor' if x0 > -.01 else None
        if n == 824:
            return 'NoseRam'
        if n == 106:
            return 'NoseRod'
        if n in (4633, 248, 252, 192, 37) or n in (256, 64) and p.name.startswith('Object_42'):
            return 'NoseGear'
        if n in (312, 640, 1868, 128, 50) or n == 16 and p.name.startswith('Object_52'):
            return 'NosePiston'
        return 'Wells'
    return None


POSES = {
    'StarboardGear': LEG, 'StarboardPiston': LEG, 'StarboardUpperLink': LEG, 'StarboardLowerLink': LEG,
    'StarboardCarrier': CARRY, 'StarboardWheel': CARRY,
    'StarboardRam': aimed(RAM, RAM_LUG_FOLDED, RAM_LUG, False), 'StarboardRod': aimed(RAM, RAM_LUG_FOLDED, RAM_LUG, True),
    'StarboardDoor': DOOR_POSE, 'StarboardDoorRam': aimed(DOOR_RAM, DOOR_LUG_FOLDED, DOOR_LUG, False),
    'StarboardDoorRod': aimed(DOOR_RAM, DOOR_LUG_FOLDED, DOOR_LUG, True),
    'NoseGear': NOSE_POSE, 'NosePiston': NOSE_SLIDE@NOSE_POSE, 'NoseWheel': NOSE_SLIDE@NOSE_POSE,
    'NoseRam': aimed(NOSE_RAM, NOSE_LUG_FOLDED, NOSE_LUG, False), 'NoseRod': aimed(NOSE_RAM, NOSE_LUG_FOLDED, NOSE_LUG, True),
    'NoseDoor': NOSE_DOOR_POSE, 'Wells': Matrix(),
}
SKINNED = (939, 312, 124, 353) # Their outer sides wear the paint of the airframe.


def outer(p, picture):
    """The faces of a closed door that look out of the airframe. They carry the picture of the skin."""
    if p.count not in SKINNED or p.count == 312 and source.zone(p) == 'Nose' or p.count == 124 and p.low[0] > 1:
        return set()
    found = set()
    for i, f in enumerate(p.f):
        a, b, c = (p.v[k] for k in f[:3])
        normal = (b-a).cross(c-a).normalized()
        # Down in the wing; away from the middle of the fuselage.
        out = Vector((a.x, 0, a.z+.05)).normalized() if p.count in (939, 353) else -Z
        if normal.dot(out) > .35:
            found.add(i)
    return found


def take(v, p, finish, pose, skip=(), **more):
    """A piece with a new finish. finish: one, or a function of the middle and direction of a face."""
    groups = {}
    for i, f in enumerate(p.f):
        if i in skip:
            continue
        if callable(finish):
            a, b, c = (p.v[k] for k in f[:3])
            key = finish(pose@(sum((p.v[k] for k in f), Vector())/len(f)), (pose.to_3x3()@(b-a).cross(c-a)).normalized())
        else:
            key = finish
        if key:
            groups.setdefault(key, []).append(f)
    for key, faces in sorted(groups.items()):
        bm = bmesh.new()
        used = sorted({k for f in faces for k in f})
        verts = {k: bm.verts.new(p.v[k]) for k in used}
        for f in faces:
            if bm.faces.get([verts[k] for k in f]) is None:
                bm.faces.new([verts[k] for k in f])
        v.solid(bm, key, place=pose, **more)


def finish_of(node, p):
    n, x0 = p.count, p.low[0]
    if node == 'StarboardPiston' and n == 490:
        return lambda c, d: 'leg' if c.z < -1.262 else 'chrome'
    if node in ('StarboardRod', 'StarboardDoorRod', 'NoseRod'):
        return 'chrome' if n in (224, 122, 106) else 'steel'
    if node == 'StarboardDoorRam':
        return 'green grey'
    if node == 'StarboardCarrier':
        return {612: 'hose', 110: 'cast steel', 178: 'leg', 132: 'zinc', 252: 'leg'}.get(n, 'zinc')
    if node == 'NosePiston' and n == 312:
        return 'chrome'
    if node == 'NosePiston' and n in (128, 50):
        return 'cast steel'
    if n in (16, 64, 24, 37, 72) and node != 'Wells':
        return 'zinc'
    if node.endswith('Door'):
        return 'duct' if n in (939, 353) else 'leg'
    if node == 'Wells':
        if n == 256:
            return lambda c, d: 'rubber' if c.z < -.12 else 'pipe'
        return {156: 'pipe', 74: 'steel', 30: 'zinc', 46: 'bay', 34: 'zinc', 286: 'steel', 64: 'zinc'}.get(n, 'bay')
    return 'leg'


def rubber(p, rim):
    """The faces of a wheel that reach beyond its rim. Its tyre is made anew."""
    y, z = ((p.low[k]+p.high[k])/2 for k in (1, 2))
    return {i for i, f in enumerate(p.f) if max((p.v[k].y-y)**2+(p.v[k].z-z)**2 for k in f) > rim**2}


def tyre(v, at, radius, half, rim, finish, grooves, n=72):
    """Crown, shoulders and side walls down to the bead, turned in one."""
    middle = rim+(radius-rim)*.47
    high, line = radius-middle, []
    for i in range(61):
        a = radians(-52+284*i/60)
        c, s = cos(a), sin(a)
        x = half*(abs(c)**.86)*(1 if c > 0 else -1)
        r = middle+high*(abs(s)**.86)*(1 if s > 0 else -1)
        line.append((r, -x))
    deep, wide = .0045, .0028
    cut = []
    for g in sorted(grooves):
        cut += [(g-wide*1.35, 0), (g-wide*.8, deep), (g+wide*.8, deep), (g+wide*1.35, 0)]
    def crown(x):
        above = [(r, h) for r, h in line if r > middle]
        for (r0, h0), (r1, h1) in zip(above, above[1:]):
            if h0 <= x <= h1:
                return r0+(r1-r0)*(x-h0)/max(h1-h0, 1e-9)
        return radius
    flat = [q for q in line if not (q[0] > middle and any(abs(q[1]-g) < wide*1.7 for g in grooves))]
    line = sorted([(r, h, 0) for r, h in flat if r > middle]+[(crown(x)-d, x, 1) for x, d in cut], key=lambda q: q[1])
    start = [q for q in flat if q[0] <= middle and q[1] < 0]
    end = [q for q in flat if q[0] <= middle and q[1] >= 0]
    line = [(rim-.012, -half*.66)]+start+[(r, h) for r, h, _ in line]+end+[(rim-.012, half*.66)]
    v.lathe(finish, line, at, X, n)


def wheels(v, main, nose):
    v.node('StarboardWheel')
    size = Matrix.Diagonal((HALF*2/.269, 1.04, 1.04, 1))
    pose = CARRY@Matrix.Translation(WHEEL_FOLDED)@size@Matrix.Translation(-Vector((.4095, .600, -.088)))
    take(v, main, 'hub', pose, rubber(main, .2365))
    tyre(v, WHEEL, RADIUS, HALF, .238, 'tyre', (-.052, -.026, 0, .026, .052))
    for i in range(8): # Nuts that hold the halves of the rim together, and the cap of the axle.
        a = tau*(i+.5)/8
        v.bolt(WHEEL+Vector((-HALF*.70, cos(a)*.185, sin(a)*.185)), -X, .0075, 'zinc')
    v.lathe('hub', [(.050, 0), (.050, .010), (.042, .016), (0, .018)], WHEEL-X*(HALF*.80), -X, 32)
    for i in range(6):
        a = tau*i/6
        v.bolt(WHEEL+Vector((-HALF*.80-.012, cos(a)*.040, sin(a)*.040)), -X, .0045, 'zinc', washer=False)
    v.tube('zinc', [WHEEL+Vector((-HALF*.60, .150, .128)), WHEEL+Vector((-HALF*.92, .155, .132))], .0045, 8)
    v.node('NoseWheel')
    take(v, nose, 'hub', POSES['NoseWheel'], rubber(nose, .1505))
    tyre(v, NOSE_WHEEL, NOSE_RADIUS, NOSE_HALF, .144, 'nose tyre', (-.036, -.012, .012, .036), 64)


def clamp(v, at, way, r, wide=.014, finish='zinc'):
    """A band round a tube with its screw."""
    at, way = Vector(at), Vector(way).normalized()
    v.lathe(finish, [(r, -wide/2), (r+.0025, -wide/2), (r+.0025, wide/2), (r, wide/2)], at, way, 20)
    side = way.orthogonal().normalized()
    v.box(finish, (0, 0, 0), (.016, .012, wide*.8), .002, 1, place=facing(at+side*(r+.006), way))


def main_leg(v):
    """Hoses, collars and fittings. a: out towards the door, b: along the trunnion, h: height."""
    axis = TRUNNION+OUT*.016
    def at(a, b, h):
        q = axis+OUT*a+TRUNNION_AXIS*b
        return Vector((q.x, q.y, h))
    v.node('StarboardGear')
    for h, r, t in ((-1.078, .081, .020), (-.985, .0785, .010), (-.56, .0785, .012), (-.30, .0785, .012)):
        v.lathe('leg', [(r-.010, -t/2), (r+.002, -t/2), (r+.003, 0), (r+.002, t/2), (r-.010, t/2)], at(0, 0, h), Z, 40)
    for k, (b, r) in enumerate(((-.072, .0075), (-.090, .0075), (-.058, .005))):
        a = -.045-.012*k
        v.tube('hose', [at(a+.06, b*.6, -.02), at(a, b-.012, -.10), at(a, b, -.24), at(a, b, -.70), at(a-.004, b, -.99), at(a-.030, b-.020, -1.14),
                        at(a-.058, b-.010, -1.25)], r, 10, bend=.06)
    for h in (-.20, -.42, -.68, -.95):
        v.sheet('zinc', [(-.108, -.066), (-.100, -.030), (-.040, -.022)], .002, -.008, .008, 'z',
                place=Matrix.Translation(at(0, 0, h))@Matrix((OUT, TRUNNION_AXIS, Z)).transposed().to_4x4()@Matrix.Rotation(pi/2, 4, 'Z')@Matrix.Translation((.02, 0, 0)))
        v.bolt(at(-.074, -.040, h), TRUNNION_AXIS*-1-OUT*.5, .005, 'zinc')
    # Filling valve and its cap, a tie-down ring, and the plates of the trunnion.
    v.lathe('leg', [(.016, 0), (.016, .016), (.011, .018), (.011, .034), (0, .036)], at(-.055, .052, -.36), -OUT+TRUNNION_AXIS, 16)
    v.lathe('red', [(.0085, .034), (.0085, .050), (0, .052)], at(-.055, .052, -.36), -OUT+TRUNNION_AXIS, 12)
    for s in (-1, 1):
        for i in range(6):
            a = tau*i/6
            q = TRUNNION+TRUNNION_AXIS*s*.198+OUT*cos(a)*.030+Z*sin(a)*.030
            v.bolt(q, TRUNNION_AXIS*s, .005, 'zinc', washer=False)
    for h in (-.24, -.60):
        v.bolt(at(.078, 0, h), OUT, .008, 'zinc')
    v.spot('grease', at(0, 0, -1.09), .07, 1.)
    v.spot('grease', TRUNNION+TRUNNION_AXIS*.16, .07, .8)
    v.spot('grease', TRUNNION-TRUNNION_AXIS*.16, .07, .8)
    v.node('StarboardPiston')
    v.lathe('chrome', [(0, 0), (.060, 0), (.060, .36), (0, .36)], at(0, 0, -1.10), Z, 40)
    v.spot('grease', HEEL, .07, .9)
    for k in (LINK_HEEL, LINK_KNEE):
        v.node('StarboardLowerLink')
        v.spot('grease', k, .035, 1.)
        for s in (-1, 1):
            v.bolt(k+TRUNNION_AXIS*s*(.052 if k is LINK_HEEL else .034), TRUNNION_AXIS*s, .009, 'zinc')
    v.node('StarboardUpperLink')
    for s in (-1, 1):
        v.bolt(LINK_TOP+TRUNNION_AXIS*s*.052, TRUNNION_AXIS*s, .009, 'zinc')
    v.node('StarboardCarrier')
    v.spot('grease', HEEL, .06, 1.)
    # The brake lines run over a loop into the drum.
    for k in range(2):
        q = WHEEL+Vector((HALF*.86, -.085-.022*k, .060-.02*k))
        v.tube('hose', [HEEL+Vector((-.02, -.075-.012*k, .10)), HEEL+Vector((-.045, -.100-.014*k, .045)), q+Vector((.055, 0, .004)), q], .007, 10, bend=.03)
        v.lathe('zinc', [(.011, 0), (.011, .016), (.008, .020), (.008, .030)], q-X*.004, X, 12)


def nose_leg(v):
    v.node('NoseGear')
    def at(x, y, z):
        return NOSE_POSE@Vector((x, y, z))
    foot = Vector((0, NOSE.y, 0))
    for s, r in ((-1, .006), (1, .0075)):
        v.tube('hose', [Vector((s*.040, 4.560, -.50)), Vector((s*.066, 4.590, -.62)), Vector((s*.070, 4.592, -.86)), Vector((s*.074, 4.575, -1.02)),
                        Vector((s*.100, 4.520, -1.13)), NOSE_WHEEL+Vector((s*.127, .100, .27))], r, 10, bend=.06)
        for h in (-.68, -.84):
            clamp(v, (s*.070, 4.592, h), Z, r, .010)
    v.spot('grease', NOSE, .06, 1.)
    v.node('NosePiston')
    axle = NOSE_WHEEL
    for s in (-1, 1):
        v.lathe('leg', [(.030, 0), (.030, .010), (.020, .014), (0, .016)], axle+X*s*.118, X*s, 20)
        v.bolt(axle+X*s*.131, X*s, .012, 'zinc')
    for s, r in ((-1, .006), (1, .0075)):
        q = axle+Vector((s*.127, .100, .27))
        wells.union(v, q, Z, r*1.8)
        v.tube('hose', [q, axle+Vector((s*.138, .060, .15)), axle+Vector((s*.140, .022, .062))], r, 10, bend=.05)
    v.spot('grease', axle, .05, .7)
    return foot


def doors(v):
    """Edges, stiffeners and hinges inside the doors."""
    v.node('StarboardDoor')
    for s in (-1, 1):
        v.spot('wear', DOOR+Y*s*.40, .10, .8)
    v.node('NoseDoor')
    for y in (4.61, 5.45):
        v.spot('grease', (NOSE_DOOR.x, y, NOSE_DOOR.z), .04, .8)


def settle(v):
    """All shapes are built in place; from here on each node counts from its hinge."""
    for name in v.order[1:]:
        node = v.nodes[name]
        at, parent = NODES[name]
        node['v'] = [p-at for p in node['v']]
        node['parent'] = parent
        node['at'] = at-(NODES[parent][0] if parent else Vector())
    for i, (name, kind, at, size, strength) in enumerate(v.spots):
        v.spots[i] = (name, kind, at-NODES[name][0], size, strength)
    for a in v.art:
        a['at'] = a['at']-NODES[a['node']][0]


def build(path):
    """Two kits, one for the gear and one for the wells, so that each fills a sheet of its own."""
    meshes = source.load(path)
    picture = source.Picture(next(o for o in meshes if source.skin(o)).data.materials[0])
    gear, bay = Vehicle(list(paint.FINISHES)), Vehicle(list(paint.FINISHES))
    for name in NODES:
        (bay if name in ('Walls', 'Wells', 'Marks') else gear).node(name)
    round_ = {}
    for o in [o for o in meshes if source.skin(o)]:
        found = source.pieces(o)
        wells.walls(bay, [p for p in found if not source.zone(p)], picture, take)
        for p in found:
            node = classify(p)
            if not node:
                continue
            if p.count in (5216, 1792):
                round_[p.count] = p
                continue
            kit = bay if node == 'Wells' else gear
            kit.node(node)
            take(kit, p, finish_of(node, p), POSES[node], outer(p, picture), density=.6 if node == 'Wells' else 1.)
    wheels(gear, round_[5216], round_[1792])
    main_leg(gear)
    nose_leg(gear)
    doors(gear)
    wells.furnish(bay)
    for o in meshes:
        bpy.data.objects.remove(o)
    settle(gear)
    settle(bay)
    return gear, bay


def main():
    path, *steps = sys.argv[sys.argv.index('--')+1:]
    work = Path(os.environ['WORK'])
    paint.use(surface, RADIUS, NOSE_RADIUS)
    kits = dict(zip(('gear', 'wells'), build(path))) if {'mesh', 'bake'} & set(steps) else {}
    only = os.environ.get('ONLY', 'gear wells').split()
    for name in only:
        if kits:
            for o in list(bpy.context.scene.objects):
                bpy.data.objects.remove(o)
            surface.assemble(kits[name], [], name, work, work, export='mesh' in steps)
            if 'bake' in steps:
                surface.bake(name, work, reach=(.03, .45), edges=(.0045, .0022))
        if 'look' in steps:
            surface.look(name, work, work, Path(os.environ['SCANS']), paint.pictures())


if __name__ == '__main__':
    main()

# Blender payload: the Golden Gate Bridge, midspan at the origin.
# X runs across the deck and Y along it, positive towards San Francisco.
# flight/obstacles.gd repeats the deck, tower, pier and arch dimensions.
orange = paint("SF international orange", "c8452b", .12)
bright = paint("SF international orange lit", "d8543a", .12)
deep = paint("SF international orange recess", "9c3423", .12)
road = paint("SF bridge roadway", "57575a")
walk = paint("SF bridge walk", "8f8b84")
mark = paint("SF bridge marking", "efe9d2")
yellow = paint("SF bridge median", "d9a520")
cast = paint("SF bridge concrete", "b0a899")
lamp_ = glow("ffc777", 5., "e9dcc0")
TOWER, PYLON, NORTH, SOUTH = 640, 984, -1400, 1700
STRUTS = (25, 51, 116, 156, 189, 219)
# Height, half breadth and half depth of each leg, stepping back upwards.
LEGS = ((9, 5.5, 8.), (74, 4.9, 7.2), (121, 4.4, 6.4), (161, 3.9, 5.7), (194, 3.4, 5.), (223, 3.4, 5.))


def sag(y):
    d = abs(y)
    if d <= TOWER:
        return 82+140*(d/TOWER)**2
    t = (PYLON-d)/(PYLON-TOWER)
    return 74+148*(.34*t+.66*t*t)


def fluted(x, y, w, d, z):
    """A cruciform plan: the art-deco legs step in at every corner."""
    a, b = w*.62, d*.66
    m, n = w*.82, d*.84
    out = []
    for sx, sy, order in ((1, -1, 0), (1, 1, 1), (-1, 1, 0), (-1, -1, 1)):
        corner = [(a, d), (a, n), (m, n), (m, b), (w, b)]
        if order:
            corner = corner[::-1]
        out.extend([(x+sx*u, y+sy*v, z) for u, v in corner])
    return out


def deck():
    mid, length = (NORTH+SOUTH)/2, SOUTH-NORTH
    box(road, 0, mid, 72.6, 21.4, length, .8)
    box(deep, 0, mid, 71.8, 27, length, .8)
    box(yellow, 0, mid, 73.35, .5, length, .7)
    for s in sides:
        box(walk, s*12.2, mid, 73, 3.2, length, .5)
        box(orange, s*10.6, mid, 73.6, .16, length, .5)
        box(orange, s*10.6, mid, 74.1, .12, length, .1)
        box(orange, s*13.9, mid, 74.55, .16, length, .16)
        box(orange, s*13.9, mid, 73.7, .1, length, .1)
        for y in range(NORTH, SOUTH, 6):
            box(orange, s*13.9, y, 73.9, .14, .14, 1.3)
        for x in (3.6, 7.1):
            for y in range(NORTH, SOUTH, 14):
                box(mark, s*x, y, 73.03, .16, 4.4, .05)
    # Stiffening truss with verticals, a Warren web and floor beams.
    for s in sides:
        x = s*13.6
        for z, h in ((64.1, 1.), (71.2, 1.2)):
            box(orange, x, mid, z, .95, length, h)
        for k, y in enumerate(range(NORTH, SOUTH, 15)):
            box(orange, x, y, 67.6, .5, .5, 6.4)
            up = k % 2 == 0
            beam(orange, (x, y, 64.4 if up else 70.8), (x, y+15, 70.8 if up else 64.4), .55, .55)
    for k, y in enumerate(range(NORTH, SOUTH, 15)):
        box(deep, 0, y, 70, 27, .5, 2.6)
        if k % 2 == 0:
            beam(deep, (-13.4, y, 64.2), (13.4, y+15, 64.2), .4, .4)
            beam(deep, (13.4, y, 64.2), (-13.4, y+15, 64.2), .4, .4)
        box(deep, 0, y, 64.2, 27, .45, .6)
    # Art-deco lamp standards.
    for y in range(NORTH+22, SOUTH, 45):
        for s in sides:
            box(orange, s*11, y, 77.6, .26, .26, 9)
            box(orange, s*11, y, 74.4, .5, .5, 1.6)
            beam(orange, (s*11, y, 82), (s*9.2, y, 82.4), .16, .16)
            box(lamp_, s*9.1, y, 82.15, .8, .5, .5)


def cables():
    for s in sides:
        x = s*13.7
        ys = [(-PYLON)+16*k for k in range(int(2*PYLON/16)+1)]
        for a, b in zip(ys, ys[1:]):
            tube(bright, (x, a, sag(a)), (x, b, sag(b)), .62, .62, 8)
        for y in ys:
            z = sag(y)
            if z < 76 or abs(abs(y)-TOWER) < 9:
                continue
            box(deep, x, y, z, 1.5, 1.3, 1.5)
            for d in (-.45, .45):
                beam(orange, (x, y+d, 71), (x, y+d, z), .17, .17)
        tube(bright, (x, -TOWER, sag(TOWER)), (x, -TOWER+.1, sag(TOWER)), .62, .62, 8)


def tower(t):
    y = TOWER*t
    # Concrete pier with its oval fender, or the ledge off Lime Point.
    if t > 0:
        n = 36
        for z0, z1, w, d in ((-12, 5, 46, 26),):
            outer = [(w*(abs(cos(tau*i/n))**.8)*(1 if cos(tau*i/n) > 0 else -1), y+d*(abs(sin(tau*i/n))**.8)*(1 if sin(tau*i/n) > 0 else -1)) for i in range(n)]
            inner = [(p*.9, y+(q-y)*.84) for p, q in outer]
            for i in range(n):
                j = (i+1) % n
                loft(cast, [[(*outer[i], z), (*outer[j], z), (*inner[j], z), (*inner[i], z)] for z in (z0, z1)])
    loft(cast, [rect(-28, 28, y-14, y+14, -12), rect(-27, 27, y-13, y+13, 8)])
    loft(cast, [rect(-24, 24, y-11, y+11, 8), rect(-23, 23, y-10.4, y+10.4, 11.4)])
    for s in sides:
        x = s*16
        for (z0, w0, d0), (z1, _, _) in zip(LEGS, LEGS[1:]):
            loft(orange, [fluted(x, y, w0, d0, z) for z in (z0, z1)])
            # Vertical ribs on the faces and a stepped collar at each setback.
            for sy in sides:
                for dx in (-.34, 0, .34):
                    box(bright, x+dx*w0, y+sy*d0, (z0+z1)/2, .5, .5, z1-z0-2)
            for sx in sides:
                for dy in (-.4, 0, .4):
                    box(bright, x+sx*w0, y+dy*d0, (z0+z1)/2, .5, .5, z1-z0-2)
            loft(bright, [fluted(x, y, w0+.35, d0+.35, z) for z in (z1-2.2, z1-.6)])
        loft(bright, [fluted(x, y, 3.8, 5.4, z) for z in (222, 224.4)])
        loft(orange, [rect(x-2.6, x+2.6, y-4.6, y+4.6, 224.4), rect(x-1.8, x+1.8, y-3.6, y+3.6, 226.6)])
        tube(beacon, (x, y, 226.6), (x, y, 228.4), .8, .6, 8)
    # Struts: fluted art-deco portals above the road, crossed braces below.
    for z in STRUTS[2:]:
        w = 13.2
        box(orange, 0, y, z, 2*w, 7.4, 9)
        for dz in (-4.6, 4.6):
            box(bright, 0, y, z+dz, 2*w, 8.2, .9)
        for k in range(-8, 9):
            for sy in sides:
                box(bright, k*1.45, y+sy*3.8, z, .5, .5, 8.4)
        for s in sides:
            for i, (reach, drop) in enumerate(((4.6, 1.6), (3.1, 3.4), (1.6, 5.6))):
                box(orange, s*(12.6-reach/2), y, z-4.6-drop/2, reach, 6.6-i*.5, drop)
    for z in STRUTS[:2]:
        box(orange, 0, y, z, 24, 6, 3)
    for z0, z1 in ((11, 24), (26, 50), (52, 63)):
        for sy in sides:
            beam(orange, (-10.6, y+sy*3, z0), (10.6, y+sy*3, z1), 1., 1.4)
            beam(orange, (10.6, y+sy*3, z0), (-10.6, y+sy*3, z1), 1., 1.4)


def pylons():
    for t, ys in ((-1, (984, 1120, 1260)), (1, (984, 1116))):
        for y in ys:
            for s in sides:
                x = s*14.6
                loft(cast, [rect(x-5, x+5, t*y-8, t*y+8, -4), rect(x-4.2, x+4.2, t*y-7, t*y+7, 62)])
                loft(cast, [rect(x-3.4, x+3.4, t*y-6, t*y+6, z) for z in (62, 77)])
                for dx in (-1.6, 0, 1.6):
                    for sy in sides:
                        box(paint("SF bridge concrete lit", "beb7a8"), x+dx, t*y+sy*7.3, 34, .7, .7, 58)
                box(cast, x, t*y, 78, 6, 11, 2)
            box(cast, 0, t*y, 58, 24, 11, 7)
    # The steel arch over Fort Point.
    y0, y1 = 993, 1107
    n = 10
    for s in sides:
        x = s*11.6
        last = None
        for k in range(n+1):
            u = 2*k/n-1
            y = (y0+y1)/2+u*(y1-y0)/2
            low, high = 14+38*(1-u*u), 14+44*(1-u*u)+7*u*u
            p, q = Vector((x, y, low)), Vector((x, y, high))
            beam(orange, p, q, .7, .7)
            beam(orange, q, (x, y, 63.6), .6, .6)
            if last:
                beam(orange, last[0], p, 1.1, 1.3)
                beam(orange, last[1], q, 1.1, 1.3)
                beam(orange, last[0] if k % 2 else last[1], q if k % 2 else p, .6, .6)
            if s > 0:
                beam(deep, p, (-x, y, low), .5, .5)
                beam(deep, q, (-x, y, high), .5, .5)
            last = (p, q)
    # Steel trestles where the approaches climb the bluffs.
    for y in (-1325, 1180, 1244, 1308, 1372, 1436, 1500, 1564, 1628):
        for s in sides:
            beam(orange, (s*14, y, 20), (s*11.6, y, 63.6), 1.3, 1.3)
        for z in (34, 48):
            beam(orange, (-13, y, z), (13, y, z), .8, .8)
        beam(orange, (-13, y, 34), (12.4, y, 48), .5, .5)
        beam(orange, (13, y, 34), (-12.4, y, 48), .5, .5)
        beam(orange, (-12.4, y, 48), (11.6, y, 63), .5, .5)
        beam(orange, (12.4, y, 48), (-11.6, y, 63), .5, .5)


deck()
cables()
for side in sides:
    tower(side)
pylons()
mesh("gate")
for obj in objects:
    print("bounds", [round(v, 1) for v in (*obj.bound_box[0], *obj.bound_box[6])])
bpy.ops.export_scene.gltf(filepath="models/gate.glb", use_selection=True, export_extras=True, export_animations=False)
print("gate kit:", sum(len(o.data.vertices) for o in objects), "vertices")

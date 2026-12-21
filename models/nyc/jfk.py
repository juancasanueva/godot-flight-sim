"""Append to the NYC Blender primitives as described in JFK.md.

Plan adapted from © OpenStreetMap contributors (ODbL).
"""
import json
from contextlib import contextmanager
from math import atan2

pearl = paint("Pearl membrane", "eeeae0", .14)
white = paint("Porcelain ribs", "fbfbf3")
steel = paint("Satin metal", "a6b0bd", .28)
base = paint("Cast concrete", "b1aa9d")
graphite = paint("Roof felt", "4b555f")
teal = paint("Sea glass", "467986", .25)
navy = paint("Blue glass", "25445d", .26)
sky = paint("Skylight", "77abc3", .24)
cobalt = paint("Blue enamel", "2361a6")
red = paint("Red enamel", "c63932")
lamp = paint("Departure lounge", "ffdc9b", light=1.6)
beacon = paint("Obstacle light", "ff3c26", light=6)
bounds = []


@contextmanager
def frame(east, south, degrees):
    """Transform a group of primitives AND its contact boxes together."""
    start, first = len(points), len(bounds)
    angle = radians(degrees)

    def xy(x, y):
        return east+x*cos(angle)-y*sin(angle), south+x*sin(angle)+y*cos(angle)

    yield
    points[start:] = [(*xy(x, y), max(0, z)) for x, y, z in points[start:]]
    for i in range(first, len(bounds)):
        x, y, w, d, h, a = bounds[i]
        bounds[i] = [*xy(x, y), w, d, h, a+angle]


def stations(span, pitch):
    n = max(1, round(span/pitch))
    return [(i/n-.5)*span for i in range(n+1)]


def hall(x, y, length, depth, h, rise=0, roof=pearl, trim=steel, bays=1):
    """Glazed gallery with service podium and either plant or vaulted spans."""
    bounds.append([x, y, length, depth, h+rise, 0])
    box(base, x, y, 2.2, length, depth, 4.4)
    # Terminate the glass inside the sill and roof slab, not on their faces.
    box(teal if trim == steel else navy, x, y, (h+4)/2, length, depth, h-5)
    box(steel, x, y, 4.5, length+1, depth+1, 1)
    box(trim, x, y, h-1.6, length+1, depth+1, 1)
    box(roof, x, y, h-.5, length+3, depth+3, 1)
    # Continue the curtain wall around the end caps, including night windows.
    for cx, cy, span, d, angle in [(x, y, length, depth, 0), (x, y, depth, length, 90)]:
        with frame(cx, cy, angle):
            for s in sides:
                wall = s*d/2
                posts = stations(span, 10)
                for i, u in enumerate(posts):
                    box(pearl, u, wall, h/2, .62, .85, h-.4)
                    if i and (i+int(x)+s) % 4:
                        mid = (posts[i-1]+u)/2
                        box(lamp, mid, wall, 6.9, u-mid+.3, .42, 1.3)
                    if i % 4 == 2:
                        box(graphite, u, wall, 1.9, 6, 1, 3.8)
                if h > 13:
                    box(steel, 0, wall, 10, span, 1.1, .6)
    if not rise:
        for i, u in enumerate(stations(length*.84, 32)):
            box(steel, x+u, y, h+.6, 6, depth*.44, 1.3)
            box(graphite if i % 3 else sky, x+u, y, h+1.3, 4, depth*.39, .2)
        return
    span = depth/bays
    for j in range(bays):
        mid = y-depth/2+(j+.5)*span
        profile = [(mid+t*span/2, h+rise*(1-t*t)) for t in
                   (-1, -.8, -.6, -.35, -.11, .11, .35, .6, .8, 1)]
        for k, ((v, z), (v2, z2)) in enumerate(zip(profile, profile[1:])):
            section = [(v, z), (v2, z2), (v2, z2-.6), (v, z-.6)]
            loft(sky if k == 4 else roof,
                 [[(x+s*(length/2+1), b, a) for b, a in section] for s in sides])
        for s in sides:
            # Follow the middle of the 0.6 m shell, set back from the eave.
            loft(teal, [[(x+s*length/2+dx*.7, v, z-.3) for v, z in profile] for dx in sides])
        for u in stations(length, 18):
            loft(white, [[(x+u+dx, v, z+dz) for dx, dz in
                          [(-.55, -.5), (.55, -.5), (.55, .55), (-.55, .55)]]
                         for v, z in profile])


def terminal_one():
    with frame(-585, -236, 60):
        hall(1, 2, 184, 85, 16, 7)
        hall(-23, 60, 120, 45, 12, roof=steel)
        hall(-116, 22, 53, 32, 11)
    with frame(-717, -107, -46):
        hall(14, -2, 213, 37, 12.5, trim=graphite)
    mesh("Terminal1")

    # New Terminal One headhouse and south pier, alongside the older terminal.
    with frame(-352, -168, 29):
        hall(-18, -47, 225, 91, 20, 7, bays=3)
        hall(32, 54, 260, 119, 17, 5, bays=3)
        hall(178, 59, 47, 116, 13)
    with frame(-214, 162, 83):
        hall(8, -2, 300, 40, 13.5, 2)
        hall(132, 7, 51, 59, 12)
    mesh("NewTerminal1")


def terminal_four():
    with frame(133, -285, -29.5):
        hall(-9, -4, 161, 140, 21, 9)
        hall(109, -12, 78, 64, 13)
        hall(-96, 7, 42, 88, 14)
        hall(-135, 23, 48, 65, 12)
        hall(96, 38, 51, 43, 13.5)
    mesh("Terminal4")

    with frame(336, -254, 30):
        hall(1, -3.5, 211, 28, 12.5, trim=cobalt)
    with frame(468, -142, 61):
        hall(-25, 6, 127, 34, 13.5, trim=cobalt)
    mesh("Terminal4A")
    # Concourse B changes bearing at B31 and narrows again beyond B41.
    with frame(85, -17, 61.1):
        hall(-9, -1.5, 408, 29, 13, trim=cobalt)
    with frame(214, 363, 83.1):
        hall(-48, 5, 322, 32, 13.2, trim=cobalt)
        hall(201, 8, 185, 19, 10, roof=steel)
    mesh("Terminal4B")


def terminal_five():
    # The fan of the central market follows the curve of the former TWA site.
    with frame(650, -558, 39):
        hall(-228, -20, 178, 35, 12, trim=cobalt)
        hall(-90, -22, 102, 56, 13.5, trim=cobalt)
        hall(-39, 0, 62, 94, 15, 2, trim=cobalt)
        hall(33, 18, 99, 135, 15.5, 5, bays=3)
        hall(50, 105, 78, 61, 13, trim=cobalt)
    with frame(838, -538, .6):
        hall(0, 0, 238, 29, 12.5, trim=cobalt)
    mesh("Terminal5")

    with frame(298, -778, 39):
        hall(-54, 20, 151, 53, 16, 3, bays=2)
        hall(61, -12, 98, 117, 18, 6, bays=3)
        hall(40, -101, 31, 62, 12)
    with frame(250, -835, 13):
        hall(0, 7, 209, 49, 13.5)
    mesh("Terminal6")

    with frame(62, -940, 13):
        hall(8, 0, 102, 135, 16, roof=steel)
        hall(-65, -23, 47, 59, 11)
        hall(68, 3, 26, 96, 12)
    mesh("FormerTerminal7")


def terminal_eight():
    with frame(-650, -701, -29.3):
        hall(37, 6, 126, 143, 20, 10)
        hall(-39, 62, 33, 33, 14)
        hall(-117, -84, 248, 35, 12, trim=red)
        hall(86, -82, 166, 42, 13, trim=red)
        hall(80, -139, 18, 77, 11)
    mesh("Terminal8")
    with frame(-810, -995, -29.3):
        hall(-6, -5, 432, 31, 12, trim=red)
        hall(81, 32, 24, 69, 13)
    mesh("Terminal8C")


def twa():
    # Four cantilevered shells meet above the sunken lounge. The low saddles
    # transfer to splayed piers; narrow blue seams run up to the crown.
    with frame(483, -532, -4):
        for s in sides:
            for t in sides:
                sections = []
                for i in range(19):
                    u = i/18
                    width = 37-3*u-11*u*u
                    x, y = -14*u*u, s*(1+74*u)
                    h = 16-8*sin(pi*u)+4*u*u
                    row = []
                    for j in range(9):
                        v = j/8
                        top = h+(3+7*u)*v*v
                        px = x+t*(1+width*v)
                        py = y-s*(20*u*v if t == 1 else -2*u*v)
                        row.append(Vector((px, py, top)))
                    sections.append(row)
                    if i % 2 == 0:
                        p = row[-3]
                        beam(white, (p.x-2*t, p.y, 0), p, .85, .85)
                        beam(lamp, (p.x-1.6*t, p.y-1.8, 3.5),
                             (p.x-1.6*t, p.y+1.8, 3.5), 1.4, 1.2)
                for j in range(8):
                    loft(white, [[r[j], r[j+1], r[j+1]-Z, r[j]-Z] for r in sections])
                loft(sky, [[r[0], r[0]-Z, r[0]-Z-X*t*1.1, r[0]-X*t*1.1]
                           for r in sections])
                for edge, inset in [([r[-3] for r in sections], X*t), (sections[-1][:-2], Y*s)]:
                    loft(teal, [[p-Z*.5, p-Z*p.z-inset*2, p-Z*p.z-inset*3, p-Z*.5-inset]
                                for p in edge])
                tube(pearl, (t*31, s*39, 0), (t*26, s*36, 9), 2.8, 1.2)
                if s == 1:
                    loft(sky, [[(p.x, dy, p.z+dz) for dy, dz in
                                [(-1, -.9), (1, -.9), (1, -.1), (-1, -.1)]] for p in sections[0]])
            box(lamp, -26, 6*s, 4, 1, 10, 4)
            bounds.append([-5, s*34, 57, 69, 15, 0])
        box(teal, 0, 0, 6, 51, 22, 12)
        box(white, -32, 0, 6, 15, 25, 1)
        box(red, -39, 0, 5.7, 1.5, 23, .6)
    mesh("TWAFlightCenter")

    # Curved hotel wings flank the restored headhouse.
    for path in [[(447, -626), (470, -625), (491, -619), (512, -606), (529, -586)],
                 [(480, -438), (503, -446), (523, -461), (540, -483)]]:
        for (x, y), (u, v) in zip(path, path[1:]):
            w = hypot(u-x, v-y)+3
            angle = atan2(v-y, u-x)*180/pi
            with frame((x+u)/2, (y+v)/2, angle):
                bounds.append([0, 0, w, 17, 26, 0])
                box(navy, 0, 0, 13, w, 17, 26)
                for z in range(5, 26, 4):
                    box(pearl, 0, 0, z, w, 18, .75)
                    box(lamp, w*.28*sin(z+x), 0, z-1.6, 4, 17.4, 1.5)
                for p in stations(w-.8, 4):
                    box(white, p, 0, 14, .4, 18, 24)
                box(steel, 0, 0, 26, w, 18, .9)
    mesh("TWAHotel")


def control_tower():
    with frame(186, -168, -29.5):
        bounds.append([0, 0, 22, 22, 98.45, 0])
        tube(graphite, (0, 0, 0), (0, 0, 86), 6.4, 4.3, 16)
        for i in range(4):
            a = tau*i/4
            x, y = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
            beam(pearl, x*9, x*7+Z*88, 4, 3)
            for j in range(5):
                p = (x if j % 2 else y)*(9-j*.4)+Z*(j*16+3)
                q = (y if j % 2 else x)*(8.6-j*.4)+Z*(j*16+19)
                beam(white, p, q, 1.6, 1.2)
            tube(beacon, x*10+Z*98, x*10+Z*99, .65)
        for m, lo, hi, r, end in [(steel, 80, 85, 7, 11), (navy, 85, 90, 11, 11),
                                   (pearl, 90, 91, 12, 12), (teal, 91, 97, 9, 12),
                                   (white, 97, 98.45, 13, 12)]:
            tube(m, (0, 0, lo), (0, 0, hi), r, end, 16)
        for i in range(16):
            p = Vector((cos(tau*i/16), sin(tau*i/16), 0))
            tube(graphite, p*9+Z*91, p*12+Z*97, .24)
            if i % 2:
                beam(lamp, p*11+Z*87, p*11+Z*89, 2.8, .45)
        tube(steel, (0, 0, 98), (0, 0, 107), .38)
        tube(beacon, (0, 0, 107), (0, 0, 108), .65)
    mesh("JFKControlTower")


def garages():
    for x, y, a, w, d, h, color in [(-456, -587, -28, 180, 56, 16, red),
                                     (179, -515, -29, 86, 93, 14, cobalt),
                                     (295, -617, 39.6, 134, 31, 12, steel)]:
        with frame(x, y, a):
            bounds.append([0, 0, w, d, h, 0])
            box(graphite, 0, 0, h/2, w-1, d-1, h)
            for z in range(h, 0, -4):
                box(base if z < h else color, 0, 0, z-.5, w+1, d+1, 1.1)
            for i, u in enumerate(stations(w-7, 6)):
                box(base, u, 0, h/2, .8, d+1, h)
                for s in sides:
                    v = s*(d/2-9)
                    box(white, u, v, h+.16, .3, 13, .2)
                    if (i+s) % 4:
                        box([steel, pearl, navy][i % 3], u+2, v, h+.75, 2, 4, 1.5)
    mesh("ParkingDecks")


def freight():
    for x, y, a, w, d, h in [(-1382, -2220, .6, 101, 168, 16),
                              (-1424, -2009, .6, 80, 61, 14),
                              (-1660, -1607, .8, 225, 135, 32),
                              (-1764, -1304, -89.2, 196, 90, 17),
                              (-1433, -1303, -89.3, 201, 64, 12),
                              (-1524, -980, .8, 242, 59, 16),
                              (-1037, -1942, -89.3, 244, 27, 9),
                              (-505, -1396, -29.6, 92, 67, 21),
                              (287, -1659, 30.8, 231, 63, 14),
                              (1198, -1406, -59.3, 137, 79, 20),
                              (1296, -1299, -59.3, 144, 103, 20)]:
        with frame(x, y, a):
            bounds.append([0, 0, w, d, h, 0])
            box(steel, 0, 0, h/2, w, d, h)
            box(pearl, 0, 0, h, w+2, d+2, 1.2)
            for u in stations(w-18, 18):
                box(steel, u, 0, h+.9, 5, d*.8, 1)
                for s in sides:
                    box(graphite, u, s*d/2, h*.41, 16, .7, h*.82)
                    box(base, u, s*d/2, h*.39, 15, 1, h*.78)
                    box(cobalt, u, s*d/2, h*.65, 15, 1.2, 1.6)
                    box(lamp, u, s*d/2, h*.85, 7, 1, .6)
    mesh("CargoAndMaintenance")


terminal_one()
terminal_four()
terminal_five()
terminal_eight()
twa()
control_tower()
garages()
freight()
bpy.ops.export_scene.gltf(filepath="models/nyc/jfk.glb", use_selection=True,
                          export_animations=False)
with open("models/nyc/jfk_bounds.json", "w") as f:
    json.dump([[round(v, 2) for v in b[:5]]+[round(b[5], 6)] for b in bounds],
              f, separators=(",", ":"))
    f.write("\n")
print("JFK:", len(objects), "objects;", len(bounds), "bounds;",
      sum(len(obj.data.vertices) for obj in objects), "vertices")

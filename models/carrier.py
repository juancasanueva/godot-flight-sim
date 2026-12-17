"""CV 72. Run from project root: blender -b --factory-startup -P models/carrier.py"""
import sys
from math import cos, sin, tau, pi, ceil
from random import Random

import bpy
from mathutils import Vector

# Service supplies scene setup and rigid mesh batches in metres (starboard, aft, up).
sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (
    X, Y as D, Z as H, ellipse, faces, finish, loft as build_loft, paint as material,
    part, rod as cylinder, sides, verts,
)


def paint(name, rgb, rough=.53, metal=.15, glow=0):
    return material(name, rgb, rough, metal, glow)


rng = Random(72)
haze = paint("Haze gray", "929fab")
sky = paint("Mast gray", "b6c1ca")
shadow = paint("Bulwark", "627281")
steel = paint("Arrestor steel", "95a0a4", .36, .65)
charcoal = paint("Graphite gray", "38464f")
black = paint("Boot topping", "1a2128", .74, .05)
rust = paint("Antifouling", "89362e")
glass = paint("Bridge tint", "143646", .17, .53)
dome = paint("Radome", "e2e4df", .4, .04)
deck = paint("FlightDeck", "454950", .92, 0)
rubber = paint("Rubber transfer", "2e3033", .97, 0)
white = paint("Chalk", "e3dfd1", .78, 0)
gold = paint("Safety yellow", "efae24", .74, 0)
red = paint("Fire brick", "ba3c31")
amber = paint("Amber lens", "ff9823", .2, 0, 3)
green = paint("Threshold", "4cffb7", .2, 0, 3)
ice = paint("Deck edge", "a9eaff", .2, 0, 3)
beacon = paint("Obstruction light", "ff2610", .2, 0, 3)


def rod(m, a, b, r, end=None, n=8):
    cylinder(m, a, b, r, end, n)


def loft(m, rings, smooth=False):
    build_loft(m, rings, smooth)


def plate(m, points, bottom, top):
    loft(m, [[(x, d, h) for x, d in points] for h in (bottom, top)])


def box(m, x, d, h, w, length, height, chamfer=0):
    a, b, c = w/2, length/2, chamfer
    corners = [(-a, -b), (a, -b), (a, b), (-a, b)]
    if c:
        corners = [(-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c),
                   (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c)]
    plate(m, [(x+i, d+j) for i, j in corners], h-height/2, h+height/2)


def ball(x, d, h, r):
    loft(dome, [ellipse((x, d, h+r*sin(i*pi/10)), X*r*cos(i*pi/10),
                        D*r*cos(i*pi/10), 20) for i in range(-4, 5)], True)
    rod(shadow, (x, d, h-1.6*r), (x, d, h-.6*r), .65*r, .86*r, 16)


def rail(a, b):
    a, b = Vector(a), Vector(b)
    count = ceil((b-a).length/2.5)
    for h in (.48, .98):
        rod(sky, a+H*h, b+H*h, .044, n=5)
    for i in range(count+1):
        p = a.lerp(b, i/count)
        rod(haze, p, p+H, .053, n=5)


def number(at, right, up, unit):
    # Angular cut stencils on the island, transom and bow.
    for stroke in [[(-5, 4), (-.6, 4), (-.6, 2.6), (-3, -4), (-4.65, -4),
                    (-2.25, 2.5), (-5, 2.5)],
                   [(.6, 4), (4.25, 4), (5, 3.25), (5, .15), (2.1, -1.6),
                    (2.1, -2.5), (5, -2.5), (5, -4), (.6, -4), (.6, -.8),
                    (3.5, 1.05), (3.5, 2.5), (.6, 2.5)]]:
        normal = up.cross(right)
        loft(white, [[Vector(at)+(right*x+up*y)*unit+normal*t for x, y in stroke]
                     for t in (0, .057)])


perimeter = [(-17, -165), (18, -165), (30, -130), (30, 138), (21, 165),
             (-22, 165), (-31, 115), (-31, 30), (-43, -32), (-43, -88),
             (-28, -106), (-26, -137)]
lifts = [("LiftForward", -55), ("LiftAft", 85)]


def hull():
    # Waterline half breadth and flared shoulder at the gallery deck.
    stations = [(-164, .45, 1), (-151, 3, 10), (-128, 9.5, 17), (-102, 15, 21),
                (-77, 18.2, 23), (-41, 19.8, 24), (72, 19.8, 24),
                (106, 19, 23), (143, 17, 21), (162, 15, 18)]
    for m, levels in [(rust, [(-9, .56, 0), (-6, .9, 0), (-2, 1, 0)]),
                      (black, [(-2, 1, 0), (1.3, 1, .05)]),
                      (haze, [(1.3, 1, .05), (8, 1, .38), (14, 1, .9), (18.7, 1, 1)])]:
        loft(m, [[(s*(w*scale+(shoulder-w)*flare), d, h)
                  for s in sides for d, w, shoulder in stations[::s]]
                 for h, scale, flare in levels], True)
    plate(charcoal, perimeter, 18.35, 18.78)
    plate(haze, perimeter, 18.78, 19.65)
    plate(deck, perimeter, 19.65, 20)
    box(shadow, 0, 162, 14.8, 34, 3, 7, .8)
    box(black, 0, 163.6, 14.6, 28, .5, 4.7)
    box(haze, 0, 164, 12.2, 32, 2.7, .5)
    rail((-16, 165.2, 12.45), (16, 165.2, 12.45))
    for i in range(-13, 14, 2):
        box(haze, i, 163.9, 14.7, .3, .7, 4.65)
        box(amber, i, 164.3, 16.4, .24, .12, .14)
    number((0, 162.05, 7.3), X, H, .85)

    for s in sides:
        rod(black, (s*5, -146, 12), (s*8.6, -146, 12), 1.9, n=20)
        rod(steel, (s*8.5, -146, 12), (s*9, -146, 12), 1.45, n=20)
        rod(charcoal, (s*9, -146, 12), (s*9, -146, 7), .44)
        for j in sides:
            rod(charcoal, (s*9, -146, 7), (s*9, -146+j*2.7, 8.6), .6, .14)
        # Angled sponson knees, slit ports and the long recessed gallery.
        for d in range(-116, 140, 8):
            w = 29 if s == 1 else min(41, max(30, 30+(30-d)*.19))
            if s == -1 and d < -88:
                w = max(24, 41+(88+d)*.84)
            if s == 1 and any(abs(d-z) < 14 for _, z in lifts):
                continue
            loft(shadow, [[(s*x, d+j, h) for x, h in [(16, 7), (w, 18.5), (16, 18.5)]]
                          for j in (-.32, .32)])
            box(haze, s*(w+16)/2, d, 17, w-16, 7.94, 3)
            box(black, s*w, d, 16.8, .15, 6.7, 1.32)
            for i in range(-3, 4):
                box(haze, s*(w+.1), d+i, 16.8, .21, .22, 1.37)
        for d in range(-93, 136, 6):
            w = 21.7 if abs(d) < 80 else 19.3
            box(shadow, s*(w-3), d, 9, 6, 5.85, 2.3)
            for j in (-2, 0, 2):
                rod(black, (s*w, d+j, 9), (s*(w+.1), d+j, 9), .36)
    for _, d in lifts:
        box(haze, 25, d, 10.4, 10, 23, 1.2)
        box(black, 23, d, 14.7, 5, 23, 7.4)
        for s in sides:
            box(shadow, 26, d+s*12, 13, 8, 1, 11)
            box(steel, 29.7, d+s*10, 14.2, .5, .48, 9.6)
            box(amber, 29.7, d+s*11.8, 17, .9, .23, .6)
        for i in range(-9, 10, 3):
            box(shadow, 25.6, d+i, 14.7, .3, .17, 7.4)
            box(ice, 27, d+i, 18.25, 1.4, .25, .12)
    part("Hull")


def catwalks():
    for x, start, end in [(-43, -87, -35), (-31, 31, 112), (30, -128, -68),
                          (30, -42, 72), (30, 98, 137)]:
        s = 1 if x > 0 else -1
        length = end-start
        d = (end+start)/2
        outer = x+s*1.86
        box(shadow, x, d, 18.27, 4, length, .22)
        box(sky, outer, d, 18.34, .27, length, .42)
        rail((outer, start, 18.45), (outer, end, 18.45))
        for i in range(start+2, end, 4):
            rod(shadow, (outer, i, 18.2), (x-s*4, i, 14), .16)
            box(ice, outer, i, 19.55, .28, .36, .14)
        # Life raft capsules in three-cradle packs.
        for i in range(start+4, end-4, 17):
            box(shadow, outer, i, 17.45, 2.4, 8, .25)
            for k in (-2.5, 0, 2.5):
                mid = Vector((outer+s*.61, i+k, 17.94))
                rod(dome, mid-D*1.1, mid+D*1.1, .41, n=12)
                for j in sides:
                    rod(charcoal, mid+D*j*.73, mid+D*j*.82, .44, n=12)
            box(red, x+s*.29, i+2, 19, .5, 1.4, 1.1, .12)
            box(white, x+s*.56, i+2, 19, .08, 1.3, .15)

    # Cantilevered sensor galleries and close-in mounts.
    for x, d, s in [(-19, -152, -1), (21, -152, 1), (-27, 144, -1), (27, 142, 1),
                    (-43, -61, -1), (30, 58, 1)]:
        box(haze, x, d, 16, 11, 12, 4, 2)
        box(charcoal, x+s*3, d, 17.88, 6, 11, .38, 1)
        for j in sides:
            rod(shadow, (x-s*11, d+j*4, 8), (x+s*3, d+j*4, 15), .8)
            box(black, x+s*5.5, d+j*2.7, 16, .14, 2.3, 1.2)
        rail((x+s*5.4, d-3.8, 18), (x+s*5.4, d+3.8, 18))
        rod(shadow, (x+s*3, d, 18), (x+s*3, d, 19.1), 2.2, 1.55, 16)
        box(haze, x+s*3, d, 20, 2.4, 2.7, 2, .4)
        ball(x+s*3, d, 22.2, 1.24)
        if abs(d) > 100:
            rod(charcoal, (x+s*3, d, 20), (x+s*6.4, d, 21.3), .42, .24)
            rod(black, (x+s*6.3, d, 21.25), (x+s*7.7, d, 21.8), .19)
    # Optical glide slope array on the port quarter.
    box(charcoal, -33, 75, 21.1, 6.7, 1.2, 1.25)
    box(black, -33, 75, 21, .94, 1.34, 3.5)
    for i in range(-5, 6):
        box(green if i else amber, -33+i*.55, 75.7, 21, .38, .16, .35)
    for j in sides:
        rod(sky, (-32+j*.52, 75, 18), (-33+j*2, 75, 21), .16)
        box(beacon, -33, 75.7, 21+j*.92, .42, .17, .24)
    part("Galleries")


def island():
    box(shadow, 24, 13, 24.7, 10, 56, 9.4, 2)
    box(haze, 24, 11, 29, 9.6, 50, 8, 2)
    box(sky, 24, 9, 34, 8.7, 37, 5, 2)
    for s in sides:
        number((24+s*5.01, 3, 24.66), -s*D, H, 1)
        for d in (-10, 13, 21, 30, 37):
            x = 24+s*5
            box(charcoal, x, d, 23.2, .3, 4.3, 4.8)
            for i in range(10):
                box(haze, x+s*.16, d, 21.25+i*.42, .4, 4.1, .2)
            box(sky, x+s*.25, d+2.86, 21.5, .5, 1.28, 2.7, .14)
            box(black, x+s*.5, d+2.86, 22, .09, .89, .77)
            box(amber, x+s*.54, d+2.86, 23.2, .25, .48, .17)
        for d in (-6.6, 9.2, 27, 34.2):
            for j in (-.35, .35):
                rod(steel, (24+s*5.4, d+j, 20.2), (24+s*5.4, d+j, 27.1), .06)
            for i in range(19):
                box(steel, 24+s*5.4, d, 20.55+i*.35, .09, .78, .08)

    # Offset flag bridge, navigation bridge and aft-facing flight control.
    for d, h, width, length in [(9, 27, 12, 44), (25, 30.7, 13, 22),
                                (1, 34.6, 14, 26), (3, 38.4, 11, 18)]:
        box(sky, 24, d, h, width+1, length+1, .55, 1.3)
        box(haze, 24, d, h+.76, width, length, 1.24, 1)
        box(glass, 24, d, h+2, width+.33, length+.33, 1.74, 1.06)
        box(charcoal, 24, d, h+2.94, width+.58, length+.58, .34, 1.12)
        box(sky, 24, d, h+3.27, width+1, length+1, .35, 1.22)
        for s in sides:
            x = 24+s*(width/2+.18)
            z = d+s*(length/2+.18)
            for i in range(-length//2+1, length//2):
                box(haze, x, d+i, h+2, .18, .12, 1.83)
            for i in range(-width+2, width, 2):
                box(haze, 24+i/2, z, h+2, .14, .2, 1.83)
            rail((x, d-length/2+1, h+3.45), (x, d+length/2-1, h+3.45))
            for j in sides:
                box(ice, x, d+j*(length/2-1), h+.7, .22, .53, .18)
                rod(shadow, (x, d+j*length*.33, h), (24+s*4, d+j*length*.33, h-2), .17)

    # Mast trunk, open truss, signal yards, halyards, aerials and beacons.
    rod(haze, (24, 4, 41), (24, 4, 49), 3.8, 2.2)
    for s in sides:
        for j in sides:
            rod(shadow, (24+s*2.6, 4+j*2.6, 47), (24+s*.72, 4+j*.72, 58), .28)
            rod(black, (24+s*6, 5+j*6, 38), (24+s*.8, 4+j*.8, 56), .046)
        for i in range(4):
            w = 2.6-i*.46
            rod(haze, (24+s*w, 4-w, 47+i*2.7), (24-s*(w-.46), 4-w+.46, 49.7+i*2.7), .13)
        for d, h, r in [(-2, 44, 1.4), (10, 44.6, 1.85), (18, 40, 2.3), (30, 37, 1.55)]:
            x = 24+s*3.35
            rod(haze, (x, d, h-r*3), (x, d, h-r), r*.62)
            ball(x, d, h, r)
    for h, span in [(47, 21), (52, 15), (57.5, 7)]:
        box(shadow, 24, 4, h, span, 3.5, .45, .6)
        for s in sides:
            x = 24+s*(span/2-.6)
            rod(sky, (24, 4, h-3), (x, 4, h), .19)
            for j in range(4):
                p = (x-s*j*.77, 4, h+4-j*.57)
                rod(steel, (p[0], 4, h), p, .09, .047)
                if j == 0:
                    box(beacon, *p, .2, .2, .28)
            rod(black, (x, 4, h), (24, 4, 58), .04)
    rod(haze, (24, 4, 57), (24, 4, 59), .85, .55)
    part("Island")

    box(charcoal, 0, 0, 1.7, 9.5, 1.25, 3.4, .45)
    for i in range(-9, 10):
        box(steel, i*.46, -.62, 1.7, .09, .17, 3.3)
    for i in range(4):
        box(haze, 0, -.68, .2+i, 8.9, .18, .14)
    for s in sides:
        rod(shadow, (0, 1.9, .23), (s*4, .5, 3.2), .16)
    box(beacon, 0, 0, 3.55, .33, .34, .39)
    part("Scanner", (24, 4, 59))


def mechanisms():
    for name, d in lifts:
        box(deck, 0, 0, -.26, 16, 23, .52)
        box(shadow, 0, 0, -.85, 15, 21, .66, 1)
        for i in range(-10, 11, 2):
            box(haze, 0, i, -1.02, 15.9, .23, 1.1)
            box(ice, 7.7, i, .034, .25, .48, .07)
        for s in sides:
            box(black, 0, 11*s, .007, 15.8, .83, .029)
            box(gold, s*7.45, 0, .007, .18, 22.9, .033)
            box(haze, s*7.64, 0, -.83, .25, 22, .94)
            for x in range(-7, 8):
                plate(gold, [(x+i, 11*s+j) for i, j in [(-.55, -.4), (-.06, -.4),
                                                        (.55, .4), (.06, .4)]], .022, .035)
        part(name, (38, d, 20))

    box(black, 6, -29.1, 20, 16.3, 5.96, .024)
    for x in range(-1, 14, 2):
        box(shadow, x, -29.1, 20.013, 1.68, 5.48, .007)
        box(black, x, -29.1, 20.017, .34, 4.65, .006)
    part("DeflectorWell")

    box(charcoal, 0, 2.9, -.22, 16, 5.8, .44)
    for i in range(-7, 8, 2):
        box(steel, i, 2.9, .017, 1.91, 5.7, .036)
        for j in range(9):
            box(shadow, i, .46+j*.61, .034, 1.72, .071, .016)
        box(haze, i, 2.9, -.49, .24, 5.7, .3)
    for s in sides:
        box(gold, s*7.9, 2.9, .032, .2, 5.8, .03)
        rod(black, (s*5, 0, 0), (s*8.15, 0, 0), .13)
    part("Deflector", (6, -32, 20))


def paint_batch(name):
    # Closed-volume normal recalculation in part() would flip some isolated decals.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -d, h) for x, d, h in verts], [], faces)
    materials = list(dict.fromkeys(m for m, smooth in finish))
    for m in materials:
        mesh.materials.append(m)
    for p, (m, smooth) in zip(mesh.polygons, finish):
        p.material_index = materials.index(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, mesh))
    verts.clear()
    faces.clear()
    finish.clear()


def mark(m, points, h):
    # Reversed for the aft-to-Blender-Y reflection. Just the top faces;
    # every decal batch is planar, not a pile of thin solid boxes.
    start = len(verts)
    verts.extend((x, d, 20+h) for x, d in points)
    faces.append(tuple(reversed(range(start, len(verts)))))
    finish.append((m, False))


def strip(m, a, b, w, h):
    a, b = Vector(a), Vector(b)
    v = (b-a).normalized()
    n = Vector((v.y, -v.x))*w/2
    mark(m, [a-n, a+n, b+n, b-n], h)


def edges(d):
    return sorted(x+(d-z)*(u-x)/(v-z)
                  for (x, z), (u, v) in zip(perimeter, perimeter[1:]+perimeter[:1])
                  if min(z, v) <= d < max(z, v))


def hardware():
    number((-2, -145, 20.013), X, -D, 1.26)
    for d in (83, 97, 111, 125):
        for s in sides:
            x = -3+.13*(d-130)+14*s
            box(black, x, d, 20.021, 1.36, 1.18, .05, .2)
            rod(steel, (x, d-.46, 20.12), (x, d+.46, 20.12), .123)
            for j in sides:
                box(gold, x, d+j*.41, 20.14, .92, .17, .27)
    for x in (-10, 6):
        for i in range(-157, -49, 3):
            for s in sides:
                box(black, x+s*.6, i, 20.03, .14, .19, .034)
        box(steel, x, -50, 20.09, .83, 1.6, .16, .15)
    part("DeckGear")

    for d in range(-163, 165, 2):
        a, b = edges(d)
        if (d-1) % 8 == 0:
            strip(black, (a+.24, d), (b-.24, d), .045, .008)
        for x in range(ceil(a+1), int(b), 2):
            if (abs(x-6) < 8 and -33 <= d <= -26) or min(abs(x-6), abs(x+10)) < 1 and d < -49:
                continue
            mark(black, [(x+.108*cos(tau*i/8), d+.108*sin(tau*i/8)) for i in range(8)], .012)
            strip(steel, (x-.081, d), (x+.081, d), .044, .017)
    for x in range(-40, 30, 5):
        for d in range(-164, 164, 4):
            if all(a+.1 < x < b-.1 for a, b in (edges(d), edges(d+4))):
                strip(black, (x, d), (x, d+3.99), .028, .009)
    paint_batch("Panels")


def runway():
    for a, b in zip(perimeter, perimeter[1:]+perimeter[:1]):
        p, q = Vector(a), Vector(b)
        v = (q-p).normalized()
        n = Vector((-v.y, v.x))
        strip(white, p+n*.58, q+n*.58, .19, .023)
        strip(black, p+n*.19, q+n*.19, .24, .014)
        for i in range(1, int((q-p).length), 2):
            pos = p+v*i+n*.19
            strip(steel, pos-v*.45, pos+v*.45, .11, .018)
            if i % 6 == 1:
                strip(green if p.y == q.y == 165 else ice, pos, pos+v*.54, .24, .031)

    def approach(d, dx=0):
        return (-3+.13*(d-130)+dx, d)

    for s in sides:
        edge = s*11.23
        strip(white, approach(-85, edge), approach(164, edge), 1.18, .023)
        for i in range(-84, 164, 2):
            strip(red, approach(i, edge), approach(i+.98, edge), .81, .033)
        strip(white, approach(-85, s*8.9), approach(164, s*8.9), .25, .024)
        for d in range(-83, 164, 5):
            strip(amber, approach(d, s*9.41), approach(d+.52, s*9.41), .22, .032)
        for d in (100, 146, 151, 156):
            strip(white, approach(d, s*5), approach(d, s*8.9), .76, .027)
        for i in range(52):
            z = rng.uniform(86, 148)
            x = s*rng.uniform(1, 3.1)
            strip(rubber, approach(z, x), approach(z-rng.uniform(6, 51), x+rng.uniform(-.6, .6)),
                  rng.uniform(.04, .27), .019)
    strip(black, approach(-85), approach(164), 1.2, .024)
    strip(gold, approach(-85), approach(164), .71, .031)
    for d in range(-84, 163, 6):
        strip(white, approach(d), approach(min(d+3.4, 164)), .73, .038)

    for x in (-10, 6):
        strip(steel, (x, -160), (x, -50), 1.54, .027)
        strip(black, (x, -160), (x, -50), .34, .033)
        for s in sides:
            strip(gold, (x+s*1.27, -160), (x+s*1.27, -39), .17, .026)
            for i in range(-156, -50, 6):
                strip(white, (x+s*2.7, i), (x+s*2.7, i+3), .26, .029)
                strip(ice, (x+s*1.81, i), (x+s*1.81, i+.51), .21, .034)
            strip(white, (x+s*1.3, -50), (x+s*6.1, -50), .35, .036)
        strip(gold, (x, -50), (x, -32), .36, .029)
    for i in range(-17, 15, 2):
        strip(red, (i, -25.97), (i+.93, -25.97), .26, .029)
    for x in (17, -28):
        for d in range(-26 if x == 17 else -70, 125 if x == 17 else 9, 6):
            strip(white, (x, d), (x, d+3), .16, .021)
    for _, d in lifts:
        strip(gold, (28, d-11.5), (28, d+11.5), .21, .026)
        for z in range(-11, 12):
            strip(gold, (28.2, d+z-.44), (29.3, d+z+.44), .28, .03)
    paint_batch("LandingArea")


hull()
catwalks()
island()
mechanisms()
hardware()
runway()
bpy.ops.wm.save_as_mainfile(filepath="models/source/Carrier.blend", compress=True, copy=True)
bpy.ops.export_scene.gltf(filepath="models/carrier.glb", export_format="GLB", export_yup=True)

"""Append to the NYC Blender primitives; see GALEAO.md.

Plan adapted from © OpenStreetMap contributors (ODbL).
"""
import json
from contextlib import contextmanager

ivory = paint("Pearl membrane", "eeeae0", .14)
silver = paint("Satin metal", "a6b0bd", .28)
sky = paint("Skylight", "77abc3", .24)
navy = paint("Blue glass", "25445d", .26)
teal = paint("Sea glass", "467986", .25)
white = paint("Chalk", "faf9ef")
cement = paint("Concrete", "b6af9d")
shadow = paint("Service recess", "3e4853")
ocean = paint("Ocean enamel", "047b98", .18)
sun = paint("Sun enamel", "f7af24")
lamp = paint("Departures", "ffda94", light=1.6)
red = paint("Aviation red", "ff3426", light=6)
bounds = []
axis = radians(35.6)  # Administration and Pier Sul, clockwise from east


@contextmanager
def frame(east, south, angle=0):
    """Rotate the mesh and its contact geometry together, in radians."""
    start, first = len(points), len(bounds)
    u, v = cos(angle), sin(angle)

    def xy(x, y):
        return east + u*x - v*y, south + v*x + u*y

    yield
    points[start:] = [(*xy(x, y), z) for x, y, z in points[start:]]
    for i in range(first, len(bounds)):
        x, y, w, d, h, a = bounds[i]
        bounds[i] = [*xy(x, y), w, d, h, a+angle]


def sweep(material, path, inside, outside, bottom, top, inset=0):
    # A single closed skin per band, not intersecting slabs at each chord.
    profile = [(inside, bottom), (outside, bottom), (outside, top), (inside, top)]
    rings = []
    for i, (x, y, a) in enumerate(path):
        # Recess the end caps into the fascia rather than sharing its plane.
        shift = inset if i == 0 else -inset if i == len(path)-1 else 0
        rings.append([(x+r*cos(a)-shift*sin(a), y+r*sin(a)+shift*cos(a), z)
                      for r, z in profile])
    loft(material, rings)


def arc(inner, outer, start, end, spans, height):
    step = (end-start)/spans
    # Cover the outer chord to its tips and the inner chord to its midpoint.
    low = inner*cos(step/2)
    for i in range(spans):
        with frame(0, 0, start+(i+.5)*step):
            bounds.append([(low+outer)/2, 0, outer-low, 2*outer*sin(step/2), height, 0])
    return [(0, 0, start+i*step/3) for i in range(3*spans+1)]


def crescent(number, x, y, radius, start, end, h, color, accent):
    with frame(0, 0, axis), frame(x, y):
        path = arc(119, radius, radians(start), radians(end), 18, h+4)
        sweep(cement, path, 119, radius, 0, 4.65)
        sweep(color, path, 119.25, radius-.25, 4.7, h-.65, .25)
        sweep(silver, path, 118, radius+1, 4.35, 5, -.4)
        sweep(ivory, path, 117, radius+2, 9.6, 10.4, -.35)
        sweep(accent, path, 118, radius+1, h-2.2, h-1.2, -.3)
        sweep(ivory, path, 115, radius+4, h-1, h, -.8)
        # Recessed clerestory, raised double eaves, continuous roof lantern.
        center = (119+radius)/2
        sweep(navy, path, center-17, center+17, h-.3, h+2.6, .3)
        sweep(silver, path, center-19, center+19, h+2.3, h+3.1, -.2)
        sweep(sky, path, center-6, center+6, h+2.8, h+3.8, .45)
        for i, (_, _, a) in enumerate(path):
            with frame(0, 0, a):
                for r in (119, radius):
                    box(white, r, 0, h/2, 1.65, .95, h-.8)
                if i % 3 == 1:
                    box(shadow, radius, 0, 2.05, 1, 7, 3.9)
                    box(silver, radius+1, 0, 4.15, 4, 9, .45)
                # Raised ribs fall towards both edges of the roof.
                loft(white, [[(u, s*.43, z+t*.5) for s in sides for t in (s, -s)]
                             for u, z in [(115, h+.2), (center, h+4.1), (radius+4, h+.2)]])
                if i in (0, len(path)-1):
                    box(white, center, 0, h/2, radius-120, 1.1, h-.6)
        for i, (a, b) in enumerate(zip(path, path[1:])):
            segment = [a, b]
            for r in (119, radius):
                if i % 4:
                    sweep(lamp, segment, r-.5, r+.5, 6.7, 8, .65)
                if i % 5 in (0, 1, 3):
                    sweep(lamp, segment, r-.42, r+.42, 11.6, 12.5, .65)
    mesh(f"Terminal{number}")


def gallery(x, y, width, depth, h):
    """Straight concourses in the same frame as the terminal arcs."""
    bounds.append([x, y, width, depth, h+1.6, 0])
    angle = pi/2 if depth > width else 0
    if angle:
        width, depth = depth, width
    with frame(x, y, angle):
        # Higher galleries step up to a higher sill at each junction.
        sill = 3.6+h*.08
        box(cement, 0, 0, sill/2, width, depth, sill)
        box(navy, 0, 0, (h+sill-.6)/2, width-.4, depth-.4, h-sill-.8)
        box(silver, 0, 0, sill+.05, width+.85, depth+.85, .9)
        box(ocean, 0, 0, h-1.6, width+.5, depth+.5, 1)
        box(ivory, 0, 0, h-.5, width+4, depth+4, 1)
        box(silver, 0, 0, h+.35, width-6, depth*.38, 1)
        n = max(1, round(width/11))
        for i in range(n):
            u = width*((i+.5)/n-.5)
            box(sky if i % 4 else shadow, u, 0, h+1, width/n*.81, depth*.3, .7)
            for s in sides:
                wall = s*depth/2
                box(white, u, wall, h*.52, .92, 1.35, h*.92)
                if i % 3:
                    box(lamp, u+2.5, wall, 7.5, 4, .55, 1.6)
                if i % 3 == 1:
                    beam(silver, (u, wall, 4.8), (u, wall+s*1.9, h-.7), .74, .7)


def pier():
    with frame(0, 0, axis):
        gallery(658, -462, 622, 31, 14)
        gallery(638, -347, 32, 217, 12)
        gallery(629, -194, 51, 112, 15)
        gallery(637, -449, 84, 51, 18)
        # Projecting boarding stairs along the southern and western faces.
        for x in (399, 437, 475, 522, 559, 718, 798, 874, 959):
            gallery(x, -436, 11, 24, 10)
        for y in (-415, -338, -250, -174):
            gallery(609 if y < -300 else 590, y, 29, 13, 10)
        for y in (-373, -238, -156):
            gallery(665, y, 25, 12, 10.5)
        gallery(619, -126, 12, 27, 11)
    mesh("Terminal2PierSul")
    with frame(0, 0, axis):
        gallery(-166, -445, 298, 26, 13)
        gallery(-182, -461, 193, 26, 20)
        gallery(-2, -443, 43, 35, 14.5)
        gallery(307, -462, 94, 37, 16)
    mesh("TerminalLink")


def parking():
    # Seven decks and two straight arms share one unbroken U-shaped path.
    with frame(0, 0, axis), frame(138, -471):
        path = [(0, -39, 0)] + arc(28, 81, 0, pi, 12, 21) + [(0, -39, pi)]
        for s in sides:
            bounds.append([s*54.5, -19.5, 53, 39, 21, 0])
        sweep(shadow, path, 30, 79, 0, 20.7, .45)
        for i in range(7):
            sweep(cement if i < 6 else silver, path, 28, 81, i*3+2.1, i*3+3)
        for i, (_, y, angle) in enumerate(path):
            with frame(0, y, angle):
                for r in (29, 80):
                    box(ivory, r, 0, 10.45, 1.8, .86, 20.9)
                if i % 2:
                    box([teal, white, shadow][i % 3], 74, 0, 21.65, 4.4, 2.2, 1.5)
                if i % 4 == 2:
                    box(ocean, 48, 0, 22.4, 10, 4, 3)
    mesh("ParkingT2")


def tower():
    with frame(-83.1, -746.5):
        bounds.append([0, 0, 18, 18, 65, 0])
        tube(cement, (0, 0, 0), (0, 0, 47), 7.9, 5.6, 16)
        for i in range(8):
            with frame(0, 0, i*pi/4):
                beam(white, (7.8, 0, .35), (5.5, 0, 46), 1.45, 1.2)
                beam(navy, (8.5, 0, 4), (6.2, 0, 45), .7, .45)
        for material, z, top, r, r2 in [
                (ocean, 45.7, 49, 6.4, 9.1), (cement, 48.8, 52, 9, 9),
                (navy, 51.8, 54, 8.7, 8.7), (white, 53.8, 55, 10, 10),
                (teal, 54.8, 60, 7.6, 9.8), (ivory, 59.8, 61.2, 10.4, 10.4),
                (silver, 61, 64.9, 6.5, 4.7), (white, 64.5, 73, .36, .2)]:
            tube(material, (0, 0, z), (0, 0, top), r, r2, 16)
        for i in range(16):
            with frame(0, 0, i*pi/8):
                beam(white, (7.55, 0, 54.9), (9.85, 0, 60), .42, .42)
                if i % 3:
                    box(lamp, 8.65, 0, 52.9, .45, 2.1, 1)
                if i % 4 == 0:
                    tube(red, (9, 0, 61.15), (9, 0, 61.95), .44)
        tube(red, (0, 0, 72.8), (0, 0, 74), .51)
    mesh("GaleaoControlTower")


def works(w, d, h, hangar=False):
    rise = 6 if hangar else 1.8
    bounds.append([0, 0, w, d, h+rise, 0])
    box(cement, 0, 0, h/2, w, d, h)
    if hangar:
        # A shallow barrel spanning the doors, with standing seams.
        roof = [(t*w*.505, h+rise*(1-t*t)) for t in (i/8 for i in range(-8, 9))]
        loft(ivory, [[(x, s*(d/2+1), z) for x, z in roof] for s in sides])
        for x, z in roof[1:-1]:
            box(silver, x, 0, z, 1.1, d+1, .8)
    else:
        box(ivory, 0, 0, h, w+2, d+2, 1.4)
    n = round(w/(12 if hangar else 18))
    span = w/n
    for i in range(n):
        x = (i+.5)*span-w/2
        if not hangar:
            box(silver, x, 0, h+1, 4, d*.8, 1)
        for s in sides:
            wall = s*d/2
            box(shadow, x, wall, h*.43, span*.94, .94, h*.86)
            box(silver, x, wall, h*.41, span*.9, 1.35, h*.82)
            box(ocean if hangar else sun, x, wall, h*.71, span*.9, 1.51, 1.6)
            box(lamp, x, wall, h*.91, span*.67, 1, .64)


def maintenance():
    for x, y, angle, w, d, h in [
            (1152, 736, 36.1, 167, 112, 26), (988, 854, 35.3, 132, 65, 20),
            (1473, 1193, -53.8, 81, 59, 15), (1520, 1127, -55.1, 76, 60, 16),
            (1568, 1061, -55.5, 79, 60, 15), (2373, -1631, -15.5, 172, 105, 28),
            (1806, -1497, 74, 79, 54, 16), (1750, -1478, 74.6, 85, 55, 18)]:
        with frame(x, y, radians(angle)):
            works(w, d, h, hangar=True)
    mesh("MaintenanceHangars")
    with frame(0, 0, axis):
        with frame(826, 835):
            works(268, 77, 16)
        with frame(872, 915):
            works(178, 85, 13)
    for x, y, angle, w, d, h in [
            (365, 1321, -55, 121, 91, 13), (484, 1380, 35, 117, 84, 14),
            (78, 1308, 35.8, 79, 38, 9), (178, 1382, 36.2, 90, 37, 11),
            (-1198, -798, 35.9, 84, 45, 12), (-1108, -749, 35.4, 96, 38, 10),
            (-1134, -664, 35.6, 93, 40, 11)]:
        with frame(x, y, radians(angle)):
            works(w, d, h)
    mesh("CargoAndServices")


crescent(1, -502, -472, 197, 4, 175, 16, teal, sun)
crescent(2, 138, -471, 208, 2, 167, 18.5, navy, ocean)
pier()
parking()
tower()
maintenance()
bpy.ops.export_scene.gltf(filepath="models/rio/galeao.glb", use_selection=True,
                          export_animations=False)
with open("models/rio/galeao_bounds.json", "w") as f:
    json.dump([[round(v, 2) for v in b[:5]]+[round(b[5], 6)] for b in bounds],
              f, separators=(",", ":"))
    f.write("\n")
print("Galeao:", len(objects), "objects;", len(bounds), "bounds;",
      sum(len(obj.data.vertices) for obj in objects), "vertices")

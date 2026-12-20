"""Submit to Blender MCP in a disposable, factory-startup scene; see README."""
from math import asinh, cos, hypot, pi, radians, sin, tan, tau

import bpy
import bmesh
from mathutils import Vector

if bpy.data.filepath or any(o.name not in {"Camera", "Cube", "Light"} for o in bpy.data.objects):
    raise RuntimeError("Use a fresh disposable scene")
bpy.ops.object.select_all(action="DESELECT")
objects = []
points, faces, colors = [], [], []
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
sides = (-1, 1)


def paint(name, color, metal=0, light=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    rgba = tuple((v / 255)**2.2 for v in bytes.fromhex(color)) + (1,)
    shader = material.node_tree.nodes["Principled BSDF"].inputs
    shader["Base Color"].default_value = rgba
    shader["Metallic"].default_value = metal
    shader["Roughness"].default_value = .35 if metal else .65
    if light:
        shader["Emission Color"].default_value = rgba
        shader["Emission Strength"].default_value = light
    return material


def mesh(name, **extras):
    # Local coordinates match Godot plan view: east, south, height in metres.
    data = bpy.data.meshes.new(name)
    data.from_pydata([(x, -y, h) for x, y, h in points], [], faces)
    palette = list(dict.fromkeys(colors))
    for m in palette:
        data.materials.append(m)
    for polygon, color in zip(data.polygons, colors):
        polygon.material_index = palette.index(color)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    for key, value in extras.items():
        obj[key] = value
    obj.select_set(True)
    objects.append(obj)
    points.clear()
    faces.clear()
    colors.clear()


def loft(color, rings):
    start, n = len(points), len(rings[0])
    for ring in rings:
        points.extend(ring)
    for i in range(start, len(points)-n, n):
        for j in range(n):
            k = i+(j+1) % n
            faces.append((i+j, k, k+n, i+j+n))
    faces.extend([tuple(range(start, start+n)), tuple(range(len(points)-n, len(points)))])
    colors.extend([color]*(len(faces)-len(colors)))


def ring(x, y, z, w, d, n=20, twist=0, folds=0):
    result = []
    for i in range(n):
        angle = tau*i/n + twist
        scale = 1 + folds*cos(22*pi*i/n)
        result.append((x+w*cos(angle)*scale, y+d*sin(angle)*scale, z))
    return result


def tube(m, a, b, r, end=None, n=6):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Z if abs(axis.z) < .9 else Y).normalized()
    v = axis.cross(u)
    loft(m, [[Vector(p)+radius*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)]
             for p, radius in [(a, r), (b, r if end is None else end)]])


def beam(m, a, b, width, depth):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Z if abs(axis.z) < .99 else Y).normalized()
    v = axis.cross(u)
    loft(m, [[Vector(p)+u*(i*width/2)+v*(j*depth/2)
              for i, j in [(-1, -1), (-1, 1), (1, 1), (1, -1)]] for p in (a, b)])


def box(m, x, y, z, w, d, h):
    loft(m, [[(x+i*w/2, y+j*d/2, height) for i in sides for j in (-i, i)]
             for height in (z-h/2, z+h/2)])


stone = paint("Granite", "b19a7b")
trim = paint("Limestone", "dccbae")
shadow = paint("Recess", "342f30")
alloy = paint("Nickel", "c4cbd0", .48)
glass = paint("Mirror", "5986a2", .34)
dark = paint("Glass", "34566d", .26)
gold = paint("Gilded flame", "ffa927", .35, 2.4)
lamp = paint("Sodium", "ffdc94", light=5)
window = paint("Office", "ffdda6", light=1.6)
white = paint("Flood", "d2efff", light=3)
red = paint("Obstruction", "ff362a", light=6)
green = paint("Verdigris", "66ad98", .09)
fold = paint("Patina", "438576")
edge = paint("Oxide", "8ac4af")


def liberty():
    # Fort Wood's eleven bastions, the museum and the layered granite plinth.
    for h, top, radius, m in [(-4, 7, 53, stone), (7, 7.6, 53.5, trim), (7.6, 8, 48, fold)]:
        loft(m, [[(radius*cos(tau*i/22)*r, radius*sin(tau*i/22)*r, level)
                  for i in range(22) for r in [1 if i % 2 else .72]] for level in (h, top)])
    for bottom, top, width, m in [
            (8, 12, 36, stone), (12, 13, 33, trim), (13, 17, 26, stone),
            (17, 18, 27, trim), (18, 24, 23, stone), (24, 25, 24, trim),
            (25, 34, 20, stone), (34, 35, 21, trim), (35, 40, 18, shadow),
            (40, 42, 23, trim), (42, 46, 18, stone), (46, 47, 19, trim)]:
        box(m, 0, 0, (bottom+top)/2, width, width, top-bottom)
    for s in sides:
        for i in range(-4, 5):
            box(trim, i*2.15, s*9.3, 37.5, .82, 1.4, 5)
            box(trim, s*9.3, i*2.15, 37.5, 1.4, .82, 5)
        for i in (-6, 0, 6):
            box(shadow, i, s*11.52, 21, 1.8, .12, 3.8)
            box(shadow, s*11.52, i, 21, .12, 1.8, 3.8)
    # Drapery turns from the wide hem across the hips into a folded mantle.
    loft(green, [ring(x, y, z, w, d, 66, twist, .104) for x, y, z, w, d, twist in [
        (0, 0, 47, 7.6, 6.7, 0), (-.6, .2, 50, 7, 6, .03), (-.5, .7, 58, 5.3, 4.9, .2),
        (.5, .4, 65, 5, 4.3, .45), (.7, 0, 69, 4.4, 3.5, .6), (0, 0, 74, 5.3, 4.2, .8),
        (0, 0, 76.8, 5.1, 3.1, .95), (0, 0, 78, 2.3, 2.3, 1)]])
    for i in range(6):
        loft(green, [ring(x, y, z-i*drop, r, r, 12) for x, y, z, drop, r in [
            (-4, 0, 72, 2, .7), (-4.2, 1.9, 70, 2.1, .9), (-3, 3.5, 69, 2.1, .9),
            (-1.6, 4.2, 69.5, 2.1, .86), (1.2, 4.3, 73, 1.8, .8),
            (3, 3.2, 76.8, 1.3, .7), (4.1, 1.5, 77.4, 1.1, .4)]])
    loft(green, [ring(x, y, z, w, d, 40, 0, .08) for x, y, z, w, d in [
        (-4.7, 0, 70, 2, 2.4), (-5.2, 0, 75, 3.6, 3), (-6, .3, 77, 3, 2.7),
        (-7, 1, 79, 2.2, 2), (-7.2, 1, 79.6, 1.7, 1.6)]])
    loft(green, [ring(x, 1.2, z, w, w) for x, z, w in [
        (-7.2, 78, 1.6), (-7.6, 81, 1.7), (-8.2, 84, 1.1), (-8.3, 85, 1.25)]])
    for z in (84.5, 85, 85.5, 86):
        tube(edge, (-8.3, 1, z), (-8.3, 2.4, z), 1.22, .77, 12)
    tube(green, (3, 0, 75), (6.2, 1, 67), 3.1, 2.4, 14)
    tube(green, (6.2, 1, 67), (5, 5.7, 70), 1.9, 1.4)
    loft(fold, [[(x+i*2.1, y+j*.72, z-i) for i in sides for j in (-i, i)]
                for x, y, z in [(3.5, 5.8, 67), (7.4, 4.8, 75)]])
    for i in range(4):
        tube(edge, (6.5, 5.5, 69+i*.44), (5.2, 6.8, 69+i*.44), .28)
    # Chin, face, hair, crown gallery and seven rays.
    tube(green, (0, 0, 77), (0, .35, 80), 2, 1.6)
    loft(green, [ring(0, y, z, w, d) for y, z, w, d in [
        (1.3, 78.9, 1.1, 1.1), (.3, 80.4, 2.2, 2.55), (0, 82.4, 2.6, 2.8), (0, 84.4, 2.4, 2.5)]])
    for s in sides:
        tube(fold, (s*2, -.8, 83), (s*2, -1.7, 77), 1.3, .95)
        tube(fold, (s*.3, 2.78, 82), (s*1.72, 2.27, 82.18), .19)
        tube(edge, (s*.25, 2.74, 82.32), (s*1.9, 2.14, 82.62), .22)
        tube(shadow, (s*.66, 2.89, 81.93), (s*1.16, 2.74, 82.03), .085)
    tube(edge, (0, 2.74, 82), (0, 3.02, 81), .17, .36)
    tube(fold, (-.56, 2.78, 80.4), (.56, 2.78, 80.4), .12)
    tube(fold, (0, 0, 83.2), (0, 0, 84.8), 3.5, 3.2, 28)
    for i in range(25):
        a = i*tau/25
        tube(edge, (3.5*cos(a), 3.5*sin(a), 83.2), (3.2*cos(a), 3.2*sin(a), 84.8), .17)
    for i in range(-3, 4):
        a = i*pi/6
        tube(green, (2.8*sin(a), .4, 84), (9*sin(a), .2, 84+5.9*cos(a)), .67, .04)
    for a, b, r, e, m in [(82.8, 87, .62, .8, green), (86.8, 88.6, .9, 2.6, fold),
                           (88.6, 89.2, 2.65, 2.6, green), (89.2, 90, 1.75, 1.15, gold)]:
        tube(m, (-8.3, 1.6, a), (-8.3, 1.6, b), r, e, 16)
    loft(gold, [ring(x, 1.6, z, r, r*.8) for x, z, r in [
        (-8.3, 89, .8), (-8.6, 90, 1.6), (-8.6, 91, 1.45), (-8, 92, .8), (-7.7, 93, .05)]])
    for i in range(16):
        a = tau*i/16
        x, y = -8.3+2.55*cos(a), 1.6+2.55*sin(a)
        tube(green, (x, y, 89), (x, y, 90), .1)
        tube(green, (x, y, 90), (-8.3+2.55*cos(a+pi/8), 1.6+2.55*sin(a+pi/8), 90), .12)
    mesh("Liberty", site=[-74.04450, 40.68925, 43., 93., 7.])
    for i in range(25):
        a = i*tau/25
        box(window, 3.35*cos(a), 3.35*sin(a), 84, .38, .38, .75)
    for s in sides:
        for i in range(-4, 4):
            box(window, (i+.5)*2.15, s*9.1, 37.5, 1, .35, 3.5)
            box(window, s*9.1, (i+.5)*2.15, 37.5, .35, 1, 3.5)
    mesh("LibertyLights")


def skyline():
    box(dark, 0, 0, 27, 63, 63, 60)
    # Alternating triangular facets taper from a square to a diamond.
    for i in range(4):
        a = i*pi/2
        u, v = X*cos(a)+Y*sin(a), Y*cos(a)-X*sin(a)
        a, b = 32*u-32*v+Z*57, 32*u+32*v+Z*57
        c, d = 32*u+Z*417, 32*v+Z*417
        for color, tri in [(glass, [a, b, c]), (dark, [b, c, d])]:
            loft(color, [tri, [p-Z*.5 for p in tri]])
        for p in (a, b):
            tube(alloy, p, c, .62)
        for level in range(59, 417, 5):
            k = (level-57)/360
            tube(alloy, a.lerp(c, k), b.lerp(c, k), .19, n=4)
            tube(glass, b.lerp(c, k), b.lerp(d, k), .21, n=4)
    loft(alloy, [ring(0, 0, z, 32, 32, 4) for z in (416, 418)])
    for z in (425, 431, 437):
        tube(alloy, (0, 0, z), (0, 0, z+1), 18, n=24)
    tube(alloy, (0, 0, 418), (0, 0, 541), 3, 1, 12)
    tube(red, (0, 0, 540), (0, 0, 542), 1.2)
    mesh("OneWorld", site=[-74.01338, 40.71274, -12., 542., 32.])
    for level in range(59, 417, 5):
        w = 32*(417-level)/360
        for s in sides:
            for i in range(-int(w)+2, int(w)-1, 4):
                if (level+7*i+s*11) % 17 < 6:
                    box(window, s*32, i, level+2, .25, 2.7, 2.1)
                if (level-3*i+s*5) % 17 < 5:
                    box(white, i, s*32, level+2, 2.7, .25, 2.1)
    tube(white, (0, 0, 419), (0, 0, 540), 2.5, 1.2)
    mesh("OneWorldLights")
    for name, lon, lat, floors in [
        ("EmpireState", -73.98566, 40.74844, [(30, 119, 56), (70, 87, 47), (102, 69, 42),
                                              (258, 46, 38), (299, 37, 32), (320, 27, 25)]),
        ("Chrysler", -73.97537, 40.75162, [(57, 57, 54), (130, 45, 37), (222, 35, 33)])]:
        low = -5
        for top, w, d in floors:
            mid = (low+top)/2
            box(dark, 0, 0, mid, w, d, top-low)
            for s in sides:
                for i in range(1, w, 4):
                    box(trim, i-w/2, s*d/2, mid, 2.45, 1.4, top-low)
                for i in range(1, d, 4):
                    box(trim, s*w/2, i-d/2, mid, 1.4, 2.45, top-low)
            for h in range(low+4, top, 4):
                box(stone, 0, 0, h, w+.62, d+.62, 1.25)
            box(trim, 0, 0, top, w+1.5, d+1.5, 2)
            low = top
        if name == "EmpireState":
            tube(trim, (0, 0, 320), (0, 0, 370), 12, 6.5, 12)
            for h in (344, 369, 374, 379):
                tube(alloy, (0, 0, h), (0, 0, h+2), 9, n=16)
            tube(alloy, (0, 0, 370), (0, 0, 443), 3, .7, 12)
            height = 443
        else:
            for i in range(7):
                h, r = 220+i*9, 23-2.6*i
                tube(alloy, (0, 0, h), (0, 0, h+14), r, r*.65, 16)
                for j in range(16):
                    a = j*tau/16
                    v = X*cos(a)+Y*sin(a)
                    tube(dark, v*r+Z*(h+1), v*r*.8+Z*(h+8), 1.6, .05, 3)
            tube(alloy, (0, 0, 281), (0, 0, 319), 2, .3)
            height = 319
        tube(red, (0, 0, height-1), (0, 0, height+1), 1)
        mesh(name, site=[lon, lat, -29., float(height), 20.])
        low = 0
        for top, w, d in floors:
            for h in range(low+2, top, 4):
                for s in sides:
                    for i in range(3, w, 4):
                        if (h*3+i*5+s*2) % 19 < 6:
                            box(window, i-w/2, s*d/2, h, 1.3, .3, 2.2)
                    for i in range(3, d, 4):
                        if (h*7-i*4+s*5) % 17 < 5:
                            box(window, s*w/2, i-d/2, h, .3, 1.3, 2.2)
            low = top
        tube(white, (0, 0, height-34), (0, 0, height-2), 1.8, .86)
        mesh(name+"Lights")


road = paint("Asphalt", "4d535b")
stripe = paint("Marking", "e9e5d7")
median = paint("Divider", "e1b343")
pier = paint("Concrete", "908f8c")
cable = paint("Cable", "56616c", .25)
iron = paint("Wrought iron", "795751", .21)
blue = paint("Steel blue", "537495", .23)
silver = paint("Aluminum", "9eaeba", .35)


def bridge(name, west, east, width, deck, height, center, span, steel):
    # Mirror geo.gd's fixed Mercator scale, not a local geodesic distance.
    northing = lambda lat: asinh(tan(radians(lat)))
    length = hypot(radians(east[0]-west[0]), northing(east[1])-northing(west[1]))*4096*7420/tau
    middle = length*center
    towers = [middle-span/2, middle+span/2]
    brooklyn = name == "Brooklyn"
    cantilever = name == "Queensboro"
    if cantilever:
        towers = [middle-505, middle-145, middle+145, middle+455]
    half = width/2
    sections = [(0., west[2]), (towers[0], float(deck)), (towers[-1], float(deck)), (length, east[2])]
    double = name in ("Manhattan", "Washington", "Verrazzano", "Queensboro")
    depth = 11 if double else 5
    bulbs = []
    for (a, h), (b, k) in zip(sections, sections[1:]):
        def line(m, y, z, w, d):
            beam(m, (a, y, h+z), (b, y, k+z), w, d)
        line(road, 0, -1.35, width, 2.7)
        line(steel, 0, -depth, width, 1.6)
        line(median, 0, .07, .5, .12)
        for s in sides:
            line(stripe, s*(half-1.6), .05, .25, .07)
            line(pier, s*(half-.4), .66, .8, 1.4)
            for x in range(int(a)+2, int(b)-8, 15):
                z = h+(k-h)*(x-a)/(b-a)
                beam(stripe, (x, s*half*.5, z+.05), (x+6, s*half*.5, z+.05+(k-h)*6/(b-a)), .23, .07)
            n = round((b-a)/14)
            for i in range(n):
                y = s*(half-.4)
                p = Vector((a+(b-a)*i/n, y, h+(k-h)*i/n-1))
                q = p+Vector(((b-a)/n, 0, (k-h)/n))
                tube(steel, p, q-Z*(depth-1), .53, n=4)
                tube(steel, q, p-Z*(depth-1), .53, n=4)
        if h != k:
            for i in range(1, round((b-a)/57)):
                x = a+57*i
                z = h+(k-h)*(x-a)/(b-a)-depth
                box(pier, x, 0, z-1.4, 6, width, 3)
                for s in sides:
                    tube(pier, (x, s*half*.6, -3), (x, s*half*.6, z), 2.3, n=8)
    for x in towers:
        box(pier, x, 0, 1, 21, width+13, 9)
        box(stone if brooklyn else steel, x, 0, deck-9, 14, width+7, 7)
        for s in sides:
            y = s*(half+1.9)
            foot = (x, y, 4)
            tube(stone if brooklyn else steel, foot, (x, y, height), 6.7 if brooklyn else 5,
                 4.9 if brooklyn else 3.2, 8)
            tube(red, (x, y, height), (x, y, height+1), .8)
        if brooklyn:
            # Twin pointed arches and the stepped cap of each stone tower.
            box(stone, x, 0, deck-1, 16, width+9, 8)
            box(stone, x, 0, deck+13, 12, 4, 29)
            for s in sides:
                for i in range(10):
                    gap = 10.6*(1-(i/10)**1.4)
                    for j in sides:
                        w = (16-gap)/2
                        box(stone, x, s*7.9+j*(gap+w)/2, deck+15+i*1.14, 11.6, w, 1.2)
                box(trim, x, s*14, height, 12, 7, 2)
            for h, w, c in [(height-4, 36, stone), (height-1, 38, trim), (height, 34, stone)]:
                box(c, x, 0, h, 12, w, 5 if c == stone else 1.2)
        elif cantilever:
            box(steel, x, 0, height, 13, width+8, 4)
            for s in sides:
                tube(iron, (x, s*half, height), (x, s*half, height+12), 4, .25)
        else:
            tiers = 4 if name == "Washington" else 2
            start = deck+18 if name != "Verrazzano" else height-16
            for i in range(tiers):
                h = start+(height-start)*i/tiers
                box(steel, x, 0, h, 5, width+5, 3)
                if name != "Verrazzano":
                    for s in sides:
                        tube(steel, (x, s*half, h), (x, -s*half, h+(height-start)/tiers), 1.3)
            box(steel, x, 0, height-2, 7, width+6, 4)
            if name in ("Williamsburg", "Manhattan"):
                for s in sides:
                    tube(steel, (x, s*(half+2), height), (x, s*(half+2), height+6), 4, .4)
    if cantilever:
        profile = [(towers[0]-140, deck+3)]
        for x in towers:
            profile.extend([(x-125, deck+12), (x, height), (x+125, deck+12)])
        profile.append((towers[-1]+140, deck+3))
        for (a, h), (b, k) in zip(profile, profile[1:]):
            n = max(1, round((b-a)/17))
            for s in sides:
                y = s*half
                tube(steel, (a, y, h), (b, y, k), 1.4)
                for i in range(n):
                    x = a+(b-a)*i/n
                    tube(steel, (x, y, deck), (x, y, h+(k-h)*i/n), .82)
                    tube(steel, (x, y, deck), (x+(b-a)/n, y, h+(k-h)*(i+1)/n), .9)
    else:
        for s in sides:
            y = s*(half-.8)
            for (a, h), (b, k) in zip(sections, sections[1:]):
                n = round((b-a)/16)
                for i in range(n+1):
                    t = i/n
                    x, z = a+t*(b-a), h+t*(k-h)
                    rise = (2*t-1)**2 if h == k else (t if k == deck else 1-t)**1.45
                    top = (x, y, z+5+(height-deck-6)*rise)
                    if i:
                        tube(cable, last, top, .69)
                    if i % 2 == 0:
                        bulbs.append(top)
                    tube(cable, (x, y, z), top, .24, n=4)
                    last = top
            if brooklyn:
                for x in towers:
                    for sign in sides:
                        for i in range(2, 11):
                            tube(cable, (x, y, height-2), (x+sign*17*i, y, deck-1), .26)
    profile = [value for pair in sections for value in pair]
    lights = []
    for (a, h), (b, k) in zip(sections, sections[1:]):
        for x in range(int(a)+5, int(b), 39):
            z = h+(k-h)*(x-a)/(b-a)
            for s in sides:
                y = s*(half-.5)
                tube(steel, (x, y, z+1), (x, y, z+6), .15)
                lights.append((x, y, z+6))
    mesh(name, geo=[*west[:2], *east[:2]], profile=profile, towers=towers, width=width,
         height=height, depth=depth)
    for pos in lights:
        box(lamp, *pos, 2.2, 2.2, 1.3)
    for pos in bulbs:
        box(white, *pos, 1.9, 1.9, 1.9)
    for x in towers:
        for s in sides:
            tube(white, (x, s*(half+6.6), deck+3), (x, s*(half+5.2), height), .85)
    mesh(name+"Lights")


def flyovers():
    # I-278/Belt Parkway, east end of the Narrows. Simplified OSM centrelines.
    ramps = [
        [(-165, 260, 7), (-154, 208, 13), (-140, 164, 17), (-122, 125, 20),
         (-46, -6, 24), (86, -236, 29), (130, -304, 30), (157, -324, 30),
         (185, -328, 29), (212, -319, 28), (229, -300, 27), (236, -275, 26),
         (230, -245, 24), (182, -168, 20), (126, -98, 17), (60, -39, 14), (0, -8, 11)],
        [(0, 8, 11), (61, -26, 14), (100, -58, 16), (143, -101, 18), (182, -147, 20),
         (224, -202, 22), (241, -228, 24), (251, -268, 26), (244, -302, 28),
         (222, -327, 29), (189, -341, 30), (153, -338, 30), (124, -319, 30),
         (69, -222, 29), (-59, -10, 24), (-100, 61, 21), (-142, 115, 17), (-211, 191, 6)],
        [(8, 2, 11), (72, -39, 16), (125, -90, 21), (172, -155, 27), (203, -248, 33),
         (258, -337, 29), (343, -413, 20)]]
    for path in ramps:
        for a, b in zip(path, path[1:]):
            a, b = Vector(a), Vector(b)
            forward = (b-a).normalized()
            lateral = forward.cross(Z).normalized()
            beam(road, a-Z-forward*1.8, b-Z+forward*1.8, 10, 2)
            for s in sides:
                offset = Z*.5+s*lateral*4.7
                beam(pier, a+offset-forward, b+offset+forward, .6, 1)
            for i in range(0, int((b-a).length), 13):
                tube(stripe, a+forward*i, a+forward*(i+5), .13)
            for i in range(0, int((b-a).length), 55):
                p = a+forward*i
                tube(pier, (p.x, p.y, -2), p-Z, 1.5)
                box(pier, p.x, p.y, p.z-2, 5, 5, 1)
    mesh("Flyovers", site=[-74.03180, 40.61076, 0., 0., 0.],
         ramps=[[v for pt in path for v in pt] for path in ramps])


liberty()
skyline()
bridge("Brooklyn", (-74.00417, 40.71191, 11.), (-73.98964, 40.70040, 21.), 27, 44, 84, .505, 486, iron)
bridge("Manhattan", (-73.99464, 40.71448, 13.), (-73.98538, 40.69782, 17.), 37, 51, 102, .438, 448, blue)
bridge("Williamsburg", (-73.98580, 40.71773, 9.), (-73.96110, 40.71025, 16.), 39, 46, 102, .48, 488, iron)
bridge("Queensboro", (-73.96262, 40.76036, 18.7), (-73.94081, 40.75088, 7.), 32, 54, 95, .38, 0, stone)
bridge("Washington", (-73.96065, 40.85323, 69.), (-73.94139, 40.84944, 55.), 47, 78, 184, .423, 1067, silver)
bridge("Verrazzano", (-74.05929, 40.60191, 39.), (-74.03180, 40.61076, 11.), 34, 81, 211, .51, 1298, silver)
flyovers()
box(stripe, 0, 0, .68, 4.6, 1.96, 1.2)
box(dark, -.18, 0, 1.49, 2.8, 1.77, .63)
box(stripe, -.18, 0, 1.83, 2.68, 1.73, .1)
for s in sides:
    box(lamp, 2.31, s*.6, .76, .12, .48, .33)
    box(red, -2.31, s*.6, .76, .12, .48, .33)
mesh("Sedan")

bpy.ops.export_scene.gltf(filepath="models/nyc/landmarks.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Landmark kit:", len(objects), "objects;", sum(len(o.data.vertices) for o in objects), "vertices")

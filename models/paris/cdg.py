"""Append to the NYC Blender primitives as described in CDG.md."""
import json
from math import atan2, sqrt

aluminium = paint("Pearl aluminium", "e6e5dc", .19)
zinc = paint("Zinc", "9eaeb7", .26)
concrete = paint("Board formed concrete", "c4bdad")
slate = paint("Graphite", "434e57", .12)
glass = paint("Reflecting sky", "598797", .28)
blue = paint("Curtain wall", "244961", .25)
sun = paint("Departures", "ffd28a", light=1.6)
red = paint("Obstruction", "ff382a", light=5)
ivory = paint("Rib", "faf9ef")
lintel = paint("Airside blue", "274e88")

# Survey grid aligned to the principal concourses. Rotate once on output.
heading = radians(-5)
bounds = []


def rotate(x, y, angle):
    return x*cos(angle)-y*sin(angle), x*sin(angle)+y*cos(angle)


def reserve(x, y, width, depth, height, angle=0):
    east, south = rotate(x, y, heading)
    bounds.append([round(v, 2) for v in (east, south, width, depth, height)]
                  + [round(angle+heading, 6)])


def finish(name):
    points[:] = [(*rotate(x, y, heading), h) for x, y, h in points]
    mesh(name)


def path(a, b, count):
    return [a+(b-a)*i/count for i in range(count+1)]


def hall(track, eaves, crown, metal=aluminium, skylight=glass):
    """Sweep a barrel vault with changing plan curvature and span."""
    # Stations are centre points with half-width; construct the transverse
    # vector from both neighbouring stations so the ribs follow the curve.
    sections = []
    for i, (x, y, radius) in enumerate(track):
        a = track[max(0, i-1)]
        b = track[min(len(track)-1, i+1)]
        angle = atan2(b[1]-a[1], b[0]-a[0])
        sections.append((Vector((x, y, 0)), Vector((-sin(angle), cos(angle), 0)), radius))

    def shell(offset, height):
        return [p+n*(w*offset)+Z*height for p, n, w in sections]

    def strip(m, a, b, thickness):
        loft(m, [[u, v, v-Z*thickness, u-Z*thickness] for u, v in zip(a, b)])

    strip(concrete, shell(-.93, 4), shell(.93, 4), 4)
    strip(blue, shell(-1, eaves), shell(1, eaves), eaves-4)
    strip(zinc, shell(-1.025, 5), shell(1.025, 5), 1.15)
    strip(slate, shell(-1.055, eaves), shell(1.055, eaves), 1)
    for i, ((p, n, w), (q, m, d)) in enumerate(zip(sections, sections[1:])):
        center = (p+q)/2
        reserve(center.x, center.y, (q-p).length+1, w+d, eaves+crown,
                atan2(q.y-p.y, q.x-p.x))
        for s in sides:
            foot = p+n*(s*w)
            beam(aluminium, foot+Z*4, foot+Z*eaves, 1, 1)
            if i % 4 != 2:
                end = q+m*(s*d)
                beam(sun, foot+n*(s*.15)+Z*7, foot+n*(s*.15)+Z*7+(end-foot)*.51, .42, 1.3)

    # Separate longitudinal roof bands, with a glazed clerestory down the crown.
    def arch(t):
        return eaves+crown*(1-(t/1.055)**2)

    steps = [-1.055, -.84, -.58, -.32, -.13, .13, .32, .58, .84, 1.055]
    for a, b in zip(steps, steps[1:]):
        strip(skylight if a == -.13 else metal, shell(a, arch(a)), shell(b, arch(b)), .95)
    for p, n, width in (sections[0], sections[-1]):
        loft(glass, [[p+n*(t*width)+Z*arch(t)+n.cross(Z)*dx for t in steps]
                     for dx in (-.35, .35)])
        for t in steps[1:-1]:
            base = p+n*(t*width)
            beam(ivory, base+Z*4, base+Z*arch(t), 1, 1)
    for p, n, width in sections[::2]:
        loft(ivory, [[p+n*(t*width)+Z*(arch(t)+dz)+n.cross(Z)*dx
                      for dx, dz in [(-.48, -.6), (.48, -.6), (.48, .48), (-.48, .48)]]
                     for t in steps])


def straight(x, y, w, d, h, rise, vertical=False, **materials):
    if vertical:
        stations = [(x, v, w/2) for v in path(y-d/2, y+d/2, max(4, round(d/14)))]
    else:
        stations = [(u, y, d/2) for u in path(x-w/2, x+w/2, max(4, round(w/14)))]
    hall(stations, h, rise, **materials)


def block(x, y, w, d, h, roof=zinc):
    reserve(x, y, w, d, h)
    box(concrete, x, y, (h-1)/2, w, d, h-1)
    box(blue, x, y, h-3.1, w+.6, d+.6, 3.8)
    box(roof, x, y, h-.6, w+2, d+2, 1.2)


def drums(x, y, layers):
    for material, z, top, r, r_top in layers:
        loft(material, [ring(x, y, z, r, r, 32), ring(x, y, top, r_top, r_top, 32)])


def terminal_one():
    x, y = -1780, -1310
    # Stacked parking decks around the open central lightwell.
    def circle(radius, height):
        return ring(x, y, height, radius, radius, 72)

    def annulus(material, inside, outside, bottom, top):
        sections = list(zip(circle(inside, bottom), circle(outside, bottom),
                            circle(outside, top), circle(inside, top)))
        loft(material, sections+[sections[0]])

    annulus(blue, 28, 87, 0, 29)
    for z in (4, 10, 16, 21, 25, 29):
        annulus(concrete, 26, 94, z-1.6, z)
    annulus(slate, 30, 92, 29, 29.2)
    for r in (42, 67, 88):
        annulus(aluminium, r, r+.4, 29.2, 29.36)
    for i in range(72):
        a = tau*i/72
        u = Vector((cos(a), sin(a), 0))
        c = Vector((x, y, 0))
        beam(concrete, c+89*u, c+92*u+29*Z, 1.6, 1.6)
        if i % 2:
            p = c+87*u+13*Z
            beam(sun, p-u.cross(Z)*3, p+u.cross(Z)*3, .7, 1.8)
        if i % 9 == 0:
            reserve(x+57*u.x, y+57*u.y, 74, 65, 29, a)
            tube(glass, c-30*u+Z*5, c+30*u+Z*23, 2.4, n=10)
        if i % 3 == 0:
            beam(ivory, c+31*u+29.7*Z, c+39*u+29.7*Z, 4, 1)
    # Elevated vehicle access loop and the two south ramps.
    annulus(slate, 100, 111, 9, 10)
    for r in (100, 111):
        annulus(concrete, r, r+.8, 9, 11)
    for a in range(0, 360, 15):
        u, v = rotate(105, 0, radians(a))
        tube(concrete, (x+u, y+v, 0), (x+u, y+v, 9), 1.25)
    for s in sides:
        beam(slate, (x+s*95, y+46, 9.5), (x+s*30, y+215, .4), 11, 1)
    finish("Terminal1")

    # Fan-shaped gate houses; pedestrian links to the drum are underground.
    for i, label in enumerate("ZYXWVUT"):
        a = -pi/2+(i-3)*tau/9
        u = Vector((cos(a), sin(a), 0))
        normal = u.cross(Z)
        p = Vector((x, y, 0))+u*237
        reserve(p.x, p.y, 50, 67, 14, a)
        for material, base, top, scale in [(concrete, 0, 4, .94), (blue, 4, 12, 1),
                                             (aluminium, 12, 14, 1.06)]:
            loft(material, [[p+u*(v*scale)+normal*(w*scale)+Z*z
                             for v, w in [(-24, -20), (-24, 20), (22, 38), (22, -38)]]
                            for z in (base, top)])
        beam(zinc, p-u*36+Z*6, p+Z*6, 13, 12)
        for offset in range(-27, 28, 9):
            b = p+u*22.2+normal*offset
            beam(ivory, b, b+12*Z, .8, .8)
            beam(sun, b+8*Z, b+8*Z+normal*5, .6, 1)
        for s in sides:
            beam(glass, p+normal*8*s+Z*14, p+normal*8*s+u*18+Z*14, 6, 1.6)
        finish("Satellite"+label)
    hall([(-1631, -1465, 28), (-1593, -1412, 32), (-1562, -1365, 36),
          (-1538, -1322, 28), (-1539, -1278, 18), (-1550, -1203, 17)], 13, 4)
    hall([(-1770, -1531, 5), (-1705, -1508, 5), (-1641, -1485, 5)], 7, 1)
    finish("SatelliteGallery")


def terminal_two():
    for name, x, s in [("A", -437, 1), ("B", -437, -1), ("C", -41, 1), ("D", -41, -1)]:
        hall([(x+147*t, 32+s*(110-37*t*t), 36) for t in path(-1, 1, 26)], 13, 5, concrete)
        for dx in (-100, -50, 0, 50, 100):
            block(x+dx, 32+s*(153-37*(dx/147)**2), 14, 26, 11, aluminium)
        finish("Terminal2"+name)
    drums(-642, 136, [(concrete, 0, 5, 25, 26), (glass, 5, 12, 26, 28),
                      (aluminium, 12, 14, 29, 29), (zinc, 14, 16, 18, 12)])
    reserve(-642, 136, 55, 55, 16)
    block(-579, 130, 89, 15, 8)
    block(-210, 135, 80, 72, 10)
    for s in sides:
        block(-220, 32+s*54, 150, 25, 10)
        hall([(245+205*t, 32+s*(37+23*t*t), 11) for t in path(-1, 1, 14)], 10, 2)
    finish("Terminal2Gallery")

    for name, s in [("E", 1), ("F", -1)]:
        hall([(685+230*t, 37+s*(112-38*t*t), 36) for t in path(-1, 1, 36)], 14, 9)
        finish("Terminal2"+name)
    for s in sides:
        hall([(685+s*(141+23*t), -89-148*t, 6+18*sqrt(1-t*t))
              for t in path(0, 1, 16)], 12, 9, glass, zinc)
    finish("Terminal2FFingers")
    block(685, 230, 177, 82, 13)
    hall([(710+317*t, 295+36*t*t, 26) for t in path(-1, 1, 48)], 14, 10, aluminium, glass)
    finish("PortesK")
    hall([(913+330*t, -47+75*t-36*t*t, 11) for t in path(0, 1, 12)], 9, 1)
    for name, x, y in [("L", 1265, 82), ("M", 1696, 93)]:
        straight(x, y, 46, 762, 14, 5, True, metal=zinc)
        straight(x-27, y-38, 118, 150, 15, 8, True)
        for s in sides:
            for j in range(9):
                block(x+28*s, y-340+j*84, 18, 19, 11, aluminium)
            for offset in (-265, 222):
                box(glass, x+14*s, y+offset, 18, 4, 158, 1)
        finish("Portes"+name)
    straight(2531, 69, 150, 59, 9, 3)
    for x in (2405, 2606):
        block(x, 161, 17, 91, 7)
    block(2506, 116, 209, 11, 7)
    finish("Terminal2G")

    # Station roof and open-deck garages between the facing check-in halls.
    straight(244, 34, 96, 188, 15, 10, True, metal=glass, skylight=aluminium)
    # Tapered hotel above the station.
    for h, top, w, d, material in [(18, 33, 72, 96, blue), (33, 34, 75, 99, zinc),
                                    (34, 37, 43, 62, slate)]:
        loft(material, [[(244+i*w/2, 34+j*d/2, z) for i, j in
                         [(-1, 0), (-.6, -1), (.6, -1), (1, 0), (.6, 1), (-.6, 1)]]
                        for z in (h, top)])
    reserve(244, 34, 72, 96, 37)
    for s in sides:
        for i in range(-4, 5):
            for h in (23, 27, 31):
                box(sun if (i+h) % 4 == 0 else glass, 244+i*4.5, 34+s*48, h, 3.2, 1, 2)
    for x in (-437, -41, 685):
        block(x, 32, 189, 79, 10, slate)
        for i in range(-15, 16):
            for y in (5, 30, 56):
                box(concrete, x+i*6, y, 10.1, .32, 15, .2)
                if (i+y) % 4:
                    box([zinc, ivory, blue][i % 3], x+i*6+2.6, y, 10.6, 2, 4.5, 1.2)
    finish("GareTGV")


def tower(name, x, y, h, r):
    reserve(x, y, 3.8*r, 3.8*r, h)
    drums(x, y, [(concrete, 0, h-15, r, r*.84), (zinc, h-15, h-8, r*.84, r*1.65),
                 (slate, h-8, h-6, r*1.8, r*1.8), (glass, h-6, h-1, r*1.56, r*1.84),
                 (ivory, h-1, h, r*2, r*2), (slate, h, h+2, r, r)])
    for i in range(16):
        a = i*tau/16
        b = Vector((x, y, h-6))
        v = Vector((r*cos(a), r*sin(a), 0))
        tube(slate, b+v*1.56, b+v*1.84+Z*5, .24)
        if i % 4 == 0:
            tube(red, b+v*1.76+Z*6, b+v*1.76+Z*7, .6)
    tube(slate, (x, y, h), (x, y, h+8), .45)
    tube(red, (x, y, h+8), (x, y, h+9), .65)
    finish("Tour"+name)


def freight():
    # Oblique shed in the north maintenance area.
    a = radians(-27)
    reserve(-238, -1518, 38, 122, 12, a)
    for m, bottom, top, w in [(concrete, 0, 10, 38), (zinc, 10, 12, 40)]:
        loft(m, [[(x-238, y-1518, z) for i in sides for j in (-i, i)
                  for x, y in [rotate(i*w/2, j*61, a)]] for z in (bottom, top)])
    for x, y, w, d, h in [(-3250, -1338, 108, 99, 20), (-1916, 68, 242, 110, 19),
                          (-1605, 18, 216, 226, 28), (-1235, 17, 135, 142, 23),
                          (-1918, 230, 279, 80, 16), (-2427, 173, 289, 73, 16),
                          (1422, -747, 170, 72, 15), (2052, -646, 115, 90, 14),
                          (2500, -1388, 81, 80, 16), (2487, -1110, 85, 75, 15)]:
        block(x, y, w, d, h, zinc)
        for i in path(-w*.4, w*.4, round(w/20)):
            box(aluminium, x+i, y, h+.65, 4, d*.83, 1.4)
            for s in sides:
                box(slate, x+i, y+s*d/2, h*.37, 16, 1, h*.74)
                box(zinc, x+i, y+s*(d/2+.5), h*.33, 14, .3, h*.66)
                box(lintel, x+i, y+s*(d/2+.7), h*.47, 14, .4, 1.5)
                box(sun, x+i, y+s*(d/2+.7), h*.75, 4, .6, .7)
    finish("Maintenance")


terminal_one()
terminal_two()
straight(-548, -1177, 90, 81, 9, 3)
straight(-553, -1007, 98, 137, 9, 3, True)
block(-531, -916, 56, 49, 8)
block(-617, -1015, 24, 202, 7)
finish("Terminal3")
block(624, -1294, 56, 54, 7)
block(775, -1321, 242, 30, 7)
finish("NorthGates")
tower("Nord", -1321, -1465, 90, 6.5)
tower("Centrale", -1386, -755, 75, 9)
tower("Sud", 424, 110, 80, 6)
tower("Est", 2182, -19, 60, 5)
freight()
bpy.ops.export_scene.gltf(filepath="models/paris/cdg.glb", use_selection=True,
                          export_animations=False)
with open("models/paris/cdg_bounds.json", "w") as f:
    json.dump(bounds, f, separators=(",", ":"))
    f.write("\n")
print("CDG:", len(objects), "objects;", len(bounds), "bounds;",
      sum(len(obj.data.vertices) for obj in objects), "vertices")

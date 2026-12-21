# Blender MCP payload. See README for the shared mesh and road builders.
from math import copysign

veil = paint("Pearl membrane", "e7e9ef", .14)
aluminium = paint("Roof structure", "a6b0bd", .32)
fabric = paint("Shaded pleats", "c6cfd9")
turf = [paint("Ryegrass", "539447"), paint("Mown stripe", "67a954")]
seats = [paint("Upper tier", "868e9c"), paint("Lower tier", "576779")]
ochre = paint("Cape limewash", "e2ac53")
slate = paint("Slate", "54545a")
masonry = paint("Rubble stone", "897560")
parade = paint("Parade ground", "c1aa89")
blue = paint("Reflecting pool", "3ea3b8")
moat = paint("Moat", "486f69")
scarlet = paint("Cableway band", "d12819")


def stadium():
    # A saddle-shaped fabric envelope, three open seating tiers and a
    # rounded rectangular oculus. Each bay is a closed four-sided loft.
    def oval(i, w, d, z, wave=0, power=1):
        angle = tau*i/96
        a, b = cos(angle), sin(angle)
        return Vector((w*copysign(abs(a)**power, a), d*copysign(abs(b)**power, b),
                       z+wave*cos(2*angle)))

    for i in range(96):
        def section(j):
            return [oval(j, 109, 119, 1), oval(j, 130, 141, 45, 7),
                    oval(j, 124, 135, 44, 7), oval(j, 97, 108, 1)]
        loft(veil if i % 2 else fabric, [section(i), section(i+1)])

        def canopy(j):
            return [oval(j, 130, 141, 45, 7), oval(j, 131, 142, 49, 7),
                    oval(j, 46, 74, 46, 6, .59), oval(j, 46, 74, 43, 6, .59)]
        loft(veil, [canopy(i), canopy(i+1)])
        beam(aluminium, canopy(i)[1], canopy(i)[2], .84, .8)
        beam(aluminium, canopy(i)[1], canopy(i+1)[1], 1.8, 1)
        beam(trim, canopy(i)[2], canopy(i+1)[2], 1.5, 1.3)
        beam(dark, canopy(i)[3], canopy(i+1)[3], 1.5, 1.7)
        if i % 3 == 0:
            beam(trim, section(i)[0], section(i)[1], 1.25, 1.1)
        for tier in range(3):
            def bench(j):
                w, d, z = 42+tier*19, 62+tier*16, 1.5+tier*11
                return [oval(j, w, d, z, power=.63), oval(j, w+18, d+15, z+9, power=.63),
                        oval(j, w+18, d+15, z-1, power=.63), oval(j, w, d, z-1, power=.63)]
            loft(trim if i % 8 == 0 else seats[tier % 2], [bench(i), bench(i+1)])
    tube(concrete, (0, 0, -6), (0, 0, .7), 129, n=96)
    tube(turf[0], (0, 0, .65), (0, 0, 1), 74, n=64)
    for i in range(10):
        box(turf[i % 2], 0, (i-4.5)*10.5, 1, 68, 10.5, .15)
    for s in sides:
        for y in (52.5, 36):
            box(trim, 0, s*y, 1.2, 68 if y > 40 else 40, .37, .1)
        for x in sides:
            box(trim, x*20, s*44.25, 1.2, .37, 16.5, .1)
            box(trim, x*3.66, s*52.5, 2.4, .25, .25, 2.45)
        box(trim, 0, s*52.5, 3.6, 7.5, .25, .25)
        box(trim, s*34, 0, 1.2, .37, 105, .1)
    box(trim, 0, 0, 1.2, 68, .37, .1)
    circle = ring(0, 0, 1.2, 9.15, 9.15)
    for a, b in zip(circle, circle[1:]+circle[:1]):
        beam(trim, a, b, .34, .1)
    mesh("DHLStadium", site=0)


def castle():
    # Pentagonal enceinte and five arrowhead bastions traced in the same
    # metre frame as the survey. Keep the two inner courts open.
    bastions = [[(-44, 60), (-36, 100), (-2, 78), (-5, 64)],
                [(63, 62), (104, 67), (94, 25), (80, 25)],
                [(98, -40), (115, -79), (73, -81), (67, -67)],
                [(12, -105), (-19, -133), (-33, -94), (-23, -84)],
                [(-76, -44), (-112, -23), (-79, 4), (-67, -3)]]
    corners = [Vector((x, y, 0)) for x, y in
               [(-36, 60), (73, 52), (80, -58), (-13, -95), (-76, -22)]]
    loft(parade, [[p+Z*z for p in corners] for z in (-5, .7)])
    for i, wing in enumerate(bastions):
        start, end = corners[i-1], corners[i]
        axis = (end-start).normalized()
        inside = axis.cross(Z)
        for z, w, h, color in [(3, 18, 12, masonry), (9, 17, .7, trim), (10, 3, 2, masonry)]:
            p = Z*z - (inside*7 if z == 10 else Vector())
            beam(color, start+p, end+p, w, h)
        loft(masonry, [[(x, y, z) for x, y in wing] for z in (-5, 10)])
        loft(turf[0], [[(x, y, z) for x, y in wing] for z in (9.9, 10.2)])
        for a, b in zip(wing, wing[1:]):
            beam(masonry, (*a, 11), (*b, 11), 2.2, 2.3)
            beam(trim, (*a, 12.2), (*b, 12.2), 2.4, .4)
        for p in wing[:3]:
            tube(ochre, (*p, 10), (*p, 13), 1.7)
            tube(slate, (*p, 13), (*p, 14), 2, .2)

    def range_house(a, b):
        axis = (b-a).normalized()
        side = axis.cross(Z)
        beam(ochre, a+Z*5, b+Z*5, 12, 10)
        loft(slate, [[p+Z*10+side*7, p+Z*14, p+Z*10-side*7] for p in (a, b)])
        for s in sides:
            for j in range(3, int((b-a).length)-1, 5):
                p = a+axis*j+side*6*s
                for z in (3, 7.6):
                    beam(dark, p+Z*z-axis, p+Z*z+axis, .28, 2.7)
                box(trim, *(p+Z*5.2+side*s), .7, .7, 10.4)

    for i, b in enumerate(corners):
        a = corners[i-1]
        normal = (b-a).normalized().cross(Z)
        range_house(a+normal*14, b+normal*14)
    range_house(Vector((-38, 22, 0)), Vector((65, -32, 0)))
    # Gatehouse, bell turret and dolphin pool.
    gate = corners[-1].lerp(corners[-2], .5)
    box(ochre, *gate.xy, 7, 19, 18, 14)
    box(trim, *gate.xy, 14, 20, 19, 1)
    box(ochre, *gate.xy, 17, 7, 7, 6)
    box(dark, *gate.xy, 18, 7.2, 4, 3)
    tube(slate, gate+Z*20, gate+Z*24, 6, .6, 8)
    beam(trim, (-7, 28, 1), (10, 20, 1), 19, .6)
    beam(blue, (-6, 27.5, 1.4), (9, 20.5, 1.4), 16, .3)
    ditch = [(-65, -126), (-129, -131), (-116, -67), (-166, -24),
             (-93, 36), (-78, 89)]
    for a, b in zip(ditch, ditch[1:]):
        beam(masonry, (*a, 0), (*b, 0), 17, .7)
        beam(moat, (*a, .4), (*b, .4), 14, .2)
        tube(moat, (*a, 0), (*a, .51), 7)
    mesh("CastleOfGoodHope", site=1,
         perimeter=[v for wing in bastions for point in wing for v in point])


def cableway():
    for index, name in enumerate(["UpperStation", "LowerStation"], 2):
        box(masonry, 0, 0, -18, 22, 19, 39)
        box(stone, 0, 0, 2, 27, 21, 1)
        box(glass, 0, 0, 6, 20, 18, 7)
        box(trim, 0, 0, 10.25, 26, 20, 1.5)
        for s in sides:
            box(dark, s*10, 0, 6, .4, 15, 7)
            for x in range(-10, 11, 4):
                box(trim, x, s*9, 6, .55, .55, 7)
            for x in (-7, 0, 7):
                box(stone, x, s*9.5, -12, 1.4, 1, 28)
            box(scarlet, 0, s*9.55, 2.5, 23, .6, .6)
        tower = -7 if index == 2 else 7
        tube(stone, (tower, 0, 10.5), (tower, 0, 17), 6.8, n=24)
        tube(glass, (tower, 0, 14), (tower, 0, 16.7), 7, n=24)
        tube(slate, (tower, 0, 17), (tower, 0, 18), 7.4, n=24)
        mesh(name, site=index)
    for s in sides:
        for i in range(40):
            def at(k):
                t = k/40
                return Vector((1000*t, s*4.5, -96*t*(1-t)))
            tube(dark, at(i), at(i+1), .16)
    mesh("Cable")
    for h, top, r, material in [(-1.9, -1.65, 2.5, dark), (-1.65, -.6, 2.8, scarlet),
                                (-.6, 1.25, 2.8, glass), (1.25, 1.58, 2.9, trim)]:
        tube(material, (0, 0, h), (0, 0, top), r, n=24)
    for p in ring(0, 0, 0, 2.8, 2.8, 16):
        tube(trim, Vector(p)-.65*Z, Vector(p)+1.3*Z, .08)
    for s in sides:
        beam(dark, (s*1.65, 0, 1.5), (s*.45, 0, 4), .21, .21)
    beam(rail, (-1.6, 0, 5.2), (1.6, 0, 2.8), .53, .42)
    mesh("Cabin")


def freeway():
    def project(lon, lat):
        x, y = bridges[0][:2]
        k = 8117*4096/tau
        return Vector((radians(lon-x)*k, (asinh(tan(radians(y))) - asinh(tan(radians(lat))))*k, 0))

    for spans, name in [(bridges[:16], "ForeshoreEast"), (bridges[16:], "ForeshoreWest")]:
        route = []
        for lon, lat, east, south, width in spans:
            a, b = project(lon, lat), project(east, south)
            n = max(1, round((b-a).length/50))
            route.extend(a.lerp(b, i/n) for i in range(n))
        route.append(b)
        first, last = route[0].copy(), route[-1].copy()
        for p in route:
            p.z = min(23, 4.12+min((p-first).length, (p-last).length)*.04)
        for a, b in zip(route, route[1:]):
            n = max(1, round((b-a).length/12))
            for s in sides:
                offset = Z.cross(b-a).normalized()*s*1.775 + Z*.06
                for i in range(n):
                    beam(trim, a.lerp(b, i/n)+offset, a.lerp(b, (i+.44)/n)+offset, .19, .09)
        deck(route, width, name)


stadium()
castle()
cableway()
freeway()
bpy.ops.export_scene.gltf(filepath="models/cape/landmarks.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Cape kit:", len(objects), "objects;", sum(len(o.data.vertices) for o in objects), "vertices")

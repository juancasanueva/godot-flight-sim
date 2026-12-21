# Blender MCP payload, following the shared NYC mesh primitives (see README).
stone = paint("Soapstone", "d5d9cd")
trim = paint("Sunlit facets", "e8eada")
shadow = paint("Fold shadows", "a6b0a7")
granite = paint("Pedestal", "797571")
rail = paint("Inox", "8ca0a6", .33)
dark = paint("Recess", "263740")
glass = paint("Panoramic glazing", "346178", .22)
gold = paint("Cable car yellow", "ffc330")
lamp = paint("Warm white", "ffd592", light=5)
red = paint("Warning", "ff3326", light=6)
green = paint("Starboard", "25ff97", light=5)


def christ():
    # Summit belvedere, octagonal chapel and 8 m stepped plinth. Front = south
    # before the entire monument is rotated towards Guanabara Bay.
    tube(granite, (0, 0, -13), (0, 0, .35), 8, 10.5, 24)
    tube(shadow, (0, 0, .35), (0, 0, .65), 10.7, n=24)
    for i in range(24):
        a, b = [Vector((10.4*cos(j*pi/12), 10.4*sin(j*pi/12), .6)) for j in (i, i+1)]
        if a.y < 9 or a.x > 4:
            tube(rail, a, a+Z, .08)
            tube(rail, a+Z, b+Z, .09)
    for i in range(14):
        box(granite if i % 2 else shadow, 0, 9.5+i*.58, -4.4-i*.12, 8, .6, 10-i*.24)
    for h, top, r, r2, material in [
            (.6, 1, 7.6, 7.4, granite), (1, 1.45, 7, 6.8, shadow),
            (1.45, 6.6, 6.45, 5.85, granite), (6.6, 7, 6, 6.1, shadow),
            (7, 7.7, 5.84, 5.4, granite), (7.7, 8, 5.4, 5.4, stone)]:
        loft(material, [ring(0, 0, z, r, r, 8, pi/8) for z, r in [(h, r), (top, r2)]])
    box(dark, 0, 5.85, 2.92, 1.85, .42, 3.25)
    for s in sides:
        for x in (2.35, 3.8):
            beam(shadow, (x*s, 5.8, 1.45), (.9*x*s, 5.32, 6.65), .35, .39)
    box(trim, 0, 5.7, 5.62, .13, .17, 1.16)
    box(trim, 0, 5.7, 5.82, .8, .17, .14)
    # Fluted mantle and overlapping front panels flare into a long hem.
    loft(stone, [ring(0, y, h, w, d, 66, twist, folds) for h, w, d, y, twist, folds in [
        (8, 4.65, 3.46, -.2, -.15, .076), (9.5, 4.4, 3.23, -.2, -.1, .088),
        (16, 3.5, 2.65, -.22, 0, .078), (23, 3.04, 2.2, -.17, .09, .052),
        (28, 3.46, 2.26, 0, .14, .035), (31, 4.15, 2, 0, .16, .025),
        (32.6, 2, 1.63, 0, .1, .025)]])
    for s in sides:
        loft(trim, [[(s*(x+i*w), y+j*.18, h) for i in sides for j in (-i, i)]
                    for x, y, h, w in [(1.74, 2.63, 8, 1.03), (1.49, 2.07, 16, .7),
                                        (1.08, 1.94, 24, .45), (1.8, 1.9, 29, .38),
                                        (1.35, 1.35, 32.2, .44)]])
        # Sectional sleeves: the underside falls into deep triangular drapes
        # while the top and the wrists remain almost horizontal.
        loft(stone, [[(s*x, y*d, top-f*(top-low)) for y, f in
                      [(0, 0), (.72, .07), (1, .24), (.76, .68), (.22, 1),
                       (-.45, .95), (-.95, .63), (-1, .22), (-.74, .05)]]
                     for x, low, top, d in [(1.5, 20, 32.65, 1.92), (3.4, 23, 32.36, 1.88),
                         (5, 25.76, 32.11, 1.76), (8.5, 27.1, 31.97, 1.34),
                         (11.26, 27.76, 31.94, 1.02), (11.6, 30.51, 31.91, .78)]])
        for x in (4.8, 7.3, 10.6):
            tube(trim, (s*x, 1.89-.092*x, 31.4), (s*(x-.85), .57, 24+x*.32), .14, .29)
        # Wrists, palms, separated fingers and upright thumbs.
        tube(trim, (s*11.3, 0, 31.24), (s*12.98, 0, 31.24), .56, .61, 10)
        for i, length in enumerate((.76, .98, 1.02, .87)):
            z = 30.85+i*.25
            tube(stone, (s*12.83, .12, z), (s*(12.98+length), .24, z-.12), .166, .12)
        tube(stone, (s*12.42, .24, 31.6), (s*12.99, .54, 32.14), .23, .16)
    # Heart relief and collar.
    for s in sides:
        tube(shadow, (s*1.35, 1.41, 32.65), (0, 2.25, 30.4), .19)
        tube(trim, (s*.32, 2.32, 29.3), (0, 2.25, 28.5), .39, .1, 10)
    tube(stone, (0, 0, 31.5), (0, .19, 34.67), 1.55, 1.22, 12)
    loft(shadow, [ring(0, -.26, h, w, d, 32, 0, .045) for h, w, d in [
        (32.3, 1.96, 1.59), (35.4, 1.65, 1.83), (36.8, 1.6, 1.77),
        (37.59, 1.2, 1.31), (38, .56, .7)]])
    loft(stone, [ring(0, y, h, w, d, 16) for h, w, d, y in [
        (33.4, .44, .47, 1.62), (34.55, 1.16, 1.1, .97), (35.99, 1.44, 1.41, .61),
        (37.22, 1.08, 1.24, .54)]])
    for s in sides:
        tube(shadow, (s*1.28, .76, 36.87), (s*1.52, .43, 32.44), .41, .59)
        tube(shadow, (s*.23, 2.06, 35.55), (s*.94, 1.66, 35.7), .079, .13)
        tube(trim, (s*.12, 2.03, 35.83), (s*1.05, 1.58, 36.06), .16, .12)
        tube(shadow, (s*.1, 2.09, 34.61), (s*.53, 1.99, 34.43), .095, .063)
    tube(trim, (0, 2.01, 35.91), (0, 2.34, 34.94), .13, .26)
    mesh("CristoRedentor", site=0)


def cableway():
    for index, name in enumerate(["Sugarloaf", "UrcaEast", "UrcaWest", "PraiaVermelha"], 1):
        box(granite, 0, 0, -10, 22, 14, 24)
        box(stone, 0, 0, 2.3, 26, 18, .65)
        box(glass, 0, 0, 6.4, 20, 14, 7.8)
        box(trim, 0, 0, 10.7, 24, 16, .95)
        for s in sides:
            for x in range(-10, 11, 4):
                box(stone, x, s*7, 6.43, .46, .52, 7.85)
            for x in (-10, 10):
                box(dark, x, s*3, 6.2, .31, 4.16, 7.27)
        mesh(name, site=index)
    for s in sides:
        for i in range(20):
            def at(k):
                t = k/20
                return Vector((500*t, s*3, -64*t*(1-t)))
            tube(dark, at(i), at(i+1), .16)
    mesh("Cable")
    for h, top, size, material in [(-1.5, -.8, 2, gold), (-.8, 1, 2, glass), (1, 1.35, 2.05, trim)]:
        loft(material, [ring(0, 0, z, 3.35, size, 12) for z in (h, top)])
    for p in ring(0, 0, 0, 3.35, 2, 12):
        tube(trim, Vector(p)-Z, Vector(p)+Z, .088)
    for s in sides:
        beam(dark, (s*1.58, 0, 1.29), (s*.38, 0, 4), .23, .22)
    box(rail, 0, 0, 4, 2.5, .42, .49)
    mesh("Bondinho")


def project(lon, lat, height=0):
    # Local coordinates relative to the Rio end of the crossing.
    x, y = bridges[0][:2]
    k = 9012*4096/tau
    return Vector((radians(lon-x)*k, (asinh(tan(radians(y))) - asinh(tan(radians(lat))))*k, height))


road = paint("Hot mix", "585756")
concrete = paint("Concrete", "b3b0a7")
girder = paint("Blue steel", "577189", .23)


def deck(path, width, name, main=False):
    lamps = []
    piers = []
    for i, (a, b) in enumerate(zip(path, path[1:])):
        axis = (b-a).normalized()
        side = Z.cross(axis).normalized()
        half = width/2
        long_span = (b-a).length > 150
        beam(road, a-Z-axis*.94, b-Z+axis*.94, width, 2)
        for s in sides:
            curb = side*s*(half-.24)+Z*.48
            beam(concrete, a+curb-axis, b+curb+axis, .48, 1)
            offset = s*side*half*.51
            depth = 5.2 if long_span else 2.45
            base = offset-Z*(1.9+depth/2)
            beam(girder if long_span else concrete, a+base-axis, b+base+axis, half*.67, depth)
            if main:
                for x in (4, 7.5, 11):
                    p = s*side*x + Z*.07
                    beam(trim, a+p, a.lerp(b, .44)+p, .16, .08)
        if main:
            beam(concrete, a+Z*.46-axis, b+Z*.46+axis, .56, 1.07)
        if main or a.z > 8:
            piers.append(a)
            if main:
                box(concrete, a.x, a.y, .34, 9.4, 9.4, 3.6)
            for s in (sides if main else (0,)):
                top = a+s*side*half*.51
                tube(concrete, (top.x, top.y, -5), top-3*Z, 2.35 if main else 1.5, n=8)
                if main:
                    tube(granite, (top.x, top.y, -3), (top.x, top.y, 3), 4.65, n=10)
                    box(shadow, top.x, top.y, .8, 8.3, 8.3, 1.5)
            beam(concrete, a-side*half*.83-4*Z, a+side*half*.83-4*Z, 5, 2.3)
        count = max(1, round((b-a).length/65))
        for j in range(count):
            pole = a.lerp(b, j/count) + (Vector() if main else side*(half-.25))
            tube(rail, pole, pole+Z*8.6, .24, .135, 4)
            for s in (sides if main else (-1,)):
                p = pole+Z*9+side*2.7*s
                beam(rail, pole+Z*8.5, p, .26, .21)
                lamps.append((lamp, p))
        if long_span:
            for s, signal in [(-1, red), (1, green)]:
                pier = a if s < 0 else b
                for direction in sides:
                    p = pier+side*(half-2)*direction
                    tube(rail, p, p+Z*14, .42, .27)
                    lamps.append((red, p+Z*14))
                    lamps.append((signal, p-Z*2+side*2.2*direction))
    mesh(name, path=[float(v) for p in path for v in p], width=width,
         piers=[float(v) for p in piers for v in p])
    for m, p in lamps:
        box(m, *p, 1.32, 1.2, .61)
    mesh(name+"Lights")


def crossing():
    # Keep one continuous curve through all survey cuts. The high channel has
    # a clear 300 m span, with 200 m side spans and shorter approach viaducts.
    route = []
    for lon, lat, east, south, width in bridges:
        a, b = project(lon, lat), project(east, south)
        axis = (b-a).normalized()
        stops = [a, b]
        if (b-a).length > 4000:
            center = a+axis*(project(-43.15817, -22.870884)-a).dot(axis)
            stops = [a]+[center+axis*k for k in (-350, -150, 150, 350)]+[b]
        for start, end in zip(stops, stops[1:]):
            length = (end-start).length
            count = 1 if 190 < length < 310 and len(stops) > 2 else max(1, round(length/78))
            route.extend(start.lerp(end, i/count) for i in range(count))
    route.append(b)
    for p in route:
        p.z = min(70, 21+max(0, 58-abs(p.x-center.x)*.028), 6+(p-b).length*.032)
    deck(route, bridges[0][4], "RioNiteroi", True)
    # Diverging ramps through the Caju interchange.
    normal = Z.cross(route[1]-route[0]).normalized()
    outbound = [route[0]-7.5*normal] + [project(*p) for p in [
        (-43.21671, -22.88464, 21), (-43.21720, -22.88517, 20),
        (-43.21756, -22.88575, 19), (-43.21789, -22.88656, 17),
        (-43.21805, -22.88744, 14), (-43.21803, -22.88809, 13),
        (-43.21785, -22.88895, 11), (-43.21762, -22.88960, 10),
        (-43.21702, -22.89088, 8), (-43.21645, -22.89221, 6)]]
    inbound = [route[0]+7.5*normal] + [project(*p) for p in [
        (-43.21667, -22.88487, 20), (-43.21695, -22.88529, 19),
        (-43.21715, -22.88570, 18), (-43.21729, -22.88635, 17),
        (-43.21722, -22.88689, 15), (-43.21682, -22.88775, 13),
        (-43.21621, -22.88885, 10), (-43.21568, -22.89000, 7),
        (-43.21517, -22.89102, 3.5)]]
    deck(outbound, 14, "Approaches")
    deck(inbound[::-1], 14, "Inbound")


christ()
cableway()
crossing()
bpy.ops.export_scene.gltf(filepath="models/rio/landmarks.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Rio kit:", len(objects), "objects;", sum(len(o.data.vertices) for o in objects), "vertices")

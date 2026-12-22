# Blender MCP payload, following the shared NYC mesh primitives (see README).
iron = paint("Tour Eiffel brown", "75604c", .22)
rib = paint("Bronze edge", "8c745a", .24)
stone = paint("Lutetian limestone", "dbc9ad")
trim = paint("Travertine", "faedda")
relief = paint("Carved shadow", "ad9679")
slate = paint("Zinc", "596877", .17)
dark = paint("Recess", "2f3442")
glass = paint("Glazing", "78b4b8", .32)
rail = paint("Painted steel", "5a807f", .22)
gilt = paint("Gilding", "ffbd45", .38)
lamp = paint("Amber", "ffc472", light=4)
red = paint("Beacon", "ff3222", light=6)
planks = paint("Bridge planks", "8a7355")
copper = paint("Bridge bronze", "5f8a78", .15)
road = paint("Paving", "5a5756")


def truss(bottom, top, size):
    for i, a in enumerate(bottom):
        b, c, d = bottom[i-1], top[i], top[i-1]
        beam(iron, a, c, size, size)
        beam(iron, a, b, size*.64, size*.64)
        beam(rib, a, d, size*.47, size*.47)
        beam(rib, b, c, size*.47, size*.47)


def eiffel():
    # Height, leg centre and half-width, in metres.
    feet = [(3, 51, 9.5), (15, 45, 9), (28, 39.5, 8), (41, 34, 7),
            (55, 29, 6), (67, 25, 5.7), (79, 21, 5.3), (92, 17.5, 5),
            (104, 14, 4.7), (116, 11.5, 4.5)]
    corners = [(s, j) for s in sides for j in (-s, s)]
    for s, t in corners:
        box(stone, 51*s, 51*t, -5, 23, 23, 19)
        legs = [[((c+i*w)*s, (c+j*w)*t, h) for i, j in corners] for h, c, w in feet]
        for a, b in zip(legs, legs[1:]):
            truss(a, b, 2.15 if a[0][2] < 55 else 1.65)
            beam(iron, a[0], b[2], 1.3, 1.3)
    # Inclined decorative arches tie the feet to the first gallery.
    for normal in (X, Y, -X, -Y):
        across = normal.cross(Z)
        for outer in (0, 3.2):
            curve = []
            for i in range(-16, 17):
                k = pi*i/36
                h = 8+35*cos(k)+outer
                p = normal*(59-.414*h)+across*39*sin(k)+Z*h
                if curve:
                    beam(iron, curve[-1], p, 1.15, 1.32)
                if outer:
                    end = normal*36+across*39*sin(k)+Z*54
                    beam(rib, p, end, .59, .59)
                    beam(iron, p, inner[i+16], .52, .52)
                curve.append(p)
            inner = curve
    mast = [(116, 16), (131, 13), (145, 10.7), (158, 9.3), (171, 8.3),
            (184, 7.4), (197, 6.7), (210, 6.1), (223, 5.5), (236, 5.1),
            (249, 4.7), (262, 4.5), (275, 4.2)]
    rings = [[(i*w, j*w, h) for i, j in corners] for h, w in mast]
    for a, b in zip(rings, rings[1:]):
        truss(a, b, 1.6)
    box(iron, 0, 0, 202, 3, 3, 171)
    decks = [(55, 72), (115, 38), (275, 19)]
    for h, w in decks:
        box(iron, 0, 0, h, w, w, 4.5)
        box(dark, 0, 0, h+4, w-4, w-4, 3.8)
        box(rib, 0, 0, h+6, w-2, w-2, .8)
        for s in sides:
            for i in range(-int(w/2)+3, int(w/2)-1, 3):
                box(rib, i, s*(w/2-2), h+4, .45, .6, 3.6)
                box(rib, s*(w/2-2), i, h+4, .6, .45, 3.6)
    for h, top, a, b, m in [(281, 288, 7, 5, iron), (288, 290, 6, 6, dark),
                            (290, 300, 5, 2, rib), (300, 309, 2, 1.4, trim),
                            (309, 323, 1.2, .75, iron), (323, 330, .7, .5, trim)]:
        tube(m, (0, 0, h), (0, 0, top), a, b, 12)
    mesh("Eiffel", site=0, yaw=45, section=[v for h, c, w in feet+[(h, 0, w) for h, w in mast[1:]]
                                          for v in (float(h), float(c+w))])
    for h, w in decks:
        box(lamp, 0, 0, h+.7, w+.12, w+.12, .56)
    for s, t in corners:
        for h, c, w in feet+[(h, 0, w) for h, w in mast[1:]]:
            box(lamp, s*(c+w), t*(c+w), h, 1.4, 1.4, 1.4)
    box(red, 0, 0, 330, 1.6, 1.6, 1.5)
    mesh("EiffelLights")


def vault(axis, offset, depth, radius, spring, top):
    # Wedge-shaped voussoirs leave actual clear space under both archways.
    side = axis.cross(Z)
    for i in range(18):
        ends = []
        for j in (i, i+1):
            a = pi*j/18
            p = offset+side*(radius*cos(a))
            ends.append([p+axis*x+Z*h for s in sides for x in [s*depth/2]
                         for h in ([spring+radius*sin(a), top] if s < 0 else [top, spring+radius*sin(a)])])
        loft(stone if i % 2 else trim, ends)


def triomphe():
    for s in sides:
        y = 15.75*s
        vault(Y, y*Y, 13.5, 4, 15, 36)
        for t in sides:
            box(stone, t*8, y, 16, 8, 13.5, 40)
            for h, d in [(1, 2), (3, .7), (22, .9), (25, .6)]:
                box(trim, t*8, y, h, 9, 14.5, d)
            box(relief, t*12, y, 12, 1.7, 9, 14)
            box(relief, t*12, y, 29, 1, 10, 5)
            for k in range(-2, 3):
                # Raised stone figures and standards on the four plinths.
                p = Vector((t*13, y+1.6*k, 15-abs(k)*2))
                tube(stone, p-Z*6, p, 1.35, .76)
                tube(trim, p, p+Z*1.1, .73)
                beam(trim, p-Z, p+Y*1.8+Z*2, .57, .57)
    vault(X, Z*0, 24, 9, 20, 36)
    for z, h, w, m in [(36, 1, 25, trim), (38.5, 4, 24, relief), (41.5, 2, 27, trim),
                       (45, 5, 24, stone), (48, 1, 25, trim), (49, 1, 23, slate)]:
        box(m, 0, 0, z, w, w+21, h)
    for s in sides:
        for i in range(-10, 11):
            box(stone, s*12.1, i*2, 38.6, 1, 1.3, 2.8)
            box(trim, s*12.15, i*2, 45, .55, .4, 4.8)
        for i in range(-5, 6):
            box(trim, i*2, s*22.65, 45, .55, .55, 4.8)
    mesh("Triomphe", site=1, yaw=-26)
    for s in sides:
        box(lamp, 0, s*9.1, 19, 24.2, .5, .47)
    mesh("TriompheLights")


def obelisk():
    granite = paint("Aswan rose granite", "c2957c")
    plinth = paint("Grey granite", "87817c")
    carving = paint("Carved granite", "845b49")
    # Height and half-width, including the stepped six-metre pedestal.
    steps = [(-1, 4), (.35, 4), (.35, 3.5), (.7, 3.5), (.7, 3), (1, 3),
             (1, 2.4), (1.4, 2.4), (1.6, 2.1), (5.4, 2.1), (5.6, 2.35),
             (5.85, 2.35), (6, 2), (6, 1.24)]
    shaft = [(6, 1.24), (27.2, .82)]
    cap = [(27.2, .82), (29, .012)]
    for m, profile in [(plinth, steps), (granite, shaft), (gilt, cap)]:
        loft(m, [[(i*w, j*w, h) for i in sides for j in (-i, i)] for h, w in profile])
    for normal in (X, Y, -X, -Y):
        across = normal.cross(Z)
        # Stylized gilt rigging diagrams on the granite pedestal.
        center = normal*2.12 + Z*3.5
        beam(dark, center-across*1.45, center+across*1.45, .08, 2.82)
        for s in sides:
            beam(gilt, center+Z*s*1.27-across*1.3, center+Z*s*1.27+across*1.3, .13, .065)
            beam(gilt, center+Z, center-Z+across*s, .13, .055)
        beam(gilt, center-Z, center+Z, .14, .2)
        # Three columns of incised motifs follow the taper on each face.
        def surface(u, h):
            w = 1.24 - .42*(h-6)/21.2
            return (normal+across*u)*w + Z*h

        for u in (-.87, -.31, .31, .87):
            beam(carving, surface(u, 6.4), surface(u, 26.9), .045, .045)
        for col in (-1, 0, 1):
            u = .58*col
            for row in range(24):
                h = 6.95 + row*.83
                p = surface(u, h)
                if (row+col) % 3 == 0:
                    tube(carving, p-normal*.03, p+normal*.028, .16, n=10)
                    beam(carving, p-Z*.28-across*.17, p-Z*.28+across*.17, .06, .06)
                elif (row+col) % 3 == 1:
                    beam(carving, p-Z*.28, p+Z*.28, .09, .07)
                    beam(carving, p+Z*.08-across*.18, p+Z*.08+across*.18, .07, .07)
                else:
                    for s in sides:
                        beam(carving, p+Z*.22, p-Z*.22+across*s*.17, .075, .075)
    profile = steps + shaft[1:] + cap[1:]
    mesh("Obelisk", site=6, yaw=-26, section=[float(v) for pair in profile for v in pair])


def louvre():
    for x, y, w in [(0, 0, 17.7), (0, 30, 5), (0, -30, 5), (30, 0, 5)]:
        box(trim, x, y, -4, w*2.15, w*2.15, 9)
        tip = Vector((x, y, 1.23*w))
        loft(glass, [[(x+i*r, y+j*r, h) for i in sides for j in (-i, i)]
                     for r, h in [(w, .5), (.08, tip.z)]])
        for n in (X, Y, -X, -Y):
            a = Vector((x, y, .5))+w*(n+n.cross(Z))
            b = a-2*w*n.cross(Z)
            for i in range(12 if w > 10 else 4):
                t = i/(12 if w > 10 else 4)
                for p, q in [(a, b), (b, a)]:
                    beam(trim, p.lerp(q, t), tip.lerp(q, t), .19, .19)
    mesh("Louvre", site=3, yaw=20)


def montparnasse():
    loft(dark, [ring(0, 0, h, 32, 16, 22) for h in (-5, 209)])
    for h in range(4, 210, 4):
        loft(slate, [ring(0, 0, h+z, 32.25, 16.25, 22) for z in (0, .7)])
    mesh("Montparnasse", site=5, yaw=-53)
    for i in range(16):
        box(red, 31*cos(i*pi/8), 15*sin(i*pi/8), 209.4, 1, 1, 1)
    mesh("MontparnasseLights")


def bridge(index, name, arches, m):
    lon, lat, end_lon, end_lat, width = bridges[index][:5]
    rail_only = name in ("Rouelle", "ViaducAusterlitz")
    # The same projection and bank endpoints as the offline survey.
    def mercator(y):
        return asinh(tan(radians(y)))
    length = hypot(radians(end_lon-lon), mercator(end_lat)-mercator(lat))*6437*4096/tau
    half = width/2
    lamps = []
    # Short spans over the narrow arm of the Seine rise less.
    rise = 5*min(1, length/90)
    def height(x):
        return 5+rise*(1-(2*x/length-1)**2)

    def strip(x, end, side, w, z, depth, material):
        a = (x, side, height(x)+z)
        b = (end, side, height(end)+z)
        beam(material, a, b, w, depth)

    for i in range(-1, 13):
        a, b = length*i/12, length*(i+1)/12
        strip(a, b, 0, width, -1, 1.94, m)
        strip(a, b, 0, width-.86, .01, .1, road)
        for s in sides:
            strip(a, b, s*(half-.48), .85, .56, 1.25, trim)
            if width > 6:
                strip(a, b, s*(half-1.6), 2, .08, .3, stone)
            if name == "BirHakeim":
                strip(a, b, s*1.6, 3.2, 7, 1.22, rail)
                box(rail, a, s*2.8, height(a)+3.3, .92, .92, 7)
                strip(a, b, s*2, .35, 7.7, .3, dark)
            if i % 2 == 0:
                x, y, h = a, s*(half-.48), height(a)
                tube(dark, (x, y, h), (x, y, h+5), .21, .14)
                for k in ([-1, 0, 1] if name == "AlexandreIII" else [0]):
                    p = (x+k*.83, y, h+5.6-abs(k)*.47)
                    tube(gilt, (x, y, h+4), p, .14)
                    lamps.append(p)
        if name == "Bercy":
            strip(a, b, 9, 7, 8.4, 1.3, stone)
            strip(a, b, 9, 5, 9.2, .3, dark)
            for y in (6.6, 11.4):
                box(stone, a, y, height(a)+4, 1.5, 1.4, 8)
        if rail_only:
            for y in (-1.6, 1.6):
                strip(a, b, y, .3, .16, .2, dark)
        if name in ("Arts", "Senghor", "Beauvoir"):
            strip(a, b, 0, width-1.6, .08, .12, planks)
        elif width > 6 and name != "BirHakeim" and not rail_only:
            strip(a, (a+b)/2, 0, .22, .09, .04, trim)
    # Widen the navigable arches to clear both scaled river launches.
    fractions = {
        "Iena": [0, .16, .30, .61, .81, 1],
        "Concorde": [0, .20, .39, .68, .84, 1],
        "Royal": [0, .14, .26, .68, .84, 1],
        "NeufNorth": [0, .10, .20, .31, .70, .80, .90, 1],
        "Carrousel": [0, .29, .71, 1],
        "Arts": [0, .15, .30, .44, .61, .78, .89, 1],
        "Change": [0, .17, .80, 1],
        "PontNotreDame": [0, .20, .79, 1],
        "Tournelle": [0, .15, .85, 1],
        "Austerlitz": [0, .14, .28, .47, .66, .83, 1],
        "CharlesDeGaulle": [0, .25, .75, 1],
        "Bercy": [0, .15, .32, .50, .68, .85, 1],
        "Tolbiac": [0, .17, .35, .525, .70, .85, 1],
        "National": [0, .12, .255, .425, .595, .76, .88, 1],
        "Mirabeau": [0, .19, .81, 1],
        "Amont": [0, .20, .455, .70, 1],
    }.get(name, [i/arches for i in range(arches+1)])
    assert len(fractions) == arches+1, name
    piers = [f*length for f in fractions]
    for i, x in enumerate(piers):
        w = 6 if i in (0, arches) else 3.4
        box(stone, x, 0, (height(x)-11)/2, w, width, height(x)+8)
        for s in sides:
            tube(m, (x, s*(half-1), -5), (x, s*(half-1), height(x)), w*.54, w*.49, 10)
            if name == "AlexandreIII":
                y = s*(half-1.9)
                box(stone, x, y, 13, 4.7, 4.7, 18)
                box(trim, x, y, 22, 5.5, 5.5, 1.2)
                tube(gilt, (x, y, 22), (x, y, 27), 1.8, .97)
                for k in sides:
                    tube(gilt, (x, y, 24), (x+k*3, y, 28), 1.4, .26)
    for i in range(arches):
        # Segmental vaults with a contrasting lip.
        for j in range(12):
            ends = []
            for t in (j/12, (j+1)/12):
                x = piers[i]+t*(piers[i+1]-piers[i])
                top = height(x)-1.25
                h = top-1.1-2.8*(2*t-1)**2
                ends.append([(x, s*(half-.13), z) for s in sides
                             for z in ([h, top] if s<0 else [top, h])])
            loft(m, ends)
            for s in sides:
                beam(trim if m==stone else gilt, ends[0][0 if s<0 else 3],
                     ends[1][0 if s<0 else 3], .48, .53)
    if name in ("Senghor", "Beauvoir", "ViaducAusterlitz"):
        # A single steel arch leaps from bank to bank.
        for s in sides:
            y = s*(half-.6)
            bow = [Vector((length*k/24, y, height(length*k/24)+(11 if name == "ViaducAusterlitz" else 3.4)*sin(pi*k/24)-.6)) for k in range(25)]
            for k in range(24):
                beam(m, bow[k], bow[k+1], .7, 1.1)
                if k % 2:
                    beam(m, bow[k], (bow[k].x, y, height(bow[k].x)), .22, .22)
    if name == "Tournelle":
        box(stone, length*.15, half-3, height(length*.15)+7, 3, 3, 15)
        tube(trim, (length*.15, half-3, height(length*.15)+14), (length*.15, half-3, height(length*.15)+19), 1, .4)
    if name == "Mirabeau":
        for i in (1, 2):
            for s in sides:
                tube(copper, (piers[i]-3*(1.5-i)*2, s*(half+1), 2.4), (piers[i], s*(half+.4), 6.4), 1.1, .3)
    if name == "Marie":
        for i in range(1, arches):
            for s in sides:
                plate_at = (piers[i], s*(half+.15), height(piers[i])-4)
                box(dark, *plate_at, 1.5, .3, 2.6)
    mesh(name, bridge=index, length=length, piers=piers)
    for x, y, h in lamps:
        tube(lamp, (x, y, h-.38), (x, y, h+.38), .43)
    mesh(name+"Lights")


def flyover():
    # Selected A1 / Périphérique links at Porte de la Chapelle, relative to
    # (2.3587, 48.9004). Vertical exaggeration clears the mapped surface lanes.
    paths = [[(-87,-2,2), (-47,5,7), (-29,5,10), (-16,2,12), (-2,-3,14),
              (8,-9,15), (22,-24,16), (30,-41,16), (34,-76,14), (26,-110,10),
              (17,-152,5), (14,-226,1)],
             [(125,-104,3), (83,-108,7), (67,-117,9), (54,-127,10), (43,-139,10),
              (32,-157,9), (23,-185,7), (16,-220,4), (13,-259,0)],
             [(-10,-178,0), (-17,-143,5), (-28,-125,9), (-45,-102,11),
              (-74,-85,12), (-101,-80,11), (-153,-84,8), (-228,-84,2), (-268,-77,0)]]
    lamps = []
    for path in paths:
        for i in range(1, len(path)):
            a, b = Vector(path[i-1]), Vector(path[i])
            axis = (b-a).normalized()
            beam(road, a-Z-axis*.85, b-Z+axis*.85, 8.5, 2)
            for s in sides:
                offset = Z*.46+s*axis.cross(Z)*4
                beam(stone, a+offset-axis, b+offset+axis, .44, .9)
            if i % 2:
                tube(stone, (a.x, a.y, -8), a-Z, 1.45)
                p = a+axis.cross(Z)*4
                tube(slate, p, p+Z*6, .18)
                lamps.append(p+Z*6)
    mesh("Flyover", ramps=[[float(v) for p in path for v in p] for path in paths])
    for p in lamps:
        box(lamp, *p, .85, .85, .74)
    mesh("FlyoverLights")


eiffel()
triomphe()
louvre()
montparnasse()
for index, (name, arches, color) in enumerate([
        ("Iena", 5, stone), ("BirHakeim", 3, rail), ("Debilly", 1, rail),
        ("Alma", 2, slate), ("Invalides", 4, stone), ("AlexandreIII", 1, rail),
        ("Concorde", 5, stone), ("Royal", 5, stone), ("NeufSouth", 5, stone),
        ("NeufNorth", 7, stone), ("Carrousel", 3, stone), ("Arts", 7, slate),
        ("Change", 3, stone), ("PontNotreDame", 3, rail), ("Arcole", 1, rail),
        ("SaintMichel", 3, stone), ("PetitPont", 1, stone), ("PontDouble", 1, slate),
        ("Archeveche", 3, stone), ("SaintLouis", 1, slate), ("LouisPhilippe", 2, stone),
        ("Marie", 5, stone), ("SullySouth", 3, rail), ("SullyNorth", 1, rail),
        ("Tournelle", 3, stone), ("Austerlitz", 6, stone), ("CharlesDeGaulle", 3, trim),
        ("Bercy", 6, stone), ("Tolbiac", 6, stone), ("National", 7, stone),
        ("Beauvoir", 1, slate), ("Senghor", 1, slate), ("Grenelle", 6, rail),
        ("Mirabeau", 3, rail), ("Garigliano", 3, slate), ("Rouelle", 4, stone),
        ("Amont", 4, slate), ("Aval", 3, slate), ("ViaducAusterlitz", 1, slate)]):
    bridge(index, name, arches, color)
flyover()
box(trim, 0, 0, .59, 4.3, 1.84, 1.04)
box(dark, -.18, 0, 1.31, 2.8, 1.72, .62)
box(trim, -.18, 0, 1.64, 2.46, 1.68, .1)
for s in sides:
    box(lamp, 2.16, s*.6, .76, .12, .48, .33)
    box(red, -2.16, s*.6, .76, .12, .48, .33)
mesh("Sedan")
obelisk()

bpy.ops.export_scene.gltf(filepath="models/paris/landmarks.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Paris kit:", len(objects), "objects;", sum(len(o.data.vertices) for o in objects), "vertices")

# Blender payload: Midtown and Central Park South. See README.
blue = wall("8b98a2", 4.1, 1.5, .93, .76, .46, "2b4558", "5d7688", 1)
deep = wall("56636d", 4.1, 1.5, .94, .80, .50, "1f3547", "35495a", 1)
pale = wall("d2d6d6", 4.1, 1.5, .88, .62, .40, "36505f", "b7bfc1", 1)
piers = wall("c6b99e", 3.75, 2.7, .50, .60, .10, "1b2228", "6f6a5e", .7)
tan = wall("b3a386", 3.7, 2.6, .46, .56, .08, "1b2228", "847860", .6)
whitebrick = wall("d5d2c6", 3.65, 2.4, .50, .58, .08, "1b2228", "77787a", .7)


def empire_state():
    """Five-storey base, stepped shoulders, sheer shaft and the mooring mast."""
    rise(piers, [(-64, 64, -30, 30, 19), (-53, 53, -27, 27, 75), (-47, 47, -23.5, 23.5, 92),
                 (-38, 38, -22.5, 22.5, 115)], limestone)
    # The shaft is a broad slab with recessed corners.
    for z0, z1, w, d in [(115, 257, 28.5, 20), (257, 292, 26, 18.5), (292, 312, 22.5, 16.5), (312, 321, 20, 14.5)]:
        block(piers, -w, w, -d+4, d-4, z0, z1, True)
        block(piers, -w+7, w-7, -d, d, z0, z1, True)
        for a, b in ((w, d-4), (w-7, d)):
            block(limestone, -a-.3, a+.3, -b-.3, b+.3, z1-1.4, z1+.5)
    # Bright vertical mullions beside the windows of the broad fronts.
    for s in sides:
        for k in range(-6, 7):
            block(chrome, k*3.4-.18, k*3.4+.18, s*20.05, s*20.35, 115, 257)
    block(limestone, -20.6, 20.6, -15.1, 15.1, 321, 323)
    for x0, x1, y0, y1 in ((-20.4, 20.4, -15, -14.7), (-20.4, 20.4, 14.7, 15), (-20.4, -20.1, -15, 15), (20.1, 20.4, -15, 15)):
        block(steel, x0, x1, y0, y1, 323, 325.6)
    block(piers, -13, 13, -10.5, 10.5, 321, 331, True)
    # Winged buttresses climb the glazed mast to the round lantern.
    tube(clear, (0, 0, 331), (0, 0, 368), 6.4, 5.6, 16)
    solid(-7, 7, -7, 7, 331, 382)
    for k in range(4):
        c, s = cos(k*pi/2+pi/4), sin(k*pi/2+pi/4)
        for z, r in ((331, 11), (340, 9.4), (350, 8.2), (360, 7.2)):
            beam(chrome, (c*4, s*4, z+5), (c*r, s*r, z+5), 2.1, 10)
    for z, r, h, m in [(368, 6.9, 1.2, chrome), (369.2, 5.6, 4.4, cool), (373.6, 6.4, 1, chrome), (374.6, 5, 3.4, cool), (378, 5.6, 1, chrome)]:
        tube(m, (0, 0, z), (0, 0, z+h), r, r, 20)
    dome(chrome, 0, 0, 379, 4.8, 4, 20, k=4)
    for z0, z1, r in [(382, 396, 1.9), (396, 414, 1.35), (414, 430, .9), (430, 443, .4)]:
        tube(steel, (0, 0, z0), (0, 0, z1), r, r*.85, 8)
        for k in range(4):
            box(white, 0, 0, z0+(k+.5)*(z1-z0)/4, r*3.4, .4, 1.2)
            box(white, 0, 0, z0+(k+.5)*(z1-z0)/4, .4, r*3.4, 1.2)
    solid(-2, 2, -2, 2, 382, 443)
    tube(beacon, (0, 0, 443), (0, 0, 444.2), .7)
    plant(-60, -54, -20, 20, 19, 4)
    plant(54, 60, -20, 20, 19, 4)
    stand("EmpireState")


def chrysler():
    """White brick shaft, steel eagles and the sunburst crown."""
    rise(whitebrick, [(-28, 28, -29, 29, 14), (-26, 26, -25, 25, 50), (-24, 24, -21, 21, 71), (-20, 20, -19, 19, 92)], terracotta)
    rise(whitebrick, [(-16.4, 16.4, -16.4, 16.4, 186)], None, 92)
    block(whitebrick, -14.2, 14.2, -14.2, 14.2, 186, 206, True)
    # Dark brick between the windows of the central bays, and the hubcap frieze.
    for s in sides:
        for k in (-2, -1, 0, 1, 2):
            block(dark, k*3.6-.35, k*3.6+.35, s*16.5, s*16.75, 96, 184)
            block(dark, s*16.5, s*16.75, k*3.6-.35, k*3.6+.35, 96, 184)
    block(gear, -16.9, 16.9, -16.9, 16.9, 118, 121)
    for h, r, n in [(119.5, 17.1, 6), (187, 14.6, 5)]:
        for s in sides:
            for k in range(-n, n+1):
                p = k*r/(n+.6)
                tube(chrome, (p, s*(r-.4), h), (p, s*(r+.35), h), 1, 1, 10)
                tube(chrome, (s*(r-.4), p, h), (s*(r+.35), p, h), 1, 1, 10)
    # Radiator caps at the lower corners, eagles at the 61st floor.
    for i in sides:
        for j in sides:
            for h, r, reach, size in [(121, 16.4, 3.2, 1.2), (190, 14, 6, 1.5)]:
                a, b = Vector((i*r, j*r, h)), Vector((i*(r+reach*.7), j*(r+reach*.7), h+.8))
                tube(chrome, a, b, size, size*.62, 8)
                tube(chrome, b, b+Vector((i*1.3, j*1.3, -.8)), size*.7, .15, 8)
                for t in sides:
                    w = Vector((i if t > 0 else 0, j if t < 0 else 0, 0))
                    beam(chrome, a-w*.4, a-w*3.4+Z*.7, 1.8, .4)
    # Seven nested cross vaults, each rim set with triangular windows.
    vaults = [(24.6, 222), (22.2, 234), (19.4, 244), (16.4, 252.6), (13.2, 260), (10, 266.4), (6.8, 272)]
    for k, (w, top) in enumerate(vaults):
        half, low = w/2, 204+k*5
        outline = arch(0, w, low, top-w*.12, 14)
        lift = [(s, z+max(0, z-(top-w*.12-half))*.24) for s, z in outline]
        reach = half+.9-k*.1
        loft(chrome, [[(s, y, z) for s, z in lift] for y in (-reach, reach)])
        loft(chrome, [[(x, s, z) for s, z in lift] for x in (-reach, reach)])
        solid(-half, half, -half, half, low, top-half*.5)
        spring = top-w*.12-half
        count = 9 if k < 5 else 5
        for i in range(count):
            a = pi*(i+.5)/count
            def rim(r, da=0.):
                z = spring+r*sin(a+da)
                return r*cos(a+da), z+max(0, z-spring)*.24
            p, q, t = rim(half*.70, -.13), rim(half*.70, .13), rim(half*.93)
            for s in sides:
                for d in (0, 1):
                    tri = [Vector((u, s*(reach+.12), z)) if d else Vector((s*(reach+.12), u, z)) for u, z in (p, q, t)]
                    back = [v-(Y if d else X)*s*.3 for v in tri]
                    loft(crownlight, [back, tri])
    loft(chrome, [ring(0, 0, z, r, r, 8) for z, r in [(268, 4), (274, 3), (281, 1.7), (292, 1), (306, .5), (319, .08)]])
    solid(-2, 2, -2, 2, 272, 319)
    stand("Chrysler")


def one_vanderbilt():
    """Four glass volumes that taper past each other to a spire."""
    block(clear, -31, 31, -29, 29, -5, 14, True)
    loft(blue, [rect(-32, 32, -30, 30, 14), rect(-29, 29, -28, 26, 42)])
    solid(-30, 30, -28, 28, 14, 60)
    # Each volume leans on the core and ends in its own slanted screen.
    parts = [((-29, 3, -28, 0), (-15.5, 1, -15, 0), 397, 372), ((0, 29, -27, 1), (0, 14.5, -14.5, 0), 362, 341),
             ((-28, 0, -1, 26), (-15, 0, 0, 13.5), 344, 326), ((-1, 29, -1, 26), (0, 15, 0, 14), 322, 303)]
    for (a, b, c, d), (e, f, g, h), high, low in parts:
        slope = [(e, g, high), (f, g, (high+low)/2 if e < -5 else high-6), (f, h, low), (e, h, (high+low)/2)]
        loft(blue, [rect(a, b, c, d, 42), slope])
        for x0, x1, p, q in [((a, c), (e, g), 42, high), ((b, d), (f, h), 42, low)]:
            beam(white, (*x0, p), (*x1, q), .9, .9)
    for z0, z1, w in [(42, 130, 27), (130, 220, 23), (220, 300, 18.5)]:
        solid(-w, w, -w, w, z0, z1)
    solid(-15, 2, -15, 1, 300, 380)
    solid(0, 14, -14, 0, 300, 345)
    # Terracotta spandrels wrap the shoulders as diagonal seams.
    for z in range(60, 300, 24):
        t = (z-42)/300
        w, d = 29-14*t, 27-13*t
        for s in sides:
            block(white, -w-.15, w+.15, s*d-.2, s*d+.2, z, z+.9)
            block(white, s*w-.2, s*w+.2, -d, d, z, z+.9)
    tube(steel, (-7, -7, 372), (-7, -7, 427), 1.6, .2, 8)
    solid(-8.5, -5.5, -8.5, -5.5, 372, 427)
    tube(beacon, (-7, -7, 427), (-7, -7, 428), .6)
    stand("OneVanderbilt")


def rockefeller():
    """30 Rockefeller Plaza, its annex, the rink and the December tree."""
    rise(piers, [(-81, -20, -23, 23, 24), (-78, -20, -20, 20, 62)], limestone)
    plant(-70, -34, -9, 9, 62)
    block(piers, -20, 80, -28, 28, -5, 16, True)
    for x0, x1, d, z0, z1 in [(-19, 80, 11, 16, 125), (-19, 74, 11, 125, 190), (-15, 69, 11, 190, 246), (-6, 72, 15.8, 16, 175),
                              (-3, 66, 15.8, 175, 222), (2, 61, 15.8, 222, 252), (-11, 65, 10.4, 246, 259)]:
        block(piers, x0, x1, -d, d, z0, z1, True)
        block(limestone, x0-.3, x1+.3, -d-.3, d+.3, z1-1.2, z1+.5)
    block(clear, -2, 56, -8.6, 8.6, 259, 263)
    tube(white, (48, 0, 263), (48, 0, 268), 3.2, 3.2, 14)
    dome(white, 48, 0, 268, 3.4, 2.6, 14, k=4)
    # The plaza: sunken rink, gilded Prometheus, flags and the Christmas tree.
    block(granite, 92, 122, -20, 20, -1, .5)
    block(paint("NY ice", "dfeaf0", .1), 99, 117, -12, 12, .5, .62)
    block(gilding, 97.4, 98.4, -2.6, 2.6, 1, 3.6)
    for k in range(18):
        a = tau*k/18
        x, y = 107+13*cos(a), 16*sin(a)
        beam(steel, (x, y, .4), (x, y, 8.4), .14, .14)
        block(flags[k % len(flags)], x, x+1.7, y-.05, y+.05, 7, 8.3)
    for k in range(8):
        z = 3+k*2.6
        tube(pine, (90, 0, z), (90, 0, z+4.4), 6.6*(1-k/8.8), .5, 14)
        for j in range(14-k):
            a = tau*(j/(14-k)+k*.37)
            r = 6.7*(1-k/8.8)
            box((redlamp, greenlamp, bluelamp, warm)[(j+k) % 4], 90+r*cos(a), r*sin(a), z+.5, .5, .5, .5)
    tube(dark, (90, 0, 0), (90, 0, 4), .6)
    dome(cool, 90, 0, 26, 1.1, 1.6, 6, k=2)
    stand("Rockefeller")


def metlife():
    """The octagonal slab over Grand Central's north side."""
    dy = 11.3
    precast = wall("bdb6a6", 3.75, 2.9, .58, .52, .10, "20272c", "a59d8c", .8)
    block(precast, -45, 45, -57, 40, -5, 18, True)
    block(precast, -39, 39, -44, 40, 18, 38, True)
    plan = [(-46, dy-14), (-20, dy-21), (20, dy-21), (46, dy-14), (46, dy+14), (20, dy+21), (-20, dy+21), (-46, dy+14)]
    for z0, z1, m, w in [(38, 118, precast, 1), (118, 124, void, .985), (124, 205, precast, 1), (205, 211, void, .985),
                         (211, 243, precast, 1), (243, 247, concrete, 1.004)]:
        prism(m, [(x*w, dy+(y-dy)*w) for x, y in plan], z0, z1)
    solid(-45, 45, dy-15, dy+15, 38, 247)
    solid(-20, 20, dy-20, dy+20, 38, 247)
    plant(-24, 24, dy-7, dy+7, 247, 4)
    stand("MetLife")


def citigroup():
    """White aluminium on four mid-side stilts under a 45 degree roof."""
    bands = wall("d9dcdc", 3.85, 1.5, 1.0, .46, .34, "2a3b47", "d9dcdc", 1)
    x0, x1, y0, y1 = -54.5, -5.5, -16, 25
    cx, cy = (x0+x1)/2, (y0+y1)/2
    for x, y in [(cx, y0+3.6), (cx, y1-3.6), (x0+3.6, cy), (x1-3.6, cy)]:
        block(bands, x-3.6, x+3.6, y-3.6, y+3.6, -5, 35, True)
    block(clear, cx-10, cx+10, cy-10, cy+10, -5, 35, True)
    block(bands, x0, x1, y0, y1, 35, 238, True)
    # The wedge faces south, with a short flat ridge on the north side.
    loft(steel, [[(x, y0, 238), (x, y1, 238), (x, y1, 240), (x, y0+6, 279), (x, y0, 279)] for x in (x0, x1)])
    solid(x0, x1, y0, y0+18, 238, 268)
    for k in range(1, 8):
        z = 240+k*4.8
        block(gear, x0-.05, x1+.05, y1-(z-240)*.897, y1-(z-240)*.897+.3, z-.2, z+.4)
    rise(bands, [(-4, 54, -30, -2, 24), (4, 46, -26, -6, 31)], concrete)
    # St Peter's Church, a split granite cube under the tower's corner.
    loft(granite, [rect(-54, -28, 14, 31, -2), [(-54, 14, 12), (-28, 14, 17), (-28, 31, 26), (-54, 31, 20)]])
    stand("Citigroup")


def bank_of_america():
    """Two faceted crystals and a lattice spire."""
    block(clear, -65, 65, -30, 30, -5, 30, True)
    loft(blue, [notched(-14, 63, -30, 2, 2, 30), [(0, -26, 262), (55, -26, 247), (55, -24, 246), (57, -24, 246), (57, 0, 238), (55, 0, 238),
                                                   (55, 2, 238), (0, 2, 254), (0, 0, 255), (-6, 0, 256), (-6, -20, 262), (0, -20, 262)]])
    loft(blue, [notched(-36, 44, -2, 29, 2, 30), [(-24, -2, 290), (24, -2, 282), (24, 0, 281), (34, 0, 279), (34, 20, 266), (30, 22, 266),
                                                   (28, 24, 264), (-20, 24, 272), (-22, 22, 273), (-27, 20, 275), (-27, 0, 289), (-24, 0, 290)]])
    for z0, z1, a, b in [(30, 140, -30, 58), (140, 238, -24, 54)]:
        solid(a, b, -27, 27, z0, z1)
    solid(-26, 32, -2, 22, 238, 276)
    for p, q in [((-14, -30, 30), (0, -26, 262)), ((63, -30, 30), (55, -26, 247)), ((44, 29, 30), (28, 24, 264)), ((-36, 29, 30), (-20, 24, 272))]:
        beam(steel, p, q, .7, .7)
    for z in range(290, 366, 6):
        r = 3.4*(1-(z-290)/86)+.25
        s = 3.4*(1-(z-284)/86)+.25
        for k in range(6):
            a, b = tau*k/6, tau*(k+1)/6
            tube(steel, (8+r*cos(a), 10+r*sin(a), z), (8+s*cos(b), 10+s*sin(b), z+6), .26, n=4)
            tube(steel, (8+r*cos(b), 10+r*sin(b), z), (8+s*cos(a), 10+s*sin(a), z+6), .26, n=4)
    tube(cool, (8, 10, 276), (8, 10, 366), .9, .3, 6)
    solid(5, 11, 7, 13, 276, 366)
    stand("BankOfAmerica")


def park432():
    """A concrete grid of ten-foot windows, open to the wind every twelve floors."""
    grid = wall("d6d2c8", 4.72, 4.72, .66, .66, .24, "26333c", "d6d2c8", .1)
    x0, x1, y0, y1 = -9.6, 18.8, -6.5, 21.9
    block(grid, -19, 19, -22, -8, -5, 24, True)
    z = -5
    for k in range(6):
        top = 425.5 if k == 5 else 52+k*71
        block(grid, x0, x1, y0, y1, z, top)
        if k < 5:
            block(void, x0+3, x1-3, y0+3, y1-3, top, top+9.4)
            for i in range(7):
                p = i*(x1-x0-1.6)/6
                for s in (y0+.8, y1-.8):
                    box(concrete, x0+.8+p, s, top+4.7, 1.6, 1.6, 9.4)
                for s in (x0+.8, x1-.8):
                    box(concrete, s, y0+.8+p, top+4.7, 1.6, 1.6, 9.4)
            z = top+9.4
    solid(x0, x1, y0, y1, -5, 426)
    stand("Park432")


def steinway():
    """111 West 57th: glass between terracotta fins, feathering away southwards."""
    fins = wall("a9906f", 4.6, 1.3, .44, .86, .16, "221f1b", "7d654a", .1)
    glazed = wall("7d6a4e", 4.6, 1.7, .92, .84, .44, "2f3f49", "6b5a42", .1)
    block(limestone, -9, 9, -21, 21, -5, 26, True)
    south = [(26, 21), (86, 21), (132, 16.6), (176, 12.6), (218, 9), (256, 5.6), (292, 2.4), (326, -.8), (356, -4), (384, -7.4), (408, -11), (426, -14.6), (435, -18)]
    for (a, _), (b, y) in zip(south, south[1:]):
        block(fins, -9, 9, -20.6, y, a, b, True)
        block(glazed, -7.4, 7.4, -21, y+.4, a, b)
        for s in sides:
            tube(dark, (s*8.6, y, b-3), (s*8.6, y, b+4), .3, .1, 4)
    for s in sides:
        for k in range(6):
            block(terracotta, s*9, s*9.35, -19.6+k*3.2, -19.3+k*3.2, 60, 380-k*6)
    stand("Steinway")


def central_park_tower():
    """The tallest roof in the city, cantilevered over its neighbour."""
    skin = wall("aab4ba", 4.5, 1.5, .90, .84, .48, "31506a", "7f94a3", .15)
    wavy = wall("cdd5d8", 5.6, 1.4, .92, .90, .46, "5b7683", "b0bec4", 1)
    block(wavy, -30, 30, -30, 30, -5, 44, True)
    for x0, x1, y0, y1, z0, z1 in [(-4, 28, -29, 8, 44, 92), (-4, 33, -29, 8, 92, 300), (-4, 31, -29, 5, 300, 388), (0, 28, -28, 2, 388, 440), (3, 25, -26, -2, 440, 472)]:
        block(skin, x0, x1, y0, y1, z0, z1, True)
        for k in range(int((x1-x0)/7)+1):
            for y, s in ((y0, -1), (y1, 1)):
                block(chrome, x0+k*7-.12, x0+k*7+.12, y, y+s*.5, z0, z1+1.4)
        for k in range(int((y1-y0)/7)+1):
            for x, s in ((x0, -1), (x1, 1)):
                block(chrome, x, x+s*.5, y0+k*7-.12, y0+k*7+.12, z0, z1+1.4)
    stand("CentralParkTower")


def one57():
    """A striped glass waterfall that folds over at the top."""
    stripes = wall("7c94a8", 4.2, 1.2, .55, .98, .46, "20384f", "9ab2c4", .1)
    rise(limestone, [(-29, 29, 2, 30, 18)])
    # The section curves back at every fold; seen from the side it cascades.
    section = [(-30, -5), (30, -5), (30, 22), (29, 44), (25, 60), (18, 66), (18, 150), (17, 168), (13, 178), (8, 182),
               (8, 262), (6.5, 284), (1, 299), (-8, 306), (-18, 306), (-27, 303), (-30, 296)]
    loft(stripes, [[(x, y, z) for y, z in section] for x in (-28, -3)])
    for a, b, top in [(-30, 28, 58), (-30, 17, 162), (-30, 7, 284), (-28, 0, 299)]:
        solid(-28, -3, a, b, -5, top)
    for s in (-28.1, -2.9):
        for (a, z), (b, w) in zip(section[2:], section[3:]):
            beam(steel, (s, a, z), (s, b, w), .35, .5)
    stand("One57")


def united_nations():
    """Secretariat slab, General Assembly, conference block, library and flags."""
    marbled = wall("d7d5cb", 3.75, 1.45, .95, .62, .44, "2f5a5c", "4c7776", 1)
    block(marbled, -10.6, 10.6, -43, 43, 0, 152, True)
    for s in sides:
        block(marble, -10.9, 10.9, s*43, s*44.4, -5, 154, True)
    for z in (22, 62, 104, 146):
        block(gear, -10.8, 10.8, -43, 43, z, z+3.6)
    block(marbled, -10.6, 10.6, -43, 43, -5, 0)
    block(gear, -8, 8, -36, 36, 152, 156)
    # General Assembly: concave roof and side walls, and a shallow dome.
    rows = []
    for k in range(13):
        t = k/6-1
        y = -126+58*t
        w = 24+10*t*t-(4*t if t > 0 else 0)
        z = 15+9*t*t+(3 if k == 0 else 0)
        rows.append([(-34-w, y, -4), (-34+w, y, -4), (-34+w*.96, y, z), (-34, y, z-2.6), (-34-w*.96, y, z)])
    loft(marble, rows)
    block(clear, -56, -12, -185, -184.2, 0, 17)
    dome(copper, -34, -118, 13, 9.5, 5, 24, k=5)
    solid(-60, -8, -184, -68, -4, 15)
    block(marbled, 16, 58, -112, -4, -5, 13, True)
    block(concrete, 15.5, 58.5, -112.5, -3.5, 13, 14)
    block(marbled, -46, -14, 52, 74, -5, 15, True)
    hip(marble, -47, -13, 51, 75, 15, 2.4, 10, 8)
    block(grass, 14, 66, 6, 88, -2, .4)
    block(grass, -6, 60, -186, -122, -2, .4)
    tube(granite, (-40, -30, -1), (-40, -30, .6), 13, 13, 24)
    tube(paint("NY pool", "3d6470", .2), (-40, -30, .6), (-40, -30, .75), 12, 12, 24)
    for k in range(48):
        y = -186+k*5.4
        beam(steel, (-63, y, 0), (-63, y, 11), .16, .16)
        block(flags[k % len(flags)], -63, -60.4, y-.05, y+.05, 9, 10.8)
    stand("UnitedNations")


def flatiron():
    """The limestone and terracotta wedge at Fifth and Broadway."""
    plan = [(13, 28), (-12, 28), (-14, 26), (-14, -25), (-12.4, -27.4), (-10, -28), (-7.6, -27), (14, 25)]
    faced = wall("b7a583", 3.95, 2.35, .44, .56, .08, "1a2026", "9c8a69", .7)
    def grown(d):
        # Move every corner outwards from the wedge's middle line.
        return [(x+d*(1 if x > -4 else -1), y+d*(1 if y > 0 else -1)) for x, y in plan]
    prism(limestone, grown(.25), -4, 5.6)
    prism(faced, grown(.12), 5.6, 16.5)
    prism(limestone, grown(.5), 16.5, 17.6)
    prism(faced, plan, 17.6, 70)
    prism(limestone, grown(.45), 70, 71)
    prism(faced, grown(.1), 71, 79.5)
    for d, z0, z1 in [(.6, 79.5, 81), (1.2, 81, 82.4), (1.9, 82.4, 83.6), (1.1, 83.6, 84.3)]:
        prism(limestone, grown(d), z0, z1)
    prism(limestone, grown(-.2), 84.3, 87)
    # Shallow oriel windows on the two long fronts.
    for z in range(22, 66, 4):
        for k in (-14, -2, 10):
            block(limestone, -14.6, -14, k, k+3, z, z+2.8)
            t = (k+27)/52
            box(limestone, -7.6+21.6*t+.3, k+1.5, z+1.4, 1.4, 3, 2.8)
    for y0, y1, x1 in [(-27, -14, -4), (-14, 0, 2), (0, 14, 8), (14, 28, 13)]:
        solid(-14, x1, y0, y1, -4, 87)
    block(gear, -8, 6, 10, 22, 87, 91)
    stand("Flatiron")


def garden():
    """Madison Square Garden: a ribbed drum with a concave cable roof."""
    precast = wall("b9a98a", 9., 2.5, .30, .88, .06, "4c4334", "9d8d70", .3)
    tube(precast, (0, 0, -4), (0, 0, 40), 61, 61, 72)
    tube(concrete, (0, 0, 40), (0, 0, 45), 62.4, 62.4, 72)
    for k in range(48):
        a = tau*k/48
        beam(concrete, (61.6*cos(a), 61.6*sin(a), 0), (61.6*cos(a), 61.6*sin(a), 41), 1.1, 1.1)
    # The roof hangs inside the rim.
    n = 48
    loft(paint("NY membrane", "bdbcb6"), [ring(0, 0, z, r, r, n) for z, r in [(45.2, 62), (45.2, 59), (42, 44), (39.6, 24), (39, 8)]])
    tube(gear, (0, 0, 39), (0, 0, 43), 8, 8, 20)
    for k in range(24):
        a = tau*k/24
        beam(gear, (59*cos(a), 59*sin(a), 45.3), (9*cos(a), 9*sin(a), 39.6), .5, .3)
    drums.extend([0, 0, 62, 62, 0, -4, 45])
    for s in sides:
        block(clear, s*48, s*70, -16, 16, -4, 34, True)
    tube(redglow, (0, 0, 41.2), (0, 0, 42.6), 62.6, 62.6, 72)
    stand("Garden")


def grand_central():
    """The Beaux-Arts front on 42nd Street, its clock and copper roofs."""
    faced = wall("bfb399", 5.2, 3.6, .42, .60, .08, "20262b", "a29679", .7)
    block(faced, -59, 59, -50, 40, -5, 26, True)
    block(limestone, -60, 60, -51, 41, 26, 28)
    block(faced, -40, 40, -44, 30, 28, 36, True)
    hip(copper, -41, 41, -45, 31, 36, 8, 14, 14)
    # Portico: three great arches between paired columns.
    y = 51.5
    block(limestone, -31, 31, 38, y, -5, 30, True)
    for k in (-1, 0, 1):
        plate(void, (k*18-9, y), (k*18+9, y), arch(9, 11.4, 5, 24, 10), -.6, .25)
        for j in range(1, 6):
            x = k*18-5.7+j*1.9
            beam(dark, (x, y+.3, 5), (x, y+.3, 22.5), .22, .22)
    for x in (-27.6, -24.8, -10.4, -7.6, 7.6, 10.4, 24.8, 27.6):
        columns(limestone, (x, y+1.5), (x, y+1.5), 1, 5, 25.4, .95, 10)
    block(limestone, -32, 32, 38, y+2.8, 25.4, 28.6)
    block(limestone, -31, 31, 38, y+1.4, 28.6, 32)
    # Mercury, Minerva and Hercules over the Tiffany clock.
    disc(limestone, (-9, y+2.6), (9, y+2.6), 9, 33.6, 3.1, -1, .4, 20)
    disc(clockface, (-9, y+2.9), (9, y+2.9), 9, 33.6, 2.2, -.2, .4, 20)
    for x, h in ((-7, 6.4), (7, 6.4), (0, 9.6)):
        statue(marble, x, y+1, 32 if x else 36.4, h)
    # The raised roadway wraps around the terminal.
    block(limestone, -59, 59, 54, 62, 4.4, 5.6)
    for x in (-59, 59):
        block(limestone, min(x, x*1.13), max(x, x*1.13), -50, 62, 4.4, 5.6)
    stand("GrandCentral")


def new_york_times():
    """A cruciform tower veiled in white ceramic rods."""
    veil = wall("cfd0cb", 4.2, 1.5, 1., .46, .14, "39464e", "c3c5c1", 1)
    dx = -35.6
    block(veil, -12, 61, -29, 28, -5, 26, True)
    loft(clear, [notched(dx-24, dx+24, -29, 29, 5, z) for z in (-5, 228)])
    for s in sides:
        block(veil, dx-18.6, dx+18.6, s*29, s*30.4, 14, 250)
        block(veil, dx+s*24, dx+s*25.4, -23.6, 23.6, 14, 256)
    solid(dx-24, dx+24, -29, 29, -5, 252)
    plant(dx-14, dx+14, -12, 12, 228, 8)
    loft(steel, [ring(dx, 0, z, r, r, 8) for z, r in [(228, 1.5), (270, 1.1), (300, .6), (319, .1)]])
    solid(dx-2, dx+2, -2, 2, 250, 319)
    stand("NewYorkTimes")


def hudson_yards():
    """30 Hudson Yards and the Edge, a glass-walled deck in the open air."""
    dx = -16
    block(clear, -57, 57, -28, 28, -5, 40, True)
    a = [(dx-36, -27, 40), (dx+36, -27, 40), (dx+36, 27, 40), (dx-36, 27, 40)]
    b = [(dx-31, -24, 389), (dx+18, -20, 366), (dx+20, 16, 340), (dx-24, 18, 362)]
    loft(deep, [a, b])
    for p, q in zip(a, b):
        beam(steel, p, q, .8, .8)
    for z0, z1, w in [(40, 160, 34), (160, 260, 29), (260, 345, 24)]:
        solid(dx-w-2, dx+w-4, -23, 21, z0, z1)
    solid(dx-28, dx+8, -21, 4, 345, 372)
    # The Edge points towards the river.
    deck = [(dx-28, -12), (dx-52, 22), (dx-10, 24)]
    prism(steel, deck, 333.4, 336)
    prism(paint("NY deck", "8d9394"), [(x*.98-.7, y*.98+.2) for x, y in deck], 336, 336.2)
    for p, q in zip(deck, deck[1:]+deck[:1]):
        beam(paint("NY glass rail", "9fbcc8", .3), (*p, 337.4), (*q, 337.4), .12, 2.6)
    solid(dx-46, dx-14, -2, 23, 333, 336.5)
    tube(warm, (dx-30, 12, 333), (dx-30, 12, 333.4), 6, 6, 3)
    stand("HudsonYards")


def vessel():
    """Copper-clad stairways that widen as they climb."""
    clad = paint("NY polished copper", "b4663c", .85)
    n, levels = 8, 8
    def ringpoint(k, level):
        r = 8.4+15.4*(level/levels)**1.1
        a = tau*k/(2*n)
        return Vector((r*cos(a), r*sin(a), 1.5+level*5.5))
    for level in range(levels+1):
        for k in range(2*n):
            p = ringpoint(k, level)
            q = ringpoint(k+1, level)
            if (k+level) % 2 == 0:
                out = Vector((p.x, p.y, 0)).normalized()
                beam(clad, p-out*2.4, p+out*2.4, 4.6, .9)
                beam(steel, p+out*2.3+Z*1.1, p+out*2.3+Z*1.2, 4.2, .1)
            if level < levels:
                a = p if (k+level) % 2 == 0 else q
                b = ringpoint(k+1 if (k+level) % 2 == 0 else k, level+1)
                beam(clad, a, b, 3, .8)
                beam(paving, a+Z*.45, b+Z*.45, 2.6, .12)
    drums.extend([0, 0, 16, 16, .4, 0, 24])
    drums.extend([0, 0, 25, 25, .6, 24, 47])
    tube(paving, (0, 0, -1), (0, 0, .4), 32, 32, 32)
    stand("Vessel")


def st_patricks():
    """Marble nave and twin spires on Fifth Avenue; the front faces west."""
    m = marble
    block(m, -56, 62, -15, 15, -4, 18, True)
    block(m, -56, 44, -8, 8, 18, 31, True)
    gable(slateroof, -57, 45, -9.4, 9.4, 31, 11)
    block(m, 18, 32, -26, 26, -4, 31, True)
    gable(slateroof, 16.4, 33.6, -27, 27, 31, 10.6, True)
    for s in sides:
        # Aisle roofs, buttress pinnacles, lancets.
        loft(slateroof, [[(x, s*15.4, 18), (x, s*8, 18), (x, s*8, 24)] for x in (-56, 44)])
        bays(stainedglass, (-50, s*15.1), (16, s*15.1), 8, 3, 15, .42, lancet)
        bays(stainedglass, (-50, s*8.1), (16, s*8.1), 8, 24.4, 30, .5, lancet)
        for k in range(9):
            x = -50+k*8.3
            block(m, x-.7, x+.7, s*15, s*17, -4, 19)
            pyramid(m, x-.8, x+.8, s*16-1, s*16+1, 19, 6)
            beam(m, (x, s*16, 19), (x, s*8.2, 27), .8, 1.1)
        plate(m, (18, s*26.1), (32, s*26.1), [(0, 31), (14, 31), (7, 43)], -.5, .5)
        rose((18, s*26.2), (32, s*26.2), 7, 24, 4.2)
        # Tower: square stage, octagonal belfry, open spire.
        y = s*14.6
        block(m, -63, -50, y-6.5, y+6.5, -4, 46, True)
        for a, b in (((-63.1, y-6.5), (-63.1, y+6.5)), ((-63, y+s*6.6), (-50, y+s*6.6))):
            bays(void, a, b, 1, 26, 41, .34, lancet)
            bays(stainedglass, a, b, 1, 10, 21, .4, lancet)
        for i in (-62.4, -50.6):
            for j in (y-5.9, y+5.9):
                block(m, i-1, i+1, j-1, j+1, 0, 50)
                pyramid(m, i-1.1, i+1.1, j-1.1, j+1.1, 50, 9)
        tube(m, (-56.5, y, 46), (-56.5, y, 60), 5.6, 5.2, 8)
        around(void, -56.5, y, 8, 5.1, 49, 58, .42, lancet, 0)
        tube(m, (-56.5, y, 60), (-56.5, y, 98), 5, .25, 8)
        solid(-60, -53, y-3, y+3, 46, 80)
        ribs(m, -56.5, y, 60, 5.1, .1, 8, .3, k=1)
        tube(gilding, (-56.5, y, 97), (-56.5, y, 101), .22)
        box(gilding, -56.5, y, 99.4, .2, 1.8, .24)
    # West front between the towers.
    block(m, -58, -50, -8.4, 8.4, -4, 32, True)
    plate(m, (-58.1, -8.4), (-58.1, 8.4), [(0, 32), (16.8, 32), (8.4, 45)], -.6, .6)
    rose((-58.6, -8.4), (-58.6, 8.4), 8.4, 25, 4.9)
    plate(void, (-58.5, -8.4), (-58.5, 8.4), lancet(8.4, 6, 0, 13), -.4, .5)
    # Lady chapel.
    loft(m, [ring(58, 0, z, 9, 9, 8) for z in (-4, 24)])
    loft(slateroof, [ring(58, 0, z, r, r, 8) for z, r in ((24, 9.6), (33, .3))])
    stand("StPatricks")


def guggenheim():
    """Wright's widening spiral on Fifth Avenue."""
    cream = paint("NY museum cream", "ddd8c9")
    band = paint("NY museum shade", "43423e")
    cx, cy = -3, 13
    z = 5.
    for k in range(5):
        r = 12.6+k*1.35
        tube(cream, (cx, cy, z), (cx, cy, z+3.5), r, r+.7, 48)
        tube(band, (cx, cy, z+3.5), (cx, cy, z+4.3), r-.5, r-.5, 48)
        z += 4.3
    tube(cream, (cx, cy, z), (cx, cy, z+1.8), 18.6, 18.8, 48)
    drums.extend([cx, cy, 18.4, 18.4, 0, 0, z+1.8])
    dome(paint("NY skylight", "8fa6ad", .4), cx, cy, z+1.6, 11.5, 3.8, 24, k=5)
    ribs(cream, cx, cy, z+1.7, 11.6, 3.9, 12, .5, k=5)
    # Low bridge along the avenue and the smaller office rotunda.
    block(cream, -18, 16, -29, 26, 4.4, 9.4, True)
    block(band, -16.5, 14, -27, 24, -3, 4.4)
    for k in range(3):
        tube(cream, (-5, -20, 9.4+k*4), (-5, -20, 12.6+k*4), 8.6, 8.8, 32)
        tube(band, (-5, -20, 12.6+k*4), (-5, -20, 13.4+k*4), 8.1, 8.1, 32)
    dome(cream, -5, -20, 21.4, 8.8, 1.6, 32, k=3)
    drums.extend([-5, -20, 8.8, 8.8, 0, 9, 22])
    block(wall("cfc8b6", 4., 2.4, .4, .5, .1, "2c3338", "cfc8b6", .6), 10, 19.4, -30, 30, -4, 41, True)
    stand("Guggenheim")


def metropolitan_life():
    """The 1909 campanile over Madison Square, with its four clocks."""
    faced = wall("d2cbb9", 3.8, 2.3, .42, .55, .08, "1f262c", "b3ab96", .7)
    block(faced, -38, 64, -30, 30, -5, 56, True)
    block(marble, -38.8, 64.8, -30.8, 30.8, 55, 57)
    x0, x1, y0, y1 = -64, -39, -30.5, -7
    cx, cy = (x0+x1)/2, (y0+y1)/2
    block(faced, x0, x1, y0, y1, -5, 126, True)
    block(faced, -64, -38, -7, 30, -5, 56, True)
    block(marble, x0-1.2, x1+1.2, y0-1.2, y1+1.2, 126, 128.6)
    block(marble, x0+.6, x1-.6, y0+.6, y1-.6, 128.6, 143, True)
    for a, b in (((x0+.5, y0+.5), (x1-.5, y0+.5)), ((x0+.5, y1-.5), (x1-.5, y1-.5)), ((x0+.5, y0+.5), (x0+.5, y1-.5)), ((x1-.5, y0+.5), (x1-.5, y1-.5))):
        bays(void, a, b, 5, 130.5, 141, .62, arch)
    block(marble, x0-1, x1+1, y0-1, y1+1, 143, 145.4)
    block(faced, x0+2, x1-2, y0+2, y1-2, 145.4, 157, True)
    pyramid(marble, x0+1.4, x1-1.4, y0+1.4, y1-1.4, 157, 38, .2)
    solid(cx-6, cx+6, cy-6, cy+6, 157, 190)
    for z in (165, 173, 181):
        w = 11.1-(z-157)*.235
        for s in sides:
            for k in (-1, 0, 1):
                box(void, cx+k*w*.5, cy+s*w*.93, z, 1.3, 1.2, 1.9)
                box(void, cx+s*w, cy+k*w*.46, z, 1.2, 1.3, 1.9)
    tube(marble, (cx, cy, 195), (cx, cy, 197), 3.6, 3.6, 8)
    rotunda(marble, cx, cy, 8, 2.7, 197, 203, .35)
    tube(warm, (cx, cy, 197.4), (cx, cy, 202.4), 1.7, 1.7, 8)
    dome(gilding, cx, cy, 203, 3.3, 4.6, 16, k=5)
    tube(gilding, (cx, cy, 207), (cx, cy, 213), .5, .08)
    for p, q in (((x0-.1, y0), (x0-.1, y1)), ((x1+.1, y0), (x1+.1, y1)), ((x0, y0-.1), (x1, y0-.1)), ((x0, y1+.1), (x1, y1+.1))):
        length = (Vector(q)-Vector(p)).length
        disc(marble, p, q, length/2, 106, 5, -.5, .5, 28)
        disc(clockface, p, q, length/2, 106, 4.1, -.7, .7, 28)
        along = (Vector(q)-Vector(p)).normalized()
        mid = (Vector(p)+Vector(q))/2
        out = Vector((mid.x-cx, mid.y-cy)).normalized()*.85
        hub = Vector((mid.x+out.x, mid.y+out.y, 106))
        beam(void, hub, hub+Vector((along.x, along.y, 0))*2.6+Z*1, .4, .2)
        beam(void, hub, hub+Z*3.5, .35, .2)
    stand("MetropolitanLife")


def one_times_square():
    """The wedge that drops the ball, wrapped in screens."""
    plan = [(9, 23), (-9, 18), (-3, -1), (3, -23), (9, -21)]
    prism(paint("NY scaffold", "3d4247", .3), plan, -4, 102)
    prism(steel, [(x*.8, y*.8) for x, y in plan], 102, 110)
    solid(-5, 9, -1, 19, -4, 108)
    solid(0, 9, -21, -1, -4, 108)
    for k, (z0, z1) in enumerate([(8, 22), (24, 46), (48, 62), (64, 80), (82, 98)]):
        for j, (p, q) in enumerate(((plan[1], plan[2]), (plan[2], plan[3]), (plan[3], plan[4]))):
            length = (Vector(q)-Vector(p)).length
            plate(screens[(k*3+j) % len(screens)], p, q, [(.4, z0), (length-.4, z0), (length-.4, z1), (.4, z1)], -.7, .7)
    # The ball stays on its pole all year.
    tube(steel, (3, -6, 110), (3, -6, 150), .5, .25, 8)
    for k in range(5):
        beam(steel, (0, -9, 110), (3, -6, 118+k*5), .16, .16)
    loft(ball, [ring(3, -6, 141+1.9*sin(a), 1.9*cos(a)+.02, 1.9*cos(a)+.02, 16) for a in [pi*(k/8-.5) for k in range(9)]])
    stand("OneTimesSquare")


def hearst():
    """A steel diagrid rising out of the 1928 stone base."""
    base = wall("b9ab8d", 4.6, 3.1, .42, .60, .08, "20262b", "9d8f72", .6)
    block(base, -29.5, 29.5, -30, 30, -5, 29, True)
    block(limestone, -30.3, 30.3, -30.8, 30.8, 28, 30)
    for i in sides:
        for j in sides:
            tube(limestone, (i*28.6, j*29, 20), (i*28.6, j*29, 38), 1.6, .8, 8)
    x0, x1, y0, y1 = -25.6, 25.6, -19.8, 19.8
    level, n = 30., 9
    step = (182-30)/n
    def corner(z):
        # Corners cut away at every other node: the bird's mouths.
        k = abs(((z-30)/step) % 2-1)
        return 5.4*(1-k)+.6
    rows = []
    for i in range(n+1):
        z = 30+i*step
        c = corner(z)
        rows.append([(x0+c, y0, z), (x1-c, y0, z), (x1, y0+c, z), (x1, y1-c, z), (x1-c, y1, z), (x0+c, y1, z), (x0, y1-c, z), (x0, y0+c, z)])
    loft(deep, rows)
    solid(x0+2, x1-2, y0+2, y1-2, 30, 182)
    for i in range(n):
        a, b = 30+i*step, 30+(i+1)*step
        for p, q, count in (((x0, y0), (x1, y0), 4), ((x0, y1), (x1, y1), 4), ((x0, y0), (x0, y1), 3), ((x1, y0), (x1, y1), 3)):
            p, q = Vector(p), Vector(q)
            out = Vector(((p+q)/2).to_tuple()).normalized()*.25
            for k in range(count):
                u = p.lerp(q, k/count)+out
                v = p.lerp(q, (k+1)/count)+out
                w = p.lerp(q, (k+.5)/count)+out
                lowz, highz = (a, b) if i % 2 == 0 else (b, a)
                beam(chrome, (u.x, u.y, highz), (w.x, w.y, lowz), .9, .7)
                beam(chrome, (w.x, w.y, lowz), (v.x, v.y, highz), .9, .7)
            beam(chrome, (p.x+out.x, p.y+out.y, a), (q.x+out.x, q.y+out.y, a), .5, .5)
    plant(-14, 14, -9, 9, 182, 4)
    stand("Hearst")


def columbus_circle():
    """Two raked glass towers over the curved base on Columbus Circle."""
    curve = [(21, -20), (21, 7), (26, 7), (30, 20), (40, 36), (48, 44), (67, 55), (67, 64), (-74, 64), (-74, -64), (13, -64), (29, -35), (25, -20)]
    prism(deep, curve, -5, 55)
    for x0, x1, y0, y1 in [(-73, 12, -63, 0), (-73, 20, 0, 63), (20, 44, 42, 63)]:
        solid(x0, x1, y0, y1, -5, 55)
    for y, s in ((-42, -1), (42, 1)):
        low = [(-58, y-15), (2, y-15), (22, y+5) if s < 0 else (34, y+5), (22, y+15) if s < 0 else (34, y+15), (-46, y+15), (-58, y+5)]
        prism(deep, low, 55, 206)
        prism(deep, [(x*.9-4, y+(q-y)*.86) for x, q in low], 206, 222)
        for x, q in low:
            block(steel, x-.4, x+.4, q-.4, q+.4, 55, 208)
        prism(clear, [(x*.88-4, y+(q-y)*.8) for x, q in low], 222, 229)
        solid(-56, 16, y-14, y+14, 55, 222)
    stand("ColumbusCircle")


def via57():
    """A courtyard block pulled up at one corner into a warped pyramid."""
    skin = wall("c9ced0", 3.1, 2.6, .62, .52, .30, "22303a", "c9ced0", .1)
    roofing_ = paint("NY warped roof", "bfc7ca", .55)
    peak = 136.
    def height(x, y):
        # Bilinear between the corners: the summit is in the north-east.
        u, v = (x+75)/150, (30-y)/60
        return 9+(peak-9)*(u*v)**.92+12*v*(1-u)+10*u*(1-v)
    nx, ny = 20, 8
    xs = [-75+150*i/nx for i in range(nx+1)]
    ys = [-30+60*j/ny for j in range(ny+1)]
    hole = lambda i, j: 6 <= i < 15 and 3 <= j < 6
    for i in range(nx):
        for j in range(ny):
            if hole(i, j):
                continue
            a = rect(xs[i], xs[i+1], ys[j], ys[j+1], 0)
            loft(roofing_, [[(x, y, height(x, y)-1.2) for x, y, _ in a], [(x, y, height(x, y)) for x, y, _ in a]])
            for (di, dj), (p, q) in {(0, -1): (0, 1), (1, 0): (1, 2), (0, 1): (2, 3), (-1, 0): (3, 0)}.items():
                u, v = i+di, j+dj
                if not (0 <= u < nx and 0 <= v < ny) or hole(u, v):
                    start = len(points)
                    for x, y, _ in (a[p], a[q]):
                        points.extend([(x, y, -4 if not hole(u, v) else 8), (x, y, height(x, y))])
                    faces.append((start, start+2, start+3, start+1))
                    colors.append(skin)
            solid(xs[i], xs[i+1], ys[j], ys[j+1], -4, min(height(x, y) for x, y, _ in a))
    # Terraces cut into the slope.
    for i in range(1, nx-1, 2):
        for j in range(ny):
            if not hole(i, j) and (i+j) % 2 == 0:
                x, y = (xs[i]+xs[i+1])/2, (ys[j]+ys[j+1])/2
                box(void, x, y, height(x, y)+.1, 4.2, 2.2, .7)
    block(grass, -29, 37, -7, 15, 0, 8)
    stand("Via57")


def san_remo():
    """Twin towers with colonnaded temples above Central Park West."""
    faced = wall("bfae8e", 3.5, 2.7, .42, .54, .08, "1c2227", "a09074", .2)
    rise(faced, [(-24, 24, -31, 31, 52), (-22, 24, -29, 29, 62)], limestone)
    for s in sides:
        y = s*19.5
        rise(faced, [(-9, 21, y-9.5, y+9.5, 92), (-6, 18, y-8, y+8, 99)], limestone, 62)
        tube(limestone, (6, y, 99), (6, y, 102), 6.4, 6.4, 16)
        rotunda(limestone, 6, y, 10, 5.4, 102, 111, .55)
        tube(warm, (6, y, 102), (6, y, 110), 3.4, 3.4, 12)
        tube(limestone, (6, y, 111), (6, y, 113), 6.2, 6.2, 16)
        tube(copper, (6, y, 113), (6, y, 119), 4, .5, 12)
        tube(copper, (6, y, 119), (6, y, 122), .3, .08)
        solid(1, 11, y-5, y+5, 99, 116)
    stand("SanRemo")


def waldorf():
    """The Waldorf's limestone bulk and its twin copper cupolas."""
    faced = wall("b5ad9b", 3.6, 2.6, .46, .56, .08, "1c2227", "837d70", .3)
    rise(faced, [(-62, 62, -30, 30, 78), (-34, 34, -26, 26, 110), (-17, 17, -24, 24, 158)], limestone)
    for s in sides:
        y = s*14
        block(faced, -8, 8, y-8, y+8, 158, 176, True)
        for z0, z1, r0, r1, m in [(176, 180, 7.2, 6.8, copper), (180, 186, 6, 5.2, copper), (186, 190, 3.4, 1.6, copper), (190, 194, .5, .1, gilding)]:
            tube(m, (0, y, z0), (0, y, z1), r0, r1, 12)
        around(void, 0, y, 12, 6.2, 176.6, 179.6, .4, arch)
    stand("Waldorf")


def lipstick():
    """Red granite ellipses stacked like the tube they are named after."""
    skin = wall("8d5a4c", 3.9, 1.5, 1., .48, .30, "26282c", "8d5a4c", 1)
    for z0, z1, w, d in [(-5, 65, 16, 29), (65, 96, 14.4, 26.6), (96, 131, 12.4, 23.6)]:
        loft(skin, [ring(0, 0, z, w, d, 48) for z in (z0, z1)])
        drums.extend([0, 0, w, d, 0, z0, z1])
    plant(-6, 6, -10, 10, 131, 5)
    stand("Lipstick")


crownlight = glow("f4f7ff", 6., "3c4348")
clockface = glow("fff0cc", 2.6, "e9e4d4")
slateroof = paint("NY slate", "59626a", .05)
stainedglass = glow("4a66b8", .9, "252d42")
pine = paint("NY spruce", "25452a")
redlamp, greenlamp, bluelamp = glow("ff4030", 5, "b03020"), glow("40ff60", 5, "2c8a3c"), glow("4a80ff", 5, "2c50a0")
redglow = glow("ff5a3c", 1.6, "8a8378")
ball = paint("NY crystal ball", "cfe4ff", .3, 2.2)
flags = [paint(f"NY flag {k}", c) for k, c in enumerate(["b3262e", "e8e6e0", "1f4a94", "2d7a45", "d9a52b", "6b9fd1"])]
screens = [paint(f"NY screen|{k}", "1a1c20") for k in range(9)]

for build in (empire_state, chrysler, one_vanderbilt, rockefeller, metlife, citigroup, bank_of_america, park432, steinway,
              central_park_tower, one57, united_nations, flatiron, garden, grand_central, new_york_times, hudson_yards, vessel,
              st_patricks, guggenheim, metropolitan_life, one_times_square, hearst, columbus_circle, via57, san_remo, waldorf, lipstick):
    build()
export("midtown")

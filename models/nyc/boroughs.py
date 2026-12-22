# Blender payload: stadiums, fairgrounds, piers, churches and Hell Gate Bridge.
stands_blue = paint("NY blue seats", "27406e")
stands_green = paint("NY green seats", "2e4f43")
clay = paint("NY infield clay", "a5714a")
chalk = paint("NY chalk", "eeeee6")


def pitch_field(turn, reach, wall_color):
    """A ballpark's field with home plate at the origin; turn is the bearing
    of centre field from the X axis, towards Y."""
    n = 28
    edge = []
    for i in range(n+1):
        a = turn-pi/4+pi/2*i/n
        r = reach*(.80+.20*sin(pi*i/n))
        edge.append((r*cos(a), r*sin(a)))
    home = [(12*cos(turn+pi+d), 12*sin(turn+pi+d)) for d in (-1.1, -.4, .4, 1.1)]
    wide = home[:1]+[(p[0]*1.02, p[1]*1.02) for p in edge]+home[:0:-1]
    prism(clay, wide, 0, .5)
    # Mown stripes alternate across the outfield.
    for k in range(9):
        a, b = turn-pi/4+pi/2*k/9, turn-pi/4+pi/2*(k+1)/9
        far = lambda q: reach*(.80+.20*sin(2*(q-turn+pi/4)))-4
        prism((grass, bright)[k % 2], [(30*cos(a), 30*sin(a)), (far(a)*cos(a), far(a)*sin(a)), (far(b)*cos(b), far(b)*sin(b)), (30*cos(b), 30*sin(b))], .4, .62)
    def at(u, v):
        return (u*cos(turn)-v*sin(turn), u*sin(turn)+v*cos(turn))
    prism(clay, [at(-3, -3), at(19.4, -25), at(47, 0), at(19.4, 25), at(-3, 3)], .4, .7)
    prism(grass, [at(4.6, 0), at(19.4, -14.8), at(34, 0), at(19.4, 14.8)], .5, .78)
    tube(clay, (*at(18.4, 0), .6), (*at(18.4, 0), 1), 2.7, 1.6, 12)
    for s in sides:
        a = turn+s*pi/4
        beam(chalk, (0, 0, .82), (reach*.79*cos(a), reach*.79*sin(a), .82), .3, .06)
    for u, v in ((0, 0), (19.4, 19.4), (38.8, 0), (19.4, -19.4)):
        box(chalk, *at(u, v), .9, 1, 1, .2)
    for p, q in zip(edge, edge[1:]):
        beam(wall_color, (*p, 1.6), (*q, 1.6), .5, 3.2)


def bowl(tiers, ring_at, spans, color, structure):
    """Raked seating: each tier is a wedge between two rings of the bowl."""
    n = 72
    for r0, r1, z0, z1, first, last in tiers:
        for k in range(n):
            t = (k+.5)/n
            if not first <= t <= last:
                continue
            a, b = k/n, (k+1)/n
            p, q, r, s = ring_at(a, r0), ring_at(b, r0), ring_at(b, r1), ring_at(a, r1)
            loft(color, [[(*p, z0-1), (*q, z0-1), (*r, z0-1), (*s, z0-1)], [(*p, z0), (*q, z0), (*r, z1), (*s, z1)]])
            if k % 3 == 0:
                m, o = ring_at(a, r0), ring_at(a, r1)
                beam(concrete, (*m, z0+.2), (*o, z1+.2), .9, .2)
    for r, z0, z1, first, last in spans:
        for k in range(n):
            t = (k+.5)/n
            if first <= t <= last:
                p, q = ring_at(k/n, r), ring_at((k+1)/n, r)
                loft(structure, [[(*p, z), (*q, z), (q[0]*1.012, q[1]*1.012, z), (p[0]*1.012, p[1]*1.012, z)] for z in (z0, z1)])


def yankee_stadium():
    """Limestone arches outside, the white frieze inside, the Bronx beyond."""
    # Home plate lies to the south-west; centre field to the north-east.
    turn = radians(-39)
    cx, cy = -26, 26
    def ring_at(t, r):
        # t runs from right field round behind home to left field.
        a = turn+pi*.30+t*tau*.70
        stretch = 1+.32*max(0, cos(a-turn))
        return (r*stretch*cos(a), r*stretch*sin(a))
    arcade = wall("cdc3ac", 9.4, 5.4, .52, .74, .06, "3a352c", "b8ae98", .8)
    pitch_field(turn, 124, paint("NY padded blue", "1f3560"))
    bowl([(24, 48, 1.5, 9.5, 0, 1), (46, 66, 12.5, 21, 0, 1), (60, 86, 25, 41, .06, .94)], ring_at,
         [(68, -2, 13, 0, 1), (88, -2, 30, 0, 1)], stands_blue, arcade)
    # Roof and frieze over the grandstand.
    n = 72
    for k in range(n):
        t = (k+.5)/n
        if .06 <= t <= .94:
            p, q, r, s = ring_at(k/n, 73), ring_at((k+1)/n, 73), ring_at((k+1)/n, 89), ring_at(k/n, 89)
            loft(white, [[(*v, z+(1.6 if i > 1 else 0)) for i, v in enumerate((p, q, r, s))] for z in (44.6, 45.4)])
            for j in range(2):
                u = Vector(p).lerp(Vector(q), (j+.5)/2)
                box(white, u.x, u.y, 43.4, 1.1, 1.1, 2.6)
            beam(steel, (*s, 28), (*s, 46), .5, .5)
        if k % 6 == 3 and .06 <= t <= .94:
            p = ring_at(t, 74)
            box(lights_, p[0], p[1], 47.4, 7, 7, 1.4)
    # Bleachers and the big screen beyond centre field.
    for v0, v1, z in [(-62, -14, 14), (14, 62, 14)]:
        a = Vector((cos(turn), sin(turn)))
        b = Vector((-a.y, a.x))
        quad = [a*128+b*v0, a*128+b*v1, a*146+b*v1, a*146+b*v0]
        loft(stands_blue, [[(*p, 0) for p in quad], [(*p, 4 if i < 2 else z) for i, p in enumerate(quad)]])
    a = Vector((cos(turn), sin(turn), 0))
    b = Vector((-a.y, a.x, 0))
    beam(screens[0], a*150-b*16+Z*24, a*150+b*16+Z*24, 1.2, 18)
    beam(steel, a*151.4-b*17+Z*22, a*151.4+b*17+Z*22, 1.4, 24)
    for t0, t1 in ((0, .25), (.25, .5), (.5, .75), (.75, 1)):
        ps = [ring_at(t0+(t1-t0)*i/6, r) for i in range(7) for r in (48, 88)]
        for i in range(6):
            q = ps[i*2:i*2+4]
            solid(min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q), -2, 30)
    stand("YankeeStadium", cx, cy)


def citi_field():
    """Brick arches and the rotunda behind home plate, green seats inside."""
    turn = radians(-77)
    def ring_at(t, r):
        a = turn+pi*.30+t*tau*.70
        stretch = 1+.26*max(0, cos(a-turn))
        return (r*stretch*cos(a), r*stretch*sin(a))
    arcade = wall("8a5038", 8.6, 5.6, .58, .74, .08, "2b2a28", "a0664a", .8)
    pitch_field(turn, 122, paint("NY padded navy", "22304c"))
    bowl([(24, 46, 1.5, 9, 0, 1), (45, 62, 12, 19.5, 0, 1), (57, 80, 23, 36, .10, .86)], ring_at,
         [(64, -2, 12, 0, 1), (82, -2, 26, 0, 1)], stands_green, arcade)
    for k in range(9):
        p = ring_at(.10+k*.095, 82)
        for z in range(26, 48, 11):
            beam(steel, (*p, z), (*p, z+11), .8, .8)
        box(lights_, p[0], p[1], 50, 8, 3, 6)
    # The rotunda, and the home-run apple beyond the wall.
    home = Vector((cos(turn+pi), sin(turn+pi)))*90
    tube(arcade, (home.x, home.y, -3), (home.x, home.y, 23), 19, 19, 32)
    tube(limestone, (home.x, home.y, 23), (home.x, home.y, 25), 19.6, 19.6, 32)
    drums.extend([home.x, home.y, 19, 19, 0, -3, 25])
    a = Vector((cos(turn), sin(turn), 0))
    b = Vector((-a.y, a.x, 0))
    dome(paint("NY home run apple", "b81f24"), *(a*132)[:2], 1, 3.2, 5, 14, k=5)
    for v, w, z in [(-40, 26, 22), (30, 34, 24)]:
        beam(screens[1], a*142+b*(v-w/2)+Z*z, a*142+b*(v+w/2)+Z*z, 1.2, 15)
        beam(steel, a*143.4+b*(v-w/2-1)+Z*(z-3), a*143.4+b*(v+w/2+1)+Z*(z-3), 1.4, 24)
    for i in range(24):
        p = [ring_at((i+j)/24, r) for j in (0, 1) for r in (46, 82)]
        solid(min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p), -2, 26)
    stand("CitiField", -8, 30)


def tennis_center():
    """Arthur Ashe Stadium: an octagonal bowl under a folding fabric roof."""
    court = paint("NY hard court", "2f5a94")
    apron = paint("NY court green", "3f7355")
    def octagon(r, z, n=8):
        return [(r*cos(pi/8+k*tau/n)/cos(pi/8), r*sin(pi/8+k*tau/n)/cos(pi/8), z) for k in range(n)]
    block(apron, -21, 21, -34, 34, 0, .4)
    block(court, -7.6, 7.6, -14, 14, .4, .55)
    for x in (-5.5, -4.1, 0, 4.1, 5.5):
        block(chalk, x-.06, x+.06, -11.9 if x else -6.4, 11.9 if x else 6.4, .55, .6)
    for y in (-11.9, -6.4, 0, 6.4, 11.9):
        block(chalk, -5.5, 5.5, y-.06, y+.06, .55, .6 if y else 1.5)
    skin = wall("b8b4a8", 5.4, 3.4, .62, .5, .12, "39434a", "a39f92", .6)
    for r0, r1, z0, z1 in [(26, 44, 2, 12), (46, 66, 15, 28), (64, 78, 31, 40)]:
        for a, b, c, d in zip(octagon(r0, z0), octagon(r0, z0)[1:]+octagon(r0, z0)[:1], octagon(r1, z1)[1:]+octagon(r1, z1)[:1], octagon(r1, z1)):
            loft(stands_blue, [[(p[0], p[1], z0-1.4) for p in (a, b, c, d)], [a, b, c, d]])
    for a, b in zip(octagon(78, 0), octagon(78, 0)[1:]+octagon(78, 0)[:1]):
        o = [a, b, (b[0]*1.02, b[1]*1.02, 0), (a[0]*1.02, a[1]*1.02, 0)]
        loft(skin, [[(p[0], p[1], z) for p in o] for z in (-3, 38)])
    # Steel frame on eight legs; the two fabric leaves stand open.
    for k in range(8):
        p = octagon(84, 0)[k]
        q = octagon(62, 52)[k]
        beam(white, (p[0], p[1], -2), q, 2, 2)
    membrane = paint("NY fabric roof", "e9e9e4")
    # The square opening is painted on a closed roof: void, apron and court.
    loft(membrane, [[(x*r, y*r, z) for x, y, _ in octagon(1, 0)] for r, z in ((79, 47), (74, 52.4))])
    block(void, -31, 31, -38, 38, 52.4, 52.7)
    block(court, -8, 8, -15, 15, 52.7, 52.8)
    block(apron, -21, 21, -34, 34, 52.66, 52.76)
    for s in sides:
        block(membrane, s*31, s*56, -39, 39, 52.4, 57)
        for y in range(-36, 40, 9):
            beam(white, (s*31, y, 57.2), (s*56, y, 57.2), .7, .5)
    for y in (-40, 40):
        beam(white, (-60, y, 54.6), (60, y, 54.6), 2, 4)
    solid(-70, 70, -70, 70, 38, 57)
    drums.extend([0, 0, 79, 79, .55, -3, 40])
    stand("TennisCenter")


def fairground():
    """The Unisphere, its fountain ring and orbit rings of stainless steel."""
    lands = [
        [(-168, 66), (-140, 70), (-95, 72), (-80, 62), (-64, 60), (-56, 52), (-70, 44), (-80, 32), (-81, 25), (-97, 26), (-97, 18), (-84, 10), (-105, 20), (-117, 32), (-124, 42), (-130, 55), (-150, 60)],
        [(-80, 9), (-62, 11), (-50, 1), (-35, -7), (-40, -22), (-56, -36), (-66, -54), (-74, -50), (-71, -20), (-81, -5)],
        [(-17, 15), (-6, 36), (10, 37), (32, 31), (43, 12), (51, 11), (40, -12), (32, -29), (18, -34), (12, -17), (9, 4), (-8, 5)],
        [(-10, 37), (-9, 44), (-2, 48), (8, 55), (12, 57), (6, 62), (20, 70), (45, 67), (70, 73), (105, 77), (140, 73), (178, 68), (162, 60), (142, 54), (130, 43), (122, 31), (108, 20), (104, 2), (98, 16), (90, 22), (80, 9), (73, 20), (60, 25), (52, 14), (44, 14), (35, 30), (36, 37), (26, 39), (18, 41), (10, 44)],
        [(114, -22), (131, -12), (142, -11), (153, -27), (147, -38), (131, -32), (116, -34)],
        [(-55, 60), (-22, 70), (-20, 80), (-60, 80), (-70, 76)],
    ]
    def inside(lon, lat):
        for poly in lands:
            hit = False
            for (x0, y0), (x1, y1) in zip(poly, poly[1:]+poly[:1]):
                if (y0 > lat) != (y1 > lat) and lon < (x1-x0)*(lat-y0)/(y1-y0)+x0:
                    hit = not hit
            if hit:
                return True
        return False
    r, h = 18.3, 25.
    tilt = radians(23.5)
    def at(lon, lat, q=r):
        a, b = radians(lon), radians(lat)
        x, y, z = q*cos(b)*cos(a), -q*cos(b)*sin(a), q*sin(b)
        return Vector((x*cos(tilt)+z*sin(tilt), y, h-x*sin(tilt)+z*cos(tilt)))
    for lon in range(-180, 180, 15):
        for lat in range(-75, 75, 15):
            beam(steel, at(lon, lat), at(lon, lat+15), .2, .3)
    for lat in range(-60, 75, 15):
        for lon in range(-180, 180, 15):
            beam(steel, at(lon, lat), at(lon+15, lat), .2, .3)
    step = 6
    for lon in range(-180, 180, step):
        for lat in range(-60, 84, step):
            if inside(lon+step/2, lat+step/2):
                loft(chrome, [[at(lon+i, lat+j, q) for i, j in ((0, 0), (step, 0), (step, step), (0, step))] for q in (r+.05, r+.35)])
    for k, lean in enumerate((.5, 1.1, -.35)):
        q = r+2.6+k*.7
        for i in range(48):
            a, b = tau*i/48, tau*(i+1)/48
            f = lambda t: Vector((q*cos(t), q*sin(t)*cos(lean), h+q*sin(t)*sin(lean)))
            beam(steel, f(a), f(b), .28, .28)
    for k in range(3):
        a = tau*k/3
        beam(steel, (7*cos(a), 7*sin(a), 0), (2.4*cos(a), 2.4*sin(a), h-r+.6), 1.5, 1.5)
    tube(granite, (0, 0, -1), (0, 0, .9), 47, 47, 64)
    tube(paint("NY fountain", "4d7886", .2), (0, 0, .9), (0, 0, 1.05), 45.6, 45.6, 64)
    for k in range(32):
        a = tau*k/32
        tube(paint("NY spray", "e3eef0"), (38*cos(a), 38*sin(a), 1), (36.4*cos(a), 36.4*sin(a), 7), .5, .12, 5)
    for k in range(12):
        a = tau*k/12
        box(warm, 41*cos(a), 41*sin(a), 1.4, 1.6, 1.6, .7)
    drums.extend([0, 0, r+1, r+1, 0, h-12, h+12])
    drums.extend([0, 0, 13, 13, 0, h-r, h+r])
    # New York State Pavilion: the ring of columns and three observation towers.
    px, py = 64, 312
    for k in range(16):
        a = tau*k/16
        x, y = px+52*cos(a), py+38*sin(a)
        tube(concrete, (x, y, -2), (x, y, 30), 1.9, 1.9, 12)
    for z, w in [(27.6, 1.7), (30, 2.4)]:
        for k in range(64):
            a, b = tau*k/64, tau*(k+1)/64
            beam(paint("NY pavilion yellow", "d9a743"), (px+52*cos(a), py+38*sin(a), z), (px+52*cos(b), py+38*sin(b), z), w, 1.4)
    drums.extend([px, py, 55, 41, .9, -2, 32])
    for k in range(24):
        a = tau*k/24
        beam(steel, (px+51*cos(a), py+37*sin(a), 29), (px+10*cos(a), py+8*sin(a), 27), .3, .3)
    for x, y, top in [(px+66, py-18, 69), (px+76, py-2, 56), (px+60, py+6, 25)]:
        tube(concrete, (x, y, -2), (x, y, top), 2.1, 2.1, 12)
        for z, w in [(top-5, 8.4), (top, 9.8)]:
            tube(concrete, (x, y, z), (x, y, z+1.1), w, w, 28)
            tube(paint("NY pavilion rust", "8f4a30"), (x, y, z+1.1), (x, y, z+2.4), w-.3, w-.3, 28)
        drums.extend([x, y, 3, 3, 0, -2, top])
        drums.extend([x, y, 9.8, 9.8, 0, top-5, top+3])
    stand("Fairground")


def coney_island():
    """The Parachute Jump, the Cyclone's timber hills, and the Wonder Wheel's frame."""
    red = paint("NY fairground red", "c8322b")
    z0, z1, base, head = 0, 78, 8.2, 3
    for k in range(6):
        a = tau*k/6
        foot = Vector((base*cos(a), base*sin(a), z0))
        tip = Vector((head*cos(a), head*sin(a), 72))
        beam(red, foot, tip, .8, .8)
        b = a+tau/6
        for i in range(12):
            t, u = i/12, (i+1)/12
            p = foot.lerp(tip, t)
            q = Vector((base*cos(b), base*sin(b), z0)).lerp(Vector((head*cos(b), head*sin(b), 72)), u)
            beam(red, p, q, .32, .32)
            beam(red, foot.lerp(tip, u), q, .26, .26)
    for k in range(12):
        a = tau*k/12
        beam(red, (2*cos(a), 2*sin(a), 73), (15*cos(a), 15*sin(a), 74.6), .6, 1.2)
        beam(red, (2*cos(a), 2*sin(a), 78), (15*cos(a), 15*sin(a), 75.2), .3, .4)
        b = tau*(k+1)/12
        beam(red, (15*cos(a), 15*sin(a), 75), (15*cos(b), 15*sin(b), 75), .5, .8)
        box(fairlight, 15.2*cos(a), 15.2*sin(a), 74, 1, 1, 1)
        for i in range(5):
            r = 8.2-5.2*(i+.5)/5
            box(fairlight, r*cos(a), r*sin(a), 72*(i+.5)/5, .7, .7, 1.4)
    tube(red, (0, 0, 72), (0, 0, 82), 1, .2, 6)
    solid(-6, 6, -6, 6, 0, 76)
    solid(-15, 15, -15, 15, 73, 76)
    # Pavilion round the foot.
    tube(red, (0, 0, -1), (0, 0, 6), 13, 13, 24)
    tube(white, (0, 0, 6), (0, 0, 6.8), 13.6, 13.6, 24)
    # Steeplechase Pier, a timber T running out past the breakers.
    planks, piles = paint("NY pier planks", "8f7f6a"), paint("NY pier piles", "4d4338")
    for x0, x1, y0, y1 in [(75, 87, 78, 312), (44, 118, 312, 328)]:
        block(planks, x0, x1, y0, y1, 1.5, 2.2, True)
        for i in range(int((y1-y0)/9)+1):
            for x in [x0+.6, x1-.6] if x1-x0 < 20 else [x0+.6, x0+18, x0+37, x0+55, x1-.6]:
                box(piles, x, y0+.5+i*min(9, y1-y0-1), -2.6, .6, .6, 8.2)
        for i in range(int((y1-y0)/26)+1):
            box(fairlight, x0+.4, y0+1+i*26, 5, .2, .2, 5.6)
    for x in (56, 104):
        block(white, x-10, x+10, 316, 324, 2.2, 5.4, True)
        block(copper, x-11, x+11, 315, 325, 5.4, 6., True)
    # The Wonder Wheel's A-frames; the wheel itself is a separate mesh that turns.
    wx, wy = 446, -113
    for s in sides:
        for t in sides:
            beam(steel, (wx+t*13, wy+s*3.4, 0), (wx, wy+s*2.2, 25.5), .9, .9)
        for z in (8, 16):
            w = 13*(1-z/25.5)
            beam(steel, (wx-w, wy+s*3, z), (wx+w, wy+s*3, z), .5, .5)
    block(red, wx-10, wx+10, wy-5, wy+5, -1, 3.4, True)
    solid(wx-22, wx+22, wy-3, wy+3, 5, 47)
    # The Cyclone: out and back along West 10th Street on white timber.
    cx, cy = 560, -146
    path = []
    def lane(points_, y, steps=14):
        for (x0, h0), (x1, h1) in zip(points_, points_[1:]):
            for i in range(steps):
                t = i/steps
                path.append(Vector((cx+y, cy+x0+(x1-x0)*t, h0+(h1-h0)*(.5-.5*cos(pi*t)))))
    def turnback(x, y0, y1, h, way):
        for i in range(10):
            a = pi*i/10
            path.append(Vector((cx+(y0+y1)/2-(y1-y0)/2*cos(a), cy+x+way*abs(y1-y0)/2*sin(a), h)))
    lane([(-62, 3), (-22, 26), (4, 4), (30, 20), (62, 15)], -24)
    turnback(62, -24, 8, 15, 1)
    lane([(62, 15), (36, 4), (8, 17), (-24, 4), (-62, 13)], 8)
    turnback(-62, 8, -8, 13, -1)
    lane([(-62, 13), (-36, 4), (-6, 13), (24, 3), (58, 10)], -8)
    turnback(58, -8, 24, 10, 1)
    lane([(58, 10), (30, 3), (0, 8), (-30, 2), (-62, 3)], 24)
    timber = paint("NY painted timber", "dedbd0")
    for i, (p, q) in enumerate(zip(path, path[1:])):
        side = (q-p).cross(Z).normalized()
        beam(red, p+side*.7, q+side*.7, .22, .3)
        beam(red, p-side*.7, q-side*.7, .22, .3)
        beam(timber, p-Z*.35, q-Z*.35, 3, .3)
        if i % 2 == 0:
            for s in sides:
                beam(timber, (p.x+side.x*s*1.5, p.y+side.y*s*1.5, 0), p+side*s*1.5, .26, .26)
            for h in range(3, int(p.z), 4):
                beam(timber, (p.x-side.x*1.5, p.y-side.y*1.5, h), (p.x+side.x*1.5, p.y+side.y*1.5, h), .16, .16)
            if i % 4 == 0 and p.z > 5:
                beam(timber, (p.x-side.x*1.5, p.y-side.y*1.5, 0), (q.x+side.x*1.5, q.y+side.y*1.5, p.z-1), .16, .16)
    solid(cx-28, cx+28, cy-66, cy+66, 0, 7)
    solid(cx-27, cx-21, cy-34, cy-10, 7, 26)
    stand("ConeyIsland")


def wonder_wheel():
    """Rim, spokes and cars around a hub at the origin; the runtime turns it."""
    rim = paint("NY wheel green", "4c8f84", .1)
    n, r = 16, 20.5
    for s in sides:
        for k in range(n*2):
            a, b = tau*k/(n*2), tau*(k+1)/(n*2)
            for q in (r, r*.62):
                beam(rim, (q*cos(a), s*1.7, q*sin(a)), (q*cos(b), s*1.7, q*sin(b)), .3, .4)
        for k in range(n):
            a = tau*k/n
            beam(rim, (0, s*1.7, 0), (r*cos(a), s*1.7, r*sin(a)), .26, .26)
            b = tau*(k+.5)/n
            beam(rim, (r*.62*cos(a), s*1.7, r*.62*sin(a)), (r*cos(b), s*1.7, r*sin(b)), .18, .18)
    tube(steel, (0, -2.6, 0), (0, 2.6, 0), 1.2, 1.2, 12)
    cars = [paint(f"NY wheel car {k}", c) for k, c in enumerate(("c8322b", "e8e4d6", "2b57a5"))]
    for k in range(24):
        a = tau*k/24
        q = r*.98 if k % 3 == 0 else r*.76
        box(cars[k % 3], q*cos(a), 0, q*sin(a), 2, 2.2, 2.2)
        box(fairlight, (r+.3)*cos(a), -1.9, (r+.3)*sin(a), .6, .3, .6)
        box(fairlight, (r+.3)*cos(a), 1.9, (r+.3)*sin(a), .6, .3, .6)
    stand("WonderWheel")


def riverside_church():
    """The Gothic bell tower over the Hudson."""
    m = limestone
    block(m, 4, 22, -46, 20, -4, 24, True)
    block(m, -2, 28, -46, 14, -4, 13, True)
    gable(copper, 3.4, 22.6, -47, 21, 24, 9, True)
    for s, x in ((-1, -2.1), (1, 28.1)):
        bays(stainedglass, (x, -44), (x, 12), 8, 3, 11, .4, lancet)
    for x in (3.9, 22.1):
        bays(stainedglass, (x, -44), (x, 18), 8, 15, 23, .45, lancet)
    x0, x1, y0, y1 = -25, -3, 21, 43
    shaft = wall("c3b79d", 4.4, 3.4, .32, .60, .06, "1b2228", "a89c80", .15)
    block(shaft, x0, x1, y0, y1, -4, 74, True)
    block(shaft, x0+1.6, x1-1.6, y0+1.6, y1-1.6, 74, 104, True)
    block(m, x0-.6, x1+.6, y0-.6, y1+.6, 73, 75)
    for i in (x0, x1):
        for j in (y0, y1):
            tube(m, (i, j, -4), (i, j, 80), 2, 1.6, 8)
            pyramid(m, i-1.4, i+1.4, j-1.4, j+1.4, 80, 7)
            k, l = i+(1.6 if i < -10 else -1.6), j+(1.6 if j < 30 else -1.6)
            tube(m, (k, l, 80), (k, l, 108), 1.3, 1.1, 8)
            pyramid(m, k-1, k+1, l-1, l+1, 108, 8)
    for p, q in (((x0+1.4, y0+1), (x0+1.4, y1-1)), ((x1-1.4, y0+1), (x1-1.4, y1-1)), ((x0+1, y0+1.4), (x1-1, y0+1.4)), ((x0+1, y1-1.4), (x1-1, y1-1.4))):
        bays(void, p, q, 3, 80, 101, .5, lancet)
    loft(copper, [rect(-14-w, -14+w, 32-w, 32+w, z) for z, w in ((104, 8), (114, 1), (121, .1))])
    solid(-18, -10, 28, 36, 104, 118)
    block(m, -3, 14, 20, 28, -4, 17, True)
    stand("RiversideChurch")


def st_john_divine():
    """The great unfinished cathedral: long nave, bare crossing, ring of chapels."""
    m = paint("NY cathedral stone", "a39d8e")
    block(m, -74, -12, -23, 23, -4, 30, True)
    block(m, -74, -12, -9, 9, 30, 46, True)
    gable(lead, -75, -11, -10, 10, 46, 8)
    block(m, -12, 28, -20, 20, -4, 42, True)
    dome(paint("NY tiled dome", "8c7f70"), 8, 0, 42, 17.6, 9, 32, k=6)
    block(m, 28, 58, -17, 17, -4, 28, True)
    block(m, 28, 58, -8, 8, 28, 40, True)
    gable(lead, 27, 59, -9, 9, 40, 7)
    loft(m, [ring(58, 0, z, 20, 20, 14) for z in (-4, 18)])
    loft(m, [ring(58, 0, z, 9, 9, 14) for z in (18, 38)])
    loft(lead, [ring(58, 0, z, r, r, 14) for z, r in ((38, 9.6), (46, .4))])
    drums.extend([58, 0, 20, 20, 0, -4, 18])
    for k in range(7):
        a = -pi/2+pi*k/6
        x, y = 58+22*cos(a), 22*sin(a)
        tube(m, (x, y, -4), (x, y, 14), 5.4, 5.4, 10)
        tube(lead, (x, y, 14), (x, y, 18), 5.7, .3, 10)
    for s in sides:
        loft(lead, [[(x, s*23.4, 30), (x, s*9, 30), (x, s*9, 35)] for x in (-74, -12)])
        bays(stainedglass, (-72, s*23.1), (-13, s*23.1), 8, 6, 26, .42, lancet)
        bays(stainedglass, (-72, s*9.1), (-13, s*9.1), 8, 35.6, 45, .46, lancet)
        for k in range(9):
            x = -73+k*7.5
            block(m, x-.9, x+.9, s*23, s*27, -4, 31)
            pyramid(m, x-1, x+1, s*25-1, s*25+1, 31, 6)
        # Stub towers of the west front.
        y = s*22
        block(m, -91, -74, y-9, y+9, -4, 54, True)
        for i in (-90.4, -74.6):
            for j in (y-8.4, y+8.4):
                block(m, i-1.4, i+1.4, j-1.4, j+1.4, 0, 58)
                pyramid(m, i-1.4, i+1.4, j-1.4, j+1.4, 58, 4)
        bays(void, (-91.1, y-9), (-91.1, y+9), 2, 32, 49, .4, lancet)
        plate(void, (-91.4, y-9), (-91.4, y+9), lancet(9, 7, 0, 16), -.4, .4)
    block(m, -91, -74, -13, 13, -4, 50, True)
    rose((-91.2, -13), (-91.2, 13), 13, 32, 6.4)
    plate(void, (-91.4, -13), (-91.4, 13), lancet(13, 9, 0, 21), -.4, .4)
    stand("StJohnDivine")


def intrepid():
    """The carrier museum at Pier 86: air wing, shuttle pavilion and Concorde."""
    hullgrey = paint("NY navy grey", "7b858a", .05)
    deckgrey = paint("NY flight deck", "4b5053")
    h = 133
    def hullring(z, k):
        return [(x*k, y*(.62+.38*k) if abs(x) < 120 else y*k, z) for x, y in [(-h+4, -8), (-h+24, -14), (70, -15), (108, -9), (h, 0), (108, 9), (70, 15), (-h+24, 14), (-h+4, 8)]]
    loft(hullgrey, [hullring(-2, .93), hullring(4, .97), hullring(13, 1)])
    plan = [(-h, -13), (-90, -17), (-30, -30), (22, -30), (26, -18), (66, -17), (126, -13), (133, -7), (133, 7), (126, 13),
            (60, 17), (30, 19), (-60, 20), (-62, 28), (-80, 28), (-82, 18), (-h, 14)]
    prism(hullgrey, [(x*.995, y*.985) for x, y in plan], 13, 16.4)
    prism(deckgrey, plan, 16.4, 16.9)
    solid(-133, 130, -15, 16, -2, 17)
    solid(-90, 24, -29, 20, 13, 17)
    for a, b in (((-126, 4), (22, -26)), ((-126, -8), (22, -14))):
        beam(chalk, (*a, 16.95), (*b, 16.95), .5, .06)
    for k in range(8):
        beam(chalk, (30+k*11, 0, 16.95), (36+k*11, 0, 16.95), .4, .06)
    # Island on the starboard side.
    block(hullgrey, -14, 24, 11, 19, 17, 25, True)
    block(hullgrey, -8, 18, 12, 18.4, 25, 32, True)
    block(clear, 14, 18.6, 11.6, 18.8, 27, 29.4)
    block(hullgrey, -4, 6, 12.6, 17.8, 32, 39, True)
    tube(dark, (1, 15.2, 39), (1, 15.2, 42), 2.4, 2.2, 10)
    tube(steel, (11, 15, 32), (11, 15, 55), .7, .25, 6)
    for z, w in ((42, 6), (47, 4), (51, 2.4)):
        beam(steel, (11-w, 15, z), (11+w, 15, z), .4, .5)
    beam(steel, (8, 15, 45), (14, 15, 45), 4.4, .3)
    solid(9, 13, 13, 17, 32, 54)
    # Parked aircraft.
    def jet(x, y, a, m, size=1.):
        c, s = cos(a)*size, sin(a)*size
        def at(u, v, z):
            return (x+u*c-v*s, y+u*s+v*c, 17+z*size)
        for u0, u1, r0, r1 in [(8.4, 4, .1, .8), (4, -6, .8, .9), (-6, -8.4, .9, .6)]:
            tube(m, at(u0, 0, 1.9), at(u1, 0, 1.9), max(r0, .02)*size, r1*size, 8)
        for t in sides:
            loft(m, [[at(2.4, t*.6, z), at(-3.4, t*.6, z), at(-4.6, t*5.2, z), at(-2.6, t*5.2, z)] for z in (1.8, 2)])
            loft(m, [[at(-6, t*.5, z), at(-8.2, t*.5, z), at(-8.8, t*2.6, z), at(-7.8, t*2.6, z)] for z in (1.9, 2.05)])
        loft(m, [[at(-4.6, t*.08, 2.6), at(-8, t*.08, 2.6), at(-8.8, t*.08, 5), at(-7.4, t*.08, 5)] for t in sides])
        loft(void, [[at(4.6, t*.4, 2.5), at(1.4, t*.4, 2.6), at(2, t*.2, 3.3), at(3.6, t*.2, 3.2)] for t in sides])
        for u, v in ((5, 0), (-1.6, 1.3), (-1.6, -1.3)):
            beam(void, at(u, v, 0), at(u, v, 1.5), .22, .22)
    navy, sand = paint("NY jet grey", "a9b1b4", .1), paint("NY jet white", "dfe0dc", .1)
    for i, (x, y, a) in enumerate([(116, 5, 2.7), (103, -7, 2.6), (90, 7, 2.7), (76, -8, 2.5), (62, 8, 2.8), (46, -9, 2.6), (32, -1, 3), (14, -22, 1.2),
                                   (0, -21, 1.3), (-15, -21, 1.1), (-30, -19, 1.2), (-46, -14, 1), (-34, 11, -1.4), (-50, 13, -1.6)]):
        jet(x, y, a, (navy, sand)[i % 2], 1+.12*(i % 3))
    # The Enterprise's pavilion on the stern.
    rows = [[(x, -13*cos(t), 16.9+11.5*max(0, sin(t))) for t in [pi*k/10 for k in range(11)]] for x in (-126, -92)]
    loft(white, rows)
    solid(-126, -92, -12, 12, 17, 27)
    # Concorde on the pier beside the ship.
    cx, cy, cz = -36, 52, 4.6
    shape = paint("NY airliner white", "ecece8", .1)
    for (a, ra, za), (b, rb, zb) in zip([(-31, .15, 2), (-24, 1, 1.4), (-14, 1.45, 1), (14, 1.45, 1), (24, 1.1, .8), (29, .3, .2)],
                                        [(-24, 1, 1.4), (-14, 1.45, 1), (14, 1.45, 1), (24, 1.1, .8), (29, .3, .2), (31, .05, 0)]):
        tube(shape, (cx+a, cy, cz+za), (cx+b, cy, cz+zb), ra, rb, 14)
    for t in sides:
        loft(shape, [[(cx+16, cy+t*1.2, z), (cx-4, cy+t*5, z), (cx-15, cy+t*12.6, z), (cx-20, cy+t*12.6, z), (cx-21, cy+t*1.2, z)] for z in (cz+.2, cz+.6)])
        block(gear, cx-20, cx-9, cy+t*6.4-1.4, cy+t*6.4+1.4, cz-1.2, cz+.2)
    loft(shape, [[(cx-14, cy+t*.15, cz+2), (cx-25, cy+t*.15, cz+2), (cx-27, cy+t*.1, cz+7.6), (cx-23.6, cy+t*.1, cz+7.6)] for t in sides])
    for x, y in ((14, 0), (-10, 3.6), (-10, -3.6)):
        beam(steel, (cx+x, cy+y, 2.4), (cx+x, cy+y, cz+.4), .4, .4)
    solid(cx-26, cx+28, cy-2, cy+2, 2, 8)
    stand("Intrepid")


def ellis_island():
    """The immigration hall: brick and limestone under four copper cupolas."""
    faced = wall("9d5b45", 5., 3.4, .46, .60, .08, "20262b", "b59b80", .6)
    block(faced, -20, 20, -16, 26, -3, 19, True)
    hip(slateroof, -21, 21, -17, 27, 19, 7, 12, 12)
    for s in sides:
        block(faced, s*20, s*59, -14, 20, -3, 12, True)
        hip(slateroof, min(s*19, s*60), max(s*19, s*60), -15, 21, 12, 5, 8, 12)
    for y in (-16.6, 26.6):
        for k in (-1, 0, 1):
            plate(limestone, (k*11-5, y), (k*11+5, y), arch(5, 9.4, 0, 16.6, 10), -.5, .5)
            plate(void, (k*11-5, y), (k*11+5, y), arch(5, 7.4, 1, 15.4, 10), -.8, .8)
        block(limestone, -21, 21, y-.5, y+.5, 17.4, 19.4)
    for i in (-19, 19):
        for j in (-14.6, 24.6):
            block(faced, i-3.4, i+3.4, j-3.4, j+3.4, -3, 26, True)
            block(limestone, i-3.8, i+3.8, j-3.8, j+3.8, 25.4, 27)
            tube(limestone, (i, j, 27), (i, j, 31), 2.8, 2.8, 8)
            around(void, i, j, 8, 2.8, 27.6, 30.6, .5, arch, 0)
            dome(copper, i, j, 31, 3.1, 4.2, 12, k=5)
            tube(copper, (i, j, 35), (i, j, 41), .7, .06, 6)
    beam(steel, (0, 34, 0), (0, 34, 24), .3, .3)
    block(flags[0], 0, 5, 33.95, 34.05, 20, 23)
    stand("EllisIsland")


def little_island():
    """A park carried over the river on concrete tulips."""
    cup = paint("NY tulip concrete", "cdc8ba")
    outline = [(-63, -67), (-51, -62), (-39, -54), (-27, -48), (-17, -41), (-10, -36), (-6, -37), (6, -29), (11, -26), (23, -20), (17, -7), (9, 3), (5, 14),
               (-3, 26), (-7, 38), (-16, 53), (-24, 66), (-44, 55), (-55, 48), (-65, 44), (-77, 36), (-89, 30), (-99, 23), (-109, 19), (-103, 6), (-95, -4),
               (-92, -16), (-85, -28), (-79, -41), (-72, -51), (-67, -61)]
    def inside(x, y):
        hit = False
        for (x0, y0), (x1, y1) in zip(outline, outline[1:]+outline[:1]):
            if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0:
                hit = not hit
        return hit
    def lift(x, y):
        # The four corners rise at different heights; the lawn dips between.
        u, v = (x+44)/66, (y+2)/66
        return 7.4+5.6*max(0, u-v*.8)**2+6.4*max(0, -u-v*.4)**2+3*v*v+.9*sin(x*.13)*cos(y*.11)
    a = radians(29)
    spots = []
    for i in range(-14, 15):
        for j in range(-14, 15):
            u, v = (i+.5*(j % 2))*6.6, j*5.72
            x, y = -44+u*cos(a)-v*sin(a), -1+u*sin(a)+v*cos(a)
            if inside(x, y):
                spots.append((x, y, lift(x, y)))
    for k, (x, y, z) in enumerate(spots):
        loft(cup, [ring(x, y, h, r, r, 6, pi/6+a) for h, r in ((-2, .5), (z-3.6, .55), (z-2, 1.5), (z-.3, 3.6), (z, 3.75))])
        planted = (k*7919) % 11
        surface = paving if abs((x+44)*.6+(y+2)*.9) < 4 else (grass if planted < 8 else bright)
        loft(surface, [ring(x, y, h, 3.8, 3.8, 6, pi/6+a) for h in (z, z+.35)])
        if planted < 3 and surface != paving:
            tube(dark, (x, y, z), (x, y, z+2.4), .2, .16, 5)
            loft(leaf, [ring(x, y, z+h, r, r, 7, planted) for h, r in ((1.8, .8), (3.4, 2.3), (5, 1.9), (6.4, .3))])
    drums.extend([-44, -1, 47, 47, 0, 0, 9])
    stand("LittleIsland")


def hell_gate():
    """The 1916 railway arch and its long viaduct over Randalls Island."""
    iron_ = paint("NY hell gate red", "6d4a45", .2)
    way = [(1140, 1560, 14), (1020, 1316, 17), (910, 1074, 21), (800, 882, 25), (676, 702, 29), (576, 582, 33), (434, 435, 38), (214, 214, 42), (-90, -88, 42),
           (-200, -188, 42), (-271, -275, 42), (-320, -374, 41.6), (-353, -481, 41), (-359, -588, 40), (-346, -696, 39), (-308, -806, 37.6), (-230, -936, 36),
           (-90, -1137, 33), (54, -1334, 30), (165, -1475, 28), (300, -1615, 25), (434, -1735, 22), (684, -1958, 17), (838, -2156, 13), (1015, -2387, 8)]
    path = [Vector(p) for p in way]
    mid = Vector((8, 10, 42))
    along = Vector((-.708, -.706, 0)).normalized()
    across = Vector((along.y, -along.x, 0))
    half = 149.
    for a, b in zip(path, path[1:]):
        beam(gear, a-Z*1.1, b-Z*1.1, 18, 2.2)
        for s in (-1, -.4, .4, 1):
            side = (b-a).cross(Z).normalized()*(6.2*s)
            beam(iron_, a+side+Z*.2, b+side+Z*.2, .4, .3)
        length = (b-a).length
        for k in range(int(length/32)+1):
            p = a.lerp(b, (k+.5)/(int(length/32)+1))
            if (Vector((p.x, p.y, 42))-mid).length < half+26:
                continue
            side = (b-a).cross(Z).normalized()
            for s in sides:
                q = p+side*6*s
                tube(concrete, (q.x, q.y, -4), (q.x, q.y, p.z-2), 2.1, 1.7, 8)
            beam(concrete, p-side*8.4-Z*3, p+side*8.4-Z*3, 3.4, 2.4)
    # Granite portal towers.
    for t in sides:
        c = mid+along*t*(half+9)
        for s in sides:
            q = c+across*s*9.6
            loft(granite, [[q+along*(i*w)+across*(j*d)+Z*(h-42) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, w, d in ((-6, 10, 6), (44, 8.4, 5), (67, 7.6, 4.6))])
            drum(q.x, q.y, 6.5, -6, 67)
        beam(granite, c-across*15+Z*21, c+across*15+Z*21, 15, 8)
        beam(limestone, c-across*16+Z*26, c+across*16+Z*26, 17, 1.6)
        beam(granite, c-across*14+Z*28.6, c+across*14+Z*28.6, 13, 4)
    # Twin crescent trusses with hangers down to the ballasted deck.
    n = 23
    for s in sides:
        rail = across*s*9.2
        last = None
        for k in range(n+1):
            t = 2*k/n-1
            p = mid+along*(t*half)+rail
            low = p+Z*(8-42+59*(1-t*t))
            high = p+Z*(8-42+59*(1-t*t)+12+16*t*t)
            beam(iron_, low, high, .8, .8)
            drum(p.x, p.y, 6.6, low.z-1, high.z+1)
            if low.z > 44:
                beam(iron_, (p.x, p.y, 42), low, .5, .5)
            elif low.z < 38:
                beam(iron_, low, (p.x, p.y, 41), .7, .7)
            if last:
                beam(iron_, last[0], low, 1.9, 2.2)
                beam(iron_, last[1], high, 1.4, 1.5)
                beam(iron_, last[0] if k % 2 else last[1], high if k % 2 else low, .7, .7)
            last = (low, high)
            if s > 0 and k % 2 == 0 and high.z > 50:
                beam(iron_, high, high-rail*2, .8, .8)
            if k % 3 == 0:
                box(warm, *high, 1, 1, 1)
    stand("HellGate", ramps=[[v for p in path for v in p]])


bright = paint("NY mown lawn", "5f8440")
slateroof = paint("NY slate", "59626a", .05)
stainedglass = glow("4a66b8", .9, "252d42")
lights_ = glow("f2f6ff", 7., "cfd3d4")
fairlight = glow("ffdca0", 6., "e8e0cc")
leaf = paint("NY tree crown", "3d5c2b")
flags = [paint("NY flag 0", "b3262e")]
screens = [paint(f"NY screen|{k}", "1a1c20") for k in range(2)]

for build in (yankee_stadium, citi_field, tennis_center, fairground, coney_island, wonder_wheel, riverside_church, st_john_divine,
              intrepid, ellis_island, little_island, hell_gate):
    build()
export("boroughs")

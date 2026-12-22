# Blender payload: the East Bay's landmarks and the museum ships.
aluminium = paint("SF bright steel", "cfd6da", .6)
white_ = paint("SF white paint", "ecebe4")
glaze = paint("SF dark glazing", "2d3b43", .4)
pale_ = paint("SF campus granite", "d3cec0")
trim = paint("SF civic trim", "ddd9cd")
crown_ = paint("SF tree crown", "3c5c30")
trunk = paint("SF trunk", "6b5a45")


def corners(x0, x1, y0, y1):
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(p[k], p[(k+1) % 4]) for k in range(4)]


def sather_tower():
    """Berkeley's campanile."""
    block(pale_, -8, 8, -8, 8, -5, 1.4, True)
    block(pale_, -5.4, 5.4, -5.4, 5.4, 0, 62, True)
    for a, b in corners(-5.4, 5.4, -5.4, 5.4):
        for s in (1.2, 4, 6.8, 9.6):
            plate(trim, a, b, [(s-.5, 4), (s+.5, 4), (s+.5, 58), (s-.5, 58)], -.35, .35)
        for s in (2.6, 5.4, 8.2):
            for z in range(8, 58, 7):
                plate(glaze, a, b, [(s-.35, z), (s+.35, z), (s+.35, z+2.6), (s-.35, z+2.6)], -.12, .12)
        disc(dark, a, b, 5.4, 61, 2.7, -.3, .3, 24)
        disc(glow("fff2cf", 2., "efe9d8"), a, b, 5.4, 61, 2.35, -.42, .42, 24)
        for s in (3, 5.4, 7.8):
            plate(void, a, b, arch(s, 1.7, 65.6, 73), -.2, .2)
    block(pale_, -5.4, 5.4, -5.4, 5.4, 62, 75, True)
    for z in (64, 74.4):
        block(trim, -6, 6, -6, 6, z, z+1)
    for x in sides:
        for y in sides:
            pyramid(trim, x*5.2-.7, x*5.2+.7, y*5.2-.7, y*5.2+.7, 75.4, 6)
    pyramid(pale_, -4.6, 4.6, -4.6, 4.6, 75.4, 15, .1)
    tube(glow("ffe9b8", 5., "e8dcb8"), (0, 0, 90), (0, 0, 92), .5, .5, 8)
    tube(bronze, (0, 0, 92), (0, 0, 94), .5, .05, 8)
    solid(-3, 3, -3, 3, 75, 90)
    stand("SatherTower")


def tribune():
    """The Oakland Tribune: brick, a copper mansard and neon on four sides."""
    red = wall("9a5a44", 3.8, 2.7, .46, .58, .05, "262c30", "874d3a", .5)
    rise(red, [(-14, 14, -16, 16, 26), (-13, 13, -14, 14, 31)], trim)
    block(red, -8, 8, -11, 7, 0, 74, True)
    block(trim, -8.6, 8.6, -11.6, 7.6, 62, 63)
    block(trim, -8.6, 8.6, -11.6, 7.6, 73.4, 74.6)
    neon = glow("ff3c2a", 6., "b23b2c")
    for a, b in corners(-8, 8, -11, 7):
        length = (Vector(b)-Vector(a)).length
        disc(dark, a, b, length/2, 68.4, 3.6, -.25, .25, 24)
        disc(glow("fff0c8", 2., "efe8d4"), a, b, length/2, 68.4, 3.2, -.36, .36, 24)
        for k in range(7):
            plate(neon, a, b, [(1.6+k*1.95, 57), (2.9+k*1.95, 57), (2.9+k*1.95, 60), (1.6+k*1.95, 60)], -.4, .4)
    loft(copper, [rect(-8.4, 8.4, -11.4, 7.4, 74.6), rect(-6, 6, -9, 5, 86)])
    block(copper, -6.4, 6.4, -9.4, 5.4, 86, 87)
    solid(-7, 7, -10, 6, 74, 87)
    tube(aluminium, (0, -2, 87), (0, -2, 100), .3, .08, 6)
    stand("TribuneTower")


def oakland_city_hall():
    """The wedding cake: podium, office shaft and baroque clock tower."""
    ashlar = wall("d2cbba", 3.9, 2.6, .46, .60, .05, "272d30", "bfb8a7", .5)
    rise(ashlar, [(-24, 24, -28, 28, 16), (-12, 12, -19.5, 19.5, 70), (-10, 10, -16, 16, 74)], trim)
    columns(trim, (-19, 28.8), (19, 28.8), 8, 2, 13, .8)
    block(trim, -21, 21, 27, 30, 13, 16)
    block(trim, -8, 8, -10, 10, 74, 77, True)
    block(ashlar, -5.4, 5.4, -5.4, 5.4, 77, 89, True)
    for a, b in corners(-5.4, 5.4, -5.4, 5.4):
        columns(trim, (a[0]*1.08, a[1]*1.08), (b[0]*1.08, b[1]*1.08), 4, 77, 86, .42, 6)
        disc(glow("fff0c8", 2., "efe8d4"), a, b, 5.4, 81.6, 1.7, -.3, .3, 20)
    block(trim, -6.6, 6.6, -6.6, 6.6, 86, 87.4)
    tube(trim, (0, 0, 87), (0, 0, 91), 3.4, 3.2, 12)
    dome(copper, 0, 0, 91, 3.2, 3.4, 16)
    tube(gilding, (0, 0, 94), (0, 0, 98), .3, .1, 6)
    stand("OaklandCityHall")


def kaiser_center():
    """A curved slab of white aluminium above the lake."""
    skin = wall("dfe2e3", 3.9, 1.9, .84, .50, .30, "4c626d", "d2d6d8", 1)
    n = 22
    def bow(z, grow=0.):
        front, back = [], []
        for i in range(n+1):
            u = -61+122*i/n
            c = 13*(1-(u/61)**2)
            front.append((u, -8.5-c-grow, z))
            back.append((u, 9.5-c+grow, z))
        return front+back[::-1]
    loft(skin, [bow(-5), bow(112)])
    loft(white_, [bow(112, .8), bow(113.6, .8)])
    block(gear, -20, 20, -18, -6, 113, 119, True)
    block(white_, -18, 4, 8, 50, -5, 14, True)
    block(grass, -17, 3, 10, 49, 14, 14.5)
    for k in range(9):
        x, y = -15+(k*7 % 17), 13+k*4
        loft(crown_, [ring(x, y, 14+5*t, 5*q, 5*q, 7, k) for t, q in ((0, .1), (.4, .4), (.75, .33), (1, .05))])
    for k in range(6):
        x0 = -61+k*122/6
        u = x0+122/12
        c = 13*(1-(u/61)**2)
        solid(x0, x0+122/6, -9-c, 10-c, -5, 114)
    stand("KaiserCenter")


def christ_the_light():
    """Two glass spheres' arcs leaning together over a reliquary wall."""
    skin = wall("b9c8c8", 2.2, 1.4, .92, .9, .5, "5f8288", "93a8aa", .5)
    block(concrete, -26, 26, -34, 34, -5, 3.6, True)
    def lens(z, w, d, n=12):
        ring_ = []
        for s in sides:
            for i in range(n):
                t = -1+2*i/n
                ring_.append((s*w*(1-t*t), s*t*d, z))
        return ring_
    rows = [lens(z, w, d) for z, w, d in ((3, 14.5, 27), (12, 14.6, 25.4), (22, 13.4, 23), (32, 10.6, 20), (40, 7, 17))]
    loft(skin, rows)
    for a, b in zip(rows, rows[1:]):
        for k in range(0, 24, 2):
            beam(aluminium, a[k], b[k], .3, .4)
    for z, w, d in ((3, 15.6, 29), (8, 16, 28), (13, 16, 27)):
        loft(aluminium, [lens(z, w, d), lens(z+.5, w, d)])
    loft(clear, [lens(40, 6.8, 16.6), lens(41.4, 5.6, 15)])
    for z0, z1, w, d in ((3, 22, 10, 18), (22, 41, 7.5, 14)):
        solid(-w, w, -d, d, z0, z1)
    stand("ChristTheLight")


def coliseum():
    """The concrete bowl half sunk in its berm, and the arena beside it."""
    raw = paint("SF raw concrete", "aaa499")
    seats = paint("SF coliseum seats", "3f5f4c")
    turf, clay = paint("SF mown lawn", "4f8038"), paint("SF clay", "a4623f")
    tube(turf, (0, 0, -4), (0, 0, .5), 88, 88, 48)
    loft(clay, [ring(0, 48, z, 26, 24, 24) for z in (.5, .62)])
    loft(turf, [ring(0, 46, z, 15, 14, 4, pi/4) for z in (.62, .7)])
    n = 60
    for k, (r0, z0, r1, z1, m) in enumerate(((88, 1, 112, 9, seats), (112, 11, 128, 19, seats), (128, 19.4, 142, 26, seats))):
        for i in range(n):
            a0, a1 = tau*i/n, tau*(i+1)/n
            open_ = k > 0 and .36*tau < (a0+tau/4+tau/2) % tau < .64*tau
            top = z1+(9 if open_ and k == 2 else 0)
            quad = [(r*cos(a), r*sin(a), z) for r, a, z in ((r0, a0, z0), (r0, a1, z0), (r1, a1, top), (r1, a0, top))]
            start = len(points)
            points.extend(quad)
            faces.append((start, start+1, start+2, start+3))
            colors.append(m)
            points.extend([(x, y, z-1.2) for x, y, z in quad])
            faces.append((start+7, start+6, start+5, start+4))
            colors.append(raw)
            if k == 2:
                points.extend([(141.6*cos(a0), 141.6*sin(a0), -5), (141.6*cos(a1), 141.6*sin(a1), -5), (141.6*cos(a1), 141.6*sin(a1), top), (141.6*cos(a0), 141.6*sin(a0), top)])
                faces.append((start+8, start+9, start+10, start+11))
                colors.append(raw)
    for i in range(n):
        a = tau*i/n
        beam(raw, (143*cos(a), 143*sin(a), -4), (142*cos(a), 142*sin(a), 26), 1., 2.)
    for r in (142.4,):
        for i in range(n):
            a0, a1 = tau*i/n, tau*(i+1)/n
            beam(white_, (r*cos(a0), r*sin(a0), 26.6), (r*cos(a1), r*sin(a1), 26.6), 1.8, 1.2)
    lamps = glow("f4f7ff", 6., "dfe3e4")
    for i in range(6):
        a = tau*(i+.5)/6
        x, y = 144*cos(a), 144*sin(a)
        beam(gear, (x, y, -3), (x, y, 45), 1.4, 1.4)
        t = Vector((-sin(a), cos(a)))*9
        beam(lamps, (x-t.x-cos(a), y-t.y-sin(a), 44), (x+t.x-cos(a), y+t.y-sin(a), 44), .5, 5)
        drum(x, y, 2.4, -3, 47)
    drums.extend([0, 0, 144, 144, 112/144, -5, 26])
    stand("Coliseum")

    drum_glass = wall("a7b2b6", 12, 5.2, .95, .95, .4, "33474f", "8a979c", .4)
    r = 62.
    tube(drum_glass, (0, 0, -4), (0, 0, 27), r, r, 64)
    n = 32
    for i in range(n):
        a0, a1 = tau*i/n, tau*(i+1)/n
        for p, q in ((a0, a1), (a1, a0)):
            beam(raw, ((r+2)*cos(p), (r+2)*sin(p), -3), ((r+2)*cos(q), (r+2)*sin(q), 26), 1.1, 1.1)
    tube(raw, (0, 0, 26), (0, 0, 31), r+3, r+3, 64)
    tube(paint("SF arena roof", "c9cdce"), (0, 0, 31), (0, 0, 31.4), r+2.6, 6, 64)
    tube(raw, (0, 0, 31), (0, 0, 33), 7, 6, 24)
    drum(0, 0, r+3, -4, 31.6)
    stand("OaklandArena")


def oakland_temple():
    """Five gilded spires over a stepped granite garden."""
    stone_ = paint("SF white granite", "e6e4db")
    block(stone_, -31, 31, -44, 44, -6, 3, True)
    block(stone_, -24, 24, -30, 30, 3, 13, True)
    block(stone_, -15, 15, -20, 20, 13, 24, True)
    for a, b in corners(-24, 24, -30, 30):
        bays(glaze, a, b, 9, 4, 11.4, .28, None, .15)
    blue_ = paint("SF temple blue", "3d5a86", .2)
    for x, y, h, w in ((0, 0, 52, 4.4), (-19, -25, 32, 3), (19, -25, 32, 3), (-19, 25, 32, 3), (19, 25, 32, 3)):
        z0 = 24 if h > 40 else 13
        block(stone_, x-w, x+w, y-w, y+w, z0-10, z0+3, True)
        pyramid(gilding, x-w*.9, x+w*.9, y-w*.9, y+w*.9, z0+3, h-z0-3, .03)
        for a, b in corners(x-w, x+w, y-w, y+w):
            plate(blue_, a, b, [(w*.6, z0-6), (w*1.4, z0-6), (w*1.4, z0+2), (w*.6, z0+2)], -.12, .12)
        drum(x, y, w*.5, z0, h-4)
    for k in range(18):
        x, y = -36+72*(k % 2), -40+(k//2)*10
        tube(trunk, (x, y, -3), (x, y, 8), .3, .25, 5)
        loft(crown_, [ring(x, y, z, r, r, 7, k) for z, r in ((7.4, .4), (8.6, 2.2), (9.8, .4))])
    stand("OaklandTemple")


def claremont():
    """The white hotel against the Berkeley hills."""
    boards = wall("eceae2", 3.4, 2.6, .44, .54, .06, "2f3a40", "e2dfd6", .3)
    roof = paint("SF hotel roof", "7c8482", .1)
    for x0, x1, y0, y1, h in ((-14, 14, -78, 78, 19), (-40, -14, -20, 4, 17), (14, 40, 28, 50, 17)):
        block(boards, x0, x1, y0, y1, -8, h, True)
        gable(roof, x0-.8, x1+.8, y0-.8, y1+.8, h, 8, y1-y0 > x1-x0)
    for k in range(9):
        y = -70+k*17
        for s in sides:
            block(boards, min(s*8, s*14), max(s*8, s*14), y-3.4, y+3.4, 18, 23.4)
            loft(roof, [[(s*x, y-4, 23), (s*x, y+4, 23), (s*x, y, 26.4)] for x in (4, 14.6)])
    block(boards, -7, 7, -12, 2, 15, 41, True)
    block(white_, -8, 8, -13, 3, 33, 34)
    block(white_, -8, 8, -13, 3, 40.4, 41.6)
    pyramid(roof, -8, 8, -13, 3, 41.6, 11, .05)
    tube(aluminium, (0, -5, 52), (0, -5, 57), .16, .06, 5)
    stand("Claremont")


def hull(m, stations, deck, keel):
    """Half breadths along X, mirrored; decks may sheer up at the ends."""
    rows = []
    for x, w, z in stations:
        rows.append([(x, -w, z), (x, -w*.96, (z+keel)/2), (x, -w*.6, keel), (x, w*.6, keel), (x, w*.96, (z+keel)/2), (x, w, z)])
    loft(m, rows)


def uss_hornet():
    """CV-12, an Essex-class ship at her berth in Alameda; bow to the west."""
    grey, deck_ = paint("SF haze grey", "8d959a", .1), paint("SF flight deck", "4b4f52")
    hull(grey, [(-131, 1, 13), (-118, 8, 12.4), (-90, 14, 12), (-40, 15.6, 12), (60, 15.6, 12), (104, 13, 12), (128, 9, 12)], 12, -3)
    plan = [(-133, -11), (-120, -16), (-40, -20), (10, -21), (84, -20), (132, -14), (132, 15), (70, 17), (40, 17), (22, 29), (-46, 29), (-62, 17), (-120, 14), (-133, 10)]
    prism(grey, plan, 14.4, 16.6)
    prism(deck_, [(x*.998, y*.985) for x, y in plan], 16.6, 16.9)
    block(grey, -100, 110, -14.6, 14.6, 11, 14.6)
    for k in range(6):
        for s in sides:
            block(void, -84+k*30, -66+k*30, s*14.7-.1, s*14.7+.1, 11.6, 14.2)
    beam(white_, (-128, -2, 17), (128, 0, 17), .5, .08)
    for k in range(26):
        beam(white_, (-120+k*9.4, 5.4, 17), (-115.6+k*9.4, 5.4, 17), .4, .08)
    # Island on the starboard side, north of the centreline here.
    block(grey, -16, 24, -20, -12, 16.6, 24, True)
    block(grey, -10, 16, -19, -13, 24, 29, True)
    block(glaze, -10.2, 4, -19.2, -12.8, 26.4, 27.8)
    loft(grey, [rect(4, 17, -18.6, -13.4, 29), rect(6, 17, -18, -14, 38)])
    tube(gear, (-2, -16, 29), (-2, -16, 50), .6, .3, 8)
    for z, w in ((36, 5), (41, 3.6), (46, 2.2)):
        beam(gear, (-2, -16-w, z), (-2, -16+w, z), .3, .3)
    beam(gear, (-5, -16, 39), (1, -16, 39), .3, 2.4)
    solid(-4, 0, -18, -14, 29, 50)
    solid(4, 17, -19, -13, 29, 38)
    for x, y, a in ((-96, 4, .3), (-70, 9, .4), (-52, 9, .4), (-34, 10, .4), (-14, 20, 1.2), (56, 8, .5), (74, 8, .5), (92, 7, .5)):
        c, s = cos(a+pi), sin(a+pi)
        def at(u, v, z):
            return (x+u*c-v*s, y+u*s+v*c, z)
        jet = paint(f"SF museum jet {int(x) % 2}", ("b9bfc2", "3f5670")[int(x) % 2], .2)
        tube(jet, at(-7, 0, 19), at(4, 0, 19), .8, .8, 8)
        tube(jet, at(4, 0, 19), at(8, 0, 18.9), .8, .1, 8)
        loft(jet, [[at(1.5, 0, z), at(-3, -5, z), at(-5, -5, z), at(-4.6, 0, z), at(-5, 5, z), at(-3, 5, z)] for z in (18.9, 19.1)])
        loft(jet, [[at(-4.6, -.1, 19.6), at(-7, -.1, 19.6), at(-7.4, -.1, 22.6), at(-6.2, -.1, 22.6)], [at(-4.6, .1, 19.6), at(-7, .1, 19.6), at(-7.4, .1, 22.6), at(-6.2, .1, 22.6)]])
    solid(-131, 131, -15, 15, -3, 17)
    solid(-46, 40, 15, 29, 14, 17)
    solid(-100, 110, -20, -14, 14, 17)
    stand("USSHornet")


def balclutha():
    """The steel full-rigger of 1886 at Hyde Street Pier."""
    black, red, buff = paint("SF hull black", "22262a", .1), paint("SF boot red", "7f3028"), paint("SF spar buff", "c79a5c")
    hull(black, [(-39, .5, 6.6), (-33, 3.6, 5.6), (-18, 5.8, 4.8), (12, 5.9, 4.6), (28, 5, 5.2), (38, 2.6, 6.2)], 5, .3)
    hull(red, [(-37, .4, .6), (-32, 3, .6), (-18, 5.6, .6), (12, 5.7, .6), (28, 4.6, .6), (36, 2, .6)], .6, -2)
    prism(paint("SF ship deck", "a58a63"), [(-36, -1.6), (-18, -5.3), (12, -5.4), (28, -4.5), (37, -2), (37, 2), (28, 4.5), (12, 5.4), (-18, 5.3), (-36, 1.6)], 4.4, 4.9)
    for x0, x1, w in ((-34, -28, 2.2), (-10, -2, 2.6), (24, 36, 2.4)):
        block(white_, x0, x1, -w, w, 4.8, 7.2)
    beam(buff, (-38, 0, 6.6), (-52, 0, 11), .5, .5)
    for x, h in ((-20, 42), (2, 44), (22, 38)):
        tube(buff, (x, 0, 4), (x, 0, h*.52), .45, .36, 8)
        tube(buff, (x, 0, h*.5), (x, 0, h), .32, .1, 8)
        for t, w in ((.28, 13), (.46, 11.4), (.56, 10.4), (.7, 8.4), (.84, 6)):
            tube(buff, (x-.3, -w, h*t), (x-.3, 0, h*t), .1, .22, 6)
            tube(buff, (x-.3, 0, h*t), (x-.3, w, h*t), .22, .1, 6)
            tube(white_, (x-.3, -w*.86, h*t+.35), (x-.3, w*.86, h*t+.35), .3, .3, 6)
        for s in sides:
            for d in (1.5, 3, 4.5):
                beam(dark, (x+d, s*5.4, 5), (x+.2, 0, h*(.5 if d < 4 else .9)), .1, .1)
        drum(x, 0, 1.2, 4, h)
    for a, b in (((-52, 0, 11), (-20, 0, 38)), ((-46, 0, 9), (-20, 0, 22)), ((-20, 0, 40), (2, 0, 24)), ((2, 0, 42), (22, 0, 20))):
        beam(dark, a, b, .1, .1)
    solid(-38, 38, -5.5, 5.5, -1, 7)
    stand("Balclutha")

    # The walking-beam ferry Eureka, white and four decks high.
    hull(white_, [(-44, 3, 4), (-34, 10, 3.6), (-10, 12.4, 3.4), (20, 12.4, 3.4), (36, 9, 3.6), (45, 3, 4)], 3, -1)
    rooms = wall("eeece3", 3.2, 1.8, .62, .56, .1, "33424a", "e2dfd5", .3)
    block(rooms, -36, 37, -10.6, 10.6, 3.6, 10, True)
    block(white_, -38, 39, -11.4, 11.4, 10, 10.5)
    block(white_, -26, 27, -7, 7, 10.4, 13.2, True)
    for x in (-24, 25):
        block(white_, x-3, x+3, -3, 3, 13.2, 16.4)
        block(glaze, x-3.1, x+3.1, -3.1, 3.1, 14.6, 15.8)
    tube(black, (0, 0, 13), (0, 0, 24), 1.4, 1.4, 14)
    beam(black, (4, 0, 21), (17, 0, 19), .8, 2.2)
    for x in (9, 12):
        beam(black, (x, -1.4, 13), (10.5, 0, 20), .4, .4)
    drum(0, 0, 1.5, 13, 24)
    solid(-44, 45, -11, 11, -1, 4)
    stand("Eureka")


def pampanito():
    """The Balao-class submarine beside Pier 45."""
    black = paint("SF submarine", "3a4146", .2)
    rows = []
    for x, r in ((-47, .3), (-42, 1.7), (-30, 3), (0, 3.6), (26, 3.2), (40, 1.7), (47, .4)):
        rows.append([(x, r*cos(tau*k/14), .6+r*.75*sin(tau*k/14)) for k in range(14)])
    loft(black, rows)
    prism(black, [(-46, -.5), (-30, -2), (24, -2), (45, -.5), (45, .5), (24, 2), (-30, 2), (-46, .5)], 2.4, 3.6)
    prism(black, [(-8, 0), (-5, -1.5), (5, -1.5), (8, 0), (5, 1.5), (-5, 1.5)], 3.6, 7.4)
    for x, h in ((-1, 14), (1, 13), (3, 11)):
        tube(gear, (x, 0, 7), (x, 0, h), .16, .1, 6)
    for x in (-16, 14):
        tube(gear, (x, 0, 3.6), (x, 0, 5), .5, .4, 8)
        tube(gear, (x, 0, 5), (x+(4 if x > 0 else -4), 0, 5.6), .16, .1, 6)
    solid(-46, 46, -3, 3, -2, 4)
    solid(-6, 6, -1.5, 1.5, 4, 8)
    stand("Pampanito")


def skystar():
    """The observation wheel on the wharf. The hub is the wheel's origin."""
    r = 21.
    gondola = [paint(f"SF gondola {k}", c) for k, c in enumerate(("e9ebec", "4a86b8"))]
    lights = glow("a8d4ff", 5., "dfe6ea")
    for y in (-1.6, 1.6):
        last = None
        for i in range(37):
            a = tau*i/36
            p = Vector((r*cos(a), y, r*sin(a)))
            if last:
                beam(white_, last, p, .34, .34)
                beam(lights, last*.965, p*.965, .16, .16)
            if i % 2 == 0 and i < 36:
                beam(white_, (0, y*.7, 0), p, .14, .14)
                if y > 0:
                    beam(white_, (p.x, -1.6, p.z), p, .16, .16)
            last = p
    tube(white_, (0, -2.4, 0), (0, 2.4, 0), 1.2, 1.2, 14)
    for i in range(36):
        a = tau*(i+.5)/36
        box(gondola[i % 2], (r+.9)*cos(a), 0, (r+.9)*sin(a), 1.7, 1.9, 1.9)
    stand("SkyStarWheel")
    for s in sides:
        for x in (-10, 10):
            beam(white_, (x, s*5, 0), (0, s*2.6, 24.5), .8, .8)
        beam(white_, (-5.4, s*3.9, 11), (5.4, s*3.9, 11), .4, .4)
    block(gear, -13, 13, -7, 7, -3, 1.2)
    solid(-22, 22, -2, 2, 4, 47)
    stand("SkyStar")


for build in (sather_tower, tribune, oakland_city_hall, kaiser_center, christ_the_light, coliseum, oakland_temple, claremont, uss_hornet,
              balclutha, pampanito, skystar):
    build()
export("bay", "sf")

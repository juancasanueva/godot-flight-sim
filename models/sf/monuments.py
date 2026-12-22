# Blender payload: the churches, museums, houses and monuments of San Francisco.
pale_ = paint("SF civic granite", "cfcbbf")
trim = paint("SF civic trim", "ddd9cd")
white_ = paint("SF white paint", "ecebe4")
glaze = paint("SF dark glazing", "2d3b43", .4)
shingle = paint("SF grey shingle", "6f7072")
crown_ = paint("SF tree crown", "3c5c30")
trunk = paint("SF trunk", "6b5a45")
WALLS = ((0, 1), (1, 2), (2, 3), (3, 0))


def corners(x0, x1, y0, y1):
    """The four walls of a box, each from its left corner to its right one."""
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(p[a], p[b]) for a, b in WALLS]


def windows(x0, x1, y0, y1, z0, z1, pitch, share=.42, form=None, m=None):
    for a, b in corners(x0, x1, y0, y1):
        n = max(1, round((Vector(b)-Vector(a)).length/pitch))
        bays(m or glaze, a, b, n, z0, z1, share, form, .12)


def coit_tower():
    """A fluted concrete column with an arcaded crown."""
    shaft = paint("SF tower concrete", "ddd8c9")
    block(shaft, -11, 11, -11, 11, -6, 4.4, True)
    block(trim, -11.5, 11.5, -11.5, 11.5, 4.4, 5.2)
    windows(-11, 11, -11, 11, 1.4, 3.6, 4.4, .3)
    block(shaft, -8, 8, -8, 8, 5, 10.5, True)
    n = 24
    def fluted(z, r):
        return [((r+(.32 if i % 2 else -.18))*cos(tau*i/(2*n)), (r+(.32 if i % 2 else -.18))*sin(tau*i/(2*n)), z) for i in range(2*n)]
    loft(shaft, [fluted(z, r) for z, r in ((8, 5.7), (30, 5.45), (52, 5.25))])
    tube(trim, (0, 0, 52), (0, 0, 53), 5.9, 5.9, 32)
    tube(shaft, (0, 0, 53), (0, 0, 59.5), 5.3, 5.3, 32)
    around(glaze, 0, 0, 8, 5.32, 53.8, 58.4, .5, arch)
    tube(trim, (0, 0, 59.5), (0, 0, 60.3), 5.8, 5.8, 32)
    tube(shaft, (0, 0, 60), (0, 0, 64), 4.3, 4.3, 32)
    around(glaze, 0, 0, 12, 4.32, 60.8, 63, .4, arch)
    tube(trim, (0, 0, 63.6), (0, 0, 64.2), 4.7, 4.7, 32)
    drum(0, 0, 5.8, 5, 64)
    stand("CoitTower")


def city_hall():
    """Arthur Brown's Beaux-Arts capitol under a dome taller than Washington's."""
    ashlar = wall("cdc9bc", 6.4, 5.4, .36, .60, .06, "272d30", "bdb9ac", .3)
    dome_ = paint("SF dome lead", "6d7f7e", .15)
    block(paint("SF granite steps", "aaa69b"), -56, 56, -66, 66, -5, 1)
    for x0, x1, y0, y1, top in ((-47, 47, -63, 63, 24), (-41, 41, -57, 57, 28)):
        block(ashlar, x0, x1, y0, y1, -5, top, True)
        block(trim, x0-1, x1+1, y0-1, y1+1, top-1.4, top+.4)
    for z in (7.4,):
        block(trim, -47.6, 47.6, -63.6, 63.6, z, z+.9)
    balustrade(trim, -46.5, 46.5, -62.5, 62.5, 24.4)
    for x0, x1 in ((-36, -16), (16, 36)):
        block(void, x0, x1, -46, -20, 27.6, 28.3)
        block(void, x0, x1, 20, 46, 27.6, 28.3)
    for s in sides:
        # Colonnades along the wings and a pedimented portico on each front.
        for y in (-41, 41):
            columns(trim, (s*48.2, y-17), (s*48.2, y+17), 9, 8, 22.6, .82)
            block(trim, min(s*46.5, s*49.4), max(s*46.5, s*49.4), y-19, y+19, 22.4, 25)
        columns(trim, (s*51.6, -14), (s*51.6, 14), 8, 8, 24, 1.)
        block(trim, min(s*46, s*53), max(s*46, s*53), -16, 16, 1, 8)
        block(trim, min(s*46, s*53), max(s*46, s*53), -16, 16, 24, 27)
        loft(trim, [[(x, -16, 27), (x, 16, 27), (x, 0, 32.4)] for x in (s*47, s*53)])
        plate(gilding, (s*53.05, -9), (s*53.05, 9), [(1, 27.8), (17, 27.8), (9, 31)], -.12, .12)
        for k in range(3):
            y = -6+k*6
            block(glaze, min(s*50.9, s*47.2), max(s*50.9, s*47.2), y-1.5, y+1.5, 1.5, 6.6)
            block(gilding, min(s*53, s*53.3), max(s*53, s*53.3), y-1.7, y+1.7, 6.6, 7.2)
    block(ashlar, -46, 46, -15, 15, 24, 33, True)
    block(trim, -46.6, 46.6, -15.6, 15.6, 32.4, 33.6)
    block(ashlar, -20, 20, -20, 20, 28, 38, True)
    block(trim, -20.8, 20.8, -20.8, 20.8, 37, 38.6)
    # Drum, colonnade, attic, ribbed dome and lantern.
    tube(pale_, (0, 0, 38), (0, 0, 42), 17.6, 17.6, 40)
    tube(pale_, (0, 0, 42), (0, 0, 56), 13.6, 13.6, 40)
    around(glaze, 0, 0, 20, 13.7, 44, 53, .4, arch)
    rotunda(trim, 0, 0, 32, 16.4, 42, 54, .72)
    tube(trim, (0, 0, 54), (0, 0, 56.4), 17.6, 17.8, 40)
    tube(pale_, (0, 0, 56), (0, 0, 61), 14.6, 14.4, 40)
    around(glaze, 0, 0, 20, 14.6, 57, 59.8, .3)
    tube(gilding, (0, 0, 60.6), (0, 0, 61.4), 14.9, 14.9, 40)
    dome(dome_, 0, 0, 61.2, 14.2, 18.4, 40, .14)
    ribs(gilding, 0, 0, 61.4, 14.2, 18.4, 20, .34, .14)
    tube(gilding, (0, 0, 79.4), (0, 0, 80.2), 3.9, 3.9, 20)
    rotunda(trim, 0, 0, 10, 2.9, 80, 86.4, .32, 6)
    tube(glow("fff0c8", 4., "e8e2cf"), (0, 0, 80), (0, 0, 86), 1.7, 1.7, 12)
    tube(gilding, (0, 0, 86.2), (0, 0, 86.8), 3.6, 3.6, 16)
    dome(gilding, 0, 0, 86.8, 2.7, 3, 16)
    tube(gilding, (0, 0, 89.4), (0, 0, 94), .3, .08, 6)
    for z0, z1, r in ((38, 57, 17.6), (57, 68, 14.6), (68, 76, 11.5), (76, 80, 6), (80, 92, 3)):
        drum(0, 0, r, z0, z1)
    stand("CityHall")


def memorial_houses():
    """The Opera House and the Veterans Building, twins across a court."""
    ashlar = wall("cac5b7", 6.2, 5., .34, .62, .05, "272d30", "bab5a8", .3)
    mansard = paint("SF mansard", "6b7a78", .15)
    for name, w, d, fly in (("OperaHouse", 50, 35, 44), ("VeteransBuilding", 41, 33, 0)):
        block(ashlar, -w, w, -d, d, -5, 22, True)
        block(trim, -w-.8, w+.8, -d-.8, d+.8, 7, 8)
        block(trim, -w-1, w+1, -d-1, d+1, 20.8, 22.6)
        hip(mansard, -w, w, -d, d, 22.4, 6.5, 6, 6)
        solid(-w+3, w-3, -d+3, d-3, 22, 28)
        columns(trim, (w+1.2, -d+7), (w+1.2, d-7), 9, 8, 20.6, .8)
        block(trim, w-1, w+2.6, -d+5, d-5, 5.6, 8)
        block(trim, w-1, w+2.6, -d+5, d-5, 20.4, 22.8)
        for k in range(8):
            y = -d+7+(k+.5)*(2*d-14)/8
            plate(glaze, (w+.15, y-1.7), (w+.15, y+1.7), arch(1.7, 2.8, 9, 18.6), -.12, .12)
        if fly:
            block(ashlar, -34, -8, -20, 20, 22, fly-3, True)
            hip(mansard, -34, -8, -20, 20, fly-3, 4, 4, 4)
        stand(name)


def palace_of_fine_arts():
    """Maybeck's Roman ruin: the open rotunda, its colonnades and the lagoon."""
    warm_ = paint("SF palace ochre", "c9a37c")
    cream = paint("SF palace cream", "dcc4a0")
    red = paint("SF palace column", "b9775a")
    dome_ = paint("SF palace dome", "b8694a")
    shadow_ = paint("SF palace recess", "8f6a50")
    # Lagoon and lawns to the east.
    water = paint("SF lagoon", "2f4a4a", .35)
    lagoon = [(36, -92), (62, -84), (82, -52), (86, -8), (78, 40), (58, 80), (30, 96), (24, 60), (31, 24), (33, -10), (27, -50)]
    prism(grass, [(x*1.16-3, y*1.14) for x, y in lagoon], -4, .25)
    prism(water, lagoon, -4, .4)
    tube(paving, (0, 0, -4), (0, 0, .7), 33, 33, 40)
    tube(paving, (0, 0, .7), (0, 0, 1.3), 25, 25, 40)
    def oct(r, z, turn=.5):
        return [(r*cos(tau*(i+turn)/8), r*sin(tau*(i+turn)/8), z) for i in range(8)]
    for i in range(8):
        a = tau*(i+.5)/8
        ax, ay = cos(a), sin(a)
        tx, ty = -ay, ax
        def at(out, side):
            return (ax*out+tx*side, ay*out+ty*side)
        pier = [at(17.2, -2.4), at(21.8, -4.2), at(21.8, 4.2), at(17.2, 2.4)]
        prism(cream, pier, 0, 26)
        prism(warm_, [at(16.8, -2.9), at(22.5, -4.8), at(22.5, 4.8), at(16.8, 2.9)], 0, 3)
        for s in sides:
            x, y = at(23.6, s*3)
            tube(red, (x, y, 3), (x, y, 21), 1.05, .88, 12)
            tube(warm_, (x, y, 0), (x, y, 3), 1.6, 1.4, 10)
            tube(cream, (x, y, 21), (x, y, 23), 1., 1.7, 10)
        x, y = at(19.6, 0)
        drum(x, y, 4.6, -2, 26)
        prism(cream, [at(16.6, -3.2), at(25.2, -5.4), at(25.2, 5.4), at(16.6, 3.2)], 23, 26)
        statue(warm_, *at(23.6, 0), 26, 5)
        # An arch opens on each side of the octagon.
        b = tau*(i+1)/8
        bx, by = cos(b), sin(b)
        r = 21.6*cos(pi/8)
        half = 21.6*sin(pi/8)
        p, q = (bx*r+by*half, by*r-bx*half), (bx*r-by*half, by*r+bx*half)
        s0, s1 = 3.6, 2*half-3.6
        rr = (s1-s0)/2
        outline = [(0, 12), (s0, 12)]+[((s0+s1)/2-rr*cos(pi*k/12), 15+rr*sin(pi*k/12)) for k in range(13)]+[(s1, 12), (2*half, 12), (2*half, 26), (0, 26)]
        plate(cream, p, q, outline, -2, 2)
        solid(bx*r-3, bx*r+3, by*r-3, by*r+3, 22, 26)
    for z0, z1, r, m in ((26, 27.4, 25.4, warm_), (27.4, 32.4, 22.6, cream), (32.4, 33.8, 24.2, warm_), (33.8, 35.4, 21.6, cream)):
        loft(m, [oct(r, z) for z in (z0, z1)])
    for i in range(8):
        # Relief panels on the attic.
        a = tau*i/8
        r = 22.6*cos(pi/8)
        c, s = cos(a), sin(a)
        plate(shadow_, (c*r+s*7, s*r-c*7), (c*r-s*7, s*r+c*7), [(0, 28.2), (14, 28.2), (14, 31.6), (0, 31.6)], -.15, .15)
        for k in range(7):
            u = -6+k*2
            statue(warm_, c*(r+.3)-s*u, s*(r+.3)+c*u, 28.3, 3.1)
    dome(dome_, 0, 0, 35.2, 19.6, 12.6, 40, .0)
    ribs(warm_, 0, 0, 35.2, 19.6, 12.6, 16, .3)
    tube(warm_, (0, 0, 35), (0, 0, 36), 20.6, 20.4, 40)
    for z0, z1, r in ((26, 34, 23), (34, 42, 18.5), (42, 48, 11)):
        drum(0, 0, r, z0, z1)
    # Curving colonnades, with urn boxes above every fourth bay.
    for side in sides:
        path = []
        for i in range(17):
            t = i/16
            path.append((-24-14*sin(t*pi)+36*t*t, side*(25+82*t)))
        for i, (x, y) in enumerate(path):
            j = min(i, 15)
            d = (Vector(path[j+1])-Vector(path[j])).normalized()
            n = Vector((-d.y, d.x))
            for s in sides:
                px, py = x+n.x*s*3.4, y+n.y*s*3.4
                tube(warm_, (px, py, -3), (px, py, 1.6), 1.4, 1.2, 8)
                tube(red, (px, py, 1.6), (px, py, 13.6), .86, .72, 10)
                tube(cream, (px, py, 13.6), (px, py, 15.2), .8, 1.4, 8)
            drum(x, y, 4.6, -3, 18)
            if i % 4 == 0:
                box(warm_, x, y, 20.4, 5.8, 5.8, 5)
                box(cream, x, y, 23, 6.8, 6.8, .8)
                for sx in sides:
                    for sy in sides:
                        statue(warm_, x+sx*3.1, y+sy*3.1, 18, 4.4)
                solid(x-3, x+3, y-3, y+3, 18, 23.4)
            if i:
                last = path[i-1]
                a, b = Vector((*last, 16.4)), Vector((x, y, 16.4))
                beam(cream, a, b, 9, 2.4)
                beam(warm_, a+Z*1.5, b+Z*1.5, 9.8, .6)
    for i in range(26):
        a = -1.5+3*((i*11) % 26)/26
        r = 52+(i*13 % 9)
        x, y = 20+r*cos(a)*1.25, r*1.9*sin(a)
        h = 7+(i*5 % 6)
        tube(trunk, (x, y, -1), (x, y, h*.4), .3, .2, 5)
        loft(crown_, [ring(x, y, h*t, h*q, h*q, 7, i) for t, q in ((.24, .1), (.5, .36), (.78, .3), (1, .05))])
    stand("PalaceOfFineArts")


def grace_cathedral():
    """French Gothic in bare concrete, its towers facing the park."""
    grey = paint("SF cathedral concrete", "bdb6a6")
    edge = paint("SF cathedral trim", "cbc4b4")
    roof = paint("SF cathedral roof", "7b8583", .15)
    # East front at +X.
    block(grey, -47, 40, -8, 8, -5, 24, True)
    gable(roof, -47, 40, -8.6, 8.6, 24, 7)
    block(grey, -42, 36, -15, 15, -5, 12, True)
    for s in sides:
        loft(roof, [[(x, s*15.3, 12), (x, s*8, 16.5), (x, s*8, 12)] for x in (-42, 36)])
        for k in range(11):
            x = -40+k*7.4
            block(edge, x-.7, x+.7, min(s*15, s*17), max(s*15, s*17), -3, 13)
            pyramid(edge, x-.7, x+.7, min(s*15, s*17), max(s*15, s*17), 13, 3)
            beam(edge, (x, s*16, 13), (x, s*8, 21), .8, .9)
            if k < 10:
                plate(stained, (x+1.6, s*15.05), (x+5.8, s*15.05), lancet(2.1, 3, 3, 11), -.12, .12)
                plate(stained, (x+1.6, s*8.05), (x+5.8, s*8.05), lancet(2.1, 3, 17, 23.4), -.12, .12)
    block(grey, -22, -8, -20, 20, -5, 24, True)
    gable(roof, -22.4, -7.6, -20.6, 20.6, 24, 6.4, True)
    for s in sides:
        plate(stained, (-20, s*20.05), (-10, s*20.05), lancet(5, 7, 5, 22), -.15, .15)
        x0, x1, y0, y1 = 34, 47, min(s*8, s*21), max(s*8, s*21)
        block(grey, x0, x1, y0, y1, -5, 42, True)
        for x in (x0, x1):
            for y in (y0, y1):
                block(edge, x-1.1, x+1.1, y-1.1, y+1.1, -4, 46)
                pyramid(edge, x-1.1, x+1.1, y-1.1, y+1.1, 46, 7)
        block(edge, x0-.6, x1+.6, y0-.6, y1+.6, 41.4, 43)
        for a, b in corners(x0, x1, y0, y1):
            bays(glaze, a, b, 2, 27, 39.5, .5, lancet, .15)
            bays(glaze, a, b, 2, 9, 19, .32, lancet, .15)
    block(grey, 38, 46, -8, 8, 0, 26)
    loft(edge, [[(x, -8, 26), (x, 8, 26), (x, 0, 34)] for x in (44, 46)])
    rose((46.05, -8), (46.05, 8), 8, 20, 5)
    for y, w in ((-14.5, 4), (0, 5.4), (14.5, 4)):
        plate(gilding if y == 0 else dark, (47.1 if y else 46.1, y-w/2), (47.1 if y else 46.1, y+w/2), lancet(w/2, w*.8, 0, w*1.9), -.15, .15)
    for k in range(9):
        block(edge, 47+k*.9, 48+k*.9, -16, 16, -4, 0-k*.28)
    loft(roof, [ring(-15, 0, z, r, r, 8) for z, r in ((29, 2.2), (38, 1.7), (40, 2.1), (75, .08))])
    drum(-15, 0, 2.2, 29, 60)
    solid(-47, 40, -4, 4, 24, 30)
    stand("GraceCathedral")


def st_mary():
    """Four white sails rising from a square into a cross of light."""
    marble_ = paint("SF white travertine", "e6e4dc")
    glass_ = glow("ffd9a0", 1.6, "39505e")
    block(paving, -52, 52, -60, 60, -5, 1.4, True)
    block(marble_, -31.5, 31.5, -31.5, 31.5, 9.5, 12)
    block(glaze, -27, 27, -27, 27, 1, 9.6, True)
    for x in sides:
        for y in sides:
            loft(marble_, [rect(x*24-2.2, x*24+2.2, y*24-2.2, y*24+2.2, 1), rect(x*24-5, x*24+5, y*24-5, y*24+5, 10)])
    levels = 14
    def star(t):
        reach, pinch = 31.5*(1-t)**1.5+13.6*(1-(1-t)**1.5), 31.5*(1-t)**1.45+1.7*(1-(1-t)**1.45)
        z = 12+46*t
        out = []
        for k in range(4):
            c, s = cos(pi/2*k), sin(pi/2*k)
            for u, v in ((reach, -1.6), (reach, 1.6), (pinch, pinch)):
                out.append((u*c-v*s, u*s+v*c, z))
        return out
    rows = [star(i/levels) for i in range(levels+1)]
    loft(marble_, rows)
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            p = [Vector(a[k*3]), Vector(a[k*3+1]), Vector(b[k*3+1]), Vector(b[k*3])]
            out = Vector((cos(pi/2*k), sin(pi/2*k), 0))*.12
            start = len(points)
            points.extend([q+out for q in p])
            faces.append((start, start+1, start+2, start+3))
            colors.append(glass_)
    for k in range(4):
        c, s = cos(pi/2*k), sin(pi/2*k)
        beam(glass_, (c*13, s*13, 58.1), (0, 0, 58.1), 2.4, .4)
    tube(gilding, (0, 0, 58), (0, 0, 74), .5, .12, 6)
    beam(gilding, (-2.4, 0, 69), (2.4, 0, 69), .3, .3)
    for i in range(0, levels, 2):
        t = i/levels
        w = 31.5*(1-t)**1.5+13.6*(1-(1-t)**1.5)
        p = (31.5*(1-t)**1.45+1.7*(1-(1-t)**1.45))
        z0, z1 = 12+46*t, 12+46*(t+2/levels)
        q = max(p, 2)
        solid(-w, w, -q, q, z0, z1)
        solid(-q, q, -w, w, z0, z1)
    solid(-31, 31, -31, 31, 9.5, 12)
    stand("StMary")


def spire_church(name, w, d, towers, front, m, top, roof_, lantern=None):
    """Twin towers on the +Y front of a basilica."""
    edge = trim
    block(m, -w*.62, w*.62, -d, d-4, -5, 17, True)
    gable(roof_, -w*.62-.5, w*.62+.5, -d, d-4, 17, 6, True)
    solid(-w*.3, w*.3, -d, d-4, 17, 21)
    for s in sides:
        block(m, min(s*w*.6, s*w), max(s*w*.6, s*w), -d+3, d-6, -5, 10, True)
        for k in range(int((2*d-12)/6)):
            y = -d+6+k*6
            plate(stained, (s*(w+.05), y), (s*(w+.05), y+3), arch(1.5, 2.2, 3, 8.4), -.12, .12)
            plate(stained, (s*(w*.62+.05), y), (s*(w*.62+.05), y+3), arch(1.5, 2., 11.6, 15.6), -.12, .12)
        cx = s*towers
        t = 4.2
        block(m, cx-t, cx+t, d-8.4, d, -5, 30, True)
        for z in (12, 21, 29.4):
            block(edge, cx-t-.5, cx+t+.5, d-8.9, d+.5, z, z+.9)
        for a, b in corners(cx-t, cx+t, d-8.4, d):
            bays(glaze, a, b, 2, 22.6, 28.6, .5, arch, .15)
            bays(glaze, a, b, 1, 14, 19, .3, arch, .15)
        cy = d-4.2
        tube(m, (cx, cy, 30), (cx, cy, 36), 3.6, 3.4, 8)
        around(glaze, cx, cy, 8, 3.5, 31, 35, .5, arch)
        for sx in sides:
            for sy in sides:
                pyramid(edge, cx+sx*t-.8, cx+sx*t+.8, cy+sy*t-.8, cy+sy*t+.8, 30, 6)
        loft(lantern or m, [ring(cx, cy, z, r, r, 8) for z, r in ((36, 3.7), (top-6, .7), (top-1, .1))])
        tube(gilding, (cx, cy, top-2), (cx, cy, top+1.6), .14, .1, 5)
        beam(gilding, (cx-.8, cy, top+.6), (cx+.8, cy, top+.6), .16, .16)
        drum(cx, cy, 3.6, 30, 42)
        drum(cx, cy, 1.8, 42, top-4)
    block(m, -towers+t, towers-t, d-5, d-1, -5, 22, True)
    loft(edge, [[(-towers+t, y, 22), (towers-t, y, 22), (0, y, 27.4)] for y in (d-5, d-1)])
    rose((towers-t, d-.95), (-towers+t, d-.95), towers-t, 16.5, min(3.1, (towers-t)*.75))
    for x in (-3.4, 0, 3.4):
        plate(dark, (x-1.4, d-.9), (x+1.4, d-.9), arch(1.4, 2.2, 0, 5.4 if x else 6.6), -.15, .15)
    for k in range(6):
        block(edge, -towers, towers, d+k*.7, d+(k+1)*.7, -4, -k*.25)
    if front:
        dome(copper, 0, -d+9, 21, 7.4, 9, 24)
        tube(m, (0, -d+9, 15), (0, -d+9, 21.4), 7.6, 7.6, 24)
        around(glaze, 0, -d+9, 12, 7.65, 17.6, 20.6, .4, arch)
        tube(gilding, (0, -d+9, 29.6), (0, -d+9, 34), .3, .1, 6)
        drum(0, -d+9, 7.6, 17, 29)
    stand(name)


def churches():
    plaster = paint("SF white stucco", "e9e6dc")
    spire_church("PeterAndPaul", 13, 23, 8.6, False, plaster, 58, paint("SF church tile", "9a6a52"))
    buff = paint("SF buff terracotta", "d9c7a0")
    spire_church("SaintIgnatius", 15, 30, 10.6, True, buff, 64, paint("SF church tile", "9a6a52"), copper)


def mission_dolores():
    plaster, tile = paint("SF white stucco", "e9e6dc"), paint("SF red tile", "a4573b")
    # The adobe chapel of 1791, then the basilica beside it.
    block(plaster, -18, 24, 9, 17, -4, 7.4, True)
    gable(tile, -18.5, 25, 8.2, 17.8, 7.4, 3.6)
    for y in (9.8, 11.6, 14.4, 16.2):
        tube(plaster, (25.4, y, 0), (25.4, y, 5), .42, .38, 8)
        tube(plaster, (25.4, y, 5.6), (25.4, y, 8), .3, .3, 8)
    block(plaster, 24, 26.4, 9, 17, 5, 5.6)
    block(plaster, -28, 20, -12, 5, -4, 13, True)
    gable(tile, -28.6, 20, -12.8, 5.8, 13, 4.4)
    ornate = paint("SF churrigueresque", "dccfae")
    for y0, y1, top in ((-14, -7, 24), (0, 7, 30)):
        block(plaster, 17, 24, y0, y1, -4, top-8, True)
        block(ornate, 16.6, 24.4, y0-.4, y1+.4, top-9, top-8)
        cy = (y0+y1)/2
        for sx in sides:
            for sy in sides:
                block(ornate, 20.5+sx*2.6-.7, 20.5+sx*2.6+.7, cy+sy*2.6-.7, cy+sy*2.6+.7, top-8, top-2)
        block(ornate, 17.2, 23.8, cy-3.3, cy+3.3, top-2, top-1.2)
        dome(tile if top < 28 else ornate, 20.5, cy, top-1.2, 2.9, 3.2, 16)
        tube(gilding, (20.5, cy, top+1.6), (20.5, cy, top+4), .14, .08, 5)
        solid(17.5, 23.5, cy-3, cy+3, top-8, top+1)
    block(ornate, 20, 24.6, -6, -1, 0, 14)
    loft(ornate, [[(24.6, -6.4, 14), (24.6, -.6, 14), (24.6, -3.5, 19)], [(20, -6.4, 14), (20, -.6, 14), (20, -3.5, 19)]])
    plate(dark, (24.7, -5), (24.7, -2), arch(1.5, 2.6, 0, 5.6), -.15, .15)
    disc(stained, (24.7, -5.5), (24.7, -1.5), 2, 10.2, 1.7, -.15, .15)
    stand("MissionDolores")


def painted_ladies():
    """The seven Queen Annes of Postcard Row; the front looks west (-X)."""
    schemes = (("dadcd2", "7f8f8a", "b79b5f"), ("c9ab6c", "ece2c8", "7a4a3a"), ("bfd2cf", "f1eee2", "5d7c80"), ("dfe0e2", "8c9db0", "b0884a"),
               ("cdb06e", "efe6cf", "8a5a42"), ("d3c5a0", "f0ead8", "6d7f5a"), ("8f9f62", "eee7cd", "7d4b35"))
    for i, (body_, trim__, accent_) in enumerate(schemes):
        body, edge, accent = paint(f"SF lady {i} body", body_), paint(f"SF lady {i} trim", trim__), paint(f"SF lady {i} accent", accent_)
        block(body, -7, 8, -3.3, 3.3, -4, 9.4, True)
        # Raised basement, stairs, bay window, porch and the great gable.
        block(edge, -7.4, 8, -3.4, 3.4, 2.2, 2.6)
        block(edge, -7.4, 8, -3.4, 3.4, 5.8, 6.2)
        loft(shingle, [[(x, -3.7, 9.4), (x, 3.7, 9.4), (x, 0, 14)] for x in (-7.6, 8.3)])
        solid(-7, 8, -2, 2, 9.4, 12.4)
        loft(body, [[(-7.75, -3.2, 9.5), (-7.75, 3.2, 9.5), (-7.75, 0, 13.4)], [(-7.3, -3.2, 9.5), (-7.3, 3.2, 9.5), (-7.3, 0, 13.4)]])
        for s in sides:
            beam(edge, (-7.9, s*3.9, 9.3), (-7.9, 0, 14.2), .3, .34)
            for k in range(5):
                t = (k+.5)/5
                box(accent, -7.95, s*3.2*(1-t), 9.7+3.7*t-.4, .12, .4, .4)
        plate(glaze, (-7.85, -1), (-7.85, 1), arch(1, 1.4, 10, 12), -.1, .1)
        plate(edge, (-7.8, -1.2), (-7.8, 1.2), arch(1.2, 1.9, 9.8, 12.3), -.1, .06)
        bay_ = [(-7, -3.1), (-8.5, -2.2), (-8.5, -.5), (-7, .4)]
        prism(body, bay_, -2, 9)
        for z in (2.2, 5.6, 8.8):
            prism(edge, [(x-.18*(x < -7.5), y+(.18 if y > -1.3 else -.18)) for x, y in bay_], z, z+.42)
        for z in (3, 6.4):
            plate(glaze, (-8.55, -2), (-8.55, -.7), [(0, z), (1.3, z), (1.3, z+2.1), (0, z+2.1)], -.08, .08)
            plate(glaze, (-7.15, -3.05), (-8.4, -2.3), [(.3, z), (1.2, z), (1.2, z+2.1), (.3, z+2.1)], -.08, .08)
            plate(glaze, (-8.4, -.4), (-7.15, .35), [(.3, z), (1.2, z), (1.2, z+2.1), (.3, z+2.1)], -.08, .08)
        plate(glaze, (-7.1, 1), (-7.1, 2.8), arch(.9, 1.4, 6.5, 8.7), -.08, .08)
        for y in (.9, 3.1):
            tube(edge, (-8.6, y, 2.2), (-8.6, y, 5.4), .14, .12, 6)
        block(edge, -9, -7, .6, 3.4, 5.3, 5.8)
        plate(accent, (-7.1, 1.3), (-7.1, 2.7), [(0, 2.4), (1.4, 2.4), (1.4, 4.9), (0, 4.9)], -.08, .08)
        for k in range(8):
            block(edge, -9-k*.42, -8.6-k*.42, 1, 3, -3, 2.2-k*.32)
        for z in (3.2, 6.6):
            bays(glaze, (8.05, -3), (8.05, 3), 3, z, z+1.8, .5, None, .06)
        block(brick, 2, 3, -2.9, -2, 10, 15)
        stand(f"PaintedLady{i+1}")


def park_museums():
    """The de Young's copper hull, the Academy's living roof, the glasshouse."""
    skin = paint("SF museum copper", "7a5a43", .35)
    dim = paint("SF museum copper shade", "5f4636", .35)
    block(skin, -77, 77, -38, 38, -4, 12.4, True)
    loft(skin, [rect(-77, 77, -38, 38, 12.4), rect(-80, 82, -41, 44, 13.4)])
    for x0, x1 in ((-50, -44), (-8, 0), (34, 40)):
        block(clear, x0, x1, -37, 39, 1, 13.6)
    for x0, x1, y0, y1 in ((-30, -14, -16, 12), (8, 26, -8, 18)):
        block(void, x0, x1, y0, y1, 12.6, 13.5)
        for k in range(4):
            x, y = x0+3+k*(x1-x0-6)/3, y0+5+(k*7 % 17)
            loft(crown_, [ring(x, y, 9+7*t, 3.4*q, 3.4*q, 7, k) for t, q in ((0, .3), (.4, 1), (.8, .8), (1, .1))])
    n = 9
    def turn(z, k):
        a = .75*k/n
        w, d = 15.5+1.2*k/n, 6.5+1.6*k/n
        return [(64+x*cos(a)-y*sin(a), -24+x*sin(a)+y*cos(a), z) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))]
    loft(skin, [turn(12+k*3.2, k) for k in range(n+1)])
    loft(clear, [turn(39.6, n-.4), turn(43, n)])
    loft(dim, [turn(43, n), turn(44.2, n)])
    solid(50, 78, -36, -12, 12, 44)
    stand("DeYoung")

    pane = wall("b9c3c6", 5, 3, .94, .92, .4, "3f5560", "9fb0b6", .5)
    lawn = paint("SF living roof", "6d8a4b")
    block(pane, -70, 70, -44, 44, -4, 10, True)
    for x in (-64, 64):
        block(trim, x-10, x+10, -46, 46, -4, 10.6, True)
    # Hills of the roof: two great domes and five small ones.
    hills = [(-32, 0, 19, 8.5), (32, 0, 19, 8.5), (0, -26, 10, 3.5), (0, 26, 10, 3.5), (-58, 24, 9, 3), (58, -24, 9, 3), (58, 26, 8, 2.6)]
    n, m = 34, 22
    def lift(x, y):
        return 11.2+sum(h*max(0, 1-((x-cx)**2+(y-cy)**2)/(1.55*r)**2)**1.6 for cx, cy, r, h in hills)
    start = len(points)
    for j in range(m+1):
        for i in range(n+1):
            x, y = -76+152*i/n, -47+94*j/m
            points.append((x, y, lift(x, y)))
    for j in range(m):
        for i in range(n):
            a = start+j*(n+1)+i
            x, y = -76+152*(i+.5)/n, -47+94*(j+.5)/m
            faces.append((a, a+1, a+n+2, a+n+1))
            colors.append(clear if abs(x) < 9 and abs(y) < 12 else lawn)
    block(lawn, -76, 76, -47, 47, 10.2, 11.1)
    for cx, cy, r, h in hills[:2]:
        for k in range(26):
            a = tau*k/13+(k//13)*.24
            q = 4+6*(k//13)
            x, y = cx+q*cos(a), cy+q*sin(a)
            tube(glaze, (x, y, lift(x, y)-.2), (x, y, lift(x, y)+.35), .95, .95, 10)
        drum(cx, cy, r, 10, 18)
    block(clear, -86, 86, -56, 56, 9.8, 10.1)
    for k in range(20):
        for y in (-55, 55):
            tube(aluminium_, (-82+k*8.6, y, -2), (-82+k*8.6, y, 10), .22, .22, 6)
    solid(-76, 76, -47, 47, 9, 12)
    stand("Academy")

    frame_ = wall("f0f0ea", 1.3, 1.3, .84, .84, .30, "c3d0cf", "dfe4e0", .5)
    block(white_, -37, 37, -6, 6, -4, 1.2, True)
    for x0, x1, y0, y1 in ((-37, 37, -5, 5), (-37, -28, -5, 16), (28, 37, -5, 16)):
        across = y1-y0 > 12
        w = (x1-x0)/2 if across else (y1-y0)/2
        k = 7
        def vault(p):
            return [(-w, 1.2), (-w, 4)]+[(-w*cos(pi*j/k), 4+4.4*sin(pi*j/k)) for j in range(1, k)]+[(w, 4), (w, 1.2)]
        if across:
            cx = (x0+x1)/2
            loft(frame_, [[(cx+u, y, z) for u, z in vault(0)] for y in (y0, y1)])
        else:
            cy = (y0+y1)/2
            loft(frame_, [[(x, cy+u, z) for u, z in vault(0)] for x in (x0, x1)])
        solid(x0, x1, y0, y1, 0, 8)
    tube(white_, (0, 1, 0), (0, 1, 1.6), 9.6, 9.6, 32)
    tube(frame_, (0, 1, 1.4), (0, 1, 7), 9.2, 9.2, 32)
    tube(white_, (0, 1, 7), (0, 1, 7.6), 9.7, 9.7, 32)
    dome(frame_, 0, 1, 7.6, 9., 8.6, 32)
    ribs(white_, 0, 1, 7.6, 9., 8.6, 16, .22)
    tube(white_, (0, 1, 16), (0, 1, 18.4), 1.3, 1.1, 10)
    dome(white_, 0, 1, 18.4, 1.3, 1.3, 10)
    tube(white_, (0, 1, 19.6), (0, 1, 22), .12, .05, 5)
    drum(0, 1, 9.4, 0, 16)
    for k in range(9):
        colour_ = paint(f"SF bed {k % 3}", ("c7486a", "e4b93c", "8a5fa8")[k % 3])
        prism(colour_, [(-28+k*7+2.6*cos(tau*j/10), 27+1.8*sin(tau*j/10)) for j in range(10)], 0, .45)
    stand("Conservatory")


def legion_of_honor():
    """A court of columns behind a triumphal arch, open to the south-west."""
    ashlar = paint("SF legion stone", "d3ccbb")
    # -X is the entrance; the galleries close the court.
    block(ashlar, -8, 46, -30, 30, -4, 13, True)
    for s in sides:
        block(ashlar, -40, -8, min(s*22, s*30), max(s*22, s*30), -4, 13, True)
        columns(trim, (-38, s*19), (-12, s*19), 11, .6, 9.6, .5)
        block(trim, -41, -8, min(s*18, s*23), max(s*18, s*23), 9.6, 11.4)
        columns(trim, (-43.4, s*9), (-43.4, s*28), 8, .6, 9.6, .5)
        block(trim, -45, -40, min(s*7, s*30), max(s*7, s*30), 9.6, 11.6)
    block(trim, -9, 47, -31, 31, 12.4, 13.6)
    for s in sides:
        block(trim, -41, -8, min(s*21.4, s*31), max(s*21.4, s*31), 12.4, 13.6)
    block(paving, -46, -8, -22, 22, -4, .5)
    plate(ashlar, (-42.5, 7), (-42.5, -7), [(0, 0), (3.4, 0), (3.4, 7)]+[(7-3.6*cos(pi*k/10), 7+3.6*sin(pi*k/10)) for k in range(11)]+[(10.6, 0), (14, 0), (14, 14), (0, 14)], -2.4, 2.4)
    block(trim, -45.4, -39.6, -7.6, 7.6, 14, 15.2)
    solid(-45, -40, -7.4, -3.6, 0, 15)
    solid(-45, -40, 3.6, 7.4, 0, 15)
    solid(-45, -40, -7, 7, 11, 15)
    columns(trim, (-9.4, -9), (-9.4, 9), 6, .6, 11, .7)
    block(ashlar, -12, 0, -11, 11, 11, 15.6)
    hip(copper, -4, 40, -22, 22, 13.4, 3.4, 9, 9)
    # The Thinker on his plinth and the glass pyramid in the court.
    box(granite, -26, 0, 1.6, 2, 2, 2.4)
    statue(bronze, -26, 0, 2.8, 2.4)
    pyramid(clear, -20, -14, -3, 3, .5, 3.4)
    stand("LegionOfHonor")


def sutro_tower():
    """Three legs pinched at the waist, striped for aircraft."""
    red, pale = paint("SF aviation orange", "c2452f"), paint("SF aviation white", "e8e6de")
    reach = [(0, 27.5), (56, 21.2), (114, 16.2), (170, 11.6), (199, 13.6), (231, 19.6), (252, 20.6)]
    def out(z):
        for (z0, r0), (z1, r1) in zip(reach, reach[1:]):
            if z <= z1:
                return r0+(r1-r0)*(z-z0)/(z1-z0)
        return reach[-1][1]
    ways = [Vector((cos(a), sin(a), 0)) for a in (pi, pi+tau/3, pi+2*tau/3)]
    step = 14.4
    for k in range(17):
        z0, z1 = k*step-(6 if k == 0 else 0), (k+1)*step
        m = red if (k//2) % 2 == 0 else pale
        for d in ways:
            side = Vector((-d.y, d.x, 0))
            a, b = d*out(max(0, z0)), d*out(z1)
            w0, w1 = 2.1-.05*k, 2.1-.05*(k+1)
            # Each leg is a slim triangular truss with faces of cladding.
            loft(m, [[Vector((c.x, c.y, z))+d*w*.9*u+side*w*v for u, v in ((-1, -.9), (1, -.5), (1, .5), (-1, .9))] for c, z, w in ((a, z0, w0), (b, z1, w1))])
        if z1 <= 231:
            for i in range(3):
                p, q = ways[i], ways[(i+1) % 3]
                beam(m, p*out(max(0, z0))+Z*max(0, z0), q*out(z1)+Z*z1, .32, .32)
                beam(m, q*out(max(0, z0))+Z*max(0, z0), p*out(z1)+Z*z1, .32, .32)
        for d in ways:
            p = d*out((z0+z1)/2)
            drum(p.x, p.y, 2.6, z0, z1)
    for z, h in ((56, 4.4), (114, 4.4), (170, 4.4), (199, 4.4), (231, 5)):
        m = red if z not in (199,) else pale
        for i in range(3):
            p, q = ways[i]*out(z)+Z*z, ways[(i+1) % 3]*out(z)+Z*z
            for dz in (-h/2, h/2):
                beam(m, p+Z*dz, q+Z*dz, 1.3, .7)
            n = 6
            for k in range(n):
                beam(m, p.lerp(q, k/n)+Z*(-h/2), p.lerp(q, (k+.5)/n)+Z*(h/2), .3, .3)
                beam(m, p.lerp(q, (k+.5)/n)+Z*(h/2), p.lerp(q, (k+1)/n)+Z*(-h/2), .3, .3)
            mid_ = (p+q)/2
            drum(mid_.x, mid_.y, 5, z-3, z+3)
    for i, d in enumerate(ways):
        c = d*out(245)
        box(pale, c.x, c.y, 246, 5.4, 5.4, 1.2)
        for z0, z1, r in ((246, 262, 1.1), (262, 276, .8), (276, 290, .5), (290, 298, .25)):
            tube(red if int(z0) % 28 == 22 or z0 == 276 else pale, (c.x, c.y, z0), (c.x, c.y, z1), r, r*.86, 8)
        for z in (262, 298):
            tube(beacon, (c.x, c.y, z), (c.x, c.y, z+1.3), .7, .5, 6)
        for k in range(6):
            box(pale, c.x, c.y, 249+k*2.1, 3.4, .3, .3)
        drum(c.x, c.y, 2, 244, 298)
    block(paint("SF transmitter hall", "a49c8c"), -14, 14, -18, 14, -6, 7, True)
    stand("SutroTower")


def fort_point():
    """Casemates of brick around a court, below the arch of the bridge."""
    red, edge = paint("SF fort brick", "9b5f48"), paint("SF fort granite", "9c9488")
    for x0, x1, y0, y1 in ((-48, 48, -28, -17), (-48, 48, 18, 28), (-48, -36, -17, 18), (36, 48, -17, 18)):
        block(red, x0, x1, y0, y1, -8, 14.5, True)
        block(edge, x0-.4, x1+.4, y0-.4, y1+.4, 14.5, 15.3)
        block(paint("SF fort terreplein", "7f7a6c"), x0+1.4, x1-1.4, y0+1.4, y1-1.4, 15.2, 15.5)
    for x in (-51, 51):
        block(red, x-5, x+5, -14, 14, -8, 13.5, True)
    for a, b in corners(-48, 48, -28, 28):
        n = max(3, round((Vector(b)-Vector(a)).length/7))
        for z in (2, 6.4, 10.6):
            bays(void, a, b, n, z, z+1.7, .16, None, .2)
    for a, b in (((-36, -16.9), (36, -16.9)), ((36, 17.9), (-36, 17.9))):
        for z in (.5, 5, 9.6):
            bays(shadow_brick, a, b, 11, z, z+3.8, .62, arch, .25)
    block(paving, -36, 36, -17, 18, -4, .3)
    tube(white_, (20, -22, 15), (20, -22, 22), 1.5, 1.2, 8)
    tube(glaze, (20, -22, 22), (20, -22, 23.6), 1.3, 1.3, 8)
    loft(void, [ring(20, -22, z, r, r, 8) for z, r in ((23.6, 1.6), (25, .1))])
    drum(20, -22, 2, 15, 25)
    stand("FortPoint")


def dutch_windmill():
    cone = paint("SF windmill shingle", "6f6355")
    tube(concrete, (0, 0, -4), (0, 0, 3), 7.6, 7.2, 12)
    loft(cone, [ring(0, 0, z, r, r, 12) for z, r in ((3, 6.6), (17, 3.8), (18.4, 3.4))])
    tube(white_, (0, 0, 6.4), (0, 0, 7), 8.4, 8.4, 12)
    dome(copper, 0, 0, 18.2, 3.7, 3.6, 12)
    hub = Vector((-5.2, 0, 19.4))
    beam(dark, (0, 0, 19), hub, .7, .7)
    for k in range(4):
        a = pi/4+k*pi/2
        d = Vector((0, cos(a), sin(a)))
        t = Vector((0, -sin(a), cos(a)))
        beam(white_, hub, hub+d*15.5, .34, .34)
        for j in range(12):
            p = hub+d*(3+j)
            beam(white_, p, p+t*2.1, .12, .12)
        beam(white_, hub+d*3+t*2.1, hub+d*15+t*2.1, .16, .16)
    drum(0, 0, 6, -4, 21)
    stand("DutchWindmill")


def ghirardelli():
    """The clock tower of the chocolate factory and its electric sign."""
    red = wall("9a5540", 4, 2.6, .42, .6, .05, "2a2f33", "8a4a38", .4)
    cream = paint("SF factory trim", "e2d6b8")
    block(red, -5.4, 5.4, -5.4, 5.4, -8, 23, True)
    for z in (6, 15, 22.6):
        block(cream, -5.9, 5.9, -5.9, 5.9, z, z+.9)
    block(cream, -4.6, 4.6, -4.6, 4.6, 23.4, 28.6, True)
    for a, b in corners(-4.6, 4.6, -4.6, 4.6):
        disc(dark, a, b, 4.6, 26, 2.1, -.2, .2, 24)
        disc(glow("fff0c8", 2., "f0ead8"), a, b, 4.6, 26, 1.8, -.3, .3, 24)
    loft(shingle, [rect(-5.2, 5.2, -5.2, 5.2, 28.6), rect(-3.4, 3.4, -3.4, 3.4, 33), rect(-1.4, 1.4, -1.4, 1.4, 34)])
    block(cream, -1.3, 1.3, -1.3, 1.3, 34, 36.4)
    pyramid(shingle, -1.8, 1.8, -1.8, 1.8, 36.4, 3)
    solid(-3.4, 3.4, -3.4, 3.4, 28, 37)
    stand("GhirardelliTower")

    letters = {"G": "1,1 0,1 0,0 1,0 1,.5 .55,.5", "H": "0,0 0,1|1,0 1,1|0,.5 1,.5", "I": ".5,0 .5,1", "R": "0,0 0,1 .9,1 .9,.52 0,.52|.4,.52 1,0",
               "A": "0,0 .5,1 1,0|.2,.4 .8,.4", "D": "0,0 0,1 .7,1 1,.7 1,.3 .7,0 0,0", "E": "1,1 0,1 0,0 1,0|0,.5 .8,.5", "L": "0,1 0,0 1,0"}
    bulbs = glow("ffd98c", 7., "f2ead2")
    x = -27.
    for c in "GHIRARDELLI":
        w = 1.2 if c == "I" else 3.4
        for stroke in letters[c].split("|"):
            path = [tuple(float(v) for v in p.split(",")) for p in stroke.split()]
            for (ax, ay), (bx, by) in zip(path, path[1:]):
                beam(bulbs, (x+ax*w, -.4, 24.6+ay*5), (x+bx*w, -.4, 24.6+by*5), .5, .5)
        x += w+1.75
    for k in range(12):
        px = -28+k*5
        beam(gear, (px, 0, 14), (px, 0, 30), .3, .3)
        beam(gear, (px, 0, 29), (px, 5, 16), .22, .22)
    for z in (24, 30):
        beam(gear, (-28, 0, z), (27, 0, z), .3, .3)
    stand("GhirardelliSign")


def alcatraz():
    """The Rock. Ground is sampled at the cellhouse, so the others stand lower."""
    cream, edge = paint("SF prison concrete", "cdc3ab"), paint("SF prison trim", "b9ae96")
    ruin = paint("SF prison ruin", "a99c84")
    def house(x, y, w, d, base, h, m=cream, storey=4., pitch=4., share=.4, turn=0):
        x0, x1, y0, y1 = x-w/2, x+w/2, y-d/2, y+d/2
        block(m, x0, x1, y0, y1, base-14, base+h, True)
        block(edge, x0-.5, x1+.5, y0-.5, y1+.5, base+h-.8, base+h+.5)
        for k in range(int(h//storey)):
            windows(x0, x1, y0, y1, base+k*storey+1.2, base+k*storey+storey-.7, pitch, share)
    # Cellhouse with tall barred windows, monitor roofs and the dining wing.
    house(-6, 4, 112, 46, 0, 14.6, storey=14, pitch=5.6, share=.36)
    for y in (-10, 4, 18):
        block(gear, -58, 46, y-3, y+3, 14.8, 17.2)
        for k in range(17):
            block(clear, -56+k*6, -52+k*6, y-3.1, y+3.1, 15.4, 16.8)
    house(62, 4, 24, 40, -1, 9.5)
    house(-76, 0, 30, 34, -2, 12, storey=6)
    # Exercise yard behind its high wall.
    for x0, x1, y0, y1 in ((-126, -91, -17, -15.8), (-126, -91, 21, 22.2), (-127, -125.8, -17, 22)):
        block(edge, x0, x1, y0, y1, -26, 2, True)
    block(paving, -126, -91, -16, 21, -26, -7)
    # Lighthouse of 1909.
    loft(white_, [ring(88, -2, z, r, r, 8) for z, r in ((-8, 4), (20, 2.5), (21, 3.6), (22, 3.6))])
    tube(glow("fff4d2", 9., "e8ecec"), (88, -2, 22), (88, -2, 25), 1.6, 1.6, 10)
    loft(void, [ring(88, -2, z, r, r, 8) for z, r in ((25, 2.1), (27, .2))])
    drum(88, -2, 3.8, -8, 27)
    # Warden's house, burnt out in 1970: walls only.
    for x0, x1, y0, y1 in ((94, 112, 8, 9), (94, 112, 22, 23), (94, 95, 8, 23), (111, 112, 8, 23)):
        block(ruin, x0, x1, y0, y1, -14, 6)
    windows(94, 112, 8, 23, -3, -.6, 3.6, .4)
    windows(94, 112, 8, 23, 1, 3.6, 3.6, .4)
    solid(94, 112, 8, 23, -14, 6)
    # Water tower, back in service grey with the red message of 1969.
    tank = paint("SF water tank", "c8c6bd")
    cx, cy = -122, -28
    for k in range(6):
        a = tau*k/6
        beam(gear, (cx+5.4*cos(a), cy+5.4*sin(a), -20), (cx+4.4*cos(a), cy+4.4*sin(a), 9), .6, .6)
        b = tau*(k+1)/6
        for z in (-8, 1):
            beam(gear, (cx+5*cos(a), cy+5*sin(a), z), (cx+5*cos(b), cy+5*sin(b), z), .3, .3)
            beam(gear, (cx+5*cos(a), cy+5*sin(a), z), (cx+4.8*cos(b), cy+4.8*sin(b), z+9), .18, .18)
    loft(tank, [ring(cx, cy, z, r, r, 20) for z, r in ((7, 1), (9, 5.4), (16.6, 5.4), (19.4, .3))])
    tube(gear, (cx, cy, 8.6), (cx, cy, 9.2), 6.2, 6.2, 20)
    drum(cx, cy, 5.8, -20, 19)
    # New Industries, powerhouse with its stack, quartermaster and barracks.
    house(-167, 27, 93, 20, -28, 9.6, storey=4.6, pitch=4.4, share=.62)
    house(-172, -54, 34, 13, -22, 10, storey=5)
    house(-214, -38, 26, 24, -27, 11, storey=5.4)
    loft(cream, [ring(-190, -56, z, r, r, 14) for z, r in ((-26, 2.3), (15, 1.5), (16, 1.8))])
    drum(-190, -56, 2.3, -26, 16)
    house(94, -72, 76, 20, -26, 17, storey=4.2, pitch=3.8)
    house(44, -66, 23, 13, -20, 9)
    house(-3, -46, 28, 11, -9, 8)
    # Guard tower on its steel legs by the dock, and the dock itself.
    for sx in sides:
        for sy in sides:
            beam(gear, (118+sx*2.6, -92+sy*2.6, -38), (118+sx*1.5, -92+sy*1.5, -14), .4, .4)
    block(clear, 115.4, 120.6, -94.6, -89.4, -14, -11)
    pyramid(gear, 114.8, 121.2, -95.2, -88.8, -11, 1.8)
    solid(115, 121, -95, -89, -38, -9)
    block(concrete, 44, 138, -102, -86, -44, -36.6, True)
    for k in range(9):
        tube(dark, (46+k*11, -102.6, -44), (46+k*11, -102.6, -34), .5, .5, 6)
    for k in range(70):
        a = k*2.39996
        r = 34+92*((k*37) % 70)/70
        x, y = r*1.6*cos(a), 6+r*.62*sin(a)
        if (-62 < x < 78 and -22 < y < 30) or (50 < x < 132 and y < -56):
            continue
        fall = -.0012*x*x*(1.4 if x < 0 else 1.)-.0042*y*y
        z = max(-34, fall)
        h = 5+(k*7 % 6)
        loft(crown_, [ring(x, y, z+h*t, h*q, h*q, 7, k) for t, q in ((-.9, .1), (.2, .4), (.6, .42), (1, .08))])
    stand("Alcatraz")


shadow_brick = paint("SF brick recess", "6f4433")
aluminium_ = paint("SF bright steel", "cfd6da", .6)
for build in (coit_tower, city_hall, memorial_houses, palace_of_fine_arts, grace_cathedral, st_mary, churches, mission_dolores, painted_ladies,
              park_museums, legion_of_honor, sutro_tower, fort_point, dutch_windmill, ghirardelli, alcatraz):
    build()
export("monuments", "sf")

# Blender payload: the towers of San Francisco's financial district and SoMa.
# X runs along the street named by the site's heading, Y to its right.
quartz = paint("SF white quartz", "e4dfd0")
aluminium = paint("SF bright steel", "cfd6da", .6)
planting = paint("SF planting", "4d6b36")
crown_ = paint("SF tree crown", "3c5c30")
trunk = paint("SF trunk", "6b5a45")


def superring(z, w, n=48, power=.62, dx=0., dy=0., d=None):
    """A square whose corners are drawn as soft curves."""
    result = []
    for i in range(n):
        c, s = cos(tau*(i+.5)/n), sin(tau*(i+.5)/n)
        result.append((dx+(abs(c)**power)*(1 if c > 0 else -1)*w, dy+(abs(s)**power)*(1 if s > 0 else -1)*(d or w), z))
    return result


def tree(x, y, z, h, seed=0):
    tube(trunk, (x, y, z), (x, y, z+h*.4), .22, .16, 5)
    loft(crown_, [ring(x, y, z+h*t, h*r, h*r, 7, seed) for t, r in ((.28, .12), (.5, .33), (.75, .27), (1, .05))])


def salesforce():
    """An obelisk with soft corners whose fins dissolve into a lit crown."""
    skin = wall("dde3e6", 4.35, 1.52, .86, .74, .50, "3d5a6b", "a9b8c0", .9)
    levels = [(-5, 27.1), (12, 27.1), (60, 27.1), (110, 26.7), (150, 26.1), (190, 25.1), (225, 23.9), (255, 22.5), (280, 21.0), (296, 19.9)]
    loft(skin, [superring(z, w) for z, w in levels])
    # The perforated crown: open lattice around the lantern.
    lantern = glow("cfe0ff", 1.5, "8d9aa3")
    loft(lantern, [superring(z, w) for z, w in ((296, 18.6), (312, 17.2), (322, 16.2))])
    for z, w in ((297, 19.8), (304, 19.3), (311, 18.7), (318, 18.0), (325.4, 17.2)):
        loft(aluminium, [superring(h, w+.35) for h in (z-.35, z+.35)])
    n = 48
    foot, head = superring(296, 20.1), superring(326, 17.3)
    for i in range(n):
        beam(aluminium, foot[i], head[i], .42, .9)
    # Vertical fins that catch the sun on the shaft.
    for a, b in zip(levels[1:], levels[2:]):
        low, high = superring(a[0], a[1]+.25), superring(b[0], b[1]+.25)
        for i in range(0, n, 2):
            beam(aluminium, low[i], high[i], .34, .5)
    # A slot runs up two opposite sides.
    for s in sides:
        for a, b in zip(levels[1:], levels[2:]):
            beam(void, (s*(a[1]+.1), 0, a[0]), (s*(b[1]+.1), 0, b[0]), 2.2, .9)
    for z0, z1, w in ((-5, 150, 26), (150, 225, 24.5), (225, 326, 20)):
        solid(-w, w, -w, w, z0, z1)
    stand("SalesforceTower")


def transit_center():
    """The undulating white awning of the terminal and the park on its roof."""
    lace = wall("eef0ee", 2.4, 2.4, .5, .5, .1, "c3cbcd", "e6e8e6", .3)
    hall = wall("aab3b6", 7, 3., .9, .86, .4, "33474f", "8d989c", .8)
    block(hall, -210, 210, -19, 19, -5, 15)
    n = 60
    for s in sides:
        rows = []
        for z, reach in ((9.5, 22.5), (13, 25.2), (17, 25.4), (21, 23.2)):
            rows.append([(-213+426*i/n, s*(reach+1.5*sin(i*.72)*(1 if z < 20 else .3)), z) for i in range(n+1)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                start = len(points)
                points.extend([a[i], a[i+1], b[i+1], b[i]])
                faces.append((start, start+1, start+2, start+3))
                colors.append(lace)
    for x in (-213, 213):
        block(lace, x-.8, x+.8, -23, 23, 9, 21)
    block(gear, -213, 213, -22, 22, 19.4, 20.6)
    block(grass, -211, 211, -21, 21, 20.6, 21)
    for s in sides:
        block(aluminium, -213, 213, s*22-.25, s*22+.25, 20.6, 22.2)
    path = [(-205+410*i/40, 9*sin(i*.55)) for i in range(41)]
    for a, b in zip(path, path[1:]):
        beam(paving, (*a, 21.05), (*b, 21.05), 4, .16)
    for i in range(96):
        x = -205+410*((i*61) % 96)/96
        y = 17*sin(i*2.4)
        if abs(y-9*sin((x+205)/410*40*.55)) > 4:
            tree(x, y, 21, 5+(i*7 % 5), i)
    # The glass dome over the grand hall.
    dome(clear, 42, 0, 21, 13, 5, 24)
    for x in range(-195, 210, 30):
        for s in sides:
            beam(quartz, (x-5, s*18, -3), (x, s*21, 10), .9, .9)
            beam(quartz, (x+5, s*18, -3), (x, s*21, 10), .9, .9)
    solid(-213, 213, -23, 23, -5, 22)
    stand("TransitCenter")


def transamerica():
    """The pyramid: quartz panels, two wings and a louvred spire."""
    face = wall("e6e1d4", 3.96, 2.45, .60, .50, .12, "28323a", "e0dbcd", .8)
    def half(z):
        return 24.4*(1-z/263)
    loft(face, [rect(-half(z), half(z), -half(z), half(z), z) for z in (14, 200)])
    spire = paint("SF spire", "bfc3c4", .5)
    loft(spire, [rect(-half(z), half(z), -half(z), half(z), z) for z in (200, 252)])
    for k in range(20):
        z = 202+k*2.4
        w = half(z)+.12
        loft(quartz if k % 2 else gear, [rect(-w, w, -w, w, h) for h in (z, z+.5)])
    loft(clear, [rect(-half(z), half(z), -half(z), half(z), z) for z in (252, 261)])
    tube(glow("ffffff", 5., "eeeeee"), (0, 0, 259), (0, 0, 262), .9, .5, 8)
    # Corner ribs.
    for x in sides:
        for y in sides:
            beam(quartz, (x*half(14), y*half(14), 14), (x*half(252), y*half(252), 252), 1.2, 1.2)
    # Elevator shaft and smoke tower, vertical against the slope.
    for s in sides:
        block(face, min(s*8, s*15.5), max(s*8, s*15.5), -5.2, 5.2, 98, 196)
        loft(quartz, [rect(min(s*8, s*15.5), max(s*8, s*15.5), -5.2, 5.2, 196), rect(min(s*6, s*7.4), max(s*6, s*7.4), -4, 4, 200)])
        solid(s*8, s*15.5, -5.2, 5.2, 98, 197)
    # The splayed base: tetrahedra between ground and the fifth floor.
    block(wall("d9d4c6", 6, 3, .85, .8, .3, "27333b", "bcb7aa", .8), -19, 19, -19, 19, -5, 14)
    for t in range(5):
        a = -24+t*12
        for s in sides:
            for d in sides:
                if abs(a+d*6) <= 24:
                    beam(quartz, (a, s*23.4, 14), (a+d*6, s*26.5, -3), 1.5, 1.5)
                    beam(quartz, (s*23.4, a, 14), (s*26.5, a+d*6, -3), 1.5, 1.5)
    loft(quartz, [rect(-24.8, 24.8, -24.8, 24.8, z) for z in (13, 15)])
    # Redwood grove on the east side.
    for i in range(14):
        x, y = 33+(i*37 % 12), -22+(i*17 % 45)
        loft(crown_, [ring(x, y, h, r, r, 7, i) for h, r in ((1, 3), (8, 2.7), (20, .2))])
    for k in range(7):
        z0, z1 = k*37-5 if k else -5, (k+1)*37
        w = half(max(0, z0))
        solid(-w, w, -w, w, z0, z1)
    stand("Transamerica")


def sawtooth(x0, x1, y0, y1, z, pitch=6., depth=1.7):
    """A rectangle drawn with triangular bays, as on 555 California Street."""
    out = []
    for (ax, ay), (bx, by), (nx, ny) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        n = max(1, round((abs(bx-ax)+abs(by-ay))/pitch))
        for i in range(n):
            t, u = i/n, (i+.5)/n
            out.append((ax+(bx-ax)*t, ay+(by-ay)*t, z))
            out.append((ax+(bx-ax)*u+nx*depth, ay+(by-ay)*u+ny*depth, z))
    return out


def california_555():
    """Carnelian granite folded into bay windows, cut back near the top."""
    carnelian = wall("5a3f38", 4.05, 1.5, .62, .56, .30, "1b2126", "4c352f", 1)
    cap = paint("SF carnelian", "4a332e")
    block(paint("SF plaza", "5d4c46"), -48, 48, -34, 30, -5, 1.2)
    for z0, z1, (x0, x1, y0, y1) in ((-5, 160, (-41, 41, -21, 21)), (160, 190, (-41, 34, -21, 21)), (190, 212, (-34, 34, -21, 15)), (212, 230, (-34, 24, -15, 15)), (230, 237, (-22, 18, -12, 12))):
        loft(carnelian, [sawtooth(x0, x1, y0, y1, z) for z in (z0, z1)])
        loft(cap, [sawtooth(x0-.2, x1+.2, y0-.2, y1+.2, z) for z in (z1-1.2, z1+.5)])
        solid(x0-1, x1+1, y0-1, y1+1, z0, z1)
    stand("California555")


def fremont_181():
    """A folded glass blade held by white braces and a needle."""
    glass = wall("b9c5ca", 4.1, 1.5, .93, .82, .52, "3b5a69", "7d929c", .9)
    levels = [(-5, 18, 20), (34, 17, 19), (110, 18.5, 17), (180, 16, 15), (214, 14, 13)]
    def plan(w, d, z):
        return [(-w, -d*.55, z), (-w*.55, -d, z), (w*.55, -d, z), (w, -d*.55, z), (w, d*.55, z), (w*.55, d, z), (-w*.55, d, z), (-w, d*.55, z)]
    rows = [plan(w, d, z) for z, w, d in levels]
    loft(glass, rows)
    for a, b in zip(rows, rows[1:]):
        for k in range(8):
            beam(aluminium, a[k], b[k], 1., 1.)
        for k in (1, 3, 5, 7):
            beam(aluminium, a[k], b[(k+1) % 8], .9, .9)
            beam(aluminium, a[(k+1) % 8], b[k], .9, .9)
    tip = plan(12, 11, 236)
    for k in range(8):
        beam(aluminium, rows[-1][k], (*tip[k][:2], 224+(k in (0, 7, 1, 6))*8), .7, .7)
    loft(clear, [plan(13, 12, 214), plan(11.5, 10.5, 224)])
    tube(aluminium, (-6, -5, 214), (-6, -5, 245), .9, .2, 8)
    tube(beacon, (-6, -5, 245), (-6, -5, 246.2), .5)
    for z0, z1, w, d in ((-5, 110, 18, 19), (110, 214, 17, 16), (214, 232, 12, 11)):
        solid(-w, w, -d, d, z0, z1)
    stand("Fremont181")


def millennium():
    glass = wall("aeb9bd", 3.3, 1.6, .92, .70, .42, "4c6878", "8fa1aa", .25)
    plan = [(-23, -10), (-17, -16), (6, -16), (9, -13), (20, -13), (23, -9), (23, 10), (17, 16), (-6, 16), (-9, 13), (-20, 13), (-23, 9)]
    prism(glass, plan, -5, 190)
    prism(clear, [(x*.93, y*.93) for x, y in plan], 190, 197)
    for x, y in plan[::2]:
        beam(aluminium, (x, y, 0), (x, y, 193), .5, .5)
    block(wall("b9b2a4", 4, 2.4, .7, .7, .2, "27333b", "9c9588", .6), 26, 62, -18, 18, -5, 43, True)
    solid(-23, 23, -15, 15, -5, 197)
    stand("MillenniumTower")


def slab_tower(name, slabs, podium=None):
    """Embarcadero Center: thin staggered slabs with deep vertical ribs."""
    ribbed = wall("d2c8b4", 3.75, 1.35, .46, .95, .10, "2a333a", "b5ac9a", 1)
    edge = paint("SF buff concrete", "cbc1ad")
    if podium:
        x0, x1, y0, y1 = podium
        block(wall("cfc5b1", 4.4, 4., .72, .62, .15, "26313a", "b9b09e", .8), x0, x1, y0, y1, -5, 12, True)
        block(edge, x0-1, x1+1, y0-1, y1+1, 11.4, 13)
        for i in range(8):
            tree(x0+4+i*(x1-x0-8)/7, y0+3, 13, 5, i)
    for x0, x1, y0, y1, top in slabs:
        block(ribbed, x0, x1, y0, y1, -5, top, True)
        for x in (x0, x1):
            block(edge, x-.6, x+.6, y0-.3, y1+.3, -5, top+1.5)
        block(edge, x0, x1, y0, y1, top, top+1.2)
        n = int((x1-x0)/5.4)
        for i in range(1, n):
            x = x0+(x1-x0)*i/n
            for y in (y0, y1):
                block(edge, x-.3, x+.3, y-.35, y+.35, 10, top)
    stand(name)


def embarcadero():
    slab_tower("Embarcadero1", [(-37, 37, -5, 5, 173), (-32, 32, 5, 11, 154), (-32, 32, -11, -5, 154), (-21, 21, 11, 16, 129), (-18, 18, -16, -11, 129)], (-44, 44, -24, 24))
    for k in (2, 3):
        slab_tower(f"Embarcadero{k}", [(-39, 39, -5, 5, 130), (-36, 36, 5, 17, 107), (-30, 30, -11, -5, 118), (-22, 22, -17, -11, 107)], (-46, 46, -24, 24))
    slab_tower("Embarcadero4", [(-32, 32, -5, 5, 174), (-31, 31, 5, 10, 165), (-30, 30, -10, -5, 154), (-28, 28, 10, 15, 147), (-24, 24, -15, -10, 132)], (-42, 42, -25, 24))


def hyatt_regency():
    """Floors step back like a staircase around John Portman's atrium."""
    rooms = wall("cbbfa9", 3.2, 4.1, .80, .56, .12, "2c363c", "b8ac97", .3)
    rim = paint("SF buff concrete", "c5baa5")
    floors = 17
    for i in range(floors):
        z = 12+i*3.3
        y0 = -36+i*2.9
        block(rooms, -56, 56, y0, 38, z, z+3.3)
        block(rim, -56.5, 56.5, y0-.8, y0+.7, z+2.7, z+4)
    block(rooms, -58, 58, -38, 38, -5, 12, True)
    for i in range(0, floors, 4):
        solid(-56, 56, -36+i*2.9, 38, 12+i*3.3, 12+min(floors, i+4)*3.3)
    top = 12+floors*3.3
    block(rim, -34, 34, 14, 38, top, top+6, True)
    # The revolving restaurant.
    tube(rim, (0, 24, top+6), (0, 24, top+9), 9, 15, 32)
    tube(clear, (0, 24, top+9), (0, 24, top+13), 15.6, 15.6, 32)
    tube(rim, (0, 24, top+13), (0, 24, top+14.4), 16.4, 15, 32)
    drum(0, 24, 16, top+6, top+15)
    stand("HyattRegency")


def california_345():
    """The pincers: two turned towers joined by a glass bridge above the shaft."""
    pale_ = wall("c9c2b4", 3.8, 1.6, .52, .60, .18, "28333a", "b3ac9e", .9)
    block(pale_, -42, 42, -20.5, 20.5, -5, 15, True)
    for z0, z1, w, d in ((15, 132, 20.6, 20), (132, 140, 18, 16)):
        block(pale_, -w, w, -d, d, z0, z1, True)
    for s in sides:
        cx = s*13.8
        for z0, z1, r in ((140, 173, 13.4), (173, 178, 9.5)):
            loft(pale_, [[(cx+r, 0, z), (cx, r, z), (cx-r, 0, z), (cx, -r, z)] for z in (z0, z1)])
            drum(cx, 0, r*.8, z0, z1)
        loft(quartz, [[(cx+r, 0, z), (cx, r, z), (cx-r, 0, z), (cx, -r, z)] for z, r in ((172, 14), (174, 14))])
        tube(aluminium, (cx, 0, 178), (cx, 0, 212), .8, .15, 8)
        tube(beacon, (cx, 0, 212), (cx, 0, 213), .4)
    for z in range(141, 172, 4):
        block(clear, -7, 7, -2.4, 2.4, z, z+3.2)
    solid(-8, 8, -3, 3, 140, 173)
    stand("California345")


def california_101():
    """Philip Johnson's faceted cylinder above a leaning glass lobby."""
    grain = wall("c3b49e", 3.8, 1.5, .55, .56, .20, "26313a", "ac9e89", 1)
    teeth = 32
    def crown(z, r):
        return [(8+(r+(1.1 if i % 2 else -.9))*cos(tau*i/(2*teeth)), (r+(1.1 if i % 2 else -.9))*sin(tau*i/(2*teeth)), z) for i in range(2*teeth)]
    loft(grain, [crown(z, 27) for z in (18, 183)])
    loft(gear, [crown(z, 23) for z in (183, 187)])
    for i in range(16):
        a = tau*i/16
        tube(quartz, (8+25*cos(a), 25*sin(a), -4), (8+25*cos(a), 25*sin(a), 18), 1.3, 1.3, 8)
    loft(clear, [rect(-22, 32, -30, 30, -3), rect(-14, 28, -22, 22, 22)])
    for i in range(10):
        x = -38+(i*19 % 14)
        tree(x, -34+i*7.4, 0, 7, i)
    drum(8, 0, 27.6, -5, 185)
    stand("California101")


def rincon():
    """Two slim blue-green towers whose braces show through the glass."""
    for name, w, d, top in (("RinconSouth", 16.4, 11.4, 187), ("RinconNorth", 12.4, 16.2, 157)):
        glass = wall("a9bfc0", 3.1, 1.5, .94, .72, .5, "3f6f78", "88a7a9", .25)
        def oval(z, k=1.):
            return [(w*k*(abs(cos(a))**.7)*(1 if cos(a) > 0 else -1), d*k*(abs(sin(a))**.7)*(1 if sin(a) > 0 else -1), z) for a in (tau*(i+.5)/28 for i in range(28))]
        loft(glass, [oval(-5), oval(top)])
        loft(aluminium, [oval(top, 1.03), oval(top+1, 1.03)])
        loft(clear, [oval(top+1, .9), oval(top+8, .82)])
        for s in sides:
            for k in range(6):
                z = 8+k*(top-10)/6
                e = (top-10)/6
                if w > d:
                    beam(quartz, (s*w*.99, -d*.5, z), (s*w*.99, d*.5, z+e), .8, .8)
                    beam(quartz, (s*w*.99, d*.5, z), (s*w*.99, -d*.5, z+e), .8, .8)
                else:
                    beam(quartz, (-w*.5, s*d*.99, z), (w*.5, s*d*.99, z+e), .8, .8)
                    beam(quartz, (w*.5, s*d*.99, z), (-w*.5, s*d*.99, z+e), .8, .8)
        solid(-w*.93, w*.93, -d*.93, d*.93, -5, top+8)
        stand(name)


def new_montgomery():
    """The 1925 Telephone Building: terracotta cliffs and eight stone eagles."""
    tile = wall("cfc8b6", 3.9, 2.3, .52, .66, .06, "23282c", "aaa392", .7)
    pale_ = paint("SF terracotta", "d6cfbd")
    for wings in ([(-24, 24, -22, 8, 62), (-22, 20, -20, 6, 96)], [(-24, 2, -22, 22, 58), (-22, 0, -20, 20, 88)]):
        rise(tile, wings, pale_)
    rise(tile, [(-18, 14, -17, 3, 112), (-15, 11, -14, 0, 126)], pale_, 96)
    block(pale_, -11, 7, -11, -3, 126, 133, True)
    for x in (-24, -16, -8, 0, 8, 16, 24):
        for y in (-22.3,):
            block(pale_, x-.8, x+.8, y-.7, y+.7, 0, 65)
            statue(pale_, x, y, 65, 3)
    for x in (-14, 10):
        for y in (-13, -1):
            for d in sides:
                statue(pale_, x, y+d*.9, 126, 5)
    stand("NewMontgomery140")


def marriott():
    """The jukebox: glass fans stacked on every shoulder of the hotel."""
    rooms = wall("a8b0b4", 3., 2., .72, .56, .30, "39505c", "8a9599", .25)
    fan = wall("cfd8dc", 1.6, 1.6, .9, .9, .7, "557a8c", "9fb3bc", .5)
    # (half width, y0, y1, top): the central slab and its lower wings.
    block(rooms, -52, 52, -34, 34, -5, 22, True)
    for w, y0, y1, top in ((14, -26, 26, 110), (25, -22, 22, 88), (36, -18, 18, 66), (47, -14, 14, 46)):
        block(rooms, -w, w, y0, y1, 22, top, True)
        r = min(w, 14)
        for s in sides if w > 14 else (0,):
            cx = s*(w-7) if s else 0
            q = 7 if s else 14
            outline = [(q*cos(pi*k/14), q*sin(pi*k/14)) for k in range(15)]
            loft(fan, [[(cx+x, y, top+h) for x, h in outline] for y in (y0+1, y1-1)])
            for k in range(1, 14):
                for y in (y0+.6, y1-.6):
                    beam(aluminium, (cx, y, top), (cx+q*cos(pi*k/14), y, top+q*sin(pi*k/14)), .28, .28)
    solid(-9, 9, -24, 24, 110, 121)
    tube(aluminium, (0, 0, 123), (0, 0, 133), .5, .1, 6)
    stand("Marriott")


def sfmoma():
    """Botta's brick steps and striped drum before the rippled white annex."""
    red = paint("SF Botta brick", "9a5a43")
    shadow_ = paint("SF brick recess", "6f3d2d")
    for x0, x1, y0, y1, top in ((-42, -4, -33, 33, 16), (-32, -4, -27, 27, 25), (-20, -4, -20, 20, 33)):
        block(red, x0, x1, y0, y1, -5, top, True)
        for z in range(3, int(top), 3):
            block(shadow_, x0-.15, x1, y0-.15, y1+.15, z, z+.4)
    n = 12
    for k in range(n):
        m = void if k % 2 else quartz
        tube(m, (-22, 0, 25+k*1.3), (-22, 0, 25+(k+1)*1.3), 9.4, 9.4, 28)
    loft(clear, [[(p[0], p[1], 40.6+(p[0]+31.4)*.30) for p in ring(-22, 0, 0, 9, 9, 28)], [(p[0], p[1], 41.2+(p[0]+31.4)*.32) for p in ring(-22, 0, 0, 9, 9, 28)]])
    drum(-22, 0, 9.4, 25, 44)
    skin = paint("SF rippled white", "e3e5e3")
    rows = []
    for k in range(17):
        z = -3+k*3.9
        bulge = 3.2*sin(k*.38)
        rows.append([(x0+(-1 if i < 1 else 1)*0, y, z) for i, (x0, y) in enumerate(
            [(-2-bulge*.8, -50+k*.9), (-3.5-bulge, -20), (-2.5-bulge*.6, 12), (-1-bulge, 50-k*.5), (24+bulge*.2, 50-k*.5), (24, -50+k*.9)])])
    loft(skin, rows)
    for k in range(1, 16, 2):
        z = -3+k*3.9
        block(paint("SF dark glazing", "2d3b43", .4), 23.8, 24.4, -36, 44, z, z+1.7)
    solid(-6, 24, -46, 46, -5, 59)
    stand("SFMOMA")


def russ_building():
    gothic = wall("c4baa6", 3.8, 2.1, .50, .62, .06, "242a2e", "a59c89", .7)
    cap = paint("SF gothic stone", "cbc2ae")
    rise(gothic, [(-23, 23, -41, 41, 74), (-21, 21, -30, 30, 95), (-17, 17, -18, 18, 121), (-12, 12, -12, 12, 130)], cap)
    for x0, x1, y0, y1, z in ((-23, 23, -41, 41, 74), (-21, 21, -30, 30, 95), (-17, 17, -18, 18, 121), (-12, 12, -12, 12, 130)):
        for i in range(9):
            t = i/8
            for y in (y0, y1):
                pyramid(cap, x0+(x1-x0)*t-.8, x0+(x1-x0)*t+.8, y-.8, y+.8, z, 5)
            for x in (x0, x1):
                pyramid(cap, x-.8, x+.8, y0+(y1-y0)*t-.8, y0+(y1-y0)*t+.8, z, 5)
    stand("RussBuilding")


def nob_hill():
    """The Mark Hopkins with its angled wings, and the Fairmont opposite."""
    red = wall("a5684e", 3.4, 2.6, .46, .56, .05, "262b2f", "8e5944", .3)
    trim = paint("SF cream terracotta", "ddd0b4")
    rise(red, [(-29, 29, -8, 30, 42)], trim)
    for s in sides:
        plan = [(s*9, -8), (s*23, -31), (s*32, -25), (s*20, 2)]
        prism(red, plan, -5, 48)
        prism(trim, plan, 48, 49.5)
        solid(s*14, s*28, -25, -8, -5, 49)
    rise(red, [(-13, 13, -15, 14, 76)], trim, 0)
    rise(wall("d9ccb0", 4., 2.6, .56, .72, .05, "262b2f", "c9bc9f", .3), [(-11, 11, -12, 11, 87)], trim, 76)
    hip(copper, -9, 9, -10, 9, 87, 6, 5, 6)
    tube(aluminium, (0, 0, 92), (0, 0, 104), .3, .08, 6)
    stand("MarkHopkins")

    grey = wall("d8d1c1", 4.4, 3.2, .42, .56, .05, "252b2f", "cdc6b6", .3)
    pale_ = paint("SF pale stone", "ddd6c6")
    block(grey, -36, 36, -42, 42, -5, 33, True)
    for z in (6, 27, 33):
        block(pale_, -37, 37, -43, 43, z, z+1.1)
    columns(pale_, (-37.5, -20), (-37.5, 20), 9, 7, 26, 1.1)
    block(pale_, -40, -36, -22, 22, 26, 29)
    for x in range(-4, 5):
        beam(paint(f"SF flag {x % 3}", ("b3262e", "2f4f8f", "e2c04c")[x % 3]), (-37, x*9, 35), (-37, x*9+2.4, 35.2), .1, 1.8)
        tube(aluminium, (-37, x*9, 33), (-37, x*9, 37), .1, .05, 5)
    tower = wall("cdc7b8", 3.2, 2.2, .7, .6, .16, "2b363d", "b9b3a5", .3)
    block(tower, 38, 62, -12, 12, -5, 99, True)
    block(pale_, 36.5, 63.5, -13.5, 13.5, 92, 100)
    block(clear, 63, 65, -3, 3, 0, 96)
    stand("Fairmont")


def ferry_building():
    """Arthur Page Brown's 1898 terminal: arcades, a long skylight, the tower."""
    pale_ = paint("SF ferry stone", "cfcabc")
    mid = paint("SF ferry trim", "ddd8ca")
    recess = wall("6a6f70", 5.2, 1.6, .9, .9, .25, "26323a", "5d6466", .7)
    lead_ = paint("SF ferry roof", "7a8584", .2)
    # X points to the bay, Y along the waterfront; the tower faces the city.
    block(pale_, -26, 26, -101, 101, -3, 1.4)
    for x0, x1, h in ((-27, -10, 15.5), (12, 25, 13)):
        block(recess, x0+.9, x1-.9, -100, 100, 1, h)
        block(mid, x0-.7, x1+.7, -101.2, 101.2, h, h+1.3)
        block(lead_, x0+.6, x1-.6, -100, 100, h+1.3, h+1.9)
    for x in (-27, 25):
        for k in range(41):
            y = -100+k*5
            block(pale_, x-.7, x+.7, y-.8, y+.8, 1, 13.4)
        for k in range(40):
            y = -97.5+k*5
            plate(pale_, (x, y-2.5), (x, y+2.5), [(0, 7.1), (.8, 7.1)]+[(2.5-1.7*cos(pi*j/8), 7.1+1.7*sin(pi*j/8)) for j in range(9)]+[(4.2, 7.1), (5, 7.1), (5, 9.8), (0, 9.8)], -.6, .6)
            block(mid, x-.5, x+.5, y-2.5, y+2.5, 12.2, 13.4)
    for y in (-100, 100):
        plate(pale_, (-26, y), (24, y), [(0, 0), (50, 0), (50, 15), (34, 15), (25, 21), (16, 15), (0, 15)], -.7, .7)
    # The nave and its long skylight.
    gable(lead_, -10.5, 12.5, -99, 99, 15, 6.4, True)
    gable(clear, -4.4, 6.4, -96, 96, 19.2, 3.8, True)
    for k in range(33):
        y = -96+k*6
        for s in sides:
            beam(mid, (1+s*5.5, y, 19.3), (1, y, 23.2), .3, .3)
    # Clock tower after the Giralda of Seville.
    shaft = [(-27, 0)]
    cx = -21.5
    def stage(w, z0, z1, m=pale_, coping=True):
        block(m, cx-w, cx+w, -w, w, z0, z1)
        if coping:
            block(mid, cx-w-.7, cx+w+.7, -w-.7, w+.7, z1-.9, z1+.5)
    stage(6.6, 0, 40)
    for a, b in (((cx-6.6, -6.6), (cx+6.6, -6.6)), ((cx+6.6, -6.6), (cx+6.6, 6.6)), ((cx+6.6, 6.6), (cx-6.6, 6.6)), ((cx-6.6, 6.6), (cx-6.6, -6.6))):
        for z in (20, 26):
            bays(window, a, b, 3, z, z+4, .34, arch, .2)
        for z in (6, 17, 32.4):
            plate(mid, a, b, [(-.5, z), (13.7, z), (13.7, z+.8), (-.5, z+.8)], -.6, .6)
        disc(mid, a, b, 6.6, 36.3, 3.7, -.5, .5, 28)
        disc(glow("fff2cf", 1.8, "f1ecdc"), a, b, 6.6, 36.3, 3.2, -.65, .65, 28)
        along = (Vector(b)-Vector(a)).normalized()
        out = Vector((along.y, -along.x))
        hub = Vector((a[0]+along.x*6.6+out.x*.75, a[1]+along.y*6.6+out.y*.75, 36.3))
        flat = Vector((along.x, along.y, 0))
        beam(void, hub, hub+flat*1.4+Z*1.1, .3, .12)
        beam(void, hub, hub-flat*.7+Z*2.6, .22, .12)
        for k in range(12):
            p = hub+flat*(2.75*cos(tau*k/12))+Z*(2.75*sin(tau*k/12))
            box(void, *p, .25, .25, .42)
    for w, z0, z1 in ((5.2, 40.5, 49), (3.9, 49.5, 57), (2.7, 57.5, 63.5)):
        for sx in sides:
            for sy in sides:
                block(pale_, cx+sx*w-.9*sx-.7, cx+sx*w-.9*sx+.7, sy*w-.9*sy-.7, sy*w-.9*sy+.7, z0, z1)
                pyramid(mid, cx+sx*w-.6, cx+sx*w+.6, sy*w-.6, sy*w+.6, z1+1, 2.4)
        for a, b in (((cx-w, -w), (cx+w, -w)), ((cx+w, -w), (cx+w, w)), ((cx+w, w), (cx-w, w)), ((cx-w, w), (cx-w, -w))):
            columns(pale_, a, b, 5, z0, z1-1.4, .38, 6)
        block(shadow, cx-w*.55, cx+w*.55, -w*.55, w*.55, z0, z1)
        block(mid, cx-w-.5, cx+w+.5, -w-.5, w+.5, z1-1.4, z1+.6)
    tube(pale_, (cx, 0, 64), (cx, 0, 67), 1.9, 1.7, 12)
    dome(lead_, cx, 0, 67, 1.9, 2.4, 14)
    tube(aluminium, (cx, 0, 69), (cx, 0, 76), .16, .06, 6)
    solid(-27, 25, -101, 101, -3, 15)
    solid(-9, 11, -99, 99, 15, 21)
    for w, z0, z1 in ((6.6, 15, 41), (5.2, 41, 50), (3.9, 50, 58), (2.7, 58, 64), (1.5, 64, 74)):
        solid(cx-w, cx+w, -w, w, z0, z1)
    sign = glow("ff5a3c", 3., "a8402f")
    beam(sign, (-26.5, -34, 18), (-26.5, -11, 18), .5, 2.2)
    beam(sign, (-26.5, 11, 18), (-26.5, 34, 18), .5, 2.2)
    stand("FerryBuilding")


def chase_center():
    """A white drum wrapped by slanted panels, with the outdoor screen."""
    panel = paint("SF arena white", "e4e6e6")
    glass = wall("b7c1c6", 5, 2, .92, .85, .4, "3a525f", "8b9aa2", .8)
    def oval(z, a, b, n=56, phase=0.):
        return [(a*(abs(cos(t))**.82)*(1 if cos(t) > 0 else -1), b*(abs(sin(t))**.82)*(1 if sin(t) > 0 else -1), z+phase*sin(2*t)) for t in (tau*(i+.5)/n for i in range(n))]
    loft(glass, [oval(-4, 62, 55), oval(33, 61, 54)])
    for k, (z0, z1, w) in enumerate(((9, 15.5, 3), (17, 23.5, 4.4), (25, 31.5, 5), (33, 38, 3.4))):
        loft(panel, [oval(z0, 62+w, 55+w, phase=1.6), oval(z1, 63+w, 56+w, phase=-1.4)])
    loft(paint("SF arena roof", "c9cdce"), [oval(37.6, 60, 53), oval(41, 40, 35), oval(42, 10, 8)])
    plant(-18, 18, -10, 10, 41, 2.6)
    block(gear, -82, -80, -16, 16, 0, 20)
    beam(screens[0], (-82.2, -15, 12), (-82.2, 15, 12), .4, 14)
    for x0, x1, y0, y1, top in ((-24, 16, -96, -66, 42), (-24, 16, 66, 96, 42)):
        block(glass, x0, x1, y0, y1, -4, top, True)
        block(panel, x0-.6, x1+.6, y0-.6, y1+.6, top-1, top+.8)
    drums.extend([0, 0, 66, 59, 0, -4, 41])
    stand("ChaseCenter")


def oracle_park():
    """The ballpark from its field out: seats, brick arcade, scoreboard, bottle."""
    turf, clay, chalk = paint("SF mown lawn", "4f8038"), paint("SF clay", "a4623f"), paint("SF chalk", "f2efe6")
    seats, rail = paint("SF green seats", "2b5145"), paint("SF green steel", "24463b", .2)
    brick_ = wall("8f4e38", 5.4, 4.4, .56, .70, .05, "2b3034", "83472f", .4)
    band = paint("SF ballpark stone", "d8cdb4")
    field = [(-16, -18), (71, -77), (116, -32), (119, 32), (73, 61), (-12, 20), (-21, 9), (-22, -7)]
    prism(turf, field, -3, .6)
    for k in range(0, 8):
        # Mowing stripes across the outfield.
        a, b = (28+k*10, -38), (28+k*10, 34)
        beam(paint("SF mown lawn light", "5d9144"), (*a, .62), (*b, .62), 5, .06)
    second = Vector((39, -3))
    loft(clay, [ring(20, -1.5, z, 28, 28, 36) for z in (.6, .7)])
    infield = [Vector((0, 0))+Vector((3, 0)), Vector((18, -18)), Vector((36, -3)), Vector((21, 16))]
    prism(turf, [tuple(p) for p in infield], .7, .78)
    loft(clay, [ring(19, -1.4, z, 3, 3, 14) for z in (.78, 1.)])
    for target in (field[1], field[4]):
        beam(chalk, (0, 0, .76), (*target, .76), .3, .05)
        tube(paint("SF foul pole", "e9a32a"), (*target, 0), (*target, 28), .3, .3, 6)
    for b_ in ((0, 0), tuple(second), (18, -21), (21, 18)):
        box(chalk, *b_, .82, 1.1, 1.1, .16)

    def mitre(i):
        p, q, r = Vector(field[i-1]), Vector(field[i]), Vector(field[(i+1) % 8])
        u, v = (q-p).normalized(), (r-q).normalized()
        a, b = Vector((u.y, -u.x)), Vector((v.y, -v.x))
        return (a+b)/(1+a.dot(b))

    crowd = [paint(f"SF crowd {k}", c) for k, c in enumerate(("35584c", "4a4f4c", "c0673a"))]
    for i in range(8):
        a, b = Vector(field[i]), Vector(field[(i+1) % 8])
        s, e = mitre(i), mitre((i+1) % 8)
        bleachers = i in (1, 2, 3)
        beam(rail, (*a, 1.2), (*b, 1.2), 2.4, .8)
        rows = 7 if bleachers else 17
        for j in range(rows):
            inner, outer = .5+2.5*j, 3.+2.5*j
            deck = 0 if j < 7 else (4 if j < 12 else 9)
            ring_ = [a+s*outer, b+e*outer, b+e*inner, a+s*inner]
            z = 1.6+j*1.3+deck
            loft(rail if j in (6, 11) else (crowd[(i+j) % 3] if j % 2 else seats), [[(p.x, p.y, h) for p in ring_] for h in (max(-3, z-3.4), z)])
        if bleachers:
            left, right = a+s*19, b+e*19
            wall_ = [left, right, b+e*21, a+s*21]
            loft(brick_ if i == 3 else band, [[(p.x, p.y, h) for p in wall_] for h in (-3, 11)])
            solids_ = [p for p in (a, b, left, right)]
        else:
            shell_ = [a+s*47, b+e*47, b+e*43, a+s*43]
            loft(brick_, [[(p.x, p.y, h) for p in shell_] for h in (-3, 29)])
            for z0, z1, w in ((9, 10.2, 47.6), (28.4, 30, 48)):
                loft(band, [[(p.x, p.y, h) for p in (a+s*w, b+e*w, b+e*42.6, a+s*42.6)] for h in (z0, z1)])
            loft(rail, [[(p.x, p.y, h) for p in (a+s*49, b+e*49, b+e*27, a+s*27)] for h in (36, 36.8)])
            n = max(1, round((b-a).length/8))
            for k in range(n+1):
                t = k/n
                foot, tip = (a+s*45).lerp(b+e*45, t), (a+s*27).lerp(b+e*27, t)
                beam(rail, (foot.x, foot.y, 28), (foot.x, foot.y, 36.5), .6, .6)
                beam(rail, (foot.x, foot.y, 33), (tip.x, tip.y, 36), .5, .7)
        # The seating bank as a few oriented slices of contact.
        n = max(1, round((b-a).length/18))
        for k in range(n):
            for lo, hi, z in ((1, 21, 14) if bleachers else (3, 22, 17), (1, 1, 0) if bleachers else (22, 48, 36)):
                if hi > lo:
                    c = (a+s*((lo+hi)/2)).lerp(b+e*((lo+hi)/2), (k+.5)/n)
                    drum(c.x, c.y, max((hi-lo)/2, 9.5), -3, z)
    lamps = glow("f4f7ff", 6., "dfe3e4")
    for x, y in ((22, 82), (-54, 24), (-54, -38), (22, -97), (122, -62), (136, 20)):
        tube(rail, (x, y, -2), (x, y, 47), 1.1, .7, 8)
        t = Vector((40-x, -6-y)).normalized()
        q = Vector((-t.y, t.x))*8
        beam(rail, (x-q.x, y-q.y, 48), (x+q.x, y+q.y, 48), .7, 5.6)
        for h in (46.2, 48, 49.8):
            beam(lamps, (x-q.x+t.x*.6, y-q.y+t.y*.6, h), (x+q.x+t.x*.6, y+q.y+t.y*.6, h), .4, 1.1)
        drum(x, y, 2, -2, 51)
    # Scoreboard, the slide shaped like a bottle and the giant old glove.
    a, b = Vector((88, -86)), Vector((129, -45))
    beam(rail, (*a, 18), (*b, 18), 3, 36)
    d = (b-a).normalized()
    front = Vector((-d.y, d.x))*1.8
    beam(screens[1], (a.x+d.x*5+front.x, a.y+d.y*5+front.y, 26), (b.x-d.x*5+front.x, b.y-d.y*5+front.y, 26), .4, 16)
    solid(94, 124, -84, -46, -2, 36)
    cola = paint("SF bottle", "3f7a4c", .1)
    base_ = Vector((128, -22, 9))
    axis = Vector((-.45, .1, .5)).normalized()
    for t0, t1, r0, r1 in ((0, 9, 2.4, 2.4), (9, 14, 2.4, 1.1), (14, 19, 1.1, .9), (19, 20, 1.2, 1.2)):
        tube(cola, base_+axis*t0, base_+axis*t1, r0, r1, 14)
    glove = paint("SF glove", "8a5a33")
    loft(glove, [ring(130, -4, z, w, 1.8, 12) for z, w in ((8, 2.6), (12, 4), (15, 3.6))])
    for k in range(4):
        beam(glove, (127.4+k*1.7, -4, 14), (126.8+k*2.1, -4, 20-(k == 0)*3), 1.4, 1.6)
    # King Street palms before the entrance towers.
    for i in range(14):
        x, y = -74+i*2.2, 26-i*7.5
        palm(x, y, 0, 13+(i % 3), i)
    for x, y in ((-62, -30), (-40, 58)):
        block(brick_, x-6, x+6, y-6, y+6, -3, 37, True)
        block(band, x-6.6, x+6.6, y-6.6, y+6.6, 35, 37)
        pyramid(rail, x-6.6, x+6.6, y-6.6, y+6.6, 37, 7)
    stand("OraclePark")


def palm(x, y, z, h, seed=0):
    tube(trunk, (x, y, z-1), (x+.3, y, z+h), .42, .3, 6)
    for k in range(9):
        a = tau*k/9+seed
        mid_ = (x+.3+2.4*cos(a), y+2.4*sin(a), z+h+.9)
        tip = (x+.3+4.4*cos(a), y+4.4*sin(a), z+h-1.5)
        beam(crown_, (x+.3, y, z+h), mid_, 1.1, .12)
        beam(crown_, mid_, tip, .9, .1)


screens = [paint(f"NY screen|{k}", "1a1c20") for k in range(2)]
for build in (salesforce, transit_center, transamerica, california_555, fremont_181, millennium, embarcadero, hyatt_regency,
              california_345, california_101, rincon, new_montgomery, marriott, sfmoma, russ_building, nob_hill, ferry_building,
              chase_center, oracle_park):
    build()
export("downtown", "sf")

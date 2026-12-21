# Blender MCP payload. See README for the shared mesh builders.
# Each mesh has its own frame, in metres, and a heading that turns its X axis
# from east towards south. Contact travels with it: `solids` are boxes (west,
# east, north, south, bottom, top) and `drums` are elliptical rings (east,
# south, half axes, open share of the radius, bottom, top).
concrete = paint("Rio concrete", "a39c90")
dark = paint("Rio shadow", "3a3c3d")
white = paint("Rio white", "cfccc4")
membrane = paint("Rio roof membrane", "d6d5cf")
steel = paint("Rio steel", "8b8f91", .3)
glass = paint("Rio window", "223644", .35)
stained = paint("Rio stained glass", "5a6f86", .2)
turf = paint("Rio turf", "3c6a2b")
stripe = paint("Rio turf stripe", "467a33")
line = paint("Rio pitch line", "c9cdc2")
track = paint("Rio running track", "4a6f94")
blue = paint("Rio seats blue", "2a5b96")
yellow = paint("Rio seats yellow", "c9a227")
pale = paint("Rio seats white", "b9bcbb")
green = paint("Rio seats green", "3d7a4d")
red = paint("Rio ramp red", "9c3324")
water = paint("Rio pool", "2f5a68", .3)
paving = paint("Rio paving", "8d877c")
asphalt = paint("Rio parade avenue", "77777a")
tram = paint("Rio tram yellow", "c79a1e")
lamp = paint("Rio lamp", "ffeccb", light=5)
solids, drums = [], []


def place(name, site, heading, dx=0, dy=0):
    for i, p in enumerate(points):
        points[i] = (p[0]+dx, p[1]+dy, p[2])
    for i in range(0, len(solids), 6):
        for j, d in enumerate((dx, dx, dy, dy)):
            solids[i+j] += d
    for i in range(0, len(drums), 7):
        drums[i] += dx
        drums[i+1] += dy
    mesh(name, site=site, heading=heading, solids=[float(v) for v in solids], drums=[float(v) for v in drums])
    solids.clear()
    drums.clear()


def sweep(palette, inner, outer, profile, n, group=1, start=0, stop=None):
    """Turn a closed section round an ellipse. Its first coordinate runs from
    the inner ellipse (0) to the outer one (1), the second is the height."""
    first, stop = len(points), n if stop is None else stop
    count = stop-start+1
    for t, z in profile:
        a, b = inner[0]+(outer[0]-inner[0])*t, inner[1]+(outer[1]-inner[1])*t
        points.extend((a*cos(tau*k/n), b*sin(tau*k/n), z) for k in range(start, stop+1))
    m = len(profile)
    for i in range(m):
        for k in range(count-1):
            p, q = first+i*count+k, first+(i+1) % m*count+k
            faces.append((p, p+1, q+1, q))
            colors.append(palette[((start+k)//group+i*3) % len(palette)])
    if count-1 < n:
        for k in (0, count-1):
            faces.append(tuple(first+i*count+k for i in range(m)))
            colors.append(palette[0])


def pitch(half, wide, z):
    for k in range(14):
        x = -half+(k+.5)*half/7
        box(stripe if k % 2 else turf, x, 0, z, half/7, 2*wide, .2)
    for s in sides:
        box(line, 0, s*wide, z+.12, 2*half, .35, .06)
        box(line, s*half, 0, z+.12, .35, 2*wide, .06)
        box(line, s*(half-16.5), 0, z+.12, .3, 40, .06)
        for j in sides:
            box(line, s*(half-8.2), j*20, z+.12, 16.5, .3, .06)
        beam(white, (s*half, -3.7, z+2.5), (s*half, 3.7, z+2.5), .2, .2)
    box(line, 0, 0, z+.12, .35, 2*wide, .06)
    rim = [(9.15*cos(tau*k/24), 9.15*sin(tau*k/24), z+.13) for k in range(24)]
    for k in range(24):
        beam(line, rim[k-1], rim[k], .3, .05)


def maracana():
    inner, outer = (79, 60), (160, 140)
    seats = [blue, yellow, pale, blue, green, yellow, blue, pale]
    sweep([paving], (0, 0), outer, [(0, -3), (1, -3), (1, .3), (0, .3)], 72)
    pitch(52.5, 34, .5)
    # The continuous lower bowl of 2013, a gallery of boxes, the upper ring.
    sweep(seats, inner, outer, [(-.13, .4), (-.13, 1.6), (.0, 4.4), (.13, 7.6), (.26, 11.4), (.26, .4)], 120, 3)
    sweep([glass], inner, outer, [(.27, 11), (.27, 15), (.36, 15), (.36, 11)], 72)
    sweep(seats, inner, outer, [(.24, 15), (.24, 16), (.45, 20.4), (.66, 25.6), (.80, 29.6), (.84, 29.6), (.84, 27), (.30, 14.4)], 120, 3)
    # The listed facade: sixty columns between two bands of concrete.
    sweep([concrete], inner, outer, [(.86, 24), (.86, 29.8), (.98, 31.4), (1, 31.4), (1, 27.2), (.9, 24)], 120)
    sweep([concrete], inner, outer, [(.86, 9.4), (.86, 10.8), (1.03, 10.8), (1.03, 9.4)], 120)
    sweep([dark], inner, outer, [(.82, 0), (.82, 27), (.86, 27), (.86, 0)], 72)
    for k in range(60):
        a = tau*(k+.5)/60
        c, s = cos(a), sin(a)
        beam(concrete, (158*c, 138*s, 0), (152*c, 132*s, 14), 2.4, 1.1)
        beam(concrete, (152*c, 132*s, 14), (159*c, 139*s, 28), 2.0, 1.0)
    # Sixty radial ribs carry the white membrane from the outer ring.
    for k in range(60):
        a, b = tau*k/60, tau*(k+1)/60
        m = (a+b)/2
        rings = []
        for t, z in [(0, 33.2), (.35, 34.6), (.7, 35.2), (1.01, 32.4)]:
            e, f = 79+81*t, 60+80*t
            crest = 1.7*(1-abs(t-.45))
            rings.append([(e*cos(a), f*sin(a), z), (e*cos(m), f*sin(m), z+crest), (e*cos(b), f*sin(b), z),
                          (e*cos(b), f*sin(b), z-.35), (e*cos(m), f*sin(m), z+crest-.35), (e*cos(a), f*sin(a), z-.35)])
        loft(membrane, rings)
        if k % 2:
            beam(steel, (80*cos(a), 61*sin(a), 32.6), (159*cos(a), 139*sin(a), 31), .5, .9)
        if k % 3 == 0:
            box(lamp, 78.6*cos(m), 59.6*sin(m), 32.4, 1.6, 1.6, .7)
    sweep([steel], (78, 59), (80, 61), [(0, 32.4), (0, 33.6), (1, 33.6), (1, 32.4)], 60)
    # Two monumental ramps climb from the avenues.
    for s in sides:
        for i, (z0, z1) in enumerate([(0, 4.5), (4.5, 9.5)]):
            y0, y1 = s*(196-i*24), s*(172-i*34)
            loft(concrete, [[(x, y, z+h) for x, h in [(-11, -1), (11, -1), (11, .5), (-11, .5)]] for y, z in [(y0, z0), (y1, z1)]])
        for x in (-10.6, 10.6):
            beam(white, (x, s*196, 1.6), (x, s*138, 11), .4, 1.1)
    drums.extend([0, 0, 160, 140, .47, 0, 11, 0, 0, 160, 140, .60, 11, 22, 0, 0, 160, 140, .80, 22, 32,
                  0, 0, 160, 140, .49, 32.4, 36.5, 0, 0, 160, 140, 0, -3, .4])
    place("Maracana", 5, -61, -3.7, 7.8)


def sambadrome():
    """Niemeyer's avenue: nine pairs of stands, two long ones and the arch."""
    box(asphalt, -8, 2.5, -.6, 660, 29, 1.7)
    for y in (-11.5, 16.5):
        box(line, -8, y, .3, 640, .5, .12)
    blocks = [(-295, -235, -1), (-227, -207, -1), (-205, -145, -1), (-140, -114, -1), (-115, -54, -1), (-53, -14, -1),
              (-24, 35, -1), (38, 58, -1), (80, 143, -1), (-296, -235, 1), (-227, -206, 1), (-205, -145, 1),
              (-140, -110, 1), (-115, -54, 1), (-53, -24, 1), (-24, 36, 1), (37, 60, 1), (80, 143, 1)]
    for k, (a, b, side) in enumerate(blocks):
        near, far = (22.5, 43.5) if side > 0 else (-16, -32.5)
        x, w = (a+b)/2, b-a
        # Boxes at street level, terraces on inclined walls above them.
        box(white, x, near+side*3, 1.9, w-1, 5, 3.4)
        box(dark, x, near+side*.4, 2.3, w-2, .4, 1.4)
        steps = 11
        for i in range(steps):
            t = i/(steps-1)
            y = near+side*3+(far-side*1.2-near-side*3)*t
            box(concrete if i % 2 else white, x, y, 4.2+8.8*t, w, abs(far-near-side*4)/steps+.4, .9)
        for i in range(int(w/10)+1):
            q = a+.6+i*(w-1.2)/int(w/10)
            beam(white, (q, near+side*5, 0), (q, far-side*1, 12.4), .8, 1.6)
            beam(white, (q, far-side*1.6, 0), (q, far-side*1.6, 12.6), .8, 1.4)
        box(white, x, far-side*.6, 14, w, .5, 1.6)
        solids.extend([a, b, min(near, far), max(near, far), 0, 4, a, b, min(near+side*10, far), max(near+side*10, far), 4, 14])
        if w > 40:
            for q in (a+4, b-4):
                tube(steel, (q, far, 0), (q, far, 27), .4, .22)
                box(lamp, q, far-side*.8, 27, 5, .8, 2.2)
    # The square of the Apotheosis, with a stand either side.
    box(paving, 235, -3, -.7, 175, 82, 1.8)
    for side, near, far in [(1, 47, 75), (-1, -41, -68)]:
        for i in range(13):
            t = i/12
            box(concrete if i % 2 else white, 215, near+(far-near)*t, 1.4+10.4*t, 116, 2.6, 1)
        for i in range(12):
            beam(white, (159+i*10.2, near, 0), (159+i*10.2, far, 11.4), .7, 1.4)
        solids.extend([157, 273, min(near, far), max(near, far), 0, 7])
    # A parabola with a pendant at its crown, on the axis of the avenue.
    x, middle = 345, -8
    def arch(half, height, n):
        return [(middle+half*(2*k/n-1), height*(1-(2*k/n-1)**2)) for k in range(n+1)]
    outer, inner = arch(33, 31, 32), arch(29.5, 27.5, 32)
    for k in range(32):
        loft(white, [[(q, *outer[k]), (q, *outer[k+1]), (q, *inner[k+1]), (q, *inner[k])] for q in (x-1.6, x+1.6)])
    for s in sides:
        path = [(middle+s*(1.2+12*t), 27.8-14.5*(1-t)**1.6) for t in [i/8 for i in range(9)]]
        for a, b in zip(path, path[1:]):
            beam(white, (x, *a), (x, *b), 3, 1.7)
    box(white, x, middle, 13, 3, 3, 3)
    box(white, x+4, middle, 2.4, 12, 40, 4.4)
    solids.extend([x-2, x+2, middle-33, middle-22, 0, 17, x-2, x+2, middle+22, middle+33, 0, 17,
                   x-2, x+2, middle-20, middle+20, 24, 31, x-2, x+10, middle-20, middle+20, 0, 4.6])
    place("Sambadrome", 6, 75.2)


def tomorrow():
    """The Museum of Tomorrow: a cantilevered spine with solar wings."""
    # Deck of the Mauá Pier, pools on both sides. Sea level is zero.
    box(paving, 20, 0, -2.4, 340, 76, 8.4)
    box(concrete, 20, 0, 1.6, 341, 77.4, .7)
    for y in (-27, 27):
        box(water, 34, y, 1.95, 270, 17, .2)
    def half(x):
        t = (x+168)/336
        return max(1.6, 25*sin(pi*min(1, t/.62)/2)**.9 if t < .62 else 25*cos(pi*(t-.62)/.80)**.85)
    def roof(x):
        t = (x+168)/336
        return 13.5+7.5*sin(pi*min(1, max(0, t*1.05)))**.8
    def belly(x):
        # Both ends float above the deck.
        return 2+max(0, (-92-x)/76*12.5)+max(0, (x-98)/70*13)
    n = 42
    stations = [-168+336*i/n for i in range(n+1)]
    for a, b in zip(stations, stations[1:]):
        rings = []
        for x in (a, b):
            w, top, low = half(x), roof(x), belly(x)
            low = min(low, top-1.2)
            rings.append([(x, -w*.72, low), (x, -w, low+(top-low)*.62), (x, -w*.45, top), (x, 0, top+1.4),
                          (x, w*.45, top), (x, w, low+(top-low)*.62), (x, w*.72, low)])
        loft(white if int((a+168)/8) % 2 else pale, rings)
    for i, x in enumerate(stations[3:-4]):
        w, top, low = half(x), roof(x), belly(x)
        for s in sides:
            beam(white, (x, s*w*.76, low), (x+3.2, s*(w+.9), low+(top-low)*.64), .7, .9)
            beam(white, (x+3.2, s*(w+.9), low+(top-low)*.64), (x, s*w*.45, top+.5), .7, .9)
            if low < 4:
                beam(glass, (x+4, s*w*.82, low+1), (x+4, s*w*1.0, low+(top-low)*.58), 5.2, .35)
    # Paired solar panels hinge along the spine like folded wings.
    for i in range(24):
        x = -104+i*9.4
        w, top = half(x), roof(x)
        lift = radians(28+14*sin(i*.55))
        for s in sides:
            reach = .72*w+3
            root = Vector((x, s*1.8, top+2.2))
            tip = root+Vector((2.4, s*reach*cos(lift), reach*sin(lift)))
            loft(steel, [[root-X*3.6, root+X*3.6, root+X*3.6+Z*.3, root-X*3.6+Z*.3],
                         [tip-X*2.2, tip+X*2.2, tip+X*2.2+Z*.3, tip-X*2.2+Z*.3]])
            beam(white, root, tip, .5, .5)
    beam(white, (-150, 0, roof(-150)+1.6), (150, 0, roof(150)+1.6), 2.4, 1.2)

    for k in range(8):
        a = tau*k/8
        beam(steel, (166, -27, 5), (166+4*cos(a), -27+4*sin(a), 5+2.4*(-1)**k), .5, .5)
    for x in range(-140, 185, 24):
        for y in (-37, 37):
            tube(steel, (x, y, 1.8), (x, y, 8), .14, .1)
            box(lamp, x, y, 8.2, .9, .9, .4)
    solids.extend([-150, 190, -38, 38, -6, 2, -92, 98, -24, 24, 2, 17, -160, 150, -14, 14, 12, 23])
    place("MuseumOfTomorrow", 7, -69.7, 3, 0)


def cathedral():
    """The Metropolitan Cathedral, a stepped cone lit by a cross of glass."""
    levels = 20
    def radius(z):
        t = z/75
        return 48-31.5*t**.92
    for i in range(levels):
        z0, z1 = 3.75*i, 3.75*(i+1)
        r = radius(z0+1.4)
        loft(concrete, [ring(0, 0, z, q, q, 48) for z, q in [(z0, r+1.1), (z0+1.1, r+.9), (z0+1.15, r-.6), (z1, r-1.4)]])
        n = max(20, 56-i*2)
        for k in range(n):
            a = tau*k/n
            if min(abs(sin(a)), abs(cos(a))) < 5.6/r:
                continue
            box_at = Vector((cos(a), sin(a), 0))
            beam(concrete, box_at*(r+.55)+Z*(z0+1), box_at*(r-.5)+Z*(z1+.1), .55, 1.5)
            if i % 2 == 0:
                b = a+tau/n/2
                p = Vector((cos(b), sin(b), 0))
                beam(dark, p*(r+.02)+Z*(z0+1.5), p*(r-.55)+Z*(z1-.3), .9, 1.2)
    # Four stained strips rise from the doors and meet over the nave.
    for k in range(4):
        a = tau*k/4
        out, along = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        previous = None
        for i in range(17):
            z = 7+i*4.25
            here = out*(radius(z)+.9)+Z*z
            if previous:
                loft(stained if i % 3 else blue, [[p+along*(s*w)+out*d for s, d in [(-1, 0), (1, 0), (1, -1.4), (-1, -1.4)]]
                                                  for p, w in [(previous, 4.6), (here, 4.5)]])
                beam(concrete, previous-along*4.9, here-along*4.8, .8, 1.6)
                beam(concrete, previous+along*4.9, here+along*4.8, .8, 1.6)
            previous = here
        box(dark, out.x*48.4, out.y*48.4, 3, 9 if k % 2 else 2, 2 if k % 2 else 9, 6)
        beam(stained, out*17.4+Z*75.4, Z*75.4, 9, .9)
    loft(concrete, [ring(0, 0, z, r, r, 48) for z, r in [(74, 17.4), (75.2, 17.4)]])
    beam(steel, (0, 0, 75), (0, 0, 87), .8, .8)
    beam(steel, (-3, 0, 83.5), (3, 0, 83.5), .7, .7)
    # The open bell frame beside the west door.
    for i in sides:
        for j in sides:
            beam(concrete, (-66+i*3, 34+j*3, -2), (-66+i*3, 34+j*3, 30), 1.1, 1.1)
    for z in (12, 21, 29.5):
        box(concrete, -66, 34, z, 7, 7, .8)
    for k in range(5):
        tube(steel, (-68+k, 34, 23+k*.5), (-68+k, 34, 25+k*.5), .55, .3, n=8)
    loft(paving, [ring(0, 0, z, 62, 62, 40) for z in (-4, .25)])
    for z in range(0, 75, 15):
        r = radius(z)+1
        drums.extend([0, 0, r, r, 0, z, z+15])
    solids.extend([-70, -62, 30, 38, 0, 30, -.6, .6, -3, 3, 75, 87])
    place("MetropolitanCathedral", 8, 45)


def aqueduct():
    """Arcos da Lapa: forty-two double arches that carry the yellow tram."""
    bays, length = 42, 298.0
    bay = length/bays
    def opening(x0, z0, crown, pier):
        a, b = x0+pier, x0+bay-pier
        c, r = (a+b)/2, (b-a)/2
        return [(a, z0)]+[(c-r*cos(pi*k/8), crown-r+r*sin(pi*k/8)) for k in range(9)]+[(b, z0)]
    for tier, (z0, crown, z1, pier, thick) in enumerate([(-7, 7.6, 9.2, 1.25, 3.1), (9.2, 15, 16.6, 1.05, 2.4)]):
        for k in range(bays):
            x = -length/2+k*bay
            path = [(x, z0), *opening(x, z0, crown, pier), (x+bay, z0), (x+bay, z1), (x, z1)]
            loft(white, [[(u, y, v) for u, v in path] for y in (-thick, thick)])
        box(white, 0, 0, z1, length, 2*thick+.8, .5)
    for y in (-2.5, 2.5):
        box(white, 0, y, 17.3, length, .35, 1.3)
        for k in range(43):
            box(white, -length/2+k*bay, y, 17.6, .7, .6, 2)
    for x in (-38, 61):
        box(tram, x, 0, 18.2, 8.6, 2.1, 1.1)
        box(tram, x, 0, 20.6, 8.8, 2.3, .35)
        for i in range(5):
            for y in (-.95, .95):
                box(dark, x-3.8+i*1.9, y, 19.5, .14, .14, 1.9)
    solids.extend([-149, 149, -3, 3, 7.4, 18.2])
    for k in range(bays+1):
        x = -length/2+k*bay
        solids.extend([x-1.3, x+1.3, -3, 3, -7, 7.4])
    place("ArcosDaLapa", 9, 104.4)


def contemporary():
    """Niemeyer's museum in Niterói: a saucer on one stem above the bay."""
    loft(paving, [ring(0, 0, z, r, r, 40) for z, r in [(-14, 27), (-.2, 31), (.3, 31)]])
    loft(water, [ring(0, 0, z, 13, 13, 32) for z in (.2, .5)])
    profile = [(.3, 4.6), (3.4, 4.7), (5.2, 6.6), (7.2, 12), (9.4, 18.6), (11, 22.6), (12.2, 24.4), (13, 25)]
    loft(white, [ring(0, 0, z, r, r, 56) for z, r in profile])
    loft(glass, [ring(0, 0, z, r, r, 56) for z, r in [(9.7, 19.5), (12.05, 24.55), (12.1, 23)]])
    loft(white, [ring(0, 0, z, r, r, 56) for z, r in [(13, 25), (14.6, 24.6), (15.8, 22.5), (16.4, 17), (16.7, 7)]])
    for k in range(28):
        a = tau*k/28
        beam(white, (19.4*cos(a), 19.4*sin(a), 9.6), (24.7*cos(a), 24.7*sin(a), 12.3), .28, .28)
    # The red ramp unwinds in two free loops from the square.
    path = []
    for k in range(37):
        t = k/36
        a = -.5+t*5.2
        r = 17+13*sin(pi*t)
        path.append((18+r*cos(a)*.8-18*t**3, 12+r*sin(a)*.9-10*t**3, .8+8.6*t))
    for a, b in zip(path, path[1:]):
        beam(red, a, b, 3.6, .5)
        beam(white, (a[0], a[1], a[2]-.5), (b[0], b[1], b[2]-.5), 2.6, .5)
    for k in range(12):
        a = tau*k/12
        box(lamp, 11.8*cos(a), 11.8*sin(a), .7, .5, .5, .3)
    drums.extend([0, 0, 5, 5, 0, 0, 8, 0, 0, 25, 25, 0, 9.4, 16.7, 0, 0, 30, 30, 0, -12, .3])
    place("NiteroiMuseum", 10, 0)


def wheel():
    """Rio Star, 88 m tall, by the port."""
    axle, r = 46.5, 41
    for s in sides:
        for i in sides:
            tube(white, (i*19, s*9, 0), (0, s*2.6, axle), 1.05, .75, n=10)
        beam(white, (-9.5, s*5.8, 23), (9.5, s*5.8, 23), .7, .7)
    tube(steel, (0, -3.6, axle), (0, 3.6, axle), 1.7, n=16)
    box(concrete, 0, 0, -.6, 52, 30, 2.4)
    box(white, 21, 4, 2.9, 20, 24, 4.6)
    box(glass, 21, -8.2, 2.7, 17, .3, 2.6)
    box(blue, 0, -13, 2.6, 24, 3, 4)
    drums.extend([0, 0, 3, 3, 0, 40, 52])
    solids.extend([-26, 32, -15, 16, -2, 5]) # The game adds the disc of the rim.
    place("RioStar", 11, 8)
    # A separate rim about its own axle, so the game can turn it.
    for s in sides:
        for radius, width in [(r, .62), (r-3.2, .34)]:
            rim = [(radius*cos(tau*k/72), s*1.5, radius*sin(tau*k/72)) for k in range(72)]
            for k in range(72):
                beam(white, rim[k-1], rim[k], width, width)
        for k in range(36):
            a = tau*k/36
            beam(steel, (1.5*cos(a), s*2.4, 1.5*sin(a)), (r*cos(a), s*1.5, r*sin(a)), .13, .13)
    for k in range(54):
        a = tau*k/54
        x, z = (r+1.7)*cos(a), (r+1.7)*sin(a)
        beam(white, (x, -1.7, z), (x, 1.7, z), .2, .2)
        loft(glass if k % 6 else blue, [ring(x, 0, z+h, q, q, 8) for h, q in [(-1.5, .8), (-.8, 1.35), (.6, 1.35), (1.4, .7)]])
        if k % 2:
            box(lamp, (r-1.4)*cos(a), 0, (r-1.4)*sin(a), .35, 3.2, .35)
    mesh("RioStarRim")


def nilton_santos():
    """The Olympic stadium of 2016, its roofs hung from four steel arches."""
    inner, outer = (97, 78), (150, 128)
    sweep([paving], (0, 0), outer, [(0, -4), (1.02, -4), (1.02, .3), (0, .3)], 72)
    sweep([track], (72, 48), (92, 72), [(0, .2), (0, .5), (1, .5), (1, .2)], 72)
    loft(turf, [ring(0, 0, z, 73, 49, 48) for z in (.2, .45)])
    pitch(52.5, 34, .55)
    sweep([blue, blue, pale, blue], inner, outer, [(0, .4), (0, 2.4), (.24, 6.4), (.48, 11), (.48, .4)], 96, 4)
    sweep([concrete], inner, outer, [(.5, 0), (.5, 14), (.94, 14), (.94, 0)], 72)
    # Upper decks and roofs along each side, open at the four corners.
    for start, stop in [(11, 37), (59, 85), (-5, 5), (43, 53)]:
        sweep([pale, blue, blue, blue], inner, outer, [(.42, 14), (.42, 15.4), (.7, 23), (.98, 31.5), (1.02, 31.5), (1.02, 14)], 96, 3, start, stop)
        sweep([white], inner, outer, [(.05, 38), (.05, 38.8), (.55, 41), (1.06, 37.6), (1.06, 36.6), (.55, 40)], 96, 1, start, stop)
    for s in sides:
        for y0, top, reach in [(s*84, 57, 118), (s*122, 50, 122)]:
            path = []
            for k in range(25):
                t = 2*k/24-1
                path.append((reach*t, y0*(1-.10*t*t), 7+top*(1-t*t)))
            for a, b in zip(path, path[1:]):
                tube(white, a, b, 1.35, n=8)
            for k in range(5, 20, 2):
                x, y, z = path[k]
                beam(steel, (x, y, z), (x*.97, s*98, 40.5), .28, .28)
        for y0, top, reach in [(s*104, 34, 62)]:
            path = [(y0, reach*(2*k/16-1), 9+(top+4)*(1-(2*k/16-1)**2)) for k in range(17)]
            for a, b in zip(path, path[1:]):
                tube(white, a, b, 1.1, n=8)
    for k in range(36):
        a = tau*k/36
        beam(concrete, (152*cos(a), 130*sin(a), 0), (149*cos(a), 127*sin(a), 30 if abs(sin(4*a)) < .96 else 14), 1.4, .9)
    drums.extend([0, 0, 150, 128, .66, 0, 7, 0, 0, 150, 128, .80, 7, 15, 0, 0, 150, 128, .94, 15, 30, 0, 0, 150, 128, 0, -4, .4])
    solids.extend([-95, 95, -128, -84, 37, 42, -95, 95, 84, 128, 37, 42])
    place("NiltonSantos", 12, -68, 6.1, -3.5)


maracana()
sambadrome()
tomorrow()
cathedral()
aqueduct()
contemporary()
wheel()
nilton_santos()
bpy.ops.export_scene.gltf(filepath="models/rio/wonders.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Wonders:", [(o.name, len(o.data.vertices)) for o in objects])

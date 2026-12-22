# Blender MCP payload: the stone monuments. See README for the shared mesh builders.
# Each mesh has its own frame, in metres, and a heading that turns its X axis
# from east towards south. Contact travels with it: `solids` are boxes (west,
# east, north, south, bottom, top) and `drums` are elliptical rings (east,
# south, half axes, open share of the radius, bottom, top).
stone = paint("Paris limestone", "b8aa8c")
pale = paint("Paris dressed stone", "c9bda2")
aged = paint("Paris weathered stone", "9f927a")
white = paint("Paris travertine", "cfcbbf")
shadow = paint("Paris recess", "51493d")
window = paint("Paris window", "2c3842", .35)
stained = paint("Paris stained glass", "31405e", .2)
zinc = paint("Paris zinc", "76828d", .2)
lead = paint("Paris lead roof", "69757c", .15)
slate = paint("Paris slate", "444b57", .1)
copper = paint("Paris green copper", "6f9d86", .1)
bronze = paint("Paris bronze", "4b5a4b", .3)
gilt = paint("Paris gilding", "e8ab35", .55)
glazing = paint("Paris skylight", "9fb6ba", .35)
steel = paint("Paris green steel", "8ea597", .2)
rouge = paint("Paris mill red", "a3231c")
steps_ = paint("Paris granite steps", "8f897d")
lamp = paint("Paris lamp", "ffd9a0", light=5)
beacon = paint("Paris red lamp", "ff3a26", light=6)
solids, drums = [], []


def place(name, site, heading, dx=0, dy=0):
    for i, p in enumerate(points):
        points[i] = (p[0]+dx, p[1]+dy, p[2])
    for shape in range(0, len(solids), 6):
        solids[shape:shape+4] = [solids[shape]+dx, solids[shape+1]+dx, solids[shape+2]+dy, solids[shape+3]+dy]
    for shape in range(0, len(drums), 7):
        drums[shape:shape+2] = [drums[shape]+dx, drums[shape+1]+dy]
    mesh(name, site=site, heading=heading, solids=[float(v) for v in solids], drums=[float(v) for v in drums])
    solids.clear()
    drums.clear()


def block(m, x0, x1, y0, y1, z0, z1, solid=False):
    loft(m, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])
    if solid:
        solids.extend([x0, x1, y0, y1, z0, z1])


def prism(m, plan, z0, z1):
    loft(m, [[(x, y, z) for x, y in plan] for z in (z0, z1)])


def hip(m, x0, x1, y0, y1, z, rise, dx, dy):
    loft(m, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
             [(x0+dx, y0+dy, z+rise), (x1-dx, y0+dy, z+rise), (x1-dx, y1-dy, z+rise), (x0+dx, y1-dy, z+rise)]])


def gable(m, x0, x1, y0, y1, z, rise, across=False):
    """A pitched roof whose ridge runs along X, or along Y when across."""
    if across:
        loft(m, [[(x0, y, z), (x1, y, z), ((x0+x1)/2, y, z+rise)] for y in (y0, y1)])
    else:
        loft(m, [[(x, y0, z), (x, y1, z), (x, (y0+y1)/2, z+rise)] for x in (x0, x1)])


def plate(m, p, q, outline, a=-.3, b=.3):
    """Extrude an outline drawn on the wall from p to q: metres along, height."""
    along = (Vector(q)-Vector(p)).normalized()
    out = Vector((-along.y, along.x))
    loft(m, [[(p[0]+along.x*s+out.x*d, p[1]+along.y*s+out.y*d, z) for s, z in outline] for d in (a, b)])


def arch(s, w, z0, z1, n=6):
    r = w/2
    return [(s-r, z0), (s+r, z0)]+[(s+r*cos(pi*k/n), z1-r+r*sin(pi*k/n)) for k in range(n+1)]


def lancet(s, w, z0, z1):
    r = w/2
    return [(s-r, z0), (s+r, z0), (s+r, z1-1.6*w), (s+.62*r, z1-.7*w), (s, z1), (s-.62*r, z1-.7*w), (s-r, z1-1.6*w)]


def bays(m, p, q, n, z0, z1, share=.45, form=None, b=.3):
    length = (Vector(q)-Vector(p)).length
    for i in range(n):
        s, w = (i+.5)*length/n, share*length/n
        plate(m, p, q, form(s, w, z0, z1) if form else [(s-w/2, z0), (s+w/2, z0), (s+w/2, z1), (s-w/2, z1)], -b, b)


def disc(m, p, q, s, z, r, a=-.3, b=.3, n=20):
    plate(m, p, q, [(s+r*cos(tau*k/n), z+r*sin(tau*k/n)) for k in range(n)], a, b)


def rose(p, q, s, z, r):
    along = (Vector(q)-Vector(p)).normalized()
    out = Vector((-along.y, along.x))
    disc(aged, p, q, s, z, r*1.12, -.5, .5, 24)
    disc(stained, p, q, s, z, r, -.7, .7, 24)
    for side in sides:
        hub = Vector((p[0]+along.x*s+out.x*.8*side, p[1]+along.y*s+out.y*.8*side, z))
        flat = Vector((along.x, along.y, 0))
        for k in range(12):
            beam(aged, hub, hub+flat*(r*cos(tau*k/12))+Z*(r*sin(tau*k/12)), .24, .2)
        rim = [hub+flat*(.5*r*cos(tau*k/16))+Z*(.5*r*sin(tau*k/16)) for k in range(16)]
        for k in range(16):
            beam(aged, rim[k-1], rim[k], .22, .2)


def columns(m, p, q, n, z0, z1, r, k=8):
    for i in range(n):
        t = i/(n-1) if n > 1 else .5
        x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
        tube(m, (x, y, z0+r*.6), (x, y, z1-r*1.6), r, r*.84, k)
        box(m, x, y, z0+r*.3, r*2.7, r*2.7, r*.6)
        loft(m, [[(x+i_*w, y+j*w, z) for i_ in sides for j in (-i_, i_)] for w, z in [(r*.9, z1-r*1.7), (r*1.4, z1)]])


def dome(m, x, y, z, r, rise, n=32, top=0., k=7, oval=1.):
    rings = []
    for i in range(k+1):
        a = (pi/2)*i/k*(1-top)
        rings.append(ring(x, y, z+rise*sin(a)/sin(pi/2*(1-top)), r*cos(a), r*cos(a)*oval, n))
    if not top:
        rings[-1] = ring(x, y, z+rise, .1, .1, n)
    loft(m, rings)


def ribs(m, x, y, z, r, rise, n, w=.5, top=0., k=7):
    for j in range(n):
        c, s = cos(tau*j/n), sin(tau*j/n)
        path = []
        for i in range(k+1):
            a = (pi/2)*i/k*(1-top)
            path.append(Vector((x+r*cos(a)*c, y+r*cos(a)*s, z+rise*sin(a)/sin(pi/2*(1-top)))))
        for a, b in zip(path, path[1:]):
            beam(m, a, b, w, w)


def rotunda(m, x, y, n, radius, z0, z1, r, k=8):
    for i in range(n):
        a = tau*(i+.5)/n
        px, py = x+radius*cos(a), y+radius*sin(a)
        tube(m, (px, py, z0), (px, py, z1-r*1.4), r, r*.85, k)
        box(m, px, py, z1-r*.7, r*2.5, r*2.5, r*1.4)


def around(m, x, y, n, radius, z0, z1, share=.4, form=None, turn=.5):
    """Openings on a drum."""
    for i in range(n):
        a = tau*(i+turn)/n
        w = tau*radius/n
        c, s = cos(a), sin(a)
        p = (x+radius*c+s*w/2, y+radius*s-c*w/2)
        q = (x+radius*c-s*w/2, y+radius*s+c*w/2)
        plate(m, p, q, (form or arch)(w/2, w*share, z0, z1), -.35, .35)


def balustrade(m, x0, x1, y0, y1, z, h=1.3):
    for y in (y0, y1):
        block(m, x0, x1, y-.25, y+.25, z, z+h)
    for x in (x0, x1):
        block(m, x-.25, x+.25, y0, y1, z, z+h)


def statue(m, x, y, z, h):
    loft(m, [ring(x, y, z+h*t, h*w, h*w*.8, 7) for t, w in [(0, .2), (.35, .15), (.62, .2), (.8, .12), (.86, .06), (.93, .09), (1, .03)]])


def pantheon():
    block(steps_, -61, 52, -19, 19, -3, 1.6)
    for i in range(6):
        block(steps_, -64+i*1.2, -40, -18, 18, -3, .5+i*.42)
    for x0, x1, y0, y1 in [(-39, 50, -16, 16), (-17, 17, -42, 42)]:
        block(stone, x0, x1, y0, y1, -3, 23, True)
        block(pale, x0-.6, x1+.6, y0-.6, y1+.6, 18.6, 19.5)
        block(pale, x0-1, x1+1, y0-1, y1+1, 21.6, 23.4)
        block(aged, x0-.3, x1+.3, y0-.3, y1+.3, 1.5, 3)
        balustrade(pale, x0-.4, x1+.4, y0-.4, y1+.4, 23.4)
    gable(zinc, -36, 48, -13, 13, 23.4, 5)
    gable(zinc, -14, 14, -39, 39, 23.4, 5, True)
    # Garlands run along the walls bricked up in the Revolution.
    for y in (-16, 16):
        for x0, x1 in ((-38, -18), (18, 49)):
            bays(aged, (x0, y), (x1, y), 5, 16.2, 17.8, .7)
            bays(aged, (x0, y), (x1, y), 5, 4.5, 15.2, .55, arch, .18)
    for x in (-17, 17):
        for y0, y1 in ((-41, -17), (17, 41)):
            bays(aged, (x, y0), (x, y1), 4, 16.2, 17.8, .7)
    # Twenty-two Corinthian columns carry the temple front.
    for x, n in ((-57.4, 6), (-51.5, 6), (-45.5, 4)):
        columns(pale, (x, -15.4), (x, 15.4), n, 2.4, 20.6, 1.0, 10)
    block(pale, -59.4, -38, -17.6, 17.6, 20.6, 23.6)
    gable(zinc, -59, -38, -18, 18, 23.6, 7)
    plate(pale, (-59.2, -18.4), (-59.2, 18.4), [(0, 23.6), (36.8, 23.6), (18.4, 31.2)], -.5, .7)
    plate(aged, (-59.2, -14.6), (-59.2, 14.6), [(0, 24.4), (29.2, 24.4), (14.6, 30)], -.9, .8)
    for i in range(-5, 6):
        statue(pale, -60.3, i*2.2, 24.4, 4.8-abs(i)*.72)
    solids.extend([-60, -38, -18, 18, 20, 31])
    # Drum, peristyle and the triple dome.
    block(stone, -15, 15, -15, 15, 23, 30.5)
    tube(stone, (0, 0, 30), (0, 0, 52), 11.6, n=40)
    around(window, 0, 0, 16, 11.6, 34, 44, .45)
    tube(pale, (0, 0, 30.5), (0, 0, 32.6), 16.4, n=40)
    rotunda(pale, 0, 0, 32, 14.9, 32.6, 45.4, .62)
    tube(pale, (0, 0, 45.4), (0, 0, 47.6), 16, n=40)
    tube(pale, (0, 0, 47.6), (0, 0, 48.8), 15.7, n=40)
    tube(stone, (0, 0, 48.8), (0, 0, 55), 12.2, n=40)
    around(window, 0, 0, 16, 12.2, 49.6, 53.8, .4)
    tube(pale, (0, 0, 55), (0, 0, 56.2), 12.9, n=40)
    dome(lead, 0, 0, 56.2, 12.1, 12.6, 40, .16)
    ribs(zinc, 0, 0, 56.2, 12.2, 12.6, 16, .55, .16)
    tube(pale, (0, 0, 68.4), (0, 0, 69.6), 3.9, n=16)
    rotunda(pale, 0, 0, 8, 2.8, 69.6, 74.6, .32, 6)
    tube(shadow, (0, 0, 69.6), (0, 0, 74.6), 2, n=12)
    dome(lead, 0, 0, 74.6, 3.4, 3.4, 16)
    tube(gilt, (0, 0, 78), (0, 0, 83), .22)
    box(gilt, 0, 0, 81.3, .4, 2.2, .4)
    for k in range(12):
        box(lamp, 16.1*cos(tau*k/12), 16.1*sin(tau*k/12), 32.9, .7, .7, .4)
    drums.extend([0, 0, 16.4, 16.4, 0, 23, 49, 0, 0, 12.5, 12.5, 0, 49, 66, 0, 0, 4, 4, 0, 66, 83])
    place("Pantheon", 7, 18)


def madeleine():
    block(steps_, -66, 66, -23.5, 23.5, -3, 2)
    block(stone, -63.5, 60, -21.8, 21.8, 2, 5)
    for i in range(8):
        block(steps_, 58, 71-i*1.3, -20, 20, -3, .5+i*.62)
    block(stone, -50, 48, -14, 14, 5, 23, True)
    for y in (-14, 14):
        bays(aged, (-48, y), (46, y), 15, 8, 18, .4, arch, .25)
        for k in range(15):
            statue(pale, -44.9+k*6.27, y*1.04, 9, 4.6)
    for y in (-20.3, 20.3):
        columns(pale, (-61.6, y), (61.6, y), 19, 5, 22, .98, 9)
    for x in (-61.6, 61.6):
        columns(pale, (x, -14.5), (x, 14.5), 6, 5, 22, .98, 9)
        columns(pale, (x*.89, -14.5), (x*.89, 14.5), 6, 5, 22, .98, 9)
    plate(shadow, (48, -4), (48, 4), [(0, 5), (8, 5), (8, 16), (0, 16)], -.2, .4)
    block(aged, -62.8, 62.8, -21.5, 21.5, 22, 24.4)
    block(pale, -64, 64, -22.6, 22.6, 24.4, 25.8)
    gable(zinc, -63, 63, -22, 22, 25.8, 6.6)
    for x in (-63.4, 63.4):
        plate(pale, (x, -23), (x, 23), [(0, 25.8), (46, 25.8), (23, 33.4)], -.7, .7)
        plate(aged, (x, -18), (x, 18), [(0, 26.6), (36, 26.6), (18, 32.2)], -.9, .9)
        for i in range(-6, 7):
            statue(pale, x*1.013, i*2.4, 26.6, 5-abs(i)*.66)
    for y in (-20, 20):
        for k in range(9):
            box(lamp, -52+k*13, y*.87, 5.3, .6, .6, .4)
    solids.extend([-64, 64, -22.5, 22.5, 22, 29, -64, 64, -8, 8, 29, 33, -64, 64, -22.5, 22.5, -3, 5])
    place("Madeleine", 9, 116)


def garnier():
    block(steps_, 40, 80, -32, 32, -3, 1.4)
    # Front: arcade, loggia of paired columns, attic with gilded masks.
    block(stone, 46, 70, -34, 34, -3, 27, True)
    plate(stone, (70, -34), (70, 34), [(0, 0), (68, 0), (68, 11), (0, 11)], -.5, 1.4)
    for y in (-28, 28):
        block(pale, 66, 73.2, y-7, y+7, -3, 28.4, True)
    bays(shadow, (71.4, -20), (71.4, 20), 7, .8, 9, .56, arch, .3)
    for k in range(8):
        for d in (-.95, .95):
            y = -20.4+k*5.83+d
            tube(white, (71.4, y, 12.4), (71.4, y, 20.6), .52, .46, 8)
    bays(window, (70, -20), (70, 20), 7, 12.8, 19.6, .55, None, .3)
    block(pale, 69, 72.6, -21.4, 21.4, 11, 12.2)
    block(pale, 69, 73, -21.6, 21.6, 20.6, 22.8)
    block(aged, 69.4, 72, -21.4, 21.4, 22.8, 26.8)
    for k in range(7):
        disc(gilt, (72, -17.5+k*5.83-1), (72, -17.5+k*5.83+1), 1, 24.8, 1.0, -.2, .3, 10)
    for y in (-28, 28):
        plate(window, (73.2, y-2.2), (73.2, y+2.2), arch(2.2, 4.4, 1, 9.5), -.3, .3)
        plate(window, (73.2, y-2), (73.2, y+2), [(0, 13), (4, 13), (4, 19.6), (0, 19.6)], -.3, .3)
        for d in (-4.6, 4.6):
            tube(white, (74, y+d, 12), (74, y+d, 20.6), .6, .52, 8)
        block(pale, 65.6, 74.4, y-7.4, y+7.4, 20.6, 22.8)
        plate(pale, (73.4, y-7), (73.4, y+7), [(0, 26.6)]+[(7+7*cos(pi-pi*k/8), 26.6+3.2*sin(pi*k/8)) for k in range(9)], -1, .8)
        # Harmony and Poetry in gilded bronze.
        for d in (-1.8, 0, 1.8):
            statue(gilt, 70, y+d, 30, 5.4 if d else 7.4)
        for d in sides:
            beam(gilt, (70, y, 34), (70, y+d*3.6, 37.4), .5, 1.4)
    block(pale, 45.4, 71.6, -34.6, 34.6, 27, 28.2)
    # Foyers and stairs, then the green lantern dome of the auditorium.
    block(stone, 4, 47, -31, 31, -3, 25, True)
    for y in (-31, 31):
        bays(window, (6, y), (46, y), 8, 1.4, 9, .42, arch)
        bays(window, (6, y), (46, y), 8, 12.4, 20, .36)
        block(pale, 4, 47, y-.8, y+.8, 21.4, 22.8)
    hip(zinc, 46, 71, -33, 33, 28.2, 4, 7, 9)
    block(stone, 6, 43, -21, 21, 25, 32)
    bays(window, (6, -21), (43, -21), 7, 26.4, 30.6, .4, arch)
    bays(window, (6, 21), (43, 21), 7, 26.4, 30.6, .4, arch)
    tube(pale, (25, 0, 32), (25, 0, 36.4), 18.4, n=40)
    around(shadow, 25, 0, 20, 18.4, 33, 35.6, .5, None)
    tube(copper, (25, 0, 36.4), (25, 0, 37.4), 19, n=40)
    dome(copper, 25, 0, 37.4, 18, 9.6, 40, .18, 6)
    ribs(gilt, 25, 0, 37.5, 18.05, 9.6, 20, .3, .18, 6)
    tube(copper, (25, 0, 46.6), (25, 0, 49), 4.6, 4.2, 16)
    around(gilt, 25, 0, 10, 4.5, 47, 48.4, .5, None)
    dome(copper, 25, 0, 49, 4.6, 2.6, 16)
    tube(gilt, (25, 0, 51.4), (25, 0, 53.6), .6, .1)
    # The stage house rises behind; Apollo lifts his lyre at 73 m.
    block(stone, -34, 6, -26, 26, -3, 45, True)
    block(pale, -34.6, 6.6, -26.6, 26.6, 43.6, 45.2)
    gable(copper, -34, 6, -26.4, 26.4, 45.2, 13)
    for x, d in ((-34.2, -1), (6.2, 1)):
        plate(stone, (x, -27), (x, 27), [(0, 45.2), (54, 45.2), (27, 60)], -.7, .7)
        plate(aged, (x, -13), (x, 13), arch(13, 20, 46.6, 55.6, 10), -.9, .9)
    statue(gilt, 6.4, 0, 60, 8)
    beam(gilt, (6.4, 0, 65), (6.4, 0, 70.6), .5, 1.3)
    for y in (-26, 26):
        statue(bronze, 5, y, 45.2, 7)
        bays(aged, (-32, y), (4, y), 6, 28, 41, .55, arch)
    # Administration, side pavilions with rotundas.
    block(stone, -74, -34, -30, 30, -3, 24, True)
    hip(slate, -74.6, -33, -30.6, 30.6, 24, 6, 6, 6)
    for y in (-30, 30):
        for z0, z1 in ((1, 6), (8, 14), (16, 21.6)):
            bays(window, (-72, y), (-36, y), 9, z0, z1, .4)
    for z0, z1 in ((1, 6), (8, 14), (16, 21.6)):
        bays(window, (-74, -28), (-74, 28), 13, z0, z1, .4)
    for y in (-1, 1):
        block(stone, 8, 34, min(y*30, y*45), max(y*30, y*45), -3, 19, True)
        tube(stone, (21, y*43, -3), (21, y*43, 20), 9, n=24)
        around(window, 21, y*43, 12, 9, 2, 10, .4)
        around(window, 21, y*43, 12, 9, 12, 17.4, .36, None)
        tube(pale, (21, y*43, 20), (21, y*43, 21.4), 9.8, n=24)
        dome(copper, 21, y*43, 21.4, 8.8, 6.4, 24)
        ribs(gilt, 21, y*43, 21.4, 8.85, 6.4, 12, .2)
        hip(zinc, 8, 34, min(y*30, y*42), max(y*30, y*42), 19, 3, 3, 3)
        drums.extend([21, y*43, 9.5, 9.5, 0, 0, 26])
    for k in range(12):
        box(lamp, 75.4, -30+k*5.45, 2.6, .5, .5, .7)
    for y in (-20, 0, 20):
        box(lamp, 72.9, y, 12.6, .4, 5, .3)
    solids.extend([-34, 6, -13, 13, 45, 58])
    drums.extend([25, 0, 19, 19, 0, 32, 42, 25, 0, 12, 12, 0, 42, 48])
    place("Garnier", 10, 74)


def barrel(y0, y1, cx, half, spring, rise, bays_, k=14, across=False):
    """Iron and glass vault. Its ridge runs along Y, or along X when across."""
    def at(u, v, z):
        return (v, u, z) if across else (u, v, z)
    arc = [(cx+half*cos(pi*i/k), spring+rise*sin(pi*i/k)) for i in range(k+1)]
    loft(glazing, [[at(u, v, z) for u, z in arc] for v in (y0, y1)])
    for j in range(bays_+1):
        v = y0+(y1-y0)*j/bays_
        for a, b in zip(arc, arc[1:]):
            beam(steel, at(a[0], v, a[1]+.1), at(b[0], v, b[1]+.1), .55, .7)
    for i in range(1, k):
        u, z = arc[i]
        beam(steel, at(u, y0, z+.1), at(u, y1, z+.1), .3, .4)


def grand_palais():
    # The 200 m nave lies along avenue Winston-Churchill; a second one
    # crosses it towards the Palais d'Antin.
    block(stone, 14, 66, -104, 104, -3, 18, True)
    block(pale, 13.4, 66.8, -104.6, 104.6, 16.4, 18.4)
    balustrade(pale, 13.6, 66.6, -104.4, 104.4, 18.4, 1.6)
    columns(pale, (69.4, -88), (69.4, -15), 17, 3, 14.6, .72)
    columns(pale, (69.4, 15), (69.4, 88), 17, 3, 14.6, .72)
    block(pale, 66, 70.8, -90, 90, 14.6, 18.4)
    block(steps_, 66, 72, -92, 92, -3, 3)
    for y0, y1 in ((-88, -15), (15, 88)):
        bays(window, (66, y0), (66, y1), 16, 4, 11.6, .5, arch)
        bays(gilt, (66.4, y0), (66.4, y1), 16, 12.4, 13.6, .8, None, .4)
    # Central porch and the corner quadrigas in green bronze.
    block(pale, 62, 73, -15, 15, -3, 23, True)
    bays(shadow, (73, -12), (73, 12), 3, 2, 16, .62, arch, .4)
    for y in (-13.6, -4.6, 4.6, 13.6):
        columns(pale, (74.2, y), (74.2, y), 1, 2, 19, .95, 10)
    block(pale, 61.4, 75.4, -15.6, 15.6, 19, 21.4)
    for y in (-104, 104):
        s = 1 if y > 0 else -1
        block(pale, 54, 71, min(y, y-s*14), max(y, y-s*14), -3, 24, True)
        plate(window, (71, y-s*7-3), (71, y-s*7+3), arch(3, 6, 3, 15), -.3, .4)
        plate(window, (60, y), (66, y), arch(3, 6, 3, 15), -.4, .4)
        for d in (-2.4, -.8, .8, 2.4):
            loft(bronze, [ring(66+1.6, y-s*7+d, 24+z, a, .55, 8) for z, a in [(0, .4), (1.6, .5), (2.4, 1.5), (3.6, 1.3), (4.6, .3)]])
            beam(bronze, (68.4, y-s*7+d, 26.8), (70, y-s*7+d, 29.2), .5, .7)
        statue(bronze, 64.4, y-s*7, 25, 6)
        beam(bronze, (64.6, y-s*7, 28), (68, y-s*7-1.6*s, 32), .4, .5)
    for y in (-92, 92):
        bays(window, (16, y*1.13), (54, y*1.13), 7, 3, 13, .45, arch)
    bays(window, (14, -100), (14, -24), 14, 3, 13, .4, arch)
    bays(window, (14, 24), (14, 100), 14, 3, 13, .4, arch)
    barrel(-99, 99, 40, 21, 19, 15.5, 33)
    for y in (-99, 99):
        arc = [(21+21*cos(pi*i/14), 19+15.5*sin(pi*i/14)) for i in range(15)]
        plate(steel, (19, y), (61, y), [(0, 18.4), (42, 18.4)]+arc, -.3, .3)
    barrel(-38, 40, 0, 20, 19, 15.5, 13, across=True)
    # Dome over the crossing, 45 m under the lantern and its flag.
    loft(glazing, [ring(40, 0, z, r, r, 32) for z, r in [(25, 24), (32, 23), (38, 19.6), (42.6, 13.4), (45, 5.4)]])
    for j in range(24):
        c, s = cos(tau*j/24), sin(tau*j/24)
        path = [(25, 24.1), (32, 23.1), (38, 19.7), (42.6, 13.5), (45, 5.5)]
        for (z0, r0), (z1, r1) in zip(path, path[1:]):
            beam(steel, (40+r0*c, r0*s, z0), (40+r1*c, r1*s, z1), .5, .7)
    for z, r in [(25, 24.2), (32, 23.2), (38, 19.8), (42.6, 13.6), (45, 5.6)]:
        tube(steel, (40, 0, z-.3), (40, 0, z+.4), r, n=32)
    tube(steel, (40, 0, 45), (40, 0, 49), 4.4, 3.8, 16)
    around(glazing, 40, 0, 12, 4.2, 45.8, 48.4, .6, None)
    dome(steel, 40, 0, 49, 4, 2.6, 16)
    tube(steel, (40, 0, 51), (40, 0, 63), .22, .12)
    for i, m in enumerate((paint("Paris flag blue", "24418e"), white, rouge)):
        block(m, 40.2+i*2, 42.2+i*2, -.06, .06, 58.6, 62.6)
    # Palais de la Découverte and the galleries along the Seine side.
    block(stone, -88, -36, -56, 56, -3, 19, True)
    block(pale, -88.6, -35.4, -56.6, 56.6, 17.4, 19.4)
    hip(zinc, -86, -38, -54, 54, 19.4, 4, 9, 9)
    block(stone, -36, 14, -24, 24, -3, 19, True)
    for y in (-56, 56):
        bays(window, (-86, y), (-38, y), 9, 3, 13, .45, arch)
    bays(window, (-88, -54), (-88, -15), 7, 3, 13, .45, arch)
    bays(window, (-88, 15), (-88, 54), 7, 3, 13, .45, arch)
    columns(pale, (-91, -11), (-91, 11), 5, 2, 16, .9, 9)
    block(pale, -92.4, -87, -13, 13, 16, 19.4)
    block(steps_, -94, -87, -14, 14, -3, 2)
    tube(pale, (-62, 0, 19), (-62, 0, 25), 14, n=28)
    around(window, -62, 0, 14, 14, 20, 24, .5, None)
    dome(zinc, -62, 0, 25, 14.4, 8.4, 28)
    ribs(steel, -62, 0, 25, 14.5, 8.4, 14, .4)
    for k in range(14):
        box(lamp, 70.6, -86+k*13.2, 3.3, .5, .5, .5)
        if k % 2:
            box(lamp, 40, -90+k*13, 20.5, 5, 5, .3)
    solids.extend([19, 61, -100, 100, 18, 27, 27, 53, -100, 100, 27, 33.5, -38, 20, -20, 20, 18, 27, -38, 20, -13, 13, 27, 33.5])
    drums.extend([40, 0, 24, 24, 0, 25, 38, 40, 0, 15, 15, 0, 38, 46, -62, 0, 14.5, 14.5, 0, 19, 33])
    place("GrandPalais", 12, 4)


def petit_palais():
    block(steps_, -36, 30, -62, 62, -3, 1.2)
    # Trapezoid round a semicircular garden.
    for y0, y1 in ((-61, -20), (20, 61)):
        block(stone, -30, -14, y0, y1, -3, 14, True)
        hip(zinc, -29, -15, y0+1, y1-1, 15, 4, 5, 6)
    for s in sides:
        plan = [(-30, s*61), (-14, s*61), (27, s*42), (22, s*30), (-14, s*46)]
        prism(stone, plan, -3, 14)
        prism(pale, [(x*1.012, y*1.012) for x, y in plan], 12.8, 14.6)
        solids.extend([-14, 24, min(s*32, s*52), max(s*32, s*52), -3, 14])
        block(pale, -34, -14, min(s*46, s*62), max(s*46, s*62), -3, 17, True)
        hip(zinc, -34.4, -13.6, min(s*45.6, s*62.4), max(s*45.6, s*62.4), 17, 6.4, 7, 6)
        plate(window, (-34, s*54-3.4), (-34, s*54+3.4), arch(3.4, 6.8, 2, 13), -.4, .4)
        columns(pale, (-32.6, s*21), (-32.6, s*44), 6, 3, 12.4, .72)
        block(pale, -34, -30, min(s*19, s*46), max(s*19, s*46), 12.4, 14.8)
        bays(window, (-30, min(s*20, s*45)), (-30, max(s*20, s*45)), 5, 3.4, 11, .5)
    prism(stone, [(27, 42), (27, -42), (22, -30), (30, -14), (32, 0), (30, 14), (22, 30)], -3, 13)
    solids.extend([22, 32, -42, 42, -3, 13])
    for k in range(20):
        a = -pi/2+pi*(k+.5)/20
        px, py = -8+24*cos(a), 24*sin(a)
        tube(white, (px, py, .5), (px, py, 7), .4, .34, 7)
    lofted = [[(-8+r*cos(-pi/2+pi*k/16), r*sin(-pi/2+pi*k/16), z) for k in range(17)] for r, z in [(25, 7), (25, 8.4)]]
    loft(pale, lofted)
    block(turf_, -13, 12, -17, 17, .2, 1.4)
    # Porch: a great arch under the drum and slate dome.
    block(pale, -37, -12, -14, 14, -3, 21, True)
    plate(gilt, (-37, -6.4), (-37, 6.4), arch(6.4, 12.6, 2, 15.4, 10), -.4, .5)
    plate(shadow, (-37, -5.4), (-37, 5.4), arch(5.4, 10.6, 2, 14.2, 10), -.6, .7)
    for d in (-11, -8.4, 8.4, 11):
        columns(pale, (-38.4, d), (-38.4, d), 1, 2, 16.4, .8)
    block(pale, -39.6, -12, -14.6, 14.6, 16.4, 18.4)
    for i in range(6):
        block(steps_, -46+i*1.4, -36, -8-(5-i)*.8, 8+(5-i)*.8, -3, .3+i*.34)
    tube(pale, (-24, 0, 21), (-24, 0, 25), 10.8, n=24)
    around(window, -24, 0, 12, 10.8, 21.8, 24.4, .4, None)
    dome(slate, -24, 0, 25, 10.6, 11.5, 24, .14)
    ribs(gilt, -24, 0, 25, 10.7, 11.5, 12, .28, .14)
    tube(gilt, (-24, 0, 36), (-24, 0, 39.6), 1.9, 1.5, 10)
    dome(slate, -24, 0, 39.6, 2, 1.8, 10)
    tube(gilt, (-24, 0, 41), (-24, 0, 44), .2, .06)
    for k in range(8):
        box(lamp, -35.2, -44+k*12.6, 3.3, .5, .5, .5)
    drums.extend([-24, 0, 11, 11, 0, 21, 33])
    place("PetitPalais", 13, 5)


def orsay():
    # The station: glazed nave, river front with seven bays, two great clocks.
    block(stone, -68, 88, -36, 34, -3, 19, True)
    block(pale, -68.6, 88.6, -36.8, 34.8, 17.6, 19.6)
    n = 7
    bays(pale, (-56, -36), (76, -36), n, 1, 17, .86, arch, .5)
    bays(window, (-56, -36), (76, -36), n, 2, 16, .70, arch, .8)
    for k in range(n):
        x = -56+(k+.5)*132/n
        for d in (-3.4, 0, 3.4):
            beam(pale, (x+d, -37, 2), (x+d, -37, 13.6), .4, .3)
        beam(pale, (x-6.4, -37, 9.4), (x+6.4, -37, 9.4), .4, .4)
    for x in (-62, 82):
        block(pale, x-8, x+8, -38.6, -20, -3, 27, True)
        hip(slate, x-8.6, x+8.6, -39.2, -19.4, 27, 9, 4.4, 5)
        plate(pale, (x-4, -38.6), (x+4, -38.6), [(-2, 27), (10, 27), (8, 33), (0, 33)], -.6, .6)
        plate(window, (x-3, -38.6), (x+3, -38.6), arch(3, 6, 2, 13), -.4, .4)
        for r, m, d in ((4.1, gilt, .5), (3.6, white, .7)):
            disc(m, (x-4, -38.6), (x+4, -38.6), 4, 22, r, -d, d, 24)
        for a, l in ((.6, 2.2), (2.4, 3)):
            beam(shadow, (x, -39.5, 22), (x+l*cos(a), -39.5, 22+l*sin(a)), .3, .2)
    for x in (-37, 10, 57):
        block(aged, x-3, x+3, -37, -31, 19.6, 21)
        statue(pale, x, -34, 21, 5.6)
    # Curved zinc and glass roof with a glazed lantern along the ridge.
    k = 14
    arc = [(-28+54*(1-cos(pi*i/k))/2, 19.6+12.4*sin(pi*i/k)) for i in range(k+1)]
    loft(zinc, [[(x, y, z) for y, z in arc] for x in (-54, 74)])
    for j in range(17):
        x = -52+j*7.8
        for a, b in zip(arc[3:-3], arc[4:-3]):
            beam(glazing if j % 2 else steel, (x, a[0], a[1]+.12), (x, b[0], b[1]+.12), 4.4 if j % 2 else .7, .4)
    block(glazing, -50, 70, -4.6, 2.6, 31.4, 33.4)
    gable(zinc, -51, 71, -5.4, 3.4, 33.4, 1.6)
    for x in (-54, 74):
        plate(window, (x, -28), (x, 26), [(y+28, z) for y, z in arc]+[(54, 19), (0, 19)], -.3, .3)
    # Hotel wing at the west end.
    block(stone, -96, -68, -20, 38, -3, 24, True)
    hip(slate, -96.6, -67.4, -20.6, 38.6, 24, 8, 4.4, 4.4)
    for z0, z1 in ((1, 6), (8, 12.4), (14.4, 18), (20, 23)):
        bays(window, (-96, -18), (-96, 36), 11, z0, z1, .4)
        bays(window, (-94, 38), (-70, 38), 5, z0, z1, .4)
    for z0, z1 in ((1.5, 8), (10, 15.6)):
        bays(window, (-66, 34), (86, 34), 25, z0, z1, .45, arch)
    for k in range(9):
        box(lamp, -54+k*16, -37.4, 1.4, 1.2, .5, .4)
    solids.extend([-54, 74, -22, 20, 19, 30, -54, 74, -10, 8, 30, 34])
    place("Orsay", 14, 25)


def invalides():
    """The gilded dome church, with the soldiers' nave behind it."""
    block(steps_, -31, 31, -30, 36, -3, 1.4)
    block(stone, -28, 28, -28, 28, -3, 28, True)
    for z in (13.6, 26.6):
        block(pale, -28.8, 28.8, -28.8, 28.8, z, z+1.8)
    balustrade(pale, -28.4, 28.4, -28.4, 28.4, 28.4, 1.6)
    for x in (-28, 28):
        for z0, z1 in ((3, 11), (17, 24.6)):
            bays(window, (x, -24), (x, 24), 5, z0, z1, .34, arch)
    for x0, x1 in ((-26, -11), (11, 26)):
        for z0, z1 in ((3, 11), (17, 24.6)):
            bays(window, (x0, 28), (x1, 28), 2, z0, z1, .3, arch)
    # Two orders of columns under a pediment face the avenue de Breteuil.
    block(pale, -10.6, 10.6, 26, 31, -3, 28.4, True)
    for z0, z1, r in ((1.6, 13.4, .78), (15.4, 26.4, .66)):
        columns(pale, (-9.4, 32.2), (9.4, 32.2), 6, z0, z1, r, 9)
        columns(pale, (-17, 29.4), (17, 29.4), 4, z0, z1, r, 9)
    block(pale, -11.4, 11.4, 28, 33.6, 13.4, 15.4)
    block(pale, -11.4, 11.4, 28, 33.6, 26.4, 28.4)
    plate(pale, (-11.8, 33), (11.8, 33), [(0, 28.4), (23.6, 28.4), (11.8, 34)], -4, .7)
    plate(aged, (-9, 33.6), (9, 33.6), [(0, 29), (18, 29), (9, 33.2)], -.2, .4)
    plate(shadow, (-2.4, 31), (2.4, 31), arch(2.4, 4.8, 1.6, 10.6), -.2, .4)
    # Drum with buttresses and coupled columns, attic, ribbed gilded dome.
    tube(stone, (0, 0, 28), (0, 0, 36), 17.4, n=40)
    tube(pale, (0, 0, 36), (0, 0, 37.2), 18, n=40)
    tube(stone, (0, 0, 37), (0, 0, 50), 14.4, n=40)
    around(window, 0, 0, 12, 14.4, 38.6, 47.6, .42)
    for k in range(12):
        for d in (-.09, .09):
            a = tau*k/12+d
            tube(pale, (16.4*cos(a), 16.4*sin(a), 37.2), (16.4*cos(a), 16.4*sin(a), 48.4), .62, .54, 8)
    tube(pale, (0, 0, 48.4), (0, 0, 50.4), 17.6, n=40)
    tube(stone, (0, 0, 50.4), (0, 0, 57.4), 14, n=40)
    around(window, 0, 0, 12, 14, 51.6, 56.2, .34)
    for k in range(12):
        a = tau*k/12
        beam(pale, (17*cos(a), 17*sin(a), 50.4), (14*cos(a), 14*sin(a), 57), 1.4, 1.4)
        statue(pale, 16.8*cos(a), 16.8*sin(a), 50.6, 3.2)
    tube(pale, (0, 0, 57.4), (0, 0, 58.8), 14.9, n=40)
    dome(lead, 0, 0, 58.8, 13.9, 23, 48, .17, 9)
    ribs(gilt, 0, 0, 58.8, 14, 23, 12, 1.5, .17, 9)
    # Gilded trophies fill the panels between the ribs.
    for k in range(12):
        a = tau*(k+.5)/12
        c, s = cos(a), sin(a)
        for i, t in enumerate((.16, .3, .44, .58, .71)):
            e = t*pi/2
            r, z = 14.2*cos(e), 58.8+23*sin(e)/sin(pi/2*.83)
            w = r*.36
            loft(gilt, [[Vector((c*(r+d), s*(r+d), z))+Vector((-s, c, 0))*(w*cos(tau*j/6))+Vector((-c*sin(e), -s*sin(e), cos(e)))*(1.5*sin(tau*j/6)) for j in range(6)] for d in (-.6, .45)])
    tube(gilt, (0, 0, 81), (0, 0, 82.6), 4.4, 4, 16)
    rotunda(gilt, 0, 0, 8, 2.9, 82.6, 90, .42, 6)
    tube(shadow, (0, 0, 82.6), (0, 0, 90), 1.9, n=10)
    tube(gilt, (0, 0, 90), (0, 0, 91.4), 3.5, 3.1, 14)
    tube(gilt, (0, 0, 91.4), (0, 0, 103), 1.9, .3, 8)
    dome(gilt, 0, 0, 102.6, .8, .8, 8)
    tube(gilt, (0, 0, 103), (0, 0, 107), .16)
    box(gilt, 0, 0, 105.6, 1.7, .3, .3)
    # Saint-Louis-des-Invalides and the flags' nave.
    x = 4.5
    block(stone, x-15, x+15, -104, -28, -3, 14, True)
    block(stone, x-8, x+8, -104, -28, 14, 22, True)
    gable(slate, x-8.6, x+8.6, -104, -28, 22, 7.4, True)
    for s in sides:
        gx = x+s*15
        loft(slate, [[(gx, y, 14), (x+s*8, y, 14), (x+s*8, y, 18)] for y in (-104, -28)])
        bays(window, (gx, -102), (gx, -30), 11, 3, 11.4, .34, arch)
        bays(window, (x+s*8, -102), (x+s*8, -30), 11, 18.4, 21.4, .3, arch)
    for k in range(12):
        a = tau*k/12
        box(lamp, 17.4*cos(a), 17.4*sin(a), 37.5, .8, .8, .4)
        box(lamp, 14.6*cos(a+.26), 14.6*sin(a+.26), 59, .8, .8, .4)
    drums.extend([0, 0, 18, 18, 0, 28, 50, 0, 0, 15, 15, 0, 50, 71, 0, 0, 9, 9, 0, 71, 81, 0, 0, 3.6, 3.6, 0, 81, 92, 0, 0, 1.2, 1.2, 0, 92, 107])
    solids.extend([x-4, x+4, -104, -28, 22, 28])
    place("InvalidesDome", 16, 4)


def july():
    tube(steps_, (0, 0, -3), (0, 0, 1), 11.4, n=32)
    tube(white, (0, 0, 1), (0, 0, 4), 8.4, n=32)
    around(shadow, 0, 0, 16, 8.4, 1.4, 3.4, .4, None)
    block(white, -3.6, 3.6, -3.6, 3.6, 4, 9.4)
    for s in sides:
        plate(bronze, (3.6*s, -2.6), (3.6*s, 2.6), [(0, 5), (5.2, 5), (5.2, 8.4), (0, 8.4)], -.2, .2)
        plate(bronze, (-2.6, 3.6*s), (2.6, 3.6*s), [(0, 5), (5.2, 5), (5.2, 8.4), (0, 8.4)], -.2, .2)
        for t in sides:
            dome(bronze, 3.4*s, 3.4*t, 9.4, .9, 1.6, 8)
    tube(bronze, (0, 0, 9.4), (0, 0, 10.6), 2.5, 2.1, 20)
    loft(bronze, [ring(0, 0, z, r, r, 40, folds=.02) for z, r in [(10.6, 1.86), (24, 1.8), (38.6, 1.6)]])
    for z in (15, 20.6, 26.2, 31.8):
        tube(gilt, (0, 0, z), (0, 0, z+.7), 2.05, n=20)
    loft(bronze, [ring(0, 0, z, r, r, 16) for z, r in [(38.6, 1.6), (40, 2), (41.6, 2.7)]])
    box(bronze, 0, 0, 42, 5.4, 5.4, .8)
    rotunda(bronze, 0, 0, 14, 2.4, 42.4, 43.6, .1, 4)
    tube(bronze, (0, 0, 42.4), (0, 0, 46.4), 1.1, .9, 10)
    dome(gilt, 0, 0, 46.4, .8, .8, 10)
    # The Spirit of Freedom balances on one foot.
    beam(gilt, (0, 0, 47), (.2, 0, 49.2), .42, .42)
    beam(gilt, (-.9, 0, 48.6), (.2, 0, 49.4), .36, .36)
    beam(gilt, (.2, 0, 49.2), (.4, 0, 51), .8, .6)
    dome(gilt, .5, 0, 51.1, .3, .6, 8)
    for s in sides:
        loft(gilt, [[(-.1, s*.2, 50.6), (-.4, s*2.4, 52.4), (-.5, s*2.2, 51.2), (-.2, s*.3, 49.8)], [(.1, s*.2, 50.6), (-.2, s*2.4, 52.4), (-.3, s*2.2, 51.2), (0, s*.3, 49.8)]])
        beam(gilt, (.4, s*.3, 50.8), (.8, s*1.1, 52), .22, .22)
    for k in range(8):
        box(lamp, 10.4*cos(tau*k/8), 10.4*sin(tau*k/8), 1.3, .5, .5, .5)
    drums.extend([0, 0, 8.4, 8.4, 0, -3, 4, 0, 0, 2.6, 2.6, 0, 9, 53])
    solids.extend([-3.8, 3.8, -3.8, 3.8, 4, 10])
    place("JulyColumn", 17, 24)


def vendome():
    for i, w in enumerate((4.6, 4, 3.4)):
        block(steps_, -w, w, -w, w, -3 if i == 0 else i*.5, .5+i*.5)
    block(bronze, -2.9, 2.9, -2.9, 2.9, 1.5, 6.6, True)
    for x in (-2.9, 2.9):
        plate(gilt, (x, -2.2), (x, 2.2), [(0, 2.4), (4.4, 2.4), (4.4, 5.6), (0, 5.6)], -.1, .12)
    block(bronze, -3.3, 3.3, -3.3, 3.3, 6.6, 7.2)
    tube(bronze, (0, 0, 7.2), (0, 0, 8.4), 2.4, 2, 20)
    tube(bronze, (0, 0, 8.4), (0, 0, 38), 1.86, 1.62, 24)
    # The Austerlitz relief climbs in twenty-two turns.
    path = []
    for k in range(22*12+1):
        t = k/(22*12)
        r = 1.95-.24*t
        path.append((r*cos(tau*k/12), r*sin(tau*k/12), 8.8+28.6*t))
    for a, b in zip(path, path[1:]):
        beam(aged_bronze, a, b, .2, .34)
    box(bronze, 0, 0, 38.6, 4.8, 4.8, 1.2)
    balustrade(bronze, -2.3, 2.3, -2.3, 2.3, 39.2, 1)
    tube(bronze, (0, 0, 39.2), (0, 0, 41), 1.2, 1, 12)
    statue(bronze, 0, 0, 41, 3.6)
    for s in sides:
        for t in sides:
            box(lamp, 4.2*s, 4.2*t, .8, .4, .4, .4)
    drums.extend([0, 0, 2.5, 2.5, 0, 6, 45])
    place("VendomeColumn", 18, 33)


def chapelle():
    # An openwork reliquary: slim buttresses between fifteen-metre windows.
    apse = [(9, -5.2), (13.6, -4.4), (16.8, -1.8), (16.8, 1.8), (13.6, 4.4), (9, 5.2)]
    plan = [(-17, -5.2)]+apse+[(-17, 5.2)]
    prism(stone, plan, -3, 20.4)
    solids.extend([-17, 16.5, -5.6, 5.6, -3, 28])
    for p, q in zip(plan, plan[1:]):
        length = (Vector(q)-Vector(p)).length
        n = max(1, round(length/6))
        bays(stained, p, q, n, 7.4, 20, .74, lancet, .3)
        bays(window, p, q, n, 1.4, 5, .5, arch, .3)
        for i in range(n+1):
            t = i/n
            x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
            r = hypot(x-9 if x > 9 else 0, y) or 1
            dx, dy = ((x-9)/r if x > 9 else 0), y/r
            box(stone, x+dx*.7, y+dy*.7, 9, 1.3, 1.3, 24)
            tube(pale, (x+dx*.7, y+dy*.7, 21), (x+dx*.7, y+dy*.7, 26.4), .75, .05, 6)
        plate(pale, p, q, [(0, 20.4), (length, 20.4), (length, 21.8), (0, 21.8)], -.3, .5)
        for i in range(n):
            s = (i+.5)*length/n
            plate(pale, p, q, [(s-2.2, 20.4), (s+2.2, 20.4), (s, 24.6)], -.2, .3)
    loft(slate, [[(x, y, 21) for x, y in plan], [(-17, -.12, 31), (9, -.12, 31), (9.4, -.1, 31), (9.8, -.05, 31), (9.8, .05, 31), (9.4, .1, 31), (9, .12, 31), (-17, .12, 31)]])
    for k in range(18):
        tube(gilt, (-16+k*1.45, 0, 31), (-16+k*1.45, 0, 32.2), .16, .04, 4)
    # West front: porch, rose and two stair turrets.
    for s in sides:
        tube(stone, (-18, s*5.8, -3), (-18, s*5.8, 27), 1.7, 1.5, 8)
        tube(pale, (-18, s*5.8, 27), (-18, s*5.8, 35), 1.7, .05, 8)
    plate(stone, (-17.6, -5.4), (-17.6, 5.4), [(0, 20), (10.8, 20), (10.8, 24), (5.4, 33), (0, 24)], -.5, .5)
    rose((-18, -5), (-18, 5), 5, 16.4, 3.9)
    block(stone, -23, -18, -5, 5, -3, 11.4)
    plate(shadow, (-23, -2.6), (-23, 2.6), lancet(2.6, 4.6, 0, 9), -.3, .3)
    # Cedar spire sheathed in lead, 75 m to its cross.
    tube(lead, (-1, 0, 29), (-1, 0, 40), 2.1, 1.9, 8)
    around(shadow, -1, 0, 8, 2, 33, 38.6, .5, lancet)
    for k in range(8):
        a = tau*k/8
        tube(lead, (-1+2.3*cos(a), 2.3*sin(a), 38), (-1+2.3*cos(a), 2.3*sin(a), 45), .4, .03, 5)
    tube(lead, (-1, 0, 40), (-1, 0, 72), 1.9, .12, 8)
    for z in (46, 52, 58, 64):
        tube(gilt, (-1, 0, z), (-1, 0, z+.4), 1.9*(72-z)/32+.2, n=8)
    tube(gilt, (-1, 0, 72), (-1, 0, 75.4), .1)
    box(gilt, -1, 0, 74.2, .2, 1.3, .2)
    drums.extend([-1, 0, 2.2, 2.2, 0, 28, 44, -1, 0, 1.2, 1.2, 0, 44, 75])
    for y in (-7.4, 7.4):
        for k in range(4):
            box(lamp, -12+k*7, y, .8, .6, .5, .4)
    place("SainteChapelle", 20, 31)


def saint_jacques():
    block(steps_, -7.4, 7.4, -7.4, 7.4, -3, 1)
    block(stone, -4.8, 4.8, -4.8, 4.8, 1, 48, True)
    for a, b in (((-4.8, -4.8), (4.8, -4.8)), ((4.8, -4.8), (4.8, 4.8)), ((4.8, 4.8), (-4.8, 4.8)), ((-4.8, 4.8), (-4.8, -4.8))):
        bays(shadow, a, b, 1, 2, 10, .5, lancet, .3)
        bays(window, a, b, 2, 15, 28, .5, lancet, .3)
        bays(shadow, a, b, 2, 31, 46, .56, lancet, .3)
        for z in (12, 29.4, 47):
            plate(pale, a, b, [(-.6, z), (10.2, z), (10.2, z+1), (-.6, z+1)], -.7, .7)
        bays(pale, a, b, 5, 48, 51, .3, lancet, .3)
        for k in range(3):
            s = 2+k*2.8
            along = (Vector(b)-Vector(a)).normalized()
            p = Vector(a)+along*s
            beam(aged, (p.x, p.y, 47.6), (p.x+along.y*2, p.y-along.x*2, 47.9), .4, .5)
    for s in sides:
        for t in sides:
            for d, z in ((5.6, 20), (5.2, 34), (4.9, 48)):
                box(stone, d*s, d*t, z/2, 2.2, 2.2, z+2)
            for z in (13, 21, 30, 36, 44):
                tube(pale, (6.2*s, 6.2*t, z), (6.2*s, 6.2*t, z+4), .5, .04, 5)
            statue(aged, 4.9*s, 4.9*t, 49, 4.4)
            box(lamp, 6.6*s, 6.6*t, 1.3, .5, .5, .5)
    tube(stone, (4.4, 4.4, 48), (4.4, 4.4, 53), 1.4, n=8)
    statue(aged, 4.4, 4.4, 53, 4.6)
    place("SaintJacques", 21, 22)


def notre_dame():
    # Local X runs from the west front to the chevet.
    block(stone, -55, 36, -7, 7, -3, 33, True)
    block(stone, -55, 36, -20, 20, -3, 10.4, True)
    block(stone, -55, 36, -13.4, 13.4, 10, 19.6, True)
    for r, z0, z1 in ((20, -3, 10.4), (13.4, 10, 19.6), (7, 19, 33)):
        prism(stone, [(36+r*sin(pi*k/12), -r*cos(pi*k/12)) for k in range(13)], z0, z1)
        drums.extend([36, 0, r, r, 0, z0, z1])
    for z, w, r in ((10.4, 20.5, 20.5), (19.6, 13.8, 13.8), (33, 7.6, 7.6)):
        for s in sides:
            block(pale, -55, 36, s*w-.5, s*w+.5, z-.4, z+1.3)
        rim = [(36+r*sin(pi*k/12), -r*cos(pi*k/12), z+.4) for k in range(13)]
        for a, b in zip(rim, rim[1:]):
            beam(pale, a, b, 1, 1.7)
    # Lean-to roofs over aisles and tribunes, then the steep lead roof.
    for s in sides:
        loft(lead, [[(x, s*20, 10.6), (x, s*13.4, 10.6), (x, s*13.4, 12.6)] for x in (-54, 36)])
        loft(lead, [[(x, s*13.4, 19.8), (x, s*7, 19.8), (x, s*7, 22.4)] for x in (-54, 36)])
    loft(lead, [[(-54, -7.4, 33.4), (36, -7.4, 33.4), (40.8, -5.2, 33.4), (43.2, 0, 33.4), (40.8, 5.2, 33.4), (36, 7.4, 33.4), (-54, 7.4, 33.4)],
                [(-54, -.1, 44.4), (34, -.1, 44.4), (34.2, -.06, 44.4), (34.3, 0, 44.4), (34.2, .06, 44.4), (34, .1, 44.4), (-54, .1, 44.4)]])
    # Transept with its two great roses.
    block(stone, -5, 9, -24, 24, -3, 33, True)
    gable(lead, -5.4, 9.4, -23.6, 23.6, 33.4, 11, True)
    for s in sides:
        y = 24*s
        plate(stone, (-5, y), (9, y), [(0, 33), (14, 33), (7, 45)], -.7, .7)
        rose((-5, y), (9, y), 7, 25.2, 6.2)
        disc(window, (-5, y), (9, y), 7, 37, 1.9, -.9, .9, 14)
        bays(stained, (-4, y), (8, y), 7, 12.6, 17.6, .6, lancet, .5)
        plate(shadow, (-5, y), (9, y), lancet(7, 5, 0, 9.4), -.4, .8)
        plate(pale, (-1, y), (5, y), [(-1, 9), (7, 9), (3, 15)], -.2, .6)
        for x in (-5.6, 9.6):
            box(stone, x, y*1.005, 17, 2.4, 2.6, 40)
            tube(pale, (x, y, 37), (x, y, 47), 1.3, .05, 8)
    # Flying buttresses: every bay of the nave, then round the choir.
    for x in [*range(-50, -6, 6), *range(14, 37, 6)]:
        for s in sides:
            block(stone, x-.8, x+.8, s*20.6-1.6, s*20.6+1.6, -3, 23)
            tube(pale, (x, s*20.6, 23), (x, s*20.6, 29.6), .95, .04, 6)
            beam(stone, (x, s*20, 21.6), (x, s*7, 30.8), .9, 1.1)
            beam(stone, (x, s*13.6, 17.6), (x, s*7, 22.6), .8, .9)
            plate(stained, (x+1.4, s*7), (x+4.6, s*7), lancet(1.6, 2.9, 23, 32), -.4, .4)
            plate(window, (x+1.2, s*13.4), (x+4.8, s*13.4), lancet(1.8, 2.6, 13, 18.8), -.3, .3)
            plate(stained, (x+1, s*20), (x+5, s*20), lancet(2, 3.2, 2, 9.4), -.3, .3)
            plate(pale, (x+.8, s*20), (x+5.2, s*20), [(0, 9.4), (4.4, 9.4), (2.2, 13)], -.2, .4)
    for k in range(1, 8):
        a = pi*k/8-pi/2
        c, s = cos(a), sin(a)
        foot, wall = [(36+r*c, r*s) for r in (21, 7)]
        tube(stone, (*foot, -3), (*foot, 22), 1.35, 1.1, 6)
        tube(pale, (*foot, 22), (*foot, 28), 1.0, .04, 6)
        beam(stone, (*foot, 20), (*wall, 30.6), .85, 1.1)
    around(stained, 36, 0, 24, 7, 23, 32, .55, lancet)
    around(stained, 36, 0, 26, 20, 2, 9.4, .5, lancet)
    # Viollet-le-Duc's spire, rebuilt in 2023, with its climbing apostles.
    tube(lead, (2, 0, 40), (2, 0, 56), 3, 2.6, 8)
    around(shadow, 2, 0, 8, 2.8, 45, 54, .5, lancet)
    for k in range(8):
        a = tau*k/8
        tube(lead, (2+3.2*cos(a), 3.2*sin(a), 54), (2+3.2*cos(a), 3.2*sin(a), 64), .55, .03, 5)
        if k % 2:
            for j in range(4):
                d = 4.4+j*1.9
                statue(copper, 2+d*cos(a), d*sin(a), 45-j*1.9, 3.2)
    tube(lead, (2, 0, 56), (2, 0, 93), 2.6, .14, 8)
    for z in range(59, 91, 4):
        for k in range(8):
            r = 2.6*(93-z)/37+.25
            box(lead, 2+r*cos(tau*k/8), r*sin(tau*k/8), z, .5, .5, .5)
    tube(gilt, (2, 0, 93), (2, 0, 96), .14)
    box(gilt, 2, 0, 94.8, .25, 1.6, .25)
    # West front.
    block(stone, -68, -54, -21, 21, -3, 43, True)
    wall = ((-68, -21), (-68, 21))
    for z, h in ((17.6, 1), (21.8, 1.2), (36.4, 1), (43, 1.6)):
        block(pale, -68.8, -53.4, -21.8, 21.8, z, z+h)
    bays(shadow, *wall, 28, 18.8, 21.6, .62, arch, .3)
    for k in range(28):
        statue(pale, -68.6, -20.2+k*1.5, 18.7, 2.8)
    for y, w in ((-13.6, 7), (0, 8.4), (13.6, 7)):
        for i in range(4):
            u = w-i*1.2
            plate(pale if i % 2 else stone, (-68.2+i*.3, y-u/2), (-68.2+i*.3, y+u/2), lancet(u/2, u, 0, 8+w-i*.9), -.5, .8-i*.2)
        plate(shadow, (-68.9, y-1.9), (-68.9, y+1.9), [(0, 0), (3.8, 0), (3.8, 6.4), (0, 6.4)], -.3, .4)
    rose((-68.2, -8), (-68.2, 8), 8, 29.4, 5)
    for y in (-13.6, 13.6):
        for d in (-2.3, 2.3):
            plate(stained, (-68.2, y+d-1.8), (-68.2, y+d+1.8), lancet(1.8, 3.2, 24, 34), -.4, .5)
    bays(pale, *wall, 22, 37.6, 43, .3, lancet, .5)
    for s in sides:
        y = 13.8*s
        block(stone, -68, -54, y-7, y+7, 43, 66.4, True)
        for x0, x1, y0, y1 in ((-68, -68, y-7, y+7), (-54, -54, y-7, y+7), (-68, -54, y-7, y-7), (-68, -54, y+7, y+7)):
            bays(shadow, (x0, y0), (x1, y1), 2, 46, 63, .5, lancet, .4)
            bays(pale, (x0, y0), (x1, y1), 2, 45.4, 64.4, .12, None, .6)
        block(pale, -68.9, -53.1, y-7.9, y+7.9, 65.2, 66.6)
        balustrade(pale, -68.5, -53.5, y-7.5, y+7.5, 66.6, 2.2)
        for a in sides:
            for b in sides:
                box(stone, -61+a*7.2, y+b*7.2, 32, 2.2, 2.2, 68)
        for k in range(5):
            beam(aged, (-68.4, y-6+k*3, 44.8), (-70.4, y-6+k*3, 45.4), .5, .7)
        for z in (10, 24, 38):
            for x in (-66.8, -55.2):
                box(pale, x, s*21.6, z, 2, 1.6, 26)
        box(lamp, -61, y, 45.4, 9, 9, .5)
    for k in range(8):
        for s in sides:
            box(lamp, -46+k*11, s*23.4, .8, .7, .7, .5)
    solids.extend([-54, 40, -4, 4, 33, 40, -5, 9, -24, 24, 33, 39])
    drums.extend([2, 0, 3, 3, 0, 40, 60, 2, 0, 1.6, 1.6, 0, 60, 96])
    place("NotreDame", 2, 25)


def sacre_coeur():
    ovoid = [(0, 1), (.14, 1.03), (.32, 1.0), (.5, .88), (.68, .66), (.84, .38), (1, .16)]

    def cupola(x, y, z, r, rise, n):
        loft(white, [ring(x, y, z+rise*t, r*w, r*w, n) for t, w in ovoid])
        for k in range(n//2):
            c, s = cos(tau*k/(n//2)), sin(tau*k/(n//2))
            path = [(x+r*1.01*w*c, y+r*1.01*w*s, z+rise*t) for t, w in ovoid]
            for a, b in zip(path, path[1:]):
                beam(pale, a, b, r*.05, r*.05)
        tube(white, (x, y, z+rise), (x, y, z+rise+r*.5), r*.2, r*.2, 10)
        around(shadow, x, y, 5, r*.2, z+rise+r*.05, z+rise+r*.4, .5, None)
        dome(white, x, y, z+rise+r*.5, r*.26, r*.5, 10)
        tube(gilt, (x, y, z+rise+r), (x, y, z+rise+r*1.3), .1)

    # Stepped terraces, then the Greek cross with its apse to the north.
    for i in range(6):
        block(steps_, 26, 58-i*2, -19+i*.6, 19-i*.6, -8, -1.6+i*.55)
    block(white, -24, 30, -22, 22, -4, 19, True)
    block(white, -30, 34, -12, 12, -4, 27, True)
    block(white, -11, 11, -25, 25, -4, 27, True)
    prism(white, [(-24-20*sin(pi*k/12), 17*cos(pi*k/12)) for k in range(13)], -4, 14)
    prism(white, [(-28-10*sin(pi*k/12), 10*cos(pi*k/12)) for k in range(13)], 14, 26)
    drums.extend([-24, 0, 20, 17, 0, -4, 15, -28, 0, 10, 10, 0, 14, 30])
    loft(aged, [[(-28-10*sin(pi*k/12), 10*cos(pi*k/12), 26) for k in range(13)], [(-28-1*sin(pi*k/12), 1*cos(pi*k/12), 31) for k in range(13)]])
    gable(aged, -30, 34, -12.4, 12.4, 27, 7)
    gable(aged, -11.4, 11.4, -25, 25, 27, 7, True)
    for y in (-25, 25):
        plate(white, (-11.6, y), (11.6, y), [(0, 27), (23.2, 27), (11.6, 35.4)], -.6, .6)
        bays(window, (-10, y), (10, y), 3, 9, 23, .4, arch)
        plate(shadow, (-3, y), (3, y), arch(3, 4.4, 0, 7), -.3, .4)
    for y in (-22, 22):
        for x0, x1 in ((-23, -12), (12, 29)):
            bays(window, (x0, y), (x1, y), 3, 3, 14.6, .36, arch)
    for k in range(7):
        a = pi*(k+.5)/7
        x, y = -24-20*sin(a), 17*cos(a)
        tube(white, (x, y, -4), (x, y, 11), 3.2, n=12)
        loft(aged, [ring(x, y, 11, 3.4, 3.4, 12), ring(x, y, 14, .2, .2, 12)])
        box(window, x-3.1*sin(a), y+3.1*cos(a), 6, .9, .9, 5)
    for z, x0, x1, y0, y1 in ((18.4, -24.5, 30.5, -22.5, 22.5), (26.4, -30.5, 34.5, -12.5, 12.5), (26.4, -11.5, 11.5, -25.5, 25.5)):
        block(pale, x0, x1, y0, y1, z, z+1.2)
    # Porch with three arches and two bronze riders.
    block(white, 30, 44, -14, 14, -4, 14.4, True)
    bays(shadow, (44, -11.4), (44, 11.4), 3, 1, 10.6, .58, arch, .5)
    block(pale, 29.4, 44.8, -14.6, 14.6, 13.2, 15)
    for y in (-11.6, -3.9, 3.9, 11.6):
        columns(pale, (45, y), (45, y), 1, 1, 9, .6)
    for y in (-10.6, 10.6):
        box(white, 41, y, 16, 5, 3, 2.4)
        loft(copper, [ring(41, y, z, a, .7, 9) for z, a in [(17.2, 1.2), (19, 1.4), (20.2, 2.1), (21.4, 1.7)]])
        beam(copper, (42.4, y, 20.6), (44, y, 23.4), .8, 1)
        statue(copper, 41, y, 20.6, 4.4)
    plate(white, (34, -12.6), (34, 12.6), [(0, 27), (25.2, 27), (12.6, 37)], -.8, .8)
    plate(aged, (34.4, -4), (34.4, 4), arch(4, 5.4, 24, 33.6), -.6, .8)
    statue(white, 35.4, 0, 25.4, 6.4)
    bays(window, (34, -10), (34, 10), 3, 16.6, 23, .5, arch)
    # Four lesser domes and the tall central one.
    for x in (-15, 15):
        for y in (-15, 15):
            tube(white, (x, y, 19), (x, y, 33), 5, n=16)
            around(shadow, x, y, 8, 5, 25, 31.4, .42)
            tube(pale, (x, y, 32.4), (x, y, 33.6), 5.5, n=16)
            cupola(x, y, 33.6, 4.9, 11, 16)
            drums.extend([x, y, 5.4, 5.4, 0, 19, 47])
    block(white, -11, 11, -11, 11, 27, 37)
    tube(white, (0, 0, 36), (0, 0, 55), 9.4, n=32)
    around(window, 0, 0, 16, 9.4, 39, 45, .4)
    rotunda(white, 0, 0, 24, 9.9, 46.4, 53, .34, 6)
    around(shadow, 0, 0, 24, 9.4, 47, 52.4, .5, arch, 0)
    for z, r in ((37, 10.6), (45.4, 10.4), (53, 10.6)):
        tube(pale, (0, 0, z), (0, 0, z+1.2), r, n=32)
    cupola(0, 0, 54.2, 9.3, 21, 32)
    drums.extend([0, 0, 10.4, 10.4, 0, 27, 68, 0, 0, 6, 6, 0, 68, 84])
    # The campanile over the apse, home of the Savoyarde.
    x = -38
    block(white, x-5.4, x+5.4, -5.4, 5.4, -4, 52, True)
    for a, b in (((x-5.4, -5.4), (x+5.4, -5.4)), ((x+5.4, -5.4), (x+5.4, 5.4)), ((x+5.4, 5.4), (x-5.4, 5.4)), ((x-5.4, 5.4), (x-5.4, -5.4))):
        bays(shadow, a, b, 2, 34, 48, .5, arch, .4)
        bays(window, a, b, 2, 20, 29, .3, arch, .3)
        for z in (31, 50.4):
            plate(pale, a, b, [(-.8, z), (11.6, z), (11.6, z+1.4), (-.8, z+1.4)], -.8, .8)
    tube(white, (x, 0, 52), (x, 0, 64), 4.7, n=16)
    around(shadow, x, 0, 8, 4.7, 54, 62, .5)
    rotunda(white, x, 0, 16, 5, 53, 63, .32, 6)
    for a in sides:
        for b in sides:
            tube(white, (x+4.4*a, 4.4*b, 52), (x+4.4*a, 4.4*b, 60), 1, .05, 8)
    tube(pale, (x, 0, 63), (x, 0, 64.4), 5.4, n=16)
    cupola(x, 0, 64.4, 4.6, 13, 16)
    drums.extend([x, 0, 5.4, 5.4, 0, 52, 72, x, 0, 3, 3, 0, 72, 84])
    for k in range(10):
        box(lamp, 10.8*cos(tau*k/10), 10.8*sin(tau*k/10), 38.4, .7, .7, .4)
    for y in (-16, -8, 8, 16):
        box(lamp, 47, y, 1.6, .6, .6, .5)
    solids.extend([-30, 34, -6, 6, 27, 32])
    place("SacreCoeur", 4, 85)


def moulin():
    block(rouge, -12, 12, -9, 9, -3, 9, True)
    block(shadow, -11, 11, 9, 9.4, .4, 4)
    block(lamp, -11, 11, 9.2, 9.6, 5.2, 5.6)
    block(lamp, -6, 6, 9.2, 9.7, 6.4, 7.6)
    loft(rouge, [ring(0, 2, z, r, r, 12) for z, r in [(9, 3.6), (17, 2.6)]])
    around(lamp, 0, 2, 6, 3, 12, 13.6, .22)
    dome(rouge, 0, 2, 17, 2.8, 2.6, 12)
    tube(shadow, (0, 2, 17.6), (0, 6.2, 17.6), .4)
    drums.extend([0, 2, 3.6, 3.6, 0, 9, 20])
    place("MoulinRouge", 25, 18)
    # Sails turn about local Y; the runtime spins them.
    for k in range(4):
        a = tau*k/4
        c, s = cos(a), sin(a)
        tip = (8*c, 0, 8*s)
        beam(rouge, (0, 0, 0), tip, .3, .3)
        for j in range(1, 8):
            r = 1.4+j*.92
            beam(rouge, (r*c, .1, r*s), (r*c-1.5*s, .1, r*s+1.5*c), .12, .12)
            box(lamp, r*c, .3, r*s, .22, .22, .22)
        beam(rouge, (1.6*c-1.5*s, .1, 1.6*s+1.5*c), (8*c-1.5*s, .1, 8*s+1.5*c), .14, .14)
    mesh("MoulinSails")


turf_ = paint("Paris garden", "44632c")
aged_bronze = paint("Paris bronze relief", "6b7a66", .3)
pantheon()
madeleine()
garnier()
grand_palais()
petit_palais()
orsay()
invalides()
july()
vendome()
chapelle()
saint_jacques()
notre_dame()
sacre_coeur()
moulin()
bpy.ops.export_scene.gltf(filepath="models/paris/monuments.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Monuments:", [(o.name, len(o.data.vertices)) for o in objects])

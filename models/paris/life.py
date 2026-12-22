# Blender MCP payload. See README for the shared mesh builders.
# River craft, the Patrouille de France and the tethered balloon. Bows and
# noses point north, which is forward in the game. The hull of a moored barge
# is white: the game multiplies it by the livery of each boat.
hull = paint("Paris hull livery", "ffffff")
black = paint("Paris hull tar", "1e2124")
white = paint("Paris boat white", "e8e6df")
teak = paint("Paris boat deck", "94724e")
cabin = paint("Paris boat cabin", "c9c3b4")
glass = paint("Paris boat window", "20343f", .3)
roofing = paint("Paris boat glass roof", "86a2aa", .3)
orange = paint("Paris boat orange", "d4601f")
plant = paint("Paris boat planter", "3f6a2c")
canvas = paint("Paris boat awning", "c8b48a")
seat = paint("Paris boat seat", "b5432b")
lamp = paint("Paris boat lamp", "ffe2ae", light=5)
blue = paint("Paris jet blue", "1f3f94", .1)
red = paint("Paris jet red", "c3202b", .1)
canopy = paint("Paris jet window", "16222b", .4)
envelope = paint("Paris balloon white", "ecece6")
green = paint("Paris balloon green", "3f8f5c")
rope = paint("Paris balloon rope", "6f6a60")


def boat(m, length, beam_, low, high, bow=.32, stern=.12):
    """A hull with a pointed bow and rounded stern, from keel to gunwale."""
    h, b = length/2, beam_/2
    plan = [(0, -h), (b*.55, -h+length*bow*.4), (b, -h+length*bow), (b, h-length*stern), (b*.7, h), (-b*.7, h),
            (-b, h-length*stern), (-b, -h+length*bow), (-b*.55, -h+length*bow*.4)]
    loft(m, [[(x*s, y*(1-(1-s)*.25), z) for x, y in plan] for z, s in ((low, .78), (high, 1))])
    return plan


def mouche():
    """Bateau-mouche: glazed saloon, open upper deck, floodlight racks."""
    boat(white, 38, 7.4, -.9, 1.1)
    boat(orange, 38.1, 7.5, .62, .84)
    box(white, 0, 2.5, 1.2, 6.8, 28, .3)
    box(glass, 0, 2, 2.2, 6.4, 25, 1.9)
    for k in range(11):
        for s in sides:
            box(white, s*3.22, -10.4+k*2.5, 2.2, .14, .16, 1.9)
    box(white, 0, 2, 3.2, 6.8, 25.8, .22)
    box(roofing, 0, -6.6, 3.55, 5.6, 7.4, .5)
    for k in range(9):
        for s in (-2, -.7, .7, 2):
            box(seat, s, -1.2+k*1.5, 3.55, 1.05, .55, .5)
    for s in sides:
        beam(white, (s*3.3, -2.6, 4.2), (s*3.3, 14.6, 4.2), .07, .07)
        for k in range(8):
            beam(white, (s*3.3, -2.6+k*2.4, 3.2), (s*3.3, -2.6+k*2.4, 4.2), .06, .06)
        box(lamp, s*3.75, 0, 1.5, .1, 17, .22)
    box(white, 0, -11.6, 3.3, 4, 2.4, 1.7)
    box(glass, 0, -11.9, 3.6, 4.1, 2, .7)
    box(lamp, 0, -13.2, 2.2, 1.4, .2, .3)
    mesh("Mouche")


def peniche():
    """Freycinet barge converted to a home, wheelhouse aft and a roof garden."""
    boat(hull, 38, 5.05, -.8, 1.7, .14, .10)
    boat(black, 38.1, 5.1, -.8, .25, .14, .10)
    boat(white, 38.05, 5.12, 1.5, 1.72, .14, .10)
    box(teak, 0, -13.6, 1.76, 4.3, 5.4, .12)
    box(cabin, 0, -1.6, 2.2, 4.1, 18.6, 1)
    for k in range(7):
        for s in sides:
            box(glass, s*2.07, -9.6+k*2.7, 2.24, .06, 1.2, .5)
    box(teak, 0, -1.6, 2.76, 4.3, 18.8, .12)
    for x, y in [(-1.4, -9.8), (1.3, -8.6), (-1.5, -4.4), (1.5, 1.6), (-1.3, 5.6), (1.4, 6.6), (0, -14.4)]:
        z = 2.8 if y > -11 else 1.8
        box(plant, x, y, z+.45, .95, .95, .9)
    box(canvas, 0, -5.6, 4.7, 3.4, 4.2, .1)
    for x in (-1.6, 1.6):
        for y in (-7.6, -3.6):
            beam(white, (x, y, 2.8), (x, y, 4.7), .07, .07)
    box(hull, 0, 11, 2.8, 3.4, 3.6, 2.2)
    box(glass, 0, 10.9, 3.5, 3.5, 3.7, .8)
    box(white, 0, 11, 4.05, 3.8, 4, .16)
    box(cabin, 0, 15, 2.2, 3.6, 3.4, 1)
    tube(black, (1, 14.4, 2.7), (1, 14.4, 3.7), .16)
    for y in (-16.4, 9, 12.9):
        box(lamp, 0, y, 2.6 if y < 0 else 4.4, .3, .3, .25)
    beam(teak, (2.4, 6, 1.8), (6.4, 6, 1.6), 1, .1)
    mesh("Peniche")


def restaurant():
    """Two-deck floating restaurant with a planted terrace."""
    box(black, 0, 0, 0, 8.2, 40, 1.4)
    box(white, 0, 0, .9, 8.6, 41, .5)
    box(glass, 0, 1, 2.5, 7, 34, 2.8)
    box(white, 0, 1, 4, 8, 36, .3)
    box(glass, 0, 7, 5.3, 6.2, 18, 2.4)
    box(hull, 0, 7, 6.6, 7.2, 19.6, .28)
    for k in range(12):
        for s in sides:
            beam(white, (s*3.54, -15.6+k*3, 1.1), (s*3.54, -15.6+k*3, 4), .16, .16)
    for k in range(3):
        for s in sides:
            box(canvas, s*1.9, -13.6+k*4.6, 6.4, 3, 3, .08)
            beam(white, (s*1.9, -13.6+k*4.6, 4.1), (s*1.9, -13.6+k*4.6, 6.4), .1, .1)
            box(teak, s*1.9, -13.6+k*4.6, 4.7, 1.5, 1.5, .1)
    for k in range(8):
        box(plant, 3.6*(-1)**k, -16+k*2.2, 4.6, .6, 1.2, .8)
        for s in sides:
            box(lamp, s*4.02, -15+k*4.4, 3.8, .12, .5, .14)
    beam(teak, (4, -4, 1.2), (9.6, -4, 1.4), 1.6, .14)
    mesh("Restaurant")


def alpha_jet():
    """Alpha Jet of the Patrouille de France."""
    loft(blue, [[(w*cos(tau*k/12), y, z+h*sin(tau*k/12)) for k in range(12)]
                for y, z, w, h in [(-6.4, -.1, .03, .03), (-5.4, -.05, .28, .26), (-3.8, .08, .5, .5), (-1, .1, .62, .62),
                                   (2.2, .1, .58, .56), (4.6, .2, .34, .36), (6, .3, .14, .2)]])
    loft(canopy, [[(w*cos(pi*k/8), y, .42+h*sin(pi*k/8)) for k in range(9)] for y, w, h in [(-4.4, .1, .06), (-3.4, .38, .5), (-1.4, .4, .66), (.2, .16, .16)]])
    for s in sides:
        # Shoulder wing with anhedral, engine pod, tailplane.
        loft(white, [[(s*.5, -1.5, .58+d), (s*.5, 1.9, .52+d), (s*4.55, 2.5, .02+d*.5), (s*4.55, 1.2, .05+d*.5)] for d in (-.12, .06)])
        loft(red, [[(s*3.5, .82, .2+d), (s*3.5, 2.34, .16+d), (s*4.6, 2.52, .02+d), (s*4.6, 1.2, .05+d)] for d in (-.1, .1)])
        tube(blue, (s*.78, -1.4, .05), (s*.72, 2.6, .05), .43, .3, 10)
        tube(black, (s*.78, -1.5, .05), (s*.78, -1.3, .05), .36, .36, 10)
        loft(red, [[(s*.1, 4.5, .44+d), (s*.1, 5.9, .44+d), (s*2.05, 6.2, .2+d), (s*2.05, 5.5, .2+d)] for d in (-.05, .05)])
    for d, m in ((0, blue), (.42, white), (.84, red)):
        loft(m, [[(x, 3.6+d*1.4, .45), (x, 4.2+d*1.4, .45), (x, 5.35+d*.9, 2.5), (x, 5+d*.9, 2.5)] for x in (-.06, .06)])
    mesh("AlphaJet")


def balloon():
    """The helium balloon of parc André-Citroën, 22 m across."""
    n = 24
    for j in range(n):
        m = green if j % 6 == 0 else envelope
        a, b = tau*j/n, tau*(j+1)/n
        for i in range(12):
            u, v = pi*i/12, pi*(i+1)/12
            def at(t, q):
                r = 11*sin(t)
                return (r*cos(q), r*sin(q), 24+11.4*cos(t)*(1 if t < pi/2 else 1.16))
            face = [at(u, a), at(u, b), at(v, b), at(v, a)]
            first = len(points)
            points.extend(face)
            faces.append((first, first+1, first+2, first+3))
            colors.append(m)
    for j in range(12):
        a = tau*j/12
        beam(rope, (10.6*cos(a), 10.6*sin(a), 20.6), (2.8*cos(a), 2.8*sin(a), 3), .08, .08)
    tube(teak, (0, 0, 0), (0, 0, .4), 3.2, n=20)
    for z in (1.4, 2.6):
        for j in range(20):
            a, b = tau*j/20, tau*(j+1)/20
            beam(rope, (3.1*cos(a), 3.1*sin(a), z), (3.1*cos(b), 3.1*sin(b), z), .1, .1)
    box(lamp, 0, 0, 12.4, .6, .6, .4)
    mesh("Balloon")


mouche()
peniche()
restaurant()
alpha_jet()
balloon()
bpy.ops.export_scene.gltf(filepath="models/paris/life.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Life kit:", [(o.name, len(o.data.vertices)) for o in objects])

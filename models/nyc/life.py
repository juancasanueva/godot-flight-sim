# Blender payload: ferries, aircraft, the tram and the subway. Bows and noses
# point north, which is forward in the game.
orange = paint("NY ferry orange", "d9661f")
navyblue = paint("NY hull navy", "1d3557")
hullwhite = paint("NY hull white", "e9e8e2")
yellow = paint("NY taxi yellow", "f0b41c")
black = paint("NY rubber", "1b1d1f")
deck = paint("NY boat deck", "7c7f78")
# The game reads "window", "lamp", "red lamp" and "green lamp" in these names.
glass = paint("NY boat window", "24333d")
port, starboard = paint("NY red lamp", "ff3020"), paint("NY green lamp", "30ff50")
headlamp = paint("NY lamp", "fff4d8")
ribbed = paint("NY subway steel", "aeb4b6", .7)
fabric = paint("NY airship silver", "d9dcdd", .15)
stripe = paint("NY airship blue", "2b5a94")
tramred = paint("NY tram red", "b82a25")


def hull(m, length, wide, low, high, blunt=.5, both=True):
    h, b = length/2, wide/2
    nose = [(b*blunt*.4, -h), (b*.8, -h+length*.07), (b, -h+length*.2)]
    tail = [(x, -y) for x, y in reversed(nose)] if both else [(b, h-2), (b*.85, h)]
    plan = nose+tail
    plan += [(-x, y) for x, y in reversed(plan)]
    loft(m, [[(x*s, y*(1-(1-s)*.2), z) for x, y in plan] for z, s in ((low, .74), (high, 1))])


def staten_island_ferry():
    """The big orange double-ender."""
    hull(orange, 94, 21, -1.4, 3.6)
    hull(navyblue, 94.2, 21.2, -1.4, .5)
    for z, w, l, m in [(3.6, 20.4, 84, orange), (7.6, 20, 80, orange), (11.6, 18.6, 66, orange)]:
        block(m, -w/2, w/2, -l/2, l/2, z, z+1.4)
        block(glass, -w/2+.3, w/2-.3, -l/2+.6, l/2-.6, z+1.4, z+3.2)
        block(m, -w/2, w/2, -l/2, l/2, z+3.2, z+4)
        for k in range(int(l/4)):
            for s in sides:
                block(m, s*w/2-.18, s*w/2+.18, -l/2+k*4, -l/2+k*4+.7, z+1.4, z+3.2)
    block(deck, -8.8, 8.8, -31, 31, 15.6, 15.9)
    for s in sides:
        block(orange, -4, 4, s*28-3, s*28+3, 15.8, 17.2)
        block(glass, -3.9, 3.9, s*28-2.9, s*28+2.9, 17.2, 18.6)
        block(orange, -4.4, 4.4, s*28-3.3, s*28+3.3, 18.6, 19.2)
        beam(hullwhite, (0, s*28, 19), (0, s*28, 25), .3, .3)
        box(headlamp, 0, s*28, 25, .7, .7, .5)
        for i in sides:
            block(paint("NY lifeboat", "ec7a1d"), i*8.4-1, i*8.4+1, s*13-3.4, s*13+3.4, 16.4, 18)
    block(navyblue, -3, 3, -6, 6, 15.8, 23)
    block(orange, -3.1, 3.1, -6.1, 6.1, 19, 21)
    box(port, -10.4, -36, 8, .4, .8, .5)
    box(starboard, 10.4, -36, 8, .4, .8, .5)
    mesh("StatenIslandFerry")


def river_ferry():
    """A white and blue commuter catamaran."""
    for s in sides:
        loft(hullwhite, [[(s*3.1+x, y, z) for x, y in ((0, -13.4*k), (1.1*k, -9), (1.1*k, 13), (-1.1*k, 13), (-1.1*k, -9))] for z, k in ((-.8, .6), (1.7, 1))])
    block(hullwhite, -4.3, 4.3, -10, 13, 1.7, 2.3)
    block(glass, -3.9, 3.9, -7.6, 10, 2.3, 4.2)
    block(navyblue, -4, 4, -8, 10.4, 4.2, 4.7)
    block(hullwhite, -2.4, 2.4, -6.6, -2, 4.7, 5.2)
    block(glass, -2.2, 2.2, -6.4, -2.4, 5.2, 6.4)
    block(navyblue, -2.6, 2.6, -6.9, -1.8, 6.4, 6.8)
    for k in range(5):
        for x in (-2.4, 0, 2.4):
            box(navyblue, x, .6+k*1.8, 5, 1.7, .6, .6)
    beam(steel, (0, -3, 6.8), (0, -3, 9.4), .16, .16)
    box(headlamp, 0, -3, 9.4, .4, .4, .3)
    box(port, -4.4, -6, 3, .2, .5, .4)
    box(starboard, 4.4, -6, 3, .2, .5, .4)
    mesh("RiverFerry")


def water_taxi():
    """Yellow with a chequered belt."""
    hull(yellow, 21, 6, -.6, 1.7, .3, False)
    for k in range(20):
        for s in sides:
            for j in (0, 1):
                if (k+j) % 2 == 0:
                    box(black, s*3.02, -5.6+k*.74, 1.05+j*.32, .1, .74, .32)
    block(glass, -2.5, 2.5, -4.6, 7.6, 1.7, 3.5)
    block(yellow, -2.7, 2.7, -5, 8, 3.5, 3.9)
    block(glass, -1.6, 1.6, -4, -1, 3.9, 5.2)
    block(yellow, -1.8, 1.8, -4.3, -.7, 5.2, 5.5)
    box(headlamp, 0, -2.4, 6, .3, .3, .8)
    mesh("WaterTaxi")


def helicopter():
    """A light sightseeing helicopter; its rotors turn separately."""
    loft(navyblue, [[(w*cos(tau*k/10), y, z+h*sin(tau*k/10)) for k in range(10)] for y, z, w, h in
                    [(-2.6, 1.3, .1, .1), (-2.2, 1.35, .62, .55), (-1.2, 1.6, .95, .9), (.6, 1.75, .95, .95), (1.7, 1.9, .55, .6), (2.4, 2, .24, .3), (6.6, 2.35, .12, .14)]])
    loft(glass, [[(w*cos(tau*k/10), y, z+h*sin(tau*k/10)) for k in range(10)] for y, z, w, h in
                 [(-2.5, 1.5, .3, .28), (-2, 1.6, .72, .62), (-1.1, 1.8, .98, .84), (-.2, 1.9, .98, .84)]])
    loft(hullwhite, [[(s*.05, y, z) for y, z in ((6, 2.2), (6.9, 2.2), (7.3, 3.7), (6.8, 3.7))] for s in sides])
    block(hullwhite, -.9, .9, 5.5, 5.9, 2.3, 2.4)
    block(navyblue, -.35, .35, -.4, 1.1, 2.6, 3)
    tube(steel, (0, .3, 3), (0, .3, 3.5), .09)
    for s in sides:
        tube(steel, (s*.95, -2, .12), (s*.95, 1.7, .12), .07)
        for y in (-1, 1):
            tube(steel, (s*.5, y, .95), (s*.95, y, .12), .05)
    box(port, -1, 0, 1.4, .12, .2, .12)
    box(starboard, 1, 0, 1.4, .12, .2, .12)
    box(headlamp, 0, -2.3, .95, .3, .2, .2)
    mesh("Helicopter")
    for k in range(3):
        a = tau*k/3
        beam(black, (0, 0, 0), (5.3*cos(a), 5.3*sin(a), 0), .28, .05)
    tube(steel, (0, 0, -.1), (0, 0, .15), .2)
    mesh("Rotor")


def airship():
    """A blimp without a sponsor."""
    n = 24
    rings = []
    for i in range(17):
        t = i/16
        r = 7.6*(sin(pi*t**.82)**.62 if 0 < t < 1 else 0)
        rings.append([((r+.02)*cos(tau*k/n), -29+58*t, (r+.02)*sin(tau*k/n)) for k in range(n)])
    loft(fabric, rings)
    for s in sides:
        panel = [(s*7.5, -9, -1.8), (s*7.5, 9, -1.8), (s*7.5, 9, 2.2), (s*7.5, -9, 2.2)]
        loft(stripe, [panel, [(x+s*.35, y, z) for x, y, z in panel]])
    for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4):
        c, s = cos(a), sin(a)
        fin = [(2.4, 17), (3, 27), (8.4, 27.6), (8.2, 22)]
        loft(stripe, [[(q*c+d*s, y, q*s-d*c) for q, y in fin] for d in (-.12, .12)])
    block(hullwhite, -1.5, 1.5, -10, 0, -9.9, -7.2)
    block(glass, -1.55, 1.55, -9.6, -1.6, -9.1, -7.9)
    for s in sides:
        tube(gear, (s*2.6, -2, -8.2), (s*2.6, 1.2, -8.2), .55, .4, 10)
        beam(steel, (s*1.4, -.6, -8.2), (s*2.6, -.6, -8.2), .5, .12)
    for y in (-24, -8, 8, 22):
        box(headlamp, 0, y, 7.9-.0075*y*y*.6, .5, .5, .4)
    mesh("Airship")


def tram():
    """A Roosevelt Island cabin hanging from its carriage at the origin."""
    block(tramred, -2.2, 2.2, -4, 4, -9.4, -8)
    block(glass, -2.1, 2.1, -3.9, 3.9, -8, -6)
    block(tramred, -2.2, 2.2, -4, 4, -6, -5.4)
    for x in sides:
        for y in (-3.9, -1.3, 1.3, 3.9):
            box(tramred, x*2.1, y, -7, .18, .2, 2)
    beam(steel, (0, 0, -5.4), (0, 0, 0), .5, .5)
    block(steel, -1.6, 1.6, -2.6, 2.6, -.4, .2)
    mesh("TramCar")


def subway_car():
    """Stainless steel, 18 m, floor one metre above the rails."""
    block(gear, -1.3, 1.3, -8.4, 8.4, .4, 1)
    block(ribbed, -1.5, 1.5, -9, 9, 1, 2)
    block(glass, -1.46, 1.46, -8.9, 8.9, 2, 2.9)
    block(ribbed, -1.5, 1.5, -9, 9, 2.9, 3.5)
    loft(ribbed, [[(x, y, z) for x, z in ((-1.5, 3.5), (1.5, 3.5), (1, 3.8), (-1, 3.8))] for y in (-9, 9)])
    for y in (-8.7, -6.3, -3.6, -1, 1, 3.6, 6.3, 8.7):
        for s in sides:
            block(ribbed, s*1.5-.04, s*1.5+.04, y-.35, y+.35, 1.9, 3)
    for y in (-6, 6):
        for s in sides:
            tube(black, (s*.7, y-1, .45), (s*1, y-1, .45), .42, .42, 10)
            tube(black, (s*.7, y+1, .45), (s*1, y+1, .45), .42, .42, 10)
    for s in sides:
        box(headlamp, s*.9, -9.02, 1.5, .3, .1, .22)
        box(port, s*.9, 9.02, 1.5, .25, .1, .2)
    mesh("SubwayCar")


def track_span():
    """Twelve metres of elevated track; the origin is on top of the rails."""
    ties, iron = paint("NY track ties", "4a3f35"), paint("NY el green", "4d5a50", .2)
    block(ties, -1.9, 1.9, -6.1, 6.1, -.42, -.2)
    for s in sides:
        block(steel, s*.75-.05, s*.75+.05, -6.1, 6.1, -.2, 0)
        block(iron, s*1.75-.14, s*1.75+.14, -6.1, 6.1, -1.75, -.42)
        block(iron, s*2.05-.04, s*2.05+.04, -6.1, 6.1, .55, .66)
        for y in (-4, 0, 4):
            block(iron, s*2.05-.05, s*2.05+.05, y-.05, y+.05, -.4, .6)
    block(iron, -2.3, 2.3, -.25, .25, -2.05, -1.15)
    mesh("TrackSpan")


def track_leg():
    """A riveted column under the outer girder, long enough to reach the street."""
    iron = paint("NY el green", "4d5a50", .2)
    block(iron, -.24, .24, -.24, .24, -14, -1.4)
    loft(iron, [rect(-.9, .3, -.2, .2, -1.7), rect(-.24, .24, -.2, .2, -3.2)])
    mesh("TrackLeg")


def tram_tower():
    """A lattice portal of the Roosevelt Island tram, 70 m to the saddles."""
    red = paint("NY tram tower", "a8402f", .2)
    for s in sides:
        for t in sides:
            beam(red, (s*9, t*3.4, -4), (s*5.6, t*1.5, 68), .9, .9)
        for k in range(8):
            z0, z1 = k*8.5, (k+1)*8.5
            w = lambda z: (9-3.4*z/68, 3.4-1.9*z/68)
            (x0, y0), (x1, y1) = w(z0), w(z1)
            beam(red, (s*x0, -y0, z0), (s*x1, y1, z1), .3, .3)
            beam(red, (s*x0, y0, z0), (s*x1, -y1, z1), .3, .3)
            beam(red, (s*x1, -y1, z1), (s*x1, y1, z1), .3, .3)
    for z in (30, 67):
        x = 9-3.4*z/68
        beam(red, (-x, 0, z), (x, 0, z), 1.4, 1.6)
    block(red, -8, 8, -2, 2, 68, 69.6)
    for s in sides:
        block(steel, s*5.4-1, s*5.4+1, -3, 3, 69.2, 70)
    box(paint("NY red lamp", "ff3020"), 0, 0, 70.2, .6, .6, .6)
    mesh("TramTower")


for build in (staten_island_ferry, river_ferry, water_taxi, helicopter, airship, tram, subway_car, track_span, track_leg, tram_tower):
    build()
export("life")

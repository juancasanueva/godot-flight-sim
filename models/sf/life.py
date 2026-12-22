# Blender payload: cable cars, streetcars, trains, their tracks and the sea
# lions of Pier 39. Noses point north, which is forward in the game. The
# game reads "window", "lamp" and "red lamp" in the paint names.
glass = paint("SF car window", "26343d")
headlamp = paint("SF lamp", "fff4d8")
maroon = paint("SF cable car maroon", "6d1f24")
cream = paint("SF cable car cream", "efe3c4")
gold = paint("SF cable car gold", "c99a3a", .3)
wood = paint("SF cable car oak", "8a5a30")
rubber = paint("SF wheels", "1d1f20")
silver = paint("SF rail silver", "c9ced0", .5)
munired = paint("SF Muni red", "b3202c")
bartblue = paint("SF BART blue", "1f6fb2")
caltrain = paint("SF Caltrain red", "c4222e")
black = paint("SF rail black", "24272a")
ballast = paint("SF ballast", "8b8276")
sleeper = paint("SF sleepers", "a29d92")
span = paint("SF viaduct", "b9b5aa")
fur = paint("SF sea lion", "5a4130")
wet = paint("SF sea lion wet", "2f2520")
plank = paint("SF float", "8f7c60")


def lamps(half, x=.8, z=1.):
    for s in sides:
        box(headlamp, s*x, -half-.03, z, .26, .1, .26)
        box(beacon, s*x, half+.03, z, .22, .1, .22)


def bogies(at, r=.4, track=.75):
    for y in at:
        for dy in (-.95, .95):
            for s in sides:
                tube(rubber, (s*(track-.1), y+dy, r), (s*(track+.12), y+dy, r), r, r, 8)


def cable_car():
    """A Powell Street car: open benches in front, a glazed cabin behind."""
    block(rubber, -.95, .95, -3.6, 3.6, .35, .7)
    block(maroon, -1.2, 1.2, -4.1, 4.1, .7, .95)
    block(maroon, -1.2, 1.2, .2, 3.3, .95, 1.65)
    block(cream, -1.21, 1.21, .15, 3.35, 1.6, 1.72)
    block(glass, -1.14, 1.14, .3, 3.2, 1.72, 2.62)
    for y in (.25, 1., 1.75, 2.5, 3.25):
        for s in sides:
            block(cream, s*1.16-.05, s*1.16+.05, y-.06, y+.06, 1.7, 2.7)
    for s in sides:                          # Outward-facing benches and their posts.
        block(wood, s*.35-.25, s*.35+.25, -3.3, .1, .95, 1.35)
        block(wood, s*.12-.06, s*.12+.06, -3.3, .1, 1.35, 1.9)
        block(wood, s*1.32-.16, s*1.32+.16, -3.4, 3.2, .5, .58)
        for y in (-3.4, -2.2, -1., .1):
            beam(gold, (s*1.12, y, .9), (s*1.12, y, 2.7), .07, .07)
    block(maroon, -1.1, 1.1, -3.55, -3.35, .95, 1.7)
    block(gold, -.62, .62, -3.6, -3.54, 1.15, 1.5)
    loft(cream, [rect(-1.32, 1.32, -4.3, 4.3, 2.68), rect(-1.32, 1.32, -4.3, 4.3, 2.8), rect(-.95, .95, -3.9, 3.9, 3.0)])
    block(maroon, -1.33, 1.33, -4.32, 4.32, 2.62, 2.7)
    block(glass, -.6, .6, -3.1, 3.1, 2.95, 3.22)
    loft(cream, [rect(-.75, .75, -3.4, 3.4, 3.2), rect(-.45, .45, -3.2, 3.2, 3.36)])
    box(gold, 0, -3.3, 3.5, .22, .22, .26)
    for y in (-2.3, 2.3):
        for s in sides:
            tube(rubber, (s*.5, y, .3), (s*.68, y, .3), .3, .3, 8)
    box(headlamp, 0, -4.14, 1.25, .34, .12, .34)
    box(beacon, 0, 4.14, 1.25, .2, .1, .2)
    mesh("CableCar")


def streetcar(name, lower, upper):
    """A PCC car of the F line, rounded at both ends, with its trolley pole."""
    def plan(z, w, half, nose):
        return [(x*w, y, z) for x, y in ((-.55, -half), (.55, -half), (.9, -half+nose*.45), (1, -half+nose), (1, half-nose*.8),
                                        (.8, half-.2), (.4, half), (-.4, half), (-.8, half-.2), (-1, half-nose*.8), (-1, -half+nose), (-.9, -half+nose*.45))]
    loft(lower, [plan(.45, 1.2, 6.8, 1.6), plan(.9, 1.33, 7., 1.6), plan(1.75, 1.33, 7., 1.6)])
    loft(silver, [plan(1.75, 1.35, 7.02, 1.6), plan(1.83, 1.35, 7.02, 1.6)])
    loft(glass, [plan(1.83, 1.3, 6.95, 1.6), plan(2.55, 1.24, 6.7, 1.6)])
    loft(upper, [plan(2.55, 1.28, 6.8, 1.6), plan(2.8, 1.22, 6.6, 1.6), plan(3.1, .8, 6., 1.3)])
    for k in range(9):
        for s in sides:
            block(upper, s*1.29-.05, s*1.29+.05, -5.1+k*1.25, -4.85+k*1.25, 1.8, 2.6)
    beam(rubber, (0, 1.5, 3.1), (0, 6.6, 5.4), .07, .07)
    box(headlamp, 0, -7.03, 1.4, .36, .12, .36)
    for s in sides:
        box(beacon, s*.7, 6.98, 1.2, .2, .1, .2)
    bogies((-4, 4))
    mesh(name)


def coach(name, half, wide, floor, sill, head, roof, side, band, nose=False, doors=4):
    """One railway carriage. Coloured below the windows or along the roof."""
    w = wide/2
    block(black, -w+.25, w-.25, -half+.6, half-.6, .35, floor)
    block(side, -w, w, -half, half, floor, sill)
    block(band, -w-.01, w+.01, -half-.01, half+.01, sill-.28, sill)
    block(glass, -w+.04, w-.04, -half+.05, half-.05, sill, head)
    loft(side, [rect(-w, w, -half, half, head), rect(-w, w, -half, half, roof-.35), rect(-w*.7, w*.7, -half, half, roof)])
    for k in range(doors):
        y = -half+(k+.5)*2*half/doors
        for s in sides:
            block(side, s*w-.05, s*w+.05, y-.95, y-.8, floor, head+.05)
            block(side, s*w-.05, s*w+.05, y+.8, y+.95, floor, head+.05)
    if nose:
        loft(band, [[(-w, -half, floor), (w, -half, floor), (w, -half, roof-.4), (-w, -half, roof-.4)],
                    [(-w*.85, -half-1.1, floor), (w*.85, -half-1.1, floor), (w*.8, -half-.25, roof-.7), (-w*.8, -half-.25, roof-.7)]])
        block(glass, -w*.7, w*.7, -half-.95, -half-.2, sill+.1, head-.1)
        lamps(half+1.1, w*.6, floor+.35)
    else:
        lamps(half, w*.6, floor+.35)
    bogies((-half+2.6, half-2.6))
    mesh(name)


def double_deck():
    """Two rows of windows: the red electric trains to San Jose."""
    half, w = 12.4, 1.5
    block(black, -w+.2, w-.2, -half+.5, half-.5, .3, .6)
    block(caltrain, -w, w, -half, half, .6, 1.3)
    block(glass, -w+.03, w-.03, -half+.05, half-.05, 1.3, 2.1)
    block(silver, -w, w, -half, half, 2.1, 2.9)
    block(glass, -w+.03, w-.03, -half+.05, half-.05, 2.9, 3.75)
    loft(caltrain, [rect(-w, w, -half, half, 3.75), rect(-w, w, -half, half, 4.1), rect(-w*.65, w*.65, -half, half, 4.5)])
    for k in range(9):
        y = -half+1.4+k*2.75
        for s in sides:
            block(silver, s*w-.04, s*w+.04, y-.22, y+.22, 1.3, 3.8)
    beam(steel, (0, -3, 4.5), (0, -1.4, 5.4), .1, .1)
    beam(steel, (0, -1.4, 5.4), (0, -3, 6.1), .1, .1)
    beam(steel, (-.8, -3, 6.1), (.8, -3, 6.1), .12, .1)
    lamps(half, .95, 1.)
    bogies((-half+2.7, half-2.7))
    mesh("CaltrainCar")


def track_bed():
    """Twelve metres of ballasted track; the origin is on top of the rails."""
    loft(ballast, [rect(-2.9, 2.9, -6.1, 6.1, -1.6), rect(-1.8, 1.8, -6.1, 6.1, -.3)])
    for k in range(6):
        block(sleeper, -1.25, 1.25, -5.1+k*2, -4.7+k*2, -.32, -.18)
    for s in sides:
        block(steel, s*.75-.05, s*.75+.05, -6.1, 6.1, -.2, 0)
    mesh("TrackBed")


def viaduct():
    """The concrete trough of the elevated lines, one track wide."""
    loft(span, [rect(-.9, .9, -6.1, 6.1, -1.9), rect(-1.9, 1.9, -6.1, 6.1, -.9), rect(-1.9, 1.9, -6.1, 6.1, -.35)])
    for s in sides:
        block(steel, s*.75-.05, s*.75+.05, -6.1, 6.1, -.35, 0)
        block(span, s*1.95-.08, s*1.95+.08, -6.1, 6.1, -.6, .15)
    mesh("Viaduct")
    loft(span, [rect(-.75, .75, -.6, .6, -16), rect(-.65, .65, -.55, .55, -3), rect(-1.3, 1.3, -.6, .6, -1.9)])
    mesh("ViaductPier")


def sea_lion():
    """Hauled out, head up."""
    rings = []
    for y, r, z in ((1.15, .04, .1), (.8, .16, .17), (.3, .3, .3), (-.2, .36, .36), (-.55, .28, .5), (-.75, .17, .78), (-.88, .15, .98), (-1.12, .05, 1.0)):
        rings.append([(r*1.15*cos(tau*k/8), y, z+r*sin(tau*k/8)) for k in range(8)])
    loft(fur, rings)
    for s in sides:
        loft(wet, [[(s*.25, -.45, .3), (s*.3, -.15, .3), (s*.62, -.1, .04), (s*.6, -.35, .04)], [(s*.25, -.45, .36), (s*.3, -.15, .36), (s*.62, -.1, .09), (s*.6, -.35, .09)]])
        loft(wet, [[(s*.05, 1.1, .06), (s*.12, 1.05, .06), (s*.42, 1.4, .05), (s*.3, 1.5, .05)], [(s*.05, 1.1, .12), (s*.12, 1.05, .12), (s*.42, 1.4, .09), (s*.3, 1.5, .09)]])
    mesh("SeaLion")
    block(plank, -2, 2, -1.6, 1.6, -.25, .42)
    for k in range(5):
        block(wet, -2.02, 2.02, -1.3+k*.65-.02, -1.3+k*.65+.02, .4, .43)
    mesh("Raft")


cable_car()
streetcar("StreetcarGreen", paint("SF streetcar green", "2f6b4f"), cream)
streetcar("StreetcarYellow", paint("SF streetcar yellow", "e0a82c"), cream)
streetcar("StreetcarRed", munired, cream)
coach("MetroCar", 11.2, 2.65, 1., 1.9, 2.85, 3.5, silver, munired, nose=True)
coach("BartCar", 10.5, 3.2, 1., 2., 2.9, 3.4, silver, bartblue)
coach("BartNose", 10.5, 3.2, 1., 2., 2.9, 3.4, silver, bartblue, nose=True)
double_deck()
track_bed()
viaduct()
sea_lion()
export("life", "sf")

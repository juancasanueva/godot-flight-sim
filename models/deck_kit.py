"""Air wing and deck team. Build with Blender in a fresh background session from repo root."""
import sys
from math import cos, sin, tau

import bpy
from mathutils import Vector

# Service supplies scene setup and the common rigid mesh builder in (lateral, aft, up).
sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (
    X, Y, Z, amber, baton, box, charcoal, cloth, ellipse, form, glass, glove, gold,
    label, led, loft, navy, paint, part, pipe, red, rod, rubber, sides, silver,
    steel, stripes, tail, verts, wheel, white,
)

skin = paint("Gull grey", "949faa", .47, .23)
light = paint("Underside", "c4cbd0", .48, .19)
panel = paint("Access panels", "788796", .51, .21)
ink = paint("Stencil", "384550", .56)
blue = paint("Northwest lacquer", "17375b", .36, .29)
visor = paint("Indigo glass", "10283c", .14, .52)
hot = paint("Inconel", "6f6561", .38, .68)
black = paint("Intake", "0a0c11", .91)
jersey = paint("Jersey", "ffbc12", .73)


def station(d, h, w, r, x=0, n=32):
    return ellipse((x, d, h), X*w, Z*r, n)


def plate(m, points, thickness):
    loft(m, [points, [Vector(p) + thickness for p in points]], False)


def stencil(s, text, xyz, size, material, rake=0):
    """Align type to a side panel, including outward cant of the vertical stabilizers."""
    start = len(verts)
    label(text, xyz, size, material, -s*Y)
    for i in range(start, len(verts)):
        x, d, h = verts[i]
        verts[i] = (x + s*rake*(h-xyz[2]), d, h)


def fuselage():
    # A pinched radome widens into the shoulders of the twin engine bay.
    sections = [
        (-9.12, 1.94, .025, .02), (-8.93, 1.976, .116, .106),
        (-8.47, 2.034, .256, .25), (-7.81, 2.11, .38, .375),
        (-7.08, 2.145, .48, .467), (-6.35, 2.164, .55, .54),
        (-5.53, 2.16, .63, .599), (-4.65, 2.15, .686, .625),
        (-3.82, 2.14, .707, .658), (-2.44, 2.127, .788, .692),
        (-1.24, 2.149, 1.053, .724), (.23, 2.19, 1.422, .72),
        (2.4, 2.214, 1.717, .655), (4.38, 2.206, 1.65, .585),
        (5.66, 2.16, 1.55, .495), (6.58, 2.109, 1.39, .404),
        (7.352, 2.07, .354, .239), (7.98, 2.064, .167, .112),
    ]
    loft(light, [station(*v) for v in sections[:5]])
    loft(skin, [station(*v) for v in sections[4:]])
    for i in (4, 6, 8, 9, 12, 14):
        d, h, w, r = sections[i]
        loft(ink, [station(d+e, h, w+.006, r+.006) for e in (-.009, .009)])
    # Raised dorsal fairing, multi-piece bubble, windscreen bow and rear seal.
    loft(skin, [station(*v) for v in [
        (-4.5, 2.61, .47, .24), (-2.98, 2.69, .56, .47),
        (-2.39, 2.71, .522, .485), (-1.4, 2.75, .473, .412),
        (1.55, 2.737, .459, .278), (4.4, 2.63, .327, .186), (5.8, 2.54, .23, .09)]])
    bubble = [(-6.48, 2.595, .17, .11), (-6.13, 2.665, .321, .239),
              (-5.63, 2.75, .45, .445), (-5.38, 2.792, .485, .502),
              (-4.8, 2.841, .509, .566), (-4.26, 2.85, .519, .57),
              (-3.63, 2.838, .506, .511), (-3.05, 2.818, .475, .393),
              (-2.65, 2.78, .421, .331)]
    loft(visor, [station(*v) for v in bubble])
    for i in (0, 3, 7):
        d, h, w, r = bubble[i]
        loft(ink, [station(d+e, h, w+.024, r+.025) for e in (-.047, .047)])
        loft(skin, [station(d+e, h, w+.03, r+.031) for e in (-.024, .024)])
    for s in sides:
        pipe(ink, .049, (-.193*s, -6.4, 2.6), (-.46*s, -5.57, 2.672),
             (-.518*s, -4.6, 2.723), (-.534*s, -3.72, 2.718), (-.467*s, -2.95, 2.724))
        rod(steel, (s*.416, -7.43, 2.09), (s*.619, -7.879, 2.078), .028, .009)
        start = len(verts)
        stencil(s, "412", (s*.582, -6.22, 2.13), .361, ink)
        for i in range(start, len(verts)):
            x, d, h = verts[i]
            verts[i] = (x+s*(.097*(d+6.22)-.5*(h-2.16)**2), d, h)
        plate(red, [(s*.684, d, h) for d, h in ((-5.265, 2.263), (-4.89, 2.263), (-5.08, 2.012))], s*X*.007)
        box(gold, (s*.704, -4.51, 2.14), (.015, .442, .073))
    for d, h in ((-.86, 3.081), (4.2, 2.753)):
        plate(light, [(-.022, d+j, h+k) for j, k in ((0, 0), (.322, 0), (.31, .315), (.19, .315))], X*.044)
    rod(tail, (0, 1.86, 2.963), (0, 1.86, 3.063), .087, .069)


def engine(s):
    # Canted, chamfered intake mouth; transition to a rounded afterbody.
    def mouth(delta, scale):
        return [(s*(1.118 + scale*x), -1.92 + delta - .39*h + .21*x, 1.908 + h*scale)
                for x, h in ((-.427, .51), (.655, .51), (.673, .45), (.436, -.471),
                             (.356, -.55), (-.443, -.55), (-.532, -.412), (-.503, .421))]

    loft(panel, [mouth(0, 1), mouth(.225, 1.05), mouth(1.46, 1.112), mouth(2.8, 1.079)], False)
    loft(black, [mouth(-.012, .899), mouth(-.021, .885)], False)
    loft(red, [mouth(.137, 1.04), mouth(.192, 1.049)], False)
    for i in range(6):
        box(ink, (s*1.828, -1.317+i*.091, 2.25), (.046, .049, .232), angle=.35)
    x = s*.779
    loft(skin, [station(d, h, w, r, s*offset) for d, h, w, r, offset in [
        (-1.253, 1.9, .576, .58, 1.084), (.568, 1.98, .812, .707, .915),
        (2.52, 2.041, .945, .768, .841), (4.5, 2.06, .873, .782, .812),
        (5.938, 2.069, .794, .741, .779), (6.853, 2.061, .731, .704, .779),
        (7.168, 2.058, .676, .68, .779)]])
    for d, r in ((5.94, .777), (6.852, .729)):
        loft(panel, [station(d+e, 2.065, r+.022, r-.02, x) for e in (-.023, .023)])
    rod(hot, (x, 7.106, 2.06), (x, 7.45, 2.06), .681, .627, 32)
    loft(black, [station(d, 2.06, r, r, x) for d, r in (
        (7.41, .634), (8.206, .541), (8.206, .502), (7.498, .541))])
    for j in range(16):
        # Overlapping nozzle feathers with bevelled tips; the rear stays recessed.
        a = tau*j/16
        petals = []
        for d, r, width in ((7.402, .648, .191), (8.127, .565, .178), (8.235, .548, .131)):
            petals.append([(x + (r+dr)*cos(a+i), d, 2.06 + (r+dr)*sin(a+i))
                           for i, dr in ((-width, 0), (0, .016), (width, 0), (width, -.032), (-width, -.032))])
        loft(hot if j % 2 else charcoal, petals, False)


def fin(s):
    def point(d, h, out=0):
        return (s*(1.245 + .309*(h-2.473) + out), d, h)

    def cut(m, points, out, width):
        plate(m, [point(d, h, out) for d, h in points], s*X*width)

    cut(skin, [(2.942, 2.446), (5.72, 5.318), (7.445, 5.318), (7.12, 2.475)], -.074, .148)
    cut(blue, [(3.411, 2.883), (5.713, 5.32), (7.449, 5.32), (7.159, 2.883)], -.08, .16)
    cut(gold, [(5.532, 5.09), (5.708, 5.323), (7.453, 5.323), (7.426, 5.09)], -.087, .174)
    cut(gold, [(3.665, 2.998), (5.061, 3.953), (5.029, 3.687),
               (6.675, 4.621), (4.707, 3.26), (4.76, 3.529)], -.086, .172)
    cut(ink, [(6.438, 3.01), (6.924, 5.099), (6.957, 5.099), (6.473, 3.01)], -.091, .182)
    stencil(s, "NW", point(5.842, 4.672, .094), .511, white, .309)
    stencil(s, "412", point(5.986, 3.291, .096), .344, white, .309)
    rod(panel, point(5.57, 5.322), point(7.429, 5.322), .074, .056)
    rod(led, point(7.421, 5.322), point(7.516, 5.322), .049)


def wing(s):
    # Spanwise stations (x, leading edge, trailing edge, camber line, half-thickness).
    def foil(m, *sections):
        loft(m, [[(s*x, a+(b-a)*t, h+r*k) for t, k in (
            (0, 0), (.039, .58), (.18, .942), (.32, 1), (.68, .681), (1, .092),
            (1, -.154), (.67, -.672), (.339, -.886), (.16, -.821), (.033, -.457))]
                 for x, a, b, h, r in sections])

    foil(skin, (.47, -5.501, 3.67, 2.343, .181), (.753, -4.596, 3.756, 2.34, .163),
         (1.117, -3.185, 3.923, 2.376, .166), (1.503, -2.57, 4.057, 2.4, .149),
         (1.869, -1.131, 4.295, 2.41, .14), (2.076, -.438, 4.33, 2.404, .131),
         (4.358, 1.485, 4.862, 2.352, .092))
    foil(panel, (1.836, 3.81, 4.392, 2.343, .093), (4.321, 4.241, 4.901, 2.279, .071))
    foil(skin, (1.104, 4.582, 7.977, 2.179, .116), (1.863, 5.01, 8.277, 2.116, .114),
         (4.227, 7.555, 8.892, 1.651, .066))
    # Slat and flap seams sit on the upper foil at constant chord fractions.
    for t, k in ((.18, .942), (.68, .681), (.86, .352)):
        rod(ink, (s*2.076, -.438+4.768*t, 2.404+.131*k),
            (s*4.316, 1.45+3.403*t, 2.352+.092*k), .013)
    for i in range(7):
        rod(panel, (s*.995, -1.32+i*.091, 2.545), (s*1.367, -1.129+i*.091, 2.548), .024)
    rod(panel, (s*1.78, 5.691, 2.234), (s*4.213, 7.832, 1.717), .015)
    for k in (2.344, 3.425):
        box(panel, (s*k, 2.345, 2.197), (.158, 1.743, .274), .047)
        box(light, (s*k, 2.176, 2.038), (.173, 1.921, .068), .024)
    # Fold line, knuckles and raised outer panel with low visibility star and bar.
    x = s*4.351
    rod(ink, (x, 1.474, 2.384), (x, 4.911, 2.384), .086)
    for i in range(8):
        d = 1.592 + .411*i
        rod(light, (x, d, 2.39), (x, d+.172, 2.39), .112)
    plate(skin, [(x-.069*s, d, h) for d, h in (
        (1.472, 2.366), (3.38, 4.929), (5.229, 4.929), (4.886, 2.366))], X*s*.138)
    for a, b in ((1.674, 3.581), (4.212, 4.827)):
        rod(panel, (x+.069*s, a, 2.477), (x+.069*s, b, 4.933), .016)
    box(light, (x, 4.107, 4.978), (.184, 2.873, .162), .04)
    box(blue, (x, 4.076, 5.059), (.198, 2.447, .066))
    box(tail if s < 0 else led, (x, 2.674, 4.978), (.133, .123, .117), .029)
    box(ink, (x+s*.075, 3.485, 3.376), (.02, 1.312, .215))
    rod(ink, (x+s*.071, 3.485, 3.376), (x+s*.09, 3.485, 3.376), .339, n=28)
    plate(light, [(x+s*.092, 3.485+r*sin(j*tau/10), 3.376+r*cos(j*tau/10))
                  for j in range(10) for r in [.285 if j % 2 == 0 else .118]], X*s*.006)
    for j in sides:
        box(light, (x+s*.092, 3.485+j*.461, 3.376), (.01, .242, .128))


def tire(x, d, radius, width, material):
    start = len(verts)
    wheel(radius, width, 6, material)
    for i in range(start, len(verts)):
        verts[i] = Vector(verts[i]) + Vector((x, d, radius))


def gear():
    for s in sides:
        tire(.161*s, -4.627, .279, .169, white)
        pipe(white, .042, (.072*s, -4.63, .28), (.072*s, -4.42, .378), (0, -4.49, .708))
        tire(1.714*s, 1.777, .407, .265, white)
        rod(steel, (s*1.5, 1.777, .407), (s*1.827, 1.777, .407), .094)
        rod(white, (s*1.521, 1.777, .407), (s*1.273, 1.223, 1.058), .088, .112)
        rod(steel, (s*1.273, 1.223, 1.058), (s*1.176, 1.178, 1.494), .074)
        rod(white, (s*1.195, 1.184, 1.331), (s*1.118, 1.116, 1.739), .13)
        rod(white, (s*1.376, 1.456, .84), (s*.821, 2.411, 1.531), .066)
        rod(white, (s*1.366, 1.436, .838), (s*.922, .35, 1.624), .051)
        pipe(charcoal, .023, (s*1.542, 1.749, .403), (s*1.459, 1.889, .612),
             (s*1.262, 1.24, 1.227), (s*1.14, 1.32, 1.449))
        plate(white, [(s*x, d, h) for x, d, h in (
            (1.496, .737, 1.65), (1.482, 1.575, 1.697), (1.739, 1.551, .876),
            (1.732, .956, .926))], X*s*.041)
        box(light, (s*.303, -4.071, 1.42), (.036, 1.477, .542), .016)
        box(red, (s*.304, -4.071, 1.151), (.039, 1.468, .02))
    rod(white, (0, -4.489, .572), (0, -4.48, 1.688), .087, .122)
    rod(steel, (0, -4.489, .649), (0, -4.494, .994), .109)
    rod(white, (0, -4.485, .658), (0, -3.423, 1.617), .059)
    rod(steel, (0, -4.535, .995), (0, -4.719, .995), .118)
    rod(led, (0, -4.718, .995), (0, -4.733, .995), .092)
    rod(panel, (0, -4.47, .382), (0, -5.477, .44), .043)
    rod(steel, (-.139, -5.477, .44), (.139, -5.477, .44), .044)
    for i in range(10):
        rod(white if i % 2 else ink, (0, 5.94+.273*i, 1.721-.024*i),
            (0, 5.94+.273*(i+1), 1.721-.024*(i+1)), .062)
    rod(ink, (0, 8.67, 1.481), (0, 8.484, 1.316), .091, .054)
    # Centreline external tank on a short belly pylon.
    box(panel, (0, .66, 1.409), (.241, 2.464, .464), .065)
    loft(light, [station(d, .979, r, r) for d, r in (
        (-2.32, .044), (-2.126, .187), (-1.704, .303), (-.97, .384),
        (1.675, .384), (2.751, .302), (3.976, .142), (4.288, .044))])


def director():
    # Staggered stance, reinforced knees, boot soles and cargo pockets.
    for s in sides:
        x, d = .186*s, .124*s
        box(rubber, (x, d-.047, .029), (.153, .313, .058), .021)
        form(rubber, [(x, d-.048, .042, .074, .152), (x, d-.049, .103, .077, .151),
                      (x, d-.022, .132, .069, .103), (x, d, .217, .067, .079)])
        for i in range(4):
            rod(cloth, (x-.04, d-.116+i*.01, .131+i*.012), (x+.04, d-.116+i*.01, .131+i*.012), .005)
        form(navy, [(x, d, .16, .081, .091), (x, d, .207, .093, .097),
                    (x, d, .243, .08, .084), (x, d*.86, .367, .088, .105),
                    (s*.163, d*.74-.043, .454, .086, .091), (s*.16, d*.71-.04, .519, .095, .114),
                    (s*.15, d*.65-.03, .54, .086, .108), (s*.146, d*.61, .589, .094, .106),
                    (s*.137, d*.5, .664, .097, .11), (s*.096, 0, .877, .115, .135)])
        box(cloth, (.216*s, d*.34, .694), (.056, .166, .184), .019)
        box(navy, (.246*s, d*.34, .745), (.024, .17, .059), .008)
        box(charcoal, (.165*s, d*.71-.127, .492), (.125, .04, .147), .016)
        for k in range(3):
            box(rubber, (.165*s, d*.71-.148, .46+k*.034), (.093, .009, .015), .004)
    form(navy, [(0, 0, .801, .17, .123), (0, 0, .878, .208, .144), (0, 0, 1.06, .183, .133)])
    form(rubber, [(0, 0, h, .203, .148) for h in (.94, .999)])
    box(steel, (0, -.151, .97), (.081, .013, .04))
    form(jersey, [(0, 0, .989, .207, .15), (0, 0, 1.031, .207, .154),
                  (0, 0, 1.115, .193, .148), (0, 0, 1.274, .22, .152),
                  (0, 0, 1.369, .234, .143), (0, 0, 1.416, .211, .118), (0, 0, 1.461, .092, .089)])
    for h in (1.048, 1.139):
        form(silver, [(0, 0, z, .205, .156) for z in (h, h+.042)])
    for s in sides:
        for j in sides:
            loft(silver, [[(s*x+u, j*(d-.44*s*u+v), h)
                           for u, v in ((-.023, 0), (.023, 0), (.023, .008), (-.023, .008))]
                          for x, d, h in ((.108, .125, 1.18), (.117, .134, 1.25), (.138, .122, 1.36),
                                          (.138, .098, 1.415), (.12, .061, 1.446), (.117, .001, 1.457))], False)
        box(navy, (s*.113, -.126, 1.07), (.123, .04, .108), .012)
        box(jersey, (s*.113, -.148, 1.098), (.12, .009, .039))
        rod(charcoal, (s*.113, -.15, 1.095), (s*.113, -.155, 1.095), .008)
    box(ink, (0, .153, 1.301), (.199, .023, .101), .008)
    label("FLY 1", (0, .166, 1.301), .061, white)
    box(charcoal, (.108, -.143, 1.28), (.074, .04, .11), .008)
    rod(rubber, (.134, -.148, 1.32), (.143, -.143, 1.438), .005)
    for i in range(4):
        box(steel, (.108, -.165, 1.281+i*.009), (.049, .005, .003))
    box(white, (-.113, -.145, 1.263), (.067, .009, .082))
    box(glass, (-.113, -.153, 1.272), (.042, .009, .042))
    # Balaclava, smoke visor, layered cranial shell, ear defenders and boom mic.
    rod(navy, (0, 0, 1.437), (0, 0, 1.55), .098, .075)
    form(charcoal, [(0, -.056, 1.482, .047, .053), (0, -.037, 1.525, .087, .098),
                    (0, -.023, 1.6, .099, .109), (0, 0, 1.693, .102, .116)])
    form(visor, [(0, -.062, 1.567, .088, .071), (0, -.059, 1.593, .106, .093),
                 (0, -.054, 1.653, .112, .095)])
    form(jersey, [(0, .037, 1.555, .097, .081), (0, .034, 1.649, .126, .124),
                  (0, .001, 1.661, .133, .168), (0, .003, 1.709, .126, .157),
                  (0, 0, 1.759, .091, .121), (0, 0, 1.78, .041, .063)])
    for s in sides:
        rod(rubber, (.083*s, 0, 1.601), (.135*s, 0, 1.601), .068, n=20)
        rod(jersey, (.134*s, 0, 1.601), (.152*s, 0, 1.601), .054, .047, 20)
        pipe(charcoal, .009, (.151*s, 0, 1.604), (.135*s, .017, 1.704), (.1*s, .017, 1.737))
        pipe(silver, .011, (.039*s, -.149, 1.683), (.039*s, -.096, 1.763),
             (.039*s, 0, 1.78), (.039*s, .103, 1.76), (.039*s, .15, 1.663))
    pipe(rubber, .005, (-.14, -.01, 1.565), (-.101, -.093, 1.508), (-.034, -.152, 1.533))
    rod(rubber, (-.05, -.152, 1.533), (-.022, -.152, 1.533), .012)
    worker = part("Director", (-6, 0, 0))
    for s in sides:
        hand = (s*.104, -.134, -.562)
        form(jersey, [(0, 0, .069, .049, .05), (s*.011, 0, .021, .083, .087),
                      (s*.027, 0, -.055, .087, .084), (s*.06, 0, -.224, .068, .069),
                      (s*.068, -.009, -.297, .073, .078), (s*.071, -.019, -.319, .064, .068),
                      (s*.083, -.059, -.392, .067, .072), (s*.094, -.103, -.515, .046, .056)])
        rod(silver, (s*.037, 0, -.107), (s*.046, 0, -.155), .085)
        form(silver, [(s*.084, -.065, -.408, .07, .076), (s*.089, -.08, -.45, .064, .071)])
        glove(hand)
        if s == 1:
            baton(hand, (.17, -.242, -.944))
        part("RightArm" if s == 1 else "LeftArm", (.222*s, 0, 1.363), worker)


def tug():
    # Low-slung, open-cab tow tractor.
    box(charcoal, (0, 0, .396), (1.298, 3.346, .412), .054)
    box(white, (0, 0, .681), (1.792, 3.402, .25), .057)
    box(white, (0, .945, .898), (1.719, 1.447, .326), .042)
    box(white, (.394, -.636, .901), (.934, 1.801, .306), .038)
    box(white, (-.432, -1.329, .899), (.864, .42, .302), .042)
    box(ink, (-.459, -.399, .824), (.703, 1.334, .056), .018)
    box(rubber, (-.459, -.166, .943), (.532, .511, .134), .051)
    box(charcoal, (-.459, .061, 1.151), (.54, .137, .494), .041, -.148)
    rod(ink, (-.461, -1.223, .871), (-.461, -.826, 1.29), .042)
    rim = ellipse((-.461, -.826, 1.29), X*.191, (Y-Z)*.135, 20)
    pipe(rubber, .017, *rim, rim[0])
    for i in (0, 7, 14):
        rod(charcoal, (-.461, -.826, 1.29), rim[i], .014)
    rod(ink, (-.113, -.272, .842), (-.111, -.36, 1.08), .015)
    rod(rubber, (-.111, -.36, 1.08), (-.111, -.381, 1.133), .032)
    for s in sides:
        for j in sides:
            tire(.794*s, j*1.038, .336, .251, gold)
            box(ink, (s*.837, j*1.038, .708), (.246, .832, .061), .019)
        box(white, (s*.794, 0, .51), (.211, 1.193, .442), .041)
        box(charcoal, (s*.897, 0, .316), (.173, .971, .079), .019)
        for i in range(10):
            box(steel, (s*.939, -.413+i*.091, .355), (.073, .03, .012))
        stencil(s, "T-28", (s*.911, 0, .585), .223, ink)
        box(ink, (s*.859, 1.064, .916), (.017, .849, .185))
        for i in range(11):
            box(white, (s*.871, .68+i*.076, .919), (.021, .034, .18), angle=.26)
        box(rubber, (0, s*1.708, .422), (1.907, .194, .272), .054)
        stripes(s*1.809, .419, 1.644, 11)
        box(ink, (s*.675, -1.696, .69), (.318, .053, .178), .019)
        rod(steel, (s*.675, -1.712, .69), (s*.675, -1.747, .69), .078)
        rod(led, (s*.675, -1.742, .69), (s*.675, -1.761, .69), .056)
        box(tail, (s*.703, 1.691, .687), (.183, .053, .106), .019)
        pipe(steel, .024, (s*.764, .327, .998), (s*.764, .327, 1.178),
             (s*.764, 1.492, 1.178), (s*.764, 1.492, 1.012))
    for h in (.29, .47):
        box(steel, (0, 1.895, h), (.212, .254, .049), .012)
    rod(gold, (0, 1.932, .231), (0, 1.932, .586), .034)
    box(ink, (0, -1.693, .687), (.823, .042, .193))
    for i in range(4):
        box(panel, (0, -1.723, .619+i*.045), (.78, .023, .017))
    label("TOW  28", (0, 1.674, .913), .196, ink)
    rod(ink, (.58, .527, 1.041), (.58, .527, 1.376), .026)
    rod(rubber, (.58, .527, 1.375), (.58, .527, 1.433), .099)
    rod(amber, (.58, .527, 1.432), (.58, .527, 1.543), .079, .062)
    part("Tug", (7, 0, 0))


fuselage()
for side in sides:
    engine(side)
    wing(side)
    fin(side)
gear()
part("DeckJet")
director()
tug()
bpy.ops.wm.save_as_mainfile(filepath="models/source/DeckKit.blend", compress=True, copy=True)
bpy.ops.export_scene.gltf(filepath="models/deck_kit.glb", export_format="GLB", export_yup=True)

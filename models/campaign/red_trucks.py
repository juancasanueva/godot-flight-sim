"""The heavy trucks under the invader's launchers, radars and posts. Front bumper at y = 0, the rest behind it."""
from math import pi

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, box_ring
from red_parts import axle, bolted, cab, door, lamp, line, mirrors, mudguard, rails, raised, seam, wheel, whip


def tractor(v):
    """6x6 in the manner of the big tractors that pull the launchers: 9.2 m long, cab ahead of the front wheels."""
    w = v.burnt
    W, lean = 2.62, (1.95, .16)
    side = [(-.30, 1.22), (-.12, 1.94), (-.60, 2.78), (-.80, 2.86), (-2.36, 2.86), (-2.46, 2.76), (-2.46, 1.50),
            (-1.42, 1.50), (-1.34, 1.16)]
    cab(v, W, side, lean, [(-1.14, -.05, -1.04, -.05), (.05, 1.14, .05, 1.04)], (-.165, 2.04, -.535, 2.68),
        (-1.26, -.46, -1.26, -.66, 2.06, 2.66), (-1.36, -.32, 1.24, 2.76), .035)
    v.relief(seam(60, 60, 2280, 500, 60)+raised(300, 250, 1800, 26, 10, '#202020')+raised(300, 330, 1800, 26, 10, '#202020')
             + bolted(60, 60, 2280, 500, 380), (0, -.20, 1.60), -X, Vector((0, .24, 1)), (2.4, .62), .012, .14)
    v.box('deep', (0, -1.55, 2.89), (1.5, .9, .08), .03, 1, density=.6)
    # Bumper with its lamps in deep pockets, steps at its ends.
    v.prism('green', [(-.62, .80), (-.10, .74), (.0, .90), (.0, 1.20), (-.10, 1.27), (-.62, 1.27)], -1.375, 1.375, 'x',
            r=.025, n=1)
    v.relief(line((40, 60), (2660, 60), wide=22)+line((40, 330), (2660, 330), wide=22)+raised(1100, 130, 500, 110, 20,
            '#404040')
             + raised(90, 90, 520, 210, 30, '#2a2a2a')+raised(2090, 90, 520, 210, 30, '#2a2a2a'), (0, 0,
                     1.05), -X, Z, (2.7, .38), .02, .06)
    for s in v.pair('tractor lamps'):
        if not w:
            lamp(v, (.86, .015, 1.05), Y, .095)
            lamp(v, (1.12, .010, 1.05), Y, .062)
            v.box('amber', (1.33, -.012, 1.06), (.07, .05, .10), density=1.)
            v.tube('black', [(.52, -.02, .78), (.52, .05, .60), (.80, .05, .60), (.80, -.02, .78)], .02, 4, density=.5)
        v.box('green', (1.18, -.82, .74), (.30, .56, .05), .01, 1, density=.6) # Step below the door.
        v.box('under', (1.10, -.82, .96), (.10, .50, .40), density=.5)
    if not w:
        mirrors(v, 1.30, -.36, 2.35, .40)
        for x in (-.55, -.40, .0, .40, .55):
            v.box('amber', (x, -.84, 2.875), (.09, .05, .05), density=.8, twin='roof lamp')
        lamp(v, (.62, -1.0, 3.10), Vector((0, 1, -.1)), .10)
        v.tube('black', [(.62, -1.06, 2.86), (.62, -1.06, 3.02)], .02, 4, density=.4)
        whip(v, -1.05, -2.30, 2.86, 2.4)
    # Behind the cab: filters, spare wheel, lockers and tanks.
    rails(v, -.4, -9.0, .92, 1.20)
    v.box('green', (0, -2.95, 1.85), (2.30, .72, 1.05), .03, 1, cuts=None)
    v.relief(''.join(seam(40+i*720, 40, 660, 960, 40) for i in range(3))+bolted(40, 40, 2140, 960, 240),
            (0, -3.31, 1.85), X, Z, (2.22, 1.04), .012, .05)
    for s in SIDES:
        v.relief(raised(60, 60, 560, 880, 30, '#1a1a1a')+''.join(raised(70, 90+i*105, 540, 60, 8, '#a0a0a0')
                for i in range(8)),
                 (s*1.15, -2.95, 1.85), Y*s, Z, (.68, 1.0), .018, .05)
    if not w:
        for x in (.45, .92):
            v.lathe('deep', [(0, 0), (.21, .01), (.23, .05), (.23, .60), (.19, .66), (0, .67)], (x, -2.62, 2.60), -Y,
                    14, density=.8, twin='filter')
        wheel(v, 'baz', 1, 0, place=Matrix.Translation((-.80, -3.75, 1.98))@Matrix.Rotation(-pi/2, 4, 'Z'))
    for s in v.pair('tractor tanks'):
        v.box('green', (1.02, -3.75, 1.02), (.60, 1.35, .56), .05, 1)
        v.relief(''.join(raised(300+i*380, 0, 60, 560, 5, '#d0d0d0') for i in range(3))+seam(20, 20, 1310, 520),
                (1.32, -3.75, 1.02), Y, Z, (1.35, .56), .012, .05)
        v.box('under', (.86, -4.95, 1.02), (.70, .72, .44), .02, 1, density=.6)
        mudguard(v, .80, 1.36, -2.12, .74, .80, .10, .44, steps=5)
        v.sheet('green', [(-5.32, 1.05), (-5.44, 1.44), (-5.86, 1.56), (-8.16, 1.56), (-8.56, 1.44), (-8.72, 1.02)],
                .02, .74, 1.37, density=.8)
        v.box('rubber', (1.06, -8.78, .80), (.56, .015, .46), density=.6)
        v.box('red lens' if not w else 'void', (1.05, -9.0, 1.08), (.34, .05, .12), density=1.)
    v.box('green', (0, -8.98, 1.10), (2.5, .08, .22), .01, 1, density=.8)
    for k, y in enumerate((-2.12, -6.25, -7.76)):
        axle(v, y, .67, 1.0)
        for s in SIDES:
            wheel(v, 'baz', s*1.09, y, lost=(k, s) in ((1, 1), (2, 1)), turn=k*1.3+s)
    v.spot('soot', (1.2, -3.4, 2.4), .5, .7)


def crushed(p, back, sill, k=.32):
    """Roof of a cab that came down: for places ahead of back and above sill."""
    if p.y > back and p.z > sill:
        p = p+Vector((.10*(p.z-sill), -.10*(p.z-sill), -k*(p.z-sill)*(.8+.18*p.x)))
    return p


def wide_truck(v, end, wheels=True):
    """8x8 of 3 m width with a low cab ahead of its engine, for radars. end: y of the last cross member."""
    w = v.burnt
    W, lean = 3.02, (1.80, .11)
    side = [(-.14, .92), (.0, 1.12), (.0, 1.80), (-.24, 2.66), (-.42, 2.78), (-2.32, 2.78), (-2.32, 1.52),
            (-1.20, 1.52), (-1.02, .92)]
    cab(v, W, side, lean, [(-1.38, -.52, -1.30, -.50), (-.44, .44, -.42, .42), (.52, 1.38, .50, 1.30)],
            (-.012, 1.86, -.225, 2.58),
        (-1.02, -.34, -1.02, -.48, 1.92, 2.52), (-1.12, -.20, .98, 2.66))
    v.relief(line((60, 60), (2860, 60), wide=20)+raised(1060, 150, 800, 260, 20, '#8f8f8f')
            +''.join(raised(1100, 175+i*56, 720, 26, 8, '#181818') for i in range(4))
             + raised(190, 330, 420, 250, 40, '#303030')+raised(2310, 330, 420, 250, 40, '#303030')+bolted(60, 100,
                     2800, 520, 350), (0, 0, 1.46), -X, Z, (2.92, .66), .014)
    v.box('deep', (0, -.02, .98), (3.0, .22, .20), .03, 1, density=.8)
    # Engine cover behind the cab, louvres on both sides.
    v.prism('green', [(-1.50, 1.36), (1.50, 1.36), (1.50, 2.55), (1.24, 2.84), (-1.24, 2.84), (-1.50, 2.55)], -4.45,
            -2.40, 'y', r=.03, n=1)
    for s in SIDES:
        v.relief(door(60, 80, 900, 960)+raised(1080, 120, 840, 700, 20, '#5c5c5c')+''.join(raised(1100, 140+i*82, 800,
                44, 8, '#121212') for i in range(8)),
                 (s*1.50, -3.42, 1.95), Y*s, Z, (2.0, 1.14), .016)
    v.relief(seam(100, 100, 1100, 800, 60)+seam(1300, 100, 1100, 800, 60)+bolted(100, 100, 2300, 1600, 260)
             + ''.join(raised(200, 1050+i*90, 2100, 44, 10, '#1a1a1a') for i in range(7)), (0, -3.42, 2.84), X, Y, (2.5,
                     1.9), .014)
    if not w:
        for s in v.pair('wide lamps'):
            lamp(v, (1.09, .012, 1.44), Y, .10)
            lamp(v, (.86, .012, 1.44), Y, .06)
            v.box('amber', (1.36, .012, 1.44), (.10, .05, .10))
            v.tube('black', [(.34, .0, .90), (.34, .16, .86), (.34, .16, 1.02), (.34, .0, 1.04)], .024, 4, density=.5)
        mirrors(v, 1.48, -.20, 2.22, .42)
        v.tube('steel', [(-1.2, -2.6, 2.7), (-1.2, -2.6, 3.32), (-1.2, -2.86, 3.42)], .065, 7, bend=.12, steps=3, density=.6)
        lamp(v, (.85, -.75, 2.96), Vector((0, 1, -.05)), .10)
        v.box('deep', (-.4, -1.3, 2.81), (1.0, .8, .06), .02, 1, density=.6)
    rails(v, -.6, end, .905, 1.24, .48)
    for s in v.pair('wide tanks'):
        v.lathe('green', [(0, -.62), (.24, -.60), (.30, -.54), (.30, .54), (.24, .60), (0, .62)], (1.10, -5.62, .98), Y,
                12, density=.8)
        for y in (-5.95, -5.30)*(not w):
            v.lathe('steel', [(.302, -.03), (.312, -.03), (.312, .03), (.302, .03)], (1.10, y, .98), Y, 12, density=.5,
                    twin='strap')
        mudguard(v, 1.0, 1.50, -1.76, .72, .80, .03, .47, steps=6)
        v.sheet('green', [(-3.10, 1.18), (-3.30, 1.33), (-4.62, 1.33), (-4.80, 1.12)], .02, .98, 1.50, density=.8)
        v.box('under', (1.12, -2.88, 1.0), (.62, .52, .46), .02, 1, density=.6)
    for k, y in enumerate((-1.76, -3.96, -7.26, -9.46)):
        axle(v, y, .655, 1.05)
        for s in SIDES:
            wheel(v, 'mzkt', s*1.22, y, lost=(k, s) in ((0, 1), (2, -1)), turn=k*1.1+s)


def flat_truck(v, end, axles, width=2.5, high=2.98, kind='kamaz', deep=2.08):
    """8x8 with a cab over its front wheels. deep: length of the cab."""
    w = v.burnt
    lean = (1.90, .10)
    y0 = axles[0]
    side = [(-.02, 1.12), (.0, 1.90), (-.17, high-.20), (-.36, high), (-deep+.06, high), (-deep, high-.12),
            (-deep, 1.42), (y0+.60, 1.42), (y0+.72, 1.12)]
    top = high-.26
    cab(v, width, side, lean, [(-width/2+.12, width/2-.12, -width/2+.22, width/2-.22)], (-.012, 2.0, -.155, top),
        (-1.18, -.34, -1.18, -.42, 2.04, top), (-1.30, -.22, 1.46, high-.12))
    v.relief(raised(420, 60, 1360, 560, 30, '#8c8c8c')+''.join(raised(460, 90+i*76, 1280, 38, 8, '#101010')
            for i in range(7))+line((40, 20), (2160, 20), wide=18),
             (0, 0, 1.52), -X, Z, (2.2, .70), .018)
    v.prism('deep', [(-.56, .62), (.02, .58), (.07, .72), (.07, 1.06), (.0, 1.11), (-.56, 1.11)], -width/2-.02,
            width/2+.02, 'x', r=.025, n=1)
    v.relief(raised(140, 110, 480, 230, 30, '#262626')+raised(1880, 110, 480, 230, 30, '#262626')+raised(900, 120, 700,
            100, 10, '#303030'), (0, .07, .88), -X, Z, (2.5, .44), .016)
    for s in v.pair('flat step'):
        v.box('black', (width/2-.06, y0+.86, .66), (.26, .34, .04), density=.6)
        if not w:
            lamp(v, (.92, .078, .88), Y, .085)
            v.box('amber', (1.12, .075, .88), (.12, .04, .10))
    if not w:
        mirrors(v, width/2, -.24, 2.42, .44)
        for x in (-.7, -.2, .2, .7):
            v.box('amber', (x, -.46, high+.015), (.10, .05, .05), density=.8, twin='roof lamp')
    rails(v, -.5, end, .90, 1.18, .42)
    for k, y in enumerate(axles):
        axle(v, y, WHEEL[kind], 1.0)
        for s in SIDES:
            wheel(v, kind, s*1.02, y, lost=(k, s) in ((1, 1), (3, -1)), turn=k*1.7+s)
    for s in v.pair('flat guards'):
        mudguard(v, .82, 1.24, y0, .62, .74, .04, .46, steps=5, finish='black')
        middle = (axles[1]+axles[2])/2
        v.box('under', (.98, middle, .88), (.50, 1.05, .52), .03, 1, density=.7)
        v.box('rubber', (1.02, axles[-1]-.80, .72), (.44, .02, .46), density=.6)



def bonnet_truck(v, end):
    """6x6 of 2.5 m width with a long bonnet, the common lorry of the army. end: y of the last cross member."""
    w = v.burnt
    W, lean = 2.10, (1.90, .15)
    side = [(-1.98, 1.28), (-1.98, 1.90), (-2.21, 2.48), (-2.29, 2.60), (-2.44, 2.67), (-3.08, 2.67), (-3.22, 2.60),
            (-3.28, 2.46), (-3.28, 1.02), (-2.30, 1.02)]
    cab(v, W, side, lean, [(-.94, -.03, -.86, -.03), (.03, .94, .03, .86)], (-1.998, 1.97, -2.186, 2.45),
        (-3.0, -2.12, -3.0, -2.32, 1.95, 2.44), (-3.12, -2.02, 1.08, 2.54), .07)
    v.relief(seam(60, 60, 1860, 640, 60)+raised(1300, 120, 480, 90, 20, '#c8c8c8'), (0, -2.76, 2.66), X, Y, (1.98, .76),
            .010, .05)
    if not w:
        rings = [box_ring(*r, 3) for r in ((.50, 1.08, 1.60, -.30, .10), (.53, 1.06, 1.71, -.42, .14),
                (.56, 1.04, 1.80, -1.0, .15), (.74, 1.04, 1.93, -2.0, .16))]
        v.loft('green', rings)
        v.relief(''.join(raised(70+i*96, 40, 52, 380, 10, '#0b0b0b') for i in range(9))+raised(60, 450, 820, 26, 8,
                '#0b0b0b'), (0, -.30, 1.34), -X, Z, (.94, .50), .03, .06)
        v.relief(line((40, 300), (1560, 300), wide=14)+line((800, 0), (800, 600), wide=14), (0, -1.16, 1.80), Y, X,
                (1.6, .60), .010, .20)
        for s in SIDES:
            v.relief(''.join(raised(90+i*110, 60, 50, 170, 10, '#161616') for i in range(9)), (s*.58, -1.20, 1.56), Y*s,
                    Z, (1.10, .30), .014, .14)
        mirrors(v, 1.04, -2.06, 2.28, .38)
        for x in (-.3, 0, .3):
            v.box('amber', (x, -2.42, 2.685), (.10, .05, .05), density=.8, twin='roof lamp')
        # Air filter beside the windscreen.
        v.lathe('green', [(.09, 1.52), (.09, 1.72), (.18, 1.76), (.18, 2.05), (.21, 2.07), (.21, 2.13), (.10, 2.20),
                (0, 2.20)], (.94, -1.72, 0), Z, 14, density=.8)
        whip(v, -.98, -3.1, 2.60, 1.9)
    else: # The engine stands bare under its lid.
        v.box('green', (0, -.36, 1.34), (1.02, .08, .54), density=.9)
        v.box('steel', (0, -1.20, 1.32), (.50, 1.25, .46), density=.8)
        for s in SIDES:
            v.box('steel', (s*.27, -1.15, 1.58), (.24, 1.05, .22), density=.7, place=Matrix.Translation((0, 0, 0)))
        v.box('under', (0, -1.05, 1.76), (.26, .60, .14), density=.7)
        v.box('green', (.06, -.72, .0), (1.22, 1.45, .035), density=.9, place=Matrix.Translation((0, -1.92, 1.92))
                @Matrix.Rotation(.52, 4, 'X')@Matrix.Translation((0, 1.45, 0)))
        v.box('green', (0, -1.98, 1.42), (1.40, .04, .84), density=.8)
    # Wings, lamps, bumper with the silencer below it.
    for s in v.pair('bonnet wings'):
        v.sheet('green', [(-.32, 1.12), (-.40, 1.38), (-.60, 1.50), (-1.78, 1.52), (-2.04, 1.36), (-2.22, 1.06),
                (-2.24, .84)], .025, .52, 1.24, density=.9)
        v.prism('green', [(-.40, 1.06), (-.40, 1.37), (-.60, 1.485), (-.86, 1.49), (-.74, 1.24)], .56, 1.22, 'x', density=.8)
        v.box('under', (1.02, -2.66, .74), (.34, .84, .05), density=.6)
        v.box('under', (1.02, -2.66, .92), (.10, .60, .32), density=.5)
        if not w:
            lamp(v, (.90, -.332, 1.235), Y, .115)
            v.box('amber', (1.13, -.345, 1.25), (.10, .05, .08))
            v.tube('black', [(.98, -.02, .98), (.98, .10, .98), (.98, .10, .86), (.98, -.02, .86)], .02, 4, density=.5)
        for y in (-4.16,):
            v.box('green', (1.0, y, .92), (.44, .92, .46), .04, 1)
            v.relief(''.join(raised(170+i*240, 0, 50, 460, 5, '#d0d0d0') for i in range(3)), (1.22, y, .92), Y, Z,
                    (.92, .46), .012, .04)
        v.box('rubber', (1.0, -7.06, .74), (.44, .02, .44), density=.6)
        v.box('red lens', (1.02, end-.055, 1.10), (.30, .04, .11))
    v.box('deep', (0, -.06, .88), (2.46, .12, .25), .015, 1)
    v.lathe('steel', [(0, -.66), (.10, -.64), (.12, -.58), (.12, .58), (.10, .64), (0, .66)], (.12, -.40, .60), X, 10,
            density=.8)
    v.box('green', (0, end, 1.10), (2.42, .07, .20), .01, 1, density=.8)
    rails(v, -.35, end, .92, 1.18, .42)
    for k, y in enumerate((-1.30, -4.82, -6.22)):
        axle(v, y, .625, .95)
        for s in SIDES:
            wheel(v, 'ural', s*1.0, y, lost=(k, s) in ((0, -1), (2, 1)), turn=k*1.3+s)


WHEEL = {'kamaz': .625, 'ural': .625}

"""Tank: reactive armour on hull and turret, cages at the rear, a gun of 125 mm."""
from math import radians

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import bolted, bolts, door, hatch, lamp, line, number, raised, seam, tracks, whip


def tiles(w, h, columns, rows, gap=26):
    """Blocks of reactive armour, each with its lid and four bolts."""
    out, a, b = '', w/columns, h/rows
    for i in range(columns):
        for j in range(rows):
            x, y = i*a+gap/2, j*b+gap/2
            out += raised(x, y, a-gap, b-gap, 14, '#b0b0b0')+bolts([(x+k*(a-gap), y+q*(b-gap)) for k in (.14, .86)
                    for q in (.16, .84)], 11)
    grid = ''.join(line((i*a, 0), (i*a, h), wide=gap) for i in range(1, columns))+''.join(line((0, j*b), (w, j*b),
            wide=gap) for j in range(1, rows))
    return grid+out


def gun(v, line_, bands=(), finish='green'):
    """A barrel along +y from its cradle. bands: places of the straps round its sleeve."""
    v.lathe(finish, line_, axis=Y, n=14, density=1.)
    for y, r in bands:
        v.lathe('deep', [(r, y-.03), (r+.008, y-.03), (r+.008, y+.03), (r, y+.03)], axis=Y, n=14, density=.7,
                twin=f'gun band {r}')


def tank_hull(v, wreck):
    v.hull('under', [(s*1.03, y, z) for s in SIDES for y, z in ((2.95, .90), (2.55, .47), (-2.95, .47), (-3.24, .80),
            (-3.24, 1.08), (2.4, 1.10))], density=.6)
    v.hull('green', [(s*1.70, y, z) for s in SIDES for y, z in ((1.98, 1.06), (1.72, 1.30), (-3.10, 1.30),
            (-3.20, 1.22), (-3.20, 1.06))])
    v.hull('green', [(s*1.045, y, z) for s in SIDES for y, z in ((3.32, .90), (3.28, .98), (1.98, 1.33), (1.80, 1.33),
            (1.80, .60), (2.86, .50))])
    slope = Vector((0, -1.30, .35)).normalized()
    v.relief(raised(780, 940, 520, 330, 60, '#b0b0b0')+seam(780, 940, 520, 330, 60)+raised(880, 890, 320, 70, 20,
            '#d0d0d0')+bolted(40, 40, 2000, 1260, 260),
             (0, 2.63, 1.155), -X, slope, (2.08, 1.35), .016, .10)
    for k in range(2): # Reactive armour on the sloping bow.
        for s in v.pair(f'bow armour {k}'):
            if wreck and (k, s) in ((0, 1), (1, -1)):
                continue
            at = Vector((s*.53, 3.0-k*.46, 1.0775+k*.124))
            with v.placed(Matrix.Translation((.53, at.y, at.z))@Matrix.Rotation(radians(-15.1), 4, 'X')):
                v.box('green', (0, 0, .035), (.98, .42, .09), .012, 1)
                v.relief(tiles(980, 420, 4, 1), (0, 0, .08), -X, -Y, (.98, .42), .014, .03)
    # Deck: driver's hatch, turret ring, engine with its grilles.
    v.relief(hatch(1000, 210, 200)+raised(820, 40, 360, 60, 10, '#202020'), (0, 1.80, 1.33), X, Y, (2.0, .42), .016, .04)
    v.relief(''.join(raised(140+i*790, 60, 700, 620, 20, '#4a4a4a')+''.join(raised(160+i*790, 90+k*72, 660, 38, 6,
            '#121212') for k in range(8)) for i in range(4))
             + seam(140, 760, 1500, 640, 40)+seam(1740, 760, 1480, 640, 40)+bolted(140, 760, 3080, 640, 260), (0, -2.35,
                     1.30), X, Y, (3.36, 1.46), .016, .04)
    v.relief(door(140, 40, 900, 330)+seam(1130, 40, 800, 330)+bolted(60, 30, 1960, 360, 220), (0, -3.24, .88), X, Z,
            (2.06, .40), .014, .06)
    for s in v.pair('tank hull'):
        # Stowage and fuel over the tracks.
        v.box('green', (1.42, 1.02, 1.37), (.50, .92, .15), .02, 1)
        v.box('green', (1.42, -.35, 1.375), (.50, 1.62, .16), .02, 1)
        v.relief(door(30, 30, 760, 440)+door(830, 30, 760, 440, -1), (1.42, -.35, 1.455), Y, -X, (1.62, .50), .012, .03)
        v.sheet('green', [(1.96, 1.18), (2.75, 1.13), (3.22, .98), (3.38, .74)], .02, 1.05, 1.70, density=.8)
        v.box('rubber', (1.38, 3.40, .60), (.60, .02, .32), density=.6)
        v.sheet('green', [(-3.18, 1.20), (-3.42, 1.12), (-3.52, .86)], .02, 1.05, 1.70, density=.8)
        v.tube('steel', [(.64, 3.20, .72), (.64, 3.36, .72), (.64, 3.36, .86), (.64, 3.26, .90)], .032, 5, density=.7)
        v.box('red lens', (1.50, -3.235, 1.22), (.16, .05, .08))
        if not wreck:
            lamp(v, (.86, 2.52, 1.31), Vector((0, 1, .05)), .09)
            v.tube('black', [(.72, 2.42, 1.22), (.72, 2.62, 1.40), (1.0, 2.62, 1.40), (1.0, 2.42, 1.22)], .012, 4,
                    density=.5)
    for s in v.pair('tank skirts'):
        for i, y in enumerate((1.72, .93, .14)): # Thick blocks ahead, rubber behind, a cage beside the engine.
            if wreck and (s, i) in ((1, 0), (1, 2), (-1, 1)):
                continue
            v.box('green', (1.79, y, .96), (.13, .76, .56), .015, 1, twin='skirt block')
            v.relief(tiles(760, 560, 2, 2), (1.855, y, .96), Y, Z, (.76, .56), .014, .03)
        if wreck and s > 0:
            continue
        v.box('rubber', (1.735, -1.65, 1.0), (.025, 2.76, .50), density=.7)
        v.relief(''.join(line((i*690, 0), (i*690, 500), wide=20) for i in range(1, 4)), (1.75, -1.65, 1.0), Y, Z,
                (2.76, .50), .012, .02)
        v.box('slats', (1.84, -2.42, 1.14), (.035, 1.42, .62), density=.9)
        for y in (-3.12, -2.42, -1.72):
            v.box('green', (1.835, y, 1.14), (.06, .035, .66), density=.7, twin='cage bar')
    # Drums of fuel and the log for soft ground; exhaust on the left.
    if not wreck:
        for s in SIDES:
            v.lathe('green', [(0, -.52), (.25, -.51), (.27, -.48), (.27, -.20), (.285, -.18), (.285, -.14), (.27, -.12),
                    (.27, .12), (.285, .14), (.285, .18), (.27, .20), (.27, .48), (.25, .51), (0, .52)],
                    (s*.66, -3.60, 1.24), X, 14, density=.8, twin='drum')
    v.tube('wood', [(-1.35, -3.42, .84), (1.35, -3.42, .84)], .11, 7, density=.8)
    v.box('scorched', (-1.77, -1.35, 1.20), (.16, .52, .16), density=.8)


def tank_turret(v, wreck, lift=4):
    """Low dome under wedges of reactive armour. The pivot stands at y = .15."""
    y, ring = .15, 1.30
    with v.placed(Matrix.Translation((0, y, 0))):
        v.lathe('under', [(1.12, ring+.015), (1.12, 1.40), (0, 1.40)], n=20, axis=Z, density=.6)
        low = [(1.05, .95), (1.28, .20), (1.20, -.85), (.78, -1.28)]
        top = [(.62, .78), (.92, .10), (.92, -.85), (.62, -1.22)]
        v.hull('green', [(s*a, b, z) for s in SIDES for ring_, z in ((low, 1.38), ([(a*.98, b) for a, b in low], 1.68),
                (top, 2.02)) for a, b in ring_], r=.02)
        v.relief(tiles(1100, 620, 4, 2)+bolted(60, 700, 980, 1180, 220)+seam(200, 1300, 700, 420, 30), (0, -.20, 2.02),
                X, Y, (1.10, 1.95), .014, .03)
        for s in v.pair(f'wedges {wreck}'):
            if wreck and s < 0:
                continue
            v.hull('green', [(.27, 1.62, 1.66), (.27, 1.54, 1.48), (.27, .80, 1.44), (.27, .92, 2.03),
                    (1.30, 1.05, 1.64), (1.34, .92, 1.46), (1.10, .48, 2.03),
                             (1.56, .22, 1.64), (1.54, .12, 1.46), (1.28, .02, 2.03), (1.10, -.1, 1.5)], r=.015)
            a, b = Vector((1.03, -.57, -.02)).normalized(), Vector((-.10, -.66, .37)).normalized()
            v.relief(tiles(1180, 560, 5, 1), (.72, 1.02, 1.87), -a, b, (1.18, .60), .014, .16)
            for i in range(4): # Smoke.
                v.tube('deep', [(1.18, -.42-i*.17, 1.98), (1.36, -.36-i*.17, 2.17)], .046, 7, density=.7)
        for s in SIDES[wreck:]: # Not mirrored copies: they carry the number.
            v.box('green', (s*1.32, -.52, 1.72), (.20, .96, .46), .015, 1)
            v.relief(seam(40, 40, 880, 380, 30)+bolted(40, 40, 880, 380, 220), (s*1.42, -.52, 1.72), Y*s, Z, (.96, .46),
                    .014, .03)
        # Bustle with its cage.
        v.box('green', (0, -1.58, 1.73), (1.86, .70, .56), .025, 1)
        v.relief(door(60, 60, 820, 440)+door(980, 60, 820, 440, -1), (0, -1.93, 1.73), X, Z, (1.86, .56), .014, .03)
        v.relief(seam(60, 60, 840, 580)+seam(960, 60, 840, 580)+bolted(60, 60, 1740, 580, 220), (0, -1.58, 2.01), X, Y,
                (1.86, .70), .012, .03)
        if not wreck:
            v.box('slats', (0, -2.12, 1.70), (2.30, .03, .60), density=.9)
            for s in SIDES:
                v.box('slats', (s*1.16, -1.70, 1.70), (.03, .87, .60), density=.9)
                for q in (-2.13, -1.27):
                    v.box('green', (s*1.165, q, 1.70), (.05, .05, .64), density=.7, twin='basket post')
            v.tube('green', [(-1.0, -2.24, 1.62), (1.0, -2.24, 1.62)], .10, 8, density=.8) # Snorkel.
        # Hatches, sights, machine gun.
        v.lathe('green', [(.40, 1.98), (.40, 2.10), (.33, 2.17), (0, 2.19)], (.50, -.30, 0), Z, 16)
        v.lathe('green', [(.33, 1.98), (.33, 2.07), (.28, 2.10), (0, 2.11)], (-.50, -.28, 0), Z, 14)
        v.box('green', (-.50, .55, 2.12), (.36, .46, .26), .02, 1)
        v.box('green', (.62, .52, 2.06), (.26, .30, .14), .015, 1)
        if not wreck:
            v.box('glass', (-.50, .785, 2.14), (.24, .012, .14))
            v.lathe('green', [(.13, 2.0), (.13, 2.24), (.17, 2.27), (.17, 2.50), (.12, 2.56), (0, 2.57)],
                    (.12, -.78, 0), Z, 10)
            v.box('glass', (.12, -.606, 2.39), (.16, .012, .13))
            with v.placed(turned((.50, -.12, 2.36), radians(6))):
                v.box('gun', (0, .02, 0), (.12, .50, .15), .01, 1)
                v.lathe('gun', [(.032, .26), (.032, .62), (.022, .64), (.022, 1.20), (.034, 1.22), (.034, 1.30),
                        (0, 1.30)], axis=Y, n=7, density=.9)
                v.box('green', (.14, .06, -.02), (.14, .28, .20), .01, 1)
            v.tube('green', [(.50, -.22, 2.14), (.50, -.12, 2.32)], .06, 6, density=.7)
            whip(v, -.72, -1.18, 2.02, 2.3)
            whip(v, .74, -1.18, 2.02, 2.3)
            v.tube('black', [(-.1, -1.18, 2.0), (-.1, -1.18, 2.52)], .016, 5, density=.6)
        with v.placed(turned((0, 1.05, 1.72), radians(lift))):
            v.box('green', (0, .30, 0), (.46, .56, .40), .05, 1)
            gun(v, [(.165, .50), (.165, .80), (.110, .88), (.106, 2.10), (.140, 2.16), (.140, 2.74), (.106, 2.80),
                    (.100, 4.72), (.116, 4.76), (.116, 4.96), (.062, 4.96), (.062, 4.80), (0, 4.80)],
                ((1.45, .108), (3.35, .105), (4.05, .103)))
        if not wreck:
            v.spot('soot', (0, 6.0, 2.05), .5, .8)


def tank(v, wreck=False):
    if wreck:
        dent = crumple(.075, 1.3, 61)
        v.model('TankWreck', 0, True, lambda p: p+dent(p)*min(1, p.z)-Vector((0, 0, .07*min(1, p.z))))
    else:
        v.model('Tank', 0)
    v.centre(v.now['name'], -3.55, 3.40)
    tank_hull(v, wreck)
    tracks(v, 'tank', 1.38, .56, [2.05, 1.10, .15, -.68, -1.51, -2.34], .375, (-3.0, .70, .31), (2.84, .66, .27),
            lost=1 if wreck else None)
    if not wreck:
        v.child('TankTurret', (0, .15, 1.30), 'Tank')
        tank_turret(v, False)
        number(v, '417', (1.42, -.37, 1.74), Y, Z, (.42, .21), .06)
        number(v, '417', (-1.42, -.37, 1.74), -Y, Z, (.42, .21), .06)
        return
    # The ammunition went up and threw the turret beside the hull, where it lies on its roof.
    with v.straight():
        v.lathe('void', [(1.06, 1.31), (0, 1.31)], (0, .15, 0), Z, 20)
        v.lathe('scorched', [(1.24, 1.26), (1.20, 1.38), (1.10, 1.38), (1.06, 1.26)], (0, .15, 0), Z, 20)
        with v.placed(Matrix.Translation((3.25, -1.0, .90))@Matrix.Rotation(radians(-38), 4, 'Z')
                @Matrix.Rotation(radians(169), 4, 'Y')@Matrix.Rotation(radians(3), 4, 'X')@Matrix.Translation((0, 0,
                -1.40))):
            tank_turret(v, True, 1.5)
            v.lathe('void', [(0, 1.315), (1.12, 1.315)], (0, .15, 0), Z, 20)
    v.gash((-1.70, .60, 1.18), -X, .26, 3)
    v.gash((.35, -2.3, 1.30), Z, .55, 6)
    v.box('burnt', (-.35, 1.95, 1.50), (.44, .05, .40), place=None) # The driver's hatch stands open.
    v.spot('ash', (0, .15, 1.4), 1.6, .95)
    v.spot('ash', (0, -2.6, 1.35), 1.2, .8)
    v.spot('soot', (0, 2.6, 1.2), 1.2, .7)
    v.spot('ash', (3.25, -1.0, .9), 1.0, .6)


VEHICLES = (('Tank', tank),)

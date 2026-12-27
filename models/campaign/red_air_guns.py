"""PointDefence and Flak: guns and small missiles against what flies low."""
from math import cos, radians, sin, tau

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import (bolted, bolts, door, hatch, jack, ladder, lamp, line, number, raised, ribs, seam, star, tracks, whip)
from red_trucks import crushed, flat_truck


def barrel(v, y, long, r, finish='gun', key='barrel'):
    """A thin gun barrel along +y with its muzzle."""
    with v.twinned(key):
        v.lathe(finish, [(r*1.45, y), (r*1.35, y+long*.28), (r, y+long*.30), (r*.85, y+long*.88), (r*1.5, y+long*.90),
                (r*1.6, y+long), (r*.8, y+long), (r*.7, y+long*.95), (0, y+long*.95)],
                axis=Y, n=7, density=.9)


def point_turret(v, wreck, lift=9):
    """Pivot at y = -6.5. Drum of the tracking radar in the middle, guns beside it, tubes outside, search radar behind."""
    y = -6.5
    at = Matrix.Translation((0, y, 0))
    with v.placed(at):
        if not wreck:
            v.lathe('green', [(1.02, 2.56), (1.02, 2.70), (.88, 2.76), (.88, 2.90), (0, 2.90)], axis=Z, n=22, density=.8)
        v.hull('green', [(s*a, b, c) for s in SIDES for a, b, c in ((.70, .95, 2.90), (.74, -1.45, 2.90),
                (.74, -1.45, 3.62), (.62, -1.10, 4.02), (.62, .20, 4.02), (.70, .78, 3.45))], r=.025)
        for s in SIDES:
            v.relief(door(120, 90, 760, 620)+seam(980, 90, 900, 620, 40)+bolted(980, 90, 900, 620, 200),
                    (s*.72, -.45, 3.38), Y*s, Z, (2.0, .80), .014, .12)
        v.relief(hatch(560, 420, 270)+seam(150, 760, 900, 420, 30), (0, -.45, 4.02), X, Y, (1.2, 1.3), .014)
        if not wreck:
            way = Vector((0, 1, .16)).normalized()
            v.lathe('green', [(0, -.55), (.42, -.50), (.60, -.20), (.70, .16), (.72, .52), (.69, .56)], (0, 1.10, 3.50),
                    way, 24)
            v.lathe('ochre', [(.69, .56), (.45, .605), (0, .635)], (0, 1.10, 3.50), way, 24)
            v.relief(bolts([(750+700*cos(tau*i/24), 750+700*sin(tau*i/24)) for i in range(24)], 15),
                    Vector((0, 1.10, 3.50))+way*.56, -X, Vector((0, -.16, 1)), (1.5, 1.5), .010, .10)
            v.lathe('green', [(0, 4.02), (.17, 4.02), (.17, 4.18), (.24, 4.22), (.24, 4.52), (.18, 4.58), (0, 4.60)],
                    (.36, .02, 0), Z, 12)
            v.box('glass', (.36, .262, 4.38), (.24, .02, .20))
        # Arms and their loads.
        for s in v.pair(f'pantsir arm {wreck}'):
            if wreck and s < 0:
                continue
            v.box('green', (.92, -.55, 3.42), (.50, .62, .56), .04, 1)
            with v.placed(turned((0, -.55, 3.42), radians(lift if not wreck else -14))):
                v.box('green', (1.04, -.42, .10), (.34, 1.62, .42), .03, 1) # Gun housing.
                v.relief(seam(60, 60, 1440, 300, 30)+bolted(60, 60, 1440, 300, 240), (1.21, -.42, .10), Y, Z,
                        (1.56, .42), .012)
                for x in (-.075, .075):
                    with v.placed(Matrix.Translation((1.04+x, 0, .10))):
                        barrel(v, .38, 2.55, .036, key='gun 30')
                v.box('deep', (1.04, 1.45, .10), (.26, .09, .13), density=.7)
                v.box('green', (1.55, -.62, .20), (.62, 1.05, .92), .04, 1) # Tail box of the tubes.
                v.relief(seam(50, 50, 950, 820, 30)+ribs(1050, 920, 4, 40), (1.86, -.62, .20), Y, Z, (1.05, .92), .012)
                for i in range(3):
                    for j in range(2):
                        if wreck and (i, j) in ((0, 1), (2, 0), (1, 1)):
                            continue
                        with v.placed(Matrix.Translation((1.42+j*.27, -.10, -.09+i*.285))), v.twinned('short tube'):
                            v.lathe('grey', [(0, 0)]*v.burnt+[(.105, 0), (.105, 2.30), (.122, 2.32), (.122, 2.42),
                                    (.09, 2.42), (.075, 2.37), (0, 2.37)], axis=Y, n=9, density=.9)
                if not wreck:
                    for b in (.62, 1.55):
                        v.box('deep', (1.555, b, .195), (.60, .06, .86), .01, 1, density=.7)
        if wreck:
            return
        # Search radar on its folding post.
        v.box('green', (0, -1.55, 3.95), (.62, .42, 1.10), .04, 1)
        v.tube('green', [(-.42, -1.50, 4.45), (.42, -1.50, 4.45)], .11, 8, density=.7)
        with v.placed(turned((0, -1.42, 4.55), radians(8))):
            v.box('green', (0, -.10, .52), (1.66, .24, .98), .05, 1)
            v.box('array', (0, .035, .52), (1.54, .04, .86))
            v.relief(ribs(1600, 950, 5, 60)+bolted(60, 60, 1480, 830, 240), (0, -.22, .52), X, Z, (1.6, .95), .016)
        for s in v.pair('smoke'):
            for i in range(3):
                v.tube('deep', [(.66, -1.0+i*.17, 3.78), (.86, -.95+i*.17, 4.02)], .05, 6, density=.7)
        whip(v, -.55, -1.25, 4.0, 2.0)


def point_defence(v, wreck=False):
    if wreck:
        dent = crumple(.09, 1.3, 31)
        v.model('PointDefenceWreck', 0, True, lambda p: crushed(p+dent(p)*min(1, p.z), -2.25, 2.0,
                .42)-Vector((0, 0, min(p.z*.5, .26)+.18*min(1, p.z)*max(0, 1-abs(p.y+5)/3))))
    else:
        v.model('PointDefence', 1)
    v.centre(v.now['name'], -10.1, .07)
    flat_truck(v, -9.9, (-1.38, -3.40, -7.05, -8.50), 2.50, 3.0, 'kamaz', 2.08)
    # Cabin of the crew, platform with its coolers, box at the end.
    if wreck:
        v.box('green', (0, -3.62, 2.20), (2.48, 2.45, 1.55))
        v.gash((1.25, -3.6, 2.3), X, .55, 3)
        v.gash((.1, -3.6, 2.98), Z, .5, 5)
    else:
        v.box('green', (0, -3.62, 2.33), (2.50, 2.45, 1.80), .05, 1)
        for s in SIDES:
            v.relief(door(1380 if s > 0 else 200, 120, 860, 1560, s)+raised(260 if s > 0 else 1300, 300, 860, 1200, 20,
                    '#666666')
                     + ''.join(raised(290 if s > 0 else 1330, 330+i*90, 800, 48, 6, '#121212')
                             for i in range(12))+bolted(40, 40, 2370, 1720, 290),
                     (s*1.25, -3.62, 2.33), Y*s, Z, (2.45, 1.80), .016)
        v.relief(hatch(700, 700, 300)+hatch(1750, 700, 300)+seam(200, 1250, 2050, 900, 40)+bolted(60, 60, 2370, 2320,
                300), (0, -3.62, 3.23), X, Y, (2.5, 2.45), .014)
        ladder(v, 1.25, -3.05, .55, 1.55, .5, X, 4)
    v.box('green', (0, -7.42, 1.95), (2.40, 5.05, .98), .04, 1)
    for s in v.pair('coolers'):
        v.box('mesh', (1.235, -6.30, 1.98), (.07, 2.60, .84), density=.9)
        for y in (-7.62, -6.75, -5.88, -4.98):
            v.box('green', (1.28, y, 1.98), (.05, .06, .94), density=.7, twin='cage post')
        for z in (1.53, 2.44):
            v.box('green', (1.284, -6.30, z), (.05, 2.72, .056), density=.7, twin='cage rail')
        v.relief(door(60, 80, 900, 800)+door(1000, 80, 800, 800, -1), (1.20, -8.85, 1.95), Y, Z, (1.9, .96), .014)
    v.relief(''.join(seam(80+i*760, 80, 720, 820, 40) for i in range(3))+bolted(40, 40, 2320, 900, 260),
            (0, -9.945, 1.95), X, Z, (2.4, .98), .014)
    v.relief(seam(100, 100, 2200, 1500, 50)+bolted(100, 100, 2200, 1500, 280), (0, -9.0, 2.44), X, Y, (2.4, 1.8), .014)
    v.box('black', (0, -10.05, .92), (2.3, .10, .16), density=.6)
    for s in v.pair('point lamps'):
        v.box('red lens', (.92, -10.11, .92), (.36, .03, .11))
    if wreck:
        with v.placed(Matrix.Translation((-.25, 0, -.45))@Matrix.Translation((0, -6.5, 2.6))
                @Matrix.Rotation(radians(-13), 4, 'Y')@Matrix.Rotation(radians(28), 4, 'Z')@Matrix.Translation((0, 6.5,
                -2.6))):
            point_turret(v, True)
        v.gash((0, -8.9, 2.46), Z, .55, 7)
        with v.straight(): # The arm that was torn off lies on the ground.
            for i, (x, yy, a) in enumerate(((-2.2, -6.2, .4), (-2.5, -5.4, .9), (-2.0, -7.6, -.3))):
                with v.placed(Matrix.Translation((x, yy, .12+.02*i))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(.3*i, 4,
                        'Y')), v.twinned('short tube'):
                    v.lathe('grey', [(0, 0)]*v.burnt+[(.105, 0), (.105, 2.30), (.122, 2.32), (.122, 2.42), (.09, 2.42),
                            (.075, 2.37), (0, 2.37)], axis=Y, n=9, density=.9)
            v.box('burnt', (-2.1, -4.4, .30), (1.55, .24, .95), place=Matrix.Rotation(0, 4, 'Z'))
        v.spot('ash', (0, -6.5, 2.7), 1.4, .9)
        v.spot('soot', (0, -1.0, 2.2), 1.3, .9)
        v.spot('ash', (0, -3.6, 3.0), 1.1, .8)
        return
    for x, y in ((1.12, -4.96), (-1.12, -4.96), (1.12, -9.45), (-1.12, -9.45)):
        jack(v, x, y, 1.48, .075)
    ladder(v, -.85, -9.95, .75, 2.75, .44, -Y, 6)
    number(v, '126', (1.25, -4.30, 3.08), Y, Z, (.42, .21))
    number(v, '126', (-1.25, -4.30, 3.08), -Y, Z, (.42, .21))
    v.draw(star(280), (1.25, -1.72, 2.35), Y, Z, (.28, .28), .10)
    v.child('PointDefenceTurret', (0, -6.5, 2.56), 'PointDefence')
    point_turret(v, False)


# -- the tracked guns -------------------------------------------------------------------------------

def flak_hull(v, wreck):
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in ((1.47, 2.62, 1.02), (1.47, -3.10, 1.02),
            (1.47, 2.40, 1.36), (1.42, 1.95, 1.80), (1.42, -2.95, 1.82), (1.47, -3.10, 1.50))])
    v.hull('under', [(s*.99, y, z) for s in SIDES for y, z in ((3.10, .82), (2.55, .42), (-2.95, .42), (-3.22, .80),
            (-3.15, 1.1), (2.6, 1.1))], density=.6)
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in ((1.02, 3.22, .84), (1.02, 3.10, 1.00),
            (.98, 1.92, 1.74), (.98, 1.90, 1.0), (1.02, 3.05, .72))])
    v.relief(hatch(1420, 480, 280)+door(260, 200, 720, 520)+bolted(60, 60, 1880, 1240, 230)+line((60, 900), (1940, 900),
            wide=24)+raised(700, 1000, 600, 180, 20, '#b8b8b8'),
             (0, 2.52, 1.38), -X, Vector((0, -1.17, .74)), (2.0, 1.36), .016, .12)
    for s in SIDES:
        v.relief(door(4080, 110, 620, 520, -1)+door(2960, 110, 560, 480, -1)+raised(2100, 200, 420, 240, 20, '#d0d0d0')
                +line((40, 60), (5360, 60), wide=16)+hatch(1300, 380, 210)
                 + door(240, 110, 700, 520), (s*1.45, -.40, 1.42), Y*s, Z, (5.4, .78), .014, .10)
    v.relief(''.join(raised(200+i*720, 100, 640, 900, 20, '#5a5a5a')+''.join(raised(220+i*720, 130+k*92, 600, 46, 6,
            '#121212') for k in range(9)) for i in range(3)),
             (0, -2.42, 1.82), X, Y, (2.5, 1.1), .014)
    v.relief(door(150, 60, 700, 500)+door(1000, 60, 1000, 500, -1)+bolted(60, 40, 2700, 560, 260), (0, -3.10, 1.34), X,
            Z, (2.84, .62), .014, .10)
    for s in v.pair('flak hull'):
        v.box('under', (1.265, -.25, 1.005), (.41, 5.8, .035), density=.6)
        v.sheet('green', [(2.55, 1.02), (2.95, .98), (3.16, .80)], .018, 1.04, 1.48, density=.8)
        v.sheet('green', [(-3.05, 1.02), (-3.32, .98), (-3.48, .80)], .018, 1.04, 1.48, density=.8)
        # Housing of the headlamp.
        v.hull('green', [(a, y, z) for a in (.99, 1.42) for y, z in ((2.55, 1.10), (2.72, 1.14), (2.66, 1.50),
                (2.05, 1.72), (2.05, 1.15))])
        v.tube('steel', [(.58, 3.18, .62), (.58, 3.32, .62), (.58, 3.32, .76), (.58, 3.20, .80)], .03, 5, density=.7)
        v.box('red lens', (1.36, -3.115, 1.40), (.14, .04, .08))
        if not wreck:
            lamp(v, (1.21, 2.70, 1.31), Y, .115)
    v.tube('wood', [(-1.42, -3.30, 1.10), (1.42, -3.30, 1.10)], .10, 7, density=.8)


def flak_turret(v, wreck, lift=24):
    """Low and wide; four barrels in a slot, a round dish behind. Pivot at y = -.35."""
    y = -.35
    with v.placed(Matrix.Translation((0, y, 0))):
        plan = [(.62, 1.62), (1.18, 1.30), (1.40, .50), (1.42, -.70), (1.15, -1.72), (.60, -2.05)]
        def rim(k, z, cut=0):
            return [(s*a*k, b*k-cut, z) for s in SIDES for a, b in plan]
        v.hull('green', rim(.90, 1.88)+rim(1., 2.10)+rim(.98, 2.30)+rim(.80, 2.58), r=.02)
        for s in SIDES: # Ribbed housings of the ammunition, no mirrored copies: the number runs over them.
            v.hull('green', [(s*x, y, z) for x, y, z in ((1.30, 1.05, 2.12), (1.47, .55, 2.12), (1.50, -.85, 2.12),
                (1.30, -1.35, 2.12), (1.26, .95, 2.34), (1.36, .5, 2.38), (1.38, -.8, 2.38), (1.24, -1.2, 2.34))], r=.02)
            v.box('green', (s*.72, .62, 2.62), (.62, 1.05, .10), .02, 1)
        v.relief(ribs(2000, 260, 9, 60), (1.45, -.15, 2.22), Y, Z, (2.0, .26), .02, .14)
        v.relief(ribs(2000, 260, 9, 60), (-1.45, -.15, 2.22), -Y, Z, (2.0, .26), .02, .14)
        v.relief(hatch(560, 1500, 290)+hatch(1560, 1350, 250)+seam(400, 2050, 1350, 800, 50)+bolted(400, 2050, 1350,
                800, 220)
                 + ''.join(raised(700, 2150+i*90, 760, 46, 8, '#141414') for i in range(6)), (0, -.35,
                         2.58), X, Y, (2.1, 3.3), .016)
        v.lathe('green', [(.30, 2.56), (.30, 2.70), (.22, 2.78), (0, 2.80)], (-.62, -.20, 0), Z, 14)
        # Cradle and barrels.
        v.box('black', (0, 1.42, 2.30), (.98, .30, .56), density=.8)
        with v.placed(turned((0, 1.05, 2.32), radians(lift if not wreck else -9))):
            v.box('gun', (0, .22, .0), (.80, .80, .40), .03, 1)
            for k, (x, z) in enumerate(((-.24, .14), (.24, .14), (-.24, -.14), (.24, -.14))):
                if wreck and k == 1:
                    continue
                with v.placed(Matrix.Translation((x, 0, z))@(Matrix.Rotation(radians(-5*k), 4, 'X') if wreck else Matrix())):
                    barrel(v, .5, 1.95, .046, key='gun 23')
            v.box('gun', (0, 1.02, 0), (.62, .07, .42), .01, 1, density=.8)
        if wreck:
            return
        # Dish of the radar on its arm.
        v.lathe('green', [(.34, 2.56), (.34, 2.66), (.20, 2.72), (.20, 2.92), (0, 2.92)], (0, -1.42, 0), Z, 12)
        v.box('green', (0, -1.44, 3.02), (.42, .26, .36), .03, 1)
        with v.placed(turned((0, -1.30, 3.22), radians(8))):
            v.lathe('green', [(0, -.16), (.26, -.14), (.44, -.02), (.52, .16), (.52, .24), (.49, .26)], axis=Y, n=20)
            v.lathe('grey', [(.49, .26), (.30, .29), (0, .305)], axis=Y, n=20)
        v.box('green', (-.72, -1.32, 2.68), (.42, .52, .22), .03, 1)
        v.tube('black', [(.95, -1.0, 2.5), (.95, -1.0, 2.78), (.95, -1.62, 2.78), (.95, -1.62, 2.44)], .016, 4, density=.5)
        whip(v, 1.0, -.9, 2.5, 2.4)


def flak(v, wreck=False):
    if wreck:
        dent = crumple(.07, 1.2, 41)
        v.model('FlakWreck', 0, True, lambda p: p+dent(p)*min(1, p.z)-Vector((0, 0, .08*min(1, p.z))))
    else:
        v.model('Flak', 0)
    v.centre(v.now['name'], -3.4, 3.2)
    flak_hull(v, wreck)
    tracks(v, 'flak', 1.25, .38, [2.02, 1.22, .42, -.38, -1.18, -1.98], .345, (-2.78, .70, .29), (2.72, .64, .26),
            lost=-1 if wreck else None)
    if not wreck:
        v.child('FlakTurret', (0, -.35, 1.82), 'Flak')
        flak_turret(v, False)
        number(v, '734', (1.16, -1.62, 2.34), Vector((-.3, 1, 0)), Z, (.46, .23), .25)
        number(v, '734', (-1.16, -1.62, 2.34), Vector((-.3, -1, 0)), Z, (.46, .23), .25)
        return
    with v.straight():
        v.lathe('void', [(1.0, 1.835), (0, 1.835)], (0, -.35, 0), Z, 18)
        v.lathe('scorched', [(1.18, 1.80), (1.15, 1.88), (1.04, 1.88), (1.0, 1.80)], (0, -.35, 0), Z, 18)
    with v.placed(Matrix.Translation((-.55, -.75, -.21))@Matrix.Translation((0, -.35, 1.9))@Matrix.Rotation(radians(-9),
            4, 'Y')@Matrix.Rotation(radians(7), 4, 'X')@Matrix.Rotation(radians(33), 4, 'Z')@Matrix.Translation((0, .35,
            -1.9))):
        flak_turret(v, True)
        v.gash((.2, -.9, 2.60), Z, .42, 8)
        v.box('burnt', (-.62, -1.05, 2.90), (.60, .05, .58), place=turned((0, 0, 0), 0)) # Hatch blown open.
    with v.straight(), v.placed(Matrix.Translation((2.05, -3.3, .20))@Matrix.Rotation(1.32, 4, 'X')):
        v.lathe('burnt', [(0, -.16), (.26, -.14), (.44, -.02), (.52, .16), (.49, .16), (.40, .02), (.22, -.10),
                (0, -.11)], axis=Y, n=20)
    v.gash((1.47, .6, 1.40), X, .30, 2)
    v.spot('ash', (0, -2.4, 1.9), 1.2, .9)
    v.spot('soot', (0, 1.0, 1.9), 1.2, .8)


VEHICLES = (('PointDefence', point_defence), ('Flak', flak))

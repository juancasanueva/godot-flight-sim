"""The infantry fighting vehicle (like the M2A3) and the howitzer (like the M109A6), whole and burnt out."""
from math import cos, pi, radians, sin

from mathutils import Matrix, Vector

from blue_parts import (CHAR, SIDES, antenna, barrel, both, cable, cupola, eye, flap, handle, hatch, heavy_gun,
                        jerrycan, lamp, leaf, lathe,
                        light_gun, loft, mark, pack, periscope, pipe, rack, road_wheel, roll, scraps, smoke, sprocket,
                        track, turned_lid, wedge)
from site_kit import X, Y, Z, at, crumple, ragged, turned_about, wall_at


def loose(v, p, turn, r, wide, lean=-1.5, finish='tan'):
    """A road wheel that lies beside its wreck."""
    with v.moved(at(*p, turn)@Matrix.Rotation(lean, 4, 'Y')):
        road_wheel(v, finish, 0, 0, 0, r, wide, 1, 12, rubber=False, twin='loose wheel')


# -- infantry fighting vehicle ----------------------------------------------------------------

BRADLEY = [1.90, 1.13, .36, -.50, -1.27, -2.04]


def bradley_hull(v, dead=False):
    a, b = 1.02, 1.60
    rows = [
        [(a, -3.05, .70), (a, -3.20, 1.0), (b, -3.20, 1.0), (b, -3.26, 1.60), (1.42, -3.18, 1.98)],
        [(a, -2.80, .47), (a, -2.70, 1.0), (b, -2.70, 1.0), (b, -2.70, 1.60), (1.42, -2.70, 1.98)],
        [(a, 1.10, .47), (a, 1.10, 1.0), (b, 1.10, 1.0), (b, 1.05, 1.60), (1.42, .95, 1.98)],
        [(a, 2.60, .50), (a, 2.40, 1.0), (b, 2.40, 1.0), (b, 2.00, 1.50), (1.38, 1.72, 1.72)],
        [(a, 3.16, .96), (a, 3.20, 1.0), (b, 3.12, 1.0), (b, 3.16, 1.10), (1.38, 3.17, 1.13)]]
    loft(v, 'tan', [both(r) for r in rows], cuts=(.6, .8) if dead else ())
    for s in SIDES:
        gone = (lambda i, y, z: s < 0 and (y < -1.6 or z > .5 and y < 1.)) if dead else None
        track(v, 'bradley'+' burnt'*dead, [(2.68, .73, .24), (-2.80, .62, .23), *((y, .365, .305) for y in BRADLEY)],
              s*1.30, .52, .28 if dead else .15,
              show=lambda y, z: not dead and (z < .40 or y > 2.5 or y < -2.6) and z < .9, cut=gone)
        for i, y in enumerate(BRADLEY):
            if not (dead and (s, i) in ((-1, 5), (-1, 2), (1, 0))):
                road_wheel(v, 'tan', s*1.30, y, .365, .305, .42, s, 12 if dead else 16, .05, rubber=not dead,
                           twin='road b')
        road_wheel(v, 'tan', s*1.30, -2.80, .62, .23, .42, s, 10 if dead else 14, .04, rubber=not dead, twin='idler b')
        sprocket(v, 'tan', s*1.30, 2.68, .73, .28, .50, s, 0 if dead else 11, 'sprocket b')
        # Reactive tiles over the side armour and over the track.
        for i in range(12):
            y = 2.02-i*.405
            if dead and v.dice.random() < .45:
                continue
            with v.moved(at(s*1.67, y, .87)@Matrix.Rotation(s*v.dice.uniform(0, .25) if dead else 0, 4, 'Y')):
                v.box('tan', (0, 0, 0), (.13, .385, .40), twin='tile low')
            if 0 < i and y > -2.55:
                with v.moved(at(s*1.67, y, 1.345)):
                    v.box('tan', (0, 0, 0), (.13, .385, .50), twin='tile high')
        v.prism('tan', [(2.26, 1.06), (3.10, 1.06), (3.13, .98), (2.92, .70), (2.26, .67)], *sorted((s*1.61, s*1.66)),
                twin='front skirt b')
        v.box('tan', (s*1.63, -2.88, 1.32), (.10, .56, .52), .02, 1, twin='rear box b')
        if not dead:
            lamp(v, (s*1.26, 3.02, 1.34), Y, .085)
            lamp(v, (s*1.05, 3.02, 1.32), Y, .055, glass='lamp amber')
            v.rod('tan', [(s*.94, 3.0, 1.12), (s*.94, 3.10, 1.45), (s*1.40, 3.10, 1.45), (s*1.40, 3.0, 1.12)], .014, 4)
            eye(v, 'tan', (s*.70, 3.14, .92), r=.10)
            eye(v, 'tan', (s*.80, -3.16, .82), r=.10)
            v.box('tan', (s*1.30, -3.27, 1.55), (.26, .07, .14), .01, 1, twin='tail lamp b')
            v.box('lamp red', (s*1.30, -3.307, 1.55), (.17, .01, .07), hide=[Y], twin='stock')
            flap(v, s*1.30, -3.23, .55, .98, .50)
    # Front: door of the engine with its grilles, hatch of the driver.
    slope = at(0, 2.44, 1.425)@Matrix.Rotation(-.386, 4, 'X')
    with v.moved(slope):
        v.box('tan', (.42, .02, .015), (1.62, 1.24, .05), .012, 1, hide=[-Z])
        v.box('tan grille', (.62, .24, .07 if dead else .05), (.86, .50, .03), hide=[-Z])
        for x in (-.20, .28, .76):
            v.box('tan', (x, -.36, .055), (.42, .40, .05), .01, 1, hide=[-Z], twin='front tile')
    v.box('tan grille', (.62, 1.32, 1.86), (1.10, .56, .05), hide=[-Z], place=turned_about((.62, 1.32, 1.86), -.30))
    with v.moved(at(-.78, 1.50, 1.80)@Matrix.Rotation(-.24, 4, 'X')):
        pipe(v, 'tan', (0, 0, 0), Z, [(.46, -.04), (.44, .10), (.36, .13), (0, .13)], 14)
        for turn in (.6, 0, -.6):
            with v.moved(Matrix.Rotation(turn, 4, 'Z')):
                periscope(v, 'tan', at(0, .40, .0), .24, .15, .10)
    # Roof behind and ramp.
    v.box('tan', (0, -2.35, 2.0), (1.70, .95, .06), .015, 1, hide=[-Z])
    for x in (-.55, .55):
        handle(v, 'tan', (x, -2.6, 2.03), (x, -2.3, 2.03), Z, .06)
    ramp = turned_about((0, -3.12, .72), 1.45) if dead else turned_about((0, -3.12, .72), .06)
    with v.moved(ramp):
        v.box('tan', (0, -3.22, 1.30), (1.86, .10, 1.16), .02, 1)
        v.box('tan', (-.40, -3.285, 1.36), (.72, .04, .92), .03, 1, hide=[Y])
        for x in (.45, .75):
            v.box('tan', (x, -3.30, 1.45), (.20, .10, .40), .02, 1, twin='ramp box')
    if dead:
        v.box('void', (0, -3.235, 1.36), (1.70, .012, 1.05), twin='stock', place=turned_about((0, -3.2, 1.3), .05))
        return
    pack(v, at(.95, -2.72, 2.0, .2), (.62, .45, .38))
    pack(v, at(-1.02, -2.2, 2.0, 1.3), (.60, .42, .36))
    pack(v, at(-1.05, -1.62, 2.0, 1.7), (.56, .40, .34))
    roll(v, (-.75, -2.98, 2.10), (.55, -2.98, 2.10), .10)
    cable(v, [(-1.30, 1.6, 1.74), (-1.36, .6, 2.0), (-1.36, -1.2, 2.0)])
    for z in (.80, 1.02):
        v.rod('tan', [(1.36, -3.30, z), (1.36, -3.30, z+.16)], .02, 4)
    mark(v, 'unit bradley', (.55, 2.88, .73), -X, (0, .77, .635), (.85, .10), .12, only=['tan'], strength=.7)
    mark(v, 'bumper bradley', (-.60, 2.88, .73), -X, (0, .77, .635), (.45, .10), .12, only=['tan'], strength=.7)


def bradley_turret(v, dead=False):
    with v.moved(at(.12, 0)):
        rings = [
            [(.42, 1.00, 2.03), (.93, .60, 2.03), (1.0, -.55, 2.03), (.78, -1.15, 2.03)],
            [(.45, 1.12, 2.12), (1.08, .68, 2.12), (1.14, -.58, 2.12), (.88, -1.28, 2.12)],
            [(.40, .92, 2.50), (.92, .54, 2.52), (.98, -.58, 2.54), (.78, -1.18, 2.54)],
            [(.36, .74, 2.57), (.80, .42, 2.60), (.86, -.52, 2.62), (.68, -1.06, 2.62)]]
        loft(v, 'tan', [both(r) for r in rings])
        pipe(v, 'dark', (0, -.10, 0), Z, [(0, 1.96)]*dead+[(.92, 1.96), (.92, 2.05)], 12 if dead else 20)
        # Tiles on the cheeks.
        for s in SIDES:
            for i, (x, y, turn) in enumerate(((.70, .92, .62), (.98, .58, .95), (1.10, .18, 1.52), (1.13, -.24, 1.52))):
                if (s < 0 and i > 0) or (dead and i % 2):
                    continue
                with v.moved(at(s*x, y, 2.31, -s*turn)@Matrix.Rotation(.33, 4, 'X')):
                    v.box('tan', (0, .02, 0), (.36, .14, .36), .012, 1, twin='turret tile', hide=[-Y])
        # Gun of 25 mm.
        with v.moved(turned_about((0, .9, 2.32), -.13 if dead else .02)):
            v.box('tan', (0, .98, 2.32), (.46, .36, .34), .03, 1)
            barrel(v, 'gunmetal', (0, 1.14, 2.34), Y, [(.075, 0), (.070, .28), (.046, .32), (.040, 1.0), (.028, 1.04),
                                                       (.026, 1.78), (.040, 1.80), (.040, 1.98)],
                   .016, 9)
            pipe(v, 'gunmetal', (.17, 1.14, 2.36), Y, [(.03, 0), (.03, .22), (0, .22)], 7)
        # Sight of the gunner, viewer of the commander, hatches.
        loft(v, 'tan', [[(x, y, z) for x, y in ((.02, .02), (.52, .02), (.52, .52), (.02, .52))] for z in (2.56, 2.88)]
             + [[(x, y, 2.94) for x, y in ((.07, .07), (.47, .07), (.47, .46), (.07, .46))]])
        v.box('prism', (.27, .524, 2.78), (.36, .012, .18), hide=[-Y], twin='stock')
        cupola(v, 'tan', .38, -.42, 2.60, .38, .16, open_=dead)
        hatch(v, 'tan', (-.42, -.28, 2.60), .34)
        if dead:
            pipe(v, 'void', (.38, -.42, 2.60), Z, [(.30, .165), (0, .165)], 10, twin='open hatch b')
        else:
            for turn in (.5, 0, -.5):
                with v.moved(at(-.42, -.28, 2.58, turn)):
                    periscope(v, 'tan', at(0, .42), .22, .12, .10)
            pipe(v, 'tan', (-.36, -.86, 2.58), Z, [(.17, 0), (.17, .16), (.24, .18), (.24, .44), (.20, .48), (0, .48)],
                 12)
            v.box('tan', (-.36, -.74, 2.90), (.34, .30, .26), .03, 1)
            v.box('prism', (-.36, -.586, 2.90), (.24, .012, .16), hide=[-Y], twin='stock')
            smoke(v, 'tan', at(-.62, .98, 2.22, .35), 2, 2)
            smoke(v, 'tan', at(.42, 1.10, 2.20, -.35), 2, 2)
            antenna(v, (-.70, -.95, 2.60), 2.5, (0, -.2), 'tan')
            antenna(v, (.72, -.95, 2.60), 2.5, (0, -.2), 'tan')
        rack(v, 'tan', [(-.80, -1.20, 2.14), (-.66, -1.66, 2.14), (.66, -1.66, 2.14), (.80, -1.20, 2.14)],
             (0, .20, .38))
        if not dead:
            for x, w in ((-.42, .46), (.06, .44), (.50, .40)):
                pack(v, at(x, -1.42, 2.14, v.dice.uniform(-.2, .2)), (w, .38, v.dice.uniform(.32, .44)))
        # Box with two guided missiles, on its arm on the left.
        box = turned_about((-1.12, -.2, 2.30), .30, 'X')@turned_about((-1.12, -.2, 2.30), -.35,
                                                                      'Y') if dead else Matrix()
        with v.moved(box):
            v.box('tan', (-1.38, .16, 2.36), (.42, 1.46, .54), .025, 1)
            v.box('dark', (-1.12, .10, 2.36), (.14, .40, .34))
            for z in (2.235, 2.485):
                pipe(v, 'void' if dead else 'tan', (-1.38, .89, z), Y,
                     [(.105, 0), (.105, .02), (.085, .035), (0, .035)], 12, twin='missile lid')
            v.box('tan', (-1.605, .16, 2.36), (.03, 1.30, .10), .008, 1, twin='stock')
            mark(v, 'explosive', (-1.592, -.38, 2.50), -Y, Z, (.13, .13), .03, only=['tan'], strength=.8)
        if not dead:
            mark(v, 'chevron', (1.0, -.95, 2.32), (-.3, .95, 0), Z, (.22, .34), .3, only=['tan'], strength=.5)


def bradley(v):
    v.model('Bradley')
    bradley_hull(v)
    v.child('BradleyTurret', (.12, -.10, 1.98))
    bradley_turret(v)


def bradley_wreck(v):
    v.model('BradleyWreck')
    # Its armour is aluminium: the middle of the hull melts and falls in.
    def sag(p):
        k = max(0, 1-(abs(p.x)/1.55)**2)*max(0, 1-((p.y+.3)/2.2)**2)*(p.z > 1.5)
        return 0, 0, -.42*k-.10*max(0, 1-((p.y+.3)/2.4)**2)*(p.z > 1.2)
    with v.wreck(CHAR, crumple(.06, .7, 6, sag), .6):
        with v.moved(at(0, 0, -.05)@Matrix.Rotation(.045, 4, 'Y')):
            bradley_hull(v, True)
    with v.wreck(CHAR, crumple(.05, .6, 2), .6):
        with v.moved(at(.10, -.25, -.40)@turned_about((.12, 0, 2.), -.45, 'Z')@turned_about((.12, 0, 2.), .19, 'X')@
                     turned_about((.12, 0, 2.), -.11, 'Y')):
            bradley_turret(v, True)
        loose(v, (-2.25, -1.5, .14), .4, .305, .30)
        loose(v, (2.1, 2.3, .14), 1.4, .305, .30)
        for i in range(9):
            with v.moved(at(-1.45-.12*sin(i*.5), -2.4-i*.165, .04, .09*cos(i*.5))):
                v.box('track', (0, 0, 0), (.50, .14, .05), twin='loose link b')
        scraps(v, 'burnt sheet', 5, 2.3, 3.3)
        v.heap('ash', (0, -4.1), .8, .5, .10, 2, 12, .5, .03)
    for p, r in (((0, -.2, 1.7), 1.8), ((.5, 2.2, 1.5), 1.1), ((0, -3.2, 1.5), 1.2)):
        v.spot('soot', p, r, .9)


# -- howitzer ---------------------------------------------------------------------------------

PALADIN = [1.92-.655*i for i in range(7)]
TRUNNION = (0, .55, 2.24)


def paladin_hull(v, dead=False):
    a, b = 1.12, 1.575
    rows = [
        [(a, -2.92, .64), (a, -3.10, .98), (b, -3.10, .98), (b, -3.10, 1.34), (1.50, -3.08, 1.72)],
        [(a, -2.65, .46), (a, -2.55, .98), (b, -2.55, .98), (b, -2.55, 1.36), (1.50, -2.55, 1.72)],
        [(a, 1.05, .46), (a, 1.05, .98), (b, 1.05, .98), (b, 1.05, 1.36), (1.50, .98, 1.72)],
        [(a, 2.48, .48), (a, 2.36, .98), (b, 2.36, .98), (b, 2.28, 1.24), (1.48, 2.06, 1.42)],
        [(a, 3.02, .76), (a, 3.08, .92), (b, 2.94, .96), (b, 3.0, 1.04), (1.44, 3.04, 1.08)]]
    loft(v, 'green', [both(r) for r in rows], cuts=(.7, .9) if dead else ())
    for s in SIDES:
        gone = (lambda i, y, z: s > 0 and (y > 1.2 or z > .6 and y > -1.0)) if dead else None
        track(v, 'paladin'+' burnt'*dead, [(2.62, .73, .24), (-2.62, .61, .24), *((y, .365, .305) for y in PALADIN)],
              s*1.375, .38, .28 if dead else .15,
              show=lambda y, z: not dead and (z < .6 or abs(y) > 2.2), cut=gone)
        for i, y in enumerate(PALADIN):
            if not (dead and (s, i) in ((1, 0), (1, 4), (-1, 6))):
                road_wheel(v, 'green', s*1.375, y, .365, .305, .30, s, 12 if dead else 16, .05, rubber=not dead,
                           twin='road p')
        road_wheel(v, 'green', s*1.375, -2.62, .61, .24, .30, s, 10 if dead else 14, .04, rubber=not dead,
                   twin='idler p')
        sprocket(v, 'green', s*1.375, 2.62, .73, .28, .36, s, 0 if dead else 11, 'sprocket p')
        if not dead:
            lamp(v, (s*1.24, 3.05, 1.22), Y, .085, 'green')
            lamp(v, (s*1.04, 3.05, 1.21), Y, .055, 'green', 'lamp amber')
            v.box('green', (s*1.14, 2.94, 1.14), (.50, .26, .10), .02, 1, twin='lamp box p')
            eye(v, 'green', (s*.75, 3.06, .74), r=.10)
            eye(v, 'green', (s*.80, -3.02, .76), r=.10)
            v.box('lamp red', (s*1.36, -3.108, 1.36), (.16, .02, .08), hide=[Y], twin='stock')
            flap(v, s*1.375, -3.12, .60, .98, .38)
            v.box('mud flap', (s*1.375, 2.99, .90), (.38, .02, .22), twin='front rubber p')
            handle(v, 'green', (s*1.54, .2, 1.52), (s*1.54, -.15, 1.52), X*s, .05)
    # Glacis: engine deck on the right with its grilles, driver on the left, travel lock of the barrel.
    slope = at(0, 1.52, 1.575)@Matrix.Rotation(-.272, 4, 'X')
    with v.moved(slope):
        v.box('green grille', (.62, .06, .012), (1.18, .78, .05), hide=[-Z])
        v.box('green', (.05, .10, .012), (.10, .90, .06), .01, 1, hide=[-Z])
    with v.moved(at(-.86, 1.40, 1.60)@Matrix.Rotation(-.18, 4, 'X')):
        pipe(v, 'green', (0, 0, 0), Z, [(.42, -.02), (.40, .12), (.32, .15), (0, .15)], 14)
        for turn in (.55, 0, -.55):
            with v.moved(Matrix.Rotation(turn, 4, 'Z')):
                periscope(v, 'green', at(0, .38, .0), .22, .17, .10)
    with v.moved(at(0, 2.62, 1.24)@Matrix.Rotation(-1.05 if not dead else -1.3, 4, 'X')):
        for s in SIDES:
            v.beam('green', (s*.42, 0, 0), (s*.20, 0, .86), .07, .09)
        v.box('green', (0, 0, .90), (.52, .11, .14), .02, 1)
        v.box('green', (0, 0, 0), (1.0, .12, .10), .02, 1)
    v.box('green', (0, -3.12, 1.22), (.96, .06, .72), .02, 1, hide=[Y])
    if dead:
        v.box('void', (-.86, 1.36, 1.755), (.50, .50, .02), twin='stock', place=turned_about((-.86, 1.36, 1.755), -.18))
        return
    for s in SIDES:
        v.box('green', (s*.40, -3.18, .62), (.16, .16, .30), .02, 1, twin='spade joint')
        jerrycan(v, at(s*.78, -3.24, .98), 'green steel')
    cable(v, [(-1.35, 2.5, 1.32), (-1.44, 1.0, 1.76), (-1.44, -.2, 1.76)])
    mark(v, 'unit paladin', (.58, 3.05, .98), -X, Z, (.80, .10), .15, only=['green'], strength=.6)
    mark(v, 'bumper paladin', (-.60, 3.05, .98), -X, Z, (.42, .10), .15, only=['green'], strength=.6)
    mark(v, 'star black', (1.60, 1.35, 1.24), Y, Z, (.26, .26), .06, only=['green'], strength=.5)


def cannon(v, place, dead=False):
    """Barrel of 155 mm with fume extractor and muzzle brake, along +y from its trunnion."""
    with v.moved(place):
        v.box('green', (0, .12, 0), (.78, .70, .66), .05, 1)
        n = 10 if dead else 16
        barrel(v, 'green', (0, .30, 0), Y, [(.29, 0), (.27, .34), (.205, .52), (.165, .90), (.150, 2.30), (.205, 2.42),
                                            (.205, 3.02), (.150, 3.14),
                                            (.135, 3.20), (.118, 4.92)], .085, n)
        # Brake: three baffles between cheeks that leave the sides open.
        for y0, y1, r in ((5.18, 5.26, .175), (5.50, 5.57, .205), (5.80, 5.88, .205)):
            pipe(v, 'gunmetal', (0, 0, 0), Y, [(.085, y0), (r, y0), (r, y1), (.085, y1)], n, twin=f'baffle {r}')
            pipe(v, 'void', (0, 0, 0), Y, [(.085, y1), (.085, y0)], n, twin='stock')
        for s in SIDES:
            v.box('gunmetal', (0, 5.53, s*.165), (.20, .56, .055), .012, 1, twin='brake cheek')
        for s in SIDES: # Recoil cylinders.
            pipe(v, 'green', (s*.27, .30, .16), Y, [(.075, 0), (.075, .42), (.05, .44), (0, .44)], 8, twin='recoil')


def paladin_turret(v):
    rings = [
        [(.60, 1.02, 1.79), (1.22, .66, 1.79), (1.45, .08, 1.79), (1.50, -1.25, 1.90), (1.44, -3.30, 1.95)],
        [(.62, 1.10, 2.02), (1.32, .72, 2.02), (1.56, .08, 2.02), (1.60, -1.25, 2.04), (1.52, -3.40, 2.06)],
        [(.56, .78, 2.55), (1.14, .46, 2.55), (1.42, -.02, 2.56), (1.48, -1.25, 2.58), (1.46, -3.40, 2.60)],
        [(.48, .30, 2.82), (.94, .06, 2.84), (1.20, -.30, 2.86), (1.32, -1.25, 2.88), (1.36, -3.34, 2.88)]]
    loft(v, 'green', [both(r) for r in rings])
    pipe(v, 'dark', (0, -.75, 0), Z, [(1.12, 1.70), (1.12, 1.82)], 24)
    cannon(v, at(*TRUNNION)@Matrix.Rotation(radians(20), 4, 'X'))
    # Roof: commander right with the machine gun, loader left, panoramic sight.
    cupola(v, 'green', .72, -.95, 2.86, .42, .15)
    heavy_gun(v, at(.72, -.36, 3.28))
    v.box('green', (.72, -.55, 3.02), (.14, .14, .26), .01, 1)
    hatch(v, 'green', (-.66, -.80, 2.86), .40, .06)
    pipe(v, 'green', (-.80, .02, 2.72), Z, [(.17, 0), (.17, .26), (.13, .32), (0, .32)], 12)
    v.box('prism', (-.80, .165, 2.92), (.18, .02, .12), hide=[-Y], twin='stock')
    for x in (-.55, .55):
        v.box('green', (x, -2.55, 2.895), (.92, 1.10, .05), .012, 1, hide=[-Z], twin='roof lid p')
    v.box('green', (0, -1.55, 2.90), (.60, .50, .10), .02, 1)
    for s in SIDES:
        # Cooler and store at the rear corners, tarpaulins and cans along the walls.
        v.box('green', (s*1.24, -3.62, 2.36), (.52, .42, .82), .02, 1, twin='cooler')
        v.box('green mesh', (s*1.24, -3.835, 2.40), (.42, .02, .58), hide=[Y], twin='cooler mesh')
        v.box('green mesh', (s*1.505, -3.62, 2.40), (.02, .32, .58), hide=[X*-s], twin='cooler mesh side')
        lean = Matrix.Rotation(-s*.21, 4, 'Y')
        with v.moved(at(s*1.60, 0, 2.08)@lean):
            rack(v, 'green', [(0, -.15, .04), (s*.17, -.15, .04), (s*.17, -1.25, .04), (0, -1.25, .04)], (0, .22))
            for k in range(2):
                jerrycan(v, at(s*.09, -.42-k*.40, .02), 'green steel')
            roll(v, (s*.10, -1.42, .20), (s*.10, -2.66, .20), .10, 'bags' if s > 0 else 'canvas green')
        v.box('green', (s*1.60, -2.98, 2.30), (.10, .50, .34), .02, 1, twin='wall box p')
        antenna(v, (s*1.10, -3.10, 2.88), 2.6, (s*.05, -.2), 'green')
        with v.moved(at(s*1.18, .52, 2.62, -s*.6)):
            smoke(v, 'green', at(0, 0, 0), 2, 2)
        eye(v, 'green', (s*1.0, -2.9, 2.92), Y, .08)
    roll(v, (-.95, -2.96, 2.99), (.80, -2.96, 2.99), .12, 'canvas green', 10)
    pack(v, at(-.3, -2.25, 2.92, .3), (.60, .44, .30))
    pack(v, at(.42, -2.05, 2.92, 1.2), (.56, .42, .28))
    v.box('green', (0, -3.44, 2.32), (1.30, .08, .80), .02, 1, hide=[Y])
    mark(v, 'gun number', (.30, -3.49, 2.36), X, Z, (.46, .27), .04, only=['green'], strength=.8)
    mark(v, 'gun number', (1.655, -2.98, 2.30), Y, Z, (.40, .24), .08, only=['green'], strength=.8)
    mark(v, 'bolts 5 5', (0, -3.48, 2.32), X, Z, (1.26, .76), .02, only=['green'], strength=.4)


def paladin(v):
    v.model('Paladin')
    paladin_hull(v)
    v.child('PaladinTurret', (0, -.75, 1.74))
    paladin_turret(v)


def paladin_wreck(v):
    v.model('PaladinWreck')
    dice = v.dice
    with v.wreck(CHAR, crumple(.045, .8, 9, lambda p: (0, 0, -.10*max(0, 1-(p.y/2.4)**2)*(p.z > 1.3))), .6):
        with v.moved(at(0, 0, -.05)@Matrix.Rotation(-.04, 4, 'Y')):
            paladin_hull(v, True)
    # The shells in the bustle blew roof and walls apart: a torn tray is left of the turret.
    with v.wreck(CHAR, crumple(.10, .8, 5), .6):
        with v.moved(at(.1, -.15, .02)@turned_about((0, -.75, 1.75), -.22, 'Z')@turned_about((0, -.75, 1.75), -.06)):
            tray = [[(1.22, .66, z), (1.45, .08, z), (1.50, -1.25, z), (1.44, -3.0, z)] for z in (1.79, 1.94)]
            loft(v, 'green', [both(r) for r in tray])
            for s in SIDES:
                top = ragged([(-3.0, .85), (-1.6, .35 if s > 0 else 1.0), (-.6, .95 if s > 0 else .5), (.1, .6)][::-1],
                             dice, .12, .35, True)
                line = [(s*p[0], p[1]) for p in top]+[(s*-3.0, -.05), (s*.1, -.05)]
                v.panel('green', line, .05, wall_at((s*1.52, 0, 1.90), (s, 0, -.12 if s > 0 else .30)), back='burnt',
                        smooth=False)
            front = ragged([(1.25, .55), (.45, .85), (-.4, .55), (-1.25, .75)], dice, .08, .3, True)
            v.panel('green', front+[(-1.25, -.05), (1.25, -.05)], .06, wall_at((0, .72, 1.86), (0, 1, .35)),
                    back='burnt')
            v.box('void', (0, -1.2, 1.955), (2.7, 2.9, .02), twin='stock')
            for _ in range(7): # Racks and cases inside.
                p = (dice.uniform(-1, 1), dice.uniform(-2.6, 0), 2.02)
                v.beam('burnt', p, (p[0]+dice.uniform(-.6, .6), p[1]+dice.uniform(-.8, .8), 2.0+dice.uniform(.1, .6)),
                       .10, .05)
    with v.wreck(CHAR, None, .6):
        cannon(v, at(.10, .55, 2.12, -.18)@Matrix.Rotation(-.115, 4, 'X')@Matrix.Rotation(.3, 4, 'Y'), True)
        with v.moved(at(-2.5, -1.9, .30, .7)@Matrix.Rotation(.20, 4, 'X')): # The roof landed beside it.
            v.panel('green', ragged([(-1.0, -.9), (1.0, -.9), (1.1, .8), (-.8, 1.0), (-1.0, -.9)], dice, .10, .4)[:-1],
                    .05)
        loose(v, (2.2, 2.2, .14), .8, .305, .26, finish='green')
        for i in range(12):
            with v.moved(at(1.5+.10*sin(i*.6), 2.9-i*.165, .04, .08*cos(i*.6))):
                v.box('track', (0, 0, 0), (.37, .14, .05), twin='loose link p')
        scraps(v, 'burnt sheet', 9, 2.5, 3.5)
    for p, r in (((0, -1.2, 1.8), 2.2), ((.6, 1.5, 1.6), 1.1)):
        v.spot('soot', p, r, .9)

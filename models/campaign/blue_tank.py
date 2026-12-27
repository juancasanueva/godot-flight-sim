"""The tank (like the M1A2) of the defenders, whole and burnt out."""
from math import cos, pi, sin, tau

from mathutils import Matrix, Vector

from blue_parts import (CHAR, SIDES, antenna, barrel, both, cable, cupola, eye, flap, handle, hatch, heavy_gun,
                        jerrycan, lamp, leaf, light_gun, loft, mark, pack,
                        periscope, pipe, rack, road_wheel, roll, scraps, smoke, sprocket, track, turned_lid, wedge)
from site_kit import X, Y, Z, at, crumple, turned_about

# -- tank -------------------------------------------------------------------------------------

WHEELS = [2.32-.775*i for i in range(7)]


def abrams_hull(v, dead=False):
    a, b = 1.08, 1.745
    rows = [ # keel, shelf at the tub, shelf outside, edge of the deck: from the stern to the nose.
        [(a, -3.62, .64), (a, -3.86, 1.0), (b, -3.86, 1.0), (b, -3.90, 1.62)],
        [(a, -3.30, .47), (a, -3.10, 1.0), (b, -3.10, 1.0), (b, -1.95, 1.62)],
        [(a, -1.45, .47), (a, -1.45, 1.0), (b, -1.45, 1.0), (b, -1.42, 1.45)],
        [(a, 1.70, .47), (a, 1.70, 1.0), (b, 1.70, 1.0), (b, 1.70, 1.45)],
        [(a, 2.96, .50), (a, 3.05, 1.0), (b, 3.05, 1.0), (b, 3.05, 1.28)],
        [(a, 3.60, 1.06), (a, 3.61, 1.08), (b, 3.50, 1.06), (b, 3.58, 1.17)]]
    loft(v, 'tan', [both(r) for r in rows], cuts=(.7, .9) if dead else ())
    for s in SIDES:
        v.sheet('tan', [(3.54, 1.165), (3.70, 1.12), (3.80, 1.01)], .03, *sorted((s*1.10, s*b)), twin='fender',
                hide=[X*-s])
        if not dead:
            v.sheet('mud flap', [(3.79, 1.02), (3.835, .92), (3.84, .78)], .015, *sorted((s*1.11, s*(b-.01))),
                    twin='fender rubber')
        # Track, wheels, skirts.
        gone = (lambda i, y, z: s > 0 and (y > .9 or z > .5 and y > -1.2)) if dead else None
        track(v, 'abrams'+' burnt'*dead, [(3.02, .74, .27), (-3.16, .80, .29), *((y, .385, .32) for y in WHEELS)],
              s*1.425, .62, .30 if dead else .19,
              show=lambda y, z: not dead and (z < .55 or y > 2.9 or y < -2.9) and z < 1.02, cut=gone)
        for i, y in enumerate(WHEELS):
            if dead and (s, i) in ((1, 0), (1, 3), (-1, 5)):
                continue
            road_wheel(v, 'tan', s*1.425, y, .385, .318, .50, s, 16 if not dead else 12, rubber=not dead)
        road_wheel(v, 'tan', s*1.425, 3.02, .74, .27, .50, s, 14 if not dead else 10, rubber=not dead, twin='idler')
        sprocket(v, 'tan', s*1.425, -3.16, .80, .33, .60, s, 11 if not dead else 0)
        edges = [3.42, 2.42, 1.52, .62, -.28, -1.18, -2.08, -3.0]
        for i, (front, rear) in enumerate(zip(edges, edges[1:])):
            low = .70 if i < 6 else .93
            line = [(front-.012, 1.41 if i else 1.15), (front-.012 if i else 2.86, low), (rear+.012, low),
                    (rear+.012, 1.41)]
            if i == 0:
                line = [(3.42, 1.12), (3.36, 1.02), (2.90, low), (rear+.012, low), (rear+.012, 1.41), (2.55, 1.41),
                        (3.05, 1.265)]
            if not dead:
                v.prism('tan', line, *sorted((s*1.765, s*1.832)), twin=f'skirt {i}')
                if i:
                    v.box('tan', (s*1.80, front, 1.10), (.075, .035, .22), twin='stock')
            elif i in ((0, 2, 5) if s > 0 else (1, 2, 4, 6)):
                turn = Matrix.Rotation(s*v.dice.uniform(-.05, .30), 4,
                                       'Y')@Matrix.Rotation(v.dice.uniform(-.10, .10), 4, 'X')
                with v.moved(Matrix.Translation((s*1.80, front, 1.40))@turn@
                             Matrix.Translation((-s*1.80, -front, -1.40))):
                    v.prism('tan', line, *sorted((s*1.765, s*1.832)), twin=f'skirt {i}')
        if not dead:
            # Lights with their guards, towing eyes, mirrors of the driver.
            lamp(v, (s*1.02, 3.30, 1.33), (0, 1, .05), .075)
            v.rod('tan', [(s*.90, 3.36, 1.17), (s*.90, 3.38, 1.43), (s*1.14, 3.38, 1.43), (s*1.14, 3.36, 1.17)], .014,
                  4)
            eye(v, 'tan', (s*.86, 3.56, 1.12), r=.13, thick=.05)
            eye(v, 'tan', (s*.80, 3.05, .60), r=.09)
            eye(v, 'tan', (s*.85, -3.92, .85), r=.11)
            v.box('tan', (s*1.45, -3.91, 1.38), (.34, .05, .16), .01, 1, twin='tail lamp')
            v.box('lamp red', (s*1.45, -3.937, 1.38), (.20, .012, .07), hide=[Y], twin='stock')
            flap(v, s*1.42, -3.93, .62, 1.02, .60)
    # Engine deck: the two grilles of the exhaust behind, the doors above.
    v.box('tan grille', (0, -3.885, 1.26), (1.90, .08, .50), place=None, hide=[Y])
    for x, y, w, l in ((-.62, -2.55, 1.05, .85), (.62, -2.55, 1.05, .85), (-.62, -3.40, 1.05, .62),
                       (.62, -3.40, 1.05, .62)):
        v.box('tan grille' if y < -3 else 'tan', (x, y, 1.628), (w, l, .035), .008, 1, hide=[-Z], twin=f'deck {l}')
    hatch(v, 'tan', (1.38, -2.75, 1.62), .14)
    hatch(v, 'tan', (-1.38, -2.75, 1.62), .14)
    # Driver, lying in the middle of the glacis.
    with v.moved(at(0, 2.16, 1.36)@Matrix.Rotation(-.128, 4, 'X')):
        wedge(v, 'tan', [(-.46, -.42), (.46, -.42), (.46, .20), (.26, .40), (-.26, .40), (-.46, .20)],
              [(-.40, -.40), (.40, -.40), (.40, .17), (.23, .36), (-.23, .36), (-.40, .17)], 0, .075)
        for x, turn in ((-.27, .45), (0, 0), (.27, -.45)):
            periscope(v, 'tan', at(x, .23-.10*abs(turn), .05, turn), .24, .085, .10)
    if dead:
        v.box('void', (0, 2.05, 1.475), (.62, .50, .02), place=None, twin='stock')
        return
    cable(v, [(-1.55, 1.6, 1.49), (-1.58, -.9, 1.49), (-1.50, -1.75, 1.60), (-1.52, -3.5, 1.66)])
    cable(v, [(1.58, 1.4, 1.49), (1.60, -.9, 1.49), (1.52, -1.75, 1.60), (1.52, -3.5, 1.66)])
    for s in SIDES:
        handle(v, 'tan', (s*1.2, -3.0, 1.62), (s*1.2, -3.25, 1.62), Z, .05)
        v.box('tan', (s*1.30, 2.62, 1.36), (.50, .60, .05), .01, 1, twin='fender lid', place=None)
    mark(v, 'unit abrams', (.55, 3.28, .78), -X, (0, .75, .66), (.85, .10), .12, only=['tan'], strength=.7)
    mark(v, 'bumper abrams', (-.60, 3.28, .78), -X, (0, .75, .66), (.45, .10), .12, only=['tan'], strength=.7)
    mark(v, 'bumper abrams', (0, -3.93, .94), X, Z, (.55, .11), .10, only=['tan'], strength=.7)


def abrams_turret(v, dead=False):
    rings = [
        [(.40, 1.52, 1.51), (1.42, .78, 1.51), (1.52, -.55, 1.51), (1.46, -1.45, 1.66), (1.42, -2.95, 1.69)],
        [(.44, 1.98, 1.66), (1.68, 1.02, 1.66), (1.77, -.50, 1.66), (1.66, -1.45, 1.76), (1.58, -3.02, 1.78)],
        [(.44, 1.62, 2.16), (1.40, .68, 2.18), (1.52, -.50, 2.26), (1.48, -1.45, 2.30), (1.44, -3.02, 2.32)],
        [(.42, .85, 2.33), (1.08, .30, 2.38), (1.22, -.50, 2.41), (1.26, -1.45, 2.41), (1.26, -2.98, 2.41)]]
    loft(v, 'tan', [both(r) for r in rings], cuts=(.8, .9) if dead else ())
    pipe(v, 'dark', (0, .35, 0), Z, [(0, 1.43)]*dead+[(1.10, 1.43), (1.10, 1.53)], 12 if dead else 24)
    # Mantlet and gun of 120 mm.
    drop = turned_about((0, 1.5, 1.88), -.16 if dead else 0)
    with v.moved(drop):
        rows = [[(-.40, y, z0), (.40, y, z0), (.40, y, z1), (-.40, y, z1)] for y, z0,
                z1 in ((1.40, 1.56, 2.26), (1.92, 1.58, 2.17), (2.10, 1.68, 2.08))]
        loft(v, 'tan', rows, .02)
        barrel(v, 'tan', (0, 2.06, 1.88), Y, [(.24, 0), (.235, .10), (.165, .46), (.125, .52), (.122, 1.35),
                                              (.165, 1.45), (.165, 1.98), (.122, 2.08),
                                              (.105, 2.14), (.096, 3.55), (.112, 3.56), (.112, 3.74), (.097, 3.75),
                                              (.097, 3.80)], n=14 if not dead else 10)
        v.box('tan', (0, 5.74, 2.01), (.07, .09, .06), twin='stock')
        pipe(v, 'gunmetal', (.30, 1.98, 1.98), Y, [(.045, 0), (.045, .34), (.02, .34), (0, .30)], 8)
    # Roof: sight of the gunner, sight and cupola of the commander, hatch of the loader.
    loft(v, 'tan', [[(x, y, z) for x, y in ((.30, .10), (.96, .10), (.96, .72), (.30, .72))] for z in (2.33, 2.56)]
         + [[(x, y, 2.62) for x, y in ((.34, .14), (.92, .14), (.92, .66), (.34, .66))]])
    v.box('prism', (.63, .724, 2.50), (.46, .012, .13), hide=[-Y], twin='stock')
    cupola(v, 'tan', .56, -.62, 2.40, .44, .16, open_=dead)
    if not dead:
        pipe(v, 'tan', (-.66, .22, 2.36), Z, [(.24, 0), (.24, .10), (.20, .12), (.20, .42), (.15, .46), (0, .46)], 12)
        v.box('prism', (-.66, .42, 2.66), (.22, .03, .16), hide=[-Y], twin='stock')
    pipe(v, 'tan', (-.56, -.52, 2.39), Z, [(.46, 0), (.46, .06), (.38, .08), (.38, .03)], 16, twin='loader ring')
    if dead:
        for x, y in ((-.56, -.52), (.56, -.62)):
            pipe(v, 'void', (x, y, 2.40), Z, [(.36, .07), (0, .07)], 12, twin='open hatch')
        with v.moved(turned_lid(-.56, -.92, 2.46, -1.7, .36)):
            hatch(v, 'tan', (0, 0, 0), .36)
        # The ammunition burnt away through the roof of the bustle.
        for x in (-.62, .62):
            v.box('void', (x, -2.15, 2.415), (.95, 1.25, .014), twin='stock')
            with v.moved(at(x*1.35, -2.75, 2.50, x)@Matrix.Rotation(-.9+x*.3, 4, 'X')):
                v.box('tan', (0, .3, 0), (.95, 1.1, .03), twin='blown panel')
    else:
        hatch(v, 'tan', (-.56, -.52, 2.44), .37)
        for x in (-.62, .62):
            v.box('tan', (x, -2.15, 2.425), (1.02, 1.35, .04), .01, 1, hide=[-Z], twin='blow-out panel')
        heavy_gun(v, at(.56, .02, 2.86))
        v.box('tan', (.56, -.16, 2.62), (.16, .16, .22), .01, 1)
        light_gun(v, at(-.56, .05, 2.74, .25))
        for x, turn in ((-.92, .5), (-.30, -.35)):
            with v.moved(at(x, -.06, 2.62, turn)):
                v.box('tan', (0, 0, .09), (.34, .025, .44), .006, 1, twin='shield')
                v.box('glass', (0, .016, .14), (.24, .008, .24), hide=[-Y], twin='stock')
        antenna(v, (-1.12, -2.80, 2.42), 2.7, (-.05, -.25), 'tan')
        antenna(v, (1.12, -2.80, 2.42), 2.7, (.05, -.30), 'tan')
        pipe(v, 'tan', (.05, -2.75, 2.41), Z, [(.05, 0), (.05, .55), (.03, .57), (0, .57)], 7)
    for s in SIDES:
        with v.moved(at(s*1.42, .22, 2.32, -s*.75)):
            smoke(v, 'tan', at(0, 0, 0), 2, 3)
        # Boxes along the bustle behind their rails.
        with v.moved(at(s*1.60, -1.70, 1.80)@Matrix.Rotation(-s*.09, 4, 'Y')):
            v.box('tan', (0, .62, .24), (.24, .96, .44), .012, 1, twin='side box')
            v.box('tan', (0, -.52, .24), (.24, 1.20, .44), .012, 1, twin='side box long')
            if not dead:
                rack(v, 'tan', [(s*.15, 1.12, 0), (s*.15, .10, 0), (s*.15, -1.14, 0)], (.10, .28, .46))
        if not dead:
            cable(v, [(s*1.70, .55, 1.74), (s*1.83, -.4, 1.72), (s*1.78, -1.0, 1.74), (s*1.72, -2.0, 1.82)], .016)
            v.box('tan', (s*1.60, .20, 2.02), (.06, .34, .22), .01, 1, twin='muzzle box', place=None)
    # Basket behind.
    rack(v, 'tan', [(-1.42, -3.02, 1.86), (-1.42, -3.52, 1.86), (1.42, -3.52, 1.86), (1.42, -3.02, 1.86)],
         (0, .20, .40))
    for x in (-.7, 0, .7):
        v.rod('tan', [(x, -3.02, 1.86), (x, -3.52, 1.86), (x, -3.52, 2.26)], .013, 4)
    if not dead:
        for x, w in ((-1.08, .55), (-.48, .52), (.10, .55), (1.02, .60)):
            pack(v, at(x, -3.27, 1.88, v.dice.uniform(-.2, .2)), (w, .42, v.dice.uniform(.36, .50)))
        roll(v, (.46, -3.26, 2.34), (1.36, -3.28, 2.36), .11)
        jerrycan(v, at(.60, -3.27, 1.88), 'tan')
        for s in SIDES:
            mark(v, 'chevron' if s > 0 else 'chevron up', (s*1.66, .30, 1.90), (0, s, 0), Z, (.26, .40), .30,
                 only=['tan'], strength=.55)
        mark(v, 'star black', (.86, 1.34, 1.93), (-.61, .79, 0), Z, (.26, .26), .35, only=['tan'], strength=.35)


def abrams(v):
    v.model('Abrams')
    abrams_hull(v)
    v.child('AbramsTurret', (0, .35, 1.45))
    abrams_turret(v)


def abrams_wreck(v):
    v.model('AbramsWreck')
    sag = lambda p: (0, 0, -.05*max(0, 1-abs(p.x)/1.5)*max(0, 1-abs(p.y+2.2)/1.6)*(p.z > 1.2))
    with v.wreck(CHAR, crumple(.05, .7, 4, sag), .55):
        with v.moved(at(0, 0, -.06)@Matrix.Rotation(-.035, 4, 'Y')):
            abrams_hull(v, True)
        with v.moved(at(.42, -.62, .30)@turned_about((0, .35, 1.45), .85, 'Z')@turned_about((0, .35, 1.45), .15, 'Y')@
                     turned_about((0, .35, 1.45), .10)):
            abrams_turret(v, True)
        # One wheel and the thrown track lie beside it.
        with v.moved(at(2.45, 1.9, .16, .4)@Matrix.Rotation(-1.45, 4, 'Y')):
            road_wheel(v, 'tan', 0, 0, 0, .318, .34, 1, 12, rubber=False)
        for i in range(15):
            y = 3.4-i*.21
            with v.moved(at(1.62+.16*sin(i*.45), y, .045, .10*cos(i*.45))@
                         Matrix.Rotation(v.dice.uniform(-.05, .05), 4, 'X')):
                v.box('track', (0, 0, 0), (.60, .175, .055), twin='loose link')
        scraps(v, 'burnt sheet', 5, 2.4, 3.6)
    for p, r in (((0, 2.1, 1.5), 1.0), ((0, -2.9, 1.7), 1.6), ((0, .3, 1.5), 1.6)):
        v.spot('soot', p, r, .9)

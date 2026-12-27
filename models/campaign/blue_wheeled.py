"""The light vehicle, the same with eight small missiles, and the cargo truck of the defenders, whole and burnt out."""
from math import pi, sin

from mathutils import Matrix, Vector

from blue_parts import (CHAR, SIDES, antenna, arch, axle, both, eye, flap, handle, hatch, heavy_gun, jerrycan, lamp,
                        leaf, loft, mark, mirror, pack,
                        pipe, rack, roll, scraps, side_view, tyre, window)
from site_kit import X, Y, Z, at, crumple, turned_about

FRONT, REAR = 1.55, -1.75


# -- light vehicle ----------------------------------------------------------------------------

def humvee_body(v, f, cab='four', dead=False):
    """cab: four doors and a sloping back, or two doors and a flat bed."""
    cuts = (.38, .38) if dead else ()
    lower = [(-2.40, .78), *arch(REAR, .47, .60, 158, 12), (-1.04, .52), (.84, .52), *arch(FRONT, .47, .61, 170, 25),
             (2.24, .84),
             (2.26, 1.04), (2.12, 1.13), (1.06, 1.27), (-2.40, 1.27)]
    side_view(v, f, lower, 1.08, lambda y, z: 1-.10*max(0, y-1.1)/1.15, cuts)
    grate = {'tan': 'tan grille', 'camouflage': 'green grille'}[f]
    if not dead:
        loft(v, f, [[(-.66, 1.05, 1.24), (.66, 1.05, 1.24), (.60, 1.05, 1.36), (-.60, 1.05, 1.36)],
                    [(-.60, 2.17, 1.06), (.60, 2.17, 1.06), (.55, 2.12, 1.15), (-.55, 2.12, 1.15)]])
        leaf(v, grate, [(-.40, 1.30, 1.327), (.40, 1.30, 1.327), (.37, 1.86, 1.217), (-.37, 1.86, 1.217)], .012)
    else: # The engine without its bonnet.
        v.box('void', (0, 1.62, 1.215), (1.25, .92, .02), twin='stock', place=turned_about((0, 1.62, 1.21), -.13))
        v.box('burnt', (0, 1.60, 1.24), (.46, .66, .18), .03, 1)
        pipe(v, 'burnt', (.18, 1.55, 1.28), Z, [(.15, 0), (.15, .10), (0, .10)], 10)
        with v.moved(at(-.15, .92, 1.45)@Matrix.Rotation(-1.05, 4, 'X')): # The lid, thrown back on the windscreen.
            v.box(f, (0, .50, 0), (1.25, 1.0, .03), cuts=(3, 3, 1))
    for i in range(7):
        v.box('dark', (-.30+i*.10, 2.262, .94), (.045, .02, .20), hide=[-Y], twin='stock')
    v.box(f, (0, 2.36, .66), (1.72, .10, .17), .01, 1)
    v.box('chassis', (0, 2.28, .55), (.70, .22, .14), twin='stock')
    for s in SIDES:
        if not dead:
            lamp(v, (s*.62, 2.27, .97), Y, .092, f)
            lamp(v, (s*.86, 2.20, 1.04), Y, .06, f, 'lamp amber')
            eye(v, 'chassis', (s*.45, 2.43, .66), r=.07, thick=.035)
            flap(v, s*.92, REAR-.60, .42, .82, .32)
            v.box('lamp red', (s*.90, -2.405, 1.06), (.12, .02, .16), hide=[Y], twin='stock')
            v.rod(f, [(s*.70, 1.55, 1.20), (s*.70, 1.55, 1.29), (s*.70, 1.68, 1.27), (s*.70, 1.68, 1.18)], .015, 4)
        v.box('chassis', (s*.42, -.05, .52), (.10, 4.5, .16), hide=None, twin='rail h')
    v.box(f, (0, -2.44, .72), (1.60, .10, .16), .01, 1)
    for y in (FRONT, REAR):
        axle(v, y, .47 if not dead else .28, .84)
        for s in SIDES: # Inner wall of the wheel arch, or one sees through under the bonnet.
            leaf(v, 'void', [(s*.66, *p) for p in arch(y, .47, .63, 165, 15)][::-s], twin='stock')
    # Cab.
    back = -1.12 if cab == 'four' else -.34
    rows = [[(1.04, .96, 1.26), (.87, .60, 1.82)], [(1.04, back, 1.26), (.87, back-.02, 1.84)]]
    if cab == 'four':
        rows.append([(1.04, -2.38, 1.26), (.94, -2.36, 1.37)])
    loft(v, f, [both(r) for r in rows], cuts=cuts)
    slope = lambda x, t: (x*(1-.165*t), .96-.36*t, 1.26+.56*t) # On the windscreen.
    for s in SIDES:
        edges = [slope(s*.05, .14), slope(s*.96, .14), slope(s*.95, .90), slope(s*.05, .90)][::-s]
        window(v, edges, None if dead else 'screen h')
        doors = ((.50, -.16), (-.28, -.94)) if cab == 'four' else ((.46, -.22),)
        for i, (front, rear) in enumerate(doors):
            wall = lambda y, z: (s*(1.04-.17*(z-1.26)/.57+.003), y, z)
            hole = [wall(rear+.06, 1.36), wall(front-(.06 if i else .02), 1.36), wall(front-(.06 if i else .20), 1.74),
                    wall(rear+.06, 1.74)][::s]
            window(v, hole, None if dead else f'side pane {cab} {i}')
            if dead and (s, i) == (1, 0):
                v.box('void', (s*1.082, (front+rear)/2, .92), (.01, .62, .62), twin='stock')
                with v.moved(at(s*1.10, front, .60, -s*1.0)): # A door hangs open.
                    v.box(f, (s*.02, -.34, .30), (.05, .68, .66), cuts=(1, 2, 2))
            elif not dead:
                v.box(f, (s*1.085, (front+rear)/2, .92), (.035, front-rear-.03, .68), .01, 1, twin=f'door h {i} {cab}',
                      hide=[X*-s])
                handle(v, 'chassis', (s*1.10, rear+.10, 1.12), (s*1.10, rear+.24, 1.12), X*s, .035, .010)
                for z in (.72, 1.06):
                    v.box('chassis', (s*1.105, front-.02, z), (.02, .10, .05), twin='stock')
        if not dead:
            mirror(v, (s*1.02, .72, 1.42), (s*1.27, .82, 1.50))
    if not dead:
        for s in SIDES:
            v.rod('gunmetal', [(s*.72, .985, 1.30), (s*.40, .80, 1.60)], .009, 3)


def humvee_wheels(v, f, dead=False):
    for s in SIDES:
        for y in (FRONT, REAR):
            if dead:
                tyre(v, s*.90, y, .26, .47, .30, s, .215, f, lean=s*.2*(y > 0), flat=True)
            else:
                tyre(v, s*.90, y, .47, .47, .32, s, .215, f, 26, lean=.06 if y > 0 else 0)


def shield(v, f, dead=False):
    """Armoured ring round the gunner."""
    low = -.14 if dead else 0
    pipe(v, f, (0, -.42, 1.83), Z, [(.50, low), (.50, .05), (.42, .05), (.42, low)], 18)
    if dead:
        pipe(v, 'void', (0, -.42, 1.83), Z, [(.42, .045), (0, .045)], 14)
    corners = [(-.56, -.72), (-.56, -.12), (-.30, .16), (.30, .16), (.56, -.12), (.56, -.72)]
    for i, (a, b) in enumerate(zip(corners, corners[1:])):
        if dead and i in (1, 4):
            continue
        a, b = Vector((*a, 0)), Vector((*b, 0))
        middle = Vector((0, -.42, 0))
        lean = lambda p, z: p+(middle-p)*.16*z/.46+Z*(1.88+z)
        plate = [lean(b, 0), lean(a, 0), lean(a, .46), lean(b, .46)]
        with v.moved(turned_about((0, -.4, 1.9), .4 if dead and i == 2 else 0)):
            leaf(v, f, plate, .022, twin=f'shield {i in (2,)} {i in (0, 4)}')
            if i == 2:
                continue
            q = [p.lerp(sum(plate, Vector())/4, .42) for p in plate]
            window(v, [p+(b-a).cross(Z).normalized()*-.004 for p in q], f'shield pane {i in (0, 4)}', f)


def humvee(v):
    v.model('Humvee')
    f = 'tan'
    humvee_body(v, f)
    humvee_wheels(v, f)
    shield(v, f)
    heavy_gun(v, at(0, .02, 2.18))
    # Air intake, antennas, brush guard, load on the back.
    pipe(v, f, (.98, .78, 1.24), Z, [(.075, 0), (.075, .52), (.12, .54), (.12, .66), (0, .68)], 10)
    for s in SIDES:
        antenna(v, (s*.96, -2.30, 1.28), 2.4, (0, -.25), f)
    rack(v, 'chassis', [(-.86, 2.30, .72), (-.86, 2.52, .74), (.86, 2.52, .74), (.86, 2.30, .72)], (.02, .24, .46))
    for x in (-.32, .32):
        v.rod('chassis', [(x, 2.52, .74), (x, 2.52, 1.20)], .013, 4)
    back = Matrix.Rotation(.355, 4, 'X')
    pack(v, at(-.45, -1.72, 1.60, .1)@back, (.62, .48, .34))
    pack(v, at(.30, -1.62, 1.64, -.2)@back, (.70, .46, .36))
    roll(v, (-.62, -2.14, 1.55), (.62, -2.14, 1.55), .11, 'canvas tan')
    with v.moved(at(0, -2.62, 1.08)@Matrix.Rotation(-pi/2, 4, 'Z')):
        tyre(v, 0, 0, 0, .47, .30, 1, .215, f, 26)
    v.box('chassis', (0, -2.47, 1.06), (.30, .08, .30), twin='stock')
    jerrycan(v, at(-.82, -2.55, .80), 'tan')
    for s in SIDES:
        for k in range(8):
            v.box('dark', (s*1.002, -1.42-k*.075, 1.41-k*.012), (.012, .03, .12), twin='stock',
                  place=turned_about((s*1.0, 0, 1.4), -s*.22, 'Y'))
        mark(v, 'bolts 5 5', (s*1.10, .17, .92), Y*s, Z, (.58, .62), .04, only=['tan'], strength=.55, relief=.002)
        mark(v, 'star black', (s*1.10, .17, .98), Y*s, Z, (.22, .22), .04, only=['tan'], strength=.4)
        mark(v, 'no step', (s*1.05, 1.42, 1.17), Y*s, Z, (.24, .045), .12, only=['tan'], strength=.6)
    mark(v, 'unit humvee', (.50, 2.41, .67), -X, Z, (.52, .067), .05, only=['tan'], strength=.8)
    mark(v, 'bumper humvee', (-.55, 2.41, .67), -X, Z, (.32, .072), .05, only=['tan'], strength=.8)
    mark(v, 'bumper humvee', (.45, -2.49, .72), X, Z, (.36, .081), .05, only=['tan'], strength=.8)


def humvee_sag(p):
    k = max(0, 1-(p.x/1.0)**2)*max(0, 1-((p.y+.3)/1.1)**2)*(p.z > 1.5)
    return 0, 0, -.30*k-.05*(p.z > 1.2)


def humvee_wreck(v):
    v.model('HumveeWreck')
    with v.wreck(CHAR, None, .62):
        with v.moved(at(0, 0, 0)@Matrix.Rotation(.02, 4, 'Y')):
            humvee_wheels(v, 'tan', True)
    with v.wreck(CHAR, crumple(.09, .55, 3, humvee_sag), .62):
        with v.moved(at(0, 0, -.20)@Matrix.Rotation(.035, 4, 'Y')@Matrix.Rotation(-.015, 4, 'X')):
            humvee_body(v, 'tan', 'four', True)
            with v.moved(at(.05, -.05, -.30)@turned_about((0, -.4, 1.85), .30)@turned_about((0, -.4, 1.85), .2, 'Y')):
                shield(v, 'tan', True)
                heavy_gun(v, at(.02, .02, 2.10)@Matrix.Rotation(-.55, 4, 'X'))
        with v.moved(at(1.95, .6, .06, .5)):
            v.box('tan', (0, 0, 0), (.62, .72, .05), cuts=(2, 2, 1))
        scraps(v, 'burnt sheet', 10, 1.7, 2.8)
    for p, r in (((0, 1.6, 1.0), 1.1), ((0, -.2, 1.4), 1.3)):
        v.spot('soot', p, r, .9)


# -- light vehicle with missiles --------------------------------------------------------------

def avenger_bed(v, f, dead=False):
    v.box(f, (0, -1.38, 1.30), (2.06, 2.02, .07), .012, 1, cuts=(3, 3, 1) if dead else None)
    for s in SIDES:
        v.box(f, (s*1.04, -1.38, 1.38), (.05, 2.02, .16), .01, 1, twin='bed side')
        v.box(f, (s*.80, -.62, 1.52), (.42, .40, .36), .02, 1, twin='bed box')
    v.box('chassis', (.62, -2.25, 1.50), (.62, .36, .34), .02, 1)
    v.box('green grille', (.62, -2.435, 1.50), (.52, .02, .26), hide=[Y])


def avenger_turret(v, f, dead=False):
    y = -1.40
    pipe(v, 'chassis', (0, y, 1.33), Z, [(.62, 0), (.62, .08), (.56, .10), (0, .10)], 20)
    outline = lambda x, front, rear, z: [(-x, y+rear, z), (x, y+rear, z), (x, y+front, z), (-x, y+front, z)]
    loft(v, f, [outline(.44, .44, -.50, 1.42), outline(.47, .56, -.60, 1.66), outline(.47, .60, -.62, 2.02),
                outline(.40, .06, -.60, 2.50),
                outline(.36, -.06, -.52, 2.54)], cuts=(.4, .4) if dead else ())
    slope = lambda x, t: (x*(1-.15*t), y+.60-.54*t, 2.02+.48*t)
    # The canopy of the gunner: one wide pane and two at the sides.
    window(v, [slope(.42, .08), slope(-.42, .08), slope(-.42, .94), slope(.42, .94)], None, f)
    for s in SIDES:
        side = [(s*.478, y-.08, 2.04), (s*.478, y+.50, 2.04), (s*.418, y+.08, 2.42), (s*.418, y-.08, 2.42)][::s]
        window(v, side, None if dead else 'canopy side', f)
        v.box(f, (s*.475, y-.20, 1.80), (.05, .44, .34), .01, 1, twin='turret lid')
        # Launch pod on its arm.
        droop = (turned_about((s*.55, y-.1, 2.28), -.38 if s > 0 else .20)@
                 turned_about((s*.55, y-.1, 2.28), s*.22, 'Y')) if dead else Matrix()
        with v.moved(droop@turned_about((0, y-.12, 2.30), .16)):
            v.box('chassis', (s*.54, y-.12, 2.26), (.26, .30, .30), .03, 1, twin='pod arm')
            v.box(f, (s*.84, y-.06, 2.34), (.44, 1.52, .46), .035, 1, twin='pod', cuts=(1, 3, 1) if dead else None)
            for k in range(3):
                v.box(f, (s*.84, y-.58+k*.52, 2.34), (.47, .05, .49), .008, 1, twin='pod band')
            for dx in (-.105, .105):
                for dz in (-.11, .11):
                    p = (s*.84+dx, y+.70, 2.34+dz)
                    if dead:
                        pipe(v, 'void', p, Y, [(.085, .003), (0, .003)], 10, twin='tube end')
                    else:
                        pipe(v, 'dark', p, Y, [(.088, 0), (.088, .02), (.076, .02), (.070, .004), (0, .004)], 12,
                             twin='tube end')
                        pipe(v, 'dark', (p[0], y-.82, p[2]), -Y, [(.080, 0), (.080, .015), (0, .015)], 10,
                             twin='tube tail')
            if s > 0: # Machine gun below the right pod.
                v.box('gunmetal', (.80, y+.02, 1.98), (.12, .62, .16), .01, 1)
                pipe(v, 'gunmetal', (.80, y+.33, 1.99), Y, [(.045, 0), (.045, .30), (.020, .32), (.018, .98),
                                                            (.028, 1.0), (.028, 1.10), (0, 1.10)], 8)
                v.box(f, (.62, y-.05, 1.98), (.22, .36, .26), .015, 1)
            elif not dead: # Heat camera and range finder below the left one.
                v.box(f, (-.80, y+.06, 1.95), (.34, .44, .30), .03, 1)
                pipe(v, 'prism', (-.86, y+.28, 1.97), Y, [(.09, 0), (.09, .025), (0, .012)], 12)
                pipe(v, 'prism', (-.71, y+.28, 1.92), Y, [(.045, 0), (.045, .025), (0, .012)], 9)
    if not dead:
        antenna(v, (.30, y-.55, 2.52), 1.9, (0, -.15), 'green')
        eye(v, f, (0, y-.40, 2.58), Y, .06)


def avenger(v):
    v.model('Avenger')
    f = 'camouflage'
    humvee_body(v, f, 'two')
    humvee_wheels(v, 'green')
    avenger_bed(v, f)
    pipe(v, 'green', (.98, .78, 1.24), Z, [(.05, 0), (.05, .48), (.08, .50), (.08, .60), (0, .62)], 9)
    antenna(v, (-.98, -.50, 1.30), 2.6, (0, -.25), 'green')
    roll(v, (-.95, -2.20, 1.44), (.10, -2.20, 1.44), .10)
    jerrycan(v, at(-.90, -2.52, .80))
    for s in SIDES:
        mark(v, 'star black', (s*1.10, .12, 1.0), Y*s, Z, (.20, .20), .04, only=['camouflage'], strength=.5)
    mark(v, 'unit avenger', (.50, 2.41, .67), -X, Z, (.52, .067), .05, only=[f], strength=.8)
    mark(v, 'bumper avenger', (-.55, 2.41, .67), -X, Z, (.32, .072), .05, only=[f], strength=.8)
    mark(v, 'bumper avenger', (.45, -2.49, .72), X, Z, (.36, .081), .05, only=[f], strength=.8)
    v.child('AvengerTurret', (0, -1.40, 1.33))
    avenger_turret(v, f)


def avenger_wreck(v):
    v.model('AvengerWreck')
    with v.wreck(CHAR, None, .62):
        humvee_wheels(v, 'green', True)
    with v.wreck(CHAR, crumple(.09, .55, 8, humvee_sag), .62):
        with v.moved(at(0, 0, -.20)@Matrix.Rotation(-.04, 4, 'Y')):
            humvee_body(v, 'camouflage', 'two', True)
            avenger_bed(v, 'camouflage', True)
    with v.wreck(CHAR, crumple(.05, .5, 4), .62):
        with v.moved(at(.12, -.18, -.34)@turned_about((0, -1.4, 1.4), .5, 'Z')@turned_about((0, -1.4, 1.4), -.24, 'Y')@
                     turned_about((0, -1.4, 1.4), .14)):
            avenger_turret(v, 'camouflage', True)
        scraps(v, 'burnt sheet', 10, 1.7, 2.8)
    for p, r in (((0, 1.6, 1.0), 1.1), ((0, -1.3, 1.6), 1.6)):
        v.spot('soot', p, r, .9)


# -- cargo truck ------------------------------------------------------------------------------

AXLES = 2.32, -1.28, -2.70


def truck_cab(v, f, dead=False):
    """Cab over the engine, of flat plates; its nose leans back."""
    side = [(1.84, 1.20), (3.12, 1.20), (3.40, 1.30), (3.44, 1.62), (3.06, 2.58), (2.90, 2.68), (1.88, 2.70),
            (1.80, 2.60)]
    side_view(v, f, side, 1.20, lambda y, z: 1-.075*max(0, z-1.62), (.6, .5) if dead else ())
    slope = lambda x, t: (x*(1-.075*.96*t), 3.44-.38*t, 1.62+.96*t)
    for s in SIDES:
        window(v, [slope(s*.05, .07), slope(s*1.10, .07), slope(s*1.10, .90), slope(s*.05, .90)][::-s],
               None if dead else 'screen t')
        wall = lambda y, z: (s*(1.2*(1-.075*max(0, z-1.62))+.004), y, z)
        window(v, [wall(2.02, 1.78), wall(3.08, 1.78), wall(2.86, 2.46), wall(2.02, 2.46)][::s],
               None if dead else 'side pane t')
        # Mudguard, step, door.
        v.sheet(f, [(1.62, .95), (1.70, 1.10), (2.0, 1.19)], .025, *sorted((s*.78, s*1.22)), twin='guard t')
        v.box(f, (s*1.0, 3.16, .98), (.42, .30, .44), .02, 1, twin='corner t')
        if not dead:
            handle(v, 'chassis', (s*1.205, 2.02, 1.66), (s*1.205, 2.18, 1.66), X*s, .04, .012)
            handle(v, 'chassis', (s*1.19, 1.92, 1.45), (s*1.12, 1.92, 2.3), X*s, .07, .014)
            mirror(v, (s*1.16, 3.0, 2.2), (s*1.46, 3.16, 2.12), wide=.20, high=.48)
            for k in range(2):
                v.box('chassis', (s*1.12, 2.98, .52+.30*k), (.30, .22, .03), twin='stock')
            lamp(v, (s*.88, 3.56, .95), Y, .10, 'green')
            lamp(v, (s*1.10, 3.55, .95), Y, .055, 'green', 'lamp amber')
            mark(v, 'door', (s*1.20, 2.42, 1.72), Y*s, Z, (1.20, 1.02), .10, only=[f], strength=.75, relief=-.004)
            mark(v, 'star black', (s*1.20, 2.40, 1.46), Y*s, Z, (.26, .26), .06, only=[f], strength=.6)
    v.box(f, (0, 3.45, .92), (2.42, .20, .32), .025, 1)
    v.box('green grille', (0, 3.43, 1.42), (1.30, .03, .24), hide=[-Y], twin=None)
    v.box('dark', (0, 3.32, 1.16), (1.5, .10, .16), twin='stock')
    for s in SIDES:
        eye(v, 'chassis', (s*.45, 3.57, .90), r=.10)
    if dead:
        return
    for x in (-.75, -.25, .25, .75):
        v.box('lamp amber', (x, 2.93, 2.695), (.12, .05, .04), hide=[-Z], twin='stock')
    for s in SIDES:
        v.rod('gunmetal', [(s*.30, 3.465, 1.70), (s*.72, 3.27, 2.18)], .010, 3)
    hatch(v, f, (.45, 2.35, 2.70), .36, .06)


def truck_frame(v, f, dead=False):
    for s in SIDES:
        v.box('chassis', (s*.42, -.10, .92), (.09, 6.6, .24), twin='rail t', cuts=(1, 7, 1) if dead else None)
        for y in AXLES:
            v.sheet('chassis', [(y-.55, 1.02), (y, .80), (y+.55, 1.02)], .06, *sorted((s*.56, s*.64)), twin='spring')
    for y in (-3.3, -2.0, -.2, 1.2):
        v.box('chassis', (0, y, .92), (.76, .10, .18), hide=[X, -X], twin='cross t')
    for y in AXLES:
        axle(v, y, .58 if not dead else .40, .95)
    v.rod('chassis', [(.05, 1.9, .80), (.05, -2.6, .62)], .05, 6, True)
    v.box('chassis', (0, 2.3, 1.0), (.70, 1.2, .36), .03, 1)
    if dead:
        v.box('burnt', (-.95, .55, .82), (.46, .70, .50), .05, 1, cuts=(2, 2, 2))
        return
    # Fuel tank, batteries, air cleaner, exhaust, spare wheel behind the cab.
    pipe(v, f, (-.93, 1.12, .86), -Y, [(0, 0), (.24, .01), (.27, .04), (.27, .96), (.24, .99), (0, 1.0)], 14)
    v.box(f, (.95, .74, .86), (.46, .62, .46), .02, 1)
    v.box(f, (.95, .06, .86), (.46, .56, .46), .02, 1)
    pipe(v, f, (.86, 1.52, 1.30), Z, [(.19, 0), (.19, .62), (.14, .66), (.10, .68), (.10, 1.0), (.17, 1.02),
                                      (.17, 1.16), (0, 1.20)], 12)
    pipe(v, 'gunmetal', (-.98, 1.54, 1.20), Z, [(.07, 0), (.12, .06), (.12, .80), (.06, .86), (.06, 1.62), (.045, 1.62),
                                                (.045, 1.5), (0, 1.5)], 10)
    with v.moved(at(-.18, 1.47, 1.86)@Matrix.Rotation(pi/2, 4, 'Z')):
        tyre(v, 0, 0, 0, .585, .36, 1, .27, f, 20)
    for s in SIDES:
        flap(v, s*1.0, -3.36, .42, 1.25, .46)


def truck_bed(v, f, dead=False):
    v.box(f, (0, -1.18, 1.42), (2.42, 4.56, .10), .015, 1, cuts=(3, 7, 1) if dead else None)
    for s in SIDES:
        if dead and s > 0:
            with v.moved(at(s*1.35, -1.18, 1.30)@Matrix.Rotation(s*2.5, 4, 'Y')):
                v.box(f, (0, 0, .28), (.05, 4.50, .54), cuts=(1, 9, 1))
        else:
            v.box(f, (s*1.19, -1.18, 1.74), (.05, 4.50, .54), .008, 1, twin='board t', cuts=(1, 9, 1) if dead else None)
            for k in range(6):
                v.box(f, (s*1.225, .96-k*.856, 1.74), (.035, .07, .54), twin='stock')
    for y, name in ((1.08, 'head'), (-3.44, 'tail')):
        v.box(f, (0, y, 1.74), (2.36, .05, .54), .008, 1, cuts=(4, 1, 1) if dead else None)
    bow = [(-1.18, 1.98), (-1.18, 2.72), (-1.04, 2.98), (-.60, 3.12), (0, 3.16), (.60, 3.12), (1.04, 2.98),
           (1.18, 2.72), (1.18, 1.98)]
    ys = [1.06-.5625*i for i in range(9)]
    if dead: # Bare bows, bent by the heat.
        for i, y in enumerate(ys[::2]):
            v.rod('burnt', [(x, y+.3*sin(i*2+x), z-(.35+.25*(i % 2))*max(0, z-2)) for x, z in bow], .022, 5)
        for x, z in ((-1.18, 2.4), (1.18, 2.2)):
            v.rod('burnt', [(x, y+.2, z-.1*(k % 3)) for k, y in enumerate(ys[::2])], .018, 4)
        v.heap('charcoal', (0, -1.2), 1.0, 1.9, .28, 3, 14, .5, .02, low=1.47)
        return
    rows = []
    for k, y in enumerate(ys):
        slack = .045 if k % 2 else 0
        rows.append([(x*(1-slack*.7), y, z-slack*(z > 2.8)*1.4) for x, z in bow][::-1])
    v.skin('canvas green', rows, split=(2, 1))
    for y, way in ((1.06, 1), (-3.44, -1)):
        face = [(x, y, z) for x, z in bow][::way]
        if way > 0:
            leaf(v, 'canvas green', face[::-1], .02)
        else: # The rear flap is rolled up half way: it is dark inside.
            leaf(v, 'void', [(1.17, y+.014, 1.98), (-1.17, y+.014, 1.98), (-1.17, y+.014, 2.7),
                             (1.17, y+.014, 2.7)][::-1], .01)
            high = [(x, y, max(z, 2.62)) for x, z in bow]
            leaf(v, 'canvas green', high, .02)
            roll(v, (-1.12, y-.03, 2.60), (1.12, y-.03, 2.60), .075, 'canvas green')
    for s in SIDES:
        for k in range(8):
            v.rod('strap', [(s*1.195, .9-k*.58, 2.10), (s*1.225, .9-k*.58, 1.62)], .010, 3)
        v.box('lamp red', (s*1.02, -3.475, 1.30), (.18, .03, .09), twin='stock')
    v.box('wood', (.35, -2.75, 1.82), (.9, .9, .70), .01, 1)


def cargo_truck(v):
    v.model('CargoTruck')
    f = 'camouflage'
    truck_cab(v, f)
    truck_frame(v, 'green')
    truck_bed(v, f)
    for s in SIDES:
        for i, y in enumerate(AXLES):
            tyre(v, s*1.0, y, .585, .585, .39, s, .27, 'green', lean=.05 if i == 0 else 0)
    antenna(v, (-1.0, 1.92, 2.70), 2.0, (0, -.3), 'green')
    mark(v, 'unit truck', (.55, 3.56, .95), -X, Z, (.60, .077), .05, only=[f], strength=.8)
    mark(v, 'bumper truck', (-.55, 3.56, .95), -X, Z, (.36, .081), .05, only=[f], strength=.8)
    mark(v, 'bumper truck', (-.80, -3.47, 1.80), X, Z, (.36, .081), .05, only=[f], strength=.8)
    mark(v, 'pressure', (1.21, 1.92, 1.32), Y, Z, (.20, .04), .05, only=[f], strength=.8)


def cargo_truck_wreck(v):
    v.model('CargoTruckWreck')
    drop = .585-.32
    with v.wreck(CHAR, None, .62):
        for s in SIDES:
            for i, y in enumerate(AXLES):
                if (s, i) != (1, 0):
                    tyre(v, s*1.0, y, .32, .585, .36, s, .27, 'green', 20, flat=True, lean=.1 if i == 0 else 0)
        with v.moved(at(1.9, 2.9, .17, .3)@Matrix.Rotation(-1.5, 4, 'Y')):
            tyre(v, 0, 0, 0, .585, .30, 1, .27, 'green', 20, flat=True)
    def sag(p):
        bed = max(0, 1-((p.y+1.0)/2.2)**2)*(p.z > .7)
        roof = max(0, 1-(p.x/1.1)**2)*max(0, 1-((p.y-2.4)/.8)**2)*(p.z > 2)
        return 0, 0, -.22*bed-.30*roof
    with v.wreck(CHAR, crumple(.07, .7, 12, sag), .62):
        with v.moved(at(0, 0, -drop)):
            with v.moved(turned_about((0, 2.3, .6), .05, 'Y')@turned_about((0, 2.3, .6), -.05)):
                truck_cab(v, 'camouflage', True)
            truck_frame(v, 'green', True)
            truck_bed(v, 'camouflage', True)
        scraps(v, 'burnt sheet', 9, 2.1, 3.8)
    for p, r in (((0, 2.6, 1.8), 1.6), ((0, -1.2, 1.6), 2.4)):
        v.spot('soot', p, r, .9)

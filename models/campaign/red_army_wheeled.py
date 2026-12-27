"""Transport: the eight-wheeled carrier with a boat-shaped hull and a small conical turret."""
from math import radians

from mathutils import Matrix, Vector
from red_army_tank import gun
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import bolted, door, hatch, lamp, line, number, raised, seam, wheel, axle, whip


def transport_hull(v, wreck):
    # Tub between the wheels, shoulders over them, sides that lean in up to the roof.
    v.hull('under', [(s*a, y, z) for s in SIDES for a, y, z in ((.90, 2.75, .52), (.90, -3.35, .52), (.93, 3.2, .92),
            (.93, -3.66, .92), (.93, 3.2, 1.22), (.93, -3.66, 1.22))], density=.7)
    belt = 1.24
    points = [(1.43, 2.95, belt), (1.43, -3.55, belt), (1.43, 2.95, belt+.07), (1.43, -3.60, belt+.07),
            (.98, 1.62, 2.02), (1.0, -3.42, 2.02), (1.06, 2.28, 1.80),
              (1.02, 3.82, 1.28), (1.02, 3.80, 1.18), (1.10, -3.80, belt), (1.10, -3.82, belt+.07)]
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in points], r=.015)
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in ((1.02, 3.80, 1.20), (.96, 3.02, .56), (.96, 2.6, .52),
            (.96, 2.6, 1.20))])
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in ((1.05, -3.80, 1.25), (.93, -3.50, .56),
            (.93, -3.2, .52), (.93, -3.2, 1.25))])
    side = Vector((.43, 0, -.71)).normalized()
    for s in SIDES:
        tilt = Vector((-side.x*s, 0, -side.z))
        front = s > 0 # Drawings start at the rear on the right side, at the front on the left one.
        def at(y, w): # Millimetres along the side for a place y.
            return (y+3.5)*1000-w/2 if front else (3.0-y)*1000-w/2
        body = door(at(.05, 720), 160, 720, 600, s)+line((40, 800), (6460, 800), wide=16)
        for y in (1.05, -.95, -1.75):
            body += seam(at(y, 300), 250, 300, 240, 30)+raised(at(y, 200), 300, 200, 140, 60, '#d8d8d8')
        body += raised(at(2.15, 330), 170, 330, 210, 40, '#c4c4c4')+raised(at(2.15, 250), 215, 250, 110, 20,
                '#141414')+bolted(at(-1.2, 1700), 120, 1700, 640, 340)
        v.relief(body, (s*1.215, -.25, 1.665), Y*s, tilt, (6.5, .84), .016, .20, )
    nose = Vector((0, -1.5, .53)).normalized()
    v.relief(seam(260, 120, 1500, 1050, 60)+raised(330, 200, 1360, 60, 20, '#d0d0d0')+raised(330, 1010, 1360, 60, 20,
            '#d0d0d0')+raised(960, 260, 90, 740, 20, '#c0c0c0')
             + bolted(260, 120, 1500, 1050, 250), (0, 3.05, 1.53), -X, nose, (2.02, 1.45), .016, .16)
    v.relief(raised(120, 60, 720, 190, 20, '#c0c0c0')+raised(980, 60, 720, 190, 20, '#c0c0c0')+raised(170, 100, 620,
            110, 15, '#121212')+raised(1030, 100, 620, 110, 15, '#121212'),
             (0, 1.95, 1.91), -X, Vector((0, -.66, .22)).normalized(), (1.82, .34), .018, .10)
    v.relief(hatch(560, 560, 240)+hatch(1400, 560, 240)+seam(330, 1900, 1300, 760, 60)+line((980, 1900), (980, 2660),
            wide=14)+hatch(500, 3150, 170)+hatch(1460, 3150, 170)
             + ''.join(raised(280+i*720, 3620, 620, 1120, 20, '#565656')+''.join(raised(300+i*720, 3660+k*86, 580, 42,
                     6, '#131313') for k in range(12)) for i in range(2)),
             (0, -.90, 2.02), X, Y, (1.96, 5.0), .016, .04)
    v.relief(door(200, 180, 620, 520)+door(980, 180, 620, 520, -1)+raised(660, 800, 460, 260, 60, '#a8a8a8')+bolted(60,
            60, 1680, 1000, 260), (0, -3.76, 1.46), X, Z, (1.8, 1.10), .016, .22)
    for s in v.pair('transport hull'):
        v.box('under', (1.18, -.30, 1.225), (.48, 6.5, .03), density=.6)
        # Long cowls of the exhaust along the upper edge of the rear.
        v.lathe('green', [(0, -3.60), (.13, -3.58), (.16, -3.50), (.155, -2.0), (.11, -1.52), (0, -1.50)],
                (1.08, 0, 1.96), Y, 10, density=.8)
        for y in (-3.3, -2.7, -2.1)*(not wreck):
            v.lathe('deep', [(.14, y-.03), (.172, y-.03), (.172, y+.03), (.14, y+.03)], (1.08, 0, 1.96), Y, 10,
                    density=.6, twin='cowl strap')
        v.tube('green', [(1.10, 1.35, 1.93), (1.15, 1.35, 1.99), (1.15, -.85, 1.99), (1.10, -.85, 1.93)], .016, 4,
                density=.6)
        v.tube('steel', [(.72, 3.62, 1.02), (.72, 3.84, 1.0), (.72, 3.86, 1.14), (.72, 3.74, 1.18)], .03, 5, density=.7)
        v.box('red lens', (.98, -3.67, 1.62), (.12, .16, .14))
        if not wreck:
            lamp(v, (1.05, 2.72, 1.72), Y, .10)
            v.box('green', (1.05, 2.62, 1.64), (.14, .20, .16), .02, 1)
            v.box('amber', (1.24, 2.70, 1.50), (.08, .06, .08))
            v.tube('black', [(.90, 2.70, 1.58), (.90, 2.84, 1.80), (1.20, 2.84, 1.80), (1.20, 2.70, 1.52)], .012, 4,
                    density=.5)
            v.tube('black', [(1.03, 2.10, 1.80), (1.34, 2.18, 2.0), (1.34, 2.18, 1.92)], .012, 4, density=.5)
            v.box('black', (1.34, 2.19, 1.96), (.15, .04, .22), .015, 1)
    if not wreck:
        # Tow rope.
        v.tube('steel', [(-.95, 3.55, 1.38), (-1.30, 2.6, 1.42), (-1.40, 1.2, 1.40), (-1.38, .4, 1.36)], .018, 5,
                density=.6)
        for x, y in ((.62, -1.2), (-.62, -1.2)):
            v.box('green', (x, y, 2.05), (.50, .66, .06), .015, 1, twin='roof lid')
        v.box('green', (0, -2.35, 2.07), (.9, .42, .10), .02, 1)


def transport_turret(v, wreck, lift=8):
    """A cone with a gun of 14.5 mm. The pivot stands at y = .92."""
    y = .92
    with v.placed(Matrix.Translation((0, y, 0))):
        v.lathe('green', [(.70, 2.03), (.70, 2.07), (.64, 2.10), (.36, 2.44), (.30, 2.48), (0, 2.49)], axis=Z, n=20)
        v.box('deep', (0, .40, 2.27), (.38, .28, .26), .03, 1)
        v.box('green', (-.28, .26, 2.42), (.16, .26, .18), .02, 1)
        with v.placed(turned((.05, .46, 2.28), radians(lift))):
            gun(v, [(.050, .04), (.050, .34), (.028, .38), (.024, 1.42), (.036, 1.44), (.036, 1.56), (.016, 1.56),
                    (.016, 1.48), (0, 1.48)], finish='gun')
            v.lathe('gun', [(.022, .04), (.022, .52), (0, .52)], (-.12, 0, 0), Y, 6, density=.8)
        for i in range(6): # Smoke, behind the cone.
            if wreck and i % 2:
                continue
            v.tube('deep', [(-.40+i*.16, -.42-(.06 if 0 < i < 5 else 0), 2.24),
                    (-.40+i*.16, -.60-(.06 if 0 < i < 5 else 0), 2.42)], .042, 7, density=.7, twin='smoke tube'
                    if not wreck else None)
        if not wreck:
            v.box('glass', (-.28, .395, 2.44), (.11, .012, .10))
            lamp(v, (.34, .26, 2.50), Y, .085)


def transport(v, wreck=False):
    if wreck:
        dent = crumple(.085, 1.2, 91)
        v.model('TransportWreck', 0, True, lambda p: p+dent(p)*min(1, p.z)-Vector((0, 0, min(p.z*.5, .25)+.16*max(0,
                1-abs(p.y+1.0)/2)*max(0, min(1, p.z-1.3))*max(0, 1-abs(p.x)/1.4)*2)))
    else:
        v.model('Transport', 1)
    v.centre(v.now['name'], -3.82, 3.82)
    transport_hull(v, wreck)
    for k, y in enumerate((2.36, .98, -.92, -2.30)):
        axle(v, y, .56, .95)
        for s in SIDES:
            wheel(v, 'btr', s*1.205, y, lost=(k, s) in ((1, 1), (3, 1), (2, -1)), turn=k*.9+s)
    if not wreck:
        whip(v, .72, -3.1, 2.02, 2.6)
        for s in SIDES:
            number(v, '263', (s*1.22, -2.55, 1.62), Y*s, Vector((-s*.43, 0, .71)).normalized(),
                    (.50, .25), .14)
        v.child('TransportTurret', (0, .92, 2.03), 'Transport')
        transport_turret(v, False)
        return
    with v.straight():
        v.lathe('void', [(.62, 1.775), (0, 1.775)], (0, .92, 0), Z, 16)
    with v.placed(Matrix.Translation((.30, -.45, 1.78))@Matrix.Rotation(radians(-14), 4, 'Y')
            @Matrix.Rotation(radians(12), 4, 'X')@Matrix.Rotation(radians(-38), 4, 'Z')@Matrix.Translation((0, -.92,
            -2.03))):
        transport_turret(v, True, -10)
    v.gash((1.22, 1.55, 1.62), Vector((1, 0, .5)), .34, 4)
    v.gash((-.30, -2.5, 2.03), Z, .52, 3)
    v.box('burnt', (1.62, .05, .90), (.05, .74, .60), place=None) # The side door hangs down.
    v.box('burnt', (.62, -1.35, 2.22), (.50, .05, .56), place=None)
    v.spot('ash', (0, -1.2, 2.0), 1.6, .9)
    v.spot('soot', (0, 2.4, 1.7), 1.2, .8)
    v.spot('ash', (0, -2.9, 1.9), 1.0, .8)


VEHICLES = (('Transport', transport),)

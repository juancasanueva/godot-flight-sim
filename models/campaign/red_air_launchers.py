"""LongLauncher and MediumLauncher: a tractor with four tall tubes on its semitrailer, and four missiles on tracks."""
from math import cos, radians, sin, tau

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, box_ring, crumple, turned
from red_parts import (axle, bolted, bolts, door, hatch, jack, lamp, line, number, raised, ribs, seam, star, tracks,
    wheel, whip)
from red_trucks import tractor

TUBE = 7.75


def tube(v, burst=False):
    """A launch tube from its foot up: collars, stiffening rings, domed lid."""
    r = .485
    line_ = [(0, .02), (.40, .02), (r, .10), (r+.055, .12), (r+.055, .34), (r, .37)]
    for z in (1.30, 2.50, 3.76, 5.00, 6.15)[::2 if v.burnt else 1]:
        line_ += [(r, z), (r+.042, z+.055), (r, z+.11)]
    line_ += [(r, 7.28), (r+.05, 7.31), (r+.05, 7.58)]
    if burst:
        line_ = line_[:12]+[(r, 3.9)] # Up to its second collar.
        v.lathe('grey', line_+[(r-.03, 3.9), (r-.03, .5), (0, .5)], axis=Z, n=18, density=.8)
        return
    line_ += [(r-.02, 7.62), (r*.72, 7.70), (0, TUBE)]
    v.lathe('grey', line_, axis=Z, n=14 if v.burnt else 16, density=.9)
    v.relief(''.join(f"<path d='M600 600 L{600+430*cos(tau*i/8):.0f} {600+430*sin(tau*i/8):.0f}' stroke='#e0e0e0' stroke-width='40'/>" for i in range(8))
             + bolts([(600+470*cos(tau*i/16), 600+470*sin(tau*i/16)) for i in range(16)], 18), (0, 0, TUBE), X, Y, (1.2,
                     1.2), .018, .2)


def tubes(v, y, wreck):
    """Frame, clamps and the four tubes raised on end at y."""
    places = [(s*.93, y-k*1.13) for k in (0, 1) for s in SIDES]
    if not wreck:
        for i, (x, b) in enumerate(places):
            with v.twinned('tube'), v.placed(Matrix.Translation((x, b, .30))@Matrix.Rotation(i*.9, 4, 'Z')):
                tube(v)
        for x, b in places: # Feet on the ground.
            with v.twinned('foot'), v.placed(Matrix.Translation((x, b, 0))):
                v.lathe('under', [(.62, 0), (.62, .05), (.44, .09), (.44, .34), (.38, .34)], axis=Z, n=10, density=.6)
    m = y-.565
    top = 6.9 if not wreck else 2.6
    for s in SIDES: # Lattice between the pairs.
        for b in (m+.62, m-.62):
            v.box('green', (s*.30, b, (1.0+top)/2), (.12, .12, top-1.0), density=.7)
    steps = 6 if not wreck else 2
    for i in range(steps):
        a, b = 1.15+(top-1.3)*i/steps, 1.15+(top-1.3)*(i+1)/steps
        k = 1 if i % 2 else -1
        for s in SIDES:
            v.tube('green', [(s*.30, m-.60*k, a), (s*.30, m+.60*k, b)], .035, 4, density=.5)
        for q in (m-.62, m+.62):
            v.tube('green', [(-.28*k, q, a), (.28*k, q, b)], .03, 4, density=.5)
    for z in ((1.05, 3.95, 6.75) if not wreck else (1.05,)): # Clamps.
        v.box('deep', (0, m, z), (.74, 1.42, .16), .02, 1, density=.6, twin='yoke')
        if not wreck:
            for x, b in places:
                v.lathe('deep', [(.460, -.075), (.545, -.075), (.545, .075), (.460, .075)], (x, b, z), Z, 16,
                        density=.7, twin='clamp')


def long_launcher(v, wreck=False):
    if wreck:
        dent = crumple(.10, 1.5, 3)
        def bend(p):
            sag = .30*max(0, 1-abs(p.y+9.6)/4.5)
            q = p+dent(p)*min(1, p.z)+Vector((0, 0, -min(p.z*.5, .27)-sag*min(1, p.z)))
            if p.y > -2.7 and p.z > 1.9: # The roof of the cab came down on the seats.
                q += Vector((.12+.10*sin(p.y*3), -.10, -.34+.20*p.x))*min(1, p.z-1.9)
            return q
        v.model('LongLauncherWreck', 0, True, bend)
    else:
        v.model('LongLauncher', 0)
    v.centre(v.now['name'], -17.2, 0)
    tractor(v)
    # Neck of the trailer over the rear axles, with the cabin of the launch electronics.
    v.prism('green', [(-5.10, 1.62), (-5.10, 1.86), (-8.70, 1.90), (-9.60, 1.52), (-16.0, 1.52), (-16.0, 1.06),
            (-9.40, 1.06), (-8.90, 1.52)], -.62, .62, 'x', r=.02, n=1, density=.8)
    cabin = [(-1.18, 1.92), (1.18, 1.92), (1.18, 2.62), (.86, 2.98), (-.86, 2.98), (-1.18, 2.62)]
    v.prism('green', cabin, -8.10, -5.70, 'y', r=.04, n=1)
    for s in SIDES:
        v.relief(door(120, 60, 640, 600, s)+seam(840, 60, 1440, 600)+bolted(840, 60, 1440, 600, 200)+raised(1000, 160,
                420, 360, 20, '#d0d0d0')
                 + ''.join(raised(1560, 150+i*75, 560, 36, 8, '#161616') for i in range(6)), (s*1.18, -6.9,
                         2.28), Y*s, Z, (2.4, .72), .014)
    v.relief(seam(80, 80, 2040, 860, 90)+bolted(80, 80, 2040, 860, 260)+raised(700, 250, 800, 420, 60),
            (0, -5.70, 2.42), -X, Z, (2.2, 1.04), .014)
    if not wreck:
        for s in v.pair('neck drums'):
            v.lathe('deep', [(0, 0), (.24, .02), (.26, .06), (.26, .50), (.22, .55), (0, .56)], (.55, -5.68, 2.70), Y,
                    14, density=.8)
        v.box('deep', (0, -7.6, 3.04), (1.1, .7, .14), .03, 1)
        whip(v, -1.0, -8.0, 2.9, 3.6)
        for i in range(3): # Cables across the neck.
            v.tube('rubber', [(.3+i*.12, -8.1, 2.3), (.5+i*.12, -8.7, 2.0+i*.05), (.55+i*.1, -9.5, 1.62)], .03, 5,
                    bend=.25, steps=2, density=.5)
    # Lockers on both sides, platforms over the wheels.
    for s in v.pair('launcher lockers'):
        v.box('green', (.98, -10.35, 1.33), (.72, 1.60, .76), .03, 1)
        v.relief(door(40, 40, 720, 680, 1)+door(820, 40, 720, 680, -1), (1.34, -10.35, 1.33), Y, Z, (1.6, .76), .014)
        v.box('green', (1.02, -13.45, 1.55), (.66, 4.3, .10), .015, 1)
        v.relief(ribs(4300, 660, 14, 40), (1.02, -13.45, 1.60), Y, -X, (4.3, .66), .008)
        v.box('green', (.98, -11.65, 1.24), (.72, .66, .52), .02, 1)
        v.box('green', (1.0, -15.75, 1.36), (.70, .40, .46), .02, 1)
        v.box('red lens', (1.15, -15.97, 1.34), (.30, .04, .12))
        v.box('rubber', (1.02, -15.10, .92), (.56, .02, .50), density=.6)
        v.lathe('deep', [(0, -.44), (.13, -.44), (.17, -.40), (.17, .40), (.13, .44), (0, .44)], (.78, -9.35, 1.28), Y,
                12, density=.6)
    for k, y in enumerate((-13.0, -14.42)):
        axle(v, y, .67, 1.0)
        for s in SIDES:
            wheel(v, 'baz', s*1.09, y, lost=(k, s) == (0, -1), turn=k+s*.7)
    if wreck:
        launcher_ruin(v)
        return
    for x, y in ((1.28, -9.75), (-1.28, -9.75), (1.22, -15.85), (-1.22, -15.85)):
        jack(v, x, y, 1.30)
        v.box('green', (x*.82, y, 1.22), (.50, .16, .16), density=.7, twin='jack arm')
    tubes(v, -16.55, False)
    for s in v.pair('ram'): # The rams that raised them.
        v.tube('green', [(.30, -13.9, 1.55), (.30, -15.2, 3.0)], .10, 8, density=.7)
        v.tube('steel', [(.30, -15.2, 3.0), (.30, -16.5, 4.45)], .06, 8, density=.7)
    v.spot('soot', (0, -16.5, .4), 1.5, .75)
    number(v, '47', (1.32, -3.02, 2.6), Y, Z, (.42, .26))
    number(v, '214', (0, -.10, 1.52), -X, Z, (.46, .23), .20)
    v.draw(star(300), (1.31, -1.9, 2.05), Y, Z, (.30, .30), .10)
    v.draw(star(300), (-1.31, -1.9, 2.05), -Y, Z, (.30, .30), .10)


def launcher_ruin(v):
    """Two tubes fell across the trailer, one burst, one lies beside it."""
    tubes(v, -16.55, True)
    with v.straight():
        for at, turn, tip, burst in (((-.55, -15.2, 1.95), 0, 82, False), ((.95, -16.9, .10), 30, -6, True),
                ((2.35, -9.2, .56), 12, 90, False), ((-1.0, -17.2, .05), -40, 9, True)):
            with v.twinned(f'burst {burst}'), v.placed(Matrix.Translation(at)@Matrix.Rotation(radians(turn), 4, 'Z')
                    @Matrix.Rotation(radians(-tip), 4, 'X')):
                tube(v, burst)
    v.gash((1.19, -7.2, 1.98), X, .30, 1)
    v.gash((.2, -.42, 2.25), Vector((0, 1, .5)), .34, 2)
    v.box('burnt', (1.75, -1.0, 1.60), (.05, 1.0, 1.35), place=Matrix.Rotation(.0, 4, 'Z')) # The door hangs open.
    v.box('burnt', (-1.9, -6.4, .06), (1.3, 1.9, .05), place=None)
    v.spot('ash', (0, -7, 2.6), 1.6, .8)
    v.spot('soot', (0, -1.2, 2.5), 1.3, .9)
    v.spot('ash', (0, -14, 1.6), 1.5, .7)


# -- the tracked launcher ---------------------------------------------------------------------------

def missile(v, burnt=False):
    """5.5 m long, along +y from its tail: narrow wings, tail fins, pale nose."""
    r = .20
    v.lathe('missile', [(0, 0), (.15, 0), (.16, .04), (r, .10), (r, 4.05)], axis=Y, n=12, density=.9)
    v.lathe('white', [(r, 4.05), (r*.96, 4.40), (r*.78, 4.85), (r*.46, 5.28), (r*.14, 5.50), (0, 5.53)], axis=Y, n=12,
            density=.9)
    for k in range(4):
        with v.placed(Matrix.Rotation(tau*(k+.5)/4, 4, 'Y')), v.twinned('fins '+str(burnt)):
            v.prism('missile', [(r-.02, 1.55), (.43, 1.75), (.43, 2.35), (r-.02, 3.90)], -.012, .012, 'z', density=.8)
            v.prism('missile', [(r-.02, .08), (.42, .05), (.42, .38), (r-.02, .80)], -.014, .014, 'z', density=.8)


def medium_hull(v, wreck):
    """Tracked hull 7.2 m long; the engine at the rear."""
    v.hull('green', [(s*1.60, y, z) for s in SIDES for y, z in ((2.55, 1.10), (2.05, 1.70), (-3.45, 1.72),
            (-3.62, 1.55), (-3.62, 1.10))], density=1.)
    v.hull('under', [(s*1.01, y, z) for s in SIDES for y, z in ((3.30, .95), (2.70, .50), (-3.40, .50), (-3.70, .90),
            (-3.6, 1.15), (2.6, 1.15))], density=.6)
    v.hull('green', [(s*1.02, y, z) for s in SIDES for y, z in ((3.42, .98), (3.36, 1.10), (2.05, 1.68), (2.0, 1.0),
            (3.30, .90))])
    v.relief(seam(60, 60, 860, 700, 80)+seam(1080, 60, 860, 700, 80)+raised(180, 170, 380, 160, 20, '#2c2c2c')
            +raised(1240, 170, 380, 160, 20, '#2c2c2c')
             + bolted(60, 60, 1880, 1240, 230)+line((60, 860), (1940, 860), wide=26), (0, 2.74,
                     1.36), -X, Vector((0, -1.31, .58)), (2.0, 1.38), .016, .12)
    for s in SIDES:
        w = 5400
        v.relief(''.join(door(60+i*900, 60, 820, 400, 1 if i % 2 else -1) for i in range(3))+raised(2900, 60, 2300, 400,
                20, '#5a5a5a')
                 + ''.join(raised(2940, 90+i*62, 2220, 30, 5, '#141414') for i in range(6)), (s*1.60, -.72,
                         1.42), Y*s, Z, (5.4, .52), .016)
        v.box('under', (s*1.315, -.35, 1.085), (.585, 6.7, .05), density=.6) # Guard over the track.
    v.relief(''.join(raised(90+i*620, 80, 520, 1100, 20, '#303030') for i in range(4))
             + ''.join(raised(90, 120+i*85, 2380, 34, 5, '#a8a8a8') for i in range(13)), (0, -2.75, 1.715), X, Y, (2.6,
                     1.26), .014)
    v.relief(door(200, 40, 800, 420)+door(1300, 40, 800, 420, -1)+bolted(60, 30, 2280, 440, 230), (0, -3.62, 1.33), X,
            Z, (2.4, .5), .014, .1)
    for s in v.pair('buk hull'):
        v.box('rubber', (1.32, 2.86, .98), (.60, .03, .44), density=.6)
        v.sheet('green', [(2.45, 1.09), (2.85, 1.02), (3.02, .86)], .02, 1.02, 1.62, density=.8)
        v.sheet('green', [(-3.5, 1.09), (-3.85, 1.02), (-4.0, .82)], .02, 1.02, 1.62, density=.8)
        v.tube('steel', [(.62, 3.32, .72), (.62, 3.48, .74), (.62, 3.50, .86), (.62, 3.36, .92)], .032, 5, density=.7)
        v.box('red lens', (1.42, -3.64, 1.44), (.18, .05, .09))
        if not wreck:
            lamp(v, (.88, 3.02, 1.42), Vector((0, 1, .1)), .10)
            v.tube('black', [(.72, 3.02, 1.24), (.72, 3.16, 1.50), (1.02, 3.16, 1.50), (1.02, 3.02, 1.24)], .014, 4,
                    density=.5)
    v.tube('wood', [(-1.3, -3.78, 1.22), (1.3, -3.78, 1.22)], .10, 7, density=.8)


def medium_turret(v, wreck, angle=38):
    """Radar nose, body with the crew's hatches, and the rails behind."""
    high = 2.86
    v.lathe('under', [(1.18, 1.68), (1.18, 1.80), (0, 1.80)], axis=Z, n=24, density=.6)
    front = [(-1.12, 1.80), (1.12, 1.80), (1.22, 2.10), (1.22, 2.55), (.98, high), (-.98, high), (-1.22, 2.55),
            (-1.22, 2.10)]
    v.prism('green', front, -1.35, 1.70, 'y', r=.03, n=1)
    for s in SIDES:
        v.relief(door(80, 60, 900, 380)+seam(1080, 60, 900, 380)+bolted(1080, 60, 900, 380, 150)+door(2080, 60, 820,
                380, -1), (s*1.22, .18, 2.32), Y*s, Z, (3.0, .50), .014)
        v.box('green', (s*.94, -2.45, 2.12), (.42, 2.24, .62), .03, 1) # Beams that carry the rails.
        v.relief(door(60, 60, 950, 480)+door(1110, 60, 1000, 480, -1), (s*1.15, -2.45, 2.12), Y*s, Z, (2.2, .60), .014)
    v.relief(hatch(520, 700, 300)+hatch(1500, 1000, 280)+seam(200, 1500, 1500, 1200, 60)+bolted(200, 1500, 1500, 1200, 250)
             + raised(1250, 300, 420, 260, 30), (0, .18, high), X, Y, (1.9, 3.0), .018)
    v.box('deep', (0, -2.2, 1.92), (1.50, 2.6, .16), density=.6)
    # The nose: a deep glass-fibre cap.
    if not wreck:
        rings = [box_ring(1.12, 1.84, 2.84, 1.70, .20, 4)]
        for t in (radians(k) for k in (0, 24, 44, 59, 71, 81, 90)):
            d = .47*(1-cos(t))
            rings.append(box_ring(1.13-d*1.35, 1.84+d, 2.84-d, 2.25+1.30*sin(t), min(.499-d, .24+d*.6), 4))
        v.loft('radome', rings)
        v.box('deep', (0, 1.72, 2.34), (2.34, .10, 1.12), .02, 1, density=.8)
        v.lathe('green', [(.20, 0), (.20, .16), (.14, .24), (0, .25)], (-.62, .95, high), Z, 12)
        v.box('green', (.62, 1.10, high+.16), (.34, .40, .30), .03, 1)
        v.box('glass', (.62, 1.305, high+.18), (.24, .012, .18))
        whip(v, -.9, -1.0, high, 2.6)
        v.tube('black', [(-.2, .55, high), (-.2, .62, high+.42), (.75, .62, high+.42), (.75, .55, high)], .018, 4,
                density=.5)
    else:
        # The bare antenna mount.
        v.loft('burnt', [box_ring(1.05, 1.90, 2.78, 1.70, .20), box_ring(.96, 1.98, 2.70, 1.92, .2)])
        v.lathe('scorched', [(0, 0), (.42, 0), (.46, .06), (.40, .08), (.12, .02), (0, .02)], (0, 1.94, 2.34),
                Vector((.2, 1, -.1)), 14)
        v.gash((.2, .3, high+.01), Z, .45, 4)
    # Rails and missiles.
    pivot = Vector((0, -3.15, 2.52))
    v.box('green', (0, -3.15, 2.42), (1.9, .34, .30), .03, 1, density=.8)
    with v.placed(turned(pivot, radians(angle))):
        v.box('green', (0, 1.55, .02), (1.9, .16, .14), density=.7)
        v.box('green', (0, .20, .02), (1.9, .20, .16), density=.7)
        for i in range(4):
            x = -.84+i*.56
            if wreck and i in (1, 2):
                continue
            with v.placed(Matrix.Translation((x, 0, 0))), v.twinned('rail'):
                v.prism('deep', [(-.70, .08), (2.55, .08), (2.62, .22), (-.70, .22)], -.055, .055, 'x', density=.7)
                v.box('green', (0, -.62, .22), (.20, .34, .30), density=.7)
            if not wreck:
                with v.placed(Matrix.Translation((x, -.62, .22+.20))), v.twinned('missile'):
                    missile(v)
    if not wreck:
        for s in v.pair('buk ram'):
            v.tube('steel', [(.36, -1.7, 2.05), (.36, -1.95, 3.35)], .05, 6, density=.7)


def medium_launcher(v, wreck=False):
    if wreck:
        dent = crumple(.075, 1.3, 5)
        v.model('MediumLauncherWreck', 0, True, lambda p: p+dent(p)*min(1, p.z)-Vector((0, 0, .10*min(1, p.z))))
    else:
        v.model('MediumLauncher', 1)
    v.centre(v.now['name'], -3.9, 3.4)
    medium_hull(v, wreck)
    tracks(v, 'buk', 1.32, .48, [2.02, 1.10, .18, -.74, -1.66, -2.58], .355, (-3.32, .72, .30), (2.86, .66, .27),
            lost=1 if wreck else None)
    if not wreck:
        v.child('MediumLauncherTurret', (0, -.10, 1.72), 'MediumLauncher')
        medium_turret(v, False)
        number(v, '312', (1.22, -.95, 2.35), Y, Z, (.52, .26))
        number(v, '312', (-1.22, -.95, 2.35), -Y, Z, (.52, .26))
        return
    # The turret jumped off its ring and leans over the side.
    with v.straight():
        v.lathe('void', [(1.12, 1.735), (0, 1.735)], (0, -.1, 0), Z, 18)
        v.lathe('scorched', [(1.30, 1.71), (1.26, 1.80), (1.16, 1.80), (1.12, 1.71)], (0, -.1, 0), Z, 18)
    with v.placed(Matrix.Translation((.72, -.55, -.42))@Matrix.Rotation(radians(17), 4, 'Y')
            @Matrix.Rotation(radians(-6), 4, 'X')@Matrix.Rotation(radians(-24), 4, 'Z')):
        medium_turret(v, True, 8)
    with v.straight(), v.placed(Matrix.Translation((-2.55, -1.4, .24))@Matrix.Rotation(radians(17), 4,
            'Z')), v.twinned('fallen'):
        missile(v, True)
    v.gash((-1.635, .9, 1.38), -X, .32, 2)
    v.spot('ash', (0, -2.7, 1.8), 1.4, .9)
    v.spot('soot', (-1.6, .9, 1.4), .8, .9)
    v.spot('ash', (0, 0, 1.8), 1.3, .8)


VEHICLES = (('LongLauncher', long_launcher), ('MediumLauncher', medium_launcher))

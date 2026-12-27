"""The air defence battery of the defenders: launcher station with its eight-wheeled tractor, and the radar on the same
kind of trailer (like the MIM-104). The front of the radar is the side its array looks to."""
from math import cos, pi, radians, sin

from mathutils import Matrix, Vector

from blue_parts import (CHAR, SIDES, antenna, axle, both, cable, eye, flap, handle, hatch, lamp, leaf, loft, mark,
                        mirror, pipe, rack, scraps, side_view,
                        tyre, window)
from site_kit import X, Y, Z, at, crumple, turned_about

R, RIM, WIDE = .61, .27, .38 # Tyres of tractor and trailer.


# -- tractor ----------------------------------------------------------------------------------

TRACTOR = 6.95, 5.42, 1.88, .42 # Axles.
NOSE = 8.45


def tractor(v, f, dead=False):
    """Eight driven wheels, a low flat-faced cab far in front, the engine behind it."""
    for s in SIDES:
        v.box('chassis', (s*.44, 3.9, .98), (.10, 8.3, .28), twin='rail b', cuts=(1, 6, 1) if dead else None)
        for i, y in enumerate(TRACTOR):
            if dead:
                if (s, i) != (-1, 1):
                    tyre(v, s*1.02, y, RIM+.05, R, WIDE, s, RIM, f, 16, flat=True, lean=.08*s*(i < 2))
            else:
                tyre(v, s*1.02, y, R, R, WIDE, s, RIM, f, 18, lean=-.05*(i < 2))
        # Mudguards over each pair.
        for y in (6.18, 1.15):
            v.sheet(f, [(y+1.42, 1.02), (y+1.22, 1.27), (y-1.22, 1.27), (y-1.42, 1.02)], .03, *sorted((s*.80, s*1.23)),
                    twin='guard b')
    for y in TRACTOR:
        axle(v, y, RIM+.05 if dead else R, .95)
    # Cab: the wide windscreen leans forward at its foot, a chin of flat plates below it.
    side = [(7.10, 1.30), (8.05, 1.30), (8.38, 1.00), (NOSE, 1.32), (NOSE-.03, 1.72), (8.12, 2.50), (7.98, 2.58),
            (7.02, 2.58), (6.95, 2.50), (6.95, 1.45)]
    side_view(v, f, side, 1.22, lambda y, z: (1-.10*max(0, z-1.72))*(1-.16*max(0, y-7.75)), (.6, .5) if dead else ())
    k = lambda z, y: (1-.10*max(0, z-1.72))*(1-.16*max(0, y-7.75))
    slope = lambda x, t: (x*k(1.72+.78*t, NOSE-.03-.30*t), NOSE-.03-.30*t, 1.72+.78*t)
    for s in SIDES:
        window(v, [slope(s*.04, .06), slope(s*1.14, .06), slope(s*1.14, .92), slope(s*.04, .92)][::-s],
               None if dead else 'screen b')
        wall = lambda y, z: (s*(1.22*k(z, y)+.004), y, z)
        window(v, [wall(7.20, 1.76), wall(7.98, 1.76), wall(7.88, 2.40), wall(7.20, 2.40)][::s],
               None if dead else 'side pane b')
        if not dead:
            mirror(v, (s*1.10, 7.95, 2.2), (s*1.42, 8.16, 2.10), wide=.20, high=.46)
            lamp(v, (s*.80, 8.47, 1.20), Y, .10, f)
            lamp(v, (s*.98, 8.38, 1.20), Y, .055, f, 'lamp amber')
            handle(v, 'chassis', (s*1.225, 7.12, 1.60), (s*1.225, 7.26, 1.60), X*s, .04)
            mark(v, 'door', (s*1.20, 7.60, 1.72), Y*s, Z, (1.05, 1.02), .12, only=[f], strength=.7, relief=-.004)
            for i in range(2):
                v.box('chassis', (s*1.12, 7.6, .70+.28*i), (.26, .40, .03), twin='stock')
        eye(v, 'chassis', (s*.50, 8.46, .98), r=.10)
    v.box(f, (0, 8.30, .92), (2.05, .30, .20), .02, 1)
    v.box('tan grille', (0, 8.462, 1.40), (1.10, .03, .28), hide=[-Y])
    # Engine, exhaust, air cleaner, spare wheel, deck and fifth wheel.
    loft(v, f, [[(-.98, y, 1.28), (.98, y, 1.28), (.98, y, z), (.55, y, z+.12), (-.55, y, z+.12), (-.98, y, z)] for y,
                z in ((6.86, 2.02), (4.70, 1.92))],
         cuts=(.6, .7) if dead else ())
    for s in SIDES:
        v.box('tan grille', (s*.985, 5.75, 1.68), (.02, 1.5, .46), hide=[X*-s], twin='engine grille')
    if not dead:
        pipe(v, f, (.72, 4.52, 1.30), Z, [(.22, 0), (.22, .80), (.12, .86), (.12, 1.05), (.19, 1.07), (.19, 1.22),
                                          (0, 1.26)], 12)
        pipe(v, 'gunmetal', (-.80, 4.55, 1.30), Z, [(.13, 0), (.13, .95), (.07, 1.02), (.07, 1.62), (.05, 1.62),
                                                    (.05, 1.5), (0, 1.5)], 10)
        with v.moved(at(-.10, 4.50, 1.92)@Matrix.Rotation(pi/2, 4, 'Z')):
            tyre(v, 0, 0, 0, R, .36, 1, RIM, f, 16)
        pipe(v, f, (-1.0, 4.30, .98), -Y, [(0, 0), (.27, .02), (.30, .05), (.30, 1.35), (.27, 1.38), (0, 1.40)], 14)
        v.box(f, (1.0, 3.62, .98), (.44, 1.30, .52), .02, 1)
        hatch(v, f, (.4, 7.5, 2.58), .36, .06)
        antenna(v, (-1.0, 7.05, 2.58), 2.0, (0, -.3), f)
        for x in (-.7, -.2, .2, .7):
            v.box('lamp amber', (x, 8.02, 2.585), (.12, .05, .05), hide=[-Z], twin='stock')
    v.box(f, (0, 3.05, 1.18), (1.90, 1.9, .07), .01, 1, cuts=(2, 2, 1) if dead else None)
    v.box('chassis', (0, 1.15, 1.17), (1.30, 1.4, .10), .01, 1)
    pipe(v, 'gunmetal', (0, 1.15, 1.22), Z, [(.46, 0), (.46, .05), (0, .05)], 16)


# -- trailer ----------------------------------------------------------------------------------

def trailer(v, f, dead=False, wheels=(-5.35, -6.60), jacks=((-3.35, .3), (-7.75, -.3)), y0=2.05, y1=-8.35, tread=16):
    """Low bed with a raised neck, twin wheels, and four legs that carry it when it stands."""
    outline = [(y1, 1.08), (-2.55, 1.02), (-1.75, 1.32), (y0-.15, 1.32), (y0, 1.42), (y0, 1.56), (-1.55, 1.56),
               (-1.95, 1.40), (y1, 1.40)]
    for s in SIDES:
        side = [(s*.62, p) for p in outline]
        loft(v, 'chassis', [[(x, *p) for _, p in side] for x in (s*.50, s*.66)], cuts=(9., 1.5) if dead else (),
             twin='frame b')
    v.box(f, (0, (y1-1.95)/2, 1.43), (2.50, -1.95-y1, .06), .01, 1, cuts=(3, 7, 1) if dead else None)
    v.box(f, (0, (y0-1.55)/2, 1.59), (2.40, y0+1.55, .06), .01, 1, cuts=(3, 4, 1) if dead else None)
    for y in (y1+.05, -4.2, -2.3):
        v.box('chassis', (0, y, 1.24), (2.30, .12, .26), twin='cross b')
    pipe(v, 'chassis', (0, 1.15, 1.32), -Z, [(.10, 0), (.10, .10), (0, .10)], 10)
    for y in wheels:
        axle(v, y, RIM+.05 if dead else R, 1.0)
        for s in SIDES:
            if dead:
                tyre(v, s*1.02, y, RIM+.05, R, WIDE, s, RIM, f, 16, flat=True)
            else:
                tyre(v, s*1.05, y, R, R, WIDE*.8, s, RIM, f, tread)
    for s in SIDES:
        a, b = max(wheels)+.72, min(wheels)-.72
        v.sheet(f, [(a, 1.10), (a-.16, 1.30), (b+.16, 1.30), (b, 1.10)], .03, *sorted((s*.80, s*1.26)), twin='guard bt')
        flap(v, s*1.03, b+.02, .40, 1.08, .42)
        v.box('lamp red', (s*1.02, y1-.012, 1.24), (.34, .03, .11), hide=[Y], twin='stock')
        for i, (y, turn) in enumerate(jacks):
            # A leg swings out, its foot stands on a round plate.
            angle = (.55 if s > 0 else .21)*dead
            with v.moved(at(s*1.18, y, 1.18, s*turn)@Matrix.Rotation(-s*angle, 4, 'Y')):
                v.beam(f, (0, 0, 0), (s*1.45, 0, .02), .15, .20)
                v.beam(f, (s*.10, 0, -.22), (s*1.05, 0, -.10), .08, .08)
                pipe(v, f, (s*1.45, 0, .14), -Z, [(0, 0), (.09, .0), (.09, .75), (.055, .77), (.055, 1.24),
                                                  (.27, 1.26-.03*dead), (.30, 1.30)]+[(0, 1.30)]*dead,
                     6 if dead else 11, twin='leg')
                v.box(f, (0, 0, -.06), (.26, .30, .42), .02, 1, twin='leg root')
        if not dead:
            rack(v, f, [(s*1.17, y0-.10, 1.62), (s*1.17, .2, 1.62), (s*1.17, -1.45, 1.62)], (.45, .90))
            v.box(f, (s*1.02, -3.1, 1.16), (.42, .86, .42), .02, 1, twin='tool box b')
    if not dead:
        for x in (.14, .56):
            v.box('chassis', (x, y1-.03, .84), (.04, .04, .66), twin='stock')
        for z in (.55, .82, 1.09):
            v.box('chassis', (.35, y1-.03, z), (.38, .05, .04), twin='stock')


def generator(v, f, p, size, dead=False):
    """A diesel set in a ribbed housing."""
    x, y, z = p
    w, l, h = size
    v.box(f, (x, y, z+h/2), size, .025, 1, cuts=(2, 3, 2) if dead else None)
    for s in SIDES:
        v.box('tan grille', (x+s*(w/2+.004), y+l*.18, z+h*.55), (.02, l*.46, h*.62), hide=[X*-s], twin='set grille')
        if not dead:
            mark(v, 'lids', (x+s*w/2, y-l*.25, z+h*.5), Y*s, Z, (l*.40, h*.8), .04, only=[f], strength=.7, relief=-.004)
    v.box('tan mesh', (x, y+l/2+.004, z+h*.52), (w*.7, .02, h*.6), hide=[-Y])
    if not dead:
        pipe(v, 'gunmetal', (x+w*.3, y-l*.3, z+h), Z, [(.06, 0), (.06, .22), (.045, .22), (0, .12)], 9)
        for s in SIDES:
            handle(v, f, (x+s*w*.3, y-l*.45, z+h), (x+s*w*.3, y-l*.3, z+h), Z, .06)


# -- launcher ---------------------------------------------------------------------------------

TURN = (0, -5.75, 1.46) # The launcher turns about the vertical here.
HINGE = (0, -7.35, 2.12)
BOX = (.92, 6.05, .96)


def missile_box(v, f, x, z, y=0., dead=False, torn=False):
    """A sealed box with its missile: ribs round it, lids on both ends."""
    w, l, h = BOX
    v.box(f, (x, y+l/2, z+h/2), BOX, .02, 1, twin='missile box', cuts=(2, 6, 2) if dead else None)
    ribs = 9 if not dead else 4
    for i in range(ribs):
        d = .12+(l-.24)*i/(ribs-1)
        for s in SIDES:
            v.box(f, (x+s*(w/2+.018), y+d, z+h/2), (.036, .06, h+.07), twin='rib side', hide=[X*-s])
            v.box(f, (x, y+d, z+h/2+s*(h/2+.018)), (w, .06, .036), twin='rib top', hide=[Z*-s, X, -X])
    for end, way in ((l, Y), (0, -Y)):
        if torn and end:
            v.box('void', (x, y+l+.004, z+h/2), (w*.86, .012, h*.86), hide=[-Y], twin='stock')
        else:
            v.box(f, (x, y+end+way.y*.03, z+h/2), (w*.90, .06, h*.90), .02, 1, twin='box lid', hide=[-way])
    for dy in (.9, l-.9):
        for s in SIDES:
            if not dead and z > HINGE[2]+1:
                v.rod(f, [(x+s*w*.36, y+dy, z+h), (x+s*w*.36, y+dy, z+h+.09), (x+s*w*.36, y+dy+.22, z+h+.09),
                          (x+s*w*.36, y+dy+.22, z+h)], .016, 4)


def launcher(v, f):
    """What turns: the table, its fork, the frame and four boxes, raised by 38 degrees over the front."""
    lift = turned_about(HINGE, radians(38))
    x, y, z = TURN
    pipe(v, 'chassis', (x, y, 0), Z, [(.98, z), (.98, z+.12), (.86, z+.16), (0, z+.16)], 26)
    v.box(f, (0, y-.35, z+.26), (1.70, 2.5, .20), .02, 1)
    for s in SIDES:
        v.prism(f, [(HINGE[1]-.20, z+.30), (HINGE[1]+.95, z+.30), (HINGE[1]+.18, HINGE[2]+.16),
                    (HINGE[1]-.18, HINGE[2]+.16)], *sorted((s*.62, s*.72)), twin='fork')
        # Rams that raise the frame.
        a = Vector((s*.52, y+.75, z+.34))
        b = lift@Vector((s*.52, HINGE[1]+3.15, HINGE[2]+.02))
        way, long = (b-a).normalized(), (b-a).length
        pipe(v, f, a, way, [(0, 0), (.10, 0), (.10, long*.56), (.055, long*.57)], 10, twin='ram')
        pipe(v, 'chrome', a, way, [(.055, long*.56), (.055, long), (0, long)], 10, twin='ram rod')
    pipe(v, f, (-.80, HINGE[1], HINGE[2]), X, [(0, 0), (.09, 0), (.09, 1.60), (0, 1.60)], 10)
    with v.moved(lift):
        hy, hz = HINGE[1], HINGE[2]
        for s in SIDES:
            v.box(f, (s*.52, hy+2.75, hz+.06), (.14, 5.6, .20), .01, 1, twin='launch rail')
            v.box(f, (s*1.02, hy+2.75, hz+.12), (.08, 5.5, .12), twin='launch rail side')
        for d in (.15, 1.9, 3.6, 5.3):
            v.box(f, (0, hy+d, hz+.04), (2.10, .14, .14), .01, 1, twin='launch cross')
        for i in SIDES:
            for k in range(2):
                missile_box(v, f, i*.505, hz+.19+k*1.045, hy-.10)
        # Straps round each pair, plugs of the cables behind.
        for s in SIDES:
            for d in (.55, 5.15):
                v.box('chassis', (s*1.025, hy+d, hz+1.20), (.05, .10, 2.12), twin='tie')
            for k in range(3):
                cable(v, [(s*(.30+.16*k), hy-.17, hz+.55), (s*(.32+.15*k), hy-.45, hz+.25),
                          (s*(.30+.12*k), hy+.05, hz-.10)], .022, 'chassis', 4)
        # All boxes share one piece of the sheet: what is written on one is on all of them.
        mark(v, 'round', (.965, hy+3.35, hz+.67), Y, Z, (.90, .34), .05, only=[f], strength=.75)
        mark(v, 'explosive', (.965, hy+.75, hz+.70), Y, Z, (.24, .24), .05, only=[f], strength=.85)


def patriot_launcher(v):
    v.model('PatriotLauncher')
    f = 'tan'
    tractor(v, f)
    trailer(v, f)
    generator(v, f, (.42, .95, 1.62), (1.20, 1.55, 1.25))
    v.box(f, (-.62, 1.25, 1.95), (.70, .95, .66), .02, 1) # Electronics.
    v.box(f, (0, -2.75, 1.72), (1.9, .62, .52), .02, 1)
    # Mast of the data link, telescoped out.
    pipe(v, f, (-1.05, -2.1, 1.45), Z, [(.09, 0), (.09, 2.2), (.07, 2.22), (.07, 4.0), (.045, 4.02), (.045, 5.4),
                                        (.02, 5.42), (.02, 6.4), (0, 6.4)], 8)
    cable(v, [(-1.10, -2.4, 1.50), (-1.18, -3.6, 1.50), (-1.12, -4.6, 1.50), (-.8, -4.9, 1.56)], .025, 'chassis')
    mark(v, 'unit patriot', (0, 8.46, .92), -X, Z, (.70, .085), .05, only=[f], strength=.8)
    mark(v, 'bumper patriot', (.62, 8.46, .92), -X, Z, (.40, .088), .05, only=[f], strength=.8)
    mark(v, 'star black', (1.225, 7.55, 1.50), Y, Z, (.26, .26), .08, only=[f], strength=.5)
    v.child('PatriotLauncherTurret', TURN)
    launcher(v, f)


def patriot_launcher_wreck(v):
    v.model('PatriotLauncherWreck')
    f, dice = 'tan', v.dice
    drop = R-(RIM+.05)
    sag = lambda p: (0, 0, -.30*max(0, 1-((p.y-4.6)/2.6)**2)*(p.z > 1.2)-.20*max(0, 1-(p.x/1.1)**2)*
                     max(0, 1-((p.y-7.5)/.8)**2)*(p.z > 2))
    # Wheels stand on the ground, everything above them sank with the burnt tyres.
    settle = lambda p: Vector((p.x, p.y, p.z-(drop if p.z > .75 or abs(p.x) > 1.45 else 0)))
    bend = crumple(.06, .8, 15, sag)
    with v.wreck(CHAR, lambda p: bend(settle(p)), .5):
        tractor(v, f, True)
        trailer(v, f, True)
        generator(v, f, (.42, .95, 1.62), (1.20, 1.55, 1.25), True)
    with v.wreck(CHAR, crumple(.06, .8, 7), .5):
        with v.moved(at(0, 0, -drop)):
            pipe(v, 'chassis', (0, TURN[1], 0), Z, [(.98, 1.46), (.98, 1.62), (0, 1.62)], 18)
            v.box(f, (0, TURN[1]-.35, 1.72), (1.70, 2.5, .20), cuts=(2, 3, 1))
            for s in SIDES:
                v.beam(f, (s*.52, -7.3, 1.95), (s*.60, -2.2, 1.9), .14, .20)
        # One pair still lies on the frame, one box slid off, one broke in two.
        with v.moved(at(-.50, -7.5, 1.62, -.05)@Matrix.Rotation(-.05, 4, 'X')@Matrix.Rotation(.10, 4, 'Y')):
            missile_box(v, f, 0, 0, dead=True, torn=True)
        with v.moved(at(1.75, -7.4, .32, -.13)@Matrix.Rotation(.055, 4, 'X')@Matrix.Rotation(.75, 4, 'Y')):
            missile_box(v, f, 0, 0, dead=True, torn=True)
        with v.moved(at(.70, -6.4, 2.45, .35)@Matrix.Rotation(-.16, 4, 'X')@Matrix.Rotation(-.35, 4, 'Y')):
            v.box(f, (0, 1.2, 0), (.92, 2.6, .90), cuts=(2, 4, 2))
            v.box('void', (0, 2.505, 0), (.80, .012, .78), hide=[-Y], twin='stock')
        with v.moved(at(-3.0, -3.2, .42, .9)@Matrix.Rotation(.3, 4, 'Y')):
            v.box(f, (0, 0, 0), (.92, 2.2, .84), cuts=(2, 4, 2))
            v.box('void', (0, 1.105, 0), (.80, .012, .72), hide=[-Y], twin='stock')
        pipe(v, 'burnt', (-1.2, -2.2, .9), Vector((-.35, .9, -.12)),
             [(.09, 0), (.09, 2.2), (.06, 2.25), (.045, 5.0), (0, 5.0)], 7)
        scraps(v, 'burnt sheet', 6, 2.6, 7.6, (.2, .9))
    for p, r in (((0, 7.4, 1.8), 1.7), ((0, 5.6, 1.6), 1.6), ((0, -5.6, 1.8), 3.0), ((.4, 1., 2.), 1.4)):
        v.spot('soot', p, r, .9)


# -- radar ------------------------------------------------------------------------------------

LEAN = radians(-22.5) # The array looks up by this much.


def array(v, f, dead=False):
    """The antenna house: a wedge whose face carries the round field, seen in its own frame: z out of the face."""
    low, high, w = 1.62, 5.05, 1.42
    tilt = at(0, 1.62, low)@Matrix.Rotation(LEAN*-1, 4, 'X')
    long = (high-low)/cos(LEAN)
    top = tilt@Vector((0, 0, long))
    side = [(1.62, low), (top.y, top.z), (top.y-.22, top.z), (-.95, 3.35), (-1.55, 2.75), (-1.75, low)]
    side_view(v, f, side, w, lambda y, z: 1-.12*max(0, z-3.2)/1.85, cuts=(.6, .7) if dead else ())
    with v.moved(tilt):
        # Local: x right, z along the face, y out of it.
        n = 40 if not dead else 14
        pipe(v, 'array', (0, .012, long*.63), Y, [(1.24, -.02), (1.24, .035),
                                                  (0, .035)] if not dead else [(1.24, -.02), (1.24, .02), (0, .02)], n)
        pipe(v, f, (0, .012, long*.63), Y, [(1.24, 0 if dead else .035), (1.24, .06), (1.31, .06),
                                            (1.31, -.10 if dead else -.02)][::-1], n)
        if dead: # Hit here: a hole with its lips turned out.
            pipe(v, 'void', (.35, .04, long*.55), Y, [(.52, 0), (0, 0)], 9)
            for k in range(9):
                a = 2*pi*k/9
                p = Vector((.35+.52*cos(a), .04, long*.55+.52*sin(a)))
                q = Vector((.35+.52*cos(a+.6), .04, long*.55+.52*sin(a+.6)))
                leaf(v, 'burnt sheet', [p, (p+q)/2+Vector(((p+q).x/2-.35, .55, (p+q).z/2-long*.55))*.45, q], .015)
            return
        # Smaller fields and ribs below.
        for x, r in ((-1.05, .20), (1.02, .22)):
            pipe(v, 'array', (x, .012, .72), Y, [(r, -.02), (r, .03), (0, .03)], 14)
        for i in range(7):
            v.box(f, (-.66+i*.22, .02, .72), (.13, .06, .50), .012, 1, hide=[-Y], twin='face rib')
        for i in range(5):
            pipe(v, 'array', (-.72+i*.36, .012, .24), Y, [(.10, -.02), (.10, .03), (0, .03)], 10, twin='small field')
        v.box(f, (0, .02, 1.06), (2.62, .06, .10), .01, 1, hide=[-Y])
    for s in SIDES:
        v.box(f, (s*1.43, -.25, 2.25), (.06, 1.9, .95), .015, 1, hide=[X*-s], twin='array door')
        mark(v, 'lids', (s*1.42, -.30, 2.25), Y*s, Z, (1.8, .9), .08, only=[f], strength=.7, relief=-.004)
        for i in range(5):
            handle(v, f, (s*1.40, -1.35, 1.8+i*.30), (s*1.40, -1.05, 1.8+i*.30), X*s, .07, .013)
        eye(v, f, (s*.95, top.y-.12, top.z+.05), Y, .08)


def shelter(v, f, dead=False):
    """Behind the antenna: cooling, transmitter, cable reels."""
    v.box(f, (0, 3.35-6.85, 2.36), (2.30, 2.55, 1.40), .025, 1, cuts=(3, 3, 2) if dead else None)
    for s in SIDES:
        v.box('tan grille', (s*1.155, -3.95, 2.45), (.02, 1.10, .85), hide=[X*-s], twin='cooling grille')
        if not dead:
            mark(v, 'lids', (s*1.15, -2.95, 2.36), Y*s, Z, (.95, 1.2), .05, only=[f], strength=.7, relief=-.004)
            pipe(v, f, (s*.55, -3.6, 3.06), Z, [(.42, 0), (.42, .12), (.36, .12), (.36, .04), (0, .04)], 16, twin='fan')
            pipe(v, 'tan mesh', (s*.55, -3.6, 3.06), Z, [(.36, .10), (0, .10)], 16, twin='fan guard')
    if not dead:
        pipe(v, 'chassis', (-.35, -5.35, 1.98), X, [(0, 0), (.42, 0), (.42, .05), (.25, .06), (.25, .64), (.42, .65),
                                                    (.42, .70), (0, .70)], 16)
        v.box(f, (0, -5.35, 1.62), (.90, .50, .14), twin='stock')


def patriot_radar(v):
    v.model('PatriotRadar')
    f = 'tan'
    # The trailer stands with its stern to the threat, so its neck points backward here.
    back = at(0, -3.15)@Matrix.Rotation(pi, 4, 'Z')
    with v.moved(back):
        trailer(v, f, jacks=((-2.95, .35), (-7.85, -.35)), tread=26)
        generator(v, f, (0, .75, 1.62), (1.70, 1.7, 1.15))
    with v.moved(at(0, 2.55, -.14)):
        array(v, f)
    with v.moved(at(0, 3.45, 0)):
        shelter(v, f)
    antenna(v, (-1.0, -.9, 3.06), 2.2, (0, -.1), f)
    for k in range(3): # Cables to the control station, over the ground.
        x = .5+.12*k
        cable(v, [(x, -5.1, 1.30), (x+.05, -5.5, .60), (x+.1, -5.75, .035), (x+.6-.2*k, -6.4, .03),
                  (x+.4+.2*k, -7.3, .03), (x+.9, -8.1, .03)], .032, 'chassis', 6)
    mark(v, 'unit patriot', (1.16, -.50, 2.965), Y, Z, (.60, .073), .06, only=[f], strength=.8)


def patriot_radar_wreck(v):
    v.model('PatriotRadarWreck')
    f = 'tan'
    drop = R-(RIM+.05)
    settle = lambda p: Vector((p.x, p.y, p.z-(drop if p.z > .75 or abs(p.x) > 1.45 else 0)))
    back = at(0, -3.15)@Matrix.Rotation(pi, 4, 'Z')
    bend = crumple(.06, .8, 21, lambda p: (0, 0, -.16*max(0, 1-(p.y/3)**2)*(p.z > .6)))
    with v.wreck(CHAR, lambda p: bend(settle(p)), .5):
        with v.moved(back):
            trailer(v, f, True, jacks=((-2.95, .35), (-7.85, -.35)))
            generator(v, f, (0, .75, 1.62), (1.70, 1.7, 1.15), True)
    with v.wreck(CHAR, crumple(.13, .9, 11), .5):
        with v.moved(at(0, 3.45, -drop)):
            shelter(v, f, True)
        with v.moved(at(.25, 2.15, -drop-.2, .14)@turned_about((0, .2, 1.7), .30)@turned_about((0, 0, 1.7), .16, 'Y')):
            array(v, f, True)
        scraps(v, 'burnt sheet', 10, 2.4, 5.0, (.2, .9))
    for p, r in (((0, 2.6, 2.4), 2.6), ((0, -1.0, 2.2), 2.0), ((0, -3.9, 2.), 1.4)):
        v.spot('soot', p, r, .9)

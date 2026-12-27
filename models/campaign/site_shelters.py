"""Shelter, hangar, ammunition bunker and command bunker, and what a bomb leaves of them."""
from math import cos, exp, hypot, pi, radians, sin

from mathutils import Matrix, Vector, noise
from site_kit import X, Y, Z, at, crumple, ragged, turned_about, wall_at

SCORCH = {'concrete': 'scorched', 'old concrete': 'scorched', 'slab': 'scorched', 'plaster': 'scorched',
          'inner concrete': 'inner scorched',
          'broken': 'black broken', 'void': 'void', 'rust': 'rust', 'soil': 'burnt soil', 'glass': 'void',
          'wood': 'charcoal', 'green wood': 'charcoal',
          'sandbag': 'burnt bag', 'wall sheet': 'burnt sheet', 'roof sheet': 'burnt sheet',
          'inner sheet': 'burnt sheet', 'skylight': 'burnt',
          'black broken': 'black broken', 'ash': 'ash', 'scorched': 'scorched', 'inner scorched': 'inner scorched',
          '*': 'burnt'}


# -- hardened shelter -------------------------------------------------------------------------

def shell(t, wide=12., high=9., foot=1.1):
    """Outline of the arch, t from 0 at the left foot to 1 at the right one."""
    if t in (0, 1):
        return (-wide if t == 0 else wide, -.5)
    a = pi*(1-(t-.05)/.9)
    c, s = cos(a), max(0, sin(a))
    return (wide*abs(c)**.86*(1 if c > 0 else -1), foot+(high-foot)*s**.92)


FACE = [shell(t/22) for t in range(23)]
GATE = [(8.6, -.5), (8.6, 5.0), (7.2, 6.4), (-7.2, 6.4), (-8.6, 5.0), (-8.6, -.5)]
VENT = [(3.3, -.5), (3.3, 3.2), (2.7, 3.8), (-2.7, 3.8), (-3.3, 3.2), (-3.3, -.5)]


def leaf(v, s, door=True):
    """One half of the gate: concrete between steel plates, stiffened outside, on rollers. Its own frame: the
    middle of the foot at 0, the outside to +y."""
    v.box('door steel', (0, 0, 3.55), (9.1, .62, 6.7), .05, 1)
    for i in range(7):
        v.box('door steel', (-4.4+i*8.8/6, .42, 3.5), (.16, .22, 6.3), twin='door rib', hide=[-Y])
    for z in (.45, 2.5, 4.6, 6.6):
        v.box('door steel', (0, .40, z), (9.0, .18, .20), twin='door belt', hide=[-Y])
    for x in (-3.2, 3.2):
        v.box('dark steel', (x, .16, .28), (1.6, .62, .42), .04, 1, twin='roller')
    if door: # A man door in the big one.
        v.box('grey steel', (s*2.95, .345, 1.35), (.95, .06, 2.0), .02, 1)
        v.box('dark steel', (s*2.6, .39, 1.35), (.08, .05, .22), twin='stock')
    v.rod('zinc', [(-4.45*s, .5, .6), (-4.45*s, .5, 6.8)], .05, 6)


def shelter(v):
    v.model('Shelter')
    rows = [[(x, y, z) for x, z in FACE] for y in (.35, 6.8, 13.2)]
    for turn in (0, pi): # The rear half is the front one turned round.
        v.skin('concrete', rows, split=(1, 2), twin='arch', place=at(0, .35, 0, turn)@at(0, -.35))
    v.skin('old concrete', [[(x*1.028, y, .1+z*1.028) for x, z in FACE] for y in (13.2, 14.3)], density=.85) # Collar.
    v.skin('old concrete', [[(x*(1+.028*k), 13.2, .1*k+z*(1+.028*k)) for x, z in FACE] for k in (0, 1)], density=.7)
    v.panel('old concrete', [(x*1.028, .1+z*1.028) for x, z in FACE]+GATE, .9, wall_at((0, 14.3, 0), Y), back=False,
            outer=lambda a, b: a in GATE and b in GATE)
    v.panel('old concrete', FACE+VENT, .9, wall_at((0, -12.5, 0), -Y), back=False, density=.8, outer=lambda a,
            b: a in VENT and b in VENT)
    v.box('void', (0, -11.9, 1.8), (6.6, .2, 4.2), twin='stock')
    for i in range(6): # Grating before the exhaust.
        v.box('dark steel', (-2.75+i*1.1, -12.3, 1.75), (.10, .16, 4.), twin='stock')
    v.box('green steel', (-1.75, -12.72, 1.75), (3.4, .16, 3.9), .03, 1)
    # Gate: two leaves on two rails, a gap between them, and the guide above.
    v.box('void', (0, 13.55, 3.), (3., .1, 7.), twin='stock')
    for s in (-1, 1):
        with v.moved(at(s*4.72+(.35 if s > 0 else 0), 14.95)):
            leaf(v, s, s > 0)
        v.box('old concrete', (s*12.6, 14.9, 1.55), (1.3, 2.3, 4.1), .08, 1, twin='buttress')
        v.box('dark steel', (0, 14.95+s*.22, .10), (25.4, .09, .10), twin='rail')
        for x in (3., 6.4, 9.6):
            v.box('green steel', (s*x, 14.65, 7.42), (.18, .9, .5), twin='stock')
    v.box('green steel', (0, 15.05, 7.18), (21.5, .5, .28), .03, 1)
    v.box('slab', (0, 16.6, -.2), (24.6, 4.8, .5), .04, 1, density=.8, hide=[-Z])
    # Deflector: a curved concrete ramp between two walls.
    curve = [(-14.2, .0), (-15.4, .35), (-16.5, 1.1), (-17.4, 2.2), (-18.0, 3.4), (-18.3, 4.6)]
    v.skin('old concrete', [[(x, y, z) for x in (4.5, 1.5, -1.5, -4.5)] for y, z in curve])
    back = curve+[(-19.0, 4.6), (-18.8, -.5), (-14.2, -.5)]
    for s in (-1, 1):
        v.panel('old concrete', [(s*y, z) for y, z in [(-12.5, -.5), (-12.5, 4.2), (-13.4, 4.9), (-19., 4.9),
                                                       (-19., -.5)]], .55,
                wall_at((s*5.05, 0, 0), X*s), twin=f'deflector side {s}')
    v.panel('concrete', [(-4.5, -.5), (4.5, -.5), (4.5, 4.6), (-4.5, 4.6)], .1, wall_at((0, -18.95, 0), -Y), back=False,
            rim=False)
    v.box('old concrete', (0, -18.65, 4.62), (9., .7, .14), hide=[-Z], twin='stock')
    # Small things: crown ventilators, cable ducts, a side door behind its splinter wall, lamps, an earthing strip.
    for y in (-8.4, -2.8, 4.6):
        v.lathe('old concrete', [(.75, -.25), (.75, .45), (.62, .5), (.62, .62)], (0, y, 9.), Z, 16, twin='cowl foot')
        v.lathe('green steel', [(.62, .55), (1.05, .55), (1.05, .72), (.8, .95), (0, 1.08)], (0, y, 9.), Z, 16,
                twin='cowl')
    v.box('old concrete', (-12.7, 3.0, 1.1), (2.2, 3.4, 3.2), .06, 1, hide=[-Z])
    v.box('green steel', (-13.83, 3.0, 1.05), (.08, 1.15, 2.1), .02, 1)
    v.box('concrete', (-14.9, 3.0, .9), (.4, 3.6, 2.8), .04, 1, hide=[-Z])
    v.box('grey steel', (12.45, -2.0, 1.2), (.7, 1.5, 1.7), .04, 1)
    v.rod('zinc', [(12.6, -2, 2.), (11.9, -2, 3.6), (10.6, -2, 5.7), (7.5, -2, 7.75)], .07, 6)
    v.rod('zinc', [(12.2, -1.2, 1.2), (12.2, 13.1, 1.2)], .05, 5)
    for s in (-1, 1):
        v.box('dark steel', (s*7.6, 14.5, 7.95), (.5, .5, .4), .05, 1, twin='lamp')
    v.print('number 07', (4.9, 15.4, 4.2), -X, Z, (3.0, 1.9), 1.2, only=['door steel'])
    for s in (-1, 1):
        v.print('hazard', (s*.62+(.32 if s > 0 else 0), 15.4, 3.4), -X, Z, (.55, 6.4), 1., only=['door steel'])
    v.spot('soot', (0, -12.6, 2.), 5.5, .55)
    v.spot('soot', (0, -16.8, 1.8), 4.2, .7)
    shelter_ruin(v)


def shelter_ruin(v):
    v.model('ShelterWreck')
    middle, seed = Vector((1.4, .6)), Vector((3.1, 8.2, 1.7))
    def away(x, y):
        return hypot(x-middle.x, (y-middle.y)*.86)+1.7*noise.noise(Vector((x, y, 0))*.45+seed)
    ys = [-12.5+27.1*i/16 for i in range(17)]
    ring = [shell(t/28) for t in range(29)]
    def sink(p):
        d = away(p.x, p.y)
        if p.z > 2:
            p = p-Z*2.6*exp(-(d/5.2)**2)+Vector((middle.x-p.x, middle.y-p.y, 0))*.10*exp(-(d/5.5)**2)
        return p+noise.noise_vector(p*.5+seed)*.22*min(1, max(0, p.z)/3)*exp(-(d/8)**2)
    def keep(i, j):
        x, y = (ring[j][0]+ring[j+1][0])/2, (ys[i]+ys[i+1])/2
        return away(x, y) > 4.5 or ring[j][1] < 3
    with v.wreck(SCORCH, sink, .62):
        rows = [[(x, y, z) for x, z in ring] for y in ys]
        v.skin('concrete', rows, .9, 'inner concrete', 'broken', keep, split=(2, 2))
        rim = [(i, j) for i in range(16) for j in range(28) if keep(i, j)
               and not all(keep(min(15, max(0, i+a)), min(27, max(0, j+b))) for a,
                           b in ((0, 1), (1, 0), (0, -1), (-1, 0)))]
        for i, j in rim[::2]:
            x, y, z = ring[j][0], ys[i], ring[j][1]
            v.bars((x*.97, y, z-.3), 2, 2.4, way=Vector((middle.x-x, middle.y-y, -2.5)).normalized(), r=.03, spread=1.2)
    with v.wreck(SCORCH, None, .62):
        gate = [(8.6, -.5), (8.9, 1.2)]+ragged([(8.6, 5.0), (7.2, 6.4), (1.5, 6.7), (-3.5, 7.9), (-7.2, 6.4),
                                                (-8.6, 5.0)], v.dice, .3, 1.)+[(-8.6, -.5)]
        v.panel('old concrete', [(x*1.028, .1+z*1.028) for x, z in FACE]+gate, 1.05, wall_at((0, 14.35, 0), Y),
                rim='broken')
        v.panel('old concrete', FACE+VENT, .9, wall_at((0, -12.46, 0), -Y), outer=lambda a, b: a in VENT and b in VENT)
        v.box('slab', (0, 1.0, -.2), (23., 26., .5), hide=[-Z], density=.5)
        # Left leaf thrown on the apron, right leaf out of its rail and leaning on the arch.
        with v.moved(at(-5.6, 16.0, .55, radians(9)), Matrix.Rotation(radians(-86), 4, 'X')):
            leaf(v, -1)
        with v.moved(at(5.6, 16.1, -.1, radians(-7)), Matrix.Rotation(radians(13), 4, 'X'),
                     Matrix.Rotation(radians(-5), 4, 'Y')):
            leaf(v, 1)
        v.box('slab', (0, 17.0, -.2), (24.6, 4.6, .5), .04, 1, hide=[-Z])
        v.box('green steel', (4.6, 15.0, 7.2), (11., .5, .28), place=turned_about((9, 15, 7.2), radians(9), 'Y'))
        for s in (-1, 1):
            v.box('old concrete', (s*12.6, 14.9, 1.55-(.5 if s < 0 else 0)), (1.3, 2.3, 4.1), .08, 1, twin='buttress')
        curve = [(-14.2, .0), (-15.4, .35), (-16.5, 1.1), (-17.4, 2.2), (-18.0, 3.4), (-18.3, 4.6)]
        v.skin('old concrete', [[(x, y, z) for x in (4.5, 1.5, -1.5, -4.5)] for y, z in curve[:5]], .6, 'old concrete',
               'broken', lambda i, j: (i, j) not in ((3, 0), (3, 1), (2, 0)))
        v.panel('old concrete', [(12.5, -.5), (12.5, 4.2), (13.4, 4.9), (19., 4.9), (19., -.5)], .55,
                wall_at((5.05, 0, 0), X)@Matrix.Scale(-1, 4, X))
        v.panel('old concrete', [(12.5, -.5)]+ragged([(12.5, 4.2), (14., 3.2), (16.2, 1.9), (19., .7)], v.dice,
                                                     .3)+[(19., -.5)], .55, wall_at((-5.05, 0, 0), -X), rim='broken')
        # The roof lies inside, on what stood there.
        v.heap('burnt soil', (1.2, .5), 8.5, 8.5, 2.3, 5, 20, .5, .1)
        v.rubble('concrete', [(1.2+v.dice.gauss(0, 3.6), .4+v.dice.gauss(0, 4.),
                               v.dice.uniform(.6, 1.9)) for _ in range(26)], (.8, 3.4), .32, 'broken')
        for _ in range(9):
            a, r = v.dice.uniform(0, 6.3), v.dice.uniform(1, 5)
            v.beam('burnt', (1+r*cos(a), r*sin(a), 1.4), (1+r*cos(a)+v.dice.uniform(-3, 3),
                                                          r*sin(a)+v.dice.uniform(-3, 3), v.dice.uniform(1.6, 4.4)),
                   .22, .34)
        # Outside: lumps thrown over the shell.
        v.rubble('concrete', [(s*v.dice.uniform(12.2, 14.6), v.dice.uniform(-12, 12),
                               .0) for s in (-1, 1) for _ in range(13)], (.3, 1.7), .5, 'broken')
        v.rubble('concrete', [(v.dice.uniform(-9, 9), v.dice.uniform(15.4, 18.6), .05) for _ in range(16)], (.25, 1.4),
                 .5, 'broken')
        v.box('old concrete', (-12.7, 3.0, .7), (2.2, 3.4, 2.4), .06, 1, hide=[-Z])
        v.box('concrete', (-14.9, 3.0, .7), (.4, 3.6, 2.6), .04, 1, hide=[-Z],
              place=turned_about((-14.9, 3, 0), radians(-14), 'Y'))
    v.spot('soot', (0, 14.4, 6.5), 7.5, 1.)
    v.spot('soot', (1.4, .6, 9.), 7.5, 1.1)
    v.spot('soot', (0, -12.6, 2.5), 5.5, 1.)


# -- steel hangar -----------------------------------------------------------------------------

LEFT, RIGHT, EAVE, TOP, HALF = -21., 13., 11., 13.9, 18.
RIDGE = (LEFT+RIGHT)/2
FRAMES = [-HALF+.6+i*(2*HALF-1.2)/6 for i in range(7)]


def roof_at(x):
    return TOP-(TOP-EAVE)*abs(x-RIDGE)/(RIGHT-RIDGE)


def portal(v, y, finish='inner steel'):
    """One frame of the hall, just inside its skin."""
    for s in (-1, 1):
        x = RIDGE+s*(RIGHT-RIDGE-.45)
        v.girder(finish, (x, y, -.1), (x, y, EAVE-.35), .62, .30, up=X)
        a, b = Vector((x, y, EAVE-.45)), Vector((RIDGE, y, TOP-.55))
        for i in range(2): # In pieces, so that it can bend.
            v.girder(finish, a.lerp(b, i/2), a.lerp(b, (i+1)/2), .55, .26)
        v.beam(finish, (x, y, EAVE-2.2), a.lerp(b, .14), .16, ends=False)


def hangar(v):
    v.model('Hangar')
    slope = Vector((TOP-EAVE, 0, RIGHT-RIDGE)).normalized()
    long = hypot(RIGHT-RIDGE, TOP-EAVE)
    bay = 2*HALF/6
    for s in (-1, 1):
        for i in range(6):
            y = -HALF+(i+.5)*bay
            kind = (i+(s > 0)) % 2
            # Wall: windows high up, in frames.
            place = wall_at((RIDGE+s*(RIGHT-RIDGE), y, 0), X*s)
            window = [(-2.4, 7.6), (2.4, 7.6), (2.4, 9.2), (-2.4, 9.2)]
            v.panel('wall sheet', [[(-bay/2, -.5), (bay/2, -.5), (bay/2, EAVE), (-bay/2, EAVE)], window], .12, place,
                    back='inner sheet', twin=f'bay {kind}', rim=False)
            v.panel('glass', window, 0, place@Matrix.Translation((0, 0, -.06)), back=False, rim=False, twin='bay glass',
                    density=.6)
            for x in (-.8, .8):
                v.box('white steel', (x, 8.4, -.02), (.08, 1.6, .08), place=place, twin='stock', hide=[-Z])
            v.box('white steel', (0, 7.56, .02), (5., .10, .14), place=place, twin='stock')
            # Roof, with a strip of skylights.
            place = wall_at((RIDGE, y, TOP+.05), Vector((s*slope.x, 0, slope.z)))
            v.panel('roof sheet', [(-bay/2, 0), (bay/2, 0), (bay/2, -long-.35), (-bay/2, -long-.35)], .12, place,
                    back='inner sheet', twin=f'roof {kind}', rim=False)
            if i % 2 == (s > 0):
                v.box('skylight', (0, -long*.55, .035), (1.0, 7.5, .07), place=place, twin='skylight', hide=[-Z])
        x = RIDGE+s*(RIGHT-RIDGE+.42)
        v.box('zinc', (x, 0, EAVE-.12), (.24, 2*HALF+.3, .22), twin='gutter')
        for y in (-HALF+.5, -HALF/3, HALF/3, HALF-.5):
            v.rod('zinc', [(x, y, EAVE-.2), (x-s*.28, y, EAVE-.8), (x-s*.28, y, 5 if s > 0 else 0)], .08, 6)
        for y in (-HALF, HALF): # Verge.
            w = 1 if y > 0 else -1
            v.beam('white steel', (RIDGE, y+w*.06, TOP+.02), (RIDGE+s*(long*slope.z+.3), y+w*.06, EAVE-.06), .16, .34)
    v.box('zinc', (RIDGE, 0, TOP+.42), (1.5, 27, .1), twin='stock')
    v.box('roof sheet', (RIDGE, 0, TOP+.1), (1.0, 26.6, .55), hide=[-Z, Z], density=.7)
    for y in (-9, 0, 9):
        v.lathe('zinc', [(.42, 0), (.42, .5), (.62, .6), (.66, .85), (.5, 1.1), (0, 1.2)], (RIDGE, y, TOP+.46), Z, 12,
                twin='turbine')
    # Front: gable with the opening, box of the door rails, six leaves pushed half aside.
    gable = [(-RIGHT, EAVE), (-RIGHT, -.5), (-11.7, -.5), (-11.7, 9.5), (19.7, 9.5), (19.7, -.5), (-LEFT, -.5),
             (-LEFT, EAVE), (-RIDGE, TOP)]
    v.panel('wall sheet', gable, .12, wall_at((0, HALF, 0), Y), back='inner sheet', rim='white steel', outer=lambda a,
            b: max(a[1], b[1]) < 10 and abs(a[0]) < 20.5 and abs(b[0]) < 20.5 and min(a[0], b[0]) > -12)
    v.box('box grey', (RIDGE, HALF+.62, 10.1), (34.6, 1.25, 1.0), hide=[-Y], density=.8)
    v.box('dark steel', (RIDGE, HALF+.62, .03), (34.4, 1.0, .08), twin='stock')
    for i, x in enumerate((-19.7, -17., -14.3, 6.4, 3.7, 1.0)):
        y = HALF+.28+.36*(i % 3)
        with v.moved(at(x+2.65, y)):
            hall_leaf(v, i)
    back = [(LEFT, -.5), (RIGHT, -.5), (RIGHT, EAVE), (RIDGE, TOP), (LEFT, EAVE)]
    door = [(-16, 0), (-11.5, 0), (-11.5, 4.6), (-16, 4.6)]
    louvre = [(RIDGE-1.6, 9.6), (RIDGE+1.6, 9.6), (RIDGE+1.6, 11.4), (RIDGE-1.6, 11.4)]
    v.panel('wall sheet', [back, louvre], .12, wall_at((0, -HALF, 0), -Y), back='inner sheet', rim='white steel',
            outer=False)
    v.box('grey steel', (-13.75, -HALF-.06, 2.3), (4.5, .14, 4.6), .02, 1)
    for i in range(9):
        v.box('grey steel', (RIDGE, -HALF+.02, 9.7+i*.2), (3.2, .14, .05), place=None, twin='stock')
    v.box('void', (RIDGE, -HALF+.25, 10.5), (3.3, .05, 1.9), twin='stock')
    # Inside, as far as the gap shows it.
    v.box('slab', (RIDGE, 0, -.2), (33.7, 2*HALF-.1, .5), hide=[-Z, X, -X, Y, -Y], density=.55)
    for y in FRAMES:
        portal(v, y)
    for x in (-17, -10, 2, 9):
        v.beam('inner steel', (x, FRAMES[0], roof_at(x)-.42), (x, FRAMES[-1], roof_at(x)-.42), .14, .2, ends=False)
    for x, y, a, b, c, f in ((-15, -9, 5, 1.6, 1.1, 'blue steel'), (-6, -14, 3, 1.2, 2.2, 'yellow steel'),
                             (6, -12, 4, 2.4, 1.4, 'grey steel'), (9.5, 4, 1.4, 6, 1.0, 'red steel')):
        v.box(f, (x, y, .05+c/2), (a, b, c), .05, 1, hide=[-Z], twin='stock')
    v.rail('yellow steel', [(-6, -10, .05), (-6, -4, .05), (-1, -4, .05)], 2.6, .06, 1.6, 3)
    annex(v)
    for x in (-20.5, -4, 12.5): # Floodlights, and conduits to them.
        v.box('dark steel', (x, HALF+1.45, 10.95), (.7, .5, .45), .05, 1, twin='lamp', place=None)
    v.print('number 2', (-14.4, HALF+.9, 6.2), -X, Z, (2.6, 3.6), .9, only=['wall sheet'])
    v.print('number 2', (0, -HALF, 6.2), X, Z, (2.6, 3.6), .5, only=['wall sheet'], strength=.6)
    v.spot('grease', (RIDGE, 9, .05), 7., .55)
    hangar_ruin(v)


def hall_leaf(v, i=0):
    """Foot of its middle at 0; 5.3 by 9.7 m."""
    window = [(-2.1, 6.3), (2.1, 6.3), (2.1, 7.7), (-2.1, 7.7)]
    place = wall_at((0, .08, 0), Y)
    v.panel('wall sheet', [[(-2.65, .06), (2.65, .06), (2.65, 9.7), (-2.65, 9.7)], window], .16, place,
            back='inner sheet', rim='grey steel', twin=f'leaf {i % 2}')
    v.panel('glass', window, .02, place@Matrix.Translation((0, 0, -.07)), rim=False, twin='leaf glass', density=.6)
    for x in (-2.6, 2.6):
        v.box('grey steel', (x, .10, 4.88), (.12, .12, 9.6), twin='stock', hide=[-Y])
    for z in (.16, 3.2, 6.25, 7.75, 9.6):
        v.box('grey steel', (0, .11, z), (5.2, .10, .14), twin='stock', hide=[-Y])
    for x in (-.7, .7):
        v.box('grey steel', (x, .0, 7.), (.07, .16, 1.4), twin='stock')


def annex(v):
    """Workshops and offices along the right side."""
    x0, x1, y0, y1 = RIGHT, 21., -15., 11.
    holes = [[(y-1.1, 1.1), (y+1.1, 1.1), (y+1.1, 2.4), (y-1.1, 2.4)] for y in (-12, -8, -4, 4, 8)]
    v.panel('plaster', [[(y0, -.5), (y1, -.5), (y1, 3.5), (y0, 3.5)], *holes], .25, wall_at((x1, 0, 0), X), back=False,
            outer=False)
    for h in holes:
        v.panel('glass', h, 0, wall_at((x1-.16, 0, 0), X), back=False, rim=False, twin='office glass')
        v.box('white steel', (x1-.10, sum(p[0] for p in h)/4, 1.75), (.08, .06, 1.3), twin='stock')
        v.box('concrete', (x1+.06, sum(p[0] for p in h)/4, 1.03), (.22, 2.5, .10), twin='stock')
    v.box('grey steel', (x1+.02, 0, 1.05), (.10, 1.05, 2.1), .02, 1, twin='office door')
    for s, y in ((1, y1), (-1, y0)):
        v.panel('plaster', [(-s*x0, -.5), (-s*x1, -.5), (-s*x1, 3.5), (-s*x0, 4.3)], .25, wall_at((0, y, 0), Y*s),
                back=False, rim=False)
    slope = Vector((.1, 0, 1)).normalized()
    v.panel('roof sheet', [(y0-.3, -8.45), (y1+.3, -8.45), (y1+.3, 0), (y0-.3, 0)], .14, wall_at((x0, 0, 4.42), slope),
            rim='white steel')
    for i, y in enumerate((-11, -6.5, 5)):
        v.box('grey steel', (17.2, y, 4.5), (1.5, 1.9, 1.0), .05, 1, twin='cooler', place=None)
        v.lathe('dark steel', [(.55, 0), (.55, .12), (.48, .12), (.45, .02), (0, .02)], (17.2, y, 5.0), Z, 14,
                twin='cooler fan')
    v.box('grey steel', (21.35, -13.8, .8), (.6, 1.0, 1.7), .04, 1, twin='stock')
    v.rod('zinc', [(21.12, -10, 3.3), (21.12, 10.6, 3.3)], .05, 5)


def hangar_ruin(v):
    v.model('HangarWreck')
    hit, seed = Vector((1.5, -3.5)), Vector((9.1, 2.2, 4.4))
    def sag(p):
        d = hypot(p.x-hit.x, (p.y-hit.y)*.75)
        down = .80*exp(-(d/10.5)**2)+.12
        pull = exp(-(d/14)**2)*min(1, max(0, p.z)/9)
        return Vector(((hit.x-p.x)*.16*pull, (hit.y-p.y)*.10*pull, -max(0, p.z-.3)*down*min(1, max(0, p.z)/6)))
    bend = crumple(.55, 3.2, 5, sag)
    keep_foot = lambda p: bend(p) if p.z > .3 else Vector(p)
    slope = Vector((TOP-EAVE, 0, RIGHT-RIDGE)).normalized()
    with v.wreck(SCORCH, keep_foot, .55):
        for y in FRAMES:
            portal(v, y, 'inner steel')
        for x in (-17, -10, 2, 9):
            for i in range(6):
                if v.dice.random() < .75:
                    v.beam('inner steel', (x, FRAMES[i], roof_at(x)-.42), (x, FRAMES[i+1], roof_at(x)-.42), .14, .2,
                           ends=False)
        def torn(finish, corner, along, up, nx, ny, lost, name):
            """Sheets that still hang on the frame; lost: how many are gone at (x, y, z)."""
            rows = [[Vector(corner)+Vector(along)*(j/nx)+Vector(up)*(i/ny) for j in range(nx+1)] for i in range(ny+1)]
            gone = {(i, j) for i in range(ny) for j in range(nx) if v.dice.random() < lost(rows[i][j], i/ny)}
            v.skin(finish, rows, .10, 'inner sheet', 'dark steel', lambda i, j: (i, j) not in gone, density=.8)
        near = lambda p: exp(-((p.x-hit.x)**2+(p.y-hit.y)**2)/110)
        for s in (-1, 1):
            down = Vector((s*slope.z, 0, -slope.x))*hypot(RIGHT-RIDGE, TOP-EAVE)
            torn('roof sheet', (RIDGE, HALF*s, TOP+.05), (0, -2*HALF*s, 0), down, 14, 6, lambda p, t: .16+.95*near(p),
                 'roof')
            x = RIDGE+s*(RIGHT-RIDGE)
            torn('wall sheet', (x, -HALF*s, -.3), (0, 2*HALF*s, 0), (0, 0, EAVE+.3), 14, 4, lambda p,
                 t: (.05+.45*t)*(.5+near(p)) if s < 0 else .10+.75*t*(.4+near(p)), 'side')
        torn('wall sheet', (LEFT, -HALF, -.3), (34, 0, 0), (0, 0, EAVE+.3), 13, 4, lambda p, t: .04+.6*t*(.4+near(p)),
             'back')
        torn('wall sheet', (RIGHT, HALF, 9.6), (-34, 0, 0), (0, 0, 1.5), 13, 1, lambda p, t: .3, 'front')
    with v.wreck(SCORCH, crumple(.35, 2.6, 8), .55):
        with v.moved(at(-16.6, HALF+.4, 0, 0), Matrix.Rotation(radians(9), 4, 'X')):
            hall_leaf(v)
        with v.moved(at(-12.6, HALF+3.4, .25, radians(16)), Matrix.Rotation(radians(-88), 4, 'X')):
            hall_leaf(v)
        with v.moved(at(9.0, HALF+.5, -.2, radians(-4)), Matrix.Rotation(radians(-15), 4, 'X'),
                     Matrix.Rotation(radians(6), 4, 'Y')):
            hall_leaf(v, 1)
        v.box('box grey', (-13, HALF+.7, 9.6), (15, 1.2, 1.), place=turned_about((-20, HALF, 9.6), radians(7), 'Y'))
        # Sheets and bars on the floor.
        for _ in range(26):
            x, y = v.dice.uniform(LEFT+2, RIGHT-2), v.dice.uniform(-15, 16)
            a, b = v.dice.uniform(1, 2.6), v.dice.uniform(1.6, 4)
            v.box('roof sheet', (0, 0, 0), (a, b, .07), twin='stock',
                  place=at(x, y, v.dice.uniform(.3, 1.4), v.dice.uniform(0, 3))@
                  Matrix.Rotation(v.dice.uniform(-.7, .7), 4, 'X'))
        for _ in range(12):
            x, y, a = v.dice.uniform(LEFT+4, RIGHT-4), v.dice.uniform(-13, 13), v.dice.uniform(0, 6.3)
            v.girder('inner steel', (x, y, .3), (x+4.5*cos(a), y+4.5*sin(a), v.dice.uniform(.4, 2.6)), .5, .25)
    with v.wreck(SCORCH, None, .55):
        v.box('slab', (RIDGE, 0, -.2), (33.7, 2*HALF-.1, .5), hide=[-Z], density=.7)
        for x, y, r in ((1, -3, 6.5), (-12, -8, 4.5), (-9, 8, 4.), (7, 9, 3.6)):
            v.heap('ash', (x, y), r, r*.85, r*.16, 3, 14, .4, .02)
        ring = [(-15., -.5), (11., -.5)]+ragged([(11., 3.5), (6., 3.4), (2.5, 1.6), (-2.5, 1.1), (-6., 2.8),
                                                 (-9.2, 3.5), (-15., 3.5)], v.dice, .25)
        holes = [[(y-1.1, 1.1), (y+1.1, 1.1), (y+1.1, 2.4), (y-1.1, 2.4)] for y in (-12, -7.6, 8)]
        v.panel('plaster', [ring, *holes], .25, wall_at((21, 0, 0), X), rim='broken', outer='top')
        for s, y in ((1, 11.), (-1, -15.)):
            v.panel('plaster', [(-s*13, -.5), (-s*20.75, -.5), (-s*20.75, 3.5), (-s*18, 3.6), (-s*16, 2.9),
                                (-s*13, 4.1)], .25, wall_at((0, y, 0), Y*s), rim='broken', outer='top')
        v.rubble('plaster', [(v.dice.uniform(14, 22.5), v.dice.uniform(-13, 10), .1) for _ in range(26)], (.3, 1.5),
                 .45, 'broken')
    with v.wreck(SCORCH, crumple(.5, 2.2, 3), .55):
        v.panel('roof sheet', [(-15.3, -8.45), (-4.2, -8.45), (-5.4, -4), (-3.6, 0), (-15.3, 0)], .1,
                wall_at((13, 0, 4.3), Vector((.16, 0, 1)).normalized()))
        v.panel('roof sheet', [(0, -8.), (11.3, -8.), (11.3, 0), (2.6, 0)], .1,
                wall_at((13.2, 0, 4.1), Vector((.42, -.1, 1)).normalized()))
    for p, r in (((-14, 18, 9), 6), ((8, 18, 9), 6), ((13, 0, 8), 8), ((21, 4, 2.6), 3), ((21, -8, 2.6), 3)):
        v.spot('soot', p, r, 1.)


# -- ammunition igloo -------------------------------------------------------------------------

def mound(x, y, front=8.6, back=-11., top=5.3):
    side = min(1, max(0, (7.-abs(x))/4.6))
    end = min(1, max(0, (y-back)/5.6))
    ease = lambda t: t*t*(3-2*t)*.55+t*.45
    z = top*ease(side)*ease(end)
    return z+.22*noise.noise(Vector((x*.35, y*.35, 2.7)))*min(1, z)-(.4 if side == 0 or end == 0 else 0)


HEAD = [(-7.3, -.5), (7.3, -.5), (7.3, .75), (4.0, 4.2), (3.4, 5.6), (-3.4, 5.6), (-4.0, 4.2), (-7.3, .75)]
MOUTH = [(1.75, .02), (1.75, 3.35), (-1.75, 3.35), (-1.75, .02)]


def igloo_door(v, s):
    """Leaf hinged at x = 0, reaching to x = s*1.7."""
    v.box('green steel', (s*.86, 0, 1.7), (1.68, .14, 3.2), .02, 1, twin='igloo door')
    for z in (.45, 1.7, 2.95):
        v.box('green steel', (s*.86, .10, z), (1.6, .08, .14), twin='stock', hide=[-Y])
        v.rod('dark steel', [(s*.03, .12, z-.16), (s*.03, .12, z+.16)], .05, 6)
    v.rod('zinc', [(s*1.5, .16, .5), (s*1.5, .16, 2.9)], .035, 6)


def bunker(v):
    v.model('Bunker')
    xs = [-7.35+14.7*i/22 for i in range(23)]
    ys = [-11.3+19.7*i/24 for i in range(25)]
    v.skin('turf', [[(x, y, mound(x, y)) for x in xs] for y in ys], density=.75)
    with v.moved(wall_at((0, 8.9, 0), Y)):
        v.panel('old concrete', [HEAD, MOUTH[::-1]], .55)
    v.box('concrete', (0, 9.12, 3.62), (4.6, .9, .24), .03, 1)
    v.box('concrete', (0, 8.72, 5.68), (7.2, .75, .2), .03, 1)
    for s in (-1, 1):
        v.beam('concrete', (s*3.62, 8.72, 5.5), (s*7.35, 8.72, .92), .75, .16)
        v.box('old concrete', (s*7.0, 9.6, .1), (.5, 2.2, 1.2), .03, 1, hide=[-Z], twin='kerb')
        with v.moved(at(s*1.72, 8.72)):
            igloo_door(v, -s)
        v.rod('yellow steel', [(s*2.5, 10.4, -.3), (s*2.5, 10.4, 1.05)], .10, 8, True)
        v.rod('zinc', [(s*6.6, 8.2, -.2), (s*6.6, 8.2, 7.6)], .05, 5)
        v.box('dark steel', (s*2.6, 9.0, 3.9), (.35, .3, .25), .03, 1, twin='stock')
    v.box('grey steel', (2.35, 9.0, 1.5), (.5, .24, .7), .02, 1)
    v.rod('zinc', [(2.35, 8.98, 1.8), (2.35, 8.98, 3.9)], .03, 5)
    v.box('slab', (0, 10., -.22), (9.6, 2.3, .5), hide=[-Z], density=.8)
    v.box('green steel', (0, 8.98, 4.55), (1.3, .14, .7), .02, 1)
    for i in range(5):
        v.box('dark steel', (0, 9.08, 4.3+i*.125), (1.2, .08, .04), twin='stock')
    v.box('old concrete', (0, -4.2, 5.3), (1.1, 1.1, 1.2), .04, 1, hide=[-Z])
    v.lathe('green steel', [(.35, .5), (.35, .75), (.7, .75), (.7, .9), (.45, 1.1), (0, 1.15)], (0, -4.2, 5.2), Z, 12)
    v.print('bunker', (3.95, 8.9, 1.95), -X, Z, (2.3, 1.0), .4, only=['old concrete'], strength=.75)
    v.print('bunker limit', (-3.95, 8.9, 1.95), -X, Z, (2.3, .8), .4, only=['old concrete'], strength=.75)
    v.print('explosive', (-2.3, 8.9, 2.75), -X, Z, (.62, .62), .35, only=['old concrete'])
    bunker_ruin(v)


def bunker_ruin(v):
    v.model('BunkerWreck')
    n = 18
    xs = [-7.35+14.7*i/n for i in range(n+1)]
    ys = [-11.3+19.6*i/19 for i in range(20)]
    centre, seed = (.5, 2.2), Vector((4, 7, 1))
    def hole(x, y):
        return hypot(x-centre[0], (y-centre[1])*.8)*(1+.35*noise.noise(Vector((x, y, 0))*.5+seed))
    def high(x, y):
        z, d = mound(x, y), hole(x, y)
        if d < 4.2:
            z = min(z, .5+max(0, d-1.6)*2.1)
        return z+.75*exp(-((d-4.6)/1.1)**2)*min(1, z/2)+.35*noise.noise(Vector((x, y, 4))*.9)*min(1, max(0, z))
    with v.wreck(SCORCH, None, .6):
        def cover(i, j):
            d = hole((xs[j]+xs[j+1])/2, (ys[i]+ys[i+1])/2)
            return 'turf' if d > 6.2 else 'soil'
        v.burn = dict(v.burn, turf='turf')
        v.skin(cover, [[(x, y, high(x, y)) for x in xs] for y in ys], .35, 'burnt soil', 'burnt soil', density=1.1)
        # What is left of the vault stands round the hole.
        for a in range(0, 360, 30):
            r = v.dice.uniform(3.1, 3.7)
            p = (centre[0]+r*cos(radians(a)), centre[1]+r*1.2*sin(radians(a)))
            v.chunk('concrete', at(p[0], p[1], high(*p)+.45, radians(a+90))@
                    Matrix.Rotation(radians(v.dice.uniform(48, 86)), 4, 'X'), (2.2, 2.1, .45))
            v.bars((p[0], p[1], high(*p)+1.1), 2, 1.3, r=.025)
        v.box('slab', (0, 2.6, .1), (7.4, 11.6, .3), hide=[-Z])
        v.rubble('concrete', [(centre[0]+v.dice.gauss(0, 1.7), centre[1]+v.dice.gauss(0, 2.2), .8) for _ in range(16)],
                 (.5, 2.2), .4, 'broken')
        # Head wall: the left wing stands, the right part is out on the apron.
        left = [(7.3, -.5), (7.3, .75), (4.0, 4.2), (3.4, 5.6),
                (2.4, 5.6)]+ragged([(2.4, 5.6), (1.9, 4.3), (1.75, 3.35)], v.dice, .25, .5)+[(1.75, -.5)]
        with v.moved(wall_at((0, 8.9, 0), Y), Matrix.Rotation(radians(5), 4, 'X')):
            v.panel('old concrete', left, .55, rim='broken')
        right = [(-7.3, -.5), (-7.3, .75)]+ragged([(-7.3, .75), (-5.4, 1.7), (-3.4, 1.0), (-1.75, .7)], v.dice, .3,
                                                  .6)+[(-1.75, -.5)]
        with v.moved(wall_at((0, 8.9, 0), Y), Matrix.Rotation(radians(9), 4, 'X')):
            v.panel('old concrete', right, .55, rim='broken')
        top = ragged([(-2.2, -1.2), (2.4, -1.4)], v.dice, .2, .6,
                     True)+ragged([(2.6, .9), (-1.7, 1.2)], v.dice, .25, .6, True)
        with v.moved(at(3.9, 11.0, .55, radians(24)), Matrix.Rotation(radians(-14), 4, 'X')):
            v.panel('old concrete', top, .5, rim='broken')
        with v.moved(at(-1.75, 8.95, 0, radians(-118))):
            igloo_door(v, 1)
        with v.moved(at(-1.2, 12.4, .15, radians(35)), Matrix.Rotation(radians(-87), 4, 'X')):
            igloo_door(v, 1)
        v.box('slab', (0, 10., -.22), (9.6, 2.3, .5), hide=[-Z])
        v.rubble('concrete', [(v.dice.gauss(1, 3.6), v.dice.uniform(9.2, 13.), .03) for _ in range(30)], (.25, 1.3), .5,
                 'broken')
        v.rod('burnt', [(-6.6, 8.2, -.2), (-6.5, 8.2, 3.), (-5.6, 8.9, 5.2)], .05, 4)
    v.spot('soot', (.5, 6, 3), 6, 1.1)


# -- command bunker ---------------------------------------------------------------------------

def berm(v, finish, high=2.7, rows=4, notch=3.2, hole=None, thick=0.):
    """Earth against three sides; open before the entrance."""
    outer, inner, n = (11., 8.), (8.4, 5.4), 44
    def ring(t):
        a, b = (outer[k]+(inner[k]-outer[k])*t for k in (0, 1))
        out = []
        for i in range(n):
            w = 2*pi*i/n
            c, s = cos(w), sin(w)
            x, y = a*abs(c)**.42*(1 if c > 0 else -1), b*abs(s)**.42*(1 if s > 0 else -1)
            z = high*(t*t*(3-2*t)*.5+t*.5)
            z = z+.25*noise.noise(Vector((x, y, 3))*.5)*min(1, z) if t else -.4
            if hole and t:
                z = hole(x, y, z)
            out.append((x, y, z))
        return out
    foot = ring(0)
    open_ = lambda j, wide: abs(foot[j % n][0]) < wide and foot[j % n][1] > 0
    kept = [not open_(j, notch) and not open_(j+1, notch-.6) for j in range(n)]
    courses = [ring(i/rows) for i in range(rows+1)]
    v.skin(finish, courses, thick, 'burnt soil', 'burnt soil', loop=True, density=.8, keep=lambda i, j: kept[j])
    if thick:
        return
    for j in range(n): # Walls of concrete hold the earth at the entrance.
        if kept[j] != kept[j-1]:
            line = [Vector(c[j]) for c in courses]
            way = Vector((line[-1].x-line[0].x, line[-1].y-line[0].y, 0))
            place = Matrix((way.normalized().cross(Z), way.normalized(), Z)).transposed().to_4x4()
            place.translation = Vector((line[0].x, line[0].y, 0))
            edge = [((p-line[0]).to_2d().length, p.z+.16) for p in line]
            v.prism('old concrete', [(-.12, -.4), (way.length+.1, -.4), (way.length+.1, edge[-1][1]), *edge[::-1][:-1],
                                     (-.12, .12)], -.16, .16, place=place)


def stack(v, x, y, z, high, r=.28):
    v.lathe('grey steel', [(r, 0), (r, high)], (x, y, z), Z, 10, twin=f'stack {high}')
    v.lathe('grey steel', [(r*.9, high), (r*1.9, high), (r*1.9, high+.12), (r*1.2, high+.42), (0, high+.5)], (x, y, z),
            Z, 10, twin='hood')


def command(v):
    v.model('Command')
    berm(v, 'turf')
    slab_ = [(-9.2, -6.2), (9.2, -6.2), (9.2, 6.2), (-9.2, 6.2)]
    v.box('old concrete', (0, 0, 2.6), (17., 10.9, 1.4), hide=[Z, -Z])
    v.box('old concrete', (0, 5.32, .8), (7.4, .3, 2.6), hide=[Z, -Z, -Y])
    v.box('concrete', (0, 0, 3.75), (18.6, 12.6, 1.0), .16, 1)
    v.box('old concrete', (-3.6, -1.2, 4.6), (7.2, 5.4, .75), .10, 1, hide=[-Z])
    # Entrance: a gate in a recess, a splinter wall before it, sandbags up to the berm.
    v.box('void', (0, 5.53, 1.2), (2.6, .06, 2.4), twin='stock')
    v.box('green steel', (-.62, 5.62, 1.15), (1.2, .12, 2.3), .02, 1)
    v.box('green steel', (.98, 5.98, 1.15), (.12, 1.2, 2.3), .02, 1, place=None)
    for s in (-1, 1):
        v.box('old concrete', (s*1.75, 6.2, 1.2), (.5, 1.5, 3.4), .05, 1, twin='gate post')
        v.box('sandbag', (s*3.1, 7.2, .75), (1.0, 2.3, 2.5), .18, 2, cuts=(1, 3, 3),
              warp=lambda p: p+noise.noise_vector(p*1.6)*.12, hide=[-Z])
    v.box('concrete', (0, 6.3, 3.05), (4.4, 1.7, .4), .04, 1)
    v.box('old concrete', (0, 8.5, .85), (5.4, .5, 2.7), .05, 1, hide=[-Z])
    v.box('slab', (0, 7.1, -.22), (5.0, 2.6, .5), hide=[-Z], twin='stock')
    v.box('sandbag', (6.3, 7.6, .3), (4.2, .9, 1.5), .18, 2, cuts=(5, 1, 2),
          warp=lambda p: p+noise.noise_vector(p*1.3+X*9)*.12, hide=[-Z])
    # Slits of the observation block.
    for x in (-5.8, -3.6, -1.4):
        v.box('void', (x, 1.46, 4.68), (1.5, .10, .24), twin='stock')
    for x, y, h in ((5.6, 3.2, 1.1), (6.8, 3.2, 1.1), (2.2, -4.4, .8), (7.6, -4.6, 1.4)):
        stack(v, x, y, 4.24, h)
    v.box('grey steel', (4.3, -1.2, 4.95), (2.3, 1.7, 1.4), .06, 1)
    for i in range(6):
        v.box('dark steel', (4.3, -.31, 4.5+i*.18), (2.0, .05, .05), twin='stock')
    v.lathe('dark steel', [(.6, 0), (.6, .14), (.5, .14), (.47, .03), (0, .03)], (4.3, -1.2, 5.65), Z, 14)
    v.rod('zinc', [(3.1, -1.2, 4.4), (.5, -1.2, 4.4)], .11, 6)
    # Antennas: a small lattice mast, whips, and a dish.
    legs = lambda t: [Vector((-7.6+r*cos(a), -4.4+r*sin(a), 4.2+6.*t)) for r in (.42-.14*t,) for a in (0, 2.1, 4.2)]
    v.lattice('grey steel', legs, [i/5 for i in range(6)], .06, .035)
    v.rod('white steel', [(-7.6, -4.4, 10.1), (-7.6, -4.4, 13.)], .035, 5)
    for a in (.4, 2.5, 4.6):
        v.rod('zinc', [(-7.6, -4.4, 9.6), (-7.6+3.*cos(a), max(-6., -4.4+3.*sin(a)), 4.3)], .015, 3)
    for x, y, h in ((.2, 1.1, 4.6), (-6.9, .9, 3.6), (8.6, 5.6, 5.2)):
        v.rod('dark steel', [(x, y, 4.2), (x, y, 4.9)], .06, 5)
        v.rod('dark steel', [(x, y, 4.9), (x+.12, y, 4.9+h)], .025, 4)
    with v.moved(at(-1.4, -4.2, 5.7, radians(35)), Matrix.Rotation(radians(58), 4, 'X')):
        v.lathe('white steel', [(0, 0), (.45, .06), (.85, .24), (1.1, .46), (1.13, .44), (.86, .17), (.45, -.03),
                                (0, -.08)][::-1], n=20)
        v.rod('white steel', [(0, 0, 0), (0, 0, .8)], .05, 6, True)
    v.rod('grey steel', [(-1.4, -4.2, 4.2), (-1.4, -4.2, 5.6)], .09, 7)
    v.print('command', (0, 8.75, 1.5), -X, Z, (4.6, .7), .3, only=['old concrete'], strength=.8)
    command_ruin(v)


def command_ruin(v):
    v.model('CommandWreck')
    hit = (2.4, .6)
    away = lambda x, y: hypot(x-hit[0], y-hit[1])
    with v.wreck(SCORCH, None, .62):
        v.burn = dict(v.burn, turf='turf')
        def torn(x, y, z):
            return z*(1-.35*exp(-(away(x, y)/5)**2))+.3*noise.noise(Vector((x, y, 0))*.8)*min(1, z)
        berm(v, lambda i, j: 'turf' if i < 2 else 'soil', hole=torn, thick=.35)
        v.box('slab', (0, 0, -.15), (16.4, 10.4, .4), hide=[-Z, X, -X, Y, -Y], density=.6)
        # Walls with breaches.
        for s, out, half in ((1, Y, 8.5), (-1, -Y, 8.5), (1, X, 5.5), (-1, -X, 5.5)):
            low = 1.2 if out in (Y, X) else 2.4
            line = [(half, 3.2), (half*.5, 2.9), (half*.1, low), (-half*.35, low+.5), (-half*.7, 3.0), (-half, 3.2)]
            depth = 5.5 if half > 6 else 8.5
            if half < 6: # They end behind the long ones.
                half, line = half-.6, [(a*4.9/5.5, b) for a, b in line]
            v.panel('old concrete', [(-half, -.5), (half, -.5)]+ragged(line, v.dice, .28, .9), .6,
                    wall_at(out*depth, out), rim='broken', outer='top')
        # The roof broke in the middle: its parts lean inwards.
        def roof(points, place):
            v.panel('concrete', ragged(points+points[:1], v.dice, .16, 1.3)[:-1], .95, place, rim='broken')
        roof([(-9.3, -6.3), (-1.2, -6.3), (.2, -2.2), (-1.4, 1.2), (-.4, 6.3), (-9.3, 6.3)],
             turned_about((-9, 0, 4), radians(12), 'Y')@Matrix.Translation((0, 0, 4.2)))
        roof([(5.6, -6.3), (9.3, -6.3), (9.3, 6.3), (4.4, 6.3), (5.9, 2.5), (4.6, -1.5)],
             turned_about((9, 0, 4), radians(-31), 'Y')@Matrix.Translation((0, 0, 4.1)))
        roof([(-2., -2.6), (1.8, -2.2), (1.4, 2.4), (-1.6, 2.)],
             at(2.6, 2.6, 1.75, .5)@Matrix.Rotation(radians(28), 4, 'X'))
        roof([(-1.8, -1.6), (1.6, -1.9), (1.9, 1.2), (-1.2, 1.7)],
             at(2.4, -3.2, 1.9, 1.2)@Matrix.Rotation(radians(-33), 4, 'X'))
        for y in (-5, -3, -1, 1, 3, 5):
            v.bars((-.6, y, 3.1), 3, 1.8, way=(1, 0, -.3), r=.028)
            v.bars((5.6, y, 2.6), 3, 1.6, way=(-1, 0, -.2), r=.028)
        v.heap('soil', hit, 5, 4.6, 1.3, 4, 16, .5, .05)
        v.rubble('concrete', [(hit[0]+v.dice.gauss(0, 2.4), hit[1]+v.dice.gauss(0, 2.4), .8) for _ in range(22)],
                 (.5, 1.9), .4, 'broken')
        v.box('old concrete', (-5.4, -1.2, 4.5), (3.6, 5.4, .75), .10, 1, hide=[-Z],
              place=turned_about((-9, 0, 4), radians(12), 'Y'))
        v.box('old concrete', (0, 8.5, .6), (5.4, .5, 2.4), .05, 1, place=turned_about((0, 8.5, 0), radians(-19), 'X'))
        for s in (-1, 1):
            v.box('sandbag', (s*3.4, 7.2, .4), (1.8, 2.3, 1.6), .25, 2, cuts=(1, 3, 2),
                  warp=lambda p: p+noise.noise_vector(p*1.6+Y*s)*.25, hide=[-Z])
        v.rubble('concrete', [(v.dice.uniform(-9, 10), v.dice.uniform(6.2, 9.5), .1) for _ in range(20)], (.25, 1.1),
                 .5, 'broken')
        legs = lambda t: [Vector((-7.6+7*t*.8+.35*cos(a), -4.4-1.6*t+.35*sin(a), 3.8+2.9*sin(t*3.05)-1.1*t))
                          for a in (0, 2.1, 4.2)]
        v.lattice('grey steel', legs, [i/4 for i in range(5)], .06, .035)
        v.lathe('grey steel', [(.28, 0), (.28, 1.6), (.24, 1.6), (.24, .2), (0, .2)], (7.4, 3., 2.7),
                Vector((-.5, .3, 1)), 9)
        v.box('grey steel', (2., -.6, 2.1), (2.2, 1.6, 1.3), .06, 1, place=turned_about((2, -.6, 2), radians(35), 'X'))
    v.spot('soot', (2.4, .6, 3.6), 7, 1.1)
    v.spot('soot', (0, 6, 2.), 3.5, 1.)

"""Watch tower, surveillance radar and transformer station, standing and fallen."""
from math import cos, exp, hypot, pi, radians, sin, tau

from mathutils import Matrix, Vector, noise
from site_kit import X, Y, Z, at, crumple, ragged, turned_about, wall_at
from site_shelters import SCORCH


def square(low, high, z0, z1, middle=(0, 0)):
    """Four legs that lean together; t from 0 to 1."""
    def legs(t):
        r = low+(high-low)*t
        return [Vector((middle[0]+sx*r, middle[1]+sy*r, z0+(z1-z0)*t)) for sx,
                sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return legs


def ladder(v, finish, a, b, wide=.5, out=-Y, cage=True):
    a, b, out = Vector(a), Vector(b), Vector(out)
    side = (b-a).cross(out).normalized()
    for s in (-1, 1):
        v.rod(finish, [a+side*s*wide/2, b+side*s*wide/2], .03, 4)
    count = round((b-a).length/.36)
    for i in range(1, count):
        p = a.lerp(b, i/count)
        v.rod(finish, [p-side*wide/2, p+side*wide/2], .018, 3)
    if cage:
        for i in range(8, count, 3):
            p = a.lerp(b, i/count)
            v.rod(finish, [p+side*(-.36)+out*.02, p-side*.30+out*.55, p+out*.75, p+side*.30+out*.55,
                           p+side*.36+out*.02], .02, 3)
        for k in (-.30, 0, .30):
            v.rod(finish, [a.lerp(b, 8/count)+side*k+out*(.75-.2*(k != 0)), b+side*k+out*(.75-.2*(k != 0))], .02, 3)


# -- watch tower ------------------------------------------------------------------------------

def cabin(v, z):
    """Glazed cab, 4.2 m wide, its panes leaning outwards."""
    h0, h1, a, b = z+.95, z+2.35, 2.05, 2.35
    v.box('green steel', (0, 0, z+.08), (5.9, 5.9, .16), twin='tower deck')
    v.box('white steel', (0, 0, z+.55), (4.1, 4.1, .8), .03, 1, hide=[-Z, Z])
    for k in range(4):
        with v.moved(at(0, 0, 0, k*pi/2)):
            v.skin('glass', [[(x*w, w, h) for x in (1, 0, -1)] for h, w in ((h0, a-.05), (h1, b-.05))], density=1.,
                   twin='cab glass')
            for i in range(4):
                x = -1+i*.5
                v.beam('white steel', (x*a, a, h0), (x*b, b, h1), .09, ends=False)
            v.box('white steel', (0, a, h0), (2*a+.1, .12, .10), twin='stock')
            v.box('white steel', (0, b, h1), (2*b+.1, .14, .14), twin='stock')
    v.box('inner steel', (0, 0, h0+.05), (3.9, 3.9, .06), twin='stock')
    v.box('grey steel', (0, 0, h1+.20), (5.4, 5.4, .24), .05, 1)
    v.box('grey steel', (0, 0, h1+.37), (3.6, 3.6, .14), hide=[-Z], twin='stock')
    ring = [(2.85*x, 2.85*y, z+.16) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    v.rail('yellow steel', ring, 1.08, .028, 1.45, 2, True)


def tower(v):
    v.model('Tower')
    legs = square(2.75, 2.05, .15, 10.6)
    v.box('concrete', (0, 0, -.1), (6.9, 6.9, .6), .05, 1, hide=[-Z], density=.9)
    for p in legs(0):
        v.box('concrete', (p.x, p.y, .35), (.9, .9, .4), .04, 1, twin='tower foot', hide=[-Z])
    v.lattice('green steel', legs, [0, .24, .46, .66, .84, 1.], .20, .09)
    for s in (-1, 1): # Bearers of the deck.
        v.beam('green steel', (-2.6, s*1.2, 10.62), (2.6, s*1.2, 10.62), .2, .24)
        v.beam('green steel', (s*2.05, -2.05, 10.42), (s*2.05, 2.05, 10.42), .16, .2)
    cabin(v, 10.75)
    # Stair in the frame: flights between landings on both sides.
    marks = [.15, 2.8, 5.4, 8.0, 10.6]
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        s = 1 if i % 2 else -1
        x = s*.55
        p, q = Vector((x, -1.35*s, a+.05)), Vector((x, 1.35*s, b))
        for w in (-.42, .42):
            v.beam('green steel', p+X*w, q+X*w, .05, .22, ends=False)
            v.rod('yellow steel', [p+X*w+Z*1., q+X*w+Z*1.], .025, 3)
        for k in range(1, 10):
            r = p.lerp(q, k/10)
            v.box('zinc', r, (.8, .26, .04), twin='stock')
        if i < 3:
            v.box('zinc', (0, 1.75*s, b), (2.6, .85, .06), twin='stock')
    v.box('grey steel', (2.3, 0, 1.25), (.5, 1.1, 1.7), .04, 1)
    v.rod('zinc', [(2.25, .2, 2.1), (1.95, .2, 6), (1.85, .2, 10.6)], .05, 5)
    # Roof: mast with aerials, lamp, siren, searchlight on the rail.
    v.rod('white steel', [(1.2, 1.2, 13.4), (1.2, 1.2, 16.2)], .06, 6, True)
    v.rod('red steel', [(1.2, 1.2, 15.4), (1.2, 1.2, 16.25)], .065, 6, True)
    v.rod('zinc', [(.5, 1.2, 15.2), (1.9, 1.2, 15.2)], .025, 4)
    for x in (.5, 1.9):
        v.rod('dark steel', [(x, 1.2, 15.2), (x, 1.2, 16.4)], .02, 3)
    v.rod('dark steel', [(-1.5, -1.4, 13.4), (-1.5, -1.4, 16.)], .025, 4)
    v.box('grey steel', (-.9, .6, 13.75), (1.2, .9, .6), .05, 1)
    v.lathe('grey steel', [(0, -.2), (.12, -.2), (.30, .25), (.28, .25), (.1, -.1)], (2.0, -1.4, 13.75), Y, 10)
    v.lathe('dark steel', [(0, -.22), (.26, -.2), (.30, .16), (.27, .18)], (2.75, 2.6, 12.3), Vector((.5, 1, -.35)), 12)
    v.lathe('glass', [(.28, .165), (0, .165)], (2.75, 2.6, 12.3), Vector((.5, 1, -.35)), 12, twin='stock')
    v.print('number 07', (0, 2.05, 11.35), -X, Z, (1.1, .62), .3, only=['white steel'])
    tower_ruin(v)


def tower_ruin(v):
    v.model('TowerWreck')
    legs = square(2.75, 2.05, .15, 10.6)
    with v.wreck(SCORCH, None, .7):
        v.box('concrete', (0, 0, -.1), (6.9, 6.9, .6), .05, 1, hide=[-Z])
        for p in legs(0):
            v.box('concrete', (p.x, p.y, .35), (.9, .9, .4), .04, 1, twin='tower foot', hide=[-Z])
        # It buckled at a third of its height and fell to the right.
        def fall(p):
            t = max(0, min(1, (p.z-2.2)/2.6))
            t = t*t*(3-2*t)
            hinge, turn = Vector((1.6, 0, 3.4)), Matrix.Rotation(radians(104)*t, 3, 'Y')
            q = hinge+turn@(p-hinge) if t else p.copy()
            q += noise.noise_vector(p*.55+Vector((3, 1, 7)))*.42*min(1, p.z/3)
            return Vector((q.x, q.y, max(q.z, .06+.05*noise.noise(p*3))))
        v.bend = fall
        v.lattice('green steel', legs, [0, .24, .46, .66, .84, 1.], .20, .09)
        marks = [.15, 2.8, 5.4, 8.0, 10.6]
        for i, (a, b) in enumerate(zip(marks, marks[1:])):
            s = 1 if i % 2 else -1
            p, q = Vector((s*.55, -1.35*s, a+.05)), Vector((s*.55, 1.35*s, b))
            for w in (-.42, .42):
                v.beam('green steel', p+X*w, q+X*w, .05, .22, ends=False)
            for k in range(1, 10, 2):
                v.box('zinc', p.lerp(q, k/10), (.8, .26, .04), twin='stock')
        v.bend = crumple(.22, 1.3, 4)
        # The cab lies on its side, its panes gone, the roof beside it.
        with v.moved(at(12.2, .4, 2.0, .15), Matrix.Rotation(radians(97), 4, 'Y'), Matrix.Translation((0, 0, -11.8))):
            z, h0, h1, a, b = 10.75, 11.7, 13.1, 2.05, 2.35
            v.box('green steel', (0, 0, z+.08), (5.7, 5.7, .16), cuts=(3, 3, 1))
            for k in range(4):
                with v.moved(at(0, 0, 0, k*pi/2)):
                    v.box('white steel', (0, a-.05, z+.5), (4.0, .10, .85), cuts=(3, 1, 1))
                    for i in range(4):
                        if v.dice.random() < .8:
                            x = -1+i*.5
                            v.beam('white steel', (x*a, a, h0), (x*b, b, h1), .09, ends=False)
                    v.box('white steel', (0, b, h1), (2*b+.1, .14, .14), twin='stock')
            v.box('inner steel', (0, 0, z+.3), (3.9, 3.9, .08), twin='stock')
        v.box('grey steel', (0, 0, 0), (5.2, 5.2, .24), cuts=(3, 3, 1),
              place=at(15.2, 2.4, 1.0, .5)@Matrix.Rotation(radians(28), 4, 'X'))
        v.rod('white steel', [(14.6, -1.6, .2), (17.4, -3.2, .5)], .06, 5, True)
        v.rod('yellow steel', [(9.4, 3.2, .3), (11.4, 4.0, 1.2), (13.2, 3.7, .2)], .03, 4)
        v.bend = None
        v.heap('ash', (12.6, .6), 4.4, 3.6, .3, 3, 18, .5, .01)
        for _ in range(16):
            v.box('void', (0, 0, 0), (v.dice.uniform(.2, .7), v.dice.uniform(.2, .6), .02), twin='stock',
                  place=at(v.dice.uniform(8, 16), v.dice.uniform(-4, 5), .33, v.dice.uniform(0, 3))@
                  Matrix.Rotation(v.dice.uniform(-.3, .3), 4, 'X'))
        v.rubble('concrete', [(v.dice.gauss(1, 2.), v.dice.gauss(0, 2.4), .2) for _ in range(9)], (.2, .7), .6,
                 'broken')
    v.spot('soot', (0, 0, 1.), 4.5, .8)
    v.spot('soot', (12, .5, 1.5), 4.5, .9)


# -- surveillance radar -----------------------------------------------------------------------

DISH = 13.2 # Height of the bearing the reflector turns on.


def bowl(u, w):
    """Reflector, 10.4 by 5.2 m, bent both ways and leaning back; it looks along +y."""
    x, z = u*5.2, w*2.6
    return Vector((x, -.95+x*x/17.5+(z*z)/11.-z*.10, 3.05+z))


def reflector(v, turn=True, lost=0.):
    v.lathe('grey steel', [(0, 0)]*(lost > 0)+[(.95, 0), (.95, .25), (.62, .4), (.5, 1.3), (0, 1.3)], (0, 0, DISH), Z,
            14)
    with v.moved(Matrix.Translation((0, 0, DISH))):
        inside = lambda u, w: abs(u)**3.2+abs(w)**3.2 < 1.03
        rows, columns = 25, 18
        for i in range(rows): # Bars instead of a mesh: one sees through both.
            w = -1+2*i/(rows-1)
            half = (1-min(1, abs(w)**3.2))**(1/3.2)
            if v.dice.random() < lost:
                continue
            half = max(half, .62)
            line = [bowl(half*(-1+2*j/columns), w) for j in range(columns+1)]
            v.rod('white steel', line, .032, 3)
        for j in range(13): # Ribs behind them.
            u = -1+2*j/12
            half = min(1, max(.60, (1-min(1, abs(u)**3.2))**(1/3.2)))
            line = [bowl(u, half*(-1+2*i/6)) for i in range(7)]
            depth = .16+.32*(1-abs(u))
            for a, b in zip(line, line[1:]):
                v.beam('white steel', a-Y*.07, b-Y*.07, .05, .10, up=Y, ends=False)
            back = [p-Y*(depth+.10) for p in line]
            if j % 2 == 0:
                for a, b in zip(back, back[1:]):
                    v.beam('grey steel', a, b, .06, ends=False)
                for k in range(0, 7, 2):
                    v.beam('grey steel', line[k], back[min(6, k+1)], .045, ends=False)
        for w in (-.62, 0., .62): # Trusses from side to side.
            line = [bowl(-1+2*i/8, w)-Y*(.28+.32*(1-abs(-1+2*i/8))) for i in range(9)]
            for a, b in zip(line, line[1:]):
                v.beam('grey steel', a, b, .08, ends=False)
        # Yoke, drive and the arm with the horn before the bowl.
        for s in (-1, 1):
            v.beam('grey steel', (s*.5, -.1, 1.1), (s*1.3, -1.35, 3.0), .20)
            v.beam('grey steel', (s*.5, -.1, 1.1), (s*2.6, -.85, 2.9), .13)
            v.beam('grey steel', (s*.4, .2, 1.2), (s*.35, 3.7, 1.55), .12)
        v.box('grey steel', (0, -.2, 1.15), (1.7, 1.5, .75), .08, 1)
        v.box('grey steel', (0, -1.55, 1.7), (1.2, .7, .9), .06, 1)
        v.beam('white steel', (0, .2, .95), (0, 3.9, 1.15), .16, .22)
        v.beam('white steel', (0, 3.8, 1.1), (0, 3.9, 2.0), .14)
        v.lathe('white steel', [(.12, -.45), (.14, 0), (.34, .5), (.31, .5), (0, .1)], (0, 3.75, 2.15),
                Vector((0, -1, .22)), 8, turn=pi/8)
        v.box('white steel', (0, 1.3, 5.75), (6.8, .16, .42), .03, 1) # Interrogator bar on top.
        for x in (-2, 2):
            v.beam('grey steel', (x, 1.25, 5.6), (x*.95, .2, 5.3), .07)


def site_radar(v):
    v.model('SiteRadar')
    # Equipment building with the tower standing beside its door.
    x0, x1, y0, y1, h = -6.2, 6.2, -5.4, 4.6, 3.7
    v.box('old concrete', (0, -.4, -.1), (13.4, 11.2, .6), .05, 1, hide=[-Z], density=.7)
    door = [(-1.0, .26), (1.0, .26), (1.0, 2.5), (-1.0, 2.5)]
    gaps = [[(x-.8, 1.7), (x+.8, 1.7), (x+.8, 2.6), (x-.8, 2.6)] for x in (-4.2, 3.6)]
    v.panel('plaster', [[(-6.2, .15), (6.2, .15), (6.2, h), (-6.2, h)], door, *gaps], .25, wall_at((0, y1, 0), Y),
            back=False, outer=False)
    for g in gaps:
        v.panel('glass', g, 0, wall_at((0, y1-.14, 0), Y), back=False, rim=False, twin='radar glass')
    v.box('green steel', (0, y1-.12, 1.35), (2.0, .08, 2.3), .02, 1)
    v.panel('plaster', [(-6.2, .15), (6.2, .15), (6.2, h), (-6.2, h)], .25, wall_at((0, y0, 0), -Y), back=False,
            rim=False)
    for s in (-1, 1):
        v.panel('plaster', [(-5., .15), (5., .15), (5., h), (-5., h)], .25, wall_at((s*x1, -.4, 0), X*s), back=False,
                rim=False)
        for i in range(2):
            v.box('dark steel', (s*(x1+.04), -2.8+i*4.6, 2.4), (.12, 1.5, .9), twin='louvre box')
            for k in range(6):
                v.box('grey steel', (s*(x1+.12), -2.8+i*4.6, 2.04+k*.14), (.06, 1.4, .05), twin='stock')
    v.box('concrete', (0, -.4, h+.16), (13., 10.6, .34), .04, 1, density=.8)
    v.box('concrete', (0, 5.2, 2.85), (3.2, 1.4, .16), .02, 1)
    for x, y in ((-4.6, 2.2), (4.7, 2.4)):
        v.box('grey steel', (x, y, 4.75), (1.7, 1.5, .9), .06, 1, twin='radar cooler')
        v.lathe('dark steel', [(.55, 0), (.55, .12), (.48, .12), (.45, .02), (0, .02)], (x, y, 5.2), Z, 12,
                twin='cooler fan')
    # Tower on the roof beams.
    legs = square(3.5, 1.55, h+.3, 12.0, (0, -.4))
    v.lattice('white steel', legs, [0, .27, .51, .73, .89, 1.], .22, .10)
    for p in legs(0):
        v.box('concrete', (p.x, p.y, h+.45), (.7, .7, .3), .03, 1, twin='radar foot', hide=[-Z])
    v.box('grey steel', (0, -.2, 12.1), (5.6, 5.2, .2), hide=None, twin='radar deck')
    ring = [(2.7*x, -.2+2.5*y, 12.2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    v.rail('yellow steel', ring, 1.05, .028, 1.35, 2, True)
    v.lathe('grey steel', [(1.35, 0), (1.35, .15), (1.1, .2), (1.05, DISH-12.2-.02), (0, DISH-12.2-.02)], (0, 0, 12.2),
            Z, 16)
    ladder(v, 'yellow steel', (0, -4.35, 4.1), (0, -2.1, 12.2), out=-Y)
    v.beam('zinc', (1.0, -3.9, 4.), (.8, -1.75, 12.), .35, .10)
    v.rod('red steel', [(2.6, 2.2, 13.2), (2.6, 2.2, 14.3)], .05, 5, True)
    for s in (-1, 1):
        v.rod('zinc', [(s*6.35, 4.9, .1), (s*6.35, 4.9, 8.8)], .035, 4)
    v.box('green steel', (-8.4, 0, .85), (2.2, 3.6, 1.7), .06, 1)
    v.box('old concrete', (-8.4, 0, -.12), (2.8, 4.2, .4), hide=[-Z], twin='stock')
    v.rod('rust', [(-8.4, 1.2, 1.7), (-8.4, 1.2, 2.6)], .08, 7)
    v.print('danger radar', (2.4, 4.6, 1.55), -X, Z, (1.2, .7), .3)
    v.child('SiteRadarDish', (0, 0, DISH))
    reflector(v)
    radar_ruin(v)


def radar_ruin(v):
    v.model('SiteRadarWreck')
    h = 3.7
    with v.wreck(SCORCH, None, .66):
        v.box('old concrete', (0, -.4, -.1), (13.4, 11.2, .6), .05, 1, hide=[-Z])
        def wall(half, line, place, holes=()):
            v.panel('plaster', [[(-half, .15), (half, .15)]+ragged(line, v.dice, .22, .8), *holes], .3, place,
                    rim='broken', outer='top')
        wall(6.2, [(6.2, 3.7), (3., 3.7), (.6, 3.0), (-1.6, 3.6), (-6.2, 3.7)], wall_at((0, 4.6, 0), Y),
             [[(-1, .26), (1, .26), (1, 2.5), (-1, 2.5)], [(-5, 1.7), (-3.4, 1.7), (-3.4, 2.6), (-5, 2.6)],
              [(2.8, 1.7), (4.4, 1.7), (4.4, 2.6), (2.8, 2.6)]])
        wall(6.2, [(6.2, 3.7), (2, 3.5), (-1.4, 2.2), (-4, 1.0), (-6.2, .8)], wall_at((0, -5.4, 0), -Y))
        wall(4.7, [(4.7, .9), (2.6, 1.3), (0, .7), (-2.6, 2.4), (-4.7, 3.7)], wall_at((6.2, -.4, 0), X))
        wall(4.7, [(4.7, 3.7), (0, 3.7), (-4.7, 3.7)], wall_at((-6.2, -.4, 0), -X))
        # Roof: one half in place, the other hangs down into the rooms.
        half = [(-6.5, -5.7), (.8, -5.7), (1.9, -2.6), (.6, .4), (1.8, 3.), (1., 4.9), (-6.5, 4.9)]
        v.panel('concrete', ragged(half+half[:1], v.dice, .15, 1.2)[:-1], .34, at(0, 0, h+.33), rim='broken')
        other = [(1.6, -5.7), (6.5, -5.7), (6.5, 4.9), (1.8, 4.9), (2.6, 2.), (1.2, -.6)]
        v.panel('concrete', ragged(other+other[:1], v.dice, .15, 1.2)[:-1], .34,
                turned_about((1.2, 0, 4), radians(27), 'Y')@Matrix.Translation((0, 0, h+.2)), rim='broken')
        for y in (-4.5, -2.5, -.5, 1.5, 3.5):
            v.bars((1.7, y, h+.15), 2, 1.5, way=(1, 0, -.4), r=.025)
        # The tower went over its right legs.
        legs = square(3.5, 1.55, h+.3, 12.0, (0, -.4))
        def fall(p):
            t = max(0, min(1, (p.z-3.9)/3.2))
            t = t*t*(3-2*t)
            hinge = Vector((2.6, 0, 4.4))
            q = hinge+Matrix.Rotation(radians(108)*t, 3, 'Y')@(p-hinge)
            q += noise.noise_vector(p*.5+Vector((1, 5, 2)))*.45*min(1, max(0, p.z-4)/2)
            return Vector((q.x, q.y, max(q.z, .1)))
        v.bend = fall
        v.lattice('white steel', legs, [0, .27, .51, .73, .89, 1.], .22, .10)
        v.box('grey steel', (0, -.2, 12.1), (5.6, 5.2, .2), cuts=(3, 3, 1))
        # The reflector lies beside the house, folded.
        squash = crumple(.75, 2.6, 6)
        v.bend = lambda p: (lambda q: Vector((q.x, q.y, max(q.z, .08))))(squash(p))
        with v.moved(at(12.4, 1.2, 1.9, radians(-28)), Matrix.Rotation(radians(-68), 4, 'X'),
                     Matrix.Rotation(radians(16), 4, 'Y'), Matrix.Translation((0, .6, -DISH-3.))):
            reflector(v, lost=.18)
        v.bend = None
        v.heap('ash', (3.2, -.6), 3.6, 4., .9, 3, 16, .6, .2)
        v.rubble('plaster', [(v.dice.gauss(4.5, 2.4), v.dice.gauss(-1, 3.4), .2) for _ in range(30)], (.3, 1.7), .4,
                 'broken')
        v.box('green steel', (-8.4, 0, .8), (2.2, 3.6, 1.5), .06, 1, cuts=(2, 3, 2), warp=crumple(.3, 1.4, 2))
        v.box('old concrete', (-8.4, 0, -.12), (2.8, 4.2, .4), hide=[-Z], twin='stock')
    for p, r in (((0, 4.6, 3.), 3.5), ((-4, 4.6, 2.8), 2.4), ((2, 0, 4), 5.5), ((6.2, 0, 2), 4.), ((-8.4, 0, 1), 3)):
        v.spot('soot', p, r, 1.)


# -- transformer station ----------------------------------------------------------------------

def insulator(v, a, b, r=.11, discs=3, finish='porcelain'):
    a, b = Vector(a), Vector(b)
    long = (b-a).length
    line = [(r*.5, 0)]
    for i in range(discs):
        z = long*(i+.5)/discs
        line += [(r, z), (r*.55, z+long/discs*.32)]
    v.lathe(finish, line+[(r*.4, long)], a, b-a, 5, twin=f'insulator {long:.2f} {r}')


def transformer(v, place, burnt=False):
    """Oil tank with radiators, conservator and bushings; 5 by 4 by 5 m."""
    with v.moved(place):
        v.box('old concrete', (0, 0, .1), (5.6, 4.4, .7), .04, 1, hide=[-Z], twin='transformer foot')
        v.box('grey steel', (0, 0, 1.9), (3.2, 1.7, 2.7), .06, 1, cuts=(2, 1, 2) if burnt else None,
              twin='transformer tank')
        for x in (-1.2, -.4, .4, 1.2):
            for s in (-1, 1):
                v.box('grey steel', (x, s*.89, 1.9), (.08, .10, 2.5), twin='stock')
        v.box('grey steel', (0, 0, 3.32), (3.4, 1.9, .12), twin='transformer lid')
        for s in (-1, 1): # Radiators: banks of thin plates.
            for i in range(6):
                v.box('grey steel', (-1.3+i*.52, s*1.45, 1.95), (.07, .72, 2.1), twin='radiator plate')
            for z in (1.0, 2.9):
                v.rod('grey steel', [(-1.4, s*1.3, z), (1.4, s*1.3, z)], .09, 5, True)
        if not burnt:
            v.lathe('grey steel', [(0, -1.3), (.36, -1.25), (.38, 1.25), (0, 1.3)], (-.3, -.72, 4.05), X, 12,
                    twin='conservator')
            for x in (-1.2, .6):
                v.box('grey steel', (x, -.72, 3.6), (.1, .3, .5), twin='stock')
        for i in range(3):
            if burnt and i == 1:
                continue
            insulator(v, (-1.05+i*1.05, .35, 3.36), (-1.2+i*1.2, .75, 4.75), .15, 4)
            v.rod('zinc', [(-1.2+i*1.2, .75, 4.72), (-1.22+i*1.22, .8, 4.95)], .03, 4)
        for i in range(3):
            insulator(v, (1.0, -.5+i*.42, 3.36), (1.35, -.55+i*.46, 4.0), .09, 3)
        v.box('dark steel', (1.85, 0, 1.6), (.4, .9, 1.4), .03, 1, twin='stock')


def breaker(v, place, burnt=False):
    with v.moved(place):
        for x in (-1.6, 0, 1.6):
            lean = v.dice.uniform(-.5, .5) if burnt else 0
            v.box('old concrete', (x, 0, -.1), (.6, .6, .5), hide=[-Z], twin='stock')
            v.box('zinc', (x, 0, 1.2), (.28, .28, 2.1), twin='breaker post', hide=[Z, -Z])
            v.box('grey steel', (x, 0, 2.35), (.6, .5, .3), twin='stock')
            if burnt and x == 0:
                continue
            insulator(v, (x, 0, 2.5), (x+lean, 0, 4.2), .14, 5, 'grey porcelain')
            v.box('grey steel', (x+lean, 0, 4.3), (.25, .9, .22), twin='stock')


def gantry(v, y, z=7.4, half=10.4, finish='zinc'):
    """Portal of lattice masts with a lattice beam."""
    for s in (-1, 1):
        v.lattice(finish, lambda t: [Vector((s*half+a*(.55-.3*t), y+b*(.55-.3*t), .1+(z+.9)*t)) for a,
                                     b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [0, .24, .48, .74, 1.], .09, .05,
                  False, False)
        v.box('old concrete', (s*half, y, -.1), (1.7, 1.7, .5), .03, 1, hide=[-Z], twin='gantry foot')
    span = lambda t: [Vector((-half+2*half*t, y+b*.28, z+c*.28)) for b, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    v.lattice(finish, span, [i/6 for i in range(7)], .07, .045, False, False)


def power(v):
    v.model('Power')
    v.box('gravel', (0, 0, -.13), (25.4, 19.4, .4), hide=[-Z], density=.8)
    for x in (-5.2, 3.4):
        transformer(v, at(x, -3.6))
    v.box('concrete', (-.9, -3.6, 2.2), (.35, 5.4, 4.8), .04, 1, hide=[-Z])
    gantry(v, 1.8)
    gantry(v, 7.4)
    for x in (-7.2, 0, 7.2):
        breaker(v, at(x, 4.6))
    # Insulator strings, bars and wires: from the line down to the breakers and on to the transformers.
    for g in (-7.2, 0, 7.2):
        for x in (g-1.6, g, g+1.6):
            for y, s in ((1.8, 1), (7.4, -1)):
                insulator(v, (x, y+s*.1, 7.1), (x, y+s*.75, 6.55), .13, 2)
            v.rod('dark steel', [(x, 2.55, 6.55), (x, 4.6, 6.2), (x, 6.65, 6.55)], .02, 3)
            v.rod('dark steel', [(x, 4.6, 6.2), (x, 4.6, 4.4)], .02, 3)
    for x0 in (-5.2, 3.4):
        for i in range(3):
            x = x0-1.22+i*1.22
            v.rod('dark steel', [(x, -2.8, 4.95), (x, -.6, 5.2), (x, 1.05, 6.55)], .02, 3)
            insulator(v, (x, 1.7, 7.1), (x, 1.05, 6.55), .13, 2)
    # Control house, cable trench, lamps.
    v.panel('plaster', [[(-2.6, -.2), (2.6, -.2), (2.6, 3.2), (-2.6, 3.2)],
                        [(-1.9, .1), (-.8, .1), (-.8, 2.3), (-1.9, 2.3)],
                        [(.3, 1.2), (1.8, 1.2), (1.8, 2.2), (.3, 2.2)]], .2, wall_at((9.8, -2.8, 0), Y), back=False,
            outer=False)
    v.box('green steel', (11.15, -2.9, 1.2), (1.1, .08, 2.2), twin='stock')
    v.panel('glass', [(.3, 1.2), (1.8, 1.2), (1.8, 2.2), (.3, 2.2)], 0, wall_at((9.8, -2.9, 0), Y), back=False,
            rim=False)
    v.panel('plaster', [(-2.6, -.2), (2.6, -.2), (2.6, 3.2), (-2.6, 3.2)], .2, wall_at((9.8, -8.4, 0), -Y), back=False,
            rim=False)
    for s in (-1, 1):
        v.panel('plaster', [(-2.8, -.2), (2.8, -.2), (2.8, 3.2), (-2.8, 3.2)], .2, wall_at((9.8+s*2.6, -5.6, 0), X*s),
                back=False, rim=False)
    v.box('concrete', (9.8, -5.6, 3.3), (5.7, 6.1, .24), .03, 1)
    v.box('grey steel', (8.6, -6.6, 3.8), (1.4, 1.2, .8), .05, 1)
    v.box('concrete', (-.4, 1.0, .13), (20., .7, .10), twin='stock', hide=[-Z])
    v.box('grey steel', (-10.6, -6.4, 1.0), (1.2, 3.4, 1.9), .04, 1)
    fence(v)
    v.print('danger volts', (-5.2, -2.7, 2.2), -X, Z, (.75, .75), .3)
    v.spot('grease', (-5.2, -3.6, .3), 3., .9)
    power_ruin(v)


def fence(v, gone=lambda x, y: False):
    """Steel pales, 2.3 m high, with a gate at the front."""
    corners = [(-12.9, -9.9), (12.9, -9.9), (12.9, 9.9), (-12.9, 9.9)]
    for (x0, y0), (x1, y1) in zip(corners, corners[1:]+corners[:1]):
        long = hypot(x1-x0, y1-y0)
        posts, pales = round(long/3.2), round(long/.92)
        spot = lambda t: (x0+(x1-x0)*t, y0+(y1-y0)*t)
        for i in range(posts):
            a, b = spot(i/posts), spot((i+1)/posts)
            if gone(*a):
                continue
            v.beam('grey steel', (*a, -.3), (*a, 2.35), .10, ends=False)
            if not gone(*b):
                for z in (.45, 1.95):
                    v.rod('grey steel', [(*a, z), (*b, z)], .045, 3)
        for i in range(pales):
            p = spot((i+.5)/pales)
            if not gone(*p):
                v.rod('grey steel', [(*p, .08), (*p, 2.3)], .042, 3)


def power_ruin(v):
    v.model('PowerWreck')
    with v.wreck(SCORCH, None, .62):
        v.burn = dict(v.burn, gravel='gravel', porcelain='porcelain', **{'grey porcelain': 'grey porcelain'})
        v.box('gravel', (0, 0, -.13), (25.4, 19.4, .4), hide=[-Z], density=1.2)
        v.bend = crumple(.30, 1.7, 3, lambda p: (0, 0, -.25*max(0, p.z-2)))
        transformer(v, at(-5.2, -3.6, 0, .05), True)
        v.bend = crumple(.42, 1.5, 8, lambda p: (0, 0, -.2*max(0, p.z-1)))
        transformer(v, at(3.6, -4.0, .0, -.16)@Matrix.Rotation(radians(17), 4, 'X'), True)
        v.bend = None
        v.panel('concrete', [(-2.7, -.2), (2.7, -.2)]+ragged([(2.7, 4.4), (1.2, 4.0), (.2, 2.4), (-1.6, 2.0),
                                                              (-2.7, 1.2)], v.dice, .2, .7), .35,
                wall_at((-.7, -3.6, 0), X), rim='broken')
        # The first portal lies over the breakers, the second hangs on one mast.
        def drop(p):
            t = max(0, min(1, (p.x+10.6)/20))
            q = Vector((p.x, p.y+1.6*t*p.z/7, p.z*(1-.86*t**.8)+.15*t))
            return q+noise.noise_vector(p*.4)*.35*min(1, p.z/3)
        v.bend = drop
        gantry(v, 7.4)
        def flat(p):
            q = Vector((p.x, 1.8+(p.y-1.8)+p.z*.93, .25+p.z*.16+.2*abs(p.y-1.8)))
            return q+noise.noise_vector(p*.5+X*7)*.4*min(1, p.z/2) if p.z > .2 else p
        v.bend = flat
        gantry(v, 1.8)
        v.bend = None
        for x in (-7.2, 0, 7.2):
            breaker(v, at(x, 4.6, 0, v.dice.uniform(-.1, .1)), True)
        for _ in range(12):
            a = Vector((v.dice.uniform(-9, 9), v.dice.uniform(1, 8.5), .22))
            b = a+Vector((v.dice.uniform(-1, 1), v.dice.uniform(-1, 1), .1))
            insulator(v, a, a+(b-a).normalized()*.85, .13, 2)
        for _ in range(9):
            a = Vector((v.dice.uniform(-9, 9), v.dice.uniform(0, 6), .3))
            v.rod('rust', [a, a+Vector((v.dice.uniform(-2, 2), v.dice.uniform(-2, 2), .9)),
                           a+Vector((v.dice.uniform(-4, 4), v.dice.uniform(-4, 4), 0))], .025, 3)
        line = [(2.6, 3.2), (.6, 3.2), (-.6, 1.9), (-2.6, 1.4)]
        v.panel('plaster', [[(-2.6, -.2), (2.6, -.2)]+ragged(line, v.dice, .2, .7),
                            [(-1.9, .1), (-.8, .1), (-.8, 1.4), (-1.9, 1.4)]], .22, wall_at((9.8, -2.8, 0), Y),
                rim='broken', outer='top')
        v.panel('plaster', [(-2.6, -.2), (2.6, -.2)]+ragged([(2.6, 1.2), (0, 2.6), (-2.6, 3.2)], v.dice, .2, .7), .22,
                wall_at((9.8, -8.4, 0), -Y), rim='broken', outer='top')
        v.panel('plaster', [(-2.58, -.2), (2.58, -.2), (2.58, 3.2), (-2.58, 3.2)], .22, wall_at((7.2, -5.6, 0), -X),
                outer='top')
        v.panel('plaster', [(-2.58, -.2), (2.58, -.2)]+ragged([(2.58, 1.3), (.5, .8), (-2.58, 1.5)], v.dice, .2, .7),
                .22, wall_at((12.4, -5.6, 0), X), rim='broken', outer='top')
        v.panel('concrete', ragged([(-2.9, -3), (2.6, -3), (2.9, 1.2), (.4, 2.9), (-2.9, 2.9), (-2.9, -3)], v.dice, .15,
                                   1.)[:-1], .24, turned_about((7.2, -5.6, 3.3), radians(24), 'Y')@at(9.8, -5.6, 3.4),
                rim='broken')
        v.rubble('plaster', [(v.dice.gauss(11, 1.6), v.dice.gauss(-5, 2.4), .1) for _ in range(18)], (.3, 1.2), .5,
                 'broken')
        for x, y, r in ((-5.2, -3.4, 4.2), (3.4, -4, 4.4), (0, 4.6, 5.)):
            v.heap('ash', (x, y), r, r*.8, .25, 3, 18, .5, .08)
        fence(v, lambda x, y: x < -12 and -4 < y < 5 or y > 9 and -2 < x < 7)
        for x, y, a in ((-14.2, -1.6, 1.4), (-13.9, 2.6, 1.7), (2.6, 11.2, .1)):
            with v.moved(at(x, y, .12, a), Matrix.Rotation(radians(6), 4, 'X')):
                for i in range(7):
                    v.rod('grey steel', [(-1.2+i*.4, -1.1, .05), (-1.2+i*.4, 1.1, .05)], .04, 3)
                for y_ in (-.7, .7):
                    v.beam('grey steel', (-1.4, y_, 0), (1.4, y_, .05), .05)
    for p, r in (((-5.2, -3.6, 2), 4.5), ((3.6, -4, 2), 4.5), ((9.8, -2.8, 3), 3.4), ((-.7, -3.6, 2.5), 4)):
        v.spot('soot', p, r, 1.)

"""Fuel tank, supply dump, camp and revetment, and what is left of them."""
from math import cos, exp, hypot, pi, radians, sin, tau

from mathutils import Matrix, Vector, noise
from site_kit import X, Y, Z, at, crumple, ragged, wall_at
from site_shelters import SCORCH

R, HIGH = 9., 11.4


def on_tank(a, r=R, z=0.):
    return Vector((r*cos(a), r*sin(a), z))


def bund(v, gap=None):
    """Low wall round the tank, 25 m square, with its floor."""
    for k in range(4):
        with v.moved(at(0, 0, 0, k*pi/2)):
            if k == gap:
                for s, line in ((-1, [(-2.1, 1.2), (-1.7, .7), (-1.2, .3), (-.9, -.3)]),
                                (1, [(.9, -.3), (1.3, .5), (2.2, .8), (2.8, 1.2)])):
                    outline = [(-12.5, -.4), (-.9, -.4), *line[::-1],
                               (-12.5, 1.2)] if s < 0 else [(.9, -.4), (12.15, -.4), (12.15, 1.2), *line[::-1]]
                    v.panel('old concrete', outline, .35, wall_at((0, 12.5, 0), Y), rim='broken')
            else:
                v.box('old concrete', (.175, 12.325, .4), (24.65, .35, 1.6), hide=[-Z, Z], twin=f'bund {k % 2}')
            v.box('concrete', (.21, 12.325, 1.21), (24.54, .5, .10), twin='bund cap')
    v.box('slab', (0, 0, -.22), (24.4, 24.4, .5), hide=[-Z, X, -X, Y, -Y], density=.55)


def fuel_tank(v):
    v.model('FuelTank')
    bund(v)
    n = 48
    # Three equal thirds of the wall.
    for k in range(3):
        with v.moved(at(0, 0, 0, tau*k/3)):
            v.skin('tank plates', [[on_tank(tau/3*j/16, R, z) for j in range(17)] for z in (.2, HIGH/2, HIGH)],
                   twin='tank wall')
            v.skin('tank plates', [[on_tank(tau/3*j/16, r, z) for j in range(17)] for r,
                                   z in ((R+.09, HIGH-.05), (R+.09, HIGH+.08), (6., HIGH+.52), (3., HIGH+.86),
                                         (.01, HIGH+1.05))], twin='tank roof', density=.8)
    v.lathe('old concrete', [(R+.5, -.4), (R+.5, .2), (R, .22)], (0, 0, 0), Z, n, density=.6)
    for z in (4., 8., HIGH-.35): # Wind girders.
        v.lathe('tank plates', [(R, z), (R+.16, z), (R+.16, z+.10), (R, z+.10)], (0, 0, 0), Z, n, density=.5,
                twin='tank ring')
    # Stair that winds up a third of the wall.
    a0, a1, steps = radians(100), radians(218), 46
    for i in range(steps):
        a = a0+(a1-a0)*(i+.5)/steps
        v.box('zinc', (0, 0, 0), (.95, .34, .05), place=Matrix.Translation(on_tank(a, R+.62, .4+(HIGH-.4)*(i+1)/steps))@
              Matrix.Rotation(a, 4, 'Z'), twin='stock')
    line = [on_tank(a0+(a1-a0)*i/22, R+1.1, .3+(HIGH-.4)*i/22) for i in range(23)]
    for p, q in zip(line, line[1:]):
        v.beam('grey steel', p, q, .05, .26, ends=False)
    for up in (.55, 1.1):
        v.rod('yellow steel', [p+Z*up for p in line], .03, 3)
    for p in line[::2]:
        v.rod('yellow steel', [p, p+Z*1.1], .03, 3)
    v.box('zinc', on_tank(a1+.06, R+.55, HIGH+.02), (1.1, 1.6, .06), place=None, twin='stock')
    ring = [on_tank(tau*i/28, R-.12, HIGH+.1) for i in range(28)]
    v.rail('grey steel', ring, 1.05, .03, 2.1, closed=True)
    # Roof: vents, hatch, gauge; at the foot: manholes and pipes with valves over the wall to a manifold.
    v.lathe('white steel', [(.35, 0), (.35, .7), (.62, .75), (.62, .9), (0, 1.1)], (0, 0, HIGH+.95), Z, 12)
    for x, y in ((4.5, 3.), (-3.4, -5.)):
        v.lathe('grey steel', [(.45, -.2), (.45, .35), (.52, .35), (.52, .42), (0, .45)], (x, y, HIGH+.6), Z, 12,
                twin='hatch')
    for a in (radians(-60), radians(20)):
        with v.moved(Matrix.Translation(on_tank(a, R, 1.05))@Matrix.Rotation(a, 4, 'Z')):
            v.lathe('grey steel', [(.42, -.1), (.42, .28), (.56, .28), (.56, .36), (0, .38)], n=16, twin='manhole')
    for i, (x, r, f) in enumerate(((-2.2, .20, 'white steel'), (-.9, .20, 'white steel'), (.8, .13, 'red steel'))):
        y0 = (R*R-x*x)**.5
        v.rod(f, [(x, y0-.1, .75), (x, 11.6, .75), (x, 11.95, 1.55), (x, 12.75, 1.55), (x, 13.2, .55), (x, 14.6, .55)],
              r, 10, bend=.3, steps=2)
        v.lathe('grey steel', [(r, 0), (r+.12, 0), (r+.12, .16), (r, .16)], (x, 10.2, .75), Y, 12, twin=f'flange {r}')
        v.box('blue steel', (x, 10.9, .75), (r*2.6, .5, r*2.6), .05, 1, twin=f'valve {r}')
        v.rod('dark steel', [(x, 10.9, .9), (x, 10.9, 1.5)], .04, 5)
        v.lathe('red steel', [(.17, -.03), (.23, 0), (.17, .03)], (x, 10.9, 1.5), Z, 10, twin='hand wheel')
        v.lathe('grey steel', [(0, 0), (r+.1, 0), (r+.1, .14), (r, .14)], (x, 14.7, .55), -Y, 12, twin=f'end {r}')
    v.box('old concrete', (-.7, 14.2, .05), (4.6, .5, .5), hide=[-Z], twin='stock')
    v.box('green steel', (3.9, 13.7, .7), (1.7, .9, 1.4), .05, 1)
    v.box('dark steel', (3.9, 14.18, .85), (1.3, .06, .8), twin='stock')
    for x in (10.6, 9.2): # Steps over the wall.
        for i in range(4):
            for s in (-1, 1):
                v.box('zinc', (x-9.9+9.3, 12.32+s*(.38+.27*(3-i)), .32*(i+1)), (.8, .27, .05), twin='stock')
        break
    v.print('fuel', on_tank(radians(62), R, 7.4), Vector((-sin(radians(62)), cos(radians(62)), 0)), Z, (4.6, 2.3), 1.,
            strength=.9)
    v.print('flammable', on_tank(radians(8), R, 2.6), Vector((-sin(radians(8)), cos(radians(8)), 0)), Z, (1.1, 1.1), .5)
    v.spot('grease', (-1, 10.6, .05), 2.6, .8)
    fuel_ruin(v)


def fuel_ruin(v):
    v.model('FuelTankWreck')
    seed = Vector((2.2, 5.1, 8.3))
    def wall(a, t):
        """The upper courses softened in the fire and folded inwards."""
        top = 8.6+2.4*noise.noise(Vector((cos(a), sin(a), 0))*1.4+seed)-3.4*exp(-((a-1.2)/.6)**2)
        z = .2+(top-.2)*t
        fold = max(0, t-.42)/.58
        r = R-fold**1.5*(2.3+1.5*sin(a*7+1)+1.3*noise.noise(Vector((a*1.9, t*2, 7))))+.35*sin(a*13)*fold
        return Vector((r*cos(a), r*sin(a), z-.6*fold**2*(1+sin(a*7))))
    with v.wreck(SCORCH, None, .7):
        bund(v, 0)
        n, m = 60, 8
        gone = lambda i, j: abs((j+.5)*tau/n-1.2) < .30-.03*i and i < 5
        v.skin('tank plates', [[wall(tau*j/n, i/m) for j in range(n)] for i in range(m+1)], .12, 'tank plates', 'burnt',
               lambda i, j: not gone(i, j), True, split=(1, 3))
        v.lathe('old concrete', [(R+.5, -.4), (R+.5, .2), (R-.3, .22)], (0, 0, 0), Z, 40, density=.6)
        # The roof lies inside like a cloth over what was there.
        def roof(r, a):
            return 1.1+2.6*(r/8.4)**2+1.1*noise.noise(Vector((r*cos(a), r*sin(a), 3))*.33)+.6*sin(a*5+r)*r/8
        rows = [[(r*cos(tau*j/36), r*sin(tau*j/36), roof(r, tau*j/36)) for j in range(36)]
                for r in (8.3, 7., 5.4, 3.7, 2., .02)]
        v.skin('tank plates', rows, .05, 'burnt', 'burnt', loop=True, top=True, keep=lambda i,
               j: not (i < 3 and j in (4, 5, 6, 7, 20, 21) and i != 1), density=.8)
        v.heap('ash', (0, 0), 8.5, 8.5, .8, 3, 24, .4, .02)
        for i in range(5):
            a = radians(100+i*13)
            line = [on_tank(a+radians(13)*t/2, R+.6+.4*t*(i == 4), .4+2.3*(i+t/2)-.8*t*(i == 4)) for t in range(3)]
            for p, q in zip(line, line[1:]):
                v.beam('grey steel', p, q, .9, .07)
                v.rod('yellow steel', [p+Z+X*.3*v.dice.uniform(-1, 1), q+Z], .03, 3)
        for x, r in ((-2.2, .20), (-.9, .20), (.8, .13)):
            v.rod('white steel', [(x, 8.9, .75), (x+.2, 10.4, .55),
                                  (x+v.dice.uniform(-.8, .8), 11.7, v.dice.uniform(.2, .9))], r, 8, True, bend=.3)
            v.rod('white steel', [(x, 12.7, 1.2), (x, 13.2, .55), (x, 14.6, .55)], r, 8, True, bend=.3)
        v.box('old concrete', (-.7, 14.2, .05), (4.6, .5, .5), hide=[-Z], twin='stock')
        for _ in range(9):
            a, r = v.dice.uniform(0, tau), v.dice.uniform(9.8, 14.5)
            v.box('tank plates', (0, 0, 0), (v.dice.uniform(.8, 2.6), v.dice.uniform(.8, 1.8), .05), twin='stock',
                  place=at(r*cos(a), r*sin(a), .35, v.dice.uniform(0, 3))@
                  Matrix.Rotation(v.dice.uniform(-.5, .5), 4, 'X'))
        v.rubble('concrete', [(v.dice.gauss(0, 1.3), v.dice.uniform(12, 15.4), .1) for _ in range(18)], (.2, .9), .6,
                 'broken')
        for x, y, r in ((-9.6, 8.5, 3), (9.4, -9, 3.2), (8.8, 9.4, 2.6)):
            v.heap('ash', (x, y), r, r*.8, .3, 2, 14, .4, .01)
    for a in range(0, 360, 40):
        v.spot('soot', on_tank(radians(a), R, 6.5), 4.6, .85)


# -- supply dump ------------------------------------------------------------------------------

def container(v, finish, place, open_=False, k=0):
    """Six metres of corrugated box with corner posts and two doors."""
    long, wide, high = 6.06, 2.44, 2.59
    with v.moved(place):
        for s in (-1, 1):
            v.box(finish, (0, s*(wide/2-.05), high/2), (long-.2, .06, high-.28), twin=f'side {k % 2}',
                  hide=[Z, -Z, X, -X])
        v.box(finish, (0, 0, high-.05), (long-.1, wide-.06, .06), twin='container top', hide=[-Z])
        v.box(finish, (-long/2+.06, 0, high/2), (.06, wide-.2, high-.28), twin='container end', hide=[Z, -Z, Y, -Y])
        for s in (-1, 1):
            for x in (-1, 1):
                v.box('dark steel' if finish == 'box grey' else finish, (x*(long/2-.08), s*(wide/2-.08), high/2),
                      (.16, .16, high), twin='post')
            for z in (.08, high-.08):
                v.box(finish, (0, s*(wide/2-.05), z), (long-.3, .10, .16), twin='rail long', hide=[X, -X])
        for z in (.08, high-.08):
            for x in (-1, 1):
                v.box(finish, (x*(long/2-.05), 0, z), (.10, wide-.3, .16), twin='rail short', hide=[Y, -Y])
        for s in (-1, 1):
            turn = at(long/2-.05, s*(wide/2-.1), 0, s*(radians(100) if open_ else 0))
            with v.moved(turn):
                v.box(finish, (0, -s*.55, high/2), (.06, 1.08, high-.3), twin='container door')
                for y in (.3, .8):
                    v.rod('zinc', [(.06, -s*y, .2), (.06, -s*y, high-.2)], .025, 4)
        if open_:
            v.box('void', (0, 0, high/2), (long-.3, wide-.2, high-.3), twin='stock')


def drums(v, x, y, nx, ny, finish='drum green', gap=.66, lost=0.):
    for i in range(nx):
        for j in range(ny):
            if v.dice.random() < lost:
                continue
            p = (x+i*gap+v.dice.uniform(-.03, .03), y+j*gap+v.dice.uniform(-.03, .03), .12)
            v.lathe(finish, [(.295, 0), (.295, .88), (.27, .86), (0, .86)], p, Z, 8, twin=f'drum {(i+j) % 2}',
                    turn=v.dice.uniform(0, 6))


def crates(v, x, y, nx, ny, nz, size=(1.2, .8, .6), finish='green wood', step=.06):
    for i in range(nx):
        for j in range(ny):
            for k in range(nz-(v.dice.random() < .35)):
                v.box(finish, (0, 0, 0), size, twin=f'crate {size} {(i+j+k) % 2}', hide=[-Z],
                      place=at(x+i*(size[0]+step), y+j*(size[1]+step), .13+size[2]*(k+.5)+.02*k,
                               v.dice.uniform(-.03, .03)))
            v.box('wood', (x+i*(size[0]+step), y+j*(size[1]+step), .07), (size[0]*.98, size[1]*.98, .13), twin='pallet',
                  hide=[-Z])


def netting(v, corners, poles, high, nx=12, ny=9, seed=0, finish='net', keep=None, sag=.55):
    """Net hung over poles and pinned to the ground round its edge."""
    (x0, y0), (x1, y1) = corners
    def z(x, y, u, w):
        rim = min(u, 1-u, w, 1-w)
        tent = max(high*(1-(hypot(x-px, y-py)/5.2)**.8*sag) for px, py in poles)
        return .06+(tent-.06)*min(1, rim/.17)**.7+.20*noise.noise(Vector((x*.7, y*.7, seed)))*(rim > 0)
    rows = []
    for i in range(ny+1):
        row = []
        for j in range(nx+1):
            u, w = j/nx, i/ny
            x, y = x0+(x1-x0)*u, y0+(y1-y0)*w
            pull = .5*sin(u*pi*4)*(w in (0, 1)), .5*sin(w*pi*3)*(u in (0, 1))
            row.append((x+pull[1], y+pull[0], z(x, y, u, w)))
        rows.append(row)
    v.skin(finish, rows, .07, finish, finish, keep, density=1.1)
    for x, y in poles:
        v.rod('wood', [(x, y, 0), (x, y, high+.12)], .05, 5, True)


def bags(v, line, high=1.2, wide=.75, finish='sandbag'):
    """A wall of sandbags along a line, its top uneven."""
    for k, (a, b) in enumerate(zip(line, line[1:])):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        way, long = (b-a).normalized(), (b-a).length
        turn = Matrix.Translation(a)@Matrix((way, Z.cross(way), Z)).transposed().to_4x4()
        n = max(2, round(long/.75))
        profile = [(wide*.62, -.3), (wide*.60, high*.35), (wide*.48, high*.72), (wide*.34, high), (-wide*.34, high),
                   (-wide*.48, high*.72), (-wide*.60, high*.35), (-wide*.62, -.3)]
        rows = []
        for i in range(n+1):
            x = long*i/n
            top = 1+.12*noise.noise(Vector((x*1.3+k*7, a.x*.3, a.y*.3)))
            rows.append([(x, y*(1+.10*noise.noise(Vector((x*2, z, y+k)))), z*top if z > 0 else z) for y, z in profile])
        v.skin(finish, rows, place=turn, density=.75)
        for e, x in ((0, 0), (1, long)):
            ring = [(y, z) for y, z in profile]
            v.panel(finish, ring, 0, turn@wall_at((x, 0, 0), X if e else -X)@Matrix.Scale(1 if e else -1, 4, X),
                    back=False, rim=False, twin='stock')


def depot(v):
    v.model('Depot')
    container(v, 'box green', at(-13.2, 9.2, .02, radians(90)), k=0)
    container(v, 'box brown', at(-10.4, 9.4, .02, radians(91)), k=1)
    container(v, 'box grey', at(-7.5, 9.0, .02, radians(88)), True, k=0)
    container(v, 'box green', at(-11.9, 9.3, 2.62, radians(90)), k=1)
    for x in (6.2, 9.4):
        crates(v, x, 4.4, 2, 5, 3)
    crates(v, 1.4, 4.2, 2, 4, 2, (1.5, 1.1, .8), 'wood')
    crates(v, 12.9, 4.9, 2, 4, 2)
    netting(v, ((-.8, 1.6), (16.2, 11.8)), [(3.4, 4.2), (3.4, 9.3), (8.6, 6.7), (13.2, 4.2), (13.2, 9.3)], 3.5, 13, 9,
            1)
    drums(v, -13.6, -9.2, 9, 4)
    drums(v, -13.6, -5.6, 8, 3, 'drum blue')
    netting(v, ((-15.8, -11.4), (-5.6, -1.6)), [(-13.2, -8.8), (-8.2, -8.8), (-10.8, -4.0)], 2.9, 10, 9, 4)
    crates(v, 1.2, -9.4, 5, 2, 2, (1.5, 1.1, .8), 'wood')
    crates(v, 1.2, -5.6, 4, 2, 3)
    for x, y in ((10.6, -8.6), (13.0, -8.4), (10.8, -5.9), (13.2, -5.7)): # Loads under tarpaulin.
        v.box('canvas green', (x, y, .85), (1.9, 1.9, 1.5), .22, 2, cuts=(2, 2, 2), warp=lambda p,
              k=x+y: p+noise.noise_vector(p*1.4+X*k)*.16, hide=[-Z])
        v.box('wood', (x, y, .07), (2.0, 2.0, .13), twin='stock', hide=[-Z])
    bags(v, [(-16.2, -12.3), (-3., -12.4), (8., -12.3), (16.3, -12.4), (16.4, -2.)], 1.35)
    bags(v, [(-16.3, -11.6), (-16.4, -.5)], 1.35)
    for x in (-3.2, 16.4):
        v.box('grey steel', (x, 12.3, 1.6), (.12, .12, 3.4), twin='stock')
        v.box('dark steel', (x, 12.42, 3.2), (.5, .3, .3), .04, 1, twin='stock')
    v.rod('red steel', [(-3.9, -1.2, .1), (-3.9, -1.2, .7)], .10, 9, True)
    depot_ruin(v)


def depot_ruin(v):
    v.model('DepotWreck')
    with v.wreck(SCORCH, None, .62):
        with v.moved(at(-13.2, 9.2, .02, radians(90))):
            pass
        for finish, x, z, a, s in (('box green', -13.3, .0, 87, 1), ('box brown', -10.2, .0, 94, 2)):
            v.bend = crumple(.42, 1.6, s, lambda p: (0, 0, -.55*exp(-((p.y-9.3)/1.3)**2)*max(0, p.z)/2.6))
            container(v, finish, at(x, 9.3, z, radians(a)), s == 1, s)
        v.bend = crumple(.35, 1.4, 6)
        container(v, 'box grey', at(-5.4, 8.6, 1.25, radians(62))@Matrix.Rotation(radians(90), 4, 'X'), True)
        v.bend = crumple(.12, .5, 3)
        drums(v, -13.6, -9.2, 7, 4, lost=.45)
        for _ in range(15):
            p = Vector((v.dice.uniform(-15, -4), v.dice.uniform(-11, -1.5), .28))
            v.lathe('green steel', [(0, 0), (.29, .02), (.31, .4), (.28, .88), (.2, .86), (0, .7)], p,
                    Vector((v.dice.uniform(-1, 1), v.dice.uniform(-1, 1), .1)), 8, twin='burst drum')
        v.bend = None
        for x, y, r, h in ((8., 7., 6., .75), (-10., -6., 5.4, .5), (3.6, -7.6, 4., .6), (12., -7., 3., .5),
                           (-9., 9., 5., .25)):
            v.heap('ash', (x, y), r, r*.8, h, 3, 18, .5, .02)
        v.bend = crumple(.16, .8, 9)
        for _ in range(44):
            x, y = (v.dice.uniform(3, 14),
                    v.dice.uniform(3.4, 11)) if v.dice.random() < .6 else (v.dice.uniform(0, 14),
                                                                           v.dice.uniform(-10.5, -4.4))
            size = [v.dice.uniform(.5, 1.3), v.dice.uniform(.4, .9), v.dice.uniform(.3, .6)]
            v.box('green wood', (0, 0, 0), size, twin='stock',
                  place=at(x, y, v.dice.uniform(.25, .85), v.dice.uniform(0, 3))@
                  Matrix.Rotation(v.dice.uniform(-.7, .7), 4, 'X'))
        v.bend = None
        for _ in range(34):
            x, y, a, l = v.dice.uniform(-1, 15), v.dice.uniform(1.5, 11), v.dice.uniform(0, 6.3), v.dice.uniform(1, 2.4)
            v.beam('wood', (x, y, .3), (x+l*cos(a), y+l*sin(a), v.dice.uniform(.2, 1.6)), .12, .05)
        # Shreds of the net on the poles that stand.
        netting(v, ((-.8, 1.6), (16.2, 11.8)), [(3.4, 4.2), (13.2, 9.3)], 2.9, 13, 9, 1, 'burnt net', lambda i,
                j: noise.noise(Vector((i*.45, j*.45, 3.3))) > .08, .8)
        for x, y, a in ((3.4, 9.3, .4), (8.6, 6.7, -.5)):
            v.rod('wood', [(x, y, 0), (x+a, y+a*.6, 2.4)], .05, 5, True)
        bags(v, [(-16.2, -12.3), (-3., -12.4), (1.2, -12.2)], 1.3)
        bags(v, [(9.6, -12.4), (16.3, -12.4), (16.4, -2.)], 1.0)
        bags(v, [(-16.3, -11.6), (-16.4, -4.5)], .8)
        v.heap('sandbag', (5.4, -12.2), 3.8, 1.3, .55, 3, 16, .5)
    for p, r in (((8, 7, .5), 7), ((-10, -6, .5), 6), ((3.6, -7.6, .5), 5), ((-11, 9, 1.4), 4.5)):
        v.spot('soot', p, r, .7)


# -- camp -------------------------------------------------------------------------------------

LONG, HALF = 15.5, 2.65


def tent_line(t, sag=0.):
    """Cross section: walls, eaves, ridge."""
    line = [(-HALF, -.05), (-HALF+.06, .8), (-HALF+.12, 1.55), (-HALF-.12, 1.62), (-1.3, 2.42-sag), (0, 3.05),
            (1.3, 2.42-sag), (HALF+.12, 1.62), (HALF-.12, 1.55), (HALF-.06, .8), (HALF, -.05)]
    return [(x, z) for x, z in line]


def tent(v, k):
    """Long axis along y, the entrance at +y."""
    n = 10
    rows = []
    for i in range(n+1):
        y = -LONG/2+LONG*i/n
        between = .16*(i % 2)
        rows.append([(x*(1-.03*(i % 2)*(z < 1.6)), y, z-between*(.35+(z > 1.6)*.65)*(z > .5)*(abs(x) < 2.7)) for x,
                     z in tent_line(i/n)])
    v.skin('canvas', rows, twin=f'tent {k}')
    end = [(x, z) for x, z in tent_line(0)]
    for s in (1, -1):
        door = [(-.75, -.05), (-.75, 2.05), (.75, 2.05), (.75, -.05)]
        outline = [p for p in end if p not in (end[0], end[-1])]
        shape = [end[0], *outline, end[-1]]
        if s > 0:
            shape = shape+door[::-1]
        v.panel('canvas', shape, 0, wall_at((0, s*LONG/2, 0), Y*s), back=False, rim=False, twin=f'tent end {s}')
    v.box('inner canvas', (0, LONG/2-.12, 1.), (2.3, .05, 2.3), twin='stock')
    v.box('canvas', (-1.15, LONG/2+.10, 1.0), (.75, .16, 1.9), .06, 1, twin='flap')
    for x in (-.55, .55):
        v.box('glass', (x*2.9, LONG/2+.03, 1.25), (.6, .03, .4), twin='stock')
    for s in (-1, 1): # Guy ropes and windows with rolled covers.
        for i in range(6):
            y = -LONG/2+LONG*i/5
            v.rod('wood', [(s*(HALF+.1), y, 1.62), (s*(HALF+1.0), y+.1, 0)], .022, 3)
        for i in range(4):
            y = -LONG/2+LONG*(i+.5)/4
            v.box('inner canvas', (s*(HALF-.075), y, 1.12), (.05, 1.0, .5), twin='stock')
            v.rod('canvas', [(s*(HALF-.02), y-.55, 1.42), (s*(HALF-.02), y+.55, 1.42)], .06, 5, True)
    v.rod('grey steel', [(-1.2, -4.6, 2.3), (-1.2, -4.6, 3.7)], .08, 6)
    v.lathe('grey steel', [(.08, 0), (.2, 0), (0, .16)], (-1.2, -4.6, 3.66), Z, 8, twin='stock')
    v.box('tan steel', (1.6, -LONG/2-.9, .55), (1.2, 1.0, 1.0), .05, 1, twin='heater')
    v.rod('canvas', [(1.6, -LONG/2-.4, .6), (1.6, -LONG/2+.05, .6)], .24, 8)


def generator(v, place):
    with v.moved(place):
        v.box('tan steel', (0, 0, 1.15), (3.1, 1.5, 1.35), .06, 1)
        for s in (-1, 1):
            for x in (-.9, .4):
                v.box('dark steel', (x, s*.76, 1.15), (1.0, .05, .8), twin='stock')
            v.lathe('rubber', [(.12, -.10), (.36, -.10), (.38, 0), (.36, .10), (.12, .10)], (0, s*.85, .38), Y, 14,
                    twin='trailer tyre')
            v.lathe('tan steel', [(.24, 0), (.10, .02), (0, .02)], (0, s*.92 if s > 0 else -.92, .38), Y*s, 10,
                    twin='stock')
        v.beam('dark steel', (-1.5, 0, .45), (-2.7, 0, .45), .10)
        v.box('dark steel', (0, 0, .42), (3.0, 1.2, .12), twin='stock')
        v.rod('rust', [(1.1, .3, 1.8), (1.1, .3, 2.3), (1.35, .3, 2.5)], .06, 6)


def tents(v):
    v.model('Tents')
    for i in range(6):
        with v.moved(at(-16.6+i*6.65, -5.2, 0, radians(.8*(-1)**i))):
            tent(v, i % 2)
    generator(v, at(-15., 8.4, 0, radians(4)))
    bags(v, [(-17.6, 6.2), (-17.6, 11.2), (-11.8, 11.3), (-11.8, 8.6)], 1.3)
    # Water bladder in its frame, stores, a table under a net, posts with lamps.
    v.box('canvas green', (-6.5, 9.2, .5), (4.4, 3.2, 1.0), .42, 3, cuts=(4, 3, 1),
          warp=lambda p: p+Z*.10*cos(p.x*.9)*cos(p.y*1.2)*(p.z > 0), hide=[-Z])
    bags(v, [(-9.2, 7.1), (-3.8, 7.1), (-3.8, 11.3), (-9.2, 11.3), (-9.2, 7.6)], .5, .5)
    crates(v, .3, 8.4, 3, 2, 2, (1.2, .8, .6))
    crates(v, .4, 11.2, 2, 1, 2, (1.5, 1.1, .8), 'wood')
    drums(v, 5.6, 8., 3, 2)
    netting(v, ((9.0, 5.4), (18.8, 13.6)), [(11.4, 7.6), (16.4, 7.6), (13.9, 11.4)], 3.1, 10, 8, 7)
    v.box('wood', (13.9, 9.2, .74), (3.4, .9, .08), twin='stock')
    for x in (12.5, 15.3):
        v.box('wood', (x, 9.2, .35), (.1, .8, .7), twin='stock')
    for x in (-19., -.0, 19.):
        v.rod('wood', [(x, 4.4, -.2), (x, 4.4, 5.6)], .08, 5, True)
        v.box('dark steel', (x, 4.6, 5.4), (.5, .3, .25), .04, 1, twin='stock')
    for a, b in ((-19., 0), (0, 19.)):
        v.rod('dark steel', [(a+(b-a)*i/6, 4.4, 5.3-.9*(1-(i/3-1)**2)) for i in range(7)], .02, 3)
    v.box('slab', (0, 4.6, -.1), (38., 1.5, .24), hide=[-Z], density=.5) # Duckboard along the tents.
    tents_ruin(v)


def tents_ruin(v):
    v.model('TentsWreck')
    with v.wreck(SCORCH, None, .55):
        v.burn = dict(v.burn, canvas='burnt canvas', **{'canvas green': 'burnt canvas', 'inner canvas': 'burnt canvas'})
        for i in range(6):
            with v.moved(at(-16.6+i*6.65, -5.2, 0, radians(1.2*(-1)**i))):
                v.heap('ash', (0, 0), HALF+.9, LONG/2+.6, .28, 2, 20, .5, .01)
                low = (.95, .55, .9, .35, .8, .6)[i]
                v.bend = crumple(.35, 2.2, i, lambda p, low=low: (0, 0, -max(0, p.z-.2)*(1-low)*(1-.5*sin(p.y*.5)**2)))
                for k in range(6): # Tube frames, bent by the heat.
                    y = -LONG/2+LONG*k/5
                    v.rod('zinc', [(x*.97, y+v.dice.uniform(-.3, .3), z-.05) for x,
                                   z in ((-HALF, 0), (-HALF, 1.55), (0, 3.), (HALF, 1.55), (HALF, 0))], .05, 4)
                for x, z in ((-HALF, 1.55), (0, 3.), (HALF, 1.55)):
                    v.rod('zinc', [(x*.97, -LONG/2+LONG*k/5, z-.05) for k in range(6)], .04, 3)
                rows = [[(x, -LONG/2+LONG*r/10, z-.1-.3*(r % 2)*(z > 1)) for x,
                         z in tent_line(0, .5)] for r in range(11)]
                keep = lambda r, c, i=i: noise.noise(Vector((r*.42, c*.42, i*3.7))) > (.02 if i in (0, 2, 4) else .16)
                v.skin('canvas', rows, .05, 'canvas', 'canvas', keep, density=.8)
                v.bend = None
                for _ in range(3): # Cots.
                    x, y = v.dice.uniform(-1.6, 1.6), v.dice.uniform(-6.5, 6.5)
                    v.box('dark steel', (x, y, .45), (.7, 1.9, .06), twin='stock', place=turned_cot(v, x, y))
        v.bend = crumple(.22, 1., 5)
        generator(v, at(-15., 8.4, .02, radians(12))@Matrix.Rotation(radians(9), 4, 'X'))
        v.bend = None
        bags(v, [(-17.6, 6.2), (-17.6, 9.), (-17., 11.2), (-14., 11.4)], .9)
        v.heap('sandbag', (-12., 10.2), 1.8, 1.6, .5, 3, 14, .5)
        v.box('canvas green', (-6.5, 9.2, .18), (5.0, 3.8, .3), .10, 2, cuts=(5, 4, 1),
              warp=lambda p: p+Z*.22*noise.noise(p*1.3), hide=[-Z])
        bags(v, [(-9.2, 7.1), (-3.8, 7.1), (-3.8, 11.3)], .4, .5)
        for x, y, r in ((1.6, 9, 3), (6.4, 8.4, 2), (14, 9.4, 4.2)):
            v.heap('ash', (x, y), r, r*.8, .45, 3, 16, .5, .02)
        for _ in range(24):
            x, y, a = v.dice.uniform(-1, 17), v.dice.uniform(6.5, 12.5), v.dice.uniform(0, 6)
            v.box('green wood', (0, 0, 0), (v.dice.uniform(.4, 1.3), v.dice.uniform(.1, .8), v.dice.uniform(.06, .5)),
                  twin='stock', place=at(x, y, .4, a)@Matrix.Rotation(v.dice.uniform(-.5, .5), 4, 'X'))
        v.rod('wood', [(-19., 4.4, -.2), (-18.4, 4.2, 3.1)], .08, 5, True)
        v.rod('wood', [(1, 5.4, .12), (6.4, 6.3, .3)], .08, 5, True)
        v.box('slab', (0, 4.6, -.1), (38., 1.5, .24), hide=[-Z], twin='stock')
    for i in range(6):
        v.spot('soot', (-16.6+i*6.65, -5.2, .3), 5.5, .35)


def turned_cot(v, x, y):
    place = Matrix.Translation((x, y, .4))@Matrix.Rotation(v.dice.uniform(-.4, .4), 4, 'Y')
    return place@Matrix.Rotation(v.dice.uniform(0, 3), 4, 'Z')@Matrix.Translation((-x, -y, -.4))


# -- revetment --------------------------------------------------------------------------------

BASKET = 1.36


def basket(v, place, k, rim=False, hide=()):
    """One filled basket: its sides bulge between the wires."""
    def bulge(p):
        t = .10*(1-(2*p.z/BASKET)**2)
        out = Vector((p.x, p.y, 0))
        flat = max(abs(p.x), abs(p.y))/(BASKET/2)
        if not out.length:
            return p+Z*.10*(p.z > 0)
        side = out.normalized()*t*(flat > .9)*(min(abs(p.x), abs(p.y)) < .3)
        return p+side+Z*.07*noise.noise(p*1.7+X*k)*(p.z > 0)
    v.box('gabion', (0, 0, 0), (BASKET, BASKET, BASKET*.98), cuts=(2, 2, 2), warp=bulge, place=place,
          twin=f'basket {k % 4} {len(hide)} {[tuple(h) for h in hide]}', hide=[-Z, *hide])
    if rim:
        v.box('soil', (0, 0, 0), (BASKET*.93, BASKET*.93, .22), cuts=(2, 2, 1),
              warp=lambda p: p+Z*.12*noise.noise(p*2+X*k)*(p.z > 0)-Vector((p.x, p.y, 0))*.12*(p.z > 0),
              place=place@Matrix.Translation((0, 0, BASKET*.49)), hide=[-Z], twin=f'fill {k % 3}')


def course(v, keep=None, shake=0.):
    """Two rows below, one above, round three sides."""
    b = BASKET
    nx, ny = 16, 14
    x0, y0 = -nx/2*b+b/2, -9.6+b/2
    k = 0
    def put(x, y, z, top, hide):
        nonlocal k
        k += 1
        if not keep or keep(x, y, z):
            place = at(x+v.dice.uniform(-.02, .02), y+v.dice.uniform(-.02, .02), z,
                       v.dice.uniform(-.02, .02)+v.dice.uniform(-shake, shake))
            basket(v, place, k, top, () if keep else hide)
    for i in range(nx):
        x = x0+i*b
        for row in (0, 1):
            hide = [Y if row == 0 else -Y]
            if i and i < nx-1:
                hide += [X, -X]
            put(x, y0+row*b, b*.44, False, hide)
        put(x, y0+b*.5, b*1.42, True, [X, -X] if 0 < i < nx-1 else [])
    for s in (-1, 1):
        for j in range(2, ny):
            y = y0+j*b
            ends = [Y, -Y] if j < ny-1 else [-Y]
            for row in (0, 1):
                put(s*(-x0-row*b), y, b*.44, False, ends+[X*-s if row == 0 else X*s])
            put(s*(-x0-.5*b), y, b*1.42, True, ends if j > 2 else [Y])


def revetment(v):
    v.model('Revetment')
    course(v)
    b = BASKET # A dark core, so that nobody sees through the wall between two baskets.
    for x, y, wide, long in ((0, -9.6+b, 16*b, 2*b), (7*b, .4*b, 2*b, 14.4*b-1.2), (-7*b, .4*b, 2*b, 14.4*b-1.2)):
        low = .03*(x > 0)+.06*(x < 0)
        v.box('burnt soil', (x, y, b*.44-low), (wide-.4, long-.4, b*.7), hide=[-Z], twin='stock')
        a, c = (max(.3, t-b-.4) if t < 3*b else t-.9 for t in (wide, long))
        v.box('burnt soil', (x, y, b*1.42-low), (a, c, b*.7), hide=[-Z], twin='stock')
    # Earth blown against the foot, inside and out.
    v.heap('soil', (0, -10.2), 10.6, 1.5, .35, 2, 26, .5, .05)
    for s in (-1, 1):
        v.heap('soil', (s*11., -.4), .9, 8.8, .30, 2, 22, .5, .05)
        v.box('yellow steel', (s*9.55, 9.75, .55), (.12, .12, 1.4), twin='stock')
        v.box('red steel', (s*9.55, 9.75, 1.2), (.16, .16, .25), twin='stock')
    revetment_ruin(v)


def revetment_ruin(v):
    v.model('RevetmentWreck')
    b, hit = BASKET, Vector((-9.4, -1.))
    away = lambda x, y: hypot(x-hit.x, y-hit.y)
    with v.wreck(SCORCH, None, .7):
        v.burn = dict(v.burn, soil='soil')
        near = {}
        def keep(x, y, z):
            if away(x, y) > (3.6 if z < b else 5.) and not (x > 5 and y < -7.6 and z > b):
                return True
            near[x, y, z] = 1
            return False
        for part in ('gabion',):
            v.burn[part] = 'gabion'
            course(v, keep, .05)
            v.burn[part] = 'burnt gabion'
        # The breach: earth run out to both sides, burst baskets on it.
        v.heap('soil', hit, 5.8, 4.4, 1.25, 5, 24, .5, .05)
        v.heap('burnt soil', hit+Vector((1.8, .4)), 2.6, 2.4, 1.05, 3, 16, .5, .02)
        v.heap('soil', (8., -7.9), 3.2, 3., 1.1, 3, 16, .5, .02)
        v.bend = crumple(.35, .9, 4)
        for _ in range(8):
            a, r = v.dice.uniform(0, tau), v.dice.uniform(2.2, 5.2)
            basket(v, at(hit.x+r*cos(a)*1.1, hit.y+r*sin(a)*.8, .5, v.dice.uniform(0, 3))@
                   Matrix.Rotation(v.dice.uniform(-.9, .9), 4, 'X')@Matrix.Diagonal((1, 1, v.dice.uniform(.5, .8), 1)),
                   v.dice.randrange(4))
        for _ in range(9): # Torn wire and cloth.
            a, r = v.dice.uniform(0, tau), v.dice.uniform(1.5, 5.4)
            v.box('gabion', (0, 0, 0), (1.3, 1.3, .06), cuts=(2, 2, 1), twin='stock',
                  place=at(hit.x+r*cos(a), hit.y+r*sin(a), v.dice.uniform(.7, 1.3), a)@
                  Matrix.Rotation(v.dice.uniform(-1.3, 1.3), 4, 'X'))
        v.bend = None
        v.heap('ash', (1.5, 0), 5.5, 6.5, .22, 3, 20, .4, .01)
        v.rubble('concrete', [(hit.x+v.dice.gauss(0, 3), hit.y+v.dice.gauss(0, 3), .4) for _ in range(12)], (.2, .7),
                 .7, 'broken')
        v.heap('soil', (0, -10.2), 10.6, 1.5, .35, 2, 26, .5, .05)
        v.heap('soil', (11., -.4), .9, 8.8, .30, 2, 22, .5, .05)
    v.spot('soot', (-8.6, -1, 1), 6., 1.)
    v.spot('soot', (1.5, 0, .2), 6.5, .5)

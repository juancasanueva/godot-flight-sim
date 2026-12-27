"""Craters for runways and fields, a heap of rubble, and the signs and stencils of all the sites."""
from math import cos, hypot, pi, radians, sin, tau

from mathutils import Matrix, Vector, noise
from site_kit import X, Y, Z, at
from vehicles_art import stencil, text


def bowl(v, finish, size, high, inner, seed, n=56):
    """The ground of the game has no hole, so the bowl lies inside a ring of soil. Its rim runs out 3 cm above the
    ground, with a short slope below."""
    rows = []
    for t in (1.02, 1., .86, .74, .63, .53, .45, .38, .30, .21, .11, .001):
        row = []
        for j in range(n):
            a = tau*j/n
            way = Vector((cos(a), sin(a), 0))
            ragged = 1+.09*noise.noise(way*2.1+Vector((seed, 0,
                                                       0)))+.07*noise.noise(way*6.5+Vector((0, seed, 0)))*(t > .5)
            r = size*t*(ragged if t > .3 else 1)*.93
            if t > 1:
                z = -.05
            elif t >= 1:
                z = .03
            else:
                ridge = high*max(0, 1-abs(t-inner)/((1-inner) if t > inner else inner*.92))**(1.5 if t > inner else .85)
                z = .035+ridge*(1+.45*noise.noise(way*3+Vector((t*4, seed, 0))))
            row.append((r*way.x, r*way.y, z))
        rows.append(row)
    v.skin(finish, rows, loop=True, density=1.3, top=True)


def crater(v):
    v.model('Crater')
    bowl(v, 'crater', 7., .54, .45, 3.)
    dice = v.dice
    # Plates of the runway, broken along rough rays and rings, and lifted at the edge of the hole.
    n, edges = 9, []
    for k in range(n):
        edges.append(tau*(k+dice.uniform(-.24, .24))/n)
    for k in range(n):
        a, b = edges[k]+.05, edges[(k+1) % n]+(tau if k == n-1 else 0)-.05
        inner, outer = dice.uniform(2.9, 3.5), dice.uniform(4.6, 5.4)
        spot = lambda r, w: (r*cos(w), r*sin(w))
        mid = (a+b)/2
        ring = [spot(inner*dice.uniform(.96, 1.12), a), spot(inner*dice.uniform(.90, 1.02), a+(b-a)*.35),
                spot(inner*dice.uniform(1., 1.14), a+(b-a)*.7), spot(inner, b),
                spot(outer*dice.uniform(.9, 1), b), spot(outer*dice.uniform(1., 1.06), mid),
                spot(outer*dice.uniform(.88, 1), a)]
        # It turns up about its outer edge, and sinks a little there.
        hinge, lift = Vector((*spot(outer, mid), .0)), radians(dice.uniform(16, 24))
        axis = Vector((-sin(mid), cos(mid), 0))
        place = Matrix.Translation(hinge)@Matrix.Rotation(lift, 4, axis)
        place = place@Matrix.Rotation(radians(dice.uniform(-4, 4)), 4, 'Z')
        place = place@Matrix.Translation((-hinge.x, -hinge.y, .22))
        v.panel('slab', ring, .28, place, rim='broken', density=1.6)
        for w in (.25, .55, .8):
            if dice.random() < .7:
                p = place@Vector((*spot(inner*1.03, a+(b-a)*w), -.14))
                v.bars(p, 1, .6, r=.013, way=(-cos(mid), -sin(mid), .1), spread=.1)
    v.rubble('slab', [(r*cos(a), r*sin(a), .02+.20*max(0, 1-(r-3.2)/2.6)) for r,
                      a in ((dice.uniform(3., 6.2), dice.uniform(0, tau)) for _ in range(46))], (.18, .85), .42,
             deep=.3)
    v.rubble('slab', [(r*cos(a), r*sin(a), .10+.10*r) for r, a in ((dice.uniform(.4, 2.6),
                                                                    dice.uniform(0, tau)) for _ in range(14))],
             (.25, .8), .5, 'black broken', deep=.3)


def crater_small(v):
    v.model('CraterSmall')
    bowl(v, 'crater earth', 4., .62, .50, 11., 40)
    dice = v.dice
    v.rubble('soil', [(r*cos(a), r*sin(a), .02+.34*max(0, 1-abs(r-2.)/1.5)) for r,
                      a in ((dice.uniform(1.3, 3.5), dice.uniform(0, tau)) for _ in range(40))], (.12, .55), .6, 'soil',
             deep=.3)


def rubble(v):
    v.model('Rubble')
    dice = v.dice
    v.heap('dust', (0, 0), 4.5, 3.5, .95, 6, 30, .5, .05)
    v.heap('soil', (1.4, -.6), 2.3, 2., .95, 3, 16, .5, .05)
    top = lambda x, y: .85*max(0, 1-(hypot(x/4.5, y/3.5))**1.5)
    for _ in range(30):
        x, y = dice.gauss(0, 1.4), dice.gauss(0, 1.1)
        s = dice.uniform(.8, 2.1)
        lean = Matrix.Rotation(dice.uniform(-.9, .9), 4, 'X')@Matrix.Rotation(dice.uniform(-.9, .9), 4, 'Y')
        v.chunk('old concrete' if dice.random() < .6 else 'plaster',
                at(x, y, top(x, y)+.05+.1*s, dice.uniform(0, 6))@lean,
                (s, s*dice.uniform(.6, .9), dice.uniform(.22, .34)))
    spots = [(dice.uniform(-4, 4), dice.uniform(-3, 3)) for _ in range(60)]
    v.rubble('old concrete', [(x, y, top(x, y)*.7) for x, y in spots], (.2, .8), .6)
    for _ in range(16):
        x, y = dice.gauss(0, 1.5), dice.gauss(0, 1.1)
        v.bars((x, y, top(x, y)+.1), 2, .8, r=.018)
    for _ in range(5):
        x, y, a = dice.gauss(0, 1.6), dice.gauss(0, 1.2), dice.uniform(0, 6)
        v.girder('rust', (x-1.3*cos(a), y-1.3*sin(a), .5), (x+1.3*cos(a), y+1.3*sin(a), dice.uniform(.6, 1.2)), .28,
                 .16, .03)
    v.box('wood', (-2., 1.4, .8), (2.4, .22, .07), place=None, twin='stock')


# -- signs ------------------------------------------------------------------------------------

def pictures():
    stripes = lambda w, h, a, b: f"<rect width='{w}' height='{h}' fill='{a}'/>"+''.join(
        f"<path d='M{-h+i*110} {h} l{h} {-h} h55 l{-h} {h} z' fill='{b}'/>" for i in range(int((w+h)/110)+2))
    tall = ''.join(f"<path d='M0 {i*560+280} L550 {i*560-270} V{i*560+10} L0 {i*560+560} z' fill='#17171a'/>"
                   for i in range(-1, 13))
    return {
        'number 07': (3000, 1900, stencil('07', 3000, 1900, '#d9d4c0')),
        'number 2': (2600, 3600, f"<g transform='scale(1 1)'>{text('2', 1300, 3300, 4300, '#d8d3bd')}</g>"),
        'hazard': (550, 6400, f"<rect width='550' height='6400' fill='#c79a1c'/>{tall}"),
        'bunker': (2300, 1000, stencil('A 12', 2300, 1000, '#23241f')),
        'bunker limit': (2300, 800, text('EXPL LIMIT 200 000', 1150, 330, 235,
                                         '#23241f')+text('4 PERSONS', 1150, 640, 235, '#23241f')),
        'explosive': (620, 620,
                      f"<path d='M310 12 L608 310 L310 608 L12 310 z' fill='#c4641a' "
                      "stroke='#141414' stroke-width='14'/>"
                      f"{text('1.1', 310, 400, 200)}{text('EXPLOSIVE', 310, 250, 62)}"),
        'command': (4600, 700, stencil('RESTRICTED AREA', 4600, 700, '#8d2018', .62)),
        'fuel': (4600, 2300, f"<rect x='40' y='40' width='4520' height='2220' fill='none' "
                 "stroke='#2b2d2c' stroke-width='50'/>"
                 f"{text('F-3', 2300, 1180, 1250, '#26282a')}{text('TURBINE FUEL', 2300, 1960, 560, '#26282a')}"),
        'flammable': (1100, 1100,
                      f"<path d='M550 20 L1080 550 L550 1080 L20 550 z' fill='#a9201a' "
                      "stroke='#eee' stroke-width='24'/>"
                      f"{text('FLAMMABLE', 550, 620, 150, '#eee')}{text('3', 550, 900, 190, '#eee')}"),
        'danger radar': (1200, 700, f"<rect width='1200' height='700' rx='30' fill='#d8d5c8'/>"
                         f"<rect width='1200' height='230' rx='30' fill='#c79a1c'/>{text('CAUTION', 600, 180, 170)}"
                         f"{text('RADIATION HAZARD', 600, 390, 115)}{text('KEEP OFF THE TOWER', 600, 560, 95)}"),
        'danger volts': (750, 750,
                         f"<path d='M375 30 L730 690 H20 z' fill='#d9ae1e' stroke='#111' "
                         "stroke-width='30' stroke-linejoin='round'/>"
                         f"<path d='M420 230 L290 460 H370 L330 640 L480 390 H395 L450 230 z' fill='#111'/>"),
    }

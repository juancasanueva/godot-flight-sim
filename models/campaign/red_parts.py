"""Wheels, tracks, cabs, frames and small fittings that the invader's vehicles share."""
from math import cos, pi, sin, tau

from mathutils import Matrix, Vector
from red_model import MIRROR, SIDES, X, Y, Z

# -- drawings of relief, in millimetres: white stands out, black lies deep ------------------------


def seam(x, y, w, h, r=35, wide=17):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='none' stroke='#101010' stroke-width='{wide}'/>"


def line(*points, wide=16, tone='#101010'):
    return f"<path d='M{' L'.join(f'{x:.0f} {y:.0f}' for x, y in points)}' fill='none' stroke='{tone}' stroke-width='{wide}'/>"


def raised(x, y, w, h, r=20, tone='#b8b8b8'):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{tone}'/>"


def bolts(points, r=15, tone='#d8d8d8'):
    return ''.join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='{r}' fill='{tone}'/>" for x, y in points)


def bolted(x, y, w, h, step=180, r=14):
    """Bolts along the rim of a rectangle."""
    out = []
    for a, b, long in (((x, y), (1, 0), w), ((x, y+h), (1, 0), w), ((x, y), (0, 1), h), ((x+w, y), (0, 1), h)):
        n = max(1, round(long/step))
        out += [(a[0]+b[0]*long*i/n, a[1]+b[1]*long*i/n) for i in range(n+1)]
    return bolts(sorted(set(out)), r)


def door(x, y, w, h, hinge=1, r=45):
    """A leaf with its seam, two hinges and a handle."""
    a, b = (x-28, x+w-95) if hinge < 0 else (x+w-28, x+30)
    return (raised(x+25, y+25, w-50, h-50, r, '#939393')+seam(x, y, w, h, r)
            + ''.join(raised(a, y+h*k-40, 56, 80, 10, '#e0e0e0') for k in (.18, .82)) + raised(b, y+h*.48, 70, 120, 14,
                    '#f0f0f0'))


def hatch(x, y, r):
    return (f"<circle cx='{x}' cy='{y}' r='{r}' fill='#a0a0a0' stroke='#101010' stroke-width='18'/>"
            f"<circle cx='{x}' cy='{y}' r='{r*.55}' fill='#b4b4b4'/>"+raised(x-r-20, y-45, 60, 90, 10, '#e0e0e0')+raised(x+r*.5, y-22, r*.4, 44, 14, '#e8e8e8'))


def ribs(w, h, count, wide=60, upright=True, tone='#c8c8c8'):
    out = ''
    for i in range(count):
        k = (i+.5)/count
        out += raised(w*k-wide/2, h*.06, wide, h*.88, 20, tone) if upright else raised(w*.03, h*k-wide/2, w*.94, wide,
                20, tone)
    return out


def number(v, words, at, right, up, size, depth=.05):
    """White numbers through a stencil, as large as their place."""
    w, h = size[0]*1000, size[1]*1000
    v.draw(f"<text x='{w/2}' y='{h*.84}' font-size='{h*.98}' fill='#c9c8bc' text-anchor='middle' "
           f"font-family='Liberation Sans Narrow' font-weight='700' letter-spacing='{h*.06}'>{words}</text>",
           at, right, up, size, depth)


def star(size):
    """A small faded red star with a pale rim."""
    c, points = size/2, []
    for i in range(10):
        r, a = c*(.90 if i % 2 == 0 else .36), pi*i/5
        points.append(f'{c+r*sin(a):.0f},{c-r*cos(a):.0f}')
    return f"<polygon points='{' '.join(points)}' fill='#7e2a20' stroke='#a8a496' stroke-width='{size*.05}'/>"


# -- running gear ---------------------------------------------------------------------------------

# radius, width, radius of the rim
WHEELS = {'baz': (.67, .54, .345), 'mzkt': (.655, .50, .335), 'kamaz': (.625, .42, .315), 'ural': (.625, .39, .30),
        'btr': (.56, .34, .275)}


def wheel(v, kind, x, y, z=None, lost=False, turn=0., flat=False, place=None):
    """A wheel at the side x points to. A burnt one stands on its rim, or keeps a slack tyre of ash and wire."""
    R, w, rim = WHEELS[kind]
    ground = z is None
    if v.burnt:
        flat = flat or lost
    if ground:
        z = (rim+.035 if v.burnt and not flat else R*.80 if v.burnt else R)
    place = place or Matrix.Translation((x, y, z))@(Matrix() if x > 0 else MIRROR)@Matrix.Rotation(turn, 4, 'X')
    h = w/2
    with v.straight(), v.placed(place):
        if not v.burnt or flat:
            with v.twinned('tyre '+kind+str(flat)):
                if flat: # Cords and ash, sunk together.
                    v.lathe('tyre', [(rim, -h*.5), (R*.72, -h), (R*.80, -h*.9), (R*.80, h*.9), (R*.72, h), (rim, h*.5)],
                            n=20, density=.7)
                else:
                    k = (R+rim)/2
                    v.lathe('tyre', [(R*.95, h*.93), (k, h), (rim, h*.80)], n=18, density=.9)
                    v.lathe('tyre', [(rim, -h*.80), (R*.95, -h*.93)], n=18, density=.35)
                    v.extent[v.parts+1] = 2*h*.98
                    v.lathe('tread', [(R*.95, -h*.93), (R, -h*.70), (R, h*.70), (R*.95, h*.93)], n=18, density=.8)
            if kind != 'baz' and not v.burnt: # Lugs that stand out at the shoulders.
                for i in range(15):
                    for q in SIDES:
                        a = tau*(i+.25*q)/15
                        with v.placed(Matrix.Rotation(a, 4, 'X')), v.twinned(f'lug {kind} {i % 4} {q}'):
                            v.hull('tyre', [(q*h*b, s*c, R*d) for s in SIDES for b, c, d in ((.52, .030, 1.022),
                                    (.99, .042, .975), (1.03, .042, .86), (.52, .030, .97))])
        with v.twinned('rim '+kind):
            if v.burnt:
                v.lathe('steel', [(rim+.035, -h*.74), (rim-.01, -h*.66), (rim-.01, h*.70), (rim+.035, h*.80),
                        (rim-.02, h*.80), (rim-.045, h*.18), (rim*.56, h*.20), (rim*.44, h*.62), (0, h*.64)],
                        n=16, density=.8)
                v.lathe('steel', [(0, -h*.35), (rim+.035, -h*.74)], n=16, density=.3) # Its back.
            else:
                v.lathe('under', [(0, -h*.1), (rim+.02, -h*.82)], n=10, density=.4) # Its back.
                v.lathe('green', [(rim+.022, h*.80), (rim*.92, h*.32), (rim*.60, h*.24), (rim*.50, h*.68), (0, h*.78)],
                        n=12, density=1.1)
                k = tau/8
                drawing = ''.join(f"<circle cx='{500+rim*560*cos(k*i)*.92:.0f}' cy='{500+rim*560*sin(k*i)*.92:.0f}' r='30' fill='#111'/>" for i in range(8))
                drawing += bolts([(500+rim*395*cos(k*i*.8), 500+rim*395*sin(k*i*.8)) for i in range(10)], 17)
                v.relief(drawing, (h*.5, 0, 0), Y, Z, (1., 1.), .016, .22)


def axle(v, y, z, half, r=.075):
    """Between two wheels: beam and differential, seen from below and behind."""
    if v.burnt:
        z -= .28
    with v.straight(), v.twinned(f'axle {half:.2f}'), v.placed(Matrix.Translation((0, y, z))):
        v.tube('under', [(-half, 0, 0), (half, 0, 0)], r, 6, density=.4)
        v.lathe('under', [(0, -.24), (.16, -.16), (.22, 0), (.16, .16), (0, .24)], (0, 0, 0), Y, 8, density=.4)


def around(circles, step=16):
    """The band that lies tight round some circles (y, z, r)."""
    points = [(y+r*cos(tau*k/step), z+r*sin(tau*k/step)) for y, z, r in circles for k in range(step)]
    points = sorted(set((round(a, 4), round(b, 4)) for a, b in points))
    def half(ps):
        out = []
        for p in ps:
            while len(out) > 1 and (out[-1][0]-out[-2][0])*(p[1]-out[-2][1])-(out[-1][1]-out[-2][1])*(p[0]-out[-2][0]) <= 1e-5:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(points)+half(points[::-1])


def tracks(v, key, x, width, wheels, r, sprocket, idler, thick=.055, lost=None, disc='ribs'):
    """Both tracks. x: middle of the band; wheels: places along y; sprocket, idler: (y, z, r). lost: side whose track is gone."""
    for s in v.pair('track '+key):
        with v.straight():
            circles = [(y, r+thick, r) for y in wheels]+[sprocket, idler]
            band = around(circles)
            low = min(b for a, b in band)
            with v.twinned(f'band {key} {s if lost else 0}'):
                if lost != s:
                    band = [Vector((a, b-low+thick+.021)) for a, b in band] # The shoes stand on the ground.
                    v.belt('track', band, thick, x-width/2, x+width/2, None)
                    if not v.burnt:
                        shoes(v, band, thick, x, width)
                else: # The torn band lies flat behind the wheels.
                    v.box('track', (x+.1, min(wheels)-1.1, thick/2+.005), (width, 2.6, thick), density=.8)
                    v.box('track', (x-.05, 0, thick/2+.005), (width, max(wheels)-min(wheels)+.5, thick), density=.8)
            for i, y in enumerate(wheels):
                at = (x+width*.10, y, r+thick+.021)
                roadwheel(v, key, at, r, width, disc)
            y, z, k = sprocket
            with v.twinned(f'sprocket {key} {s if lost else 0}'):
                v.lathe('green', [(0, -width*.40), (k-.02, -width*.40), (k-.02, width*.36), (k*.72, width*.36),
                        (k*.62, width*.18), (k*.40, width*.20), (k*.32, width*.40), (0, width*.42)], (x, y, z), X, 14,
                        density=.8)
            y, z, k = idler
            with v.twinned(f'idler {key} {s if lost else 0}'):
                v.lathe('green', [(0, -width*.36), (k-.01, -width*.36), (k-.01, width*.34), (k*.80, width*.34),
                        (k*.70, width*.14), (k*.34, width*.16), (k*.26, width*.34), (0, width*.36)], (x, y, z), X, 14,
                        density=.8)


def shoes(v, band, thick, x, width, pitch=.150):
    """Raised shoes along the band, two to a link: they break up its outline."""
    ring_ = band+band[:1]
    long = sum((b-a).length for a, b in zip(ring_, ring_[1:]))
    count, far, k = round(long/pitch), 0., 0
    for a, b in zip(ring_, ring_[1:]):
        t = (b-a).normalized()
        while k*long/count < far+(b-a).length-1e-6:
            p = a+t*(k*long/count-far)+Vector((t.y, -t.x))*thick
            place = Matrix.Translation((x, p.x, p.y))@Matrix(((1, 0, 0), (0, t.x, t.y), (0, t.y, -t.x))).to_4x4()
            for s in SIDES:
                with v.placed(place), v.twinned(f'shoe {width:.2f}'):
                    v.box('track', (s*width*.245, 0, .006), (width*.40, pitch*.52, .030), density=.7)
            k += 1
        far += (b-a).length


def roadwheel(v, key, at, r, width, disc):
    with v.twinned('roadwheel '+key), v.placed(Matrix.Translation(at)):
        h = width*.40
        v.lathe('rubber', [(0, -h*.8), (r*.86, -h), (r, -h), (r, h), (r*.86, h)], n=16, density=.6)
        v.lathe('green', [(r*.86, h), (r*.80, h*.72), (r*.40, h*.38), (r*.33, h*.92), (r*.18, h*1.06), (0, h*1.06)],
                n=16, density=1.)
        c, k = r*1000, tau/10
        if disc == 'ribs':
            body = ''.join(f"<path d='M{c+c*.42*cos(k*i):.0f} {c+c*.42*sin(k*i):.0f} L{c+c*.76*cos(k*i):.0f} {c+c*.76*sin(k*i):.0f}' stroke='#e8e8e8' stroke-width='{c*.09:.0f}'/>" for i in range(10))
        else:
            body = ''.join(f"<circle cx='{c+c*.60*cos(k*i*1.25):.0f}' cy='{c+c*.60*sin(k*i*1.25):.0f}' r='{c*.10:.0f}' fill='#151515'/>" for i in range(8))
        v.relief(body+bolts([(c+c*.25*cos(tau*i/8), c+c*.25*sin(tau*i/8)) for i in range(8)], 11), (h*.7, 0, 0), Y, Z,
                (2*r, 2*r), .014, h)


# -- trucks -----------------------------------------------------------------------------------------

def rails(v, y0, y1, z0, z1, half=.43, thick=.09, cross=1.6):
    for s in SIDES:
        v.box('under', (s*half, (y0+y1)/2, (z0+z1)/2), (thick, abs(y1-y0), z1-z0), density=.5)
    n = int(abs(y1-y0)/cross)
    for i in range(n+1):
        v.box('under', (0, y0+(y1-y0)*(i+.5)/(n+1), (z0+z1)/2-.02), (half*2-thick, .14, (z1-z0)*.7), density=.4)


def mudguard(v, x0, x1, y, z, r, start=.02, end=.48, thick=.018, finish='green', steps=7):
    """Sheet metal bent over a wheel."""
    arc = [(y+r*cos(tau*(start+(end-start)*i/steps)), z+r*sin(tau*(start+(end-start)*i/steps))) for i in range(steps+1)]
    v.sheet(finish, arc, thick, x0, x1, density=.7)


def lamp(v, at, way, r=.10, finish='lens'):
    v.lathe('black', [(0, -.10), (r*.8, -.08), (r*1.1, 0), (r*1.1, .012), (r*.95, .014)], at, way, 12, density=.8)
    v.lathe(finish, [(r*.97, .013), (r*.6, .024), (0, .030)], at, way, 12, density=1.3)


def mirrors(v, x, y, z, high=.42):
    """Two mirrors on bent arms."""
    for s in v.pair(f'mirror {x:.2f} {high}'):
        v.tube('black', [(x-.12, y, z+high*.5), (x+.16, y+.06, z+high*.55), (x+.18, y+.06, z-high*.3),
                (x-.10, y, z-high*.5)], .013, 4, density=.6)
        v.box('black', (x+.19, y+.07, z), (.20, .05, high), .018, 1, density=.8)


def jack(v, x, y, top, r=.07, foot=.24):
    """An outrigger that stands on the ground."""
    with v.twinned(f'jack {top:.2f} {r}'), v.placed(Matrix.Translation((x, y, 0))):
        v.tube('green', [(0, 0, top), (0, 0, top*.45)], r*1.35, 8, density=.7)
        v.tube('steel', [(0, 0, top*.46), (0, 0, .06)], r, 8, density=.7)
        v.lathe('under', [(foot, 0), (foot, .035), (foot*.4, .09), (0, .10)], (0, 0, 0), Z, 10, density=.7)


def ladder(v, x, y, z0, z1, wide=.42, way=X, steps=5):
    """Two rails and rungs before a wall that faces way."""
    way = Vector(way)
    side = Z.cross(way)
    p = Vector((x, y, 0))+way*.09
    for s in SIDES:
        v.tube('green', [p+side*s*wide/2+Z*z0, p+side*s*wide/2+Z*z1], .017, 4, density=.6)
    for i in range(steps):
        z = z0+(z1-z0)*(i+.5)/steps
        v.tube('green', [p-side*wide/2+Z*z, p+side*wide/2+Z*z], .014, 4, density=.6)


def ruined_box(v, x, y0, y1, z0, z1, seed=0, gone=.3, step=1.15):
    """What is left of a cabin or container: posts, a sagging roof, wall sheets torn off or bent."""
    import random
    dice = random.Random(seed)
    for s in SIDES:
        for y in (y0, y1):
            v.box('steel', (s*(x-.04), y, (z0+z1)/2), (.09, .09, z1-z0), density=.6)
        for z in (z0+.04, z1-.04):
            v.tube('steel', [(s*(x-.04), y0, z), (s*(x-.04), (y0+y1)/2, z-(.35 if z > z0+.5 else 0)),
                    (s*(x-.04), y1, z)], .05, 4, density=.6)
    v.box('soot', (0, (y0+y1)/2, z0+.05), (2*x-.1, abs(y1-y0), .10), density=.6)
    walls = []
    for s in SIDES:
        n = max(2, round(abs(y1-y0)/step))
        walls += [((s*x, y0+(y1-y0)*(i+.5)/n), abs(y1-y0)/n, pi/2) for i in range(n)]
    n = max(2, round(2*x/step))
    walls += [((-x+2*x*(i+.5)/n, y), 2*x/n, 0) for y in (y0, y1) for i in range(n)]
    for (a, b), wide, turn in walls:
        if dice.random() < gone:
            continue
        high = (z1-z0)*dice.choice((1, 1, .7, .5))
        place = Matrix.Translation((a, b, z0))@Matrix.Rotation(turn, 4, 'Z')@Matrix.Rotation(dice.uniform(-.10, .16), 4,
                'X')@Matrix.Rotation(dice.uniform(-.04, .04), 4, 'Z')
        v.box('green', (0, 0, high/2), (wide*.99, .035, high), density=.8, place=place)
    n = max(2, round(abs(y1-y0)/1.5))
    for i in range(n):
        if dice.random() < gone*.8:
            continue
        place = Matrix.Translation((dice.uniform(-.1, .1), y0+(y1-y0)*(i+.5)/n,
                z1-.25*dice.random()-.06))@Matrix.Rotation(dice.uniform(-.22, .22), 4,
                'X')@Matrix.Rotation(dice.uniform(-.12, .12), 4, 'Y')
        v.box('green', (0, 0, 0), (2*x*.98, abs(y1-y0)/n, .04), density=.8, place=place)
    for i in range(5): # What stood inside.
        size = [dice.uniform(.3, .9) for _ in range(3)]
        v.box('steel', (dice.uniform(-x*.6, x*.6), dice.uniform(min(y0, y1)+.4, max(y0, y1)-.4), z0+size[2]/2), size,
                density=.5,
              place=Matrix.Rotation(dice.uniform(-.1, .1), 4, 'Y'))


def whip(v, x, y, z, long, r=.011, finish='black'):
    """An aerial on its foot."""
    v.lathe('black', [(.05, 0), (.045, .10), (.02, .16), (0, .16)], (x, y, z), Z, 8, density=.6)
    v.tube(finish, [(x, y, z+.12), (x, y+.01, z+long*.5), (x+.01, y-.04, z+long)], r, 4, density=.5, taper=r*.5)


def body(v, finish, width, profile, lean=None, r=.03, **more):
    """A cab or box: a side view (y, z) pushed across, its upper part leaning in. lean: (from height, inwards per metre)."""
    def warp(p):
        if lean and p.z > lean[0]:
            p.x *= 1-(p.z-lean[0])*lean[1]/(width/2)
        return p
    v.prism(finish, profile, -width/2, width/2, 'x', r=r, n=1, warp=warp, **more)


def lean_x(width, lean, z):
    return width/2-max(0, z-lean[0])*lean[1]


def cab(v, width, profile, lean, panes, front, pane, leaf, r=.04):
    """Body, windscreen and doors. A burnt one is an empty shell: no glass, and the right door is gone."""
    if not v.burnt:
        body(v, 'green', width, profile, lean, r)
    else:
        def warp(p, k=1):
            if p.z > lean[0]:
                p.x *= (1-(p.z-lean[0])*lean[1]/(width/2))**k
            return p
        y0, z0, y1, z1 = front
        out = Vector((0, z1-z0, y0-y1)).normalized()*.25
        holes = [([warp(Vector(p), -1) for p in ((a, y0, z0), (b, y0, z0), (d, y1, z1), (c, y1, z1))], out)
                for a, b, c, d in panes]
        a, b, c, d, z0, z1 = pane
        holes.append(([(0, a, z0), (0, b, z0), (0, d, z1), (0, c, z1)], (width, 0, 0)))
        y0, y1, z0, z1 = leaf
        holes.append(([(width/2, y0+.05, z0+.06), (width/2, y1-.05, z0+.06), (width/2, d-.02, z1-.10),
                (width/2, y0+.05, z1-.10)], (.25, 0, 0)))
        v.shell('green', profile, width, holes, warp=warp)
        for s in SIDES: # What is left of the seats.
            v.box('steel', (s*width*.26, y0+.20, z0+.42), (.46, .05, .66), density=.5)
            v.box('steel', (s*width*.26, y0+.44, z0+.16), (.46, .46, .06), density=.5)
        return
    windscreen(v, panes, *front)
    cab_side(v, width, lean, pane, leaf)


def windscreen(v, panes, y0, z0, y1, z1):
    """Panes (x0, x1, x0 above, x1 above) on the sloping front from (y0, z0) up to (y1, z1)."""
    for a, b, c, d in panes:
        v.window([(b, y0, z0), (a, y0, z0), (c, y1, z1), (d, y1, z1)])


def cab_side(v, width, lean, pane, leaf, seed=0):
    """Window (y0, y1 below, y0, y1 above, z0, z1) and door (y0, y1, z0, z1) on both sides of a cab."""
    a, b, c, d, z0, z1 = pane
    for s in SIDES:
        x0, x1 = [s*lean_x(width, lean, z) for z in (z0, z1)]
        corners = [(x0, a, z0), (x0, b, z0), (x1, d, z1), (x1, c, z1)]
        v.window(corners if s > 0 else [corners[k] for k in (1, 0, 3, 2)], depth=.06)
        y0, y1, low, high = leaf
        w, h = (y1-y0)*1000, (high-low)*1000
        v.relief(seam(12, 12, w-24, h-24, 60)+raised(w*.08 if s > 0 else w*.92-130, h*.60, 130, 40, 12, '#f0f0f0'),
                (s*width/2, (y0+y1)/2, (low+high)/2), Y*s, Z, (y1-y0, high-low), .012, .16)

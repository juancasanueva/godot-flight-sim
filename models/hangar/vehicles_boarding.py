"""Parts of the boarding ladder and the wheel chocks. flight/director/boarding.gd puts them together
to fit each aircraft, so every part lies at its own origin: x across the steps towards the cockpit,
y along the width, z up."""
from math import cos, pi, sin, tau

from mathutils import Vector
from vehicles_shapes import X, Y, Z, rounded

INSTANCES = []
SIDES = (-1, 1)
WIDE = .44 # Of a step between its end plates.
CHOCK = (.16, .36) # Height and width as modelled.
ROLLER = .073


def build(v):
    # Flat strips whose surface the game winds round its bars, one metre long.
    for name, finish, wide in (('StripYellow', 'yellow', .19), ('StripGrip', 'grip', .17), ('StripZinc', 'zinc', .08)):
        v.node(name)
        verts = [(0, 0, 0), (wide, 0, 0), (wide, 0, 1), (0, 0, 1)]
        v.add(verts, [[0, 1, 2, 3]], [{0: [(0, 0), (wide, 0), (wide, 1), (0, 1)]}], finish, 1.5)
        for z in (.12, .62):
            v.spot('wear', (wide/2, 0, z), .34, 1.5)
    v.node('Step')
    step(v, -.07, .07)
    v.node('Landing')
    step(v, -.07, .53)
    v.box('aluminium', (.23, 0, -.012), (.50, .05, .022), .003, 1, density=.8)
    for x in (.06, .22, .38):
        v.box('aluminium', (x, 0, -.006), (.03, WIDE, .026), .003, 1, density=.8)
    v.node('Joint')
    for s in SIDES:
        # Gusset between the bar and the step, and the bolt that goes through both.
        v.prism('yellow', [(.004, -.004), (.066, -.016), (-.030, -.090)], *sorted((s*-.228, s*-.233)), axis='y', density=1.5)
        v.tube('yellow', [(.004, s*.2335, -.010), (-.026, s*.2335, -.084)], .0035, 5, density=1.)
        v.bolt((0, s*.283, 0), Y*s, .0095, 'zinc')
        v.box('zinc', (.0, s*.222, .0), (.044, .006, .040), .002, 1, density=1.)
    v.node('Feet')
    for s in SIDES:
        foot(v, s)
    v.node('Bumper')
    for s in SIDES:
        v.lathe('rubber', [(.012, -.050), (.029, -.048), (.030, -.040), (.027, -.036), (.030, -.030), (.030, .030), (.027, .036),
                           (.030, .040), (.029, .048), (.012, .050)], (0, s*.12, 0), Y, 16, 1.3)
    v.node('Sign')
    v.plate('kilo_plate', (0, 0, 0), X, Z, (.19, .046), .0015, density=2.)
    v.node('Chock')
    chock(v)
    v.node('Rope')
    rope(v)


def step(v, x0, x1):
    """Punched tread plate with folded lips, end plates and a dark nosing."""
    deep, middle = x1-x0, (x0+x1)/2
    v.box('punched', (middle, 0, .0195), (deep, WIDE, .005), .0015, 1, density=1.7)
    for x, way in ((x0, 1), (x1, -1)):
        v.sheet('aluminium', [(x+way*.002, .018), (x+way*.002, -.018), (x+way*.014, -.018)], .0035, -WIDE/2, WIDE/2, 'y', density=1.3)
    for s in SIDES:
        v.box('aluminium', (middle, s*(WIDE/2-.002), 0), (deep-.006, .004, .036), .001, 1, density=1.2)
    v.box('rubber', (x0+.010, 0, .0235), (.022, WIDE-.03, .004), .0012, 1, density=1.6)
    for y in (-.17, 0, .17):
        v.rivet((x0+.010, y, .0252), Z, .004, 'zinc')
    v.spot('wear', (x0, 0, .02), .22, 1.2)


def foot(v, s):
    # Shoe of rubber on the end of the bar, and the roller on its stub axle.
    down = Vector((-.32, 0, -.948)).normalized()
    top = Vector((0, s*.255, 0))
    v.tube('rubber', [top-down*.055, top+down*.022], .0365, 16, density=1.2)
    v.box('rubber', (-.012, s*.255, -.0555), (.085, .062, .035), .010, 2, density=1.2)
    for i in range(3):
        v.box('dark', (-.036+i*.024, s*.255, -.0705), (.010, .058, .005), density=.8, twin='shoe rib')
    y = s*.255
    v.tube('zinc', [(0, y, 0), (0, y+s*.085, 0)], .011, 10, density=1.)
    v.lathe('grey rubber', [(.052, -.017), (.066, -.017), (.071, -.012), (ROLLER, -.005), (ROLLER, .005), (.071, .012), (.066, .017), (.052, .017)],
            (0, y+s*.060, 0), Y*s, 28, 1.6, 'roller')
    v.lathe('nylon', [(.052, .016), (.046, .010), (.024, .010), (.020, .019), (0, .019)], (0, y+s*.060, 0), Y*s, 24, 1.6, 'hub')
    v.bolt((0, y+s*.079, 0), Y*s, .009, 'zinc')


def chock(v):
    """Cast rubber, ribbed on both slopes. Its outline stays inside a prism of the same size, which
    boarding.gd lays against the tyre: half as wide as .8 times its height."""
    high, wide = CHOCK
    half = .8*high
    def slope(x):
        out, count = [], 6
        for i in range(count):
            a, b = i/count, (i+1)/count
            def at(t, deep):
                p = Vector((x*half*(1-t), high*t))
                n = Vector((x*high, half)).normalized()
                return tuple(p-n*deep)
            # The outer edge of each rib lies on the prism.
            if i:
                out += [at(a+.004, .007), at(a+.030, 0)]
            out += [at(b-.045, 0), at(b-.018, .007)]
        return out[:-1]
    left = slope(-1)
    right = slope(1)
    top = [(-.008, high*.978), (.008, high*.978)]
    outline = [(-half, 0)]+left[:-1]+top+[tuple(p) for p in reversed(right[:-1])]+[(half, 0)]
    band = wide/5
    for i in range(5):
        x = -wide/2+i*band
        # Seams between the bands are paint, not gaps: hidden faces stay out.
        v.prism('coat' if i % 2 else 'rubber', outline, x, x+band, 'x', density=1.4,
                hide=[d for d, inside in ((-X, i > 0), (X, i < 4)) if inside])
    for s in SIDES:
        end = s*wide/2
        # Eye bolt in a washer on each end.
        v.lathe('zinc', [(.022, 0), (.022, .003), (.010, .003)], (end, 0, high*.38), X*s, 16, 1., 'eye washer')
        ring = [Vector((end+s*(.004+.014*(1-cos(tau*k/12))), 0, high*.38+.014*sin(tau*k/12))) for k in range(13)]
        v.tube('zinc', ring, .0034, 6, caps=False, density=1., twin='eye')
    v.print('chock', (0, half*.62, high*.36), -X, Vector((0, -half, high)).normalized(), (.15, .040), .03, only='rubber')


def rope(v):
    """From the eye of a chock, at its origin, down to the floor: a grab loop with a knot."""
    drop = CHOCK[0]*.38
    line = [(.022, 0, .006), (.030, .004, -.010), (.050, .010, -drop+.018), (.085, .012, -drop+.0085)]
    loop = [(.13, .030, -drop+.0085), (.20, .075, -drop+.0085), (.275, .050, -drop+.0085), (.285, -.020, -drop+.0085),
            (.225, -.062, -drop+.0085), (.15, -.035, -drop+.0085), (.092, .004, -drop+.013)]
    path = rounded([Vector(p) for p in line+loop], .05, 3)
    # Even steps, then two strands laid round each other.
    steps, far = [path[0]], 0.
    for a, b in zip(path, path[1:]):
        d = (b-a).length
        while far+d >= .0105:
            a = a.lerp(b, (.0105-far)/d)
            steps.append(a)
            d, far = (b-a).length, 0.
        far += d
    for turn in (0, pi):
        strand = []
        for i, p in enumerate(steps):
            way = (steps[min(i+1, len(steps)-1)]-steps[max(i-1, 0)]).normalized()
            side = way.cross(Z if abs(way.z) < .8 else X).normalized()
            a = turn+i*.72
            strand.append(p+side*cos(a)*.0037+way.cross(side)*sin(a)*.0037)
        v.tube('rope', strand, .0044, 5, density=1.1)
    v.lathe('rope', [(0, -.014), (.011, -.010), (.0155, 0), (.011, .010), (0, .014)], (.090, .010, -drop+.0165), Vector((1, .1, 0)), 10, 1.2)

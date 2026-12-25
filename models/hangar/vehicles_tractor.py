"""Aircraft tow tractor with an open cab. An own design in the size of the usual airport tugs:
1.7 m wide, 1.92 m between the axles, bonnet in front of the driver, flat deck behind."""
from math import cos, pi, sin, tau

from mathutils import Matrix, Vector
from vehicles_shapes import (X, Y, Z, arc, fillet, rounded, slab, turned)

AXLE = .96
TRACK = .735
RADIUS = .317
HIP = Vector((-.34, -.56, .88)) # Hip point of the driver.
STEER = HIP+Vector((0, .42, .21))
SIDES = (-1, 1)


def build(v):
    v.node('Tractor')
    axles(v)
    v.node('Body', parent='Tractor')
    chassis(v)
    wings(v)
    bonnet(v)
    nose(v)
    cab(v)
    interior(v)
    deck(v)
    tail(v)
    marks(v)
    v.node('SteeringWheel', tuple(STEER), 'Body', Matrix.Rotation(.611, 4, 'X'))
    steering_wheel(v)
    v.node('Beacon', (0, -.42, 1.985), 'Body')
    beacon(v)
    v.node('Antenna', (.60, -.78, 1.945), 'Body')
    antenna(v)
    v.node('WheelFrontLeft', (-TRACK, AXLE, RADIUS), 'Tractor', Matrix.Rotation(pi, 4, 'Z'))
    wheel(v)


# The wheels are instances of the front left one.
INSTANCES = [('WheelFrontRight', 'WheelFrontLeft', (TRACK, AXLE, RADIUS), Matrix()),
             ('WheelRearLeft', 'WheelFrontLeft', (-TRACK, -AXLE, RADIUS), Matrix.Rotation(pi, 4, 'Z')@Matrix.Rotation(1.1, 4, 'X')),
             ('WheelRearRight', 'WheelFrontLeft', (TRACK, -AXLE, RADIUS), Matrix.Rotation(2.3, 4, 'X'))]


def wheel(v):
    """Industrial tyre 6.50-10 on a split rim. The hub looks to +x."""
    R = RADIUS
    # Sidewall with a rim protector and a step where the lettering stands.
    side = [(.137, .080), (.150, .086), (.165, .0895), (.182, .0925), (.186, .0945), (.236, .0955), (.240, .0935),
            (.266, .090), (.2955, .076), (.3005, .066)]
    crown = [(.3035, .045), (.3045, 0)]
    line = [(r, h) for r, h in side]+crown
    line += [(r, -h) for r, h in reversed(line[:-1])]
    v.lathe('tyre', line, n=36, density=1.1)
    # Tread: a ribbed centre and heavy shoulder lugs, five equal sections round the tyre.
    lugs, sections = 30, 5
    for i in range(lugs):
        base = tau*i/lugs
        for s in SIDES:
            shift = 0 if s > 0 else .5
            def lug(points, key):
                top, foot = [], []
                for w, a in points:
                    t = base+(a+shift)*tau/lugs
                    crownr = R-.0035*(w/.08)**2
                    top.append((s*w, t, crownr))
                    foot.append((s*(w+.002*(1 if w > .05 else -1)), t, .2955 if w > .06 else .3015))
                verts, faces, islands = [], [], []
                count = len(points)
                for ring in (foot, top):
                    verts += [(x, -r*sin(t), r*cos(t)) for x, t, r in ring]
                order = range(count)
                flat = [(x, (t-base)*R) for x, t, r in top]
                faces.append([count+k for k in order])
                islands.append({0: flat})
                skirt, far = {}, 0
                for k in range(count):
                    j = (k+1) % count
                    step = (Vector(flat[j])-Vector(flat[k])).length
                    skirt[len(faces)] = [(far, 0), (far+step, 0), (far+step, .012), (far, .012)]
                    faces.append([k, j, count+j, count+k])
                    far += step
                islands.append(skirt)
                v.add(verts, faces, islands, 'tyre', 1.1, f'{key} {i % (lugs//sections)} {s}')
            lug([(.031, .10), (.031, .56), (.058, .74), (.0775, .78), (.0775, .20), (.058, .16)], 'shoulder')
        def centre():
            lug2 = [(-.009, .02), (.022, .10), (.022, .62), (.009, .92), (-.022, .84), (-.022, .30)]
            verts, flat = [], []
            for r in (.3015, R):
                for w, a in lug2:
                    t = base+a*tau/lugs
                    verts.append((w, -r*sin(t), r*cos(t)))
                    if r == R:
                        flat.append((w, a*tau/lugs*R))
            faces, islands = [[6+k for k in range(6)]], [{0: flat}]
            skirt = {}
            for k in range(6):
                j = (k+1) % 6
                skirt[len(faces)] = [(k*.02, 0), (k*.02+.02, 0), (k*.02+.02, .015), (k*.02, .015)]
                faces.append([k, j, 6+j, 6+k])
            islands.append(skirt)
            v.add(verts, faces, islands, 'tyre', 1.1, f'centre {i % (lugs//sections)}')
        centre()
    # Rim: locking ring, deep well and a pressed disc with hand holes hinted by dark pockets.
    v.lathe('wheel', [(.128, .066), (.139, .078), (.146, .088), (.143, .093), (.134, .092), (.128, .080), (.124, .052),
                      (.119, .030), (.110, .026), (.098, .034), (.080, .046), (.062, .048), (.058, .044), (.0, .044)], n=30, density=1.15)
    v.lathe('wheel', [(0, -.045), (.10, -.045), (.121, -.03), (.126, -.066), (.139, -.08), (.146, -.088)], n=20, density=.35)
    v.lathe('steel', [(.049, .043), (.049, .070), (.045, .076), (.030, .078), (.027, .086), (.012, .088), (0, .088)], n=20, density=1.2)
    for k in range(6):
        a = tau*k/6+.2
        spot = (.047, .0745*cos(a), .0745*sin(a))
        v.tube('steel', [spot, (.064, spot[1], spot[2])], .0062, 8, density=.4, twin='stud')
        v.lathe('steel', [(.0145, 0), (.0125, .012), (0, .012)], spot, X, 6, .8, 'lug nut')
        b = a+tau/12
        v.lathe('dark', [(.0001, .0), (.0135, .0)], (.0405, .097*cos(b), .097*sin(b)), X, 10, .3, 'hand hole')
    v.tube('dark', [(.030, .108, .062), (.078, .114, .066), (.090, .110, .064)], .0045, 6, density=.4)
    v.print('tyre', (.098, 0, 0), Y, Z, (.53, .53), .03, only='tyre', relief=.0022)
    v.print('wheelmarks', (.05, 0, 0), Y, Z, (.30, .30), .06, only='wheel')


def axles(v):
    """What does not ride on the springs."""
    for y in (AXLE, -AXLE):
        v.tube('grime', [(-.63, y, RADIUS), (.63, y, RADIUS)], .042, 8, density=.6)
        for s in SIDES:
            v.lathe('grime', [(0, 0), (.095, 0), (.105, .02), (.105, .055), (.06, .065)], (s*.60, y, RADIUS), X*s, 20, .5, 'drum')
            # Leaf springs.
            for i in range(4):
                long = .33-.06*i
                line = [(y+long*t, .395-.010*i-.045*(1-t*t)) for t in (-1, -.5, 0, .5, 1)]
                v.sheet('grime', line, .009, s*.505-.03, s*.505+.03, density=.35, twin=f'leaf {i}')
            v.box('grime', (s*.505, y, .36), (.09, .10, .075), .008, 1, density=.4, twin='spring seat')
        bulge = [(0, -.13), (.06, -.125), (.115, -.07), (.125, 0), (.115, .07), (.06, .125), (0, .13)]
        v.lathe('grime', bulge, (.10, y, RADIUS), Y, 16, .5, 'diff')
    v.tube('grime', [(.10, -.84, .33), (.10, .2, .40)], .035, 8, density=.4)
    v.tube('grime', [(-.62, AXLE-.14, .30), (.62, AXLE-.14, .30)], .016, 8, density=.4)


def chassis(v):
    # Two frame plates with the belly between them, all below the floor of the cab.
    v.box('black', (0, 0, .405), (1.02, 3.10, .17), .02, 1, density=.45)
    for s in SIDES:
        v.box('black', (s*.53, 0, .43), (.03, 3.06, .12), .006, 1, density=.6)
    v.box('grime', (0, .62, .36), (.42, .62, .20), .04, 2, density=.4) # Oil pan and gearbox.
    v.box('grime', (.05, .10, .38), (.30, .46, .16), .04, 2, density=.4)
    # Between the wheels: tank on the left, batteries on the right, steps in front of both.
    v.prism('black', fillet([(-.54, .24), (.50, .24), (.50, .50), (-.54, .50)], .05, 4), -.80, -.55, r=.012)
    v.prism('black', slab(-.50, .46, .245, .50, .015, 2), .55, .80, r=.006, n=1)
    for y in (-.38, .30):
        v.sheet('zinc', [(-.555, .235), (-.806, .235), (-.806, .505), (-.555, .505)], .004, y-.02, y+.02, axis='y', density=.6)
    v.tube('zinc', [(-.70, .40, .49), (-.735, .43, .535)], .034, 16, density=.8)
    v.lathe('dark', [(.043, 0), (.043, .022), (.036, .028), (0, .028)], (-.735, .43, .535), Vector((-.6, .5, .9)), 16)
    v.box('black', (.806, -.02, .372), (.012, .84, .20), .004, 1) # Battery door.
    for y in (-.30, .26):
        v.box('zinc', (.818, y, .425), (.014, .045, .06), .004, 1, density=.7, twin='latch')
        v.box('zinc', (.828, y, .412), (.010, .026, .050), .004, 1, density=.7, twin='latch lever')
    for i in range(6):
        v.box('dark', (.8125, -.16+i*.05, .33), (.002, .026, .07), density=.4, twin='slot')
    for s in SIDES:
        # Step of open grating on two brackets.
        z, x0, x1, y0, y1 = .315, .815, .905, -.47, .27
        for x in (x0, x1):
            v.box('step', (s*x, (y0+y1)/2, z), (.006, y1-y0, .035), .001, 1)
        for i in range(17):
            y = y0+(y1-y0)*i/16
            v.box('step', (s*(x0+x1)/2, y, z+.006), (x1-x0, .004, .022), density=.6, twin='grate')
        for y in (y0+.08, y1-.08):
            v.sheet('black', [(s*.56, .29), (s*.90, .29)], .010, y-.02, y+.02, axis='y', density=.6)
        v.spot('wear', (s*.90, -.1, .335), .25, 1.)


def wings(v):
    """Front and rear wings: one pressing each with the wheel arch in it."""
    def arch(y):
        return arc((y, RADIUS), .372, .5-.018, .018, 14)
    front = [(.34, .30), (.34, .80), (1.50, .80), (1.50, .30)]
    rear = [(-1.56, .30), (-1.56, .78), (-.585, .78), (-.585, .30)]
    for s in SIDES:
        for outline, y in ((front, AXLE), (rear, -AXLE)):
            low, high = outline[0], outline[-1]
            shape = fillet([low, *outline[1:3], high], [0, .035, .05, 0], 3)
            shape = shape[1:-1]
            cut = arch(y) if outline is front else arch(y)
            ring = [low]+shape+[high]+[(cut[-1][0], .30)]+cut[::-1]+[(cut[0][0], .30)]
            x0, x1 = sorted((s*.46, s*.852))
            v.prism('yellow', ring, x0, x1, r=.028, n=3, hide=[X*-s])
            # Rolled lip round the arch.
            lip = [(s*.848, a, b) for a, b in arc((y, RADIUS), .378, .5-.01, .01, 18)]
            v.tube('black', lip, .011, 6, density=.8)
            for k in range(1, 18, 4):
                p = lip[k]
                v.rivet((s*.851, p[1]+(p[1]-y)*.07, p[2]+(p[2]-RADIUS)*.07), X*s, .0065)
        # Mud flap behind the front wheel, and one behind the rear wheel.
        for y in (.565, -1.375):
            v.box('rubber', (s*.735, y, .33), (.20, .008, .26), .003, 1, density=.6)
        # Wing repeater lamps and reflectors.
        v.box('dark', (s*.853, 1.40, .70), (.012, .11, .05), .005, 2, density=.8, twin='repeater foot')
        v.box('amber', (s*.861, 1.40, .70), (.014, .095, .038), .006, 2, density=1.2, twin='repeater')
        v.box('reflector', (s*.853, -1.475, .60), (.008, .10, .035), .003, 1, density=1.2, twin='side reflector')
        # Front flank under the scuttle.
        v.prism('yellow', [(.315, .30), (.345, .30), (.345, 1.02), (.315, 1.02)], *sorted((s*.55, s*.846)), r=.006, n=1)


def bonnet(v):
    # One pressing with a crown, a step along each side and rounded shoulders.
    def crown(p):
        t = p.y+.555
        p.z += (1-(p.x/.44)**2)*.022-.055*(max(0, t-.0)/1.11)**1.6
        if p.z > 0 and abs(p.x) > .30:
            p.z -= .010
        return p
    v.box('yellow', (0, .935, .925), (.88, 1.11, .27), .055, 3, cuts=(6, 5, 1), warp=crown)
    v.box('dark', (0, .935, .800), (.90, 1.13, .016), .004, 1, density=.4) # Shadow gap on the wings.
    # Louvres, pressed in two groups on each side.
    for s in SIDES:
        for group in (.62, 1.02):
            for i in range(6):
                y = group+i*.045
                v.prism('yellow', [(0, -.055), (.014, -.045), (.014, .045), (0, .055)], y, y+.030, 'y',
                        r=.004, n=1, place=Matrix.Translation((s*.438, 0, .905))@Matrix.Scale(s, 4, X), density=.8, twin='louvre')
                v.box('dark', (s*.4425, y+.034, .905), (.006, .009, .088), density=.3, twin='louvre slot')
        # Rubber bonnet catches.
        for y in (.50, 1.37):
            v.box('zinc', (s*.446, y, .842), (.014, .05, .03), .004, 1, density=.8, twin='catch foot')
            v.tube('rubber', [(s*.452, y, .845), (s*.458, y, .875), (s*.456, y, .905)], .009, 8, density=.9, twin='catch strap')
            v.box('rubber', (s*.458, y, .912), (.016, .06, .018), .006, 2, density=.9, twin='catch grip')
    # Handle and hinges.
    v.tube('black', [(-.10, 1.40, .990), (-.10, 1.415, 1.035), (.10, 1.415, 1.035), (.10, 1.40, .990)], .008, 8, .02, density=.8)
    for x in (-.27, .27):
        v.tube('black', [(x-.05, .378, 1.055), (x+.05, .378, 1.055)], .010, 8, density=.7, twin='hinge')


def nose(v):
    y = 1.50
    # Grille: frame, bars and the radiator behind.
    outer = slab(-.425, .425, .53, .985, .05, 4)
    inner = slab(-.355, .355, .585, .935, .035, 4)
    v.frame('yellow', outer, inner, y-.05, y+.022, 'y', r=.012, n=2)
    v.box('radiator', (0, y-.055, .76), (.74, .012, .38), density=.9)
    for i in range(9):
        z = .617+i*.036
        v.box('black', (0, y-.004, z), (.715, .030, .011), .003, 1, place=None, density=.8, twin='grille bar')
    for x in (-.18, .18):
        v.box('black', (x, y-.02, .76), (.012, .012, .35), density=.6, twin='grille post')
    v.box('yellow', (0, y-.03, .515), (.92, .05, .07), .008, 1)
    # Headlamps: chrome rim, bowl, bulb. The lens is a pane of its own.
    for s in SIDES:
        at = Vector((s*.640, y+.052, .640))
        v.lathe('black', [(.110, -.056), (.110, .010), (.100, .016), (.094, .012)], at, Y, 28, .8, 'lamp ring')
        v.lathe('chrome', [(.095, .010), (.092, .024), (.084, .027), (.080, .020)], at, Y, 28, 1.2, 'lamp rim')
        v.lathe('mirror', [(0, -.054), (.086, -.054), (.086, .018), (.081, .020), (.070, -.012), (.050, -.034), (.026, -.047), (0, -.050)], at, Y, 24, 1.2, 'lamp bowl')
        v.lathe('bulb', [(.013, -.046), (.013, -.020), (.008, -.012), (0, -.010)], at, Y, 10, 1., 'bulb')
        v.lathe('lens', [(.082, .022), (.060, .030), (.030, .035), (0, .036)], at, Y, 24, 1., 'lens')
        for k in range(4):
            a = tau*(k+.5)/4
            v.rivet(at+Vector((.103*cos(a), .015, .103*sin(a))), Y, .005, 'zinc')
        v.box('dark', (s*.640, y+.004, .485), (.17, .012, .06), .006, 2, twin='signal foot')
        v.box('amber', (s*.640-s*.033, y+.013, .485), (.085, .020, .045), .008, 2, density=1.2, twin='signal')
        v.box('clear', (s*.640+s*.043, y+.013, .485), (.060, .020, .045), .008, 2, density=1.2, twin='parking')
    # Bumper: thick plate bent round the corners, with rubber on its face.
    plan = [(-.872, 1.42), (-.872, 1.545), (-.80, 1.612), (.80, 1.612), (.872, 1.545), (.872, 1.42)]
    v.sheet('hazard', fillet_line(plan, .06), .020, .295, .455, 'z', r=.005, n=1)
    for s in SIDES:
        v.prism('rubber', [(1.622, .335), (1.662, .345), (1.672, .372), (1.662, .399), (1.622, .409)], *sorted((s*.145, s*.80)), r=.006, n=1)
        for x in (.20, .47, .74):
            v.lathe('dark', [(.0165, .0), (.0165, .003), (.011, .003), (.010, -.004), (0, -.004)], (s*x, 1.671, .372), Y, 12, .6, 'pad bolt')
        v.box('black', (s*.40, 1.53, .40), (.05, .16, .12), .006, 1, density=.5)
        v.tube('black', [(s*.60, 1.60, .455), (s*.60, 1.60, .475)], .02, 10, density=.5)
    hitch(v, 1.61, 1, .375)
    v.spot('wear', (0, 1.66, .375), .22, 1.)


def hitch(v, y, way, z):
    """Two lugs and a drop pin on a base plate."""
    at = Matrix.Translation((0, y, z))@Matrix.Rotation(0 if way > 0 else pi, 4, 'Z')
    v.box('cast', (0, .012, 0), (.24, .024, .19), .006, 1, place=at)
    for h in (-.052, .052):
        jaw = [(-.075, 0)]+arc((0, .098), .062, .5, 0, 10)+[(.075, 0)]
        v.prism('cast', jaw, h-.013, h+.013, 'z', r=.004, n=1, place=at)
        v.tube('cast', [(-.072, .026, h+.018), (.072, .026, h+.018)], .006, 6, place=at, density=.5)
    v.tube('steel', [(0, .098, -.115), (0, .098, .125)], .016, 14, place=at)
    v.tube('steel', [(-.0, .098, .122), (0, .098, .150), (.052, .098, .165), (.056, .098, .118)], .007, 8, .012, place=at)
    v.lathe('steel', [(.026, 0), (.026, .008), (.016, .008)], (0, .098, .066), Z, 14, .8, place=at)
    chain = [(.056, .098, .118), (.085, .085, .07), (.098, .05, .045), (.098, .022, .075)]
    links(v, chain, at)
    for x in (-.095, .095):
        for h in (-.07, .07):
            v.bolt(at@Vector((x, .024, h)), at.to_3x3()@Y, .012)
    v.spot('grease', at@Vector((0, .098, 0)), .11, 1.)


def links(v, line, place, r=.0024, pitch=.017):
    """A fine chain."""
    points = rounded([Vector(p) for p in line], .03, 5)
    far, spots = 0., []
    for a, b in zip(points, points[1:]):
        d = (b-a).length
        while far < d:
            spots.append((a.lerp(b, far/d), (b-a).normalized()))
            far += pitch
        far -= d
    for i, (p, way) in enumerate(spots):
        side = way.cross(X if abs(way.x) < .9 else Z).normalized()
        if i % 2:
            side = way.cross(side)
        ring = [p+way*(cos(tau*k/6)*.0115)+side*(sin(tau*k/6)*.0065) for k in range(7)]
        v.tube('zinc', ring, r, 3, density=.3, twin='link', place=place, caps=False)


def fillet_line(points, r):
    line = rounded([Vector((*p, 0)) for p in points], r, 4)
    return [(p.x, p.y) for p in line]


def cab(v):
    # Scuttle and firewall.
    v.box('yellow', (0, .43, .97), (1.69, .19, .20), .035, 3, cuts=(3, 1, 1))
    v.box('grey', (0, .335, .74), (1.40, .02, .46), density=.7)
    v.box('dark', (0, .445, 1.072), (.70, .09, .012), .003, 1, density=.8) # Air inlet.
    for i in range(16):
        v.box('black', (-.315+i*.042, .445, 1.080), (.006, .085, .010), density=.4, twin='inlet bar')
    v.box('floor', (0, -.30, .507), (1.46, 1.28, .026), density=.9)
    for s in SIDES:
        # Posts of box section, with plates welded at their feet.
        post(v, (s*.795, .435, 1.055), (s*.768, .205, 1.855), .050, .044)
        post(v, (s*.795, -.925, .775), (s*.768, -.885, 1.855), .050, .050)
        v.box('yellow', (s*.795, .435, 1.074), (.092, .10, .010), .002, 1, density=.7)
        for k in (-1, 1):
            v.bolt((s*.795+k*.034, .435+.037*k, 1.079), Z, .008)
        # Quarter panel with its window.
        v.prism('yellow', [(-.94, .77), (-.61, .77), (-.61, 1.12), (-.64, 1.15), (-.94, 1.15)], *sorted((s*.790, s*.815)), r=.004, n=1)
        v.tube('white', [(s*.795, -.625, 1.13), (s*.775, -.625, 1.855)], .018, 10, density=.8)
        a, b = (.7985, 1.155), (.774, 1.845)
        quarter = [(s*a[0], -.905, a[1]), (s*a[0], -.645, a[1]), (s*b[0], -.645, b[1]), (s*b[0], -.875, b[1])]
        window(v, quarter, .012)
        # Grab rails: one on the front post, one on the rear.
        v.tube('grip', [(s*.80, .385, 1.12), (s*.862, .375, 1.14), (s*.838, .235, 1.60), (s*.778, .245, 1.60)], .0125, 10, .035)
        v.tube('grip', [(s*.80, -.62, .86), (s*.862, -.60, .86), (s*.846, -.60, 1.46), (s*.785, -.62, 1.46)], .0125, 10, .035)
        v.spot('wear', (s*.85, -.6, 1.15), .30, .8)
        # Rolled entry edge.
        v.box('yellow', (s*.79, -.135, .505), (.12, .87, .040), .010, 2)
        v.box('tread', (s*.795, -.135, .5265), (.095, .80, .005), .001, 1, density=1.2)
        v.spot('wear', (s*.84, -.1, .52), .35, 1.2)
        mirror(v, s)
    # Windscreen: lower rail, header and two panes with a post between them.
    low, high = (.452, 1.085), (.238, 1.83)
    v.box('yellow', (0, .447, 1.078), (1.54, .05, .026), .006, 1, density=.8)
    v.tube('white', [(0, low[0], low[1]), (0, high[0], high[1])], .017, 10)
    for s in SIDES:
        a, b = sorted((s*.022, s*.768)), sorted((s*.022, s*.745))
        window(v, [(a[1], *low), (a[0], *low), (b[0], *high), (b[1], *high)], .014, 'front')
        wiper(v, s, low, high)
    # Rear wall and window.
    v.box('yellow', (0, -.935, .955), (1.56, .024, .37), .005, 1)
    window(v, [(-.735, -.935, 1.165), (.735, -.935, 1.165), (.722, -.890, 1.835), (-.722, -.890, 1.835)], .014)
    for z, x in ((1.155, .77), (1.842, .755)):
        v.box('white', (0, -.93+(z-1.155)*.062, z), (2*x, .034, .030), .006, 1, density=.8)
    # Roof: a tray with rounded corners, pressed ribs and a rain gutter.
    plan = slab(-.835, .835, -.99, .345, .11, 6)
    def camber(p):
        if p.z > 1.90:
            p.z += .022*(1-(p.x/.84)**2)*(1-((p.y+.32)/.70)**4)
        return p
    v.prism('white', plan, 1.855, 1.928, 'z', r=.024, n=3, warp=camber)
    v.box('white', (0, -.32, 1.931), (1.46, 1.12, .016), .006, 2, cuts=(4, 4, 1), warp=lambda p: Vector((p.x, p.y, p.z+.020*(1-(p.x/.84)**2)*(1-(p.y/.70)**4))))
    for x in (-.52, -.26, .26, .52):
        v.box('white', (x, -.30, 1.948-.018*(x/.84)**2-.004), (.055, .92, .020), .009, 2, cuts=(1, 5, 1), density=1., warp=lambda p: Vector((p.x, p.y, p.z-.018*(p.y/.70)**4)))
    v.frame('black', slab(-.842, .842, -.997, .352, .117, 6), slab(-.822, .822, -.977, .332, .10, 6), 1.850, 1.862, 'z', density=.6)
    v.box('lining', (0, -.32, 1.851), (1.52, 1.18, .012), .004, 1, density=.6, hide=[Z])
    for s in SIDES:
        v.box('dark', (s*.62, .325, 1.892), (.15, .07, .042), .010, 2, density=.8, twin='roof lamp foot')
        v.box('amber', (s*.62, .357, 1.892), (.125, .030, .030), .010, 2, density=1.2, twin='roof lamp')
    # Work lamp to the rear, with its cable.
    v.box('black', (-.42, -1.005, 1.955), (.03, .05, .06), .005, 1, density=.6)
    v.box('dark', (-.42, -1.045, 1.992), (.16, .055, .085), .012, 2)
    v.box('clear', (-.42, -1.075, 1.992), (.142, .008, .067), .003, 1, density=1.4)
    for i in range(6):
        v.box('dark', (-.49+.028*i, -1.018, 1.992), (.004, .02, .07), density=.4, twin='lamp fin')
    v.tube('dark', [(-.42, -1.02, 1.965), (-.36, -.97, 1.945), (-.30, -.90, 1.952), (-.06, -.55, 1.968), (-.02, -.46, 1.968)], .005, 6, .05, density=.6)
    # Foot and cover of the beacon.
    v.lathe('beacon', [(.073, 0), (.076, .012), (.072, .085), (.058, .112), (.030, .124), (0, .126)], (0, -.42, 1.985), Z, 28)
    v.lathe('dark', [(.079, -.004), (.079, .012), (.073, .014)], (0, -.42, 1.985), Z, 20, .7)
    v.lathe('black', [(.092, .0), (.092, .012), (.075, .020), (.070, .038), (0, .038)], (0, -.42, 1.947), Z, 24)


def post(v, a, b, wide, deep):
    a, b = Vector(a), Vector(b)
    way = (b-a)
    place = Matrix.Translation((a+b)/2)@Z.rotation_difference(way).to_matrix().to_4x4()
    v.box('white', (0, 0, 0), (wide, deep, way.length), .009, 2, place=place)


def window(v, corners, thick, name='side'):
    """Glass in a rubber seal. Corners run round the opening."""
    c = [Vector(p) for p in corners]
    middle = sum(c, Vector())/4
    line = []
    for a, b, d in zip(c[-1:]+c[:-1], c, c[1:]+c[:1]):
        arcs = rounded([a, b, d], .035, 3)[1:-1]
        line += arcs
    line.append(line[0])
    seal = [p+(middle-p).normalized()*.006 for p in line]
    v.tube('rubber', seal, thick*.72, 6, caps=False, density=.8)
    v.pane(corners, name)


def wiper(v, s, low, high):
    def on(x, t, off=0.):
        """A place on the windscreen, off its face."""
        slope = Vector((0, high[0]-low[0], high[1]-low[1]))
        n = Vector((0, slope.z, -slope.y)).normalized()
        return Vector((x, low[0], low[1]))+slope*t+n*off
    foot = on(s*.46, -.02, .012)
    v.lathe('dark', [(.020, 0), (.020, .020), (.013, .030), (0, .030)], foot, Vector((0, 1, .3)), 14, 1., 'wiper pivot')
    tip = on(s*.20, .34, .030)
    v.tube('dark', [foot+Vector((0, .028, .008)), foot.lerp(tip, .35)+Vector((0, .016, .004)), tip], .0055, 8, .03, density=1.)
    a, b = on(s*.30, .56, .020), on(s*.10, .10, .020)
    v.tube('dark', [a, b], .005, 6)
    a2, b2 = on(s*.30, .56, .009), on(s*.10, .10, .009)
    v.tube('rubber', [a2, b2], .004, 5)


def mirror(v, s):
    foot = Vector((s*.80, .40, 1.20))
    v.box('black', foot, (.02, .06, .07), .005, 1, density=.8)
    head = Vector((s*.985, .50, 1.46))
    v.tube('black', [foot, foot+Vector((s*.09, .08, .02)), head+Vector((s*.0, .02, -.17)), head+Vector((0, .02, .17))], .0085, 8, .05)
    turn = Matrix.Translation(head)@Matrix.Rotation(s*.22, 4, 'Z')
    v.box('dark', (0, .010, 0), (.175, .040, .27), .018, 3, place=turn)
    v.box('mirror', (0, -.011, 0), (.158, .004, .252), .0015, 1, place=turn, density=1.2)
    for z in (-.09, .09):
        v.box('zinc', (0, .034, z), (.05, .014, .02), .003, 1, place=turn, density=.6, twin='mirror clamp')


def interior(v):
    # Dashboard with a binnacle in front of the driver.
    v.prism('plastic', fillet([(.325, .86), (.325, 1.075), (.185, 1.050), (.150, .985), (.195, .93)], [.0, .0, .02, .03, .02], 3), -.74, .74, r=.006, n=1)
    hood = fillet([(.24, 1.02), (.27, 1.115), (.13, 1.125), (.115, 1.105), (.165, .99)], [0, .02, .01, 0, 0], 3)
    v.prism('plastic', hood, HIP.x-.17, HIP.x+.17, r=.010, n=2)
    face = turned((HIP.x, .1425, 1.048), .42)
    v.box('dark', (0, 0, 0), (.30, .012, .105), .003, 1, place=face, density=1.5)
    normal = face.to_3x3()@(-Y)
    up = face.to_3x3()@Z
    v.print('gauges', face@Vector((0, -.006, 0)), X, up, (.29, .097), .006, glow=.0)
    for x in (-.085, .0, .085):
        v.lathe('chrome', [(.041, 0), (.041, .005), (.036, .006), (.0355, .002)], face@Vector((x, -.006, 0)), normal, 24, .8, 'gauge ring')
    # Switches, key, warning plate and a vent on the passenger's side.
    slope = turned((0, .165, 1.012), .62)
    for i in range(5):
        v.box('dark', (.02+i*.034, -.004, 0), (.022, .012, .034), .003, 1, place=slope, density=1.2, twin='rocker')
    v.lathe('chrome', [(.013, 0), (.013, .008), (0, .008)], slope@Vector((-.105, 0, 0)), slope.to_3x3()@-Y, 12)
    v.box('steel', (0, -.022, -.004), (.004, .026, .020), .001, 1, place=slope@Matrix.Translation((-.105, 0, 0)), density=1.)
    v.lathe('red', [(.012, 0), (.012, .012), (.019, .016), (.019, .024), (0, .027)], slope@Vector((.21, 0, 0)), slope.to_3x3()@-Y, 16)
    for i in range(2):
        v.lathe('dark', [(.045, 0), (.045, .006), (.034, .008), (.030, .001), (0, .001)], slope@Vector((.36+i*.16, .003, .0)), slope.to_3x3()@-Y, 20, .9, 'vent')
    v.plate('plate_controls', slope@Vector((.10, -.003, -.048)), X, slope.to_3x3()@Z, (.20, .026))
    # Column, stalks and pedals.
    head, foot = STEER, Vector((HIP.x, .235, .60))
    way = (foot-head).normalized()
    v.tube('dark', [head+way*.025, head+way*.26], .030, 14)
    v.tube('dark', [head+way*.24, foot], .020, 10, density=.7)
    v.tube('dark', [head+way*.07, head+way*.07+Vector((.13, .01, .03))], .0045, 6)
    v.lathe('dark', [(.009, 0), (.011, .014), (.007, .03), (0, .031)], head+way*.07+Vector((.12, .01, .028)), Vector((.13, .01, .03)), 10)
    v.tube('dark', [head+way*.07, head+way*.07+Vector((-.12, .01, .02))], .0045, 6)
    for x, wide, high in ((-.10, .085, .062), (.035, .085, .062), (.155, .055, .135)):
        spot = Vector((HIP.x+x, .185, .605))
        pad = turned(spot, -.65)
        v.box('rubber', (0, 0, 0), (wide, .012, high), .005, 2, place=pad, density=1.2)
        for i in range(4):
            v.box('rubber', (0, -.008, -high*.36+i*high*.24), (wide*.86, .006, .006), density=.8, place=pad, twin=f'pad rib {wide}')
        v.tube('steel', [spot+Vector((0, .008, 0)), spot+Vector((0, .09, .055)), spot+Vector((0, .135, .19))], .008, 6, .03, density=.6)
        v.spot('wear', spot, .06, 1.2)
    # Lever for the direction on the right, hand brake on the left of the column.
    v.box('black', (-.02, -.08, .56), (.10, .20, .10), .02, 2, density=.8)
    v.tube('steel', [(-.02, -.06, .60), (-.02, -.055, .70), (-.03, -.10, .86)], .007, 8, .05)
    v.lathe('dark', [(0, -.024), (.016, -.020), (.024, 0), (.019, .018), (0, .025)], (-.03, -.10, .875), Z, 14)
    v.lathe('rubber', [(.040, 0), (.032, .012), (.034, .018), (.024, .030), (.026, .036), (.012, .052)], (-.02, -.062, .608), Z, 12)
    v.tube('steel', [(-.62, .02, .54), (-.62, -.02, .72)], .009, 8)
    v.tube('grip', [(-.62, -.02, .72), (-.62, -.045, .83)], .014, 10)
    for x in (HIP.x, -HIP.x):
        seat(v, x)
    # Between the seats: a tray with odds and ends. On the rear wall: extinguisher and harness.
    v.box('plastic', (0, -.56, .60), (.13, .40, .17), .015, 2, density=.7)
    v.lathe('cup', [(.034, 0), (.040, .10), (.041, .104), (.037, .104), (.034, .02), (0, .02)], (0, -.45, .686), Z, 18)
    v.box('paper', (.0, -.62, .692), (.10, .145, .012), .003, 1)
    v.box('zinc', (0, -.555, .700), (.05, .012, .010), .002, 1, density=.8)
    v.lathe('red', [(0, 0), (.050, .003), (.054, .02), (.054, .26), (.040, .295), (.018, .305), (.018, .325), (0, .325)], (.02, -.865, .79), Z, 20)
    v.box('dark', (.02, -.865, 1.135), (.03, .09, .03), .006, 1)
    v.tube('dark', [(.035, -.835, 1.12), (.075, -.82, 1.05), (.075, -.82, .90)], .008, 8, .03)
    v.box('black', (.02, -.918, .93), (.12, .012, .20), .003, 1, density=.6)
    v.plate('extinguisher', (.02, -.8108, .93), -X, Z, (.062, .085), .0008)
    v.tube('dark', [(.60, -.90, 1.13), (.60, -.90, 1.80), (.30, -.86, 1.838), (-.30, -.80, 1.838)], .007, 6, .04, density=.6)
    # Sun visor and a dome lamp.
    v.box('plastic', (HIP.x, .165, 1.80), (.46, .012, .11), .005, 1, place=turned((0, 0, 0), 0), density=.7)
    v.box('clear', (0, -.40, 1.838), (.10, .16, .018), .006, 2, density=.8)


def seat(v, x):
    at = Matrix.Translation((x, 0, 0))
    # Sprung base with bellows, pan, cushion and back with bolsters.
    v.box('black', (0, -.57, .535), (.36, .36, .03), .004, 1, place=at, density=.6)
    for i in range(3):
        v.box('rubber', (0, -.57, .575+i*.040), (.32-.012*(i % 2), .32, .036), .015, 2, place=at, density=.6)
    v.box('black', (0, -.57, .705), (.42, .44, .03), .008, 1, place=at, density=.6)
    def dish(p):
        u, w = p.x/.24, p.y/.23
        if p.z > 0:
            p.z += .016*abs(u)**3-.018*(1-u*u)*max(0, 1-w*w)+.010*max(0, w)
            p.z -= .010*max(0, w-.6)/.4
        return p
    v.box('vinyl', (0, -.545, .762), (.48, .46, .088), .036, 3, cuts=(4, 4, 1), warp=dish, place=at)
    v.frame('piping', slab(-.232, .232, -.765, -.325, .05, 4), slab(-.226, .226, -.759, -.331, .045, 4), .770, .776, 'z', place=at, density=.6)
    def back(p):
        u = p.x/.22
        if p.y > 0:
            p.y += .020*abs(u)**3-.012*(1-u*u)
        return p
    lean = at@turned((0, -.785, 1.03), .18)
    v.box('vinyl', (0, 0, 0), (.44, .085, .50), .034, 3, cuts=(4, 1, 2), warp=back, place=lean)
    v.box('plastic', (0, -.050, -.01), (.40, .02, .44), .008, 1, place=lean, density=.6)
    v.box('vinyl', (0, -.005, .318), (.24, .07, .115), .030, 3, place=lean)
    for s in SIDES:
        v.tube('steel', [(s*.06, -.005, .23), (s*.06, -.005, .29)], .007, 8, place=lean, density=.6)
    # Lap belt.
    for s in SIDES:
        line = [(s*.235, -.70, .73), (s*.225, -.66, .828), (s*.12, -.58, .816), (s*.02, -.50, .806)]
        belt(v, line, at)
        v.box('dark', (s*.245, -.70, .74), (.018, .05, .08), .005, 1, place=at, density=.7)
    v.box('red', (.028, -.497, .815), (.05, .07, .020), .005, 1, place=at@Matrix.Rotation(.3, 4, 'Z')@Matrix.Translation((-.14, .02, 0)))
    v.tube('steel', [(.262, -.78, .74), (.268, -.60, .76)], .008, 8, place=at, density=.7)


def belt(v, line, place, wide=.046):
    p = rounded([Vector(q) for q in line], .05, 4)
    verts, faces, uv, far = [], [], {}, 0
    for i, a in enumerate(p):
        lift = Vector((0, 0, .003))
        verts += [a+Vector((0, wide/2, 0))+lift, a-Vector((0, wide/2, 0))+lift, a-Vector((0, wide/2, 0))-lift, a+Vector((0, wide/2, 0))-lift]
        if i:
            step = (a-p[i-1]).length
            for k, u in enumerate((0, wide, wide+.006, 2*wide+.006)):
                j = (k+1) % 4
                w = (wide, .006)[k % 2]
                uv[len(faces)] = [(u, far), (u+w, far), (u+w, far+step), (u, far+step)]
                faces.append([4*i-4+k, 4*i-4+j, 4*i+j, 4*i+k])
            far += step
    v.add(verts, faces, [uv], 'webbing', 1., None, place)


def steering_wheel(v):
    ring = [Vector((.19*cos(tau*k/40), .19*sin(tau*k/40), 0)) for k in range(41)]
    ring[-1] = ring[0].copy()
    v.tube('grip', ring, .0135, 10, caps=False)
    for a in (pi*.5+pi, pi*.06, pi*.94):
        d = Vector((cos(a), sin(a), 0))
        v.tube('dark', [d*.03+Vector((0, 0, -.018)), d*.12+Vector((0, 0, -.014)), d*.186], .009, 8, .05)
    v.lathe('dark', [(.030, -.045), (.040, -.028), (.048, -.012), (.044, .004), (.030, .010), (0, .012)], (0, 0, 0), Z, 24)
    # A knob to steer with one hand.
    k = Vector((-.165, .095, 0))
    v.lathe('dark', [(.008, .0), (.008, .022), (.021, .030), (.024, .042), (.018, .056), (0, .060)], k, Z, 14)


def beacon(v):
    """What turns under the amber cover: a lamp in a half mirror."""
    v.lathe('dark', [(.030, 0), (.030, .012), (.012, .016), (0, .016)], (0, 0, 0), Z, 16, .7)
    v.box('mirror', (0, -.016, .058), (.058, .003, .070), .001, 1, density=.8)
    for s in SIDES:
        v.box('mirror', (s*.031, -.003, .058), (.003, .030, .070), .001, 1, density=.8, place=turned((0, 0, 0), s*-.35, 'Z'))
    v.tube('bulb', [(0, .006, .030), (0, .006, .088)], .017, 10)


def antenna(v):
    v.lathe('dark', [(.024, 0), (.022, .012), (.012, .022), (.011, .040), (.005, .046)], (0, 0, 0), Z, 14)
    v.tube('dark', [(0, 0, .04), (0, 0, .10)], .0042, 6)
    v.tube('dark', [(0, 0, .10), (0, 0, .62)], .0026, 5, taper=.0012, density=.6)
    v.lathe('dark', [(0, -.003), (.0035, 0), (0, .004)], (0, 0, .62), Z, 6, .5)


def deck(v):
    # Chequer plate between the wings, box, ballast, hose reel and the exhaust.
    v.box('chequer', (0, -1.255, .762), (.935, .60, .020), .002, 1)
    v.box('yellow', (0, -1.565, .70), (.95, .022, .18), .005, 1, density=.8)
    for x in (-.40, .40):
        for y in (-1.0, -1.5):
            v.bolt((x, y, .772), Z, .009)
    # Tool box with a lid, hasp and padlock.
    v.box('grey', (-.21, -1.14, .885), (.46, .29, .22), .010, 2)
    v.box('grey', (-.21, -1.14, 1.005), (.48, .31, .030), .010, 2)
    v.box('zinc', (-.21, -1.300, .975), (.045, .008, .075), .003, 1)
    v.lathe('brass', [(.017, -.009), (.020, -.006), (.020, .006), (.017, .009), (0, .009)], (-.21, -1.312, .925), Y, 14, 1.)
    v.tube('zinc', [(-.222, -1.312, .935), (-.222, -1.312, .962), (-.198, -1.312, .962), (-.198, -1.312, .935)], .003, 6, .01)
    for x in (-.36, -.06):
        v.tube('zinc', [(x-.045, -.985, .992), (x+.045, -.985, .992)], .007, 8, density=.6, twin='box hinge')
    v.tube('zinc', [(-.445, -1.18, .90), (-.475, -1.18, .90), (-.475, -1.09, .90), (-.445, -1.09, .90)], .005, 6, .012)
    # A coiled air hose and a cable on the right.
    coil = []
    for i in range(81):
        a = tau*i/16
        r = .125+.012*sin(i*.7)*.4
        coil.append((.24+r*cos(a), -1.36+r*.92*sin(a), .787+.0205*i/16+.003*sin(a*3)))
    v.tube('hose', coil+[(.40, -1.50, .80), (.44, -1.40, .785)], .0105, 6, density=.8)
    v.lathe('brass', [(.010, 0), (.014, .006), (.014, .028), (.009, .034), (.009, .05), (0, .05)], (.44, -1.40, .785), Vector((.2, 1, 0)), 10)
    # Straps of the ballast weights at the tail.
    for x in (-.30, -.10):
        v.box('cast', (x, -1.475, .815), (.185, .125, .085), .010, 2, twin='weight')
        v.tube('cast', [(x-.045, -1.475, .855), (x-.045, -1.475, .885), (x+.045, -1.475, .885), (x+.045, -1.475, .855)], .008, 8, .015, twin='weight handle')
    # Exhaust up the right rear post, with a guard and a flap.
    x, y = .665, -1.045
    v.tube('black', [(x, -1.10, .775), (x, y, .80), (x, y, 1.92)], .026, 14, .05)
    v.lathe('rust', [(.050, 0), (.058, .012), (.058, .40), (.050, .412), (.028, .42)], (x, y, .92), Z, 20)
    for z in (.98, 1.27):
        v.tube('zinc', [Vector((x+.060*cos(tau*k/16), y+.060*sin(tau*k/16), z)) for k in range(17)], .0035, 5, caps=False, density=.5)
        v.box('zinc', (x+.0, y+.075, z), (.03, .04, .02), .002, 1, density=.6)
    v.tube('rust', [(x, y, 1.90), (x, y, 2.03), (x, y-.07, 2.10)], .027, 14, .05, caps=False)
    v.tube('dark', [(x, y-.055, 2.085), (x, y-.071, 2.101)], .0225, 14, density=.6)
    v.spot('soot', (x, y-.08, 2.10), .16, 1.)


def tail(v):
    y = -1.576
    v.box('yellow', (0, y+.004, .545), (1.66, .024, .33), .006, 1)
    # Bumper of folded plate with rubber blocks.
    plan = [(-.868, -1.50), (-.868, -1.61), (-.80, -1.668), (.80, -1.668), (.868, -1.61), (.868, -1.50)]
    v.sheet('hazard', fillet_line(plan, .05), .020, .275, .435, 'z', r=.005, n=1)
    for s in SIDES:
        v.prism('rubber', [(-1.678, .315), (-1.716, .325), (-1.726, .355), (-1.716, .385), (-1.678, .395)], *sorted((s*.46, s*.78)), r=.006, n=1)
        for x in (.53, .71):
            v.lathe('dark', [(.0165, 0), (.0165, .003), (.011, .003), (.010, -.004), (0, -.004)], (s*x, -1.725, .355), -Y, 12, .6, 'pad bolt')
        # Lamp cluster: stop, turn and reverse, each its own lens.
        v.box('dark', (s*.635, y-.014, .625), (.34, .020, .105), .008, 2, twin='cluster')
        for k, m in enumerate(('stop', 'amber', 'reverse')):
            v.box(m, (s*(.735-k*.10), y-.030, .625), (.088, .020, .084), .008, 2, density=1.2, twin='tail lens '+m)
        v.box('reflector', (s*.635, y-.012, .530), (.12, .008, .040), .003, 1, density=1.2, twin='tail reflector')
        v.box('black', (s*.40, -1.60, .37), (.05, .14, .11), .006, 1, density=.5)
    # Socket for the lamps of a trailer, hose couplings and number plate.
    v.box('dark', (.30, y-.03, .52), (.075, .05, .075), .010, 2)
    v.tube('dark', [(.30, y-.05, .485), (.30, y-.06, .42), (.24, y-.03, .36), (.17, y+.03, .36)], .008, 8, .04)
    hitch(v, -1.675, -1, .355)
    v.spot('wear', (0, -1.72, .36), .24, 1.)


def marks(v):
    """Stencils and signs."""
    for s in SIDES:
        right = Y*s
        v.print('stencil_sfo', (s*.442, .935, .985), right, Z, (.30, .052), .03, only='yellow')
        v.print('stencil_psi', (s*.852, AXLE, .740), right, Z, (.25, .042), .02, only='yellow')
        v.print('stencil_psi', (s*.852, -AXLE, .732), right, Z, (.25, .042), .02, only='yellow')
        v.print('stencil_tow', (s*.815, -.760, .955), right, Z, (.245, .080), .03, only='yellow')
        v.print('tape', (s*.815, -.775, .82), right, Z, (.33, .05), .03, only='yellow')
        v.plate('no_riders', (s*.8155, -.70, 1.085), right, Z, (.10, .050))
    for s in SIDES:
        v.print('grit', (s*.665, .98, .80), Y*s, -X*s, (.70, .24), .03, only='yellow')
        v.print('grit', (s*.68, -1.27, .78), Y*s, -X*s, (.36, .22), .03, only='yellow')
    v.print('roof', (0, .10, 1.95), X, Y, (.62, .30), .06, only='white')
    v.print('stencil_tow', (0, -1.577, .615), X, Z, (.36, .10), .02, only='yellow')
    v.print('drawbar', (0, -1.577, .487), X, Z, (.26, .030), .02, only='yellow')
    v.plate('maker', (-.8455, .43, .965), -Y, Z, (.10, .06), .001)
    v.plate('capacity', (.21, -1.5775, .70), X, Z, (.16, .055))
    v.plate('fuel', (-.8015, .12, .43), -Y, Z, (.12, .05), .001)
    v.plate('battery', (.8125, .10, .43), Y, Z, (.13, .055), .001)
    v.plate('hot', (.665, -1.1035, 1.13), X, Z, (.05, .10), .0005)
    v.spot('grease', (0, .378, 1.055), .5, .35)

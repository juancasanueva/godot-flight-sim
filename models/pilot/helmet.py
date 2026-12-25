"""Helmet, visor and oxygen mask round the scanned head. Pilot space; the head looks along +Y."""
from math import atan2, cos, degrees, pi, radians, sin

import numpy as np
from mathutils import Matrix, Vector

from gear import facing, slide
from kit import Ground, catmull, ease

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
CENTRE = Vector((0, .046, .378))
POLE = Vector((0, -.30, 1)).normalized()
# Edge of the shell round the face and the neck: angle from the front and height angle, right side.
RIM = [(0, 27), (22, 26.5), (42, 22), (57, 10), (65, -8), (69, -28), (76, -46), (92, -57), (115, -57), (145, -50), (165, -46), (180, -45)]


def way(turn, height):
    a, b = radians(turn), radians(height)
    return Vector((sin(a)*cos(b), cos(a)*cos(b), sin(b)))


def radius(d):
    """Distance of the shell from the centre: a rounded box, fuller over the ears."""
    side, deep, high = .1085, .121+.0125*float(ease(d.y, -.6, .7)), (.1150 if d.z > 0 else .140)
    p = 2.35
    r = ((abs(d.x)/side)**p+(abs(d.y)/deep)**p+(abs(d.z)/high)**p)**(-1/p)
    ear = Vector((1 if d.x > 0 else -1, -.12, -.30)).normalized()
    # The brow stands out over the visor.
    turn, height = atan2(abs(d.x), d.y), atan2(d.z, (d.x**2+d.y**2)**.5)
    brow = float(ease(-turn, -1.35, -.75))*np.exp(-((height-.44+.10*turn**2)/.24)**2)
    return r+.0065*np.exp(-(d.angle(ear)/.42)**2)+.0095*brow


def slerp(a, b, t):
    angle = a.angle(b)
    return (a*sin((1-t)*angle)+b*sin(t*angle))/sin(angle)


def rim(count):
    """Directions along the whole edge, evenly spaced, starting at the brow."""
    half = catmull([(*r, 0) for r in RIM], 4)
    line = [way(p.x, p.y) for p in half]
    line += [Vector((-d.x, d.y, d.z)) for d in reversed(line[1:-1])]
    p = np.array([*line, line[0]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, s[-1], count, endpoint=False)
    return [Vector(q).normalized() for q in np.stack([np.interp(at, s, p[:, i]) for i in range(3)], 1)]


def inside(point):
    """Whether something of the head lies under the shell, well away from its edge."""
    d = Vector(point)-CENTRE
    angle, height = abs(degrees(atan2(d.x, d.y))), degrees(atan2(d.z, (d.x**2+d.y**2)**.5))
    edge = np.interp(angle, [r[0] for r in RIM], [r[1] for r in RIM])
    return height > edge+9


def shell(kit):
    edge = rim(96)
    n, rows = len(edge), 22
    points, ys = [], np.linspace(.02, 1, rows)
    for d in edge:
        points.append([CENTRE+(q := slerp(POLE, d, t))*radius(q) for t in ys])
    # Azimuthal island: the crown in its middle.
    verts = [p for row in points for p in row]+[CENTRE+POLE*radius(POLE)]
    flat = []
    for i, d in enumerate(edge):
        side = (d-POLE*d.dot(POLE)).normalized()
        a = atan2(side.dot(X), side.dot(Y))
        far = np.concatenate([[(points[i][0]-verts[-1]).length], np.linalg.norm(np.diff(np.array(points[i]), axis=0), axis=1)]).cumsum()
        flat.append([(sin(a)*r*.93, cos(a)*r*.93) for r in far])
    faces, island = [], {}
    for i in range(n):
        k = (i+1) % n
        faces.append([n*rows, i*rows, k*rows])
        island[len(faces)-1] = [(0, 0), flat[i][0], flat[k][0]]
        for j in range(rows-1):
            faces.append([i*rows+j, i*rows+j+1, k*rows+j+1, k*rows+j])
            island[len(faces)-1] = [flat[i][j], flat[i][j+1], flat[k][j+1], flat[k][j]]
    kit.add(verts, faces, [island], 'shell', away=CENTRE)
    ground = Ground(verts, faces)
    # Inside: foam and leather, seen round the face and from below.
    inner = []
    for d in edge:
        row = []
        for t, deep in ((1, .0030), (.985, .0085), (.93, .0135), (.84, .0150), (.72, .0150)):
            q = slerp(POLE, d, t)
            row.append(CENTRE+q*(radius(q)-deep))
        inner.append(row)
    m = len(inner[0])
    verts = [p for row in inner for p in row]
    faces, island = [], {}
    along = np.concatenate([[0], np.cumsum([(inner[(i+1) % n][0]-inner[i][0]).length for i in range(n)])])
    down = np.concatenate([[0], np.cumsum([(inner[0][j+1]-inner[0][j]).length for j in range(m-1)])])
    for i in range(n):
        k = (i+1) % n
        for j in range(m-1):
            island[len(faces)] = [(along[i], down[j]), (along[i], down[j+1]), (along[i+1], down[j+1]), (along[i+1], down[j])]
            faces.append([i*m+j, i*m+j+1, k*m+j+1, k*m+j])
    kit.add(verts, faces, [island], 'liner', density=.6, away=CENTRE)
    kit.turned.add(kit.parts) # Seen from within.
    # Rolled edge.
    line = [CENTRE+d*(radius(d)-.0016) for d in edge]
    kit.tube('roll', line+[line[0]], .0062, 10, caps=False)
    # Subdued marks: the squadron's jet on both sides, name and number behind.
    for picture, turn, height, size in (('emblem', 122, 27, (.046, .046)), ('emblem', -122, 27, (.046, .046)), ('call', 180, 20, (.086, .022)), ('number', 180, -6, (.054, .036))):
        d = way(turn, height)
        right = Z.cross(d).normalized()
        kit.print(picture, CENTRE+d*radius(d), right, d.cross(right), size, .03, only='shell')
    return ground


PANE = 45, 19 # Columns and rows of the visor.


def across(vertex):
    """Where a point of the visor lies between its sides and between its edges, 0 to 1."""
    i, j = divmod(vertex, PANE[1])
    return i/(PANE[0]-1), j/(PANE[1]-1)


def visor(kit, ground):
    """The mirrored pane is returned as faces of its own, tucked under the brow; mounts and straps join the kit."""
    wide, (n, m) = 76, PANE
    top = lambda a: np.interp(abs(a), [0, 22, 42, 57, 65, wide], [33, 32.5, 28, 17, 4, -2])
    low = lambda a: np.interp(abs(a), [0, 7, 14, 22, 34, 48, 60, 70, wide], [-10.5, -11.5, -15.5, -22, -27.5, -29.5, -27, -19, -12])
    rows = []
    for i in range(n):
        rows.append([])
        for j in range(m):
            a, v = wide*(2*i/(n-1)-1), j/(m-1)
            height = low(a)+(top(a)-low(a))*v
            d = way(a, height)
            # Nearly a ball in front of the eyes; it slips under the shell above and at the sides.
            ball = .1455-.026*float(ease(abs(a), 30, 80))-.0165*float(ease(height, 2, 36))
            rows[-1].append(CENTRE+d*ball)
    verts = [p for row in rows for p in row]
    faces = [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1)]
    if (verts[m]-verts[0]).cross(verts[1]-verts[0]).dot(verts[0]-CENTRE) < 0:
        faces = [f[::-1] for f in faces]
    kit.tube('trim', [rows[i][0] for i in range(n)], .0017, 8)
    for s in (1, -1):
        # Wide strap from a catch over the edge to a plate at the back, with a buckle.
        spots = [(s*a, 5-.075*(a-60)) for a in range(60, 122, 10)]
        band = kit.strip('strap', ground, [(CENTRE+way(*q)*.10, way(*q)) for q in spots], .024, .0022, lift=.0045, taut=8, onto=False)
        kit.strip('strap', ground, [(CENTRE+way(*q)*.10, way(*q)) for q in spots[1:4]], .021, .0018, lift=.0068, taut=8, onto=False)
        p, along, out = band(.04)
        with kit.rigid():
            kit.box('plastic', (0, -.002, -.001), (.030, .020, .0120), .0030, place=kit.set(p, along, out), density=1.4)
            kit.box('plastic', (0, -.002, .0062), (.018, .011, .0030), .0010, place=kit.set(p, along, out), density=1.4)
        slide(kit, band(.36), .024, 'black metal')
        p, along, out = band(.96)
        with kit.rigid():
            kit.box('plastic', (0, 0, .0005), (.031, .026, .0060), .0024, place=kit.set(p, along, out), density=1.4)
            kit.lathe('steel', [(.0062, .003), (.0062, .0046), (.0050, .0056), (.0032, .0050), (0, .0048)], axis=Z, n=18, place=facing(p, out), density=1.4)
        # Pads on the crown where covers are stuck on.
        d = way(s*40, 60)
        with kit.rigid():
            kit.box('plastic', (0, 0, .0016), (.0125, .036, .0050), .0018, place=kit.set(CENTRE+d*ground.hit(CENTRE, d), way(s*40, 90)-d, d), density=1.3)
    return verts, faces


OUTLINE = [(0, .055), (.0135, .050), (.0235, .035), (.0365, .016), (.0445, -.004), (.0460, -.021), (.0400, -.038), (.0245, -.049), (0, -.053)]
SEAT = Vector((0, .110, .307)) # Behind the lips.
TILT = Vector((0, cos(radians(9)), -sin(radians(9))))
RISE = Vector((0, sin(radians(9)), cos(radians(9))))


def mask(kit, head, shell_, end, coming):
    """Rubber face piece, hard cover, valves, bayonets and the hose to the harness (end, coming)."""
    half = catmull([(*p, 0) for p in OUTLINE], .004)
    ring = [(p.x, p.y) for p in half]+[(-p.x, p.y) for p in reversed(half[1:-1])]
    n = len(ring)
    touch = []
    for x, h in ring:
        hit = head.hit(SEAT+X*x+RISE*h, TILT, .16, .10)
        touch.append(np.nan if hit is None else hit)
    touch = np.array(touch)
    touch = np.where(np.isnan(touch), np.nanmin(touch), touch)
    for _ in range(6):
        touch = np.maximum((np.roll(touch, 1)+2*touch+np.roll(touch, -1))/4, touch-.002)
    front = lambda h: float(np.interp(h, [-.053, -.042, -.024, 0, .020, .040, .056], [.074, .086, .094, .093, .086, .074, .063]))
    def skin(q, k, lift=0.):
        x, h = ring[k]
        reach = touch[k]+.0005
        full = front(h*q)
        s = max(1-q**3.4, 0)**(1/2.1)
        return SEAT+X*x*q+RISE*(h*q)+TILT*(reach+(full-reach)*s+lift*s)
    def loft(finish, qs, lift, density=1., back=0.):
        verts = [skin(q, k, lift if i else lift-back) for i, q in enumerate(qs) for k in range(n)]
        faces, island = [], {}
        for i in range(len(qs)-1):
            for k in range(n):
                j = (k+1) % n
                f = [i*n+k, i*n+j, (i+1)*n+j, (i+1)*n+k]
                faces.append(f)
        faces.append([(len(qs)-1)*n+k for k in range(n)])
        # From the front the piece spreads out flat, its sides folded down.
        far = [0.]
        for i in range(len(qs)-1, 0, -1):
            far.append(far[-1]+np.mean([(verts[i*n+k]-verts[(i-1)*n+k]).length for k in range(n)]))
        far = far[::-1]
        size = [Vector((*ring[k], 0)).normalized() for k in range(n)]
        flat = [[(ring[k][0]*qs[-1]+size[k].x*far[i], ring[k][1]*qs[-1]+size[k].y*far[i]) for k in range(n)] for i in range(len(qs))]
        for f in range(len(faces)-1):
            i, k = divmod(f, n)
            j = (k+1) % n
            island[f] = [flat[i][k], flat[i][j], flat[i+1][j], flat[i+1][k]]
        island[len(faces)-1] = [flat[-1][k] for k in range(n)]
        kit.add(verts, faces, [island], finish, density, away=SEAT)
    # The dark lip of the face piece turns outwards on the skin; the hard shell covers the rest.
    loft('face piece', [1.10, 1.07, 1.02, 1.0, .985, .965, .94], .001, 1.3)
    loft('cover', [.990, .985, .965, .92, .86, .78, .68, .56, .42, .28], .0040, 1.3, .0050)
    cover = Ground([skin(q, k, .0040) for q in (.965, .92, .86, .78, .68, .56, .42, .28) for k in range(n)],
        [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(7) for k in range(n)]+[tuple(7*n+k for k in range(n))])
    def on(x, h, out):
        """Place on the shell of the mask, seen along a way out."""
        inside = SEAT+X*x*.6+RISE*h+TILT*.060
        return inside+out*(cover.hit(inside, out, .12, .06) or 0)
    # Port of the hose: a black collar low in front.
    lead = (TILT*.62-RISE*.80).normalized()
    start = on(0, -.026, lead)
    with kit.rigid():
        turn = facing(start-lead*.004, lead)
        kit.lathe('plastic', [(.0215, 0), (.0215, .0060), (.0200, .0080), (.0186, .0084), (.0186, .0200), (.0200, .0214), (.0200, .0256), (.0180, .0270)], axis=Z, n=32, place=turn, density=1.4)
        for k in range(12):
            a = k*pi/6
            kit.box('plastic', (.0188*cos(a), .0188*sin(a), .0142), (.0024, .0044, .0090), .0006, place=turn, density=1.1)
        # A label, the vent of the valve above the port and the microphone's boss.
        up = (RISE*.25+TILT).normalized()
        turn = facing(on(0, .012, up)-up*.0015, up)
        kit.lathe('plastic', [(.0110, 0), (.0110, .0040), (.0098, .0054), (.0074, .0054), (.0066, .0042), (0, .0042)], axis=Z, n=26, place=turn, density=1.5)
    studs = {}
    for s in (1, -1):
        for name, x, h, out in (('high', .030, .010, Vector((s*.86, .50, .12))), ('low', .036, -.026, Vector((s*.90, .42, -.10)))):
            out = out.normalized()
            at = on(s*x, h, out)
            studs[s, name] = at, out
            with kit.rigid(): # Snap in a rubber ring.
                turn = facing(at, out)
                kit.lathe('plastic', [(.0098, -.003), (.0098, .0030), (.0086, .0044), (.0066, .0044)], axis=Z, n=26, place=turn, density=1.4)
                kit.lathe('steel', [(.0068, .0030), (.0068, .0052), (.0056, .0062), (.0038, .0060), (.0030, .0046), (0, .0046)], axis=Z, n=22, place=turn, density=1.6)
    kit.bending = lambda p: float(ease(-p.z, -.250, -.080))
    first = start+lead*.020
    line = [first, first+lead*.022, first+lead*.040+Vector((.004, .001, -.014)), Vector((.030, .222, .165)), end+coming*.055+Vector((-.003, .012, .004)), end+coming*.018, end+coming*.004]
    kit.hose('hose', line, .0168, .0030, .0084, 18)
    # Cord of microphone and phones, looped beside the hose.
    d = way(-96, -50)
    leave = CENTRE+d*(radius(d)-.004)
    cable = [leave, leave+Vector((-.004, .004, -.034)), Vector((-.066, .110, .243)), Vector((-.050, .150, .180)), Vector((-.040, .178, .110)), end+Vector((-.045, -.004, .010)), end+Vector((-.026, -.010, -.006))]
    kit.cord('cord', cable, .0028, 8, step=.009)
    kit.bending = None
    # The microphone's own lead runs back to the ear.
    at, out = studs[-1, 'low']
    d = way(-80, -48)
    leave = CENTRE+d*(radius(d)-.003)
    kit.cord('cord', [at-RISE*.010+out*.001, at-RISE*.022+out*.010-TILT*.006, at.lerp(leave, .55)+Vector((-.012, 0, -.026)), leave+Vector((-.003, .006, -.014)), leave], .0020, 7, step=.007)
    for s in (1, -1):
        # Bayonet: a silver lever on the shell holds the tongue of the mask's straps.
        d = way(s*85, -25)
        hold = CENTRE+d*(radius(d)+.0005)
        middle = studs[s, 'high'][0].lerp(studs[s, 'low'][0], .5)
        pull = (middle-hold).normalized()
        place = kit.set(hold, pull, d)
        with kit.rigid():
            kit.box('plastic', (0, .002, .0015), (.0300, .0420, .0060), .0026, place=place, density=1.4)
            kit.box('steel', (0, .004, .0062), (.0240, .0300, .0050), .0020, place=place, density=1.5)
            lever = place@Matrix.Translation((0, -.002, .0105))@Matrix.Rotation(s*radians(38), 4, 'Z')
            kit.box('alloy', (0, -.010, 0), (.0130, .0400, .0048), .0021, n=3, place=lever, density=1.5)
            kit.lathe('alloy', [(0, -.0026), (.0082, -.0026), (.0094, -.0012), (.0094, .0012), (.0082, .0026), (0, .0026)], at=(0, -.031, 0), axis=Z, n=22, place=lever, density=1.5)
            kit.lathe('steel', [(.0060, .002), (.0060, .0042), (.0048, .0050), (0, .0050)], at=(0, .004, 0), axis=Z, n=18, place=lever, density=1.5)
            kit.box('steel', (0, .032, .0058), (.0135, .030, .0026), .0008, place=place, density=1.4)
        near = hold+pull*.040+d*.0062
        for name in ('high', 'low'):
            at, out = studs[s, name]
            tape = kit.strip('strap', None, [(near, d), (near.lerp(at, .5)+(d+out).normalized()*.004, (d+out).normalized()), (at+out*.0012, out), (at+out*.0006-pull*-.010, out)], .0165, .0020, taut=0)
            if name == 'low':
                slide(kit, tape(.34), .0165, 'black metal')
        # Chin strap, seen from below.
    d = [way(s*88, -53) for s in (1, 0, -1) if s]
    ends = [CENTRE+q*(radius(q)-.006) for q in d]
    chin = Vector((0, .108, .238))
    kit.strip('strap', None, [(ends[0], Vector((.6, 0, -1))), (ends[0].lerp(chin, .6)+Vector((.012, 0, -.004)), Vector((.4, .1, -1))), (chin, -Z),
        (ends[1].lerp(chin, .6)+Vector((-.012, 0, -.004)), Vector((-.4, .1, -1))), (ends[1], Vector((-.6, 0, -1)))], .016, .0018, taut=0)

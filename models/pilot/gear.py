"""What a pilot wears over the flight suit: G-suit, survival vest, flotation, harness, oxygen.

Drawn from the general arrangement of public pictures of such equipment; no maker is copied.
Everything is laid on the seated figure, so a change of the pose carries the gear along.
"""
from math import cos, pi, radians, sin, tau

from mathutils import Matrix, Vector

from kit import Both, Ground, ease

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
REGIONS = {'torso': ('Pelvis', 'Spine', 'Neck', 'Clavicle'), 'thigh R': ('R Thigh',), 'thigh L': ('L Thigh',),
    'calf R': ('R Calf',), 'calf L': ('L Calf',), 'arm R': ('R UpperArm', 'R Clavicle'), 'arm L': ('L UpperArm', 'L Clavicle')}


def grounds(still, cloth):
    """The surface of the clothes by the part of the body that moves it."""
    mesh = still.data
    names = [g.name for g in still.vertex_groups]
    owner = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.vertices]
    points = [v.co.copy() for v in mesh.vertices]
    out = {}
    for region, bones in REGIONS.items():
        faces = [tuple(p.vertices) for p in mesh.polygons if p.material_index == cloth
                 and any(sum(b in owner[i] for i in p.vertices)*2 > len(p.vertices) for b in bones)]
        out[region] = Ground(points, faces)
    return out


def build(kit, ground, joints):
    """joints: places of the bones in pilot space."""
    torso = ground['torso']
    lap = Both(torso, ground['thigh R'], ground['thigh L'])
    gsuit(kit, ground, joints)
    vest(kit, torso)
    harness(kit, torso, lap, ground, joints)
    oxygen(kit, torso, lap)
    badges(kit, ground, joints)
    kneeboard(kit, ground, joints)


# -- G-suit ----------------------------------------------------------------------------------

def gsuit(kit, ground, joints):
    """Bladders in tight cloth round belly, thighs and calves; the knees stay free."""
    for s, side in ((1, 'R '), (-1, 'L ')):
        hip, knee, foot = (joints[side+n] for n in ('Thigh', 'Calf', 'Foot'))
        thigh = ground['thigh '+side[0]]
        def leg(u, v, low=.24, high=.83):
            angle = u*tau
            # Cut away towards the groin and behind the knee.
            start = low-.02*cos(angle)
            return angle, start+(high-.05*cos(angle)-start)*v
        # A zip runs down the inner side: the seam of the wrap starts there.
        kit.wrap('g-suit', thigh, hip, knee, Vector((-s, 0, .25)), leg, (.54, .22), (44, 20), lift=.0055, rim=.006, smooth=14, closed=True,
            puff=lambda x, y, wide, tall: .0022*(sin_(x/wide*4*pi)**2)*ease(y, .01, .05)*ease(tall-y, .01, .05))
        axis = (knee-hip).normalized()
        # Pocket on top of the left thigh's outer side, its flap towards the hip.
        out = (Vector((s*.80, 0, 1))-axis*axis.dot(Vector((s*.80, 0, 1)))).normalized()
        if s > 0:
            at = hip.lerp(knee, .60)
            kit.panel('g-suit', thigh, at, out, -axis, (.098, .125), cells=(12, 14), lift=.003, rim=.006, smooth=24,
                puff=lambda x, y, wide, tall: .006*ease(inner(x, y, wide, tall), 0, .016))
            kit.panel('g-suit', thigh, at-axis*.044, out, -axis, (.104, .046), cells=(12, 6), lift=.0024, rim=.004, smooth=24)
        # The hose of the bladder shows as a ridge on the outer side.
        kit.strip('g-suit', thigh, [(hip.lerp(knee, t), Vector((s, 0, -.1))) for t in (.30, .5, .78)], .030, .0016, taut=6)
        calf = ground['calf '+side[0]]
        kit.wrap('g-suit', calf, knee, foot, Vector((-s, 0, .2)), lambda u, v: (u*tau, .20+.60*v), (.42, .20), (36, 16), lift=.005, rim=.006,
            smooth=12, closed=True, puff=lambda x, y, wide, tall: .0022*(sin_(x/wide*3*pi)**2)*ease(y, .01, .05)*ease(tall-y, .01, .05))
    # Belly.
    def belly(u, v):
        a = (u*2-1)*radians(100)
        return a, (.24+.10*abs(sin(a)))*(1-v)+.86*v
    kit.wrap('g-suit', ground['torso'], (0, .035, -.31), (0, .02, -.08), Y, belly, (.44, .17), (30, 14), lift=.006, rim=.008, smooth=24)


def sin_(x):
    import numpy as np
    return np.sin(x)


def inner(x, y, wide, tall):
    """Distance from the rim."""
    import numpy as np
    return np.minimum(np.minimum(x, wide-x), np.minimum(y, tall-y))


# -- vest ------------------------------------------------------------------------------------

def pocket(kit, ground, at, out, up, size, deep, flap=.42, snaps=1):
    """A bellows pocket with a flap and press studs."""
    out, up = Vector(out).normalized(), Vector(up).normalized()
    kit.panel('pouch', ground, at, out, up, size, cells=(11, 12), lift=.003, rim=.0055, smooth=30,
        puff=lambda x, y, wide, tall: deep*ease(inner(x, y, wide, tall), 0, .010)*(1-.12*ease(y/tall, .7, 1)))
    if not flap:
        return
    high = size[1]*flap
    middle, right, up, out = kit.panel('pouch', ground, Vector(at)+up*(size[1]-high+.006)/2, out, up, (size[0]+.007, high), cells=(11, 7),
        lift=.0026, rim=.004, smooth=30)
    for i in range(snaps):
        place = middle+right*((i+.5)/snaps-.5)*size[0]*1.05-up*high*.27
        h = ground.hit(place, out)
        stud(kit, place+out*h, out)


def stud(kit, at, out, finish='black metal', r=.0062):
    with kit.rigid():
        kit.lathe(finish, [(1., -.1), (1., .22), (.86, .36), (.55, .30), (.40, .20), (0, .20)], axis=Z, n=16, density=.02, twin='stud '+finish,
            place=facing(at, out)@Matrix.Scale(r, 4))


def facing(at, out):
    return Matrix.Translation(at)@Vector(out).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()


def vest(kit, torso):
    a, b = Vector((0, .02, -.205)), Vector((0, .005, .108))
    for s in (1, -1):
        def half(u, v):
            angle = radians(3.2+92*u)
            # The armhole cuts the upper outer corner away; the lower hem rises to the side.
            top = 1-.42*float(ease(u, .40, .92))
            low = .10*float(ease(u, .3, 1))
            return s*-angle, low+(top-low)*v
        kit.wrap('vest', torso, a, b, Y, half, (.24, .30), (24, 28), lift=.0062, rim=.006, smooth=22)
    # The zip between the halves and its cover.
    kit.strip('zip', torso, [((0, .1, z), Y) for z in (.098, .04, -.06, -.13, -.19)], .017, .0016, taut=30)
    slider = Vector((0, .1, .080))
    top = slider+Y*torso.hit(slider, Y)
    with kit.rigid():
        kit.box('steel', (0, 0, .0022), (.009, .013, .0045), .0012, place=kit.set(top, -Z, Y))
        kit.box('steel', (0, .017, .0030), (.005, .024, .0016), .0006, place=kit.set(top, -Z, (0, 1, .1)))
    # Radio high on the left, tools and signals below, one more pouch on the right.
    pocket(kit, torso, (-.112, .10, .020), (-.45, 1, .05), (.05, 0, 1), (.060, .118), .024, .30)
    with kit.rigid(): # Its aerial.
        base = Vector((-.132, .128, .082))
        kit.cord('plastic', [base+Vector((0, .010, -.02)), base+Vector((-.002, .010, .02)), base+Vector((-.006, .006, .070))], .0034, 10)
    pocket(kit, torso, (-.068, .10, -.105), (-.22, 1, 0), (.03, 0, 1), (.078, .092), .020, .44, 2)
    pocket(kit, torso, (.070, .10, -.105), (.22, 1, 0), (-.03, 0, 1), (.078, .092), .017, .44, 2)
    pocket(kit, torso, (-.142, .055, -.105), (-1, .75, 0), (0, 0, 1), (.062, .088), .018, .40, 1)
    pocket(kit, torso, (.142, .055, -.105), (1, .75, 0), (0, 0, 1), (.062, .088), .018, .40, 1)
    # Flotation lobes down both sides of the chest, with the beads that fire them.
    for s in (1, -1):
        at = kit.strip('float', torso, [((s*.120, .085, .100), (s*.35, 1, .25)), ((s*.137, .080, .045), (s*.6, 1, .05)),
            ((s*.148, .060, -.015), (s*.9, 1, 0)), ((s*.152, .045, -.060), (s*1.1, 1, 0))], .056, taut=30, dome=.021, ends=.024)
        for t in (.22, .72): # Tapes that hold the packed cover shut.
            p, along, out = at(t)
            kit.strip('webbing', torso, [(p-along.cross(out)*x-out*(.028*abs(x)/.03), (out-along.cross(out)*x*16).normalized()) for x in (-.032, -.018, 0, .018, .032)], .013, .0012, step=.005, taut=2)
        p, along, out = at(.97)
        with kit.rigid():
            low = p-out*.004
            kit.cord('cord', [low, low+Vector((s*.004, .010, -.022)), low+Vector((s*.002, .012, -.040))], .0016, 6)
            kit.lathe('bead', [(0, -.0085), (.0048, -.0072), (.0082, -.002), (.0082, .003), (.0046, .0078), (0, .0085)], at=low+Vector((s*.002, .012, -.046)), axis=Z, n=14)


# -- harness ---------------------------------------------------------------------------------

def slide(kit, spot, wide, finish='steel'):
    """Three-bar adjuster on a strap."""
    p, along, out = spot
    w, h = wide/2+.0042, .0145
    place = kit.set(p, along, out)
    ring = lambda a, b, r: [(a-r+r*cos(t), b-r+r*sin(t)) for t in (0, pi/4, pi/2)]+[(-a+r+r*cos(t), b-r+r*sin(t)) for t in (pi/2, 3*pi/4, pi)] \
        +[(-a+r+r*cos(t), -b+r+r*sin(t)) for t in (pi, 5*pi/4, 3*pi/2)]+[(a-r+r*cos(t), -b+r+r*sin(t)) for t in (3*pi/2, 7*pi/4, tau)]
    with kit.rigid():
        kit.frame(finish, ring(w, h, .004), ring(w-.0040, h-.0040, .0018), -.0008, .0024, axis='z', r=.0007, place=place, density=1.6)
        kit.box(finish, (0, 0, .0022), (wide-.002, .0052, .0036), .0012, place=place, density=1.6)


def release(kit, spot):
    """Quick release between harness and riser: ribbed cover, latch roller above it, a bar for the strap."""
    p, along, out = spot
    place = kit.set(p, along, out)
    with kit.rigid():
        kit.box('steel', (0, 0, .0035), (.054, .046, .0070), .0024, place=place, density=1.5)
        kit.box('alloy', (0, .006, .0092), (.048, .029, .0085), .0030, n=3, place=place, density=1.5)
        for k in range(6): # Grip for a gloved thumb.
            kit.box('alloy', ((k-2.5)*.0074, .006, .0142), (.0042, .023, .0034), .0012, place=place, density=1.3)
        kit.lathe('black metal', [(0, -.0235), (.0068, -.0235), (.0082, -.0220), (.0082, .0220), (.0068, .0235), (0, .0235)], at=(0, -.0185, .0100), axis=X, n=22, place=place, density=1.5)
        for s in (-1, 1):
            kit.lathe('steel', [(0, -.0030), (.0070, -.0030), (.0088, -.0018), (.0088, .0018), (.0070, .0030), (0, .0030)], at=(s*.0262, -.0185, .0098), axis=X, n=20, place=place)
            kit.box('steel', (s*.0235, .0290, .0045), (.0055, .020, .0055), .0014, place=place, density=1.5)
        kit.cord('steel', [(-.0245, .0385, .0045), (0, .0388, .0045), (.0245, .0385, .0045)], .0034, 10, place=place)
        kit.cord('steel', [(-.0245, -.0300, .0045), (0, -.0302, .0045), (.0245, -.0300, .0045)], .0034, 10, place=place)


def buckle(kit, spot, wide=.062, high=.052):
    """Lap belt buckle with its lift lever."""
    p, along, out = spot
    place = kit.set(p+out*.0015, along, out)
    with kit.rigid():
        kit.box('steel', (0, 0, .0045), (high, wide, .0095), .0028, n=3, place=place, density=1.5)
        kit.box('alloy', (0, .004, .0112), (high-.009, wide-.020, .0050), .0020, n=3, place=place, density=1.5)
        kit.box('steel', (0, -.024, .0118), (high-.014, .007, .0060), .0018, place=place, density=1.5)
        kit.lathe('black metal', [(0, .0125), (.0065, .0125), (.0075, .0135), (.0075, .0150), (.0060, .0158), (0, .0158)][::-1], at=(0, .010, 0), axis=Z, n=20, place=place)


def harness(kit, torso, lap, ground, joints):
    for s in (1, -1):
        main = kit.strip('webbing', torso, [((s*.066, -.12, -.10), -Y), ((s*.072, -.12, .00), -Y), ((s*.080, -.09, .085), (0, -1, .5)),
            ((s*.090, -.03, .130), (0, -.3, 1)), ((s*.097, .045, .125), (0, .45, 1)), ((s*.099, .10, .080), (s*.12, 1, .55)),
            ((s*.094, .11, .015), (s*.12, 1, .1)), ((s*.096, .11, -.060), (s*.2, 1, 0)), ((s*.118, .10, -.150), (s*.55, 1, 0)),
            ((s*.150, .06, -.225), (s, .55, .1)), ((s*.160, .02, -.270), (s, .2, 0))], .043, .0024, taut=12)
        # The seat's straps come over the shoulders to the releases.
        riser = kit.strip('riser', torso, [((s*.095, .098, .098), (s*.12, 1, .55)), ((s*.095, .055, .120), (0, .55, 1)), ((s*.092, -.01, .125), (0, -.05, 1)),
            ((s*.087, -.075, .090), (0, -.7, 1)), ((s*.081, -.115, .030), (0, -1, .35)), ((s*.077, -.12, -.050), -Y)], .043, .0026, taut=14)
        p, along, out = riser(.02)
        release(kit, (p, -along, out))
        slide(kit, main(.60), .043)
        slide(kit, main(.755), .043)
        # The loose end of the main strap, folded back and held by a keeper.
        kit.strip('webbing', torso, [((s*.0935, .11, .012), (s*.12, 1, .1)), ((s*.095, .11, -.030), (s*.16, 1, 0)), ((s*.0965, .11, -.058), (s*.2, 1, 0))], .041, .0022)
        # Leg straps.
        hip, knee = (joints[('R ' if s > 0 else 'L ')+n] for n in ('Thigh', 'Calf'))
        thigh, axis = ground['thigh R' if s > 0 else 'thigh L'], (knee-hip).normalized()
        up = (Z-axis*axis.z).normalized()
        side = up.cross(axis).normalized()
        loop = []
        for k in range(-7, 8): # From the hip over the thigh to the groin.
            a = radians(17*k)
            way = side*sin(a)+up*cos(a)
            loop.append((hip.lerp(knee, .335+.045*s*sin(a))+way*.05, way))
        leg = kit.strip('webbing', thigh, loop, .043, .0024, taut=6)
        slide(kit, leg(.5+.13*s), .043)
        # Lap belt of the seat.
        kit.strip('riser', lap, [((s*.175, -.03, -.270), (s, -.1, .5)), ((s*.150, .07, -.225), (s*.8, .7, .7)), ((s*.095, .13, -.190), (s*.3, 1, .75)),
            ((s*.030, .15, -.180), (0, 1, .75))], .045, .0028, lift=.0022, taut=50)
    # Chest strap with its snap, and the belt buckle.
    chest = kit.strip('webbing', torso, [((x, .11, .052+.004*abs(x)/.09), (x*2.2, 1, .15)) for x in (-.098, -.06, 0, .06, .098)], .036, .0024, taut=40)
    slide(kit, chest(.30), .036)
    p, along, out = chest(.52)
    place = kit.set(p, along, out)
    with kit.rigid():
        kit.box('steel', (0, 0, .0035), (.038, .036, .0065), .0022, place=place, density=1.5)
        kit.box('alloy', (0, .002, .0080), (.026, .022, .0040), .0015, place=place, density=1.5)
    at = Vector((0, .13, -.182))
    out = Vector((0, 1, .75)).normalized()
    buckle(kit, (at+out*lap.hit(at, out), X, out))


def scarf(kit, neck):
    """Knitted collar between the suit and the helmet; neck is the surface of the scanned skin."""
    kit.wrap('knit', neck, (0, .035, .128), (0, .048, .222), Y, lambda u, v: (u*tau, v+.10*cos(u*tau)*(v-1)), (.40, .10), (36, 10), lift=.0045, rim=.006, smooth=6, closed=True,
        puff=lambda x, y, wide, tall: .0016*sin_(y/tall*3.4*pi+1.2*sin_(x/wide*2*tau))**2, onto=False)


# -- oxygen ----------------------------------------------------------------------------------

PLUG = Vector((.052, .10, .012))


def plug(torso):
    """Where the hose of the mask ends: place and the way it comes in."""
    out = Vector((.10, 1, .12)).normalized()
    return PLUG+out*(torso.hit(PLUG, out)+.017), Vector((-.10, .32, 1)).normalized()


def oxygen(kit, torso, lap):
    """Connector on the harness; the hose of the seat and that of the G-suit."""
    at, way = plug(torso)
    out = Vector((.10, 1, .12)).normalized()
    place = kit.set(at-out*.017, Vector((0, 0, 1)), out)
    with kit.rigid():
        kit.box('plastic', (0, -.004, .003), (.050, .058, .006), .0022, place=place, density=1.4)
        turn = facing(at, way)
        kit.lathe('plastic', [(0, -.052), (.0125, -.052), (.0150, -.048), (.0150, -.030), (.0178, -.028), (.0178, -.004), (.0165, -.001), (.0165, .006), (.0190, .008),
            (.0190, .016), (.0172, .018), (.0150, .018)], axis=Z, n=28, place=turn, density=1.3)
        kit.lathe('steel', [(.0181, -.020), (.0193, -.019), (.0193, -.012), (.0181, -.011)], axis=Z, n=28, place=turn, density=1.3)
        kit.box('steel', (.0195, 0, .002), (.0050, .009, .020), .0012, place=turn, density=1.4)
        kit.box('steel', (0, .0185, -.016), (.012, .004, .016), .0012, place=turn, density=1.4)
    start = at-way*.050
    side = [start, start-way*.045+out*.004]
    lift = lambda p, o, by=.016: Vector(p)+Vector(o).normalized()*((lap.hit(Vector(p), Vector(o).normalized()) or 0)+by)
    run = [*side, lift((.082, .11, -.100), (.3, 1, 0)), lift((.112, .10, -.160), (.6, 1, .3)), lift((.150, .06, -.215), (1, .6, .5)), lift((.168, .005, -.265), (1, .2, .5)), Vector((.186, -.035, -.345))]
    kit.hose('hose', run, .0140)
    low = [lift((-.112, .11, -.170), (-.5, 1, .5), .008), lift((-.150, .07, -.225), (-1, .6, .6), .012), lift((-.168, .005, -.270), (-1, .2, .5), .012), Vector((-.184, -.035, -.345))]
    kit.cord('hose', low, .0100, 14, step=.009)


# -- badges ----------------------------------------------------------------------------------

def badges(kit, ground, joints):
    """Woven badges on both sleeves and the name tag on the vest."""
    for s, side, picture in ((1, 'R ', 'squadron'), (-1, 'L ', 'wing')):
        shoulder, elbow = joints[side+'UpperArm'], joints[side+'Forearm']
        arm = ground['arm '+side[0]]
        way = (elbow-shoulder).normalized()
        out = Vector((s, .42, .12))
        at = shoulder.lerp(elbow, .40)
        middle, right, up, out = kit.panel('badge', arm, at, out, -way, (.080, .080), 1., cells=(16, 16), lift=.0016, rim=.0025, smooth=10, density=1.7)
        kit.print(picture, middle, right, up, (.080, .080), .08, only='badge')
    torso = ground['torso']
    at = Vector((-.050, .10, .092))
    middle, right, up, out = kit.panel('tag', torso, at, (-.2, 1, .35), (0, -.2, 1), (.062, .031), cells=(8, 6), lift=.0018, rim=.0025, smooth=12, density=1.8)
    kit.print('tag', middle, right, up, (.062, .031), .06, only='tag')


def kneeboard(kit, ground, joints):
    """A small board with the flight's card, strapped on the left thigh."""
    hip, knee = joints['L Thigh'], joints['L Calf']
    thigh = ground['thigh L']
    axis = (knee-hip).normalized()
    out = Vector((-.10, 0, 1))
    out = (out-axis*out.dot(axis)).normalized()
    side = axis.cross(out)
    at = hip.lerp(knee, .66)
    # It rests on the highest places near its two ends.
    near, far = (max(thigh.hit(at+side*x+axis*y, out) or 0 for x in (-.03, 0, .03)) for y in (-.055, .055))
    tip = (axis*.110+out*(far-near)).normalized()
    place = kit.set(at+out*((near+far)/2+.0015), tip, out)
    with kit.rigid():
        kit.box('black metal', (0, 0, .0022), (.110, .146, .0040), .0016, place=place)
        kit.box('paper', (0, -.004, .0052), (.098, .130, .0018), .0004, place=place, density=1.7)
        kit.box('steel', (0, .064, .0072), (.062, .014, .0060), .0022, place=place, density=1.4)
        kit.lathe('steel', [(0, -.036), (.0032, -.036), (.0032, .036), (0, .036)], at=(0, .058, .0085), axis=X, n=12, place=place)
    turn = place.to_3x3()
    right, up, face = turn@X, turn@Y, turn@Z
    # Read from the seat: the head of the card is towards the knee.
    kit.print('card', place@Vector((0, -.004, .0061)), right, up, (.098, .130), .004, only='paper')
    kit.strip('strap', thigh, [(hip.lerp(knee, .66)+(side*sin(a)+out*cos(a))*.05, side*sin(a)+out*cos(a)) for a in [radians(d) for d in range(38, 323, 19)]], .030, .0018, taut=8)

"""Eurofighter Typhoon canopy: the bow of the canopy and, inside it, the round arch of the
windscreen with its ring of studs, three mirrors, handles, the sills with their seal, the foot of
the windscreen and the hoop behind the seat. Run from repo root in Blender.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import casting, lathe, phillips, ringed, solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'7d8488'),(rim,'5d6063'),(screw,'8b8a85'),(panel,'3c3e41'),(hood,'3b3d3c'),(boot,'2a2c2e'),(black,'2a2b2d'),(alloy,'c0c0ba'),
        (key,'94999b'),(red,'b03a22'),(yellow,'cf9a1e')]:
    recolor(coat,rgb)
band = paint('Anodized sill', '45484a', .08, .3, .45)
arch_ = paint('Seat castings', '33363a', .08, .25, .5)
worn = paint('Machined edges', 'b9bab6', .10, .5, .4)
steel = paint('Nickel', 'c2c1bb', .10, .55, .32)
seal = paint('Rubber', '1b1c1e', .04, .0, .85)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
bare = paint('Phosphate', '868d92', .10, .1, .55)
wall = paint('Inner wall', '383b3e', .08, .1, .65)
tin = paint('Unit frame', '5d6267', .11, .2, .55)
lip = paint('Pane edge', '8b9094', .08, .1, .45)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
sleeve = paint('Braided sleeve', '35373a', .08, .0, .9)
strap = paint('Trim', '4a4d50', .08, .0, .7)
stone = paint('Primer', '9c9a83', .08, .05, .8)
TOWARD = Vector((0,0,-1))
dice = Random(2000)

ROUND, WAIST = 476, 214 # The bow is a circle: its radius and the height of its centre.
HIGH, CORNER = WAIST-ROUND, 90 # Its crown, and the bend by which it curls aft onto the sill.
RAIL = [(464,281,620),(488,310,-460)] # The right sill runs aft from the foot of the bow.
AFT = -600
FACE = -26 # How far the face of the bow stands out toward the pilot from its middle line.
INNER = -57 # Inner edge of the windscreen's arch.


def lean(y):
    """The bow is not upright: its crown sits forward of its feet."""
    return 556-.2*y


def on_rail(z):
    """Middle of the right sill at that distance ahead of the eye."""
    a,b = RAIL
    return Vector(a).lerp(Vector(b),(a[2]-z)/(a[2]-b[2]))


LANDING = lean(WAIST)-CORNER # Here the bow lies flat on the sill, its edge in line with the sill's.


def half_bow():
    """Right half, from the sill to the crown."""
    landing = on_rail(LANDING)+Vector((-8,12,0))
    run = on_rail(LANDING-1)-on_rail(LANDING)
    # Past it the end sinks into the sill, so that only the sill's own edge goes on.
    path = [tuple(landing+run*32+Vector((3,4,0))), tuple(landing+run*8)]
    for i in range(20):
        k = 1-i/20
        a = tau/4*k
        # It arrives along the sill, without a corner.
        ease_ = (k-1)*k*k*CORNER*tau/4
        path.append((ROUND+(landing.x-ROUND)*k*k*(3-2*k)+run.x*ease_, WAIST+(landing.y-WAIST)*sin(a)+run.y*ease_,
            lean(WAIST)-CORNER*(1-cos(a))))
    for i in range(65):
        a = tau/4*i/64
        y = WAIST-ROUND*sin(a)
        path.append((ROUND*cos(a) if i < 64 else 0, y, lean(y)))
    return path


half = half_bow()
bow = half+[(-x,y,z) for x,y,z in half[-2::-1]]


def frames(path):
    """Each point with the ways out of the bow and away from the pilot."""
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = Vector((p.x, p.y-WAIST if p.y < WAIST else 0, 0))
        u = (u-d*u.dot(d)).normalized()
        yield p,u,d.cross(u)


WAYS = list(frames(bow))


def at(way_, off, deep):
    p,u,n = way_
    return p+u*off+n*deep


def level(y):
    """Place of the right half of the bow at that height."""
    j = next(i for i in range(1,len(half)) if half[i][1] <= y)
    a, b = WAYS[j-1], WAYS[j]
    t = (a[0].y-y)/(a[0].y-b[0].y)
    return tuple(q.lerp(r,t) for q,r in zip(a,b))


# --- The two rings ------------------------------------------------------------------------------------
def foot(p):
    """0 on the bow and 1 where it lies on the sill."""
    return ease((p.y-WAIST)/(on_rail(LANDING).y+12-WAIST))


def slender(off, p):
    """The section is drawn for the broad foot of the bow; above it the bow is a slim band."""
    if off <= -31:
        thin = -18.6+(off+31)*.36
    elif off <= -24:
        thin = off+12.4
    elif off < 20:
        thin = off*.409-1.78
    else:
        thin = off-13.6
    k = ease((p.y-206)/(on_rail(LANDING).y+4-206))
    return thin+(off-thin)*k


def rings():
    def run(off, deep, draw=0):
        return [at(w,slender(off,w[0])+draw*foot(w[0]),deep) for w in WAYS]
    # Arch of the windscreen: a shelf that carries the studs, and a smooth band down to the glass.
    skin([run(-24,16),run(-27,17),run(-27,40)],arch_)
    skin([run(-27,40),run(-28.4,43,1),run(-31,44,3)],arch_)
    skin([run(-31,44,3),run(-43,46,14),run(INNER+3,47.6,27),run(INNER+.6,48.4,30),run(INNER,50,30)],arch_)
    skin([run(INNER,50,30),run(INNER,57,30),run(INNER+3,59,30)],arch_)
    # A pale line of sealant where the glass begins.
    line_ = [run(INNER+3,59,30),run(INNER+8,61,28),run(-18,84)]
    n = next(i for i,w in enumerate(WAYS) if foot(w[0]) <= 0)
    for a,b,coat in ((0,n+1,seal),(n,len(WAYS)-n,stone),(len(WAYS)-n-1,len(WAYS),seal)):
        skin([row[a:b] for row in line_],coat)
    # The bow of the canopy, on its rubber seal.
    skin([run(-24,19),run(-29,18),run(-31,13),run(-29,8)],seal)
    skin([run(-29,8),run(-29,-14)],band)
    skin([run(-29,-14),run(-27.8,-19.4),run(-24.6,FACE+2.4)],band)
    skin([run(-24.6,FACE+2.4),run(-20,FACE+.4),run(0,FACE-.6),run(21,FACE)],band)
    skin([run(21,FACE),run(25,FACE+1),run(28.6,FACE+5)],band)
    skin([run(28.6,FACE+5),run(29.4,-8)],band)
    skin([run(29.4,-8),run(33,-7.4),run(34.4,-4),run(34.4,46)],bare)
    skin([run(34.4,46),run(-18,84)],seal,False,TOWARD*-1)
    # Corners rubbed to the metal here and there, in slivers that taper to nothing.
    for x,y,(u,v),(p,q),most in ((-27.8,-19.4,(.217,-.976),(.606,-.795),.9),(28.6,FACE+5,(.669,.743),(.061,.998),1.5)):
        side = 1 if x > 0 else -1
        i = 4
        while i < len(WAYS)-6:
            n = dice.randint(3,8)
            if dice.random() < .5:
                piece = WAYS[i:i+n+1]
                wide = [0]+[dice.uniform(.3,1)*most for _ in piece[2:]]+[0]
                edge = [slender(x,w[0]) for w in piece]
                skin([[at(w,e-u*k+side*abs(v)*.1,y-v*k-abs(u)*.1) for w,k,e in zip(piece,wide,edge)],
                      [at(w,e+side*.14,y-.08) for w,e in zip(piece,edge)],
                      [at(w,e+p*k+side*abs(q)*.1,y+q*k-abs(p)*.1) for w,k,e in zip(piece,wide,edge)]],worn,False,None)
            i += n+dice.randint(3,12)


def nearest(p):
    i = min(range(len(WAYS)),key=lambda j: (WAYS[j][0]-p).length)
    return p, WAYS[i][1], WAYS[i][2]


def studs():
    """Threaded studs with their nuts all around the arch, and flush screws on the bow."""
    path = [w[0] for w in WAYS]
    for i,(p,_) in enumerate(spaced(path,47,26)):
        w = nearest(p)
        k = foot(p)
        if k < .55:
            a = at(w,slender(-27,p),29)
            lift = lambda h: tuple(a-w[1]*h)
            rod(lift(-.4),lift(1.6),7,tin,20)
            rod(lift(1.6),lift(7.4),5.6,steel,6)
            rod(lift(7.4),lift(8),4.6,tin,6)
            rod(lift(8),lift(15.4),3.3,steel,14)
            rod(lift(15.4),lift(16.6),3.3,steel,14,2.4)
            for h in (9.4,10.9,12.4,13.9):
                rod(lift(h),lift(h+.55),3.75,tin,14)
            # Rivet of the shelf between two studs.
            q = at(w,slender(-27.2,p),38.4)
            button(q,2,.8,tin,-w[1],10)
        if p.z > LANDING+4 and not blocked(p):
            q = at(w,slender(12,p),FACE-.3)
            button(q,5,.7,arch_,-w[2],22)
            button(q-w[2]*.4,3.5,1.6,steel,-w[2],20)
            d = w[1].cross(w[2])
            for a,b in ((3,.5),(.5,3)):
                first = len(verts)
                c = q-w[2]*2.1
                verts.extend(tuple(c+w[1]*x*a+d*y*b) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)))
                tile(range(first,first+4),shroud,False,-w[2])


def blocked(p):
    """Whether a mirror or a handle lies over this part of the bow."""
    return 22 < p.y < 176 or -196 < p.y < -72 or (p.y < 0 and abs(p.x) < 118)


# --- What is fixed to them ------------------------------------------------------------------------------
def handles():
    """A bent rod on each side, by which the pilot climbs in."""
    for s in (-1,1):
        path = []
        for i in range(33):
            t = i/32
            y = 30+138*t
            lift = 5+30*min(1,sin(pi*t)*2.6)**.6
            q = at(level(y),3,FACE-lift)
            path.append(Vector((s*q.x,q.y,q.z)))
        tube(path,6.6,arch_,18)
        for y in (30,168):
            p,u,n_ = level(y)
            q = at((p,u,n_),3,FACE)
            n2 = Vector((-s*n_.x,-n_.y,-n_.z))
            button(Vector((s*q.x,q.y,q.z)),11.6,5,arch_,n2,28)
            for a in (-8,8):
                r = at(level(y+a),3,FACE-3)
                button(Vector((s*r.x,r.y,r.z)),2.4,2,steel,n2,12)


def mirror(title, x, y, z, angle, radius_, length, width, round_=22):
    """Glass bent along the bow, its middle pointing out at `angle` above the right."""
    middle = Vector((x-radius_*cos(angle), y+radius_*sin(angle)))
    turn, m = length/2/radius_, 30
    outer, inner = [], []
    for i in range(m+1):
        a = angle-turn*cos(pi*i/m)
        rest = min(1,max(0,1-length/2*(1-abs(a-angle)/turn)/round_))
        h = width/2-round_*(1-(1-rest**2.4)**.5)
        for off,side in ((h,outer),(-h,inner)):
            v = middle.y-(radius_+off)*sin(a)
            side.append(Vector((middle.x+(radius_+off)*cos(a), v, z-.2*(v-y))))
    ring_ = outer+inner[::-1]
    n = len(ring_)
    centre = sum(ring_,Vector())/n
    area = sum(a.x*b.y-a.y*b.x for a,b in zip(ring_,ring_[1:]+ring_[:1]))
    out = []
    for i,p in enumerate(ring_):
        d = ring_[(i+1)%n]-ring_[i-1]
        out.append(Vector((d.y,-d.x,0)).normalized()*(1 if area > 0 else -1))
    row = lambda grow, deep: [p+o*grow+Vector((0,0,deep)) for p,o in zip(ring_,out)]
    loops = [row(3.4,26),row(5,20),row(5.2,3),row(4.6,0),row(3.4,-1.4),row(1.4,-1.6),row(.5,-.6),row(-.4,2.6)]
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            o = out[i]
            tile([start,start+1,start+2,start+3],(arch_,arch_,arch_,lip,arch_,arch_,seal)[j],True,[o-TOWARD,o,o+TOWARD*.6,o+TOWARD*2,TOWARD,TOWARD*2-o,TOWARD*.6-o][j])
    looking_glass(title,row(-.3,2.2),centre+Vector((0,0,2.2)),TOWARD,silver)
    # Dark back, and the stems that carry it on the bow.
    back = row(3.4,26)
    start = len(verts)
    verts.extend(tuple(p) for p in back)
    tile(list(range(start,start+n)),arch_,False,-TOWARD)
    for k in (m//4,3*m//4):
        p = (outer[k]+inner[k])/2
        rod(tuple(p+Vector((0,0,24))),tuple(p+Vector((0,0,56))),6.4,steel,14)
        q = outer[k]+(outer[k]-inner[k]).normalized()*22+Vector((0,0,40))
        rod(tuple(p+Vector((0,0,40))),tuple(q),5.4,arch_,14)


def mirrors():
    for s,name in ((1,'RIGHT'),(-1,'LEFT')):
        a = .75
        x, y = (ROUND-50)*cos(a), WAIST-(ROUND-50)*sin(a)
        mirror(name,s*x,y,lean(y)+FACE-7,a if s > 0 else pi-a,560,236,56,24)
    mirror('CROWN',0,-200,577,pi/2,560,206,46,18)
    # Plate under the crown of the arch, from which the middle one hangs.
    y, z = HIGH+52, lean(HIGH)+50
    outline = rounded([(-74,y-6),(74,y-6),(52,y+22),(26,y+40),(0,y+45),(-26,y+40),(-52,y+22)],4)
    casting([(p.x,p.y) for p in outline],z,7,arch_,1.4)
    for x in (-46,46):
        phillips(x,y+4,z,3.4,steel)


# --- Sills ---------------------------------------------------------------------------------------------------
# Sections, from the middle of the sill outwards and down.
EDGE = [(12,-8),(27,-13),(33,-12.4),(37,-9)] # Its first line stays under the face of the bow.
DECK = [(37,-9),(40,4),(56,5)]
GASKET = [(56,5),(58,-6),(64,-10),(74,-10),(80,-6),(82,5)]
LIP = [(82,5),(96,5),(98,-20),(104,-24)]
FLANK = [(104,-24),(108,60)]
TIP = 70 # Height where the outer frame has run into the bow.


def corner(s):
    """The outer frame of the canopy curls up with the bow and tapers into its edge."""
    ways = [w for w in WAYS[2:len(half)] if w[0].y >= TIP]
    gone = [0]
    for (p,_,_),(q,_,_) in zip(ways,ways[1:]):
        gone.append(gone[-1]+(q-p).length)
    p, u, n = ways[0]
    def along(a, b):
        d = on_rail(LANDING)+Vector((a,b,0))-p
        off, deep, on = d.dot(u), d.dot(n), d.dot(u.cross(n))
        line = []
        for (q,v,m),l in zip(ways,gone):
            k = ease(l/gone[-1])
            c = q+v*(off+(min(off,31)-off)*k)+m*(deep+(12-deep*.8)*k)+v.cross(m)*on*(1-k)
            line.append(Vector((s*c.x,c.y,c.z)))
        return line
    for line,coat in ((EDGE,band),(DECK,arch_),(GASKET,seal),(LIP,band),(FLANK,seal)):
        skin([along(a,b) for a,b in line],coat,line != FLANK)


def sills():
    front = LANDING+22
    zs = [front-12*i for i in range(3)]+[front-36-(front-36-AFT)*i/22 for i in range(1,23)]
    for s in (-1,1):
        def run(a, b, z=None):
            return [Vector((s*(on_rail(q).x+a),on_rail(q).y+b,q)) for q in (zs if z is None else z)]
        side = Vector((-s,0,0))
        up = Vector((0,-1,0))
        # Dark rail with a rolled edge, rubbed along its corner.
        skin([run(37,-9),run(33,-12.4),run(27,-13),run(-27,-13),run(-33,-12)],band,True,up)
        skin([run(-33,-12),run(-36.4,-9.6),run(-37.4,-5)],band,True,side+up)
        skin([run(-37.4,-5),run(-38,4),run(-38,30),run(-36,32)],band,True,side)
        i = 110.0
        while i < front-AFT-40:
            n = dice.uniform(6,48)
            if dice.random() < .45:
                z = [front-i-n*j/6 for j in range(7)]
                w = [0]+[dice.uniform(.1,.5) for _ in range(5)]+[0]
                a = run(-36.7,-9.8,z)
                b = [p+Vector((s*1.9*k,-1.3*k-.1,0)) for p,k in zip(a,w)]
                c = [p+Vector((-s*.35*k-s*.1,1.9*k,0)) for p,k in zip(a,w[::-1])]
                skin([c,a,b],worn,False,side+up)
            i += n+dice.uniform(4,70)
        # Rail of the lock below it, and its underside, which reaches out to the wall of the consoles.
        skin([run(-36,32),run(-41,33.6),run(-43,36)],tin,True,side+up)
        skin([run(-43,36),run(-43,54),run(-41,57)],tin,True,side)
        skin([run(-41,57),run(-34,59),run(6,59.6)],tin,True,side-up)
        # Lower deck out to the seal of the canopy.
        aft = [LANDING]+zs[3:]
        for line,coat,away in ((DECK,arch_,side+up),(GASKET,seal,side+up),(LIP,band,side+up),(FLANK,seal,-side)):
            skin([run(a,b,aft) for a,b in line],coat,line != FLANK,away)
        corner(s)
        # Front end, below the foot of the bow.
        skin([[Vector((s*(on_rail(front).x+a),on_rail(front).y+b,front)) for a in (-38,104)] for b in (2,40,70)],arch_,False,Vector((0,0,1)))
        for i in range(15):
            z = 380-i*66
            p = on_rail(z)
            for d,v,r,coat in ((-26,10,2.8,steel),(26,10,2.8,steel),(0,22,2.4,tin)):
                button(Vector((s*(p.x-38),p.y+v,z+d)),r,1.3,coat,side,12)
            button(Vector((s*(p.x-43),p.y+45,z+20)),2.6,1.2,steel,side,12)
            q = Vector((s*(p.x+8),p.y-13,z+10))
            if i:
                button(q,4.6,1.2,steel,up,16)
                box(q.x,q.y-1.3,q.z,6,.3,.9,shroud,angle=0)
        # Hooks that lock the canopy, in slots of the rail.
        for z in (250,-60,-370):
            p = on_rail(z)
            c = Vector((s*(p.x-38.4),p.y+10,z))
            solid([[c+Vector((-s*d,a,b)) for a,b in ((-9,-24),(-9,24),(15,24),(15,-24))] for d in (0,3)],arch_)
            solid([[c+Vector((-s*d,a,b)) for a,b in ((-5,-16),(-5,12),(6,16),(10,4),(4,-2),(4,-16))] for d in (3,8)],steel)


# Lower edge of the windscreen, from the right foot of the arch to the middle of the nose.
SCREEN_FOOT = [(446,252,562),(444,251,596),(441,250,630),(428,247,710),(400,251,810),(352,272,940),(296,297,1070),(216,327,1190),(110,347,1260),(0,353,1280)]


def nose():
    """Foot of the windscreen and what lies below it on both sides of the glareshield."""
    for s in (-1,1):
        path = smooth([Vector((s*x,y,z)) for x,y,z in SCREEN_FOOT],4)
        tube(path,10,arch_,14)
        tube([p+Vector((-s*7,8,-3)) for p in path],3.6,strap,10)
        for p,way_ in spaced(path,44,20):
            if p.z < 900:
                a = p+Vector((-s*4,-9.4,0))
                button(a,4.4,2.2,steel,Vector((-s*.35,-1,0)),14)
        rows = [path,[p+Vector((s*40,24,20)) for p in path],[Vector((s*max(abs(p.x)+40,470 if p.z < 760 else 0),p.y+300,p.z+20)) for p in path]]
        skin(rows,wall,False,None)
        # From the foot in to the shield, so that no light comes up beside it.
        inner = [Vector((s*max(0,abs(p.x)-14-46*ease((p.z-740)/60)),p.y+8+18*ease((p.z-740)/60),p.z)) for p in path]
        skin([path,inner],wall,False,Vector((0,-1,0)))
        # Braces between the arch and the side of the panel.
        for k,(z0,z1) in enumerate(((520,602),(600,690))):
            web = [Vector((s*x,y,z0+(z1-z0)*(462-x)/60)) for x,y in ((456,268),(424,262),(418,300),(424,372),(440,452),(462,452))]
            solid([[tuple(p+Vector((0,0,d))) for p in web] for d in (0,7)],arch_)
        for k,(r,off) in enumerate(((5.4,0),(3.6,13),(4.4,24),(3,33))):
            lead = [Vector((s*x,y+off,z)) for x,y,z in [(452,392,470),(450,364,540),(444,330,610),(436,304,690),(412,290,780),(368,292,890)]]
            tube(smooth(lead,5),r,(sleeve,seal,strap,sleeve)[k],12)
        for x,y,z in ((448,372,528),(440,318,650)):
            box(s*x,y+10,z-7,14,46,5,steel,2,angle=-s*.3,bevel=.8)
            phillips(s*x,y+14,z-7,2.6)


def hoop():
    """Frame of the canopy behind the seat."""
    pts = [(560,560)]
    for i in range(49):
        a = pi*i/48
        c, d = cos(a), sin(a)
        pts.append(((abs(c)**.92*(1 if c > 0 else -1))*545,360-(360+300)*d**.95))
    pts.append((-560,560))
    rows = [[Vector((x*k,(y-80)*k+80,AFT+h)) for x,y in pts] for h,k in ((30,1.0),(28,.95),(22,.94),(-18,.94),(-22,.95),(-22,1.0))]
    skin(rows,band)
    for i in range(3,48,3):
        x, y = pts[i]
        dome(Vector((x*.94,(y-80)*.94+80,AFT+2)),-Vector((x,y-80,0)),4,steel,.5,10)


rings()
studs()
handles()
mirrors()
sills()
nose()
hoop()

build('Typhoon canopy', 'models/interior/typhoon_canopy.glb', 'Typhoon_canopy', station='seat', lit=True)

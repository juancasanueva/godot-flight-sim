"""The canopy that both F-15s have: the edges of its bow, the mirrors let into it, the compass, nuts
and cables, the rails with their air outlets, and the hoop behind the seat.

Used by strike_canopy.py and eagle_canopy.py. Coordinates are those of front_kit.py. The bow was
measured in the frame of the panel (see strike_front.py), so the scripts tip it to the axes of the
aircraft; the rails are drawn in those axes.
"""
from contextlib import contextmanager
from math import atan2, cos, sin, tau, radians, pi, hypot

from mathutils import Matrix, Vector

from canopy_kit import *
from front_craft import bulb, lathe, solid

for coat,rgb in [(boot,'232322'),(black,'302e2b'),(alloy,'b4b2ac'),(yellow,'d9921e'),(rim,'5c5a55'),(panel,'383836'),(frame,'727d85')]:
    recolor(coat,rgb)
cast = paint('Anodized sill', '34322e', .06, .25, .5)
bolt_ = paint('Canopy nuts', '4d4a45', .08, .3, .45)
wall = paint('Inner wall', '2e2c29', .08, .1, .65)
lip = paint('Pane edge', '45423c', .08, .0, .65)
seal = paint('Rubber', '191918', .04, .0, .85)
steel = paint('Nickel', 'b3b2ad', .1, .55, .35)
worn = paint('Machined edges', '9b9a95', .1, .5, .4)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pad = paint('Padding', '2f2d2a', .05, .0, .8)
bare = paint('Brushed steel', '8f8d86', .1, .85, .3)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
tin = paint('Unit frame', '4d4c49', .08, .15, .55)
grey = paint('Phosphate', '73787a', .1, .4, .45)
sleeve = paint('Braided sleeve', '625d5c', .08, .0, .9)
strand = paint('Dark strands', '232122', .08, .0, .9)
case = paint('Compass case', '3d3e40', .08, .15, .5)
wire = paint('Trim', '4d423e', .08, .0, .7)
putty = paint('Pink frame', 'a0736f', .08, .0, .8)
paper = paint('Channel card', 'e6e3da', .15, .0, .8)
engraved = paint('Engraving', 'b9b7ac', .10, .0, .6)
AMBER, GREEN = 'f0a020', '3fae5e'
TILT = radians(13.4)


def button(p, r, tall, color, out, n=20):
    """Smooth round head."""
    u = out.orthogonal().normalized()
    v = out.cross(u)
    solid([[p+out*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*k for i in range(n)] for h,k in
        [(0,1),(tall*.4,1)]+[(tall*(.4+.6*sin(a)),cos(a)) for a in [radians(q) for q in (18,38,58,78)]]],color,True)


def stud(p, out, r=6, tall=7, first=0):
    """Hexagon nut with the round end of its bolt."""
    out = out.normalized()
    rod(tuple(p),tuple(p+out*.8),r*1.45,boot,20)
    rod(tuple(p+out*.6),tuple(p+out*tall),r*1.12,bolt_,6,r)
    button(p+out*(tall-.4),r*.62,r*1.15,steel,out)


@contextmanager
def seated(p, right, forward):
    """What the block draws around its own origin is set at `p`: x runs along `right`, z along
    `forward`."""
    first, parts = len(verts), len(moving)
    yield
    f = Vector(forward).normalized()
    r = Vector(right)
    r = (r-f*r.dot(f)).normalized()
    d = f.cross(r) # Down: the kit's axes are right, down and forward.
    p = Vector(p)
    for i in range(first,len(verts)):
        a,b,c = verts[i]
        verts[i] = tuple(p+r*a+d*b+f*c)
    # The same turn in the axes of the file, which are right, forward and up.
    bl = lambda v: Vector((v[0],v[2],-v[1]))
    turn = Matrix((bl(r),bl(f),-bl(d))).transposed().to_4x4()
    turn.translation = bl(p)*.001
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        moving[i] = (name, turn @ pivot, start, end)


# --- The bow ------------------------------------------------------------------------------------------
# Its two edges in polar form about a hub, per millimetre of depth: even polynomials in the angle.
OUTER = [c/480 for c in (342.121,0,39.979,36.693,-36.476,13.608,-1.863)], .125
INNER = [c/490 for c in (264.61,0,25.833,66.964,-78.689,37.742,-6.758)], 60/490
LAST = radians(114)


def edge(law, t):
    """Slope to the right and down at an angle from the crown."""
    k, hub = law
    r = sum(c*abs(t)**p for p,c in enumerate(k))
    return Vector((r*sin(t),hub-r*cos(t)))


def spot(f, t):
    """Between the inner edge (0) and the outer one (1)."""
    return edge(INNER,t).lerp(edge(OUTER,t),f)


TURNS = [LAST*i/72 for i in range(73)]


def run(f, z):
    """One side of the bow from the crown to the foot, which goes on straight into the sill."""
    half = [spot(f,t) for t in TURNS]
    half[0].x = 0
    # Down on to the sill; the inner edge draws back to the side of it.
    p, foot = half[-1], (497/z-sin(TILT))/cos(TILT)
    side = max(p.x,.868+.07*f)
    for i in range(1,15):
        k = i/14
        half.append(Vector((p.x+(side-p.x)*k*k*(3-2*k),p.y+(foot-p.y)*k)))
    half = [p*z for p in half]
    return [Vector((-p.x,p.y,z)) for p in half[::-1]]+[Vector((p.x,p.y,z)) for p in half[1:]]


RIM = [(1,548),(1,466),(.985,463),(.945,462.6),(.932,464.6),(.93,470)]
WEB = [(.93,470),(.50,492)]
HOOP = [(.50,492),(.475,484),(.45,480),(.40,479),(.05,494),(.015,497.6),(0,502),(0,548)]


def depth(x, y):
    """How far away the bow is where it is seen at (x, y) on the plane 480 mm away."""
    x, y = abs(x)/480, y/480
    t = min(LAST,atan2(x,INNER[1]-y))
    a, b = (edge(q,t)-Vector((0,q[1])) for q in (INNER,OUTER))
    f = (hypot(x,INNER[1]-y)-a.length)/(b.length-a.length)
    for (f1,z1),(f0,z0) in zip(WEB+HOOP[:-1],(WEB+HOOP[:-1])[1:]):
        if f0 <= f <= f1 and f1 > f0:
            return z0+(z1-z0)*(f-f0)/(f1-f0)
    return WEB[0][1]


def on_bow(x, y, z):
    """A place seen at (x, y) on the plane 480 mm away, moved to another depth."""
    return Vector((x*z/480,y*z/480,z))


TOWARD = Vector((0,0,-1))


def mirror(title, outline, s, z):
    """Glass let into the bow behind a thin turned lip."""
    pts = [Vector((s*x*z/474,y*z/474,0)) for x,y in outline]
    ring_ = [Vector((p.x,p.y,0)) for p in rounded(pts,4)]
    middle = sum(ring_,Vector())/len(ring_)
    n = len(ring_)
    turn = sum((a-middle).cross(b-middle).z for a,b in zip(ring_,ring_[1:]+ring_[:1]))
    out = []
    for i,p in enumerate(ring_):
        d = (ring_[(i+1)%n]-ring_[i-1]).normalized()
        out.append(Vector((d.y,-d.x,0))*(1 if turn > 0 else -1))
    row = lambda grow, depth: [p+o*grow+Vector((0,0,depth)) for p,o in zip(ring_,out)]
    loops = [row(4.4,z+24),row(4,z+2),row(3.4,z-1),row(2.2,z-2.2),row(.8,z-2),row(0,z-.4),row(-.4,z+3)]
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            o = out[i]
            tile([start,start+1,start+2,start+3],(cast,cast,cast,worn,seal,seal)[j],True,[o,o+TOWARD*.6,o+TOWARD*2,TOWARD,TOWARD*2-o,TOWARD*.6-o][j])
    glass_ = row(-.3,z+2.4)
    looking_glass(title,glass_,sum(glass_,Vector())/n,TOWARD,silver)


def smooth(pts, n=5):
    """Curve through the points."""
    out = []
    for i in range(len(pts)-1):
        p0,p1,p2,p3 = (pts[max(0,min(len(pts)-1,k))] for k in (i-1,i,i+1,i+2))
        for t in (j/n for j in range(n)):
            out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return out+[pts[-1]]


def compass(p, roll=2.4):
    """Magnetic compass in its square case."""
    z = p.z
    with seated(p,Vector((cos(radians(roll)),sin(radians(roll)),0)),p*.35+Vector((0,0,z*.65))):
        # The face has a hole for the window, so it is drawn as a frame.
        def outline(w, r, n=6):
            return [(u*(w/2-r)+r*cos(k),v*(w/2-r)+r*sin(k)) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/n)*tau/4 for i in range(n+1)]]
        def window(w, h, r, n=6):
            return [(u*(w/2-r)+r*cos(k),v*(h/2-r)+r*sin(k)) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/n)*tau/4 for i in range(n+1)]]
        lay = lambda pts, d: [(*q,d) for q in pts]
        loft([lay(outline(69,6),44),lay(outline(69,6),7.8),lay(outline(68.2,5.6),6.5),lay(outline(66,5),6),lay(outline(48,5),6),lay(outline(48,5),44)][::-1],tin,False,False)
        loft([lay(outline(64,11),7),lay(outline(64,11),-6),lay(outline(62.4,10.4),-7.4),lay(outline(58,9),-8),lay(window(41,29,4),-8),lay(window(38,26,3),-6),lay(window(36,24,2),6),lay(window(36,24,2),22)][::-1],case,False,False)
        lathe(0,0,[(26,-7.6),(26.4,-9),(27.6,-9.4),(28.8,-9),(29.2,-7.6)],case,56)
        for a_ in (-1,1):
            for b_ in (-1,1):
                button(Vector((a_*22.4,b_*22.4,-8)),2.6,1.2,bolt_,TOWARD,14)
                box(a_*22.4,b_*22.4,-9.4,3.4,.7,.3,shroud,angle=.7)
                button(Vector((a_*15,b_*18.6,-8)),1.7,.9,steel,TOWARD,12)
        compass_card(0,0,24)
        box(0,0,3,.7,24,.5,white)
        box(0,0,32,40,30,2,shroud)


def braid(path, r):
    """Cable in a woven sleeve: light and dark strands that cross on the slant."""
    n = 22
    rows, fine = [], []
    for p,q in zip(path,path[1:]):
        steps = max(1,round((q-p).length/1.7))
        fine += [p.lerp(q,i/steps) for i in range(steps)]
    fine.append(path[-1])
    for i,p in enumerate(fine):
        d = (fine[min(i+1,len(fine)-1)]-fine[max(i-1,0)]).normalized()
        u = p.cross(d)
        u = (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rows.append([p+(u*cos(a)+v*sin(a))*r for a in [(k+.5*(i%2))*tau/n for k in range(n)]])
    first = len(verts)
    for row in rows:
        verts.extend(tuple(p) for p in row)
    for i,(row,p) in enumerate(zip(rows[:-1],fine)):
        a, b = first+i*n, first+(i+1)*n
        for k in range(n):
            # Two triangles for each step of the slant, so that the strands come out as lozenges.
            h = (k+1)%n
            low, high = (([a+k,a+h,b+k],[a+h,b+h,b+k]) if i%2 == 0 else ([a+k,b+h,b+k],[a+k,a+h,b+h]))
            for tri in (low,high):
                c = sum((Vector(verts[q]) for q in tri),Vector())/3
                tile(tri,sleeve if (tri is low) == (i%2 == 0) else strand,True,c-p)


# --- Rails of the canopy -----------------------------------------------------------------------------------
def glass_line(z):
    return 474+max(0,min(360,300-z))*.092


def inner_line(z):
    return 418+max(-60,min(420,350-z))*.13


AFT = -640


def rails():
    for s in (-1,1):
        P = lambda x,y,z: Vector((s*x,y,z))
        side = Vector((-s,-.25,0))
        zs = [404,392,380]+[360-i*20 for i in range(int((360-AFT)/20)+1)]
        # Padded roll under the glass, with its row of screws.
        roll = [(7,436),(4,427),(-2,422.6),(-10,421),(-20,421.6),(-27,425),(-29.6,431)]
        skin([[P(glass_line(z)+a,b,z) for z in zs] for a,b in roll],pad,True,None)
        skin([[P(glass_line(z)+a,b,z) for z in zs] for a,b in ((7,436),(9,470),(9,560))],seal,False,Vector((s,0,0)))
        for i,z in enumerate(range(262,AFT,-88)):
            p = P(glass_line(z)-11,421.4,z)
            rod(tuple(p),tuple(p-Vector((0,3,0))),5,bolt_,6)
        front = 384
        def lean(z, k, deep=0):
            """On the face of the casting, `k` from its top to its bottom."""
            a, b = glass_line(z)-29.6, inner_line(z)+4
            return P(a+(b-a)*k+deep,431+(488-431)*k,z)
        # Forward part: an open casting with ribs. Behind the outlet a plain cloth.
        cells = [(front,330),(324,262)]
        for z0,z1 in cells:
            n = 6
            line_ = [z0+(z1-z0)*i/n for i in range(n+1)]
            skin([[lean(z,k,34) for z in line_] for k in (.12,.90)],shroud,False,side)
            for k,d in ((.12,Vector((0,1,0))),(.90,Vector((0,-1,0)))):
                skin([[lean(z,k) for z in line_],[lean(z,k,34) for z in line_]],cast,False,d)
            for z,d in ((z0,Vector((0,0,-1))),(z1,Vector((0,0,1)))):
                skin([[lean(z,k) for k in (.12,.5,.90)],[lean(z,k,34) for k in (.12,.5,.90)]],cast,False,d)
        for k0,k1 in ((0,.12),(.90,1)):
            skin([[lean(z,k) for z in [420]+[front-i*20 for i in range(7)]] for k in (k0,k1)],cast,False,side)
        for z0,z1 in ((420,front),(330,324),(262,246)):
            skin([[lean(z0,k),lean(z1,k)] for k in (.12,.5,.90)],cast,False,side)
        for z in (352,300,280):
            p = lean(z,.62,33)
            stud(p,Vector((-s,-.2,0)),5,9)
        back = [z for z in zs if z <= 180]
        skin([[lean(z,k,-3*sin(k*pi)) for z in back] for k in (0,.25,.5,.75,1)],pad,True,side)
        for z in (-60,-330):
            skin([[lean(q,k,-4.4*sin(k*pi)-.6) for q in (z-9,z+9)] for k in (0,.25,.5,.75,1)],boot,True,side)
        # Corner of the casting between the bow and the rail, turned about the end of the glass.
        c = Vector((s*468,366,340))
        for x0,x1,r,color in ((468,432,64,cast),):
            arc_ = [radians(q) for q in range(0,91,10)]
            rows = []
            for x,g in ((x0+4,0),(x0,-2),(x1+8,-1),(x1+4,2),(x1+4,12)):
                rows.append([Vector((s*x,c.y+(r+g)*sin(a),c.z+(r+g)*cos(a))) for a in arc_])
            skin(rows,color,True,None)
            fan = [Vector((s*(x1+4),c.y+(r+12)*sin(a),c.z+(r+12)*cos(a))) for a in arc_]
            start = len(verts)
            corner = Vector((s*(x1+4),c.y+r+40,c.z+r+34))
            verts.extend(tuple(p) for p in fan+[corner])
            for i in range(len(fan)-1):
                tile([start+i,start+i+1,start+len(fan)],cast,False,Vector((-s,0,-.4)))
        outlet(s)
    # The cable goes on along the right rail.
    path = [Vector((x,y,z)) for x,y,z in ((431.2,374,380),(433.4,392,376),(442,407,371),(459,415,361),(479,416,341),(490,416,300),(497,416,246),(506,416,160),(520,416,60),(530,416,-60),(538,416,-300),(538,416,AFT))]
    path = smooth(path[:6],4)+path[6:]
    braid(path[:26],5.4)
    tube(path[25:],5.2,sleeve,12)
    for z in (330,226,40):
        x = 484+(330-z)*.12
        for k in (-5.4,5.4):
            rod((x,416,z+k-1.4),(x,416,z+k+1.4),7.6,grey,20)
        rod((x,416,z-4.2),(x,416,z+4.2),7.1,steel,20)
        box(x-14,419,z-7,16,3,14,steel,1)


def outlet(s):
    """Air outlet that lies on the rail and looks at the pilot."""
    p = Vector((s*430,452,212))
    face_ = Vector((s*.70,.66,.24)) # Into the wall, away from the pilot.
    with seated(p,Vector((0,0,-1)) if s > 0 else Vector((0,0,1)),face_):
        w, h = 96, 74
        def sec(t, d, r=9):
            a, b, c = w/2-t, h/2-t, max(r-t,2)
            return [(u*(a-c)+c*cos(k),v*(b-c)+c*sin(k),d) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/5)*tau/4 for i in range(6)]]
        def hole(a, b, d, r=3, x=0, y=0):
            return [(x+u*(a-r)+r*cos(k),y+v*(b-r)+r*sin(k),d) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/5)*tau/4 for i in range(6)]]
        x, y = -2, -5
        loft([sec(-3,34),sec(0,2),sec(1,0),sec(3,-1.4),hole(35,22,-1.4,4,x,y),hole(33.6,20.6,0,3,x,y),hole(33,20,16,3,x,y)][::-1],boot,True,False)
        box(x,y,14,70,44,2,shroud)
        for i in range(5):
            v = y-15.6+i*7.8
            solid([[(x+u*32.4,v-1.4,0.6),(x+u*32.4,v+.2,-.2),(x+u*32.4,v+4,10),(x+u*32.4,v+2.6,11)] for u in (-1,1)],pad)
        for u in (-1,1):
            box(x+u*20,y,4,1.6,40,3,pad)
        for i in range(12): # Milled wheel that opens it.
            box(x-39,y-16+i*2.9,-3,5,1.6,4,pad)
        lathe(16,28,[(.05,-3.4),(4.6,-3.2),(6,-1.4)],steel,24)
        box(16,28,-3.7,10,1.4,.5,shroud,angle=.5)


def hindframe():
    """Hoop at the rear end of the canopy."""
    pts = []
    for i in range(49):
        a = pi*i/48
        c, d = cos(a), sin(a)
        pts.append(((abs(c)**.86*(1 if c > 0 else -1))*540,430-(430+300)*d**.9))
    pts = [(540,560)]+pts+[(-540,560)]
    rows = [[Vector((x*k,(y-80)*k+80,AFT+h)) for x,y in pts] for h,k in ((16,1.0),(14,.96),(0,.945),(-26,.945),(-30,1.0))]
    skin(rows,cast)
    for i in range(3,48,3):
        x, y = pts[i]
        dome(Vector((x*.945,(y-80)*.945+80,AFT-13)),-Vector((x,y-80,0)),4,bolt_,.5,10)


# --- Below the windscreen: walls between the bow and the hood ---------------------------------------------
def rise(z):
    """Lower edge of the windscreen's side."""
    return 384+(z-475)*.122


def flanks():
    """Walls between the bow and the hood, below the windscreen."""
    for s in (-1,1):
        P = lambda x,y,z: Vector((s*x,y,z))
        zs = [412]+[440+i*20 for i in range(16)]
        inside = Vector((-s,-.2,-.3))
        # Its rear edge follows the slanting bow.
        skin([[P(428,y,406-(y-400)*.24-10),P(428,y,442)] for y in (390,430,470,510,552)],wall,False,inside)
        # Rail of the glass, a strip of old sealant and the wall.
        tube([P(431,rise(z)+3,z) for z in zs],4.4,seal,10)
        skin([[P(430,rise(z)+4,z) for z in zs],[P(428,rise(z)+15,z) for z in zs]],wall,False,inside)
        fine = [452+i*5 for i in range(45)]
        rows = []
        for a,b in [(13,0),(14.6,2.6),(18,3.2),(21.6,2.4),(23,0)]:
            rows.append([P(428-b*(.7+.45*sin(z*.31)+.3*sin(z*.83+a)),rise(z)+a+1.6*sin(z*.17)*(a > 14),z) for z in fine])
        skin(rows,putty,True,inside)
        skin([[P(428,rise(z)+12,z) for z in zs],[P(428,rise(z)+80,z) for z in zs],[P(430,rise(z)+170,z) for z in zs]],wall,False,inside)
        # The glass ends in the nose: its frame and the deck ahead of the hood.
        far = [P(431,rise(700)+3,700),P(420,430,780),P(380,440,880),P(300,440,980),P(150,436,1060),P(0,434,1080)]
        tube(far,6,seal,10)
        skin([far,[p+Vector((0,160,-10)) for p in far]],wall,False)
        # Shoe that covers the foot of the bow and the seam between the wall and the sill.
        solid([[(s*x,y,z) for x,y in [(434,470),(426,472),(423,476),(421,488),(418,492),(414,493.4),(412.4,495),(412.4,504),(434,504)]] for z in (366,543)],cast)


def jettison(egg):
    """Handle that throws the canopy off: a striped egg on its dark arm."""
    long = Vector((-.22,.28,-1)).normalized()
    u = long.orthogonal().normalized()
    v = long.cross(u)
    n, m = 36, 40
    first = len(verts) # The rings share their points, which keeps the shell smooth.
    for j in range(m+1):
        r = 16.4*sin(j*pi/m)**.8
        verts.extend(tuple(egg+long*(-24*cos(j*pi/m))+(u*cos(i*tau/n)+v*sin(i*tau/n))*max(r,.05)) for i in range(n))
    for j in range(m):
        for i in range(n):
            ids = [first+j*n+i,first+j*n+(i+1)%n,first+(j+1)*n+(i+1)%n,first+(j+1)*n+i]
            tile(ids,boot if j//2%5 == 3 else yellow,True,sum((Vector(verts[k]) for k in ids),Vector())/4-egg)
    box(egg.x-11,egg.y+38,egg.z-2,20,66,24,boot,3,bevel=2)
    box(egg.x+21,egg.y-4,egg.z+14,9,14,2,white,1)
    rod((egg.x+9,egg.y,egg.z+12),(egg.x+21,egg.y-2,egg.z+15),1.6,steel,8)

"""F-14A canopy bow with its mirrors, windscreen posts, round glass, sills and grab bar.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: every
curve is a list of level tangents (right, down), and only then gets its distance.
"""
from bisect import bisect_right
from contextlib import contextmanager
from math import cos, sin, tau, atan2, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Matrix, Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

for coat,rgb in [(frame,'3b3d3f'),(rim,'4a4c4c'),(panel,'292c30'),(hood,'2b2c2e'),(boot,'17181a')]:
    recolor(coat,rgb)
steel = paint('Nickel', '9da0a0', .10, .5, .4)
casting = paint('Anodized sill', '27292a', .10, .2, .6)
band = paint('Rubber', '191a1b', .08, .05, .7)
strap = paint('Phosphate', '474849', .10, .25, .5)
worn = paint('Machined edges', '6d6f73', .10, .5, .42)
shroud = paint('Shroud', '08090a', .02, .0, .95)
canvas = paint('Canvas seal', '565238', .10, .0, .95)
piping = paint('Canvas piping', '5e3429', .10, .0, .9)
pale = paint('Cockpit enamel', '8f9daa', .11, .1, .6)
silver = paint('Mirror', '20282c', .1, .0, .2)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'd2402c'

dice = Random(14)
HUB = .60 # The curves are measured as angles about this point, from the crown to the foot.

# Right half of the bow, from the outside in.
SEAL_OUT = [(0,-.405),(.22,-.37),(.45,-.29),(.60,-.24),(.78,-.15),(.94,-.02),(1.09,.13),(1.22,.29),(1.35,.48),(1.423,.631),(1.508,.866),(1.62,1.199),(1.708,1.338)]
SEAL_IN = [(0,-.360),(.22,-.325),(.42,-.265),(.53,-.225),(.71,-.14),(.86,-.04),(1.06,.16),(1.19,.33),(1.30,.51),(1.363,.63),(1.446,.83),(1.522,1.081),(1.592,1.261)]
RIB_OUT = [(0,-.325),(.15,-.312),(.284,-.274),(.408,-.241),(.504,-.203),(.618,-.15),(.73,-.078),(.838,.021),(.98,.18),(1.12,.37),(1.21,.51),(1.251,.588),(1.315,.768),(1.362,.992),(1.388,1.151),(1.41,1.305)]
RIB_IN = [(0,-.275),(.15,-.262),(.277,-.239),(.411,-.196),(.49,-.165),(.579,-.12),(.662,-.07),(.747,-.002),(.796,.05),(.93,.20),(1.06,.37),(1.15,.51),(1.188,.588),(1.249,.768),(1.291,.97),(1.305,1.151),(1.33,1.325)]
SEAM = [(0,-.245),(.14,-.232),(.267,-.208),(.376,-.17),(.475,-.125),(.579,-.073),(.688,.004),(.788,.085),(.92,.25),(1.04,.42),(1.144,.631),(1.202,.846),(1.224,1.081),(1.265,1.325)]
EDGE = [(0,-.148),(.12,-.147),(.24,-.143),(.37,-.133),(.46,-.10),(.55,-.055),(.69,.05),(.82,.20),(.95,.38),(1.03,.54),(1.094,.694),(1.118,.887),(1.125,1.025),(1.108,1.151)]
GLASS = [(0,-.098),(.12,-.099),(.236,-.101),(.329,-.098),(.45,-.05),(.57,.02),(.67,.09),(.75,.19),(.86,.32),(.93,.45),(.98,.60),(1.003,.676),(1.044,.807),(1.062,.992),(1.044,1.081)]
STEPS = 72


def bearing(p):
    return atan2(p[0],HUB-p[1])


def along(curve, k):
    """Place on a curve at a share of its angle, on a smooth line through its points."""
    angles = [bearing(p) for p in curve]
    a = k*angles[-1]
    i = min(max(bisect_right(angles,a)-1,0),len(curve)-2)
    t = (a-angles[i])/(angles[i+1]-angles[i])
    reach = [Vector((p[0],p[1]-HUB)).length for p in curve]
    slope = []
    for j in range(len(curve)):
        # At the crown the curve is level.
        lo, hi = max(j-1,0), min(j+1,len(curve)-1)
        slope.append((reach[hi]-reach[lo])/(angles[hi]-angles[lo]) if j else 0)
    h = angles[i+1]-angles[i]
    r = (reach[i]*(1+2*t)*(1-t)**2 + slope[i]*h*t*(1-t)**2 + reach[i+1]*t*t*(3-2*t) - slope[i+1]*h*t*t*(1-t))
    return r*sin(a), HUB-r*cos(a)


def far(near, y):
    """The bow leans: its crown sits forward of its feet."""
    return near/(1+.45*y)


def place(x, y, near):
    z = far(near,y)
    return Vector((x*z,y*z,z))


# Distance of each curve, and where its sill runs aft of the bow: right and down.
RAILS = {
    'seal out': (SEAL_OUT,478,(513,407)), 'seal in': (SEAL_IN,490,(499,404)),
    'rib out': (RIB_OUT,501,(456,411)), 'rib in': (RIB_IN,511,(430,417)),
    'seam': (SEAM,524,(410,423)), 'edge': (EDGE,545,(370,425)), 'glass': (GLASS,565,None),
}
BOW, AFT = STEPS+1, -460


def trace(name, lift=0):
    """A curve from the crown to its foot and, past a corner, aft along the sill."""
    curve, near, rail = RAILS[name]
    points = [place(*along(curve,i/STEPS),near-lift) for i in range(BOW)]
    if rail:
        rest = Vector((*rail,points[-1].z-88))
        if name == 'edge':
            path = [(398,415,344),(395,424,325),(384,428,290),(372,427,250),(367,425,205)]
            points += [Vector(p) for p in path[1:]]
        else:
            start, end = points[-1], rest
            pull = (points[-1]-points[-3]).normalized()*34
            for i in range(1,11):
                t = i/10
                points.append(start*(1-t)**3+(start+pull)*3*t*(1-t)**2+(end+Vector((0,0,46)))*3*t*t*(1-t)+end*t**3)
        points += [Vector((*rail,z)) for z in (150,0,-200,AFT)]
    return points


def tile(ids, color, smooth, away=None):
    """A face that looks at the pilot, or along `away`."""
    a, b, c = (Vector(verts[i]) for i in (ids[0],ids[1],ids[-1]))
    middle = sum((Vector(verts[i]) for i in ids),Vector())/len(ids)
    if (b-a).cross(c-a).dot(away if away else -middle) < 0:
        ids = ids[::-1]
    face_ids(ids,color,smooth)


def skin(rows, color, smooth=True, away=None):
    """Sheet through rows of points of equal length."""
    n, start = len(rows[0]), len(verts)
    for row in rows:
        verts.extend(tuple(p) for p in row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            p = start+j*n+i
            tile([p,p+1,p+n+1,p+n],color,smooth,away)


def flip(s, points):
    return [Vector((s*p[0],p[1],p[2])) for p in points]


def match(a, b):
    """Rows of two traces, whose sills may have another number of points."""
    if len(a) == len(b):
        return a, b
    long_, short = (a,b) if len(a) > len(b) else (b,a)
    out = short[:BOW]
    tail = short[BOW-1:]
    for p in long_[BOW:]:
        q = min(range(len(tail)-1),key=lambda i: (max(0,p.z-tail[i].z,tail[i+1].z-p.z),i))
        u, v = tail[q], tail[q+1]
        out.append(u.lerp(v,min(1,max(0,(u.z-p.z)/(u.z-v.z)))))
    return (a,out) if len(a) > len(b) else (out,b)


def blend(a, b, k):
    a, b = match(a,b)
    return [p.lerp(q,k) for p,q in zip(a,b)]


def tube(points, r, color, n=10):
    """Bent rod without gaps at its corners."""
    circle = [(r*cos(i*tau/n),r*sin(i*tau/n)) for i in range(n)]
    sweep([tuple(p) for p in points],circle,color,lambda p,d: p.cross(d) if p.cross(d).length > 1e-3 else d.orthogonal())


def dome(p, out, r, color, tall=.5, n=12):
    """Round rivet head standing out from a surface."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    rings = [[p+out*(r*tall*sin(a))+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*cos(a) for i in range(n)] for a in (0,tau/12,tau/6,tau/4.3)]
    loft(rings,color,True)


def spaced(points, gap, first=0):
    """Places at equal distances along a path, with the way it goes."""
    want = first
    for p,q in zip(points,points[1:]):
        step = (q-p).length
        while want <= step:
            yield p.lerp(q,want/step), (q-p).normalized()
            want += gap
        want -= step


def normal(p, way, across):
    """Out of the bow, towards the pilot."""
    n = way.cross(across).normalized()
    return n if n.dot(p) < 0 else -n


# --- The bow -------------------------------------------------------------------------------

for s in (-1,1):
    seal_out, seal_in = flip(s,trace('seal out')), flip(s,trace('seal in'))
    rib_out, rib_in = flip(s,trace('rib out')), flip(s,trace('rib in'))
    seam, edge, glass_ = flip(s,trace('seam')), flip(s,trace('edge')), flip(s,trace('glass'))

    # Canvas seal: two swollen folds and a frayed edge.
    sink = lambda row, d: [p+p.normalized()*d for p in row]
    folds = [sink(blend(seal_out,seal_in,k),d) for k,d in [(-.12,16),(0,4),(.22,-3),(.44,1),(.62,-3),(.86,2),(1,9)]]
    skin(folds,canvas)
    for p,way in spaced(seal_out,3.2):
        if p.z < -120:
            break
        out = Vector((p.x,p.y-180 if p.z > 300 else 0,0)).normalized()
        q = p+out*dice.uniform(2,8)+way*dice.uniform(-3,3)
        verts.extend([tuple(p-way*2+p.normalized()*3),tuple(p+way*2+p.normalized()*3),tuple(q+p.normalized()*4)])
        tile([len(verts)-3,len(verts)-2,len(verts)-1],canvas,False)
    skin([sink(blend(seal_out,seal_in,k),d) for k,d in [(.93,-1),(1.0,-4),(1.07,-1)]],piping)

    # Black band with the heads of the big fasteners pressed through it.
    skin([sink(blend(seal_in,rib_out,k),d) for k,d in [(0,3),(.12,-2),(.5,2),(1,0)]],band)
    middle = blend(seal_in,rib_out,.56)
    for p,way in spaced(middle[:BOW-2],33,14):
        across = p.cross(way).normalized()
        dome(p+p.normalized()*1.5,normal(p,way,across)+Vector((0,.1,0)),9.5,band,.42,14)

    # Riveted strap between two steps.
    high = flip(s,trace('rib out',6)), flip(s,trace('rib in',6))
    skin([rib_out,high[0]],strap,False)
    skin([high[0],blend(*high,.5),high[1]],strap)
    skin([high[1],rib_in],shroud,False)
    skin([sink(high[1],-.4),sink(blend(high[1],high[0],.045),-.4)],worn)
    for p,way in spaced(blend(high[1],high[0],.24)[:BOW-3],34,20):
        dome(p,normal(p,way,p.cross(way)),6,strap,.62)

    # Smooth channel, its seam, and the edge where the paint has gone.
    skin([rib_in,sink(blend(rib_in,seam,.5),3),sink(seam,1)],casting)
    skin([sink(seam,.4),sink(blend(seam,edge,.03),-.6)],worn)
    skin([sink(blend(seam,edge,k),d) for k,d in [(.03,1),(.35,6),(.7,5),(.92,0)]],casting)
    lip = blend(seam,edge,.92)
    skin([lip,sink(blend(seam,edge,1),-3)],worn)

    # Black blade of the windscreen's frame.
    foot = len(glass_)
    skin([edge[:foot],[p.lerp(q,.5) for p,q in zip(edge,glass_)],glass_],band)
    skin([glass_,[p*1.06 for p in glass_]],shroud,False)
    for i,(p,way) in enumerate(spaced([glass_[j] for j in range(20,64)],46,18)):
        inward = Vector((-p.x,-(p.y-240),0)).normalized()
        rod(p+p.normalized()*3-inward*3,p+p.normalized()*3+inward*9,2.6,boot,8,1.8)
        rod(p+p.normalized()*3+inward*8,p+p.normalized()*3+inward*10,3.2,rim,8)
    # Scratches that shine on the edge of the blade.
    for i in range(24):
        j = dice.randrange(6,66)
        p, q = edge[j].lerp(glass_[j],dice.uniform(.03,.10)), edge[j+1].lerp(glass_[j+1],dice.uniform(.03,.12))
        rod(p*.996,q*.996,dice.uniform(.3,.8),steel,4)

    # Sill of the windscreen from the foot of the blade to the panel, under its glass.
    def side(points):
        return flip(s,points)
    rows = [side(r) for r in [
        [(430,352,404),(426,364,481),(418,376,613),(404,388,700)],
        [(416,350,409),(412,366,481),(403,378,613),(392,386,700)],
        [(405,372,400),(403,405,481),(408,440,613),(414,455,700)],
        [(397,413,380),(410,447,481),(421,495,613),(436,535,700)],
        [(394,470,376),(410,500,481),(422,540,613),(438,560,700)],
        [(392,600,376),(412,620,481),(430,640,613),(442,640,700)]]]
    skin(rows[:3],band,False)
    skin(rows[2:4],casting,False)
    skin(rows[3:],band,False)
    tube([p*.997 for p in rows[1]],1.6,piping,6)
    tube([p*.997+Vector((0,3,0)) for p in rows[1]],1.3,yellow,6)
    tube([p*.997 for p in rows[3]],1.1,worn,6)
    for i in range(9):
        k = .06+i*.10
        p, q = rows[3][0].lerp(rows[3][1],min(1,k*1.4)), rows[4][0].lerp(rows[4][1],min(1,k*1.4))
        rod(p.lerp(q,.62)+Vector((-s*3,0,0)),p.lerp(q,.62)+Vector((s*2,0,0)),3.6,steel if i%3 else rim,10)
    # Fluorescent tube on it, in its clamps.
    a, b = side([(395,372,425),(394,396,590)])
    way = (b-a).normalized()
    rod(a,a+way*7,13.5,worn,20,13.5)
    rod(a+way*7,b,12,casting,20)
    for k in (.42,.86):
        rod(a.lerp(b,k),a.lerp(b,k)+way*10,13.4,rim,20)
    for i in range(7):
        p = a.lerp(b,.10+i*.12)
        up = Vector((-s*.6,-.7,-.4)).normalized()
        dome(p+up*11.4,up,1.7,steel,.4,8)

    # Wall of the aft sill, under its edge.
    end = edge[BOW-1:]
    skin([end,[p+Vector((s*1,46,0)) for p in end]],band,False)
    # Under the foot of the blade it joins the sill of the windscreen.
    skin([[glass_[-1]*1.002,end[0]],[rows[4][0],end[0]+Vector((s*1,46,0))],[rows[5][0],end[0]+Vector((s*1,140,0))]],band,False)
    skin([[p+Vector((s*1,46,0)) for p in end],[p+Vector((s*1,150,0)) for p in end]],band,False)
    tube(sink(edge[BOW-1:],-1.5),1.2,worn,6)
    for i in range(16):
        z = 330-i*44
        x = 384 if z > 280 else 368
        rod((s*(x-2),448,z),(s*(x+3),448,z),3.6,steel if i%3 else rim,10)
    # Hand hold on the canopy's frame.
    a, b = side([(462,398,296),(470,404,-120)])
    way = (b-a).normalized()
    rod(a,a+way*12,8,hood,20,13)
    rod(a+way*12,b,13,hood,20)
    rod(a+way*46+Vector((-s*2,-12.6,0)),a+way*46+Vector((-s*3,-13.6,0)),4,shroud,14)
    for z in (240,60,-90):
        box(s*466,414,z,30,26,16,hood,4)

    # Pale beam that carries the canopy, with its sliding catches.
    beam = [[Vector((s*x,y,z)) for x,y in [(300,410),(344,406),(346,474),(300,474)]] for z in (384,AFT)]
    beam[0] = [Vector((s*x,y,z)) for x,y,z in [(302,412,384),(340,409,402),(342,470,402),(302,470,384)]]
    loft(beam if s < 0 else [r[::-1] for r in beam],pale)
    for z in (330,284,120,-60):
        dome(Vector((s*322,408,z)),Vector((0,-1,0)),4,steel,.4,10)
    for z in (356,232):
        first = len(verts)
        box(0,0,-1,12,44,2,shroud,5.6)
        box(0,-8,-4,8,16,4,strap,2)
        rod((-7,-13,-4),(7,-13,-4),2.6,piping,10)
        for i in range(first,len(verts)):
            u,v,d = verts[i]
            verts[i] = (s*300+s*d*1.0, 438+u, z+v)

    # Rubber glareshield: it leaves the hood, arches over the instruments and ends at the sill.
    outer = [(.342,.340,706),(.416,.401,688),(.482,.478,672),(.540,.568,650),(.624,.683,618),(.706,.775,585)]
    inner = [(.318,.388,692),(.396,.430,684),(.460,.513,668),(.496,.568,648),(.590,.683,616),(.669,.779,584)]
    spot = lambda r: [Vector((s*x*z,y*z,z)) for x,y,z in r]
    out, in_ = spot(outer), spot(inner)
    roll = [[p.lerp(q,k)+Vector((0,0,d)) for p,q in zip(out,in_)] for k,d in [(-.25,24),(0,6),(.3,0),(.7,0),(1,6),(1.02,18)]]
    skin(roll,hood)
    ahead = [Vector((p.x*1.03,p.y+3,p.z+130)) for p in out]
    skin([roll[0],ahead],hood,True,Vector((0,-1,0)))
    skin([roll[-1],[p+Vector((0,6,110)) for p in roll[-1]]],shroud,True)
    skin([ahead,[p+Vector((s*60,120,40)) for p in ahead]],hood,True,Vector((s,-1,0)))
    tube([p*.998 for p in in_],1.2,worn,6)

# The end of the canopy's jettison handle leans on the right of the glareshield.
grip = [Vector((x*z,y*z,z)) for x,y,z in [(.553,.512,600),(.600,.585,582),(.680,.706,560)]]
turn = lambda p,d: Vector((1,-.55,-.2))
sweep([tuple(p) for p in grip],slab(17,9,2),yellow,turn)
for k in range(9):
    a = grip[0].lerp(grip[1],k/4.5) if k < 4.5 else grip[1].lerp(grip[2],(k-4.5)/4.5)
    way = (grip[2]-grip[0]).normalized()
    side_ = Vector((1,-.55,-.2)).normalized()
    if k in (0,1,7,8):
        rod(a-side_*7-a.normalized()*4.8,a+side_*7+way*7-a.normalized()*4.8,1.9,boot,6)
first = len(verts)
label(0,0,0,'CANOPY JETTISON',8.6,boot)
way = (grip[2]-grip[0]).normalized()
n = -grip[1].normalized()
drop = n.cross(way).normalized()
for i in range(first,len(verts)):
    u,v,_ = verts[i]
    q = grip[0].lerp(grip[2],.5+u*.0118) if False else grip[1]+way*(u+4)+drop*(-v if drop.y < 0 else v)
    verts[i] = tuple(q+n*6)

# --- Crown ---------------------------------------------------------------------------------

def spread(points, near):
    return [place(x,y,near) for x,y in points]


def patch(points, near, color, rows=1):
    """Flat piece drawn by its outline."""
    ring_ = spread(points,near)
    start = len(verts)
    middle = sum(ring_,Vector())/len(ring_)
    verts.extend([tuple(middle)]+[tuple(p) for p in ring_])
    for i in range(len(ring_)):
        tile([start,start+1+i,start+1+(i+1)%len(ring_)],color,False)


# Recess above the grab bar, with its bright lip.
half = [(0,-.211),(.07,-.209),(.131,-.203),(.156,-.196),(.165,-.186),(.169,-.170),(.171,-.148),(0,-.146)]
recess = half+[(-x,y) for x,y in half[-2:0:-1]]
patch(recess,516,shroud)
tube([p for p in spread([(-x,y) for x,y in half[6::-1]]+half[1:7],513)],1.3,worn,6)
patch([(x*.96,y*.9-.012) for x,y in recess],514,band)
for x,y in [(.232,-.182),(.282,-.172),(.062,-.165),(-.062,-.165)]:
    for s in ((-1,1) if x > .1 else (1,)):
        p = place(s*x,y,519)
        rod(p,p*.994,5 if x > .1 else 3,worn,12,4.4)
        if x > .1:
            for a in (.3,.3+tau/4):
                box(p.x*.992,p.y*.992,p.z*.992-.6,7,1.5,.5,boot,0,a)

# Grab bar in its two blocks.
Z = 548
for s in (-1,1):
    x, y = s*.2085*Z, -.1205*Z
    box(x,y,Z-20,30,28,34,rim,5,0,3)
    box(x,y,Z-21,20,20,3,strap,3)
    rod((x,y,Z-25),(x,y,Z-20),5.6,steel,6)
    rod((x,y,Z-26),(x,y,Z-25),4.6,ivory,16)
    loft([[(s*q*Z if s > 0 else s*q*Z,-.1115*Z+v*h,Z-2+d*w) for v,d in ([(-1,-1),(1,-1),(1,1),(-1,1)] if s > 0 else [(-1,1),(1,1),(1,-1),(-1,-1)])]
        for q,h,w in [(.180,13,14),(.160,12,13),(.133,8.6,9)]],worn)
    rod((x+s*2,y-20,Z-8),(x+s*2,y-13,Z-8),7,steel,6)
    rod((x+s*2,y-27,Z-8),(x+s*2,y-19,Z-8),4.4,rim,12)
rod((-.140*Z,-.1105*Z,Z-2),(.140*Z,-.1105*Z,Z-2),7.4,steel,24)
for i in range(16):
    # Rust and grease where hands go.
    u = dice.uniform(-.125,.125)*Z
    a = dice.uniform(-.9,.9)
    p = Vector((u,-.1105*Z-7.3*sin(a),Z-2-7.3*cos(a)))
    box(p.x,p.y,p.z-.25,dice.uniform(2,11),dice.uniform(.8,2),.4,dice.choice([strap,piping,rim]))

# --- Windscreen ------------------------------------------------------------------------------

LEAN = 56/232 # Of the combining glass, as in glass_faces.gd.
ahead_ = lambda y: 749/(1-LEAN*y) # Distance of the glass, down the line of sight.
WIDE, TALL, MID, HIGH, LOW = .167, .204, .060, -.099, .218


def on_glass(x, y, k=1):
    z = ahead_(y)*k
    return Vector((x*z,y*z,z))


def oval(grow, steps=88):
    """Outline of the round glass, flat at the top and the foot."""
    line_ = []
    for i in range(steps):
        a = tau*i/steps
        line_.append(((WIDE+grow)*sin(a), min(LOW+grow*.4,max(HIGH-grow*.2,MID-(TALL+grow)*cos(a)))))
    return line_


def hoop(a, b, color, smooth=True):
    """Ring between two outlines, each with its share of the distance."""
    rows = [[on_glass(x,y,k) for x,y in oval(grow)] for grow,k in (a,b)]
    skin([r+r[:1] for r in rows],color,smooth)


hoop((-.002,.985),(.004,.972),hood)
hoop((.004,.972),(.010,.972),worn)
hoop((.010,.972),(.012,.984),shroud)
hoop((.012,.984),(.019,.984),band)
hoop((.019,.984),(.021,.966),hood)
hoop((.021,.966),(.031,.966),casting)
hoop((-.002,.985),(-.001,1.06),shroud)
# Its spring clip: a row of teeth.
for x,y in oval(.0155,132):
    if -.09 < y < .205:
        p = on_glass(x,y,.981)
        box(p.x,p.y,p.z-3,2.2,2.6,4,rim,.4,atan2(y-MID,x))
pane = oval(0,72)
start = len(verts)
verts.extend(tuple(on_glass(x,y,1.012)) for x,y in pane)
face_ids(range(start,len(verts)),glass)

for s in (-1,1):
    # Post between the round glass and the side window, with plates screwed on it.
    out = [(.352,-.112),(.318,-.099),(.297,-.066),(.278,-.035),(.276,.05),(.268,.12),(.246,.20),(.226,.262)]
    ring_ = [(.10,-.112),(.135,-.094),(.172,-.066),(.190,-.02),(.196,.05),(.190,.12),(.168,.20),(.150,.262)]
    rows = [[on_glass(s*x,y,.972) for x,y in r] for r in (out,ring_)]
    skin([rows[0],[p.lerp(q,.5)*.992 for p,q in zip(*rows)],rows[1]],band)
    skin([rows[0],[p*1.09 for p in rows[0]]],shroud,True)
    def on_post(u, v, k=.960):
        """Place on the post: `u` from the window to the ring, `v` down."""
        j = min(int(v),len(out)-2)
        a, b = (Vector(r[j]).lerp(Vector(r[j+1]),v-j) for r in (out,ring_))
        p = a.lerp(b,u)
        return on_glass(s*p.x,p.y,k)
    skin([[on_post(u,v) for v in (1.4,2.1,2.9)] for u in (.12,.86)],casting,False)
    skin([[on_post(u,v,.961) for v in (3.05,3.7,4.6)] for u in (.10,.86)],hood,False)
    for u,v in [(.3,1.8),(.72,1.75),(.28,2.45),(.8,2.45),(.35,3.3),(.75,3.3),(.35,3.7),(.75,3.72),(.4,4.2),(.78,4.2)]:
        p = on_post(u,v,.958)
        rod(p*.994,p,4.2,worn,12,4.6)
        box(p.x*.993,p.y*.993,p.z*.993-.5,6,1.2,.5,boot,0,u*9+v*5)

    # Lamps on the posts. Each unit: middle, width and height as seen, and its face.
    Z = 672
    def unit(x, y, w, h, deep=30, color=hood):
        box(s*x*Z,y*Z,Z,w*Z,h*Z,deep,color,3,0,2)
        return lambda u,v: (s*x*Z+u,y*Z+v)
    at = unit(.246,.084,.078,.072,36)
    box(*at(0,-6),Z-3,46,26,4,casting,2)
    for u in (-14,14):
        dome(Vector((*at(u,-10),Z-3)),Vector((0,0,-1)),3.4,worn,.5)
    # Compressor stall, under its visor.
    box(*at(0,12),Z-4,42,17,5,shroud,4)
    name = 'L STALL' if s < 0 else 'R STALL'
    box(*at(0,12),Z-4.6,36,11,2,black,2)
    label(*at(0,12),Z-4.6,name,8,lamp(name,RED))
    box(*at(0,-26),Z-14,56,4,22,hood,2)
    if s < 0:
        # Approach indexer: slow, on speed, fast.
        at = unit(.277,.178,.034,.074,30)
        for i,(mark,title,rgb) in enumerate([('v','AoaHigh','3fd06a'),('o','AoaOnSpeed','f0a531'),('^','AoaLow','e8402f')]):
            cx, cy = at(0,-15+i*15)
            box(cx,cy,Z-2,18,13,3,shroud,2)
            glow = paint(title,rgb,.5)
            if mark == 'o':
                ring(cx,cy,Z-3,5,1.6,glow)
            else:
                d = 4 if mark == 'v' else -4
                line(cx-6,cy-d,cx,cy+d,Z-3,glow,2)
                line(cx+6,cy-d,cx,cy+d,Z-3,glow,2)
        # Ladder of advisory lights beside it.
        at = unit(.232,.172,.042,.106,26)
        for i,(word,rgb) in enumerate([('WHEELS',RED),('BRAKES',RED),('ACLS/AP',AMBER),('NWS ENGA',GREEN),('AUTO THROT',AMBER)]):
            cx, cy = at(0,-25+i*12.6)
            box(cx,cy,Z-2,25,11,3,black,1)
            label(cx,cy,Z-2,word.replace(' ','\n').replace('/','\n'),4,lamp(word,rgb))
        box(*at(17,-14),Z-1,4,34,3,yellow,1)
    else:
        # Threat lights, and the lens of the gun camera's repeater under them.
        at = unit(.236,.186,.052,.070,30)
        for i,(word,rgb) in enumerate([('SAM',RED),('AAA',RED),('AI',RED)]):
            cx, cy = at(0,-14+i*14)
            box(cx,cy,Z-2,28,12,3,black,1)
            label(cx,cy,Z-2,word,8,lamp(word,rgb))
        at = unit(.285,.120,.05,.080,34)
        box(*at(0,0),Z-3,24,40,4,casting,2)
    # Loose wires at the foot of the post.
    for k,color in enumerate([rim,piping if s < 0 else red,ivory]):
        path = [Vector((s*(.222-.012*k)*Z,.215*Z,Z+6)),Vector((s*(.198-.01*k)*Z,.238*Z,Z-2+4*k)),Vector((s*(.186+.01*k)*Z,.252*Z,Z+30)),Vector((s*(.21-.02*k)*Z,.262*Z,Z+60))]
        tube([path[0].lerp(path[1],.0),path[0].lerp(path[1],.6),path[1].lerp(path[2],.2),path[1].lerp(path[2],.8),path[2].lerp(path[3],.4),path[3]],1.6 if k else 3,color,8)

# Foot of the glass and the camera that films through it.
Z = 700
skin([[Vector((x*Z,y*Z,z)) for x,y in [(-.150,.226),(-.128,.214),(.128,.214),(.150,.226)]] for z in (Z,Z+70)],casting,False,Vector((0,-1,0)))
plate([(x*Z,y*Z) for x,y in [(-.150,.226),(-.128,.215),(.128,.215),(.150,.226),(.160,.262),(-.160,.262)]],Z,20,casting)
for x in (-.10,-.05,.06,.10):
    dome(Vector((x*Z,.234*Z,Z)),Vector((0,0,-1)),3,worn,.4,10)
box(0,.178*Z,Z-4,21,52,40,boot,2,0,2)
for i in range(6):
    box(-7.6+i*3,.158*Z,Z-7,1.3,26,4,rim)
box(0,.203*Z,Z-6,17,13,3,casting,1)

# --- Mirrors ---------------------------------------------------------------------------------

def glazing(title, outline, near, thick=1.9):
    """Mirror drawn by its outline: a dark frame and a pane that Godot fills."""
    smooth_ = []
    n = len(outline)
    for i in range(n):
        p0,p1,p2,p3 = (Vector(outline[(i+d)%n]) for d in (-1,0,1,2))
        for j in range(5):
            t = j/5
            smooth_.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    ring_ = [place(p.x,p.y,near) for p in smooth_]
    # A flat pane through them.
    middle = sum(ring_,Vector())/len(ring_)
    n_ = sum((p.cross(q) for p,q in zip([r-middle for r in ring_],[r-middle for r in ring_[1:]+ring_[:1]])),Vector()).normalized()
    n_ = n_ if n_.dot(middle) < 0 else -n_
    ring_ = [p*(middle.dot(n_)/p.dot(n_)) for p in ring_]
    tube(ring_+ring_[:2],thick,hood,8)
    # Its thin case behind the glass.
    back = [p-n_*9-(p-middle).normalized()*3 for p in ring_]
    skin([ring_+ring_[:1],back+back[:1]],casting,True,Vector((0,0,0)) or None)
    first, start = len(faces), len(verts)
    verts.extend(tuple(p+n_*1) for p in ring_)
    ids = list(range(start,len(verts)))
    tile(ids,silver,False)
    moving.append(('Pane '+title,dial_frame(*middle),first,len(faces)))


SIDE = [(.806,.052),(.807,.075),(.818,.102),(.93,.232),(1.08,.44),(1.125,.52),(1.142,.562),(1.165,.578),(1.21,.574),(1.285,.556),(1.309,.540),(1.314,.51),(1.22,.33),(1.05,.13),(.935,.026),(.915,.010),(.89,.010)]
glazing('RIGHT',SIDE,452)
glazing('LEFT',[(-x,y) for x,y in SIDE],452)
top = [(0,-.228),(.10,-.226),(.19,-.219),(.236,-.208),(.250,-.212),(.262,-.232),(.274,-.262),(.284,-.31),(.288,-.36),(.284,-.385),(.27,-.392),(.14,-.408)]
glazing('CROWN',[(-x,y) for x,y in top[:0:-1]]+top+[(0,-.413)],468)

build('Tomcat canopy','models/interior/tomcat_canopy.glb','Tomcat_canopy',station='seat')

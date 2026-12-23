"""F-14A canopy bow with its mirrors, windscreen posts, round glass, standby compass, sills and
grab bar.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: every
curve is a list of level tangents (right, down), and only then gets its distance.
"""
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
import front_kit
from canopy_kit import *
from front_craft import bulb, casting, lathe, phillips, ringed, solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'3b3b3a'),(rim,'4c4b48'),(panel,'2f3032'),(hood,'2c2c2d'),(boot,'1c1c1d'),(black,'1d1e20'),(yellow,'d8a21a'),(alloy,'b4b3ad')]:
    recolor(coat,rgb)
steel = paint('Nickel', 'a9a8a2', .10, .6, .34)
bow_ = paint('Anodized sill', '27282a', .08, .15, .44)
band = paint('Bow enamel', '1f2022', .08, .1, .5)
strap = paint('Phosphate', '343537', .10, .25, .48)
worn = paint('Machined edges', '85837c', .10, .5, .42)
block = paint('Worn enamel', '6b6963', .10, .3, .42)
shroud = paint('Shroud', '08090a', .02, .0, .95)
canvas = paint('Canvas seal', '383623', .08, .0, .95)
piping = paint('Canvas piping', '64301f', .08, .0, .9)
sealant = paint('Orange band', '9a4228', .08, .0, .6)
ochre = paint('Yellow tags', 'b98a26', .08, .0, .6)
pale = paint('Cockpit enamel', '87929c', .11, .05, .5)
pad = paint('Padding', '34363b', .05, .0, .62)
tan = paint('Olive drab', '4a4239', .08, .05, .6)
grit = paint('Rubber', '1a1a1a', .05, .0, .8)
brass = paint('Brass', '94794a', .1, .6, .4)
silver = paint('Mirror', '20282c', .1, .0, .2)
wire = paint('Trim', 'cfccc0', .08, .0, .6)
paper = paint('Engraving', 'b7b5aa', .1, .0, .6)
RED_WHEEL = paint('Vermilion wheels', '8c2e1c', .1, .0, .4)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'd2402c'

dice = Random(14)
HUB = .60 # The curves are measured as angles about this point, from the crown to the foot.

# Edges of the bow, from the outside in. Each is one smooth law, so that no strip swells or
# kinks: the distance to the hub is c0 + c2 a^2 + c3 a^3 + c4 a^4 + c5 a^5 at the angle a, up
# to the degrees given last.
SEAL_OUT = (1.0070, -0.1621, 0.5780, -0.3795, 0.0912), 113.4
SEAL_IN = (0.9631, 0.1370, -0.0124, 0.0206, -0.0014), 112.5
RIB_OUT = (0.9263, -0.1685, 0.5051, -0.2996, 0.0638), 116.6
RIB_IN = (0.8772, 0.0250, 0.1388, -0.0756, 0.0182), 118.6
SEAM = (0.8517, -0.1118, 0.3913, -0.2459, 0.0554), 119.8
EDGE = (0.7529, 0.5413, -0.7813, 0.4704, -0.0930), 116.4
GLASS = (0.7014, 0.6383, -0.9615, 0.6052, -0.1305), 113
STEPS = 96


def along(curve, k):
    """Place on a curve at a share of its angle."""
    (c0,c2,c3,c4,c5), end = curve
    a = k*radians(end)
    r = c0+a*a*(c2+a*(c3+a*(c4+a*c5)))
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


def finer(points, n=5):
    """More places along a curve through its points."""
    out = []
    m = len(points)
    for i in range(m-1):
        p0,p1,p2,p3 = (points[max(0,min(m-1,i+d))] for d in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return out+[points[-1].copy()]


def round_bar(a, b, path, color, n=24):
    """Bar turned from (distance from `a`, radius) pairs."""
    way = (b-a).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    solid([[tuple(a+way*d+(u*cos(i*tau/n)+v*sin(i*tau/n))*r) for i in range(n)] for d,r in path],color,True)


def lathe_up(p, path, color, n=20):
    round_bar(Vector(p),Vector(p)+Vector((0,-1,0)),[(d,r) for r,d in path],color,n)


def lathe_side(p, path, color, n=20):
    round_bar(Vector(p),Vector(p)+Vector((1,0,0)),[(d,r) for r,d in path],color,n)


# --- The bow -------------------------------------------------------------------------------

for s in (-1,1):
    seal_out, seal_in = flip(s,trace('seal out')), flip(s,trace('seal in'))
    rib_out, rib_in = flip(s,trace('rib out')), flip(s,trace('rib in'))
    seam, edge, glass_ = flip(s,trace('seam')), flip(s,trace('edge')), flip(s,trace('glass'))

    # Canvas seal: two swollen folds and a frayed edge.
    sink = lambda row, d: [p+p.normalized()*d for p in row]
    folds = [sink(blend(seal_out,seal_in,k),d) for k,d in [(-.12,16),(0,4),(.22,-3),(.44,1),(.62,-3),(.86,2),(1,9)]]
    skin(folds,canvas)
    for p,way in spaced(seal_out,1.5):
        if p.z < -120:
            break
        out = Vector((p.x,p.y-180 if p.z > 300 else 0,0)).normalized()
        q = p+out*dice.uniform(.8,6.4)+way*dice.uniform(-3.6,3.6)
        verts.extend([tuple(p-way*.5+p.normalized()*3),tuple(p+way*.5+p.normalized()*3),tuple(q+p.normalized()*4)])
        tile([len(verts)-3,len(verts)-2,len(verts)-1],canvas,False)
    skin([sink(blend(seal_out,seal_in,k),d) for k,d in [(.93,-1),(1.0,-4),(1.07,-1)]],piping)

    # Black band with the heads of the big fasteners pressed through it.
    skin([sink(blend(seal_in,rib_out,k),d) for k,d in [(0,3),(.12,-2),(.5,2),(1,0)]],band)
    # They only show below the mirrors; higher up the band is plain.
    middle = blend(seal_in,rib_out,.56)
    for p,way in spaced(middle[BOW*58//100:BOW-2],33,14):
        across = p.cross(way).normalized()
        dome(p+p.normalized()*1.5,normal(p,way,across)+Vector((0,.1,0)),8.8,band,.36,18)

    # Riveted strap between two steps.
    high = flip(s,trace('rib out',6)), flip(s,trace('rib in',6))
    skin([rib_out,high[0]],strap,False)
    skin([high[0],blend(*high,.5),high[1]],strap)
    skin([high[1],rib_in],shroud,False)
    skin([sink(high[1],-.4),sink(blend(high[1],high[0],.045),-.4)],worn)
    for p,way in spaced(blend(high[1],high[0],.24)[:BOW-3],34,20):
        dome(p,normal(p,way,p.cross(way)),5.2,strap,.62,16)

    # Smooth channel, its seam, and the edge where the paint has gone.
    skin([rib_in,sink(blend(rib_in,seam,.5),3),sink(seam,1)],bow_)
    skin([sink(seam,.4),sink(blend(seam,edge,.03),-.6)],worn)
    skin([sink(blend(seam,edge,k),d) for k,d in [(.03,1),(.35,6),(.7,5),(.92,0)]],bow_)
    lip = blend(seam,edge,.92)
    skin([lip,sink(blend(seam,edge,1),-3)],worn)

    # Black blade of the windscreen's frame.
    foot = len(glass_)
    skin([edge[:foot],[p.lerp(q,.5) for p,q in zip(edge,glass_)],glass_],band)
    skin([glass_,[p*1.06 for p in glass_]],shroud,False)
    for i,(p,way) in enumerate(spaced([glass_[j] for j in range(30,BOW*88//100)],46,18)):
        inward = Vector((-p.x,-(p.y-240),0)).normalized()
        rod(p+p.normalized()*3-inward*3,p+p.normalized()*3+inward*9,2.6,boot,8,1.8)
        rod(p+p.normalized()*3+inward*8,p+p.normalized()*3+inward*10,3.2,rim,8)
    # Sill of the windscreen from the foot of the blade to the panel, under its glass.
    def side(points):
        return flip(s,points)
    rows = [side(r) for r in [
        [(426,366,408),(422,381,481),(413,393,613),(402,402,700)],
        [(416,350,409),(412,366,481),(403,378,613),(392,386,700)],
        [(405,372,400),(403,405,481),(408,440,613),(414,455,700)],
        [(397,413,380),(410,447,481),(421,495,613),(436,535,700)],
        [(394,470,376),(410,500,481),(422,540,613),(438,560,700)],
        [(392,600,376),(412,620,481),(430,640,613),(442,640,700)]]]
    # It starts behind the blade and runs on behind the glareshield, without a gap at its ends.
    for i,row in enumerate(rows):
        a, b = row[0], row[-1]
        row.insert(0,Vector((s*1.125*(a.z+16),a.y/a.z*(a.z+16)+4,a.z+16)))
        row.append(Vector((s*(.405-.010*i)*870,(.458+.030*i)*870,870)))
    skin(rows[:3],band,False)
    skin(rows[2:4],bow_,False)
    skin(rows[3:],band,False)
    # Its outer side, toward the sun.
    skin([[p+Vector((s*(10 if i == 0 else 16),10 if i == 0 else 4,0)) for p in rows[i]] for i in (0,2,4,5)],band,True,Vector((s,-.4,0)))
    skin([rows[0],[p+Vector((s*10,10,0)) for p in rows[0]]],band,True,Vector((0,-1,0)))
    tube([p*.997 for p in rows[1]],1.2,sealant,6)
    tube([p*.997+Vector((0,3,0)) for p in rows[1]],.9,ochre,6)
    tube([p*.997 for p in rows[3]],1.0,worn,6)
    for i in range(9):
        k = .06+i*.10
        p, q = rows[3][1].lerp(rows[3][2],min(1,k*1.4)), rows[4][1].lerp(rows[4][2],min(1,k*1.4))
        dome(p.lerp(q,.62),Vector((-s,0,-.2)),4,strap if i%3 else worn,.5,14)
        dome(rows[2][1].lerp(rows[2][3],k).lerp(rows[3][1].lerp(rows[3][3],k),.6),Vector((-s,-.5,-.2)),3.2,strap,.5,12)
    # Fluorescent tube on it, in its clamps.
    a, b = side([(395,372,425),(394,396,590)])
    way = (b-a).normalized()
    rod(a+way*2,b,12,band,28)
    round_bar(a,a+way*9,[(0,10.8),(.8,12.4),(2,13)],band)
    for d,long in ((2,8),(49,10),(119,10)):
        rod(a+way*d,a+way*(d+long),13.1,bow_,28)
    rod(a-way*.6,a+way*.4,9.8,strap,24)
    for i in range(7):
        p = a.lerp(b,.10+i*.12)
        up = Vector((-s*.6,-.7,-.4)).normalized()
        dome(p+up*11.6,up,1.9,shroud if i%2 else worn,.35,10)

    # Wall of the aft sill, under its edge.
    end = edge[BOW-1:]
    skin([end,[p+Vector((s*1,46,0)) for p in end]],band,False)
    # Under the foot of the blade it joins the sill of the windscreen.
    skin([[glass_[-1]*1.002,end[0]],[rows[4][1],end[0]+Vector((s*1,46,0))],[rows[5][1],end[0]+Vector((s*1,140,0))]],band,False)
    skin([[p+Vector((s*1,46,0)) for p in end],[p+Vector((s*1,150,0)) for p in end]],band,False)
    skin([[p+Vector((s*62,2,0)) for p in end],[p+Vector((s*62,160,0)) for p in end]],band,False,Vector((s,0,0)))
    tube(sink(edge[BOW-1:],-1.5),1.0,worn,6)
    # A riveted strip along it, with a seam below.
    skin([[p+Vector((-s*1.4,33,0)) for p in end],[p+Vector((-s*1.4,62,0)) for p in end]],bow_,False)
    for i in range(16):
        z = 330-i*44
        x = 384 if z > 280 else 368
        dome(Vector((s*(x-1.6),448,z)),Vector((-s,-.1,0)),4,strap if i%4 else worn,.5,14)
        if i%2:
            dome(Vector((s*(x-1.6),463,z+18)),Vector((-s,-.1,0)),3,strap,.5,12)
    # Hand hold on the canopy's frame.
    a, b = side([(462,398,296),(470,404,-120)])
    way = (b-a).normalized()
    round_bar(a,b,[(0,6),(.8,8.4),(4,11.4),(9,12.8),(14,13),(416,13)],block)
    p = a+way*46+Vector((-s*2.4,-12.7,0))
    rod(p,p+Vector((-s*.3,-.6,0)),4.6,shroud,16)
    for q in (180,300):
        dome(a+way*q+Vector((-s*4,-12.2,0)),Vector((-s*.3,-1,0)),2.6,worn,.4,12)
    for z in (240,60,-90):
        box(s*466,414,z,30,26,16,bow_,4)

    # Pale beam that carries the canopy, with its sliding catches in a slot.
    shape = [(307,408.6),(337,406.4),(343,409),(346,414),(346,474),(300,474),(300,416),(302,411)]
    near_ = [Vector((s*x,y,z)) for (x,y),z in zip([(308,411),(334,409),(339,411.6),(342,416),(342,470),(302,470),(302,418),(303.4,413.6)],[372,390,397,402,402,384,372,370])]
    beam = [near_]+[[Vector((s*x,y,z)) for x,y in shape] for z in (360,AFT)]
    loft(beam if s < 0 else [r[::-1] for r in beam],pale)
    for z in (330,284,120,-60,-200):
        first = len(faces)
        dome(Vector((s*322,407.6,z)),Vector((0,-1,0)),4,steel,.4,14)
    for z in (345,200,20,-140):
        dome(Vector((s*300.2,456,z)),Vector((-s,0,0)),3.6,steel,.4,14)
    for z in (294,120):
        first, start = len(verts), len(faces)
        casting(ringed(0,0,16,118,7.8,4),-1.2,3,strap,.8)
        casting(ringed(0,0,11.6,113,5.7,4),-1.5,2,shroud,.2)
        for v in (-34,30):
            rod((-5.2,v,-4.6),(5.2,v,-4.6),6.4,RED_WHEEL,20)
            for u in (-1,1):
                rod((u*5.2,v,-4.6),(u*6.6,v,-4.6),3.4,steel,14)
            box(0,v+9,-4,9,4,4,block,1)
        for i in range(first,len(verts)):
            u,v,d = verts[i]
            verts[i] = (s*(300+d), 436+u, z-v)
        if s > 0: # Turned over, so that it looks at the pilot.
            faces[start:] = [tuple(reversed(f)) for f in faces[start:]]

    # Padded glareshield: it leaves the hood, arches over the instruments and ends at the sill.
    outer = [(.312,.312,712),(.342,.340,706),(.416,.401,688),(.482,.478,672),(.540,.568,650),(.624,.683,618),(.706,.775,585)]
    inner = [(.292,.360,698),(.318,.388,692),(.396,.430,684),(.460,.513,668),(.496,.568,648),(.590,.683,616),(.669,.779,584)]
    spot = lambda r: finer([Vector((s*x*z,y*z,z)) for x,y,z in r])
    out, in_ = spot(outer), spot(inner)
    across = [(-.25,26),(-.10,10),(.04,3),(.22,-.6),(.5,-1.6),(.78,-.6),(.94,3),(1.02,9),(1.02,20)]
    roll = [[p.lerp(q,k)+Vector((0,0,d)) for p,q in zip(out,in_)] for k,d in across]
    skin(roll,pad)
    ahead = [Vector((p.x*1.03,p.y+3,p.z+130)) for p in out]
    skin([roll[0],ahead],pad,True,Vector((0,-1,0)))
    # Bare sheet inside it, brown and marked by its fittings.
    back_ = [p+Vector((s*4,8,112)) for p in roll[-1]]
    skin([roll[-1],back_],tan,True)
    skin([ahead,[p+Vector((s*60,120,40)) for p in ahead]],pad,True,Vector((s,-1,0)))
    tube([p.lerp(q,.95)+Vector((0,0,2.4)) for p,q in zip(out,in_)],.8,wire if False else block,6)
    tube([p.lerp(q,.02)+Vector((0,0,2.6)) for p,q in zip(out,in_)],.7,block,6)
    # Lock wires with yellow tags, from the sheet to the instruments.
    if s < 0:
        n = len(back_)
        for i,(k,d,u,v) in enumerate([(.46,.25,-348,418),(.51,.38,-354,432),(.57,.22,-360,450),(.63,.36,-367,470),(.69,.24,-374,492),(.75,.34,-382,514)]):
            j = k*(n-1)
            f = lambda row: row[int(j)].lerp(row[min(n-1,int(j)+1)],j-int(j))
            p = f(roll[-1]).lerp(f(back_),d)+Vector((5,0,0))
            q = Vector((u,v,752+(v-440)*-.17))
            m = p.lerp(q,.5)+Vector((dice.uniform(-3,8),dice.uniform(14,34),dice.uniform(-16,-6)))
            path = [p.lerp(m,t).lerp(m.lerp(q,t),t) for t in [x/9 for x in range(10)]]
            tube(path,.75,wire,6)
            rod(path[0].lerp(path[1],-.2),path[0].lerp(path[1],.45),1.7,yellow,10)


def handle():
    """End of the canopy's jettison handle, on the right of the glareshield: a flat loop."""
    grip = [Vector((x*z,y*z,z)) for x,y,z in [(.549,.506,602),(.600,.585,582),(.684,.712,559)]]
    way = (grip[2]-grip[0]).normalized()
    n = -(grip[1]-way*grip[1].dot(way)).normalized()
    drop = n.cross(way).normalized()
    if drop.y < 0:
        drop = -drop
    middle = (grip[0]+grip[2])/2
    long = (grip[2]-grip[0]).length/2
    at = lambda u, v, d=0: tuple(middle+way*u+drop*v+n*d)
    # Outline along the handle, its ends cut; the edge toward the pilot is broad.
    plan = [(-long,-3),(-long+7,-9),(long-10,-9),(long,-2),(long,6),(long-7,10),(-long+4,10),(-long,6)]
    solid([[at(u*k,v*k,d) for u,v in plan] for d,k in ((-7,.96),(-5,1),(5,1),(7,.95))],yellow)
    for a in (-.80,-.62,.60,.80):
        u = a*long
        for d,v0,v1 in ((7.3,-8.4,9.4),):
            solid([[at(u+(v*.45)+k,v,d+h) for k in (-2.4,2.4)]+[at(u+(v*.45)+k,v,d-1) for k in (2.4,-2.4)] for v,h in ((v0,0),(v1,0))],boot)
    for i in range(9): # Its underside is striped all along.
        u = (-.86+i*.215)*long
        solid([[at(u+(d*.6)+k,v,d) for k in (-2.4,2.4)]+[at(u+(d*.6)+k,v-1,d) for k in (2.4,-2.4)] for v,d in ((10.35,-6),(10.35,6))],boot)
    first = len(verts)
    label(0,0,0,'CANOPY JETTISON',9.4,boot)
    for i in range(first,len(verts)):
        u,v,_ = verts[i]
        verts[i] = at(u,v,7.6)


handle()

# --- Crown ---------------------------------------------------------------------------------

def spread(points, near):
    return [place(x,y,near) for x,y in points]


# Recess above the grab bar, with its worn lip.
half = [(.0,-.2115),(.035,-.211),(.07,-.2095),(.105,-.2065),(.131,-.203),(.147,-.199),(.158,-.193),(.1645,-.1845),(.1685,-.171),(.171,-.148)]
lip_ = [(-x,y) for x,y in half[::-1]]+half[1:]
grown = lambda k, near: [place(x*k,-.146+(y+.146)*k,near) for x,y in lip_]
skin([grown(1.05,517),grown(1.03,512.6),grown(1.0,512.6),grown(.985,516),grown(.95,556)],band,True)
rear = grown(.95,556)
start = len(verts)
verts.extend(tuple(p) for p in rear)
tile(list(range(start,len(verts))),shroud,False)
skin([[place(x,-.146,z_) for x in (-.18,.18)] for z_ in (512.6,557)],band,False,Vector((0,-1,0)))
tube(grown(1.015,512.2),.7,worn,6)
for x in (-.062,.062):
    p = place(x,-.172,540)
    rod(p,p+Vector((0,-9,0)),2.6,steel,12)
    rod(p+Vector((0,-3,0)),p+Vector((0,-5,0)),4.6,worn,6)
for x,y in [(.232,-.182),(.282,-.172),(.318,-.162)]:
    for s in (-1,1):
        p = place(s*x,y,519)
        rod(p*1.002,p*.9985,7.4 if x < .3 else 5.6,band,24)
        rod(p*.999,p*.996,5 if x < .3 else 3.6,block,16,4.4 if x < .3 else 3.2)
        for a in (.3,.3+tau/4):
            box(p.x*.9945,p.y*.9945,p.z*.9945,6.4,1.4,.4,shroud,0,a)

# Grab bar in its two blocks: open at the front around a big round head, tapered to the bar.
Z = 548
for s in (-1,1):
    x, y = s*.2085*Z, -.1205*Z
    outer_, inner_ = ringed(x,y,33,31,3,3), ringed(x,y,24,22,2.4,3)
    lay = lambda pts, d: [(*p,d) for p in pts]
    loft([lay(inner_,Z-8),lay(inner_,Z-21),lay(ringed(x,y,25.4,23.4,2.6,3),Z-22),lay(ringed(x,y,31.6,29.6,2.8,3),Z-22),lay(outer_,Z-21),lay(outer_,Z+14)],block,False,False)
    box(x,y,Z-8.4,25,23,2,bow_)
    lathe(x,y,[(.05,Z-19),(4.6,Z-18.8),(6.2,Z-17.4),(6.6,Z-15.4),(6.6,Z-8)],alloy,28)
    solid([[(s*q*Z,-.1115*Z+v*h,Z-3+d*w) for v,d in [(-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6)]] for q,h,w in [(.181,14,16),(.172,14,16),(.150,11,12.4),(.134,9.4,9.8),(.131,8.4,8.8)]],block)
    rod((x+s*2,y-22,Z-6),(x+s*2,y-14.5,Z-6),7.4,strap,6)
    lathe_up((x+s*2,y-22,Z-6),[(5.4,0),(5.4,4),(4.4,6.6),(.05,7)],steel)
rod((-.140*Z,-.1105*Z,Z-3),(.140*Z,-.1105*Z,Z-3),7.1,steel,32)
for s in (-1,1):
    rod((s*.128*Z,-.1105*Z,Z-3),(s*.134*Z,-.1105*Z,Z-3),7.8,steel,32)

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


hoop((-.002,.985),(.004,.972),band)
hoop((.004,.972),(.0062,.971),brass)
hoop((.0062,.971),(.011,.972),band)
hoop((.011,.972),(.012,.984),shroud)
hoop((.012,.984),(.019,.984),grit)
hoop((.019,.984),(.021,.966),band)
hoop((.021,.966),(.031,.966),bow_)
hoop((-.002,.985),(-.001,1.06),shroud)
# Its spring clip: a row of teeth.
for x,y in oval(.0155,132):
    if -.09 < y < .205:
        p = on_glass(x,y,.981)
        box(p.x,p.y,p.z-3,2.2,2.8,4,band,.4,atan2(y-MID,x),.4)
pane = oval(0,72)
start = len(verts)
verts.extend(tuple(on_glass(x,y,1.012)) for x,y in pane)
face_ids(range(len(verts)-1,start-1,-1),glass) # Towards the pilot.


def lamp_box(x, y, w, h, deep=30, z=672, lean=0):
    """Folded case of a unit on a post, by its place and size as seen; gives places on its face."""
    casting(ringed(x*z,y*z,w*z,h*z,(3,3,2,2),3),z,deep,band,1.2)
    return lambda u,v: (x*z+u,y*z+v)


for s in (-1,1):
    # Post between the round glass and the side window, with plates screwed on it.
    out = [(.352,-.112),(.318,-.099),(.297,-.066),(.278,-.035),(.276,.05),(.268,.12),(.246,.20),(.226,.262)]
    ring_ = [(.10,-.112),(.120,-.094),(.152,-.066),(.174,-.02),(.184,.05),(.176,.12),(.146,.20),(.120,.262)]
    rows = [[on_glass(s*x,y,.972) for x,y in r] for r in (out,ring_)]
    skin([rows[0],[p.lerp(q,.5)*.992 for p,q in zip(*rows)],rows[1]],band)
    skin([rows[0],[p*1.09 for p in rows[0]]],shroud,True)
    skin([[p*1.10 for p in rows[0]],[p*1.10 for p in rows[1]]],band,True,Vector((0,0,1)))
    # Red sealant and a pale rim along the side window.
    tube([p*1.004+Vector((s*1.6,0,0)) for p in finer(rows[0][1:])],1.7,sealant,6)
    tube([p*.9985+Vector((s*.2,0,0)) for p in finer(rows[0][1:])],.6,worn,6)
    def on_post(u, v, k=.960):
        """Place on the post: `u` from the window to the ring, `v` down."""
        j = min(int(v),len(out)-2)
        a, b = (Vector(r[j]).lerp(Vector(r[j+1]),v-j) for r in (out,ring_))
        p = a.lerp(b,u)
        return on_glass(s*p.x,p.y,k)
    def plate_(u0, u1, v0, v1, k, color):
        """Bent plate with thickness."""
        vs = [v0+(v1-v0)*i/8 for i in range(9)]
        top_, low_ = [[on_post(u,v,k) for v in vs] for u in (u0,u1)], [[on_post(u,v,.972) for v in vs] for u in (u0,u1)]
        skin(top_,color,False)
        for a,b in zip(top_,low_):
            skin([a,b],color,False,Vector((a[0].x-(top_[0][0].x+top_[1][0].x)/2,0,-.2)))
        for i in (0,-1):
            skin([[top_[0][i],top_[1][i]],[low_[0][i],low_[1][i]]],color,False,Vector((0,-1 if i == 0 else 1,-.2)))
    plate_(.12,.86,1.4,2.9,.960,bow_)
    plate_(.10,.86,3.05,4.6,.961,band)
    for u,v in [(.3,1.8),(.72,1.75),(.28,2.45),(.8,2.45),(.35,3.3),(.75,3.3),(.35,3.7),(.75,3.72),(.4,4.2),(.78,4.2)]:
        p = on_post(u,v,.9585)
        rod(p*1.0004,p*.9985,6.2,band,20)
        rod(p*.9988,p*.9962,4.2,strap,16,3.8)
        for q in (0,tau/4):
            box(p.x*.9955,p.y*.9955,p.z*.9955,5.6,1.2,.4,shroud,0,u*9+v*5+q)

    # Lamps on the posts.
    Z = 672
    at = lamp_box(s*.246,.084,.078,.072,36)
    for e in (-1,1): # Folded wings of the visor.
        x, y = at(e*26,0)
        solid([[(x+k,y+v,Z-d) for v,d in ((-24,0),(-24,15),(-14,14),(14,4),(23,0))] for k in (-.9,.9)],band)
    x, y = at(0,-24)
    box(x,y-.6,Z-15,53,2,17,band,bevel=.5)
    casting(ringed(*at(0,-7),45,24,3,3),Z-3,4,bow_,.8)
    for u in (-14,14):
        phillips(*at(u,-10),Z-3,3.4,worn)
    # Compressor stall, in its deep window.
    casting(ringed(*at(0,13),43,18,5,3),Z-4,5,band,1)
    name = 'L STALL' if s < 0 else 'R STALL'
    casting(ringed(*at(0,13),36,12,5,3),Z-4.4,2,shroud,.2)
    label(*at(0,13),Z-4.4,name,8,bulb(name,RED,.12,.8))
    if s < 0:
        # Approach indexer: slow, on speed, fast.
        at = lamp_box(-.277,.178,.034,.074,30)
        for i,(mark,title,rgb) in enumerate([('v','AoaHigh','3fd06a'),('o','AoaOnSpeed','f0a531'),('^','AoaLow','e8402f')]):
            cx, cy = at(0,-15+i*15)
            casting(ringed(cx,cy,18.6,13.4,2.4,3),Z-1.6,3,shroud,.5)
            glow = paint(title,rgb,.5)
            if mark == 'o':
                ring(cx,cy,Z-2,5,1.7,glow)
            else:
                d = 4 if mark == 'v' else -4
                line(cx-6,cy-d,cx-1.4,cy+d,Z-2,glow,2.1)
                line(cx+6,cy-d,cx+1.4,cy+d,Z-2,glow,2.1)
        for u in (-5,5):
            x, y = at(u,-27)
            rod((x,y,Z+8),(x,y+4,Z+8),3,strap,14)
        # Ladder of advisory lights beside it.
        at = lamp_box(-.232,.172,.042,.106,26)
        for i,(word,rgb) in enumerate([('WHEELS',RED),('BRAKES',RED),('ACLS/AP',AMBER),('NWS ENGA',GREEN),('AUTO THROT',AMBER)]):
            cx, cy = at(-1.6,-25+i*12.6)
            casting(ringed(cx,cy,23,11.2,1.4,3),Z-1.6,3,shroud,.5)
            label(cx,cy,Z-1.6,word.replace(' ','\n').replace('/','\n'),4.4,bulb(word,rgb,.12,.8))
        box(*at(12.6,-14),Z-1.4,4,34,3,yellow,1)
        # Terminals at its foot.
        for k in range(3):
            x, y = at(-9+k*7,39)
            rod((x,y-3,Z+6),(x,y+4,Z+6),1.8,worn,10)
        x, y = at(-2,42)
        box(x,y,Z+4,26,2.4,10,strap,.6)
    else:
        # Threat lights, and the case of the camera's repeater above them.
        at = lamp_box(.236,.186,.052,.070,30)
        for i,(word,rgb) in enumerate([('SAM',RED),('AAA',RED),('AI',RED)]):
            cx, cy = at(0,-14+i*14)
            casting(ringed(cx,cy,27,12.4,1.4,3),Z-1.6,3,shroud,.5)
            label(cx,cy,Z-1.6,word,8.4,bulb(word,rgb,.12,.8))
        at = lamp_box(.285,.120,.05,.080,34)
        casting(ringed(*at(0,0),25,42,3,3),Z-2,3,bow_,.7)
        for v in (-14,14):
            phillips(*at(0,v),Z-2,2.8,worn)
    # Loose wires at the foot of the post, in their sleeves.
    for k,(color,r_) in enumerate([(wire,2.6),(sealant,.9),(wire,1.1),(grit,1.6)]):
        d = dice.uniform(-6,6)
        path = [Vector(p) for p in [(s*(.224-.010*k)*Z,.206*Z,Z+8),(s*(.205-.008*k)*Z,(.226+.004*k)*Z,Z-3+3*k),(s*(.190-.004*k)*Z+d,.243*Z,Z+6),(s*(.186+.006*k)*Z-d,.256*Z,Z+34),(s*(.20-.01*k)*Z,.268*Z,Z+62)]]
        tube(finer(path,4),r_,color,8)

# Foot of the glass and the camera that films through it.
Z = 700
skin([[Vector((x*Z,y*Z,z)) for x,y in [(-.150,.226),(-.128,.214),(.128,.214),(.150,.226)]] for z in (Z,Z+70)],band,False,Vector((0,-1,0)))
casting([(x*Z,y*Z) for x,y in [(-.150,.226),(-.128,.215),(.128,.215),(.150,.226),(.160,.262),(-.160,.262)]],Z,20,bow_,1.2)
for x in (-.10,-.05,.06,.10):
    phillips(x*Z,.236*Z,Z,3,worn)
line(-.09*Z,.226*Z,.09*Z,.226*Z,Z-.3,worn,.4)
# A finned heat sink on a brown body.
x, y = 0, .178*Z
casting(ringed(x,y-9,24,30,3,3),Z-6,30,band,1.4)
for i in range(6):
    box(x-8.4+i*3.36,y-9,Z-13,1.5,27,9,strap,bevel=.4)
casting(ringed(x,y+15,21,22,2,3),Z-4,30,tan,1)
casting(ringed(x,y+15,15,13,2,3),Z-5,3,band,.8)
rod((x+9,y-18,Z+16),(x+22,y-18,Z+16),6,band,20)
lathe_side((x+22,y-18,Z+16),[(6,0),(6.6,1),(6.6,4),(5,6),(.05,6.4)],grit)

# Standby compass behind the right post, under its warning plate.
X, Y, Z = 194, 214, 830
casting(ringed(X,Y,74,74,3,3),Z,60,band,1.6)
for u in (-30,30):
    for v in (-30,30):
        phillips(X+u,Y+v,Z,3,worn)
lathe(X,Y,[(26,Z-1),(27,Z-5),(30,Z-6),(32,Z-4),(32.4,Z)],grit,48)
casting(ringed(X,Y-2,42,26,2,3),Z-1.4,3,shroud,.3)
compass_card(X,Y-2,Z+15.6)
disc(X,Y,Z-4,27,clear,.2)
box(X,Y-52,Z+6,60,24,2,bow_,1)
label(X,Y-52,Z+6,'TO BE USED AS A\nSTBY COMP ONLY',5.4,paper)

# --- Mirrors ---------------------------------------------------------------------------------

def glazing(title, outline, near, thick=3):
    """Mirror drawn by its outline: a dark frame and a pane that Godot fills."""
    ring_, middle, n_ = flat([place(p.x,p.y,near) for p in rounded(outline)])
    tube(ring_+ring_[:2],thick,grit,12)
    # Its thin case behind the glass.
    back = [p-n_*9-(p-middle).normalized()*3 for p in ring_]
    skin([ring_+ring_[:1],back+back[:1]],bow_,True,Vector((0,0,0)) or None)
    looking_glass(title,ring_,middle,n_,silver)


SIDE = [(.806,.052),(.807,.075),(.818,.102),(.93,.232),(1.08,.44),(1.125,.52),(1.142,.562),(1.165,.578),(1.21,.574),(1.285,.556),(1.309,.540),(1.314,.51),(1.22,.33),(1.05,.13),(.935,.026),(.915,.010),(.89,.010)]
glazing('RIGHT',SIDE,452)
glazing('LEFT',[(-x,y) for x,y in SIDE],452)
top = [(0,-.228),(.10,-.226),(.19,-.219),(.236,-.208),(.250,-.212),(.262,-.232),(.274,-.262),(.284,-.31),(.288,-.36),(.284,-.385),(.27,-.392),(.14,-.408)]
glazing('CROWN',[(-x,y) for x,y in top[:0:-1]]+top+[(0,-.413)],468)

build('Tomcat canopy','models/interior/tomcat_canopy.glb','Tomcat_canopy',station='seat',lit=True)

"""A-10C canopy bow with the three mirrors let into it, windscreen posts and the instruments they
carry, canopy sills, and the handles that open the canopy by hand.

Run from repo root in Blender. Coordinates are those of front_kit.py. The curves are half traced:
places called `px` are pixels of the picture that warthog_front.py describes, at full size.
"""
from math import cos, sin, tau, radians, atan2, hypot, pi
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import solid, phillips, lathe

front_kit.PRINTED = True

for coat,rgb in [(boot,'222120'),(black,'2b2927'),(alloy,'b4b2ac'),(yellow,'d9a01e'),(rim,'5d5a55'),(panel,'484340')]:
    recolor(coat,rgb)
band = paint('Anodized sill', '464240', .06, .25, .5)
bolt_ = paint('Canopy nuts', '4d4946', .08, .3, .45)
post = paint('Inner wall', '393634', .08, .1, .65)
strip_ = paint('Pane edge', '5c4b3a', .08, .0, .6)
seal = paint('Rubber', '1c1b1a', .04, .0, .85)
wall = paint('Cockpit enamel', '6e7073', .08, .1, .62)
quilt = paint('Quilt', '4c4a47', .04, .0, .9)
steel = paint('Nickel', 'a9a8a3', .1, .55, .35)
worn = paint('Machined edges', '9b9a95', .1, .5, .4)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pad = paint('Padding', '2c2b2a', .05, .0, .8)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
engraved = paint('Engraving', 'cfcdbf', .10, .0, .6)
rescue = paint('Rescue', 'a5701a', .1, .05, .45)

LENS, PITCH, OFF = 831.5, radians(8.4), 35.7
TOWARD = Vector((0,0,-1))


def ray(u, v):
    a, b = (u-973.5)/LENS, (v-540)/LENS
    return a, sin(PITCH)+b*cos(PITCH), cos(PITCH)-b*sin(PITCH)


def flowing(points, n=8):
    """Smooth curve through the points."""
    out = []
    for i in range(len(points)-1):
        a, b, c, d = (points[max(0,min(len(points)-1,k))] for k in (i-1,i,i+1,i+2))
        for t in (j/n for j in range(n)):
            out.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)/2)
    return out+[points[-1]]


# --- The bow ----------------------------------------------------------------------------------------
# Edges of its right half, from the crown to the foot: the face from OUTER to INNER, the step in
# front of the seal, and the opening of the windscreen.
OUTER = [(924,12),(1063,35),(1143,57),(1193,79),(1238,110),(1300,155),(1343,203),(1378,250),(1410,298),(1443,400),(1465,457),(1488,537),(1500,580),(1513,640),(1525,700),(1535,760),(1542,820),(1543,850)]
INNER = [(924,92),(1063,102),(1123,115),(1163,137),(1197,160),(1230,193),(1263,227),(1297,263),(1327,310),(1350,350),(1373,393),(1390,440),(1407,487),(1420,533),(1437,570),(1448,620),(1458,680),(1465,740),(1470,773)]
STEP = [(924,116),(1060,128),(1140,160),(1200,197),(1243,233),(1277,273),(1310,327),(1340,383),(1360,437),(1383,493),(1410,597),(1427,680),(1438,760)]
MOUTH = [(924,163),(1020,170),(1100,187),(1187,237),(1227,273),(1263,305),(1297,353),(1320,400),(1340,447),(1360,493),(1373,540),(1387,580),(1405,653),(1415,713),(1418,753),(1417,827)]
HUB = (924,520)
FACE, SILL = 544, 392


def law(points):
    """Even polynomial through an edge in polar form about the hub."""
    a = np.array([atan2(u-HUB[0],HUB[1]-v) for u,v in points])
    r = np.array([hypot(u-HUB[0],v-HUB[1]) for u,v in points])
    powers = (0,2,3,4,5,6)
    k = np.linalg.lstsq(np.stack([a**p for p in powers],1),r,rcond=None)[0]
    return lambda t: float(sum(c*abs(t)**p for c,p in zip(k,powers)))


outer, inner, step, mouth = map(law,(OUTER,INNER,STEP,MOUTH))
MIDDLE = OFF+(HUB[0]-973.5)/LENS*FACE


def lift(u, v, z):
    a, b, d = ray(u,v)
    t = z/d
    return Vector((OFF+a*t-MIDDLE*z/FACE,b*t,z))


def on(edge, t, z, grow=0):
    r = edge(t)+grow
    return lift(HUB[0]+r*sin(t),HUB[1]-r*cos(t),z)


LAST = radians(113)
TURNS = [LAST*i/64 for i in range(65)]


def path(edge, z, grow=0, foot=0):
    """An edge at one depth from sill to sill, seen from the pilot: right foot first."""
    half = [on(edge,t,z,grow) for t in TURNS]
    half[0].x = 0
    way = (half[-1]-half[-5]).normalized()
    p = half[-1]
    while p.y < SILL+foot:
        way = (way+Vector((0,.12,0))).normalized()
        p = p+way*9
        half.append(p)
    return half


def whole(half, n):
    half = half[:n]
    return half[::-1]+[Vector((-p.x,p.y,p.z)) for p in half[1:]]


edges_ = [path(outer,628,7),path(outer,556,1),path(outer,548,0),path(outer,545,-2),path(outer,FACE,-4.5),path(inner,FACE,4),path(inner,545,2),path(inner,549,.6),path(inner,562,0),
    path(inner,564,-6),path(step,566,5),path(step,569,1),path(step,574,0),path(step,596,-2),path(mouth,604,6),path(mouth,628,0),path(mouth,660,3)]
COUNT = min(len(e) for e in edges_)
rows = [whole(e,COUNT) for e in edges_]
skin(rows[4:9],band)
skin(rows[8:],seal)
centre = [sum((r[i] for r in rows),Vector())/len(rows) for i in range(len(rows[0]))]
for j in range(4):
    for i in range(len(rows[0])-1):
        start = len(verts)
        quad = [rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
        verts.extend(tuple(p) for p in quad)
        middle = sum(quad,Vector())/4
        tile([start,start+1,start+2,start+3],band,True,Vector((middle.x,middle.y-60,0 if j < 2 else -160)))
start = len(verts) # The back, for the sun.
for a,b in zip(rows[0],rows[-1]):
    verts.extend([tuple(a),tuple(b)])
for i in range(len(rows[0])-1):
    tile([start+2*i,start+2*i+1,start+2*i+3,start+2*i+2],seal,False,Vector((0,0,1)))


def button(p, r, tall, color, out=TOWARD, n=28):
    """Smooth round bolt head."""
    u = out.orthogonal().normalized()
    v = out.cross(u)
    rings = [[p+out*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*k for i in range(n)] for h,k in
        [(0,1.03),(tall*.2,1)]+[(tall*(.2+.8*sin(a)),cos(a)) for a in [radians(q) for q in (14,28,42,56,70,82)]]]
    solid(rings,color,True)


for u,v in [(1115.7,80),(1180,109),(1400,381),(1426.7,447),(1449,515),(1468,582),(1483,651),(1495.7,721),(1506,789),(1511,858),(1514,930)]:
    p = lift(u,v,FACE)
    for s in (-1,1):
        q = Vector((s*p.x,p.y,p.z))
        lathe(q.x,q.y,[(13.6,FACE-.2),(14.8,FACE-.5),(15.8,FACE+.4)],shroud,28)
        button(q,14,8.4,bolt_)


def mirror(title, first, last, side):
    """Glass that fills the band between two angles, in a thin frame with round corners."""
    t = (first+last)/2
    half = (outer(t)+inner(t))/2*(last-first)/2
    def ring_(grow, z):
        out = []
        w = half+grow
        for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(9):
                a = tau/4*(i+j/8)
                x, y = sx*(w-15)+(15)*cos(a), (sy,15*sin(a))
                turn = t+(last-first)/2*x/half
                h = (outer(turn)-inner(turn))/2+grow
                r = (outer(turn)+inner(turn))/2+y[0]*(h-15)+y[1]
                p = lift(HUB[0]+r*sin(turn),HUB[1]-r*cos(turn),z)
                out.append(Vector((side*p.x,p.y,p.z)))
            # Points along the straight sides, so that they follow the bow.
            if i in (0,2):
                for j in range(1,14):
                    x = (w-15)*(1-2*j/14)*(1 if i == 0 else -1)
                    turn = t+(last-first)/2*x/half
                    h = (outer(turn)-inner(turn))/2+grow
                    r = (outer(turn)+inner(turn))/2+sy*h
                    p = lift(HUB[0]+r*sin(turn),HUB[1]-r*cos(turn),z)
                    out.append(Vector((side*p.x,p.y,p.z)))
        return out
    loops = [ring_(3,FACE+4),ring_(3,FACE-4),ring_(2.4,FACE-5.4),ring_(1.4,FACE-6),ring_(-1.6,FACE-6),ring_(-2.6,FACE-5),ring_(-3,FACE-2)]
    middle = sum(loops[0],Vector())/len(loops[0])
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        n = len(a)
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            m = (a[i]+b[k])/2-middle
            m.z = 0
            m = m.normalized()
            tile([start,start+1,start+2,start+3],worn if j == 2 else seal,True,[m,m+TOWARD,m+TOWARD*2,TOWARD,TOWARD*2-m,-m+TOWARD][j])
    glass_ = ring_(-2.8,FACE-2.6)
    looking_glass(title,glass_,sum(glass_,Vector())/len(glass_),TOWARD,silver)


mirror('CROWN',radians(-16.4),radians(16.4),1)
mirror('RIGHT',radians(37.2),radians(68.8),1)
mirror('LEFT',radians(37.2),radians(68.8),-1)

# --- Windscreen: a leaning pane in a frame with a round head --------------------------------------------
OUT_ = Vector((0,1.18,-1)).normalized() # From the pane to the pilot.


def pane(offset, y, deep=0):
    """Place on the pane from an enlarged picture of it: half pixels of 2.58 from its middle."""
    u, v = offset/2.581, 140+y/2.581
    a, b, d = ray(973.5+u,v)
    t = (640+178*1.18)/(d-1.18*b)
    return Vector((a*t,b*t,d*t))-OUT_*deep


def curve(points, n):
    """Even spacing on a smooth line through points."""
    pts = [Vector((*p,0)) for p in points]
    fine = []
    for i in range(len(pts)-1):
        p0, p1, p2, p3 = pts[max(i-1,0)], pts[i], pts[i+1], pts[min(i+2,len(pts)-1)]
        for j in range(12):
            t = j/12
            fine.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    fine.append(pts[-1])
    run = [0]
    for p,q in zip(fine,fine[1:]):
        run.append(run[-1]+(q-p).length)
    out = []
    k = 0
    for i in range(n):
        want = run[-1]*i/(n-1)
        while k < len(run)-2 and run[k+1] < want:
            k += 1
        f = (want-run[k])/max(1e-6,run[k+1]-run[k])
        p = fine[k].lerp(fine[k+1],f)
        out.append((p.x,p.y))
    return out


HEAD = curve([(0,60),(120,63),(205,71),(246,88),(280,146),(311,225),(331,300),(334,350),(327,410),(312,470),(292,550),(268,690),(238,860),(207,1010),(196,1070)],56)
POST = [(745,60),(658,245),(575,420),(493,600),(430,800),(370,930),(323,1060),(318,1085)]
WEB = [(300,1085),(302,1060),(322,800),(344,600),(368,460),(424,330),(486,200),(560,60)][::-1]
for s in (-1,1):
    mir = lambda p: Vector((s*p.x,p.y,p.z))
    grown = []
    for i,(x,y) in enumerate(HEAD):
        a, b = HEAD[max(i-1,0)], HEAD[min(i+1,len(HEAD)-1)]
        n = Vector((b[1]-a[1],a[0]-b[0],0)).normalized()
        grown.append((x+n.x*24,y+n.y*24))
    ahead = Vector((0,0,1))
    skin([[mir(pane(x,y,40)) for x,y in HEAD],[mir(pane(x,y)) for x,y in HEAD]],strip_,True)
    skin([[mir(pane(x,y)) for x,y in HEAD],[mir(pane(x,y)) for x,y in grown]],strip_,False)
    skin([[mir(pane(x,y)) for x,y in grown],[mir(pane(x,y,16)) for x,y in grown]],post,True)
    # Web between the head and the post, and the back of it for the sun.
    side_ = curve([(0,20),(260,28),(470,60),(620,130),(658,245),(575,420),(493,600),(430,800),(370,930),(323,1060),(318,1085)],56)
    skin([[mir(pane(x,y,16)) for x,y in grown],[mir(pane(x,y,16)) for x,y in side_]],post,False)
    skin([[mir(pane(x,y,44)) for x,y in HEAD],[mir(pane(x,y,44)) for x,y in side_]],seal,False,-OUT_)
    # Beam along the side window: a channel with two flanges.
    a_, b_ = curve(WEB,30), curve(POST,30)
    rows = []
    for (x0,y0),(x1,y1) in zip(a_,b_):
        sec = [(0,12),(0,-30),(.12,-30),(.13,-18),(.86,-18),(.87,-30),(1,-30),(1,40)]
        rows.append([mir(pane(x0+(x1-x0)*k,y0+(y1-y0)*k,h)) for k,h in sec])
    solid([[tuple(p) for p in r] for r in rows],post,False)
    run = [mir(pane(x1,y1,4)) for x1,y1 in b_]
    tube(run,5.4,seal,10)
    for k in (.06,.93):
        line_ = [mir(pane(x0+(x1-x0)*k,y0+(y1-y0)*k,-30)) for (x0,y0),(x1,y1) in zip(a_,b_)]
        for p,_ in spaced(line_,26,10):
            dome(p,OUT_,2.3,bolt_,.5,10)
    for i in (4,7,10): # Holes that lighten its upper end.
        (x0,y0),(x1,y1) = a_[i], b_[i]
        p, q = mir(pane(x0+(x1-x0)*.5,y0+(y1-y0)*.5,-18.6)), mir(pane(*[(a_[i+1][k]+b_[i+1][k])/2 for k in (0,1)],-18.6))
        d = (q-p).normalized()
        n = d.cross(OUT_)
        circle = [p+d*(9*sin(j*tau/20)+(7 if sin(j*tau/20) > 0 else -7))+n*9*cos(j*tau/20) for j in range(20)]
        start = len(verts)
        verts.extend(tuple(c) for c in circle)
        tile(list(range(start,start+20)),shroud,False,OUT_)
    # Cable of the instruments on it.
    p, q = mir(pane(a_[16][0]+20,a_[16][1],-34)), mir(pane(a_[27][0]+30,a_[27][1],-34))
    tube([p.lerp(q,t)+OUT_*4*sin(t*pi*3) for t in [i/12 for i in range(13)]],2.4,seal,8)

    # --- Foot of the side window, from the nose to the bow, and the wall below it ----------------------------
    foot = [(0,184,1056),(168,184,1050),(250,194,1030),(330,216,976),(370,243,884),(379,266,760),(381,300,612),(392,344,566),(400,SILL+4,548),(422,SILL+10,500),(440,SILL+12,460)]
    foot = [Vector((s*x,y,z)) for x,y,z in foot]
    path_ = []
    for a,b in zip(foot,foot[1:]):
        path_ += [a.lerp(b,i/4) for i in range(4)]
    path_.append(foot[-1])
    tube(path_,8.6,post,12)
    def below(dx, dy, dz=0):
        return [p+Vector((s*dx*min(1,abs(p.x)/300),dy,dz)) for p in path_]
    skin([path_,below(-4,14),below(10,34),below(84,74),below(158,150),below(168,300),below(168,520)],post)
    skin([below(20,-6,8),below(108,104,16),below(178,176,16),below(186,300,16),below(186,540,16)],seal,False,Vector((s,-.2,.6)))
    for p,_ in list(spaced(below(-3.6,20),36,20)):
        dome(p,Vector((-s,-.3,-.6)),2.6,bolt_,.5,10)
    # Hoses that follow the frame from the nose, with their clamps.
    for k in range(2):
        run = [Vector((s*(x-k*2),y+k*21,z)) for x,y,z in ((352,262,860),(384,282,770),(396,318,690),(412,372,618),(438,430,560),(452,470,520))]
        tube(flowing(run),8.6,seal,16)
        for i in (1,2,3):
            q, d = run[i], (run[i+1]-run[i-1]).normalized()
            rod(tuple(q-d*7),tuple(q+d*7),10.6,band,18)

# Deck under the windscreen.
skin([[Vector((x,y,z)) for x in (-270,-150,0,150,270)] for y,z in ((178,968),(186,1050),(187,1075))],post,False,Vector((0,-1,0)))
box(0,230,1062,560,90,10,shroud)
# Keeps the sky out of the nose. Its ends drop, or they would stand above those of the hood.
skin([[Vector((x,top if y is None else y,z)) for x,top in ((-420,250),(-340,215),(-270,190),(0,186),(270,190),(340,215),(420,250))]
      for y,z in ((None,1078),(420,1100),(760,1110))],seal,False,Vector((0,0,-1)))

# --- Accelerometer and standby compass on the posts, the indexers under them --------------------------------
Z = 726
for s in (-1,1):
    x, y = s*137, -47
    with turned(x,Z,s*radians(5)):
        box(x,y,Z,64,66,74,post,3,bevel=2)
        box(x,y,Z-1.6,60,62,3,panel,2.4,bevel=1)
        corners_ = [(a,b) for a in (-25,25) for b in (-26,26)]
        for a,b in corners_:
            phillips(x+a,y+b,Z-1.6,2.6,bolt_)
        # Hood around the lights.
        sec = [[(x+u*k,3+v*q,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for k,q,z in ((25,15,Z-10),(23,13.4,Z-9.6),(22,13,Z+18),(24,14.6,Z+18.4),(25,15.4,Z+40))]
        solid([sec[4],sec[0]],black)
        skin([[Vector(p) for p in r+r[:1]] for r in sec[:4]],black,False)
        box(x,3,Z+17,44,26,2,shroud)
        if s < 0:
            lathe(x,y,[(24.6,Z+1),(25,Z-2),(26,Z-4.4),(28.6,Z-4),(30,Z-1.6)],boot,48)
            disc(x,y,Z-2,25,face,.6)
            g = lambda v: 248+v*22.9
            for i in range(-8,21):
                a = radians(g(i/2))
                k = .80 if i%2 == 0 else .88
                line(x+sin(a)*24*k,y-cos(a)*24*k,x+sin(a)*24,y-cos(a)*24,Z-2.4,white,1 if i%2 == 0 else .7)
                if i%4 == 0:
                    label(x+sin(a)*24*.6,y-cos(a)*24*.6,Z-2.2,str(i//2),6.4,white)
            label(x,y-6.4,Z-2.2,'ACCELERATION',2.6,white)
            label(x,y+7,Z-2.2,'G UNITS',2.6,white)
            for name,z,w,color in [('G PEAK',Z-3.4,1.2,ivory),('G',Z-4.4,2.2,white)]:
                first = len(faces)
                plate([(x-w,y+5),(x+w,y+5),(x+w*.7,y-16),(x,y-22),(x-w*.7,y-16)],z,.6,color)
                if name == 'G':
                    disc(x,y,z-.8,3.4,rim,1.2)
                moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))
            disc(x-22,y+22,Z-9,4.6,boot,8)
        else:
            lathe(x,y,[(24,Z+1),(24.4,Z-2.4),(25.6,Z-5),(28.4,Z-4.6),(30.4,Z-1.6)],panel,48)
            disc(x,y,Z-1.8,25,panel,.6)
            box(x,y+1,Z-2.6,42,28,1,shroud,4)
            screen('WHISKEY',x,y+1,Z-2.9,40,25,crt)
            for u in (-1,1):
                phillips(x+u*13,y+19,Z-2.2,2.4,bolt_)
        for i in range(3):
            if s < 0:
                break
            name, word, col = [('Ready','READY','786f96'),('Air','LATCH','397b55'),('Disconnect','DISC','92322a')][i]
            label(x,-5.4+i*8.4,Z+15,word,6.4,paint('Refuel'+name,col))
        if s < 0:
            ring(x,3,Z+14.6,4,1.4,paint('AoaOnSpeed','2c6531'),.6,30)
            for v,mat in [(1,paint('AoaLow','ffd761',1.8)),(-1,paint('AoaHigh','832b25'))]:
                for u in (-1,1):
                    line(x+u*1.4,3+v*(5.6 if v < 0 else 11.4),x+u*4.8,3+v*(11.4 if v < 0 else 5.6),Z+14.6,mat,1.7)

# --- Sills of the canopy, the walls below, and the handles that open it ------------------------------------
def level(z):
    """Height of the canopy rail: it rises behind the bow."""
    return 372+22*ease((z-300)/260)


stations = [-500+i*22 for i in range(48)]+[552]
for s in (-1,1):
    def along(places):
        return [[Vector((s*x,level(z)+y,z)) for z in stations] for x,y in places]
    rail = [(424,24),(422,8),(423,-6),(428,-15),(438,-20),(454,-22),(476,-20),(490,-10),(494,6)]
    skin(along(rail),pad,True,None)
    skin(along([(494,6),(500,10),(506,60)]),seal,True,Vector((s,-1,0)))
    skin(along([(424,24),(430,26),(431,30)]),shroud,False)
    skin(along([(431,29),(427,31),(426,46),(428,50),(432,54),(435,84),(438,88),(446,90)]),band,True)
    for p,_ in list(spaced(along([(425.6,38)])[0],74,30)):
        rod(tuple(p+Vector((s*2,0,0))),tuple(p-Vector((s*3.4,0,0))),5.4,bolt_,6)
        rod(tuple(p-Vector((s*3.4,0,0))),tuple(p-Vector((s*4.4,0,0))),3.4,steel,14)
    for y,far in ((72,43),):
        for p,_ in list(spaced(along([(434,y)])[0],far,40)):
            dome(p,Vector((-s,0,0)),5.6,band,1.6,16)
    # Cloth on the wall, quilted along the diagonals.
    fall = []
    corner_ = [(442,84),(470,94),(512,114),(544,156),(560,212),(568,284)]
    for (x,y),(u,v) in zip(corner_,corner_[1:]):
        n = max(1,round(hypot(u-x,v-y)/7.6))
        fall += [(x+(u-x)*i/n,y+(v-y)*i/n) for i in range(n)]
    fall.append(corner_[-1])
    fine = [-500+i*7.6 for i in range(139)]
    rows, run = [], 0
    for k,(x,y) in enumerate(fall):
        run += hypot(x-fall[k-1][0],y-fall[k-1][1]) if k else 0
        row = []
        for z in fine:
            puff = 6*abs(sin((z+run)*pi/84)*sin((z-run)*pi/84))**.42*min(1,k/2)*min(1,(len(fall)-1-k)/8)
            row.append(Vector((s*(x-puff),level(z)+y-puff*.5,z)))
        rows.append(row)
    skin(rows,quilt)
    for z in ((40,-130) if s > 0 else (-190,)): # Patches that hold charts.
        skin([[Vector((s*(x-9),level(q)+y,q)) for q in (z-34,z+34)] for x,y in ((541,150),(550,174),(557,196),(562,220))],pad,False,Vector((-s,0,0)))
    # Grab handle, its ring, and the bolt of the rail.
    lie = lambda y, z: level(z)+y
    for z in (214,356):
        rod((s*434,lie(70,z),z),(s*408,lie(70,z),z),9,band,16)
    rod((s*408,lie(70,190),190),(s*408,lie(70,372),372),12,band,28)
    for i in range(17):
        z = 206+i*9.4
        rod((s*408,lie(70,z),z),(s*408,lie(70,z+5.4),z+5.4),13.4,boot,28)
    for z in (188,374):
        rod((s*408,lie(70,z-3),z-3),(s*408,lie(70,z+3),z+3),15,band,28)
    tube([Vector((s*(408-3*sin(a)),lie(86+16*sin(a),380),386+16*cos(a))) for a in [tau*i/20 for i in range(21)]],1.8,steel,8)
    rod((s*444,lie(62,492),492),(s*414,lie(62,492),492),6.4,steel,18)
    rod((s*430,lie(62,492),492),(s*422,lie(62,492),492),12,steel,6)
    rod((s*433,lie(62,492),492),(s*430,lie(62,492),492),15,steel,28)
    if s > 0: # Reading lamp on its clamp.
        for r,z0,z1,mat in ((25,30,112,band),(26.4,26,32,seal),(23,-12,28,band),(27,-4,14,steel),(18,-52,-10,band),(12,-66,-50,seal)):
            rod((s*428,540,z0),(s*428,540,z1),r,mat,40)
        box(s*446,512,-2,20,60,22,band,3)
        for y in (512,568):
            rod((s*(428-12),y,6),(s*(428+30),y,6),3.4,steel,12)
    skin(along([(506,60),(588,96),(592,420)]),seal,False,Vector((s,0,0)))
    # Foot of the bow beside the strap: the dark box under its seal, a raised cover with a recess
    # and the brace with its three bolts.
    def cheek(points, z, depth, color):
        # Along the lines of sight, so that only its face shows.
        solid([[(s*q.x,q.y,q.z) for q in (lift(u,v,FACE+d) for u,v in points)] for d in (z,z+depth)],color)
    cheek([(1412,842),(1430,812),(1466,806),(1492,850),(1512,940),(1512,1040),(1503,1062),(1452,984),(1413,916)],4,60,post)
    cheek([(1446,830),(1500,836),(1516,900),(1516,1016),(1502,1046),(1454,1006)],-14,20,band)
    cheek([(1461,930),(1494,934),(1498,1000),(1466,976)],-14.6,1,shroud)
    cheek([(1452,778),(1464,774),(1474,780),(1484,836),(1486,880),(1480,902),(1470,896),(1450,846)],-24,12,band)
    for u,v in ((1464,790),(1473,842),(1475,882)):
        q = lift(u,v,FACE-24)
        dome(Vector((s*q.x,q.y,q.z)),Vector((0,0,-1)),4.4,bolt_,2.4,20)
    # Yellow strap: down on both sides from its bolt, closed to a point.
    xs = [(385,308),(385,292),(387.4,283),(392,276.4),(398.5,274),(405,276.4),(409.6,283),(412,292),(412,308),(412,362),(410.6,402),(406,428),(402,436),(396.6,428),(388.6,402),(385.6,362)]
    n = len(xs)
    for z0,z1 in ((488,528),):
        inner_ = []
        for i,(x,y) in enumerate(xs):
            a, b = xs[i-1], xs[(i+1)%n]
            nrm = Vector((b[1]-a[1],a[0]-b[0],0)).normalized()
            inner_.append((x-nrm.x*3.2,y-nrm.y*3.2))
        if sum(a*d-b*c for (a,b),(c,d) in zip(xs,xs[1:]+xs[:1])) < 0:
            raise RuntimeError('The strap runs the wrong way')
        for loop,flip_ in ((xs,1),(inner_,-1)):
            start = len(verts)
            for z in (z0,z1):
                verts.extend([(s*x,y,z) for x,y in loop])
            middle = Vector((s*398.5,340,508))
            for i in range(n):
                j = (i+1)%n
                m = (Vector(verts[start+i])+Vector(verts[start+j]))/2-middle
                a, b = Vector((*loop[i],0)), Vector((*loop[j],0))
                nrm = Vector(((b-a).y*s,-(b-a).x,0))*flip_
                tile([start+i,start+j,start+n+j,start+n+i],rescue,True,nrm)
        for z,away in ((z0,-1),(z1,1)):
            start = len(verts)
            for loop in (xs,inner_):
                verts.extend([(s*x,y,z) for x,y in loop])
            for i in range(n):
                j = (i+1)%n
                tile([start+i,start+j,start+n+j,start+n+i],rescue,False,Vector((0,0,away)))
    rod((s*398.5,292,482),(s*398.5,292,548),6,steel,20)
    rod((s*398.5,292,478),(s*398.5,292,486),10.6,steel,6)
    rod((s*398.5,292,486),(s*398.5,292,488),12.6,worn,24)
    # Its placard, on the leg that looks at the pilot.
    start, first = len(verts), len(faces)
    box(0,0,0,37,50,1.6,black,1.4,bevel=.4)
    label(0,0,0,'MANUAL\nCANOPY\nOPENING\nASSIST',7.8,white)
    for i in range(start,len(verts)):
        a, b, d = verts[i]
        verts[i] = (s*(383.6+d),326+b,508-s*a)

# --- Rear frame of the canopy, and the shelf behind the seat -------------------------------------------------
REAR = -500
arch = []
for i in range(41):
    a = tau/2*i/40
    c, d = cos(a), sin(a)
    arch.append((abs(c)**.8*(1 if c > 0 else -1)*484,level(REAR)-10-(level(REAR)+232)*d**.85))
arch = [(484,720)]+arch+[(-484,720)]
rows = [[Vector((x*k,(y-60)*k+60,REAR+h)) for x,y in arch] for h,k in ((8,1.03),(6,.985),(-4,.965),(-40,.955),(-50,.965),(-54,1.03))]
skin(rows,band)
for i in range(4,39,2):
    x, y = arch[i]
    p = Vector((x*.962,(y-60)*.962+60,REAR-20))
    dome(p,-Vector((x,y-60,0)),5,bolt_,.5,12)
skin([[Vector((x,y,z)) for x in (-500,-260,0,260,500)] for y,z in ((level(REAR)+20,REAR-40),(level(REAR)+26,REAR-6),(760,REAR+2))],post,False)

build('Warthog canopy','models/interior/warthog_canopy.glb','Warthog_canopy',station='seat',lit=True)

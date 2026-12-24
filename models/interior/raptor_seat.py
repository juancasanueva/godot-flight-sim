"""F-22A ejection seat: the sheet metal pan with its side firing handles, cushions, harness and head box,
and what is around it: the floor, the wells of the feet with their pedals, and the bulkhead behind.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians, hypot
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import lettering
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'a3abae'),(rail,'35383b'),(rim,'5b5f62'),(plate,'2f3133'),(rubber,'252628'),(nickel,'b9bab7'),(safety,'cf9a1e'),(ink,'d9e0de'),(red,'a92f1f')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '0e0f10', .02, .95, .02)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
fleece = paint('Worn cushion', '4a4a47', .0, .95)
hem = paint('Cushion seam', '232425', .0, .9)
cover = paint('Seat cover', '333537', .0, .85)
piping = paint('Cover seams', '232425', .0, .85)
belt = paint('Blue webbing', '69705f', .0, .85)
thread = paint('Trim', '2a2b2b', .0, .9)
pad = paint('Head pads', '3b3c3e', .02, .75)
casting = paint('Seat castings', '4b4f53', .3, .5)
caps = paint('Legend caps', '262829', .0, .5)
fitting = paint('Brushed steel', '94989a', .5, .4)
pan_ = paint('Worn enamel', '788592', .2, .5)
ground = paint('Floor', '50555a', .2, .6)
wall = paint('Inner wall', '26282a', .1, .75)
sheet_ = paint('Side panels', '34373a', .1, .65)
orange = paint('Orange band', 'b8622a', .05, .5)
card_ = paint('Channel card', 'b3b6b4', .0, .7)
sleeve = paint('Braided sleeve', '8d8674', .0, .8)
gold = paint('Brass', '94703a', .6, .35)

FLOOR, BACK, FRONT = -1050, -522, 982
dice = Random(5)


# --- Shapes ------------------------------------------------------------------------------------------------
def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def quad(points, coat, toward):
    """Flat face that looks the given way."""
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


def ccw(points):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    return points if area > 0 else points[::-1]


def pill(x, y, w, h, r=None, steps=5):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def holed(outline, holes, coat, z=0, deep=3, inside=None):
    """Sheet with openings and their cheeks."""
    outline = ccw(outline)
    holes = [ccw(h) for h in holes]
    pts = outline+[p for h in holes for p in h]
    first = len(vertices)
    vertices.extend(frame_() @ Vector((*p,z)) for p in pts)
    for a,b,c in tessellate_polygon([[Vector((*p,0)) for p in ring] for ring in [outline]+holes]):
        (x0,y0),(x1,y1),(x2,y2) = (pts[i] for i in (a,b,c))
        turn = (x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
        if abs(turn) > 1e-6:
            face((first+a,first+b,first+c) if turn > 0 else (first+a,first+c,first+b),coat)
    for ring,sign in [(outline,1)]+[(h,-1) for h in holes]:
        n, k = len(ring), len(vertices)
        for h in (z,z-deep):
            vertices.extend(frame_() @ Vector((*p,h)) for p in ring)
        for i in range(n):
            j = (i+1)%n
            four = (k+i,k+n+i,k+n+j,k+j)
            face(four if sign > 0 else four[::-1],coat if sign > 0 or inside is None else inside)


def rivet(x, y, z=0, r=3, coat=None, h=1, n=8):
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    coat = pan_ if coat is None else coat
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def fast(x, y, r=4.2, z=0, coat=None):
    """Flush screw, its slot filled with dirt."""
    turned(x,y,[(r+1.5,z),(r+1.3,z+1),(r+.4,z+1.3),(r,z+.5)],casting if coat is None else coat,16)
    disk(x,y,z+1.2,r,1,fitting,16)
    with local(x,y,z+1.35,(x*.7+y*1.3)):
        stroke(-r*.74,0,r*.74,0,0,1.1,shroud)


def chips(points, z, n, coat=None, w=(.4,1.1), long_=(1,8)):
    """Bare metal along the edge of a part."""
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1], points[i]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 3:
            continue
        k, d = dice.random()*.8, dice.uniform(*long_)/long
        nx, ny = -(b[1]-a[1])/long*.7, (b[0]-a[0])/long*.7
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.08,dice.uniform(*w),steel if coat is None else coat)


def hoop_solid(outer, inner, thick, coat, edge=2.2):
    """Flat ring between two outlines with the same number of points, its edges broken."""
    n = len(outer)
    def inset(pts, k):
        out = []
        for i,(x,y) in enumerate(pts):
            (a,b),(c,d) = pts[i-1], pts[(i+1)%n]
            t = Vector((c-a,d-b)).normalized()
            out.append((x-t.y*k,y+t.x*k))
        return out
    rows = [(outer,-thick/2+edge),(outer,thick/2-edge),(inset(outer,edge*.3),thick/2-edge*.3),(inset(outer,edge),thick/2),(inset(inner,-edge),thick/2),(inset(inner,-edge*.3),thick/2-edge*.3),(inner,thick/2-edge),(inner,-thick/2+edge),(inset(inner,-edge),-thick/2),(inset(outer,edge),-thick/2)]
    first = len(vertices)
    for pts,z in rows:
        vertices.extend(frame_() @ Vector((*p,z)) for p in pts)
    for k in range(len(rows)):
        m = (k+1)%len(rows)
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+k*n+j,first+m*n+j,first+m*n+i),coat,k not in (3,8))


def corrugated(points, r, coat, n=6, step=7.4):
    run = arc(points,n)
    tube(run,r*.9,coat,12)
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,12)


def side_view(s, x, y, z, lean=0):
    """Frame of a part beside the pilot, read from the seat: up is up, the third axis points inboard. A
    positive `lean` moves its top outboard."""
    return local(s*x,y,z,-s*tau/4), local(0,0,0,tau/4-lean,'X')


# --- Floor, wells of the feet, bulkheads ----------------------------------------------------------------------------
quad([(-300,BACK,FLOOR-12),(300,BACK,FLOOR-12),(300,FRONT+4,FLOOR-12),(-300,FRONT+4,FLOOR-12)],wall,(0,0,1))
quad([(-300,BACK,FLOOR-20),(300,BACK,FLOOR-20),(300,FRONT+4,FLOOR-20),(-300,FRONT+4,FLOOR-20)],wall,(0,0,-1))
for s in (-1,1):
    a, b = sorted((s*110,s*236))
    for y,l in ((560,196),(762,204),(930,104)):
        box((a+b)/2,y,FLOOR,b-a,l,8,ground,4)
        for u in (a+9,b-9):
            for v in (-l/2+9,l/2-9):
                with local(u,y+v,FLOOR):
                    fast(0,0,3.8,-.4)
    # Raised ribs under the heel, rubbed bright, and the marks of many boots.
    for i in range(13):
        box((a+b)/2,600+i*21,FLOOR+2,b-a-34,5,3,ground,1)
        for _ in range(3):
            x = (a+b)/2+dice.gauss(0,20); l = dice.uniform(5,22)
            stroke(x-l/2,600+i*21,x+l/2,600+i*21,FLOOR+2.1,dice.uniform(1,3),fitting)
    for _ in range(46):
        x, y, t, l = (a+b)/2+dice.gauss(0,24), dice.uniform(480,960), dice.uniform(1,2.1), dice.uniform(4,26)
        stroke(x,y,x+l*cos(t),y+l*sin(t),FLOOR+.1,dice.uniform(.3,1.1),dice.choice((fitting,rim)))
    # Outer wall of the well with its frames, and a wire that crosses it.
    quad([(s*237,688,FLOOR-12),(s*237,FRONT,FLOOR-12),(s*237,FRONT,-470),(s*237,688,-470)],sheet_,(-s,0,0))
    quad([(s*254,688,FLOOR-12),(s*254,FRONT,FLOOR-12),(s*254,FRONT,-470),(s*254,688,-470)],sheet_,(s,0,0))
    for y in (735,835,935):
        box(s*233,y,-480,8,20,560,sheet_,2)
    for k in range(3):
        z = -700-k*26
        tube(arc([(s*231,692,z),(s*226,780,z-6),(s*229,880,z+4),(s*226,980,z-4)],5),5-k,rubber if k else casting,9)
    # Side of the pedestal's foot, in shadow.
    quad([(s*106,560,FLOOR-12),(s*106,FRONT,FLOOR-12),(s*106,FRONT,-540),(s*106,560,-700)],wall,(s,0,0))
quad([(-300,FRONT,FLOOR-12),(300,FRONT,FLOOR-12),(300,FRONT,-466),(-300,FRONT,-466)],sheet_,(0,-1,0))
quad([(-300,FRONT+16,FLOOR-12),(300,FRONT+16,FLOOR-12),(300,FRONT+16,-466),(-300,FRONT+16,-466)],sheet_,(0,1,0))
quad([(-106,560,FLOOR-12),(106,560,FLOOR-12),(106,560,-1000),(-106,560,-1000)],wall,(0,-1,0))
for x in (-215,-150,150,215):
    for i in range(9):
        with local(x,FRONT,-560-i*52), local(0,0,0,tau/4,'X'):
            rivet(0,0,0,3.4,fitting if i%3 else sheet_)
    box(x,FRONT-5,-500,12,10,540,sheet_,1.5)

# --- Pedals: cast frames with windows, on two arms ---------------------------------------------------------------------
for s in (-1,1):
    with local(s*168,874,-704), local(0,0,0,tau/4-.30,'X'):
        out = pill(0,0,104,132,13,5)
        gaps = [pill(u,v,38,22,4,3) for u in (-22,22) for v in (-42,-14,14,42)]
        holed(out,gaps,casting,0,13)
        tube([(x,y,.6) for x,y in out+out[:1]],2.6,casting,8)
        for u,v in ((0,-28),(0,0),(0,28)):
            fast(u,v,3,.2)
        for v in (-56,-28,0,28,56): # The webs shine where the soles rub.
            for _ in range(5):
                x, l = dice.uniform(-40,30), dice.uniform(5,22)
                stroke(x,v+dice.uniform(-2,2),x+l,v+dice.uniform(-2,2),.12,dice.uniform(.5,1.6),fitting)
        box(0,-70,4,108,12,22,casting,3)
        rod((-60,-70,-8),(60,-70,-8),7,fitting,18)
    for u in (-46,46):
        tube(arc([(s*168+u,896,-770),(s*168+u,934,-850),(s*168+u,950,-960),(s*168+u,940,-1050)],5),8,casting,12)
    box(s*168,944,-1010,118,40,34,casting,5)
    tube([(s*168,930,-790),(s*168,976,-740)],6,fitting,12)

# --- Pan of the seat ---------------------------------------------------------------------------------------------------------
IN, OUTER = 196, 217 # Sides of the pan, between which it is hollow.
SIDE = [(-150,-655),(236,-655),(292,-690),(330,-778),(344,-880),(330,-1040),(-150,-1040)]
for s in (-1,1):
    f = [(s*IN,y,z) for y,z in SIDE]
    quad(f,pan_,(-s,0,0))
    quad([(s*OUTER,y,z) for y,z in SIDE],pan_,(s,0,0))
    for (a,b),(c,d) in zip(SIDE,SIDE[1:-1]):
        quad([(s*IN,a,b),(s*OUTER,a,b),(s*OUTER,c,d),(s*IN,c,d)],pan_,(0,(c+a)/2-60,(b+d)/2+820))
    # Folded flange on top, worn to bare metal, with its row of rivets.
    tube([(s*(IN-1),y,z) for y,z in SIDE[:5]],2.6,shell,8)
    lo, hi = sorted((s*(IN-2),s*(OUTER+8)))
    box((lo+hi)/2,43,-652.6,hi-lo,384,3,shell,1)
    for i in range(16):
        with local(s*(OUTER+3),-138+i*24.6,-652.6):
            rivet(0,0,0,2.4,fitting if i%3 else shell)
    for _ in range(40):
        y, l = dice.uniform(-140,226), dice.uniform(3,24)
        x = s*dice.choice((IN-1,OUTER+7,OUTER+6.4))
        stroke(x,y,x,min(234,y+l),-652.5,dice.uniform(.5,1.6),steel)
    a, b = side_view(s,IN,0,0)
    with a, b:
        g = lambda y: -s*y
        # Pressed cover over the works of the seat, a pale band across it with the stencilled number.
        body = ccw([(g(y),z) for y,z in ((40,-776),(66,-706),(120,-684),(232,-690),(276,-728),(300,-776))])
        rows = []
        c = (g(170),-740)
        for h,k in ((0,1),(3,.985),(6.4,.95),(8,.90)):
            rows.append([(c[0]+(u-c[0])*k,c[1]+(v-c[1])*k,h) for u,v in rounded(body,22,5)])
        loft(rows,pan_)
        band = ccw([(g(150),-776),(g(134),-687),(g(182),-685.5),(g(202),-776)])
        slab(band,shell,8.3,.6)
        with local(g(168),-731,0,s*1.36):
            say(0,0,'RNC-40718',7.4,8.6,rim)
        for y,z in ((112,-700),(112,-714),(246,-712),(258,-752),(70,-762)):
            rivet(g(y),z,8,3.6,fitting)
        for y,z in ((20,-672),(-40,-672),(-100,-672),(20,-764),(-40,-764),(-100,-764),(266,-690),(306,-760)):
            with local(g(y),z,0):
                fast(0,0,3.6,-.3,pan_)
        # Aft cover plate with a small arrow plaque.
        slab(pill(g(-50),-718,104,70,6,3),pan_,2.4,2.4)
        chips(pill(g(-50),-718,104,70,6,3),2.4,14,shell)
        slab(pill(g(-50),-706,50,18,2,2),caps,3,.8); say(g(-50),-706,'SAFETY PIN\nTHIS HOLE',2.3,3.2)
        turned(g(-50),-730,[(6,2.4),(6,4),(4.6,5)],fitting,20); disk(g(-50),-730,3,4.4,.4,shroud,16)
        for _ in range(26): # Long scratches of buckles.
            y, z, t, l = dice.uniform(-130,280), dice.uniform(-770,-664), dice.uniform(-.5,.5), dice.uniform(5,30)
            if 30 < y < 300 and z < -684:
                continue
            stroke(g(y),z,g(y)+l*cos(t),z+l*sin(t),.1,dice.uniform(.2,.6),shell)
    # Rolls of the leg guard ahead of the pan, their cloth drawn in at the ends, with scraps of black tape.
    a, b = side_view(s,IN+16,0,0,-.10)
    with a, b:
        g = lambda y: -s*y
        slab(ccw([(g(296),-700),(g(340),-650),(g(520),-650),(g(520),-1020),(g(346),-1020),(g(352),-880)]),pan_,0,3)
        for i in range(6):
            y0, z0 = 322+i*8, -690-i*56
            axis = (Vector((g(y0+158),z0+66,0))-Vector((g(y0+24),z0-24,0)))
            start = Vector((g(y0+24),z0-24,0))
            u = axis.normalized(); w = Vector((-u.y,u.x,0))
            if w.y < 0:
                w = -w
            n, m = 10, 26
            first = len(vertices)
            for j in range(m+1):
                t = j/m
                r = 23*max(.02,1-abs(2*t-1)**5)**.5*(1+.035*sin(t*31+i)*(abs(2*t-1) > .5))
                for k in range(n+1):
                    q = -tau/4+k*tau/2/n
                    vertices.append(frame_() @ (start+axis*t+w*(r*sin(q))+Vector((0,0,.4+r*.72*cos(q)))))
            flip = u.cross(w).z < 0
            for j in range(m):
                for k in range(n):
                    p = first+j*(n+1)+k
                    ids = (p,p+n+1,p+n+2,p+1)
                    face(ids[::-1] if flip else ids,pan_,True)
        for y,z in ((330,-664),(420,-660),(505,-664),(505,-760),(505,-860),(505,-960)):
            with local(g(y),z,0):
                fast(0,0,3.8,-.2,pan_)
# Front of the pan, below the knees.
quad([(-IN,330,-778),(IN,330,-778),(IN,344,-880),(-IN,344,-880)],pan_,(0,1,.3))
quad([(-IN,344,-880),(IN,344,-880),(IN,330,-1040),(-IN,330,-1040)],pan_,(0,1,0))
box(0,334,-776,IN*2,12,5,shell,1.5)
for x in range(-180,181,30):
    with local(x,335,-776):
        rivet(0,0,0,2.4,fitting)
quad([(-IN,-150,-1040),(IN,-150,-1040),(IN,-150,-600),(-IN,-150,-600)],shroud,(0,1,0))
quad([(-IN,-150,-812),(IN,-150,-812),(IN,340,-812),(-IN,340,-812)],shroud,(0,0,1))

# --- Cushion of the seat: a sheepskin, hollowed by the pilot --------------------------------------------------------------------
def woolly(p, big=5, small_=4.4, seed=0):
    """Tufts of a trodden sheepskin."""
    a = noise.noise(Vector((p[0]*.022,p[1]*.022,seed)))*big
    b = abs(noise.noise(Vector((p[0]*.115,p[1]*.115,seed+7))))*small_*2
    return a+b


N, M = 62, 74
first = len(vertices)
W0, Y0, Y1 = 189, -132, 326
for j in range(M+1):
    v = j/M*2-1
    for i in range(N+1):
        u = i/N*2-1
        x, y = u*W0, (Y0+Y1)/2+v*(Y1-Y0)/2
        edge = (max(0,1-abs(u)**9)*max(0,1-abs(v)**12))**.45
        thighs = -11*(cos((abs(x)-88)/62*tau/4)**2 if abs(abs(x)-88) < 62 else 0)*min(1,max(0,(y+60)/160))
        seat = -13*max(0,1-hypot(x/150,(y+20)/120))
        rise = 8*max(0,v)**3
        z = -816+edge*(30+thighs+seat+rise+woolly((x,y)))
        vertices.append(Vector((x,y,z)))
for j in range(M):
    for i in range(N):
        a = first+j*(N+1)+i
        face((a,a+1,a+N+2,a+N+1),fleece,True)
around = pill(0,(Y0+Y1)/2,W0*2-2,Y1-Y0-2,16,4)
tube([(x,y,-808) for x,y in around+around[:1]],2.6,hem,8)


# --- Back, head box and rails ----------------------------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -172-(z+600)*.24


def slab_(x, y, z, w, h, depth, coat, r=6):
    """Upright pressing that follows the lean of the seat."""
    pts = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,3)
    loft([[(x+u*k,lean(z+v)+y+d,z+v*k) for u,v in pts][::-1] for d,k in ((-depth/2,1),(depth/2-1.6,1),(depth/2,.985))],coat,False)


def cushion(x, y, z, w, h, thick, coat, wool=0, across=(), n=34, m=46, seam=True):
    """Cushion that leans with the seat, drawn in by seams across it."""
    first = len(vertices)
    for j in range(m+1):
        v = j/m*2-1
        for i in range(n+1):
            u = i/n*2-1
            edge = (max(0,1-abs(u)**7)*max(0,1-abs(v)**9))**.42
            tuck = sum(max(0,1-abs(v-k)/.045) for k in across)
            p = (x+u*w/2,z+v*h/2)
            crease = 1.5*noise.noise(Vector((p[0]*.03,p[1]*.05,3)))+.9*sin(p[1]*.13+p[0]*.02)*(abs(u) > .55)
            vertices.append(frame_() @ Vector((p[0],lean(p[1])+y+(thick+(woolly(p,4,2.6,3) if wool else crease)-6*tuck)*edge,p[1])))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            face((a,a+n+1,a+n+2,a+1),coat,True)
    if seam:
        around = [(a,lean(b)+y+1,b) for a,b in pill(x,z,w,h,10,4)]
        tube(around+around[:1],2.2,piping,8)


slab_(0,-44,-400,392,760,56,casting,14)
cushion(0,-14,-568,346,410,30,fleece,True,(),52,60)
cushion(0,-14,-306,330,96,34,cover,across=(0,))
for s in (-1,1):
    cushion(s*176,-10,-540,34,370,30,cover,n=10)
    # Side of the seat and its rail, with the rollers.
    slab_(s*205,-50,-330,22,760,86,casting,4)
    slab_(s*205,-4,-330,12,730,10,fitting,2)
    for z in range(-650,40,86):
        with local(s*217,lean(z)-34,z), local(0,0,0,s*tau/4,'Y'):
            fast(0,0,4,0)
    # Lines that climb beside the back: gas, wires.
    tube(arc([(s*188,lean(-690)-2,-690),(s*190,lean(-500)+4,-500),(s*187,lean(-300)+2,-300),(s*176,lean(-160)+6,-160)],6),4.4,fitting,10)
    tube(arc([(s*180,lean(-690)-4,-690),(s*181,lean(-500)-2,-500),(s*178,lean(-300)-2,-300),(s*166,lean(-150),-150)],6),3.4,rubber,8)
    for z in (-600,-450,-300):
        slab_(s*185,8,z,22,12,8,casting,2)

# Head box: a flat drum of sheet metal, two slanted pads, the plates and pitots at its sides.
slab_(0,-20,-170,300,170,72,casting,8)
slab_(0,-34,-20,272,170,72,casting,12)
for s in (-1,1):
    first = len(vertices)
    n, m = 14, 26
    for j in range(m+1):
        v = j/m*2-1
        for i in range(n+1):
            u = i/n
            edge = (max(0,1-abs(2*u-1)**6)*max(0,1-abs(v)**8))**.4
            z = -13+v*70
            vertices.append(Vector((s*(8+u*102),lean(z)+2+u*20+edge*(12+.9*noise.noise(Vector((u*4,z*.05,s)))-4*max(0,1-abs(abs(v)-.36)/.05)),z)))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            ids = (a,a+n+1,a+n+2,a+1)
            face(ids if s > 0 else ids[::-1],pad,True)
    around = [(s*(8+u*102),lean(z)+3+u*20,z) for u,z in [(a/2+.5,-13+b*70) for a,b in pill(0,0,2,2,.12,3)]]
    tube(around+around[:1],2,piping,8)
    # Side plate with its lightening holes, folded forward.
    with local(s*130,0,0,0), local(0,0,0,-s*tau/4), local(0,0,0,tau/4,'X'):
        g = lambda y: -s*y
        outline = [(g(lean(z)+d),z) for z,d in ((-104,-60),(-104,16),(-60,30),(20,26),(58,4),(58,-60))]
        holes = [pill(g(lean(z)-24),z,22,22,11,4) for z in (-70,-30,10)]
        holed(outline,holes,casting,2,4)
        chips(ccw(outline),2,10)
    quad([(s*134,lean(z)+d,z) for z,d in ((-104,-60),(-104,16),(-60,30),(20,26),(58,4),(58,-60))],casting,(s,0,0))
    # Pitot tube on its arm.
    tube(arc([(s*136,lean(20)-34,20),(s*166,lean(26)-26,28),(s*182,lean(30)-6,34)],5),7,casting,12)
    p = Vector((s*184,lean(34)-14,34))
    rod(p,p+Vector((0,74,6)),8.4,casting,18,7.4); rod(p+Vector((0,74,6)),p+Vector((0,100,8)),6,fitting,16,3.4)
    rod(p+Vector((0,99.6,7.9)),p+Vector((0,100.4,8)),2.2,shroud,12)
    for q in (18,54):
        rod(p+Vector((0,q,1.4)),p+Vector((0,q+5,1.8)),9,fitting,18)
    slab_(s*152,10,-190,44,96,50,cover,8)
slab_(0,-26,62,250,10,60,casting,3)


@contextmanager
def on_back(x, z, d):
    """Frame on the front of the seat's back, seen by who looks aft."""
    with local(x,lean(z)+d,z), local(0,0,0,tau/2), local(0,0,0,tau/4-.236,'X'):
        yield


# Plaque on the box under the pads, screws of the box, slots of the shoulder straps.
with on_back(0,-124,16):
    slab(pill(0,0,100,28,2,2),caps,1,1.4); say(0,5.4,'WARNING',3.2,1.3,safety); say(0,-4.8,'CHECK PINS BEFORE FLIGHT',2.2,1.3)
    for u in (-46,46):
        rivet(u,0,1,1.8,steel)
for x in (-104,-62,-20,20,62,104):
    with on_back(x,-242,16):
        fast(0,0,3.8,-.3)
for s in (-1,1):
    for z in (-100,-222):
        with on_back(s*118,z,16):
            fast(0,0,4.4,-.3)
    with on_back(s*52,-147,16):
        holed(pill(0,0,66,26,5,3),[pill(0,0,50,11,3,3)],fitting,2.4,2.4)
        slab(pill(0,0,50,11,3,3),shroud,.2,.2)
        for u in (-28.6,28.6):
            rivet(u,0,2.4,2,steel)
    # Covers of the canisters beside the head box.
    with on_back(s*152,-190,35):
        slab(pill(0,0,34,84,5,3),caps,.8,1.6)
        slab(pill(0,18,24,22,2,2),card_,1.5,.7); say(0,22,'RECOVERY',2,1.7,plate); say(0,16.5,'LOT 04-118',2,1.7,plate)
        for i in range(4):
            box(0,-8-i*8,2,22,3,2.4,casting,.8)
        for v in (-37,37):
            fast(0,v,2.8,.8)

# Bulkhead, its stiffeners, and the shelf with the boxes behind the seat.
quad([(-560,BACK,FLOOR-12),(560,BACK,FLOOR-12),(560,BACK,-330),(-560,BACK,-330)],sheet_,(0,1,0))
quad([(-560,BACK-16,FLOOR-12),(560,BACK-16,FLOOR-12),(560,BACK-16,-330),(-560,BACK-16,-330)],sheet_,(0,-1,0))
quad([(-560,BACK,-330),(560,BACK,-330),(560,BACK-16,-330),(-560,BACK-16,-330)],sheet_,(0,0,1))
for x in (-455,-340,-250,250,340,455):
    box(x,BACK+5,-338,14,10,270,sheet_,1.5)
    for i in range(8):
        for d in (-11,11):
            with local(x+d,BACK,-352-i*32), local(0,0,0,-tau/4,'X'):
                rivet(0,0,0,2.8,fitting if (i+x)%4 == 0 else sheet_)
quad([(-484,BACK,-470),(484,BACK,-470),(484,-476,-470),(-484,-476,-470)],sheet_,(0,0,1))
quad([(-484,-476,-470),(484,-476,-470),(484,-476,-486),(-484,-476,-486)],sheet_,(0,1,0))
for x,w,h in ((-390,120,74),(-282,76,58),(292,92,82),(406,104,64)):
    with local(x,-498,-470):
        loft([[(a,b,d) for a,b in pill(0,0,w-q,40-q,5,3)] for d,q in ((0,0),(h-3,0),(h,4))],plate,False)
        for a in (-1,1):
            fast(a*(w/2-9),0,3.6,h)
        with local(0,20,h*.5), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
            slab(pill(0,2,w*.56,16,1.5,2),card_,1,1); say(0,5,'EQUIPMENT UNIT',2,1.2,plate); say(0,-1,'P/N 77-'+str(3100+int(x)),2,1.2,plate)
    tube(arc([(x-14,-486,-440),(x-6,-468,-452),(x+16,-470,-490),(x+22,-500,-560)],5),4.4,rubber,10)

# --- Firing handles -------------------------------------------------------------------------------------------------------------------------
for s in (-1,1):
    a, b = side_view(s,212,150,-640,.42)
    with a, b:
        # Loop: its near leg is narrow, its top and front broad enough for the stripes.
        corners = [(-92,-4),(84,-4),(96,46),(70,112),(-22,126),(-84,92)]
        holes = [(-66,14),(62,14),(70,46),(52,88),(-16,99),(-61,74)]
        if s > 0:
            outer, inner = [(-u,v) for u,v in corners][::-1], [(-u,v) for u,v in holes][::-1]
        else:
            outer, inner = corners, holes
        outer, inner = rounded(outer,30,6), rounded(inner,16,6)
        hoop_solid(outer,inner,17,safety,3.4)
        n = len(outer)
        # The run that carries the words lies between the two upper corners.
        p, q = ((-70,112),(22,126)) if s > 0 else ((-22,126),(70,112))
        with local((p[0]+q[0])/2,(p[1]+q[1])/2-12.4,8.6,(q[1]-p[1])/(q[0]-p[0])):
            slab(pill(0,0,56,10,1.5,2),rubber,.5,.4); say(0,0,'PULL TO EJECT',4.4,.75)
        # Black bars slant across the broad side, on both sides of the words.
        middle = [Vector(((a+c)/2,(b+d)/2,0)) for (a,b),(c,d) in zip(outer,inner)]
        start = min(range(n),key=lambda i: (middle[i]-Vector(((p[0]+q[0])/2,(p[1]+q[1])/2-12.4,0))).length)
        for way in (-1,1):
            run = [middle[(start+way*i)%n] for i in range(n//2+4)]
            origin = Vector(((p[0]+q[0])/2,(p[1]+q[1])/2-12.4,0))
            ahead = [c for c in run if (c-origin).dot(Vector((q[0]-p[0],q[1]-p[1],0)))*way*(1 if (middle[(start+1)%n]-middle[start-1]).x > 0 else -1) > 0]
            run, gone, k = [origin]+ahead, 0, 0
            for a_,b_ in zip(run,run[1:]):
                step = (b_-a_).length
                while k < 5 and gone+step >= 36+k*11:
                    c = a_.lerp(b_,(36+k*11-gone)/step)
                    u = (b_-a_).normalized(); w = Vector((-u.y,u.x,0))*way
                    slab(ccw([tuple((c+u*(e*way)+w*v)[:2]) for e,v in ((-5,-7),(-1,-7),(5,7),(1,7))]),rubber,8.75,.35)
                    k += 1
                gone += step
        # Rubbed to bare metal along the edges.
        chips(outer,7.4,70,steel,(.7,2.2),(2,12))
        edge_ = [(*o,5.6) for o in outer]
        for _ in range(26):
            i = dice.randrange(n)
            k = dice.randint(1,3)
            run = [Vector(edge_[(i+j)%n]) for j in range(k+1)]
            if sum((x-y).length for x,y in zip(run,run[1:])) > 3:
                tube(run,dice.uniform(.5,1.1),steel,6)
        # Feet of the loop, in their sockets on the pan.
        for u in (-58,54):
            box(u,-6,6,26,22,12,safety,3)
            box(u,-18,9,32,16,18,casting,3)
            fast(u,-17,3.4,9)
    # Dark guard inboard of the handle, its edge folded.
    a, b = side_view(s,203,0,0,.05)
    with a, b:
        g = lambda y: -s*y
        pts = rounded(ccw([(g(y),z) for y,z in ((262,-662),(272,-590),(254,-548),(228,-548),(196,-588),(120,-622),(70,-634),(64,-662))]),12,5)
        slab(pts,caps,4,5); tube([(u,v,3.4) for u,v in pts+pts[:1]],1.2,rim,7); chips(pts,4,16)
        loft([[(u,v,h) for u,v in pts[::-1]] for h in (-1.4,-1.2)][::-1],caps,False)
        for y in (88,140,190,240):
            rivet(g(y),-650,4,2.8,fitting)
        for _ in range(18):
            y, z, t, l = dice.uniform(90,250), dice.uniform(-645,-618), dice.uniform(-.6,.6), dice.uniform(4,18)
            stroke(g(y),z,g(y)+l*cos(t),z+l*sin(t),4.1,dice.uniform(.15,.4),rim)

# --- Emergency release, at the right -----------------------------------------------------------------------------------------------------------
a, b = side_view(1,214,-40,-638,.36)
with a, b:
    outer, inner = pill(0,24,86,62,16,6), pill(0,22,58,34,9,6)
    hoop_solid(outer,inner,13,gold,3)
    with local(0,47.4,6.6):
        slab(pill(0,0,64,12.6,1.5,2),orange,.5,.4)
        for u in (-34,34):
            for k in range(2):
                slab(ccw([(u+k*5-6,-6),(u+k*5-4,-6),(u+k*5+1,6),(u+k*5-1,6)]),rubber,.8,.3)
        say(0,0,'EMERGENCY RELEASE',3.2,.75,rubber)
    chips(outer,5.4,30,steel,(.6,1.6),(2,10))
    for u in (-30,30):
        box(u,-9,8,20,18,16,casting,3); fast(u,-9,3.2,8)

# --- Lever that arms the seat, at the left ------------------------------------------------------------------------------------------------------------
a, b = side_view(-1,216,-10,-642,.30)
with a, b:
    # Housing with its chequered label; the lever lies forward along it, a round pale button at its aft end.
    loft([[(u*k,v*k,h) for u,v in pill(0,16,124,30,7,4)] for h,k in ((-10,1),(9,1),(11,.97))],caps,False)
    slab(pill(4,16,104,21,1,2),safety,11.5,.5)
    for i in range(26):
        for v in (8,24):
            u = -46+i*4
            slab(ccw([(u-1.9,v),(u,v-2.6),(u+1.9,v),(u,v+2.6)]),rubber,11.8,.3)
    slab(pill(4,16,96,9.4,1,2),rubber,11.9,.4); say(4,16,'EJECTION CONTROLS ARMED',4.2,12.2,safety)
    rod((-58,16,4),(-58,16,15),8,fitting,22)
    tube(arc([(-58,20,12),(-50,44,14),(-20,58,14),(34,58,12),(62,46,10)],7),4.4,casting,14)
    loft([oval(66,43,h,r,r,26) for h,r in ((2,7),(8,12),(14,13),(20,11),(23,6))],nickel)
    for u in (-44,48):
        fast(u,4.4,2.6,11)

# --- Harness -------------------------------------------------------------------------------------------------------------------------------------------------
def buckle(x, y, z, turn, tilt=0):
    """Steel frame of a strap, its roller and its catch."""
    with local(x,y,z,turn), local(0,0,0,tilt,'Y'):
        outer, inner = pill(0,0,64,54,9,5), pill(2,0,40,38,5,5)
        hoop_solid(outer,inner,6,fitting,1.6)
        rod((-10,-24,2),(-10,24,2),4.6,steel,16)
        box(16,0,6,20,32,5,casting,3)
        for q in (-9,0,9):
            stroke(10,q,22,q,6.1,1,shroud)
        chips(outer,2.6,12)


def rest(x, y):
    """Height of the sheepskin under a strap."""
    u, v = x/W0, (y-(Y0+Y1)/2)/((Y1-Y0)/2)
    edge = (max(0,1-abs(u)**9)*max(0,1-abs(v)**12))**.45
    thighs = -11*(cos((abs(x)-88)/62*tau/4)**2 if abs(abs(x)-88) < 62 else 0)*min(1,max(0,(y+60)/160))
    return -816+edge*(30+thighs-13*max(0,1-hypot(x/150,(y+20)/120))+8*max(0,v)**3+9)


for s in (-1,1):
    # Lap straps: out of the pan's side, over its cushion.
    for y,x_end,drift in ((70,52,34),(-30,66,-10)):
        run = [(s*193,y-14,-742),(s*190,y-10,-776)]+[(s*x,y+drift*(186-x)/130,rest(x,y+drift*(186-x)/130)+3) for x in (176,150,120,90,x_end)]
        ribbon([(p,(0,1,0)) for p in arc(run)],44,belt)
        if y > 0:
            buckle(s*(x_end-8),y+drift*1.02,rest(x_end-8,y+drift)+8,(0 if s < 0 else tau/2)+s*.24)
        else:
            with local(s*(x_end-6),y+drift,rest(x_end-6,y+drift)+7):
                slab(pill(0,0,46,40,6,4),fitting,4,5); slab(pill(0,0,30,24,4,4),caps,5.6,2); rod((0,0,4),(0,0,9),7,steel,20)
                chips(pill(0,0,46,40,6,4),4,8)
        with local(s*193,y-14,-742,-s*tau/4), local(0,0,0,tau/4,'X'):
            slab(pill(0,2,52,26,5,4),fitting,5,4); fast(0,6,5,5)
    # Shoulder straps: from the box over the pad, to a roller fitting, and down to the lap.
    run = arc([(s*52,lean(-146)+14,-146),(s*52.6,lean(-153)+23,-154),(s*56,lean(-215)+22,-215),(s*62,lean(-262)+26,-262),(s*68,lean(-310)+28,-310),(s*74,lean(-380)+26,-380)])
    ribbon([(p,(1,0,0)) for p in run],44,belt)
    z = -410
    y = lean(z)+27
    with local(s*77,y,z), local(0,0,0,-tau/4-.24,'X'), local(0,0,0,tau/4):
        buckle(0,0,0,0)
    run = arc([(s*79,lean(-436)+25,-436),(s*84,lean(-540)+22,-540),(s*92,lean(-660)+22,-660),(s*96,lean(-740)+34,-742),(s*92,-60,-788),(s*84,10,rest(84,10)+7)])
    ribbon([(p,(1,0,0)) for p in run],44,belt)
    with local(s*83,24,rest(84,24)+9,tau/4):
        slab(pill(0,0,30,48,5,3),fitting,3,4); slab(pill(4,0,10,34,3,3),shroud,3.2,.6)
        chips(pill(0,0,30,48,5,3),3,8)
# Strap between the legs, with the tag of its last inspection.
run = arc([(0,322,-796),(2,308,rest(0,308)+3),(4,270,rest(0,270)+3),(6,190,rest(0,190)+3),(2,120,rest(0,120)+3)])
ribbon([(p,(1,0,0)) for p in run],40,belt)
with local(2,112,rest(0,112)+8):
    slab(pill(0,0,48,34,6,4),fitting,3,4); rod((-20,4,4),(20,4,4),4,steel,14); chips(pill(0,0,48,34,6,4),3,8)
with local(6,226,rest(0,226)+5.2):
    slab(pill(0,0,26,18,1,2),card_,.6,.5); say(0,3,'INSPECTED',2,.8,plate); say(0,-3,'09 - 114',2,.8,plate)

# Hoses at the left hip: air of the suit and oxygen, tied together.
corrugated([(-214,-150,-690),(-206,-108,-640),(-196,-60,-626),(-176,-6,-664),(-168,40,-730),(-150,70,-776)],10.6,rubber)
rod((-150,70,-776),(-140,84,-782),14,casting,22); rod((-140,84,-782),(-134,92,-784),11,fitting,22)
tube(arc([(-206,-150,-676),(-196,-100,-622),(-184,-56,-612),(-164,-6,-652),(-152,30,-720),(-140,50,-772)],6),3.6,sleeve,9)


def drop_unseen(reach=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see."""
    eyes = [Vector((x,y,z)) for x in (-reach[0],0,reach[0]) for y in (-reach[1],0,reach[1]) for z in (-reach[2],reach[2])]
    solid = [i for i,look in enumerate(surfaces) if look[0] != ink]
    tree = BVHTree.FromPolygons(vertices,[faces[i] for i in solid])

    def shown(ids):
        pts = [vertices[v] for v in ids]
        n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
        area = n.length
        if area < 1e-9 or area > keep*2:
            return True
        n /= area
        middle = sum(pts,Vector())/len(pts)
        facing = [e for e in eyes if n.dot((e-middle).normalized()) > -.06]
        if facing and max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36:
            return True # Too long to judge by a few points.
        spots = [middle+n*.05]+[middle.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]
        return any(tree.ray_cast(e,(spot-e).normalized(),(spot-e).length-.12)[0] is None for spot in spots for e in facing)

    place, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if shown(ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Raptor seat', str(Path(__file__).with_suffix('.glb')), 'Raptor', lit=True)

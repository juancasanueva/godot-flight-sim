"""F-14A side consoles: the sloping boards beside the knees in their pale frames, the walls with the
circuit breakers, the panels beside the seat, the throttles in their quadrant and the stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians, sqrt
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'82909c'),(rail,'2b2d30'),(rim,'4b4d4f'),(plate,'26282b'),(ivory,'b9b9b1'),(grip,'1d1e20'),(rubber,'1b1c1e'),(red,'8f1d18'),(nickel,'a9a7a0'),(safety,'d6a11c'),(ink,'d9dbd6')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '8f8f8b', .5, .4)
dial_ = paint('Instrument dial', '17191c', .0, .74)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
throat = paint('Switch boots', '3a2a22', .03, .7)
cream = paint('White keys', 'c4bda8', .05, .5)
engraving = paint('Engraving', 'b9bdb9', .0, .6)
caps = paint('Legend caps', '141516', .0, .5)
casting = paint('Seat castings', '3f4244', .3, .5)
worn = paint('Worn enamel', 'b9c3c8', .08, .6)
handle = paint('Throttle enamel', 'bbbcb4', .08, .45)
olive = paint('Olive drab', '3c3d32', .08, .7)
cloth = paint('Boot cloth', '565550', .0, .9)
sleeve = paint('Braided sleeve', 'b8b2a6', .0, .8)
brass = paint('Brass', '9c7434', .6, .35)
yellow = paint('Yellow tags', 'c9a21e', .0, .6)
lens = paint('Lamp glass', '3e100d', .0, .3)
card_ = paint('Channel card', 'c4ccd0', .0, .7)

DECK, FLOOR = -690, -1000 # Tops of the consoles beside the seat, and the floor.
NEAR, FAR = (236,429,-681), (290,690,-518) # Inboard edge of the boards beside the knees.
TURN = atan2(FAR[0]-NEAR[0],FAR[1]-NEAR[1])
LONG = hypot(FAR[0]-NEAR[0],FAR[1]-NEAR[1],FAR[2]-NEAR[2])
TILT = atan2(FAR[2]-NEAR[2],hypot(FAR[0]-NEAR[0],FAR[1]-NEAR[1]))
WIDE, EDGE = 152, -11


@contextmanager
def knee(s):
    """The board beside a knee: 0 across is its inboard edge, 0 along its middle, 3 the tops of the panels."""
    x,y,z = ((a+b)/2 for a,b in zip(NEAR,FAR))
    with local(s*x,y,z,-s*TURN), local(0,0,0,TILT,'X'), local(0,0,3):
        yield


def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


# --- Fittings -------------------------------------------------------------------------------------------
def tog(u, v, lean=1, side=0, live=None, square=False, long=25, bare=False):
    """Switch with a faceted cream tip, or a square one, in a dark boot."""
    disk(u,v,3.6,8.2,1,caps,28)
    turned(u,v,[(6.8,3.4),(6.8,5.2),(6,6),(4.8,5.8),(4.4,3.8)],casting,28)
    disk(u,v,4,4.8,.4,shroud,20)
    turned(u,v,[(4.2,4),(3.4,7),(2.4,7.6)],throat,18)
    def lever_():
        rod((0,0,0),(0,0,long*.5),2,steel,14,2.4)
        if bare:
            loft([oval(0,0,h,r,r,18) for h,r in finer([(long*.4,2.4),(long*.6,2.8),(long*.86,4),(long*.96,3.6),(long,1.6)])],steel)
        elif square:
            loft([[(a,b,h) for a,b in rounded([(-r,-r),(r,-r),(r,r),(-r,r)],1,3)] for h,r in ((long*.54,4.1),(long*.58,4.7),(long*.97,4.7),(long*1.02,4.1))],cream,False)
        else:
            loft([oval(0,0,h,r,r,8) for h,r in ((long*.42,2.8),(long*.47,3.7),(long*.52,4),(long*.9,4.7),(long*.99,4.4),(long*1.05,3.1))],cream,False)
    if live:
        with part('Switch '+live,u,v,5):
            lever_()
    else:
        with local(u,v,5), local(0,0,0,-lean*.33,'X'), local(0,0,0,side*.33,'Y'):
            lever_()


def push(u, v, name=None, turned_=False):
    """Square cream key with a dished steel cup; the chosen one stands on its corner."""
    box(u,v,4.4,20.6,20.6,3,shroud,3)
    def body():
        loft([[(a,b,h) for a,b in rounded([(-r,-r),(r,-r),(r,r),(-r,r)],3.2,4)] for h,r in ((-2,7.8),(8,7.8),(9.4,7.5),(10,6.9))],cream,False)
        turned(0,0,[(6.4,10.1),(6.1,10.7),(5.6,10.6),(5.2,9.6),(4,9.1),(2.4,8.9),(.1,8.8)],nickel,32)
        disk(3,-2.6,9.4,.7,.3,shroud,10)
    if name:
        with part('Key '+name,u,v,4):
            body()
    else:
        with local(u,v,4,tau/8 if turned_ else 0):
            body()


def stripes(u, v, w, h, sides='tblr', t=5):
    """Yellow and black border: top, bottom, left and right."""
    for side in sides:
        if side in 'tb':
            hazard(u,v+(h/2-t/2)*(1 if side == 't' else -1),w,t,3,8)
        else:
            hazard(u+(w/2-t/2)*(1 if side == 'r' else -1),v,t,h-t*2*(('t' in sides)+('b' in sides))/2,3,8)


def cover(u, v, w, h, hinge=1, high=11, z=3):
    """Red guard over a switch, a lip at the end where the finger lifts it."""
    box(u,v,z+.6,w+5,h+4,2,caps,2)
    for a in (-1,1):
        rod((u+a*(w/2+.6),v+hinge*(h/2-3),z+5),(u+a*(w/2+2.6),v+hinge*(h/2-3),z+5),3,rim,16)
    path = [(-.5,3),(-.5,high*.72),(-.42,high*.96),(-.3,high),(.18,high*.96),(.36,high*.8),(.45,high*.98),(.5,high*.92),(.5,3)]
    loft([[(u+x,v-hinge*k*h,z+q) for k,q in path][::1 if hinge > 0 else -1] for x in (-w/2,w/2)],red,False)
    for k in (.39,.44):
        stroke(u-w*.36,v-hinge*k*h,u+w*.36,v-hinge*k*h,z+high*.98,.9,shroud)


def thumbwheel(x, y, w=36, n=5, first=1):
    """Drum with numbers in a slot of the panel."""
    box(x,y,3.6,w+5,15.6,1,caps,1.5)
    box(x,y,3.8,w+1.6,12.4,.6,shroud)
    for i in range(n):
        q = x-w/2+w*(i+.5)/n
        pts = [(5.8*sin(a),3+4.6*cos(a)) for a in [(k/8-.5)*tau*.46 for k in range(9)]]
        loft([[(q+b*(w/n/2-.6),y+u,k) for u,k in pts[::-1]] for b in (-1,1)],cream,False)
        if i >= n-3:
            say(q,y,str(i-(n-4)),4.6,7.75,plate)


def skirted(x, y, angle=0, r=11, live=None, marks=(), size=2.7, h=12):
    """Grey round skirt with a raised square bar."""
    for degrees,word in marks:
        a = radians(degrees)
        mark(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.6),y+cos(a)*(r+4.6),.6)
        if word:
            say(x+sin(a)*(r+7+len(word)*1.15),y+cos(a)*(r+7.6),word,size)
    disk(x,y,3.8,r+1.2,1,caps,36)
    def body():
        loft([oval(0,0,d,q,q,40) for d,q in ((0,r),(4,r),(5.6,r*.94),(6.2,r*.82))],ivory)
        a, b = r*.34, r*.92
        loft([[(u,v,d) for u,v in rounded([(-p,-q),(p,-q),(p,q),(-p,q)],1.4,3)] for d,p,q in ((6,a,b),(h-1,a*.94,b*.98),(h,a*.8,b*.94))],ivory,False)
        stroke(0,b*.3,0,b*.86,h+.15,1.3,ink)
    if live:
        with part('Switch '+live,x,y,3.4):
            body()
    else:
        with local(x,y,3.4,-radians(angle)):
            body()


def star(x, y, r=9, live=None, angle=0, h=13, n=10):
    """Fluted grey knob."""
    fluted(x,y,angle,r,live,h,n)


def white_knob(x, y, r=7, h=11):
    disk(x,y,3.8,r+1.6,1,caps,28)
    loft([oval(x,y,3+d,q,q,24) for d,q in ((0,r*.9),(h*.25,r),(h*.9,r),(h,r*.86))],cream)


def case(u, v, w, h, name, deep=9, r=9):
    """Window of a live instrument: a cast bezel with a bevel down to the glass."""
    outer = rounded([(-w/2-6,-h/2-6),(w/2+6,-h/2-6),(w/2+6,h/2+6),(-w/2-6,h/2+6)],5,4)
    first = len(vertices)
    def grown(k, r_):
        return rounded([(-w/2-k,-h/2-k),(w/2+k,-h/2-k),(w/2+k,h/2+k),(-w/2-k,h/2+k)],r_,5)
    rows = [(grown(6,5),0),(grown(6,5),deep+3),(grown(5.2,5),deep+3.8),(grown(1.6,r),deep+3.8),(grown(.6,r),deep+3),(grown(-.6,r),deep+.3)]
    n = len(rows[0][0])
    for pts,z in rows:
        vertices.extend(tray_kit.frame @ Vector((u+x,v+y,z)) for x,y in pts)
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            p = first+k*n
            face((p+i,p+j,p+n+j,p+n+i),caps)
    screen(name,u,v,deep,w,h,shroud)
    plank([(u-w/2,v-h/2,deep+1.6),(u+w/2,v-h/2,deep+1.6),(u+w/2,v+h/2,deep+1.6),(u-w/2,v+h/2,deep+1.6)],clear)
    for a in (-1,1):
        for b in (-1,1):
            small(u+a*(w/2+1),v+b*(h/2+1),2.4,deep+3.6)


def drum(u, v, w, h, name, title=''):
    """Counter behind a small window."""
    box(u,v,4.4,w+7,h+6,3,caps,1.5)
    first = len(vertices)
    screen(name,u,v,4.9,w,h,shroud)
    for a,b,c,d in ((0,h/2+1.4,w+5.6,2.8),(0,-h/2-1.4,w+5.6,2.8),(w/2+1.4,0,2.8,h),(-w/2-1.4,0,2.8,h)):
        box(u+a,v+b,6.6,c,d,3,caps,.6)
    if title:
        say(u,v+h/2+8,title,3.2)


def rule(x, y, w):
    mark(x-w/2,y,x+w/2,y,.7)


def bracket(x, y, w, drop=4, gap_=0):
    """Line over two switches with its ends turned down; a gap for the word in the middle."""
    for s in (-1,1):
        mark(x+s*gap_/2,y,x+s*w/2,y,.7)
        mark(x+s*w/2,y,x+s*w/2,y-drop,.7)


# --- Walls between the feet and the knees --------------------------------------------------------------------------
LEAN = .062
HOLE = [(92,-766),(112,-706),(196,-612),(240,-640),(240,-792),(172,-886)] # Along the wall and up.

for s in (-1,1):
    A = Vector((s*(NEAR[0]-EDGE*-1),NEAR[1]-10,0))
    F = Vector((s*(FAR[0]+EDGE),FAR[1],0))
    B = Vector((s*302,772,0))
    top = {0:NEAR[2]-6,1:FAR[2]-6,2:FAR[2]-8}
    way = (F-A).normalized()
    span = (F-A).length
    out = Vector((s*way.y,-s*way.x,0)) # Away from the feet.

    def on(t, z, off=0):
        """Point of the wall; `off` is toward the feet. It leans in on its way down."""
        p = A+way*t-out*off-out*((rise(t)-z)*LEAN)
        return Vector((p.x,p.y,z))

    def rise(t):
        return top[0]+(top[1]-top[0])*t/span

    outline = [(-30,FLOOR-30),(span,FLOOR-30),(span,rise(span)),(0,rise(0)),(-30,rise(0))]
    pts = outline+HOLE
    tris = tessellate_polygon([[Vector((*p,0)) for p in outline],[Vector((*p,0)) for p in HOLE]])
    first = len(vertices)
    vertices.extend(on(*p) for p in pts)
    for a,b,c in tris:
        n = (vertices[first+b]-vertices[first+a]).cross(vertices[first+c]-vertices[first+a])
        face((first+a,first+b,first+c) if n.dot(out) < 0 else (first+a,first+c,first+b),shell)
    # Its last piece, up to the instrument panel, and the skin behind it all.
    def quad(points, coat, toward):
        n = (points[1]-points[0]).cross(points[2]-points[0])
        pts_ = points if n.dot(toward) > 0 else points[::-1]
        start = len(vertices)
        vertices.extend(pts_)
        face(range(start,start+len(pts_)),coat)
    lean = lambda p, z: Vector((*(p-out*((top[1]-z)*LEAN))[:2],z))
    quad([lean(F,FLOOR-30),lean(B,FLOOR-30),lean(B,top[2]),lean(F,top[1])],shell,-out)
    for p,q,h,k in ((A-way*30,F,top[0],top[1]),(F,B,top[1],top[2])):
        quad([lean(p,FLOOR-30)+out*50,lean(q,FLOOR-30)+out*50,lean(q,k)+out*46,lean(p,h)+out*46],shroud,out)
    # Recess with its cheeks and a folded lip around it.
    for (t,z),(u,w) in zip(HOLE,HOLE[1:]+HOLE[:1]):
        middle = Vector((sum(p[0] for p in HOLE)/6,sum(p[1] for p in HOLE)/6,0))
        quad([on(t,z),on(u,w),on(u,w,-42),on(t,z,-42)],casting,on(middle.x,middle.y)-on((t+u)/2,(z+w)/2))
        e = Vector((u-t,w-z,0)).normalized()
        n = Vector((e.y,-e.x,0))
        n = n if n.dot(Vector(((t+u)/2,(z+w)/2,0))-middle) > 0 else -n
        a, b = (t-e.x*2,z-e.y*2), (u+e.x*2,w+e.y*2)
        for k0,k1,o0,o1 in ((0,3,3.4,3.4),(3,15,3.4,1.2)):
            quad([on(a[0]+n.x*k0,a[1]+n.y*k0,o0),on(b[0]+n.x*k0,b[1]+n.y*k0,o0),on(b[0]+n.x*k1,b[1]+n.y*k1,o1),on(a[0]+n.x*k1,a[1]+n.y*k1,o1)],shell,-out)
        tube([on(*a,2.6),on(*b,2.6)],1.5,worn,10)
        long = hypot(u-t,w-z)
        for i in range(max(2,int(long/30))):
            k = (i+.5)/max(2,int(long/30))
            p = on(t+(u-t)*k+n.x*9,z+(w-z)*k+n.y*9,2)
            rod(p,p-out*1.6,2.7,steel if i%3 else casting,12)
    quad([on(*p,-40) for p in HOLE],caps,-out)
    # Circuit breakers: rows that climb with the board, some with yellow collars.
    dice = Random(3+s)
    for i in range(6):
        for j in range(12):
            t, z = 104+i*24.5+j%2*3, -640-j*20.5+i*9
            inside = all(((HOLE[(k+1)%6][0]-HOLE[k][0])*(z-HOLE[k][1])-(HOLE[(k+1)%6][1]-HOLE[k][1])*(t-HOLE[k][0]))/hypot(HOLE[(k+1)%6][0]-HOLE[k][0],HOLE[(k+1)%6][1]-HOLE[k][1]) < -9 for k in range(6))
            if not inside:
                continue
            p = on(t,z,-39)
            q = -out
            rod(p,p+q*9,7.8,rubber,18)
            rod(p+q*9,p+q*13,5.6,yellow if dice.random() < .34 else casting,18)
            rod(p+q*13,p+q*24,4.2,caps,16)
            rod(p+q*24,p+q*26,4,cream if dice.random() < .3 else rim,16,3)
    # Seams and rivets of the sheets.
    for t in (30,span-6):
        for i in range(14):
            z = FLOOR+18+i*24
            if z < rise(t)-12:
                p = on(t,z,0)
                rod(p,p-out*1.4,2.6,shell,12)
    for z in (-902,-968):
        for i in range(9):
            p = on(14+i*31,z,0)
            rod(p,p-out*1.4,2.6,shell,12)
    tube([on(-20,-914,.6),on(span-2,-914,.6)],.7,caps,6)
    # Stiffener that runs down beside the recess.
    for t,z0,z1 in ((62,-700,-960),):
        quad([on(t-9,z0+16,1),on(t+9,z0+30,1),on(t+16,z1,1),on(t-2,z1,1)],shell,-out)
        tube([on(t-9,z0+16,1.6),on(t-2,z1,1.6)],1.1,worn,8)
        for i in range(8):
            p = on(t+4+i*.9,z0+6-i*36,1)
            rod(p,p-out*1.4,2.6,steel,12)

# --- Boards beside the knees ---------------------------------------------------------------------------------------------
for s in (-1,1):
    with knee(s):
        # Pale tray under the units, wider than they are, with the worn corner of its lip.
        lo, hi = sorted((s*EDGE,s*(WIDE+10)))
        loft([[(u,v,h) for u,v in [(lo,-LONG/2-8),(hi,-LONG/2-8),(hi,LONG/2+3),(lo,LONG/2+3)]] for h in (-19,-3)],shell,False)
        loft([[(u,v,h) for u,v in [(s*1.5,-LONG/2-2),(s*(WIDE+1),-LONG/2-2),(s*(WIDE+1),LONG/2),(s*1.5,LONG/2)][::s]] for h in (-6,-2.4)],shroud,False)
        tube([(s*EDGE,-LONG/2-6,-3.6),(s*EDGE,LONG/2+3,-3.6)],1.9,worn,12)
        # Cross rail below them, rubbed bright by the knees.
        loft([[(s*u,-LONG/2+v,h) for v,h in [(-20,-20),(-3,-20),(-3,1.5),(-6,5),(-16,3),(-20,-3)]][::1] for u in ((EDGE-2,WIDE+14) if s > 0 else (WIDE+14,EDGE-2))],shell,False)
        tube([(s*(EDGE-1),-LONG/2-6.4,4.6),(s*(WIDE+13),-LONG/2-6.4,4.6)],1.3,worn,10)
        for i in range(9):
            disk(s*-5.4,-LONG/2+20+i*34,-2.2,2.3,1,steel if i%3 else casting,12)
    # Cap between the board and the instrument panel.
    pts = [(s*(FAR[0]+EDGE-1),FAR[1]-3,FAR[2]),(s*(FAR[0]+168),FAR[1]-38,FAR[2]+2),(s*(FAR[0]+168),772,FAR[2]+8),(s*301,772,FAR[2]-8)]
    plank(pts if s > 0 else pts[::-1],shell)
    plank([(x,y,z-9) for x,y,z in (pts[::-1] if s > 0 else pts)],shroud)
    tube([pts[0],pts[1]],1.6,worn,8)
    for x,y in ((302,724),(346,706),(392,716),(424,700)):
        disk(s*x,y,FAR[2]+3,3.4,6,steel,16)
    # Tubes that run from the beam of the canopy to the top of the board.
    for k,(x,y,z) in enumerate(((427,512,-512),(441,520,-518))):
        a, b = Vector((s*x,y,z)), Vector((s*(438+k*13),690,-498-k*3))
        tube([a,a.lerp(b,.5)+Vector((0,0,4)),b],4.2,steel,14)
        tube([a.lerp(b,-.04),a.lerp(b,.14)],6,cream if k else worn,14)
        tube([a.lerp(b,.8),a.lerp(b,.97)],5.6,steel,14)

with knee(-1):
    # Landing gear, flaps and slats at a glance, and the button that drops the stores.
    slab([(-3,72),(-3,154),(-140,154),(-151,140),(-151,72)])
    for u,v in ((-143,79),(-136,147)):
        fastener(u,v)
    case(-50,112,80,60,'GEAR STATE',9,14)
    stripes(-123,112,46,76,'tlb')
    say(-120,139,'EMERG',3.4)
    say(-120,133,'STORES JETT',2.9)
    turned(-121,108,[(15,3),(15,9),(14,12),(12.4,13),(11.4,12),(11,6)],rubber,40)
    turned(-121,108,[(10.8,5),(10.8,11),(9.8,13),(7,14),(.1,14.2)],lens,36)
    small(-121,84)

    # Gear handle in its slot, with its emergency patch.
    slab([(-3,-24),(-3,70.6),(-151,70.6),(-151,-24)])
    for u,v in ((-10,63),(-10,-16),(-143,63),(-143,-16)):
        fastener(u,v)
    say(-66,64,'LDG GEAR',3.8)
    say(-46,55,'UP',3.4)
    say(-46,-13,'DN',3.4)
    pts = [(-60+9.4*cos(i*tau/36),17+(24 if sin(i*tau/36) >= 0 else -24)+9.4*sin(i*tau/36)) for i in range(36)]
    first = len(vertices)
    for k,z in ((1.24,3),(1.2,4.6),(1.02,4.8),(1,3.4)):
        vertices.extend(tray_kit.frame @ Vector((-60+(u+60)*k,17+(v-17)*(1+(k-1)*.3),z)) for u,v in pts)
    for r in range(3):
        for i in range(36):
            j = (i+1)%36
            face((first+r*36+i,first+r*36+j,first+r*36+36+j,first+r*36+36+i),caps)
    loft([[(u,v,z) for u,v in pts] for z in (2.6,3.4)],shroud,False)
    # Lamp that burns while the wheels move.
    turned(-32,54,[(6,3),(6,5),(5,5.6),(4.4,4.4)],rim,24)
    disk(-32,54,5,4.4,2,lens,20)
    with part('Handle GEAR',-60,20,2):
        spine = arc([(0,3,-4),(0,1,16),(0,-3,40),(0,-9,60),(0,-17,74)],6)
        tube(spine,5.4,casting,22)
        tube([spine[2],spine[5]],8.4,rubber,22)
        tube([spine[11],spine[13]],6.2,steel,22)
        tube([spine[17],spine[18]],6.4,steel,22)
        a, d = Vector((0,-15,70)), Vector((0,-.80,.60))
        u, w = Vector((1,0,0)), Vector((0,.60,.80))
        rows = finer([(-3,4),(1,8.4),(9,11.6),(22,13.6),(36,14),(47,12.4),(54,8.6),(57.4,3)],4)
        loft([[a+d*k+u*(r*cos(i*tau/36))+w*(r*.82*sin(i*tau/36)) for i in range(36)] for k,r in rows],handle)
        p = a+d*43
        rod(p+w*8,p+w*11.55,4.7,steel,20); rod(p+w*11.3,p+w*11.75,3.7,shroud,20)
    stripes(-22,34,33,42,'trb',4.4)
    say(-24,45,'EMERG DOWN',2.5)
    say(-32,39,'PUSH',2.1); say(-17,39,'TURN',2.1)
    disk(-32,31,4,4.4,1,caps,18); disk(-32,31,4.6,2.6,1,shroud,14)
    ticks_ = [(-17+6*cos(radians(a)),29+6*sin(radians(a))) for a in range(20,161,14)]
    for (a,b),(c,d) in zip(ticks_,ticks_[1:]):
        mark(a,b,c,d,.8)
    mark(-11.4,31,-9,34,.8)
    say(-17,25.6,'PULL',2.5)
    say(-24,9,'HYD ISOL',2.7)
    say(-9,1,'FLT',2.4); say(-10,-7,'T.O.\nLDG',2.2)
    tog(-26,-4,-1,bare=True,long=24)
    say(-118,57,'NOSE\nSTRUT',3)
    for v,word in ((44,'EXTD'),(36,'OFF'),(28,'KNEEL')):
        say(-100,v,word,2.4)
    tog(-119,38,-1)
    say(-122,17,'EJECT CMD',2.7)
    key(-122,5,'',17,17,3)
    for i in range(4):
        q = -128.4+i*3.4
        mark(q,-1,q+4.6,11,1.4,7.3)
    say(-90,12,'DOWN LOCK\nORIDE',2.3)
    box(-90,-4,3.6,10,17,1,caps,2); box(-90,-4,3.8,6,13,.4,shroud)
    rod((-90,-6,1),(-90,-1,11),2,steel,12)
    say(-90,-17,'LIFT TO\nRELEASE',2)

    # Fuel, control surfaces and brakes.
    slab([(-3,-154),(-3,-25.4),(-151,-25.4),(-151,-154)])
    for u,v in ((-10,-33),(-10,-146),(-143,-146)):
        fastener(u,v)
    case(-110,-62,67.5,54,'SURFACES',9,14)
    say(-24,-32,'FUEL',3.8)
    mark(-37,-34,-37,-72,.6)
    say(-46,-40,'FEED',2.7)
    for v,word in ((-49,'FWD'),(-58,'NORM'),(-67,'AFT')):
        say(-46,v,word,2.5)
    cover(-61,-58,13,48)
    say(-20,-41,'WING/EXT\nTRANS',2.6)
    say(-9,-54,'ORIDE',2.1); say(-9,-60,'AUTO',2.1); say(-9,-66,'OFF',2.1)
    tog(-22,-60,-1)
    say(-108,-99,'QTY SEL',2.9)
    for v,word in ((-108,'WING'),(-119,'FEED'),(-130,'EXT')):
        say(-100,v,word,2.6)
    # Three-way rocker as big as a thumb.
    box(-128,-117,4.4,27,44,2,caps,3)
    prof = [(-20,3),(-20,13),(-17,16),(-4,18),(3,17.4),(17,11),(20,8),(20,3)]
    loft([[(-128+x,-117+a,b) for a,b in prof][::-1] for x in (-11.4,11.4)],handle,False)
    turned(-43,-78,[(4.6,3),(4.6,4.6),(3.6,5)],rim,20); disk(-43,-78,4,3.6,1,shroud,16)
    say(-62,-93,'REFUEL',2.7); say(-34,-91,'PROBE',2.7)
    bracket(-52,-98,38,3)
    for u,v,word in ((-72,-102,'ALL'),(-72,-109,'FUS'),(-41,-104,'EXTD'),(-41,-114,'RET')):
        say(u,v,word,2.2)
    tog(-56,-107,-1,bare=True,long=27)
    tog(-19,-86,-1,square=True,long=22)
    say(-9,-95,'DUMP',2.1)
    rule(-42,-119,70)
    say(-64,-124,'ANTI SKID\nSPOILER BK',2.3)
    for v,word in ((-130,'BOTH'),(-137,'OFF'),(-144,'SPOILER\nBK')):
        say(-46,v,word,2)
    tog(-62,-138,1,square=True,long=22)
    say(-20,-105,'MASTER\nRESET',2.5)
    white_knob(-22,-131,6.6)
    # Parking brake: a black arm that swings over the board, with its striped grip.
    turned(-143,-10,[(10,3),(10,8),(8.4,11),(7,12),(6,8)],rubber,28)
    with part('Switch BRAKE',-140,-10,12):
        a, b = Vector((20,-24,28)), Vector((72,-52,36))
        tube(arc([(0,0,-6),(3,-3,8),(11,-13,20),tuple(a)],5),4.8,rubber,18)
        way = (b-a).normalized()
        u = way.cross(Vector((0,0,1))).normalized(); w = u.cross(way)
        body = [(-4.4,-6),(4.4,-6),(5.4,-4),(5.4,4),(4.4,6),(-4.4,6),(-5.4,4),(-5.4,-4)]
        long = (b-a).length
        loft([[a+way*k+w*(p*q)+u*(r*q) for p,r in body] for k,q in ((-7,.7),(-5,1),(long,1),(long+2.4,.7))],rubber)
        for i in range(6):
            k = 3+i*long/6
            loft([[a+way*(k+d)+w*(p*1.05)+u*(r*1.05) for p,r in body] for d in (0,long/12.5)],safety)

with knee(1):
    # Arresting hook and rounds left.
    slab([(3,72),(151,72),(151,132),(134,154),(3,154)])
    for u,v in ((10,79),(143,79),(10,147),(126,146)):
        fastener(u,v)
    say(80,146,'HOOK',4.2)
    say(38,148,'UP',3.4)
    say(38,77,'DN',3.4)
    box(52,113,4.6,24,66,2,caps,3)
    box(52,113,4.8,17,59,.6,shroud)
    with part('Handle HOOK',52,120,0):
        rows = [(-4,8,9),(30,7.6,8.6),(58,6.6,7.6),(76,6,6.6)]
        loft([[(a,b-z*.12,z) for a,b in rounded([(-u,-v),(u,-v),(u,v),(-u,v)],1.6,2)] for z,u,v in rows],casting,False)
        for i in (-1,1): # Rubbed edges.
            for j in (-1,1):
                tube([(i*7.9,j*8.9-.4,2),(i*6.1,j*6.7-9,75)],.6,steel,6)
        # The grip: a rounded blade across the end of the shaft.
        rows = finer([(-27,3,4),(-24,7.6,8),(-14,10.6,11),(0,11.4,12),(12,10.4,11),(20,7.6,8.4),(23.4,3,4)],4)
        loft([[(6+b*cos(i*tau/32)*.86,-9+y*.8,75+y*.38+a*sin(i*tau/32)) for i in range(32)] for y,a,b in rows[::-1]],handle)
        rod((-8,-9,75),(18,-9,75),4,steel,16)
    stripes(23,113,33,60,'tlb')
    say(26,130,'EMERG\nDOWN\nPULL\nTURN',2.9)
    pts = [(26+7*cos(radians(a)),94+7*sin(radians(a))) for a in range(20,161,14)]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        mark(a,b,c,d,.9)
    mark(19.4,96.4,18,91.6,.9); mark(19.4,96.4,24,95.4,.9)
    turned(86,142,[(5,3),(5,5),(4,5.4)],rim,20); disk(86,142,4,4,1,shroud,16)
    box(92,106,8,38,34,6,caps,2)
    with local(0,0,5):
        drum(92,103,22,10,'ROUNDS')
        say(92,116,'ROUNDS',3.1)
    box(121,106,8,20,34,6,worn,1.5)
    rod((121,107,8),(121,107,19),3.4,steel,20); rod((121,107,16),(121,107,20),4.4,steel,20)
    for v in (93,119):
        small(121,v,2.2,8)
    say(100,82,'+',4)

    # Displays: what the glass, the VDI and the HSD show.
    slab([(3,-103.6),(151,-103.6),(151,22),(138,38),(138,52),(128,64),(118,70.6),(3,70.6)])
    for u,v in ((10,63),(10,-18),(10,-96),(143,-96),(143,6)):
        fastener(u,v)
    say(76,64,'DISPLAYS',4.2)
    say(38,53,'MODE',3)
    for i,(word,name) in enumerate((('T.O.','TO'),('CRUISE','CRUISE'),('A/A','AA'),('A/G','AG'),('LDG','LDG'))):
        v = 39-i*20.4
        say(17,v,word,2.8)
        push(38,v,name)
    for v,title,a,b,ups in ((36,'HUD','DECLUTTER','AWL',('ILS','ACL')),(4,'VDI','MODE','AWL',('ILS','ACL')),(-28,'HSD','MODE','ECM',('ORIDE','OFF'))):
        say(101,v+16,title,2.9)
        bracket(101,v+16,60,4,14)
        say(76,v+10,a,2.6); say(126,v+10,b,2.6)
        up,low = (('ON','OFF'),('TV','NORM'),('NAV\nTID','ECM'))[(36-v)//32]
        say(60,v+(3 if v > 0 else 1),up,2.4)
        say(60,v-(6 if v > 0 else 9),low,2.4)
        say(107,v+2,ups[0],2.4); say(107,v-6,ups[1],2.4)
        tog(76,v-3,1 if v == 4 else -1,square=v < 0,long=27 if v < 0 else 24)
        tog(125,v-3,-1)
    say(76,-52,'POWER',2.9)
    bracket(76,-52,96,4,22)
    for u,word in ((32,'VDI'),(76,'HUD'),(124,'HSD/ECM')):
        say(u,-57.4,word,2.6)
        say(u-15,-64,'ON',2.4)
        say(u-15,-72,'OFF',2.4)
        tog(u,-68,1,live='POWER' if u == 32 else None)
    say(62,-81,'STEER CMD',2.7)
    bracket(62,-81,86,3,30)
    for i,name in enumerate(('TACAN','DEST','AWL','VEC','MAN')):
        say(22+i*20.6,-85,('TACAN','DEST','AWL/PCD','VEC','MAN')[i],1.9)
        push(22+i*20.6,-95.4+.8,name+' STEER')
    say(136,-56,'PITCH LAD',2.2)
    star(134,-79,8.6,angle=-.6,h=14)
    # Bay of the elevation lead, its lower half blank.
    slab([(3,-154),(151,-154),(151,-105),(3,-105)])
    for u,v in ((10,-112),(10,-147),(143,-147),(143,-112)):
        fastener(u,v)
    drum(44,-122,27,11,'LEAD','')
    say(44,-111.6,'ELEV LEAD',2.8)
    say(68,-122,'MILS',2.6)
    disk(44,-140,4,7,1,caps,24)
    with local(44,-140,4,.0), local(0,0,0,.4,'X'):
        loft([[(a,b,h) for a,b in rounded([(-p,-2.4),(p,-2.4),(p,2.4),(-p,2.4)],1.4,3)] for h,p in ((0,3),(10,3.6),(20,5),(22,4))],steel,False)
    # Strut from the board to the beam of the canopy, with a threaded collar.
    a, b = Vector((143,20,6)), Vector((168,-104,58))
    tube([a,b],6.6,rail,20)
    tube([a.lerp(b,.80),a.lerp(b,.84)],8.4,steel,20)
    for i in range(6):
        tube([a.lerp(b,.86+i*.02),a.lerp(b,.87+i*.02)],7.4,steel,20)
    disk(143,20,6,11,4,caps,28)

# --- Consoles beside the seat ----------------------------------------------------------------------------------------
for s in (-1,1):
    # Pale box, and the dark bed on which the panels lie.
    y0, y1 = -500, NEAR[1]+4
    for pts,coat,toward in (
            ([(s*227,y0,FLOOR-30),(s*227,y1,FLOOR-30),(s*227,y1,DECK),(s*227,y0,DECK)],shell,Vector((-s,0,0))),
            ([(s*227,y0,DECK),(s*406,y0,DECK),(s*406,y1,DECK),(s*227,y1,DECK)],shroud,Vector((0,0,1))),
            ([(s*227,y1,FLOOR-30),(s*406,y1,FLOOR-30),(s*406,y1,DECK),(s*227,y1,DECK)],shell,Vector((0,1,0)))):
        quad([Vector(p) for p in pts],coat,toward)
    box(s*229.4,(y0+y1)/2,DECK+3.4,5,y1-y0,9,shell,1)
    tube([(s*227.4,y0,DECK+3),(s*227.4,y1,DECK+3)],1.2,worn,8)
    for i in range(24):
        rod((s*227,y0+14+i*39,DECK-14),(s*225.6,y0+14+i*39,DECK-14),2.7,steel if i%4 else casting,12)
        rod((s*227,y0+14+i*39,FLOOR+22),(s*225.6,y0+14+i*39,FLOOR+22),2.7,shell,12)
    # Dark wall between the console and the beam of the canopy, with frames and rows of rivets.
    wall = [(s*404,DECK-8),(s*428,DECK+60),(s*424,-462)]
    for (x,z),(u,w) in zip(wall,wall[1:]):
        quad([Vector((x,y0,z)),Vector((x,780,z)),Vector((u,780,w)),Vector((u,y0,w))],rail,Vector((-s,0,0)))
    quad([Vector((s*462,y0,DECK-30)),Vector((s*462,800,DECK-30)),Vector((s*462,800,-458)),Vector((s*462,y0,-458))],shroud,Vector((s,0,0)))
    quad([Vector((s*404,y0,DECK-8)),Vector((s*462,y0,DECK-8)),Vector((s*462,800,DECK-8)),Vector((s*404,800,DECK-8))],shroud,Vector((0,0,-1)))
    for y in (-400,-240,-80,80,240,400,560):
        loft([[(s*(425+d),y+a,z) for a,z in [(-9,-470),(9,-470),(9,-628),(-9,-628)]] for d in ((-7,2) if s > 0 else (2,-7))],rail,False)
        for z in (-490,-530,-570,-610):
            rod((s*418,y,z),(s*416.4,y,z),2.6,casting,10)
    for z,r,mat in ((-522,5,rubber),(-535,4,casting),(-600,6,rubber),(-613,4.4,cream)):
        tube(arc([(s*412,-490,z),(s*414,-200,z+3),(s*412,60,z-3),(s*414,320,z+2),(s*420,600,z)],6),r,mat,12)
    # Hydraulic lines that dive behind the board.
    for i in range(3):
        tube(arc([(s*(404+i*8),330,-566+i*10),(s*(414+i*7),430,-556+i*10),(s*(436+i*5),560,-520+i*8),(s*(446+i*4),700,-486+i*6)],6),3.4,cream if i == 1 else casting,12)


def deck(s):
    return local(s*314,0,DECK)


with deck(-1):
    # Inlet ramps, throttle mode and engine start, outboard of the throttles.
    panel_(-43,338,80,170,2,[(-32,76),(33,30),(-32,-32),(33,-77)])
    say(-43,414,'INLET RAMPS',3.2)
    for x,word in ((-68,'L'),(-18,'R')):
        tog(x,402,1)
        say(x+(9 if x < -40 else -9),398,word,2.6)
    say(-43,404,'STOW',2.5); say(-43,391,'AUTO',2.5)
    rule(-43,382,64)
    say(-43,375,'THROTTLE',3.2)
    say(-62,366,'MODE',2.7); say(-20,366,'TEMP',2.7)
    box(-62,349,3.8,11,26,1,caps,1.5); box(-62,349,4,7,22,.4,shroud)
    tog(-62,346,-1)
    for y,word,other in ((357,'AUTO','HOT'),(348,'BOOST','NORM'),(339,'MAN','COLD')):
        say(-45,y,word,2.4); say(-9,y,other,2.4)
    tog(-24,349,0,square=True)
    rule(-43,328,64)
    say(-60,318,'ENG CRANK',2.8)
    say(-73,306,'L',2.8); say(-73,280,'R',2.8); say(-46,293,'OFF',2.4)
    for a,b,w,h in ((-80,292,4,42),(-40,292,4,42),(-60,271,44,4)):
        hazard(a,b,w,h,3,8)
    tog(-60,293,0,live='START')
    say(-20,318,'RUDDER TRIM',2.4)
    say(-33,293,'L',2.6); say(-6,293,'R',2.6)
    prof = [(-8,3),(-8,14),(-5,12),(0,10.6),(5,12),(8,14),(8,3)]
    loft([[(-20+a,293+y,b) for a,b in prof] for y in (-11,11)],cream,False)
    # Quadrant: a black hump with two slots, worn along its ribs.
    def hump(x0, x1, h, coat, r=84, sag=0):
        profile = [(338+r*cos(tau/2*i/40),2+h*sin(tau/2*i/40)) for i in range(41)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],coat,False)
    hump(-1,66,33,plate)
    for x0,x1 in ((22,34),(46,58)):
        hump(x0,x1,33.8,shroud,84.2)
        for q in (x0-1.2,x1+1.2):
            hump(q-1.1,q+1.1,35.4,rubber,84.8)
    for q in (.4,40,65.4):
        hump(q-.8,q+.8,34.4,rim,84.4)
    for y,word in ((402,'MAX'),(372,'MIL'),(306,'IDLE'),(274,'OFF')):
        a = (y-338)/84
        z = 2+33*sqrt(max(0,1-a*a))
        for x in (11,40):
            with local(x,y,z+.6,-atan2(a*33,84*sqrt(max(.01,1-a*a))),'X'):
                say(0,0,word,2.7 if x < 20 else 2.2,.4)
    # Guard of the wing sweep handle: a pale arch with its scale, and the striped handle under it.
    hump(68,79,44,shell,90)
    hump(71,77,45.2,worn,91)
    for i,word in enumerate(('20','30','40','50','60','68')):
        a = 2.45-i*.36
        with local(74,338+91*cos(a),2+45.2*sin(a),-(tau/4-a)*.6 if False else -(cos(a))*.62,'X'):
            say(0,0,word,3,.5,plate)
    with local(73,268,30,.5,'X'):
        box(0,0,10,13,26,12,safety,2)
        for i in range(3):
            box(0,-8+i*8,10.3,13.4,3,12.6,rubber)
        box(0,0,14,9,14,5,yellow,1.5)
    tube(arc([(73,262,18),(73,280,34),(73,306,44)],6),2.6,steel,12)
    # Flap lever: a white paddle on a bent arm.
    tube(arc([(-1,364,30),(-6,366,40),(-14,367,43),(-20,367,42)],5),3.2,steel,14)
    with local(-22,367,41,.12,'Y'), local(0,0,0,.1,'X'):
        loft([[(a,b,h) for a,b in rounded([(-w,-l),(w*.9,-l*.94),(w*.9,l),(-w,l*.92)],3,3)] for h,w,l in ((-5,11,15),(-3,13,17),(4,13,17),(6,11.4,15.4))],handle,False)
        down_(0,1.6,'FLAP',3.4,6.4)
    # The words on the paddle are grooves in the white.

    panel_(0,190,170,110,2,[(-77,47),(-77,-47),(77,47),(77,-47),(0,-47)])
    say(0,238,'AFCS',3.8)
    say(0,230,'STAB AUG',3)
    bracket(0,230,130,0,34)
    for x,word in ((-52,'PITCH'),(0,'ROLL'),(52,'YAW')):
        say(x,220,word,2.7)
        if x < 50:
            say(x+26,212,'ON',2.4); say(x+26,196,'OFF',2.4)
        tog(x,204,1)
    say(0,184,'AUTOPILOT',3)
    bracket(0,184,150,0,40)
    for x,word,a,b in ((-60,'VEC/PCD','OFF','ACL'),(-20,'ALT','OFF',''),(22,'HDG','OFF','GT'),(62,'ENGAGE','','OFF')):
        say(x,175,word,2.4)
        if a: say(x+14,166,a,2.1)
        if b: say(x+14,154,b,2.1)
        tog(x,160,-1,square=x < 60)

    # Radio, with its channel window.
    panel_(0,68,170,126,2,[(-77,54),(77,54),(-77,-54),(77,-54)])
    down_(-78,78,'UHF',3.6,7)
    box(0,114,14,78,28,12,rim,2)
    box(0,122.6,14.4,74,9,1,worn,1)
    say(0,122.6,'FREQ./(CHAN)',2.8,14.7,plate)
    for x in (-34,34):
        small(x,122.6,2,14.4)
    with local(0,0,10):
        drum(0,108,60,12,'UHF SET')
    say(-54,106,'VOL',2.6); star(-56,93,6.6,h=11)
    say(-62,121,'SQL',2.4); tog(-58,113,1,long=15,bare=True)
    say(56,106,'BRT',2.6); star(58,95,6.6,h=11)
    say(56,121,'READ',2.2); button(56,113,4,cream)
    for i in range(4):
        x = -31+i*20.6
        button(x,86,4.6,cream,3,5)
        mark(x*.9,92,x*.45,97,.6)
    say(-6,76,'TONE',2.3); button(-6,69,3.4)
    say(32,76,'LOAD',2.3); button(32,69,3.4)
    skirted(-56,58,45,11.6)
    for v,word in ((66,'GUARD'),(58,'MANUAL'),(50,'PRESET')):
        say(-33,v,word,2.3)
    say(6,66,'CHAN SEL',2.4); star(8,51,9,h=12,n=14)
    skirted(56,58,-60,11)
    for v,word in ((66,'ADF'),(60,'BOTH'),(54,'MAIN'),(48,'OFF')):
        say(37,v,word,2.1)
    box(0,22,6,150,26,4,rim,2)
    box(0,22,6.6,142,20,1,card_)
    for i in range(6):
        mark(-70,13+i*3.6,70,13+i*3.6,.3,6.9)
    for i in range(6):
        stroke(-70+i*28,12.6,-70+i*28,31.4,6.9,.4,plate)
    for i in range(20):
        say(-66+i//5*28,29-i%5*3.6,'%02d'%(i+1),1.7,6.95,plate)
    for x in (-68,68):
        small(x*1.07,22,2,6)

    # TACAN: a round plate with the crank of its channel.
    panel_(0,-46,170,96,2,[(-77,40),(-77,-40),(77,40),(77,-40)])
    down_(-78,-40,'TACAN',3.2,6.4)
    disk(-36,-50,7,32,5,rim,56)
    for a in range(45,360,90):
        disk(-36+34*cos(radians(a)),-50+34*sin(radians(a)),6.4,6,4,rim,24)
        small(-36+34*cos(radians(a)),-50+34*sin(radians(a)),2.4,6.4)
    box(-36,-32,8,11,28,2,shroud,1)
    for i,c in enumerate('029'):
        say(-36,-23.6-i*8.4,c,5,8.2)
    disk(-36,-56,12,9,6,caps,28)
    with local(-36,-56,12,-.75):
        box(0,14,3,5,32,4,caps,1.5); rod((0,27,0),(0,27,11),4,caps,18)
    say(-36,-8,'CHAN',2.4)
    say(18,-6,'BIT',2.4); button(18,-16,5)
    say(46,-6,'MODE',2.4); say(46,-14,'INVERSE',2); tog(46,-24,1,bare=True,long=18); say(46,-37,'NORMAL',2)
    say(70,-12,'VOL',2.3); star(68,-24,7,h=11)
    say(16,-34,'Y',2.4); say(16,-58,'X',2.4); tog(16,-46,-1,bare=True,long=18)
    skirted(52,-66,-58,12.6)
    for x,v,word in ((28,-62,'OFF'),(32,-51,'REC'),(52,-46,'T/R'),(71,-51,'A/A'),(77,-62,'BCN')):
        say(x,v,word,2.1)
    # What the pilot turns on for the back seat: coolant and transmitter of the radar.
    panel_(0,-146,170,98,2,[(-77,41),(-77,-41),(77,41),(77,-41)])
    say(0,-103,'AWG-9',3.6)
    say(-44,-113,'RADAR',3)
    for a,word in ((1.05,'STBY'),(-1.05,'XMT')):
        say(-44-sin(a)*28,-138+cos(a)*20,word,2.6)
        mark(-44-sin(a)*15,-140+cos(a)*15,-44-sin(a)*18,-140+cos(a)*18)
    skirted(-44,-140,0,12.4,'RADAR')
    say(36,-113,'LIQ COOL',3)
    for v,word in ((-126,'AWG-9/\nAIM-54'),(-141,'OFF'),(-156,'AWG-9')):
        say(16,v,word,2.3)
    tog(38,-141,1)
    # Volumes, then the long blank ones.
    panel_(0,-231,170,68,2,[(-77,26),(-77,-26),(77,26),(77,-26)])
    say(-10,-205,'VOLUME',3.6)
    for x,word in ((-50,'ALR-67'),(-8,'SW'),(34,'ICS')):
        say(x,-214,word,2.4)
        star(x,-234,10,angle=(x*.02),h=13)
    panel_(0,-318,170,102,2,[(-77,43),(-77,-43),(77,43),(77,-43)])
    say(-46,-274,'HYD TRANSFER\nPUMP',2.6)
    cover(-10,-318,17,48)
    say(-44,-306,'SHUTOFF',2.4); say(-44,-330,'NORMAL',2.4)
    panel_(0,-434,170,124,2)

with deck(1):
    # Caution and advisory lights: a live face, four columns of twelve.
    panel_(0,356,176,132,2,[(-82,58),(-82,-58),(82,58),(82,-58)])
    case(0,356,138,108,'CAUTION',10,4)
    for x,word in ((-78.6,'DEPRESS MODULE'),(78.6,'LIFT LATCH')):
        with local(x,356,0,tau/4 if x < 0 else -tau/4):
            say(0,0,word,2.2)
    panel_(0,258,170,58,2,[(-77,22),(77,22),(77,-22),(14,-20)])
    say(-34,281,'MASTER GEN',3.4)
    say(-58,272,'L',3); say(-14,272,'R',3)
    say(-36,264,'NORM',2.3); say(-36,250,'OFF/\nRESET',2.2)
    bracket(-36,264,44,0,18)
    say(-36,236,'TEST',2.3); bracket(-36,236,60,0,16)
    for x in (-60,-14):
        tog(x,253,1,live='BATT' if x < -50 else None)
    say(30,277,'EMERG',3)
    hazard(17,254,5,34,3,8); hazard(28,270,27,5,3,8)
    say(36,261,'NORM',2.3); say(36,246,'OFF/\nRESET',2.2)
    cover(63,256,17,40)
    # Lights: thumb wheels and floods.
    panel_(0,156,170,138,2,[(-77,61),(77,61),(-77,-61),(77,-61),(-77,0)])
    say(0,218,'MASTER LIGHT',3.6)
    for i,word in enumerate(('ACM','INDEXER','INSTRUMENT','CONSOLE','FORMATION')):
        y = 199-i*23
        say(-8,y+10,word,2.5)
        thumbwheel(-8,y,34)
    say(-58,212,'POSITION',2.2)
    for y,word,three in ((200,'WING',('BRT','OFF','DIM')),(166,'TAIL',('BRT','OFF','DIM')),(122,'ANTI\nCOLLISION',('ON','','OFF'))):
        say(-54,y+(6 if y > 130 else 14),word,2.2)
        for k,w in enumerate(three):
            if w: say(-77+(6 if y > 130 else 2),y-1-k*7,w,2)
        tog(-54,y-8,1,square=y > 130,long=20)
    mark(-35,212,-35,140,.5)
    for y,word,live in ((186,'WHITE FLOOD','FLOOD'),(130,'NIGHT VISION','NVG')):
        say(52,y+22,word,2.5)
        skirted(52,y,0,11.4,live,((-120,'OFF'),(120,'BRT')),2.2)
    panel_(0,26,170,116,2,[(-77,50),(-77,-50),(77,-50),(24,-50)])
    say(-28,78,'AIR CONDITION',3.6)
    for x,word,a,b in ((-62,'TEMP','MAN','AUTO'),(-32,'CABIN\nPRESS','DUMP','NORM'),(0,'RAM\nAIR','INCR','DECR')):
        say(x,67,word,2.4)
        say(x-14,54,a,2); say(x-14,44,b,2)
        tog(x,49,1 if x < -40 else -1,square=x > -10,long=22)
    say(48,78,'AIR SOURCE',2.8)
    for i,word in enumerate(('RAM','L ENG','R ENG','BOTH\nENG','OFF')):
        y = 64-i*20.6
        say(38,y,word,2.4)
        push(62,y,None,i == 3)
    say(-36,18,'TEMP',2.6); say(-60,10,'COOL',2.3); say(-12,10,'WARM',2.3)
    thumbwheel(-36,0,42,5)
    panel_(0,-66,170,62,2,[(-77,24),(-77,-24),(77,24),(77,-24)])
    say(-8,-43,'EXT ENVIRONMENT',3.2)
    say(-44,-53,'WIND SHIELD',2.4); say(34,-54,'ENG/PROBE\nANTI-ICE',2.3)
    say(-66,-63,'RAIN REPEL',1.9); say(-64,-71,'AIR',2.1); say(-64,-80,'OFF',2.1)
    for v,word in ((-66,'ORIDE'),(-74,'AUTO'),(-82,'OFF')):
        say(16,v,word,2.1)
    tog(-44,-72,-1); tog(34,-74,0,square=True)
    panel_(0,-150,170,100,2,[(-77,42),(-77,-42),(18,42),(77,-42)])
    say(-28,-108,'MASTER TEST',3.4)
    for x,word,coat in ((-42,'GO',ink),(-14,'NO GO',ink)):
        box(x,-118,4.6,25,9,2,rim,1); box(x,-118,4.9,22,6.4,1,caps); say(x,-118,word,2.8,5.1,coat)
    skirted(-28,-154,-150,13.4)
    for i,word in enumerate(('LTS','FIRE DET','INST','OBC','EMERG GEN','MACH LEV','WG SWP','FLT GR DN','FLT GR UP','D/L RAD','STICK SW')):
        a = radians(-140+i*28)
        say(-28+sin(a)*(21+abs(sin(a))*9),-154+cos(a)*21,word,1.9)
    mark(26,-104,26,-194,.6)
    say(52,-112,'EMERG\nFLT HYD',2.5)
    for v,word in ((-136,'HIGH'),(-150,'LOW'),(-164,'AUTO\n(LOW)')):
        say(38,v,word,2.2)
    cover(62,-152,18,54)
    # Oxygen and vent beside the hip.
    panel_(0,-252,170,102,2,[(-77,43),(-77,-43),(77,43),(77,-43)])
    say(10,-210,'VENT AIRFLOW',3)
    say(-20,-219,'HIGH',2.2); say(40,-219,'LOW',2.2)
    thumbwheel(10,-228,40,5)
    say(10,-252,'OXYGEN',3); say(30,-266,'ON',2.3); say(30,-278,'OFF',2.3)
    turned(6,-272,[(9,3),(9,7),(7,9)],rim,24); rod((6,-272,4),(16,-280,24),5.4,steel,24)
    panel_(0,-400,170,190,2)


# --- Throttles -------------------------------------------------------------------------------------------------------------------
def pod(rows, coat, n=44):
    """Body with a pear-shaped outline: (height, long, wide at the foot, wide at the head)."""
    def ring_(z, k, grow):
        a, b, half = 21*k+grow, 15*k+grow, 25
        out = []
        for i in range(n):
            t = i*tau/n
            r = a if sin(t) < 0 else b
            out.append((r*cos(t),(-half if sin(t) < 0 else half)*k+r*sin(t),z))
        return out
    loft([ring_(z,k,g) for z,k,g in rows],coat)


def throttles():
    """Cream grips: a plain outboard one, and one full of switches that looks up at the pilot."""
    for name,x in (('L',-286),('R',-262)):
        with part('Throttle '+name,x,338,DECK-6):
            if name == 'L':
                spine = arc([(0,0,26),(0,2,56),(-1,4,84),(-6,4,104)],6)
            else:
                spine = arc([(0,0,26),(0,2,56),(2,3,82),(4,3,100)],6)
            for i in (-2.4,0,2.4): # A flat bar.
                tube([p+Vector((0,i*1.5,0)) for p in spine],3.4,steel,12)
            if name == 'L':
                with local(-14,6,112,.62,'Y'), local(0,0,0,.30,'X'):
                    pod(finer([(-17,.55,0),(-15,.82,0),(-8,.98,0),(4,1.0,0),(12,.92,0),(17,.72,0),(19,.4,0)],4),handle)
                    small(0,24,2.6,17)
            else:
                with local(6,4,116,.86,'Y'), local(0,0,0,.36,'X'):
                    pod([(-24,.6,0),(-22,.84,0),(-15,.99,0),(-14.4,.96,0),(-13.6,1,0),(8,1.02,0),(12,.99,0),(14.4,.93,0),(15,.88,0)],handle)
                    # Its face: a round four-way switch, the speed brake in its window and the weapon ball.
                    turned(0,27,[(10,14.6),(10,16.6),(9,17.4),(8,16.8)],rim,32)
                    turned(0,27,[(8,15),(8,18),(6.6,20.6),(3,21.4),(.1,21)],caps,32)
                    box(0,1,15.4,21,24,1,caps,2)
                    for k in (-1,1):
                        loft([[(u*w,1+k*13+v,z) for u,v in ((-1,-2),(1,-2),(1,2),(-1,2))] for z,w in ((14,13),(21,12),(22,11))],handle,False)
                    for i in range(6):
                        box(-6.4+i*2.56,1,18.6,1.5,18,4,caps)
                    turned(0,-26,[(17.4,14.6),(17.4,16),(16.6,17)],rim,40)
                    turned(0,-26,[(16.4,15)]+[(16.4*cos(a)+(.35 if i%2 else 0),17+12*sin(a)) for i,a in enumerate([k*tau/4/14 for k in range(15)])],caps,40)
                    for x_,y_ in ((-10,14),(10,14),(-13,-8),(13,-8)):
                        small(x_,y_,2.1,14.8)
                    say(0,16,'EXT  RET',1.8,15.1,plate)
                    # Two buttons on the inboard edge.
                    for y_ in (-6,10):
                        with local(20-abs(y_)*.1,y_,-4,tau/4,'Y'):
                            disk(0,0,2,6,4,rim,24); disk(0,0,6,4.6,4,caps,24)


# --- Stick ------------------------------------------------------------------------------------------------------------------------------
def stick():
    """The grip of the F-14: a drum with the weapon selector on the left of its head."""
    dice = Random(7)
    with local(0,470,FLOOR):
        # Cloth boot, gathered under a clamp.
        n = 64
        phase = [dice.random()*tau for _ in range(6)]
        def fold(i, k):
            t = i*tau/n
            return sum(sin(t*(3+q*2)+phase[q]+k*(1.5+q))*(5.5-q*.7) for q in range(6))*.42*sin(k*tau/2)**.7
        rows = []
        for k,a,b,z in finer([(0,92,96,-6),(.12,90,92,10),(.36,72,74,42),(.62,54,55,74),(.86,41,41,102),(.96,37,37,116),(1,38,38,120)],4):
            k = max(0,min(1,k))
            rows.append([(x+cos(i*tau/n)*fold(i,k),y+sin(i*tau/n)*fold(i,k),z) for i,(x,y,_) in enumerate(oval(0,0,z,a,b,n,.8))])
        loft(rows,cloth)
        loft([oval(0,0,z,r,r,40) for z,r in ((-10,104),(3,104),(5,100))],shell)
        for i in range(12):
            disk(99*cos(i*tau/12),99*sin(i*tau/12),6.4,3.2,2,steel,14)
        turned(0,0,[(37,113),(40,113.6),(40,121),(37,121.6)],steel,40)
        # White hose that climbs beside it.
        tube(arc([(74,6,4),(70,-12,44),(50,-20,84),(44,-16,116),(34,-10,132)],7),7.4,sleeve,18)
        for i in range(15):
            p = arc([(74,6,4),(70,-12,44),(50,-20,84),(44,-16,116),(34,-10,132)],7)
            if i*2+1 < len(p):
                tube([p[i*2],p[i*2].lerp(p[i*2+1],.35)],8,cloth,18)
    with local(0,470,-905):
        with part('Stick',0,0,20), local(0,0,-20):
            loft([oval(0,y,z,r,r,40) for z,r,y in finer([(8,34,0),(24,31,0),(40,27,0),(70,25,1),(108,25,2),(126,25.6,3)],4)],rubber)
            for z in (30,44,58): # Bellows of the lower boot.
                turned(0,0,[(27,z-6),(33,z),(27,z+6)],rubber,40)
            loft([oval(0,y,z,r,r,40) for z,r,y in ((120,27,2),(122,29,2),(148,29,4),(150,27,4))],nickel)
            for z in (126,144):
                turned(0,3,[(29.2,z-1),(29.8,z),(29.2,z+1)],casting,40)
            with local(0,8,134), local(0,0,0,-.10,'X'):
                rows = [(12,0,-3,25,26),(24,0,-3,27,29),(34,0,-3,29,33),(46,0,-2,27,34),(60,0,-1,22.5,30),(80,1,0,19,26.4),(104,2,1,17.6,24.4),(130,3,4,17.6,23.4),(154,4,7,18.4,23),(176,4,9,19.6,23.6),(196,4,11,22,25),(212,3,12,26.6,28),(228,2,14,31,30.6),(244,2,17,32.4,30),(257,2,21,30,25.6),(266,2,24,25,19.6),(271,2,26,16,12)]
                body = finer(rows,4)
                loft([oval(x,y,z,a,b,48,.74) for z,x,y,a,b in body],grip)
                def at(z):
                    for p,q in zip(body,body[1:]):
                        if z <= q[0]:
                            k = (z-p[0])/(q[0]-p[0])
                            return [u+(v-u)*k for u,v in zip(p,q)]
                # Ribs along the front corner of the handle, under the fingers and the palm.
                for i in range(26):
                    z = 62+i*4.7
                    _,x,y,a,b = at(z)
                    for t0,t1 in ((-1.02,-.34),(.25,1.0)):
                        pts = [oval(x,y,z,a+.9,b+.9,48,.74)[int(k)%48] for k in [48*(t0+(t1-t0)*j/6)/tau for j in range(7)]]
                        tube(pts,1.25,caps,8)
                # Plate on the left with the white button, a cream thumb wheel above it.
                _,x,y,a,b = at(176)
                with local(x-a*.78,y-b*.66,176,-.86,'Z'), local(0,0,0,tau/4,'X'):
                    box(0,-8,3,25,37,8,grip,3)
                    for u in (-1,1):
                        for v in (-1,1):
                            small(u*9.4,-8+v*15,2,3)
                    turned(0,-9,[(6.6,3),(6.6,4.6),(5.4,5)],caps,24)
                    loft([oval(0,-9,d,r,r,24) for d,r in ((3,5),(11,5),(13,4.4),(13.8,3))],cream)
                    loft([[(p,19+8.6*cos(i*tau/28),-1+8.6*sin(i*tau/28)) for i in range(28)] for p in (-7,7)],cream,False)
                    for i in range(28):
                        w = i*tau/28
                        tube([(-7,19+8.7*cos(w),-1+8.7*sin(w)),(7,19+8.7*cos(w),-1+8.7*sin(w))],.5,caps,6)
                # Trigger and the paddle below it, on the far side.
                tube(arc([(2,42,236),(2,52,226),(2,54,212),(2,48,200)],6),5,caps,16)
                tube(arc([(0,30,84),(0,44,74),(0,50,58),(0,46,40)],6),4.4,caps,16)
                # Drum of the selector: a turned barrel with the red button on its rim.
                p, d = Vector((-14,8,242)), Vector((-1,-.10,-.05)).normalized()
                u = d.cross(Vector((0,0,1))).normalized(); w = u.cross(d)
                def barrel(path, coat, n=56, ribs=0):
                    loft([[p+d*k+(u*cos(i*tau/n)+w*sin(i*tau/n))*(r-(ribs if i%4 < 2 else 0)) for i in range(n)] for k,r in path],coat)
                barrel([(0,22),(6,24.6),(15,25),(16,24)],grip)
                barrel([(15,23),(17,23),(22,23),(24,23)],casting)
                barrel([(23,25.4),(24,26.6),(42,26.6),(44,25.6)],caps,56,.7)
                barrel([(43,25.4),(46,24.4),(47,22),(47.4,10)],caps)
                face_ = (Vector((0,-1,0))+Vector((0,0,.12))).normalized()
                for k,word in ((-13,'SP/PH'),(0,'SW'),(13,'GUN')):
                    a = k/25
                    q = p+d*19.6+(Vector((0,-1,0))*cos(a)+Vector((0,0,-1))*sin(a))*23.4
                    with local(*q,-.1,'Z'), local(0,0,0,tau/4+a,'X'):
                        say(0,0,word,2.5,.2)
                q = p+d*33+Vector((0,-20,-15))
                b = Vector((-.05,-.80,-.60)).normalized()
                rod(q,q+b*7,8.6,caps,28)
                for i,(r0,r1) in enumerate(((7.6,7.2),(6.8,6),(5.4,4.4),(3.6,2))):
                    rod(q+b*(7+i*1.5),q+b*(8.5+i*1.5),r0,red,28,r1)
                # Trim hat: a ribbed ball in a black ring, a yellow spot on top.
                with local(4,-10,246,1.06,'X'):
                    turned(0,0,[(18,0),(18.4,5),(17,8),(15.4,8.4),(14.6,5)],caps,44)
                    for i in range(6):
                        a, b_ = radians(i*14), radians((i+1)*14)
                        turned(0,0,[(14*cos(a),5+11*sin(a)),(14*cos(a)*.985,5+11*sin(a)+1.1),(14*cos(b_)+.3,5+11*sin(b_)-.1),(14*cos(b_),5+11*sin(b_))],rubber,40)
                    disk(0,0,16.6,3,2,yellow,20)
                # Button that drops the bombs, on its stalk at the right.
                a, b_ = Vector((26,4,254)), Vector((43,-9,268))
                rod(a,a.lerp(b_,.7),9.4,caps,28,8.4); rod(a.lerp(b_,.7),a.lerp(b_,.86),7.2,rim,28)
                d_ = (b_-a).normalized()
                for i,(r0,r1) in enumerate(((7.4,7.4),(7.2,6.6),(6,5),(4.2,2.6))):
                    rod(a.lerp(b_,.86)+d_*(i*1.6),a.lerp(b_,.86)+d_*((i+1)*1.6),r0,red,28,r1)


throttles()
stick()
build('Tomcat side consoles', str(Path(__file__).with_suffix('.glb')), 'Tomcat', lit=True)

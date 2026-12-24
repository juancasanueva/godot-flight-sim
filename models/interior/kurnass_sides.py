"""F-4E side consoles: two rows of black panels in grey sheet metal, the boards beside the instrument
panel, the walls with their ducts and cables, the throttles, the stick and the handles.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'8b939c'),(rail,'3d4247'),(rim,'4a4e52'),(plate,'303236'),(ivory,'8f949c'),(grip,'28292b'),(rubber,'232426'),(red,'84291f'),(nickel,'86857f'),(safety,'a98232'),(ink,'cfd4d6')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9a9b99', .5, .4)
dial_ = paint('Instrument dial', '17191c', .0, .74)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
throat = paint('Switch boots', '5c2a20', .03, .7)
cream = paint('White keys', 'b3b3a8', .05, .5)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
caps = paint('Legend caps', '232427', .0, .5)
casting = paint('Seat castings', '4a4e53', .3, .5)
worn = paint('Worn enamel', '9aa1a8', .08, .6)
olive = paint('Olive drab', '474b41', .08, .7)
cloth = paint('Boot cloth', '5d6159', .0, .9)
sleeve = paint('Braided sleeve', '8f897b', .0, .8)
canvas = paint('Canvas seal', '545651', .0, .9)
twine = paint('Trim', '2b2d2a', .0, .9)
brass = paint('Brass', '94703a', .6, .35)
yellow = paint('Yellow tags', 'ab8634', .0, .6)
orange = paint('Orange band', '6f3f2e', .0, .7)
wheel_ = paint('Vermilion wheels', '6c2a27', .0, .42)
lens = paint('Lamp glass', '3e100d', .0, .3)
green = paint('Arc green', '1f4a35', .0, .4)
card_ = paint('Channel card', 'b9c0c2', .0, .7)
inner = paint('Inner wall', '3b4247', .1, .7)
frame_paint = paint('Unit frame', '6f777f', .16, .65)
bright = paint('Brushed steel', '8d9195', .5, .38)

DECK, FLOOR = -640, -1010
MID, HALF = 318.5, 83.5 # Middle of a console, and half its width.
REAR = -468
dice = Random(4)


# --- Shapes --------------------------------------------------------------------------------------------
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


def holed(outline, holes, coat, z=0, deep=3, inside=None):
    """Sheet with openings, their cheeks `deep` and a broken bright edge around each."""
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
        n = len(ring)
        k = len(vertices)
        for h in (z,z-deep):
            vertices.extend(frame_() @ Vector((*p,h)) for p in ring)
        for i in range(n):
            j = (i+1)%n
            four = (k+i,k+n+i,k+n+j,k+j)
            face(four if sign > 0 else four[::-1],coat if sign > 0 or inside is None else inside)


def circle(x, y, r, n=20):
    return [(x+r*cos(i*tau/n),y+r*sin(i*tau/n)) for i in range(n)]


def pill(x, y, w, h, r=None, steps=5):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def rivet(x, y, z=0, r=3, coat=None, h=1.2, n=8):
    """Low head on a sheet."""
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),shell if coat is None else coat,True)
    face(range(first+n,first+n*2),shell if coat is None else coat)


def slotted(x, y, r=6, z=0, coat=None):
    """Large flush fastener of the walls."""
    coat = worn if coat is None else coat
    turned(x,y,[(r+1,z),(r+.6,z+1.2),(r,z+1.4),(r*.9,z+.9)],shell,14)
    disk(x,y,z+1,r*.92,1,coat,14)
    with local(x,y,z+1.12,(x*.37+y*.91)):
        stroke(-r*.8,0,r*.8,0,0,1.3,shroud)


def hexed(x, y, r=5, z=0, coat=None):
    """Hexagon bolt on its washer."""
    disk(x,y,z+1,r*1.35,1,bright,16)
    disk(x,y,z+4,r,3,steel if coat is None else coat,6)
    disk(x,y,z+5.4,r*.5,1.5,casting,10)


def section(points, turns=0):
    """Frames along a path: (place, across, up)."""
    pts = [Vector(p) for p in points]
    out, u = [], None
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        a = turns*tau*i/max(1,len(pts)-1)
        v = d.cross(u)
        out.append((p,u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)))
    return out


def bundle(points, wires=7, r=2.2, coats=None, ties=3, steps=4, tie=None):
    """Wires that twist about each other, held by lacing."""
    path = section(arc(points,steps),.6)
    coats = coats or [rubber]
    if wires == 1:
        rings = [(0,0)]
    else:
        rings = [(0,0)]+[(r*2*cos(i*tau/(wires-1)),r*2*sin(i*tau/(wires-1))) for i in range(wires-1)]
    for i,(a,b) in enumerate(rings):
        tube([p+u*a+v*b for p,u,v in path],r,coats[i%len(coats)],5)
    for k in range(ties):
        i = int((k+.5)*(len(path)-1)/ties)
        p, q = path[i][0], path[i+1][0]
        d = (q-p).normalized()
        tube([p,p+d*r*2.4],r*3.25 if wires > 1 else r*1.4,twine if tie is None else tie,12)


def wrapped(points, r, coat, seed=1, folds=.055, bands=5, n=18, steps=7, band=None):
    """Duct in cloth, creased and drawn in where it is laced."""
    d = Random(seed)
    a, b, c = (d.random()*tau for _ in range(3))
    path = section(arc(points,steps))
    m = len(path)-1
    tight = [round((k+.5)*m/bands) for k in range(bands)]
    rows = []
    for k,(p,u,v) in enumerate(path):
        pull = min([abs(k-t) for t in tight] or [9])
        ring = []
        for i in range(n):
            t = i*tau/n
            q = folds*(sin(t*3+a+k*.7)+.8*sin(t*5-k*1.1+b)+.7*sin(t*8+c+k*1.9))+d.uniform(-.018,.018)
            ring.append(p+(u*cos(t)+v*sin(t))*r*(1+q-(.10 if pull == 0 else 0)))
        rows.append(ring)
    loft(rows,coat)
    for t in tight:
        p, q = path[t][0], path[min(t+1,m)][0]
        way = (q-p).normalized() if t < m else (p-path[t-1][0]).normalized()
        tube([p-way*2.4,p+way*2.4],r*.985,twine if band is None else band,18)


def corrugated(points, r, coat, n=6, step=7.4):
    """Hose with rings all along it."""
    run = arc(points,n)
    tube(run,r*.9,coat,12)
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,12)


def plug(a, d, r=9, coat=None, tail=26):
    """Round connector: a knurled ring, a body and the clamp of its cable."""
    a, d = Vector(a), Vector(d).normalized()
    coat = casting if coat is None else coat
    for k0,k1,q0,q1,c in ((0,5,1.15,1.15,bright),(5,7,.9,.9,shroud),(7,17,1.2,1.2,coat),(17,24,.98,.86,coat),(24,26,.95,.95,bright),(26,26+tail*.5,.74,.62,coat)):
        rod(a+d*k0,a+d*k1,r*q0,c,20,r*q1)
    u = d.orthogonal().normalized(); v = d.cross(u)
    for i in range(14):
        w = (u*cos(i*tau/14)+v*sin(i*tau/14))*r*1.21
        tube([a+d*8+w,a+d*16+w],r*.085,coat,4)
    return a+d*(24+tail*.5)


# --- Fittings of the panels -------------------------------------------------------------------------------
def dzus(x, y, r=6.2, z=3):
    """Black quarter-turn fastener with a cross in its head."""
    turned(x,y,[(r+1.6,z),(r+1.5,z+1),(r+.6,z+1.5),(r,z+.5)],caps,22)
    disk(x,y,z+.7,r,.6,shroud,20)
    turned(x,y,[(r*.84,z+.6),(r*.8,z+1.7),(r*.34,z+1.9)],caps,20)
    disk(x,y,z+1.5,r*.34,1,shroud,12)
    with local(x,y,z+2,(x+y)*.31):
        for a in (0,tau/4):
            with local(0,0,0,a):
                stroke(-r*.8,0,r*.8,0,0,r*.24,shroud)


def tog(x, y, lean=1, side=0, live=None, tip=None, k=1, z=3):
    """Bat switch in a pale nut, its boot faded red. `tip` 'black' has a moulded head, 'pale' a light one."""
    turned(x,y,[(5.9*k,z),(5.9*k,z+1.5),(4.9*k,z+2),(4.2*k,z+1)],nickel,14)
    disk(x,y,z+.9,4.3*k,.8,throat,14)
    def lever_():
        loft([oval(0,0,h*k,r*k,r*k,10) for h,r in ((-1,1.5),(5,1.6),(9,2)) ],steel)
        if tip:
            loft([oval(0,0,h*k,r*k,r*k,16) for h,r in ((8,2.1),(10,3.4),(14,4.1),(18,4),(20.5,2.9),(21.4,1.3))],caps if tip == 'black' else ivory)
        else:
            loft([oval(0,0,h*k,r*k,r*k,12) for h,r in ((9,2),(14,2.8),(17,3),(18.6,2.3),(19.3,1))],steel)
    if live:
        with part('Switch '+live,x,y,z+1):
            lever_()
    else:
        with local(x,y,z+1), local(0,0,0,-lean*.33,'X'), local(0,0,0,side*.33,'Y'):
            lever_()


def wing(x, y, degrees=0, r=10, h=13, coat=None, live=None, marks=(), size=2, far=5, z=3, skirt=True):
    """Knob with a tall bar across a round skirt, its edges rubbed bright."""
    coat = caps if coat is None else coat
    for a_,word in marks:
        a = radians(a_)
        u, v = sin(a), cos(a)
        mark(x+u*(r+1),y+v*(r+1),x+u*(r+3.2),y+v*(r+3.2),.5)
        if word:
            say(x+u*(r+far+len(word.split('\n')[0])*size*.42),y+v*(r+far+size*.5),word,size)
    disk(x,y,z+.7,r+.9,1,shroud,24)
    def body():
        if skirt:
            loft([oval(0,0,d,q,q,26) for d,q in ((0,r),(2.4,r),(3.4,r*.92))],coat)
        a, b = r*.36, r*.96
        pts = [(-a,-b*.94),(a,-b*.94),(a,b*.66),(0,b*1.06),(-a,b*.66)]
        loft([[(u*k,v*q,d) for u,v in pts] for d,k,q in ((2.6,1.12,1),(h-1.4,.86,.95),(h,.62,.9))],coat,False)
        stroke(0,b*.1,0,b*.84,h+.12,.9,ink)
        q = .3*((x*7+y*3)%1) # Bare metal at the ends of the ridge.
        stroke(-a*.66,-b*.82,a*.5,-b*.82,h+.06,.6,frame_paint)
        stroke(a*.60,-b*(.2+q),a*.60,b*(.2+q),h+.06,.5,frame_paint)
    if live:
        with part('Switch '+live,x,y,z+.6):
            body()
    else:
        with local(x,y,z+.6,-radians(degrees)):
            body()


def turn_knob(x, y, r=7, h=12, coat=None, n=12, z=3, line=0):
    """Fluted round knob."""
    coat = caps if coat is None else coat
    disk(x,y,z+.7,r+1.6,1,shroud,24)
    with local(x,y,z,-radians(line)):
        rows = []
        for d,k in ((0,1.04),(h*.12,1.04),(h*.16,1),(h*.9,.96),(h,.84)):
            rows.append([(r*k*(1-(.09 if i%4 < 2 and d > h*.1 else 0))*cos(i*tau/(n*4)),r*k*(1-(.09 if i%4 < 2 and d > h*.1 else 0))*sin(i*tau/(n*4)),d) for i in range(n*4)])
        loft(rows,coat)
        turned(0,0,[(r*.62,h),(r*.6,h+.5),(r*.1,h+.5)],coat,18)
        stroke(0,r*.3,0,r*.78,h+.62,.9,ink)


def hexknob(x, y, r=7, h=17, coat=None, z=3):
    coat = ivory if coat is None else coat
    disk(x,y,z+1,r*.9,1,caps,18)
    rod((x,y,z),(x,y,z+h-6),r*.42,steel,12)
    loft([oval(x,y,z+d,r*k,r*k,6) for d,k in ((h-7,.86),(h-6,1),(h-1.4,1),(h,.88))],coat,False)


def jewel(x, y, coat, r=4.6, z=3):
    """Press-to-test lamp in a knurled steel ring."""
    turned(x,y,[(r+2.6,z),(r+2.6,z+1),(r+1.9,z+1.4),(r+1.9,z+5.6),(r+1.2,z+6.2),(r,z+5.6),(r*.96,z+3)],bright,28)
    for i in range(20):
        a = i*tau/20
        stroke(x+(r+2)*cos(a),y+(r+2)*sin(a),x+(r+2.5)*cos(a),y+(r+2.5)*sin(a),z+1.5,.6,shroud)
    loft([oval(x,y,z+d,q,q,20) for d,q in ((2,r),(5.4,r),(7.2,r*.82),(8.2,r*.45),(8.4,r*.12))],coat)


def push(x, y, r=4, coat=None, h=6, z=3):
    """Round button in a pale collar."""
    turned(x,y,[(r+2,z),(r+2,z+2),(r+1.1,z+2.7),(r+.2,z+2)],nickel,22)
    loft([oval(x,y,z+d,q,q,18) for d,q in ((0,r),(h-.8,r),(h,r*.84))],caps if coat is None else coat)


def cradle(x, y, w=26, h=22, z=3):
    """Raised guard with two dished cheeks beside a switch."""
    prof = [(-h/2,z),(-h/2,z+10),(-h*.34,z+8),(0,z+6),(h*.34,z+8),(h/2,z+10),(h/2,z)]
    for s in (-1,1):
        loft([[(x+s*w/2+d,y+a,b) for a,b in prof][::-1] for d in (-1.3,1.3)],caps,False)
    for s in (-1,1):
        box(x,y+s*(h/2-.8),z+2.6,w,1.6,2.6,caps)
    box(x,y,z+.5,w-3,h-3,.5,shroud)


def slot_lever(x, y, w, h, coat, at=.3, card=None, z=3):
    """Flat lever in an upright slot."""
    box(x,y,z+.8,w+2.4,h+2.4,1,caps,1)
    box(x,y,z+1,w,h,.6,shroud if card is None else card)
    v = y+at*h
    prof = [(-4.6,0),(-3.6,7),(-1.4,9.4),(2.2,8.6),(4.2,5),(4.6,0)]
    loft([[(x+d,v+a,z+b) for a,b in prof][::-1] for d in (-w*.42,w*.42)],coat,False)


def digits(x, y, word, w=5, h=7, z=3):
    """Little number behind an opening."""
    box(x,y,z+.7,len(word)*w+2.4,h+2.4,.8,caps,.8)
    box(x,y,z+.9,len(word)*w,h,.6,shroud)
    say(x,y,word,h*.44,z+1.05)


def rule(x, y, u, v, w=.5):
    mark(x,y,u,v,w)


def edge_wear(points, z, n):
    """Chips where the black came off a corner of a panel."""
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1], points[i]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 5:
            continue
        k, d = dice.random()*.8, dice.uniform(1,5)/long
        nx, ny = -(b[1]-a[1])/long*.7, (b[0]-a[0])/long*.7
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.08,dice.uniform(.35,.8),frame_paint)


def outline_of(w, h, cut=''):
    """Rectangle whose named corners (1 to 4, from the lower left) make room for a fastener."""
    a, b, c = w/2, h/2, 6.4
    out = []
    for i,(x,y) in enumerate(((-a,-b),(a,-b),(a,b),(-a,b))):
        sx, sy = (1 if x < 0 else -1), (1 if y < 0 else -1)
        before, after = ((0,sy),(sx,0)) if i%2 == 0 else ((sx,0),(0,sy))
        if str(i+1) in cut:
            m = (x+sx*c,y+sy*c)
            p = (x+before[0]*c,y+before[1]*c)
            q = (x+after[0]*c,y+after[1]*c)
            out += [p,(m[0]-before[1]*0-(sx*1.6 if before[1] else 0),m[1]-(sy*1.6 if before[0] else 0)),(m[0]-(sx*1.6 if after[1] else 0),m[1]-(sy*1.6 if after[0] else 0)),q]
        else:
            out += [(x+before[0]*2,y+before[1]*2),(x+after[0]*2,y+after[1]*2)]
    return out


@contextmanager
def unit(x, y, w, h, cut='', holds=(), wear=5, angle=0, thick=5, coat=None):
    """A black panel; what follows is drawn from its middle, 3 mm being its face."""
    with local(x,y,0,angle):
        pts = outline_of(w,h,cut)
        slab(pts,plate if coat is None else coat,3,thick)
        edge_wear(ccw(pts),3,wear)
        for i,(a,b) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            if str(i+1) in cut:
                small(a*(w/2-2.6),b*(h/2-2.6),2.7,.6)
        for u,v in holds:
            dzus(u,v)
        yield


def window(name, x, y, w, h, z=3, edge=3.4, low=2.2):
    """Live face behind a black bezel."""
    outer, inner_ = pill(x,y,w+edge*2,h+edge*2,3,3), pill(x,y,w+.4,h+.4,1.4,3)
    first = len(vertices)
    rows = [(outer,z),(outer,z+low+.6),(pill(x,y,w+edge*2-1.4,h+edge*2-1.4,2.6,3),z+low+1.4),(pill(x,y,w+1.8,h+1.8,1.8,3),z+low+1.2),(inner_,z+.5)]
    n = len(outer)
    for pts,d in rows:
        vertices.extend(frame_() @ Vector((*p,d)) for p in pts)
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            p = first+k*n
            face((p+i,p+j,p+n+j,p+n+i),caps)
    screen(name,x,y,z+.7,w,h,shroud)


def stack(x, y, word, size=2.4, step=4.4):
    for i,c in enumerate(word):
        say(x,y+((len(word)-1)/2-i)*step,c,size)


def wide_hand(x, y, z, r, w=4.4, mat=ink):
    pts = [(-w*.4,-r*.16),(w*.4,-r*.16),(w*.5,r*.5),(w*.42,r*.72),(0,r*.95),(-w*.42,r*.72),(-w*.5,r*.5)]
    loft([[(u,v,d) for u,v in pts] for d in (0,.5)],mat,False)


def dial(x, y, r, needle_=None, w=4.4, at=None):
    z = instrument(x,y,r,0,3,False)
    if needle_:
        with part('Needle '+needle_,x,y,z+.8):
            wide_hand(0,0,0,r,w)
    elif at is not None:
        with local(x,y,z+.8,-radians(at)):
            wide_hand(0,0,0,r,w)
    disk(x,y,z+1.9,r*.12,.8,caps,14)
    return z


def deck(s):
    return local(s*MID,0,DECK)


@contextmanager
def wall(s, lean=0, x=402, y=0, z=-560, turn=0):
    """Upright frame on a side wall: forward is to the right of a pilot who looks left, and the other way
    round; the third axis points inboard."""
    with local(s*x,y,z,-s*(tau/4-turn)), local(0,0,0,tau/4+lean,'X'):
        yield


@contextmanager
def board(s):
    """Board beside the instrument panel, 159 wide and 217 high."""
    with local(s*327.5,612,-506,-s*atan2(130,92)), local(0,0,0,tau/4-.2092,'X'):
        yield


# --- Consoles ------------------------------------------------------------------------------------------------
FOOT = ((263,664),(355,534)) # Where the boards stand on the deck.

for s in (-1,1):
    # Bed, the dark walls behind it and the grey sheet toward the seat.
    quad([(s*235,REAR,DECK),(s*446,REAR,DECK),(s*446,500,DECK),(s*235,500,DECK)],shroud,(0,0,1))
    quad([(s*235,500,DECK),(s*446,500,DECK),(s*446,966,DECK),(s*235,966,DECK)],shell,(0,0,1))
    quad([(s*235,REAR,FLOOR-30),(s*235,966,FLOOR-30),(s*235,966,DECK),(s*235,REAR,DECK)],shell,(-s,0,0))
    # Rail along its edge, bare where the arm rubs it.
    lo, hi = sorted((s*235,s*243))
    box((lo+hi)/2,(REAR+690)/2,DECK+4.4,8,690-REAR,6,worn,1)
    tube([(s*235.6,REAR,DECK+4),(s*235.6,690,DECK+4)],1.1,bright,8)
    for i in range(38):
        rivet(s*239,REAR+20+i*30,DECK+4.4,2.3,steel if i%5 == 0 else worn,.8)
    for i in range(60): # Chips of the primer.
        y = dice.uniform(-250,680)
        x = s*dice.choice((236,242.4,241.6))
        stroke(x,y,x,y+dice.uniform(2,13),DECK+4.5,dice.uniform(.4,1.3),bright)
    with wall(s,0,235,0,-820):
        # Ribs, seams and inspection plates of the sheet beside the seat.
        for z in (164,120,-40):
            for i in range(38):
                p = -s*(REAR+24+i*36)
                rivet(p,z,0,3)
        for y in (-300,-60,180,400,560,700,840):
            box(-s*y,0,2.4,20,356,2.4,shell,.8)
            for i in range(9):
                rivet(-s*y,-150+i*38,2.4,2.8,steel if (i+y)%4 == 0 else shell)
        for y,z,w,h in ((290,52,130,96),(60,60,170,90),(480,40,110,130),(620,60,96,100)):
            slab(pill(-s*y,z,w,h,12,3),frame_paint if y == 60 else shell,2.6,3)
            for a in (-1,1):
                for b in (-1,1):
                    rivet(-s*y+a*(w/2-11),z+b*(h/2-11),2.6,4.2,steel)
        box(-s*520,146,3,240,18,3,shell,1)
    # Dark sheets behind the walls, and what closes them above, below and ahead.
    quad([(s*446,REAR,DECK),(s*446,620,DECK),(s*446,620,-450),(s*446,REAR,-450)],inner,(-s,0,0))
    quad([(s*396,REAR,-470),(s*446,REAR,-470),(s*446,620,-470),(s*396,620,-470)],inner,(0,0,-1))
    quad([(s*362,602,DECK),(s*446,602,DECK),(s*446,602,-360),(s*362,602,-360)],inner,(0,-1,0))

LEAN, YAW = .152, .0352 # The beam under the canopy leans in, and closes toward the nose.


def beam(s):
    return wall(s,LEAN,398.6,-30,-370,YAW)


def along(s, y):
    return -s*(y+30)


for s in (-1,1):
    with beam(s):
        f = lambda y: along(s,y)
        lower = [(REAR,-111),(400,-111),(470,-80),(545,-30),(566,-26)]
        # Its top follows the underside of the canopy sill, which comes down toward the front.
        top = [(566,64),(510,70),(450,82),(400,90),(330,97),(REAR,99)]
        outline = [(f(y),q) for y,q in lower+top]
        holes = [circle(f(y),-62,10) for y in (-330,-250,-60,20)]+[circle(f(y),-64,7) for y in (330,362,394)]
        if s < 0:
            holes += [pill(f(150),-36,186,46,22,7)]
        else:
            holes += [pill(f(196),-48,120,42,20,7),circle(f(270),20,9),circle(f(300),20,9)]
        holed(outline,holes,shell,0,3,worn)
        quad([(f(REAR),-108,-28),(f(566),-108,-28),(f(566),58,-28),(f(400),84,-28),(f(REAR),93,-28)],shroud,(0,0,1))
        # Folded lip along its lower edge.
        path = [(f(y),q,1.4) for y,q in lower]
        tube(path,2,worn,8)
        path = [(f(y),q-1,-12) for y,q in lower]
        tube(path,5,shell,8)
        # Bright ring around the large opening.
        ring = [(x,y,.6) for x,y in holes[7]]
        tube(ring+ring[:1],1.5,worn,6)
        # Rows of heads: large slotted ones, and small rivets.
        for i in range(12):
            slotted(f(-440+i*70),88,6.6)
        for i in range(27):
            rivet(f(-450+i*36.6),67,5.4,3,shell if i%6 else steel)
        for i in range(24):
            y = -450+i*36
            rivet(f(y),-98,0,3.2,shell if i%5 else steel)
        for i in range(5):
            rivet(f(418+i*32),-96+i*20,0,3.2,shell)
        # Doubler and cover plates.
        for y,q,w,h,coat in ((-180,20,150,60,shell),(-390,10,120,76,frame_paint),(60,34,150,42,shell),(286,30,110,50,shell)):
            slab(pill(f(y),q,w,h,5,2),coat,2,2)
            for a in (-1,1):
                for b in (-1,1):
                    slotted(f(y)+a*(w/2-9),q+b*(h/2-9),4.8,2)
            if w > 125:
                slotted(f(y),q+h/2-9,4.8,2); slotted(f(y),q-h/2+9,4.8,2)
        # Pressed stiffener under the upper row, and a strip with the marks of the inspectors.
        loft([[(x,q,h) for q,h in ((58,0),(60,4),(63,5.4),(71,5.4),(74,4),(76,0))][::-1] for x in sorted((f(-464),f(440)))],shell,False)
        for y,q,w,h,coat in ((430,40,70,24,worn),(-300,-30,60,40,worn),(392,-4,40,34,frame_paint)):
            slab(pill(f(y),q,w,h,3,2),coat,1.6,1.6)
            for a in (-1,1):
                for b in (-1,1):
                    rivet(f(y)+a*(w/2-6),q+b*(h/2-6),1.6,2.4,steel)
        for y,q,word in ((250,2,'NO HAND HOLD'),(-60,4,'CHECK SEAL PRESSURE'),(-330,42,'L-14 HYD'),(500,-20,'FS 142')):
            say(f(y),q,word,2.8,2.3 if y == -60 else .3,plate)
        # Data plates.
        slab(pill(f(-180),22,44,22,1.5,2),card_,2.8,.8)
        for i,word in enumerate(('EQUIPMENT NO','32-15764','76301')):
            say(f(-180),28-i*6,word,2.1,2.95,plate)
        slab(pill(f(470),12,54,13,1.5,2),red,1,1)
        say(f(470),12,'INSPECT BEFORE FLIGHT',2,1.15)
        # Rod of the canopy with its clevises, on brackets.
        a, b = (f(-240),-20,24), (f(-10),-66,20)
        A, B = Vector(a), Vector(b)
        tube([A,B],7.6,frame_paint,18)
        for k0,k1,r,c in ((.0,.05,8.8,steel),(.30,.33,8.2,red),(.44,.56,9.6,casting),(.80,.83,8.2,red),(.95,1,8.8,steel)):
            tube([A.lerp(B,k0),A.lerp(B,k1)],r,c,18)
        for p in (A,B):
            q = p-(B-A).normalized()*(16 if p == A else -16)
            box(q.x,q.y,q.z+5,26,17,10,bright,3)
            box(q.x,q.y,q.z-10,38,30,13,frame_paint,4)
            hexed(q.x,q.y,6,q.z+5)
    # The opening of the lever that moves the canopy, and the lever.
    if s < 0:
        with beam(s):
            y = f(118)
            box(y,-34,-10,40,16,12,casting,2)
            hexed(y-9,-34,3.6,-10); hexed(y+9,-34,3.6,-10)
            tube([(y+12,-30,-6),(y+44,-32,0),(y+66,-38,5)],3,caps,10)
            pts = rounded([(y+58,-34),(y+74,-24),(y+94,-24),(y+94,-52),(y+74,-52)],5,3)
            loft([[(u,v,h) for u,v in ccw(pts)] for h in (2,6)],caps,False)
            say(f(150),-2,'CANOPY   OPEN     CLOSE',2.4,.3,plate)
    else:
        with beam(s):
            y = f(196)
            bundle([(y-60,-52,-14),(y-20,-44,-10),(y+20,-50,-8),(y+62,-46,-14)],7,2.4,[rubber,rubber,cream],2)
            box(y+16,-60,-12,30,12,10,casting,2)

# --- Dark bays below the beams: frames, ducts and lines --------------------------------------------------
for s in (-1,1):
    with wall(s):
        g = lambda y: -s*y
        for y in (-420,-330,-236,-150,-62,30,150,270,392,470):
            # Frame: an angle whose web has a round hole.
            top = 88 if y < 380 else 64
            for a in (-1,1):
                quad([(g(y)+a*9,-80,-43),(g(y)+a*9,top,-43),(g(y)+a*9,top,-10),(g(y)+a*9,-80,-10)],frame_paint,(a,0,0))
            holed([(g(y)-9,-80),(g(y)+9,-80),(g(y)+9,top),(g(y)-9,top)],[],frame_paint,-10,2)
            for q in (-60,-30,0,30,60):
                rivet(g(y),q,-10,2.8,frame_paint if q else steel)
        seed = 3 if s < 0 else 8
        wrapped([(g(-466),-42,-27),(g(-300),-45,-26),(g(-150),-39,-27),(g(20),-45,-26),(g(210),-40,-27)],14.6,canvas,seed,bands=14)
        wrapped([(g(210),-40,-27),(g(330),-46,-26),(g(420),-40,-27),(g(600),-30,-28)],14.6,canvas,seed+1,bands=8)
        # Upright ducts that go up behind the beam.
        for i,(y,r) in enumerate(((512,19),(556,16),(-290,16))):
            wrapped([(g(y),-84,-18),(g(y+6),-30,-12),(g(y-4),30,-16),(g(y),60 if y > 0 else 94,-26)],r,cloth if i%2 else canvas,seed+5+i,.07,4)
        corrugated([(g(-440),20,-20),(g(-340),30,-16),(g(-210),22,-20),(g(-110),52,-28)],9,rubber)
        # Thin lines in clamps, one of them in orange tape.
        for q,r,c in ((74,4,casting),(64,3.4,bright),(-68,5,rubber)):
            tube(arc([(g(-466),q,-14),(g(-200),q+4,-10),(g(40),q-2,-13),(g(300),q+3,-10),(g(600),min(q-3,44),-16)],6),r,c,10)
        for y in (-380,-196,-30,190,350,440):
            box(g(y),66,-4,9,26,6,frame_paint,1)
            hexed(g(y),82,3,-6)
        bundle([(g(-466),52,-18),(g(-250),40,-12),(g(-60),10,-16),(g(120),44,-14),(g(330),36,-12),(g(520),52,-14)],8,2.3,[rubber,rubber,sleeve,rubber,orange,rubber,cream,rubber],14,6)
        bundle([(g(-466),6,-14),(g(-330),-4,-10),(g(-180),8,-12),(g(-60),-10,-16)],6,2,[rubber,cream,rubber],7)
    # Bright duct of the coolant, in a steel clamp.
    if s > 0:
        with wall(s):
            wrapped([(g(-128),-70,-14),(g(-104),4,-12),(g(-60),36,-4),(g(-20),64,-10),(g(0),92,-24)],14,orange,21,.05,6,band=brass)
            tube([(g(-60),36,-4),(g(-56),38,-4)],17,bright,20)
            box(g(-58),54,0,7,12,8,bright,1); hexed(g(-58),58,2.6,0)


# --- Bays beside the instrument panel ------------------------------------------------------------------------
for s in (-1,1):
    # Dark skin around them.
    foot = [(396,560),(350,694),(306,742),(262,760)]
    head = [(382,560,-303),(336,690,-331),(300,740,-346),(262,760,-346)]     # just under the canopy sill
    for (a,b),(c,d) in zip(zip(foot,foot[1:]),zip(head,head[1:])):
        quad([(s*a[0],a[1],DECK),(s*b[0],b[1],DECK),(s*d[0],d[1],d[2]),(s*c[0],c[1],c[2])],inner,(-s,-.4,0))
    quad([(s*x,y,z) for x,y,z in [(262,690,-346),(300,650,-330),(362,555,-303),(396,560,-303),(350,694,-331),(306,742,-346),(262,760,-346)]],shroud,(0,0,-1))
    quad([(s*x,y,-404) for x,y in [(300,690),(392,560),(410,560),(360,700),(300,770),(262,770),(262,700)]],inner,(0,0,1))
    # Folded frames that carry the skin.
    for x,y,x1,y1,z in ((374,590,366,612,-316),(344,676,330,696,-334)):
        quad([(s*x,y,-404),(s*x1,y1,-404),(s*(x1-8),y1,z),(s*(x-8),y,z)],frame_paint,(-s,-.4,0))
    # Post between the instrument panel and the foot of the board.
    quad([(s*300,690,-398),(s*263,664,-612),(s*288,716,-612),(s*288,716,-398)],shell,(-s,-1,0))
    quad([(s*263,664,-612),(s*263,664,DECK),(s*288,716,DECK),(s*288,716,-612)],shell,(-s,-1,0))
    quad([(s*263,664,-612),(s*355,534,-612),(s*355,534,DECK),(s*263,664,DECK)],shell,(-s,-1,0))
    quad([(s*288,716,-560),(s*288,716,DECK),(s*288,790,DECK),(s*288,790,-560)],inner,(-s,0,0))
    quad([(s*232,770,DECK),(s*300,770,DECK),(s*300,770,-540),(s*232,770,-540)],inner,(0,-1,0))
    # Edge toward the wall, closed down to the deck.
    quad([(s*355,534,-612),(s*392,560,-400),(s*404,566,-400),(s*404,566,DECK),(s*355,534,DECK)],shell,(s*.4,-1,0))
    tube([(s*300,689,-398),(s*263,663,-613)],1.6,worn,8)
    for i in range(7):
        k = .1+i*.13
        p = Vector((s*300,690,-398)).lerp(Vector((s*263,664,-612)),k)+Vector((-s*1.6,8,0))
        n = Vector((-s*.86,-.5,0)).normalized()
        rod(p,p+n*2,3,steel if i%3 == 0 else shell,10)
    # Deck in front of the panels, and its rivets.
    for i in range(6):
        rivet(s*(246+i*2),548+i*19,DECK,3)
        a = Vector((s*(270+i*15),646-i*21,DECK))
        rivet(a.x,a.y,DECK,3,steel if i%2 else shell)

    # Bundles that come down from the canopy to the back of the instruments.
    k = 1 if s > 0 else -1
    bundle([(s*334,682,-338),(s*322,676,-352),(s*322,690,-376),(s*306,706,-404)],8,3,[rubber,rubber,canvas,rubber],4)
    bundle([(s*352,612,-332),(s*340,640,-344),(s*318,684,-356),(s*296,730,-362)],7,2.6,[rubber,cream,rubber,rubber],4)
    wrapped([(s*372,570,-322),(s*352,612,-352),(s*344,640,-384),(s*330,676,-404)],11,canvas,30+k,.06,5)
    tube(arc([(s*376,560,-330),(s*350,616,-334),(s*320,672,-344),(s*300,728,-354)],6),4,casting,10)
    tube(arc([(s*380,560,-352),(s*352,622,-350),(s*326,674,-354),(s*300,734,-364)],6),3,orange,8)
    # Angled plugs, their cables looping back.
    for i,(x,y,z,d) in enumerate(((304,684,-342,(.30,-.75,-.42)),(306,676,-374,(.34,-.72,-.5)),(328,652,-386,(-.1,-.8,.5)))):
        end = plug((s*x,y,z),(s*d[0],d[1],d[2]),9.6 if i < 2 else 8,casting if i < 2 else olive)
        w = Vector((s*d[0],d[1],d[2])).normalized()
        tube(arc([end-w*3,end+w*8,end+Vector((s*20,8,-6)),Vector((s*(x+30),y+18,z+14)),Vector((s*(x+20),y+44,z+4))],6),3.6,rubber,10)
        p = end+Vector((s*17,6,-5))
        tube([p,p+Vector((s*5,3,2))],4.6,cream,10)
    box(s*300,706,-372,18,20,30,casting,2)

with local(346,634,-368,-atan2(130,92)), local(0,0,0,tau/4-.1,'X'):
    # Ribbed black box above the lamps, and the switch beside it.
    slab(pill(-16,2,64,50,5,3),caps,30,34)
    for i in range(4):
        box(-16,-10+i*8,32,42,4,3,rubber,.6)
    for a in (-1,1):
        for b in (-1,1):
            small(-16+a*26,2+b*19,2.4,30)
    slab(pill(44,-6,44,40,4,3),caps,18,20)
    tog(44,-8,-1,z=18)
    say(44,8,'GROUND TEST',2,18.3)

# --- Left sub-panel --------------------------------------------------------------------------------------------
with board(-1):
    a, b = 79.5, 108.5
    outline = [(-a,-b),(a,-b),(a,b-3),(a-3,b),(-30,b),(-52,b-5),(-68,b-18),(-a,b-44)]
    holes = [circle(x,84,11.4,28) for x in (-4,25,54)]+[circle(x,53,10,26) for x in (-56,-29)]
    holed(outline,holes,plate,3,6,caps)
    quad([(u*1.0,v*1.0,-4) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],shroud,(0,0,1))
    edge_wear(ccw(outline),3,16)
    for x,y,r in [(x,84,11.4) for x in (-4,25,54)]+[(x,53,10) for x in (-56,-29)]:
        turned(x,y,[(r+3.6,3),(r+3.4,4.6),(r+1.6,5),(r,4),(r-.4,1)],caps,32)
    screen('GEAR STATE',25,84,-1.6,86,26,shroud)
    screen('SURFACES',-42.5,53,-1.6,52,24,shroud)
    ring = pill(25,84,92,31,15,6)
    for (p,q),(u,v) in zip(ring,ring[1:]+ring[:1]):
        stroke(p,q,u,v,3.2,.5,shroud)
    for x,word in ((-4,'LEFT'),(25,'NOSE'),(54,'RIGHT')):
        say(x,65.4,word,2.7)
    say(25,58.6,'GEAR',2.7)
    say(-56,68.6,'SLATS',2.6); say(-29,68.6,'FLAPS',2.6)
    say(20,49,'BOOST PUMP\nPRESS',2.6)
    for name,x,y in (('BOOST L',-3,20),('BOOST R',45,10)):
        z = dial(x,y,19,name,4.8)
        ticks(x,y,z,18.6,[90+63*i for i in range(6)],4.4,1)
        ticks(x,y,z,18.6,[90+12.6*i for i in range(26) if i%5],2.4,.5)
        ring_of(x,y,z,12,[(90+63*i,i) for i in range(6)],2.4)
        say(x,y+6.6,'BOOST PUMP',2,z); say(x,y-6,'PSI X 10',2,z)
    z = dial(-53,14,21,'TRIM',5)
    ticks(-53,14,z,20,[210+20*i for i in range(7)],4.4,1)
    ticks(-53,14,z,20,[210+5*i for i in range(25) if i%4],2.4,.5)
    say(-47,27,'NOSE UP',2,z); say(-47,1,'NOSE DN',2,z); say(-44,14,'STAB\nTRIM',2,z)
    say(-26,-19,'EXTERNAL\nLIGHTS',2.6)
    say(-26,-31,'TAXI LT',2.2); say(-9.6,-42,'OFF',2.2); say(-26,-54,'LDG LT',2.2)
    tog(-26,-42,-1)
    say(28,-25,'EXT STORES\nEMER REL',2.6)
    # The knob that lets the stores go, in its striped collar.
    turned(23,-60,[(20,3),(20,7),(19,8),(18,8)],caps,40)
    for i in range(14):
        n = 6
        a0, a1 = i*tau/14, (i+1)*tau/14
        ring0 = [a0+(a1-a0)*k/n for k in range(n+1)]
        for (r0,z0),(r1,z1) in (((18.4,7),(18,22)),((18,22),(16.4,24))):
            first = len(vertices)
            for r,h in ((r0,z0),(r1,z1)):
                vertices.extend(frame_() @ Vector((23+r*cos(t+h*.02),-60+r*sin(t+h*.02),h)) for t in ring0)
            for k in range(n):
                face((first+k,first+k+1,first+n+2+k,first+n+1+k),safety if i%2 else rubber,True)
    turned(23,-60,[(16.6,24),(15.8,24.6),(15,20)],caps,36)
    loft([oval(23,-60,h,r,r,36) for h,r in ((14,14.6),(23,14.6),(24.4,13.8),(24.8,12.6))],caps)
    say(23,-60,'PUSH\nTO\nRELEASE',2.3,25,engraving)
    say(62,-38,'ARI',2.6)
    push(62,-52,5,caps,9)
    turned(62,-52,[(8.4,3),(8.4,4),(7.4,4.4)],caps,6)
    for x,y in ((-34,92),(66,38),(-46,-68),(66,-14),(-62,-24),(66,-88),(-8,-90)):
        dzus(x,y,7)
    for x,y in ((-70,-98),(72,101),(-72,54),(26,-99)):
        small(x,y,3)
    say(-46,-88,'CAUTION',2.4)
    say(-46,-95,'ARM ONLY IN FLIGHT',2)

# Cable with steel plugs that crosses in front of that board's upper corner.
end = plug((-398,500,-416),(.18,.86,.10),9,bright)
tube(arc([end-Vector((1,3,0)),(-380,560,-404),(-352,620,-376),(-318,672,-352),(-300,722,-350)],7),6.4,rubber,14)
plug((-398,500,-416),(-.3,-.8,-.3),8,bright,30)

# Lamp of the recorder on the post, and the bracket of the brake handle under it.
with local(-279,694,-506,.50), local(0,0,0,tau/4-.16,'X'):
    slab(outline_of(30,46,''),caps,6,8)
    jewel(0,6,green,5.4,6)
    say(0,-10,'RECORDER\nON',2,6.3)
    small(-10,18,2,6); small(10,18,2,6)
with local(-266,642,-588):
    # Bent sheet with an oval slot, through which the shaft of the handle comes.
    with local(0,0,0,.12), local(0,0,0,tau/4,'X'):
        holed(rounded([(-24,-50),(24,-50),(24,20),(12,38),(-24,38)],7,4),[pill(0,2,13,34,6,5)],shell,0,3,worn)
        quad([(-24,-50,-14),(24,-50,-14),(24,38,-14),(-24,38,-14)],shroud,(0,0,1))
        for x,y in ((-17,-40),(17,-40),(-17,30)):
            hexed(x,y,3.6)
with part('Switch BRAKE',-266,606,-586):
    rod((0,5,2),(0,44,2),5,rubber,16)
    rod((0,12,2),(0,24,2),7.4,casting,16)
    # Bar with round ends and bands across it, its name down the face.
    body = finer([(-46,2,3),(-44,8,6),(-38,11,7.4),(0,11.6,8),(38,11,7.4),(44,8,6),(46,2,3)],3)
    loft([[(a,b,h) for a,b,_ in oval(0,-4,0,r,q,24,.7)] for h,r,q in body],safety)
    for i in range(5):
        h = -34+i*17
        loft([[(a,b,h+d+a*.55) for a,b,_ in oval(0,-4,0,11.85,8.3,24,.7)] for d in (0,7)],rubber)
    with local(0,-12.4,0), local(0,0,0,tau/4,'X'):
        slab(pill(0,0,8.6,78,3,3),rubber,.5,1)
        for i,c in enumerate('EMER BRAKE'):
            say(0,34-i*7.6,c,4,.7)

# --- Right sub-panel: the lamps ---------------------------------------------------------------------------------
with board(1):
    a, b = 79.5, 108.5
    outline = [(-a,-b),(a,-b),(a,b-60),(a-24,b-30),(a-44,b-22),(-10,b-22),(-20,b-8),(-a,b-4)]
    x0, y0, cw, ch = -40, 27, 27, 9
    columns = ((1,14),(1,13),(4,12),(7,12))
    stairs = []
    for i,(top,low) in enumerate(columns): # Over the tops of the columns, and back under them.
        stairs += [(x0+i*cw,y0-(top-1)*ch),(x0+(i+1)*cw,y0-(top-1)*ch)]
    for i in (3,2,1,0):
        stairs += [(x0+(i+1)*cw,y0-columns[i][1]*ch),(x0+i*cw,y0-columns[i][1]*ch)]
    clean = [p for i,p in enumerate(stairs) if p != stairs[i-1]]
    clean = [p for i,p in enumerate(clean) if not ((clean[i-1][0] == p[0] == clean[(i+1)%len(clean)][0]) or (clean[i-1][1] == p[1] == clean[(i+1)%len(clean)][1]))]
    holed(outline,[clean],plate,3,7,caps)
    quad([(u,v,-6) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],shroud,(0,0,1))
    edge_wear(ccw(outline),3,14)
    screen('CAUTION',x0+cw*2,y0-ch*7,0,cw*4,ch*14,shroud)
    for i,(top,low) in enumerate(columns): # Bars between the lamps.
        for j in range(top-1,low+1):
            box(x0+cw*(i+.5),y0-j*ch,3.5,cw,1.5,3.4,caps)
        for q in (0,1):
            box(x0+cw*(i+q),y0-(top-1+low)*ch/2,3.9,2.6,(low-top+1)*ch+1.4,3.8,caps)
    for x,y in ((20,48),(62,8),(68,-62),(60,-96),(-8,40)):
        dzus(x,y,6)
    for x,y in ((-72,98),(72,-102),(-46,-102),(28,78)):
        small(x,y,3)
    say(30,-104,'WARNING LIGHTS',2.2)
    # Cards of the compass and of the limits, and the two lamps of the voice coder.
    for y,h,rows in ((66,46,6),(10,56,8)):
        slab(pill(-60,y,32,h,1.5,2),card_,4,1)
        slab(pill(-60,y,30.4,h-1.6,1,2),caps,4.3,1)
        say(-60,y+h/2-5,'FOR' if rows == 6 else 'AIRSPEED',2,4.5)
        for i in range(rows):
            for k in (-1,1):
                box(-60+k*7.4,y+h/2-11-i*5.4,4.6,12.6,3.6,.5,frame_paint)
    with local(-60,-64,0):
        slab(outline_of(24,72,''),caps,13,16)
        for k in range(5):
            box(-13,-20+k*10,10,3,4,12,casting)
        jewel(1,20,orange,5,13); jewel(1,-22,green,5,13)
        dzus(1,-1,5,13)
        with local(-8.4,0,0,tau/4):
            say(0,0,'KY-28 MODE',2.2,13.3)

# --- Handles ----------------------------------------------------------------------------------------------------------
def bar(points, coat, bolts=()):
    """Flat arm: rows of (x, y, z, half width across, half height)."""
    rows = []
    for i,(x,y,z,a,b) in enumerate(points):
        p, q = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        d = Vector((0,q[1]-p[1],q[2]-p[2])).normalized()
        up = Vector((0,-d.z,d.y))
        c = Vector((x,y,z))
        rows.append([c+Vector((u*a,0,0))+up*v*b for u,v in rounded([(-1,-1),(1,-1),(1,1),(-1,1)],.35,2)])
    n = (rows[0][1]-rows[0][0]).cross(rows[0][2]-rows[0][1])
    way = rows[1][0]-rows[0][0]
    loft(rows if n.dot(way) > 0 else [r[::-1] for r in rows],coat,False)


with part('Handle GEAR',-301,690,-385):
    # From the pivot to the wheel: 17 right, 168 back, 70 down.
    hub = Vector((17,-168,-70))
    bar([(0,40,17,3,10),(0,0,0,3.4,11),(0,-80,-31,3.4,11.5),(0,-104,-43,3.4,12),(0,-168,-70,3.4,13),(0,-178,-74,3.2,8)],caps)
    bar([(1.5,-86,-35,4.4,13.5),(1.5,-150,-62,4.4,14)],caps)
    for y,z in ((-98,-40),(-118,-49)):
        rod((5,y,z),(7.4,y,z),4,steel,14)
        rod((-3,y,z),(-5,y,z),4,steel,6)
    # Wheel: a thick clear drum with ribs around its rim.
    def drum_(x0, x1, r0, r1, coat, n=56):
        loft([[hub+Vector((x,r*cos(i*tau/n),r*sin(i*tau/n))) for i in range(n)] for x,r in ((x0,r0),(x1,r1))],coat)
    n = 56
    rows = [(-13,30),(-12.6,34.6),(-11.4,36.4)]
    for i in range(5):
        x = -10+i*4.6
        rows += [(x,37.4),(x+2.7,37.4),(x+3.1,36.4),(x+4.1,36.4)]
    rows += [(13,36.4),(14.2,34.8),(14.6,32),(13.4,30.4),(13.2,12),(14.4,11),(14.6,3)]
    loft([[hub+Vector((x,r*cos(i*tau/n),r*sin(i*tau/n))) for i in range(n)] for x,r in rows],wheel_)
    rod(hub+Vector((14.2,0,0)),hub+Vector((15.6,0,0)),4.6,steel,18)
    rod(hub+Vector((15.2,0,0)),hub+Vector((15.8,0,0)),3.4,casting,18)

with part('Handle HOOK',301,690,-385):
    # Cranked arm, pressed from one plate, that ends around the red grip.
    way = finer([(0,40,14,4,10),(0,0,0,4.4,11),(-3,-50,-14,4.4,11),(-9,-84,-26,5,11),(-14,-100,-32,8,13),(-15,-118,-39,9,15),(-15,-134,-46,8,14),(-15,-140,-49,4,9)],3)
    bar(way,caps)
    tube([(p[0]+(-3.6),p[1]-2,p[2]+p[4]-.6) for p in way[3:12]],.6,steel,6)
    body = finer([(-96,2,3),(-98,7,8),(-106,10.4,12.4),(-118,11,13.6),(-130,10,12.4),(-138,7,8.6),(-141,2,3)],3)
    rows = []
    for y,p,q in body:
        z = -36+(y+106)*.36
        rows.append([Vector((-23+p*.9*cos(t),y,z+4+q*sin(t))) for t in [i*tau/28 for i in range(28)]])
    loft(rows[::-1] if (rows[4][1]-rows[4][0]).cross(rows[4][2]-rows[4][1]).dot(rows[5][0]-rows[4][0]) < 0 else rows,wheel_)
    with local(-24,-144,-50), local(0,0,0,tau/4,'X'):
        slab(pill(6,0,24,12,4,3),caps,4,8)

# --- Left console -------------------------------------------------------------------------------------------------------
def nameplate(s, y, word):
    """Black tag on the rail, to be read from the seat."""
    with deck(s), local(-s*79.4,y,1.4,-s*tau/4):
        box(0,0,4,len(word)*2.7+8,7.4,1,caps,.8)
        say(0,0,word,2.4,4.2)


with deck(-1):
    # Anti-skid and volume, cut to the slope of the board.
    pts = [(-81,452),(-5,452),(-5,570),(-38,522),(-81,512)]
    slab(pts); edge_wear(ccw(pts),3,6)
    rule(-43,452,-43,516,.8)
    dzus(-70,502); dzus(-18,476)
    say(-61,494,'VOLUME',2.4)
    turn_knob(-62,480,8,12,n=9)
    say(-62,463,'CANOPY/\nLOW ALT',2.4)
    say(-21,533,'ANTI-SKID',2.4); say(-21,525,'ON',2.2)
    tog(-21,511,1); say(-21,498,'OFF',2.2)
    say(-22,461,'TEST',2); push(-34,484,3.2)
    box(-44,438,5,62,15,3,caps,1.5)
    box(-44,438,5.4,57,10.6,1,shroud)
    say(-44,438,'ANTI-SKID\nINOPERATIVE',2,5.6,yellow)

    with unit(38,548,72,72,'2',((-26,27),),4):
        z = dial(8,1,23.4,'OXYGEN',4.6)
        ticks(8,1,z,22.6,[240+20*i for i in range(0,11,2)],4.6,1)
        ticks(8,1,z,22.6,[240+10*i for i in range(21) if i%4],2.8,.5)
        ring_of(8,1,z,14.6,[(240+20*i,i) for i in range(0,11,2)],2.6)
        say(8,-9.6,'LIQUID OXYGEN\nLITERS',2,z)
        say(-26,12,'OXYGEN\nTEST',2.2)
        push(-26,-4,4.2,red,8)
        small(-24,-22); small(30,29)
    with unit(32,464,84,78,'134',((0,8),),6):
        say(-4,33,'OXYGEN REGULATOR',2.8); say(-4,27,'PRESSURE DEMAND',2.1)
        slab(pill(-25,14,17,9,4,4),caps,3.8,1); slab(pill(-25,14,14,6.4,3,4),frame_paint,4.1,1)
        say(-25,5.4,'FLOW',2.4)
        z = dial(23,10,12.6,None,2.6,325)
        ticks(23,10,z,12,[225+27*i for i in range(11)],2.6,.6)
        say(23,5,'PSI',2,z)
        slot_lever(-36,-20,6,24,cream,.1,red)
        say(-22,-11,'EMERGENCY',2); say(-24,-19,'NORMAL',2); say(-22,-28,'TEST\nMASK',2)
        slot_lever(-6,-20,8,24,cream,-.2)
        say(7,-11,'100%\nOXYGEN',2); say(7,-28,'NORMAL\nOXYGEN',2)
        say(22,-20,'SUPPLY',2.2); say(28,-11,'ON',2); say(28,-30,'OFF',2)
        slot_lever(36,-20,7,26,green,.2)
        hexknob(5,20,3.2,9,steel)

    # Outboard engine controls: a narrow strip with a broken outline.
    pts = [(-81,241),(-47,241),(-44,247),(-44,428),(-73,428),(-81,420),(-81,372),(-76,366),(-76,318),(-81,312)]
    slab(pts); edge_wear(ccw(pts),3,10)
    with local(-61,334,0):
        dzus(9,86)
        say(-6,85,'DE-ICE',2.1); tog(-6,74,-1); say(-4,64,'NORMAL',2.1); say(0,55,'ENGINE\nANTI-ICING',2.2)
        say(-4,43,'UPR',2.1); tog(6,34,1); say(-6,34,'LWR',2.1); say(1,21,'COMM\nANTENNA SEL',2.2)
        dzus(-4,8)
        say(2,-3,'ARS-107',2.1); tog(-2,-14,1); say(1,-27,'ASG-26\nLCOSS DIS',2.2)
        dzus(6,-41,5.6)
        say(-3,-52,'APS-107',2.1); tog(-6,-63,1); say(0,-77,'APQ-120\nDVST DIS',2.2)

    # Quadrant: two slots with brushes, between raised guides.
    slots = [pill(x,333,10,152,5,5) for x in (-27,3)]
    pts = [(-42,240),(20,240),(20,424),(-42,424)]
    holed(pts,slots,plate,3,8,shroud)
    edge_wear(pts,3,10)
    for x in (-27,3):
        quad([(x-8,250,-34),(x+8,250,-34),(x+8,416,-34),(x-8,416,-34)],shroud,(0,0,1))
        for a in (-1,1):
            quad([(x+a*5,254,-34),(x+a*5,412,-34),(x+a*5,412,-2),(x+a*5,254,-2)],shroud,(-a,0,0))
        ring = [(u,v,3.6) for u,v in pill(x,333,14,156,7,5)]
        tube(ring+ring[:1],1.1,caps,8)
        for i in range(38): # Brushes that keep the dust out.
            for a in (-1,1):
                y = 262+i*3.8
                stroke(x+a*5,y,x+a*(1.2+dice.random()),y+dice.uniform(-1.4,1.4),1.6,1.6,rubber)
    for y,word in ((264,'OFF'),(285,'IDLE'),(362,'MIL'),(396,'MAX')):
        say(-12,y,word,2.7)
        rule(-20,y-5,-4,y-5)
    for i in range(12):
        rule(-13,293+i*5,-11,293+i*5,.5)
    with local(14.4,316,0,tau/4):
        say(0,0,'INCREASE',2)
    rule(14.4,330,14.4,350); rule(14.4,350,12.8,346); rule(14.4,350,16,346)
    say(-14,418,'THROTTLE FRICTION',2)
    slot_lever(-36,333,4,34,caps,.2)
    for x,y in ((-37,247),(15,247),(15,410),(-37,410)):
        small(x,y,2.4)

    # Inboard engine controls.
    with unit(48,308,52,140,'24',((-17,54),(15,17)),8):
        say(8,57,'ENGINE START',2.2)
        cradle(10,40,28,24)
        tog(10,40,0,live='START',tip='pale')
        say(-17,40,'RESET\nCORR',2); tog(-16,27,1); say(-16,13,'CORR\nOFF',2)
        stack(-4,25,'CADC',2,4)
        say(-2,2,'ENGINE  MASTER',2.4); say(-14,-5,'LEFT',2); say(13,-5,'RIGHT',2)
        box(-1,-18,4.4,12,13,2,caps,1.4)
        tog(-14,-18,1,tip='pale'); tog(13,-18,1,tip='pale')
        say(-1,-32,'RUDDER TRIM',2.2)
        cradle(1,-49,28,24); tog(1,-49,0)
        say(-19,-49,'L',2.6); say(20,-49,'R',2.6)
        push(-19,-62,3)
    # Square button on its orange boot.
    disk(46,400,2,21,4,frame_paint,40)
    for a in range(45,360,90):
        small(46+17*cos(radians(a)),400+17*sin(radians(a)),2.2,2)
    loft([oval(46,400,h,r,r,36) for h,r in finer([(2,14.6),(4,15.4),(6,14.2),(8,15),(10,13.6),(13,10)],3)],orange)
    loft([[(46+a,400+b,h) for a,b in pill(0,0,w,w,2,2)] for h,w in ((12,17),(24,17),(25.4,15))],caps,False)

    # Fuel.
    with unit(-44,175,76,114,'2',((-29,-40),(30,49),(32,-46)),8):
        say(-22,51,'STOP\nTRANS',2.1); tog(-22,37,1,tip='black'); say(-22,25,'NORMAL',2); say(-22,16,'INT WING\nTRANS',2.2)
        say(3,53,'INT ONLY',2); flap(3,34,12,24); tog(3,31,1); say(3,16,'ALL\nTANKS',2)
        say(26,37,'AIR\nREFUEL',2.1); cradle(26,20,18,22); tog(26,20,-1,k=.9)
        say(26,5,'RETRACT',2)
        hexknob(-26,2,7); say(-25,-12,'INT WING\nDUMP',2.2); say(-10,1,'NORM',2)
        say(4,3,'REFUEL SEL',2)
        loft([[(2+r*sin(a),-12+r*cos(a),h) for a in (0,-tau/3,tau/3)] for h,r in ((3,3),(12,3),(13,9.6),(19,9),(20,8))],ivory,False)
        say(2,-26,'CENTER',2); say(2,-34,'EXT\nTRANS',2.2)
        say(27,-9,'CHECK',2); tog(20,-19,-1,k=.86); tog(33,-19,-1,k=.86)
        say(27,-30,'NORMAL',2); say(27,-37,'BOOST PUMP',2)
        say(0,-51,'FUEL SYSTEM',2.9)

    # Radio aids.
    with unit(35.5,209,77,46,'1234',(),4):
        window('NAV SET',1,10,30,10)
        stack(-20,10,'NAV',2.4,5)
        turned(4,-10,[(11,3),(11,8),(10,9),(8.6,9)],caps,36); turn_knob(4,-10,8,16,n=14)
        say(-22,-3,'NAV VOL',2.1); turn_knob(-22,-12,4.8,12)
        say(28,-2,'MB VOL',2.1); turn_knob(28,-11,4.8,12)
        say(28,19,'VOR/MKR',2); push(29,11,3); say(29,4,'TEST',2)
        small(-32,-1); small(35,2,2)

    # Autopilot.
    with unit(35.5,137,77,92,'134',((-17,4),(22,4),(-13,-30),(14,-34)),7):
        for x,word in ((-26,'YAW'),(-2,'ROLL'),(22,'PITCH')):
            tog(x,29,1,tip='black'); say(x,17,word,2.4)
        say(3,42,'ENGAGE  STAB AUG',2.2)
        stack(35,8,'AFCS',2.6,5)
        say(1,-10,'ENGAGE',2.2); tog(1,-21,-1); say(1,-33,'AFCS',2.4)
        say(27,-10,'ENGAGE',2.2); tog(27,-21,-1); say(27,-33,'ALT',2.4)
        say(-27,-14,'FAST\nSYNC',2)

    # Intercom.
    with unit(35.5,60,77,56,'14',(),5):
        say(-25,20,'VOL',2.4)
        turned(-25,1,[(12,3),(12,3.8),(10,4),(9,3.6)],bright,32); turn_knob(-25,1,9,14,n=20)
        wing(3,-3,150,10.4,14,marks=((-28,'B/U'),(0,'NORM'),(30,'EMER')),far=5)
        say(29,22,'RADIO\nOVERRIDE',2); tog(29,6,-1); say(18,12,'HOT\nMIC',2); say(26,-10,'COLD MIC',2)
        push(19,-19,2.6); stack(36,-2,'ICS',2.2,4.4)
        dzus(-24,-20,5); small(-6,-22); small(31,-20)

    # Flares: six grey knobs in two columns, and the lamps beside them.
    with unit(-60,57,44,114,'1234',(),6):
        say(0,50,'AN/ALE-40',2.4)
        turned(-10,36,[(7,3),(7,4.4),(6,5)],bright,24); push(-10,36,4.6,orange,8); say(7,36,'1.5 AMP',2)
        for i,word in enumerate(('CHAFF\nBURST','CHAFF\nSALVO','FLARE\nBURST')):
            y = 16-i*25
            slab(pill(0,y,41,23,1.5,2),caps,3.9,1)
            for x in (-13,13):
                wing(x,y+1,(20,-30,40,0,65,-20)[i*2+(x > 0)],6.4,12,ivory,z=3.9)
            with local(0,y,0,-tau/4):
                say(0,0,word,2,4.2)
            say(-13,y-9,'INTV',2,4.2); say(13,y-9,'COUNT',2,4.2)
    with unit(-21,64,30,100,'2',((0,40),(-1,-41)),6):
        say(0,28,'AN/ALE-40',2.1)
        jewel(-6,15,green); say(8,15,'ON',2.1); rule(1,15,4,15)
        jewel(-6,-5,lens); say(7,-13,'FLARES',2)
        tog(2,-22,1); say(1,-32,'NORMAL',2)

    # Gyro, steps, voice coder.
    with unit(-60,-46,44,82,'14',((13,32),(-14,-32)),5):
        say(-4,33,'FAST ERECT',2); say(-14,22,'GYRO',2.1); tog(3,22,1); say(3,11,'NORMAL',2)
        say(1,3,'AURAL TONE\nCONTROL',2.1); wing(4,-14,40,9.4,14,ivory); say(-4,-31,'LOW',2); say(14,-31,'HIGH',2)
    with unit(-20,-34,32,88,'',((0,34),(0,-34)),4):
        say(0,22,'INDICATOR\nPROTRUDING',2); say(0,14,'STEPS UP',2.5)
        turned(0,0,[(8,3),(8,5),(7,6),(4.4,6.4),(4,4)],caps,30); disk(0,0,6,3.8,3,frame_paint,20)
        say(0,-13,'STEPS DOWN',2.5); say(0,-21,'INDICATOR\nFLUSH',2)
    with unit(39,-26,70,106,'1234',((0,-12),),6):
        say(0,44,'KY-28',2.6); say(-14,34,'POWER',2.1); say(16,34,'MODE',2.1)
        wing(-14,18,-40,9,14,marks=((-60,''),(0,'ON'),(60,'')),far=4); say(-27,8,'OFF',2); say(1,8,'RLY',2)
        wing(17,18,30,9,14,marks=((-50,'P'),(50,'C')),far=4)
        say(-16,-22,'ZEROIZE',2.1); flap(-16,-38,13,24); say(14,-22,'DELAY',2.1); tog(14,-33,1); say(14,-45,'OFF',2)

    # Behind the hip: the valve of the suit in its round opening, its hose, and blank plates.
    with unit(-42,-196,78,206,'1234',((-28,-88),(28,90),(-28,90),(28,-88)),8,coat=frame_paint,thick=4):
        disk(-4,34,3.4,33,2,shroud,44)
        turned(-4,34,[(35,3),(35,4.4),(33,4.8),(32,3.2)],worn,44)
        loft([[(-4+a,38+b,h) for a,b in rounded([(-18,-22),(14,-22),(22,-8),(22,22),(-10,24),(-18,14)],4,3)] for h in (3,26,28)],casting,False)
        turned(-2,42,[(9,28),(9,30.6),(7.6,31.6),(.1,31.8)],casting,28)
        for x,y in ((-14,20),(10,54),(-14,48),(12,22)):
            small(x,y,2.4,28)
        rod((-4,20,16),(-4,-4,18),10.6,bright,28); rod((-4,-4,18),(-4,-10,18),12.6,casting,28); rod((-4,-10,18),(-4,-26,18),9,bright,24)
        rod((-4,-26,18),(-4,-44,18),12,casting,28)
        say(0,-72,'ANTI-G SUIT VALVE',2.4)
    corrugated([(-46,-238,18),(-44,-280,24),(-20,-330,34),(4,-372,34),(20,-404,20),(24,-430,-8)],12,canvas)
    with unit(39,-140,70,112,'1234',((-24,40),(24,-40)),6):
        slab(pill(0,0,46,56,3,3),caps,3.8,1.2)
        for i in range(5):
            box(0,-18+i*9,4.6,36,3.4,1,rubber,.8)
    with unit(39,-250,70,96,'1234',((0,0),),6,coat=frame_paint):
        say(0,30,'NO STEP',3,3.3,plate)

for y,word in ((536,'OXYGEN PANEL'),(208,'NAV PANEL'),(150,'FUEL PANEL'),(96,'AFCS PANEL')):
    nameplate(-1,y,word)

# --- Right console --------------------------------------------------------------------------------------------------------
with deck(1):
    # Corner of bare grey metal with the knob of the emergency vent.
    pts = [(-82,520),(82,520),(82,458),(23,458),(23,522),(-10,560),(-56,656),(-82,656)]
    slab([(-74,522),(20,522),(23,519),(23,458),(82,458),(82,505),(34,536),(-52,656),(-74,656)],shell,1.4,3)
    for x,y in ((-66,640),(-66,600),(-44,622),(-66,566),(-20,590),(10,552),(66,466),(74,496),(34,466)):
        rivet(x,y,1.4,3.2,shell if x < 0 else steel)
    turned(53,492,[(22,1.4),(22,4),(20.6,5.4),(12,6.6),(11,6)],bright,14)
    loft([oval(53,492,h,r,r,32) for h,r in ((5,12.4),(7,11.4),(14,11.4),(15.4,12.6),(20,12.6),(21,11.6))],casting)
    disk(53,492,21.5,11,1,frame_paint,30)
    say(53,492,'PUSH\nREL',2.6,21.7)
    for i,c in enumerate('PULL TO OPEN'):
        a = radians(-124+i*22.5)
        with local(53-16.6*sin(a),492-16.6*cos(a),6.4,-a):
            say(0,0,c,2.6,.1,plate)
    turned(6,540,[(9,1.4),(9,4),(7,6),(5.6,6)],nickel,24); loft([oval(6,540,h,r,r,20) for h,r in ((3,5),(9,5),(10,4))],caps)

    with unit(-36,544,76,38,'34',(),5):
        say(6,8,'MASTER\nCAUTION',2.6); push(-22,2,5.2); say(-20,-11.6,'RE-SET',2.4); rule(-10,-11.6,16,-11.6)
        small(28,-10)
    with unit(-27,489,94,64,'14',(),6):
        window('TACAN SET',-14,13,40,13)
        say(-14,26.6,'CHANNEL',2.4); stack(-42,4,'TCN',2.4,5.4)
        push(-41,24,3)
        wing(-33,-18,-60,9,15); push(-17,-9,3); say(-17,-3,'+',2.4)
        push(-14,-21,3.4,red,6); say(-3,-22,'TEST',2.1)
        say(2,-3,'Q     Q',2)
        turned(6,-13,[(9,3),(9,6),(8,7)],caps,30); wing(6,-13,-70,8,15,skirt=False)
        say(21,26,'VOL',2.1); turn_knob(20,16,5,12); push(33,22,3); small(41,25)
        wing(31,-10,0,10,15,marks=((-75,''),(-38,'REC'),(0,'T/R'),(38,'A/A'),(75,'')),far=4); say(16.4,-3,'OFF',2)

    # Radio.
    with unit(-27,395,94,114,'1234',(),9):
        say(-32,53,'COMM CMD',2); jewel(-28,42,green,5)
        say(4,53,'NAV CMD',2); jewel(4,42,green,5)
        say(22,53,'SQ',2.1); tog(22,42,1,k=.8); say(34,50,'ON',2); say(34,36,'OFF',2)
        say(-13,48,'VOL',2); turn_knob(-13,37,3.8,10,bright)
        say(0,29.6,'FREQUENCY-MHZ',2.4)
        window('UHF SET',0,19,64,10)
        for x,d in ((-32,-90),(-11,0),(10,15),(31,0)):
            turned(x,1,[(9.4,3),(9.4,3.8),(8.4,4)],plate,26)
            wing(x,1,d,8,14)
        rule(-44,-11,-20,-11); rule(-20,-11,-20,-55); rule(-20,-32,-44,-32)
        say(-31,-14.4,'COMM CHAN',2); turn_knob(-35,-23,5.4,11,ivory,8); digits(-24,-23,'1',5)
        hexknob(-35,-44,5.6,12); digits(-24,-42,'1',5); say(-34,-54,'AUX CHAN',2)
        say(-8,-15,'PRESET',2); tog(6,-16,0,-1,k=.8); say(20,-15,'MANUAL',2)
        push(38,-18,3.6); say(37,-26,'TONE',2)
        wing(8,-38,20,10.6,16,far=5)
        for x,y,word in ((-12,-32,'OFF'),(-10,-25.4,'T/R'),(26,-27,'ADF'),(29,-34,'GUARD'),(25,-41,'ADF'),(-11,-40,'CMD'),(-10,-47,'ADF')):
            say(x,y,word,2)
        turn_knob(37,-47,5,12); say(24,-53,'VOL',2)
        small(44,29,1.8)
        with local(43.6,-3,0,-tau/4):
            say(0,0,'UHF COMM',2.2)

    # Identification.
    with unit(-27,284,94,102,'1234',((-9,20),(12,21),(-20,-16),(1,-15),(22,-14)),7):
        say(-32,46,'CODE',2); wing(-32,32,35,9.6,16)
        say(32,46,'MASTER',2); wing(32,32,60,9.6,16)
        for x,word in ((-9,'REPLY'),(12,'TEST')):
            say(x,47,word,2); jewel(x,35,caps,4.8)
        for x,word in ((-24,'M-1'),(-9,'M-2'),(6,'M-3/A'),(21,'M-C')):
            say(x,11.6,word,2); tog(x,3,1,k=.82); say(x,-6,'OUT',2)
        say(38,14,'RAD\nTEST',2); tog(37,2,0,k=.82); say(37,-7,'MON',2)
        say(-40,12,'AUDIO',2); tog(-39,3,1,k=.82); say(-39,-6,'LIGHT',2)
        say(-37,-13,'MODE 4',2); tog(-38,-25,1,tip='black',k=.9); say(-38,-36,'OUT',2)
        say(36,-13,'IDENT',2); tog(37,-23,0,k=.82); say(37,-33,'MIC',2)
        say(-19,-26,'MODE 1',2); say(12,-26,'MODE 3/A',2)
        for i in range(6):
            x = -24+i*10.4
            box(x,-39,4,5.4,17,1,caps,.8); box(x,-39,4.3,3.4,15,.6,shroud)
            box(x,-39,5,5.6,7,2,caps,.6); say(x,-39,'0',2.6,5.2)
        say(-37,-45,'IFF',2.6)

    # Stores.
    with unit(-27,170,94,120,'1234',((-36,32),(36,32),(-37,-15),(-18,-16),(34,-32)),8):
        for i in range(5):
            x = -32+i*16
            box(x,48,8,15,13,6,caps,1); box(x,48,8.4,13,11,1,lens,.8); stroke(x-6,48,x+6,48,8.7,.6,shroud)
        say(0,35,'STATION SELECTION',2.3); say(0,28,'DCU-94/A',2.1)
        for x,word in zip((-32,-16,0,16,32),('LO','LI','CL','RI','RO')):
            say(x,22,word,2.1)
            box(x,11,4,9.4,15,1.2,nickel,1.6); tog(x,11,0,-1,k=.8,z=4)
        rule(-46,-1.6,46,-1.6)
        say(-23,-6,'LAMP TEST',2); push(-6,-7,3.6); say(13,-6,'MSL TEST',2); push(36,-8,3.6)
        # Red bar of the release lock, in a well.
        box(-20,-38,4.4,12,36,2,caps,1.5); box(-20,-38,4.6,9.4,33,.6,shroud)
        prof = [(-15,0),(-15,8),(-12,10),(9,6),(14,3),(14,0)]
        loft([[(-20+d,-38+a,4+b) for a,b in prof][::-1] for d in (-4,4)],red,False)
        say(-36,-38,'MASTER\nRELEASE\nLOCK',2.1)
        wing(9,-33,42,11,17,far=5)
        for x,y,word in ((9,-17,'BOMB AIR'),(-7,-24,'GRD'),(-7,-34,'SAFE'),(-6,-44,'OFF'),(28,-19,'MSL')):
            say(x,y,word,2)
        say(33,-44,'BOMB TEST',2); push(36,-52,3.4)
        slab(pill(12,-53,20,9,3,3),caps,4,1); small(6,-53,1.6,4); small(18,-53,1.6,4)

    # Compass and outer lights, to be read by a pilot who looks right.
    with unit(-36,50,112,76,'14',(),7,angle=-tau/4):
        slab([(-52,8),(-18,8),(-18,37),(-52,37)],caps,4,2)
        pts = [(-35+13*cos(a),14+13*sin(a)) for a in [i*tau/2/16 for i in range(17)]]
        slab(pts,card_,4.4,1); disk(-35,14,4.9,4.4,.6,caps,20)
        for a in (.5,.8,tau/4,2.34,2.64):
            stroke(-35+8*cos(a),14+8*sin(a),-35+12*cos(a),14+12*sin(a),4.6,.7,plate)
        stroke(-35,14,-35,25,4.8,1,plate)
        say(-44,32,'SYNC',2.2,4.2); say(-25,32,'IND',2.2,4.2)
        stack(-51,-12,'COMP',2.4,5)
        for x,y in ((-10,16),(-45,-1)):
            push(x,y,4,brass,3.4)
        wing(-30,-14,10,9.4,15,ivory); say(-41,-28,'SET',2); say(-19,-28,'HDG',2); say(-30,-33,'PUSH TO TURN',2)
        wing(0,-12,40,10,15,marks=((-50,'COMP'),(-12,'DG'),(24,'SLAVED')),far=4); say(17,-2,'SYNC',2)
        for k in range(12):
            a = k*tau/12
            say(35+13.6*sin(a),-10+13.6*cos(a),str((k*10) if k < 10 else (k-9)*10),2)
        turned(35,-10,[(17,3),(17,4),(16,4.4)],caps,36); turn_knob(35,-10,7,13); say(35,12,'LAT',2.3)
        dzus(14,22); dzus(46,27)
    with unit(-36,-66,104,62,'1234',(),6,angle=-tau/4):
        for x,up,word in ((-33,'BRT','FUSELAGE'),(-10,'FLASH','STEADY'),(13,'BRT','TAIL'),(36,'BRT','WING')):
            say(x,16,up,2.1); tog(x,4,-1); steady = word == 'STEADY'
            if not steady:
                say(x,-7,'DIM',2.1)
            say(x,-8 if steady else -13,word,2)
            stack(x-9.6,4,'OFF',2,3.8)
        say(0,-24,'EXTERIOR LIGHTS',2.8)
        dzus(-24,24,5); dzus(24,24,5)

    # Outboard: pressure, heaters and generators.
    with unit(52.5,358,59,194,'1234',(),10):
        with local(0,68,0):
            slab(pill(0,0,50,50,10,5),frame_paint,7,5)
            for a in (-1,1):
                for b in (-1,1):
                    small(a*18.6,b*18.6,2.8,7)
            z = instrument(0,0,18,0,7.4,False)
            ticks(0,0,z,18.4,[125+58*i for i in range(6)],4,1)
            ticks(0,0,z,18.4,[125+11.6*i for i in range(26) if i%5],2.4,.5)
            ring_of(0,0,z,11.8,[(125+58*i,i*10) for i in range(1,6)],2.2)
            say(-4,2,'CABIN',2,z); say(3,-4,'ALT',2,z)
            with part('Needle CABIN',0,0,z+.8):
                wide_hand(0,0,0,18,4.2)
            disk(0,0,z+1.9,2.4,.8,caps,14)
        say(-14,38,'ON',2.1); tog(-14,28,-1); say(-14,17,'OFF',2.1); say(9,28,'PITOT\nHEAT',2.5)
        say(-14,8,'ON',2.1); tog(-14,-2,-1,tip='black'); say(-14,-14,'OFF',2.1); say(9,-2,'RAIN\nREMOVAL',2.5)
        # Blank plate in a well.
        box(0,-38,3.8,46,38,1.2,caps,4); box(0,-38,3.3,42,34,.2,shroud); box(0,-38,4.2,40,32,1,plate,3)
        for a in (-1,1):
            small(a*16,-38+a*12,2,4.2)
        for y,word,live in ((-67,'R GEN',None),(-85,'L GEN','BATT')):
            say(-20,y,word,2.2); tog(-2,y,1,live=live,tip=None)
        say(18,-67,'OFF',2); say(18,-76,'EXTERNAL',2); say(18,-85,'ON',2)
        dzus(22,8,5)
    # Lever of the warm air, beside its slot.
    box(77,424,5,8,58,3,caps,2); box(77,424,5.3,4,52,.6,shroud)
    tube([(77,430,0),(76,434,16),(70,440,26)],2.6,casting,10)
    loft([[(68+a,441+b,h) for a,b in pill(0,0,w,w*1.5,3,3)] for h,w in ((23,9),(25,12),(32,12),(34,9))],caps,False)

    with unit(52.5,222.5,59,72,'12',((-20,12),(19,6),(-20,-16)),6):
        say(-10,28,'AUTO',2.1); tog(2,26,1); say(18,28,'MAN',2.1); say(20,19,'HOT',2); say(-12,20,'OFF',2)
        wing(1,-4,30,11,18,skirt=True); say(0,-20,'COLD   HOT',2.1)
        say(0,-29,'TEMP CONT',2.7)
        slab(pill(-22,28,8,13,1,2),red,3.6,1)
    with unit(52.5,54,59,38,'24',((-15,0),(14,0)),4):
        pass
    with unit(12,50,17,112,'',((0,40),(0,-40)),3):
        pass
    with unit(52.5,129.5,59,107,'13',(),7):
        say(-15,47,'ON',2); tog(-15,37,-1,tip='black'); say(-15,25,'WHITE\nFLOOD',2.2)
        wing(11,28,0,11.6,16,live='FLOOD',marks=((-125,''),(125,'')),far=4)
        say(2,12,'INSTR PANEL',2.3)
        say(17,3,'BRT',2); tog(17,-6,1); say(6,-6,'DIM',2); say(16,-17,'MED\nFLOOD',2)
        say(-13,3,'WARN LT\nTEST',2); tog(-17,-9,0); say(-16,-20,'STBY\nCOMP',2)
        wing(6,-33,0,10.4,18,caps,live='NVG',marks=((-125,''),(125,'')),far=4)
        say(-18,-33,'CONSOLE',2); say(0,-49,'COCKPIT LIGHTS',2.4)
        small(24,-46,2.2)

    # Recorder: a black box on end beside the hip.
    with local(44,-78,0):
        loft([[(a,b,h) for a,b in pill(0,0,w,l,6,3)] for h,w,l in ((-4,74,220),(94,74,220),(98,68,214))],caps,False)
        for i in range(5): # Cooling ribs toward the seat.
            box(-38,-76+i*38,82,3,24,70,rubber,.8)
        with local(0,0,95):
            for y,word in ((78,'TAPE UNTHREAD'),(38,'ELAPSED TIME')):
                turned(14,y,[(11,3),(11,5),(9,7),(8,7)],casting,28); push(14,y,6,caps,8)
                with local(-8,y,0,-tau/4):
                    say(0,0,word,2.2)
            slab(pill(4,-46,30,72,1.5,2),card_,3.6,1); slab(pill(4,-46,28.6,70.6,1,2),caps,3.9,1)
            for i,word in enumerate(('RECORDER AUDIO VISUAL','TYPE 3   28 V DC','SERIAL NO 0157','REMOVE POWER FIRST')):
                with local(13-i*6,-46,0,-tau/4):
                    say(0,0,word,2.1,4.1)
            tube(bent([(-24,92,2),(-24,92,26),(-24,-84,26),(-24,-84,2)],14,6),5,casting,14)
            for x in (-28,28):
                for y in (-98,98):
                    small(x,y,3)
        for y,c in ((-20,casting),(30,olive)):
            end = plug((39,y,76),(.9,0,.35),9,c)
            with_ = arc([end,end+Vector((10,-8,2)),(62,y-40,60),(68,y-90,10)],6)
            tube(with_,6,orange if y > 0 else rubber,12)
    # Aft of it: plates, a flexible hose and its clamp.
    with unit(-36,-170,76,130,'1234',((0,0),(0,44),(0,-44)),7):
        pass
    with unit(4,-270,156,56,'1234',((-30,0),(30,0)),6,coat=frame_paint):
        say(0,17,'NO STEP',3,3.3,plate)
    corrugated([(48,-190,40),(40,-240,46),(6,-300,34),(-22,-346,36),(-40,-384,24),(-46,-420,-10)],14,canvas)

for y,word in ((489,'TACAN PANEL'),(395,'COMM PANEL'),(284,'IFF PANEL'),(170,'DCU PANEL'),(50,'COMP PANEL')):
    nameplate(1,y,word)

for s in (-1,1):
    # The end of the consoles, a step of grey boxes with their latches.
    with deck(s):
        slab([(-82,-466),(82,-466),(82,-304),(-82,-304)],shell,2,4)
        for x,y,w,l,h in ((s*24,-400,100,96,40),(-s*48,-352,44,60,22)):
            loft([[(x+a,y+b,d) for a,b in pill(0,0,w-q,l-q,6,3)] for d,q in ((0,0),(h-3,0),(h,5))],frame_paint,False)
            for a in (-1,1):
                for b in (-1,1):
                    slotted(x+a*(w/2-11),y+b*(l/2-11),4.6,h)
        for i in range(8):
            rivet(-74+i*21,-458,2,3); rivet(-74+i*21,-312,2,3)

# --- Panels on the walls -------------------------------------------------------------------------------------------------------
with wall(-1):
    # Slats and flaps: a black box with the striped handle of the emergency on top, the paddle beside it.
    with local(196,0,-4):
        loft([[(a,b,h) for a,b in rounded([(-34,-36),(30,-36),(36,-24),(36,22),(-20,36),(-34,30)],5,3)] for h in (-34,16,18)],caps,False)
        with local(2,-2,15):
            say(-8,20,'EMERG',2.5); say(-6,14,'PULL HANDLE',2)
            say(-17,6,'NORM',2.1); say(-19,-4,'OUT',2.1); say(-14,-15,'OUT\nAND DOWN',2.1)
            say(20,5,'SLATS',2.5); say(20,-10,'FLAPS',2.5)
            pts = [(0+9*cos(a)*.6,-3+13*sin(a)) for a in [2.1+i*2.1/9 for i in range(10)]]
            for (p,q),(u,v) in zip(pts,pts[1:]):
                rule(p+6,q,u+6,v,.8)
            small(28,-26); small(-28,-28); small(26,16)
            edge_wear([(-30,-32),(26,-32),(32,-20),(32,18)],3,8)
        # Hooked handle, striped in front and on top.
        loft([[(a,q,h) for a,h in pill(-8,4,w,d,4,3)][::-1] for q,w,d in ((26,44,22),(46,44,22),(50,58,30),(72,54,30),(76,46,24))],safety,False)
        with local(-8,36,15.2):
            hazard(0,0,42,20,-.7,11)
        with local(-8,61,19):
            hazard(0,0,50,18,-.7,12)
        with local(-8,76,4), local(0,0,0,-tau/4,'X'):
            hazard(0,0,40,19,-.7,12)
        tube(arc([(28,24,10),(48,30,6),(70,18,-4),(84,30,-18),(92,34,-36)],6),1.6,sleeve,7); tube(arc([(28,20,10),(52,24,6),(74,12,-4),(90,20,-18),(98,22,-36)],6),1.6,sleeve,7)
    # Camera: a grey plate with a black button.
    with local(88,6,-4):
        slab(pill(0,0,50,66,5,3),frame_paint,4,14)
        slab(pill(0,-1,42,58,2,2),casting,4.6,1)
        say(0,21,'KB-18A\nCAMERA',2.4,4.8)
        turned(0,2,[(12,4.6),(12,7),(9,9),(7,9.4),(6.4,8)],caps,32); push(0,2,4.6,caps,8,5)
        say(0,-19,'EXTRA\nPICTURE\nSWITCH',2.4,4.8)
        for x in (-18,18):
            small(x,27,2.2,4.6)
    # Inverter: the switch that wakes the displays.
    with local(24,2,-2):
        slab(outline_of(38,58,''),caps,4,12); edge_wear(ccw(outline_of(38,58,'')),4,8)
        say(0,22,'INVERTER',2.4,4.3); say(0,14,'ON',2.3,4.3)
        tog(0,1,0,live='POWER',z=4)
        say(0,-13,'OFF',2.3,4.3); say(0,-21,'28 V DC',2,4.3)
        small(-13,-24,2.2,4); small(13,24,2.2,4)
    # Fuses beside the hip, and an empty mount.
    with local(-100,4,-4):
        slab(outline_of(84,60,'13'),caps,4,14); edge_wear(ccw(outline_of(84,60,'13')),4,8)
        say(0,23,'CIRCUIT BREAKERS',2.4,4.3)
        for i in range(8):
            x, y = -30+i%4*20, 8-i//4*24
            turned(x,y,[(5,4),(5,6),(4,7)],bright,16); push(x,y,3.2,caps,7,4); say(x,y-9.6,str((5,10,5,15,5,5,20,10)[i]),2,4.3)
    with local(-206,0,-6):
        slab(pill(0,0,90,72,6,3),frame_paint,4,14)
        for x in (-34,34):
            for y in (-26,26):
                slotted(x,y,5,4)
        slab(pill(0,2,52,34,2,2),card_,4.8,1); slab(pill(0,2,50.4,32.4,1.4,2),caps,5.1,1)
        for i,word in enumerate(('WARNING','CANOPY SEAL MUST BE','DOWN BEFORE OPENING')):
            say(0,11-i*8,word,2.1 if i else 2.8,5.3)

with part('Handle FLAPS',-374,186,-566):
    # Its shaft comes out of the box; the paddle looks at the pilot.
    rod((-14,0,0),(8,0,0),6,casting,18)
    tube(arc([(6,0,0),(8,-2,14),(12,-6,30),(14,-8,40)],5),3.6,steel,12)
    with local(15,-8,48), local(0,0,0,.35,'Y'):
        rows = finer([(-14,9,5),(-10,14,6),(4,17,6),(14,16,5.6),(18,10,3)],3)
        loft([[(b*.9*sin(t),a*cos(t),h) for t in [-i*tau/24 for i in range(24)]] for h,a,b in rows],caps)

with wall(1):
    # Flood lights and tones.
    with local(-336,6,-2):
        slab(outline_of(118,54,''),caps,4,30); edge_wear(ccw(outline_of(118,54,'')),4,10)
        for x,y in ((-26,20),(48,18),(-6,-20),(30,-20)):
            small(x,y,2.6,4)
        say(-42,8,'VOL',2.1,4.3); turn_knob(-42,-5,7,14,ivory,10,4); say(-40,-21,'STALL WARN',2.1,4.3)
        say(-16,18,'BRT',2.1,4.3); turn_knob(-16,6,5,12,caps,8,4); say(-16,-9,'STANDBY\nAI',2.3,4.3)
        say(13,17,'BRT',2.1,4.3); tog(13,4,-1,z=4); say(26,4,'OFF',2.1,4.3); say(13,-9,'DIM',2.1,4.3); say(13,-18,'INST FLOOD',2.4,4.3)
        say(44,8,'VOL',2.1,4.3); turn_knob(44,-5,7,14,caps,9,4); say(46,-21,'MISSILE',2.1,4.3)
    # Formation lights.
    with local(-196,4,-2):
        slab(outline_of(98,58,''),caps,4,30); edge_wear(ccw(outline_of(98,58,'')),4,10)
        for x,y in ((-24,22),(24,22),(-24,-23),(26,-22)):
            small(x,y,2.6,4)
        turn_knob(-37,10,8,15,ivory,9,4); tog(-37,-12,1,z=4,k=.8); say(-37,-22,'MOM',2,4.3)
        wing(0,2,-30,10,16,ivory,marks=((-120,''),(-30,'DIM'),(40,'MED'),(120,'')),z=4); say(-20,-10,'JOIN',2,4.3); say(19,-10,'BRT',2,4.3); say(0,-17,'FORMATION',2.4,4.3)
        turn_knob(36,3,7,15,caps,14,4); say(37,-13,'INDEXER\nLIGHTS',2.1,4.3)
    # Seven breakers of the flight controls.
    with local(-86,14,-2):
        slab(outline_of(116,58,'2'),caps,4,30); edge_wear(ccw(outline_of(116,58,'2')),4,10)
        for i,word in enumerate(('FEEL\nTRIM','AIL','SPEED\nBRAKE','LG','FLAPS','TRIM\nCONT','RUD\nTRIM')):
            x, y = (-39+i*26,7) if i < 4 else (-26+(i-4)*26,-10)
            turned(x,y,[(6,4),(6,6),(4.8,7.4),(4.2,7)],bright,20); push(x,y,3.6,caps,9,4); say(x,y,'5',2.4,13.1)
            say(x,y+(14 if i < 4 else -11),word,2.1,4.3)
        small(-52,-24,2.4,4); small(52,24,2.4,4)
    with local(60,0,-6):
        slab(pill(0,0,90,70,6,3),frame_paint,4,14)
        for x in (-34,34):
            for y in (-25,25):
                slotted(x,y,5,4)
        say(0,0,'UTILITY LIGHT\nSTOWAGE',2.4,4.3,plate)
    # Lamp on its coiled lead.
    with local(150,10,4), local(0,0,0,.3):
        rod((-24,0,6),(20,0,6),11,caps,24); rod((20,0,6),(30,0,6),13,casting,24); rod((30,0,6),(31,0,6),11,lens,24)
        for i in range(6):
            tube([(-20+i*6,0,6),(-17+i*6,0,6)],11.6,rubber,20)
        box(-4,0,-5,20,34,8,bright,2)
    pts = [(120+t*3.1,-6-t*1.1+7*cos(t*1.6),2+7*sin(t*1.6)) for t in [i*.45 for i in range(70)]]
    tube(pts,1.9,rubber,6)

# --- Throttles ------------------------------------------------------------------------------------------------------------
def throttle_right():
    """Upright body, a drum along the arm with a ringed button on its end, and a row of thumb switches."""
    rows = finer([(150,9,12),(158,13,17),(166,15.4,20),(184,16.4,21),(200,16.6,21),(212,15,18),(217,11,13)],3)
    loft([oval(1,0,z,a,b,32,.5) for z,a,b in rows],caps)
    with local(1,2,222), local(0,0,0,tau/4+.34,'X'):
        # Drum: its axis runs back and up to the pilot's hand.
        body = finer([(-34,8),(-32,14),(-27,16.6),(0,17),(14,17),(20,18.2),(26,18.2),(28,17)],3)
        loft([oval(0,0,h,r,r,44) for h,r in body],caps)
        for h in (11,17.4):
            turned(0,0,[(17.3,h-.8),(17.7,h),(17.3,h+.8)],bright,40)
        turned(0,0,[(17,28),(16,29.4),(14.6,29.6),(14.4,28)],caps,40)
        for i in range(6):
            r = 13.8-i*2.2
            turned(0,0,[(r,28+i*1.1),(r-.4,29.4+i*1.1),(r-1.8,29.5+i*1.1),(r-2.2,28.8+i*1.1)],rubber,36)
        disk(0,0,35,2.4,2,caps,16)
    # Face toward the pilot.
    with local(1,-20.4,184), local(0,0,0,tau/4-.16,'X'):
        slab(pill(0,12,28,13,2,3),caps,2,3)
        for x in (-10.6,10.6):
            small(x,12,2.2,2)
        say(0,12,'CAGE',2.4,2.3)
        loft([[(x,-5+7*cos(t),1+7*sin(t)) for t in [i*tau/22 for i in range(22)]] for x in (-11,11)],rubber)
        for i in range(22):
            t = i*tau/22
            tube([(-11,-5+7.2*cos(t),1+7.2*sin(t)),(11,-5+7.2*cos(t),1+7.2*sin(t))],.6,caps,5)
        box(0,-17,1,26,5,2,caps,1)
    for z,r in ((204,4.6),(188,4)): # Brake slide and microphone, toward the seat.
        rod((15,-4,z),(24,-6,z+1),r+1.8,caps,20); rod((24,-6,z+1),(28,-7,z+1.6),r,rubber,20,r*.8)
    with local(17,4,172), local(0,0,0,tau/4,'Y'):
        slab(pill(0,0,18,22,3,3),caps,3,4)
        for i in range(4):
            box(0,-6+i*4,5.4,12,1.8,3,rubber)


def throttle_left():
    """Taller block with a drum across it, its crown hollowed for the fingers."""
    rows = finer([(150,9,12),(160,13,17),(172,15,21),(200,15.4,21),(222,15,20),(232,12,15)],3)
    loft([oval(-1,0,z,a,b,32,.5) for z,a,b in rows],caps)
    n = 40
    rows = []
    for k in range(17):
        x = -17+k*34/16
        end = (1-max(0,abs(x)/17-.72)/.28*.34)
        ring = []
        for i in range(n):
            t = i*tau/n
            dent = 1.6*max(0,cos(x*.74+.4)) if sin(t) > -.2 else 0
            ring.append((x-1,2+(20*end-dent)*cos(t)*1.04,234+(20*end-dent)*sin(t)))
        rows.append(ring)
    loft(rows,caps)
    for x in (-8.5,0,8.5): # Worn ridges between the fingers.
        pts = [(x-1,2+19.6*cos(t),234+18.8*sin(t)) for t in [.5+i*2.1/10 for i in range(11)]]
        tube(pts,.45,bright,5)
    for z,y in ((206,-8),(178,-12)):
        rod((-15,y,z),(-21,y,z),5.4,nickel,20); rod((-21,y,z),(-27,y,z),4,red,18)
    with local(-1,-20.6,196), local(0,0,0,tau/4,'X'):
        slab(pill(0,0,22,30,3,3),caps,1.4,3)
        for y in (-10,10):
            small(0,y,2.4,1.4)


for name,x in (('L',-345.5),('R',-315.5)):
    with part('Throttle '+name,x,330,-800):
        bar([(0,0,120,2.6,16),(0,0,150,2.8,16),(0,0,166,3,15)],casting)
        loft([[(a,b,z) for a,b in pill(0,0,w,l,2,3)] for z,w,l in ((112,5.4,26),(150,5.8,28),(166,8,24))],casting,False)
        for s in (-1,1):
            tube([(s*3,-12.6,116),(s*3.2,-13,152)],.5,bright,5)
        throttle_left() if name == 'L' else throttle_right()


# --- Stick ---------------------------------------------------------------------------------------------------------------
def stick_base():
    """Grey housing on the floor between the feet, with the gathered boot on it."""
    y = 430
    loft([[(a,y+b,z) for a,b in pill(0,0,w,l,14,4)] for z,w,l in ((FLOOR-20,176,190),(-900,164,176),(-868,150,160),(-862,142,152))],shell,False)
    with local(0,y,-862):
        for i in range(12):
            a = i*tau/12
            hexed(59*cos(a),64*sin(a),3.2)
        loft([[(a,b,h) for a,b in oval_ring(60,65,40)] for h in (0,3)],frame_paint)
        n = 48
        d = Random(7)
        phase = [d.random()*tau for _ in range(6)]
        rows = []
        for k,r,z in finer([(0,54,2),(.10,53,10),(.30,45,24),(.52,34,40),(.72,27,54),(.88,22,66),(1,21,76)],4):
            k = max(0,min(1,k))
            ring = []
            for i in range(n):
                t = i*tau/n
                fold = sum(sin(t*(3+q*2)+phase[q]+k*(1.5+q))*(4.4-q*.6) for q in range(6))*.40*max(0,sin(k*tau/2))**.7
                ring.append(((r+fold)*cos(t),(r*1.05+fold)*sin(t),z))
            rows.append(ring)
        loft(rows,rubber)
        turned(0,0,[(22,72),(24.4,73),(24.4,78),(22,79)],bright,36)
    # Its lead, in a cloth sleeve.
    bundle([(60,y+20,-862),(52,y+6,-820),(36,y+4,-770),(24,y+10,-740)],7,2.4,[rubber,rubber,sleeve],4)


def oval_ring(a, b, n):
    return [(a*cos(i*tau/n),b*sin(i*tau/n)) for i in range(n)]


def stick():
    """Moulded black grip: hat, red buttons, trigger and the paddle at its foot."""
    with part('Stick',0,430,-800):
        loft([oval(0,0,z,r,r,28) for z,r in ((0,17),(60,16),(70,14.4),(196,14),(238,14))],bright)
        for z in (92,196):
            turned(0,0,[(14.2,z),(16.4,z+1),(16.4,z+8),(14.2,z+9)],casting,28)
        tube(arc([(17,6,20),(17,8,90),(17,7,170),(15,8,236)],6),3.4,rubber,10)
        for z in (52,118,176):
            turned(0,1.4,[(18.4,z),(20.6,z+.6),(20.6,z+4),(18.4,z+4.6)],twine,24)
        # Collar with its two knurled rings.
        loft([oval(0,0,z,r,r,40) for z,r in ((228,15),(232,20),(262,20.4),(264,18))],casting)
        for z in (238,252):
            for i in range(40):
                t = i*tau/40
                tube([(20.3*cos(t),20.3*sin(t),z-4),(20.3*cos(t),20.3*sin(t),z+4)],.7,caps,5)
        turned(0,0,[(18,264),(21.4,265),(21.4,268),(18,269)],bright,40)

        # Foot, waist and head of the grip: height, middle, half width, half depth.
        rows = [(268,0,0,19,21),(274,0,0,21.6,25),(286,0,0,22.4,27.4),(300,0,-1,21,27),(318,0,-3,18.4,24.6),(342,0,-4,17.2,23),(366,0,-1,17.4,22.4),(388,0,4,18.6,23.4),(404,0,8,20.8,26),(420,0,11,22.6,28.4),(434,0,12,22,27),(444,0,12,18,21.6),(450,0,12,11,13)]
        body = finer(rows,4)
        N = 40
        loft([oval(x,y,z,a,b,N,.80) for z,x,y,a,b in body],grip)

        def at(z):
            for p,q in zip(body,body[1:]):
                if z <= q[0]:
                    k = (z-p[0])/(q[0]-p[0])
                    return [u+(v-u)*k for u,v in zip(p,q)]
            return body[-1]

        def skin(t, z, off=0):
            """Point of the grip at an angle from its right side, forward being a quarter turn."""
            _,x,y,a,b = at(z)
            c = lambda v: abs(v)**.80*(-1 if v < 0 else 1)
            return Vector((x+(a+off)*c(cos(t)),y+(b+off)*c(sin(t)),z))

        # Chequered patches under the palm and the fingers.
        for t0,t1,z0,z1 in ((-.62,.50,306,392),(tau/2-.50,tau/2+.62,306,372),(tau/4-.42,tau/4+.42,312,378)):
            m, k = 7, int((z1-z0)/6)
            for i in range(m):
                for j in range(k):
                    a, b = t0+(t1-t0)*i/m, t0+(t1-t0)*(i+1)/m
                    lo, hi = z0+(z1-z0)*j/k, z0+(z1-z0)*(j+1)/k
                    first = len(vertices)
                    vertices.extend(frame_() @ p for p in (skin(a,lo,.25),skin(b,lo,.25),skin(b,hi,.25),skin(a,hi,.25),skin((a+b)/2,(lo+hi)/2,1.4)))
                    for p in range(4):
                        face((first+p,first+(p+1)%4,first+4),caps)
        # Hat on the crown: rings around a green spot, tipped back to the pilot.
        with local(6,2,436), local(0,0,0,.62,'X'):
            loft([oval(0,0,h,r,r,36) for h,r in ((-10,17),(4,17),(9,15.6),(11,14.6))],grip)
            for i in range(5):
                r = 13.6-i*2.1
                turned(0,0,[(r,10+i*1.5),(r-.3,12+i*1.5),(r-1.7,12.4+i*1.5),(r-2.1,11.5+i*1.5)],rubber,32)
            loft([oval(0,0,h,r,r,18) for h,r in ((15,3.4),(19.4,3.4),(20.4,2.4))],green)
        # The button that lets the bombs go, on the left of the head.
        def pressed(a, d, r):
            a, d = Vector(a), Vector(d).normalized()
            rod(a-d*6,a+d*2,r*1.75,grip,28,r*1.6)
            rod(a+d*2,a+d*3.6,r*1.42,nickel,26,r*1.28)
            rod(a+d*3.6,a+d*3.8,r*1.12,shroud,26)
            rod(a+d*2,a+d*8.6,r,red,24); rod(a+d*8.6,a+d*9.6,r,red,24,r*.78)
        pressed((-15,-9,432),(-.72,-.52,.46),6)
        # Nose wheel, on the cheek under the thumb.
        p = skin(tau/2+.62,356,0)
        with local(p.x,p.y,356,tau/2+.62-tau/4), local(0,0,0,tau/4,'X'):
            pts = rounded([(-9,-22),(9,-22),(13,0),(8,16),(-8,16),(-13,0)],5,4)
            loft([[(u*k,v*k,h) for u,v in pts] for h,k in ((-6,1.06),(2,1),(4,.84))],grip,False)
        pressed(p+Vector((-3,-2,0)),(-.80,-.58,.10),5.6)
        # Trigger ahead, and the paddle with the button that frees the autopilot.
        tr = finer([(418,40,3,3),(412,44,5,5),(400,45,5.6,5),(388,42,5,4.6),(378,36,3,3)],3)
        loft([[(a*cos(t),y+b*sin(t),z) for t in [i*tau/16 for i in range(16)]] for z,y,a,b in tr[::-1]],red)
        rod((0,24,300),(0,33,300),6,nickel,20); rod((0,33,300),(0,39,300),4.4,red,18)
        pad = finer([(318,41,8,2),(312,43,11,2.4),(296,44,11,2.4),(278,47,10,2.4),(262,56,9,2.4),(250,66,8,2)],3)
        loft([[(a*cos(t),y+b*sin(t),z) for t in [i*tau/20 for i in range(20)]] for z,y,a,b in pad[::-1]],frame_paint)
        # Scratched number of the grip.
        with local(0,-26.6,284), local(0,0,0,tau/4,'X'):
            say(0,0,'52718-08',2.6,.6,frame_paint)


def drop_unseen(reach=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing."""
    import lettering
    eyes = [Vector((x,y,z)) for x in (-reach[0],0,reach[0]) for y in (-reach[1],0,reach[1]) for z in (-reach[2],reach[2])]
    whole = set()
    for _,_,first,end in moving:
        whole.update(range(first,end))
    solid = [i for i,look in enumerate(surfaces) if i not in whole and look[0] not in (clear,ink)]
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
        for spot in spots:
            for e in facing:
                way = spot-e
                if tree.ray_cast(e,way.normalized(),way.length-.12)[0] is None:
                    return True
        return False

    place, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if i in whole or shown(ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    moving[:] = [(title,pivot,place[first],place[end-1]+1) for title,pivot,first,end in moving]
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


stick_base()
stick()
drop_unseen()
build('Kurnass side consoles', str(Path(__file__).with_suffix('.glb')), 'Kurnass', lit=True)

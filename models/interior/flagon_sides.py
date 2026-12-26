"""Su-15TM sides: turquoise walls and consoles, the radio presets, the quadrant with its two throttles, the rack
of guarded switches, the instruments and oxygen gear under the brass rails, and the centre stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from bisect import bisect_left
from contextlib import contextmanager
from math import cos, sin, tau, hypot, radians, atan2
from pathlib import Path
from random import Random
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import lettering
import tray_kit
import viper_finish
from tray_craft import *

tray_kit.PRINTED = True
viper_finish.COATINGS.clear() # The game paints wear of its own: a grey sheet would only weigh.

for coat,rgb in [(shell,'52757e'),(plate,'36383b'),(rail,'3a3d40'),(rim,'6c7274'),(ivory,'8b8f92'),(rubber,'222426'),(red,'a8241c'),(nickel,'b4b7b8'),(safety,'d9a01e'),(ink,'e4e4da')]:
    recolor(coat,rgb)
steel = paint('Brushed steel', '84888a', .5, .4)
bright = paint('Machined edges', 'a5a9ab', .5, .36)
lip_ = paint('Brushed steel', '8f877d', .5, .42) # Rubbed edges of the rails.
brass = paint('Brass', '9a7f4e', .45, .45)
shroud = paint('Shroud', '121314', .02, .95, .02)
engraving = paint('Engraving', 'd2d3cb', .0, .6)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
dial_ = paint('Instrument dial', '17181a', .0, .7)
wall_ = paint('Inner wall', '557a83', .1, .6)
grey = paint('Side panels', '6f8480', .1, .66) # Upper walls and the backing of the panels.
sky = paint('Unit frame', '66888f', .12, .6) # Lighter blue plates between the black ones.
sage = paint('Worn enamel', '6d9284', .12, .58) # Plate and cup under the left rail.
black = paint('Powder coat', '323437', .1, .5)
slate = paint('Powder coat', '3a3c3e', .1, .6) # The dusty plate of the right console.
caps = paint('Legend caps', '1f2123', .0, .5)
soft = paint('Bakelite', '2e3032', .04, .5)
iron = paint('Parkerized', '4a4c4e', .24, .42)
cast = paint('Seat castings', '7f7a68', .3, .48) # Olive metal of the throttle.
green_ = paint('Seat castings', '3f7f3a', .12, .5)
bronze = paint('Seat castings', '8b7d66', .4, .45)
cream = paint('Ivory grips', 'd9cfa0', .0, .5)
teal = paint('Arc green', '2f8f7c', .0, .4)
yellow = paint('Yellow tags', 'd9a01e', .0, .5)
tape = paint('Yellow tags', 'c9930f', .0, .7) # Wound round the throttle.
orange = paint('Orange band', 'dc5526', .0, .36)
salmon = paint('Orange band', 'd98a6c', .0, .6)
rust = paint('Vermilion wheels', '6e2c1f', .05, .42) # Dark red mouldings.
white = paint('White keys', 'dad8cc', .0, .5)
sheet_ = paint('White keys', 'e4dcc0', .0, .7) # Paper and labels.
lens = paint('Scale red', 'b32a22', .0, .3)
azure = paint('Scale blue', '2a78a8', .0, .4)
pale = paint('Glass edge', 'aeb8b2', .0, .25)
stain = paint('Brass', '4e4433', .3, .7) # Tarnish and old dirt on the rails.
tar = paint('Yellow tags', '7a5a16', .0, .8) # Grease ground into the tape.
valve_ = paint('Valve', '3d6878', .1, .5)
faded = paint('Cockpit enamel', '6f8d93', .1, .7) # Blue rubbed thin, and blue under old dirt.
grimy = paint('Cockpit enamel', '435f66', .1, .75)
inside = paint('Primer', '9aa39a', .06, .7) # Unpainted insides of open boxes.
olive = paint('Primer', '7f7d45', .04, .75) # What shows where the blue has chipped.
dusty = paint('Primer', '93a19b', .04, .75)
canvas = paint('Boot cloth', '6a5a48', .0, .95)
hose = paint('Canvas seal', '665f49', .0, .9)
twine = paint('Trim', '8a7d5e', .0, .9)
loom = paint('Braided sleeve', '34373a', .0, .9)
hide = paint('Leather', '463a33', .0, .6) # Knobs of the grip, brown from hands,
pitted = paint('Leather', '312a27', .0, .8) # and the dirt between them.


def bulb(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.05,.25,.3)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


INNER = {-1:290, 1:280} # Edge of the consoles toward the legs.
BACK, NOSE, FLOOR = -520, 640, -902
DECK, RAMP = -640, (339,-624,562,-564) # Height of the consoles, and the slope at their front end: y, z, y, z.
RISE = atan2(RAMP[3]-RAMP[1],RAMP[2]-RAMP[0])
LEAN = atan2(80,282) # The walls lean out from the sill to the consoles.
BANK = ((412,-640),(440.7,-560)) # Steep strip between the right console and its wall, across.
TILT = atan2(BANK[1][1]-BANK[0][1],BANK[1][0]-BANK[0][0])
STEP = 205 # Aft of it the right console is narrower.
dice = Random(15)


def wide(z, y=0):
    """Where the wall stands at a height. Ahead of y = 300 it widens to make room for the instrument panel."""
    k = max(0,min(1,(y-300)/100))
    k = k*k*(3-2*k)
    return min(456,372-(z+318)*80/282)*(1-k)+min(500,440-(z+300)*.2)*k


def down(z):
    """Place of a height along the wall."""
    return (z+318)/cos(LEAN)


# --- Frames ------------------------------------------------------------------------------------------------------
# On both sides the first axis runs to the pilot's right hand when they turn to that side: forward on the left,
# aft on the right. So a place y is at -s*y.
@contextmanager
def deck(s, z=DECK):
    """Flat top; the second axis is the distance from the middle of the cockpit."""
    with local(0,0,z,-s*tau/4):
        yield


@contextmanager
def ramp(s):
    """Slope at the front: the first axis starts at its lower end."""
    with local(0,RAMP[0],RAMP[1]), local(0,0,0,RISE,'X'), local(0,0,0,-s*tau/4):
        yield


@contextmanager
def wall(s, w=0):
    """The leaning wall, zero at the sill; see down()."""
    with local(s*372,0,-318,-s*tau/4), local(0,0,0,tau/4+LEAN,'X'), local(0,0,w):
        yield


@contextmanager
def ahead(s, y, z, w=0, turn=0):
    """The wider wall beside the instrument panel, from the given place on it."""
    with local(s*wide(z,NOSE),y,z,-s*tau/4), local(0,0,0,tau/4+atan2(.2,1),'X'), local(0,0,w,turn):
        yield


@contextmanager
def bank():
    with local(BANK[0][0],0,BANK[0][1],-tau/4), local(0,0,0,TILT,'X'):
        yield


@contextmanager
def inboard(s, x=None):
    """Upright side of a console, seen from the seat; its second axis is the height."""
    with local(s*(INNER[s] if x is None else x),0,0,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


@contextmanager
def aimed(place, normal, up=(0,0,1)):
    """Frame whose third axis is the given normal, its second one as near as it can be to `up`."""
    base = tray_kit.frame
    n = Vector(normal).normalized()
    x = Vector(up).cross(n).normalized()
    turn = Matrix((x,n.cross(x),n)).transposed().to_4x4()
    turn.translation = Vector(place)
    tray_kit.frame = base @ turn
    yield
    tray_kit.frame = base


# --- Shapes ------------------------------------------------------------------------------------------------------
def quad(points, coat, toward):
    """Flat face that looks the given way."""
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


def ccw(points):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    return points if area > 0 else points[::-1]


def pill(x, y, w, h, r=None, steps=4):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def rows_(rows, coat, smooth=False):
    """Sheet through closed outlines that face up when they go from the outer one inward."""
    first, n = len(vertices), len(rows[0])
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            face((p+i,p+j,p+n+j,p+n+i),coat,smooth)


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep_, coat, lining=None, low=6):
    """Frame around an opening, its edges broken."""
    lay = lambda o, d: [(*p,d) for p in o]
    n = 4 if min(w,h) > 40 else 2
    o, i = pill(x,y,w,h,r,n), pill(x1,y1,w1,h1,r1,n)
    rows_([lay(o,z-low),lay(o,z-1),lay(pill(x,y,w-2,h-2,max(r-1,.4),n),z),lay(pill(x1,y1,w1+1.4,h1+1.4,r1+.7,n),z),lay(i,z-.7)],coat)
    rows_([lay(i,z-.7),lay(i,z-deep_)],coat if lining is None else lining)


def solid(rows, coat, smooth=False):
    """Body through closed outlines that may be given in either sense, for parts drawn on both sides."""
    rows = [[Vector(p) for p in row] for row in rows]
    a, b = (sum(row,Vector())/len(row) for row in (rows[0],rows[-1]))
    row = max(rows,key=lambda r: sum((p-sum(r,Vector())/len(r)).length for p in r))
    n = sum(((p-row[0]).cross(q-row[0]) for p,q in zip(row[1:],row[2:])),Vector())
    loft(rows if n.dot(b-a) > 0 else [r[::-1] for r in rows],coat,smooth)


def prism(points, x0, x1, coat, bevel=1.2):
    """Side outline (forward, up) drawn out along the first axis, its two edges broken."""
    points = ccw(points)
    inset = []
    for (a,b),(c,d),(e,f) in zip(points[-1:]+points[:-1],points,points[1:]+points[:1]):
        p, q = Vector((c-a,d-b)).normalized(), Vector((e-c,f-d)).normalized()
        n = Vector((-p.y-q.y,p.x+q.x))
        inset.append(Vector((c,d))+n.normalized()*bevel/max(.5,n.length/2))
    solid([[(x,p[0],p[1]) for p in row] for x,row in ((x0,inset),(x0+bevel,points),(x1-bevel,points),(x1,inset))],coat)


def block(x0, x1, y0, y1, z0, z1, coat, r=2, bevel=1.2):
    """Box with round upright corners and a broken top edge."""
    lay = lambda e, z: [(*p,z) for p in pill((x0+x1)/2,(y0+y1)/2,abs(x1-x0)-e*2,abs(y1-y0)-e*2,max(.3,r-e),2)]
    loft([lay(0,z0),lay(0,z1-bevel),lay(bevel,z1)],coat,False)


def rivet(x, y, z=0, r=2.6, coat=None, h=1, n=6):
    """Low head on a sheet."""
    coat = shell if coat is None else coat
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def flake(p, n, u, a, b, coat):
    """Small irregular spot where the paint came off; `u` is the way the scuff runs."""
    n = Vector(n).normalized()
    p = Vector(p)+n*dice.random()*.16
    u = Vector(u); u = (u-n*u.dot(n)).normalized()
    v = n.cross(u)
    ring = []
    for i in range(5):
        t, k = i*tau/5+dice.uniform(-.35,.35), dice.uniform(.5,1.2)
        ring.append(p+u*a*k*cos(t)+v*b*k*sin(t))
    plank(ring,coat)


def worn(x0, x1, y0, y1, n, spots=(), coats=None, z=.2, big=1, allowed=None):
    """Chips in clusters, the way hands, boots and tools leave them. `spots` are (x, y, spread, spread, share);
    the rest falls into a few places of its own."""
    coats = coats or (olive,dusty,faded,faded,grimy,grimy)
    own = [(dice.uniform(x0,x1),dice.uniform(y0,y1),dice.uniform(5,26),dice.uniform(3,13),1) for _ in range(max(3,n//22))]
    pool = [s_ for s_ in [*own,*spots] for _ in range(max(1,round(s_[4])))]
    for _ in range(n):
        x_, y_, a, b, _ = dice.choice(pool)
        x, y = dice.gauss(x_,a), dice.gauss(y_,b)
        if not (x0 < x < x1 and y0 < y < y1) or allowed and not allowed(x,y):
            continue
        k = dice.random()**3
        flake((x,y,z+dice.random()*.12),(0,0,1),(1,dice.gauss(0,.25),0),(.5+4*k)*big,(.3+1.3*k)*big,dice.choice(coats))


def patch(x, y, z, a, b, coat, n=16):
    """Larger bare place with a ragged edge."""
    seeds = [dice.uniform(.45,1.15) for _ in range(n)]
    plank([(x+a*k*cos(i*tau/n),y+b*k*sin(i*tau/n),z) for i,k in enumerate(seeds)],coat)


def chips(points, z, n, coats=None, broad=.8):
    """Bare metal or primer along the corners of a panel, in short uneven pieces."""
    coats = coats or (steel,rim,rim,ivory)
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1][:2], points[i][:2]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 4:
            continue
        k, d = dice.random()*.96, dice.uniform(.6,2.9)**2*(1.8 if dice.random() < .15 else .8)/long
        nx, ny = -(b[1]-a[1])/long*1.05, (b[0]-a[0])/long*1.05
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.3+dice.random()*.2,dice.uniform(.18,broad*.8),dice.choice(coats))


def scratches(x0, x1, y0, y1, n, z=0, coats=None, long_=3.6):
    """Hairlines of buckles and sleeves."""
    for _ in range(n):
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.gauss(0,.5)+dice.choice((0,0,1.2)), dice.uniform(1,long_)**2
        stroke(x,y,min(x1-2,x+long*cos(a)),min(y1-2,y+long*sin(a)),z+.13+dice.random()*.08,dice.uniform(.1,.24),dice.choice(coats or (rim,steel,ivory)))


def bundle(points, wires=7, r=2.2, coats=None, ties=3, steps=4, tie=None):
    """Wires that twist about each other, held by lacing."""
    run = arc(points,steps)
    path, u = [], None
    for i,p in enumerate(run):
        d = (run[min(i+1,len(run)-1)]-run[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        a, v = .6*tau*i/(len(run)-1), d.cross(u)
        path.append((p,u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)))
    coats = coats or [rubber]
    for i in range(wires-1): # The middle one does not show.
        a, b = r*2*cos(i*tau/(wires-1)), r*2*sin(i*tau/(wires-1))
        tube([p+u*a+v*b for p,u,v in path],r,coats[i%len(coats)],6)
    for k in range(ties):
        i = int((k+.5)*(len(path)-1)/ties)
        p, q = path[i][0], path[i+1][0]
        tube([p,p+(q-p).normalized()*r*2.4],r*3.25,twine if tie is None else tie,10)


def corrugated(points, r, coat, pitch=5, n=16, dent=.84):
    """Hose with rings."""
    run = arc(points,14)
    even, rest = [run[0]], 0
    for a,b in zip(run,run[1:]):
        long = (b-a).length
        at = pitch/2-rest
        while at <= long:
            even.append(a.lerp(b,at/long)); at += pitch/2
        rest = (rest+long)%(pitch/2)
    rows, u = [], None
    for i,p in enumerate(even):
        d = (even[min(i+1,len(even)-1)]-even[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v, q = d.cross(u), r*(1 if i%2 else dent)
        rows.append([p+(u*cos(k*tau/n)+v*sin(k*tau/n))*q for k in range(n)])
    loft(rows,coat)


# --- Moulded bodies: the zero of a field of distances --------------------------------------------------------------
def brick(p, c, half, r):
    """Box with round edges."""
    q = np.abs(p-np.array(c,float))-(np.array(half,float)-r)
    return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r


def bone(p, a, b, ra, rb):
    """Round rod from a to b with its own radius at each end."""
    a, b = np.array(a,float), np.array(b,float)
    t = np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1)
    return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)


def melt(a, b, k):
    """Union whose corner is filled over about `k` millimetres."""
    h = np.clip(.5+.5*(b-a)/k,0,1)
    return b+(a-b)*h-k*h*(1-h)


def carve(a, b, k):
    """What both have in common, its edge as soft as `k`."""
    return -melt(-a,-b,k)


def slope_of(field, p, e=.2):
    g = np.stack([field(p+d)-field(p-d) for d in np.eye(3)*e],1)
    return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)


def sculpt(field, low, high, step, coat):
    """Surface nets: one corner in each cell the surface crosses, moved onto the surface."""
    axes = [np.arange(a,b+step,step) for a,b in zip(low,high)]
    size = [len(a) for a in axes]
    f = field(np.stack(np.meshgrid(*axes,indexing='ij'),-1).reshape(-1,3)).reshape(size)
    corners = np.stack([f[i:size[0]-1+i,j:size[1]-1+j,k:size[2]-1+k] for i in (0,1) for j in (0,1) for k in (0,1)],-1)
    cells = np.argwhere((corners.min(-1) < 0) & (corners.max(-1) >= 0))
    p = np.array(low)+(cells+.5)*step
    for _ in range(5):
        p = p-slope_of(field,p)*np.clip(field(p),-step*.6,step*.6)[:,None]
    first = len(vertices)
    index = -np.ones([s-1 for s in size],int)
    index[tuple(cells.T)] = np.arange(len(cells))+first
    vertices.extend(frame_() @ Vector(q) for q in p)
    for axis in range(3):
        u, v = (axis+1)%3, (axis+2)%3
        for at in np.argwhere((f < 0) != (np.roll(f,-1,axis) < 0)):
            if at[axis] >= size[axis]-1 or not 0 < at[u] < size[u]-1 or not 0 < at[v] < size[v]-1:
                continue
            four = []
            for a,b in ((-1,-1),(0,-1),(0,0),(-1,0)):
                q = at.copy(); q[u] += a; q[v] += b
                four.append(int(index[tuple(q)]))
            face(four if f[tuple(at)] < 0 else four[::-1],coat,True)
    return p


def onto(field, p, seat=.14):
    """Nearest place on the surface of a body made by sculpt(), a little above it."""
    p = np.array(p,float)[None]
    for _ in range(4):
        p = p-slope_of(field,p)*np.clip(field(p)-seat,-2,2)[:,None]
    return Vector(p[0])


def bare(field, x, y, r, front, start, stop, least=.0):
    """Paint worn off a round edge that looks along the third axis: a ragged strip of metal, broken where
    fingers do not reach. Angles in degrees, counterclockwise from the first axis."""
    n = round(abs(stop-start)*r/70)
    seed, width, last = dice.uniform(0,9), 0, None
    for i in range(n+1):
        a = radians(start+(stop-start)*i/n)
        want = 1.05+.9*sin(a*3.1+seed)+.7*sin(a*7.7+seed*2)+dice.uniform(-.7,.7)+least
        width = (width+max(0,want))/2
        row = None
        if width > .25:
            u, inward, side_ = (cos(a),sin(a)), width*dice.uniform(.5,1), width*dice.uniform(.8,1.7)
            row = [onto(field,(x+u[0]*q,y+u[1]*q,h)) for q,h in ((r-.8-inward,front),(r-.5,front-.4),(r,front-1.4),(r,front-1.4-side_))]
        if row and last:
            coat = steel if sin(a*2+seed) < .3 else bright
            for p,q in zip(range(3),range(1,4)):
                quad([last[p],last[q],row[q],row[p]],coat,(u[0]*.6,u[1]*.6,1))
        last = row


# --- Fasteners, plates and words ------------------------------------------------------------------------------------
def slotted(x, y, r=3.4, z=3, coat=None, seat=True):
    """Screw with a worn slot."""
    if seat:
        turned(x,y,[(r*1.34,z+.14),(r*.98,z+.2)],shroud,10)
    loft([oval(x,y,d,q,q,10) for d,q in ((z,r),(z+.8,r),(z+1.4,r*.8))],steel if coat is None else coat)
    with local(x,y,z+1.52,(x*.7+y*1.3)):
        stroke(-r*.66,0,r*.66,0,0,.9,shroud)


def cross(x, y, r=2, z=3, coat=None):
    """Small cross-head screw."""
    loft([oval(x,y,z+d,q,q,8) for d,q in ((0,r),(.6,r),(1,r*.7))],steel if coat is None else coat)
    with local(x,y,z+1.12,x*.9+y):
        stroke(-r*.55,0,r*.55,0,0,r*.28,shroud); stroke(0,-r*.55,0,r*.55,0,r*.28,shroud)


def stud(x, y, r=3.4, z=3):
    """Black screw head, its slot rubbed."""
    loft([oval(x,y,z+d,q,q,10) for d,q in ((0,r),(1.6,r),(2.4,r*.74))],iron)
    with local(x,y,z+2.52,(x*.37+y*.91)):
        stroke(-r*.62,0,r*.62,0,0,.8,shroud)


def bolt(x, y, z=0, r=4.4, coat=None):
    """Hexagon bolt on its washer."""
    loft([oval(x,y,z+d,q,q,12) for d,q in ((0,r*1.42),(.9,r*1.42),(1.1,r*1.3))],iron)
    with local(x,y,0,(x*.7+y*.3)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((1,r),(3.4,r),(4.2,r*.86))],steel if coat is None else coat,False)


def field_(points, z=3, holds=(), coat=None, wear=36, thick=6, kind=stud):
    """Enamelled plate on a dark seam, its corners rubbed bare."""
    points = ccw(points)
    middle = sum((Vector(p) for p in points),Vector((0,0)))/len(points)
    out = [tuple(Vector(p)+(Vector(p)-middle).normalized()*1.7) for p in points]
    within = [tuple(Vector(p)-(Vector(p)-middle).normalized()*3) for p in points]
    rows_([[(*p,z-1.8) for p in out],[(*p,z-1.8) for p in within]],shroud)
    slab(points,plate if coat is None else coat,z,thick)
    chips(points,z,wear)
    for x,y in holds:
        kind(x,y,z=z)


def unit(x0, x1, y0, y1, holds=None, z=3, coat=None, wear=30, r=3, inset=(6.4,6.4), scratch=1, kind=stud):
    """Rectangular plate, a screw in each corner or at the given places."""
    x0, x1 = min(x0,x1), max(x0,x1)
    x, y, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2-inset[0], (y1-y0)/2-inset[1]
    field_(pill(x,y,x1-x0,y1-y0,r,2),z,[(x+i*a,y+j*b) for i in (-1,1) for j in (-1,1)] if holds is None else holds,coat,wear,kind=kind)
    scratches(x0,x1,y0,y1,round((x1-x0)*(y1-y0)/800*scratch),z)


def lined(points, z=3.3, w=.7, closed=True, coat=None):
    """Thin line round a group."""
    for a,b in zip(points,points[1:]+(points[:1] if closed else [])):
        if hypot(b[0]-a[0],b[1]-a[1]) > .05:
            stroke(*a,*b,z,w,engraving if coat is None else coat)


def turn_say(x, y, title, size, angle=tau/4, z=3.3, mat=ink):
    with local(x,y,0,angle):
        say(0,0,title,size,z,mat)


def tag(x, y, title, size=2.2, z=3, turn=0, coat=None, mat=ink, w=None, h=None):
    """Words on a small plate of their own."""
    lines = title.split('\n')
    a, b = (max(map(len,lines))*size*1.12+2.6 if w is None else w)/2, (len(lines)*size*1.7+1.4 if h is None else h)/2
    with local(x,y,0,turn):
        plank([(-a,-b,z+.5),(a,-b,z+.5),(a,b,z+.5),(-a,b,z+.5)],caps if coat is None else coat)
        say(0,0,title,size,z+.85,mat)


def ring_say(x, y, title, r, middle, size, z=3.3, inward=False, mat=ink, step=None):
    """Words round a dial, their middle at an angle clockwise from the top."""
    step = size*1.12/r if step is None else step
    for i,c in enumerate(title):
        if c == ' ':
            continue
        t = radians(middle)+(i-(len(title)-1)/2)*step*(-1 if inward else 1)
        with local(x+sin(t)*r,y+cos(t)*r,0,-t+(tau/2 if inward else 0)):
            say(0,0,c,size,z,mat)


def window(name, x, y, w, h, z=3, edge=2.4, low=1.4):
    """Live face behind a raised black border."""
    outer, inner_ = pill(x,y,w+edge*2,h+edge*2,2.4,3), pill(x,y,w+.3,h+.3,.6,3)
    lay = lambda pts, d: [(*p,d) for p in pts]
    rows_([lay(outer,z),lay(outer,z+low+.5),lay(pill(x,y,w+edge*2-1.2,h+edge*2-1.2,2,3),z+low+1.2),lay(pill(x,y,w+1.4,h+1.4,1,3),z+low+1),lay(inner_,z+.5)],black)
    chips(pill(x,y,w+edge*2-1,h+edge*2-1,2,3),z+low+1.2,14)
    screen(name,x,y,z+.7,w,h,shroud)


# --- Controls --------------------------------------------------------------------------------------------------------
def tip(x, y, lean=1, end=None, live=None, z=3, k=1, side=0):
    """Switch with a long moulded sleeve; its end tells what it belongs to."""
    end = teal if end is None else end
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q*k,q*k,6)] for d,q in ((0,5.6),(2,5.6),(2.6,5))],steel,False)
    turned(x,y,[(4.2*k,z+2.4),(4.2*k,z+4),(3.4*k,z+4.5),(2.6*k,z+3.4)],bright,12)
    disk(x,y,z+3.2,3*k,.6,shroud,10)
    def lever_():
        loft([oval(0,0,h*k,q*k,q*k,8) for h,q in ((0,1.5),(6,1.9),(12,2.4))],bright)
        body = cream if end in (teal,yellow,caps) else end
        loft([oval(0,0,h*k,q*k,q*k,10) for h,q in ((11,2.5),(11.6,3.1),(23,3.6))],body)
        loft([oval(0,0,h*k,q*k,q*k,10) for h,q in ((22.6 if end != yellow else 17,3.66),(29.4,3.8),(30.6,3.2),(31,2))],end)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.29,'X'), local(0,0,0,side*.29,'Y'):
            lever_()


def nut(x, y, z=3, r=6.4, shaft=9, coat=None, cap=None):
    """Bare spindle or button in a hexagon nut."""
    with local(x,y,0,(x*.3+y*.7)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((0,r),(2.4,r),(3,r*.88))],brass if coat is None else coat,False)
    loft([oval(x,y,z+d,q,q,14) for d,q in ((2.6,r*.62),(shaft-1,r*.6),(shaft,r*.42))],steel if cap is None else cap)


def socket(x, y, r=4.4, z=3, coat=None):
    """Hole with a dished edge: a fuse or the seat of a lamp."""
    turned(x,y,[(r+2.2,z),(r+2,z+1.6),(r+.8,z+2.2),(r-.6,z+1.4),(r-1,z+.3)],soft if coat is None else coat,14)
    disk(x,y,z+.35,r-.8,.2,shroud,12)
    turned(x,y,[(r*.52,z+.4),(r*.45,z+1),(r*.3,z+.9)],bronze,10)


def plug(x, y, r=6, tall=7, z=3, coat=None):
    """Black button with a turned ring."""
    coat = soft if coat is None else coat
    turned(x,y,[(r+1.6,z+.1),(r+1.4,z+1.2),(r,z+1.4)],shroud,16)
    loft([oval(x,y,z+d,q,q,18) for d,q in ((0,r),(tall-1,r*.96),(tall,r*.84))],coat)
    turned(x,y,[(r*.56,z+tall+.1),(r*.5,z+tall+.45),(r*.44,z+tall+.1)],iron,16)


def push(x, y, coat=None, r=4, z=3, tall=6):
    """Round button in a hexagon collar."""
    with local(x,y,0,(x*.3+y*.7)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((0,r+3),(2.2,r+3),(2.8,r+2.2))],steel,False)
    turned(x,y,[(r+1.4,z+2.7),(r+1.4,z+3.8),(r+.3,z+3.8),(r+.2,z+2)],bright,16)
    loft([oval(x,y,z+h,q,q,16) for h,q in ((2,r),(tall-1,r),(tall-.3,r*.84),(tall,r*.5))],white if coat is None else coat)


def jewel(x, y, coat, r=5.4, z=3, knurled=True, tall=9):
    """Coloured cap in a milled black collar."""
    n = 24 if knurled else 16
    q = r+2.8
    ring = lambda k, d: [(x+k*(1-(.05 if knurled else 0)*(i%2))*cos(i*tau/n),y+k*(1-(.05 if knurled else 0)*(i%2))*sin(i*tau/n),z+d) for i in range(n)]
    rows_([ring(q+.6,0),ring(q,tall-2),ring(q-1,tall-.6),ring(r+.4,tall-.4),ring(r,tall-2)],soft)
    loft([oval(x,y,z+d,r*k,r*k,18) for d,k in ((tall-3,1),(tall,.98),(tall+1.8,.76),(tall+2.6,.4))],coat)


def knob_(x, y, r=5, tall=11, angle=0, z=3, coat=None, line=True, live=None):
    """Knurled knob with a white line."""
    turned(x,y,[(r+2.4,z+.1),(r+2.2,z+1),(r+.6,z+1.2)],shroud,20)
    def body():
        rows = []
        for d,k,cut in ((.6,1,.1),(tall-1,.93,.1),(tall,.8,.02)):
            rows.append([(r*k*(1-cut*(i%2))*cos(i*tau/28),r*k*(1-cut*(i%2))*sin(i*tau/28),d) for i in range(28)])
        loft(rows,black if coat is None else coat)
        if line:
            stroke(0,r*.05,0,r*.74,tall+.14,1.1,ink)
    if live:
        with part('Switch '+live,x,y,z):
            body()
    else:
        with local(x,y,z,-radians(angle)):
            body()


def pointer(x, y, angle=0, r=9, live=None, z=3, marks=(), size=2.1, h=13, far=5.4):
    """Round knob crossed by a pointed bar with a white line; `marks` are (degrees, word)."""
    for a_,word in marks:
        a = radians(a_)
        stroke(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.2),y+cos(a)*(r+4.2),z+.3,.7,engraving)
        if word:
            say(x+sin(a)*(r+far+len(word)*size*.42),y+cos(a)*(r+far+size*.6),word,size,z+.3)
    turned(x,y,[(r+1.8,z+.1),(r+1.6,z+.8),(r+.6,z+.9)],shroud,26)
    def body():
        rows = []
        for d,k,cut in ((0,1,.0),(.6,1,.06),(4.2,1,.06),(4.8,.94,.0),(5.2,.84,.0)):
            rows.append([(r*k*(1-cut*(i%2))*cos(i*tau/36),r*k*(1-cut*(i%2))*sin(i*tau/36),d) for i in range(36)])
        loft(rows,soft)
        w = r*.34
        pts = [(-w,-r*.9),(w,-r*.9),(w*1.1,r*.45),(w*.3,r*1.06),(-w*.3,r*1.06),(-w*1.1,r*.45)]
        loft([[(u*k,v*e,d) for u,v in pts] for d,k,e in ((4.2,1.12,1),(h,1,.98),(h+1.3,.74,.93))],soft,False)
        stroke(0,-r*.05,0,r*.9,h+1.45,1.3,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-radians(angle)):
            body()


def cover(x, y, word='', w=15, long=34, z=3, turn=0, lift=.10, body=None, band=None, size=4.4, across=False, bare=False):
    """Guard folded over a switch: black with a coloured band along it and a white label."""
    body = caps if body is None else body
    with local(x,y,z,turn):
        slab(pill(0,0,w+4,long+5,2,2),black,1.4,2.4)
        for u in (-1,1):
            loft([oval(u*(w/2+.4),long/2+.4,d,q,q,8) for d,q in ((1,2),(5,2),(6,1.2))],steel)
        with local(0,long/2-1,4), local(0,0,0,tau/2), local(0,0,0,lift,'X'):
            k = long/34
            side = [(-2*k,-1),(-1*k,6),(3*k,9.6),(8*k,10.6),(27*k,10.6),(33*k,8),(35*k,2),(33*k,1.4),(30*k,3),(4*k,-3)]
            prism(side,-w/2,w/2,body,.9)
            if band is not None:
                over = [(-1.4*k,6.4),(3*k,10),(8*k,11),(27*k,11),(33.4*k,8.3),(35.4*k,2.2),(33*k,7),(26*k,10),(8*k,10),(3*k,9),(-.6*k,5.8)]
                prism(over,-w*.19,w*.19,band,.12)
        if word and bare:
            say(0,-long*.12,word,size,z=15.6)
        elif word:
            with local(0,long/2-1,4), local(0,0,0,tau/2), local(0,0,0,lift,'X'), local(0,17.6*k,0,tau/2):
                a, b = (w*.46,long*.21) if not across else (w*.6,long*.2)
                block(-a,a,-b,b,10,12.2,sheet_,1,.4)
                chips(pill(0,0,a*2,b*2,1,2),12.2,5,(caps,rim),1.2)
                say(0,0,word,size,12.55,caps)


def hoop(points, r=1.5, coat=None, n=7):
    """Bent wire."""
    tube(bent(points,6,4),r,black if coat is None else coat,n)


def dial(x, y, r, z=0, edge=4, screws=()):
    """Black face behind glass, for the instruments of the walls."""
    turned(x,y,[(r+edge,z-1),(r+edge-.3,z+3.8),(r+edge-1.4,z+5),(r+1,z+4.8),(r+.4,z+3.4),(r+.2,z)],rubber,40)
    disk(x,y,z+.5,r+.6,1.6,dial_,40)
    disk(x,y,z+4.2,r+.6,.2,clear,40)
    for u,v in screws:
        stud(x+u,y+v,2.6,z)
    return z+.8


def pin(name, x, y, z, r, w=2.4, tail=.22):
    """Needle that Godot turns, with its hub."""
    with part('Needle '+name,x,y,z+.7):
        loft([[(u,v,d) for u,v in ((-w*.4,-r*tail),(w*.4,-r*tail),(w*.5,r*.5),(0,r),(-w*.5,r*.5))] for d in (0,.4)],ink,False)
    disk(x,y,z+1.9,r*.13,.8,caps,14)


# --- Structure ---------------------------------------------------------------------------------------------------------
def top(y):
    """Height of the consoles along the cockpit."""
    if y > RAMP[2]:
        return RAMP[3]
    if y > RAMP[0]:
        return RAMP[1]+(y-RAMP[0])*(RAMP[3]-RAMP[1])/(RAMP[2]-RAMP[0])
    return DECK


REAR = -400 # Aft of it the consoles end in lower trays with pipes.
LOW = -706
TRAY = (8,88,396,468) # The open box beside the radio presets, on the slope of the left side.

for s in (-1,1):
    X = lambda x: s*x
    x0 = INNER[s]
    skin = wall_ if s < 0 else grey
    end = REAR if s > 0 else -300
    # The wall: a dark ledge under the sill, then the leaning sheet and its foot.
    ys = [BACK,-300,-60,150,300,*(300+i*10 for i in range(1,11)),NOSE]
    high = lambda y: -300 if y >= 400 else -311
    for a,b in zip(ys,ys[1:]):
        if a < 480:
            quad([(X(350),a,-311),(X(350),min(b,480),-311),(X(wide(-311,b)),min(b,480),-311),(X(wide(-311,a)),a,-311)],shroud,(0,0,1))
        bent_ = 300 <= a < 400
        for j in range(4):
            first = len(vertices)
            for y in (a,b):
                for z in ((high(y),-460,-600,-616,FLOOR)[j:j+2]):
                    vertices.append(Vector((X(wide(z,y)),y,z)))
            ids = (first,first+1,first+3,first+2)
            face(ids if s < 0 else ids[::-1],skin if a < 400 else grey,bent_)
    # Beds. The left slope is open under the tray.
    edge = lambda y: x0 if s < 0 or y > STEP else x0+16
    tone = shell
    if s < 0:
        with ramp(-1):
            u0, u1, v0, v1 = TRAY
            far = 231
            for a,b,c,d in ((0,far,x0+3,v0),(0,far,v1,502),(0,u0,v0,v1),(u1,far,v0,v1)):
                plank([(a,c,0),(b,c,0),(b,d,0),(a,d,0)],tone)
    else:
        quad([(X(x0+3),RAMP[0],RAMP[1]),(X(502),RAMP[0],RAMP[1]),(X(502),*RAMP[2:]),(X(x0+3),*RAMP[2:])],tone,(0,0,1))
    quad([(X(x0+3),RAMP[2],RAMP[3]),(X(502),RAMP[2],RAMP[3]),(X(502),NOSE,RAMP[3]),(X(x0+3),NOSE,RAMP[3])],shroud,(0,0,1))
    quad([(X(x0+3),RAMP[0],RAMP[1]),(X(480),RAMP[0],RAMP[1]),(X(480),RAMP[0],DECK),(X(x0+3),RAMP[0],DECK)],tone,(0,-1,0))
    quad([(X(x0),RAMP[0],RAMP[1]-3),(X(x0+3),RAMP[0],RAMP[1]),(X(x0+3),RAMP[0],DECK-3),(X(x0),RAMP[0],DECK-3)],tone,(0,-1,0))
    stops = [RAMP[0],end] if s < 0 else [RAMP[0],STEP,54,-60,end]
    for a,b in zip(stops,stops[1:]):
        quad([(X(edge((a+b)/2)+3),a,DECK),(X(480),a,DECK),(X(480),b,DECK),(X(edge((a+b)/2)+3),b,DECK)],tone if s < 0 or a > 60 else grey,(0,0,1))
    # Lower tray at the back.
    quad([(X(x0),end,LOW),(X(458),end,LOW),(X(458),BACK,LOW),(X(x0),BACK,LOW)],shell,(0,0,1))
    quad([(X(x0),end,LOW),(X(458),end,LOW),(X(458),end,DECK),(X(x0),end,DECK)],shell,(0,-1,0))
    # The side toward the seat, with its broken upper edge.
    ends = [NOSE,RAMP[2],RAMP[0]]
    for a,b in zip(ends,ends[1:]):
        quad([(X(x0),a,top(a)-3),(X(x0),b,top(b+.01)-3),(X(x0),b,FLOOR),(X(x0),a,FLOOR)],shell,(-s,0,0))
        quad([(X(x0),a,top(a)-3),(X(x0),b,top(b+.01)-3),(X(x0+3),b,top(b+.01)),(X(x0+3),a,top(a))],shell,(-s,0,1))
    for a,b in zip(stops,stops[1:]):
        e = edge((a+b)/2)
        quad([(X(e),a,DECK-3),(X(e),b,DECK-3),(X(e),b,FLOOR),(X(e),a,FLOOR)],shell,(-s,0,0))
        quad([(X(e),a,DECK-3),(X(e),b,DECK-3),(X(e+3),b,DECK),(X(e+3),a,DECK)],shell,(-s,0,1))
    if s > 0:
        quad([(x0,STEP,DECK-3),(x0+17,STEP,DECK-3),(x0+17,STEP,FLOOR),(x0,STEP,FLOOR)],shell,(0,-1,0))
        quad([(x0,STEP,DECK-3),(x0+3,STEP,DECK),(x0+20,STEP,DECK),(x0+20,STEP,DECK-3)],shell,(0,-1,.2))
    e = edge(end)
    quad([(X(e),end,LOW),(X(e),BACK,LOW),(X(e),BACK,FLOOR),(X(e),end,FLOOR)],shell,(-s,0,0))
    if s > 0:
        quad([(x0,end,LOW),(x0,BACK,LOW),(x0,BACK,FLOOR),(x0,end,FLOOR)],shell,(-1,0,0))
        # The steep strip that carries the block of eight and its neighbours.
        (a0,b0),(a1,b1) = BANK
        for a,b in ((300,60),(60,-170),(-170,REAR)):
            quad([(a0,a,b0),(a0,b,b0),(a1,b,b1),(a1,a,b1)],grey,(-1,0,.4))
        for y,n in ((300,1),(REAR,-1)):
            quad([(a0,y,b0),(458,y,b0),(wide(b1),y,b1)],grey,(0,n,0))
        tube([(a0-.6,300,b0+.6),(a0-.6,REAR,b0+.6)],1.6,grey,6)
        tube([(a1-.4,300,b1),(a1-.4,REAR,b1)],2,grey,6)

    # Rivets, seams and wear of that side.
    f = lambda y: -s*y
    with inboard(s):
        for y in (RAMP[0],150) if s < 0 else (RAMP[0],):
            stroke(f(y),top(y-1)-4,f(y),FLOOR+4,.3,1.2,shroud)
        for i in range(24):
            y = 620-i*38
            if y > (STEP if s > 0 else -290):
                rivet(f(y),top(y)-16,0,2.6,shell if i%5 else dusty)
                rivet(f(y),FLOOR+26,0,2.6)
        u0, u1 = sorted((f(600),f(-280 if s < 0 else STEP+5))) # Paint knocked off by boots and buckles, most of it along the edge.
        worn(u0,u1,FLOOR+8,-568,420,[(f(y),top(y)-6-k*9,34,5+k*5,6-k*2) for y in (590,520,450,360,300,240) for k in (0,1)]+[(f(338),-700,3,60,7),(f(300),FLOOR+30,90,14,9)],(olive,dusty,faded,faded,grimy,grimy,rim),
            allowed=lambda u,v: v < top(-s*u)-4 and abs(-s*u-RAMP[0]) > 1.6)
        for _ in range(70):
            y = dice.uniform(-280 if s < 0 else STEP+5,560)
            if abs(y-RAMP[0]) > 12:
                d = dice.uniform(1,9)
                stroke(f(y),top(y)-3.6-dice.random(),f(y+d),top(y+d)-3.6-dice.random(),.24,dice.uniform(.5,1.7),dice.choice((olive,dusty,steel)))
        scratches(*sorted((f(560),f(STEP+4))),-860,-650,40,.1,(dusty,rim,olive),4.6)
        # A line in clips, and the hook of thin wire that holds a strap.
        tube(arc([(f(628),-846,6),(f(420),-850,7),(f(210+9),-846,6)],5),4.6,sky,8)
        for y in (560,440,320,230):
            box(f(y),-848,13,11,20,3,steel,1); cross(f(y),-834,2,13)
        hoop([(f(318),-664,0),(f(318),-664,13),(f(318),-684,13),(f(318),-684,0)],1.3,steel)
        box(f(318),-674,2,12,30,2,shell,1.4); cross(f(318),-660,1.6,2); cross(f(318),-688,1.6,2)
    if s > 0: # Long dents that stiffen the narrower part.
        with inboard(1,x0+16):
            for y in (150,90,30,-30,-90):
                tube([(f(y),-672,-1.4),(f(y-22),-712,-1.4)],5,shell,8)
            for i in range(14):
                rivet(f(190-i*40),DECK-13,0,2.6,shell if i%4 else dusty)
            worn(f(195),f(-380),FLOOR+8,DECK-4,200,[(f(y),DECK-8,40,5,5) for y in (170,90,0,-120)])

    # The walls: double row of heads at the joint, single ones elsewhere, chips down to the primer.
    with wall(s):
        for y in (288,-60,-300):
            stroke(f(y),down(-345),f(y),down(-606),.26,1.1,shroud)
            for i in range(6):
                z = -372-i*44
                for a in (-11,11):
                    slotted(f(y)+a,down(z),2.9,0,skin,False)
        if s < 0:
            for i in range(9):
                slotted(300-i*70,down(-606),2.6,0,skin,False)
            worn(-290,286,down(-624),down(-350),620,[(20,down(-596),60,10,9),(-90,down(-520),34,18,8),(-150,down(-420),40,16,5),(240,down(-590),26,14,5),(262,down(-470),10,40,4)],(olive,olive,olive,dusty,faded,grimy,grimy))
            for y,z,a,b in ((-196,-556,24,5),(-70,-512,13,4),(66,-590,17,4)):
                patch(y,down(z),.24,a,b,olive)
            scratches(-280,298,down(-620),down(-350),50,.1,(dusty,olive,sky),5)
    with ahead(s,0,-300): # The wider part.
        for y in (408,):
            for i in range(6):
                slotted(f(y),-18-i*46,2.9,0,skin,False)
        worn(*sorted((f(405),f(612))),-300,-30,160,coats=(olive,dusty,shell,rim,rim))
        scratches(*sorted((f(405),f(615))),-300,-40,50,.1,(dusty,twine,rim),6)

# --- Rails under the sills ------------------------------------------------------------------------------------------------
for s in (-1,1):
    shape = [(354,-310.6),(354,-315.6),(359,-317),(359,-332.4),(354,-334),(354,-340),(357,-341.4),(374,-341.4),(374,-310.6)]
    for (a,b),(c,d),coat in zip(shape,shape[1:]+shape[:1],(lip_,lip_,brass,lip_,lip_,lip_,shroud,shroud,shroud)):
        n = Vector((d-b,0,-(c-a))) # The outline runs clockwise when seen from behind on the right side.
        for y0,y1 in ((436,150),(150,-130),(-130,-402)):
            quad([(s*a,y0,b),(s*a,y1,b),(s*c,y1,d),(s*c,y0,d)],coat,(s*n.x,0,n.z))
    for y,n in ((436,1),(-402,-1)):
        quad([(s*a,y,b) for a,b in shape],lip_,(0,n,0))
    with inboard(s,359):
        for i in range(17):
            y = 414-i*49.6
            (slotted if (i < 7) == (s < 0) else cross)(-s*y,-324.7,4.6,0,(brass,bronze,steel)[i%3])
        for _ in range(230): # Dirt that gathers toward its lower corner, and the metal under it.
            y, low = dice.uniform(-396,430), dice.random() < .6
            z = -332.4+abs(dice.gauss(0,3.4)) if low else dice.uniform(-331,-318)
            if z < -317.6:
                flake((-s*y,z,.2),(0,0,1),(1,dice.gauss(0,.06),0),dice.uniform(1,13),dice.uniform(.3,1.4),dice.choice((stain,stain,bronze,rim) if low else (bronze,twine,lip_)))
    for _ in range(80): # Lips polished by sleeves.
        y, z = dice.uniform(-395,425), dice.choice((-314.4,-312.4,-338,-335.6))
        quad([(s*353.8,y,z-.4),(s*353.8,y+dice.uniform(2,24),z-.4),(s*353.8,y+dice.uniform(2,24),z+.4),(s*353.8,y,z+.4)],bright,(-s,0,0))

# --- Left: radio presets on the slope ---------------------------------------------------------------------------------------
with ramp(-1):
    # Two rows of preset channels: red numbers under worn plastic bars, a black button below each.
    block(4,228,298,391,-2,12,black,3,1.6)
    chips(pill(116,344.5,221,90,2,2),12,60,broad=1.3)
    scratches(8,224,300,390,40,12)
    for v,first_ in ((376,20),(343,34)):
        places = [first_+i*23.6+(6 if i > 5 else 0) for i in range(8)]
        u0, u1 = places[0]-13, places[-1]+13
        block(u0,u1,v-7,v+7,11.8,13,shroud,1.6,.3)
        for i,u in enumerate(places):
            loft([oval(u,v,h,5.4,5.4,16) for h in (13,13.8)],lens)
            say(u,v,str(i+1),3.6,14.1,white)
        lay = lambda e, h: [(*p_,h) for p_ in pill((u0+u1)/2,v,u1-u0-e,14-e,1.4,2)]
        rows_([lay(0,13),lay(0,16.6),lay(1.6,17.4)],pale)
        plank(lay(1.6,17.4),clear)
        for u in (u0+4,u1-4):
            slotted(u,v,2.2,17.2,seat=False)
        for _ in range(30): # Scratched and clouded.
            u, long = dice.uniform(u0+6,u1-16), dice.uniform(1,12)
            stroke(u,v+dice.uniform(-5,5),u+long,v+dice.uniform(-5,5),17.62+dice.random()*.1,dice.uniform(.08,.26),pale)
        for i,u in enumerate(places):
            turned(u,v-16.6,[(7,12.1),(6.8,13),(5.6,13.2)],shroud,14)
            loft([oval(u,v-16.6,h,q,q,16) for h,q in ((12,5.7),(22,5.5),(23,4.8))],soft)
            turned(u,v-16.6,[(4.2,23.1),(3.9,23.8),(2.6,23.8),(2.3,23.2)],bronze,16)
            disk(u,v-16.6,23.3,2.3,.2,shroud,10)
            say(u+11.6,v-20,'ДОУНИМСП'[i],2,12.3)
    block(30,212,300.4,309.6,11,17.4,black,2,1.4)
    chips(pill(121,305,180,7.4,2,2),17.4,34,(steel,bright,rim),1.6)
    for u,v in ((10,316),(222,316),(10,386)):
        stud(u,v,3,12)
    nut(16,304.6,12,4.6,7,steel); nut(221,304,12,3.6,10,steel); turn_say(219,328,'ЯРКОСТЬ',2,tau/4,12.3)
    # Open box where a unit is missing, with its connector.
    u0, u1, v0, v1 = TRAY
    opened(48,432,90,84,3,48,432,76,68,2,9,50,black,inside,10)
    chips(pill(48,432,88,82,3,2),9,40,broad=1.4)
    plank([(10,398,-41),(86,398,-41),(86,466,-41),(10,466,-41)],inside)
    block(20,34,424,458,-41,-22,bronze,1.4); block(22.6,31.4,427,455,-22.2,-19,caps,1)
    for i in range(14):
        rod((25+i%2*4,430+i//2*3.6,-19),(25+i%2*4,430+i//2*3.6,-15.6),.8,brass,6)
    for v in (421,461):
        slotted(27,v,2.4,-41)
    with local(66,465.6,-20), local(0,0,0,tau/4,'X'):
        block(-4,4,-18,14,0,2.4,steel,1); cross(0,-13,1.8,2.4); cross(0,9,1.8,2.4)
    say(62,424,'Л-1\nЛ-2',3,-40.6,caps)
    scratches(12,84,400,464,16,-41,(rim,twine),4)
    bundle([(27,440,-16),(44,446,-2),(40,470,16),(66,478,24),(104,474,26),(120,480,30)],4,1.1,[twine,twine,loom],2)
    # Two black units ahead of it.
    for a,b in ((95,155),(157,228)):
        block(a,b,394,474,-2,8,black,2.4,1.2)
        chips(pill((a+b)/2,434,b-a-2,78,2,2),8,26,broad=1.2)
        scratches(a,b,396,472,10,8)
        for u in (a+5.6,b-5.6):
            for v in (400,468):
                stud(u,v,2.6,8)
    nut(112,424,8,8.4,17,brass); disk(112,424,25.3,1.6,.6,rust,8)
    tag(112,443,'КОМП',2.2,8); turn_say(131,434,'РАДИО',2.2,tau/4,8.3); say(125,406,'ВЫКЛ',2.2,8.3); say(130,456,'ГР',2.2,8.3)
    push(143,456,white,2.8,8,5); socket(143,436,3.6,8); push(143,414,white,2.8,8,5); disk(104,404,8.9,1.5,.6,lens,10)
    jewel(170,456,yellow,3.6,8,False,8)
    window('RADIO',197,432,30,9,8,2.6,1.4)
    say(197,446.4,'КАНАЛ',2.8,8.3); knob_(172,416,6.4,13,-30,8); say(172,404,'ГРОМК',2,8.3)
    nut(203,412,8,6,16,steel); say(217,412,'РСИУ',2,8.3); socket(214,460,3.8,8)
    for u in (30,100,170,222):
        slotted(u,484 if u > 60 else 478,2.8,0,shell,False)
    # Bare primer along the edge of the tray toward the seat.
    for _ in range(46):
        u = dice.uniform(3,228)
        flake((u,292.6+abs(dice.gauss(0,1.8)),.2),(0,0,1),(1,0,0),dice.uniform(1,7),dice.uniform(.6,2),dice.choice((olive,olive,dusty)))

# --- Left: emergency panels of the engines and the brakes --------------------------------------------------------------------------
with deck(-1):
    field_([(112,318),(128,297),(315,297),(315,367),(112,367)],3,[(119,360),(308,303),(308,360),(134,304),(214,303),(214,360)],wear=60)
    scratches(114,313,300,365,60,3); chips(ccw([(112,318),(128,297),(315,297),(315,367),(112,367)]),3,30,(steel,bright),1.2)
    slab(ccw([(136,310),(222,310),(222,322),(228,328),(228,356),(136,356)]),plate,4.4,1.6); chips(ccw([(136,310),(222,310),(222,322),(228,328),(228,356),(136,356)]),4.4,24)
    for u,v,word in ((248,353,'ЗВ\nЛЕВ'),(248,332,'ЗВ\nПРАВ')):
        cover(u,v,word,14,31,3,-tau/4,band=red,size=2.5)
    slab(pill(289,336,34,56,2,2),plate,4.6,1.6); chips(ccw(pill(289,336,34,56,2,2)),4.6,16)
    say(289,356,'ЗАПУСК\nВ ВОЗДУХЕ',2.1,4.9); say(281,342,'ЛЕВ',2.1,4.9); say(298,342,'ПРАВ',2.1,4.9); plug(289,324,7.4,7,4.6)
    for u,v,lean in ((156,346,1),(196,346,1),(196,324,-1),(150,320,1)):
        tip(u,v,lean,yellow,z=4.4)
    hoop([(138,335,4),(138,335,23),(212,335,23),(212,335,4)],1.7,steel); hoop([(158,308,4),(158,308,20),(224,308,20),(224,308,4)],1.7,black)
    turn_say(170,346,'ПАНЕЛЬ\nВЫКЛ',2.1,-tau/4,4.7); turn_say(180,322,'РУЧН',2.1,-tau/4,4.7); turn_say(209,346,'ЛЕВ',2.1,-tau/4,4.7); turn_say(209,322,'ПРАВ',2.1,-tau/4,4.7)
    turn_say(219,340,'УВД',4,-tau/4,4.7); turn_say(134,340,'АПУ',4,-tau/4,3.3); say(172,333,'АВТОМАТ',2,4.7)
    plug(124,322,6.4,6); socket(232,309,3); slotted(276,304,3)
    block(312,337,398,446,-2,15,black,2); chips(pill(324.5,422,24,47,2,2),15,14); tip(324,412,0,soft,z=15); socket(324,432,3.6,15); say(324,441,'МАЛ',2.2,15.3)
    # Parking brake: a plate of its own beside the throttle.
    unit(61,109,297,363,[(66.6,302.6),(103.4,302.6),(66.6,357.4),(103.4,357.4)],wear=34)
    lined(pill(85,330,42,46,3,2),3.3,.8)
    say(85,317,'СТОЯНОЧ\nТОРМОЗ',3.8,3.35)
    tip(85,338,live='BRAKE',end=yellow,k=1.12); say(70.6,346,'ВКЛ',2.2,3.35); say(71,331,'ОТКЛ',2.2,3.35)
    slotted(85,302,2.8)

    # Air of the cabin, with the lamps of the flaps.
    edge_ = [(-90,310),(-90,428),(-78,440),(44,440),(57,428),(57,332),(46,320),(46,310)]
    field_(edge_,3,[(-83,424),(-83,318),(50,424),(39,317),(-16,317),(50,340)],wear=70)
    scratches(-88,55,322,438,50,3)
    block(-92,46,296.6,309,-1,5.4,black,2.4,1.8); chips(pill(-23,303,134,9,2,2),5.4,60,(steel,bright,rim),1.7); say(-20,302.4,'БОЛТА=12',2.4,5.7)
    with local(-16,398,0):
        turned(0,0,[(22.6,3.1),(22.4,5),(21.4,5.8),(17,5.8)],plate,48)
        ring_say(0,0,'ТЕМПЕРАТУРА В КАБИНЕ',27,0,2.1)
        ring_say(0,0,'УСТАНОВИ В СООТВЕТСТВИЕ',26,180,2,inward=True); ring_say(0,0,'С ТЕМПЕРАТУРОЙ В КАБИНЕ',31,180,2,inward=True)
        for a,word in ((-120,'10'),(-60,'15'),(0,'18'),(60,'22'),(120,'28')):
            say(19.4*sin(radians(a)),19.4*cos(radians(a)),word,1.9,6.1)
        n = 72
        loft([[(q*(1-c*(i%2))*cos(i*tau/n),q*(1-c*(i%2))*sin(i*tau/n),h) for i in range(n)] for h,q,c in ((5,16,.0),(6,16,.06),(17,15,.06),(18,14,0),(18.2,12,0))],soft)
        turned(0,0,[(12.4,18.3),(12,18.9),(11.2,18.9)],iron,40)
        for k in range(14): # White arrow bent over the top.
            a, b = radians(-70+k*10), radians(-60+k*10)
            stroke(8.4*sin(a),8.4*cos(a),8.4*sin(b),8.4*cos(b),18.45+k%2*.16,1.7,ink)
        for s_ in (-1,1):
            a = radians(74*s_)
            with local(8.4*sin(a),8.4*cos(a),18.5,-a-s_*tau/4):
                plank([(-2.8,-1,0),(2.8,-1,0),(0,4,0)],ink)
        say(0,0,'МИНИМУМ',1.5,18.8)
    tag(-66,415,'ОБОГРЕВ\nПВД\nАВТОМАТ',2.1); tip(-66,390,1,yellow); tag(-66,370,'РУЧНОЙ',2.1); plug(-70,353,6,6)
    tag(35,413,'ОБОГРЕВ\nКАБИНЫ\nАВТОМАТ',2.1); tip(34,389,1,yellow); tag(28,359,'ХОЛОД  ТЕПЛО',2.1); tag(-16,434,'ПРИ РУЧНОМ ОБОГРЕВЕ',1.9)
    for u,name,glow,base in ((-68,'FLAPS DOWN','ffb03a','8a5424'),(-24,'FLAPS HALF','4ff0a0','1c6a5c'),(20,'FLAPS UP','4ff0a0','1f7a4c')):
        jewel(u,331,bulb(name,glow,base),6,3)
    say(-44,348.6,'ЗАКРЫЛКИ',2.7); say(-49,337,'25°',2.7); say(-47,327,'ВЫПУСК',2.1); say(-4,337,'15°',2.7); say(20,346,'УБРАНО',2.4); socket(44,346,4)
    # Black box against the wall, in the shadow of the throttle.
    block(-20,26,443,458,-2,30,black,3); plug(-6,449,4.4,5,30); tag(12,449,'НАСОС',2,30)

    # Behind: the rubber cap, the valves of the suit, the blue casting.
    with local(-124,422,0):
        turned(0,0,[(28,0),(28,2),(26.6,3),(23,3.2)],sky,40)
        for i in range(8):
            rivet(25.6*cos(i*tau/8+.2),25.6*sin(i*tau/8+.2),2.6,2,sky)
        ring_say(0,0,'К ГЕРМОШЛЕМУ',33,180,2.2,.4,inward=True)
        body = [(2,22.4),(6,22.6),(7,21),(16,21.4),(17,22.4),(24,22.4),(25,21.4),(36,21),(41,19),(44,14),(45,8)]
        for (a,q),(b,r_),coat in zip(body,body[1:],(dusty,dusty,sky,salmon,dusty,salmon,sky,dusty,dusty,dusty)):
            turned(0,0,[(q,a),(r_,b)],coat,40)
        disk(0,0,45.05,8,.3,dusty,20)
        for a in (0,tau/4):
            with local(0,0,0,a+.5):
                solid([[(u,v,h) for u,v in pill(0,0,34-e*2,4-e,1.4,2)] for h,e in ((38,0),(46,0),(46.8,1))],dusty)
    with local(-112,328,0):
        turned(0,0,[(13,0),(13,3),(12,4),(9,4)],steel,32); loft([oval(0,0,h,q,q,24) for h,q in ((3,8),(8,8),(9,6),(16,5.4),(18,3))],bright)
        for h in (10,12.6,15):
            turned(0,0,[(6.2,h-.7),(6.9,h),(6.2,h+.7)],steel,20)
    tag(-150,330,'ВЕНТИЛЯЦИЯ\nКОСТЮМА',2.4,0); slotted(-150,341,2.2,0,seat=False); slotted(-150,319,2.2,0,seat=False)
    unit(-184,-142,356,384,wear=16,inset=(5,5)); turned(-170,370,[(10,3),(10,8),(9,10)],soft,24); loft([oval(-170,370,h,q,q,24) for h,q in ((8,9.4),(20,9),(23,6.4))],soft)
    with local(-156,370,3), local(0,0,0,-.5,'Y'):
        rod((0,0,0),(0,0,13),2,steel,10); rod((0,0,11),(0,0,25),3,azure,12,3.6)
    tag(-163,392,'ОТКР     ЗАКР',2,0); disk(-112,368,6,7,6,soft,20); plug(-112,368,5,3,6)
    with local(-226,376,0): # Valve under thick blue paint.
        block(-26,26,-20,20,0,16,valve_,6,3); block(-18,22,-15,15,14,36,valve_,7,4)
        with local(-4,0,24), local(0,0,0,tau/4,'X'):
            loft([oval(0,0,h,q,q,24) for h,q in ((-24,9),(-22,12),(20,12),(24,9))],valve_)
        rod((22,0,24),(40,0,24),10,valve_,20,8.6); rod((38,0,24),(46,0,24),8,iron,18)
        for u,v in ((-21,-15),(21,-15),(-21,15),(21,15)):
            bolt(u,v,15.4,3,valve_)
        for _ in range(16):
            flake((dice.uniform(-15,18),dice.uniform(-11,11),36.2),(0,0,1),(1,0,0),dice.uniform(.6,2),.7,dice.choice((sky,steel)))
    bundle([(-252,376,24),(-272,378,20),(-290,382,-2),(-312,388,-46)],5,2.4,[valve_,sky,rubber],2)
    for i in range(20):
        slotted(-108-i*20,303,2.3,0,shell,False) if i < 9 else None
    worn(-297,-94,295.4,454,300,[(-200,297,60,2,14),(-150,350,30,10,4)],(olive,olive,dusty,steel,faded,grimy,grimy)) # Most of it where the arm drags.
    for u,v,a,b in ((-186,440,16,4),(-160,296.5,12,2.4),(-272,336,9,5)):
        patch(u,v,.22,a,b,olive)
    scratches(-296,-94,296,452,60,.1,(dusty,olive,sky),4.6)
# Lower tray at the back: the hose of the suit, a loom and a box.
bundle([(-322,-300,-680),(-330,-360,-694),(-344,-440,-690),(-340,-524,-690)],7,3.4,[rubber,loom,rubber,rubber],5)
with deck(-1,LOW):
    block(-470,-392,310,376,0,30,black,4); slotted(-462,318,3,30); slotted(-400,368,3,30); say(-431,343,'БЛОК СВЯЗИ',3,30.3)
    block(-376,-326,392,452,0,20,shell,4)

# --- Left: quadrant of the throttles --------------------------------------------------------------------------------------------------
HUB = (200,-660) # Axis of both levers: forward and up.


def rim_at(x, r, degrees):
    a = radians(degrees)
    return Vector((x,HUB[0]+r*sin(a),HUB[1]+r*cos(a)))


def band(x0, x1, r0, r1, a0, a1, coat, n=26, teeth=0, bevel=1):
    """Curved bar about that axis, with ribs across it when it has `teeth`."""
    x0, x1 = min(x0,x1), max(x0,x1)
    rows = []
    for i in range(n+1):
        a, q = a0+(a1-a0)*i/n, r1-(teeth if i%2 else 0)
        rows.append([rim_at(x,r,a) for x,r in ((x0,r0),(x1,r0),(x1,q-bevel),(x1-bevel,q),(x0+bevel,q),(x0,q-bevel))])
    solid(rows,coat)


def clamp(x, r, degrees, w=12, long=20, coat=None, screws=1):
    """Plate screwed on a rim."""
    p = rim_at(x,r,degrees)
    way = (p-Vector((x,*HUB))).normalized()
    with aimed(p,way,(-1,0,0)):
        block(-long/2,long/2,-w/2,w/2,-2,2,steel if coat is None else coat,1.6,.6)
        for i in range(screws):
            slotted((i-(screws-1)/2)*long*.56,0,2.6,2,bright,False)


band(-394,-438,30,86,-76,72,iron,18)
# Black plate, its face turned up a little toward the pilot, with the names of the stops.
steps = [-74+i*5 for i in range(29)]
for a,b in zip(steps,steps[1:]):
    quad([rim_at(-392,98,a),rim_at(-392,98,b),rim_at(-380,60,b),rim_at(-380,60,a)],black,(1,0,0))
    quad([rim_at(-380,60,a),rim_at(-380,60,b),rim_at(-381,20,b),rim_at(-381,20,a)],black,(1,0,0))
band(-391.6,-400,80,98.4,-74,66,black,28)
band(-408,-416,80,101,-70,64,bronze,28)
band(-418,-422,80,98,-72,66,green_,24)
band(-424,-438,80,102,-70,64,bronze,68,1.6)
for x,r,places in ((-396,98.4,(-34,8,40)),(-412,101,(-56,54)),(-431,102,(-46,-8,30,58))):
    for a in places:
        clamp(x,r,a,9 if x > -420 else 12,16 if a%4 else 24,bronze if a%3 else steel,1 if a%4 else 2)
for x,r,w,places in ((-396,98.9,7,(-14,27,33)),(-412,101.5,6,(-16,29)),(-431,102.6,11,(-20,14,46))):
    for a in places: # Red marks of the stops.
        quad([rim_at(x-w/2,r,a),rim_at(x+w/2,r,a),rim_at(x+w/2,r,a+2.6),rim_at(x-w/2,r,a+2.6)],red,(0,0,1))
for a,r,word,size in ((-49,86,'СТОП',2.5),(-49,76,'МАЛЫЙ ГАЗ',2.3),(-20,90,'МИН ФОРСАЖ',2),(12,90,'МАКСИМАЛ',2.1),(41,88,'ПОЛН ФОРСАЖ',2),(-13,75,'АВАРИЙНОЕ\nТОРМОЖЕНИЕ\nКОЛЕС',2.1)):
    p = rim_at(-380-(r-60)*12/38,r,a)
    way = (p-Vector((p.x,*HUB))).normalized()
    with aimed(p,Vector((38,0,0))+way*12,way):
        tag(0,0,word,size,-.1)
with aimed(rim_at(-385.4,77,26),Vector((38,0,0))+(rim_at(0,1,26)-Vector((0,*HUB)))*12,rim_at(0,1,26)-Vector((0,*HUB))):
    block(-17,17,-7,7,-1,3,dusty,6,1); slotted(-9,0,3.4,3,bright); slotted(9,0,3.4,3,bright); block(-4,4,-10,10,-1,4.4,dusty,3,1)
for a in (-66,-28,56):
    p = rim_at(-386,79 if a > -60 else 70,a)
    with aimed(p,(1,0,.3)):
        slotted(0,0,2.8,0)
for i in range(60): # Rubbed edge of the plate.
    a, d = dice.uniform(-72,62), dice.uniform(.5,5)
    quad([rim_at(-391.7,97.6,a),rim_at(-391.7,97.6,a+d),rim_at(-391.4,96.8,a+d),rim_at(-391.4,96.8,a)],dice.choice((steel,bright,twine)),(1,0,.4))
# Low cowl on the inner side; the lever with the ball comes up behind it.
hood = [(114,-641),(120,-612),(134,-598),(150,-594),(176,-600),(206,-602),(236,-597),(256,-600),(274,-614),(284,-641)]
prism(hood,-367,-361,black,1.6)
quad([(-381,114,-636),(-381,284,-636),(-364,284,-636),(-364,114,-636)],shroud,(0,0,1))
for y0,y1,z0,z1 in ((113,121,-641,-604),(278,286,-641,-612)):
    prism([(y0,z0),(y1,z0),(y1,z1),(y0,z1)],-383,-364,black,1)
with local(-361,0,0,tau/4), local(0,0,0,tau/4,'X'):
    chips(hood,.02,70,(steel,rim,bright),1.6)
    scratches(120,280,-638,-606,20,.1); slotted(200,-622,5,0,dusty)


def about_x(rows, z, coat, n=36, cut=0):
    """Body turned about a level axis at a height, from (place along it, radius)."""
    solid([[(x,q*cos(i*tau/n)*(1-(cut if i%2 else 0)),z+q*sin(i*tau/n)*(1-(cut if i%2 else 0))) for i in range(n)] for x,q in rows],coat,not cut)


def leaf(points, x, w, coat, thick=1.6):
    """Bent strip of sheet that stands across the grip; `points` are (forward, up)."""
    pts = [Vector((0,*p)) for p in points]
    rows = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        n = Vector((0,-d.z,d.y))*thick/2
        rows.append([Vector((x-w/2,p.y,p.z))-n,Vector((x+w/2,p.y,p.z))-n,Vector((x+w/2,p.y,p.z))+n,Vector((x-w/2,p.y,p.z))+n])
    solid(rows,coat)


with part('Throttle RIGHT',-373.4,*HUB): # The lever with the orange ball.
    with local(0,0,0,-radians(12),'X'):
        solid([[(x,y,z) for x,y in ((-3.6,-w),(3.6,-w),(3.6,w),(-3.6,w))] for z,w in ((20,9),(76,8),(98,6.4),(103,5))],iron,False)
        with local(3.6,0,0,tau/4), local(0,0,0,tau/4,'X'):
            chips([(-7,60),(7,60),(6,97),(-6,97)],.05,20,(steel,bright),1.4)
        with local(5,0,116):
            loft([oval(0,0,16*sin(a),max(.4,16*cos(a)),max(.4,16*cos(a)),32) for a in [radians(-88+i*11) for i in range(17)]],orange)
            rod((0,13,3),(0,19,4),5,iron,14,4.4); rod((0,18,4),(0,20,4.4),2.6,dusty,10)
            for _ in range(14):
                a, b = dice.uniform(0,tau), dice.uniform(-.2,1.4)
                n = Vector((cos(b)*cos(a),cos(b)*sin(a),sin(b)))
                flake(n*16.1,n,(0,0,1),dice.uniform(.5,1.6),.4,dice.choice((salmon,rust)))

with part('Throttle LEFT',-404,*HUB): # The arm with the wide grip wound in yellow tape.
    with local(0,0,0,radians(25),'X'):
        # Its foot runs in the slot beside the wall, which leans inward: above the plate the arm is cranked toward the pilot.
        solid([[(x+a*2.6,y,z) for a,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for x,z,y0,y1 in ((0,50,-12,12),(0,96,-9.4,9.8),(3,108,-8.6,9.2),(9,122,-8,9.2),(12,134,-9,10),(12,182,-15,16))],iron,False)
    with local(0,0,0,radians(25),'X'), local(12,0,0):
        G = 205
        prism([(-4,170),(20,166),(42,170),(47,184),(40,196),(26,212),(18,226),(6,230),(-14,222),(-18,186)],0,9,cast,1.4)
        prism([(20,170),(42,172),(46,184),(36,196),(22,204)],9,31,cast,1.4)
        about_x([(1,8),(1.4,22),(3,24.2),(9,24.6),(10,23)],G,bronze); about_x([(9.6,21.4),(14,21.4)],G,shroud)
        about_x([(13.6,23.6),(14.4,25.6),(32,25.8),(33.4,24.4),(35,24.2),(35.6,25.4),(39,25.4),(40,24)],G,cast)
        rows = []
        for i in range(9): # Each turn of the tape covers a little of the one before.
            x = 39.6+i*4.9
            rows += [(x,24.1),(x+4.5,24.7)]
        about_x(rows+[(84,24)],G,tape,40)
        about_x([(83.6,24.6),(86.6,24.8),(88,23.8),(88.4,21.4),(86.4,20.8),(85.6,3)],G,black,40)
        about_x([(82.4,24.9),(83.8,25)],G,steel,40)
        with aimed((86.2,0,G),(1,0,0)): # Its end: a ringed button, a pointed knob and the heads of screws.
            turned(-6,8,[(8,0),(8,4),(6.4,5.4),(5.4,4)],black,24); loft([oval(-6,8,h,q,q,18) for h,q in ((0,4.6),(7,4.6),(8,3))],soft); turned(-6,8,[(2.6,8.1),(2.2,8.6),(1.4,8.1)],bronze,12)
            loft([[(u*k,-9+v*k,h) for u,v in ((-7,-8),(7,-8),(2,9),(-2,9))] for h,k in ((0,1),(5,.9),(7,.6))],iron,False); rod((0,-10,5),(0,-10,11),3,steel,12)
            for u,v in ((10,9),(13,-3),(-14,-4),(-2,17),(6,16),(-13,16)):
                push(u,v,iron,1.7,0,3) if v > 8 and u > 0 else cross(u,v,2.2,.3)
            stroke(3,15,8,19,2.2,2.6,red); stroke(-2.4,19,2,20,1.4,2,red)
        with aimed((23,0,G+25.8),(0,0,1),(-1,0,0)):
            slotted(0,0,3.4,0,cast,False)
        for y,z in ((38,182),(24,176),(-8,214)):
            with aimed((31 if y > 0 else 9.8,y,z),(1,0,0)):
                bolt(0,0,0,3.6,bronze)
        rod((-4,38,182),(35,38,182),3.4,rust,14)
        # Folding levers for the fingers: two that hook forward, two that stick out aft.
        for x in (8,27):
            leaf(finer([(38,182),(47,200),(52,222),(50,240),(42,248),(38,244)],3),x,9.6,steel); rod((x-6,40,186),(x+6,40,186),4.6,cast,14)
        for x in (24,45):
            leaf(finer([(-10,184),(-30,188),(-54,192),(-66,198),(-68,208)],3),x,11,steel)
        rod((18,-12,184),(52,-12,184),4,iron,14)
        seats = [(dice.uniform(-.4,3.2),dice.uniform(44,80)) for _ in range(9)]
        for _ in range(210): # Black from gloves, and where the tape has frayed.
            a, b = dice.choice(seats)
            t, x = dice.gauss(a,.22), dice.gauss(b,5)
            if 41 < x < 82.6 and -.8 < t < 3.6:
                n = Vector((0,cos(t),sin(t)))
                flake(Vector((x,0,G))+n*(24.8+dice.random()*.1),n,(dice.gauss(0,.2),-sin(t),cos(t)),.5+4*dice.random()**2,dice.uniform(.2,.9),dice.choice((tar,tar,tar,olive,twine,caps)))
        for _ in range(40):
            t, x = dice.uniform(-.6,3.4), dice.choice((14.8,31.6,35.8,38.8,3.4))
            n = Vector((0,cos(t),sin(t)))
            flake(Vector((x,0,G))+n*(24.75 if x < 4 else 25.9),n,(0,-sin(t),cos(t)),dice.uniform(.8,4),dice.uniform(.3,.7),dice.choice((bright,steel)))

# --- Left: under the rail -------------------------------------------------------------------------------------------------------------------
with wall(-1):
    # Oxygen gauge in its grey-green case.
    with local(-82,down(-400),0):
        loft([[(*q,h) for q in pill(0,0,a,b,9,3)] for h,a,b in ((-2,96,96),(20,88,90),(27,86,88),(28,84,86))],grey,False)
        chips(ccw(pill(0,0,84,86,8,3)),28,46,(olive,steel,dusty,shell),1.4)
        z = dial(0,-4,30,28)
        turn = lambda v: -164+15*v
        ticks(0,-4,z,28.4,[turn(v) for v in range(0,21,2)],5,1.3); ticks(0,-4,z,28.4,[turn(v) for v in range(1,20,2)],3,.6)
        ring_of(0,-4,z,19.6,[(turn(v),v) for v in range(0,21,4)],3.9)
        say(0,3,'КИСЛОРОД',2.3,z)
        pin('OXYGEN',0,-4,z,23,3)
        for u in (-34,30):
            plug(u,36,6.4,13,28)
        for u in (-34,34):
            socket(u,-36,2.6,28)
        slotted(38,20,3,28)
    # Regulator: a black casting with two necks, a drum in the middle and a cock on each side.
    with local(33,down(-398),0):
        solid([[(*q,h) for q in pill(0,0,a,b,8,3)] for h,a,b in ((-2,104,62),(26,100,58),(36,92,50),(38,88,46))],black)
        for u in (-34,34):
            tube([(u,20,20),(u,52,20)],17,black,24)
            for v in (28,33,38):
                tube([(u,v,20),(u,v+2.4,20)],18.4,iron,24)
        with local(0,-6,30), local(0,0,0,-.35,'X'):
            loft([oval(0,0,h,q,q,40) for h,q in ((-26,27),(6,27),(9,25)) ],black); loft([oval(0,0,h,q,q,8) for h,q in ((8,25),(12,25),(13,23))],iron,False)
            loft([oval(0,0,h,q,q,36) for h,q in ((10,21),(30,20.4),(33,17.6),(33.6,9))],soft)
            for i in range(30):
                a = dice.uniform(0,tau); n = Vector((cos(a),sin(a),.8)).normalized()
                flake(Vector((20*cos(a),20*sin(a),31.4))+n*.5,n,(-sin(a),cos(a),0),dice.uniform(.6,3),.4,dice.choice((iron,rim)))
        for u,coat,grip_,word in ((-36,red,red,'АВАРИЯ'),(36,black,azure,'100% О2')):
            with local(u,-30,34), local(0,0,0,-.22,'X'):
                slab(ccw(pill(0,0,34,32,4,3)),coat,4,6); chips(ccw(pill(0,0,34,32,4,3)),4,20,(steel,bright,rim),1.4)
                say(0,11,word,2.1,4.3)
                for i in range(4):
                    cross(9.4*cos(i*tau/4+.8),-2+9.4*sin(i*tau/4+.8),1.9,4)
                loft([oval(0,-2,h,q,q,18) for h,q in ((4,6.6),(11,6.4),(13.6,4.6),(14.4,2))],steel)
                rod((0,-4,9),(0,-14,13),3,steel,12); rod((0,-13,12.6),(0,-32,17),3.4,grip_,14,3.8); rod((0,-32,17),(0,-33.6,17.4),3.8,steel,14,2.6)
        tube(arc([(54,6,16),(66,10,16),(78,0,10),(84,-16,2)],5),7,iron,14)
    # Clamp of a cut cable.
    slab(pill(100,down(-386),30,12,5,3),grey,2.4,2.4); slotted(92,down(-386),3.2,2.4,seat=False); slotted(108,down(-386),3.2,2.4,seat=False)
    tube([(98,down(-392),6),(104,down(-402),12),(108,down(-404),18)],6,rubber,14); bundle([(106,down(-403),16),(110,down(-405),24),(112,down(-403),28)],5,1,[salmon,rust,twine],1)
    # Jettison of the stores, under a sealed guard on its own plate.
    slab(ccw([(110,down(-360)),(152,down(-360)),(152,down(-412)),(118,down(-412)),(110,down(-404))]),sage,5,5)
    for u,v in ((116,-366),(146,-366)):
        turned(u,down(v),[(5,5),(5,8),(3.6,9)],steel,16)
    cover(131,down(-388),'Б',21,46,5,0,.06,band=red,size=6,across=True)
    tube(arc([(118,down(-378),12),(114,down(-394),16),(120,down(-408),12),(132,down(-412),14)],5),.7,salmon,5)
    # Pressure head, tanks and drogue chute.
    shape = [(152,down(-362)),(244,down(-362)),(248,down(-366)),(242,down(-403)),(236,down(-408)),(154,down(-408)),(150,down(-404)),(150,down(-365))]
    slab(ccw(shape),sage,12,3); chips(ccw(shape),12,30,(steel,dusty,olive),1.2); prism([(down(-404),0),(down(-366),0),(down(-366),10),(down(-404),10)],156,236,shroud,.4)
    for u,v,word,size in ((167,-369,'НОРМ',2.9),(198,-369,'ПВД',2.9),(229,-369,'АВАР',2.9),(168,-394,'СБРОС\nБАКОВ',2.8),(224,-386,'ВЫПУСК\nТП',2.6)):
        tag(u,down(v),word,size,12)
    plank([(236,down(-380),12.6),(236,down(-393),12.6),(243,down(-386.5),12.6)],caps); plank([(237,down(-382),12.95),(237,down(-391),12.95),(241.6,down(-386.5),12.95)],ink)
    slotted(156,down(-382),3.2,12); slotted(243.6,down(-374),3.2,12)
    turned(198,down(-388),[(12.4,12),(12.4,15),(11,16)],shroud,32); loft([oval(198,down(-388),h,q,q,32) for h,q in ((13,10.6),(26,10.4),(28,9))],soft); turned(198,down(-388),[(5,28.1),(4.6,28.6),(3.8,28.1)],iron,20)
    rod((236,down(-352),8),(236,down(-352),30),5,iron,12)
    # The cup with its white button.
    with local(274,down(-388),0), local(0,0,0,-.16,'Y'):
        rod((0,0,-14),(0,0,16),13,sage,24)
        rows_([oval(0,0,h,q,q,48) for h,q in ((8,15),(15,20),(32,24.4),(34,24.2),(34.4,22.8),(32,21.6),(17,17.6),(14.6,10))],sage,True)
        disk(0,0,14.8,11,.4,sage,24)
        loft([oval(0,0,h,q,q,32) for h,q in ((14,10.4),(30,10.4),(31.4,9.4),(31,6.4))],white); turned(0,0,[(3.4,31.1),(2.8,31.5),(.4,31.5)],sheet_,16)
        for i in range(26):
            a = dice.uniform(0,tau)
            flake((23.6*cos(a),23.6*sin(a),34.5),(0,0,1),(-sin(a),cos(a),0),dice.uniform(.8,4),dice.uniform(.3,.7),dice.choice((steel,dusty,olive)))
# Pale grip of the lever above the guard.
solid([[(x,122+k,z) for x,z in pill(-352,-352,9,13,3,2)] for k in (-12,-10.6,14,16)],salmon)
solid([[(x,y,z) for x,z in pill(-354-(y-138)*.2,-352,4,8,1,2)] for y in (138,186)],iron)

# --- Left: board for fire, brakes, lights and weapons ------------------------------------------------------------------------------------------
with ahead(-1,398,-599,2,radians(10)):
    field_([(3,8),(8,3),(111,3),(111,152),(106,160),(8,160),(3,155)],3,[(9,152),(105,152),(9,10),(60,9),(105,9),(12,118),(44,54),(104,120)],wear=60,kind=stud)
    scratches(4,110,4,158,24,3)
    field_([(115,36),(119,31),(163,31),(167,36),(167,134),(162,140),(120,140),(115,134)],3,[(120.6,37),(161,37),(120.6,113),(162,113)],wear=34)
    push(30,142,lens,4.4,3,7); socket(86,142,4.6); tag(58,148,'ПРИ ПОЖАРЕ\nВКЛЮЧИ\nНАЖМИ',2)
    say(42,130,'ЛЕВ\nЗАКР',2); say(57,130,'ПК',4); say(74,130,'ПРАВ\nЗАКР',2)
    lined([(52,122),(98,122),(98,90),(84,90),(82,86),(52,86)],3.3,.8,coat=shroud)
    for u in (62,86): # Tips of the two switches under it.
        with local(u,106,8), local(0,0,0,1.05,'X'):
            rod((0,0,0),(0,0,13),2,bright,10); rod((0,0,11),(0,0,29),3.4,salmon,14,3.9)
    cover(74,107,'ПК',19,32,3,band=red,size=5,across=True)
    tag(30,121,'АРЗ',2.1); tip(30,107,1,yellow); say(27,90,'ТЯЖЕЛО  ЛЕГКО',2); tag(19,77,'ОПОЗНАВ\nСОД',2); push(39,77,white,4.6,3,8); socket(19,60,3.8)
    tag(62,81,'АВТОМАТ\nТОРМОЗОВ',2); cover(64,60,'АТ',14,31,band=red,size=5)
    tag(87,81,'ОХЛАЖД\nКОЛЕС',2); say(79,69,'АВТ',2); tip(88,66,1,yellow); say(88,53,'ВЫКЛ',2)
    tag(103,81,'УПС\nРУЧН',2); cover(103,59,'УПС',13,31,band=yellow,size=3.6)
    tag(22,46,'ФАРЫ\nУБРАНЫ',2.1); slab(pill(24,28,30,17,2,2),black,4.4,1.4); tip(24,28,1,yellow,z=4.4); say(24,14,'ПОСАД',2); say(41,32,'Р\nУ\nЛ\nЕ\nЖ',2)
    tag(53,42,'АНО',2.1); tip(53,29,1,yellow); say(53,15,'ВЫКЛ',2); tip(69,30,1,teal); tag(68.6,42.6,'ЛЕВОГО',1.9)
    tag(86,43,'ОБОГРЕВ\nПВД ПЕР',1.9); tip(84,23,-1,teal); tag(103,41,'СТЕКОЛ',1.9); tip(100,24,-1,yellow)
    say(141,133,'ПОДГОТ ИЗДЕЛ',2.1)
    for u in (127,141,155):
        tip(u,120,1,caps)
    say(126,102,'ЦЕЛЬ\nМАЛАЯ',2); socket(142,97,4); say(157,102,'ЛЕВЫЙ',2); tip(156,86,0,soft,side=1); tip(126,82,-1 if False else 1,caps); say(141,87,'СРЕД',2); plug(141,76,4.6,6)
    say(155,74,'ПРАВЫЙ',2); say(125,68,'57\nЗЕМЛЯ',2); say(137,62,'СПЕЦСИСТЕМА',2); say(157,65.6,'СБРОС',2); tip(133,50,1,caps); say(133,37,'ВЫКЛ',2); cover(155,46,'С',12,28,band=red,size=4.4,across=True)
# Light blue lines above the board, a loom behind them.
tube(arc([(-388,296,-346),(-420,360,-362),(-446,440,-378),(-452,540,-398),(-448,636,-410)],6),3.6,sky,10)
tube(arc([(-384,290,-352),(-426,360,-376),(-452,440,-396),(-458,540,-414),(-452,636,-430)],6),3.6,sky,10)
bundle([(-392,300,-336),(-430,390,-344),(-440,470,-352),(-440,560,-366),(-436,638,-372)],6,2.6,[rubber,loom,rubber],6)

# --- Right: box with the two electric gauges ---------------------------------------------------------------------------------
with wall(1):
    with local(-238,down(-424),0):
        body = [(-46,-58),(-30,-66),(30,-66),(46,-58),(46,64),(36,70),(-46,70)]
        loft([[(u*k,v*k,h) for u,v in body] for h,k in ((-1,1),(28,1),(30,.985))],black,False)
        chips(ccw(body),30,50,(steel,rim,ivory),1.4); scratches(-44,44,-56,66,26,30)
        z = dial(-2,29,28,30)
        turn = lambda v: -110+.55*v
        ticks(-2,29,z,26.6,[turn(v) for v in range(0,401,50)],5,1.1); ticks(-2,29,z,26.6,[turn(v) for v in range(25,400,50)],3,.6)
        ring_of(-2,29,z,17.4,[(turn(v),v) for v in range(0,401,100)],3.2); say(-2,17,'А',4.4,z)
        pin('AMPS',-2,29,z,22,2.2)
        z = dial(-12,-36,18.6,30,3.4)
        turn = lambda v: -120+8*v
        ticks(-12,-36,z,17.6,[turn(v) for v in range(0,31,5)],4,1); ticks(-12,-36,z,17.6,[turn(v) for v in range(0,31) if v%5],2.4,.5)
        for a in range(int(turn(0)),int(turn(20)),8): # Red outside the range of the net.
            for q in ((a,a+8),):
                b, c = (radians(v) for v in q)
                stroke(-12+18.1*sin(b),-36+18.1*cos(b),-12+18.1*sin(c),-36+18.1*cos(c),z+.06,.9,lens)
        ring_of(-12,-36,z,10.6,[(turn(v),v) for v in (0,10,20,30)],2.7); say(-12,-45.4,'В',3,z)
        pin('VOLTS',-12,-36,z,14.6,1.8)
        for u,v in ((-36,60),(8,64),(-36,-8)):
            plug(u,v,5.4,12,30)
        for u,v in ((38,62),(40,-52),(-38,-54),(12,-60)):
            stud(u,v,3,30)
        tag(26,-8,'ГЕНЕР ЛЕВ',2,30); say(14,-17,'ПРЕОБР',2,30.4); tag(24,-41,'ГЕНЕР ПРАВ',1.9,30); tip(28,-23,-1,yellow,z=30); socket(27,-53,3.8,30)
        block(38,45,34,50,30,36,red,1.4); slotted(41.5,42,2.2,36,seat=False)
    tag(-304,down(-516),'ПОДСВ\nКЛЕММ',2,1,0); tip(-304,down(-534),-1,z=1.4); disk(-304,down(-534),1.4,9,2,plate,16)
    bundle([(-190,down(-398),14),(-180,down(-404),20),(-172,down(-430),16),(-168,down(-470),18)],5,1.5,[loom,twine,loom],3)

# --- Right: the rack of switches behind its wire guards --------------------------------------------------------------------------
T = down(-366) # Upper edge of the rack.
with wall(1):
    base = [(-150,down(-370)),(424,down(-370)),(424,down(-520)),(404,down(-541)),(-96,down(-541)),(-140,down(-520))]
    slab(ccw(base),black,3,4); chips(ccw(base),3,60,(rim,steel,dusty),1.2); scratches(-90,400,down(-540),down(-502),40,3)
    for u in (-84,-20,60,130,226,300,380):
        slotted(u,down(-530),2.8,3)
    for u,v in ((-60,-528),(20,-532),(100,-516),(250,-530),(340,-516)):
        socket(u,down(v),3.4,3,rust if u in (20,340) else None)
    front = [(-160,T-14),(-147,T),(420,T),(420,down(-470)),(398,down(-501)),(-134,down(-501)),(-160,down(-484))]
    field_(front,14,[(-152,T-20),(-60,T-7),(-124,T-8),(120,T-7),(262,T-7),(412,T-8),(412,T-96),(-152,T-106),(300,T-86),(120,T-86),(-74,T-88)],black,150,12,slotted)
    scratches(-156,416,down(-498),T,90,14,(rim,rim,steel,ivory),4)
    for u,word in ((-106,'РАЦИЯ'),(16,'ВЗЛЕТ ПОСАД ОБОРУД'),(97,'НАВИГАЦ'),(178,'ВООРУЖЕНИЕ'),(281,'ОБОГРЕВ'),(362,'ОБОГРЕВ')):
        w = len(word)*3.5+7
        lined(pill(u,T-11,w,9,3,3),14.4,.6); say(u,T-11,word,2.6,14.4)
    upper = [(-118,'ФОРСАЖ\nЛЕВОГО',teal,1),(-95,'ФОРСАЖ\nПРАВОГО',teal,1),(-47,'УПРАВЛ\nШАССИ',caps,1),(-25,'СИГНАЛ\nШАССИ',caps,1),(-3,'ТОРМОЗ\nПАРАШ',caps,1),(19,'УПРАВ\nГИДРОС',None,1),(40,'АГД-1',None,1),(61,'КСИ',None,1),(84,'СБРОС',soft,-1),(105,'АВАР\nСБРОС',soft,-1),(157,'УПРАВЛ\nОГНЕМ',caps,1),(178,'СИГНАЛ\nПОДВЕСК',None,1),(199,'ПУСК\nЛЕВОГО',caps,1),(220,'ПУСК\nПРАВОГО',caps,1),(241,'АВАР\nПУСК',teal,-1),(261,'СБРОС\nСТЕКОЛ',teal,1),(281,'РПС',caps,1),(331,'АРК-10',teal,1),(352,'СТЕКОЛ',teal,1),(374,'РПС',teal,1),(395,'ПВД',teal,1)]
    lower = [(-141,'РСИУ-5',teal,1),(-118.6,'ПРИБОР\nКОНТР',None,1),(-96,'ЗАПУСК',caps,1),(-50,'СИГНАЛ\nУПС',yellow,1),(-30,'ЗАПУСК\nЛЕВОГО',None,1),(-9.6,'ВОЗДУХЕ\nПРАВОГО',yellow,1),(10.4,'УПС',None,1),(30,'НАСОС\nII',teal,1),(49,'УВД\nЛЕВОГО',teal,1),(69,'УВД\nПРАВОГО',teal,1),(90,'НАСОС\nI',teal,1),(142,'ПЕРЕКАЧ\nНАСОС',teal,1),(163,'ПРЕОБ\nРАЗОВ',teal,1),(183,'ТОПЛИ\nВОМЕР',teal,1),(203,'СГО-8\nРЛС',teal,1),(222,'СГО-8\nПИТ',teal,-1),(241,'ПОДСВ\nПРИБ',teal,1),(260,'ЩИТОК',teal,1),(311,'ПУЛЬТ',teal,1),(348,'КАБИНЫ',teal,1)]
    for row,pivot,high in ((upper,T-44,T-26.6),(lower,T-105,T-87.6)):
        for i,(u,word,end,lean) in enumerate(row):
            plank([(u-8.4,pivot-9,14.32),(u+8.4,pivot-9,14.32),(u+8.4,pivot+9,14.32),(u-8.4,pivot+9,14.32)],caps)
            if end is None: # The sleeve is gone, the bare lever stays.
                with local(u,pivot,14):
                    loft([[(a,b,d) for a,b,_ in oval(0,0,0,q,q,6)] for d,q in ((0,5.4),(2,5.4),(2.6,4.8))],steel,False)
                    with local(0,0,2,-lean*.29,'X'):
                        loft([oval(0,0,h,q,q,8) for h,q in ((0,1.6),(9,2),(25,3.2),(27,2.4))],steel)
            else:
                tip(u,pivot,lean,end,z=14)
            tag(u,high,word,1.7,14.1,w=18.4)
            say(u,pivot-12.4,'10А' if i in (8,15) else '5А',1.8,14.42)
    # Bars and wire guards in front of them.
    for v,r,w,u0,u1 in ((T-68,2.6,23,-160,406),(T-77,4.6,21,-156,416),(T-129,2.6,20,-154,392)):
        rod((u0,v,w),(u1,v,w),r,black,14)
        for u in (u0+3,-70,132,300,u1-4):
            block(u-4,u+4,v-6,v+6,13,w+r*.7,black,1.4)
    for u,a,b in ((-133,2,-3),(-107,2,-3),(-60,4,-6),(-36,4,-5),(-14,3,-4),(8,3,-3),(29,2,-3),(50,2,-2),(72,3,-5),(94,3,-7),(128,8,-5),(147,6,-4),(168,5,-3),(189,5,-2),(210,4,-2),(231,4,-1),(251,4,-1),(271,4,-1),(322,2,-9),(342,2,-9),(363,2,-10),(385,2,-11)):
        hoop([(u+a,T-36,14),(u+a,T-37,39),(u+b,T-121,39),(u+b,T-122,14)],1.5)
        for v,d in ((T-36,a),(T-122,b)):
            disk(u+d,v,15,3,1,black,10)
    for _ in range(70): # Bare wire where the paint has gone.
        u, v = dice.choice((-133,-107,-60,-36,-14,8,29,50,72,94,128,147,168,189,210,231,251,271)), dice.uniform(T-112,T-46)
        flake((u+dice.uniform(-1,1),v,40.6),(0,0,1),(0,1,0),dice.uniform(1,5),.5,dice.choice((steel,rim)))
    # Tilted strips with the names of the lower row.
    for u0,u1,words in ((-152,-84,((-141,'РСИУ-5'),(-118.6,'ПРИБОРЫ\nКОНТР'),(-96,'ЗАПУСК'))),(-62,102,((-50,'СИГНАЛ\nУПС'),(-30,'ЗАПУСК\nЛЕВОГО'),(-9.6,'ВОЗДУХЕ\nПРАВОГО'),(10.4,'УПС'),(30,'ПОДКАЧ\nНАСОС II'),(50,'УВД\nЛЕВОГО'),(69.4,'УВД\nПРАВОГО'),(90,'ПОДКАЧ\nНАСОС I'))),(128,272,((142,'ПЕРЕКАЧ\nНАСОС'),(163,'ПРЕОБРА\nЗОВАТ'),(183,'ТОПЛИВО\nМЕР'),(203,'СГО-8\nРЛС'),(222,'АЭР\nПИТ'),(241,'ПОДСВ\nПРИБ'),(260,'ЩИТОК')))):
        with local(0,T-134,23), local(0,0,0,-.62,'X'):
            block(u0,u1,-6.6,6.6,-3,0,plate,1.6,.6); chips(pill((u0+u1)/2,0,u1-u0-1,12.4,1.6,2),0,26,(steel,bright,rim),1.2)
            for u,word in words:
                say(u,0,word,1.9,.3)
    say(262,down(-509),'ОСВЕЩЕНИЕ',2.8,3.4); lined(pill(262,down(-509),40,9,3,3),3.4,.6)
    # Terminal strip.
    block(152,212,down(-528),down(-514),3,12,rust,1.4)
    for i in range(6):
        block(156+i*9.4,158+i*9.4,down(-529),down(-513),12,17,rust,.6,.4); slotted(161.6+i*9.4 if i < 5 else 153.8,down(-521),2.4,12,bronze,False)
    # The box behind the rack.
    with local(462,down(-436),0):
        block(-32,40,-46,40,0,22,shroud,3); block(-24,36,-36,30,22,26,black,3); chips(pill(6,-3,58,64,3,2),26,30,(steel,rim),1.3)
        say(8,6,'ДЗС',5,26.3); say(8,-12,'ВКЛЮЧЕНО',2.4,26.3); block(-30,-18,-6,10,26,34,steel,1.4); rod((-24,-16,30),(-24,20,30),2.4,bronze,10)
# Shield over the middle of the rack, up under the sill.
with wall(1):
    solid([[(u,T+a,w) for a,w in ((2,4),(30,4),(30,22),(6,14))] for u in (30,226)],black)
# The red ball on its flat lever.
with wall(1):
    leaf_ = [(-164,T-8,16),(-168,T-40,19),(-163,T-90,22),(-158,T-140,26),(-157,T-158,30)]
    for a,b in zip(leaf_,leaf_[1:]):
        rod(a,b,2.6,steel,8)
    with local(-157,T-168,33):
        loft([oval(0,0,12*sin(a),max(.4,12*cos(a)),max(.4,12*cos(a)),28) for a in [radians(-88+i*12.5) for i in range(15)]],red)
        for _ in range(16):
            a, b = dice.uniform(0,tau), dice.uniform(-.6,1.5)
            n = Vector((cos(b)*cos(a),cos(b)*sin(a),sin(b)))
            flake(n*12.12,n,(0,0,1),dice.uniform(.5,1.6),.5,dice.choice((dusty,ivory,salmon)))
    for i in range(5): # Wire wound round its neck.
        with local(-157,T-153+i*1.4,29.4), local(0,0,0,tau/4,'X'):
            tube([(5.4*cos(k*tau/12),4.4*sin(k*tau/12),k*.1) for k in range(13)],.6,twine,5)
    tube(arc([(-158,T-152,33),(-140,T-150,42),(-126,T-138,36),(-128,T-128,28)],5),.6,twine,5); tube(arc([(-158,T-154,33),(-142,T-160,40),(-130,T-150,34)],5),.6,twine,5)

# Red hooked handle that locks the canopy.
path = finer([(350,172,-337,8,5),(348,200,-334,10,7),(345,240,-330,13,9),(341,290,-327,16,10),(338,340,-326,17,10.5),(336,374,-326,16,10.5)],3)
def strap(x, y, z, w, h, k=1):
    return [(x+a*w/2*k,y,z+b*h/2*k) for a,b in ((-1,-.7),(-.8,-1),(.8,-1),(1,-.7),(1,.7),(.8,1),(-.8,1),(-1,.7))]
solid([strap(*p) for p in path],red,False)
hook = [Vector(p) for p in finer([(336,372,-325.4),(336.4,383,-327),(337.6,390,-334),(338.6,391,-345),(339.4,388,-356),(340,380,-363),(340.4,371,-364)],3)]
rows = []
for i,p in enumerate(hook):
    d = (hook[min(i+1,len(hook)-1)]-hook[max(i-1,0)]).normalized()
    q, k = d.cross(Vector((1,0,0))).normalized(), 1-.55*i/(len(hook)-1)
    rows.append([p+Vector((a*7.6*k,0,0))+q*b*4.6*k for a,b in ((-1,-.6),(-.7,-1),(.7,-1),(1,-.6),(1,.6),(.7,1),(-.7,1),(-1,.6))])
solid(rows,red,False)
solid([strap(x,y,z-h/2-1.4,w*.5,2.2) for x,y,z,w,h in path[3:14]],red,False)
for _ in range(90): # Its paint is knocked off along every edge.
    i = dice.randrange(len(path)-1)
    k, a, b = dice.random(), dice.choice((-1,1)), dice.choice((-1,1,1))
    x, y, z, w, h = (path[i][j]*(1-k)+path[i+1][j]*k for j in range(5))
    flake((x+a*(w/2*.92),y,z+b*(h/2*.86)),(a,0,b*.8),(0,1,0),dice.uniform(1,7),dice.uniform(.4,1.4),dice.choice((steel,dusty,bright,ivory)))
with aimed((345,176,-338),(-1,0,0)):
    turned(0,0,[(11,-12),(11,1),(9,3),(4,3)],steel,24); bolt(0,0,2.6,4.4,steel)
solid([[(x,y,z) for y,z in ((168,-332),(168,-346),(214,-343),(214,-337))] for x in (340,344)],steel,False)

# --- Right: steep strip with the big switches ------------------------------------------------------------------------------------------
with bank():
    # Blue panel at its front end.
    shape = [(-262,6),(-104,6),(-98,12),(-98,72),(-104,78),(-262,78)]
    field_(shape,3,[(-106,14),(-106,70),(-178,72),(-256,13)],sky,50,kind=slotted); scratches(-258,-104,10,76,30,3,(dusty,steel,shell),4)
    cover(-248,44,'Х-Н',14,40,3,0,.05,band=red,size=4)
    slab(ccw([(-196,46),(-150,46),(-140,36),(-124,36),(-124,70),(-196,70)]),sky,5.6,2.6); chips(ccw([(-196,46),(-150,46),(-140,36),(-124,36),(-124,70),(-196,70)]),5.6,14,(dusty,steel),1)
    tag(-168,66,'ПРЕОБРАЗОВАТЕЛИ',2,5.6); tag(-172,59,'ОСН   РАД',2,5.6); tag(-176,51,'РВУ',2.2,5.6); tag(-134,44,'МРП',2.2,5.6)
    plug(-138,59,6.6,9,5.6); plug(-222,64,7,10); plug(-222,18,7,10); jewel(-226,42,yellow,4.6,3); push(-206,58,yellow,4,3,9)
    for u,v in ((-196,30),(-178,28),(-160,26)):
        tip(u,v,1,teal,z=3)
    tag(-178,12,'X-Н     РВУ',2,3); socket(-116,24,3.6); socket(-148,18,2.8); say(-208,34,'РВУ',2,3.3)
    # The block of eight.
    unit(-54,150,3,83,[(-49,8),(-49,78),(145,8),(145,78),(46,79),(-16,79),(108,79)],4,black,70,3)
    for i,c in enumerate('ВКЛЮЧЕНО'):
        say(-14+i*17.4,74,c,3.6,4.3)
    big = [(-33,'BATT','АККУМ',4.3),(0,None,'АККУМ II\nАЭР ПИТ',1.8),(21,None,'СГО-8ТФ\nРЛС',1.8),(42,None,'СГО-8ТФ\nАЭР ПИТ',1.8),(63,None,'ГЕНЕР ЛЕВ\n=ТОКА',1.7),(84,None,'ГЕНЕР ПРАВ\n=ТОКА',1.7),(105,None,'РУЧНОЙ',1.8),(132,'POWER','ПРЕОБР',4)]
    block(-54,150,3.6,21,4,9,black,2,1.4); chips(pill(48,12.3,202,16,2,2),9,50,(steel,rim,bright),1.3)
    for u,live,word,size in big:
        block(u-7.6,u+7.6,27,64,4,5.4,caps,2,.5)
        slotted(u,60,2.8,5.4,seat=False)
        tip(u,44,1,teal,live,5.4,1.16 if live else 1.06)
        say(u,12.4,word,size,9.35)
    for u in (-53,-15,10.5,31.5,52.5,73.5,94.5,117,149): # Curved fences between them.
        side = [(24,4),(25,20),(30,30),(38,34),(47,32),(58,22),(66,10),(68,4)]
        inner_ = [(31,4),(32,18),(36,25),(41,27),(47,25),(55,17),(61,8),(62,4)]
        for (a,b),(c,d),(e,f),(g,h) in zip(side,side[1:],inner_,inner_[1:]):
            solid([[(x,a,b),(x,c,d),(x,g,h),(x,e,f)] for x in (u-.8,u+.8)],black,False)
    # Its lamp on a little plate of its own.
    unit(156,192,16,74,[(161,21),(187,69)],4,black,14,inset=(5,5)); jewel(174,40,bulb('CONVERTER','4ff0a0','1f7a4c'),6.4,4); say(174,62,'ПРЕОБР',2.5,4.3); say(174,56,'РАБОТА',2,4.3)
    # Recorder, camera and the three black guards.
    shape = [(204,6),(338,6),(338,64),(320,76),(204,76)]
    field_(shape,3,[(209,11),(333,11),(209,71),(330,60),(268,71)],black,50); scratches(208,334,10,70,24,3)
    lined(pill(226,65,34,12,4,3),3.4,.6); say(226,65,'ЗАМОК\nГП ОТКР',2,3.4); socket(219,49,5,3); disk(219,49,7.6,2.6,1.2,rust,10); say(247,54,'САРПП',2.4); say(265,49,'КЗА',2.2)
    tip(245,38,1,teal); tip(264,37,1,yellow); socket(211,28,4,3,rust)
    for u,word in ((285,'М\nРЕЛЕ\nЛЕВ'),(303,'М\nРЕЛЕ\nПРАВ'),(321,'ПТ\n500\nВЫКЛ')):
        cover(u,34,word,14,44,3,0,.05,size=2.3,bare=True)
    # Sensor check, small box with a clip.
    block(346,394,4,84,0,16,black,2); chips(pill(370,44,46,78,2,2),16,30,(steel,rim),1.3); say(367,72,'ПРОВЕР\nКА ДАТ\nЧИКОВ',2.2,16.3)
    block(352,388,40,46,16,21,steel,1.4); block(384,391,30,45.2,16,24,steel,1); slotted(360,43,2.4,21,seat=False)
    for v in (14,27):
        block(353,378,v-4.6,v+4.6,16,18,shroud,2); disk(360,v,20,3.6,2,iron,12); disk(371,v,20,3.6,2,iron,12)
    for u in (-90,-72,-300+4,198):
        slotted(u,12,2.8,0,grey,False)
    for _ in range(120):
        u, v = dice.uniform(-296,396), abs(dice.gauss(0,6))+1
        flake((u,v,.2),(0,0,1),(1,0,0),dice.uniform(.7,4),dice.uniform(.4,1.2),dice.choice((dusty,olive,shell,rim)))
    # Plate that hangs over the block on two knobs.
    with local(24,86,13), local(0,0,0,-.42,'X'):
        slab(pill(0,-6,92,20,4,3),iron,2,2); chips(ccw(pill(0,-6,91,19,4,3)),2,30,(steel,bright),1.1); say(0,-6,'КОНТРОЛЬ СДУ\nСИСТЕМЫ УПС',2.5,2.4)
        for u,word in ((-38,'1'),(38,'2')):
            lined(pill(u,-10,7,7,.6,1),2.4,.5); say(u,-10,word,2.6,2.4)
            turned(u,1,[(6.4,2),(6.4,4),(4,5),(4,9),(6.6,11),(7,17),(6,19),(2,19)],bronze,20); disk(u,1,19.1,3,.4,steel,12)
with wall(1):
    block(-44,112,down(-558),down(-542),0,7,black,2); chips(pill(34,down(-550),154,down(-542)-down(-558)-2,2,2),7,24)
    for u in (-36,34,104):
        slotted(u,down(-550),2.8,7)
bundle([(406,-152,-512),(396,-176,-530),(397,-198,-556),(405,-205,-590),(397,-204,-620),(388,-196,-632)],6,2.8,[loom,rubber,loom],2,4,rubber)
tube(arc([(388,-194,-630),(384,-188,-637),(378,-184,-638)],4),2.2,salmon,8)


# --- Right: top of the console -----------------------------------------------------------------------------------------------------------------
@contextmanager
def fore(u, v):
    """On the right console, with the second axis forward: most words there are read that way."""
    with local(u,v,0,tau/4):
        yield


with deck(1):
    # Slate panel with the table of flight regimes.
    shape = [(-297,287),(-297,404),(-292,408),(-61,408),(-56,403),(-56,306),(-61,301),(-204,301),(-226,287)]
    field_(shape,3,[(-291,293),(-291,402),(-62,402),(-62,307),(-176,402),(-176,306),(-120,356)],slate,80,kind=cross)
    scratches(-294,-60,304,404,90,3,(dusty,rim,ivory),4)
    for _ in range(220): # Dust and specks.
        flake((dice.uniform(-292,-60),dice.uniform(305,403),3.16),(0,0,1),(1,0,0),dice.uniform(.2,.7),dice.uniform(.2,.5),dice.choice((dusty,twine,ivory)))
    with fore(-240,380):
        w, h, z = 47, 92, 3.5
        plank([(-w/2,-h/2,z),(w/2,-h/2,z),(w/2,h/2,z),(-w/2,h/2,z)],sheet_)
        rows = [('РЕЖИМ','θ°','n%'),('НАБОР Нм','+12','100'),('Г.П.','+3÷4','82'),('до2000м','-8','76'),('до1000м','0','82'),('до600м','+1','80'),('до Нбез','+2,5','82'),('до Нбез','+3','82'),('ПОСЛЕ\nДПРС','+2,5÷3','78')]
        step = h/len(rows)
        for i,(a,b,c) in enumerate(rows):
            v = h/2-step*(i+.5)
            say(-9 if i < 3 else -7,v,a,2 if i else 2.4,z+.35,caps); say(8,v,b,2,z+.35,caps); say(18.4,v,c,2.4,z+.35,caps)
            if i:
                stroke(-w/2 if i < 4 else -w/2+6,v+step/2,w/2,v+step/2,z+.32,.35,caps)
        for u,top_ in ((3,h/2),(13.4,h/2),(-w/2+6,h/2-3*step)):
            stroke(u,-h/2,u,top_,z+.32,.35,caps)
        turn_say(-w/2+3,-h/2+3*step,'СНИЖЕНИЕ',2.4,tau/4,z+.35,caps)
        for _ in range(26):
            flake((dice.uniform(-w/2+2,w/2-2),dice.uniform(-h/2+2,h/2-2),z+.16),(0,0,1),(1,dice.uniform(-1,1),0),dice.uniform(.4,2),dice.uniform(.2,.6),dice.choice((twine,cream,dusty)))
    with fore(-149,377):
        slab(pill(0,0,48,48,24,8),black,4.4,1.8); chips(ccw(pill(0,0,47.6,47.6,24,8)),4.4,20,(rim,steel),.8)
        for r in (12.4,17,21.4):
            lined([(r*sin(radians(a)),r*cos(radians(a))) for a in range(-100,101,10)],4.75,.5,False)
        for i in range(17):
            a = radians(-100+i*12.5)
            stroke(17*sin(a),17*cos(a),21.4*sin(a),21.4*cos(a),4.75,.5,engraving)
        for a,word in ((-84,'2'),(-30,'4'),(30,'6'),(84,'8')):
            say(14.6*sin(radians(a)),14.6*cos(radians(a)),word,2.4,4.8)
        ring_say(0,0,'КНОПКИ',14,180,2,4.8,inward=True); ring_say(0,0,'ДПВ АРК',19.4,180,2,4.8,inward=True)
        nut(0,0,4.4,7,16,brass); disk(-14.6,-1,4.95,1.2,.3,lens,8)
    with fore(-259,320):
        nut(0,0,3,6.4,5,brass); rod((0,0,6),(1,5,21),2.2,steel,12,3.4); rod((1,5,21),(1.2,5.6,23),3.4,steel,12,2)
    socket(-266,342,4.6); socket(-232,344,5,3,rust); plug(-186,312,7,9)
    for u,v in ((-211,328),(-209,349)):
        nut(u,v,3,6,9)
    with fore(-160,317):
        solid([[(x,y,z) for x,y in ((-3.4,-19),(3.4,-19),(3.4,0),(-3.4,0))] for z in (6,7.6)],red,False)
        rod((0,0,4),(0,1,26),3.2,yellow,14,3.8)
    with fore(-153,333):
        tip(0,0,-1,yellow)
    slab(ccw([(-134,304),(-86,304),(-77,312),(-77,334),(-84,341),(-120,341),(-134,328)]),slate,4.6,2)
    chips(ccw([(-134,304),(-86,304),(-77,312),(-77,334),(-84,341),(-120,341),(-134,328)]),4.6,22,(rim,steel),1)
    with fore(-102,331):
        tip(0,0,-1,yellow,z=4.6)
    with fore(-102,352):
        tip(0,0,-1,yellow)
    socket(-103,314,5,4.6); socket(-107,367,4.6); socket(-107,385,5.4,3,rust); socket(-150,352,3.4)
    hoop([(-196,298,1),(-196,287,10),(-186,284,15),(-122,284,15),(-112,287,10),(-112,298,1)],2.2,black);
    for u in (-196,-112):
        block(u-5,u+5,293,301,0,3,steel,1.4,.6)
    # Range switch of the radio altimeter.
    with fore(-19,379):
        turned(0,0,[(28,0),(28,2.6),(27,3.6),(12,3.6)],black,56); chips(ccw(pill(0,0,55,55,27.4,8)),3.4,20,(rim,steel),.8)
        for a,word in ((-84,'50'),(-56,'100'),(-26,'150'),(6,'200'),(38,'250'),(70,'300'),(102,'400')):
            ring_say(0,0,word,21.4,a,3,4)
        ring_say(0,0,'ВЫКЛ.К',21.4,-134,2.6,4,inward=True); ring_say(0,0,'МЕТРЫ',22,170,1.8,4,inward=True)
        disk(21*sin(radians(86)),21*cos(radians(86)),4.1,1.4,.3,lens,8)
        pointer(0,0,22,13,z=3.4,h=15)
        for a in (45,135,225,315):
            slotted(34*cos(radians(a)),34*sin(radians(a)),2.8,0,seat=False)
    slab(ccw(pill(-46.6,320,15,42,3,3)),caps,3,3); plug(-46.6,308,6,9); turn_say(-46.6,327,'ЗАПАС\nКОД',2.2); slotted(-46.6,338,2.4,3)
    cover(-29,317,'ЗК',14,40,0,0,.05,rust,sheet_,4)
    # Starter panel.
    unit(-14,64.4,295,336,[(-9,300),(-9,331),(60,300),(60,331)],coat=sky,wear=40,kind=slotted,inset=(5,5))
    with fore(34,315.5):
        tip(0,0,live='START',end=teal,k=1.2)
        tag(0,20,'ЗАПУСК',4.4,3); tag(0,-19.4,'ПРОКРУТКА',2.7,3)
        jewel(0,37.6,bulb('STARTING','ffb03a','8a5424'),5.6,3)
    # Pumps, cannons of the check buttons, fire warning.
    unit(68,182,295,392,[(73,300),(73,387),(177,300),(177,387)],coat=sky,wear=70,kind=slotted,inset=(5,5))
    scratches(70,180,298,390,40,3,(dusty,steel,shell),4)
    tag(92,386,'КОНТРОЛЬ\nНАСОСОВ',2,3);
    for u,name,word in ((104,'PUMP 1','III БАК\nПЕР'),(130,'PUMP 2','I БАК'),(156,'PUMP 3','III БАК\nЗАДН')):
        jewel(u,362,bulb(name,'4ff0a0','14604a'),6.4,3); tag(u+(6 if u == 104 else 0),377,word,2,3)
    for v in (371,345,319):
        push(80,v,white,4.6,3,9)
        solid([[(71,v-11,z),(89,v-11,z),(89,v-9.6,z),(71,v-9.6,z)] for z in (2,15)],sky,False)
    turn_say(92,334,'ПРАВ',2.6); turn_say(92,310,'ЛЕВ',2.6)
    lined([(108,349),(177,349),(177,304),(108,304)],3.35,.7)
    tag(127,344,'КОНТРОЛЬ ИС-5М',2,3.4); tag(155,337,'ПОЖАРН СИГНАЛ',1.9,3.4); tag(121,337,'I КАНАЛ',2,3.4); tag(121,309,'II КАНАЛ',2,3.4); tag(147,309,'II гр',2,3.4); tag(168,328,'I гр',2,3.4)
    tip(122,322,1,teal); tip(146,322,1,teal); socket(98,318,4.6); tag(96,302,'КРЫЛ ПОЛНЫ',1.9,3)
    block(160,174,308,324,3,6,sky,2); slotted(167,316,2.6,6)
    # Code switches between them.
    slab(ccw(pill(38,376,52,24,3,3)),caps,3,3); chips(ccw(pill(38,376,51,23,3,3)),3,14,(rim,steel),.9)
    say(25,383,'КОД ВКЛ\nПЕРЕДАТ',2,3.4); say(51,383,'КОД ВКЛ\nДЕШИФР',2,3.4); say(38,370,'АВТОКОНТРОЛЬ',2.3,3.4)
    socket(20,400,5.4,0); socket(46,400,5.4,0); socket(20,354,6,0,black); socket(36,346,5,0)
    with fore(54,352):
        block(-9,9,-13,10,0,4,black,2); block(-8,8,-2,9,4,14,caps,2); rod((0,-1,4),(0,-12,15),3,cream,12,4)
    # Black panel behind the starter.
    unit(198,328,296,398,[(203,301),(203,393),(323,301),(323,393),(262,301),(262,393)],coat=black,wear=70,inset=(5,5)); scratches(200,326,298,396,50,3)
    for v in (314,331,348,365,382):
        turned(212,v,[(6.4,3.2),(6.2,5),(4.4,5.2),(4,3.6)],bright,18); disk(212,v,3.6,4,.2,shroud,12); turned(212,v,[(2.2,3.7),(1.8,4.4),(.6,4.4)],bronze,10)
    turn_say(224,348,'ГОТОВНОСТЬ',2)
    block(234,262,344,384,3,16,caps,3); chips(pill(248,364,26,38,3,2),16,20,(steel,rim),1.2); block(240,256,352,378,16,18,shroud,2); tip(248,366,1,soft,z=18);
    block(236,262,312,338,3,8,red,2); chips(pill(249,325,24,24,2,2),8,24,(steel,ivory,rim),1.4); tip(249,325,-1,soft,z=8)
    for v in (312,338):
        solid([[(236,v-.8,z),(262,v-.8,z),(262,v+.8,z),(236,v+.8,z)] for z in (8,20)],red,False)
    pointer(296,362,-60,11,marks=((-60,'ОТКЛ'),(0,'1'),(60,'2')),size=2.2); disk(296,336,3.6,1.6,.4,lens,8)
    block(272,320,306,322,3,5,rust,1.4); say(296,314,'ВЫСТРЕЛ\nЗАПРЕЩЕН',2.2,5.35)
    # Behind it, to the end of the console.
    unit(336,396,300,392,wear=34,coat=black); lined(pill(366,346,40,60,3,2),3.35,.6); say(366,368,'ПРЕДОХРАНИТЕЛИ',2,3.4)
    for u in (354,378):
        for v in (326,344):
            plug(u,v,6.4,8)
    for u in (-46,-8,80,150,190,260,330):
        slotted(u,290 if u < 0 else 403,2.4,0,grey,False)
    for _ in range(120):
        u, v = dice.uniform(-50,394), dice.choice((dice.uniform(300,408),299+abs(dice.gauss(0,2))))
        flake((u,v,.2),(0,0,1),(1,dice.uniform(-1,1),0),dice.uniform(.5,2.4),dice.uniform(.3,1.2),dice.choice((olive,dusty,shell,rim)))
with deck(1,LOW): # Lower tray at the back: covers, pipes, looms.
    block(408,470,304,366,0,44,black,4); slotted(416,312,3,44); slotted(462,358,3,44); say(439,335,'БЛОК\nРЕЛЕ',4,44.3)
    block(478,516,316,372,0,26,shell,4)
bundle([(352,-398,-690),(346,-408,-676),(340,-412,-664)],5,2.6,[rubber,loom,rubber],1)

# --- Right: navigation set in the bay at the front ----------------------------------------------------------------------------------------------
with ramp(1), local(-116,376,0,tau/4):
    W, H = 92, 111
    block(-W,W,-H,H,-2,16,black,4,2); chips(pill(0,0,W*2-2,H*2-2,4,2),16,110,(steel,bright,rim,ivory),1.7); scratches(-W,W,-H,H,90,16,(rim,steel,ivory),4.4)
    for u in (-1,1): # Carrying handles.
        hoop([(u*84,-84,15),(u*84,-84,34),(u*84,2,34),(u*84,2,15)],3.2,steel,10)
        for v in (-84,2):
            turned(u*84,v,[(6.6,16),(6.6,18),(4,19)],iron,16)
        for v in (-101,36,101):
            slotted(u*83,v,3.6,16)
    slab(ccw(pill(0,6,146,186,5,4)),plate,18.4,2.6); chips(ccw(pill(0,6,145,185,5,4)),18.4,60,(steel,rim),1.4); scratches(-70,70,-84,96,60,18.4)
    for u in (-66,66):
        for v in (-80,92):
            stud(u,v,3.2,18.4)
    say(0,90,'РСБН',5,18.8); lined(pill(0,90,34,12,2,2),18.75,.6)
    lined(pill(0,62,96,34,3,3),18.75,.7); window('NAVSET',0,62,34,12,18.4,3.6,2); say(-34,62,'КАНАЛ',2.7,18.8); say(35,62,'ГОТОВ',2.4,18.8)
    jewel(-52,82,teal,4.6,18.4,False); jewel(52,82,yellow,4.6,18.4,False); say(-52,72,'АЗИМУТ',2,18.8); say(52,72,'ДАЛЬН',2,18.8)
    for u,word,angle in ((-36,'КАНАЛ НАВИГ',-54),(36,'КАНАЛ ПОСАД',36)):
        lined([(u+22*cos(i*tau/40),19+22*sin(i*tau/40)) for i in range(40)],18.75,.6)
        for i in range(10):
            a = radians(i*36)
            say(u+18.4*sin(a),19+18.4*cos(a),str(i),2.7,18.8)
        pointer(u,19,angle,12.4,z=18.4,h=15); say(u,-7,word,2.3,18.8)
    for u,word in ((-46,'АЗИМУТ'),(0,'ДАЛЬН'),(46,'ГРОМК')):
        knob_(u,-30,8.6,14,u*2,18.4); say(u,-44,word,2.6,18.8)
        for i in range(9):
            a = radians(-120+i*30)
            stroke(u+12*sin(a),-30+12*cos(a),u+14.6*sin(a),-30+14.6*cos(a),18.75,.6,engraving)
    tip(-40,-64,1,yellow,z=18.4); say(-40,-77,'ПОСАДКА',2.6,18.8); tip(0,-64,1,teal,z=18.4); say(0,-77,'ПИТАНИЕ',2.6,18.8); push(40,-64,white,5,18.4,8); say(40,-77,'КОНТР',2.6,18.8)
    slab(ccw(pill(0,-98,60,12,2,2)),steel,17.6,2); say(0,-98,'БЛОК 4   N 0415',2.4,17.95,caps)
    for i in range(7):
        block(-62+i*20.7-7,-62+i*20.7+7,103.4,106,15.4,16.3,shroud,1,.2)
with ramp(1):
    for u in (-226,-6): # Rails it slides on.
        block(u-2.4,u+2.4,284,470,0,9,steel,1);
    for _ in range(40):
        u = dice.uniform(-228,-3)
        flake((u,283.6+abs(dice.gauss(0,.5)),.2),(0,0,1),(1,0,0),dice.uniform(1,7),dice.uniform(.3,.6),dice.choice((olive,dusty)))

# --- Right: cabin lights --------------------------------------------------------------------------------------------------------------------------
with ahead(1,455,-538,0), local(0,0,13), local(0,0,0,.3,'Y'):
    box(0,0,0,110,56,40,black,3)
    unit(-57,57,-29,29,[(-51,-23),(51,-23),(51,23),(-51,23)],3,plate,40,3)
    for u,live,word,size in ((-26,'FLOOD','ПОДСВЕТ\nКАБИНЫ',3.5),(28,'NVG','НОЧЬ',4.4)):
        say(u,18.6 if live == 'FLOOD' else 19,word,size,3.35)
        for i in range(9):
            a = 2.3-i*4.6/8
            stroke(u-sin(a)*12.6,-8+cos(a)*12.6,u-sin(a)*(15 if i%4 else 16.4),-8+cos(a)*(15 if i%4 else 16.4),3.4,.7 if i%4 else 1.1,engraving)
        knob_(u,-8,9.6,15,0,3,live=live)
    say(-43,-21,'ТЕМНО',1.9,3.35); say(-8,-21,'ЯРКО',1.9,3.35); say(13,-21,'ДЕНЬ',1.9,3.35); say(45,-21,'НОЧЬ',1.9,3.35)

# --- The stick ----------------------------------------------------------------------------------------------------------------------------------------
FOOT = (0,342,-760)
# The block it stands on: a riveted blue box with a black flange.
solid([[(x,y,z) for x,y in ((-58-k,274-k),(58+k,274-k),(58+k,412+k),(-58-k,412+k))] for z,k in ((FLOOR,8),(-884,8),(-880,2),(-792,0),(-786,0))],shell,False)
solid([[(*p,z) for p in pill(0,343,122-e*2,144-e*2,14,4)] for z,e in ((-787,0),(-778,0),(-776,2))],black,False)
with local(0,343,-776):
    for i in range(12):
        a = i*tau/12+.26
        bolt(53*cos(a)*(1.03 if abs(cos(a)) > .5 else 1),63*sin(a),0,2.6,steel)
for y,way in ((274,-1),):
    with aimed((0,y,-836),(0,way,0)):
        slab(pill(0,2,88,66,5,3),shell,1.6,1.6)
        for u in (-38,0,38):
            for v in (-25,29):
                rivet(u,v,1.6,2.6)
        for _ in range(60):
            flake((dice.uniform(-54,54),dice.gauss(30,16),1.8 if False else 1.9),(0,0,1),(1,0,0),dice.uniform(.6,4),dice.uniform(.4,1.6),dice.choice((olive,dusty,steel))) if False else None
for s in (-1,1):
    with aimed((s*58.4,343,-836),(s,0,0)):
        for u in (-50,-20,20,50):
            rivet(u,34,0,2.6); rivet(u,-34,.6,2.6)
        for _ in range(40):
            flake((dice.uniform(-62,62),dice.uniform(-30,44),.9),(0,0,1),(1,dice.uniform(-1,1),0),dice.uniform(.6,4),dice.uniform(.4,1.8),dice.choice((olive,dusty,steel)))


def gathered(rows, coat, n=84, middle=(0,0), seed=0):
    """Heavy cloth drawn together: `rows` are (height, radius, depth of its folds). Round folds with sharp
    creases between them, that lean over as they go down, and slack rolls across."""
    out, low = [], rows[0][0]
    for z,r,d in finer(rows,3):
        ring, h = [], z-low+seed*9
        for i in range(n):
            a = i*tau/n
            b = a+.16*sin(h*.09+2*a+seed)+h*.006
            f = .62*abs(sin(4.5*b+.8*sin(a+h*.05)))+.38*abs(sin(7*b-h*.045+seed))
            roll = .5+.5*sin(h*.24+1.6*sin(a+seed)+.7*sin(3*a))
            q = r+d*(f-.55)+d*.34*(roll-.5)
            ring.append((middle[0]+q*cos(a),middle[1]+q*sin(a),z-d*.22*roll))
        out.append(ring)
    solid(out,coat,True)


gathered([(-784,58,0),(-776,58,2),(-766,57,9),(-756,53,12),(-747,47,11),(-740,37,6),(-737,24,1)],canvas,84,(0,342),2)
tube([(59.6*cos(i*tau/40),342+59.6*sin(i*tau/40),-774.6) for i in range(41)],1.8,twine,6)

CROWN, FACE, RISING = Vector((6,-12,480)), (0,-.755,.655), (0,.655,.755)
HOLD = finer([(300,3,-2,17,18),(330,4,-1,17,18.5),(360,3,0,17.5,19.5),(390,0,1,18.5,20.5),(415,-2,2,20.5,21),(435,-3,2,20,20),(456,0,1,18,19)],8) # Height, middle and half sizes of the grip.


def hold(z):
    i = max(0,min(len(HOLD)-2,next((k for k,p in enumerate(HOLD) if p[0] > z),len(HOLD)-1)-1))
    a, b = HOLD[i], HOLD[i+1]
    t = (z-a[0])/(b[0]-a[0])
    return [p*(1-t)+q*t for p,q in zip(a,b)]


def on_grip(z, a, d=0):
    """Place on the grip and its normal; the angle runs from the pilot's side to the right."""
    _, x, y, p, q = hold(z)
    n = Vector((sin(a)/p,-cos(a)/q,0)).normalized()
    return Vector((x+p*sin(a),y-q*cos(a),z))+n*d, n


def head(p):
    x, y, n = p.T
    at = lambda *q: np.array(q,float)
    f = brick(p,(0,2,-20),(26,22,17),11)
    for s_ in (-1,1):
        f = melt(f,bone(p,at(s_*24,14,-60),at(s_*24,14,20),18,18.4),7)
    f = melt(f,bone(p,at(-33,-12,-40),at(-33,-12,20),13.4,13.4),6)
    f = melt(f,melt(bone(p,at(27,-19,-40),at(27,-19,20),11.4,11.4),bone(p,at(36,-9,-40),at(36,-9,20),11.4,11.4),6),6)
    f = carve(f,n+(.0*y),1.6) # Flat toward the pilot,
    f = carve(f,-n-44+.25*y,9) # rounded away behind.
    low = np.maximum(n+3.4,0)*(y < -4)
    f = np.maximum(f,np.minimum(n+3.2,100)*(1/(1+np.exp((y+3.4)*3)))-(1-1/(1+np.exp((y+3.4)*3)))*50)
    f = -melt(-f,bone(p,at(0,30,12),at(0,6,8),9,11),5) # Dip between the two upper ones.
    neck = bone(p,at(0,-10,-24),at(-5,-26,-42),19,19)
    return melt(f,neck,8)


with part('Stick',*FOOT):
    gathered([(18,34,1),(25,43,8),(36,45,12),(50,40,11),(62,33,8),(72,28.8,4),(79,27.4,1),(86,29.6,3.4),(91,27,.6)],canvas,84,(0,0),5)
    tube([(28.2*cos(i*tau/24),28.2*sin(i*tau/24),78+.8*sin(i*tau/24)) for i in range(25)],1.6,twine,6); tube([(28.4*cos(i*tau/24),28.4*sin(i*tau/24),81.4) for i in range(25)],1.6,twine,6)
    loft([oval(0,0,h,q,q,40) for h,q in ((40,25),(214,26))],black)
    turned(0,0,[(26.1,150),(28.4,151),(28.4,166),(26.1,167)],iron,36)
    for i in range(3):
        a = -tau/4+(i-1)*1.1
        with aimed((28.4*cos(a),28.4*sin(a),158.5),(cos(a),sin(a),0)):
            slotted(0,0,3,-.4,steel,False)
    with local(3,-2,0):
        ring = lambda r_, z, cut=0: [(r_*(1-cut*(i%2))*cos(i*tau/96),r_*(1-cut*(i%2))*sin(i*tau/96),z) for i in range(96)]
        loft([ring(27,206),ring(33,212),ring(34.6,214)],black)
        for k in range(6):
            loft([ring(35 if k%2 else 34.2,214+k*3.4,.0),ring(35.2,215.7+k*3.4,.02),ring(35 if not k%2 else 34.2,217.4+k*3.4)],black,False)
        turned(0,0,[(35,234.4),(34,237),(31,238.4),(30,241),(30,262),(30.4,290),(32,310),(33.2,317),(33,320.4),(31.8,322),(30.4,321),(29.4,314),(28,306),(10,304)],black,56)
        for _ in range(150): # Bare edge of the cup, chips on its side.
            a = dice.uniform(0,tau)
            n = Vector((cos(a),sin(a),0))
            if dice.random() < .6:
                h = dice.uniform(318,321.4)
                flake(n*33.3+Vector((0,0,h)),n+Vector((0,0,.9)),(-sin(a),cos(a),0),dice.uniform(1,7),dice.uniform(.5,1.4),dice.choice((bright,steel,ivory)))
            else:
                h = dice.choice((dice.uniform(244,312),dice.uniform(232,236)))
                q = 30.2+max(0,h-290)*.085 if h > 240 else 35
                flake(n*q+Vector((0,0,h)),n,(-sin(a),cos(a),dice.uniform(-.6,.6)),dice.uniform(.6,2.4),dice.uniform(.4,1.3),dice.choice((bright,steel,rim)))
        for i in range(70):
            a = dice.uniform(0,tau); n = Vector((cos(a),sin(a),0))
            flake(n*35.3+Vector((0,0,dice.uniform(215,233))),n,(-sin(a),cos(a),0),dice.uniform(.6,2),.4,dice.choice((rim,steel)))
    # Ribbed grip, brown from hands, with a smooth seam toward the pilot.
    n, rows, plain = 84, [], set()
    peak = lambda i, k: k%3 == 0 and (i+k//3)%3 == 0
    for k in range(103):
        z = min(455,300+k*1.5)
        for i in range(n):
            a = i*tau/n
            if min(abs(a-.35),abs(a-tau-.35)) < .15 or z > 443 or (z > 414 and (a > 4.0 or a < .35)):
                plain.add((i,k))
        rows.append([on_grip(z,i*tau/n,.1 if (i,k) in plain else (1 if peak(i,k) else -.25))[0] for i in range(n)])
    first = len(vertices)
    vertices.extend(frame_() @ p for row in rows for p in row)
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            four = ((i,k),(j,k),(j,k+1),(i,k+1))
            rubbed_ = sum(q in plain for q in four) > 2 or any(peak(*q) and q not in plain for q in four)
            face([first+b_*n+a_ for a_,b_ in four],(black if k > 94 else hide) if rubbed_ else pitted,True)
    for i,c in enumerate('РАЗРЕШЕНИЕ'):
        p, q = on_grip(430-i*1.4,-.95+i*.105,.55)
        with aimed(p,q,(.28,0,1)):
            say(0,0,c,1.9,0,ivory)
    for i,c in enumerate('ЗАХВАТА'):
        p, q = on_grip(422-i*1.4,-.72+i*.105,.55)
        with aimed(p,q,(.28,0,1)):
            say(0,0,c,1.9,0,ivory)
    for _ in range(150):
        z, a = dice.uniform(312,440), dice.gauss(-.2,1)
        p, q = on_grip(z,a,.85)
        flake(p,q,(0,0,1),dice.uniform(.5,1.6),dice.uniform(.3,.8),dice.choice((soft,caps,rim) if z > 400 else (soft,caps,caps,twine)))
    # Head with the buttons.
    with aimed(CROWN,FACE,RISING):
        points = sculpt(head,(-54,-50,-62),(54,40,6),2.2,black)
        for x_,y_,r_,front,a0,a1,least in ((-24,14,18.4,0,28,200,.5),(24,14,18.4,0,152,-20,.5),(-33,-12,13.4,-3.2,150,305,.1),(32,-14.6,16.4,-3.2,42,-128,.2)):
            bare(head,x_,y_,r_,front,a0,a1,least)
        for k in dice.sample([k for k in range(len(points)) if points[k][2] > -14],110): # Small knocks.
            w = Vector(slope_of(head,points[k][None])[0])
            flake(onto(head,points[k],.16),w,(1,dice.uniform(-1,1),0),dice.uniform(.3,1.3),dice.uniform(.2,.5),dice.choice((steel,rim,rim)))
        for s_,turn_ in ((-1,-.14),(1,.42)): # Two four-way switches under round caps.
            with local(s_*24,14,0):
                turned(0,0,[(15.6,-.4),(15.6,1.4),(14.6,2.4),(12.6,2.4),(12,1.2),(0,1.2)],soft,36)
                for i in range(18):
                    a = dice.uniform(0,tau)
                    flake((15*cos(a),15*sin(a),2.2),(cos(a),sin(a),1),(-sin(a),cos(a),0),dice.uniform(.6,3),.5,dice.choice((steel,bright)))
                with local(0,0,1,-turn_):
                    outline = rounded([(-9,9),(-9,-6),(-6,-22),(6,-22),(9,-6),(9,9)],7,4)
                    loft([[(u*k,v*k,h) for u,v in outline] for h,k in ((0,1),(5,.97),(6.2,.88))],black,False)
                    chips([(u*.9,v*.9) for u,v in outline],6.2,16,(steel,bright),.9)
                    turned(0,0,[(6.4,6.2),(6,7.4),(4,7.6)],iron,20); disk(0,0,8.4,3.2,2,bright,12); stroke(-2,0,2,0,8.55,.7,shroud); stroke(0,-2,0,2,8.55,.7,shroud)
                    stroke(-3,-17,3,-18.4,6.4,1,shroud)
        with local(-33,-12,-3): # Round button in a collar.
            turned(0,0,[(11.4,-.6),(11.4,5),(10,7),(7.6,7),(7,4)],black,32); loft([oval(0,0,h,q,q,24) for h,q in ((3,6.8),(8.4,6.6),(9.6,5.4))],soft)
            for q in (5,3.4,1.8):
                turned(0,0,[(q,9.7),(q-.4,10.2),(q-.8,9.7)],bright,20)
        with local(32,-14.6,-3), local(0,0,0,-.72): # Rocker on the right.
            loft([[(u,v,h) for u,v in pill(0,0,14*k,27*k,7*k,5)] for h,k in ((-1,1),(4,.98),(5.4,.86))],soft); disk(0,6,6.6,3.4,2,iron,14); stroke(-2,6,2,6,6.8,.7,bright); disk(0,-6.6,5.9,4.4,1,black,18); stroke(-3,-8,3,-5,6.1,.9,rim)
        # Trimmer wheel, its ribs polished.
        loft([oval(0,-7,h,q,q,32) for h,q in ((-3,14.4),(1,14),(6,11),(8,6))],soft)
        rows, k_ = [], 26
        for i in range(k_+1):
            a = radians(-66+i*132/k_)
            q = 14.4-(1.1 if i%2 else 0)
            rows.append([(x_,-7+q*sin(a),-3+q*cos(a)) for x_ in (-6.4,6.4)])
        for p,q in zip(rows,rows[1:]):
            quad([*p,*q[::-1]],bright,(0,0,1))
        for s_ in (-1,1):
            plank([(s_*6.4,-7+13*sin(radians(-66+i*132/8)),-3+13*cos(radians(-66+i*132/8))) for i in range(9)][::s_],steel)
        say(0,-26.4,'КАБРИР',2.4,-2.2,white)
        slotted(-15,-13,2.6,-3.2,steel,False)
    # Lock lever by the thumb: two ears, a serrated piece between them.
    with local(-20,-15,437), local(0,0,0,-.5), local(0,0,0,.35,'Y'):
        for x in (-8.4,8.4):
            solid([[(x+d,y,z) for y,z in ((-9,-9),(8,-8),(12,6),(2,11),(-8,5))] for d in (-1.1,1.1)],black,False)
        about = lambda r_, i: (r_*cos(i*tau/32),2+r_*sin(i*tau/32))
        solid([[(x,*about(9-(1 if i%2 else 0),i)) for i in range(32)] for x in (-6.4,6.4)],iron,False)
        rod((-13,-5,-4),(12,-5,-4),2.6,steel,14); rod((-13.4,-5,-4),(-13,-5,-4),1.3,shroud,10)
        solid([[(x,y,z) for y,z in ((-11,-9),(-6,-10),(-4,-1),(-9,1))] for x in (-6.8,6.8)],soft,False); solid([[(x,y,z) for y,z in ((-3,-9.4),(4,-10),(4,-6),(-3,-5))] for x in (-6,6)],cream,False)
        solid([[(x,y,z) for y,z in ((-7,-15),(10,-15),(12,-8),(-9,-8.6))] for x in (-10.4,10.4)],black,False)
        for _ in range(26):
            i = dice.randrange(32)
            y, z = about(9.2,i)
            flake((dice.uniform(-6,6),y,z),(0,y-2,z),(1,0,0),dice.uniform(1,5),.4,bright)
    # Long lever of the wheel brakes on the left, and the trigger ahead.
    path = finer([(-41,16,446),(-42,18,440),(-39,20,420),(-35,19,380),(-32,16,320),(-33,12,262),(-31,9,232)],4)
    pts = [Vector(p) for p in path]
    rows = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        across = Vector((.8,-.6,0)); across = (across-d*across.dot(d)).normalized(); q = d.cross(across)
        w = 6.4 if i else 3
        rows.append([p+across*a*w+q*b*1.6 for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
    solid(rows,black,False)
    for _ in range(40):
        i = dice.randrange(1,len(rows)-1)
        a, b = dice.choice(((0,3),(1,2)))
        flake((rows[i][a]+rows[i][b])/2+Vector((0,-.3,0)),(-.6,-.8,0) if a else (-.8,-.6,.2),(0,0,1),dice.uniform(1,4),.5,dice.choice((steel,rim)))
    rod((-31,9,236),(-20,4,228),4,iron,14); solid([[(x,y,z) for y,z in ((22,424),(33,414),(36,396),(33,384),(30,388),(31,400),(28,410),(20,416))] for x in (-5,9)],black,False)
    # Lead that comes out of the collar and runs down the tube.
    tube(arc([(24,16,216),(30,18,206),(29,14,180),(27,12,120),(26,10,84)],5),3,rubber,10)

# --- What nobody can see, and the file -------------------------------------------------------------------------------------
def drop_unseen(reach_=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing; only the stick, which
    leans by a few degrees, loses what it hides itself."""
    places = lambda k: [Vector((x*k,y*k,z*k)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole, own = set(), set()
    for title,_,first,end in moving:
        (own if title == 'Stick' else whole).update(range(first,end))
    opaque = lambda i: surfaces[i][0] not in (ink,clear)
    fixed = BVHTree.FromPolygons(vertices,[f for i,f in enumerate(faces) if i not in whole and i not in own and opaque(i)])
    stick = BVHTree.FromPolygons(vertices,[faces[i] for i in sorted(own) if opaque(i)])

    def shown(ids, tree, eyes):
        pts = [vertices[v] for v in ids]
        n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
        area = n.length
        if area < 1e-9:
            return False
        if area > keep*2:
            return True
        n /= area
        middle = sum(pts,Vector())/len(pts)
        facing = [e for e in eyes if n.dot((e-middle).normalized()) > -.06]
        if facing and max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36:
            return True # Too long to judge by a few points.
        spots = [middle+n*.05]+[middle.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]
        return any(tree.ray_cast(e,(spot-e).normalized(),(spot-e).length-.12)[0] is None for spot in spots for e in facing)

    near, far = places(1), places(1.5)
    kept = [i for i,ids in enumerate(faces) if i in whole or (shown(ids,stick,far) if i in own else shown(ids,fixed,near))]
    place_ = {i:k for k,i in enumerate(kept)}
    used = sorted({v for i in kept for v in faces[i]})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in faces[i]) for i in kept]
    surfaces[:] = [surfaces[i] for i in kept]
    moving[:] = [(title,pivot,bisect_left(kept,first),bisect_left(kept,end)) for title,pivot,first,end in moving]
    lettering._cards[:] = [(place_[i],key_) for i,key_ in lettering._cards if i in place_]


def baked(mesh, *rest):
    """The game paints every surface by its name, so nothing here needs a picture. The corners share one point
    of the sheet, and with it their vertices; only the live windows keep a square of their own."""
    windows = {i for title,_,first,end in moving if title.startswith('Screen') for i in range(first,end)}
    layer = mesh.uv_layers.new(name='Surface').data
    for poly in mesh.polygons:
        for i,corner in zip(poly.loop_indices,((0,0),(1,0),(1,1),(0,1)) if poly.index in windows else [(.5,.5)]*len(poly.vertices)):
            layer[i].uv = corner


tray_kit.bake = baked
print('# drawn:',sum(len(ids)-2 for ids in faces))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Flagon side consoles', str(Path(__file__).with_suffix('.glb')), 'Flagon', lit=True)

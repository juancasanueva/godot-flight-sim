"""Mirage 2000 sides: the grey consoles with their upright boards, the black units on them, the ribbed
throttle and its quadrant, the gear handle, the walls beside the feet and the centre stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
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
plain_say = say


def say(x, y, title, size=3.3, z=3.3, mat=ink):
    """Words a little larger than the kit draws them: these consoles are read from far above."""
    plain_say(x,y,title,size*1.12,z,mat)


for coat,rgb in [(shell,'66707b'),(plate,'34363a'),(rail,'3a3d40'),(rim,'666c70'),(ivory,'8b8f92'),(grip,'323437'),(rubber,'2b2d2f'),(red,'b8382a'),(nickel,'b9bcbe'),(safety,'cf9a1e'),(ink,'dfe1dc')]:
    recolor(coat,rgb)
steel = paint('Brushed steel', '83878a', .5, .4)
bright = paint('Machined edges', 'a3a7a9', .5, .36)
shroud = paint('Shroud', '151617', .02, .95, .02)
engraving = paint('Engraving', 'dadcd8', .0, .6)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
dial_ = paint('Instrument dial', '1a1b1c', .0, .7)
unit_ = paint('Unit frame', '5c6671', .16, .62) # Separate grey panels.
dark = paint('Inner wall', '3a3e43', .1, .7)
deep = paint('Side panels', '454d56', .12, .7) # The lower half of the footwell.
black = paint('Powder coat', '303235', .1, .5)
soft = paint('Bakelite', '3b3d40', .04, .5)
caps = paint('Legend caps', '2c2e30', .0, .5)
graphite = paint('Parkerized', '4a4c4f', .22, .42)
dusty = paint('Seat castings', '63686c', .25, .5)
cover = paint('Instrument rubber', 'b85a40', .0, .5) # Ribbed sleeve of the throttle.
arm_ = paint('Cadmium', 'b4573e', .08, .5)
ball_ = paint('Vermilion wheels', '7a211d', .05, .36)
orange = paint('Orange band', 'c8602c', .0, .5)
yellow = paint('Yellow tags', 'd0a62c', .0, .5)
canvas = paint('Canvas seal', '2c2e31', .0, .95)
hide = paint('Padding', '3d3c3a', .0, .7)
twine = paint('Trim', '8c8468', .0, .9)
loom = paint('Braided sleeve', '3a3c3f', .0, .9)
brass = paint('Brass', 'a98a4a', .5, .4)
white = paint('White keys', 'c9cac4', .0, .5)
lens = paint('Scale red', 'a83420', .0, .3)
green = paint('Arc green', '2c7a4a', .0, .35)
cyan = paint('Scale blue', '2fa39a', .0, .4)
pale = paint('Glass edge', 'a9bfae', .0, .25)
tin = paint('Olive drab', '625e55', .08, .6)
blue = paint('Navy enamel', '1c2c52', .0, .4)

# Only the flat sheets and units keep the grain of the kit: it lays every steep polygon on a place of its own,
# which splits all corners of round parts.
viper_finish.COATINGS -= {'Parkerized', 'Powder coat', 'Bakelite', 'Seat castings', 'Machined edges', 'Instrument rubber', 'Knobs', 'Guards', 'Rescue'}

INNER, OUTER, WALL = 260, 412, 406 # Edge of the consoles, their far side behind the wall, face for fittings.
BACK, NOSE, FLOOR = -460, 1004, -955
DECK, FLAT = -692, 380 # Height of the deck, and where it starts to rise to the board.
TOE, SILL = (532,-658), 129.3 # Foot of a board and its height along its slope.
LEAN = radians(18)
RISE = atan2(34,152)
SKIN = 16
CUT = ((260,87),(320,128)) # The inboard corner of a board is cut away between these.
dice = Random(2000)


def height(y):
    return DECK if y < FLAT else DECK+(y-FLAT)*34/152


# --- Shapes --------------------------------------------------------------------------------------------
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


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep_, coat, wall=None, low=6):
    """Frame around an opening, its edges broken."""
    lay = lambda o, d: [(*p,d) for p in o]
    n = 4 if min(w,h) > 40 else 2
    o, i = pill(x,y,w,h,r,n), pill(x1,y1,w1,h1,r1,n)
    rows_([lay(o,z-low),lay(o,z-1),lay(pill(x,y,w-2,h-2,max(r-1,.4),n),z),lay(pill(x1,y1,w1+1.4,h1+1.4,r1+.7,n),z),lay(i,z-.7)],coat)
    rows_([lay(i,z-.7),lay(i,z-deep_)],coat if wall is None else wall)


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


def cushion(outline, z0, z1, r, coat, steps=4):
    """Block with a broad roll round its top."""
    outline = ccw(outline)
    n = len(outline)
    ways = []
    for i in range(n):
        d = (Vector(outline[(i+1)%n])-Vector(outline[i-1])).normalized()
        ways.append(Vector((-d.y,d.x)))
    rows = [[(*p,z0) for p in outline]]
    for k in range(steps+1):
        t = k*tau/4/steps
        rows.append([(p[0]+w.x*r*(1-cos(t)),p[1]+w.y*r*(1-cos(t)),z1-r+r*sin(t)) for p,w in zip(outline,ways)])
    loft(rows,coat)


def swage(x, y, long, angle=0, r=11, h=5, coat=None, n=7):
    """Long bead pressed out of a sheet to stiffen it."""
    with local(x,y,0,angle):
        first = len(vertices)
        us = [-long/2+r*(1-cos(i*tau/4/5)) for i in range(6)]
        us = us+[0]+[-u for u in us[::-1]]
        for u in us:
            over = max(0,abs(u)-(long/2-r))/r
            wide = max(.02,(1-over*over))**.5
            for j in range(n):
                t = -1+2*j/(n-1)
                vertices.append(frame_() @ Vector((u,t*r*wide,h*wide*cos(t*tau/4)**.7 if abs(t) < 1 else -.4)))
        for i in range(len(us)-1):
            for j in range(n-1):
                a = first+i*n+j
                face((a,a+n,a+n+1,a+1),deep if coat is None else coat,True)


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


@contextmanager
def board():
    """The upright board: x is absolute, y runs up from its foot."""
    with local(0,*TOE), local(0,0,0,tau/4-LEAN,'X'):
        yield


@contextmanager
def slope():
    """The part of the deck that rises to the board: x is absolute, y runs forward from its lower end."""
    with local(0,FLAT,DECK), local(0,0,0,RISE,'X'):
        yield


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


@contextmanager
def inboard(s, y=0, z=0, x=INNER):
    """Frame on an upright sheet beside the legs or on a wall; its third axis points at the pilot. A place
    `y` forward lies at -s*y along its first axis."""
    with local(s*x,y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


def flake(p, n, u, a, b, coat):
    """Small irregular spot where the paint came off; `u` is the way the scuff runs."""
    p, n = Vector(p), Vector(n).normalized()
    u = Vector(u); u = (u-n*u.dot(n)).normalized()
    v = n.cross(u)
    ring = []
    for i in range(6):
        t, k = i*tau/6+dice.uniform(-.3,.3), dice.uniform(.55,1.15)
        ring.append(p+u*a*k*cos(t)+v*b*k*sin(t))
    plank(ring,coat)


def chips(points, z, n, coat=None, wide=.8):
    """Bare metal along the corners of a panel, in short uneven pieces."""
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
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.09,dice.uniform(.18,wide*.8),coat or dice.choice((steel,rim,rim,dusty)))


def scratches(x0, x1, y0, y1, n, z=0, coat=None, long_=3.6):
    """Hairlines of buckles and sleeves."""
    for _ in range(n):
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.gauss(0,.5)+dice.choice((0,0,1.2)), dice.uniform(1,long_)**2
        stroke(x,y,min(x1-2,x+long*cos(a)),min(y1-2,y+long*sin(a)),z+.07,dice.uniform(.1,.24),coat or dice.choice((rim,steel,dusty)))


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


def corrugated(points, r, coat, pitch=5, n=16):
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
        v, q = d.cross(u), r*(1 if i%2 else .84)
        rows.append([p+(u*cos(k*tau/n)+v*sin(k*tau/n))*q for k in range(n)])
    loft(rows,coat)


def banded(points, r, step, coats, n=14):
    """Hose in bands of two colours."""
    run, at, band = [Vector(points[0])], 0, 0
    for a,b in zip(points,points[1:]):
        a, b = Vector(a), Vector(b)
        long, k = (b-a).length, 0
        while at+long-k >= step:
            k += step-at
            run.append(a.lerp(b,k/long))
            tube(run,r,coats[band%2],n)
            run, at, band = [run[-1]], 0, band+1
        at += long-k
        if (b-run[-1]).length > .5:
            run.append(b)
    if len(run) > 1:
        tube(run,r,coats[band%2],n)


# --- Moulded bodies: the zero of a field of distances ---------------------------------------------------------
def ell(p, c, r):
    q, r = p-np.array(c,float), np.array(r,float)
    k = np.linalg.norm(q/r,axis=1)
    return k*(k-1)/np.maximum(np.linalg.norm(q/r**2,axis=1),1e-9)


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


def land(field, a, way):
    """Where a ray from outside meets the body, and the direction the surface looks there."""
    p, way = np.array(a,float), np.array(way,float)
    way = way/np.linalg.norm(way)
    for _ in range(80):
        p = p+way*max(-2,min(6,field(p[None])[0]*.8))
    return Vector(p), Vector(slope_of(field,p[None])[0])


def rubbed(field, points, count, coats, size=2, low=.012):
    """Spots worn pale where the body bends most and hands touch it."""
    bend = sum(field(points+d)+field(points-d) for d in np.eye(3)*3)-6*field(points)
    ways = slope_of(field,points)
    chosen = [i for i in np.argsort(-bend)[:len(bend)//6] if bend[i]/9 > low and ways[i][2] > -.3]
    for _ in range(count if chosen else 0):
        i = dice.choice(chosen)
        n = Vector(ways[i])
        p = Vector(points[i])+Vector([dice.uniform(-1.5,1.5) for _ in range(3)])
        p -= n*(float(field(np.array(p)[None])[0])-.12)
        flake(p,n,Vector([dice.uniform(-1,1) for _ in range(3)]),dice.uniform(.4,size),dice.uniform(.2,.7),dice.choice(coats))


# --- Panels and their fasteners -----------------------------------------------------------------------------
def slotted(x, y, r=3.4, z=3, coat=None):
    """Screw with a worn slot."""
    turned(x,y,[(r*1.34,z+.08),(r*.98,z+.1)],shroud,12)
    loft([oval(x,y,d,q,q,12) for d,q in ((z,r),(z+.8,r),(z+1.4,r*.8))],steel if coat is None else coat)
    with local(x,y,z+1.5,(x*.7+y*1.3)):
        stroke(-r*.66,0,r*.66,0,0,.9,shroud)


def cross(x, y, r=2, z=3, coat=None):
    """Small cross-head screw."""
    loft([oval(x,y,z+d,q,q,10) for d,q in ((0,r),(.6,r),(1,r*.7))],steel if coat is None else coat)
    with local(x,y,z+1.08,x*.9+y):
        stroke(-r*.55,0,r*.55,0,0,r*.28,shroud); stroke(0,-r*.55,0,r*.55,0,r*.28,shroud)


def dzus(x, y, r=4.6, z=3):
    """Domed dark fastener of the units, its slot rubbed bright."""
    turned(x,y,[(r+1.5,z+.1),(r-.2,z+.8)],shroud,14)
    loft([oval(x,y,z+d,q,q,14) for d,q in ((0,r),(2.5,r),(3.7,r*.74),(4,r*.4))],graphite)
    with local(x,y,z+4.06,(x*.37+y*.91)):
        stroke(-r*.36,0,r*.36,0,0,1,shroud)
    a = (x+y)%tau
    stroke(x+r*.72*cos(a),y+r*.72*sin(a),x+r*.72*cos(a+.6),y+r*.72*sin(a+.6),z+3.75,.4,rim)


def bolt(x, y, z=0, r=4.4, coat=None):
    """Hexagon bolt on its washer."""
    loft([oval(x,y,z+d,q,q,16) for d,q in ((0,r*1.42),(.9,r*1.42),(1.1,r*1.3))],dusty)
    with local(x,y,0,(x*.7+y*.3)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((1,r),(3.4,r),(4.2,r*.86))],steel if coat is None else coat,False)


def field_(points, z=3, holds=(), coat=None, wear=36, thick=6):
    """Enamelled plate of a convex outline on a dark seam, its corners rubbed bare."""
    points = ccw(points)
    middle = sum((Vector(p) for p in points),Vector((0,0)))/len(points)
    out = [tuple(Vector(p)+(Vector(p)-middle).normalized()*1.7) for p in points]
    inside = [tuple(Vector(p)-(Vector(p)-middle).normalized()*3) for p in points]
    rows_([[(*p,z-1.8) for p in out],[(*p,z-1.8) for p in inside]],shroud)
    slab(points,plate if coat is None else coat,z,thick)
    chips(points,z,wear)
    for x,y in holds:
        dzus(x,y,z=z)


def unit(x0, x1, y0, y1, holds=None, z=3, coat=None, wear=30, r=2.4, inset=(6.4,7), scratch=1):
    """Rectangular unit, a fastener in each corner or at the given places."""
    x0, x1 = min(x0,x1), max(x0,x1)
    x, y, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2-inset[0], (y1-y0)/2-inset[1]
    field_(pill(x,y,x1-x0,y1-y0,r,2),z,[(x+i*a,y+j*b) for i in (-1,1) for j in (-1,1)] if holds is None else holds,coat,wear)
    scratches(x0,x1,y0,y1,round((x1-x0)*(y1-y0)/700*scratch),z)


def lined(points, z=3.3, w=.7, closed=True, coat=None):
    """Thin line round a group."""
    for a,b in zip(points,points[1:]+(points[:1] if closed else [])):
        if hypot(b[0]-a[0],b[1]-a[1]) > .05:
            stroke(*a,*b,z,w,engraving if coat is None else coat)


def turn_say(x, y, title, size, angle=tau/4, z=3.3, mat=ink):
    with local(x,y,0,angle):
        say(0,0,title,size,z,mat)


def window(name, x, y, w, h, z=3, edge=2.4, low=1.4):
    """Live face behind a raised black border."""
    outer, inner_ = pill(x,y,w+edge*2,h+edge*2,2.4,3), pill(x,y,w+.3,h+.3,.6,3)
    lay = lambda pts, d: [(*p,d) for p in pts]
    rows_([lay(outer,z),lay(outer,z+low+.5),lay(pill(x,y,w+edge*2-1.2,h+edge*2-1.2,2,3),z+low+1.2),lay(pill(x,y,w+1.4,h+1.4,1,3),z+low+1),lay(inner_,z+.5)],black)
    chips(pill(x,y,w+edge*2-1,h+edge*2-1,2,3),z+low+1.2,14)
    screen(name,x,y,z+.7,w,h,shroud)


def digits(x, y, word, w=5, h=7, z=3, ink_=None, size=.6):
    """Numbers on drums behind an opening."""
    opened(x,y,len(word)*w+5,h+5,1.4,x,y,len(word)*w+.6,h+.6,.6,z+1.6,2.4,black,shroud,1.8)
    box(x,y,z+.5,len(word)*w,h,.4,caps)
    for i,c in enumerate(word):
        u = x+(i-(len(word)-1)/2)*w
        say(u,y,c,h*size,z+.75,ink if ink_ is None else ink_)
        if i:
            stroke(u-w/2,y-h/2,u-w/2,y+h/2,z+.72,.35,shroud)


# --- Controls ----------------------------------------------------------------------------------------------------------
def tog(x, y, lean=1, live=None, k=1, z=3, tip=None, ring=False):
    """Switch with a moulded tip in a steel nut; `ring` paints a white ring on its end."""
    turned(x,y,[(8.2*k,z+.1),(8*k,z+.7),(7*k,z+.8)],shroud,18)
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q*k,q*k,6)] for d,q in ((0,6.6),(1.8,6.6),(2.4,5.8))],steel,False)
    turned(x,y,[(5*k,z+2.2),(5*k,z+3.8),(4.2*k,z+4.4),(3.2*k,z+3.6)],bright,18)
    disk(x,y,z+3.2,3.8*k,.6,shroud,14)
    tip = caps if tip is None else tip
    def lever_():
        loft([oval(0,0,h*k,q*k,q*k,10) for h,q in ((0,1.8),(8,2),(8.6,2.4))],bright)
        loft([oval(0,0,h*k,q*k,q*k,16) for h,q in ((8,2.4),(10,2.9),(17,4.1),(20,4.1),(21.4,3.4),(21.8,2.4))],tip)
        if ring:
            turned(0,0,[(3.1*k,21.7*k),(2.9*k,22.1*k),(1.5*k,22.1*k),(1.3*k,21.7*k)],white,18)
        else:
            disk(0,0,21.95*k,1.2*k,.2,white,10)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.29,'X'):
            lever_()


def paddle(x, y, lean=0, side=0, z=3):
    """Rotary with a tall ribbed blade and a white line along its top."""
    turned(x,y,[(8.6,z+.1),(8.2,z+.8),(7.4,z+.9)],shroud,20)
    turned(x,y,[(7.4,z),(7.2,z+2.6),(6,z+3.4),(4.4,z+2.6)],dusty,20); disk(x,y,z+2.4,5,.6,shroud,16)
    with local(x,y,z+2,-side):
        prism([(-3.2,0),(3.2,0),(3.6,10),(3,17),(2,18),(-2,18),(-3,17),(-3.6,10)],-3.4,3.4,caps,.7)
        for i in range(4):
            box(0,-3.5,6+i*3.2,6,.8,1.2,soft)
        stroke(0,-1.8,0,1.8,18.12,1.6,ink)


def pointer(x, y, angle=0, r=9, live=None, z=3, marks=(), size=2.1, coat=None, h=13, far=5.4):
    """Round knob crossed by a pointed bar with a white line; `marks` are (degrees, word)."""
    coat = black if coat is None else coat
    for a_,word in marks:
        a = radians(a_)
        stroke(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.2),y+cos(a)*(r+4.2),z+.3,.7,engraving)
        if word:
            say(x+sin(a)*(r+far+len(word)*size*.42),y+cos(a)*(r+far+size*.6),word,size,z+.3)
    turned(x,y,[(r+1.8,z+.1),(r+1.6,z+.8),(r+.6,z+.9)],shroud,26)
    def body():
        rows = []
        for d,k,cut in ((0,1,.0),(.6,1,.06),(4.2,1,.06),(4.8,.94,.0),(5.2,.84,.0)):
            rows.append([(r*k*(1-cut*(i%2))*cos(i*tau/44),r*k*(1-cut*(i%2))*sin(i*tau/44),d) for i in range(44)])
        loft(rows,coat)
        w = r*.34
        pts = [(-w,-r*.9),(w,-r*.9),(w*1.1,r*.45),(w*.3,r*1.06),(-w*.3,r*1.06),(-w*1.1,r*.45)]
        loft([[(u*k,v*e,d) for u,v in pts] for d,k,e in ((4.2,1.12,1),(h,1,.98),(h+1.3,.74,.93))],coat,False)
        stroke(0,-r*.05,0,r*.9,h+1.42,1.3,ink)
        stroke(0,r*.86,0,r*1.0,5.4,1.2,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-radians(angle)):
            body()


def knob_(x, y, r=5, tall=11, angle=0, z=3, coat=None, line=True, cap=None):
    """Knurled knob with a white line."""
    turned(x,y,[(r+2.4,z+.1),(r+2.2,z+1),(r+.6,z+1.2)],shroud,22)
    rows = []
    for d,k,cut in ((.6,1,.1),(tall-1,.93,.1),(tall,.8,.02)):
        rows.append([(x+r*k*(1-cut*(i%2))*cos(i*tau/28),y+r*k*(1-cut*(i%2))*sin(i*tau/28),z+d) for i in range(28)])
    loft(rows,black if coat is None else coat)
    if cap is not None:
        loft([oval(x,y,z+tall+d,q,q,20) for d,q in ((-.5,r*.74),(.6,r*.72),(1,r*.5))],cap)
    if line:
        a = radians(angle)
        stroke(x+sin(a)*r*.05,y+cos(a)*r*.05,x+sin(a)*r*.72,y+cos(a)*r*.72,z+tall+(1.12 if cap is not None else .1),1,ink)


def star(x, y, r=12, tall=15, angle=0, z=3, n=5, live=None, coat=None):
    """Knob with deep lobes for a gloved hand."""
    turned(x,y,[(r*.8,z+.1),(r*.78,z+1),(r*.6,z+1.2)],shroud,24)
    coat = soft if coat is None else coat
    def body():
        rows = []
        for d,k,q in ((1,.62,0),(4,.66,0),(5,.90,1),(6,1,1),(tall-2,1,1),(tall-.6,.94,1),(tall,.84,1)):
            rows.append([(r*k*(1-.17*q*max(0,cos(n*t))**2)*sin(t),r*k*(1-.17*q*max(0,cos(n*t))**2)*cos(t),d) for t in [-i*tau/60 for i in range(60)]])
        loft(rows,coat)
        turned(0,0,[(r*.5,tall),(r*.48,tall+.7),(r*.3,tall+.8),(r*.26,tall-.4),(.4,tall-.5)],caps,24)
        a = tau/n/2
        for i in (0,1): # Two white bars on one lobe.
            t = a+(i-.5)*.3
            stroke(sin(t)*r*.66,cos(t)*r*.66,sin(t)*r*.9,cos(t)*r*.9,tall+.1,1.3,ink)
    if live:
        with part('Switch '+live,x,y,z):
            body()
    else:
        with local(x,y,z,-radians(angle)):
            body()


def push(x, y, coat=None, r=4, z=3, tall=5):
    """Round button in a steel ring."""
    turned(x,y,[(r+4,z+.1),(r+3.8,z+.8),(r+3,z+1)],shroud,22)
    turned(x,y,[(r+2.6,z),(r+2.6,z+2),(r+1.8,z+3),(r+.8,z+2.8),(r+.3,z+1)],steel,24)
    loft([oval(x,y,h,q,q,20) for h,q in ((z,r),(z+tall-1.2,r),(z+tall-.4,r*.86),(z+tall,r*.5))],caps if coat is None else coat)


def jewel(x, y, coat, r=3.4, z=3):
    """Lamp cap of coloured plastic."""
    turned(x,y,[(r+2,z),(r+2,z+2.4),(r+1.2,z+3.2),(r+.3,z+2.6)],black,20)
    loft([oval(x,y,z+d,q,q,18) for d,q in ((1,r),(5.4,r),(6.8,r*.82),(7.6,r*.4))],coat)


def key(x, y, title='', w=15, h=13, size=2.3, z=3, coat=None, mat=None, tall=3.6, r=1.4):
    """Square key in a black border."""
    n = 3 if r > 2 else 1
    turned_ = pill(x,y,w+2.6,h+2.6,r+.8,n)
    lay = lambda e, d: [(*p,z+d) for p in pill(x,y,w-e,h-e,max(.5,r-e/3),n)]
    rows_([[(*p,z+.1) for p in turned_],[(*p,z+1.3) for p in pill(x,y,w+2,h+2,r+.6,n)],lay(-.2,1.3)],shroud)
    loft([lay(0,0),lay(0,tall-.8),lay(1.3,tall)],caps if coat is None else coat,False)
    if title:
        say(x,y,title,size,z+tall+.12,ink if mat is None else mat)


def guard(x, y, w=16, long=34, z=3, turn=0, lift=.08, coat=None, stripes=False, title=''):
    """Cover folded over a switch, hinged at its aft end."""
    with local(x,y,z,turn):
        slab(pill(0,0,w+5,long+6,2,2),black,1.4,2.4)
        for u in (-1,1):
            prism([(-long/2-2,1),(-long/2+6,1),(-long/2+5,7),(-long/2,7.6),(-long/2-2,6)],u*(w/2+1.4)-.7,u*(w/2+1.4)+.7,steel,.3)
        rod((-w/2-2.4,-long/2+1,5),(w/2+2.4,-long/2+1,5),1.6,bright,10)
        with local(0,-long/2+1,5), local(0,0,0,lift,'X'):
            k = long/34
            top = 11.4
            side = [(-3*k,-1),(-2*k,7),(1*k,top-.6),(3*k,top),(30*k,top),(34*k,8),(34*k,3),(31*k,3.4),(28*k,-3),(5*k,-3)]
            prism(side,-w/2,w/2,safety if stripes else orange if coat is None else coat,.9)
            if stripes:
                with local(0,16.4*k,top+.1):
                    bars(w-1,26*k)
            if title:
                say(0,16*k,title,2.1,top+.2,caps)


def bars(w, h, step=8, wide=.42, coat=None):
    """Black diagonal bars on a yellow face."""
    t = -(w+h)/2-step*.5
    while t < (w+h)/2+step:
        q = step*wide/2
        pts = [(t-q-h/2,-h/2),(t+q-h/2,-h/2),(t+q+h/2,h/2),(t-q+h/2,h/2)]
        t += step
        poly = clip(pts,w/2)
        if len(poly) > 2:
            plank([(u,v,0) for u,v in poly],caps if coat is None else coat)


def fork(x, y, w=16, h=26, z=3, coat=None, lean=1):
    """Guarded switch: two cheeks and a bridge of orange plate beside a black lever with a white ring."""
    coat = orange if coat is None else coat
    slab(pill(x,y,w,h,1.6,2),coat,z+1.6,1.6)
    chips(ccw(pill(x,y,w,h,1.6,2)),z+1.6,10)
    for s in (-1,1):
        prism([(y-h/2+1,z+1.4),(y+h/2-1,z+1.4),(y+h/2-2,z+10),(y+h/2-6,z+13),(y-h/2+7,z+8),(y-h/2+1,z+4)],x+s*(w/2-.9)-.8,x+s*(w/2-.9)+.8,coat,.4)
    prism([(y+h/2-6,z+11.4),(y+h/2-1.6,z+8),(y+h/2-.8,z+9),(y+h/2-5.6,z+13)],x-w/2+1,x+w/2-1,coat,.3)
    tog(x,y-1,lean,k=.8,z=z+1.6,ring=True)


def hatch(x, y, r, z=3, step=8):
    """Round yellow button with upright black bars, in a deep black collar."""
    turned(x,y,[(r+5,z),(r+5,z+6),(r+4,z+7.6),(r+2,z+7.6),(r+1,z+6),(r+.8,z+2)],black,48)
    turned(x,y,[(r+4.1,z+7.62),(r+3.6,z+7.86),(r+3,z+7.7)],rim,48)
    loft([oval(x,y,z+d,q,q,44) for d,q in ((0,r),(4,r),(5,r*.96))],safety)
    for i in range(-2,3):
        u = i*step
        if abs(u) < r-3:
            v = ((r*.95)**2-(abs(u)+1.7)**2)**.5
            stroke(x+u,y-v+1.6,x+u,y+v-1.6,z+5.15,3.2,caps)


# --- Structure -------------------------------------------------------------------------------------------------------------------------
def upper(y):
    """Upper edge of the sheet beside the legs."""
    for (a,b),(c,d) in zip(EDGE,EDGE[1:]):
        if y <= c:
            return b+(d-b)*(y-a)/(c-a)
    return EDGE[-1][1]


EDGE = [(BACK,DECK-3),(FLAT,DECK-3),(531,-661.2),(533,-654.6),(559,-575),(571,-540),(NOSE,-540)]
STEP = -806 # Below it the sheet is set back and darker.

for s in (-1,1):
    X = lambda x: s*x
    # Beds of the decks and their broken edge.
    if s > 0:
        quad([(X(263),BACK,DECK),(X(OUTER),BACK,DECK),(X(OUTER),FLAT,DECK),(X(263),FLAT,DECK)],shell,(0,0,1))
    else: # Open below the slot of the throttle.
        for x0,x1,y0,y1 in ((263,OUTER,BACK,160),(263,OUTER,334,FLAT),(263,272,160,334),(290,OUTER,160,334)):
            quad([(X(x0),y0,DECK),(X(x1),y0,DECK),(X(x1),y1,DECK),(X(x0),y1,DECK)],shell,(0,0,1))
    quad([(X(263),FLAT,DECK),(X(OUTER),FLAT,DECK),(X(OUTER),*TOE),(X(263),*TOE)],shell,(0,0,1))
    quad([(X(260),BACK,DECK-3),(X(263),BACK,DECK),(X(263),FLAT,DECK),(X(260),FLAT,DECK-3)],shell,(-s,0,1))
    quad([(X(260),FLAT,DECK-3),(X(263),FLAT,DECK),(X(263),*TOE),(X(260),532,-661)],shell,(-s,0,1))
    # Behind the corner where deck, board and side meet: their bevels leave a gap there.
    quad([(X(262.4),512,-669),(X(262.4),533,-664),(X(262.4),550,-622),(X(262.4),562,-692)],shell,(-s,0,0))
    tube([(X(261.2),531.6,-657.4),(X(300),531.6,-657),(X(OUTER),531.6,-657)],2.1,shell,8) # Bead of sealant along the foot.
    # The sheet toward the legs, in lengths that end at its seams.
    ys = [BACK,-260,-60,140,FLAT,531,533,559,571,720,860,NOSE]
    for a,b in zip(ys,ys[1:]):
        quad([(X(260),a,STEP),(X(260),b,STEP),(X(260),b,upper(b)),(X(260),a,upper(a))],shell,(-s,0,0))
        quad([(X(266),a,FLOOR),(X(266),b,FLOOR),(X(266),b,STEP+6),(X(266),a,STEP+6)],deep,(-s,0,0))
    quad([(X(260),BACK,STEP),(X(260),NOSE,STEP),(X(266),NOSE,STEP),(X(266),BACK,STEP)],shroud,(0,0,-1))
    # Second skins: behind that sheet, below the bed, behind the board and across the ends.
    for a,b in zip(ys,ys[1:]):
        quad([(X(276),a,FLOOR),(X(276),b,FLOOR),(X(276),b,upper(b)),(X(276),a,upper(a))],shroud,(s,0,0))
    quad([(X(262),BACK,DECK-SKIN),(X(OUTER),BACK,DECK-SKIN),(X(OUTER),FLAT,DECK-SKIN),(X(262),FLAT,DECK-SKIN)],shroud,(0,0,-1))
    quad([(X(262),FLAT,DECK-SKIN),(X(OUTER),FLAT,DECK-SKIN),(X(OUTER),534,-658-SKIN),(X(262),534,-658-SKIN)],shroud,(0,0,-1))
    quad([(X(260),NOSE,FLOOR),(X(276),NOSE,FLOOR),(X(276),NOSE,-540),(X(260),NOSE,-540)],shroud,(0,1,0))
    quad([(X(260),571,-540),(X(276),571,-540),(X(276),NOSE,-540),(X(260),NOSE,-540)],shell,(0,0,1))
    # Lid and dark back of the hollow above the board, up to behind the instrument panel.
    with board():
        lid = [(262,86),(320,126),(OUTER,126)]
        for (a,b),(c,d) in zip(lid,lid[1:]):
            quad([(X(a),b,-3),(X(c),d,-3),(X(c),d,-110),(X(a),b,-110)],dark,(-s,1,0))
        quad([(X(260),0,-SKIN),(X(OUTER),0,-SKIN),(X(OUTER),124,-SKIN),(X(320),124,-SKIN),(X(260),84,-SKIN)],shroud,(0,0,-1))
    # Its outer corner is cut, or it would show beyond the glare shield.
    quad([(X(250),664,-640),(X(OUTER),664,-640),(X(OUTER),664,-524),(X(318),664,-440),(X(250),664,-440)],dark,(0,-1,0))
    quad([(X(250),668,-640),(X(OUTER),668,-640),(X(OUTER),668,-524),(X(318),668,-440),(X(250),668,-440)],shroud,(0,1,0))
    quad([(X(404),566,-660),(X(404),664,-660),(X(404),664,-524),(X(404),566,-524)],dark,(-s,0,0))
    # Things that show in the hollow: a frame, a loom and two lines.
    tube(arc([(X(396),640,-548),(X(372),640,-544),(X(330),636,-534),(X(290),640,-540)],5),4,loom,10)
    bundle([(X(398),620,-540),(X(368),622,-530),(X(318),632,-518),(X(274),650,-548)],6,2.4,[rubber,rubber,loom],4)
    prism([(646,-640),(660,-640),(660,-496),(646,-496)],X(352)-9,X(352)+9,deep,1)

    # Board: a thick sheet with bolts along the edge toward the legs.
    with board():
        pts = [(X(261.6),0),(X(404),0),(X(404),128),(X(CUT[1][0]),CUT[1][1]),(X(261.6),CUT[0][1]+1)] # Its end stays behind the side sheet.
        slab(pts,shell,0,5)
        chips(ccw(pts),0,46,wide=1.2)
        scratches(min(X(262),X(320)),max(X(262),X(320)),2,84,10)
        for x,y in ((266,82),(275,92)) if s < 0 else ((289,102),):
            bolt(X(x),y,0,3)
    # Bolts and rivets along the deck's edge, scuffs and bare metal where sleeves rub it.
    with inboard(s):
        f = lambda y: -s*y
        for y in (-420,-330,-240,-150,-60,30,120,205,290,365,440,512):
            bolt(f(y),upper(y)-9,0,3.4)
        for i in range(44):
            y = -450+i*22.6
            if y < 530:
                rivet(f(y),upper(y)-26,0,2.2,shell if i%6 else steel)
        for _ in range(110):
            y = dice.uniform(-120,528)
            z, d = upper(y), dice.uniform(1,9)
            stroke(f(y),z-dice.uniform(.6,1.6),f(y+d),upper(y+d)-dice.uniform(.6,1.6),.1,dice.uniform(.5,1.7),dice.choice((bright,steel,steel,rim)))
        for _ in range(70):
            y, z = dice.uniform(330,980), dice.uniform(STEP+10,-600)
            if z < upper(y)-8:
                a, long = dice.gauss(0,.4), dice.uniform(4,34)
                stroke(f(y),z,f(y)+long*cos(a),min(z+long*sin(a),upper(y)-4),.09,dice.uniform(.14,.34),dice.choice((rim,steel,dusty)))
        for _ in range(60): # Paint knocked off by boots and buckles.
            y = dice.choice((dice.uniform(400,980),dice.uniform(-100,530)))
            z = dice.uniform(STEP+6,upper(y)-6)
            flake((f(y),z,.12),(0,0,1),(1,dice.uniform(-.5,.5),0),dice.uniform(.8,4.6),dice.uniform(.4,1.6),dice.choice((rim,steel,deep,dusty)))
        # Seams with double rows of heads, ribs, inspection plates.
        for y in (559+22,720,860):
            box(f(y),(upper(y)+STEP)/2-4,2.2,22,upper(y)-STEP-10,2.2,shell,.8)
            for i in range(11):
                z = STEP+14+i*(upper(y)-STEP-30)/10
                for a in (-7,7):
                    rivet(f(y)+a,z,2.2,2.4,shell if (i+a)%5 else steel)
        for y in (-200,-10,190,340):
            box(f(y),(DECK-30+STEP)/2,2,16,DECK-34-STEP,2,shell,.8)
            for i in range(5):
                rivet(f(y),STEP+8+i*17,2,2.4)
        for z in (-560,STEP+8):
            for i in range(20):
                rivet(f(596+i*21),z,0,2.4,shell if i%7 else steel)
        slab(pill(f(790),-690,96,118,14,4),unit_,2.6,2.6)
        chips(ccw(pill(f(790),-690,96,118,14,4)),2.6,26)
        for i in range(12):
            a = i*tau/12+.26
            slotted(f(790)+41*max(-1,min(1,1.3*cos(a))),-690+52*max(-1,min(1,1.3*sin(a))),3.4,2.6)
        turn_say(f(790),-690,'VISITE',4,0,2.9,caps)
        swage(f(930),-640,120,0,12,5,shell); swage(f(930),-690,120,0,12,5,shell); swage(f(930),-740,120,0,12,5,shell)
        swage(f(455),-752,130,0,11,4,shell); swage(f(610),-772,60,0,9,4,shell)
        # A stiffener under the seat's shoulder, lines and looms in clamps along the lower half.
        prism([(STEP+2,0),(STEP+20,0),(STEP+18,4.4),(STEP+4,4.4)],*sorted((f(BACK+4),f(NOSE-6))),shell,.6)
        for i in range(36):
            rivet(f(-440+i*40),STEP+11,4.4,2.4,shell if i%5 else steel)
        for z,r,coat in ((-836,5.4,dusty),(-850,4,steel),(-862,3.2,dusty)):
            tube(arc([(f(BACK),z,4),(f(-120),z,5),(f(200),z-2,4),(f(470),z,5),(f(720),z+2,4),(f(NOSE),z-6,4)],5),r,coat,10)
        bundle([(f(BACK),-884,4),(f(0),-888,5),(f(300),-882,4),(f(560),-890,5),(f(800),-880,4),(f(NOSE),-884,4)],7,2.6,[loom,rubber,rubber,loom,rubber,twine],16,5)
        for y in (-300,-90,110,300,420,520,640,760,880,970):
            box(f(y),-849,11,12,40,3,unit_,1)
            slotted(f(y),-872,2.8,11); slotted(f(y),-826,2.8,11)
    # Position of the pedals: white rings on a dark arc, with the figures in them.
    with inboard(s,640,-585):
        r = 118
        seg = [(-1+i/12)*.71 for i in range(25)]
        rim_, low_ = [(sin(a)*(r+10),-cos(a)*(r+10)) for a in seg], [(sin(a)*(r-10),-cos(a)*(r-10)) for a in seg]
        for i in range(24):
            quad([(*rim_[i],2.8),(*rim_[i+1],2.8),(*low_[i+1],2.8),(*low_[i],2.8)],dark,(0,0,1))
            quad([(*rim_[i],0),(*rim_[i+1],0),(*rim_[i+1],2.8),(*rim_[i],2.8)],dark,(rim_[i][0],rim_[i][1],0))
            quad([(*low_[i],0),(*low_[i+1],0),(*low_[i+1],2.8),(*low_[i],2.8)],dark,(-low_[i][0],-low_[i][1],0))
        for i in range(-4,5):
            a = i*.142
            x, y = sin(a)*r, -cos(a)*r
            disk(x,y,3.4,7.2,.5,white,24)
            with local(x,y,0,a):
                say(0,0,str(abs(i)),5.2,3.6,caps)
        for a in (-.665,.665):
            slotted(sin(a)*r,-cos(a)*r,2.6,2.8)

# --- Left front board -----------------------------------------------------------------------------------------------------------------
with board():
    hatch(-307,91,15.4,step=6.5)
    # Black unit with the lamps of gear and flaps, and the switches beside them.
    field_([(-392,15.6),(-264,15.6),(-264,70),(-330,70),(-336,76),(-392,76)],3,wear=34)
    scratches(-390,-266,17,70,10,3)
    window('TRAIN',-299,43.4,62,48)
    for x,y in ((-268.4,18.6),(-329.6,18.6)):
        cross(x,y,1.5,3)
    # Slot of the gear handle, in a worn plate.
    opened(-354,74,17,40,3,-354,74,10,33,4.4,4.4,16,unit_,shroud,2)
    quad([(-360,56,3.3),(-348,56,3.3),(-348,92,3.3),(-360,92,3.3)],shroud,(0,0,1))
    say(-368,60,'S',2.4); say(-368,86,'R',2.4)
    # Arming of the guns: an orange cap behind a red guard.
    with local(-338.6,62,0):
        turned(0,0,[(6.4,3),(6.4,5),(5,6)],steel,18)
        with local(0,0,5), local(0,0,0,-.3,'X'):
            rod((0,0,0),(0,0,11),1.8,bright,10)
            loft([oval(0,0,h,q,q,18) for h,q in ((9,3),(10,4.6),(20,5.4),(22,4.4))],orange); turned(0,0,[(3.4,22.1),(3.2,22.6),(1.6,22.6)],white,16)
        prism([(-9,3),(-5.6,3),(-5.6,12),(-1,17),(-4,18.4),(-9,13)],-5,5,red,.6)
    say(-344.6,50.6,'SECU',2)
    # Gains of the flight controls, load limits, resetting.
    fork(-350,36,15,24)
    say(-364.6,41,'NORM',2); say(-365,31,'GAIN\nCDVE',2)
    tog(-383,30,1,k=.8); say(-383,42.6,'A/A',2); say(-383,19,'CHARGES',2)
    tog(-337.6,28,-1,k=.62); say(-338,19,'REARM',2)
    push(-381,58,lens,3.2)
    dzus(-386,70,3.4)
    # Strip with the marks of the control surfaces.
    field_(pill(-328,7.8,128,14.4,2,2),3,wear=14)
    window('GOUVERNES',-316,7.8,92,8,3,2,1)
    dzus(-385,7.8,3.6)
    for x in (-346.4,-331,-301,-285.6): # Ticks above the marks.
        stroke(x,13.6,x,14.6,3.3,.6,engraving)

# Striped hose of the emergency gear release, hanging in a loop below the rail.
banded(arc([(-335,549,-532),(-333,545,-548),(-336,540,-562),(-345,537,-568),(-354,540,-560),(-357,546,-546),(-357,551,-532)],7),4,9.4,(safety,caps))
for x in (-335,-357):
    rod((x,550,-536),(x,552,-526),5.4,steel,16)

with part('Handle GEAR',-354,554.6,-588):
    # Black arm that ends in a thick dished disc with two white spots.
    solid([[(a,y,b) for a,b in pill(0,0,w,h,min(w,h)*.3,2)] for y,w,h in ((8,4,6),(0,5,9),(-14,5,9),(-40,6.4,8.4),(-58,7.6,8.4))],caps)
    for s in (-1,1):
        tube([(s*2.6,-6,4.1),(s*3.2,-44,3.8)],.35,rim,4)
    body = finer([(-54,5),(-55.4,10),(-58,14.6),(-63,17),(-68,17),(-72.6,14.8),(-75,10.4),(-76.2,4)],3)
    loft([[(q*cos(t),y,q*sin(t)) for t in [i*tau/40 for i in range(40)]] for y,q in body],ball_)
    for z in (-6.4,6.4):
        rod((0,-74,z),(0,-76.4,z),1.9,white,14)
    for _ in range(26): # Rubbed by the glove.
        t, q = dice.uniform(0,tau), dice.uniform(11,16)
        flake((q*cos(t),-72.6+(q-14.8)*.9*(1 if q < 14.8 else 1.9)-.12,q*sin(t)),(cos(t)*.5,-1,sin(t)*.5),(sin(t),0,-cos(t)),dice.uniform(.5,1.6),.3,dice.choice((rim,arm_)))

# --- Left deck: radios on the slope ------------------------------------------------------------------------------------------------------
with slope():
    # Box of the first radio.
    unit(-264,-368,101,152,[(-364,108),(-364,145),(-268,108),(-268,145)],wear=40)
    say(-352,141,'5W',2); say(-352,121,'25W',2); tog(-352,132,1,k=.72)
    say(-338,140,'CDE',2); jewel(-338,132,green,3)
    say(-338,112,'AR   M',2); pointer(-338,121,24,6.4,marks=((-60,''),(-20,''),(24,'F1'),(66,'H')),size=2,h=10,far=4)
    tog(-320,137,1,k=.72); say(-320,147,'SIL',2); say(-309,121,'H',2)
    jewel(-318,118,orange,3.2); say(-318,109,'TEST',2)
    star(-296,128,13.6,15,18,n=5)
    say(-296,107.4,'CANAL',2)
    lined([(-282,146),(-270.6,146),(-270.6,112),(-282,112)],3.3,.5,False)
    opened(-275.6,129,13,17,1.6,-275.6,129,8.6,12,.8,5,3,black,shroud,2)
    box(-275.6,129,4,8.4,11.8,.6,blue); say(-275.6,129,'1',6.4,4.2)

    # Second radio, on a thick bevelled housing that stands proud.
    x0, x1, y0, y1 = -369, -264, 16, 98
    solid([[(x0-e,y0-e,z),(x1+min(e,1),y0-e,z),(x1+min(e,1),y1+e*.4,z),(x0-e,y1+e*.4,z)] for z,e in ((-4,2.4),(6,1.6),(12.4,0))],black)
    pts = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    chips(pts,12.4,44,wide=1.1)
    with local(0,0,9.6):
        scratches(x0,x1,y0,y1,22,3)
        slab(pill(-314,82,46,17,1.6,2),plate,4,2) # Blank cover in front of the window.
        for u in (-334,-294):
            cross(u,82,1.4,4)
        for x,y in ((-364,91),(-269,91),(-364,22),(-269,22)):
            dzus(x,y,4)
        window('RADIO',-316,63.6,58,11,3,2.2,1.2)
        green_ = green
        key(-355.6,63.6,'MEM',12.4,10.6,2.1,mat=green_); key(-277.4,63.6,'XFR',12.4,10.6,2.1,mat=green_)
        for i in range(5):
            key(-341+i*13.4,48.6,str(i+1),11.2,10.4,2.8,mat=green_)
            key(-341+i*13.4,34.6,str((i+6)%10),11.2,10.4,2.8,mat=green_)
        key(-275.4,34.6,'CONF',14.4,10.4,2.1,mat=green_)
        knob_(-275.4,48.4,4.4,11,40,cap=rim)
        pointer(-355.4,40,-35,6.4,coat=ivory,marks=((-90,''),(-60,''),(-30,''),(0,''),(30,''),(60,''),(90,'')),h=11)
        say(-364.4,45.6,'O',2); say(-361,50.4,'FF',2); say(-353,51.6,'HQ',2); say(-347.6,31.4,'DL',2); say(-361,29.4,'G  EN',2)
        for i in range(8): # White dots round the small knob.
            a = -2.3+i*4.6/7
            disk(-275.4+7.4*sin(a),48.4+7.4*cos(a),3.35,.45,.1,ink,8)

    # Three toggles outboard on blocks like steps.
    for y,word,places,name in ((117,'POLICE','N\nJ',None),(76,'PHARES','ATT\nROUL\nA','LIGHTS'),(35,'SERPAM','M\nA',None)):
        box(-390,y,13,34,38,16,unit_,2)
        chips(ccw([(-406.5,y-18.5),(-373.5,y-18.5),(-373.5,y+18.5),(-406.5,y+18.5)]),13,22,wide=1.2)
        slab(pill(-390,y,29.4,31,2,2),plate,14.4,1.6)
        tog(-391.4,y,1,live=name,z=14.4,k=.92)
        turn_say(-402,y,word,2.1,z=14.7)
        say(-379.8,y,places,1.9,14.7)
        cross(-380,y+13,1.6,14.4); cross(-380,y-13,1.6,14.4)

# --- Left deck: the flat part -------------------------------------------------------------------------------------------------------------
with deck():
    # Lights: a grey plate with three black toggles.
    unit(-266,-374,331,377,[(-370,337),(-370,371),(-270.6,337)],coat=unit_,wear=44,scratch=2)
    for x,word in ((-358,'ANTICOL'),(-339,'NAV'),(-320,'FORM')):
        slab(pill(x-.2,337.4,17.4,6,1,2),plate,3.8,.8); say(x-.2,337.4,word,2.1,4)
        slab(pill(x+8.8,356,4.6,22,.8,2),plate,3.8,.8)
        for i,word in enumerate(('FORT','FAIB','A')):
            turn_say(x+8.8,363-i*7,word[0:2],2,0,4)
        tog(x-1,354,(1,-1,1)[int((x+358)/19)%3])
    knob_(-298,360,5,12,-40); say(-298,349,'RAVIT',2.1)
    guard(-279.6,357,12,30,3,0,.1,stripes=True); slab(pill(-296,337.4,18,6,1,2),plate,3.8,.8); say(-296,337.4,'FREINS',2.1,4)

    # Slats, cones and scoops of the intakes; first controls of the radar.
    unit(-299,-374,152,329,[(-370,322),(-303,322),(-370,272),(-303,272),(-303,218),(-303,158)],wear=60,scratch=1.6)
    for x,word,lean in ((-355,'PELLES',1),(-336,'SOURIS',1),(-317,'BECS',-1)):
        tog(x,313,lean,k=.86,ring=word == 'BECS'); say(x,301,word,2.1)
        say(x+9.6,317,'A',2); say(x+9.6,309,'R',2)
    mark(-371,296.6,-302,296.6,.5)
    for x,a in ((-354,-20),(-318,30)):
        pointer(x,284,a,6.6,h=15,marks=((-90,''),(-54,''),(-18,''),(18,''),(54,''),(90,'')))
    key(-336,284,'VAL',12,11,2.1); lined([(-344.6,276),(-327.4,276),(-327.4,292),(-344.6,292)],3.3,.5)
    # The radar's main switch, its reset, noise filter and gain.
    pointer(-354,238,0,12.4,live='RADAR',h=17,marks=((-52,''),(-17,''),(17,''),(52,'')),far=4)
    for x,y,word in ((-368,251.4,'ARR'),(-359.6,257,'PCH'),(-346,257,'SIL'),(-338,251,'EM')):
        say(x,y,word,2.2)
    disk(-353.8,219.6,3.8,2.6,.8,yellow,16)
    push(-332.6,264,dusty,3.4); say(-343.6,267,'REARM',2)
    tog(-318,252,0,k=.8); say(-318,266,'AVEC',2); say(-306.6,253,'AUT',2); say(-318,241.6,'SANS',2)
    knob_(-318,227,5.4,15,-30); say(-318,215,'GAIN',2.1)
    for i in range(12): # Crescent that grows with the gain.
        a = radians(-60+i*11)
        b = radians(-60+(i+1)*11)
        stroke(-318+sin(a)*9.4,227+cos(a)*9.4,-318+sin(b)*9.4,227+cos(b)*9.4,3.3,.3+i*.17,engraving)
    mark(-371,211,-302,211,.5)
    # How it scans.
    key(-324,204,'DEC',12.6,11,2.1); key(-309,204,'VISU',12.6,11,2.1); key(-340,195,'A',12,11,2.6); key(-355,168,'PSIC',12.6,11,2.1)
    push(-366,217,dusty,2.8)
    paddle(-357,198,0,.1); say(-365,205.4,'PPI',2); say(-364,190.6,'B',2)
    knob_(-366,182,4.4,11,20); say(-357.6,184.6,'R',2); say(-358,178.6,'N',2)
    tog(-340,178,1,k=.86); say(-328,184.6,'HFR',2); say(-328,178.6,'ENT',2); say(-328,172.6,'BFR',2)
    paddle(-313,184,0,-.2); say(-303.6,190,'4',2); say(-303.6,184,'2',2); say(-303.6,178,'1',2); say(-313,171.4,'LIGNES',2)
    tog(-366,162,-1,k=.8); say(-344,157.4,'DISTANCE',2)
    paddle(-317,161,0,.24); say(-326.6,166,'60',2); say(-307,166,'30',2); say(-305.4,161,'15',2)
    say(-364.6,172.6,'REMAN',2)

    # Quadrant of the throttle: steel edges round a dark slot.
    x0, x1, y0, y1 = -297, -263.4, 132, 329
    opened(-280.2,(y0+y1)/2,x1-x0,y1-y0,2.4,-281,247,11,160,5,4,36,dusty,shroud,7)
    quad([(-290,160,-31),(-272,160,-31),(-272,334,-31),(-290,334,-31)],shroud,(0,0,1))
    chips(pill(-280.2,(y0+y1)/2,x1-x0,y1-y0,2.4,2),4,70,bright,1.2); chips(pill(-281,247,13,162,6,3)[::-1],4,40,bright)
    scratches(x0,x1,y0,y1,60,4,long_=5)
    for s in (-1,1):
        box(-281+s*9,247,6.6,3,166,2.6,steel,.6)
        for i in range(8):
            cross(-281+s*13.4,150+i*25,1.9,4,dusty)
    for y in (140,322):
        slotted(-270,y,3,4); slotted(-291,y,3,4)
    for i in range(34): # Brushes that keep the dust out.
        for a in (-1,1):
            y = 175+i*4.1
            stroke(-281+a*5.4,y,-281+a*(.6+dice.random()),y+dice.uniform(-1.4,1.4),2.6,1.8,canvas)
    turned(-269.6,166,[(5.4,4),(5.4,5.6),(4.2,6.6)],steel,20); loft([oval(-269.6,166,h,q,q,20) for h,q in ((4,4),(8,4),(9,3.2))],orange)

    # Emergency throttle by the wall: a striped bow above a grey knob, on its black box.
    solid([[(-403,284,z),(-378+e,284,z),(-378+e,340,z),(-403,340,z)] for z,e in ((0,0),(9,0),(11,-1.4))],black)
    turn_say(-383,312,'SEC CARB',2.4,z=11.2)
    turned(-393,300,[(8,11),(8,13),(6.6,15),(4,15.4)],rubber,20); rod((-393,300,12),(-390,300,27),3,steel,14); rod((-390,300,26),(-387,300,37),6.6,dusty,24,6.2)
    bow = arc([(-396,331,10),(-396,334,26),(-395,328,40),(-394,314,45),(-394,298,43),(-394,287,30),(-395,285,11)],5)
    for i,(a,b) in enumerate(zip(bow,bow[1:])):
        d = (b-a).normalized()
        n = d.cross(Vector((1,0,0)))
        solid([[p+Vector((u*7,0,0))+n*v for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for p in (a,b+d*.4)],safety if i//2%2 else caps)

    # Sound of the radios: seven little knobs.
    unit(-264,-374,70,129,[(-370,76),(-370,123),(-268.4,76),(-268.4,123)],wear=40)
    for x,y,c,word in ((-354,112,dusty,'TB/APP'),(-336,106,dusty,'TP MKR'),(-318,99,lens,'U'),(-300,91,green,'V/U'),(-326,121,None,'V/ILS'),(-306,114,None,'TAC'),(-286,105,None,'MISS')):
        knob_(x,y,4.2,12 if c is not None else 9,dice.uniform(-90,90),cap=c,line=c is None)
        say(x-1,y-8.4,word,2)
    opened(-346,123,17,8,3,-346,123,14,5,2,4,3,black,shroud,2); box(-343,123,7,5,4,5,caps,.8); say(-361,122.6,'AMPLIS',2)
    tog(-352,86,1,k=.8); say(-336,83,'SECOURS',2)

    # Trim of the rudder, with the lever of the emergency trim in its rubber dish.
    unit(-264,-374,2,68,[(-370,8),(-370,62),(-268.4,8),(-268.4,62)],wear=40)
    loft([oval(-342,36,h,q,q,44) for h,q in ((3,20),(5,20),(7,17),(7.6,7),(9.6,5.4))],rubber)
    turned(-342,36,[(21.6,3.1),(21.4,4.6),(20,5)],black,44)
    for i in range(4):
        cross(-342+24*cos(i*tau/4+.8),36+24*sin(i*tau/4+.8),1.8)
    rod((-342,36,8),(-340,38,24),2.2,steel,12,2.6); loft([oval(-340+h*.1,38,24+h,q,q,14) for h,q in ((0,3),(6,3.8),(8,3),(9,1.2))],caps)
    say(-342,62.4,'TRIM SECOURS',2); say(-364.4,36,'G',2.2); say(-318.4,36,'D',2.2)
    opened(-292,36,24,44,7,-292,36,17,37,7,4.4,12,black,shroud,2)
    with local(-292,36,-3): # Milled wheel.
        n = 40
        solid([[(x,8.4*(1-.08*(i%2))*cos(i*tau/n)*1.5,8.4*(1-.08*(i%2))*sin(i*tau/n)) for i in range(n)] for x in (-6,-5,5,6)],soft)
    say(-292,62.4,'G    D',2.2); say(-292,9.4,'TRIM DIRECTION',2)

    # Emergency controls under striped covers.
    unit(-264,-404,-74,0,[(-399,-7),(-399,-67),(-268.4,-7),(-268.4,-67)],coat=unit_,wear=50,scratch=1.6)
    for x,word in ((-373.6,'SEC HUILE'),(-340,'SEC CALC'),(-300,'VIDE VITE')):
        slab(pill(x,-37,31,62,2,2),plate,4,1.2)
        guard(x,-31,21,38,4,0,.1,stripes=True)
        slab(pill(x,-62,27,6.4,1,2),caps,4.8,.8); say(x,-62,word,2.3,5)
    guard(-395,-20,10,26,4,0,.1); say(-395,-39,'PC',2.2,3.3,ink)

    # Test panel: two orange guards, a red and a green window, two lamps.
    unit(-264,-374,-150,-78,[(-370,-84),(-370,-144),(-268.4,-84),(-268.4,-144)],wear=40)
    for x,word in ((-340,'ELEC'),(-304,'HYD')):
        key(x,-91,word,24,9,2.4,mat=rim)
    fork(-350,-120,18,30); fork(-290,-120,18,30,lean=-1)
    say(-350,-100.6,'TEST',2.2); say(-290,-100.6,'TEST',2.2); say(-350,-141,'PA',2.4); say(-290,-141,'CDVE',2.4)
    for y,c in ((-110,lens),(-129,green)):
        opened(-320,y,20,16,1.4,-320,y,15,11,.8,5,3,black,shroud,2.4); box(-320,y,3.8,14.8,10.8,.6,c)
    lined([(-362,-104),(-334,-104),(-334,-137),(-362,-137)],3.3,.5); lined([(-306,-104),(-275,-104),(-275,-137),(-306,-137)],3.3,.5)

    # Strip along the wall beside these units.
    for y0,y1 in ((66,2),(-78,-150),(128,72),(276,144)):
        slab([(-404,y1),(-376.6,y1),(-376.6,y0),(-404,y0)],unit_,2,3)
        chips(ccw([(-404,y1),(-376.6,y1),(-376.6,y0),(-404,y0)]),2,12)
        for y in (y0-8,y1+8):
            bolt(-390,y,2,3.4)
    # Aft: covers, a vent, plugs, a hose for the suit.
    unit(-264,-404,-248,-156,coat=unit_,wear=40,inset=(10,10))
    cushion(pill(-334,-202,104,62,6,3),3,16,5,black)
    for i in range(7):
        box(-334,-224+i*7.4,17.2,84,2.8,2,soft,.8)
    for u in (-46,46):
        for v in (-26,26):
            slotted(-334+u,-202+v,3,16)
    unit(-264,-404,-452,-254,coat=unit_,wear=30,inset=(10,10))
    for i in range(4):
        x, y = -300-i%2*52, -290-i//2*48
        turned(x,y,[(14,3.1),(14,5),(12,6),(11.4,10),(9.6,11),(8,10),(7.6,6)],steel if i%2 else brass,26)
        disk(x,y,7,7.8,1,shroud,20)
corrugated([(-388,-196,DECK+4),(-389,-190,DECK+34),(-389,-160,DECK+50),(-389,-110,DECK+48),(-389,-84,DECK+30),(-392,-72,DECK+2)],9,canvas,5,16)
corrugated([(-300,-290,DECK+8),(-300,-296,DECK+44),(-296,-330,DECK+66),(-292,-390,DECK+60),(-292,-452,DECK+40)],11,canvas,6,18)

# --- Fittings of the left wall --------------------------------------------------------------------------------------------------------------
with inboard(-1,0,0,WALL):
    # Relight switch in an oval recess.
    opened(330,-622,54,34,16,330,-622,46,26,13,2.6,2.6,unit_,shroud,4)
    quad([(306,-636,.2),(354,-636,.2),(354,-608,.2),(306,-608,.2)],deep,(0,0,1))
    tog(326,-622,1,z=.4)
    slab(pill(373,-622,22,28,1.6,2),plate,2.6,3); say(373,-622,'RVT.N\nRVT.J\nARRET',2.4,2.9)
    chips(ccw(pill(330,-622,54,34,16,4)),2.6,20); cross(365,-611,1.4,2.6)
    # Guarded switch against the stall.
    slab(pill(70,-640,30,44,3,3),unit_,3,4)
    for v in (-17,17):
        slotted(70,-640+v,2.6,3)
    prism([(-652,3),(-628,3),(-630,14),(-636,19),(-646,15)],60,80,hide,1.2); prism([(-645,14),(-630,14.4),(-631,20.6),(-643,19)],65,75,arm_,1)
    slab(pill(97,-640,17,14,1.4,2),plate,2.4,3); say(97,-640,'RALL\nVOL',2.3,2.7)
    # Studs and bolts of the wall.
    for y,z in ((280,-600),(240,-650),(180,-600),(130,-650),(20,-600),(-40,-650),(-170,-640)):
        bolt(y,z,0,3.6)
    # Bracket of the lamp.
    slab(pill(-60,-640,34,34,4,3),unit_,4,5)
    for u in (-11,11):
        for v in (-11,11):
            cross(-60+u,-640+v,2,4)
    turned(-60,-640,[(10,4),(10,8),(8,10)],caps,24)
corrugated([(-396,-60,-640),(-382,-61,-638),(-370,-72,-622),(-372,-92,-604),(-380,-108,-598)],6.4,rubber,4.4,16)
with aimed((-372,-120,-600),(.62,.30,-.30)):
    rows = finer([(-26,9),(-24,13),(-10,17),(8,19),(12,19.6)],3)
    loft([oval(0,0,h,q,q,32) for h,q in rows],caps)
    turned(0,0,[(19.8,8),(20.6,9),(20.6,15),(19,16),(17.4,15),(17,12.6)],black,36)
    loft([oval(0,0,h,q,q,32) for h,q in ((10,17.2),(13.4,17),(15,12),(15.6,5))],pale)
    for i in range(5):
        turned(0,0,[(14+i*.9,-18+i*5),(16+i*.8,-17.4+i*5),(14.4+i*.9,-15+i*5)],caps,28)

# --- Throttle ----------------------------------------------------------------------------------------------------------------------------
HUB = 153 # Height of the drum above the pivot.


def around(rows, coat, grooves=0, cut=0):
    """Body turned about the drum's axis from (place along it, radius), with ribs along its length."""
    n = grooves*4 if grooves else 64
    out = []
    for x,r in rows:
        ring = []
        for i in range(n):
            t = i*tau/n
            q = r-(cut if grooves and i%4 > 1 and r > 30 else 0)
            ring.append((x,q*cos(t),HUB+q*sin(t)))
        out.append(ring)
    solid(out,coat,not grooves)


with part('Throttle',-281,296,-735):
    # Ribbed sleeve, its rounded cap and the lip at the other end.
    around([(-81,29.4),(-79.6,31),(-6,31),(-4,30.6)],cover,52,1.3)
    around([(-94,3),(-93.4,12),(-91.4,20),(-87.6,26.4),(-83,30),(-79.8,30.6),(-79.6,29)],cover)
    around([(-6,30.2),(-5.4,32.6),(-3,33.6),(4,33.6)],cover)
    # The cheek that comes down from it, and the box behind.
    top = [(33.6*sin(t),HUB+33.6*cos(t)) for t in [(-1+i/14)*2.05 for i in range(29)]]
    outline = [(-17,64)]+[(-17,112)]+top+[(17,112),(17,64)]
    prism(outline,2,9,arm_,1.4)
    prism([(-15.4,64),(15.4,64),(16,100),(20,HUB-20),(-20,HUB-20),(-16,100)],-24,2.4,arm_,1.6)
    # Steel foot, and the blade that goes through the slot.
    prism([(-13,61),(13,61),(15,76),(-15,76)],-20.6,7,steel,1)
    prism([(-8,18),(8,18),(8,63),(-8,63)],-3.4,3.4,dusty,.6)
    # Bare metal along its corners.
    with local(9,0,0,tau/4), local(0,0,0,tau/4,'X'):
        chips(outline,.05,150,wide=1.3)
        for _ in range(26):
            y, z, a, long = dice.uniform(-15,12), dice.uniform(68,HUB+20), dice.gauss(.9,.7), dice.uniform(2,15)
            stroke(y,z,min(16,y+long*cos(a)),z+long*sin(a),.08,dice.uniform(.12,.3),dice.choice((bright,dusty,orange)))
        for y,z in ((-11,74),(11,74),(11,112),(-12,HUB-26),(13,HUB-24)):
            cross(y,z,1.9,0,dusty)
        # Hat under the thumb: a stem and a head with four horns.
        with local(-3,HUB+3,0):
            turned(0,0,[(12,0),(11.6,1.4),(10,2)],shroud,30)
            loft([oval(0,0,h,q,q,26) for h,q in ((0,9),(4,9),(5,7),(9,6.4))],dusty)
            rows = []
            for h,k in ((8.4,.72),(10,1),(14,1),(16.6,.86)):
                rows.append([(12.4*k*(1-.34*abs(sin(2*t))**1.4)*cos(t),12.4*k*(1-.34*abs(sin(2*t))**1.4)*sin(t),h) for t in [i*tau/40 for i in range(40)]])
            loft(rows,steel); loft([oval(0,0,h,q,q,18) for h,q in ((16,5.6),(17.4,5.2),(17.8,3.4))],dusty)
            for i in range(4):
                a = i*tau/4
                stroke(6*cos(a),6*sin(a),9.6*cos(a),9.6*sin(a),16.7,.7,rim)
        # Rocker below it.
        with local(3,HUB-31,0):
            slab(pill(0,0,16,11,2,3),black,1.6,2); slab(pill(0,0,12.6,7.6,1.6,3),steel,5,4); box(0,0,5.8,3,7,1,dusty,.4)
        push(-9,HUB-36,black,2.4,0,3.6)
    # Side toward the pilot: a grey slide, two bolts on tabs, a label.
    with local(-8,-15.9,0), local(0,0,0,tau/4,'X'):
        slab(pill(-1,HUB-52,24,9,1.6,3),dusty,7,7); chips(ccw(pill(-1,HUB-52,24,9,1.6,3)),7,12,bright)
        box(-1,HUB-52,8.2,19,2,1.4,steel,.4)
        for u,z in ((-11,HUB-40),(-11,HUB-68)):
            bolt(u,z,0,3.4)
        slab(pill(4,HUB-70,13,8,1,2),caps,.9,.8); say(4,HUB-70,'PC',2.6,1.2)
        for _ in range(20):
            a, long = dice.gauss(.3,.6), dice.uniform(2,9)
            u, z = dice.uniform(-13,2), dice.uniform(68,HUB-36)
            stroke(u,z,u+long*cos(a),z+long*sin(a),.1,dice.uniform(.12,.3),dice.choice((bright,dusty)))
    # Two buttons ahead, for the first finger.
    for x,z,c in ((-4,HUB+6,black),(-19,HUB+2,dusty)):
        with aimed((x,30.4,z),(0,1,.1)):
            turned(0,0,[(6.4,-3),(6.2,2),(5,2.8)],black,22); loft([oval(0,0,h,q,q,18) for h,q in ((0,4.4),(5,4.4),(6,3.4))],c)
    # Ribs and lip rubbed pale.
    for _ in range(130):
        i = dice.randrange(52)
        t = (i+.13)*tau/52
        if -.75 < cos(t) < .8 and sin(t) > -.5:
            x, long = dice.uniform(-78,-14), dice.uniform(1.4,13)
            p, q = Vector((x,31.08*cos(t),HUB+31.08*sin(t))), Vector((min(-7,x+long),31.08*cos(t),HUB+31.08*sin(t)))
            w = Vector((0,-sin(t),cos(t)))*.24
            plank([p-w,q-w,q+w,p+w],dice.choice((orange,dusty,orange)))
    for _ in range(40):
        t, d = dice.uniform(-.4,3.6), dice.uniform(.02,.2)**1.3
        r = 33.72
        a, b = Vector((0,r*cos(t),r*sin(t)+HUB)), Vector((0,r*cos(t+d),r*sin(t+d)+HUB))
        x = dice.choice((3.6,3.4,-2.4,dice.uniform(-2,3)))
        plank([b+Vector((x-.5,0,0)),a+Vector((x-.5,0,0)),a+Vector((x-.1,0,0)),b+Vector((x-.1,0,0))][::-1],dice.choice((steel,dusty,orange)))

# --- Right front board -----------------------------------------------------------------------------------------------------------------
with board():
    # Oxygen gauge under the rail, and its flow window.
    z = instrument(311,103,12.2,0,0,False)
    turn = lambda v: -130+26*v
    ticks(311,103,z,11.8,[turn(v) for v in range(11)],2.6,.6)
    ticks(311,103,z,11.8,[turn(v+.5) for v in range(10)],1.5,.35)
    ring_of(311,103,z,7.4,[(turn(v),v) for v in range(0,11,2)],2)
    for i in range(10): # Red near empty.
        a, b = radians(turn(i*.15)), radians(turn((i+1)*.15))
        stroke(311+10.9*sin(a),103+10.9*cos(a),311+10.9*sin(b),103+10.9*cos(b),z+.05,1.3,lens)
    say(311,106.6,'LOX',2,z); say(311,95.6,'LITRE',2,z)
    with part('Needle OXYGEN',311,103,z+.5):
        loft([[(u,v,d) for u,v in ((-.8,-2.6),(.8,-2.6),(.62,6),(0,10.4),(-.62,6))] for d in (0,.4)],ink,False)
    disk(311,103,z+1.6,1.7,.9,caps,14)
    for x,y in ((296.6,113),(326.6,96)):
        cross(x,y,1.7,0)
    opened(334,101,13,9,1.4,334,101,9,5,.8,2.4,3,black,shroud,2.4); box(334,101,1.2,8.8,2.4,.5,white)

    # Black unit: supplies above, the warnings below.
    field_([(263.4,.7),(393,.7),(393,88.6),(271,88.6),(264,83.6)],3,wear=50)
    scratches(266,390,72,86,10,3)
    window('PANNES',327.6,36.6,122,68,edge=1.8,low=1.1)
    say(270.6,84.4,'BATT\nREARM',2)
    for x in (281,302,321,340):
        say(x-7.4,82.6 if x > 281 else 78.4,'M',2.1); say(x-7.4,74.6,'A',2.1)
    for x,word in ((302,'TR'),(321,'ALT.1'),(340,'ALT.2')):
        say(x+5.4,75,word if len(word) < 4 else word[-1],2)
    lined([(291.6,87),(291.6,83),(289.6,79),(291.6,75),(291.6,72.8)],3.3,.6,False)
    push(358,79.4,dusty,2.8); say(367.4,79.4,'TEST',2)
    with local(281,79.4,0):
        turned(0,0,[(6.6,3),(6.4,5),(5,6),(3.4,5)],steel,20); disk(0,0,4.6,3.6,.6,shroud,14)
    with part('Switch BATT',281,79.4,5): # Its fat orange cap with a white ring.
        rod((0,0,-1),(0,0,10),2,bright,12)
        loft([oval(0,0,h,q,q,8) for h,q in ((9,3.6),(10.4,5.6),(18.6,6.2),(20.4,5.2))],orange,False)
        turned(0,0,[(4.4,20.5),(4.2,21),(2.3,21),(2.1,20.5)],white,22)
    tog(302,79.4,0,live='POWER',k=.72)
    tog(321,79.4,1,k=.72); tog(340,79.4,1,k=.72)
    for x,y in ((374,84),(388,79.4)):
        dzus(x,y,3)
    # White line round the lower lamps, on the border of the window.
    lined([(265.66,17),(265.66,1.66),(389.54,1.66),(389.54,10)],5.24,.42,False)

# --- Right deck: navigation unit on the slope ----------------------------------------------------------------------------------------------
with slope():
    x0, x1, y0, y1 = 263.6, 399, 3, 153
    solid([[(x0-min(e,1),y0-e,z),(x1+e,y0-e,z),(x1+e,y1+e*.3,z),(x0-min(e,1),y1+e*.3,z)] for z,e in ((-4,2),(5,1.4),(8,0))],black)
    chips([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],8,90,wide=1.2)
    with local(0,0,5):
        scratches(x0,x1,y0,112,40,3)
        for y in (10,78,116,146):
            dzus(269 if y != 78 else 268.6,y,3.6); dzus(393.4,y,3.6)
        window('PCN',331,136,118,26,edge=2.2,low=1.4)
        cross(300,118,1.7); cross(366,117.6,1.7)
        key(287,106,'PREP',13,12,2.1,coat=yellow,mat=caps,tall=6); key(325,107,'DEST',13,12,2.1,coat=yellow,mat=caps,tall=6)
        # The parameter wheel, its words in two half rings.
        pointer(300,74,40,10.4,h=14,coat=black)
        for a_,word,u,v in ((-150,'TR/VS',-19,-13),(-120,'D/RLT',-21,-6.4),(-90,'CP/PD',-21.4,.4),(-62,'ALT',-19,7),(-35,'L/G',-14,13),(-8,'RD/TD',-3,17.6),(28,'DL/DG',12,15),(55,'DALT',18.4,8.6),(82,'P/O',18,1.6),(112,'DEC',18,-5.4),(142,'DV/FV',15,-12.4)):
            a = radians(a_)
            stroke(300+sin(a)*12.4,74+cos(a)*12.4,300+sin(a)*14,74+cos(a)*14,3.3,.6,engraving)
            say(300+u,74+v,word,2)
        lined([(274,86),(272.4,84),(272.4,60),(274,58)],3.3,.5,False); lined([(309,95),(322.6,95),(322.6,58),(318,58)],3.3,.5,False)
        turn_say(275.4,96,'BUT',2,tau/4); turn_say(311,107,'CONT',2,-tau/4)
        # Brightness, with a white wedge.
        knob_(288,38,5.6,12,50); say(279,25.6,'TST',2.1); say(294,25.6,'LUM',2.1)
        plank([(297,32,3.3),(300.6,31,3.3),(299,45,3.3)],engraving)
        # Keys that light half green and half red.
        for x,y,word in ((331,84,'BAD'),(331,64,'REC'),(331,44,'MRQ'),(309,38,'VAL')):
            key(x,y,'',15,11,2)
            box(x-3.4,y,7.1,6.6,8.8,.6,green); box(x+3.4,y,7.1,6.6,8.8,.6,lens)
            turn_say(x+10.6,y,word,2,tau/4)
        # Keyboard on its own raised block.
        solid([[(344-e,20-e,z),(389+e,20-e,z),(389+e,109+e,z),(344-e,109+e,z)] for z,e in ((2.6,1.6),(6,1),(7,0))],caps)
        chips([(344,20),(389,20),(389,109),(344,109)],7,26)
        names = (('+\n1','N\n2','+\n3'),('W\n4','5','E\n6'),('-\n7','S\n8','-\n9'))
        for r,row in enumerate(names):
            for c,word in enumerate(row):
                key(351.6+c*14.8,98.6-r*22,word.replace('\n',' '),11.8,14,2.7,z=7,r=3)
        key(366.4,31,'0',11.8,14,3,z=7,r=3)
        for x,word in ((351.6,'EFF'),(381.2,'INS')):
            turned(x,31,[(8,7.1),(7.8,8.6),(6.8,9),(6.2,7.4)],shroud,24)
            loft([oval(x,31,h,q,q,24) for h,q in ((7,6),(11.4,6),(12.4,5.2))],yellow); say(x,31,word,2.1,12.6,caps)

# --- Right deck: the flat part ----------------------------------------------------------------------------------------------------------------
with deck():
    # Interrogator.
    unit(264,398,319,379,[(269,326),(269,372),(393,326),(393,372)],wear=46)
    pointer(286,356,-50,7.6,marks=((-90,'1'),(-60,'2'),(-30,'3/A'),(0,'C'),(30,'4')),size=2,far=4)
    say(280,340.6,'MODE 4',2.1); tog(286,331,0,k=.66); say(278.4,326,'G',2.1); say(293.6,326,'D',2.1)
    lined([(303,366),(303,369.4),(362,369.4),(362,366)],3.3,.8,False); lined([(303,343),(303,339.6),(331,339.6)],3.3,.8,False); lined([(334,339.6),(362,339.6),(362,343)],3.3,.8,False)
    lined([(308,365.6),(357,365.6)],3.3,.6,False)
    for i in range(4):
        digits(312+i*13.6,353,'0',7,10,size=.44)
    pointer(380,356,60,7.6,marks=((-60,''),(0,''),(60,'')),size=2)
    say(374,330,'INTRG',2.6); say(332,331,'MODE    CODE',2.1)

    # Jammer and decoys, with the thick red bracket between them.
    unit(264,398,256,317,[(269,263),(269,310),(393,263),(393,310)],wear=46)
    pointer(284,292,20,8.4,marks=((-50,'VEI'),(44,'')),size=2.1,far=4); say(293.4,306.4,'PCM',2.1)
    lined([(281.8,304.6),(286.2,304.6),(286.2,308.6),(281.8,308.6)],3.3,.5)
    say(286,265,'MODES',2.3)
    for x,word,lean in ((308,'BR',1),(322.4,'DA',1),(336.6,'D2M',0)):
        tog(x,289,lean,k=.76); say(x,266.6,word,2.3)
    for y,word in ((299,'T'),(289,'M'),(279.6,'A')):
        say(299.4,y,word,2.2)
    for a,b,c,d in ((346.4,312,346.4,262),(345.2,310.8,356,310.8),(345.2,263.2,360,263.2)):
        stroke(a,b,c,d,3.35,2.4,red)
    tog(356.6,291,1,k=.76); say(357,303.6,'AU',2); say(357,277.4,'S.A.',2); say(352,270.6,'A',2)
    pointer(379,289,-20,9,marks=[(-135+i*30,str((i+1)%10)) for i in range(10)],size=2.1,far=3.4)
    say(370,266,'LL',2.6)

    # Two radio aids side by side.
    unit(264,329.6,192,254,[(268.4,198),(268.4,248),(325,248)],wear=30); unit(331.4,398,192,254,[(336,198),(394,248),(336,248)],wear=30)
    say(297,248.4,'VOR.ILS',2.5); window('ILS',292,236,30,11,edge=2,low=1.2)
    turn_say(314.6,238,'TEST',2,-tau/4)
    pointer(283,210,-25,9,marks=((-60,'A'),(60,'M')),size=2.2,far=3.4,coat=ivory); pointer(313,214,30,9,marks=((-50,'HG'),(50,'BD')),size=2.1,far=3.4,coat=ivory)
    say(366,248.4,'TACAN',2.5); window('TACAN',351,236,24,11,edge=2,low=1.2)
    for x,y in ((352,210),(382,226)): # Concentric knobs, a white cross on each.
        turned(x,y,[(12.2,3.1),(12,4),(11,4.2)],shroud,30)
        rows = [[(x+q*(1-c*(i%2))*cos(i*tau/48),y+q*(1-c*(i%2))*sin(i*tau/48),h) for i in range(48)] for h,q,c in ((3.6,10.6,.05),(8,10.6,.05),(9,9.8,0),(9.1,7.6,0))]
        loft(rows,black)
        with local(x,y,0,.35 if x < 360 else -.2):
            loft([[(u*k,v*k,h) for u,v in pill(0,0,7,15.6,2,3)] for h,k in ((8,1),(18,.96),(19.2,.8))],soft,False)
            stroke(0,-5,0,5,19.3,1.1,ink); stroke(-2.2,1.4,2.2,1.4,19.32,1.1,ink)
    for x,y,word in ((341.6,223,'X'),(364.4,221.6,'Y'),(368.6,213,'A/A'),(372,207,'T/R'),(376.6,201,'REC'),(389,205,'OFF')):
        say(x,y,word,2.1)

    # Bare plate, then the inertial unit with the slot of its cartridge.
    unit(264,398,174,190,[(270,182),(392,182)],coat=unit_,wear=30,scratch=3)
    unit(264,398,128.6,172.4,[(269,135),(269,166),(393,135),(393,166)],wear=40)
    pointer(292,149,-30,9,marks=((-140,'SEC'),(-105,'NAV'),(-70,'ALCM'),(-35,'ALN'),(0,'TST'),(35,'CAL'),(70,'VEI'),(108,'AR')),size=2,far=3.6)
    opened(338,150.4,46,34,2,338,152,36,20,1.4,7,4,black,shroud,4.6); box(331,152,5,21,19,2.4,dusty,.8); box(349.6,152,3.8,13,19,1,soft,.4)
    cross(318,135.6,1.6,7); cross(358,135.6,1.6,7); cross(318,165,1.6,7); cross(358,165,1.6,7)
    pointer(380,151,10,7,marks=((-40,'STS'),(0,'N'),(60,'DCI'),(100,'CRV')),size=2,far=3.4)

    # Air of the cabin: a big knob on its dial, three toggles and two square yellow keys.
    unit(293,398,75,127,[(297.6,80),(297.6,122),(393.6,80),(393.6,122)],wear=36)
    for i in range(15):
        a = radians(-126+i*18)
        stroke(327+sin(a)*16.4,102+cos(a)*16.4,327+sin(a)*(19.4 if i%2 else 21),102+cos(a)*(19.4 if i%2 else 21),3.3,.9,engraving)
    with local(327,102,0):
        turned(0,0,[(15,3.1),(15,5),(14,6),(13,6)],black,40)
        with local(0,0,0,.5):
            rows = [[(q*(1-.16*abs(sin(1.5*t))**2)*cos(t),q*(1-.16*abs(sin(1.5*t))**2)*sin(t),h) for t in [i*tau/48 for i in range(48)]] for h,q in ((5,13),(14,12.6),(16.4,11))]
            loft(rows,soft); turned(0,0,[(6,16.4),(5.6,17),(4,17)],dusty,24)
            loft([[(u*k,v*k,h) for u,v in ((-3.4,2),(3.4,2),(0,12))] for h,k in ((16,1),(17.4,.92))],white,False)
    turn_say(304.4,108,'AUTO',2.2,tau/4); say(343,121.6,'C',2.4); say(343,82.6,'F',2.4); turn_say(350.6,102,'MANUEL',2,-tau/4)
    tog(363,113,1,k=.74); say(363,102.4,'COND',2.1); tog(383,113,1,k=.74); say(383,102.4,'DEPOLL',2.1); say(373,115,'M',2); say(373,109,'A',2)
    key(361,87,'C',14,13,3.2,coat=yellow,mat=caps,tall=4.4); key(379,87,'F',14,13,3.2,coat=yellow,mat=caps,tall=4.4)
    say(328,78.4,'CABINE',2.1)

    # Night vision, and the lights of the panels.
    unit(293,322,25,73.4,[(297.6,69)],wear=24)
    tog(306.6,48,0,live='NVG')
    slab(pill(306.6,64,15,8,1,2),caps,3.8,.8); say(306.6,64,'JVN',2.8,4); slab(pill(306.6,32,9,8,1,2),caps,3.8,.8); say(306.6,32,'N',2.8,4)
    unit(323.6,398,25,73.4,[(394,30),(394,69)],wear=30)
    for x,word,live in ((338,'PL DE BORD','FLOOD'),(362,'BANQUETTES',None),(384.6,'VOYANTS',None)):
        star(x,49,9.4,14,0 if live else 40*(1 if x < 370 else -1),n=6,live=live)
        for i in range(11): # Arrow that grows round the knob.
            a, b = radians(70+i*11), radians(81+i*11)
            stroke(x+11.4*sin(a),49+11.4*cos(a),x+11.4*sin(b),49+11.4*cos(b),3.3,.4+i*.07,engraving)
        say(x,67.4,word if x > 350 else 'U.V.',2); say(x-9,36.6,'+',3); say(x-4,61.6,'O',2)
    say(338,30.4,'PL DE BORD',2)

    # Start: pumps, the fire cock under its guard, and the starter beside its hinged cap.
    opened(345.5,1.4,105,44,3,345.5,1.4,99,38,4,10,9,plate,unit_,10)
    slab(ccw(pill(345.5,1.4,99.6,38.6,4,3)),unit_,1.6,1); scratches(298,394,-16,18,30,1.6)
    chips(pill(345.5,1.4,103,42,3,2),10,30)
    with local(0,0,-1.4):
        for x,word in ((306,'BP G'),(324,'BP D')):
            tog(x,4,1,k=.86); say(x,-9.6,word,2.4,3.3)
        say(315,13,'M',2.1)
        guard(343.6,2,12,30,3,0,.0); turn_say(343.6,2,'COUPE FEU',2,tau/4,19.6,caps)
        tog(363,3,0,live='START',tip=None); say(364,-11.6,'DEMARRAGE',2.3,3.3)
        # The round cap, open on its hinge.
        prism([(6,3),(12,3),(13,10),(8,11)],371,377,orange,.6)
        loft([oval(382,-1,h,q,q,32) for h,q in ((3.2,10.4),(6,10.8),(7.4,10.2),(7.8,8.4))],orange)
        chips([(382+10*cos(i*tau/16),-1+10*sin(i*tau/16)) for i in range(16)],7.5,16)

    # Circuit breakers.
    unit(264,398,-84,-23,[(268.6,-29),(268.6,-78),(393.4,-29),(393.4,-78)],wear=44)
    for i,word in enumerate(('C-FEU','IFF','V/UHF','VANNE\nCOND','CIE\nTRAIN','CDE\nTRAIN','ROB-BP','SIGNAL\nAV','SIGNAL\nAR')):
        x, y = 292+i%3*39, -38-i//3*18.6
        turned(x,y,[(6,3),(6,5),(5,6),(4,5.8)],dusty,20); loft([oval(x,y,h,q,q,18) for h,q in ((3,3.4),(11,3.4),(12,2.8))],caps); say(x,y,'3' if i%4 else '5',2.4,12.2)
        say(x+15.4,y,word,2.1)

    # Parking brake: the plate its arm comes through.
    slab(ccw(pill(277,53,25,146,2,2)),unit_,3,5); chips(ccw(pill(277,53,25,146,2,2)),3,40)
    for y in (-13,119):
        dzus(277,y,3.8)
    opened(276,34,15,40,4,276,34,9,32,4,5,1.6,steel,shroud,2.4); quad([(271,17,3.3),(281,17,3.3),(281,51,3.3),(271,51,3.3)],shroud,(0,0,1))
    turn_say(286.6,84,'FREIN PARKING',2.6,tau/4)

    # Map pocket: padded leather with a ring to pull it.
    unit(264,398,-240,-88,[(270,-94),(270,-234),(392,-94),(392,-234)],coat=unit_,wear=40)
    pocket = ccw(rounded([(280,-228),(384,-228),(384,-100),(280,-100)],14,5))
    cushion(pocket,3,17,8,hide)
    seam = [(332+(x-332)*.86,-164+(y+164)*.89) for x,y in pocket]
    for (a,b),(c,d) in zip(seam,seam[1:]+seam[:1]): # Stitches.
        long = hypot(c-a,d-b); n = max(1,round(long/5))
        for i in range(n):
            u, v = (i+.18)/n, (i+.78)/n
            stroke(a+(c-a)*u,b+(d-b)*u,a+(c-a)*v,b+(d-b)*v,17.1,.7,twine)
    prism([(-126,17),(-100,17),(-97,12),(-98,19),(-126,20.4)],322,342,hide,.8)
    rod((332,-117,20),(332,-117,22),4,brass,20)
    tube([(322,-128,20),(342,-128,20),(344,-136,19.4),(341,-145,19),(332,-149,18.8),(323,-145,19),(320,-136,19.4),(322,-128,20)],1.7,steel,10)
    # Aft: covers and plugs.
    unit(264,398,-340,-244,coat=unit_,wear=30,inset=(10,10))
    slab(pill(331,-292,92,60,5,3),plate,5,2.4)
    for u in (-38,38):
        for v in (-22,22):
            slotted(331+u,-292+v,3,5)
    say(331,-292,'PRISE ESSAIS',2.8,5.3)
    unit(264,398,-452,-344,coat=unit_,wear=30,inset=(10,10))
    for i in range(4):
        x, y = 304+i%2*54, -374-i//2*46
        turned(x,y,[(14,3.1),(14,5),(12,6),(11.4,10),(9.6,11),(8,10),(7.6,6)],steel if i%2 else brass,26)
        disk(x,y,7,7.8,1,shroud,20)
corrugated([(358,-374,DECK+8),(360,-372,DECK+40),(372,-350,DECK+56),(386,-300,DECK+52),(392,-240,DECK+44),(394,-150,DECK+40),(397,-118,DECK+37),(409,-102,DECK+36)],7.4,canvas,5,16)
with aimed((WALL,-103,DECK+36),(-1,0,0)): # Where it leaves through the wall.
    turned(0,0,[(14,0),(14,2.4),(12.6,3.6),(8.6,3.6),(8,1)],steel,30)

with part('Switch BRAKE',276,34,DECK+4):
    way = Vector((0,cos(.61),sin(.61)))
    at = lambda k: tuple(way*k)
    rod(at(-3),at(30),3.6,steel,14)
    rod(at(24),at(30),6.4,dusty,20)
    for i in range(9):
        k = 29+i*6.4
        for a,b,r,q in ((0,1.2,7.2,8.6),(1.2,4.6,8.6,8.6),(4.6,5.8,8.6,7.2),(5.8,6.4,7.2,7.2)):
            rod(at(k+a),at(k+b),r,rubber,22,q)
    rod(at(86.6),at(98),8.2,dusty,24); rod(at(98),at(99.6),8.2,steel,24,6.6)

# --- Fittings of the right wall ---------------------------------------------------------------------------------------------------------------
with inboard(1,0,0,WALL):
    for y,word in ((330,'ELECTRO-\nPOMPE'),(288,'AVERT\nSONORE')):
        slab(pill(-y,-640,32,46,3,3),unit_,3,4)
        for v in (-18,18):
            cross(-y-10,-640+v,1.8); cross(-y+10,-640+v,1.8)
        tog(-y,-635,1); slab(pill(-y,-656,22,10,1,2),caps,3.8,.8); say(-y,-656,word,2,4)
    slab(pill(-236,-640,34,58,3,3),unit_,3,4)
    guard(-236,-634,15,40,3,0,.1); slab(pill(-236,-663,20,7,1,2),caps,3.8,.8); say(-236,-663,'ANEMO',2.2,4)
    for y,z in ((420,-600),(200,-580),(180,-650),(120,-600),(60,-650),(0,-600),(-60,-650),(-180,-640)):
        bolt(-y,z,0,3.6)
    slab(pill(-90,-618,120,44,5,3),unit_,2.6,2.4)
    for u in (-50,50):
        for v in (-14,14):
            slotted(-90+u,-618+v,3,2.6)
    tube(arc([(-392,-600,5),(-300,-592,6),(-180,-606,6),(-60,-590,6),(60,-596,6),(300,-592,6)],6),3.4,rubber,10)
    for y in (350,210,90,-40,-200):
        box(-y,-598,10,8,20,5,steel,.6)
# Can of the standby compass, folded away under the rail.
with local(374,380,-576):
    loft([oval(0,0,h,q,q,48) for h,q in ((0,40),(1.6,43.6),(4,45),(10,45),(12.4,43.4),(13,40))],tin)
    turned(0,0,[(45.1,5.4),(45.7,6.4),(45.1,7.4)],shell,48)
    for i in range(10):
        a = i*tau/10
        disk(39*cos(a),39*sin(a),13.4,1.6,.6,rim,10)
    box(24,0,11,26,20,8,shell,2)

# --- Stick -------------------------------------------------------------------------------------------------------------------------------
FACE = Vector((-.10,-.80,.60)).normalized() # The way its head looks.
ACROSS = Vector((1,-.06,.13)); ACROSS = (ACROSS-FACE*ACROSS.dot(FACE)).normalized()
RISING = FACE.cross(ACROSS)
HEAD = np.array([ACROSS,RISING,FACE])
CROWN = Vector((-5,8,386))
SPINE = [(6,0,216,20.6),(6,-1,262,19.6),(4,4,305,18.4),(0,12,350,19.6)] # Place and radius.
STUB = ((2,0,304),(-27,-15,313))


def grip_(p):
    """Stout shaft that rises from a flared rest, a stub for the thumb, and a broad head."""
    body = None
    for (x,y,z,a),(u,v,w,b) in zip(SPINE,SPINE[1:]):
        for d in (-5,5): # Deeper than it is wide.
            piece = bone(p,(x,y+d,z),(u,v+d,w),a,b)
            body = piece if body is None else melt(body,piece,7)
    body = melt(body,ell(p,(7,-7,246),(18.6,23,26)),14) # Swell under the palm.
    body = melt(body,bone(p,*STUB,15,12.4),15)
    body = melt(body,ell(p,(2,24,286),(9,8,14)),9) # Ledges between the fingers.
    body = melt(body,ell(p,(4,23,246),(9,8,12)),9)
    # Rest for the hand: a sloping shelf, its near corner to the left.
    q = p-np.array((0,-2,206)); q = np.stack([q[:,0],q[:,1],q[:,2]+q[:,1]*.26-q[:,0]*.10],1)
    shelf = melt(ell(q,(4,2,0),(47,36,10.5)),brick(q,(-14,-14,-1),(27,24,8.4),7),10)
    body = melt(body,shelf,13)
    body = melt(body,bone(p,(3,0,196),(1,0,178),25,20),12)
    q = (p-np.array(CROWN))@HEAD.T
    head = melt(brick(q,(3,2,-19),(37,24,16),13),ell(q,(2,-4,-20),(30,29,20)),14)
    head = melt(head,brick(q,(-33,-1,-15),(14,23,15),9),6)
    head = melt(head,brick(q,(35,7,-19),(12,18,14),8),8)
    head = carve(head,np.linalg.norm(q-np.array((0,0,-88)),axis=1)-88,3)
    return melt(body,head,13)


def on_face(u, v):
    p, _ = land(grip_,CROWN+ACROSS*u+RISING*v+FACE*60,-FACE)
    return p


with local(0,420,-900):
    # Black box on the floor, a stepped rubber boot, the socket.
    solid([[(*p,z) for p in pill(0,0,w,h,r,4)] for z,w,h,r in ((-46,150,172,10),(-30,146,168,10),(-27,142,164,9))],black)
    chips(ccw(pill(0,0,142,164,9,4)),-27,50)
    for u in (-61,61):
        for v in (-72,-24,24,72):
            slotted(u,v,3.2,-27)
    box(0,-86,-30,64,6,10,dusty,1); bolt(-52,0,-27,3.4); bolt(52,0,-27,3.4)
    rows = []
    for i in range(4):
        a, z = 66-i*5, -27+i*6
        rows += [oval(0,0,z,a,a,52),oval(0,0,z+3.4,a-.4,a-.4,52),oval(0,0,z+5,a-2,a-2,52),oval(0,0,z+5.4,a-4.4,a-4.4,52)]
    rows_(rows,rubber,True)
    rows_([oval(0,0,-3.6,52,52,52),oval(0,0,-3.6,40,40,52)],rubber)
    turned(0,0,[(53,-4.4),(53,9),(52,11.6),(49.4,13),(45.6,13),(44.4,11.6),(44,2)],dusty,52)
    for i in range(6):
        cross(48.6*cos(i*tau/6+.2),48.6*sin(i*tau/6+.2),1.9,12.9)

with part('Stick',0,420,-900):
    ball = [(42.4*cos(a),42.4*sin(a)) for a in [radians(k) for k in range(-6,64,7)]]
    rows_([oval(0,0,z,r,r,44) for r,z in ball],rubber,True)
    # Tapered housing up to the collar, with cover plates on its sides.
    solid([[(*p,z) for p in pill(0,0,w,h,r,4)] for z,w,h,r in ((34,40,46,8),(40,46,52,8),(150,38,42,7),(156,34,38,7))],black,False)
    for a,off in ((0,-24.6),(-tau/4,-21.6),(tau/4,-21.6)):
        with local(0,0,0,a), local(0,off,0), local(0,0,0,tau/4-.045,'X'):
            slab(pill(0,96,26,76,2.4,2),graphite,1.8,2.6)
            for u in (-9.6,9.6):
                for v in (62,130):
                    cross(u,v,1.9,1.8)
    turned(0,0,[(18,154),(25.6,155),(27,157),(27.4,166),(26,169),(23,170),(21,169)],dusty,44)
    turned(0,0,[(27.5,160),(27.9,161),(27.5,162)],shroud,44)
    loft([oval(0,0,z,r,r,40) for z,r in ((166,19.6),(178,19.6))],steel)
    turned(0,0,[(20.4,171),(21,172),(20.4,173)],bright,40)
    pts = sculpt(grip_,(-62,-52,172),(66,66,424),3.4,graphite)
    rubbed(grip_,pts,150,(rim,rim,dusty),1.2)
    # Rubbed corners of the rest, like in a sleeve's way.
    for i in range(42):
        t = radians(dice.uniform(150,330))
        p, n = land(grip_,(4+90*cos(t),2+70*sin(t),211-70*sin(t)*.10),(-cos(t),-sin(t),-.10))
        flake(p+n*.12,n,(-sin(t),cos(t),0),dice.uniform(.8,3.6),dice.uniform(.3,.8),dice.choice((rim,dusty,steel)))
    # Seam of its two halves.
    for s in (-1,1):
        seam = []
        for i in range(22):
            z = 218+i*7
            y = next(b+(d-b)*(z-c)/(e-c) for (_,b,c,_),(_,d,e,_) in zip(SPINE,SPINE[1:]) if c <= z <= e) if z < 350 else 14
            q, _ = land(grip_,(s*70,y+4,z),(-s,0,0))
            seam.append(q)
        tube(seam[:19],.4,shroud,4)
    up = RISING
    with aimed(on_face(6,0)-FACE*1.2,FACE,up): # Round recess with a ribbed pyramid.
        turned(0,0,[(22.4,-2),(22,2.2),(21,2.8),(19.6,2.4),(19,.8),(1,.8)],graphite,48)
        turned(0,0,[(22.1,2.1),(21.4,2.75),(20.6,2.7)],rim,48)
        with local(0,0,0,-.16):
            for i in range(7):
                a, z = 12.8-i*1.75, .8+i*.95
                loft([[(u*a*k,v*a*k,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,k in ((z-.3,1),(z+.55,1),(z+.95,.95))],graphite,False)
            loft([oval(0,0,h,q,q,12) for h,q in ((6.4,1.7),(8.2,1.6),(8.8,.8))],dusty)
    with aimed(on_face(-34,10)-FACE*2,FACE,up): # Pale hat of four ways: a drum crossed by a groove.
        turned(0,0,[(13,-4),(12.6,2),(11.4,3.2),(10,3)],black,34)
        loft([oval(0,0,h,q,q,34) for h,q in ((0,9.4),(6,9.4),(7,8.6))],dusty)
        for s in (-1,1):
            solid([[(s*(1.4+8.2*k*cos(a)),8.4*k*sin(a),h) for a in [(i/12-.5)*tau/2 for i in range(13)]] for h,k in ((6.6,1),(12.4,1.04),(13.6,.99),(14.2,.88))],dusty)
        stroke(0,-6,0,6,7.1,1.6,shroud)
    with aimed(on_face(-31,-15)-FACE*1.4,FACE,up): # Button in a turquoise ring.
        turned(0,0,[(10.6,-4),(10.4,2.4),(9.4,3)],black,34)
        turned(0,0,[(9.7,2.2),(9.7,6.8),(8.8,8),(6.8,8),(6.2,6.4)],cyan,36)
        loft([oval(0,0,h,q,q,26) for h,q in ((2,5.9),(8.8,5.9),(9.8,5.2),(10,3.6))],white)
    # Red flap over the firing trigger on top, on its hinge.
    q = lambda u,v,w: tuple(CROWN+ACROSS*u+RISING*v+FACE*w)
    solid([[q(u,v,w) for u,v in rounded([(4,24),(22,24),(22,42),(4,42)],2,3)] for w in (-18,-17.2,-13.6,-12.8)],red)
    rod(q(2,25,-13),q(24,25,-13),2.6,steel,12)
    solid([[q(u,v,w) for u,v in pill(13,34,5,8,2,2)] for w in (-13,-12.2)],lens)
    # Lever that lies over the right shoulder of the head.
    path = arc([(33,25,-20),(33,22,-7),(33.4,12,0),(34,-2,1.4),(35,-15,-3),(35.4,-20,-11)],5)
    rows = []
    for i,p in enumerate(path):
        d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        n = Vector((1,0,0)).cross(d).normalized()
        k = 7.6+1.2*sin(i/len(path)*tau/2)
        rows.append([Vector(q(*(p+Vector((a,0,0))+n*b))) for a,b in ((-k,-1.7),(k,-1.7),(k+.5,0),(k-.8,1.7),(-k+.8,1.7),(-k-.5,0))])
    solid(rows,dusty)
    rod(q(24,23,-19),q(44,23,-19),3.4,steel,14)
    with aimed(on_face(24,-14)-FACE*1.4,FACE,up):
        turned(0,0,[(5.6,-2),(5.6,3),(4.4,4),(3,3.4)],cyan,24); disk(0,0,3.4,3.2,2,white,16)
    for u,v in ((-14,25),(24,17),(-12,-24),(-46,-6)): # Screws of the face.
        p, n = land(grip_,CROWN+ACROSS*u+RISING*v+FACE*60,-FACE)
        with aimed(p-n*.5,n,up):
            cross(0,0,1.8,0,rim)
    # Knurled button on the stub under the thumb.
    a, b = (Vector(p) for p in STUB)
    way = (b-a).normalized()
    p, n = land(grip_,b+way*50,-way)
    with aimed(p-way*2,way):
        turned(0,0,[(12.4,-7),(12,1.6),(10.8,3.2),(8.8,3.2),(8.2,1.4)],graphite,34); disk(0,0,1.8,8.6,1,shroud,24)
        loft([[(q*(1-c*(i%2))*cos(i*tau/40),q*(1-c*(i%2))*sin(i*tau/40),h) for i in range(40)] for h,q,c in ((1,5.4,0),(7,5.4,0),(7.4,8,.06),(12,8,.06),(13.2,7.2,0),(13.4,4,0))],dusty)
    # Second turquoise button further down, and the bolt beside it.
    way = Vector((-.86,-.50,.08)).normalized()
    p, n = land(grip_,Vector((4,-3,264))+way*70,-way)
    with aimed(p-n*1.6,n):
        turned(0,0,[(9.4,-3),(9.4,4),(8.2,5.4),(6.4,5.2),(6,3.6)],cyan,30)
        loft([oval(0,0,h,q,q,22) for h,q in ((1,5.6),(8,5.6),(9.4,4.8),(9.8,3))],white)
    p, n = land(grip_,Vector((4,-3,240))+way*70,-way)
    with aimed(p-n*.6,n):
        bolt(0,0,0,4,brass)
    # Trigger ahead, and the lever for the little finger with its spring plate.
    solid([[(a,b,c) for b,c in ((22,352),(36,350),(40,340),(38,326),(31,314),(28,318),(32,330),(30,338),(20,340))] for a in (-6,-5,5,6)],black)
    solid([[(a,b,c) for b,c in ((20,214),(34,216),(40,232),(41,262),(37,284),(33,284),(36,260),(34,236),(28,226),(20,226))] for a in (-3,-2,8,9)],dusty)
    with aimed((-38,2,190),(-1,-.2,.1)):
        solid([[(u,v,h) for u,v in ((-9,-12),(9,-12),(8,10),(-2,14),(-8,8))] for h in (-4,2,2.8)],dusty); cross(0,0,2,2.8)
    p, n = land(grip_,(8,-80,250),(0,1,0))
    with aimed(p+n*.3,n):
        say(0,0,'M 2',2.2,0,rim)
# Lead of the stick, in a cloth sleeve.
bundle([(58,470,-926),(54,456,-890),(44,444,-868),(36,452,-850)],6,2.2,[loom,rubber,rubber],2)


# --- What no eye sees ------------------------------------------------------------------------------------------------------------------
def drop_unseen(reach_=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing."""
    eyes = [Vector((x,y,z)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole = set()
    for _,_,first,end in moving:
        whole.update(range(first,end))
    solid_ = [i for i,look in enumerate(surfaces) if i not in whole and look[0] not in (ink,clear)]
    tree = BVHTree.FromPolygons(vertices,[faces[i] for i in solid_])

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

    place_, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if i in whole or shown(ids):
            place_[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    moving[:] = [(title,pivot,place_[first],place_[end-1]+1) for title,pivot,first,end in moving]
    lettering._cards[:] = [(place_[i],key_) for i,key_ in lettering._cards if i in place_]


def worn_grain(mesh, station, size, origin, scale, axes, patch):
    """Fine even grain with a little dust where units and nuts stand on the sheets. The kit's own map also
    prints the outlines of the throttle and the stick on what lies under them."""
    fixed = np.ones(len(mesh.polygons),bool)
    for _,_,first,end in moving:
        fixed[first:end] = False
    low = {shell,plate,steel,unit_,rim,soft,shroud,caps,black,dusty}
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons if fixed[p.index] and p.material_index in low and p.normal.z > .2])
    w, h = 768, 1024
    step = size[0]*scale/w
    xs, ys = [origin[0]+(i+.5)*step for i in range(w)], [origin[1]+(i+.5)*step for i in range(h)]
    z = np.full((h,w),np.nan,np.float32)
    for i,x in enumerate(xs):
        if .256 < abs(x) < .42:
            for j,y in enumerate(ys):
                if y < .58:
                    far = tree.ray_cast((x,y,0),(0,0,-1))[3]
                    z[j,i] = np.nan if far is None else -far
    z = np.nan_to_num(z,nan=-3)
    dirt = np.zeros_like(z)
    for radius,weight in ((1,.5),(3,.3),(6,.2)):
        for axis in (0,1):
            for way in (radius,-radius):
                rise = np.roll(z,way,axis)-z
                rise = np.where(rise > .03,0,rise) # What stands high does not lie on the sheet.
                dirt += weight*np.clip(rise/.004-.35,0,1)*.5
    dirt[z < -2] = 0
    dirt[np.array(ys) > .525] = 0 # The boards are too steep for a view from above.
    rng = np.random.default_rng(2000)
    noise = viper_finish.noise
    fine = .45+.016*noise(rng,(h,w),1)+.012*noise(rng,(h,w),3)+.012*noise(rng,(h,w),24)
    fine *= 1-np.clip(dirt,0,1)*(.28+.06*noise(rng,(h,w),5))
    return np.round(fine*96)/96


def baked(mesh, *rest):
    """A new layer gives each polygon a square of its own. Paints without a picture do not read it, so their
    corners meet in one point: that way neighbours share them and the file is a quarter smaller."""
    viper_finish.bake(mesh,*rest)
    windows = {i for title,_,first,end in moving if title.startswith('Screen') for i in range(first,end)}
    layer = mesh.uv_layers['Surface'].data
    for poly in mesh.polygons:
        if mesh.materials[poly.material_index].name not in viper_finish.COATINGS and poly.index not in windows:
            for i in poly.loop_indices:
                layer[i].uv = .5, .5


viper_finish.paint_map = worn_grain
tray_kit.bake = baked
print('# drawn:',sum(len(ids)-2 for ids in faces))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Mirage side consoles', str(Path(__file__).with_suffix('.glb')), 'Mirage', lit=True)

"""Sukhoi Su-57 sides: the teal consoles with their boards, the drum throttle and its quadrant, the small
display, the handle that throws off the canopy, the walls beside the feet and the centre stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tan, tau, hypot, radians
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

TEAL = '506b6f'
for coat,rgb in [(shell,TEAL),(plate,'557277'),(rail,'3a3d40'),(rim,'70777a'),(ivory,'c9ccc6'),(grip,'323437'),(rubber,'2b2d2f'),(red,'b03a22'),(nickel,'b9bcbe'),(safety,'cf9a1e'),(ink,'e6e8e4')]:
    recolor(coat,rgb)
palette[grip].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .42
steel = paint('Brushed steel', '9da2a5', .5, .4)
bright = paint('Machined edges', 'b4b8ba', .5, .36)
shroud = paint('Shroud', '151617', .02, .95, .02)
engraving = paint('Engraving', 'dfe2df', .0, .6)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
dial_ = paint('Instrument dial', '1a1b1c', .0, .7)
black = paint('Black enamel', '303235', .1, .44)
frame_black = paint('Powder coat', '34363a', .1, .5)
soft = paint('Bakelite', '3a3c3f', .04, .5)
caps = paint('Legend caps', '2d2f31', .0, .5)
leather = paint('Instrument rubber', '2b2f3c', .0, .55)
dark = paint('Side panels', '2a2d30', .12, .6)
gun = paint('Gunmetal', '787f81', .55, .22) # Polished by the hand.
grey = paint('Seat castings', '757b7e', .25, .5)
curtain = paint('Canvas seal', '26282a', .0, .95)
twine = paint('Trim', '8c8468', .0, .9)
loom = paint('Braided sleeve', '34363a', .0, .9)
navy = paint('Blue webbing', '2b3a50', .0, .85)
hose_ = paint('Vermilion', '83453a', .0, .6)
brass = paint('Brass', 'a98a4a', .5, .4)
lens = paint('Lens', '8e2a22', .0, .3)
pale = paint('Opal', 'cfd3d2', .0, .45)

INNER, OUTER, WELL = 273, 494, 290 # Edge of the consoles, their far side under the wall, recessed sheet below.
FAR, HIGH, DECK, BACK, NOSE = 600, -470, -590, -460, 1004
SLOPE = radians(40)
FOOT = FAR-(HIGH-DECK)/tan(SLOPE) # Where the slope meets the deck.
AHEAD = 622 # The boards end behind the panel.
BASE = -925
ROLL = 16
dice = Random(57)


def height(y):
    return HIGH-(FAR-y)*tan(SLOPE) if y > FOOT else DECK


def skirt(y):
    """Lower edge of the teal cheek under the edge of a console."""
    return height(y)-74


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


def rows_(rows, coat, smooth=False):
    """Sheet through closed outlines that face up when they go from the outer one inward."""
    first, n = len(vertices), len(rows[0])
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            face((p+i,p+j,p+n+j,p+n+i),coat,smooth)


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep, coat, wall=None, low=6):
    """Frame around an opening, its edges broken."""
    lay = lambda o, d: [(*p,d) for p in o]
    n = 4 if min(w,h) > 40 else 2
    o, i = pill(x,y,w,h,r,n), pill(x1,y1,w1,h1,r1,n)
    rows_([lay(o,z-low),lay(o,z-1),lay(pill(x,y,w-2,h-2,max(r-1,.4),n),z),lay(pill(x1,y1,w1+1.4,h1+1.4,r1+.7,n),z),lay(i,z-.7)],coat)
    rows_([lay(i,z-.7),lay(i,z-deep)],coat if wall is None else wall)


def rivet(x, y, z=0, r=2.6, coat=None, h=1, n=7):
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


def swage(x, y, long, angle=0, r=11, h=6, coat=None, n=7):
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
                face((a,a+n,a+n+1,a+1),dark if coat is None else coat,True)


def skin(sections, coat, toward, smooth=True):
    """Open sheet through rows of points, seen from the given side."""
    first, n = len(vertices), len(sections[0])
    for row in sections:
        vertices.extend(frame_() @ Vector(p) for p in row)
    k = max(range(n-1),key=lambda i: (Vector(sections[0][i+1])-Vector(sections[0][i])).length)
    a, b, c = (Vector(p) for p in (sections[0][k],sections[1][k],sections[0][k+1]))
    ahead = (b-a).cross(c-a).dot(Vector(toward)) > 0
    for i in range(len(sections)-1):
        for j in range(n-1):
            p = first+i*n+j
            four = (p,p+n,p+n+1,p+1)
            face(four if ahead else four[::-1],coat,smooth)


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
    """The board beside a knee: x is absolute, y runs aft from its front edge as negative."""
    with local(0,FAR,HIGH,SLOPE,'X'):
        yield


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


@contextmanager
def inboard(s, y=0, z=0, x=INNER):
    """Frame on an upright sheet beside the legs; its third axis points at the pilot."""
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


def chips(points, z, n, coat=None):
    """Bare metal along the corners of a panel, in short uneven pieces."""
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1][:2], points[i][:2]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 4:
            continue
        k, d = dice.random()*.9, dice.uniform(.8,8)**1.1/long
        nx, ny = -(b[1]-a[1])/long*1.05, (b[0]-a[0])/long*1.05
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.09,dice.uniform(.25,.8),coat or dice.choice((bright,steel,rim)))


def scratches(x0, x1, y0, y1, n, z=0, coat=None):
    """Hairlines of buckles and sleeves."""
    for _ in range(n):
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.gauss(0,.4), dice.uniform(1,3.6)**2
        stroke(x,y,x+long*cos(a),y+long*sin(a),z+.07,dice.uniform(.08,.18),coat or dice.choice((rim,steel,grey)))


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


# --- Fasteners and fields of the boards -----------------------------------------------------------------------------
def slotted(x, y, r=3.4, z=3, coat=None):
    """Painted screw, its slot worn bright."""
    turned(x,y,[(r*1.34,z+.08),(r*.98,z+.1)],shroud,12)
    loft([oval(x,y,d,q,q,12) for d,q in ((z,r),(z+.8,r),(z+1.4,r*.8))],steel if coat is None else coat)
    with local(x,y,z+1.5,(x*.7+y*1.3)):
        stroke(-r*.66,0,r*.66,0,0,.9,shroud)


def cross(x, y, r=2, z=3, coat=None):
    """Small cross-head screw."""
    loft([oval(x,y,z+d,q,q,10) for d,q in ((0,r),(.6,r),(1,r*.7))],steel if coat is None else coat)
    with local(x,y,z+1.08,x*.9+y):
        stroke(-r*.55,0,r*.55,0,0,r*.28,shroud); stroke(0,-r*.55,0,r*.55,0,r*.28,shroud)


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
        slotted(x,y,z=z,coat=dice.choice((plate,steel,rim)))


def area_(x0, x1, y0, y1, r=5, holds=None, z=3, coat=None, wear=36, inset=8):
    """Rectangular plate with a screw in each corner or at the given places."""
    x, y, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2-inset, (y1-y0)/2-inset
    field_(pill(x,y,abs(x1-x0),abs(y1-y0),r),z,[(x+i*a,y+j*b) for i in (-1,1) for j in (-1,1)] if holds is None else holds,coat,wear)
    scratches(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),round(abs(x1-x0)*abs(y1-y0)/900),z)


def words(x, y, title, size=2.4, z=3.3):
    say(x,y,title,size,z)


def lined(points, z=3.3, w=.8, closed=True):
    """Thin white line round a group."""
    for a,b in zip(points,points[1:]+(points[:1] if closed else [])):
        if hypot(b[0]-a[0],b[1]-a[1]) > .05:
            stroke(*a,*b,z,w,engraving)


def framed(x0, x1, y0, y1, z=3.3, gap=None):
    """White frame; `gap` leaves room for a word in its front edge."""
    if gap is None:
        return lined([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z)
    m = (x0+x1)/2
    lined([(m-gap/2,y1),(x0,y1),(x0,y0),(x1,y0),(x1,y1),(m+gap/2,y1)],z,closed=False)


# --- Controls ----------------------------------------------------------------------------------------------------------
def tog(x, y, tip=None, lean=1, live=None, k=1, z=3):
    """Switch in a steel nut, a sleeve of coloured plastic on its lever."""
    tip = safety if tip is None else tip
    turned(x,y,[(8.6*k,z+.1),(8.4*k,z+.7),(7.4*k,z+.8)],shroud,20)
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q*k,q*k,6)] for d,q in ((0,7),(1.9,7),(2.5,6.2))],steel,False)
    turned(x,y,[(5.4*k,z+2.2),(5.4*k,z+4),(4.6*k,z+4.7),(3.6*k,z+4)],bright,20)
    disk(x,y,z+3.4,4.2*k,.6,shroud,14)
    def lever_():
        loft([oval(0,0,h*k,q*k,q*k,14) for h,q in ((0,1.9),(9,2.3),(9.4,2.9),(10.4,2.9))],bright)
        loft([oval(0,0,h*k,q*k,q*k,18) for h,q in ((10,3.1),(10.6,3.5),(20,4.1),(22.4,3.9),(23.6,2.8),(24,1.2))],tip)
        for h in (13,15.6): # Grooves for the finger.
            turned(0,0,[(3.72*k+h*.018,h*k),(3.86*k+h*.018,(h+.5)*k),(3.72*k+h*.02,(h+1)*k)],tip,18)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.29,'X'):
            lever_()


def striped(x, y, lean=1, z=3, w=15, tall=25):
    """Broad flat switch with yellow and black stripes, in a dark box."""
    opened(x,y,w+9,24,2.4,x,y,w+2,16,1.4,z+3.4,6,caps,shroud,3.4)
    with local(x,y,z+1), local(0,0,0,-lean*.34,'X'):
        prism([(-2.6,0),(2.6,0),(3.2,tall-3),(2,tall),(-2,tall),(-3.2,tall-3)],-w/2,w/2,safety,.8)
        with local(0,0,tall+.06):
            for i in range(3):
                stroke(-w/2+3+i*4.4,-1.6,-w/2+4.6+i*4.4,1.6,0,1.7,caps)
        for side_ in (-1,1): # The broad sides carry the stripes too.
            with aimed((0,side_*3.36,tall*.52),(0,side_,-.027)):
                for i in range(3):
                    stroke(-w/2+2.8+i*4.6,-7.6,-w/2+5.2+i*4.6,7.6,.1,2,caps)


def key(x, y, title='', w=18, h=18, size=2.5, z=3, coat=None, mat=None, tall=5.4):
    """Square key with a hollow top in a black frame."""
    opened(x,y,w+4,h+4,2,x,y,w+.8,h+.8,1.2,z+2.2,3,soft,shroud,2.2)
    lay = lambda e, d, r: [(*p,z+d) for p in pill(x,y,w-e,h-e,r,2)]
    coat = caps if coat is None else coat
    loft([lay(0,0,1.6),lay(0,tall-1,1.6),lay(1.6,tall,1.4)],coat,False)
    lined_ = lay(3,tall+.1,1.2)
    rows_([lined_,[(p[0],p[1],p[2]) for p in lay(3.8,tall+.1,1)]],rim)
    if title:
        say(x,y,title,size,z+tall+.16,ink if mat is None else mat)


def push(x, y, coat=None, r=5, z=3, tall=6):
    """Round button in a steel ring."""
    turned(x,y,[(r+4,z+.1),(r+3.8,z+.8),(r+3,z+1)],shroud,24)
    turned(x,y,[(r+3,z),(r+3,z+2.4),(r+2.2,z+3.4),(r+1,z+3.2),(r+.4,z+1)],steel,28)
    loft([oval(x,y,h,q,q,24) for h,q in ((z,r),(z+tall-1.2,r),(z+tall-.4,r*.86),(z+tall,r*.5))],ivory if coat is None else coat)


def pointer(x, y, angle=0, r=10, live=None, z=3, marks=(), arc_=None, size=2.2):
    """Black skirt crossed by a pointed bar with a white line; `marks` are (degrees, word, right, up)."""
    for a_,word,u,v in marks:
        a = radians(a_)
        stroke(x+sin(a)*(r+2.4),y+cos(a)*(r+2.4),x+sin(a)*(r+6),y+cos(a)*(r+6),z+.3,.9,engraving)
        if word:
            say(x+u,y+v,word,size,z+.3)
    if arc_: # Ticks that grow from the first to the last.
        for i in range(arc_):
            a = radians(-115+230*i/(arc_-1))
            stroke(x+sin(a)*(r+2.6),y+cos(a)*(r+2.6),x+sin(a)*(r+4.6+i*.22),y+cos(a)*(r+4.6+i*.22),z+.3,.5+i*.05,engraving)
    turned(x,y,[(r+1.8,z+.1),(r+1.6,z+.8),(r+.6,z+.9)],shroud,28)
    def body():
        rows = []
        for d,k,cut in ((0,1,.0),(.6,1,.05),(4.4,1,.05),(5,.94,.0),(5.4,.84,.0)):
            rows.append([(r*k*(1-cut*(i%2))*cos(i*tau/44),r*k*(1-cut*(i%2))*sin(i*tau/44),d) for i in range(44)])
        loft(rows,black)
        w = r*.34
        pts = [(-w,-r*.9),(w,-r*.9),(w*1.1,r*.45),(w*.3,r*1.06),(-w*.3,r*1.06),(-w*1.1,r*.45)]
        loft([[(u*k,v*e,d) for u,v in pts] for d,k,e in ((4.4,1.12,1),(14,1,.98),(15.4,.74,.93))],black,False)
        stroke(0,-r*.05,0,r*.9,15.5,1.5,ink)
        stroke(0,r*.86,0,r*1.0,5.6,1.4,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-radians(angle)):
            body()


def small_knob(x, y, r=5.4, z=3, coat=None, angle=0, tall=11):
    turned(x,y,[(r+2.4,z+.1),(r+2.2,z+1),(r+.6,z+1.2)],steel,22)
    rows = []
    for d,k,cut in ((.6,1,.1),(tall-1,.92,.1),(tall,.8,.02)):
        rows.append([(x+r*k*(1-cut*(i%2))*cos(i*tau/28),y+r*k*(1-cut*(i%2))*sin(i*tau/28),z+d) for i in range(28)])
    loft(rows,black if coat is None else coat)
    stroke(x,y,x-sin(angle)*r*.7,y+cos(angle)*r*.7,z+tall+.1,1.1,ink)


def guard(x, y, w=16, long=34, z=3, turn=0, lift=.08, coat=None):
    """Red cover folded over a switch, hinged at its aft end."""
    with local(x,y,z,turn):
        slab(pill(0,0,w+6,long+8,2,2),black,1.4,2.4)
        for u in (-1,1):
            prism([(-long/2-3,1),(-long/2+7,1),(-long/2+6,8),(-long/2+1,9),(-long/2-3,7)],u*(w/2+1.6)-.8,u*(w/2+1.6)+.8,steel,.3)
        rod((-w/2-3,-long/2+1,5.4),(w/2+3,-long/2+1,5.4),1.8,bright,10)
        with local(0,-long/2+1,5), local(0,0,0,lift,'X'):
            k = long/34
            side = [(-3*k,-1),(-2*k,6),(3*k,9.4),(9*k,10.4),(25*k,12),(31*k,11.8),(35*k,8),(35*k,3),(31*k,4),(28*k,-3),(5*k,-3)]
            prism(side,-w/2,w/2,red if coat is None else coat,1.3)


def rocker(x, y, w, h, z=3, lean=.12, kind='red', turn=0):
    """Black rocker: two red windows, or one white half."""
    with local(x,y,0,turn):
        opened(0,0,w+6,h+6,2,0,0,w+1,h+1.4,1,z+2.4,3,soft,shroud,2.4)
        with local(0,0,z+2.6), local(0,0,0,lean,'X'):
            side = [(-h/2,-5),(h/2,-5),(h/2,5),(h/2-2.4,7.6),(1.6,5.6),(-1.6,5.6),(-h/2+2.4,7.6),(-h/2,5)]
            prism(side,-w/2,w/2,caps,.7)
            tilt = 2/(h/2-4)
            for s in (-1,1):
                with local(0,s*h*.26,6.72), local(0,0,0,s*tilt*.93,'X'):
                    if kind == 'red':
                        box(0,0,.4,w*.62,h*.24,.8,pale,.5); box(0,0,.6,w*.44,h*.15,.8,lens,.4)
                    elif s > 0:
                        box(0,0,.5,w*.86,h*.36,1,pale,.6)
                    else:
                        for i in range(3):
                            box(0,(i-1)*h*.1,.5,w*.7,h*.04,1,soft,.2)


def breaker(x, y, title, z=3, out=False, ring=None):
    """Push-button breaker with its rating ring."""
    turned(x,y,[(6.6,z),(6.6,z+1.6),(5.6,z+2.4),(4.3,z+2)],steel,18)
    top = 10 if out else 7
    loft([oval(x,y,z+h,q,q,14) for h,q in ((0,3.8),(top-1,3.8),(top,3.1))],caps)
    disk(x,y,z+top+.2,2.3,.5,ivory if ring is None else ring,12)
    say(x,y-10,title,2.1,z+.3)


def seal(points, r, coat, n=10):
    tube(arc(points,5),r,coat,n)


def clamp(p, way, w, across=(0,0,1), coat=None):
    """Band that holds a pipe; `way` points from the wall to the pilot."""
    with aimed(p,way,across):
        slab(pill(0,0,10,w,2,2),steel if coat is None else coat,2,2)
        for v in (-w/2+3.4,w/2-3.4):
            cross(0,v,1.9,2)


# --- Shell --------------------------------------------------------------------------------------------------------------
turns = [(INNER+ROLL*(1-sin(t)),ROLL*(1-cos(t))) for t in [i*tau/4/6 for i in range(7)]] # Way in and drop.
stations = [AHEAD,FAR,560,510,FOOT,400,300,200,100,0,-100,-200,-300,-400,BACK]
for s in (-1,1):
    for a,b in zip(stations,stations[1:]):
        up = (0,-sin(SLOPE),cos(SLOPE)) if b >= FOOT else (0,0,1)
        for x0,x1 in ((OUTER,440),(440,380),(380,330),(330,INNER+ROLL)):
            quad([(s*x0,a,height(a)),(s*x0,b,height(b)),(s*x1,b,height(b)),(s*x1,a,height(a))],shell,up)
        skin([[(s*x,y,height(y)-d) for x,d in turns] for y in (a,b)],shell,(-s,0,1))
        quad([(s*INNER,a,height(a)-ROLL),(s*INNER,b,height(b)-ROLL),(s*INNER,b,skirt(b)),(s*INNER,a,skirt(a))],shell,(-s,0,0))
        # Hem of the cheek, turned in and up again.
        quad([(s*INNER,a,skirt(a)),(s*INNER,b,skirt(b)),(s*(INNER+7),b,skirt(b)),(s*(INNER+7),a,skirt(a))],shell,(0,0,-1))
        quad([(s*(INNER+7),a,skirt(a)),(s*(INNER+7),b,skirt(b)),(s*(INNER+7),b,skirt(b)+24),(s*(INNER+7),a,skirt(a)+24)],dark,(s,0,0))
    for y,way in ((AHEAD,1),(AHEAD-3,-1)): # Front end of the console, behind the panel.
        quad([(s*INNER,y,skirt(y)),(s*OUTER,y,skirt(y)),(s*OUTER,y,height(y)-ROLL),(s*INNER,y,height(y)-ROLL)],dark,(0,way,0))
        quad([(s*(INNER+ROLL),y,height(y)-ROLL),(s*OUTER,y,height(y)-ROLL),(s*OUTER,y,height(y)),(s*(INNER+ROLL),y,height(y))],dark,(0,way,0))
    # Recessed sheet beside the legs, and the lining that keeps the sun out of the boxes.
    ys = [NOSE+4,900,800,700,646,AHEAD-1,FAR,FOOT,300,150,0,-150,-300,BACK-10]
    lid = lambda y: -396 if y >= 646 else height(y)-22
    for a,b in zip(ys,ys[1:]):
        for x,way in ((WELL,-s),(WELL+15,s)):
            quad([(s*x,a,BASE-4),(s*x,b,BASE-4),(s*x,b,lid(b)),(s*x,a,lid(a))],dark,(way,0,0))
        side = lambda y: -394 if y >= 646 else height(y)+2
        quad([(s*(OUTER+13),a,-930),(s*(OUTER+13),b,-930),(s*(OUTER+13),b,side(b)),(s*(OUTER+13),a,side(a))],dark,(s,0,0))
        quad([(s*262,a,-930),(s*262,b,-930),(s*(OUTER+13),b,-930),(s*(OUTER+13),a,-930)],dark,(0,0,-1))
        quad([(s*262,a,-912),(s*262,b,-912),(s*(WELL+4),b,-912),(s*(WELL+4),a,-912)],dark,(0,0,1))
        if b >= AHEAD-1: # Lid under and behind the panel.
            for d,way in ((0,1),(-8,-1)):
                quad([(s*(INNER+2),a,side(a)+d),(s*(INNER+2),b,side(b)+d),(s*(OUTER+13),b,side(b)+d),(s*(OUTER+13),a,side(a)+d)],dark,(0,-.3*way,way))
    for y,x0,x1,z1,way in ((NOSE+4,262,OUTER+13,-394,1),(NOSE+1,262,WELL+4,-398,-1),(BACK-10,262,OUTER+13,DECK+2,-1)):
        quad([(s*x0,y,-930),(s*x1,y,-930),(s*x1,y,z1),(s*x0,y,z1)],dark,(0,way,0))
    # Rubbed line along the bend, where legs and sleeves pass.
    for _ in range(44):
        y = dice.choice((dice.uniform(-60,480),dice.gauss(330,60)))
        x, d = turns[dice.randrange(1,5)]
        n = Vector((-s*(1-(x-INNER)/ROLL)-.01*s,0,1-d/ROLL)).normalized()
        flake(Vector((s*x,y,height(y)-d))+n*.35,n,(0,1,.84 if y > FOOT else 0),dice.uniform(1.5,8),dice.uniform(.2,.5),dice.choice((steel,rim,rim)))
    # Screws of the edge.
    with board():
        for i in range(6 if s > 0 else 3):
            slotted(s*(INNER+ROLL+5),-8-i*22.6,2.3,.2,dice.choice((steel,shell,bright)))
    # Teal cheek: rivets above its hem.
    for y in [590-i*31 for i in range(33)]:
        with inboard(s,y,skirt(y)+8):
            rivet(0,0,.05,2.3,dice.choice((shell,shell,steel)))
    for y in (470,214,-20,-250): # Joints of the cheek, with their straps.
        z0, z1 = max(skirt(y-10),skirt(y+10))+3, min(height(y-10),height(y+10))-ROLL-3
        with inboard(s,y,(z0+z1)/2):
            slab(pill(0,0,20,z1-z0,2,2),shell,1.8,1.8)
            for u in (-6,6):
                for v in (-18,0,18):
                    rivet(u,v,1.8,1.9,dice.choice((shell,steel)))
    # Curtain that hangs from the hem.
    folds = []
    for i in range(171):
        y = 612-i*6.3
        w = cos(i*tau/7.3)+.45*cos(i*tau/17+1+s)
        k = lambda d: s*(281-d*w)
        top = skirt(y)+14
        folds.append([(k(1.2),y,top),(k(2.8),y,top-46),(k(4),y+1.5*w,(top+BASE)/2-20),(k(4.4),y+2*w,-840),(k(3.6),y,-913)])
    skin(folds,curtain,(-s,0,0))

# --- Walls beside the feet --------------------------------------------------------------------------------------------------------
for s in (-1,1):
    g = lambda y: -s*y
    with inboard(s,x=WELL):
        slab(ccw(pill(g(812),-659,356,486,10,3)),dark,2,1.6)
        for i in range(9):
            swage(g(806),-452-i*52,316,0,11,6)
        for y in (640,984):
            for i in range(21):
                rivet(g(y),-428-i*23,2,2.4,dice.choice((dark,dark,steel)))
        for i in range(15):
            for z in (-422,-896):
                rivet(g(652+i*23),z,2,2.4,dice.choice((dark,dark,steel)))
    line = lambda y,z,x=279: (s*x,y,z)
    seal([line(626,-470),line(640,-560),line(676,-690),line(690,-800),line(668,-905)],3.6,grey)
    seal([line(640,-430),line(660,-560),line(700,-690),line(714,-800),line(694,-905)],3.6,grey)
    seal([line(700,-410),line(730,-540),line(836,-620),line(872,-740),line(880,-905)],4.2,rubber)
    bundle([line(740,-404),line(772,-500),line(884,-572),line(930,-700),line(936,-905)],7,1.9,[rubber,loom,navy,rubber,loom],9,5)
    bundle([line(640,-866),line(740,-852),line(860,-862),line(996,-850)],7,1.9,[rubber,loom,rubber,navy],6,5)
    for y,z,across,w in ((650,-558,(0,.3,-1),44),(695,-744,(0,.1,-1),44),(766,-548,(0,1,-1),30),(908,-640,(0,1,-1),30),(934,-800,(0,0,1),30),(800,-856,(0,0,1),30)):
        clamp((s*(275-(1 if w < 40 else 0)),y,z),(-s,0,0),w,Vector((-s,0,0)).cross(Vector(across)) if w >= 40 else (0,.7,.7))
    # Box with plugs, low on the wall.
    with inboard(s,792,-744,WELL):
        slab(pill(0,0,84,58,4,3),black,14,14)
        for u in (-34,34):
            for v in (-21,21):
                cross(u,v,2.4,14)
        for u in (-18,6):
            turned(u,2,[(9,14),(9,19),(7.6,20),(6,16)],steel,20)
            disk(u,2,17,6,2,shroud,16)

# --- Left board --------------------------------------------------------------------------------------------------------------------
with board():
    pts = rounded([(-484,-7),(-332,-7),(-298,-32),(-296,-60),(-299,-162),(-306,-172),(-484,-172)],8,4)
    field_(pts,4,((-476,-15),(-338,-15),(-306,-44),(-314,-165),(-476,-164),(-427,-124)),shell,80,8)
    scratches(-480,-330,-168,-10,60,4)
    with local(0,0,1): # The functions draw on a plate of 3 mm. The quarter panel hides the front of the middle.
        words(-464,-18,'ПОЖАР\nКРАН',2.2)
        rocker(-464,-45,15,30)
        words(-464,-68,'ЗАКР',2.2)
        guard(-432,-40,16,34)
        words(-432,-14,'СБРОС',2.2)
        # Socket with a light ring.
        turned(-469,-97,[(11.6,3.1),(11.4,4.4),(10,5.2),(8.6,5),(8.2,3.4)],bright,30)
        turned(-469,-97,[(8.3,3.3),(8,4.4),(6.8,4.6),(6.4,3.4)],soft,26)
        turned(-469,-97,[(6.4,3.4),(5.4,2.4),(2.6,2.2)],shroud,20)
        loft([oval(-469,-97,h,q,q,14) for h,q in ((3,2.6),(5.4,2.4),(6.2,1.4))],brass)
        words(-469,-80,'КОНТР',2.2)
        # Thin white frames: the selector, then the row of switches.
        framed(-454,-414,-114,-70)
        words(-434,-75.6,'РЕЖИМ',2.2)
        pointer(-434,-94,-38,9.4,marks=((-52,'',0,0),(0,'',0,0),(52,'',0,0)))
        words(-449,-108,'НАВ',2.1); words(-419,-108,'РУЧ',2.1)
        for x,t,coat in ((-467,'ЩИТКИ',ivory),(-441,'ТРИММЕР',safety)):
            tog(x,-144,coat,-1 if coat == ivory else 1); words(x,-126,t,2.1)
        words(-454,-163,'АВТ',2.2)
        # Keys, then the two switches of the start-up.
        for x,y,t in ((-404,-122,'СВЯЗЬ'),(-381,-122,'ПРМ'),(-404,-145,'ВЫЗОВ'),(-381,-145,'ПРД')):
            key(x,y,t,18,18,2.3)
        lined([(-367,-117),(-322,-117),(-324,-163),(-367,-163)])
        for x,t,live in ((-356,'РЛС','RADAR'),(-334,'ФАРЫ','LIGHTS')):
            words(x,-122.6,t,2.5); tog(x,-140,live=live); words(x,-158,'ОТКЛ',2.1)
        words(-344,-167.6,'УПРАВЛЕНИЕ',2.1)
    for i,t in enumerate(('ПРИЦ','ПУСК','КАРТА','СБРОС')):
        key(-307.4-i*1.6,-72-i*22,t,16,17,2.1,4)

# --- Left deck ----------------------------------------------------------------------------------------------------------------------
PIVOT = Vector((-330,330,-596))
with deck():
    # Bare sheet beside the lever: joints and screws.
    for a,b in (((-350,454),(-350,268)),((-484,268),(-350,268))):
        stroke(*a,*b,.15,1,shroud)
    for x,y in ((-362,446),(-362,392),(-362,336),(-362,280),(-420,446),(-470,446),(-478,380),(-478,310),(-430,280)):
        slotted(x,y,2.6,.2,dice.choice((shell,steel,rim)))
    scratches(-480,-352,275,450,60,.1)
    # Quadrant: a sector of a drum with three ribs; the lever runs in the first of its two slots.
    arc_ = lambda r,a0,a1,n=16: [(330+r*sin(a0+(a1-a0)*i/n),-6+r*cos(a0+(a1-a0)*i/n)) for i in range(n+1)]
    END = 1.47
    def band(x0, x1, r, coat, a0=-END, a1=END, n=26):
        """Curved strip, one row of faces, seen from above."""
        rows = arc_(r,a0,a1,n)
        first = len(vertices)
        vertices.extend(frame_() @ Vector((x,y,z)) for y,z in rows for x in (x0,x1))
        for i in range(n):
            p = first+i*2
            face((p,p+1,p+3,p+2),coat,True)
    def cheek_(x, r0, r1, way, coat, a0=-END, a1=END, n=26):
        """Side of a rib or of a slot, between two radii."""
        outer, inner = arc_(r1,a0,a1,n), arc_(r0,a0,a1,n)
        for i in range(n):
            quad([(x,*inner[i]),(x,*inner[i+1]),(x,*outer[i+1]),(x,*outer[i])],coat,(way,0,0))
    SLOT = .78
    for x0,x1 in ((-346,-338),(-322,-311),(-297,-286)):
        band(x0+.8,x1-.8,68,shell); band(x0,x0+.8,67.4,shell); band(x1-.8,x1,67.4,shell)
        cheek_(x0,52,67.4,-1,shell); cheek_(x1,52,67.4,1,shell)
        for _ in range(12):
            a = dice.uniform(-.9,1.2)
            flake((dice.choice((x0+1.2,x1-1.2)),330+68.12*sin(a),-6+68.12*cos(a)),(0,sin(a),cos(a)),(0,cos(a),-sin(a)),dice.uniform(.8,5),dice.uniform(.15,.35),dice.choice((rim,steel)))
    for x0,x1 in ((-338,-322),(-311,-297)):
        band(x0,x1,63,plate,-END,-SLOT,10); band(x0,x1,63,plate,SLOT,END,10); band(x0,x1,50,shroud,-SLOT,SLOT,16)
        for a in (-SLOT,SLOT):
            quad([(x,330+r*sin(a),-6+r*cos(a)) for x,r in ((x0,49),(x1,49),(x1,63),(x0,63))],shroud,(0,-a,.2))
        for a in (-1.05,1.05):
            with aimed((x0/2+x1/2,330+63*sin(a),-6+63*cos(a)),(0,sin(a),cos(a)),(0,cos(a),-sin(a))):
                cross(0,0,2.4,0)
    for x,way in ((-346,-1),(-286,1)): # Outer cheeks down to the deck.
        cheek_(x,2,52,way,shell)
        for a in (-1.1,-.5,.1,.7,1.15):
            with aimed((x,330+44*sin(a),-6+44*cos(a)),(way,0,0)):
                rivet(0,0,.05,2.2,steel)
    for y0,y1 in ((396,420),(254.6,264)):
        slab(pill(-316,(y0+y1)/2,62,y1-y0,2,2),shell,2.6,3)
    for x in (-338,-316,-294):
        slotted(x,409,2.6,2.6)
    with aimed((-316,330+68*sin(.95),-6+68*cos(.95)),(0,sin(.95),cos(.95)),(0,cos(.95),-sin(.95))):
        say(0,0,'МАКС',2.2,.2)
    with aimed((-316,330-68*sin(.62),-6+68*cos(.62)),(0,-sin(.62),cos(.62)),(0,cos(.62),sin(.62))):
        say(0,0,'МГ',2.2,.2)

    # Outboard plate: the red knob, the striped stops of the engines.
    area_(-484,-386,158,262)
    words(-420,253,'АВАРИЙНЫЙ ОСТАНОВ',2.2)
    framed(-474,-428,170,246)
    striped(-451,226,-1); words(-451,209,'СТОП ЛЕВ',2.1)
    striped(-451,190,1); words(-451,174,'СТОП ПРАВ',2.1)
    turned(-406,218,[(15,3.1),(14.6,4),(10,4.4)],shroud,32)
    loft([oval(-406,218,h,q,q,24) for h,q in ((3,8),(9,8))],steel)
    star_ = lambda r,h: [(-406+r*(1+.05*cos(i*tau/6))*cos(i*tau/48),218+r*(1+.05*cos(i*tau/6))*sin(i*tau/48),h) for i in range(48)]
    loft([star_(12,8.6),star_(14.4,10),star_(14.6,19),star_(13.4,21.6),star_(10.8,22.6)],red)
    say(-406,218,'АВАР',3,22.75)
    words(-406,197,'ТЯНУТЬ',2.1)
    slotted(-406,176,3,3,rim)
    # Inboard plate: power, start and parking brake.
    area_(-382,-292,158,251,5,((-375,244),(-299,244),(-375,165),(-342,165)))
    framed(-377,-297,199,238.6,gap=30); words(-337,238.6,'ПИТАНИЕ',2.3)
    for x,t,live in ((-364,'АККУМ','BATT'),(-337,'ГЕНЕР','POWER'),(-310,'ЗАПУСК','START')):
        tog(x,214,live=live); words(x,231.6,t,2.2)
    for x,t in ((-366,'ЛЕВ'),(-346,'ПРАВ')):
        key(x,181,t,15,15,2.1)
    words(-356,194.6,'ПРОКРУТКА',2)
    lined([(-333,195),(-333,162)],closed=False)
    words(-313,192.4,'СТОЯН ТОРМОЗ',2.1)
    tog(-313,175,red,live='BRAKE')

    # Four big rockers and the white cap at the wall.
    area_(-484,-392,24,154)
    words(-430,146,'ОБОГРЕВ',2.6)
    framed(-464,-400,34,139)
    for i,t in enumerate(('СТЕКЛО','ПВД','АНТЕННА','РЕЗЕРВ')):
        rocker(-426,126-i*26,16,34,lean=-.12 if i%2 else .12,kind='white',turn=tau/4)
        words(-456,126-i*26,t[:3],2.3)
    turned(-472,86,[(9,3.1),(8.8,4.4),(7,4.8)],shroud,26)
    cushion([(x,y) for x,y,_ in oval(-472,86,0,8.4,8.4,28)],3,13,3.4,pale)
    # Dense board of small switches and knobs, a red guard in its middle.
    area_(-388,-292,24,154,holds=((-381,147),(-299,147),(-381,31),(-299,31)))
    words(-340,146,'ТОПЛИВО',2.6)
    framed(-382,-298,108,139)
    for i,t in enumerate(('НАСОС','КОЛЬЦ','ПЕРЕК')):
        tog(-368+i*28,120,(ivory,safety,ivory)[i],(1,-1,1)[i],k=.82); words(-368+i*28,134,t,2.1)
    guard(-368,82,14,30); words(-368,102.6,'СЛИВ',2.2)
    for i,(t,c) in enumerate((('ТОН',None),('ПОДСВ',steel))):
        small_knob(-342+i*27,86,5.6,coat=c,angle=.7-i); words(-342+i*27,99.6,t,2.1)
        for j in range(7):
            with local(-342+i*27,86,3.3,1.9-j*.63):
                stroke(0,8.8,0,11,0,.6,engraving)
    lined([(-352,72),(-298,72)],closed=False)
    for i,t in enumerate(('АРУ','ШП','МСЛ')):
        tog(-345+i*20,53,(safety,ivory,safety)[i],(1,1,-1)[i],k=.74); words(-345+i*20,65.6,t,2.1)
    push(-369,48,lens,4); words(-369,60.6,'СБР',2.1)
    words(-326,37,'СВЯЗЬ И КОНТРОЛЬ',2.1)

    # Selector with its scale, more switches, the oxygen regulator with its red lever.
    area_(-484,-292,-104,20)
    lined([(-394,14),(-394,-98)],closed=False)
    words(-436,9,'КОНДИЦИОНЕР',2.4)
    striped(-456,-16,1); words(-456,-35,'АВАР',2.2)
    tog(-424,-16,k=.9); words(-424,-32,'НАДДУВ',2.1)
    pointer(-438,-68,40,12,marks=((-80,'1',-20,3),(-40,'2',-14,16),(0,'3',0,21),(40,'4',14,16),(80,'5',20,3)),size=2.4)
    pointer(-360,-24,-60,10.6,arc_=11); words(-360,-2.6,'ТЕМПЕР',2.2); words(-379,-38,'ХОЛ',2.1); words(-340,-38,'ТЕПЛ',2.1)
    push(-316,-14,ivory,5); words(-316,2,'ПРОВ',2.2)
    words(-354,-56,'КИСЛОРОД',2.4)
    turned(-322,-70,[(24,3.1),(23.6,12),(22,14.6),(19.6,14.6),(19,12.4)],black,44)
    disk(-322,-70,12.6,19.4,.6,dial_,40)
    for i in range(13):
        with local(-322,-70,12.8,2.1-i*.35):
            stroke(0,17.4,0,13 if i%3 == 0 else 15,0,.8,ink)
    with local(-322,-70,13.1,-.6):
        plank([(-1,-4,0),(1,-4,0),(.3,14,0),(-.3,14,0)],ink)
    disk(-322,-70,13.8,2.6,1,black,14)
    disk(-322,-70,14.9,19.4,.2,clear,40)
    with local(-322,-70,0): # Its lever, bent over the rim.
        curve = arc([(20,-14,6),(24,-15,17),(16,-10,24),(2,0,27),(-10,9,28),(-19,15,27)],5)
        rows = []
        for i,p in enumerate(curve):
            d = (curve[min(i+1,len(curve)-1)]-curve[max(i-1,0)]).normalized()
            u = d.cross(Vector((.55,.83,0))).normalized(); v = d.cross(u); w = 3.4+4.4*(i/(len(curve)-1))**2
            rows.append([p+v*w*cos(k*tau/14)+u*2.6*sin(k*tau/14) for k in range(14)])
        solid(rows,red,True)
    for i,t in enumerate(('100%','СМЕСЬ')):
        tog(-376,-70-22*i,ivory if i else safety,1,k=.7)
        words(-356,-72-22*i,t,2.1)

    # Aft: plugs, a vent, the cover of a unit.
    area_(-484,-292,-216,-108)
    words(-388,-117,'РАЗЪЕМЫ',2.6)
    for i in range(8):
        x, y = -456+i%4*44, -140-i//4*44
        turned(x,y,[(13,3.1),(13,5),(11.6,6),(11,9.6),(9.4,10.6),(8,10),(7.6,6)],steel if i%3 else brass,26)
        disk(x,y,7,7.8,1,shroud,20)
        for k in range(5):
            disk(x+4*cos(k*tau/5),y+4*sin(k*tau/5),8.2,.9,1.2,brass,8)
    area_(-484,-292,-342,-220)
    for i in range(7):
        opened(-388,-240-i*14,150,8,3.6,-388,-240-i*14,144,4,1.9,3.5,4,plate,shroud,2)
    area_(-484,-292,-456,-346)
    cushion(pill(-392,-400,150,84,12,4),3,34,7,shell)
    for u in (-60,60):
        for v in (-28,28):
            slotted(-392+u,-400+v,3.4,34)

# Lines under the left sill: a loom with lacing, a pipe and their clamps.
bundle([(-482,500,-572),(-481,440,-580),(-482,360,-579),(-480,250,-580),(-481,106,-581),(-480,-20,-577),(-481,-180,-572),(-480,-440,-572)],7,2.3,[rubber,loom,navy,rubber,loom,rubber],16,6)
seal([(-484,450,-520),(-484,300,-534),(-484,100,-524),(-484,-120,-530),(-484,-440,-524)],3.4,grey)
corrugated([(-476,20,-534),(-474,-60,-528),(-478,-140,-536),(-474,-240,-540),(-476,-330,-548),(-466,-390,-570)],8.4,rubber,5.6,14)
for y in (390,276,150,-6,-150,-300):
    clamp((-474,y,-552),(1,0,.2),56,(0,0,1))

# --- Throttle -----------------------------------------------------------------------------------------------------------------------
AXLE = Vector((.985,.17,0)).normalized() # Of the drum, inboard and a little forward.
HUB = Vector((-70,-2,126)) # Middle of the drum from the pivot.
TIP = HUB+AXLE*62
LOOK = Vector((.62,-.52,.59)).normalized() # The way the face of its head looks.


def knuckle(p):
    """Head at the inner end of the drum, with the shoulder that goes over into the arm."""
    body = bone(p,TIP-AXLE*4,TIP+AXLE*18,33,28)
    body = melt(body,brick(p,TIP+Vector((14,-2,-22)),(17,20,22),10),12)
    body = melt(body,bone(p,TIP+Vector((8,-14,18)),TIP+Vector((14,16,20)),17,15),10)
    body = melt(body,bone(p,TIP+Vector((10,2,-30)),(2,6,86),16,11),12)
    flat = (p-np.array(TIP+Vector((8,0,0))+LOOK*24))@np.array(LOOK)
    body = carve(body,flat,5)
    return carve(body,-((p-np.array(TIP))@np.array(AXLE))-3,2)


def lathe(path, coat, n=72, wrinkle=0, smooth=True, seed=0):
    """Body turned about the third axis; `wrinkle` lets its skin rise and fall like wrapped leather."""
    rows = []
    for j,(r,z) in enumerate(path):
        row = []
        for i in range(n):
            a = i*tau/n
            q = r+wrinkle*(sin(a*5+z*.21+seed)*.5+sin(a*9-z*.33)*.3+sin(a*23+z*.9)*.22+sin(z*1.7+a*3)*.3)
            row.append((q*cos(a),q*sin(a),z))
        rows.append(row)
    loft(rows,coat,smooth)


with part('Throttle',*PIVOT):
    with aimed(HUB,AXLE):
        # Sleeve: turns of wrapped rubber, a raised rim at the outer end, a thin flare at the inner one.
        path = [(30,-67.5),(39,-67.5),(42.4,-66),(43.4,-63),(43,-59.6),(40.6,-57.6)]
        lathe(path+[(38.4,-57)],soft,64)
        lathe([(22,-68.6),(28,-68.4),(29,-67.2)],caps,40)
        body, turns_ = [(37,-57.4)], (-57,-38,-19,0,19,38,50)
        for a,b in zip(turns_,turns_[1:]):
            m = (b-a)
            body += [(37.6,a+.5),(38.7,a+1.6),(39,a+m*.3),(39.2,a+m*.55),(39,b-1.8),(38.2,b-.6)]
        lathe(body+[(37,50.2)],leather,64,.32)
        lathe([(36,49.6),(39.4,50),(41,53),(41.6,57),(40.4,60),(36,61.4),(30,62)],soft,64)
        turned(0,0,[(41.75,55.4),(41.9,57),(41.2,58.8)],rim,64)
        # Lap of the wrapping with its stitches.
        for i in range(25):
            z = -54+i*4.2
            with aimed((39.5*cos(1.25),39.5*sin(1.25),z),(cos(1.25),sin(1.25),0),(0,0,1)):
                stroke(-1.4,-1.1,1.4,1.1,.15,.7,twine)
        tube([(39.4*cos(1.13),39.4*sin(1.13),z) for z in (-56,-20,20,49)],.7,leather,6)
        # White button on top, near the head.
        with aimed((0,37,44),(0,1,0),(0,0,1)):
            turned(0,0,[(11,0),(10.6,4.4),(9.4,5.6),(8,5.2),(7.4,3)],black,28)
            loft([oval(0,0,h,q,q,24) for h,q in ((3,7),(9.4,7),(10.8,6),(11.2,3.6))],pale)
    pts = sculpt(knuckle,(-34,-44,52),(38,56,178),3.1,grip)
    rubbed(knuckle,pts,110,(grey,rim,steel),1.2)
    middle, _ = land(knuckle,TIP+Vector((8,0,0))+LOOK*70,-LOOK)
    with aimed(middle,LOOK):
        # Four-way hat on a dished collar, round knurled wheel, buttons, a small lever.
        with local(2,9,0):
            turned(0,0,[(14,-2),(13.8,2),(12.4,3),(10.6,2.6),(9,1)],black,36)
            loft([oval(0,0,h,q,q,24) for h,q in ((0,4.4),(5,4.4),(6,8),(9.4,8.8),(11,8.2))],caps)
            for i in range(4):
                with local(0,0,0,i*tau/4):
                    prism([(3.6,10.6),(8,9.8),(8,12.4),(4.4,12.8)],-2.6,2.6,black,.5)
            lined([(-2,-2),(2,-2),(2,2),(-2,2)],11.2,.7)
        with local(7,-15,0):
            turned(0,0,[(10.4,-2),(10.2,1.6),(9,2.2)],rim,30)
            rows = []
            for d,k,cut in ((0,.94,.0),(2,1,.09),(8,1,.09),(9.4,.86,.0),(8.6,.6,0),(8.4,.3,0)):
                rows.append([(8.4*k*(1-cut*(i%2))*cos(i*tau/40),8.4*k*(1-cut*(i%2))*sin(i*tau/40),d) for i in range(40)])
            loft(rows,steel)
        for u,v,r,coat in ((-15,-9,5,ivory),(20,4,4.4,caps),(-14,24,4,lens)):
            turned(u,v,[(r+2.4,-2),(r+2.2,1.6),(r+1,2.2),(r+.4,1)],black,22)
            loft([oval(u,v,h,q,q,20) for h,q in ((0,r),(4.4,r),(5.4,r*.8),(5.8,r*.4))],coat)
        with local(17,20,0,-.5):
            turned(0,0,[(5,-2),(4.8,2),(3.4,2.8)],black,18)
            prism([(-3,2),(3,2),(2.4,12),(-2.4,12)],-1.6,1.6,black,.4)
            prism([(-7,11),(7,11),(7,14),(-7,14)],-3.4,3.4,soft,1)
        for u,v in ((-20,8),(-4,-25),(22,-10)):
            cross(u,v,1.7,-.3)
    # Flat arm, its ribs, bolts and the wire that runs down it.
    prism([(-12,14),(12,14),(13,40),(18,66),(22,92),(4,104),(-14,90),(-13,52)],-5,5,black,1.4)
    prism([(-8,73),(10,73),(15,82),(8,92),(-6,88),(-10,79)],4,9.6,soft,1.4)
    for y,z,r in ((-2,79,3),(8,83,2.8)):
        with aimed((9.6,y,z),(1,0,0)):
            loft([[(u,v,h) for u,v,_ in oval(0,0,0,q,q,6)] for h,q in ((0,r*1.2),(2.6,r*1.2),(3.2,r))],steel,False)
    for y,z in ((-9,30),(9,34),(-10,86),(16,88)):
        with aimed((5,y,z),(1,0,0)):
            cross(0,0,2.3,0)
    for y,z in ((-14.4,60),(-14.6,76)): # Black tabs on the side of the pilot.
        with aimed((0,y,z),(0,-1,.05)):
            slab(pill(0,0,9,11,2,2),soft,4,4); cross(0,0,2,4)
    tube(arc([(-9,16,95),(-11,18,86),(-9,14,78),(-3,9,73.5)],5),2.4,rubber,8)

# --- Right board: the small display and the handle of the canopy ------------------------------------------------------------------
LEAN = radians(28)
SIDE = 369 # Middle of the display; its front edge stays clear of the quarter panel.
prism([(491,-492),(499,-520),(499,-580),(301,-596),(303,-589)],SIDE-79,SIDE+79,frame_black,1)
with local(SIDE,492,-484), local(0,0,0,LEAN,'X'), local(0,-107,0):
    # Frame and sunken window.
    W, L, w, l = 158, 214, 118, 158
    opened(0,0,W,L,6,0,0,w+8,l+8,2.6,0,7,frame_black,shroud,7)
    rows_([[(*p,-.6) for p in pill(0,0,w+7.8,l+7.8,2.6)],[(*p,-5) for p in pill(0,0,w+.6,l+.6,1)]],black)
    screen('SMALL',0,0,-4.6,w,l,shroud)
    chips([(x*.994,y*.994) for x,y in ccw(pill(0,0,W,L,6,3))],0,30,rim)
    def icon(kind):
        """White sign on a key."""
        for a,b,c,d in (((-2,-2,2,-2),(2,-2,2,2),(2,2,-2,2),(-2,2,-2,-2)),((-2.2,0,2.2,0),(0,-2.2,0,2.2)),((-2.4,-1.6,0,2),(0,2,2.4,-1.6),(2.4,-1.6,-2.4,-1.6)),((-2.2,1.6,2.2,1.6),(-2.2,0,2.2,0),(-2.2,-1.6,2.2,-1.6)),((-2.2,-2.2,2.2,2.2),(-2.2,2.2,2.2,-2.2)))[kind%5]:
            stroke(a,b,c,d,.12,.75,ink)
    def bezel(x, y, a, b, turn, kind, coat=None):
        opened(x,y,a+2.6,b+2.6,1.6,x,y,a+.7,b+.7,1.1,.9,3,soft,shroud,1)
        with local(x,y,0):
            loft([[(*p,d) for p in pill(0,0,a-e,b-e,1.2,2)] for d,e in ((-2,0),(2.4,0),(3.1,1.3))],caps if coat is None else coat,False)
            with local(0,0,3.12,turn):
                icon(kind) if coat is None else None
    for i in range(5):
        x = -46+i*23
        bezel(x,95.4,11.6,9.6,0,i)
        bezel(x+4,-95.4,11.6,9.6,0,i+2,pale if i in (1,2,3) else None)
        for y in ((95.4,-95.4) if i < 4 else ()): # Ribs that part the keys.
            box(x+11.5+(4 if y < 0 else 0),y,1.6,1.6,12,2,frame_black,.5)
    for i in range(6):
        for s in (-1,1):
            bezel(s*69.6,66-i*26.4,9.6,11.6,0,i+(2 if s > 0 else 0))
            if i < 5:
                box(s*69.6,52.8-i*26.4,1.6,12,1.6,2,frame_black,.5)
    with local(-65,-94,0): # Brightness.
        turned(0,0,[(12,.05),(11.8,1),(10,1.4)],shroud,30)
        rows = []
        for d,k,cut in ((.4,1,.07),(10,.96,.07),(11.4,.84,.02),(11.8,.6,0)):
            rows.append([(9.6*k*(1-cut*(i%2))*cos(i*tau/44),9.6*k*(1-cut*(i%2))*sin(i*tau/44),d) for i in range(44)])
        loft(rows,caps)
        stroke(0,2,0,8,12,1.2,ink)
    for x,y in ((-72,101),(72,101),(72,-101)):
        cross(x,y,2.4,0)
    for x in (-79.2,79.2): # Screws in the cheeks of the housing.
        for y in (0,46,90):
            with aimed((x,y,-13),(1 if x > 0 else -1,0,0),(0,1,0)):
                cross(0,0,2.6,0)

with board():
    # What is left of the board.
    for x,y in ((484,-30),(484,-120),(420,-20),(330,-20)):
        slotted(x,y,2.6,.2)
    scratches(300,480,-90,-10,30,.1)

# The handle: a flat red blade on a steel fork, a loop of cable, its lead seal.
foot, tip_ = Vector((461,326,-560)), Vector((461,464,-480))
along = (tip_-foot).normalized()
toward = Vector((-.62,-.36,.70)); toward = (toward-along*toward.dot(along)).normalized()
across = along.cross(toward)
at = lambda u,v,h: foot+along*u+across*v+toward*h
long = (tip_-foot).length
shape = [(-6,-9),(10,-12.5),(22,-13),(34,-9.4),(60,-9.6),(120,-11.4),(150,-12.4)]
head_ = [(150+12.4*sin(a)*1.05,-12.4*cos(a)) for a in [i*tau/2/10 for i in range(1,10)]]
outline_ = shape+head_+[(u,-v) for u,v in shape[::-1]]
solid([[at(u+(k if u < 0 else -k if u > 155 else 0),v*(1-k/12),h) for u,v in outline_] for h,k in ((-4.6,.9),(-3.6,0),(3.6,0),(4.6,.9))],red)
with aimed(foot,toward,toward.cross(along)):
    say(92,0,'СБРОС  ФОНАРЯ',6.4,4.75)
    for _ in range(34): # Its edges have lost their paint.
        u = dice.uniform(30,150)
        flake((u,dice.choice((-1,1))*(8.6+max(0,u-60)*.03),4.7),(0,0,1),(1,0,0),dice.uniform(.6,4),dice.uniform(.2,.5),dice.choice((bright,steel)))
    turned(8,0,[(8.6,4.7),(8.2,6.4),(5.4,6.8)],steel,24); disk(8,0,7.4,4.4,1.4,bright,6)
rod(at(8,0,-16),at(8,0,5),4,bright,14)
for v in (-15,15): # Fork.
    solid([[at(u,v+d,h) for u,h in ((-22,-24),(16,-24),(18,-6),(12,2),(2,2),(-8,-8))] for d in (-1.6,1.6)],steel)
solid([[at(u,v,h) for u,v in ((-26,-18),(22,-18),(22,18),(-26,18))] for h in (-27,-22)],steel)
loop_ = arc([at(-2,14,4),at(-22,22,12),at(-46,12,14),at(-50,-8,10),at(-34,-18,8),at(-10,-12,8),at(4,-6,9)],7)
tube(loop_,2.1,twine,8)
tube([p+Vector((0,-3,3)) for p in loop_[4:-6]],1.5,twine,7)
tube([at(-48,2,12),at(-44,3,13)],4.6,brass,12)
with deck():
    slab([(x,y) for x,y,_ in oval(472,290,0,14,14,24)],red,3.4,3); disk(472,290,6,8,3,steel,20); disk(472,290,9,4,3,bright,6)
tube(arc([(474,326,-572),(477,380,-540),(477,440,-506),(478,500,-470)],6),2,steel,8) # Steel rod behind it.
bundle([(484,500,-578),(482,440,-581),(483,300,-580),(481,180,-581),(483,40,-580),(481,-120,-581),(482,-440,-580)],7,2.1,[rubber,loom,rubber,navy,loom,rubber],12,6)
tube(arc([(463,318,-566),(458,292,-548),(462,258,-560),(469,216,-582),(470,100,-583),(467,-20,-582),(470,-140,-583),(469,-300,-583),(471,-452,-583)],7),5,hose_,12)
for y in (190,60,-90,-240):
    clamp((469,y,-577),(-.2,0,1),26,(1,0,0))

# --- Right deck ----------------------------------------------------------------------------------------------------------------------
with deck(), local(0,-111,0):
    # Behind the display: jamming, stop, two keys, a yellow switch.
    pts = rounded([(294,408),(420,408),(456,392),(456,312),(294,312)],6,4)
    field_(pts,3,((302,400),(412,400),(448,320),(302,320),(448,388)),wear=60)
    scratches(296,450,314,404,50,3)
    lined([(368,402),(350,317)],closed=False)
    words(322,391,'ПОМЕХА',2.8)
    words(322,379,'АВТ',2.4); tog(322,360,ivory,-1); words(322,340,'ЗАПРЕТ',2.4); slotted(344,330,2.6)
    words(387,383,'СТОП',2.8)
    turned(387,362,[(15,3.1),(14.8,5),(13.4,7.4),(11.8,7.6),(11,6.6)],steel,36)
    turned(387,362,[(11,6.6),(10.6,3.4),(8,3.2)],shroud,30)
    loft([oval(387,362,h,q,q,28) for h,q in ((3,8.8),(6.4,8.8),(7.6,7.8),(8,4.6))],ivory)
    key(376,332,'ТЕСТ',19,19,2.6); key(400,332,'ПРМ',19,19,2.6)
    words(432,379,'РЭБ',2.4); tog(432,360,lean=1); words(432,341,'РУЧ',2.2)

    # Lights of the cockpit.
    area_(294,456,204,308)
    framed(301,449,212,294,gap=50); words(375,294,'ОСВЕЩЕНИЕ',2.8)
    words(328,283.6,'СВЕТ',2.8)
    pointer(328,258,live='FLOOD',r=12,arc_=13); words(310,238,'МИН',2.1); words(346,238,'МАКС',2.1)
    words(380,283.6,'НОЧЬ',2.8)
    pointer(380,258,live='NVG',r=12,marks=((-57,'',0,0),(57,'',0,0)))
    words(361,238,'ОТКЛ',2.1); words(400,238,'ОНВ',2.1)
    push(428,266,ivory,5.4); words(428,281,'ТАБЛО',2.2)
    tog(428,236,k=.9); words(428,250.4,'ДЕНЬ',2.1); words(428,220,'НОЧЬ',2.1)
    small_knob(354,224,5,angle=.6); words(330,223,'ПУЛЬТ',2.2); words(378,223,'ДОСКА',2.2); small_knob(400,224,5,angle=-.8,coat=steel)

    # Rows of breakers, a selector.
    area_(294,456,62,200)
    words(375,191,'ЗАЩИТА  СЕТИ',2.6)
    names = ('НАВ','РСБ','СУО','СПО','РЛС','ОЛС','СВЗ','КИС','АРК','ТОП','ГИД','ШАС')
    for i in range(24):
        breaker(311+i%6*25.6,172-i//6*25,names[(i*5)%12],out=i in (8,15),ring=red if i in (8,15) else None)
    # Oxygen connector, blank plate with a handle.
    area_(294,456,-66,58)
    words(334,47,'КИСЛОРОД',2.6)
    pointer(424,26,30,11,marks=((-60,'',0,0),(0,'',0,0),(60,'',0,0))); words(424,47,'ПОДАЧА',2.2); words(404,14,'НОРМ',2.1); words(444,14,'АВАР',2.1)
    turned(334,8,[(27,3.1),(27,6),(25,8),(22,8.4),(21,14),(18,16),(14,16)],steel,40)
    for i in range(6):
        slotted(334+24*cos(i*tau/6+.3),8+24*sin(i*tau/6+.3),2.2,6.4)
    for x in (400,448):
        slab(pill(x,-34,14,14,3,3),steel,5,2.4); cross(x,-34,2.4,5)
    tube(bent([(400,-34,4),(400,-34,24),(448,-34,24),(448,-34,4)],8,5),4,black,12)

    # Aft: cover of a unit, a pouch for papers, plugs.
    area_(294,484,-226,-70)
    cushion(pill(389,-148,150,120,12,4),3,30,9,black)
    for u in (-58,58):
        for v in (-44,44):
            slotted(389+u,-148+v,3.6,30)
    for i in range(6):
        box(389,-178+i*12,31.4,84,4.4,3,soft,1)
    area_(294,484,-342,-230)
    for i in range(6):
        x, y = 330+i%3*56, -262-i//3*48
        turned(x,y,[(14,3.1),(14,5),(12,6),(11.4,10),(9.6,11),(8,10),(7.6,6)],steel if i%2 else brass,26)
        disk(x,y,7,7.8,1,shroud,20)

corrugated([(334,-103,DECK+12),(333,-105,DECK+42),(324,-120,DECK+60),(312,-150,DECK+62),(303,-195,DECK+52),(300,-250,DECK+42),(300,-320,DECK+36),(304,-440,DECK+30)],12,rubber,6.4,18)

# Handle of a latch on the left cheek, below the keys; plates with words on both cheeks.
with inboard(-1,520,height(520)-46):
    slab(pill(0,0,36,18,3,3),black,2.6,2.4); prism([(-5,2),(5,2),(4,11),(-4,11)],-13,13,soft,1.2)
for s,y,t in ((-1,340,'НЕ СТУПАТЬ'),(1,330,'НЕ СТУПАТЬ'),(1,540,'КОНТРОЛЬ')):
    with inboard(s,y,height(y)-42):
        say(0,0,t,3.2,.2)
for s in (-1,1):
    for y0,y1 in ((590,480),(440,-100)):
        with inboard(s,0,0):
            for _ in range(26):
                y = dice.uniform(y1,y0)
                z = dice.uniform(skirt(y)+6,height(y)-ROLL-4)
                a, long = dice.gauss(0,.3), dice.uniform(3,18)
                stroke(-s*y,z,-s*y+long*cos(a),z+long*sin(a)*.4,.09,dice.uniform(.1,.24),dice.choice((rim,steel,grey)))

# --- Stick -------------------------------------------------------------------------------------------------------------------------------
FACE = Vector((-.05,-.72,.69)).normalized() # The way its head looks.
ACROSS = Vector((1,0,.08)); ACROSS = (ACROSS-FACE*ACROSS.dot(FACE)).normalized()
RISE = FACE.cross(ACROSS)
HEAD = np.array([ACROSS,RISE,FACE])
CROWN = Vector((-2,38,446))
SPINE = [(0,0,52,20.4),(0,3,120,18.4),(0,4,190,16.6),(0,3,262,13.8),(0,11,338,13.8),(0,31,412,16.6)] # Place and radius.


def grip_(p):
    """Slender curved shaft with a rest for the heel of the hand, and a broad head of several lobes."""
    body = None
    for (x,y,z,a),(u,v,w,b) in zip(SPINE,SPINE[1:]):
        for d in (-5.4,5.4): # Deeper than it is wide.
            piece = bone(p,(x,y+d,z),(u,v+d,w),a,b)
            body = piece if body is None else melt(body,piece,7)
    body = melt(body,ell(p,(1,-6,170),(20,26,34)),20)
    body = melt(body,ell(p,(0,18,232),(11,13,10)),10) # Ledge between the fingers.
    q = (p-np.array(CROWN))@HEAD.T
    head = melt(brick(q,(3,3,-21),(39,24,17),13),ell(q,(1,-24,-24),(21,26,19)),15)
    for u,v,r,k in ((-31,20,15,9),(-30,-17,18.4,9),(33,17,15.4,9)):
        head = melt(head,bone(q,(u,v,-26),(u,v,-9),r,r*.96),k)
    head = melt(head,brick(q,(44,2,-24),(15,17,13),7),9)
    head = carve(head,np.linalg.norm(q-np.array((2,0,-88)),axis=1)-88,3.4) # Its face is a little domed.
    return carve(melt(body,head,14),q[:,2]-1,3)


def on_face(u, v):
    p, _ = land(grip_,CROWN+ACROSS*u+RISE*v+FACE*60,-FACE)
    return p


with local(0,440,-865):
    # Plate, stepped boot, socket.
    slab(ccw(rounded([(-104,-108),(104,-108),(104,108),(-104,108)],20,5)),shell,-35,9)
    chips(ccw(rounded([(-104,-108),(104,-108),(104,108),(-104,108)],20,5)),-35,60)
    scratches(-100,100,-104,104,40,-35)
    for u in (-92,92):
        for v in (-94,0,94):
            slotted(u,v,3.6,-35)
    rows = []
    for i in range(4):
        a, z = 90-i*9.4, -35+i*8
        rows += [oval(0,0,z,a,a,56),oval(0,0,z+5,a-.6,a-.6,56),oval(0,0,z+7,a-2.4,a-2.4,56),oval(0,0,z+7.6,a-7,a-7,56)]
    rows_(rows,rubber,True)
    rows_([oval(0,0,-4.4,58,58,56),oval(0,0,-4.4,40,40,56)],rubber)
    turned(0,0,[(58,-5),(58,14),(57,17),(54,18.6),(46,18.6),(44.6,17),(44,4)],grey,56)
    turned(0,0,[(58.7,4),(59,5),(58.7,6)],shroud,56)
    for i in range(8):
        a = i*tau/8+.2
        slotted(50.4*cos(a),50.4*sin(a),2.3,18.6)

with part('Stick',0,440,-865):
    ball = [(42.6*cos(a),42.6*sin(a)) for a in [radians(k) for k in range(-8,63,7)]]
    rows_([oval(0,0,z,r,r,48) for r,z in ball],rubber,True)
    loft([oval(0,0,z,r,r,40) for z,r in ((34,29),(38,29.6),(44,29.6),(47,28),(56,27.4),(60,28.4),(66,28.4),(69,26.4),(72,23))],black)
    turned(0,0,[(28.5,61),(28.9,63),(28.5,65)],steel,40)
    for i in range(3):
        a = i*tau/3-.9
        with aimed((27.6*cos(a),27.6*sin(a),51.6),(cos(a),sin(a),0)):
            cross(0,0,2.4,0)
    pts = sculpt(grip_,(-62,-52,50),(74,100,494),3.5,gun)
    rubbed(grip_,pts,130,(grey,rim,rim),1.1)
    # Seam of the two shells.
    for s in (-1,1):
        seam = []
        for i in range(24):
            z = 80+i*13.4
            y = next(b+(d-b)*(z-c)/(e-c) for (_,b,c,_),(_,d,e,_) in zip(SPINE,SPINE[1:]) if c <= z <= e)
            q, _ = land(grip_,(s*70,y,z),(-s,0,0))
            seam.append(q)
        tube(seam,.45,shroud,4)
    up = RISE
    with aimed(on_face(-31,20),FACE,up): # Red button in a high collar.
        turned(0,0,[(14.4,-7),(13.4,2),(13.4,11.6),(12.4,13.2),(10.6,13.2),(9.8,11)],black,36)
        turned(0,0,[(12.5,13.2),(11.6,13.5),(10.7,13.3)],rim,36)
        loft([oval(0,0,h,q,q,28) for h,q in ((8,8.8),(15.4,8.8),(17,8),(17.8,5.4))],red)
    with aimed(on_face(1,5),FACE,up): # Square hat, ringed in white.
        turned(0,0,[(15,-2),(14.8,2.4),(13.4,3.6),(12,3)],black,36)
        turned(0,0,[(11.8,2.6),(11.4,4),(9.8,4.2),(9.4,2.8)],ink,36)
        loft([oval(0,0,h,q,q,24) for h,q in ((0,8.8),(5.4,8.6),(6.6,7.4))],caps)
        loft([[(*p,h) for p in pill(0,0,10.6-e,10.6-e,2,3)] for h,e in ((6,0),(11.6,0),(12.8,1.8))],soft,False)
        lined([(-2,-2),(2,-2),(2,2),(-2,2)],12.95,.8)
    with aimed(on_face(-30,-17)+FACE*4.6,FACE,up): # Big dished hat with rings.
        turned(0,0,[(18.6,-12),(17.6,-4),(17.6,4.4),(16.4,6.4),(14.8,6.4),(14.2,4)],black,44)
        path = [(14,2),(14,8.6),(13,10)]
        for i in range(4):
            q = 11.8-i*2.4
            path += [(q,9.6-i*.8),(q-.8,10.1-i*.8),(q-1.5,9.4-i*.8)]
        turned(0,0,path+[(2.6,6.4)],caps,44)
        loft([oval(0,0,h,q,q,16) for h,q in ((5,2.6),(9.6,2.5),(10.4,1.6))],bright)
        turned(0,0,[(13.95,8.4),(13.6,9.6),(13,10.15)],rim,44)
    with aimed(on_face(33,17)+FACE*2.6,FACE,up): # Light grey button.
        turned(0,0,[(14,-9),(13,-2),(13,5),(12,6.6),(10.2,6.6),(9.6,4)],black,34)
        rows = [[(8.6*k*(1-c*(i%2))*cos(i*tau/32),8.6*k*(1-c*(i%2))*sin(i*tau/32),h) for i in range(32)] for h,k,c in ((2,1,.05),(9,1,.05),(10.4,.9,.0),(10.8,.66,0),(10,.56,0))]
        loft(rows,pale)
    with aimed(on_face(9,-19),FACE,up):
        turned(0,0,[(7,-2),(6.8,1.6),(5.6,2.2)],black,22); loft([oval(0,0,h,q,q,18) for h,q in ((0,4.6),(4,4.6),(5,3))],caps)
    for u,v,t in ((36,-3,'САУ'),(-6,-31,'СВЯЗЬ')):
        p, n = land(grip_,CROWN+ACROSS*u+RISE*v+FACE*60,-FACE)
        with aimed(p+n*.5,n,up):
            say(0,0,t,2,0)
    for u,v in ((14,24),(-12,24),(22,-12),(46,-6)): # Screws of the face.
        p, n = land(grip_,CROWN+ACROSS*u+RISE*v+FACE*60,-FACE)
        with aimed(p-n*.4,n,up):
            cross(0,0,1.9,0,rim)
    # Thumb lever that sticks out to the right, with its flat paddle; upright paddle on top.
    q = lambda u,v,w: tuple(CROWN+ACROSS*u+RISE*v+FACE*w)
    rod(q(50,4,-16),q(63,4,-16),8.4,black,20); rod(q(63,4,-16),q(65,4,-16),9.4,steel,20)
    solid([[q(u,v,w) for u,v in rounded([(60,-3),(76,-6),(100,-8),(100,8),(76,9),(60,10)],4,4)] for w in (-14,-13,-9.4,-8.4)],black)
    for i in range(5):
        a, b = q(80+i*4,-5.6,-8.2), q(80+i*4,6,-8.2)
        rod(a,b,.8,soft,6)
    solid([[q(u,v,w) for u,v in rounded([(24,24),(36,24),(34.6,58),(30,64),(25.4,58)],2,3)] for w in (-27,-26,-22.6,-21.6)],black)
    rod(q(22,27,-24),q(39,27,-24),4,steel,14)
    # Trigger ahead of the head, and the brake lever along the front.
    solid([[(a,b,c) for b,c in ((52,420),(68,412),(73,398),(69,384),(60,374),(56,378),(62,392),(60,402),(48,406))] for a in (-6.4,-5.4,5.4,6.4)],black)
    tube(bent([(0,46,376),(0,78,370),(0,86,398),(0,76,424)],12,6),2.2,black,8)
    path = arc([(0,33,362),(0,35,330),(0,38,290),(0,40,250),(0,38,205),(0,32,170)],5)
    rows = []
    for i,p in enumerate(path):
        d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        v = Vector((1,0,0)).cross(d).normalized()
        k = min(1,.45+i/5,.45+(len(path)-1-i)/5)
        rows.append([p+Vector((9*k*cos(j*tau/18),0,0))+v*3.4*k*sin(j*tau/18) for j in range(18)])
    solid(rows,black,True)
    rod((-13,22,352),(13,22,352),4,steel,14); rod((0,22,352),(0,33,350),3.6,black,10)
    # White button on the shaft below the head, on the pilot's left.
    way = Vector((-.62,-.70,.34)).normalized()
    p, n = land(grip_,Vector((0,12,346))+way*70,-way)
    with aimed(p-n*1.6,n):
        turned(0,0,[(10,-3),(10,5),(9,6.4),(7.6,6.2),(7,4)],black,30)
        turned(0,0,[(9,6.4),(8.3,6.8),(7.6,6.3)],rim,30)
        loft([oval(0,0,h,q,q,24) for h,q in ((2,6.4),(11,6.4),(12.4,5.4),(12.9,3))],pale)
    p, n = land(grip_,(0,-80,300),(0,1,0))
    with aimed(p+n*.4,n):
        say(0,0,'РСС',2.4,0)
    for z in (96,150):
        p, n = land(grip_,(0,-80,z),(0,1,0))
        with aimed(p-n*.3,n):
            cross(0,0,2.4,0)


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
    lettering._cards[:] = [(place_[i],key) for i,key in lettering._cards if i in place_]


def worn_grain(mesh, station, size, origin, scale, axes, patch):
    """Fine even grain with a little dust where plates and nuts stand on the sheets. The kit's own map also
    prints the outlines of the throttle and the stick on what lies under them."""
    fixed = np.ones(len(mesh.polygons),bool)
    for _,_,first,end in moving:
        fixed[first:end] = False
    low = {shell,plate,steel,rim,soft,shroud,caps,black}
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons if fixed[p.index] and p.material_index in low and p.normal.z > .2])
    w, h = 768, 1024
    step = size[0]*scale/w
    xs, ys = [origin[0]+(i+.5)*step for i in range(w)], [origin[1]+(i+.5)*step for i in range(h)]
    z = np.full((h,w),np.nan,np.float32)
    for i,x in enumerate(xs):
        if .27 < abs(x) < .5:
            for j,y in enumerate(ys):
                if y < .63:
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
    dirt[np.array(ys) > .455] *= .35 # The slope itself is no step.
    rng = np.random.default_rng(57)
    noise = viper_finish.noise
    fine = .45+.016*noise(rng,(h,w),1)+.010*noise(rng,(h,w),3)+.009*noise(rng,(h,w),24)
    fine *= 1-np.clip(dirt,0,1)*(.26+.06*noise(rng,(h,w),5))
    return np.round(fine*96)/96


viper_finish.paint_map = worn_grain
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Felon side consoles', str(Path(__file__).with_suffix('.glb')), 'Felon', lit=True)

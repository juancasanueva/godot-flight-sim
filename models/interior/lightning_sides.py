"""Lockheed Martin F-35A Lightning II sides: pale consoles with their charcoal boards, the sliding
throttle, the side stick, the armrest, the walls under the sills and those beside the feet.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from random import Random
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import lettering
import tray_kit
import viper_finish
from tray_craft import *

tray_kit.PRINTED = True

PALE = '8a9297'
for coat,rgb in [(shell,PALE),(rail,'3a3d40'),(rim,'6c7276'),(plate,'3a3c3f'),(ivory,'8f9496'),(grip,'333537'),(rubber,'2a2c2e'),(red,'b03a22'),(nickel,'b9bcbe'),(safety,'cf9a1e'),(ink,'e0e3e2')]:
    recolor(coat,rgb)
sheetmetal = paint('Cast magnesium', PALE, .12, .5)
rolled = paint('Rolled sill', PALE, .12, .5) # Stays in one piece on the light sheet.
steel = paint('Machined edges', 'b0b3b5', .5, .36)
bright = paint('Brushed steel', '9da2a5', .5, .4)
shroud = paint('Shroud', '141516', .02, .95, .02)
throat = paint('Switch boots', '26272a', .03, .7)
cream = paint('White keys', 'b9bdbe', .05, .45)
engraving = paint('Engraving', 'dfe2df', .0, .6)
caps = paint('Legend caps', '2f3133', .0, .5)
black = paint('Bakelite', '2f3133', .04, .48)
casting = paint('Seat castings', '55595c', .3, .5)
enamel = paint('Black enamel', '36383b', .12, .42)
wall_ = paint('Side panels', '596064', .1, .6)
inner = paint('Inner wall', '33373a', .1, .75)
worn = paint('Worn enamel', 'a9b0b3', .2, .5)
twine = paint('Trim', '2c2e31', .0, .9)
navy = paint('Blue webbing', '2b3a50', .0, .85)
yellow = paint('Yellow tags', 'cf9a1e', .0, .55)
felt = paint('Channel card', '8d8c86', .0, .95)
weave = paint('Cover seams', '767570', .0, .95)
pad_ = paint('Padding', '4b4642', .0, .9)
lens = paint('Vermilion', '6e2420', .05, .35)

FLOOR, BASE = -1050, -1066
EDGE, WALL, SKIN = 300, 545, 561
FRONT, REAR, BACK, NOSE = 500, -330, -602, 1120 # The seat has its own bulkhead 2 mm ahead of BACK.
LID = -432 # Top of the boxes beside the feet, under the display.
SLOPE = atan2(32,125) # Of the left deck, down toward the seat.
LEAN = atan2(28,206) # Of the board of the throttle.
FLAT = -656
dice = Random(35)


def brink(y):
    """Height of the lower edge of the sill, which the canopy script draws."""
    return -(494+.213*y)


def fall(x):
    """Height of the left deck."""
    return -671-(x+415)*32/125


# --- Shapes --------------------------------------------------------------------------------------------
def quad(points, coat, toward):
    """Flat face that looks the given way."""
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


def ccw(points):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    return points if area > 0 else points[::-1]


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


def pill(x, y, w, h, r=None, steps=5):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def rivet(x, y, z=0, r=3, coat=None, h=1, n=8):
    """Low head on a sheet."""
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    coat = wall_ if coat is None else coat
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


def prism(points, x0, x1, coat, soft=1.2):
    """Side outline (forward, up) drawn out along the first axis, its two edges broken."""
    points = ccw(points)
    inset = []
    for (a,b),(c,d),(e,f) in zip(points[-1:]+points[:-1],points,points[1:]+points[:1]):
        p, q = Vector((c-a,d-b)).normalized(), Vector((e-c,f-d)).normalized()
        n = Vector((-p.y-q.y,p.x+q.x))
        inset.append(Vector((c,d))+n.normalized()*soft/max(.5,n.length/2))
    rows = [(x0,inset),(x0+soft,points),(x1-soft,points),(x1,inset)]
    solid([[(x,p[0],p[1]) for p in row] for x,row in rows],coat)


def cushion(outline, z0, z1, r, coat, steps=4, smooth=True):
    """Block with a broad roll round its top; `outline` runs in the plane of the frame."""
    outline = ccw(outline)
    n = len(outline)
    ways = []
    for i,p in enumerate(outline):
        a, b = Vector(outline[i-1]), Vector(outline[(i+1)%n])
        d = (b-a).normalized()
        ways.append(Vector((-d.y,d.x)))
    rows = [[(*p,z0) for p in outline]]
    for k in range(steps+1):
        t = k*tau/4/steps
        rows.append([(p[0]+w.x*r*(1-cos(t)),p[1]+w.y*r*(1-cos(t)),z1-r+r*sin(t)) for p,w in zip(outline,ways)])
    loft(rows,coat,smooth)


def swage(x, y, long, angle=0, r=11, h=7, coat=None, n=7, m=18):
    """Long bead pressed out of a sheet to stiffen it."""
    coat = wall_ if coat is None else coat
    with local(x,y,0,angle):
        first = len(vertices)
        us = [-long/2+r*(1-cos(i*tau/4/5)) for i in range(6)]
        us = us+[-long/2+r+(long-2*r)*i/(m-10) for i in range(1,m-10)]+[-u for u in us[::-1]]
        for u in us:
            over = max(0,abs(u)-(long/2-r))/r
            wide = max(.02,(1-over*over))**.5
            for j in range(n):
                t = -1+2*j/(n-1)
                vertices.append(frame_() @ Vector((u,t*r*wide,h*wide*cos(t*tau/4)**.7 if abs(t) < 1 else -.4)))
        for i in range(len(us)-1):
            for j in range(n-1):
                a = first+i*n+j
                face((a,a+n,a+n+1,a+1),coat,True)


def skin(sections, coat, toward, smooth=True):
    """Open sheet through rows of points, seen from the given side."""
    first, n = len(vertices), len(sections[0])
    for row in sections:
        vertices.extend(tray_kit.frame @ Vector(p) for p in row)
    a, b, c = (Vector(p) for p in (sections[0][0],sections[1][0],sections[0][1]))
    k = max(range(n-1),key=lambda i: (Vector(sections[0][i+1])-Vector(sections[0][i])).length)
    a, b, c = (Vector(p) for p in (sections[0][k],sections[1][k],sections[0][k+1]))
    ahead = (b-a).cross(c-a).dot(Vector(toward)) > 0
    for i in range(len(sections)-1):
        for j in range(n-1):
            p = first+i*n+j
            four = (p,p+n,p+n+1,p+1)
            mat = coat[j] if isinstance(coat,(list,tuple)) else coat
            face(four if ahead else four[::-1],mat,smooth)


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
def tilted(place, across, up):
    """Frame given by two of its axes."""
    base = tray_kit.frame
    x = Vector(across).normalized()
    n = x.cross(Vector(up)).normalized()
    turn = Matrix((x,n.cross(x),n)).transposed().to_4x4()
    turn.translation = Vector(place)
    tray_kit.frame = base @ turn
    yield
    tray_kit.frame = base


def flake(p, n, u, a, b, coat):
    """Small irregular spot where the paint came off; `u` is the way the scuff runs."""
    p, n = Vector(p), Vector(n).normalized()
    u = Vector(u); u = (u-n*u.dot(n)).normalized()
    v = n.cross(u)
    ring = []
    for i in range(6):
        t = i*tau/6+dice.uniform(-.3,.3)
        k = dice.uniform(.55,1.15)
        ring.append(p+u*a*k*cos(t)+v*b*k*sin(t))
    plank(ring,coat)


def chips(points, z, n, coat=None):
    """Bare metal along the corners of a panel, in short uneven pieces."""
    for _ in range(round(n*.5)):
        i = dice.randrange(len(points))
        a, b = points[i-1][:2], points[i][:2]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 5:
            continue
        k, d = dice.random()*.9, dice.uniform(.8,9)**1.1/long
        nx, ny = -(b[1]-a[1])/long*.55, (b[0]-a[0])/long*.55
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.07,dice.uniform(.2,.6),coat or dice.choice((worn,rim,rim,casting)))


def scratches(x0, x1, y0, y1, n, z=0, coat=None):
    """Hairlines of buckles and boots."""
    for _ in range(round(n*.4)):
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.gauss(0,.35), dice.uniform(1,4)**2
        stroke(x,y,x+long*cos(a),y+long*sin(a),z+.05,dice.uniform(.05,.11),coat or dice.choice((rim,casting,casting)))


def loop(points, w=.5, coat=None, z=.1):
    """Closed thin line, engraved or painted."""
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
        if hypot(c-a,d-b) > .05:
            stroke(a,b,c,d,z,w,rim if coat is None else coat)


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
        d = (q-p).normalized()
        tube([p,p+d*r*2.4],r*3.25,twine if tie is None else tie,10)


def braided(points, r, coat, thread, steps=8):
    """Cable in a woven sleeve: its strands show as low windings that cross."""
    run = arc(points,steps)
    tube(run,r,coat,10)
    even, total = [run[0]], 0
    for a,b in zip(run,run[1:]): # Points at equal distances, for windings of equal pitch.
        k = max(1,round((b-a).length/3))
        even += [a.lerp(b,i/k) for i in range(1,k+1)]
    u, rows = None, []
    for i,p in enumerate(even):
        d = (even[min(i+1,len(even)-1)]-even[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        rows.append((p,u,d.cross(u)))
    for sign in (-1,1):
        for start in (0,tau/3,tau*2/3):
            tube([p+(u*cos(start+sign*i*.62)+v*sin(start+sign*i*.62))*(r+.05) for i,(p,u,v) in enumerate(rows)],r*.13,thread,3)


# --- Moulded bodies: the zero of a field of distances ---------------------------------------------------------
def turned_to(points, frame3):
    return points if frame3 is None else points @ np.array(frame3).T


def ell(p, c, r, axes=None):
    """Ellipsoid. `axes` are its own three directions."""
    q = turned_to(p-np.array(c,float),axes)
    r = np.array(r,float)
    k = np.linalg.norm(q/r,axis=1)
    return k*(k-1)/np.maximum(np.linalg.norm(q/r**2,axis=1),1e-9)


def brick(p, c, half, r, axes=None):
    """Box with round edges."""
    q = np.abs(turned_to(p-np.array(c,float),axes))-(np.array(half,float)-r)
    return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r


def bone(p, a, b, ra, rb):
    """Round rod from a to b with its own radius at each end."""
    a, b = np.array(a,float), np.array(b,float)
    t = np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1)
    return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)


def beyond(p, c, n):
    """Distance to a plane; positive on the side its normal points to."""
    n = np.array(n,float)
    return (p-np.array(c,float))@(n/np.linalg.norm(n))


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
    grid = np.stack(np.meshgrid(*axes,indexing='ij'),-1).reshape(-1,3)
    f = field(grid).reshape(size)
    corners = np.stack([f[i:size[0]-1+i,j:size[1]-1+j,k:size[2]-1+k] for i in (0,1) for j in (0,1) for k in (0,1)],-1)
    cells = np.argwhere((corners.min(-1) < 0) & (corners.max(-1) >= 0))
    p = np.array(low)+(cells+.5)*step
    for _ in range(5):
        p = p-slope_of(field,p)*np.clip(field(p),-step*.6,step*.6)[:,None]
    first = len(vertices)
    index = -np.ones([s-1 for s in size],int)
    index[tuple(cells.T)] = np.arange(len(cells))+first
    vertices.extend(tray_kit.frame @ Vector(q) for q in p)
    for axis in range(3):
        u, v = (axis+1)%3, (axis+2)%3
        ahead = np.roll(f,-1,axis)
        cross = (f < 0) != (ahead < 0)
        for at in np.argwhere(cross):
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
        flake(p,n,Vector((dice.uniform(-1,1),dice.uniform(-1,1),dice.uniform(-1,1))),dice.uniform(.4,size),dice.uniform(.2,.7),dice.choice(coats))


# --- Fasteners -------------------------------------------------------------------------------------------
def bolt(x, y, r=4.6, z=0, h=4.6, coat=None):
    """Captive screw: a tall slotted head in a thin washer."""
    turned(x,y,[(r*1.42,z-.2),(r*1.38,z+.7),(r*1.02,z+.9)],bright,18)
    loft([oval(x,y,z+d,q,q,18) for d,q in ((0,r),(h-.7,r),(h,r*.86))],nickel if coat is None else coat)
    with local(x,y,z+h+.06,x*1.3+y*.7):
        stroke(-r*.8,0,r*.8,0,0,r*.24,shroud)
        stroke(-r*.72,r*.17,r*.72,r*.17,.02,.25,worn)


def seated(x, y, r=4, z=0, coat=None):
    """Hexagon socket screw in a broad washer."""
    turned(x,y,[(r*1.75,z),(r*1.7,z+.9),(r*1.1,z+1.1),(r*1.05,z+.4)],bright,20)
    loft([oval(x,y,z+d,q,q,18) for d,q in ((0,r),(1.5,r),(2,r*.86))],rim if coat is None else coat)
    with local(x,y,z+2.05,x+y):
        plank([(u,v,0) for u,v,_ in oval(0,0,0,r*.5,r*.5,6)],shroud)


def tiny(x, y, r=1.8, z=0, coat=None):
    """Small cross-head screw."""
    loft([oval(x,y,z+d,q,q,10) for d,q in ((0,r),(.8,r*.92),(1.1,r*.6))],bright if coat is None else coat)
    with local(x,y,z+1.16,x*.9+y):
        stroke(-r*.55,0,r*.55,0,0,r*.26,shroud); stroke(0,-r*.55,0,r*.55,0,r*.26,shroud)


def notched(x0, x1, y0, y1, c=13):
    """Board whose corners are cut round to make room for its screws."""
    out = []
    for x,y,a,b in ((x0,y0,0,1),(x1,y0,1,2),(x1,y1,2,3),(x0,y1,3,4)):
        out += [(x+c*cos(t),y+c*sin(t)) for t in [(b-(b-a)*k/6)*tau/4 for k in range(7)]]
    return out


def board(outline, z=3, thick=5, coat=None, wear=30):
    pts = ccw(outline)
    slab(pts,plate if coat is None else coat,z,thick)
    chips(pts,z,wear)


# --- Controls ----------------------------------------------------------------------------------------------
def tog(x, y, lean=1, live=None, k=1, z=3, tip='ball'):
    """Dark switch with a bright domed end in a hexagon nut."""
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q*k,q*k,6)] for d,q in ((-.3,6.6),(1.7,6.6),(2.2,5.9))],casting,False)
    turned(x,y,[(5*k,z+2),(5*k,z+3.6),(4.2*k,z+4.2),(3.3*k,z+3.4)],nickel,18)
    disk(x,y,z+2.9,3.8*k,.6,throat,14)
    def lever_():
        loft([oval(0,0,h*k,r*k,r*k,12) for h,r in ((-1,2),(4,2.1),(15,2.9))],caps)
        if tip == 'ball':
            loft([oval(0,0,h*k,r*k,r*k,18) for h,r in ((13.4,2.6),(13.8,3.5),(18.4,4.3),(20.4,4.3),(21.4,3.6),(21.9,2),(22,.6))],nickel)
        elif tip == 'wedge':
            solid([[(u*k,v*k,h*k) for u,v in pts] for h,pts in ((13,((-1.6,-2),(1.6,-2),(1.6,2),(-1.6,2))),(20.6,((-1.8,-3.4),(1.8,-3.4),(5.4,3.8),(-5.4,3.8))),(23.4,((-1.4,-3),(1.4,-3),(4.8,3.4),(-4.8,3.4))))],bright)
        else:
            loft([oval(0,0,h*k,r*k,r*k,14) for h,r in ((13,2.8),(19,3),(20.4,2.2),(20.8,.8))],nickel)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.29,'X'):
            lever_()


def barred(x, y, degrees=0, r=12, w=8, h=17, z=3, marks=(), size=2.3):
    """Pale skirt crossed by a high bar, a white line on its end; `marks` are (degrees, word, right, up)."""
    for a_,word,u,v in marks:
        a = radians(a_)
        stroke(x+sin(a)*(r+1.8),y+cos(a)*(r+1.8),x+sin(a)*(r+6),y+cos(a)*(r+6),z+.12,.9,engraving)
        if word:
            say(x+u,y+v,word,size,z+.12)
    disk(x,y,z+.5,r*1.05,.8,shroud,30)
    with local(x,y,z+.6,-radians(degrees)):
        loft([oval(0,0,d,q,q,36) for d,q in ((0,r),(3.4,r),(5,r*.9),(5.6,r*.8))],ivory)
        pts = lambda k,e: rounded([(-w*k/2,-r*.98*e),(w*k/2,-r*.98*e),(w*k/2,r*1.02*e),(-w*k/2,r*1.02*e)],w*.16,2)
        loft([[(u,v,d) for u,v in pts(k,e)] for d,k,e in ((3,1.16,1),(h-1.6,1,.99),(h-.4,.9,.96),(h,.76,.92))],ivory,False)
        stroke(0,r*.18,0,r*.86,h+.08,1.5,ink)


def cover(x, y, turn=0, z=0, w=17, long=44, lift=.10):
    """Red guard folded over a switch; its hinge is at the origin, its free end along the second axis."""
    with local(x,y,z,turn):
        slab(pill(0,long*.36,w+3,long*.92,2,2),casting,1,1.4)
        for u in (-1,1):
            prism([(-5,0),(6,0),(6,6),(2,10),(-3,10),(-5,7)],u*(w/2+1.1)-.9,u*(w/2+1.1)+.9,bright,.3)
        rod((-w/2-3,0,6),(w/2+3,0,6),2.2,steel,12)
        with local(0,0,5), local(0,0,0,lift,'X'):
            k = long/44
            side = [(-4*k,-1),(-2*k,7),(4*k,10.6),(12*k,11.6),(34*k,13.6),(40*k,13.4),(45*k,9.4),(45*k,4),(40*k,5),(36*k,-3.4),(29*k,-3.4),(26*k,1),(8*k,-2)]
            prism(side,-w/2,w/2,red,1.6)
            for u in (-1,1): # Fold pressed along each cheek.
                tube([(u*(w/2-.5),4*k,7.4),(u*(w/2-.5),30*k,10)],.8,red,6)


def cage(x, y, w=24, h=24, z=3):
    """Red wire guard over a sunken button."""
    holed(pill(x,y,w+5,h+5,2.6,3),[pill(x,y,w+.4,h+.4,1.6,3)],caps,z+1.4,2,shroud)
    slab(pill(x,y,w-1.6,h-1.6,2,3),lens,z+1,1.6)
    for i in range(-3,4): # Prisms of the lens.
        stroke(x-w*.4,y+i*h*.12,x+w*.4,y+i*h*.12,z+1.08,.35,shroud)
    a, b, t = w/2+.4, h/2+.4, z+9
    for s in (-1,1):
        tube(bent([(x-a,y+s*b,z),(x-a,y+s*b,t),(x+a,y+s*b,t),(x+a,y+s*b,z)],2.4,3),1.25,red,8)
        tube([(x+s*a,y-b,t-.4),(x+s*a,y+b,t-.4)],1.1,red,8)
    tube([(x-a,y,t-.2),(x+a,y,t-.2)],1,red,8); tube([(x,y-b,t),(x,y+b,t)],1,red,8)


def ribbed(r=8, h=9, ribs=5, skirt=1.3, coat=None):
    """Thumb hat with bars across its crown, on a dished collar."""
    turned(0,0,[(r*skirt+2.6,-1.5),(r*skirt+2.4,1),(r*skirt+.8,1.8),(r*skirt-.6,.6),(r*.7,.2)],black,30)
    loft([oval(0,0,d,q,q,22) for d,q in ((-1,r*.5),(h*.45,r*.5),(h*.5,r*.96),(h*.86,r),(h,r*.9))],caps if coat is None else coat)
    for i in range(ribs):
        v = (i-(ribs-1)/2)*r*1.5/ribs
        half = (max(0,(r*.86)**2-v*v))**.5
        box(0,v,h+1.7,half*2,r*.8/ribs,2.2,enamel if coat is None else coat,.2)


def rings_(r=19, coat=None, n=7):
    """Dished disc with rings turned into it."""
    coat = casting if coat is None else coat
    turned(0,0,[(r+4.2,-2),(r+3.6,.8),(r+1.6,2),(r+.2,1.4),(r,.4)],black,48)
    path = []
    for i in range(n):
        q, d = r*(1-i/n), 3.6-2.2*(i/n)**.7
        path += [(q,d-1.4),(q-.3,d),(q-r/n*.62,d),(q-r/n*.72,d-1.4)]
    turned(0,0,[(r,-1)]+path+[(.2,path[-1][1])],coat,48)


# --- Shell: walls, floors and lids that close the space -------------------------------------------------------------
def straight(a, b, n):
    return [a+(b-a)*i/n for i in range(n+1)]


for s in (-1,1):
    ys = [NOSE,960,800,640,500,400,300,200,100,0,-110,-220,-330,-460,BACK]
    top = lambda y: brink(y)+34 if y <= FRONT else LID
    for a,b in zip(ys,ys[1:]):
        # Wall under the sill, a second skin outside it, the bottom of the box.
        quad([(s*WALL,a,-720),(s*WALL,b,-720),(s*WALL,b,top(b)),(s*WALL,a,top(a))],sheetmetal if a <= 500 else inner,(-s,0,0))
        quad([(s*WALL,a,BASE+2),(s*WALL,b,BASE+2),(s*WALL,b,-720),(s*WALL,a,-720)],inner,(-s,0,0))
        quad([(s*SKIN,a,BASE),(s*SKIN,b,BASE),(s*SKIN,b,top(b)),(s*SKIN,a,top(a))],inner,(s,0,0))
        quad([(s*EDGE,a,BASE),(s*EDGE,b,BASE),(s*SKIN,b,BASE),(s*SKIN,a,BASE)],inner,(0,0,-1))
        quad([(s*EDGE,a,BASE+2),(s*EDGE,b,BASE+2),(s*WALL,b,BASE+2),(s*WALL,a,BASE+2)],inner,(0,0,1))
        for d,way in ((0,1),(-3,-1)):
            d -= 1.5 if b > FRONT else 0 # Under the lid.
            quad([(s*(WALL-1),a,top(a)+d),(s*(WALL-1),b,top(b)+d),(s*SKIN,b,top(b)+d),(s*SKIN,a,top(a)+d)],inner,(0,0,way))
        # Inward skin that keeps the light out of the consoles and of the boxes ahead of them.
        up = LID-6 if b >= FRONT else -735
        quad([(s*(EDGE+12),a,BASE+2),(s*(EDGE+12),b,BASE+2),(s*(EDGE+12),b,up),(s*(EDGE+12),a,up)],inner,(s,0,0))
        if a <= FRONT:
            quad([(s*(EDGE+12),a,-735),(s*(EDGE+12),b,-735),(s*WALL,b,-735),(s*WALL,a,-735)],inner,(0,0,-1))
            quad([(s*(EDGE+12),a,-733),(s*(EDGE+12),b,-733),(s*WALL,b,-733),(s*WALL,a,-733)],inner,(0,0,1))
    for d,way in ((0,1),(-6,-1)): # Lid under the display.
        quad([(s*EDGE,NOSE,LID+d),(s*SKIN,NOSE,LID+d),(s*SKIN,590,LID+d),(s*EDGE,590,LID+d)],inner,(0,0,way))
    for y,way in ((NOSE,1),(NOSE-3,-1)):
        quad([(s*EDGE,y,BASE),(s*SKIN,y,BASE),(s*SKIN,y,LID),(s*EDGE,y,LID)],inner,(0,way,0))
    # Slanting plate a little ahead of the quarter panel, so that nothing opens behind it.
    for d,way in ((0,-1),(3,1)):
        quad([(s*EDGE,540+d,-735),(s*SKIN,540+d,-735),(s*SKIN,600+d,LID),(s*EDGE,600+d,LID)],inner,(0,way,0))
# Bulkhead behind the seat, with two skins.
for y,way in ((BACK,1),(BACK-14,-1)):
    quad([(-SKIN,y,BASE),(SKIN,y,BASE),(SKIN,y,brink(BACK)+34),(-SKIN,y,brink(BACK)+34)],sheetmetal if way > 0 else inner,(0,way,0))
quad([(-SKIN,BACK,brink(BACK)+34),(SKIN,BACK,brink(BACK)+34),(SKIN,BACK-14,brink(BACK)+34),(-SKIN,BACK-14,brink(BACK)+34)],inner,(0,0,1))

# --- Consoles --------------------------------------------------------------------------------------------------------
ROLL = 18
turns = [(EDGE+ROLL-ROLL*sin(t),ROLL*(1-cos(t))) for t in [i*tau/4/6 for i in range(7)]] # Way in and drop.


def profile(s, y):
    """Section of a console from the wall to the foot of its inner face."""
    if s > 0:
        height = lambda x: FLAT
    else:
        t = min(1,max(0,(y-282)/46)) # The step up to the plate of the trim wheels.
        t = t*t*(3-2*t)
        height = lambda x: fall(-x)+(-671.5-fall(-x))*t*min(1,max(0,(386-x)/12))
    pts = [(s*x,y,height(x)) for x in (WALL,500,460,420,386,374,340)]
    base = height(EDGE+ROLL)
    # The last stretch lies behind the ribbed sheet of the footwell.
    tuck = 1.6 if y > FRONT else 0
    pts += [(s*(x+tuck),y,base-d) for x,d in turns]
    return pts+[(s*(EDGE+tuck),y,z) for z in (-722,-800,-900,BASE)]


kinds = [sheetmetal]*6+[rolled]*8+[sheetmetal]*3
for s in (-1,1):
    ys = [BACK,-460,-330,-200,-90,20,120,210,282]+[282+46*i/6 for i in range(1,7)]+[400,FRONT,FRONT+3,545]
    skin([profile(s,y) for y in ys],kinds,(-s,0,1))
    # Rubbed line along the bend, where legs and sleeves pass.
    for _ in range(46):
        y = dice.uniform(REAR,250)
        x, d = turns[dice.randrange(1,5)]
        z = profile(s,y)[8][2]+turns[1][1]-d
        flake((s*x,y,z),(-s*(1-(x-EDGE)/ROLL)-.01*s,0,1-d/ROLL),(0,1,0),dice.uniform(1,5),dice.uniform(.2,.5),dice.choice((worn,bright,rim)))


@contextmanager
def inboard(s, y=0, z=0, off=0):
    """Frame on the inner face of a console, seen from the seat; its third axis points at the pilot."""
    with local(s*(EDGE-off),y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


# Sides of the footwell: a ribbed sheet, its folded edge along the quarter panel, its cables.
for s in (-1,1):
    g = lambda y: -s*y
    with inboard(s):
        outline = [(g(y),z) for y,z in ((500,BASE),(NOSE,BASE),(NOSE,LID-1.5),(590,LID-1.5),(514,-638),(500,-700))]
        holed(outline,[],sheetmetal,0,10)
        sheet_ = [(g(y),z) for y,z in ((590,FLOOR+4),(NOSE-6,FLOOR+4),(NOSE-6,LID-4),(606,LID-4),(548,-646),(545,-760))]
        slab(ccw(rounded(sheet_,14,4)),wall_,2.4,2.4)
        # Long pressed ribs, their ends in step with the slanting edge.
        for i in range(13):
            z = -486-i*36
            y0 = 632-max(0,min(1,(-z-486)/150))*44+max(0,i-6)*7
            swage(g((y0+960-i*7)/2),z,960-i*7-y0,0,11.5,6.5)
        for i in range(8):
            swage(g(1035),-520-i*62,104,0,13,5)
        for i in range(7): # Ribs beside the shins, on the pale part.
            swage(g(405+i*7),-790-i*31,190-i*10,0,10,5,sheetmetal)
        for i in range(24):
            rivet(g(606+i*22),LID-15,2.4,2.8,bright if i%5 == 0 else wall_,1.3)
        for i in range(23):
            rivet(g(600+i*22.6),FLOOR+26,2.4,2.8,bright if i%6 == 0 else wall_,1.3)
        for i in range(17):
            z = -470-i*34
            k = max(0,min(1,(-z-436)/210))
            rivet(g(603-58*k+(max(0,-z-760)*.155)),z,2.4,2.8,bright if i%4 == 0 else wall_,1.3)
            rivet(g(977),z,2.4,2.8,wall_,1.3)
        for i in range(8):
            rivet(g(511),-690-i*46,0,2.8,sheetmetal,1.3)
        for i in range(26):
            rivet(g(486-i*31),-742,0,2.8,sheetmetal if i%4 else bright,1.3)
            rivet(g(486-i*31),FLOOR+26,0,2.8,sheetmetal if i%4 else bright,1.3)
        for y in (290,60,-170,-330):
            stroke(g(y),-734,g(y),FLOOR+8,.08,.8,rim)
    # Braided cable down the edge of the quarter panel, on pads, and a thinner loom behind it.
    at = lambda y,z,off=5: (s*(EDGE-off),y,z)
    braided([at(604,-420),at(573,-480),at(549,-560),at(528,-640),at(508,-720),at(474,-800),at(420,-862),at(330,-905),at(210,-925),at(90,-930)],3.4,navy,twine)
    bundle([at(622,-424,9),at(592,-486,9),at(569,-566,9),at(556,-660,9),at(562,-760,9),at(588,-880,9),at(612,-980,9),at(618,-1056,9)],7,2.2,[rubber,navy,rubber,twine,casting,navy],9,5)
    tube(arc([at(640,-424,7),at(611,-490,7),at(588,-570,7),at(578,-680,7),at(590,-800,7),at(622,-920,7),at(642,-1056,7)],5),2.6,rail,8)
    for y,z,a in ((560,-522,.30),(518,-682,.27),(449,-832,.8),(270,-918,1.3)):
        with inboard(s,y,z,0), local(0,0,0,s*a):
            slab(pill(0,0,15,34,3,3),enamel,9.6,9.6)
            for v in (-11.4,11.4):
                tiny(0,v,2,9.6)
    for y,z,a in ((580,-530,.25),(560,-700,0),(585,-860,-.25),(616,-1000,-.1)):
        with inboard(s,y,z,2), local(0,0,0,s*a):
            slab(pill(0,0,44,13,3,3),bright,14,3)
            for u in (-18,18):
                rod((u,0,0),(u,0,12),4,bright,10); tiny(u,0,2.6,14)

# --- Beams under the sills, recesses, shelves ----------------------------------------------------------------------------
def beam(s, y0, y1, h0, h1, coat=None, reach_=486, lean=3, n=6):
    """Pale rail that hangs from the sill, its lower edge turned in."""
    rows = []
    for i in range(n+1):
        y, h = y0+(y1-y0)*i/n, h0+(h1-h0)*i/n
        z = brink(y)
        rows.append([(s*x,y,q) for x,q in ((reach_,z-1),(reach_,z-4),(reach_+lean,z-h+5),(reach_+lean+1.6,z-h+1.4),(reach_+lean+5,z-h),(WALL+4,z-h-5),(WALL+4,z-1))])
    solid(rows,sheetmetal if coat is None else coat)


def cheek(s, y, side, coat=None, foot=506, low=None):
    """End of a recess: a plate across, from the beam to the wall."""
    z = brink(y)
    low = (fall(-foot)-4 if s < 0 else FLAT-2) if low is None else low
    solid([[(s*a,y+d,b) for a,b in ((486,z-1),(489,z-40),(foot,low),(WALL+4,low+(9 if s < 0 else 0)),(WALL+4,z+10))] for d in (0,side*3)],sheetmetal if coat is None else coat)


# Left: full height ahead of the throttle, a recess with the lever of the canopy, a brace, a second recess.
STEP = 297
rows = [[(-486,y,brink(y)-1),(-486,y,brink(y)-4),(-(503 if y < 460 else 501),y,fall(-503)-4)] for y in straight(STEP,545,5)]
skin(rows,sheetmetal,(1,0,.1))
cheek(-1,STEP,1,foot=503)
beam(-1,STEP,-118,43,47,n=8)
for y in (520,430,360):
    p, q = Vector((-486,y,brink(y)-4)), Vector((-503,y,fall(-503)-4))
    with aimed(p.lerp(q,.2),(1,0,.12)):
        rivet(0,0,.1,3.2,sheetmetal,1.4)
stroke_ = [(-485.8,392,brink(392)-2),(-502.6,392,fall(-503)-2)]
tube(stroke_,.7,rim,5)
for i in range(9):
    y = 280-i*44
    with aimed((-487.6,y,brink(y)-22),(1,0,-.06)):
        rivet(0,0,.1,3.4,sheetmetal,1.2,12)
# Brace: a folded strap from the beam down to the deck.
brace = lambda k,w: Vector((-489,98,-532)).lerp(Vector((-481,121,fall(-481)-1)),k)+Vector((0,w*(1-.2*k),-.21*w*(1-k)))
face_ = lambda k,w,d: tuple(brace(k,w)+Vector((-d,0,-d*.2)))
solid([[face_(k,w,d) for w,d in ((-1,3),(1,.6),(4,0),(39,0),(42,.6),(44,3),(44,17),(-1,17))] for k in (0,.25,.5,.75,1)],sheetmetal)
for w in (10,33):
    with aimed(face_(.12,w,-.1),(1,-.1,.1)):
        rivet(0,0,0,3,sheetmetal,1.3,12)
# Lever of the canopy: a flat yellow blade in the dark of the recess, thumb rest at its end.
with local(-507,52,-596):
    prism([(62,4),(70,-5),(92,-9),(168,-14),(236,-24),(240,-16),(238,-8),(176,2),(166,6),(100,8),(70,10)],-9,11,yellow,2)
    prism([(110,6),(118,12),(150,10),(160,4)],-6,9,yellow,1.4)
    rod((-14,232,-16),(-34,232,-16),9,casting,20); rod((14,232,-16),(9,232,-16),6,bright,18)
    for _ in range(26):
        y = dice.uniform(76,226)
        flake((dice.uniform(6,11),y,8-(max(0,y-100)/14)),(0,0,1),(0,1,0),dice.uniform(.6,3),dice.uniform(.3,.9),dice.choice((bright,rim,casting)))
box(-532,214,-576,24,160,46,casting,2)
for y in (150,214,280):
    with aimed((-519.6,y,-590),(1,0,0)):
        seated(0,0,3.6)

# Shelf further aft, a pale box that hangs over the deck.
def shelf(s, y0, y1, near, drop0, drop1):
    rows = []
    for y,k in ((y0,0),(y0-3,1),(y1+3,1),(y1,0)):
        t = (y-y0)/(y1-y0)
        z, h = brink(y)-3, drop0+(drop1-drop0)*t
        e = 3*(1-k)
        rows.append([(s*x,y,q) for x,q in ((near+8,z-e),(near+e,z-6-e),(near+e+2,z-h+7+e),(near+4+e,z-h+3+e),(near+9,z-h+e),(WALL+4,z-h+e),(WALL+4,z-e))])
    solid(rows,sheetmetal)


shelf(-1,-118,-352,478,70,92)
shelf(1,-60,-330,478,82,112)
beam(-1,-352,-560,40,40,n=3)
beam(1,-330,-560,40,40,n=3)

# Right: a full wall as far as the armrest, a joint, then the recess below the shelf.
rows = [[(486,y,brink(y)-1),(486,y,brink(y)-4),(497,y,brink(y)-48),(532-max(0,y-300)*.06,y,FLAT-3)] for y in (545,460,380,300,220,166)]
skin(rows,sheetmetal,(-1,0,.1))
cheek(1,166,1,foot=532)
beam(1,166,-60,46,46)
for y in (470,300):
    tube([(485.8,y,brink(y)-4),(496.8,y,brink(y)-48),(531.6-max(0,y-300)*.06,y,FLAT-1)],.7,rim,5)
for i in range(13):
    y = 480-i*42
    with aimed((487+4*(i > 7),y,brink(y)-22),(-1,0,-.1)):
        rivet(0,0,.1,3.4,sheetmetal,1.2,12)
# Stiffeners and screws on the walls inside the recesses.
for s,ys in ((-1,(20,-50,-160,-250)),(1,(60,-20,-120,-220,-310))):
    for y in ys:
        with local(s*WALL,y,0,-s*tau/4), local(0,0,0,tau/4,'X'):
            z0, z1 = brink(y)-30, (fall(-WALL) if s < 0 else FLAT)
            solid([[(u,z,h) for u,h in ((-12,0),(-12,1.6),(-5,1.6),(-3.6,8),(3.6,8),(5,1.6),(12,1.6),(12,0))] for z in (z1,z0)],sheetmetal)
            for i in range(4):
                for u in (-8.6,8.6):
                    rivet(u,z1+14+i*(z0-z1-20)/3.6,1.6,2,bright if i%2 else sheetmetal,.9)
    line = lambda y,z,off: (s*(WALL-off),y,z)
    first = 146 if s > 0 else 66
    ends = (first,first-22,first-90,first-170,first-250,-330,-420)
    bundle([line(y,brink(y)-92+(i%2)*4,14 if i else -6) for i,y in enumerate(ends)],6,2,[rubber,navy,rubber,twine],9,3)
    for y in (first-60,first-150,-300):
        with local(s*(WALL-3),y,brink(y)-90,-s*tau/4), local(0,0,0,tau/4,'X'):
            box(0,0,19,14,24,2.4,bright,2); tiny(0,-9,2,19); tiny(0,9,2,19)
            for v in (-9,9):
                rod((0,v,0),(0,v,17),3,bright,8)

# --- Left: aft deck -----------------------------------------------------------------------------------------------------------
@contextmanager
def deck():
    """Frame on the left deck: the first axis runs forward, the second one outboard and up."""
    with tilted((-415,0,-671),(0,1,0),(-cos(SLOPE),0,sin(SLOPE))):
        yield


@contextmanager
def forward(x, y, z=0):
    """The same place with the first axis to the right and the second one forward."""
    with local(x,y,z,-tau/4):
        yield


def hinge(x, y, long=40, z=0, turn=0):
    """Piano hinge on two leaves."""
    with local(x,y,z,turn):
        for v in (-1,1):
            slab(ccw([(-long/2,v*1.5),(long/2,v*1.5),(long/2,v*13),(-long/2,v*13)]),sheetmetal,1.8,1.8)
            loop(ccw([(-long/2+.4,v*1.9),(long/2-.4,v*1.9),(long/2-.4,v*12.6),(-long/2+.4,v*12.6)]),.35,rim,1.86)
            for i in range(3):
                rivet((i-1)*long*.34,v*7.6,1.8,2.5,bright,1.3,12)
        for i in range(5):
            u = -long/2+i*long/5
            rod((u+.5,0,2.4),(u+long/5-.5,0,2.4),2.5,steel if i%2 else bright,12)


with deck():
    # Door with round corners, let into the deck.
    door = pill(46,-59,112,78,13,5)
    slab(pill(46,-59,114.6,80.6,14,5),shroud,.15,.4); slab(door,sheetmetal,1.5,1.6); loop(ccw(door),.4,worn,1.56)
    chips(ccw(door),1.5,26,worn); scratches(-6,98,-95,-24,26,1.5,worn)
    hinge(68,-19,42,1.4)
    # Connector: a pin with a bright round head in a square flange.
    flange = pill(9,-74,27,27,5,4)
    slab(flange,sheetmetal,3.4,2.4); loop(ccw(flange),.5,rim,3.46)
    for a in (-1,1):
        for b in (-1,1):
            tiny(9+a*9.4,-74+b*9.4,1.7,3.4)
    slab(pill(9,-74,14,20,6.8,5),shroud,3.6,.3)
    loft([oval(9,-74,d,q,q,24) for d,q in ((3,5.6),(8.4,5.6),(10,5),(10.6,3.6))],steel)
    turned(9,-74,[(7.4,3.4),(7.2,4.6),(5.7,4.8)],nickel,24)
    # Second cover further aft, and its hinge.
    lid = pill(-104,-46,150,104,9,4)
    slab(pill(-104,-46,152,106,10,4),shroud,.15,.4); slab(lid,sheetmetal,1.5,1.6); loop(ccw(lid),.4,worn,1.56); chips(ccw(lid),1.5,24,worn)
    scratches(-172,-36,-92,2,22,1.5,worn)
    hinge(-23,-52,38,1.4,tau/4)
    for u,v in ((-172,-90),(-104,-91),(-40,-88),(-172,-2),(-104,-2),(-42,-2),(-172,-46)):
        bolt(u,v,4,1.5,3.2)
    for u,v in ((-16,136),(-16,92),(-14,48),(-12,4),(-15,-10),(22,-11),(92,-11),(60,-103),(-14,-103)):
        bolt(u,v)
    with forward(-104,-56):
        say(0,0,'NO STEP',4,1.62,rim)
    # Board of the power systems.
    pts = notched(-5,130,0,129,15)
    board(pts,3,5,None,60); scratches(0,125,6,124,40,3)
    loop(ccw([(p[0]+(1.4 if p[0] < 60 else -1.4),p[1]+(1.4 if p[1] < 60 else -1.4)) for p in pts]),.3,rim,3.05)
    for u in (3,122):
        for v in (8,121):
            bolt(u,v,4.8,0,6)
    for v,word in ((101,'ICC 3'),(62,'ICC 1'),(23,'ICC 2')):
        live = {'ICC 1':'POWER','ICC 2':'RADAR'}.get(word)
        tog(20,v,1,live,1.04)
        say(20,v+16.4,word,2.7,3.12); say(33,v+7.6,'ON',2.2,3.12); say(20,v-12.4,'OFF/RESET',2.1,3.12)
    for i,c in enumerate('IPP'):
        say(37.5,111-i*7,c,2.6,3.12)
    # Slanting line, and the bracket that joins the two switches of the engine.
    stroke(45,122,47,8,3.12,1.1,engraving)
    for a,b,c,d in ((31,57,38,57),(38,57,38,53),(38,18.4,38,14),(38,14,31,14)):
        stroke(a,b,c,d,3.12,1,engraving)
    for i,c in enumerate('ENGINE'):
        say(38,49.4-i*5.4,c,2.4,3.12)
    say(66,119,'CABIN\nPRESSURE',2.5,3.12)
    barred(66,92,0,11.6,8.6,17,3,((-52,'DUMP',-15,14.6),(0,'',0,0),(52,'ALTN',16,14.6)),2.2)
    say(66,111,'NORM',2.1,3.12)
    for u in (59,79):
        for v in (70,55):
            turned(u,v,[(2.6,3),(2.4,3.7),(1.6,3.8)],yellow,14); disk(u,v,3.3,1.7,.3,rim,12)
    say(69,70,'LOW',2.1,3.12); say(69,55,'DIS',2.1,3.12); say(59,62.6,'28V',2.1,3.12); say(79,62.6,'270V',2.1,3.12)
    say(105,99,'IPP\nEMER OFF',2.5,3.12); cage(105,77,23,23)
    tog(66,24,0,'BATT',1.12,3,'wedge'); say(66,42.6,'BATTERY',2.4,3.12); say(66,9.6,'OFF',2.2,3.12); say(80.6,24,'RESET',2.1,3.12); say(53.6,33,'ON',2.2,3.12)
    say(105,55,'IPP',2.5,3.12); say(105,49.6,'AUTO',2.2,3.12)
    barred(105,28,52,13,10.6,19,3,((-52,'OFF',-16.6,15.4),(0,'',0,0),(52,'START',18.6,16.8)),2.2)
    turned(123,37.8,[(2.7,3),(2.5,3.8),(1.7,3.9)],steel,14); disk(123,37.8,3.5,1.8,.3,casting,12)
    for k in range(3): # Sheen of the fingers beside the switches.
        scratches(10,40,14+k*39,34+k*39,6,3)

    # Dark foot of the throttle board, held by three broad washers.
    foot = [(103,-99),(140,-99),(140,40),(133,40),(133,-9),(103,-9)]
    board(foot,2.4,3,None,26)
    for v in (-86,-53,-20):
        seated(118,v,4.4,2.4)
    # Small plate of the engine switch.
    with forward(184,70.5):
        pts = pill(0,0,33,55,5,3)
        board(pts,3,3.6,None,20)
        for u in (-12.4,12.4):
            for v in (-23.4,23.4):
                tiny(u,v,2,3)
        with local(0,-12.4,0):
            tog(0,0,0,'START',.86,3)
            for u in (-1,1): # Red finger guard, open fore and aft.
                prism([(-5,3),(5,3),(5.6,13),(3.6,16),(-3.6,16),(-5.6,13)],u*7-.9,u*7+.9,red,.4)
            slab(pill(0,0,17,13,1.4,2),red,3.5,.8)
        say(3.4,-22.6,'MOTOR',2.1,3.12); say(-1,-.6,'NORM',2.1,3.12); say(-1,4.4,'ENGINE',2.1,3.12)
        with local(13.2,-12.4,0,tau/4):
            say(0,0,'OFF',2.1,3.12)
        with local(3,15.6,0):
            tog(-6,-1.4,.4,None,.5,3,'bat')
        say(0,21.6,'VS BIT',2.1,3.12)
    # Slide of the defogging: a slot in the deck, its black knob.
    slab(pill(266,91,98,7.4,3.6,4),sheetmetal,1.2,1.4); slab(pill(266,91,91,3.6,1.8,4),shroud,1.4,.3)
    loft([oval(290,91,d,q,q,20) for d,q in ((0,2.2),(6,2.2),(7,6),(9,6.6),(13,6.6),(14.6,5.4),(15,3))],caps)
    turned(290,91,[(5.6,1.3),(5.4,2),(2.4,2.2)],rim,20)
    say(266,80.6,'DEFOG',3,.12,caps); say(233,80.6,'MIN',2.6,.12,caps); say(300,80.6,'MAX',2.6,.12,caps)
    for a,b,d in ((254,240,1),(278,292,-1)):
        stroke(a,80.6,b,80.6,.12,.55,caps)
        for q in (-1.8,1.8):
            stroke(b,80.6,b+d*3.4,80.6+q,.12,.55,caps)
    for u,v in ((222,84),(222,97),(150,112),(196,96),(236,112)):
        rivet(u,v,.1,3,sheetmetal,1.2,12)

# --- Board of the throttle ---------------------------------------------------------------------------------------------------
@contextmanager
def desk():
    """Frame on the face of the board: forward, and outboard and up."""
    with tilted((-412,0,-654),(0,1,0),(-cos(LEAN),0,sin(LEAN))):
        yield


place = lambda y,x: (y,-(x+412)/cos(LEAN)) # From forward and right to the axes of the board.
SLOT = atan2(45,320)
with desk():
    outline = [place(*p) for p in ((126,-326),(134,-456),(236,-474),(300,-484),(514,-497),(514,-369),(336,-369),(336,-327))]
    board(outline,0,60,None,90); scratches(140,500,-30,70,90,0); scratches(140,330,-80,-30,40,0)
    loop([(u,v) for u,v in ccw(outline)],.4,casting,.06)
    # Long cover, two rows of screws, the pale felt in its slot.
    with local(*place(318,-409.5),0,SLOT):
        strip = [(-178,-27),(176,-27),(176,27),(-178,27)]
        gap = pill(-1,0,322,15.6,2,3)
        holed(strip,[gap],plate,4,4,shroud); chips(ccw(strip),4,60); chips(ccw(gap),4,46); scratches(-170,170,-26,26,46,4)
        slab(pill(-1,0,323,16.6,2,3),felt,.5,.5)
        for i in range(160): # Weave of the felt.
            stroke(-160+i*2,-7.6,-160+i*2,7.6,.56,.8,weave)
        for i in range(8):
            for v in (-19,19):
                tiny(-160+i*46+(8 if v > 0 else 0),v,2.1,4)
        for v in (-24.6,24.6):
            stroke(-176,v,174,v,4.05,.35,rim)
    for y,x in ((214,-459),(300,-470),(420,-484),(500,-482),(500,-384),(150,-342),(318,-341)):
        seated(*place(y,x),3.6,0)
    for y in (196,258): # Pins that locate the board, on its inner edge.
        u, v = place(y,-331)
        rod((u,v-6,1),(u,v+5,1),4,casting,14)
    # Friction of the slide.
    with forward(*place(149,-430)):
        slab([(u,v) for u,v,_ in oval(0,0,0,10,10,6)],casting,1.2,1.4)
        star = lambda q,d: [(q*(1-.07*(i%2))*cos(i*tau/36),q*(1-.07*(i%2))*sin(i*tau/36),d) for i in range(36)]
        loft([star(8.4,1),star(8,3),star(7.2,17),star(6.4,18.6)],caps)
        disk(0,0,18.9,5.4,.4,black,20); stroke(0,.4,0,6,19,1.5,ink)
        pts = [(14*sin(radians(a)),14*cos(radians(a))) for a in range(-10,116,10)]
        for i,(p,q) in enumerate(zip(pts,pts[1:])):
            stroke(*p,*q,.12,.5+i*.14,engraving)
        say(5.6,18.6,'FRICTION',2,.12)
    # Guard of the active throttle, hinged at its front.
    with forward(*place(181,-448)):
        disk(0,0,1.4,6,1.4,rim,18)
        cover(0,17,tau/2,0,18,44,.05)
        with local(0,26,0):
            say(0,0,'ACTIVE',2.2,.12)
        say(0,-31,'PASSIVE',2.2,.12)
    for _ in range(26): # Paint rubbed through beside the slot, under the hand.
        u, v = dice.uniform(180,470), dice.choice((-1,1))*dice.uniform(30,46)
        flake((u,v+(u-318)*.13,.06),(0,0,1),(1,dice.uniform(-.3,.3),0),dice.uniform(.6,3.2),dice.uniform(.2,.7),dice.choice((casting,rim,casting)))

# Plate of the reset button and of the trim of the rudder.
with tilted((-335,0,-667.6),(1,0,-.07),(0,1,0)):
    pts = [(-31,352),(-19,352),(-19,340),(19,340),(19,352),(30,352),(30,514),(-31,514)]
    board(pts,3,8,None,46); scratches(-28,28,356,508,30,3)
    for u,v in ((-25.4,346),(25.4,346)):
        turned(u,v,[(5.6,0),(5.4,1),(4.4,1.2)],bright,16); tiny(u,v,3.6,1.1,nickel)
    for u,v in ((-25,507),(24,507),(-25,420),(24,420),(0,392)):
        tiny(u,v,2.2,3)
    with local(-2,440,0):
        turned(0,0,[(10.4,3),(10.2,4.4),(8.6,5),(7,4.4),(6.4,3.2)],casting,32)
        loft([oval(0,0,d,q,q,24) for d,q in ((3,5.4),(6.4,5.4),(7.2,4.6))],nickel)
    say(-2,456,'FCS/ENG\nRESET',2.4,3.12)
    for v in (469,493):
        slab(pill(-1,v,31,12,2.4,3),shroud,3.3,.5); loop(pill(-1,v,31,12,2.4,3),.5,rim,3.4)
        rows = []
        n = 40
        for d,k in ((-4.2,.9),(-3.4,1),(3.4,1),(4.2,.9)):
            rows.append([(-1+13*k*(1-.06*(i%2))*cos(i*tau/n),v+d,-1.6+13*k*(1-.06*(i%2))*sin(i*tau/n)) for i in range(n)])
        solid(rows,caps)
        quad([(-2,v-3.2,11.5),(0,v-3.2,11.5),(0,v+3.2,11.5),(-2,v+3.2,11.5)],ink,(0,0,1))
    say(-1,481,'RUDDER',2.4,3.12); say(-20,481,'L',2.4,3.12); say(18.6,481,'R',2.4,3.12)

# --- Left: boxes behind the deck ---------------------------------------------------------------------------------------------------
def crate(s, x0, x1, y0, y1, z0, z1, r=16, coat=None, wear=10):
    """Pale moulded cover of some equipment, screwed to the deck."""
    lo, hi = sorted((s*x0,s*x1))
    pts = pill((lo+hi)/2,(y0+y1)/2,hi-lo,y1-y0,r*1.25,6)
    cushion(pts,z0,z1,r,rolled if coat is None else coat)


crate(-1,392,548,-416,-236,-722,-566,20)
with local(-470,-326,-566):
    slab(pill(0,0,86,110,8,4),sheetmetal,1.4,1.6); loop(ccw(pill(0,0,86,110,8,4)),.4,worn,1.46)
    for a in (-1,1):
        for b in (-1,0,1):
            bolt(a*35,b*47,3.8,1.4,3)
crate(-1,302,384,-590,-372,-740,-618,14,enamel)
crate(-1,398,548,-592,-430,-722,-520,18)
loft([oval(-373,-229,fall(-373)+d,q,q,24) for d,q in ((-6,15),(4,15),(5.4,13.8),(8,13.8),(9,12.4),(8.4,10.4),(2,10.2))],casting) # Collar where the loom enters the deck.
bundle([(-373,-228,-704),(-373,-229,-672),(-374,-250,-656),(-376,-290,-651),(-370,-334,-652),(-350,-374,-650)],7,2.6,[rubber,navy,rubber,twine],3)
for s in (-1,1): # Braided hose at the back corner, and what feeds the boxes.
    top_ = -618 if s < 0 else -588
    run = arc([(s*318,BACK-4,-476),(s*322,-572,-478),(s*334,-536,-508),(s*340,-522,-552),(s*340,-520,top_+4)],7)
    tube(run,8.4,rubber,14)
    for p,q in zip(run,run[1:]):
        for k in (.1,.6):
            tube([p.lerp(q,k),p.lerp(q,k+.26)],9.6,rubber,14)
    loft([oval(s*340,-520,top_+d,q,q,24) for d,q in ((-1,14),(5,14),(6,12.6),(16,12.6),(17,11))],casting)
    with tilted((s*318,BACK,-476),(-1,0,0),(0,0,1)):
        loft([oval(0,0,d,q,q,24) for d,q in ((0,15),(4,15),(5,12.6),(12,12.6))],casting)
    with tilted((s*430,BACK,-560),(-1,0,0),(0,0,1)):
        for u in (-90,-30,30,90):
            swage(u,30,190,tau/4,9,5,sheetmetal)
        for i in range(9):
            for v in (-90,142):
                rivet(-112+i*28,v,0,3,bright if i%3 == 0 else sheetmetal,1.3)
with tilted((0,BACK,-600),(-1,0,0),(0,0,1)):
    for u in (-240,-160,-80,0,80,160,240):
        swage(u,-60,560,tau/4,12,6,sheetmetal)
    for i in range(20):
        rivet(-285+i*30,220,0,3,bright if i%4 == 0 else sheetmetal,1.3)

# --- Right console ----------------------------------------------------------------------------------------------------------------------
with local(0,0,FLAT):
    # Plates on the deck, their screws, the tall captive heads round them.
    for x0,x1,y0,y1 in ((312,425,-85,96),(440,536,-190,45),(312,425,-300,-104)):
        pts = pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,8,4)
        slab(pill((x0+x1)/2,(y0+y1)/2,x1-x0+1.8,y1-y0+1.8,9,4),shroud,.15,.4); slab(pts,sheetmetal,1.8,1.9)
        loop(ccw(pts),.4,worn,1.86); chips(ccw(pts),1.8,24,worn); scratches(x0,x1,y0,y1,30,1.8,worn)
        for a in (x0+8,x1-8):
            for b in ((y0+8,(y0+y1)/2,y1-8) if y1-y0 > 100 else (y0+8,y1-8)):
                bolt(a,b,4,1.8,3)
    with local(368,-196,0):
        say(0,0,'NO STEP',4,1.92,rim)
    for x,y in ((434,190),(434,60),(434,-60),(434,-250),(530,70),(322,214),(322,150),(400,232),(470,232),(330,112),(430,112)):
        rivet(x,y,.05,3.2,sheetmetal,1.2,12)
    scratches(320,520,60,250,40,0,worn)

    # Board of the stick: a dark box with cut corners that hangs over the edge.
    pts = [(296,268),(306,254),(384,254),(384,330),(424,330),(424,512),(296,512)]
    board(pts,8,30,None,80); scratches(300,420,262,505,70,8); loop([(u,v) for u,v in ccw(pts)],.4,rim,8.06)
    ring_ = [(302,274),(312,262),(377,262),(377,430),(360,448),(302,448)]
    slab(ccw(ring_),plate,10,2.2); chips(ccw(ring_),10,40); scratches(304,375,266,444,36,10)
    for x,y in ((309,280),(370,270),(370,424),(309,440),(309,360)):
        tiny(x,y,2.6,10,rim)
    for x,y in ((306,500),(414,500),(414,344),(306,466),(362,500)):
        seated(x,y,3.4,8)
    # Foot of the board, a sheet with two washers, as at the throttle.
    foot = [(306,216),(424,216),(424,256),(306,256)]
    board(foot,2.4,3,None,24)
    for x in (324,406):
        seated(x,234,4.4,2.4)
    # Little block with a knurled pin on the aft edge.
    box(324,252,10,30,14,16,black,2); rod((306,252,4),(342,252,4),4.4,casting,14)
    for x in (306,342):
        rod((x-2,252,4),(x+2,252,4),5.6,nickel,14)
    # Ribbed box outboard, dark recesses pressed into it, and the block that carries the guard.
    pts = [(424,262),(462,262),(462,512),(424,512)]
    slab(pts,plate,26,40); chips(ccw(pts),26,46); scratches(426,460,266,508,20,26)
    for i in range(6):
        y = 284+i*39
        slab(pill(443,y,31,13,3,3),shroud,26.12,.2)
        quad([(428,y-6,26.2),(458,y-6,26.2),(456.6,y+.6,26.5),(429.4,y+.6,26.5)],enamel,(0,0,1))
        box(443,y+8.4,28.6,34,3.4,3,plate,.8)
    slab([(388,258),(424,258),(424,326),(388,326)],plate,18,30); chips(ccw([(388,258),(424,258),(424,326),(388,326)]),18,26)
    cover(405,316,tau/2,18,18,46,.05)
    with local(405,263.6,0):
        say(0,0,'STICK',2.2,18.12)
    # Long rounded pale block along the wall.
    cushion(ccw(rounded([(463,226),(528,226),(520,512),(463,512)],16,5)),-2,40,15,rolled)
    # Socket of the stick: a dark ring, a steel one, its flats and grub screws.
    X, Y = 345, 345
    turned(X,Y,[(41,10),(40.6,14),(38,16.4),(33,16.6),(32,12)],enamel,56)
    turned(X,Y,[(33.4,12),(33.4,19.6),(32.4,20.6),(28.6,20.6),(27.8,16)],steel,56)
    turned(X,Y,[(28.4,17),(27,12),(20,11)],shroud,40)
    for i in range(4):
        a = i*tau/4+.5
        with local(X,Y,0,a):
            prism([(-9,12),(9,12),(9,19),(-9,19)],32.4,35.4,bright,.5)
            rod((35,0,15.6),(36.4,0,15.6),2,shroud,10)
    # Black clip with its yellow tongue on the inner edge.
    with local(311,-170,0):
        prism([(-17,-10),(17,-10),(17,7),(12,13),(-12,13),(-17,7)],-10,7,black,1.2)
        prism([(-9,13),(9,13),(8,19),(-8,19)],-7,3,yellow,.8)
        for v in (-12.6,12.6):
            with local(-10,v,0), local(0,0,0,-tau/4,'Y'):
                tiny(0,0,2.2,0)
    with local(330,-60,0): # Folded bracket with a wire clip, for the leads.
        slab(pill(0,0,22,34,2,2),bright,3.4,1.6); tube(bent([(-7,-12,3),(-7,-12,13),(-7,12,13),(-7,12,3)],4,4),1.5,steel,8)
        for v in (-12,12):
            tiny(5,v,2,3.4)

# Pointed cover of the equipment behind the seat, and smaller boxes.
crate(1,440,548,-592,-342,-670,-512,22)
crate(1,302,424,-592,-420,-670,-588,14,enamel)
with local(494,-466,-512):
    slab(pill(0,0,54,170,8,4),sheetmetal,1.4,1.6); loop(ccw(pill(0,0,54,170,8,4)),.4,worn,1.46)
    for a in (-1,1):
        for b in (-1,0,1):
            bolt(a*20,b*76,3.8,1.4,3)

# --- Armrest --------------------------------------------------------------------------------------------------------------------------------
def bar(a, b, w, h, coat, up=(0,0,1)):
    """Straight bar of square section between two points of its upper middle line."""
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    u = Vector(up).cross(d).normalized(); v = d.cross(u)
    e = min(w,h)*.16
    ring_ = [(-w/2,-h),(w/2,-h),(w/2,-e),(w/2-e,0),(-w/2+e,0),(-w/2,-e)]
    solid([[p+u*x+v*y for x,y in ring_] for p in (a,b)],coat)


Y0 = 124
apex = Vector((480,Y0,-585))
# Post on the deck with the eye at its head.
prism([(Y0-11,FLAT),(Y0+11,FLAT),(Y0+9,-600),(Y0-9,-600)],486,496,sheetmetal,1)
box(490,Y0,FLAT+3,30,44,4,sheetmetal,2)
for y in (Y0-15,Y0+15):
    tiny(490,y,2.6,FLAT+3)
loft([oval(480,Y0,z,13.4,13.4,32) for z in (-598,-592.6)],bright)
loft([oval(480,Y0,z,q,q,32) for z,q in ((-592,13.4),(-585.6,13.4),(-584.4,12.4))],sheetmetal)
turned(480,Y0,[(8,-584.6),(7.8,-583.4),(5.6,-583.2)],nickel,24); disk(480,Y0,-583.6,5.4,.6,shroud,20)
# Triangular frame: two arms, a foot across, a brace, all of folded metal round dark openings.
P, Q = Vector((336,58,-628)), Vector((336,190,-628))
lift = Vector((0,0,1))
bar(apex+Vector((-8,-7,-1)),P,15,13,sheetmetal); bar(apex+Vector((-8,7,-1)),Q,15,13,sheetmetal)
bar(P+Vector((0,-5,.6)),Q+Vector((0,5,.6)),19,14,sheetmetal)
bar((410,Y0-31,-606.6),(410,Y0+31,-606.6),13,9,sheetmetal)
bar((372,Y0-47,-617),(372,Y0+47,-617),5,7,sheetmetal)
prism([(Y0-15,-603),(Y0+15,-603),(Y0+13,-588),(Y0-13,-588)],450,478,sheetmetal,1.6)
for p,q in ((apex,P),(apex,Q)): # Lips of the folded arms, bright where the coat has gone.
    a, b = p.lerp(q,.16)+lift*1.2, p.lerp(q,.97)+lift*.5
    for d in (-6.6,6.6):
        tube([a+Vector((d*.4,d,0)),b+Vector((d*.4,d,0))],1.1,sheetmetal,6)
    for _ in range(14):
        k = dice.random()*.92
        tube([(a+Vector((d*.4,d,.9))).lerp(b+Vector((d*.4,d,.9)),t) for d in (dice.choice((-6.6,6.6)),) for t in (k,k+dice.uniform(.01,.05))],.35,dice.choice((worn,bright)),4)
for y in (62,186): # Feet on the deck.
    prism([(y-9,FLAT),(y+9,FLAT),(y+6,-636),(y-6,-636)],329,343,sheetmetal,1)
    box(336,y,FLAT+3,28,30,4,sheetmetal,2)
    for x in (326,346):
        tiny(x,y+(11 if y > 100 else -11),2.2,FLAT+3)
    with local(336,y,-627):
        seated(0,0,3.4)
# Padded bar on its rail, from the post inboard.
along = Vector((290-466,0,-600+590)).normalized()
with tilted((466,Y0+6,-590),along,(0,-1,0)):
    # Third axis up, second one aft.
    long = 176
    slab(ccw([(0,-19),(long,-19),(long,19),(0,19)]),sheetmetal,-3,6)
    for v in (-19,19):
        rod((0,v,-5),(long,v,-5),2.4,sheetmetal,10)
    rows = []
    for u,k in ((2,.9),(3.4,1),(150,1),(166,1),(170,.98),(172,.88)):
        rows.append([(u,v*k,d) for v,d in ((-16.4,-3),(-16.4,1.4),(-13,3.6),(-5,4.5),(5,4.5),(13,3.6),(16.4,1.4),(16.4,-3))])
    solid(rows,pad_,True)
    for u in (4,146):
        slab(pill(u+4,0,11,11,1,2),shroud,4.7,.3)
        for a,b,c,d in ((-1,-5.6,10,-5.6),(-1,5.6,10,5.6)):
            stroke(u+a,b,u+c,d,4.8,1,nickel)
    rod((1,-22,-1),(1,22,-1),4,nickel,14); rod((174,-20,-1),(174,20,-1),4.4,nickel,16)
    prism([(-20,-7),(20,-7),(20,1),(12,5.6),(-12,5.6),(-20,1)],174,180,nickel,1)
    turned(1,0,[(4,4.8),(3.6,5.6),(2,5.7)],steel,14)
bar((410,Y0+6,-600),(410,Y0+6,-646),16,7,sheetmetal,(0,1,0))

# --- Throttle ---------------------------------------------------------------------------------------------------------------------------------
HOLD = Vector((-395,360,-560))


BEAK = Vector((.60,-.42,.68)).normalized() # The way its flat face looks.
RISE = Vector((-.42,.60,.68)); RISE = (RISE-BEAK*RISE.dot(BEAK)).normalized()
DISC = Vector((17,29,25))


def palm(p):
    """Low hump for the hand; the beak at its front stands up like a thick plate, its flat face turned to
    the pilot."""
    body = ell(p,(-5,-30,-7),(51,62,39))
    body = melt(body,brick(p,(-3,-30,-20),(48,63,25),21),14)
    body = melt(body,brick(p,(3,34,-22),(45,57,23),19),18)
    q = p-np.array(DISC)
    body = melt(body,carve(ell(p,(-12,14,-2),(42,48,38)),beyond(p,DISC-BEAK*4,BEAK),6),16)
    a, c = q@np.array(RISE), q@np.array(BEAK)
    b = q@np.array(BEAK.cross(RISE))
    t = np.clip(a/42,0,1)
    outline = np.hypot(a-t*42,b)-(31-11*t)
    beak_ = carve(outline,np.abs(c+23)-23,8)
    body = melt(body,beak_,6)
    body = carve(body,beyond(p,(36,-6,-12),(.90,-.04,.42))-4,10) # Side that carries the finger switches.
    return carve(body,-44-p[:,2],6)


with part('Throttle',*HOLD):
    pts = sculpt(palm,(-66,-106,-50),(66,104,72),3.1,grip)
    rubbed(palm,pts,90,(casting,enamel,enamel),1.4)
    # Neck: a flat black plate that runs in the slot, under a flared collar.
    way = Vector((-45,320,0)).normalized()
    side = Vector((way.y,-way.x,0))
    ax = lambda k,w,z: tuple(Vector((-19.5,0,z))+way*k+side*w)
    rows = [[ax(u,v,z) for u,v in pill(0,0,l,w,min(w*.3,5),3)] for z,l,w in ((-42,112,58),(-54,106,46),(-66,96,30),(-80,88,13),(-98,84,11.4))]
    solid(rows,black)
    for z,l,w in ((-54,106,46),(-66,96,30)):
        ring_ = [ax(u,v,z) for u,v in pill(0,0,l+.4,w+.4,5,3)]
        tube(ring_+ring_[:1],.5,rim,5)
    # Seam of the two shells.
    seam = []
    for i in range(0,73):
        a = i*tau/72
        q, _ = land(palm,(90*cos(a),130*sin(a),-27),(-cos(a)*.7,-sin(a),0))
        seam.append(q)
    tube(seam,.45,shroud,4)
    # On the beak: a round hat above, a disc with rings below.
    look = -BEAK
    p, n = land(palm,DISC+RISE*2+BEAK*50,look)
    with aimed(p-BEAK*1.2,BEAK): rings_(18,casting,8)
    p, n = land(palm,DISC+RISE*42+BEAK*50,look)
    with aimed(p-BEAK*.8,BEAK):
        turned(0,0,[(12.6,-2),(12.4,1.4),(11,2.2),(10,1)],black,30)
        rows = []
        for d,k,cut_ in ((0,.9,0),(3,.94,.05),(9,1,.05),(10.6,.93,0),(11,.7,0),(10.2,.6,0)):
            rows.append([(9.6*k*(1-cut_*(i%2))*cos(i*tau/40),9.6*k*(1-cut_*(i%2))*sin(i*tau/40),d) for i in range(40)])
        loft(rows,caps)
    # Under the thumb: a slide with bars in a long frame, a ribbed hat ahead of it.
    p, n = land(palm,(110,-26,8),(-1,0,-.22))
    with aimed(p-n*.6,n,(0,.25,1)), local(0,0,0,.18):
        pts = rounded([(-17,-9),(-9,-13),(11,-13),(18,-7),(18,7),(10,13),(-9,13),(-17,8)],4,3)
        loft([[(u*k,v*k,d) for u,v in pts] for d,k in ((-3,1.06),(1.4,1),(2,.94))],black,False)
        slab(pill(0,0,26,15,3,3),shroud,2.2,.4)
        loft([[(u,v,d) for u,v in pill(-3.6,0,13-q,13-q,2,3)] for d,q in ((1,0),(6.4,0),(7.4,1.6))],caps,False)
        for i in range(4):
            box(-8+i*2.9,0,8.4,1.2,9.6,1.6,casting,.3)
        loft([[(u,v,d) for u,v in pill(8.6,0,7.6-q,12-q,1.4,2)] for d,q in ((1,0),(4.6,0),(5.4,1.2))],enamel,False)
        for u,v in ((-13.4,0),(14.6,0)):
            tiny(u,v,1.2,2,rim)
    p, n = land(palm,(110,17,6),(-1,0,-.22))
    with aimed(p-n*.8,n,(0,.5,1)), local(0,0,0,.5): ribbed(9.4,11,6,1.16)
    # Two small switches at the outer rear, two more at the front of the inner side.
    for a,way_,r in (((-40,-120,2),(-.0,1,-.1),6),((-62,-112,-14),(.18,1,0),6.4)):
        p, n = land(palm,a,way_)
        n = (n+Vector((0,-.6,.3))).normalized()
        with aimed(p-n*2.4,n):
            loft([oval(0,0,d,q,q,20) for d,q in ((0,r*1.1),(4,r*1.1),(5,r*.8),(7,r*.72),(8,r),(15,r),(16.4,r*.8))],caps)
            turned(0,0,[(r*1.24,2.2),(r*1.24,3.6),(r*1.1,4.2)],rim,20)
            for i in range(10):
                a_ = i*tau/10
                tube([(r*cos(a_),r*sin(a_),8.6),(r*cos(a_),r*sin(a_),14.6)],.5,black,4)
    for a,way_ in (((50,150,14),(-.34,-1,-.1)),((64,140,-4),(-.34,-1,0))):
        p, n = land(palm,a,way_)
        with aimed(p-n*2,n):
            loft([oval(0,0,d,q,q,18) for d,q in ((0,5.4),(5,5.4),(6,4),(8,3.8),(9,5),(13,5),(14.2,3.8))],casting)
            turned(0,0,[(5.5,9.4),(5.3,12.4)],nickel,18)
    for a in ((10,-90,60),(-20,30,80),(36,-52,60)): # Screws of the shells.
        p, n = land(palm,a,Vector((0,-20,-10))-Vector(a))
        with aimed(p-n*.5,n):
            disk(0,0,.7,3.2,.5,shroud,14); tiny(0,0,2.3,.3,casting)

# --- Side stick ---------------------------------------------------------------------------------------------------------------------------------
FACE = Vector((-.20,-.60,.77)).normalized() # The way the head looks.
ACROSS = Vector((1,0,.10)); ACROSS = (ACROSS-FACE*ACROSS.dot(FACE)).normalized()
HEAD = np.array([ACROSS,FACE.cross(ACROSS),FACE])
CROWN = Vector((-6,47,160))


def hand(p):
    """Grip: a round foot, the rest of the heel of the hand, a waist, and a broad head like a shield."""
    body = melt(bone(p,(0,0,20),(-1,2,58),24.6,24),bone(p,(-2,5,58),(-4,29,128),24.5,21),14)
    heel = melt(ell(p,(-17,-2,73),(29,27,21)),ell(p,(-8,-13,64),(26,21,20)),14)
    body = melt(body,heel,16)
    body = melt(body,bone(p,(7,4,62),(8,34,138),20,21),14)
    q = (p-np.array(CROWN))@HEAD.T
    # The shield is wide above and narrows toward the waist.
    head = melt(brick(q,(2,8,-16),(38,25,15),13),brick(q,(4,-26,-18),(27,36,16),13),24)
    head = melt(head,ell(q,(-3,18,-26),(34,26,22)),14)
    body = melt(body,head,20)
    body = carve(body,q[:,2]-.5,4)
    well = brick(p,(-29,-9,103),(15,15,11),6)
    return carve(body,-well,6)


def on_face(u, v):
    p, n = land(hand,CROWN+ACROSS*u+Vector(HEAD[1])*v+FACE*50,-FACE)
    return p, FACE


with part('Stick',345,345,-640):
    pts = sculpt(hand,(-60,-46,2),(56,102,214),3.0,grip)
    rubbed(hand,pts,90,(casting,enamel,enamel),1.3)
    loft([oval(0,0,z,r,r,40) for z,r in ((-6,26),(4,26.4),(12,27.4),(17,27.4),(20,26.4),(22,24))],steel)
    turned(0,0,[(27.9,13),(28.2,14.4),(27.9,16)],nickel,40)
    turned(0,0,[(33,5.6),(33.2,7.6),(31.6,9),(27,10.4)],rubber,44) # Gaiter over the gap of the socket.
    for i in range(3): # Clamp of the grip on its stem.
        a = i*tau/3+.9
        with local(0,0,0,a):
            box(26,0,30,6,13,12,black,1.6)
            rod((27,0,24),(31,0,24),2.6,steel,10)
    up = Vector(HEAD[1])
    # Raised island round the red button, its edge worn pale.
    isle = [(-20,18),(-29,21),(-34,14),(-33,2),(-27,-10),(-18,-24),(-13,-30),(-14,-14),(-14,4)]
    line = [on_face(u,v)[0]+FACE*.15 for u,v in rounded(isle,8,4)]
    tube(line+line[:1],.55,shroud,5)
    tube([q+FACE*.2 for q in line[8:26]],.28,rim,4)
    p, n = on_face(-24,8)
    with aimed(p,n,up):
        turned(0,0,[(8,-1),(7.8,1.6),(6.8,2.2),(6,1)],black,28)
        loft([oval(0,0,d,q,q,26) for d,q in ((0,5.6),(5.4,5.6),(6.6,5),(7,3.4))],red)
    p, n = on_face(-2,14)
    with aimed(p,n,up), local(0,0,0,.2):
        turned(0,0,[(10,-1),(9.8,1.4),(8.6,2),(7.6,.8)],black,28)
        loft([oval(0,0,d,q,q,18) for d,q in ((0,4),(5,4),(6,6.6),(9.4,7),(10.2,6.2))],caps)
        for i in range(4):
            with local(0,0,0,i*tau/4):
                prism([(3.4,9.6),(7.6,8.6),(7.6,11.4),(4.2,11.8)],-2.4,2.4,black,.5)
        for i in range(3):
            stroke(-2.4,-2.4+i*2.4,2.4,-2.4+i*2.4,10.3,.7,rim)
    p, n = on_face(21,7)
    with aimed(p,n,up):
        turned(0,0,[(17.6,-1.4),(17.2,1.6),(15.4,2.6),(14,1.2)],black,44)
        path = [(13.6,0),(13.4,5),(12.4,6.4)]
        for i in range(5):
            q = 11.6-i*2.1
            path += [(q,6.2-i*.55),(q-.7,6.6-i*.55),(q-1.2,6-i*.55)]
        turned(0,0,path+[(.2,3.6)],caps,44)
        turned(0,0,[(13.42,4.6),(12.9,5.8),(12.3,6.45)],rim,44)
    p, n = on_face(3,-12)
    with aimed(p,n,up):
        turned(0,0,[(9.4,-1),(9.2,1.4),(8,2),(7,.8)],black,28)
        rows = [[(6.8*k*(1-c*(i%2))*cos(i*tau/16),6.8*k*(1-c*(i%2))*sin(i*tau/16),d) for i in range(16)] for d,k,c in ((0,.7,0),(4,.7,0),(5,1,.10),(9.4,1,.10),(10.4,.86,.06),(10,.5,0))]
        loft(rows,caps)
    for u,v in ((34,-6),(-31,-14),(16,28)):
        p, n = on_face(u,v)
        with aimed(p-n*.3,n,up):
            tiny(0,0,1.8,0,casting)
    # Ribbed hat in the hollow over the heel of the hand.
    p, n = land(hand,(-34,-20,140),(.16,.22,-1))
    n = Vector((-.45,-.40,.80)).normalized()
    with aimed(p-n*1,n,(0,1,.3)), local(0,0,0,.4): ribbed(8.4,12,5,1.2)
    # Trigger under the head, on the far side, and its guard.
    solid([[(-6+a,b,c) for b,c in ((52,122),(60,119),(66,108),(65,94),(59,86),(55,88),(58,98),(56,110),(49,116))] for a in (-6.4,6.4)],red)
    tube(bent([(-6,42,84),(-6,70,78),(-6,80,100),(-6,78,126)],12,6),2,casting,8)
    # Lever for the little finger at the outer foot, with its knurled wheel; a small knob on the inner side.
    paddle = [(18,-14,50,3,6),(27,-19,47,4.4,8),(34,-22,40,5,10),(38,-23,30,4.6,10),(39,-22,21,3,7)]
    solid([[(x+a*cos(t),y+b*sin(t),z+a*.5*cos(t)) for t in [i*tau/18 for i in range(18)]] for x,y,z,a,b in paddle],casting,True)
    rows = [[(38+d,2+8.6*k*(1-.12*(i%2))*cos(i*tau/28),44+8.6*k*(1-.12*(i%2))*sin(i*tau/28)) for i in range(28)] for d,k in ((-8,.86),(-7,1),(5,1),(6,.86))]
    solid(rows,casting); rod((16,2,44),(30,2,44),5,black,14); rod((44,2,44),(45.4,2,44),4,nickel,14)
    rod((-18,-6,34),(-31,-9,34),5,black,14); rod((-31,-9,34),(-40,-11,34),6.8,caps,18)
    rod((-40,-11,34),(-41,-11.3,34),4.6,rim,14)
    with aimed((0,-21.6,38),(0,-1,.04)):
        slab(pill(0,0,18,9,1.4,2),caps,.9,1.4); say(0,0,'GRIP',2.2,1.05,rim)


# --- What no eye sees ------------------------------------------------------------------------------------------------------------------------------
def drop_unseen(reach_=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing."""
    eyes = [Vector((x,y,z)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole = set()
    for _,_,first,end in moving:
        whole.update(range(first,end))
    solid_ = [i for i,look in enumerate(surfaces) if i not in whole and look[0] != ink]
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


def plain_grain(mesh, station, size, *rest):
    """A quiet, even grain in place of the dirt that the kit projects from above: here the throttle and
    the stick hang over the boards, and would print their outlines on them."""
    rng = np.random.default_rng(35)
    return np.round((.44+.012*viper_finish.noise(rng,(256,256),2)+.008*viper_finish.noise(rng,(256,256),19))*96)/96


viper_finish.paint_map = plain_grain
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Lightning side consoles', str(Path(__file__).with_suffix('.glb')), 'Lightning', lit=True)

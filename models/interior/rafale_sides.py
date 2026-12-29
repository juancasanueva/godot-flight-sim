"""Rafale M sides: the plates that lean under the instrument panel, both consoles, the tall side boards and the
walls behind them, the throttle with its palm rest and the stick on the right console.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places come from a photograph whose camera
stands in the pilot's eye; print and hidden corners from pictures of a simulator.
"""
from bisect import bisect_left
from contextlib import contextmanager
from math import cos, sin, tau, hypot, radians, atan2, sqrt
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

for coat,rgb in [(shell,'5b544b'),(plate,'2a2928'),(rail,'4c473f'),(rim,'6c675f'),(ivory,'8d8a83'),(rubber,'1b1b1c'),(red,'b03a24'),(nickel,'b5b3ab'),(safety,'d2a02a'),(ink,'e6e3d8'),(grip,'9a886e')]:
    recolor(coat,rgb)
steel = paint('Brushed steel', '94928a', .5, .4)
bright = paint('Machined edges', 'b8b4a9', .5, .36)
shroud = paint('Shroud', '101113', .02, .95, .02)
engraving = paint('Engraving', 'd8d5ca', .0, .6)
wall_ = paint('Inner wall', '615a4f', .1, .62)
inner = paint('Inner wall', '494540', .1, .7) # Faces toward the legs,
cheek = paint('Inner wall', '554e45', .1, .66) # and their front part, which the panel's light reaches.
board_ = paint('Side panels', '5f584d', .1, .62)
pressed = paint('Side panels', '575046', .1, .62) # Pads and fairings on the boards.
brown = paint('Unit frame', '4f483f', .1, .62) # Units under the instrument panel.
deck_ = paint('Unit frame', '55514a', .1, .62) # Tops of the consoles.
black = paint('Powder coat', '26262a', .08, .55)
caps = paint('Legend caps', '1c1d1f', .0, .5)
soft = paint('Bakelite', '2a2a2b', .04, .5)
taupe = paint('Bakelite', '7b7165', .04, .55) # Rockers and pads of the grips,
mauve = paint('Bakelite', '85786b', .04, .55) # the plate on the throttle's face,
buff = paint('Molded resin', '9a8c79', .04, .7) # and pieces of another batch of their resin.
iron = paint('Parkerized', '4b4a46', .24, .42)
casting = paint('Phosphate', '57524a', .3, .55)
folds = paint('Instrument rubber', '1e1e1f', .0, .8)
throat = paint('Switch boots', '1d1c1b', .0, .7)
yellow = paint('Yellow tags', 'd2a02a', .0, .5)
white = paint('White keys', 'cfccc2', .0, .5)
paper = paint('Channel card', 'dedbd1', .0, .7)
gridded = paint('Stencil', 'a8402c', .0, .7) # Red and black lines of the cards.
lines_ = paint('Stencil', '2c2b29', .0, .7)
green = paint('Arc green', '2f8d4c', .0, .6)
vermil = paint('Vermilion', 'b23b26', .02, .5)
pink = paint('Vermilion', 'c274a6', .02, .5)
sky = paint('Navy enamel', '2f79b8', .02, .5)
navy = paint('Navy enamel', '2b4672', .02, .6)
webbing = paint('Worn cushion', '4b463b', .0, .9)
loom = paint('Braided sleeve', '2b2a29', .0, .9)
twine = paint('Trim', '8d897c', .0, .9)
scuff = paint('Scuffs', '686156', .1, .7) # Paint polished by boots and sleeves,
rubbed = paint('Scuffs', '857d70', .16, .6) # where the metal starts to show,
dust = paint('Scuffs', '716a5f', .05, .8)
bare = paint('Scuffs', 'c3bfb3', .3, .5) # and the pale edges that hands and helmets chip.
WEAR = (scuff,scuff,scuff,dust,rubbed)


def bulb(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.05,.25,.3)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


DECK, FLOOR, BACK = -665, -906, -484
INNER, WALL = 298, 460 # Edges of the consoles toward the legs, and the wall aft of the boards.
FALL = 33/173 # The front of the consoles rises toward the panel.
KNEE = 44 # Where that begins.
UP, OUT = Vector((0,sin(radians(40)),cos(radians(40)))), Vector((0,-cos(radians(40)),sin(radians(40)))) # Lower plates.
dice = Random(31)


# --- Shapes --------------------------------------------------------------------------------------------------------------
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


def smooth_(corners, n=4):
    """Closed outline through its corners along a smooth curve."""
    k = len(corners)
    return [tuple(p[:2]) for p in finer([(*p,0) for p in corners*3],n)[k*n:2*k*n]]


def rows_(rows, coat, smooth=False):
    """Sheet through closed outlines that face up when they go from the outer one inward."""
    first, n = len(vertices), len(rows[0])
    for row_ in rows:
        vertices.extend(frame_() @ Vector(p) for p in row_)
    for k in range(len(rows)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            face((p+i,p+j,p+n+j,p+n+i),coat,smooth)


def web(grid, coat, toward, smooth=True):
    """Sheet through rows of places; it looks the given way."""
    first, n = len(vertices), len(grid[0])
    grid = [[Vector(p) for p in row_] for row_ in grid]
    i, j = len(grid)//2-(len(grid) > 1), n//2-(n > 1)
    way = (grid[i][j+1]-grid[i][j]).cross(grid[i+1][j]-grid[i][j]).dot(Vector(toward)) > 0
    for row_ in grid:
        vertices.extend(frame_() @ p for p in row_)
    for i in range(len(grid)-1):
        for j in range(n-1):
            p = first+i*n+j
            four = (p,p+1,p+n+1,p+n)
            face(four if way else four[::-1],coat,smooth)


def lay(points, d):
    return [(*p,d) for p in points]


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep_, coat, lining=None, low_=6, n=4):
    """Frame around an opening, its edges broken."""
    o, i = pill(x,y,w,h,r,n), pill(x1,y1,w1,h1,r1,n)
    rows_([lay(o,z-low_),lay(o,z-1),lay(pill(x,y,w-2,h-2,max(r-1,.4),n),z),lay(pill(x1,y1,w1+1.4,h1+1.4,r1+.7,n),z),lay(i,z-.7)],coat)
    rows_([lay(i,z-.7),lay(i,z-deep_)],coat if lining is None else lining)


def solid(rows, coat, smooth=False):
    """Body through closed outlines that may be given in either sense, for parts drawn on both sides."""
    rows = [[Vector(p) for p in row_] for row_ in rows]
    a, b = (sum(row_,Vector())/len(row_) for row_ in (rows[0],rows[-1]))
    big = max(rows,key=lambda r: sum((p-sum(r,Vector())/len(r)).length for p in r))
    n = sum(((p-big[0]).cross(q-big[0]) for p,q in zip(big[1:],big[2:])),Vector())
    loft(rows if n.dot(b-a) > 0 else [r[::-1] for r in rows],coat,smooth)


def prism(points, x0, x1, coat, bevel=1.2):
    """Side outline (forward, up) drawn out along the first axis, its two edges broken."""
    points = ccw(points)
    inset = []
    for (a,b),(c,d),(e,f) in zip(points[-1:]+points[:-1],points,points[1:]+points[:1]):
        p, q = Vector((c-a,d-b)).normalized(), Vector((e-c,f-d)).normalized()
        n = Vector((-p.y-q.y,p.x+q.x))
        inset.append(Vector((c,d))+n.normalized()*bevel/max(.5,n.length/2))
    solid([[(x,p[0],p[1]) for p in row_] for x,row_ in ((x0,inset),(x0+bevel,points),(x1-bevel,points),(x1,inset))],coat)


def block(x0, x1, y0, y1, z0, z1, coat, r=2, bevel=1.2):
    """Box with round upright corners and a broken top edge."""
    x0, x1 = min(x0,x1), max(x0,x1)
    ring = lambda e, z: lay(pill((x0+x1)/2,(y0+y1)/2,x1-x0-e*2,y1-y0-e*2,max(.3,r-e),2),z)
    loft([ring(0,z0),ring(0,z1-bevel),ring(bevel,z1)],coat,False)


def rivet(x, y, z=0, r=2.6, coat=None, h=1, n=6):
    """Low head on a sheet."""
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),shell if coat is None else coat,True)
    face(range(first+n,first+n*2),shell if coat is None else coat)


def flake(p, n, u, a, b, coat):
    """Small irregular spot where the paint came off; `u` is the way the scuff runs."""
    n = Vector(n).normalized()
    p = Vector(p)+n*(.24+dice.random()*.3)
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
    own = [(dice.uniform(x0,x1),dice.uniform(y0,y1),dice.uniform(5,26),dice.uniform(3,13),1) for _ in range(max(3,n//22))]
    pool = [s_ for s_ in [*own,*spots] for _ in range(max(1,round(s_[4])))]
    for _ in range(n):
        x_, y_, a, b, _ = dice.choice(pool)
        x, y = dice.gauss(x_,a), dice.gauss(y_,b)
        if not (x0 < x < x1 and y0 < y < y1) or allowed and not allowed(x,y):
            continue
        k = dice.random()**4
        flake((x,y,z+dice.random()*.12),(0,0,1),(1,dice.gauss(0,.25),0),(.5+4*k)*big,(.3+1.3*k)*big,dice.choice(coats or WEAR))


def chips(points, z, n, coats=None, broad=.8):
    """Bare metal or primer along the corners of a panel, in short uneven pieces."""
    coats = coats or (steel,rim,rubbed,scuff)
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
        stroke(x,y,min(x1-2,x+long*cos(a)),min(y1-2,y+long*sin(a)),z+.13+dice.random()*.08,dice.uniform(.1,.24),dice.choice(coats or (rim,scuff,rubbed)))


def rub(points, r, n, coats=(rubbed,scuff,bare,steel), way=(0,0,1), long=5, wide=.5):
    """Slivers of bare metal along the crown of a rolled edge; `way` is where the wear comes from."""
    pts = [Vector(p) for p in points]
    for _ in range(n):
        i = dice.randrange(len(pts)-1)
        a, b = pts[i], pts[i+1]
        d = (b-a).normalized()
        w = Vector(way); w = (w-d*w.dot(d)).normalized()
        w = (w+d.cross(w)*dice.gauss(0,.4)).normalized()
        k = dice.random()**2
        flake(a.lerp(b,dice.random())+w*r,w,d,.6+long*k,.2+wide*dice.random(),dice.choice(coats))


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


# --- Moulded bodies: the zero of a field of distances --------------------------------------------------------------
def bone(p, a, b, ra, rb):
    """Round rod from a to b with its own radius at each end."""
    a, b = np.array(a,float), np.array(b,float)
    t = np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1)
    return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)


def ell(p, c, r):
    """Ellipsoid."""
    q, r = p-np.array(c,float), np.array(r,float)
    k = np.linalg.norm(q/r,axis=1)
    return k*(k-1)/np.maximum(np.linalg.norm(q/r**2,axis=1),1e-9)


def brick(p, c, half, r, tip=0):
    """Box with round edges, its front end tipped down by `tip`."""
    q = p-np.array(c,float)
    q = np.stack([q[:,0],q[:,1]*cos(tip)-q[:,2]*sin(tip),q[:,1]*sin(tip)+q[:,2]*cos(tip)],1)
    q = np.abs(q)-(np.array(half,float)-r)
    return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r


def melt(a, b, k):
    """Union whose corner is filled over about `k` millimetres."""
    h = np.clip(.5+.5*(b-a)/k,0,1)
    return b+(a-b)*h-k*h*(1-h)


def carve(a, b, k):
    """What both have in common, its edge as soft as `k`."""
    return -melt(-a,-b,k)


def within(p, points):
    """Distance of places (x, y) from a closed outline, negative inside."""
    d, flip = np.full(len(p),1e9), np.ones(len(p))
    for a,b in zip(points,points[1:]+points[:1]):
        a, b = np.array(a,float), np.array(b,float)
        e, w = b-a, p-a
        t = np.clip(w@e/(e@e),0,1)
        d = np.minimum(d,np.linalg.norm(w-t[:,None]*e,axis=1))
        above, under, left = p[:,1] >= a[1], p[:,1] < b[1], e[0]*w[:,1] > e[1]*w[:,0]
        flip = np.where((above & under & left) | (~above & ~under & ~left),-flip,flip)
    return d*flip


def slope_of(field, p, e=.2):
    g = np.stack([field(p+d)-field(p-d) for d in np.eye(3)*e],1)
    return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)


def sculpt(field, low_, high, step, coat):
    """Surface nets: one corner in each cell the surface crosses, moved onto the surface."""
    axes = [np.arange(a,b+step,step) for a,b in zip(low_,high)]
    size = [len(a) for a in axes]
    f = field(np.stack(np.meshgrid(*axes,indexing='ij'),-1).reshape(-1,3)).reshape(size)
    corners = np.stack([f[i:size[0]-1+i,j:size[1]-1+j,k:size[2]-1+k] for i in (0,1) for j in (0,1) for k in (0,1)],-1)
    cells = np.argwhere((corners.min(-1) < 0) & (corners.max(-1) >= 0))
    p = np.array(low_)+(cells+.5)*step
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
    for _ in range(90):
        p = p+way*max(-2,min(6,field(p[None])[0]*.8))
    return Vector(p), Vector(slope_of(field,p[None])[0])


def handled(field, points, count, coats, size=2.2, low_=.012):
    """Spots worn pale where a body bends most and gloves touch it."""
    bend = sum(field(points+d)+field(points-d) for d in np.eye(3)*3)-6*field(points)
    ways = slope_of(field,points)
    chosen = [i for i in np.argsort(-bend)[:len(bend)//6] if bend[i]/9 > low_ and ways[i][2] > -.3]
    for _ in range(count if chosen else 0):
        i = dice.choice(chosen)
        n = Vector(ways[i])
        p = Vector(points[i])+Vector([dice.uniform(-1.5,1.5) for _ in range(3)])
        p -= n*(float(field(np.array(p)[None])[0])-.1)
        flake(p,n,Vector([dice.uniform(-1,1) for _ in range(3)]),dice.uniform(.4,size),dice.uniform(.2,.7),dice.choice(coats))


# --- Fasteners, plates and words --------------------------------------------------------------------------------------
def slotted(x, y, r=4.4, z=3, coat=None):
    """Large slotted screw that stands proud, as along the edges of the consoles."""
    turned(x,y,[(r*1.3,z+.1),(r*1.26,z+.8),(r*1.02,z+.9)],shroud,14)
    loft([oval(x,y,z+d,q,q,14) for d,q in ((0,r),(2.4,r),(3.2,r*.84))],soft if coat is None else coat)
    with local(x,y,0,(x*.7+y*1.3)):
        stroke(-r*.74,0,r*.74,0,z+3.4,1.1,shroud)
        stroke(-r*.7,.8,r*.5,.8,z+3.5,.24,rim)


def cross(x, y, r=2.4, z=3, coat=None):
    """Cross-head screw."""
    turned(x,y,[(r*1.42,z+.1),(r*1.3,z+.5),(r,z+.4)],shroud,10)
    loft([oval(x,y,z+d,q,q,10) for d,q in ((0,r),(.7,r),(1.1,r*.72))],steel if coat is None else coat)
    with local(x,y,z+1.42,x*.9+y):
        stroke(-r*.58,0,r*.58,0,0,r*.28,shroud); stroke(0,-r*.58,0,r*.58,.02,r*.28,shroud)


def bolt(x, y, z=0, r=4.4, coat=None):
    """Hexagon bolt on its washer."""
    loft([oval(x,y,z+d,q,q,12) for d,q in ((0,r*1.42),(.9,r*1.42),(1.1,r*1.3))],iron)
    with local(x,y,0,(x*.7+y*.3)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((1,r),(3.4,r),(4.2,r*.86))],steel if coat is None else coat,False)


def field_(points, z=3, holds=(), coat=None, wear=26, thick=5, kind=slotted, scratch=1):
    """Enamelled plate on a dark seam, its corners rubbed bare."""
    points = ccw(points)
    slab(points,plate if coat is None else coat,z,thick)
    chips(points,z,wear)
    for x,y in holds:
        kind(x,y,z=z)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    scratches(min(xs),max(xs),min(ys)+4,max(ys)-4,round((max(xs)-min(xs))*(max(ys)-min(ys))/900*scratch),z)


def unit(x0, x1, y0, y1, holds=None, z=3, coat=None, wear=16, kind=slotted, scratch=.6, thick=5):
    """Panel of a console; by default two screws at each end, as the makers of these boxes have them."""
    g = 1
    a, b, c, d = min(x0,x1)+g, max(x0,x1)-g, min(y0,y1)+g, max(y0,y1)-g
    if holds is None:
        ys = [c+7,d-7] if d-c > 24 else [(c+d)/2]
        holds = [(x,y) for x in (a+6.4,b-6.4) for y in ys]
    field_([(a,c),(b,c),(b,d),(a,d)],z,holds,plate if coat is None else coat,wear,thick,kind,scratch)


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
    rows = title.split('\n')
    a, b = (max(map(len,rows))*size*1.12+2.6 if w is None else w)/2, (len(rows)*size*1.7+1.4 if h is None else h)/2
    with local(x,y,0,turn):
        plank([(-a,-b,z+.4),(a,-b,z+.4),(a,b,z+.4),(-a,b,z+.4)],caps if coat is None else coat)
        say(0,0,title,size,z+.75,mat)


def patch(points, coat, z):
    """Flat piece of paint or paper."""
    plank(lay(ccw(points),z),coat)


def window(name, x, y, w, h, z=3, edge=2.4, low_=1.4):
    """Live face behind a raised black border."""
    outer, inner_ = pill(x,y,w+edge*2,h+edge*2,2.4,3), pill(x,y,w+.3,h+.3,.6,3)
    rows_([lay(outer,z),lay(outer,z+low_+.5),lay(pill(x,y,w+edge*2-1.2,h+edge*2-1.2,2,3),z+low_+1.2),lay(pill(x,y,w+1.4,h+1.4,1,3),z+low_+1),lay(inner_,z+.5)],black)
    chips(pill(x,y,w+edge*2-1,h+edge*2-1,2,3),z+low_+1.2,10)
    screen(name,x,y,z+.7,w,h,shroud)


# --- Controls -----------------------------------------------------------------------------------------------------------
def tog(x, y, lean_=1, side_=0, long=25, live=None, k=1, z=3, tip=None):
    """Dark switch whose end shows a white ring; a live one is drawn upright, and the game leans it."""
    turned(x,y,[(8.4*k,z+.1),(8.2*k,z+1),(6.6*k,z+1.3)],iron,20)
    turned(x,y,[(6.6*k,z+1.1),(6.4*k,z+3),(5.4*k,z+3.6),(4.4*k,z+2.4),(4.2*k,z+.6)],soft,18)
    disk(x,y,z+1.4,4.4*k,.6,throat,12)
    def lever_():
        loft([oval(0,0,h*long/25,q*k,q*k,12) for h,q in ((0,2),(9,2.2),(12,2.6),(14,3.7),(22.6,4.2),(24,3.9),(24.5,3.4))],iron if tip is None else tip)
        turned(0,0,[(3.36*k,long*.984),(2.9*k,long),(1.7*k,long)],white,14); disk(0,0,long-.1,1.75*k,.5,caps if tip is None else tip,10)
    if live:
        with part('Switch '+live,x,y,z+1.6):
            lever_()
    else:
        with local(x,y,z+1.6), local(0,0,0,-lean_*.3,'X'), local(0,0,0,side_*.3,'Y'):
            lever_()


def crown(x, y, angle=0, r=11, tall=17, live=None, z=3, n=10, step=.64, coat=None):
    """Fluted knob, dark at its skirt and worn bright on its cap, a line from its middle."""
    turned(x,y,[(r+2.6,z+.12),(r+2.4,z+1),(r+.8,z+1.3)],shroud,28)
    def body():
        star = [(r*(1-.13*(max(0,cos(n*a))**2)),a) for a in [i*tau/(n*6) for i in range(n*6)]]
        loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star[::-1]] for d,k in ((.4,1),(tall*.6,.96),(tall*.72,.84))],soft if coat is None else coat)
        loft([oval(0,0,d,r*q,r*q,24) for d,q in ((tall*.62,step+.05),(tall*.94,step),(tall,step-.09))],ivory)
        stroke(0,r*.02,0,r*(step-.1),tall+.16,1.4,caps)
        stroke(0,r*(step+.02),0,r*.8,tall*.72+.2,1.4,ink)
    if live:
        with part('Switch '+live,x,y,z):
            body()
    else:
        with local(x,y,z,-radians(angle)):
            body()


def beak(x, y, angle=0, r=10, tall=16, z=3, coat=None):
    """Knob with a high bar that points."""
    coat = soft if coat is None else coat
    turned(x,y,[(r+2.2,z+.12),(r+2,z+.9),(r+.6,z+1.1)],shroud,26)
    with local(x,y,z,-radians(angle)):
        loft([oval(0,0,d,q,q,28) for d,q in ((.4,r),(tall*.3,r*.98),(tall*.38,r*.86))],coat)
        w = r*.40
        pts = [(-w,-r*.95),(w,-r*.95),(w*1.1,r*.5),(w*.3,r*1.12),(-w*.3,r*1.12),(-w*1.1,r*.5)]
        loft([[(u*k,v*e,d) for u,v in pts] for d,k,e in ((tall*.3,1.15,1),(tall*.9,.96,.97),(tall,.7,.92))],coat,False)
        stroke(0,r*.1,0,r*.96,tall+.2,1.4,ink)


def marks(x, y, r, pairs, size=2.1, z=3.3, far=5.2):
    """Ticks and words round a knob: (degrees clockwise from the top, word)."""
    for degrees,word in pairs:
        a = radians(degrees)
        stroke(x+sin(a)*(r+3.4),y+cos(a)*(r+3.4),x+sin(a)*(r+5.6),y+cos(a)*(r+5.6),z,.6,engraving)
        if word:
            say(x+sin(a)*(r+far+2+len(word)*size*.44),y+cos(a)*(r+far+2+size*.5),word,size,z)


def push(x, y, coat=None, r=3, z=3, tall=4, collar=None):
    """Round button in its collar."""
    turned(x,y,[(r+1.8,z+.1),(r+1.8,z+1.5),(r+.4,z+1.6),(r+.3,z+.4)],soft if collar is None else collar,16)
    loft([oval(x,y,z+h,q,q,16) for h,q in ((.2,r),(tall-.5,r),(tall,r*.8))],caps if coat is None else coat)


def pane(x, y, w, h, coat=None, title='', z=3, size=2.4):
    """Square lamp behind a raised frame."""
    rows_([lay(pill(x,y,w+3,h+3,1.6,2),z),lay(pill(x,y,w+3,h+3,1.6,2),z+2),lay(pill(x,y,w+1.8,h+1.8,1.2,2),z+2.8),lay(pill(x,y,w,h,.8,2),z+2.6),lay(pill(x,y,w,h,.8,2),z+1.4)],black)
    slab(pill(x,y,w-.6,h-.6,.8,2),caps if coat is None else coat,z+2,2.4)
    chips(pill(x,y,w+2,h+2,1.2,2),z+2.8,5)
    if title:
        say(x,y,title,size,z+2.3,scuff)


def spark(x, y, coat, r=3, z=3):
    """Small round lamp in its bezel."""
    turned(x,y,[(r+1.9,z+.1),(r+1.8,z+1.8),(r+.9,z+2.3),(r+.2,z+1.6)],rim,18)
    loft([oval(x,y,z+d,r*k,r*k,16) for d,k in ((.4,1),(1.9,1),(2.8,.78),(3.2,.36))],coat)


def guard(x, y, w=14, long=26, z=3, turn=0, coat=None, lift=.12):
    """Red cover folded over a switch, hinged at its rear edge."""
    with local(x,y,z,turn):
        slab(pill(0,0,w+4,long+5,2,2),black,1.2,2)
        rod((-w/2-2,-long/2+1,3.4),(w/2+2,-long/2+1,3.4),1.9,steel,10)
        with local(0,-long/2+1,3.4), local(0,0,0,lift,'X'):
            k = long/32
            prism([(-1.6*k,-1),(0,5),(5*k,8.6),(20*k,10),(28*k,9),(33*k,3),(31*k,-.6)],-w/2,w/2,red if coat is None else coat,1)
            chips([(-w/2+1,20*k),(w/2-1,20*k),(w/2-1,7*k),(-w/2+1,7*k)],10.2,8,(rubbed,bare,scuff),1)


def ears(x, y, w=17, long=22, z=3, turn=0):
    """Open guard: two red cheeks beside a switch, their cover thrown back."""
    with local(x,y,z,turn):
        slab(pill(0,0,w+3,long+3,2,2),black,1,2)
        for i in (-1,1):
            prism([(-long/2,0),(long*.3,0),(long*.2,8),(-long*.3,11),(-long/2,9)],i*w/2-1.1,i*w/2+1.1,red,.5)
        with local(0,-long/2+1,10), local(0,0,0,2.0,'X'):
            box(0,long*.45,1,w,long*.9,2,red,1.4)
        rod((-w/2-1.6,-long/2+2,9),(w/2+1.6,-long/2+2,9),1.6,steel,8)


def hat(r, coat=None, collar=None, steps=4, tall=9):
    """Hat of a grip: flat rings that rise toward a point, over a dark skirt in its collar."""
    coat = steel if coat is None else coat
    turned(0,0,[(r*1.44,-1.4),(r*1.42,1),(r*1.32,1.9),(r*1.20,1.7),(r*1.14,.2)],iron if collar is None else collar,34)
    disk(0,0,.5,r*1.18,.8,shroud,28)
    loft([oval(0,0,d,q,q,28) for d,q in ((.4,r*.78),(tall*.42,r*.78),(tall*.5,r),(tall*.72,r),(tall*.76,r*.95))],coat)
    for i in range(1,steps):
        q, h = r*(.95-i*.74/steps), tall*(.76+.24*i/(steps-1))
        turned(0,0,[(q,h-tall*.09),(q,h-.25),(q-.3,h)],coat,28)
        turned(0,0,[(q-.3,h),(q-r*.74/steps*.62,h),(q-r*.74/steps*.7,h-tall*.05)],coat,28)
    disk(0,0,tall*1.02,r*(.95-.74*(steps-1)/steps-.52/steps)+.2,1,coat,18)


def dot(r=6, coat=None, tall=4):
    """Round button of a grip in a dark ring with figures."""
    turned(0,0,[(r*1.34,-1.2),(r*1.32,1),(r*1.18,1.7),(r*.96,1.5),(r*.92,-.2)],caps,26)
    loft([oval(0,0,d,q,q,24) for d,q in ((-.4,r*.84),(tall,r*.82),(tall+.8,r*.7))],steel if coat is None else coat)


def ribs(w, h, z, n, coat, tall=1.1):
    """Ribs across a rocker."""
    for i in range(n):
        y = -h/2+(i+.5)*h/n
        prism([(y-h/n*.34,z-.4),(y+h/n*.34,z-.4),(y+h/n*.12,z+tall),(y-h/n*.12,z+tall)],-w/2,w/2,coat,.2)


def pinch(x, y, r=1.9, z=0):
    """Small slotted screw of a grip."""
    turned(x,y,[(r*1.2,z+.12),(r*1.12,z+.5),(r,z+.4)],shroud,16)
    loft([oval(x,y,z+d,q,q,16) for d,q in ((.2,r),(.8,r),(1.1,r*.86))],steel)
    with local(x,y,z+1.24,(x+y)*.4+.6):
        stroke(-r*.84,0,r*.84,0,0,r*.34,shroud)


# --- Where things are ------------------------------------------------------------------------------------------------
_edge = np.array(finer([(100,441.5,-348),(150,440,-338),(231,430,-318),(300,415,-298),(376,398,-284),(440,392,-290)],8)) # Forward, sideways, up.
ROUND = 35 # Radius of the upper rear corner of the boards.


def brow(y):
    """Upper edge of the side boards."""
    h = float(np.interp(y,_edge[:,0],_edge[:,2]))
    k = 118+ROUND-y
    return h-ROUND+sqrt(max(0,ROUND**2-k*k)) if k > 0 else h


def across(y, z):
    """Where the side boards stand."""
    h = float(np.interp(y,_edge[:,0],_edge[:,2]))
    t = max(0,(h-z)/(h+640))
    low = float(np.interp(y,(118,225,262,300,337,376),(432,432,424,408,391,391)))
    return float(np.interp(y,_edge[:,0],_edge[:,1]))*(1-t)+low*t


def tray(y, s=0):
    """Height of the tops: the lower plates, the slope behind them, the level part. The box of the stick stands
    higher on the right."""
    if y >= 337:
        return min(-300,max(-487,-487+(y-341)/.4045))
    if s > 0 and 125 <= y <= 245:
        return -597.6-(245-y)*.1677
    if y >= 217:
        return -487-(337-y)*1.1917
    return max(DECK,-632-(217-y)*FALL)


def leg(y, s=0):
    """Edge of the plates and consoles toward the legs."""
    table = ((BACK,298),(206,298),(232,288),(337,288),(365,279),(395,270),(430,264),(460,262)) if s < 0 else ((BACK,298),(244,298),(256,288),(337,288),(365,279),(395,270),(430,264),(460,262))
    return float(np.interp(y,*zip(*table)))


def spot(s, y, z, off=0):
    """Place on a side board, `off` millimetres in front of it."""
    return Vector((s*(across(y,z)-off),y,z))


@contextmanager
def onboard(s, y, z, turn=0):
    a, b = spot(s,y+3,z)-spot(s,y-3,z), spot(s,y,z+3)-spot(s,y,z-3)
    n = a.cross(b)
    with aimed(spot(s,y,z),n if n.x*s < 0 else -n,b), local(0,0,0,turn):
        yield


@contextmanager
def under(x=0, up_=0, turn=0):
    """On the leaning plates below the panel: x across, `up_` (negative) down from their upper edge."""
    with aimed(Vector((x,337,-487))+UP*up_,OUT,UP), local(0,0,0,turn):
        yield


@contextmanager
def deck(x=0, y=0, turn=0):
    """On the level part of a console; as in tray_craft.py the panels end at z = 3."""
    with local(x,y,DECK-3,turn):
        yield


@contextmanager
def ramp(x=0, y=0, turn=0):
    """On the slope at the front of the consoles; `y` as seen from above."""
    n = Vector((0,-FALL,1)).normalized()
    with aimed(Vector((x,y,tray(y)))-n*3,n,(0,1,0)), local(0,0,0,turn):
        yield


@contextmanager
def crate(x=0, y=0, turn=0):
    """On the box of the stick."""
    n = Vector((0,-.1677,1)).normalized()
    with aimed((x,y,-597.6-(245-y)*.1677),n,(0,1,0)), local(0,0,0,turn):
        yield


@contextmanager
def inboard(s, y=0, z=0):
    """Upright side of a console, seen from the seat; its second axis is the height."""
    with aimed((s*leg(y,s),y,z),(-s,0,0)):
        yield


@contextmanager
def aft(s, x, y, z, turn=0):
    """Upright sheets aft of the boards."""
    with aimed((s*x,y,z),(-s,0,0)), local(0,0,0,turn):
        yield


# --- Shell ------------------------------------------------------------------------------------------------------------------
def span(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


CORNER = [118,118.8,121,125,130,136,144,153]
for s in (-1,1):
    # Side board: a sheet with a rolled edge.
    ys = CORNER+span(153,420,15)[1:]
    foot = lambda y: DECK-8 if y < 217 else tray(y)-7 if y < 337 else -487+(y-337)/.4045-7
    grid = [[spot(s,y,brow(y)+(min(foot(y),brow(y)-1)-brow(y))*k) for k in (0,.04,.1,.2,.32,.45,.6,.75,.88,1)] for y in ys]
    web(grid,board_,(-s,0,0))
    web([[p+Vector((s*6,0,0)) for p in row_] for row_ in grid],wall_,(s,0,0))
    rim_ = [spot(s,y,brow(y),-3) for y in reversed(ys) if y <= 418]+[spot(s,118,z,-3) for z in span(brow(118)-6,DECK-6,30)]
    tube(rim_,3.7,board_,10)
    rub(rim_,3.75,150,(rubbed,scuff,bare,dust),(-s*.5,0,1),8,.8)
    rub(rim_[-13:],3.75,60,(rubbed,bare,steel,scuff),(-s,-.6,0),9,.8)
    # Pressed pad with two screws along its upper part.
    pad = smooth_([(299,-309),(305,-326),(319,-338),(350,-337),(392,-329),(422,-318),(431,-306),(424,-298),(398,-297),(360,-298),(322,-302)],3)
    mid = (364,-316)
    lines = [[spot(s,mid[0]+(y-mid[0])*k,mid[1]+(z-mid[1])*k,d) for y,z in pad] for k,d in ((1.03,-1),(1.01,2.2),(.975,3.2),(.94,2.8),(.91,1.7),(.6,1.7),(.3,1.7),(.02,1.7))]
    first, n = len(vertices), len(pad)
    for row_ in lines:
        vertices.extend(row_)
    for k in range(len(lines)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            four = (p+i,p+j,p+n+j,p+n+i)
            face(four if s < 0 else four[::-1],pressed,True)
    for y,z in ((398,-306),(376,-308)):
        with onboard(s,y,z):
            cross(0,0,3,1.8,iron)
    # Dark heads low down, wear where sleeves pass.
    for y,z in ((262,-477),(250,-490),(261,-485)):
        with onboard(s,y,z):
            rivet(0,0,.1,2.6,shroud,1.4,10)
    for _ in range(130):
        y, z = dice.choice(((dice.gauss(170,40),dice.gauss(-520,40)),(dice.uniform(120,330),dice.uniform(-560,-330)),(dice.gauss(210,30),dice.gauss(-440,30)),(dice.uniform(120,330),brow(dice.uniform(153,330))-dice.uniform(4,12))))
        if 122 < y < 330 and foot(y)+12 < z < brow(y)-3:
            k = dice.random()**4
            flake(spot(s,y,z,.1),(-s,0,0),(0,1,dice.gauss(0,.5)),.5+4*k,.2+.7*k,dice.choice((scuff,scuff,dust,scuff,rubbed)))
    # Rail along the foot of the board, with the heads that hold it.
    run = span(268 if s > 0 else 268,124 if s > 0 else 218,18)
    web([[spot(s,y,z,o) for z,o in ((-528,.3),(-532,3),(-556,8),(-560,8),(-582,8),(-585,.3))] for y in run],casting,(-s,0,0),False)
    with aimed(spot(s,run[0],-556,4),(0,1,0)):
        box(0,0,.2,9,54,.4,casting)
    rub([spot(s,y,-531,3) for y in run],0,40,(rubbed,scuff,dust,bare),(-s,0,.6),8,.8)
    rub([spot(s,y,-557,8) for y in run],0,50,(rubbed,scuff,bare,steel),(-s,0,.4),9,.7)
    for y,z in ((217,-566),(207,-543),(160,-566),(146,-543),(243,-543)):
        if y > run[-1]+4:
            with onboard(s,y,z):
                cross(0,0,3,7.4 if z < -556 else 5.4,iron)
    with onboard(s,251,-556):
        block(-5.4,5.4,-11,11,6,9,shroud,1.6,.6)

    # Leaning plate under the panel, from the legs out to the board.
    web([[Vector((s*x,y,tray(y)+(0 if y < 337 else 6))) for x in (leg(y,s),340,across(y,tray(y))+3)] for y in span(244.9 if s > 0 else 217,337,12)+[342]],shell,(0,-.77,.64),False)
    if s > 0: # Its lower edge, turned down behind the box of the stick.
        quad([(leg(244.9,s),244.9,tray(244.9)),(across(244.9,-600)+3,244.9,tray(244.9)),(across(244.9,-600)+3,244.9,-606),(leg(244.9,s),244.9,-606)],shell,(0,-1,0))
    seam_ = [Vector((s*(leg(y,s)+.8),y,tray(y)-.8)) for y in span(246 if s > 0 else 218,336,14)]
    tube(seam_,1.8,shell,8)
    rub(seam_,1.9,70,(rubbed,scuff,bare,dust),(-s*.6,-.6,.6),8,.6)
    # Strips behind the edges of the quarter panels, so that no light comes past them.
    back_ = lambda z, d=7: 337+d+(z+487)*.4045
    web([[Vector((s*x,back_(z),z)) for x in (376,across(back_(z),z)+4)] for z in span(-492,-291,20)],inner,(0,-1,0),False)
    web([[Vector((s*x,back_(z,9),z)) for x in (leg(back_(z,9),s)-1,330,376)] for z in span(-494,-440,18)],inner,(0,-1,0),False)

    # Faces toward the legs, down to the floor.
    ys = [460,445,430,412,395,380,365,351,341,337,320,300,280,262,250] if s > 0 else [460,445,430,412,395,380,365,351,341,337,320,300,280,262,245,232,220,206,180,140,100,60,KNEE,0]
    ys += [245.01,244,215,180,150,125] if s > 0 else []
    ys = sorted(set(ys),reverse=True)
    web([[Vector((s*leg(y,s),y,h)) for h in (tray(y,s),(tray(y,s)*2+FLOOR)/3)] for y in ys],cheek,(-s,0,0))
    web([[Vector((s*leg(y,s),y,h)) for h in ((tray(y,s)*2+FLOOR)/3,FLOOR)] for y in ys],inner,(-s,0,0))
    rest_ = [125,100,60,KNEE] if s > 0 else [0]
    web([[Vector((s*INNER,y,h)) for h in (tray(y),(DECK+FLOOR)/2,FLOOR)] for y in rest_+[-60,-180,-300,-400,BACK]],inner,(-s,0,0),False)

    # Tops of the consoles under the panels; they run on under the boards to the wall.
    web([[Vector((s*x,y,tray(y)-3)) for x in (INNER-(0 if y < 206 else 4),380,WALL+2)] for y in (218,160,100,KNEE,0,-120,-240,-360,BACK)],deck_,(0,0,1),False)
    lip = [(y,tray(y)) for y in ((205,150,90,KNEE,0,BACK) if s < 0 else (124,90,KNEE,0,-331))]
    solid([[(s*x,y,z+d) for x,d in ((297.6,-9),(297.6,-1.6),(299.2,0),(305,0),(305,-9))] for y,z in lip],deck_)
    rub([(s*298.2,y,z-.6) for y,z in lip],.2,170,(rubbed,bare,scuff,steel),(-s,0,1),10,.8)

    # Wall behind the boards, the shelf above it, and the end behind the panel.
    web([[Vector((s*x,y,z)) for x,z in ((WALL,-345),(WALL,-430),(WALL,-560),(WALL,-690))] for y in (430,300,200,118,20,-100,-220,-340,BACK)],wall_,(-s,0,0),False)
    quad([(s*384,430,-345),(s*(WALL+2),430,-345),(s*(WALL+2),430,-690),(s*384,430,-690)],wall_,(0,-1,0))
    web([[Vector((s*x,y,-352)) for x in (456,488,524)] for y in (112,0,-120,-240,-360,BACK)],wall_,(0,0,1),False)
    past = lambda y: across(y,-300)/-float(np.interp(y,_edge[:,0],_edge[:,2])) # Ahead of there it falls away along the sight line over the board.
    web([[Vector((s*x,y,z)) for x,z in ((across(y,-352)+5,-352),(past(y)*352-5,-352),(524,-524/past(y)-6))] for y in (430,380,330,280,230,180,140,112)],wall_,(0,0,1),False)
    quad([(s*(past(112)*352-5),112.6,-352),(s*524,112.6,-352),(s*524,112.6,-524/past(112)-6)],wall_,(0,1,0))
    solid([[(s*x,y,z) for x,z in ((446.7,-353.6),(448.2,-352),(456,-352),(456,-362),(449.6,-366),(446.7,-364))] for y in (112,-100,-300,BACK)],pressed) # A little behind the rail of the canopy.
    quad([(s*446,111.4,-352.4),(s*WALL,111.4,-352.4),(s*WALL,111.4,-366),(s*446,111.4,-366)],pressed,(0,1,0))

for s in (-1,1):
    # The pale line: paint that ladders, boots and the canopy have worn off along the shelf.
    knots = [[dice.random() for _ in range(700)] for _ in range(4)]
    wave = lambda i, v, long: (lambda q,t: knots[i][q]*(1-t)+knots[i][q+1]*t)(int(v/long),(v/long)%1)
    ys = [110-i*2.6 for i in range(int((108-BACK)/2.6))]
    wide = [(max(0,wave(0,110-y,5)*3.4+wave(1,110-y,46)*4.4-2.9),max(0,wave(2,110-y,4)*3+wave(1,110-y,46)*4-2.7)) for y in ys]
    for i in range(len(ys)-1):
        coat = bare if wave(3,i*2.6,17) > .34 else rubbed
        for k,place in enumerate((lambda y, w: (s*(446.3+w),y,-351.7),lambda y, w: (s*445.7,y,-353.4-w))):
            a, b = wide[i][k], wide[i+1][k]
            if a+b > .3:
                quad([place(ys[i],0),place(ys[i],a+.05),place(ys[i+1],b+.05),place(ys[i+1],0)],coat,(0,0,1) if k == 0 else (-s,0,0))
    # Fairings that stand in front of the wall, their corners round.
    lean_ = lambda z: 440-(-432-z)*.05
    runs = ((104,-206),(-215,BACK+6)) if s < 0 else ((104,BACK+6),)
    for a,b in runs:
        o = ccw(pill((a+b)/2,-490,a-b,116,19,6))
        way = lambda pts, d: [(s*(lean_(z)-d),v,z) for v,z in pts]
        solid([way(o,-1.5),way(o,1),way(pill((a+b)/2,-490,a-b-2,114,18,6),1.8)],pressed)
        rub([Vector(p) for p in way(o,1.4)]+[Vector(way(o,1.4)[0])],.1,150,(rubbed,bare,scuff,dust),(-s,0,.8),9,.8)
        for i in range(round((a-b)/62)+1):
            y = a-20-i*((a-b-40)/round((a-b)/62))
            for z in (-446,-534):
                with aft(s,lean_(z)-1.8,y,z):
                    turned(0,0,[(3.6,.02),(3.4,.34),(.1,.36)],board_,12)
            rod((s*(lean_(-520)),y-6,-520),(s*WALL,y-6,-520),5,casting,8)
        for _ in range(round((a-b)*.26)):
            y, z = dice.uniform(b+8,a-8), dice.choice((dice.gauss(-470,16),dice.uniform(-544,-436),dice.gauss(-538,6)))
            if -545 < z < -435:
                k = dice.random()**4
                flake((s*(lean_(z)-1.8),y,z),(-s,0,0),(0,1,dice.gauss(0,.35)),.6+5*k,.2+.7*k,dice.choice((scuff,scuff,dust,rubbed)))
    # Between shelf and fairing: stiffeners, a loom and a pipe in clamps; below it a row of heads and an angle.
    for y in range(80,-480,-93):
        solid([[(s*x,y+d,z) for x,z in ((WALL+1,-366),(449,-366),(449,-420),(WALL+1,-446))] for d in (-1.2,1.2)],wall_)
        with aft(s,WALL,y-14,-404):
            rivet(0,0,0,2.8,casting); rivet(0,-22,0,2.8,casting)
    bundle([(s*(451+(i%2)*1.4),y,-392-(i%2)*2) for i,y in enumerate(range(116,-486,-75))],7,2.2,[loom,rubber,loom,folds],13,3)
    tube([(s*453,116,-412),(s*453,BACK,-412)],3.2,rail,8)
    solid([[(s*x,y,z) for x,z in ((WALL+1,DECK+22),(WALL-2,DECK+22),(WALL-3,DECK+2),(WALL-22,DECK-.6),(WALL-22,DECK-4),(WALL+1,DECK-4))] for y in (117,BACK)],rail)
    for y in range(100,-480,-58):
        with aft(s,WALL,y,-598):
            cross(0,0,3.4,0,iron)
        with deck(s*446,y-20):
            cross(0,0,2.6,3,iron)
    # Side toward the legs: seams, heads, a loom in clamps, scuffs of boots.
    for y in ((180,60,-90,-240,-390) if s < 0 else (108,-20,-160,-300,-410)):
        quad([(s*297.7,y-.7,tray(y)-12),(s*297.7,y+.7,tray(y)-12),(s*297.7,y+.7,FLOOR+4),(s*297.7,y-.7,FLOOR+4)],shroud,(-s,0,0))
        for i in range(5):
            with inboard(s,y-9,tray(y)-24-i*44):
                cross(0,0,2.6,0,iron)
    path = [Vector((s*(leg(436,s)+5),440,-717)),Vector((s*(leg(428,s)-5),430,-719)),Vector((s*(leg(412,s)-9),412,-723))]+[Vector((s*(leg(y,s)-9),y,z)) for y,z in ((390,-728),(340,-738),(270,-748),(190,-754),(90,-756),(-20,-752),(-140,-758),(-280,-752),(-420,-756))]
    bundle(path,7,2.4,[loom,rubber,loom,folds],9,3)
    with aimed((s*leg(436,s),437,-717.6),(-s,0,0)): # Sleeve in the wall where it goes on forward.
        turned(0,0,[(15,-.6),(15,1.4),(13.4,2.6),(10.6,2.8),(9.6,1.6),(9.4,-1)],rubber,28); disk(0,0,.2,9.8,.5,shroud,24)
    for y,z in ((384,-730),(270,-748),(90,-756),(-140,-758),(-300,-753)):
        with aimed((s*leg(y,s),y,z),(-s,0,0)):
            block(-7,7,-13,13,0,17,casting,2); cross(0,-10,2.2,17); cross(0,10,2.2,17)
    tube([(s*(leg(y,s)-4),y,z) for y,z in ((454,-770),(390,-776),(320,-784),(240,-794),(120,-800),(-60,-800),(-300,-800),(BACK,-800))],3,rail,8)
    for _ in range(240):
        y, k = dice.choice((dice.gauss(300,60),dice.gauss(180,60),dice.uniform(-100,440))), dice.random()**4
        z = dice.uniform(-880,tray(y,s)-8) if dice.random() < .5 else tray(y,s)-6-abs(dice.gauss(0,14))
        if -480 < y < 440:
            flake((s*(leg(y,s)-.7),y,z),(-s,.12 if y > 337 else 0,0),(0,1,dice.gauss(.2,.6)),.6+6*k,.3+1.4*k,dice.choice((scuff,scuff,dust,rubbed)))
    # Lines of the front part, which the lamps of the panel light: a pressed door and heads.
    for a,b in (((420,-360),(382,-470)),((382,-470),(350,-560)),((350,-560),(346,-700)),((346,-700),(420,-720)),((420,-720),(420,-360))):
        p, q = (Vector((s*(leg(y,s)-.5),y,z)) for y,z in (a,b))
        tube([p,q],.7,shroud,4)
    for y,z in ((410,-396),(392,-462),(362,-556),(356,-690),(412,-706),(412,-560)):
        with aimed((s*leg(y,s),y,z),(-s,.0,0)):
            cross(0,0,2.6,.4,iron)

# --- Lower left plate: gear, hook and the engine start ---------------------------------------------------------------------
gear_on = [bulb('GEAR '+side,'5dff8a','173a23') for side in ('LEFT','NOSE','RIGHT')]
hook_on, apu_on, fcs_on = (bulb(name,'5dff8a','173a23') for name in ('HOOK','APU','FCS TEST'))


def striped(w, h, z, step=9.5):
    """Yellow face with broad black bars."""
    patch(pill(0,0,w,h,1.2,2),yellow,z)
    t = -(w+h)/2
    while t < (w+h)/2:
        pts = [(t-step*.27-h/2,-h/2+.3),(t+step*.27-h/2,-h/2+.3),(t+step*.27+h/2,h/2-.3),(t-step*.27+h/2,h/2-.3)]
        poly = clip(pts,w/2-.3)
        if len(poly) > 2:
            patch([p for p in poly],caps,z+.32)
        t += step


with under():
    # Upper unit.
    field_([(-393,-20),(-302,-3),(-301,-95),(-397,-93)],3,(),brown,34)
    for x,y in ((-386,-27),(-307,-10),(-307.5,-88.5),(-390,-86.5)):
        cross(x,y,3.1)
    scratches(-392,-304,-90,-26,16,3,(rim,scuff))
    with part('Handle GEAR',-310,-35,-6):
        solid([[(a*2.4,b*w,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((-8,3),(8,4.4),(22,5),(33,5.4))],soft)
        with local(0,0,34), local(0,0,0,.40,'Y'): # Two thin red wheels; the pilot sees their knurled treads.
            rod((-8.4,0,0),(8.4,0,0),3,steel,12)
            for i in (-1,1):
                row_ = lambda x, r, kn: [(i*x,(r-kn*(j%2))*cos(j*tau/48),(r-kn*(j%2))*sin(j*tau/48)) for j in range(48)]
                solid([row_(1.8,8.6,0),row_(2,10.8,.1),row_(2.6,11.7,.7),row_(6.8,11.7,.7),row_(7.6,10.8,.1),row_(8,8.4,0)],vermil,False)
                solid([[(i*x,r*cos(j*tau/16),r*sin(j*tau/16)) for j in range(16)] for x,r in ((7.8,4.2),(8.8,4),(9.2,2.6))],iron)
    opened(-310,-35,15,56,3,-310,-35,10.6,51,2.4,4.4,7,black,shroud,2,3)
    patch([(-315.6,-61),(-304.4,-61),(-304.4,-9),(-315.6,-9)],shroud,-2.4)
    chips(pill(-310,-35,14,55,2.6,3),4.4,14)
    say(-322.6,-21,'UP',2.7); say(-323.4,-62,'DOWN',2.5); say(-324,-68.4,'GEAR',3.2)
    for (x,y),coat in zip(((-352,-31),(-342,-23),(-332,-31)),gear_on):
        spark(x,y,coat,3)
    pane(-337,-48.5,16,16,caps)
    # Hook: a striped flap on its hinge over the button, and its lamp.
    block(-392,-359,-67,-38,3,5,black,1.6,.6)
    with local(-375.4,-39.4,12.6), local(0,0,0,.16,'X'), local(0,-13,0):
        slab(pill(0,0,31,26,1.4,2),black,.2,2.4)
        striped(30,25,.4)
        chips(pill(0,0,30.4,25.4,1.2,2),.5,16,(bare,rubbed,steel),1.2)
    for x in (-389.6,-361.2):
        prism([(-65,4),(-40,4),(-38,12),(-52,10),(-64,6)],x-.7,x+.7,black,.3)
    rod((-391.6,-39.4,12),(-359.2,-39.4,12),1.9,steel,10)
    say(-375,-73.4,'HOOK',3.2)
    spark(-353.6,-57,hook_on,3)
    tog(-347,-80,-1,-.4,22,None,.86)
    say(-331,-74,'ON',2.5); say(-324,-80.4,'RFL',2.8); say(-330,-86.6,'OFF',2.5); lined([(-337.6,-75),(-337.6,-86)],3.3,.6,False)
    for x,y in ((-362,-86),(-389,-76)):
        cross(x,y,1.7,3,iron)

    # Lower unit: the start panel.
    field_([(-397.6,-98.4),(-301,-98.4),(-298,-188),(-396.6,-188)],3,(),brown,34)
    for x,y in ((-392.4,-103.6),(-306.2,-103.6),(-303.6,-183),(-391.6,-157.6)):
        cross(x,y,2.8)
    scratches(-396,-300,-186,-100,18,3,(rim,scuff))
    for y,word in ((-118.6,'AC'),(-141,'DC')): # Octagonal buttons with white signs.
        turned(-386,y,[(9.4,3.1),(9.2,4.4),(8.2,5),(7.6,4)],shroud,24)
        with local(-386,y,0,tau/16):
            loft([[(u,v,z) for u,v,_ in oval(0,0,0,r,r,8)] for z,r in ((3.2,7.6),(9.4,7.4),(10.8,6.4))],soft,False)
            chips([p[:2] for p in oval(0,0,0,7,7,8)],10.2,12,(steel,bare,rubbed),1.2)
        if word == 'AC':
            wave = [(-386+u,y+1.9*sin(u*tau/8.4)) for u in [-4.2+i*.6 for i in range(15)]]
            for a,b in zip(wave,wave[1:]):
                stroke(*a,*b,11.1,1.1,white)
        else:
            for v in (-1.7,1.7):
                stroke(-390,y+v,-382,y+v,11.1,1.2,white)
    say(-371,-104.4,'RESET',2.2); say(-374.6,-111.4,'AC',2.4); say(-374.8,-131.4,'DC',2.4)
    lined([(-369.6,-109),(-369.6,-153),(-366.6,-156.4),(-303,-156.4)],3.3,1,False)
    say(-338,-103.8,'ENG START',3.5)
    say(-357.4,-110.8,'L',2.6); say(-318.6,-110.8,'R',2.6); say(-338,-110.8,'NORM',2.6)
    pane(-357.4,-121.4,15,13.4,caps,'ECS'); pane(-318.6,-121.4,15,13.4,apu_on)
    say(-318.6,-121.4,'APU',2.4,5.4,shroud)
    say(-361.6,-136.6,'TEST',2.4); say(-314.4,-136.6,'STBY',2.4); say(-338,-152.4,'OFF',2.4); say(-313,-152.4,'EXT',2.4)
    curve = [(-338+19.4*sin(radians(a)),-131.6-19.4*cos(radians(a))) for a in range(-66,67,6)]
    lined([p for p in curve[:8]],3.3,1.1,False); lined([p for p in curve[-8:]],3.3,1.1,False)
    turned(-338,-131.6,[(14.6,3.1),(14.4,5),(13,6),(9,8.4),(6,9.4),(.2,9.6)],soft,36)
    with part('Switch START',-338,-131.6,1): # The flat handle: a blade that leans in the slot of its dome.
        side_ = [(-15,7),(-16.6,13),(-16,26),(-12.6,30),(8,33),(15.6,28),(17.4,15),(15.6,7)]
        prism(side_,-5.6,5.6,soft,1.4)
        prism([(-11,3),(11,3),(11,11),(-11,11)],-7.4,7.4,soft,1.6)
        quad([(-1.1,-9,31),(1.1,-9,31),(1.1,6.4,33.3),(-1.1,6.4,33.3)],white,(0,-.2,1))
        for _ in range(26):
            t = dice.random()
            i = dice.choice((2,3,4))
            (a,b),(c,d) = side_[i], side_[i+1]
            flake((dice.choice((-4.4,4.4,dice.uniform(-4,4))),a+(c-a)*t,b+(d-b)*t+.1),(0,(d-b)*-.1,1),(0,1,.2),dice.uniform(.6,3),dice.uniform(.3,.8),dice.choice((bare,steel,rubbed)))
    for x,word,live in ((-371.6,'BATT','BATT'),(-345.4,'AVIONICS','POWER')): # Clear of the lever's drum.
        say(x-(1 if live == 'BATT' else -.8),-163,word,3.6)
        tog(x,-176,1,0,23,live,.92)
        say(x+10,-172,'ON',2); say(x+10.2,-181.4,'OFF',2)
    for x,word,ring_ in ((-323.2,'ENG',False),(-308.4,'FCS',True)):
        say(x,-163,word,2.6)
        with local(0,0,0):
            push(x,-174.6,soft,5.4,3,6.4,rim)
        if ring_:
            turned(x,-174.6,[(3.6,9.5),(2.5,9.7)],white,20); disk(x,-174.6,9.7,1.1,.3,white,10)
        else:
            patch([(x-1.8,-176.4),(x+1.8,-176.4),(x+1.8,-172.8),(x-1.8,-172.8)],white,9.7)

    # --- Lower right plate: the page selector, its lamp, and the radar switch on the slope below ----------------------------------
    field_([(286.6,-21),(389,-14),(391,-78),(289.6,-70)],3,(),brown,30)
    for x,y in ((293,-27.4),(382.6,-21),(384,-70.6),(296,-64.4)):
        cross(x,y,3)
    scratches(292,386,-68,-26,14,3,(rim,scuff))
    tog(312,-47,1,.5,27,None,.8)
    say(312,-32,'HSI',2.6); say(327,-45,'ECM',2.6); say(313,-61.6,'SA',2.6); say(298.4,-49,'FUEL',2.6)
    pane(347,-51,16.6,16,caps)
    for x,y in ((372,-34),(372,-60)):
        rivet(x,y,3,2,iron)
    field_(pill(317,-105,52,47,3,3),2.4,((295.6,-86.6),(338.4,-86.6),(295.6,-123.4),(338.4,-123.4)),brown,24,4,lambda x, y, z: cross(x,y,2.2,z))
    say(317,-91,'RADAR',3.9,2.7)
    tog(317,-107,1,0,24,'RADAR',.96,2.4)
    say(331,-102,'ON',2.3,2.7); say(331.6,-112,'OFF',2.3,2.7)
    worn(292,420,-140,-82,60,((300,-134,20,6,6),),WEAR,.1,1,lambda x, y: not (290 < x < 345 and y > -130))
    worn(292,300,-140,-10,26,(),(scuff,dust,rubbed),.1)
    for x,y in ((300,-136),(352,-92),(352,-134),(404,-90),(404,-60)):
        cross(x,y,2.8,0,iron)

# --- Left console: levers of the auxiliary unit ---------------------------------------------------------------------------------
with ramp(-338,150):
    block(-37,37,-58,56,-1,12,black,4); chips(pill(0,-1,72,112,3.4,3),12,30,(steel,rubbed,bare),1)
    for x in (-19,19):
        opened(x,0,17,86,3,x,0,8.4,78,3,13.6,4,black,shroud,2,3)
        patch([(x-4.4,-39),(x+4.4,-39),(x+4.4,39),(x-4.4,39)],shroud,12.24)
        for i in (-1,1): # Rails along the slots.
            box(x+i*6.4,-6,15.4,2.6,62,2,soft,.6)
        solid([[(x+a,b,z) for a in (-3.2,3.2)]+[(x+a,b+5,z+.6) for a in (3.2,-3.2)] for b,z in ((26,13),(27,21),(26,26))],iron)
        solid([[(x+w*cos(t),y,z+h*sin(t)) for t in [j*tau/14 for j in range(14)]] for y,z,w,h in ((6,24,2,2),(8,25,4.4,3.6),(30,28,5,4),(40,30,5.6,5),(44,31,5.4,5.4))],soft,True)
        with aimed((x,44,31),(0,.62,.78),(0,1,0)):
            loft([oval(0,0,d,r,r,22) for d,r in ((-4,7),(3,7.4),(4.6,6.6))],soft)
            turned(0,0,[(6.4,4.7),(6,5.6),(3.6,5.7)],vermil,22); disk(0,0,5.6,3.7,.8,white,14)
    for y,word in ((36,'FIX'),(18,'NORM'),(-8,'IDLE'),(-32,'STOP')):
        say(0,y,word,2.5,12.3)
    for i in range(2):
        stroke(-3+i*6,-14,-3+i*6,-25,12.3,.7,engraving); stroke(-3+i*6,-25,-4.8+i*6,-22.6,12.3,.7,engraving); stroke(-3+i*6,-25,-1.2+i*6,-22.6,12.3,.7,engraving)
    for x,y in ((-32,-52),(32,-52),(-32,50),(32,50),(0,-52)):
        cross(x,y,2.4,12,iron)
    say(0,49,'AUX ENG',2.6,12.3)

# --- Left console: radio window and code of the transponder --------------------------------------------------------------------------
with ramp(0,65):
    unit(-306,-414,-19,19,((-311.4,0),(-405,0)))
    say(-331,12.4,'RADIO',3); say(-331,-13.4,'CHANNEL',2.3)
    window('RADIO',-331,1,34,10,3)
    crown(-366,-1,30,8,13); say(-366,12.6,'SELECT',2.2)
with deck():
    # Transponder.
    unit(-306,-414,-7,43)
    crown(-392,30,0,8,13); marks(-392,30,8,((-80,'5'),(-40,'6'),(0,'7'),(40,'0'),(80,'1')),2)
    ears(-372,14,15,22); tog(-372,14,-1,0,20,None,.7,4); say(-388,8,'HOLD',2.2); say(-356.4,24,'ZERO',2.2)
    tog(-352,30,1,0,20,None,.72); say(-352,18.4,'IDENT',2.1)
    say(-330,35,'IFF',3.2)
    beak(-330,14,-20,9.6,16); marks(-330,14,9.6,((-62,'INH'),(-20,'NORM'),(34,'7600'),(72,'EMGY')),2.1)
    # Displays, and the jettison button under its striped cover.
    unit(-306,-414,-59,-7,((-407.4,-53),(-313.4,-14),(-380,-12.2),(-352,-53)))
    guard(-396,-26,14,24,3,tau/2); say(-380,-20,'MDPU',2.4); say(-380,-27,'RESET',2.3); say(-396,-43,'OFF',2.2)
    tog(-370,-44,0,1,22,None,.8); say(-381.6,-44,'L',2.4); say(-360,-44,'R',2.4); say(-370,-33.4,'LD',2.3)
    tog(-350,-20,1,0,22,None,.8); say(-338.6,-16,'HUD',2.4); say(-338.6,-24,'HLD',2.4)
    say(-329,-34,'SEL JETT',2.6)
    opened(-329,-47,31,20,2,-329,-47,26,16,1.4,5,4,black,shroud,2,2)
    patch([(-342.4,-55.4),(-315.6,-55.4),(-315.6,-38.6),(-342.4,-38.6)],shroud,3.4)
    push(-321,-47,red,4.4,3.4,4)
    with local(-342,-47,9), local(0,0,0,-.18,'Y'):
        slab([(0,-9.4),(17,-9.4),(17,9.4),(0,9.4)],black,.2,2)
        with local(8.6,0,0):
            striped(16.4,18,.4,8)
            chips(pill(0,0,16.4,18,1,2),.5,9,(bare,steel),1.2)
    rod((-342,-56,9),(-342,-38,9),1.8,steel,8)
    # Lamps outside.
    unit(-306,-414,-89,-59,((-311.4,-74),(-408.6,-74)))
    for x,word in ((-392,'STROBE'),(-362,'FORM'),(-333,'NAV')):
        tog(x,-76,0 if word == 'FORM' else 1,0,20,None,.74); say(x,-64.4,word,2.4)
        say(x+13.4,-70.6,'BRT',1.8); say(x+13.4,-76,'DIM',1.8); say(x+13.4,-81.4,'OFF',1.8)
    # Lights inside: the two knobs that the pilot needs at night have large words.
    unit(-306,-414,-143,-89,((-408.6,-94),(-408.6,-138),(-311.4,-138),(-366,-94)))
    tog(-400,-114,0,.6,20,None,.76); say(-400,-101.6,'TEST',2.4); say(-400,-128,'LIGHTS',2.5)
    crown(-379,-118,-40,7.4,12,None,3,8); say(-379,-104.4,'DAY',2.3); say(-379,-131.6,'NIGHT',2.3)
    crown(-352,-122,0,10.6,17,'FLOOD'); say(-352,-101.4,'FLOOD',3.7)
    crown(-323,-122,0,10.6,17,'NVG'); say(-323,-101.4,'NIGHT\nVISION',3.6)
    for x in (-352,-323):
        lined([(x+14.4*sin(radians(a)),-122+14.4*cos(radians(a))) for a in range(-140,141,14)],3.3,.8,False)
        say(x-12,-137.4,'0',2.2)
    say(-352,-139.2,'CONSOLES',2); say(-323,-139.2,'OVHD',2)
    # Trims and the flight controls.
    unit(-306,-414,-193,-143)
    tog(-396,-166,0,0,20,None,.76); say(-391.6,-152.4,'P/R TRIM',2.4)
    ears(-369,-166,15,24,3,0); tog(-369,-166,1,0,20,None,.7,4); say(-369,-184,'GAIN',2.4); say(-353.6,-159,'NORM',2); say(-353.6,-173,'EMGY',2)
    tog(-341,-164,0,0,18,None,.7); say(-341,-152.4,'RUD TRIM',2.3)
    tog(-341,-183,-1,0,18,None,.7,3,red); say(-355,-187.6,'BACKUP',1.9); say(-328.6,-187.6,'MAIN',1.9)
    pane(-321,-170,15,15,fcs_on); say(-321,-156.6,'FCS',2.8)
    # Volume.
    unit(-306,-414,-253,-193,((-409.6,-229),(-310.4,-217),(-356,-247.4),(-370.4,-198.6)))
    for i,word in enumerate(('R1','R2','DTL1','DTL2','IC')):
        crown(-401+i*20.4,-208,-30+i*23,6.6,12,None,3,8); say(-401+i*20.4,-221,word,2.3)
    for x,word,a in ((-398,'VA',30),(-370,'SIL',-20),(-342,'MLS',55),(-316,'TLB',0)):
        crown(x,-238,a,7.6,14); say(x,-226.4,word,2.3)
    worn(-412,-308,-250,40,130,(),(scuff,dust,scuff,rubbed),3.2,.8)
    scratches(-412,-308,-250,40,50,3.2)

    # --- Left console, behind: bin, striped cover and the emergency panel -------------------------------------------------------------------
    block(-416,-366,-324,-257,0,24,casting,3)
    with local(-416,-290,24), local(0,0,0,-.10,'Y'): # Its lid, bent from sheet, with a finger tab.
        block(0,52,-34,34,.4,3.2,casting,5); block(50,58,-9,9,.4,2.2,casting,2)
        rub([(4,-33,3.2),(48,-33,3.2),(51,-29,3.2),(51,29,3.2),(48,33,3.2),(4,33,3.2)],.1,50,(steel,bare,rubbed),(0,0,1),7,1)
    rod((-417,-322,26),(-417,-259,26),2.8,steel,10)
    solid([[(x,y,z) for y,z in ((-324,0),(-257,0),(-257,10),(-268,19),(-324,19))] for x in (-363,-308)],black)
    with local(-335.5,-296,19.2):
        striped(54,55,0,10)
    with aimed((-335.5,-262.5,14.6),(0,.63,.77),(0,1,0)):
        striped(54,13,.25,10)
    rub([(-309,-323,19.6),(-309,-268,19.6),(-309,-257,10.6)],.2,26,(bare,steel,caps),(0,0,1),6,1); rub([(-362,-268,19.6),(-309,-268,19.6)],.2,20,(bare,steel),(0,.3,1),6,1)
    unit(-306,-420,BACK-2,-328,())
    with local(-363,-405,0,tau/4):
        W, H = 146, 108
        opened(0,0,W+8,H+8,3,0,0,W-4,H-4,2,17,14,black,None,4,2)
        patch(pill(0,0,W-4,H-4,1,2),caps,3.4)
        chips(pill(0,0,W+7,H+7,3,3),17,44,(steel,bare,rubbed),1.6)
        for u,v,w,coat,title,left,right,tip in (
                (-47,36.6,46,yellow,'LP XFEED','OP','CL',None),(0,36.6,46,yellow,'FDR XFEED','OP','CL',None),(47,36.6,46,yellow,'EXT DUMP','','',None),
                (-47,12.2,46,yellow,'EXT TRANS','','',None),(0,12.2,44,pink,'ACG 1','OFF','ON',None),(47,12.2,44,green,'L MAIN COCK','OP','CL',red),
                (-47,-12.2,46,vermil,'TAIL HOOK','CUT','',None),(0,-12.2,44,pink,'EMGY','AIR','N',None),(47,-12.2,44,green,'APU MAIN COCK','OP','CL',red),
                (-47,-36.6,46,pink,'BATT','AUTO','ON',None),(0,-36.6,44,pink,'ACG 2','OFF','ON',None),(47,-36.6,44,green,'R MAIN COCK','OP','CL',red)):
            patch(pill(u,v,w-2,22,.8,2),coat,3.8)
            tag(u,v+7.4,title,2,3.8)
            tog(u,v-3,0,-1,18,None,.62,3.8,tip)
            for word,o in ((left,-15),(right,15)):
                if word:
                    tag(u+o,v-3,word,1.9,3.8)
        for v in (24.4,0,-24.4):
            box(0,v,8.4,W-6,1.4,5,black)
        for u,v,h in ((-23.6,-12,72),(23.6,-12,72)):
            box(u,v,8.2,1.4,h,5,black)
        for u in (-58,-20,20,58):
            slotted(u,-H/2-9.4,4,3)
        # Its lid stands open against the wall: dark rubber outside, blue inside, clips that hold the levers.
        rod((-W/2,H/2+5,17),(W/2,H/2+5,17),2.6,steel,10)
        with local(0,H/2+5,17), local(0,0,0,radians(80),'X'):
            block(-W/2-2,W/2+2,2,99,-3,0,black,4,.8)
            chips(pill(0,50.5,W+2,95,4,3),0,40,(bare,steel,rubbed),1.6)
            patch(pill(0,50,W-10,86,2,2),navy,.5)
            for i in range(12):
                u, v = -56+(i%4)*37+(i//4)*3, 20+i//4*27
                web([[(u+a,v+8*cos(t),1+9*sin(t)) for a in (-6,6)] for t in [j*.4488 for j in range(8)]],sky,(0,0,1))
                disk(u,v-8.4,3.4,3,3,iron,10)
    for x,y in ((-436,20),(-436,-60),(-436,-180),(-440,-300),(-440,-440)):
        cross(x,y,2.6,0,iron)
    worn(-452,-416,-470,100,60,(),WEAR,.2)

# --- Right console: box of the stick and the plates behind it --------------------------------------------------------------------
STAND = (365,218,-615) # Where the stick turns.
with crate(364.5,185):
    opened(0,0,133.8,121.6,3,.5,11,98,93,17,0,24,deck_,black,14,6)
    patch(pill(.5,11,98,93,17,6),shroud,-23)
    chips(pill(0,0,131,119.6,3,5),0,34,(steel,rubbed,bare),1.3); chips(pill(.5,11,100,95,18,6)[::-1],0,50,(steel,bare,rubbed),1.1)
    for x,y in ((-59,-52),(-20,-53),(20,-53),(58,-52),(-59,-8),(59,-8)):
        slotted(x,y,3.6,0)
    worn(-62,62,-56,-38,26,(),WEAR,.1); worn(-64,-51,-50,56,20,(),(rubbed,scuff,steel),.1)
quad([(298,124.9,-618),(across(125,-630)+1,124.9,-618),(across(125,-630)+1,124.9,-660),(298,124.9,-660)],inner,(0,-1,0))
quad([(298,245.1,-597.8),(across(245,-600)+1,245.1,-597.8),(across(245,-600)+1,245.1,-612),(298,245.1,-612)],deck_,(0,1,0))
for i in range(5): # Folds of the gaiter, round above and square at the foot.
    k = i/5
    ring = lambda d, e: [(364+x,212-6*k+y,-609-15*k*1.4+d) for x,y in pill(0,0,54+38*k+e,51+34*k+e,20-5*k,5)]
    rows = [ring(0,-5),ring(-.6,-1),ring(-1.8,.6),ring(-3,-1),ring(-4.2,-6)]
    solid(rows,folds,True)

with ramp(364,84):
    unit(-58,58,-40,-23,((-51,-31.5),(51,-31.5)),3,deck_)
    unit(-58,58,18,40,((-51,24),(51,24)),3,deck_)
    unit(-58,58,-22,17,((-51,-15),(-51,10),(51,10)),3,plate)
    tog(-22,-3,1,0,22,None,.84); say(-22,14,'LASER',2.8); say(-9,3,'ON',2.4); say(-9,-9,'OFF',2.4)
    ears(24,-4,15,24); push(24,-4,red,4.4,4,3); say(3,7,'RESET',2.2); say(3,1,'DTL',2.2)
with deck():
    for a,b in ((14,43),(-18,14),(-60,-18)):
        unit(306,424,a,b,None,3,deck_,20)
    worn(309,420,-58,42,70,((340,-30,24,12,5),),WEAR,3.1); scratches(309,420,-58,42,26,3.1)
    # Canopy: a latch in its own block.
    block(352,430,-129,-62,-1,24,casting,3); chips(pill(391,-95.5,76,65,2.4,3),24,40,(steel,bare,rubbed),1.5)
    opened(397,-92,54,30,3,397,-92,46,22,2,26.4,16,black,shroud,3,3)
    with local(388,-92,20):
        prism([(-9,0),(9,0),(9,12),(6,14),(-6,14),(-9,12)],-16,16,soft,1.4)
        turn_say(-6,0,'CANOPY',2.6,-tau/4,14.3); turn_say(3,0,'CL    OP',2.6,-tau/4,14.3)
    prism([(-101,26),(-83,26),(-83,34),(-86,38),(-98,38),(-101,34)],408,416,steel,1)
    say(372,-118,'CANOPY',3.2,24.3); cross(357,-122,2.4,24,iron); cross(424,-122,2.4,24,iron); cross(357,-68,2.4,24,iron); cross(424,-68,2.4,24,iron)
    # Parking brake: words on their own plate ahead of the handle, and the house in which its rod runs.
    block(301,350,-81,-62,-1,9,plate,2); chips(pill(325.5,-71.5,47,17,1.6,2),9,20,(steel,bare,rubbed),1.4)
    say(325.5,-67.6,'PARKING',3.7,9.3); say(325.5,-75.8,'BRAKE',3.7,9.3)
    block(299,350,-129,-82,-1,2.6,deck_,2)
    block(299,319,-330,-236,-1,32,casting,4,2); chips(pill(309,-283,18,92,3,3),32,26,(steel,bare,rubbed),1.4)
    with aimed((309,-236,20),(0,1,0)):
        turned(0,0,[(8.6,0),(8.6,2.4),(7.6,3.4),(5.4,3.2),(5.2,0)],steel,24)
    block(300,319,-234,-130,-1,1.6,deck_,1.5)
    for y in (-150,-215,-250,-318):
        cross(314 if y > -236 else 309,y,2,1.6 if y > -236 else 32,iron)
with aimed((309,-98,DECK+17),(0,1,0)), part('Switch BRAKE'): # Its rod comes out of the house as the pilot pulls it forward.
    rod((0,0,-176),(0,0,-9),4.4,iron,18)
    solid([[(r*cos(t),r*sin(t),z) for t in [j*tau/22 for j in range(22)]] for z,r in ((-26,6),(-24,8),(-10,8),(-6,9))],soft,True)
    ring = [(p.x,p.y) for p in (Vector((*q,0)) for q in rounded([(-9,-9.4),(9,-9.4),(9,9.4),(-9,9.4)],5,4))]
    solid([[(x,v*k,u*k) for u,v in ring] for x,k in ((14,.62),(12.4,.86),(9,1),(-14,.97),(-30,.98),(-37.6,1),(-40.4,.86),(-41.6,.62))],soft,True) # The bar for the hand.
    with aimed((-14,9.24,0),(0,1,0),(0,0,1)):
        slab(pill(0,0,40,8.6,1.4,2),caps,.5,.6)
        say(0,0,'P BRAKE',2.7,.8)
    for _ in range(40):
        x, t = dice.uniform(-39,11), dice.gauss(.3,.8)
        flake((x,9.2*cos(t) if abs(t) < .5 else 8.6*cos(t),8.9*sin(t)),(0,cos(t),sin(t)),(1,dice.gauss(0,.4),0),dice.uniform(.6,4),dice.uniform(.2,.6),dice.choice((scuff,iron,rubbed,steel)))
with deck():
    # Air and safety: print that is read with the head turned to the right.
    unit(321,428,-186,-131)
    with local(375,-158.5,0,-tau/4):
        beak(0,37,38,10.6,18); marks(0,37,10.6,((-118,'C'),(118,'H')),2.6); down_(-20,37,'TEMP',2.3,5)
        lined([(15*sin(radians(a)),37+15*cos(radians(a))) for a in range(-110,111,14)],3.3,.8,False)
        say(0,18.6,'VOICE ALERT',2.2); tog(0,8,1,.4,21,None,.76); say(-15,8,'TEST',2); say(15,8,'OFF',2)
        lined([(-21,-3.4),(21,-3.4)],3.3,.9,False)
        say(0,-7.6,'GEN SFTY',2.3); tog(0,-18,1,-.4,20,None,.76,3,red); say(-15,-18,'HOT',2.1); say(15,-18,'SAFE',2.1)
        lined([(-21,-28.4),(21,-28.4)],3.3,.9,False)
        say(2,-32.4,'RA OVRD',2.3); ears(0,-42.4,14,16,3,tau/4); tog(0,-42.4,0,.5,18,None,.66,4)
    # Air of the cockpit: blue, its lid folded back.
    unit(321,428,-245,-187,())
    with local(375,-216,0,-tau/4):
        opened(0,0,56,106,2.4,0,0,47,96,1.6,12,9,black,navy,4,2); patch(pill(0,0,47,96,1,2),caps,3.3)
        chips(pill(0,0,55,105,2.4,3),12,30,(steel,bare,rubbed),1.4)
        for v,title,left,right in ((36,'DEFOG','CL','OP'),(12,'DECONT','AUTO','DCT'),(-12,'DUMP','NORM','RAM'),(-36,'BLEED/AIR','OP','CL')):
            patch(pill(0,v,45.4,22,.8,2),sky,3.7)
            tag(0,v+7.8,title,2,3.7)
            tog(0,v-2,.3,1,18,None,.62,3.7)
            tag(-15.4,v-2,left,1.8,3.7); tag(15.4,v-2,right,1.8,3.7)
        box(0,24,8.4,46,1.4,5,black)
    rod((322,-246,13),(427,-246,13),2.4,steel,10)
    with local(0,-246,13), local(0,0,0,radians(102),'X'): # The lid stands behind it, seen from the front.
        block(323,427,2,50,-2.6,0,black,3,.8)
        chips(pill(375,26,102,46,3,3),0,20,(bare,steel),1.4)
        with local(750,0,-2.6,tau/2,'Y'):
            patch(pill(375,26,96,42,2,2),navy,.5); chips(pill(375,26,102,46,3,3),0,26,(bare,steel),1.4)
            for x in (339,363,387,411):
                web([[(x+8*cos(t),y,1+9*sin(t)) for y in (22,33)] for t in [j*.4488 for j in range(8)]],sky,(0,0,1))
                disk(x,18,3,2.6,2.6,iron,10)
    # Test panel.
    unit(321,428,-306,-252)
    with local(375,-279,0,-tau/4):
        pane(0,38,20,14,caps,'BITE',3,2.4); pane(0,18,20,14,caps,'GO',3,2.4)
        ears(0,-6,17,24); tog(0,-6,1,.3,20,None,.72,4)
        say(-13,-25,'LONG',2.4); say(13,-25,'SHORT',2.4); say(0,-32,'OFF',2.4); say(0,-41,'TEST',2.6)
    for a,b in ((-360,-307),(-416,-361),(BACK-2,-417)):
        unit(300 if b < -330 else 321,428,a,b,None,3,deck_,20)
    unit(300,319.6,-360,-332,(),3,deck_,8)
    worn(324,426,-476,-310,60,(),WEAR,3.1); scratches(324,426,-476,-310,30,3.1)
    for y in (100,20,-60,-160,-280,-400):
        cross(438,y,2.6,0,iron)
with aft(1,WALL,-20,-622): # Small switch at the foot of the wall.
    block(-30,30,-13,13,0,5,black,2); tog(-15,0,1,0,16,None,.6,5); say(11,0,'RUDDER',2.6,5.3)

# --- Cards on the boards ------------------------------------------------------------------------------------------------------------
with onboard(-1,174,-410,.10):
    W, H = 94, 84
    slab(pill(0,0,W,H,1.4,3),paper,1.3,1.4); chips(pill(0,0,W-1,H-1,1.4,3),1.2,16,(dust,scuff),1.2)
    say(-13,35.6,'AIRSTART / WINDMILLING',2.3,1.7,lines_); say(-13,30.6,'ENVELOPES',2.3,1.7,lines_)
    lined([(-37,26.8),(3,26.8),(3,20.6),(-37,20.6)],1.6,.4,True,lines_); say(-17,23.7,'T49 < 1152K',2,1.7,lines_)
    stroke(-41.4,-28,-41.4,35,1.6,.6,lines_); stroke(-41.4,-28,42,-28,1.6,.6,lines_); patch([(-43,34.4),(-39.8,34.4),(-41.4,38.6)],lines_,1.62)
    say(-44.4,33,'Z',2,1.7,lines_); say(41,-31.6,'KT',2,1.7,lines_)
    patch([(-31,-27),(-18,-27),(-10,-7),(-2,-7),(8,17),(0,17),(-9,-1),(-20,-1)],green,1.92) # Start with the auxiliary unit,
    patch([(14,-27),(26,-27),(39,6),(29,6)],vermil,1.92); patch([(29.4,6.6),(39.3,6.6),(43,16),(41,24),(33,24),(30.6,16)],lines_,1.92) # and with the wind alone.
    patch([(-22,-17.4),(-8,-17.4),(-8,-12.4),(-22,-12.4)],paper,2.24); say(-15,-14.9,'N2 > 10',1.8,2.6,lines_)
    patch([(17,-5),(37,-5),(37,3.4),(17,3.4)],paper,2.24); lined([(17,-5),(37,-5),(37,3.4),(17,3.4)],2.56,.35,True,lines_); say(27,-.8,'WINDMILL\nRELIGHT',1.7,2.9,lines_)
    for i in range(9): # Its dashed limits.
        if i%2 == 0:
            for a,b,c,d in ((-20,2,3,24),(3,24,28,26),(9,-27,24,10)):
                stroke(a+(c-a)*i/9,b+(d-b)*i/9,a+(c-a)*(i+1)/9,b+(d-b)*(i+1)/9,1.6,.45,gridded)
    for x,y,word in ((-24.4,4,'10000FT'),(-8,20.4,'15000FT'),(16,28.6,'20000FT')):
        say(x,y,word,1.7,1.7,lines_ if word[0] == '1' else gridded)
    for x,y,word,a in ((-36,-20,'250KT',1.1),(10,2,'350KT',1.15),(24,-20,'400KT',1.15),(43,-6,'500KT',1.2)):
        turn_say(x,y,word,1.6,a,2.3,lines_)
    for i,(coat,word) in enumerate(((green,'ENG START WITH APU: STOP TO IDLE'),(vermil,'WINDMILLING: N2 > 13 STOP TO IDLE'))):
        stroke(-41,-33.6-i*4.4,-33,-33.6-i*4.4,1.6,1.2,coat); say(-3,-33.6-i*4.4,word,1.6,1.7,lines_)
with onboard(1,196,-385,-.14):
    W, H = 92, 60
    slab(pill(0,0,W,H,1.2,3),paper,1.3,1.4); chips(pill(0,0,W-1,H-1,1.2,3),1.2,14,(dust,scuff),1.2)
    cols, rows = (-43.6,-31,-16,-2,13,28,43.6), [26-i*6.5 for i in range(9)]
    for i,y in enumerate(rows):
        stroke(cols[0],y,cols[-1],y,1.6,.55 if i in (0,1,8) else .35,lines_ if i in (0,1,8) else gridded)
    for i,x in enumerate(cols):
        stroke(x,rows[0],x,rows[-1],1.64,.4,lines_ if i in (0,1,6) else gridded)
    for i,(a,b) in enumerate(zip(cols,cols[1:])):
        say((a+b)/2,rows[0]-3.3,('KT','CLEAN','2 TANKS','3 TANKS','G MAX','AOA')[i],1.7,1.8,lines_)
        for j in range(7):
            v = ('%d' % (120+j*60),'%d.%d' % (3+j,j*3%10),'%d.%d' % (2+j,j*7%10),'%d.%d' % (2+j*4//5,j*5%10),'%d.%d' % (min(9,3+j),j*2%10),'%d' % (29-j*2))[i]
            say((a+b)/2,rows[j+1]-3.3,v,1.7,1.8,gridded if (i+j)%5 == 3 else lines_)

# --- Stick --------------------------------------------------------------------------------------------------------------------------
class Face:
    """Flat front of a grip, on which its switches sit: across, up, and out toward the pilot."""
    def __init__(self, middle, look, corners):
        self.middle, self.look = Vector(middle), Vector(look).normalized()
        self.across = Vector((0,0,1)).cross(self.look).normalized()
        self.up = self.look.cross(self.across)
        self.outline = smooth_(corners,4)
        self.turn = np.array([self.across,self.up,self.look])

    def flat(self, p):
        q = (p-np.array(self.middle)) @ self.turn.T
        return within(q[:,:2],self.outline), q[:,2]

    @contextmanager
    def on(self, x=0, y=0, z=0, turn=0):
        with aimed(self.middle,self.look), local(x,y,z,turn):
            yield


HEAD = Face((347,274.2,-396.2),(-.2,-.74,.65),[(-51.6,6),(-42,27),(-19,39),(12,42),(26,35),(32,20),(28.4,1),(22,-25),(14.6,-35),(0,-40),(-17,-40),(-31,-33),(-42,-20),(-49,-8)]) # Clear of the board when the pilot rolls fully right.
REST = [(323,242),(329,221),(346,206),(372,197),(400,192),(415,197),(417,210),(407,232),(393,249),(370,259),(343,257),(326,251)]
REST_ = smooth_(REST,3)


def moulding(p):
    """The grip: a waist on the base, the thin rest for the edge of the hand, the neck, and the broad head."""
    body = bone(p,(364,212,-612),(367,225.6,-574),18,21.4)
    body = melt(body,ell(p,(347,223,-572),(18,19,13)),11)
    d = within(p[:,:2],REST_)
    r2 = (p[:,0]-368)**2+(p[:,1]-236)**2
    sheet_ = np.abs(p[:,2]-(-555-.07*(p[:,0]-368)-.0024*r2))-(2+np.clip(-d,0,24)*.15)
    body = melt(body,carve(d,sheet_,3.4),9)
    body = melt(body,bone(p,(367,235,-564),(354.6,265.6,-446),21,23),13) # A straight column.
    d, w = HEAD.flat(p)
    head = carve(d+np.maximum(0,-w-13)*.42,w,5)
    head = carve(head,-w-42,13)
    body = melt(body,head,13)
    body = carve(body,w,4)
    return np.maximum(body,-608-p[:,2])


with part('Stick',*STAND), local(*(-p for p in STAND)):
    pts = sculpt(moulding,(286,172,-611),(422,322,-350),2.7,grip)
    handled(moulding,pts,120,(rubbed,scuff,bare,taupe),1.7)
    # Foot: two square plates and four bolts.
    with local(364,212,0):
        solid([lay(pill(0,0,60-q,57-q,6-q/3,3),z) for z,q in ((-613,2),(-612.4,0),(-607,0),(-606,2))],taupe)
        solid([lay(pill(0,0,55-q,52-q,5-q/3,3),z) for z,q in ((-606.4,1),(-605.6,0),(-601,0),(-600,2))],grip)
        chips(pill(0,0,59,56,6,3),-606.2,24,(bare,steel,rubbed),1.5); chips(pill(0,0,53.6,50.6,5,3),-600.2,18,(bare,taupe,rubbed),1.2)
        for x in (-21,21):
            for y in (-19.4,19.4):
                bolt(x,y,-600,3.5)
    solid([lay(pill(364,212,72-q,68-q,10,4),z) for z,q in ((-624,0),(-617,8),(-612.4,14))],folds,True)
    with HEAD.on():
        # Two broad hats at the right, the stepped one at the top, the round button.
        for u,v,r in ((16.6,20.6,8.6),(9.6,-16,8.6)):
            with local(u,v,-.2):
                hat(r,None,grip); chips(pill(0,0,r*2.7,r*2.7,None,6),1.5,8,(rubbed,steel),1)
        with local(-13,19.4,-.2,.4):
            turned(0,0,[(12.6,-1.2),(12.4,.9),(11,1.4),(10.2,.4),(9.8,-1)],caps,32); disk(0,0,-.2,10.2,.6,shroud,28)
            solid([lay(pill(0,0,q,q,2.4,3),z) for z,q in ((-.4,11),(3.4,11),(4,15),(8,15.4),(8.4,13.4),(9,13.2),(9.4,10.8),(10,10.6),(10.4,8.2),(11,8),(11.4,5.6))],iron)
            for i in range(3):
                chips(pill(0,0,14.6-i*2.8,14.6-i*2.8,2,2),8.4+i,7,(steel,bare),1)
        with local(-32.6,14.6,-.2):
            dot(6.2)
        # Rocker in three parts in its slanted slot.
        with local(-18.6,-17,-.1,.56):
            solid([lay(pill(0,0,q,41+q-15,2.4,3),z) for z,q in ((-.8,16),(.9,15.8),(1.5,14.6))],caps)
            patch(pill(0,0,12.8,38.6,1.6,3),shroud,1.82)
            for v,h,tall in ((13.2,11,4.2),(-13.2,11,4.2),(0,13.4,6.4)):
                solid([lay(pill(0,v,12-q,h-q,1.2,2),z) for z,q in ((1.4,0),(tall-.9,0),(tall,1.4))],taupe)
                if v:
                    with local(0,v,0):
                        ribs(10.4,9.4,tall,5,soft,.8)
                else:
                    loft([oval(0,0,z,r,r,20) for z,r in ((tall-.4,5),(tall+1.6,5),(tall+2.4,4.2))],steel)
        for u,v in ((-24.4,31),(-1.4,9.4),(7.4,-33.6)):
            pinch(u,v,2.9)
    # Trigger and paddle ahead of the neck.
    solid([[(x,y-20,z+17) for y,z in ((318,-452),(331,-458),(336,-474),(331,-492),(320,-508),(314,-506),(321,-490),(323,-474),(316,-464),(304,-466))] for x in (354,366)],vermil)
    solid([[(x,y,z) for y,z in ((270,-500),(279,-504),(277,-532),(262,-560),(254,-560),(266,-532))] for x in (364,374)],vermil)
    # Small buttons at the inner side of the neck.
    for a,r in (((300,254,-500),4.6),((300,248,-519),3.6)):
        p, n = land(moulding,a,(1,.05,0))
        with aimed(p-n*1.2,(n+Vector((0,-.6,.3))).normalized()):
            dot(r,caps,3)
    # Ribbed plate at the inner side of the foot, the lever ahead of it, and a link across the waist.
    p, n = land(moulding,(290,223,-573),(1,0,0))
    with aimed(p-n*2,(-1,.10,-.10)):
        solid([lay(pill(0,0,38-q,17-q,5,4),z) for z,q in ((-1,0),(4,0),(5,1.6))],taupe)
        for i in range(9):
            box(-10.4+i*2.6,0,5.8,1.2,13,1.2,soft,.3)
    finger = finer([(337,246,-570,5,3.4),(335.4,249,-560,6.4,4),(335,251.4,-544,6.4,3.8),(335.4,253.4,-524,5.4,3.2),(335.6,254.4,-512,4.4,2.6),(335.8,254.8,-507.6,2.4,1.6)],3) # A flat finger, round at its end.
    solid([[(x+a*cos(t),y+b*sin(t),z) for t in [j*tau/18 for j in range(18)]] for x,y,z,a,b in finger],grip,True)
    p, n = land(moulding,(368,150,-588),(0,1,0))
    with aimed(p+n*1.6,(.1,-1,.12),(0,0,1)), local(0,0,0,-.16):
        slab(pill(0,0,50,6,2.6,3),iron,1,2.4); rivet(0,0,1,2.4,steel,1.6,10); chips(pill(0,0,49,5,2.4,3),1,8,(bare,steel),1)

# --- Throttle ------------------------------------------------------------------------------------------------------------------------------
HUB = (-374,176,-547) # Axis of the drum in which the lever ends.
TOP = Face((-359,236,-399),(.22,-.75,.63),[(-39,44),(-22,47),(8,43),(24,32),(33,13),(36,-14),(34,-35),(28,-48),(20,-57),(14,-70),(12,-92),(-23,-92),(-28,-62),(-31,-42),(-33,-24),(-37,-1),(-40,26)])


def lever_(p):
    """The grip of the throttle: a flat front that runs down into the shaft, and the shaft into the drum."""
    d, w = TOP.flat(p)
    head = carve(d+np.maximum(0,-w-12)*.34,w,5)
    head = carve(head,-w-40,14)
    body = melt(head,bone(p,(-358,204,-462),(-368,188,-510),19,21),13)
    body = melt(body,bone(p,(-368,188,-510),HUB,20,20),8)
    return carve(body,w-.0,4)


def rest(p):
    """What the lever stands in: a block at the board, a bridge, and the rest for the palm that falls to the rear."""
    body = brick(p,(-413,162,-548),(18,50,25),7)
    body = melt(body,brick(p,(-377,118,-549),(52,24,25),10),10)
    palm = melt(brick(p,(-382,58,-580),(48,60,17),15,-.30),ell(p,(-344,86,-572),(28,38,21)),16)
    body = melt(body,palm,16)
    body = np.maximum(body,-np.where(p[:,0] > -402,np.hypot(p[:,1]-HUB[1],p[:,2]-HUB[2])-29.6,9)) # Room for the drum.
    # Dish of the palm, and the flat side that carries the switches.
    dish = ell(p,(-384,50,-541),(38,50,20))
    body = carve(body,-dish,9)
    side_ = (p-np.array((-331,72,-566)))@np.array((.93,-.05,.36))-2
    return carve(body,side_,5)


pts = sculpt(rest,(-434,-10,-616),(-318,216,-514),3.1,grip)
handled(rest,pts,90,(rubbed,scuff,bare,taupe),1.8)
for a,b in (((-411,190,-480),0),((-411,132,-480),0),((-372,118,-480),0)): # Screws of its shell.
    p, n = land(rest,a,(0,0,-1))
    with aimed(p-n*.6,n,(0,1,0)):
        cross(0,0,3.2,0,steel)
rows = [] # Pad of the palm: a piece of cloth laid into the dish, sewn along its edge.
for k,up in ((1.04,-1),(1,.9),(.93,1.7),(.5,1.7),(.001,1.7)):
    row_ = []
    for t in [j*tau/28 for j in range(28)]:
        c, d = cos(t), sin(t)
        c, d = (abs(q)**.62*(1 if q > 0 else -1) for q in (c,d))
        p, n = land(rest,(-385+c*27*k*(1-.12*d),46+d*34*k,-500),(0,0,-1))
        row_.append(p+Vector((0,0,up)))
    rows.append(row_)
web([row_+row_[:1] for row_ in rows],webbing,(0,0,1))
for i in range(0,28,1): # Stitches.
    a, b = rows[2][i].lerp(rows[3][i],.12), rows[2][(i+1)%28].lerp(rows[3][(i+1)%28],.12)
    for k in (.1,.6):
        tube([a.lerp(b,k)+Vector((0,0,.2)),a.lerp(b,k+.3)+Vector((0,0,.2))],.35,twine,4)
for a,way,what in (((-352,112,-500),(0,0,-1),'dot'),((-404,100,-500),(0,0,-1),'slot'),((-344,128,-500),(0,0,-1),'cup'),
        ((-290,112,-552),(-1,0,-.1),'stud'),((-290,84,-566),(-1,0,0),'dot'),((-290,58,-574),(-1,0,0),'hat'),((-290,106,-575),(-1,0,0),'wheel')):
    p, n = land(rest,a,way)
    with aimed(p-n*.4,n,(0,1,.2)):
        if what == 'dot':
            dot(5.4,caps if way[0] else steel,3)
        elif what == 'slot':
            slab(pill(0,0,14,9,2,3),caps,.9,2)
        elif what == 'cup':
            turned(0,0,[(13,-2),(12.6,1.2),(11,1.8),(9.8,.6),(9.6,-2)],taupe,30); disk(0,0,.3,10,.6,shroud,26)
            loft([oval(0,0,d,r,r,24) for d,r in ((0,5.6),(4,5.6),(5,7),(9,7),(10,6))],steel); turned(0,0,[(5,10.1),(4,10.7),(3,10.2)],iron,20)
        elif what == 'stud':
            loft([oval(0,0,d,r,r,24) for d,r in ((-2,7),(5,6.8),(6,8),(11,8),(12,7))],taupe); turned(0,0,[(6,12.1),(5,12.6),(3.6,12)],iron,20)
        elif what == 'hat':
            hat(6.6,iron)
        else:
            star = lambda r: [(r*(1-.07*(i%2))*cos(i*tau/40),r*(1-.07*(i%2))*sin(i*tau/40)) for i in range(40)]
            with local(0,-9,-5), local(0,0,0,tau/4,'Y'):
                loft([lay(star(r),z) for z,r in ((-5,9),(-4,10.4),(4,10.4),(5,9))],soft,False)
# Shield at its outer side, and the box on the console that carries it.
solid([[(x,y,z) for y,z in ((8,-630),(8,-556),(14,-548),(140,-508),(186,-487),(192,-492),(192,-560),(150,-630))] for x in (-429.4,-427)],pressed)
rub([(-427.4,14,-548),(-427.4,140,-508),(-427.4,186,-487)],.2,60,(bare,rubbed,steel),(.6,0,1),9,.8)
solid([lay(pill(-404+q*.4,108,46-q,104-q,5,3),z) for z,q in ((-668,0),(-606,0),(-590,8),(-576,14))],casting)
for y in (72,142):
    with aimed((-381,y,-634),(1,0,0)):
        cross(0,0,2.6,0,iron)

with part('Throttle',*HUB), local(0,0,0,.10,'X'), local(*(-p for p in HUB)): # Drawn as in the photograph; its middle place lies a little aft of that.
    pts = sculpt(lever_,(-416,142,-562),(-306,300,-346),2.7,grip)
    handled(lever_,pts,110,(rubbed,scuff,bare,taupe),1.7)
    solid([[(x,HUB[1]+r*cos(t),HUB[2]+r*sin(t)) for t in [j*tau/44 for j in range(44)]] for x,r in ((-401,25),(-399.6,27.6),(-355,27.6),(-352.6,25.6),(-352,22))],grip,True)
    with aimed((-352,HUB[1],HUB[2]),(1,0,0)):
        cross(0,0,3.6,0,steel)
    with TOP.on():
        # Square cap, raised plate with its screws.
        solid([lay(pill(-29.6,34,17-q,18-q,2.4,3),z) for z,q in ((-6,0),(2,0),(3,1.6))],buff)
        chips(pill(-29.6,34,16,17,2.2,3),3,9,(bare,rubbed),1.2)
        island = ccw(smooth_([(-17,20),(-8,23),(2,27),(12,31),(23,22),(25,7),(20,-6),(8,-10),(1,-18),(-4,-36),(-10,-46),(-25,-53),(-32,-47),(-24,-34),(-22,-10),(-21,8)],3))
        slab(island,mauve,1.2,1.4)
        with local(8.4,9.4,1.2): # The large hat in its pale ring.
            turned(0,0,[(16,-.4),(15.6,2.4),(14.6,3.2)],mauve,40); turned(0,0,[(14.6,3.2),(13.6,3.6),(12.2,2.6),(12,.6)],steel,40); disk(0,0,.7,12.2,.4,shroud,30)
            hat(9.4,None,iron,5,11)
        with local(-31.6,7,-.2):
            hat(8,None,steel,4,9)
        with local(-4,34.6,-.2):
            dot(6.2)
        with local(-28.4,-17.6,-.2):
            dot(6.2)
        with local(-12.6,-17,1.4,-.03): # Tall double rocker.
            solid([lay(pill(0,0,15-q,37-q,2,3),z) for z,q in ((-.6,0),(1.4,0),(2,1))],soft)
            for v,h,tall in ((12.6,10.4,7),(0,14,4.6),(-12.6,10.4,7)):
                solid([lay(pill(0,v,14-q,h-q,1.4,2),z) for z,q in ((1.6,0),(tall-1,0),(tall,1.6))],taupe)
                if v:
                    with local(0,v,0):
                        ribs(11.6,8.6,tall,5,pressed,.7)
            pinch(0,0,2.7,4.4)
        with local(15.4,-32,-.1,-.56): # Dark rocker in its slot, a green and a red dot on its ends.
            solid([lay(pill(0,0,16-q,35-q,3,3),z) for z,q in ((-1,0),(1,0),(1.6,1.2))],grip)
            patch(pill(0,0,13.8,32.8,2,3),shroud,1.72)
            solid([[(u,v,z+(.10*abs(v))) for u,v in pill(0,0,11-q,29.6-q,2,3)] for z,q in ((1,0),(3.4,0),(4.2,1.4))],mauve)
            for v,coat in ((11.2,green),(-11.2,vermil)):
                turned(0,v,[(2.6,5.2),(2.4,5.9),(1.9,5.7)],soft,14); disk(0,v,6,1.9,.7,coat,12)
        for u,v in ((-26.4,-45.6),(-16.6,-41),(-11.6,17.4),(10.6,28)):
            pinch(u,v,3.2,1.5)
        pinch(9.4,-13,3,1.5)
    # Two black knobs at the side of the shaft, a bone for the finger behind it.
    for a,r in (((-330,200,-448),8),((-338,183,-470),9)):
        p, n = land(lever_,Vector(a)+Vector((60,-50,30)),(-60,50,-30))
        with aimed(p-n*2,(n+Vector((.3,-.5,.3))).normalized(),(0,.4,1)):
            turned(0,0,[(r*1.24,-1),(r*1.2,2),(r*1.02,2.6)],caps,24)
            if r == 8:
                hat(6.4,soft,None,4,10)
            else:
                solid([[(u,v,z) for u,v in [(r*k*cos(t),r*k*sin(t)*.98) for t in [j*tau/28 for j in range(28)]]] for z,k in ((0,.96),(6,.96),(7,.88))],soft)
                prism([(-6.4,6.6),(6.4,6.6),(4.6,11),(-4.6,11)],-2.6,2.6,soft,.8)
    with aimed(TOP.middle-TOP.look*41+TOP.up*6,-TOP.look): # Far side, for a head that leans over.
        hat(7,iron)


# --- What nobody can see, and the file --------------------------------------------------------------------------------------------------------------------------
def drop_unseen(reach_=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of knobs,
    what lies behind the panels. Parts that move hide nothing but themselves: the two grips lose what they hide in
    every place they can take, the small parts stay whole."""
    places = lambda k: [Vector((0,0,0))]+[Vector((x*k,y*k,z*k)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole, own, group = set(), {}, {}
    opaque = lambda i: surfaces[i][0] != ink
    for title,pivot,first,end in moving:
        if title in ('Stick','Throttle'):
            tree = BVHTree.FromPolygons(vertices,[faces[i] for i in range(first,end) if opaque(i)])
            swings = (-.12,0,.12) if title == 'Stick' else (-.42,-.2,0,.2,.36)
            hub = pivot.translation
            group[title] = tree, [hub+Matrix.Rotation(-a,3,'X') @ (e-hub) for a in swings for e in places(1.1)]
            own.update({i:title for i in range(first,end)})
        else:
            whole.update(range(first,end))
    fixed = BVHTree.FromPolygons(vertices,[f for i,f in enumerate(faces) if i not in whole and i not in own and opaque(i)])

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

    near = places(1)
    kept = [i for i,ids in enumerate(faces) if i in whole or (shown(ids,*group[own[i]]) if i in own else shown(ids,fixed,near))]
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
build('Rafale side consoles', str(Path(__file__).with_suffix('.glb')), 'Rafale', lit=True)

"""YF-23 sides: dark consoles that bend up to the instrument panel, their dark walls with the recess under the
windscreen, the throttle quadrant with its two grips, and the centre stick on its sloping block.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places come from two photographs of the
first prototype.
"""
from bisect import bisect_left
from contextlib import contextmanager
from math import cos, sin, tan, tau, hypot, radians, atan2, sqrt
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

for coat,rgb in [(shell,'65727d'),(plate,'33383f'),(rail,'3f474f'),(rim,'6c747a'),(ivory,'a9b4bb'),(rubber,'1b1d20'),(red,'b03a24'),(nickel,'b3b9bc'),(safety,'d2a02a'),(ink,'e6e9e4'),(grip,'2c2f33')]:
    recolor(coat,rgb)
steel = paint('Brushed steel', '8c9296', .5, .4)
bright = paint('Machined edges', 'b2b7b9', .5, .36)
silver = paint('Nickel', 'b9bdbe', .55, .38) # The ribbed cone of the stick.
shroud = paint('Shroud', '101215', .02, .95, .02)
engraving = paint('Engraving', 'd8dcd8', .0, .6)
wall_ = paint('Inner wall', '3b434b', .1, .6)
upper_ = paint('Side panels', '39424b', .1, .62) # Recess under the windscreen.
faded = paint('Side panels', '59636c', .1, .66) # Its riveted shelf, dusty.
pale = paint('Unit frame', '828d98', .1, .6)
black = paint('Powder coat', '1f2123', .08, .55)
warm = paint('Console', '3b3e45', .09, .8) # The plate of the electric switches looks a little lighter,
cool = paint('Console', '2f3a46', .09, .8) # and the plain ones bluer.
caps = paint('Legend caps', '1b1d1f', .0, .5)
soft = paint('Bakelite', '26292c', .04, .5)
iron = paint('Parkerized', '4a4f54', .24, .42)
casting = paint('Phosphate', '4d555c', .3, .55)
boots_ = paint('Instrument rubber', '262b31', .0, .8) # Ribbed covers of the quadrant.
seal = paint('Instrument rubber', 'b0a89b', .0, .8) # Pale strip along the walls.
throat = paint('Switch boots', '5a2a20', .0, .7)
yellow = paint('Yellow tags', 'd2a02a', .0, .5)
orange = paint('Orange band', 'c99a72', .0, .6)
white = paint('White keys', 'b6b9b4', .0, .5)
loom = paint('Braided sleeve', '2b2f33', .0, .9)
twine = paint('Trim', '8d8f86', .0, .9)
primer = paint('Primer', '8d9689', .06, .7)
crimson = paint('Vermilion', 'a92a2c', .02, .5) # The handle that drops the stores.
scuff = paint('Scuffs', '4c555e', .1, .7) # Dark paint polished by boots and sleeves,
rubbed = paint('Scuffs', '7d8790', .16, .6) # and where the metal starts to show.
dust = paint('Scuffs', '6b7178', .05, .8)


def bulb(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.05,.25,.3)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


INNER, WIDE = 335, 652 # Edges of the consoles: toward the legs, and at the foot of the wall.
DECK, FLOOR = -850, -1100
BACK, FOLD = -600, 410 # Rear end, and the line where the front plates bend up.
SKEW = radians(6.2) # The panels of the right console do not lie square to the cockpit.
dice = Random(23)


# --- Where things are ------------------------------------------------------------------------------------------------
def foot(x):
    """Lower edge of the instrument panel, which the front plates meet: forward and up."""
    k = (abs(x)-INNER)/275
    return 557-92*k, -812+37*k


def rise(x, y):
    """Height of the tops of the consoles."""
    f, h = foot(x)
    t = y-FOLD
    t = 0 if t < -14 else (t+14)**2/56 if t < 14 else t
    return DECK+(h-DECK)/(f-FOLD)*t


def brim(y):
    """Top edge of the walls aft of the canopy bow."""
    return -636+(339-y)*.038


def wide(y, z):
    """Where these walls stand: they lean out toward the consoles."""
    return 566+(WIDE-566)*(brim(y)-z)/(brim(y)-DECK)


def strip(y):
    """The pale strip ahead of the bow: sideways and up."""
    return 480+(613-y)*.3026, -592-(613-y)*.1771


GLASS = [(340,586,-402),(392,574,-428),(440,557,-460),(486,544,-446),(528,531,-444),(579,514,-436),(620,500,-434),(785,446,-434)]


def ledge(y):
    """Lower edge of the windscreen: sideways and up."""
    for (a,p,q),(b,r,s) in zip(GLASS,GLASS[1:]):
        if y <= b:
            k = max(0,(y-a)/(b-a))
            return p+(r-p)*k, q+(s-q)*k


def row(x, y):
    """The skewed edges of the right console: a line that passes the inner edge at `y`."""
    return y+(abs(x)-INNER)*tan(SKEW)


# --- Frames ------------------------------------------------------------------------------------------------------------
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


def lean(x, y):
    """Normal of the tops of the consoles."""
    return Vector((rise(x-1,y)-rise(x+1,y),rise(x,y-1)-rise(x,y+1),2)).normalized()


@contextmanager
def fore(x, y, turn=0):
    """Frame on the console, also on its bent front; as in tray_craft.py its top is at z = 3."""
    n = lean(x,y)
    with aimed(Vector((x,y,rise(x,y)))-n*3,n,(0,1,0)), local(0,0,0,turn):
        yield


@contextmanager
def deck(x=0, y=0, turn=0):
    with local(x,y,DECK-3,turn):
        yield


@contextmanager
def side(s, y, z, turn=0):
    """On the wall aft of the bow, the second axis up along it."""
    down = Vector((s*(WIDE-566),0,DECK-brim(y)))
    with aimed((s*wide(y,z),y,z),(down.z,0,-s*down.x) if s > 0 else (-down.z,0,-s*down.x)), local(0,0,0,turn):
        yield


@contextmanager
def low(s, y, down=40, turn=0):
    """On the wall below the pale strip, `down` millimetres under it."""
    x, z = strip(y)
    with aimed((s*(x+.43*down),y,z-down),(-s,-.2264,-.43)), local(0,0,0,turn):
        yield


@contextmanager
def inboard(s, x=INNER):
    """Upright side of a console, seen from the seat; its second axis is the height."""
    with local(s*x,0,0,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


# --- Shapes --------------------------------------------------------------------------------------------------------------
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
    for row_ in rows:
        vertices.extend(frame_() @ Vector(p) for p in row_)
    for k in range(len(rows)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            face((p+i,p+j,p+n+j,p+n+i),coat,smooth)


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep_, coat, lining=None, low_=6, n=4):
    """Frame around an opening, its edges broken."""
    lay = lambda o, d: [(*p,d) for p in o]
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
    coats, n = coats or (scuff,scuff,scuff,scuff,dust,rubbed), round(n*.62)
    own = [(dice.uniform(x0,x1),dice.uniform(y0,y1),dice.uniform(5,26),dice.uniform(3,13),1) for _ in range(max(3,n//22))]
    pool = [s_ for s_ in [*own,*spots] for _ in range(max(1,round(s_[4])))]
    for _ in range(n):
        x_, y_, a, b, _ = dice.choice(pool)
        x, y = dice.gauss(x_,a), dice.gauss(y_,b)
        if not (x0 < x < x1 and y0 < y < y1) or allowed and not allowed(x,y):
            continue
        k = dice.random()**4
        flake((x,y,z+dice.random()*.12),(0,0,1),(1,dice.gauss(0,.25),0),(.5+4*k)*big,(.3+1.3*k)*big,dice.choice(coats))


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


def onto(field, p, seat=.14):
    """Nearest place on the surface of a body made by sculpt(), a little above it."""
    p = np.array(p,float)[None]
    for _ in range(4):
        p = p-slope_of(field,p)*np.clip(field(p)-seat,-2,2)[:,None]
    return Vector(p[0])


# --- Fasteners, plates and words --------------------------------------------------------------------------------------
def quarter(x, y, r=4.2, z=3):
    """Quarter-turn fastener in its cup, the slot worn bright."""
    turned(x,y,[(r*1.42,z+.16),(r*1.2,z+.9),(r*1.02,z+.5)],iron,14)
    loft([oval(x,y,z+d,q,q,14) for d,q in ((0,r),(1.3,r*.96),(1.9,r*.7))],casting)
    with local(x,y,z+2.24,(x*.7+y*1.3)):
        stroke(-r*.62,0,r*.62,0,0,1,shroud)


def cross(x, y, r=2, z=3, coat=None):
    """Small cross-head screw."""
    loft([oval(x,y,z+d,q,q,8) for d,q in ((0,r),(.6,r),(1,r*.7))],steel if coat is None else coat)
    with local(x,y,z+1.34,x*.9+y):
        stroke(-r*.55,0,r*.55,0,0,r*.28,shroud); stroke(0,-r*.55,0,r*.55,.02,r*.28,shroud)


def bolt(x, y, z=0, r=4.4, coat=None):
    """Hexagon bolt on its washer."""
    loft([oval(x,y,z+d,q,q,12) for d,q in ((0,r*1.42),(.9,r*1.42),(1.1,r*1.3))],iron)
    with local(x,y,0,(x*.7+y*.3)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((1,r),(3.4,r),(4.2,r*.86))],steel if coat is None else coat,False)


def field_(points, z=3, holds=(), coat=None, wear=26, thick=5, kind=quarter, scratch=1):
    """Enamelled plate on a dark seam, its corners rubbed bare."""
    points = ccw(points)
    slab(points,plate if coat is None else coat,z,thick)
    chips(points,z,wear)
    for x,y in holds:
        kind(x,y,z=z)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    scratches(min(xs),max(xs),min(ys)+8,max(ys)-8,round((max(xs)-min(xs))*(max(ys)-min(ys))/900*scratch),z)


def tile(x0, x1, y0, y1, holds=None, coat=None, wear=26, inset=(8,8), skewed=False, scratch=1, kind=quarter):
    """Plate of the level console, a fastener in each corner or at the given places. On the right console its
    front and rear edges run on a slant."""
    at = row if skewed else (lambda x, y: y)
    g = 1.4 # Half of the seam.
    a, b = min(x0,x1)+g, max(x0,x1)-g
    if holds is None:
        holds = [(x,at(x,y)) for x in (a+inset[0],b-inset[0]) for y in (y0+g+inset[1],y1-g-inset[1])]
    with deck():
        field_([(a,at(a,y0+g)),(b,at(b,y0+g)),(b,at(b,y1-g)),(a,at(a,y1-g))],3,holds,coat,wear,kind=kind,scratch=scratch)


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
        if mat == caps: # Dark print on a pale plate looks thinner than it is.
            say(size*.07,size*.03,title,size,z+1.15,mat)


def note(x, y, word, size=2.4, turn=0, z=3.4, mat=ink):
    """Print on the bent front plates: every word lies on its own piece of the surface."""
    with fore(x,y,turn):
        say(0,0,word,size,z,mat)


def window(name, x, y, w, h, z=3, edge=2.4, low_=1.4):
    """Live face behind a raised black border."""
    outer, inner_ = pill(x,y,w+edge*2,h+edge*2,2.4,3), pill(x,y,w+.3,h+.3,.6,3)
    lay = lambda pts, d: [(*p,d) for p in pts]
    rows_([lay(outer,z),lay(outer,z+low_+.5),lay(pill(x,y,w+edge*2-1.2,h+edge*2-1.2,2,3),z+low_+1.2),lay(pill(x,y,w+1.4,h+1.4,1,3),z+low_+1),lay(inner_,z+.5)],black)
    chips(pill(x,y,w+edge*2-1,h+edge*2-1,2,3),z+low_+1.2,10)
    screen(name,x,y,z+.7,w,h,shroud)


# --- Controls -----------------------------------------------------------------------------------------------------------
def tog(x, y, lean_=1, side_=0, long=26, live=None, k=1, z=3):
    """Silver bat switch in its nut; a live one is drawn upright, and the game leans it."""
    k *= 1.14
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q*k,q*k,6)] for d,q in ((0,7),(1.8,7),(2.4,6.3))],steel,False)
    turned(x,y,[(5.6*k,z+2.2),(5.6*k,z+4.2),(4.8*k,z+4.8),(3.6*k,z+3.8),(3.3*k,z+2.5)],nickel,16)
    disk(x,y,z+3,3.7*k,.6,throat,12)
    def lever_():
        loft([oval(0,0,h*long/26,q*k,q*k,12) for h,q in ((0,1.9),(9,2.2),(11,3),(19,3.9),(24.6,4.2),(26.4,3.6),(27.4,2.2))],nickel)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean_*.3,'X'), local(0,0,0,side_*.3,'Y'):
            lever_()


def crown(x, y, angle=0, r=15, tall=22, live=None, z=3, n=12, step=.72):
    """Pale knob with a fluted skirt and a smooth cap, a line from its middle."""
    turned(x,y,[(r+3,z+.12),(r+2.8,z+1),(r+.8,z+1.3)],shroud,28)
    def body():
        star = [(r*(1-.10*(max(0,cos(n*a))**2)),a) for a in [i*tau/(n*6) for i in range(n*6)]]
        loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star[::-1]] for d,k in ((.4,1),(tall*.46,.97),(tall*.53,.88))],pale)
        loft([oval(0,0,d,r*q,r*q,28) for d,q in ((tall*.5,step+.03),(tall*.95,step),(tall,step-.09))],ivory)
        stroke(0,r*.02,0,r*(step-.1),tall+.16,1.5,caps)
        stroke(0,r*(step+.02),0,r*.86,tall*.53+.2,1.5,caps)
    if live:
        with part('Switch '+live,x,y,z):
            body()
    else:
        with local(x,y,z,-radians(angle)):
            body()


def lobe(x, y, angle=0, r=11, live=None, z=3, coat=None, tall=16):
    """Dimmer with five lobes and a bar across it."""
    coat = ivory if coat is None else coat
    turned(x,y,[(r+3,z+.12),(r+2.6,z+1.4),(r+1,z+1.6)],shroud,26)
    def body():
        star = [(r*(1+.12*cos(5*a)),a) for a in [i*tau/50 for i in range(50)]][::-1]
        loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star] for d,k in ((.6,1),(tall-3,.95),(tall-1.6,.86))],coat)
        loft([[(u,v,d) for u,v in pill(0,0,r*.46*k,r*1.86*k,2,2)] for d,k in ((tall-3,1),(tall+1.4,1),(tall+2.4,.9))],coat,False)
        stroke(0,r*.1,0,r*.84,tall+2.6,1.4,caps if coat == ivory else ink)
    if live:
        with part('Switch '+live,x,y,z):
            body()
    else:
        with local(x,y,z,-radians(angle)):
            body()


def beak(x, y, angle=0, r=12, tall=19, z=3, coat=None):
    """Black knob with a high bar that points."""
    coat = soft if coat is None else coat
    turned(x,y,[(r+2.2,z+.12),(r+2,z+.9),(r+.6,z+1.1)],shroud,26)
    with local(x,y,z,-radians(angle)):
        loft([oval(0,0,d,q,q,28) for d,q in ((.4,r),(tall*.3,r*.98),(tall*.38,r*.86))],coat)
        w = r*.40
        pts = [(-w,-r*.95),(w,-r*.95),(w*1.1,r*.5),(w*.3,r*1.12),(-w*.3,r*1.12),(-w*1.1,r*.5)]
        loft([[(u*k,v*e,d) for u,v in pts] for d,k,e in ((tall*.3,1.15,1),(tall*.9,.96,.97),(tall,.7,.92))],coat,False)
        stroke(0,r*.1,0,r*.96,tall+.2,1.4,ink)


def marks(x, y, r, pairs, size=2.2, z=3.3, far=5.6):
    """Ticks and words round a knob: (degrees clockwise from the top, word)."""
    for degrees,word in pairs:
        a = radians(degrees)
        stroke(x+sin(a)*(r+3.6),y+cos(a)*(r+3.6),x+sin(a)*(r+6),y+cos(a)*(r+6),z,.7,engraving)
        if word:
            say(x+sin(a)*(r+far+2+len(word)*size*.44),y+cos(a)*(r+far+2+size*.5),word,size,z)


def push(x, y, coat=None, r=3, z=3, tall=4, collar=None):
    """Round button in its collar."""
    turned(x,y,[(r+1.8,z+.1),(r+1.8,z+1.5),(r+.4,z+1.6),(r+.3,z+.4)],steel if collar is None else collar,12)
    loft([oval(x,y,z+h,q,q,12) for h,q in ((.2,r),(tall-.5,r),(tall,r*.7))],white if coat is None else coat)


def jewel(x, y, coat, r=4, z=3, tall=6):
    """Coloured cap in a black collar."""
    turned(x,y,[(r+2.6,z+.1),(r+2.4,z+tall-1.6),(r+1.6,z+tall-.6),(r+.4,z+tall-.6),(r,z+tall-2)],soft,20)
    loft([oval(x,y,z+d,r*k,r*k,16) for d,k in ((tall-2.4,1),(tall,.96),(tall+1.4,.7),(tall+1.9,.3))],coat)


def guard(x, y, w=16, long=32, z=3, turn=0, coat=None, lift=.12):
    """Red cover folded over a switch, hinged at its rear edge."""
    coat = red if coat is None else coat
    with local(x,y,z,turn):
        slab(pill(0,0,w+5,long+7,2,2),black,1.2,2)
        rod((-w/2-2,-long/2+1,3.4),(w/2+2,-long/2+1,3.4),1.9,steel,10)
        with local(0,-long/2+1,3.4), local(0,0,0,lift,'X'):
            k = long/32
            prism([(-1.6*k,-1),(0,5),(5*k,8.6),(20*k,10),(28*k,9),(33*k,3),(31*k,-.6)],-w/2,w/2,coat,1)
            chips([(-w/2+1,20*k),(w/2-1,20*k),(w/2-1,7*k),(-w/2+1,7*k)],10.2,8,(orange,rubbed),1)


def hole(x, y, r=2.4, z=3):
    """Punched hole, its far edge catching light."""
    plank([(x+r*cos(i*tau/8),y+r*sin(i*tau/8),z+.28) for i in range(8)],shroud)


# --- Structure ------------------------------------------------------------------------------------------------------------
def skin(s, xs, y0, y1, coat, lift=0, skirt=5, wear=40, n=7):
    """Sheet that follows the top of a console between two edges, given as functions of the place across."""
    xs = [xs[0]+(xs[1]-xs[0])*i/n for i in range(n+1)]
    bends = [396,403,410,417,424]
    grid = []
    for x in xs:
        a, b = y0(x), y1(x)
        if max(y0(p) for p in xs) < bends[0] and min(y1(p) for p in xs) > bends[-1]:
            ys = [a,(a+bends[0])/2,*bends,*(bends[-1]+(b-bends[-1])*i/4 for i in range(1,5))]
        else:
            ys = [a+(b-a)*i/6 for i in range(7)]
        grid.append([Vector((s*x,y,rise(x,y)+lift)) for y in ys])
    first, m = len(vertices), len(grid[0])
    for line in grid:
        vertices.extend(line)
    for i in range(n):
        for j in range(m-1):
            ids = (first+i*m+j,first+(i+1)*m+j,first+(i+1)*m+j+1,first+i*m+j+1)
            face(ids if s > 0 else ids[::-1],coat,True)
    if skirt:
        edge = [line[0] for line in grid]+grid[-1][1:]+[line[-1] for line in grid[-2::-1]]+grid[0][-2:0:-1]
        middle = sum(edge,Vector())/len(edge)
        for a,b in zip(edge,edge[1:]+edge[:1]):
            out = (b-a).cross(Vector((0,0,1)))
            quad([a,b,b-Vector((0,0,skirt)),a-Vector((0,0,skirt))],coat,out if out.dot(a-middle) > 0 else -out)
        for _ in range(wear): # The corners are rubbed bare in places.
            i = dice.randrange(len(edge))
            a, b = edge[i-1], edge[i]
            p = a.lerp(b,dice.random()).lerp(middle,.004)
            flake(p+Vector((0,0,.12)),lean(p.x,p.y),b-a,dice.uniform(.8,6),dice.uniform(.2,.6),dice.choice((steel,rubbed,rubbed,scuff)))


def straight(y):
    return lambda x: y


ahead = lambda x: foot(x)[0]+9 # The front plates end under the instrument panel.
FRONT_R = lambda x: row(x,318)+1.4 # Seam between the electric switches and the black panel.
BAND = lambda x: row(x,341) # The pale strip across the outer plates.
FRONT_L = lambda x: 446-(x-338)*.115 # Rear seam of the left front plate.

for s in (-1,1):
    X = lambda x: s*x
    # Dark bed under every seam, up to the instrument panel and through the wall.
    skin(s,(INNER+1,WIDE+6),straight(396),lambda x: foot(x)[0]+16,shroud,-3.4,0)
    quad([(X(INNER+1),398,DECK-3.4),(X(WIDE+6),398,DECK-3.4),(X(WIDE+6),BACK-6,DECK-3.4),(X(INNER+1),BACK-6,DECK-3.4)],shroud,(0,0,1))
    # Side toward the seat, down to the floor.
    ys = [560,520,480,440,410,380,240,60,-120,-300,-460,BACK-6]
    for a,b in zip(ys,ys[1:]):
        p, q = rise(INNER,a)-4, rise(INNER,b)-4
        quad([(X(INNER),a,p),(X(INNER),b,q),(X(INNER),b,FLOOR-4),(X(INNER),a,FLOOR-4)],shell,(-s,0,0))
    # Slim steel rail along the edge.
    path = [Vector((X(INNER+.8),y,rise(INNER,y)+.6)) for y in (561,520,480,450,430,410,396,300,60,-200,BACK)]
    for a,b in zip(path,path[1:]):
        quad([a+Vector((-1.6*s,0,.6)),b+Vector((-1.6*s,0,.6)),b+Vector((1.9*s,0,.6)),a+Vector((1.9*s,0,.6))],steel,(0,0,1))
        quad([a+Vector((-1.6*s,0,.6)),b+Vector((-1.6*s,0,.6)),b+Vector((-1.6*s,0,-9)),a+Vector((-1.6*s,0,-9))],rail,(-s,0,0))
        quad([a+Vector((1.9*s,0,.6)),b+Vector((1.9*s,0,.6)),b+Vector((1.9*s,0,-4)),a+Vector((1.9*s,0,-4))],rail,(s,0,0))
        for _ in range(round((a-b).length/9)):
            p = a.lerp(b,dice.random())+Vector((dice.uniform(-1.2,1.6)*s,0,.7))
            flake(p,(0,0,1),b-a,dice.uniform(2,9),dice.uniform(.2,.7),dice.choice((bright,rail,scuff,rail)))

    f = lambda y: -s*y
    with inboard(s): # Lines, folds and heads of that side.
        for y in (390,205,-20,-260):
            stroke(f(y),DECK-12,f(y),FLOOR+3,.3,1.1,shroud)
            for i in range(8):
                for a in (-9,9):
                    rivet(f(y)+a,-872-i*29,0,2.3,shell if i%3 else dust)
        for i in range(29):
            y = 548-i*38
            rivet(f(y),FLOOR+22,0,2.3)
            if y < 296:
                rivet(f(y),DECK-28,0,2.3)
        for y0,y1 in ((370,226),(185,2),(-40,-240)): # Long swages that stiffen the sheet.
            for z in (-952,-1010):
                rows = [[(f(y),z+r*v,h) for v,h in ((-6,0),(-3.4,2.6),(3.4,2.6),(6,0))] for y,r in ((y0,.2),(y0-9,1),(y1+9,1),(y1,.2))]
                first = len(vertices)
                vertices.extend(frame_() @ Vector(p) for r_ in rows for p in r_)
                for i in range(3):
                    for j in range(3):
                        a = first+i*4+j
                        ids = (a,a+4,a+5,a+1)
                        face(ids if s > 0 else ids[::-1],shell,True)
        tube(arc([(f(556),-902,7),(f(440),-906,8),(f(300),-901,7),(f(120),-905,8),(f(-60),-902,7)],4),4,loom if s < 0 else rail,8)
        tube(arc([(f(556),-914,6),(f(430),-917,7),(f(290),-913,6),(f(110),-916,7),(f(-60),-913,6)],4),2.6,rubber,7)
        for y in (520,410,302,190,70,-30):
            block(f(y)-6,f(y)+6,-926,-890,0,14,steel,2); cross(f(y),-921,2,14)
        u0, u1 = sorted((f(552),f(-300)))
        worn(u0,u1,FLOOR+6,DECK-14,330,[(f(y),z,a,b,w) for y,z,a,b,w in ((470,-1040,50,26,8),(380,-1066,60,18,6),(520,-900,20,26,3),(240,-890,60,8,4),(120,-884,70,7,4))],(scuff,dust,dust,rubbed,scuff,primer),big=1.2)
        scratches(*sorted((f(545),f(150))),-1080,-880,46,.1,(dust,rubbed,scuff),4.8)

    # Ledge beside the seat.
    a, b = X(304), X(INNER-2)
    quad([(a,297,DECK+3),(b,297,DECK+3),(b,BACK,DECK+3),(a,BACK,DECK+3)],pale if s < 0 else shell,(0,0,1))
    quad([(a,297,DECK+3),(a,BACK,DECK+3),(a,BACK,DECK-16),(a,297,DECK-16)],pale if s < 0 else shell,(-s,0,0))
    quad([(a,297,DECK+3),(b,297,DECK+3),(b,297,DECK-16),(a,297,DECK-16)],pale if s < 0 else shell,(0,1,0))
    with local(0,0,DECK+3):
        for y in (286,214,30,-58,-190,-330,-470):
            cross(X(319),y,3.2,0)
        worn(min(a,b)+1,max(a,b)-1,-400,292,120,[(X(306),200,3,60,5),(X(318),60,8,60,3)],(dust,rubbed,scuff,steel),.12)
        lined([(a+1.4*s,296),(b-1*s,296),(b-1*s,BACK+2),(a+1.4*s,BACK+2)],.16,.5,False,rubbed)

# Plates of the front that follow the bend.
skin(1,(INNER+3.4,513.6),FRONT_R,ahead,warm)
skin(1,(516.6,WIDE+4),lambda x: BAND(x)+5.4,ahead,cool)
skin(1,(516.6,WIDE+4),lambda x: BAND(x)-5,lambda x: BAND(x)+3.4,faded,.6,4,26)
skin(-1,(INNER+3.4,504),FRONT_L,ahead,plate)
skin(-1,(INNER+3.4,504),straight(403),lambda x: FRONT_L(x)-2.6,cool)
skin(-1,(507,WIDE+4),straight(399),ahead,plate)

# --- Walls aft of the bow ---------------------------------------------------------------------------------------------------
JOINTS = (212,8,-196,-404)
for s in (-1,1):
    ys = [343,*JOINTS,BACK-6]
    for a,b in zip(ys,ys[1:]):
        at = lambda y, z: (s*wide(y,z),y,z)
        if a == 343:
            a = 354 # It runs on behind the wall ahead of the bow.
        for g,h in ((None,-716),(-716,-790),(-790,DECK-6)):
            tops = [brim(y)+6 if g is None else g for y in (a,b)]
            quad([at(a,tops[0]),at(b,tops[1]),at(b,h),at(a,h)],wall_,(-s,0,0))
    f = lambda y: -s*y # First axis of the frames on the wall.
    place = lambda y, z, off=0: Vector((s*(wide(y,z)-off*.93),y,z-off*.37))
    for y in JOINTS: # Overlaps of the sheets, with their double rows of heads.
        for i in range(7):
            for a in (-10,10):
                with side(s,y+a,-664-i*28):
                    rivet(0,0,0,2.6,wall_ if (i+a)%4 else scuff)
        a, b = place(y,-650,.4), place(y,-846,.4)
        quad([a+Vector((0,-.6,0)),a+Vector((0,.6,0)),b+Vector((0,.6,0)),b+Vector((0,-.6,0))],shroud,(-s,0,0))
    for i in range(30):
        with side(s,318-i*31,-838):
            rivet(0,0,0,2.4,wall_)
    # Rail with bolts under the sill, and an angle at the foot of the wall.
    for a,b in zip(ys,ys[1:]):
        a, b = a-(0 if a == 343 else 2), b+(0 if b < BACK else 2)
        up = [brim(y)-20 for y in (a,b)]
        rows = [[place(y,z+d,o) for d,o in ((13,0),(12,7),(-12,7),(-13,0))] for y,z in zip((a,b),up)]
        solid(rows,casting if s > 0 else wall_)
        foot_ = [[(s*x,y,z) for x,z in ((655,DECK+20),(642.5,DECK+20),(639,DECK+1.4),(626,DECK+1.4),(626,DECK-1),(655,DECK-1))] for y in (a,b)]
        solid(foot_,rail)
    for i in range(16):
        y = 316-i*59
        z = brim(y)-20
        with side(s,y,z):
            with local(0,0,7):
                bolt(0,(4 if i%2 else -4),0,4)
        with deck(s*632,y-12):
            cross(0,0,2.4,4.6)
    # Looms and pipes along it, in clamps.
    line = lambda z, off: [place(y,z+(3 if i%2 else 0),off) for i,y in enumerate((336,240,130,20,-90,-210,-330,-450,BACK))]
    bundle(line(-706,13),7,2.5,[loom,rubber,loom,rubber],13,3)
    tube(arc(line(-728,8),3),3.6,rail,8)
    tube(arc(line(-741,8),3),2.6,steel if s > 0 else casting,8)
    for y in (300,186,66,-52,-150,-268,-380,-520):
        with side(s,y,-722):
            block(-6,6,-29,29,0,19,casting,2); cross(0,-24,2.4,19); cross(0,24,2.4,19)
    # Paint polished where sleeves, helmets and ladders have rubbed.
    for a,b in zip(ys,ys[1:]):
        for _ in range(110):
            y, z = dice.uniform(b+4,a-4), dice.choice((dice.gauss(-835,10),dice.gauss(-770,16),dice.gauss(-680,14),dice.uniform(-840,-650)))
            if -846 < z < brim(y)-36:
                k = dice.random()**3
                flake(place(y,z,.24),(-s*.93,0,-.37),(0,1,dice.gauss(0,.4)),.5+5*k,.3+1.4*k,dice.choice((scuff,scuff,dust,rubbed)))

with side(-1,122,-792): # Small lamp on its clip, with a coiled lead.
    block(-26,26,-17,17,0,5,black,3); cross(-21,0,2.2,5); cross(21,0,2.2,5)
    rod((-15,2,15),(15,2,15),9.4,caps,20); rod((15,2,15),(22,2,15),11,casting,20); rod((22,2,15),(22.6,2,15),8.6,white,18)
    block(-9,9,-10,12,5,9,steel,1.5)
tube([(-(wide(100-i*1.1,-800)-16+4.4*cos(i*tau/7)),100-i*.62,-803+5*sin(i*tau/110)+4.4*sin(i*tau/7)) for i in range(126)],1.4,rubber,5)
with side(-1,-108,-786): # Case for the flight cards, a strap across it.
    prism([(-22,0),(28,0),(28,13),(-22,20)],-56,56,wall_,1.4)
    block(-7,7,-25,25,18,21.6,twine,1); block(-9,9,-6,5,21,23.4,steel,1.4)
    tag(-32,8,'CHECK LISTS',2.4,16.2)
with side(-1,-300,-786):
    block(-44,44,-26,26,0,16,casting,4); lined(pill(0,0,80,44,3),16.3,.5)
    say(0,14,'CANOPY SEAL',2.8,16.4); push(-22,-4,black,5,16,5); push(22,-4,red,5,16,5); say(-22,-17,'VENT',2.4,16.4); say(22,-17,'DUMP',2.4,16.4)
with side(1,96,-790): # Hidden behind the pilot's elbow: test sockets with their caps.
    block(-40,40,-22,22,0,6,black,3); say(0,15,'GROUND TEST',2.6,6.3)
    for u in (-25,0,25):
        turned(u,-4,[(9.4,6),(9.4,8.4),(8,9.4),(8,13),(6.8,14),(.1,14)],casting,20); say(u,-18,'J%d' % (2+u/25),2.2,6.3)
with side(1,-112,-786):
    block(-50,50,-27,27,0,20,wall_,4); chips(pill(0,0,98,52,3),20,14)
    say(0,16,'CABIN PRESSURE SENSOR',2.4,20.3); lined([(-42,9),(42,9)],20.3,.5,False)
    turned(-22,-7,[(11,20),(11,25),(9,27),(6,27),(5,24)],rim,24); rod((12,-7,25),(44,-7,25),4,steel,12); tube(bent([(44,-7,25),(58,-7,25),(58,30,10),(70,44,8)],9,4),3,steel,8)
with side(1,-300,-786):
    block(-46,46,-26,26,0,10,black,3); say(0,17,'CIRCUIT BREAKERS',2.6,10.3)
    for i in range(12):
        push(-35+i%6*14,4-i//6*18,black,3,10,7); say(-35+i%6*14,-4-i//6*18,('5','5','10','2','5','15')[i%6],2,10.3)

# --- Walls ahead of the bow: below the pale strip, and the recess up to the windscreen ----------------------------------------
def shelf(y):
    """Inner and outer edge of the riveted shelf: sideways, sideways, up."""
    x, z = strip(y)
    return x-6, x+42, z+64


for s in (-1,1):
    ys = [343,378,410,440,470,500,540,579,620,700,785]
    for a,b in zip(ys,ys[1:]):
        (x0,z0),(x1,z1) = strip(a), strip(b)
        quad([(s*x0,a,z0),(s*x1,b,z1),(s*(x1+.43*(z1+857)),b,-857),(s*(x0+.43*(z0+857)),a,-857)],wall_,(-s,0,0))
        # Strip of rubber in its channel, the bolted angle, the shelf, and the wall that leans back in to the glass.
        solid([[(s*(x+u),y,z+v) for u,v in ((1,-5.4),(-4.6,-4.4),(-5.6,0),(-4.6,4.4),(1,5.4))] for (x,z),y in ((strip(a),a),(strip(b),b))],seal)
        (p0,q0,h0),(p1,q1,h1) = shelf(a), shelf(b)
        quad([(s*x0,a,z0+5),(s*x1,b,z1+5),(s*p1,b,h1),(s*p0,a,h0)],upper_,(-s,0,0))
        quad([(s*p0,a,h0),(s*p1,b,h1),(s*q1,b,h1-4),(s*q0,a,h0-4)],faded,(0,0,1))
        u, v = (y if y >= 470 else 394+(y-343)*76/127 for y in (a,b)) # Its rear end leans forward with the bow.
        (g0,t0),(g1,t1) = ledge(u), ledge(v)
        quad([(s*q0,a,h0-4),(s*q1,b,h1-4),(s*(g1+3),v,t1+4),(s*(g0+3),u,t0+4)],upper_,(-s,0,-.2))
        solid([[(s*(x+u),y,z+v) for u,v in ((0,-3),(-3.4,-2),(-4,2),(0,4.4),(5,4.4),(5,-3))] for (x,_,z),y in ((shelf(a),a),(shelf(b),b))],rail) # Its rounded edge.
    quad([(s*562.5,343.6,-645),(s*586,343.6,-645),(s*586,343.6,-572),(s*557,343.6,-572)],wall_,(0,-1,0)) # Closes the corner behind the bow.
    for i in range(17): # Two rows of heads along the angle, dirt round them.
        y = 366+i*17
        x, z = strip(y)
        n = (-s,-.3,.1)
        for v,r in ((17 if i%2 else 25,4.1),(46,2.6))[:2 if i%2 else 1]:
            with aimed((s*(x-6*v/64-.2),y,z+v),n):
                if v == 46:
                    rivet(0,0,0,r,steel)
                else:
                    bolt(0,0,0,r*.86,steel if i%5 else iron)
    for i in range(9): # Domed heads of the shelf.
        for k in (.34,.72):
            y = 392+i*24+k*14
            p, q, h = shelf(y)
            with local(s*(p+(q-p)*k),y,h-4*k+.1):
                loft([oval(0,0,d,r,r,10) for d,r in ((0,4.6),(1.6,4),(2.6,2.2))],faded if (i+int(k*9))%3 else casting)
    for _ in range(170): # Old dirt and bare edges.
        y = dice.uniform(360,610)
        x, z = strip(y)
        k = dice.random()**2
        if dice.random() < .5:
            v = dice.choice((7,60,dice.uniform(8,58)))
            flake((s*(x-6*v/64-.4),y,z+v),(-s,-.3,.1),(-.3*s,1,.18),1+7*k,.3+k,dice.choice((scuff,rubbed,dust,steel)))
        elif dice.random() < .6:
            p, q, h = shelf(y)
            u = dice.random()
            flake((s*(p+(q-p)*u),y,h-4*u+.3),(0,0,1),(0,1,0),1+6*k,.4+2*k,dice.choice((dust,scuff,rubbed)))
        else:
            v = dice.uniform(12,190)
            flake((s*(x+.43*v-.4),y,z-v),(-s,-.23,-.43),(0,1,dice.gauss(.17,.4)),1+4*k,.3+k,dice.choice((scuff,scuff,dust)))
    for _ in range(50): # The strip is rubbed dark along its crown.
        y = dice.uniform(348,600); x, z = strip(y)
        flake((s*(x-5.9),y,z+dice.uniform(-1,1)),(-s,-.3,0),(-.3*s,1,.18),dice.uniform(1,6),dice.uniform(.3,.9),dice.choice((twine,dust,twine)))
    # Duct of the windscreen's warm air under the glass, its end closed by a pressed lid.
    course = [Vector((s*x,y,z)) for x,y,z in ((548,502,-498),(537,540,-492),(524,584,-486),(508,634,-480),(470,752,-470))]
    rows = []
    for i,p in enumerate(course):
        d = (course[min(i+1,4)]-course[max(i-1,0)]).normalized()
        u = Vector((0,0,1))
        w = d.cross(u).normalized()
        rows.append([p+w*a*k+u*b*k+d*e for a,b in pill(0,0,40,60,18,4) for k,e in ((1,0),)])
    d = (course[1]-course[0]).normalized()
    lid = [[course[0]+(q-course[0])*k-d*e for q in rows[0]] for k,e in ((.62,6),(.9,5.4),(1,2),(1,0))]
    solid(lid+rows[1:],casting,True)
    solid([[course[0]+(q-course[0])*1.07+d*e for q in rows[0]] for e in (7,13)],iron)
    for k,e in ((.18,52),(.36,96)): # Slots of the outlet.
        p = course[0].lerp(course[2],k)+Vector((s*-20.4,0,8))
        with aimed(p,(-s,-.33,0)):
            box(0,0,.5,22,6,1,shroud,2)
    # Gusset beside the bow, a clip with two studs, hooks for the cover and a stay.
    solid([[(s*(x+t),y,z) for x,y,z in ((533,428,-556),(549,372,-566),(572,384,-470),(552.5,432,-482))] for t in (-1.4,1.4)],faded)
    solid([[(s*(x+t),y,z) for x,y,z in ((533,428,-556),(552.5,432,-482),(547,437,-482),(530,434,-556))] for t in (-4,4)],casting)
    skin_ = (Vector((549,372,-566))-Vector((533,428,-556))).cross(Vector((572,384,-470))-Vector((533,428,-556))).normalized()
    for x,y,z in ((548.5,381,-552),(566.5,390,-478),(553,384,-534),(560,387,-508)): # Heads along its edge at the bow.
        with aimed((s*(x-1.4),y,z),(s*skin_.x if skin_.x < 0 else -s*skin_.x,skin_.y if skin_.x < 0 else -skin_.y,skin_.z if skin_.x < 0 else -skin_.z)):
            rivet(0,0,0,3.4,casting,1.6,10)
    with aimed((s*550,452,-486),(-s,-.32,0)):
        block(-19,19,-11,11,-8,7,casting,3); bolt(-10,1,7,4); bolt(9,-2,7,4); cross(0,7,1.8,7)
    for y,h in ((470,15),(556,13)):
        x, z = strip(y)
        n = Vector((-s,-.3,0)).normalized()
        p = Vector((s*(x-5),y,z+32))
        with aimed(p,n):
            block(-9,9,-14,14,0,5,rail,2); cross(0,9,2.4,5)
            tube(bent([(0,-6,4),(0,-6,h),(0,6,h+4),(0,11,h)],5,3),2.6,iron,8)
    tube(arc([(s*521,560,-520),(s*529,520,-514),(s*540,480,-520),(s*548,446,-512)],4),2.7,rubber,7) # A lead under the duct.

    # Heads and the seam of the lower wall.
    for i in range(12):
        for v in (22,) if i%2 else (22,150):
            with low(s,356+i*19,v):
                cross(0,0,2.6,0,iron)
    with low(s,452,96):
        stroke(-86,2,96,-13,.3,1.2,shroud)

# Castings where the bow meets the wall: a claw with its eye, a large bolt, and the rubbed metal below them.
for s in (-1,1):
    with side(s,300,-674):
        solid([[(u*k,v*k,h) for u,v in pill(0,0,74,58,12,4)] for h,k in ((0,1),(12,1),(16,.93))],casting)
        solid([[(-s*24+u*k,8+v*k,h) for u,v in pill(0,0,40,34,14,4)] for h,k in ((14,1),(23,.96),(26,.84))],iron)
        turned(-s*24,8,[(15,26),(15,30),(12,33),(8,33),(6.4,30),(6,26.4)],steel,28); disk(-s*24,8,26.6,6,.4,shroud,18)
        bolt(s*16,-6,16,8,iron); bolt(s*16,18,16,4.4)
        rod((-36,-20,19),(36,-20,19),5,casting,14)
        for _ in range(110):
            a, b = dice.gauss(0,20),dice.gauss(-6,15)
            if abs(a) < 34 and abs(b) < 25:
                flake((a,b,16.1),(0,0,1),(1,dice.gauss(-.6,.4),0),dice.uniform(.6,5),dice.uniform(.3,1),dice.choice((steel,rubbed,bright,dust)))
    for _ in range(80 if s > 0 else 30):
        y, z = dice.gauss(268,34), dice.gauss(-728,24)
        if 190 < y < 335 and z < -704:
            flake((s*(wide(y,z)-.3),y,z),(-s*.93,0,-.37),(0,1,1.1),dice.uniform(1,9),dice.uniform(.3,1),dice.choice((rubbed,steel,dust)))

# --- Left: front plate with the parking brake --------------------------------------------------------------------------------
apu_ready = bulb('APU READY','5dff8a','1d4a2c')
epu_on = bulb('EPU','ffab3a','5a3c12')
flow_on = bulb('OXY FLOW','66ff8c','1b4a2a')

with fore(-428,488):
    opened(0,0,43,54,3.4,0,0,29,40,1.4,5.2,1.6,red,red,5,3)
    block(-14.6,14.6,-20.2,20.2,2,3.8,black,.6,.2)
    say(0,14.4,'SPIN\nCHUTE',2.5,4.1); say(0,-15.4,'ARM',2.8,4.1)
    tog(0,-2,-1,0,18,None,.74,3.8)
    chips(pill(0,0,41,52,3,3),5.2,16,(orange,rubbed,orange),1.2)
with fore(-385,507):
    tag(0,0,'ON',3.6,3,0,white,caps,38,9)
    chips(pill(0,0,37,8,1,2),3.5,8,(twine,dust),1)
with fore(-385,492):
    tog(0,0,1,0,27,'BRAKE')
note(-368,488,'OFF',3)
with fore(-382,469):
    tag(0,0,'PARKING BRAKE',4.2,3,0,white,caps,51,9.4)
for x,y in ((-349,541),(-349,458),(-495,440),(-495,492)):
    with fore(x,y):
        quarter(0,0,3.6)
with fore(-474,484):
    tog(0,0,1,0,26,'START'); 
note(-474,499,'ON',2.6)
note(-476,465.4,'APU START',4.3)
with fore(-465,449.6):
    jewel(0,0,apu_ready,4.4)
note(-484,450,'READY',2.8)

# Strip between that plate and the quadrant: the number of the second radio.
with fore(-466,419.6):
    window('RADIO',0,0,34,10)
note(-466,407.6,'AUX COMM',3.7)
for x,y,a,word in ((-432,423.6,-40,'CHAN'),(-401,425.6,60,'SQL')):
    with fore(x,y):
        crown(0,0,a,6.4,12,n=8)
    note(x,y-14,word,2.3)
for x,y in ((-349,436),(-349,410)):
    with fore(x,y):
        cross(0,0,2.6)

# --- Left: lights, fuel and what follows along the wall ---------------------------------------------------------------------------
for x,y,word,high in ((-553,447,'LANDING','ON'),(-593,445,'TAXI','ON'),(-553,411,'FORMATION','BRT'),(-593,411,'STROBE','ON')):
    with fore(x,y):
        tog(0,0,1 if word in ('LANDING','STROBE') else -1,0,24,None,.9)
    note(x,y+13,word if y < 420 else high,2.3)
    note(x,y-12.6,'OFF' if y < 420 else word,2.3)
for i,c in enumerate('LIGHTS'):
    note(-522,449-i*7.4,c,3)
for x,y in ((-515,462),(-515,404),(-612,424)):
    with fore(x,y):
        quarter(0,0,3.6)
lead = [Vector((x,y,rise(x,y)+d)) for x,y,d in ((-499,489,44),(-503,484,18),(-504,470,6),(-501,452,4.4),(-500,430,4.4),(-503,408,4.4),(-505,388,4.4),(-505.6,340,4.4),(-505.6,250,4.4),(-506,160,4.4))]
tube(arc(lead,5),1.7,twine,7) # Wire that runs from the levers along the seam.
for i in (3,5,7,8):
    with aimed(lead[i]-Vector((0,0,1.4)),(0,0,1),(0,1,0)):
        block(-7,4,-3,3,-3,3.4,steel,1,.5)

tile(-507,-WIDE,334,397,[(-516,342),(-516,388),(-636,342)])
with deck():
    say(-566,388,'FUEL',3.4)
    for x,word,hi,lo in ((-538,'WING TANK','NORM','STOP'),(-576,'EXT TANK','NORM','STOP'),(-614,'DUMP','ON','OFF')):
        tog(x,362,1 if word != 'DUMP' else -1,0,24,None,.9); say(x,376,hi,2.2); say(x,349.6,lo,2.2); say(x,341.6,word,2.3)
tile(-507,-WIDE,250,334,[(-640,258),(-640,326)],cool)
with deck():
    turn_say(-630,292,'EMERG',3.6,tau/4,3.4,white); turn_say(-622,292,'JETTISON',3.6,tau/4,3.4,white)
    # The red handle: its foot, an arm with a round end, and the thick grip with white bars.
    block(-608,-574,262,306,3,24,crimson,5,2); bolt(-600,297,24,3.6); bolt(-600,271,24,3.6)
    solid([[(x+u,y+v,z) for u,v in ((-7,-9),(7,-9),(7,9),(-7,9))] for x,y,z in ((-586,300,14),(-570,312,30))],crimson)
    rows = [[Vector((x,y,z))+Vector((-.45*a,.9*a,b)) for a,b in ((-7,-3),(7,-3),(7,3),(-7,3))] for x,y,z in ((-582,302,27),(-556,316,31),(-528,326,31),(-520,329,30))]
    solid(rows,crimson)
    rod((-532,324,31),(-512,331,31),8.6,crimson,20); rod((-512,331,31),(-511,331.4,31),6,iron,16)
    body = finer([(-594,276,24,9,8),(-580,270,36,14,13),(-560,262,45,17,16),(-536,254,50,18,17),(-520,249,51,17.4,16.4),(-511,246.4,51,14.6,14),(-506.4,245,51,9,8.6),(-504.6,244.4,51,2.6,2.4)],4)
    begun = len(faces)
    solid([[(x-.28*a*cos(t),y+a*cos(t),z+b*sin(t)) for t in [i*tau/26 for i in range(26)]] for x,y,z,a,b in body],crimson,True)
    shell_ = BVHTree.FromPolygons(vertices,faces[begun:])
    def drape(a, b, w): # White print laid on the grip.
        run_ = []
        for k in range(9):
            p = Vector(a).lerp(Vector(b),k/8)
            hit, n, *_ = shell_.ray_cast(frame_() @ Vector((*p,90)),Vector((0,0,-1)))
            if hit:
                run_.append((frame_().inverted() @ hit+n*.35,n))
        for (p,n),(q,m) in zip(run_,run_[1:]):
            d = (q-p).cross(n).normalized()*w/2
            quad([p-d,q-d,q+d,p+d],white,(0,0,1))
    for i in range(6):
        x, y = -561+8.4*i, 262.4-2.7*i
        drape((x+3,y-11),(x-3,y+11),2.8)
    for v in (-13,13):
        drape((-563-v*.28,263+v),(-516-v*.28,248+v),1.4)
tile(-507,-WIDE,158,250,[(-516,240),(-642,240),(-642,166)])
with deck():
    lined([(-600,247),(-598,161)],3.3,.8,False)
    say(-627,238,'INT',2.8); say(-627,231,'LT TEST',2.3); tog(-627,212,-1,0,24,None,.95); say(-614,220,'ON',2.2); say(-627,196,'OFF',2.2)
    say(-566,240,'EXT',2.8); say(-566,232.6,'ANTI COLLISION',2.4); tog(-567,212,1,0,24,None,.95); say(-550,219,'ON',2.2); say(-567,196,'OFF',2.2)
    guard(-520,190,14,27); say(-545,181,'STORES JETT',2.2); say(-545,174,'NORM',2.2)
    say(-622,184,'MASTER',2.3); push(-622,172,black,4.4)
    lined([(-590,167),(-512,167)],3.3,.8,False,red)
tile(-507,-WIDE,89,158,[(-515,97),(-642,97)])
with deck():
    say(-625,150,'EPU',3.2)
    marks(-616,124,10,((-62,'OFF'),(0,'AUTO'),(62,'ON')),2.3)
    beak(-616,124,0,10,15,3,ivory); jewel(-638,143,epu_on,4)
    lined([(-590,154),(-590,92)],3.3,.8,False)
    say(-560,150,'ENG CRANK',2.8); tog(-565,125,0,-1,24,None,.95); say(-582,125,'L',2.8); say(-548,125,'R',2.8); say(-565,106,'OFF',2.3)
    say(-528,140,'BLEED',2.2); push(-528,127,black,4.2); say(-528,113,'RESET',2.2)
tile(-507,-WIDE,-14,89)
with deck():
    red_box = pill(-579.6,38,130,88,3,2)
    lined(red_box,3.3,2,True,red)
    say(-580,73,'FLIGHT TEST',3); say(-580,2.6,'BKRS',3)
    for i in range(18): # Circuit breakers, their white rings showing.
        x, y = -630+i%6*20, 57-i//6*20
        push(x,y,black,3.2,3,8); turned(x,y,[(3.5,7.4),(3.5,8.8),(2.6,8.9)],white,12); say(x,y-8.4,('5','5','10','3','5','2')[i*5%6],2)
tile(-507,-WIDE,-114,-14)
with deck():
    lined([(-647,-20),(-512,-20)],3.3,.8,False)
    for x,word,a in ((-618,'VOL',-50),(-556,'SQUELCH',35)):
        crown(x,-66,a,15,20); marks(x,-66,15,((-130,'OFF'),(130,'MAX')),2.2); say(x,-41,word,2.8)
    say(-587,-92,'INTERCOM',2.4); push(-587,-104,black,4.2); turn_say(-519,-64,'RADIO',3)
tile(-507,-WIDE,-238,-114); tile(-507,-WIDE,-386,-238); tile(-507,-WIDE,BACK,-386)

# --- Left: panels beside the seat ------------------------------------------------------------------------------------------------------
tile(-INNER-2,-505,-114,100,[(-496,92),(-346,92),(-346,-105),(-496,-105),(-346,-8)],cool)
with deck():
    guard(-484,68,14,27); say(-484,48,'STAB',2.3); say(-484,42,'RESET',2.3)
    for x,y,word,hi,lo,way in ((-438,68,'YAW TRIM','L','R',0),(-383,68,'ANTI SKID','ON','OFF',1),(-478,8,'ENABLE','','OFF',-1),(-430,8,'BIT CONSENT','','OFF',-1),(-383,8,'FLAP EMERG','UP','DN',1),(-478,-54,'VGS ENABLE','','OFF',1),(-383,-54,'FIXED GAIN','HIGH','LOW',-1)):
        tog(x,y,way,0 if way else 1,24,None,.95); say(x,y+20,word,2.4)
        if hi: say(x,y+13.6,hi,2.2)
        say(x,y-13.6,lo,2.2)
    lined(pill(-430,-54,26,26,2,2),3.3,.8); block(-440,-420,-64,-44,3,6,black,1.4); say(-430,-54,'TDT',2.8,6.3)
    for i,c in enumerate('VMS CONT'):
        say(-350,72-i*9.6,c,3.4)
tile(-INNER-2,-505,-238,-114,[(-346,-228),(-346,-124),(-496,-228)],cool)
with deck():
    lined([(-500,-119),(-452,-119),(-452,-233),(-500,-233)],3.3,.8)
    for i,(word,lo) in enumerate((('FLAP','NORM'),('INNER','FRZ'),('OUTER','FRZ'),('AIR DATA','OFF'),('LEF','AUTO'),('ALT','OFF'),('ROLL','NORM'),('PITCH','NORM'),('BLC','OFF'))):
        x, y = (-477,-420,-377)[i//3], -138-i%3*37
        tog(x,y-6,1 if i%4 else -1,0,22,None,.9); say(x,y+8,word,2.3); say(x,y-19,lo,2.2)
    for i,c in enumerate('VMS'):
        say(-350,-160-i*9.6,c,3.4)
tile(-INNER-2,-505,-386,-238)
with deck():
    loft([[(x,y,z) for x,y in pill(-430,-312,118*k,104*k,5,3)] for z,k in ((2,1),(40,.97),(43,.93))],black,False)
    chips(pill(-430,-312,109,96,4,3),43,16)
    tog(-452,-296,1,0,26,None,1,43); say(-452,-276,'TEST',2.8,43.4); say(-452,-316,'MAINT',2.8,43.4)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        cross(-430+u*50,-312+v*43,2.4,43)
    lined(pill(-396,-314,32,58,2,2),43.4,.6); say(-396,-292,'SEAT ADJ',2.3,43.4); push(-396,-306,black,4.4,43); push(-396,-326,black,4.4,43)
tile(-INNER-2,-505,BACK,-386)
with deck(): # Coupling of the pilot's suit hose.
    turned(-420,-452,[(27,3),(27,8),(24,11),(20,11),(19,20),(16,22),(12,22),(11,8)],casting,36); disk(-420,-452,9,11,.6,shroud,26); say(-420,-488,'G SUIT',2.8)
for x0,x1,y0,y1 in ((-500,-340,-112,98),(-648,-510,-236,-116),(-648,-510,-384,-240),(-648,-510,-596,-388),(-500,-340,-596,-388),(-648,-510,160,248)):
    with deck():
        worn(x0,x1,y0,y1,34,(),(scuff,scuff,dust,rubbed),3.2)

# Ledge: the slide of the ventilated suit; the lock of the harness beside it belongs to the seat.
with local(0,0,DECK+3):
    block(-331,-307,-78,186,0,3.4,black,2,.8)
    for i in range(3):
        cross(-319,(-72,54,180)[i],2,3.4)
    turn_say(-323,38,'VENT AIR',3.8,tau/4,3.8); turn_say(-313,66,'OFF',2.8,tau/4,3.8); turn_say(-313,176,'FULL',2.8,tau/4,3.8)
    box(-319,122,3.7,6.4,88,.5,shroud,2.4)
    solid([[(-319+u,136+v,z) for u,v in ((-2.4,-4),(2.4,-4),(2.4,4),(-2.4,4))] for z in (0,17)],steel)
    loft([oval(-319,136,17+7*sin(a),max(.6,8*cos(a)),max(.6,8*cos(a)),20) for a in [radians(-80+i*20) for i in range(9)]],soft)
    for y in (238,268):
        block(-329,-309,y-11,y+11,0,2.2,black,2,.6); rod((-319,y+4,2),(-319,y-3,15),2.6,steel,10); block(-323,-315,y-8,y+1,13,18,black,1.4)

# --- Left: quadrant of the throttles -------------------------------------------------------------------------------------------------------
HUB = (225,-1018) # Axis of both levers: forward and up.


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


tile(-504,-385,101,403,(),cool,0,scratch=0)
REAR_, FRONT_ = -33, 42.6
band(-502,-497.6,160,231,REAR_,FRONT_,black,30)
band(-497,-457.6,160,226,REAR_+.4,FRONT_-1,boots_,104,1.9)
band(-457,-436.4,160,229,REAR_,FRONT_,plate,30)
band(-436,-396.6,160,226,REAR_+.4,FRONT_-1,boots_,104,1.9)
band(-396,-386,160,232,REAR_,FRONT_,black,30,0,2)
for x in (-477,-416): # Slits in which the arms run.
    for i in range(24):
        a, b = -30+i*68/24, -30+(i+1)*68/24
        quad([rim_at(x-2.2,226.5,a),rim_at(x+2.2,226.5,a),rim_at(x+2.2,226.5,b),rim_at(x-2.2,226.5,b)],shroud,(0,0,1))
for a,word in ((-27,'OFF'),(-20,'IDLE'),(14.4,'MIL'),(24,'MAX')):
    p = rim_at(-446.7,229.2,a)
    with aimed(p,p-Vector((p.x,*HUB)),(0,1,0)):
        say(0,3.4,word,2.6,.2); stroke(-8,-1.8,8,-1.8,.2,.9,ink)
for i in range(9):
    p = rim_at(-446.7,229.2,-14+i*3)
    with aimed(p,p-Vector((p.x,*HUB)),(0,1,0)):
        stroke(-8,0,-8+(5 if i%4 else 8),0,.2,.6,engraving)
for x,r in ((-499.8,231),(-391,232)): # Rubbed crests.
    for _ in range(46):
        a = dice.uniform(-32,42)
        p = rim_at(x+dice.uniform(-2.4,2.4 if x > -400 else 1.2),r+.1,a)
        n = p-Vector((p.x,*HUB))
        flake(p,n,(0,n.z,-n.y),dice.uniform(1,7),dice.uniform(.2,.6),dice.choice((steel,rubbed,scuff,scuff)))
for a in (-30,8,40):
    p = rim_at(-386,222,a)
    with aimed(p,(1,0,.4)):
        cross(0,0,2.4,0)
tile(-337,-383,101,403,[(-344,392),(-344,109),(-376,109)],plate,16,(7,7))
with deck():
    turn_say(-345.6,352,'FRICTION',2.9); turn_say(-345.6,300,'INCREASE',2.9); turn_say(-345.6,246,'FLAPS',2.9); turn_say(-345.6,192,'RUD TRIM',2.9)
    for a,b in ((324,330),(274,268)):
        stroke(-345.6,a,-345.6,b,3.3,.9,ink)
    # Friction lever: a square hub and a flat arm that thins toward its end.
    block(-385,-363,322,342,3,40,casting,2); bolt(-374,332,40,4.4)
    solid([[(x-w,y,z),(x+w,y,z),(x+w,y,z+2.2),(x-w,y,z+2.2)] for x,y,z,w in ((-373,336,45.6,6),(-370,322,45.6,5),(-361,284,45,2.6),(-353,250,44,2))],steel)
    loft([oval(-352.4,247,39+d,q,q,16) for d,q in ((0,4),(1,5.4),(9,5.4),(11,3.6))],soft)
    solid([[(x,y+a,z+b) for a,b in ((-4,-1.4),(4,-1.4),(4,1.4),(-4,1.4))] for x,y,z in ((-388,222,22),(-352,222,22),(-347,222,20))],pale) # Small levers of the flaps and the trim.
    block(-374,-366,214,230,3,21,black,2)
    turned(-364,172,[(13,3.1),(13,4.6),(11,5)],black,28); loft([oval(-364,172,d,q,q,28,.9) for d,q in ((4,10.4),(12,10),(14,8))],soft); stroke(-364,173,-364,181,14.2,1.5,ink)
    push(-372,136,black,4.4); turn_say(-360,136,'T/O TRIM',2.4)


def grip_(x0, x1, ends=(.8,.8)):
    """Moulded grip that lies across the cockpit, aft of its arm."""
    outline = [(p.x,p.y) for p in (Vector((*q,0)) for q in rounded([(-29,-19),(-20,-27),(14,-27),(28,-16),(29,8),(17,26),(-13,27),(-29,12)],13,4))]
    long = x1-x0
    rows = [(0,ends[0]-.12),(1.6,ends[0]),(4,ends[0]+.09),(8,.96),(long*.3,.985),(long*.5,1),(long*.7,.985),(long-8,.96),(long-4,ends[1]+.09),(long-1.6,ends[1]),(long,ends[1]-.12)]
    solid([[(x0+u,-42+y*k,275+z*k) for y,z in outline] for u,k in rows],grip,True)
    return outline


with part('Throttle LEFT',-477,*HUB):
    solid([[(a*2.1,y,z) for a,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for z,y0,y1 in ((150,-8,8),(236,-8,8),(250,-16,8),(262,-34,2))],steel)
    grip_(-63,6)
    solid([[(-63-d,-42+r*cos(j*tau/28),275+r*sin(j*tau/28)) for j in range(28)] for d,r in ((-1,21),(3,21),(6,18.6),(7,14))],soft,True) # Rubber cap at its outer end.
    solid([[(x,y,z) for x in (-20,4)]+[(x,y,z+1.8) for x in (4,-20)] for y,z in ((-17,266),(-4,265),(7,268),(10,273))],pale) # Lift for the fingers ahead of the grip,
    rod((-4,-20,284),(-4,-8,287),7,black,20); loft([oval(-4,-20,284+d,r,r,20) for d,r in ((0,8),(9,8),(12,6.4),(13,3))],red) # and the stud that frees it from its stop.
    scratch_ = [(-58+dice.random()*58,dice.uniform(-.2,2.6)) for _ in range(34)]
    for x,t in scratch_:
        n = Vector((0,cos(t),sin(t)))
        flake(Vector((x,-42+27.6*cos(t),275+26.4*sin(t))),n,(1,dice.gauss(0,.4),0),dice.uniform(.6,4),dice.uniform(.2,.5),dice.choice((scuff,iron,scuff,rubbed)))
with part('Throttle RIGHT',-416,*HUB):
    solid([[(a*2.1,y,z) for a,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for z,y0,y1 in ((150,-8,8),(236,-8,8),(250,-16,8),(262,-34,2))],steel)
    grip_(-51,20)
    outline = rounded([(-30,-20),(-20,-28),(15,-28),(29,-17),(30,9),(17,27),(-14,28),(-30,13)],12,3)
    solid([[(x,-42+y*k,275+z*k) for y,z in outline] for x,k in ((19,.93),(20.4,1),(29,1),(30.4,.93))],casting) # Grey collar,
    solid([[(x,-42+y*k,275+z*k) for y,z in outline] for x,k in ((30,.9),(32,.96),(48,.93),(54,.84),(56,.72))],soft,True) # and the head with the switches.
    solid([[(x,y,z) for x in (-46,-12)]+[(x,y,z+1.8) for x in (-12,-46)] for y,z in ((-17,266),(-4,265),(9,268),(12,274))],pale)
    solid([[(x,y,z) for x in (-9,17)]+[(x,y,z+1.8) for x in (17,-9)] for y,z in ((-17,270),(-4,270),(7,273),(10,278))],pale)
    # Silver switches under the thumb: a four-way hat, a slide, a bat and two studs.
    with aimed((53,-52,286),(1,-.15,.75),(0,1,.1)):
        turned(0,0,[(11,-3),(11,1.4),(9,2.4)],rim,24)
        for i in range(4):
            with local(0,0,0,i*tau/4):
                loft([[(u*k+6.4,v*k,z) for u,v in ((-2,-2.6),(4.4,-4.6),(4.4,4.6),(-2,2.6))] for z,k in ((2,1),(9,1),(10.4,.76))],nickel,False)
        loft([oval(0,0,z,r,r,16) for z,r in ((2,4),(12,4),(13.4,2.6))],nickel)
    with aimed((55,-29,270),(1,.1,.4),(0,1,.1)):
        loft([oval(0,0,z,r,r,20) for z,r in ((-4,5),(5,5),(6,8.4),(12,8.4),(14,6),(15,3))],nickel)
    with aimed((56,-52,262),(1,-.3,.1),(0,1,.1)):
        loft([oval(0,0,z,q,r,18,.8) for z,q,r in ((-4,5,4),(7,5,4),(12,4,7),(17,3,7.6),(18.4,2,6))],nickel)
    with aimed((40,-28,300),(.2,.2,1),(0,1,0)):
        loft([[(u,v,z) for u,v in pill(0,0,14*k,8*k,3*k,3)] for z,k in ((-6,1),(3,1),(4,.8))],caps,False); stroke(-4,0,4,0,4.2,1.4,nickel)
        loft([oval(-14,-10,z,r,r,16) for z,r in ((-6,4),(6,3.6),(7,5.6),(12,5.6),(13.4,4))],nickel)
    with aimed((40,-64,296),(.3,-.55,.8),(0,1,0)):
        turned(0,0,[(8,-3),(8,2),(6.6,3)],rim,20); loft([oval(0,0,z,r,r,18) for z,r in ((0,5),(6,5),(7.4,3.6))],nickel)
    for _ in range(30):
        x, t = dice.uniform(-48,17), dice.uniform(-.2,2.6)
        flake(Vector((x,-42+27.6*cos(t),275+26.4*sin(t))),(0,cos(t),sin(t)),(1,dice.gauss(0,.4),0),dice.uniform(.6,4),dice.uniform(.2,.5),dice.choice((scuff,iron,scuff,rubbed)))

# --- Left: the yellow handle on its arm ------------------------------------------------------------------------------------------------------
top_, end_ = Vector((-428,498,-515)), Vector((-485,490,-576))
axis = (top_-end_).normalized()
out = Vector((.25,-.93,.27)); out = (out-axis*out.dot(axis)).normalized() # Its broad face looks at the pilot.
across = axis.cross(out)
profile = lambda t: max(.02,(1-(2*t-1)**4))**.5*(1-.20*t) # Thicker at the lower end.
PITCH, BAR, N = 23, 6.6, 44
edges = sorted({0,2,5,9,71,74.4,76,*(q for i in range(4) for q in (i*PITCH+3,i*PITCH+3+BAR,i*PITCH+3+BAR+(PITCH-BAR)/2))})
edges = [q for q in edges if q <= 76]
first = len(vertices)
for q in edges: # Every section follows the slant of the black bars, so that their edges stay clean.
    for j in range(N):
        a = j*tau/N
        t = min(1,max(0,q/76+.07*cos(a)*min(1,q/16,(76-q)/16)))
        vertices.append(end_.lerp(top_,t)+across*cos(a)*25*profile(t)+out*sin(a)*15.6*profile(t))
for i,(q,p) in enumerate(zip(edges,edges[1:])):
    bar = 0 <= ((q+p)/2-3)%PITCH < BAR and 0 < i < len(edges)-2
    for j in range(N):
        k = (j+1)%N
        face((first+i*N+j,first+(i+1)*N+j,first+(i+1)*N+k,first+i*N+k),caps if bar else yellow,True)
for i,back in ((0,True),(len(edges)-1,False)):
    ids = [first+i*N+j for j in range(N)]
    face(ids if back else ids[::-1],yellow)
for _ in range(46):
    t, a = dice.uniform(.1,.9), dice.uniform(.2,2.9)
    c = end_.lerp(top_,t)
    n = across*cos(a)*15.6+out*sin(a)*23
    flake(c+across*cos(a)*25.1*profile(t)+out*sin(a)*15.7*profile(t),n,axis,dice.uniform(.6,2.6),dice.uniform(.3,.8),dice.choice((iron,caps,primer,dust)))
def bar_(points, w, thick, coat, way=(1,0,0)):
    """Flat link through places; `way` is across its broad side."""
    pts = [Vector(p) for p in points]
    rows = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u = Vector(way); u = (u-d*u.dot(d)).normalized()
        n = d.cross(u)
        rows.append([p+u*a*w/2+n*b*thick/2 for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
    solid(rows,coat)


bar_([(-456,503,-552),(-470,505,-592),(-478,507,-640),(-484,512,-742)],31,11,wall_,(.9,.42,0))
bar_([(-487,504,-600),(-497,506,-650),(-502,508,-740)],9,24,upper_,(.9,.42,0))
with aimed((-433,496,-556),(.2,-.95,.24),(.55,0,1)): # The white tag on its end.
    block(-4,4,-13,13,-2,3,white,1.4); cross(0,9,1.6,3); rod((-16,0,-2),(-3,0,-1),2.6,steel,10)
for x,y,z,r in ((-474,499,-600,4.4),(-479,500,-668,4),(-481,503,-722,5)):
    with aimed((x,y,z),(.3,-.95,0)):
        bolt(0,0,0,r)
rod((-512,494,-727),(-470,511,-727),5.4,steel,16); rod((-470,511,-727),(-463,514,-727),8,iron,16) # Cross shaft,
bar_([(-505,496,-722),(-505,490,-746),(-502,480,-772),(-501,476,-790)],15,6,wall_,(1,0,0)) # and the link that goes down from it.
bar_([(-482,508,-724),(-486,518,-748),(-490,530,-766)],13,7,wall_,(1,0,0))
rod((-494,470,-789),(-509,474,-789),4,steel,12)
with aimed((-522,498,-729),(1,-.4,.1)):
    block(-16,16,-20,20,-24,-2,casting,3); bolt(-9,12,-2,3.6); bolt(-9,-12,-2,3.6)
tube(arc([(-500,506,-736),(-520,478,-716),(-548,430,-712),(-576,374,-718),(-592,330,-716)],5),2.4,rubber,7)
tube(arc([(-514,520,-690),(-532,470,-676),(-556,410,-690),(-578,360,-706),(-590,326,-712)],5),3.4,loom,8)
tube(arc([(-497,512,-600),(-505,500,-588),(-512,492,-600),(-514,500,-640)],5),1.8,steel,7)

# --- Right: electric switches and the oxygen regulator -----------------------------------------------------------------------------
def here(x, y):
    """A place of the cockpit on the panel that is being drawn."""
    p = tray_kit.frame.inverted() @ Vector((x,y,DECK))
    return p.x, p.y


for x,y,word,hi,lo,live,way in ((361,502,'L GEN','ON','OFF',None,1),(401,504,'BATTERY','ON','OFF','BATT',1),(442,490,'AVIONICS','ON','OFF','POWER',1),
        (356,443,'R GEN','ON','OFF',None,1),(395,445,'EMERG GEN','ON','OFF',None,-1),(436,448,'RADAR','ON','OFF','RADAR',1),(479,447,'UTIL','ON','OFF',None,1)):
    with fore(x,y):
        tog(0,0,way,0,26,live)
    own = live is not None
    note(x-13.4,y+4,hi,2.1); note(x-13.8,y-5,lo,2.1)
    note(x,y-15.4 if y > 470 else y-14.2,word,4.3 if own else 2.6)
for u,x,y in ((22,399,419.4),(30,445,423.6)):
    note(x,y,'OXYGEN' if u == 22 else 'REGULATOR',3.1,SKEW)
with fore(371,404):
    push(0,0,black,3.6)
note(371,394.4,'TEST',2.4)
with fore(421,409.5):
    turned(0,0,[(8.6,3.1),(8.6,4.4),(7.4,4.8),(7.2,3.6)],black,20); loft([oval(0,0,d,q,q,18) for d,q in ((3.2,7),(4.2,6.8))],flow_on)
note(421,397.6,'FLOW',2.4)
with fore(492,414):
    tog(0,0,-1,0,18,None,.72)
note(476,415,'MASK',2.2); note(492,403.4,'DUMP',2.2)
with fore(367,358):
    tog(0,0,1,0,18,None,.72)
note(367,377,'SUPPLY',2.6); note(367,370.4,'ON',2.2); note(367,346,'OFF',2.2)
with fore(436,353):
    tog(0,0,1,0,26)
note(437,374,'EMER',2.6,SKEW); note(417,352,'NORM',2.4,SKEW); note(436,338,'TEST',2.4,SKEW)
with fore(486,361):
    tog(0,0,-1,0,22,None,.85)
note(488,378,'100 PCT',2.6,SKEW); note(468,358,'NORM',2.4,SKEW); note(489,347,'PRESSURE OFF',2.2,SKEW)
for x,y,r in ((499,479,3.8),(509,489,3.8),(501,443,3.8),(508,419,3.4),(506,388,3.4),(346,470,3.4),(346,331,3.4),(505,345,3.4),(346,545,3.4)):
    with fore(x,y):
        quarter(0,0,r)
for x,y in ((524,472),(526,422),(526,389),(600,440),(638,428),(572,366),(640,378)):
    with fore(x,y):
        quarter(0,0,3.8)
for x,y in [(540+i*24,384+j*20+i*2.4) for i in range(5) for j in range(2)]:
    with fore(x,y):
        hole(0,0)

# --- Right: air and temperature, on black --------------------------------------------------------------------------------------------------
tile(INNER+2,515,176,318,[(347,309),(505,324),(347,187),(505,203)],black,46,skewed=True)
with deck(431,250,SKEW):
    x, y = here(362,271)
    tog(x,y,1); say(x+1,y+22,'AIR SOURCE',2.5); say(x,y+15,'AUTO',2.3); say(x-14,y,'MAN',2.2); say(x+1,y-14.6,'OFF  RAM',2.4)
    x, y = here(361,211)
    tog(x,y,-1,0,24,None,.95); say(x+1,y+28,'ANTI ICE',2.5); say(x+1,y+21,'PITOT',2.5); say(x+1,y+14.4,'ON',2.3); say(x+1,y-14.4,'AUTO',2.3)
    x, y = here(420,278)
    crown(x,y,-24,16,23); say(x,y+25.4,'TEMP',2.9)
    for u,v,word in ((-23,17,'AUTO'),(-17,-21,'COLD'),(18,-21,'HOT')):
        say(x+u,y+v,word,2.5)
    lined([(x+20*sin(radians(a)),y+20*cos(radians(a))) for a in range(24,151,14)],3.3,.8,False); lined([(x+20*sin(radians(-a)),y+20*cos(radians(-a))) for a in range(60,151,13)],3.3,.8,False)
    x, y = here(473,287)
    tog(x,y,1); say(x+1,y+27,'CABIN',2.6); say(x+1,y+20.4,'PRESS',2.6); say(x+1,y+13.8,'NORM',2.4); turn_say(x-14,y+1,'DUMP',2.3); say(x+5,y-14.6,'RAM  DUMP',2.4)
    x, y = here(457,215)
    crown(x,y,62,17,24,None,3,14,.62); say(x-21,y+22,'BLEED',2.6); say(x-21,y+15.4,'AIR',2.6)
    marks(x,y,17,((40,'L ENG'),(75,'BOTH'),(108,'R ENG'),(180,'OFF'),(-105,'EXT')),2.3)
    for i,c in enumerate('ECS'):
        say(*[p+q for p,q in zip(here(346,262),(0,-i*8))],c,2.8)

# --- Right: inertial set and the cooling test, then the lights of the cockpit ------------------------------------------------------------------
tile(INNER+2,515,90,176,[(347,167),(505,184),(347,101),(505,117)],plate,30,skewed=True)
with deck(425,140,SKEW):
    x, y = here(386,143)
    crown(x,y,-38,13,20); marks(x,y,13,((-90,'OFF'),(-38,'STBY'),(0,'ALIGN'),(38,'NAV'),(90,'ATT')),2.4); say(x,y-22,'INS',3)
    x, y = here(441,143)
    beak(x,y,20,6.6,12); say(x,y+15,'PULL',2.3); marks(x,y,6.6,((-60,'1'),(60,'2')),2.2)
    x, y = here(484,149)
    push(x,y,black,5); say(x,y+12.4,'LAMP TEST',2.3)
    x, y = here(436,119)
    say(x+24,y,'A/C TEST',2.8); say(x+18,y-7.4,'AIR CONDITIONING CONTROL',2.8)
    x, y = here(462,103)
    block(x-20,x+20,y-4.6,y+4.6,3,4.4,casting,1.4,.4); tag(x,y,'CC RESET',2.3,4.2,0,orange,caps,36,7)
tile(INNER+2,515,0,90,[(345,84),(505,100),(345,9),(505,26)],plate,30,skewed=True)
with deck(425,48,SKEW):
    for X_,word,live,a in ((361,'CONSOLES',None,-30),(404,'INST PNL',None,20),(447,'FLOOD','FLOOD',0),(490,'NIGHT VISION','NVG',0)):
        x, y = here(X_,row(X_,43))
        lobe(x,y,a,11.4,live); say(x,y+21.6,word,4 if live else 2.9)
        for t,w in ((-140,'OFF'),(140,'BRT')):
            t = radians(t); say(x+15.6*sin(t),y+17.4*cos(t),w,2.3)
            stroke(x+13*sin(t)*.92,y+13.4*cos(t)*.92,x+15*sin(t)*.92,y+15.4*cos(t)*.92,3.3,.7,engraving)
    x, y = here(425,row(425,12))
    say(x,y,'INTERIOR LIGHTS',3.1); lined([(x-78,y),(x-32,y)],3.3,.7,False); lined([(x+32,y),(x+70,y)],3.3,.7,False)

# --- Right: punched plate with the lever of the canopy ----------------------------------------------------------------------------------------------
tile(516,WIDE,128,334,[(526,346),(642,358),(526,156),(588,346)],cool,30,skewed=True)
SLOT = atan2(25,178)
with deck(624.5,241,SLOT):
    opened(0,0,17,196,3,0,0,8,184,3.6,4.6,8,black,shroud,2,3)
    plank([(-4.6,-93,-2.6),(4.6,-93,-2.6),(4.6,93,-2.6),(-4.6,93,-2.6)],shroud)
    chips(pill(0,0,15.4,194,2.6,2),4.6,26,(steel,rubbed,bright),1)
    # Its arm comes up at the front and lies over the slot; the pale handle ends it.
    solid([[(x-w,y,z),(x+w,y,z),(x+w,y,z+3),(x-w,y,z+3)] for y,z,x,w in ((84,0,0,2.6),(74,12,0,3.4),(40,17,0,3.4),(2,20,0,4))],steel)
    rod((-5,78,8),(5,78,8),4,iron,14)
    body = finer([(14,20,4,3.6),(4,21,5,5),(-14,22,6,6),(-34,23,8.6,7.4),(-46,23.4,9,7.4),(-54,23.4,7,5.6)],4)
    solid([[(a*cos(t),y,z+b*sin(t)) for t in [i*tau/18 for i in range(18)]] for y,z,a,b in body],white,True)
    for _ in range(26):
        y, t = dice.uniform(-50,8), dice.uniform(.6,2.6)
        flake((8*cos(t),y,23+7.5*sin(t)),(cos(t),0,sin(t)),(0,1,0),dice.uniform(.6,2.6),dice.uniform(.2,.6),dice.choice((dust,twine,rubbed)))
with deck():
    say(585,328,'CANOPY',3.3); say(582,221,'CLOSED',2.7); say(582,213.6,'LOCKED',2.7); say(586,318,'OPEN',2.7)
    for i in range(7):
        for j in range(10):
            x, y = 536+i*17, 170+j*17+i*1.8
            axis_ = 624.5-(y-241)*tan(SLOT)
            if abs(x-axis_) > 13 and x < 646 and not (566 < x < 606 and (206 < y < 230 or y > 306)) and not (y > 332 or (x < 545 and y < 178)) and (i*j)%7 != 5:
                hole(x,y)

# --- Right: secure voice, lamps of the test block, blank plates ----------------------------------------------------------------------------------------
tile(516,WIDE,18,128,[(526,138),(526,48),(642,60),(642,152)],plate,30,skewed=True)
with deck(584,98,SKEW):
    x, y = here(577,110)
    beak(x,y,-28,13,22); marks(x,y,13,((-68,'P'),(-28,'C'),(14,'LD'),(56,'RV')),2.6); say(x,y+27,'MODE',2.8); say(x+42,y+29,'SECURE VOICE',2.6)
    x, y = here(623,104) # Socket for the key loader.
    turned(x,y,[(16,3.1),(16,6),(14.4,7),(12,7),(11.4,5)],ivory,32); disk(x,y,5.4,11.6,.6,black,28)
    for i in range(6):
        t = i*tau/5
        disk(x+(6.4*cos(t) if i < 5 else 0),y+(6.4*sin(t) if i < 5 else 0),6.2,1.5,.8,bright,8)
    say(x,y+20.6,'FILL',2.6)
    x, y = here(549,72)
    crown(x,y,50,10,17); say(x,y+17.4,'VOL',2.6)
    x, y = here(600,70)
    lobe(x,y,-40,9,None,3,None,13); marks(x,y,9,((-40,'OFF'),(0,'ON'),(40,'TD')),2.3)
tile(516,WIDE,-70,18,[(526,31),(642,43),(526,-41),(642,-28)],plate,24,skewed=True)
with deck(584,-1,SKEW):
    slab(pill(0,0,106,66,9,4),black,5.4,3); chips(pill(0,0,104,64,8,3),5.4,12)
    for i in range(7):
        x, y = ((-33,20),(0,20),(33,20),(-33,-20),(0,-20),(33,-20),(0,0))[i]
        turned_ = [(px,py) for px,py in pill(x,y,22,11,3,3)]
        rows_([[(*p,5.4) for p in turned_],[(*p,7.2) for p in turned_],[(*p,7.6) for p in pill(x,y,20.4,9.4,2.4,3)]],steel)
        plank([(*p,7) for p in pill(x,y,20.6,9.6,2.4,3)],ivory if i != 6 else faded)
        say(x-15 if i < 6 else x-21,y,'%d' % (i+1) if i < 6 else 'INST',2.4,5.7)
tile(516,WIDE,-190,-70,None,cool,20,skewed=True); tile(516,WIDE,-386,-190,None,plate,20,skewed=True)
tile(INNER+2,515,-120,0,None,cool,20,skewed=True)
with deck(425,-52,SKEW):
    for u,word in ((-34,'HEADSET'),(30,'O2 HOSE')): # Sockets of the pilot's leads.
        turned(u,-4,[(22,3.1),(22,6),(20,8),(17,8),(16,5)],casting,30); disk(u,-4,5,16.4,1,shroud,26)
        turned(u,-4,[(9,5),(9,11),(7.4,12),(5.8,12),(5.4,7)],steel,22); say(u,25,word,2.7)
        for i in range(3):
            cross(u+19*cos(i*tau/3+.5),-4+19*sin(i*tau/3+.5),1.7,7.4)
tile(INNER+2,515,-250,-120,None,plate,20,skewed=True)
with deck(425,-178,SKEW): # Louvres over the fan of the radios.
    block(-62,62,-42,42,3,6,black,4)
    for i in range(8):
        y = -33+i*9.4
        solid([[(x,y+a,b) for a,b in ((-3,6),(3.4,6),(2.6,10),(1.4,10.4))] for x in (-54,54)],casting); plank([(-54,y-6.2,6.2),(54,y-6.2,6.2),(54,y-3,6.2),(-54,y-3,6.2)],shroud)
tile(INNER+2,515,BACK-34,-250,[(346,-262),(346,-420),(505,-244),(505,-404),(425,-330)],cool,20,skewed=True)
tile(516,WIDE,BACK-34,-386,None,cool,20,skewed=True)
for x0,x1,y0,y1 in ((342,508,-116,-4),(522,646,-180,-64),(522,646,-370,-180),(342,508,-596,-256),(340,510,190,318),(340,510,100,176),(522,646,150,336)):
    with deck():
        worn(x0,x1,y0,y1,36,(),(scuff,scuff,dust,rubbed) if y0 != 190 else (scuff,rim),3.2)
for x0,x1,s in ((340,512,1),(520,646,1),(340,502,-1),(512,646,-1)): # The bent plates, rubbed where the hand comes past.
    for _ in range(50):
        x, y = dice.uniform(x0,x1), dice.gauss(440,40)
        if (FRONT_R(x)+3 if x < 515 else BAND(x)+8) < y < foot(x)[0]-3 and (s > 0 or y > FRONT_L(x)+3):
            k = dice.random()**4
            flake((s*x,y,rise(x,y)+.15),lean(s*x,y),(1,dice.gauss(0,.3),0),.5+4*k,.3+1.1*k,dice.choice((scuff,scuff,dust,rubbed)))

# Thin steel cable that lies along the seam, in small clips.
run = [(490,455),(500,447),(510,434),(519,418),(524,392),(522,356),(517,310),(513,262),(509,222),(508,190),(511,160),(516,126),(517,96)]
lead = [Vector((x,y,rise(x,y)+(4.6 if i%2 else 6))) for i,(x,y) in enumerate(run)]
tube(arc(lead,4),1.5,twine,6)
for i in (0,3,5,8,10,12):
    d = (lead[min(i+1,12)]-lead[max(i-1,0)]).normalized()
    with aimed(lead[i]-Vector((0,0,2)),lean(*run[i]),d):
        block(-3,8,-3.4,3.4,-3,3.8,steel,1,.5); cross(5,0,1.6,3.8)
for x,y in ((502,176),(524,178),(502,140),(526,132)):
    with deck():
        if y < 150: quarter(x,y,3.4)

# --- The block between the legs, and the stick ---------------------------------------------------------------------------------------------------------------
@contextmanager
def slope():
    """Top of the block, which rises forward by 30 degrees; zero under the cone."""
    with aimed((0,525,-905),(0,-.5,.866),(0,1,0)):
        yield


WELL = (0,36,190,228,34) # Outline on that slope: middle, size, corners.
with slope():
    opened(*WELL,0,43,150,198,46,0,9,black,black,7,7)
    plank([(*p,-8.6) for p in pill(0,43,150.4,198.4,46,7)],shell)
    chips(pill(0,36,188,226,33,6),0,44,(steel,rubbed,scuff,rim),1.2); chips(pill(0,43,153,201,47,6)[::-1],0,24,(steel,rubbed,scuff),1)
    scratches(-90,-76,-30,140,8,0); scratches(76,90,-30,140,8,0)
    worn(-72,72,60,138,40,(),(dust,scuff,rubbed),-8.4)
    top_ = [frame_() @ Vector((*p,-6.6)) for p in pill(*WELL,7)]
low_edge = [Vector((p.x*1.02,p.y,FLOOR-4)) for p in top_]
for a,b,c,d in zip(low_edge,low_edge[1:]+low_edge[:1],top_[1:]+top_[:1],top_):
    first = len(vertices); vertices.extend((a,b,c,d)); face(range(first,first+4),black,True)
for s in (-1,1):
    with inboard(-s,94.6): # Seen from the footwells.
        for y in (640,590,540):
            cross(s*y,-960,2.6,.4); cross(s*y,-1060,2.6,.4)

with slope(): # Ribbed cone.
    rows, ribs = [], 17
    for i in range(ribs):
        for t,k in ((0,.965),(.16,1),(.72,1),(.9,.965)):
            q = (i+t)/ribs
            r = (27+35*(1-q)**1.65)*k
            rows.append([(2+r*cos(j*tau/56),8-15*q**1.3+r*sin(j*tau/56),-8+97*q) for j in range(56)])
    loft(rows,silver)
    for _ in range(160):
        q, a = dice.random(), dice.gauss(-tau/4,1.2)
        r = 27+35*(1-q)**1.65
        flake((2+(r+.2)*cos(a),8-15*q**1.3+(r+.2)*sin(a),-8+97*q),(cos(a),sin(a),.35),(-sin(a),cos(a),0),dice.uniform(1,7),dice.uniform(.2,.6),dice.choice((rim,steel,bright,dust)))

HEAD = Vector((-14,447,-522)) # Middle of the face of the grip, and where that looks.
LOOK, RISING = Vector((0,-.98,.2)), Vector((0,.2,.98))
CORNERS = [(-58,-8),(-49,10),(-28,26),(4,36.4),(27,35.4),(46,25),(56,11),(57,-4),(51,-20),(33,-28),(9,-29),(-16,-32),(-41,-35),(-54,-24)]
OUTLINE = [tuple(p[:2]) for p in finer([(*p,0) for p in CORNERS*3],4)[14*4:28*4]] # The same through a smooth curve.


def moulding(p):
    """The grip: a body with two flat faces toward the pilot, a flat neck, and the wide head."""
    body = bone(p,(5,425,-729),(8,430,-690),28,31.4)
    for a,b,ra,rb in (((8,430,-690),(7,431,-640),31.4,31),((7,431,-640),(1,431,-600),31,23),((1,431,-600),(-2,435,-560),23,18.6),((-2,435,-560),(-5,480,-528),18.6,21)):
        body = melt(body,bone(p,a,b,ra,rb),6)
    body = melt(body,bone(p,(-18,434,-646),(-10,434,-622),13,9),7)
    q = p-np.array((7,431,-650))
    for n,d in (((-.68,-.733,0),25.6),((.30,-.954,0),26)):
        body = carve(body,q@np.array(n)-d,1.4)
    body = carve(body,(p-np.array((-1,434,-570)))@np.array((.08,-.985,.15))-14.4,1.4)
    body = np.maximum(body,-729-p[:,2])
    q = p-np.array(HEAD)
    w = q@np.array(LOOK)
    d = within(np.stack([q[:,0],q@np.array(RISING)],1),OUTLINE)+np.maximum(0,-w-7)*.42
    return melt(body,carve(carve(d,w,3),-w-36,9),9)


PIVOT = (5,476,-836)
with part('Stick',*PIVOT), local(*(-p for p in PIVOT)):
    ringed = lambda rows, coat, n=36: loft([[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for x,y,z,r in rows],coat)
    ringed([(6,482,-848,24),(6,472,-829,24)],rubber)
    for i in range(4): # Rings of the sleeve,
        x, y, z = 6, 471-i*6.2, -828+i*15
        ringed([(x,y,z,23.4),(x,y-.6,z+1.6,25),(x,y-4.6,z+12,25),(x,y-5.4,z+13.6,23.4)],rubber if i%2 else iron)
    ringed([(5.6,446,-769,24),(5.4,445,-766,27.4),(5.2,442,-757,27.8),(5,441,-754.6,26)],steel) # the polished collar,
    ringed([(5,441,-754.6,25.4),(5,440,-752.4,27.2),(5,436,-741,27.6),(5,435,-738,25.6)],bright)
    ringed([(5,435.4,-738.4,24),(5.4,432,-733.6,26),(6,428,-727,25.6)],caps) # and the foot of the grip.
    for i in range(3):
        a = -tau/4+(i-1)*.9
        with aimed((5+27.5*cos(a),439+27.5*sin(a),-747),(cos(a),sin(a),.3)):
            cross(0,0,2.6,-.4)
    points = sculpt(moulding,(-84,378,-733),(56,506,-478),2.5,grip)
    for k in dice.sample([k for k in range(len(points)) if points[k][1] < 446],80): # Knocks and the shine of gloves.
        n = Vector(slope_of(moulding,points[k][None])[0])
        flake(onto(moulding,points[k],.16),n,(0,.2,1),dice.uniform(.4,2.6),dice.uniform(.2,.7),dice.choice((iron,scuff,iron,rubbed)))
    with aimed(HEAD,LOOK,RISING):
        lip = [(u*.975,v*.965,.5) for u,v in OUTLINE[:33]]
        tube([Vector(p) for p in lip],1.5,grip,8)
        for a,b in (((-49,13),(-31,-33)),((6,34),(17,-27))): # Joints of the three pieces of its face.
            stroke(*a,*b,.32,1.3,shroud)
        turned(-43,-17,[(10,.1),(10,1.6),(8.8,2.4),(8,1)],caps,26); loft([oval(-43,-17,d,r,r,24) for d,r in ((.4,7.8),(4,7.8),(5.6,6.4),(6,3.6))],red)
        # Hat of the trim in its dished ring, and the wide one of the sensors with steps toward its middle.
        turned(-7,-6,[(14,.2),(13.8,2),(12,3),(10,2.4),(9,.6)],caps,32)
        loft([oval(-7,-6,d,r,r,24) for d,r in ((.4,7),(7,6.4),(8,8.6),(12,8),(14,5),(14.6,2.4))],iron); turned(-7,-6,[(5.6,13.8),(4.6,14.8),(3,14.6)],steel,20)
        turned(34,5,[(19,.2),(18.8,2.4),(17.4,3.2),(16.6,1.4)],iron,40)
        for i,r in enumerate((16,13.4,10.6,7.8,5)):
            loft([oval(34,5,d,q,q,32) for d,q in ((1+i*1.5,r),(2.2+i*1.5,r),(2.9+i*1.5,r-.8))],casting if i%2 else iron)
        for u,v,r in ((33,-19.6,2.6),(-9,25,2.2),(18,29,1.8),(-28,-26,2)):
            cross(u,v,r,0,bright if r > 2.4 else steel)
        loft([oval(47,-15.6,d,q,q,16) for d,q in ((0,4.6),(3,4.6),(4.4,3.4),(4.8,1.4))],nickel)
        say(-6,14,'TRIM',2,.3); say(34,27.6,'WPN SEL',1.8,.3)
        for _ in range(60): # Its rim, rubbed.
            i = dice.randrange(0,33)
            a, b = Vector((*OUTLINE[i],0)), Vector((*OUTLINE[i+1],0))
            p = a.lerp(b,dice.random())*.985
            flake((p.x,p.y,2.1),(p.x*.01,p.y*.012,1),b-a,dice.uniform(1,5),dice.uniform(.2,.5),dice.choice((iron,rubbed,steel)))
    with aimed(onto(moulding,(-26,412,-594),-.6),(-.80,-.52,.30),(0,.4,1)): # Castle hat under the thumb, in its pale rim.
        turned(0,0,[(13.4,-6),(13.4,1),(12.2,2.4),(10.6,2.2),(9.6,.4)],casting,32); chips(pill(0,0,25,25,None,5),2.4,14,(steel,bright),1.4)
        loft([oval(0,0,d,r,r,20) for d,r in ((-1,6),(4,5.4))],caps)
        loft([[(u,v,d) for u,v in [(q*k*sin(a),q*k*cos(a)) for q,a in [((13 if i%4 in (0,3) else 7.4),(i-.5)*tau/16+(.12 if i%4 == 0 else -.12 if i%4 == 3 else 0)) for i in range(16)]][::-1]] for d,k in ((3,.94),(3.8,1),(6.8,1),(8.2,.88))],soft,False)
        for i in range(4):
            with local(0,0,0,i*tau/4+tau/8):
                stroke(0,3,0,9,8.56,1,rubbed)
    with aimed((-37,432,-655),(-.75,-.55,.36)):
        turned(0,0,[(5.4,-8),(5.4,2),(4.4,2.6)],caps,18); loft([oval(0,0,d,r,r,16) for d,r in ((0,3.8),(4,3.8),(5,2.4))],red)
    # Rest for the edge of the hand: a thick shelf, polished along its edge, on a dark block.
    rest = [(-38,442,-659),(-33,418,-664),(-22,401,-670),(1,393,-676),(14,395,-677),(14,424,-675),(-8,438,-669)]
    middle = sum((Vector(p) for p in rest),Vector())/len(rest)
    solid([[Vector(p).lerp(middle,k)+Vector((0,0,d)) for p in rest] for d,k in ((-7,.05),(-5.6,0),(-.8,0),(0,.04))],casting)
    for a,b in zip(rest[:4],rest[1:5]):
        a, b = Vector(a).lerp(middle,.02)-Vector((0,0,.5)), Vector(b).lerp(middle,.02)-Vector((0,0,.5))
        tube([a,b],.9,bright,6)
    for _ in range(16):
        p = Vector(rest[dice.randrange(0,4)]).lerp(Vector(rest[dice.randrange(1,4)]),dice.random()).lerp(middle,dice.uniform(.08,.5))
        flake(p+Vector((0,0,.2)),(0,-.1,1),(1,-.8,0),dice.uniform(.8,3.4),dice.uniform(.2,.7),dice.choice((steel,rubbed,iron)))
    solid([[(x+(x+6)*k,y+(y-418)*k,z) for x,y in ((-27,428),(-24,408),(-12,399),(9,396),(16,402),(16,426))] for z,k in ((-672,0),(-706,-.06),(-716,-.2))],soft)
    with aimed((-19,403,-692),(-.55,-.83,0)):
        cross(0,0,2.4,.6); cross(-6,-12,2,.2)
    # Trigger ahead of the neck.
    solid([[(x,y,z) for y,z in ((452,-566),(466,-570),(474,-584),(470,-604),(462,-618),(458,-616),(464,-600),(464,-586),(456,-578))] for x in (-8,3)],caps)
    # Lead that leaves the foot of the grip.
    tube(arc([(24,434,-742),(33,440,-752),(35,452,-774),(33,466,-806),(31,476,-826)],5),2.6,rubber,8)


# --- What nobody can see, and the file --------------------------------------------------------------------------------------------------------------------------
def drop_unseen(reach_=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing; only the stick, which
    leans by a few degrees, loses what it hides itself."""
    places = lambda k: [Vector((0,0,0))]+[Vector((x*k,y*k,z*k)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole, own = set(), set()
    for title,_,first,end in moving:
        (own if title == 'Stick' else whole).update(range(first,end))
    opaque = lambda i: surfaces[i][0] != ink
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
build('Widow side consoles', str(Path(__file__).with_suffix('.glb')), 'Widow', lit=True)

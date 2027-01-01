"""MiG-21bis sides: turquoise walls and consoles with their ranks of guarded switches, the quadrant with its
single throttle, the landing gear corner, the lamp panels beside the instruments, and the centre stick.

Run from repo root in Blender; a path after `--` writes the model there instead of beside this script.
Dimensions are those of tray_kit.py, the shape is that of fishbed_shape.py.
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
import fishbed_shape as shape
from fishbed_shape import ENAMEL, ENAMEL_LIGHT, ENAMEL_DEEP, CHIP, BLACK, RED, YELLOW, ORANGE, FLOOR, PANEL, REAR, wall_x
from tray_craft import *

REAR -= 5 # A little past the rear wall, so that no light shows between them.

tray_kit.PRINTED = True
viper_finish.COATINGS.clear() # The game paints wear of its own: a grey sheet would only weigh.

for coat,rgb in [(shell,ENAMEL),(plate,'303234'),(rail,'3a3d40'),(rim,'6c7274'),(ivory,'8b8f92'),(rubber,'1f2123'),(red,RED),(nickel,'b4b7b8'),(safety,YELLOW),(ink,'e6e6dc')]:
    recolor(coat,rgb)
steel = paint('Brushed steel', '8a8e90', .5, .4)
bright = paint('Machined edges', 'b2b6b7', .5, .34)
tube_ = paint('Brushed steel', 'a2a6a8', .5, .36) # Barrel of the strut.
brass = paint('Brass', '9a7f4e', .45, .45)
shroud = paint('Shroud', '101213', .02, .95, .02)
engraving = paint('Engraving', 'd2d3cb', .0, .6)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
dial_ = paint('Instrument dial', '17181a', .0, .7)
wall_ = paint('Inner wall', ENAMEL, .1, .6)
band_ = paint('Side panels', '48878c', .1, .6) # The long member under the sills, greyer and older.
deep = paint('Inner wall', ENAMEL_DEEP, .1, .62)
mint = paint('Unit frame', ENAMEL_LIGHT, .1, .5) # Caps of the small lamps.
wire = paint('Unit frame', '58a5a6', .1, .5) # Hoops.
pipe = paint('Valve', '5d8198', .1, .5)
black = paint('Powder coat', BLACK, .1, .5)
slate = paint('Powder coat', '3a3b3b', .1, .6)
brown = paint('Bakelite', '3d312a', .04, .55) # Frames of the lamp panels.
caps = paint('Legend caps', '191b1c', .0, .5)
soft = paint('Bakelite', '2a2b2d', .04, .5)
umber = paint('Bakelite', '5a4136', .04, .5) # Brown buttons.
iron = paint('Parkerized', '45474a', .24, .42)
cast = paint('Seat castings', '8b8f91', .35, .45)
bronze = paint('Seat castings', '8b7d66', .4, .45)
cream = paint('Ivory grips', 'd6cfae', .0, .5)
straw = paint('Ivory grips', 'b4a272', .0, .5) # Yellowed sleeves of switches,
maroon = paint('Ivory grips', '6b2a22', .0, .45) # and those in the other two colours.
forest = paint('Ivory grips', '23463c', .0, .5)
cherry = paint('Guards', 'bb2a1f', .1, .4)
scarlet = paint('Guards', 'c8352a', .1, .5)
blue_ = paint('Scale blue', '2456a4', .05, .5)
yellow = paint('Yellow tags', YELLOW, .0, .5)
orange = paint('Orange band', ORANGE, .0, .5)
fuse = paint('Orange band', '8c3f28', .0, .45)
amber_ = paint('Orange band', 'b9762f', .0, .5) # Moulded connector.
tar = paint('Yellow tags', '5a3a16', .0, .8)
teal_ = paint('Arc green', '9cc0a0', .0, .8) # Lines marked on paper.
salmon_ = paint('Scale red', 'd2938a', .0, .8)
rust = paint('Vermilion wheels', '6e2c1f', .05, .42)
white = paint('White keys', 'dedcd0', .0, .5)
sheet_ = paint('White keys', 'd9d5c2', .0, .8) # Paper.
lens = paint('Scale red', 'a62c22', .0, .3)
dull = paint('Scale red', '5a1d18', .0, .3)
window_ = paint('Instrument dial', '14171a', .02, .25) # Glass of the lamp panels.
stain = paint('Brass', '4e4433', .3, .7)
faded = paint('Cockpit enamel', '6aa9a8', .1, .7) # The same turquoise rubbed thin, and under old dirt.
grimy = paint('Cockpit enamel', '376f74', .1, .75)
primer = paint('Primer', CHIP, .06, .7)
olive = paint('Primer', '7d8568', .04, .75)
quilt = paint('Canvas seal', '4a5a3c', .0, .95) # Green cloth behind the openings of the consoles.
hide = paint('Leather', '4a392d', .0, .6)
pitted = paint('Leather', '2c2520', .0, .8)
boot = paint('Leather', '6b4730', .0, .7)
seal_ = paint('Leather', '6f4533', .0, .85) # Edge of the seal below the sill.
twine = paint('Trim', 'a08f66', .0, .9)
cord = paint('Trim', '8d9488', .0, .9)
loom = paint('Braided sleeve', '34373a', .0, .9)


def bulb(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.05,.25,.3)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


GREEN, CRIMSON, AMBER = '5ff08a', 'ff4a34', 'ffb03a'
dice = Random(21)

# --- Shape of both sides; heights are mm below the eyes ---------------------------------------------------------------
EDGE = {-1:(292,655), 1:(292,660)} # Inner edge of the shelf, across and down.
FALL = {-1:20/118, 1:30/118} # How much it rises toward the wall.
BEND = 400 # Ahead of it the walls run in to the instrument panel.
SEAM = 302 # Joint between the older rear half and the front one.


def ahead_(y):
    return max(0,min(1,(y-BEND)/(PANEL-BEND)))


def member(y):
    """Upper and lower edge of the long member, and its distance from the middle."""
    k = max(0,(y-250)/490)
    return 398-20*k, 430-20*k, 376-52*ahead_(y)


def low_x(h, y):
    """Lower wall, from under the member to the shelf."""
    t, k = (h-440)/196, ahead_(y)
    return (396+14*t)*(1-k)+(330+3*t)*k


def in_x(y):
    """Inner edge of the shelf."""
    return 292+24*max(0,min(1.1,(y-440)/300))


def shelf_h(s, x):
    return EDGE[s][1]-(x-EDGE[s][0])*FALL[s]


# --- Frames ------------------------------------------------------------------------------------------------------
# On both sides the first axis runs to the pilot's right hand when they turn to that side: forward on the left,
# aft on the right. So a place y is at -s*y.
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


def normal_(s, yaw=0, pitch=0):
    """Toward the middle, turned aft and up by the given degrees."""
    a, b = radians(yaw), radians(pitch)
    return (-s*cos(a)*cos(b),-sin(a)*cos(b),sin(b))


@contextmanager
def upper(s, y=0, w=0):
    """The leaning wall under the sill, zero at a height of 318 mm."""
    a, b, c = (Vector((s*wall_x(h,q),q,-h)) for h,q in ((318,y),(318,y+40),(390,y)))
    n = (b-a).cross(c-a); n = n if n.x*s < 0 else -n
    with aimed(a,n), local(s*y,0,w):
        yield


@contextmanager
def low(s, w=0):
    """Lower wall behind the bend: along, and up from a height of 636 mm."""
    with aimed((s*low_x(636,0),0,-636),(-s*196,0,-14)), local(0,0,w):
        yield


@contextmanager
def nose(s, w=0):
    """The same wall ahead of the bend, with the same measures."""
    a, b, c = (Vector((s*low_x(h,y),y,-h)) for h,y in ((636,BEND),(636,PANEL),(440,BEND+170)))
    n = (b-a).cross(c-a); n = n if n.x*s < 0 else -n
    with aimed(a,n), local(s*BEND,0,w):
        yield


@contextmanager
def facing(s, y, v, off, yaw=0, pitch=0, x=None):
    """Unit of its own on the lower wall: its middle, how far it stands out, and the way it looks."""
    with aimed((s*((low_x(636-v,y) if x is None else x)-off),y,v-636),normal_(s,yaw,pitch)):
        yield


@contextmanager
def belt(s, y, w=0, yaw=None):
    """On the long member: the first axis keeps the measure along the cockpit, the second starts at its lower edge."""
    h0, h1, x = member(y)
    turn = 0 if y < BEND else 8.7
    with aimed((s*(x+1),y,-h1),normal_(s,turn if yaw is None else yaw,-3)), local(s*y,0,w):
        yield


@contextmanager
def shelf(s, w=0):
    """Top of the console: along, and outward from its inner edge."""
    with local(s*EDGE[s][0],0,-EDGE[s][1],-s*tau/4), local(0,0,0,atan2(FALL[s],1),'X'), local(0,0,w):
        yield


@contextmanager
def inboard(s, y=0):
    """Upright side of a console, seen from the seat; its second axis is the height."""
    turn = atan2(24,300) if y > 440 else 0
    with local(s*in_x(y),y,0,-s*(tau/4)+(-s*turn if y > 440 else 0)), local(0,0,0,tau/4,'X'), local(s*y,0,0):
        yield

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
    coats = coats or (olive,primer,faded,faded,grimy,grimy)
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


def about_x(rows, z, coat, n=36, cut=0):
    """Body turned about a level axis at a height, from (place along it, radius)."""
    solid([[(x,q*cos(i*tau/n)*(1-(cut if i%2 else 0)),z+q*sin(i*tau/n)*(1-(cut if i%2 else 0))) for i in range(n)] for x,q in rows],coat,not cut)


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


def hoop_(x, y, long=27, h=19, z=3, coat=None, turn=0):
    """Wire guard that stands beside a switch, on two small feet."""
    coat = wire if coat is None else coat
    with local(x,y,z,turn):
        tube(bent([(0,-long/2,-1),(0,-long/2,h),(0,long/2,h),(0,long/2,-1)],11,5),1.55,coat,8)
        for v in (-long/2,long/2):
            turned(0,v,[(3.1,0),(2.9,.9),(1.7,1.2)],coat,10)
        for _ in range(3): # Worn bright where hands brush over it.
            q = dice.uniform(-long/2+8,long/2-8)
            flake((dice.uniform(-.4,.4),q,h+1.5),(0,0,1),(0,1,0),dice.uniform(1,5),.5,dice.choice((primer,bright)))


def switch_(x, y, coat=None, lean=-1, live=None, z=3, side=0, k=1, slot=True, tip_=None):
    """Steel switch in an oval slot, a coloured sleeve on it with a pale end."""
    coat = straw if coat is None else coat
    if slot:
        lay = lambda w, h, d: [(*p,z+d) for p in pill(x,y,w*k,h*k,None,4)]
        rows_([lay(12,20,.0),lay(11.4,19.4,.5),lay(9.4,17.4,.5),lay(9,17,.05)],shell)
        plank(lay(9.2,17.2,.1),shroud)
    turned(x,y,[(5.4*k,z+.1),(5.4*k,z+1.6),(4.6*k,z+2.2),(3.4*k,z+1.9),(2.6*k,z+.6)],nickel,14)
    def lever_():
        loft([oval(0,0,h*k,q*k,q*k,10) for h,q in ((-1,2),(2.4,2.1),(3.4,1.5),(6.4,1.5),(8.4,2.2),(10.6,2.3))],bright)
        loft([oval(0,0,h*k,q*k,q*k,12) for h,q in ((10,2.3),(10.6,2.7),(25,3),(25.8,2.7))],coat)
        loft([oval(0,0,h*k,q*k,q*k,10) for h,q in ((25.4,2.2),(27,2.1),(27.8,1.2))],white if tip_ is None else tip_)
    if live:
        with part('Switch '+live,x,y,z+1):
            lever_()
    else:
        with local(x,y,z+1), local(0,0,0,-lean*.29,'X'), local(0,0,0,side*.34,'Y'):
            lever_()


def cap_(x, y, r=7, z=3, h=4.4, coat=None):
    """Turquoise cap of a small lamp: a ridged button in a dark ring."""
    coat = mint if coat is None else coat
    turned(x,y,[(r+1.8,z+.1),(r+1.5,z+1.3),(r+.2,z+1.5)],shroud,18)
    n = 32
    rows = [[(x+r*q*(1-c*(i%2))*cos(i*tau/n),y+r*q*(1-c*(i%2))*sin(i*tau/n),z+d) for i in range(n)] for d,q,c in ((0,1,.05),(h-.7,1,.05),(h,.92,0))]
    loft(rows,coat)
    turned(x,y,[(r*.62,z+h+.05),(r*.56,z+h+.5),(r*.48,z+h+.05)],coat,18)
    turned(x,y,[(r*.28,z+h+.05),(r*.2,z+h+.35),(r*.1,z+h+.4)],coat,10)
    for _ in range(3):
        a = dice.uniform(0,tau)
        flake((x+r*.94*cos(a),y+r*.94*sin(a),z+h),(cos(a),sin(a),1.4),(-sin(a),cos(a),0),dice.uniform(.6,2),.35,primer)


def barrel_(x, y, r=6, z=3, h=14, coat=None):
    """Taller lamp: a smooth sleeve with a slotted end."""
    coat = mint if coat is None else coat
    turned(x,y,[(r+2.6,z+.1),(r+2.4,z+2),(r+.3,z+2.4)],coat,18)
    loft([oval(x,y,z+d,q,q,20) for d,q in ((0,r),(h*.6,r),(h*.62,r*.93),(h*.66,r*.93),(h*.68,r),(h-.8,r),(h,r*.86))],coat)
    stroke(x-r*.5,y-r*.2,x+r*.5,y+r*.2,z+h+.12,.9,shroud)
    for _ in range(4):
        a = dice.uniform(0,tau)
        flake((x+r*.95*cos(a),y+r*.95*sin(a),z+h-.3),(cos(a),sin(a),1),(-sin(a),cos(a),0),dice.uniform(.6,2.4),.4,primer)


def label(x, y, title, size=1.9, turn=0, z=3, w=None, h=None, coat=None, mat=ink, r=None):
    """White words on a small black plate with round ends."""
    lines = title.split('\n')
    size *= 1.24
    w = max(map(len,lines))*size*.94+2.6 if w is None else w
    h = len(lines)*size*1.69+.9 if h is None else h
    with local(x,y,0,turn):
        r = min(1.6,h/2) if r is None else r
        loft([[(*p,z+d) for p in pill(0,0,w-e,h-e,r,2)] for d,e in ((0,0),(.5,0),(.75,.5))],caps if coat is None else coat,False)
        for _ in range(2):
            u = dice.choice((-1,1))*(w/2-.5)
            flake((u,dice.uniform(-h/2+.8,h/2-.8),z+.75),(0,0,1),(0,1,0),dice.uniform(.5,1.4),.3,dice.choice((rim,primer)))
        say(0,0,title,size,z+.95,mat)


def note(x, y, w, h, title, size=1.9, z=3, coat=None, mat=ink, cut=4, holds=None):
    """Larger plate with cut corners and a rivet in each."""
    a, b = w/2, h/2
    pts = [(-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut)]
    with local(x,y,0):
        loft([[(*p,z) for p in pts],[(*p,z+.9) for p in pts]],caps if coat is None else coat,False)
        chips(pts,z+.9,max(6,round(w/6)),(primer,rim,stain),.8)
        for u,v in [(i*(a-3.2),j*(b-3.2)) for i in (-1,1) for j in (-1,1)] if holds is None else holds:
            rivet(u,v,z+.9,1.3,steel,.7,8)
        say(0,0,title,size,z+1.1,mat)


def arc_tag(x, y, title, r, middle, size=1.9, wide=None, z=3, thick=5.4, inward=False, coat=None):
    """Words on a curved plate round a knob; the middle is an angle clockwise from the top."""
    half = (degrees_(len(title)*size*1.12/r)/2+4) if wide is None else wide/2
    n = max(3,round(half/6))
    a = [radians(middle-half+half*2*i/n) for i in range(n+1)]
    pts = [((r-thick/2)*sin(t),(r-thick/2)*cos(t)) for t in a]+[((r+thick/2)*sin(t),(r+thick/2)*cos(t)) for t in a[::-1]]
    for i in range(n):
        p, q = a[i], a[i+1]
        plank([(x+d*sin(t),y+d*cos(t),z+.6) for d,t in ((r+thick/2,p),(r-thick/2,p),(r-thick/2,q),(r+thick/2,q))],caps if coat is None else coat)
    ring_say(x,y,title,r,middle,size,z+.85,inward)


def degrees_(a):
    return a*360/tau


def milled(x, y, r=8, tall=14, angle=0, z=3, coat=None, flutes=18, line=True):
    """Black knob with deep flutes."""
    turned(x,y,[(r+2,z+.1),(r+1.8,z+1.2),(r+.5,z+1.4)],shroud,20)
    with local(x,y,z,-radians(angle)):
        n = flutes*4
        star = [1-.12*max(0,cos(flutes*i*tau/n))**2 for i in range(n)]
        loft([[(r*k*(q if c else 1)*cos(i*tau/n),r*k*(q if c else 1)*sin(i*tau/n),d) for i,q in enumerate(star)] for d,k,c in ((.5,1.1,0),(2.4,1.1,0),(2.6,1,1),(tall-1.2,.95,1),(tall,.84,0))],soft if coat is None else coat)
        turned(0,0,[(r*.7,tall+.05),(r*.64,tall+.5),(r*.56,tall+.1)],iron,18)
        if line:
            stroke(0,r*.1,0,r*.8,tall+.55,1,ink)


def sign_red(x, y, w, h, z=3):
    """Red field painted round a switch for emergencies."""
    lay = lambda a, b: [(*p,z+.18) for p in pill(x,y,a,b,1.6,2)]
    rows_([lay(w,h),lay(w-4.4,h-4.4)],cherry)


def hole(x, y, w, h, r=2, z=3, edge=2.4, coat=None, fill=None, rise=.9):
    """Opening in a plate: its raised edge, and the dark inside."""
    lay = lambda a, b, q, d: [(*p,z+d) for p in pill(x,y,a,b,max(.3,q),3)]
    rows_([lay(w+edge*2,h+edge*2,r+edge,0),lay(w+edge*2-.8,h+edge*2-.8,r+edge-.4,rise),lay(w+.6,h+.6,r+.3,rise),lay(w,h,r,.15)],wall_ if coat is None else coat)
    plank(lay(w,h,r,.15),shroud if fill is None else fill)


def shaded(body_, spread, back=10):
    """Small lamp: a ribbed barrel along the third axis, its light kept in by a folded leaf of sheet."""
    n = 28
    lay = lambda q, h, cut=0: [(q*(1-cut*(i%2))*cos(i*tau/n),q*(1-cut*(i%2))*sin(i*tau/n),h) for i in range(n)]
    loft([lay(3.4,-back),lay(5,-back+1),lay(5.4,-4),lay(8.6,-3),lay(9,-1)],body_)
    loft([lay(9.8,-1,.07),lay(9.8,5,.07),lay(9,5.6)],body_)
    loft([lay(8,5.4),lay(8,8),lay(10.6,8.6),lay(10.6,11),lay(9.4,11.6),lay(9.4,17),lay(10.4,17.6),lay(10.4,20),lay(9,20.4)],body_)
    disk(0,0,20.7,7.6,.4,lens,18)
    with local(0,0,0,spread):
        for s_ in (-1,1): # Like an open book over the glass.
            a, b = Vector((0,15.5,0)), Vector((s_*23,-6,0))
            out = Vector((s_*.68,.73,0))
            pts = [q+Vector((0,0,d)) for q,d in ((a,6),(b,11),(b,47),(a,50))]
            solid([pts,[p+out*1.1 for p in pts]],body_,False)
            for k in range(26):
                e, f_ = dice.random(), dice.choice((6,50,6+44*dice.random()))
                q = a.lerp(b,.04+.92*e)+Vector((0,0,max(7+5*e,min(49-3*e,f_))))
                flake(q+out*1.14,out,b-a,dice.uniform(.5,2.4),dice.uniform(.2,.5),dice.choice((primer,primer,bright,faded)))
        box(0,13.4,19,7,6,11,body_,1)


def scuff(x, y, a, b, z=.28):
    """Ragged strip where an edge has lost its paint: primer, and bare metal within."""
    n = max(4,round(a/1.6))
    for coat,k,d in ((faded,1.35,0),(primer,1,.05),(bright,.5,.1)):
        if coat == bright and (b < .8 or dice.random() < .4):
            continue
        up = [(x-a*k+2*a*k*i/n,y+b*k*dice.uniform(.3,1.3)*(sin(tau/2*(i+.2)/(n+.4))**.5),z+d) for i in range(n+1)]
        down_ = [(u,y-b*k*dice.uniform(.3,1.3)*(sin(tau/2*(i+.2)/(n+.4))**.5),z+d) for i,(u,_,_) in enumerate(up)]
        for i in range(n):
            plank([down_[i],down_[i+1],up[i+1],up[i]],coat)


# --- Structure ---------------------------------------------------------------------------------------------------------
STEPS = [REAR,-300,-160,-20,120,250,325,BEND,440,490,540,590,640,690,PANEL]


def sheet_over(s, rows, coat, smooth=False):
    """Skin through points given as functions of the distance ahead."""
    for a,b in zip(STEPS,STEPS[1:]):
        for p,q in zip(rows,rows[1:]):
            (x0,h0),(x1,h1),(x2,h2),(x3,h3) = p(a), q(a), q(b), p(b)
            first = len(vertices)
            vertices.extend(Vector((s*x,y,-h)) for x,y,h in ((x0,a,h0),(x1,a,h1),(x2,b,h2),(x3,b,h3)))
            ids = [first,first+1,first+2,first+3]
            face(ids if s < 0 else ids[::-1],coat,smooth)


for s in (-1,1):
    f = lambda y: -s*y
    # From the sill down: ledge, groove of the seal, sheet, the long member, its shadow, the lower wall, the shelf.
    sheet_over(s,[lambda y: (350-24*ahead_(y),316),lambda y: (wall_x(318,y)+10,316)],shroud)
    sheet_over(s,[lambda y: (wall_x(318,y)+10,316),lambda y: (wall_x(330,y)+10,346)],shroud)
    sheet_over(s,[lambda y: (wall_x(330,y)+10,346),lambda y: (wall_x(345,y),345),lambda y: (wall_x(member(y)[0],y),member(y)[0]-1)],wall_)
    sheet_over(s,[lambda y: (wall_x(318,y),316),lambda y: (wall_x(334,y),334)],wall_)
    sheet_over(s,[lambda y: (wall_x(334,y),334),lambda y: (wall_x(334,y)+10,334)],shroud)
    sheet_over(s,[lambda y: (wall_x(member(y)[0],y)+1,member(y)[0]-1.4),lambda y: (member(y)[2]+2.4,member(y)[0]),lambda y: (member(y)[2],member(y)[0]+2.4),
        lambda y: (member(y)[2]+1,member(y)[1]-2.4),lambda y: (member(y)[2]+3,member(y)[1])],band_)
    sheet_over(s,[lambda y: (member(y)[2]+3,member(y)[1]),lambda y: (low_x(member(y)[1],y)+2,member(y)[1]+1)],shroud)
    sheet_over(s,[lambda y: (low_x(member(y)[1],y),member(y)[1]),lambda y: (low_x(shelf_h(s,low_x(636,y)),y),shelf_h(s,low_x(636,y)))],wall_)
    top = lambda d: (lambda y: (in_x(y)+d,shelf_h(s,in_x(y)+d)))
    sheet_over(s,[lambda y: (low_x(636,y)+.6,shelf_h(s,low_x(636,y))),top(7)],wall_)
    drop = EDGE[s][1]
    sheet_over(s,[top(7),lambda y: (in_x(y)+2.6,shelf_h(s,in_x(y)+2.6)+.5),lambda y: (in_x(y)+.4,shelf_h(s,in_x(y))+2.6),lambda y: (in_x(y),shelf_h(s,in_x(y))+6)],wall_,True)
    sheet_over(s,[lambda y: (in_x(y),shelf_h(s,in_x(y))+6),lambda y: (in_x(y),FLOOR+2)],deep)
    # Ahead of the panel the side goes on into the foot well; a flange closes the gap beside the panel.
    quad([(s*in_x(PANEL),PANEL,-drop+2),(s*in_x(PANEL),PANEL,-FLOOR-2),(s*in_x(772),772,-FLOOR-2),(s*in_x(772),772,-drop+2)],deep,(-s,0,0))
    quad([(s*322,PANEL+1,-286),(s*352,PANEL+1,-286),(s*352,PANEL+1,-664),(s*322,PANEL+1,-664)],wall_,(0,-1,0))
    quad([(s*324,PANEL-3,-290),(s*324,PANEL+2,-290),(s*324,PANEL+2,-650),(s*324,PANEL-3,-650)],wall_,(-s,0,0))
    quad([(s*324,PANEL-3,-290),(s*337,PANEL-3,-290),(s*337,PANEL-3,-650),(s*324,PANEL-3,-650)],wall_,(0,-1,0))

    # Upper wall: torn edge of the seal under the sill, wide round heads, chips.
    with upper(s):
        for i in range(150):
            u = dice.uniform(-BEND+4,-REAR-4) if s > 0 else dice.uniform(REAR+4,BEND-4)
            a, b = dice.uniform(8,34), dice.uniform(1,4.4)
            plank([(u-a,-16.2,.2),(u-a*.4,-16.6-b*.6,.5),(u+a*.3,-16.4-b,.4),(u+a,-16.3,.2),(u+a*.6,-15.8,.3)],seal_ if i%3 else stain)
        span = sorted((f(REAR+6),f(BEND-4)))
        worn(*span,-78,-20,260,[(f(330),-22,60,2,5),(f(150),-24,70,2,5),(f(60),-60,40,8,2)],(primer,primer,faded,faded,grimy,olive))
        scratches(*span,-76,-20,46,.1,(primer,faded,rim),5)
        for y in (-340,-210,-80,40,196,290,388):
            turned(f(y),-34+(y%7)*.6,[(8.2,0),(7.8,1.8),(5.6,3.6),(2.6,4.3),(.1,4.5)],cast if y%4 else band_,20)
            stroke(f(y)-4.4,-34+(y%7)*.6-1,f(y)+4.4,-34+(y%7)*.6+1,4.35,1.1,shroud)
        for y in (-270,-20,246): # Blocks that carry the seal across.
            block(f(y)-13,f(y)+13,-30,-10,-8,1.6,wall_,2)
            slotted(f(y),-20,4,1.6,cast,False)
    for y in (452,508,560,622,700):
        with aimed((s*wall_x(356,y),y,-356),normal_(s,11,-8)):
            turned(0,0,[(7.4,0),(7,1.8),(5,3.4),(2.4,4),(.1,4.2)],cast if y%5 else band_,18)

    # The long member: pairs of heads, close where a plate doubles it, and bare metal along its edges.
    for y in range(-420,400,30):
        with belt(s,y):
            for v in (7,24):
                rivet(f(y)+(v%5),v,0,2.7,band_,1.3,8)
    for y in range(415,735,24):
        with belt(s,y):
            rivet(f(y),8,0,2.5,band_,1.2,8); rivet(f(y)+9,23,0,2.5,band_,1.2,8)
    with belt(s,0):
        span = sorted((f(REAR+6),f(BEND-3)))
        worn(*span,1,31,300,[(f(y),v,60,1.4,6) for y in (-200,-40,100,210,340) for v in (30.6,1.4)],(primer,primer,bright,faded,grimy,steel))
        scratches(*span,2,30,40,.1,(primer,rim),5)
    for i in range(120):
        y = dice.uniform(BEND,PANEL-8)
        with belt(s,y):
            flake((f(y),dice.choice((31.4,.8,dice.uniform(2,30))),.3),(0,0,1),(1,0,0),dice.uniform(.6,5),dice.uniform(.3,1),dice.choice((primer,primer,bright,grimy)))

    # Lower wall: dirt and chips where nothing covers it, seams, screws.
    with low(s):
        span = sorted((f(REAR+6),f(BEND)))
        worn(*span,2,196,520,[(f(y),v,40,12,4) for y,v in ((-200,20),(-60,120),(120,10),(290,60),(20,170))],(primer,faded,faded,grimy,grimy,olive))
        scratches(*span,4,194,90,.1,(primer,rim,faded),5)
    with nose(s):
        span = sorted((f(BEND),f(PANEL-6)))
        worn(*span,2,196,300,coats=(primer,primer,faded,grimy,grimy,olive)); scratches(*span,4,194,50,.1,(primer,rim),4)

    # Shelf: bare along its rounded edge, where sleeves and boots rub.
    with shelf(s):
        span = sorted((f(REAR+4),f(440)))
        worn(*span,4,116,760,[(f(y),6,50,3,9) for y in (-260,-120,20,150,240,330,420)],(primer,primer,faded,bright,grimy,olive),z=.25)
        scratches(*span,4,114,90,.1,(primer,rim,faded),5)
        for _ in range(210):
            y = dice.gauss(dice.choice((330,250,180,60,-60,-200)),44) if dice.random() < .7 else dice.uniform(REAR,436)
            if not REAR < y < 436:
                continue
            scuff(f(y),2.6+dice.gauss(0,1.1),dice.uniform(2,16),dice.uniform(.3,1.5))
    for _ in range(160):
        y = dice.uniform(440,PANEL-6)
        d = dice.uniform(1,5)
        x = in_x(y)+d
        flake((s*x,y,-shelf_h(s,x)+.2),(-s*.3,0,1),(s*.08,1,0),dice.uniform(1,8),dice.uniform(.4,1.6),dice.choice((primer,bright,primer,steel)))

    # Side toward the seat: ribs with double rows of rivets, openings with green quilted cloth behind, wear of boots.
    FOOT_ = -FLOOR-2
    with inboard(s):
        for y in (-400,-300,-190,-80,20,120,214,306,400):
            slab(ccw(pill(f(y),-776,26,212,3,2)),deep,2.2,2.2)
            for i in range(12):
                for a in (-8,8):
                    rivet(f(y)+a,-682-i*17,2.2,2,deep if (i+y)%5 else primer,.9)
        for y0,y1 in ((-286,-206),(-64,4),(138,198),(324,384)): # Openings.
            x, w = f((y0+y1)/2), y1-y0
            hole(x,-770,w-12,100,9,0,6,deep,quilt,2.4)
            for k in range(int(w/15)):
                stroke(x-w/2+13+k*15,-725,x-w/2+13+k*15,-815,.5,.8,olive)
            for a in (-1,1):
                for b in range(4):
                    rivet(x+a*(w/2-3),-726-b*29,2.4,1.5,deep,.8)
        span = sorted((f(REAR+4),f(438)))
        worn(*span,FOOT_+6,-668,620,[(f(y),-690,60,12,6) for y in (360,240,100,-40)]+[(f(380),-860,40,20,8)],(primer,faded,faded,grimy,grimy,olive,rim))
        scratches(*span,-880,-670,70,.1,(primer,rim,olive),5)
        tube(arc([(f(430),-846,5),(f(210),-850,6),(f(-100),-846,5),(f(-420),-850,6)],6),4,pipe,8)
        for y in (380,260,90,-60,-250):
            box(f(y),-848,11.4,10,18,3,steel,1); cross(f(y),-836,1.8,11.4)
    with inboard(s,540):
        for y in (462,540,620,700):
            slab(ccw(pill(f(y),-776,22,212,3,2)),deep,2.2,2.2)
            for i in range(12):
                for a in (-6.6,6.6):
                    rivet(f(y)+a,-682-i*17,2.2,2,deep if (i+y)%4 else primer,.9)
        for y0,y1 in ((480,526),(560,606),(640,686)):
            x, w = f((y0+y1)/2), y1-y0
            hole(x,-770,w-10,108,8,0,5,deep,quilt,2.4)
            for k in range(3):
                stroke(x-w/2+12+k*11,-722,x-w/2+12+k*11,-818,.5,.7,olive)
        span = sorted((f(442),f(PANEL-2)))
        worn(*span,FOOT_+6,-668,300,[(f(600),-850,50,24,8)],(primer,faded,faded,grimy,grimy,olive,rim))

# --- Left: under the sill ------------------------------------------------------------------------------------------------
with upper(-1):
    # Card of the maps: two tables and a warning, its lower half behind the pipe.
    with local(352,-46,3.2), local(0,0,0,.02):
        loft([[(*p,h) for p in pill(0,0,74,76,1,1)] for h in (0,.5)],sheet_,False)
        for x,w,n in ((-17,34,13),(20,30,7)):
            say(x,34,'КАНАЛ  ЧАСТОТА  ПОЗЫВ',.95,.7,caps)
            for i in range(n+1):
                stroke(x-w/2,31-i*4,x+w/2,31-i*4,.62,.22,caps)
            for a in (0,.24,.62,1):
                stroke(x-w/2+w*a,31,x-w/2+w*a,31-n*4,.62,.22,caps)
            for i in range(n):
                say(x-w*.38,29-i*4,'%02d'%(i+1),1.2,.7,caps); say(x-w*.07,29-i*4,'%d.%d'%(118+(i*37)%19,(i*25)%100),1.2,.7,caps)
                say(x+w*.31,29-i*4,('ЗАРЯ','ВЫМПЕЛ','БЕРЕЗА','ТАЙГА','РУБИН','КЕДР','ГРАНИТ')[i%7],1.1,.7,caps)
        say(20,-7,'ВНИМАНИЕ!\nПРОВЕРИТЬ ПЕРЕД\nВЫЛЕТОМ',1.5,.7,caps)
        for _ in range(26):
            patch(dice.uniform(-34,34),dice.uniform(-36,36),.56,dice.uniform(.5,3),dice.uniform(.3,1.4),twine,7)
    for u,v in ((322,-16),(384,-16)):
        slotted(u,v,2.6,3.9,steel,False)
    # Small triangular bracket of the seal and the plate above it.
    slab(ccw([(278,-20),(312,-20),(296,-66),(288,-66)]),wall_,2.4,2.4); rivet(290,-26,2.4,2.4,wall_); rivet(300,-26,2.4,2.4,wall_); rivet(292,-58,2.4,2.4,wall_)

# The long rod of the hood: blue in its rear part, black ahead of the brass sleeve, in two clamps.
RUN = [(-353,-418,-349),(-352,-250,-348),(-351,0,-346),(-350,200,-344),(-349,330,-342)]
tube(RUN,5.4,pipe,20)
tube([(-349,330,-343),(-345,400,-341),(-333,486,-338)],5,soft,20)
for a,b,r,coat in ((322,327,6.6,brass),(327,333,7.6,brass),(333,338,6.4,straw),(338,342,7.2,brass),(342,351,6.1,straw)):
    rod((-349,a,-343),(-348.8,b,-343),r,coat,20)
for y,x in ((-120,-351.4),(150,-350.4)):
    rod((x,y-5,-346),(x,y+5,-346),7.2,steel,20)
    with aimed((x-12,y,-346),(1,0,0)):
        block(-8,8,-12,12,-9,0,steel,2); slotted(0,8.4,2.4,0,steel,False); slotted(0,-8.4,2.4,0,steel,False)
for _ in range(100): # Paint gone where the hand slides.
    y, a = dice.uniform(-400,318) if dice.random() < .4 else dice.gauss(230,50), dice.uniform(-.5,2)
    if y < 320:
        n = Vector((cos(a),0,sin(a)))
        flake(Vector((-349-(330-y)*.0055,y,-342-(330-y)*.0098))+n*5.45,n,(0,1,0),dice.uniform(.6,7),dice.uniform(.3,1),dice.choice((steel,primer,rim,bright)))
with aimed((-334,478,-338),normal_(-1,12,0)): # Its front bearing, a pressed ear on the wall.
    solid([[(u,v,h) for u,v in rounded([(-16,-15),(18,-9),(30,12),(-14,12)],6,3)] for h in (-14,-4)],wall_,False)
    solid([[(u,v,h) for u,v in rounded([(-9,-9),(12,-9),(16,9),(-8,9)],5,3)] for h in (-4,6,8)],wall_,False)
    for u,v in ((-11,7),(22,7),(16,-5)):
        rivet(u,v,-4,2,wall_)
with aimed((-340,548,-372),normal_(-1,14,4)): # Box of the hood lock with its window.
    solid([[(u,v,h) for u,v in rounded([(-26*k,-24*k),(22*k,-20*k),(26*k,20*k),(-24*k,24*k)],5,3)] for h,k in ((-16,1),(12,1),(17,.94),(19,.86))],wall_,False)
    hole(0,2,26,17,4,19,5,wall_,deep,1.4)
    for u,v in ((-18,-16),(17,-13),(-17,17),(18,15)):
        slotted(u,v,2.2,19.4,steel,False)
    worn(-24,24,-20,22,40,z=20.4,allowed=lambda u,v: abs(u) > 15 or abs(v-2) > 10)
with aimed((-316,668,-350),normal_(-1,30,12)): # Red placard of the hood at the front.
    loft([[(*p,h) for p in pill(0,0,82,52,2,2)] for h in (-1,0,.5)],cherry,False)
    lined(pill(0,0,78,48,2,2),.72,.4)
    say(0,1,'ФОНАРЬ\nОТКР. ←→ ЗАКР.\nНЕГЕРМ. ←→ ГЕРМ.\nВЗЛЕТ РАЗРЕШЕН ТОЛЬКО\nПРИ ЗАКРЫТЫХ ЗАМКАХ,\nРУЧКИ В ПЕРЕДНЕМ\nПОЛОЖЕНИИ, КРАСНЫЕ\nЛАМПЫ НЕ ГОРЯТ',1.9,.8)
    for u in (-37,37):
        for v in (-22,22):
            rivet(u,v,.5,1.6,steel)
    for _ in range(40):
        flake((dice.choice((dice.uniform(-40,40),dice.choice((-40,40)))),dice.choice((-25,25,dice.uniform(-24,24))),.7),(0,0,1),(1,0,0),dice.uniform(.5,2.4),dice.uniform(.3,.9),dice.choice((primer,rust)))
tube(arc([(-337,700,-320),(-330,694,-346),(-331,690,-372),(-336,672,-388)],8),1.1,rubber,7) # Lead of the lamp that hangs beside it.
rod((-337,700,-322),(-337,700,-336),3.2,steel,12)

# --- Left: on the long member ----------------------------------------------------------------------------------------------
with belt(-1,0): # Doubling plate with its field of round heads, and the bulge over the suit hose.
    slab(ccw(pill(282,16,146,30,3,2)),band_,1.6,1.6); chips(ccw(pill(282,16,145,29,3,2)),1.6,60,(primer,bright),1.2)
    for i in range(18):
        u, v = 216+i*7.9, (6,15,25)[i%3]+dice.uniform(-.8,.8)
        turned(u,v,[(4,1.6),(3.7,2.7),(2.4,3.6),(.1,3.9)],cast if i%5 else band_,10)
    turned(300,24,[(4.4,1.5),(4.4,1.9),(3.6,1.9)],iron,14); disk(300,24,1.9,3.8,.3,shroud,14)
rows = [] # The bulge over the hose: the lower lip of the member swells and curls in.
for i in range(25):
    k = i/24
    b, y = min(1,sin(k*tau/2)*1.5)**.8, 242+k*74
    rows.append([(-(member(y)[2]-16*b*c),y,-h) for c,h in ((0,417),(.3,418),(.62,421),(.88,426),(1,432),(.97,437),(.8,441),(.5,443),(0,444))])
first = len(vertices)
vertices.extend(Vector(p) for row in rows for p in row)
for i in range(24):
    for j in range(8):
        a = first+i*9+j
        face((a,a+9,a+10,a+1)[::-1],band_,True)
for _ in range(60):
    i = dice.randrange(3,21)
    p = Vector(rows[i][dice.choice((3,4,4,5))])
    flake(p+Vector((.4,dice.uniform(-2,2),0)),(1,0,.1),(0,1,0),dice.uniform(.8,5),dice.uniform(.4,1.4),dice.choice((primer,bright,steel,primer)))
with aimed((-371,332,-421),normal_(-1,10,8)): # Knob of the ventilation, brown and fluted.
    turned(0,0,[(11.4,-8),(11.4,0),(10.4,1.6),(8,1.8)],pipe,28); milled(0,0,8.4,12,20,1.4,rust,12,False)
    ring_say(0,0,'ОТКР ЗАКР',5.6,0,1.3,15.4)
for y in (452,): # Foot of the lamp, a triangular plate.
    with belt(-1,y):
        slab(ccw([(418,24),(470,28),(470,8),(452,4),(424,10)]),band_,2.4,2.4); chips(ccw([(418,24),(470,28),(470,8),(452,4),(424,10)]),2.4,22,(primer,bright),1.1)
        for u,v in ((424,19),(464,23),(464,11),(444,20)):
            bolt(u,v,2.4,2.2)
rod((-362,450,-412),(-346,452,-417),3.6,steel,14)
with local(-341,453,-419):
    loft([oval(0,0,7*sin(a),max(.3,7*cos(a)),max(.3,7*cos(a)),18) for a in [radians(-86+i*17.2) for i in range(11)]],mint)
with aimed((-334,453,-424),(.62,-.42,-.66)):
    shaded(mint,2.5)
bundle([(-341,458,-414),(-352,474,-408),(-364,486,-404),(-372,492,-402)],4,1.1,[twine,loom],3)

# Locks of the hood: a toothed sector in its opening and two levers with red grips.
with belt(-1,606):
    hole(604,17,58,20,8,0,3,band_)
with local(-356,606,-412), local(0,0,0,tau/4,'Y'):
    n = 48
    loft([[(q*(1-.05*(i%2))*cos(i*tau/n),q*(1-.05*(i%2))*sin(i*tau/n),h) for i in range(n)] for h,q in ((0,25),(4,25))],iron,False)
    loft([oval(0,0,h,q,q,20) for h,q in ((4,10),(12,10),(13,8))],steel)
for y,way,coat in ((592,(.56,-.34,-.44),rust),(614,(.5,-.50,-.62),cherry)):
    a = Vector((-344,y,-412))
    w = Vector(way).normalized()
    with aimed(a,w,(1,0,.6)):
        loft([[(u,v,h) for u,v in pill(0,0,p,q,1.4,2)] for h,p,q in ((-10,11,4),(14,10,4),(20,9,4))],mint,False)
        loft([[(u,v,h) for u,v in pill(0,0,p,q,min(p,q)*.48,4)] for h,p,q in ((17,14,11),(19,17,14),(28,18.6,15.4),(38,17.6,14.6),(42,14,11),(43.4,9,7))],coat)
        for _ in range(16):
            t = dice.uniform(0,tau)
            flake((8.9*cos(t),7.4*sin(t),dice.uniform(22,38)),(cos(t),sin(t)*1.2,0),(0,0,1),dice.uniform(.6,2.6),.5,dice.choice((primer,scarlet,rust)))
        with aimed((0,-7.8,28),(0,-1,0),(0,0,-1)):
            turned(0,0,[(2.6,0),(2.4,.9),(1,1.1)],steel,12)
with belt(-1,650): # Little box with the lamp of the hood.
    block(634,672,3,28,0,13,band_,2.4,1.4); chips(pill(653,15.5,36,23,2,2),13,18,(primer,bright),1.1)
    block(641,661,8,22,12.8,15,mint,2); loft([oval(667,24,h,q,q,16) for h,q in ((13,3.6),(17,3.6),(18.4,2))],bulb('CANOPY',CRIMSON,'5a1c18'))
    label(650,-6,'ФОНАРЬ ЗАКРЫТ',1.5,z=1)

# --- Left: rear half of the wall ------------------------------------------------------------------------------------------
with low(-1):
    unit(-296,299,2,190,[(-288,182),(-288,10),(-150,182),(-150,10),(-20,182),(-20,10),(96,182),(184,10),(292,182),(292,10),(120,96),(168,182)],2.4,wall_,110,4,kind=lambda u,v,z=3: slotted(u,v,3.6,z,cast))
    worn(-290,296,6,186,200,[(200,60,40,16,4),(60,120,30,20,3)],(primer,faded,grimy,grimy,olive),z=2.6)
    scratches(-280,296,8,184,70,2.5,(primer,rim,faded),5)
    note(54,146,58,20,'КРОНШТЕЙН\nКП-52М',2.5,2.4)
    note(112,64,136,25,'ВНИМАНИЕ!  ПРЕДОХРАНИТЕЛЬНЫЙ КЛАПАН АД-6Е\nУСТАНОВИТЬ НА  «МАКС» ДЛЯ ВКК-6М, ВКК-4П\n«МИН» ДЛЯ ВКК-3М, ВКК-2М, ППК-1У',1.9,2.4)
    note(112,38,118,20,'КНОПКУ ПРОВЕРКИ ПОДАЧИ КИСЛОРОДА\nНАЖИМАТЬ ТОЛЬКО С ПРИСОЕДИНЕННЫМ\nПРИБОРОМ КП-52М',1.6,2.4)
    note(118,18,88,13,'ПРИ ПОЛЬЗОВАНИИ ГШ-6 УСИЛИТЕЛЬ УК-2М\nПОСТАВИТЬ В ПОЛОЖЕНИЯ КМ И Л',1.35,2.4)
    # Valve of the suit in its slot, with the yoke over it.
    hole(172,122,86,8.4,1,2.4,2)
    block(146,172,110,134,2.4,8,deep,2.4); chips(pill(159,122,24,22,2,2),8,14,(primer,bright),1)
    for u in (154,164):
        block(u-2,u+2,113,128,7.8,8.3,shroud,1.6,.2); slotted(u,130.4,2,8,steel,False)
    solid([[(u,v,h) for u,v in pill(200,v0,w,d,1.6,2)] for h,v0,w,d in ((-4,122,8,6),(10,122,8.6,6),(18,118,13,10),(25,111,15,12),(29,107,13,10))],mint)
    label(134,133,'МАКС',2,z=2.4); label(206,135,'МИН',2,z=2.4)
    # Oxygen that feeds the engine.
    with local(226,112,0):
        z = dial(0,0,18.6,2.4,3.4)
        turn = lambda v: -140+6*v
        ticks(0,0,z,17.8,[turn(v) for v in range(0,41,10)],4,1); ticks(0,0,z,17.8,[turn(v) for v in range(0,41,2) if v%10],2.4,.5)
        ring_of(0,0,z,11,[(turn(v),v) for v in range(0,41,10)],2.7); say(0,-7.6,'КГ/СМ²\nКИСЛОРОД',1.3,z)
        pin('FEED',0,0,z,14.6,1.8)
    note(214,76,46,24,'КИСЛОРОДН.\nПОДПИТКА\nДВИГАТЕЛЯ',2,2.4,cut=6,holds=((-20,0),(20,0)))
    hole(216,26,56,4.4,1,2.4,2,wall_,rust); block(232,240,20,33,0,9,steel,1.6)
    label(190,37,'МАКС',2,z=2.4); label(240,39,'МИН',2,z=2.4)
    note(234,176,44,11,'ШИНА №1',2.4,2.4,cut=2,holds=((-19,0),(19,0)))
    # Breaker of the first bus under its clear cap.
    block(236,294,146,168,2,16,mint,3,1.6); chips(pill(265,157,56,20,3,2),16,26,(primer,bright),1.2)
    for u in (242,288):
        slotted(u,157,3.2,16,steel,False)
    block(253,277,149,165,15.8,17,shroud,1.4,.3); block(261,269,152,162,16,24,soft,1.4)
    rows = [[(252+26*i/3,157+9.6*cos(t),16.6+13*sin(t)) for t in [j*tau/20 for j in range(11)]] for i in range(4)]
    for p,q in zip(rows,rows[1:]):
        for i in range(10):
            quad([p[i],q[i],q[i+1],p[i+1]],clear,(0,0,1))
    tube([(265,157+10*cos(t),16.6+13.4*sin(t)) for t in [j*tau/20 for j in range(11)]],.8,bright,6)
    # Starting the engine on the ground.
    unit(247,298,54,142,[(252,59),(293,59),(293,137),(252,137)],6,wall_,40,3,(5,5),kind=lambda u,v,z=3: slotted(u,v,2.6,z,cast))
    turned(286,128,[(8,6.1),(7.6,8.6),(6,9.4),(5,7)],soft,20); loft([oval(286,128,h,q,q,16) for h,q in ((6,4.6),(10.4,4.4),(11.4,3))],white)
    label(261,121,'ЗАПУСК\nНА ЗЕМЛЕ',1.7,z=6); cap_(261,98,8.6,6)
    label(286,113,'ЗАПУСК\nДВИГАТЕЛЯ',1.6,z=6); switch_(286,94,straw,1,'START',6); hoop_(277,94,z=6); hoop_(295,94,z=6)
    label(284,71,'ХОЛОДНАЯ\nПРОКРУТКА',1.5,z=6); barrel_(258,72,5,6,10)
    stroke(246,54.6,298,54.6,6.1,.5,shroud)
    for u in (40,120,186):
        disk(u,100-u*.1,2.55,3.4,.2,shroud,14)
with low(-1): # Behind the shoulder: an oxygen hose in its clip, a plate for the cables.
    unit(-150,-70,96,168,z=5,coat=deep,wear=40)
    for i in range(3):
        rod((-132+i*22,112,5),(-132+i*22,112,20),7.4,steel,18); rod((-132+i*22,112,20),(-132+i*22,112,26),5.6,brass,6)
    label(-110,150,'КИСЛОРОД  ВОЗДУХ  ОБДУВ',1.9,z=5)
    corrugated([(-132,112,26),(-130,92,40),(-120,40,44),(-112,-10,46)],8,rubber,5); tube(arc([(-110,112,26),(-108,86,36),(-96,40,38),(-88,-6,40)],6),4.4,pipe,10); tube(arc([(-88,112,26),(-86,90,32),(-70,46,32),(-60,-4,34)],6),3.6,olive,10)
    unit(-284,-190,40,150,z=5,coat=wall_,wear=46); label(-238,136,'ПОНО',2.4,z=5); hole(-238,92,58,48,4,5,5,deep,shroud,3)
    for i in range(6):
        socket(-258+i%3*20,104-i//3*22,5,5.2)

# --- Left: strip beside the seam --------------------------------------------------------------------------------------------
with low(-1):
    quad([(300.6,0,.5),(302.8,0,.5),(302.8,196,.5),(300.6,196,.5)],shroud,(0,0,1))
    unit(305,350,3,134,[(309.4,7.4),(345.6,7.4),(345.6,129.6),(309.4,129.6)],6,wall_,50,3,(5,5),kind=lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    label(327.5,124,'СТВОРКИ КОНУС',1.7,z=6,w=33); label(338,117.6,'АВТОМАТ',1.5,z=6)
    sign_red(316,104,17,24,6); switch_(316,104,white,-1,z=6,tip_=white)
    for u in (-1,1): # Red ears of its guard.
        solid([[(316+u*6.6+d,v,h) for v,h in ((94,6),(114,6),(113,15),(104,18),(95,14))] for d in (-.7,.7)],cherry,False)
    switch_(339,104,straw,1,z=6); label(339,89,'РУЧНОЕ',1.5,z=6)
    cap_(339,76,7,6); label(327,63,'ОБОГРЕВ ГШ\nБЫСТР. АВТОМ',1.6,z=6)
    turned(317,46,[(8.4,6.1),(8.2,10),(7,11),(5.6,9)],soft,24); loft([oval(317,46,h,q,q,20) for h,q in ((6,5.4),(13,5.2),(14,4))],umber)
    for q in (3.8,2.4,1):
        turned(317,46,[(q,14.05),(q-.3,14.4),(q-.6,14.05)],bronze,16)
    switch_(339,47,forest,-1,z=6); label(340,32,'ВЫКЛ',1.5,z=6)
    label(315,32,'РСБН',1.6,z=6); switch_(315,18,straw,-1,z=6); cap_(338,16,7,6); label(327,6.4,'АРК',1.4,z=6)

# --- Left: strip with the hoops ------------------------------------------------------------------------------------------------
with low(-1):
    unit(308,402,138,188,[(312,142),(312,184)],6,wall_,40,2,(5,5),kind=lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    label(326,181.6,'СИДЕНЬЕ\nВВЕРХ',1.7,z=6); switch_(327,161,forest,-1,z=6); label(327,143.4,'ВНИЗ',1.7,z=6)
    hoop_(316,161,z=6); hoop_(338,161,z=6)
    label(359,182.4,'АВАР. СОПЛО 2-ПОЗ.',1.5,z=6,coat=cherry); sign_red(349,161,15,24,6); switch_(349,161,straw,1,z=6); hoop_(361,161,z=6)
    turned(383,160,[(9.4,6.1),(9.2,7.4),(8,7.6)],wall_,24)
    for word,a in (('АВТОМ',0),('ХОЛОД',-112),('ГОРЯЧ',112)):
        arc_tag(383,160,word,14.4,a,1.6,70,6,4.6)
    switch_(383,160,bronze,-1,z=6,side=.5,slot=False)
with nose(-1):
    edge_ = [(398,138),(490,138),(490,172),(513,172),(513,205),(443,205),(430,188),(398,188)]
    field_(edge_,6,[(486,142),(447,201),(509,201),(404,142)],wall_,60,6,lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    label(414,181.6,'СПС',1.9,z=6); hoop_(404,161,z=6); switch_(414,161,maroon,-1,z=6); hoop_(424,161,z=6); label(414,143.4,'ОТКЛ',1.5,z=6)
    label(438,181.6,'ОПОЗН',1.7,z=6); push(438,163,nickel,4.6,6,8)
    label(470,181.6,'АВТОМ  АРУ  БОЛЬШ',1.6,z=6,w=35); hoop_(454,161,z=6); switch_(463,161,maroon,1,z=6); hoop_(472,161,z=6); switch_(480.6,161,maroon,-1,z=6); label(466,143.4,'РУЧН   МАЛАЯ',1.5,z=6)
    cap_(451,194,6.4,6); label(464,194,'ЗАХВАТ',1.5,tau/4,6); milled(476,194.6,7.4,15,0,6)
    turned(500,190,[(11.4,6.1),(11,13),(9.4,14.4),(7.6,14)],pipe,28); loft([oval(500,190,h,q,q,22) for h,q in ((8,7),(16,6.8),(17,5.4))],umber)
    for q in (5,3.4,1.8):
        turned(500,190,[(q,17.05),(q-.4,17.5),(q-.8,17.05)],bronze,18)
    label(500,175.6,'ПАРАШЮТ',1.4,z=6)

# --- Left: box of the radio navigation ------------------------------------------------------------------------------------------
with facing(-1,417,80,13,7,2):
    block(-62,62,-54,55,-34,-2,slate,3); block(-60,60,-52.4,53.4,-2.4,0,black,3.4,1)
    chips(pill(0,.5,119,105,3.4,2),0,70,(rim,steel,bright),1.4); scratches(-56,56,-50,50,60,.05,(rim,stain,steel),4.5)
    lined(pill(0,.5,113,99,4,3),.22,.4)
    for u in (-54,54):
        for v in (-46,47):
            slotted(u,v,2.4,0,iron)
    for u,name in ((-18,'AZIMUTH'),(1,'RANGE')):
        jewel(u,41,bulb(name,GREEN,'1f5a3c'),4.6,0)
    say(-8.5,27.6,'АЗИМ.  ДАЛЬН.\nКОРРЕКЦИЯ',1.8,.25); stroke(-22,31,-22,24,.2,.35,engraving); stroke(5,31,5,24,.2,.35,engraving)
    for u,a in ((25,.3),(42,-.2)):
        turned(u,42,[(7.4,.1),(7,1.8),(5.4,2.2)],nickel,20); switch_(u,42,cream,-1,z=.6,side=a,slot=False,tip_=cream)
    say(34,26.6,'АЗИМУТ  ДАЛЬН.\nНАЧАЛЬН. УСТ.',1.8,.25)
    milled(-41,8,9.4,17,-40,0); say(-43,24,'ГРОМК.\nПОЗЫВ.',1.9,.25); arc_line = [(-41+14*sin(radians(t)),8+14*cos(radians(t))) for t in range(-140,141,20)]
    for p,q in zip(arc_line,arc_line[1:]):
        stroke(*p,*q,.2,.5,engraving)
    for u,title,digits in ((-2,'НАВИГАЦИЯ','01'),(40,'ПОСАДКА','07')):
        say(u,16,title,2,.25); lined(pill(u,6.4,21,13,1,1),.25,.6); hole(u,6.4,15.4,8,.6,0,1.8,black,shroud,.7)
        for i,c in enumerate(digits):
            say(u-3.6+i*7.2,6.4,c,4.4,.4,white)
        turned(u+.5,-22,[(14.6,.1),(14,3),(12.4,4)],soft,40); milled(u+.5,-22,11.6,21,-36 if u < 0 else 50,2.4,flutes=14)
    say(-41,-20,'УСТ. «0»\nАЗИМУТА',1.9,.25); turned(-41,-35,[(7.4,.1),(7,3),(5.4,3.6)],soft,20); loft([oval(-41,-35,h,q,q,16) for h,q in ((1,4.4),(7,4.2),(8,3))],umber)
    for u,v in ((-22,12),(-20,-8),(20,-6),(56,30),(21,-42),(-20,-42)):
        plug(u,v,4.6,5,0)
    say(40,-43,'РСБН-5С',2.2,.25)

# --- Left: starting and brakes ----------------------------------------------------------------------------------------------------
with nose(-1):
    unit(495,552,78,169,[(499,82),(548,82),(548,165),(499,165)],6,wall_,46,3,(4,4),kind=lambda u,v,z=3: slotted(u,v,2.2,z,cast))
    for u,coat,lean in ((508,maroon,1),(524.6,straw,1),(541,forest,-1)):
        if u > 530:
            sign_red(u,149,14,23,6)
        switch_(u,149,coat,lean,z=6)
    for u in (500.4,516.4,532.6,549):
        hoop_(u,149,26,17,6)
    label(508,128,'АВТОМ.\nТОРМОЖ.\nКОЛЕС',1.35,z=6); label(525.4,129,'АГРЕГ.\nЗАПУСКА',1.35,z=6); label(542,128,'ЗАПУСК\nВ ВОЗД.',1.35,z=6,coat=cherry)
    cap_(507,103,6.8,6); switch_(525,103,straw,1,z=6); switch_(541,103,forest,-1,z=6); label(534,86,'ПОЖАРН. ОБОРУД.',1.35,z=6); label(525,118,'СИРЕНА',1.3,z=6)
# Oxygen of the pilot: the gauge with the lungs in a case of its own, turned toward the seat.
with facing(-1,585,150,12,20,5):
    block(-31,31,-31,31,-34,0,wall_,6,1.6); chips(pill(0,0,60,60,6,3),0,50,(primer,bright),1.3)
    z = dial(0,-2,24.6,0,3.6)
    turn = lambda v: -95+1.2*v
    ticks(0,-2,z,24,[turn(v) for v in range(0,151,50)],5,1.3); ticks(0,-2,z,24,[turn(v) for v in range(0,151,10) if v%50],3.2,.6)
    ring_of(0,-2,z,14.6,[(turn(0),'0'),(turn(50),'50'),(turn(100),'100'),(turn(150),'150')],3.4); say(0,5.4,'КГ/СМ²',1.5,z); say(15,-10,'МАСЛО\nОПАСНО',1.2,z); say(0,-21.4,'КИСЛОРОД',1.4,z)
    for u in (-1,1): # The lungs.
        plank([(u*3.2+a*u*1.0,-12+b,z+.06) for a,b in ((-1.8,5),(.4,5.6),(2.6,2),(3.4,-2.6),(2.2,-5.4),(-.6,-5),(-1.8,-1))][::u],ink)
    pin('OXYGEN',0,-2,z,20,2.2)
    for u,v in ((-25,25),(25,25)):
        barrel_(u,v,4.4,0,12)
    for u,v in ((-26,-26),(26,-26)):
        slotted(u,v,2.2,0,cast)
with nose(-1):
    # Extinguisher under its red flap, and the pressure of the suit.
    label(577,112,'ТУШЕНИЕ ПОЖАРА',1.5,z=2); block(566,588,88,106,0,5,caps,1.6); cover_ = [(566,90),(588,90),(588,101),(566,101)]
    solid([[(u,v,h) for u,v in cover_] for h in (9,10.4)],cherry,False); solid([[(u,v,h) for v,h in ((101,4),(103,4),(103,10.4),(101,10.4))] for u in (566,588)],cherry,False); say(577,95.5,'ПОЖАР',1.9,10.7)
    barrel_(554,97,4.6,2,11); barrel_(600,96,4.6,2,11); tube(bent([(562,104,2),(562,104,12),(592,104,12),(592,104,2)],3,3),.7,steel,6)
    with local(590,56,0):
        z = dial(0,0,20.4,2,3.6)
        turn = lambda v: -135+13.5*v
        ticks(0,0,z,19.8,[turn(v) for v in range(0,21,4)],4.4,1.1); ticks(0,0,z,19.8,[turn(v) for v in range(0,21) if v%4],2.6,.5)
        ring_of(0,0,z,12.4,[(turn(v),v) for v in range(0,21,4)],2.9); say(0,-5.6,'КИСЛОРОД\nКГ/СМ²',1.3,z)
        pin('SUIT',0,0,z,16,2)
        for u,v in ((-21,-16),(21,-16),(-20,18)):
            slotted(u,v,2.2,1,cast)
    # Lights of the gear, a small plate with one switch.
    unit(620,652,116,192,[(624,120),(648,120),(624,188)],5,wall_,26,2.4,(4,4),kind=lambda u,v,z=3: slotted(u,v,2,z,cast))
    cap_(641,181,6.6,5); label(630,168,'ФАРЫ\nПОСАД.',1.5,z=5); switch_(632,149,forest,-1,'LAMPS',5); hoop_(644,149,24,16,5); label(648,138,'РУЛЕЖ',1.3,tau/4,5); label(632,130,'УБРАНО',1.4,z=5)

# --- Left: landing gear -------------------------------------------------------------------------------------------------------------
GEAR = (-337,736,-484) # Pivot of its lever, which comes toward the pilot.
with nose(-1):
    unit(654,738,116,192,[(659,121),(733,121),(659,187)],4,caps,40,3,(5,5))
    turn_say(661,154,'ШАССИ',3.2,tau/4,4.3); label(700,187,'УБРАНО',1.9,z=4); label(700,121,'ВЫПУЩЕНО',1.9,z=4)
    stroke(667,146,667,164,4.3,.7,engraving); stroke(667,146,665.4,149.4,4.3,.7,engraving); stroke(667,146,668.6,149.4,4.3,.7,engraving)
    hole(700,154,46,42,3,4,4,black,shroud,2)
for x,t in ((-346,2.6),(-323,2.6)): # Cheeks with the notches, worn to the metal.
    with local(0,0,0):
        arch = [(GEAR[1]+26*cos(a)*1.15-4,GEAR[2]+36*sin(a)) for a in [radians(104+i*152/18) for i in range(19)]]
        prism(arch+[(737,-520),(737,-448)],x-t,x+t,black,.7)
        for a in range(108,252,5):
            p = (GEAR[1]+26*cos(radians(a))*1.15-4.2,GEAR[2]+36*sin(radians(a)))
            quad([(x-t+.6,p[0],p[1]-1.4),(x+t-.6,p[0],p[1]-1.4),(x+t-.6,p[0],p[1]+1.4),(x-t+.6,p[0],p[1]+1.4)],dice.choice((steel,bright,iron)),(0,-1,0))
    with aimed((x+t+.1,722,-484),(1,0,0)):
        for u,v in ((-10,24),(-14,-22)):
            slotted(u,v,2,0,steel,False)
rod((-349,735,-484),(-320,735,-484),4,steel,14)
with part('Handle GEAR',*GEAR):
    solid([[(x,y,z) for x,z in ((-3,-w),(3,-w),(3,w),(-3,w))] for y,w in ((6,6),(-10,6.4),(-34,5),(-40,4.6))],iron,False)
    rod((0,-30,0),(18,-62,0),3.4,bright,14)
    with local(20,-65,0), local(0,0,0,1.0): # Red wheel: a thick rim and its middle.
        rows = []
        for i in range(13):
            a = i*tau/12
            rows.append([(5.2*sin(a),(13+5*cos(a))*cos(t),(13+5*cos(a))*sin(t)) for t in [j*tau/28 for j in range(28)]])
        first = len(vertices)
        vertices.extend(frame_() @ Vector(p) for row in rows[:-1] for p in row)
        for i in range(12):
            for j in range(28):
                a, b = first+i*28, first+((i+1)%12)*28
                face((a+j,a+(j+1)%28,b+(j+1)%28,b+j),cherry,True)
        solid([[(x,q*cos(t),q*sin(t)) for t in [j*tau/24 for j in range(24)]] for x,q in ((-3,11),(-2,11.4),(2,11.4),(3,11))],cherry)
        rod((-4,0,0),(4.4,0,0),3.6,steel,14)
        for _ in range(60):
            a, t = dice.uniform(0,tau), dice.uniform(0,tau)
            n = Vector((sin(a),cos(a)*cos(t),cos(a)*sin(t)))
            flake(Vector((0,13*cos(t),13*sin(t)))+n*5.15,n,(0,-sin(t),cos(t)),dice.uniform(.5,3),dice.uniform(.3,.8),dice.choice((primer,rust,steel)))
    block(-5,5,-46,-36,-3.4,6.8,iron,1.4); rod((0,-41,6),(0,-41,10.4),2.2,bright,10)
# Lamps of the gear, the flaps and the brakes.
with facing(-1,684,93,10,15,4):
    block(-54,54,-21,22,-24,0,caps,2.4); chips(pill(0,.5,107,42,2.4,2),0,36,(rim,steel),1.1)
    say(0,-17,'ДЕНЬ        КОНТР        НОЧЬ',1.5,.3)
    for a,b in (((-46,8),(-16,8)),((-16,8),(-9,14)),((-9,14),(9,14)),((9,14),(16,8)),((16,8),(46,8)),((-46,8),(-46,5)),((46,8),(46,5)),((-46,5),(-10,5)),((46,5),(10,5)),((-10,5),(-6,1)),((10,5),(6,1)),((-6,1),(6,1))):
        stroke(*a,*b,.25,.8,ink) # The jet from behind.
    for u,v,w,h,name,rgb in ((0,8.6,8,5,'GEAR NOSE',GREEN),(-25,-1.6,15,6.4,'GEAR LEFT',GREEN),(25,-1.6,15,6.4,'GEAR RIGHT',GREEN),(-43,-3.4,13,9,'FLAPS',GREEN),(43,-3.4,13,9,'AIRBRAKE',AMBER)):
        hole(u,v,w,h,.8,0,1.2,black,shroud,.8); glow = bulb(name,rgb,'1c4a34' if rgb == GREEN else '5a4420')
        loft([[(*p,d) for p in pill(u,v,w-.2-e,h-.2-e,.8,2)] for d,e in ((-.2,0),(.5,0),(.8,.8))],glow)
    for u in (-25,25): # Red ones of the legs that are up.
        loft([oval(u,8.2,h,q,q,12) for h,q in ((0,2.2),(1,2),(1.5,1))],dull)
    say(-43,-11,'ЗАКРЫЛКИ',1.15,.3); say(43,-11,'ТОРМ. ЩИТКИ',1.15,.3); milled(0,-11.6,4.4,10,0,0)
with nose(-1): # Brakes, and the autopilot at the foot of the corner.
    with local(640,52,0):
        z = dial(0,0,15.4,2,3)
        turn = lambda v: -120+20*v
        ticks(0,0,z,15,[turn(v) for v in range(0,13,4)],3.6,1); ticks(0,0,z,15,[turn(v) for v in range(0,13) if v%4],2.2,.5)
        ring_of(0,0,z,9,[(turn(v),v) for v in range(0,13,4)],2.5); say(0,-5,'ТОРМОЗА',1.15,z)
        pin('BRAKES',0,0,z,12,1.7)
    label(640,30,'КГ/СМ²',1.3,z=2); barrel_(622,80,4.4,2,10)
with facing(-1,700,40,9,13,8):
    pts = [(-38,-22),(30,-24),(38,-12),(38,14),(20,25),(-24,20),(-38,2)]
    solid([[(u,v,h) for u,v in pts] for h in (-22,-1)],slate,False); slab(ccw(pts),caps,0,1.4); chips(ccw(pts),0,40,(rim,steel),1.1); lined(ccw([(u*.93,v*.9) for u,v in pts]),.2,.4)
    for u,name,word in ((-26,'AP COURSE','ДИРЕКТ'),(-12,'AP APPROACH','АВТОМ'),(4,'AP LEVEL','СТАБ.')):
        jewel(u,-11,bulb(name,GREEN,'1f5a3c'),3.6,0,False,6); say(u,-3.4,word,1.25,.25)
    say(-19,1.2,'ПОСАДКА',1.4,.25); push(-8,10,umber,2.6,0,5); say(-8,17,'ОТКЛ',1.3,.25); jewel(12,13,bulb('AP STAB',GREEN,'1f5a3c'),3.4,0,False,6); say(12,20.4,'САУ',1.3,.25)
    turned(25,-4,[(5,.1),(4.8,1.4),(3.6,1.6)],nickel,16); switch_(25,-4,white,-1,z=.2,k=.8,slot=False); say(25,10,'МАЛАЯ\nВЫСОТА',1.2,.25); say(25,-16.6,'ОТКЛ',1.2,.25)

# --- Left: the shelf -----------------------------------------------------------------------------------------------------------------
with shelf(-1):
    stroke(SEAM,4,SEAM,118,.3,1.6,shroud)
    for u,v in ((-290,14),(-290,104),(-120,14),(-120,104),(30,104),(170,14),(226,110),(290,8)):
        slotted(u,v,3.2,0,cast)
    # Three levers of the oxygen under wires.
    block(249,294,14,110,-2,7,caps,3,1.2); chips(pill(271.5,62,44,95,3,2),7,40,(rim,steel,bright),1.4)
    for v,coat,low_,high_ in ((94,blue_,'СМЕСЬ','100%'),(63,scarlet,'ВЫКЛ','АВАР'),(32,slate,'ВЫКЛ','ВКЛ')):
        solid([[(u,v+d,h) for u,h in ((252,6),(291,6),(287,16),(276,23),(262,23),(254,15))] for d in (-13.4,13.4)],caps,False)
        with local(284,v,19.6), local(0,0,0,.56,'Y'):
            turn_say(0,0,high_,2.2,-tau/4,.5)
        with local(262,v,23), local(0,0,0,-.38,'Y'): # Ribbed thumb piece.
            solid([[(u,w_,h) for u,w_ in pill(-4,0,30*k,21*k,3,3)] for h,k in ((-3,1),(6,1),(9.4,.94),(10.4,.84))],coat)
            for i in range(6):
                stroke(-16+i*1.9,-8.6,-16+i*1.9,8.6,10.55,.8,primer if i%2 else coat)
            turn_say(3,0,low_,1.9,-tau/4,10.7)
            for _ in range(22):
                flake((dice.choice((-18,-17,dice.uniform(-16,8))),dice.uniform(-9,9),10.5),(0,0,1),(0,1,0),dice.uniform(.6,3),dice.uniform(.3,1.2),dice.choice((white,primer,steel)))
    for v in (109,78.6,47.6,17):
        tube(arc([(246,v,0),(250,v,22),(262,v,37),(280,v,34),(292,v,22),(297,v,1)],4),1.5,brass,8)
    label(228,92,'КИСЛОРОД\n100%',2,0,0); label(226,62,'АВАРИЙНАЯ\nПОДАЧА О2',2,0,0); label(224,31,'ВЕНТИЛЯЦИЯ\nШЛЕМА',2,0,0)
    for w in (92,62,31):
        for u in (-17,17):
            rivet(227+u,w,0,1.5,steel)
    turned(186,58,[(7,0),(6.8,2),(5.6,2.4),(5.6,15),(5,16),(3.8,16),(3.6,10)],pipe,20); disk(186,58,10.4,3.8,.4,shroud,14)
    disk(206,30,.3,4,.3,shroud,16); disk(160,92,.3,4,.3,shroud,16)
    # Amplifier of the throat microphones.
    with local(106,60,0):
        block(-46,46,-38,38,-2,13,black,7,2.4); chips(pill(0,0,88,72,6,3),13,60,(rim,steel,bright),1.5); scratches(-40,40,-32,32,40,13.05,(rim,steel),4)
        for u in (-38,38):
            for v in (-30,30):
                slotted(u,v,2.8,13,steel)
        for v,a,b in ((16,'М','Л'),(-18,'КМ','К')):
            turned(-8,v,[(6.4,13.1),(6,15),(4.6,15.4)],nickel,18)
            with local(-8,v,14), local(0,0,0,.45,'Y'):
                loft([oval(0,0,h,q,q,12) for h,q in ((0,2),(8,2.2),(20,3),(21,2.4))],bright)
            say(-24,v,a,2.6,13.3); say(8,v,b,2.6,13.3)
        knob_(26,4,6,11,40,13,rust); say(26,-9,'УСИЛ.',2,13.3); say(-26,31,'УК-2М',2.4,13.3)
    # Brake parachute, at the other side of the seam.
    cap_(313,98,7.4,2); label(330,99,'СБРОС\nПАРАШ.',1.7,0,0)
    unit(306,342,8,80,[(311,13),(337,13),(311,75),(337,75)],2.4,wall_,36,3,kind=lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    solid([[(*p,h) for p in pill(324,43+d,w,l,5,3)] for h,d,w,l in ((2,0,29,46),(8,0,27,42),(15,2,23,33),(20,4,16,22),(21.4,5,10,14))],iron)
    for _ in range(26):
        flake((dice.uniform(314,334),dice.uniform(28,60),20.6),(0,0,1),(0,1,0),dice.uniform(.5,2),.4,dice.choice((steel,rim)))
    # Flaps: three cream buttons in a black box.
    with local(393,58,0,-.02):
        block(-45,45,-34,34,-2,15,black,3.4,2); chips(pill(0,0,88,66,3.4,2),15,60,(rim,steel,bright),1.5); scratches(-40,40,-30,30,40,15.05,(rim,stain),4)
        block(-49,-44,-16,16,-1,4,wall_,2); block(44,49,-16,16,-1,4,wall_,2); slotted(-46.6,0,2.2,4,steel,False); slotted(46.6,0,2.2,4,steel,False)
        for i,c in enumerate('ЗАКРЫЛКИ'):
            say(-26+i*6.4,24,c,2.4,15.3)
        for u,v,word,tall in ((-28,-6,'ПОСАДКА',14),(1,2,'ВЗЛЕТ',14),(29,10,'УБРАНЫ',9)):
            turned(u,v,[(8.4,15.1),(8,17),(6,17.2)],shroud,24)
            loft([oval(u,v,15+h,q,q,16) for h,q in ((0,4),(tall-5,4))],cream)
            n = 40
            loft([[(u+q*(1-.06*(i%2))*cos(i*tau/n),v+q*(1-.06*(i%2))*sin(i*tau/n),15+h) for i in range(n)] for h,q in ((tall-5,6.6),(tall-4.4,7.4),(tall-.6,7.4),(tall,6.6))],cream,False)
            turned(u,v,[(5,15.1+tall),(4.6,15.6+tall),(3.8,15.1+tall)],cream,20); disk(u,v,15.3+tall,2,.3,(straw,rust,forest)[(-28,1,29).index(u)],12)
            say(u+2,v-13.4,word,1.9,15.3)
        plug(-34,20,6,5,15); plug(35,-22,6,5,15); push(16,16,steel,2.2,15,9); say(18,7.6,'ВЫКЛ',1.5,15.3)
    worn(306,440,4,112,120,[(330,90,20,10,3),(350,20,30,8,3)],(grimy,stain,primer),z=.3)

# --- Left: the quadrant and its throttle ----------------------------------------------------------------------------------------------
HUB = (521,-690) # Axis of the lever: forward and up.
ARCH = 92


def rim_at(x, r, degrees):
    """Place on the quadrant; the angle runs forward from straight up."""
    a = radians(degrees)
    return Vector((x,HUB[0]+r*sin(a),HUB[1]+r*cos(a)))


def band(x0, x1, r0, r1, a0, a1, coat, n=26, teeth=0, bevel=1):
    """Curved bar on the axis, its two outer edges broken or toothed."""
    x0, x1 = min(x0,x1), max(x0,x1)
    rows = []
    for i in range(n+1):
        a, q = a0+(a1-a0)*i/n, r1-(teeth if i%2 else 0)
        rows.append([rim_at(x,r,a) for x,r in ((x0,r0),(x1,r0),(x1,q-bevel),(x1-bevel,q),(x0+bevel,q),(x0,q-bevel))])
    solid(rows,coat)


band(-306,-326,30,ARCH,-62,58,wall_,34,0,2.4) # Inner cheek with the names on its rim,
band(-342,-347,40,ARCH-2,-60,56,iron,60,1.2) # the toothed bar,
band(-347,-352,40,ARCH-6,-60,56,wall_,26)
quad([rim_at(-326,ARCH-14,-58),rim_at(-342,ARCH-14,-58),rim_at(-342,ARCH-14,0),rim_at(-326,ARCH-14,0)],shroud,(0,0,1)); quad([rim_at(-326,ARCH-14,0),rim_at(-342,ARCH-14,0),rim_at(-342,ARCH-14,54),rim_at(-326,ARCH-14,54)],shroud,(0,0,1))
for a in range(-56,52,3):
    p = rim_at(-344.5,ARCH-1.6,a)
    with aimed(p,p-Vector((p.x,*HUB)),(1,0,0)):
        flake((0,0,.1),(0,0,1),(1,0,0),dice.uniform(1,2.4),.5,dice.choice((steel,bright)))
for a in (-50,-38,38,50):
    p = rim_at(-344.5,ARCH-2,a)
    with aimed(p,p-Vector((p.x,*HUB)),(1,0,0)):
        bolt(0,0,0,2.4,iron)
for word,a0,a1 in (('СТОП',-55,-36.6),('МАЛ. ГАЗ',-35.6,-12.4),('СПС',-11.4,1.4),('МАКСИМАЛ',2.4,27),('ФОРСАЖ',28,48)):
    n = 5
    for i in range(n):
        a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        quad([rim_at(-308.6,ARCH+.5,a),rim_at(-308.6,ARCH+.5,b),rim_at(-323.6,ARCH+.5,b),rim_at(-323.6,ARCH+.5,a)],caps,rim_at(0,1,(a+b)/2)-Vector((0,*HUB)))
        for x in (-309.5,-322.7):
            quad([rim_at(x-.3,ARCH+.7,a),rim_at(x-.3,ARCH+.7,b),rim_at(x+.3,ARCH+.7,b),rim_at(x+.3,ARCH+.7,a)],ink,rim_at(0,1,(a+b)/2)-Vector((0,*HUB)))
    for a in (a0+.6,a1-.6):
        quad([rim_at(-309.5,ARCH+.7,a-.2),rim_at(-309.5,ARCH+.7,a+.2),rim_at(-322.7,ARCH+.7,a+.2),rim_at(-322.7,ARCH+.7,a-.2)],ink,rim_at(0,1,a)-Vector((0,*HUB)))
    size = 3.1
    for i,c in enumerate(word): # Every letter turns with the rim.
        if c != ' ':
            a = (a0+a1)/2+(i-(len(word)-1)/2)*size*1.06/ARCH*360/tau
            p = rim_at(-316,ARCH+.9,a)
            with aimed(p,p-Vector((p.x,*HUB)),(-1,0,0)):
                say(0,0,c,size,0)
with aimed((-305.9,HUB[0],0),(1,0,0)): # Face of the cheek toward the seat; first axis forward, second up.
    shown = lambda u, v: 32 < hypot(u,v-HUB[1]) < ARCH-3 and v > -652
    worn(-76,76,-652,-600,150,[(40,-630,16,8,4)],(primer,faded,grimy,grimy,bright),allowed=shown)
    for i in range(70):
        a = radians(dice.uniform(-56,54)); r = ARCH-2.6-abs(dice.gauss(0,1))
        flake((r*sin(a),HUB[1]+r*cos(a),.1),(0,0,1),(cos(a),-sin(a),0),dice.uniform(1,7),dice.uniform(.3,1),dice.choice((primer,bright)))
    solid([[(u,v,h) for u,v in rounded([(4,-628),(22,-612),(46,-614),(36,-630),(16,-634)],6,3)] for h in (0,2.4,3)],wall_,False)
    bolt(28,-621,3,5,bright); bolt(-58,-646,.4,4,steel); bolt(66,-646,.4,4,steel)
    for p,q,h in (((-4,-642),(-34,-650),10),): # Lever that tightens the throttle.
        rod((p[0],p[1],0),(p[0],p[1],14),5,steel,16); rod((p[0],p[1],14),(p[0],p[1],16),3,bright,6)
        solid([[(u,v,z_) for u,v in rounded([(p[0]+5,p[1]+5),(p[0]+5,p[1]-5),(q[0],q[1]-3),(q[0],q[1]+5)],4,3)] for z_ in (8,12)],cast,False)
        solid([[(u,v,z_) for u,v in rounded([(q[0]+3,q[1]+10),(q[0]+5,q[1]-7),(q[0]-12,q[1]-6),(q[0]-7,q[1]+8)],3,3)] for z_ in (4,7,18,21)],soft,False)
solid([[(-304-d,y,z) for y,z in ((578,-652),(604,-652),(604,-628),(592,-616),(574,-618))] for d in (0,34)],wall_,False) # Bracket with the red button of the boosters.
with aimed((-318,588,-620),(.34,-.3,.9)):
    turned(0,0,[(13,-3),(12.6,2),(11,2.6)],soft,26)
    loft([oval(0,0,h,q,q,26) for h,q in ((1,10.6),(7,11),(11,10),(13.4,7),(14.2,3))],cherry)
    for _ in range(16):
        a = dice.uniform(0,tau); flake((10.6*cos(a),10.6*sin(a),9.6),(cos(a),sin(a),1),(-sin(a),cos(a),0),dice.uniform(.6,2.4),.5,dice.choice((primer,rust)))
with aimed((-306,604,-636),(1,0,0)):
    label(0,0,'СБРОС СПРД',1.6,z=-1)

with part('Throttle',-335,*HUB): # One lever: a cranked black arm, a milled barrel across its end.
    solid([[(x+a*3,y,z) for a,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for x,z,y0,y1 in ((0,40,-8,8),(0,100,-8,8),(2,112,-11,11),(5,140,-14,15),(7,172,-16,17),(7,206,-15,15),(7,213,-9,9))],soft,False)
    solid([[(x+a*6,y,z) for a,y in ((-1,y0),(1,y0),(1,y1),(-1,y1))] for x,z,y0,y1 in ((8,120,-7,9),(9,150,-11,13),(9,178,-14,15),(8,204,-11,11))],black,False)
    for y,z in ((-8,130),(9,138),(-10,164),(11,168)):
        with aimed((15.2,y,z),(1,0,0)):
            bolt(0,0,0,2.6,iron)
    for _ in range(50):
        flake((15.1,dice.uniform(-10,12),dice.uniform(122,176)),(1,0,0),(0,0,1),dice.uniform(.5,4),dice.uniform(.3,.9),dice.choice((steel,rim,bright)))
    with local(8,0,191), local(0,0,0,-.10,'Z'), local(0,0,0,.10,'Y'):
        about_x([(-3.4,14),(-2.6,18),(-1,20.6),(0,21)],0,black,32)
        about_x([(-.4,21.4),(1,22.6),(6,22.6),(7,21)],0,bright,40)
        n, rows = 90, [] # Milled: crossed ridges.
        for k in range(27):
            x = 7+k*1.9
            rows.append([(x,(22.4+(.55 if (i+k)%2 else 0))*cos(i*tau/n),(22.4+(.55 if (i+k)%2 else 0))*sin(i*tau/n)) for i in range(n)])
        solid(rows,iron,False)
        about_x([(56.2,22.2),(57,23.4),(60,23.4),(60.6,22.4),(70,22.4),(71,23.2),(76,23.2),(77.4,22),(77.6,18.4),(73,17.6),(72.8,3)],0,cast,44)
        for i in range(64): # Black worn to the metal under the glove.
            a, x = dice.gauss(dice.choice((1.3,2.2,2.5)),.2), dice.gauss(dice.choice((16,30,50)),5)
            x = max(9,min(55,x))
            nrm = Vector((0,cos(a),sin(a)))
            flake(Vector((x,0,0))+nrm*23.05,nrm,(1,0,0),dice.uniform(.6,2.6),dice.uniform(.3,.9),dice.choice((steel,rim,rim,cast)))
        with aimed((73,0,0),(1,0,0)): # Inside its end: the brake slide and two buttons.
            disk(0,0,.5,17.4,.4,caps,30); stroke(-16,-2,16,-2,1,3,iron)
            solid([[(u,v,h) for u,v in pill(-5,5,13,15,3,3)] for h in (0,6,8)],iron); [stroke(-10,v,0,v,8.2,.8,steel) for v in (0,3,6,9)]
            loft([oval(8,2,h,q,q,18) for h,q in ((0,5),(6,4.8),(7.4,3))],rust); loft([oval(2,-10,h,q,q,16) for h,q in ((0,4),(5,3.8),(6,2.4))],soft)
        with aimed((66,-8,20.9),(0,-.36,.93),(-1,0,0)):
            slotted(0,0,2.4,0,steel,False)
    tube(arc([(-2,-12,150),(2,-20,120),(0,-16,96),(0,-9,70)],6),2.4,rubber,8)

# --- Left: ahead of the quadrant ----------------------------------------------------------------------------------------------------------
solid([[(-x,y,-shelf_h(-1,x)+h) for x,y in ((in_x(608)+4,608),(low_x(630,608)-1,608),(low_x(630,716)-.6,716),(in_x(716)+3,716))] for h in (-1,7)],wall_,False)
with shelf(-1), local(0,0,7.3):
    for u in (614,708):
        slotted(u,(31,26)[u > 700],2.2,0,cast)
    label(622,49,'АВАР. ФОРС.',1.25,0,0); switch_(634,38,maroon,1,z=0); hoop_(645,36,24,16,0); switch_(657,36,nickel,-1,z=0,tip_=white); hoop_(668,35,22,16,0)
    label(634,22.6,'ВКЛ',1.2,0,0); label(657,21.6,'БУ-45',1.2,0,0); cap_(688,33,6,0)
    worn(610,712,20,62,60,coats=(primer,primer,grimy,bright))
# --- Right: lamps beside the instruments -----------------------------------------------------------------------------------
def glowing(x, y, lines, name, rgb, size=3.2, z=0):
    """Words that are the lamp themselves: drawn, not printed, so that each has its own glass."""
    mat = bulb(name,rgb,'2b332f')
    tray_kit.PRINTED = False
    for i,line_ in enumerate(lines):
        tray_kit.text(x,y+((len(lines)-1)/2-i)*size*1.42,z,line_,size*(.9 if len(line_) > 8 else 1),mat)
    tray_kit.PRINTED = True


def pane(x, y, name, rgb, *lines):
    """Window of black glass in its worn frame."""
    lay = lambda w, h, r, d: [(*p,d) for p in pill(x,y,w,h,r,2)]
    rows_([lay(30.4,13.2,1.2,0),lay(30,12.8,1.2,1.5),lay(28.2,11.9,.9,1.7),lay(27,11,.7,.5)],brown)
    plank(lay(27,11,.7,.5),window_)
    chips(pill(x,y,29.4,12.4,1,2),1.7,7,(bronze,rim,stain),.9)
    glowing(x,y,lines,name,rgb,z=.66)


with facing(1,697,109,15,16.5,1):
    block(-34,34,-87,90,-40,-2,wall_,3,1.6) # Corner box that carries both panels.
    chips(pill(0,1.5,66,175,3,2),-2,50,(primer,bright),1.2); slotted(-28,86,2.2,-2,cast); slotted(28,86,2.2,-2,cast); slotted(20,-60,2.4,-2,cast)
    block(-33,33,-4,82,-2.6,0,brown,2,.8); chips(pill(0,39,65,85,2,2),0,46,(bronze,rim,stain),1.4)
    for i,(left,right) in enumerate(((('IGNITION',CRIMSON,'ЗАЖИГАНИЕ','ВКЛЮЧЕНО'),('TANK DROP',CRIMSON,'РАСХОД.','БАК')),(('AFTERBURNER',GREEN,'ФОРСАЖ'),('SECOND BURNER',GREEN,'ВТОРОЙ','ФОРСАЖ')),
            (('GEN DC',CRIMSON,'ГЕНЕР.','ПОСТ.ТОКА'),('GEN AC',CRIMSON,'ГЕНЕР.','ПЕРЕМЕН.')),(('FIRE',CRIMSON,'ПОЖАР','ДВИГАТЕЛЯ'),('NOZZLE',GREEN,'СОПЛО','ОТКРЫТО')),
            (('BOOSTER',AMBER,'ДАВЛЕНИЕ','БУСТЕРН.'),('HYDRAULIC',AMBER,'ДАВЛЕНИЕ','ОСНОВНОЙ')))):
        pane(-15.8,73.4-i*13.8,*left); pane(15.8,73.4-i*13.8,*right)
    say(-22,3.4,'ДЕНЬ',1.9,.25); say(22,3.4,'НОЧЬ',1.9,.25); milled(0,3.2,4.4,10,-50,0); slotted(0,46,1.6,0,steel,False)
    block(-34,0,-84,-6,-2.6,0,brown,2,.8); chips(pill(-17,-45,33,77,2,2),0,34,(bronze,rim,stain),1.4)
    for i,line_ in enumerate((('EXTERNAL',GREEN,'ВЫРАБ.','ПОДВ.БАКА'),('GROUP 1',GREEN,'1 ГР.','БАКОВ'),('FUEL LOW',CRIMSON,'ОСТАЛОСЬ','450 Л'),('GROUP 3',GREEN,'3 ГР.','БАКОВ'))):
        pane(-17,-14.6-i*13.8,*line_)
    milled(-17,-75,4.4,10,40,0); say(-29,-75,'ДЕНЬ',1.3,.25); say(-5.4,-75,'НОЧЬ',1.3,.25)
    barrel_(10,-76,5,-2,13); cap_(18,-24,6,-2)

# --- Right: identification and compass --------------------------------------------------------------------------------------------
with nose(1):
    pts = [(-661,96),(-538,96),(-538,200),(-661,200)]
    field_(pts,5,[(-656,101),(-543,101),(-656,195),(-543,195),(-600,101)],wall_,70,6,lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    for u,coat,lean,word in ((-646,straw,-1,'СОД'),(-621,straw,1,'I  III'),(-596,white,-1,'СРЗО'),(-573,straw,-1,'СПО'),(-551,nickel,1,'КОМП')):
        switch_(u,181,coat,lean,z=5); label(u,163,word,2.1,z=5)
    for u in (-634,-609,-584,-562):
        hoop_(u,181,z=5)
    label(-551,197,'АНТ',1.2,z=5)
    milled(-643,138,9,17,-60,5); arc_tag(-643,138,'ГРОМК. АРК',14,10,1.6,120,5,4.6); cap_(-617,148,7,5)
    turned(-590,140,[(9,5.1),(8.8,11),(7.4,12),(6.4,10)],soft,26); loft([oval(-590,140,h,q,q,22) for h,q in ((6,6.2),(13,6),(14.2,4.6))],umber)
    for q in (4.4,2.8,1.4):
        turned(-590,140,[(q,14.25),(q-.4,14.7),(q-.8,14.25)],bronze,18)
    arc_tag(-590,140,'ОПОЗН. СОД',14,0,1.6,120,5,4.6)
    pointer(-618,118,-30,10,z=5,h=14); arc_tag(-618,118,'ГРУБО ОДИН',16,-46,1.4,74,5,4.4); arc_tag(-618,118,'ГРУППА',16,42,1.4,56,5,4.4); label(-586,111,'НАВЕДЕНИЕ\nПОСАДКА',1.7,z=5)
    label(-556,127,'ЯРКОСТЬ',1.9,z=5); push(-556,140,nickel,4,5,7)

# --- Right: control box of the radar -------------------------------------------------------------------------------------------------
with facing(1,636,52,10,13,7):
    pts = [(-44,-34),(36,-38),(44,-28),(44,24),(34,36),(-34,36),(-44,26)]
    solid([[(u,v,h) for u,v in ccw(pts)] for h in (-26,-1)],slate,False); slab(ccw(pts),caps,0,1.6); chips(ccw(pts),0,50,(rim,steel,bronze),1.3); scratches(-38,38,-32,32,30,.05,(rim,stain),3.6)
    for u,v in ((-39,-29),(39,-27),(-31,31),(31,31)):
        slotted(u,v,2.2,0,iron)
    for u,name,rgb,base,word,below in ((-27,'RADAR FAULT',CRIMSON,'6a211a','ОТКАЗ','РЛС'),(0,'RADAR LOW',GREEN,'1f5a3c','МАЛАЯ\nВЫСОТА','ВЫСОТА'),(27,'RADAR FIXED',GREEN,'1f5a3c','ЛУЧ\nЗАКРЕПЛ.','ЛУЧ')):
        say(u,29,word if '\n' not in word else word.split('\n')[0],1.5,.3)
        jewel(u,19,bulb(name,rgb,base),4.6,0,False,7); say(u,8.6,{-27:'РЛС',0:'ВЫСОТА',27:'ЗАКРЕПЛ.'}[u],1.5,.3)
        turned(u,-13,[(6.6,.1),(6.4,1.8),(4.8,2.2)],nickel,20); switch_(u,-13,white,(1 if u > 0 else -1),'RADAR' if u == -27 else None,.4,slot=False)
        say(u,-30,'ВЫКЛ',1.5,.3)
    say(-38,-4,'ВКЛ',1.5,.3); say(-38,-14,'ПОДГ',1.4,.3); plug(-13.6,6,4,4,0); plug(13.6,3,4,4,0); say(13,-6,'КОМП',1.3,.3); say(39,-8,'ВКЛ',1.3,.3)

# --- Right: compass presets, and the radio -----------------------------------------------------------------------------------------------
with facing(1,575,106,8,11,3):
    block(-19,19,-86,86,-30,-1,slate,2.4); block(-18,18,-85,85,-1.4,0,brown,2.4,.9); chips(pill(0,0,35,169,2.4,2),0,60,(rim,bronze,stain),1.4); scratches(-15,15,-80,80,24,.05,(rim,stain),3)
    turned(-1,70,[(10.4,.1),(10,5),(8.4,6)],soft,26); loft([oval(-1,70,h,q,q,22) for h,q in ((1,7),(7,6.8),(8.4,5))],umber)
    for q in (4.6,3,1.4):
        turned(-1,70,[(q,8.45),(q-.4,8.9),(q-.8,8.45)],bronze,18)
    say(0,53,'ПЕРЕКЛ.\nПУЛЬТ',1.9,.3); plug(8,40,5,5,0)
    for i in range(9): # Nine keys in two columns.
        u, v = ((-8,9)[i%2],27-i*11.4)
        turned(u,v,[(5,.1),(4.8,1.6),(3.6,2)],shroud,14)
        loft([oval(u,v,h,q,q,14) for h,q in ((0,3.4),(9,3.4),(9.6,4.4),(14,4.4),(15,3.6))],cast)
        disk(u,v,15.2,2.2,.3,iron,10); say(u+(8.6 if i%2 == 0 else -8.4),v+3.4,str(i+1),2.3,.3)
    plug(8,-76,5,5,0); slotted(-12,-78,2.2,0,iron)
with facing(1,525,106,12,10,3):
    for k in range(4): # Shims under the front plate.
        block(-29+k*.3,29-k*.3,-85+k*.3,85-k*.3,-9+k*2.2,-7.2+k*2.2,cast if k%2 else iron,2,.3)
    block(-28,28,-84,84,-34,-9,slate,2); block(-28,28,-84,84,-.8,1,brown,2.4,.9); chips(pill(0,0,55,167,2.4,2),1,80,(rim,bronze,steel),1.5); scratches(-24,24,-80,80,40,1.05,(rim,stain),3.6)
    for u in (-23,23):
        for v in (-78,79):
            slotted(u,v,2.4,1,steel)
    say(4,73,'РГ',2.4,1.3); milled(8,55,11.4,20,-30,1,flutes=16)
    for p,q in (((-12,56),(-10,66)),((-10,66),(-6,70)),((-10.4,66.4),(-12,62)),((-10.4,66.4),(-7.6,63.4))):
        stroke(*p,*q,1.25,.7,engraving)
    say(-18,38,'РАДИО',1.8,1.3); turned(-17,26,[(6,1.1),(5.8,2.8),(4.4,3.2)],nickel,18); switch_(-17,26,nickel,1,z=1.2,slot=False,k=.9,tip_=nickel); say(-15,9.6,'КОМП',1.8,1.3)
    say(17,38,'ПШ',1.8,1.3); turned(17,24,[(6,1.1),(5.8,2.8),(4.4,3.2)],nickel,18); switch_(17,24,nickel,-1,z=1.2,slot=False,k=.9,tip_=nickel)
    block(-24,24,-79,3,.8,5,caps,3,1.4); chips(pill(0,-38,47,81,3,2),5,36,(rim,bronze,steel),1.5)
    window('CHANNEL',0,-8,14,11,5,2.2,1.2)
    say(-15,-24,'ЗАКР.',1.9,5.3); slotted(3,-25,5,5,bronze); push(16,-24,umber,2.4,5,4)
    for i,c in enumerate('КАНАЛ'):
        a = radians(-34+i*17)
        with local(34*sin(a),-76+34*cos(a),0,-a):
            say(0,0,c,3.3,5.3)
    with local(0,-62,5,.24): # The red cross.
        turned(0,0,[(8,0),(8,4),(6,5)],soft,20)
        arms = []
        for i in range(4):
            a = i*tau/4
            arms += [(cos(a)*16-sin(a)*w,sin(a)*16+cos(a)*w) for w in (-3.6,3.6)]+[(4.4*sqrt(2)*cos(a+tau/8),4.4*sqrt(2)*sin(a+tau/8))]
        loft([[(u*k,v*k,h) for u,v in arms] for h,k in ((4,1),(10.6,1),(12,.93))],cherry,False)
        rivet(0,0,12,2.4,steel)
        for _ in range(20):
            a = dice.randrange(4)*tau/4; r = dice.uniform(7,15.4); w = dice.choice((-3,3))
            flake((cos(a)*r-sin(a)*w,sin(a)*r+cos(a)*w,12.05),(0,0,1),(cos(a),sin(a),0),dice.uniform(.6,2.6),.5,dice.choice((rust,primer,orange)))

# --- Right: the large panel with its ranks of switches --------------------------------------------------------------------------------------
with facing(1,416,106,10,6,2):
    block(-79,79,-88,90,-36,-1,deep,8)
    border = rounded([(-80,-89),(80,-89),(80,64),(54,91),(-80,91)],8,3)
    rows_([[(*p,-1.6) for p in border],[(p[0]*.975,p[1]*.978,-1.6) for p in border]],shroud)
    slab(border,wall_,1.6,3); chips(border,1.6,80,(primer,bright),1.3); worn(-76,76,-84,86,90,coats=(primer,faded,grimy,grimy),z=1.8); scratches(-74,74,-84,84,40,1.65,(primer,rim),4.4)
    for u,v in ((-74,85),(46,85),(74,58),(74,-22),(-74,-83),(-2,-83),(-74,4)):
        slotted(u,v,2.4,1.6,cast)
    F = 1.6
    label(-16,79,'КСИ ВКЛЮЧАТЬ ПОСЛЕ ВКЛЮЧЕНИЯ 2\nРАЗАРРЕТИР. ГИРОДАТЧИКА, КПП, САУ',1.9,z=F)
    for u,word,name in ((-56,'КОНУС\nАВТОМ',None),(-4,'НАСОСН.\nСТАНЦ.','PUMP'),(48,'ТРИММ.\nЭФФЕКТ',None)): # Thrown sideways.
        label(u-17,58,word,1.9,tau/4,F); switch_(u,58,maroon,0,name,F,side=-1)
    cap_(-30,58,7.4,F); cap_(24,58,7.4,F)
    places = [-66+i*18.4 for i in range(8)]
    for i,(u,word) in enumerate(zip(places,('РАЦИЯ','АРК','РВ-УМ','РСБН','КПП','НПП','САУ','ТАНГАЖ'))):
        if i == 4:
            sign_red(u,24,13,23,F)
        label(u,41.4,word,(1.9 if len(word) < 6 else 1.66),z=F); switch_(u,24,(straw,straw,forest,straw,straw,straw,maroon,maroon)[i],(1,-1)[i in (3,6)],{0:'NAV'}.get(i),F)
        hoop_(u+9.2,24,26,18,F)
    for i,(u,word) in enumerate(zip(places,('ОБОГР.\nСС','ПУСК\nСС РС','ПИЛОНЫ\n1-2','ПИЛОНЫ\n3-4'))):
        label(u,2.6,word,1.72,z=F); switch_(u,-16,(slate,cherry,slate,slate)[i],(-1,1,1,-1)[i],{1:'MASTER'}.get(i),F)
        hoop_(u+9.2,-16,26,18,F)
    cap_(14,-6,7.4,F); label(37,7.4,'СРЕДН.',1.7,z=F)
    turned(37,-11,[(9.4,F+.1),(9.2,F+1.4),(8,F+1.6)],wall_,24); switch_(37,-11,straw,-1,'LIGHTS',F,slot=False); arc_tag(37,-11,'МАЛЫЙ',14,-100,1.8,70,F,4.4); arc_tag(37,-11,'ПОЛН.',14,100,1.8,60,F,4.4); label(14,8,'АНО',1.9,z=F)
    label(64,3,'САРПП',1.8,z=F); switch_(64,-15,forest,-1,z=F); hoop_(73.4,-15,26,18,F); hoop_(54.6,-15,26,18,F)
    for i,(u,word) in enumerate(zip(places,('ПУШКА','ПРИЦЕЛ','ФКП','СРЗО'))):
        label(u,-39.4,word,1.8 if i != 1 else 1.66,z=F); switch_(u,-58,(cherry,slate,slate,straw)[i],(1,1,-1,-1)[i],None,F); hoop_(u+9.2,-58,26,18,F)
    label(-38,-80,'ВНИМАНИЕ! ПРОВЕРЬ ПРЕДОХРАНИТЕЛИ',1.5,z=F)
    for v,name,word in ((-34,'IFF ON','ВКЛ'),(-54,'IFF CODE','КОД'),(-74,'IFF REPLY','ОТВЕТ')):
        jewel(18,v,bulb(name,GREEN,'1f5a3c'),5.6,F,True,13); label(35,v,word,1.9,z=F)

# Drum of the compass in a case like a drop, over the lower corner.
with facing(1,346,46,24,3,8):
    drop_ = [(28*cos(a),27*sin(a)) for a in [radians(200+i*11) for i in range(20)]]+[(8,42),(-10,46),(-24,38)]
    solid([[(u,v,h) for u,v in ccw(drop_)] for h in (-24,-1)],slate,False); slab(ccw(drop_),brown,0,1.6); chips(ccw(drop_),0,46,(rim,bronze,steel),1.4); scratches(-22,22,-20,36,24,.05,(rim,stain),3)
    hole(2,20,9,9,4.4,0,1.4,brown,shroud,.8); say(2,20,'2',4,.5,white); plug(-14,32,5,5,0)
    n = 60
    loft([[(q*(1-c*(i%2))*cos(i*tau/n),-4+q*(1-c*(i%2))*sin(i*tau/n),h) for i in range(n)] for h,q,c in ((0,15.4,0),(2,15.4,0),(2.4,13.6,.05),(15,13.2,.05),(16.4,11.6,0))],bronze)
    for q in (9,6,3):
        turned(0,-4,[(q,16.45),(q-.7,17.1),(q-1.4,16.45)],bronze,26)
    ring_say(0,-4,'БЛОК 956  N 0415',21,180,1.5,.25,True)

# --- Right: ahead of the seam --------------------------------------------------------------------------------------------------------------------
with low(1):
    quad([(-262.8,0,.5),(-260.4,0,.5),(-260.4,196,.5),(-262.8,196,.5)],shroud,(0,0,1))
    for u,v in ((-330,188),(-268,188),(-268,12),(-268,128)):
        slotted(u,v,3,.2,cast)
    # Sub-bands of the compass.
    turned(-302,160,[(24,.1),(24,1.6),(23,2)],caps,48); disk(-302,160,1.8,23.4,.4,caps,48); z = 2.2
    for r in (22.4,16.4,9.6):
        for i in range(40):
            a, b = i*tau/40, (i+1)*tau/40
            stroke(-302+r*sin(a),160+r*cos(a),-302+r*sin(b),160+r*cos(b),z,.35,engraving)
    for i in range(8):
        a = i*tau/8+tau/16
        stroke(-302+9.6*sin(a),160+9.6*cos(a),-302+22.4*sin(a),160+22.4*cos(a),z,.35,engraving)
        say(-302+19.4*sin(i*tau/8),160+19.4*cos(i*tau/8),('I','II')[i%2],1.9,z); say(-302+13*sin(i*tau/8),160+13*cos(i*tau/8),str(i//2+1),1.9,z)
    pointer(-302,160,48,9.6,z=1.8,h=13); label(-302,131,'ПОДДИАП. АРК',1.9,z=0)
    barrel_(-334,176,5.6,0,15); barrel_(-272,148,5.6,0,15); barrel_(-268,86,4.6,0,11)
    # Self-destruction of the coder.
    block(-332,-272,66,124,-1,4,caps,2.4); chips(pill(-302,95,59,57,2.4,2),4,36,(rim,bronze,steel),1.4)
    push(-322,114,rust,3.4,4,5); turn_say(-322,92,'ВЫКЛ. ЦЕПИ\nВЗРЫВ',1.9,tau/4,4.3); jewel(-322,74,bulb('SELF DESTRUCT',CRIMSON,'5a1d18'),5,4,True,12)
    block(-310,-278,98,120,3.8,7,olive,1.4); block(-306,-282,106,117,6.8,10,yellow,1); switch_(-292,110,white,1,z=8.6,slot=False,tip_=white,k=.8)
    solid([[(-294+u,82+v,h) for u,v in rounded([(-16*k,-13*k),(10*k,-15*k),(18*k,-4*k),(16*k,12*k),(-16*k,13*k)],5,3)] for h,k in ((4,1),(12,1),(17,.9),(18.6,.74))],cherry,False)
    turn_say(-293,82,'ВЗРЫВ',4.2,0,18.8,ink)
    for _ in range(24):
        flake((-294+dice.uniform(-13,13),82+dice.choice((-11.4,10.8)),17.4),(0,0,1),(1,0,0),dice.uniform(.6,4),dice.uniform(.4,1),dice.choice((primer,rust)))
    block(-286,-270,26,46,0,9,mint,2); rod((-278,26,5),(-278,20,8),2.4,steel,10)

# --- Right: fuses behind the shoulder ---------------------------------------------------------------------------------------------------------------
with low(1):
    unit(-256,46,2,192,[(-250,186),(-250,8),(-104,8),(-104,186),(40,186),(40,8)],3,wall_,110,4,kind=lambda u,v,z=3: slotted(u,v,3.4,z,cast))
    worn(-250,40,6,186,170,coats=(primer,faded,grimy,grimy,olive),z=3.2); scratches(-246,40,8,184,50,3.1,(primer,rim),5)
    hole(-106,138,282,92,8,3,4,wall_,deep,1.6)
    names = ('ТОРМ.\nЩИТКИ','ШАССИ\nЗАКРЫЛ.','СИГНАЛ.\nШАССИ','КОНУС\nСТВОРКИ','АВАР.\nПУСК','ОБОГРЕВ\nКСИ','ПРИБОРЫ\nДВИГ.','ТОПЛИВ.\nАВТОМ.','РАДИО\nКОМПАС','АНО\nФАРЫ'), ('КОНТР.\nЛАМП','СИГНАЛ.\nПОДВЕС.','УПРАВЛ.\nСПС','ТАКТИЧ.\nСБРОС','ПИТАНИЕ\nКАБИНЫ','КНОПКА\nСТРЕЛЬБЫ','РСБН\nСОД','АВТОМ.\nАРУ','ТАКТИЧ.\nСБРОС 3-4','ЗАПУСК\nВ ВОЗД.')
    for row,(v0,v1) in zip(names,((174,154),(128,108))):
        block(-244,32,v0-7.4,v0+7.4,3,4.2,caps,1,.3)
        for i,word in enumerate(row):
            u = -230+i*27.6
            say(u,v0,word,min(2.9,23/(.8*max(map(len,word.split('\n'))))),4.4); stroke(u-13.8,v0-7,u-13.8,v0+7,4.4,.4,engraving)
            turned(u,v1,[(7.6,3.2),(7.4,5),(5.8,6),(4.8,4.4)],nickel,18); disk(u,v1,4.6,5,.3,shroud,14)
            with local(u,v1,4.4), local(0,0,0,-.34 if (i*7+v0)%5 else .34,'X'):
                loft([oval(0,0,h,q,q,12) for h,q in ((0,2.4),(4,3),(11,3.5),(13,3),(13.6,1.6))],white)
    for v,h in ((143,22),(97,22)): # Wires that keep the hands off.
        tube(bent([(-246,v,3),(-246,v,h),(32,v,h),(32,v,3)],6,4),1.7,wire,8)
        for u in (-180,-106,-36):
            tube([(u,v,h),(u,v-9,3)],1.5,wire,8)
    block(-126,-86,182,190,3,10,mint,2); slotted(-106,186,4.4,10,cast,False)
    for i,(u,word,live) in enumerate(((-240,'ПО-750\nN1',None),(-220,'ПО-750\nN2',None),(-200,'ОБОГРЕВ\nАКБ',None))):
        label(u,80,word,1.66,z=3); switch_(u,58,straw,-1 if i else 1,live,3); hoop_(u-10,58,27,18,3)
    hoop_(-190,58,27,18,3)
    for j,v in enumerate((62,38)): # Brown caps of the fuses.
        for i in range(8):
            u = -164+i*25.4+j*4
            turned(u,v,[(10.4,3.1),(10,4.6),(8,5)],shroud,18)
            n = 24
            loft([[(u+q*(1-c*(k%2))*cos(k*tau/n),v+q*(1-c*(k%2))*sin(k*tau/n),h) for k in range(n)] for h,q,c in ((3.4,9.6,.0),(6,9.8,.1),(17,8,.1),(18.4,6.8,0),(18.6,5,0))],fuse,False)
            stroke(u-3.6,v,u+3.6,v,18.75,1.3,shroud)
            if j:
                label(u,23.6,('СПО-1А','23С-2А','71С-2А','74С-2А','81С-2А','РВ-2А','АРК-5А','КСИ-5А')[i],1.8,z=3)
    unit(64,206,30,176,z=5,coat=deep,wear=56); label(135,162,'ЩИТОК  ЗЕМЛЯ',2.2,z=5)
    for i in range(4):
        turned(92+i*28,120,[(12,5),(11.6,11),(10,12),(9,6)],cast,26); disk(92+i*28,120,6.4,9,.3,shroud,20)
        for k in range(5):
            rod((92+i*28+4.6*cos(k*tau/5),120+4.6*sin(k*tau/5),6),(92+i*28+4.6*cos(k*tau/5),120+4.6*sin(k*tau/5),11),.9,brass,6)
    bundle([(104,112,12),(104,86,30),(120,50,36),(132,2,40)],6,2.2,[loom,rubber],4); bundle([(148,112,12),(150,80,26),(160,40,32),(166,0,36)],6,2.2,[loom,twine],4)
    unit(228,330,30,160,z=5,coat=wall_,wear=50); hole(279,96,70,76,6,5,4,wall_,caps,1.6); say(279,96,'АПТЕЧКА',3.4,5.6)

# --- Right: under the sill ------------------------------------------------------------------------------------------------------------------------------
with aimed((332,411,-262),normal_(1,0,10)): # Clipboard with the frequencies.
    w, h = 128, 84
    block(-w/2,w/2,-h/2,h/2,-3,0,mint,3,.8); chips(pill(0,0,w-1,h-1,3,2),0,70,(primer,bright,primer),1.6)
    for u in (-1,1):
        solid([[(u*(w/2-1)+d,v,z_) for v,z_ in ((-h/2+3,-2),(h/2-3,-2),(h/2-3,4),(-h/2+3,4))] for d in (-.7,.7)],mint,False)
    with local(1,-1,.3,.012):
        pw, ph = 116, 76
        pts = [(-pw/2,-ph/2),(pw/2-9,-ph/2+1),(pw/2-2,-ph/2+9),(pw/2,ph/2),(-pw/2+2,ph/2)]
        loft([[(*p,z_) for p in pts] for z_ in (0,.5)],sheet_,False)
        cols = (-pw/2+3,-44,-22,8,30,pw/2-4)
        for k,(t,x0,x1) in enumerate(zip(('N','КАНАЛ','АЭРОДРОМ','КУРС','ЧАСТОТА'),cols,cols[1:])):
            say((x0+x1)/2,33,t,1.7,.7,caps)
        for i,coat in ((1,teal_),(3,salmon_)): # Lines marked with a green and a red pencil.
            box(-2,29.5-i*4.85+2.2,.62,pw-9,4.4,.1,coat)
        for i in range(14):
            stroke(cols[0],29.6-i*4.85,cols[-1],29.6-i*4.85,.68,.25,caps)
        for x in cols:
            stroke(x,36,x,29.6-13*4.85,.68,.25,caps)
        for i,town in enumerate(('МИРНЫЙ','СТЕПНАЯ','ОЗЕРНОЕ','ЛЕСНАЯ','КАМЕНКА','ВЫСОКОЕ','СОСНОВКА','РЕЧНАЯ','БОРОВОЕ','ЗАРЕЧЬЕ','ПОЛЕВОЙ','ГОРНЫЙ','ЯСНОЕ')):
            row = ('%d'%(i+1),'%02d'%((i*7)%40+1),town,'%03d'%((i*47+70)%360),'%d.%d'%(118+(i*5)%17,(i*25)%100))
            for t,x0,x1 in zip(row,cols,cols[1:]):
                say((x0+x1)/2,27.1-i*4.85,t,1.45,.7,caps)
        for _ in range(40):
            patch(dice.uniform(-56,52),dice.uniform(-36,36),.56,dice.uniform(.6,5),dice.uniform(.4,2),twine,7)
    for u in (-46,0,46):
        block(u-7,u+7,h/2-8,h/2+2,0,3,steel,1,.6); rivet(u,h/2-2,3,1.8,bright)
    bolt(w/2-8,-h/2+6,0,4.4,bright); bolt(-w/2+8,-h/2+6,0,3.4,bright)
    for u in (-40,44): # Arms down to the wall.
        solid([[(u+a,v,z_) for a,v,z_ in ((-7,-h/2+8,-3.6),(7,-h/2+8,-3.6),(7,-h/2+8,-6),(-7,-h/2+8,-6))]]+[[(u+a,-h/2-30,z_-13) for a,z_ in ((-7,-3.6),(7,-3.6),(7,-6),(-7,-6))]],mint,False)
with aimed((329,664,-347),normal_(1,26,14)): # Smaller card, further ahead.
    block(-24,24,-30,30,-2.4,0,mint,2); chips(pill(0,0,47,59,2,2),0,26,(primer,bright),1.2)
    loft([[(*p,z_) for p in pill(.6,-.6,42,54,.8,1)] for z_ in (.1,.6)],sheet_,False)
    say(0,22.4,'ДЕВИАЦИЯ',1.8,.8,caps)
    for i in range(12):
        stroke(-19,18.6-i*3.7,19,18.6-i*3.7,.75,.25,caps)
    for x in (-19,-4,8,19):
        stroke(x,18.6,x,18.6-11*3.7,.75,.25,caps)
    for i in range(11):
        for x,t in ((-11.5,str(i*30)),(2,'%+d'%((i*5)%7-3)),(13.5,str((i*30+(i*5)%7-3)%360))):
            say(x,16.7-i*3.7,t,1.3,.8,caps)
    block(-9,9,24,31,0,2.6,steel,1,.5)
# Handle that lowers the gear in an emergency, and the hose behind it.
with aimed((331,672,-411),normal_(1,30,16)):
    rod((-2,0,-26),(-2,0,2),4,steel,16); turned(-2,0,[(8,-16),(8,-10),(5,-9)],bronze,20)
    solid([[(u,v,h) for u,v in rounded([(-27*k,-9*k),(20*k,-10.4*k),(29*k,-3*k),(29*k,7*k),(20*k,11*k),(-27*k,10*k)],5,4)] for h,k in ((0,.94),(2,1),(9,1),(11.4,.92))],cherry,False)
    say(-1,.4,'АВАР.\nШАССИ',3.6,11.6)
    for _ in range(40):
        flake((dice.choice((dice.uniform(-25,27),dice.choice((-25,27)))),dice.choice((-8.6,9.2,dice.uniform(-8,8))),11.5),(0,0,1),(1,0,0),dice.uniform(.5,3),dice.uniform(.3,.9),dice.choice((primer,white,rust)))
corrugated([(337,736,-352),(330,716,-358),(326,690,-376),(332,650,-386),(346,614,-376),(353,594,-366)],8.4,rubber,7,18,.86)
with aimed((352,586,-361),(-.5,-.85,.15)):
    loft([oval(0,0,h,q,q,24) for h,q in ((-8,9.6),(0,9.6),(1,11.4),(6,11.4),(7,8),(13,8),(13.4,9.4),(17,9.4),(18,6)) ],cast); bolt(0,0,18,3.6,bright)
tube(arc([(350,578,-352),(346,568,-358),(352,560,-370),(358,566,-384)],6),1.6,wire,8)
with aimed((352,552,-352),normal_(1,14,2)): # White light, brighter to the right.
    block(-22,22,-31,20,-12,0,wall_,6,1.4); chips(pill(0,-5.5,43,50,6,3),0,24,(primer,bright),1.1)
    milled(0,4,12,20,-30,0,flutes=20); label(0,-20,'БЕЛЫЙ ЯРЧЕ\nСВЕТ',2.1,z=0); slotted(-17,15,2.2,0,cast); slotted(17,15,2.2,0,cast)

# The lamp of the right side.
with belt(1,536):
    slab(ccw(pill(-534,16,44,24,4,2)),band_,2.4,2.4); [bolt(-534+u,16+v,2.4,2.2) for u,v in ((-17,7),(17,7),(-17,-7),(17,-7))]
rod((362,534,-407),(344,532,-414),3.8,steel,14)
with local(340,532,-416):
    loft([oval(0,0,7.4*sin(a),max(.3,7.4*cos(a)),max(.3,7.4*cos(a)),18) for a in [radians(-86+i*17.2) for i in range(11)]],mint)
with aimed((335,536,-412),(-.60,.50,-.44)):
    shaded(mint,-.4)
bundle([(343,526,-410),(350,512,-400),(356,498,-404),(360,488,-410)],6,1.5,[twine,loom,cream],4)

# Connector of the hood: brown halves in a bracket, loops of cord above.
with local(0,-4,-15):
    with aimed((343,474,-368),normal_(1,16,4)):
        block(-20,20,-4,1,-24,4,wall_,1.4); block(-21,-18,-16,12,-20,6,wall_,1); block(18,21,-16,12,-20,6,wall_,1)
        for v0,v1,coat in ((2,24,amber_),(-27,-4,amber_)):
            solid([[(u,v,h) for u,h in rounded([(-16*k,-10*k),(16*k,-10*k),(16*k,11*k),(-16*k,11*k)],5,3)] for v,k in ((v0,.96),(v0+1.4,1),(v1-1.4,1),(v1,.94))],coat,False)
        for u in (-10,10):
            rod((u,24,0),(u,31,0),5,soft,16); rod((u,-27,0),(u,-31,0),5.4,amber_,16); slotted(u*1.1,-10,2,11.1,bronze,False); slotted(u*1.1,16,2,11.1,bronze,False)
        say(-9,-20,'–',3.6,11.3,ivory); say(9,-20,'+',3.6,11.3,ivory)
        worn(-15,15,3,23,26,coats=(stain,tar,orange),z=11.2); worn(-15,15,-26,-5,26,coats=(stain,tar,orange),z=11.2)
    tube(arc([(341,484,-337),(338,490,-318),(330,482,-304),(330,462,-306),(338,452,-322),(341,464,-337)],8),2.3,cord,9)
    tube(arc([(343,466,-337),(338,470,-322),(332,452,-310),(333,438,-318),(342,442,-334),(352,452,-346)],8),2.3,cord,9)
    rod((333,470,-309),(333,476,-307),4,steel,12)
    bundle([(341,482,-398),(338,478,-412),(346,464,-416),(354,458,-408),(364,452,-404)],5,1.9,[cream,twine],4,6); bundle([(342,464,-398),(340,458,-408),(350,446,-414),(366,438,-406)],5,1.7,[cream,twine],3,6)

# Throwing off the hood: a long light lever with a red cover at its root.
with aimed((366,0,-366),normal_(1,0,-4)):
    bar_ = [(-452,-7),(-452,9),(-404,10),(-322,2),(-300,-5),(-298,-11),(-306,-13),(-330,-11),(-400,-9)]
    solid([[(u,v,h) for u,v in ccw(bar_)] for h in (4,13,15)],cast,False); chips(ccw(bar_),15,30,(bright,rim),1.2); scratches(-400,-306,-8,4,24,15.1,(bright,rim),4)
    solid([[(u,v,h) for u,v in ccw([(-458,-12),(-458,13),(-396,14),(-392,8),(-394,-12)])] for h in (3,17,19)],cherry,False)
    hole(-426,1,50,15,1.4,19,1.6,cherry,cherry,.8); say(-426,1,'АВАР. СБРОС\nФОНАРЯ',3.3,19.3); block(-456,-440,-4,8,18.8,21,steel,1); chips(ccw([(-458,-12),(-458,13),(-396,14),(-392,8),(-394,-12)]),19,34,(primer,bright),1.3)
    rod((-300,-9,10),(-292,-15,12),2.2,mint,10)
    turned(-384,2,[(8,15),(7.4,18),(4,19.4),(.1,19.8)],cast,20)
# Strut of the hood in its rest: an elbow, the barrel, its red rings.
S = (349,-336)
solid([[(S[0]-3+d,y,z) for y,z in ((376,-346),(388,-352),(392,-366),(380,-372),(371,-364),(362,-344),(346,-338),(344,-328),(360,-326),(372,-330))] for d in (-7,7)],cast,False)
with aimed((S[0]-10.2,382,-360),(-1,0,0)):
    turned(0,0,[(8,0),(7.6,2.4),(4.6,3.8),(.1,4)],steel,20); stroke(-4,1,4,-1,4.1,1,shroud)
with aimed((S[0]-10.2,352,-332),(-1,0,0)):
    turned(0,0,[(5,0),(4.6,1.6),(.1,2.2)],steel,16)
def about_y(rows, coat, n=32):
    solid([[(S[0]+q*cos(i*tau/n),y,S[1]+q*sin(i*tau/n)) for i in range(n)] for y,q in rows],coat)
about_y([(348,6),(346,9.6),(330,10),(328,12),(288,12)],tube_); about_y([(288,12),(287,13.6),(280,13.6),(279,11.4)],tube_); about_y([(279,11.6),(272,11.6),(272,12.4),(268,12.4)],tube_); about_y([(268,12.5),(263,12.5)],orange); about_y([(263,12.3),(222,12.3)],tube_); about_y([(222,12.5),(216,12.5)],orange); about_y([(216,12.2),(212,12),(210,9.4)],tube_)
for _ in range(46):
    a, y = dice.uniform(1.8,4.2), dice.uniform(214,344)
    n = Vector((cos(a),0,sin(a)))
    flake(Vector((S[0],y,S[1]))+n*(12.45 if y < 328 else 10.1),n,(0,1,0),dice.uniform(.6,6),dice.uniform(.2,.6),dice.choice((rim,iron,bright)))
solid([[(S[0]-2+d,y,z) for y,z in ((318,-346),(296,-346),(290,-360),(300,-364),(314,-358))] for d in (-5,5)],cast,False)
with aimed((S[0]-7.2,306,-354),(-1,0,0)):
    turned(0,0,[(5.4,0),(5,2),(.1,3)],iron,16)
with upper(1): # Red notice and the number of the jet.
    with local(-160,-46,1):
        loft([[(*p,h) for p in pill(0,0,70,40,2,2)] for h in (0,.9)],cherry,False); lined(pill(0,0,65,35,2,2),1.1,.5); say(0,0,'ВЫНИМАЯ ЗЕМНЫЕ\nШПИЛЬКИ, ПРОВЕРЬ\nИХ ЦЕЛОСТНОСТЬ',2.9,1.2); [rivet(u,v,.9,1.5,steel) for u in (-32,32) for v in (-17,17)]
        for _ in range(40):
            flake((dice.uniform(-34,34),dice.choice((-19,19,dice.uniform(-18,18))),1),(0,0,1),(1,0,0),dice.uniform(.6,3.4),dice.uniform(.3,1),dice.choice((primer,rust,rust)))
    say(-62,-56,'N 210415',5,.3,caps)
# Plate with its rivets on the long member, and the cable of the hood lock.
with belt(1,0):
    slab(ccw(pill(-232,16,150,30,3,2)),band_,1.6,1.6); chips(ccw(pill(-232,16,149,29,3,2)),1.6,60,(primer,bright),1.2)
    for i in range(18):
        u, v = -298+i*7.9, (6,15,25)[i%3]+dice.uniform(-.8,.8)
        turned(u,v,[(4,1.6),(3.7,2.7),(2.4,3.6),(.1,3.9)],cast if i%5 else band_,10)
    turned(-330,14,[(8,0),(7.6,1.6),(4,2)],steel,20); slotted(-330,14,3,2,steel,False)
tube(arc([(366,344,-394),(360,330,-400),(357,314,-412),(358,296,-426),(362,278,-434),(368,262,-437)],8),3,loom,10); rod((365,270,-435.6),(371,252,-438),5,mint,18); rod((367,264,-436.4),(368.6,259,-437),6.4,steel,6)

# --- Right: the shelf ----------------------------------------------------------------------------------------------------------------------------------------
with shelf(1):
    stroke(-262,3,-262,122,.35,1.6,shroud)
    # Red light of the instruments, the supply of air.
    milled(-694,29,8.6,13,-40,.2); label(-694,13,'КРАСН. СВЕТ',1.6,z=0); barrel_(-716,27,4.4,0,11)
    slab(ccw([(-676,14),(-636,12),(-636,52),(-652,54),(-676,36)]),mint,2,2); chips(ccw([(-676,14),(-636,12),(-636,52),(-652,54),(-676,36)]),2,24,(primer,bright),1.1)
    cap_(-667,29,6,2); label(-649,27,'ОСН.\nВОЗД.\nСИСТ.',1.7,z=1.6); barrel_(-645,45,4.4,2,11)
    with local(-600,42,0):
        z = dial(0,0,25,0,4)
        for a0,a1,coat in ((-172,-120,lens),(-120,-60,yellow),(-60,-14,lens),(14,60,lens),(60,120,yellow),(120,172,blue_)): # Coloured rim.
            for a in range(a0,a1,7):
                p, q = radians(a), radians(min(a1,a+7))
                plank([(25.9*sin(p),25.9*cos(p),5.16),(25.9*sin(q),25.9*cos(q),5.16),(27.7*sin(q),27.7*cos(q),5.2),(27.7*sin(p),27.7*cos(p),5.2)],coat)
        left = lambda v: -165+v
        right = lambda v: 165-v
        for turn in (left,right):
            ticks(0,0,z,24.4,[turn(v) for v in range(0,151,50)],5,1.2); ticks(0,0,z,24.4,[turn(v) for v in range(0,151,10) if v%50],3,.55)
            ring_of(0,0,z,15.4,[(turn(v),str(v//10)) for v in (50,100,150)],3)
        say(0,10.4,'ВОЗДУХ',1.7,z); say(-9.6,-9.4,'СЕТЬ',1.5,z); say(9.6,-9.4,'АВАР.',1.5,z); say(0,-20,'КГ/СМ²',1.3,z)
        pin('AIR',0,0,z,20,2); pin('RESERVE',0,0,z+.9,18,1.6)
    for u,v in ((-632,20),(-570,22),(-570,68)):
        slotted(u,v,2.2,0,cast)
    # Plate with the nine guarded switches.
    edge_ = [(-560,11),(-326,11),(-326,110),(-420,110),(-470,92),(-548,82),(-560,70)]
    edge_ = rounded(edge_,7,3)
    field_(edge_,3,[(-554,17),(-332,17),(-332,104),(-420,103),(-548,75),(-442,17)],wall_,90,5,lambda u,v,z=3: slotted(u,v,2.4,z,cast))
    worn(-556,-330,14,104,110,coats=(primer,faded,grimy,bright),z=3.2); scratches(-550,-332,14,100,40,3.05,(primer,rim),4)
    for u,v,word,coat,live in ((-516,26,'НАСОС\nБАКОВ',straw,None),(-516,52,'НАСОС\n3 ГР.',straw,None),(-510,76,'НАСОС\nРАСХ.',straw,None),
            (-458,26,'ГИРО\nКПП РЛС',straw,None),(-458,52,'ДА-200\nГИРО НПП',straw,None),(-454,78,'АВАР.\nПРЕОБР.',cherry,None),
            (-402,26,'АККУМ.\nБОРТ',maroon,'BATTERY'),(-402,54,'ГЕНЕР.\n=',maroon,'GENERATOR'),(-354,26,'ПУСК\nУСКОР.',straw,None),(-354,54,'СБРОС\nУСКОР.',straw,None),(-358,84,'ГЕНЕР.\n~ 115 В',straw,None)):
        if coat == cherry:
            sign_red(u,v,24,20,3)
        label(u-26,v,word,1.9 if max(map(len,word.split('\n'))) < 7 else 1.6,z=3,coat=cherry if coat == cherry else None)
        with local(u,v,0,-tau/4): # They are thrown across the shelf.
            switch_(0,0,maroon if coat == cherry else coat,1,live,3,k=.94)
        hoop_(u,v-11.4,25,17,3,turn=tau/4)
    for u,v in ((-430,88),(-384,82),(-484,82)):
        cap_(u,v,6.4,3)
    # Dimmer of the instruments and the button that cuts the boosters.
    with local(-294,66,0):
        arc_tag(0,0,'ПРИБОРН. ДОСКА',22,-36,1.7,104,0,6); arc_tag(0,0,'ЯРЧЕ',22,44,1.7,40,0,6)
        loft([oval(0,0,h,q,q,32) for h,q in ((0,13),(6,13),(7,11.6))],soft)
        with local(0,0,0,-.5):
            bar_ = [(-5,-12),(5,-12),(6.4,6),(1.6,18),(-1.6,18),(-6.4,6)]
            loft([[(u*k,v*e,h) for u,v in bar_] for h,k,e in ((5,1.1,1),(19,1,.97),(21.4,.72,.9))],soft,False); disk(0,-3,22,3.4,1,lens,14); stroke(0,3,0,15,21.7,1.3,ink)
    turned(-284,103,[(11,.1),(10.6,7),(8.6,9),(7.4,8)],soft,28); loft([oval(-284,103,h,q,q,20) for h,q in ((2,7),(11,6.6),(12.4,4.6))],soft); disk(-284,103,12.7,3.6,.5,white,14)
    note(-287,26,42,30,'ОТКЛ. БУ-45\nОТ БУСТЕР.\nСИСТЕМЫ',3.1,0,cut=2)
    for u,v in ((-318,118),(-268,14),(-268,118)):
        slotted(u,v,3,0,cast)
    # Behind the seam.
    barrel_(-246,108,6.4,0,15)
    with local(-222,58,0):
        arc_tag(0,0,'ПУЛЬТЫ',22,-30,1.8,64,0,6); arc_tag(0,0,'ЯРЧЕ',22,36,1.8,44,0,6)
        loft([oval(0,0,h,q,q,32) for h,q in ((0,13),(6,13),(7,11.6))],soft)
        with local(0,0,0,.4):
            loft([[(u*k,v*e,h) for u,v in [(-5,-12),(5,-12),(6.4,6),(1.6,18),(-1.6,18),(-6.4,6)]] for h,k,e in ((5,1.1,1),(19,1,.97),(21.4,.72,.9))],soft,False); disk(0,-3,22,3.4,1,lens,14); stroke(0,3,0,15,21.7,1.3,ink)
    for v,word in ((88,'ПВУ-2'),(48,'ПВУ-1')):
        turned(-178,v,[(9.4,.1),(9,8),(7.4,9.6),(6.4,8)],umber,26); loft([oval(-178,v,h,q,q,20) for h,q in ((2,6.2),(11,6),(12,4.4))],umber)
        for q in (4.4,2.8,1.4):
            turned(-178,v,[(q,12.05),(q-.4,12.5),(q-.8,12.05)],bronze,18)
        label(-178,v+15,word,1.8,z=0)
    label(-156,68,'КОНТРОЛЬ СОД',1.6,tau/4,0); pointer(-126,66,-60,12,z=0,h=15); arc_tag(-126,66,'КОНТРОЛЬ СТВОРОК',19,0,1.5,150,0,5)
    for u,v in ((-250,14),(-150,14),(-40,14),(-40,112),(-150,112),(120,14),(120,112)):
        slotted(u,v,3,0,cast)
    block(-96,-50,40,96,-1,20,mint,5,2.4); chips(pill(-73,68,44,54,5,3),20,40,(primer,bright),1.4); say(-73,76,'РЕГУЛИР.\nНАПРЯЖ.',2,20.3); slotted(-73,54,4,20,cast)
    unit(-26,104,22,104,z=3,coat=black,wear=50); say(39,90,'ЩИТОК КИСЛОРОДА',2.2,3.3); knob_(8,58,11,15,30); knob_(44,58,11,15,-50); cap_(76,58,8); cap_(76,36,6)
    block(150,300,20,104,-1,26,deep,4,2); chips(pill(225,62,149,83,4,3),26,60,(primer,bright),1.5); say(225,62,'КАРТЫ',5,26.3)

# --- Right: side of the shelf ----------------------------------------------------------------------------------------------------------------------------------
with inboard(1,560): # White pull of the cabin air.
    rod((-556,-674,-6),(-556,-674,14),3,steel,14); loft([oval(-556,-674,h,q,q,18) for h,q in ((13,4.4),(15,7.4),(24,8),(28,6.4),(29.4,3))],white)
    label(-590,-676,'ОТКР.',1.5,z=0); label(-524,-676,'ЗАКР.',1.5,z=0)
with inboard(1):
    label(-330,-674,'ПРИ СНЯТИИ РУЧКИ ПОСТАВЬ КРАН В ПОЛОЖЕНИЕ «ОТКРЫТО»',1.7,z=0); label(-180,-674,'НЕ ОПИРАТЬСЯ!',2.2,z=0,coat=cherry)
# --- Stick -------------------------------------------------------------------------------------------------------------------------
FOOT = (0,400,-898)
LEAN = radians(18) # The buttons look back and up at the pilot.


def drum(p, x, y, r, z0, z1, e=2):
    """Round barrel along the third axis, its edges rounded by `e`."""
    q, w = np.hypot(p[:,0]-x,p[:,1]-y)-r+e, abs(p[:,2]-(z0+z1)/2)-(z1-z0)/2+e
    return np.minimum(np.maximum(q,w),0)+np.hypot(np.maximum(q,0),np.maximum(w,0))-e


def brick_(p, low, high, e=3):
    """Box with rounded edges."""
    low, high = np.array(low,float), np.array(high,float)
    d = abs(p-(low+high)/2)-(high-low)/2+e
    return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0)-e


def head(p):
    f = melt(drum(p,5,8,20.4,-41,22,3),drum(p,-19,-4,15.8,-37,19,2.4),3)
    f = melt(f,brick_(p,(-27,-36,-24),(22,0,15),5),7)
    f = melt(f,bone(p,(18,-12,-4),(28,-14,8),12,12),6)
    return melt(f,bone(p,(0,-18,-10.4),(0,-50,-20.8),21.4,20.6),8)


def grip_(z):
    """Radius of the grip and how far it bends back at a height."""
    k = max(0,(z-392)/112)
    return 20.6+1.5*sin(k*tau/2)-.5*k, -4*k*k


def worn_round(z0, z1, r, n, coats):
    """Bare spots round a turned part."""
    for _ in range(n):
        a = dice.uniform(0,tau)
        flake((r*cos(a),r*sin(a),dice.uniform(z0,z1)),(cos(a),sin(a),0),(-sin(a),cos(a),dice.uniform(-.4,.4)),dice.uniform(.5,3.4),dice.uniform(.3,1),dice.choice(coats))


with local(*FOOT):
    turned(0,0,[(72,-5),(72,-1),(70,0),(56,0),(54,3),(50,3)],wall_,48)
    for i in range(10):
        bolt(64*cos(i*tau/10+.2),64*sin(i*tau/10+.2),0,3.6,cast)
with part('Stick',*FOOT):
    gathered([(2,53,1),(8,54,6),(26,50,11),(46,44,12),(66,36,9),(84,31,5),(96,27.8,1.2),(104,30,3.6),(110,26,.6)],boot,84,(0,0),3)
    for z,r in ((95,28.4),(98.4,28.4)):
        tube([(r*cos(i*tau/24),r*sin(i*tau/24),z+.7*sin(i*tau/24)) for i in range(25)],1.6,twine,6)
    turned(0,0,[(23,60),(23,318),(25,320),(25,326),(23,328)],black,40); worn_round(112,316,23.1,70,(rim,iron,steel))
    for z in (136,250): # Clamps of the wires.
        turned(0,0,[(23.2,z),(24.6,z+.6),(24.6,z+9.4),(23.2,z+10)],iron,36)
        with aimed((-17.4,-17.4,z+5),(-1,-1,0)):
            bolt(0,0,-.2,3,steel)
    bundle([(-15,-20,108),(-16,-20,180),(-15,-20,250),(-14,-21,316)],5,1.7,[loom,rubber,cord],4,3)
    with aimed((0,-23,208),(0,-1,.05)):
        tag_ = [(x,y) for x,y in pill(0,0,19,13,1.4,2)]
        loft([[(*p,h) for p in tag_] for h in (-1,.5)],caps,False); say(0,0,'РУС',3.4,.7)
    # Cup that the grip stands in.
    turned(0,0,[(23,326),(29,329),(30,331),(30,346),(28.6,348),(28.6,352),(31.6,354),(32.6,357),(32.6,378),(31.4,381),(30.8,390)],black,56)
    turned(0,0,[(30.8,389),(33,390),(33.4,392),(33.2,397),(31.6,399.4),(28,399.6),(25.6,397),(24.4,388),(20,384)],bronze,56)
    for i in range(24):
        a = i*tau/24
        with aimed((32.4*cos(a),32.4*sin(a),367.5),(cos(a),sin(a),0)):
            box(0,0,-.6,2.2,17,1.3,iron if i%7 else steel,.3)
    worn_round(331,345,30.1,44,(rim,steel,bronze)); worn_round(357,378,32.8,50,(rim,steel)); worn_round(391,397,33.4,46,(bright,steel,brass,black))
    for i in range(3):
        a = -tau/4+(i-1)*1.2
        with aimed((30*cos(a),30*sin(a),338.5),(cos(a),sin(a),0)):
            slotted(0,0,3,-.3,steel,False)
    # Grip: a weave pressed in plastic, brown where the hand polishes it.
    n, rows = 78, []
    for k in range(79):
        z = 380+k*1.62
        r, back = grip_(z)
        rows.append([((r+(.5 if (i+k//2*2)%3 == 0 and k%2 else -.32))*cos((i+.5*(k%4 > 1))*tau/n),back+(r+(.5 if (i+k//2*2)%3 == 0 and k%2 else -.32))*sin((i+.5*(k%4 > 1))*tau/n),z) for i in range(n)])
    first = len(vertices)
    vertices.extend(frame_() @ Vector(q) for row in rows for q in row)
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            high = k%2 == 0 and (i+(k+1)//2*2)%3 == 0 or k%2 and (i+k//2*2)%3 == 0
            face([first+k*n+i,first+k*n+j,first+(k+1)*n+j,first+(k+1)*n+i],hide if high else pitted,True)
    # Lever of the wheel brakes, long and bent, by the left.
    path = bent([(-27,14,378),(-36,18,424),(-46,24,466),(-45,28,496),(-52,34,530),(-53,34,548)],9,4)
    row = []
    for i,q in enumerate(path):
        d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        u = Vector((.45,-.89,0)); u = (u-d*u.dot(d)).normalized(); v = d.cross(u)
        k = .55 if i in (0,len(path)-1) else 1
        row.append([q+v*a*k+u*b*k for a,b in ((-5.4,-2.2),(-3.8,-3),(3.8,-3),(5.4,-2.2),(5.4,2.2),(3.8,3),(-3.8,3),(-5.4,2.2))])
    solid(row,black,False)
    for _ in range(60):
        i = dice.randrange(len(path)-1); d = (path[i+1]-path[i]).normalized()
        u = Vector((.45,-.89,0)); u = (u-d*u.dot(d)).normalized(); v = d.cross(u)
        flake(path[i].lerp(path[i+1],dice.random())+v*dice.choice((-4.4,4.4,dice.uniform(-3,3)))+u*(2.75),u,d,dice.uniform(.6,4),dice.uniform(.3,.8),dice.choice((rim,iron,steel)))
    with aimed((-30,14,380),(-.9,-.4,0)):
        block(-8,8,-10,12,-8,3,black,2); bolt(0,2,3,4.4,steel)
    # Head, in its own axes: right, up, and back to the pilot.
    with aimed((0,-4,534),(0,-cos(LEAN),sin(LEAN)),(0,sin(LEAN),cos(LEAN))):
        sculpt(head,(-44,-52,-46),(46,34,30),1.7,black)
        at = lambda q: Vector(q)-Vector(slope_of(head,np.array([q],float))[0])*float(head(np.array([q],float))[0])
        def mark(q, out, up, title, size, coat=None): # Word that lies on the metal.
            q = at(q)
            with aimed(q+Vector(out)*.25,out,up):
                say(0,0,title,size,.1,ink if coat is None else coat)
        mark((5,28.4,-9),(0,1,0),(0,0,-1),'ТРИММЕР',3.6)
        mark((-32,4,-3),(-.80,.6,0),(.6,.8,0),'ВЫКЛ',3.4); mark((-34.6,-1.6,-3),(-.95,.3,0),(.3,.95,0),'АП',3.4)
        mark((25.4,8,-12),(1,0,0),(0,1,0),'ПРИВЕД.',2.6); mark((24.6,3.6,-12),(1,-.2,0),(.2,1,0),'К ГОРИЗ.',2.6)
        for _ in range(230): # Worn edges, and old red paint in the scratches.
            side = dice.random()
            q = (dice.uniform(-36,26),dice.uniform(-4,30),dice.choice((20,-39,dice.uniform(-38,20)))) if side < .6 else (dice.choice((-28,23)),dice.uniform(-34,0),dice.uniform(-22,14))
            p_ = np.array([q],float); g = Vector(slope_of(head,p_)[0]); q = Vector(q)-g*float(head(p_)[0])
            p_ = np.array([q[:]],float); g = Vector(slope_of(head,p_)[0]); q = q-g*float(head(p_)[0])
            if abs(float(head(np.array([q[:]],float))[0])) < .3:
                flake(q+g*.06,g,(0,dice.uniform(-.3,.3),1),dice.uniform(.5,3.6),dice.uniform(.3,.9),dice.choice((rim,iron,steel,rust,rim)))
        # Trim: a toothed silver rocker over a black dome.
        turned(5,8,[(19.6,21),(19.8,23),(18.6,26.4),(15,30),(9,32.6),(.1,33.6)],soft,44)
        curve = [(8+21.6*sin(a),12.6+21.6*cos(a)*1.02) for a in [radians(-62+i*124/28) for i in range(29)]]
        top = [(y+(1.5 if i%2 else 0)*sin(radians(-62+i*124/28)),z+(1.5 if i%2 else 0)*cos(radians(-62+i*124/28))) for i,(y,z) in enumerate(curve)]
        low = [(8+19.2*sin(radians(-62+i*124/28)),12.6+19.2*cos(radians(-62+i*124/28))) for i in range(29)]
        solid([[(x,y,z) for y,z in top+low[::-1]] for x in (11,-1)],bright,False)
        # Red button that lets the autopilot go.
        turned(-19,-4,[(15.8,18),(15.6,20),(13.4,20.6)],black,40)
        loft([oval(-19,-4,h,q,q,40) for h,q in ((18,13),(21,13.6),(24,13.6),(25,12.5),(26.4,12.5),(27.4,13.4),(36,13),(39,12),(40.4,10))],cherry)
        turned(-19,-4,[(6.6,40.5),(6.2,41.2),(5.4,40.6)],iron,24); disk(-19,-4,40.9,5.2,.4,white,20)
        for _ in range(46):
            a, h = dice.uniform(0,tau), dice.choice((27.6,38.6,dice.uniform(28,38)))
            flake((-19+13.35*cos(a)*(1-.006*(h-27)),-4+13.35*sin(a)*(1-.006*(h-27)),h),(cos(a),sin(a),.1 if h < 38 else .9),(-sin(a),cos(a),0),dice.uniform(.5,2.6),dice.uniform(.3,.8),dice.choice((rust,primer,rust,orange)))
        # Button that brings the jet level, in its deep ring.
        turned(29,-14,[(11,6),(14.6,11),(15.8,13),(15.8,23),(14.8,24.6),(13,24.4),(12.4,19)],umber,44); turned(29,-14,[(12.6,19),(11.8,21.4),(10,22),(8.8,21.4),(8.6,19)],bright,36)
        loft([oval(29,-14,h,q,q,30) for h,q in ((17,7.8),(22,7.8),(23.2,6.8))],cast); turned(29,-14,[(5,23.3),(4.6,23.9),(3.8,23.3)],iron,24); disk(29,-14,23.5,3,.3,shroud,14)
        for _ in range(26):
            a = dice.uniform(0,tau)
            flake((29+14.9*cos(a),-14+14.9*sin(a),24.7),(cos(a)*.3,sin(a)*.3,1),(-sin(a),cos(a),0),dice.uniform(.6,3),dice.uniform(.3,.8),dice.choice((steel,bronze,rim)))
        # Lug with the button that locks the target, a screw under it.
        solid([[(x,y,h) for x,y in rounded([(-9.6*k+4,-20),(-10.4*k+4,-34),(-5*k+4,-45),(5*k+4,-45),(10.4*k+4,-34),(9.6*k+4,-20)],3,3)][::-1] for h,k in ((20,.96),(18.6,1),(8,1))],black,False)
        turned(4,-27,[(8,20.1),(7.6,23),(6,23.6),(5.4,21)],steel,28); loft([oval(4,-27,h,q,q,20) for h,q in ((20,4.8),(24.6,4.6),(25.4,3.8))],cast); disk(4,-27,25.7,1.8,.3,shroud,12)
        slotted(4,-39,3.8,20,bronze)
        # Launch of the rockets: a small button, and its red flap swung aside.
        solid([[(x,y,z) for x,y in ((-50,-15),(-24,-13),(-24,-33),(-48,-30))] for z in (2,5)],black,False); rod((-37,-22,4),(-37,-22,8.4),5,steel,18); disk(-37,-22,9.4,3.4,1.4,white,16); turned(-37,-22,[(5,8),(4.6,9),(3.6,8.6)],iron,18)
        flap = [(-49,0),(-56,2.4),(-63,1.6),(-69,-2.4)]
        solid([[(x,-31+k*.5,z),(x,-11-k*.7,z),(x-.3,-11-k*.7,z-1.5),(x-.3,-31+k*.5,z-1.5)] for k,(x,z) in enumerate(flap)][::-1],cherry,False)
        with aimed((-59.4,-21,2.4),(-.1,0,1),(0,1,0)):
            say(0,0,'ПУСК',4.2,.4)
        rod((-49.4,-33,-.4),(-49.4,-10,-.4),1.7,steel,10)
        for _ in range(24):
            flake((dice.uniform(-67,-51),dice.choice((-29.8,-12.4)),2.4),(-.1,0,1),(1,0,0),dice.uniform(.5,2.6),dice.uniform(.3,.8),dice.choice((rust,primer,bright)))
        # Trigger of the gun, folded up ahead of the grip.
        solid([[(-5.4+1,y,z-d),(6.4,y,z-d),(6.4,y,z+d),(-4.4,y,z+d)] for y,z,d in ((-8,-43,3.4),(-16,-47,3),(-34,-51,2.6),(-52,-56,2.4),(-66,-64,2),(-70,-68,1.4))][::-1],iron,False)
        rod((-8,-9,-43),(10,-9,-43),3.4,steel,14)
    bundle([(6,16,504),(10,22.6,480),(12,24.4,440),(12,22,400),(10,20,384)],3,1.5,[loom,rubber],3,1)
# --- What nobody can see, and the file -------------------------------------------------------------------------------------
def drop_unseen(reach_=(130,150,80), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing; only the stick, which
    leans by a few degrees, loses what it hides itself."""
    places = lambda k: [Vector((x*k,y*k+ahead,z*k)) for ahead in (0,shape.EYES) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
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
target = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else Path(__file__).with_suffix('.glb')
build('Fishbed side consoles', str(target), 'Fishbed', lit=True, ahead=shape.EYES)

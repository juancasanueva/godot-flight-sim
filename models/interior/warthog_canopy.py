"""A-10C canopy bow, windscreen posts and the instruments they carry. Run from repo root in Blender."""
from math import cos, sin, tau, radians, atan2, hypot
from pathlib import Path
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

# The jet's own dark, brownish grey instead of the blue-grey of the kit.
for coat,rgb in [(frame,'716c65'),(rim,'57524d'),(panel,'484440'),(hood,'2f2d2b'),(key,'9b968d')]:
    recolor(coat,rgb)
steel = paint('Nickel', '8d9290', .10, .5, .4)
sill = paint('Anodized sill', '46413c', .10, .2, .62)
seal = paint('Rubber', '14171a', .08, .0, .85)
bare = paint('Phosphate', '77736c', .10, .2, .6)


def sweep(path, section, color, across):
    """Run a closed section along a path. `across(p, tangent)` gives its first axis."""
    rings = []
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = across(p,d)
        u = (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rings.append([p+u*a+v*b for a,b in section])
    loft(rings,color,len(section) > 6)


def slab(w, h, r):
    a,b = w/2, h/2
    return [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]


def bow_point(t):
    """Right half of the bow: 0 at the sill, 1 at the crown."""
    if t < .38:
        k = t/.38
        return (446-6*k, 362-302*k, 612-14*k)
    a = (t-.38)/.62*tau/4
    p = 2/2.7
    return (440*cos(a)**p if a < 1.5707 else 0, 60-342*sin(a)**p, 598-14*sin(a))


half = [bow_point(i/30) for i in range(31)]
bow = half+[(-x,y,z) for x,y,z in half[-2::-1]]
hub = Vector((0,60,598))
outward = lambda p,d: Vector((p.x, p.y-60 if p.y < 60 else 0, 0))
sweep(bow,slab(42,54,5),sill,outward)
# A thin worn lip on the edge that faces the pilot, and the seal behind it.
for r,z,color,size in [(-19,-28,steel,(3,2.4,.4)),(20,-28,bare,(3.4,3,.5)),(0,30,seal,(50,10,3))]:
    shifted = []
    for p in bow:
        u = outward(Vector(p),None).normalized()
        shifted.append(tuple(Vector(p)+u*r+Vector((0,0,z))))
    sweep(shifted,slab(*size),color,outward)
# Domed bolts, evenly spaced along the band.
run, last = 0, Vector(bow[0])
for p in bow[1:]:
    p = Vector(p)
    step = (p-last).length
    while run+step > 58:
        t = (58-run)/step
        last = last+(p-last)*t
        step = (p-last).length
        run = 0
        x,y,z = last
        rod((x,y,z-29),(x,y,z-26),10.6,sill,20)
        rod((x,y,z-32.5),(x,y,z-29),7.4,bare,20,10)
    run += step
    last = p

for s in (-1,1):
    # Windscreen post: a deep web with a rib every few centimetres and a pale seal.
    low, top = Vector((s*186,172,1008)), Vector((s*178,-268,600))
    side = lambda p,d: Vector((s,0,.35))
    path = [low+(top-low)*i/8 for i in range(9)]
    sweep(path,slab(30,46,4),sill,side)
    sweep([p+Vector((-s*18,0,-6)) for p in path],slab(4,30,1),bare,side)
    sweep([p+Vector((s*17,0,4)) for p in path],slab(6,34,2),seal,side)
    for i in range(1,15):
        p = low+(top-low)*i/15
        d = (top-low).normalized()
        sweep([p-d*3+Vector((-s*4,0,-20)),p+d*3+Vector((-s*4,0,-20))],slab(20,12,1.5),hood,side)
    # Foot of the windscreen, from the nose to the canopy sill.
    foot = [(s*x,y,z) for x,y,z in [(0,172,1030),(186,174,1006),(290,198,930),(360,242,830),(410,302,720),(440,356,612)]]
    for (p,q) in zip(foot,foot[1:]):
        rod(p,q,11,sill,12)
    # Below it the skin flares out, clear of the outer panels.
    skirt = len(verts)
    for x,y,z in foot:
        out = s*max(abs(x),480 if z < 900 else 0)
        verts.extend([(x,y,z),(out,y+45,z+25),(out,y+520,z+25)])
    for i in range(0,3*len(foot)-3,3):
        for j in (0,1):
            face_ids((skirt+i+j,skirt+i+j+1,skirt+i+j+4,skirt+i+j+3),seal)
    # Canopy sill with its worn edge, hooks and rub strip.
    rail = [(s*x,y,z) for x,y,z in [(446,366,612),(450,372,200),(450,380,-460)]]
    sweep(rail,slab(50,30,6),sill,lambda p,d: Vector((s,0,0)))
    sweep([Vector(p)+Vector((-s*23,-14,0)) for p in rail],slab(6,5,1.4),bare,lambda p,d: Vector((s,0,0)))
    sweep([Vector(p)+Vector((s*8,-17,0)) for p in rail],slab(20,6,2),seal,lambda p,d: Vector((s,0,0)))
    for i in range(9):
        z = 520-i*110
        rod((s*424,368+i*1.4,z),(s*419,368+i*1.4,z),6,bare,14)

# Header where the posts meet the bow.
header = [(-170,-262,598),(-90,-277,592),(0,-281,590),(90,-277,592),(170,-262,598)]
sweep(header,slab(34,40,5),sill,lambda p,d: Vector((0,1,0)))

# Accelerometer and standby compass hang from the posts, with the indexers under them.
Z = 660
for s in (-1,1):
    x, y = s*141, -84
    plate([(s*(141+a),b) for a,b in [(-30,-48),(8,-96),(46,-120),(46,-30),(36,40),(26,48),(-14,48),(-30,34)]],Z+8,16,sill)
    box(x,y,Z,68,64,34,hood,6,bevel=3)
    corners(x,y,Z,28,26,2.6)
    box(x-s*2,-30,Z+4,36,31,24,black,3,bevel=1)
    box(x-s*2,-47,Z-6,40,3,34,hood,1)
    for u in (-19,19):
        box(x-s*2+u,-30,Z-3,2.6,31,20,hood,.8)

x, y = -141, -84
disc(x,y,Z-1,26,black,3)
ring(x,y,Z-3,28,3.4,boot,4)
disc(x,y,Z-1.6,25,face,1)
g = lambda v: radians(248+v*22.9)
for i in range(-8,21):
    a = g(i/2)
    r = 24
    k = .82 if i%2 == 0 else .9
    line(x+sin(a)*r*k,y-cos(a)*r*k,x+sin(a)*r,y-cos(a)*r,Z-1.8,white,.8 if i%2 == 0 else .5)
    if i%4 == 0:
        label(x+sin(a)*r*.62,y-cos(a)*r*.62,Z-1.6,str(i//2),5,white)
label(x,y-6,Z-1.6,'ACCELERATION',2.2,white)
label(x,y+7,Z-1.6,'G UNITS',2.2,white)
for name,z,w,color in [('G PEAK',Z-3.4,1.1,ivory),('G',Z-4.6,1.9,white)]:
    first = len(faces)
    plate([(x-w,y+5),(x+w,y+5),(x+w*.7,y-16),(x,y-22),(x-w*.7,y-16)],z,.6,color)
    if name == 'G':
        disc(x,y,z-.8,3.4,rim,1.4)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))
disc(x-25,y+24,Z-5,4,steel,5)

x = 141
ring(x,y,Z-3,29,4,boot,5)
disc(x,y,Z-1,26,black,3)
for v in (-18,18):
    box(x,y+v,Z-3,34,8,3,sill,1)

# Approach indexer on the left, refuelling lights on the right.
x = -139
ring(x,-30,Z+3,4.4,1.2,paint('AoaOnSpeed','2c6531'))
for v,mat in [(1,paint('AoaLow','ffd761',1.8)),(-1,paint('AoaHigh','832b25'))]:
    for u in (-1,1):
        line(x,-30+v*6.6,x+u*4.6,-30+v*12,Z+2.6,mat,1.5)
for i,(name,word,col) in enumerate([('Ready','READY','786f96'),('Air','LATCH','397b55'),('Disconnect','DISC','92322a')]):
    label(139,-39+i*9,Z+3,word,4.4,paint('Refuel'+name,col))

# Manual canopy handle and its placard on the right sill.
for dz in (-15,15):
    rod((424,384,470+dz),(400,340,470+dz),5,yellow,14)
rod((400,340,452),(400,340,488),6,yellow,18)
box(421,420,452,6,66,42,yellow,3)
box(416.6,414,458,4,44,30,boot,2)
rod((417,404,473),(413,404,473),7,steel,6)

build('Warthog canopy', 'models/interior/warthog_canopy.glb', 'Warthog_canopy', station='seat')

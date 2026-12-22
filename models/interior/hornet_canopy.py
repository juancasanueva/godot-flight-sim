"""F/A-18F canopy bow, its mirrors' frames, windscreen foot and sills. Run from repo root in Blender."""
from math import cos, sin, tau
from pathlib import Path
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

for coat,rgb in [(frame,'4a525c'),(rim,'464b52'),(panel,'2a2d31'),(hood,'1f2124'),(key,'a9b1bb'),(boot,'17191b')]:
    recolor(coat,rgb)
steel = paint('Nickel', '8d949c', .10, .5, .4)
sill = paint('Anodized sill', '24272b', .10, .2, .62)
seal = paint('Rubber', '14171a', .08, .0, .85)
shroud = paint('Shroud', '08090a', .02, .0, .95)
bare = paint('Phosphate', '6f7e91', .10, .1, .66)
WIDE, WAIST, HIGH = 392, 90, -236 # Half width, height where the arch is widest, and crown.
NARROW, KNEE, CORNER = 385, 259, 93.5 # It draws in down to the knee and curls aft onto the sill.
RAIL = [(388,337.3,612),(430,364,-460)] # The right sill runs straight aft from the foot of the arch.
SIDE, TOP = .250, .480 # Radii of the bent mirrors, in metres as in optics.gd.


def lean(y):
    """The arch is not upright: its crown sits forward of its feet."""
    return 612-.13*y


def on_rail(z):
    """Middle of the right sill at that distance ahead of the eye."""
    a,b = RAIL
    return Vector(a).lerp(Vector(b),(a[2]-z)/(a[2]-b[2]))


LANDING = lean(KNEE)-CORNER # Here the arch lies flat on the sill, its edge in line with the sill's.


def half_bow():
    """Right half, from the sill to the crown."""
    landing = on_rail(LANDING)+Vector((-8,12,0))
    run = on_rail(LANDING-1)-on_rail(LANDING)
    # Past it the end sinks into the sill, so that only the sill's own edge goes on.
    path = [tuple(landing+run*32+Vector((3,4,0))), tuple(landing+run*8)]
    for i in range(20):
        k = 1-i/20
        a = tau/4*k
        # It arrives along the sill, without a corner.
        ease = (k-1)*k*k*CORNER*tau/4
        path.append((NARROW+(landing.x-NARROW)*k*k*(3-2*k)+run.x*ease, KNEE+(landing.y-KNEE)*sin(a)+run.y*ease,
            lean(KNEE)-CORNER*(1-cos(a))))
    for i in range(18):
        y = KNEE+(WAIST-KNEE)*i/18
        path.append((WIDE-(WIDE-NARROW)*sin((y-WAIST)/(KNEE-WAIST)*tau/4)**2, y, lean(y)))
    for i in range(31):
        a = tau/4*i/30
        y = WAIST-(WAIST-HIGH)*sin(a)**(2/2.1)
        path.append((WIDE*max(0,cos(a))**(2/2.1), y, lean(y)))
    return path


half = half_bow()
bow = half+[(-x,y,z) for x,y,z in half[-2::-1]]
outward = lambda p,d: Vector((p.x, p.y-WAIST if p.y < WAIST else 0, 0))


def frames(path):
    """Each point with the ways out of the arch and away from the pilot."""
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = outward(p,d)
        u = (u-d*u.dot(d)).normalized()
        yield p,u,d.cross(u)


def around(offset, depth, section, color, path=bow):
    sweep([tuple(p+u*offset+n*depth) for p,u,n in frames(path)],section,color,outward)


around(0,0,slab(58,50,7),sill)
around(-28,-24,slab(3,2.6,.5),steel)
around(29,-26,slab(3.6,3,.5),bare)
around(0,32,slab(66,14,4),seal)
# The windscreen's own frame ahead of it goes straight down to the foot of the glass.
screen_ = [(NARROW+18,344,lean(344))]+[p for p in half if p[1] < KNEE+1 and p[2] > lean(KNEE)-1]
screen_ += [(-x,y,z) for x,y,z in screen_[-2::-1]]
around(12,62,slab(34,48,5),hood,screen_)

# Cap screws along the edge that faces the pilot, and the pins of the windscreen's seal.
run, last, count = 0, Vector(bow[0]), 0
for p,u,n in frames(bow):
    step = (p-last).length
    while run+step > 43:
        t = (43-run)/step
        last = last+(p-last)*t
        step = (p-last).length
        run = 0
        q = last-u*21
        # The mirrors cover those behind them.
        if last.z > LANDING and not (-62 < q.y < 164 or (q.y < 0 and abs(q.x) < 122)):
            rod(q-n*28.4,q-n*24,5.4,steel,12)
            rod(q-n*29,q-n*28,2.6,boot,6)
        if count%2 == 1 and last.y < KNEE:
            q = last-u*33
            rod(q-n*16,q+n*10,5,hood,8)
        count += 1
    run += step
    last = p

for s in (-1,1):
    # Grab handles along both shoulders of the arch, on their lugs.
    grip = [(p,u,n) for p,u,n in frames(half) if -190 < p.y < -84]
    path = [Vector((s*(p+u*3).x,(p+u*3).y,(p-n*44).z)) for p,u,n in grip]
    for p,q in zip(path,path[1:]):
        rod(p,q,7.5,hood,14)
    for k in (0,-1):
        p,u,n = grip[k]
        q = path[k]
        rod(q,(q.x,q.y,q.z+22),9.5,hood,16)
        rod((q.x,q.y,q.z-8.4),(q.x,q.y,q.z-7),4,steel,6)
    # Slotted cells at the root of the arch, one above the other.
    root = [(p,u,n) for p,u,n in frames(half) if 196 < p.y < 345]
    reach = [0]
    for a,b in zip(root,root[1:]):
        reach.append(reach[-1]+(b[0]-a[0]).length)
    for i in range(int((reach[-1]-20)//36)+1):
        cell = [q for q,t in zip(root,reach) if i*36 <= t <= i*36+27]
        for off in (0,17):
            line = [p+u*off-n*26 for p,u,n in cell]
            sweep([(s*q.x,q.y,q.z) for q in line],slab(14,3,.8),seal,lambda p,d: Vector((s,0,0)))
    # Foot of the windscreen, from the nose to the sill.
    foot = [(s*x,y,z) for x,y,z in [(0,142,1016),(150,146,990),(250,168,920),(330,220,820),(372,290,712),(392,336,626)]]
    for p,q in zip(foot,foot[1:]):
        rod(p,q,11,sill,12)
    # Below it the skin flares out, clear of the quarter panels.
    skirt = len(verts)
    for x,y,z in foot:
        out = s*max(abs(x),480 if z < 900 else 0)
        verts.extend([(x,y,z),(out,y+45,z+25),(out,y+520,z+25)])
    for i in range(0,3*len(foot)-3,3):
        for j in (0,1):
            face_ids((skirt+i+j,skirt+i+j+1,skirt+i+j+4,skirt+i+j+3),shroud)
    # Broad black sill with lightening holes and rivets, over a pale inner rail.
    rail = [(s*x,y,z) for x,y,z in [on_rail(LANDING+22),RAIL[1]]] # Clear of the quarter panels.
    edge = [(s*x,y,z) for x,y,z in [on_rail(LANDING),RAIL[1]]]
    outer_ = lambda p,d: Vector((s,0,0))
    sweep(rail,slab(74,26,5),sill,outer_)
    sweep([Vector(p)+Vector((-s*31,34,0)) for p in rail],slab(11,48,3),sill,outer_)
    sweep([Vector(p)+Vector((-s*26,66,0)) for p in rail],slab(16,18,3),bare,outer_)
    sweep([Vector(p)+Vector((-s*36,-12,0)) for p in edge],slab(4,3,1),steel,outer_)
    sweep([Vector(p)+Vector((s*21,-14,0)) for p in edge],slab(3.6,3,.5),bare,outer_)
    # Outboard of it a lower deck reaches the canopy's seal.
    deck = [(s*x,y,z) for x,y,z in [(412,337,612),(424,353,300),(430,367,-460)]]
    sweep(deck,slab(74,26,5),sill,outer_)
    sweep([Vector(p)+Vector((s*24,-16,0)) for p in deck],slab(18,10,2),seal,outer_)
    for i in range(14):
        z = 494-i*66
        x, y = on_rail(z).x-37, on_rail(z).y+34
        rod((s*x,y,z),(s*(x-.8),y,z),9,seal,20)
        for d in (-26,26):
            rod((s*x,y-14,z+d),(s*(x-1.6),y-14,z+d),2.6,steel,8)

# Mirror frames, bent along the arch: a long one down each side and one over the crown. Their
# glass is live.
def bent(x, y, z, angle, radius, length, width):
    """A frame on the arc through (x,y), whose middle points out at `angle` above the right."""
    middle = Vector((x-radius*cos(angle), y+radius*sin(angle)))
    turn = length/2/radius
    path, rings = [], []
    for i in range(33):
        a = angle-turn*cos(tau/2*i/32)
        # Its ends are round.
        rest = min(1,max(0,1-length/2*(1-abs(a-angle)/turn)/20))
        half = width/2-20*(1-(1-rest*rest)**.5)
        ring = []
        for off,back in slab(2*half,14,4):
            v = middle.y-(radius+off)*sin(a)
            ring.append((middle.x+(radius+off)*cos(a), v, z-.13*(v-y)+back))
        rings.append(ring)
        path.append(tuple(sum((Vector(q) for q in ring),Vector())/8))
    loft(rings,hood)
    for k in (10,22): # Stems back to the arch.
        rod(path[k],(path[k][0],path[k][1],path[k][2]+20),6,steel,12)


bent(389,52,570,.135,SIDE*1000,200,68)
bent(-389,52,570,tau/2-.135,SIDE*1000,200,68)
bent(0,-230,607,tau/4,TOP*1000,216,54)

# Lock and shoot lights right of the crown mirror, and the utility light left of it.
x, y, z = 160, -206, 586
box(x,y,z,44,56,34,hood,3,.16,1.5)
for i,(name,word,rgb) in enumerate([('LOCK','LOCK','1d4a28'),('SHOOT','SHOOT','1d4a28'),('STROBE','','1d4a28')]):
    d = -17+i*17
    box(x-sin(.16)*d,y+cos(.16)*d,z-1.6,33,12,3,paint('Lamp '+name,rgb),1.4,.16,.6)
    if word:
        label(x-sin(.16)*d,y+cos(.16)*d,z-1.6,word,6.4,white,.16)
rod((-172,-214,590),(-160,-176,574),14,hood,24)
rod((-174,-220,592.6),(-172,-214,590),14,hood,24,10)
rod((-160,-176,574),(-159,-173,572.6),11.5,boot,24)
rod((-168,-200,590),(-172,-208,622),8,rim,16)

# The canopy handle in its stripes on the left sill.
box(-363,357,364,8,40,86,yellow,3)
for i in range(6):
    box(-358.6,357,372+i*13,1,40,5,boot)
rod((-357,351,384),(-337,339,384),4,steel,12)
rod((-357,351,430),(-337,339,430),4,steel,12)
rod((-337,339,374),(-337,339,440),7,red,18)

# Emergency jettison mushroom of the canopy, marked DISP.
rod((-338,376,536),(-338,376,524),17,rim,28)
rod((-338,376,524),(-338,376,502),15,red,28,19)
label(-338,376,502,'DISP',9,white,-.2)

build('Hornet canopy', 'models/interior/hornet_canopy.glb', 'Hornet_canopy', station='seat')

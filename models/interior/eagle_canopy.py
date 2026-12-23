"""F-15EX canopy bow, windscreen foot, forward side walls and sills.

Run from repo root in Blender.
"""
from math import cos, sin, tau
from pathlib import Path
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

for coat,rgb in [(frame,'4c5257'),(rim,'4a4c4c'),(panel,'2a2c2d'),(hood,'26282a'),(key,'b4b4c2'),(boot,'17181a')]:
    recolor(coat,rgb)
steel = paint('Nickel', '9a9d9c', .10, .5, .4)
sill = paint('Anodized sill', '2b2d2f', .10, .2, .62)
seal = paint('Rubber', '141516', .08, .0, .85)
shroud = paint('Shroud', '08090a', .02, .0, .95)
shell = paint('Phosphate', '3c4043', .10, .10, .68)
tin = paint('Unit frame', '3c3e3e', .11, .15, .6)
maroon = paint('Placard red', '8d2420', .18, .0, .7)

WIDE, WAIST, HIGH = 452, 200, -228 # Half width, height where the arch is widest, and crown.
NARROW, KNEE, CORNER = 430, 292, 80 # It draws in down to the knee and curls aft onto the sill.
RAIL = [(438,350,612),(456,372,-460)] # The right sill runs straight aft from the foot of the arch.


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
    for i in range(12):
        y = KNEE+(WAIST-KNEE)*i/12
        path.append((WIDE-(WIDE-NARROW)*sin((y-WAIST)/(KNEE-WAIST)*tau/4)**2, y, lean(y)))
    for i in range(41):
        a = tau/4*i/40
        y = WAIST-(WAIST-HIGH)*sin(a)
        path.append((WIDE*max(0,cos(a)), y, lean(y)))
    return path


half = half_bow()
outward = lambda p,d: Vector((p.x, p.y-WAIST if p.y < WAIST else 0, 0))


def frames(path):
    """Each point with the ways out of the arch and away from the pilot."""
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = outward(p,d)
        u = (u-d*u.dot(d)).normalized()
        yield p,u,d.cross(u)


SLIM = 36 # Width of the F-15EX's bow.
STEP = .05 # Share of its corner above which the bow keeps that width.


def eases(k):
    return k*k*(3-2*k)


def cast():
    """Right half of the F-15EX's bow and sill, which are one casting: pairs of points on its
    inner and outer edge from the aft end to the crown, each with its share of bow, 0 to 1."""
    inner = lambda z: on_rail(z)+Vector((-37,0,0))
    def outer(z):
        k = (Z-z)/(Z-RAIL[1][2])
        return Vector((481+36*k,on_rail(z).y+2+4*k,z))
    Z = lean(KNEE)
    pairs = [(inner(z),outer(z),0) for z in [RAIL[1][2]+(LANDING-RAIL[1][2])*i/12 for i in range(12)]]
    # The inner edge curls onto the sill. Outside, below a small step, a gusset spreads to the
    # sill's own edge, which goes on from there.
    top, corner = Vector((NARROW+SLIM/2+7,KNEE+4,Z)), outer(Z-16)
    land = inner(LANDING)
    for i in range(28,0,-1):
        k = i/28
        a = tau/4*k
        near = Vector((NARROW-SLIM/2+(land.x-NARROW+SLIM/2)*eases(k), KNEE+(land.y-KNEE)*sin(a), Z-CORNER*(1-cos(a))))
        if k > .5:
            far = outer(corner.z+(LANDING-corner.z)*(k-.5)*2)
        else:
            far = top.lerp(corner,max(0,k-STEP)/(.5-STEP))
        pairs.append((near,far,1-eases(k)))
    upright = [tuple(p) for p in half if p[1] < KNEE+.1 and p[2] > Z-.1]
    pairs += [(p-u*SLIM/2,p+u*SLIM/2,1) for p,u,n in frames(upright)]
    return pairs


def axes(pairs):
    """Middle of each pair, its half width, the ways across and away from the pilot, and its share."""
    mids = [(a+b)/2 for a,b,_ in pairs]
    for i,(a,b,k) in enumerate(pairs):
        d = mids[min(i+1,len(mids)-1)]-mids[max(i-1,0)]
        u = (b-a).normalized()
        yield mids[i],(b-a).length/2,u,d.cross(u).normalized(),k


def seen(q, n, deep, k):
    """Move a point away from the pilot; on the bow nearly along the line of sight, so that
    little more than its face shows."""
    return q+n*deep+Vector((q.x,q.y,0))*(deep/q.z*.82*k if k else 0)


def slim(offset, depth, section, color, path):
    """Run a section around the arch, its depth along the line of sight."""
    loft([[seen(p+u*(offset+a),n,depth+b,1) for a,b in section] for p,u,n in frames(path)],color,True)


def casting(pairs, where, section, color):
    """Run a section along the casting. `where` places it from the half width."""
    loft([[seen(m+u*(where(w)+a),n,b,k) for a,b in section(w)] for m,w,u,n,k in axes(pairs)],color,True)


# A smooth casting whose outer edge catches the light, with a notch for the lock at the top.
right = cast()
mirror = lambda v: Vector((-v.x,v.y,v.z))
whole = right+[(mirror(a),mirror(b),k) for a,b,k in right[-2::-1]]
casting(whole,lambda w: 0,lambda w: slab(2*w,28,4),sill)
casting(whole,lambda w: w,lambda w: [(a,b-8) for a,b in slab(3,10,1)],steel)
# A pocket with a lightening hole in the gusset, and the ledge below it.
foot = list(axes(right))[12:40][::-1] # From the knee to the sill.
def on_foot(s, k, v, lift):
    m, w, u, n, bowed = foot[round(k*27)]
    q = seen(m+u*(w*v),n,-14-lift,bowed)
    return Vector((s*q.x,q.y,q.z))
for s in (-1,1):
    rows = []
    for k in range(12,3,-1):
        near = .02+.5*max(0,(8-k)/5)
        rows.append([on_foot(s,k/27,v,lift) for v,lift in ((near,.5),(.80,.5),(.80,-2),(near,-2))])
    loft(rows if s > 0 else rows[::-1],boot)
    q = on_foot(s,.34,.42,.5)
    way = Vector((-q.x,-q.y,-q.z)).normalized()
    rod(q-way,q+way*1.2,6.4,rim,24)
    rod(q-way,q+way*1.6,5,shroud,24)
    rod(on_foot(s,.52,-.35,.4),on_foot(s,.52,.90,.4),1.5,rim,8)
y, z = HIGH+SLIM/2-4, lean(HIGH)-19
box(0,y,z,78,10,24,hood,4,bevel=2)
for u in (-30,0,30):
    bolt(u,HIGH-6,lean(HIGH)-15,1.8)
# The windscreen's fixed frame ahead of it goes straight down to the foot of the glass.
fixed = [(NARROW+20,360,lean(360))]+[p for p in half if p[1] < KNEE+1 and p[2] > lean(KNEE)-1]
fixed += [(-x,y,z) for x,y,z in fixed[-2::-1]]
slim(9,62,slab(24,44,5),sill,fixed)

for s in (-1,1):

    # Foot of the windscreen, from the nose to the sill.
    foot = [(s*x,y,z) for x,y,z in [(0,142,1016),(150,146,990),(260,170,920),(350,226,820),(410,300,712),(440,350,626)]]
    for p,q in zip(foot,foot[1:]):
        rod(p,q,11,sill,12)
    # Below it the skin flares out, clear of the quarter panels.
    skirt = len(verts)
    for x,y,z in foot:
        out = s*max(abs(x),520 if z < 900 else 0)
        verts.extend([(x,y,z),(out,y+45,z+25),(out,y+520,z+25)])
    for i in range(0,3*len(foot)-3,3):
        for j in (0,1):
            face_ids((skirt+i+j,skirt+i+j+1,skirt+i+j+4,skirt+i+j+3),shroud)

    # Riveted wall on top of the quarter panel, from the glareshield to the arch.
    a, b = Vector((s*372,0,738)), Vector((s*474,0,616))
    d = (b-a).normalized()
    n = Vector((d.z,0,-d.x))*s # Away from the pilot.
    n = -n if n.z < 0 else n
    top = lambda k: 322+34*k
    wall = []
    for k in (0,1):
        p = a.lerp(b,k)
        wall.append([tuple(p+q+Vector((0,y,0))) for q,y in [(Vector(),top(k)),(Vector(),408),(n*12,408),(n*12,top(k))]])
    loft(wall if s < 0 else wall[::-1],hood)
    rod(tuple(a+Vector((0,top(0),0))),tuple(b+Vector((0,top(1),0))),6,hood,14)
    rod(tuple(a+Vector((0,408,0))),tuple(b+Vector((0,408,0))),6,shell,14)
    for i in range(9):
        k = .06+i*.11
        for y in (top(k)+14,396):
            p = a.lerp(b,k)+Vector((0,y,0))
            rod(p-n*2.4,p+n,3.4,steel if i%2 else rim,10)
    if s > 0:
        # Cover plates.
        for i in range(3):
            p, q = a.lerp(b,.18+i*.26), a.lerp(b,.18+i*.26+.22)
            sheet = [[tuple(r-n*t+Vector((0,y,0))) for t,y in [(4,350+i*8),(4,388),(0,388),(0,350+i*8)]] for r in (p,q)]
            loft(sheet[::-1],rim)

    # Dark canopy frame over the pale ledge of the cockpit's side.
    rail = [Vector((s*x,y,z)) for x,y,z in [on_rail(LANDING+22),RAIL[1]]]
    edge = [Vector((s*x,y,z)) for x,y,z in [on_rail(LANDING),RAIL[1]]]
    outer_ = lambda p,d: Vector((s,0,0))
    sweep([p+Vector((-s*31,18,0)) for p in rail],slab(9,14,2),hood,outer_)
    sweep([p+Vector((-s*20,32,0)) for p in rail],slab(12,36,2),seal,outer_)
    sweep([p+Vector((-s*30,46,0)) for p in rail],slab(14,8,2),hood,outer_)
    ledge = [p+Vector((-s*20,64,0)) for p in rail]
    sweep(ledge,slab(52,26,7),shell,outer_)
    sweep([p+Vector((s*22,30,0)) for p in ledge],slab(16,40,3),shell,outer_)
    # Outboard of it a lower deck reaches the canopy's seal.
    deck = [Vector((s*x,y,z)) for x,y,z in [(462,352,612),(474,366,300),(480,378,-460)]]
    for i in range(12):
        z = 476-i*76
        x, y = on_rail(z).x-26, on_rail(z).y+32
        # Ribs and hexagon nuts in the channel of the frame.
        if not 160 < z < 330:
            box(s*(x-3),y,z,10,28,5,hood,1)
            for d in (22,44):
                rod((s*x,y+4,z-d),(s*(x-7),y+4,z-d),4.4,steel if d == 22 else rim,6)
    # Cabin air outlet with its louvres and thumb wheel.
    x, y = on_rail(240).x-20, on_rail(240).y+16
    box(s*x,y,168,46,64,150,hood,8)
    box(s*(x-23),y-4,184,3,40,104,seal,2)
    for i in range(4):
        box(s*(x-25),y-18+i*9.4,186,4,3,100,tin)
    rod((s*(x-22),y-4,298),(s*(x-30),y-4,298),12,rim,24)
    rod((s*(x-22),y+22,238),(s*(x-26),y+22,238),6.4,steel,18)


def on_wall(s, x, y, z, text, size, color=ivory):
    """Lettering on a side wall, read from the seat."""
    first = len(verts)
    label(0,0,0,text,size,color)
    for i in range(first,len(verts)):
        a, b, _ = verts[i]
        verts[i] = (s*(x-.4), y+b, z-s*a)


# Canopy handle: a long lever with a ball, under its red placard.
x, y = on_rail(400).x-20-26.6, on_rail(400).y+64
box(x,y,310,1.6,24,190,maroon,.4)
on_wall(1,x-1,y-6.6,405,'CAUTION   DO   NOT   OPERATE',9,ivory)
on_wall(1,x-1,y+4,405,'CANOPY   CONTROL   ABOVE   60   KNOTS',7,ivory)
line_ = [(450,452,290),(434,452,330),(424,448,420),(414,444,500)]
for (p,q),r in zip(zip(line_,line_[1:]),(11,10,9)):
    rod(p,q,r,shell,18)
for i in range(8):
    a, b = tau/2*i/8, tau/2*(i+1)/8
    rod((414,444,500-15*cos(a)),(414,444,500-15*cos(b)),max(.6,15*sin(a)),steel,24,max(.6,15*sin(b)))
rod((450,452,290),(456,452,120),8,steel,14)

# Emergency canopy jettison: a striped egg on its arm at the left of the panel.
cx, cy, cz = -424, 392, 634
tiny = .62
first = len(verts)
eggs = []
for i in range(17):
    a = tau/2*i/16
    r = max(.02,sin(a))
    eggs.append([(cx-34*cos(a), cy+17*r*cos(j*tau/20), cz+15*r*sin(j*tau/20)) for j in range(20)])
start = len(faces)
loft(eggs,yellow,True)
for i in range(3,14,3):
    a, b = tau/2*(i-.45)/16, tau/2*(i+.45)/16
    rod((cx-34*cos(a),cy,cz),(cx-34*cos(b),cy,cz),17.6*sin(a),boot,20,17.6*sin(b))
rod((cx+4,cy+10,cz+4),(cx+14,cy+62,cz+30),7,tin,12)
box(cx+22,cy+14,cz-16,18,12,4,white,2)
for i in range(first,len(verts)):
    verts[i] = tuple(c+(v-c)*tiny for v,c in zip(verts[i],(cx,cy,cz)))
on_wall(-1,on_rail(520).x-47.4,on_rail(520).y+64,500,'CANOPY EMERG JETT',7,boot)
# Data plate on the wall behind it.
box(-404,352,672,2,20,44,black,1)

# Push button of the canopy's lock at the left foot of the arch, in its yellow ring.
size = .62
knob_ = paint('Lock button', '8c8f92', .16, .3, .5)
at = Vector((-398,330,628))
way = -at.normalized() # It faces the pilot.
side = Vector((0,1,0)).cross(way).normalized()*-1
drop = way.cross(side)*-1
rod(at-way*34,at-way*10,14*size,hood,20)
rod(at-way*10,at+way*13,22*size,yellow,40)
rod(at,at+way*13.6,18*size,boot,40)
rod(at,at+way*17,15.4*size,knob_,4)
first = len(verts)
label(0,0,0,'DRF',7.4*size,white)
for i in range(first,len(verts)):
    a, b, _ = verts[i]
    verts[i] = at+way*17.4+side*a+drop*b

build('Eagle canopy', 'models/interior/eagle_canopy.glb', 'Eagle_canopy', station='seat')

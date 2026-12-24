"""F-15E seat with its straps and the oxygen bottle beside it, the floor, the footwells and the
pedals. `-- eagle` builds those of the F-15EX, dark all over and with a stuffed olive cushion.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import atan2, cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import geometry, noise

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'727d85'),(rail,'33363a'),(rim,'5a5c5c'),(rubber,'222426'),(nickel,'b3b2ad'),(safety,'cf8a14'),(ink,'d3d6d2')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9b9a95', .5, .4)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
cushion = paint('Worn cushion', '35302b', .0, .92)
hem = paint('Cushion seam', '1f1c19', .0, .9)
back = paint('Seat cover', '33362e', .0, .8)
piping = paint('Cover seams', '23251f', .0, .85)
webbing = paint('Blue webbing', '3c423d', .0, .85)
thread = paint('Trim', '20241f', .0, .9)
pad = paint('Head pads', '1f1f1e', .02, .75)
casting = paint('Seat castings', '35332f', .3, .5)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
ground = paint('Floor', '98a4aa', .2, .6)
wall = paint('Inner wall', '43474a', .1, .7)
sheet_ = paint('Side panels', '5d6870', .15, .6)
green = paint('Oxygen green', '2c5c38', .05, .4)
brass = paint('Brass', 'a87a32', .6, .35)
tag = paint('Lamp glass', '3a6b48', .0, .5)
yellow = paint('Yellow tags', 'c8a21c', .0, .6)
primer = paint('Primer', '3a5a52', .03, .75)
EAGLE = sys.argv[-1] == 'eagle'
if EAGLE:
    for coat,rgb in [(shell,'4e5055'),(rail,'2f3135'),(rim,'67686c'),(rubber,'27282b'),(hem,'26250f'),(back,'45432a'),(piping,'2f2e1c'),
            (webbing,'3c4230'),(thread,'23261b'),(casting,'3a3b3f'),(ground,'5c5f66'),(wall,'43464b'),(sheet_,'42454c'),(tag,'2f5c3a'),(yellow,'a8871b'),(primer,'73757b')]:
        recolor(coat,rgb)
    cushion = paint('Satin nylon', '34331a', .0, .5)
    HEM = 13 # Width of the cushion's hem.

FLOOR, BACK = -1100, -520


# --- Floor: slotted plates under the feet, and the wells around them ------------------------------------------
def slot(x, y, z, a=11, b=38):
    """Long hole with a turned lip."""
    pts = [(a*cos(i*tau/24),(b-a)*(1 if sin(i*tau/24) > 0 or i == 0 else -1)+a*sin(i*tau/24)) for i in range(24)]
    loft([[(x+u*1.16,y+v*1.05,h) for u,v in pts] for h in (z-1,z+.6)],ground,False)
    loft([[(x+u,y+v,h) for u,v in pts] for h in (z-1,z+.9)],wall,False)


plank([(-600,BACK,FLOOR-46),(600,BACK,FLOOR-46),(600,1130,FLOOR-46),(-600,1130,FLOOR-46)],wall)
for s in (-1,1):
    a, b = (112,300) if s > 0 else (-300,-112)
    box((a+b)/2,815,FLOOR,b-a,400,5,ground,4)
    box((a+b)/2,617,FLOOR+1.4,b-a,7,24,sheet_,1)
    for x in ((-255,-179) if s < 0 else (168,235)):
        for y in (665,763,881,968):
            slot(x,y,FLOOR)
    for i in range(7):
        with local(a+14+i*(b-a-28)/6,632,FLOOR):
            disk(0,0,.9,3.2,1.4,sheet_,12)
    # Rubbed through to the primer where the heels rest.
    dice = Random(8+s)
    for i in range(90):
        x, y = (a+b)/2+dice.gauss(0,26), 765+dice.gauss(0,62)
        w, l = dice.uniform(.3,1.3), dice.uniform(2,15)
        with local(x,y,FLOOR+.5,dice.uniform(-.5,.5)):
            plank([(-w,-l,0),(w*.4,-l*.8,0),(w,l*.7,0),(-w*.5,l,0)],primer)
    # Wall of the well, frames and the bundles of wires with their tags.
    side = [(s*304,540,FLOOR-46),(s*304,1130,FLOOR-46),(s*304,1130,-480),(s*304,742,-480),(s*304,668,-764),(s*304,540,-764)]
    plank(side if s < 0 else side[::-1],wall)
    for y in (800,905,1010):
        box(s*296,y,-540,16,22,560,wall,2)
    for k in range(4):
        x, y = s*(280-k*13), 900+k*36
        run = arc([(x,y,-520),(x-s*8,y-20,-640),(x+s*4,y-34,-780),(x-s*4,y-10,-900),(x,y+20,-1040),(x,y+30,-1130)],6)
        tube(run,6-k*.7,rubber,10)
        for i in (7+k*2,16+k,23-k):
            a_, b_ = run[i], run[i].lerp(run[i+1],.55)
            tube([a_,b_],6.8-k*.7,yellow,10)
# The dark behind the bulkhead, up to the rails.
plank([(-660,BACK-8,FLOOR-46),(660,BACK-8,FLOOR-46),(660,BACK-8,-500),(-660,BACK-8,-500)],shroud)
plank([(-306,1130,FLOOR-46),(306,1130,FLOOR-46),(306,1130,-470),(-306,1130,-470)],shroud)
# Foot of the pedestal, back to its sheet.
loft([[(x,y,z) for x,y in [(-106,a),(106,a),(106,1125),(-106,1125)]] for a,z in ((628,FLOOR-46),(612,-1010))],sheet_,False)
for x in (-88,88):
    for z in (-1085,-1035):
        rod((x,614+(z+1100)*-.1,z),(x,606+(z+1100)*-.1,z),3.4,rim,12)

# --- Pedals: ribbed rolls on two arms ---------------------------------------------------------------------------
for s in (-1,1):
    x = s*205
    profile = []
    for i in range(49):
        a = radians(-62+i*170/48)
        r = 44-(4.4 if 6 < i < 39 and i%4 in (0,1) else 0)
        profile.append((-r*cos(a),r*sin(a)))
    profile += [(38,40),(38,-36)]
    rows = [[(x+u,1004+y*k,-846+z*k) for y,z in profile] for u,k in ((-60,.93),(-58,1),(58,1),(60,.93))]
    loft(rows[::-1],casting,False)
    for u in (-66,66):
        loft([[(x+u+d,1004+a,-846+b) for a,b in rounded([(-34,-40),(10,-62),(44,-30),(40,38),(4,50),(-30,30)],14)] for d in (-3,3)],casting,False)
        tube([(x+u,1014,-880),(x+u,1030,-980),(x+u,1024,-1050)],8,casting,12)
    rod((x-70,1020,-894),(x+70,1020,-894),8,fitting,18)

# --- Pan of the seat -----------------------------------------------------------------------------------------------
def pan(inset):
    x, w, front, cut, rear = 227-inset, 97+inset, 457-inset, 350-inset, -128+inset
    return rounded([(-x,rear),(x,rear),(x,front),(w,front),(w,cut),(-w,cut),(-w,front),(-x,front)],22)


loft([[(x,y,z) for x,y in pan(8)] for z in (-1010,-812)],casting,False)
# Bright hem of the pan around the notch and along the front.
hem_ = [Vector((x,y,-800)) for x,y in pan(-3)]
tube(hem_+hem_[:1],4.4,shell,10)
loft([[(x,y,z) for x,y in pan(-3)] for z in (-838,-800)],shell,False)
heights = [(5,-800,hem),(1.5,-797,hem),(.6,-786,cushion),(0,-776,cushion),(1.4,-766,cushion),(4,-760,cushion),(8,-756.4,cushion),(14,-754,cushion),(24,-752.8,cushion),(40,-753,cushion),(62,-755,cushion)]
def stuffed():
    """Nylon cushion filled to a dome: a stitched hem, and folds that run out from the corners of the notch."""
    edge = [Vector(p) for p in pan(1)]
    n = len(edge)
    def off(p):
        """How far inside the outline a point is; below zero outside."""
        near = 1e9
        for a,b in zip(edge,edge[1:]+edge[:1]):
            t = max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared))
            near = min(near,(p-a.lerp(b,t)).length)
        return near if inside(p) else -near
    def inside(p):
        hit = False
        for a,b in zip(edge,edge[1:]+edge[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < a.x+(p.y-a.y)/(b.y-a.y)*(b.x-a.x):
                hit = not hit
        return hit
    points, depths = list(edge), [0]*n
    step = 6
    for j in range(-21,78):
        for i in range(-39,40):
            p = Vector((i*step+(step/2 if j%2 else 0),j*step))
            d = off(p)
            if d > 2.6:
                points.append(p); depths.append(d)
    flat_ = geometry.delaunay_2d_cdt(points,[(i,(i+1)%n) for i in range(n)],[],1,1e-4)
    # Where the cloth is held: corners of the notch, of the lobes and of the back.
    held = [(-97,350,9,3.4,230,3),(97,350,9,3.4,230,8),(-222,452,6,2.8,170,14),(222,452,6,2.8,170,21),(-226,-120,7,3,240,27),(226,-120,7,3,240,33)]
    def ridged(v, seed):
        """Folds with a narrow crest and wide valleys, -1 to 1."""
        w = noise.noise(Vector((v,seed*7.3,0)))
        return (1-min(1,abs(w)*3.2))**1.3-.4
    def height(p, d):
        if d < HEM: # Flat band outside the seam.
            return -786+2.2*sin(d/HEM*3.14159)
        k = min(1,(d-HEM)/62)
        rise = 46*(1-(1-k)**2.1)
        fold = 0
        for x,y,deep,often,reach,seed in held:
            v = p-Vector((x,y))
            r = v.length
            a = atan2(v.y,v.x)
            fold += deep*ridged(a*often+r*.0035,seed)*(r/(r+26))*max(0,1-r/reach/1.5)**1.4
        slack = noise.noise(Vector((p.x*.011,p.y*.014,5)))*7+noise.noise(Vector((p.x*.026,p.y*.021,11)))*3
        # The seam gathers the cloth into short puckers.
        gather = noise.noise(Vector((p.x*.075,p.y*.075,2)))*3.4*max(0,1-(d-HEM)/34)
        return -787.4+rise+(fold*1.5+slack)*min(1,(d-HEM)/26)+gather*min(1,(d-HEM)/7)
    first = len(vertices)
    lookup = [src[0] for src in flat_[3]]
    vertices.extend(Vector((p.x,p.y,height(p,depths[k]))) for p,k in zip(flat_[0],lookup))
    for ids in flat_[2]:
        face([first+i for i in ids],cushion,True)
    # Its side, down to the pan, with a piped edge and the stitches of the seam.
    loft([[(p.x+(p.x-0)*k,p.y,z) for p in edge] for z,k in ((-802,-.004),(-794,.004),(-786,0))],cushion)
    tube([Vector((p.x,p.y,-786)) for p in edge+edge[:1]],2.2,cushion,8)
    seam = [Vector((x,y,0)) for x,y in pan(1+HEM)]
    seam.append(seam[0])
    for a,b in zip(seam,seam[1:]):
        long = (b-a).length
        for i in range(int(long/6.4)):
            p, q = a.lerp(b,(i*6.4+1)/long), a.lerp(b,(i*6.4+5)/long)
            tube([Vector((p.x,p.y,-786.6)),Vector((q.x,q.y,-786.6))],.55,hem,5)


if EAGLE:
    stuffed()
else:
    last = None
    for inset,z,coat in heights:
        first = len(vertices)
        ring_ = pan(inset)
        vertices.extend(Vector((x,y,z+(0 if inset < 8 else 4*sin(x/61)**2*max(0,min(1,(y+80)/260))-7*max(0,1-abs(abs(x)-104)/70)*max(0,1-abs(y-150)/190)))) for x,y in ring_)
        ids = list(range(first,first+len(ring_)))
        if last:
            for i in range(len(ids)):
                face((last[i-1],last[i],ids[i],ids[i-1]),coat,True)
        last = ids
    face(last,cushion,True)
    line_ = [Vector((x,y,-772)) for x,y in pan(-.8)]
    tube(line_+line_[:1],1.7,hem,8)


# --- Back, head box and rails ------------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -196-(z+225)*.26


def slab_(x, y, z, w, h, depth, coat, r=6):
    """Upright pressing that follows the lean of the seat."""
    pts = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,3)
    loft([[(x+u,lean(z+v)+y+d,z+v) for u,v in pts][::-1] for d in (-depth/2,depth/2)],coat,False)


def quilted(x, y, z, w, h, thick, coat, channels=0, across=(), n=64, m=54):
    """Cushion that leans with the seat, sewn into upright channels and drawn in by seams across it."""
    first = len(vertices)
    for j in range(m+1):
        v = j/m*2-1
        for i in range(n+1):
            u = i/n*2-1
            edge = (max(0,1-abs(u)**7)*max(0,1-abs(v)**9))**.42
            swell = abs(sin(u*channels*tau/4))**.45 if channels else 1
            tuck = sum(max(0,1-abs(v-k)/.035) for k in across)
            vertices.append(Vector((x+u*w/2,lean(z+v*h/2)+y+(thick*(.62+.38*swell)-6*tuck)*edge,z+v*h/2)))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            face((a,a+n+1,a+n+2,a+1),coat,True)
    around = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],10,4)
    around = [(x+a,lean(z+b)+y+1,z+b) for a,b in around]
    tube(around+around[:1],2.2,piping,8)


slab_(0,-40,-330,390,940,56,casting,16)
quilted(0,-14,-528,350,416,30,back,7)
quilted(0,-14,-268,350,96,36,back)
for s in (-1,1): # Bolsters beside it.
    quilted(s*158,-6,-520,44,400,34,back,0,(),16)
# Head box with its two pads that slant toward the head.
slab_(0,-8,-120,330,190,88,casting,10)
slab_(0,-30,70,276,250,60,casting,10)
slab_(0,2,66,64,232,8,wall,3)
for s in (-1,1):
    first = len(vertices)
    N, M = 18, 30
    for j in range(M+1):
        v = j/M*2-1
        for i in range(N+1):
            u = i/N
            edge = (max(0,1-abs(2*u-1)**6)*max(0,1-abs(v)**8))**.4
            z = 66+v*112
            vertices.append(Vector((s*(34+u*92),lean(z)+4+u*34+12*edge,z)))
    for j in range(M):
        for i in range(N):
            a = first+j*(N+1)+i
            ids = (a,a+N+1,a+N+2,a+1)
            face(ids if s > 0 else ids[::-1],pad,True)
    slab_(s*132,18,66,12,240,64,casting,3)
    # Horn that breaks the canopy, and the pitot arm folded beside it.
    loft([[(s*(134+d),lean(180)+y,z) for y,z in ((-30,180),(38,180),(26,262),(2,330),(-14,262))][::1 if s > 0 else -1] for d in (0,7)],casting,False)
    tube([(s*150,lean(150)-10,150),(s*204,lean(130)+4,120),(s*226,lean(120)+30,104)],7,casting,12)
    rod((s*226,lean(120)+24,106),(s*226,lean(120)+44,98),9,rim,18)
    # Side of the seat and its rail.
    slab_(s*206,-46,-330,26,930,84,casting,4)
    slab_(s*206,-2,-330,13,880,10,fitting,2)
    for z in range(-690,40,96):
        with local(s*220,lean(z)-30,z), local(0,0,0,s*tau/4,'Y'):
            disk(0,0,2,4.4,3,rim,12)
    slab_(s*166,24,-120,52,120,50,pad,8)
tube([(-138,lean(296)+8,292),(-60,lean(296)+18,300),(60,lean(296)+18,300),(138,lean(296)+8,292)],9,casting,14)
for x in (-120,-60,0,60,120):
    with local(x,lean(-196)+40,-196), local(0,0,0,-tau/4,'X'):
        disk(0,0,2,4.6,3,rim,12)

# Bulkhead with its rows of rivets and stiffeners. Its corners stay below the rails of the canopy.
plank([(600,BACK,FLOOR-46),(-600,BACK,FLOOR-46),(-600,BACK,-560),(-530,BACK,-500),(-474,BACK,-436),(474,BACK,-436),(530,BACK,-500),(600,BACK,-560)],sheet_)
for x in (-540,-400,-290,290,400,540):
    for i in range(3 if abs(x) > 500 else 0,11):
        with local(x,BACK,-450-i*29), local(0,0,0,-tau/4,'X'):
            loft([oval(0,0,h,r,r,10) for h,r in ((-.4,3.4),(.8,3),(1.5,1.4))],sheet_)
for s in (-1,1):
    box(s*345,BACK+9,-430,16,18,320,rail,2)
    box(s*470,BACK+4,-590,230,8,14,sheet_,1)

# --- Oxygen bottle on the left ----------------------------------------------------------------------------------------------
a, b = Vector((-250,-96,-700)), Vector((-250,-206,-262))
way = (b-a).normalized()
u = way.orthogonal().normalized(); v = way.cross(u)
long = (b-a).length
loft([[a+way*t+(u*cos(i*tau/36)+v*sin(i*tau/36))*r for i in range(36)] for t,r in ((0,8),(6,20),(16,28),(28,32),(long-26,32),(long-10,24),(long,10))],green)
for t in (.2,.78):
    p = a+way*long*t
    loft([[p+way*h+(u*cos(i*tau/36)+v*sin(i*tau/36))*33.2 for i in range(36)] for h in (-9,9)],hem)
rod(a-way*34,a+way*2,13,brass,24); rod(a-way*18+Vector((0,-6,0)),a-way*18+Vector((0,34,4)),13,brass,24)
rod(a-way*18+Vector((0,34,4)),a-way*18+Vector((0,38,4.4)),10,fitting,24)
tube(arc([tuple(a+Vector((26,20,-10))),tuple(a+Vector((34,18,90))),tuple(b+Vector((36,16,-90))),tuple(b+Vector((30,0,20)))],6),5,rubber,10)


# --- Straps ----------------------------------------------------------------------------------------------------------------------
def buckle(x, y, z, turn, tilt=0):
    """Steel frame of a lap strap, its roller and the green release tab."""
    with local(x,y,z,turn), local(0,0,0,tilt,'Y'):
        loft([[(u,v,d) for u,v in rounded([(-36,-24),(20,-30),(38,-20),(38,20),(20,30),(-36,24)],8)] for d in (-2.6,2.6)],fitting,False)
        box(-14,0,3.4,26,38,2,hem,3)
        box(20,0,3.4,20,30,2,hem,3)
        rod((-14,-22,5),(-14,22,5),5,steel,16)
        rod((4,-26,4),(4,26,4),4,steel,14)
        for q in (-12,12):
            disk(30,q,4,3.4,2,rim,12)


for s in (-1,1):
    for k,(y,x_end,drift) in enumerate(((112,64,-16),(34,52,16))):
        run = arc([(s*246,y-10,-820),(s*240,y-6,-772),(s*224,y-3,-749),(s*196,y,-745),(s*150,y+drift*.4,-744),(s*110,y+drift*.8,-745),(s*x_end,y+drift,-744)])
        ribbon([(p,(0,1,0)) for p in run],47,webbing)
        if k == 0:
            buckle(s*(x_end-10),y+drift*1.1,-738,(0 if s < 0 else tau/2)+s*.35,0)
        else:
            with local(s*(x_end-10),y+drift*1.1,-740,s*.3), local(0,0,0,-s*.09,'Y'):
                box(0,0,4,58,44,4,tag,4); box(0,0,5,44,30,2,green,3)
                box(0,0,6,8,30,2,fitting,1)
    # Shoulder strap: over the back, to its roller fitting, and on to the lap.
    run = arc([(s*62,lean(-60)+30,-190),(s*66,lean(-206)+46,-206),(s*74,lean(-250)+34,-250),(s*84,lean(-318)+34,-318),(s*88,lean(-380)+32,-376)])
    ribbon([(p,(1,0,0)) for p in run],44,webbing)
    x, z = s*90, -404
    y = lean(z)+36
    slab_(x,34,z,56,64,10,fitting,8)
    for h in (-20,18):
        rod((x-27,y+10,z+h),(x+27,y+10,z+h),9,steel,28)
    box(x,y+9,z+12,32,8,24,hem,2)
    run = arc([(s*91,lean(-430)+34,-428),(s*95,lean(-520)+30,-520),(s*102,lean(-640)+34,-640),(s*108,lean(-716)+44,-722),(s*110,4,-744)])
    ribbon([(p,(1,0,0)) for p in run],44,webbing)

name = 'Eagle' if EAGLE else 'Strike'
build(name+' seat', str(Path(__file__).with_name(name.lower()+'_seat.glb')), name, lit=True)

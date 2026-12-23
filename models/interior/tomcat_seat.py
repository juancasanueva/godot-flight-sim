"""F-14A seat with its straps and firing handles, the floor, the footwells and the pedals.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'82909c'),(rail,'2b2d30'),(rim,'4b4d4f'),(rubber,'1b1c1e'),(nickel,'a9a7a0'),(safety,'d6a11c'),(ink,'d9dbd6'),(red,'8f1d18')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '8f8f8b', .5, .4)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
cushion = paint('Worn cushion', '414533', .0, .95)
hem = paint('Cushion seam', '1f2119', .0, .9)
back = paint('Seat cover', '3d4231', .0, .85)
piping = paint('Cover seams', '262a1e', .0, .85)
webbing = paint('Blue webbing', '5a5c4a', .0, .85)
thread = paint('Trim', '2b2d22', .0, .9)
pad = paint('Head pads', '222221', .02, .75)
casting = paint('Seat castings', '2e3031', .3, .5)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
ground = paint('Floor', '8b9394', .2, .6)
wall = paint('Inner wall', '3a3d40', .1, .7)
sheet_ = paint('Side panels', '5b6670', .15, .6)

FLOOR, BACK = -1000, -500


# --- Floor: riveted plates under the feet, and the wells around them -----------------------------------------
plank([(-600,BACK,FLOOR-34),(600,BACK,FLOOR-34),(600,1130,FLOOR-34),(-600,1130,FLOOR-34)],wall)
for y0,y1,lift in ((330,636,0),(640,868,1.2),(872,1124,0)):
    loft([[(x,y,z) for x,y in rounded([(-304,y0),(304,y0),(304,y1),(-304,y1)],4,2)] for z in (FLOOR-8,FLOOR+lift)],ground,False)
for y in (652,856,626,884):
    for i in range(17):
        x = -288+i*36
        loft([oval(x,y,FLOOR+(1.2 if 640 < y < 870 else 0)+h,r,r,14) for h,r in ((-.4,4),(1,3.6),(2,1.8))],ground)
for s in (-1,1):
    # Heel rests with their studs.
    for i in range(3):
        for j in range(5):
            disk(s*(128+j*30),912+i*26,FLOOR+3,4,4,steel,12)
    # Wall of the well, frames, and the lines that run forward.
    side = [(s*306,760,FLOOR-34),(s*306,1130,FLOOR-34),(s*306,1130,-470),(s*306,760,-470)]
    plank(side if s < 0 else side[::-1],wall)
    for y in (850,960,1060):
        box(s*299,y,-530,14,20,480,wall,2)
    for k in range(4):
        x, y = s*(286-k*13), 880+k*40
        run = arc([(x,y,-500),(x-s*8,y-16,-620),(x+s*4,y-28,-760),(x-s*4,y-8,-880),(x,y+20,-1040)],6)
        tube(run,6-k*.7,rubber if k%2 else casting,10)
    # Lever of the brake cylinder.
    tube([(s*286,846,-960),(s*284,880,-840),(s*280,930,-760)],7,fitting,14)
# The dark behind the bulkhead and ahead of the feet, up to the rails.
plank([(-660,BACK-8,FLOOR-34),(660,BACK-8,FLOOR-34),(660,BACK-8,-440),(-660,BACK-8,-440)],shroud)
plank([(-306,1126,FLOOR-34),(306,1126,FLOOR-34),(306,1126,-460),(-306,1126,-460)],shroud)
# The walls outside the wells, behind the boards beside the knees.
for s in (-1,1):
    plank([(s*x,y,z) for x,y,z in ((600,BACK,FLOOR-34),(600,1130,FLOOR-34),(600,1130,-600),(600,BACK,-600))][::1 if s < 0 else -1],shroud)

# --- Pedals: dark curved plates with ribs, a bright bar under each -----------------------------------------------
for s in (-1,1):
    x = s*190
    rows = []
    for i in range(29):
        a = radians(-58+i*104/28)
        r = 92-(2.6 if 3 < i < 25 and i%4 in (0,1) else 0)
        rows.append((960-r*cos(a),-838+r*sin(a)))
    outline = rows+[(y+9,z) for y,z in rows[::-1]]
    loft([[(x+u,y,z) for y,z in outline][::-1] for u in (-58,58)],casting,False)
    for u in (-60,60):
        loft([[(x+u+d,a,b) for a,b in rounded([(898,-920),(940,-926),(974,-856),(962,-770),(908,-760),(872,-830)],18)][::-1] for d in (-2.4,2.4)],casting,False)
        tube([(x+u,950,-846),(x+u,972,-930),(x+u,980,-1010)],7,casting,14)
    tube([(x-66,904,-922),(x+66,904,-922)],7,fitting,24)
    tube([(x-74,956,-846),(x+74,956,-846)],8,fitting,20)
    tube([(x,962,-846),(x,1040,-700),(x,1080,-560)],9,casting,16)
    for u in (-30,0,30):
        with local(x+u,870,-842), local(0,0,0,tau/4,'X'):
            disk(0,0,2,3.4,3,steel,12)

# --- Pan of the seat -----------------------------------------------------------------------------------------------
def pan(inset):
    x, w, front, cut, rear = 204-inset, 62+inset, 352-inset, 286-inset, -128+inset
    return rounded([(-x,rear),(x,rear),(x,front),(w,front),(w,cut),(-w,cut),(-w,front),(-x,front)],30,7)


loft([[(x,y,z) for x,y in pan(10)] for z in (-960,-812)],casting,False)
loft([[(x,y,z) for x,y in pan(-2)] for z in (-842,-800)],casting,False)
line_ = [Vector((x,y,-800)) for x,y in pan(-2.4)]
tube(line_+line_[:1],3,steel,10)
heights = [(4,-800,hem),(0,-796,hem),(-3,-786,cushion),(-4,-774,cushion),(-2.4,-762,cushion),(2,-753,cushion),(8,-747,cushion),(16,-743.4,cushion),(27,-741.6,cushion),(42,-741.6,cushion),(60,-743,cushion)]
last = None
for inset,z,coat in heights:
    first = len(vertices)
    ring_ = pan(inset)
    vertices.extend(Vector((x,y,z+(0 if inset < 8 else 5*sin(x/58)**2*max(0,min(1,(y+80)/260))-8*max(0,1-abs(abs(x)-104)/70)*max(0,1-abs(y-130)/190)))) for x,y in ring_)
    ids = list(range(first,first+len(ring_)))
    if last:
        for i in range(len(ids)):
            face((last[i-1],last[i],ids[i],ids[i-1]),coat,True)
    last = ids
face(last,cushion,True)
line_ = [Vector((x,y,-769)) for x,y in pan(-5)]
tube(line_+line_[:1],1.8,hem,8)
# Seams sewn into it: one across before the knees, two along the thighs.
for path in ([(-176,226),(176,226)],[(-70,226),(-66,-110)],[(70,226),(66,-110)]):
    a, b = (Vector((*p,-742.2)) for p in path)
    tube([a.lerp(b,k/8) for k in range(9)],1.5,hem,8)
# Guards of the legs beside the front of the pan, black and round.
for s in (-1,1):
    pts = rounded([(250,-930),(366,-930),(398,-800),(372,-716),(300,-716),(250,-760)],34,8)
    loft([[(s*x,y,z) for y,z in pts][::-1 if s > 0 else 1] for x in ((206,222) if s < 0 else (206,222))],pad,False)
    ring_ = [Vector((s*222,y,z)) for y,z in pts]
    tube(ring_+ring_[:1],2.6,rubber,10)

# Lower firing handle: a striped loop on its housing.
loft([[(x,y,z) for x,y in rounded([(-46,292),(46,292),(46,342),(-46,342)],8,4)] for z in (-960,-776)],casting,False)
loft([[(x*k,317+(y-317)*k,z) for x,y in rounded([(-40,296),(40,296),(40,338),(-40,338)],8,4)] for z,k in ((-776,1),(-768,.84))],rubber,False)
loop_ = arc([(-15,322,-772),(-18,326,-744),(-36,332,-716),(-38,338,-684),(-18,342,-664),(0,343,-660),(18,342,-664),(38,338,-684),(36,332,-716),(18,326,-744),(15,322,-772)],7)
tube(loop_,7,rubber,16)
for i in range(0,len(loop_)-3,5):
    tube(loop_[i:i+3],7.5,safety,16)


# --- Back, head box and rails ------------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -190-(z+225)*.26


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


slab_(0,-40,-330,372,940,56,casting,16)
quilted(0,-14,-520,330,424,32,back,0,(-.34,.34))
quilted(0,-14,-262,330,84,38,back)
for s in (-1,1): # Bolsters beside it.
    quilted(s*154,-6,-520,40,404,36,back,0,(),16)
# Head box with its pad, and the drum of the parachute behind it.
slab_(0,-8,-120,320,180,92,casting,12)
slab_(0,-30,70,300,250,86,casting,14)
quilted(0,14,40,212,150,34,pad,0,(0,))
slab_(0,-44,-20,340,120,70,wall,20)
for s in (-1,1):
    slab_(s*140,20,50,16,236,60,casting,4)
    # Rails, with their guns and rollers.
    slab_(s*198,-46,-330,24,930,84,casting,4)
    slab_(s*198,-2,-330,12,880,10,fitting,2)
    for z in range(-690,40,96):
        with local(s*211,lean(z)-30,z), local(0,0,0,s*tau/4,'Y'):
            disk(0,0,2,4.4,3,rim,12)
    tube([(s*176,lean(z)-70,z) for z in (-700,190)],17,fitting,28)
    tube([(s*176,lean(z)-70,z) for z in (150,214)],20,casting,28)
    # Upper firing loops, over the head.
    run = arc([(s*18,lean(196)-6,196),(s*22,lean(206)+34,212),(s*36,lean(204)+62,204),(s*62,lean(196)+70,192),(s*88,lean(204)+62,204),(s*102,lean(206)+34,212),(s*106,lean(196)-6,196)],7)
    tube(run,7,rubber,16)
    for i in range(0,len(run)-3,5):
        tube(run[i:i+3],7.5,safety,16)
slab_(0,-20,196,260,18,110,casting,4)
for x in (-120,0,120):
    with local(x,lean(-196)+40,-196), local(0,0,0,-tau/4,'X'):
        disk(0,0,2,4.6,3,rim,12)

# Bulkhead with its rows of rivets and stiffeners. Its corners stay below the rails of the canopy.
plank([(600,BACK,FLOOR-34),(-600,BACK,FLOOR-34),(-600,BACK,-520),(-530,BACK,-470),(-474,BACK,-430),(474,BACK,-430),(530,BACK,-470),(600,BACK,-520)],sheet_)
for x in (-400,-290,290,400):
    for i in range(11):
        with local(x,BACK,-450-i*29), local(0,0,0,-tau/4,'X'):
            loft([oval(0,0,h,r,r,10) for h,r in ((-.4,3.4),(.8,3),(1.5,1.4))],sheet_)
for s in (-1,1):
    box(s*345,BACK+9,-430,16,18,260,rail,2)

# --- Hoses and straps -------------------------------------------------------------------------------------------------------
def corrugated(points, r, coat, n=6):
    """Hose with rings all along it."""
    run = arc(points,n)
    tube(run,r*.9,coat,18)
    long = 0
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/6.4))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*2.8],r,coat,18)


corrugated([(262,20,-686),(250,60,-664),(222,40,-690),(214,-30,-722),(214,-110,-740)],16,rubber)
tube([(262,8,-692),(262,24,-684)],19,fitting,24)


def buckle(x, y, z, turn, tilt=0):
    """Steel frame of a lap strap and its release."""
    with local(x,y,z,turn), local(0,0,0,tilt,'Y'):
        loft([[(u,v,d) for u,v in rounded([(-34,-26),(20,-28),(36,-18),(36,18),(20,28),(-34,26)],8)] for d in (-2.6,2.6)],fitting,False)
        box(-14,0,3.4,24,38,2,hem,3)
        box(18,0,3.4,20,30,2,casting,3)
        rod((-14,-23,5),(-14,23,5),5,steel,16)
        rod((4,-25,4),(4,25,4),4,steel,14)
        for q in (-12,12):
            disk(28,q,4,3.4,2,rim,12)


for s in (-1,1):
    for k,(y,x_end,drift) in enumerate(((96,66,-16),(16,54,16))):
        run = arc([(s*222,y-10,-812),(s*218,y-6,-760),(s*204,y-3,-736),(s*180,y,-731),(s*146,y+drift*.4,-731),(s*110,y+drift*.8,-735),(s*x_end,y+drift,-733)])
        ribbon([(p,(0,1,0)) for p in run],46,webbing)
        if k == 0:
            buckle(s*(x_end-10),y+drift*1.1,-727,(0 if s < 0 else tau/2)+s*.35,0)
    # Shoulder strap: over the back and on to the lap.
    run = arc([(s*62,lean(-60)+34,-170),(s*66,lean(-206)+50,-206),(s*74,lean(-250)+38,-250),(s*84,lean(-318)+38,-318),(s*91,lean(-430)+36,-428),(s*95,lean(-520)+34,-520),(s*102,lean(-640)+38,-640),(s*108,lean(-716)+48,-716),(s*110,6,-732)])
    ribbon([(p,(1,0,0)) for p in run],44,webbing)
    z = -404
    slab_(s*89,44,z,54,62,8,fitting,8)
    for h in (-18,18):
        rod((s*89-26,lean(z)+52,z+h),(s*89+26,lean(z)+52,z+h),7,steel,24)

build('Tomcat seat', str(Path(__file__).with_suffix('.glb')), 'Tomcat', lit=True)

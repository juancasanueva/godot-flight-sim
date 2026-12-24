"""F-4E ejection seat with its harness, side arms and firing handles, the floor, the tunnel for the feet
with the pedals, and the bulkhead behind.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import atan2, cos, sin, tau, radians, hypot
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils.bvhtree import BVHTree

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'8b939c'),(rail,'33383d'),(rim,'4a4e52'),(rubber,'232426'),(nickel,'86857f'),(safety,'a98232'),(ink,'cfd4d6'),(red,'84291f')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9a9b99', .5, .4)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
cushion = paint('Head pads', '36383a', .02, .72)
hem = paint('Cushion seam', '232425', .0, .9)
back = paint('Padding', '383a3b', .0, .8)
piping = paint('Cover seams', '252627', .0, .85)
grey_belt = paint('Blue webbing', '5d6165', .0, .85)
tan_belt = paint('Boot cloth', '5c4a33', .0, .85)
olive_ = paint('Seat cover', '4a4c3c', .0, .85)
thread = paint('Trim', '857553', .0, .9)
casting = paint('Seat castings', '3b3e41', .3, .5)
caps = paint('Legend caps', '232427', .0, .5)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
blue = paint('Navy enamel', '2a4170', .35, .4)
worn = paint('Worn enamel', '9aa1a8', .08, .6)
ground = paint('Floor', '6f757b', .2, .6)
wall = paint('Inner wall', '3b4247', .1, .7)
sheet_ = paint('Side panels', '59636c', .15, .6)
canvas = paint('Canvas seal', '545651', .0, .9)
tag = paint('Arc green', '5d7a33', .0, .6)
card_ = paint('Channel card', 'b9c0c2', .0, .7)

FLOOR, BACK, FRONT = -1010, -468, 962
dice = Random(9)


def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def quad(points, coat, toward):
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


def rivet(x, y, z=0, r=3, coat=None, h=1.2, n=8):
    """Low head on a sheet."""
    first = len(vertices)
    coat = shell if coat is None else coat
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def slotted(x, y, r=5, z=0, coat=None):
    disk(x,y,z+1.2,r,1.4,steel if coat is None else coat,14)
    with local(x,y,z+1.32,(x*.37+y*.91)):
        stroke(-r*.8,0,r*.8,0,0,1.2,shroud)


def corrugated(points, r, coat, n=6, step=7.4):
    """Hose with rings all along it."""
    run = arc(points,n)
    tube(run,r*.9,coat,12)
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,12)


# --- Floor, tunnel and bulkheads ------------------------------------------------------------------------------
quad([(-640,BACK,FLOOR-34),(640,BACK,FLOOR-34),(640,1000,FLOOR-34),(-640,1000,FLOOR-34)],wall,(0,0,1))
for y0,y1,lift in ((300,560,0),(564,770,1.2),(774,FRONT,0)):
    loft([[(x,y,z) for x,y in rounded([(-234,y0),(234,y0),(234,y1),(-234,y1)],4,2)] for z in (FLOOR-8,FLOOR+lift)],ground,False)
    for i in range(14):
        for y in (y0+10,y1-10):
            rivet(-221+i*34,y,FLOOR+lift,3.4,ground,1.4)
quad([(-234,BACK,FLOOR-2),(234,BACK,FLOOR-2),(234,300,FLOOR-2),(-234,300,FLOOR-2)],wall,(0,0,1))
for s in (-1,1):
    # Heel plates, scuffed, and the lines along the tunnel.
    loft([[(s*140+a,790+b,z) for a,b in rounded([(-62,-60),(62,-60),(62,60),(-62,60)],8,3)] for z in (FLOOR,FLOOR+3)],sheet_,False)
    for i in range(7):
        box(s*140,740+i*17,FLOOR+4.6,108,5,2.4,worn,1)
    for k,(r,coat) in enumerate(((7,rubber),(5,casting),(4,fitting))):
        tube(arc([(s*(226-k*2),300,-900+k*22),(s*(224-k*2),520,-896+k*22),(s*(226-k*2),740,-880+k*26),(s*(222-k*3),FRONT,-850+k*30)],6),r,coat,10)
    for y in (380,560,740,900):
        box(s*224,y,-836,18,14,86,sheet_,2)
# Front bulkhead: stiffeners, rivets, and the dark above it.
quad([(-310,FRONT,FLOOR-34),(310,FRONT,FLOOR-34),(310,FRONT,-480),(-310,FRONT,-480)],wall,(0,-1,0))
quad([(-310,728,-556),(310,728,-556),(310,FRONT,-556),(-310,FRONT,-556)],shroud,(0,0,-1))
with local(0,FRONT,-800), local(0,0,0,tau/4,'X'):
    for x in (-200,-70,70,200):
        box(x,0,7,18,420,8,sheet_,2)
        for i in range(11):
            rivet(x,-190+i*37,7,3,sheet_)
    for y in (-130,-20):
        box(0,y,5,460,16,6,sheet_,2)
    slab([(x,y) for x,y in rounded([(-54,-190),(54,-190),(54,-60),(-54,-60)],10,3)],casting,16,14)
    for x in (-40,40):
        for y in (-176,-74):
            slotted(x,y,5,16)
# Dark behind the seat and outside the consoles.
quad([(-446,BACK-4,FLOOR-34),(446,BACK-4,FLOOR-34),(446,BACK-4,-252),(-446,BACK-4,-252)],sheet_,(0,1,0))
with local(0,BACK-4,-600), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
    for x in (-420,-300,-236,236,300,420):
        box(x,40,6,18,612,6,sheet_ if abs(x) != 300 else casting,2)
        for i in range(16):
            rivet(x,-260+i*40,6,3,sheet_)
    for y in (330,120,-110):
        box(0,y,4,880,14,5,sheet_,2)
    for x in (-360,360):
        slab(rounded([(x-44,150),(x+44,150),(x+44,300),(x-44,300)],6,3),casting,6,6)
        for a in (-34,34):
            for y in (162,288):
                slotted(x+a,y,5,6)
        tube(arc([(x-60,-300,14),(x-52,-60,18),(x-56,140,14),(x-50,330,16)],6),8,canvas,12)
        tube(arc([(x+56,-300,12),(x+58,-60,14),(x+52,140,12),(x+56,330,14)],6),4,rubber,8)

# --- Pedals -----------------------------------------------------------------------------------------------------
for s in (-1,1):
    x = s*140
    rows = []
    for i in range(25):
        a = radians(-52+i*96/24)
        r = 86-(2.4 if 2 < i < 22 and i%4 in (0,1) else 0)
        rows.append((900-r*cos(a),-868+r*sin(a)))
    outline = rows+[(y+8,z) for y,z in rows[::-1]]
    loft([[(x+u,y,z) for y,z in outline][::-1] for u in (-50,50)],casting,False)
    for u in (-52,52):
        loft([[(x+u+d,a,b) for a,b in rounded([(836,-940),(880,-946),(910,-882),(900,-806),(850,-796),(816,-862)],18)][::-1] for d in (-2.2,2.2)],casting,False)
        tube([(x+u,890,-872),(x+u,908,-950),(x+u,914,FLOOR)],6.4,casting,12)
        tube([(x+u*1.05,838,-930),(x+u*1.05,822,-866),(x+u*1.05,850,-800)],.9,fitting,6)
    tube([(x-60,842,-944),(x+60,842,-944)],6.4,fitting,18)
    tube([(x-66,896,-872),(x+66,896,-872)],7.4,fitting,16)
    tube([(x,902,-872),(x,930,-760),(x,FRONT,-660)],8.4,casting,14)
    for i in range(3): # Bare metal where the boots rub.
        plank([(x+u,811+abs(i-1)*1.4,-862+i*26+q) for u,q in ((-24,-2),(26,-2.4),(20,2.4),(-28,2))],fitting)

# --- Bucket ------------------------------------------------------------------------------------------------------
SEAT, EDGE, NOSE, CUT, TAIL, GAP = -790, 200, 334, 236, -130, 62 # The cushion: height, sides, ends and the notch.

for s in (-1,1):
    # Side of the bucket: a black pressing with a rolled lip, ribs and bolts.
    pts = [(-190,-985),(300,-985),(346,-940),(346,-838),(322,-806),(150,-776),(-90,-770),(-190,-740)]
    loft([[(s*(207+d),y,z) for y,z in pts][::s] for d in ((0,5) if s > 0 else (5,0))],casting,False)
    tube([(s*209.5,p.x,p.y) for p in arc([(-190,-740,0),(-90,-770,0),(150,-776,0),(322,-806,0),(346,-838,0),(346,-940,0)],5)],3.4,casting,10)
    quad([(s*203,-190,-985),(s*203,346,-985),(s*203,346,-800),(s*203,-190,-740)],caps,(-s,0,0))
# Pan under the cushion, its front and the well of the firing handle.
loft([[(x,y,z) for x,y in rounded([(-206,-190),(206,-190),(206,330),(-206,330)],20,4)] for z in (-985,-852)],casting,False)
for s in (-1,1):
    with local(s*134,331,-906), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
        slab(rounded([(-62,-60),(62,-60),(62,44),(-62,44)],8,3),casting,5,6)
        for a in (-50,50):
            for b in (-48,32):
                slotted(a,b,5,5)


def notch(y):
    """How far the cushion starts from the middle at a place ahead."""
    k = max(0,min(1,(y-CUT)/22))
    return GAP*k*k*(3-2*k)


def crease(x, y):
    """Folds of the worn leather, deeper where the thighs press."""
    q = sin(x*.043+y*.021+1.1)*sin(y*.037-x*.012)+.6*sin(x*.09-y*.061+2)*sin(y*.083+.4)
    fine = abs(sin(x*.05+sin(y*.047)*1.6))**.5*abs(sin(y*.031+sin(x*.055)*1.2))**.5
    return q*2.1-2.6*(1-fine)


def seat_height(x, y):
    """Top of the cushion."""
    a = abs(x)
    d = min(EDGE-a,NOSE-y,y-TAIL)
    if y > CUT-26:
        d = min(d,a-notch(y) if y > CUT else CUT-y+max(0,a-GAP))
    d = max(0,d)
    fall = (1-min(1,d/26))**2.3
    dip = -9*max(0,1-((a-104)/78)**2)*max(0,1-((y-90)/230)**2)
    rise = 9*max(0,min(1,(y-120)/200))
    return SEAT+dip*(1-fall)+rise*(1-fall)+crease(x,y)*(1-fall)-46*fall


def pad_half(s, n=22, m=52):
    """One half of the cushion, from the seam in the middle to the side of the bucket."""
    first = len(vertices)
    for j in range(m+1):
        v = j/m
        y = TAIL+(NOSE-TAIL)*(v+.012*sin(v*tau))
        lo = notch(y)
        for i in range(n+1):
            u = i/n
            u = u+.035*sin(u*tau)*-1
            x = lo+(EDGE-lo)*u
            vertices.append(Vector((s*x,y,seat_height(x,y))))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            q = (a,a+1,a+n+2,a+n+1)
            face(q if s > 0 else q[::-1],cushion,True)
    # Its sides, down to the pan.
    def skirt(ids, out):
        for p,q in zip(ids,ids[1:]):
            k = len(vertices)
            a, b = vertices[p], vertices[q]
            vertices.extend([Vector((a.x,a.y,-858)),Vector((b.x,b.y,-858))])
            four = (p,q,k+1,k)
            n_ = (vertices[four[1]]-vertices[four[0]]).cross(vertices[four[2]]-vertices[four[0]])
            face(four if n_.dot(Vector(out)) > 0 else four[::-1],cushion,True)
    top = first+m*(n+1)
    skirt([top+i for i in range(n+1)],(0,1,0))
    skirt([first+i for i in range(n+1)],(0,-1,0))
    skirt([first+j*(n+1)+n for j in range(m+1)],(s,0,0))
    front = [first+j*(n+1) for j in range(m+1) if vertices[first+j*(n+1)].y > CUT-4]
    skirt(front,(-s,.3,0))


for s in (-1,1):
    pad_half(s)
    # Piping sewn around the top, and the flap with its snap at the front.
    ring_ = [(EDGE-7,y) for y in range(TAIL+8,NOSE-8,18)]+[(EDGE-10,NOSE-7)]+[(EDGE-10-k*18,NOSE-6) for k in range(1,7)]+[(GAP+9,NOSE-8)]+[(notch(y)+7,y) for y in range(NOSE-20,CUT+22,-14)]
    tube([(s*x,y,seat_height(x,y)+1) for x,y in ring_],2.1,hem,8)
    for q in (108,): # Seam across the thigh and along it.
        tube([(s*x,196+(x-60)*.05,seat_height(x,196+(x-60)*.05)+.2) for x in range(6,194,9)],1.3,hem,6)
    for x in (84,172):
        tube([(s*(x-13),NOSE+5,-834),(s*(x+13),NOSE+5,-834)],5,casting,12)
        loft([[(s*x+a,NOSE-4+b,z) for a,b in ((-13,0),(13,0),(13,7),(-13,7))] for z in (-868,-812)],hem,False)

# Black guard and yellow handle that fires the seat, in the notch.
loft([[(x,y,z) for x,y in rounded([(-50,250),(50,250),(50,336),(-50,336)],10,4)] for z in (-985,-830)],casting,False)
loft([[(x*k,292+(y-292)*k,z) for x,y in rounded([(-44,262),(44,262),(44,324),(-44,324)],10,4)] for z,k in ((-830,1),(-822,.86))],rubber,False)
for x in (-32,32):
    slotted(x,318,4.4,-822)
loop_ = arc([(-13,296,-826),(-15,299,-800),(-32,304,-776),(-38,309,-742),(-22,313,-718),(0,314,-712),(22,313,-718),(38,309,-742),(32,304,-776),(15,299,-800),(13,296,-826)],6)
tube(loop_,6.4,rubber,14)
for i in range(1,len(loop_)-3,5):
    tube(loop_[i:i+3],6.9,safety,14)
with local(0,292,-820):
    slab(rounded([(-24,-26),(24,-26),(24,-12),(-24,-12)],2,2),safety,1.4,2)
    say(0,-19,'PULL TO EJECT',3,1.6,rubber)

# --- Side arms --------------------------------------------------------------------------------------------------------
def arm(points, coat, wear=None):
    """Lever pressed from plate: (forward, up, half width, half height) at x of the caller."""
    rows = []
    for y,z,a,b in points:
        rows.append([(u*a,y,z+v*b) for u,v in rounded([(-1,-1),(1,-1),(1,1),(-1,1)],.4,2)])
    loft([r[::-1] for r in rows],coat,False)
    if wear is not None:
        for u in (-1,1):
            tube([(u*(a-.7),y,z+b-.5) for y,z,a,b in points],.8,wear,6)


# Left: the pale arm of the brake parachute over a black bracket.
with local(-221,0,0):
    arm(finer([(-70,-664,7,9),(-20,-650,8,10),(40,-626,9.6,9),(90,-616,11,7),(150,-613,11,6.4),(205,-614,11,6.4),(236,-620,9,6),(244,-626,5,4)],3),worn,steel)
    with local(0,142,-606.2,tau/4):
        say(0,0,'DRAG CHUTE',7.4,.5,rubber)
    for _ in range(34): # Paint worn down to dark metal, mostly along the edges.
        x, y = dice.choice((-9.4,9.4,-8.6,8.6,dice.uniform(-8,8))), dice.uniform(66,228)
        stroke(x,y,x+dice.uniform(-1.6,1.6),y+dice.uniform(.6,4.6),-606.3,dice.uniform(.6,3),dice.choice((casting,sheet_)))
    # Bracket and its bolts.
    loft([[(x,y,z) for y,z in rounded([(-150,-770),(300,-800),(310,-700),(250,-668),(120,-650),(-20,-690),(-150,-700)],14,4)] for x in (-1,6)][::1],caps,False)
    for y,z,r in ((270,-720,8),(200,-690,6),(60,-700,7),(-90,-726,7),(160,-740,5),(290,-770,5)):
        with local(6,y,z), local(0,0,0,tau/4,'Y'):
            disk(0,0,1.6,r,2,steel,18); disk(0,0,2.2,r*.4,1,casting,12)
    # Roller and knob of the lock, in pale castings.
    loft([[(a,262+b,z) for a,b in rounded([(-11,-23),(11,-23),(11,23),(-11,23)],3,3)] for z in (-668,-626)],fitting,False)
    loft([[(-1+a,262+b,z) for a,b in rounded([(-7,-12),(7,-12),(7,12),(-7,12)],2,3)] for z in (-627,-625.6)],shroud,False)
    tube([(-6,262,-630),(6,262,-630)],8,fitting,20)
    for b in (-19,19):
        slotted(-1,262+b,2.8,-626)
    loft([[(-1+a,310+b,z) for a,b in rounded([(-12,-22),(12,-22),(12,22),(-12,22)],3,3)] for z in (-672,-640)],fitting,False)
    turned(-1,310,[(10.4,-640),(10.4,-636),(9,-634)],casting,24)
    loft([oval(-1,310,z,r,r,8) for z,r in ((-640,7),(-622,7.4),(-616,8.6),(-613,8.4))],caps,False); disk(-1,310,-612.6,4.4,1,fitting,16)
    for a in (-1,1):
        for b in (-1,1):
            slotted(-1+a*8.4,310+b*17,2.4,-640)
    tube(arc([(4,-60,-690),(5,20,-712),(5,120,-716),(4,230,-736),(3,300,-760)],5),4,rubber,10)

# Right: the striped arch that frees the harness, with two steel levers beside it.
with local(219,0,0):
    path = arc([(0,-110,-716),(0,-80,-672),(0,-20,-632),(0,60,-610),(0,140,-610),(0,220,-634),(0,276,-684),(0,294,-742)],6)
    def flat(run, a, b, coat):
        rows = []
        for i,p in enumerate(run):
            d = (run[min(i+1,len(run)-1)]-run[max(0,i-1)]).normalized()
            up = Vector((0,-d.z,d.y))
            rows.append([p+Vector((u*a,0,0))+up*v*b for u,v in rounded([(-1,-1),(1,-1),(1,1),(-1,1)],.5,2)][::-1])
        loft(rows,coat,False)
    flat(path,7,5,caps)
    for i in range(2,len(path)-3,2):
        flat([path[i],path[i].lerp(path[i+1],.62)],7.4,5.4,safety)
    tube([p+Vector((-5.8,0,-3.6)) for p in path[3:-3]],.8,fitting,6)
    loft([[(x,y,z) for y,z in rounded([(-150,-770),(300,-800),(312,-730),(240,-690),(-60,-700),(-150,-690)],14,4)] for x in (-6,1)],caps,False)
    for y,z,r in ((250,-730,8),(180,-716,5),(40,-722,7),(-100,-726,7),(120,-750,5)):
        with local(-6,y,z), local(0,0,0,-tau/4,'Y'):
            disk(0,0,1.6,r,2,steel,18); disk(0,0,2.2,r*.4,1,casting,12)
with local(209,0,0):
    arm(finer([(-10,-724,3,8),(30,-690,3.4,8),(80,-664,3.6,7),(150,-654,4,7),(196,-660,4,6),(206,-664,3,4)],3),fitting,steel)
    with local(0,120,-650.4):
        slab(rounded([(-3,-26),(3,-26),(3,26),(-3,26)],1,2),tag,.6,.8)
    rod((-4,196,-658),(6,196,-658),6,caps,18)

# --- Back, head box and rails ------------------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -160-(z+400)*.235


def slab_(x, y, z, w, h, depth, coat, r=6):
    """Upright pressing that follows the lean of the seat."""
    pts = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,3)
    loft([[(x+u,lean(z+v)+y+d,z+v) for u,v in pts][::-1] for d in (-depth/2,depth/2)],coat,False)


def quilted(x, y, z, w, h, thick, coat, channels=0, across=(), n=40, m=44):
    """Cushion that leans with the seat, drawn in by seams across it and creased."""
    first = len(vertices)
    for j in range(m+1):
        v = j/m*2-1
        for i in range(n+1):
            u = i/n*2-1
            edge = (max(0,1-abs(u)**7)*max(0,1-abs(v)**9))**.42
            swell = abs(sin(u*channels*tau/4))**.45 if channels else 1
            tuck = sum(max(0,1-abs(v-k)/.05) for k in across)
            vertices.append(Vector((x+u*w/2,lean(z+v*h/2)+y+(thick*(.62+.38*swell)-7*tuck+crease(x+u*w/2,z+v*h/2)*1.3)*edge,z+v*h/2)))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            face((a,a+n+1,a+n+2,a+1),coat,True)
    around = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],10,4)
    around = [(x+a,lean(z+b)+y+1,z+b) for a,b in around]
    tube(around+around[:1],2.2,piping,8)


slab_(0,-40,-370,396,860,56,casting,16)
quilted(0,-14,-560,336,420,40,back,0,(-.2,.45))
quilted(0,-14,-262,336,150,44,back,0,(0,))
for s in (-1,1):
    quilted(s*180,-8,-560,34,410,44,back,0,(),10,30)
slab_(0,-8,-112,330,150,92,casting,12)
slab_(0,-30,70,312,240,88,casting,14)
quilted(0,30,-112,286,128,20,back,0,(0,),30,24)
for s in (-1,1):
    for z in (-172,-54):
        with local(s*154,lean(z)+38,z), local(0,0,0,-tau/4+.23,'X'):
            slotted(0,0,5,1)
    slab_(s*58,40,-168,62,22,14,fitting,3)
quilted(0,14,44,214,170,36,back,0,(.1,))
slab_(0,-44,-20,346,120,66,wall,20)
for s in (-1,1):
    slab_(s*144,20,56,18,226,58,casting,4)
    slab_(s*206,-46,-330,22,930,84,casting,4)
    slab_(s*206,-2,-330,10,880,10,fitting,2)
    for z in range(-690,40,96):
        with local(s*218,lean(z)-30,z), local(0,0,0,s*tau/4,'Y'):
            disk(0,0,2,4.4,3,rim,12)
    tube([(s*176,lean(z)-70,z) for z in (-760,190)],17,fitting,24)
    tube([(s*176,lean(z)-70,z) for z in (150,214)],20,casting,24)
    for z in (-300,-180,-60):
        with local(s*150,lean(z)+8,z), local(0,0,0,-tau/4+.23,'X'):
            slotted(0,0,5,2)
# Two loops over the head, joined to the face curtain.
for s in (-1,1):
    run = arc([(s*20,lean(196)-6,196),(s*24,lean(206)+36,214),(s*38,lean(204)+66,206),(s*64,lean(196)+76,194),(s*90,lean(204)+66,206),(s*104,lean(206)+36,214),(s*108,lean(196)-6,196)],6)
    tube(run,6.6,rubber,14)
    for i in range(0,len(run)-3,5):
        tube(run[i:i+3],7.1,safety,14)
slab_(0,-20,196,268,18,110,casting,4)
with local(0,lean(120)+22,150), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
    slab(rounded([(-60,-10),(60,-10),(60,10),(-60,10)],2,2),red,2,2)
    say(0,0,'EJECTION SEAT SAFETY PINS',4,2.2)

# --- Harness ------------------------------------------------------------------------------------------------------------------
def lay(points, w, coat, lift=3.4, thick=2.4):
    """Strap that lies on the cushion. Points are (right, forward, height over the cushion)."""
    run = arc([(x,y,h) for x,y,h in points],5)
    rows = []
    for i,p in enumerate(run):
        d = (run[min(i+1,len(run)-1)]-run[max(0,i-1)])
        across = Vector((-d.y,d.x,0)).normalized()
        c = Vector((p.x,p.y,0))
        z = max(seat_height(min(abs((c+across*k*w/2).x),EDGE-24),max(TAIL+24,min(NOSE-24,(c+across*k*w/2).y))) for k in (-1,0,1))
        rows.append(((p.x,p.y,z+lift+p.z),across))
    ribbon(rows,w,coat,thick)
    return [Vector(p) for p,_ in rows]


def frame_buckle(p, angle, w=30, coat=None, tilt=0):
    """Three-bar slide of a strap."""
    coat = fitting if coat is None else coat
    with local(*p,angle), local(0,0,0,tilt,'Y'):
        ring_ = [(a,b,2.6) for a,b in rounded([(-17,-w/2-5),(17,-w/2-5),(17,w/2+5),(-17,w/2+5)],6,3)]
        tube(ring_+ring_[:1],2.6,coat,8)
        for x in (-4,6):
            tube([(x,-w/2-4,3.6),(x,w/2+4,3.6)],2.2,coat,8)


def lug(p, angle, coat=None):
    """Plate with a round eye at the end of a strap."""
    coat = fitting if coat is None else coat
    with local(*p,angle):
        pts = rounded([(-14,-20),(10,-20),(30,-11),(37,0),(30,11),(10,20),(-14,20)],7,3)
        eye = [(22+7.4*cos(i*tau/18),7.4*sin(i*tau/18)) for i in range(18)]
        loft([[(a,b,z) for a,b in pts] for z in (0,2.6)],coat,False)
        disk(22,0,2.8,7.4,.4,shroud,18)
        turned(22,0,[(9.6,2.6),(9,3.8),(7.6,3.6),(7.2,2.7)],coat,20)
        stroke(-9,-14,-9,14,2.8,1.4,casting)


# Brown straps from the crotch, under the others.
lay([(-20,226,2),(-24,160,0),(-34,80,0),(-52,0,0),(-70,-90,2)],40,tan_belt)
lay([(26,214,2),(34,150,0),(52,70,0),(66,-10,0),(76,-96,2)],40,tan_belt)
# Garter leads, coiled at the notch.
coil = [(34*cos(t)*(1-.02*t),204+30*sin(t)*(1-.03*t),seat_height(34*cos(t),204)+7+t*.7) for t in [i*.34 for i in range(38)]]
tube(coil,3.4,rubber,9)
for i in range(1,36,5):
    tube(coil[i:i+2],3.8,tan_belt,9)
# Lap belts of grey webbing: one across the other, with lugs and slides.
for s,pts,cross in ((-1,[(-212,40,34),(-196,44,16),(-160,58,1),(-96,92,3),(-28,118,6),(26,116,7)],.14),(1,[(212,30,34),(196,34,16),(160,52,1),(92,96,8),(20,140,12),(-44,176,12),(-86,196,10)],2.6)):
    run = lay(pts,44,grey_belt)
    e, q = run[-1], run[-3]
    a = Vector((e.x-q.x,e.y-q.y,0)); a = atan2(a.y,a.x)
    lug(e+Vector((0,0,2.6)),a)
    k = len(run)*3//5
    d = run[k+1]-run[k-1]
    frame_buckle(run[k]+Vector((0,0,2)),atan2(d.y,d.x),44,fitting)
    # Release at the hip: a steel box with a spring lever.
    m = run[len(run)//4+1]; d = run[len(run)//4+2]-run[len(run)//4]
    with local(m.x,m.y,m.z+2,atan2(d.y,d.x)):
        loft([[(u,v,h) for u,v in rounded([(-28-q,-27-q),(26+q,-27-q),(26+q,27+q),(-28-q,27+q)],4,3)] for h,q in ((0,0),(8,0),(10,-2.4))],fitting,False)
        box(-6,0,12,24,46,3,worn,2)
        for v in (-15,15):
            slotted(-6,v,4,11.6)
        tube([(18,-30,8),(18,30,8)],5,casting,14)
        for v in (-24,24):
            loft([[(14+a,v+b,h) for a,b in ((-6,-3),(12,-3),(12,3),(-6,3))] for h in (6,15)],blue,False)
# Brown pads and the round box in which all the straps meet.
with local(26,20,seat_height(26,20)+12,-.22):
    loft([[(a,b,z) for a,b in rounded([(-96-q,-32-q),(40,-42-q),(66+q,-22),(66+q,22),(40,40+q),(-96-q,24+q)],16,4)] for z,q in ((-7,0),(-3,2),(1,1),(3,-3))],tan_belt)
    for v in (-26,16):
        for i in range(18):
            stroke(-88+i*7.6,v-(i*.3),-83+i*7.6,v-(i*.3),3.15,.9,thread)
    loft([[(-58+a,-4+b,z) for a,b in rounded([(-15,-24),(15,-24),(15,24),(-15,24)],4,3)] for z in (3,6)],tan_belt,False)
    turned(-58,4,[(6.4,6),(6,8.4),(4,9.4),(.1,9.6)],fitting,20)
    disk(18,-2,8,33,8,casting,40)
    loft([oval(18,-2,z,r,r,44) for z,r in ((6,30),(12,31),(24,31),(27,29.4),(28.4,26))],rim)
    for i in range(32):
        a = i*tau/32
        tube([(18+31*cos(a),-2+31*sin(a),13),(18+31*cos(a),-2+31*sin(a),24)],1.1,casting,5)
    turned(18,-2,[(22,28.4),(21.4,29.2),(20.4,28.6)],fitting,40)
    for a in (0,tau/4):
        with local(18,-2,28.6,a+.5):
            stroke(-18,0,18,0,0,3.2,shroud)
    slotted(18,-2,5,28.4)
    for k in range(5): # Tongues of the straps, held in the rim.
        a = .7+k*1.18
        with local(18,-2,15,a):
            box(38,0,3,22,24,3.4,fitting,2)
# Loose ends that show their stitching, and an olive tab.
lay([(150,150,9),(166,96,9),(182,44,14),(196,-10,24)],26,tan_belt,6)
lay([(-150,214,1),(-140,170,1),(-128,128,2),(-118,96,8)],38,tan_belt,4)
lug(Vector((-150,214,seat_height(150,214)+7)),2.0)
lay([(-196,-30,16),(-150,-46,6),(-104,-54,6),(-70,-70,8)],36,olive_,5)
# Shoulder straps: down the back and on to the hips, their blue slides at the fold.
for s in (-1,1):
    run = arc([(s*58,lean(-160)+44,-160),(s*62,lean(-206)+56,-206),(s*70,lean(-262)+46,-262),(s*80,lean(-360)+46,-360),(s*88,lean(-470)+42,-470),(s*94,lean(-580)+42,-580),(s*98,lean(-690)+46,-690),(s*100,lean(-752)+58,-752),(s*112,-20,seat_height(112,-20)+16),(s*122,24,seat_height(122,24)+16)],5)
    ribbon([(p,(1,0,0)) for p in run],44,tan_belt,2.6)
    run2 = [p+Vector((0,4,1)) for p in run[12:34]]
    ribbon([(p,(1,0,0)) for p in run2],30,grey_belt,2.2)
    e = Vector((s*122,26,seat_height(122,26)+20))
    with local(e.x,e.y,e.z,tau/4), local(0,0,0,.08,'Y'):
        loft([[(u,v,h) for u,v in rounded([(-24,-31),(24,-31),(24,31),(-24,31)],5,3)] for h in (-1,2.4)],blue,False)
        box(-4,0,3.4,26,40,1.4,tan_belt,1)
        for x in (-19,19):
            tube([(x,-31,3),(x,31,3)],4.2,blue,12)
        for v in (-28,28):
            loft([[(a,v+b,h) for a,b in ((-22,-4),(22,-4),(22,4),(-22,4))] for h in (2,8)],blue,False)
    slab_(s*82,46,-404,56,58,8,fitting,8)
    for h in (-17,17):
        rod((s*82-27,lean(-404)+54,-404+h),(s*82+27,lean(-404)+54,-404+h),5.6,blue,18)

# --- Hoses ---------------------------------------------------------------------------------------------------------------------------
corrugated([(-196,-88,-720),(-176,-60,-744),(-150,-70,-764),(-140,-110,-770)],14,canvas)
corrugated([(190,-110,-600),(172,-84,-660),(150,-80,-720),(150,-100,-760)],13,rubber)
tube([(190,-112,-594),(188,-106,-612)],16,fitting,20)

def drop_unseen(reach=(180,200,150), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, what lies under
    the cushion or behind the back."""
    import lettering
    eyes = [Vector((x,y,z)) for x in (-reach[0],0,reach[0]) for y in (-reach[1]*.4,0,reach[1]) for z in (-reach[2],reach[2])]
    solid = [i for i,look in enumerate(surfaces) if look[0] != ink]
    tree = BVHTree.FromPolygons(vertices,[faces[i] for i in solid])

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
        for spot in [middle+n*.05]+[middle.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]:
            for e in facing:
                way = spot-e
                if tree.ray_cast(e,way.normalized(),way.length-.12)[0] is None:
                    return True
        return False

    place, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if shown(ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


drop_unseen()
build('Kurnass seat', str(Path(__file__).with_suffix('.glb')), 'Kurnass', lit=True)

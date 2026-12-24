"""F/A-18F seat with its straps and handles, the floor, the footwells, the pedals and what lies
behind the seat.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import cos, exp, pi, sin, tau, radians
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

for coat,rgb in [(shell,'8a949f'),(rail,'33363b'),(rim,'5f6368'),(rubber,'222426'),(nickel,'b7b6b1'),(safety,'d59a1c'),(ink,'d8dad6'),(red,'a5231b')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9b9a95', .5, .4)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
cushion = paint('Satin nylon', '45463a', .0, .95)
hem = paint('Cushion seam', '33351f', .0, .9)
back = paint('Seat cover', '40423a', .0, .85)
piping = paint('Cover seams', '2f331f', .0, .85)
webbing = paint('Blue webbing', '4b515b', .0, .85)
paint('Trim', '2c3036', .0, .9) # The stitches of tray_craft.py.
pad = paint('Head pads', '222322', .02, .75)
casting = paint('Seat castings', '43474c', .3, .5)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
ground = paint('Floor', '87919b', .2, .6)
wall = paint('Inner wall', '4a4e53', .1, .7)
sheet_ = paint('Side panels', '808992', .15, .6)
green = paint('Oxygen green', '29422f', .05, .4)
brass = paint('Brass', 'a87a32', .6, .35)
primer = paint('Primer', '737c85', .03, .75)
plate_ = paint('Worn enamel', '9aa3ab', .3, .45)
yellow = paint('Yellow tags', 'c8a21c', .0, .6)

FLOOR, BACK, CONSOLE = -1080, -520, 226


# --- Floor, footwells and pedals ---------------------------------------------------------------------------
def floor_():
    plank([(-600,BACK,FLOOR-30),(600,BACK,FLOOR-30),(600,1150,FLOOR-30),(-600,1150,FLOOR-30)],wall)
    dice = Random(4)
    for s in (-1,1):
        a, b = (98,222) if s > 0 else (-222,-98)
        # Trough for the heel, which rises toward the pedal.
        path = [(BACK,FLOOR),(640,FLOOR),(770,FLOOR+20),(884,FLOOR+92),(930,FLOOR+150)]
        rows = [[(x,y,z) for x in (a,a+6,(a+b)/2,b-6,b)] for y,z in path]
        first = len(vertices)
        for row in rows:
            vertices.extend(Vector((x,y,z+(10 if i in (0,4) else 0))) for i,(x,y,z) in enumerate(row))
        for j in range(len(rows)-1):
            for i in range(4):
                p = first+j*5+i
                face((p,p+1,p+6,p+5),ground,False)
        for y,z in ((520,FLOOR),(600,FLOOR),(690,FLOOR+8),(800,FLOOR+38)):
            for x in (a+16,b-16):
                disk(x,y,z+2.4,4,5,steel,12)
        # Scuffed through to the primer.
        for i in range(70):
            y = dice.gauss(760,70)
            if not 648 < y < 876:
                continue
            z = FLOOR+20*(y-640)/130 if y < 770 else FLOOR+20+72*(y-770)/114
            x = max(a+12,min(b-12,(a+b)/2+dice.gauss(0,26)))
            w, l = dice.uniform(.3,1.3), dice.uniform(3,13)
            k = .154 if y < 770 else .632
            t = dice.uniform(-.5,.5)
            pts = [Vector((-w,-l)),Vector((w*.4,-l*.8)),Vector((w,l*.7)),Vector((-w*.5,l))]
            pts = [Vector((p.x*cos(t)-p.y*sin(t),p.x*sin(t)+p.y*cos(t))) for p in pts]
            plank([(x+p.x,y+p.y,z+p.y*k+.6) for p in pts],primer)
        # Sides of the well ahead of the consoles, their frames and the lines that run forward.
        side = [(s*(CONSOLE+6),744,FLOOR-30),(s*(CONSOLE+6),1150,FLOOR-30),(s*(CONSOLE+6),1150,-560),(s*(CONSOLE+6),744,-560)]
        plank(side if s < 0 else side[::-1],sheet_)
        for y in (800,900,1000,1100):
            box(s*(CONSOLE-1),y,-570,12,18,500,sheet_,2)
        for k in range(4):
            x, y = s*(212-k*9), 960+k*30
            tube(arc([(x,y,-560),(x-s*6,y-16,-680),(x+s*3,y-28,-800),(x-s*3,y-8,-900),(x,y+20,-1080)],6),5.4-k*.7,rubber if k%2 else casting,10)
    # Foot of the pedestal and the dark ahead of the feet.
    loft([[(x,y,z) for x,y in rounded([(-94,748),(94,748),(94,1140),(-94,1140)],6,2)] for z in (FLOOR-30,-864)],sheet_,False)
    for x in (-80,80):
        for z in (-1040,-960,-890):
            rod((x,749,z),(x,745.6,z),3.4,rim,12)
    plank([(-306,1148,FLOOR-30),(306,1148,FLOOR-30),(306,1148,-540),(-306,1148,-540)],shroud)
    plank([(-660,BACK-8,FLOOR-30),(660,BACK-8,FLOOR-30),(660,BACK-8,-440),(-660,BACK-8,-440)],shroud)


def pedals():
    """Worn plates with three lightening holes, on arms that hang from above."""
    for s in (-1,1):
        x = s*162
        # Side view of the plate: it leans away and rolls over at its top.
        side = [(884,-846),(888,-836),(908,-790),(922,-756),(930,-744),(942,-738),(954,-742)]
        inner = [(892,-849),(895,-838),(915,-792),(928,-760),(935,-750),(943,-745),(953,-748)]
        loft([[(x+u*k,y,z) for y,z in side]+[(x+u*k,y,z) for y,z in inner[::-1]] for u,k in ((-60,1),(60,1))][::-1],plate_,False)
        a, b = Vector((0,888,-836)), Vector((0,922,-756))
        way = (b-a).normalized()
        slant = -atan_(b.z-a.z,b.y-a.y)
        for u in (-38,0,38):
            with local(x+u,(a.y+b.y)/2,(a.z+b.z)/2), local(0,0,0,-slant,'X'):
                # z now points at the pilot.
                turned(0,0,[(15,-.2),(14.6,1.8),(13.4,2.6),(12.2,2),(11.6,.2)],plate_,36)
                disk(0,0,.7,12,.6,shroud,32)
        for u in (-54,54):
            with local(x+u,(a.y+b.y)/2,(a.z+b.z)/2), local(0,0,0,-slant,'X'):
                for v in (-30,30):
                    disk(0,v,1.8,3.2,3,steel,12)
        # Ribbed tread along the lower edge.
        for i in range(4):
            p = a.lerp(b,.02+i*.055)
            rod((x-52,p.y-1.4,p.z+.6),(x+52,p.y-1.4,p.z+.6),1.7,rubber,8)
        for u in (-66,66):
            tube([(x+u,900,-850),(x+u,934,-800),(x+u,956,-700),(x+u,962,-560)],7.4,casting,14)
        rod((x-72,938,-792),(x+72,938,-792),7,fitting,20)


def atan_(z, y):
    from math import atan2
    return atan2(z,y)


# --- Pan and cushion ------------------------------------------------------------------------------------------
def pan(inset):
    x, w, front, cut, rear = 203-inset, 58+inset, 372-inset, 300-inset, -128+inset
    return rounded([(-x,rear),(x,rear),(x,front),(w,front),(w,cut),(-w,cut),(-w,front),(-x,front)],26,6)


def seat_pan():
    loft([[(x,y,z) for x,y in pan(8)] for z in (-1010,-778)],casting,False)
    loft([[(x,y,z) for x,y in pan(-3)] for z in (-806,-764)],casting,False)
    line_ = [Vector((x,y,-764)) for x,y in pan(-3)]
    tube(line_+line_[:1],3,steel,10)


def top(x, y):
    """Height of the cushion away from its edges."""
    valley = 15*exp(-(x/26)**2)*min(1,max(0,(y+140)/120))
    thigh = 7*sin(min(1,abs(x)/200)*pi)*max(0,min(1,(y+60)/300))
    dent = 13*exp(-((abs(x)-88)/70)**2-((y-40)/120)**2) # Where the pilot sits.
    slack = noise.noise(Vector((x*.013,y*.016,3)))*6+noise.noise(Vector((x*.035,y*.03,9)))*2.4
    return -720-valley+thigh-dent+slack


def cushion_():
    """Waffle cloth over foam: two lobes with a valley between them, held by a piped seam."""
    edge = [Vector(p) for p in pan(1)]
    n = len(edge)
    def inside(p):
        hit = False
        for a,b in zip(edge,edge[1:]+edge[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < a.x+(p.y-a.y)/(b.y-a.y)*(b.x-a.x):
                hit = not hit
        return hit
    def off(p):
        near = 1e9
        for a,b in zip(edge,edge[1:]+edge[:1]):
            t = max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared))
            near = min(near,(p-a.lerp(b,t)).length_squared)
        return near**.5 if inside(p) else -1
    CELL = 9.6
    step = CELL/3
    points, depths = list(edge), [0]*n
    for j in range(-42,120):
        for i in range(-65,66):
            p = Vector((i*step,j*step))
            d = off(p)
            if d > 1.5:
                points.append(p); depths.append(d)
    flat = geometry.delaunay_2d_cdt(points,[(i,(i+1)%n) for i in range(n)],[],1,1e-4)
    def height(p, d):
        rise = 1-(1-min(1,d/54))**2.3
        # Square cells with raised threads.
        u, v = p.x/CELL, p.y/CELL
        weave = (max(abs(cos(pi*u)),abs(cos(pi*v)))**3-.5)*2.4*max(0,min(1,(d-10)/16)) # Flat where it curls over.
        seam = 5*exp(-((abs(p.x)-150)/3.4)**2)*min(1,d/20) # Boxing along the thighs.
        return -764+(top(p.x,p.y)+764)*rise+weave-seam
    first = len(vertices)
    lookup = [src[0] for src in flat[3]]
    vertices.extend(Vector((p.x,p.y,height(p,depths[k]))) for p,k in zip(flat[0],lookup))
    for ids in flat[2]:
        face([first+i for i in ids],cushion,True)
    line_ = [Vector((x,y,-763)) for x,y in pan(.6)]
    tube(line_+line_[:1],2.6,hem,8)


def firing_handle():
    """Striped loop on two steel ferrules, in the notch between the legs."""
    y = 338
    loft([[(u,v,z) for u,v in rounded([(-48,y-26),(48,y-26),(48,y+30),(-48,y+30)],8,4)] for z in (-1000,-744)],casting,False)
    loft([[(u*k,y+(v-y)*k,z) for u,v in rounded([(-42,y-22),(42,y-22),(42,y+26),(-42,y+26)],8,4)] for z,k in ((-744,1),(-738,.9))],rubber,False)
    turned(0,y-6,[(13,-738),(13,-734),(10,-732),(8,-733)],steel,28)
    small(0,y-6,5,-735)
    for s in (-1,1):
        rod((s*18,y+4,-740),(s*17,y+12,-700),9.6,fitting,24)
        rod((s*17,y+12,-700),(s*17,y+13.4,-694),11,fitting,24)
        for i in range(6): # Flexible sleeves above them.
            p = Vector((s*17,y+13.4,-694)).lerp(Vector((s*20,y+18,-664)),i/6)
            q = Vector((s*17,y+13.4,-694)).lerp(Vector((s*20,y+18,-664)),(i+.8)/6)
            rod(p,q,8.6,rubber,20)
    loop_, m = [], 72
    for i in range(m+1):
        a = radians(-152+304*i/m)
        loop_.append(Vector((46*sin(a),y+24+(cos(a)+1)*4,-622+45*cos(a))))
    for i in range(0,m,6):
        tube(loop_[i:i+7],9.6,(safety,rubber)[i//6%2],20)


# --- Handles beside the seat --------------------------------------------------------------------------------
def striped(w, h, z, bars=3, step=11):
    """Black bars at both ends of a yellow plate."""
    for s in (-1,1):
        for i in range(bars):
            x = s*(w/2-8-i*step)
            plank([(x-4,-h/2,z),(x,-h/2,z),(x+4,h/2,z),(x,h/2,z)],rubber)


def beams():
    for s in (-1,1):
        box(s*214,96,-708,18,560,60,casting,3)
        tube([(s*206,-180,-707),(s*206,372,-707)],1.6,steel,8)
        for i in range(8):
            with local(s*214,340-i*68,-708):
                disk(0,0,1.4,3.6,2,steel,12)
        box(s*214,372,-716,18,14,70,casting,3)
    # Right: the handle that arms the seat, and the one that frees the pilot by hand.
    with local(212,304,-690), local(0,0,0,-.12,'X'):
        rod((0,-44,-16),(0,44,-16),5,steel,16)
        loft([[(u,v,z) for u,v in rounded([(-15,-52),(15,-52),(15,52),(-15,52)],4,3)] for z in (-12,14)],safety,False)
        with local(0,0,14.3,-tau/4):
            striped(104,30,.1,2)
            say(0,0,'ARMED',11.4,.2,rubber)
    with local(212,132,-694):
        loft([[(u,v,z) for u,v in rounded([(-13,-92),(13,-92),(13,92),(-13,92)],6,3)] for z in (-14,6)],casting,False)
        box(0,0,14,22,150,8,safety,2)
        with local(0,0,14.1,-tau/4):
            striped(150,22,.1,2)
            say(0,0,'MANUAL OVERRIDE HANDLE',5.4,.2,rubber)
        for v in (-84,84):
            disk(0,v,8,5,3,steel,20)
    # Left: lock of the shoulder harness and the switch that lifts the seat.
    with local(-212,232,-700):
        box(0,0,10,20,150,16,rail,3)
        rod((-2,30,8),(6,56,34),4,steel,16)
        loft([oval(6,58,z,r,r,28) for z,r in ((26,4),(29,12),(40,12),(43,9))],rim)
    with local(-212,104,-700):
        box(0,0,26,24,64,30,rail,4)
        turned(0,0,[(8.4,26),(8.4,28),(7,29),(5,28.6),(4.8,27)],steel,26)
        disk(0,0,27.2,5,1,red,20)
        loft([oval(0,(z-28)*.3,z,r,r,16) for z,r in ((27,2.4),(36,2.8),(43,3.8),(46,3),(47,1.4))],nickel)


# --- Back, head box and what stands behind -----------------------------------------------------------------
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
            sag = noise.noise(Vector((u*2.2,v*2.6,x*.01+z*.003)))*3
            vertices.append(Vector((x+u*w/2,lean(z+v*h/2)+y+(thick*(.62+.38*swell)-6*tuck+sag)*edge,z+v*h/2)))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            face((a,a+n+1,a+n+2,a+1),coat,True)
    around = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],10,4)
    around = [(x+a,lean(z+b)+y+1,z+b) for a,b in around]
    tube(around+around[:1],2.2,piping,8)


def back_():
    slab_(0,-40,-330,384,900,56,casting,16)
    quilted(0,-14,-526,340,400,34,back,3,(-.45,.2))
    quilted(0,-14,-262,340,110,40,back)
    for s in (-1,1):
        quilted(s*154,-6,-516,44,384,34,back,0,(),16)
    # Container of the parachute with the rest for the head in front of it.
    slab_(0,-8,-116,346,176,92,casting,10)
    slab_(0,-30,84,330,250,110,casting,18)
    slab_(0,26,60,236,190,26,rail,8)
    quilted(0,38,60,220,176,26,pad)
    for s in (-1,1):
        slab_(s*150,30,70,34,180,60,casting,8)
        # Main beams, with the arms of the pitot tubes folded beside the head.
        slab_(s*196,-50,-330,30,930,86,casting,4)
        slab_(s*196,-4,-330,14,880,10,fitting,2)
        for z in range(-690,40,96):
            with local(s*212,lean(z)-30,z), local(0,0,0,s*tau/4,'Y'):
                disk(0,0,2,4.4,3,rim,12)
        slab_(s*196,-30,186,34,120,60,casting,6)
        tube([(s*196,lean(190)-10,190),(s*222,lean(196)+16,206),(s*226,lean(196)+66,210)],9,casting,14)
        rod((s*226,lean(196)+60,210),(s*226,lean(196)+96,212),12,rim,24)
        rod((s*226,lean(196)+95,212),(s*226,lean(196)+97,212),9.4,shroud,24)
    # Bulkhead with its stiffeners and rivets.
    plank([(600,BACK,FLOOR-30),(-600,BACK,FLOOR-30),(-600,BACK,-432),(600,BACK,-432)],wall)
    for x in (-430,-290,290,430):
        box(x,BACK+7,-436,18,14,560,wall,2)
        for i in range(14):
            for u in (-14,14):
                with local(x+u,BACK,-450-i*36), local(0,0,0,-tau/4,'X'):
                    loft([oval(0,0,h,r,r,10) for h,r in ((-.4,3.4),(.8,3),(1.5,1.4))],wall)
    # Hood over the instruments of the other seat.
    rows = []
    for y,k,z in ((BACK-14,.90,-9),(BACK-18,.96,-2),(BACK-26,1,0),(BACK-190,1.05,16),(BACK-330,1.05,22)):
        ring_ = [(x*k,y,(-470+(h+470)*k)+z) for x,h in [(cos(pi*i/24)*356,-470+215*sin(pi*i/24)**.75) for i in range(25)]]
        rows.append(ring_)
    loft([row for row in rows],rail)


# --- Oxygen bottle and straps ----------------------------------------------------------------------------------
def bottle():
    a, b = Vector((-238,-126,-690)), Vector((-238,-226,-300))
    way = (b-a).normalized()
    u = way.orthogonal().normalized(); v = way.cross(u)
    long = (b-a).length
    loft([[a+way*t+(u*cos(i*tau/36)+v*sin(i*tau/36))*r for i in range(36)] for t,r in ((0,8),(6,18),(16,25),(28,28),(long-26,28),(long-10,21),(long,9))],green)
    for t in (.2,.78):
        p = a+way*long*t
        loft([[p+way*h+(u*cos(i*tau/36)+v*sin(i*tau/36))*29.2 for i in range(36)] for h in (-9,9)],hem)
    rod(a-way*30,a+way*2,11,brass,24)
    rod(a-way*16+Vector((0,-6,0)),a-way*16+Vector((0,30,4)),11,brass,24)


def straps():
    for s in (-1,1):
        # Lap belt over the bolster, its buckle and tab, all on the cushion.
        lay = [(166,80),(144,86),(122,92),(100,98),(84,102)]
        run = arc([(s*214,58,-752),(s*207,64,-730),(s*195,71,-712)]+[(s*x,y,top(s*x,y)+4) for x,y in lay])
        ribbon([(p,(0,1,0)) for p in run],46,webbing)
        with local(s*78,104,top(s*78,104)+8,(0 if s < 0 else tau/2)+s*.2):
            loft([[(u,v,d) for u,v in rounded([(-36,-24),(20,-30),(38,-20),(38,20),(20,30),(-36,24)],8)] for d in (-2.6,2.6)],fitting,False)
            box(-14,0,3.4,26,38,2,hem,3)
            rod((-14,-22,5),(-14,22,5),5,steel,16); rod((4,-26,4),(4,26,4),4,steel,14)
            box(22,0,4,18,28,3,nickel,3)
        # Shoulder strap: from the reel to the roller fitting, and on to the lap.
        run = arc([(s*62,lean(-60)+34,-196),(s*66,lean(-206)+50,-212),(s*74,lean(-250)+38,-256),(s*84,lean(-318)+38,-320),(s*88,lean(-380)+36,-376)])
        ribbon([(p,(1,0,0)) for p in run],44,webbing)
        x, z = s*90, -404
        slab_(x,38,z,54,62,10,fitting,8)
        y = lean(z)+40
        for h in (-20,18):
            rod((x-26,y+10,z+h),(x+26,y+10,z+h),8,steel,28)
        run = arc([(s*91,lean(-430)+38,-428),(s*95,lean(-520)+34,-520),(s*102,lean(-640)+38,-630),(s*106,lean(-690)+52,-694),(s*108,14,top(s*108,14)+5)])
        ribbon([(p,(1,0,0)) for p in run],44,webbing)


floor_()
pedals()
seat_pan()
cushion_()
firing_handle()
beams()
back_()
bottle()
straps()

build('Hornet seat', str(Path(__file__).with_suffix('.glb')), 'Hornet', lit=True)

"""A-10C seat, its straps, the floor and the pedals.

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

for coat,rgb in [(shell,'7d858d'),(rail,'33302e'),(rim,'625f5b'),(rubber,'2a2827'),(nickel,'b3b2ad'),(safety,'cf940c'),(ink,'e4e2d8')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9b9a95', .5, .4)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
cushion = paint('Worn cushion', '6b5b43', .0, .9)
hem = paint('Cushion seam', '3a3126', .0, .9)
back = paint('Seat cover', '45472f', .0, .85)
piping = paint('Cover seams', '2f3122', .0, .85)
webbing = paint('Blue webbing', '5f6771', .0, .85)
thread = paint('Trim', '1f252d', .0, .9)
pad = paint('Head pads', '2e2e2d', .02, .75)
casting = paint('Seat castings', '4b4a47', .3, .55)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
ground = paint('Floor', '84888c', .2, .6)
wall = paint('Inner wall', '43413f', .1, .65)
aluminium = paint('Side panels', '7b8188', .15, .6)

FLOOR, SEAT = -930, -646


def rounded(points, r, steps=5):
    """Closed outline with round corners."""
    pts = [Vector((*p,0)) for p in points]
    out = []
    for i,p in enumerate(pts):
        a, b = pts[i-1]-p, pts[(i+1)%len(pts)]-p
        d = min(r,a.length*.48,b.length*.48)
        for j in range(steps+1):
            t = j/steps
            q = p+a.normalized()*d*(1-t)**2+b.normalized()*d*t*t
            out.append((q.x,q.y))
    return out


def ribbon(points, w, mat, thick=2.4, stitched=True):
    """Strap along a path; `points` are (place, direction across)."""
    rows, path = [], [Vector(p) for p,_ in points]
    for i,(p,across) in enumerate(points):
        along = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        u = Vector(across); u = (u-along*u.dot(along)).normalized()
        n = along.cross(u)
        n = n if n.z+n.y*.8 > 0 else -n
        c = path[i]
        rows.append((c,u,n,along))
    ring_ = lambda c,u,n: [c+u*(a*w/2)+n*(b*thick/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    order = rows[0][1].cross(rows[0][2]).dot(rows[0][3]) > 0
    loft([ring_(c,u,n) if order else ring_(c,u,n)[::-1] for c,u,n,_ in rows],mat)
    if stitched:
        for (c,u,n,_),(d,v,m,_) in zip(rows,rows[1:]):
            long = (d-c).length
            k = max(1,round(long/8))
            for i in range(k):
                for side in (-1,1):
                    a, b = c.lerp(d,(i+.2)/k), c.lerp(d,(i+.75)/k)
                    o, q = u*(side*(w/2-4)), n*(thick/2+.25)
                    way = (b-a).normalized(); cross = way.cross(n)*.5
                    first = len(vertices)
                    pts = [a+o+q-cross,b+o+q-cross,b+o+q+cross,a+o+q+cross]
                    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(n) < 0:
                        pts = pts[::-1]
                    vertices.extend(tray_kit.frame @ p for p in pts)
                    face(range(first,first+4),thread)


def arc(points, n=6):
    """More points between the corners of a strap."""
    out = []
    for i in range(len(points)-1):
        a, b, c, d = (Vector(points[max(0,min(len(points)-1,k))]) for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)/2)
    return out+[Vector(points[-1])]


# --- Floor, toe board and the front of the well ----------------------------------------------------------
def plank(points, coat):
    first = len(vertices)
    vertices.extend(Vector(p) for p in points)
    face(range(first,first+len(points)),coat)


ramp = [(-480,FLOOR),(640,FLOOR),(985,-772),(1010,-560)]
for (a,h),(b,k),coat in zip(ramp,ramp[1:],(ground,ground,wall)):
    plank([(-246,a,h),(246,a,h),(246,b,k),(-246,b,k)],coat)
plank([(-246,1010,-570),(246,1010,-570),(246,1010,-420),(-246,1010,-420)],shroud)
for s in (-1,1):
    side = [(s*243,740,-420),(s*243,1012,-420),(s*243,1012,FLOOR),(s*243,740,FLOOR)]
    plank(side,wall)
    plank(side[::-1],wall)
    # Rows of screws and the joints of the floor plates.
    for y in range(-60,640,70):
        for x in (52,232):
            small(s*x,y,3,FLOOR)
    for y,z in ((690,FLOOR+20.4),(790,FLOOR+66.2),(890,FLOOR+112),(960,FLOOR+144)):
        for x in (118,176,232):
            with local(s*x,y,z), local(0,0,0,radians(24.6),'X'):
                small(0,0,3,.4)
    stroke(s*46,-400,s*46,640,FLOOR+.5,1.4,shroud)
stroke(-240,300,240,300,FLOOR+.5,1.4,shroud)
stroke(-240,640,240,640,FLOOR+.7,2.4,shroud)
# Foot of the pedestal.
loft([[(x,y,z) for x,y in [(-103,a),(103,a),(103,800),(-103,800)]] for a,z in ((590,FLOOR),(634,-756))],aluminium,False)
for x in (-88,88):
    for z in (-900,-800):
        rod((x,598+(z+900)*.25,z),(x,592+(z+900)*.25,z),3.4,rim,12)

# --- Pedals: ribbed rolls on two arms -------------------------------------------------------------------------
for s in (-1,1):
    x = s*166
    profile = []
    for i in range(49):
        a = radians(-62+i*170/48)
        r = 44-(4.4 if 6 < i < 39 and i%4 in (0,1) else 0)
        profile.append((-r*cos(a),r*sin(a)))
    profile += [(38,40),(38,-36)]
    rows = [[(x+u,905+y*k,-694+z*k) for y,z in profile] for u,k in ((-54,.93),(-52,1),(52,1),(54,.93))]
    loft(rows,aluminium,False)
    for u in (-60,60):
        loft([[(x+u+d,905+a,-694+b) for a,b in rounded([(-34,-40),(10,-62),(44,-30),(40,38),(4,50),(-30,30)],14)] for d in (-3,3)],casting,False)
        tube([(x+u,915,-720),(x+u,936,-820),(x+u,930,-868)],8,casting,12)
    rod((x-64,922,-742),(x+64,922,-742),8,fitting,18)
    loft([[(x+u,y,z) for u,y,z in ((-46,800,-856.6),(46,800,-856.6),(46,882,-819),(-46,882,-819))],[(x+u,y,z) for u,y,z in ((-46,797,-850),(46,797,-850),(46,879,-812),(-46,879,-812))]],aluminium,False)
    for i in range(5):
        y = 808+i*16
        rod((x-42,y,-849+(y-800)*.458),(x+42,y,-849+(y-800)*.458),2,casting,8)

# --- Pan of the seat ------------------------------------------------------------------------------------------------------
def pan(inset):
    x, w, front, cut, rear = 203-inset, 70+inset, 424-inset, 336-inset, -128+inset
    return rounded([(-x,rear),(x,rear),(x,front),(w,front),(w-14,cut),(-w+14,cut),(-w,front),(-x,front)],34)


loft([[(x*.985,y,z) for x,y in pan(6)] for z in (FLOOR,-690)],casting,False)
heights = [(6,-694,hem),(2,-690,hem),(1,-680,cushion),(0,-668,cushion),(1.6,-658,cushion),(5,-651,cushion),(10,-647.4,cushion),(17,-645.4,cushion),(28,-644.4,cushion),(44,-645,cushion),(66,-647,cushion)]
last = None
for inset,z,coat in heights:
    first = len(vertices)
    ring_ = pan(inset)
    vertices.extend(Vector((x,y,z+(0 if inset < 8 else 5*sin(x/57)**2*max(0,min(1,(y+80)/260))))) for x,y in ring_)
    ids = list(range(first,first+len(ring_)))
    if last:
        for i in range(len(ids)):
            face((last[i-1],last[i],ids[i],ids[i-1]),coat,True)
    last = ids
# The middle is sewn to the last ring as one gently worn sheet.
face(last,cushion,True)
# Seam that runs around the edge.
line_ = [Vector((x,y,-664)) for x,y in pan(-.8)]
tube(line_+line_[:1],1.7,hem,8)

# --- Back, head box and rails ----------------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -178-(z+225)*.30


def slab_(x, y, z, w, h, depth, coat, r=6):
    """Upright pressing that follows the lean of the seat."""
    pts = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,3)
    loft([[(x+u,lean(z+v)+y+d,z+v) for u,v in pts][::-1] for d in (-depth/2,depth/2)],coat,False)


slab_(0,-40,-265,372,850,56,casting,16)
rows = []
N, M = 60, 62
for j in range(M+1):
    v = j/M; z = -640+v*566
    row = []
    for i in range(N+1):
        u = i/N*2-1
        side = min(1,(1-abs(u))*166/14)**.5
        end = min(1,min(v,1-v)*566/16)**.5
        bolster = 15*max(0,min(1,(abs(u)-.60)/.16))
        tuck = -5*max(0,1-abs(abs(u)-.60)/.035)
        ribs = -4.4*max(0,1-abs(((z+640)%71)-35)/4) if abs(u) < .60 and -560 < z < -190 else 0
        bow = 12*sin(v*tau/2)
        row.append(Vector((u*166,lean(z)-14+(22+bolster+bow+tuck+ribs)*side*end,z)))
    rows.append(row)
first = len(vertices)
for row in rows:
    vertices.extend(row)
for j in range(M):
    for i in range(N):
        a = first+j*(N+1)+i
        face((a,a+N+1,a+N+2,a+1),back,True)
for x in (-1,1):
    tube([(x*165,lean(z)-8,z) for z in (-630,-500,-360,-220,-84)],2.4,piping,8)
slab_(0,14,-22,300,96,84,casting,14)
slab_(0,34,-4,214,120,44,pad,18)
def puffed(x, y, z, w, h, seams):
    """Cushion that leans with the seat, drawn in by seams across it and piped around its edge."""
    first, across, up = len(vertices), 28, 40
    for j in range(up+1):
        v = j/up*2-1
        for i in range(across+1):
            u = i/across*2-1
            edge = (max(0,1-abs(u)**5)*max(0,1-abs(v)**5))**.45
            tuck = sum(max(0,1-abs(v-k)/.09)**1.5 for k in seams)
            vertices.append(Vector((x+u*w/2*(1-.05*abs(v)**8),lean(z+v*h/2)+y+15*edge-6*tuck*edge,z+v*h/2*(1-.05*abs(u)**8))))
    for j in range(up):
        for i in range(across):
            a = first+j*(across+1)+i
            face((a,a+across+1,a+across+2,a+1),pad,True)
    around = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],12,4)
    around = [(x+a,lean(z+b)+y+1,z+b) for a,b in around]
    tube(around+around[:1],2.2,piping,8)
    for k in seams:
        b = z+k*h/2
        for i in range(int(w/9)-2):
            a = x-w/2+12+i*9
            stroke3 = [(a,lean(b)+y+10.4,b),(a+5,lean(b)+y+10.4,b)]
            tube(stroke3,.7,thread,6)


puffed(0,56,-4,206,112,(-.36,.36))
slab_(0,10,80,232,64,60,casting,12)
for s in (-1,1):
    slab_(s*186,-46,-272,30,866,74,casting,4)
    slab_(s*186,-6,-263,15,812,12,fitting,2)
    slab_(s*142,20,-24,54,86,66,pad,12)
    puffed(s*142,53,-24,50,80,(0,))
    slab_(s*150,40,66,66,46,30,casting,10)
    rod((s*188,lean(90)-10,90),(s*188,lean(90)+92,90),11,rim,24)
    rod((s*188,lean(90)+92,90),(s*188,lean(90)+95,90),8,shroud,20)
    for z in (-560,-430,-300,-170):
        rod((s*203,lean(z)-40,z),(s*208,lean(z)-40,z),7,rim,6)
# Dark bulkhead behind it.
plank([(-500,-486,FLOOR),(500,-486,FLOOR),(500,-486,-430),(-500,-486,-430)][::-1],wall)

# --- Straps: two over each side of the pan, two over the shoulders ------------------------------------------------
def buckle(x, y, z, turn, tilt=0):
    """Steel end of a lap strap, lying on the cushion."""
    with local(x,y,z,turn), local(0,0,0,tilt,'Y'):
        loft([[(u,v,d) for u,v in rounded([(-30,-26),(16,-30),(30,-18),(30,18),(16,30),(-30,26)],8)] for d in (-2.4,2.4)],fitting,False)
        rod((-20,-27,6),(-20,27,6),4.6,steel,14)
        box(8,0,4.4,20,28,3,casting,3)
        rod((22,-9,2),(22,-9,6),4,steel,14); rod((22,9,2),(22,9,6),4,steel,14)


for s in (-1,1):
    for y,z_end,x_end,drift in ((96,-640.6,78,-14),(-22,-641,64,20)):
        run = arc([(s*222,y,-700),(s*214,y,-664),(s*201,y,-642),(s*176,y+drift*.2,-636),(s*140,y+drift*.6,-634),(s*110,y+drift,-638),(s*x_end,y+drift*1.1,z_end+2)])
        ribbon([(p,(0,1,0)) for p in run],46,webbing)
        buckle(s*(x_end-14),y+drift*1.1,z_end+5,0 if s < 0 else tau/2)
    # Shoulder strap with its roller fitting.
    run = arc([(s*74,lean(-60)-6,-52),(s*76,lean(-76)+52,-74),(s*80,lean(-130)+50,-130),(s*86,lean(-220)+56,-220),(s*90,lean(-318)+58,-318)])
    ribbon([(p,(1,0,0)) for p in run],44,webbing)
    x, z = s*91, -340
    y = lean(z)+66
    slab_(x,64,z,58,56,12,fitting,6)
    for k in (-17,17):
        rod((x-28,y+12,z+k),(x+28,y+12,z+k),10,steel,28)
    box(x,y+10,z+12,34,10,24,casting,2)
    run = arc([(s*92,lean(-372)+66,-364),(s*96,lean(-430)+64,-430),(s*104,lean(-540)+72,-540),(s*112,-60,-626),(s*116,-26,-640)])
    ribbon([(p,(1,0,0)) for p in run],44,webbing)
# Placard on the right side of the pan.
with local(214,-96,SEAT+20,-tau/4):
    box(0,0,3,46,28,4,rubber,2)
    say(0,0,'EQUIP\nRELEASE\nRESET',5,3.4)

build('Warthog seat', str(Path(__file__).with_suffix('.glb')), 'Warthog', lit=True)

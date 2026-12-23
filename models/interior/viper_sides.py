"""F-16 side consoles: a light grey sheet that slopes down from the posts of the panel to a level
deck on each side, black panels of switches on it, the side stick on its pedestal and the
throttle on its quadrant.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_kit import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'7d8082'),(rail,'2b2d2f'),(rim,'4c5154'),(plate,'504f4c'),(ivory,'656c72'),(grip,'3a3b3c'),(rubber,'373736'),(red,'a81d1b'),(nickel,'c3c4c1'),(safety,'dba41c'),(ink,'dfe2dd')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'b9bcbb', .5, .35)
dial_ = paint('Instrument dial', '2b2f33', .0, .74)
clear = paint('Gauge glass', '9fb0b4', .0, .1)
shroud = paint('Shroud', '08090a', .02, .95, .02)
khaki = paint('Khaki', '9b8c55', .05, .6)
throat = paint('Switch boots', '5d2b27', .05, .7)
white = paint('White keys', 'd9dad3', .05, .5)
card_ = paint('Channel card', 'd8dbd6', .0, .8)
engraving = paint('Engraving', 'aeb3b1', .1, .6)
guard = paint('Side panels', '767d80', .1, .6)
orange = paint('Orange keys', 'd2671d', .05, .5)
green = paint('Oxygen green', '1f5b34', .05, .5)
dormant = paint('Dormant captions', '5d4c30', .0, .7)
lens = paint('Switch lenses', 'c9c08c', .0, .4)
caps = paint('Legend caps', '2b2a28', .0, .5)

AMBER, GREEN = 'f0a030', '49d95c'
lamps = {title: paint('Lamp '+title,AMBER,.05,.5) for title in ('FLCS','ENGINE','OVERHEAT','FUEL LOW','EQUIP')}

# --- The sheet: it leaves the posts at `TOP`, slopes for `LONG` and ends in the deck ------------
TOP, LONG, SLOPE = -566, 374, radians(22)
DECK = TOP-LONG*sin(SLOPE)
START = {-1: 587, 1: 611}
CORNER = {-1: -370, 1: 359}
YAW = {-1: radians(10), 1: radians(-6)}
INNER, OUTER, BACK = 286, 570, -480


@contextmanager
def slope(s):
    """Right and up along the sheet, from the corner where it meets the post."""
    with local(CORNER[s],START[s],TOP), local(0,0,0,SLOPE,'X'), local(0,0,0,YAW[s]):
        yield


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


@contextmanager
def facing(s, y=0):
    """Panels whose words are read by a pilot who turns to that side: x along the deck, y out."""
    with local(s*292,y,DECK,-s*tau/4):
        yield


def sheet(points, mat, thick=3, away=False):
    """Flat piece of metal of any outline, its upper side at the given points."""
    a, b, c = (Vector(p) for p in points[:3])
    n = sum(((Vector(p)-a).cross(Vector(q)-a) for p,q in zip(points[1:],points[2:])),Vector()).normalized()
    if (n.z < 0) != away:
        n, points = -n, points[::-1]
    loft([[Vector(p)-n*thick for p in points],[Vector(p) for p in points]],mat,False)


def tube(points, r, mat, n=12):
    """Bent rod with closed corners."""
    pts = [Vector(p) for p in points]
    rows = []
    u = None
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rows.append([p+(u*cos(k*tau/n)+v*sin(k*tau/n))*r for k in range(n)])
    loft(rows,mat)


def turned(x, y, path, mat, n=48):
    """Ring turned about an upright axis from (radius, height) pairs, without ends."""
    first = len(vertices)
    for r,z in path:
        vertices.extend(frame_() @ Vector((x+r*cos(i*tau/n),y+r*sin(i*tau/n),z)) for i in range(n))
    for k in range(len(path)-1):
        for i in range(n):
            j = (i+1)%n
            p = first+k*n
            face((p+i,p+j,p+n+j,p+n+i),mat,True)


def frame_():
    return tray_kit.frame


def bent(points, r, steps=5):
    """Path with round corners."""
    out = [Vector(points[0])]
    for a,p,b in zip(points,points[1:],points[2:]):
        a, p, b = Vector(a), Vector(p), Vector(b)
        u, v = a-p, b-p
        d = min(r,u.length*.48,v.length*.48)
        for j in range(steps+1):
            t = j/steps
            out.append(p+u.normalized()*d*(1-t)**2+v.normalized()*d*t*t)
    return out+[Vector(points[-1])]


# --- Fittings ---------------------------------------------------------------------------------------
def say(x, y, title, size=3.3, z=3.3, mat=ink):
    size *= 1.24
    lines = title.split('\n')
    for i,line_ in enumerate(lines):
        text(x,y-size*.5+((len(lines)-1)/2-i)*size*1.36,z,line_,size,mat)


def down_(x, y, title, size=4.2, step=6.4):
    """Letters one under the other."""
    for i,c in enumerate(title):
        text(x,y-size*.5+((len(title)-1)/2-i)*step,3.3,c,size)


def mark(x, y, u, v, w=.6, z=3.3):
    stroke(x,y,u,v,z,w,engraving)


def fastener(x, y, r=4.6, z=3):
    """Quarter-turn fastener, its slot worn bright."""
    disk(x,y,z+.5,r*1.12,1,shroud,20)
    disk(x,y,z+1.1,r,1,rim,20)
    with local(x,y,z+1.3,(x*.7+y*1.3)):
        stroke(-r*.8,0,r*.8,0,0,1.1,steel)


def small(x, y, r=2.5, z=3):
    """Cross-head screw."""
    disk(x,y,z+.3,r*1.2,1,shroud,14)
    disk(x,y,z+.9,r,1,rubber,14)
    with local(x,y,z+1.1,(x+y)*.46):
        stroke(-r*.7,0,r*.7,0,0,.6,steel)
        stroke(0,-r*.7,0,r*.7,0,.6,steel)


def slab(points, mat=plate, z=3, thick=5):
    """Panel of any outline with a broken edge."""
    middle = sum((Vector((*p,0)) for p in points),Vector())/len(points)
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    points = points if area > 0 else points[::-1]
    def grown(k, h):
        return [((p[0]-middle.x)*(1-k/max(20,abs(p[0]-middle.x)))+middle.x,(p[1]-middle.y)*(1-k/max(20,abs(p[1]-middle.y)))+middle.y,h) for p in points]
    loft([grown(0,z-thick),grown(0,z-.8),grown(.8,z)],mat,False)


def panel_(x, y, w, h, r=2, holds=None, inset=(8,7)):
    """Black panel held by fasteners, in its corners or at the given places."""
    a, b = w/2, h/2
    slab([(x-a+r,y-b),(x+a-r,y-b),(x+a,y-b+r),(x+a,y+b-r),(x+a-r,y+b),(x-a+r,y+b),(x-a,y+b-r),(x-a,y-b+r)])
    for u,v in holds or [(i*(a-inset[0]),j*(b-inset[1])) for i in (-1,1) for j in (-1,1)]:
        fastener(x+u,y+v)


def bat(x, y, lean=1, live=None, long=20, side=0, z=3, tip=None, flat=False):
    """Steel switch in a pale nut with a dark red boot."""
    disk(x,y,z+.6,7,1,rubber,20)
    turned(x,y,[(6.2,z),(6.4,z+3.4),(5.4,z+4),(4,z+3.6),(3.8,z+1.5)],nickel,20)
    disk(x,y,z+3,4.1,2,throat,16)
    def lever_():
        rod((0,0,0),(0,0,long*.34),2.1,rim,12,2.3)
        if flat:
            box(0,0,long+4,8.4,4.4,long*.72,nickel,1.2)
            return
        paint_ = nickel if tip is None else tip
        loft([oval(0,0,h,r,r,16) for h,r in ((long*.3,2.2),(long*.36,2.8),(long*.98,3.7),(long+1.4,3.5),(long+2.6,2.5),(long+3,1.2))],paint_)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.33,'X'), local(0,0,0,side*.33,'Y'):
            lever_()


def fluted(x, y, angle=0, r=9, live=None, h=13, n=9, z=3, ticks=0):
    """Grey knob with deep flutes and a white line; clockwise `angle` from the top."""
    for i in range(ticks):
        with local(x,y,z+.3,2.3-i*4.6/(ticks-1)):
            stroke(0,r+3,0,r+6,0,.6,engraving)
    disk(x,y,z+1,r+1.6,2,rubber,28)
    def body():
        star = [(r*(1-.17*(max(0,cos(n*a))**3)),a) for a in [i*tau/(n*6) for i in range(n*6)]]
        rows = [[(q*k*sin(a),q*k*cos(a),d) for q,a in star[::-1]] for d,k in ((0,1.06),(h*.2,1.02),(h*.86,.95),(h,.88))]
        loft(rows,ivory)
        disk(0,0,h+.3,r*.66,.6,rubber,24)
        stroke(0,r*.05,0,r*.86,h+.5,1.3,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-angle):
            body()


def selector(x, y, angle=0, r=10, live=None, h=13, z=3, marks=()):
    """Round skirt with a raised bar that points at its place; `marks` are (degrees, word)."""
    for degrees,word in marks:
        a = radians(degrees)
        u, v = sin(a), cos(a)
        mark(x+u*(r+1.6),y+v*(r+1.6),x+u*(r+4.4),y+v*(r+4.4))
        if word:
            say(x+u*(r+6+len(word)*1.15),y+v*(r+8),word,2.7)
    disk(x,y,z+1,r+1.4,2,rubber,28)
    def body():
        loft([oval(0,0,d,q,q,32) for d,q in ((0,r),(h*.4,r*.98),(h*.48,r*.9))],ivory)
        w = r*.36
        pts = [(-w,-r*.92),(w,-r*.92),(w*1.05,r*.55),(0,r*1.12),(-w*1.05,r*.55)]
        loft([[(u*k,v*k,d) for u,v in pts] for d,k in ((h*.4,1),(h*.94,.96),(h,.86))],ivory,False)
        stroke(0,-r*.1,0,r*.88,h+.2,1.2,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-radians(angle)):
            body()


def button(x, y, r=6, mat=white, z=3, h=4):
    turned(x,y,[(r+1.6,z),(r+1.6,z+2.4),(r+.6,z+2.8),(r,z+1)],rim,24)
    loft([oval(x,y,d,q,q,24) for d,q in ((z,r*.94),(z+h-1,r*.94),(z+h,r*.8))],mat)


def hoop(x, y, w, h=15, along=False, z=3):
    """Wire guard beside a switch."""
    pts = bent([(-w/2,0,0),(-w/2,0,h),(w/2,0,h),(w/2,0,0)],7,6)
    with local(x,y,z,tau/4 if along else 0):
        tube(pts,1.5,nickel,10)


def flap(x, y, w=15, h=27, z=3, open_=False):
    """Red guard folded over a switch."""
    for i in (-1,1):
        box(x+i*(w/2-.8),y,z+9,1.6,h,9,red,.4)
    with local(x,y-h/2,z+9,.1,'X'):
        box(0,h/2,1.4,w,h,1.6,red,1)
        box(0,h-3,3,w*.7,5,3,red,1)
    rod((x-w/2-1,y-h/2+1,z+4),(x+w/2+1,y-h/2+1,z+4),2,rim,10)


def key(x, y, title='', w=18, h=16, size=3, mat=None, z=3, face_=None):
    box(x,y,z+2,w+2,h+2,3,shroud,1)
    box(x,y,z+3.4,w,h,3,engraving,1)
    box(x,y,z+3.8,w-1.3,h-1.3,3,plate if face_ is None else face_,.8)
    if title:
        say(x,y,title,size,z+4.1,ink if mat is None else mat)


def hazard(x, y, w, h, z=3, step=9):
    """Yellow plate with black diagonal bars."""
    box(x,y,z+.5,w,h,1,safety)
    t = -(w+h)/2
    while t < (w+h)/2:
        pts = [(t-step*.26,-h/2),(t+step*.26,-h/2),(t+step*.26+h,h/2),(t-step*.26+h,h/2)]
        t += step
        poly = clip([(p[0]-h/2,p[1]) for p in pts],w/2)
        if len(poly) > 2:
            first = len(vertices)
            vertices.extend(frame_() @ Vector((x+u,y+v,z+.75)) for u,v in poly)
            face(range(first,first+len(poly)),rubber)


def clip(poly, a):
    """Cut a polygon at x = -a and x = a."""
    for s in (-1,1):
        out = []
        for p,q in zip(poly,poly[1:]+poly[:1]):
            d, e = a-s*p[0], a-s*q[0]
            if d >= 0:
                out.append(p)
            if (d < 0) != (e < 0):
                k = d/(d-e)
                out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
        poly = out
    return poly


def instrument(x, y, r, square=0, z=0, screws=True):
    """Bezel, black face and glass of a round dial. Gives the height of its face."""
    if square:
        box(x,y,z+7,square,square,8,rubber,5)
        box(x,y,z+8,square-2,square-2,2,rubber,5)
        z += 8
        if screws:
            for i in (-1,1):
                for j in (-1,1):
                    small(x+i*(square/2-6),y+j*(square/2-6),2.6,z)
    elif screws:
        for i in (-1,1):
            for j in (-1,1):
                small(x+i*(r*.8+4),y+j*(r*.8+4),2.4,z)
    turned(x,y,[(r+4.4,z-2),(r+4,z+4.4),(r+2.8,z+5.6),(r+1.4,z+5.2),(r+.8,z+3.6),(r+.6,z)],rubber,56)
    disk(x,y,z+.5,r+1,2,dial_,56)
    disk(x,y,z+4.6,r+1,.2,clear,56)
    return z+.8


def ticks(x, y, z, r, places, long=4, w=.8):
    for degrees in places:
        a = radians(degrees)
        stroke(x+sin(a)*(r-long),y+cos(a)*(r-long),x+sin(a)*r,y+cos(a)*r,z,w,ink)


def ring_of(x, y, z, r, pairs, size):
    for degrees,word in pairs:
        a = radians(degrees)
        say(x+sin(a)*r,y+cos(a)*r,str(word),size,z)


def hand(name, x, y, z, r, w=3, tail=.2, tip=.95, mat=ink):
    """Needle that Godot turns."""
    with part('Needle '+name,x,y,z):
        pts = [(-w*.3,-r*tail),(w*.3,-r*tail),(w*.5,r*.3),(w*.4,r*.66),(0,r*tip),(-w*.4,r*.66),(-w*.5,r*.3)]
        loft([[(u,v,d) for u,v in pts] for d in (0,.5)],mat,False)


def between(table):
    def turn(v):
        for (a,p),(b,q) in zip(table,table[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return table[-1][1]
    return turn


# --- Structure ---------------------------------------------------------------------------------------
dice = random.Random(16)
for s in (-1,1):
    front, corner = START[s], CORNER[s]
    crease = front-LONG*cos(SLOPE)
    def on(x, along, lift=0):
        """Point of the sloping sheet."""
        return Vector((x,front-along*cos(SLOPE)+lift*sin(SLOPE)*-1,TOP-along*sin(SLOPE)+lift*cos(SLOPE)))
    sheet([on(corner,0),on(s*INNER,LONG),on(s*OUTER,LONG),on(s*OUTER,-64),on(s*484,-64),on(s*484,0)],shell,4)
    # The ledge between the sheet and the foot of the post.
    fall = 0 if s < 0 else 46 # The right post reaches further down.
    sheet([(corner,front,TOP),(s*486,front,TOP),(s*486,front+44,TOP-fall),(corner,front+44,TOP-fall)],shell,4)
    sheet([on(s*484,0),on(s*484,-64),(s*484,front+59,TOP-50),(s*484,front,TOP-20)],shell,3,s > 0)
    sheet([(s*INNER,crease,DECK),(s*OUTER,crease,DECK),(s*OUTER,BACK,DECK),(s*INNER,BACK,DECK)],shell,4)
    # Rolled inner edge, and the side that falls to the floor.
    rolled = [on(corner,-2,-3),on(s*INNER,LONG,-3),Vector((s*INNER,BACK,DECK-3))]
    tube(bent(rolled,20),4,shell,10)
    cheek = [Vector((corner,front+44,TOP-fall-3)),on(corner,0,-3),on(s*INNER,LONG,-3),Vector((s*INNER,BACK,DECK-3))]
    floor = [Vector((corner-s*4,front+90,-930)),Vector((corner-s*4,front,-930)),Vector((s*INNER,crease,-930)),Vector((s*INNER,BACK,-930))]
    first = len(vertices)
    vertices.extend(cheek+floor)
    for i in range(3):
        ids = (first+i,first+i+1,first+5+i,first+4+i)
        face(ids if s < 0 else ids[::-1],guard)
    # Seam and rivets of the side.
    for i in range(1,9):
        k = i/9
        for drop in (26,150):
            p = cheek[1].lerp(cheek[2],k)+Vector((0,0,-drop))
            rod(p-Vector((-s*.5,0,0)),p-Vector((s*1.6,0,0)),3,rim,12,2.4)
    # Guard for the knee: a bright plate that leaves the edge and leans inboard.
    a, b, c = on(corner+(s*INNER-corner)*.36,LONG*.36,10), on(s*INNER,LONG*.99,6), on(s*(INNER-66),LONG*.99,-46)
    d = a.lerp(b,.42)+Vector((-s*34,0,-14))
    sheet([a,d,c,b],guard,3)
    tube([a,d,c],1.6,steel,8)
    # Dents and rubbed spots along the front of the sheet are left to its paint; the screws are here.
    for along in (-40,60,170,280,356):
        q = on(s*(OUTER-34),along)
        with local(q.x,q.y,q.z), local(0,0,0,SLOPE,'X'):
            small(0,0,3,0)
    for y in range(int(crease)-60,BACK,-90):
        with deck():
            small(s*566,y,3,0)
    with deck():
        # The joint between the two halves of the deck.
        box(s*(INNER+OUTER)/2,-121 if s < 0 else -18,.3,OUTER-INNER,1.6,.6,shroud)

# --- Left slope: gear and jettison ----------------------------------------------------------------------
with slope(-1):
    slab([(2,3),(-168,3),(-187,-64),(-216,-108),(-220,-174),(-168,-179),(-158,-203),(2,-203)])
    for x,y in ((-155,-5),(-6,-5),(-96,-4),(-150,-60),(-204,-122),(-148,-190),(-8,-194),(-40,-194),(-118,-138)):
        (fastener if (x,y) in ((-6,-5),(-8,-194),(-155,-5)) else small)(x,y)
    # Emergency stores jettison.
    say(-129,-9,'EMER STORES\nJETTISON',3.6)
    hazard(-129,-40,45,45)
    turned(-129,-40,[(18,3.4),(18,7),(16.6,9),(15.6,8.4),(15.2,4)],rim,40)
    disk(-129,-40,4.4,15.4,1,ivory,40)
    loft([oval(-129,-40,d,r,r,8) for d,r in ((4,6.4),(9,6.2),(10,5))],white,False)
    disk(-129,-40,10.8,15.4,.2,clear,40)
    # Outline of the aircraft with the three lights of its legs.
    half = [(0,3),(3.2,-10),(4.2,-26),(13,-34),(30,-44),(30,-50),(8,-49),(7,-58),(19,-66),(19,-71),(5,-70),(3,-74)]
    for i in (-1,1):
        for (x,y),(u,v) in zip(half,half[1:]):
            mark(-64+i*x,y-1,-64+i*u,v-1,.75)
    down_(-64,-47,'WHEELS',3,4.6)
    for x,y in ((-64,-13),(-86,-36),(-42,-36)):
        turned(x,y,[(7.6,3),(7.6,6.4),(6.6,7),(5.8,6)],rubber,28)
        loft([oval(x,y,z,r,r,24) for z,r in ((4,5.9),(6,5.6),(7.2,3.6),(7.5,1.2))],lamp)
    # Hook.
    hazard(-19,-18,27,21)
    say(-14,-22,'HOOK',3,3.9,rubber)
    bat(-23,-28,1,long=16)
    with local(-23,-22,11,-.45,'X'):
        loft([oval(0,0,z,a,b,24,.6) for z,a,b in ((-3,5.4,4.4),(4,6.4,5.6),(14,6.4,5.6),(17,5,4))],khaki)
    say(-6,-29,'UP',2.8)
    say(-9,-42,'DN',2.8)
    # Row of switches.
    say(-179,-76,'GND JETT\nENABLE',3)
    bat(-179,-92,-1)
    say(-179,-108,'OFF',2.8)
    say(-144,-73,'BRAKES\nCHAN 1',3)
    bat(-144,-89,1)
    say(-144,-104,'CHAN 2',2.8)
    say(-108,-82,'PARKING\nBRAKE',3)
    bat(-108,-99,1,'BRAKE')
    say(-84,-100,'ANTI-SKID',2.8)
    say(-108,-113,'OFF',2.8)
    say(-186,-130,'STORES CONFIG\nCAT I',3)
    bat(-186,-146,-1)
    say(-186,-163,'CAT III',2.8)
    say(-131,-142,'HORN\nSILENCER',3)
    button(-131,-158,6.4)
    say(-92,-144,'LIGHTS\nLANDING',3)
    loft([oval(-92,-160,z,a,b,32,.5) for z,a,b in ((3,16,8.4),(6,16,8.4),(7.4,14.6,7))],nickel)
    for x in (-102,-92,-82):
        loft([oval(x,-160,z,r,r,20) for z,r in ((7,4.4),(9,4.2),(10,3))],lens if x != -92 else khaki)
    say(-92,-175,'TAXI',2.8)
    # Lock release.
    say(-44,-126,'DN LOCK\nREL',3)
    hazard(-46,-154,34,42)
    turned(-44,-155,[(14,3.4),(14,6),(12.6,7)],rubber,32)
    loft([oval(-44,-155,z,r,r,32) for z,r in ((4,11.4),(13,11),(14.6,10),(15,7.6))],safety)
    say(-69,-158,'OFF',2.8)
    # Gear handle: a slot, a grey arm and a ribbed black wheel. Godot lowers it.
    box(-9,-134,3.6,24,96,1.2,rim,2)
    box(-9,-134,4,17,90,1.2,shroud,1)
    say(-24,-84,'UP',2.8)
    say(-20,-190,'DN',2.8)
    with part('Handle GEAR',-9,-134,-54):
        rod((0,0,0),(0,0,78),6,rim,16)
        with local(0,0,84,-tau/4,'Y'):
            loft([oval(0,0,z,a,b,28,.7) for z,a,b in ((-8,11,10),(8,11,10),(26,8,8),(34,8,8))],guard)
        with local(-44,0,86,-tau/4,'Y'):
            loft([oval(0,0,z,r,r,40) for z,r in ((-11,18),(-9.6,22),(-6,24.6),(-2,25.6),(2,25.6),(6,24.6),(9.6,22),(11,18))],rubber)
            for z in (-7.5,-4.5,-1.5,1.5,4.5,7.5):
                turned(0,0,[(24.4,z-.8),(26.4,z-.5),(26.4,z+.5),(24.4,z+.8)],rubber,40)
            for z in (-11.4,11.6):
                disk(0,0,z,10,1.4,rim,24)

    # Countermeasures.
    panel_(-71,-256,154,103,2,[(-70,-44),(69,-44),(-70,44),(69,44)])
    say(-122,-212,'STATUS',3.2)
    for x,w,word in ((-83,46,'GO'),(-22,50,'DISPENSE RDY')):
        box(x,-212,3.6,w+2,11,2,engraving,1)
        box(x,-212,3.9,w,9.4,2,shroud,1)
        say(x+(8 if word == 'GO' else 0),-212,word,3 if word == 'GO' else 2.5,4.1,led if word == 'GO' else dormant)
    box(-54,-228,3.6,112,14,2,engraving,1)
    box(-54,-228,3.9,110.6,12.6,2,shroud,1)
    screen('CMDS',-54,-228,4.2,106,11.4)
    for y,word in ((-233,'RWR'),(-259,'JMR'),(-285,'MWS')):
        say(-136,y+13,word,3)
        bat(-134,y,1 if word != 'JMR' else -1,long=15)
        say(-122,y+7,'ON',2.3)
        say(-122,y-7,'OFF',2.3)
    for x,word in ((-104,'01'),(-78,'02'),(-52,'CH'),(-26,'FL')):
        say(x-3,-238,word,3)
        bat(x,-250,1,long=15)
        say(x+11,-244,'ON',2.3)
        say(x+9,-261,'OFF',2.3)
    down_(-1,-250,'CMDS',3.8,5.6)
    mark(-120,-266,-8,-266)
    mark(-91,-266,-91,-303)
    mark(-45,-266,-45,-303)
    say(-105,-272,'JETT',3)
    bat(-106,-288,-1,long=17)
    say(-68,-271,'PRGM',3)
    fluted(-68,-290,-.8,8.5)
    for a,word in ((-100,'BIT'),(-45,'1'),(-10,'2'),(28,'3'),(62,'4')):
        say(-68+sin(radians(a))*15,-290+cos(radians(a))*13,word,2.4)
    say(-22,-271,'MODE',3)
    fluted(-22,-291,.3,8.5)
    for a,word in ((-104,'OFF'),(-62,'STBY'),(-22,'MAN'),(20,'SEMI'),(56,'AUTO'),(96,'BYP')):
        say(-22+sin(radians(a))*17,-291+cos(radians(a))*13,word,2.2)
    # Helmet sight.
    panel_(-71,-330,154,38,2,[(-70,10),(69,-10)])
    down_(-128,-331,'HMCS',3.4,7)
    say(-62,-316,'SYMBOLOGY INT',3)
    fluted(-62,-331,-1.1,8)
    say(-79,-340,'OFF',2.6)
    say(-42,-338,'INC',2.6)
    # Threat warning, auxiliary keys.
    with local(-194,-272,0,radians(9)):
        panel_(0,0,54,96,2,[(-14,42),(14,42),(-20,-42),(20,-42)])
        say(0,33,'THREAT\nWARNING\nAUX',2.9)
        for i,word in enumerate(('SEARCH','ACT/PWR','ALTITUDE','SYSTEM\nPOWER')):
            key(-11.5+i%2*23,8-i//2*22,word,20,19,2.5)
        fluted(-12,-31,.6,6.6,h=10,n=8)
        fluted(12,-31,-.4,6,h=10,n=8)
        say(-12,-43,'AMPL',2.5)
        say(10,-43,'DIM',2.5)
    # Speed brake flag, and the handle that lowers the gear by hand.
    box(-184,-205,4,20,38,6,rubber,2)
    say(-184,-192,'SPEED\nBRAKE',2.7,4.3)
    box(-184,-211,4.4,13,18,1,shroud,1)
    say(-184,-211,'CLOSED',2.4,4.7)
    with local(-236,-288,0,radians(6)):
        slab([(-20,-24),(-12,-33),(12,-33),(20,-24),(20,24),(12,33),(-12,33),(-20,24)])
        rod((0,0,2),(0,0,20),4.4,rim,16)
        with local(0,0,23,radians(16)):
            loft([oval(0,0,z,a,b,28,.7) for z,a,b in ((-5,5,20),(-2,7,25),(4,7,25),(6,5,21))],nickel)

# --- Left deck -------------------------------------------------------------------------------------------
with deck():
    # Radio.
    panel_(-362,168,140,126,2,[(-62,-56),(-46,-56),(48,56),(62,56),(62,-56),(-62,56)])
    box(-388,206,4,52,42,2,rubber,2)
    box(-388,206,5,47,37,1,card_,1)
    for i in range(1,6):
        stroke(-411,224.5-i*6.2,-365,224.5-i*6.2,5.2,.35,rubber)
    for x in (-399,-388,-377):
        stroke(x,188,x,224,5.2,.35,rubber)
    for x,y,word in ((-341,206,'04'),(-347,176,'00')):
        box(x,y,3.6,19,17,2,shroud,1)
        say(x,y,word,8,4,led)
    say(-326,224,'CHAN',2.8)
    selector(-312,206,40,9.4)
    button(-318,180,5)
    say(-318,171,'STATUS',2.5)
    selector(-322,126,-90,11,marks=((-50,'OFF'),(-15,'MAIN'),(20,'BOTH'),(55,'ADF')))
    selector(-339,150,30,7.6,h=11)
    selector(-310,152,-70,7.6,h=11)
    fluted(-378,140,.5,6.4,h=10)
    say(-378,151,'VOL',2.7)
    bat(-406,136,1,long=15)
    say(-406,150,'SQUELCH',2.7)
    say(-406,121,'OFF',2.6)
    say(-360,112,'UHF',5)
    mark(-352,166,-312,140,.6)
    # Manual pitch.
    panel_(-482,174,48,64,2,inset=(7,7))
    say(-482,200,'MANUAL PITCH',2.9)
    for x in (-497,-467):
        hoop(x,174,24,14,True)
    bat(-482,174,-1,long=17)
    say(-482,189,'OVRD',2.7)
    say(-482,158,'NORM',2.7)
    # Engine and jet fuel starter.
    panel_(-468,51,72,176,2,[(-30,82),(30,82),(-30,-82),(30,-82),(-30,0)])
    say(-468,130,'ENG AND JET START CONT',2.9)
    say(-450,112,'SEC\nPRI',2.6)
    flap(-468,110)
    bat(-468,74,1)
    say(-468,90,'AB RESET',2.8)
    say(-468,58,'ENG DATA',2.8)
    say(-468,40,'JFS START 1',2.8)
    bat(-468,24,1,'START',22)
    say(-468,8,'START 2',2.8)
    say(-446,24,'OFF',2.8)
    for x in (-481,-455):
        hoop(x,-20,24,16,True)
    bat(-468,-20,1)
    say(-468,-4,'MAX POWER',2.8)
    say(-468,-36,'OFF',2.8)
    # Electric power.
    panel_(-468,-80,72,82,2,inset=(8,7))
    down_(-497,-80,'ELEC',4.4,8)
    say(-484,-47,'MAIN PWR',2.8)
    bat(-484,-62,1,'BATT',22)
    say(-468,-68,'BATT',2.6)
    say(-484,-78,'OFF',2.6)
    button(-474,-98,5.6)
    say(-474,-110,'CAUTION\nRESET',2.6)
    for i,word in enumerate(('FLCS\nPMG','MAIN\nGEN','STBY\nGEN')):
        key(-446,-58-i*17,word,16,14,2.4,dormant)
    # Emergency power.
    panel_(-524,-68,38,104,2,[(-12,44),(12,44),(-12,-44),(12,-44)])
    say(-524,-32,'EPU',5)
    say(-532,-60,'ON',2.6)
    flap(-524,-76)
    say(-512,-76,'NORM',2.6)
    say(-524,-94,'OFF',2.6)
    # Recorder.
    panel_(-365,-95,132,49,2,inset=(7,6))
    down_(-423,-95,'AVTR',4.2,8)
    fluted(-394,-94,.7,11,h=14,n=10)
    say(-394,-77,'VIDEO SELECT',2.7)
    say(-374,-82,'HUD',2.6)
    say(-372,-106,'HMD',2.6)
    bat(-330,-94,-1)
    say(-330,-79,'AUTO',2.7)
    say(-330,-109,'RECORD',2.7)
    # Jammer.
    panel_(-365,-37,132,64,2,inset=(7,6))
    say(-416,-12,'ECM',4.2)
    bat(-414,-28,1,long=18)
    bat(-396,-44,-1,long=18)
    button(-418,-56,3.6,red)
    button(-398,-62,3.6)
    say(-407,-56,'DIM',2.5)
    say(-388,-62,'BIT',2.5)
    for i in range(4):
        for j in range(2):
            key(-376+i*20.6,-46+j*21,(('5','6','FRM','SPL'),('1','2','3','4'))[j][i],19,19,3.2)
    # Intercom and tones.
    panel_(-365,11,132,30,2,inset=(7,7))
    down_(-425,11,'AUDIO',2.8,4.4)
    for x,word,a in ((-408,'INTERCOM',-.7),(-378,'TACAN',.6),(-348,'ILS',-.9)):
        fluted(x,9,a,6.6 if word != 'INTERCOM' else 8,h=11,n=8)
        say(x,22,word,2.6)
    bat(-318,9,1,long=15)
    say(-318,22,'HOT MIC',2.6)
    say(-318,-2,'CIPHER',2.5)
    panel_(-365,65,132,76,2,inset=(7,6))
    say(-365,98,'AUDIO 1',4)
    for i,(low_,top_) in enumerate((('COMM 1 MODE','COMM 1'),('COMM 2 MODE','COMM 2'),('TF','SEC VOICE'),('THREAT','MSL'))):
        x = -410+i*31.6
        r = 10.6 if i < 2 else 8
        fluted(x,47,.4+i*1.3,r,h=13)
        fluted(x,80,-.6+i*.9,r,h=13)
        say(x,62.5,top_,2.6)
        say(x,33,low_,2.4)
    # Blank plates where nothing is fitted.
    panel_(-519,12,28,40,2,[(0,12),(0,-12)])

with facing(-1):
    # Fuel, identification, lights: read by a pilot who turns to the left.
    panel_(-183,228,124,46,2,[(-57,0),(56,8)])
    down_(-234,228,'FUEL',3.4,8)
    flap(-224,230,14,24)
    say(-224,213,'OFF',2.6)
    say(-203,241,'TANK\nINERTING',2.6)
    bat(-203,225,-1,long=15)
    say(-203,212,'OFF',2.6)
    say(-171,245,'ENG FEED',2.8)
    selector(-171,225,130,10,marks=((-90,'OFF'),(-45,'NORM'),(0,'AFT'),(45,'FWD')))
    say(-140,245,'AIR REFUEL',2.7)
    bat(-140,228,1,long=13)
    say(-140,212,'CLOSE',2.6)
    panel_(-183,162,124,82,2,[(-57,28),(-57,-32),(56,28),(56,-34)])
    down_(-234,162,'IFF',4.4,11)
    say(-218,199,'MASTER',2.7)
    selector(-218,180,-90,11,marks=((-60,'OFF'),(-10,'STBY'),(35,'LOW'),(90,'NORM'),(130,'EMER')))
    say(-181,197,'M-4 CODE',2.7)
    bat(-181,181,1,long=15)
    say(-181,167,'HOLD',2.6)
    say(-147,199,'C AND I',2.7)
    fluted(-147,181,.3,9,n=8)
    say(-226,155,'ENABLE',2.6)
    bat(-226,139,1,long=14)
    box(-190,142,5,42,27,4,rubber,1.5)
    for i,c in enumerate('0040'):
        box(-205+i*10,146,5.6,8,10,2,shroud,.6)
        say(-205+i*10,146,c,4.4,5.9)
        box(-205+i*10,133,6.4,7,5,3,rim,.6)
    say(-190,159,'MODE 1   MODE 3',2.6)
    say(-155,161,'MODE 4',2.6)
    say(-161,153,'REPLY',2.4)
    say(-141,153,'MONITOR',2.4)
    bat(-161,140,-1,long=14)
    bat(-141,140,1,long=14)
    panel_(-183,78,124,82,2,[(-57,30),(-57,-28),(56,28),(56,-28)])
    down_(-239,78,'EXT',3.2,7)
    down_(-233,78,'LIGHTING',3.2,7)
    say(-216,113,'ANTI-COLL',2.6)
    fluted(-216,97,-1,8.6)
    say(-176,115,'POSITION',2.7)
    for x,word in ((-196,'FLASH'),(-172,'WING/TAIL'),(-142,'FUSELAGE')):
        say(x,108,word,2.5)
        bat(x,94,-1 if x == -196 else 0,long=13)
    say(-196,80,'STEADY',2.4)
    say(-157,94,'OFF',2.5)
    say(-218,72,'FORM',2.6)
    fluted(-218,56,-.8,9)
    say(-186,74,'MASTER',2.6)
    fluted(-186,56,1.6,10)
    say(-151,74,'AERIAL REFUELING',2.6)
    fluted(-151,56,-.6,9.6,n=3)
    panel_(-250,17,258,34,2,[(-60,0),(60,0),(118,0)])
    panel_(-306,208,118,104,2,[(-50,42),(50,46),(-50,-42),(50,-42)])
    down_(-357,208,'FLT CONTROL',3.4,7)
    for x,y,word,low_ in ((-327,240,'DIGITAL\nBACKUP','OFF'),(-285,240,'ALT FLAPS\nEXTEND','NORM'),(-306,205,'MANUAL TF\nFLYUP','ENABLE'),(-338,173,'LE FLAPS\nLOCK','AUTO'),(-302,173,'FLCS\nRESET','OFF'),(-268,173,'BIT','OFF')):
        say(x,y+15,word,2.6)
        bat(x,y,-1 if x in (-306,-302) else 1,long=18 if x != -302 else 13)
        say(x,y-13,low_,2.6)
    for x in (-320,-285):
        hoop(x,173,22,14,True)
    key(-268,206,'',16,16)
    panel_(-306,96,118,116,2,[(-50,50),(50,42),(-50,-32),(48,-38)])
    down_(-359,96,'MANUAL TRIM',3.4,7)
    say(-336,142,'ROLL TRIM',2.7)
    for x,y,along in ((-342,122,False),(-282,54,True)):
        with local(x,y,2,tau/4 if along else 0), local(0,0,0,tau/4,'Y'):
            loft([oval(0,0,z,r,r,40) for z,r in ((-4,12.5),(-3,13.5),(3,13.5),(4,12.5))],ivory)
    for x,y,a in ((-316,122,tau/4),(-282,96,0)):
        with local(x,y,3.4,a):
            first = len(vertices)
            arc_ = [(12*cos(k*tau/24),12*sin(k*tau/24)) for k in range(13)]
            vertices.extend(frame_() @ Vector((u,v,0)) for u,v in arc_)
            face(range(first,first+13),khaki)
            stroke(0,1,0,11,.2,.8,rubber)
    say(-282,113,'PITCH TRIM',2.7)
    say(-300,66,'NOSE\nUP',2.4)
    say(-264,66,'NOSE\nDN',2.4)
    say(-276,152,'TRIM/AP DISC',2.6)
    bat(-276,134,1,long=22)
    say(-276,120,'DISC',2.6)
    say(-338,94,'YAW TRIM',2.7)
    fluted(-338,74,1.5,9)
    for x in (-354,-322):
        hoop(x,74,24,14,True)
    panel_(-404,208,72,112,2,[(-20,-48),(20,-48),(-20,48),(20,48)])
    down_(-435,214,'TEST',3.6,8)
    for x,y,word in ((-418,240,'FIRE AND\nOHEAT DET'),(-380,240,'MAL AND\nIND LTS')):
        button(x,y,5.6)
        say(x,y+13,word,2.4)
    for x,y,word in ((-400,240,'OBOGS\nBIT'),(-424,206,'PROBE\nHEAT'),(-402,206,'EPU/GEN')):
        bat(x,y,-1,long=13)
        say(x,y+13,word,2.4)
    key(-380,206,'FLCS\nPWR',14,15,2.4,dormant)
    bat(-384,178,1,long=20)
    panel_(-414,94,72,108,2,[(-26,44),(26,44),(-26,-44),(26,-44)])
    down_(-442,86,'ANTI G',3.6,8)
    say(-412,88,'TEST',3)
    button(-412,70,9,ivory)

# --- Right slope: compass, fuel, faults, captions, clock ---------------------------------------------------
with slope(1):
    # Magnetic compass: a black box with a drum behind its window.
    slab([(2,-12),(60,-12),(62,-16),(62,-78),(60,-82),(2,-82),(0,-78),(0,-16)],rubber,8,10)
    for x,y in ((6,-18),(56,-18),(6,-76),(56,-76)):
        small(x,y,2.6,8)
    disk(31,-46,8.6,24,1,shroud,40)
    with local(31,-46,8), local(0,0,0,-tau/4,'X'), part('Needle COMPASS'):
        # The card, its numbers a third of a turn ahead of what the nose points at.
        turned(0,0,[(17,-8.4),(17,8.4)],dial_,72)
        for i in range(72):
            with local(0,0,0,-i*tau/72), local(0,-17.15,0), local(0,0,0,tau/4,'X'):
                stroke(0,-7.6,0,-7.6+(4 if i%2 else 6),0,.5,ink)
                if i%6 == 0:
                    text(0,.4,.05,('N','3','6','E','12','15','S','21','24','W','30','33')[i//6],6.4)
    # Its hood: an arch with a window.
    arch = [(-25,-22),(25,-22),(25,4)]+[(25*cos(k*tau/24),4+22*sin(k*tau/24)) for k in range(1,12)]+[(-25,4)]
    hole = [(-18.4,-9.4),(18.4,-9.4),(18.4,3)]+[(18.4*cos(k*tau/24),3+6.4*sin(k*tau/24)) for k in range(1,12)]+[(-18.4,3)]
    first = len(vertices)
    rows = [(arch,1,8),(arch,1,24),(arch,.95,27),(hole,1.06,27),(hole,1,25.6),(hole,1,8)]
    for line_,k,z in rows:
        vertices.extend(frame_() @ Vector((31+u*k,-46+v*k,z)) for u,v in line_)
    n = len(arch)
    for j in range(len(rows)-1):
        for i in range(n):
            p, q = first+j*n+i, first+j*n+(i+1)%n
            face((p,q,q+n,p+n),rubber,False)
    box(31,-49,25.6,37,17,.2,clear)
    stroke(31,-55,31,-40,25.8,.6,ink)
    # Fuel quantity with its counter.
    x, y, r = 122, -26, 37
    z = instrument(x,y,r)
    fuel = between([(0,233),(5,264),(10,289),(15,314),(20,341),(25,373),(30,407),(35,443),(40,475)])
    ticks(x,y,z,r-.6,[fuel(i) for i in range(41)],4.4,.7)
    ticks(x,y,z+.02,r-.6,[fuel(i) for i in range(0,41,5)],6.4,1.2)
    ring_of(x,y,z,r-11.6,[(fuel(i),i) for i in range(0,41,5)],4.6)
    say(x,y+12,'FUEL',5,z)
    say(x,y-9.4,'SEL LBS X100',2.6,z)
    say(x,y-23.6,'TOTAL',3,z)
    say(x,y-28,'LBS',2.4,z)
    box(x,y-16.4,z+.5,25,8.6,1,rim,.8)
    screen('TOTAL',x,y-16.4,z+.8,23,7.2,shroud)
    hand('FUEL',x,y,z+1.6,r*.9,5)
    hand('AFT FUEL',x,y,z+2.4,r*.82,4)
    disk(x,y,z+3.4,4,2,rubber,24)
    # Pilot fault list.
    box(60,-115,7,126,46,9,rubber,3)
    box(60,-115,7.6,118,38,1,rim,2)
    screen('FAULTS',60,-115,8,114,34,shroud)
    for u in (-1,1):
        for v in (-1,1):
            small(60+u*58,-115+v*19,2.2,7)
    # Hydraulic pressure.
    slab([(138,-66),(198,-66),(208,-74),(208,-124),(184,-124),(184,-100),(174,-88),(138,-88)],plate,2.4,4)
    say(158,-73,'HYD PRESS',3.6,2.7)
    say(156,-82,'A',4,2.7)
    say(196,-117,'B',4,2.7)
    small(178,-78,2.6,2.4)
    small(196,-98,2.6,2.4)
    for title,x,y in (('A',157,-109),('B',182,-143)):
        z = instrument(x,y,15,0,0,False)
        press = lambda v: 210+v*75
        ticks(x,y,z,14.4,[press(k/5) for k in range(21)],2.4,.5)
        ring_of(x,y,z,9.2,[(press(k),k) for k in range(5)],3.4)
        hand(title,x,y,z+1.4,14,2.4)
        disk(x,y,z+2.4,2.2,1.6,rubber,16)
    # Caution matrix.
    slab([(-10,-147),(100,-147),(108,-155),(108,-236),(100,-244),(-10,-244),(-14,-240),(-14,-151)],rubber,5,7)
    for u,v in ((-7,-152),(101,-153),(-7,-239),(101,-238)):
        fastener(u,v,4,5)
    grid = ['FLCS\nFAULT','ENGINE\nFAULT','AVIONICS\nFAULT','SEAT\nNOT ARMED','ELEC\nSYS','SEC','EQUIP\nHOT','NWS\nFAIL','PROBE\nHEAT','FUEL/OIL\nHOT',
        'RADAR\nALT','ANTI\nSKID','C ADC','INLET\nICING','IFF','HOOK','STORES\nCONFIG','OVERHEAT','NUCLEAR','OBOGS','ATF\nNOT\nENGAGED','EEC','',
        'CABIN\nPRESS','FWD FUEL\nLOW','BUC','','','AFT FUEL\nLOW','','','']
    for i,word in enumerate(grid):
        u, v = 11+i%4*25, -157.6-i//4*10.4
        box(u,v,5.8,24.4,9.8,2,shroud,.6)
        box(u,v,7.4,23,8.4,2,caps,1)
        owner = {'FLCS\nFAULT':'FLCS','ENGINE\nFAULT':'ENGINE','OVERHEAT':'OVERHEAT','FWD FUEL\nLOW':'FUEL LOW','AFT FUEL\nLOW':'FUEL LOW','EQUIP\nHOT':'EQUIP'}.get(word)
        if word:
            say(u,v,word,{1:2.8,2:2.5,3:1.9}[len(word.split('\n'))],7.7,lamps[owner] if owner else dormant)
    # Emergency power fuel.
    x, y, r = 211, -240, 28
    z = instrument(x,y,r)
    epu = lambda v: 236+v*2.48
    ticks(x,y,z,r-.6,[epu(i*5) for i in range(21)],3.6,.7)
    ticks(x,y,z+.02,r-.6,[epu(i*10) for i in range(11)],5.4,1.1)
    ring_of(x,y,z,r-10.4,[(epu(i*20),i*20) for i in range(6)],4)
    say(x,y-13,'EPU FUEL',3.6,z)
    say(x,y-19,'PCT REMAIN',2.2,z)
    with local(x,y,z+1.4,-radians(epu(100))):
        loft([[(u,v,d) for u,v in ((-1,-5),(1,-5),(2.2,14),(0,25),(-2.2,14))] for d in (0,.6)],ink,False)
    disk(x,y,z+3,5,2.4,rubber,24)
    # Clock.
    x, y, r = 212, -308, 26
    z = instrument(x,y,r,70)
    ticks(x,y,z,r-.8,[i*6 for i in range(60)],2.4,.5)
    ticks(x,y,z+.02,r-.8,[i*30 for i in range(12)],4.6,1.2)
    ring_of(x,y,z,r-9,[(i*30,i) for i in range(1,13)],4)
    for name,long,w,h,mat in (('HOUR',.56,2.6,1,ink),('MINUTE',.84,1.9,1.7,ink),('SECOND',.88,.9,2.4,safety)):
        hand(name,x,y,z+h,r*long,w,.16,1,mat)
    disk(x,y,z+3.4,1.8,1,rim,14)
    with local(x-25,y-26,8):
        loft([oval(0,0,z_,r_,r_,20) for z_,r_ in ((0,6),(9,5.6),(10,4.6))],rubber)
    # Cabin pressure altitude.
    x, y, r = 137, -300, 25
    z = instrument(x,y,r,64)
    cabin = lambda v: v*6.4
    ticks(x,y,z,r-.6,[cabin(i) for i in range(0,51)],3,.5)
    ticks(x,y,z+.02,r-.6,[cabin(i*5) for i in range(11)],4.8,1)
    ring_of(x,y,z,r-9,[(cabin(i*10),i*10) for i in range(6)],3.8)
    say(x,y+5,'CABIN',2.4,z)
    say(x,y-6,'PRESS ALT',2.4,z)
    say(x,y-11,'X1000 FT',2,z)
    with local(x,y,z+1.4,-radians(cabin(8))):
        loft([[(u,v,d) for u,v in ((-.8,-5),(.8,-5),(1.6,12),(0,22),(-1.6,12))] for d in (0,.6)],ink,False)
    disk(x,y,z+3,3.4,2,rubber,20)

# --- Right deck -------------------------------------------------------------------------------------------
with deck():
    # Sensor power, next to the stick.
    panel_(448,228,116,36,2,inset=(7,6))
    down_(399,229,'SNSR',2.8,5)
    down_(394,229,'PWR',2.8,5)
    for x,word,live in ((412,'LEFT\nHDPT',None),(437,'RIGHT\nHDPT',None),(462,'FCR','RADAR'),(487,'RDR\nALT',None)):
        say(x-1,240,word,2.5)
        bat(x,226,1,live,20)
        say(x,214,'OFF',2.5)
    # Head-up display.
    panel_(442,178,128,62,2,inset=(7,6))
    down_(386,178,'HUD',4,8)
    for x,top_,low_ in ((408,'VV/VAH','VAH'),(434,'ATT/FPM','FPM'),(460,'DED DATA','PFL'),(486,'DEPR RET','STBY')):
        say(x,205,top_,2.5)
        bat(x,192,1,long=19,flat=x < 440,tip=None)
        say(x+12,192,low_,2.2)
    for x,top_,low_ in ((408,'CAS','TAS'),(434,'ALT RADAR','BARO'),(460,'DAY','NIGHT'),(486,'TEST STEP','ON')):
        say(x,175,top_,2.5)
        bat(x,162,1 if x != 434 else 0,long=14)
        say(x+12,162,low_,2.2)
    # Lighting.
    panel_(442,103,128,86,2,[(-56,36),(-56,-36),(56,36),(56,-36)])
    down_(386,103,'LIGHTING',4,8)
    say(446,140,'PRIMARY',2.7)
    mark(404,137,434,137)
    mark(458,137,488,137)
    for x,word,a in ((410,'CONSOLES',.7),(448,'INST PNL',.9),(484,'DATA ENTRY',-.5)):
        fluted(x,121,a,10,h=15,n=10)
        say(x,106,word,2.6)
    say(430,96,'FLOOD',2.7)
    mark(404,94,420,94)
    for x,word,live in ((410,'CONSOLES','FLOOD'),(448,'NVIS','NVG')):
        fluted(x,79,0,10,live,15,10)
        say(x,64,word,2.6)
    say(486,96,'MAL AND IND LTS\nBRT',2.4)
    bat(484,79,1,long=15)
    say(484,65,'DIM',2.6)
    # Air conditioning.
    panel_(442,29,128,56,2,[(-56,20),(-56,-20),(56,20),(56,-20)])
    down_(385,29,'AIR COND',3.2,6)
    say(418,51,'TEMP',2.7)
    selector(418,30,-30,11.4,h=16,marks=((-110,'COLD'),(-60,'AUTO'),(60,'MAN'),(110,'WARM'),(180,'OFF')))
    say(474,51,'AIR SOURCE',2.7)
    selector(474,30,180,11.4,h=16,marks=((-70,'NORM'),(-20,'DUMP'),(30,'RAM'),(80,'OFF')))
    # Weapon consent and voice security, by the wall.
    panel_(524,142,34,122,2,[(-10,54),(10,54),(-10,-54),(10,-54)])
    say(524,186,'NUCLEAR\nCONSENT',2.6)
    flap(524,160,14,24)
    say(524,143,'OFF',2.5)
    say(524,126,'PLAIN',2.6)
    bat(524,112,1,long=15)
    say(524,98,'C RAD 1',2.6)
    panel_(524,28,34,104,2,[(-10,44),(10,44),(-10,-44),(10,-44)])
    # Along the pilot's thigh.
    panel_(336,74,72,176,3,[(-28,80),(28,80),(-28,-80),(28,-80),(-28,-20),(28,-20)])
    say(336,150,'ZEROIZE',2.8)
    flap(336,128,17,30)
    say(336,106,'OFF   DATA',2.6)
    say(336,2,'VOICE MESSAGE',2.7)
    bat(336,-12,1,long=15)
    say(336,-26,'INHIBIT',2.6)

with facing(1,-22):
    # Avionics power, where the pilot finds it without looking.
    panel_(66,128,126,88,2,[(-57,34),(-57,-34),(57,34),(57,-34),(-57,0)])
    down_(8,128,'AVIONICS',2.9,7)
    down_(14,128,'POWER',2.9,7)
    for i,(word,live) in enumerate((('MMC',None),('ST STA',None),('MFD','AVIO'),('UFC',None),('MAP',None))):
        x = 28+i*21
        say(x,164,word,2.6)
        bat(x,150,1,live,21)
        say(x,137,'OFF',2.5)
    for x,word in ((62,'GPS'),(84,'DL')):
        say(x-9,125,word,2.5)
        bat(x,121,1,long=19)
        say(x,108,'OFF',2.5)
    say(38,126,'INS',2.6)
    selector(38,104,30,11,marks=((-90,'OFF'),(-50,'STOR'),(-15,'NORM'),(25,'NAV'),(65,'CAL'),(120,'ATT')))
    say(110,126,'MIDS LVT',2.6)
    selector(110,104,60,11,marks=((-50,'ZERO'),(0,'OFF'),(55,'ON')))
    panel_(66,206,126,62,2,inset=(8,7))
    turned(56,206,[(17,3),(17,8),(14.6,9.6),(13,8),(12.6,4)],nickel,36)
    disk(56,206,5,12.8,2,rubber,30)
    for i in range(6):
        disk(56+7*cos(i*tau/6),206+7*sin(i*tau/6),6.4,1.4,1.4,nickel,10)
    fluted(26,196,-.5,7)
    selector(98,192,60,11,marks=((-60,'OFF'),(-20,'ON'),(25,'TD')))
    fluted(98,220,1.2,8)
    say(26,212,'VOLUME',2.6)
    panel_(66,40,126,82,2,[(-55,0),(55,0)])
    # Oxygen.
    panel_(196,110,126,76,2,inset=(8,7))
    down_(139,110,'OXYGEN',3,7)
    say(158,126,'FLOW',2.8)
    box(158,117,4,17,8,2,card_,2)
    for x,mat,words_ in ((150,red,('EMERGENCY','NORMAL','TEST MASK')),(186,white,('100%','','NORM')),(226,green,('PBG','ON','OFF'))):
        box(x,90,4,8,30,2,shroud,1)
        box(x,94 if x != 226 else 88,12,6.4,14,9,mat,1.4)
        for j,word in enumerate(words_):
            say(x+(14 if x != 226 else -13),100-j*9,word,2.4)
    z = instrument(208,124,13,0,3,False)
    ticks(208,124,z,12.4,[-130+i*26 for i in range(11)],2.6,.6)
    with local(208,124,z+1.2,.5):
        stroke(0,-3,0,11,0,1.1,ink)
    panel_(196,164,126,30,2,[(-55,0),(55,0)])
    for i in range(6):
        box(156+i%3*32,169-i//3*11,4,25,5,1.4,card_,1.6)
    panel_(196,208,126,52,2,inset=(8,7))
    say(150,208,'ANTI\nICE',3)
    bat(172,206,1,long=17)
    say(200,208,'ANT\nSEL',3)
    for x in (220,240):
        bat(x,206,0,long=14)
    panel_(196,38,126,62,2,[(-55,0),(55,0)])
    # Data cartridge and blank plates behind.
    panel_(330,120,126,104,2,inset=(8,7))
    box(330,116,6,100,58,4,rubber,2)
    say(330,122,'DTC RECEPTACLE',3.2,6.3)
    panel_(330,206,126,62,2,inset=(8,7))
    panel_(330,36,126,56,2,[(-55,0),(55,0)])

# --- Handles --------------------------------------------------------------------------------------------------
# Emergency chute, on the inner edge.
with local(INNER-8,196,DECK-2,tau/4):
    box(0,0,6,124,17,14,orange,4)
    with local(0,0,6.2):
        hazard(4,0,92,12,0,10)
        box(4,0,1.4,86,7,.6,safety)
        text(4,-2.4,1.6,'EMERGENCY MANUAL CHUTE',5.2,rubber)
# Canopy jettison, on the left wall.
with local(-560,-150,DECK,tau/4):
    slab([(-16,-6),(16,-6),(20,6),(12,20),(-12,20),(-20,6)],rim,5,6)
    box(0,2,44,15,10,40,orange,2)
    with local(0,2,52), local(0,0,0,.75,'X'):
        box(0,0,8,76,18,15,orange,5)
        with local(0,0,8.2):
            hazard(0,0,68,14,0,10)
            box(0,0,1.4,60,7.4,.6,safety)
            text(0,-2.4,1.6,'CANOPY JETTISON',5.2,rubber)

# --- Side stick ---------------------------------------------------------------------------------------------------
with local(338,212,DECK):
    # Pedestal, its sloping front and the bright collar with its bolts.
    loft([oval(0,y,z,a,b,40,.62) for z,y,a,b in ((-4,-4,50,56),(4,-4,50,56),(7,-4,47,53),(8,-2,44,50),(60,2,42,46),(84,4,40,42),(88,4,38,40))],guard)
    for i in range(5):
        a = tau*(.52+i*.12)
        rod((43*cos(a),46*sin(a),50-i*4),(45.6*cos(a),48.6*sin(a),50-i*4),3,rim,12)
    turned(0,4,[(41,84),(41,92),(39,94.6),(36,95),(27,95.4)],steel,56)
    for i in range(12):
        a = tau*i/12
        disk(33.6*cos(a),4+33.6*sin(a),98,3.2,3,nickel,6)
        disk(33.6*cos(a),4+33.6*sin(a),98.6,1.8,1,rim,10)
    turned(0,4,[(28,95),(28,103),(26.6,105),(25.6,105),(25.6,110),(27,111),(27,118),(25,120),(20,120)],steel,48)
    with part('Stick',0,4,112), local(0,0,-112):
        # Gaiter, palm rest and grip.
        loft([oval(0,0,z,r,r,36) for z,r in ((117,20),(124,21),(132,24),(140,28),(146,30))],rubber)
        loft([oval(x,y,z,a,b,44,.72) for z,x,y,a,b in ((143,2,-3,36,37),(147,3,-4,41,42),(153,4,-5,42.5,43.5),(157,4,-5,40,41),(160,3,-4,33,34))],grip)
        neck = [(157,1,0,25,29),(164,0,0,20.5,25.5),(174,-1,2,18.4,24),(190,-1,5,18,23),(206,-1,8,18.6,23),(222,-1,10,19.4,23.5),(238,-1.5,12,20.6,24),(252,-2,14,23,25),(266,-3,16,28,26.5),(280,-4,18,32.4,27.6),(296,-4,21,34,28),(310,-4,24,33.6,26),(320,-4,27,31.6,22),(327,-4,29,27,16),(330,-4,30,20,10)]
        loft([oval(x,y,z,a,b,44,.74) for z,x,y,a,b in neck],grip)
        # Ribs under the fingers.
        for i in range(4):
            z = 186+i*17
            rod((-14,30+i*3.2,z),(12,30+i*3.2,z),4.6,grip,14,4.6)
        # Trigger on the far side.
        with local(-4,44,262,.25,'X'):
            loft([oval(0,0,z,a,b,20,.8) for z,a,b in ((-14,5,4),(-8,6,6),(6,6,7),(14,6,5))],red)
        # Its face looks at the pilot: release, trim, target and display hats.
        with local(-4,-4,297,radians(66),'X'):
            loft([oval(0,-3,z,a,b,40,.55) for z,a,b in ((-12,33,37),(0,33,37),(3,31,35),(4,28,32))],grip)
            def hat(x, y, r, mat, tall_, ridges):
                turned(x,y,[(r+2.4,3),(r+2.4,7),(r+1.2,8.4),(r,7.6),(r-.6,4)],steel if mat != grip else rim,32)
                loft([oval(x,y,z,q,q,32) for z,q in ((3,r*.62),(7+tall_*.4,r*.66),(7+tall_*.5,r*.96),(7+tall_*.86,r*.92),(7+tall_,r*.7))],mat)
                for i in range(ridges):
                    d = (i-(ridges-1)/2)*r*1.4/ridges
                    box(x,y+d,8.4+tall_,r*1.25,r*.8/ridges,1.8,mat,.3)
            hat(-15,14,8.6,red,3,0)
            hat(13,15,14.5,ivory,8,0)
            hat(-14,-14,8.4,grip,9,5)
            hat(14,-15,8.4,grip,9,5)
        # Countermeasures hat on the left.
        rod((-18,2,236),(-34,-6,243),11,grip,24,10)
        with local(-34,-6,243), local(0,0,0,-1.15,'Y'), local(0,0,0,.3):
            turned(0,0,[(10.4,-1),(10.4,2.4),(9,3)],steel,28)
            for i in range(4):
                with local(0,0,0,i*tau/4):
                    box(5,0,9,7,7.6,7,ivory,1)
            disk(0,0,10,3.4,8,rim,16)
        # Paddle under the little finger.
        with local(-20,10,176,.12,'Y'):
            box(0,14,16,5,16,46,rubber,2)

# --- Throttle -------------------------------------------------------------------------------------------------------
with local(-540,86,DECK):
    # Quadrant with its friction teeth.
    box(0,0,10,42,216,12,shell,5)
    box(0,0,11,26,196,2,shroud,4)
    rod((-12,0,-16),(12,0,-16),76,guard,56)
    for i in range(-11,12):
        with local(0,0,-16,i*.105,'X'):
            box(12,0,77,5,3.6,4,rim)
    with part('Throttle',0,0,-16), local(0,0,16):
        box(-2,0,130,16,38,120,rim,4)
        with local(4,0,104,-.62):
            # One smooth body that runs from the arm to the pilot's hand.
            body = [(-16,-2,0,25,30),(-8,-1,0,30,37),(4,0,1,32,41),(18,1,2,31,42),(34,2,2,29,39),(50,4,0,27,35),(66,6,-3,26,33),(82,8,-6,27,34),(98,9,-8,28,36),(110,10,-9,26,33),(116,10,-9,20,26)]
            with local(0,0,14,tau/4,'Y'), local(0,0,0,.08,'X'):
                loft([oval(x,y,z,a,b,48,.8) for z,x,y,a,b in body],grip)
            # Buttons that face the pilot.
            with local(119,-9,4,tau/4,'Y'):
                for x,y,r,mat,n in ((-9,-17,9,ivory,5),(-8,13,10,ivory,6),(12,-2,7.6,rim,0)):
                    turned(x,y,[(r+2,-3),(r+2,3),(r,4)],rubber,28)
                    disk(x,y,9,r,9,mat,28)
                    for i in range(n):
                        box(x,y+(i-(n-1)/2)*r*1.7/n,10.6,r*1.5,r*.8/n,2,mat,.3)
            # Wheel for the range and the cursor on the fingers' side.
            for u,r in ((60,11),(92,12)):
                turned(u,-3,[(r+3,38),(r+3,43),(r,44.6)],rubber,28)
                disk(u,-3,50,r,9,rim,28)
                for i in range(16):
                    with local(u,-3,50,i*tau/16):
                        box(0,r-.4,0,1.8,1.8,8,rim)
            for u,v in ((24,-32),(30,27)):
                rod((u,v,30),(u,v,44),5,shroud,20)

build('Viper side consoles', str(Path(__file__).with_suffix('.glb')),lit=True)

"""F-15E side consoles: two columns of panels on each side that lean toward the pilot, the pale sheets
around them, the throttles in their brushes, the centre stick, the sill with the canopy lever and
the handles of the seat.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan, cos, sin, tau, radians, sqrt
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'727d85'),(rail,'33363a'),(rim,'5a5c5c'),(plate,'3c4146'),(ivory,'8b9095'),(grip,'2c2c2c'),(rubber,'222426'),(red,'a8261c'),(nickel,'b3b2ad'),(safety,'cf8a14'),(ink,'d3d6d2')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9b9a95', .5, .4)
dial_ = paint('Instrument dial', '1b1e21', .0, .74)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
throat = paint('Switch boots', 'c04a2c', .03, .6)
white = paint('White keys', 'c9c7bf', .05, .5)
engraving = paint('Engraving', 'b9bdb9', .0, .6)
cheek = paint('Side panels', '434c54', .15, .6)
caps = paint('Legend caps', '1c1d1e', .0, .5)
green = paint('Oxygen green', '2c6b45', .05, .5)
lens = paint('Lamp glass', '7fb3ae', .0, .25)
brass = paint('Brass', 'a87a32', .6, .35)
casting = paint('Seat castings', '4e5052', .3, .5)
primer = paint('Primer', '6fa79b', .03, .75)
worn = paint('Worn enamel', '8f9d9e', .08, .6)
brush = paint('Bristles', '31211d', .0, .95)
olive = paint('Olive drab', '3d4035', .08, .7)
hose = paint('Rubber', '4d4a2c', .0, .75)
copper = paint('Tan grips', 'a4775a', .25, .5)
maroon = paint('Maroon', '7d1c1f', .05, .5)
blue = paint('Blue webbing', '33456e', .0, .7)

INNER, MIDDLE, OUTER, WALL, BACK = 298, 441, 565, 594, -430
TILT = atan(.11)
FRONT = ((283,663),(298,663),(400,666),(500,644),(WALL,618)) # Where the panels end at the instruments.


def up(x):
    """Height of the tops of the panels."""
    return -738+.11*(abs(x)-330)


@contextmanager
def desk(s):
    """Frame of the panels: x and y are the places in the cockpit, z = 3 the tops of the panels."""
    with local(s*431.5,0,up(431.5)), local(0,0,0,-s*TILT,'Y'), local(-s*431.5,0,-3):
        yield


def board(a, b, near, far, holds=None, inset=(8,8.6)):
    """Panel between two sides and from its rear to its front edge."""
    panel_((a+b)/2,(near+far)/2,abs(b-a)-1.4,far-near-1.4,1.2,holds,inset)


# --- Fittings -------------------------------------------------------------------------------------------
def lever_(long, r=2, ball=3.3):
    """Steel arm that swells to a round end."""
    loft([oval(0,0,h,q,q,16) for h,q in ((-1,r),(long*.34,r),(long*.42,r*1.25),(long*.8,ball*.92),(long-ball*.8,ball),(long-ball*.3,ball*.86),(long,ball*.4))],nickel)


def tog(x, y, lean=1, side=0, long=17, live=None, plain=False, r=8):
    """Toggle in a round steel nut with a red throat, or a black one."""
    disk(x,y,3.4,r+1.4,1,caps,28)
    turned(x,y,[(r,3),(r,4.6),(r-.8,5.4),(r-1.7,5.2),(r-2.2,3.6)],steel,30)
    disk(x,y,3.7,r-1.6,.4,shroud if plain else throat,28)
    if not plain:
        turned(x,y,[(r-2.6,3.7),(r-3.2,5),(r-4.2,5.2)],throat,24)
    turned(x,y,[(3.4,3.6),(3,6),(2,6.6)],casting if plain else throat,16)
    if live:
        with part('Switch '+live,x,y,4):
            lever_(long)
    else:
        with local(x,y,4), local(0,0,0,-lean*.36,'X'), local(0,0,0,side*.36,'Y'):
            lever_(long)


def paddle(x, y, lean=1, side=0, long=27):
    """Long lock switch with a heavy round end."""
    disk(x,y,3.4,9,1,caps,28)
    turned(x,y,[(7.6,3),(7.6,4.8),(6.6,5.6),(5.4,5.2),(5,3.6)],steel,30)
    disk(x,y,3.7,5.6,.4,shroud,24)
    with local(x,y,4), local(0,0,0,-lean*.30,'X'), local(0,0,0,side*.30,'Y'):
        loft([oval(0,0,h,q,q,20) for h,q in ((-1,2.6),(long*.42,2.8),(long*.46,3.6),(long*.5,3.6),(long*.72,4.4),(long*.9,4.9),(long*.97,4),(long,2))],nickel)


def pointer(x, y, angle=0, r=11.4, live=None, marks=(), size=2.6):
    """Grey skirt with a raised wedge; its end is black with a white arrow."""
    for degrees,word in marks:
        a = radians(degrees)
        mark(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.6),y+cos(a)*(r+4.6),.6)
        if word:
            say(x+sin(a)*(r+6.6+len(word)*1.1),y+cos(a)*(r+7.4),word,size)
    disk(x,y,3.8,r+1,1,caps,36)
    def body():
        loft([oval(0,0,d,q,q,40) for d,q in ((0,r),(4.6,r),(6.4,r*.93),(7.2,r*.8))],ivory)
        a, b = r*.36, r*.5
        base = [(-a,-r*.98),(a,-r*.98),(b,r*.2),(b*.96,r*1.04),(-b*.96,r*1.04),(-b,r*.2)]
        loft([[(u*k,v*q,d) for u,v in base] for d,k,q in ((5,1.08,1),(15.4,.96,.985),(16.4,.8,.93))],ivory,False)
        box(0,r*.66,16.8,r*.84,r*.62,.8,caps)
        stroke(0,r*.42,0,r*.72,17,1.1,ink); stroke(-r*.2,r*.6,0,r*.84,17,1,ink); stroke(r*.2,r*.6,0,r*.84,17,1,ink)
    if live:
        with part('Switch '+live,x,y,3.8):
            body()
    else:
        with local(x,y,3.8,-radians(angle)):
            body()


def lobed(x, y, angle=0, r=9.6, live=None, words=((-140,'OFF'),(140,'BRT')), size=2.6):
    """Grey dimmer with five lobes and a bar across it."""
    for degrees,word in words:
        a = radians(degrees)
        say(x+sin(a)*(r+8),y+cos(a)*(r+6.4),word,size)
    disk(x,y,3.8,r+2,1,caps,36)
    def body():
        loft([oval(0,0,d,q,q,40) for d,q in ((0,r+1.4),(2,r+1.2),(3,r*.9))],caps)
        star = [(r*(1+.13*cos(5*a)),a) for a in [i*tau/60 for i in range(60)]][::-1]
        loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star] for d,k in ((2.6,1),(15,.95),(16.4,.86))],ivory)
        box(0,0,17.4,r*.42,r*1.9,3,ivory,.6)
        stroke(0,r*.1,0,r*.9,17.6,1,caps)
    if live:
        with part('Switch '+live,x,y,3.8):
            body()
    else:
        with local(x,y,3.8,-radians(angle)):
            body()


def stacked(x, y, angle=0, kind=0):
    """Volume control: a milled ring with a second knob of its own shape on top."""
    disk(x,y,3.6,14,1,caps,40)
    star = [(12.6*(1-(.09 if i%4 < 2 else 0)),i*tau/80) for i in range(80)][::-1]
    loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star] for d,k in ((3.6,1.02),(4.6,1.02),(4.7,.97),(12.4,.95),(13.4,.88))],ivory,False)
    with local(x,y,13,-radians(angle)):
        if kind == 1:
            star = [(9*(.82+.2*abs(cos(2*i*tau/64))**.6),i*tau/64) for i in range(64)][::-1]
            loft([[(q*k*sin(a),q*k*cos(a),d) for q,a in star] for d,k in ((0,1),(11,.95),(12.4,.84))],ivory)
        else:
            w = 5.6 if kind == 0 else 7.2
            pts = [(-w,-7.4),(w,-7.4),(w*1.05,2),(1.4,11),(-1.4,11),(-w*1.05,2)] if kind == 0 else [(-w,-8),(w,-8),(w,3),(0,11),(-w,3)]
            loft([[(u*k,v*k,d) for u,v in pts] for d,k in ((0,1),(11,.95),(12.4,.82))],ivory,False)
        stroke(0,2,0,8.6,12.6,1,caps)


def push(x, y, r=5.4, coat=None):
    """Round button in a pale collar."""
    disk(x,y,3.4,r+3.4,1,caps,28)
    turned(x,y,[(r+2.4,3),(r+2.4,4.4),(r+1.6,5),(r+.6,4.8),(r+.4,3.2)],steel,30)
    loft([oval(x,y,z,q,q,28) for z,q in ((3,r),(5.4,r),(6.2,r*.86))],shroud if coat is None else coat)


def cover(x, y, w, h, coat, closed=True, word=''):
    """Sprung guard over a switch, hinged at its rear edge."""
    box(x,y,4,w+3,h+3,1.4,shroud,1)
    with local(x,y-h/2,5), local(0,0,0,0 if closed else 1.05,'X'):
        side = [(0,0),(h*.98,0),(h,5),(h*.86,13),(h*.62,15.4),(h*.3,13.6),(0,7)]
        loft([[(sx*w/2*k,v,z) for v,z in (side if sx > 0 else side)] for sx,k in ((-1,1),(1,1))],coat,False)


def screws(places, r=2.9):
    for x,y in places:
        turned(x,y,[(r+1.3,3),(r+1.2,3.6),(r+.2,3.7)],steel,20)
        small(x,y,r)


def legend(*rows):
    for x,y,word,*size in rows:
        say(x,y,word,size[0] if size else 2.6)


# --- Pale sheets around the panels ----------------------------------------------------------------------------
def quilt(rows, coat, smooth=False, away=None):
    """Sheet through rows of points that is seen from the pilot's side."""
    first, n = len(vertices), len(rows[0])
    for row in rows:
        vertices.extend(tray_kit.frame @ Vector(p) for p in row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            a = first+j*n+i
            ids = (a,a+1,a+n+1,a+n)
            p = [vertices[k] for k in ids]
            normal = (p[2]-p[0]).cross(p[3]-p[1])
            to = Vector(away) if away else -sum(p,Vector())/4
            face(ids if normal.dot(to) > 0 else ids[::-1],coat,smooth)


def rivet(p, out, r=3.1, coat=None):
    """Round head on a sheet."""
    out = Vector(out).normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    p = Vector(p)
    loft([[p+out*h+(u*cos(i*tau/10)+v*sin(i*tau/10))*r*k for i in range(10)] for h,k in ((-.4,1),(.5,.94),(1.1,.66),(1.3,.25))],shell if coat is None else coat)


def chipped(points, seed, share=.5, r=.75):
    """Edge where the enamel has worn to the primer."""
    dice = Random(seed)
    for a,b in zip(points,points[1:]):
        a, b = Vector(a), Vector(b)
        long, t = (b-a).length, 0
        while t < long:
            step = dice.uniform(5,26)
            if dice.random() < share and t+step < long:
                p, q = a.lerp(b,t/long), a.lerp(b,(t+step)/long)
                tube([p,p.lerp(q,.5)+Vector((0,0,dice.uniform(-.3,.3))),q],r*dice.uniform(.5,1.15),worn if dice.random() < .45 else primer,5)
            t += step


def level(points, s, lift=0):
    return [Vector((s*x,y,up(x)+lift)) for x,y in points]


FLOOR = -1100
HIND = -519 # The walls and what is under the panels meet the bulkhead of strike_seat.py.
for s in (-1,1):
    # Dark tray under the gaps of the panels.
    quilt([[(s*x,y,up(x)-4.6) for y in (640,HIND)] for x in (INNER,OUTER+6)],shroud,False,(0,0,1))
    # Rolled inner edge.
    lengths = [661,560,460,360,260,160,60,-40,-140,BACK,HIND]
    roll = [(299,-3),(298.4,1.8),(297,3),(285.4,3),(283.4,2),(282.6,-1),(282.6,-9)]
    quilt([[(s*x,y,up(x)+z) for y in lengths] for x,z in roll],shell,True,(-s*.6,0,1))
    chipped([(s*283.2,y,up(283)+2.4) for y in lengths],11+s,.62)
    chipped([(s*297.6,y,up(297)+2.6) for y in lengths],21+s,.25,.55)
    # Side that falls to the floor; ahead of the seat its front edge goes back.
    side = [(661,up(283)-9),(642,-800),(596,-905),(560,-1010),(545,FLOOR)]
    quilt([[(s*282.6,y,z) for y,z in side],[(s*282.6,400,z) for _,z in side],[(s*282.6,HIND,z) for _,z in side]],shell,False,(-s,0,0))
    for i in range(5):
        for j in range(3):
            a, b = Vector((s*282.6,*side[i])), Vector((s*282.6,*side[min(i+1,4)]))
            p = a.lerp(b,j/3) if i < 4 else b
            if p.z > FLOOR+20:
                rivet(p+Vector((0,-13,-9)),(-s,0,0),3)
    for y in range(618,280,-28):
        rivet((s*282.6,y,-766),(-s,0,0),3); rivet((s*282.6,y-14,-792),(-s,0,0),3)
    # Sheet ahead of the panels, with its line of rivets and the edge that turns down.
    ahead = level(FRONT[1:],s)
    behind = level([(298,614),(400,614),(500,599),(WALL,570)],s)
    quilt([ahead,behind],shell,False,(0,0,1))
    quilt([level(FRONT,s),level(FRONT,s,-60)],shell,False,(0,1,0))
    chipped(level(FRONT,s,.4),31+s,.5)
    for i in range(10):
        t = .05+i*.1
        a, b = Vector((s*300,641,up(300))), Vector((s*566,604,up(566)))
        rivet(a.lerp(b,t),(0,0,1),3)
    # Ledge between the panels and the wall, and the wall below the sill.
    quilt([[(s*x,y,up(x)-(1.4 if x == OUTER+1 else 0)) for y in (572,300,60,-180,BACK,HIND)] for x in (OUTER+1,OUTER+4,WALL)],cheek,False,(0,0,1))


def sill(f):
    """Inner edge of the sill and its level."""
    return 409+max(0,390-f)*.142-max(0,f-600)*.06, -(500+max(0,f-470)*.08)


SILL = [690,650,612,580,548,516,484,470,440,400,360,320,280,240,200,140,80,0,-80,-180,-300,BACK,-560]
for s in (-1,1):
    # Wall: it leans in to the sill, with ribs and dark pockets between them.
    rows = []
    for k in range(4):
        row = []
        for f in SILL[3:-1]+[HIND]:
            x, z = sill(f)
            row.append([(s*WALL,f,up(WALL)),(s*(WALL-3),f,-640),(s*(x+62),f,-588),(s*(x+28),f,z-44)][k])
        rows.append(row)
    quilt(rows,cheek,False,(-s,0,.1))
    for f in ((436,300,110,-60,-250,-440) if s < 0 else (470,330,40,-120,-280,-450)):
        x, z = sill(f)
        rib = [(s*(WALL-1),-706),(s*(WALL-20),-694),(s*(WALL-19),-640),(s*(x+44),-590),(s*(x+20),z-44),(s*(x+34),z-40),(s*(x+80),-586),(s*(WALL+4),-636)]
        loft([[(u,f+d,v) for u,v in (rib if s < 0 else rib[::-1])][::-1] for d in (-9,9)],cheek,False)
        rivet((s*(WALL-20),f,-668),(-s,0,.1),4.6,casting)
    # The sill: a pale beam with a rounded top.
    profile = [(46,1),(12,3),(5,2.4),(1.4,-.6),(0,-6),(.6,-30),(3,-36),(9,-40),(28,-44)]
    rows = []
    for u,v in profile:
        rows.append([(s*(sill(f)[0]+u),f,sill(f)[1]+v) for f in SILL])
    quilt(rows,shell,True,(-s,0,.4))
    chipped([(s*(sill(f)[0]+2),f,sill(f)[1]+.6) for f in SILL],41+s,.34,.8)
    chipped([(s*(sill(f)[0]+1),f,sill(f)[1]-33) for f in SILL],51+s,.3,.8)
    # Doubler riveted on it.
    a, b = (250,96) if s < 0 else (236,60)
    rows = []
    for u,v in ((20,5),(4,4.6),(-1.4,1),(-2.6,-6),(-2,-38),(2,-46),(12,-50)):
        rows.append([(s*(sill(f)[0]+u),f,sill(f)[1]+v) for f in (a+8,a,(a+b)/2,b,b-8)])
    quilt(rows,shell,True,(-s,0,.4))
    chipped([(s*(sill(f)[0]-2.4),f,sill(f)[1]-6) for f in (a,b)],61+s,.5,.8)

# ============================ Left, outer column ============================
O, M, I = -OUTER, -MIDDLE, -INNER
with desk(-1): # Miscellaneous.
    slab([(M-.7,612.6),(O+.7,587),(O+.7,515.7),(M-.7,515.7)],plate)
    for x,y in ((-556,579),(-450,603),(-450,524),(-556,524)):
        fastener(x,y)
    screws([(-520,585),(-486,593),(-494,526),(-528,526)])
    tog(-543,546,1); paddle(-519,548,1); paddle(-494,550,1); tog(-467,580,1); tog(-466,537,-1,0,16,None,True)
    legend((-543,565,'ROLL\nRATIO',2.5),(-543,531,'EMERG',2.4),(-506,571,'INLET RAMP\nAUTO',2.5),(-519,532,'L'),(-506,536,'EMERG',2.4),(-494,532,'R'),(-467,597,'ANTI SKID',2.5),(-454,588,'NORM',2.3),(-483,580,'PULSER',2.3),(-467,565,'OFF',2.3),(-452,543,'TAXI\nLIGHT',2.3),(-481,539,'LDG\nLT',2.3))
    for x in (-476,-463):
        disk(x,556,4,3.6,2,brass,20); loft([oval(x,556,z,r,r,20) for z,r in ((3,2.8),(6.4,2.8),(7.4,1.6))],brass)
    down_(-446.6,560,'MISC',3.2,6)
with desk(-1): # Fuel.
    board(O,M,393,515)
    screws([(-492,476),(-548,476),(-455,476),(-549,402)],2.6)
    for x,word in ((-536,'WING'),(-507,'CTR'),(-477,'CONF TANK')):
        tog(x,493,1); say(x,508,word,2.6)
        say(x+13,493,'NORM',2.2)
    frame = [(-536,505),(-536,501.6)]
    mark(-528,504,-514,504); mark(-499,504,-488,504)
    mark(-536,481,-536,478); mark(-536,478,-519,478); mark(-494,478,-477,478); mark(-477,478,-477,481); say(-506,478,'STOP REFUEL',2.4)
    mark(-560,470,-447,470,1); mark(-560,433,-492,433,1); mark(-492,433,-492,462,1); mark(-492,462,-488,462,1)
    paddle(-516,452,-1,-.6,24); legend((-532,463,'DUMP'),(-516,438.6,'NORM',2.3))
    tog(-541,411,1); tog(-510,411,1); legend((-541,426,'CONF TANK\nEMERG TRANS',2.3),(-541,398.6,'NORM',2.3),(-510,426,'EXT TRANS\nWING/CTR',2.3),(-510,398.6,'NORM',2.3))
    legend((-471,464,'SLIPWAY',2.6),(-486,452,'OPEN',2.2),(-486,434,'CLOSE',2.2),(-466,428,'ORIDE',2.2))
    disk(-472,444,3.6,10,1,shroud,28)
    with local(-472,444,4), local(0,0,0,.34,'X'):
        loft([oval(0,0,z,a,b,24,.8) for z,a,b in ((0,3,3),(9,3.2,3.2),(12,7,4.4),(20,8.4,5),(24,7.6,4.2),(26,5,2))],caps)
    down_(-446.6,450,'FUEL',3.2,6.6)
with desk(-1): # Blank plate beside the throttles.
    board(O,-436,213,393)
with desk(-1): # Volumes, radios and identification.
    board(O,M,15,213)
    screws([(-541,205),(-494,205),(-537,122),(-494,122),(-541,24),(-486,24)],2.6)
    for x,kind,a,b in ((-548,0,'CAUTION','LAUNCH'),(-512,1,'ICS','WPN'),(-474,2,'ILS','TACAN')):
        stacked(x+3,177,-28,kind)
        say(x+5,203.6,a,2.6); say(x+5,197,b,2.6)
        with local(x-9,203.6,3.3):
            if kind == 0:
                loft([[(-1.8,-1.6,z),(1.8,-1.6,z),(0,1.8,z)] for z in (-.2,.1)],engraving,False)
            elif kind == 1:
                stroke(-1.8,0,1.8,0,.1,.9,engraving); stroke(0,-1.8,0,1.8,.1,.9,engraving)
            else:
                loft([[(-1.8,0,z),(0,-1.8,z),(1.8,0,z),(0,1.8,z)] for z in (-.2,.1)],engraving,False)
        turned(x-9,197,[(1.9,3.3),(1.4,3.4)],engraving,20)
    mark(-559,157,-456,157,1); mark(-559,111,-456,111,1); mark(-559,65,-456,65,1)
    paddle(-552,134,0,-1,24); tog(-515,135,1); push(-474,132,6.4)
    legend((-546,152,'CRYPTO'),(-546,146.4,'HOLD',2.2),(-535,132,'NORMAL',2.2),(-551,120,'ZERO',2.2),(-515,152,'MIC'),(-515,146.8,'RAD ORIDE',2.2),(-502,134,'ON',2.2),(-515,122,'OFF',2.2),(-474,148,'VW/TONE\nSILENCE',2.4))
    for x,word,a,b,way in ((-555,'UHF ANT','UPPER','LOWER',-1),(-527,'VHF ANT','UPPER','LOWER',-1),(-497,'TONE','UHF 1','UHF 2',1),(-469,'CIPHER TEXT','ONLY','NORM',-1)):
        tog(x,87,way,-.6 if way < 0 else 0)
        say(x,106,word,2.5); say(x,100,a,2.2); say(x,74.6,b,2.2)
    paddle(-553,44,-1,-.8,24); tog(-526,43,-1); paddle(-471,45,1,-.7,24)
    legend((-553,61,'MODE',2.6),(-553,56,'B',2.2),(-541,45,'A',2.2),(-547,30,'OUT',2.2),(-526,59,'LIGHT',2.4),(-512.6,43,'AUDIO\nREC',2.1),(-526,30,'OFF',2.2),(-471,61,'MASTER',2.6),(-471,55.8,'LOW',2.2),(-456,45,'NORM',2.1),(-477,30,'EMERG',2.2))
    box(-499,56,6,25,13,4,shroud,1); box(-499,56,6.6,21.6,9.6,1,caps,.6); say(-499,56,'REPLY',3,6.8,rim)
    down_(-446.8,182,'VOL',3.2,7); down_(-446.8,140,'MICS',3.2,7); down_(-446.8,90,'RAD',3.2,8); down_(-446.8,44,'IFF',3.2,8)
with desk(-1):
    board(O,M,-124,15)
    board(O,M,-272,-124)
    box(-503,-198,5,52,112,3,caps,2); box(-503,-198,5.4,42,98,1,brass)
    for i in range(10): # Grille over the amber lights.
        box(-503,-198-49+i*10.9,7,44,1.6,3,caps)
    box(-503,-198,7,2.4,100,3,caps)
    for x in (-522,-484):
        for y in (-146,-250):
            small(x,y,2.8,5)
    board(O,M,BACK,-272) # Cooling and power on the ground.
    for x,word in ((-541,'2'),(-514,'3'),(-486,'4')):
        tog(x,-310,1,0,16,None,True); legend((x,-295,word+'\nON',2.4),(x,-324,'AUTO',2.3))
    tog(-530,-352,1,0,16,None,True); tog(-541,-390,1,0,16,None,True); tog(-503,-390,1,0,16,None,True)
    legend((-530,-337,'PACS',2.4),(-512,-352,'AUTO',2.3),(-530,-366,'OFF',2.3),(-541,-376,'A ON',2.3),(-541,-404,'B ON',2.3),(-503,-376,'MPDP/AIU 1',2.3),(-503,-404,'OFF',2.3),(-520,-418,'GND  PWR',2.6))
    for a,b in (((-553,-285),(-470,-285)),((-470,-285),(-470,-412)),((-553,-285),(-553,-345)),((-553,-345),(-552,-410))):
        mark(*a,*b,.8)
    down_(-457,-330,'GND COOL',2.6,5.6)

# ============================ Left, inner column ============================
with desk(-1): # Consent for the special weapon.
    board(M,I,558,617)
    screws([(-398,608),(-322,608),(-404,566),(-322,566)],2.8)
    legend((-360,612,'NUCLEAR CONSENT',2.4),(-323,588,'SAFE',2.6),(-362,569,'JETTISON\nENABLE',2.5))
    disk(-362,585,3.6,14,1,shroud,30)
    turned(-362,585,[(13,3),(13,4.4),(11,5)],steel,30)
    with local(-360,589,4):
        shape = [(-25,-9),(18,-10),(25,-7),(25,8),(18,10),(-25,9)]
        loft([[(u*k,v*q,z) for u,v in shape] for z,k,q in ((2,1,1),(11,1,1),(17,.94,.88),(19.4,.86,.7))],red,False)
        box(26,0,15,5,17,9,red,1.6)
    down_(-308,588,'NUC',3.2,8)
with desk(-1): # Control augmentation.
    board(M,I,475,558)
    screws([(-424,548),(-318,550),(-392,515),(-351,514),(-430,484),(-318,481)],2.8)
    for x,word in ((-411,'YAW'),(-375,'ROLL'),(-337,'PITCH')):
        paddle(x,532,1); legend((x,553,word,2.8),(x+11,541,'ON',2.3),(x,518,'OFF',2.3))
    legend((-393,530,'RESET',2.3),(-356,530,'RESET',2.3))
    box(-412,496,6,19,18,4,shroud,1); box(-412,496,6.8,15.6,14.6,2,caps,1); say(-412,509,'BIT',2.6)
    tog(-389,493,-1); legend((-389,508,'TF\nCOUPLE',2.3),(-389,480,'OFF',2.3))
    push(-347,497,5.6); push(-326,496,5.6,lens); legend((-347,509,'T/O',2.6),(-326,508,'TRIM',2.6))
    down_(-307,512,'CAS',3.2,10)
with desk(-1):
    board(M,I,428,475)
    board(-435,I,215,428,[(8,-8.6),(128,-8.6),(8,204),(128,204)] and [(-59,-98),(59,-98),(-59,98),(59,98)])
with desk(-1): # Lights outside.
    board(M,I,152,215)
    screws([(-405,161),(-345,206),(-326,160)],2.8)
    pointer(-409,187,-86,11.4,None,((-86,'OFF'),(-40,'1'),(0,'2'),(40,'3'),(80,'4'),(120,'5'),(170,'BRT')),2.4)
    pointer(-333,185,-86,11.4,None,((-86,'OFF'),(-46,'1'),(-6,'2'),(34,'3'),(74,'4'),(112,'5'),(160,'BRT')),2.4)
    say(-409,210,'FORMATION',2.7); say(-331,209.6,'POSITION',2.7); say(-352,164,'FLASH',2.3)
    tog(-372,193,-1,0,15); tog(-373,164,-1,0,15)
    legend((-371,209,'ANTI\nCOLLISION',2.3),(-360,197,'ON',2.2),(-361,184,'OFF',2.2),(-385,177,'VERT TAIL\nFLOOD',2.3),(-361,169,'BRT\nDIM',2.1),(-361,156.6,'OFF',2.2))
    down_(-306.6,185,'EXT LT',2.9,6.6)
with desk(-1): # Sensors.
    board(M,I,20,152)
    screws([(-431,117),(-312,108),(-431,46),(-321,28)],2.8)
    paddle(-414,127,1,0,24); paddle(-377,126,0,-1,24)
    pointer(-343,124,40,11.4,'RADAR',((-56,'OFF'),(-6,'STBY'),(44,'OPR'),(96,'EMERG')),2.4)
    legend((-411,146,'TF RDR'),(-399,136,'ON',2.2),(-397,124,'STBY',2.2),(-414,112,'OFF',2.2),(-377,146.6,'RDR ALT'),(-377,141,'OVERIDE',2.2),(-364,126,'ON',2.2),(-377,112,'OFF',2.2),(-343,147.6,'RADAR'))
    pointer(-414,80,72,12,None,((-60,'OFF'),(-14,'STORE'),(28,'ALIGN'),(52,'GC'),(84,'NAV')),2.4); say(-414,104,'INS')
    stacked(-367,78,-10,0); say(-367,99,'GAIN\nLEVEL',2.2); say(-344,103,'NAV FLIR',2.7)
    mark(-379,98,-379,103,.8); mark(-379,103,-358,103,.8); mark(-330,103,-320,103,.8); mark(-320,103,-320,96,.8)
    paddle(-331,78,1,0,24); legend((-318,86,'ON',2.2),(-316,77,'STBY',2.2),(-331,62,'OFF',2.2))
    pointer(-405,37,-32,12,None,((-60,'OFF'),(-14,'POLL'),(28,'NORM'),(66,'SIL'),(110,'HOLD')),2.4); say(-405,58.4,'JTIDS')
    push(-329,40,5.6); say(-329,55,'CC\nRESET',2.4)
    down_(-306.6,84,'SENSOR',3.2,9)
with desk(-1):
    board(M,I,-124,20)
    board(M,I,-272,-124)
    board(M,I,BACK,-272)
    # Valve of the suit.
    turned(-372,-330,[(26,3),(26,5),(17,5.6)],worn,40); disk(-372,-330,5.2,18,2,rim,36)
    loft([oval(-372,-330,z,r,r,32) for z,r in ((3,12),(12,12),(14,10),(14.6,5))],white)
    for a in range(4):
        small(-372+21*cos(a*tau/4+.78),-330+21*sin(a*tau/4+.78),2.2,5)
    say(-318,-330,'ANTI-G\nTEST',2.8)

# ============================ Right, inner column ============================
O, M, I = OUTER, MIDDLE, INNER
with desk(1): # Oxygen.
    board(I,M,530,617,[(-63,34),(63,34),(-63,-34),(63,-34),(-63,2),(63,2)])
    z = instrument(389,592,15,0,3,False)
    ticks(389,592,z+.3,14.6,[-130+i*13 for i in range(21)],3,.6)
    ring_of(389,592,z+.3,9,[(-130+i*65,('0','100','300','500')[i]) for i in range(4)],2.2)
    with local(389,592,z+.7,-.5):
        stroke(0,-3,0,12,0,1.3,ink)
    say(333,597,'FLOW',2.6); box(333,586,4,17,8,1.2,shroud,3); box(333,586,4.4,13,4.6,1.2,white,2)
    # Filler valve with its dust cap on a chain, and the hook beside it.
    turned(362,604,[(13,3),(13,6),(11,8),(9,8)],steel,30)
    loft([oval(362,604,z_,r,r,24) for z_,r in ((3,8),(16,8),(17,10),(24,10),(25.4,8))],caps)
    for i in range(12):
        a = -1.2-i*.24
        rod((374+cos(a)*13*1.1-10,600+sin(a)*17,4+sin(i*1.9)*.8),(374+cos(a-.2)*13*1.1-10,600+sin(a-.2)*17,5),1.3,steel,6)
    disk(424,604,5,8,3,caps,28); rod((424,604,4),(424,606,26),4.6,caps,18,3.8)
    with local(424,606,20,.7):
        box(0,8,6,9,24,5,nickel,2); disk(0,20,7,6,6,steel,20)
    for x,y,coat,word,lean in ((328,553,red,'EMERGENCY\nNORMAL\nTEST MASK',.35),(369,553,white,'100%\n\nNORMAL',-.35),(413,548,green,'ON\n\nOFF',-.3)):
        box(x,y,4,10,25,1.4,shroud,2)
        with local(x,y,4,lean,'X'):
            box(0,0,15,8.4,9,15,coat,1.4)
        say(x+(17 if x < 400 else -13),y,word,2.1)
    with local(420,558,4,-.3,'X'):
        loft([oval(0,0,z_,r,r,28) for z_,r in ((4,3),(12,3.4),(13,8),(18,8.6),(20,7))],nickel)
    down_(306,574,'OXYGEN',2.8,6.4)
with desk(1): # Engines.
    board(I,M,440,530)
    screws([(352,524),(389,450),(346,450)],2.6)
    for x in (319,340,399,420):
        paddle(x,511,1,0,22)
    legend((329,526,'ON',2.3),(329,499,'OFF',2.3),(409,526,'ON',2.3),(409,499,'OFF',2.3),(371,526,'EMERG GEN',2.4),(371,498.6,'ISOLATE',2.2),(356,511,'MAN',2.2),(385,512,'AUTO',2.2))
    down_(308.4,510,'GEN',2.4,5); down_(430.6,511,'ENG',2.4,5)
    tog(371,512,1,0,17,'BATT')
    for x,word in ((327,'L ENG'),(417,'R ENG')):
        box(x,474,4,19,46,1.2,shroud,1); cover(x,470,16,30,green,False)
        for u in (-8.6,8.6):
            box(x+u,470,11,1.6,30,8,green)
        loft([oval(x,482,z_,r,r,16) for z_,r in ((3,2.4),(14,2.6),(17,3.4),(20,2))],nickel)
        down_(x+(-14 if x < 380 else 14),474,word,2.3,4.6); down_(x+(14 if x < 380 else -14),474,'MASTER',2.3,4.6)
    tog(359,473,-1,0,15); legend((359,487,'EXT PWR\nRESET',2.2),(359,460,'OFF',2.2),(384,494,'READY',2.3)); push(383,485,5,lens)
    tog(383,464,-1,0,15); legend((396,466,'ON',2.2),(383,451.6,'STARTER',2.3))
    down_(306,470,'ENGINE',2.6,5.6)
with desk(1):
    board(I,M,392,440); board(I,M,350,392); board(I,M,333,350,[(-63,0),(63,0)])
    box(369.5,341.5,3.3,112,15,1,olive)
    board(I,M,25,333,[(-63,144),(63,144),(-63,60),(63,60),(-63,-36),(63,-36),(-63,-144),(63,-144)])
    dice = Random(5)
    for y in (312,290,268,246,226,120,98,74,52): # Rivets of the doubler below.
        for x in (330,352,388,408):
            with local(x+dice.uniform(-9,9),y+dice.uniform(-6,6),3):
                rivet((0,0,0),(0,0,1),3.6,olive)
    # Anchor plate.
    slab([(301,133),(437,133),(437,212),(301,212)],casting,5.4,5)
    outline = [(-36,3),(-33,9),(33,9),(36,3)]
    loft([[(369+u*(1 if k == 0 else 1),y,5.4+(z-3)) for u,z in outline][::(-1 if False else 1)] for k,y in enumerate((214,131))],casting,False)
    disk(369,172,11.8,9,.6,shroud,30)
    for x in (315,424):
        for y in (148,198):
            loft([oval(x,y,z_,r,r,6) for z_,r in ((5,7.4),(9.4,7.4),(10,6.6))],nickel,False)
    for x,kind in ((368,0),(404,1)): # Plug and socket.
        box(x,47,5,31,29,2,caps,2)
        for u in (-11,11):
            for v in (-10,10):
                small(x+u,47+v,2,5)
        turned(x,47,[(10,5),(10,10),(8,11),(6.6,10.4),(6.4,5)],steel,30)
        if kind == 0:
            loft([oval(x,47,z_,r,r,28) for z_,r in ((5,7),(16,9),(19,9),(20,7.6))],casting)
        else:
            disk(x,47,6,6.6,1,shroud,24)
    board(I,M,-124,25,[(-63,62),(63,62),(-63,-62),(63,-62)])
    for x in (315,425):
        loft([oval(x,8,z_,r,r,6) for z_,r in ((3,7.4),(7.6,7.4),(8.4,6.6))],nickel,False)


def bellows(points, r, coat, pitch=7):
    """Corrugated hose."""
    path_ = arc_(points,14)
    fine, long = [path_[0]], 0
    for a,b in zip(path_,path_[1:]):
        steps = max(1,round((b-a).length/(pitch/4)))
        fine += [a.lerp(b,(i+1)/steps) for i in range(steps)]
    rows, u, n = [], None, 18
    for i,p in enumerate(fine):
        d = (fine[min(i+1,len(fine)-1)]-fine[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        q = r*(1-.13*(i%4 in (2,)) - .05*(i%4 in (1,3)))
        rows.append([p+(u*cos(k*tau/n)+v*sin(k*tau/n))*q for k in range(n)])
    loft(rows,coat)


def arc_(points, n=6):
    out = []
    for i in range(len(points)-1):
        a, b, c, d = (Vector(points[max(0,min(len(points)-1,k))]) for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)/2)
    return out+[Vector(points[-1])]


# Hoses of the mask and the suit, coiled in their tray behind the panels.
bellows([(343,12,up(343)+2),(350,-8,up(350)+34),(372,-44,up(372)+44),(404,-92,up(404)+34),(438,-150,up(438)+30),(452,-220,up(452)+20),(424,-286,up(424)+16),(372,-296,up(372)+16),(336,-250,up(336)+18),(338,-196,up(338)+20),(380,-168,up(380)+44),(446,-190,up(446)+54),(500,-240,up(500)+30)],19,hose)
tube(arc_([(395,14,up(395)),(402,-20,up(402)+24),(430,-70,up(430)+40),(470,-130,up(470)+40),(520,-190,up(520)+20)],6),6,caps,12)
with desk(1):
    turned(343,12,[(25,3),(25,8),(22,10),(19,9)],casting,40)
    # Tray.
    slab([(I+1,BACK),(O,BACK),(O,-126),(I+1,-126)],caps,-2,5)
    for a,b,c,d in ((I+2,BACK,I+14,-126),(O-12,BACK,O,-126),(I+2,-138,O,-126)):
        box((a+c)/2,(b+d)/2,9,abs(c-a),abs(d-b),13,shell,1)

# ============================ Right, outer column ============================
with desk(1): # Anti-ice.
    slab([(M+.7,612.6),(O-.7,587),(O-.7,468.7),(M+.7,468.7)],plate)
    for x,y in ((450,603),(556,579),(450,477),(556,477)):
        fastener(x,y)
    screws([(465,598),(524,585),(465,509),(556,516)],2.8)
    box(474,574,6,20,20,4,shroud,1); box(474,574,6.8,17,17,2,caps,1); say(474,557.6,'OXY\nTEST',2.6)
    paddle(538,547,0,1,24); legend((534,567,'ANTI-FOG',2.7),(534,561,'HOT',2.3),(521,547,'NORM',2.2),(538,533,'COLD',2.3))
    mark(456,514,456,519,.8); mark(456,519,484,519,.8); mark(520,519,552,519,.8); mark(552,519,552,514,.8); say(502,519,'ANTI-ICE',2.8)
    paddle(474,489,0,1,20); paddle(506,489,0,1,20); tog(537,488,1)
    legend((474,508,'WINDSHIELD',2.2),(506,509,'PITOT\nHEAT',2.2),(537,509,'ENG\nHEAT',2.2),(537,500,'ON',2.1),(523,488,'OFF',2.1),(537,475,'TEST',2.2),(474,475,'OFF',2.2),(506,475,'OFF',2.2))
with desk(1): # Air conditioning.
    board(M,O,392,468)
    tog(482,449,1); tog(535,449,1)
    legend((468,460,'AUTO',2.2),(468,450,'MAN',2.2),(468,441,'OFF',2.2),(520,460,'MAX',2.2),(520,450,'NORM',2.2),(520,441,'MIN',2.2),(454,432,'AIR\nCOND',2.6))
    pointer(486,414,4,11); legend((471,399,'COLD',2.4),(501,399,'HOT',2.4))
    lobed(535,413,0,9.2,None,()); legend((535,430,'BOTH',2.4),(516,416,'L\nENG',2.2),(554,416,'R\nENG',2.2),(535,397.6,'OFF',2.3))
    for a,b in ((460,442),(424,400)):
        mark(456,a,459,a+3,.8) if a < 430 else mark(459,a,456,a-4,.8); mark(456,a-4 if a > 430 else a,456,b,.8)
with desk(1): # Lights inside.
    board(M,O,209,392,[(-54,83),(54,83),(-54,16),(54,16),(-54,-83),(54,-83)])
    screws([(509,385),(454,293),(553,285),(505,216)],2.8)
    pointer(479,368,40,11); say(476,388,'CONSOLE',2.7); legend((463,353,'OFF',2.3),(494,353,'BRT',2.3))
    pointer(535,368,8,11); say(535,388,'INST PNL',2.7); legend((519,353,'OFF',2.3),(551,353,'BRT',2.3))
    tog(462,319,-1); legend((462,338,'LT\nTEST',2.5),(462,331,'ON',2.1),(462,305,'OFF',2.2))
    lobed(509,322,60); say(505,342,'UFC',2.6)
    tog(546,319,-1); legend((546,338,'STBY\nCOMP',2.4),(546,331,'ON',2.1),(546,305,'OFF',2.2))
    lobed(480,281,60); say(476,300,'CHART LT',2.6)
    tog(531,280,1,0,17,'NVG'); legend((531,300,'DISPLAY',2.6),(531,293.6,'DAY',2.3),(531,266,'NIGHT',2.3))
    lobed(482,237,40,9.6,None,((-140,'OFF'),(130,'BRT'))); say(476,256,'WARNING\nCAUTION',2.4); say(482,218,'RESET',2.4)
    lobed(531,237,60,9.6,'FLOOD'); say(531,256,'STORM\nFLOOD',2.4)
    down_(447,346,'INTERIOR',2.7,6.6); down_(447,268,'LT',2.7,6.6)
with desk(1):
    board(M,O,139,209); board(M,O,28,139); board(M,O,-124,28)
# Utility light on its clip.
with local(545,18,up(545)), local(0,0,0,-.25,'X'), local(0,0,0,.2,'Y'):
    loft([oval(0,0,z,r,r,36) for z,r in ((2,17),(10,17),(12,20),(64,20),(66,18.4),(74,18.4),(76,21),(96,21),(99,18))],caps)
    turned(0,0,[(20.3,26),(20.3,48)],white,36)
    for i in range(4):
        with local(0,0,30+i*5,-tau/4-.5):
            box(20.4,0,1,1,26-i*3,1.4,shroud)
    disk(0,0,99.4,15,1,clear,30)
bellows([(552,-6,up(552)+6),(556,-46,up(556)+30),(548,-100,up(548)+14),(556,-150,up(556)+10)],9,caps,6)

# --- Placard, canopy lever and the lock tube on the right sill -----------------------------------------------------
x, z = sill(355)
with local(x-9,355,z-19), local(0,0,0,.095), local(0,0,0,-radians(62),'Y'), local(0,0,0,-tau/4):
    loft([[(u*k,v*q,d) for u,v in [(-112,-23),(112,-25),(115,-18),(115,16),(108,22),(-106,20),(-114,12)]] for d,k,q in ((-9,1,1),(-1,1,1),(1,.99,.96))],shell,False)
    box(-8,1,2,184,36,1.4,maroon,2)
    say(-8,10,'CAUTION   DO   NOT   OPERATE   ABOVE   60   KNOTS',4.2,2.2)
    say(-58,0,'CANOPY   CONTROL',4.2,2.2)
    for u,word,v in ((-6,'LOCKED',0),(28,'DN',0),(52,'HOLD',-12),(76,'UP',0)):
        say(u,v,word,3.6,2.2)
    stroke(-6,-6,76,-6,2.2,.8,ink)
    for u in (-6,28,52,76):
        disk(u,-6,2.3,1.5,.2,ink,12)
tube(arc_([(470,452,-556),(474,424,-556),(482,384,-560),(494,344,-572),(506,316,-584)],6),7.4,steel,18)
loft([oval(469,456,-556+d,r,r,30) for d,r in [(-13*cos(i*tau/16),13*sin(i*tau/16)+.05) for i in range(9)]],nickel)
rod((506,330,-592),(506,296,-592),17,casting,28); rod((506,336,-592),(506,330,-592),11,nickel,6)
lock = [(505,300,-600),(506,243,-600),(513,112,-600),(530,-59,-601),(548,-240,-602),(560,BACK,-604),(564,HIND,-605)]
tube(lock,9.4,worn,18)
# It ends in a socket on the bulkhead.
rod((564,HIND+3,-605),(564,HIND-4,-605),24,casting,28); rod((563.4,HIND+16,-604.8),(564,HIND+2,-605),13,casting,28)
for i in range(4):
    rivet((564+18*cos(i*tau/4+.8),HIND+3,-605+18*sin(i*tau/4+.8)),(0,1,0),3,nickel)
dice = Random(3)
for a,b in zip(lock,lock[1:]): # Chipped all along.
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    for i in range(int((b-a).length/5)):
        p = a.lerp(b,dice.random())
        for turn in (dice.uniform(1.2,4.2),):
            out = Vector((0,cos(0),0)).cross(d)
            u = d.orthogonal().normalized(); v = d.cross(u)
            n = u*cos(turn)+v*sin(turn)
            side_ = d.cross(n)
            w, l = dice.uniform(1,3), dice.uniform(2,8)
            first = len(vertices)
            pts = [p+n*9.62-d*l-side_*w*.4,p+n*9.62+d*l*.6-side_*w,p+n*9.62+d*l+side_*w*.5,p+n*9.62-d*l*.7+side_*w]
            if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(n) < 0:
                pts = pts[::-1]
            vertices.extend(pts)
            face(range(first,first+4),primer if dice.random() < .7 else casting)
for f in (232,-40):
    with local(506+(243-f)*.085,f,-600):
        box(8,0,12,32,16,24,casting,2)

# --- Red guards and small switches along the left wall -----------------------------------------------------------------
def shutter(x, f, z, word):
    """Red guard that hangs on the wall over its switch."""
    with local(x,f,z), local(0,0,0,tau/4), local(0,0,0,radians(66),'X'):
        box(0,0,-2,34,62,8,cheek,2)
        side = [(-26,0),(26,0),(26,10),(14,19),(-14,21),(-26,15)]
        loft([[(u,v,d) for v,d in side] for u in (-11,11)],red,False)
        with local(0,0,21.2,-tau/4):
            say(0,0,word,7,.2)
        rod((-14,25,4),(14,25,4),3,steel,12)


shutter(-520,407,-622,'VMAX')
shutter(-541,212,-622,'')
for x,f,words_ in ((-579,317,('ON','OFF','NCTR ENABLE')),(-579,148,('UPPER','LOWER','IFF ANT SEL'))):
    with desk(-1):
        slab([(x-13,f-30),(x+13,f-30),(x+13,f+30),(x-13,f+30)],plate,5,4)
        with local(0,0,2):
            paddle(x,f-4,0,-.6,24)
            say(x,f+14,words_[0],2.2); say(x,f-19,words_[1],2.2)
            with local(x+9,f,0,tau/4):
                say(0,0,words_[2],2.2)
        small(x,f+25,2.4,5); small(x,f-25,2.4,5)
with local(-560,16,-650), local(0,0,0,tau/4), local(0,0,0,radians(74),'X'):
    hazard(0,0,60,44,0,14); box(0,4,1.4,40,16,.8,safety); say(0,4,'BATTERY\nDISCONNECT',3.6,1.6,shroud)
    box(18,-30,14,16,30,14,red,2)

# --- Throttles -------------------------------------------------------------------------------------------------------------
HUB = (355.6,-1021.7) # Middle of the arch.


def arch(f, lift=0):
    """Height of the arch over the brushes."""
    return HUB[1]+sqrt((335.6+lift)**2-(f-HUB[0])**2)


ALONG = [214+i*13.4 for i in range(17)]


def rail_(a, b, lift, coat, foot=None):
    """Curved strip from one side to the other, with its flanks."""
    foot = up(a)-4 if foot is None else foot
    loft([[(a,f,foot),(b,f,foot),(b,f,arch(f,lift)-1.2),(b-1.2,f,arch(f,lift)),(a+1.2,f,arch(f,lift)),(a,f,arch(f,lift)-1.2)][::-1] for f in ALONG],coat,False)


def on_arch(x, f, lift=0):
    slope_ = -(f-HUB[0])/sqrt((335.6+lift)**2-(f-HUB[0])**2)
    return local(x,f,arch(f,lift),atan(slope_),'X')


rail_(-437,-421,2,casting)
rail_(-395,-364,2,casting)
rail_(-338.6,-311,8,casting)
for a,b in ((-421,-395),(-364,-338.6)):
    rail_(a,b,-9,shroud)
    dice = Random(int(-a))
    m = (a+b)/2
    for i in range(330): # Bristles that meet over the slot.
        f = 216+i*.642
        for side_ in (-1,1):
            e = a if side_ < 0 else b
            z = arch(f,0)
            t = dice.uniform(-1.4,1.4)
            first = len(vertices)
            p, q = Vector((e,f,z-5+dice.uniform(-1,1))), Vector((m+dice.uniform(-2,2),f+t,z-1.6+dice.uniform(-1.6,1.6)))
            vertices.extend((p-Vector((0,.42,0)),p+Vector((0,.42,0)),q+Vector((0,.3,0)),q-Vector((0,.3,0))))
            ids = (first,first+1,first+2,first+3)
            n = (vertices[first+1]-vertices[first]).cross(vertices[first+2]-vertices[first])
            face(ids if n.z > 0 else ids[::-1],brush)
for f,word in ((233,'OFF'),(270,'IDLE'),(350,'MIL'),(405,'MAX')):
    with on_arch(-379.5,f,2):
        say(0,0,word,3.8,.3)
for f in (246,372):
    with on_arch(-379.5,f,2):
        box(0,0,.7,30.4,1,.6,shroud)
with on_arch(-429,262,2):
    box(0,0,.6,12,84,1,caps,1)
    with local(0,0,.7,tau/4):
        say(0,0,'FLAPS  UP  DOWN',3.4,.2)
with on_arch(-324.8,300,8):
    box(0,0,.6,20,96,1,caps,1)
    with local(0,0,.7,tau/4):
        say(4,3.6,'FRICTION LEVER',3.5,.2); say(8,-4,'INCREASE',3.5,.2)
        stroke(-34,-4,-14,-4,.3,.9,ink); stroke(-19,-1,-14,-4,.3,.9,ink); stroke(-19,-7,-14,-4,.3,.9,ink)
with on_arch(-324.8,229,8):
    box(0,0,.6,21,20,1,caps,1); say(0,0,'RUD\nADJ',3.6,.8)
rod((-311,300,-722),(-303,300,-722),9,caps,24)
with desk(-1):
    for x,y in ((-304,408),(-303,276),(-316,227)):
        turned(x,y,[(7,3),(7,4),(5.4,4.4)],steel,24); small(x,y,4.4,3.6)

PIVOT = (320,-870)
body = [(p.x,p.y) for p in bent([Vector((*p,0)) for p in [(-44,-40),(-45,2),(-36,30),(-14,44),(14,45),(34,36),(46,14),(46,-8),(38,-34),(18,-66),(-14,-72),(-38,-60),(-44,-40)]],13,4)[1:]]
for name,slot,a,b in (('L',-408,-446,-391),('R',-351.4,-388.6,-296)):
    with part('Throttle '+name,slot,*PIVOT), local(-slot,-PIVOT[0],-PIVOT[1]):
        tube([(slot,320,-790),(slot,320,-690),(slot+((a+b)/2-slot)*.4,322,-640)],6.5,rim,14)
        middle = 332
        rows = []
        for x,k in ((a,.80),(a+1.6,.9),(a+4.6,.965),(a+9,1),(b-7,1.02),(b-3,1),(b-1,.965),(b,.90)):
            rows.append([(x,middle+u*k,-580+v*k) for u,v in body][::-1])
        loft(rows,casting)
        # Seam of the two halves.
        for x in ((a+b)/2+4,):
            loft([[(x+d,middle+u*1.021,-580+v*1.021) for u,v in body][::-1] for d in (-.5,.5)],caps,False)
        if name == 'L':
            with local(a,middle+6,-576,-tau/4,'Y'): # Milled wheel of the antenna.
                star = [(25*(1-.05*(i%2)),i*tau/72) for i in range(72)]
                loft([[(q*k*cos(t),q*k*sin(t),z) for q,t in star] for z,k in ((-8,1),(5,1),(7,.93))],nickel,False)
                disk(0,0,7.6,15,1,casting,30)
        else:
            with local(b,middle,-580,tau/4,'Y'): # Under the thumb: x runs down, y forward.
                turned(4,8,[(26,0),(26,2),(23,3.4),(20,3)],rim,40)
                turned(-10,12,[(13,0),(13,6),(11,8),(8,7)],steel,30)
                loft([oval(-10,12,z,r,r,24) for z,r in ((2,6),(12,6.4),(14,10.4),(24,10),(26,8.6))],nickel)
                for i in range(20):
                    with local(-10,12,0,i*tau/20):
                        box(10,0,23,1.8,1.4,8,steel)
                turned(17,0,[(12,0),(12,7),(10,8)],nickel,6)
                loft([oval(17,0,z,r,r,24) for z,r in ((4,5),(16,5.4),(17,9.4),(24,9.4),(28,7),(30,3))],nickel)
                with local(38,-10,0), local(0,0,0,.3,'X'):
                    loft([oval(0,0,z,q,r,24,.8) for z,q,r in ((0,8,6),(12,8,6),(20,6,9),(27,5,10),(29,3.4,8))],caps)
                loft([oval(52,-22,z,r,r,20) for z,r in ((-4,7),(8,7),(9,9),(16,8.4),(18,6))],nickel)
                small(-34,-8,2.6,0); small(24,26,2.6,0)

# --- Centre stick ----------------------------------------------------------------------------------------------------------------
# Bracket in the notch of the seat pan: a flat shoe with two webs.
loft([[(u,y,z) for u,y in [(-88,362),(88,362),(98,446),(-98,446)]] for z in (-836,-826)],shell,False)
for s in (-1,1):
    web = [(s*22,366,-826),(s*86,372,-826),(s*20,424,-770)]
    loft([[(x,y+d,z) for x,y,z in (web if s > 0 else web[::-1])][::-1] for d in (0,7)],shell,False)
rod((-26,428,-806),(26,428,-806),23,shell,30)
rod((-31,428,-806),(31,428,-806),12,steel,24)
with part('Stick',0,428,-806), local(0,-428,806):
    rod((0,428,-806),(0,434,-734),18.6,shell,32)
    with local(0,436,-694), local(0,0,0,-.08,'X'):
        box(0,0,-36,74,60,9,shell,4)
        box(0,1,34,64,52,66,shell,4)
        box(0,0,40,72,60,9,shell,4)
        box(-37.5,2,20,3,40,42,safety,1)
        for x in (-29,29):
            for y in (-23,23):
                small(x,y,2.6,40)
        chipped([(-36,-30,40),(36,-30,40),(36,30,40)],77,.6)
        turned(0,2,[(30,40),(30,47),(27,49)],nickel,40)
        turned(0,2,[(31,49),(31.6,52),(31,58),(27,59)],steel,40)
    with local(0,444,-642), local(0,0,0,-.20,'X'), local(0,0,0,.05):
        # Grip: a flared foot for the hand, a waist, and a head wider on the left.
        neck = [(0,0,0,29,30),(5,0,0,31,33),(11,0,-1,30,33),(20,0,-3,25,29),(33,-1,-2,21,26),(52,-1,1,19.4,25),(72,-1,4,19.4,24.4),(90,-1,7,20.4,25),(106,-2,10,23,26),(118,-4,13,29,27),(127,-6,15,34,27)]
        loft([oval(x,y,z,p,q,48,.76) for z,x,y,p,q in neck],grip)
        for i in range(4):
            rod((-12,24+i*1.6,34+i*17),(12,24+i*1.6,34+i*17),4.2,grip,14)
        with local(0,35,116,.2,'X'):
            loft([oval(0,0,z,p,q,20,.8) for z,p,q in ((-16,5,4),(-8,6,6.4),(6,6,7),(15,5.4,4.4))],red)
        with local(-28,18,22,.5,'Z'):
            box(0,0,6,18,8,5,red,2)
        rod((0,27,8),(0,50,2),4,steel,14)
        with local(-6,-4,140,radians(58),'X'):
            outline_ = [(p.x,p.y) for p in bent([Vector((*p,0)) for p in [(-52,-4),(-46,16),(-20,26),(22,28),(44,18),(50,-4),(40,-24),(10,-30),(-30,-26),(-48,-18),(-52,-4)]],15,5)[1:]]
            loft([[(u*k,v*k,z) for u,v in outline_] for z,k in ((-30,.52),(-20,.80),(-10,.95),(-2,1),(3,1),(6,.96),(7.4,.88))],grip)
            loft([[(u*.84,v*.80,z) for u,v in outline_] for z in (6.4,7.8)],caps,False)
            # Weapon release on the left.
            turned(-32,-2,[(10,7.6),(10,10),(8.4,11)],steel,30)
            loft([oval(-32,-2,z,r,r,30) for z,r in ((7,7.8),(12.6,7.8),(14,6.8),(14.6,4))],red)
            # Castle switch.
            turned(-4,-4,[(13,7.6),(13,9.4),(11,10)],rim,32)
            for i in range(4):
                with local(-4,-4,0,i*tau/4):
                    loft([[(u*k+7.4,v*k,z) for u,v in [(-5,-3.6),(5,-5),(5,5),(-5,3.6)]] for z,k in ((9,1),(19,1),(20.4,.8))],nickel,False)
            loft([oval(-4,-4,z,r,r,24) for z,r in ((9,5),(24,5),(26,3.6))],nickel)
            # Trim hat: rings that step up to a small dome.
            turned(27,0,[(17.6,7.6),(17.4,9.4),(15.6,10.4)],caps,40)
            for i,r in enumerate((14.8,13.2,11.4,9.4,7.2,4.8,2.6)):
                loft([oval(27,0,z,q,q,40) for z,q in ((9+i*1.6,r),(10.3+i*1.6,r),(10.9+i*1.6,r-.6))],nickel)
            for u,v,word in ((27,20,'NOSE DN'),(27,-20,'NOSE UP')):
                say(u,v,word,2.2,8)
        # Thumb lever on the left side.
        with local(-20,2,92), local(0,0,0,-1.1,'Y'):
            loft([oval(0,0,z,r,r,28) for z,r in ((-4,11),(8,10),(10,8))],grip)
            for i in range(7):
                with local(0,-9+i*3,0):
                    box(0,0,20+(i%2)*1.2,15,3,12,nickel)

# --- Rails of the seat with their levers, and the yellow handles ------------------------------------------------------------------
for s in (-1,1):
    box(s*259,90,-752,36,700,70,rail,3)
    box(s*252,90,-750.6,3,690,2,steel)
    for i in range(9):
        rivet((s*268,430-i*84,-752),(0,0,1),3.2,casting)
with local(-259,0,-752):
    box(0,262,12,27,104,14,rail,3); box(0,276,13,24,44,1.6,caps,1)
    with local(0,276,13.2,tau/4):
        say(0,0,'EJECTION\nCONTROLS\nARMED',4.6,.2)
    box(0,196,16,22,30,18,casting,3); rod((-13,206,8),(13,206,8),5,steel,16)
    box(-3,96,1,8,120,1.4,shroud,2)
    with local(9,96,.4,tau/4):
        box(0,0,.8,190,10,.8,blue,1)
        say(-76,0,'UNLOCKED',4,1); say(0,0,'SHOULDER HARNESS',4.6,1); say(76,0,'LOCKED',4,1)
    rod((-3,126,2),(-3,122,20),3,nickel,12)
    loft([oval(-3,121,20+d,r,r,28) for d,r in [(-11*cos(i*tau/16),11*sin(i*tau/16)+.05) for i in range(9)]],caps)
    box(0,-40,3,24,74,2,green,2); box(0,-40,3.6,10,60,2,shroud,3)
with local(262,186,-752,-tau/4):
    box(0,0,3,146,24,3,copper,2)
    for u in (-58,0,58):
        box(u,0,26,18,20,24,copper,3)
    box(0,0,38,138,21,14,white,3)
    with local(0,0,38.1):
        hazard(0,0,134,20,0,17)
        box(0,0,1.2,112,9.6,.6,white)
        say(0,0,'EMERGENCY MANUAL CHUTE',6,1.4,shroud)
with local(262,82,-752):
    box(0,0,8,20,46,8,rail,3); disk(0,12,9.4,5,2,casting,20); disk(0,-12,9.4,5,2,casting,20)

for s in (-1,1):
    high = [(296,-772),(314,-757),(350,-726),(392,-688),(424,-662),(450,-652),(468,-660),(477,-684),(478,-772)]
    low = [(312,-774),(326,-766),(360,-738),(400,-701),(430,-677),(449,-668),(456,-672),(461,-690),(461,-772)]
    a_, b_ = bent([Vector((0,*p)) for p in high],18,5), bent([Vector((0,*p)) for p in low],14,5)
    with local(s*262,0,0):
        rows = []
        for a,b in zip(a_,b_):
            m = lambda k,x: Vector((x,a.y+(b.y-a.y)*k,a.z+(b.z-a.z)*k))
            rows.append([m(0,-9),m(0,9),m(.16,11),m(.9,11),m(1,9),m(1,-9),m(.9,-11),m(.16,-11)][::-1])
        loft(rows,safety)
        chipped([p+Vector((-s*10.6,0,.4)) for p in a_],91+s,.7,1)
        chipped([p+Vector((s*10.6,0,.4)) for p in a_],93+s,.5,1)
        # Black web with the words, seen from the seat, and bars at its ends.
        for x in (-8,8):
            first = len(vertices)
            vertices.extend(tray_kit.frame @ Vector((x,p.y,p.z)) for p in b_)
            ids = range(first,first+len(b_))
            n = (vertices[first+3]-vertices[first]).cross(vertices[first+len(b_)-4]-vertices[first])
            face(ids if (n.x < 0) == (x < 0) else list(ids)[::-1],caps)
        p, q = Vector((0,352,-742)), Vector((0,428,-684))
        slant = atan((q.z-p.z)/(q.y-p.y))
        with local(-s*8.2,392,-714,-s*tau/4), local(0,0,0,tau/4,'X'), local(0,0,0,-s*slant):
            say(0,0,'PULL TO EJECT',9,.3,safety)

build('Strike side consoles', str(Path(__file__).with_suffix('.glb')), 'Strike', lit=True)

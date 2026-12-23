"""A-10C side consoles: two columns of panels on each side, a front bay that leans toward the pilot
and a level deck behind it, the throttles, the centre stick, the handles of the seat and the
camera box on the left wall.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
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

for coat,rgb in [(shell,'7d858d'),(rail,'33302e'),(rim,'625f5b'),(plate,'484340'),(ivory,'b4bec4'),(grip,'403e3c'),(rubber,'2f2d2c'),(red,'b03a22'),(nickel,'b3b2ad'),(safety,'cf940c'),(ink,'e4e2d8')]:
    recolor(coat,rgb)
steel = paint('Machined edges', '9b9a95', .5, .4)
dial_ = paint('Instrument dial', '2b3137', .0, .74)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .95, .02)
throat = paint('Switch boots', '4a4643', .05, .7)
white = paint('White keys', 'b9b7af', .05, .5)
card_ = paint('Channel card', 'd8dbd6', .0, .8)
engraving = paint('Engraving', 'cfcdbf', .0, .6)
cheek = paint('Side panels', '757b82', .15, .6)
orange = paint('Orange keys', 'c8501f', .05, .55)
caps = paint('Legend caps', '2d2d2d', .0, .5)
maroon = paint('Maroon', '624c50', .1, .5)
pink = paint('Ladder tag', '9b6a6e', .05, .6)
cream = paint('Cream keys', 'c4c0a4', .02, .6)
tan = paint('Tan grips', 'a07a4d', .05, .6)
alloy = paint('Brushed steel', 'b9bdc0', .45, .42)
lens = paint('Lamp glass', '1f5a34', .0, .25)
blue = paint('Camera lens', '26365c', .0, .2)
beacon = paint('Camera light', '46d27a', .0, .3, .6)
green = paint('Oxygen green', '2f8f3e', .05, .5)
knurl = paint('Molded grip', '232221', .05, .7)

W = 146 # Of a panel.
FRONT, TOP, LONG, SLOPE = 759, -568, 220, radians(24.5)
DECK = TOP-LONG*sin(SLOPE)
CREASE = FRONT-LONG*cos(SLOPE)
INNER, OUTER, BACK = 248, 545, -470
AT = (322,471) # Middle of each column.


@contextmanager
def bay(s, column, down, h):
    """A panel of the front bay, `down` from its front edge along the slope."""
    with local(s*AT[column],FRONT,TOP), local(0,0,0,SLOPE,'X'), local(0,-down-h/2,0):
        yield


@contextmanager
def deck(s, column, near, h):
    """A panel of the level part, from `near` toward the seat."""
    with local(s*AT[column],near-h/2,DECK):
        yield


@contextmanager
def scaled(k):
    before = tray_kit.frame
    tray_kit.frame = before @ Matrix.Scale(k,4)
    yield
    tray_kit.frame = before


def board(h, holds=None):
    panel_(0,0,W-1.4,h-1.4,1.6,holds,(6.5,6))


def capsule(a, b, z, n=9):
    """Slot with round ends."""
    return [(a*cos(i*tau/2/(n-1)),b-a+a*sin(i*tau/2/(n-1)),z) for i in range(n)]+[(-a*cos(i*tau/2/(n-1)),a-b-a*sin(i*tau/2/(n-1)),z) for i in range(n)]


def flip(x, y, lean=1, live=None, long=17, tip=None):
    """Switch in a slot with an orange cheek on one side of the lever and a white end."""
    with local(x,y,3):
        loft([capsule(5.4,9.4,0),capsule(5.4,9.4,.8)],rim,False)
        loft([capsule(4.6,8.6,0),capsule(4.6,8.6,1)],shroud,False)
        box(0,-lean*3.4,1.5,6.6,4.6,1.4,orange,1)
        box(0,-lean*6.8,1.7,5.4,1.8,1.4,white,.6)
        def lever_():
            coat = nickel if tip is None else tip
            loft([oval(0,0,h,r,r,14) for h,r in ((-2,1.7),(long*.5,1.9),(long*.74,2.5),(long,3),(long+1.6,2.6),(long+2.6,1.3))],coat)
        if live:
            with part('Switch '+live,0,0,1.6):
                lever_()
        else:
            with local(0,0,1.6,-lean*.36,'X'):
                lever_()


def dimmer(x, y, r=11.5, live=None):
    """Pale knob on a wide thin skirt."""
    disk(x,y,3.8,r*1.52,1,rubber,40)
    def body():
        loft([oval(0,0,z,q,q,44) for z,q in ((0,r*1.44),(1.6,r*1.44),(2.4,r*1.36))],ivory)
        star = [(r*(1-.035*(i%2)),i*tau/56) for i in range(56)][::-1]
        loft([[(q*k*sin(a),q*k*cos(a),z) for q,a in star] for z,k in ((2,1),(12,1),(12.6,.96))],ivory)
        loft([oval(0,0,z,q,q,36) for z,q in ((12,r*.9),(13.4,r*.86),(14,r*.6))],ivory)
        stroke(0,r*1.06,0,r*1.36,2.8,1.2,shroud)
    if live:
        with part('Switch '+live,x,y,4):
            body()
    else:
        with local(x,y,4,.4):
            body()


def pointer(x, y, angle=0, r=16, live=None, z=3, h=15, coat=None):
    """Round skirt with a raised wedge that points at its place."""
    coat = ivory if coat is None else coat
    disk(x,y,z+.8,r+1,1,rubber,40)
    def body():
        loft([oval(0,0,d,q,q,44) for d,q in ((0,r),(h*.2,r),(h*.34,r*.93),(h*.4,r*.8))],coat)
        a, b = r*.33, r*.45
        base = [(-a,-r*.94),(a,-r*.94),(b,r*.3),(a*.6,r*1.02),(-a*.6,r*1.02),(-b,r*.3)]
        loft([[(u*k,v*q,d) for u,v in base] for d,k,q in ((h*.3,1.06,1),(h*.9,.92,.97),(h,.74,.9))],coat,False)
        stroke(0,r*.1,0,r*.9,h+.2,1.2,shroud if coat == ivory else ink)
    if live:
        with part('Switch '+live,x,y,z+.8):
            body()
    else:
        with local(x,y,z+.8,-radians(angle)):
            body()


def bar_knob(x, y, angle=0, r=10, words=(), size=2.7):
    """Dark knob with a flat bar and a white line, on its printed skirt."""
    for degrees,word in words:
        a = radians(degrees)
        say(x+sin(a)*(r+4.4+len(word)*.9),y+cos(a)*(r+4.8),word,size)
    turned(x,y,[(r+1.6,3),(r+1.4,4.2),(r,4.6),(0,4.6)],caps,36)
    with local(x,y,4,-radians(angle)):
        loft([oval(0,0,z,q,q,32) for z,q in ((0,r*.92),(5,r*.9),(5.6,r*.8))],rubber)
        box(0,0,15,r*.72,r*1.75,11,rubber,1.4)
        stroke(0,0,0,r*.84,15.2,1.1,ink)


def drum(x, y, w, h, word, size=8, coat=None, letters_=None):
    """Window with digits on their rollers, in a pale frame."""
    box(x,y,3.9,w+3.4,h+3.4,1.6,cheek if coat is None else coat,2)
    box(x,y,4.2,w,h,1.4,shroud,1)
    say(x,y,word,size*.8,4.5,ink if letters_ is None else letters_)


def push(x, y, r=5.6, ring_=True):
    """Round black button in a pale ring."""
    turned(x,y,[(r+2.4,3),(r+2.2,4.4),(r+1,4.8),(r,3.4)],steel if ring_ else rubber,30)
    disk(x,y,3.3,r+.2,.4,shroud,30)
    loft([oval(x,y,z,q,q,28) for z,q in ((3,r*.8),(5.6,r*.8),(6.2,r*.66))],rubber)


def frame_(points, w=.7):
    for a,b in zip(points,points[1:]):
        mark(*a,*b,w)


def hoops(x, y, w=13, across=True):
    """Two curved guards at the sides of a switch."""
    for i in (-1,1):
        with local(x+(i*w/2 if across else 0),y+(0 if across else i*w/2),3,0 if across else tau/4):
            loft([[(d,8*cos(a),11*sin(a)) for a in [tau/2*j/14 for j in range(15)]] for d in (-1.1,1.1)],rubber,False)


def blank(h):
    board(h)
    small(0,0,2.2)


# --- Structure: the sheets under the panels, their light edges and the sides of the seat well -------------
def section(x, lift=0):
    """Edge of the console at a distance from the middle, from the nose to the back."""
    return [Vector((x,FRONT+4,TOP+4*sin(SLOPE)+lift)),Vector((x,CREASE,DECK+lift)),Vector((x,BACK,DECK+lift))]


def slats(s, near, far, coat, away=False):
    first = len(vertices)
    vertices.extend(near+far)
    n = len(near)
    for i in range(n-1):
        ids = (first+i,first+i+1,first+n+i+1,first+n+i)
        face(ids if (s < 0) != away else ids[::-1],coat)


for s in (-1,1):
    slats(s,section(s*(OUTER+6),-2.4),section(s*(INNER-4),-2.4),cheek)
    # Rolled inner edge and the light side that falls to the floor.
    tube(bent([p+Vector((s*-3,0,-2)) for p in section(s*INNER)],16),3.6,shell,10)
    side = [p+Vector((-s*5,0,-3)) for p in section(s*INNER)]
    slats(s,side,[Vector((s*(INNER-6),p.y,-935)) for p in side],shell)
    sheet([(s*(INNER-6),FRONT+4,TOP+4),(s*(OUTER+6),FRONT+4,TOP+4),(s*(OUTER+6),FRONT+3,-935),(s*(INNER-6),FRONT+3,-935)],shroud,3)
    # Seam between the two columns, and the light strips where a bay meets the deck.
    middle = s*(AT[0]+AT[1])/2
    for x in (middle,):
        tube(bent([p+Vector((0,0,1)) for p in section(x)],10),1.7,shell,8)
    rod((s*INNER,CREASE,DECK+.6),(s*OUTER,CREASE,DECK+.6),2.4,shell,10)
    # Bolted doubler, a rubbed plate and its screws on the side.
    for y,z in [(735,-620),(735,-700),(735,-800),(640,-655),(560,-690),(560,-800),(430,-700),(300,-700),(640,-860)]:
        with local(s*(INNER-6.4),y,z,-s*tau/4,'Y'):
            small(0,0,3.4,0)
    with local(s*(INNER-6.4),668,-742,-s*tau/4,'Y'):
        loft([[(u,v,d) for u,v in [(-70,-58),(-62,-66),(62,-66),(70,-58),(70,58),(62,66),(-62,66),(-70,58)]] for d in (-1,1.6)],rail,False)
    # Scale of the pedals beside the well.
    with local(s*(INNER-13),716,-690), local(0,0,0,-s*radians(62),'Y'), local(0,0,0,0 if s > 0 else 0):
        box(0,0,1.4,22,124,2,cheek,2)
        for i in range(11):
            stroke(-7,50-i*10,-1,50-i*10,1.7,.9,shroud)
            say(5,50-i*10,str(11-i),5.4,1.7,shroud)

    # Bright strip along the wall, in lengths.
    for a,b in ((470,BACK),) if s < 0 else ((520,318),(118,BACK)):
        with local(s*(OUTER+13),(a+b)/2,DECK+9), local(0,0,0,-s*.42,'Y'):
            loft([[(u,v,d) for u,v in [(-15,-(a-b)/2),(15,-(a-b)/2),(15,(a-b)/2),(-15,(a-b)/2)]] for d in (-2,1.4)],alloy,False)
            for i in range(int((a-b)/86)+1):
                small(2,(a-b)/2-18-i*86,3.4,1.2)
    slats(s,[Vector((s*(OUTER+4),y,DECK-2)) for y in (FRONT,BACK)],[Vector((s*(OUTER+30),y,DECK+16)) for y in (FRONT,BACK)],shroud,True)

# The sides of the seat pan, with a groove and holes.
for s in (-1,1):
    x = s*224
    box(x,40,DECK-1,33,760,58,rail,2)
    box(x,40,DECK+2,28,752,3.4,alloy,2)
    stroke(x+s*9,-330,x+s*9,414,DECK+2.3,3,shroud)
    for y in (-300,-160,-20,110 if s < 0 else 60):
        disk(x-s*7,y,DECK+2.4,3.4,.6,shroud,16)

# --- Yellow handles of the seat ---------------------------------------------------------------------------
def outline(points, r):
    pts = [Vector((*p,0)) for p in points]
    return [(p.x,p.y) for p in bent([pts[0]]+pts[1:]+[pts[0]],r,6)[1:-1]]


for s in (-1,1):
    high = [(338,-664),(352,-640),(386,-607),(430,-577),(478,-556),(516,-549),(538,-560),(548,-590),(552,-664)]
    inner = [(360,-664),(372,-636),(400,-608),(440,-584),(482,-568),(512,-565),(524,-572),(531,-594),(534,-664)]
    path_ = bent([Vector((0,*p)) for p in high],20,6), bent([Vector((0,*p)) for p in inner],16,6)
    with local(s*224,0,0):
        # The band: a wide yellow face with round shoulders.
        n = len(path_[0])
        rows = []
        for i in range(n):
            a, b = path_[0][i], path_[1][i]
            m = lambda k,x: Vector((x,a.y+(b.y-a.y)*k,a.z+(b.z-a.z)*k))
            rows.append([m(.0,-9),m(.0,9),m(.2,11.4),m(.8,11.4),m(1,9),m(1,-9),m(.8,-11.4),m(.2,-11.4)][::-1])
        loft(rows,safety)
        # Black web inside, with a hem.
        web = [Vector((0,p.y,p.z)) for p in path_[1]]
        for x in (-5,5):
            first = len(vertices)
            vertices.extend(tray_kit.frame @ Vector((x,p.y,p.z)) for p in web)
            ids = range(first,first+len(web))
            face(ids if x < 0 else list(ids)[::-1],shroud)
        # Words and marks on the crown of the band.
        a, b = Vector((0,430,-577)), Vector((0,478,-556))
        with local(0,*(a.lerp(b,.62))[1:]), local(0,0,0,(b-a).to_track_quat('Y','Z').to_euler().x,'X'), local(0,0,0,-s*tau/4):
            for u in (-40,0,40):
                stroke(u-5,-7,u+5,7,.7 if abs(u) < 30 else -2.6,6.4,shroud)
            box(0,0,1,62,8.6,.6,safety)
            say(0,0,'PULL TO EJECT',5.4,1.4,shroud)
    # Fork of the rear end.
    for u in (-7,7):
        with local(s*224+u,344,-650,.5,'X'):
            box(0,0,16,5,20,26,safety,1.4)

# Left rail: lever that arms the seat, and the lock of the harness.
with local(-224,0,DECK+2):
    loft([[(u,y,z) for u,z in [(-15,0),(15,0),(15,h-3),(12,h),(-12,h),(-15,h-3)]] for y,h in ((196,8),(204,20),(292,24),(312,18),(326,8))],cheek)
    with local(0,0,24.4), local(0,0,0,.045,'X'):
        box(0,258,-1.6,24,62,1.4,shroud,2)
        with local(0,258,-1.3,tau/4):
            say(0,0,'EJECTION\nCONTROLS\nARMED',5.6,.2,ink)
    rod((-14,318,10),(14,318,10),5.4,steel,16)
    box(-2,96,1.4,9,150,2,shroud,2)
    with local(9,96,.8,tau/4):
        box(0,0,.8,158,10,.6,shroud,1)
        say(-66,0,'UNLOCKED',4,1.1)
        say(2,0,'SHOULDER HARNESS',4.8,1.1)
        say(64,0,'LOCKED',4,1.1)
    rod((-2,146,2),(-2,142,34),3,nickel,12)
    loft([oval(-2,141,z,r,r,28) for z,r in ((27,3),(29,8),(33,11.4),(39,13),(45,11.4),(49,8),(51,3))],caps)
# Right rail: the handle of the parachute in its brown grip.
with local(224,196,DECK+2,-tau/4):
    loft([[(u,v,z) for u,v in outline([(-68,-8),(68,-8),(68,8),(-68,8)],4)] for z in (0,3)],caps,False)
    for u in (-56,56):
        box(u,0,26,20,15,26,tan,3)
    box(0,0,30,134,15,13,tan,4)
    with local(0,0,30.1):
        hazard(0,0,104,13.4,0,14)
        box(0,0,1.2,88,8.4,.6,safety)
        say(0,0,'EMERGENCY MANUAL CHUTE',5,1.5,shroud)
    rod((0,-8,14),(0,-26,14),5,nickel,20)
    rod((0,-24,14),(0,-30,14),8,steel,6)

# ============================ Left, beside the seat ============================
with bay(-1,0,0,182): # Fuel.
    board(182)
    say(-32,77,'EXT TKS',3.2)
    frame_([(-49,43),(-49,39.6),(-42,39.6)]); frame_([(-22,39.6),(-15.6,39.6),(-15.6,43)])
    say(-32,39.6,'OFF')
    for x,word in ((-49,'WING'),(-15.6,'FUS')):
        say(x,71,word); flip(x,59)
    say(15,77,'SIG AMPL\nNORM',3.1); flip(15,59); say(15,46,'OVERRIDE',3.1)
    say(47,76,'LINE\nCHECK',3.1); push(47,59)
    turned(47,59,[(11.4,3.1),(10.4,3.3)],engraving,40)
    down_(66,45,'FUEL',4.2,7)
    say(-49.6,33,'TK GATE\nOPEN',3); flip(-49.6,20,-1); say(-49.6,7,'CLOSE',3)
    say(-15.6,33,'CROSS\nFEED',3); flip(-15.6,20,-1); say(-15.6,7,'OFF',3)
    pointer(18,24,28,16.5)
    for a,word,u,v in ((-143,'OFF',-1,7),(137,'BRT',37,7)):
        q = radians(a); mark(18+sin(q)*18,24+cos(q)*18,18+sin(q)*23,24+cos(q)*23); say(u,v,word,3)
    say(53,22,'RCVR\nLT',3)
    frame_([(42,30),(47,27),(60,27),(60,17),(47,17),(42,13)])
    for y,word in ((-25,'WING'),(-67,'MAIN')):
        say(-34,y+17,'BOOST PUMPS\nL — %s — R'%word,3)
        for x in (-51,-16):
            flip(x,y)
        frame_([(-51,y-12),(-51,y-15.4),(-42,y-15.4)]); frame_([(-25,y-15.4),(-16,y-15.4),(-16,y-12)])
        say(-33.5,y-15.4,'OFF',3)
        frame_([(-5,y+19),(-5,y-13),(42,y-13),(42,y+19),(39,y+19)]); frame_([(-5,y+19),(-2,y+19)])
        say(18,y+16,'FILL DISABLE\nL — %s — R'%word,3)
        for x in (6,30):
            push(x,y)
    small(-32,59,2.2); small(31,59,2.2); small(-33,-67,2.2); small(50,-67,2.2)
    # Receiver lever at the inner edge.
    box(67,-44,3.4,8,64,1.4,shroud,1)
    down_(56,-9,'CLOSE',3,4.6); down_(56,-56,'OPEN',3,4.6); say(54,-33,'RCVR',3)
    with local(67,-34,0,-.1,'X'):
        rod((0,0,0),(0,0,18),3,rim,12)
        loft([[(x*k,y*k-2,z+abs(y)*.10) for x,y,_ in oval(0,0,0,6.4,15,28,.8)] for z,k in ((14,.6),(17,.95),(21,1),(24,.9),(25,.6))],ivory)

with bay(-1,0,182,38): # Front of the throttle quadrant.
    board(38,[(66,12)])
    say(38,13,'ENG FUEL FLOW\nL    NORM    R',3)
    for x in (22,54):
        flip(x,-3)
    say(38,-15.4,'OVERRIDE',3)
with deck(-1,0,CREASE,168): # The rest of it, 211 mm in all.
    y0 = 84+38 # Distance from the front of the quadrant is measured from here.
    board(168,[(-66,-78),(66,-78)])
    say(36,y0-65,'ENG OPER\nL — IGN — R',3)
    for x in (18,53):
        bat(x,y0-83,1,long=19)
    down_(36,y0-86,'NORM',3,4.4)
    frame_([(18,y0-98),(18,y0-102),(26,y0-102)]); frame_([(46,y0-102),(53,y0-102),(53,y0-98)])
    say(36,y0-102,'MOTOR',3)
    say(29,y0-116,'APU\nSTART',3); flip(29,y0-132,1,'START'); say(29,y0-145,'OFF',3)
    # Travel of the throttles.
    say(-1,y0-108,'MAX',3.4); mark(-2,y0-114,-2,y0-168,.8)
    for y,d in ((y0-114,-1),(y0-168,1)):
        frame_([(-4.6,y+d*5),(-2,y),(.6,y+d*5)],.8)
    say(-1,y0-174,'IDLE',3.2); frame_([(5,y0-178),(-6,y0-178),(-6,y0-183),(5,y0-183)]); say(-1,y0-188,'OFF',3.2)
    push(26,y0-176,7)
    pts = [(26+13*cos(a),y0-176+13*sin(a)) for a in [tau/2*i/16 for i in range(17)]]
    frame_([(42,y0-198)]+pts+[(10,y0-198)])
    say(26,y0-193,'L/G WRN\nSILENCE',3)
    # Friction wheel.
    say(58,y0-124,'INCR',3); say(58,y0-203,'DECR',3); down_(45,y0-161,'FRICTION',2.8,4.6)
    box(61,y0-164,3.5,15,68,1.4,shroud,2)
    with local(61,y0-164,-20,tau/4,'Y'):
        for i in range(26):
            with local(0,0,0,i*tau/26):
                box(0,38,5,8.4,7,10,ivory,1.4)
        disk(0,0,4,36,8,rim,40)
    # Flap lever in its quarter circle.
    with local(-60,y0-140,0):
        for x in (-10,10):
            loft([[(x+d,34*cos(a),2+26*sin(a)) for a in [tau/2*i/18 for i in range(19)]] for d in (-1,1)],caps,False)
        loft([[(u,30*cos(a),2+22*sin(a)) for u in (-9,9)]+[(u,20*cos(a),2+12*sin(a)) for u in (9,-9)] for a in [tau/2*i/18 for i in range(19)]],rubber)
        for a,word in ((.95,'UP'),(1.45,'MVR'),(2.0,'DN')):
            with local(4.6,30*cos(a),2+22*sin(a)), local(0,0,0,a-tau/4,'X'):
                say(0,0,word,3.4,.5)
                stroke(-5,-4.6,5,-4.6,.5,.6,engraving)
        with local(-5,26*cos(1.0),2+22*sin(1.0)), local(0,0,0,1.0-tau/4,'X'):
            rod((0,0,-4),(0,0,14),2.6,nickel,10)
            loft([[(x,y,z) for x,y,_ in oval(0,0,0,9,6,24,.5)] for z in (12,13,17,18)],ivory,False)
    # Slots with their bronze edges; the arms move in them.
    for x in (-36,-12):
        box(x,y0-120,3.4,10,150,1.4,shroud,1)
        for u in (-8,8):
            box(x+u,y0-120,10,4,156,10,rail,1)
        for y in (y0-60,y0-178):
            small(x+(12 if x < -20 else -12),y,2.4)

near = CREASE-168
with deck(-1,0,near,52): # Autopilot.
    board(52)
    say(-44,17,'EAC\nARM',3); say(-46,-19,'OFF',3)
    hoops(-46,-2); flip(-46,-2,1,long=15)
    say(-18,18,'RDR ALTM\nNORM',3); bat(-18,0,-1,long=20); say(-18,-16,'DIS',3)
    say(19,17,'AUTOPILOT',3.6); frame_([(-1,12),(-1,17),(3,17)]); frame_([(36,17),(40,17),(40,12)])
    push(16,1); say(15,-15,'ENGAGE/\nDISENGAGE',2.8)
    bat(45,-4,-1,long=18); say(60,4,'PATH',2.8); say(58,-6,'ALT/HDG',2.6); say(60,-15,'ALT',2.8); say(60,17,'LASTE',3)
near -= 52


def tuner(title, digits):
    """VHF radio: drums under four pale knobs."""
    board(70)
    down_(-68+4,4,title,2.8,4.4)
    pointer(-45,4,-40,10.5,h=13)
    for a,word in ((-10,'EMER\nFM'),(28,'AM'),(62,'MAN'),(100,'PRE')):
        q = radians(a); say(-45+sin(q)*17,5+cos(q)*17,word,2.3)
    bat(-52,26,1,long=11); say(-38,28,'SQUELCH',2.4)
    say(-46,-23,'LOAD',2.6); push(-46,-15,3,False)
    box(16,20,3.8,88,14,1.4,cheek,2)
    for i,word in enumerate(digits):
        x = -14+i*20
        box(x,20,4.1,13,10.6,1.4,shroud,1)
        say(x,20,word,6,4.4)
        dimmer_(x,2)
    box(16,-22,3.9,18,12,1.4,shroud,1); say(16,-22,'1',6,4.2)
    box(16,-29.6,4,50,3,1.4,engraving,.4); say(16,-12.6,'PRESET',2.6)
    say(50,-13,'VOL',2.6); dimmer_(52,-22)


def dimmer_(x, y):
    """Small pale knob."""
    turned(x,y,[(7.6,3),(7.4,4.2),(6,4.6)],rubber,28)
    star = [(6.2*(1-.05*(i%2)),i*tau/40) for i in range(40)][::-1]
    loft([[(q*k*sin(a),q*k*cos(a),z) for q,a in star] for z,k in ((3,1),(14,.98),(14.8,.9))],ivory)


with deck(-1,0,near,70):
    tuner('VHF AM',('12','4','0','00'))
near -= 70
with deck(-1,0,near,124): # Ultra high frequency.
    board(124)
    box(-34,38,4.6,58,42,2,cheek,2)
    box(-34,38,5,53,37,1,card_,1)
    for i in range(1,7):
        stroke(-60,20.4+i*5.2,-8,20.4+i*5.2,5.3,.35,plate)
    for x in (-51,-34,-17):
        stroke(x,20,x,56,5.3,.35,plate)
    for i in range(6):
        for j,x in enumerate((-55.6,-42,-29,-14)):
            say(x,23+i*5.2,(str(12-i*2) if j == 0 else str(14-i) if j == 2 else '%d.%d00'%(238+i*9+j*20,(i*3+j)%10)),2.3,5.4,shroud)
    box(30,38,6,48,34,3,maroon,3)
    for a in (-19,19):
        for b in (-12,12):
            small(30+a,38+b,2.2,6)
    drum(30,37,18,11,'01',7.6,maroon); say(30,51,'CHAN',3.2,6.3)
    box(0,1,5,86,17,2,maroon,2); box(0,1,5.4,58,11,1,shroud,1)
    say(0,1,'251.000',7.6,5.7)
    for i in range(5):
        x = -40+i*20
        mark(x*.64,-8,x,-15,.7)
        disk(x,-22,4,8.4,1,rubber,24)
        with local(x,-22,4,-.5+i*.2):
            loft([[(a,b,z) for a,b in [(8*cos(q),8*sin(q)-1) for q in [tau/2*k/14 for k in range(15)]]] for z in (0,8)],ivory,False)
    pointer(-44,-46,-30,11,h=13); say(-62,-33,'MAIN',2.6); say(-26,-34,'BOTH',2.6); say(-24,-46,'ADF',2.6); say(-64,-46,'OFF',2.6)
    push(-10,-50,4,False); say(-10,-41,'TONE',2.6)
    dimmer_(13,-46); say(13,-35,'VOL',2.6)
    bat(29,-50,1,long=11); say(29,-38,'SQUELCH',2.4)
    pointer(52,-46,40,10,h=13); say(40,-33,'MNL',2.6); say(62,-33,'PRESET',2.6)
near -= 124
with deck(-1,0,near,70):
    tuner('VHF FM',('3','0','.0','00'))
near -= 70
with deck(-1,0,near,96): # Voice encryption.
    board(96)
    with local(-46,10,3,.12):
        box(0,0,6,26,62,6,red,2)
        box(0,0,7,16,40,1.6,shroud,1)
        with local(0,0,0,tau/4):
            say(0,0,'ZEROIZE',5,7.4)
    say(8,40,'KY-58',3.6)
    bat(-16,20,1,long=12); say(-16,34,'DELAY',2.6)
    bar_knob(14,14,-20,11,((-60,'PLAIN'),(0,'C/RAD'),(60,'C/RAD 2')),2.5)
    bar_knob(52,14,30,10,((-30,'OP'),(30,'LD'),(90,'RV')),2.5); say(52,34,'MODE',2.8)
    box(-8,-24,4,34,26,1.4,card_,1)
    for i in range(6):
        say(-19+i%3*11,-18-i//3*12,str(i+1),4.6,4.3,shroud)
    bar_knob(30,-24,-60,8); say(30,-9,'FILL',2.6)
    bat(54,-26,-1,long=12); say(54,-12,'POWER',2.6); say(54,-40,'OFF',2.6)
near -= 96
while near > BACK+60:
    h = min(92,near-BACK)
    with deck(-1,0,near,h):
        blank(h)
    near -= h

# ============================ Left, against the wall ============================
with bay(-1,1,0,100): # Foot of the emergency brake and box of the seat switch.
    slab([(-72,-49),(72,-49),(72,49),(-72,49)])
    for x,y in ((-64,-42),(0,-42),(64,-42),(64,20),(-64,30)):
        small(x,y,3)
with local(-466,686,TOP-(FRONT-686)*sin(SLOPE)/cos(SLOPE)): # The striped handle of the brake.
    with local(0,0,0,SLOPE,'X'):
        box(10,-4,20,20,34,19,cheek,2)
        with part('Switch BRAKE',0,-8,12), local(0,0,0,-.62,'X'), local(0,0,0,.10,'Y'):
            loft([[(-6,-7,z),(6,-7,z),(6,7,z),(-6,7,z)] for z in (-6,22)],cheek,False)
            box(0,0,96,13,15,76,alloy,2)
            with local(0,-7.6,58,tau/4,'X'):
                hazard(0,0,12.6,74,0,10)
                box(0,0,1.2,8.6,60,.6,safety)
                down_words = 'EMER BRAKE'
                for i,c in enumerate(down_words):
                    if c != ' ':
                        with local(0,-25+i*5.6,0,tau/4):
                            say(0,0,c,5,1.6,shroud)


def seat_box(s, title, words):
    """Small leaning box ahead of the outer column, its switch toward the pilot."""
    with local(s*438,722,-575,s*radians(-24)), local(0,0,0,tau/4-radians(20),'X'):
        loft([[(u,v,z) for u,v in [(-35,-48),(35,-48),(35,48),(-35,48)]] for z in (-60,0)],plate,False)
        box(0,0,2,64,90,3,plate,2)
        small(0,40,3.4,2); small(0,-40,3.4,2); small(-22,26,2.6,2)
        say(8,30,title,3.4,2.4); say(8,16,words[0],3.4,2.4); say(8,-24,words[1],3.4,2.4)
        for i,c in enumerate('HOLD'):
            say(-20,8-i*6.4,c,3.4,2.4)
        frame_([(-8,12),(-8,30),(-4,30)]); frame_([(20,30),(24,30),(24,22)])
        bat(8,-3,-1,long=20,z=2)


seat_box(-1,'SEAT',('UP','DOWN'))
seat_box(1,'CANOPY',('OPEN','CLOSE'))

# Camera box on the wall.
with local(-409,700,-428,radians(24)), local(0,0,0,tau/4-radians(12),'X'), local(0,0,0,radians(-6)):
    loft([[(u*k,v*q,z) for u,v in outline([(-33,-60),(33,-60),(33,60),(-33,60)],7)] for z,k,q in ((-84,.86,.8),(-10,1,1),(-2,1,1),(0,.95,.97))],caps,False)
    say(0,50,'STBY',5.4,.4); say(-22,29,'OFF',4.6,.4); say(22,29,'REC',4.6,.4)
    for y in (39,18):
        loft([[(x,y+d,z) for x,z in [(18*cos(a),10*sin(a)) for a in [tau/2*i/14 for i in range(15)]]] for d in (-1.6,1.6)],rubber,False)
    bat(0,28.5,1,long=11,z=0,tip=caps)
    for x,coat in ((-16,blue),(16,beacon)):
        turned(x,3,[(7,0),(7,3),(5.6,3.6),(5,2)],nickel,24)
        loft([oval(x,3,z,r,r,20) for z,r in ((1,4.8),(3.4,4.4),(5,2.4))],coat)
    say(24,12,'ON',4.2,.4); say(0,-14,'HUD',5.4,.4); say(0,-49,'TVM',5.4,.4)
    for x in (-12,12):
        loft([[(x+d,-32+15*cos(a),13*sin(a)) for a in [tau/2*i/14 for i in range(15)]] for d in (-1.8,1.8)],rubber,False)
    bat(0,-32,-1,long=11,z=0,tip=caps)
rod((-424,744,-470),(-440,738,-540),15,caps,20)

with bay(-1,1,100,120): # Auxiliary lights.
    board(120)
    say(-44,54,'REFUEL STATUS\n& INDEXER LTS',2.8); dimmer(-46,33)
    say(-66,26,'DIM',2.6); say(-28,16,'BRT',2.6); frame_([(-52,14),(-46,12.4),(-36,14.4)]); frame_([(-39,17),(-36,14.4),(-40,12)])
    say(-3,52,'NVIS\nLTS',2.8); pointer(-4,31,-57,9,'NVG',h=12)
    for a,word in ((-57,'OFF'),(0,'ALL'),(57,'TOP')):
        q = radians(a); say(-4+sin(q)*14.6,32+cos(q)*12.6,word,2.3)
    say(38,54,'WPN STA\nSTATUS LTS',2.8); dimmer(38,31)
    say(20,18,'OFF',2.6); say(55,13,'BRT',2.6)
    frame_([(-67,-48),(-67,6),(-61,6)]); frame_([(-31,6),(-24,6),(-24,-48),(-67,-48)]); say(-46,6,'HARS/SAS',2.8)
    say(-46,-5,'OVERRIDE',2.8); bat(-46,-22,-1,long=18); say(-46,-40,'NORM',2.8)
    say(-3,-10,'SIGNAL\nLIGHTS\nLAMP TEST',2.8); push(-3,-29)
    say(40,-8,'FIRE DETECT\nBLEED AIR\nLEAK TEST',2.8); push(41,-29)
    down_(66,-10,'AUX LTS',3.2,6)
    small(-6,-50,2.2); small(18,2,2.2)

near = CREASE
with deck(-1,1,near,92): # Stability augmentation.
    board(92)
    say(-30,43,'YAW SAS\nENGAGE',2.8); say(33,43,'PITCH SAS\nENGAGE',2.8)
    for x in (-46,-15,17,49):
        bat(x,26,1 if x < 0 else -1,long=15)
    for a,b in ((-46,-15),(17,49)):
        frame_([(a,17),(a,12.4),((a+b)/2-6,12.4)]); frame_([((a+b)/2+6,12.4),(b,12.4),(b,17)]); say((a+b)/2,12.4,'OFF',2.8)
    say(-44,4,'YAW TRIM',2.8); pointer(-44,-20,-20,15); say(-64,-6,'L',3); say(-24,-6,'R',3)
    say(-1,4,'MONITOR\nTEST',2.8); bat(-1,-18,1,long=18,tip=white); say(-14,-18,'L',3); say(12,-18,'R',3)
    box(37,3,5,32,15,3,caps,1); box(37,3,5.6,28,11,1,shroud,1); say(37,3,'TAKE OFF\nTRIM',2.8,5.9,plate)
    push(42,-20,6.4); say(42,-35,'T/O TRIM',2.8)
near -= 92
with deck(-1,1,near,132): # Identification.
    board(132,[(-66,60),(66,60),(-66,-60),(66,-60),(-66,8),(66,20)])
    for x,y,words in ((-43,47,((-60,'ZERO'),(0,'B'),(50,'A'),(165,'HOLD'))),(50,42,((-120,'EMER'),(-75,'NORM'),(-35,'LOW'),(5,'STBY'),(45,'OFF')))):
        turned(x,y,[(17,3),(17,3.9),(0,3.9)],caps,40)
        for a,word in words:
            q = radians(a)
            with local(x+sin(q)*13.6,y+cos(q)*13.6,0,-q):
                say(0,0,word,2.4,4.2)
        with local(x,y,4,.5):
            loft([oval(0,0,z,r,r,28) for z,r in ((0,9.6),(5,9.2),(5.6,8))],rubber)
            box(0,0,15,9,17,11,rubber,1.6)
            stroke(0,2,0,8,15.2,1.1,ink)
    say(-22,58,'CODE',2.6); say(28,58,'MASTER',2.6)
    for x,word in ((-9,'REPLY'),(16,'TEST')):
        say(x,59,word,2.6)
        turned(x,47,[(8.6,3),(8.6,6),(7.4,7),(6.2,6)],maroon,30)
        loft([oval(x,47,z,r,r,24) for z,r in ((4,6.2),(7,5.6),(8.4,2.6))],lens)
    for x,y,word in ((-58,22,'AUDIO'),(-34,20,'M-1'),(-10,18,'M-2'),(16,16,'M-3/A'),(39,13,'M-C')):
        say(x,y+12,word,2.6); bat(x,y,1,long=13); say(x,y-11,'OUT' if x > -50 else 'LIGHT',2.4)
    say(60,14,'RAD\nTEST',2.4); bat(61,-2,1,long=13); say(61,-13,'MON',2.4)
    say(-60,-4,'MODE 4',2.6); bat(-61,-20,-1,long=17); say(-61,-34,'OUT',2.4)
    say(-32,-23,'MODE 1',2.6); say(17,-23,'MODE 3/A',2.6); frame_([(-44,-27),(-44,-23),(-41,-23)]); frame_([(-23,-23),(-20,-23),(-20,-27)]); frame_([(-4,-27),(-4,-23),(3,-23)]); frame_([(31,-23),(45,-23),(45,-27)])
    for i in range(6):
        x = -41+i*17
        box(x,-42,3.6,12,27,1.4,shroud,4)
        with local(x,-42,-1,tau/4,'Y'):
            disk(0,0,3.4,10.4,6.8,rubber,28)
            for k in range(14):
                with local(0,0,0,k*tau/14):
                    box(0,10,3.2,2.2,1.8,6.4,rubber,.4)
        say(x,-42,'0',4.6,10)
    say(62,-24,'IDENT',2.6); bat(62,-42,1,long=17); say(48,-58,'MIC',2.6); down_(-70+4,-46,'IFF',2.8,4.6)
near -= 132
with deck(-1,1,near,196): # Emergency flight controls.
    board(196,[(-67,92),(67,92),(-67,-92),(67,-92)])
    def dashes(points, w=5):
        for (x,y),(u,v) in zip(points,points[1:]):
            a, b = Vector((x,y,0)), Vector((u,v,0))
            with local((x+u)/2,(y+v)/2,0,(b-a).to_track_quat('X','Z').to_euler().z):
                hazard(0,0,(b-a).length+w,w,3,7)
    dashes([(-63,-86),(-63,86),(63,86),(63,-86),(-63,-86)])
    dashes([(-10,86),(-10,18),(-63,18)]); dashes([(-10,46),(-63,46)]) ; dashes([(-10,-24),(63,-24)]); dashes([(-10,18),(-10,-86)]); dashes([(-10,18),(63,18)])
    say(-34,79,'SPD BK\nEMER RETR',2.8); bat(-40,60,-1,long=20)
    frame_([(-22,54),(-22,68)]); frame_([(-24.4,63),(-22,68),(-19.6,63)])
    say(26,79,'PITCH/ROLL TRIM\nNORM',2.8); flip(5,60); say(4,44,'EMER\nOVERRIDE',2.6)
    # Trim hat with its rings.
    for k,r in enumerate((19,15,11,7.4,4)):
        loft([oval(38,48,z,q,q,40) for z,q in ((3+k*2,r),(4.6+k*2,r),(5.4+k*2,r-.8))],rubber)
    say(38,72,'NOSE DN',2.5); say(38,24.4,'NOSE UP',2.5); down_(14,48,'L DN',2.4,4); down_(58.6,48,'R DN',2.4,4)
    for word,x,y in (('AILERON\nEMER\nDISENGAGE',26,8),('ELEVATOR\nEMER\nDISENGAGE',26,-34)):
        say(x-2,y+3,word,2.6)
        bat(x+1,y-16,-1,long=16)
        for u in (-24,25):
            box(x+u,y-16,5,20,10,3,caps,1); box(x+u,y-16,5.4,17,7.4,1,shroud,.6)
            say(x+u,y-16,'L AIL' if u < 0 else 'R AIL',2.3,5.8,plate)
    say(-37,8,'FLAP\nEMER RETR',2.8); bat(-37,-14,-1,long=20)
    say(-37,-34,'FLT CONT\nNORM',2.8); bat(-37,-52,1,long=20); say(-37,-70,'MAN\nREVERSION',2.8)
    say(26,-72,'EMER FLIGHT CONTROL',3)
near -= 196
with deck(-1,1,near,116): # Intercom.
    board(116)
    for i,word in enumerate(('INT','FM','VHF','UHF','AIM','IFF','ILS','TCN')):
        x, y = -46+i%4*30, 38-i//4*31
        say(x,y+13,word,2.6)
        turned(x,y,[(9,3),(8.6,4.6),(7,5)],caps,28)
        loft([oval(x,y,z,r,r,28) for z,r in ((4,7),(14,6.6),(15,5.6))],ivory)
        stroke(x,y+1,x+3,y+5.4,15.2,1,shroud)
    pointer(-24,-34,30,17,h=16)
    for a,word in ((-70,'INT'),(-25,'FM'),(20,'VHF'),(60,'UHF'),(100,'HF')):
        q = radians(a); say(-24+sin(q)*25,-33+cos(q)*22,word,2.6)
    turned(42,-32,[(14,3),(14,6),(12,7.4),(10,6)],rim,6); push(42,-32,6); say(42,-14,'CALL',2.8); say(8,-52,'INTER',3)
near -= 116
with deck(-1,1,near,72): # Stall warning.
    board(72)
    for x,word in ((-34,'STALL'),(34,'PEAK')):
        say(x,24,word,3)
        loft([oval(x,0,z,r,r,36) for z,r in ((3,14),(12,14),(20,12.6),(21,11))],ivory)
        disk(x,0,21.4,9,.6,tan,28)
        frame_([(x-15,-15),(x-9,-19),(x,-20.6),(x+9,-19),(x+15,-15)])
    say(0,-27,'STALL WARNING VOLUME',2.8)
near -= 72
while near > BACK+60:
    h = min(92,near-BACK)
    with deck(-1,1,near,h):
        blank(h)
    near -= h

# ============================ Right, beside the seat ============================
with bay(1,0,0,92): # Countermeasure signals.
    board(92,[(-66,39),(66,39),(-66,14),(66,14),(-66,-12),(66,-12),(-66,-39),(66,-39)])
    box(-14,28,4,99,26,2,engraving,1); box(-14,28,4.6,97.4,24.4,2,shroud,1)
    screen('CMSC',-14,28,5,94,22,shroud)
    key(43,28,'▲\nNXT\n▼',12,24,3.2,shroud,face_=ivory); key(58,31,'RTN',12,12,3,shroud,face_=ivory)
    for i,x in enumerate((-46,-25,-4,17)):
        key(x,6,'^',12,11,5,shroud,face_=ivory)
        if i:
            mark(x-10.6,13,x-10.6,0)
        say(x,-13,('MWS','JMR','RWR','DISP')[i],2.5)
        bat(x,-28,1 if i != 2 else -1,long=17)
    say(-14.6,6,'SET',2.4); mark(-52,-6,-24,-6); say(-14,-6,'SYSTEM',2.8); mark(-4,-6,24,-6); say(-14,-41,'OFF',2.6)
    say(42,13,'JTSN',2.6); bat(44,1,-1,long=13); say(44,-9.4,'OFF',2.4); say(60,14,'BRT',2.6); dimmer_(60,3)
    say(54,-10.6,'MODE',2.6); pointer(52,-28,-40,13)
    for a,word in ((-125,'OFF'),(-88,'STBY'),(-50,'MAN'),(-15,'SEMI'),(25,'AUTO')):
        q = radians(a); say(52+sin(q)*18.4,-28+cos(q)*15.6,word,2.2)
    down_(-68+3.4,1,'EW',3,5)
with bay(1,0,92,128): # Caution lights.
    board(128,[(-66,56),(66,56),(-66,-56),(66,-56)])
    box(4,1,4.4,118,113,2,rubber,2)
    screen('CAUTION',4,1,4.8,114,109,shroud)
    for y in (0,):
        small(-63,20,2.4); small(-63,-24,2.4)
near = CREASE
with deck(1,0,near,228): # Control display unit.
    board(228)
    box(-8,66,5,104,86,3,cheek,3); box(-8,66,5.6,90,74,2,shroud,2)
    for a in (-55,39):
        for b in (100,32):
            small(a,b,2.4,5)
    screen('CDU',-8,66,6,86,70,shroud)
    for j in range(4):
        for x in (-65,52):
            key(x+1,82-j*13,'—',12,9,4,shroud,face_=ivory)
    for i,word in enumerate(('SYS','NAV','WP','OSET','FPM','PREV')):
        key(-63+i*16.6,14,word,13.4,11,2.7,shroud,face_=ivory)
    key(52,14,'DIM     BRT',28,11,2.7,shroud,face_=ivory)
    for i,c in enumerate('123456789./0'):
        x, y = -62+i%3*17, -7-i//3*18.6
        if c in './':
            key(x,y,c,12,12,5,shroud,face_=ivory)
            continue
        turned(x,y,[(8,3),(8,5),(7,5.4)],shroud,28)
        loft([oval(x,y,z,r,r,28) for z,r in ((3,6.9),(7,6.8),(7.6,6.2))],ivory)
        say(x,y,c,4.6,7.9,shroud)
    for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        x, y = -8+i%6*15, -7-i//6*15.6
        key(x,y,c,11.6,11.6,4.4,shroud,face_=ivory)
        if c in 'NSEW':
            turned(x,y,[(5,7.1),(4.4,7.2)],shroud,24)
    frame_([(-16.4,2.4),(68,2.4),(68,-61),(23,-61),(23,-77),(-16.4,-77),(-16.4,2.4)],1)
    frame_([(-71,2.4),(-19,2.4),(-19,-72),(-71,-72),(-71,2.4)],1)
    for x,y,word,w in ((31,-69.4,'SPC',12),(46,-69.4,'BCK',12),(61,-69.4,'MK',12),(-62,-93,'+\n\n—',12),(31,-86,'',12),(46,-86,'CLR',12),(61,-86,'FA',12),(-32,-93,'',34)):
        key(x,y,word,w,11.6 if word != '+\n\n—' else 24,3,shroud,face_=ivory)
    say(0,-105,'CONTROL DISPLAY',2.6)
near -= 228
with deck(1,0,near,74): # Auxiliary avionics.
    board(74)
    for x,word in ((-14,'CDU'),(14,'EGI')):
        say(x,31,word+'\nON',2.7); bat(x,14,-1,long=17); say(x,0,'OFF',2.6)
    pointer(-44,2,-20,12); say(-44,-17,'STEER PT',2.7)
    for a,word in ((-70,'FLT PLAN'),(-15,'MARK'),(35,'MISSION')):
        q = radians(a); say(-44+sin(q)*21,3+cos(q)*17.4,word,2.2)
    bat(1,-20,1,long=15,tip=white); say(18,-20,'STEER',2.7)
    pointer(46,-4,20,12); say(46,-23,'PAGE',2.7)
    for a,word in ((-90,'OTHER'),(-55,'POSITION'),(-10,'STEER'),(40,'WAYPT')):
        q = radians(a); say(46+sin(q)*21,-3+cos(q)*17.4,word,2.2)
near -= 74
with deck(1,0,near,50): # Landing aid.
    board(50)
    say(0,16,'ILS',3.2); drum(0,-1,37,13,'108.95',8)
    bar_knob(-45,-2,-30,10); say(-45,15,'PWR',2.8); say(-62,-2,'OFF',2.6); bar_knob(45,-1,40,10); say(45,16,'VOL',2.8)
near -= 50
with deck(1,0,near,88): # Tactical navigation.
    board(88)
    say(-24,38,'CHANNEL',2.8); drum(-24,22,38,14,'000X',9)
    for x in (-46,9):
        bar_knob(x,-22 if x < 0 else -10,-30,10)
    frame_([(-46,-9),(-38,9)]); frame_([(9,2),(-6,9)])
    push(-18,-12,4.4,False); say(-18,-23,'TEST',2.8); disk(-14,-32,4,3.6,2,red,16)
    dimmer_(20,28); say(20,39,'VOL',2.8)
    turned(47,12,[(14.6,3),(14.6,4),(0,4)],ivory,40); bar_knob(47,12,75,8.4)
    for a,word in ((-90,'OFF'),(-52,'REC'),(-15,'T/R'),(28,'A/A REC'),(66,'A/A T/R')):
        q = radians(a); say(47+sin(q)*20.6,12+cos(q)*19,word,2.3)
    down_(-66,2,'TACAN',3,5.6)
near -= 88
with deck(1,0,near,96): # Heading and attitude reference.
    board(96)
    pts = [(-28+16*cos(a),16+16*sin(a)) for a in [-.35+(tau/2+.7)*i/20 for i in range(21)]]
    loft([[(x,y,z) for x,y in pts] for z in (3,4)],cheek,False)
    loft([[(-28+(x+28)*.8,16.6+(y-16)*.8,z) for x,y in pts] for z in (3,4.4)],shroud,False)
    stroke(-28,14,-22,25,4.8,1,ink); say(-38,22,'+',4,4.7); say(-18,20,'·',4,4.7); say(-50,30,'SYN',2.6); say(-16,37,'IND',2.6)
    say(6,40,'SLAVE',2.6); bat(6,25,1,long=16); say(4,11,'DG',2.6)
    turned(42,20,[(19,3),(19,4),(11,4.4)],rubber,48)
    for i in range(36):
        a = i*tau/36; r = 15.6 if i%2 else 14.4
        stroke(42+sin(a)*r,20+cos(a)*r,42+sin(a)*18,20+cos(a)*18,4.5,.7,ink)
    loft([oval(42,20,z,r,r,36) for z,r in ((3,10),(12,9.6),(13,8.4))],ivory); say(28,42,'LAT',2.8)
    dimmer(-42,-22,9); say(-42,-4,'HDG',2.8); say(-38,-41,'PUSH TO SYNC',2.6)
    say(-6,-7,'MAG VAR',2.6); bat(-2,-22,1,long=9); say(-14,-22,'+15\n0\n-15',2.4); bat(28,-20,-1,long=9); say(18,-15,'N',2.8); say(18,-26,'S',2.8)
near -= 96
for h in (48,48,48):
    with deck(1,0,near,h):
        board(h)
    near -= h
with deck(1,0,near,BACK*-1+near): # Finned recorder behind them.
    h = near-BACK
    box(0,0,62,W-6,h-6,62,caps,4)
    for i in range(int(h/13)-5):
        box(0,-h/2+16+i*13,70,W-20,4,14,caps,1)
    with local(0,h/2-34,62):
        box(0,0,2,W-14,48,4,caps,3)
        loft([oval(-34,-2,z,r,r,40) for z,r in ((2,17),(8,17),(9,16))],rubber); box(-34,-2,14,9,31,6,rubber,2)
        stroke(-34,-12,-34,8,14.2,1.4,ink); say(-56,-18,'LOCK',4,2.4); say(-12,-18,'OPEN',4,2.4); say(26,12,'RECORDER',6.4,2.4)
        for x in (-62,62):
            for y in (-18,18):
                small(x,y,3,2)

# ============================ Right, against the wall ============================
with bay(1,1,0,116): # Ladder tag and the plate of the jettison handle.
    slab([(-72,-57),(72,-57),(72,57),(-72,57)])
    panel_(-42,-36,56,40,3)
    with local(-44,-26,3):
        loft([[(17*cos(a),15*sin(a)-2,z) for a in [tau*i/32 for i in range(32)]] for z in (2,7,8.4)],pink)
        box(0,18,7,13,14,5,pink,1)
        say(0,-2,'EXTEND\nBOARDING\nLADDER',4,8.8)
    # Striped plate that rises to the wall.
    with local(28,-8,4), local(0,0,0,.36,'X'), local(0,0,0,-.30,'Y'):
        loft([[(u,v,z) for u,v in [(-42,-40),(46,-40),(46,56),(-42,56)]] for z in (-3,3)],rim,False)
        hazard(2,8,86,94,3,26)
        small(38,-32,3,3.4); small(38,48,3,3.4)
with local(473,688,-572,radians(16)), local(0,0,0,.30,'X'): # Its handle.
    box(-22,2,-6,22,24,36,caps,3)
    loft([[(x,y,z) for x,y in outline([(-50,-9),(50,-9),(50,9),(-50,9)],8)] for z in (-8,-5,5,8)],safety)
    with local(0,0,8.2):
        hazard(0,0,94,16.4,0,12)
        box(0,0,1.2,62,9.4,.6,safety)
        say(0,0,'CANOPY JETTISON',5.4,1.5,shroud)
    rod((26,-6,-20),(26,-6,-4),5,nickel,16)
with bay(1,1,116,104): # Electrical power.
    board(104)
    say(-43,45,'APU GEN\nPWR',2.8); bat(-43,24,-1,long=20); say(-43,9,'OFF/RESET',2.8)
    say(-9,46,'INVERTER\nSTBY',2.8); flip(-9,29); say(6,29,'OFF',2.8); say(-9,14,'TEST',2.8)
    say(36,46,'EMER\nFLOOD',2.8); bat(35,27,-1,long=20); say(35,12,'OFF',2.8)
    say(-26,-1,'AC GEN\nL — PWR — R',2.8)
    for x in (-43,-8):
        flip(x,-18)
    frame_([(-43,-30),(-43,-34),(-38,-34)]); frame_([(-13,-34),(-8,-34),(-8,-30)]); say(-25.6,-34,'OFF/RESET',2.8)
    say(35,3,'BATTERY\nPWR',2.8); flip(35,-16,1,'BATT',18); say(35,-31,'OFF',2.8)
    box(22,-15,15,3,21,12,rubber,1); small(10,36,2.2); small(12,-24,2.2)
near = CREASE
with deck(1,1,near,92): # Oxygen regulator.
    board(92,[(-66,39),(66,39),(-66,-39),(66,-39)])
    say(-28,34,'OXYGEN REGULATOR',3.2); say(-28,28,'PRESSURE DEMAND',2.8)
    z = instrument(35,16,15.5,0,3,False)
    ticks(35,16,z+.3,15,[-140+i*14 for i in range(17)],3)
    ring_of(35,16,z+.3,9.4,[(-140+i*56,('0','100','200','300','400')[i]) for i in range(4)],2.6)
    say(35,10,'PSI',2.6,z+.3)
    with local(35,16,z+.8,-.7):
        stroke(0,-3,0,13,0,1.6,ink)
    rod((6,16,3),(6,16,22),4,caps,18,4.4)
    box(-34,4,3.8,20,9,1.2,white,4)
    say(-34,-5,'FLOW',2.6)
    for x,y,coat,words in ((-40,-24,orange,'EMERGENCY\nNORMAL\nTEST MASK'),(6,-24,white,'100%\nNORMAL\nOXYGEN'),(56,-14,green,'ON\nOFF')):
        box(x,y,4,9,24,1.4,shroud,2)
        with local(x,y+2,4,-.35,'X'):
            box(0,0,15,8,8,15,coat,1.6)
        say(x+(17 if x < 40 else -13),y,words,2.4)
    say(44,-32,'SUPPLY',2.6)
near -= 92
with deck(1,1,near,250): # Environment.
    board(250,[(-66,118),(66,118),(-66,40),(66,40),(-66,-40),(66,-40),(-66,-118),(66,-118)])
    z = instrument(-36,92,21,0,3,False)
    ticks(-36,92,z+.3,20.4,[-120+i*12 for i in range(21)],3.6)
    ring_of(-36,92,z+.3,13,[(-120+i*48,str(i)) for i in range(6)],3.6)
    say(-36,82,'LIQUID OXYGEN\nLITERS',2.4,z+.3)
    with local(-36,92,z+.8,-1.9):
        stroke(0,-6,0,18,0,2.4,ink)
    say(-6,96,'OXY IND\nTEST',2.7); push(-6,76,6.4); turned(-6,76,[(11,3.1),(10.2,3.3)],engraving,36)
    say(0,58,'CLEAR VISION',2.8); frame_([(-18,58),(-62,58),(-62,4),(-34,4)]); frame_([(18,58),(64,58),(64,8),(56,8)])
    say(-46,48,'WINDSHIELD\nDEFOG/DEICE',2.6); flip(-47,30,-1); say(-47,16,'OFF',2.6)
    say(-3,49,'CANOPY\nDEFOG',2.6); pointer(-3,24,-35,18); say(-25,18,'OFF',2.6); say(20,38,'MAX',2.6)
    say(43,48,'WINDSHIELD\nRAIN REMOVE',2.6); bat(43,33,1,long=14); say(43,18,'WASH',2.6)
    say(-47,2,'PITOT\nHEAT',2.6); flip(-47,-14); say(-34,-14,'OFF',2.6)
    box(-47,-6,24,12,14,16,ivory,2)
    say(43,2,'BLEED\nAIR',2.6); bat(43,-14,1,long=20); say(58,-14,'OFF',2.6)
    z = instrument(-2,-36,23,56,3)
    ticks(-2,-36,z+.3,22.4,[-150+i*6 for i in range(51)],2.6,.6)
    ring_of(-2,-36,z+.3,15,[(-150+i*60,str(i*10)) for i in range(6)],3.8)
    say(-2,-29,'CAB',2.6,z+.3); say(-2,-46,'PRESS ALT\nX1000',2.2,z+.3)
    with local(-2,-36,z+.8,2.0):
        stroke(0,-6,0,19,0,2.6,ink)
    say(-47,-38,'TEMP/PRESS\nNORM',2.6); flip(-47,-54); say(-47,-67,'RAM',2.6)
    say(44,-40,'MAIN AIR\nSUPPLY',2.6); bat(44,-58,1,long=20); say(58,-58,'OFF',2.6)
    say(0,-76,'CABIN AIR COND',2.6); say(0,-83,'OPER\nAUTO',2.4) ; bat(0,-97,1,long=14); say(-14,-104,'COLD',2.4); say(14,-104,'HOT',2.4); say(0,-112,'MAN',2.4)
    for x,word,marks in ((-42,'FLOW LEVEL',((-60,'MIN'),(60,'MAX'),(180,'MED'))),(42,'TEMP LEVEL',((-60,'LO'),(60,'HI'),(180,'MED')))):
        say(x,-77,word,2.6)
        turned(x,-97,[(16,3),(16,3.9),(0,3.9)],caps,40)
        for a,w_ in marks:
            q = radians(a)
            with local(x+sin(q)*12.4,-97+cos(q)*12.4,0,-q):
                say(0,0,w_,2.3,4.2)
        loft([oval(x,-97,z_,r,r,28) for z_,r in ((3,9),(14,8.4),(15,7.4))],rubber)
        for i in range(18):
            with local(x,-97,14,i*tau/18):
                box(0,8.4,0,1.4,1.4,9,rubber)
    down_(-68+3.6,-12,'ENVIRONMENT',2.8,7)
near -= 250
with deck(1,1,near,200): # Lights.
    board(200,[(-66,93),(66,93),(-66,30),(66,30),(-66,-34),(66,-34),(-66,-93),(66,-93)])
    say(-44,86,'POSITION\nFLASH',2.7); flip(-44,69,-1); say(-44,55,'STEADY',2.7); say(-30,69,'OFF',2.7)
    say(-2,94,'FORMATION',2.7); pointer(-2,70,-140,15); say(-20,52,'OFF',2.7); say(18,52,'BRT',2.7)
    say(40,94,'ANTI-\nCOLLISION',2.6); flip(38,72); [box(38+i*11,72,14,3,20,12,rubber,1) for i in (-1,1)]; say(38,56,'OFF',2.7)
    frame_([(-62,46),(-18,46),(-8,8),(10,8),(20,46),(62,46)])
    say(-37,42,'FLOOD',2.7); dimmer(-37,19,12,'FLOOD'); say(1,42,'NOSE\nILLUM',2.6); bat(1,26,-1,long=11); say(1,13,'OFF',2.6)
    say(37,42,'AUX INST',2.7); dimmer(37,19,12)
    say(-46,-8,'SIGNAL LTS\nBRT',2.6); flip(-46,-26); say(-46,-39,'DIM',2.6)
    say(-1,-3,'FLT\nINST',2.7); pointer(-1,-28,-140,15); say(46,-6,'ACCEL & COMP',2.6); flip(45,-24,-1); say(45,-38,'OFF',2.6)
    say(-37,-46,'ENG INST',2.7); dimmer(-37,-70,12); say(37,-46,'CONSOLE',2.7); dimmer(37,-70,12)
    for x,y in ((-37,19),(37,19),(-37,-70),(37,-70)):
        say(x-17,y-19,'OFF',2.5); say(x+17,y-19,'BRT',2.5); frame_([(x-9,y-20),(x,y-22),(x+9,y-20)])
    down_(-64.6,-2,'LIGHTS',2.8,7)
near -= 200
with deck(1,1,near,60): # Socket of the oxygen hose.
    board(60)
    loft([[(x*1.3,y,z) for x,y,_ in capsule(12,24,0)] for z in (3,6)],rim,False)
    turned(-6,0,[(12,6),(12,16),(10,17),(8,16),(8,8)],rubber,30)
near -= 60
while near > BACK+40:
    h = min(92,near-BACK)
    with deck(1,1,near,h):
        blank(h)
    near -= h
# Slot of the canopy lever, its arm and the yellow ball.
with local(OUTER+13,218,DECK+9), local(0,0,0,-.42,'Y'):
    loft([[(u,v,d) for u,v in [(-15,-98),(15,-98),(15,98),(-15,98)]] for d in (-2,1.4)],plate,False)
    box(-3,6,2,11,150,1,shroud,2)
    with local(8,-10,0,tau/4):
        say(0,0,'C A N O P Y   D I S E N G A G E',3.2,1.8)
tube(bent([(OUTER+10,196,DECK),(OUTER+6,250,DECK+34),(522,304,DECK+40),(505,322,DECK+42)],14),3,rail,10)
loft([oval(504,322,DECK+42+z,r,r,30) for z,r in ((-10.5,3),(-8,7.4),(-4,10.2),(0,11),(4,10.2),(8,7.4),(10.5,3))],safety)

# ============================ Throttles ============================
THROTTLE = 482
body = [(-31,-52),(-41,-22),(-44,10),(-38,34),(-22,50),(2,55),(26,48),(42,30),(47,6),(42,-18),(22,-38),(-4,-54)] # Seen from the side: forward and up.
body = [(p.x,p.y) for p in bent([Vector((*p,0)) for p in body+body[:1]],12,4)[1:]]
for name,slot,middle,wide in (('L',-36,-44,43),('R',-12,13,60)):
    with local(-AT[0],THROTTLE,DECK-90):
        with part('Throttle '+name,slot,0,0), local(-slot,0,0):
            # Arm that bends toward its grip.
            tube(bent([(slot,0,40),(slot,0,120),(slot+(middle-slot)*.5,12,160),(slot+(middle-slot)*.6,10,190)],16),5.4,rim,14)
            with local(middle,6,206,.30,'X'):
                rows = []
                for x,k in ((-wide/2,.88),(-wide/2+1.2,.955),(-wide/2+3.4,.99),(-wide/2+7,1),(wide/2-7,1),(wide/2-3.4,.99),(wide/2-1.2,.955),(wide/2,.88)):
                    rows.append([(x,u*k,v*k) for u,v in body][::-1])
                loft(rows,grip)
                if name == 'R':
                    # Controls on the end that looks at the pilot's knee.
                    with local(wide/2,0,0,tau/4,'Y'), local(0,0,0,tau/4):
                        # Here x is forward along the grip, y is up.
                        turned(6,16,[(17,-1),(17,3),(15,5),(12,4)],maroon,36)
                        loft([oval(6,16,z,r,r,30) for z,r in ((2,11),(13,10),(16,7),(17,3))],rubber)
                        for i in range(3):
                            turned(6,16,[(9.6-i*2.6,13.4+i*1.2),(8.8-i*2.6,14.6+i*1.2)],caps,28)
                        for x,y,coat in ((-4,-12,white),(-14,-24,white),(-20,-37,red)):
                            with local(x,y,0,.5):
                                box(0,0,4,14,9,4,rubber,1)
                                loft([[(-6,-3.4,z),(6,-3.4,z),(6,3.4,z),(-6,3.4,z)] for z in (3,9)],coat,False)
                                for k in (-3.4,0,3.4):
                                    box(k,0,11,2,7,3,coat,.4)
                else:
                    rod((-wide/2-10,20,-6),(-wide/2+2,20,-6),4,nickel,14)
                    rod((wide/2-2,-6,14),(wide/2+4,-6,14),5,nickel,16)

# ============================ Centre stick ============================
with local(0,498,-930):
    loft([oval(0,0,z,a,b,48,.8) for z,a,b in ((0,92,82),(8,92,82),(12,86,76))],rail)
    # Pleated boot.
    pleats = []
    for i in range(9):
        r = 78-i*4.6
        pleats += [(12+i*13,r),(20+i*13,r+1.6),(24.6+i*13,r-7)]
    loft([oval(0,2,z,r,r*.96,44) for z,r in pleats],rubber)
    with part('Stick',0,0,40), local(0,0,-40), local(0,0,40,-.12,'X'), local(0,0,-40):
        loft([oval(0,0,z,r,r,36) for z,r in ((100,31),(150,31),(152,26),(196,26))],grip)
        turned(0,0,[(26,196),(33,197),(34,201),(34,212),(32,216),(24,217)],alloy,40)
        for i in range(10):
            a = i*tau/10; rod((34*cos(a),34*sin(a),206),(35.4*cos(a),35.4*sin(a),206),2.4,rim,8)
        loft([oval(0,0,z,r,r,36) for z,r in ((214,24),(300,23),(318,24),(320,27),(338,27),(341,23))],grip)
        loft([oval(0,0,z,r,r,36) for z,r in ((338,21),(400,20.4))],grip)
        turned(0,0,[(20,396),(29,398),(30,402),(30,412),(28,415),(20,416)],caps,40)
        with local(0,0,410), scaled(.8):
            # Grip: a neck that widens to a flat face with the buttons.
            neck = [(0,0,0,25,27),(8,0,0,23,26),(26,0,1,20.6,24),(48,-1,2,20,24.4),(70,-1,4,20.4,25),(88,-1,6,22,26),(102,-1,9,26,28),(116,-1,12,31,30),(130,-1,14,34.4,31),(146,0,17,35,29),(158,1,20,33,25),(166,1,22,28,18),(170,1,23,21,11)]
            loft([oval(x,y,z,a,b,44,.72) for z,x,y,a,b in neck],grip)
            for i in range(3): # Rests of the fingers.
                rod((-13,25+i*2.4,30+i*18),(13,25+i*2.4,30+i*18),4.4,grip,14)
            with local(0,42,104,.2,'X'):
                loft([oval(0,0,z,a,b,20,.8) for z,a,b in ((-15,5,4),(-8,6,6.4),(6,6,7),(15,5.4,4.4))],red)
            with local(0,-12,138,radians(68),'X'):
                loft([[(u*k,v*k-2,z) for u,v in outline([(-33,-30),(27,-34),(35,-26),(35,28),(20,36),(-12,32),(-33,18)],9)] for z,k in ((-14,1.02),(-2,1),(2,.95),(3,.88))],grip,False)
                # Release button.
                turned(-17,9,[(10,3),(10,6),(8.4,7)],rubber,30)
                loft([oval(-17,9,z,r,r,30) for z,r in ((3,7.6),(9,7.6),(10.4,6.6),(10.8,4))],red)
                # Trim hat: a pale dome of rings.
                turned(16,14,[(17.4,3),(17,5),(15.4,6)],rubber,40)
                disk(16,14,5,8,3,rubber,24)
                for i,r in enumerate((14.6,13.4,11.8,10,8,5.8,3.4)):
                    loft([oval(16,14,z,q,q,40) for z,q in ((7+i*1.5,r),(8.2+i*1.5,r),(8.7+i*1.5,r-.6))],cream)
                # Two black hats below.
                for x,y,kind in ((-15,-17,0),(15,-19,1)):
                    turned(x,y,[(12,3),(12,4.6),(10.4,5.4)],rubber,32)
                    if kind == 0:
                        for i in range(4):
                            box(x,y-6+i*4,13+(i%2),14,3,10,caps,.8)
                    else:
                        for i in range(4):
                            with local(x,y,0,i*tau/4+tau/8):
                                box(6,0,14,7,6.4,11,caps,1)
                        disk(x,y,10,4,7,caps,16)
            # Button under the thumb, on the left.
            rod((-14,-6,62),(-33,-16,70),12,grip,28,11)
            with local(-33,-16,70), local(0,0,0,-1.15,'Y'), local(0,0,0,.5):
                turned(0,0,[(12.4,-2),(12.4,2),(11,3)],caps,30)
                loft([oval(0,0,z,r,r,32) for z,r in ((0,10.6),(14,10.2),(15,9.4))],cream)
                box(0,0,18,5,18,4,cream,1)

build('Warthog side consoles', str(Path(__file__).with_suffix('.glb')), 'Warthog', lit=True)

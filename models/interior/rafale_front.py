"""Dassault Rafale M front: the tall head-level display on its pedestal between the legs, a square
touch display at each side of it, two panels at the quarters with four small windows, and the
six-sided glass of the head-up display between two pierced plates.

Run from repo root in Blender. Coordinates are those of front_kit.py, measured from one photograph
whose camera was solved from the symbols of the head-up display. rafale.gd has the places of the
windows too.
"""
from math import cos, sin, tau, radians, atan2, hypot
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth, skin, tile, tube, dome, spaced

front_kit.PRINTED = True

for coat,rgb in [(frame,'5b544b'),(rim,'3a3936'),(screw,'8c867a'),(panel,'38342f'),(hood,'37342f'),(boot,'222224'),(black,'26262a'),(face,'111213'),
        (key,'8f8b82'),(alloy,'b7b3aa'),(caution,'d8321e'),(red,'c8402c'),(yellow,'d2a02a'),(white,'e2e0d6'),(ivory,'cfccc0'),(glass,'8d7fa6')]:
    recolor(coat,rgb)
wall = paint('Inner wall', '615a4f', .10, .12, .55)
casing = paint('Unit frame', '8f7d66', .10, .2, .5)
steel = paint('Phosphate', '77746d', .11, .5, .42)
pale = paint('Knobs', '2c2a27', .10, .0, .6)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
worn = paint('Machined edges', 'b9b2a4', .10, .5, .4)
dark_key = paint('Legend caps', '202225', .06, .0, .34)
bezel_ = paint('Turned bezel', '55554f', .08, .2, .5)
enamel = paint('Black enamel', '1c1d1f', .06, .1, .45)
posts = paint('Combiner posts', '857a62', .08, .3, .4)
lens = paint('Flood lens', '2f5d4d', .1, .0, .2)
orange = paint('Orange band', 'c9582a', .3, .0, .5)
seal = paint('Olive drab', '46473a', .05, .0, .8)
engraved = paint('Engraving', 'cfccc0', .2, .0)
grille = paint('Seat castings', '4b463e', .05, .3, .5)
RED, AMBER, GREEN = 'ff4030', 'ffb020', '46d24a'

# Planes of the displays: a level line on them (down, forward) and how far their top leans away.
HEAD_Y, HEAD_Z, HEAD_LEAN = 246, 452, radians(22)
SIDE_X, SIDE_Y, SIDE_Z, SIDE_LEAN = 195, 262, 497, radians(20)
TURN_Y, TURN_Z, TURN_LEAN = 300, 412.7, radians(22) # The panels at the quarters.
FAR, RAKE = 543, radians(12) # The head-up glass, its top toward the pilot.


# --- Small parts --------------------------------------------------------------------------------
def right_way(points):
    return points if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) > 0 else points[::-1]


def case(x, y, w, h, corner, near, far, color, edge=1.8, arcs=True, n=3):
    """Block with turned corners and a broken front edge."""
    rows = []
    for inset, z in ((edge,near),(edge*.3,near+edge*.3),(0,near+edge),(0,far)):
        c = [max(r-inset,.4) for r in (corner if isinstance(corner,(tuple,list)) else (corner,)*4)]
        rows.append([(*p,z) for p in right_way(ringed(x,y,w-2*inset,h-2*inset,c,n,arcs))])
    loft(rows,color)


def hoop(x, y, w, h, corner, wide, near, deep, color, n=3):
    """Raised line around a glass."""
    collar(ringed(x,y,w+2*wide,h+2*wide,corner+wide,n),ringed(x,y,w,h,corner,n),near,near+deep,color)


def head(x, y, z, r=2.1, color=None):
    phillips(x,y,z,r,screw if color is None else color)


def captive(x, y, z, r=4.6):
    """Quarter-turn screw, worn bright, in a dark ring."""
    disc(x,y,z-.4,r*1.25,shroud,1)
    lathe(x,y,[(.05,z-3.6),(r*.62,z-3.5),(r*.9,z-2.8),(r,z-1.8),(r,z)],screw,24)
    lathe(x,y,[(.05,z-3.9),(r*.34,z-3.9),(r*.38,z-3.5)],steel,12)
    a = x*7+y*13
    line(x-r*.55*cos(a),y-r*.55*sin(a),x+r*.55*cos(a),y+r*.55*sin(a),z-4.1,shroud,.9)


def scuffs(dice, n, where, z, color, size=(.3,1.3)):
    """Flakes off an edge: `where` gives their places."""
    for _ in range(n):
        x, y, stretch, turn = where(dice)
        r = dice.uniform(*size)*dice.choice([.5,.7,1])
        k = dice.choice([4,5,6])
        blot = [(r*dice.uniform(.5,1.2)*cos(i*tau/k)*stretch,r*dice.uniform(.5,1.2)*sin(i*tau/k)) for i in range(k)]
        blot = right_way([(x+a*cos(turn)-b*sin(turn),y+a*sin(turn)+b*cos(turn)) for a,b in blot])
        start = len(verts)
        verts.extend([(*p,z) for p in blot])
        face_ids(range(start+k-1,start-1,-1),color)


def along(points, inset=.6, closed=True):
    """Chooser of places for scuffs, close inside an outline."""
    points = right_way(points)
    sides = [(p,q) for p,q in (zip(points,points[1:]+points[:1]) if closed else zip(points,points[1:])) if hypot(q[0]-p[0],q[1]-p[1]) > 4]
    lengths = [hypot(q[0]-p[0],q[1]-p[1]) for p,q in sides]
    def where(d):
        p, q = d.choices(sides,lengths)[0]
        t, a = d.random(), atan2(q[1]-p[1],q[0]-p[0])
        off = inset+d.random()*.9
        return p[0]+(q[0]-p[0])*t-sin(a)*off, p[1]+(q[1]-p[1])*t+cos(a)*off, d.uniform(1.4,5), a
    return where


def framed(outline, opening, near, deep, color, inner=None):
    """Plate with an opening of the same shape: both have the same number of corners."""
    collar(rounded(outline,5,3),rounded(opening,4,3),near,near+deep,color,inner)


def striped(x, y, z, w, h, step=11):
    """Yellow guard with black bars."""
    slanted(x-w/2,y-h/2,x+w/2,y+h/2,z,(yellow,boot),step*.5,1)


def lit(x, y, z, a, word, name, rgb, size=3.4):
    """Square lamp in its pale frame, dark until it burns."""
    hoop(x,y,a,a,1.4,1.1,z-1.4,3,casing,3)
    case(x,y,a-.6,a-.6,1.2,z-.7,z+2,shroud,.4,n=2)
    if word:
        label(x,y,z-.8,word,size,bulb(name,rgb,.10,1.0))


def fluted(x, y, z, r, long, angle=0, top=None):
    """Tall dark knob on a skirt, with a white line on its side."""
    lathe(x,y,[(r*.9,z-3.6),(r+2,z-3.4),(r+3.4,z-2.4),(r+3.6,z+1)],steel,36)
    milled(x,y,z-3,r,r*.74,long,11,pale if top is None else top,angle,None,False)
    u, v = way(angle)
    e = z-3-long
    line(x+u*r*.1,y+v*r*.1,x+u*r*.66,y+v*r*.66,e-.5,white,1.3)


def mini(x, y, z, way_=1, side=0, long=15):
    """Small bright toggle in a nut."""
    disc(x,y,z-.6,6.2,shroud,1)
    rod((x,y,z-3.4),(x,y,z),4.8,alloy,6,5.4)
    d, e = -5*way_, 5*side
    rod((x+e*.7,y+d*.7,z-long),(x,y,z-2),1.8,steel,12,1.6)
    rod((x+e,y+d,z-long-5),(x+e*.7,y+d*.7,z-long),3,alloy,16,2.1)
    disc(x+e,y+d,z-long-5.4,2.2,steel,.8)


# --- Head-level display and its pedestal ----------------------------------------------------------
BOX = [(-118,-126),(118,-126),(97.5,131),(-97.5,131)] # Its front, from the middle of the glass.
GLASS = [(-105,-113),(105,-113),(87,115),(-87,115)]
FACE = [(-96,133),(96,133),(91,160),(80,286),(76,297),(60,303),(-60,303),(-76,297),(-80,286),(-91,160)]


def place(points, y):
    return [(a,y+b) for a,b in points]


def head_level():
    with leaned(HEAD_Y,HEAD_Z,HEAD_LEAN):
        y, z = HEAD_Y, HEAD_Z
        # Sandy rim rubbed by gloves, a grey step inside it, then the glass.
        rim_ = [(-109,-117),(109,-117),(90.6,117.5),(-90.6,117.5)]
        framed(place(BOX,y),place(rim_,y),z,30,casing)
        framed(place(rim_,y),place(GLASS,y),z+1.4,12,bezel_,enamel)
        screen('HLD',0,y+1,z+5.6,211,229,crt)
        solid([[(a,y+b,z+d) for a,b in ((-91,116),(91,116),(95.5,130),(-95.5,130))] for d in (.8,6)],bezel_)
        for a in (-62,0,62):
            head(a,y+123.4,z+.8,2.2,boot)
        # The case behind: its sides draw in like the hull of a boat.
        rows = []
        for d,k,low in ((24,1,131),(80,1,140),(150,.94,120),(230,.78,70)):
            rows.append([(a*k,y+b,z+d) for a,b in ((-118,-126),(118,-126),(97.5,low),(-97.5,low))])
        solid(rows,wall)
        for s in (-1,1):
            for b in (-96,-20,56,104):
                q = 118-(b+126)/257*20.5
                rod((s*(q+.9),y+b,z+38),(s*(q-1),y+b,z+38),2.6,screw,12,3)
        dice = random.Random(11)
        scuffs(dice,95,along(place(BOX,y),.4),z-.14,worn,(.25,.95))
        scuffs(dice,26,along(place(rim_,y),-1.6),z-.14,bezel_,(.2,.6))
        # Pedestal: the lip under the display goes back to a plate with six red rings.
        solid([[(a,y+b,z+d) for a,b in ((-97.5,130),(97.5,130),(97.5,146),(-97.5,146))] if d == 2 else
            [(a,y+b,z+d) for a,b in ((-97.5,130),(97.5,130),(94,152),(-94,152))] for d in (2,9)],wall)
        t = z+7
        casting(rounded(place(FACE,y),5,3),t,60,frame,1.6)
        for a,b in ((-46,165.5),(44.5,166),(-76,192),(73,193),(-69,257),(66,258)):
            lathe(a,y+b,[(4.7,t+.4),(4.9,t-1),(6.4,t-1),(6.6,t+.4)],red,28)
            lathe(a,y+b,[(.05,t-1.4),(2.2,t-1.4),(3.4,t-.7),(4.4,t)],boot,18)
            line(a-2.4,y+b,a+2.4,y+b,t-1.6,alloy,.7)
        for s in (-1,1):
            # Thumb wheels in their slots, for the light of the display and for its sound.
            case(s*67.5,y+170,17,25,2.4,t-.8,t+1,panel,.6,n=2)
            case(s*67.5,y+170,11,20,1.6,t-1,t+1,shroud,.3,n=2)
            rod((s*67.5-4.4,y+170,t+4),(s*67.5+4.4,y+170,t+4),9.4,casing,36)
            for i in range(20):
                q = i*tau/20
                rod((s*67.5-4.5,y+170+9.5*sin(q),t+4+9.5*cos(q)),(s*67.5+4.5,y+170+9.5*sin(q),t+4+9.5*cos(q)),.6,boot,5)
            dome(Vector((s*53,y+155.5,t)),Vector((0,0,-1)),1.7,alloy)
        captive(-79,y+155.4,t,4)
        captive(79,y+156,t,4)
        case(-1.5,y+171,41,20,2.4,t-1.2,t+2,frame,1,n=2)
        case(-1.5,y+171,19,11,1.4,t-2,t+2,shroud,.4,n=2)
        case(-1.5,y+171.6,15,6.4,1,t-5,t+1,dark_key,1,n=2)
        label(-1.5,y+163.4,t-1.2,'VIDEO',3,white)
        # Hatch and the seam below it.
        hatch = [(-62,196),(59,196),(55,252),(-59,252)]
        slab_of(rounded(place([(a*1.022,b+(-1 if b < 220 else 1)) for a,b in hatch],y),4,3),t-.5,t+2,shroud)
        casting(rounded(place(hatch,y),4,3),t-1.1,5,frame,.8)
        line(-74,y+267,73,y+267,t-.2,shroud,.9)
        line(-88,y+182,87,y+182,t-.2,shroud,.7)
        for a,b in ((-52,267),(54,267),(0,292),(-40,292),(40,292)):
            head(a,y+b+(8 if b == 267 else 0),t,1.9)
        scuffs(dice,60,along(place(FACE,y)),t-.12,worn,(.2,.8))
        scuffs(dice,18,along(place(hatch,y),.5),t-1.22,worn,(.15,.5))
    # Body of the pedestal under and behind that plate, down to the floor.
    section = lambda y0, w, near, far, r=20: [(a,y0,c) for a,c in rounded([(-w,near),(w,near),(w,far),(-w,far)],r,4)]
    solid([section(330,97,470,640),section(440,99,446,640),section(520,99,410,630),section(600,98,398,620),section(700,94,391,610),section(905,88,384,600)],grille,True)
    # The bracket with the slot for the card, its catch, and the grille of the loudspeaker.
    case(0,612,122,26,9,380,402,frame,2)
    case(0,612,89,19,2.2,377.6,384,casing,1)
    case(0,613,78,9,1.4,376.9,384,shroud,.4)
    dice = random.Random(8)
    scuffs(dice,20,along([(-44,602.8),(44,602.8),(44,621.2),(-44,621.2)],.4),377.4,worn,(.2,.6))
    case(0,640,27,11,2,384,398,steel,1)
    for a in (-8,8):
        dome(Vector((a,641,384)),Vector((0,0,-1)),2.2,alloy)
    case(0,648,11,9,2,381,396,alloy,1.2)
    with leaned(820,387,radians(-3)):
        case(0,820,54,122,3,383.4,390,frame,1)
        case(0,820,46,114,2,382.9,386,shroud,.3)
        for i in range(8):
            line((i-3.5)*5.8,764,(i-3.5)*5.8,876,381.6,grille,1.5)
        for i in range(18):
            line(-22.4,767+i*6.2,22.4,767+i*6.2,382.1,grille,1.5)
        for a in (-23.6,23.6):
            for b in (762,878):
                head(a,b,383.4,1.8)


# --- Side displays and the shield over them ----------------------------------------------------------
def side_displays():
    with leaned(SIDE_Y,SIDE_Z,SIDE_LEAN):
        y, z = SIDE_Y, SIDE_Z
        for s in (-1,1):
            turn = lambda pts: [(s*a,y+b) for a,b in pts]
            # What lies behind everything.
            slab_of(turn([(0,-116),(262,-116),(312,-66),(318,150),(0,150)]),z+17,z+40,panel)
            # Frame with a wide slope toward the glass; the outer side runs out below.
            outer = [(96,-78),(268,-78),(287,78),(96,78)]
            hole = [(127,-66),(262,-66),(262,66),(127,66)]
            sill = [(131,-62.6),(258.6,-62.6),(258.6,62.6),(131,62.6)]
            framed(turn(outer),turn(hole),z-3,24,frame)
            loft([[(*p,z-2.2+d*5.4) for p in right_way(turn(k))] for k,d in ((hole,0),(sill,1))][::-1],wall,False,False)
            screen('LEFT' if s < 0 else 'RIGHT',s*SIDE_X,y,z+3.6,128,126,crt)
            # Ledge under it with the four knobs of its light and contrast.
            path = [(78,-1),(81,-7),(86,-10),(95,-10),(102,-6),(108,4),(109,16),(78,16)]
            solid([[(s*a,y+b,z+c) for b,c in path] for a in (96,284)],frame)
            line(*turn([(96,111.6)])[0],*turn([(280,111.6)])[0],z+4,casing,2.6)
            for a in (147,177,207,238):
                u, v = s*a, y+100
                lathe(u,v,[(.05,z-9),(5.2,z-9),(6,z-8),(6.2,z+2)],shroud,20)
                milled(u,v+1,z-7,4.6,3.8,9,8,pale,0,None,False)
                line(u,v-2,u,v+1,z-16.6,white,.8)
            label(s*193,y+88,z-10.1,'BRT          CONT',3.2,white)
            head(s*259,y+90,z-10,2.4)
            head(s*129,y+92,z-10,2.4)
            dice = random.Random(20+s)
            scuffs(dice,34,along(turn(outer)),z-3.12,worn,(.2,.7))
            scuffs(dice,20,lambda d: (s*d.uniform(110,280),y+85+d.random()*1.6,d.uniform(2,6),0),z-10.14,worn,(.2,.6))
            # Face of the shield with its lamps, and the bent sheet that starts on it.
            brow = [(84,-118),(250,-118),(262,-114),(300,-76),(300,-70),(84,-79)]
            casting(turn(brow),z-7,26,frame,1.4)
            words = (('TF','TF',AMBER),('AUTO\nGUID','AUTO GUID',GREEN),('MASTER\nWARN','WARN',RED)) if s < 0 else (('FIRE\nL','FIRE LEFT',RED),('FIRE\nAPU','FIRE APU',RED),('FIRE\nR','FIRE RIGHT',RED))
            for i,(word,name,rgb) in enumerate(words):
                lit(s*(190.4+i*23) if s > 0 else -(236.4-i*23),y-96,z-7,18.4,word,name,rgb,3.5 if s < 0 and i == 2 else 4.4)
            head(s*160,y-97,z-7,2.2)
            head(s*262,y-91,z-7,2.2)


# --- Panels at the quarters ---------------------------------------------------------------------------
RIM = [(279,-124),(328,-74),(361.5,-40.5),(384,-15),(397.7,59),(401,133),(390.4,206)] # Outer edge, right side.
INNER = [(259,-141),(247,-133),(243,-98),(252,60),(263.8,162.5),(292,200)]


def plate_of(points, z, color=None, deep=4):
    """A unit on the frame, in a dark joint."""
    slab_of(rounded([(a,b) for a,b in grown(points,1.1)],4,3),z+2.4,z+4,shroud)
    casting(rounded(points,4,3),z,deep,frame if color is None else color,.9)


def grown(points, d):
    points = right_way(points)
    out = []
    n = len(points)
    for i,p in enumerate(points):
        a, b, c = Vector(points[i-1]), Vector(p), Vector(points[(i+1)%n])
        u, v = (b-a).normalized(), (c-b).normalized()
        m = Vector((u.y+v.y,-u.x-v.x)).normalized()
        k = d/max(.4,m.dot(Vector((u.y,-u.x))))
        out.append(tuple(b+m*k))
    return out


def window(name, x, y, z, w, h):
    """Small display behind a chamfered edge."""
    case(x,y,w+9,h+9,2,z-1.4,z+2,enamel,1.2,n=2)
    screen(name,x,y,z-1.9,w,h,crt)
    hoop(x,y,w,h,1,1.3,z-2.8,2.4,boot,2)


def quarters():
    with leaned(TURN_Y,TURN_Z,TURN_LEAN):
        y, z = TURN_Y, TURN_Z
        for s in (-1,1):
            turn = lambda pts: [(s*a,y+b) for a,b in pts]
            base = turn(RIM+INNER[::-1])
            tub(rounded(base,7,3),y,z)
            dice = random.Random(40+s)
            scuffs(dice,60,along(base,1.4),z-.12,worn,(.2,.9))
            # Groove inside the edge, as the frame is a casting.
        t = z-2.8
        left(y,t)
        right(y,t)


def tub(outline, y, z):
    """The frame as a box. Seen from the eye its sides hide behind its front."""
    outline = right_way(outline)
    cx, cy = (sum(p[i] for p in outline)/len(outline) for i in (0,1))
    rows = []
    for inset,d in ((2.4,0),(.7,.7),(0,2.4),(0,30),(0,112)):
        row = []
        for a,b in outline:
            k = hypot(a-cx,b-cy) or 1
            low = min(1,max(0,(b-y-30)/70)) if abs(a) < 300 else 0
            out = d*(.62-.40*low)*(1 if a > 0 else -1) if d > 3 else 0
            row.append((a-(a-cx)/k*inset*1.3+out,b-(b-cy)/k*inset*1.3,z+d))
        rows.append(row)
    loft(rows,wall)


def left(y, t):
    at = lambda pts: [(-a,y+b) for a,b in pts]
    dice = random.Random(3)
    one = at([(253,-112),(268,-112),(296,-109),(344,-60),(349,-51),(309,-45),(256,-47)])
    plate_of(one,t)
    casting(rounded(at([(258,-107),(293,-108),(308,-91),(296,-77),(260,-78)]),3,3),t-1,3,frame,.6)
    line(-291,y-99,-262,y-99,t-1.2,shroud,.6)
    line(-291,y-87,-262,y-87,t-1.2,shroud,.6)
    # Master arm: red ring, red lever.
    label(-311,y-80.6,t,'MASTER ARM',3.7,white)
    lathe(-313,y-66,[(6.6,t-1.6),(7,t-3),(8.6,t-3),(9,t+.4)],orange,28)
    disc(-313,y-66,t-1,6.8,shroud,1)
    rod((-314,y-60.4,t-15),(-313,y-66,t-1),2.2,steel,12,2)
    rod((-314.6,y-58,t-22),(-314,y-60.4,t-14),4.2,red,18,3)
    label(-300,y-72,t,'ON',3,white)
    label(-299,y-58,t,'SAFE',3,white)
    fluted(-280.8,y-64,t,8.6,20,-40)
    for a,b in ((-259.7,-107.8),(-339.8,-50.6),(-260,-52.3)):
        captive(a,y+b,t,3.7)
    two = at([(257.4,-43.4),(269.6,156),(389.6,152.6),(395,91),(390,43),(374,-16),(364,-39)])
    plate_of(two,t)
    # Mode of the windows and the small rotary beside it, in their white line.
    border([(x,v) for x,v in rounded(at([(356,-33),(265,-37),(264,-12),(352,-10)]),3,2)],t-.1,shroud,.6)
    fluted(-331,y-22,t,9.6,24,30)
    for a,b,word in ((-349,-24,'MAN'),(-342,-35.6,'AUTO'),(-317,-36,'NORM'),(-311,-26,'BRT')):
        label(a,y+b,t,word,3.2,white)
    ribbed(-290.8,y-23,t,5.8,15,14,None,.5,pale)
    for a,b,word in ((-291,-36.6,'WPN'),(-275,-29,'AP'),(-275,-18,'IFF'),(-304,-18,'COM')):
        label(a,y+b,t,word,3.2,white)
    window('TOUCH',-320,y+26.5,t,71,62)
    window('PILOT',-323.5,y+108,t,67,61)
    for a,b in ((-262.6,-40),(-381,17),(-383,47.5),(-271,150),(-262.8,40),(-389,116)):
        captive(a,y+b,t,3.4)
    three = at([(276,159.4),(389.6,156),(389.8,201),(289,189),(287,174)])
    plate_of(three,t,panel)
    label(-356,y+165,t,'STORES',3.7,white)
    mini(-359,y+182,t,-1,.4)
    for b,word in ((171,'A/A'),(180,'A/S'),(189,'ALL')):
        label(-340,y+b,t,word,3.2,white)
    # Yellow button that drops the stores.
    u, v = -311,y+176
    lathe(u,v,[(12.4,t-5.4),(13.2,t-6.4),(15.2,t-6.4),(16.4,t-5),(16.4,t+1)],yellow,48)
    disc(u,v,t-5.2,12.6,yellow,3)
    for d,w in ((-4.4,17),(1.4,21),(7,15)):
        case(u,v+d,w,3.4,1.6,t-5.5,t-4,shroud,.2,n=2)
    captive(-383,y+192,t,3.2)
    for pts in (one,two,three):
        scuffs(dice,26,along(pts,.4),t-.14,worn,(.15,.6))


def right(y, t):
    at = lambda pts: [(a,y+b) for a,b in pts]
    dice = random.Random(4)
    one = at([(253.6,-109),(299,-104),(351,-47),(372,4),(263,-1.4)])
    plate_of(one,t)
    # Guarded switch in black and yellow: how the controls behave in a spin.
    label(277,y-91,t,'NORM',3.7,white)
    label(279,y-49,t,'SPIN',3.7,white)
    striped(295,y-70.5,t-1,35,25)
    case(295,y-70.5,18,17,2,t-1.8,t,shroud,.3,n=2)
    mini(295,y-69,t-1.6,.8,0,16)
    case(323,y-72,7,13,1.6,t-6,t,boot,1,n=2)
    case(328,y-42.6,22.5,19.5,1.6,t-1.6,t+1,boot,.8,n=2)
    case(328,y-42.6,18,15,1,t-1.8,t+1,shroud,.1,n=2)
    fluted(295,y-31,t,9.6,18,20)
    label(272,y-31,t,'VOL',3.2,white)
    # Panel of warnings: dark words until something fails.
    grid = [('FUEL','FUEL',AMBER),('OXY','OXY',AMBER),('BINGO','BINGO',AMBER),('FCS','FCS',AMBER),('GAIN','GAIN',AMBER),('HYD','HYD',RED),('GEN L','GEN L',AMBER),('GEN R','GEN R',AMBER),('HOOK','HOOK DOWN',GREEN)]
    for i,(word,name,rgb) in enumerate(grid):
        u, v = 322+(i%3)*16.4, y-21+(i//3)*10
        case(u,v,15.2,8.8,.8,t-.9,t+1,boot,.4,n=2)
        label(u,v,t-1,word,3.1,bulb('CAUTION '+name,rgb,.13,1.0))
    for a,b in ((259.7,-104),(262.4,-6),(364,-3)):
        captive(a,y+b,t,3.7)
    two = at([(264.7,3),(372.4,6.4),(389,75),(387.6,121),(263,117),(256.4,91)])
    plate_of(two,t)
    window('STANDBY',318,y+57.6,t,71,62)
    # Setting of the altimeter: a knob with a white ring, the pushes beside it.
    lathe(291,y+102,[(5,t-3.1),(8,t-3),(8.4,t+.4)],boot,28)
    lathe(291,y+102,[(.05,t-14),(5,t-13.6),(6.4,t-12),(6.8,t-2)],boot,28)
    lathe(291,y+103,[(4.2,t-14.6),(4.6,t-15),(6,t-15),(6.2,t-13)],white,28)
    case(311,y+103,17,9.4,1,t-1.4,t+1,shroud,.3,n=2)
    case(311,y+103,15,7.6,1,t-3.4,t+1,white,.8,n=2)
    label(311,y+103,t-3.5,'STD',3.7,shroud)
    case(353,y+105.6,17,9.4,1,t-1.4,t+1,shroud,.3,n=2)
    case(353,y+105.6,15,7.6,1,t-3.4,t+1,dark_key,.8,n=2)
    label(353,y+105.6,t-3.5,'TEST',3.4,white)
    for a,b in ((262.7,12),(369,16.6),(265.4,104),(383.6,113.4),(272,113)):
        captive(a,y+b,t,3.3)
    three = at([(265,121),(389,125),(388,203),(290,201),(287.6,188),(267,172)])
    plate_of(three,t,panel)
    case(336.6,y+131,72,8.6,4,t-1.2,t+1,frame,.8)
    case(336.6,y+131,62,4.6,2.2,t-1.5,t+1,shroud,.2)
    case(281,y+145,16.4,14,1.2,t-1.2,t+1,boot,.6,n=2)
    case(281,y+145,13.6,11.2,1,t-3.2,t+1,seal,.8,n=2)
    label(281,y+145,t-3.3,'DAY\nNIGHT',3,white)
    push(279,y+163,t,5.6,boot)
    window('ENGINE',337.5,y+170.4,t,70,60)
    captive(271,y+128,t,3.2)
    captive(271,y+171.4,t,3.2)
    for pts in (one,two,three):
        scuffs(dice,26,along(pts,.4),t-.14,worn,(.15,.6))


# --- Coaming ------------------------------------------------------------------------------------------
def from_plane(a, b, d, y0, z0, turn_):
    """A point of a leaned panel, `d` in front of it (negative), in the pilot's frame."""
    c, s = cos(turn_), sin(turn_)
    return Vector((a,y0+b*c+d*s,z0-b*s+d*c))


FOOT = [(0,262,905),(120,262,890),(230,268,840),(330,284,745),(404,304,630),(446,327,520),(462,339,440),(468,344,372)] # Where the windscreen stands.


def even(points, n):
    """The same path in `n` points at equal distances."""
    points = [Vector(p) for p in points]
    total = sum((q-p).length for p,q in zip(points,points[1:]))
    out = [p for p,_ in spaced(points,total/(n-1)*.99999)][:n-1]
    return out+[points[-1]]


def coaming():
    """Edge of the panels from the shield down to the boards at the sides, and the deck beyond it."""
    across_ = [from_plane(a,-117.4,-5,SIDE_Y,SIDE_Z,SIDE_LEAN) for a in (0,252)]+[Vector((263,160,500))]
    down_ = [from_plane(a,b,d,TURN_Y,TURN_Z,TURN_LEAN) for a,b,d in ((283,-125,4),(331,-76,0),(365,-42.5,-1),(388,-16,-1),(401,59,0))]
    for s in (-1,1):
        put = lambda p: Vector((s*p[0],p[1],p[2]))
        edge = even([Vector(p) for p in rounded([put(p) for p in across_+down_],16,5,False)],52)
        # Rolled edge of the sheet, then its weather seal.
        tube(edge,3.4,frame,10)
        lay = [p+Vector((s*2.4,-1.4,5.4)) for p in edge]
        tube(lay[20:],3.6,seal,8)
        n = len(edge)
        foot = even(smooth([put(p) for p in FOOT],7),n)
        rows = []
        for t,sag in ((0,0),(.05,2),(.2,13),(.42,20),(.7,13),(1,0)):
            rows.append([p.lerp(q,t)+Vector((0,1+sag*(1-min(1,i/(n*.8)))**.5,2)) for i,(p,q) in enumerate(zip(edge,foot))])
        skin(rows,hood,True,Vector((0,-1,-.1)))
        # Its lining, for whoever looks up under the edge.
        skin([[p+Vector((0,2.4,3)) for p in row] for row in rows[:4]],panel,True,Vector((0,1,-.1)))
        dice = random.Random(60+s)
        # Seams and rivets of the deck.
        for k in (2,3):
            seam = [p+Vector((0,-.8,0)) for p in rows[k][2:-3]]
            tube(seam,.8,shroud,6)
            for p in seam[2::4]:
                dome(p+Vector((0,-.2,-7)),Vector((0,-1,-.1)),2.6,steel,.4,10)
        for _ in range(46):
            i = dice.randrange(12,n-2)
            p, q = edge[i], edge[i+1]
            c = p.lerp(q,dice.random())
            u = (q-p).normalized()
            out = (-c).normalized()
            r = dice.uniform(.3,1.1)
            c = c+out*3.55
            w = u.cross(out)
            start = len(verts)
            verts.extend(tuple(c+u*r*dice.uniform(2,5)*k+w*r*m) for k,m in ((-1,-.5),(1,-.6),(1.3,.4),(-.8,.6)))
            tile_ = [start,start+1,start+2,start+3]
            a, b, d = (Vector(verts[j]) for j in tile_[:3])
            face_ids(tile_ if (b-a).cross(d-a).dot(out) > 0 else tile_[::-1],worn)
        # Flat steel stay on the shield beside the glass.
        solid([[(s*a,b,c) for a,c in ((138,532),(196,528),(204,536),(204,552),(138,556))] for b in (143.5,146.6)],steel)
        for a in (150,190):
            dome(Vector((s*a,143.6,541)),Vector((0,-1,0)),2.8,alloy)
    # Ceiling of the well for the legs, closed to the back of the panel.
    solid([[(a,y,z) for y,z in ((342,470),(330,1062),(318,1062),(318,470))] for a in (-316,316)],panel)


# --- Head-up display -----------------------------------------------------------------------------------
PANE = [(0,-83),(79.6,-83),(151,-15.4),(148,42),(112,152),(0,152)]


def combiner():
    half = PANE[1:-1]
    outline = [(-x,y) for x,y in half[::-1]]+half
    with leaned(0,FAR,-RAKE):
        z = FAR
        slab_of(outline,z-1.8,z+1.8,glass)
        # Thin dark strip over the free edges.
        top = [(-148.2,46),(-151,-15.4),(-79.6,-83),(79.6,-83),(151,-15.4),(148.2,46)]
        out = []
        for i,p in enumerate(top):
            a, b = Vector(top[max(i-1,0)]), Vector(top[min(i+1,len(top)-1)])
            u, v = (Vector(p)-a), (b-Vector(p))
            u, v = (u if u.length else v).normalized(), (v if v.length else u).normalized()
            m = Vector((u.y+v.y,-u.x-v.x)).normalized()
            out.append(m/max(.5,m.dot(Vector((u.y,-u.x)))))
        row = lambda grow, d: [(p[0]+o.x*grow,p[1]+o.y*grow,z+d) for p,o in zip(top,out)]
        shape = [row(-.7,-1.9),row(-.6,-2.5),row(.8,-2.6),row(1.2,-2),row(1.2,2.6),row(-.6,2.6),row(-.7,1.9)]
        n = len(top)
        for a,b in zip(shape,shape[1:]):
            first = len(verts)
            verts.extend(a+b)
            k = shape.index(a)
            across = [(-1,0),(0,-1),(.3,-1),(1,-.4),(1,0),(0,1),(-1,0)][k] # Out of the strip: beside the glass, toward the pilot.
            for j in range(n-1):
                o = (out[j]+out[j+1])/2
                tile([first+j,first+j+1,first+n+j+1,first+n+j],rim,False,Vector((o.x*across[0],o.y*across[0],across[1])))
    # Pierced plates at both sides: broad at the foot, drawn in to the clamp of the glass.
    for s in (-1,1):
        a, b, d = Vector((s*145,39,551)), Vector((s*164.6,41,553)), Vector((s*116.6,128,501))
        flat = ((b-a).cross(d-a)).normalized()
        c = Vector((s*152,148,560))
        c -= flat*flat.dot(c-a)
        flat = flat if flat.dot(-(a+b+c+d)/4) > 0 else -flat
        thick = 5
        far_ = Vector((0,6,34))
        near = [a,b,c,d]
        solid([[tuple(p+flat*1.2) for p in near],[tuple(p-flat*thick) for p in near]],posts)
        # The web that goes forward from its outer edge, and the ribs.
        solid([[tuple(p) for p in (b,c,c+far_,b+far_)],[tuple(p+Vector((-s*4,0,0))) for p in (b,c,c+far_,b+far_)]],posts)
        cut_ = lambda u, v, lift=1.5: a.lerp(b,u).lerp(d.lerp(c,u),v)+flat*lift
        for u,v0,v1,w in ((.36,.30,.62,.10),(.74,.40,.66,.05)):
            hole = [cut_(u-w,v0),cut_(u+w*.6,v0-.03),cut_(u+w,v1-.03),cut_(u-w*.2,v1)]
            start = len(verts)
            verts.extend(tuple(p) for p in hole)
            i, j, k = hole[:3]
            ids = list(range(start,start+4))
            face_ids(ids if (j-i).cross(k-i).dot(flat) > 0 else ids[::-1],shroud)
        for u,v in ((.5,.12),(.42,.80),(.70,.86)):
            dome(cut_(u,v,1.2),flat,2.4,steel,.5,12)
        dice = random.Random(80+s)
        edges_ = [(a,d),(a,b),(b,c)]
        for _ in range(34):
            p, q = dice.choice(edges_)
            m = p.lerp(q,dice.random())
            m = m+((a+b+c+d)/4-m).normalized()*dice.uniform(.3,1.4)+flat*1.34
            u = (q-p).normalized()
            w = flat.cross(u)
            r = dice.uniform(.2,.8)
            start = len(verts)
            verts.extend(tuple(m+u*r*dice.uniform(1.4,4)*k+w*r*e) for k,e in ((-1,-.5),(1,-.6),(1.3,.4),(-.8,.6)))
            i, j, k = (Vector(verts[start+h]) for h in range(3))
            ids = list(range(start,start+4))
            face_ids(ids if (j-i).cross(k-i).dot(flat) > 0 else ids[::-1],worn)


def projector():
    """Roof of the head-level display: the lens in its well behind the foot of the glass."""
    top = from_plane(0,-126,24,HEAD_Y,HEAD_Z,HEAD_LEAN)
    slope = lambda z: top.y+3+(z-top.z)*.33
    cover = lambda x0, x1, z0, z1, lift, coat: solid([[(x,slope(z)-lift,z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))],[(x,slope(z)+14,z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]],coat)
    cover(-117,117,top.z-4,588,0,casing)
    cover(-112,112,588,612,1,frame)
    cover(-112,-76,612,700,1,frame)
    cover(76,112,612,700,1,frame)
    cover(-112,112,700,760,1,frame)
    solid([[(x,slope(z)+9,z) for x,z in ((-78,610),(78,610),(78,702),(-78,702))],[(x,slope(z)+16,z) for x,z in ((-78,610),(78,610),(78,702),(-78,702))]],shroud)
    ring_ = [(66*cos(i*tau/48),656+38*sin(i*tau/48)) for i in range(48)]
    solid([[(x,slope(z)+6,z) for x,z in ring_],[(x,slope(z)+12,z) for x,z in ring_]],lens)
    for s in (-1,1):
        for z in (604,656,708,748):
            dome(Vector((s*94,slope(z)-1,z)),Vector((0,-1,.3)),2.8,steel,.5,12)


side_displays()
head_level()
quarters()
coaming()
projector()
combiner()

build('Rafale instruments', 'models/interior/rafale_front.glb', 'Rafale', (-.55,-.95), lit=True)

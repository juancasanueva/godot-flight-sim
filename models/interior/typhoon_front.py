"""Eurofighter Typhoon front: pale plate with three displays and their window keys, the head-up panel
with its data window, the dark panels at both sides under the shield, a data entry panel and a radio
panel turned toward the pilot, and the wide glass of the head-up display on its two arms.

Run from repo root in Blender. Coordinates are those of front_kit.py. The words on the window keys
are live: typhoon.gd lays them over the keys, so KEY, SIDE, PITCH, DROP and LOW stand there too.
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
from canopy_kit import smooth, skin, tube, dome

front_kit.PRINTED = True

for coat,rgb in [(frame,'7a8285'),(rim,'5b5e61'),(screw,'8b8a85'),(panel,'3c3e41'),(hood,'3b3d3c'),(boot,'2b2c2e'),(black,'2a2b2d'),(face,'111213'),
        (key,'94999b'),(alloy,'b7b7b2'),(caution,'8b641f'),(red,'b03a22'),(yellow,'cf9a1e'),(white,'dcddd6'),(ivory,'d2d4cc')]:
    recolor(coat,rgb)
steel = paint('Phosphate', '7d7f7e', .11, .5, .42)
pale = paint('Knobs', '54585a', .14, .1, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
worn = paint('Machined edges', 'b9bab6', .10, .5, .4)
dark_key = paint('Legend caps', '1b1d20', .06, .0, .28)
slate = paint('Unit frame', '5d6267', .11, .2, .55)
charcoal = paint('Side panels', '4a4d50', .08, .1, .55)
posts = paint('Combiner posts', '7d8183', .08, .4, .42)
clamp_ = paint('Seat castings', '2f3032', .05, .2, .5)
binding = paint('Trim', '1f2022', .05, .0, .9)
orange = paint('Orange band', 'b9551f', .10, .0, .8)
lens = paint('Flood lens', '3a5148', .1, .0, .25)
ember = paint('Vermilion glass', '3a1512', .05, .0, .3)
wire = paint('Braided sleeve', '2c2e30', .05, .0, .9)
bronze = paint('Primer', '57524a', .06, .2, .6)
plate_ = paint('Phosphor', '15201a', .05, .0, .3)
print_ = paint('Stencils', 'c9cbc4', .3, .0)
GREEN, AMBER, RED = '46d24a', 'd8902a', 'd8452c'

# The displays: middles, and how much those at the sides turn toward the pilot.
SIDE_X, SIDE_Y, SIDE_Z, TOE = 231, 335, 664, radians(4)
MID_Y, MID_Z, MID_LEAN = 407, 653, radians(8)
GLASS = 158.8
KEY, SIDE, PITCH, DROP, LOW, STEP = 17.4, 96, 28.7, 4, 97, 25.5
# The head-up panel, the dark panels under the shield, and those that face the pilot from the sides.
HUP_Y, HUP_Z, HUP_LEAN = 190, 605, radians(8)
WING_Y, WING_Z, WING_LEAN = 232, 652, radians(12)
CHEEK_X, CHEEK_Y, CHEEK_Z, CHEEK = 372, 313, 620, radians(36)
# Middle of the combiner; its top leans toward the pilot.
EYE_Y, FAR, RAKE = -10, 590, radians(18)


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


def window_key(x, y, z, a=KEY, b=None, ink=None):
    """Black key with a dark glass, in its thin metal rim. Its words are live."""
    b = b or a
    case(x,y,a+4.6,b+4.6,3,z-.7,z+2,boot,.5,n=2)
    hoop(x,y,a+.8,b+.8,2.2,.7,z-2,2.4,bronze,2)
    case(x,y,a,b,2,z-3.2,z+1,black,.9,n=2)
    case(x,y,a-3.2,b-3.2,1.2,z-3.4,z-3,dark_key if ink is None else ink,.15,n=2)


def word_key(x, y, z, word, w=19.6, h=12.4, turn=0, size=4.7):
    """Black key with an engraved word."""
    with rolled(x,y,turn):
        case(x,y,w+2.2,h+2.2,1.6,z-.4,z+2,shroud,.3,n=2)
        case(x,y,w,h,1.6,z-3.4,z+1,black,1.1,n=2)
        if word:
            label(x,y,z-3.5,word,size,white)


def turn_knob(x, y, z, r=10.4, long=14, color=None, angle=0, ribs=24, mark=True):
    """Knob with a fine milled skirt and a domed end."""
    color = pale if color is None else color
    disc(x,y,z-.8,r+2,shroud,2)
    rows = []
    for d,k,deep in [(long,.62,0),(long-.5,.80,0),(long-1.8,.93,.02),(long-3,.95,.06),(2.4,1,.06),(1.6,1.04,0),(0,1.04,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*ribs)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*ribs)),z-d) for i in range(2*ribs)])
    loft(rows,color,True)
    if mark:
        u, v = way(angle)
        line(x+u*r*.2,y+v*r*.2,x+u*r*.62,y+v*r*.62,z-long-.2,white,1.1)
        line(x+u*r*.98,y+v*r*.98,x+u*r*1.03,y+v*r*1.03,z-3,white,1.4)


def fillets(x, y, w, h, r, z, color):
    """The glass has round corners: cover those of its square window."""
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        a, b = x+u*(w/2-r), y+v*(h/2-r)
        arc_ = [(a+u*r*cos(t*tau/24),b+v*r*sin(t*tau/24)) for t in range(7)]
        tip = (x+u*(w/2+.4),y+v*(h/2+.4))
        start = len(verts)
        verts.extend([(*p,z) for p in arc_]+[(*tip,z)])
        for i in range(6):
            face_ids([start+i,start+i+1,start+7] if u*v > 0 else [start+i+1,start+i,start+7],color)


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
        face_ids(range(start,start+k),color)


def latch(x, y, z):
    """Steel ball lock on its oval plate."""
    casting([(x+25*cos(i*tau/24)*(1+.12*cos(2*i*tau/24)),y+11.5*sin(i*tau/24)) for i in range(24)],z-2,8,steel,1)
    for s in (-1,1):
        rod((x+s*17,y+1,z-5.4),(x+s*17,y+1,z-1),3.6,alloy,6)
        disc(x+s*17,y+1,z-6,1.8,steel,1)
    lathe(x,y,[(6,z-7),(8.4,z-8),(10.4,z-7),(10.8,z-1)],steel,28)
    lathe(x,y,[(.05,z-11),(3.4,z-10.4),(5.4,z-8.6),(6.2,z-6),(6.4,z-2)],alloy,24)


# --- Displays -----------------------------------------------------------------------------------
def display(name, x, y, near):
    """Pale case, 17 window keys, two knobs and two rockers around a square glass."""
    case(x,y+8,216,206,(9,9,24,24),near,near+32,frame,2.2,n=5)
    # The rails that carry the keys stand a little lower than the rim around the glass.
    hoop(x,y,GLASS+5,GLASS+5,10,3.2,near-1.6,3,frame,5)
    hoop(x,y,GLASS+1.2,GLASS+1.2,8.5,2,near-1.2,3,boot,5)
    screen(name,x,y,near-.45,GLASS,GLASS,crt)
    fillets(x,y,GLASS,GLASS,8.6,near-.62,shroud)
    for s in (-1,1):
        for i in range(6):
            v = y+DROP+(i-2.5)*PITCH
            window_key(x+s*SIDE,v,near)
            if i < 5:
                head(x+s*(SIDE+(9.4 if i%2 else -9.2)),v+PITCH/2,near,1.6)
        turn_knob(x+s*94.5,y+LOW+2.4,near,angle=-30*s)
        # Rocker with its two signs, and the word that runs up beside it.
        case(x+s*69.6,y+LOW,11.4,20.4,2,near-.3,near+2,shroud,.3,n=2)
        case(x+s*69.6,y+LOW,9.4,18.4,1.6,near-2.4,near+1,pale,.9,n=2)
        label(x+s*69.6,y+LOW-5,near-2.5,'+',5.4,shroud)
        label(x+s*69.6,y+LOW+5,near-2.5,'-',5.4,shroud)
        label(x+s*79.4,y+LOW-1,near,'CRS' if s < 0 else 'BRT',3.4,white,-tau/4)
    for i in range(5):
        window_key(x+(i-2)*STEP,y+LOW,near)
    # Slide switch over the glass.
    case(x,y-88.6,24,5.4,1.6,near-.2,near+2,shroud,.2,n=2)
    case(x+5,y-88.6,5,8,1,near-3.4,near+1,pale,.8,n=2)
    label(x-20,y-88.6,near,'OFF',4,white)
    label(x+19,y-88.6,near,'ON',4,white)
    for s in (-1,1):
        head(x+s*48,y-89,near,2)
    dice = random.Random(name)
    def rim_place(d):
        t = d.choice([0,0,1,2,3])
        if t < 2:
            return x+d.uniform(-70,70), y+110.4-d.random()*.9, d.uniform(1.4,4), 0
        s = -1 if t == 2 else 1
        return x+s*(107.2-d.random()*.8), y+d.uniform(-60,86), d.uniform(1.4,4), tau/4
    scuffs(dice,46,rim_place,near-.12,worn,(.25,.8))


def board():
    """The pale plate behind the displays, and what is fixed to its lower edge."""
    half = [(0,238),(352,238),(358,262),(358,444),(346,466),(328,478),(184,478),(160,482),(141,496),(126,524),(114,541),(100,546),(0,546)]
    outline = [(-x,y) for x,y in half[:0:-1]]+half
    outline = [p for i,p in enumerate(outline) if p != outline[i-1]]
    slab_of(rounded(outline,7,3),678,686,frame)
    back = [(0,122),(150,130),(300,204),(350,236),(398,262),(398,470)]
    slab_of([(-x,y) for x,y in back[::-1]]+back,704,709,shroud)
    with leaned(MID_Y,MID_Z,MID_LEAN):
        display('CENTRE',0,MID_Y,MID_Z)
    for s,name in ((-1,'LEFT'),(1,'RIGHT')):
        with turned(s*SIDE_X,SIDE_Z,s*TOE):
            display(name,s*SIDE_X,SIDE_Y,SIDE_Z)
    # Raised pads between the displays, with the screws of the plate.
    for s in (-1,1):
        case(s*133,472,34,46,6,672,680,frame,1.6)
        for x,y,r in ((s*133,458,3.4),(s*133,484,3.4),(s*338,456,3),(s*118,528,3)):
            head(x,y,672 if abs(x) == 133 else 678,r)
        case(s*116,336,14,56,3,674,680,frame,1.2)
        head(s*116,322,674,2.6)
        head(s*116,352,674,2.6)
    latch(-217,461,676)
    latch(214,461,676)
    # Hook, in its yellow plate.
    x, y, z = -264, 464, 674
    lathe(x,y,[(.05,z-3),(15.4,z-3),(17,z-1.8),(17.4,z),(17.4,z+6)],yellow,40)
    for a in range(0,360,45):
        u, v = way(a+12)
        line(x+u*12,y+v*12,x+u*16.6,y+v*16.6,z-3.4,boot,3)
    window_key(x,y,z-3,13)
    label(x,y,z-6.6,'HOOK',5,lamp('HOOK',GREEN))
    # Steering key at its right, in a tongue of the plate.
    casting(rounded([(-184,450),(-132,450),(-126,460),(-140,475),(-176,475),(-190,462)],6,3),672,12,frame,1.4)
    window_key(-166,461,672,15)
    label(-166,461,668.4,'FRNT',5,lamp('FCS',GREEN))
    label(-145,461,672,'FCS\nCONT',4,white)
    # At the right: a slotted bracket, the key of the ladder and two bolts.
    casting([(168+30*cos(i*tau/24),461+10*sin(i*tau/24)) for i in range(24)],675,6,frame,1.2)
    disc(168,461,674,5.4,shroud,2)
    rod((168,461,672),(168,461,676),3.4,steel,16)
    for u in (-20,20):
        head(168+u,461,675,3)
    casting(rounded([(246,447),(302,447),(302,468),(290,477),(258,477),(246,468)],5,3),672,12,frame,1.4)
    case(262,462,22,25,2,662,676,slate,1.4)
    window_key(262,462,662,14)
    label(262,462,658.4,'STOW',4.4,lamp('LADDER',GREEN))
    label(287,460,672,'LADDER',4,white)
    for s in (-1,1):
        lathe(s*340,470,[(.05,662),(5,662),(6.4,663),(7,667),(7,680)],alloy,24)
        rod((s*340,470,661.4),(s*340,470,663),3,shroud,6)
    # Attention getters between the displays and the head-up panel.
    for s in (-1,1):
        case(s*113,295,16.4,22,2.6,654,680,frame,1.6)
        hoop(s*113,293.4,12.4,12.4,2,1.2,652,3,alloy,3)
        case(s*113,293.4,12,12,1.6,651.2,654,shroud,.4,n=2)
        case(s*113,293.4,10.4,10.4,1.2,650.8,653,caution,.4,n=2)


# --- Head-up panel ------------------------------------------------------------------------------
def thumb_wheel(x, y, z, h):
    """Edge of a knurled wheel that stands out of its slot."""
    case(x,y,11,h+4,1.4,z-.4,z+2,shroud,.3,n=2)
    R = h*.62
    deep = R*cos(.92)
    rod((x-4,y,z+deep-2),(x+4,y,z+deep-2),R*.95,boot,40)
    n = int(h/2.3)
    for j in range(n):
        a = (j-(n-1)/2)*1.7/n
        first = len(verts)
        box(0,0,-.4,8.4,1.3,3,slate,.3,bevel=.4)
        c, d = cos(a), sin(a)
        for q in range(first,len(verts)):
            p = verts[q]
            verts[q] = (x+p[0],y+R*sin(a)+p[1]*c-p[2]*d,z+deep-2-R*cos(a)+p[2]*c+p[1]*d)


def readout(x, y, z, w, h):
    """Dark window of a line of figures."""
    case(x,y,w+2.4,h+2.4,1,z-.8,z+1,boot,.4,n=2)
    case(x,y,w,h,.8,z-1,z,shroud,.1,n=2)


def upfront():
    with leaned(HUP_Y,HUP_Z,HUP_LEAN):
        Z = HUP_Z
        # Metal housing with the five keys of the head-up display.
        top = rounded([(-125,87),(125,87),(125,114),(112,126),(-112,126),(-125,114)],7,4)
        casting(top,Z-9,64,rim,2.4)
        for i in range(-2,3):
            window_key(i*31,106,Z-9,19)
        for s in (-1,1):
            head(s*84,104,Z-9,3)
            lathe(s*108,113,[(5.6,Z-9.3),(6.4,Z-9.8),(7.2,Z-9.2)],slate,24)
            disc(s*108,113,Z-9.2,5.6,shroud,1)
            head(s*108,113,Z-9.4,3)
            # Boss that carries an arm of the glass.
            for a,b,r,c in ((120,139,14,rim),(139,142,11.6,posts),(142,145,5,alloy)):
                rod((s*a,101,Z+6),(s*b,101,Z+6),r,c,28)
            case(s*122,104,16,30,4,Z-6,Z+30,rim,2)
            head(s*121,96,Z-6,2.6)
        # Data window with three keys at each side.
        body = rounded([(-106,126),(106,126),(106,199),(-106,199)],4,3)
        casting(body,Z-2,74,panel,1.6)
        hoop(0,161,108,60,2.4,3,Z-4.4,4,boot)
        screen('DATA',0,161,Z-2.4,106,58,crt)
        for s in (-1,1):
            for i in range(-1,2):
                y = 161+i*20.5
                case(s*82,y,25,15.6,2,Z-4.4,Z,boot,1,n=2)
                case(s*82,y,21.6,12.4,1.4,Z-4.7,Z-3,shroud,.3,n=2)
                case(s*82,y+2.6,19.4,3.8,.6,Z-4.9,Z-4,ember,.2,n=2)
            head(s*64,130,Z-2,1.9)
            head(s*64,193,Z-2,1.9)
            head(s*100,130,Z-2,1.9)
            head(s*100,194,Z-2,1.9)
        # Engines, fuel and radios. The figures and the green arcs are live.
        low = rounded([(-106,199),(106,199),(106,250),(97,259),(95,284),(89,291),(-89,291),(-95,284),(-97,259),(-106,250)],4,3)
        casting(low,Z,72,panel,1.6)
        line(-104,199.6,104,199.6,Z-.2,shroud,1)
        for s in (-1,1):
            for y in (213,237):
                thumb_wheel(s*100,y,Z,20)
            lathe(s*41,232,[(16.6,Z-.2),(17.4,Z-1.4),(18.6,Z-1),(19,Z+1)],boot,40)
            disc(s*41,232,Z-.4,16.8,shroud,.6)
            head(s*86,228,Z,1.8)
        for x,y,word in ((-81,212,'BRT'),(-81,241,'BAL'),(81,212,'CON'),(81,241,'DEP'),(-65,214,'NL'),(17,212,'NL'),(-14,209,'FWD'),(-13,223,'REAR'),(-1,235,'TOTAL')):
            label(x,y,Z,word,4.1,white)
        readout(10,209,Z,19,9)
        readout(10,223,Z,19,9)
        readout(1,246,Z,27,10)
        line(-46,257,72,257,Z-.2,white,.8)
        for x,word in ((-37,'RAD 1'),(43,'RAD 2')):
            label(x,262,Z,word,4,white)
            readout(x,274,Z,38,16)
            readout(x+30,274,Z,15,11)
        for x in (-70,9):
            turn_knob(x,277,Z,11.6,17,boot,30,26)
            lathe(x,277,[(13,Z+.2),(13.2,Z-1.2),(14,Z-1)],slate,32)


# --- Dark panels under the shield ----------------------------------------------------------------
# Upper edge of the right one, from the head-up panel outwards.
SLOPE = [(100,103),(118,103),(154,112),(302,184),(350,213),(354,232)]
WORDS = [('CLM',-206,156),('ATK',-181.5,156),('APP',-156.5,156),('MIDS',-228,181),('NAV',-251,195.4),('AIDS',-227,195.4),('NIS',-273,209.8),('INT',-249.5,209.8),('XPDR',-225,209.8),
    ('A/S',-340,224.2),('XMIT',-318,224.2),('RAD1',-295,224.2),('RAD2',-271.4,224.2),('DAS',-248,224.2),('MISC',-224.6,224.2)]
CLIMB = -.475 # The keys along the upper edge rise to the right.


def wing(s):
    """Outline of one side."""
    return right_way(rounded([(s*x,y) for x,y in SLOPE+[(354,236),(100,236)]],6,3))


def panels():
    with leaned(WING_Y,WING_Z,WING_LEAN):
        Z = WING_Z
        for s in (-1,1):
            casting(wing(s),Z,18,panel,1.8)
            # Sunk screws in notches of the edge.
            for x,y in ((236,155),(300,187),(196,134)):
                rod((s*x,y+2,Z-.3),(s*x,y+2,Z+3),4.6,shroud,20)
                head(s*x,y+2,Z-.4,2.7)
            for x in (120,346):
                head(s*x,231,Z,2.2)
            # Small lights over the inner end.
            case(s*175,119,46,25,4,Z-9,Z+30,charcoal,2)
            head(s*194,119,Z-9,1.8)
        for word,x,y in WORDS:
            word_key(x,y,Z,word,20,12)
        for word,x,y in (('HDG',-293,191.4),('TRK',-272.6,180.8),('ALT',-252,170.2),('',-231,159.6)):
            word_key(x,y,Z,word,20,12,CLIMB)
        word_key(-316,206,Z,'AP\nAT',15,22,CLIMB)
        for i in range(4):
            for j in range(3):
                window_key(-201.6+i*23.6,175+j*22,Z,18,17)
        # Angle of attack: three lenses in a row.
        for i,(name,rgb) in enumerate((('AoaLow','d2a42c'),('AoaOnSpeed','3fd05a'),('AoaHigh','d8452c'))):
            case(-183+i*11,119,9.4,14,1.4,Z-10,Z-6,shroud,.4,n=2)
            case(-183+i*11,119,7.6,12,1,Z-10.4,Z-8,paint(name,rgb,.4,.0,.4),.4,n=2)
        # Shoot light and the light of the gear at the right.
        for i,(name,rgb) in enumerate((('GEAR UNSAFE',RED),('READY',GREEN))):
            case(164+i*17,119,15,15,1.4,Z-10,Z-6,shroud,.4,n=2)
            case(164+i*17,119,12.8,12.6,1,Z-10.4,Z-8,bulb(name,rgb,.3,.5),.4,n=2)
        # Standby instrument in its own thick frame.
        casting(cut(166,185,100,92,14,14,14,14),Z-12,30,charcoal,2.6)
        hoop(166,184,70,66,3,3,Z-13.4,3,boot)
        screen('STANDBY',166,184,Z-12.4,68,64,crt)
        for u in (-43,43):
            for v in (-32,32):
                head(166+u,185+v,Z-12,2)
        window_key(233,208,Z,18)
        label(233,211,Z-3.7,'EMGY',4.4,lamp('EMGY',GREEN))
        window_key(261,208,Z,18)
        line(251.6,208,270.4,208,Z-3.8,boot,.8)
        line(224,223,240,223,Z-.2,white,.7)
        line(254,223,270,223,Z-.2,white,.7)
        label(247,223,Z,'XPDR',3.8,white)
        label(306,206,Z,'LOW HT',4,white)
        line(320,205,342,205,Z-.2,white,.8)
        line(342,205,342,212,Z-.2,white,.8)
        readout(307,217,Z,27,10)
        turn_knob(341,221,Z,6.6,11,boot,40,16)


# --- Panels turned toward the pilot ---------------------------------------------------------------
def cheeks():
    with turned(-CHEEK_X,CHEEK_Z,-CHEEK):
        X, Y, Z = -CHEEK_X, CHEEK_Y, CHEEK_Z
        casting(rounded([(X-34,Y-98),(X+46,Y-98),(X+46,Y+98),(X-46,Y+98),(X-46,Y-72)],4,3),Z,40,slate,1.8)
        for u,v in ((-28,-92),(41,-92),(41,-2),(-41,-2),(-41,92),(41,92),(-41,-66)):
            head(X+u,Y+v,Z,2.2)
        label(X+18,Y-91,Z,'MB',4.4,white)
        readout(X+18,Y-82,Z,23,10)
        turn_knob(X+27,Y-62,Z,8,13,pale,20,18)
        turn_knob(X-30,Y-54,Z,8,13,pale,-30,18)
        label(X-6,Y-80,Z,'DWP',4.2,white)
        readout(X-6,Y-66,Z,21,17)
        word_key(X-9,Y-45,Z,'CHD',20,10,size=4.4)
        word_key(X+18,Y-45,Z,'SWP',20,10,size=4.4)
        case(X,Y-17,60,43,3,Z-2,Z+4,boot,1)
        screen('ENTRY',X,Y-17,Z-2.4,52,35,crt)
        keys = ['1','2','3','A','4','5','6','B','7','8','9','C','.','0','-','D','CLR','<','>','ENT']
        for i,word in enumerate(keys):
            x, y = X-30+i%4*20, Y+14+i//4*18
            case(x,y,17.4,15.4,2,z:=Z-.6,Z+2,boot,.4,n=2)
            case(x,y,14.6,12.6,1.6,z-2.6,Z+1,dark_key,.9,n=2)
            label(x,y,z-2.7,word,6.4 if len(word) == 1 else 4.4,white if len(word) > 1 else print_)
        # Arm that holds it, and the small air outlet below.
        solid([[(X+u,y,z) for u,z in ((-30,Z+38),(30,Z+38),(38,Z+92),(-20,Z+92))] for y in (Y-86,Y+80)],shroud)
    x, y, z = -352, 430, 602
    rod((x,y,z),(x-6,y+6,z+40),17,clamp_,28)
    lathe(x,y,[(10,z-1),(12,z-7),(15,z-8.4),(18,z-7),(19,z+2),(18,z+10)],boot,40)
    disc(x,y,z-3,11,shroud,1)
    for i in range(12):
        u, v = way(i*30)
        line(x+u*3,y+v*3,x+u*12.4,y+v*12.4,z-5,print_,1)
    disc(x,y,z-6,3.6,clamp_,3)
    with turned(CHEEK_X,CHEEK_Z,CHEEK):
        X, Y, Z = CHEEK_X, CHEEK_Y, CHEEK_Z
        casting([(X-42,Y-90),(X-36,Y-98),(X+14,Y-98),(X+42,Y-66),(X+42,Y+70),(X+30,Y+98),(X-34,Y+98),(X-42,Y+86)],Z,40,charcoal,1.8)
        for u,v in ((-35,-90),(9,-91),(-35,-26),(37,-26),(37,40),(-35,64),(-28,91),(24,91)):
            head(X+u,Y+v,Z,2.2)
        label(X-15,Y-90,Z,'TAC',4.2,white)
        case(X-12,Y-78,29,12.4,1.2,Z-.8,Z+1,boot,.4,n=2)
        screen('TACAN',X-12,Y-78,Z-1.1,26,9.6,crt)
        label(X-7,Y-65,Z,'MIDS NET',4.2,white)
        readout(X-20,Y-46,Z,18,25)
        for v,word in ((-54,'A'),(-46,'B'),(-37,'CONT')):
            label(X-1+(4 if len(word) > 1 else 0),Y+v,Z,word,4,white)
        for u,word in ((-25,'NIS'),(-6,'INT'),(20,'XPDR')):
            label(X+u,Y-(23 if u > 0 else 19),Z,word,4,white)
        for u,at in ((-26,8),(-6,-1)):
            slot = [(X+u-4,Y-12),(X+u+4,Y-12),(X+u+4,Y+50),(X+u+9,Y+50),(X+u+9,Y+58),(X+u-4,Y+58)]
            casting(slot,Z-.2,2,shroud,.2)
            case(X+u,Y+at,7,10,1,Z-6,Z+1,pale,1,n=2)
            line(X+u-2.4,Y+at,X+u+2.4,Y+at,Z-6.2,shroud,1)
            line(X+u+11,Y+6,X+u+11,Y+36,Z-.2,white,.9)
        readout(X+18,Y+22,Z,17,78)
        solid([[(X-u,y,z) for u,z in ((-30,Z+38),(30,Z+38),(38,Z+92),(-20,Z+92))] for y in (Y-86,Y+80)],shroud)


# --- Shield ----------------------------------------------------------------------------------------
def shield():
    dice = random.Random(2000)
    lean = lambda x,y: (x,WING_Y+(y-WING_Y)*cos(WING_LEAN),WING_Z-(y-WING_Y)*sin(WING_LEAN))
    path = [Vector(lean(x,y)) for x,y in rounded(SLOPE,9,4,False)]
    for s in (-1,1):
        turn = lambda p: Vector((s*p.x,p.y,p.z))
        # Bound edge of the shield, a little ahead of the panel.
        edge = [turn(p+Vector((0,-2.6,-2))) for p in path]
        tube(edge,3.4,binding,10)
        # Roof: each station is the edge moved on, drawn in and let down.
        stations = [(0,1,0),(26,1,1),(120,.985,14),(220,.95,31),(330,.88,53),(430,.77,79),(520,.60,108),(570,.42,132)]
        rows = []
        for d,k,fall in stations:
            line_ = [Vector((0,path[0].y-3,path[0].z))]+[p+Vector((0,-4,0)) for p in path]
            rows.append([Vector((s*p.x*k,p.y+fall,path[0].z+d-(path[0].z-p.z)*max(0,1-d/160))) for p in line_])
        skin(rows,hood,True,Vector((0,-1,-.2)))
        # Seams with their fasteners, as on any cover that comes off.
        for r in (2,4):
            seam = [p+Vector((0,-.8,0)) for p in rows[r][1:-1]]
            tube(seam,1.1,shroud,6)
            for p,_ in [(p,0) for p in seam[1::3]]:
                dome(p+Vector((0,-.4,-6)),Vector((0,-1,0)),3.2,steel,.4,12)
        inner = [r[4] for r in rows]
        tube([p+Vector((0,-.8,0)) for p in inner],1.1,shroud,6)
        # Worn corner of the panel below the edge.
        def place(d):
            i = d.randrange(len(path)-1)
            a, b = path[i], path[i+1]
            p = a.lerp(b,d.random())
            return s*p.x, p.y+d.uniform(1.2,2.2), d.uniform(1.6,4), s*atan2(b.y-a.y,b.x-a.x)
        first = len(verts)
        scuffs(dice,60,place,0,worn,(.2,.7))
        for q in range(first,len(verts)):
            x, y, _ = verts[q]
            verts[q] = (x,y,WING_Z-(y-WING_Y)*sin(WING_LEAN)-.35)
        # Wall between the shield and the turned panel.
        wall_ = [[Vector((s*x,y,z)) for x,y,z in ((350,214,656),(392,250,640),(404,330,646),(396,396,660))],
            [Vector((s*x,y,z)) for x,y,z in ((350,214,760),(420,250,760),(430,330,760),(420,396,760))]]
        skin(wall_,hood,False,None)


# --- Head-up display ---------------------------------------------------------------------------------
# Right half of the glass, from the middle of its top to the middle of its foot.
PANE = [(0,-119),(34,-117),(68,-110),(98,-96),(122,-76),(139,-50),(148,-20),(149,8),(143,34),(131,58),(114,79),(94,94),(72,101),(0,102)]
CLAMP = (-17,21) # Between these heights the arms hold it.


def tipped(x, y, d=0):
    """A point of the glass, `d` behind it, in the frame of the panel."""
    c, s = cos(-RAKE), sin(-RAKE)
    return Vector((x,EYE_Y+y*c+d*s,FAR-y*s+d*c))


def combiner():
    half = [tuple(p) for p in smooth([Vector(p) for p in PANE[:-2]],3)]+[PANE[-2],PANE[-1]]
    outline = [(-x,y) for x,y in half[-2:0:-1]]+half # From the left end of the foot over the top.
    with leaned(EYE_Y,FAR,-RAKE):
        Z, Y = FAR, EYE_Y
        slab_of([(x,Y+y) for x,y in outline],Z-1.6,Z+1.6,glass)
        top = [p for p in outline if p[1] < CLAMP[0]+6]
        n = len(top)
        out = []
        for i in range(n):
            a, b = Vector(top[max(i-1,0)]), Vector(top[min(i+1,n-1)])
            u = (b-a).normalized()
            out.append(Vector((u.y,-u.x)))
        # Bright metal strip over its edge.
        row = lambda grow, d: [(p[0]+o.x*grow,Y+p[1]+o.y*grow,Z+d) for p,o in zip(top,out)]
        shape = [row(-1.6,-2.2),row(-1.4,-4.4),row(2.6,-4.6),row(3.6,-3.6),row(3.6,5),row(-1.4,5),row(-1.6,2.2)]
        for a,b in zip(shape,shape[1:]):
            first = len(verts)
            verts.extend(a+b)
            for j in range(n-1):
                face_ids((first+j,first+j+1,first+n+j+1,first+n+j),posts,True)
        # Rubber along the foot.
        foot = sorted(p for p in outline if p[1] > 60)
        tube([Vector((p[0],Y+p[1],Z)) for p in foot],2.6,boot,8)
        for s in (-1,1):
            x = s*150.5
            case(x,Y+2,11,42,3,Z-8,Z+10,clamp_,1.6)
            case(x-s*7,Y+2,8,34,2,Z-6,Z+8,clamp_,1)
            for v in (-12,14):
                head(x,Y+v+1,Z-8,2.2)
            case(x-s*7,Y-4,5,12,1,Z-7,Z-4,lens,.6,n=2)
    # Arms, from the bosses of the head-up panel to the clamps.
    c, sn = cos(HUP_LEAN), sin(HUP_LEAN)
    root = (HUP_Y+(101-HUP_Y)*c+6*sn,HUP_Z-(101-HUP_Y)*sn+6*c)
    for s in (-1,1):
        path = [Vector((s*131,*root)),Vector((s*131,root[0]-14,root[1]-1)),tipped(s*139,70,2),tipped(s*149,44,1),tipped(s*151.5,22,1),tipped(s*151.5,4,1)]
        path = smooth(path,6)
        first = True
        rings_ = []
        for i,p in enumerate(path):
            d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            u = (Vector((1,0,0))-d*d.x).normalized()
            v = d.cross(u)
            t = i/(len(path)-1)
            a, b = 6.8-2*t, 9.4-3.4*t
            rings_.append([p+u*a*cos(k*tau/16)+v*b*sin(k*tau/16) for k in range(16)])
        solid(rings_,posts,True)
        rod((s*122,*root),(s*138,*root),12.4,posts,28)


def projector():
    """What lies behind the head-up panel: a felt strip, the lens and the sensors on the deck."""
    slab = lambda x0, x1, y0, y1, z0, z1, coat: solid([[(x,y,z) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))] for z in (z0,z1)],coat)
    slab(-112,112,88,112,640,662,rim)
    slab(-108,108,86.6,89,644,658,orange)
    for x in (-84,-42,0,42,84):
        slab(x-7,x+7,85.6,88,640,645,steel)
    # Trough with sloping walls, the lens at its bottom.
    for s in (-1,1):
        solid([[(s*x,y,z) for x,y in ((96,91),(112,91),(112,122),(84,122))] for z in (662,800)],clamp_)
        for z in (686,730,774):
            dome(Vector((s*104,91,z)),Vector((0,-1,0)),2.6,steel,.5,12)
        # Heads of the optical sensors, one at each side of the deck.
        x, y, z = s*104, 100, 838
        solid([[(x+u,y+v,d) for u,v in ((-19,-13),(19,-13),(22,14),(-22,14))] for d in (z,z+34)],clamp_)
        case(x,y-1,30,19,2,z-1.4,z+2,shroud,.4)
        case(x,y-1,26,15,2,z-2,z,lens,.5)
        tube(smooth([Vector((x+s*20,y+10,z+20)),Vector((x+s*32,y+14,z+34)),Vector((x+s*40,y+24,z+70))],5),2.8,wire,10)
        rod((s*52,102,826),(s*52,90,826),6,clamp_,16)
        rod((s*52,90,818),(s*52,90,834),6.6,boot,20)
        ring(s*52,90,817.4,5.4,1.6,steel,1,20)
    slab(-112,112,91,122,800,812,clamp_)
    slab(-96,96,118,122,662,800,plate_)
    slab(-60,60,104,120,690,770,shroud)
    slab(-54,54,102.6,104.4,696,764,plate_)
    # Camera in the middle of the deck.
    slab(-17,17,86,112,828,872,clamp_)
    case(0,95,24,14,2,826,830,shroud,.5)
    rod((0,95,820),(0,95,830),6.4,boot,24)
    disc(0,95,819,4.6,lens,2)
    slab(-122,122,110,122,812,900,hood)
    for x in (-112,-34,34,112):
        dome(Vector((x,110,856)),Vector((0,-1,0)),3,steel,.5,12)


board()
upfront()
panels()
cheeks()
shield()
projector()
combiner()

build('Typhoon instruments', 'models/interior/typhoon_front.glb', 'Typhoon', (-.55,-.95), lit=True)

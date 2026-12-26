"""Mirage 2000 front: round dials and green read-outs on a blue-grey panel, the radar display in its
black frame, the head-up display unit with its control panel, the shield around them, the
clock and the pedestal between the legs.

Run from repo root in Blender. Coordinates are those of front_kit.py. The panel is drawn flat and
leans back 18 degrees; places on it were solved from the user's pictures. `seen` gives places of
the upright parts, from pixels of the picture taken from the pilot's seat.
"""
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth, skin, tube, dome, seated

front_kit.PRINTED = True

for coat,rgb in [(frame,'6d7884'),(rim,'5c5f63'),(screw,'6a6862'),(panel,'34373b'),(hood,'3c3f42'),(boot,'222426'),(black,'232528'),(face,'101214'),
        (key,'35383a'),(alloy,'a9a8a2'),(red,'8c2a1c'),(yellow,'c0901c'),(white,'d8dad2'),(ivory,'c9ccc2'),(caution,'8a6a22'),(crt,'0a1613')]:
    recolor(coat,rgb)
enamel = paint('Cockpit enamel', '6a7581', .11, .10, .5)
case_ = paint('Unit frame', '45484c', .11, .12, .5)
satin = paint('Black enamel', '474a4e', .09, .12, .46)
grey = paint('Side panels', '585856', .10, .14, .52)
turned_ = paint('Turned bezel', '212326', .1, .15, .42)
pale = paint('Knobs', '9a9d9c', .14, .05, .5)
chalk = paint('Ivory grips', 'cfd0c8', .16, .0, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
worn = paint('Machined edges', '9a9890', .10, .5, .4)
brass = paint('Brass', '8d7452', .1, .6, .4)
nickel = paint('Nickel', '8c8a82', .1, .5, .38)
guard = paint('Guards', '9c3018', .16, .05, .42)
seal = paint('Rubber', '1f2123', .05, .0, .6)
wrap = paint('Braided sleeve', '55524a', .06, .0, .8)
dark = paint('Print on lights', '1c1e1f', .05, .0, .6)
crimson = paint('Scale red', 'c03a28', .2, .0, .6)
trim_ = paint('Seat castings', '45494d', .07, .25, .5)
hide = paint('Glazed cover', '63666a', .06, .0, .56)
window_ = paint('Lamp glass', '1b322e', .06, .0, .3)
beige = paint('Worn enamel', 'b3aa94', .1, .05, .5)
scratch = paint('Scuffs', '8f9496', .06, .3, .5)
paint('Phosphate', '868c8b', .11, .5, .4)
paint('Engraving', 'c4c8c4', .0, .0, .6)
paint('Padding', '26282a', .05, .0, .66)
line_ = named('Engraving')
GREEN, AMBER, RED, ORANGE, CYAN = '5fe88a', 'e8a032', 'e83c28', 'f08028', '58e0d8'
LEAN = radians(18)
MID, Z = 480, 591 # Hinge of the panel and its surface there.
V = Vector


def seen(u, v, z):
    """Place at depth `z` of a pixel of the picture from the seat."""
    a, b = (u-960)/922, (v-540)/922
    c, s = cos(.2895), sin(.2895)
    k = z/(c-s*b)
    return V((a*k,(s+c*b)*k,z))


def on_panel(x, y, z=Z):
    """Upright place of a point of the flat panel."""
    c, s = cos(LEAN), sin(LEAN)
    return V((x,MID+(y-MID)*c+(z-Z)*s,Z-(y-MID)*s+(z-Z)*c))


# --- Small parts ------------------------------------------------------------------------------------
def domed(x, y, z, r=3.1, color=None):
    """Cross-head screw of the panel on its bright washer."""
    disc(x,y,z-.3,r*1.32,nickel if color is None else color,1)
    disc(x,y,z-.45,r*1.08,shroud,1)
    lathe(x,y,[(.05,z-1.5),(r*.6,z-1.4),(r*.9,z-.9),(r,z+.2)],screw,16)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-1.7,r*1.15,r*.3,.4,shroud,angle=b)


def slot(x, y, z, r=3, color=None, turn=None):
    """Flat slotted screw."""
    disc(x,y,z-.2,r*1.16,shroud,1)
    rod((x,y,z-1.3),(x,y,z),r*.94,alloy if color is None else color,18,r)
    box(x,y,z-1.45,r*1.7,r*.32,.3,shroud,angle=x*7+y*13 if turn is None else turn)


def loop(points, z, w=.6, color=None):
    """Fine painted line around a plate."""
    border(points,z,line_ if color is None else color,w)


def rub(points, z, n, seed, size=(.12,.42)):
    """Bright flakes along an outline."""
    dice = Random(seed)
    lengths = [hypot(c-a,d-b) for (a,b),(c,d) in zip(points,points[1:]+points[:1])]
    for _ in range(n):
        i = dice.choices(range(len(points)),lengths)[0]
        (a,b), (c,d) = points[i], points[(i+1)%len(points)]
        t, turn = dice.random(), atan2(d-b,c-a)
        box(a+(c-a)*t,b+(d-b)*t,z-.05,dice.uniform(1,5),dice.uniform(*size),.08,scratch,angle=turn+dice.uniform(-.08,.08))


def unit_(points, z, deep=14, color=None, edge=1.1, chips=16, seed=1):
    casting(points,z,deep,satin if color is None else color,edge)
    if chips:
        rub(points,z,chips,seed)


def dial(x, y, r, z=Z, lip=1.0, wide=3.6):
    """Round instrument: turned bezel, sunk face and its glass. Gives the depth of its print."""
    lathe(x,y,[(r+.5,z-1),(r+.7,z-5*lip),(r+1.2,z-6.2*lip),(r+wide*.55,z-6.6*lip),(r+wide*.86,z-5.6*lip),(r+wide,z-3),(r+wide+.3,z+1)],turned_,72)
    arc(x,y,z-6.75*lip,r+wide*.62,.22,-70,60,scratch)
    disc(x,y,z-1,r+.8,face,1)
    disc(x,y,z-5.6*lip,r+.9,clear,.2)
    return z-1.4


def around(x, y, a, z=Z, skip=()):
    """Screws at the corners of an instrument."""
    for i,(s,t) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
        if i not in skip:
            domed(x+s*a,y+t*a,z)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z+.1,word,size,color)


def pointer_(name, x, y, z, r, w=2.6, tail=.0, color=None, hub=.1):
    """Pointer with a sharp end and a black boss."""
    first = len(faces)
    plate([(x-w*.5,y+r*tail),(x+w*.5,y+r*tail),(x+w*.5,y-r*.76),(x,y-r*.97),(x-w*.5,y-r*.76)],z,.7,chalk if color is None else color)
    if hub:
        lathe(x,y,[(.05,z-1.4),(r*hub*.7,z-1.2),(r*hub,z-.5),(r*hub,z+.6)],turned_,20)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def window(name, x, y, z, w, h, lip=1.2, color=None):
    """Live face in a thin frame."""
    collar(ringed(x,y,w+2*lip+.6,h+2*lip+.6,1,3),ringed(x,y,w,h,.5,3),z-1,z+1,turned_ if color is None else color,shroud,z)
    screen(name,x,y,z-.3,w+.3,h+.3,shroud)


def tog(x, y, z, lean=1, side=0, ring_=4.8, long=15, live=None, color=None, fat=2.2):
    """Black toggle in its nut, with a white ring around it."""
    if ring_:
        ring(x,y,z-.25,ring_,.62,line_,.3,40)
    lathe(x,y,[(fat*.9,z-1.8),(fat*1.5,z-2.4),(fat*1.75,z-1.6),(fat*1.8,z+.2)],nickel if ring_ < 6 else turned_,20)
    disc(x,y,z-1.3,fat*1.1,shroud,1)
    first = len(faces)
    d, e = (0,0) if live else (-4.6*lean,4.6*side)
    body = turned_ if color is None else color
    rod((x+e*.7,y+d*.7,z-long*.7),(x,y,z-1.2),fat*.58,body,12,fat*.7)
    rod((x+e,y+d,z-long),(x+e*.7,y+d*.7,z-long*.7),fat,body,18,fat*.7)
    lathe(x+e,y+d,[(.05,z-long-1.1),(fat*.6,z-long-.9),(fat*.92,z-long-.3),(fat,z-long+.4)],body,18)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-2),first,len(faces)))


def flute(x, y, z, r, long, angle=0, n=18, color=None, mark=True, taper=.92):
    """Knurled knob, with a white mark on its end."""
    color = turned_ if color is None else color
    lathe(x,y,[(r*.8,z-1.6),(r*1.2,z-1.2),(r*1.3,z+.4)],boot,28)
    rows = []
    for d,k,deep in [(long,.84*taper,0),(long-1,.96*taper,.03),(long-2,taper,.08),(2.4,1,.08),(1.2,.95,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,color)
    if mark:
        u, v = way(angle)
        line(x+u*r*.12,y+v*r*.12,x+u*r*.74,y+v*r*.74,z-long-.3,white,.9)


def stud(x, y, z, r, color, word='', tall=4):
    """Domed lamp in a steel ring."""
    lathe(x,y,[(r*1.02,z-1),(r*1.1,z-2.6),(r*1.4,z-2.8),(r*1.6,z-1.4),(r*1.64,z+.3)],nickel,24)
    lathe(x,y,[(.05,z-tall),(r*.5,z-tall+.3),(r*.86,z-tall+1.3),(r,z-1.2)],color,22)


def lit_key(x, y, z, w, h, *words_, frame_=None, glass_=None, up=1.6):
    """Dark window key; its words light up. Each word: text, lamp, colour, size, x, y."""
    casting(ringed(x,y,w+2.6,h+2.6,.8,2),z-up,up+1,case_ if frame_ is None else frame_,.5)
    casting(ringed(x,y,w,h,.5,2),z-up-.5,2,window_ if glass_ is None else glass_,.3)
    for text,name,rgb,size,a,b in words_:
        label(x+a,y+b,z-up-.5,text,size,bulb(name,rgb,.14,1))


def lens(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.10,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


def drum(x, y, z, digits, pitch, w, h, size, wheels=True):
    """Counter set by thumb: a black well for each digit, with the toothed wheel beside it."""
    for i,c in enumerate(digits):
        a = x+i*pitch
        collar(ringed(a,y,w+2,h+2,.8,2),ringed(a,y,w,h,.5,2),z-2.2,z+.4,case_,shroud,z-.2)
        plate([(a-w*.5,y-h*.5),(a+w*.5,y-h*.5),(a+w*.5,y+h*.5),(a-w*.5,y+h*.5)],z-.4,.3,face)
        label(a-(w*.14 if wheels else 0),y,z-.5,c,size,white)
        if wheels:
            for k in range(-3,4):
                box(a+w*.34,y+k*h*.13,z-2.6+abs(k)*.5,w*.2,h*.07,2.4,case_)


def stripes_(x0, y0, x1, y1, z, step=3.4):
    slanted(x0,y0,x1,y1,z,(yellow,shroud),step,.7)


# --- The sheet ------------------------------------------------------------------------------------------
SHEET = [(-134,190),(134,190),(168,226),(305,378),(305,470),(277,498),(273,553),(-277,553),(-277,499),(-297,478),(-297,388),(-168,226)]


def sheet_():
    """Blue-grey plate that carries the instruments, worn at its screws."""
    out = rounded(SHEET,4,3)
    casting(out,Z,5,enamel,.8)
    plate([(x*.995,y) for x,y in out],Z+46,4,shroud)
    rub(out,Z,60,3,(.2,.7))
    for x,y in [(-283,389),(-284,425),(-279,466),(-277,479),(-232,407),(-227,424),(-217,424),(-216,374),(-219,406),(-180,406),(-181,374),(-159,425),(-159,464),
            (-227,467),(-148,419),(-148,470),(-94,545),(-171,314),(172,397),(185,417),(120,474),(131,474),(184,488),(90,497),(189,496),(201,430),(249,430),(252,347),
            (204,347),(260,382),(295,424),(92,545),(-91,419),(174,274)]:
        domed(x,y,Z,2.5)
    dice = Random(12)
    for _ in range(46): # Wear of hands and sleeves.
        x, y = dice.uniform(-285,295), dice.uniform(395,545)
        box(x,y,Z-.06,dice.uniform(.6,2.6),dice.uniform(.2,.6),.08,scratch,angle=dice.uniform(0,3))
    # Behind the lower corners the frames of the panel run down into the dark.
    for s in (-1,1):
        plate([(s*a,b) for a,b in [(270,500),(330,470),(330,640),(270,640)]],Z+60,3,shroud)


# --- Flight instruments, left ----------------------------------------------------------------------------
knots = table([(0,0),(50,20),(100,50),(150,88),(200,121),(300,174),(400,232),(500,272),(600,305),(700,331),(800,353)])
climb = table([(-6,90),(-4,134),(-2,180),(-1,222),(-.5,246),(0,270),(.5,294),(1,318),(2,360),(4,406),(6,450)])


def flight():
    # Airspeed, with the Mach number on a card in its middle.
    x, y, r = -253, 442, 25.6
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.3,knots,[50,100,150,200,300,400,500,600,700,800],[60,70,80,90,110,120,130,140,160,170,180,190]+[v for v in range(210,800,10) if v%100],.95,white,.15)
    words(x,y,d,r*.70,knots,[(50,'0,5'),(150,'1,5'),(200,'2'),(300,'3'),(400,'4'),(500,'5'),(600,'6'),(700,'7'),(800,'8')],4.6)
    first = len(faces)
    disc(x,y,d-.5,r*.54,boot,.4)
    at_mach = lambda m: knots(m*661)
    scale_marks(x,y,d-.7,r*.53,at_mach,[.2,.4,.6,.8,1,1.2],[.3,.5,.7,.9,1.1],.6,white,.16)
    words(x,y,d-.7,r*.38,at_mach,[(.2,'.2'),(.4,'.4'),(.6,'.6'),(.8,'.8'),(1,'1'),(1.2,'1.2')],2.5)
    moving.append(('Needle MACH',dial_frame(x,y,d-.5),first,len(faces)))
    pointer_('SPEED',x,y,d-2.4,r*.96,2.6,.0,None,.07)
    label(x+3,y+7.6,d-.8,'kt x100',2,white)

    # Altimeter.
    x, r = -186, 25.6
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.3,lambda v:v*36,range(10),[i+.5 for i in range(10)],1.0,white,.2)
    words(x,y,d,r*.68,lambda v:v*36,[(i,str(i)) for i in (0,1,2,3,4,5,6,7,9)],4.8)
    out = [(-15.6,-11),(15.6,-11),(15.6,-1.6),(8,-1.6),(8,.6),(-8,.6),(-8,-1.6),(-15.6,-1.6)]
    loop([(x+a,y+b) for a,b in out],d-.2,.7,white)
    screen('ALTITUDE',x,y-6.2,d-.2,30,8.4,shroud)
    label(x,y+4,d,'ALT',3.2,white)
    label(x,y+9.4,d,'mbar',1.9,white)
    screen('BARO',x,y+13.4,d-.2,12,4.6,shroud)
    pointer_('ALTITUDE',x,y,d-2.4,r*.92,2.2,.18,None,.06)
    flute(-217,471,Z,6.4,20,0,20,grey,False)

    # Standby horizon: a drum behind a bow window, its cage at the lower right.
    x, r = -119.6, 25
    d = dial(x,y,r)
    screen('STANDBY',x,y,Z-1.6,2*r-3,2*r-3,shroud)
    for a in (-30,-20,-10,0,10,20,30):
        u, v = way(180+a)
        line(x+u*(r-.6),y+v*(r-.6),x+u*(r-(5 if a == 0 else 3.4)),y+v*(r-(5 if a == 0 else 3.4)),Z-3,white,.8)
    for s in (-1,1):
        line(x+s*(r-.6),y,x+s*(r-5),y,Z-3,white,.9)
    arc(x,y,Z-3,r-.8,1.2,268,296,crimson)
    flute(-96,475,Z-3,6.2,20,-50,18,turned_,False)
    casting(ringed(-97,472,15,17,5,4),Z-3,5,turned_,1)

    # Vertical speed.
    x, y, r = -200, 389, 16
    d = dial(x,y,r,Z,1,3.2)
    scale_marks(x,y,d,r-.2,climb,[-6,-4,-2,-1,0,1,2,4],[-5,-3,-1.5,-.5,.5,1.5,3,5],.8,white,.2)
    words(x,y,d,r*.62,climb,[(-4,'4'),(-2,'2'),(0,'0'),(2,'2'),(4,'4'),(6,'6')],3.6)
    label(x+3.6,y+4.4,d,'x1000 ft/min',1.5,white)
    pointer_('CLIMB',x,y,d-2,r*.92,1.9,.0,None,.1)

    # Attitude ball: a deep turned ring with the marks of bank.
    x, y, r, R = -133, 364.5, 31, 41.6
    q = Z-9
    lathe(x,y,[(r,Z+2),(r+.6,Z-6),(r+1.4,Z-8),(r+2.2,Z-8.4),(R-3.4,Z-8.8),(R-2.6,Z-10.4),(R-1.2,Z-10.8),(R-.2,Z-9.4),(R+.2,Z-6),(R+.4,Z+1)],turned_,96)
    screen('ATTITUDE',x,y,Z-1,2*r+.6,2*r+.6,shroud)
    for a in (-60,-45,-30,-20,-10,0,10,20,30,45,60):
        u, v = way(180+a)
        long = 6 if a%30 == 0 else 4
        line(x+u*(R-4),y+v*(R-4),x+u*(R-4-long),y+v*(R-4-long),q-.1,white,.9 if long > 4 else .6)
    for s in (-1,1):
        line(x+s*(R-4),y,x+s*(R-10),y,q-.1,white,1.1)
        line(x+s*4,y,x+s*14,y,Z-6.8,chalk,1.1)
        line(x+s*4,y,x+s*4,y+2.4,Z-6.8,chalk,1)
    plate([(x-2.6,y-R+3.6),(x+2.6,y-R+3.6),(x,y-r-1)],q-.3,.4,chalk)
    disc(x,y,Z-7.4,r+1.2,clear,.2)
    collar(ringed(x,y+R-6.4,19,6,2,3),ringed(x,y+R-6.4,15,3.6,1.4,3),q-.8,q+1,turned_,shroud)
    line(x-6,y+R-6.4,x+6,y+R-6.4,q-.6,chalk,1.6)
    for a,b in ((-171,331),(-95,331)):
        domed(a,b,Z,2.5)
    # Its cage: amber cap.
    stud(-166,407,Z,5.6,paint('Lens','a4641e',.2,.0,.3),'',7)

    # Altitude that the autopilot shall reach.
    unit_(cut(-255.5,398,43,27,4,9,4,4),Z-3,6,satin,.8,10,4)
    casting(plain(-284,391,-227,404.5),Z-2,4,satin,.6)
    drum(-266,397,Z-3,'050',11.8,9.4,13,4.4)
    label(-231,397.6,Z-3,'00',3.8,white)
    for a,b in ((-271.5,386),(-238,410)):
        slot(a,b,Z-3,1.5)
    stud(-236,373,Z,3.8,paint('Vermilion glass','4a1a14',.05,.0,.3),'',5)
    casting(plain(-251.5,376,-242.5,380),Z-.8,1.4,satin,.3)
    label(-247,378,Z-.8,'LIM',2.4,white)

    # Spin switch between its striped cheeks.
    casting(plain(-215,342,-199,371),Z-2,4,satin,.6)
    for s in (-1,1):
        solid([[(-207+s*a,b,c) for b,c in ((342,Z-1),(344,Z-13),(369,Z-13),(371,Z-1))] for a in (8.4,13.4)],yellow)
        for i in range(5):
            b = 345+i*5.2
            solid([[(-207+s*a,b+k,c) for k,c in ((0,Z-13.3),(2.6,Z-13.3),(2.6,Z-4),(0,Z-4))] for a in (8.1,13.7)],shroud)
    tog(-207,356.5,Z-2,1,0,0,13)
    label(-207,346.4,Z-2,'NORM',3.4,white)
    label(-207,367.4,Z-2,'VRILLE',3.2,white)


def warnings():
    # Master caution, its lower half red.
    x, y = -151, 267
    casting(ringed(x,y,18,20,1,2),Z-4,6,satin,.8)
    casting(ringed(x,y-4.4,14.6,7.8,.5,2),Z-4.6,2,window_,.3)
    casting(ringed(x,y+4.4,14.6,7.8,.5,2),Z-4.6,2,window_,.3)
    label(x,y-4.4,Z-4.6,'PANNE',4,caution)
    label(x,y+4.4,Z-4.6,'PANNE',4,bulb('PANNE',RED,.14,1))
    # Frequencies of both radios.
    x, y = -148.5, 301
    unit_(plain(-167,281,-130,321),Z-3,6,satin,.8,8,6)
    window('FREQ',x,y,Z-3,33,20,1)
    for a,b in ((-163.4,284.6),(-133.6,284.6),(-163.4,317.4),(-133.6,317.4)):
        domed(a,b,Z-3,1.9)
    slot(-149,285.4,Z-3,2.2)
    disc(-157,285.4,Z-3.2,1.8,shroud,1)
    slot(-146,317,Z-3,2.2)
    disc(-138.5,317,Z-3.2,1.8,shroud,1)
    # Angle of attack: a tape beside the head-up unit.
    x, y = -113, 278
    unit_(plain(-128,232,-101,322),Z-3,6,satin,.8,8,8)
    casting(plain(-119,239,-107,315),Z-4,3,boot,.6)
    for v in range(0,31):
        long = 5 if v%5 == 0 else 2.6
        b = 310-v*2.2
        line(x-1,b,x-1-long,b,Z-4.1,white,.5 if v%5 else .8)
        if v%5 == 0:
            label(x-10,b,Z-3,str(v),2.6,white)
    first = len(faces)
    box(x+1.6,310,Z-5,3.6,2.4,1,lens('ALPHA',ORANGE,'c8642a'),.3)
    moving.append(('Needle ALPHA',dial_frame(x+1.6,310,Z-5),first,len(faces)))
    # Lights of the autopilot along the shield.
    with rolled(-217,329,-radians(43.8)):
        x, y = -217, 335
        unit_(cut(x,y,124,17,3,3,3,3),Z-3,6,satin,.8,8,9)
        for i,texts in enumerate((('P','PA',-4,'A'),('ALT','ALT',0,''),('AFF','AFF',0,''),(),('L','LOC',-4,''))):
            a = x-44+i*20
            casting(ringed(a,y-1,17.4,12.4,.8,2),Z-4.6,4,case_,.5)
            for s in (-1,1):
                casting(ringed(a+s*3.9,y-1,7.2,10.4,.4,2),Z-5.2,2,window_,.3)
            if texts:
                text, name, at, other = texts
                label(a+at,y-1,Z-5.2,text,4,bulb('AP '+name,GREEN,.14,1))
                if other:
                    label(a-at,y-1,Z-5.2,other,4,named('Lamp AP '+name))
            if i == 4:
                label(a+4,y-1,Z-5.2,'G',4,bulb('AP GLIDE',GREEN,.14,1))
        label(x-57,y-1,Z-3,'TEST',2.6,white,-tau/4)
        for a in (-59,59):
            domed(x+a,y+5.4 if a < 0 else y,Z-3,1.7)


def armament():
    """Weapon control: two rows of green text with their keys, and the arming switch."""
    out = [(-267,478),(-91,478),(-89,481),(-89,545),(-95,551.5),(-262,551.5),(-275,541),(-275,488)]
    unit_(out,Z-5,18,satin,1.1,34,11)
    q = Z-5
    for y,name in ((491.6,'PCA 1'),(525,'PCA 2')):
        casting(plain(-245.6,y-7.8,-94.4,y+7.8),q-.6,2,turned_,.5)
        collar(ringed(-170,y,151,15.4,1,3),ringed(-170,y,149,13,.6,3),q-1.8,q,turned_,shroud,q-.4)
        screen(name,-170,y,q-.8,149.2,13.2,shroud)
    for i,x in enumerate((-229.5,-199.5,-170,-140.5,-111)):
        lit_key(x,508,q,16,9,('S','PCA S%d'%(i+1),GREEN,4,0,0))
        lit_key(x,540.4,q,16,9,('S','PCA P%d'%(i+1),GREEN,4,0,0))
    lit_key(-255.6,540.4,q,16,9,('CAS','PCA CAS',GREEN,4,0,0))
    label(-255.6,548.4,q,'CAS',2.6,white)
    label(-259,482,q,'ARMÉ',3.2,white)
    for a,b in ((-249,482),(-121,482),(-92.6,505.6),(-92.6,537),(-270.6,537),(-267.4,546)):
        slot(a,b,q,2.1)
    # Arming switch: a red lever under its nut.
    x, y = -262, 499
    lathe(x,y,[(2.2,q-2.4),(3.4,q-3.4),(4.8,q-3.2),(5.4,q-1.8),(5.4,q+.4)],nickel,24)
    first = len(faces)
    rod((x,y,q-15),(x,y,q-2),1.5,worn,12,1.9)
    rod((x,y,q-26),(x,y,q-13),3.6,guard,20,1.9)
    lathe(x,y,[(.05,q-27.2),(1.4,q-27.2),(2.2,q-27)],chalk,16)
    lathe(x,y,[(2.2,q-27.1),(3.2,q-26.8),(3.6,q-26)],guard,20)
    moving.append(('Switch ARM',dial_frame(x,y,q-3),first,len(faces)))
    # Jettison under its striped guard.
    stripes_(-272.6,517,-248.4,531,q-7)
    solid([[(a,b,c) for b,c in ((517,q-7),(517,q),(531,q),(531,q-7))] for a in (-272.6,-248.4)],yellow)
    casting(ringed(-260.5,524,12,7,1,2),q-8,2,satin,.4)
    label(-260.5,524,q-8,'SEL',4,white)
    rod((-272,516.4,q-5),(-249,516.4,q-5),1.6,worn,10)


def holed(out, x, y, r, near, far, color, floor, coarse=72):
    """Plate of any outline around a round opening."""
    angles = sorted({round(tau*i/coarse,4) for i in range(coarse)}|{round(atan2(b-y,a-x)%tau,4) for a,b in out})
    rim_ = []
    for k in angles:
        u, v = cos(k), sin(k)
        best = 1e9
        for (a,b),(c,d) in zip(out,out[1:]+out[:1]):
            det = u*(b-d)-v*(a-c)
            if abs(det) < 1e-9:
                continue
            far_ = ((a-x)*(b-d)-(b-y)*(a-c))/det
            t = (u*(b-y)-v*(a-x))/det
            if far_ > 0 and -1e-3 <= t <= 1.001:
                best = min(best,far_)
        rim_.append((x+u*best,y+v*best))
    collar(rim_,[(x+r*cos(k),y+r*sin(k)) for k in angles],near,far,color,shroud,floor)


# --- Right side ------------------------------------------------------------------------------------------------
def receiver():
    """Warning receiver: a round scope in a square plate, with five lamps under it."""
    x, y, r = 144, 337, 43
    out = [(106,290),(187,290),(195.5,299),(195.5,372),(180,389),(159,389),(159,399),(113,399),(113,389),(106,381)]
    holed(out,x,y,r,Z-4.4,Z+2,grey,Z-1)
    rub(out,Z-4.4,26,21)
    loop([(x+(a-x)*.978,y+(b-y)*.978) for a,b in out],Z-4.5,.7)
    lathe(x,y,[(r-.8,Z-1),(r-.6,Z-5),(r+.6,Z-5.8),(r+1.6,Z-5.4),(r+2,Z-4.2)],turned_,96)
    screen('SERVAL',x,y,Z-1.4,2*r+.4,2*r+.4,crt)
    for a in range(0,360,30):
        u, v = way(a)
        if a not in (150,180,210):
            line(x+u*(r+2.6),y+v*(r+2.6),x+u*(r+6),y+v*(r+6),Z-4.5,line_,.6)
    for a,b in ((184,297.5),(181,379),(111,379)):
        slot(a,b,Z-4,3)
    for a,word,name in ((117.6,'V','V'),(126.2,'BR','BR'),(134.8,'DA','DA'),(143.4,'D2M','D2M'),(152,'LL','LL')):
        label(a,389.6,Z-4,word,2.7,white)
        lathe(a,395,[(1.9,Z-5),(2.3,Z-6),(2.9,Z-5.6),(3.1,Z-4)],nickel,18)
        lathe(a,395,[(.05,Z-6),(1.2,Z-5.8),(1.9,Z-4.8)],lens('CM '+name,ORANGE,'6a4a2a'),14)
    flute(184.5,398,Z,6.8,19,-10,16,turned_,True)


def situation():
    """Navigation indicator: the card turns under its pointers."""
    x, y, R = 138.5, 448, 41
    lathe(x,y,[(37.4,Z-2),(37.8,Z-9),(38.6,Z-10.4),(40,Z-10.8),(41.6,Z-9.8),(42.4,Z-7),(42.6,Z+1)],turned_,96)
    disc(x,y,Z-1.6,38,face,1)
    disc(x,y,Z-9.6,38,clear,.2)
    for s,turn in ((-1,-40),(1,40)): # Its two knobs on their ears.
        casting(ringed(x+s*32,y+34,21,24,6,4),Z-6,8,turned_,1.4)
        flute(x+s*37,y+41,Z-6,7.4,22,turn,18,turned_,False)
        for i in range(8):
            a, b = way(turn-130+i*30), way(turn-100+i*30)
            line(x+s*37+a[0]*4.4,y+41+a[1]*4.4,x+s*37+b[0]*4.4,y+41+b[1]*4.4,Z-28.4,white,1)
    d = Z-2
    first = len(faces)
    ring(x,y,d-.3,37.2,14.6,face,.4,72)
    for a in range(0,360,5):
        u, v = way(a)
        long = 5.6 if a%10 == 0 else 3.2
        line(x+u*37,y+v*37,x+u*(37-long),y+v*(37-long),d-.8,white,.8 if a%10 == 0 else .5)
        if a%30 == 0:
            label(x+u*27.4,y+v*27.4,d-.7,{0:'N',90:'E',180:'S',270:'W'}.get(a,str(a//10)),5,white,radians(a))
    moving.append(('Needle CARD',dial_frame(x,y,d-.5),first,len(faces)))
    q = d-1.4
    disc(x,y,q,22.2,face,.5)
    screen('DISTANCE',x,y-13,q-.3,27,8.6,shroud)
    line(x-14,y-7.4,x+8,y-7.4,q-.2,white,.7)
    line(x+10,y-7.4,x+11,y-7.4,q-.2,white,.7)
    for a,word in ((112,'Cv NAV'),(136,'Cm'),(158,'NAV'),(180,'TAC'),(202,'VAD'),(224,'ρ'),(246,'θ')):
        u, v = way(a)
        label(x+u*17,y+3+v*13.6,q,word,2,white)
    first = len(faces)
    line(x,y+3,x,y-6,q-.8,chalk,.9)
    moving.append(('Needle MODE',dial_frame(x,y+3,q-.8),first,len(faces)))
    first = len(faces)
    plate([(x-9.6,y-1.4),(x-7.4,y-4),(x-1.6,y-4),(x+.6,y-1.4)],q-.6,.3,crimson)
    moving.append(('Needle FLAG',dial_frame(x-4.5,y-2,q-.6),first,len(faces)))
    # Thin pointer to the next point and the broad one to the beacon.
    first = len(faces)
    line(x,y-9,x,y-32,q-1.4,chalk,1)
    plate([(x-2.6,y-30),(x+2.6,y-30),(x,y-36)],q-1.8,.5,chalk)
    line(x,y+22,x,y+34,q-1.4,chalk,1)
    moving.append(('Needle ROUTE',dial_frame(x,y,q-1.4),first,len(faces)))
    first = len(faces)
    for s in (-1,1):
        line(x+s*2.2,y-23,x+s*2.2,y-32,q-2.4,chalk,.7)
        line(x+s*2.2,y+23,x+s*2.2,y+34,q-2.4,chalk,.7)
        line(x+s*4.6,y-31,x,y-36,q-2.4,chalk,.8)
    moving.append(('Needle TACAN',dial_frame(x,y,q-2.4),first,len(faces)))
    plate([(x-4.4,y-37.6),(x+4.4,y-37.6),(x,y-31.6)],Z-8.6,.5,lens('INDEX','70e0b0','8fc4ae'))
    line(x,y+33,x,y+37,Z-8.4,white,1)


def engine():
    """Speed and temperature of the engine on one long face."""
    x = 224.5
    unit_(ringed(x,388,46,80,7,5),Z-5,14,turned_,1.4,10,31)
    q = Z-5.8
    casting(ringed(x,386,40,70,4,4),Z-5.3,1,face,.1)
    y, r = 366, 18.6
    f = lambda v: 227+v*2.42
    scale_marks(x-1,y,q,r,f,range(0,101,10),range(5,101,10),.8,white,.24)
    words(x-1,y,q,r*.60,f,[(0,'0'),(20,'20'),(40,'40'),(60,'60'),(80,'80'),(100,'100')],3)
    label(x-3,y-6,q,'N',4,white)
    label(x-1,y+5.6,q,'%',2.8,white)
    loop([(x-9.4,y+9.6),(x-1,y+9.6),(x-1,y+8),(x+6.4,y+8),(x+6.4,y+19),(x-1,y+19),(x-1,y+17.4),(x-9.4,y+17.4)],q-.2,.6,white)
    screen('RPM',x-1.4,y+13.5,q-.2,14.4,7.4,shroud)
    line(x-20,390,x+20,390,q,white,.8)
    y, r = 418, 19.4
    g = lambda v: 273+v*19.2
    scale_marks(x-3,y,q,r,g,range(0,11,2),[1,3,5,7,9]+[i+.5 for i in range(10)],.8,white,.24)
    words(x-3,y,q,r*.64,g,[(0,'0'),(2,'2'),(4,'4'),(6,'6'),(8,'8'),(10,'10')],3)
    arc(x-3,y,q-.2,r+.4,3.4,g(9.3),g(10.3),crimson)
    label(x-4.4,y-8,q,'Tt7',3.6,white)
    label(x-3,y+2.4,q,'°Cx100',2,white)
    pointer_('RPM',x-1,366,q-2,r*.94,1.9,.0,None,.0)
    pointer_('EGT',x-3,y,q-2,r*.96,1.9,.0,None,.0)
    disc(x-1,366,q-3,2.2,turned_,2)
    casting(ringed(x,386,40.4,70.4,4,4),q-5,.2,clear,.05)
    for y_ in (351.6,420.6):
        box(x,y_,q-5.4,41,.8,.6,turned_)
    # Reheat and starting lights.
    casting(ringed(213,333,21,20,1,2),Z-4,6,satin,.8)
    casting(ringed(213,333,17,16,.6,2),Z-4.6,2,window_,.3)
    label(213,333,Z-4.6,'PC',5.4,bulb('PC',GREEN,.14,1))
    stud(236,335,Z,4.2,lens('DEMAR',ORANGE,'4a1f16'),'',5)
    casting(plain(227,342.4,243.6,346.4),Z-.8,1.4,satin,.3)
    label(235.4,344.4,Z-.8,'DÉMAR',2.4,white)
    # Fuel flow, and the counter that sets the bingo light.
    unit_([(264,378),(290,378),(290,395),(298,395),(298,427),(254,427),(254,395),(264,395)],Z-4,12,satin,1,14,33)
    label(277,381.2,Z-4,'kg/min',2,white)
    window('FLOW',277,387.6,Z-4,24,9.6,1)
    drum(264.5,411,Z-4,'05',12,9.6,13,4.6)
    label(287.6,411,Z-4,'00',4.4,white)
    label(276,422.6,Z-4,'BINGO',2.4,white)
    # Fires of the engine and of the afterburner.
    for y,words_,name in ((439.6,'FEU\nSEC','FEU SEC'),(457.4,'FEU\nPC','FEU PC')):
        casting(ringed(283,y,20,17.4,1,2),Z-4,6,satin,.8)
        casting(ringed(283,y,17,14.4,.6,2),Z-4.6,2,paint('Unlit red','331512',.05,.0,.3),.3)
        label(283,y,Z-4.6,words_,3.8,bulb(name,RED,.2,1))
    # Load, half behind the head-up unit.
    x, y, r = 119, 262, 19
    d = dial(x,y,r)
    h = lambda v: 210+v*24
    scale_marks(x,y,d,r-.2,h,range(-4,11,2),range(-3,10,2),.8,white,.2)
    words(x,y,d,r*.62,h,[(v,str(v)) for v in range(-4,11,2)],3)
    label(x,y+5,d,'g',3,white)
    pointer_('LOAD',x,y,d-2,r*.94,2,.0,None,.1)
    stud(160,264,Z,3.6,named('Vermilion glass'),'',4)
    casting(plain(155,270.6,165,274.6),Z-.8,1.4,satin,.3)
    label(160,272.6,Z-.8,'IFF',2.4,white)


def fuel():
    """Fuel panel: two counters, and a tape for each of the feeder tanks."""
    out = plain(196.5,436.6,268.5,547)
    unit_(out,Z-5,14,grey,1,26,41)
    q = Z-5
    loop(plain(198,438,267,545.6,2),q-.1,.8)
    for a,b in ((205,441.6),(259.6,441.6),(202,541.6),(263.4,541.6)):
        slot(a,b,q,2.8)
    lathe(232,442,[(3,q-3.4),(3.6,q-3.6),(4.4,q-2.4),(4.6,q)],nickel,20)
    lathe(232,442,[(.05,q-3.6),(1.8,q-3.4),(3,q-2)],lens('RVT','e85a34','7a2c1a'),18)
    label(244,440,q,'RVT\nVOL',2,white)
    casting(plain(200,445.6,264.6,459.4),q-.5,1.6,satin,.4)
    label(217,448.4,q-.5,'JAUG',2.6,white)
    label(248,448.4,q-.5,'DETOT',2.6,white)
    screen('CONTENTS',232.4,454,q-.9,60,6.4,shroud)
    label(232.4,461.4,q,'kg',2,white)
    label(232.4,466.4,q,'AFF DETOT',2.7,white)
    tog(232.4,476,q,1,0,4.4,14)
    label(239.4,472,q,'+',3,white)
    label(239.4,480,q,'-',3.4,white)
    # Tanks that are empty.
    casting(ringed(232,495.6,21,18,.8,2),q-1.6,3,case_,.5)
    casting(ringed(232,495.6,19,16,.5,2),q-2.2,2,window_,.3)
    for a,b,word in ((-5,-4.8,'V'),(5,-4.8,'V'),(-5,0,'AV'),(5,0,'AV'),(-5,4.8,'RL'),(5,4.8,'RL')):
        label(232+a,495.6+b,q-2.2,word,3.4,bulb('TANK '+word,AMBER,.14,1) if a < 0 else named('Lamp TANK '+word))
    label(231,507.6,q,'L + J',2.7,white)
    tog(231,516,q,-1,0,4.4,14)
    label(242.4,515.4,q,'TEST',2.7,white)
    label(231,523.6,q,'TRANSF',2.7,white)
    line(203,535.4,262,535.4,q-.1,line_,.6)
    label(222,543.4,q,'INTERCOM',2.5,white)
    flute(234,537,q,6,17,-20,14,turned_,True)
    for name,x,s in (('G',208,-1),('D',256,1)):
        label(x-1.6*s,469.4,q,'kg x100',2.6,white)
        collar(ringed(x,503.4,5.6,60,.8,2),ringed(x,503.4,3.8,58.4,.6,2),q-.6,q+1,turned_,shroud,q+.6)
        screen('TAPE '+name,x,503.4,q+.3,3.8,58.4,shroud)
        for v in range(8):
            b = 531.4-v*8
            line(x-3,b,x-6,b,q-.1,white,.6)
            line(x+3,b,x+5.6,b,q-.1,white,.6)
            label(x-8.4,b,q,str(v),2.8,white)
            if v < 7:
                line(x-3,b-4,x-4.8,b-4,q-.1,white,.45)
                line(x+3,b-4,x+4.6,b-4,q-.1,white,.45)
        for v,color in ((4.4,GREEN),(5.9,GREEN),(2.5,RED)):
            b = 531.4-v*8
            plate([(x+5.4,b),(x+8.2,b-1.3),(x+8.2,b+1.3)],q-.2,.3,named('Scale red') if color == RED else named('Lamp glass'))


def preparation():
    """Missile and bomb preparation: small units in an outline with cut corners."""
    out = [(105,496),(177,496),(192.5,507),(192.5,543),(182,552),(103,552),(88.5,540),(88.5,507)]
    unit_(out,Z-5,14,grey,1,24,51)
    q = Z-5
    loop([(140.5+(a-140.5)*.972,524+(b-524)*.955) for a,b in out],q-.1,.8)
    for a,b in ((92.6,509),(187.6,509),(187.4,537),(105.4,547.6)):
        slot(a,b,q,2.5)
    label(108,499.4,q,'AUTO',2.6,white)
    label(99,506.4,q,'G',3,white)
    label(117.4,506.4,q,'D',3,white)
    tog(108,506.4,q,0,-1,4.8,14)
    for x,words_,name in ((127,'MIS\nP','MIS'),(140.6,'MIS\nP','MIS'),(157.6,'MAG\nP','MAG')):
        casting(ringed(x,507.4,12.6,17.4,.8,2),q-1.6,3,case_,.5)
        casting(ringed(x,507.4,10.8,15.4,.5,2),q-2.2,2,window_,.3)
        label(x,507.4,q-2.2,words_,3.4,bulb('PPA '+name,GREEN if name == 'MIS' else AMBER,.14,1))
    label(175.4,499.4,q,'TEST',2.6,white)
    label(175.4,514.4,q,'PRÉS',2.6,white)
    tog(175.4,506.6,q,1,0,4.8,14)
    line(90,518.4,191,518.4,q-.1,line_,.6)
    label(99,528,q,'INST',2.5,white)
    label(94,536.4,q,'RET',2.5,white)
    label(96.4,545,q,'INERT',2.4,white)
    flute(107,537,q,6.4,17,-60,14,turned_,True)
    for y in (527.4,541.6):
        label(120.4,y,q,'-',3.6,white)
        label(136,y,q,'+',3.4,white)
        tog(128,y,q,1 if y > 530 else -1,0,4.6,13)
    label(129,549.4,q,'DIST x10  NB',2.2,white)
    window('PPA',155,533.8,q,19.4,28,1)
    casting(ringed(175.4,532,13,19.4,.8,2),q-1.6,3,case_,.5)
    casting(ringed(175.4,532,11,17.4,.5,2),q-2.2,2,window_,.3)
    label(175.4,528.4,q-2.2,'TOT',3.6,bulb('PPA TOT',RED,.14,1))
    label(175.4,536,q-2.2,'PAR',3.6,bulb('PPA PAR',GREEN,.14,1))
    label(171,546.4,q,'CAN ROQ\nS530',2.2,white)


# --- Radar display -------------------------------------------------------------------------------------------------
def display():
    """Its black frame stands out from the panel; the square glass lies deep in it."""
    q = Z-14
    out = plain(-84,426,84,625,4)
    collar(ringed(0,525.5,168,199,4,4),ringed(0,496.6,128,130,2,4),q,Z+30,satin,shroud,Z-3)
    rub(plain(-84,426,84,625,4),q,40,61)
    # The well slopes in to the glass; its lower side catches the light.
    a, b = ringed(0,496.6,128,130,2,4), ringed(0,496.6,126,126,1,4)
    loft([[(*p,Z-3) for p in b],[(*p,q+.6) for p in a]],turned_,False,False)
    screen('VTB',0,496.6,Z-3.4,126.4,126.4,crt)
    solid([[(-65,562,q-.4),(65,562,q-.4),(63,560.4,Z-4),(-63,560.4,Z-4)],[(-66,571,q-3.4),(66,571,q-3.4),(66,572,q+1),(-66,572,q+1)]],case_)
    line(-66,571,66,571,q-3.6,worn,.4)
    for x,s in ((-73,-1),(74.6,1)):
        slot(x,444,q,2.6,nickel)
        slot(x*1.04,601,q,2.8,nickel)
        slot(x*1.045,617,q,2.8,satin)
        for i,y in enumerate((471,498.6,526.8,555)):
            if s < 0:
                tog(x,y,q,(1,-1,1,-1)[i],0,4.6,13,None,None,1.7)
            else:
                tog(x,y,q,(-1,1,-1,1)[i],0,4.6,13,None,None,1.7)
    for y,word in ((463.6,'DEB'),(478.6,'FIN'),(490.8,'N'),(519,'ρ'),(547.2,'θ')):
        label(-73,y,q,word,3.1,white)
    for y,word in ((463.4,'C'),(490.8,'Z'),(519,'M'),(547.2,'T')):
        label(74.6,y,q,word,3.1,white)
    # Row of the brightness wheels.
    for x,word in ((-9.6,'MRQ'),(11,'LUM\nGÉN'),(46.4,'LUM\nCAV')):
        label(x,577.6,q,word,3,white)
    disc(1.4,576.6,q-1.2,2.8,turned_,2)
    disc(28.6,577.6,q-.4,3.4,chalk,.6)
    plate([(28.6,577.6-3.1)]+[(28.6+3.1*sin(k*tau/24),577.6-3.1*cos(k*tau/24)) for k in range(1,12)]+[(28.6,577.6+3.1)],q-.8,.3,shroud)
    loop([p for p in ringed(24.6,601.6,91,36.6,3,3)],q-.1,.8)
    casting(ringed(24.6,601.6,88,33.6,2.4,3),q-.6,1.4,boot,.4)
    drum(-11.4,601.4,q-.6,'7677',22,15,20,6.4)
    label(-49,590.4,q,'AV',3,white)
    label(-30.4,592,q,'M',3,white)
    label(-49,611,q,'AR',3,white)
    label(-56,615,q,'ALLÈG',3,white)
    label(-36,615,q,'CADR',3,white)
    tog(-56,602,q,-1,0,0,14,None,None,1.8)
    tog(-37,602,q,1,0,0,14,None,None,1.8)
    label(77.4,577.6,q,'M',3.2,white)
    label(77.4,593.4,q,'A',3.2,white)
    tog(77.6,585.6,q,1,0,0,13,None,None,1.7)


# --- Pedestal ---------------------------------------------------------------------------------------------------------
def pedestal():
    """Identification unit under the display."""
    q = Z+2
    solid([[(a,b,c) for a,c in ((-75,q+1),(75,q+1),(75,q+90),(-75,q+90))] for b in (620,763)],enamel)
    unit_(plain(-73,623,73,762),q-3,8,satin,1,30,71)
    for a in (-68.4,69):
        for b in (629.6,663,714.6,746):
            domed(a,b,q-3,2.3)
    casting(plain(-57,626,59,666),q-5,4,satin,.7)
    casting(plain(-49,631,51,653),q-5.6,1.6,boot,.4)
    drum(-41,640.4,q-5.6,'61',15.4,10.4,17,4.6)
    line(-14.4,630,-14.4,651,q-5.8,white,1)
    drum(-5.4,640.4,q-5.6,'0000',14.8,10.4,17,4.6)
    label(-34,658.4,q-5,'MODE-1',3,white)
    label(14,658.4,q-5,'MODE-3A',3,white)
    line(-44,662.4,-23,662.4,q-5.2,line_,.5)
    line(-4,662.4,44,662.4,q-5.2,line_,.5)
    slot(-55,664,q-5,3)
    slot(55,664,q-5,3)
    for a,word in ((-46,'IDENT'),(-22,'M-1'),(0,'M-2'),(22,'M-3A'),(44,'M-C')):
        label(a,670,q-3,word,2.9,white)
        tog(a,679,q-3,1 if a%4 else -1,0,0,15,None,None,1.9)
    label(47,692,q-3,'MASTER',3.2,white)
    for i,(a,word) in enumerate(((-50,'A'),(-14,'STBY'),(26,'LOW'),(60,'NORM'),(98,'EMER'))):
        u, v = way(a)
        label(40+u*20,712+v*17,q-3,word,2.5,white)
    flute(40,713,q-3,9.4,17,-14,16,turned_,True)
    label(58,740,q-3,'TEST',3,white)
    lathe(40,742,[(3,q-6),(4,q-6.6),(5,q-5.4),(5.4,q-3)],nickel,20)
    disc(40,742,q-6.2,3.2,boot,2)
    # Grey plate of mode 4.
    casting(plain(-63,692,-24,761.6),q-5,4,pale,.7)
    slot(-56,755.4,q-5,3)
    slot(-30,697.6,q-5,2.6)
    label(-46,697,q-5,'MODE-4',3,dark)
    tog(-52,707,q-5,1,0,0,15,None,None,2)
    label(-52,719,q-5,'SAUV',2.7,dark)
    tog(-35,707,q-5,-1,0,0,15,None,None,2)
    stud(-52,731,q-5,4,named('Vermilion glass'),'',4)
    label(-52,740,q-5,'PANNE',2.7,dark)
    flute(-35,734,q-5,7,15,20,14,turned_,True)
    label(-35,749.6,q-5,'CODE',2.8,dark)


def base():
    """Foot of the pedestal, upright, with the gauge of both hydraulic circuits."""
    q = 512
    solid([[(a,b,c) for a,c in ((-66,q),(66,q),(66,q+120),(-66,q+120))] for b in (744,942)],enamel)
    for a in (-60,60):
        for b in (756,850,930):
            domed(a,b,q,2.6)
    x, y, r = -38, 797, 21
    casting(ringed(x,y,52,52,7,4),q-3,5,satin,1)
    around(x,y,21.4,q-3)
    d = dial(x,y,r,q-3)
    # Two scales back to back.
    left, right = (lambda v: 214+v*.352), (lambda v: 146-v*.352)
    for f in (left,right):
        scale_marks(x,y,d,r-.3,f,range(0,301,100),range(0,301,20),.8,white,.2)
        words(x,y,d,r*.62,f,[(v,str(v//10)) for v in range(0,301,100)],2.9)
    label(x,y-15.4,d,'bar x10',2.2,white)
    label(x-9,y+15.6,d,'Sdes',2.7,white)
    label(x+9,y+15.6,d,'Fs',2.7,white)
    pointer_('HYDRAULIC 1',x,y,d-1.8,r*.88,1.8,.0,None,.1)
    pointer_('HYDRAULIC 2',x,y,d-2.6,r*.88,1.8,.0,None,.1)
    # Pressure of the cabin beside it.
    x = 36
    casting(ringed(x,y,52,52,7,4),q-3,5,satin,1)
    around(x,y,21.4,q-3)
    d = dial(x,y,r,q-3)
    f = lambda v: 225+v*5.4
    scale_marks(x,y,d,r-.3,f,range(0,51,10),range(0,51,2),.8,white,.2)
    words(x,y,d,r*.62,f,[(v,str(v)) for v in range(0,51,10)],3)
    label(x,y-6,d,'ALT CAB',2.4,white)
    label(x,y+7,d,'x1000 ft',2.1,white)
    pointer_('CABIN',x,y,d-1.8,r*.9,1.8,.12,None,.1)


# --- Head-up display -------------------------------------------------------------------------------------------------------
TILT = radians(8.5) # Of its control panel, about the lower edge.
LOW, NEAR = 334, 489


def controls_():
    q = NEAR
    out = plain(-81.6,240,85,334,2)
    unit_(out,q,60,satin,1,26,81)
    ring_ = 7
    tog(-64.4,284,q,-1,0,ring_,24,None,None,2.9)
    label(-64.4,295,q,'ALL',3.6,white)
    lathe(-38.9,283,[(4.4,q-3.6),(5.2,q-3.8),(6,q-2.6),(6.2,q)],turned_,28)
    disc(-38.9,283,q-3,4.6,boot,2)
    label(-38.9,293,q,'EFF',3.7,white)
    label(-39.1,301.2,q,'CCLT',3.7,white)
    tog(-38.6,313.2,q,1,0,ring_,24,None,None,2.9)
    label(-38.6,326.2,q,'PRED',3.7,white)
    x, y = -63.6, 312.6
    arc(x,y,q-.3,9.8,.62,-90,155,line_)
    for a,word,k in ((-90,'7',14.6),(-70,'10',15.6),(-28,'15',13.6),(42,'25',15.4),(178,'40',14)):
        u, v = way(a)
        if a < 170:
            line(x+u*9.6,y+v*9.6,x+u*11.6,y+v*11.6,q-.3,line_,.6)
        label(x+u*k,y+v*k,q,word,3.6,white)
    flute(x,y,q,6.2,25,-28,18,turned_,True)
    label(-76.4,322,q,'ENV',3.6,white)
    label(-75.4,330.4,q,'LUM',3.6,white)
    for a in ((-81.6,326.6,-69,326.6),(-69,326.6,-69,334)):
        line(*a,q-.2,line_,.55)
    for y,word in ((269,'ZB'),(279,'H'),(289.8,'SELH')):
        label(31 if word != 'SELH' else 34,y,q,word,3.6,white)
    tog(40.8,279.2,q,1,0,ring_,24,None,None,2.9)
    for y,word in ((303.6,'TEST'),(313.6,'M'),(324.6,'A')):
        label(30.8 if len(word) < 2 else 34,y,q,word,3.6,white)
    tog(40.4,313.8,q,-1,0,ring_,24,None,None,2.9)
    flute(63.4,296,q,10,16,-60,20,turned_,False)
    flute(63.4,296,q-14,5.4,12,120,16,turned_,False)
    disc(63.4,296,q-27.4,2.6,chalk,1)
    label(58.4,318.6,q,'RAD',3.6,white)
    label(71,318.6,q,'ALT',3.6,white)
    for a in ((43,328,76.4,328),(43,328,43,334),(76.4,328,76.4,334)):
        line(*a,q-.2,line_,.55)
    label(59.8,331.4,q,'HAUSSE',3.6,white)
    for s in (-1,1):
        line(59.8+s*13.6,332.8,59.8+s*11,330,q-.2,white,.7)
        plate([(59.8+s*15,334-.2),(59.8+s*14.4,331.6),(59.8+s*12.6,333.4)],q-.3,.3,white)
    # Under it, a step with the wheels of the light and of the sight, and the struts to the display.
    solid([[(a,b,c) for b,c in ((334.6,q+5),(345,q+16),(345,q+60),(334.6,q+60))] for a in (-76,79)],case_)
    for x,w,color in ((-61,7,turned_),(-30.6,4,boot),(31,3,worn),(62.6,6,turned_)):
        solid([[(x+s*w/2,b,c) for b,c in ((332,q+3),(347,q+5),(356,q+20),(334,q+30))] for s in (-1,1)],color)


def sight():
    """Unit of the head-up display: a cast box over its chute, two arms and the glass between them."""
    # Face of the box, in points of the picture: edge, then the raised flat middle.
    def ring_of(points):
        return [seen(*p) for p in points]
    edge = [(799,564,408),(1119,564,408),(1121,676,424),(800,676,424)]
    lip = [(799,562,414),(1119,562,414),(1121,678,430),(800,678,430)]
    flat_ = [(826,578,392),(1092,578,392),(1090,656,396),(828,656,396)]
    front, wall, mid = ring_of(edge), ring_of(lip), ring_of(flat_)
    back = [V((p.x*1.02,p.y+(2 if i < 2 else 3),500)) for i,p in enumerate(wall)]
    solid([[tuple(p) for p in r] for r in (mid,front,wall,back)],grey)
    n = (mid[1]-mid[0]).cross(mid[3]-mid[0]).normalized()
    n = -n if n.z > 0 else n
    right, up = V((1,0,0)), (mid[0]-mid[3]).normalized()
    with seated(mid[0].lerp(mid[2],.5),right,-n):
        # x right, y down, z into the box, 0 on its middle.
        w, h = (mid[1]-mid[0]).length, (mid[3]-mid[0]).length
        loop(plain(-23.7,-17,24.5,6,1),-.1,.35,shroud)
        for x in (-18,18.8):
            lathe(x,-12,[(2.2,2),(2.5,-.3),(2.9,-.4),(3.1,.2)],trim_,24)
            disc(x,-12,-.1,2.3,shroud,1)
        for x in (-30.7,31.5):
            lathe(x,-12,[(2.9,2),(3.2,-.3),(3.6,-.4),(3.8,.2)],worn,24)
            disc(x,-12,-.1,3,shroud,1)
        lathe(32,1.4,[(2.8,-1.4),(3.3,-1.6),(3.8,.2)],turned_,24)
        lathe(32,1.4,[(.05,-2.4),(1.8,-2.2),(2.9,-1.2)],paint('Lamp VTH','2c7a62',.2,.0,.3),20)
        casting(ringed(46.4,1.6,12.4,12.4,1.8,3),-1.2,3,turned_,.8)
        casting(ringed(46.4,1.6,10,10,1.4,3),-2.4,3,paint('Legend caps','5f6263',.1,.0,.45),.7)
        rub(plain(-w/2,-h/2,w/2,h/2,1),0,26,91,(.2,.6))
    for (u,v),z in (((807,574),398),((1112,574),398),((806,669),411),((1114,669),411)):
        p = seen(u,v,z)
        with seated(p,(1,0,0),(0,.1,1)):
            slot(0,0,0,3.2,nickel)
    for u in (867,1052):
        p = seen(u,575,394)
        with seated(p,(1,0,0),(0,.35,1)):
            lathe(0,0,[(4.4,4),(4.8,-.6),(5.4,-1),(5.8,1)],worn,24)
            slot(0,-1,-1,3.4,nickel)
    # Roof with its recesses, and the camera that looks through the glass.
    y = wall[0].y
    drop = lambda z: y+max(0,z-428)*.36 # The roof falls away from the pilot.
    solid([[(a,b,c) for b,c in ((y+.6,414),(y+.6,428),(drop(500)+.6,500),(drop(500)+8,500),(y+8,428),(y+8,414))] for a in (-69.4,69.4)],grey)
    for s in (-1,1):
        solid([[(s*a,drop(c)+b,c) for b,c in ((-1.6,412),(1.4,412),(1.4,428),(1.4,500),(-1.6,500),(-1.6,428))] for a in (38,71)],grey)
        solid([[(s*a,drop(c)+b,c) for b,c in ((-1.4,418),(1.4,418),(1.4,428),(1.4,500),(-1.4,500),(-1.4,428))] for a in (13,28)],trim_)
        lathe_y(s*33,drop(440)-.4,440,4.4,nickel)
        for c in (430,480):
            lathe_y(s*20,drop(c)-1.6,c,1.6,nickel)
    top = seen(960,505,420).y
    solid([[(-11.4,y+2,414),(11.4,y+2,414),(11.4,y+32,505),(-11.4,y+32,505)],[(-11.4,top+4,414),(11.4,top+4,414),(11.4,top+26,505),(-11.4,top+26,505)],
        [(-10.6,top,418),(10.6,top,418),(10.6,top+22,502),(-10.6,top+22,502)]],trim_)
    dice = Random(5)
    for _ in range(34):
        a, b = dice.uniform(-11,11), dice.choice([top+4,top+3.4,top+4.6])
        box(a,b,413.7,dice.uniform(.6,2.6),dice.uniform(.3,1),.2,beige,angle=dice.uniform(-.2,.2))
    # Box of the wing man's cable at its right.
    a, b = seen(1121,580,470), seen(1157,621,470)
    solid([[(x,y_,z) for x,y_ in ((a.x-6,a.y),(b.x-3,a.y),(b.x,a.y+3),(b.x,b.y-3),(b.x-3,b.y),(a.x-6,b.y))] for z in (468,540)],case_)
    tube(smooth([seen(1119,520,545),seen(1126,528,520),seen(1129,548,505),seen(1127,566,500),V((88,170,520))],5),3.2,wrap,10)
    # Chute under the box: a lip, then sides that swing inward.
    rows = []
    for t in range(9):
        k = t/8
        v = 680+42*k
        w = 157-26*min(1,max(0,(k-.16)/.55))**.7
        z = 432+20*k
        p, q = seen(960-w,v,z), seen(960+w,v,z)
        rows.append([p,V((p.x+(q.x-p.x)*.5,p.y,p.z-1)),q])
    skin([[V((r[0].x,r[0].y,540))]+r+[V((r[2].x,r[2].y,540))] for r in rows],satin,False)
    low = rows[-1]
    skin([low,[p+V((0,1,12)) for p in low]],shroud,False,V((0,1,-.2)))
    tube([rows[0][0],rows[0][2]],.6,rim,6)
    # Between chute and panel hangs the rest of the housing.
    solid([[(a,b,c) for a,c in ((-74,482),(76,482),(76,640),(-74,640))] for b in (205,252)],shroud)
    solid([[(a,b,c) for a,c in ((-73,540),(77,540),(77,654),(-73,654))] for b in (236,336)],satin)
    # Lens and the tray around it, ahead of the box.
    solid([[(a,b,c) for b,c in ((142,512),(162,600),(182,600),(166,512))] for a in (-82,82)],satin)
    lens_ = paint('Projector', '24352f', .1, .1, .1)
    skin([[V((x,142+.2273*(z-512)-1.6,z)) for x in (-60,-30,0,30,60)] for z in (524,592)],lens_,False,V((0,-1,0)))
    for s in (-1,1):
        solid([[(s*a,b,c) for b,c in ((139,520),(157,600),(166,600),(148,520))] for a in (62,74)],trim_)
        lathe_y(s*68,147.6,560,3,nickel)
    solid([[(a,b,c) for b,c in ((157,600),(158.6,606),(186,606),(186,600))] for a in (-74,74)],case_)


def lathe_y(x, y, z, r, color, n=20):
    """Low screw head on a level surface."""
    loft([[(x+r*k*cos(i*tau/n),y-h,z+r*k*sin(i*tau/n)) for i in range(n)] for k,h in ((1,0),(1,1.6),(.7,2.2))][::-1],color,False)
    solid([[(x+a*r*.8,y-h,z+b*r*.16) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for h in (2.1,2.5)],shroud)


def pane(points, near, far, color):
    """Glass of an outline seen in the picture; its depth falls from `far` at the foot to `near`
    at the crown."""
    y0, y1 = max(v for _,v in points), min(v for _,v in points)
    out = [seen(u,v,far+(near-far)*(y0-v)/(y0-y1)) for u,v in points]
    solid([[tuple(p+V((0,0,d))) for p in out] for d in (0,2.4)],color)
    return out


def combiner():
    """Two arms with the glass between them, and a second pane behind the first."""
    crown = [(805,232),(830,220),(862,207),(900,197),(930,193),(960,192),(990,193),(1020,197),(1058,207),(1090,220),(1115,232)]
    out = pane([(846,545)]+[(822,470),(807,300)]+crown+[(1113,300),(1098,470),(1074,545)],518,556,glass)
    edge = paint('Glass edge', '9dbab4', .1, .1, .25)
    tube([p+V((0,0,1.2)) for p in out[2:-2]],.7,edge,6)
    second = [(829,262),(850,243),(880,226),(910,219),(960,216),(1010,219),(1040,226),(1070,243),(1091,262)]
    inner = pane([(852,540),(826,300)]+second+[(1094,300),(1068,540)],552,590,glass)
    tube([p+V((0,0,1.2)) for p in inner[1:-1]],.6,edge,6)
    for s in (-1,1):
        px = lambda u: u if s < 0 else 1920-u
        rows = []
        for u0,u1,v,z in ((805,838,268,512),(805,840,285,512),(806,843,330,516),(809,846,420,526),(815,849,490,534),(818,852,560,540)):
            a, b = seen(px(u0),v,z), seen(px(u1),v,z+4)
            back = lambda p,k: V((p.x*1.0,p.y+(4 if v < 300 else 0),z+k))
            rows.append([tuple(a),tuple(b),tuple(back(b,38)),tuple(back(a,42))])
        solid(rows,satin)
        # Flange that holds the glass, with its screws.
        for v,z in ((300,512),(395,521),(505,533)):
            p = seen(px(816 if v < 400 else 824),v,z)
            with seated(p,(1,0,0),(0,0,1)):
                slot(0,0,0,2.3,nickel)
        a, b = seen(px(805),268,511), seen(px(838),268,511)
        solid([[tuple(p+V((0,d,e))) for d,e in ((-3,0),(5,-1.4),(5,44),(-3,44))] for p in (a,a.lerp(b,.42))],trim_)
        solid([[tuple(p+V((0,d,e))) for d,e in ((1,0),(5,-1.4),(5,44),(1,44))] for p in (a.lerp(b,.6),b)],trim_)
        foot = [seen(px(811),540,538),seen(px(856),540,538)]
        solid([[tuple(p+V((0,d,e))) for d,e in ((-12,-2),(14,-4),(14,52),(-12,52))] for p in foot],trim_)
    # Pale duct that clears the windscreen, at the right.
    duct = [V(p) for p in ((104,196,640),(103,150,634),(108,96,630),(115,44,628),(119,24,628),(114,14,624),(98,13,616))]
    tube(smooth(duct,6),9.4,beige,18)
    lathe_ = smooth(duct,6)
    tube([*lathe_[-3:-1],lathe_[-1]+(lathe_[-1]-lathe_[-2]).normalized()],10.2,beige,18)


# --- Shield ------------------------------------------------------------------------------------------------------------------------
LEFT = [V((-52,156,606)),V((-92,170,603)),seen(800,547,600),seen(443,908,526)]
RIGHT = [V((52,156,606)),V((94,170,603)),seen(1127,547,600),seen(1490,908,522)]


def shield():
    """Two dark flanks from the crown down to the sills, with a rounded rubber edge."""
    roots = lambda s: [on_panel(s*40,191),on_panel(s*132,191),on_panel(s*167,227,Z-1),on_panel(s*304 if s > 0 else -296.4,379 if s > 0 else 388,Z-1)]
    for s,rim_ in ((-1,LEFT),(1,RIGHT)):
        root = roots(s)
        if s < 0:
            rim_ = rim_+[seen(447,922,527),seen(481,954,524)]
            root = root+[on_panel(-296.4,410,Z-1),on_panel(-296.4,446,Z-1)]
        else:
            rim_ = rim_+[seen(1489,926,522),seen(1412,985,521)]
            root = root+[on_panel(304.4,410,Z-1),on_panel(304.4,462,Z-1)]
        fine = lambda pts: [p.lerp(q,j/4) for p,q in zip(pts,pts[1:]) for j in range(4)]+[pts[-1]]
        a, b = fine(rim_), fine(root)
        rows = [[p.lerp(q,k) for p,q in zip(a,b)] for k in (0,.3,.65,1)]
        skin(rows,hide,True,V((-s*.7,.7,-.3)))
        outer = [[p+V((s*3,-3,k*30+1)) for p in row] for row,k in zip(rows,(0,.3,.65,1))]
        skin(outer,hide,True,V((s*.7,-.7,-.2)))
        # Outer skirt down to the nose.
        far = [p*1.5+V((-s*24,24,0)) for p in a]
        skin([outer[0],[p.lerp(q,.5) for p,q in zip(outer[0],far)],far],hood,True,V((s*.7,-.7,0)))
        edge_ = smooth(rim_[2:4],8)+smooth([rim_[3]]+rim_[4:],5)[1:]
        tube(smooth(rim_[:3],5)[:-1]+edge_,4.6,seal,14)
        for k in (.12,.34,.56,.78):
            p = rim_[2].lerp(rim_[3],k).lerp(root[2].lerp(root[3],k),.42)
            dome(p,V((-s*.6,.6,-.5)),2.2,screw,.5,12)
        dice = Random(7+s)
        for _ in range(12): # Rubbed spots of its edge.
            k = dice.random()
            m = dice.uniform(-2,2)
            p = rim_[2].lerp(rim_[3],k)+V((-s*m,-m,-4.5))
            u = (rim_[3]-rim_[2]).normalized()
            v = V((.7*s,-.7,0))
            l_, w = dice.uniform(.8,2.6), dice.uniform(.2,.6)
            skin([[p,p+u*l_],[p+v*w,p+u*l_+v*w]],rim,False,V((0,0,-1)))
    # Cover ahead of the head-up display, below the line of sight.
    skin([[V((x*z,(.31+.03*abs(x)**2)*z,z)) for x in (-.17,-.1,0,.1,.17)] for z in (606,700,800,900)],hood,True,V((0,-1,0)))


def outriggers():
    """Clip frame outside the left flank, and the box of the decoy lights outside the right one."""
    along = (LEFT[3]-LEFT[2]).normalized()
    out = V((-.7,-.71,0)).normalized()
    at = lambda s,o,d=0: LEFT[2]+along*s+out*o+V((0,0,d))
    # Bar with two clips and the webs that hold it.
    solid([[tuple(at(s,o,d)) for o,d in ((o0,6),(o0,14),(o0+5,14),(o0+5,6))] for s,o0 in ((52,34),(74,38),(186,37),(214,24))],satin)
    solid([[tuple(at(s,o,d)) for o,d in ((o0,2),(o0,18),(o0+4,18),(o0+4,2))] for s,o0 in ((48,30),(54,36))],satin)
    for s0,s1 in ((84,122),(140,164)):
        solid([[tuple(at(s,o,d)) for s in (s0,s1) for d in ((8,30) if s == s0 else (30,8))] for o in (3.6,38)],hood)
        for s in (s0+2,s1-2):
            solid([[tuple(at(s+k,o,d)) for k,d in ((-3.6,4),(3.6,4),(3.6,32),(-3.6,32))] for o in (1,40)],satin)
    for s in (72,190,268):
        solid([[tuple(at(s+k,o,d)) for k,d in ((-4,8),(4,8),(4,20),(-4,20))] for o in (0,9)],satin)
        solid([[tuple(at(s+k,o,d)) for k,d in ((-6,6),(5,6),(5,22),(-6,22))] for o in (9,13)],turned_)
    # Decoy lights.
    along = (RIGHT[3]-RIGHT[2]).normalized()
    out = V((.7,-.71,0)).normalized()
    n = along.cross(out).normalized()
    n = n if n.z > 0 else -n
    with seated(RIGHT[2]+along*56+out*18+V((0,0,4)),along,n):
        # x runs down along the flank, y away from it or towards it.
        k = 1 if V(n).cross(along).dot(out) > 0 else -1
        body = [(-50,13),(42,13),(50,7),(50,-9),(46,-13),(-50,-13)]
        casting(rounded([(a,b*k) for a,b in body],2.4,3),0,40,satin,1.2)
        casting(ringed(-15,0,60,21,1.6,3),-.7,3,boot,.4)
        for x,word,rgb in ((-37,'LL',CYAN),(-24.4,'EM',AMBER),(-11.8,'IR',ORANGE),(.8,'EO',ORANGE)):
            casting(ringed(x,0,9,9,1.4,3),-1.8,3,lens('LL '+word,rgb,'20302e'),.5)
            label(x,0,-1.8,word,3.4,dark,-radians(45))
        label(30,5*k,0,'EFF',4.4,white,-radians(45))
        lathe(33,-4*k,[(2,-1),(2.7,-1.4),(3.4,-1),(3.7,.2)],nickel,20)
        disc(33,-4*k,-1,2.2,chalk,2)
        slot(44,-7*k,0,2)


def steps():
    """Buttons that change the waypoint, on a post beside the panel."""
    with seated(on_panel(-309,424,Z-10),(1,0,-.2),(0,.309,.951)):
        casting(ringed(0,0,24,56,5,4),0,46,boot,2)
        for y,word in ((-12,'+'),(13,'-')):
            lathe(0,y,[(.05,-13),(7.4,-13),(8.6,-12),(9,-10),(9,0)],turned_,32)
            line(-4.4,y,4.4,y,-13.2,white,.9)
            if word == '+':
                line(0,y-4.4,0,y+4.4,-13.2,white,.9)
        for y in (-12,13):
            casting(ringed(17,y,9,20,1,2),-4,20,satin,.6)
            label(17,y,-4,'BUT' if y < 0 else 'N°',2.6,white,tau/4)


def clock_():
    """Clock in a cast frame at the left knee, with the small lamp beside it."""
    p = seen(512,964,520)
    with seated(p,(.95,-.05,.32),(-.36,.62,.76)):
        r = 24
        out = [(-27,-20),(-17,-29),(20,-30),(27,-25),(28,24),(22,30),(-20,30),(-27,24)]
        casting(rounded(out,6,4),4,14,trim_,1.8)
        rub(rounded(out,6,4),4,30,101,(.3,.8))
        for a,b in ((21,-23),(22,24),(-21,24)):
            domed(a,b,4,2.6)
        d = dial(0,0,r,4,1.3,3)
        scale_marks(0,0,d,r-.4,lambda v:v*6,range(0,60,5),range(60),1,white,.15)
        words(0,0,d,r*.62,lambda v:v*30,[(12,'12'),(3,'3'),(9,'9')],6.4)
        for h_ in (1,2,4,5,7,8,10,11):
            u, v = way(h_*30)
            line(u*r*.58,v*r*.58,u*r*.76,v*r*.76,d,white,1.4)
        ring(0,8,d-.2,6.6,.4,line_,.3,32)
        for name,r_,w,z,color in (('HOUR',12.4,1.9,1.4,chalk),('MINUTE',19.4,1.5,2.2,chalk),('SECOND',20.4,.6,3,white)):
            needle(name,0,0,d-z,r_,.2,w,color,.1)
        lathe(9,31,[(.05,-14),(4.6,-13.8),(5.6,-12.4),(5.8,0),(5.8,8)],boot,22)
        lathe(18,30,[(.05,-6),(2.2,-5.8),(2.6,-4),(2.6,6)],nickel,14)
    # Flood lamp on its clip.
    a = seen(466,1000,470)
    rod(tuple(a+V((0,-16,4))),tuple(a+V((0,20,0))),6,seal,18)
    rod(tuple(a+V((0,20,0))),tuple(a+V((2,34,0))),4.4,boot,16)
    solid([[tuple(a+V((x,y,z))) for x,z in ((-8,-3),(9,-3),(9,7),(-8,7))] for y in (6,11)],nickel)
    tube(smooth([a+V((0,34,0)),a+V((-6,46,-4)),a+V((-22,40,0)),a+V((-22,20,10))],6),1.3,chalk,8)
    solid([[tuple(p+V((x,y,z))) for x,z in ((-26,10),(10,14),(10,40),(-26,36))] for y in (24,58)],trim_)


with leaned(MID,Z,LEAN):
    sheet_()
    flight()
    warnings()
    armament()
    receiver()
    situation()
    engine()
    fuel()
    preparation()
    display()
    pedestal()
base()
with leaned(LOW,NEAR,TILT):
    controls_()
sight()
combiner()
shield()
outriggers()
steps()
clock_()

build('Mirage instruments','models/interior/mirage_front.glb','Mirage',(-.5,-.92),lit=True)

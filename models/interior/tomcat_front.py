"""F-14A front: air combat panel under its hood, flight instruments, vertical and horizontal
displays, engine tapes and the pedestal between the legs.

Run from repo root in Blender. Everything is drawn on a flat panel 760 mm ahead of the eye,
which then leans back about its middle; round and live faces keep their own frames. The printed
scales are the ones of tomcat.gd.
"""
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'767c80'),(rim,'5c5f63'),(screw,'55534e'),(panel,'3a3e45'),(hood,'3b4048'),(boot,'25272a'),(black,'1d1f22'),(face,'101214'),
        (key,'c0c2be'),(alloy,'b4b3ad'),(caution,'b9bbc4'),(red,'a8321f'),(yellow,'d09a1c')]:
    recolor(coat,rgb)
enamel = paint('Cockpit enamel', 'c2c5c3', .11, .05, .5)
navy = paint('Navy enamel', '4a4f59', .11, .1, .5)
worn_navy = paint('Worn navy', '565a61', .11, .15, .5)
case_ = paint('Unit frame', '35383d', .11, .1, .52)
turned_ = paint('Turned bezel', '1f2124', .1, .15, .42)
pale = paint('Knobs', 'd3d2ca', .16, .0, .45)
cream = paint('Ivory grips', 'cbbf9e', .16, .0, .45)
khaki = paint('Khaki', '6b6a50', .1, .1, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .0, .95)
tan = paint('Olive drab', '554d43', .08, .05, .6)
pad = paint('Padding', '3b414b', .05, .0, .62)
piping = paint('Trim', '746e5a', .08, .0, .7)
worn = paint('Machined edges', '96958f', .10, .5, .4)
brass = paint('Brass', '8d7452', .1, .6, .4)
nickel = paint('Nickel', '8c8a82', .1, .5, .38)
guard = paint('Guards', 'a92a1e', .16, .05, .42)
seal = paint('Rubber', '161718', .05, .0, .75)
print_ = paint('Print on lights', '4c4d58', .05, .0, .6)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'e0402c'
PANEL = 760
dice = Random(14)


def lens(name, rgb):
    """White glass that glows in a colour of its own."""
    index = paint(name,'b9bbc4',.16,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


# --- Small parts --------------------------------------------------------------------------------------
def domed(x, y, z, r=3.6, color=None):
    """Painted cross-head screw of the panel, on its washer."""
    color = alloy if color is None else color
    disc(x,y,z-.3,r*1.22,shroud,1)
    lathe(x,y,[(.05,z-2),(r*.55,z-1.8),(r*.9,z-1.1),(r*1.04,z+.2)],color,16)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-2.15,r*1.1,r*.26,.3,shroud,angle=b)


def slotted(x, y, z, r=4.4, color=None):
    """Quarter-turn fastener in its collar."""
    lathe(x,y,[(r*.8,z+.4),(r*.84,z-1),(r*1.05,z-1.4),(r*1.28,z-.9),(r*1.34,z+.4)],nickel if color is None else color,20)
    disc(x,y,z-.7,r*.8,worn if color is None else color,2)
    box(x,y,z-.9,r*1.5,r*.24,.4,shroud,angle=x*3+y*5)


def four(x, y, z, a, b, r=2.6, color=None):
    for i in (-a,a):
        for j in (-b,b):
            phillips(x+i,y+j,z,r) if color is None else phillips(x+i,y+j,z,r,color)


def capped(x, y, z, r=6.4, long=20, color=None, live=None):
    """Knurled barrel with a smooth coloured end."""
    color = pale if color is None else color
    disc(x,y,z-1.4,r+1.6,shroud,3)
    first = len(faces)
    milled(x,y,z-1,r*.98,r*.94,long*.52,18,khaki,mark=False)
    top, foot = z-long, z-long*.5
    lathe(x,y,[(.05,top-.4),(r*.55,top-.3),(r*.84,top+.4),(r*.98,top+2),(r,top+4),(r*.98,foot),(r*.6,foot)],color,32)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-long*.5),first,len(faces)))


def twist(x, y, z, r=5.4, long=15, angle=20):
    """Black knob at the corner of an instrument."""
    rod((x,y,z-long*.35),(x,y,z),r*.6,turned_,16)
    milled(x,y,z-long*.3,r,r*.94,long*.7,14,boot,angle)


def dial(x, y, w, r, z, corner=8, screws=2.9, deep=22):
    """Round instrument: cast case with cut corners, turned bezel, sunk face and its glass. Gives
    the depth where its print lies."""
    casting(ringed(x,y,w,w,corner,3,False),z,deep,case_,1.4)
    if screws:
        a = w/2-max(6.6,corner*.52)
        four(x,y,z,a,a,screws)
    lathe(x,y,[(r+.7,z-1),(r+.8,z-5.6),(r+1.5,z-6.8),(r+2.6,z-7.1),(r+3.6,z-6.2),(r+4.1,z-3.4),(r+4.4,z+1)],turned_)
    disc(x,y,z-1.2,r+.9,face,1)
    disc(x,y,z-6.3,r+1,clear,.2)
    return z-1.6


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z+.2,word,size,color)


def pointer_(name, x, y, z, r, w=4.4, tail=.22, color=None, hub=.12):
    """Broad pointer with a sharp end and a black boss."""
    first = len(faces)
    plate([(x-w*.28,y+r*tail),(x+w*.28,y+r*tail),(x+w*.5,y-r*.52),(x+w*.42,y-r*.72),(x,y-r*.97),(x-w*.42,y-r*.72),(x-w*.5,y-r*.52)],z,.8,pale if color is None else color)
    if hub:
        lathe(x,y,[(.05,z-1.8),(r*hub*.7,z-1.6),(r*hub,z-.8),(r*hub,z+.6)],boot,20)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def hollow(x, y, w, h, z, name, a, b, corner=3, rim_=3, color=None, dished=None):
    """Case with an opening for a live face of `a` by `b`: a turned lip around it, the face at
    its bottom. `dished` gives the corners of the opening."""
    n = 5
    opening = ringed(x,y,a+1,b+1,3 if dished is None else dished,n)
    lip = ringed(x,y,a+1+2*rim_,b+1+2*rim_,3+rim_ if dished is None else [d+rim_ for d in dished],n)
    casting(ringed(x,y,w,h,corner,n),z,20,case_ if color is None else color,1.2)
    lay = lambda pts, d: [(*p,d) for p in pts]
    if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(opening,opening[1:]+opening[:1])) < 0:
        opening, lip = opening[::-1], lip[::-1]
    mid = lambda t: [(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for p,q in zip(opening,lip)]
    loft([lay(opening,z+.6),lay(opening,z-2.6),lay(mid(.3),z-3.4),lay(mid(.7),z-3.2),lay(mid(1),z-1.8),lay(mid(1.06),z+.8)],turned_,True,False)
    screen(name,x,y,z-.3,a+(2 if dished else 0),b+(2 if dished else 0),crt)


def bands(x0, x1, y0, y1, at, step, w, slope, color):
    """Slanted stripes over a bent cover; `at` tells how deep it lies at a height."""
    n = 6
    c = y0-abs(slope)*(x1-x0)
    while c < y1+abs(slope)*(x1-x0):
        for i in range(n):
            quad = []
            for t in (i/n,(i+1)/n):
                x = x0+(x1-x0)*t
                shift = slope*(x-x0)
                quad.append((x,max(y0,min(y1,c+shift)),max(y0,min(y1,c+w+shift))))
            (a,p,q),(b,r,s) = quad
            if q-p > .05 or s-r > .05:
                rows = 4
                for j in range(rows):
                    u, v = j/rows, (j+1)/rows
                    pts = [(a,p+(q-p)*u),(b,r+(s-r)*u),(b,r+(s-r)*v),(a,p+(q-p)*v)]
                    start = len(verts)
                    verts.extend((*k,at(k[1])-.35) for k in pts)
                    face_ids(range(start+3,start-1,-1),color)
        c += step


# =====================================================================================================
Z = PANEL-8


def sheet_():
    """The white sheet, its folded sides and its screws."""
    half = [(0,300),(292,300),(318,326),(340,352),(372,408),(404,476),(414,522),(318,528),(316,648),(0,648)]
    whole = rounded(half[1:-1],5,3,False)
    plate(whole+[(-x,y) for x,y in whole[::-1]],PANEL,3,enamel)
    plate([(x*.99,y+2) for x,y in whole]+[(-x*.99,y+2) for x,y in whole[::-1]],PANEL+30,3,shroud)
    for s in (-1,1):
        box(s*317,588,PANEL-2,4,122,30,enamel)
        box(s*216,649,PANEL+1,204,3,30,enamel)
        for i,(x,y) in enumerate([(332,430),(158,440),(158,512),(244,526),(226,644),(336,400),(389,520),(304,540),(304,612),(238,648),(350,440)]):
            domed(s*x,y,PANEL,3.5,alloy if (i+s)%4 else brass)
        # Joint of the lower instrument plate.
        line(s*150,526.5,s*316,526.5,PANEL-.2,shroud,.7)
    # Fuel shut-off handles: striped plates whose tips show under the hood.
    for s in (-1,1):
        q = PANEL-14
        edge_ = [(s*203,300),(s*203,346),(s*299,346),(s*299,340)]
        casting(rounded(edge_,2,2),q,10,boot,.8)
        for a,b,w in [((s*207,303),(s*207,342),7),((s*207,342),(s*298,342),7),((s*297,337.6),(s*211,303),6.6)]:
            strip([a,b],q-.6,w,9)
        x = s*224
        label(x,319,q-.2,'FUEL\nSHUT\nOFF',4,white)
        label(x,332.6,q-.2,'PULL',5.6,white)
        line(s*236,318,s*236,337,q-.4,white,.7)
        label(s*255,333.6,q-.2,'FIRE EXT SW',3.8,white)
        arc(s*253,331,q-.6,8,1.4,-80,60,white)
        plate([(s*253+5,325.5),(s*253+11,328.6),(s*253+5.6,331)],q-.8,.4,white)


# --- Left: flight instruments --------------------------------------------------------------------------
climb = table([(-6,90),(-4,125),(-2,165),(-1,202),(-.5,240),(0,270),(.5,300),(1,338),(2,375),(4,415),(6,450)])
knots = table([(0,0),(80,9),(100,24),(120,45),(150,72),(200,104),(250,130),(300,153),(400,193),(500,229),(600,262),(700,293),(800,322),(850,336)])
mach = table([(0,40),(.4,75),(.7,130),(1,187),(1.2,215),(1.4,240),(1.6,262),(1.8,280),(2.0,297),(2.4,322)])
radio = table([(0,0),(100,45),(200,82),(300,120),(400,152),(600,186),(800,214),(1000,238),(2000,264),(3000,285),(4000,302),(5000,320)])


def flight():
    x, y, r = -287, 381, 29.5
    d = dial(x,y,71,r,Z,9)
    scale_marks(x,y,d,r,climb,[-6,-4,-2,-1,-.5,0,.5,1,2,4],[-5,-3,-1.5,-.75,-.25,.25,.75,1.5,3,5],1.2,white)
    words(x,y,d,r*.64,climb,[(-4,'4'),(-2,'2'),(-1,'1'),(-.5,'.5'),(.5,'.5'),(1,'1'),(2,'2'),(4,'4'),(6,'6')],7.4)
    label(x-9,y-6,d+.2,'UP',4.2,white)
    label(x-7.6,y+6.6,d+.2,'DOWN',4.2,white)
    label(x+2,y-10.6,d+.2,'1000 FT PER MIN',2.3,white)
    pointer_('CLIMB',x,y,d-2.4,r,3.6,.2)

    x, y, r = -198, 372, 43
    d = dial(x,y,98,r,Z,12)
    scale_marks(x,y,d,r,knots,[80,100,120,150,200,250,300,400,500,600,700,800],[90,110,130,140]+list(range(160,300,10))+list(range(320,860,20)),1.2,white,.13)
    words(x,y,d,r*.775,knots,[(80,'8'),(100,'10'),(120,'12'),(150,'15'),(200,'20'),(250,'25'),(300,'30'),(400,'40'),(500,'50'),(600,'60'),(700,'70'),(800,'80')],6.6)
    ring(x,y,d+.2,r*.655,.8,ivory,.8)
    scale_marks(x,y,d,r*.64,mach,[.4,.7,.8,.9,1,1.2,1.4,1.6,1.8,2,2.4],[.5,.6,.75,.85,.95,1.1,1.3,1.5,1.7,1.9,2.2],.9,white,.14)
    words(x,y,d,r*.44,mach,[(.7,'.7'),(1,'1.0'),(1.4,'1.4'),(1.8,'1.8'),(2.4,'2.4')],4.6)
    label(x+6,y-14,d+.2,'KNOTS\nX 10',3.2,white)
    label(x+13,y+7,d+.2,'MACH',3.6,white)
    pointer_('MACH',x,y,d-2,r*.66,3,.2,cream,0)
    pointer_('SPEED',x,y,d-3.4,r*.97,4,.2)
    twist(x-39,y+41,Z,5.6,14)

    x, y, r = -305, 469, 42
    d = dial(x,y,97,r,Z,26,3)
    scale_marks(x,y,d,r,radio,[0,100,200,300,400,600,800,1000,2000,3000,4000,5000],list(range(10,400,10))+[450,500,550,700,900]+list(range(1200,5000,200)),1.2,white,.13)
    words(x,y,d,r*.735,radio,[(v,str(v)) for v in (0,100,200,300,400,600,800,1000,2000,3000,4000,5000)],4.6)
    label(x+1,y-14,d+.2,'RADAR\nALTITUDE',5.2,white)
    label(x+6,y+8.6,d+.2,'FEET',3,white)
    ring(x-14,y+6,d-1.2,4.8,1.2,turned_,2,24)
    disc(x-14,y+6,d-.8,3.7,bulb('LOW ALT',RED,.3,1),1)
    box(x+6,y+17,d-.2,13,5.6,.6,ivory,.4)
    label(x+6,y+17,d-.2,'OFF',4,face)
    pointer_('RADALT',x,y,d-3,r*.97,3.6,.2)
    twist(x-42,y+47,Z,6.4,20)

    x, y, r = -204, 469, 42.5
    d = dial(x,y,98,r,Z,8,3.2)
    scale_marks(x,y,d,r,lambda v:v*36,range(10),[i/5 for i in range(50)],1.6,white,.15)
    words(x,y,d,r*.70,lambda v:v*36,[(i,str(i)) for i in range(10) if i != 7],11)
    label(x+14,y-13,d+.2,'ALT',6.6,white)
    box(x-14.4,y+1,d,24.6,13.4,.8,ivory,.4)
    screen('ALTITUDE',x-14.4,y+1,d-.3,22.4,11.4,crt)
    label(x-18,y+11,d+.2,'1000 FT',2.8,white)
    screen('BARO',x+18,y+7,d-.1,14,6,crt)
    label(x+18,y+1.4,d+.2,'IN HG',2.6,white)
    pointer_('ALTITUDE',x,y,d-3,r*.97,3.4,.24)
    twist(x-41,y+42,Z,5.6,17)
    disc(x+40,y+41,Z-1,4,boot,2)
    rod((x+40,y+41,Z-12),(x+40,y+41,Z),2.4,turned_,12)
    rod((x+41,y+53,Z-10),(x+40,y+41,Z-11),1.6,worn,8,2.2)
    label(x+27,y+45.4,Z,'RESET',2.8,white)
    tall(x+45.6,y+29,Z,'STDBY',2.6,3.4)

    # Check lists on the outboard corners.
    lists = [('LAND',['ARMT','FUEL','HOOK','ANTI SKID','WINGS','WHEELS','FLAPS','AUTO PILOT','AUTO THROT','DLC','HARNESS']),
        ('TAKE\nOFF',['BRAKES','FUEL','CANOPY','SEAT','STAB AUG','TRIM','WINGS','FLAPS','CONTROLS','HARNESS'])]
    for s,(title,lines) in zip((-1,1),lists):
        casting(rounded([(s*x,y) for x,y in [(359,410),(379,408),(411,512),(400,520),(363,520)]],4,3),Z,6,case_,1)
        for a,b in ((369,418),(369,512),(401,511)):
            phillips(s*a,b,Z,2.9,nickel)
        b = 429 if '\n' not in title else 430
        label(s*372,b,Z,title,4.8,white)
        line(s*366,b+(4.4 if '\n' not in title else 6.6),s*378,b+(4.4 if '\n' not in title else 6.6),Z-.3,white,.5)
        for i,word in enumerate(lines):
            label(s*(373+i*1.3),442+i*6,Z,word,3.7,ivory)


# --- Right: standby horizon, radios, bearing and threat scope --------------------------------------------
def bearings():
    x, y, r = 191, 384, 29
    casting(ringed(x,y,75,75,9,3,False),Z,22,case_,1.4)
    for i,j,c in ((-1,-1,nickel),(1,-1,boot),(-1,1,brass)):
        phillips(x+i*31,y+j*31,Z,3.1,c)
    lathe(x,y,[(r+1,Z-1),(r+1.2,Z-7.6),(r+2.2,Z-9.2),(r+4,Z-9.4),(r+5.6,Z-8),(r+6.2,Z-4),(r+6.5,Z+1)],turned_)
    ring(x,y,Z-4,r+1.4,5.4,face,4)
    screen('STANDBY',x,y,Z-1.4,48,48,crt)
    for a in range(-60,61,10):
        u,v = way(a)
        long = 4.6 if a%30 == 0 else 3
        line(x+u*24.8,y+v*24.8,x+u*(24.8+long),y+v*(24.8+long),Z-4.6,white,1.1 if long > 4 else .8)
    for s in (-1,1):
        line(x+s*24.6,y,x+s*29.8,y,Z-4.6,white,1.6)
    disc(x,y,Z-8.4,r+1.4,clear,.2)
    # Knob that cages it, before a pale quadrant.
    a, b = x+29, y+31
    arc(a,b,Z-.6,13,3,-70,50,pale)
    phillips(a+7,b-9,Z-.4,1.8)
    rod((a,b,Z-19),(a,b,Z),4.2,turned_,16)
    lathe(a,b,[(.05,Z-24),(2.6,Z-24),(3,Z-25.6),(6.6,Z-27),(8.4,Z-26),(8.8,Z-23),(8.2,Z-19.6),(5,Z-18.6),(4,Z-17)],boot,28)
    phillips(a,b,Z-23.8,2.2,brass)

    for y,title,name,knob_ in [(364,'UHF','UHF','DIM'),(403,'VHF/UHF','VHF','BRT')]:
        x = 279
        q = Z-2
        casting(ringed(x,y,102,38.4,2,3),q,18,case_,1.2)
        for i in (-1,1):
            phillips(x+i*46.4,y-14,q,2.5)
            phillips(x+i*46.4,y+14,q,2.5,nickel)
        # The counter in its deep window.
        outer, inner = ringed(x-3,y-8,78,17,2,3), ringed(x-3,y-8,69,12,1,3)
        collar(outer,inner,q-3.4,q+1,turned_,shroud,q+.6)
        screen(name,x-3,y-8,q-.2,68,11,crt)
        label(x-4,y+6.4,q,title,6.4,white)
        label(x-24,y+14.6,q,'TEST',3.8,white)
        label(x+20,y+14.6,q,knob_,3.8,white)
        lathe(x-29,y+7,[(.05,q-3),(2.8,q-2.8),(3.4,q-1.6),(3.6,q)],khaki,16)
        capped(x+34,y+9,q,4.2,17)

    # Bearing, distance and heading: a card that turns under two pointers.
    x, y, r = 198, 471, 42.5
    d = dial(x,y,97,r,Z,24,3.2)
    first = len(faces)
    disc(x,y,d+.2,r-3,face,1)
    for a in range(0,360,5):
        u,v = way(a)
        long = 5 if a%10 == 0 else 3
        line(x+u*(r-3.4),y+v*(r-3.4),x+u*(r-3.4-long),y+v*(r-3.4-long),d-.2,white,1.1 if long > 4 else .7)
        if a%30 == 0:
            label(x+u*(r-14),y+v*(r-14),d+.2,str(a//10),7.6,white,radians(a))
    moving.append(('Needle CARD',dial_frame(x,y,d),first,len(faces)))
    for a in range(0,360,45):
        u,v = way(a)
        w = 2.4 if a%90 == 0 else 1.6
        plate([(x+u*(r+.4)-v*w,y+v*(r+.4)+u*w),(x+u*(r+.4)+v*w,y+v*(r+.4)-u*w),(x+u*(r-3.4),y+v*(r-3.4))],d-1.4,.5,white)
    # A single pointer to the TACAN station and a double one to the target.
    first = len(faces)
    line(x,y-32,x,y+32,d-1.8,ivory,.5)
    plate([(x-3.6,y-25),(x+3.6,y-25),(x,y-37)],d-2,.6,pale)
    line(x,y+22,x,y+34,d-2,pale,2.6)
    moving.append(('Needle TACAN',dial_frame(x,y,d-2),first,len(faces)))
    first = len(faces)
    for s in (-1,1):
        line(x+s*3,y-24,x+s*3,y+24,d-2.6,ivory,.4)
        plate([(x+s*2.2,y-23),(x+s*6.4,y-21),(x+s*4,y-28),(x,y-37),(x,y-30)],d-2.8,.6,pale)
        line(x+s*3,y+22,x+s*3,y+33,d-2.8,pale,1.6)
    moving.append(('Needle TARGET',dial_frame(x,y,d-2.8),first,len(faces)))
    lathe(x,y,[(.05,d-4),(2.6,d-3.6),(3.4,d-2),(3.4,d)],turned_,20)
    box(x+15,y+13,d-.4,15.4,8,.6,black)
    screen('DISTANCE',x+15,y+13,d-.7,14,7,crt)

    # Threat scope.
    x, y = 299, 470
    casting(ringed(x,y,100,100,5,3),Z,22,case_,1.4)
    four(x,y,Z,43,43,3.1)
    lathe(x,y,[(43,Z-1),(43.4,Z-5),(44.4,Z-6.4),(46,Z-6.4),(47.4,Z-4.6),(47.8,Z+1)],turned_,72)
    disc(x,y,Z-.8,44,crt,1)
    screen('THREAT',x,y,Z-1.6,86,86,crt)
    label(x+21,y+46,Z,'INT',4.6,white)
    twist(x+40,y+42,Z,6.4,18,140)

    # Red pull under the compass, on its bright rod.
    q = PANEL-8
    rod((176,524,q),(196,522.6,q),4,guard,16)
    rod((196,522.6,q),(222,521,q),2,alloy,10)
    for x in (201,219):
        box(x,524,q-1,5,8,12,nickel,1)


# --- Lower left: engines ------------------------------------------------------------------------------------
def engine_group():
    for x,y,name in [(-282,565,'OIL L'),(-246,557,'OIL R'),(-280,593,'NOZZLE L'),(-244,585,'NOZZLE R')]:
        r, q = 13, PANEL-1
        lathe(x,y,[(r+.4,q-.8),(r+.6,q-3.6),(r+1.3,q-4.6),(r+2.2,q-4),(r+2.7,q+1.4)],turned_,40)
        disc(x,y,q-1,r+.7,face,1)
        disc(x,y,q-4,r+.8,clear,.2)
        d = q-1.4
        if name.startswith('OIL'):
            f = lambda v: 158+v*2.3
            scale_marks(x,y,d,r-.4,f,range(0,101,10),range(5,101,10),.8,white,.26)
            words(x,y,d,r*.52,f,[(20,'20'),(60,'60'),(100,'100')],3.4)
            label(x+4,y+4.4,d+.2,'PSI\nOIL',2.4,white)
        else:
            f = lambda v: 270+v*48
            scale_marks(x,y,d,r-.4,f,range(6),[i+.5 for i in range(5)],.8,white,.26)
            words(x,y,d,r*.52,f,[(i,str(i)) for i in range(6)],3.6)
        pointer_(name,x,y,d-1.2,r*.94,2.4,.18,None,.2)
    for x,y in ((-263,546),(-299,578),(-226,602),(-263,610),(-228,570),(-298,548)):
        domed(x,y,PANEL,3)
    hollow(-267,631,74,58,PANEL-6,'HYDRAULIC',56,42,9,3.4,None,(9,9,9,9))
    four(-267,631,PANEL-6,31.6,23.6,2.9,brass)
    for x,name in ((-209,'RPM'),(-168,'TIT'),(-127,'FUEL FLOW')):
        hollow(x,584,40,128,PANEL-7,name,26,100,1.4,2)
        for s in (-1,1):
            for v in (-58.6,58.6):
                phillips(x+s*14,584+v,PANEL-7,2.4)
        for s in (-1,1):
            line(x+s*18.6,522,x+s*18.6,646,PANEL-7.2,worn,.3)


# --- Lower right: fuel, load and clock ------------------------------------------------------------------------
def quantities():
    x, y, q = 178, 585, PANEL-7
    n = 5
    casting(ringed(x,y,103,128,4,n),q+4,20,case_,1.4)
    collar(ringed(x,y,102.4,127.4,3.6,n),ringed(x,y,89,113,(24,24,32,32),n),q,q+5,case_,turned_,q+4)
    screen('FUEL',x,y,q+3.6,90,114,crt)
    for a,b,c in ((-46,-58,boot),(46,-58,boot),(-46,58,brass),(46,58,nickel)):
        phillips(x+a,y+b,q,2.7,c)
    twist(x+38,y-46,q,6,15)
    x, y, r = 269, 557, 27
    d = dial(x,y,65,r,PANEL-7,7,2.7)
    load = lambda g: 255+g*22.5
    scale_marks(x,y,d,r,load,range(-4,11,2),range(-5,11),1.1,white,.18)
    words(x,y,d,r*.64,load,[(g,str(g)) for g in range(-4,11,2)],6)
    label(x,y-9.6,d+.2,'ACCELERATION\nG UNITS',2.4,white)
    for name,angle_ in (('',load(1)-6),('',load(6.4))): # Marks left at the least and the most.
        u, v = way(angle_)
        line(x,y,x+u*r*.86,y+v*r*.86,d-1.4,ivory,1.1)
    pointer_('LOAD',x,y,d-2.6,r*.96,2.8,.2)
    lathe(x-28,y+29,[(.05,PANEL-13),(3,PANEL-12.6),(4,PANEL-11),(4.2,PANEL-7)],cream,20)
    x, y, r = 270, 624, 28
    d = dial(x,y,67,r,PANEL-7,7,2.7)
    scale_marks(x,y,d,r-4,lambda v:v*6,range(0,60,5),range(60),1,white,.1)
    words(x,y,d,r*.60,lambda v:v*30,[(i,str(i)) for i in range(1,13)],6.2,white)
    words(x,y,d,r*.94,lambda v:v*6,[(i*5,str(i*5 or 60)) for i in range(12)],2.4)
    for name,r_,w,z,color in [('HOUR',15,3,1.4,pale),('MINUTE',22,2.4,2.4,pale),('SECOND',24,.8,3.2,white)]:
        needle(name,x,y,d-z,r_,.2,w,color,.1)
    twist(x+29,y-28,PANEL-7,4,10)


# --- Vertical display -----------------------------------------------------------------------------------------
V = 715


def vertical():
    x, y = 2, 429
    n = 6
    def outer(grow=0):
        pts = ringed(2.5,443.5,282+grow,187+grow,(3,3,16,16),n)
        return [((p-2.5)*(1-max(0,q-492)/44*.10)+2.5,q) for p,q in pts]
    opening = lambda t, r=13: ringed(x,429.5,161+t,161+t,r+t*.5,n)
    lay = lambda pts, d: [(*p,d) for p in pts[::1]]
    # Its casting, with a raised double frame that falls in toward the tube.
    collar(outer(),opening(13),V,V+16,navy,navy,V+3)
    first = len(faces)
    rows = [lay(opening(1),V+9),lay(opening(1),V+3),lay(opening(3),V+.6),lay(opening(5.4),V-.6),lay(opening(6.4),V-.2)]
    loft(rows,turned_,True,False)
    loft([lay(opening(6.4),V-.2),lay(opening(7.6),V+1.2),lay(opening(9),V-1.6),lay(opening(11.6),V-2.4),lay(opening(13.4),V-1.4),lay(opening(14.4),V+1.4)],worn_navy,True,False)
    solid([[(a,b,d) for a,b in outer(-2)] for d in (V+14,V+49)],navy)
    casting(opening(6),V+9.4,3,crt,.4)
    screen('VDI',x,428,V+8.6,155,156,crt)
    # Rounded shoulder that carries the knobs, a seam around it.
    for s in (-1,1):
        path = [(s*139+2,458),(s*108+2,460),(s*100+2,468),(s*99+2,512),(s*92+2,521),(s*60+2,522.6)]
        for a,b in zip(path,path[1:]):
            line(*a,*b,V-.3,shroud,.9)
            line(a[0],a[1]-1,b[0],b[1]-1,V-.2,worn,.4)
    # Latch at its foot: a brass block between two lugs.
    casting(ringed(x,530,64,9.4,2,3),V-3,8,worn_navy,1)
    box(x,530.4,V-5,34,5.4,5,brass,1,bevel=.6)
    for i in range(3):
        line(x-15,528.6+i*1.8,x+15,528.6+i*1.8,V-5.3,shroud,.5)
    for s in (-1,1):
        box(x+s*24,530,V-5,9,8.6,6,brass,2,bevel=.8)
        phillips(x+s*24,530,V-5,2.2,worn)
        slotted(x+s*41,527,V,3.6,alloy)
    for a,b,title,color,side in [(-122,473,'HUD\nBRT',pale,1),(-123,510,'VDI\nBRT',pale,1),(-97,529,'VDI CONT',pale,1),(126,473,'HUD\nTRIM',pale,-1),(128,510,'VDI\nTRIM',guard,-1)]:
        capped(a,b,V,7,21,color)
        long = '\n' in title
        label(a+side*(18 if long else 29),b-3 if long else b+1,V,title,5.2,white)
    phillips(-121,491.5,V,3.4,alloy)
    phillips(127,491.5,V,2.6,alloy)
    for a,b in ((-133,356),(137,356),(-94,354),(98,354)):
        phillips(a,b,V,2.6,worn)

    # Lamps of the engine fires: milky glass in chipped frames.
    for s,name in ((-1,'L FIRE'),(1,'R FIRE')):
        casting(ringed(s*122,364,50,19,2.4,3),V-6,12,worn,1)
        casting(ringed(s*122,364,45,14,1.6,3),V-8.4,6,lens('Lamp '+name,RED),1)
        label(s*122,364,V-8.4,name,7,print_)
    # Ladders of advisory lights, drawn live behind their slats.
    for s,yy,h,name,rows_ in ((-1,414,82,'ADVISORY L',11),(1,393,38,'ADVISORY R',4)):
        a = s*113+2
        hollow(a,yy,54,h+9,V-3,name,46,h,2,1.4,worn_navy)
        for i in range(1,rows_):
            box(a,yy-h/2+h*i/rows_,V-4.6,47,1.5,4,worn_navy,bevel=.4)
        for u in (-1,1):
            for v in (-1,1):
                phillips(a+u*24.4,yy+v*(h/2+2.4),V-3,1.9,worn)
            box(a+u*12,yy+h/2+6.4,V-5,7,5,6,worn_navy,1,bevel=.6)
    # Handle of the red filter, its name on a white tongue.
    rod((127,424,V-9),(127,424,V),5,nickel,16)
    phillips(127,424,V-9,4,worn)
    solid([[(127+k+u,426+v,V-10-d) for u,v,d in ((-4.6,-13,0),(4.6,-13,0),(5.4,26,4),(-3,26,4))] for k in (0,)]+
        [[(127+u,426+v,V-6-d) for u,v,d in ((-4.6,-13,0),(4.6,-13,0),(5.4,26,4),(-3,26,4))]],pale)
    tall(127.6,434,V-14.6,'FILTER',4,5.2,print_)
    # Sides and top run back to the sheet.
    for s in (-1,1):
        box(s*140+3,443,V+4,3,184,46,navy)


# --- Horizontal display -------------------------------------------------------------------------------------------
H = 716


def horizontal():
    x, n = 3, 6
    def outer():
        pts = ringed(x,650,226,228,(3,3,7,7),n)
        return [((p-x)*(1-max(0,q-560)/200*.055)+x,q) for p,q in pts]
    opening = lambda t, r=12: ringed(x,646.5,160+t,206+t,r+t*.5,n)
    lay = lambda pts, d: [(*p,d) for p in pts]
    collar(outer(),opening(8),H,H+14,navy,navy,H+3)
    loft([lay(opening(0),H+10),lay(opening(0),H+2),lay(opening(2.4),H-.8),lay(opening(5.4),H-1.6),lay(opening(8),H-.8),lay(opening(9),H+1.4)],turned_,True,False)
    solid([[((a-x)*.99+x,b,d) for a,b in outer()] for d in (H+12,H+64)],navy)
    casting(opening(6),H+10.4,3,crt,.4)
    screen('HSD',x,646,H+8.6,158,203,crt)
    # Seams of its frame.
    for s in (-1,1):
        line(x+s*86.5,541,x+s*86.5,757,H-.3,shroud,.7)
    line(x-86.5,757,x+86.5,757,H-.3,shroud,.7)
    for u,v,c in ((-94,752,nickel),(100,752,nickel)):
        phillips(u,v,H,4.2,c)
    # The knobs are of several makes.
    capped(-97,569,H,6.4,17)
    label(-97,556.4,H,'HDG',4,white)
    twist(-98,617,H,6.6,17,150)
    lathe(-98,617,[(3,H-17),(4.6,H-17.2),(5.4,H-16)],brass,24)
    capped(103,569,H,6.6,17,nickel,'RANGE')
    label(103,556.4,H,'CRS',4,white)
    lathe(103,617,[(.05,H-10),(3,H-9.8),(5.2,H-8),(6,H-4),(7.4,H-2),(7.8,H+.4)],cream,28)
    label(103,628,H,'TEST',4,white)
    disc(103,617,H-10.6,2,guard,1)
    label(-98,629,H,'BRT',4,white)
    for u in (-97,103):
        border(ringed(u,593,18,17,1.4,2),H-.3,worn,.6)
        label(u,593,H,'HDG/\n/BRT' if u < 0 else 'CRS/\n/TEST',4.2,white)
    ring(103,643,H-1.4,6.2,1.4,boot,2,24)
    disc(103,643,H-.6,4.8,shroud,1)
    for i in range(3): # Its flag, a small warning wheel.
        a = i*tau/3
        plate([(103+4.4*cos(a+q),643+4.4*sin(a+q)) for q in (0,.26,.52,.78,1.04)]+[(103,643)],H-1,.4,nickel)
    label(103,653.4,H,'BIT',3.8,white)
    slotted(-98,644,H,3,nickel)
    slotted(103,664,H,3,nickel)


# --- Air combat panel, in its hood -----------------------------------------------------------------------------------
A = 680


def combat():
    out = rounded([(-157,214),(157,214),(158,296),(136,343),(-136,343),(-158,296)],4,3)
    casting(out,A,16,panel,1.6)
    for s,name in ((-1,'ALPHA'),(1,'SWEEP')):
        hollow(s*175,266,37,107,A-1,name,27,79,2,1.8)
        for v in (-47.6,47.6):
            slotted(s*175,266+v,A-1,3,boot)
    # Cover of the air combat switch: a bent red sheet with white stripes, down over it.
    fold = [(236,6),(244,9),(262,17),(284,20),(289,15),(292,11),(304,10.6)]
    def deep(y):
        for (a,p),(b,q) in zip(fold,fold[1:]):
            if y <= b:
                return A-(p+(q-p)*max(0,y-a)/(b-a))
        return A-fold[-1][1]
    for (a,p),(b,q) in zip(fold,fold[1:]):
        w0, w1 = (13.5 if v < 288 else 9 for v in (a,b))
        solid([[(-122-w0,a,A-p),(-122+w0,a,A-p),(-122+w1,b,A-q),(-122-w1,b,A-q)],[(-122-w0,a,A-p+2),(-122+w0,a,A-p+2),(-122+w1,b,A-q+2),(-122-w1,b,A-q+2)]],guard)
    for s in (-1,1):
        solid([[(-122+s*12+k,a,A-p+.5) for a,p in fold[:5]]+[(-122+s*12+k,288,A-1),(-122+s*12+k,236,A-1)] for k in (-1,1)],guard)
        box(-122+s*15.4,243,A-11,5,10,11,nickel,1,bevel=.8)
        phillips(-122+s*15.4,243,A-11,1.8,worn)
    bands(-135,-109,238,285,deep,13,4.4,-.62,white)
    rod((-138,240,A-7),(-106,240,A-7),2.4,nickel,12)
    label(-147,303,A,'ACM',6,white)
    label(-103,303,A,'JETT',5,white)
    for a,b,color in ((-143,316,alloy),(-119,316,boot),(118,314,boot),(143,314,alloy)):
        slotted(a,b,A,5,color)
    # Conditions of the shot, in pale frames.
    for i,(word,rgb) in enumerate([('SEAM LOCK',GREEN),('COLLISION',GREEN),('HOT TRIG',RED)]):
        b = 269+i*12.4
        collar(ringed(-73,b,34.6,11.6,1.6,3),ringed(-73,b,29.6,7.4,.8,3),A-3.4,A+1,worn,worn,A-1.6)
        box(-73,b,A-2,30,8,2,case_)
        label(-73,b,A-2,word,5,bulb(word,rgb,.3,.6))
    for i,(title,up,low,rgb) in enumerate([('GUN RATE','HIGH','LOW',RED),('SW COOL','ON','OFF',RED),('MSL PREP','ON','OFF',RED)]):
        a = -34+i*35
        label(a,237,A,title,5.8,white)
        pair(a,257,up,low,rgb,title+' ')
    for a,b in ((-48,284),(63,233),(56,300),(-86,233),(134,300),(-100,222),(74,222)):
        slotted(a,b,A,3.8,boot if (a+b)%3 else nickel)
    label(62,284,A,'+',5,white)
    # Master caution over the turn and slip.
    casting(ringed(2,286,50,18.6,2.4,3),A-4,8,worn,1)
    casting(ringed(2,286,44,13,1.4,3),A-6.4,6,lens('MasterCaution','d08a1c'),1)
    label(2,286,A-6.4,'MASTER CAUTION',4.6,print_)
    casting(ringed(1,319,77,44,4,3,False),A-3,10,case_,2)
    four(1,319,A-3,33.4,17,2.7,nickel)
    collar(ringed(1,319,52,33,3,3),ringed(1,319,42.6,25.6,1.6,3),A-5.4,A-1,turned_,shroud,A-3.4)
    screen('TURN',1,319,A-3.8,42,25,crt)
    # Mode and step.
    label(86,281,A,'MODE/STP',5.8,white)
    pair(86,299,'NORM','BRSIT',RED,'')
    # Master arm: a striped red base around the ivory lever.
    label(95,221.6,A,'MASTER\nARM',5.8,white)
    for v,word in ((240,'ON'),(252,'OFF'),(264,'TNG')):
        label(104,v,A,word,5.2,white)
    casting(ringed(126,250,28,56,2.4,3),A-5,8,guard,1)
    bands(113,139,224,238,lambda b: A-5,11,4,-.62,white)
    bands(113,139,264,276.4,lambda b: A-5,11,4,-.62,white)
    for s in (-1,1):
        solid([[(126+s*13+k,b,A-d) for b,d in ((224,5),(224,14),(250,17),(276,10),(276,5))] for k in (-1.2,1.2)],guard)
    box(126,252,A-5.4,15,24,2,shroud,5)
    lathe(126,252,[(4.4,A-5),(5,A-8.4),(6.6,A-8.8),(7.6,A-7),(7.8,A-5)],nickel,24)
    first = len(faces)
    rod((126,252,A-26),(126,252,A-5),3,nickel,16,2.6)
    lathe(126,252,[(.05,A-45),(3.6,A-44.6),(6,A-43),(6.9,A-40),(6.9,A-30),(5.4,A-26),(2.4,A-25)],cream,28)
    moving.append(('Switch ARM',dial_frame(126,252,A-3),first,len(faces)))
    # Flags of the stations, behind their windows.
    for s in (-1,1):
        x = -88.5 if s < 0 else 91.5
        box(x,324,A-1.8,92,13,4,shroud,1)
        screen('STATIONS '+('L' if s < 0 else 'R'),x,324,A-2.3,90,8.6,crt)
        for i in range(4):
            a = x-36.6+i*24.4
            collar(ringed(a,324,20.6,14.6,1.6,3),ringed(a,324,14.6,7.6,.8,3),A-5,A,panel,turned_,A-2.4)
            label(a,336.6,A,(('1A','1B','3','4'),('5','6','8B','8A'))[s > 0][i],5,white)
        for i in range(5):
            box(x-48.8+i*24.4,324,A-3,5 if 0 < i < 4 else 4,14.6,4,panel)


def pair(x, y, up, low, rgb, title):
    """Two dark lights, one above the other, deep in a square frame."""
    collar(ringed(x,y,28,28,2,3),ringed(x,y,22.4,22.4,1,3),A-4,A+1,turned_,shroud,A-1)
    for v,word in ((-5.7,up),(5.7,low)):
        box(x,y+v,A-2.2,22,10.6,3,shroud,.8,bevel=.5)
        label(x,y+v,A-2.2,word,6,bulb(title+word,rgb,.25,.7))


# --- Hood ------------------------------------------------------------------------------------------------------------
def brow(x):
    return 206-20*(abs(x)/219)**2


def hooded():
    """A padded brow over the panel and a cheek on each side, in one piece of grained hide."""
    steps = [-216+i*432/36 for i in range(37)]
    left_out = [(-203,300),(-209,295.4),(-225,281.4),(-230.4,275.4),(-230.8,270),(-227,236),(-222.6,197),(-221.4,190.4),(-218.4,186.2)]
    left_in = [(-198,297.6),(-197.6,295),(-197,290),(-196.7,286),(-196.4,276),(-195,240),(-193.8,212),(-192.4,205.4),(-186,202.6)]
    out = left_out+[(x,brow(x)-1.4) for x in steps[1:-1]]+[(-x,y) for x,y in left_out[::-1]]
    in_ = left_in+[(x*.862,brow(x)+13.4) for x in steps[1:-1]]+[(-x,y) for x,y in left_in[::-1]]
    near = lambda x, y: 658+3*(max(0,y-230)/60)**2-3*(abs(x)/219)**2
    lay = lambda pts, k, d: [(p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k,near(*p)+d) for p,q in pts]
    both = list(zip(out,in_))
    rows = [(-.02,150),(-.02,60),(0,12),(.04,5),(.14,1.4),(.30,0),(.68,0),(.86,1.4),(.96,5),(1,12),(1,70)]
    start = len(verts)
    n = len(out)
    for k,d in rows:
        verts.extend(lay(both,k,d))
    for j in range(len(rows)-1):
        for i in range(n-1):
            p = start+j*n+i
            face_ids((p,p+n,p+n+1,p+1),pad if j < 9 else tan,True)
    # Lid that runs back over it, and its worn piping.
    lid = [(x,brow(x)-1.4) for x in steps]
    for deep_,drop,color in [((150,240),(0,10),pad)]:
        start = len(verts)
        for d,k in zip(deep_,drop):
            verts.extend([(x*(1.0 if d == 150 else .98),y+k,658+d) for x,y in lid])
        m = len(lid)
        for i in range(m-1):
            face_ids((start+i,start+m+i,start+m+i+1,start+i+1),color,True)
    for path,r in ((lay(both,.06,3.6),.8),(lay(both,.93,2.6),.7)):
        for p,q in zip(path,path[1:]):
            rod(p,q,r,piping,6)
    # Its sides end at the sheet.
    for s in (-1,1):
        for (x,y),(a,b) in zip(left_out[1:4],left_out[2:5]):
            pass
        solid([[(s*200,298,664),(s*229,275,664),(s*221,190,664),(s*196,206,664)],[(s*205,306,808),(s*236,284,808),(s*228,196,808),(s*200,206,808)]],pad)
    # Dark back of the hood, and the space under it.
    plate([(-196,205),(196,205),(196,322),(150,350),(-150,350),(-196,322)],A+14,70,shroud)


# --- Under the panel -----------------------------------------------------------------------------------------------------
def beneath():
    # The wall ahead of the feet and the lip of the sheet.
    for s in (-1,1):
        plate([(s*a,b) for a,b in [(108,648),(340,648),(340,712),(108,712)]],905,8,enamel)
        plate([(s*a,b) for a,b in [(108,640),(330,640),(330,820),(108,820)]],990,4,shroud)
        for i in range(8):
            box(s*212,652+i*7,896-i*2,196,2.4,6,rim)
        rod((s*112,708,884),(s*326,708,884),6,enamel,16)
        # Guards beside the pedestal: bent plates with pale worn edges.
        path = [(113,702,714),(127,744,707),(136.6,796,701),(133,850,698),(114,960,696),(90,1092,692)]
        fine = []
        for (p,q) in zip(path,path[1:]):
            for i in range(4):
                fine.append(Vector(p).lerp(q,i/4))
        fine.append(Vector(path[-1]))
        smooth_ = [fine[0]]+[(fine[i-1]+fine[i]*2+fine[i+1])/4 for i in range(1,len(fine)-1)]+[fine[-1]]
        for a,b in zip(smooth_,smooth_[1:]):
            solid([[(s*(a.x+k),a.y,a.z),(s*(b.x+k),b.y,b.z),(s*(b.x+k*.6),b.y,b.z+170),(s*(a.x+k*.6),a.y,a.z+150)] for k in (-1.6,1.6)],navy,True)
            rod((s*a.x,a.y,a.z),(s*b.x,b.y,b.z),2.7,enamel,10)
        inner = [Vector((s*(p.x-7),p.y+4,p.z+24)) for p in smooth_[4:-4]]
        for a,b in zip(inner,inner[1:]):
            rod(tuple(a),tuple(b),1.2,worn,8)
    # Pedestal: a pale frame around a dark bay with two gauges.
    q = 748
    for s in (-1,1):
        plate([(s*a,b) for a,b in [(66,758),(97,758),(97,1092),(66,1092)]],q,4,enamel)
        box(s*96,920,q,3,344,170,navy)
        box(s*67,920,q+2,2,344,60,navy)
        for v in (772,846,934,1022,1078):
            domed(s*84,v,q,3.3,brass if v in (772,1022) else alloy)
    plate([(-97,750),(97,750),(97,766),(-97,766)],q+1,4,navy)
    plate([(-70,756),(70,756),(70,1092),(-70,1092)],q+44,4,shroud)
    x, y = -40, 800
    d = dial(x,y,50,20,q+4,6,2.2,16)
    f = lambda v: 220+v*5.6
    scale_marks(x,y,d,20,f,range(0,51,10),range(0,51,5),1,white,.2)
    words(x,y,d,12.4,f,[(v,str(v)) for v in range(0,51,10)],4.4)
    label(x,y+13,d+.2,'CABIN PRESS',2.6,white)
    for name,angle_ in (('',f(8)),):
        u, v = way(angle_)
        line(x-u*3,y-v*3,x+u*17,y+v*17,d-2,pale,2)
    lathe(x,y,[(.05,d-3.4),(2,d-3),(2.6,d-1)],boot,16)
    x, y = 36, 806
    casting(ringed(x,y,62,46,4,3),q+4,16,case_,1.2)
    four(x,y,q+4,26.6,18.6,2.2)
    label(x,y-17,q+4,'BRAKE',4.8,white)
    for s,word in ((-1,'AUX'),(1,'PARK')):
        collar(ringed(x+s*13.6,y+3,22,24,2,3),ringed(x+s*13.6,y+3,17,19,8,3),q+1.6,q+6,turned_,shroud,q+3)
        disc(x+s*13.6,y+3,q+3,8.4,face,1)
        for a in range(-80,81,40):
            u, v = way(a)
            line(x+s*13.6+u*5.6,y+6+v*5.6,x+s*13.6+u*8,y+6+v*8,q+2.8,glow_green if a < 20 else guard,2)
        line(x+s*13.6,y+7,x+s*13.6-3,y-2,q+2.4,pale,1.2)
        label(x+s*13.6,y+19,q+4,word,3.4,white)
    # Louvres and the hoses that come down behind the stick.
    for i in range(6):
        box(0,846+i*13,q+30,126,4,14,navy,1)
    for k,(a,color) in enumerate([(-34,seal),(30,piping),(46,seal)]):
        pts = [(a,846,q+26),(a+4,900,q+14),(a*.8,980,q+4),(a*.7,1090,q+10)]
        for p,r in zip(pts,pts[1:]):
            rod(p,r,5,color,12)
        for p in pts[1:-1]:
            lathe_ball(p,5,color)


def lathe_ball(p, r, color):
    x, y, z = p
    lathe(x,y,[(.05,z-r)]+[(r*sin(a),z-r*cos(a)) for a in [radians(q) for q in (30,60,90,120,150)]]+[(.05,z+r)],color,12)


glow_green = paint('Arc green', '1f7a3c', .3, .0)
with leaned(440,760,radians(10)):
    sheet_()
    flight()
    bearings()
    engine_group()
    quantities()
    vertical()
    horizontal()
    combat()
    hooded()
beneath()

build('Tomcat instruments','models/interior/tomcat_front.glb','Tomcat',(-.512,-.96),lit=True)

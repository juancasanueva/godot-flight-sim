"""F-4E front: radar scope under its hood, flight instruments, weapon controls, engine gauges,
warning receiver, clock and the pedestal between the legs.

Run from repo root in Blender. The panel is drawn flat, 711 mm ahead of the eye, and then leans
back about its middle; round and live faces keep their own frames. The printed scales are the
ones of kurnass.gd.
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

for coat,rgb in [(frame,'7c848d'),(rim,'5c5f63'),(screw,'55534e'),(panel,'3d3f43'),(hood,'2d2e31'),(boot,'2a2b2d'),(black,'232427'),(face,'131416'),
        (key,'b9bab4'),(alloy,'a9a8a2'),(red,'7c291f'),(yellow,'94792c'),(white,'bebfb8'),(ivory,'bfc0b6')]:
    recolor(coat,rgb)
enamel = paint('Cockpit enamel', '8d959e', .11, .05, .5)
case_ = paint('Unit frame', '3c3e41', .11, .1, .52)
turned_ = paint('Turned bezel', '26272a', .1, .15, .42)
pale = paint('Knobs', '9aa0a8', .14, .05, .5)
chalk = paint('Ivory grips', 'bdbdb4', .16, .0, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
pad = paint('Padding', '2f3033', .05, .0, .66)
worn = paint('Machined edges', '8e8c86', .10, .5, .4)
brass = paint('Brass', '8d7452', .1, .6, .4)
nickel = paint('Nickel', '8c8a82', .1, .5, .38)
guard = paint('Guards', '84291f', .16, .05, .42)
seal = paint('Rubber', '1f2021', .05, .0, .75)
wrap = paint('Orange band', '744430', .06, .0, .85)
blue = paint('Yellow tags', '2a3f66', .06, .0, .8)
tape = paint('Trim', '77735f', .06, .0, .9)
milky = paint('White keys', 'b4b6ac', .12, .0, .45)
dark = paint('Print on lights', '2c2e30', .05, .0, .6)
azure = paint('Scale blue', '3f86b8', .2, .0, .6)
crimson = paint('Scale red', 'b3271e', .2, .0, .6)
sand = paint('Scale yellow', 'cdbf8c', .2, .0, .6)
floor_ = paint('Phosphate', '53585e', .1, .2, .55)
GREEN, AMBER, RED, CYAN = '58e08a', 'e0a030', 'e8402c', '58d0ea'
PANEL = 711
Z = PANEL-7
dice = Random(4)


# --- Small parts ------------------------------------------------------------------------------------
def domed(x, y, z, r=3.4, color=None):
    """Painted cross-head screw of the panel, on its washer."""
    color = alloy if color is None else color
    disc(x,y,z-.3,r*1.22,shroud,1)
    lathe(x,y,[(.05,z-2),(r*.55,z-1.8),(r*.9,z-1.1),(r*1.04,z+.2)],color,16)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-2.15,r*1.1,r*.26,.3,shroud,angle=b)


def boss(x, y, z, r=6.4):
    """Black lamp cap that lights the lettering of a panel, a cross cut in its head."""
    lathe(x,y,[(.05,z-4.4),(r*.62,z-4.2),(r*.82,z-3.2),(r*.86,z-1.6),(r,z-1.2),(r*1.06,z+.3)],turned_,24)
    for a in (.4,.4+tau/4):
        box(x,y,z-4.5,r*1.1,r*.22,.3,shroud,angle=a)


def four(x, y, z, a, b, r=2.6, color=None):
    for i in (-a,a):
        for j in (-b,b):
            phillips(x+i,y+j,z,r) if color is None else phillips(x+i,y+j,z,r,color)


def dial(x, y, w, r, z, h=None, corner=6, screws=2.9, deep=22, lip=1.0, coat=None):
    """Round instrument: cast case, turned bezel, sunk face and its glass. Gives the depth where
    its print lies."""
    if w:
        casting(ringed(x,y,w,h or w,corner,3),z,deep,case_,1.4)
        if screws:
            four(x,y,z,w/2-6,(h or w)/2-6,screws)
    lathe(x,y,[(r+.7,z-1),(r+.8,z-4.6*lip),(r+1.4,z-5.8*lip),(r+2.4,z-6.1*lip),(r+3.4,z-5.2*lip),(r+3.9,z-2.4),(r+4.2,z+1)],turned_ if coat is None else coat)
    disc(x,y,z-1.2,r+.9,face,1)
    disc(x,y,z-5.3*lip,r+1,clear,.2)
    return z-1.6


def opening(outer, x, y, r, near, far, floor, n):
    """Case with a round well in its front."""
    collar(outer,ringed(x,y,2*r,2*r,r,n),near,far,case_,shroud,floor)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z+.2,word,size,color)


def pointer_(name, x, y, z, r, w=4.4, tail=.22, color=None, hub=.12):
    """Broad pointer with a sharp end and a black boss."""
    first = len(faces)
    plate([(x-w*.28,y+r*tail),(x+w*.28,y+r*tail),(x+w*.5,y-r*.52),(x+w*.42,y-r*.72),(x,y-r*.97),(x-w*.42,y-r*.72),(x-w*.5,y-r*.52)],z,.8,chalk if color is None else color)
    if hub:
        lathe(x,y,[(.05,z-1.8),(r*hub*.7,z-1.6),(r*hub,z-.8),(r*hub,z+.6)],boot,20)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def sweep_(x, y, z, r, w, a, b, color):
    """Painted range of a scale."""
    arc(x,y,z-.15,r,w,a,b,color)


def window(name, x, y, z, w, h, lip=2.0):
    """Live face at the bottom of a small frame."""
    collar(ringed(x,y,w+2*lip+1,h+2*lip+1,1.6,3),ringed(x,y,w,h,.7,3),z-1.6,z+1,turned_,shroud,z)
    screen(name,x,y,z-.35,w+.4,h+.4,shroud)


def bezel_knob(x, y, z, r=6.6, long=15, color=None, angle=20, n=20):
    """Fluted knob at the corner of an instrument."""
    disc(x,y,z-1.4,r*1.12,shroud,2)
    milled(x,y,z-1,r,r*.93,long,n,pale if color is None else color,angle,mark=False)
    lathe(x,y,[(.05,z-long-1.7),(r*.6,z-long-1.6),(r*.8,z-long-1)],pale if color is None else color,24)


def hexagon(x, y, z, r, long, color=None, turn=0):
    points = [(x+r*cos(turn+i*tau/6),y+r*sin(turn+i*tau/6)) for i in range(6)]
    casting(points,z-long,long,pale if color is None else color,1.0)


def bat_(x, y, z, way_=1, live=None, long=17, side=0, throat=None):
    """Steel toggle in its nut, a dark red boot around its foot."""
    lathe(x,y,[(3.0,z-1.8),(3.4,z-3),(5.0,z-3),(5.6,z-2),(5.6,z+.4)],nickel,24)
    disc(x,y,z-2,3.4,guard if throat is None else throat,1.4)
    first = len(faces)
    d, e = (0,0) if live else (-5.4*way_,5*side)
    rod((x+e*.7,y+d*.7,z-long*.7),(x,y,z-1.6),1.5,worn,14,1.7)
    rod((x+e,y+d,z-long),(x+e*.7,y+d*.7,z-long*.7),2.9,worn,16,1.9)
    lathe_ball((x+e,y+d,z-long),2.9,worn)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-2),first,len(faces)))


def lathe_ball(p, r, color):
    x, y, z = p
    lathe(x,y,[(.05,z-r)]+[(r*sin(a),z-r*cos(a)) for a in [radians(q) for q in (30,60,90,120,150)]]+[(.05,z+r)],color,16)


def tile_lamp(x, y, z, w, h, word, name, rgb, size=4.6, dim=.12, bright=.8):
    """Dark window whose word lights up."""
    casting(ringed(x,y,w,h,1,2),z-2.2,3,case_,.7)
    label(x,y,z-2.2,word,size,bulb(name,rgb,dim,bright))


def lens(name, rgb, base='c9cbc0'):
    """White glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.10,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


def wires(points, r, color, bands_=(), n=10):
    """Hose or bundle along a smooth path, tied here and there."""
    fine = []
    m = len(points)
    for i in range(m-1):
        p0,p1,p2,p3 = (Vector(points[max(0,min(m-1,i+d))]) for d in (-1,0,1,2))
        for j in range(6):
            t = j/6
            fine.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    fine.append(Vector(points[-1]))
    pipe([tuple(p) for p in fine],r,color,n)
    for k,c in bands_:
        i = min(len(fine)-2,int(k*(len(fine)-1)))
        way_ = (fine[i+1]-fine[i]).normalized()
        rod(tuple(fine[i]-way_*r*.9),tuple(fine[i]+way_*r*.9),r*1.16,c,12)
    return fine


# --- The sheet ------------------------------------------------------------------------------------------
def sheet_():
    """Grey plate that carries everything, worn at its screws."""
    out = rounded([(-292,300),(292,300),(292,586),(284,592),(-284,592),(-292,586)],5,3)
    casting(out,PANEL,4,enamel,1)
    plate([(x*.995,y) for x,y in out],PANEL+44,4,shroud)
    for s in (-1,1):
        box(s*291,446,PANEL+3,3,290,46,floor_)
    box(0,591,PANEL+3,570,3,46,floor_)
    box(316,344,PANEL+30,56,118,3,shroud) # The dark between the sheet and the canopy frame.
    # Right: engine gauges on the bare sheet, its corners screwed down.
    casting(ringed(211,449,132,284,7,4),PANEL-3,5,enamel,1.2)
    for x,y in [(152,366),(208,360),(209,412),(152,412),(267,414),(209,466),(151,470),(268,470),(209,526),(150,526),(268,527),(209,580),(152,583),(270,583),(271,362)]:
        domed(x,y,PANEL-3,3.1,alloy if (x+y)%3 else brass)
    # Raised frame of the three small instruments, with a row of rivets on each side.
    ring_ = ringed(106,496,86,196,8,4)
    casting(ring_,PANEL-7,9,enamel,2)
    for y in range(412,590,15):
        for x in (68,144):
            rivet(x,y,PANEL-7,2.1,enamel)
    for x,y in [(-289,470),(-289,560),(-152,378),(-152,303),(60,318),(144,306),(146,398)]:
        domed(x,y,PANEL,3.2)


# --- Flight instruments ------------------------------------------------------------------------------------
climb = table([(-6,90),(-4,125),(-2,165),(-1,202),(-.5,240),(0,270),(.5,300),(1,338),(2,375),(4,415),(6,450)])
knots = table([(0,0),(80,14),(100,34),(120,54),(150,80),(200,128),(250,160),(300,186),(400,226),(500,258),(600,284),(700,306),(800,325),(850,334),(1000,357),(1200,383),(1600,425)])
radio = table([(0,0),(50,47),(100,75),(150,100),(200,122),(300,155),(500,195),(1000,235),(1500,255),(2000,270),(3000,300),(5000,330)])
flow = table([(0,0),(1,68),(2,135),(3,222),(4,248),(6,275),(8,297),(10,317),(12,337)])


def flight():
    # Radar altimeter.
    x, y, r = -194, 353, 31
    d = dial(x,y,70,r,Z,78,4)
    scale_marks(x,y,d,r,radio,[0,50,100,150,200,300,500,1000,1500,2000,3000,5000],list(range(10,200,10))+[250,400,600,700,800,900,2500,4000],1.0,white,.14)
    words(x,y,d,r*.70,radio,[(v,str(v)) for v in (50,100,150,200,300,500,1000,1500,2000,3000,5000)],4)
    label(x,y-r*.72,d+.2,'0',4.4,white)
    label(x,y+9.6,d+.2,'RADAR ALTITUDE',3,white)
    label(x,y+14,d+.2,'FEET',2.8,white)
    pointer_('RADALT',x,y,d-2.6,r*.97,3.2,.2)
    bezel_knob(x-35,y+33,Z,6.8,17)
    disc(x+30,y+32,Z-1,6,turned_,2)
    ring(x+30,y+32,Z-2.4,5.4,1.4,boot,2,24)
    disc(x+30,y+32,Z-2,3.9,bulb('LOW ALT',RED,.25,1),1)

    # Airspeed over its Mach card.
    x, y, r = -112, 350, 33
    d = dial(x,y,73,r,Z,80,4)
    scale_marks(x,y,d,r,knots,[80,100,120,150,200,250,300,400,500,600,700,800],[90,110,130,140]+list(range(160,300,10))+list(range(320,860,20)),1.1,white,.14)
    words(x,y,d,r*.755,knots,[(80,'8'),(100,'10'),(120,'12'),(150,'15'),(200,'20'),(300,'30'),(400,'40'),(500,'50'),(600,'60'),(800,'80')],5.2)
    first = len(faces)
    disc(x,y,d-.5,r*.60,face,.4)
    ring(x,y,d-.7,r*.605,.6,ivory,.4)
    at_mach = lambda m: knots(m*661)
    scale_marks(x,y,d-.7,r*.58,at_mach,[.4,.6,.8,1,1.2,1.4,1.6,1.8,2,2.2,2.4],[.5,.7,.9,1.1,1.3,1.5,1.7,1.9,2.1,2.3],.8,white,.16)
    words(x,y,d-.7,r*.40,at_mach,[(.4,'.4'),(.6,'.6'),(.8,'.8'),(1,'1.0'),(1.4,'1.4'),(1.8,'1.8'),(2.2,'2.2')],3.6)
    moving.append(('Needle MACH',dial_frame(x,y,d-.5),first,len(faces)))
    label(x-4.4,y-r*.75,d+.2,'KTS\nX 10',2.3,white)
    label(x+9.6,y+4.4,d-.9,'MACH',2.6,white)
    pointer_('SPEED',x,y,d-2.8,r*.97,3.6,.2)
    bezel_knob(x-28,y+31,Z,5,11,boot)

    # Reference system.
    x, y = -63, 363
    casting(ringed(x,y,25,56,3,3),PANEL-4,6,case_,1)
    label(x,y-21,PANEL-4,'STBY',4,white)
    label(x,y+15,PANEL-4,'PRIM',4,white)
    bat_(x,y-4,PANEL-4,1,None,20)
    phillips(x+6,y+23,PANEL-4,2.4)
    wires([(-46,300,PANEL-3),(-48,312,PANEL-7),(-45,326,PANEL-6),(-47,340,PANEL-3)],3.2,wrap)

    # Attitude director: a deep case with cut corners around the ball.
    x, y = -4, 376
    r = 41
    opening(ringed(x,y,118,126,12,9,False),-5,372,r,Z-6,Z+28,Z+2,9)
    x, y = -5, 372
    lathe(x,y,[(r-.4,Z+2),(r,Z-7),(r+2,Z-10.6),(r+5,Z-11.6),(r+8,Z-10.4),(r+9.4,Z-5.6)],turned_,72)
    screen('ATTITUDE',x,y,Z-1,2*r,2*r,shroud)
    for a in (-60,-45,-30,-20,-10,0,10,20,30,45,60):
        u, v = way(180+a)
        long = 4.6 if a%30 == 0 else 3
        line(x+u*(r-.8),y+v*(r-.8),x+u*(r-.8-long),y+v*(r-.8-long),Z-8,white,1 if long > 4 else .7)
    for s in (-1,1):
        line(x+s*(r-1),y,x+s*(r-6),y,Z-8,white,1.2)
        line(x+s*4,y+1.2,x+s*17,y+1.2,Z-8.4,ivory,1.2)
        line(x+s*4,y+1.2,x,y+5.4,Z-8.4,ivory,1.2)
    disc(x,y,Z-9.6,r+1,clear,.2)
    window('TURN',x+1,y+54,Z-6,27,9.4,1.6)
    bezel_knob(x+49,y+57,Z-6,6.4,13,pale)
    for a,b in ((-55,-48),(55,-48),(-55,58)):
        phillips(x+a,y+b,Z-6,2.8)

    # Marker beacon.
    x, y = 58, 353
    casting(ringed(x,y,17,46,3,3),PANEL-4,6,case_,1)
    label(x,y-17,PANEL-4,'MKR BCN',3.1,white)
    lathe(x,y+2,[(4.6,PANEL-8),(5.6,PANEL-9),(6.8,PANEL-8),(7.2,PANEL-4)],brass,28)
    lathe(x,y+2,[(.05,PANEL-13),(2.4,PANEL-12.6),(4.2,PANEL-10.6),(4.8,PANEL-7)],guard,24)

    # Altimeter.
    x, y, r = 104, 353, 35
    d = dial(x,y,79,r,Z,80,4)
    scale_marks(x,y,d,r,lambda v:v*36,range(10),[i/5 for i in range(50)],1.4,white,.15)
    words(x,y,d,r*.70,lambda v:v*36,[(i,str(i)) for i in range(10)],8.8)
    label(x+10.5,y-13.6,d+.2,'ALT',5.6,white)
    box(x-12.4,y+1,d,21.6,11.4,.8,ivory,.4)
    screen('ALTITUDE',x-12.4,y+1,d-.3,20,10,shroud)
    label(x-13.4,y+9.4,d+.2,'1000 FT',2.3,white)
    label(x+14,y+5.6,d+.2,'IN HG',2.2,white)
    screen('BARO',x+14,y+10.4,d-.1,12,5,shroud)
    pointer_('ALTITUDE',x,y,d-2.6,r*.97,3,.22)
    bezel_knob(x-31,y+32,Z,6,13,boot)
    rod((x+32,y+34,Z-9),(x+32,y+34,Z),2.4,turned_,12)
    rod((x+33,y+24,Z-9),(x+32,y+34,Z-9),1.6,worn,8,2.2)
    label(x+22,y+36,Z,'RESET',2.4,white)

    # Angle of attack, in its yellow ring.
    x, y, r = -98.5, 423, 25.5
    d = dial(x,y,55,r,Z,58,4)
    lathe(x,y,[(r+.6,Z-5.2),(r+1.2,Z-6.8),(r+3,Z-7),(r+3.6,Z-5.4)],yellow,64)
    f = lambda v: 270-8.9*v
    scale_marks(x,y,d,r-.6,f,range(0,31,10),range(31),1,white,.16)
    words(x,y,d,r*.66,f,[(0,'0'),(10,'10'),(20,'20'),(30,'30')],5)
    for i,c in enumerate('ANGLE OF ATTACK'):
        a = 292+i*4.6
        u, v = way(a)
        label(x+u*r*.86,y+v*r*.86,d+.2,c,2.3,white,radians(a)) if c != ' ' else None
    box(x+9,y-3,d-.2,3.6,9,.5,shroud,.4)
    for s,color in ((f(19.2),yellow),(f(7.9),ivory)):
        u, v = way(s)
        plate([(x+u*(r-1)-v*2,y+v*(r-1)+u*2),(x+u*(r-1)+v*2,y+v*(r-1)-u*2),(x+u*(r-5),y+v*(r-5))],d-.3,.4,color)
    pointer_('ALPHA',x,y,d-2.4,r*.95,3,.24,None,0)

    situation()

    # Vertical speed and standby horizon.
    x, y, r = 109, 436.5, 25.6
    d = dial(x,y,60,r,PANEL-9,62,5)
    scale_marks(x,y,d,r,climb,[-6,-4,-2,-1,-.5,0,.5,1,2,4],[-5,-3,-1.5,-.8,-.6,-.4,-.2,.2,.4,.6,.8,1.5,3,5],1,white,.16)
    words(x,y,d,r*.68,climb,[(-4,'4'),(-2,'2'),(-1,'1'),(-.5,'.5'),(.5,'.5'),(1,'1'),(2,'2'),(4,'4'),(6,'6')],5.4)
    label(x-11,y-4,d+.2,'UP',3,white)
    label(x-9,y+5,d+.2,'DOWN',3,white)
    label(x+4,y-5,d+.2,'1000 FT PER MIN',1.9,white)
    pointer_('CLIMB',x,y,d-2.4,r*.95,3,.2)

    x, y, r = 109, 501, 21
    q = PANEL-9
    opening(ringed(x,y,62,58,5,6),x,y,r+1,q-1.6,q+24,q,6)
    four(x,y,q-1.6,26,24,2.6)
    lathe(x,y,[(r+.4,q+1),(r+.6,q-5),(r+1.8,q-7),(r+4,q-7),(r+5.6,q-5.4),(r+6,q+1)],turned_,56)
    screen('STANDBY',x,y,q-.8,2*r+.6,2*r+.6,shroud)
    for a in range(-60,61,10):
        u, v = way(180+a)
        long = 3.4 if a%30 == 0 else 2.2
        line(x+u*(r-.4),y+v*(r-.4),x+u*(r-.4-long),y+v*(r-.4-long),q-4,white,.7)
    for s in (-1,1):
        line(x+s*(r-.6),y,x+s*(r-5),y,q-4,white,1.1)
    disc(x,y,q-5.8,r+1,clear,.2)
    disc(x+26,y+23,q-1,7.4,face,2)
    for i in range(10):
        u, v = way(200+i*22)
        line(x+26+u*5.4,y+23+v*5.4,x+26+u*7,y+23+v*7,q-1.2,white,.5)
    rod((x+26,y+23,q-14),(x+26,y+23,q),3,turned_,16)
    lathe(x+26,y+23,[(.05,q-23),(3.4,q-23),(6,q-21.6),(6.6,q-18),(6,q-14),(3,q-13)],boot,28)

    # Navigation function selector.
    x, y = 106, 560
    q = PANEL-10
    out = cut(x,y,82,54,7,7,7,7)
    casting(out,q,14,case_,1)
    for a,b in ((-37,0),(37,0),(0,23)):
        phillips(x+a,y+b,q,2.4)
    for u,word in ((-32,'VOR/\nTAC'),(-22,'TAC'),(-9,'ADF/\nTAC'),(3,'NAV\nCOMP'),(14,'NAV\nCOMP'),(27,'HDG')):
        label(x+u,y-20+(4 if abs(u) > 24 else 0),q,word,2.8,white)
    label(x-19,y+23.6,q,'BRG/DIST',3.2,white)
    label(x+21,y+23.6,q,'MODE',3.2,white)
    for u,a in ((-17,-140),(20,-12)):
        lathe(x+u,y+1,[(10.4,q-9),(11.4,q-7.4),(11.6,q-2),(12.4,q+.4)],boot,32)
        disc(x+u,y+1,q-8.6,10.8,boot,2)
        box(x+u,y+1,q-15,7.4,19,8,boot,2,radians(a),1.2)
        v, w = way(a)
        line(x+u+v*2,y+1+w*2,x+u+v*9,y+1+w*9,q-15.2,white,1.1)


def situation():
    """Horizontal situation: a card that turns under its pointers."""
    x, y = -2.4, 518
    out = [(x+a,y+b) for a,b in [(-60,-64),(-54,-71),(54,-71),(60,-64),(60,64),(54,72),(-54,72),(-60,64)]]
    casting(rounded(out,3,3),Z-3,30,case_,1.6)
    for a,b in ((-54,-64),(54,-64),(-54,34),(54,34)):
        phillips(x+a,y+b,Z-3,2.6)
    x, y, r = -2.6, 506, 50
    q = Z-3
    n = 6
    inner = ringed(x,y,102,112,(20,20,8,8),n)
    outer = ringed(x,y,110,120,(23,23,11,11),n)
    lay = lambda pts, d: [(*p,d) for p in pts]
    mid = lambda t: [(p[0]+(o[0]-p[0])*t,p[1]+(o[1]-p[1])*t) for p,o in zip(inner,outer)]
    loft([lay(inner,q+.6),lay(inner,q-3.4),lay(mid(.4),q-4.4),lay(mid(.8),q-3.8),lay(mid(1),q+.6)],turned_,True,False)
    casting(inner,q-.4,2,face,.1)
    plate(inner,q-3.8,.2,clear)
    d = q-.6
    r = 37
    first = len(faces)
    disc(x,y,d,r,face,.4)
    for a in range(0,360,5):
        u,v = way(a)
        long = 5 if a%10 == 0 else 3
        line(x+u*r,y+v*r,x+u*(r-long),y+v*(r-long),d-.2,white,1 if long > 4 else .65)
        if a%30 == 0:
            word = {0:'N',90:'E',180:'S',270:'W'}.get(a,str(a//10))
            label(x+u*(r-9.6),y+v*(r-9.6),d-.1,word,6.8 if word in 'NESW' else 5.2,white,radians(a))
    moving.append(('Needle CARD',dial_frame(x,y,d),first,len(faces)))
    for a in range(0,360,45):
        u, v = way(a)
        line(x+u*(r+1.4),y+v*(r+1.4),x+u*(r+5),y+v*(r+5),d-.2,white,1.2 if a%90 == 0 else .8)
    # Bearing pointer around the card, the heading marker, and the course arrow with its bar.
    first = len(faces)
    plate([(x-3.4,y-r-1),(x+3.4,y-r-1),(x,y-r-7)],d-1.2,.5,chalk)
    line(x,y+r+1,x,y+r+6,d-1.2,chalk,2.4)
    moving.append(('Needle TACAN',dial_frame(x,y,d-1.2),first,len(faces)))
    first = len(faces)
    for s in (-1,1):
        plate([(x+s*.8,y-r-3.6),(x+s*4.6,y-r-3.6),(x+s*4.6,y-r+.6),(x+s*2.6,y-r+.6)],d-1.6,.5,chalk)
    line(x,y-r+7,x,y-16,d-1.4,chalk,1.4)
    plate([(x-3,y-r+9),(x+3,y-r+9),(x,y-r+3)],d-1.6,.5,chalk)
    line(x,y+15,x,y+r-3,d-1.4,chalk,1.4)
    moving.append(('Needle TARGET',dial_frame(x,y,d-1.4),first,len(faces)))
    first = len(faces)
    line(x,y-14,x,y+14,d-2,chalk,1.1)
    moving.append(('Needle DEVIATION',dial_frame(x,y,d-2),first,len(faces)))
    line(x-8,y+2,x+8,y+2,d-2.2,white,1)
    line(x,y-5,x,y+9,d-2.2,white,1)
    line(x-3.6,y+7,x+3.6,y+7,d-2.2,white,1)
    label(x-40,y-47,d,'NAV',4.2,bulb('NAV',RED,.25,.9))
    for u,v,word,name in [(-41,-37,'DL','DL'),(41,-47,'TAC','TAC'),(-41,34,'ILS','ILS'),(41,-37,'TGT','TGT'),(-41,42,'MAN','MAN'),(41,34,'UHF','UHF'),(41,42,'VOR','VOR')]:
        label(x+u,y+v,d,word,3.4,bulb(name,AMBER,.18,.8))
    window('MILES',x-23,y+45,d+.2,17,6.4,1)
    window('COURSE',x+25,y+45,d+.2,13,6.4,1)
    label(x-23,y+52,d,'MILES',2.6,white)
    label(x+25,y+52,d,'COURSE',2.6,white)
    for u,word in ((-48,'HEADING\nSET'),(48,'COURSE\nSET')):
        a, b = x+u, 572
        lathe(a,b,[(8.4,q-20),(8.8,q-18),(8.8,q-6),(9.8,q-3),(10,q+.6)],nickel,32)
        for i in range(24):
            k = i*tau/24
            box(a+8.7*cos(k),b+8.7*sin(k),q-19,1.3,1.3,14,nickel,angle=k)
        disc(a,b,q-20.2,7.6,boot,1)
        label(a,b,q-20.4,word,2.6,white)


# --- Weapon controls, left --------------------------------------------------------------------------------------
def weapons():
    # Instrument lights and the arming switch, on the way to the clock.
    q = PANEL-3
    casting(plain(-292,322,-231,462),q,5,case_,1)
    label(-257,335,q,'BRT',3.8,white)
    bezel_knob(-256,350,q,6.4,13)
    label(-256,365,q,'FLT INST',4,white)
    label(-257,378,q,'ARM',3.8,white)
    label(-271,385,q,'NOSE',3.4,white)
    label(-241,393,q,'NOSE\n&TAIL',3,white)
    label(-271,408,q,'TAIL',3.4,white)
    bat_(-256,396,q,-1,None,17,-1)
    # Stations.
    casting(plain(-292,398,-131,524),q,5,case_,1)
    casting(ringed(-206,412,26,22,2,3),q-1,3,enamel,.8)
    bezel_knob(-206,411,q-1,5,11,pale)
    label(-207,398.6,q,'DIM',2.6,white)
    lathe(-184,406,[(2.4,q-3),(3.4,q-3.4),(4.4,q-2),(4.6,q)],nickel,20)
    disc(-184,406,q-1.6,2.6,shroud,1)
    for x,y,word in [(-228,411,'GUN'),(-270,433,'LO'),(-249.6,433,'LI'),(-229.2,433,'CTR'),(-208.4,433,'RI'),(-187.6,433,'RO')]:
        casting(ringed(x,y,19.4,21,1.4,3),q-4,6,shroud,.7)
        casting(ringed(x,y-4.8,17,8.6,.8,2),q-6,4,lens(word,'d8f0c8'),.7)
        label(x,y-4.8,q-6,word,5,dark)
        casting(ringed(x,y+4.9,17,8.6,.8,2),q-5.6,4,turned_,.7)
        label(x,y+4.9,q-5.6,'ARM',4.2,bulb(word+' ARM',AMBER,.12,.8))
        if word != 'GUN':
            label(x,447,q,word,3,white)
    # Master arm on its stripes.
    x, y = -149.5, 418
    casting(ringed(x,y,42,45,1.6,3),q-2,4,shroud,.6)
    slanted(x-20,y-21.4,x+20,y+21.4,q-2.1,(chalk,shroud),4.2,.8)
    for v,word in ((-17.6,'MASTER'),(-10.6,'ARM'),(16.4,'SAFE')):
        box(x,y+v,q-2.7,len(word)*3.6+3,5.8,.5,shroud)
        label(x,y+v,q-2.7,word,4.4,white)
    lathe(x,y+2,[(5.4,q-3),(6,q-5.6),(8,q-5.8),(9,q-4),(9.2,q-2)],nickel,6)
    disc(x,y+2,q-4,5.6,shroud,1)
    first = len(faces)
    rod((x,y+2,q-21),(x,y+2,q-3),2.7,worn,16,3.1)
    rod((x,y+2,q-31),(x,y+2,q-21),4.7,worn,20,2.9)
    lathe_ball((x,y+2,q-31),4.7,worn)
    moving.append(('Switch ARM',dial_frame(x,y+2,q-4),first,len(faces)))

    # Delivery mode and weapon selectors.
    x, y = -243, 482
    for a,word in [(-90,'O/S'),(-66,'LAD'),(-44,'TL'),(-22,'OFF'),(0,'DIRECT'),(24,'TGT FIND'),(48,'DT'),(70,'DL'),(90,'L'),(112,'OFFSET'),(134,'AGM-45'),(-112,'LOFT'),(-134,'TOSS')]:
        u, v = way(a)
        line(x+u*23.4,y+v*23.4,x+u*25.4,y+v*25.4,q-.1,white,.7)
        label(x+u*(27.6+len(word)*.95*abs(u)),y+v*28.4,q,word,2.7,white)
    lathe(x,y,[(19,q-12),(20.6,q-10),(21,q-3),(22,q-1.6),(22,q)],boot,48)
    disc(x,y,q-11.6,19.6,boot,3)
    first = len(faces)
    for a in range(0,360,20):
        u, v = way(a+10)
        box(x+u*20.6,y+v*20.6,q-10.6,2.4,1.8,7,boot,angle=radians(a+100))
    lathe(x,y,[(15.2,q-19),(16,q-18),(16.4,q-11)],turned_,40)
    lathe(x,y,[(12.4,q-20.2),(13,q-20.8),(14.2,q-20.8),(14.8,q-20)],yellow,48)
    disc(x,y,q-19.4,15.2,turned_,2)
    label(x,y,q-19.8,'PUSH\nTO\nJETT',4,white)
    label(x+2,517,q,'LABS/WPN REL',3.6,white)
    x, y = -177, 490
    arc(x,y,q-.3,25,.8,-165,165,white)
    label(x,y-30,q,'RKTS &\nDISP',3.4,white)
    border([(x-12,y-36),(x+12,y-36),(x+10,y-24),(x-10,y-24)],q-.2,white,.6)
    for a,word in [(-50,'BOMBS'),(48,'ARM'),(82,'TV'),(-100,'AGM-12'),(128,'C'),(-140,'A'),(180,'B')]:
        u, v = way(a)
        label(x+u*21,y+v*21,q,word,3.1,white,radians(a) if abs(a) < 91 else radians(a+180) if len(word) < 2 else radians(a))
    lathe(x,y,[(14.4,q-9),(15.6,q-7),(16,q-2),(17,q)],boot,40)
    disc(x,y,q-8.6,15,boot,2)
    first = len(faces)
    box(x,y,q-25,10,27,17,boot,3,0,1.6)
    line(x,y-12,x,y-4,q-25.2,chalk,1.4)
    label(x,y+4,q-25,'WPN\nSEL',3.6,white)
    moving.append(('Switch WEAPON',dial_frame(x,y,q-12),first,len(faces)))
    for a,b in ((-286,404),(-137,519),(-286,518),(-137,448)):
        phillips(a,b,q,2.4)

    # Interval and quantity of the release.
    x, y = -212.5, 554
    q = PANEL-9
    casting(ringed(x,y,140,59,3,3),q,14,case_,1.4)
    four(x,y,q,64.5,24.5,2.7)
    label(x-55,y-14,q,'A\nW\nR\nU',3.6,white)
    label(x+7,y-23,q,'INTRVL',4,white)
    label(x+7,y-17,q,'X10',3.4,white)
    label(x+36,y-24,q,'QTY',4,white)
    bat_(x+7,y+2,q,-1,None,20)
    label(x+7,y+24,q,'NORM',3.2,white)
    for a,b,r,marks in ((x-37,y+4,14,[(i*25,w) for i,w in enumerate(['05','06','08','10','12','14','16','20','25','30','35','40','50'])]),(x+36,y+4,12,[(i*30,w) for i,w in enumerate(['P','S','C','2','3','4','5','6','8','10','12','18'])])):
        for k,(angle_,word) in enumerate(marks):
            u, v = way(angle_+90 if r > 13 else angle_)
            line(a+u*(r+2),b+v*(r+2),a+u*(r+4),b+v*(r+4),q-.1,white,.5)
            label(a+u*(r+7.4),b+v*(r+7.4),q,word,2.8,white)
        lathe(a,b,[(r-1.4,q-13),(r-.4,q-11.6),(r,q-3),(r+1,q)],boot,36)
        disc(a,b,q-12.8,r-1,boot,2)
        box(a,b,q-19,7,r*1.7,8,boot,2,1.0 if r > 13 else 0,1)
        c, s_ = (sin(1.0),-cos(1.0)) if r > 13 else (0,-1)
        line(a+c*2,b+s_*2,a+c*r*.76,b+s_*r*.76,q-19.2,white,1)

    # Missiles.
    q = PANEL-4
    casting(ringed(-110,472,87,21,2,3),q-3,8,shroud,1)
    for x,word,name in [(-141,'H\nE\nA\nT','HEAT L'),(-79,'H\nE\nA\nT','HEAT R')]:
        casting(ringed(x,472,20,17,1.2,2),q-5,4,turned_,.7)
        label(x-5,472,q-5,word,3.1,bulb(name,CYAN,.14,.9))
    for i,x in enumerate((-120.4,-99.8)):
        for j,v in enumerate((-4.3,4.3)):
            casting(ringed(x,472+v,19,8,.8,2),q-5,4,turned_,.6)
            label(x,472+v,q-5,'RDR',4,bulb(f'RDR {2*i+j+1}',CYAN,.14,.9))
    casting(plain(-152,484,-64,590),q,6,case_,1)
    tall(-147,512,q,'RDR MSL',3.2,4.4)
    tall(-142,512,q,'STBY',3.2,4.4)
    label(-128,494,q,'CW ON',3.4,white)
    label(-128,525,q,'OFF',3.4,white)
    bat_(-128,509,q,1,None,17)
    casting(ringed(-108,509,11,19,1,2),q-3,5,turned_,.8)
    label(-108,505,q-3,'CL',4.2,bulb('CL TK',CYAN,.14,.9))
    label(-108,513,q-3,'TK',4.2,named('Lamp CL TK'))
    label(-86,491,q,'INTLK',3.8,white)
    label(-86,497,q,'IN',3.2,white)
    label(-86,527,q,'OUT',3.2,white)
    bat_(-86,509,q,-1,None,17)
    boss(-70,492,q,4.4)
    # Selective jettison: a red button in its big knob.
    x, y = -105, 562
    label(x,y-32,q,'OFF',3.6,white)
    for s,side in ((-1,'L'),(1,'R')):
        label(x+s*30,y-24,q,side+'\nFWD',3.2,white)
        label(x+s*33,y-6,q,side+'\nWING',3.2,white)
        label(x+s*31,y+15,q,side+'\nAFT',3.2,white)
    lathe(x,y,[(17,q-15),(19.4,q-13),(20.6,q-4),(22,q-1),(22,q)],boot,48)
    disc(x,y,q-14.8,17.4,boot,3)
    plate([(x-4,y-14),(x+4,y-14),(x,y-20)],q-15.2,.5,chalk)
    lathe(x,y+3,[(.05,q-29),(9,q-28.6),(11.8,q-27),(12.6,q-24),(12.6,q-14)],guard,40)
    label(x,y+3,q-29,'PUSH TO\nJETT',3.4,chalk)
    lathe(-146,535,[(2,q-3),(3.4,q-3.2),(4.6,q-1.6),(4.8,q)],nickel,16)


# --- Engines, right --------------------------------------------------------------------------------------------------
def engines_():
    q = PANEL-3
    for side,x in (('L',179),('R',239)):
        # Fuel flow.
        y, r = 387, 21
        d = dial(x,y,0,r,q)
        scale_marks(x,y,d,r-.4,flow,[0,1,2,3,4,6,8,10,12],[.2,.4,.6,.8,1.2,1.4,1.6,1.8,2.2,2.4,2.6,2.8,3.5,5,7,9,11],1,white,.17)
        words(x,y,d,r*.70,flow,[(v,str(v)) for v in (0,1,2,3,4,6,8,10,12)],4.8)
        label(x,y-6,d+.2,'FUEL\nFLOW',3.6,white)
        label(x,y+7,d+.2,'PPH X 1000',2.5,white)
        pointer_('FLOW '+side,x,y,d-2,r*.95,4,.0,None,.0)
        # Speed, with the small hand of its units.
        y = 439
        d = dial(x,y,0,r,q)
        f = lambda v: 17+v*2.5
        scale_marks(x,y,d,r-.4,f,range(0,111,10),range(0,111,2),.9,white,.16)
        words(x,y,d,r*.70,f,[(v,str(v)) for v in range(10,101,10)],3.9)
        label(x+5,y+5,d+.2,'PERCENT\nRPM',2.7,white)
        sweep_(x,y,d,r-.4,3,f(101),f(104),crimson)
        a, b = x-6.4, y-8.6
        for i in range(10):
            u, v = way(i*36)
            label(a+u*5.4,b+v*5.4,d+.2,str(i),2.4,white)
        first = len(faces)
        plate([(a-.7,b+1),(a+.7,b+1),(a,b-3.6)],d-1.2,.5,chalk)
        moving.append(('Needle UNITS '+side,dial_frame(a,b,d-1.2),first,len(faces)))
        pointer_('RPM '+side,x,y,d-2,r*.95,4,.0,None,.0)
        # Temperature of the exhaust.
        y = 498
        d = dial(x,y,0,r,q)
        g = lambda v: 110+22.9*v
        scale_marks(x,y,d,r-.4,g,range(0,13),[i/5 for i in range(0,61)],.9,white,.16)
        words(x,y,d,r*.70,g,[(v,str(v)) for v in range(1,13)],4.2)
        label(x-1,y-7,d+.2,'TEMP\nC X100',2.7,white)
        sweep_(x,y,d,r-.4,3.6,g(7.2),g(7.5),crimson)
        a, b = x+8, y-3
        for i in range(0,10,2):
            u, v = way(i*36)
            label(a+u*4.6,b+v*4.6,d+.2,str(i),2.2,white)
        first = len(faces)
        plate([(a-.6,b+1),(a+.6,b+1),(a,b-3)],d-1.2,.5,chalk)
        moving.append(('Needle TENS '+side,dial_frame(a,b,d-1.2),first,len(faces)))
        pointer_('EGT '+side,x,y,d-2,r*.95,4,.0,None,.0)
        # Nozzles.
        y = 553
        d = dial(x,y,0,r,q)
        h = lambda v: 75-150*v
        scale_marks(x,y,d,r-3,h,(0,.25,.5,.75,1),(),1.7,white,.2)
        words(x,y,d,r*.62,h,[(.25,'1/4'),(.5,'1/2'),(.75,'3/4')],3)
        label(x-14.4,y+2,d+.2,'OPEN',2.7,white)
        label(x+14.2,y+2,d+.2,'CLOSE',2.7,white)
        label(x,y+4,d+.2,'JET\nNOZZLE\nPOSITION',2.7,white)
        pointer_('NOZZLE '+side,x,y,d-2,r*.84,4,.0,None,.0)
        box(x,y+15,d-.1,7,3.4,.4,shroud)
        for v in (387,439,498,553):
            phillips(x+20.6,v+21.6,q,2.6)

    # Lights of the engine fires under the master caution.
    casting(ringed(184,320,36,17,2,3),q-4,8,shroud,1)
    casting(ringed(184,320,32,13,1.2,3),q-6,5,turned_,.7)
    caution_ = paint('MasterCaution','e0a030',.1)
    label(184,320,q-6,'MASTER\nCAUTION',4,caution_)
    lathe(210,315,[(4.6,q-7),(5.4,q-8.4),(7,q-8),(7.8,q-5),(8,q)],turned_,28)
    lathe(210,315,[(.05,q-9.6),(3,q-9.4),(4.4,q-8),(4.6,q-4)],boot,24)
    label(210,304.6,q,'FIRE',3,white)
    for x,s,name in ((167.5,-1,'L'),(203.5,1,'R')):
        casting(ringed(x,343.5,34,22,2,3),q-4,8,shroud,1)
        casting(ringed(x,338.6,30,8.6,1,3),q-6,5,lens(name+' FIRE',RED,'36201c'),.7)
        label(x+s*-2,338.6,q-6,'FIRE',4.6,dark)
        plate([(x+s*9,336),(x+s*9,341.2),(x+s*13,338.6)],q-6.3,.4,dark)
        casting(ringed(x,349,30,8.6,1,3),q-6,5,turned_,.7)
        border(ringed(x,349,26,6,.6,2),q-6.1,named('Lamp '+name+' FIRE'),.4)
        label(x,349,q-6,'OVERHT',3.8,bulb(name+' OVERHT',RED,.14,.9))
    # Fuel: a live sector and its counter.
    x, y, r = 244, 329, 21
    d = dial(x,y,0,r,q)
    collar(ringed(x,y,53,55,8,7),ringed(x,y,2*r+3,2*r+3,r+1.5,7),q-2.8,q,case_)
    screen('FUEL',x,y,d-.4,2*r,2*r,shroud)


# --- Radar scope -----------------------------------------------------------------------------------------------------
A = 655


def scope():
    x, y = 0, 210
    r = 57
    collar(ringed(x,y,318,136,4,12),ringed(0,200,2*r,2*r,r,12),A,A+70,panel,shroud,A+9)
    lathe(x,200,[(r-1,A+9),(r,A+2),(r+.6,A-7),(r+2,A-9),(r+5.6,A-9.4),(r+7.4,A-7.6),(r+8,A+1)],turned_,96)
    # The tube bulges out at the bottom of its well.
    screen('SCOPE',x,200,A+3.4,2*r+1,2*r+1,crt)
    for a in range(0,360,30):
        u, v = way(a+15)
        rivet(u*(r+4),200+v*(r+4),A-9,1.1,worn) if a%90 else None
    for a,word in ((232,'INT'),(57,'RED')): # Tabs of its two filters.
        u, v = way(a)
        k = radians(a)
        box(u*(r+5),200+v*(r+5),A-16,6,17,8,boot,1,k,.8)
        label(u*(r+5),200+v*(r+5),A-16,word,3,white,k+tau/4)

    # Lights along the top.
    tile_lamp(-140,152,A,34,11,'WHEELS','WHEELS',RED,6)
    casting(ringed(118,152,74,13,1.2,3),A-3,5,shroud,.8)
    screen('RANGE',118,152,A-3.4,70,9.6,shroud)
    for i in range(1,4):
        box(118-35+i*17.5,152,A-4,1,10,1.4,panel)
    # Shutter of the sight.
    label(-73,164,A,'SHTR',4,white)
    casting([(-88,138),(-76,138),(-75,156),(-79,170),(-85,170),(-89,156)],A-13,12,pale,2)
    # Knobs of the picture: hexagons under their pointers.
    for a,b,kind,l1,l2 in [(-133,193,'bar','/ SCALE','O RET INT'),(-135,243,'push','O OPR/ERS','O CONTR'),(-87,243,'cross','X BRT','O HOR LN')]:
        label(a+(2 if a < -100 else 0),b-26,A,l1,4.2,white)
        label(a+(2 if a < -100 else 0),b-20.4,A,l2,4.2,white)
        disc(a,b,A-1,16.4,shroud,2)
        hexagon(a,b,A,15,9,pale,tau/12)
        first = len(faces)
        lathe(a,b,[(8.6,A-15),(10,A-13.8),(10.4,A-8)],pale,36)
        disc(a,b,A-14.8,9,pale,4)
        if kind == 'bar':
            box(a,b,A-24,7.4,17,10,pale,1,.35,1)
            line(a-1.6,b-4.6,a-2.9,b-7.6,A-24.2,dark,1)
            moving.append(('Switch RANGE',dial_frame(a,b,A-10),first,len(faces)))
        elif kind == 'push':
            lathe(a,b,[(.05,A-17.4),(5.4,A-17.2),(6.4,A-16),(6.6,A-14)],pale,28)
            disc(a,b,A-17.7,1.6,shroud,1)
        else:
            for k in (.6,.6+tau/4):
                box(a,b,A-23,4.4,15,9,pale,1,k,1)
    for a,words_,name,rgb in ((-89,'IN RANGE','IN RANGE',GREEN),(88,'HOLD ALT','HOLD ALT',AMBER)):
        casting(ringed(a,188,18,46,1.6,3),A-5,7,turned_,1)
        tall(a,188,A-5,words_,4.4,5.4,bulb(name,rgb,.10,.9))
    # Reticle: depression in mils and the mode of the sight.
    label(120,166,A,'RETICLE',5.4,white)
    window('MILS',119,180,A,16,6.6,1)
    line(130,180,140,180,A-.2,white,1.2)
    line(140,180,140,187,A-.2,white,1.2)
    label(119,193,A,'MILS',4.4,white)
    disc(143,196,A-1,10.6,shroud,2)
    hexagon(143,196,A,9.4,15,pale)
    x, y = 104, 240
    for a,word in [(-82,'OFF'),(-58,'STBY'),(-30,'CAGE'),(0,'A/G'),(26,'A/A'),(50,'BIT 1'),(74,'BIT 2')]:
        u, v = way(a)
        label(x+u*(25+len(word)*1.0),y+v*25,A,word,4,white)
        line(x+u*20.4,y+v*20.4,x+u*21.8,y+v*21.8,A-.1,white,.6)
    label(141,262,A,'MODE',5.4,white)
    disc(x,y,A-1,21,shroud,2)
    first = len(faces)
    lathe(x,y,[(17.6,A-8),(19,A-6.6),(19.6,A-1)],pale,48)
    disc(x,y,A-7.8,18,pale,2)
    out = [(x+a,y+b) for a,b in [(-8,-17.4),(8,-17.4),(9.6,-6),(9.6,9),(7,17),(-7,17),(-9.6,9),(-9.6,-6)]]
    casting(rounded(out,2.4,3),A-25,18,pale,1.6)
    line(x,y-16,x,y-5,A-25.2,dark,1.6)
    moving.append(('Switch SIGHT',dial_frame(x,y,A-10),first,len(faces)))
    for a,b in ((-111,163),(-110,214),(84,163),(146,226),(78,258),(-64,262)):
        boss(a,b,A,6)
    for a,b in ((-152,160),(-152,272),(152,272),(152,152),(-60,274),(60,274)):
        phillips(a,b,A,2.6)
    for s in (-1,1): # Dark behind the sides of the hood.
        box(s*172 if s < 0 else 162,205,A+24,34 if s < 0 else 9,176,3,shroud)
    # Ledge under it, with its rail.
    casting(ringed(0,283,312,9,2,3),A+4,60,case_,1.2)
    box(0,292,A+20,300,8,46,shroud)
    line(-150,280,150,280,A+3.7,worn,.4)


def hood_():
    """Folded brow over the scope: thin sheet in a rubber edge."""
    path = [(-141,236,640),(-150,190,596),(-156,128,566),(-153,113,563),(-143,107,562)]+[(-143+286*i/12,107-2.4*sin(i/12*tau/2),562) for i in range(1,12)]
    path += [(-x,y,z) for x,y,z in path[4::-1]]
    fine = [Vector(p) for p in path]
    back = [Vector((p.x*1.04,p.y+(4 if p.y < 180 else 6),A+30)) for p in fine]
    inner = [p+Vector((-3.4 if p.x > 150 else 3.4 if p.x < -150 else -p.x*.02,3.4 if p.y < 130 else 0,0)) for p in fine]
    inner_back = [Vector((p.x*1.02,p.y+(5 if p.y < 180 else 6),A+4)) for p in inner]
    def rows(a, b, color, out):
        start = len(verts)
        n = 5
        for j in range(n+1):
            verts.extend(tuple(p.lerp(q,j/n)) for p,q in zip(a,b))
        m = len(a)
        for j in range(n):
            for i in range(m-1):
                k = start+j*m+i
                ids = (k,k+1,k+m+1,k+m)
                p,q,r = (Vector(verts[i_]) for i_ in ids[:3])
                middle = (Vector(verts[ids[0]])+Vector(verts[ids[2]]))/2
                away = Vector((middle.x*.4,middle.y-190,0))*(1 if out else -1)
                face_ids(ids if (q-p).cross(r-p).dot(away) > 0 else ids[::-1],color,True)
    rows(fine,back,hood,True)
    rows(inner,inner_back,shroud,False)
    pipe([tuple(p.lerp(q,.5)) for p,q in zip(fine,inner)],2.7,seal,12)


# --- Release range, true airspeed and the gun's lights, upper left -------------------------------------------------------
def upper_left():
    q = 640
    out = [(-279,143),(-272,136),(-262,133),(-252,118),(-196,114),(-181,122),(-181,238),(-270,238)]
    casting(rounded(out,3,3),q,66,case_,1.8)
    label(-227,122,q,'WRCS SET',4,white)
    label(-195,130,q,'ROR',4,white)
    casting([(-219,126),(-211,126),(-208,144),(-222,144)],q-13,13,chalk,2)
    lathe(-215,140,[(7.4,q-7),(8,q-5),(8.6,q)],pale,28)
    for a,b in ((-262,142),(-191,142),(-263,232),(-188,232),(-247,196)):
        phillips(a,b,q,3.2,nickel)
    # Its red digits, deep in a folded visor.
    collar(ringed(-249,168,62,39,3,3),ringed(-249,168,54,30,2,3),q-13,q+1,case_,shroud,q-4)
    screen('RELEASE',-249,168,q-4.4,54,30,shroud)
    label(-224,188,q,'RNG SET',3.6,white)
    label(-262,208,q,'X100',3.8,white)
    lathe(-236,208,[(6,q-12),(10,q-12),(12.6,q-10),(13.4,q-5),(14.4,q)],pale,40)
    for i in range(18):
        a = i*tau/18
        box(-236+12.7*cos(a),208+12.7*sin(a),q-10,1.6,2,8,pale,angle=a)
    disc(-236,208,q-11.4,6.2,boot,2)
    cross(-236,208,q-12,3)
    rod((-288,216,q+14),(-271,216,q+14),6.4,pale,20)
    # A brace holds it to the panel.
    solid([[(-238,238,q+8),(-184,238,q+8),(-184,238,q+60),(-238,238,q+60)][::-1],[(-228,292,PANEL-6),(-184,292,PANEL-6),(-184,292,PANEL+30),(-228,292,PANEL+30)][::-1]],case_)

    # True airspeed.
    x, y, r = -253, 298, 18
    q = PANEL-2
    casting(plain(-292,272,-232,322),q+1,5,enamel,1)
    d = dial(x,y,0,r,q)
    label(x,y-9.4,d+.2,'TRUE\nAIR SPEED',2.8,white)
    screen('TAS',x,y+.6,d-.2,20,6.4,shroud)
    label(x,y+9,d+.2,'KNOTS',2.8,white)

    # What the trigger will fire.
    x, y = -206.5, 284
    q = PANEL-14
    casting(ringed(x,y,53,76,(3,3,9,9),4),q,20,case_,1.6)
    phillips(x,y-33,q,2.8)
    phillips(x,y+32,q,2.8)
    casting(ringed(x,y-1,32,52,1.4,3),q-1.6,4,shroud,.7)
    for i,(word,rgb) in enumerate([('RADAR',CYAN),('HEAT',CYAN),('GUN',CYAN),('ARM',AMBER)]):
        b = y-20+i*12.6
        casting(ringed(x,b,28,10.6,1,2),q-3.4,4,turned_,.7)
        label(x,b,q-3.4,word,5.4,bulb('HEAD '+word,rgb,.10,1))
    # Loose cable from the box down to the clock, taped in blue.
    wires([(-196,232,632),(-206,240,612),(-226,252,606),(-252,270,612),(-266,288,634),(-268,306,650)],4.2,seal,[(.35,shroud)])
    wires([(-200,236,634),(-222,256,614),(-250,268,604),(-277,282,612),(-286,300,632),(-280,316,648)],2.6,seal)
    wires([(-268,290,636),(-270,302,644),(-272,318,650)],8,seal,[(.2,blue),(.5,blue)])
    for k in range(4):
        wires([(-270+k*3,292+k*4,628-k*2),(-262+k*5,298+k*2,622),(-258+k*3,306+k*3,630)],1.5,blue)
    wires([(-198,226,634),(-190,238,618),(-196,252,612),(-188,262,628)],1.0,tape)


def clock_():
    x, y, r = -277, 353, 30
    q = 640
    casting(ringed(x,y,77,77,6,4),q,50,case_,1.6)
    d = dial(x,y,0,r,q-1)
    four(x,y,q,32,32,3)
    scale_marks(x,y,d,r-5.6,lambda v:v*6,range(0,60,5),range(60),1.2,chalk,.12)
    words(x,y,d,r*.58,lambda v:v*30,[(i,str(i)) for i in range(1,13)],7.4,chalk)
    words(x,y,d,r*.92,lambda v:v*6,[(i*5,str(i*5 or 60)) for i in range(12)],2.4)
    for name,r_,w,z,color in [('HOUR',16,3.4,1.4,chalk),('MINUTE',24,2.6,2.4,chalk),('SECOND',26,.8,3.2,white)]:
        needle(name,x,y,d-z,r_,.2,w,color,.1)
    lathe(x-31,y+31,[(.05,q-10),(5,q-9.8),(6.6,q-8.4),(7,q-3),(7,q)],brass,24)
    lathe(x+31,y-31,[(.05,q-9),(3.4,q-8.6),(4.2,q-7),(4.4,q)],boot,20)
    # Shelf and arm that carry it.
    solid([[(-322,392,q-6),(-232,392,q-6),(-232,397,q-6),(-322,397,q-6)],[(-318,390,q+66),(-262,390,q+66),(-262,395,q+66),(-318,395,q+66)]],case_)
    solid([[(-318,397,q+2),(-296,397,q+2),(-296,397,q+30),(-318,397,q+30)][::-1],[(-312,440,q+40),(-290,440,q+40),(-290,440,q+66),(-312,440,q+66)][::-1]],case_)
    line(-321,392,-233,392,q-6.4,worn,.5)


# --- Warning receiver, upper right ----------------------------------------------------------------------------------------
def receiver():
    x, y = 212, 149
    q = 618
    cx, cy, r = 215, 143, 38
    opening(ringed(x,y,112,104,4,9),cx,cy,r,q,q+96,q+5,9)
    collar(ringed(x,y,106,98,3,9),ringed(cx,cy,2*r,2*r,r,9),q-1.4,q+.4,floor_,shroud,q+5)
    lathe(cx,cy,[(r-.6,q+5),(r,q+1),(r+.8,q-5),(r+2,q-6),(r+4.6,q-5.6),(r+5.6,q-2),(r+6,q)],turned_,80)
    screen('THREAT',cx,cy,q+.8,2*r+1,2*r+1,crt)
    disc(cx,cy,q-4.6,r+1,clear,.2)
    label(cx-26,cy-41,q-1.4,'INT',4.2,white)
    for a,b,c in ((-50,-46,nickel),(50,-46,nickel),(-50,45,nickel),(50,45,nickel)):
        phillips(x+a,y+b,q-1.4,3.4,c)
    for a,b in ((-45,-32),(45,-28),(48,30),(40,42),(-36,-45)):
        lathe(x+a,y+b,[(.05,q-4),(2,q-3.8),(3.2,q-2.6),(3.4,q-1)],worn,6)
    rod((x-36,y+36,q-10),(x-38,y+36,q-2),3.4,chalk,16)
    lathe_ball((x-36,y+36,q-11),4,chalk)

    # Line of sight, half behind it.
    x, y, r = 291, 161, 24.4
    q = 640
    casting(ringed(x,y+2,56,64,(24,24,3,3),5),q,60,case_,1.4)
    d = dial(x,y,0,r,q)
    label(x,y-15,d+.2,'LOS',3.6,white)
    for i in range(12):
        u, v = way(265+i*6.4)
        line(x+u*r*.82,y+v*r*.82,x+u*r*.97,y+v*r*.97,d-.1,chalk,1.7)
    for i in range(6):
        u, v = way(78+i*5)
        line(x+u*r*.82,y+v*r*.82,x+u*r*.97,y+v*r*.97,d-.1,chalk,1.4)
    for s in (-1,1):
        line(x+s*r*.28,y+1,x+s*r*.76,y+1,d-.2,chalk,1.7)
    box(x-7,y-7,d-.2,9,4,.4,shroud)
    box(x+7,y-7,d-.2,9,4,.4,shroud)
    pointer_('LOS',x,y,d-2,r*.9,4.6,-.4,None,.1)
    for a,b in ((-22,28),(22,28)):
        phillips(x+a,y+b,q,2.7,nickel)

    # Shelf under both, bare and torn at its edge.
    solid([[(158,206,612),(322,206,636),(322,209,636),(158,209,612)],[(158,204,720),(330,204,720),(330,207,720),(158,207,720)]],floor_)


def receiver_panel():
    x, y = 239, 270
    q = PANEL-21
    casting(ringed(x,y,144,54,3,3),q,26,case_,1.4)
    four(x,y,q,68,22.6,2.5)
    label(x-60,y-2,q,'AN/APR\n-36(V)',3,white)
    g = GREEN
    rows = [[('MODE','OPEN'),('SEARCH',''),('HANDOFF','H'),('LAUNCH',''),('ALTITUDE','')],[('T','TGT SEP'),('SYS TEST',''),('','UNKNOWN'),('ACT/PWR',''),('SYSTEM','POWER')]]
    for j,row in enumerate(rows):
        for i,(top,low) in enumerate(row):
            a, b = x-43+i*20.4, y-12+j*24
            casting(ringed(a,b,18.4,19,1.2,3),q-3,5,turned_,.9)
            border(ringed(a,b,17.2,17.8,1,2),q-3.1,rim,.35)
            if top:
                label(a,b-4.6,q-3,top,2.7,bulb('RWR '+top,g,.12,1) if top in ('SEARCH','LAUNCH','SYSTEM','ALTITUDE','ACT/PWR') else white)
            if low:
                label(a,b+4.6,q-3,low,3,bulb('RWR '+low,g,.12,1))
            if low == 'H':
                for s in (-1,1):
                    box(a+s*6,b+4.6,q-3.2,2.6,4.6,.3,named('Lamp RWR H'))
    for b,word in ((-12,'AUDIO'),(12,'DIM')):
        bezel_knob(x+60,y+b,q,7,13)
        label(x+60,y+b-10.6,q,word,2.9,white)
    # Flank of the glareshield beside the engine gauges.
    outer = [(346,210,634),(344,240,640),(328,344,660),(306,372,680)]
    inner = [(296,206,PANEL-2),(296,240,PANEL-2),(296,344,PANEL-2),(296,372,PANEL-2)]
    for k,(a,b) in enumerate(((outer,inner),)):
        front, back = [Vector(p) for p in a], [Vector(p) for p in b]
        for s in (0,1):
            start = len(verts)
            shift = Vector((0,0,0)) if s == 0 else Vector((4,2,3))
            for p in front:
                verts.append(tuple(p+shift))
            for p in back:
                verts.append(tuple(p+shift))
            m = len(front)
            for i in range(m-1):
                ids = (start+i,start+i+1,start+m+i+1,start+m+i)
                face_ids(ids if s else ids[::-1],hood,False)
        # And its far side, out to the wall.
        for s,lift_ in ((0,0),(1,2)):
            start = len(verts)
            verts.extend((p.x+lift_,p.y+lift_,p.z) for p in front)
            verts.extend((p.x+34+lift_,p.y+6+lift_,p.z+130) for p in front)
            for i in range(m-1):
                ids = (start+i,start+i+1,start+m+i+1,start+m+i)
                face_ids(ids if s else ids[::-1],hood,False)
    pipe(outer,2.2,seal,10)
    for k in (.2,.5,.8):
        p = Vector(outer[1]).lerp(Vector(outer[2]),k)
        rivet(p.x-8,p.y,p.z+6,1.6,worn)


# --- Pedestal -----------------------------------------------------------------------------------------------------------------
P = 694


def pedestal():
    # Caution plate over the gap, the bracket and its hexagon bolts.
    casting(ringed(-2,593,112,10,4,3),PANEL-15,3,guard,.5)
    label(-2,590.6,PANEL-15,'DO NOT LOWER GEAR OR FLAPS ABOVE 250KTS',2.7,chalk)
    label(-2,595.2,PANEL-15,'CAUTION',4.6,chalk)
    casting(plain(-120,599,118,612),P-3,24,enamel,1.6)
    for x in (-88,-38,42,96):
        hexagon(x,605.6,P-3,4.4,3.4,nickel,x)
    casting(ringed(62,603,17,20,3,3),P-12,9,boot,1.4)
    label(62,604,P-12,'VOR',4,white,.3)
    out = [(-131,610),(131,610),(127,668),(114,712),(94,742),(74,770),(66,812),(-66,812),(-74,770),(-94,742),(-114,712),(-127,668)]
    casting(rounded(out,8,3),P,60,enamel,2)
    # Black faces of the two halves.
    casting(rounded([(-127,614),(-90,614),(-88,686),(-24,686),(-24,614),(127,614),(123,666),(111,707),(92,738),(80,722),(30,706),(-30,706),(-80,720),(-96,736),(-111,707),(-123,668)],3,3),P-3,5,case_,1.2)
    for a,b in [(-110,622),(-105,676),(-88,731),(-11,622),(-12,667),(102,625),(106,697)]:
        lathe(a,b,[(.05,P-7),(4,P-6.6),(6.6,P-5),(7.8,P-3)],turned_,24)
        for k in (.3,.3+tau/4):
            box(a,b,P-7.2,6,1.3,.4,shroud,angle=k)
    q = P-3
    # Switches.
    label(-107,637,q,'RADAR',3.4,white)
    label(-107,664,q,'TV',3.4,white)
    bat_(-107,648,q,1,'RADAR',19,0,shroud)
    label(-100,684,q,'HIGH',3.2,white)
    label(-90,703,q,'LOW',3,white)
    tall(-111,694,q,'RATE',3.2,4)
    bat_(-99,695,q,-1,None,15,0,shroud)
    label(-51,690,q,'AUTO CLEAR',2.8,white)
    bat_(-51,698,q,1,None,14,0,shroud)
    label(-2,702.4,q,'PEDAL ADJUST',3.4,white)
    for a,b,word in ((87,646,'TGT/MSL\nREJ'),(110,646,'BAND')):
        label(a,b-13,q,word,2.9,white)
        bat_(a,b,q,-1 if a < 100 else 1,None,16,0,shroud)
    label(87,663,q,'DF REJ',2.9,white)
    # Load.
    x, y, r = -57, 652, 24.6
    d = dial(x,y,61,r,q-6,58,5,2.8)
    load = lambda g: 256+g*21
    scale_marks(x,y,d,r,load,range(-4,11,2),range(-5,12),1.1,white,.18)
    words(x,y,d,r*.68,load,[(g,str(g)) for g in range(-4,11,2)],5)
    for g in (-3,-1.4,4.0,6.0,8.5):
        sweep_(x,y,d,r-.2,3.4,load(g)-2.4,load(g)+2.4,crimson)
    label(x,y-9,d+.2,'ACCELERATION\nG UNITS',2.2,white)
    for a in (load(1)-9,load(1)+10):
        u, v = way(a)
        line(x,y,x+u*r*.8,y+v*r*.8,d-1.4,chalk,1.8)
    pointer_('LOAD',x,y,d-2.6,r*.94,3,.16)
    bezel_knob(x-24,y+26,q-6,5,12,boot)
    # Oil and hydraulic pressure.
    label(37,617.6,q,'ENG OIL PRESS',3.2,white)
    for x,name in ((18,'OIL L'),(57,'OIL R')):
        y, r = 638, 14.6
        d = dial(x,y,0,r,q,lip=.8)
        f = lambda v: 100+v*3.2
        scale_marks(x,y,d,r-.2,f,range(0,101,20),range(0,101,5),.8,white,.2)
        words(x,y,d,r*.64,f,[(v,str(v)) for v in range(0,101,20)],2.7)
        sweep_(x,y,d,r-.2,2.4,f(30),f(60),azure)
        sweep_(x,y,d,r-.2,2.4,f(9),f(12),crimson)
        sweep_(x,y,d,r-.2,2.4,f(60),f(63),crimson)
        pointer_(name,x,y,d-1.4,r*.92,2.6,.1,None,.2)
    for x,name,word in ((21,'HYDRAULIC L','PC-1/2'),(69,'HYDRAULIC R','UTILITY')):
        y, r = 673, 16
        d = dial(x,y,0,r,q,lip=.8)
        f = lambda v: 90+v*62
        scale_marks(x,y,d,r-.2,f,range(6),[i/2 for i in range(11)],.9,white,.2)
        words(x,y,d,r*.68,f,[(v,str(v)) for v in range(6)],3.2)
        sweep_(x,y,d,r-.2,2.6,f(2.7),f(3.2),azure)
        sweep_(x,y,d,r-.2,2.6,f(3.2),f(3.4),crimson)
        sweep_(x,y,d,r-.2,2.6,f(2),f(2.4),sand)
        label(x,y-4.4,d+.2,'HYD PRESS',2.3,white)
        label(x,y+5,d+.2,'PSI X 1000',1.9,white)
        pointer_(name,x,y,d-1.4,r*.92,2.8,.1,None,.2)
        label(x,y+24.4,q,word,2.9,white)
    # Rounds and air bottles.
    x, y, r = -52, 744, 19
    d = dial(x,y,0,r,P)
    label(x-2,y-7,d+.2,'ROUNDS',3.4,white)
    screen('ROUNDS',x-2,y,d-.2,15,6,shroud)
    label(x-2,y+7,d+.2,'REMAINING',3.2,white)
    rod((x+13,y+3,P-13),(x+13,y+3,P-3),1.8,worn,10)
    x = 52
    d = dial(x,y,0,r,P)
    f = lambda v: 190+v*6.4
    scale_marks(x,y,d,r-.2,f,range(0,51,10),range(0,51,2),.8,white,.16)
    words(x,y,d,r*.68,f,[(v,str(v)) for v in range(0,51,10)],3.1)
    sweep_(x,y,d,r-.2,2.4,f(27),f(31),sand)
    sweep_(x,y,d,r-.2,2.4,f(31),f(34),azure)
    sweep_(x,y,d,r-.2,2.4,f(34),f(35),crimson)
    label(x,y-4.6,d+.2,'PNEUMATIC',2.6,white)
    label(x,y+5,d+.2,'PRESSURE\nPSI X 100',2.1,white)
    pointer_('PNEUMATIC',x,y,d-1.6,r*.94,2.8,.1,None,.14)
    # Crank of the pedals on its bare box.
    casting(ringed(0,740,58,62,6,4),P-16,20,enamel,2.4)
    for a,b in ((-23,-24),(23,-24),(-23,24),(23,24)):
        phillips(a,740+b,P-16,3.2,nickel)
    lathe(0,744,[(6,P-24),(8,P-22),(8.6,P-16)],nickel,24)
    rod((0,744,P-34),(0,744,P-16),4,nickel,16)
    solid([[(a,744+b,P-34-d) for a,b in ((-5,-5),(5,-5),(4,30),(-4,30))] for d in (0,6)],floor_)
    rod((0,770,P-62),(0,770,P-38),6,boot,20)
    lathe_ball((0,770,P-62),6,boot)


def beneath():
    """Cables that hang under the panel, and the dark behind them."""
    wires([(-268,596,700),(-236,606,694),(-190,604,690),(-160,612,690),(-134,600,698)],3.6,wrap,[(.3,seal),(.62,seal)])
    wires([(150,597,700),(196,604,694),(236,600,694),(262,614,700),(268,640,730)],3.6,wrap,[(.25,seal),(.6,seal)])
    wires([(-282,590,720),(-262,622,716),(-226,640,742),(-190,622,770)],6,seal,[(.4,tape)])
    wires([(276,590,716),(262,628,724),(228,642,752),(180,622,776)],6,seal,[(.5,tape)])
    for s in (-1,1):
        plate([(s*a,b) for a,b in [(128,592),(300,592),(300,660),(128,660)]],800,3,shroud)
        casting(ringed(s*212,640,120,58,8,4),770,40,floor_,3)
        for i in range(5):
            box(s*(168+i*22),640,766,3,46,6,shroud)


with leaned(440,711,radians(10)):
    sheet_()
    flight()
    weapons()
    engines_()
    receiver_panel()
    upper_left()
    clock_()
    scope()
    pedestal()
    beneath()
hood_()
receiver()

build('Kurnass instruments','models/interior/kurnass_front.glb','Kurnass',(-.44,-.90),lit=True)

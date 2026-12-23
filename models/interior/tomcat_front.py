"""F-14A front instrument panel: ACM panel under its hood, flight instruments, VDI and HSD.

Run from repo root in Blender. Everything is drawn on a flat panel 760 mm ahead of the eye,
which then leans back about its middle; round and live faces keep their own frames.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

for coat,rgb in [(frame,'3b3f45'),(rim,'4a4d50'),(panel,'2a2d33'),(hood,'2a2b2d'),(key,'c0c2be'),(black,'0f1012'),(boot,'17181a')]:
    recolor(coat,rgb)
shell = paint('Cockpit enamel', 'a3abae', .11, .08, .6)
unit = paint('Phosphate', '3a3e47', .11, .2, .5)
pale = paint('Knobs', 'd2d0c6', .16, .1, .5)
tin = paint('Rubber', '1f2125', .10, .1, .6)
shroud = paint('Shroud', '08090a', .02, .0, .95)
guard = paint('Guards', 'b3201c', .16, .1, .5)
worn = paint('Machined edges', '7a7d80', .10, .5, .42)
print_ = paint('Print on lights', '55585f', .05, .0, .6)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'e0402c'
PANEL = 760


def lens(name, rgb):
    """White glass that glows in a colour of its own."""
    index = paint(name,'b9bbc4',.16,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


@contextmanager
def leaned(y, z, angle):
    """Tip what the block draws about a level hinge, its top away from the pilot."""
    first, parts = len(verts), len(moving)
    yield
    c, s = cos(angle), sin(angle)
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (a, y+(b-y)*c+(d-z)*s, z-(b-y)*s+(d-z)*c)
    hinge = Matrix.Translation((0,z*.001,-y*.001))
    tip = hinge @ Matrix.Rotation(-angle,4,'X') @ hinge.inverted()
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        moving[i] = (name, tip @ pivot, start, end)


def cross(x, y, z, r=3.4):
    """Bright screw with a crossed slot."""
    disc(x,y,z-.4,r*1.2,black)
    rod((x,y,z-1.8),(x,y,z),r*.74,worn,12,r)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-1.95,r*1.2,r*.26,.25,boot,angle=b)


def stud(x, y, z, r=6, long=16, color=pale, name=None):
    """Short white cylinder of a rotary control."""
    disc(x,y,z-2,r+1.6,black,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.9,color,24,r)
    rod((x,y,z-long-1),(x,y,z-long),r*.7,color,24,r*.9)
    for i in range(12):
        a = tau*(i+.5)/12
        box(x+r*.94*cos(a),y+r*.94*sin(a),z-long*.6,1.1,1.6,long*.5,color,angle=a)
    line(x,y-r*.8,x,y-r*.1,z-long-1.2,boot,1.1)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def table(points):
    def turn(v):
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return turn


Z = PANEL-8


def case(x, y, w, h, r, z=Z, corner=9, screws=True):
    """Dark case of an instrument with its dished black face."""
    box(x,y,z,w,h,20,tin,corner,bevel=1.6)
    if screws:
        for i in (-1,1):
            for j in (-1,1):
                bolt(x+i*(w/2-7),y+j*(h/2-7),z,3)
    if r:
        ring(x,y,z-3.4,r+3.6,3.2,boot,5)
        disc(x,y,z-.8,r+.8,face,4)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z,word,size,color)


with leaned(440,760,radians(10)):
    # --- White panel -----------------------------------------------------------------------
    half = [(0,300),(292,300),(318,326),(340,352),(372,408),(404,476),(414,522),(318,528),(316,648),(0,648)]
    for s in (-1,1):
        plate([(s*x,y) for x,y in half],PANEL,14,shell)
        box(s*317,588,PANEL-2,4,122,30,shell)
        for x,y in [(332,430),(158,440),(158,512),(244,526),(226,652-8),(336,400),(389,530-10),(304,540),(304,612)]:
            cross(s*x,y,PANEL)
        # Fuel shut-off: a striped tee handle whose plate shows under the hood.
        with_ = -s
        pts = [(s*204,318),(s*250,318),(s*298,338),(s*298,346),(s*204,346)]
        plate(pts,PANEL-14,10,black)
        stripes(s*248,342.5,PANEL-14.6,96,8,step=13)
        stripes(s*275,328,PANEL-14.6,50,7,.41*s,step=13)
        label(s*222,325,PANEL-14.4,'FUEL\nSHUT OFF',3.4,white)
        label(s*222,335,PANEL-14.4,'PULL',4.4,white)
        label(s*255,334.5,PANEL-14.4,'FIRE EXT SW',3.2,white)

    # --- Left: flight instruments --------------------------------------------------------
    # Vertical speed.
    x, y, r = -287, 381, 29.5
    case(x,y,71,71,r)
    climb = table([(-6,90),(-4,125),(-2,165),(-1,202),(-.5,240),(0,270),(.5,300),(1,338),(2,375),(4,415),(6,450)])
    scale_marks(x,y,Z-1.6,r,climb,[-6,-4,-2,-1,-.5,0,.5,1,2,4],[-5,-3,-1.5,-.75,-.25,.25,.75,1.5,3,5],1.1,white)
    words(x,y,Z-1.2,r*.62,climb,[(-4,'4'),(-2,'2'),(-1,'1'),(-.5,'.5'),(.5,'.5'),(1,'1'),(2,'2'),(4,'4'),(6,'6')],6.6)
    label(x-13,y-5.4,Z-1.2,'UP',4,white)
    label(x-12,y+5.8,Z-1.2,'DOWN',4,white)
    label(x+4,y-6,Z-1.2,'1000 FT PER MIN',2.2,white)
    needle('CLIMB',x,y,Z-5,r,.2,3.4,white,.13)

    # Airspeed outside, Mach number inside.
    x, y, r = -198, 372, 43
    case(x,y,98,98,r)
    knots = table([(0,0),(80,9),(100,24),(120,45),(150,72),(200,104),(250,130),(300,153),(400,193),(500,229),(600,262),(700,293),(800,322),(850,336)])
    scale_marks(x,y,Z-1.6,r,knots,[80,100,120,150,200,250,300,400,500,600,700,800],[90,110,130,140]+list(range(160,300,10))+list(range(320,860,20)),1.1,white,.12)
    words(x,y,Z-1.2,r*.78,knots,[(80,'8'),(100,'10'),(120,'12'),(150,'15'),(200,'20'),(250,'25'),(300,'30'),(400,'40'),(500,'50'),(600,'60'),(700,'70'),(800,'80')],5.4)
    ring(x,y,Z-1.7,r*.655,.7,ivory,.8)
    mach = table([(0,40),(.4,75),(.7,130),(1,187),(1.2,215),(1.4,240),(1.6,262),(1.8,280),(2.0,297),(2.4,322)])
    scale_marks(x,y,Z-1.6,r*.64,mach,[.4,.7,.8,.9,1,1.2,1.4,1.6,1.8,2,2.4],[.5,.6,.75,.85,.95,1.1,1.3,1.5,1.7,1.9,2.2],.8,ivory,.14)
    words(x,y,Z-1.2,r*.44,mach,[(.7,'.7'),(1,'1.0'),(1.4,'1.4'),(1.8,'1.8'),(2.4,'2.4')],4)
    label(x-9,y-14,Z-1.2,'KNOTS\nX 10',3,white)
    label(x+13,y+7,Z-1.2,'MACH',3,ivory)
    needle('MACH',x,y,Z-4.4,r*.66,.2,2.4,ivory,0)
    needle('SPEED',x,y,Z-6.4,r*.96,.2,3.2,white,.1)
    stud(x-39,y+40,Z,5,12,boot)

    # Radar altimeter, with its low altitude light.
    x, y, r = -305, 469, 42
    case(x,y,97,97,r,corner=24)
    radio = table([(0,0),(100,45),(200,82),(300,120),(400,152),(600,186),(800,214),(1000,238),(2000,264),(3000,285),(4000,302),(5000,320)])
    scale_marks(x,y,Z-1.6,r,radio,[0,100,200,300,400,600,800,1000,2000,3000,4000,5000],list(range(10,400,10))+[450,500,550,700,900]+list(range(1200,5000,200)),1.1,white,.13)
    words(x,y,Z-1.2,r*.72,radio,[(v,str(v)) for v in (100,200,300,400,600,800,1000,2000,3000,4000,5000)],4)
    label(x,y-15,Z-1.2,'RADAR\nALTITUDE',4.6,white)
    label(x+4,y+10.6,Z-1.2,'FEET',2.8,white)
    disc(x-14,y+6,Z-2,3.6,lamp('LOW ALT',RED),2)
    ring(x-14,y+6,Z-2.6,4.6,1,boot,2)
    needle('RADALT',x,y,Z-6,r*.96,.2,3,white,.13)
    stud(x-42,y+46,Z,6,18,boot)

    # Altimeter with its drums.
    x, y, r = -204, 469, 42.5
    case(x,y,98,98,r)
    scale_marks(x,y,Z-1.6,r,lambda v:v*36,range(10),[i/5 for i in range(50)],1.4,white,.15)
    words(x,y,Z-1.2,r*.68,lambda v:v*36,[(i,str(i)) for i in range(10) if i not in (7,8)]+[(8,'8')],9)
    label(x+13,y-13,Z-1.2,'ALT',5.6,white)
    box(x-14.4,y+1,Z-1.4,23.4,12.4,1,ivory)
    screen('ALTITUDE',x-14.4,y+1,Z-2,22.4,11.4,crt)
    label(x-18,y+10.4,Z-1.2,'1000 FT',2.4,white)
    screen('BARO',x+18,y+6,Z-2,14,6,crt)
    label(x+18,y+.6,Z-1.2,'IN HG',2.4,white)
    needle('ALTITUDE',x,y,Z-6,r*.96,.24,2.8,white,.13)
    stud(x-41,y+42,Z,5.4,16,boot)
    box(x+42,y+40,Z-10,5,16,10,boot,1)

    # Check lists on the outboard corners.
    plates = [('LAND',['ARMT','FUEL','HOOK','ANTI SKID','WINGS','WHEELS','FLAPS','AUTO PILOT','AUTO THROT','DLC','HARNESS']),
        ('TAKE\nOFF',['BRAKES','FUEL','CANOPY','SEAT','STAB AUG','TRIM','WINGS','FLAPS','CONTROLS','HARNESS'])]
    for s,(title,lines) in zip((-1,1),plates):
        plate([(s*x,y) for x,y in [(361,412),(378,410),(410,512),(400,518),(364,518)]],Z,6,panel)
        for x,y in ((371,420),(369,510),(400,510)):
            bolt(s*x,y,Z,2.6)
        label(s*372,430 if '\n' not in title else 432,Z,title,4.6,white)
        for i,word in enumerate(lines):
            label(s*(372.5+i*1.1),442+i*5.8,Z,word,3,ivory)

    # --- Right: standby horizon, radios, bearing and threat scope -----------------------------
    x, y, r = 191, 384, 29
    case(x,y,75,75,0)
    ring(x,y,Z-4,r+6,4,boot,6)
    disc(x,y,Z-.8,r+3,face,4)
    disc(x,y,Z-1.2,23.6,shroud,1)
    for a in range(-60,61,10):
        u,v = way(a)
        long = 6 if a%30 == 0 else 3.6
        line(x+u*24.6,y+v*24.6,x+u*(24.6+long),y+v*(24.6+long),Z-1.6,white,1 if long > 4 else .7)
    for s in (-1,1):
        line(x+s*24.6,y,x+s*31,y,Z-1.6,white,1.4)
        line(x+s*7,y,x+s*18,y,Z-8,yellow,1.6)
    disc(x,y,Z-8,1.2,yellow,1)
    rod((x+29,y+31,Z-24),(x+29,y+31,Z),4,rim,14)
    rod((x+29,y+31,Z-32),(x+29,y+31,Z-24),8.6,boot,24)

    for y,title,word,name in [(364,'UHF','TEST',"UHF"),(403,'VHF/UHF','TEST','VHF')]:
        x = 279
        box(x,y,Z-2,102,39,18,tin,2,bevel=1.4)
        for i in (-1,1):
            for j in (-1,1):
                bolt(x+i*46,y+j*14.6,Z-2,2.4)
        box(x-4,y-8,Z-3.4,74,15,3,boot,2)
        box(x-4,y-8,Z-3.8,70,11.6,1,shroud)
        screen(name,x-4,y-8,Z-4.2,68,11,crt)
        label(x-6,y+7,Z-2,title,5.4,white)
        label(x-22,y+14.6,Z-2,word,3.4,white)
        label(x+18,y+14.6,Z-2,'BRT',3.4,white)
        stud(x+34,y+11,Z-2,4.6,18)
        disc(x-32,y+9,Z-4,3,black,3)

    # Bearing, distance and heading: a card that turns under two pointers.
    x, y, r = 198, 471, 42.5
    case(x,y,97,97,r,corner=24)
    first = len(faces)
    disc(x,y,Z-1.4,r-3,face,1)
    for a in range(0,360,5):
        u,v = way(a)
        long = 5 if a%10 == 0 else 3
        line(x+u*(r-3.4),y+v*(r-3.4),x+u*(r-3.4-long),y+v*(r-3.4-long),Z-1.9,white,.9 if long > 4 else .6)
        if a%30 == 0:
            label(x+u*(r-14),y+v*(r-14),Z-1.6,str(a//10),6.4,white,radians(a))
    moving.append(('Needle CARD',dial_frame(x,y,Z-1.4),first,len(faces)))
    for a in range(0,360,45):
        u,v = way(a)
        w = 2.4 if a%90 == 0 else 1.6
        plate([(x+u*(r+.4)-v*w,y+v*(r+.4)+u*w),(x+u*(r+.4)+v*w,y+v*(r+.4)-u*w),(x+u*(r-3.4),y+v*(r-3.4))],Z-3.2,.5,white)
    # A single pointer to the TACAN station and a double one to the target.
    first = len(faces)
    line(x,y-30,x,y-14,Z-3.6,white,2.4)
    plate([(x-4,y-28),(x+4,y-28),(x,y-37)],Z-3.8,.6,white)
    line(x,y+14,x,y+35,Z-3.6,white,2.4)
    moving.append(('Needle TACAN',dial_frame(x,y,Z-3.6),first,len(faces)))
    first = len(faces)
    for s in (-1,1):
        line(x+s*2.6,y-31,x+s*2.6,y-15,Z-4.6,ivory,1.3)
        line(x+s*2.6,y+15,x+s*2.6,y+33,Z-4.6,ivory,1.3)
        line(x+s*7,y-26,x,y-36,Z-4.6,ivory,1.6)
    moving.append(('Needle TARGET',dial_frame(x,y,Z-4.6),first,len(faces)))
    disc(x,y,Z-5.6,4,rim,3)
    box(x+15,y+13,Z-2,15,8,1,black)
    screen('DISTANCE',x+15,y+13,Z-2.4,14,7,crt)

    # Threat scope.
    x, y = 299, 470
    case(x,y,100,100,0)
    ring(x,y,Z-3.4,46.5,3.4,boot,5)
    disc(x,y,Z-.8,43.6,crt,4)
    screen('THREAT',x,y,Z-1.6,86,86,crt)
    label(x+22,y+45.6,Z,'INT',4,white)
    stud(x+40,y+43,Z,6,16,boot)

    # --- Lower left: engines ------------------------------------------------------------------
    for x,y,name in [(-282,565,'OIL L'),(-246,557,'OIL R'),(-280,593,'NOZZLE L'),(-244,585,'NOZZLE R')]:
        r = 13
        disc(x,y,PANEL-6,r+2.6,tin,8)
        ring(x,y,PANEL-7.6,r+2.6,2.2,boot,3)
        disc(x,y,PANEL-6.6,r+.5,face,2)
        if name.startswith('OIL'):
            f = lambda v: 158+v*2.3
            scale_marks(x,y,PANEL-7.2,r-.4,f,range(0,101,20),range(0,101,10),.7,white,.24)
            words(x,y,PANEL-6.9,r*.56,f,[(20,'20'),(60,'60'),(100,'100')],3)
            label(x+5,y+4.4,PANEL-6.9,'PSI\nOIL',2,white)
        else:
            f = lambda v: 270+v*48
            scale_marks(x,y,PANEL-7.2,r-.4,f,range(6),[],.7,white,.24)
            words(x,y,PANEL-6.9,r*.56,f,[(i,str(i)) for i in range(6)],3)
        needle(name,x,y,PANEL-9.4,r*.94,.24,1.9,white,.18)
    for x,y in ((-263,546),(-299,578),(-226,602),(-263,610)):
        cross(x,y,PANEL,3)
    case(-267,631,73,57,0,PANEL-6,6)
    box(-267,631,PANEL-7.4,58,44,3,boot,6)
    screen('HYDRAULIC',-267,631,PANEL-7.8,54,40,crt)
    for x,name in ((-209,'RPM'),(-168,'TIT'),(-127,'FUEL FLOW')):
        box(x,584,PANEL-7,40,128,18,tin,1,bevel=1.2)
        for s in (-1,1):
            for v in (-59,59):
                bolt(x+s*14,584+v,PANEL-7,2.6)
        box(x,584,PANEL-8.4,29,103,3,boot,3)
        screen(name,x,584,PANEL-8.8,26,100,crt)

    # --- Lower right: fuel, load and clock -------------------------------------------------------
    x, y = 178, 585
    box(x,y,PANEL-7,103,128,18,tin,4,bevel=1.6)
    for s in (-1,1):
        for v in (-58,58):
            bolt(x+s*45.6,y+v,PANEL-7,2.8)
    plate([(x-24,y-58),(x+24,y-58),(x+46,y-26),(x+46,y+34),(x+30,y+58),(x-30,y+58),(x-46,y+34),(x-46,y-26)],PANEL-8.4,3,boot)
    screen('FUEL',x,y,PANEL-9,90,114,crt)
    stud(x+36,y-46,PANEL-7,6,14,boot)
    x, y, r = 269, 557, 27
    case(x,y,65,65,r,PANEL-7)
    load = lambda g: 255+g*22.5
    scale_marks(x,y,PANEL-8.6,r,load,range(-4,11,2),range(-5,11),1,white,.18)
    words(x,y,PANEL-8.2,r*.64,load,[(g,str(abs(g))) for g in range(-4,11,2)],5)
    label(x,y-4,PANEL-8.2,'ACCELERATION\nG UNITS',2.1,white)
    needle('LOAD',x,y,PANEL-12,r*.95,.2,2.4,white,.13)
    stud(x-29,y+30,PANEL-7,4,10,boot)
    x, y, r = 270, 624, 28
    case(x,y,67,67,r,PANEL-7)
    scale_marks(x,y,PANEL-8.6,r-4,lambda v:v*6,range(0,60,5),range(60),.9,white,.1)
    words(x,y,PANEL-8.2,r*.62,lambda v:v*30,[(i,str(i)) for i in range(1,13)],5.4,ivory)
    words(x,y,PANEL-8.2,r*.94,lambda v:v*6,[(i*5,str(i*5 or 60)) for i in range(12)],2.2)
    for name,r_,w,z,color in [('HOUR',15,3,3,ivory),('MINUTE',22,2.4,4,ivory),('SECOND',24,.8,5,white)]:
        needle(name,x,y,PANEL-7-z-1.6,r_,.2,w,color,.1)

    # --- Vertical display -------------------------------------------------------------------------
    V = 715
    x, y = 2, 429
    with_ = [(-137,352),(137,352),(141,360),(141,500),(133,536),(-125,536),(-134,500),(-137,470)]
    # The case is drawn around the glass, which lies deeper.
    g, t, b = 79.5, 349, 508.5
    for pts in [[(-137,350),(x-g,350),(x-g,b),(-112,536),(-124,536),(-137,496)],
                [(x+g,350),(143,350),(143,496),(131,536),(116,536),(x+g,b)],
                [(x-g,b),(x+g,b),(116,536),(-112,536)]]:
        plate(pts,V,34,unit)
    for (a,b_),(c,d) in [((x-g,350),(x-g,b)),((x+g,350),(x+g,b)),((x-g+5,b),(x+g-5,b))]:
        rod((a,b_,V+1),(c,d,V+1),2.6,boot,10)
    for s in (-1,1):
        rod((x+s*(g-5),b,V+1),(x+s*g,b-5,V+1),2.6,boot,10)
        plate([(x+s*(g+.5),b+.5),(x+s*(g-9),b+.5),(x+s*(g+.5),b-9)],V+2,6,boot)
        # Side skins run back to the panel.
        box(s*140+3,443,V+2,3,186,48,unit)
    box(x,428,V+9,162,164,8,crt,10)
    # Latch at its foot, and its lugs.
    box(x,531,V-4,54,9,8,unit,2,bevel=1)
    box(x,529,V-7,34,5,6,worn,1)
    for s in (-1,1):
        box(x+s*24,530,V-6,8,9,8,rim,2)
        disc(x+s*24,530,V-7,2.4,yellow,2)
        cross(x+s*40,526,V,4)
    for a,b_,title,color,side in [(-122,473,'HUD\nBRT',pale,1),(-123,510,'VDI\nBRT',pale,1),(-97,529,'VDI CONT',pale,1),(126,473,'HUD\nTRIM',pale,-1),(128,510,'VDI\nTRIM',guard,-1)]:
        stud(a,b_,V,6.4,20,color)
        label(a+side*(17 if '\n' in title else 26),b_-3 if '\n' in title else b_+1,V,title,4,white)
    # Lamps of the engine fires.
    for s,name in ((-1,'L FIRE'),(1,'R FIRE')):
        box(s*122,364,V-4,46,17,10,boot,2,bevel=1)
        box(s*122,364,V-7,42,13,6,lens('Lamp '+name,RED),1.4,bevel=1)
        label(s*122,364,V-7.2,name,6.4,print_)
    # Ladders of advisory lights, drawn live.
    for s,yy,h,name in ((-1,414,82,'ADVISORY L'),(1,393,38,'ADVISORY R')):
        box(s*113+2,yy,V-3,50,h+4,8,unit,1.6,bevel=1)
        screen(name,s*113+2,yy,V-3.5,46,h,crt)
        for u in (-1,1):
            box(s*113+2+u*15,yy+h/2+3.4,V-5,6,4,5,rim,1)
    # Handle of the red filter.
    rod((124,424,V-12),(124,424,V),4,worn,14)
    rod((124,424,V-13),(127,450,V-12),4.4,worn,12,3)
    disc(124,424,V-15,5,rim,3)
    label(112,447,V,'F\nI\nL\nT\nE\nR',3.4,white)

    # --- Horizontal display -----------------------------------------------------------------------
    H = 716
    x, y = 3, 649
    a, t, b = 79, 545, 748
    for pts in [[(-110,537),(x-a,537),(x-a,b),(x-a,763),(-104,763),(-108,690)],[(x+a,537),(116,537),(114,690),(110,763),(x+a,763)],
                [(x-a,b),(x+a,b),(x+a,763),(x-a,763)],[(x-a,537),(x+a,537),(x+a,t-3),(x-a,t-3)]]:
        plate(pts,H,24,unit)
    for s in (-1,1):
        box(s*112+3,650,H+2,3,224,60,unit)
        for v in (548,755):
            cross(x+s*92,v,H,4)
        rod((x+s*a,t,H+1),(x+s*a,b,H+1),2.4,boot,10)
        rod((x-a,t if s < 0 else b,H+1),(x+a,t if s < 0 else b,H+1),2.4,boot,10)
    box(x,646,H+9,162,206,8,crt,8)
    for u,v,title,color in [(-97,569,'HDG',pale),(-98,617,'BRT',rim),(103,569,'CRS',rim),(103,617,'TEST',pale)]:
        stud(u,v,H,6.4 if color == pale else 7,16,color,'RANGE' if title == 'CRS' else None)
        label(u,v+(-12 if v < 600 else 13),H,title,3.8,white)
    for u in (-97,103):
        box(u,592,H-1,20,17,3,panel,1)
        label(u,592,H-1,'HDG/\n/BRT' if u < 0 else 'CRS/\n/TEST',3.8,white)
    disc(103,643,H-4,4.4,black,5)
    label(103,652,H,'BIT',3.4,white)

    # --- Air combat panel, in its hood --------------------------------------------------------------
    A = 680
    plate([(-157,214),(157,214),(158,296),(136,343),(-136,343),(-158,296)],A,16,panel)
    for a,b_,w in [((-156,297),(-136,342),1),((-136,342),(136,342),1),((136,342),(156,297),1)]:
        rod((*a,A+.6),(*b_,A+.6),1,worn,8)
    for s,name in ((-1,'ALPHA'),(1,'SWEEP')):
        x = s*175
        box(x,266,A-1,37,107,18,tin,2,bevel=1.4)
        for v in (-46.6,46.6):
            bolt(x,266+v,A-1,3)
        box(x,264,A-2.4,29,82,3,boot,2)
        screen(name,x,264,A-2.8,27,79,crt)
    # Cover of the air combat switch, down over it.
    def cover(x, y, w, h, tall):
        box(x,y,A-tall,w,h,tall,guard,2,bevel=2)
        for i in range(4):
            v = y-h/2+8+i*(h-10)/4
            plate([(x-w/2+1,v+7),(x+w/2-1,v-4),(x+w/2-1,v+1),(x-w/2+1,v+12)],A-tall-.4,.5,white)
    for s in (-1,1):
        box(-122+s*14,244,A-12,5,10,12,rim,1)
    cover(-122,266,25,52,20)
    box(-120,297,A-17,18,14,15,guard,2,bevel=1)
    label(-147,307,A,'ACM',5,white)
    label(-105,307,A,'JETT',4,white)
    for x_ in (-143,-119,118,143):
        disc(x_,316 if abs(x_) < 130 else 314,A-3,6,black if abs(x_) < 130 else worn,3)
        disc(x_,316 if abs(x_) < 130 else 314,A-5,3.6,boot if abs(x_) < 130 else pale,3)
    # Conditions of the shot.
    for i,(word,rgb) in enumerate([('SEAM LOCK',GREEN),('COLLISION',GREEN),('HOT TRIG',RED)]):
        box(-73,269+i*12.4,A-2,33,11.4,4,worn,1)
        box(-73,269+i*12.4,A-4,30,8.8,3,black,1)
        label(-73,269+i*12.4,A-4.2,word,4.4,lamp(word,rgb))
    for i,(title,up,low,rgb) in enumerate([('GUN RATE','HIGH','LOW',RED),('SW COOL','ON','OFF',RED),('MSL PREP','ON','OFF',RED)]):
        x = -34+i*35
        label(x,237,A,title,4.6,white)
        box(x,257,A-4,27,27,6,boot,2,bevel=1)
        for v,word in ((-6,up),(6,low)):
            box(x,257+v,A-8,22,10.6,5,black,1.4,bevel=.8)
            label(x,257+v,A-8.2,word,5,lamp(title+' '+word,rgb))
    for x_,v in ((-48,284),(63,233),(56,300),(-86,233),(134,300),(-100,222),(74,222)):
        cross(x_,v,A,3.6)
    # Master caution over the turn and slip.
    box(2,286,A-3,47,17,6,boot,2,bevel=1)
    box(2,286,A-6,43,13,4,lens('MasterCaution','d08a1c'),1.4,bevel=.8)
    label(2,286,A-6.3,'MASTER CAUTION',4,print_)
    box(1,319,A-3,75,43,6,tin,2,bevel=1.4)
    for s in (-1,1):
        for v in (-16.6,16.6):
            bolt(1+s*32,319+v,A-3,2.4)
    box(1,319,A-4.4,44,27,3,boot,2)
    screen('TURN',1,319,A-4.8,42,25,crt)
    # Mode and step.
    label(86,281,A,'MODE/STP',4.6,white)
    box(86,299,A-4,27,25,6,boot,2,bevel=1)
    for v,word in ((-5.6,'NORM'),(5.6,'BRSIT')):
        box(86,299+v,A-8,22,9.8,5,black,1.4,bevel=.8)
        label(86,299+v,A-8.2,word,4.6,lamp(word,RED))
    # Master arm between the sides of its raised cover.
    label(93,222,A,'MASTER\nARM',4.8,white)
    for v,word in ((240,'ON'),(252,'OFF'),(264,'TNG')):
        label(102,v,A,word,4.4,white)
    box(125,252,A-1,27,50,3,black,1)
    for s in (-1,1):
        box(125+s*12.4,252,A-9,3,50,10,guard,1)
    box(125,228,A-34,27,5,34,guard,1,bevel=1)
    for i in range(3):
        box(125-9+i*9,225.3,A-32,3.4,.6,30,white)
    first = len(faces)
    rod((125,252,A-30),(125,252,A-2),3,worn,14,2.4)
    rod((125,252,A-46),(125,252,A-29),7,pale,24,5)
    rod((125,252,A-49),(125,252,A-46),5,pale,24,7)
    moving.append(('Switch ARM',dial_frame(125,252,A-3),first,len(faces)))
    # Flags of the stations, behind their windows.
    for s in (-1,1):
        x = s*(-89 if s > 0 else -91.5) if False else (-88.5 if s < 0 else 91.5)
        box(x,324,A-2,92,13,4,black,1)
        screen('STATIONS '+('L' if s < 0 else 'R'),x,324,A-2.5,90,8.6,crt)
        for i in range(5):
            box(x-37.5-12.2+i*24.4+.7,324,A-6,9.6 if 0 < i < 4 else 8,13,4,panel,1)
        for v in (317.6,330.4):
            box(x,v,A-6,100,3,4,panel,1)
        for i,word in enumerate((('1A','1B','3','4'),('5','6','8B','8A'))[s > 0]):
            label(x-36.6+i*24.4,336.4,A,word,4.2,white)

    # Hood: a brow over the panel and a cheek on each side.
    brow = lambda x: 206-20*(abs(x)/219)**2
    steps = [-219+i*438/28 for i in range(29)]
    top = [[(x,brow(x)+a,z) for x in steps] for a,z in [(9,668),(6,660),(1,657),(-2,664),(-6,700),(-2,790),(6,880)]]
    under = [[(x*.99,brow(x)+a,z) for x in steps] for a,z in [(9,668),(12,680),(9,790)]]
    def sheet(rows, color, down):
        n, start = len(rows[0]), len(verts)
        for row in rows:
            verts.extend(row)
        for j in range(len(rows)-1):
            for i in range(n-1):
                p = start+j*n+i
                q = (p,p+1,p+n+1,p+n)
                face_ids(q if down else q[::-1],color,True)
    sheet(top,hood,False)
    sheet(under,shroud,True)
    for (x,_),(u,_) in zip([(s,0) for s in steps],[(s,0) for s in steps[1:]]):
        rod((x,brow(x)+8,661),(u,brow(u)+8,661),1.1,worn,6)
    for s in (-1,1):
        cheek = [[(s*x,y,z) for x,y,z in row] for row in [
            [(236,190,800),(244,276,800),(214,304,800)],
            [(222,187,664),(231,275,664),(202,300,668)],
            [(219,187,659),(228,274,659),(200,297,663)],
            [(193,196,659),(196,284,659),(197,295,663)],
            [(190,196,668),(193,290,668),(195,295,668)],
            [(188,196,740),(192,290,740),(194,295,740)]]]
        for j in range(5):
            for i in range(2):
                start = len(verts)
                verts.extend([cheek[j][i],cheek[j][i+1],cheek[j+1][i+1],cheek[j+1][i]])
                q = (start,start+1,start+2,start+3)
                face_ids(q if s < 0 else q[::-1],hood if j < 3 else shroud)
        rod((s*193.5,197,658.6),(s*196.5,285,658.6),1.2,worn,6)
        rod((s*221,188,658.6),(s*229.6,275,658.6),1.2,worn,6)
        rod((s*229.6,275,658.6),(s*200.6,298,662.6),1.2,worn,6)
    # Dark back of the hood, and the space under it.
    plate([(-196,205),(196,205),(196,322),(150,350),(-150,350),(-196,322)],A+14,70,shroud)

# --- Under the panel ----------------------------------------------------------------------------
for s in (-1,1):
    # Pale walls beside the feet, from the panel forward, with their stiffeners.
    for x,z in ((316,732),):
        plate([(s*x,y) for x,y in [(110,640),(316,640),(316,700),(110,700)]],900,8,shell)
    for i in range(7):
        box(s*212,652+i*7,880-i*3,190,2,6,rim)
    rod((s*112,694,872),(s*314,694,872),6,shell,14)
    # Side of the pedestal under the horizontal display.
    box(s*96,860,742,10,260,190,shell)
    guard_ = [(s*112,742,700),(s*124,790,672),(s*122,850,640),(s*98,930,616)]
    for (a,b),t in zip(zip(guard_,guard_[1:]),range(3)):
        rod(a,b,4,shell,12)
    for v in (780,840,900):
        cross(s*84,v,738,3)
plate([(-96,742),(96,742),(96,960),(-96,960)],748,10,shell)
box(-42,800,744,50,34,8,panel,3,bevel=1)
label(-42,792,744,'CABIN PRESS',4,white)
box(38,806,744,64,44,8,panel,3,bevel=1)
label(38,794,744,'BRAKE',4.4,white)
for i in range(5):
    box(0,846+i*11,745,120,6,5,black,1)

build('Tomcat instruments','models/interior/tomcat_front.glb','Tomcat',(-.512,-.96))

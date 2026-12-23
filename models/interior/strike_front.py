"""F-15E front instrument panel, glareshield, HUD frame, up-front controller and quarter panels.

Run from repo root in Blender.
"""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

# Black units on pale grey boards, with lavender keys.
for coat,rgb in [(frame,'4c5257'),(rim,'4a4c4c'),(panel,'2a2c2d'),(hood,'222324'),(key,'b4b4c2'),(black,'0f1011'),(boot,'18191a')]:
    recolor(coat,rgb)
shell = paint('Phosphate', '848d95', .10, .10, .68)
pale = paint('Knobs', 'c3c5c8', .16, .1, .5)
tin = paint('Unit frame', '3a3c38', .11, .15, .6)
orange = paint('Danger orange', 'd98a26', .4)
wine = paint('Handle plastic', '53201f', .10, .05, .5)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'd2402c'
PANEL = 742  # Front of the instrument boards.


def sign(x, y, z, w, h, word, size, name, rgb, back=black):
    """Dark light whose legend burns in its own colour."""
    cap(x,y,z,w,h,'',3,back,white,4)
    label(x,y,z-4,word,size,lamp(name,rgb))


def danger(x, y, z, w, h, angle=0, color=yellow):
    """Broad diagonal stripes, as on every emergency control."""
    c, s = cos(angle), sin(angle)
    box(x,y,z,w,h,1,color,angle=angle)
    step, u = 15, -w/2-h*.7
    while u < w/2:
        points = [(max(-w/2,min(w/2,a)),b) for a,b in [(u,h/2),(u+7,h/2),(u+7+h*.7,-h/2),(u+h*.7,-h/2)]]
        # Cut the ends so that a stripe never leaves the plate.
        whole = u >= -w/2 and u+7+h*.7 <= w/2
        if whole:
            plate([(x+a*c-b*s,y+a*s+b*c) for a,b in points],z-.25,.3,boot)
        else:
            low, high = -w/2, w/2
            cut = []
            for k in range(9):
                b = h/2-h*k/8
                left = u+h*.7*k/8
                cut.append((max(low,min(high,left)),max(low,min(high,left+7)),b))
            for (l0,r0,b0),(l1,r1,b1) in zip(cut,cut[1:]):
                if r0-l0 > .3 or r1-l1 > .3:
                    quad = [(l0,b0),(max(r0,l0+.01),b0),(max(r1,l1+.01),b1),(l1,b1)]
                    plate([(x+a*c-b*s,y+a*s+b*c) for a,b in quad],z-.25,.3,boot)
        u += step


def grip(x, y, z, r, long, color=pale, name=None, angle=0):
    """Tall ribbed knob with its index line."""
    disc(x,y,z-2,r+1.8,black,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.86,color,28,r)
    for i in range(14):
        a = tau*(i+.5)/14
        box(x+r*.93*cos(a),y+r*.93*sin(a),z-long*.62,1.5,2,long*.55,color,angle=a)
    u, v = way(angle)
    line(x,y,x+u*r*.78,y+v*r*.78,z-long-.4,boot,1.3)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


# --- Structure -------------------------------------------------------------------------
HOOD = [(0,118),(122,120),(216,134),(286,156),(324,184),(348,224),(368,262),(398,304),(404,332),(386,402)]
half = [(0,126),(120,128),(212,142),(281,163),(317,190),(341,229),(361,266),(389,308),(394,332),(376,400),(366,400),(366,650),(242,650),(242,514),(0,514)]
for s in (-1,1):
    plate([(s*x,y) for x,y in half],PANEL,24,shell)
    # Return of the board into the footwell, and rivets along its edges.
    box(s*171,517,PANEL+2,142,6,60,shell)
    box(s*239,584,PANEL+2,6,132,60,shell)
    for i in range(9):
        disc(s*(108+i*15.5),509,PANEL-.8,1.9,rim,2)
    for i in range(8):
        disc(s*361,416+i*32,PANEL-.8,2.6,rim,2)

arch = [(-x,y) for x,y in HOOD[:0:-1]]+HOOD
profiles = []
for z,k,drop in [(676,1.01,0),(700,1.0,0),(742,1,-2),(840,.93,-7),(920,.82,-10),(1000,.68,-13)]:
    lower = [(x-max(-1,min(1,x/300))*8,y+(8 if abs(x) < 300 else 4)) for x,y in reversed(arch)]
    profiles.append([(x*k,y+drop,z) for x,y in arch+lower])
loft(profiles,hood,True)
for s in (-1,1):
    # Rolled rubber edge that catches the light.
    for (x,y),(a,b) in zip(HOOD,HOOD[1:]):
        rod((s*x,y+4,675),(s*a,b+4,675),4.4,hood,12)

# --- Head-up display -------------------------------------------------------------------
# The combiner: one wide clear pane with cut corners.
PANE = [(-76,116),(76,116),(138,99),(176,-84),(86,-118),(-86,-118),(-176,-84),(-138,99)]
deep = lambda y: 784-(120-y)*.2414
loft([[(x,y,deep(y)+d) for x,y in PANE] for d in (0,2.4)],glass)
edge = paint('Glass edge', '2b4a4c', .10, .1, .3)
for (x,y),(a,b) in zip(PANE,PANE[1:]+PANE[:1]):
    rod((x,y,deep(y)+1),(a,b,deep(b)+1),1.5,edge,8)
for s in (-1,1):
    # Black arms that hold its lower corners.
    path = [(153.5,16),(139.5,99),(76,117)]
    for (x,y),(a,b) in zip(path,path[1:]):
        strut = []
        for u,v,w in ((x,y,3.6 if y < 50 else 6),(a,b,6)):
            strut.append([(s*(u-w),v,deep(v)-6),(s*(u+w*.4),v,deep(v)-6),(s*(u+w*.4),v,deep(v)+9),(s*(u-w),v,deep(v)+9)])
        loft(strut,hood)
    rod((s*138,99,deep(99)-7),(s*138,99,deep(99)+10),6,hood,16)
    for x,y in ((149,42),(143,78),(106,108)):
        bolt(s*x,y,deep(y)-6,1.5)
box(0,120,752,150,7,60,hood,2)
rod((0,122,730),(0,104,730),8,boot,24)
rod((0,104,730),(0,99,730),8,boot,24,4)
box(0,121,722,64,5,26,rim,1,bevel=1)
# Round cover of the projector ahead of the glass.
for i in range(18):
    a, b = tau/2*i/18, tau/2*(i+1)/18
    rod((-70*cos(a),122-26*sin(a),850),(-70*cos(b),122-26*sin(b),850),5,hood,8)

# --- Warning lights under the glareshield ----------------------------------------------
Z = 736
sign(-224,170,Z,24,14,'EMIS\nLMT',5,'EMIS LMT',GREEN)
box(-184,170,Z-1.4,26,17,4,boot,1)
box(-184,170,Z-5,24,15,5,caution,1,bevel=.7)
label(-184,170,Z-5,'MASTER\nCAUTION',4.4,boot)
box(-140,171,Z,26,15,3,black,1)
for x,word,name,rgb in [(138,'LOW\nALT','LOW ALT',RED),(162,'TF\nFAIL','TF FAIL',RED),(192,'SAM','SAM',RED),(214,'AI','AI',RED),(238,'CAN\nUNLKD','CAN UNLKD',AMBER)]:
    sign(x,171,Z,19,13,word,4.2 if '\n' in word else 6,name,rgb)
for x in (-248,-160,262):
    bolt(x,176,PANEL,2.4)


# --- Multipurpose displays -------------------------------------------------------------
def rocker(x, y, z, up, down):
    box(x,y,z-1.4,9.6,19.6,4,boot,1)
    box(x,y,z-5,8,18,5,key,1,bevel=.7)
    plate([(x-2.2,y-4.4),(x+2.2,y-4.4),(x,y-7.6)],z-5.4,.4,boot)
    plate([(x-2.2,y+4.4),(x+2.2,y+4.4),(x,y+7.6)],z-5.4,.4,boot)


def display(x, y, z, side, pitch, w, h):
    """Square tube with five keys a side; `w` and `h` are half its case."""
    g = side/2
    box(x,y,z+8,2*w,2*h,26,boot,5)
    box(x,y,z+4,side+3,side+3,24,crt,4)
    for i in (-1,1):
        # Chamfered case around the tube.
        plate([(x-w+6,y+h*i),(x+w-6,y+h*i),(x+w,y+(h-6)*i),(x+g+1,y+(g+1)*i),(x-g-1,y+(g+1)*i),(x-w,y+(h-6)*i)],z,14,panel)
        plate([(x+w*i,y-h+6),(x+(g+1)*i,y-g-1),(x+(g+1)*i,y+g+1),(x+w*i,y+h-6)],z,14,panel)
        for j in range(-2,3):
            a, b = x+(w-9)*i, y+pitch*j
            cap(a,b,z,10.6,10.6)
            line(a-7*i,b,x+(g+3)*i,b+(-4 if j < 0 else 4 if j else 0)*.8,z-.4,white,.9)
            a, b = x+pitch*j, y+(h-9)*i
            cap(a,b,z,10.6,10.6)
            line(a,b-7*i,a+(3 if j > 0 else -3 if j else 0),y+(g+3)*i,z-.4,white,.9)
    for u,v,word,at in [(-1,1,'BRT',(13,3)),(1,1,'CONT',(-15,3)),(1,-1,'ON\n\n\nOFF',(-11,0))]:
        a, b = x+u*(w-8), y+v*(h-14)
        rocker(a,b,z,'','')
        label(a+at[0],b+at[1],z,word,4 if len(word) < 5 else 3.6,white)
    label(x-w+17,y-h+12,z,'BIT',4.4,white)
    disc(x-w+8,y-h+10,z-1,4,black,2)
    disc(x-w+8,y-h+10,z-2.6,2.7,lamp('GO','2f7d3c'),2)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        bolt(x+u*(g+4),y+v*(g+4),z,1.9)


for s in (-1,1):
    x = s*214
    display(x,284,726,144,24,100,100)
    # Carrying bar across its foot.
    for i in (-1,1):
        rod((x+i*62,382,722),(x+i*62,396,712),4.5,hood,12)
    rod((x-64,396,712),(x+64,396,712),5,hood,16)
display(0,456,728,120,20,82,88)

# --- Up-front controller ---------------------------------------------------------------
UFC = 704
box(0,220,UFC,222,190,46,panel,3,bevel=2)
box(0,132,UFC-1.4,214,9,6,tin,2,bevel=1)
corners(0,132,UFC-1.4,84,0,2.6)
for s in (-1,1):
    rod((s*104,132,UFC-3),(s*104,132,UFC+4),6,rim,20)
    disc(s*104,132,UFC-4,4,boot,2)
ROWS = [153,172,191,210,229,248]
box(0,200.5,UFC-.8,166,117,3,black,2,bevel=.6)
for y in ROWS:
    box(0,y,UFC-1.6,148,14.4,2,boot,1)
    box(0,y,UFC-1.9,143,11.8,1,crt)
for i in range(5):
    for s in (-1,1):
        cap(s*95,ROWS[i]+(1 if i < 4 else 3),UFC,12.6,12.6)
        line(s*87,ROWS[i]+1,s*80,ROWS[i]+1,UFC-1.4,white,1)
for s,word in ((-1,'R1 -O- R3'),(1,'R2 -O- R4')):
    grip(s*93,254,UFC,7.4,16)
    label(s*70,262.5,UFC,'VOL',4,white)
    label(s*70,269,UFC,word,3.4,white)
    grip(s*90,281,UFC,9,24)
    grip(s*90,281,UFC-23,6.4,12,name=None)
KEYS = [['GREC\nC/M','A\n1','N\n2','B\n3','GREC\nC/M'],['MARK','W\n4','M\n5','E\n6','I/P'],
        ['.',':\n7','S\n8','C\n9','SHF'],['A/P','CLR','-\n0','DATA','MENU']]
for j,row in enumerate(KEYS):
    for i,word in enumerate(row):
        a, b = -45+i*22.5, 266+j*13.4
        box(a,b,UFC-1,19.8,11.8,3,boot,1)
        box(a,b,UFC-4.4,18.2,10.4,5,black,1,bevel=.8)
        label(a,b,UFC-4.4,word,3.5 if '\n' in word else 4.2,white)
grip(-93,307,UFC,6,13,name='UFC',angle=40)
label(-76,307,UFC,'BRT\nMIN',3.2,white)
cap(93,307,UFC,12,10)
label(77,307,UFC,'EMIS\nLMT',3.2,white)

# Head-up display controls and the master modes.
Z = 716
box(0,339,Z,222,48,30,panel,3,bevel=1.5)
label(0,321,Z,'HUD',4.4,white)
for x,word,low in [(-94,'BRT','OFF'),(58,'VID BRT',''),(94,'CONT','OFF')]:
    grip(x,338,Z,6.4,15,angle=35)
    label(x,326.6,Z,word,3.2,white)
    label(x,348.6,Z,low,3,white)
for x,up,mid,low in [(-62,'NORM','REJ 1','REJ 2'),(-16,'DAY','AUTO','NIGHT')]:
    still(x,336,Z,1 if x < -50 else 0)
    for k,word in enumerate((up,mid,low)):
        label(x+17,329+k*7,Z,word,3.2,white)
label(-62,324.5,Z,'SYM',3,white)
disc(26,333,Z-4,3.6,red,5)
label(26,343,Z,'BIT',3.2,white)
for i,word in enumerate(('A/A','A/G','NAV','INST')):
    sign(-39+i*26,356,Z,22,8.6,word,5.2,word,GREEN)
corners(0,339,Z,105,19,2)

# --- Left column: fire lights ----------------------------------------------------------
box(-335,257,PANEL-3,40,30,6,panel,3,bevel=1)
danger(-335,257,PANEL-3.4,36,26,0,orange)
box(-335,257,PANEL-3.9,20,15,1,panel,2)
label(-335,247,PANEL-4,'DISCHARGE',3.6,white)
label(-335,267.4,PANEL-4,'TEST',3.6,white)
label(-321,257,PANEL-4,'OFF',3.2,white)
still(-335,257,PANEL-4,0)
box(-336,310,PANEL-3,44,74,6,panel,3,bevel=1)
label(-336,277,PANEL-3,'AMAD',4,white)
corners(-336,310,PANEL-3,18.6,33,1.8)


def fire(x, y, name):
    """Guarded push light split in four."""
    glow = lamp(name,'5c1a14')
    cap(x,y,PANEL-3,18,15,'',3,black,white,4)
    for u in (-1,1):
        for v in (-1,1):
            box(x+u*4.3,y+v*3.5,PANEL-7.8,7.4,6,1,glow,.6)
    label(x,y-3.5,PANEL-7.9,'FIRE',5,white)
    label(x,y+3.5,PANEL-7.9,'PUSH',5,white)


fire(-336,288,'AMAD FIRE')
label(-336,300.4,PANEL-3,'L  ENGINE  R',3.6,white)
fire(-347,312,'FIRE L')
fire(-325,312,'FIRE R')
for x,side in ((-347,'L'),(-325,'R')):
    sign(x,328,PANEL-3,19,8,'BURN THRU',3.4,'BURN '+side,RED)

# Right column: laser, autopilot and hydraulic pressure.
for i in range(3):
    box(330,238+i*11,PANEL-3,17,9,4,black,1,bevel=.6)
sign(330,272,PANEL-1,19,10,'LASER\nARMED',3.6,'LASER ARMED',AMBER)
sign(350,272,PANEL-1,16,10,'A/P',4.6,'AP',GREEN)
psi = lambda v: 130+v*60
for x,y,word,name in [(346,302,'UTIL','HYD UTIL'),(331,336,'PC1','HYD PC1'),(361,336,'PC2','HYD PC2')]:
    box(x,y,PANEL-4,30,31,8,panel,4,bevel=1)
    well(x,y+1.4,PANEL-5,11)
    scale_marks(x,y+1.4,PANEL-5.9,10.8,psi,range(5),[i/2 for i in range(9)],.7,white)
    label(x,y-13,PANEL-4,word,3,white)
    for i in (0,2,4):
        u,v = way(psi(i))
        label(x+u*6.4,y+1.4+v*6.4,PANEL-5.6,str(i),3.4,white)
    needle(name,x,y+1.4,PANEL-7.4,10.4,.25,1.4)

# --- Flight instruments ----------------------------------------------------------------
Z = 740


def dial(x, y, title='', f=None, majors=(), minors=(), words=(), size=5.4, legends_=(), r=22):
    """Round instrument in its square case."""
    box(x,y,Z-4,51,51,16,tin,5,bevel=1.5)
    corners(x,y,Z-4,21.4,21.4,2)
    well(x,y,Z-5.5,r,boot)
    if f:
        scale_marks(x,y,Z-6.4,r-.4,f,majors,minors,.9,white,.18)
    for value,word in words:
        u,v = way(f(value))
        label(x+u*r*.63,y+v*r*.63,Z-6.1,word,size,white)
    for dy,word,s in legends_:
        label(x,y+dy,Z-6.1,word,s,white)
    if title:
        needle(title,x,y,Z-9,r*.94)


def table(points):
    def turn(v):
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return turn


knots = table([(0,0),(100,60),(150,105),(200,150),(300,205),(400,245),(500,275),(600,300),(700,322),(800,342)])
dial(-256,424,'SPEED',knots,[100,150,200,300,400,500,600,700,800],range(60,800,20),
     [(100,'1'),(150,'1.5'),(200,'2'),(300,'3'),(400,'4'),(500,'5'),(600,'6'),(800,'8')],4.8,[(-3,'KNOTS',3),(1.4,'X 100',2.6)])
dial(-204,424)
grip(-186,442,Z-4,3.4,9)
dial(-152,424,'ALTITUDE',lambda v:v*36,range(10),[i/5 for i in range(50)],[(i,str(i)) for i in range(10)],5,[(5.4,'ALT',3)])
box(-152,417.4,Z-6.8,22,7.4,1,black)
box(-152,434.6,Z-6.8,14,5.2,1,black)
alpha = lambda v: 270-v*7.6
dial(-256,476,'ALPHA',alpha,range(0,46,10),range(0,46,2),[(i,str(i)) for i in range(0,41,10)],5.4,[(-6,'ANGLE OF',2.8),(-2.4,'ATTACK',2.8)])
rate = lambda v: 270+v*27.5
dial(-204,476,'CLIMB',rate,range(-6,7),[i/2 for i in range(-12,13)],[(i,str(abs(i))) for i in (-6,-4,-2,0,2,4)],5,[(-5,'1000 FT PER MIN',1.8)])
# Emergency jettison: a ringed button on its striped plate.
box(-147,477,Z-4,52,52,16,panel,3,bevel=1)
danger(-147,483,Z-4.4,48,32)
label(-147,501,Z-4.6,'EMERG JETT',4.6,boot)
box(-147,501,Z-4.4,48,6,1,yellow)
ring(-143,474,Z-12,16,5,yellow,10)
for i in range(16):
    a = i*tau/16
    plate([(-143+r*cos(a+b),474+r*sin(a+b)) for r,b in [(11.2,-.10),(16,.02),(16,.2),(11.2,.08)]],Z-12.6,.5,boot)
disc(-143,474,Z-16,10.6,yellow,14)
label(-143,474,Z-16,'PUSH TO\nJETT',3.6,boot)

dial(118,424,None,lambda v:v*6,range(0,60,5),range(60),[(i*5,str(i)) for i in range(1,13)],4.4)
for name,r,w,z,color in [('HOUR',12.6,2.4,8,white),('MINUTE',19.6,1.7,9,white),('SECOND',20.8,.8,10,yellow)]:
    needle(name,118,424,Z-z,r,.2,w,color,.1)
cabin = lambda v: 180+v*5.8
dial(118,476,'CABIN',cabin,range(0,51,10),range(0,51,2),[(i,str(i)) for i in range(0,51,10)],5.2,[(3.4,'PRESS ALT',2.8),(7,'X 1000',2.6)])

# --- Armament and master arm -----------------------------------------------------------
box(-310,448,PANEL-4,54,122,18,panel,4,bevel=1.5)
corners(-310,448,PANEL-4,22.6,56.6,2)
label(-310,394,PANEL-4,'ARMT',4.6,white)
for a,word in [(-62,'OFF'),(-22,'MAN\nRET'),(22,'ALTN\nREL'),(62,'SEL JETT\nCOMBAT'),(95,'A/A'),(125,'A/G')]:
    u,v = way(a)
    label(-314+u*(24 if a > 40 else 18),424+v*18,PANEL-4,word,2.9,white)
    line(-314+u*11.6,424+v*11.6,-314+u*14.4,424+v*14.4,PANEL-4.4,white,.8)
grip(-314,424,PANEL-4,10.4,16)
disc(-314,424,PANEL-24,6.8,red,6)
label(-314,424,PANEL-24,'JETT',4,white)
label(-310,454,PANEL-4,'MASTER',4.8,white)
label(-310,460.4,PANEL-4,'ARM',4,white)
lever('ARM',-310,476,PANEL-4)
label(-310,494,PANEL-4,'SAFE',4.4,white)

# --- Right: data transfer slot, engine display and fuel --------------------------------
box(238,404,PANEL-3,158,17,16,panel,3,bevel=1)
box(250,405,PANEL-3.8,84,9,2,black,1)
box(190,405,PANEL-6,26,10,5,tin,1,bevel=.8)
label(190,405,PANEL-6,'PUSH REL',4,white)
label(250,398.4,PANEL-3,'DTM RECEPTACLE',3.2,white)
for x in (166,310):
    bolt(x,404,PANEL-3,2.2)
Z = 734
box(200,462,Z,108,90,22,tin,3,bevel=1.5)
corners(200,462,Z,47.6,38.6,2.8)
plate([(158,424),(242,424),(248,430),(248,494),(242,500),(158,500),(152,494),(152,430)],Z-1,3,crt)
box(298,462,Z,78,92,22,tin,3,bevel=1.5)
corners(298,462,Z,33.4,40.4,2.2)
label(298,421,Z,'FUEL QTY',4,white)
well(298,446,Z-1.5,21)
fuel = lambda v: 240+v*17.142857
scale_marks(298,446,Z-2.4,20.6,fuel,range(0,15,2),range(15),.9,white)
for i in range(0,15,2):
    u,v = way(fuel(i))
    label(298+u*14,446+v*13.4,Z-2.1,str(i),4,white)
label(298,440.6,Z-2.1,'INTL',3.2,white)
label(298,451,Z-2.1,'LBS/1000',2.4,white)
needle('FUEL',298,446,Z-5,19.4)
first = len(faces)
u,v = way(fuel(3))
plate([(298+u*23.4-v*2.4,446+v*23.4+u*2.4),(298+u*23.4+v*2.4,446+v*23.4-u*2.4),(298+u*19.4,446+v*19.4)],Z-5.6,.6,white)
box(298,477,Z-1,58,23,3,crt,2,bevel=.6)
label(298,478,Z-1,'TOTAL LBS',2.6,white)
label(280,481.6,Z-1,'LEFT',2.6,white)
label(316,481.6,Z-1,'RIGHT',2.6,white)
label(330,426,Z,'BINGO',2.8,white)
grip(330,436,Z,4.6,11,angle=90)
for a,word in [(-105,'BIT'),(-75,'FEED'),(-45,'INTL\nWNG'),(45,'EXT\nWNG'),(75,'EXT CTR'),(105,'CONF TANK')]:
    u,v = way(a)
    label(298+u*24,501+v*9,Z,word,2.4,white)
grip(298,499,Z,7.4,15,angle=-75)

# --- Lower left: landing gear and pitch ratio ------------------------------------------
Z = PANEL-4
box(-331,584,Z,66,128,18,panel,3,bevel=1.5)
corners(-331,584,Z,28.4,59.4,2.2)
label(-331,524,Z,'WHEELS',3.2,white)
for x,y,word in [(-331,532,'NOSE'),(-343,543,'LEFT'),(-319,543,'RIGHT')]:
    sign(x,y,Z,22,9,word,5,word,GREEN)
label(-352,558,Z,'U\nP',4.4,white)
label(-352,618,Z,'D\nN',4.4,white)
label(-344,640,Z,'LDG GR',4.4,white)
box(-342,586,Z-1,11,62,3,black,3)
first = len(faces)
rod((-342,586,Z-56),(-342,586,Z-1),3.6,alloy,14)
rod((-351,586,Z-62),(-333,586,Z-62),14.6,lamp('GEAR UNSAFE','7c2a26'),32)
for x in (-352.4,-332.8):
    rod((x,586,Z-62),(x+1.2,586,Z-62),10.4,wine,24)
for x in (-346,-342,-338):
    rod((x-.5,586,Z-62),(x+.5,586,Z-62),14.9,wine,32)
moving.append(('Handle GEAR',dial_frame(-342,586,Z-1),first,len(faces)))
disc(-314,574,Z-6,5,pale,7)
label(-314,592,Z,'WARN\nTONE\nSIL',3.4,white)
well(-266,540,PANEL-3,15)
ratio = lambda v: 270+v*225
scale_marks(-266,540,PANEL-3.9,14.6,ratio,[i/5 for i in range(6)],[i/10 for i in range(11)],.8,white)
for i in range(6):
    u,v = way(ratio(i/5))
    label(-266+u*9.4,540+v*9.4,PANEL-3.6,['0','.2','.4','.6','.8','1'][i],3.2,white)
needle('PITCH RATIO',-266,540,PANEL-6,13.6,.25,1.6)
box(-268,592,Z,44,66,18,panel,3,bevel=1.5)
corners(-268,592,Z,17.6,28.6,2)
label(-268,572,Z,'AUTO',4,white)
label(-268,614,Z,'EMERG',4,white)
label(-285,592,Z,'P\nI\nT\nC\nH',3.2,white)
label(-251,592,Z,'R\nA\nT\nI\nO',3.2,white)
still(-268,592,Z,1)

# --- Lower right: jet fuel starter and parking brake -----------------------------------
box(305,584,Z,116,116,18,panel,3,bevel=1.5)
corners(305,584,Z,52.4,52.4,2.6)
label(256,584,Z,'J\nE\nT\n\nF\nU\nE\nL',4,white)
label(263,588,Z,'S\nT\nA\nR\nT\nE\nR',4,white)
rod((285,570,Z-4),(285,570,Z),14,screw,6)
rod((285,570,Z-10),(285,570,Z-4),9,rim,24)
first = len(faces)
rod((285,570,Z-30),(285,570,Z-6),4.6,alloy,16)
loft([[(285+u*w,570+v*h,Z-30-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,6,24),(6,9,30),(0,9,30)]],pale)
label(285,570,Z-39,'P\nU\nL\nL',5,boot)
moving.append(('Switch START',dial_frame(285,570,Z-6),first,len(faces)))
label(335,544,Z,'BRAKEHOLD',4.4,white)
label(335,552,Z,'ON',4,white)
label(335,592,Z,'OFF',4,white)
lever('BRAKE',335,572,Z,26)
label(305,628,Z,'CARRY-ON CARGO: NONE',2.6,ivory)

# --- Quarter panels between the instruments and the consoles ---------------------------
HINGE, SWING, WIDE = 366, .87, 176
with turned(-HINGE,PANEL,-SWING):
    plate([(-HINGE,404),(-HINGE-WIDE,404),(-HINGE-WIDE,650),(-HINGE,650)],PANEL,14,shell)
    for i in range(8):
        disc(-HINGE-8,418+i*31,PANEL-1,3.4,rim,2)
        disc(-HINGE-WIDE+8,418+i*31,PANEL-1,3.4,rim,2)
    # Arresting hook beside the stripes of the emergency gear.
    box(-448,446,PANEL-4,136,54,14,panel,4,bevel=1.5)
    corners(-448,446,PANEL-4,62,21,2.6)
    danger(-476,440,PANEL-4.6,62,22,0,orange)
    label(-476,459,PANEL-4,'EMERG LG',5,white)
    label(-412,427,PANEL-4,'UP',4,white)
    label(-412,465,PANEL-4,'DOWN',4,white)
    label(-394,446,PANEL-4,'H\nO\nO\nK',4.4,white)
    lever('HOOK',-412,446,PANEL-4)
    # Flaps: on the way above, down below.
    box(-404,508,PANEL-3,36,40,5,boot,2,bevel=1)
    sign(-404,498,PANEL-3,31,16,'FLAP',8,'FLAP MOVING',AMBER)
    sign(-404,517,PANEL-3,31,16,'FLAP',8,'FLAP',GREEN)
    box(-404,560,PANEL-2,44,48,4,panel,2,bevel=1)
    # Emergency gear: a striped tee handle.
    rod((-462,530,PANEL-5),(-462,530,PANEL),15,screw,6)
    rod((-462,530,PANEL-34),(-462,530,PANEL-5),5,rim,16)
    loft([[(-462+u*w,530+v*h,PANEL-34-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,8,27),(6,11,33),(0,11,33)]],yellow)
    for v in (-24,-12,12,24):
        line(-471,530+v+3,-453,530+v-3,PANEL-43.4,boot,3.4)
    box(-462,530,PANEL-43.6,8,26,.6,boot,1)
    label(-462,530,PANEL-43.8,'P\nU\nL\nL',5.4,yellow)
    box(-504,560,PANEL-2,44,74,4,panel,2,bevel=1)
    label(-504,536,PANEL-2,'RADIO CALL',4,white)
    label(-504,552,PANEL-2,'91-0318',7.4,white)
    label(-504,576,PANEL-2,'TIRE LIMIT\n217 KTS',4,white)

with turned(HINGE,PANEL,SWING):
    plate([(HINGE,404),(HINGE+WIDE,404),(HINGE+WIDE,650),(HINGE,650)],PANEL,14,shell)
    for i in range(8):
        disc(HINGE+8,418+i*31,PANEL-1,3.4,rim,2)
        disc(HINGE+WIDE-8,418+i*31,PANEL-1,3.4,rim,2)
    # Caution lights: a live face, two columns of ten.
    box(416,492,PANEL-6,72,124,14,panel,4,bevel=1.5)
    corners(416,492,PANEL-6,31,57,2.4)
    box(416,492,PANEL-7,60,107,3,black,1)
    screen('CAUTION',416,492,PANEL-7.6,58,104,crt)
    label(416,549.6,PANEL-6,'CAUTION',3.6,white)
    # Emergency vent.
    box(494,468,PANEL-3,50,58,8,panel,3,bevel=1)
    danger(494,457,PANEL-3.4,46,32)
    label(494,479,PANEL-3,'TURN',4.4,white)
    label(494,490,PANEL-3,'PULL',4.4,white)
    rod((494,532,PANEL-5),(494,532,PANEL),13,screw,6)
    rod((494,532,PANEL-28),(494,532,PANEL-5),5,rim,16)
    loft([[(494+u*w,532+v*h,PANEL-28-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,7,27),(6,10,33),(0,10,33)]],yellow)
    box(494,532,PANEL-37.6,8,46,.6,boot,1)
    label(494,532,PANEL-37.8,'E\nM\nE\nR\nG\n\nV\nE\nN\nT',3.6,yellow)
    # Louvred outlet of the cabin air.
    box(416,602,PANEL-3,76,62,8,panel,4,bevel=1)
    for i in range(6):
        for s in (-1,1):
            box(416+s*16,580+i*8.6,PANEL-4,28,5.4,3,black,1)
            box(416+s*16,582.6+i*8.6,PANEL-6,28,1.4,5,rim)

# --- Pedestal --------------------------------------------------------------------------
plate([(-98,544),(98,544),(98,800),(88,860),(-88,860),(-98,800)],PANEL+4,190,shell)
box(-46,584,PANEL,84,66,14,panel,3,bevel=1.5)
corners(-46,584,PANEL,38,29,2.2)
danger(-46,562,PANEL-.4,76,16)
label(-46,575,PANEL,'EMERG BK/STEER',4.4,white)
rod((-46,592,PANEL-24),(-46,592,PANEL),4,rim,14)
rod((-66,592,PANEL-28),(-26,592,PANEL-28),7,yellow,16)
label(-46,607,PANEL,'PULL',5,white)
box(46,584,PANEL,88,66,14,panel,3,bevel=1.5)
corners(46,584,PANEL,40,29,2)
for j in range(3):
    for i in range(4):
        x,y = 18+i*19, 563+j*20
        disc(x,y,PANEL-4,5,rim,6)
        disc(x,y,PANEL-8,3.4,black,5)
        label(x,y+8.6,PANEL,['AIL','STAB','RUD','CAS P','CAS R','CAS Y','FLAP','SPD BK','LG','TRIM','NLG','HUD'][j*4+i],2.8,white)
box(0,648,PANEL,150,50,14,panel,3,bevel=1.5)
label(-44,632,PANEL,'RUD PED ADJ',4.4,white)
rod((-44,652,PANEL-20),(-44,652,PANEL),4,rim,14)
rod((-62,652,PANEL-24),(-26,652,PANEL-24),6.4,pale,16)
label(36,630,PANEL,'CABIN AIR',4.4,white)
for i in range(4):
    box(36,640+i*8,PANEL-1,56,4.4,3,black,1)
box(0,734,PANEL,150,104,14,panel,3,bevel=1.5)
corners(0,734,PANEL,68,45,2.6)
for i in range(9):
    box(0,696+i*9.4,PANEL-1,118,5.2,3,black,1)
    box(0,699+i*9.4,PANEL-4,118,1.4,5,rim)

build('Strike instruments', 'models/interior/strike_front.glb', 'Strike', (-.512,-.96))

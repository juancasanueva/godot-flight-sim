"""F-15EX front instrument panel: the large display between its columns of small units, the
glareshield, the narrow head-up display and the keypad at its foot.

Run from repo root in Blender.
"""
from math import cos, sin, tau
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_front import *

# Everything is charcoal here; only the keys beside the large display stay lavender.
for coat,rgb in [(shell,'41454a'),(panel,'2b2d30'),(frame,'3a3e42'),(tin,'34373a'),(pale,'8d9094'),(key,'8f93ab'),(rim,'55585a')]:
    recolor(coat,rgb)
cowl(540)

# --- Head-up display -------------------------------------------------------------------
deep = lambda y: 784-(120-y)*.2414
SIDE, SHOULDER, CROWN = 104, -86, -114
crown = [(SIDE*i/14, CROWN+(SHOULDER-CROWN)*(i/14)**2) for i in range(-14,15)]
PANE = crown+[(SIDE,126),(-SIDE,126)]
loft([[(x,y,deep(y)+d) for x,y in PANE] for d in (0,2.4)],glass)
edge = paint('Glass edge', '10191b', .06, .1, .3)
for (x,y),(a,b) in zip(crown,crown[1:]):
    rod((x,y,deep(y)+1),(a,b,deep(b)+1),1.7,edge,8)
    # The second combiner stands behind the first, a little higher.
    rod(*[(u*1.08,v*1.08-15,deep(v)+62) for u,v in ((x,y),(a,b))],1.9,edge,8)
for s in (-1,1):
    rod((s*SIDE*1.08,SHOULDER*1.08-15,deep(SHOULDER)+62),(s*SIDE*1.08,SHOULDER+6,deep(SHOULDER)+30),1.3,edge,8)
    # The post on each side, which spreads into a foot.
    strut = []
    for y,out in ((SHOULDER-5,5),(SHOULDER,8),(60,8),(88,11),(104,20),(112,34),(126,36)):
        z = deep(y)
        # Its depth follows the line of sight, so that it hides nothing of the glass.
        far = (z+64)/(z-7)
        strut.append([(s*u,y,v) for u,v in [(SIDE-1,z-7),(SIDE+out,z-7),((SIDE+out)*far,z+64),((SIDE-1)*far,z+64)][::s]])
    loft(strut,shell)
    box(s*(SIDE+2),SHOULDER-1,deep(SHOULDER)-9,8,9,14,alloy,1)
    for y in (-50,20,84):
        bolt(s*(SIDE+4),y,deep(y)-7,1.6)
    bolt(s*(SIDE+20),118,deep(118)-7,2.6)
box(0,130,756,262,10,110,hood,3)

# --- Keypad unit -----------------------------------------------------------------------
Z = 664
box(-8,156,Z,250,76,44,panel,4,bevel=2)
box(-121,186,Z-.6,24,18,46,boot,2)
box(14,112,Z-3,124,18,40,panel,2,bevel=1.4)
box(14,112,Z-3.4,106,10.6,2,crt)
for x,y in ((-102,124),(-86,125),(-102,170),(-82,186),(112,124),(110,146),(112,172),(80,186)):
    bolt(x,y,Z,2.5)
KEYS = [['GREC\nC/M','A\n1','N\n2','B\n3','GREC\nC/M'],['MARK','W\n4','M\n5','E\n6','I/P'],
        ['.',':\n7','S\n8','C\n9','SHF'],['AP','CLR','-\n0','DATA','MENU']]
for j,row in enumerate(KEYS):
    for i,word in enumerate(row):
        a, b = -28+i*21.2, 133.4+j*15.6
        box(a,b,Z-1,18.4,14,3,boot,2)
        box(a,b,Z-5,16.4,12.2,5,black,2,bevel=.9)
        label(a,b,Z-5,word,3.7 if '\n' in word else 4.3,white)
label(-121,124.6,Z,'DISP BRT',3.7,white)
label(-130,145,Z,'OFF',3.7,white)
grip(-121,135.4,Z,6.6,17,name='UFC')
label(-88,138.6,Z,'HUD BRT',3.7,white)
label(-96,161,Z,'OFF',3.7,white)
grip(-88,150,Z,6.6,17,angle=-10)
for x,up,low in ((-58,'R1 O R3','R1/R3\nCHAN'),(97,'R2 O R4','R2/R4\nCHAN')):
    label(x,121.6,Z,up,3.7,white)
    grip(x,132.6,Z,8.4,19,angle=40 if x < 0 else 0)
    label(x,152.6,Z,low,3.6,white)
    grip(x,170.6,Z,7,26)
for i in range(9):
    box(-108+i*25,196,Z+6,16,3,30,boot,1)

# --- Lights under the glareshield -------------------------------------------------------
Z = 736
box(-196,186,Z-1.4,28,17,4,boot,1)
box(-196,186,Z-5,26,15,5,caution,1,bevel=.7)
label(-196,186,Z-5,'MASTER\nCAUTION',4.4,boot)
for x,word,name,rgb in [(170,'LOW\nALT','LOW ALT',RED),(194,'SAM','SAM',RED),(216,'AI','AI',RED),(240,'CAN\nUNLKD','CAN UNLKD',RED)]:
    sign(x,186,Z,19,13,word,4.2 if '\n' in word else 6,name,rgb)

# --- Large display ---------------------------------------------------------------------
WIDE, TALL, MIDDLE = 483, 254, 341
Z = 727
box(0,MIDDLE,Z+10,WIDE+6,TALL+6,20,crt)
for s in (-1,1):
    box(s*(WIDE/2+5),MIDDLE,Z,10,TALL+22,24,panel,2,bevel=2)
    box(0,MIDDLE+s*(TALL/2+5.5),Z,WIDE+20,11,24,panel,2,bevel=2)
    box(s*(WIDE/2+19),MIDDLE+2,Z+4,20,TALL-10,20,boot,3)
    for i in range(10):
        # Keys that repeat the touch, each with its line to the glass.
        x, y = s*(WIDE/2+20), MIDDLE-110+i*24.4
        box(x,y-12.2,Z-3,17,2.6,10,panel,1)
        cap(x,y,Z-1,9,14,deep=6)
        line(x-2.6,y,x+2.6,y,Z-7.4,white,1)
        line(s*(WIDE/2+3),y+1,s*(WIDE/2+13),y,Z-.5,white,1)
for x in (-210,-105,0,105,210):
    bolt(x,MIDDLE+TALL/2+6,Z,1.8)
    bolt(x,MIDDLE-TALL/2-6,Z,1.8)

# --- Left column -----------------------------------------------------------------------
Z = PANEL-4
box(-322,268,Z,58,82,14,panel,3,bevel=1.2)
corners(-322,268,Z,25,37,2)
danger(-322,244,Z-.4,48,26,0,orange)
box(-322,244,Z-1,22,16,1,panel,2)
still(-322,244,Z-1,0)
label(-322,234,Z-1.1,'DISCHARGE',3.4,white)
label(-322,261,Z,'AMAD',3.6,white)
fire(-322,272,'AMAD FIRE')
label(-322,284.6,Z,'L  ENGINE  R',3.4,white)
fire(-333,296,'FIRE L')
fire(-311,296,'FIRE R')

box(-318,361,Z,92,94,18,panel,4,bevel=1.5)
corners(-318,361,Z,41,42,2.2)
label(-318,320,Z,'ARMT',4.4,white)
for a,word in [(-70,'OFF'),(-32,'MAN\nRET'),(8,'ALTN\nREL'),(48,'COMBAT'),(82,'A/A'),(112,'A/G')]:
    u,v = way(a)
    label(-327+u*(28 if a > 40 else 20),342+v*18,Z,word,3,white)
    line(-327+u*13,342+v*13,-327+u*16,342+v*16,Z-.4,white,.8)
grip(-327,342,Z,11.6,18)
disc(-327,342,Z-20,7.6,red,6)
label(-327,342,Z-20,'JETT',4.4,white)
label(-340,370,Z,'GUN\nARM',3.8,white)
label(-298,370,Z,'MASTER\nARM',3.8,white)
label(-326,398,Z,'SAFE',3.6,white)
label(-284,398,Z,'SAFE',3.6,white)
still(-340,388,Z,-1)
box(-340,394,Z-34,9,9,9,pale,1,bevel=1)
lever('ARM',-298,388,Z)

box(-318,455,Z-4,82,88,22,tin,4,bevel=1.8)
corners(-318,455,Z-4,35.6,38.6,2.4)
box(-318,447,Z-5,58,58,3,black,2,bevel=.6)
box(-318,447,Z-5.4,54,54,2,crt)
box(-330,490,Z-5,34,11,3,panel,1)
label(-330,490,Z-5,'M',4.4,white)
grip(-295,489,Z-4,5.8,13)
label(-308,489,Z-4,'PUSH\nBARO',2.7,white)
gear()

# --- Right column ----------------------------------------------------------------------
box(322,262,Z,70,60,14,panel,3,bevel=1.5)
corners(322,262,Z,30,25,2.6)
label(299,252,Z,'A/A',4.8,white)
label(299,272,Z,'A/G',4.8,white)
for x,y,word in ((317,252,'A/A'),(317,272,'A/G'),(337,252,'NAV')):
    sign(x,y,Z,17,17,word,6,word,GREEN)
box(337,272,Z-3,17,17,3,black,1)

box(316,400,Z-4,84,216,22,tin,4,bevel=1.8)
corners(316,400,Z-4,37.6,103,2.4)
box(316,388,Z-5,66,180,3,black,2,bevel=.6)
box(316,388,Z-5.4,63,177,2,crt)
box(304,494,Z-5,46,14,3,panel,1)
label(300,494,Z-5,'M',4.6,white)
arc(338,494,Z-4.4,11.4,1.6,-120,-30,white)
grip(338,494,Z-4,8,17)
starter()
quarters('20-0001')

# --- Below the large display -----------------------------------------------------------
Z = PANEL-8
box(-191,506,Z,100,46,18,panel,3,bevel=1.5)
corners(-191,506,Z,44,18,2.2)
for i,word in enumerate(('2','LC','5','RC','8')):
    x = -225+i*16
    box(x,498,Z-1,14,14,3,black,1)
    box(x,498,Z-3,11.4,11.4,3,boot,1,bevel=.6)
    label(x,510,Z,word,3.6,white)
label(-193,520,Z,'SEL JETT',4.6,white)
X, Y = -117, 504
box(X,506,Z,46,46,18,panel,3,bevel=1)
danger(X,Y-3,Z-.4,43,36)
box(X,524,Z-.4,43,7,1,yellow)
label(X,524,Z-.8,'EMERG JETT',4.6,boot)
ring(X,Y-4,Z-10,15,4.6,yellow,10)
for i in range(16):
    a = i*tau/16
    plate([(X+r*cos(a+b),Y-4+r*sin(a+b)) for r,b in [(10.6,-.10),(15,.02),(15,.2),(10.6,.08)]],Z-10.6,.5,boot)
disc(X,Y-4,Z-13,10,yellow,13)
label(X,Y-4,Z-13,'PUSH TO\nJETT',3.5,boot)

Z = PANEL-22
box(0,518,Z,184,58,26,panel,4,bevel=1.8)
corners(0,518,Z,85,23,2.6)
label(26,501,Z,'VIDEO',4.6,white)
for s in (-1,1):
    line(26+s*13,501,26+s*30,501,Z-.4,white,.9)
    line(26+s*30,501,26+s*30,505,Z-.4,white,.9)
for x,word,low in ((-4,'BAL','NVM  VID'),(56,'FLIR','OFF  BRT')):
    label(x,509,Z,word,4.4,white)
    label(x,536,Z,low,4,white)
    grip(x,523,Z,6,15,angle=40 if x < 0 else -130)
still(-66,524,Z,1)
label(-49,520,Z,'DECL 1',3.8,white)
label(-49,530,Z,'DECL 2',3.8,white)
still(-28,524,Z,0)
label(-28,537,Z,'NIGHT',3.4,white)
cap(80,503,Z,12,12,'EMIS\nLMT',3,black)
box(-7,486,Z+4,52,14,20,panel,2)
label(8,486,Z+4,'ON',3.6,white)

Z = 736
box(139,506,Z-4,50,50,16,tin,5,bevel=1.5)
corners(139,506,Z-4,21,21,2.2)
well(139,506,Z-5.5,21,boot)
cabin = lambda v: 180+v*5.8
scale_marks(139,506,Z-6.4,20.6,cabin,range(0,51,10),range(0,51,2),.9,white,.18)
for i in range(0,51,10):
    u,v = way(cabin(i))
    label(139+u*13,506+v*13,Z-6.1,str(i),5,white)
label(139,509.6,Z-6.1,'PRESS ALT',2.6,white)
label(139,513,Z-6.1,'X 1000',2.4,white)
needle('CABIN',139,506,Z-9,19.6)

# --- Pedestal --------------------------------------------------------------------------
plate([(-98,548),(98,548),(98,800),(88,860),(-88,860),(-98,800)],PANEL+4,190,shell)
box(-54,592,PANEL,76,70,14,panel,3,bevel=1.5)
corners(-54,592,PANEL,34,31,2.2)
danger(-54,566,PANEL-.4,66,14)
label(-54,578,PANEL,'EMERG BRAKE/STEER',4.2,white)
rod((-54,602,PANEL-24),(-54,602,PANEL),4,rim,14)
first = len(faces)
loft([[(-54+u*w,602+v*h,PANEL-24-d) for u,v in [(cos(i*tau/20),sin(i*tau/20)) for i in range(20)]] for d,w,h in [(9,25,6),(6,31,9),(0,31,9)]],yellow)
for x in (-77,-31):
    box(x,602,PANEL-33.4,5,12,.6,boot,1,.3)
label(-54,602,PANEL-33.2,'PULL',7,boot)
box(54,592,PANEL,76,70,14,panel,3,bevel=1.5)
corners(54,592,PANEL,34,31,2.2)
label(68,566,PANEL,'RUD PED\nADJ',4.2,white)
rod((66,594,PANEL-20),(66,594,PANEL),4,rim,14)
rod((66,594,PANEL-28),(66,594,PANEL-20),12.6,black,28)
label(66,594,PANEL-28,'PULL',5,white)
for j in range(3):
    disc(34,572+j*17,PANEL-8,3.4,black,9)
    label(34,579+j*17,PANEL,('CH 2','CH 3','CH 4')[j],3.2,white)
box(0,700,PANEL,164,134,14,panel,3,bevel=1.5)
corners(0,700,PANEL,76,60,2.6)
for s,words in ((-1,('LG','NWS','L PITOT','AOA')),(1,('FLAP','SPD BRK','R PITOT','TRIM'))):
    for i,word in enumerate(words):
        x, y = s*62, 650+i*28
        disc(x,y,PANEL-4,5.4,rim,5)
        disc(x,y,PANEL-9,3.6,black,6)
        label(x-s*20,y,PANEL,word,3.8,white)
label(0,742,PANEL,'CIRCUIT BREAKERS',4,white)
for i in range(4):
    box(0,662+i*12,PANEL-1,42,6,3,black,1)

build('Eagle instruments', 'models/interior/eagle_front.glb', 'Eagle', (-.512,-.96))

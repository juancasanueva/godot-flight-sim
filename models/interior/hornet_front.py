"""F/A-18F front instrument panel, glareshield, HUD frame and quarter panels. Run from repo root in Blender."""
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

# Flat black panels and pale keys in a gull grey tub.
for coat,rgb in [(frame,'4a525c'),(rim,'464b52'),(panel,'2a2d31'),(hood,'1f2124'),(key,'a9b1bb'),(black,'0e1012'),(boot,'17191b')]:
    recolor(coat,rgb)
shell = paint('Phosphate', '6f7e91', .10, .10, .68)
pale = paint('Knobs', '9aa6b6', .16, .06, .6)
PANEL = 742  # Front of the instrument boards.


def board(x, y, w, h, z=PANEL, color=panel, inset=6, r=2.6):
    box(x,y,z,w,h,14,color,4,bevel=1.5)
    if inset:
        corners(x,y,z,w/2-inset,h/2-inset,r)


def pointer(x, y, z, r=8, angle=0, name=None):
    """Pale knob with a raised bar and a white line that shows where it points."""
    disc(x,y,z-2,r+1.6,black,4)
    first = len(faces)
    rod((x,y,z-9),(x,y,z-2),r*.94,pale,28,r)
    for i in range(12):
        a = tau*(i+.5)/12
        box(x+r*.93*cos(a),y+r*.93*sin(a),z-8,1.4,2.2,6,pale,angle=a)
    u, v = sin(angle), -cos(angle)
    box(x,y,z-15,r*.62,r*1.84,7,pale,1.4,angle,1)
    line(x+u*r*.1,y+v*r*.1,x+u*r*.86,y+v*r*.86,z-15.4,white,1.3)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-9),first,len(faces)))


def cap(x, y, z, w, h, word='', size=3, color=None, ink=white, deep=5):
    """Square key or light in its dark frame."""
    box(x,y,z-1.4,w+1.6,h+1.6,4,boot,1)
    box(x,y,z-deep,w,h,deep,key if color is None else color,1,bevel=.7)
    if word:
        label(x,y,z-deep,word,size,ink)


# --- Structure -------------------------------------------------------------------------
half = [(0,126),(120,126),(182,134),(232,158),(276,196),(306,236),(322,276),(324,398),(334,398),(334,562),(0,562)]
for s in (-1,1):
    plate([(s*x,y) for x,y in half],756,24,panel)
    # Rail under the panel with its lightening holes.
    box(s*217,574,752,236,22,18,shell,2,bevel=1)
    for i in range(6):
        disc(s*(120+i*39),574,751.6,6.4,black,1)
        ring(s*(120+i*39),574,751,7.6,1.4,rim,1.4,28)

# Glareshield: a thick black arch that runs forward to the windscreen.
outline = [(0,117),(120,117),(186,125),(240,150),(286,190),(317,232),(334,276),(336,330),(330,392)]
arch = [(-x,y) for x,y in outline[:0:-1]]+outline
profiles = []
for z,k,drop in [(688,1,0),(742,1,-2),(840,.95,-7),(920,.86,-10),(1000,.74,-13)]:
    lower = [(x-max(-1,min(1,x/300))*11,y+(11 if abs(x) < 250 else 5)) for x,y in reversed(arch)]
    profiles.append([(x*k,y+drop,z) for x,y in arch+lower])
loft(profiles,hood,True)
for s in (-1,1):
    # Rolled edge that catches the light.
    for (x,y),(a,b) in zip(outline,outline[1:]):
        rod((s*x*.985,y+5,687),(s*a*.985,b+5,687),4.6,hood,12)

# --- Head-up display and its housing ---------------------------------------------------
box(0,140,706,178,36,60,panel,3,bevel=2)
box(0,120,700,184,5,66,rim,2,bevel=1)
box(-22,140,704.6,122,24,3,black,2,bevel=.8)
label(-22,140,704.6,'F/A-18F',4.4,ivory)
for y,name,rgb,word in [(133,'GO','2f7d3c','GO'),(146,'NO GO','8b641f','NO GO')]:
    ring(57,y,705,4.6,1.4,rim,2,28)
    disc(57,y,702.6,3.2,lamp(name,rgb),4)
    label(57,y+6.8,706,word,2.7)
still(75,136,706,1)
label(75,149,706,'BIT',3)
corners(0,140,706,83,14,2.4)
for s in (-1,1):
    # Slim black posts that lean aft with the glass.
    for z0,z1,w,mat in [(770,722,10,hood),(761,713,6,rim)]:
        strut = []
        for y,z,t in [(120,z0,1.25),(-58,z1,1)]:
            x = s*(92 if y > 0 else 101)
            strut.append([(x-w*.5*t,y,z),(x+w*.5*t,y,z),(x+w*.5*t,y,z+26*t),(x-w*.5*t,y,z+26*t)])
        loft(strut,mat)
    rod((s*96,-60,730),(s*106,-60,730),9,hood,24)
    rod((s*105.5,-60,730),(s*107,-60,730),5.4,rim,18)
    for i in range(5):
        y = 92-i*30
        bolt(s*(93+i*1.4),y,764-i*8.4-3,1.7)
    box(s*88,116,744,16,9,40,boot,2)
# The combiner: clear, with a rounded head.
pane = [(-86,116),(86,116),(93,10),(95,-50),(88,-80),(70,-100),(42,-111),(0,-115),(-42,-111),(-70,-100),(-88,-80),(-95,-50),(-93,10)]
loft([[(x,y,784-(120-y)*.2414+d) for x,y in pane] for d in (0,2.4)],glass)
# Camera with its domed top at the foot of the glass.
rod((0,120,742),(0,98,742),10.5,boot,28)
rod((0,98,742),(0,90,742),10.5,boot,28,6)
disc(0,107,731,6,crt,2)

# Angle of attack indexer beside the left post.
box(-118,72,722,24,50,20,black,4,bevel=2)
rod((-113,97,735),(-108,120,740),5,boot,14)
ring(-118,72,720.6,5,1.4,paint('AoaOnSpeed','8b641f'),1.6,28)
for v,mat in [(1,paint('AoaLow','832b25',.6)),(-1,paint('AoaHigh','2c6531',.34))]:
    # On top the green V asks for the nose down; below, the red one for the nose up.
    for u in (-1,1):
        for k in (0,4.4):
            line(-118+u*1.2,72+v*(9+k),-118+u*6,72+v*(14.6+k),721.4,mat,1.6)

# --- Warning lights under the glareshield ----------------------------------------------
Z = 736
for s in (-1,1):
    box(s*150,162,Z,96,58,16,panel,6,bevel=1.5)
    for i in range(9):
        box(s*101,142+i*5,Z-1,7,2.6,3,black)
fire = [lamp('FIRE '+c,'561a14') for c in 'LR']
for s,lit in ((-1,fire[0]),(1,fire[1])):
    cap(s*184,162,Z,24,24,'FIRE',6.6,lit,white,6)
    for y in (151.4,172.6):
        stripes(s*184,y,Z-6.2,24,3.6,0,7)
cap(-157,162,Z,23,21,'MASTER\nCAUTION',4,caution,boot,6)
cap(157,162,Z,23,21,'APU\nFIRE',5.4,lamp('APU FIRE','561a14'),white,6)
GREEN, RED, YELLOW = '1d4a28', '561a14', '6b5018'
for s,columns in [(-1,[[('L BLEED',RED),('SPD BRK',GREEN),('L BAR',RED),('LAUNCH',GREEN),('',GREEN)],
                       [('R BLEED',RED),('RCDR ON',GREEN),('XMIT',GREEN),('STBY',GREEN),('',GREEN)]]),
                  (1,[[('REC',GREEN),('JAM ON',GREEN),('DCOY ON',GREEN),('CW',RED),('MISSILE',RED)],
                      [('SAM',RED),('AI',RED),('AAA',RED),('DPLY',GREEN),('',GREEN)]])]:
    for i,column in enumerate(columns):
        x = -134+i*19 if s < 0 else 115+i*19
        for j,(word,rgb) in enumerate(column):
            cap(x,144+j*9,Z,16,6.6,'L BAR' if word == 'LAUNCH' else word,3.1,lamp(word,rgb) if word else black,white,3)


# --- Displays --------------------------------------------------------------------------
def display(x, y, z, side, pitch, low):
    """Square display with twenty keys; `low` puts its two knobs in the lower corners."""
    h = side/2
    box(x,y,z+8,side+36,side+36,24,boot,5)
    box(x,y,z+4,side+3,side+3,22,crt,1)
    for i in (-1,1):
        upper = [(-h-19,9),(-h-19,0),(-h-4,-9.5),(h+4,-9.5),(h+19,0),(h+19,9)] if i < 0 and low else \
                [(-h-19,-9.5),(-h-19,8),(-h-15,9.5),(h+15,9.5),(h+19,8),(h+19,-9.5)]
        plate([(x+a,y+(h+9.5)*i+b) for a,b in upper],z,12,panel)
        box(x+(h+9.5)*i,y,z,19,side+1,12,panel,1,bevel=1.2)
        for j in range(-2,3):
            for a,b in [(x+(h+10.5)*i,y+pitch*j),(x+pitch*j,y+(h+10.5)*i)]:
                cap(a,b,z,10,10)
                box(a,b,z-5.3,5.4,1.5,.5,boot)
            line(x+(h+1.4)*i,y+pitch*j,x+(h+4.4)*i,y+pitch*j,z-.3,white,.8)
            line(x+pitch*j,y+(h+1.4)*i,x+pitch*j,y+(h+4.4)*i,z-.3,white,.8)
    v = h+10 if low else -h-10
    for i,word in ((-1,'BRT'),(1,'CONT')):
        pointer(x+(h+10)*i,y+v,z,7,.5*i)
        label(x+(h-5)*i,y+v+(6.6 if low else -6.6),z,word,2.7,white)
    for i in (-1,1):
        bolt(x+(h+14)*i,y-(v+(4 if low else -4)),z,2.2)
    if low:
        plate([(x-44,y-h-18),(x-30,y-h-31),(x+30,y-h-31),(x+44,y-h-18)],z+1,12,panel)


for s in (-1,1):
    x = s*187
    display(x,273,726,127,20,True)
    pointer(x,186,727,6,.0,'DDI' if s < 0 else None)
    label(x-19,186,727,'NIGHT',3,white)
    label(x+19,186,727,'DAY',3,white)
    # Rubber bosses that carry the unit.
    for i in (-1,1):
        box(x+i*58,363,734,24,17,16,boot,5,bevel=2)
        rod((x+i*58,363,727),(x+i*58,363,734),6,rim,6,7)
        disc(x+i*58,363,725,3.4,boot,3)
    box(x,362,738,74,11,10,shell,2,bevel=1)
display(0,483,728,155,24,False)
# The boss of the centre display with its three jacks.
box(0,585,740,118,13,16,panel,4,bevel=1)
for i in range(-1,2):
    disc(i*17,585,737,4,rim,4)
    disc(i*17,585,736,2.4,black,2)
for s in (-1,1):
    rod((s*46,585,735),(s*46,585,742),5,rim,6,6)

# Touchscreen with its knobs.
Z = 728
box(0,232,Z+8,178,148,20,boot,5)
box(9,220,Z+4,139,109,14,crt,1)
box(-75.5,232,Z,27,148,12,panel,3,bevel=1.2)
box(83.5,232,Z,11,148,12,panel,3,bevel=1.2)
box(8,161.5,Z,142,8,12,panel,1,bevel=1.2)
box(8,290.5,Z,142,31,12,panel,1,bevel=1.2)
for y,word in [(182,'VOL'),(208,'COMM 1'),(236,'COMM 2'),(265,'VOL')]:
    pointer(-75.5,y,Z,7 if word == 'VOL' else 5.4,.7 if y < 200 else -.5)
    label(-75.5,y-11.2,Z,word,3,white)
disc(-74,295,Z-5,4.4,key,6)
label(-74,295,Z-5,'ID',3.2,boot)
for x,left,right in [(-42,'OFF','BRT'),(-5,'','CONT'),(31,'','SYM')]:
    pointer(x,294,Z,7.4,.4)
    label(x-13,303,Z,left,2.8,white)
    label(x+14,303,Z,right,2.8,white)
cap(64,294,Z,13,13,'EM\nCON',3.6,black)
corners(4,232,Z,85.5,69.5,2)

# HUD panel.
plate([(-88,311),(88,311),(88,352),(52,352),(48,382),(-52,382),(-56,352),(-88,352)],PANEL-2,14,panel)
label(0,315.5,PANEL-2,'HUD',4,white)
for x,up,low,right in [(-77,'NORM','REJ 2','REJ 1'),(-15,'DAY','NIGHT',''),(43,'W/B','OFF','VID')]:
    still(x,333,PANEL-2,1)
    label(x,322.4,PANEL-2,up,2.8,white)
    label(x,344.6,PANEL-2,low,2.8,white)
    if right:
        label(x+11.6,333,PANEL-2,right,2.4,white,tau/4)
for x,word,low in [(-45,'BRT','OFF'),(14,'BLK LVL',''),(74,'BAL','')]:
    pointer(x,334,PANEL-2,8,.6 if x < 0 else -.4)
    label(x,321.6,PANEL-2,word,2.8,white)
    label(x-8,345.6,PANEL-2,low,2.8,white)
pointer(-36,366,PANEL-2,7.4,-.7)
label(-36,354.6,PANEL-2,'AOA',2.8,white)
for x,word,right,up in [(-6,'ALT','BARO\n\nRDR',1),(26,'ATT','INS\nAUTO\nSTBY',0)]:
    still(x,366,PANEL-2,up)
    label(x,354.6,PANEL-2,word,2.8,white)
    label(x+13,366,PANEL-2,right,2.6,white)
for s in (-1,1):
    box(s*70,367,PANEL,30,28,14,boot,7,bevel=2)
    rod((s*70,367,PANEL-6),(s*70,367,PANEL),7,rim,6,8.6)
    disc(s*70,367,PANEL-8,4,rim,4)

# --- Left edge: master arm and emergency jettison --------------------------------------
Z = 738
plate([(-318,262),(-292,240),(-275,240),(-275,350),(-318,350)],Z,14,panel)
for y,word,rgb in [(249,'READY',GREEN),(259,'DISCH',YELLOW)]:
    cap(-288,y,Z,19,7.6,word,4,lamp(word,rgb),white,3)
stripes(-296,271,Z-.6,38,11)
cap(-291,271,Z-1,20,9,'FIRE\nEXTGH',3.4,yellow,boot,5)
for y,word in [(285,'A/A'),(296,'A/G')]:
    cap(-296,y,Z,22,8.6,word,5,lamp(word,GREEN),white,4)
label(-296,306.6,Z,'ARM',3.8,white)
lever('ARM',-297,322,Z)
label(-296,338,Z,'SAFE',3.8,white)
label(-281,322,Z,'M\nA\nS\nT\nE\nR',3.2,white)
box(-297,371,Z,44,38,14,panel,4,bevel=1.2)
label(-297,347,Z,'EMERG JETT',3.4,white)
ring(-297,371,Z-9,17,5,yellow,10)
for i in range(16):
    a = i*tau/16
    plate([(-297+r*cos(a+b),371+r*sin(a+b)) for r,b in [(12,-.10),(17,.02),(17,.2),(12,.08)]],Z-9.6,.5,boot)
disc(-297,371,Z-13,11.4,black,14)
label(-297,371,Z-13,'PUSH TO\nJETT',3.8,white)

# --- Right edge: seeker cooling, helmet and spin recovery ------------------------------
plate([(318,262),(292,240),(275,240),(275,330),(318,330)],Z,14,panel)
label(297,247,Z,'IR COOL',3.4,white)
still(296,263,Z,1)
label(296,252.6,Z,'ORIDE',2.8,white)
label(296,274.4,Z,'OFF',2.8,white)
label(309,263,Z,'NORM',2.8,white,tau/4)
label(297,285,Z,'HMD',3.6,white)
pointer(296,302,Z,8.6,-.6)
label(286,317,Z,'OFF',2.8,white)
label(307,317,Z,'BRT',2.8,white)
box(297,362,Z,44,60,14,panel,3)
stripes(286,362,Z-.6,56,18,tau/4,11)
label(286,341,Z-1,'SPIN RCVY',3.2,white)
box(306,362,Z-10,14,42,12,red,2,bevel=2)
stripes(306,362,Z-10.4,36,8,tau/4,9)
label(286,384,Z-1,'NORM',3.4,white)

# --- Left lower: stores to jettison, gear lights and the engine display ----------------
Z = 738
board(-303,482,50,146,Z,panel,0)
label(-303,413,Z,'SELECT JETT',3,white)
cap(-303,424,Z,17,11,'CTR',4.4,black)
for j,(a,b) in enumerate([('LI','RI'),('LM','RM'),('LO','RO')]):
    for x,word in ((-313,a),(-293,b)):
        cap(x,441+j*15,Z,16,12,word,4.6,black)
        plate([(x-4,445+j*15),(x+4,445+j*15),(x,441.6+j*15)],Z-5.4,.4,ivory)
        label(x,437.4+j*15,Z-5.1,'',3)
cap(-303,494,Z,18,8,'NOSE',4,lamp('NOSE',GREEN),white,3)
cap(-313,505,Z,17,8,'LEFT',4,lamp('LEFT',GREEN),white,3)
cap(-293,505,Z,17,8,'RIGHT',4,lamp('RIGHT',GREEN),white,3)
for j,(word,rgb) in enumerate([('FLAPS',YELLOW),('HALF',GREEN),('FULL',GREEN)]):
    cap(-303,517+j*10,Z,18,7.6,word,4,lamp(word,rgb),white,3)

Z = 730
box(-190,462,Z+7,164,120,18,boot,5)
box(-187,460,Z+4,121,95,18,crt,1)
box(-259,462,Z,24,118,12,panel,3,bevel=1.2)
box(-117,462,Z,18,118,12,panel,3,bevel=1.2)
for y,h in [(407.5,9),(514.5,13)]:
    box(-187,y,Z,122,h,12,panel,1,bevel=1.2)
for y,word in [(434,'BINGO'),(464,'MODE'),(492,'BRT')]:
    label(-259,y-10.4,Z,word,3.4,white)
    if word == 'BRT':
        pointer(-259,y,Z,6.4,.5)
    else:
        disc(-259,y,Z-6,6,key,8)
        label(-259,y,Z-6,'-  +' if word == 'BINGO' else '',4.4,boot)
corners(-190,462,Z,76,53,2.4)
board(-190,543,166,28,738,panel,0)
for x,up,right in [(-255,'VTR 1','HMD\nLDDI\nRDDI'),(-219,'VTR 2','HUD\nRDDI\nMPCD'),(-182,'CVRS','MAN\nOFF\nAUTO'),(-147,'HDG',''),(-122,'CRS','')]:
    still(x,545,738,1 if x < -170 else 0)
    label(x,533,738,up,3.2,white)
    label(x+14.6,545,738,right,2.7,white)

# --- Right lower: standby instruments ---------------------------------------------------
Z = 740
board(159,444,84,80,Z)
well(159,442,Z-3,32)
ring(159,442,Z-9,32,3,boot,6)
pointer(191,474,Z,6.6,.4)
label(127,474,Z,'TEST',3,white)
disc(127,480,Z-3,2.6,rim,4)
board(252,444,84,80,Z)
well(252,442,Z-3,34)
ring(252,442,Z-9,34.6,3,boot,6)
pointer(284,474,Z,5,-.5)


def small(x, title, f, majors, minors, words, unit, size=6):
    board(x,521,62,62,Z,panel,5,2.2)
    well(x,521,Z-1.5,24)
    scale_marks(x,521,Z-2.4,23.6,f,majors,minors,.9,white,.18)
    for value,word in words:
        u,v = way(f(value))
        label(x+u*15.6,521+v*15.6,Z-2.1,word,size,white)
    for i,part in enumerate(unit):
        label(x,521+(-5.4 if i == 0 else 7.4+(i-1)*3.6),Z-2.1,part,2.7,white)


def knots(v):
    """Hundreds of knots, stretched at the slow end."""
    return v*.36 if v < 100 else 36+(v-100)*.54 if v < 400 else 198+(v-400)*.35


small(138,'SPEED',knots,range(100,801,100),range(60,801,20),[(i*100,str(i)) for i in range(1,9)],['','KNOTS','X 100'])
small(208,'ALTITUDE',lambda v:v*36,range(10),[i/5 for i in range(50)],[(i,str(i)) for i in range(10)],['','','FT'],5.4)
box(208,513,Z-3,24,9,1,black)
box(208,531,Z-3,17,6,1,black)
rate = lambda v: 270+v*27.5
small(278,'CLIMB',rate,range(-6,7),[i/2 for i in range(-12,13)],[(i,str(abs(i))) for i in (-6,-4,-2,0,2,4)],['UP','DOWN','X 1000'],5.4)
needle('SPEED',138,521,Z-5,22.6)
needle('ALTITUDE',208,521,Z-5,22.6)
needle('CLIMB',278,521,Z-5,22.6)
pointer(230,543,Z,4,.3)
disc(116,543,Z-3,2.6,rim,4)

# --- Magnetic compass on the right windscreen arch -------------------------------------
X, Y, DEEP = 366, 392, 700
box(X,Y,DEEP+12,58,60,26,hood,8,bevel=3)
ring(X,Y,DEEP,26,4,boot,14)
disc(X,Y,DEEP+11,23,black,2)
first = len(faces)
for a in (-9.5,9.5):
    rod((X,Y+a-.6,DEEP+20),(X,Y+a+.6,DEEP+20),17.6,black,36)
rod((X,Y-9,DEEP+20),(X,Y+9,DEEP+20),17,face,36)
for i in range(36):
    start = len(verts)
    if i%3 == 0:
        label(0,-2.4,0,{0:'N',9:'E',18:'S',27:'W'}.get(i,str(i)),7,white)
    box(0,5.4,0,.8,5 if i%3 == 0 else 3,.3,white)
    for j in range(start,len(verts)):
        a,b,_ = verts[j]
        turn = i*tau/36-a/17.3
        verts[j] = (X-17.4*sin(turn),Y+b,DEEP+20-17.4*cos(turn))
moving.append(('Needle COMPASS',Matrix.Translation((X*.001,(DEEP+20)*.001,-Y*.001)),first,len(faces)))
line(X,Y-14,X,Y+14,DEEP+1.4,yellow,1)
for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    bolt(X+u*23,Y+v*24,DEEP+12,2.2)
rod((X+20,Y-20,DEEP+26),(X+70,Y-26,DEEP+10),6,hood,14)

# --- Quarter panels between the instruments and the consoles ---------------------------
HINGE, SWING, WIDE = 335, .87, 190


def vent(x):
    """Louvred outlet of the cabin air."""
    plate([(x-19,408),(x+19,408),(x+23,560),(x-23,560)],PANEL-6,14,shell)
    plate([(x-13,415),(x+13,415),(x+17,553),(x-17,553)],PANEL-7,2,black)
    for i in range(5):
        k = -10+i*5
        plate([(x+k*.8-.9,417),(x+k*.8+.9,417),(x+k*1.2+1.1,551),(x+k*1.2-1.1,551)],PANEL-10,4,white if i%2 else rim)


with turned(-HINGE,PANEL,-SWING):
    plate([(-HINGE,398),(-HINGE-WIDE,386),(-HINGE-WIDE,642),(-HINGE,642)],PANEL,14,shell)
    vent(-361)
    box(-454,464,PANEL-4,132,142,14,panel,4,bevel=1.5)
    corners(-454,464,PANEL-4,60,65,2.6)
    Z = PANEL-4
    # Landing gear handle with the light in its wheel.
    label(-410,404,Z,'LDG GEAR',4.4,white)
    label(-410,411,Z,'UP',3.6,white)
    label(-410,482,Z,'DN',3.6,white)
    box(-410,446,Z-1,11,58,3,black,3)
    first = len(faces)
    rod((-410,446,Z-50),(-410,446,Z-1),3.4,alloy,14)
    rod((-417,446,Z-55),(-403,446,Z-55),12.6,lamp('GEAR UNSAFE','a08c84'),28)
    for x in (-418.4,-402.8):
        rod((x,446,Z-55),(x+1.2,446,Z-55),8.6,alloy,20)
    moving.append(('Handle GEAR',dial_frame(-410,446,Z-1),first,len(faces)))
    # Launch bar, flaps and approach switches.
    for x,y,up,mid,low,on in [(-446,424,'EXTEND','L BAR','RETRACT',-1),(-496,424,'LDG LIGHT','','OFF',1),(-496,466,'ANTI SKID','','OFF',1),(-496,508,'FIELD','HOOK BYP','CARRIER',1)]:
        label(x,y-15,Z,up,3.4,white)
        label(x,y+15,Z,low,3.4,white)
        label(x+13,y,Z,mid,2.7,white,tau/4)
        still(x,y,Z,on)
    label(-452,455,Z,'FLAP',4.2,white)
    for y,word in [(462,'AUTO'),(470,'HALF'),(478,'FULL')]:
        label(-464,y,Z,word,3.2,white)
    lever('FLAP',-448,470,Z,26)
    # Selective jettison: a dial around a red push button.
    pointer(-442,512,Z,15,0)
    disc(-442,512,Z-21,9.4,red,8)
    label(-442,512,Z-21,'JETT',5,white)
    for a,word in [(-75,'L FUS'),(-38,'SAFE'),(0,'R FUS'),(38,'RACK'),(75,'STORES')]:
        u,v = way(a)
        label(-442+u*25,512+v*21,Z,word,3,white)
    # Emergency and parking brake: a black pull on its striped plate.
    stripes(-440,574,PANEL-4,146,54)
    box(-440,574,PANEL-7,112,34,4,black,3)
    label(-476,574,PANEL-7,'EMERG\nPARK\nBRK',5,white)
    label(-404,566,PANEL-7,'PULL',4,white)
    lever('BRAKE',-438,576,PANEL-7,30)
    disc(-404,582,PANEL-12,6,rim,6)
    # Brake pressure.
    well(-496,620,PANEL-2,14)
    scale_marks(-496,620,PANEL-2.9,13.6,lambda v:-120+v*60,range(0,5),[i/2 for i in range(9)],.7)
    needle('BRAKE PRESSURE',-496,620,PANEL-5,12.6,.2,1.6)

with turned(HINGE,PANEL,SWING):
    plate([(HINGE,398),(HINGE+WIDE,386),(HINGE+WIDE,642),(HINGE,642)],PANEL,14,shell)
    vent(361)
    box(454,516,PANEL-4,132,246,14,panel,4,bevel=1.5)
    corners(454,516,PANEL-4,60,117,2.6)
    Z = PANEL-4
    # Arresting hook: the handle is a small hook, with a red light above it.
    cap(410,408,Z,24,11,'HOOK',5.4,lamp('HOOK','561a14'),white,4)
    box(410,456,Z-1,12,66,3,black,3)
    first = len(faces)
    rod((410,456,Z-40),(410,456,Z-1),3.4,alloy,14)
    box(410,451,Z-47,13,34,9,white,3,bevel=2)
    box(404,472,Z-47,24,11,9,white,4,bevel=2)
    label(410,450,Z-47,'H\nO\nO\nK',5.4,boot)
    moving.append(('Handle HOOK',dial_frame(410,456,Z-1),first,len(faces)))
    label(410,496,Z,'DN',3.6,white)
    # Landing checklist.
    box(470,436,Z-1.4,86,62,2,black,2)
    for i,word in enumerate(['LANDING CHECKLIST','WHEELS','FLAPS','HOOK','ANTI SKID','HARNESS','DISPENSER']):
        label(470,411+i*8.4,Z-1.4,word,4.6 if i else 5,white)
    # Wing fold and avionics cooling.
    label(444,480,Z,'WINGFOLD',3.8,white)
    label(444,520,Z,'SPREAD',3.2,white)
    label(430,501,Z,'HOLD',2.8,white,-tau/4)
    still(444,501,Z,-1)
    label(490,480,Z,'AV COOL',3.8,white)
    label(490,486,Z,'NORM',3,white)
    label(490,520,Z,'EMERG',3.2,white)
    still(490,501,Z,1)
    # Hydraulic pressure, thousands of pounds per square inch.
    well(414,544,Z-1.5,20)
    psi = lambda v: 215+v*58
    scale_marks(414,544,Z-2.4,19.4,psi,range(6),[i/2 for i in range(11)],.8)
    for i in range(6):
        u,v = way(psi(i))
        label(414+u*12,544+v*12,Z-2.1,str(i),4.6,white)
    label(414,556,Z-2.1,'HYD PRESS',2.6,white)
    needle('HYD L',414,544,Z-4.6,18.6,.25,1.7)
    needle('HYD R',414,544,Z-6,18.6,.25,1.7)
    # Caution lights: a live face.
    box(476,560,Z-3,80,58,6,black,3,bevel=1)
    screen('CAUTION',476,560,Z-3.6,74,52,crt)
    label(454,602,Z,'CAUTION LIGHTS',4,white)
    still(414,616,Z,1)
    label(414,601,Z,'CABIN',3.2,white)

# --- Pedestal --------------------------------------------------------------------------
plate([(-101,592),(101,592),(101,820),(92,870),(-92,870),(-101,820)],PANEL+2,180,shell)
board(0,712,186,232,PANEL,panel,6)
stripes(-62,634,PANEL-.8,54,44)
label(-62,617,PANEL-1.4,'ECM JETT',4,white)
cap(-62,638,PANEL-1,20,17,'JETT\nSEL',5,black)
box(30,634,PANEL-1,116,46,8,black,3,bevel=1)
for x,word,mid in [(-8,'JAMMER','ON'),(28,'RWR',''),(66,'DISPENSER','ON')]:
    label(x,616,PANEL-1,word,3.8,white)
    label(x-11,634,PANEL-1,mid,2.8,white)
    label(x,653,PANEL-1,'OFF',3.2,white)
    if word == 'DISPENSER':
        lever('DISPENSER',x,635,PANEL-1)
    else:
        still(x,635,PANEL-1,1)
# Clock, then the cabin altimeter.
board(52,694,62,62,PANEL-2,panel,5,2.2)
well(52,694,PANEL-3.5,24)
scale_marks(52,694,PANEL-4.4,23.6,lambda v:v*6,range(0,60,5),range(60),.9,white)
for i in range(1,13):
    u,v = way(i*30)
    label(52+u*15.4,694+v*15.4,PANEL-4.1,str(i),4.6,white)
for name,r,w,z,color in [('HOUR',14,2.6,6,white),('MINUTE',21,1.9,7,white),('SECOND',22.6,.9,8,yellow)]:
    needle(name,52,694,PANEL-z,r,.2,w,color,.1)
board(52,760,62,62,PANEL-2,panel,5,2.2)
well(52,760,PANEL-3.5,24)
cabin = lambda v: 210+v*6
scale_marks(52,760,PANEL-4.4,23.6,cabin,range(0,51,10),range(0,51,2),.9,white)
for i in range(0,51,10):
    u,v = way(cabin(i))
    label(52+u*15,760+v*15,PANEL-4.1,str(i),5,white)
label(52,752,PANEL-4.1,'CABIN',2.8,white)
label(52,770,PANEL-4.1,'PRESS ALT',2.6,white)
needle('CABIN',52,760,PANEL-7,22.4)
label(-72,752,PANEL,'RUD\nPED\nADJ',4,white)
box(-72,790,PANEL-10,14,40,12,alloy,3,bevel=2)
label(-32,742,PANEL,'AUX REL',3.6,white)
still(-32,760,PANEL,1)
label(-32,778,PANEL,'NORM',3.2,white)
box(-34,696,PANEL-1,50,60,3,black,3)
for i,word in enumerate(['CATAPULT','T/O  44000','TRIM  4 - 19','FLAPS HALF','HARNESS']):
    label(-34,674+i*10.6,PANEL-1,word,4.6,ivory)

build('Hornet instruments', 'models/interior/hornet_front.glb', 'Hornet', (-.512,-.96))

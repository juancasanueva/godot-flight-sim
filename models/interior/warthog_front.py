"""A-10C instrument panel, glareshield, keypad and HUD frame. Run from repo root in Blender."""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

# The jet's own dark, brownish grey instead of the blue-grey of the kit.
for coat,rgb in [(frame,'716c65'),(rim,'57524d'),(panel,'484440'),(hood,'2f2d2b'),(key,'9b968d')]:
    recolor(coat,rgb)
green = paint('Arc green', '35b35c', .30, .0)
amber = paint('Arc amber', 'e9a62a', .30, .0)
warn = paint('Arc red', 'e2402c', .36, .0)
steering = paint('Steering bars', 'f2d43a', .55, .0)
shell = paint('Phosphate', '77736c', .10, .12, .66)
maroon = paint('Molded resin', '4a2a2c', .10, .02, .7)
PANEL = 752  # Front of the instrument boards.


def way(degrees):
    """Clockwise from the top of a dial."""
    return sin(radians(degrees)), -cos(radians(degrees))


def arc(x, y, z, r, w, a, b, color):
    steps = max(2, int(abs(b-a)/6))
    start = len(verts)
    for i in range(steps+1):
        u, v = way(a+(b-a)*i/steps)
        verts.extend([(x+u*r,y+v*r,z), (x+u*(r-w),y+v*(r-w),z)])
    for i in range(0, 2*steps, 2):
        face_ids((start+i,start+i+1,start+i+3,start+i+2), color)


def stripes(x, y, z, w, h, angle=0, step=9):
    """Yellow and black danger border."""
    box(x,y,z,w,h,1,yellow,angle=angle)
    c, s = cos(angle), sin(angle)
    u = -w/2
    while u+step*.5+h*.7 < w/2:
        corners_ = [(u,h/2),(u+step*.5,h/2),(u+step*.5+h*.7,-h/2),(u+h*.7,-h/2)]
        plate([(x+a*c-b*s,y+a*s+b*c) for a,b in corners_],z-.25,.3,boot)
        u += step


def board(x, y, w, h, z=PANEL, color=panel, inset=7):
    box(x,y,z,w,h,14,color,4,bevel=1.5)
    if inset:
        corners(x,y,z,w/2-inset,h/2-inset,2.8)


def lever(name, x, y, z, long=22):
    """A lever that Godot leans: up is on."""
    disc(x,y,z-1,7.5,boot)
    rod((x,y,z-4),(x,y,z),5.6,alloy,6,6.6)
    disc(x,y,z-5,3.6,black)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-4),3.2,screw,14,2.0)
    rod((x,y,z-long-7),(x,y,z-long),4.1,alloy,16,4.1)
    disc(x,y,z-long-8,3.3,alloy,1)
    moving.append(('Switch '+name,dial_frame(x,y,z-4),first,len(faces)))


def still(x, y, z, up):
    disc(x,y,z-1,7.5,boot)
    rod((x,y,z-4),(x,y,z),5.6,alloy,6,6.6)
    d = -6*up
    rod((x,y+d,z-24),(x,y,z-4),3.2,screw,14,2.0)
    rod((x,y+d*1.3,z-30),(x,y+d,z-24),4.1,alloy,16)


def needle(name, x, y, z, r, tail=.24, w=2.4, color=white, hub=.15):
    first = len(faces)
    plate([(x-w*.55,y+r*tail),(x+w*.55,y+r*tail),(x+w*.5,y-r*.62),(x,y-r*.94),(x-w*.5,y-r*.62)],z,.8,color)
    if hub:
        disc(x,y,z-1.2,r*hub,rim,2)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def scale_marks(x, y, z, r, f, majors, minors, w=.95, color=ivory, long=.17):
    for value in minors:
        u, v = way(f(value))
        line(x+u*r*.92,y+v*r*.92,x+u*r,y+v*r,z,color,w*.55)
    for value in majors:
        u, v = way(f(value))
        line(x+u*r*(1-long),y+v*r*(1-long),x+u*r,y+v*r,z,color,w)


def well(x, y, z, r, collar=rim):
    """Bezel, wall and black face of a round instrument."""
    disc(x,y,z,r+3.4,collar,5)
    ring(x,y,z-1.6,r+3.4,2.6,boot,3)
    disc(x,y,z-.7,r+.9,face,4)


# --- Structure -------------------------------------------------------------------------
half = [(0,212),(338,212),(350,246),(430,452),(430,662),(338,662),(300,640),(224,626),(0,626)]
for s in (-1,1):
    plate([(s*x,y) for x,y in half],766,26,shell)
    # Lip under the panel with its row of stiffeners.
    box(s*226,640,756,250,9,60,shell,2,bevel=1)
    for i in range(9):
        box(s*(112+i*25),652,768,4,30,40,rim)
    rod((s*350,246,764),(s*430,452,764),4,boot)
    rod((s*430,452,764),(s*430,662,764),4,boot)

# Glareshield: the padded top runs forward to the windscreen, the brows hang in front.
for s in (-1,1):
    outline = [(0,191),(300,191),(322,195),(341,206),(352,224),(354,240)]
    near, far = 712, 1010
    profiles = []
    for z,k,drop in [(near,1,0),(760,1,-3),(860,.93,-9),(940,.83,-14),(far,.72,-18)]:
        lower = [(x,y+9) for x,y in reversed(outline)]
        profiles.append([(s*x*k,y+drop,z) for x,y in (outline+lower)[::s]])
    loft(profiles,hood,True)
    # Striped brow with its own control.
    brow = [(160,192),(300,192),(322,196),(340,207),(350,222),(353,240),(300,232),(160,232)]
    plate([(s*x,y) for x,y in brow],700,16,black)
    stripes(s*231,195.4,699.6,138,5.2)
    stripes(s*231,229,699.6,138,5.2)
    stripes(s*326,234.6,699.6,50,5.2,s*.15)
    for (x,y),(a,b) in zip(brow[1:5],brow[2:6]):
        stripes(s*(x+a)/2,(y+b)/2+2.4,699.6,hypot(a-x,b-y)+2,5,atan2(b-y,s*(a-x)) if s>0 else atan2(-(b-y),x-a+2*(a-x)))
for x,y in [(-190,211),(-318,212),(186,211),(300,211)]:
    bolt(x,y,700,3)
label(-226,212.4,700,'EXT\nSTORES\nJETT',5.6,white)
ring(-268,211,696,13.5,3.2,alloy,8)
disc(-268,211,697,11,black,5)
disc(-268,211,689,8,red,9)
label(243,212.4,700,'FIRE\nEXTING\nDISCH',5.6,white)
for i in (-1,1):
    plate([(215+i*4,205),(215+i*4,199),(215+i*13,202)],699.6,.4,white)
disc(215,214,697,7,boot,4)
rod((211,214,684),(215,214,697),3.4,alloy,14)

# Fire handles, and the scuffed covers between them.
for x,word,lit in [(-116,'< L ENG >','FIRE L'),(0,'< APU >','FIRE APU'),(116,'< R ENG >','FIRE R')]:
    glow = lamp(lit,'561a14')
    box(x,197,693,72,19,14,black,3,bevel=2)
    box(x,197,686,67,11,10,glow,2,bevel=2)
    stripes(x,189.4,692.4,68,3.6)
    stripes(x,204.6,692.4,68,3.6)
    label(x-24,197,686,'FIRE',7,white)
    label(x,197,686,word,5.4,white)
    label(x+24,197,686,'PULL',7,white)
for x in (-58,58):
    box(x,197,690,40,21,22,screw,2,bevel=2.4)
for i,(x,word) in enumerate([(-142,'GUN\nREADY'),(-98,'NOSEWHEEL\nSTEERING'),(96,'MARKER\nBEACON'),(140,'CANOPY\nUNLOCKED')]):
    box(x,230,738,38,14,20,boot,1.5,bevel=1)
    label(x,230,738,word,4.6,lamp(word.replace('\n',' '),['2f7d3c','2f7d3c','2f7d3c','8b641f'][i]))

# --- Up-front controller ---------------------------------------------------------------
KEYS_Z = 700
box(0,150,KEYS_Z,206,64,46,panel,3,bevel=2)
box(0,171,KEYS_Z+6,196,40,50,hood,3)
corners(0,150,KEYS_Z,97,26,2.7)


def key_(x, y, word, w=10.4, h=9.4, round_=False, sub=''):
    if round_:
        disc(x,y,KEYS_Z-2,5.6,boot,3)
        disc(x,y,KEYS_Z-6,4.9,key,5)
    else:
        box(x,y,KEYS_Z-2,w+1.4,h+1.4,3,boot,1)
        box(x,y,KEYS_Z-6,w,h,5,key,1,bevel=.8)
    if word:
        label(x,y,KEYS_Z-6,word,3.0 if '\n' in word else 4,white)
    if sub:
        label(x,y+7,KEYS_Z,sub,2.7,white)


def rocker_(x, y, flat=False):
    w, h = (18,8) if flat else (8,18)
    box(x,y,KEYS_Z-2,w+1.6,h+1.6,3,boot,1)
    box(x,y,KEYS_Z-6,w,h,5,key,1,bevel=.8)
    for s in (-1,1):
        if flat:
            plate([(x+s*3,y-2.2),(x+s*3,y+2.2),(x+s*7,y)],KEYS_Z-6.4,.4,white)
        else:
            plate([(x-2.2,y+s*3),(x+2.2,y+s*3),(x,y+s*7)],KEYS_Z-6.4,.4,white)


rows = [[('1\nABC','SYS'),('2\nDEF','NAV'),('3\nGHI','WP'),('HACK','POS'),('FUNC',''),('ENT','')],
        [('4\nJKL','OSET'),('5\nMNO','FPM'),('6\nPQR','PREV'),('0','STEER'),('LTR',''),('MK','UPDT')],
        [('7\nSTU','FPLAN'),('8\nVWX','MARK'),('9\nYZ','MSN'),('SPC','WAYPT'),('CLR','MALF'),('ALT\nALRT','')]]
for j,row in enumerate(rows):
    for i,(word,sub) in enumerate(row):
        key_(-78+i*14.2,129+j*14.6,word,round_=word in ('FUNC','LTR'),sub=sub)
for j,row in enumerate([['FWD','MID','AFT'],['','','']]):
    for i,word in enumerate(row):
        key_(17+i*13.4,143+j*14.6,word)
box(30,128,KEYS_Z-1,27,11,3,boot,1,bevel=.6)  # Its window is a live face.
rocker_(-94,136)
label(-94,122,KEYS_Z,'+',4,white)
label(-94,150,KEYS_Z,'-',4,white)
label(-86.5,150,KEYS_Z,'S\nT\nE\nE\nR',2.7,white)
for x,y,word in [(61,129,'DATA'),(78,129,'SEL'),(94,141,'DEPR')]:
    rocker_(x,y)
    label(x,y,KEYS_Z-6,word,2.5,boot)
rocker_(70,159,True)
label(70,151,KEYS_Z,'INTEN',2.9,white)
annun = paint('MasterCaution','8b641f')
box(84,172,KEYS_Z-2,30,12,3,boot,1)
box(84,172,KEYS_Z-6,28,10,5,annun,1,bevel=.8)
label(84,172,KEYS_Z-6,'MASTER\nCAUTION',3.2,boot)

# HUD: two tapered struts, a cross bar and the camera on the coaming.
for s in (-1,1):
    for z0,z1,w,mat in [(772,716,9,hood),(764,708,5,shell)]:
        strut = []
        for y,z,t in [(122,z0,1.35),(-112,z1,1)]:
            x = s*(94 if y > 0 else 103)
            strut.append([(x-w*.5*t,y,z),(x+w*.5*t,y,z),(x+w*.5*t,y,z+22*t),(x-w*.5*t,y,z+22*t)])
        loft(strut,mat)
    box(s*103,-113,706,14,7,30,hood,2)
    rod((s*103,-119,714),(s*103,-113,714),2.6,screw,10)
    box(s*95,120,752,17,9,34,boot,2)
box(0,-114,710,200,4.5,20,shell,1.5,bevel=1)
loft([[(x,y,z+d) for x,y,z in [(-91,120,784),(91,120,784),(100,-112,728),(-100,-112,728)]] for d in (0,3)],glass)
rod((0,130,742),(0,109,742),9,boot,24)
rod((0,103,728),(0,103,758),10.5,boot,24)
rod((0,103,724),(0,103,729),8.5,rim,24)
disc(0,103,723,6.4,crt,1.4)


# --- Multifunction colour displays -----------------------------------------------------
def mfcd(x):
    y, z = 336, 738
    box(x,y,z+7,170,170,24,boot,5)
    box(x,y,z+4,136,136,24,crt,1)
    for i in (-1,1):
        box(x,y+76*i,z,168,16,12,panel,4,bevel=1.5)
        box(x+76*i,y,z,16,137,12,panel,1,bevel=1.5)
        for j in range(-2,3):
            for a,b in [(x+77*i,y+22*j),(x+22*j,y+77*i)]:
                box(a,b,z-1.2,11.6,11.6,3,boot,1)
                box(a,b,z-4.4,9.6,9.6,5,key,1,bevel=.9)
            line(x+(66.5)*i,y+22*j,x+70*i,y+22*j,z-.3,ivory,.7)
            line(x+22*j,y+66.5*i,x+22*j,y+70*i,z-.3,ivory,.7)
        for t,word in ((-1,('ADJ','DSP')[i>0]),(1,('CON','BRT')[i>0])):
            a,b = x+77*i, y+63*t
            box(a,b,z-1.2,11,16,3,boot,1)
            box(a,b,z-4.4,9,14,5,key,1,bevel=.9)
            label(a,b,z-4.4,word,3.2,boot)
    box(x+62,y+77,z-1.2,17,11,3,boot,1)
    box(x+62,y+77,z-4.4,15,9,5,key,1,bevel=.9)
    label(x+62,y+77,z-4.4,'- SYM +',3,boot)
    disc(x-63,y+77,z-7,6,rim,8)
    disc(x-63,y+77,z-10,5,alloy,4)
    label(x-63,y+67.6,z,'DAY NT OFF',2.4)
    corners(x,y,z,79,79,2.7)


mfcd(-249)
mfcd(249)

# --- Flight instruments ----------------------------------------------------------------
# Threat scope.
board(-116,283,82,86)
well(-116,284,PANEL-1,36)
label(-116,245.6,PANEL,'IP-1310/ALR',4)
knob(-149,250,PANEL,4)

# Airspeed: hundreds of knots, stretched at the slow end.
speed = lambda v: [0,45,120,180,250,325][min(4,int(v//100))] + (v%100)/100*[45,75,60,70,75][min(4,int(v//100))] if v < 500 else 325+(v-500)*.5
board(-116,379,82,94)
well(-116,379,PANEL-1,37)
scale_marks(-116,379,PANEL-1.9,36,speed,range(100,551,50),range(60,551,10))
for i in range(1,6):
    u,v = way(speed(i*100))
    label(-116+u*24,379+v*24,PANEL-1.6,str(i),9,white)
arc(-116,379,PANEL-1.9,37.6,1.8,speed(450),speed(550),warn)
label(-116,390,PANEL-1.6,'100 KNOTS',4,white)
needle('SPEED LIMIT',-116,379,PANEL-4,34,.1,1.6,warn,0)
needle('SPEED',-116,379,PANEL-5.5,35)

# Vertical speed, thousands of feet per minute.
def climb(v):
    a = abs(v)
    turn = a*42 if a < 1 else 42+(a-1)*38 if a < 2 else 80+(a-2)*30 if a < 4 else 140+(a-4)*17.5
    return 270+turn*(1 if v >= 0 else -1)


board(115,289,82,92)
well(115,289,PANEL-1,37)
scale_marks(115,289,PANEL-1.9,36,climb,[-6,-4,-2,-1,0,1,2,4,6],[i/10*s for i in range(1,10) for s in (-1,1)]+[i/2*s for i in range(3,13) for s in (-1,1)])
for v in (0,1,2,4,6):
    for s in (-1,1) if v not in (0,6) else (1,):
        u,w = way(climb(v*s))
        label(115+u*24,289+w*24,PANEL-1.6,str(v),9,white)
label(118,276,PANEL-1.6,'CLIMB',5,white)
label(118,283,PANEL-1.6,'1000 FT PER MIN',2.6,white)
label(96,277,PANEL-1.6,'UP',3,white)
label(96,301,PANEL-1.6,'DOWN',3,white)
needle('CLIMB',115,289,PANEL-4.5,35)

# Altimeter: hundreds on the dial, the rest in the counter.
board(115,383,82,92)
well(115,383,PANEL-1,37)
scale_marks(115,383,PANEL-1.9,36,lambda v:v*36,range(10),[i/5 for i in range(50)])
for i in range(10):
    u,v = way(i*36)
    label(115+u*26,383+v*26,PANEL-1.6,str(i),7.4,white)
label(101,395,PANEL-1.6,'ALT',4.4,white)
box(115,371.5,PANEL-2.4,33,12,1,black)
box(127,395,PANEL-2.4,16,6.6,1,black)
needle('ALTITUDE',115,383,PANEL-5,34)
disc(150,421,PANEL-8,6,maroon,9)
label(150,421,PANEL-8,'BARO',3,white)

# Countermeasures status.
board(0,257,140,50)
for x,y,w in [(-32,250,56),(-32,268,56),(35,250,60)]:
    box(x,y,PANEL-1,w,13,2,boot,1,bevel=.6)
for x,y,word in [(-32,240,'JMR'),(20,240,'CHAFF'),(50,240,'FLARE'),(-32,259,'MWS'),(35,259,'RWR')]:
    label(x,y,PANEL,word,3.6)
for i,word in enumerate(('PRI','SEP','UNK')):
    box(17+i*18,269,PANEL-3,15,10,4,boot,1)
    box(17+i*18,269,PANEL-5,13,8,3,paint('Dormant key','2c5a68',.3) if not i else len(palette)-1,1,bevel=.6)
    label(17+i*18,269,PANEL-5,word,3.4,white)

# Attitude indicator: a heavy cut-corner case, steering bars and a slip ball.
plate([(-70,288),(70,288),(70,414),(56,430),(-56,430),(-70,414)],PANEL-7,20,rim)
plate([(-66,292),(66,292),(66,412),(54,426),(-54,426),(-66,412)],PANEL-9,4,panel)
corners(0,360,PANEL-9,60,62,3.4)
ring(0,354,PANEL-14,54,5,boot,8)
ring(0,354,PANEL-14.6,50,1,screw,2)
for a in (90,270):
    u,v = way(a)
    line(u*50,354+v*50,u*57,354+v*57,PANEL-14.8,white,1.4)
box(0,416,PANEL-10,50,10,3,black,3,bevel=1)
arc(0,340,PANEL-10.6,80,7,166,194,crt)
first = len(faces)
disc(0,416.4,PANEL-12,3.5,white,1.4)
moving.append(('Needle SLIP',dial_frame(0,340,PANEL-12),first,len(faces)))
for s in (-1,1):
    line(s*5,411,s*5,421,PANEL-12.4,ivory,.8)
first = len(faces)
rod((0,404,PANEL-19),(0,308,PANEL-19),.75,steering,8)
moving.append(('Needle STEER',dial_frame(0,430,PANEL-19),first,len(faces)))
first = len(faces)
rod((-46,354,PANEL-18),(46,354,PANEL-18),.75,steering,8)
moving.append(('Needle GLIDE',dial_frame(-90,354,PANEL-18),first,len(faces)))
for i in range(-2,3):
    if i:
        disc(-53,354+i*13,PANEL-15,1.4,ivory,1)
knob(57,418,PANEL-9,8)
line(57,418,61,413,PANEL-25.6,white,1.2)

# Course indicator with its two counters.
plate([(-58,434),(58,434),(70,446),(70,528),(60,540),(-60,540),(-70,528),(-70,446)],PANEL-4,18,rim)
plate([(-55,437),(55,437),(67,448),(67,526),(58,537),(-58,537),(-67,526),(-67,448)],PANEL-6,4,panel)
ring(0,487,PANEL-10,47,4,boot,6)
for x,word in [(-54,'MILES'),(54,'COURSE')]:
    box(x,447,PANEL-7,20,9,2,black,1)
    label(x,456,PANEL-6,word,3.6,white)
for x,word in [(-55,'HDG\nSET'),(55,'CRS\nSET')]:
    knob(x,527,PANEL-6,7)
    label(x,527,PANEL-22,word,2.8,ivory)

# Navigation mode keys.
board(0,571,140,54)
for i,word in enumerate(['HARS','EGI','TISL','STEERPT','ANCHR','TCN','ILS','UHF']):
    x,y = -44+i%4*25, 560+i//4*22
    box(x,y,PANEL-3,21,17,4,boot,1)
    box(x,y,PANEL-6,19,15,4,black,1,bevel=.8)
    lit = word in ('EGI','STEERPT','TCN')
    label(x,y-2 if lit else y,PANEL-6,word,3.6,lamp(word,'2f7d3c') if lit else ivory)
    if lit:
        plate([(x-4,y+5.6),(x+4,y+5.6),(x,y+1.6)],PANEL-6.5,.4,len(palette)-1)
knob(56,560,PANEL,5.4)
knob(56,582,PANEL,5.4)
label(56,571,PANEL,'PTR   ABLE',2.6)

# Standby group: horizon, radio repeater, clock and angle of attack.
board(-148,511,144,168,PANEL+2,panel,0)
for x,y,color in [(-183,469,panel),(-113,469,maroon),(-183,546,maroon),(-113,546,panel)]:
    box(x,y,PANEL-3,66,70,12,color,4,bevel=2)
    corners(x,y,PANEL-3,27,29,2.5)
ring(-183,467,PANEL-7,28,3.6,boot,6)
knob(-160,496,PANEL-3,6)
box(-113,466,PANEL-4,40,13,3,black,1)
label(-113,485,PANEL-3,'UHF',4.6)
ring(-183,546,PANEL-7,27,3,boot,6)
disc(-183,546,PANEL-4,25,black,3)
for x,word in [(-204,'SEL'),(-162,'CTRL')]:
    disc(x,574,PANEL-8,3.6,rim,6)
    label(x+(8 if x<-190 else -8),575,PANEL-3,word,2.8)
alpha = lambda v: 270-v*8.6
well(-113,546,PANEL-4,25)
scale_marks(-113,546,PANEL-4.9,24.6,alpha,range(0,31,5),range(31),.8)
for i in (0,10,20,30):
    u,v = way(alpha(i))
    label(-113+u*16.6,546+v*16.6,PANEL-4.6,str(i),5.6,white)
label(-108,541,PANEL-4.6,'AOA',3,white)
arc(-113,546,PANEL-4.9,25.4,1.5,alpha(15),alpha(20),green)
needle('ALPHA',-113,546,PANEL-7,23)

# Armament panel.
board(-272,512,100,168)
for x,y,name,top,low in [(-295,447,'MASTER','MASTER','TRAIN'),(-249,447,'GUN','GUN/PAC','GUNARM'),
                         (-295,489,'LASER','LASER','TRAIN'),(-249,489,'TGP','TGP','OFF')]:
    label(x,y-14,PANEL,top,4.2)
    label(x,y-9.4,PANEL,'ARM' if name!='TGP' else 'ON',3.2)
    label(x+(15 if x<-270 else 14),y,PANEL,'SAFE' if name!='TGP' else '',3)
    label(x,y+13,PANEL,low,3.4)
    lever(name,x,y,PANEL)
label(-306,515,PANEL,'ALT SCE',3.6)
label(-292,528,PANEL,'BARO\nDELTA\nRADAR',2.8)
still(-308,528,PANEL,0)
label(-252,515,PANEL,'HUD MODE',3.6)
for x,a,b,up in [(-265,'DAY','NIGHT',1),(-238,'NORM','STBY',1)]:
    label(x,519.6,PANEL,a,2.8)
    label(x,540.4,PANEL,b,2.8)
    still(x,530,PANEL,up)
for x,name,word in [(-302,'CICU','CICU'),(-272,'JTRS','JTRS'),(-242,None,'IFFCC')]:
    label(x,553,PANEL,word,4)
    label(x,558,PANEL,'ON',3)
    label(x,585,PANEL,'OFF',3)
    if name:
        lever(name,x,571,PANEL)
    else:
        still(x,571,PANEL,1)

# Landing gear, lights and flaps.
plate([(-352,428),(-326,428),(-326,656),(-424,656),(-424,478)],PANEL,14,panel)
for x,y in [(-334,436),(-334,648),(-416,648),(-418,488)]:
    bolt(x,y,PANEL,2.8)
for x,y,top,low in [(-388,470,'ANTI\nSKID','OFF'),(-352,452,'LAND\nLIGHTS','TAXI')]:
    label(x,y-16,PANEL,top,3.4)
    label(x,y+12,PANEL,low,3.2)
    still(x,y,PANEL,1)
for x,y in [(-404,505),(-390,496),(-376,505)]:
    box(x,y,PANEL-2,12,17,3,boot,1)
    box(x,y,PANEL-4,10,15,3,paint('Gear locked','72ffa0',1.6) if x==-404 else len(palette)-1,1,bevel=.8)
    label(x,y,PANEL-4.2,'N\nS' if x==-390 else ('L\nS' if x<-390 else 'R\nS'),3.6,boot)
stripes(-346,493,PANEL-.8,34,30)
box(-346,493,PANEL-1.6,24,19,2,panel,2)
label(-346,486,PANEL-1.6,'DOWNLOCK\nOVERRIDE',3)
disc(-346,496,PANEL-10,4.6,red,9)
well(-399,549,PANEL-1,22)
flap = lambda v: 90+v*3
scale_marks(-399,549,PANEL-1.9,21.6,flap,range(0,31,10),range(0,31,5),.8)
for i in (0,10,20,30):
    u,v = way(flap(i))
    label(-399+u*14,549+v*14,PANEL-1.6,str(i),4.4,white)
label(-403,539,PANEL-1.6,'FLAPS',3.6,white)
label(-403,544,PANEL-1.6,'DEGREES',2.4,white)
needle('FLAPS',-399,549,PANEL-4,20)
box(-346,560,PANEL-1,12,64,3,black,3)
label(-364,532,PANEL,'UP',3.6)
label(-364,592,PANEL,'DOWN',3.6)
label(-346,606,PANEL,'LDG GEAR',4)
first = len(faces)
rod((-346,560,PANEL-58),(-346,560,PANEL-2),3.6,alloy,14)
rod((-353,560,PANEL-64),(-339,560,PANEL-64),12,lamp('GEAR UNSAFE','a08c84'),28)
for i in (-354,-337.6):
    rod((i,560,PANEL-64),(i+1.6,560,PANEL-64),8,alloy,20)
moving.append(('Handle GEAR',dial_frame(-346,560,PANEL-2),first,len(faces)))
label(-399,592,PANEL,'TEMS\nDATA',3.6)
disc(-399,606,PANEL-6,5,maroon,7)
label(-399,622,PANEL,'RADIO CALL   80 0671',3)

# --- Engine group ----------------------------------------------------------------------
board(205,522,256,184,PANEL,panel,0)
RADIUS = 27.0


def engine(name, x, y, f, majors, minors, words, title, unit, arcs, fine=False, window=False):
    well(x,y,PANEL-2,RADIUS)
    scale_marks(x,y,PANEL-3,RADIUS-1.6,f,majors,minors,.85)
    for a,b,color in arcs:
        arc(x,y,PANEL-6.2,RADIUS+3.2,2.6,f(a),f(b),color)
    for value,word in words:
        u,v = way(f(value))
        label(x+u*RADIUS*.68,y+v*RADIUS*.68,PANEL-2.7,word,4.7,white)
    label(x,y+9.6,PANEL-2.7,title,3.6,white)
    label(x,y+13.6,PANEL-2.7,unit,2.6,white)
    if window:
        box(x+6,y-10,PANEL-3.2,16,8,1,black)
    if fine:
        # The small hand counts single units.
        a,b = x+6.6, y-8.6
        for i in range(10):
            u,v = way(i*36)
            line(a+u*5.8,b+v*5.8,a+u*7,b+v*7,PANEL-3,ivory,.5)
        needle(name+' FINE',a,b,PANEL-4,6.8,.3,1.1)
    needle(name,x,y,PANEL-6,RADIUS*.93,.26,2.2)
    for u,v in [(1,-1)]:
        bolt(x+u*(RADIUS-1.6),y+v*(RADIUS-1.6),PANEL-1,3.6)


def tens(values):
    return [(v,str(v)) for v in values]


rpm = lambda v: v*3.05
heat = lambda v: 215+v*.245
flow = lambda v: v*6.6
oil = lambda v: 215+v*2.9
apu = lambda v: 215+v*2.45
hot = lambda v: 215+v*.29
for i,(side,x) in enumerate([('L',107),('R',170)]):
    engine('ITT '+side,x,461,heat,range(0,1201,100),range(0,1201,50),[(v,str(v//100)) for v in range(0,1201,200)],
           'TEMP','C x 100',[(275,865,green),(865,900,amber),(900,960,warn)],True)
    engine('CORE '+side,x,522,rpm,range(0,111,10),range(0,111,5),tens(range(0,101,20)),
           'CORE','PERCENT RPM',[(56,98,green),(98,102,amber),(102,108,warn)],True)
    engine('OIL '+side,x,583,oil,range(0,101,20),range(0,101,10),tens(range(0,101,20)),
           'OIL','PSI',[(30,55,amber),(55,95,green),(24,30,warn)])
    engine('FAN '+side,x+127,461,rpm,range(0,111,10),range(0,111,5),tens(range(10,101,20)),
           'FAN','PERCENT RPM',[(30,82,green)],False,True)
    engine('FLOW '+side,x+127,522,flow,range(0,51,5),range(0,51),tens(range(0,51,10)),
           'FUEL FLOW','PPH x 100',[(5,40,green)])
engine('APU RPM',234,583,apu,range(0,121,20),range(0,121,10),tens(range(0,121,20)),'APU','PERCENT RPM',[(95,105,green),(105,110,warn)])
engine('APU TEMP',297,583,hot,range(0,1001,100),range(0,1001,50),[(v,str(v//100)) for v in range(0,1001,200)],
       'APU','TEMP C x 100',[(100,715,green),(715,760,warn)])

# Hydraulics, fuel and the display selector.
plate([(338,430),(364,430),(424,478),(424,656),(338,656)],PANEL,14,panel)
for x,y in [(346,440),(416,488),(346,648),(416,648)]:
    bolt(x,y,PANEL,2.8)
box(378,461,PANEL-1,64,29,3,black,3,bevel=1)
label(378,449,PANEL-1,'HYD   L       R',3.4)
psi = lambda v: 215+v*.0725
for x,side in [(362,'L'),(394,'R')]:
    well(x,465,PANEL-2,11.6)
    scale_marks(x,465,PANEL-3,11,psi,range(0,4001,1000),range(0,4001,500),.6)
    arc(x,465,PANEL-3,12.2,1.2,psi(2800),psi(3350),green)
    label(x,470,PANEL-2.7,'PSI',2.6,white)
    needle('HYD '+side,x,465,PANEL-4.4,10.6,.25,1.4)
well(381,527,PANEL-1,36)
tank = lambda v: v*28
for s in (-1,1):
    f = lambda v: 180-s*tank(v)
    scale_marks(381,527,PANEL-1.9,35,f,range(0,7),[i/5 for i in range(31)])
    for i in range(0,7):
        u,v = way(f(i))
        if i not in (0,6) or s > 0:
            label(381+u*24.6,527+v*24.6,PANEL-1.6,str(i) if i != 6 else '6',5.6,white)
label(381,510.6,PANEL-1.6,'TOTAL LBS',3,white)
label(369,521,PANEL-1.6,'L',4,white)
label(393,521,PANEL-1.6,'R',4,white)
label(381,538,PANEL-1.6,'FUEL',4.6,white)
label(381,543,PANEL-1.6,'LBS x 1000',2.8,white)
box(381,516.6,PANEL-2.3,23,8,1,black)
needle('FUEL L',381,527,PANEL-4,34,.2,2.2)
needle('FUEL R',381,527,PANEL-5.4,34,.2,2.2)
label(381,577,PANEL,'FUEL DISPLAY SELECTOR',3.2)
for a,word in [(-90,'INT'),(-40,'MAIN'),(0,'WING'),(45,'EXT WING'),(90,'EXT CTR')]:
    u,v = way(a)
    label(381+u*27,607+v*19,PANEL,word,3)
disc(381,609,PANEL-4,14,black,5)
disc(381,609,PANEL-15,12,key,12)
box(381,605,PANEL-19,9,24,6,key,2,.62,1.4)
line(381,609,388,599,PANEL-19.4,boot,1.6)
label(410,628,PANEL,'TEST',3.2)
disc(410,638,PANEL-5,4.6,rim,6)
# Flexible map light beside the right display.
rod((374,424,744),(404,392,706),5,boot,16,8)
rod((404,392,706),(410,385,698),9,rim,20)
disc(394,403,714,3,yellow,3)

# --- Pedestal --------------------------------------------------------------------------
plate([(-104,622),(104,622),(104,760),(92,812),(-92,812),(-104,760)],PANEL+4,190,shell)
board(0,696,158,136)
label(-76,664,PANEL,'T\nI\nS\nL',5)
label(-46,640,PANEL,'MODE SELECT',3.6)
label(-46,646,PANEL,'OFF CAGE DIVE',2.8)
disc(-46,667,PANEL-4,13,black,5)
disc(-46,667,PANEL-14,11,key,11)
box(-46,664,PANEL-18,8,23,6,key,2,-.5,1.4)
label(5,640,PANEL,'SLANT RNG',3.6)
label(5,684,PANEL,'UNDER 5',2.8)
still(5,664,PANEL,1)
label(48,640,PANEL,'ALT ABV TGT',3.6)
for i in range(2):
    box(38+i*15,660,PANEL-4,12,18,5,boot,1)
    label(38+i*15,660,PANEL-4,'20'[i],8,white)
for i,word in enumerate(['ENTER','','SITE','']):
    box(-48+i*28,703,PANEL-5,21,19,6,boot,1)
    box(-48+i*28,703,PANEL-8,18,16,5,key,1,bevel=1)
    label(-48+i*28,689,PANEL,word,3.2)
label(-24,724,PANEL,'CODE SELECT',3.6)
for i in range(4):
    box(-47+i*13,738,PANEL-4,10.6,17,5,boot,1)
    label(-47+i*13,738,PANEL-4,'5679'[i],7,white)
label(46,722,PANEL,'TISL',3.6)
label(46,756,PANEL,'AUX',3.2)
still(46,739,PANEL,1)
for s,word in [(-1,'AUX LG EXT'),(1,'PEDAL ADJ')]:
    box(s*92,694,PANEL-20,14,86,16,alloy,5,bevel=2)
    label(s*92,694,PANEL-20,'\n'.join(word),6,boot)
    for y in (662,726):
        rod((s*92,y,PANEL-8),(s*92,y,PANEL+4),4,rim)
# Breakers down to the floor.
box(0,846,PANEL+6,150,150,20,panel,4,bevel=2)
for j in range(5):
    for i in range(6):
        x,y = -58+i*23, 796+j*23
        disc(x,y,PANEL+2,4,rim,6)
        disc(x,y,PANEL-2,2.8,black,5)
        label(x,y+8,PANEL+6,['AIL','ELEV','RUD','GEAR','FLAP','EGI'][(i+j)%6],2.6)

build('Warthog instruments', 'models/interior/warthog_front.glb', 'Warthog', (-.512,-.96))

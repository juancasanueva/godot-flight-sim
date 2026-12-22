"""Bake the A-10C side consoles, centre stick and throttles. Dimensions are mm from pilot eye, Y forward."""
from contextlib import contextmanager
from math import cos, sin, tau
from pathlib import Path

import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *

# The jet's own warm greys instead of the blue-grey of the kit.
for coat,rgb in [(shell,'7f7c77'),(rail,'48443f'),(rim,'5b5751'),(plate,'383532')]:
    recolor(coat,rgb)

DECK = -640
WIDE = 148  # Of the panels beside the seat.
SLOPE = 104 # Of the panels that lean against the wall.


@contextmanager
def inner(s):
    with local(s*300,0,DECK):
        yield


@contextmanager
def outer(s):
    with local(s*376,0,DECK,-s*.5,'Y'), local(s*54,0,0):
        yield


def keycap(x, y, w, h, title='', size=4, mat=ivory, ink_=None):
    box(x,y,8,w+2,h+2,4,rubber,1)
    box(x,y,11.4,w,h,4,mat,1)
    if title:
        text(x,y,11.8,title,size,plate if ink_ is None else ink_)


def counter(x, y, digits, w=11, h=16):
    for i,c in enumerate(digits):
        u = x+(i-(len(digits)-1)/2)*(w+1.5)
        box(u,y,7.4,w,h,2,glass,1)
        text(u,y,7.8,c,h*.72)


def frame_lines(x, y, w, h):
    for a,b,c,d in [(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)]:
        stroke(x+a*w/2,y+b*h/2,x+c*w/2,y+d*h/2,6.4,.8,ink)


def danger(x, y, w, h, t=6):
    """Striped border around the emergency controls."""
    for horizontal,at in [(True,y-h/2),(True,y+h/2),(False,x-w/2),(False,x+w/2)]:
        long = w if horizontal else h
        box(x if horizontal else at, at if horizontal else y, 6.5, long if horizontal else t, t if horizontal else long, 1, safety)
        n = int(long/11)
        for i in range(n):
            q = -long/2+(i+.5)*long/n
            if horizontal:
                stroke(x+q-2,at-t/2+.6,x+q+2,at+t/2-.6,6.7,3.4,rubber)
            else:
                stroke(at-t/2+.6,y+q-2,at+t/2-.6,y+q+2,6.7,3.4,rubber)


# --- Tub -------------------------------------------------------------------------------
for s in (-1,1):
    # Boxes under the panels, open where the legs go.
    loft([[(s*u,y,v) for u,v in [(224,-921),(224,DECK),(376,DECK),(470,DECK+52),(470,-921)][::s]] for y in (-460,752)],shell,False)
    box(s*224,146,DECK+3,8,1212,40,rim,2)
    rod((s*376,-460,DECK+1),(s*376,752,DECK+1),3,rim,8)
    # Wall skins, stringers, conduits and a map pocket.
    box(s*487,146,-380,50,1212,300,shell,3)
    box(s*468,146,-392,24,1212,24,rail,3)
    box(s*466,146,-556,14,1212,40,rail,3)
    for y in range(-420,740,120):
        box(s*464,y,-398,10,22,170,rim,2)
        for z in (-416,-470,-520):
            rod((s*461,y,z),(s*456,y,z),4.6,nickel,6)
    for z,r,mat in [(-438,8,rubber),(-456,5,rail),(-486,6,rubber)]:
        rod((s*452,-460,z),(s*452,700,z),r,mat,14)
        for y in range(-360,700,240):
            box(s*452,y,z+r+3,16,12,2*r+6,rail,2)
    # Sill switches and a spiral lamp.
    box(s*444,250,-404,34,96,24,plate,4)
    disk(s*444,275,-398,9,8,rim)
    disk(s*444,235,-398,6,8,red if s < 0 else amber)

# --- Left, beside the seat -------------------------------------------------------------
with inner(-1):
    panel(0,556,WIDE,184,'FUEL SYSTEM')
    for i,name in enumerate(('WING','FUS','GATE')):
        toggle(-48+i*30,602,name)
    knob(44,598,'AMPL',.4,13)
    for i,name in enumerate(('L MAIN','R MAIN','L WING','R WING')):
        toggle(-54+i*28,552,name)
    knob(54,550,'CHECK',-.5,8,rim)
    frame_lines(0,502,130,38)
    for i,name in enumerate(('L','R','L','R')):
        disk(-48+i*32,496,10,7,5,rim)
        disk(-48+i*32,496,12,5,3,amber)
        text(-48+i*32,512,6.4,name,4)
    text(0,474,6.4,'FILL DISABLE',4)

    # Throttle quadrant: slots, scale and the engine switches.
    panel(0,355,WIDE,206)
    for x in (-34,-10):
        box(x,362,7,12,176,3,rubber,3)
        box(x,362,7.6,6,170,2,glass,2)
        for w in (-9,9):
            box(x+w,362,14,3,176,9,rail,1)
    text(12,446,6.4,'MAX',4)
    text(12,290,6.4,'IDLE',4)
    text(12,276,6.4,'OFF',4)
    stroke(12,438,12,298,6.4,1.2,ink)
    text(48,440,6.4,'ENG FUEL FLOW',3)
    for x,name in ((34,'L'),(62,'R')):
        toggle(x,418,name)
        toggle(x,380,name+' IGN')
    toggle(48,336,'ENG START',live='START')
    disk(38,292,10,11,5,rim)
    disk(38,292,14,8,5,nickel)
    text(38,272,6.4,'SILENCE',3)
    with local(65,310,2,tau/4,'Y'):
        disk(0,0,3,17,7,rim,28)
        for i in range(18):
            with local(0,0,0,i*tau/18):
                box(0,17,3,3,2,7,ivory)
    text(66,284,6.4,'FRICTION',2.4)

    panel(0,222,WIDE,54,'LASTE')
    toggle(-48,216,'RDR ALT')
    toggle(-10,216,'EAC')
    knob(36,214,'PATH',.8,9,rim)
    disk(62,214,11,6,6,ivory)

    for y,title,freq in [(158,'VHF AM','1240'),(-128,'VHF FM','0300')]:
        panel(0,y,WIDE,66,title)
        for i,c in enumerate(freq):
            box(-30+i*22,y+10,8,17,14,3,glass,1)
            text(-30+i*22,y+10,8.4,c,9,led)
            knob(-30+i*22,y-14,'',i*.8,6,rim)
        knob(-60,y+2,'MODE',.6,9)
        knob(61,y+2,'VOL',-.7,9)
    box(0,98,6,WIDE,48,8,plate,3)
    for x in (-64,64):
        for y in (82,114):
            screw(x,y,6)

    panel(0,-12,WIDE,156,'UHF')
    box(-34,42,7,66,28,2,ink,1)
    for j in range(4):
        text(-34,51-j*6,7.4,f'{j+1}  {251+j*14}.00  {j+5} {311+j*5}.50',3.2,plate)
    counter(30,42,'01',10,14)
    knob(58,42,'CHAN',.5,8)
    box(0,14,8,92,18,3,glass,2)
    text(0,14,8.4,'251.000',10,led)
    for i in range(5):
        knob(-48+i*24,-10,'',i*.66,7,rim)
    knob(-42,-54,'MAIN',.3,12)
    knob(42,-54,'PRESET',-.3,12)
    toggle(0,-52,'SQUELCH')

    panel(0,-216,WIDE,98,'KY-58')
    knob(-10,-214,'MODE',.4,12,rim)
    knob(44,-214,'POWER',-.8,10,rim)
    box(-52,-220,14,16,46,12,red,2)
    toggle(18,-246,'DELAY')
    box(0,-330,6,WIDE,120,8,plate,3)
    for x in (-64,64):
        for y in (-380,-280):
            screw(x,y,6)

# --- Left, against the wall ------------------------------------------------------------
with outer(-1):
    panel(0,608,SLOPE,104,'EMER BRAKE')
    toggle(-22,596,'PARKING',live='BRAKE')
    caution(24,594,32)
    box(24,594,20,9,40,14,rubber,3)
    box(24,612,24,20,12,8,safety,3)
    panel(0,500,SLOPE,104,'AUX LIGHT')
    knob(-26,496,'RCVR',.4,12)
    knob(24,496,'NVIS',-.6,12)
    toggle(-24,458,'WEAPON')
    disk(24,460,11,7,5,rim)
    disk(24,460,13,5,3,amber)
    panel(0,396,SLOPE,96,'SAS')
    for i,name in enumerate(('YAW L','YAW R','PIT L','PIT R')):
        toggle(-36+i*24,400,name)
    knob(-22,364,'TRIM',.1,8)
    disk(24,364,11,8,5,rim)
    text(24,378,6.4,'T/O TRIM',3.4)
    panel(0,268,SLOPE,150,'IFF')
    knob(-30,306,'CODE',.7,10,rim)
    knob(30,306,'MASTER',-.7,11,rim)
    for x in (-8,8):
        disk(x,320,9,5,3,rubber)
        disk(x,320,10,4,2,led)
    for i,name in enumerate(('M-1','M-2','M-3','M-C')):
        toggle(-36+i*24,264,name)
    counter(-14,222,'123456',9,15)
    toggle(40,222,'MIC')
    panel(0,90,SLOPE,196)
    danger(0,90,SLOPE-10,186)
    danger(0,90,1,186)
    danger(0,126,SLOPE-10,1)
    danger(0,54,SLOPE-10,1)
    for x,y,name in [(-25,152,'SPD BRK'),(-25,88,'AIL EMER'),(25,88,'ELV EMER'),(-25,18,'FLT CONT')]:
        toggle(x,y,name)
    for a in range(4):
        with local(25,152,6.4,a*tau/4):
            text(0,17,0,('DN','LWD','UP','RWD')[a],3)
    loft([oval(25,152,z,r,r,20) for z,r in ((7,14),(12,14),(14,9),(26,8),(29,5))],rubber)
    disk(25,18,16,11,10,amber)
    text(25,-4,6.4,'MAN REV',3.2)
    panel(0,-72,SLOPE,118,'INTERCOM')
    for i in range(8):
        knob(-36+i%4*24,-46-i//4*24,'',i*.8,6,rim)
    knob(-16,-106,'SELECT',.9,14,rim)
    disk(32,-106,11,8,5,rubber)
    disk(32,-106,13,6,3,amber)
    panel(0,-180,SLOPE,90,'STALL WARN')
    knob(-22,-184,'VOL',.4,11)
    knob(22,-184,'PEAK',-.4,11)
    panel(0,-280,SLOPE,100,'ANTENNA')
    toggle(-22,-284,'UHF')
    toggle(22,-284,'EGI')
    panel(0,-396,SLOPE,122,'')
    for i in range(12):
        disk(-30+i%4*20,-370-i//4*22,10,5,5,rubber)
        disk(-30+i%4*20,-370-i//4*22,13,3.4,4,nickel)

# --- Right, beside the seat ------------------------------------------------------------
with inner(1):
    panel(0,582,WIDE,130)
    box(-8,614,8,116,40,4,rubber,2)
    screen('CMSC',-8,614,8.6,110,34)
    for y in (606,624):
        keycap(62,y,9,11)
    for i in range(4):
        keycap(-52+i*24,578,14,10,'>',5)
    for i,name in enumerate(('MWS','JMR','RWR','DISP')):
        toggle(-54+i*25,546,name)
    knob(52,546,'MODE',.7,12)
    toggle(44,580,'JTSN')

    panel(0,412,WIDE,198)
    box(0,412,9,130,180,4,rubber,3)
    screen('CAUTION',0,412,9.8,124,174)

    panel(0,196,WIDE,222)
    box(0,264,10,104,78,5,rubber,4)
    screen('CDU',0,264,10.6,94,68)
    for s in (-1,1):
        for j in range(4):
            keycap(s*61,288-j*16,12,8,'-',5)
    for i,name in enumerate(('SYS','NAV','WP','OSET','FPM','PREV')):
        keycap(-54+i*21.6,216,17,9,name,3.4)
    for i,c in enumerate('123456789.0/'):
        x,y = -58+i%3*15, 200-i//3*15
        disk(x,y,11,6,5,rubber)
        disk(x,y,12.4,5,3,ivory)
        text(x,y,12.7,c,5,plate)
    for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        keycap(-10+i%6*14.6,200-i//6*15,11,11,c,5)
    for i,name in enumerate(('MK','BCK','SPC','CLR','FA')):
        keycap(-54+i*27,112,21,10,name,3.4)
    frame_lines(-43,177,48,64)

    panel(0,48,WIDE,70,'AAP')
    toggle(-20,48,'CDU')
    toggle(16,48,'EGI')
    knob(-52,42,'STEER',.6,11)
    knob(52,42,'PAGE',-.4,11)
    panel(0,-12,WIDE,46)
    knob(-50,-14,'PWR',.4,8,rim)
    counter(2,-12,'108.10',9,14)
    knob(52,-14,'VOL',-.6,8,rim)
    text(0,4,6.4,'ILS',4)
    panel(0,-80,WIDE,86,'TACAN')
    counter(0,-62,'075X',12,17)
    knob(-46,-88,'',.4,10,rim)
    knob(4,-92,'',-.4,10,rim)
    knob(50,-84,'MODE',1.1,11,rim)
    disk(-20,-100,9,4,3,led)
    panel(0,-184,WIDE,116,'HMCS')
    box(-8,-160,12,84,26,8,rubber,4)
    toggle(56,-164,'PWR')
    gauge(42,-210,19,'CABIN',5,.9)
    box(-36,-206,8,42,20,3,glass,6)
    toggle(2,-214,'TEST')
    box(0,-332,6,WIDE,176,8,plate,3)
    box(0,-332,30,110,120,26,rubber,8)

# --- Right, against the wall -----------------------------------------------------------
with outer(1):
    panel(0,582,SLOPE,156)
    text(-20,640,6.4,'CANOPY',5)
    toggle(-20,612,'OPEN')
    disk(-24,560,16,15,10,red,28)
    text(-24,560,16.4,'EXT',4)
    text(-24,582,6.4,'SEAT PIN',3.4)
    danger(24,560,34,92)
    box(24,572,22,18,64,16,safety,4)
    for i in range(5):
        stroke(17,548+i*12,31,554+i*12,22.3,4,rubber)
    text(0,512,6.4,'CANOPY JETT',4)

    panel(0,428,SLOPE,144,'ELEC POWER')
    toggle(-36,466,'APU GEN')
    toggle(0,466,'INVERT')
    toggle(36,466,'EMER FL')
    toggle(-36,410,'AC L')
    toggle(-8,410,'AC R')
    frame_lines(-22,410,60,48)
    toggle(34,406,'BATTERY',live='BATT')
    text(34,384,6.4,'PWR',3.4)

    panel(0,310,SLOPE,84,'OXYGEN')
    gauge(30,308,16,'PSI',1,.4)
    disk(-8,316,8,7,3,rubber)
    for x,mat in ((-36,amber),(-10,ink),(12,lamp)):
        box(x,290,18,7,20,12,mat,2)
    box(-34,318,7,16,9,2,glass,3)

    # The real order has the environment panel first; the lights are nearer here,
    # so that the pilot can reach them at a glance.
    panel(0,166,SLOPE,198,'LIGHTING')
    toggle(-36,222,'POSITION')
    knob(0,222,'FORM',.6,12)
    toggle(36,222,'ANTI-COL')
    knob(-32,172,'ENG INST',.7,12)
    toggle(0,176,'NOSE')
    knob(32,172,'AUX INST',-.7,12)
    toggle(-36,132,'SIGNAL')
    knob(0,130,'FLT INST',.4,12)
    toggle(36,132,'COMPASS')
    knob(-30,90,'FLOOD',.2,13,live='FLOOD')
    knob(30,90,'NVG',-.2,13,live='NVG')

    panel(0,-60,SLOPE,250,'ENVIRONMENT')
    gauge(-28,30,18,'LOX',1,.4)
    disk(26,28,10,7,4,rim)
    text(26,42,6.4,'OXY TEST',3.2)
    toggle(-36,-12,'DEFOG')
    knob(2,-14,'CANOPY',.8,15)
    toggle(38,-12,'RAIN')
    gauge(4,-78,24,'CABIN',5,1.2)
    toggle(-38,-58,'PITOT')
    toggle(-38,-100,'TEMP')
    toggle(40,-58,'BLEED')
    toggle(40,-100,'MAIN')
    knob(-30,-148,'FLOW',.5,11,rim)
    toggle(2,-148,'AIR')
    knob(32,-148,'LEVEL',-.5,11,rim)
    rod((46,-24,8),(52,-22,40),3,nickel)
    loft([oval(53,-21,z,r,r,16) for z,r in ((36,3),(40,8),(46,10),(52,8),(56,3))],safety)
    panel(0,-256,SLOPE,132,'AUX')
    for i in range(12):
        disk(-30+i%4*20,-226-i//4*24,10,5,5,rubber)
        disk(-30+i%4*20,-226-i//4*24,13,3.4,4,nickel)
    disk(0,-390,20,22,14,rim,28)
    disk(0,-390,34,14,14,rubber,28)

# --- Throttles: two arms, two large grips that lean outboard ---------------------------
for name,arm,at,wide in (('L',-34,-64,44),('R',-10,-16,46)):
    with inner(-1):
        with part('Throttle '+name,arm,362,-10), local(-arm,0,10):
            box(arm,0,96,6,24,96,rail,2)
            with local(at,4,112,tau/4,'Y'):
                # Rounded blocks side by side, drawn along the pivot axis.
                loft([oval(0,0,z,r*.82,r,28,.62) for z,r in [(-wide/2,24),(-wide/2+3,29),(wide/2-3,29),(wide/2,24)]],grip)
                loft([oval(0,0,z,25.4,31,28,.62) for z in (-2,2)],rubber)
            if name == 'R':
                # Finger controls on the inboard side of the right grip.
                x = at+wide/2
                with local(x,4,112,tau/4,'Y'):
                    disk(-6,8,8,11,8,rim,24)
                    loft([oval(-6,8,z,r,r,20) for z,r in ((8,8),(14,8),(18,5))],rubber)
                    disk(10,-10,6,6,6,rubber)
                    disk(10,-10,9,4.6,4,red)
                    box(-6,-16,9,9,14,8,ivory,2)
            for i in range(3 if name == 'L' else 2):
                box(at-10+i*11,-24,122-i*3,8,8,10,(ivory,red,rubber)[i],2)
# Flap lever beside them.
with inner(-1):
    box(20,360,8,5,60,3,rubber,2)
    rod((20,350,6),(20,340,34),2.6,nickel)
    box(20,338,42,12,10,12,ivory,3)

# --- Centre stick ----------------------------------------------------------------------
with local(0,452,-905):
    loft([oval(0,0,z,r,r,28) for z,r in ((-10,64),(6,64),(12,52))],rail)
    loft([oval(0,0,z,r,r,28) for z,r in ((12,50),(20,46),(26,52),(34,43),(40,48),(48,38),(54,43),(62,33),(68,37),(78,27))],rubber)
    with part('Stick',0,0,20), local(0,0,-20):
        loft([oval(0,y,z,r,r,24) for z,r,y in ((60,24,0),(76,20,0),(130,17,2),(210,15.4,6))],rail)
        loft([oval(0,y,z,r,r,24) for z,r,y in ((204,20,6),(209,22,6),(226,22,7),(231,19,7))],nickel)
        disk(0,7,238,14,10,rubber,24)
        with local(0,6,112):
            stick_grip()

build('Warthog side consoles', str(Path(__file__).with_suffix('.glb')), 'Warthog')

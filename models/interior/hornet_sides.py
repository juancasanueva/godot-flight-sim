"""Bake the F/A-18F side consoles, centre stick and throttles. Dimensions are mm from pilot eye, Y forward."""
from contextlib import contextmanager
from math import cos, sin, tau
from pathlib import Path

import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *

# Flat black panels in a gull grey tub, with pale blue-grey knobs.
for coat,rgb in [(shell,'6f7e91'),(rail,'1f2226'),(rim,'464b52'),(plate,'24272b'),(ivory,'9aa6b6'),(grip,'26282b')]:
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


def button(x, y, title, r=7, mat=rim):
    text(x,y+r+7,6.4,title,3.6)
    disk(x,y,8,r+2,3,rubber,20)
    disk(x,y,11,r,4,mat,20)


def guard(x, y, title, mat=red):
    """A lever under its hinged cover."""
    text(x,y+24,6.4,title,3.6)
    box(x,y,7,21,38,2,rubber,1)
    for i in (-8,8):
        box(x+i,y,15,3.4,34,9,mat,1)
    box(x,y-2,19,18,30,5,mat,1.5)
    text(x,y-24,6.4,'NORM',3.2)


def dial(x, y, title, words, angle, r=12, live=None):
    """Rotary switch with its positions around it."""
    knob(x,y,'',angle,r,ivory,live)
    text(x,y+r+13,6.4,title,4)
    for a,word in words:
        text(x-sin(a)*(r+9),y+cos(a)*(r+6),6.4,word,3)


# --- Tub -------------------------------------------------------------------------------
for s in (-1,1):
    # Boxes under the panels, open where the legs go.
    loft([[(s*u,y,v) for u,v in [(224,-921),(224,DECK),(376,DECK),(470,DECK+52),(470,-921)][::s]] for y in (-460,752)],shell,False)
    box(s*224,146,DECK+3,7,1212,34,shell,2)
    rod((s*376,-460,DECK+1),(s*376,752,DECK+1),3,shell,8)
    # Smooth wall with a raised band, seams and access plates.
    box(s*487,146,-380,50,1212,300,shell,3)
    box(s*466,146,-412,18,1212,30,shell,4)
    box(s*463,146,-560,10,1212,26,shell,3)
    for y in range(-420,620,130):
        for z in (-452,-540):
            rod((s*463,y,z),(s*459.6,y,z),4.2,rim,10)
    for y in range(-355,620,260):
        box(s*461.4,y,-496,2,1.6,96,rim)
    # Placards on the wall.
    for y,w in ((330,96),(210,70)):
        box(s*461,y,-452,3,w,70,plate,1)
    # Hose along the wall, with its clamps.
    rod((s*452,-460,-582),(s*452,560,-582),7,rubber,16)
    for y in range(-380,560,190):
        box(s*452,y,-572,18,14,20,rim,2)

# --- Left, beside the seat -------------------------------------------------------------
with inner(-1):
    panel(37,650,74,64)
    toggle(18,650,'BRAKE',1)
    toggle(54,650,'FIRE TST',0)
    text(18,676,6.4,'PRESSURE',2.8)

    panel(-38,585,72,190,'GND PWR')
    for i,(x,y) in enumerate(((-16,632),(-52,610),(-16,586),(-52,562))):
        toggle(x,y,str(i+1)+' AUTO',0)
    toggle(-20,530,'RESET',0)
    text(-52,518,6.4,'EXT PWR',3.6)

    # Throttle quadrant: the slot, its words and the friction lever.
    panel(37,462,74,306)
    box(30,470,7.4,30,262,3,rubber,4)
    for x in (21,39):
        box(x,470,8,7,254,2,glass,2)
    for y,word in ((590,'MAX'),(512,'MIL'),(396,'IDLE'),(352,'OFF')):
        text(58,y,6.4,word,4)
        stroke(48,y-7,68,y-7,6.4,.8,ink)
    text(61,462,6.4,'FRICT',3.4)
    box(63,440,16,8,40,10,rim,2)
    box(63,424,26,13,12,16,ivory,2)

    panel(-38,398,72,176,'EXT LT')
    knob(-20,446,'FORM',.5,10)
    knob(-54,420,'POS',.7,10)
    toggle(-18,404,'STRB',0)
    dial(-22,362,'IDENT',[(.9,'A'),(.4,'B'),(-.4,'C'),(-.9,'D')],.1,9)
    toggle(-56,338,'INTR WNG',-1)

    panel(0,268,WIDE,78)
    text(0,300,6.4,'EXT TANKS     FUEL',4)
    guard(-50,262,'PROBE',ivory)
    for x,name in ((-16,'LM-RM'),(16,'LI-RI'),(50,'CTR')):
        toggle(x,274,name,0)
    toggle(50,244,'DUMP',-1)
    text(-4,250,6.4,'ORIDE - NORM - STOP',2.8)

    panel(0,192,WIDE,68)
    dial(-42,186,'RUD TRIM',[(.9,'L'),(-.9,'R')],0,13)
    disk(-42,186,26,6,4,rim,16)
    text(-42,164,6.4,'T-O TRIM',3)
    guard(8,190,'GAIN',safety)
    button(46,190,'RESET',8)
    text(64,190,6.4,'FCS',3.6)

    panel(0,66,WIDE,178)
    for j,names in enumerate((('ICS','WPN','MIDS A','AUX'),('VOX','RWR','MIDS B','TCN'))):
        for i,name in enumerate(names):
            knob(-51+i*34,130-j*36,name,(-1)**i*.5,8)
    stroke(-68,76,68,76,6.4,.9,ink)
    stroke(-22,74,-22,-16,6.4,.9,ink)
    stroke(28,74,28,-16,6.4,.9,ink)
    toggle(-46,50,'COMM',0)
    toggle(-46,8,'CIPHER',-1)
    toggle(3,56,'ILS',1)
    dial(3,12,'CHAN',[(.9,'6'),(.45,'12'),(-.45,'18'),(-.9,'20')],-.4,11)
    toggle(50,56,'MASTER',1)
    toggle(50,24,'MODE 4',0)
    toggle(50,-6,'CRYPTO',0)

    panel(-26,-62,96,68)
    toggle(-54,-62,'OBOGS',1)
    text(-10,-40,6.4,'OXY FLOW',4)
    disk(2,-64,16,17,10,ivory,28)
    box(2,-64,22,34,9,8,ivory,2)
    box(50,-120,8,46,186,8,plate,3)
    for y,r in ((-60,15),(-116,18),(-172,16)):
        disk(50,y,14,r+3,8,rim,28)
        disk(50,y,17,r,8,rubber,28)
    box(-26,-190,6,96,176,8,plate,3)
    disk(-26,-180,20,32,14,shell,28)
    disk(-26,-180,26,13,8,ivory,24)
    text(-26,-180,26.4,'HI FLOW',3.4,plate)
    box(0,-345,6,WIDE,120,8,plate,3)

# --- Left, against the wall ------------------------------------------------------------
with outer(-1):
    box(0,560,5,SLOPE,120,7,shell,3)
    for x in (-40,40):
        for y in (515,605):
            screw(x,y,5)
    panel(6,455,90,82)
    guard(-14,456,'GEN TIE')
    text(26,466,6.4,'RESET',3.8)
    text(26,446,6.4,'NORM',3.8)
    panel(4,320,96,170)
    text(-20,392,6.4,'APU',5)
    toggle(-20,362,'ON',1)
    text(24,380,6.4,'READY',3.8)
    disk(24,362,9,7,3,rubber,20)
    disk(24,362,10.4,5.4,3,led,20)
    stroke(-40,334,48,334,6.4,.9,ink)
    text(4,322,6.4,'ENG CRANK',4.6)
    toggle(4,292,'L    R',live='START')
    danger(4,290,70,48,4)
    panel(4,164,96,126,'ANT SEL')
    toggle(4,184,'IFF',0)
    toggle(4,138,'COMM 1',0)
    panel(4,14,96,158)
    toggle(4,52,'HYD ISOL',-1)
    stroke(-40,24,48,24,6.4,.9,ink)
    toggle(4,-20,'MC',0)
    text(-26,-20,6.4,'1 OFF',3)
    text(34,-20,6.4,'2 OFF',3)
    box(4,-190,6,96,230,8,plate,3)
    for y in (-290,-90):
        for x in (-34,42):
            screw(x,y,6)
    for i in range(8):
        disk(-22+i%4*18,-150-i//4*24,10,5,5,rubber)
        disk(-22+i%4*18,-150-i//4*24,13,3.4,4,nickel)

# --- Right, beside the seat ------------------------------------------------------------
with inner(1):
    panel(0,618,WIDE,140)
    disk(-34,652,4,27,6,rim,40)
    disk(-34,652,6,25,3,rubber,40)
    disk(-34,652,6.35,23,1,glass,40)
    for i in range(15):
        with local(-34,652,6.7,.98-i*.14):
            stroke(0,21,0,15 if i%7 == 0 else 18,0,1 if i%7 == 0 else .6,ink)
    text(-46,656,6.8,'16',4)
    text(-22,656,6.8,'30',4)
    text(-34,643,6.8,'BATTERY',3.2)
    text(-34,637.6,6.8,'VOLTS',3.2)
    with part('Needle VOLTS',-34,652,7.3):
        stroke(0,-5,0,19,0,1.4,ink)
        stroke(0,0,0,11,.15,2.6,ink)
    button(34,654,'RESET',9)
    toggle(-50,590,'L GEN',1)
    toggle(2,590,'BATT',live='BATT')
    toggle(52,590,'R GEN',1)
    text(0,560,6.4,'ELEC',4)

    panel(0,484,WIDE,122)
    text(-64,484,6.4,'',4)
    toggle(-44,510,'MODE',1)
    dial(4,508,'CABIN TEMP',[(1.9,'COLD'),(-1.9,'HOT')],.2,11)
    toggle(52,510,'CABIN',1)
    toggle(-46,456,'PITOT',0)
    toggle(-14,456,'ENG A-ICE',0)
    dial(40,456,'BLEED AIR',[(1.57,'L'),(-1.57,'R')],0,13)
    disk(40,456,27,7,3,rim,20)

    panel(0,362,WIDE,116)
    knob(-48,388,'CONSOLES',.6,12)
    knob(0,388,'INST PNL',.4,12)
    knob(48,388,'FLOOD',0,12,live='FLOOD')
    toggle(-54,338,'LT TEST',-1)
    knob(-18,336,'WARN-CAUT',.7,11)
    knob(18,336,'CHART',1.6,11)
    knob(54,336,'MODE NVG',0,10,live='NVG')

    panel(0,254,WIDE,92)
    for x,a,b in ((-56,'PWR','HOSE'),(-30,'STORE','TRANS')):
        toggle(x,276,a,0)
        toggle(x,238,b,0)
    text(12,290,6.4,'REFUEL',4)
    counter(6,274,'0000',9,13)
    button(42,274,'RST',4)
    for i,word in enumerate(('STOW','RDY','XFR','PRESS')):
        disk(-6+i%2*20,248-i//2*18,9,4,3,led if i == 1 else amber,14)
        text(-6+i%2*20,240-i//2*18,6.4,word,2.6)
    box(48,236,14,38,18,9,safety,2)
    text(48,236,14.4,'HOSE CUT',3.6,plate)
    disk(60,274,9,6,3,red,16)

    panel(0,146,WIDE,116)
    for x,name in ((-46,'FLIR'),(0,'LTD-R'),(46,'LST-NFLR')):
        toggle(x,176,name,1 if x < 0 else -1)
    dial(-34,126,'RADAR',[(1.57,'OFF'),(.75,'STBY'),(-.75,'EMERG')],0,14,'RADAR')
    dial(36,126,'INS',[(1.57,'OFF'),(.75,'CV'),(-.75,'NAV'),(-1.57,'IFA')],-.7,14)
    text(0,96,6.4,'SNSR',4)

    box(0,38,6,WIDE,92,8,plate,3)
    for x in (-64,64):
        for y in (2,74):
            screw(x,y,6)
    text(0,58,6.4,'AIRCRAFT  F-A-18F',4.6)
    for i in range(3):
        text(0,44-i*12,6.4,('MAX  NZ  7.5','VMO  M  1.6','NOTE  CHECK  WINGS')[i],3.8)
    box(0,-140,6,WIDE,250,8,plate,3)
    # Stowed map case.
    box(0,-140,34,112,200,30,rubber,8)
    box(0,-60,38,40,14,10,rim,2)

# --- Right, against the wall -----------------------------------------------------------
with outer(1):
    box(0,560,5,SLOPE,120,7,shell,3)
    for x in (-40,40):
        for y in (515,605):
            screw(x,y,5)
    panel(-4,412,96,170)
    text(14,478,6.4,'DEFOG',4.6)
    text(-28,462,6.4,'HIGH',3.6)
    text(-28,372,6.4,'LOW',3.6)
    box(-28,418,7.4,12,76,3,rubber,3)
    rod((-28,424,6),(-28,428,34),3,nickel,12)
    box(-20,428,44,34,13,12,ivory,4)
    stroke(-46,362,38,362,6.4,.9,ink)
    toggle(20,350,'WINDSHLD',0)
    text(20,396,6.4,'ANTI ICE',3.6)
    text(20,340,6.4,'',3)
    panel(-4,254,96,126)
    text(-4,300,6.4,'UTILITY LIGHT',4)
    # Lamp on its bracket with a coiled lead.
    box(-8,244,20,24,36,14,rim,3)
    rod((-8,252,22),(-8,262,44),9,rim,18)
    with local(-8,262,50,-.5,'X'):
        loft([oval(0,0,z,r,r,28) for z,r in ((-24,13),(6,15),(12,19),(24,19))],rubber)
        disk(0,0,24.6,16.4,2,glass,28)
    for i in range(9):
        with local(20,216+i*6,14):
            loft([oval(0,0,z,r,r,14) for z,r in ((-5,8),(0,10),(5,8))],rubber)
    # Canopy switch, then the jettison handle in its stripes.
    panel(-4,110,96,142)
    text(-4,166,6.4,'CANOPY',4.6)
    toggle(-28,138,'OPEN',0)
    danger(16,110,40,92,5)
    box(16,118,24,16,56,18,safety,4)
    for i in range(5):
        stroke(10,96+i*11,22,101+i*11,24.3,4,rubber)
    text(-28,84,6.4,'JETT',4.6)
    box(-4,-140,6,96,320,8,plate,3)
    for y in (-280,0):
        for x in (-42,34):
            screw(x,y,6)

# --- Throttles: twin arms and one wide barrel cut in two -------------------------------
for name,arm,at,wide in (('L',21,-24,66),('R',39,45,68)):
    with inner(-1):
        with part('Throttle '+name,arm,462,-10), local(-arm,0,10):
            box(arm,0,94,7,26,94,rail,2)
            with local(at,4,110,tau/4,'Y'):
                # Rounded blocks side by side, drawn along the pivot axis.
                loft([oval(0,0,z,r*.8,r,28,.7) for z,r in [(-wide/2,24),(-wide/2+3,30),(wide/2-3,30),(wide/2,24)]],grip)
                for z in (-wide/2+9,wide/2-9):
                    loft([oval(0,0,z+d,24.6,30.8,28,.7) for d in (-1.4,1.4)],rubber)
            if name == 'R':
                # Finger controls on the inboard end.
                with local(at+wide/2,4,110,tau/4,'Y'):
                    disk(-6,8,8,12,8,rim,24)
                    loft([oval(-6,8,z,r,r,20) for z,r in ((8,8),(14,8),(18,5))],ivory)
                    disk(11,-10,6,6.6,6,rubber)
                    disk(11,-10,9,5,4,red)
                    box(-7,-16,9,9,14,8,ivory,2)
            else:
                box(at-10,-22,128,14,10,12,ivory,2)
                disk(at+12,-20,130,6,10,red,16)
                box(at-32,2,116,3,30,30,rim,1)

# --- Centre stick ----------------------------------------------------------------------
with local(0,452,-905):
    loft([oval(0,0,z,r,r,28) for z,r in ((-10,70),(4,70),(12,58))],shell)
    loft([oval(0,0,z,r,r,28) for z,r in ((12,54),(20,49),(26,55),(34,45),(40,50),(48,39),(54,44),(62,33),(68,37),(78,27))],rubber)
    with part('Stick',0,0,20), local(0,0,-20):
        loft([oval(0,y,z,r,r,24) for z,r,y in ((60,25,0),(76,22,0),(130,19,2),(210,17,6))],grip)
        loft([oval(0,y,z,r,r,24) for z,r,y in ((204,21,6),(209,24,6),(226,24,7),(231,20,7))],rim)
        disk(0,7,238,14,10,rubber,24)
        with local(0,6,112):
            stick_grip()

build('Hornet side consoles', str(Path(__file__).with_suffix('.glb')), 'Hornet')

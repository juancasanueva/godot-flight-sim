"""Bake the F-15E side consoles, centre stick and throttles. Dimensions are mm from pilot eye, Y forward."""
from contextlib import contextmanager
from math import cos, sin, tau
from pathlib import Path

import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *

# Charcoal panels and light knobs in a pale tub with darker walls.
for coat,rgb in [(shell,'848d95'),(rail,'222425'),(rim,'4a4c4c'),(plate,'2a2d30'),(ivory,'aeb4ba'),(grip,'3a3d3f'),(red,'b3241c')]:
    recolor(coat,rgb)
wall = paint('Side wall', '4d565f', .12, .7)
collar = paint('Switch collar', 'b0532c', .1, .6)
jade = paint('Guard green', '2f6b45', .1, .6)

DECK = -640
WIDE = 148 # Of the panels beside the seat.
SLOPE = 98 # Of the panels at the wall.
TILT = .14


@contextmanager
def inner(s):
    with local(s*300,0,DECK):
        yield


@contextmanager
def outer(s):
    with local(s*376,0,DECK,-s*TILT,'Y'), local(s*51,0,0):
        yield


def switch(x, y, title, up='ON', low='OFF', way=1, live=None, mid=''):
    """Bat switch in its orange collar, with a word at each end."""
    text(x,y+22,6.4,title,3.7)
    text(x,y+14.6,6.4,up,3)
    text(x,y-14.6,6.4,low,3)
    if mid:
        text(x+15,y,6.4,mid,3)
    disk(x,y,7.4,8.6,2,nickel,20)
    disk(x,y,7.8,6.8,2,collar,20)
    disk(x,y,9.4,4.6,3,rubber,14)
    if live:
        with part('Switch '+live,x,y,9):
            lever(0,0,-9,0)
    else:
        lever(x,y,0,way*5)


def dial(x, y, title, words, angle, r=11, live=None):
    """Rotary switch with its positions around it."""
    knob(x,y,'',angle,r,ivory,live)
    text(x,y+r+13,6.4,title,3.8)
    for a,word in words:
        text(x-sin(a)*(r+9),y+cos(a)*(r+6),6.4,word,2.9)


def star(x, y, title, angle, r=9):
    """Fluted knob, bright at the clockwise end."""
    disk(x,y,8,r+2,3,rubber,24)
    for i in range(6):
        with local(x,y,8,angle+i*tau/6):
            box(0,r*.55,13,r*.72,r*.9,13,ivory,2)
    disk(x,y,20,r*.72,12,ivory,20)
    with local(x,y,20.6,angle):
        stroke(0,0,0,r*.9,0,1.4,plate)
    text(x,y+r+8,6.4,title,3.6)


def button(x, y, title, r=6, mat=rim):
    text(x,y+r+7,6.4,title,3.4)
    disk(x,y,8,r+2,3,rubber,20)
    disk(x,y,11,r,4,mat,20)


def guard(x, y, title, mat=red, low=''):
    """A lever under its hinged cover."""
    text(x,y+27,6.4,title,3.6)
    box(x,y,7,25,42,2,rubber,1)
    for i in (-9,9):
        box(x+i,y,17,3,38,11,mat,1)
    with local(x,y-2,19,.12,'X'):
        box(0,0,3,21,36,4,mat,1.5)
        box(0,-18,2,21,5,10,mat,1)
    if low:
        text(x,y-27,6.4,low,3.2)


def blank(x, y, w, h):
    box(x,y,5,w,h,7,rubber,3)
    box(x,y,6,w-2,h-2,2,plate,3)
    for a in (-1,1):
        for b in (-1,1):
            screw(x+a*(w/2-6),y+b*(h/2-6),6)


def rule(x, y, u, v):
    stroke(x,y,u,v,6.4,.8,ink)


# --- Tub -------------------------------------------------------------------------------
for s in (-1,1):
    # Boxes under the panels, open where the legs go.
    loft([[(s*u,y,v) for u,v in [(224,-921),(224,DECK),(376,DECK),(472,DECK+13.5),(472,-921)][::s]] for y in (-460,752)],shell,False)
    box(s*224,146,DECK+3,7,1212,34,shell,2)
    for i in range(30):
        rod((s*221,-440+i*40,DECK-14),(s*219.4,-440+i*40,DECK-14),2.6,rim,8)
    # Dark wall between pale frames, with a duct along its foot.
    box(s*492,146,-420,44,1212,300,wall,3)
    for y in (-330,-70,190,428,640):
        box(s*464,y,-420,22,46,210,shell if y in (190,640) else wall,3)
        for z in (-446,-560):
            for d in (-12,12):
                rod((s*453,y+d,z),(s*450.6,y+d,z),4.6,nickel if d > 0 else rim,6)
    for y in range(-440,740,60):
        rod((s*470,y,-604),(s*468,y,-604),2.6,rim,8)
    rod((s*463,-460,-592),(s*463,752,-592),6,rubber,16)
    rod((s*464,-460,-576),(s*464,752,-576),4,wall,14)
    box(s*468,310,-452,6,150,26,rail,2)

# --- Left, beside the seat -------------------------------------------------------------
with inner(-1):
    # Nuclear consent, under its red guard.
    panel(40,680,68,92)
    guard(40,684,'JETTISON ENABLE',red,'SAFE')
    text(40,648,6.4,'NUC',4.6)
    # Control augmentation.
    panel(-34,650,78,152)
    for y,word in ((700,'YAW'),(658,'ROLL'),(616,'PITCH')):
        switch(-16,y,word,'ON','OFF',1,mid='RESET')
    button(-54,694,'BIT',5.4,glass)
    switch(-54,650,'TF COUPLE','','OFF',-1)
    button(-54,606,'T/O TRIM',7,rim)
    disk(-54,588,8.6,5,4,lamp,20)
    text(-34,582,6.4,'C A S',4.6)
    blank(40,596,68,72)
    text(40,604,6.4,'F-15E',7)
    text(40,588,6.4,'91-0318',4.6)

    # Throttle quadrant: an arched drum with brushed slots.
    def drum(x0, x1, h, reach, mat):
        profile = [(462+reach*cos(tau/2*i/20),6+h*sin(tau/2*i/20)) for i in range(21)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    drum(-64,70,30,146,rail)
    for x in (-34,22):
        drum(x-7,x+7,31.4,146,glass)
    for y,word,z in ((566,'MAX',30.2),(512,'MIL',36),(404,'IDLE',36),(352,'OFF',28)):
        with local(-6,y,z,-(y-462)/330,'X'):
            box(0,0,1,38,12,1.4,plate,1)
            text(0,0,1.4,word,5)
    # Friction lever on the inboard face.
    rod((70,462,14),(74,462,14),11,rim,24)
    box(75,430,24,7,64,9,rim,3)
    disk(75,398,30,8,14,rubber,20)
    text(56,330,6.4,'FRICTION',3.4)
    switch(56,302,'RUD ADJ','','',0)

    # Outside lights, then the sensors.
    panel(40,216,68,150)
    text(40,280,6.4,'EXT LT',4.6)
    dial(40,248,'FORMATION',[(.9,'1'),(.45,'2'),(-.45,'4'),(-.9,'BRT')],-.6,9)
    switch(24,204,'ANTI COL','ON','OFF',0)
    switch(57,204,'VT FLD','BRT','OFF',-1)
    dial(40,160,'POSITION',[(.9,'OFF'),(.45,'1'),(-.45,'4'),(-.9,'FLASH')],-.3,9)
    panel(-34,196,78,190)
    text(-34,282,6.4,'SENSOR',4.6)
    switch(-54,250,'TF RDR','ON','OFF',0)
    switch(-15,250,'RDR ALT','ON','OFF',1)
    dial(-16,196,'RADAR',[(1.57,'OFF'),(.7,'STBY'),(-.7,'ON'),(-1.57,'EMERG')],0,11,'RADAR')
    dial(-54,196,'INS',[(.9,'OFF'),(.3,'GC'),(-.7,'NAV')],-.7,9)
    star(-54,150,'NAV FLIR',.4)
    switch(-16,144,'NF','ON','OFF',0)
    button(-54,114,'CC RESET',6,ivory)
    dial(-16,112,'',[(.9,'OFF'),(-.9,'HOLD')],.5,8)
    blank(0,38,WIDE,106)
    blank(0,-80,WIDE,122)
    box(0,-250,6,WIDE,200,8,plate,3)

# --- Left, at the wall -----------------------------------------------------------------
with outer(-1):
    panel(0,662,SLOPE,128)
    text(0,720,6.4,'MISC',4.6)
    switch(-26,692,'ROLL RATIO','AUTO','EMERG',1)
    switch(26,692,'ANTI SKID','NORM','OFF',1)
    switch(-30,636,'L INLET','AUTO','EMER',1)
    switch(0,636,'R INLET','AUTO','EMER',1)
    switch(32,636,'LDG LT','LDG','TAXI',1)
    panel(0,526,SLOPE,136)
    text(0,588,6.4,'FUEL',4.6)
    for x,word in ((-32,'WING'),(0,'CTR'),(32,'CONF')):
        switch(x,558,word,'NORM','STOP',1)
    switch(-32,504,'DUMP','DUMP','NORM',-1)
    switch(0,504,'EMER TR','L','R',0)
    # Slipway: a wide paddle.
    text(32,526,6.4,'SLIPWAY',3.6)
    box(32,504,7,16,34,3,rubber,2)
    box(32,498,26,14,9,22,nickel,3)
    text(32,480,6.4,'CLOSE',3)
    blank(0,392,SLOPE,124)
    for i,word in enumerate(('TIRE  LIMIT  217','GEAR  250','CANOPY  60','PLACARD  SPEEDS')):
        text(0,366+i*16,6.4,word,4)
    # Volume, radios and identification.
    panel(0,222,SLOPE,208)
    text(0,318,6.4,'VOL   RAD   IFF',4)
    for i,word in enumerate(('CAUTION','ICS','ILS')):
        star(-32+i*32,292,word,.4-i*.4,8.4)
    for j,names in enumerate((('CRYPTO','MIC','TONE'),('UHF ANT','VHF ANT','CIPHER'),('MODE 4','REPLY','MASTER'))):
        rule(-44,264-j*56,44,264-j*56)
        for i,word in enumerate(names):
            switch(-32+i*32,234-j*52,word,('HOLD','ON','UHF 1')[i],('ZERO','OFF','UHF 2')[i],(i+j)%3-1)
    blank(0,52,SLOPE,124)
    blank(0,-90,SLOPE,150)
    # Breaker field behind the elbow.
    box(0,-270,6,SLOPE,180,8,plate,3)
    for i in range(24):
        disk(-36+i%6*14.4,-210-i//6*26,10,5,5,rubber)
        disk(-36+i%6*14.4,-210-i//6*26,13,3.4,4,nickel)


# Guards on the left wall, their red covers hanging down, and the seat's placard.
def hanging(s, y, word, z=-500):
    box(s*452,y,z+36,14,34,14,rubber,2)
    box(s*448,y,z+26,20,24,62,red,3)
    box(s*443,y,z-32,14,24,12,red,2)
    with local(s*437.6,y,z,-s*tau/4,'Y'), local(0,0,0,-tau/4*s):
        box(0,0,.5,15,42,1,rubber,1)
        for i,c in enumerate(word):
            text(0,15-i*10,.9,c,7)


for y,word in ((602,'VMAX'),(392,'FLY'),(150,'EWWS')):
    hanging(-1,y,word)
box(-452,470,-476,3,16,70,rubber,1)
with local(-449.6,470,-511,tau/4,'Y'), local(0,0,0,tau/4):
    for i,c in enumerate('SEATADJ'):
        text(0,27-i*9,.4,c,6.4)
rod((-452,494,-505),(-436,494,-505),4,nickel,14)
# Emergency refuelling handle in its stripes.
with outer(-1), local(-34,20,30,-tau/4*.9,'Y'):
    danger(0,0,20,70,6)

# --- Right, beside the seat ------------------------------------------------------------
with inner(1):
    # Oxygen regulator with its gauge, flow window and three coloured levers.
    panel(0,648,WIDE,156)
    text(0,578,6.4,'OXYGEN',4.8)
    disk(-38,694,7,25,5,rim,40)
    disk(-38,694,8,23,3,glass,40)
    for i in range(6):
        with local(-38,694,8.4,2.2-i*.24):
            box(0,16,.3,5,7,.4,jade)
    for i,word in enumerate(('25','50','75','100','200','300','400')):
        a = 2.2-i*.72
        text(-38-sin(a)*15,694+cos(a)*15,8.8,word,3.6)
        with local(-38,694,8.5,a):
            stroke(0,22,0,19,0,.8,ink)
    with local(-38,694,9.2,.9):
        stroke(0,-4,0,17,0,1.6,ink)
    text(30,714,6.4,'FLOW',3.8)
    box(30,698,7.6,30,12,3,glass,5)
    box(30,698,8.4,14,8,1,ink,3)
    for x,mat,up,low in ((-44,red,'EMER','TEST'),(0,ink,'100 PCT','NORM'),(44,jade,'ON','OFF')):
        text(x,650,6.4,up,3.4)
        text(x,602,6.4,low,3.4)
        box(x,626,7,13,36,3,rubber,2)
        box(x,630,24,10,13,20,mat,2)
        rod((x,630,20),(x,634,34),5,mat,14)
    # Engine panel. The emergency generator feeds the jet before the engines do.
    panel(0,478,WIDE,178)
    text(0,396,6.4,'ENGINE',4.8)
    for x,word in ((-54,'L GEN'),(-26,'R GEN')):
        switch(x,530,word,'ON','OFF',1)
    switch(8,530,'EMERG GEN','AUTO','OFF',live='BATT',mid='MAN')
    switch(54,530,'EXT PWR','NORM','RESET',1)
    rule(-68,506,68,506)
    for x,word in ((-54,'L CONTR'),(-20,'R CONTR')):
        switch(x,478,word,'ON','OFF',1)
    text(16,494,6.4,'READY',3.4)
    disk(16,480,9,7,4,rubber,20)
    disk(16,480,10.4,5.4,3,led,20)
    switch(50,478,'STARTER','ON','OFF',1)
    for x,word in ((-34,'L ENG MASTER'),(34,'R ENG MASTER')):
        guard(x,424,word,jade)
    blank(0,336,WIDE,98)
    blank(0,232,WIDE,98)
    with local(0,284,6.6):
        box(0,0,0,WIDE,10,1,amber)
    for i in range(14):
        disk(-56+i%7*18.6,216+i//7*30,8,4.4,3,shell,14)
    box(0,120,16,110,86,12,shell,4)
    for x in (-42,42):
        for y in (90,150):
            screw(x,y,17)
    box(0,-20,6,WIDE,180,8,plate,3)
    box(0,-20,34,112,140,30,rubber,8)
    box(0,-210,6,WIDE,180,8,plate,3)

# --- Right, at the wall ----------------------------------------------------------------
with outer(1):
    panel(0,672,SLOPE,108)
    text(-34,632,6.4,'ECS',4.4)
    box(-30,690,9,20,20,4,rubber,2)
    box(-30,690,11,16,16,3,glass,1)
    text(-30,706,6.4,'OXY TEST',3.2)
    switch(26,696,'ANTI FOG','HOT','COLD',0,mid='N')
    for x,word in ((-12,'WSHLD'),(14,'PITOT'),(38,'ENG')):
        switch(x,646,word,'ON','OFF',1 if x == 14 else -1)
    panel(0,556,SLOPE,116)
    text(0,506,6.4,'AIR COND',4.4)
    switch(-30,590,'AIR FLOW','MAX','MIN',0)
    dial(22,588,'AIR SOURCE',[(1.57,'L'),(0,'BOTH'),(-1.57,'R')],0,10)
    switch(-30,536,'TEMP','AUTO','OFF',1,mid='MAN')
    dial(22,534,'',[(1.4,'COLD'),(-1.4,'HOT')],.3,10)
    panel(0,398,SLOPE,192)
    text(0,310,6.4,'INTERIOR LT',4.6)
    star(-30,464,'CONSOLE',.6)
    star(4,464,'INST PNL',.2)
    star(36,464,'UFC',-.4)
    switch(-32,414,'LT TEST','ON','OFF',-1)
    knob(4,414,'DAY-NIGHT',0,9,live='NVG')
    switch(36,414,'STBY CMP','ON','OFF',-1)
    star(-30,360,'CHART',1.2)
    knob(4,360,'STORM FLD',0,10,live='FLOOD')
    star(36,360,'WARN CAUT',-.6)
    text(4,340,6.4,'OFF     BRT',3)
    blank(0,226,SLOPE,140)
    blank(0,72,SLOPE,150)
    blank(0,-90,SLOPE,150)
    box(0,-270,6,SLOPE,180,8,plate,3)

# Hose of the oxygen mask, from the console to the pilot.
curve = [(236,-80,DECK+34),(238,20,DECK+66),(222,96,DECK+58),(196,130,DECK+10),(176,90,DECK-20)]
for p,q in zip(curve,curve[1:]):
    n = 9
    for i in range(n):
        a = Vector(p).lerp(Vector(q),i/n)
        b = Vector(p).lerp(Vector(q),(i+.62)/n)
        c = Vector(p).lerp(Vector(q),(i+1)/n)
        rod(a,b,14,rubber,16)
        rod(b,c,12,rim,16)

# --- Throttles: two tall rounded grips side by side ------------------------------------
for name,at in (('L',-34),('R',22)):
    with inner(-1):
        with part('Throttle '+name,at,462,-10), local(0,0,10):
            box(0,0,96,8,30,90,rail,2)
            wide = 26.4
            loft([oval(0,y,z,a,b,32,.62) for z,y,a,b in
                  [(84,2,wide*.7,26),(90,2,wide*.92,34),(104,2,wide,41),(130,3,wide,45),(156,0,wide,44),(172,-6,wide*.97,38),(183,-12,wide*.86,28),(188,-15,wide*.6,18)]],grip)
            # Seam across the top and the finger lift ahead of it.
            loft([oval(0,y,z,a,b,32,.62) for z,y,a,b in [(141,2,wide+.5,45.6),(143.4,2,wide+.5,45.6)]],rubber)
            box(0,50,122,30,9,34,nickel,3)
            if name == 'R':
                # Controls under the thumb, on the inboard face.
                with local(wide-1,0,132,tau/4,'Y'):
                    disk(-26,10,7,11,8,rim,24)
                    disk(-26,10,14,7,8,ivory,24)
                    for i in range(3):
                        disk(-26,10,15+i,7-i*1.6,1,ivory,24)
                    disk(0,2,7,10,8,rim,6)
                    loft([oval(0,2,z,r,r,20) for z,r in ((7,8),(12,8),(16,5))],nickel)
                    box(24,-4,12,15,22,12,ivory,3)
                    disk(26,20,8,6,8,red,20)
            else:
                # Wheel for the elevation of the antenna.
                with local(-6,-22,182,tau/4,'Y'):
                    disk(0,0,8,12,16,rim,32)
                    for i in range(16):
                        with local(0,0,0,i*tau/16):
                            box(0,12,8,2,2,16,rubber)
                box(12,-40,150,16,8,18,ivory,3)

# --- Centre stick ----------------------------------------------------------------------
with local(0,452,-905):
    loft([oval(0,0,z,r,r,28) for z,r in ((-10,70),(4,70),(12,58))],shell)
    loft([oval(0,0,z,r,r,28) for z,r in ((12,54),(20,49),(26,55),(34,45),(40,50),(48,39),(54,44),(62,33),(68,37),(78,27))],rubber)
    with part('Stick',0,0,20), local(0,0,-20):
        loft([oval(0,y,z,r,r,24) for z,r,y in ((60,25,0),(76,22,0),(130,19,2),(210,17,6))],shell)
        loft([oval(0,y,z,r,r,24) for z,r,y in ((204,21,6),(209,24,6),(226,24,7),(231,20,7))],rim)
        disk(0,7,238,14,10,rubber,24)
        with local(0,6,112):
            stick_grip()

build('Strike side consoles', str(Path(__file__).with_suffix('.glb')), 'Strike')

"""Bake the F-15E side consoles, centre stick and throttles. Dimensions are mm from pilot eye, Y forward."""
from math import cos, sin, tau
from pathlib import Path

import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_trays import *

# Charcoal panels and light knobs in a pale tub with darker walls.
for coat,rgb in [(shell,'848d95'),(rail,'222425'),(rim,'4a4c4c'),(plate,'2a2d30'),(ivory,'aeb4ba'),(grip,'3a3d3f'),(red,'b3241c')]:
    recolor(coat,rgb)

# --- Tub -------------------------------------------------------------------------------
tub()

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

    quadrant()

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

hose()
throttles()
stick()

build('Strike side consoles', str(Path(__file__).with_suffix('.glb')), 'Strike')

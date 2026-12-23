"""Bake the F-15EX side consoles, centre stick and throttles. Dimensions are mm from pilot eye, Y forward."""
from math import cos, sin, tau
from pathlib import Path

import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_trays import *

# Charcoal all over, with bare steel levers and grey knobs.
for coat,rgb in [(shell,'3d4145'),(rail,'26282b'),(rim,'4a4c4e'),(plate,'292b2f'),(ivory,'8f949c'),(grip,'34373a'),(red,'c3151c'),(wall,'2f3337'),(jade,'2d8a63'),(nickel,'b4aea2')]:
    recolor(coat,rgb)
orange = paint('Danger orange', 'e08a1c', .1, .6, .3)
moss = paint('Oxygen hose', '4f7d5e', .04, .72)
bare = paint('Brushed quadrant', '6d625a', .55, .46)
brush = paint('Brush seal', '2a1d1c', .02, .95)

# --- Tub -------------------------------------------------------------------------------
tub()


def side_title(x, y, word, size=4.6):
    """Name of a panel, one letter below the other."""
    for i,c in enumerate(word):
        text(x,y+(len(word)-1)*size*.62-i*size*1.24,6.4,c,size)


def bars(x, y, w, h):
    """Orange and white diagonal bars beside a guarded switch."""
    box(x,y,6.6,w,h,1,ink)
    n = int(h/9)
    for i in range(n):
        v = y-h/2+(i+.5)*h/n
        stroke(x-w/2+1.4,v-2.6,x+w/2-1.4,v+2.6,6.8,4.4,orange)


# --- Left, beside the seat -------------------------------------------------------------
with inner(-1):
    # Red placard ahead of the panels.
    box(0,737,6,128,10,2,red,1)
    text(0,737,6.4,'CAUTION: DO NOT LOWER GEAR ABOVE 250 KT',4,ink)
    # Battery.
    panel(0,696,WIDE,68)
    switch(-22,694,'BATTERY','ON','OFF',live='BATT')
    disk(28,698,8,19,4,rim,40)
    disk(28,698,8.6,17,3,glass,40)
    for i in range(12):
        with local(28,698,9,1.0-i*.18):
            box(0,12,.3,2.6,4,.4,red if i < 4 else amber if i < 8 else jade)
    text(17,697,9.2,'20',3.4)
    text(39,697,9.2,'30',3.4)
    text(28,688,9.2,'BATTERY',2.7)
    with local(28,696,9.4,-.55):
        stroke(0,-3,0,13,0,1.2,ink)
    side_title(66,696,'ELEC')
    # Flight controls.
    panel(0,612,WIDE,94)
    button(-44,636,'RESET',6,rubber)
    text(-44,617,6.4,'BIT',4)
    box(-44,596,7,25,25,2,ink,0)
    box(-44,596,7.4,22.6,22.6,2,plate,0)
    box(-44,596,11,14,14,5,ivory,1)
    guard(-2,618,'GAIN',red,'NORM')
    switch(34,628,'TF COUPLE','','OFF',1)
    text(28,592,6.4,'T/O TRIM',3.8)
    disk(34,580,9,8,4,nickel,24)
    disk(34,580,11,6,4,lamp,24)
    side_title(66,612,'FCS')

    quadrant(False)
    # Bare steel sector between brushes, with the marks of the throttle.
    for x0,x1,mat,lift in ((-26,14,bare,.9),(-63,-41,brush,.7),(-27.4,-26,ink,.95)):
        profile = [(462+146*cos(tau/2*i/20),6+(30+lift)*sin(tau/2*i/20)) for i in range(21)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    for y,word in ((556,'MAX'),(508,'MIL'),(424,'IDLE'),(372,'OFF')):
        t = (y-462)/146
        z = 6+30.9*(1-t*t)**.5
        with local(-6,y,z,-.24*t/(1-t*t)**.5,'X'):
            text(0,0,1.0,word,6.4)
            stroke(-19,-6,-13,-6,.9,.9,ink)
            stroke(13,-6,19,-6,.9,.9,ink)

    # Lights outside, then the sensors.
    panel(40,216,68,150)
    text(40,280,6.4,'EXT LT',4.6)
    dial(40,248,'FORMATION',[(.9,'OFF'),(-.9,'BRT')],-.6,9)
    switch(24,204,'ANTI COL','ON','OFF',0)
    switch(57,204,'VT FLD','BRT','OFF',-1)
    dial(40,160,'POSITION',[(.9,'OFF'),(.45,'1'),(-.45,'4'),(-.9,'FLASH')],-.3,9)
    panel(-34,196,78,190)
    text(-34,282,6.4,'SENSOR',4.6)
    switch(-54,250,'TF RDR','ON','OFF',0)
    switch(-15,250,'RDR ALT','ON','OFF',1)
    dial(-16,196,'RADAR',[(1.57,'OFF'),(.7,'STBY'),(-.7,'ON'),(-1.57,'EMERG')],0,11,'RADAR')
    dial(-54,196,'EGI',[(.9,'OFF'),(.3,'ALIGN'),(-.7,'NAV')],-.7,9)
    star(-54,150,'IRST',.4)
    switch(-16,144,'NF','ON','OFF',0)
    button(-54,114,'ADCP RESET',6,ivory)
    dial(-16,112,'',[(.9,'OFF'),(-.9,'HOLD')],.5,8)
    blank(0,38,WIDE,106)
    blank(0,-80,WIDE,122)
    box(0,-250,6,WIDE,200,8,plate,3)

# --- Left, at the wall -----------------------------------------------------------------
with outer(-1):
    panel(0,672,SLOPE,108)
    side_title(42,672,'MISC')
    switch(-26,696,'ANTI SKID','NORM','OFF',1)
    switch(14,696,'LDG LT','LDG','TAXI',1)
    switch(-26,644,'L INLET','AUTO','EMER',1)
    switch(14,644,'R INLET','AUTO','EMER',1)
    panel(0,532,SLOPE,160)
    side_title(42,532,'FUEL')
    switch(-32,580,'WING TANK','NORM','STOP',1)
    switch(0,580,'CTR TANK','NORM','STOP',1)
    switch(24,580,'CONF','NORM','STOP',1)
    rule(-42,550,30,550)
    text(-8,542,6.4,'SLIPWAY',4)
    switch(-8,508,'','OPEN','CLOSE',-1)
    text(14,508,6.4,'ORIDE',3)
    switch(-32,508,'DUMP','DUMP','NORM',-1)
    blank(0,392,SLOPE,108)
    for i,word in enumerate(('TIRE  LIMIT  217','GEAR  250','CANOPY  60','PLACARD  SPEEDS')):
        text(0,366+i*16,6.4,word,4)
    panel(0,222,SLOPE,208)
    side_title(42,262,'VOL')
    side_title(42,180,'MIC')
    for i,word in enumerate(('ILS','TACAN','ICS')):
        star(-32+i*28,292,word,.4-i*.4,8.4)
    rule(-44,268,34,268)
    text(-8,258,6.4,'VW/TONE SILENCE',3.8)
    disk(-8,238,8,11,3,nickel,30)
    disk(-8,238,10,9,4,rubber,30)
    for j,names in enumerate((('CRYPTO','MIC','CIPHER'),('MODE 4','REPLY','MASTER'))):
        rule(-44,220-j*56,34,220-j*56)
        for i,word in enumerate(names):
            switch(-32+i*28,190-j*52,word,('HOLD','ON','NORM')[i],('ZERO','OFF','EMER')[i],(i+j)%3-1)
    blank(0,52,SLOPE,124)
    blank(0,-90,SLOPE,150)
    box(0,-270,6,SLOPE,180,8,plate,3)
    for i in range(24):
        disk(-36+i%6*14.4,-210-i//6*26,10,5,5,rubber)
        disk(-36+i%6*14.4,-210-i//6*26,13,3.4,4,nickel)

# Lanyard of the canopy's jettison handle, down to its red flag.
rope = [(-418,628,-410),(-404,622,-470),(-384,606,-540),(-362,580,-604),(-344,560,-622)]
for p,q in zip(rope,rope[1:]):
    rod(p,q,1.8,safety,8)
rod((-419,628,-404),(-415,626,-428),4.4,rubber,12)

# --- Right, beside the seat ------------------------------------------------------------
with inner(1):
    # Oxygen: gauge, flow window and three coloured levers.
    panel(0,676,WIDE,112)
    side_title(-68,672,'OXYGEN',4)
    text(-40,712,6.4,'FLOW',3.8)
    box(-40,702,7.6,20,7,3,glass,3)
    disk(8,706,7,20,5,rim,40)
    disk(8,706,8,18,3,glass,40)
    for i in range(5):
        with local(8,706,8.4,1.4-i*.26):
            box(0,12,.3,4.6,5,.4,jade)
    for i in range(21):
        with local(8,706,8.5,2.3-i*.23):
            stroke(0,17,0,15 if i%5 else 13,0,.7,ink)
    text(8,697,8.8,'OXY PSI',2.8)
    with local(8,706,9.2,3.0):
        stroke(0,-4,0,14,0,1.3,ink)
    text(50,712,6.4,'SUPPLY',3.8)
    for x,mat,words in ((-44,red,('EMERGENCY','NORMAL','TEST MASK')),(4,ink,('100','','NORM')),(50,led,('PBG','ON','OFF'))):
        for k,word in enumerate(words):
            text(x+(19 if x < 40 else -14),672-k*10,6.4,word,3)
        box(x,662,7,12,36,3,rubber,2)
        box(x,664,22,9,17,18,jade if mat == led else mat,2)
        rod((x,664,20),(x,669,32),4.6,jade if mat == led else mat,14)
    disk(63,652,20,7,16,jade,20)
    # Engine. Generators, starter and both masters under their green guards.
    panel(0,564,WIDE,104)
    side_title(-68,560,'ENGINE',4)
    for x,word in ((-48,'L GEN'),(-24,'R GEN')):
        switch(x,592,word,'','OFF',1)
    switch(4,592,'EMERG GEN','AUTO','ISOLATE',1,mid='MAN')
    for x,word in ((34,'L CONT'),(58,'R CONT')):
        switch(x,592,word,'','OFF',1)
    guard(-44,538,'L ENG MASTER',jade)
    guard(56,544,'R ENG MASTER',jade)
    switch(-14,538,'EXT PWR','RESET','OFF',1)
    text(20,559,6.4,'READY',3.2)
    disk(20,549,9,6.6,4,rubber,20)
    disk(20,549,10.4,5,3,lamp,20)
    switch(20,528,'','ON','OFF',0)
    side_title(36,540,'STARTER',2.6)
    # Electronic warfare.
    panel(0,436,WIDE,142)
    side_title(-68,430,'EW')
    switch(-46,476,'PWR','ON','OFF',1)
    switch(-8,482,'XMIT','ENBL','INHBT',1)
    switch(32,488,'DISP','BYPASS','OFF',1,mid='ENBL')
    text(-24,446,6.4,'DEWS',4.4)
    for a,b,c,d in ((-54,450,-54,446),(-54,446,-34,446),(-14,446,8,446),(8,446,8,384),(8,384,12,384)):
        stroke(a,b,c,d,6.4,.9,ink)
    text(38,460,6.4,'EXPENDABLES',3.8)
    bars(28,420,20,60)
    guard(56,424,'',red)
    side_title(41.6,422,'JETT NORM',2.8)
    switch(-42,402,'CMWS','ON','OFF',1)
    blank(0,308,WIDE,106)
    blank(0,192,WIDE,118)
    box(0,60,6,WIDE,140,8,plate,3)
    box(0,-80,6,WIDE,130,8,plate,3)
    box(0,-20,34,112,140,30,rubber,8)
    box(0,-230,6,WIDE,160,8,plate,3)

# --- Right, at the wall ----------------------------------------------------------------
with outer(1):
    panel(0,672,SLOPE,108)
    side_title(-42,664,'ECS')
    box(-20,706,7,24,24,2,ink,0)
    box(-20,706,7.4,21.6,21.6,2,plate,0)
    box(-20,706,10,14,14,4,rubber,1)
    text(12,706,6.4,'OXY',3.6)
    text(12,698,6.4,'BIT/BOS',3.6)
    text(14,682,6.4,'ANTI-ICE',4)
    stroke(-28,678,-28,682,6.4,.8,ink)
    stroke(-28,682,-2,682,6.4,.8,ink)
    switch(-12,646,'WINDSHIELD','ON','OFF',1)
    switch(26,650,'PITOT HEAT','ON','OFF',1,mid='AUTO')
    panel(0,562,SLOPE,104)
    text(-26,582,6.4,'AIR',4.4)
    text(-26,575,6.4,'COND',4.4)
    dial(6,562,'',[(1.9,'COLD'),(-1.9,'HOT')],.5,12)
    dial(34,590,'FLOW',[(.9,'L'),(-.9,'R')],.2,8)
    switch(-26,536,'TEMP','AUTO','OFF',1)
    panel(0,408,SLOPE,196)
    side_title(-42,436,'INTERIOR',4)
    side_title(-42,372,'LT',4)
    star(-20,484,'CONSOLE',.6)
    star(16,470,'RCCP',-.4)
    star(38,490,'INST',.2,8)
    switch(-22,436,'LT TEST','ON','OFF',0)
    star(4,414,'CHART',-.5)
    knob(36,430,'DISPLAY',0,8,live='NVG')
    text(36,417,6.4,'DAY  NIGHT',2.6)
    knob(36,380,'STORM FLOOD',0,10,live='FLOOD')
    text(36,364,6.4,'OFF     BRT',3)
    star(4,364,'WARNING',-.6)
    text(4,344,6.4,'OFF  RESET  BRT',2.8)
    panel(0,262,SLOPE,84)
    side_title(-42,262,'AVNCS',4)
    star(8,262,'HMD',.3,12)
    text(8,240,6.4,'OFF       BRT',3.2)
    blank(0,150,SLOPE,132)
    blank(0,0,SLOPE,150)
    blank(0,-130,SLOPE,96)
    box(0,-270,6,SLOPE,180,8,plate,3)

# --- Hose of the oxygen mask -----------------------------------------------------------
# A green ribbed hose in a loop on the console, held by a strap.
centre = Vector((272,96,DECK+52))
last, steps = None, 96
for i in range(steps+1):
    a = 2.9-i/steps*3.7
    p = centre+Vector((74*cos(a),92*sin(a),6*sin(a*2)))
    if last:
        q = last.lerp(p,.62)
        rod(last,q,18.5,moss,18)
        rod(q,p,15.8,moss,18)
    last = p
p = centre+Vector((74*cos(1.5),92*sin(1.5),0))
rod(p+Vector((-13,1,0)),p+Vector((13,-1,0)),20.5,moss,20)
for a,b,r in (((318,30,DECK+44),(330,-60,DECK+20),13),((198,120,DECK+50),(194,40,DECK+20),13)):
    rod(a,b,r,rubber,18)

throttles()
stick()

build('Eagle side consoles', str(Path(__file__).with_suffix('.glb')), 'Eagle')

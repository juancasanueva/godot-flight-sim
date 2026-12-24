"""F/A-18F side consoles: the desks with their panels, the strips that lean against the walls, the
throttles in their brushes, the centre stick, the utility light and the walls below the sills.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places come from the pictures
in the guide of the DCS F/A-18C and from a photograph of the Super Hornet.
"""
from contextlib import contextmanager
from math import atan, cos, sin, sqrt, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_desks import *
from f15_desks import arc_, chipped, quilt, rivet, stick_head

for coat,rgb in [(shell,'8a949f'),(rail,'33363b'),(rim,'5f6368'),(plate,'4f5358'),(ivory,'97a2ae'),(grip,'2b2c2e'),(rubber,'26282b'),(cheek,'5c6167'),(casting,'55585c'),
        (caps,'2c2d30'),(worn,'a9b2ba'),(primer,'4c5156'),(engraving,'e2e4e0'),(ink,'eceeea'),(throat,'c4512c'),(red,'a5231b'),(nickel,'b7b6b1'),(white,'c6c9c8'),(safety,'d59a1c'),(brush,'4d413b')]:
    recolor(coat,rgb)
bronze = paint('Bronze rim', '5d4a38', .4, .5)
frame_ = paint('Unit frame', '5b5f64', .2, .55)
cord = paint('Braided sleeve', '34363a', .0, .6)
ready = paint('Lamp APU READY', '3fae5e', .05, .5)

DECK, EDGE, HINGE, SLOPE, REACH = -640, 226, 376, .5, 104 # The strip leans up from the hinge.
HIND, FLOOR = -520, -1080
RAIL = ((388,337.3,612),(430,364,-460)) # Middle of the right sill, as in hornet_canopy.py.
WALL = 466


def sill(f):
    """Distance from the middle and level of the sill at a place."""
    (a,b,c), (d,e,g) = RAIL
    k = (c-f)/(c-g)
    return a+(d-a)*k, -(b+(e-b)*k)


@contextmanager
def desk():
    """Flat part of a desk; the tops of its panels are at 3."""
    with local(0,0,DECK):
        yield


@contextmanager
def strip(s):
    """Leaning part: x is the distance from the hinge, away from the middle."""
    with local(s*HINGE,0,DECK,-s*SLOPE,'Y'):
        yield


@contextmanager
def on_wall(s, f, z, out=0):
    """Upright frame on the wall, its x to the right for who looks at it."""
    with local(s*(WALL-out),f,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


def lean(d, z=0):
    """Place across and level of a point of the strip."""
    return HINGE+d*cos(SLOPE)-z*sin(SLOPE), DECK+d*sin(SLOPE)+z*cos(SLOPE)


# --- Enamelled boxes under the panels --------------------------------------------------------------------
def boxes():
    along = [764,703,620,540,440,340,240,140,40,-60,-160,-260,-360,-440,HIND]
    for s in (-1,1):
        # Deck and strip in one sheet, folded at the hinge, with a rolled edge toward the seat.
        profile = [(EDGE,DECK-12),(EDGE+.4,DECK-3),(EDGE+1.8,DECK-.4),(EDGE+4.6,DECK+.6),(HINGE,DECK+.6),lean(REACH,.6)]
        quilt([[(s*x,f,z) for f in along] for x,z in profile],shell,False,(-s*.5,0,1))
        chipped([(s*(EDGE+.6),f,DECK-1.2) for f in along],11+s,.55,.9)
        chipped([(s*(EDGE+4),f,DECK+.6) for f in along],15+s,.18,.6)
        # Side that falls to the floor, with a seam, rivets and a stiffener.
        side = [(DECK-12,0),(DECK-64,0),(DECK-65,1.6),(DECK-240,1.6),(FLOOR-20,1.6)]
        quilt([[(s*(EDGE+d),f,z) for f in along] for z,d in side],shell,False,(-s,0,0))
        for i in range(31):
            rivet((s*EDGE,744-i*41,DECK-24),(-s,0,0),2.8)
            rivet((s*EDGE,724-i*41,DECK-55),(-s,0,0),2.8)
        for i in range(8):
            for j in range(9):
                rivet((s*(EDGE+1.6),720-i*168,DECK-88-j*42),(-s,0,0),2.8)
        for f in (640,300,-60):
            loft([[(s*(EDGE+2-d),f+u,z) for u,d in ((-9,0),(-6,5),(6,5),(9,0))][::-s] for z in (FLOOR-20,DECK-84)],shell,False)
        # Dark end below the instruments.
        plank([(s*x,765,z) for x,z in ((EDGE-6,DECK-60),(350,DECK-60),(350,-586),(EDGE-6,-586))][::s],shroud)
        # Wall below the sill. Its upper part goes under the rail of the canopy.
        rows = [[],[],[],[]]
        for f in (700,620,540,460,360,260,160,60,-60,-180,-300,-420,HIND):
            x, z = sill(f)
            for row,p in zip(rows,((x+2,z-82),(x+30,z-94),(WALL,z-112),(WALL+3,-612))):
                row.append((s*p[0],f,p[1]))
        quilt(rows,cheek,False,(-s,0,-.3))


# --- Fittings of this jet ----------------------------------------------------------------------------------
def dimmer(x, y, angle=0, live=None, word='', ends=((-128,'OFF'),(128,'BRT')), r=10.4, size=2.7):
    """Grey knob with a raised wedge, its enamel worn at the corners."""
    pointer(x,y,angle,r,live,(),size)
    if not live:
        with local(x,y,3.8,-radians(angle)):
            w = r*.36
            dice = Random(int(x*7+y))
            for u,v,a in ((-w,-r*.8,0),(w,-r*.7,0),(-w*1.2,r*.5,.1),(w*1.2,r*.6,-.1)):
                if dice.random() < .8:
                    stroke(u,v,u,v+dice.uniform(3,7),16.5,.8,worn)
    for i in range(9):
        with local(x,y,3.3,2.2-i*.55):
            stroke(0,r+2.4,0,r+4.4,0,.5,engraving)
    for degrees,name in ends:
        a = radians(degrees)
        say(x+sin(a)*(r+9),y+cos(a)*(r+6),name,size)
    if word:
        say(x,y+r+10.5,word,3.1)


def lit_button(x, y, r, coat):
    """Round key with a dished top."""
    turned(x,y,[(r+3,3),(r+3,5),(r+2,6),(r+.8,5.6),(r+.4,3.4)],steel,34)
    turned(x,y,[(r,3),(r,8.6),(r*.86,9.6),(r*.6,8.9),(.2,8.7)],coat,34)


def handle_bar(x, y, w, along=True):
    """Wire guard beside a switch."""
    hoop(x,y,w,17,along)


# --- Left desk ----------------------------------------------------------------------------------------------
def left_desk():
    I, O, M = -231, -374, -306
    with desk():
        board(M+4,I,616,690) # Fire test.
        tog(-262,650,-1)
        legend((-262,672,'FIRE TEST',2.8),(-262,666.6,'TEST A',2.5),(-262,634,'TEST B',2.5),(-246,650,'NORM',2.4))
        board(O,M,548,690) # Power on the ground.
        for i,(x,y) in enumerate(((-357,656),(-325,656),(-357,614),(-325,614))):
            tog(x,y,(1,-1,1,1)[i])
            say(x,y+18.6,'%d' % (i+1),3)
            legend((x+13,y+7,'A ON',2.1),(x+13.4,y,'AUTO',2.1),(x+13,y-7,'B ON',2.1))
        say(-340,633,'GND   PWR',3)
        mark(-368,594,-312,594,.8)
        tog(-342,570,-1); legend((-342,588,'EXT PWR',2.8),(-324,577,'RESET',2.3),(-325,570,'NORM',2.3),(-342,555,'OFF',2.3))
    with desk(): # Lights outside.
        board(O,M-1,322,546)
        screws([(-358,444),(-316,444)],2.6)
        dimmer(-341,508,-60,None,'FORMATION')
        dimmer(-341,456,36,None,'POSITION')
        tog(-354,414,1); legend((-354,432,'STROBE',2.8),(-341,421,'BRT',2.3),(-341,414,'OFF',2.3),(-341,407,'DIM',2.3))
        tog(-324,392,-1); legend((-324,409.6,'INTR\nWNG',2.4),(-324,377,'OFF',2.3))
        pointer(-348,354,-38,9.4,None,((-76,'A'),(-38,'B'),(0,'C'),(38,'D'),(76,'E')),2.5); say(-348,335,'IDENT',2.8)
        down_(-313,350,'EXT LT',2.8,5.2)
    with desk(): # Fuel.
        board(O,I,238,320,((-64,33),(64,33),(-64,-33),(64,-33)))
        handle_bar(-364,276,34); handle_bar(-336,276,34)
        tog(-350,276,1); legend((-350,300,'PROBE',3),(-350,294.6,'EXTEND',2.3),(-350,258,'RETRACT',2.3),(-350,252.6,'EMERG EXTD',2.2))
        for x,word in ((-309,'WING'),(-278,'CTR')):
            tog(x,274,(1,-1)[x > -300]); say(x,291,word,2.7)
        legend((-293.5,300,'EXT TANKS',3),(-293.5,281,'ORIDE',2.1),(-293.5,274,'NORM',2.1),(-293.5,267,'STOP',2.1))
        tog(-251,280,-1); legend((-251,298,'DUMP',3),(-238,284,'ON',2.3),(-251,264,'OFF',2.3))
        say(-290,248,'FUEL',3.4); mark(-364,248,-300,248); mark(-280,248,-240,248)
    with desk(): # Flight controls.
        board(O,I,160,236)
        dimmer(-346,196,14,None,'RUD TRIM',((-100,'L'),(100,'R')),11.4)
        turned(-346,196,[(6.4,19),(6.4,23),(5,24.4),(.2,24.4)],white,28); say(-346,175,'T/O TRIM PUSH',2.4)
        box(-298,200,4,24,38,1.4,shroud,1); cover(-298,199,19,31,red,True)
        legend((-298,226,'GAIN',3),(-279,207,'ORIDE',2.3),(-298,175,'NORM',2.4))
        lit_button(-254,197,8.6,white); say(-254,214,'RESET',2.8)
        say(-268,170,'FCS',3.4)
    with desk(): # Volumes.
        board(O,I,64,158,((-64,40),(64,40),(-64,-40),(64,-40)))
        for j,row in enumerate((('VOX','ICS','RWR','WPN'),('MIDS A','MIDS B','TCN','AUX'))):
            for i,word in enumerate(row):
                x, y = -353+i*33.6, 126-j*39
                fluted(x,y,(-.9,.4,.7,-.3,.5,-.6,1.1,.2)[j*4+i],7.4,None,14,7)
                say(x,y+12.6,word,2.6)
        legend((-302.6,149,'VOL',3.4),(-336,106,'COLD MIC',2.2),(-270,106,'HOT MIC',2.2)); mark(-352,149,-310,149); mark(-295,149,-252,149)
    with desk(): # Radio relay, landing system, identification.
        board(O,I,-52,62,((-64,49),(64,49),(-64,-49),(64,-49)))
        mark(-368,6,-237,6,.8); mark(-311,56,-311,6,.8)
        for x,word in ((-356,'RLY'),(-327,'G XMT')):
            tog(x,28,(1,-1)[x > -340],0,17)
            legend((x,45,word,2.5),(x,13.4,('PLAIN','COMM 2')[x > -340],2.1))
        legend((-341.6,51,'COMM 1',2.4),(-341.6,28,'OFF',2.1))
        pointer(-284,28,-42,10,None,[(-150+i*33,str(2+i*2)) for i in range(10)],2)
        say(-291,52,'CHANNEL   ILS',2.7)
        tog(-248,28,1); legend((-248,44,'UFC',2.4),(-248,13,'MAN',2.4))
        tog(-354,-20,0,-1); tog(-303,-20,0,0,17,None,True); tog(-256,-20,-1)
        legend((-346,-2,'CRYPTO',2.7),(-340,-10,'HOLD',2.2),(-337,-20,'NORM',2.2),(-354,-36,'ZERO',2.2),(-303,-2,'MODE 4',2.7),(-303,-8,'DIS / AUD',2),(-289,-20,'DIS',2.2),(-303,-36,'OFF',2.2),
            (-256,-2,'MASTER',2.7),(-256,-8,'EMER',2.2),(-256,-36,'NORM',2.2),(-303,-45,'IFF',3.2))
    with desk(): # Oxygen.
        board(O,-300,-150,-54)
        tog(-354,-80,1); legend((-354,-62,'OBOGS',2.7),(-341,-76,'ON',2.3),(-354,-95,'OFF',2.3))
        x, y = -328, -118
        turned(x,y,[(18.6,3),(18.4,5),(16.6,6)],shroud,40)
        loft([oval(x,y,z,r,r,40) for z,r in ((5,15.6),(15,15),(17,13))],worn)
        with local(x,y,17,-.7):
            box(0,0,8,9.4,30,8,worn,2); stroke(0,2,0,13,8.2,1.6,caps)
        legend((-330,-94,'OXY FLOW',2.7),(-306,-108,'ON',2.4),(-354,-124,'OFF',2.4))
        # Pale housing of the valve of the suit, with its black button.
        x, y = -262, -104
        rows = []
        for z,k in ((0,1),(24,.97),(29,.93),(31,.86)):
            rows.append([(x+u*k,y+v*k,z) for u,v in rounded([(-29,-34),(29,-34),(29,34),(-29,34)],12,5)])
        loft(rows,shell,False)
        chipped([(x+u*.93,y+v*.93,29.4) for u,v in rounded([(-29,-34),(29,-34),(29,34),(-29,34)],12,5)],7,.5,.8)
        turned(x,y,[(19,30),(19,34),(17,36),(14.6,35),(14,31)],frame_,40)
        loft([oval(x,y,z,r,r,36) for z,r in ((31,13),(41,12.6),(44,10.6),(45,6))],caps)
        for u in (-1,1):
            for v in (-1,1):
                small(x+u*20,y+v*25,2.8,31)
        # Socket of the mask's hose.
        x, y = -330, -206
        slab([(x-32,y-30),(x+32,y-30),(x+32,y+30),(x-32,y+30)],caps)
        for u in (-1,1):
            for v in (-1,1):
                fastener(x+u*25,y+v*23)
        turned(x,y,[(23,3),(23,6),(20.4,8),(20.4,30),(22,31),(22,37),(19,39),(16,37),(15.4,12)],bronze,44)
        disk(x,y,14,15.6,1,shroud,36)
        slab([(-296,-250),(-236,-250),(-236,-160),(-296,-160)],plate)
        for u in (-289,-243):
            for v in (-243,-167):
                fastener(u,v)
        for i,word in enumerate(('GROUND CREW','CHECK SEAT PINS','BEFORE ENTRY')):
            say(-266,-190-i*13,word,3)
        board(O,I,-420,-262)
        for i in range(7):
            box(-302+0,-300-i*15,5,84,4,3,caps,1)
    # Corrugated hose from the socket back to the seat.
    bellows([(-330,-206,DECK+30),(-330,-214,DECK+58),(-318,-256,DECK+82),(-292,-310,DECK+80),(-256,-352,DECK+58),(-224,-380,DECK+30)],14.6,rubber,7.4)


def left_strip():
    with strip(-1):
        # Every x is negative here: away from the middle.
        slab([(-3,520),(-80,520),(-80,628),(-3,676)],plate)
        for x,y in ((-10,528),(-72,528),(-72,618),(-10,656)):
            fastener(x,y)
        box(-34,580,4,40,27,1.4,shroud,1)
        with local(-34,580,0,tau/4):
            cover(0,0,20,34,red,True)
        legend((-36,609,'GEN TIE\nCONTROL',2.6),(-62,580,'RESET',2.2),(-34,557,'NORM',2.4))
        board(-84,-3,322,494,((-32,76),(32,76),(-32,-76),(32,-76),(32,0),(-32,0)),(8,8)) # Starter and its crank.
        tog(-28,452,1,0,18); legend((-28,472,'APU',3.2),(-13,456,'ON',2.4),(-28,436,'OFF',2.4))
        disk(-60,452,5,8,2.4,caps,28); disk(-60,452,6,6,1.4,ready,28); say(-60,468,'READY',2.6)
        mark(-78,418,-9,418,.8)
        tog(-34,374,1,0,18,'START',False,9); legend((-34,404,'ENG CRANK',3.2),(-34,392.6,'L',3),(-34,353,'R',3),(-14,374,'OFF',2.4))
        board(-84,-3,132,274,((-32,62),(32,62),(-32,-62),(32,-62))) # Aerials.
        tog(-34,236,1); tog(-34,180,0)
        say(-34,263,'ANT SEL',3)
        for y,word,mid in ((236,'COMM 1','AUTO'),(180,'IFF','BOTH')):
            legend((-62,y,word,2.6),(-34,y+16,'UPPER',2.3),(-16,y,mid,2.3),(-34,y-15,'LOWER',2.3))
        box(-36,96,2,46,58,1.6,caps,1); cover(-36,96,24,40,red,True)
        legend((-68,96,'EMI\nIFCS\nCOOL',2.5),(-36,69,'NORM',2.3))
        board(-84,-3,-76,46,((-32,52),(32,52),(-32,-52),(32,-52))) # Hydraulics and mission computers.
        tog(-34,14,-1); tog(-34,-42,0)
        legend((-34,36,'HYD ISOL',2.7),(-34,30,'ORIDE',2.2),(-34,-1,'NORM',2.3),(-60,-42,'MC',3),(-34,-26,'1 OFF',2.3),(-16,-42,'NORM',2.3),(-34,-57,'2 OFF',2.3)); mark(-78,-14,-9,-14,.8)
        for i in range(6):
            fastener(-14,-108-i*66,4)
        for y in (-150,-290):
            slab([(-86,y-46),(-26,y-46),(-26,y+46),(-86,y+46)],plate)
            for x in (-79,-33):
                for v in (-39,39):
                    fastener(x,y+v,4)


# --- Right desk ----------------------------------------------------------------------------------------------
def right_desk():
    I, O = 231, 374
    with desk(): # Electrics.
        slab([(I,582),(O,582),(O,690),(330,734),(I,734)],plate)
        for x,y in ((239,590),(366,590),(366,681),(239,726),(326,726)):
            fastener(x,y)
        x, y = 274, 688
        z = instrument(x,y,27,0,3)
        turn = lambda v: -118+(v-16)*236/14
        ticks(x,y,z+.2,25,[turn(v) for v in range(16,31)],3.6,.7); ticks(x,y,z+.2,25,[turn(v) for v in (16,20,25,30)],6,1.2)
        ring_of(x,y,z+.2,15.6,[(turn(v),v) for v in (16,20,25,30)],4.2)
        say(x,y-10,'BATT',3.2,z+.2); say(x,y-15.6,'VOLTS',2.6,z+.2)
        with part('Needle VOLTS',x,y,z+1.2):
            loft([[(u,v,d) for u,v in ((-.9,-6),(.9,-6),(1.3,8),(0,22),(-1.3,8))] for d in (0,.5)],ink,False)
            disk(0,0,1.2,2.8,1.4,caps,20)
        lit_button(326,688,6,caps); say(326,703,'RESET',2.6)
        for x,word,live in ((256,'L GEN',None),(303,'BATT','BATT'),(348,'R GEN',None)):
            tog(x,624,1,0,18,live,False,9)
            legend((x,646,word,3.2),(x+16,630,'ON',2.4),(x,605,('ORIDE' if live else 'OFF'),2.4))
        say(303,593,'ELEC',3.4); mark(248,593,292,593); mark(314,593,358,593)
    with desk(): # Air, heat and ice.
        board(I,O,456,580,((-64,53),(64,53),(-64,-53),(64,-53)))
        tog(254,540,1); legend((254,558,'MODE',2.8),(268,547,'AUTO',2.2),(268,540,'MAN',2.2),(254,524.6,'OFF/RAM',2.2))
        dimmer(303,536,-34,None,'TEMP',((-118,'COLD'),(118,'HOT')),12)
        tog(350,540,1); legend((350,561,'CABIN PRESS',2.5),(350,555.6,'NORM',2.2),(363,540,'DUMP',2),(350,524.6,'RAM/DUMP',2.2))
        tog(252,488,-1); tog(286,488,-1)
        legend((269,513,'ANTI ICE',2.8),(252,506,'PITOT',2.4),(286,506,'ENG',2.4),(269,493,'ON',2.2),(252,472.6,'AUTO',2.2),(286,472.6,'OFF',2.2))
        x, y = 340, 488
        turned(x,y,[(19,3),(19,4.6),(17,5)],shroud,40)
        loft([oval(x,y,z,r,r,40) for z,r in ((3,16.4),(11,16),(13,14))],ivory)
        star = [(11.4*(1-(.07 if i%6 < 3 else 0)),i*tau/72) for i in range(72)][::-1]
        loft([[(x+q*k*sin(a),y+q*k*cos(a),d) for q,a in star] for d,k in ((12,1),(30,.97),(32,.88))],worn)
        stroke(x,y+4,x,y+14,13.2,1.4,caps)
        legend((340,513,'BLEED AIR',2.8),(340,508,'BOTH',2.2),(317,500,'L OFF',2),(363,500,'R OFF',2),(364,478,'OFF',2.2))
        say(303,463.6,'ECS',3.4)
    with desk(): # Lights inside.
        board(I,O,314,454,((-64,61),(64,61),(-64,-61),(64,-61),(-64,0),(64,0)))
        for x,word,angle,live in ((258,'CONSOLES',50,None),(303,'INST PNL',20,None),(348,'FLOOD',0,'FLOOD')):
            dimmer(x,414,angle,live,word)
        dimmer(258,358,-30,None,'WARN/CAUT',((-128,'DIM'),(128,'BRT')))
        dimmer(303,358,70,None,'CHART')
        dimmer(347,362,0,'NVG','MODE',((-62,'NVG'),(0,''),(62,'DAY')),9.4)
        tog(347,336,-1,0,14,None,True,7); legend((330,340,'LT\nTEST',2.2),(361,334,'OFF',2.1))
        say(288,322.6,'INTR LT',3.4); mark(248,322.6,272,322.6)
    with desk(): # Sensors.
        board(I,O,194,312,((-64,50),(64,50),(-64,-50),(64,-50)))
        for x,word,up_,low,to in ((256,'FLIR','ON','OFF',1),(303,'LTD/R','ARM','AFT',-1),(348,'LST/NFLR','ON','OFF',-1)):
            tog(x,280,to); legend((x,300,word,2.8),(x+14,286,up_,2.2),(x,264.6,low,2.2))
        legend((270,280,'STBY',2),(318,280,'SAFE',2))
        pointer(262,226,40,12.4,'RADAR',((-64,'OFF'),(-14,'STBY'),(36,'OPR'),(86,'EMERG')),2.4)
        pointer(334,226,-30,12.4,None,((-96,'OFF'),(-62,'CV'),(-28,'GND'),(6,'NAV'),(40,'IFA'),(74,'GYRO'),(108,'TEST')),2.3)
        legend((262,250,'RADAR',2.8),(334,252,'INS',2.8),(298,203,'SNSR',3.4),(262,206,'PULL',2.1))
    with desk(): # Coded speech.
        board(I,O,62,192,((-64,57),(64,57),(-64,-57),(64,-57)))
        for x,y,angle,marks in ((254,162,30,[(-90+i*30,str(i+1) if i < 6 else 'Z') for i in range(7)]),
                (344,160,-30,((-40,'ON'),(0,'TD'),(40,'OFF'))),(262,94,-40,((-60,'P'),(-20,'C'),(20,'LD'),(60,'RV')))):
            pointer(x,y,angle,11.4,None,marks,2.3,caps)
        turned(300,128,[(15,3),(15,5),(12,7),(11,6),(10.6,3.4)],brass,40)
        disk(300,128,5,10.6,1,lens,32)
        for i in range(6):
            a = i*tau/6
            disk(300+6.4*cos(a),128+6.4*sin(a),5.6,1,.6,brass,10)
        fluted(346,94,.4,11,None,17,12)
        legend((254,182,'FILL',2.8),(344,184,'POWER',2.8),(262,117,'MODE',2.8),(346,113,'VOLUME',2.8),(303,72,'KY 58',3.4))
        box(236,128,4.4,6,30,1.4,shroud,1); box(236,128,4.8,3.4,26,1,white,.5)
    with desk(): # Keys of the intercom, then blank plates.
        board(I,O,-12,60)
        for j in range(2):
            for i in range(3):
                x, y = 256+i*22, 38-j*26
                box(x,y,5,17,20,2,shroud,1); box(x,y,8,13.4,16.4,4,ivory,1.6)
        legend((336,40,'BAT\nINSTL',2.6),(336,14,'AUDIO',2.8))
        for a,b in ((-14,-138),(-140,-264),(-266,-390)):
            board(I,O,b,a)
        # Pouch of the maps.
        rows = []
        for z,k in ((3,1),(26,1),(31,.95),(33,.86)):
            rows.append([(303+u*k,-328+v*k,z) for u,v in rounded([(-54,-48),(54,-48),(54,48),(-54,48)],10,4)])
        loft(rows,olive,False)
        box(303,-292,36,22,34,5,caps,1.4)


def right_strip():
    with strip(1):
        board(3,84,352,560,((-32,96),(32,96),(-32,-96),(32,-96),(-32,-34),(32,-34)),(8,8)) # Hot air on the glass.
        for a,b,c,d in ((33,464,1.4,104),): # Slot with a bright lip, and its lever.
            pts = rounded([(-13,-d/2),(13,-d/2),(13,d/2),(-13,d/2)],10,5)
            loft([[(a+u*k,b+v*k,z) for u,v in pts] for z,k in ((2.6,1.12),(4,1.1),(4.6,1.02))],worn,False)
            loft([[(a+u*.9,b+v*.95,z) for u,v in pts] for z in (4.2,4.9)],shroud,False)
        rod((33,474,2),(35,482,40),4.6,steel,16)
        with local(35,484,46), local(0,0,0,-.35,'X'):
            loft([[(u*k,v*k,z) for u,v in rounded([(-8,-20),(9,-22),(10,24),(-7,28)],7,5)] for z,k in ((-6,.86),(-3,1),(5,1),(8,.84))],ivory,False)
        legend((62,520,'HIGH',2.7),(62,410,'LOW',2.7),(33,536,'DEFOG',3.2)); down_(62,466,'DEFOG',2.7,6.4)
        mark(12,402,76,402,.8)
        tog(36,374,-1,0,18); legend((36,394,'WINDSHIELD',2.7),(58,380,'ANTI ICE',2.2),(56,374,'OFF',2.2),(36,358.6,'RAIN',2.3))
        for y,h in ((284,112),(-120,112),(-250,112),(-380,112)):
            slab([(3,y-h/2),(84,y-h/2),(84,y+h/2),(3,y+h/2)],plate)
            for x in (11,76):
                for v in (-h/2+8,h/2-8):
                    fastener(x,y+v)
        for i,word in enumerate(('EMERGENCY EGRESS','1  CANOPY  JETT','2  HARNESS  LOCK','3  PULL  HANDLE')):
            say(43,306-i*13,word,3 if i else 3.4)


def coil(points, R, r, coat, turns):
    """Coiled cord that follows a path."""
    path_ = arc_(points,20)
    reach = [0]
    for a,b in zip(path_,path_[1:]):
        reach.append(reach[-1]+(b-a).length)
    u, out, n = None, [], turns*11
    for i in range(n+1):
        t = reach[-1]*i/n
        k = max(0,min(len(path_)-2,next((j for j in range(len(reach)-1) if reach[j+1] >= t),len(path_)-2)))
        p = path_[k].lerp(path_[k+1],(t-reach[k])/max(1e-6,reach[k+1]-reach[k]))
        d = (path_[min(k+2,len(path_)-1)]-path_[max(0,k-1)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        ends = min(1,i/8,(n-i)/8)
        a = tau*i/11
        out.append(p+(u*cos(a)+v*sin(a))*R*ends)
    tube(out,r,coat,7)


def lamp_post():
    """Utility light in its bracket, with a coiled cord."""
    with strip(1):
        slab([(8,104),(80,104),(80,216),(8,216)],casting)
        for x in (15,73):
            for y in (111,209):
                fastener(x,y)
    x, z = lean(40,4)
    with local(x,168,z), local(0,0,0,.18,'X'), local(0,0,0,-.10,'Y'):
        box(0,-24,16,30,14,16,caps,2)
        loft([oval(0,0,h,r,r,40) for h,r in ((2,15),(6,19),(10,20.4),(58,20.4),(60,19),(62,19),(64,21.4),(82,21.4),(86,18),(88,12))],caps)
        for i in range(12): # Vents around its cap.
            with local(0,0,0,i*tau/12):
                box(21.2,0,80,1.2,4,13,shroud)
        turned(0,0,[(20.8,20),(20.8,46)],frame_,40)
        for i in range(5):
            with local(0,0,42-i*5,-2.2):
                box(21,0,.6,.6,24-i%2*7,1.1,ink)
        loft([oval(0,0,h,r,r,24) for h,r in ((86,7),(94,7),(96,5.6))],brass)
        with local(0,-30,34):
            box(0,0,10,20,12,34,frame_,2); rod((-13,0,2),(13,0,2),4,steel,16)
        rod((0,-20,14),(0,-42,10),5,caps,16)
    y = 126
    coil([(x,y,z+14),(x-2,y-26,z+34),(x-8,y-70,z+30),(x-14,y-126,z+16),(x-34,y-170,z+6),(x-58,y-150,z-6),(x-62,y-96,z-10),(x-46,y-44,z-2),
        (x-30,y-22,z+8),(x-14,y-40,z+4),(x+8,y-84,z+4)],7.6,2.7,cord,62)


# --- What the walls carry -----------------------------------------------------------------------------------
def walls_():
    for s in (-1,1):
        for f in ((566,470,250,116,-10,-150,-290,-430) if s < 0 else (566,452,226,10,-80,-190,-310,-430)):
            # Hat-shaped frames.
            x, z = sill(f)
            rib = [(-15,0),(-9,0),(-8,14),(8,14),(9,0),(15,0),(15,-2),(-15,-2)]
            loft([[(s*(WALL-d),f+u,h) for u,d in rib][::-s] for h in (-592,z-100)],cheek,False)
            for h in (-576,-548,-520):
                for u in (-12,12):
                    rivet((s*(WALL-1),f+u,h),(-s,0,0),2.4,cheek)
        # Bundle of wires along the foot, held by clamps.
        for k,(d,h,r,coat) in enumerate(((0,-586,4,cord),(9,-587,3,rubber))):
            tube(arc_([(s*(WALL-d-16),f+k*3,h+(2 if i%2 else 0)) for i,f in enumerate((640,480,320,160,0,-160,-320,-520))],5),r,coat,10)
        for f in (392,150,-46,-230,-370):
            box(s*(WALL-20),f,-580,18,12,12,frame_,2)
    # Two placards on the left.
    for f,w,lines in (
            (400,120,('LIMITS       KNOTS','GEAR  DOWN          250','FLAPS  HALF           250','FLAPS  FULL           250','PROBE  OUT            300')),
            (182,108,('TRIM  FOR  CATAPULT','GROSS  WT       NOSE UP','44  AND  BELOW        10','45  TO  48               13','49  AND  UP            16'))):
        with on_wall(-1,f,-552,12):
            box(0,0,1,w,52,2,caps,1.4)
            for i,line in enumerate(lines):
                say(0,18-i*9,line,4 if i == 0 else 3.6,1.2)
            stroke(-w/2+6,13.4,w/2-6,13.4,1.2,.6,ink)
    # Switch of the canopy on a pale plate, and the four breakers with the lamp's switch.
    with on_wall(1,338,-552,12):
        box(0,0,1,150,58,2,shell,2)
        box(-28,0,2,76,48,1,caps,1.4)
        for i,word in enumerate(('OPEN','HOLD','CLOSE')):
            say(-40,16-i*10,word,4,2.2)
        box(-28,-17,2.4,70,11,.6,ink,.6); say(-28,-17,'CANOPY',7,2.6,caps)
        tog(6,8,0,0,18,None,True)
        for x in (34,64):
            for y in (-18,18):
                turned(x,y,[(6.4,1),(6.4,3),(5,4.4),(.2,4.4)],steel,6 if x > 40 else 22)
    with on_wall(1,118,-554,12):
        box(0,0,1,178,50,2,frame_,2)
        box(0,0,1.6,172,44,1,plate,2)
        for x in (-80,80):
            for y in (-16,16):
                small(x,y,2.8,1.6)
        for i,(word,amps) in enumerate((('FCS\nCHAN 3','15'),('FCS\nCHAN 4','15'),('HOOK','7'),('LG','7'))):
            x = -58+i*34
            say(x,14,word,3.2,1.9)
            turned(x,-7,[(8,1.6),(8,6),(6.4,7)],steel,6)
            loft([oval(x,-7,z,r,r,24) for z,r in ((3,5.4),(11,5.4),(12,4.4))],caps)
            disk(x,-7,12.3,3.6,.4,throat,20); say(x,-7,amps,3,12.6)
        tog(74,-3,1,0,18,None,True); say(66,15,'L BAR',2.6,1.9)


# --- Throttles ------------------------------------------------------------------------------------------------
AXLE = (456,DECK-230)
ALONG = [AXLE[0]-126+i*14 for i in range(19)]


def arch(f, lift=0):
    return AXLE[1]+sqrt((257+lift)**2-(f-AXLE[0])**2)


def rail_(a, b, lift, coat):
    loft([[(a,f,DECK-8),(b,f,DECK-8),(b,f,arch(f,lift)-1.2),(b-1.2,f,arch(f,lift)),(a+1.2,f,arch(f,lift)),(a,f,arch(f,lift)-1.2)][::-1] for f in ALONG],coat,False)


def on_arch(x, f, lift=0):
    return local(x,f,arch(f,lift),atan(-(f-AXLE[0])/sqrt((257+lift)**2-(f-AXLE[0])**2)),'X')


def quadrant_():
    with desk():
        board(-304,-231,318,614,((-30,141),(30,141),(-30,-141),(30,-141)),(6.6,7))
    rail_(-301,-296,3,casting)
    rail_(-275,-260,1,casting)
    rail_(-239,-231.6,3,casting)
    for a,b in ((-296,-275),(-260,-239)):
        rail_(a,b,-9,shroud)
        dice = Random(int(-a))
        m = (a+b)/2
        for i in range(380): # Bristles that meet over the slot.
            f = 340+i*.614
            for side_ in (-1,1):
                e = a if side_ < 0 else b
                z = arch(f,0)
                first = len(vertices)
                p = Vector((e,f,z-5+dice.uniform(-1,1)))
                q = Vector((m+dice.uniform(-2,2),f+dice.uniform(-1.4,1.4),z-1.4+dice.uniform(-1.6,1.6)))
                vertices.extend((p-Vector((0,.42,0)),p+Vector((0,.42,0)),q+Vector((0,.3,0)),q-Vector((0,.3,0))))
                ids = (first,first+1,first+2,first+3)
                n = (vertices[first+1]-vertices[first]).cross(vertices[first+2]-vertices[first])
                face(ids if n.z > 0 else ids[::-1],brush)
    for f,word in ((360,'OFF'),(398,'IDLE'),(508,'MIL'),(552,'MAX')):
        with on_arch(-267.5,f,1):
            say(0,0,word,4,.3)
    for f in (382,530):
        with on_arch(-267.5,f,1):
            box(0,0,.7,14,1,.6,shroud)
    with on_arch(-235.3,470,3), local(0,0,.3,tau/4):
        say(0,0,'FRICTION',3.4,.1)
    # Friction lever on the side toward the seat.
    with local(-231,372,DECK+8):
        rod((0,0,0),(10,0,2),6,steel,20)
        box(9,10,8,6,38,9,casting,2)
        loft([oval(9,28,z,r,r,24) for z,r in ((-4,6),(12,7),(15,5))],caps)


def barrel(a, b, coat, seams=()):
    """Half of the grip, turned about the line between the two."""
    f, z = AXLE[0]+2, DECK+110
    def ring_(x, k):
        out = []
        for i in range(44):
            t = -i*tau/44
            c, s = cos(t), sin(t)
            out.append((x,f+29*k*(abs(c)**.86)*(1 if c > 0 else -1)*(1.04 if c > 0 else 1),z+31*k*(abs(s)**.86)*(1 if s > 0 else -1)))
        return out[::-1]
    loft([ring_(x,k) for x,k in ((a,.80),(a+1.4,.91),(a+4,.98),(a+7,1),(b-7,1),(b-4,.98),(b-1.4,.91),(b,.80))],coat)
    for x in seams:
        loft([ring_(x+d,k) for d,k in ((-1.4,1),(-1,1.03),(1,1.03),(1.4,1))],caps)


def throttles_():
    f, z = AXLE[0]+2, DECK+110
    for name,slot,a,b in (('L',-285.5,-338,-286),('R',-249.5,-284,-222)):
        with part('Throttle '+name,slot,*AXLE), local(-slot,-AXLE[0],-AXLE[1]):
            tube([(slot,456,DECK-20),(slot,456,DECK+40),(slot+((a+b)/2-slot)*.5,457,DECK+80)],6.4,frame_,16)
            box(slot,457,DECK+62,12,26,44,casting,3)
            barrel(a,b,casting,((a+b)/2+6,) if name == 'L' else ((a+b)/2-10,))
            chipped([(x,f-10,z+30.6) for x in (a+5,(a+b)/2,b-6)],31+len(name),.5,.5)
            # Levers under the fingers, which lift over the stop.
            with local((a+b)/2+2,f+30,z-12), local(0,0,0,.5,'X'):
                box(0,4,6,24,14,8,frame_,2)
            if name == 'L':
                with local(a,f,z,-tau/4,'Y'): # Switch of the lights outside.
                    turned(0,4,[(12,0),(12,3),(10,5),(8,4)],steel,30)
                    disk(0,4,4,8,2,shroud,24)
                    with local(0,4,4,.4,'X'):
                        loft([oval(0,0,h,r,r,18) for h,r in ((0,2.4),(8,3),(16,4.6),(20,4),(22,2))],nickel)
                with local(a+20,f+20,z+22), local(0,0,0,-.9,'X'):
                    turned(0,0,[(8,0),(8,3),(6.4,4)],frame_,28); disk(0,0,6,5.6,4,red,24)
            else:
                with local(b,f,z,tau/4,'Y'): # Under the thumb: x runs down, y forward.
                    turned(3,6,[(25,-1),(25,2),(22,3.4),(19,3)],frame_,40)
                    turned(-10,8,[(10.6,1),(10.6,6),(9,8),(7,7)],steel,30)
                    loft([oval(-10,8,h,r,r,26) for h,r in ((3,5.4),(11,5.6),(13,9.4),(20,9),(22,7.6))],caps)
                    for i in range(16):
                        with local(-10,8,0,i*tau/16):
                            box(9,0,19.6,1.6,1.6,6,steel)
                    loft([oval(12,16,h,r,r,24) for h,r in ((1,5),(11,5),(12,8),(18,8),(20,6),(21,3))],nickel)
                    loft([oval(14,-6,h,p,q,24,.8) for h,p,q in ((1,8,6),(10,8,6),(16,6,8),(22,5,9),(24,3,7))],caps)
                    loft([oval(-2,-16,h,r,r,20) for h,r in ((1,5),(9,5),(10,7),(15,6.4),(17,4.6))],red)
                    small(24,2,2.4,-1); small(-24,2,2.4,-1)
                with local(b-22,f+22,z+20), local(0,0,0,-.8,'X'): # Milled wheel of the aerial.
                    box(0,0,4,22,18,6,frame_,2)
                    with local(0,0,2,tau/4,'Y'):
                        star = [(9*(1-.08*(i%2)),i*tau/44) for i in range(44)]
                        loft([[(q*k*cos(t),q*k*sin(t),h) for q,t in star] for h,k in ((-6,.94),(-5,1),(5,1),(6,.94))],nickel,False)


# --- Centre stick -----------------------------------------------------------------------------------------------
def boot_and_stick():
    BASE = (0,486,-880)
    x, y, z = BASE
    loft([[(u,v,h) for u,v in rounded([(-74,y-62),(74,y-62),(74,y+74),(-74,y+74)],10,4)] for h in (FLOOR-10,z-46)],frame_,False)
    for u in (-64,64):
        for v in (-52,64):
            small(u,y+v,3.4,z-46)
    loft([oval(0,y,z+h,r,r,40) for h,r in ((-48,62),(-42,62),(-38,56))],casting)
    rings = []
    for i in range(41): # Folded rubber boot.
        t = i/40
        rings.append((-40+t*92,(54-32*t**.8)*(1+.09*cos(t*tau*6))))
    loft([oval(0,y,z+h,r,r,40) for h,r in rings],rubber)
    with part('Stick',x,y,z), local(-x,-y,-z):
        loft([oval(0,y+d,h,r,r,30) for h,r,d in ((z+20,22,0),(z+50,21,0),(z+56,25,0),(z+64,25,0),(z+68,20,0),(z+130,18.6,-2),(z+188,18,-6))],casting)
        for h in (92,104):
            with local(0,y-1,z+h):
                turned(0,0,[(19.2,-3),(21,-2.4),(21,2.4),(19.2,3)],frame_,30)
        tube(arc_([(17,y+12,z+60),(26,y+14,z+90),(24,y+12,z+140),(16,y+6,z+186)],6),3.6,cord,10)
        with local(0,y-8,z+186), local(0,0,0,-.20,'X'), local(0,0,0,.05):
            loft([oval(0,0,h,p,p*1.06,40) for h,p in ((-10,18.6),(-6,26),(0,29))],grip)
            stick_head()


boxes()
left_desk()
left_strip()
right_desk()
right_strip()
lamp_post()
walls_()
quadrant_()
throttles_()
boot_and_stick()

build('Hornet side consoles', str(Path(__file__).with_suffix('.glb')), 'Hornet', lit=True)

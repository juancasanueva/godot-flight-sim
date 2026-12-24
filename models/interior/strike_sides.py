"""F-15E side consoles: the panels on each side, the hoses of the mask and the suit, the guards along
the left wall, and the parts of f15_desks.py.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import atan, cos, sin, tau, radians, sqrt
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_desks import *

sheets()
walls()
left_column()

# ============================ Left, inner column ============================
M, I = -MIDDLE, -INNER
with desk(-1): # Consent for the special weapon.
    board(M,I,558,617)
    screws([(-398,608),(-322,608),(-404,566),(-322,566)],2.8)
    legend((-360,612,'NUCLEAR CONSENT',2.4),(-323,588,'SAFE',2.6),(-362,569,'JETTISON\nENABLE',2.5))
    disk(-362,585,3.6,14,1,shroud,30)
    turned(-362,585,[(13,3),(13,4.4),(11,5)],steel,30)
    with local(-360,589,4):
        shape = [(-25,-9),(18,-10),(25,-7),(25,8),(18,10),(-25,9)]
        loft([[(u*k,v*q,z) for u,v in shape] for z,k,q in ((2,1,1),(11,1,1),(17,.94,.88),(19.4,.86,.7))],red,False)
        box(26,0,15,5,17,9,red,1.6)
    down_(-308,588,'NUC',3.2,8)
with desk(-1): # Control augmentation.
    board(M,I,475,558)
    screws([(-424,548),(-318,550),(-392,515),(-351,514),(-430,484),(-318,481)],2.8)
    for x,word in ((-411,'YAW'),(-375,'ROLL'),(-337,'PITCH')):
        paddle(x,532,1); legend((x,553,word,2.8),(x+11,541,'ON',2.3),(x,518,'OFF',2.3))
    legend((-393,530,'RESET',2.3),(-356,530,'RESET',2.3))
    box(-412,496,6,19,18,4,shroud,1); box(-412,496,6.8,15.6,14.6,2,caps,1); say(-412,509,'BIT',2.6)
    tog(-389,493,-1); legend((-389,508,'TF\nCOUPLE',2.3),(-389,480,'OFF',2.3))
    push(-347,497,5.6); push(-326,496,5.6,lens); legend((-347,509,'T/O',2.6),(-326,508,'TRIM',2.6))
    down_(-307,512,'CAS',3.2,10)
with desk(-1):
    board(M,I,428,475)
    board(-435,I,215,428,[(8,-8.6),(128,-8.6),(8,204),(128,204)] and [(-59,-98),(59,-98),(-59,98),(59,98)])
with desk(-1): # Lights outside.
    board(M,I,152,215)
    screws([(-405,161),(-345,206),(-326,160)],2.8)
    pointer(-409,187,-86,11.4,None,((-86,'OFF'),(-40,'1'),(0,'2'),(40,'3'),(80,'4'),(120,'5'),(170,'BRT')),2.4)
    pointer(-333,185,-86,11.4,None,((-86,'OFF'),(-46,'1'),(-6,'2'),(34,'3'),(74,'4'),(112,'5'),(160,'BRT')),2.4)
    say(-409,210,'FORMATION',2.7); say(-331,209.6,'POSITION',2.7); say(-352,164,'FLASH',2.3)
    tog(-372,193,-1,0,15); tog(-373,164,-1,0,15)
    legend((-371,209,'ANTI\nCOLLISION',2.3),(-360,197,'ON',2.2),(-361,184,'OFF',2.2),(-385,177,'VERT TAIL\nFLOOD',2.3),(-361,169,'BRT\nDIM',2.1),(-361,156.6,'OFF',2.2))
    down_(-306.6,185,'EXT LT',2.9,6.6)
with desk(-1): # Sensors.
    board(M,I,20,152)
    screws([(-431,117),(-312,108),(-431,46),(-321,28)],2.8)
    paddle(-414,127,1,0,24); paddle(-377,126,0,-1,24)
    pointer(-343,124,40,11.4,'RADAR',((-56,'OFF'),(-6,'STBY'),(44,'OPR'),(96,'EMERG')),2.4)
    legend((-411,146,'TF RDR'),(-399,136,'ON',2.2),(-397,124,'STBY',2.2),(-414,112,'OFF',2.2),(-377,146.6,'RDR ALT'),(-377,141,'OVERIDE',2.2),(-364,126,'ON',2.2),(-377,112,'OFF',2.2),(-343,147.6,'RADAR'))
    pointer(-414,80,72,12,None,((-60,'OFF'),(-14,'STORE'),(28,'ALIGN'),(52,'GC'),(84,'NAV')),2.4); say(-414,104,'INS')
    stacked(-367,78,-10,0); say(-367,99,'GAIN\nLEVEL',2.2); say(-344,103,'NAV FLIR',2.7)
    mark(-379,98,-379,103,.8); mark(-379,103,-358,103,.8); mark(-330,103,-320,103,.8); mark(-320,103,-320,96,.8)
    paddle(-331,78,1,0,24); legend((-318,86,'ON',2.2),(-316,77,'STBY',2.2),(-331,62,'OFF',2.2))
    pointer(-405,37,-32,12,None,((-60,'OFF'),(-14,'POLL'),(28,'NORM'),(66,'SIL'),(110,'HOLD')),2.4); say(-405,58.4,'JTIDS')
    push(-329,40,5.6); say(-329,55,'CC\nRESET',2.4)
    down_(-306.6,84,'SENSOR',3.2,9)
with desk(-1):
    board(M,I,-124,20)
    board(M,I,-272,-124)
    board(M,I,BACK,-272)
    # Valve of the suit.
    turned(-372,-330,[(26,3),(26,5),(17,5.6)],worn,40); disk(-372,-330,5.2,18,2,rim,36)
    loft([oval(-372,-330,z,r,r,32) for z,r in ((3,12),(12,12),(14,10),(14.6,5))],white)
    for a in range(4):
        small(-372+21*cos(a*tau/4+.78),-330+21*sin(a*tau/4+.78),2.2,5)
    say(-318,-330,'ANTI-G\nTEST',2.8)

# ============================ Right, inner column ============================
O, M, I = OUTER, MIDDLE, INNER
with desk(1): # Oxygen.
    board(I,M,530,617,[(-63,34),(63,34),(-63,-34),(63,-34),(-63,2),(63,2)])
    z = instrument(389,592,15,0,3,False)
    ticks(389,592,z+.3,14.6,[-130+i*13 for i in range(21)],3,.6)
    ring_of(389,592,z+.3,9,[(-130+i*65,('0','100','300','500')[i]) for i in range(4)],2.2)
    with local(389,592,z+.7,-.5):
        stroke(0,-3,0,12,0,1.3,ink)
    say(333,597,'FLOW',2.6); box(333,586,4,17,8,1.2,shroud,3); box(333,586,4.4,13,4.6,1.2,white,2)
    # Filler valve with its dust cap on a chain, and the hook beside it.
    turned(362,604,[(13,3),(13,6),(11,8),(9,8)],steel,30)
    loft([oval(362,604,z_,r,r,24) for z_,r in ((3,8),(16,8),(17,10),(24,10),(25.4,8))],caps)
    for i in range(12):
        a = -1.2-i*.24
        rod((374+cos(a)*13*1.1-10,600+sin(a)*17,4+sin(i*1.9)*.8),(374+cos(a-.2)*13*1.1-10,600+sin(a-.2)*17,5),1.3,steel,6)
    disk(424,604,5,8,3,caps,28); rod((424,604,4),(424,606,26),4.6,caps,18,3.8)
    with local(424,606,20,.7):
        box(0,8,6,9,24,5,nickel,2); disk(0,20,7,6,6,steel,20)
    for x,y,coat,word,lean in ((328,553,red,'EMERGENCY\nNORMAL\nTEST MASK',.35),(369,553,white,'100%\n\nNORMAL',-.35),(413,548,green,'ON\n\nOFF',-.3)):
        box(x,y,4,10,25,1.4,shroud,2)
        with local(x,y,4,lean,'X'):
            box(0,0,15,8.4,9,15,coat,1.4)
        say(x+(17 if x < 400 else -13),y,word,2.1)
    with local(420,558,4,-.3,'X'):
        loft([oval(0,0,z_,r,r,28) for z_,r in ((4,3),(12,3.4),(13,8),(18,8.6),(20,7))],nickel)
    down_(306,574,'OXYGEN',2.8,6.4)
with desk(1): # Engines.
    board(I,M,440,530)
    screws([(352,524),(389,450),(346,450)],2.6)
    for x in (319,340,399,420):
        paddle(x,511,1,0,22)
    legend((329,526,'ON',2.3),(329,499,'OFF',2.3),(409,526,'ON',2.3),(409,499,'OFF',2.3),(371,526,'EMERG GEN',2.4),(371,498.6,'ISOLATE',2.2),(356,511,'MAN',2.2),(385,512,'AUTO',2.2))
    down_(308.4,510,'GEN',2.4,5); down_(430.6,511,'ENG',2.4,5)
    tog(371,512,1,0,17,'BATT')
    for x,word in ((327,'L ENG'),(417,'R ENG')):
        box(x,474,4,19,46,1.2,shroud,1); cover(x,470,16,30,green,False)
        for u in (-8.6,8.6):
            box(x+u,470,11,1.6,30,8,green)
        loft([oval(x,482,z_,r,r,16) for z_,r in ((3,2.4),(14,2.6),(17,3.4),(20,2))],nickel)
        down_(x+(-14 if x < 380 else 14),474,word,2.3,4.6); down_(x+(14 if x < 380 else -14),474,'MASTER',2.3,4.6)
    tog(359,473,-1,0,15); legend((359,487,'EXT PWR\nRESET',2.2),(359,460,'OFF',2.2),(384,494,'READY',2.3)); push(383,485,5,lens)
    tog(383,464,-1,0,15); legend((396,466,'ON',2.2),(383,451.6,'STARTER',2.3))
    down_(306,470,'ENGINE',2.6,5.6)
with desk(1):
    board(I,M,392,440); board(I,M,350,392); board(I,M,333,350,[(-63,0),(63,0)])
    box(369.5,341.5,3.3,112,15,1,olive)
    board(I,M,25,333,[(-63,144),(63,144),(-63,60),(63,60),(-63,-36),(63,-36),(-63,-144),(63,-144)])
    dice = Random(5)
    for y in (312,290,268,246,226,120,98,74,52): # Rivets of the doubler below.
        for x in (330,352,388,408):
            with local(x+dice.uniform(-9,9),y+dice.uniform(-6,6),3):
                rivet((0,0,0),(0,0,1),3.6,olive)
    # Anchor plate.
    slab([(301,133),(437,133),(437,212),(301,212)],casting,5.4,5)
    outline = [(-36,3),(-33,9),(33,9),(36,3)]
    loft([[(369+u*(1 if k == 0 else 1),y,5.4+(z-3)) for u,z in outline][::(-1 if False else 1)] for k,y in enumerate((214,131))],casting,False)
    disk(369,172,11.8,9,.6,shroud,30)
    for x in (315,424):
        for y in (148,198):
            loft([oval(x,y,z_,r,r,6) for z_,r in ((5,7.4),(9.4,7.4),(10,6.6))],nickel,False)
    for x,kind in ((368,0),(404,1)): # Plug and socket.
        box(x,47,5,31,29,2,caps,2)
        for u in (-11,11):
            for v in (-10,10):
                small(x+u,47+v,2,5)
        turned(x,47,[(10,5),(10,10),(8,11),(6.6,10.4),(6.4,5)],steel,30)
        if kind == 0:
            loft([oval(x,47,z_,r,r,28) for z_,r in ((5,7),(16,9),(19,9),(20,7.6))],casting)
        else:
            disk(x,47,6,6.6,1,shroud,24)
    board(I,M,-124,25,[(-63,62),(63,62),(-63,-62),(63,-62)])
    for x in (315,425):
        loft([oval(x,8,z_,r,r,6) for z_,r in ((3,7.4),(7.6,7.4),(8.4,6.6))],nickel,False)


# Hoses of the mask and the suit, coiled in their tray behind the panels.
bellows([(343,12,up(343)+2),(350,-8,up(350)+34),(372,-44,up(372)+44),(404,-92,up(404)+34),(438,-150,up(438)+30),(452,-220,up(452)+20),(424,-286,up(424)+16),(372,-296,up(372)+16),(336,-250,up(336)+18),(338,-196,up(338)+20),(380,-168,up(380)+44),(446,-190,up(446)+54),(500,-240,up(500)+30)],19,hose)
tube(arc_([(395,14,up(395)),(402,-20,up(402)+24),(430,-70,up(430)+40),(470,-130,up(470)+40),(520,-190,up(520)+20)],6),6,caps,12)
with desk(1):
    turned(343,12,[(25,3),(25,8),(22,10),(19,9)],casting,40)
    # Tray.
    slab([(I+1,BACK),(O,BACK),(O,-126),(I+1,-126)],caps,-2,5)
    for a,b,c,d in ((I+2,BACK,I+14,-126),(O-12,BACK,O,-126),(I+2,-138,O,-126)):
        box((a+c)/2,(b+d)/2,9,abs(c-a),abs(d-b),13,shell,1)

# ============================ Right, outer column ============================
with desk(1): # Anti-ice.
    slab([(M+.7,612.6),(O-.7,587),(O-.7,468.7),(M+.7,468.7)],plate)
    for x,y in ((450,603),(556,579),(450,477),(556,477)):
        fastener(x,y)
    screws([(465,598),(524,585),(465,509),(556,516)],2.8)
    box(474,574,6,20,20,4,shroud,1); box(474,574,6.8,17,17,2,caps,1); say(474,557.6,'OXY\nTEST',2.6)
    paddle(538,547,0,1,24); legend((534,567,'ANTI-FOG',2.7),(534,561,'HOT',2.3),(521,547,'NORM',2.2),(538,533,'COLD',2.3))
    mark(456,514,456,519,.8); mark(456,519,484,519,.8); mark(520,519,552,519,.8); mark(552,519,552,514,.8); say(502,519,'ANTI-ICE',2.8)
    paddle(474,489,0,1,20); paddle(506,489,0,1,20); tog(537,488,1)
    legend((474,508,'WINDSHIELD',2.2),(506,509,'PITOT\nHEAT',2.2),(537,509,'ENG\nHEAT',2.2),(537,500,'ON',2.1),(523,488,'OFF',2.1),(537,475,'TEST',2.2),(474,475,'OFF',2.2),(506,475,'OFF',2.2))
with desk(1): # Air conditioning.
    board(M,O,392,468)
    tog(482,449,1); tog(535,449,1)
    legend((468,460,'AUTO',2.2),(468,450,'MAN',2.2),(468,441,'OFF',2.2),(520,460,'MAX',2.2),(520,450,'NORM',2.2),(520,441,'MIN',2.2),(454,432,'AIR\nCOND',2.6))
    pointer(486,414,4,11); legend((471,399,'COLD',2.4),(501,399,'HOT',2.4))
    lobed(535,413,0,9.2,None,()); legend((535,430,'BOTH',2.4),(516,416,'L\nENG',2.2),(554,416,'R\nENG',2.2),(535,397.6,'OFF',2.3))
    for a,b in ((460,442),(424,400)):
        mark(456,a,459,a+3,.8) if a < 430 else mark(459,a,456,a-4,.8); mark(456,a-4 if a > 430 else a,456,b,.8)
with desk(1): # Lights inside.
    board(M,O,209,392,[(-54,83),(54,83),(-54,16),(54,16),(-54,-83),(54,-83)])
    screws([(509,385),(454,293),(553,285),(505,216)],2.8)
    pointer(479,368,40,11); say(476,388,'CONSOLE',2.7); legend((463,353,'OFF',2.3),(494,353,'BRT',2.3))
    pointer(535,368,8,11); say(535,388,'INST PNL',2.7); legend((519,353,'OFF',2.3),(551,353,'BRT',2.3))
    tog(462,319,-1); legend((462,338,'LT\nTEST',2.5),(462,331,'ON',2.1),(462,305,'OFF',2.2))
    lobed(509,322,60); say(505,342,'UFC',2.6)
    tog(546,319,-1); legend((546,338,'STBY\nCOMP',2.4),(546,331,'ON',2.1),(546,305,'OFF',2.2))
    lobed(480,281,60); say(476,300,'CHART LT',2.6)
    tog(531,280,1,0,17,'NVG'); legend((531,300,'DISPLAY',2.6),(531,293.6,'DAY',2.3),(531,266,'NIGHT',2.3))
    lobed(482,237,40,9.6,None,((-140,'OFF'),(130,'BRT'))); say(476,256,'WARNING\nCAUTION',2.4); say(482,218,'RESET',2.4)
    lobed(531,237,60,9.6,'FLOOD'); say(531,256,'STORM\nFLOOD',2.4)
    down_(447,346,'INTERIOR',2.7,6.6); down_(447,268,'LT',2.7,6.6)
with desk(1):
    board(M,O,139,209); board(M,O,28,139); board(M,O,-124,28)
utility_light()
lock()

# --- Red guards and small switches along the left wall -----------------------------------------------------------------
def shutter(x, f, z, word):
    """Red guard that hangs on the wall over its switch."""
    with local(x,f,z), local(0,0,0,tau/4), local(0,0,0,radians(66),'X'):
        box(0,0,-2,34,62,8,cheek,2)
        side = [(-26,0),(26,0),(26,10),(14,19),(-14,21),(-26,15)]
        loft([[(u,v,d) for v,d in side] for u in (-11,11)],red,False)
        with local(0,0,21.2,-tau/4):
            say(0,0,word,7,.2)
        rod((-14,25,4),(14,25,4),3,steel,12)


shutter(-520,407,-622,'VMAX')
shutter(-541,212,-622,'')
for x,f,words_ in ((-579,317,('ON','OFF','NCTR ENABLE')),(-579,148,('UPPER','LOWER','IFF ANT SEL'))):
    with desk(-1):
        slab([(x-13,f-30),(x+13,f-30),(x+13,f+30),(x-13,f+30)],plate,5,4)
        with local(0,0,2):
            paddle(x,f-4,0,-.6,24)
            say(x,f+14,words_[0],2.2); say(x,f-19,words_[1],2.2)
            with local(x+9,f,0,tau/4):
                say(0,0,words_[2],2.2)
        small(x,f+25,2.4,5); small(x,f-25,2.4,5)
with local(-560,16,-650), local(0,0,0,tau/4), local(0,0,0,radians(74),'X'):
    hazard(0,0,60,44,0,14); box(0,4,1.4,40,16,.8,safety); say(0,4,'BATTERY\nDISCONNECT',3.6,1.6,shroud)
    box(18,-30,14,16,30,14,red,2)

quadrant()
throttles()
stick()
seat_rails()

build('Strike side consoles', str(Path(__file__).with_suffix('.glb')), 'Strike', lit=True)

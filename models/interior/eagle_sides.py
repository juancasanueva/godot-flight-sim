"""F-15EX side consoles: its panels, the hose of the mask, the lever of the canopy, and the parts of
f15_desks.py in charcoal.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places come from a photograph
of the maker.
"""
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from f15_desks import *

for coat,rgb in [(shell,'515358'),(rail,'313237'),(rim,'6a6c70'),(plate,'3c3e43'),(ivory,'8e9093'),(grip,'262628'),(rubber,'292a2d'),(cheek,'3b3c40'),(casting,'45464c'),
        (caps,'232326'),(worn,'7d7e7e'),(primer,'55565a'),(hose,'3f6d4c'),(olive,'3e3f43'),(copper,'55565a'),(green,'2a7a50'),(engraving,'c4c7c3'),(throat,'b5542f')]:
    recolor(coat,rgb)
bronze = paint('Bronze rim', '7a6a58', .45, .42)
orange = paint('Orange band', 'd77a1e', .1, .5)
lit_ = paint('Arc green', '2f9a5a', .0, .5)
amber = paint('Yellow tags', 'c79a22', .0, .6)


def bars(x, y, w, h, step=8):
    """Plate with orange, white and black bars on the slant."""
    box(x,y,3.4,w+2,h+2,1,shroud,1)
    v, i = -h/2-w*.8, 0
    while v < h/2:
        coat = (orange,white)[i%2]
        poly = [(-w/2,v),(w/2,v+w*.8),(w/2,v+w*.8+step*.62),(-w/2,v+step*.62)]
        poly = clip_y(poly,h/2)
        if len(poly) > 2:
            plank([(x+a,y+b,3.7) for a,b in poly],coat)
        v += step
        i += 1


def clip_y(poly, a):
    for s in (1,-1):
        out = []
        for p,q in zip(poly,poly[1:]+poly[:1]):
            u, v = a-s*p[1], a-s*q[1]
            if u >= 0:
                out.append(p)
            if (u < 0) != (v < 0):
                k = u/(u-v)
                out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
        poly = out
        if not poly:
            break
    return poly


def square(x, y, a=15, word=''):
    """Lamp under a square cap in a sunken frame."""
    box(x,y,5,a+5,a+5,3,shroud,1); box(x,y,6,a+2,a+2,1.4,caps,1); box(x,y,8,a-3,a-3,3,ivory,1)
    if word:
        say(x,y+a*.5+7,word,2.8)


def small_gauge(x, y, r, word, arcs, places, turn):
    """Round meter with coloured arcs."""
    z = instrument(x,y,r,0,3,False)
    for a,b,coat in arcs:
        n = 14
        for i in range(n):
            t = radians(a+(b-a)*(i+.5)/n)
            with local(x,y,z+.2,-t):
                box(0,r*.80,.3,r*radians(abs(b-a))/n*.86,r*.22,.3,coat)
    for a,w in places:
        t = radians(a)
        say(x+sin(t)*r*.50,y+cos(t)*r*.50,w,2.7,z+.3)
    say(x,y-r*.42,word,2.1,z+.3)
    with local(x,y,z+.8,-radians(turn)):
        stroke(0,-r*.2,0,r*.80,0,1.1,ink)


sheets(((298,640),(440.6,640),(442,612),(500,599),(WALL,570)),(656,590))
walls()
left_column()

# --- Left, beside the seat ------------------------------------------------------------------------------
M, I = -MIDDLE, -INNER
with desk(-1): # Speed for the gear.
    box(-372,652,3,132,11,1.4,maroon,1); say(-372,652,'CAUTION: DO NOT LOWER GEAR ABOVE 300 KT',3.6)
with desk(-1): # Electrics.
    board(M,I,590,640,[(-63,17),(63,17),(-63,-17),(63,-17)])
    tog(-374,614,1,0,18,'BATT',False,9)
    legend((-374,631,'BATTERY',3.4),(-357,616,'ON',3),(-374,600,'OFF',3),(-327,596,'BATTERY',2.4))
    small_gauge(-327,616,15,'VOLT',((-62,-28,red),(-26,0,amber),(2,62,lit_)),((-44,'20'),(44,'30')),34)
    down_(-306,614,'ELEC',3.6,8)
with desk(-1): # Flight controls.
    board(M,I,474,590)
    screws([(-420,580),(-330,582),(-420,484),(-334,482)],2.8)
    tog(-398,563,1,0,16,None,True); say(-400,580,'RESET',3.4)
    mark(-416,541,-416,546); mark(-416,546,-406,546); mark(-378,546,-368,546); mark(-368,546,-368,541); say(-392,546,'BIT',3.4)
    square(-392,526,20)
    box(-352,552,4,20,40,1.4,shroud,1); cover(-352,550,17,28,red,True)
    legend((-352,579,'GAIN',3),(-352,573.4,'ORIDE',2.6),(-352,526,'NORM',2.8))
    tog(-316,556,1); legend((-316,577,'TF',3),(-316,571.6,'COUPLE',2.8),(-316,540,'OFF',2.8))
    push(-316,512,6,lit_); say(-316,526,'T/O TRIM',3)
    down_(-306,492,'FCS',3.6,8)
    for x in (-428,-311):
        fastener(x,500,3.6)
with desk(-1): # Under the throttles.
    board(M,I,460,474,[(-63,0),(63,0)],(8,5))
    board(-435,I,246,460,[(-59,-98),(59,-98),(-59,98),(59,98)])
with desk(-1): # Lights outside.
    board(M,I,166,246)
    screws([(-405,175),(-345,238),(-326,174)],2.8)
    pointer(-409,206,-86,11.4,None,((-86,'OFF'),(-40,'1'),(0,'2'),(40,'3'),(80,'4'),(120,'5'),(170,'BRT')),2.6)
    pointer(-333,204,-86,11.4,None,((-86,'OFF'),(-46,'1'),(-6,'2'),(34,'3'),(74,'4'),(112,'5'),(160,'FLASH')),2.6)
    say(-409,232,'FORMATION',3); say(-333,231,'POSITION',3)
    tog(-372,216,-1,0,15); tog(-373,182,-1,0,15)
    legend((-371,235,'ANTI\nCOLLISION',2.6),(-359,220,'ON',2.4),(-360,206,'OFF',2.4),(-386,196,'VERT TAIL\nFLOOD',2.5),(-360,187,'BRT\nDIM',2.3),(-360,174,'OFF',2.4))
    down_(-306,206,'EXT LT',3.2,7.4)
with desk(-1): # Sensors.
    board(M,I,20,166)
    screws([(-431,128),(-312,122),(-431,46),(-321,28)],2.8)
    paddle(-414,138,1,0,24); paddle(-377,137,0,-1,24)
    pointer(-343,132,40,11.4,'RADAR',((-56,'OFF'),(-6,'STBY'),(44,'ON'),(96,'EMERG')),2.6)
    legend((-411,158,'TF RDR',2.8),(-397,147,'ON',2.4),(-396,135,'STBY',2.4),(-414,122,'OFF',2.4),(-377,158,'RDR ALT',2.8),(-363,137,'ON',2.4),(-377,122,'OFF',2.4),(-343,158,'RADAR',2.8))
    pointer(-414,86,28,12,None,((-60,'OFF'),(-10,'ALIGN'),(40,'NAV'),(80,'TEST')),2.6); say(-416,110,'EGI',3)
    lobed(-367,84,50); say(-367,104,'IRST',3)
    paddle(-331,84,1,0,24); legend((-317,92,'ON',2.4),(-331,68,'OFF',2.4),(-331,106,'NAV FLIR',2.8))
    push(-405,42,6); say(-405,57,'ADCP RESET',2.8)
    pointer(-340,40,-32,11.4,None,((-60,'OFF'),(-10,'NORM'),(40,'SIL'),(90,'HOLD')),2.6); say(-364,56,'LINK 16',2.8)
    down_(-306,84,'SENSOR',3.4,9.4)
with desk(-1):
    board(M,I,-124,20); board(M,I,-272,-124); board(M,I,BACK,-272)
    turned(-372,-330,[(26,3),(26,5),(17,5.6)],worn,40); disk(-372,-330,5.2,18,2,rim,36)
    loft([oval(-372,-330,z,r,r,32) for z,r in ((3,12),(12,12),(14,10),(14.6,5))],caps)
    say(-318,-330,'ANTI-G\nTEST',2.8)

# --- Right, beside the seat -----------------------------------------------------------------------------
O, M, I = OUTER, MIDDLE, INNER
with desk(1): # Oxygen: flow window, pressure, and the levers with their coloured ends.
    board(I,M,566,640,[(-63,29),(63,29),(-63,-29),(63,-29)])
    small_gauge(376,618,16,'OXY PSI',((-120,-60,red),(-56,120,lit_)),((-90,'0'),(0,'2'),(90,'5')),36)
    say(333,629,'FLOW',3.2); box(333,617,4,19,9,1.2,shroud,3); box(333,617,4.4,15,5.6,1.2,white,2)
    say(420,630,'SUPPLY',3.2)
    for x,y,coat,words_,lean in ((325,589,red,('EMERGENCY','NORMAL','TEST MASK'),.3),(362,586,white,('100%','','NORM'),-.32),(402,592,green,('PBG','ON','OFF'),.34)):
        box(x,y,4,11,27,1.4,shroud,2)
        for i,word in enumerate(words_):
            say(x+(18 if x < 400 else -13),y+8-i*8,word,2.5)
        with local(x,y,4,lean,'X'):
            box(0,0,16,9,10,16,coat,1.6)
    with local(425,586,4,-.2,'X'):
        loft([oval(0,0,z_,r,r,28) for z_,r in ((0,4),(9,4.4),(10,9),(17,9.6),(19,7.6))],green)
    down_(304.6,602,'OXYGEN',3,7)
with desk(1): # Engines.
    board(I,M,474,566)
    screws([(306,555),(434,556),(336,482),(432,482)],2.6)
    for x,word in ((316,'L'),(334,'R'),(394,'L'),(413,'R')):
        tog(x,540,1,0,16); say(x,555,word,2.8)
    legend((325,560.6,'GEN',3),(403.6,560.6,'CONTR',3),(316,525,'OFF',2.4),(334,525,'OFF',2.4),(394,525,'OFF',2.4),(413,525,'OFF',2.4))
    paddle(363,541,1,0,24); legend((363,561,'EMERG GEN',2.8),(379,549,'AUTO',2.4),(379,540,'MAN',2.4),(363,525,'ISOLATE',2.4))
    for x,word,side in ((322,'L ENG MASTER',14),(420,'R ENG MASTER',-14)):
        box(x,499,4,20,44,1.2,shroud,1); cover(x,496,17,30,green,True); down_(x+side,502,word.split()[0]+' ENG',2.5,5.4); down_(x-side,502,'MASTER',2.5,5.4)
    tog(357,494,-1,0,15); legend((357,513,'EXT PWR',2.5),(357,508.4,'RESET',2.4),(357,479.6,'OFF',2.4))
    push(384,508,4.6,lit_); say(384,519.6,'READY',2.6)
    tog(384,489,-1,0,15); legend((396,492,'ON',2.4),(384,476.6,'STARTER',2.5))
    down_(304.6,520,'ENGINE',3,7)
with desk(1): # Electronic warfare.
    board(I,M,347,474)
    screws([(337,466),(430,372),(341,354)],2.8)
    for x,word,low in ((323,'PWR','OFF'),(362,'XMIT','INHBT'),(404,'DISP','ENBL')):
        tog(x,444,1); say(x,462,word,3.2); say(x,428,low,2.6)
    legend((335,447,'ON',2.6),(378,447,'ENBL',2.6),(421,447,'BYPASS',2.6),(421,439,'OFF',2.6))
    mark(312,421,312,415,.8); mark(312,415,334,415,.8); say(346,415,'DEWS',3.4); mark(358,415,372,415,.8); mark(372,415,372,362,.8); mark(372,362,376,362,.8)
    say(398,421,'EXPENDABLES',3.4)
    bars(393,390,20,46)
    box(420,390,4,21,42,1.4,shroud,1); cover(420,390,18,32,red,True); down_(434,391,'JETT',2.7,5.8)
    say(420,364,'NORM',2.6)
    tog(330,378,1); legend((330,396,'CMWS',3.4),(343,382,'ON',2.6),(330,362,'OFF',2.6))
    down_(304.6,406,'EW',3.6,8)
with desk(1):
    board(I,M,236,347,[(-63,46),(63,46),(-63,-46),(63,-46)])
    board(I,M,25,236,[(-63,96),(63,96),(-63,0),(63,0),(-63,-96),(63,-96)])
    board(I,M,-124,25,[(-63,62),(63,62),(-63,-62),(63,-62)])
    turned(338,-6,[(25,3),(25,8),(22,10),(19,9)],casting,40)
    # Tray at the back.
    slab([(I+1,BACK),(O,BACK),(O,-126),(I+1,-126)],caps,-2,5)
    for a,b,c,d in ((I+2,BACK,I+14,-126),(O-12,BACK,O,-126),(I+2,-138,O,-126)):
        box((a+c)/2,(b+d)/2,9,abs(c-a),abs(d-b),13,shell,1)

# Green hose of the mask in a loop on the console, held by a strap; it goes on to its tray.
loop = [(338,-6,up(338)+4),(334,40,up(334)+30),(320,104,up(320)+34),(314,164,up(314)+30),(332,216,up(332)+26),(374,232,up(374)+24),(408,204,up(408)+26),(418,148,up(418)+30),(414,80,up(414)+38),(418,0,up(418)+44),(436,-90,up(436)+40),(446,-190,up(446)+26),(420,-270,up(420)+18),(370,-286,up(370)+16),(336,-240,up(336)+18)]
bellows(loop,17,hose,8)
ring_ = arc_(loop,14)
at = min(range(len(ring_)),key=lambda i: (ring_[i]-Vector((372,232,up(372)+24))).length)
tube([ring_[at-2],ring_[at],ring_[at+2]],18.6,green,24)
tube(arc_([(392,6,up(392)),(398,-26,up(398)+22),(428,-76,up(428)+16),(470,-130,up(470)+30),(520,-190,up(520)+20)],6),6,caps,12)

# --- Right, at the wall ---------------------------------------------------------------------------------
with desk(1): # Environment.
    slab([(M+.7,612.6),(O-.7,587),(O-.7,512.7),(M+.7,512.7)],plate)
    for x,y in ((450,603),(556,579),(450,521),(556,521)):
        fastener(x,y)
    square(474,580,18); legend((500,588,'OXY',3.2),(500,581,'BIT/BOS',3.2))
    mark(462,566,462,561,.8); mark(456,561,490,561,.8); mark(530,561,552,561,.8); mark(552,561,552,556,.8); say(510,561,'ANTI-ICE',3.4)
    tog(478,534,1); tog(532,536,1)
    legend((478,552,'WINDSHIELD',2.8),(491,537,'ON',2.6),(478,519.6,'OFF',2.6),(532,554,'PITOT HEAT',2.8),(546,541,'ON',2.6),(548,533,'AUTO',2.6),(532,520.6,'OFF',2.6))
    down_(446.6,566,'ECS',3.4,7.6)
with desk(1): # Air conditioning.
    board(M,O,430,512)
    pointer(500,462,150,14); legend((478,446,'COLD',2.8),(523,446,'HOT',2.8),(462,480,'AIR',3.4),(462,473,'COND',3.4))
    lobed(541,482,20,8.4,None,((-140,'L'),(140,'R'))); say(541,500,'FLOW',2.8)
    tog(478,492,1,0,15); legend((492,496,'AUTO',2.6),(478,505.6,'TEMP',2.8))
with desk(1): # Lights inside.
    board(M,O,272,430,[(-54,70),(54,70),(-54,0),(54,0),(-54,-70),(54,-70)])
    screws([(512,421),(450,376),(553,366),(505,280)],2.8)
    ends = ((-140,'OFF'),(140,'BRT'))
    lobed(478,398,60,11,None,ends,2.8); say(478,417,'CONSOLE',3.2)
    lobed(535,400,30,9.6,None,ends,2.8); say(535,418,'INST',3.2)
    lobed(511,364,-30,9.6,None,ends,2.8); say(511,381,'RCCP',3.2)
    tog(462,352,-1); legend((462,371,'LT TEST',3),(475,356,'ON',2.6),(462,337,'OFF',2.6))
    tog(545,352,1,0,17,'NVG'); legend((545,371,'DISPLAY',3),(545,365,'DAY',2.6),(545,337,'NIGHT',2.6))
    lobed(482,318,60,9.6,None,ends,2.8); say(482,335,'CHART',3.2)
    lobed(478,290,40,9.6,None,((-120,'OFF'),(120,'BRT')),2.8); say(505,304,'WARNING\nCAUTION',2.8)
    lobed(535,302,60,9.6,'FLOOD',ends,2.8); say(535,322,'STORM\nFLOOD',2.8)
    down_(447,398,'INTERIOR',3,6.6); down_(447,318,'LT',3.2,7)
with desk(1): # Sight on the helmet.
    board(M,O,196,272)
    lobed(500,230,20,12,None,((-120,'OFF'),(120,'BRT')),3); say(500,254,'HMD',3.6)
    down_(447,234,'AVNCS',3.4,7.6)
with desk(1):
    board(M,O,139,196); board(M,O,28,139); board(M,O,-124,28)
utility_light()

# Black lever of the canopy, which reaches out of the wall over the panels.
with local(566,474,-650):
    box(4,0,14,26,58,52,casting,4)
    for u in (-20,20):
        with local(-9,u,0), local(0,0,0,-tau/4,'Y'):
            disk(0,0,1.4,4,3,steel,18)
way_ = [(558,474,-652),(530,480,-646),(496,486,-634),(462,488,-628)]
tube(arc_(way_,6),7,caps,20)
loft([[tuple(Vector((452,488,-626))+Vector((d,r*cos(i*tau/28),r*sin(i*tau/28)))) for i in range(28)] for d,r in [(-15*cos(i*tau/20),15*sin(i*tau/20)+.05) for i in range(11)]],caps)
lock()

# --- Throttles, stick and what stands beside the seat ----------------------------------------------------
with local(0,32,0):
    quadrant(((233,'OFF'),(288,'IDLE'),(356,'MIL'),(410,'MAX')),(250,376),5.6,False,bronze)
    throttles()
stick()
seat_rails(6)

build('Eagle side consoles', str(Path(__file__).with_suffix('.glb')), 'Eagle', lit=True)

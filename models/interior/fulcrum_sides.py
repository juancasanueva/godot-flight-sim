"""MiG-29 side consoles: decks and wall panels on both sides, the navigation panel under the
telltales, floor struts, twin throttles on their rails and the tall black stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *

for coat,rgb in [(shell,'2a7567'),(rail,'2a2d2f'),(rim,'3f6f66'),(plate,'2f7d6e'),(ivory,'d8d6c8'),(grip,'1d1f21'),(red,'b4241c'),(nickel,'b9b6ac'),(safety,'e3b02c')]:
    recolor(coat,rgb)
dark = paint('Black enamel', '191b1c', .06, .5)
floor = paint('Floor', '3d4240', .06, .75)
edge = paint('Machined edges', 'b3bbb5', .2, .5)
orange = paint('Orange keys', 'd8641c', .05, .5)
blue = paint('Blue guards', '4d86a8', .05, .5)
brown = paint('Brown guards', '7a4a2c', .05, .5)
wall = paint('Cockpit enamel', '2c7869', .1, .6)
shroud = paint('Shroud', '08090a', .02, .95, .02)
clear = paint('Clear lid', 'a9b4b2', .0, .2)
strap = paint('Leather', '3b332c', .0, .85)
AMBER, GREEN, RED = 'ee9a2a', '49d95c', 'e0402c'

INNER, OUTER = 262, 490
DECK, BACK, FRONT = -590, -460, 545


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


@contextmanager
def upright(s, y, z, tilt=.16, x=478):
    """Board on the wall: its x runs to the pilot's right hand when they turn to it, its y up."""
    with local(s*x,y,z,-s*tau/4), local(0,0,0,tau/4-tilt,'X'):
        yield


def bulb(name, rgb):
    return paint('Lamp '+name, rgb, .05, .5)


def bolt(x, y, z, r=2.8):
    disk(x,y,z+.3,r*1.2,1,rubber,10)
    disk(x,y,z+1.2,r,1.2,nickel,12)
    with local(x,y,z+1.3,(x+y)*.46):
        stroke(-r*.75,0,r*.75,0,0,.8,rubber)


def slab(x, y, w, h, r=5, mat=plate):
    """Enamel plate with a worn edge and a screw in each corner."""
    box(x,y,2.6,w,h,4,mat,r)
    a, b = w/2, h/2
    path = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    for p,q in zip(path,path[1:]+path[:1]):
        stroke(x+p[0],y+p[1],x+q[0],y+q[1],2.8,.5,edge if mat != dark else rim)
    if w > 40 and h > 24:
        for u in (-1,1):
            for v in (-1,1):
                bolt(x+u*(a-6),y+v*(b-6),2.6)


def words(x, y, title, size=3.6, z=3, tag=True):
    """Lines of an engraved legend, on its black plate."""
    lines = title.split('\n')
    if tag:
        box(x,y,z+.6,max(map(len,lines))*size*.79+4,len(lines)*size*1.45+1.6,1.6,dark,.9)
        z += 1
    for i,line_ in enumerate(lines):
        text(x,y+((len(lines)-1)/2-i)*size*1.45,z,line_,size)


def bat(x, y, tip=ivory, lean=1, live=None, high=18, z=0):
    """Bat switch in a steel nut."""
    disk(x,y,z+4,7,2,rubber,20)
    disk(x,y,z+6,5.6,3,nickel,6)
    def lever_():
        rod((0,0,0),(0,0,high-7),2.1,nickel,10,2.3)
        rod((0,0,high-7),(0,0,high+3),2.8,tip,14,4)
    if live:
        with part('Switch '+live,x,y,z+5):
            lever_()
    else:
        with local(x,y,z+5,-lean*.36,'X'):
            lever_()


def push(x, y, mat=ivory, r=5, z=0):
    disk(x,y,z+4.6,r+2.4,2,rubber,22)
    disk(x,y,z+5.4,r+1.2,2,nickel,22)
    disk(x,y,z+9,r,5,mat,22)


def dial(x, y, r=9, angle=0, live=None, arc=True, z=0):
    """Black knob with a white line, and the white arc of its travel."""
    if arc:
        for i in range(12):
            a, b = 2.2-i*.366, 2.2-(i+1)*.366
            stroke(x-sin(a)*(r+4),y+cos(a)*(r+4),x-sin(b)*(r+4),y+cos(b)*(r+4),z+3,.9,ink)
    disk(x,y,z+5,r+1.4,3,rubber,24)
    with part('Switch '+live,x,y,z+8) if live else local(x,y,z+8,angle):
        disk(0,0,8,r,9,dark,28)
        for i in range(14):
            with local(0,0,0,i*tau/14):
                box(0,r*.96,7,1.6,1.8,7,dark)
        disk(0,0,9,r*.7,1,rubber,24)
        stroke(0,r*.2,0,r*.92,9.3,1.3,ink)


def light(x, y, w, h, title, name, rgb=AMBER, size=3.8, z=0):
    """Dark light: its legend is hard to read until it burns."""
    box(x,y,z+7,w+4,h+4,5,rubber,2.4)
    box(x,y,z+9,w,h,4,dark,1.6)
    lines = title.split('\n')
    mat = bulb(name,rgb)
    for i,line_ in enumerate(lines):
        text(x,y+((len(lines)-1)/2-i)*size*1.35,z+9.2,line_,size,mat)


def cover(x, y, mat, w=17, h=30, z=0):
    """Coloured guard folded down over a switch."""
    for u in (-1,1):
        box(x+u*(w/2-1),y,z+12,2,h,10,mat,.6)
    with local(x,y,z+13,.12,'X'):
        box(0,0,0,w,h,3,mat,1.4)
        box(0,-h/2+3,3,w*.7,4,4,mat,1)
    disk(x,y+h/2+1,z+8,3,5,nickel,12)


def key(x, y, title, mat=orange, w=17, h=14, z=0, size=3.2, name=None):
    box(x,y,z+4,w+3,h+3,3,rubber,1.6)
    box(x,y,z+9,w,h,6,mat,1.6)
    box(x,y,z+9.4,w-4,h-4,1,dark,1)
    lines = title.split('\n')
    lit = bulb(name,GREEN) if name else ink
    for i,line_ in enumerate(lines):
        text(x,y+((len(lines)-1)/2-i)*size*1.35,z+9.7,line_,size,lit)


# --- Decks, their inner sides and the curtain below ------------------------------------------
for s in (-1,1):
    a, b = sorted((s*INNER,s*OUTER))
    front = FRONT if s < 0 else 404
    with deck():
        box((a+b)/2,(front+BACK)/2,0,b-a,front-BACK,9,shell,2)
        if s > 0: # Shuts the gap under the navigation panel.
            box((a+b)/2,front+24,-4,b-a,60,6,shell,1)
        for i in range(19):
            disk(s*(INNER+5),front-14-i*52,.8,2.2,1.4,nickel,10)
        stroke(s*(INNER+.6),front,s*(INNER+.6),BACK,.3,1.2,edge)
    side = [(s*INNER,y,z) for y,z in ((front,DECK-4),(BACK,DECK-4),(BACK,-925),(front+60,-925))]
    start = len(vertices)
    vertices.extend(frame @ Vector(p) for p in side)
    face(range(start,start+4) if s < 0 else range(start+3,start-1,-1),shell)
    # The front end of the deck, down to the floor.
    start = len(vertices)
    vertices.extend(frame @ Vector(p) for p in ((a,front,DECK-4),(b,front,DECK-4),(b,front+60,-925),(a,front+60,-925)))
    face(range(start,start+4),shell)
    for i in range(9):
        for k in (0,1):
            disk_at = (s*(INNER-.4),440-i*100,DECK-60-k*170)
            rod(disk_at,(disk_at[0]-s*1.6,*disk_at[1:]),3.4,nickel,12)
    box(s*(INNER-2),100,DECK-110,5,190,90,wall,2)
    # Rails along the inner side.
    for z in (-650,-700):
        rod((s*(INNER-5),420 if s < 0 else 380,z),(s*(INNER-5),-380,z),3.6,shell,10)

# --- Right: navigation panel under the telltales -------------------------------------------------
with local(371,470,-484,radians(60),'X'):
    slab(0,-54,150,124,8,dark)
    box(0,-54,-2,166,134,14,shell,6)
    for i in range(3):
        key(-34+i*24,-6,str(i+1),w=19,name='WAYPOINT %d'%(i+1),size=5)
        key(-46+i*24,-27,str(i+1),w=19,name='FIELD %d'%(i+1),size=5)
        key(-10+i*24,-48,str(i+1),w=19,name='BEACON %d'%(i+1),size=5)
    text(-59,-6,3,'ППМ',4)
    text(-65,-27,3,'АЭР',4)
    text(-33,-48,3,'МАЯКИ',3.6)
    key(30,-27,'ВОЗ\nВРАТ',w=21,name='RETURN')
    key(55,-27,'ПОСА\nДКА',w=21,name='LANDING')
    key(58,-6,'ОБ\nНУЛ',w=17,mat=dark)
    key(60,-48,'СБ\nРОС',w=15,mat=dark)
    bat(-60,-78,ivory,1)
    text(-60,-64,3,'РСБН',3.4)
    text(-60,-94,3,'НАВИГ',3.4)
    dial(-26,-86,9,.4)
    text(-26,-70,3,'КАНАЛ НАВИГ',3)
    box(-26,-104,4,34,9,3,shroud,1)
    dial(24,-88,8,-.6)
    text(24,-72,3,'КАНАЛ ПОСАД',3)
    box(24,-104,4,26,9,3,shroud,1)
    bat(56,-84,ivory,-1)
    text(56,-68,3,'ВВОД',3.2)
    text(56,-101,3,'ГОТОВ',3.2)
# Its cheek towards the pilot's knee.
start = len(vertices)
vertices.extend(frame @ Vector(p) for p in ((290,472,-486),(290,406,-598),(290,406,-925),(290,560,-925),(290,560,-700),(290,494,-486)))
face(range(start+5,start-1,-1),shell)

# --- Right wall ------------------------------------------------------------------------------------
with upright(1,290,-508,.2):
    slab(0,0,150,128)
    words(0,54,'ОСВЕЩЕНИЕ',6)
    words(-46,40,'ПРИБОРЫ',3)
    dial(-46,22,9,.8)
    words(0,40,'ЗАЛИВ СВЕТ',3)
    dial(0,20,10.5,live='FLOOD')
    words(46,40,'ОНВ',3.4)
    dial(46,20,10.5,live='NVG')
    words(-46,-4,'ПУЛЬТЫ',3)
    dial(-46,-24,9,-.4)
    words(0,-4,'ТАБЛО',3)
    dial(0,-24,9,1.1)
    words(46,-4,'ФАРЫ АНО',3)
    bat(46,-24,ivory,1)
    words(46,-44,'10  30  100%',2.8)
with upright(1,122,-508,.2):
    # Generators and heating under a wire guard.
    slab(0,0,150,128)
    words(0,54,'ЭЛЕКТРОСИСТЕМА',4.6)
    for i,t in enumerate(('ГЕН ПОСТ','ГЕН ПЕРЕМ','ПРЕОБР','ОБОГР')):
        x = -48+i*32
        words(x,38,t,2.8)
        for v in (20,-14):
            bat(x,v,ivory,1)
        words(x,-34,('ЛЕВ','ПРАВ','ПОС','ПВД')[i],3)
    for v in (30,-24):
        rod((-64,v,2),(-64,v,30),2,nickel,8)
        rod((64,v,2),(64,v,30),2,nickel,8)
        rod((-64,v,30),(64,v,30),2.2,nickel,8)
    for u in (-64,-32,0,32,64):
        rod((u,30,30),(u,-24,30),1.8,nickel,8)
with upright(1,-60,-508,.2):
    slab(0,0,170,128,6,wall)
    for i in range(6):
        disk(-60+i%3*60,24-i//3*50,5,9,3,rim,22)
        disk(-60+i%3*60,24-i//3*50,6.4,6,2,dark,22)
# Red handle that throws off the canopy.
with upright(1,372,-424,.5,462):
    words(-4,19,'АВАРИЙНЫЙ СБРОС ФОНАРЯ',3)
    for u in (-34,34):
        box(u,0,14,10,20,16,safety,2)
    rod((-40,0,16),(40,0,16),8,red,20)
    box(0,0,25,58,13,4,red,3)
    text(0,2.6,25.4,'АВАРИЙНЫЙ',4)
    text(0,-3,25.4,'СБРОС ФОНАРЯ',3.4)

# --- Right deck --------------------------------------------------------------------------------------
with deck():
    # Engine start.
    slab(376,341,214,118)
    words(330,392,'ЗАПУСК ДВИГАТЕЛЕЙ',4.4)
    words(296,374,'ЛЕВ  ОБА  ПРАВ',3)
    bat(296,354,ivory,1)
    cover(338,354,red,18,32)
    words(338,330,'ВСУ',3.4)
    words(384,374,'ЗАПУСК',3.8)
    bat(384,352,safety,1,'START',24)
    words(384,332,'ОТКЛ',3)
    push(424,354,red,7)
    words(424,336,'СТОП',3.2)
    push(456,354,ivory,6)
    words(456,336,'ВОЗДУХ',2.8)
    for i,(t,n) in enumerate((('РЕЖИМ\n1','MODE 1'),('ВСУ\nРАБОТА','APU'))):
        light(300+i*36,304,30,14,t,n,GREEN,3.8)
    dial(384,304,8,.6)
    bat(420,304,ivory,-1)
    bat(450,304,ivory,1)
    words(436,286,'КРУ   ПОС',3)
    # Radio compass.
    slab(376,225,214,110)
    words(376,278,'АРК',5)
    dial(312,252,10,-.9)
    dial(372,252,10,.2)
    dial(432,252,10,1.2)
    words(312,234,'АЭРОДРОМ',3)
    words(372,234,'КАНАЛ',3)
    words(432,234,'ГРОМК',3)
    for i in range(6):
        push(298+i*28,206,ivory,5)
        text(298+i*28,193,3,str(i+1),3.6,rubber)
    words(376,178,'КОМПАС   АНТ   ТЛФ   ТЛГ',3)
    # Power: the bracket that puts every switch on at once, and its clear lid.
    slab(376,72,214,190)
    words(330,156,'БОРТОВЫЕ СИСТЕМЫ',4)
    words(300,136,'АККУМ\nБОРТ АЭР',3.2)
    bat(300,112,red,1,'BATT',24)
    words(300,92,'ОТКЛ',3)
    words(350,136,'ПРЕОБРАЗ\nСИСТЕМЫ',3.2)
    bat(350,112,safety,1,'POWER',24)
    words(350,92,'ОТКЛ',3)
    for i,t in enumerate(('СВЯЗЬ','РЛС','НАВИГ','СУО')):
        y = 124-i*30
        for u in (404,434):
            bat(u,y,ivory,1)
        text(462,y,3,t,3,rubber)
    for u in (392,446):
        rod((u,136,4),(u,136,24),2,safety,8)
        rod((u,24,4),(u,24,24),2,safety,8)
        rod((u,136,24),(u,24,24),2.4,safety,8)
    rod((392,136,24),(446,136,24),2.4,safety,8)
    words(300,64,'НАВИГ\nРАБОТА',3)
    bat(300,42,ivory,1)
    words(300,22,'ПОДГОТ',3)
    for i,(t,n) in enumerate((('КОНТР\nЛЕВ ВХ','INLET L'),('НАВИГ\nГОТОВ','NAV READY'),('КОНТР\nПР ВХ','INLET R'))):
        light(352,62-i*20,32,13,t,n,GREEN,3.4)
    with local(480,72,3,-1.25,'Y'):
        box(-52,0,0,104,176,1.4,clear,4)
    # Behind: breakers, blank plates.
    slab(376,-110,214,150)
    for i in range(24):
        x, y = 288+i%8*25, -64-i//8*36
        disk(x,y,5,5.6,3,rubber,14)
        disk(x,y,9,4,4,ink if i%5 else safety,14)
    slab(376,-320,214,240)

# --- Left deck ------------------------------------------------------------------------------------------
with deck():
    # Radar and weapon panel by the knee: it carries the radar's start-up switch.
    slab(-376,478,214,118,8,dark)
    words(-376,528,'ПУ-С31',4.4)
    text(-446,512,3,'РЛС ТП СНП',3.2)
    dial(-446,490,10,.4)
    text(-404,514,3,'ИЗЛУЧ',3.6)
    bat(-404,492,safety,1,'RADAR',22)
    text(-404,474,3,'ЭКВИВ',3.2)
    text(-352,512,3,'ППС АВТ ЗПС',3.2)
    dial(-352,490,10,-.4)
    text(-300,512,3,'∆Н КМ',3.2)
    dial(-300,490,9,.8)
    for i,t in enumerate(('ВСТР','ДОГОН','БЛ БОЙ','СНП')):
        key(-448+i*32,448,t,dark,26,13,size=3.2)
    bat(-306,448,ivory,-1)
    text(-306,433,3,'КОМП',3)
    # Emergency panel with its coloured guards.
    slab(-376,356,214,116)
    words(-376,406,'АВАРИЙНЫЕ СИСТЕМЫ',3.6)
    for i,(mat,t) in enumerate(((red,'ПОЖ ЛЕВ'),(red,'ПОЖ ПРАВ'),(safety,'НАСОС'),(safety,'РЕЗ УПР'),(red,'СЛИВ'))):
        cover(-456+i*36,378,mat)
        words(-456+i*36,356,t,2.8)
    words(-456,342,'КРАНЫ',3)
    for i in range(3):
        bat(-456+i*32,324,ivory,1)
    words(-346,342,'СТОЯН\nТОРМОЗ',3.2)
    bat(-346,320,red,1,'BRAKE',24)
    push(-306,324,red,7)
    words(-306,342,'ПАРАШЮТ',2.8)
    # Flaps: three buttons.
    slab(-306,262,74,62)
    words(-306,284,'ЗАКРЫЛКИ',3.4)
    for i,(t,n) in enumerate((('УБР','FLAPS UP'),('ВЗЛ','FLAPS HALF'),('ПОС','FLAPS DOWN'))):
        key(-328+i*22,262,t,dark,17,17,name=n)
    # Radio.
    slab(-306,150,74,150)
    words(-306,216,'Р-862',4)
    box(-306,196,5,44,15,3,shroud,1)
    screen('RADIO',-306,196,5.4,40,12)
    dial(-324,170,8,.5)
    dial(-290,170,8,-.5)
    words(-306,152,'КАНАЛ',3)
    for i,t in enumerate(('АМ','ЧМ','ПШ')):
        bat(-328+i*22,130,ivory,1)
        words(-328+i*22,112,t,2.8)
    push(-306,92,ivory,5)
    # Oxygen, with its three guards.
    slab(-376,8,214,112)
    words(-376,56,'КИСЛОРОД',4)
    for i,(mat,t) in enumerate(((blue,'100%'),(ink,'ВЕНТИЛ'),(brown,'АВАР'))):
        cover(-456+i*34,24,mat,18,34)
        words(-456+i*34,-2,t,2.8)
    disk(-316,12,10,24,10,rim,30)
    for i in range(10):
        with local(-316,12,0,i*tau/10):
            box(0,23,18,8,8,12,dark,2)
    disk(-316,12,20,20,10,dark,30)
    words(-316,-26,'ПОДАЧА',3)
    slab(-376,-160,214,200)
    for i in range(12):
        disk(-446+i%6*28,-110-i//6*36,8,8,5,rubber,20)
        disk(-446+i%6*28,-110-i//6*36,10,5.6,3,nickel,20)
    slab(-376,-350,214,170)

# --- Left wall --------------------------------------------------------------------------------------------
with upright(-1,404,-436,.45,464):
    # Handle of the canopy, brown under its stencil.
    slab(0,0,78,40,5,dark)
    text(0,-12,3,'ФОНАРЬ',6)
    rod((-28,6,4),(-28,6,22),4,nickel,12)
    rod((-28,6,22),(26,6,30),7,brown,18,8)
with upright(-1,300,-505,.2):
    slab(0,0,140,120,6,wall)
    words(-34,44,'ГЕРМОКАБИНА',3.4)
    disk(-34,8,6,26,6,rim,36)
    disk(-34,8,7,22,3,glass,36)
    for i in range(16):
        with local(-34,8,7.4,2.2-i*.29):
            stroke(0,21,0,17,0,.9,ink)
    with local(-34,8,7.8,-1.2):
        stroke(0,-4,0,17,0,1.3,ink)
    words(36,44,'СБРОС ПОДВЕСОК',3)
    cover(36,14,red,22,36)
    words(36,-14,'ТАКТ СБРОС',3)
with upright(-1,130,-505,.2):
    slab(0,0,170,120,6,wall)
    words(0,46,'ШТЕПСЕЛЬНЫЕ РАЗЪЁМЫ',3)
    for i in range(3):
        disk(-50+i*50,0,8,15,7,rim,28)
        disk(-50+i*50,0,9,11,4,dark,28)
# Vent pipes along both walls.
for s in (-1,1):
    rod((s*470,30,-420),(s*470,-330,-420),10,wall,18)
    for i in range(8):
        rod((s*460.4,0-i*42,-420),(s*459,0-i*42,-420),2.2,shroud,10)

# --- Quadrant: two rails that carry the throttles, and their housing ----------------------------------------
with deck():
    box(-418,190,6,136,250,10,shell,4)
    for x in (-470,-372):
        rod((x,316,18),(x,62,18),6.5,nickel,18)
        for y in (316,62):
            box(x,y,26,20,16,24,shell,3)
    for x0,x1,h,mat in ((-456,-440,30,rail),(-404,-386,30,rail)):
        profile = [(190+112*cos(tau/2*i/24),6+h*sin(tau/2*i/24)) for i in range(25)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    for y,t in ((298,'ФОРСАЖ'),(236,'МАКС'),(110,'МГ'),(78,'СТОП')):
        words(-352,y,t,3.4,6)

# --- Floor ------------------------------------------------------------------------------------------------------
box(0,690,-905,170,420,10,shell,2)
for s in (-1,1):
    box(s*176,560,-908,172,680,4,floor,2)
    for i in range(5):
        for x in (100,250):
            disk(s*x,280+i*130,-906,4.6,2,rubber,12)
            disk(s*x,280+i*130,-904.6,2.4,2,rim,8)


def throttles():
    """Two cylinders side by side with rubber sleeves and their thumb switches."""
    for name,x in (('L',-440),('R',-400)):
        with part('Throttle '+name,x,190,DECK-6):
            box(0,0,84,8,24,84,rail,2)
            loft([oval(0,y,z,a,b,30,.7) for z,y,a,b in ((74,2,12,22),(80,2,17.6,33),(94,3,19,40),(112,2,19,41),(126,-3,18,34),(134,-8,13,23),(137,-10,7,12))],grip)
            for z in (88,96,104,112):
                loft([oval(0,2.4,z+d,19.8,41,30,.7) for d in (0,2.4)],rubber)
            box(0,43,102,16,8,22,nickel,2)
            if name == 'R':
                with local(18,0,108,tau/4,'Y'):
                    disk(-8,14,6,7,6,rim,20)
                    loft([oval(-8,14,z,r,r,20) for z,r in ((6,5),(11,6),(13,4))],ivory)
                    disk(8,4,5,6,5,red,20)
                    box(-2,-16,6,14,9,6,rubber,2)
            else:
                with local(0,-30,120,.8,'X'):
                    disk(0,0,8,8,8,rim,22)
                    loft([oval(0,0,z,r,r,20) for z,r in ((8,6),(13,7),(15,4))],safety)


def stick():
    """The tall black grip: a broad head with a ringed hat, coloured buttons and the brake lever."""
    with local(0,440,-905):
        loft([oval(0,0,z,a,b,36,.8) for z,a,b in ((-4,90,112),(8,88,110),(14,74,94),(22,78,98),(30,64,82),(38,67,85),(46,54,70),(54,57,73),(62,44,56),(72,42,52))],rubber)
        loft([oval(0,0,z,r,r,28) for z,r in ((66,42),(78,44),(88,42),(96,34))],shell)
        with part('Stick',0,0,40), local(0,0,-40):
            loft([oval(0,y,z,r,r,24) for z,r,y in ((80,30,0),(118,28,0),(150,27,3))],shell)
            loft([oval(x,y,z,a,b,32,.78) for z,x,y,a,b in
                ((146,0,3,30,32),(170,0,4,30,32),(196,1,6,29,31),(216,2,7,30,30),(228,2,8,25,26),(250,2,9,21,24),(300,1,11,20,24),(340,0,14,22,26),(362,-2,17,27,30),(382,-4,19,37,34),(404,-5,21,43,36),(424,-6,24,45,34),(440,-6,29,43,29),(450,-6,33,35,20),(454,-6,35,20,10))],grip)
            # Lever of the wheel brakes, trigger, and the rest for the little finger.
            path = [(-32,14,206),(-43,8,250),(-48,8,296),(-45,14,344)]
            for p,q in zip(path,path[1:]):
                rod(p,q,5.2,rail,12)
            rod((-32,14,206),(-20,10,200),4,nickel,10)
            rod((6,38,374),(8,52,350),8,rubber,16)
            box(2,-26,228,52,16,9,grip,3)
            with local(-6,1,408,1.12,'X'):
                loft([oval(0,0,z,a,b,34,.66) for z,a,b in ((-16,46,40),(0,47,41),(8,43,37))],grip)
                # Orange button in its pale collar, green button, ringed hat with a yellow tip.
                disk(-25,10,13,12.6,7,rubber,26)
                disk(-25,10,15,11,4,ink,26)
                loft([oval(-25,10,z,q,q,24) for z,q in ((14,7.6),(20,7.6),(22.4,5))],orange)
                disk(28,20,13,11,7,rubber,26)
                loft([oval(28,20,z,q,q,24) for z,q in ((12,8),(18,8),(21,5))],paint('Green button','2f8f7a',.05,.35))
                disk(6,14,13,15,7,rubber,30)
                for i in range(7):
                    disk(6,14,14.4+i*1.8,13.4-i*1.6,1.7,grip if i%2 else rail,30)
                loft([oval(6,14,z,q,q,18) for z,q in ((26,4),(31,5),(34,3.4))],safety)
                # Large trim hat at the lower left and a white button at the lower right.
                disk(-20,-20,13,17,8,rubber,32)
                for i in range(6):
                    disk(-20,-20,14.4+i*1.3,14.6-i*2,1.4,rail if i%2 else grip,30)
                box(22,-16,13,22,30,8,rubber,4)
                loft([oval(22,-13,z,q,q,22) for z,q in ((12,7.4),(20,7.4),(23,5))],ink)
                text(22,-27,13.4,'СБРОС',3.6)
                text(-4,35,8.4,'ТРИММЕР',3)
                text(-25,27,8.4,'ОТКЛ РЕЖ',2.6)


throttles()
stick()

# Hose of the oxygen mask, from the left console to the pilot.
curve = [(-300,-40,DECK+10),(-284,30,DECK+44),(-258,70,DECK+52),(-226,70,DECK+28),(-196,40,DECK+2)]
for p,q in zip(curve,curve[1:]):
    for i in range(7):
        a, b, c = (Vector(p).lerp(Vector(q),k/7) for k in (i,i+.6,i+1))
        rod(a,b,12,rubber,16)
        rod(b,c,10,rim,16)

build('Fulcrum side consoles', str(Path(__file__).with_suffix('.glb')), 'Fulcrum')

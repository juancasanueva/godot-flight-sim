"""Su-35S side consoles: the sloping boards beside the knees, the decks behind them, floor
struts, throttles and stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *

for coat,rgb in [(shell,'426f7f'),(rail,'2a2e31'),(rim,'5b6468'),(plate,'447383'),(ivory,'d8d6c8'),(grip,'22262a'),(red,'b01a20'),(nickel,'b9b6ac'),(safety,'e8a52c')]:
    recolor(coat,rgb)
dark = paint('Black enamel', '16181a', .06, .5)
floor = paint('Floor', '4a5128', .06, .75)
edge = paint('Machined edges', '9fb6be', .2, .5)
violet = paint('Switch collar', '5d2f3a', .2, .5)
sky = paint('Blue caps', '7fc3e6', .05, .5)
shroud = paint('Shroud', '08090a', .02, .95, .02)
curtain = paint('Canvas seal', '17191b', .0, .95)
AMBER, GREEN, RED = 'ee9a2a', '49d95c', 'e0402c'

FAR, HIGH, SLOPE = 600, -470, radians(40) # Front edge of the boards, and how they fall aft.
LONG = 178
INNER, OUTER = 273, 490
DECK = -590
BACK = -460


@contextmanager
def board(s):
    """The board beside a knee: x is absolute, y runs aft from its front edge as negative."""
    with local(0,FAR,HIGH,SLOPE,'X'):
        yield


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


def bulb(name, rgb):
    return paint('Lamp '+name, rgb, .05, .5)


def slab(x, y, w, h, r=4, mat=plate):
    """Enamel plate with a worn edge and a screw in each corner."""
    box(x,y,2.6,w,h,4,mat,r)
    a, b = w/2, h/2
    path = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    for p,q in zip(path,path[1:]+path[:1]):
        stroke(x+p[0],y+p[1],x+q[0],y+q[1],2.8,.5,edge)
    if w > 40 and h > 24:
        for u in (-1,1):
            for v in (-1,1):
                bolt(x+u*(a-5),y+v*(b-5),2.6)


def bolt(x, y, z, r=2.6):
    disk(x,y,z+.3,r*1.2,1,rubber,10)
    disk(x,y,z+.9,r,1,rim,12)
    with local(x,y,z+1,(x+y)*.46):
        stroke(-r*.7,0,r*.7,0,0,.7,rubber)


def words(x, y, title, size=3.6, z=3):
    """Lines of an engraved legend."""
    lines = title.split('\n')
    for i,line_ in enumerate(lines):
        text(x,y+((len(lines)-1)/2-i)*size*1.45,z,line_,size)


def column(x, y, title, size=3.4):
    words(x,y,'\n'.join(title),size)


def bat(x, y, tip=safety, lean=1, live=None, high=18):
    """Switch in a round collar, its white end capped with a colour."""
    disk(x,y,4.4,7,2,rubber,20)
    disk(x,y,5,5.8,2,nickel,20)
    disk(x,y,5.6,4.4,2,violet,16)
    def lever_():
        rod((0,0,0),(0,0,high-6),2,nickel,10,2.2)
        rod((0,0,high-6),(0,0,high),3.2,ivory,14,3.8)
        rod((0,0,high),(0,0,high+4),4,tip,14,3.4)
    if live:
        with part('Switch '+live,x,y,5):
            lever_()
    else:
        with local(x,y,5,-lean*.36,'X'):
            lever_()


def push(x, y, mat=ivory, r=5):
    disk(x,y,4.6,r+2.4,2,rubber,22)
    disk(x,y,5.4,r+1.2,2,rim,22)
    disk(x,y,9,r,5,mat,22)


def dial(x, y, r=9, angle=0, live=None, arc=True):
    """Black knob with a white line, and the white arc of its travel."""
    if arc:
        for i in range(12):
            a, b = 2.2-i*.366, 2.2-(i+1)*.366
            stroke(x-sin(a)*(r+4),y+cos(a)*(r+4),x-sin(b)*(r+4),y+cos(b)*(r+4),3,.9,ink)
    disk(x,y,5,r+1.4,3,rubber,24)
    with part('Switch '+live,x,y,8) if live else local(x,y,8,angle):
        disk(0,0,8,r,9,dark,28)
        for i in range(14):
            with local(0,0,0,i*tau/14):
                box(0,r*.96,7,1.6,1.8,7,dark)
        disk(0,0,9,r*.7,1,rubber,24)
        stroke(0,r*.2,0,r*.92,9.3,1.3,ink)


def light(x, y, w, h, title, name, rgb=AMBER, size=3.8):
    """Dark light: its legend is hard to read until it burns."""
    box(x,y,7,w+4,h+4,5,rubber,2.4)
    box(x,y,9,w,h,4,dark,1.6)
    lines = title.split('\n')
    mat = bulb(name,rgb)
    for i,line_ in enumerate(lines):
        text(x,y+((len(lines)-1)/2-i)*size*1.35,9.2,line_,size,mat)


def rocker(x, y, w, h, lean=.12):
    """Black rocker with a yellow bar in a white frame at each end."""
    box(x,y,5,w+3,h+4,3,rubber,1)
    with local(x,y,6,lean,'X'):
        box(0,0,8,w,h,8,dark,1.4)
        for s in (-1,1):
            box(0,s*h*.32,8.5,w*.84,h*.25,1,ink,.6)
            box(0,s*h*.32,8.9,w*.6,h*.18,1,safety,.4)


def star(x, y, r=3.2, turn=0):
    for k in range(3):
        a = turn+k*tau/3
        stroke(x-sin(a)*r*.1,y+cos(a)*r*.1,x-sin(a)*r,y+cos(a)*r,10.8,.8,ink)


# --- Boards beside the knees ----------------------------------------------------------------
for s in (-1,1):
    with board(s):
        a, b = sorted((s*INNER,s*OUTER))
        box((a+b)/2,-LONG/2+14,0,b-a,LONG+30,9,shell,2)
        for i in range(8):
            disk(s*(INNER+5),-8-i*22,.8,1.9,1.4,rim,10)
        stroke(s*(INNER+.6),0,s*(INNER+.6),-LONG,.3,1,edge)
    with deck():
        a, b = sorted((s*INNER,s*OUTER))
        box((a+b)/2,(465+BACK)/2,0,b-a,465-BACK,9,shell,2)
        for i in range(17):
            disk(s*(INNER+5),440-i*52,.8,1.9,1.4,rim,10)
        stroke(s*(INNER+.6),460,s*(INNER+.6),BACK,.3,1,edge)
    # Side of the console down to the floor, and the black curtain that hangs from it.
    side = [(s*INNER,y,z) for y,z in ((620,HIGH+10),(462,DECK-4),(BACK,DECK-4),(BACK,-925),(620,-925))]
    start = len(vertices)
    vertices.extend(frame @ Vector(p) for p in side)
    face(range(start,start+5) if s < 0 else range(start+4,start-1,-1),shell)
    folds = []
    for i in range(41):
        y = 600-i*9.5
        top = min(HIGH-8,HIGH-8-(FAR-y)*.84)
        top = max(top,DECK-14)
        folds.append([(s*(INNER-3-2.2*(i%2)),y,top),(s*(INNER-6-5*(i%2)),y,-760),(s*(INNER-3-3*(i%2)),y,-915)])
    for p,q in zip(folds,folds[1:]):
        for j in range(2):
            start = len(vertices)
            vertices.extend(frame @ Vector(v) for v in (p[j],p[j+1],q[j+1],q[j]))
            face(range(start,start+4) if s > 0 else range(start+3,start-1,-1),curtain)
    rod((s*(INNER-3),602,HIGH-6),(s*(INNER-3),466,DECK-12),2.4,nickel,10)

# --- Left board -------------------------------------------------------------------------------
with board(-1):
    # Small display with its keys.
    X, Y = -343.5, -72
    box(X,Y,9,119,146,12,rail,5)
    box(X,Y,10.4,113,140,3,dark,4)
    box(X,Y+4,10.7,95,117,1,shroud,1)
    screen('SMALL',X,Y+4,11,90,112)
    for i in range(6):
        for u,v,turn in ((X-41+i*16.4,Y+66.4,tau/2),):
            box(u,v,11,10,8,3,shroud,1); box(u,v,12,8.6,6.6,3,dark,1)
            with local(0,0,1.4):
                star(u,v,2.5,turn)
        for side in (-1,1):
            u, v = X+side*52.4, Y+50-i*18.2
            box(u,v,11,8,10,3,shroud,1); box(u,v,12,6.6,8.6,3,dark,1)
            with local(0,0,1.4):
                star(u,v,2.5,side*tau/4)
    for i in range(4):
        u, v = X-10+i*17, Y-63
        box(u,v,11,10,8,3,shroud,1); box(u,v,12,8.6,6.6,3,dark,1)
        with local(0,0,1.4):
            star(u,v,2.5)
    disk(X-40,Y-62,20,7,10,rubber,24)
    for i in range(16):
        with local(X-40,Y-62,0,i*tau/16):
            box(0,6.8,19,1.4,1.6,8,rim)
    for u in (-54,54):
        for v in (-67,67):
            bolt(X+u,Y+v,10.4,2)
    light(-425,-52,28,13,'СОЛС\nВКЛ','LASER',GREEN,3.6)

    # Emergency extension of the gear, under its clear guard.
    slab(-441,-102,90,74)
    words(-452,-71,'АВАР\nВЫПУСК ШАССИ',3.8)
    box(-459,-96,4,34,32,4,dark,3)
    box(-459,-96,8,24,22,6,red,2)
    disk(-459,-96,14,7,6,red,20)
    for u,v,w,h in ((-459,-80.6,34,2),(-459,-111.4,34,2),(-475.6,-96,2,32),(-442.4,-96,2,32)):
        box(u,v,19,w,h,16,ivory,.6)
    words(-416,-76,'ОТКЛ',3.4)
    words(-416,-92,'ВЫПУСК\nСТВОРОК',3.2)
    words(-416,-110,'ВЫПУСК\nОПОР',3.2)
    for v in (-84,-102):
        stroke(-436,v+4,-436,v-3,3,.9,ink)
        stroke(-436,v-3,-438,v,3,.9,ink)
        stroke(-436,v-3,-434,v,3,.9,ink)
    words(-466,-126,'РЕЗЕРВ\nПОДСИСТЕМА',3.0)
    words(-425,-126,'РЕЖИМ\nАВТОТОРМОЗ',3.0)
    rocker(-466,-154,14,28)
    dial(-430,-152,8,.5)
    for a,w in ((1.2,'ОТКЛ'),(.3,'СЛАБ'),(-.6,'НОРМ'),(-1.4,'МАКС')):
        text(-430-sin(a)*19,-152+cos(a)*15,3,w,2.6)
    # Red lever of the emergency brake at the inboard edge.
    rod((-279,-120,8),(-279,-150,30),4,rim,14)
    path = [(-279,-150,30),(-277,-138,52),(-276,-128,72),(-279,-122,86)]
    for p,q,r1,r2 in zip(path,path[1:],(6,7.6,7),(7.6,7,5)):
        rod(p,q,r1,red,16,r2)

# --- Left deck ----------------------------------------------------------------------------------
with deck():
    # Strip beside the seat.
    slab(-316,410,72,84)
    words(-316,440,'УПРАВЛЕНИЕ\nКОЛЕСОМ',3.4)
    box(-316,416,4,18,26,3,dark,2)
    bat(-316,416,safety,1)
    text(-316,393,3,'СТОЯН ТОРМОЗ',3)
    text(-316,374,3,'ВКЛ',3)
    slab(-316,312,72,104)
    words(-316,350,'ПРОТИВООБЛЕДЕН',3.4)
    stroke(-346,344,-286,344,3,.7,ink)
    box(-316,324,4,34,30,3,dark,2)
    box(-316,324,8,22,20,5,bulb('ANTI ICE',GREEN),2)
    column(-342,324,'АВТ',3.2)
    column(-290,324,'РУЧ',3.2)
    stroke(-346,302,-286,302,3,.7,ink)
    words(-316,294,'РЕЖИМ ДВИГАТЕЛЯ',3.4)
    bat(-330,276,safety,1)
    text(-330,290-2,3,'БОЕВ',2.6)
    text(-330,264,3,'УЧЕБН',2.6)
    dial(-300,276,7,-.5,arc=False)
    # Parking brake: the lever that the start-up uses.
    slab(-316,206,72,96)
    words(-316,244,'СТОЯНОЧНЫЙ\nТОРМОЗ',3.6)
    bat(-316,212,red,1,'BRAKE',24)
    text(-316,227,3,'ЗАТОРМ',3)
    text(-316,195,3,'РАСТОРМ',3)
    for i,(t,mat) in enumerate((('СВЯЗЬ',ivory),('СПО',sky),('АРК',ivory))):
        push(-338+i*22,176,mat,4)
        text(-338+i*22,164,3,t,2.6)
    # Quadrant of the throttles: a ribbed drum between two cheeks.
    for x0,x1,h,reach,mat in ((-484,-362,24,128,rail),(-478,-452,27,124,shell),(-430,-404,27,124,shell),(-386,-368,27,124,shell)):
        profile = [(330+reach*cos(tau/2*i/24),2+h*sin(tau/2*i/24)) for i in range(25)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    for y,t in ((412,'ФОРСАЖ'),(330,'МАКС'),(262,'МГ')):
        k = (y-330)/128
        with local(-376,y,2+28*(1-k*k)**.5,-.2*k,'X'):
            text(0,0,.6,t[:4],3.4)
    slab(-424,146,130,64)
    words(-424,170,'РУД',4)
    for i,t in enumerate(('ЛЕВ ДВИГ','ПРАВ ДВИГ','АВТОМАТ')):
        bat(-464+i*40,144,safety,(1,1,-1)[i])
        text(-464+i*40,126,3,t,2.8)
    # Behind: oxygen, plugs and blank plates.
    slab(-381,56,206,104)
    words(-420,96,'КИСЛОРОД',4)
    disk(-440,56,6,22,4,rim,36)
    disk(-440,56,7,19,3,glass,36)
    for i in range(16):
        with local(-440,56,7.4,2.2-i*.29):
            stroke(0,18,0,15,0,.8,ink)
    with local(-440,56,7.8,-1.2):
        stroke(0,-4,0,15,0,1.2,ink)
    for i,t in enumerate(('100%','СМЕСЬ','АВАР')):
        bat(-390+i*34,58,(safety,ivory,red)[i],1)
        text(-390+i*34,40,3,t,3)
    slab(-381,-70,206,130)
    slab(-381,-230,206,170)
    for i in range(12):
        disk(-440+i%6*22,-40-i//6*28,8,7,5,rubber,20)
        disk(-440+i%6*22,-40-i//6*28,10,5,3,nickel,20)

# --- Right board ------------------------------------------------------------------------------
with board(1):
    slab(303,-13,58,36)
    words(303,-12,'СЛИВ\nТОПЛИВА',4.2)
    rocker(300,-48,12,30)
    for x,y,t,name,rgb in ((345,-7,'ЛЕВ\nГЕНЕР','L GEN',AMBER),(381,-7,'ОТКАЗ\nКСУ','CONTROL LAW',AMBER),(345,-27,'ПРАВ\nГЕНЕР','R GEN',AMBER),(381,-27,'РЕЗЕРВ\nСДУ','STANDBY LAW',AMBER),(345,-47,'ТОПЛ\n1500','FUEL LOW',RED)):
        light(x,y,30,14,t,name,rgb,3.8)
    # Accelerators of the inertial start.
    slab(357,-94,158,40)
    slab(374,-94,114,33,3)
    box(301,-94,16,12,28,14,red,2)
    box(301,-104,21,12,8,18,red,2)
    column(327,-94,'УСКОР',3)
    stroke(332,-80,332,-108,3,.8,ink)
    for x,up,low in ((348,'АКТИВ','ПАССИВ'),(372,'СТОП',''),(400,'РУЧН','АВТ')):
        text(x,-81,3,up,3)
        text(x,-107.6,3,low,3)
    bat(348,-94,nickel,-1,high=14)
    push(372,-94,ivory,4.4)
    bat(400,-94,safety,-1,high=14)
    text(418,-94,3,'П/АВТ',2.8)
    # Radio.
    box(356,-142,8,156,46,9,dark,3)
    box(342,-130,8.6,60,18,1,shroud,1)
    screen('RADIO',342,-130,9,54,14)
    for x,y,t in ((292,-131,'КОМП'),(392,-131,'ТЛГ'),(294,-153,'ЗАП'),(316,-153,''),(338,-153,'ЧАСТОТА'),(360,-153,''),(384,-153,'КОНТР')):
        for i in range(20):
            a, b = i*tau/20, (i+1)*tau/20
            stroke(x+6.6*cos(a),y+6.6*sin(a),x+6.6*cos(b),y+6.6*sin(b),8.4,.9,ink)
        disk(x,y,13,4,6,nickel if y > -140 or 300 < x < 370 else ivory,16)
        text(x,y+(10 if y > -140 else -9.6),8.4,t,2.6)
    dial_at = (416,-142)
    disk(*dial_at,16,9,9,rubber,24)
    box(*dial_at,21,4,16,6,rim,1)
    for i in range(20):
        a = i*tau/20
        text(dial_at[0]-sin(a)*15,dial_at[1]+cos(a)*15,8.4,str(20-i),2.4)
    # Strip at the wall: inertial platforms and the red handle that throws off the canopy.
    slab(464,-100,46,146)
    words(464,-36,'ОСОБЫЙ\nПЕРИОД',3)
    box(456,-52,10,14,20,8,dark,2)
    text(456,-88,3,'КВИТ',3.2)
    push(456,-100,ivory,4)
    words(464,-132,'БИНС 1',3.2)
    bat(460,-148,ivory,0)
    words(464,-164,'БИНС 2',3.2)
    column(481,-148,'АВТ',2.8)
    curve = [(470,-26,24),(468,-60,40),(468,-96,42),(472,-130,24)]
    for p,q in zip(curve,curve[1:]):
        rod(p,q,1,red,6)
    rows = []
    for x,y,z in curve:
        rows.append([(x+u,y,z+v) for u,v in ((-9,-6),(9,-6),(9,6),(-9,6))])
    loft(rows[::-1],red,False)
    box(470,-28,24,16,12,22,rim,2)
    for k,c in enumerate('СБРОСФОНАРЯ'):
        y = -38-k*7.4-(4 if k > 4 else 0)
        for (_,y0,z0),(_,y1,z1) in zip(curve,curve[1:]):
            if y1 <= y <= y0:
                z, tilt = z0+(z1-z0)*(y-y0)/(y1-y0)+6.6, atan2(z1-z0,y1-y0)
        with local(469,y,z,(tilt+tau/2+tau/4)%tau-tau/4,'X'), local(0,0,0,-tau/4):
            box(0,0,.2,8.4 if k != 4 else 11,13,.6,ink)
            text(0,0,.5,c,7,rubber)

# --- Right deck ---------------------------------------------------------------------------------
with deck():
    slab(381,424,206,62)
    stroke(328,450,328,398,3,.8,ink)
    words(302,446,'ЗАХВАТ\nСВОЙ',3.6)
    bat(302,422,safety,1)
    text(302,403,3,'ЧУЖОЙ',3.2)
    text(392,450,3,'КРЭП',4.6)
    text(360,440,3,'СПО ЗВУК',3.2)
    dial(360,419,9,.7)
    words(430,438,'ИЗЛУЧЕНИЕ\nРАЗРЕШЕНО',3.4)
    bat(430,418,safety,1)
    text(430,400,3,'ЗАПРЕЩЕНО',3.2)
    # Lights of the cockpit.
    slab(381,332,206,112)
    text(370,382,3,'ОСВЕЩЕНИЕ',6)
    for x,t in ((300,'ЛЕВ БОРТ'),(338,'ДОСКА'),(376,'ПРАВ БОРТ')):
        text(x,370,3,t,3)
        dial(x,352,8,.9)
    dial(440,346,13,-.6)
    text(440,368,3,'ПРИЕМНИК',3)
    text(304,328,3,'ЗАЛИВ СВЕТ',3)
    dial(304,306,9.5,live='FLOOD')
    text(346,328,3,'ОНВ',3.2)
    dial(346,306,9.5,live='NVG')
    text(334,287,3,'ДЕНЬ   НОЧЬ',2.6)
    text(390,328,3,'ТАБЛО',3)
    push(390,308,nickel,5)
    text(390,292,3,'ДЕНЬ',2.8)
    text(436,318,3,'КОНТР ЛАМП',3)
    push(436,302,ivory,6)
    # Power and engines.
    box(306,214,14,40,46,14,dark,4)
    box(306,214,18,28,34,5,rubber,3)
    text(306,244,3,'КОВ',3.6)
    slab(408,212,150,116)
    text(396,262,3,'ГЕН ТОКА   ПРЕОБР',3)
    for i,t in enumerate(('ЛЕВ','ПРАВ','1','2')):
        text(350+i*26,254,3,t,2.8)
        bat(350+i*26,240,sky,1,'POWER' if i == 2 else None,15)
    text(464,254,3,'АККУМ',3)
    bat(464,240,red,1,'BATT',20)
    stroke(338,226,478,226,3,.7,ink)
    text(384,219,3,'ЗАПУСК ДВИГАТЕЛЕЙ',3.4)
    bat(362,198,sky,1,'START',22)
    text(362,181,3,'ОТКЛ',2.8)
    text(338+44,205,3,'ВКЛ',2.8)
    for i,t in enumerate(('ЛЕВ','ПРАВ')):
        push(408+i*28,198,sky,5)
        text(408+i*28,185,3,t,2.8)
    text(462,210,3,'ПРОКРУТ',2.8)
    bat(462,194,ivory,-1,high=15)
    words(306,176,'СТОП',3.4)
    box(306,164,8,30,14,6,dark,3)
    # Course selector with its own figures.
    box(381,118,8,206,58,10,dark,3)
    text(352,140,8.5,'АЗИМУТ',4)
    text(326,130,8.5,'ОТ',3.4)
    text(378,130,8.5,'НА',3.4)
    box(352,112,8.8,86,26,1,shroud,1)
    screen('AZIMUTH',352,112,9.2,80,22)
    with local(0,0,5):
        dial(430,118,11,.3)
    text(458,136,8.5,'КАНАЛ',3)
    for y in (106,126):
        with local(0,0,5):
            push(464,y,ivory,4)
    # Behind: breakers under their lid, map case.
    slab(381,24,206,116)
    for i in range(24):
        x, y = 296+i%8*24, 58-i//8*30
        disk(x,y,5,5.4,3,rubber,14)
        disk(x,y,9,3.8,4,ink if i%5 else safety,14)
        text(x,y-11,3,('НАВ','РСБН','СУО','СПО','РЛС','ОЛС','СВЗ','КИС')[i%8],2.6)
    slab(381,-130,206,170)
    box(381,-130,30,150,130,28,rubber,8)
    slab(381,-320,206,190)

# --- Floor -----------------------------------------------------------------------------------------
box(0,690,-905,166,420,10,shell,2)
for s in (-1,1):
    box(s*178,560,-908,176,680,4,floor,2)
    for i in range(5):
        for x in (100,256):
            disk(s*x,280+i*130,-906,4.6,2,rubber,12)
            disk(s*x,280+i*130,-904.6,2.4,2,rim,8)


def throttles():
    """Two broad black grips with their thumb switches."""
    for name,x in (('L',-441),('R',-395)):
        with part('Throttle '+name,x,330,DECK-6):
            box(0,0,84,7,26,84,rail,2)
            loft([oval(0,y,z,a,b,30,.64) for z,y,a,b in ((74,2,13,24),(80,2,18,34),(94,3,20,42),(114,2,20.5,42),(128,-3,19,35),(136,-8,14,24),(139,-10,8,13))],grip)
            loft([oval(0,y,z,a,b,30,.64) for z,y,a,b in ((103,2.4,21,43),(105,2.4,21,43))],rubber)
            box(0,44,104,18,8,26,nickel,2)
            if name == 'R':
                with local(19,0,108,tau/4,'Y'):
                    disk(-10,14,6,7,6,rim,20)
                    loft([oval(-10,14,z,r,r,20) for z,r in ((6,5),(11,6),(13,4))],ivory)
                    disk(8,6,5,6,5,red,20)
                    box(-4,-14,6,14,9,6,rubber,2)
            else:
                with local(0,-30,122,.8,'X'):
                    disk(0,0,8,8,8,rim,22)
                    loft([oval(0,0,z,r,r,20) for z,r in ((8,6),(13,7),(15,4))],rubber)


def stick():
    """The tall black grip: a broad head with its hats and coloured buttons, and the brake lever."""
    with local(0,440,-905):
        loft([oval(0,0,z,a,b,36,.8) for z,a,b in ((-4,96,120),(8,94,118),(14,80,102),(22,84,106),(30,70,90),(38,73,93),(46,59,76),(54,62,79),(62,48,60),(72,46,56))],rubber)
        loft([oval(0,0,z,r,r,28) for z,r in ((66,46),(78,48),(88,46),(96,38))],shell)
        with part('Stick',0,0,40), local(0,0,-40):
            loft([oval(0,y,z,r,r,24) for z,r,y in ((80,34,0),(118,32,0),(150,30,3))],shell)
            loft([oval(x,y,z,a,b,32,.74) for z,x,y,a,b in
                ((146,0,3,33,35),(170,0,4,33,35),(196,1,6,32,34),(216,2,7,33,33),(228,2,8,27,28),(250,2,9,22,25),(300,1,11,21,25),(340,0,14,22,26),(362,-2,17,28,30),(382,-5,19,38,33),(404,-7,22,45,34),(424,-8,26,46,31),(438,-8,31,42,25),(446,-8,34,32,16),(449,-8,35,18,8))],grip)
            # Lever of the wheel brakes along the front, trigger, and the rest for the little finger.
            path = [(-34,14,206),(-44,8,250),(-48,8,296),(-44,14,340)]
            for p,q in zip(path,path[1:]):
                rod(p,q,5.4,rail,12)
            rod((-34,14,206),(-20,10,200),4,nickel,10)
            rod((6,36,372),(8,50,350),8,rubber,16)
            box(2,-26,228,54,16,9,grip,3)
            # Head: it faces the pilot, leaning back.
            with local(-8,2,406,1.12,'X'):
                loft([oval(0,0,z,a,b,34,.6) for z,a,b in ((-16,46,36),(0,47,37),(8,43,33))],grip)
                # Red button at the upper left, grey one at the upper right.
                for x,y,mat,r in ((-24,18,red,9),(27,20,ivory,9)):
                    disk(x,y,13,r+3.4,8,rubber,24)
                    disk(x,y,15,r+1.4,4,rim,24)
                    loft([oval(x,y,z,q,q,24) for z,q in ((13,r),(21,r),(23.4,r*.7))],mat)
                # Trim hat in the middle and the large one at the lower left.
                disk(3,8,12,14,6,rubber,30)
                for i in range(6):
                    disk(3,8,13.4+i*1.3,12.4-i*1.7,1.4,grip if i%2 else rail,30)
                disk(-20,-18,14,17,8,rubber,32)
                for i in range(6):
                    disk(-20,-18,15+i*1.1,14.6-i*2,1.2,rail if i%2 else grip,30)
                disk(-20,-18,24,2.6,5,nickel,14)
                # Rocker at the lower right.
                box(26,-10,13,16,24,8,rubber,4)
                for i in range(6):
                    box(26,-19+i*3.7,15.4,12,1.6,3,rail)
                text(-24,33.5,8.4,'ОТКЛ САУ',3)
                text(4,27,8.4,'РЕЖИМ КПО',2.6)
                text(28,3.4,8.4,'МАРКЕР',2.4)
            # White button on the shaft, with its legends.
            with local(-6,-14,316,1.45,'X'):
                disk(0,0,8,8,7,rubber,20)
                loft([oval(0,0,z,r,r,20) for z,r in ((8,6.6),(15,6.6),(17,4))],ivory)
                text(6,26,7,'ГАШЕТКА СУ',2.8)


throttles()
stick()

# Hose of the oxygen mask, from the left console to the pilot.
curve = [(-300,40,DECK+10),(-288,90,DECK+46),(-262,120,DECK+58),(-226,110,DECK+34),(-196,70,DECK+4)]
for p,q in zip(curve,curve[1:]):
    for i in range(7):
        a, b, c = (Vector(p).lerp(Vector(q),k/7) for k in (i,i+.6,i+1))
        rod(a,b,13,rubber,16)
        rod(b,c,11,rim,16)

build('Flanker side consoles', str(Path(__file__).with_suffix('.glb')), 'Flanker')

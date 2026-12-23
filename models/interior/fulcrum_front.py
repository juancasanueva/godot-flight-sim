"""MiG-29 front panel: grey dash with round dials, weapon panel, head-up display between its
posts, the repeater screen, the column of telltales and the pedestal.

Run from repo root in Blender. The dash is drawn flat, 670 mm ahead of the eye, and then
leans back about its top; live faces keep their own frames. The printed scales are the ones
of fulcrum.gd.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_kit import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'34755f'),(rim,'46494a'),(panel,'333536'),(hood,'2f3132'),(key,'b9bab2'),(black,'282a2b'),(boot,'26282a'),(face,'1f2122'),(alloy,'b9b7ac'),(yellow,'e8b02c'),(caution,'b3261d')]:
    recolor(coat,rgb)
shell = paint('Cockpit enamel', '34755f', .11, .08, .6)
grey = paint('Phosphate', '8b918e', .11, .3, .45)
pale = paint('Knobs', 'd8d6c8', .16, .1, .5)
shroud = paint('Shroud', '08090a', .02, .0, .95)
guard = paint('Guards', 'b4241c', .16, .1, .5)
orange = paint('Orange guard', 'd8641c', .16, .1, .5)
worn = paint('Machined edges', 'a5aaa3', .10, .4, .45)
engraved = paint('Engraving', '93a79b', .10, .0, .6)
pad = paint('Padding', '2d2e2f', .05, .0, .62)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
hide = paint('Leather', '4a4038', .05, .0, .85)
lace = paint('Lacing', '8c7d66', .05, .0, .85)
blue = paint('Safe band', '3f7fa6', .2, .0, .6)
wall = paint('Inner wall', '2c6450', .08, .05, .7)
GREEN, AMBER, RED = '3fae5e', 'ee9a2a', 'e0402c'
PANEL, HINGE, LEAN = 670, 113, radians(9.6)


def spot(u, v, z=PANEL):
    """Place on the flat dash of a pixel of the reference picture."""
    k = (z+10)/816
    return (u-1000)*k, 75+(v-560)*k


def ray(u, v, z):
    """The same for parts that stand upright ahead of the eye."""
    a, b = (u-1000)/816, (v-560)/816
    t = z/(cos(LEAN)-b*sin(LEAN))
    return a*t, t*(sin(LEAN)+b*cos(LEAN)), z


@contextmanager
def nearer(k):
    """Shrink what the block draws towards the eye, so that it looks the same from there."""
    first, parts = len(verts), len(moving)
    yield
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (a*k,HINGE+(b-HINGE)*k,(d+10)*k-10)
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        x, y, z = pivot.translation
        there = pivot.copy()
        there.translation = (x*k,(y+.010)*k-.010,-HINGE*.001+(z+HINGE*.001)*k)
        moving[i] = (name, there, start, end)


def cross(x, y, z, r=2.8):
    """Pale slotted screw."""
    disc(x,y,z-.3,r*1.18,boot)
    rod((x,y,z-1.9),(x,y,z),r*.86,alloy,16,r*1.04)
    box(x,y,z-2,r*1.5,r*.26,.2,boot,angle=x*7+y*13)


def edges(x, y, z, a, b, r=2.4):
    for i in (-a,a):
        for j in (-b,b):
            cross(x+i,y+j,z,r)


def sheet(points, z, deep=10, color=frame):
    """Flat panel of any outline."""
    plate(points,z,deep,color)


def border(points, z, color=engraved, w=1.1, closed=True):
    for (x,y),(a,b) in zip(points,points[1:]+points[:1] if closed else points[1:]):
        line(x,y,a,b,z,color,w)


def plaque(x, y, z, word, w, h, size, color=black):
    """Black name plate riveted on the enamel."""
    box(x,y,z-1,w,h,2,color,1.2)
    label(x,y,z-1,word,size,white)


def bat(x, y, z, way=1, live=None, long=20, side=0, tip=pale):
    """Bat switch with a pale handle in a steel nut."""
    disc(x,y,z-1,6.6,boot)
    rod((x,y,z-4),(x,y,z),5.2,alloy,6,5.6)
    first = len(faces)
    d, e = (0,0) if live else (-6*way,6*side)
    rod((x+e*.75,y+d*.75,z-long+4),(x,y,z-3),2.2,grey,12,1.9)
    rod((x+e*1.4,y+d*1.4,z-long-8),(x+e*.75,y+d*.75,z-long+4),4,tip,16,2.6)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def ribbed(x, y, z, r, long, n=20, name=None, angle=0, color=panel):
    """Knob with a deeply milled edge and a white mark."""
    disc(x,y,z-2,r+1.4,boot,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.84,color,24,r*.84)
    for i in range(n):
        a = tau*i/n
        box(x+r*.88*cos(a),y+r*.88*sin(a),z-long+1.4,r*.26,1.6,long-3,rim,angle=a)
    rod((x,y,z-long-1.4),(x,y,z-long),r*.64,boot,24,r*.74)
    u, v = sin(angle), -cos(angle)
    line(x+u*r*.1,y+v*r*.1,x+u*r*.62,y+v*r*.62,z-long-1.7,white,1.1)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def push(x, y, z, r=6, color=pale):
    """Round push button in a steel collar."""
    ring(x,y,z-2,r+1.8,1.8,alloy,3,24)
    rod((x,y,z-5),(x,y,z),r*.86,color,24,r*.9)


def table(points):
    def turn(v):
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return turn


def lathe(x, y, path, color, n=64):
    """Ring turned about an axis that points at the pilot, from (radius, depth) pairs."""
    loft([[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for r,z in path],color,True,False)


def gauge(x, y, r, z=PANEL, screws=True):
    """Round instrument: a turned bezel, the face at its bottom and a glass over the needles."""
    if screws:
        edges(x,y,z,r*.88+2,r*.88+2)
    lathe(x,y,[(r+.7,z-5),(r+1,z-12.4),(r+1.8,z-13.4),(r+3.2,z-13.2),(r+4.3,z-11.6),(r+4.6,z+3)],boot)
    disc(x,y,z-5.2,r+.9,face,2)
    disc(x,y,z-12.2,r+1.1,clear,.2)
    return z-5.8


def bezel(x, y, z, w, h, wide=3, tall=5, color=boot):
    """Raised frame around a window."""
    for a,b,c,d in ((x,y-h/2-wide/2,w+2*wide,wide),(x,y+h/2+wide/2,w+2*wide,wide),(x-w/2-wide/2,y,wide,h),(x+w/2+wide/2,y,wide,h)):
        box(a,b,z-tall,c,d,tall+1,color,bevel=.7)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z,word,size,color)


def cushion(x, y, z, w, h, deep, corner, r, color=pad, n=9):
    """Padded block with a round edge of radius `r` toward the pilot."""
    def section(d, t):
        a, b, c = w/2-t, h/2-t, max(corner-t,4)
        return [(x+u*(a-c)+c*cos(k),y+v*(b-c)+c*sin(k),d) for u,v,first in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3))
            for k in [(first+i/n)*tau/4 for i in range(n+1)]]
    loft([section(z+r*(1-sin(a)),r*(1-cos(a))) for a in [tau/4*(1-i/8) for i in range(9)]]+[section(z+deep,0)],color,True)


def octagon(x, y, z, w, h, cut, deep=14, color=panel):
    box(x,y,z-6,w,h,deep,color,cut,bevel=1.6)


def tiled(x, y, z, w, h, depth, words_=()):
    """Case of a tape instrument: eight sides, name plates above and below its glass."""
    octagon(x,y,z,w,h,8,16)
    box(x,y,z-7,w-6,h-15,3,shroud,4)
    for y_,word in words_:
        label(x,y_,z-6,word,2.9,white)
    edges(x,y,z+0,w/2-1.5,h/2-1.5,2)


SPEED = table([(0,0),(100,22),(200,55),(300,88),(400,121),(500,155),(600,192),(700,229),(800,265),(900,302),(1000,360)])
RADIO = table([(0,0),(20,30),(40,62),(60,92),(80,120),(100,148),(300,182),(500,216),(700,250),(900,284),(1000,300)])
CLIMB = table([(-300,92),(-200,110),(-100,165),(-50,195),(-20,225),(0,270),(20,315),(50,345),(100,375),(200,430),(300,448)])

with leaned(HINGE,PANEL,LEAN):
    Z = PANEL
    # --- Main sheet -------------------------------------------------------------------------
    sheet([(-323,292),(345,292),(356,304),(340,554),(-296,554),(-323,520)],Z)
    # White borders that group the flight instruments.
    border([(-321,316),(-236,316)],Z-.4,closed=False,w=1.6)
    border([(-321,316),(-318,488),(-236,484),(-233,532),(-110,532),(-110,316)],Z-.4,closed=False,w=1.6)
    border([(-110,316),(-13,316),(-13,392),(-108,392)],Z-.4,closed=False,w=1.6)
    for x,y in [(-228,330),(-228,410),(-228,470),(-232,545),(-105,400),(-104,520),(-16,404),(-18,470),(-16,545),(100,318),(180,320),(100,400),(172,470),(176,545),(240,322),(240,470),(326,320),(330,450),(330,545),(240,545),(-310,502),(-240,500)]:
        cross(x,y,Z)

    # Airspeed: a turn for each thousand kilometres an hour.
    x, y, r = -284, 362, 39
    d = gauge(x,y,r)
    scale_marks(x,y,d,r,SPEED,range(0,1000,100),[v for v in range(20,1000,20) if v%100],1.4,white,.17)
    words(x,y,d+.3,r*.68,SPEED,[(v*100,str(v)) for v in range(1,10)],7)
    label(x,y+11,d+.3,'СКОРОСТЬ',3.4,white)
    label(x,y+16.5,d+.3,'КМ/ЧАС',2.6,ivory)
    screen('FLAG',x,y-19,d-.2,8,10,crt)
    needle('SPEED',x,y,d-2.6,r*.98,.22,3.2,white,.13)

    # Altimeter: hundreds of metres outside, kilometres inside.
    x, y, r = -280, 444, 39
    d = gauge(x,y,r,screws=False)
    edges(x,y,Z,r*.92,r*.92)
    hundred = lambda v: v*.36
    scale_marks(x,y,d,r,hundred,range(0,1000,100),range(0,1000,20),1.3,white,.15)
    words(x,y,d+.3,r*.72,hundred,[(v*100,str(v)) for v in range(10)],6.6)
    kilometre = lambda v: v*12
    scale_marks(x,y,d,r*.52,kilometre,range(0,30,5),range(30),.8,ivory,.2)
    words(x,y,d+.3,r*.31,kilometre,[(5,'5'),(10,'10'),(20,'20'),(25,'25')],3.6,ivory)
    screen('BARO',x,y+24.6,d-.2,15,6.4,crt)
    needle('KILOMETRES',x,y,d-1.8,r*.54,.2,2.6,ivory,0)
    needle('ALTITUDE',x,y,d-3.6,r*.97,.22,2.8,white,.13)
    ribbed(x+36,y+36,Z,5.4,14)

    # Attitude director. Its face is live; the case, the ball of the slip and its lamp are not.
    x, y = -165, 354
    box(x,y+4,Z-4,104,94,12,panel,12,bevel=1.6)
    rod((x,y,Z-10),(x,y,Z-3),46.5,boot,60,48)
    lathe(x,y,[(43.2,Z-8),(43.6,Z-16.4),(44.6,Z-17.4),(47,Z-17),(48.6,Z-14.6),(49,Z-3)],boot)
    disc(x,y,Z-9.6,43.4,face,2)
    screen('ATTITUDE',x,y,Z-10.2,86,86,crt)
    disc(x-40,y+44,Z-7,5,boot,3)
    rod((x-40,y+44,Z-10),(x-40,y+44,Z-7),3.8,lamp('ATTITUDE',RED),18,4.2)
    box(x,y+46.6,Z-6.6,38,6.4,3,boot,3)
    box(x,y+46.6,Z-7,35,4.6,.6,pale,2.2)
    ribbed(x+41,y+43,Z-4,6,12)
    for s in (-1,1):
        rod((x+s*20,y-46,Z-13),(x+s*20,y-46,Z-3),4.4,boot,16)
        cross(x+s*46,y-34,Z-4,2.4)

    # Course indicator.
    x, y = -165, 475
    octagon(x,y,Z,114,112,14,16)
    box(x,y-1,Z-7.4,106,104,3,shroud,12)
    screen('COURSE',x,y-1,Z-8,102,100,crt)
    bezel(x,y-1,Z-7,102,100,2.4,6)
    edges(x,y,Z-6,51,50,2.4)
    ribbed(x+42,y+46,Z-6,6,13)
    label(x-43,y+43,Z-7.8,'ТЕСТ',2.6,white)

    # Rate of climb, turn and slip.
    x, y, r = -56, 348, 37
    d = gauge(x,y,r)
    scale_marks(x,y,d,r,CLIMB,[-200,-100,-50,-20,0,20,50,100,200],[-150,-75,-40,-30,-10,10,30,40,75,150,-250,250],1.2,white,.17)
    words(x,y,d+.3,r*.68,CLIMB,[(20,'20'),(50,'50'),(100,'100'),(-20,'20'),(-50,'50'),(-100,'100'),(200,'200'),(0,'0')],5)
    label(x-15,y-8,d+.3,'ПОДЪЁМ',2.3,ivory)
    label(x-15,y+8,d+.3,'СПУСК',2.3,ivory)
    label(x+15,y+5,d+.3,'М/СЕК',2.3,ivory)
    arc(x,y,d-.2,r*.52,1,-34,34,yellow)
    for a in (-30,-15,0,15,30):
        u, v = way(a)
        line(x+u*r*.5,y+v*r*.5,x+u*r*.6,y+v*r*.6,d-.2,yellow,1)
    box(x,y+13,d-.4,22,5,.8,pale,2.4)
    # The ball rolls along an arc about a point above the dial.
    first = len(faces)
    disc(x,y+13,d-1.4,2.2,black,.8)
    moving.append(('Needle SLIP',dial_frame(x,y-30,d-1),first,len(faces)))
    needle('TURN',x,y,d-2.4,r*.62,.5,3.2,yellow,0)
    needle('CLIMB',x,y,d-4.2,r*.97,.24,2.6,white,.13)
    disc(x,y+41,Z-6,3.4,boot,4)

    # True airspeed and Mach number.
    x, y, r = -56, 441, 37
    d = gauge(x,y,r)
    true = lambda v: 15+v*.12
    scale_marks(x,y,d,r,true,range(0,2801,200),range(0,2801,40),1.1,white,.15)
    words(x,y,d+.3,r*.75,true,[(v*100,str(v)) for v in range(2,29,2)],4.4)
    mach = lambda v: 20+(v-.6)*72
    disc(x,y,d-.3,r*.6,panel,.5)
    scale_marks(x,y,d-.5,r*.58,mach,[.6,1,1.4,1.8,2.2],[.7,.8,.9,1.2,1.6,2,2.4],.9,ivory,.2)
    words(x,y,d-.2,r*.38,mach,[(1,'1'),(1.4,'1.4'),(1.8,'1.8'),(2.2,'2.2')],3,ivory)
    label(x-9,y-5,d-.2,'М',5.4,white)
    label(x-7,y+11,d-.2,'V ИСТ\nКМ/Ч',2.8,white)
    needle('MACH',x,y,d-2,r*.6,.2,2.4,ivory,0)
    needle('TRUE',x,y,d-3.8,r*.97,.2,2.8,white,.13)

    # Clock with its two small dials.
    x, y, r = -58, 518, 35
    d = gauge(x,y,r)
    scale_marks(x,y,d,r,lambda v:v*6,range(0,60,5),range(60),1.1,white,.12)
    words(x,y,d+.3,r*.76,lambda v:v*30,[(i,str(i)) for i in range(1,13)],4.8)
    for v in (-13,13):
        ring(x,y+v,d-.1,8,.6,ivory,.4,30)
        scale_marks(x,y+v,d-.1,8,lambda a:a*30,range(12),[],.5,ivory,.2)
    for name,r_,w,z in [('HOUR',19,3,3),('MINUTE',29,2.4,4),('SECOND',31,.8,5)]:
        needle(name,x,y,d-z+.8,r_,.2,w,white,.1)
    for s in (-1,1):
        rod((x+s*30,y+32,Z-14),(x+s*30,y+32,Z),4,guard if s < 0 else alloy,16)

    # Emergency jettison: a white strip between the flight and the engine instruments.
    x, y = -1, 352
    sheet([(x-15,298),(x+15,298),(x+15,410),(x-15,410)],Z-2,3,pale)
    push(x,310,Z-2,6)
    plaque(x,322,Z-2,'АВАР\nОТСТРЕЛ',22,8,2.8)
    ring(x,343,Z-6,14,4.4,orange,5,40)
    disc(x,343,Z-4,9.6,boot,2)
    push(x,343,Z-4,6)
    push(x,366,Z-2,6)
    plaque(x,378,Z-2,'ОПС',14,5,3)
    bat(x,394,Z-2,1)
    # Test panels at the top of the sheet.
    box(-60,300,Z-3,84,14,5,panel,2)
    label(-80,300,Z-3,'ТОРМОЗ\nПЕРЕДН\nКОЛЕСА',2.8,white)
    label(-28,300,Z-3,'ОТКЛ',3,white)
    bat(-50,300,Z-3,0,side=1)
    bat(38,302,Z,1)
    plaque(34,287+5,Z,'ДАЛЬН  БЛИЖН',34,5,2.8)
    box(64,304,Z-3,26,15,5,boot,2)
    box(64,304,Z-4,21,10,2,lamp('MARKER',GREEN),1)

    # Radar altimeter.
    x, y, r = 56, 360, 37
    box(x,y,Z-3,84,84,10,panel,9,bevel=1.4)
    d = gauge(x,y,r,Z-3,False)
    arc(x,y,d,r*.97,r*.16,30,62,red)
    scale_marks(x,y,d-.2,r,RADIO,[0,20,40,60,80,100,300,500,700,900],[5,10,15,30,50,70,90,150,200,250,400,600,800,1000],1.2,white,.17)
    words(x,y,d+.3,r*.68,RADIO,[(v,str(v)) for v in (20,40,60,80,100,300,500,700,900)]+[(0,'0')],4.8)
    label(x,y+9,d+.3,'МЕТРЫ',3.4,white)
    label(x,y-9,d+.3,'ВЫСОТА',2.6,ivory)
    needle('RADIO',x,y,d-3,r*.97,.24,3,white,.14)
    ribbed(x+35,y+35,Z-3,5.6,14)
    rod((x+35,y+35,Z-19.4),(x+35,y+35,Z-18),3.6,lamp('LOW',AMBER),16)
    edges(x,y,Z-3,37,37,2)

    # Tachometer with two needles.
    x, y, r = 141, 357, 37
    d = gauge(x,y,r)
    turns = lambda v: 50+v*3.1
    scale_marks(x,y,d,r,turns,range(0,111,10),range(0,111,2),1.2,white,.16)
    words(x,y,d+.3,r*.68,turns,[(v*10,str(v)) for v in range(0,11,2)],7)
    label(x+1,y-14,d+.3,'n×10%',3.4,white)
    for i,name in enumerate(('RPM R','RPM L')):
        needle(name,x,y,d-1.8-i*1.8,r*.97,.32,3.6,white if i else ivory,.12 if i else 0)
        first, last = moving[-1][2], moving[-1][3]
        label(x,y-r*.42,d-1.9-i*1.8,'2' if i == 0 else '1',3.4,boot)
        moving[-1] = (*moving[-1][:3],len(faces))

    # Exhaust temperatures.
    heat = lambda v: 245+(v-200)*.264
    for i,(x,y) in enumerate([(86,431),(150,433)]):
        r = 26
        d = gauge(x,y,r)
        arc(x,y,d,r*.98,2.4,heat(860),heat(900),red)
        scale_marks(x,y,d,r,heat,range(200,1001,200),range(200,1041,20),1,white,.2)
        words(x,y,d+.3,r*.64,heat,[(v*100,str(v)) for v in range(2,11,2)],5)
        label(x,y+13,d+.3,'×100°C',3,white)
        needle('HEAT '+'LR'[i],x,y,d-2.2,r*.97,.24,2.6,white,.3)
        rod((x+24,y-25,Z-15),(x+24,y-25,Z),4.2,boot,18)

    # Fuel: a tall case with a counter, a tape and the lights of the tanks.
    x, y = 208, 397
    octagon(x,y,Z,47,133,9,16)
    box(x+5,y-4,Z-7.4,32,108,3,shroud,3)
    screen('FUEL',x+5,y-4,Z-8,29.6,105,crt)
    bezel(x+5,y-4,Z-7,29.6,105,1.8,5)
    label(x-16.4,y-44,Z-6,'ТАК\n\nОПТ',2.8,white)
    bat(x-16.4,y-44,Z-6,1,long=9)
    label(x-16.4,y-28,Z-6,'БАКИ',2.8,white)
    for i,(word,name) in enumerate((('П','TANK P'),('КР','TANK W'),('3','TANK 3'),('1','TANK 1'))):
        box(x-16.4,y-13+i*17,Z-7,8.4,14,3,boot,1)
        label(x-16.4,y-13+i*17,Z-7,word,4,lamp(name,AMBER))
    label(x-8,y+57,Z-6,'Т      Р',3.4,white)
    bat(x-4,y+58,Z-6,1,long=12,side=1)
    edges(x,y,Z,24,68,2.2)

    # EKRAN: the message screen and its spool of foil.
    x, y = 278, 383
    octagon(x,y,Z,67,104,6,16)
    box(x,y-41,Z-8,26,6,4,grey,2)
    for s in (-1,1):
        box(x+s*15,y-31,Z-8,26,5,4,grey,2)
    box(x,y-4,Z-9,54,38,5,boot,3,bevel=1)
    box(x,y-4,Z-9.6,49,31,2,shroud,1)
    screen('EKRAN',x,y-4,Z-10,47,28,crt)
    label(x,y+26,Z-6,'ВНИМАНИЕ !',4.4,white)
    label(x,y+34,Z-6,'ПРИМЕНЯТЬ КАССЕТЫ\nС ЗАВОДСКОГО НОМЕРА',2.7,ivory)
    edges(x,y,Z-6,29,47.6,1.8)
    push(x-19,447,Z,4.6)
    plaque(x+1,447,Z,'ЭКРАН\nВЫЗОВ',17,7,2.6)
    rod((x+20,447,Z-10),(x+20,447,Z),5.6,boot,20)

    # Threat lights.
    x, y = 286, 507
    octagon(x,y,Z,78,92,9,16)
    screen('THREAT',x,y-6,Z-6.4,70,72,crt)
    bezel(x,y-6,Z-6,70,72,1.8,4)
    edges(x,y,Z-6,34,41,2)
    bat(x-4,y+38,Z-6,1,long=12)
    ribbed(x+18,y+38,Z-6,4.6,12)
    label(x-20,y+38,Z-6,'КОНТР',3,white)

    # Three tape instruments along the bottom.
    for x,y,w,h,name,top,low in [(58,502,56,50,'OXYGEN','Нкаб   О₂   ∆Р','ЗАПАС  %  ПОДАЧА'),(119,502,58,50,'PRESSURE','ГИДРОСИСТ  ГАЗ','ОБЩ БУСТ  ОСН АВ')]:
        tiled(x,y,Z,w,h,0,((y-h/2+4,top),(y+h/2-4,low)))
        screen(name,x,y,Z-7.4,w-9,h-17,crt)
        bezel(x,y,Z-6.6,w-9,h-17,1.8,5)
    x, y = 202, 502
    tiled(x,y,Z,50,50,0,((y-21,'КЛИН'),))
    screen('RAMPS',x,y+1,Z-7.4,38,34,crt)
    bezel(x,y+1,Z-6.6,38,34,1.8,5)
    for s in (-1,1):
        rod((x+s*22,y+22,Z-18),(x+s*22,y+22,Z-4),4.4,boot,14,5.4)
    box(165,502,Z-2,20,52,4,frame,2)
    bat(165,508,Z-2,0,side=1)
    cross(165,484,Z-2)

    # Landing gear and flap lights.
    x, y = -278, 520
    octagon(x,y,Z,68,62,17,16)
    box(x,y,Z-7.4,58,52,3,shroud,13)
    screen('GEAR',x,y,Z-8,54,46,crt)
    bezel(x,y,Z-7.4,54,46,1.8,4.6)
    edges(x,y,Z,31,27,2.4)

    # Course setting.
    box(-168,545,Z-3,96,20,6,panel,3,bevel=1)
    push(-206,545,Z-3,4.4)
    plaque(-188,540,Z-3,'МК\nСОГЛ',14,7,2.6)
    rod((-168,546,Z-10),(-168,546,Z-3),6,grey,24)
    plaque(-150,540,Z-3,'ЗК АВТ\nРУЧН',16,7,2.6)
    bat(-131,546,Z-3,1,long=13)

    # Rounds left in the flare dispenser.
    box(12,440,Z-3,44,38,6,panel,3,bevel=1)
    label(12,428,Z-3,'ОСТАТОК ЛТЦ',3.4,white)
    box(12,444,Z-4,17,21,2,boot,2)
    screen('CARTS',12,444,Z-4.4,14,18,crt)
    edges(12,440,Z-3,18,15,1.8)

    # --- Upper left: angle of attack, weapon panel ---------------------------------------------
    U = PANEL-15
    top = [spot(*p,U) for p in [(462,793),(560,745),(640,700),(700,680),(748,640),(790,625),(862,620)]]
    sheet(top+[spot(862,846,U),spot(712,846,U),spot(712,857,U),spot(469,858,U)],U)
    x, y = spot(769,671,U)
    ring(x,y,U-4,11,3.4,alloy,5,36)
    rod((x,y,U-7),(x,y,U-1),7.6,caution,28,8.4)
    for a in range(4):
        disc(x+3.4*cos(a*tau/4+.8),y+3.4*sin(a*tau/4+.8),U-7.4,.9,boot,1)
    x, y = spot(756,730,U)
    r = 32
    d = gauge(x,y,r,U,False)
    angle = lambda v: 219+v*3.8
    load = lambda v: 151-v*13
    arc(x,y,d,r*.98,r*.5,30,41,red)
    scale_marks(x,y,d,r,angle,[-5,0,5,10,15,20,25,30],range(-5,31),1.1,white,.16)
    scale_marks(x,y,d,r,load,range(-3,10,2),range(-3,10),1.1,white,.16)
    for v in (15,25):
        u, w = way(angle(v))
        line(x+u*r*.82,y+w*r*.82,x+u*r,y+w*r,d-.2,red,1.4)
    words(x,y,d+.3,r*.68,angle,[(5,'5'),(15,'15'),(25,'25')],5.6)
    words(x,y,d+.3,r*.68,load,[(3,'3'),(5,'5'),(7,'7'),(9,'9')],5.6)
    disc(x,y,d-.4,r*.42,panel,.8)
    needle('ALPHA',x,y,d-2,r*.97,-.4,4,white,0)
    needle('LOAD',x,y,d-3,r*.97,-.4,4,white,0)
    disc(x,y,d-4.4,r*.4,panel,3.4)
    label(x-1,y,d-4.5,'αny',8.4,white)
    push(*spot(722,770,U),U,4.4)
    for u,v in [(700,696),(480,800),(482,846),(792,640),(728,844),(856,632),(720,680),(715,840)]:
        cross(*spot(u,v,U),U)

    # Weapon panel.
    P = U-3
    pts = [spot(*p,U) for p in [(503,853),(503,790),(522,778),(672,722),(700,738),(706,752),(706,842),(697,851)]]
    sheet(pts,P,4,panel)
    border([(x*.985-4.6,y*.985+4.1) for x,y in pts],P-.3,engraved,.9)
    at = lambda u,v: spot(u,v,U)
    def tag(u, v, word, size=4.2, color=white):
        label(*at(u,v),P,word,size,color)
    x, y = at(523,806)
    box(x,y,P-2,27,19,3,orange,1.4)
    label(x,y-6.4,P-2.2,'ГЛАВН',4.4,boot)
    bat(x-2,y+4,P-2,1,'ARM',26)
    tag(520,838,'ОТКЛ')
    tag(564,781,'УСИЛ ТП\nЯРК ШЛ')
    ribbed(*at(563,806),P,11,16,name='GAIN',angle=.6)
    tag(607,760,'КОМПЛ')
    bat(*at(607,776),P,1)
    tag(606,794,'ОДИН\n0.5 КОМПЛ',3.6)
    tag(664,743,'С   БАЗА')
    ribbed(*at(664,766),P,10.4,16,name='BASE',angle=-.5)
    tag(643,786,'М')
    tag(686,784,'Б')
    tag(556,826,'ЗОНА')
    bat(*at(556,841),P,.4,side=-.8)
    tag(604,814,'ПОДГОТ\nРУЧН',3.8)
    bat(*at(604,830),P,1)
    tag(604,846,'АВТ')
    x, y = at(662,815)
    disc(x,y,P-2,13,black,4)
    first = len(faces)
    rod((x,y,P-14),(x,y,P-2),10.4,panel,24,11.4)
    box(x,y,P-20,8,23,8,panel,2,bevel=1)
    line(x,y-10,x,y-3,P-20.4,white,1.4)
    moving.append(('Switch MODE',dial_frame(x,y,P-8),first,len(faces)))
    MODES = [('КБР',-122),('НВГ',-92),('РЛ',-58),('ТП ББ',-20),('ШЛЕМ',30),('ОПТ',66),('Фо',98)]
    for word,a in MODES:
        u, v = way(a)
        label(x+u*21.5,y+v*17.4,P,word,3.6,white)
    tag(662,843,'РЕЖИМЫ')

    # Flare programme, below the angle of attack.
    x, y = -199, 290
    sheet([(x-37,y-22),(x+40,y-22),(x+40,y+14),(x-37,y+14)],P,4,panel)
    label(x-26,y-17,P,'МЦ',4,white)
    label(x+4,y-17,P,'ПРОГР  С-1',4,white)
    label(x-22,y-7,P,'МЦУ\nВМШ',3.8,white)
    ribbed(x+6,y-3,P,7.6,13,name='PROGRAM')
    label(x+24,y-8,P,'С-2',3.8,white)
    label(x+24,y+4,P,'С-4',3.8,white)
    rod((x-24,y+6,P-6),(x-24,y+6,P),5.4,boot,20)
    label(x+4,y+10.6,P,'Р3.   ПРИЕМ',3.6,white)

    # --- Hood -----------------------------------------------------------------------------------
    # A dark rubber edge follows the top of the sheet; behind it the deck runs down, forward.
    run = [spot(*p,U) for p in [(459,856),(458,790),(560,741),(640,696),(698,676),(745,637),(788,621),(846,615)]]
    for (x,y),(a,b) in zip(run,run[1:]):
        rod((x,y,U-6),(a,b,U-6),3.6,hood,12)
    for x,y in run[1:-1]:
        rod((x,y-3.4,U-6),(x,y+3.4,U-6),3.5,hood,12)
    right = [(128,124),(190,131),(292,149),(360,196),(372,238),(366,300)]
    def deck(line_, z, side):
        rows = []
        for back in (0,90,200,330):
            k = (z+back+10)/(z+10)
            rows.append([(x*(1-back*.00025),113+(y-113)*k-min(back*.12,9),z+back) for x,y in line_])
        start, n = len(verts), len(line_)
        for row in rows:
            verts.extend(row)
        for j in range(3):
            for i in range(n-1):
                p = start+j*n+i
                q = (p,p+1,p+n+1,p+n)
                face_ids(q if side < 0 else q,hood)
    deck([(x,y-3) for x,y in run[1:]],U-6,-1)
    deck([(-97,154),(97,154)],U-6,1)
    # Solid wall behind everything that has an edge.
    plate([spot(*p,U) for p in [(464,870),(462,795),(560,747),(640,702),(700,682),(748,642),(790,627),(862,622)]]+[(-110,158),(112,158),(112,126),(130,124),(292,152),(356,198),(362,300),(352,552),(-300,552),(-326,520),(-330,330)],Z+16,4,wall)

    # --- Repeater screen, between its brow and its cheek -------------------------------------------
    S = 600
    with turned(229,S,radians(-7)):
        x, y, w, h = 229, 229, 126, 96
        for a,b,c,d in ((x,178,166,12),(x,291,166,26),(156,234,18,102),(304,234,16,102)):
            box(a,b,S,c,d,60,panel,1,bevel=1.4)
        box(x,y,S+3,w+4,h+6,6,shroud)
        screen('REPEATER',x,y,S+2,w,h,crt)
        ribbed(x+30,291,S,6,14,name='RANGE')
        plaque(x+8,291,S,'МСШТ',17,6,3.6)
        ribbed(x-36,291,S,6,14)
        plaque(x-56,291,S,'ЯРК',14,6,3.8)
        disc(x+44,286,S-1,1.8,lamp('REPEATER',RED),2)
        for a in (152,306):
            for b in (180,298):
                cross(a,b,S,2)
        # Brow and right cheek: a deep dark hood against the sun.
        brow = [(146,172),(312,172),(318,178),(318,300)]
        outer = [(x_*1.0+(4 if x_ > 300 else -2),y_-(5 if y_ < 200 else 0),S-62 if y_ < 200 else S-18) for x_,y_ in brow]
        for (p,q),(a,b) in zip(zip(brow,brow[1:]),zip(outer,outer[1:])):
            for off,color,flip_ in ((0,shroud,False),(2.4,hood,True)):
                start = len(verts)
                dx, dy = (off,-off)
                verts.extend([(p[0]+(dx if p[0] > 300 else 0),p[1]+(dy if p[1] < 200 else 0),S+40),(q[0]+(dx if q[0] > 300 else 0),q[1]+(dy if q[1] < 200 else 0),S+40),
                    (b[0]+(dx if b[0] > 300 else 0),b[1]+(dy if b[1] < 200 else 0),b[2]),(a[0]+(dx if a[0] > 300 else 0),a[1]+(dy if a[1] < 200 else 0),a[2])])
                ids = (start,start+1,start+2,start+3)
                face_ids(ids[::-1] if flip_ else ids,color)
            rod((a[0]+1.2,a[1]-1.2,a[2]),(b[0]+1.2,b[1]-1.2,b[2]),1.8,hood,8)
        # Box above: marks and course, tactical and backup.
        box(x-2,146,S-14,104,36,90,panel,3,bevel=1.6)
        for u,left_ in ((-36,('МЕТКА','ТРАССА')),(36,('ТАКТ','ДУБЛ'))):
            bat(x-2+u,140,S-14,.6,long=16,side=.7,tip=worn)
            for v,word in zip((138,154),left_):
                label(x-2+u*.36,v,S-14,word,4.2,white)
        edges(x-2,146,S-14,47,14,1.8)
    # The deck on this side runs under them.
    deck(right,S+60,1)
    plate([(128,120),(190,130),(292,150),(360,197),(372,240),(366,300),(128,300)],S+76,4,hood)

    # --- Head-up display: projector, its panel and the boxes at its sides ---------------------------
    G = 560
    cushion(0,167,G,156,72,150,30,22)
    for s in (-1,1):
        disc(s*56,170,G-.3,2.8,shroud,2)
    G = 585
    box(0,243,G,166,74,90,panel,3,bevel=2)
    box(0,243,G-2,152,62,4,panel,2,bevel=1)
    edges(0,243,G-2,70,26,2.2)
    label(-50,221,G-2,'ЯРК',5,white)
    ribbed(-50,247,G-2,13,18,12)
    line(-29,238,-29,251,G-2.4,red,1.2)
    label(0,221,G-2,'ТЕСТ',5,white)
    push(0,247,G-2,4.6)
    label(54,229,G-2,'СЕТКА',4.6,white)
    label(24,246,G-2,'Д\nЕ\nН\nЬ',4,white)
    disc(18,246,G-3,1.4,red,2)
    label(34,270,G-2,'НОЧЬ',4.4,white)
    disc(50,270,G-3,1.4,black,2)
    first = len(faces)
    rod((47,248,G-12),(47,248,G-2),10,black,28,11.6)
    plate([(26,248),(43,239),(66,240),(67,254),(43,257)],G-18,8,black)
    line(29,248,40,248,G-18.4,white,1)
    moving.append(('Switch GRID',dial_frame(47,248,G-6),first,len(faces)))
    # Edges of the module, and what hangs below it.
    box(0,284,G+18,166,12,70,hood,2)
    for s in (-1,1):
        box(s*91,233,G+10,18,84,80,hood,2)
    G = 600
    for s in (-1,1):
        x = s*123
        box(x,231,G,60,94,50,hood,3,bevel=1.6)
        box(x,185,G-3,64,7,30,rim,2,bevel=1)
        box(x,185,G-3.6,16,1.4,1,worn)
        box(x,226,G-1,36,62,2,boot,4)
        box(x,226,G-1.4,29,53,1,shroud,3)
        box(x,226,G-1.8,25,49,.6,rim,2)
        box(x-4,226,G-2.2,4,45,.5,grey,1)
        box(x,282,G+4,56,12,40,boot,2)
        edges(x,226,G,24,40,1.8)

    # --- Column on the left: engine start in flight, lights, gear -------------------------------------
    with turned(-323,PANEL,radians(-20)):
        L = PANEL-4
        sheet([(-448,326),(-325,318),(-325,556),(-318,690),(-420,690),(-444,560)],L)
        x = -384
        ring(x,360,L-6,25,8,orange,7,48)
        disc(x,360,L-4,18,pale,4)
        ring(x,360,L-10,13,5,boot,7,40)
        rod((x,360,L-9),(x,360,L-3),7,guard,24,8)
        plaque(x-34,392,L,'РЕЗЕРВ\nПУСК',25,12,4.2)
        push(x,394,L,6.6,grey)
        plaque(x+12,412,L,'ФАРЫ\nПОСАД',21,11,4)
        plaque(x-15,431,L,'Р\nУ\nЛ',7,20,4)
        for s in (-1,1):
            box(x+12+s*13,438,L-12,3.4,34,12,worn,1.5)
        bat(x+12,437,L,1,'LIGHTS',24)
        for u,v in [(-436,340),(-336,334),(-336,404),(-434,430),(-340,470),(-432,550),(-336,556),(-408,680),(-330,680)]:
            cross(u,v,L,3.4)
        # Gear handle.
        sheet([(x-14,460),(x+38,460),(x+38,566),(x-14,566)],L-2,3,panel)
        border([(x-12,462),(x+36,462),(x+36,564),(x-12,564)],L-2.4,engraved,.9)
        label(x+8,468,L-2,'УБРАНЫ',5.4,white)
        label(x+8,559,L-2,'ВЫПУЩЕНЫ',5.2,white)
        label(x+29,512,L-2,'Ш\nА\nС\nС\nИ',5.4,white)
        box(x+7,513,L-3,13,78,2,shroud,4)
        first = len(faces)
        rod((x+7,513,L-46),(x+7,513,L-3),3.4,alloy,14)
        box(x+7,513,L-66,21,30,22,pale,6,bevel=4)
        for i in range(5):
            box(x+7,503+i*5,L-66.6,15,1.4,1,worn,.6)
        moving.append(('Handle GEAR',dial_frame(x+7,513,L-3),first,len(faces)))
        # Radar elevation: a scale and its knob.
        box(-420,517,L-3,50,86,6,panel,8,bevel=1.4)
        for i,word in enumerate(('2','4','6','8','10')):
            u, v = way(-60+i*30)
            label(-420+u*18,511+v*18,L-3,word,4.4,white)
        for i in range(17):
            u, v = way(-60+i*7.5)
            line(-420+u*11,511+v*11,-420+u*(14 if i%4 == 0 else 12.6),511+v*(14 if i%4 == 0 else 12.6),L-3.2,white,.8)
        ribbed(-420,511,L-3,9,16,16,name='ELEVATION')
        label(-402,532,L-3,'∆Н',5.4,white)
        bat(-434,546,L-3,1)
        label(-416,548,L-3,'ИЗЛ\nЭКВ',4,white)
        # Six keys of the flight control system.
        box(-384,612,L-3,92,62,6,panel,4,bevel=1.4)
        for i,(word,name) in enumerate((('ДЕМП\nФЕР','DAMPER'),('УВОД С\nОП ВЫС','PULL UP'),('СТАБ\nВЫС','HOLD ALT'),('ПРИВ К\nГОРИЗ','LEVEL'),('ТРАЕК\nУПРАВ','PATH'),('СБРОС\nРЕЖИМ','CANCEL'))):
            u, v = -414+i%3*30, 598+i//3*28
            box(u,v,L-5,25,23,4,boot,2)
            box(u,v,L-8,21,19,4,black,1.6,bevel=.8)
            label(u,v,L-8,word,4,lamp('AP '+name,GREEN))
        ribbed(-404,664,L,7,14)
        bat(-364,664,L,1)
        plaque(-384,682,L,'ТРИММЕР',34,6,4)

    # --- Telltales on the right, in their own hood -------------------------------------------------
    T, X, NEARER = 600, 338, .86
    with nearer(NEARER), turned(X,T,radians(26)):
        pts = [(X-3,226),(X+14,213),(X+66,213),(X+80,226),(X+82,466),(X+116,470),(X+116,566),(X-5,566),(X-9,380)]
        sheet(pts,T,14,panel)
        WIDE, HIGH = 34, 23.4
        def pane(x, y):
            for a,b,c,d in ((x,y-9.7,34,3.4),(x,y+9.7,34,3.4),(x-15.8,y,2.6,21),(x+15.8,y,2.6,21)):
                box(a,b,T-4,c,d,5,boot,.8,bevel=.6)
        # Live sheets lie behind the frames of the lights: twelve rows, and three to their right.
        screen('TELLTALES',X+37,376,T-1.4,68,280.8,crt)
        screen('MODE LIGHTS',X+94,505,T-1.4,34,70.2,crt)
        for i in range(12):
            for j in range(2):
                pane(X+20+j*WIDE,247.3+i*HIGH)
        for i in range(3):
            pane(X+94,481.6+i*HIGH)
        for x_,y_ in [(X+4,224),(X+72,224),(X+1,560),(X+110,560),(X+110,476),(X+77,350)]:
            cross(x_,y_,T,2.2)
        # Hood over the top and down the right side.
        path = [(X-8,246),(X-6,218),(X+12,202),(X+70,202),(X+92,222),(X+95,300),(X+92,400),(X+88,424)]
        reach = [30,54,66,68,66,54,28,4]
        middle = X+40
        for i,(p,q) in enumerate(zip(path,path[1:])):
            a, b = T-reach[i], T-reach[i+1]
            for off,color,flip_ in ((0,shroud,False),(3,hood,True)):
                c = lambda m: ((m[0]-middle)*(1+off/46)+middle,(m[1]-330)*(1+off/130)+330)
                start = len(verts)
                verts.extend([(*c(p),T+24),(*c(q),T+24),(*c(q),b),(*c(p),a)])
                ids = (start,start+1,start+2,start+3)
                face_ids(ids[::-1] if flip_ else ids,color)
            rod((p[0],p[1],a),(q[0],q[1],b),2.2,hood,8)
        plate([(X-14,214),(X+12,196),(X+74,196),(X+100,220),(X+100,460),(X+120,470),(X+120,570),(X-10,570)],T+14,5,hood)

    # Wall behind the column on the left.
    plate([(-474,300),(-300,300),(-300,720),(-440,720)],PANEL+20,5,wall)
    # Sheet between the dash and the telltales, and below them.
    plate([(338,296),(372,240),(372,560),(330,640),(330,554)],PANEL-2,6,wall)

    # --- Pedestal --------------------------------------------------------------------------------
    sheet([(-84,552),(84,552),(84,692),(-84,692)],Z-6,14)
    x, y, r = -44, 576, 19
    d = gauge(x,y,r,Z-6)
    volt = lambda v: -50+v*100/30
    scale_marks(x,y,d,r,volt,range(0,31,10),range(0,31,2),.9,white,.2)
    words(x,y,d+.3,r*.6,volt,[(0,'0'),(10,'10'),(20,'20'),(30,'30')],3.8)
    label(x,y+8,d+.3,'V',5,white)
    needle('VOLTS',x,y,d-2,r*.95,.2,2,white,.16)
    x, y, r = 44, 580, 24
    d = gauge(x,y,r,Z-6)
    for a,b,color in ((0,45,red),(45,75,blue),(75,95,red),(180,250,red),(250,275,blue),(275,300,red),(300,325,blue)):
        arc(x,y,d-7.9,r+3.3,1.6,a,b,color)
    brake = lambda v: 4+v*9.6
    other = lambda v: 184+v*9.6
    for f in (brake,other):
        scale_marks(x,y,d,r-1,f,range(0,17,4),range(17),.8,white,.18)
        words(x,y,d+.3,r*.62,f,[(v,str(v)) for v in range(0,17,4)],3.4)
    label(x,y+4,d+.3,'КГС/СМ²',2.6,ivory)
    needle('BRAKE R',x,y,d-1.8,r*.95,.2,2,white,0)
    needle('BRAKE L',x,y,d-3,r*.95,.2,2,white,.14)
    disc(0,572,Z-9,5,boot,3)
    disc(0,572,Z-10,3.6,lamp('DISPENSER',AMBER),3)
    plaque(0,560,Z-6,'ПРОВЕРКА\nСИГНАЛ',24,9,3)
    push(-10,598,Z-6,6,alloy)
    ribbed(0,628,Z-6,12,18)
    for i in range(11):
        u, v = way(-120+i*24)
        line(u*15,628+v*15,u*(19 if i%5 == 0 else 17.4),628+v*(19 if i%5 == 0 else 17.4),Z-6.4,white,.9)
    plaque(0,606,Z-6,'ТЕМПЕР КАБ',30,6,3.4)
    rod((46,626,Z-16),(46,626,Z-6),11,grey,28,12)
    bat(-52,620,Z-6,1)
    plaque(-52,606,Z-6,'ОБДУВ',18,5.6,3.4)
    box(0,664,Z-10,110,36,6,panel,3,bevel=1.4)
    for i,word in enumerate(('АВТ','РУЧН','ВКЛ')):
        box(-30+i*24,658,Z-13,19,14,4,boot,1.6)
        box(-30+i*24,658,Z-15,16,11,3,panel if i < 2 else blue,1.2)
        label(-30+i*24,658,Z-15,word,4,white)
    ribbed(42,664,Z-10,8,14)
    label(-6,676,Z-10,'ПС-31',4.4,white)
    edges(0,620,Z-6,77,62)

    # Emergency gear handle on its strap, and the emergency brake.
    plate([(-262,548),(-238,548),(-232,624),(-252,628)],Z-10,6,guard)
    for i,ch in enumerate('ШАССИ'):
        label(-249+i*1.2,566+i*10,Z-10.4,ch,6,white)
    rod((-246,628,Z-16),(-240,628,Z+2),7,guard,14)
    for i in range(4):
        rod((-245,316+i*5,Z-14+i*2),(-240,321+i*5,Z-12+i*2),4,guard,12)

# --- Head-up glass ---------------------------------------------------------------------------
# These parts stand upright, in front of the pilot's eyes.
deep = lambda y: 753-(-4-y)*.2414
edge = paint('Glass edge', '10191b', .06, .1, .3)
arch = [(116*sin(a),-92-22*(1-(abs(116*sin(a))/116)**2)) for a in [radians(-90+i*180/20) for i in range(21)]]
PANE = [(-102,118)]+arch+[(102,118)]
loft([[(x,y,deep(y)+d) for x,y in PANE] for d in (0,2.4)],glass)
for (x,y),(a,b) in zip(PANE,PANE[1:]):
    rod((x,y,deep(y)),(a,b,deep(b)),1,edge,6)
# Two arched frames over it, the nearer one broad and flat.
for back,wide,up,k,color in ((-26,34,0,1.02,hood),(64,22,16,1.08,boot)):
    rows = [[],[],[],[]]
    for x,y in arch:
        z = deep(y)+back
        for row,(a,b) in zip(rows,((0,0),(9,0),(9,wide),(0,wide))):
            t = 1+a/116
            rows[rows.index(row)] if False else None
            row.append((x*k*t,(y+40)*k*t-40-up,z+b))
    start, n = len(verts), len(arch)
    for row in rows:
        verts.extend(row)
    for j in range(4):
        for i in range(n-1):
            p, q = start+j*n+i, start+(j+1)%4*n+i
            face_ids((p,p+1,q+1,q)[::-1],color,True)
    for x,y in (arch[0],arch[-1]):
        rod((x*k*1.04,y-up,deep(y)+back+wide/2),(x*k*1.04,y+14-up,deep(y)+back+wide/2),wide*.3,color,12)
for s in (-1,1):
    # Posts: tall plates with slots, wider towards the foot.
    rows = []
    for y in (-86,20,24,215):
        z = deep(min(y,120))
        a, b = (103,112) if y < 22 else (103,120)
        rows.append([(s*u,y,v) for u,v in [(a,z-46),(b,z-46),(b+3,z+34),(a+5,z+34)][::s]])
    loft(rows,hood)
    for y,long in ((-58,38),(-8,40),(62,60),(140,64)):
        z = deep(y)-6
        box(s*105.4,y,z-30,6,long,46,shroud,2)
        rod((s*101.6,y-long*.44,z+12),(s*101.6,y+long*.44,z-26),1.7,frame,8)
    for y in (-78,-34,14,100,190):
        disc(s*(108 if y < 22 else 112),y,deep(min(y,120))-47,2.4,grey,2)
    # Arm that leans out from the post to the end of the arch, and its green glass brace to the bow.
    rod((s*110,26,deep(26)-30),(s*131,-104,deep(-104)-4),7.6,hood,14,8.6)
    rod((s*104,16,deep(16)+16),(s*121,-96,deep(-96)+52),5.4,boot,12,6)
    p, q = Vector(ray(1000+s*142,440,716)), Vector(ray(1000+s*182,318,640))
    rod(p,q,4.2,shell,16)
    for a,b in ((p,q),(q,p)):
        rod(a,a+(b-a)*.14,6,shell,16,5.2)
    foot = ray(1000+s*133,462,714)
    box(foot[0],foot[1],foot[2]-3,20,24,14,hood,2,bevel=1)
    cross(foot[0],foot[1]-5,foot[2]-3,2.6)
    # Foot of the post on the dash.
    box(s*118,206,deep(118)-60,42,24,90,panel,3,bevel=2)
    cross(s*126,200,deep(118)-60,3)
# Projector: a dark well with its lens between the posts.
box(0,190,690,204,60,130,panel,3)
lens = paint('Projector', '35504a', .2, .1, .12)
start = len(verts)
n = 24
for i in range(n+1):
    x = -92+i*184/n
    verts.extend([(x,160+9*(x/92)**2,708),(x,150+7*(x/92)**2,740),(x*.98,152+6*(x/92)**2,800)])
for i in range(n):
    for j in range(2):
        p = start+i*3+j
        face_ids((p,p+1,p+4,p+3),lens,True)
rod((-100,163,704),(100,163,704),3.4,hood,12)
# Backup sight: a leather wrapped tube on the left and the cone of the lamp on the right.
a, b = Vector(ray(752,552,700)), Vector(ray(866,549,716))
rod(a,a+(b-a)*.62,16.5,hide,28,17.5)
rod(a-(b-a)*.06,a,12,hide,28,16.5)
for i in range(7):
    c = a+(b-a)*(.52+i*.022)
    rod(c,c+(b-a)*.014,18,lace,28)
rod(a+(b-a)*.68,b,17,hood,28,14)
rod(b+Vector((-16,0,0)),b+Vector((-8,0,0)),19,rim,28)
box(b.x-8,b.y+34,b.z-6,22,52,24,panel,3,bevel=2)
box(b.x-14,b.y+16,b.z-14,40,7,30,rim,2,bevel=1)
c = Vector(ray(1072,556,742))
rod(c+Vector((14,8,-34)),c+Vector((-6,-4,30)),24,grey,32,13)
rod(c+Vector((16.2,9.1,-38.4)),c+Vector((16,9,-38)),20,rim,32)
rod(c+Vector((16,9,-38)),c+Vector((14,8,-34)),24.6,hood,32)
# Dark deck around the projector.
box(0,232,744,250,10,180,hood,3)

# --- Foot wells -------------------------------------------------------------------------------
for s in (-1,1):
    # Structure below the dash, with its holes, and dark tunnels for the feet.
    plate([(s*300,650),(s*322,650),(s*322,900),(s*300,900)],700,200,shell)
    for i in range(6):
        disc(s*311,676+i*26,699,6,shroud,2)
    plate([(s*92,662),(s*300,662),(s*300,674),(s*92,674)],706,180,shell)
    plate([(s*96,674),(s*304,674),(s*304,960),(s*96,960)],1010,8,shroud)
    # Pedal with its toe strap.
    x = s*196
    with leaned(850,900,radians(24)):
        box(x,850,900,96,118,12,grey,8,bevel=3)
        for i in range(7):
            box(x,808+i*12,898,78,4,4,boot,1)
        label(x,898,899.6,'МиГ',17,boot)
        for a in (-52,52):
            box(x+a,846,880,6,60,34,hide,2)
        box(x,816,872,104,9,7,hide,3)
    rod((x,900,906),(x,1010,960),9,grey,14)
plate([(-90,690),(90,690),(90,1040),(-90,1040)],690,10,shell)
for x in (-34,34):
    rod((x,700,684),(x,980,676),8,boot,16)

build('Fulcrum instruments','models/interior/fulcrum_front.glb','Fulcrum',(-.512,-.70),lit=True)

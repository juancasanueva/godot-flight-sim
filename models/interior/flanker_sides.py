"""Su-35S side consoles: the sloping boards beside the knees, the decks behind them, floor,
pedals, throttles and stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'4b7084'),(rail,'2b2c2a'),(rim,'5f625c'),(plate,'507789'),(ivory,'d5d1c0'),(grip,'232424'),(red,'96161a'),(nickel,'b9b6ac'),(safety,'dd9a22'),(rubber,'1a1b1b'),(ink,'e9e8de')]:
    recolor(coat,rgb)
dark = paint('Black enamel', '1a1b1b', .06, .45)
floor = paint('Floor', '51582a', .06, .7)
edge = paint('Machined edges', 'a3a49a', .4, .45)
violet = paint('Switch collar', '6b2a35', .2, .45)
sky = paint('Blue caps', '6fb6d6', .05, .45)
shroud = paint('Shroud', '0b0b0b', .02, .95, .02)
curtain = paint('Canvas seal', '1d1e1e', .0, .95)
olive = paint('Unit frame', '4a4b41', .15, .55)
engraving = paint('Engraving', 'cfd2ca', .0, .6)
clear = paint('Gauge glass', '9fb0b0', .0, .1)
face_ = paint('Instrument dial', '141515', .0, .7)
bristle = paint('Bristles', '1e1b19', .0, .95)
steel = paint('Side panels', '6f7672', .3, .5)
webbing = paint('Blue webbing', '24262a', .0, .9)
paint('Trim', '3a3c40', .0, .9)
AMBER, GREEN, RED = 'ee9a2a', '49d95c', 'e0402c'

FAR, HIGH, SLOPE = 600, -470, radians(40) # Front edge of the boards, and how they fall aft.
LONG = 178
INNER, OUTER = 273, 490
DECK = -590
BACK = -460
dice = Random(35)


@contextmanager
def board(s):
    """The board beside a knee: x is absolute, y runs aft from its front edge as negative."""
    with local(0,FAR,HIGH,SLOPE,'X'):
        yield


@contextmanager
def deck():
    with local(0,0,DECK):
        yield


# --- Parts of the panels ------------------------------------------------------------------------------
def bulb(name, rgb, dim=.2):
    mat = paint('Lamp '+name, rgb, .05, .5)
    args = palette[mat].node_tree.nodes['Principled BSDF'].inputs
    colour = args['Base Color'].default_value[:3]
    args['Base Color'].default_value = [c*dim for c in colour]+[1]
    args['Emission Color'].default_value = [c*.5 for c in colour]+[1]
    return mat


def outline(x, y, w, h, r=4, steps=4):
    a, b = w/2, h/2
    return rounded([(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)],r,steps)


def rows_(rows, mat, smooth=False):
    """Sheet through closed outlines that face up when they go from the outer one inward."""
    first, n = len(vertices), len(rows[0])
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-1):
        for i in range(n):
            j, p = (i+1)%n, first+k*n
            face((p+i,p+j,p+n+j,p+n+i),mat,smooth)


def opened(x, y, w, h, r, x1, y1, w1, h1, r1, z, deep, coat, wall=None, low=6):
    """Frame around an opening."""
    lay = lambda o, d: [(*p,d) for p in o]
    o, i = outline(x,y,w,h,r), outline(x1,y1,w1,h1,r1)
    rows_([lay(o,z-low),lay(o,z-.8),lay(outline(x,y,w-1.6,h-1.6,max(r-.8,.4)),z),lay(outline(x1,y1,w1+1.2,h1+1.2,r1+.6),z),lay(i,z-.6)],coat)
    rows_([lay(i,z-.6),lay(i,z-deep)],coat if wall is None else wall)


def stud(x, y, r=3.4, z=3, coat=None):
    """Painted screw with its slot."""
    turned(x,y,[(r*1.35,z-.4),(r*1.3,z+.25),(r*1.08,z+.2)],shroud,20)
    loft([oval(x,y,d,q,q,20) for d,q in ((z-1,r),(z+.9,r),(z+1.5,r*.8))],plate if coat is None else coat)
    with local(x,y,z+1.62,(x*.7+y*1.3)):
        stroke(-r*.62,0,r*.62,0,0,.9,shroud)


def sheet_(x, y, w, h, r=5, holds=None, coat=None, z=3):
    """Enamelled plate on a dark seam, with a screw in each corner or at the given places."""
    rows_([[(*p,z-2.2) for p in outline(x,y,w+2.6,h+2.6,r+1.2)],[(*p,z-2.2) for p in outline(x,y,w-4,h-4,r)]],shroud)
    slab(outline(x,y,w,h,r),plate if coat is None else coat,z,5)
    a, b = w/2-7, h/2-7
    for u,v in [(i*a,j*b) for i in (-1,1) for j in (-1,1)] if holds is None else holds:
        stud(x+u,y+v,z=z)


def words(x, y, title, size=3.2, z=3.3):
    say(x,y,title,size,z)


def bat_(x, y, tip=safety, lean=1, live=None, high=19, z=3):
    """Switch in a steel nut with a red throat, its white end capped with a colour."""
    turned(x,y,[(8.6,z),(8.4,z+.8),(7.6,z+1)],shroud,24)
    turned(x,y,[(7.2,z),(7.2,z+2),(6.2,z+2.8),(5,z+2.6),(4.6,z+1)],rim,28)
    disk(x,y,z+1.6,5,1,violet,24)
    turned(x,y,[(4.6,z+1.6),(3.2,z+4.2),(2,z+4.6)],violet,20)
    def lever_():
        loft([oval(0,0,h,q,q,18) for h,q in ((0,2),(high-7,2.3))],nickel)
        loft([oval(0,0,h,q,q,22) for h,q in ((high-8,2.9),(high-6,3.4),(high,4),(high+1,4.1))],ivory)
        loft([oval(0,0,h,q,q,22) for h,q in ((high+1,4.2),(high+4.4,4.4),(high+6.6,3.9),(high+7.8,2.6),(high+8.2,1))],tip)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2,-lean*.36,'X'):
            lever_()


def push(x, y, mat=ivory, r=5, z=3):
    turned(x,y,[(r+3.4,z),(r+3.2,z+.8),(r+2.6,z+1)],shroud,26)
    turned(x,y,[(r+2.4,z),(r+2.4,z+2.4),(r+1.6,z+3.2),(r+.6,z+3),(r+.3,z+1)],rim,28)
    loft([oval(x,y,h,q,q,26) for h,q in ((z,r),(z+4.6,r),(z+5.6,r*.86),(z+6,r*.5))],mat)


def dial(x, y, r=9, angle=0, live=None, arc=True, z=3):
    """Black skirted knob with a white line, and the white arc of its travel."""
    if arc:
        for i in range(16):
            a, b = 2.2-i*.275, 2.2-(i+1)*.275
            stroke(x-sin(a)*(r+4.6),y+cos(a)*(r+4.6),x-sin(b)*(r+4.6),y+cos(b)*(r+4.6),z+.3,.8,engraving)
    turned(x,y,[(r+2.2,z),(r+2,z+.9),(r+1.2,z+1.1)],shroud,30)
    with part('Switch '+live,x,y,z+2) if live else local(x,y,z+2,angle):
        rows_([[(r*k*(1-(d if i%2 else 0))*cos(i*tau/52),r*k*(1-(d if i%2 else 0))*sin(i*tau/52),h) for i in range(52)] for k,d,h in ((1.06,0,-1),(1.06,0,2),(1,0,2.8),(.92,.08,3.2),(.88,.08,11),(.8,.03,12.6))],dark)
        disk(0,0,12.6,r*.8,1,dark,30)
        disk(0,0,13,r*.5,.6,rubber,24)
        stroke(0,r*.16,0,r*.78,13.1,1.4,ink)
        stroke(0,r*.94,0,r*1.05,2.9,1.4,ink)


def light(x, y, w, h, title, name, rgb=AMBER, size=3.4, z=3):
    """Black push light: its legend is hard to read until it burns."""
    opened(x,y,w+6,h+6,3,x,y,w+.8,h+.8,1.8,z+3.4,3,rubber,shroud,3.4)
    loft([[(*p,z+d) for p in outline(x,y,w-k,h-k,2)] for d,k in ((0,0),(4,0),(5,1.6))],dark,False)
    say(x,y,title,size,z+5.3,bulb(name,rgb))


def rocker(x, y, w, h, lean=.12, z=3):
    """Black rocker with a yellow bar in a white frame at each end."""
    opened(x,y,w+6,h+7,2,x,y,w+1,h+2,1,z+2,2,rubber,shroud,2)
    with local(x,y,z+3,lean,'X'):
        side = [(-h/2,-6),(h/2,-6),(h/2,6),(h/2-3,8.4),(2,6.6),(-2,6.6),(-h/2+3,8.4),(-h/2,6)]
        loft([[(u,v,d) for v,d in side] for u in (-w/2,w/2)],dark,False)
        for s in (-1,1):
            with local(0,s*h*.29,7.75,-s*.13,'X'):
                box(0,0,.7,w*.84,h*.30,1,ink,.6)
                box(0,0,1,w*.60,h*.21,1,safety,.4)


def star(x, y, r, turn, z):
    for a,k in ((turn,1.1),(turn+tau/2-.8,1),(turn+tau/2+.8,1)):
        stroke(x+sin(a)*r*.05,y-cos(a)*r*.05,x-sin(a)*r*k,y+cos(a)*r*k,z,.8,ink)


def cap(x, y, w, h, turn, z):
    """Black key of the small display with its white mark."""
    opened(x,y,w+3.6,h+3.6,2.2,x,y,w+1,h+1,1.6,z+.8,1.6,olive,shroud,1)
    loft([[(*p,z+d) for p in outline(x,y,w-k,h-k,1.6)] for d,k in ((-1,0),(2,0),(2.7,1.2))],dark,False)
    star(x,y,2.6,turn,z+2.9)


def toothed(x, y, r, z, long, n=18):
    """Knob with teeth like those of a gear."""
    turned(x,y,[(r+1.6,z),(r+1.4,z+1.6),(r*.8,z+1.8)],rubber,28)
    rows = []
    for d,k,deep in ((1.6,1,.22),(long*.5,1,.22),(long-1.4,.96,.2),(long,.82,.1)):
        rows.append([(x+r*k*(1-(deep if j in (2,3) else 0))*cos((i+t)*tau/n),y+r*k*(1-(deep if j in (2,3) else 0))*sin((i+t)*tau/n),z+d) for i in range(n) for j,t in enumerate((-.27,.02,.12,.60))])
    rows_(rows,rim)
    loft([oval(x,y,z+d,q,q,26) for d,q in ((long-.6,r*.84),(long+.4,r*.62),(long+2,r*.58),(long+2.6,r*.44))],dark)


# --- Boards beside the knees ----------------------------------------------------------------
for s in (-1,1):
    with board(s):
        a, b = sorted((s*INNER,s*OUTER))
        box((a+b)/2,-LONG/2+14,0,b-a,LONG+30,9,shell,2)
        for i in range(8):
            stud(s*(INNER+6),-10-i*22,2.4,0,shell)
    with deck():
        a, b = sorted((s*INNER,s*OUTER))
        box((a+b)/2,(482+BACK)/2,0,b-a,482-BACK,9,shell,2) # Under the foot of the board.
        for i in range(17):
            stud(s*(INNER+6),440-i*52,2.4,0,shell)
    # Side of the console down to the floor, with its stiffeners, and the black curtain that
    # hangs from it.
    side = [(s*INNER,y,z) for y,z in ((620,HIGH+10),(462,DECK-4),(BACK,DECK-4),(BACK,-925),(620,-925))]
    plank(side if s < 0 else side[::-1],shell)
    for y in (60,-210):
        with local(s*(INNER-1),y,-757):
            box(0,0,150,5,26,300,shell,1)
            for z in (-120,-40,40,120):
                with local(-s*2.6,0,z,-s*tau/4,'Y'):
                    stud(0,0,3.4,0,shell)
    top_edge = lambda y: max(min(HIGH-8,HIGH-8-(FAR-y)*.84),DECK-14)
    folds = []
    for i in range(101):
        y = 600-i*3.8
        w = cos(i*tau/5.2)+.4*cos(i*tau/13+1)
        top = top_edge(y)
        folds.append([(s*(INNER-4-1.4*w),y,top),(s*(INNER-7-3.6*w),y,top-60),(s*(INNER-9-5.4*w),y,-760),(s*(INNER-10-4.6*w),y,-850),(s*(INNER-13-3*w),y,-915)])
    first, n = len(vertices), 5
    for row in folds:
        vertices.extend(Vector(p) for p in row)
    for i in range(len(folds)-1):
        for j in range(n-1):
            p = first+i*n+j
            ids = (p,p+1,p+n+1,p+n)
            face(ids if s > 0 else ids[::-1],curtain,True)
    hem = [(s*(INNER-2.4),602,HIGH-7),(s*(INNER-2.4),466,DECK-12),(s*(INNER-2.4),220,DECK-12)]
    for a,b in zip(hem,hem[1:]): # Strip and screws that hold it.
        a, b = Vector(a), Vector(b)
        loft([[p+Vector((s*u,0,v)) for u,v in ((1,-5),(-3,-5),(-3.6,-4),(-3.6,4),(-3,5),(1,5))][::-s] for p in (a,b)],shell,False)
        n = round((b-a).length/44)
        for k in range(n):
            p = a.lerp(b,(k+.5)/n)
            with local(p.x-s*3.6,p.y,p.z,-s*tau/4,'Y'):
                stud(0,0,2.6,0,steel)
    # Well ahead of the console: its side with the frames and the lines that run forward.
    side = [(s*INNER,y,z) for y,z in ((616,-925),(1004,-925),(1004,-400),(616,-400))]
    plank(side if s < 0 else side[::-1],shell)
    for y in (700,800,900):
        box(s*(INNER-4),y,-440,9,14,470,shell,1)
    for k in range(3):
        tube(arc([(s*(262-k*9),650+k*40,-430),(s*(258-k*9),660+k*40,-600),(s*(262-k*8),690+k*50,-760),(s*(256-k*8),760+k*60,-912)],6),4.6-k*.5,rubber if k%2 else steel,12)
# The end of the well, with the frame that crosses it and the feet of the pedals' arms.
plank([(-280,1000,-925),(280,1000,-925),(280,1000,-400),(-280,1000,-400)],shell)
for z in (-830,-700,-560):
    box(0,990,z,546,16,26,shell,2)
for x in (-240,-90,90,240):
    box(x,992,-400,22,12,520,shell,2)
plank([(-280,1004,-398),(280,1004,-398),(280,640,-398),(-280,640,-398)],shroud)

# --- Left board -------------------------------------------------------------------------------
with board(-1):
    # Small display: its frame, the window at the bottom, the keys around it.
    X, Y = -343.5, -72
    top = 9
    rows_([[(*p,1) for p in outline(X,Y,123,150,7)],[(*p,1) for p in outline(X,Y,110,138,7)]],shroud)
    opened(X,Y,119,146,6,X,Y+4,95,117,2,top,6,olive,shroud,12)
    opened(X,Y+4,95.4,117.4,2,X,Y+4,90.4,112.4,1.4,top-1.6,4,rubber,shroud,4)
    box(X,Y+4,top-3.6,94,116,1,shroud,1)
    screen('SMALL',X,Y+4,top-3.2,90,112,shroud)
    for i in range(6):
        cap(X-41+i*16.4,Y+67.8,8.6,5.8,tau/2,top-.4)
        for side_ in (-1,1):
            cap(X+side_*53.6,Y+50-i*18.2,5.8,8.6,side_*tau/4,top-.4)
    for i in range(4):
        cap(X-10+i*17,Y-63.6,8.6,6.4,0,top-.4)
    toothed(X-41,Y-61.6,8,top,10)
    for u in (-54.6,54.6):
        for v in (-68,68):
            small(X+u,Y+v,2,top)
    light(-425,-50,27,12,'СОЛС\nВКЛ','LASER',GREEN,3)

    # Emergency extension of the gear, under its clear guard.
    sheet_(-441,-102,90,76,6,((-38,31),(38,31),(-38,-31),(38,-31)))
    words(-448,-70.6,'АВАР\nВЫПУСК ШАССИ',3)
    opened(-459,-97,37,36,4,-459,-97,30,29,3,6.4,9,rubber,shroud,4)
    loft([[(-459+u,-97+v,d) for u,v in ((-9,-11),(9,-11),(9,11),(-9,11))] for d in (-2,8)],red,False)
    with local(-456,-95,9,.22,'X'):
        box(0,0,3,15,18,4,ivory,1.4)
    first = len(faces)
    loft([[(*p,d) for p in outline(-459,-97,31-k,30-k,3)] for d,k in ((6,0),(18,1),(19,2.4))],clear,False)
    words(-416,-79,'ОТКЛ',2.7)
    words(-415,-93.6,'ВЫПУСК\nСТВОРОК',2.5)
    words(-415,-111,'ВЫПУСК\nОПОР',2.5)
    for v in (-86,-104):
        for a,b in (((-435.4,v+4),(-435.4,v-3)),((-435.4,v-3),(-437.6,v)),((-435.4,v-3),(-433.2,v))):
            mark(*a,*b,.8)
    words(-467,-128,'РЕЗЕРВ\nПОДСИСТЕМА',2.5)
    words(-424,-128,'РЕЖИМ\nАВТОТОРМОЗ',2.5)
    rocker(-466,-155,13,27)
    dial(-430,-155,8,.5,arc=False)
    for i in range(9):
        a, b = 1.3-i*.32, 1.3-(i+1)*.32
        mark(-430-sin(a)*13.6,-155+cos(a)*13.6,-430-sin(b)*13.6,-155+cos(b)*13.6,.7)
    for a,w in ((1.25,'ОТКЛ'),(.42,'СЛАБ'),(-.42,'НОРМ'),(-1.25,'МАКС')):
        words(-430-sin(a)*(20.6 if abs(a) > 1 else 21),-155+cos(a)*18.4,w,2.1)
    # Red lever of the emergency brake at the inboard edge.
    loft([oval(-279,-128+d,8,q,q,20) for d,q in ((0,.1),(0,.2))],shroud)
    box(-280,-140,8,13,44,8,rubber,3)
    curve = arc([(-279,-151,8),(-279,-150,30),(-277.6,-141,50),(-276.4,-131,68),(-277.6,-124,82),(-280,-121,91)],6)
    rows = []
    for i,p in enumerate(curve):
        t = i/(len(curve)-1)
        d = (curve[min(i+1,len(curve)-1)]-curve[max(i-1,0)]).normalized()
        u = Vector((1,0,0)); v = d.cross(u).normalized(); u = v.cross(d)
        w, h = 7.2*(1-.35*max(0,t-.8)/.2)*(.7+.3*min(1,t*6)), 4.6*(1-.3*max(0,t-.8)/.2)
        rows.append([p+u*w*cos(k*tau/28)+v*h*sin(k*tau/28) for k in range(28)])
    rows.append([curve[-1]+(p-curve[-1])*.4+(curve[-1]-curve[-2]).normalized()*2.4 for p in rows[-1]])
    loft(rows,red)

# --- Left deck ----------------------------------------------------------------------------------
with deck():
    # Strip beside the seat.
    sheet_(-316,410,74,84,5)
    words(-316,441,'УПРАВЛЕНИЕ\nКОЛЕСОМ',2.8)
    opened(-316,415,26,34,3,-316,415,19,27,2,4.4,3,rubber,shroud,2)
    bat_(-316,415,safety,1,z=2)
    words(-316,391,'СТОЯН ТОРМОЗ',2.4)
    words(-316,376,'ВКЛ',2.4)
    sheet_(-316,312,74,104,5)
    words(-316,352,'ПРОТИВООБЛЕДЕН',2.6)
    mark(-346,345,-286,345)
    opened(-316,325,35,31,3,-316,325,25,22,2.4,8,6,rubber,shroud,6)
    loft([[(*p,d) for p in outline(-316,325,24-k,21-k,2.4)] for d,k in ((1,0),(6,0),(7,2))],bulb('ANTI ICE',GREEN,.3),False)
    for i,c in enumerate('АВТ'):
        words(-342,331-i*6,c,2.8)
    for i,c in enumerate('РУЧ'):
        words(-290,331-i*6,c,2.8)
    mark(-346,304,-286,304)
    words(-316,298.6,'РЕЖИМ ДВИГАТЕЛЯ',2.6)
    bat_(-332,277,safety,1)
    words(-332,290.6,'БОЕВ',2.2)
    words(-332,263.6,'УЧЕБН',2.2)
    dial(-300,277,7,-.5)
    # Parking brake: the lever that the start-up uses.
    sheet_(-316,206,74,98,5)
    words(-316,246,'СТОЯНОЧНЫЙ\nТОРМОЗ',2.8)
    bat_(-316,212,red,1,'BRAKE',24)
    words(-316,230,'ЗАТОРМ',2.4)
    words(-316,195,'РАСТОРМ',2.4)
    for i,(t,mat) in enumerate((('СВЯЗЬ',ivory),('СПО',sky),('АРК',ivory))):
        push(-338+i*22,178,mat,3.8)
        words(-338+i*22,166.4,t,2.1)
    # Quadrant of the throttles: ribbed black tracks between blue cheeks.
    for x0,x1,h,reach,mat in ((-484,-476,28,128,shell),(-453,-429,28,127,shell),(-407,-383,28,127,shell),(-368,-360,28,128,shell),(-475,-361,23,125,dark)):
        profile = [(330+reach*cos(tau/2*i/40),2+h*sin(tau/2*i/40)) for i in range(41)]
        loft([[(x+d*(1 if x == x0 else -1),330+(y-330)*(1-k),z-k*30) for y,z in profile] for x,d,k in ((x0,0,.012),(x0,1,0),(x1,1,0),(x1,0,.012))],mat,False)
    crown = lambda y, h: 2+h*max(0,1-((y-330)/125)**2)**.5
    for a,b in ((-476,-453),(-429,-407),(-383,-368)): # Ribs across the tracks.
        for i in range(43):
            y = 330-116+i*232/42
            k = (y-330)/125
            with local((a+b)/2,y,crown(y,23),atan2(-23*k/(1-k*k)**.5/125,1),'X'):
                box(0,0,1.1,b-a-1,2.6,2,rail,.5)
    for a in (-441,-395.6): # Slots with their brushes; the levers come out of them.
        for i in range(150):
            y = 236+i*1.26
            z = crown(y,28)
            for side_ in (-1,1):
                p, q = Vector((a+side_*4.6,y,z+.6)), Vector((a+dice.uniform(-1,1),y+dice.uniform(-1,1),z+1.6+dice.uniform(-.4,.4)))
                f = len(vertices)
                vertices.extend(frame_() @ v for v in (p-Vector((0,.6,0)),p+Vector((0,.6,0)),q+Vector((0,.4,0)),q-Vector((0,.4,0))))
                face((f,f+1,f+2,f+3) if side_ > 0 else (f+3,f+2,f+1,f),bristle)
    for y,t in ((420,'ФОРС'),(334,'МАКС'),(262,'МГ')):
        k = (y-330)/127
        for x in (-418,):
            with local(x,y,crown(y,28.6)+.3,atan2(-28*k/max(.2,(1-k*k)**.5)/127,1),'X'):
                say(0,0,t,2.7,.2)
    sheet_(-424,146,132,64,5)
    words(-424,171,'РУД',3.4)
    for i,t in enumerate(('ЛЕВ ДВИГ','ПРАВ ДВИГ','АВТОМАТ')):
        bat_(-464+i*40,146,safety,(1,1,-1)[i])
        words(-464+i*40,125,t,2.3)
    # Behind: oxygen, plugs and blank plates.
    sheet_(-381,56,206,104,6)
    words(-420,97,'КИСЛОРОД',3.4)
    z = instrument(-440,54,21,0,3)
    for i in range(16):
        with local(-440,54,z+.2,2.2-i*.29):
            stroke(0,19,0,15 if i%5 == 0 else 17,0,.8,ink)
    with local(-440,54,z+.6,-1.2):
        loft([[(u,v,d) for u,v in ((-1,-4),(1,-4),(.7,12),(0,15.6),(-.7,12))] for d in (0,.6)],ink,False)
    say(-440,46,'КПА',2.6,z+.2)
    for i,t in enumerate(('100%','СМЕСЬ','АВАР')):
        bat_(-390+i*34,60,(safety,ivory,red)[i],1)
        words(-390+i*34,40,t,2.5)
    sheet_(-381,-70,206,130,6)
    for i in range(12):
        x, y = -436+i%6*22, -50-i//6*30
        turned(x,y,[(9,3),(9,8),(7.6,9.4),(6,8.6),(5.6,6)],rubber,26)
        disk(x,y,7.4,5.8,3,nickel,20)
        disk(x,y,7.8,2.6,1,shroud,14)
    words(-381,-20,'РАЗЪЕМЫ  КОНТРОЛЯ',3)
    sheet_(-381,-230,206,170,6)
    for i in range(5):
        x = -446+i*32
        opened(x,-230,12,128,5,x,-230,7,122,3.4,3.6,5,plate,shroud,3)
    sheet_(-381,-388,206,126,6)

# --- Right board ------------------------------------------------------------------------------
with board(1):
    sheet_(303,-14,56,36,5,((-22,12),(22,12)))
    words(303,-15,'СЛИВ\nТОПЛИВА',3.4)
    rocker(300,-51,12,29)
    for x,y,t,name,rgb in ((345,-7,'ЛЕВ\nГЕНЕР','L GEN',AMBER),(382,-7,'ОТКАЗ\nКСУ','CONTROL LAW',AMBER),(345,-27.6,'ПРАВ\nГЕНЕР','R GEN',AMBER),(382,-27.6,'РЕЗЕРВ\nСДУ','STANDBY LAW',AMBER),(345,-48.2,'ТОПЛ\n1500','FUEL LOW',RED)):
        light(x,y,29,12.6,t,name,rgb,3)
    # Accelerators of the inertial start.
    sheet_(357,-94,160,42,5,((-74,14),(-74,-14),(74,14),(74,-14)))
    slab(outline(374,-94,110,34,4),plate,4.6,3)
    # Red guard, sprung at its lower end.
    opened(301,-94,20,32,2,301,-94,15,27,1.4,4.4,2,rubber,shroud,2)
    side = [(-13,3),(13,3),(13.6,8),(10,16),(3,19),(-6,17),(-12,11)]
    loft([[(301+u*7,-94+v,d) for v,d in side] for u in (-1,1)],red,False)
    for i,c in enumerate('УСКОР'):
        say(326,-81.6-i*6.2,c,2.5,4.9)
    stroke(332,-80,332,-108,4.9,.7,engraving)
    for x,up_,low in ((348,'АКТИВ','ПАССИВ'),(374,'СТОП',''),(402,'РУЧН','АВТ')):
        say(x,-81.4,up_,2.4,4.9)
        if low:
            say(x,-107,low,2.4,4.9)
    bat_(348,-94,nickel,-1,high=13,z=4.6)
    push(374,-94,ivory,4.4,4.6)
    bat_(402,-94,safety,-1,high=13,z=4.6)
    say(419,-94,'П/АВТ',2.1,4.9)
    # Radio.
    rows_([[(*p,.8) for p in outline(356,-143,161,51,4)],[(*p,.8) for p in outline(356,-143,150,40,4)]],shroud)
    slab(outline(356,-143,157,47,3),dark,8,9)
    for x in (283,429):
        for y in (-125,-161):
            small(x,y,2.2,8)
    opened(342,-130,64,20,2,342,-130,56,15.4,1.4,9.4,3,rubber,shroud,2)
    box(342,-130,8.2,58,17,1,shroud,1)
    screen('RADIO',342,-130,8.5,54,14,shroud)
    def halo(x, y, r):
        rows_([oval(x,y,8.3,r+.5,r+.5,30),oval(x,y,8.3,r-.5,r-.5,30)],engraving)
    for x,y,t in ((294,-131,'КОМП'),(391,-131,'ТЛГ'),(294,-153,'ЗАП'),(316,-153,''),(338,-153,'ЧАСТОТА'),(360,-153,''),(384,-153,'КОНТР')):
        halo(x,y,6.8)
        loft([oval(x,y,h,q,q,24) for h,q in ((8,5),(12.4,4.8),(13.6,4))],nickel if y > -140 or 300 < x < 370 else ivory)
        if y < -140 and 300 < x < 370:
            stroke(x,y,x+2.6,y+2.6,13.8,.9,rubber)
            for a,b in (((x,-145.6),(x,-143)),):
                stroke(*a,*b,8.4,.7,engraving)
        if t:
            say(x,y+(10 if y > -140 else -10),t,2.1,8.3)
    stroke(316,-143,360,-143,8.4,.7,engraving)
    at = (414,-143)
    toothed(*at,9.4,8,9,14)
    for i in range(20):
        a = i*tau/20
        say(at[0]-sin(a)*15.6,at[1]+cos(a)*15.6,str(20-i),1.8,8.3)
    # Strip at the wall: inertial platforms and the red handle that throws off the canopy.
    sheet_(464,-100,46,150,5,((-17,68),(17,68),(-17,-68),(17,-68)))
    words(462,-34,'ОСОБЫЙ\nПЕРИОД',2.4)
    opened(457,-55,20,26,2,457,-55,14,19,1.6,6,6,rubber,shroud,4)
    box(457,-51,9,11,8,8,dark,2)
    words(453,-88,'КВИТ',2.6)
    push(453,-101,ivory,4)
    words(462,-132.6,'БИНС 1',2.6)
    bat_(460,-148,ivory,0,high=13)
    words(462,-163.6,'БИНС 2',2.6)
    for i,c in enumerate('АВТ'):
        words(479,-142-i*6,c,2.3)
    curve = [Vector(p) for p in ((470.4,-27,12),(470,-33,30),(469.6,-42,40),(469.4,-50,42.6),(469,-114,42.6),(469.4,-124,38),(470.6,-133,27),(471,-136,16))]
    rows = []
    for i,p in enumerate(curve):
        d = (curve[min(i+1,len(curve)-1)]-curve[max(i-1,0)]).normalized()
        n = Vector((1,0,0)).cross(d).normalized()
        n = n if n.z+n.y*.01 > 0 or i == 0 else -n
        n = Vector((1,0,0)).cross(d).normalized()*(-1)
        rows.append([p+Vector((u,0,0))+n*v for u,v in ((-9,-5),(9,-5),(10,-4),(10,4.6),(8.6,6),(-8.6,6),(-10,4.6),(-10,-4))])
    area = (rows[3][1]-rows[3][0]).cross(rows[3][2]-rows[3][0]).dot(curve[4]-curve[3])
    loft(rows if area > 0 else [r[::-1] for r in rows],red,False)
    box(470,-27,14,26,16,12,rim,2)
    rod((456,-27,16),(484,-27,16),3.4,nickel,14)
    box(471,-138,10,22,10,8,rubber,2)
    loft([[(*p,d) for p in outline(469.2,-82,13,60,1.4)] for d in (48,49)],ink,False)
    with local(469.2,-82,49.2), local(0,0,0,-tau/4):
        say(0,0,'СБРОС   ФОНАРЯ',4.6,.1,rubber)

# --- Right deck ---------------------------------------------------------------------------------
with deck():
    sheet_(381,424,206,62,5)
    mark(328,448,328,400,.8)
    words(302,446,'ЗАХВАТ\nСВОЙ',2.9)
    bat_(302,422,safety,1)
    words(302,402.6,'ЧУЖОЙ',2.6)
    words(392,448.6,'КРЭП',3.7)
    words(360,439.6,'СПО ЗВУК',2.5)
    dial(360,417,9,.7)
    words(430,439,'ИЗЛУЧЕНИЕ\nРАЗРЕШЕНО',2.7)
    bat_(430,419,safety,1)
    words(430,399.6,'ЗАПРЕЩЕНО',2.5)
    # Lights of the cockpit.
    sheet_(381,332,206,114,5)
    words(364,382.4,'О С В Е Щ Е Н И Е',4.6)
    for x,t in ((302,'ЛЕВ БОРТ'),(338,'ДОСКА'),(376,'ПРАВ БОРТ')):
        words(x,371.4,t,2.4)
        dial(x,353,8,.9)
    dial(438,346,13,-.6)
    words(438,369.6,'ПРИЕМНИК',2.5)
    words(304,328.6,'ЗАЛИВ СВЕТ',2.4)
    dial(304,307,9.5,live='FLOOD')
    words(346,328.6,'ОНВ',2.6)
    dial(346,307,9.5,live='NVG')
    words(325,286.4,'ДЕНЬ            НОЧЬ',2.2)
    words(390,328,'ТАБЛО',2.5)
    push(390,309,nickel,5)
    words(390,294,'ДЕНЬ',2.4)
    words(436,318.6,'КОНТР ЛАМП',2.4)
    push(436,302,ivory,5.6)
    # Power and engines.
    sheet_(304,213,50,114,5)
    words(304,250,'ВСУ',3.2)
    opened(304,216,42,46,4,304,216,31,35,3,12,9,rubber,shroud,10)
    loft([[(*p,d) for p in outline(304,216,30-k,34-k,3)] for d,k in ((2,0),(9,0),(10,2.4))],dark,False)
    words(304,184.6,'СТОП',2.7)
    opened(304,171,34,15,3,304,171,28,9,2,6,4,rubber,shroud,4)
    loft([[(*p,d) for p in outline(304,171,27-k,8.4-k,2)] for d,k in ((1,0),(4.6,0),(5.4,1.4))],dark,False)
    sheet_(409,213,150,114,5,((-68,50),(68,50),(-68,-50),(68,-50)))
    words(389,265,'ГЕН ТОКА     ПРЕОБР',2.5)
    for i,t in enumerate(('ЛЕВ','ПРАВ','1','2')):
        words(350+i*26,257.6,t,2.3)
        bat_(350+i*26,241,sky,1,'POWER' if i == 2 else None,15)
    words(460,257.6,'АККУМ',2.4)
    bat_(462,241,red,1,'BATT',20)
    mark(342,226,476,226)
    words(384,219.6,'ЗАПУСК ДВИГАТЕЛЕЙ',2.7)
    bat_(362,197,sky,1,'START',22)
    words(362,179.6,'ОТКЛ',2.3)
    words(381,205,'ВКЛ',2.3)
    for i,t in enumerate(('ЛЕВ','ПРАВ')):
        push(408+i*28,198,sky,5)
        words(408+i*28,184.6,t,2.3)
    words(462,212,'ПРОКРУТ',2.2)
    bat_(462,193,ivory,-1,high=15)
    # Course selector with its own figures.
    rows_([[(*p,.8) for p in outline(381,120,210,64,4)],[(*p,.8) for p in outline(381,120,198,52,4)]],shroud)
    slab(outline(381,120,206,60,3),dark,8,9)
    for x in (283,479):
        for y in (96,144):
            small(x,y,2.4,8)
    say(352,142,'АЗИМУТ',3.2,8.3)
    say(326,133,'ОТ',2.8,8.3)
    say(378,133,'НА',2.8,8.3)
    opened(352,113,92,29,2.4,352,113,82,23,1.6,9.6,3,rubber,shroud,2)
    box(352,113,8.2,84,25,1,shroud,1)
    screen('AZIMUTH',352,113,8.6,80,22,shroud)
    dial(428,118,11,.3,z=8)
    say(458,139,'КАНАЛ',2.5,8.3)
    for y in (106,126):
        push(462,y,ivory,4,8)
    # Behind: breakers, map case.
    sheet_(381,24,206,116,6)
    for i in range(24):
        x, y = 296+i%8*24, 59-i//8*31
        turned(x,y,[(6.6,3),(6.6,4.6),(5.6,5.6),(4.4,5.2)],rim,22)
        loft([oval(x,y,h,q,q,20) for h,q in ((3,4),(10,4),(11,3.2))],rubber)
        disk(x,y,11.2,2.6,.6,ink if i%5 else safety,14)
        words(x,y-12,('НАВ','РСБН','СУО','СПО','РЛС','ОЛС','СВЗ','КИС')[i%8],2)
    sheet_(381,-130,206,170,6)
    loft([[(*p,d) for p in outline(381,-130,152-k,132-k,10)] for d,k in ((3,0),(28,0),(31,3),(32,7))],curtain,False)
    for x in (331,431):
        box(x,-190,33.6,16,34,5,webbing,1)
        box(x,-176,35,20,10,3,nickel,2)
    sheet_(381,-324,206,192,6)

# --- Floor and pedals ----------------------------------------------------------------------------
box(0,560,-905,184,860,10,shell,2)
for s in (-1,1):
    x0, x1 = sorted((s*90,s*277))
    loft([[(x,y,z) for x,y in ((x0+k,BACK+k),(x1-k,BACK+k),(x1-k,996-k),(x0+k,996-k))] for z,k in ((-912,0),(-908.6,0),(-908,.6))],floor,False)
    for i in range(12):
        for x in (100,252):
            with local(s*x,118+i*72,-908):
                stud(0,0,4,0,rubber)
    for y in (190,404,640,860): # Joints of its plates.
        stroke(s*94,y,s*264,y,-907.8,1.6,shroud)
    for x in (140,178,216): # Ribs where the heels rest.
        for i in range(4):
            box(s*x,560+i*16,-905,30,5,4,rubber,1)
    # Pedal: a black plate with ribs, its strap, and the arm that holds it.
    with local(s*165,742,-742,.42,'X'):
        loft([[(*p,d) for p in outline(0,0,98-k,150-k,10)] for d,k in ((-8,0),(-1,0),(0,2))],steel,False)
        loft([[(*p,d) for p in outline(0,6,84-k,112-k,6)] for d,k in ((-2,0),(2.6,0),(3.4,1.6))],rubber,False)
        for i in range(9):
            box(0,-40+i*11.4,5.4,78,4.4,3,rubber,1)
        box(0,-66,16,98,12,26,steel,2)
        tube(bent([(-46,-20,-2),(-46,-16,34),(46,-16,34),(46,-20,-2)],20,6),5,webbing,12)
    tube([(s*165,752,-790),(s*165,800,-850),(s*165,840,-905)],11,steel,18)


def throttles():
    """Two broad black grips with their thumb switches."""
    for name,x in (('L',-441),('R',-395)):
        with part('Throttle '+name,x,330,DECK-6):
            box(0,0,84,6.4,26,84,rail,2)
            shape = lambda k: [oval(0,y,z,a*k,b*k,44,.64) for z,y,a,b in ((72,2,11,20),(74,2,15,28),(80,2,18.6,36),(92,3,20.4,42),(104,3,20.8,43),(116,2,20.6,42.4),(126,-2,19.4,37),(134,-7,15,27),(139,-10,9,15),(140.4,-11,3,5))]
            loft(shape(1),grip)
            loft([oval(0,y,z,a,b,44,.64) for z,y,a,b in ((102,2.4,21,43.4),(102.6,2.4,21.5,43.9),(104.6,2.4,21.5,43.9),(105.2,2.4,21,43.4))],rubber)
            for i in range(7): # Ridges under the fingers.
                with local(0,42.6-i*.6,90-i*2.2):
                    box(0,0,1,26,3,2,rubber,.8)
            # Lever that lifts over the stop.
            loft([[(u,v,z) for u,v in ((-10,38),(10,38),(10,54),(-10,54))] for z in (84,87)],steel,False)
            loft([[(u,v,z) for u,v in ((-10,51),(10,51),(10,54),(-10,54))] for z in (87,108)],steel,False)
            if name == 'R':
                with local(19.6,0,108,tau/4,'Y'):
                    turned(-10,14,[(9.4,-2),(9.4,2),(8,3.6),(6.8,3)],rim,28)
                    loft([oval(-10,14,z,r,r,26) for z,r in ((0,5.4),(8,5.6),(9.4,7),(12.4,7),(13.6,5),(14,2))],rubber)
                    turned(8,6,[(8,-2),(8,1.6),(7,2.8),(6,2.4)],rim,26)
                    loft([oval(8,6,z,r,r,24) for z,r in ((0,5.4),(5.4,5.2),(7,3.4))],red)
                    loft([[(u,v,z) for u,v in rounded([(-10,-24),(2,-24),(2,-8),(-10,-8)],3)] for z in (-2,5)],rubber,False)
                    for i in range(4):
                        box(-4,-21+i*3.6,6.4,9,1.6,2,rail,.4)
            else:
                with local(0,-30,121,.8,'X'):
                    turned(0,0,[(10,-4),(10,7),(8.6,8.6),(7,8)],rim,30)
                    loft([oval(0,0,z,r,r,26) for z,r in ((4,6),(12,7),(14.6,6),(15.6,3))],rubber)


def stick():
    """The tall black grip: a broad head with its hats and coloured buttons, and the brake lever."""
    with local(0,440,-905):
        # Stepped rubber boot in its frame.
        loft([[(*p,z) for p in rounded([(-108-k,-132-k),(108+k,-132-k),(108+k,128+k),(-108-k,128+k)],22,6)] for z,k in ((-6,2),(3,2),(4.4,0))],shell,False)
        for u in (-98,98):
            for v in (-120,-4,116):
                stud(u,v,4,4.4,shell)
        steps, rows = 6, []
        for i in range(steps):
            t, u = i/steps, (i+1)/steps
            a, b = 96-44*t, 118-58*t
            c, d = 96-44*u, 118-58*u
            z = 4+i*9.6
            rows += [oval(0,0,z,a,b,56,.86-.02*i),oval(0,0,z+6,a-.6,b-.6,56,.86-.02*i),oval(0,0,z+8,a-2.4,b-2.4,56,.86-.02*i),oval(0,0,z+8.4,c+3,d+3,56,.86-.02*i),oval(0,0,z+8.2,c+1,d+1,56,.86-.02*i)]
        rows += [oval(0,0,62,50,57,56,.76),oval(0,0,70,46,50,56,.86),oval(0,0,74,42,45,56)]
        loft(rows,rubber)
        loft([oval(0,0,z,r,r,44) for z,r in ((66,46),(76,47.6),(80,47.6),(88,46),(90,41),(98,38),(100,36))],shell)
        for i in range(8):
            a = i*tau/8+.2
            with local(43.6*cos(a),43.6*sin(a),88.6):
                stud(0,0,2.2,0,steel)
        with part('Stick',0,0,40), local(0,0,-40):
            loft([oval(0,y,z,r,r,36) for z,r,y in ((80,34,0),(112,33,0),(116,34.6,0),(122,34.6,0),(126,31,1),(150,30,3))],shell)
            loft([oval(x,y,z,a,b,52,p) for z,x,y,a,b,p in
                ((144,0,3,31,33,.8),(147,0,3,33.6,35.6,.8),(168,0,4,33.6,35.6,.78),(171,0,4,32.6,34.6,.78),(196,1,6,32,34,.76),(216,2,7,33,33,.76),(226,2,8,29,29.6,.76),(236,2,8.4,25.4,27.4,.78),(250,2,9,22.4,25.4,.8),(276,1.6,10,21.2,25,.8),(300,1,11,21,25,.8),(324,.6,12.4,21,25.4,.78),(340,0,14,22,26,.76),(354,-1.2,16,25,28.4,.74),(366,-2.8,17.6,30,31,.72),(382,-5,19,38,33,.7),(396,-6.2,21,43,34,.7),(410,-7,23,46,33.6,.7),(424,-8,26,46.4,31,.7),(434,-8,29.6,44,27,.7),(442,-8,32.4,38,20.6,.72),(447,-8,34.4,29,13,.76),(450,-8,35.4,14,6,.9))],grip)
            # Joint of its two shells.
            for z in (196,250,300,340):
                pass
            # Lever of the wheel brakes along the front, trigger, and the rest for the little finger.
            path = arc([(-32,14,204),(-43,8,236),(-49,8,280),(-48,10,316),(-42,14,344)],6)
            rows = []
            for i,p in enumerate(path):
                d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
                u = Vector((0,1,0)); u = (u-d*u.dot(d)).normalized(); v = d.cross(u)
                k = min(1,(i+1)/4,(len(path)-i)/3)
                rows.append([p+u*8*k*cos(q*tau/16)+v*3.6*k*sin(q*tau/16) for q in range(16)])
            loft(rows,rail)
            rod((-36,14,206),(-20,10,200),4.4,nickel,16)
            loft([oval(7+u,36+v,z,a,b,24,.8) for z,u,v,a,b in ((336,0,0,5,4),(342,1,9,7,7),(354,1,12,7.6,8),(366,0,8,7,7),(376,-1,0,5,5))],rubber)
            loft([[(x,y,z) for x,y in rounded([(-26,-40),(30,-40),(34,-10),(-30,-10)],10)] for z in (219,221,229,231)],grip,False)
            # Head: it faces the pilot, leaning back.
            with local(-8,2,406,1.12,'X'):
                loft([oval(0,0,z,a,b,44,.6) for z,a,b in ((-16,46,36),(-3,47.6,37.6),(3,47,37),(6,45,35),(8,41,31))],grip)
                # Red button at the upper left, grey one at the upper right.
                for x,y,mat,r in ((-24,18,red,8.6),(27,20,ivory,8.6)):
                    turned(x,y,[(r+4.4,2),(r+4.4,11),(r+3.4,12.4),(r+1.4,12.2),(r+.6,9)],rubber,32)
                    turned(x,y,[(r+1.5,11),(r+1.5,13.6),(r+.8,14),(r+.4,12)],rim,30)
                    loft([oval(x,y,z,q,q,30) for z,q in ((10,r),(19,r),(21,r*.93),(22.4,r*.72),(23,r*.4))],mat)
                # Trim hat in the middle and the large one at the lower left.
                rows = []
                for i in range(6):
                    r, z = 14-i*1.9, 8+i*1.7
                    rows += [oval(3,8,z,r,r,36),oval(3,8,z+1.3,r-.3,r-.3,36),oval(3,8,z+1.6,r-1.2,r-1.2,36)]
                loft(rows,rubber)
                turned(-20,-18,[(18,2),(18,12),(17,14),(15.4,14),(14.8,12.6)],rubber,40)
                rows = []
                for i in range(6):
                    r, z = 14.6-i*2.1, 11+i*1.6
                    rows += [oval(-20,-18,z,r,r,36),oval(-20,-18,z+1.2,r-.3,r-.3,36),oval(-20,-18,z+1.5,r-1.3,r-1.3,36)]
                loft(rows,rail)
                loft([oval(-20,-18,z,r,r,20) for z,r in ((18,2.8),(24,2.6),(25.4,1.6))],nickel)
                # Rocker at the lower right.
                loft([[(x,y,z) for x,y in rounded([(17,-23),(35,-23),(35,3),(17,3)],4)] for z in (4,13)],rubber,False)
                for i in range(6):
                    box(26,-19+i*3.7,14.6,13,1.7,3,rail,.4)
                with local(0,0,.3):
                    say(-24,33.6,'ОТКЛ САУ',2.4,8)
                    say(6,27.6,'РЕЖИМ',2.2,8)
                    say(29,5.6,'МАРКЕР',1.9,8)
            # White button on the shaft, with its legends.
            with local(-6,-14,316,1.45,'X'):
                turned(0,0,[(9,0),(9,7.4),(8,8.6),(7,8),(6.6,6)],rubber,28)
                loft([oval(0,0,z,r,r,26) for z,r in ((5,6.4),(14,6.4),(16,5),(16.8,2.4))],ivory)
                say(6,27,'ГАШЕТКА СУ',2.2,7)


throttles()
stick()

# Hose of the oxygen mask, from the left console to the pilot.
curve = arc([(-300,40,DECK+4),(-296,62,DECK+30),(-282,98,DECK+54),(-258,116,DECK+58),(-226,106,DECK+36),(-200,76,DECK+10),(-190,52,DECK-8)],9)
fine, rows, u = [], [], None
for a,b in zip(curve,curve[1:]):
    fine += [a.lerp(b,k/2) for k in range(2)]
for i,p in enumerate(fine):
    d = (fine[min(i+1,len(fine)-1)]-fine[max(i-1,0)]).normalized()
    u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
    v = d.cross(u)
    r = 13*(1 if i%4 in (0,1) else .84)
    rows.append([p+(u*cos(k*tau/24)+v*sin(k*tau/24))*r for k in range(24)])
loft(rows,rubber)
turned(-300,40,[(20,DECK+3),(20,DECK+8),(17,DECK+11),(12,DECK+11)],steel,36)

build('Flanker side consoles', str(Path(__file__).with_suffix('.glb')), 'Flanker', lit=True)

"""Su-35S front panel: two large displays, the upper panel under its hood, the wide head-up
display between its posts and the up-front panel at their feet.

Run from repo root in Blender. The panel is drawn flat, 636 mm ahead of the eye, and then
leans back about its middle; live faces keep their own frames.
"""
from functools import partial
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import skin, tube, smooth

front_kit.PRINTED = True

for coat,rgb in [(frame,'4b7084'),(rim,'5b5d55'),(screw,'6f726c'),(panel,'2c2d2a'),(hood,'2a2b2b'),(key,'3a3f42'),(black,'191a19'),(boot,'1b1c1c'),(alloy,'b9b7ac'),(yellow,'dd8f22'),(caution,'8a6a22')]:
    recolor(coat,rgb)
enamel = paint('Cockpit enamel', '4b7084', .11, .08, .55)
grey = paint('Phosphate', '6c706a', .11, .2, .5)
cream = paint('Knobs', 'd8d3bd', .16, .05, .45)
shroud = paint('Shroud', '0b0b0b', .02, .0, .95)
guard = paint('Guards', 'a3191d', .16, .1, .45)
worn = paint('Machined edges', 'a3a49a', .10, .5, .42)
olive = paint('Unit frame', '4d5048', .10, .15, .55)
sage = paint('Olive drab', '58614f', .10, .1, .55)
key_ = paint('Legend caps', '1d1e1d', .1, .0, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
violet = paint('Switch collar', '6b2a35', .1, .2, .45)
amber = paint('Lens', 'a8924a', .3, .0, .2)
bronze = paint('Brass', '8d7040', .1, .6, .4)
disk_ = paint('Side panels', '6f7a74', .1, .1, .6)
hose = paint('Rubber', '54595a', .05, .0, .6)
GREEN, AMBER, RED = '3fae5e', 'ee9a2a', 'e0402c'
PANEL, HINGE, LEAN = 636, 338, radians(14)
steel = partial(phillips, color=screw)


# --- Small parts ------------------------------------------------------------------------------------
def ridge(points, z, w=1.6, up=.9, color=olive):
    """Low rib of a casting."""
    for (x,y),(a,b) in zip(points,points[1:]):
        box((x+a)/2,(y+b)/2,z-up,hypot(a-x,b-y)+w*.6,w,up+.6,color,.4,atan2(b-y,a-x),.4)


def bat_(x, y, z, tip=yellow, way_=1, live=None, long=20, lean=0):
    """Bat switch in a red collar: a white handle with a coloured cap."""
    lathe(x,y,[(5.2,z-3.6),(6,z-4),(7.2,z-3.6),(7.6,z-2),(8.2,z+.4)],screw,28)
    disc(x,y,z-2.6,5.6,violet)
    lathe(x,y,[(2.2,z-6.4),(3.4,z-6),(5,z-2.6)],violet,20)
    first = len(faces)
    d, e = (0,0) if live else (-6*way_,6*lean)
    at = lambda k, h: (x+e*k,y+d*k,z-h)
    rod(at(.75,long-4),at(0,3),2.2,grey,14,1.9)
    spin = [(3,long-4.4),(3.4,long-3),(3.9,long+3),(4.1,long+5)]
    for (r,h),(q,g) in zip(spin,spin[1:]):
        rod(at(.75+(g-long+4)*.05,g),at(.75+(h-long+4)*.05,h),q,cream,20,r)
    spin = [(4.15,long+5),(4.3,long+9),(3.9,long+11.4),(2.6,long+12.8)]
    for (r,h),(q,g) in zip(spin,spin[1:]):
        rod(at(.75+(g-long+4)*.05,g),at(.75+(h-long+4)*.05,h),q,tip,20,r)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def light(x, y, z, w, h, word, name, rgb=AMBER, size=5.4):
    """Black push light: its legend is hard to read until it burns."""
    collar(ringed(x,y,w+7,h+7,3,4),ringed(x,y,w+1,h+1,2,4),z-4,z,boot,shroud)
    casting(ringed(x,y,w,h,2,4),z-5,5,key_,1.4)
    label(x,y,z-5,word,size,bulb(name,rgb,.2,.5))


def spark(x, y, z, r=3.6, turn=0):
    """Three short lines from one point: the mark on the keys of the displays."""
    u,v = way(turn)
    line(x-u*r*.2,y-v*r*.2,x+u*r,y+v*r,z,white,1)
    for k in (-1,1):
        a,b = way(turn+180+k*46)
        line(x-u*r*.12,y-v*r*.12,x+a*r*.98,y+b*r*.98,z,white,1)


def soft(x, y, z, turn=0, w=13, h=13, mark_=True):
    """Black key of a display in the dark well of its frame."""
    collar(ringed(x,y,w+5,h+5,3.4,3),ringed(x,y,w+1.6,h+1.6,2.6,3),z-1,z+.6,olive,shroud)
    casting(ringed(x,y,w,h,2.4,3),z-2.8,5,key_,1)
    if mark_:
        spark(x,y,z-2.9,3.8,turn)


def geared(x, y, z, r, long, n=20, cap_=None):
    """Knob with teeth like those of a gear and a smooth black end."""
    lathe(x,y,[(r*.9,z-3),(r+1.4,z-2.4),(r+1.6,z+1)],boot,32)
    rows = []
    for d,k,deep in [(long,.80,.13),(long-1.6,.96,.22),(long*.5,1,.24),(2.6,1,.24)]:
        ring_ = []
        for i in range(n):
            for t,q in ((-.27,1),(.02,1),(.10,1-deep),(.62,1-deep)):
                a = (i+t)*tau/n
                ring_.append((x+r*k*q*cos(a),y+r*k*q*sin(a),z-d))
        rows.append(ring_)
    loft(rows,rim)
    lathe(x,y,[(.05,z-long-2.4),(r*.52,z-long-2.2),(r*.62,z-long-1.2),(r*.64,z-long+.6)],black,28)


def extinguisher(x, y, z, words_, spot, name):
    """Fire button behind a red grille, and its placard."""
    box(x,y,z-1.6,33,30,3,guard,2.4,bevel=.6)
    glow = bulb(name,'8c1d12',.35,.4)
    for u in (-1,1):
        for v in (-1,1):
            casting(ringed(x+u*6.6,y+v*6,11.6,10.6,1,2),z-5,4,glow,1)
    for u in (-13.4,0,13.4):
        box(x+u,y,z-13,2.8,28,3.4,guard,1,bevel=.7)
    for v in (-12.6,0,12.6):
        box(x,y+v,z-13.4,29.6,2.8,3.4,guard,1,bevel=.7)
    for u in (-13.4,13.4):
        for v in (-12.6,12.6):
            box(x+u,y+v,z-12,3,3,12,guard,.8)
    rod((x-15,y+15.4,z-6),(x+15,y+15.4,z-6),2.4,guard,16)
    casting(ringed(x,y+17.4,12,7,2,3),z-13,10,guard,1)
    casting(ringed(spot[0],spot[1],spot[2],spot[3],2,3),z-1.6,2.4,black,.6)
    label(spot[0],spot[1],z-1.6,words_,4.4,white)


def panel_sheet(points, z, deep_=10, color=frame, r=5):
    """Enamelled plate with turned corners."""
    casting([tuple(p) for p in rounded(points,r,3)],z,deep_,color,1)


def raised(points, z, holds=(), r=5, up=2.2):
    """Smaller plate that is screwed on the panel, with a dark seam around it."""
    middle = Vector([sum(p[i] for p in points)/len(points) for i in (0,1)])
    wide = [tuple(Vector(p)+(Vector(p)-middle).normalized()*1.6) for p in points]
    casting([tuple(p) for p in rounded(wide,r+1,3)],z-.3,1,shroud,.2)
    casting([tuple(p) for p in rounded(points,r,3)],z-up,up+1,frame,.9)
    for x,y in holds:
        steel(x,y,z-up,2.3)


# The eye as the panel sees it before it leans back.
EYE = Vector((0,HINGE-HINGE*cos(LEAN)+PANEL*sin(LEAN),PANEL-HINGE*sin(LEAN)-PANEL*cos(LEAN)))


def laid(rows, color, aim):
    """Sheet through rows of points; `aim` gives the side it is seen from, by place and column."""
    n, start = len(rows[0]), len(verts)
    for row in rows:
        verts.extend(row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            p = start+j*n+i
            ids = (p,p+1,p+n+1,p+n)
            a, b, c, d = (Vector(verts[k]) for k in ids)
            face_ids(ids if (c-a).cross(d-b).dot(aim((a+b+c+d)/4,i)) > 0 else ids[::-1],color,True)


# --- Large displays, upper panel, up-front panel ------------------------------------------
GLASS_W, GLASS_H, MIDDLE, SIDE = 292, 219, 328, 167
with leaned(HINGE,PANEL,LEAN):
    Z = PANEL
    for s,name in ((-1,'LEFT'),(1,'RIGHT')):
        X = s*SIDE
        # Frame of the display: one casting with its opening, a dark lip and the glass.
        collar(ringed(X,332,333.4,256,(6,6,14,14),5),ringed(X,MIDDLE,GLASS_W+5,GLASS_H+5,3,5),Z,Z+30,olive,shroud,Z+6)
        collar(ringed(X,MIDDLE,GLASS_W+5,GLASS_H+5,3,5),ringed(X,MIDDLE,GLASS_W,GLASS_H,1.6,5),Z+1.6,Z+6,boot,shroud)
        box(X,MIDDLE,Z+4,GLASS_W+4,GLASS_H+4,8,crt)
        screen(name,X,MIDDLE,Z+3.1,GLASS_W,GLASS_H,crt)
        for u in (-1,1):
            column = X+u*157.6
            for i in range(9):
                soft(column,226+i*25.2,Z,90 if u < 0 else -90,11.4)
            for i in range(8):
                y = 238.6+i*25.2
                ridge([(column-7,y-1.5),(column+7,y-1.5)],Z,1.1); ridge([(column-7,y+1.5),(column+7,y+1.5)],Z,1.1)
                if i in (2,5):
                    steel(column,y,Z-.6,2.1)
            ridge([(column-8.6,214),(column-8.6,436)],Z,1,.7); ridge([(column+8.6,214),(column+8.6,436)],Z,1,.7)
        for i in range(12):
            soft(X-135.5+i*24.6,449,Z,180,13,11.4)
            soft(X-135.5+i*24.6,212,Z,180,12,8.4)
            if i < 11:
                x = X-123.2+i*24.6
                ridge([(x-1.5,443.4),(x-1.5,455)],Z,1.1); ridge([(x+1.5,443.4),(x+1.5,455)],Z,1.1)
        for u in (-1,1):
            steel(X+u*160,208.6,Z,2.1)
            geared(X+u*(157.4+(3 if u == s else 0)),447.4,Z,8.6,20,18)
    # The seam between the two frames, and what closes it.
    box(0,332,Z+8,6,250,20,shroud)

    # Upper panel: enamel, set back behind the edge of the hood.
    Z = PANEL+16
    panel_sheet([(-372,204),(-200,92),(-60,92),(-60,204)],Z,r=2)
    panel_sheet([(60,204),(60,82),(344,82),(400,178),(400,204)],Z,r=2)
    for x,y in ((-352,197),(-288,197),(-215,108),(-150,196),(64,196),(322,90),(336,112),(389,172),(330,197),(392,196)):
        steel(x,y,Z,2.6)

    # Left: warning lights, radar and landing light switches.
    raised([(-275,152),(-224,102),(-178,102),(-178,190),(-205,190),(-212,199),(-270,199),(-276,193)],Z,[(-222,110),(-184,108),(-184,184),(-269,192)],5,2)
    Y = Z-2
    light(-233,133,Y,44,18,'МАНЕВР\nСДУ','MANEUVER',AMBER,6)
    collar(ringed(-303,178,37,32,4,4),ringed(-303,178,30,25,3,4),Z-7,Z,boot,shroud)
    casting(ringed(-303,178,29,24,2.6,4),Z-6,5,caution,1.4)
    label(-303,178,Z-6,'СМОТРИ\nОТКАЗ',5.2,boot)
    slanted(-204,114,-187,144,Y-1.2,(yellow,shroud),5,.8)
    bat_(-195.6,130,Y-1,yellow,-1)
    label(-256,156.6,Y,'РЛС\nИЗЛ',5,white)
    label(-222,156.6,Y,'ФАРЫ\nПОСАДКА',5,white)
    bat_(-256,175,Y,yellow,-1,'RADAR')
    bat_(-222,175,Y,yellow,-1,'LIGHTS')
    label(-239,175,Y,'ЭКВ',4.4,white)
    label(-256,193.6,Y,'ОТКЛ',4.4,white)
    label(-222,193.6,Y,'РУЛЕЖ',4.4,white)
    label(-206,173,Y,'О\nТ\nК\nЛ',4.2,white)
    extinguisher(-127,178,Z,'ПК+\nОГНЕТУШ\nЛЕВ ДВИГ',(-161,186,30,27),'FIRE L')
    extinguisher(127,178,Z,'ПК+ОГНЕТУШ\nПРАВ ДВИГ',(169,197,46,12),'FIRE R')

    # Right: standby display, column of push lights, and the button of the auxiliary unit.
    collar(ringed(215,138,146,117,6,5),ringed(212,127,116,88,5,5),Z-11,Z+12,panel,shroud,Z-6)
    collar(ringed(212,127,117,89,5,5),ringed(212,127,107,79,3,5),Z-9.4,Z-6,black,shroud)
    box(212,127,Z-10,112,84,3,crt)
    screen('STANDBY',212,127,Z-11.8,108,80,crt)
    edges_ = [(146,84),(284,84),(146,192),(284,192),(283,138)]
    for x,y in edges_:
        steel(x,y,Z-11,2.5)
    for x in (171,259):
        geared(x,182.6,Z-11,8.2,16,24)
    collar(ringed(215,183.6,33,12.6,6.2,6),ringed(215,183.6,28,8.6,4.2,6),Z-12.6,Z-10,screw,grey)
    casting(ringed(215,183.6,28.4,9,4.4,6),Z-12,2,cream,.8)
    lathe(215,183.6,[(.05,Z-15.6),(2,Z-15.2),(3.5,Z-13.6),(4,Z-11.6)],black,24)
    for x in (209,221):
        line(x,179.6,x,187.6,Z-12.4,boot,.8)
    raised([(286+4,86),(326,86),(326,200),(290,200)],Z,(),4,1.4)
    for i,(word,name,rgb) in enumerate((('ПОЖАР','FIRE',RED),('ГИДРО','HYDRAULIC',RED),('СДУ','FCS',RED),('КРИТИЧ','CRITICAL',RED),('УПРАВЛЯЙ\nВРУЧНУЮ','MANUAL',AMBER))):
        light(308,99+i*21.8,Z-1.4,29,14.6,word,name,rgb,6 if '\n' not in word else 4.2)
    extinguisher(354,160,Z,'ПК+ОГНЕТУШ\nВСУ',(357,192,46,13),'APU FIRE')

    # Hood: a black rubber edge that drops down on both sides of the displays.
    left = [(-120,71),(-200,75),(-228,82),(-398,206),(-406,222),(-401,281),(-391,289),(-328,249)]
    right = [(120,71),(336,75),(350,83),(412,178),(417,192),(412,272),(400,281),(328,247)]
    for s,run in ((-1,left),(1,right)):
        run = [tuple(p) for p in rounded(run,13,5,False)]
        n = len(run)
        out = []
        for i in range(n):
            d = (Vector(run[min(i+1,n-1)])-Vector(run[max(i-1,0)])).normalized()
            out.append(Vector((d.y,-d.x))*s) # Away from the displays.
        # The edge itself: a flat band with turned lips. Its end goes behind the display.
        rows = []
        for i,((x,y),o) in enumerate(zip(run,out)):
            sink = 16 if i == n-1 else 0
            rows.append([(x+o.x*u,y+o.y*u,Z-22+v+sink) for u,v in ((-3.4,10),(-4.6,4),(-4.4,-2.6),(-2.6,-4.8),(1,-5.4),(4,-4.2),(5.4,-1),(5.2,5),(4,10))])
        loft(rows if s < 0 else [r[::-1] for r in rows],hood,True)
        # Inside of the hood, back to the panel, and its outside toward the windscreen.
        lay = lambda k, z: [(x+o.x*k,y+o.y*k,z) for (x,y),o in zip(run,out)]
        laid([lay(-1.6,Z-14),lay(-1.6,Z+8),lay(-1.2,Z+31)],enamel,lambda p,i: EYE-p)
        far = [(x*.90,y-6 if y < 100 else y,Z+220) for x,y in run]
        laid([lay(3,Z-14),lay(3,Z+34),far],hood,lambda p,i: Vector((*out[i],0)))
        # Wall behind the panel: it closes the slot under the edge and the ear beside the display.
        plate([(x+o.x*2.4,y+o.y*2.4) for (x,y),o in zip(run,out)]+[(s*120,256)],Z+29,3,enamel)
        for x,y in ((s*386,268),(s*394,226)):
            steel(x,y,Z+28.6,2.6)
        # Screws that hold the rubber.
        for i in range(4,n-6,7):
            x, y = run[i]
            rod((x,y,Z-28),(x,y,Z-24),2.1,screw,14)
            box(x,y,Z-28.2,3,.6,.3,shroud,angle=i)
    plate([(-210,78),(210,78),(180,60),(-180,60)],Z+120,6,hood)

    # Boxes beside the head-up display, with the windows of the helmet sight's sensors.
    for s in (-1,1):
        Z = PANEL-60
        profile = [(124,86),(128,82),(166,78),(181,94),(182,142),(174,166),(134,167),(124,160)]
        rows = []
        for z,k,d in ((Z,.985,1.4),(Z+1.6,1,0),(Z+118,.96,0)):
            rows.append([(s*(153+(x-153)*(1-d/28)*k/(1 if k > .99 or z < Z+100 else 1)),124+(y-124)*(1-d/40),z) for x,y in profile])
        solid(rows,sage)
        # Lid that slopes back over the box.
        solid([[(s*x,y,z) for x,y,z in ((126,84,Z+4),(168,79,Z+4),(166,60,Z+70),(128,60,Z+70))],[(s*x,y,z) for x,y,z in ((126,90,Z+4),(168,86,Z+4),(166,80,Z+110),(128,80,Z+110))]],sage)
        collar(ringed(s*150,121,27,45,2.4,4),ringed(s*150,121,21,38.6,1.6,4),Z-1.4,Z+1,grey,shroud,Z+3)
        box(s*150,121,Z-.2,22,39.6,1,amber,1)
        box(s*(150-6.6),121,Z-.6,1.2,36,.4,olive)
        for x,y in ((131,92),(172,100),(132,159),(170,158)):
            steel(s*x,y,Z,1.9)
        casting(ringed(s*150,152,20,6,1,3),Z-.8,1.2,black,.4)
        label(s*150,152,Z-.8,'НСЦИ',3.6,white)

    # Up-front panel: a casting whose shoulders hold the lens of the projector.
    Z = PANEL-95
    outline_ = [(-99,79),(-94,73),(-68,73),(-50,83.4),(50,83.4),(68,73),(94,73),(99,79),(99,217),(94,222.6),(-94,222.6),(-99,217)]
    casting([tuple(p) for p in rounded(outline_,3,2)],Z,110,olive,1.4)
    for s in (-1,1):
        casting([(s*x,y) for x,y in [(65,76),(69,75.4),(69,86),(52,86),(52,84.4)]][::s],Z-1.6,3,olive,.5)
        steel(s*63.6,81.4,Z-1.8,2.5)
    collar(ringed(0,139,151,56,4,5),ringed(0,139,146,49.6,2.4,5),Z-1.6,Z+.4,olive,shroud,Z+3)
    box(0,139,Z-.2,148,51,2,crt)
    screen('ENTRY',0,139,Z-.7,146,49,crt)
    for i,word in enumerate(('НАВ','Р/С','ГО','В-В','В-П')):
        x = -49.4+i*24.7
        ridge([tuple(p) for p in rounded([(x-11,86),(x-11,109),(x+11,109),(x+11,86)],4,3,False)],Z,1.3,.8)
        soft(x,102,Z,0,15.4,7,False)
        label(x,102,Z-2.8,word,5,white)
    for s in (-1,1):
        for i in range(3):
            x, y = s*85, 126+i*19.4
            soft(x,y,Z,-90*s,14,12.4)
        ridge([tuple(p) for p in rounded([(s*95.6,117),(s*74.6,117),(s*74.6,191),(s*95.6,191)],4,3,False)],Z,1.3,.8)
        for y in (135.7,155.1,174.4):
            ridge([(s*76,y),(s*95,y)],Z,1,.7)
        for y in (104.6,211.4):
            geared(s*87,y,Z,12,20,22)
        soft(s*85,182.4,Z,0,13.6,6.6,False)
        label(s*85,182.4,Z-2.8,'СБР' if s < 0 else 'ВВД',4.6,white)
        # Foot of the post beside it: a black plate with pale round fasteners and a slotted lock.
        casting(ringed(s*113,107,24,100,3,3),Z+7,34,hood,1.4)
        for y in (77,115,136):
            lathe(s*113,y,[(3.9,Z+4.6),(5,Z+3.8),(6.4,Z+4.4),(7,Z+7.4)],screw,28)
            disc(s*113,y,Z+4.2,4.6,cream if y != 115 else bronze)
            box(s*113,y,Z+3.9,6.4,1,.5,shroud,0,.7+y)
        disc(s*113,96,Z+4.4,6.6,shroud,4)
        lathe(s*113,96,[(5.4,Z+4),(6.4,Z+3.4),(7.4,Z+4.4),(7.6,Z+8)],boot,28)
        for u in (-2.6,0,2.6):
            box(s*113+u,96,Z+3,1.3,9,1.6,black,.4)
        # Cable from the box to its plug.
        rope = [Vector((s*x,y,z)) for x,y,z in ((97,212,Z+22),(108,211,Z+12),(124,207,Z+8),(137,196,Z+14),(140,184,Z+34),(134,174,Z+52))]
        tube(smooth(rope,5),4.6,hose,14)
        with_ = smooth(rope,5)
        tube(with_[:4],5.8,bronze,16)
        tube(with_[-5:],6,black,16)
    KEYS = ['ПЗК\n1','ОПЦ\n2','БРЖ\n3','ВСТ\n4','РМ\n5','ППМ\n6','АЭР\n7','ПОС\n8','ПЗ\n9','КОР\n0']
    for i,word in enumerate(KEYS):
        x, y = -54+i%5*27, 178+i//5*23.4
        collar(ringed(x,y,24.6,22.4,5,4),ringed(x,y,20.4,18.8,3.6,4),Z-1.2,Z+.6,olive,shroud)
        casting(ringed(x,y,19.4,17.8,3.4,4),Z-3.6,5,key_,1.2)
        border(ringed(x,y,15.6,14.2,2.4,3),Z-3.8,white,.7)
        top, low = word.split('\n')
        label(x,y-3.6,Z-3.6,top,4.6,white)
        line(x-7.6,y+.2,x+7.6,y+.2,Z-3.8,white,.7)
        label(x,y+3.9,Z-3.6,low,4.6,white)
    for i,word in enumerate(('Ф','ТВ','СВМ','СТК','АРК','ОЧС')):
        x = -58+i*23.2
        soft(x,217,Z,0,13.4,5.8,False)
        label(x,217,Z-2.8,word,4.4,white)

    # Gear lever on its board beside the left display, and the air outlet beside the right one.
    Z = PANEL+14
    for s in (-1,1):
        plate([(s*345,262),(s*402,300),(s*452,330),(s*452,470),(s*345,470)],Z,10,frame)
        plate([(s*306,250),(s*352,250),(s*352,446),(s*306,446)],Z+5,3,frame) # Behind the edge of the display.
        for x,y in ((354,280),(440,336),(440,456),(353,462)):
            steel(s*x,y,Z,2.6)
    raised([(-406,322),(-358,322),(-352,328),(-352,428),(-358,434),(-406,434),(-412,428),(-412,328)],Z,[(-405,329),(-405,427),(-359,427),(-359,329)],5,2.4)
    Y = Z-2.4
    label(-382,328.6,Y,'УБРАНО',5,white)
    label(-382,428.4,Y,'ВЫПУЩЕНО',5,white)
    label(-402,378,Y,'Ш\nА\nС\nС\nИ',5,white)
    # The lever comes out of a slotted drum that stands proud of its board.
    collar(ringed(-376,378,27,88,4,4),ringed(-376,378,15,76,3,4),Y-3,Y,screw,shroud,Y+10)
    for u in (-10.4,10.4):
        rows = []
        for i in range(15):
            v = -38+i*76/14
            h = 15*(1-(v/40)**2)**.5
            rows.append([(-376+u-2.6,378+v,Y-3-h),(-376+u+2.6,378+v,Y-3-h),(-376+u+2.6,378+v,Y),(-376+u-2.6,378+v,Y)])
        solid(rows,black)
    first = len(faces)
    rod((-376,377,Z-58),(-376,377,Z-4),3.2,screw,16)
    rod((-376,377,Z-30),(-376,377,Z-6),5,black,18,6)
    spin = [(6,50),(8.4,56),(11,62),(12,68),(11.6,73),(9.4,76.6),(5,78.4)]
    for (r,h),(q,g) in zip(spin,spin[1:]):
        rod((-376,377,Z-g),(-376,377,Z-h),q,cream,32,r)
    moving.append(('Handle GEAR',dial_frame(-376,377,Z-4),first,len(faces)))
    lathe(398,386,[(.05,Z-5),(30,Z-5),(34.4,Z-4.4),(37,Z-2.6),(37.6,Z)],disk_,72)
    for i in range(9): # Slits of the air outlet.
        half = (29.5**2-((i-4)*6)**2)**.5
        for u in (-1,1):
            w = half-3
            casting(ringed(398+u*(3+w/2),386+(i-4)*6,w,2.9,1.4,3),Z-5.3,.8,shroud,.1)
    for a in (45,135,225,315):
        steel(398+32.6*cos(radians(a)),386+32.6*sin(radians(a)),Z-4.8,1.8)
    label(426,340,Z,'ОБДУВ',4.6,white)

# --- Head-up display ----------------------------------------------------------------------
# These parts stand upright, in front of the pilot's eyes.
deep = lambda y: 753-(-4-y)*.2414
HALF, NARROW, CROWN, SHOULDER, FOOT = 117, 86, -168, -126, 62
PANE = [(-HALF,FOOT),(-HALF,SHOULDER),(-NARROW,CROWN),(NARROW,CROWN),(HALF,SHOULDER),(HALF,FOOT)]
loft([[(x,y,deep(y)+d) for x,y in PANE] for d in (0,2.4)],glass)
edge = paint('Glass edge', '232b2c', .06, .1, .3)
bright = paint('Pane edge', '8fa9ab', .06, .1, .25)


def rail(points, w, color):
    solid([[(x,y-w*.5,z-1.8),(x,y+w*.5,z-1.8),(x,y+w*.5,z+2.6),(x,y-w*.5,z+2.6)] for x,y,z in points],color)


run = [(-HALF,SHOULDER),(-NARROW,CROWN),(NARROW,CROWN),(HALF,SHOULDER)]
rail([(x,y,deep(y)+1) for x,y in run],2.2,edge)
rail([(x,y,deep(y)-.9) for x,y in run],.7,bright)
# The second glass stands behind and above the first; both are held at their sides.
k = 1+66/800
back = lambda x, y: (x*k,y*k-14,deep(y)+66)
rail([back(x,y) for x,y in run],3.4,edge)
rail([(x,y,z-2) for x,y,z in (back(*p) for p in run)],.8,bright)
for s in (-1,1):
    for f in (lambda x, y: (x,y,deep(y)+1), back):
        a, b = f(s*HALF,SHOULDER), f(s*HALF,SHOULDER+34)
        solid([[(p[0]-1.6,p[1],p[2]-2),(p[0]+1.6,p[1],p[2]-2),(p[0]+1.6,p[1],p[2]+3),(p[0]-1.6,p[1],p[2]+3)] for p in (a,b)],edge)
    # Arm: a front plate with a groove down its middle, and a wall that follows the line of
    # sight, so that it hides nothing of the glass.
    def ring_at(y, out, pinch=0):
        z = deep(y)-8
        far = (z+70)/z
        return [(s*u,y,v) for u,v in [(HALF+pinch,z),(HALF+out-1,z),(HALF+out,z+1.4),((HALF+out)*far,z+70),(HALF*far,z+70),(HALF,z+4)]]
    solid([ring_at(y,out) for y,out in ((SHOULDER+18,12),(SHOULDER+25,21),(-60,22),(-52,26),(20,26),(34,28),(FOOT+22,28))],hood)
    for a,b in ((-84,-14),(-6,40)):
        solid([[(s*(HALF+u),y,deep(y)-8+v) for u,v in ((7.4,-1),(18.4,-1),(18.4,2),(7.4,2))] for y in (a,b)],grey)
        solid([[(s*(HALF+u),y,deep(y)-8+v) for u,v in ((9.2,-1.3),(16.6,-1.3),(16.6,1),(9.2,1))] for y in (a+1.6,b-1.6)],shroud)
        for y in range(a+10,b-6,17):
            box(s*(HALF+12.9),y,deep(y)-10,5.6,8.6,2,black,1.2,bevel=.4)
    # Clamp on top of the arm.
    z = deep(SHOULDER+22)
    solid([[(s*x,y,v) for y,v in ((SHOULDER+12,z-16),(SHOULDER+15,z-18),(SHOULDER+37,z-18),(SHOULDER+40,z-16),(SHOULDER+40,z+8),(SHOULDER+12,z+14))] for x in (HALF-.6,HALF+26)],hood)
    rod((s*(HALF+26),SHOULDER+26,z-6),(s*(HALF+29),SHOULDER+26,z-6),5.4,screw,24)
    steel(s*(HALF+10),SHOULDER+26,z-18,3)
    steel(s*(HALF+10),50,deep(50)-9,3)
    # Handle of the seeker's cover, low on the arm.
    box(s*(HALF+5),46,deep(46)-14,10,24,14,black,2,bevel=1)

# Lens of the projector: a bright bow of glass between two dark lips.
for y0,z0,r,color in ((66,694,3,hood),(84,664,4,hood)):
    rod((-108,y0+4,z0),(108,y0+4,z0),r,color,16)
bow = []
for i in range(41):
    x = -98+i*196/40
    bow.append((x,58+20*(x/98)**2*.9))
lens = paint('Projector', 'b9c98a', .5, .1, .12)
skin([[(x*w,y+down,z) for x,y in bow] for w,down,z in ((1,22,672),(1,12,679),(1,6,689),(.98,3,716),(.96,6,760))],lens,True,Vector((0,-1,-.6)))
for lift,forward,w in ((13.4,677.4,1.4),(7.2,686,1)): # Rings in the glass.
    for (x,y),(a,b) in zip(bow,bow[1:]):
        rod((x,y+lift,forward),(a,b+lift,forward),w*.5,bright,6)
box(0,100,676,226,22,70,panel,3)
for s in (-1,1):
    box(s*106,76,668,22,18,20,hood,3,bevel=1)
    steel(s*106,76,667,3)
box(0,104,735,340,8,240,hood,3)
box(0,96,900,560,8,200,hood,3)

# --- Pedestal between the feet ------------------------------------------------------------
casting(ringed(0,556,190,104,6,3),640,30,frame,1.5)
raised([(-84,512),(84,512),(84,600),(-84,600)],640,[(-77,519),(77,519),(-77,593),(77,593)],6,2.4)
label(6,519.6,637.6,'ДОЗАПРАВКА',6,white)
line(-44,527,-44,592,637.4,white,1)
line(-44,527,-40,527,637.4,white,1)
for x,up,low in ((-66,'БЛИЖН','ДАЛЬН'),(-22,'ШТАНГА','УБР'),(18,'КРАНЫ','ОТКР'),(60,'ШТАНГА\nАВАР','ВЫПУСК')):
    label(x,535,637.6,up,4.6,white)
    bat_(x,560,637.6,yellow,-1 if x < 30 else 0)
    label(x,584,637.6,low,4.6,white)
for s in (-1,1):
    # Cooling ribs and straps under each display, and the oxygen bottle's bracket.
    casting(ringed(s*165,508,132,62,4,3),700,40,black,1.4)
    for i in range(7):
        box(s*165,482+i*8.4,693,122,3.2,9,boot,1,bevel=.6)
    for x in (108,222):
        box(s*x,508,690,9,58,12,panel,1.4,bevel=.8)
        steel(s*x,486,690,2.4); steel(s*x,530,690,2.4)
    casting(ringed(s*165,546,140,15,3,3),688,10,boot,1.2)
    for x in (120,190):
        casting(ringed(s*x,546,8,20,1.6,3),684,6,screw,.8)
        rod((s*(x-7),540,683),(s*(x+7),540,683),1.4,worn,10)
    rod((s*268,520,690),(s*268,520,640),20,bronze,36)
    lathe(s*268,520,[(12,637),(18,635.4),(21,637),(22,641),(22,650)],grey,40)
    lathe(s*268,520,[(.05,638.4),(12,638)],shroud,32)
    plate([(s*96,470),(s*250,470),(s*250,482),(s*96,482)],668,60,frame)
    casting([(s*x,y) for x,y in [(82,606),(95,606),(95,900),(82,900)]],650,120,frame,1)
    for y in (640,700,760):
        steel(s*88.5,y,650,2.4)
for x in (-30,30):
    rod((x,610,700),(x,860,760),9,boot,16)

build('Flanker instruments','models/interior/flanker_front.glb','Flanker',(-.512,-.70),lit=True)

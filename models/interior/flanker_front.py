"""Su-35S front panel: two large displays, the upper panel under its hood, the wide head-up
display between its posts and the up-front panel at their feet.

Run from repo root in Blender. The panel is drawn flat, 636 mm ahead of the eye, and then
leans back about its middle; live faces keep their own frames.
"""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from front_kit import *

for coat,rgb in [(frame,'426f7f'),(rim,'4c5456'),(panel,'23272a'),(hood,'1b1d1f'),(key,'3a3f42'),(black,'101213'),(boot,'17191a'),(alloy,'b9b7ac'),(yellow,'e8a52c')]:
    recolor(coat,rgb)
shell = paint('Cockpit enamel', '426f7f', .11, .08, .6)
grey = paint('Phosphate', '5f676b', .11, .2, .5)
pale = paint('Knobs', 'd8d6c8', .16, .1, .5)
shroud = paint('Shroud', '08090a', .02, .0, .95)
guard = paint('Guards', 'a81d20', .16, .1, .5)
worn = paint('Machined edges', '8a9496', .10, .5, .42)
unlit = paint('Print on lights', '4c5255', .05, .0, .6)
amber = paint('Lens', 'b98a35', .3, .1, .2)
violet = paint('Switch collar', '5d2f3a', .1, .3, .5)
GREEN, AMBER, RED = '3fae5e', 'ee9a2a', 'e0402c'
PANEL, HINGE, LEAN = 636, 338, radians(14)


def cross(x, y, z, r=3):
    """Screw with a slot, painted with the panel."""
    disc(x,y,z-.4,r*1.2,boot)
    rod((x,y,z-1.4),(x,y,z),r*.8,grey,12,r)
    box(x,y,z-1.55,r*1.4,r*.26,.25,boot,angle=x*7+y*13)


def edges(x, y, z, a, b, r=2.6):
    for i in (-a,a):
        for j in (-b,b):
            cross(x+i,y+j,z,r)


def sheet(points, z, deep=10, color=frame):
    """Panel with a bright cut edge."""
    plate(points,z,deep,color)
    for (x,y),(a,b) in zip(points,points[1:]+points[:1]):
        rod((x,y,z),(a,b,z),.45,worn,4)


def bat(x, y, z, tip=yellow, way=1, live=None, long=20):
    """Bat switch in a round collar; its end is white with a coloured cap."""
    disc(x,y,z-1.4,7.4,boot)
    ring(x,y,z-2,7,1.6,grey,2,24)
    disc(x,y,z-3.4,4.4,violet)
    first = len(faces)
    d = 0 if live else -6*way
    rod((x,y+d*.75,z-long+4),(x,y,z-3),2.2,screw,12,1.9)
    rod((x,y+d*1.2,z-long-5),(x,y+d*.75,z-long+4),3.8,pale,16,3.2)
    rod((x,y+d*1.4,z-long-9),(x,y+d*1.2,z-long-5),4,tip,16,4)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def light(x, y, z, w, h, word, name, rgb=AMBER, size=5.4):
    """Black push light: its legend is hard to read until it burns."""
    box(x,y,z-1.5,w+4,h+4,6,boot,3,bevel=1)
    box(x,y,z-4,w,h,5,black,2,bevel=1)
    label(x,y,z-4,word,size,lamp(name,rgb))


def spark(x, y, z, r=3.6, turn=0):
    """Three short lines from one point: the mark on the keys of the displays."""
    for k in range(3):
        u,v = way(turn+k*120)
        line(x+u*r*.1,y+v*r*.1,x+u*r,y+v*r,z,white,.9)


def soft(x, y, z, turn=0, w=13, h=13):
    """Key of a display, set into its bezel."""
    box(x,y,z-.6,w+3,h+3,3,shroud,2)
    box(x,y,z-2.2,w,h,4,black,2,bevel=.8)
    spark(x,y,z-2.3,3.8,turn)


def ribbed(x, y, z, r, long, n=20):
    """Knob with a deeply milled edge."""
    disc(x,y,z-2,r+1,boot,4)
    rod((x,y,z-long),(x,y,z-2),r*.82,panel,24,r*.82)
    for i in range(n):
        a = tau*i/n
        box(x+r*.88*cos(a),y+r*.88*sin(a),z-long+1.4,r*.26,1.6,long-3,rim,angle=a)
    rod((x,y,z-long-1.6),(x,y,z-long),r*.62,boot,24,r*.7)


def extinguisher(x, y, z, words, spot, name):
    """Fire button behind a red grille, and its placard."""
    box(x,y,z-1,30,27,3,guard,2)
    glow = lamp(name,'5c1a14')
    for u in (-1,1):
        for v in (-1,1):
            box(x+u*6.4,y+v*5.8,z-3,11,10,4,glow,1)
    for u in (-13,0,13):
        box(x+u,y,z-11,2.2,26,3,guard,.8)
    for v in (-12,0,12):
        box(x,y+v,z-11,28,2.2,3,guard,.8)
    for u in (-13,13):
        box(x+u,y,z-10,2.4,25,10,guard,.8)
    box(x,y+15.6,z-9,11,5,8,guard,1.4)
    box(spot[0],spot[1],z-1,spot[2],spot[3],2,black,2)
    label(spot[0],spot[1],z-1,words,4.2,white)


# --- Large displays, upper panel, up-front panel ------------------------------------------
GLASS_W, GLASS_H, MIDDLE, SIDE = 292, 219, 328, 167
with leaned(HINGE,PANEL,LEAN):
    Z = PANEL
    for s in (-1,1):
        X = s*SIDE
        # Four sides of the bezel around the glass, and the glass behind them.
        for x,y,w,h in ((X-157,333,21,254),(X+157,333,21,254),(X,212,294,16),(X,448.5,294,23)):
            box(x,y,Z,w,h,30,panel,1,bevel=1.4)
        box(X,MIDDLE,Z+4,GLASS_W+4,GLASS_H+4,8,crt)
        for u in (-1,1):
            box(X+u*147.2,MIDDLE,Z+2,1.2,GLASS_H+2,4,shroud)
            for i in range(9):
                soft(X+u*157.4,226+i*25.2,Z,90 if u < 0 else -90)
            for i in range(8):
                line(X+u*157.4-6,238.6+i*25.2,X+u*157.4+6,238.6+i*25.2,Z-.2,boot,1)
        for i in range(12):
            soft(X-135.5+i*24.6,449.5,Z,0)
            if i < 11:
                line(X-123.2+i*24.6,443,X-123.2+i*24.6,456,Z-.2,boot,1)
            soft(X-135.5+i*24.6,212.6,Z,180,12,10)
        for u in (-1,1):
            for y in (207,455):
                cross(X+u*161.5,y,Z,2)
    for s in (-1,1):
        # Knob at the lower corner of each display.
        box(s*338,446,Z+4,14,26,20,panel,3)
        ribbed(s*338,443,Z+4,9,18)

    # Upper panel: enamel, set back behind the edge of the hood.
    Z = PANEL+16
    sheet([(-372,204),(-200,92),(-60,92),(-60,204)],Z)
    sheet([(60,204),(60,82),(344,82),(400,178),(400,204)],Z)
    for x,y in ((-352,196),(-283,196),(-215,111),(-150,204-9),(64,196),(318,90),(332,112),(386,170),(332,196),(392,196)):
        cross(x,y,Z)

    # Left: warning lights, radar and landing light switches.
    sheet([(-276,150),(-222,100),(-176,100),(-176,192),(-208,192),(-214,199),(-270,199),(-276,193)],Z-2,3)
    light(-233,136,Z-2,46,20,'МАНЕВР\nСДУ','MANEUVER',AMBER,6)
    box(-299,178,Z-1.5,33,28,6,boot,3,bevel=1)
    box(-299,178,Z-4,28,23,5,caution,2,bevel=1)
    label(-299,178,Z-4,'СМОТРИ\nОТКАЗ',5.2,boot)
    box(-196,128,Z-3,24,30,1,yellow)
    for i in range(5):
        plate([(-208,140-i*6.4),(-208,137-i*6.4),(-184,116-i*6.4+18),(-184,119-i*6.4+18)],Z-3.3,.3,boot)
    bat(-196,130,Z-3,yellow,-1)
    label(-256,157,Z-2,'РЛС\nИЗЛ',5,white)
    label(-222,157,Z-2,'ФАРЫ\nПОСАДКА',5,white)
    bat(-256,175,Z-2,yellow,-1,'RADAR')
    bat(-222,175,Z-2,yellow,-1,'LIGHTS')
    label(-239,175,Z-2,'ЭКВ',4.4,white)
    label(-256,194,Z-2,'ОТКЛ',4.4,white)
    label(-222,194,Z-2,'РУЛЕЖ',4.4,white)
    label(-206,175,Z-2,'О\nТ\nК\nЛ',4.2,white)
    extinguisher(-127,180,Z,'ПК+\nОГНЕТУШ\nЛЕВ ДВИГ',(-160,190,30,26),'FIRE L')
    extinguisher(127,180,Z,'ПК+ОГНЕТУШ\nПРАВ ДВИГ',(166,197,44,12),'FIRE R')

    # Right: standby display, column of push lights, and the button of the auxiliary unit.
    box(215,138,Z-9,146,117,22,panel,5,bevel=2)
    edges(215,138,Z-9,67,52,2.6)
    box(212,127,Z-10,112,84,3,shroud,2)
    box(212,127,Z-10.4,108,80,2,crt)
    for x in (171,259):
        disc(x,182,Z-11,9,boot,3)
        rod((x,182,Z-24),(x,182,Z-10),6.6,rim,24,7.4)
    box(215,184,Z-11,30,10,4,alloy,4.6)
    rod((215,184,Z-14),(215,184,Z-11),4,boot,16)
    for i,(word,name,rgb) in enumerate((('ПОЖАР','FIRE',RED),('ГИДРО','HYDRAULIC',RED),('СДУ','FCS',RED),('КРИТИЧ','CRITICAL',RED),('УПРАВЛЯЙ\nВРУЧНУЮ','MANUAL',AMBER))):
        light(306,103+i*21.6,Z,36,14.6,word,name,rgb,6.6 if '\n' not in word else 4.6)
    extinguisher(350,164,Z,'ПК+ОГНЕТУШ\nВСУ',(352,194,46,13),'APU FIRE')

    # Hood: a black rubber edge that drops down on both sides of the displays.
    left = [(-120,71),(-200,75),(-228,82),(-398,206),(-406,222),(-401,281),(-391,289),(-341,256)]
    right = [(120,71),(336,75),(350,83),(412,178),(417,192),(412,272),(400,281),(341,252)]
    for run in (left,right):
        for (x,y),(a,b) in zip(run,run[1:]):
            rod((x,y,Z-22),(a,b,Z-22),4.6,hood,14)
        for x,y in run[1:-1]:
            rod((x,y,Z-26.6),(x,y,Z-17.4),4.3,hood,14,4.3)
        s = -1 if run is left else 1
        inner_ = [(x-s*2,y+2,Z-20) for x,y in run]
        behind = [(x*.99,y+3,Z+30) for x,y in run]
        ahead = [(x*.90,y-6 if y < 100 else y,Z+220) for x,y in run]
        start = len(verts)
        for row in (inner_,behind):
            verts.extend(row)
        n = len(run)
        for i in range(n-1):
            q = (start+i,start+i+1,start+n+i+1,start+n+i)
            face_ids(q if s < 0 else q[::-1],shell if i > 2 else shroud)
        # Outside of the hood, towards the windscreen.
        start = len(verts)
        for row in ([(x*1.004,y-3,Z-22) for x,y in run],ahead):
            verts.extend(row)
        for i in range(n-1):
            q = (start+i,start+n+i,start+n+i+1,start+i+1)
            face_ids(q if s < 0 else q[::-1],hood)
        # Wall behind the panel: it closes the slot under the edge and the ear beside the display.
        plate([(x*.995,y+2) for x,y in run]+[(s*120,256)],Z+29,3,shell)
    plate([(-210,78),(210,78),(180,60),(-180,60)],Z+120,6,hood)

    # Boxes beside the head-up display, with the windows of the helmet sight's sensors.
    for s in (-1,1):
        Z = PANEL-60
        profile = [(128,86),(168,78),(182,96),(182,140),(174,166),(134,166),(128,150)]
        loft([[(s*x*k,y,z) for x,y in profile][::s] for z,k in ((Z,1),(Z+118,.96))],panel)
        box(s*156,121,Z-1.4,28,46,2,shroud,2)
        box(s*156,121,Z-1.8,21,39,1,glass,1.5)
        box(s*151,121,Z-2,2.4,38,.6,amber)
        for x,y in ((136,84),(174,100),(138,160),(172,158)):
            cross(s*x,y,Z,1.8)

    # Up-front panel.
    Z = PANEL-95
    box(0,148,Z,198,149,110,panel,6,bevel=2)
    box(0,134,Z-1.4,152,54,3,shroud,2)
    screen('ENTRY',0,134,Z-1.8,146,49,crt)
    for i,word in enumerate(('НАВ','Р/С','ГО','В-В','В-П')):
        x = -51+i*25.4
        box(x,86,Z-1,22,10,2,shroud,1)
        box(x,98,Z-1,20,12,3,boot,3)
        box(x,98,Z-3,17,9.4,3,black,3,bevel=.7)
        label(x,98,Z-3,word,5.4,white)
    for s in (-1,1):
        for i in range(3):
            x, y = s*87.6, 121+i*19.4
            box(x,y,Z-1,17,16,3,boot,3)
            box(x,y,Z-3.4,14,13.4,3,black,3,bevel=.8)
            spark(x,y,Z-3.5,4,-90*s)
        for y in (100,209):
            ribbed(s*87,y,Z,10,17,24)
        box(s*84,179,Z-1,16,9,3,boot,3)
        box(s*84,179,Z-3,13.6,6.8,3,black,2.4,bevel=.6)
        label(s*84,179,Z-3,'СБР' if s < 0 else 'ВВД',4.6,white)
        for y in (75,113,135):
            # Round nuts on the feet of the posts.
            rod((s*113,y,Z+2),(s*113,y,Z+8),6,grey,20)
            ring(s*113,y,Z+1.4,5.6,1.6,worn,2,20)
            box(s*113,y,Z+1.2,6,1,1,boot,0,.7+y)
        disc(s*113,94,Z+4,5,boot,6)
        box(s*113,94,Z+3,1.4,9,2,shroud)
        box(s*113,105,Z+7,23,86,34,hood,3,bevel=1.5)
        # Cable from the box to its plug.
        rope = [(108,170,Z+30),(122,190,Z+18),(140,204,Z+20),(152,206,Z+44),(158,200,Z+76)]
        for p,q in zip(rope,rope[1:]):
            rod((s*p[0],*p[1:]),(s*q[0],*q[1:]),4.4,boot,12)
    KEYS = ['ПЗК\n1','ОПЦ\n2','БРЖ\n3','ВСТ\n4','РМ\n5','ППМ\n6','АЭР\n7','ПОС\n8','ПЗ\n9','КОР\n0']
    for i,word in enumerate(KEYS):
        x, y = -55+i%5*27.4, 174+i//5*24
        box(x,y,Z-1,22.4,21,3,boot,3)
        box(x,y,Z-4,19.4,18,4,black,2.6,bevel=.9)
        top, low = word.split('\n')
        label(x,y-4.2,Z-4,top,5.6,white)
        line(x-7,y+.6,x+7,y+.6,Z-4.2,white,.7)
        label(x,y+5,Z-4,low,5.6,white)
    for i,word in enumerate(('Ф','ТВ','СВМ','СТК','АРК','ОЧС')):
        x = -59+i*23.6
        box(x,215,Z-1,16,8.4,3,boot,3)
        box(x,215,Z-3,13.8,6.6,3,black,2.6,bevel=.6)
        label(x,215,Z-3,word,4.2,white)

    # Gear lever on its board beside the left display, and the air outlet beside the right one.
    Z = PANEL+14
    for s in (-1,1):
        plate([(s*345,262),(s*402,300),(s*452,330),(s*452,470),(s*345,470)],Z,10,shell)
        for x,y in ((353,276),(440,336),(440,456),(353,460)):
            cross(s*x,y,Z,2.6)
    sheet([(-398,322),(-358,322),(-352,330),(-352,424),(-358,432),(-398,432),(-404,424),(-404,330)],Z-3,4)
    label(-378,329,Z-3,'УБРАНО',5,white)
    label(-378,425,Z-3,'ВЫПУЩЕНО',5,white)
    label(-396,378,Z-3,'Ш\nА\nС\nС\nИ',5,white)
    box(-376,377,Z-4,13,74,2,shroud,4)
    first = len(faces)
    rod((-376,377,Z-58),(-376,377,Z-4),3,alloy,14)
    rod((-376,377,Z-60),(-376,377,Z-52),6,pale,20,9)
    rod((-376,377,Z-72),(-376,377,Z-60),11,pale,28,10.6)
    rod((-376,377,Z-75),(-376,377,Z-72),8.6,pale,28,11)
    moving.append(('Handle GEAR',dial_frame(-376,377,Z-4),first,len(faces)))
    disc(398,386,Z-3,36,pale,4)
    ring(398,386,Z-4,36,3,worn,3)
    for i in range(6):
        for s in (-1,1):
            wide = (30-abs(i-2.5)*3.2)
            box(398+s*(wide*.5+1.4),366+i*8,Z-3.6,wide-1,3.6,1.4,shroud,1.6)
    disc(398,386,Z-4,3,grey,2)

# --- Head-up display ----------------------------------------------------------------------
# These parts stand upright, in front of the pilot's eyes.
deep = lambda y: 753-(-4-y)*.2414
HALF, NARROW, CROWN, SHOULDER, FOOT = 117, 86, -168, -126, 62
PANE = [(-HALF,FOOT),(-HALF,SHOULDER),(-NARROW,CROWN),(NARROW,CROWN),(HALF,SHOULDER),(HALF,FOOT)]
loft([[(x,y,deep(y)+d) for x,y in PANE] for d in (0,2.4)],glass)
edge = paint('Glass edge', '10191b', .06, .1, .3)
for (x,y),(a,b) in zip(PANE,PANE[1:]):
    rod((x,y,deep(y)),(a,b,deep(b)),1.2,edge,8)
for back,up,r in ((8,0,3.4),(66,14,3.2)):
    # Frames of the two glasses: a flat top with cut corners.
    k = 1+back/800
    run = [(-HALF,SHOULDER+30),(-HALF,SHOULDER),(-NARROW,CROWN),(NARROW,CROWN),(HALF,SHOULDER),(HALF,SHOULDER+30)]
    for (x,y),(a,b) in zip(run,run[1:]):
        rod((x*k,y*k-up,deep(y)+back),(a*k,b*k-up,deep(b)+back),r,hood,8)
    for x,y in run[1:-1]:
        rod((x*k,y*k-up-1,deep(y)+back),(x*k,y*k-up+1,deep(y)+back),r,hood,8)
for s in (-1,1):
    strut = []
    for y,out in ((SHOULDER+18,7),(SHOULDER+24,17),(-60,17),(-52,20),(20,20),(34,22),(FOOT+22,22)):
        z = deep(y)-8
        # Its depth follows the line of sight, so that it hides nothing of the glass.
        far = (z+70)/z
        strut.append([(s*u,y,v) for u,v in [(HALF,z),(HALF+out,z),((HALF+out)*far,z+70),(HALF*far,z+70)][::s]])
    loft(strut,hood)
    # Machined slot along the post, and its fasteners.
    for y in range(-88,40,16):
        box(s*(HALF+10),y,deep(y)-9,4,11,3,boot,1.6)
    for y in (-98,44):
        rod((s*(HALF+10),y,deep(y)-11),(s*(HALF+10),y,deep(y)-7),4.4,grey,6)
# Lens of the projector: a bright bow of glass between two dark lips.
for y0,z0,r,color in ((66,694,3,hood),(84,664,4,hood)):
    rod((-108,y0+4,z0),(108,y0+4,z0),r,color,10)
bow = []
for i in range(25):
    x = -98+i*196/24
    bow.append((x,58+20*(x/98)**2*.9))
start = len(verts)
for x,y in bow:
    verts.extend([(x,y+22,672),(x,y+8,686),(x*.98,y+3,716),(x*.96,y+6,760)])
lens = paint('Projector', 'a9c98a', .5, .1, .12)
for i in range(24):
    for j in range(3):
        p = start+i*4+j
        face_ids((p,p+1,p+5,p+4),lens,True)
box(0,100,676,226,22,70,panel,3)
for s in (-1,1):
    box(s*106,76,668,22,18,20,hood,3)
    cross(s*106,76,667,3)
box(0,104,735,340,8,240,hood,3)
box(0,96,900,560,8,200,hood,3)

# --- Pedestal between the feet ------------------------------------------------------------
box(0,556,640,190,104,30,shell,4,bevel=1.5)
sheet([(-84,512),(84,512),(84,600),(-84,600)],639,3)
edges(0,556,638,77,37)
label(12,521,638.6,'ЗАПРАВКА',6.4,white)
line(-46,516,-46,592,638.4,white,1.2)
for x,up,low in ((-66,'БЛИЖН','ДАЛЬН'),(-22,'ШТАНГА','УБР'),(18,'КРАНЫ','ОТКР'),(60,'ШТАНГА\nАВАР','ВЫПУСК')):
    label(x,536,638.6,up,4.6,white)
    bat(x,560,638.6,yellow,-1 if x < 30 else 0)
    label(x,584,638.6,low,4.6,white)
for s in (-1,1):
    # Cooling ribs and strap under each display, and the oxygen bottle's bracket.
    box(s*165,508,700,128,60,40,panel,3)
    for i in range(6):
        box(s*165,484+i*9,697,120,4,6,boot,1)
    box(s*165,546,690,134,14,8,boot,3)
    for x in (120,190):
        box(s*x,546,687,6,18,4,worn,1)
    rod((s*268,520,690),(s*268,520,640),20,amber,24)
    rod((s*268,520,640),(s*268,520,636),21.4,grey,24)
    plate([(s*96,470),(s*250,470),(s*250,482),(s*96,482)],668,60,shell)
    plate([(s*82,606),(s*95,606),(s*95,900),(s*82,900)],650,120,shell)
for x in (-30,30):
    rod((x,610,700),(x,860,760),9,boot,16)

build('Flanker instruments','models/interior/flanker_front.glb','Flanker',(-.512,-.70))

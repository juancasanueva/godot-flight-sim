"""F/A-18F front: glareshield, the panel with its displays, head-up display, quarter panels and
pedestal. Run from repo root in Blender.

Millimetres right, down and forward from the pilot's eye. Units are dark and worn; the sheets
that carry them are pale blue-grey enamel.
"""
from functools import partial
from math import cos, sin, tau
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth

front_kit.PRINTED = True

for coat,rgb in [(frame,'7e8791'),(rim,'6d7176'),(screw,'77787a'),(panel,'45484d'),(hood,'434446'),(boot,'2d2f33'),(black,'26282c'),(face,'121416'),
        (key,'92979f'),(alloy,'bab9b4'),(caution,'8a6a22'),(red,'b03226'),(yellow,'dca21f')]:
    recolor(coat,rgb)
shell = paint('Phosphate', '929ba6', .10, .10, .55)
pale = paint('Knobs', '969ca3', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0b0b0c', .02, .0, .95)
worn = paint('Machined edges', 'a3a5a6', .10, .5, .4)
dark_key = paint('Legend caps', '303236', .1, .0, .5)
tin = paint('Unit frame', '53565b', .11, .2, .55)
gun = paint('Bronze rim', '5b564f', .1, .4, .45)
orange = paint('Orange band', 'c9581d', .1, .0, .5)
snow = paint('White keys', 'd3d5d3', .1, .0, .5)
housing = paint('Worn enamel', '8d9292', .1, .2, .5)
seam = paint('Glass edge', '9db3b4', .06, .1, .3)
GREEN, AMBER, RED = '3fae5e', 'd8902a', 'd8452c'

BOARD = 744 # Front of the sheets.
UNIT = 738 # Front of most units.
head = partial(phillips, color=screw)


# --- Small parts ------------------------------------------------------------------------------------
def snap(x, y, z, way_=1, lean=0, live=None, long=22, r=3.4):
    """Steel toggle in an orange boot."""
    disc(x,y,z-.8,8.2,boot)
    ring(x,y,z-4.4,6.8,2.2,alloy,4.4,24)
    rod((x,y,z-7),(x,y,z-1),3,orange,18,4.8)
    first = len(faces)
    d, e = (0,0) if live else (-6.4*way_,6.4*lean)
    rod((x+e*.8,y+d*.8,z-long+3),(x,y,z-3),2.3,alloy,14,1.9)
    rod((x+e*1.45,y+d*1.45,z-long-8),(x+e*.8,y+d*.8,z-long+3),r,alloy,18,2.5)
    rod((x+e*1.58,y+d*1.58,z-long-10.4),(x+e*1.45,y+d*1.45,z-long-8),r*.55,alloy,18,r)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def tap(x, y, z, w, h, word='', size=4, upright=None, deep=6):
    """Grey key of a display in its well; its white bar stands or lies."""
    box(x,y,z-.8,w+2.4,h+2.4,4,shroud,1.4,bevel=.4)
    casting(ringed(x,y,w,h,1.2,2),z-deep,deep,key,1.1)
    if word:
        label(x,y,z-deep,word,size,boot)
    elif upright is not None:
        line(x-(0 if upright else w*.3),y-(h*.3 if upright else 0),x+(0 if upright else w*.3),y+(h*.3 if upright else 0),z-deep-.2,white,1.5)


def dark(x, y, z, w, h, word, size=4, deep=5):
    """Black key with white letters."""
    box(x,y,z-.8,w+2.2,h+2.2,4,shroud,1.2,bevel=.4)
    casting(ringed(x,y,w,h,1.2,2),z-deep,deep,dark_key,1)
    if word:
        label(x,y,z-deep,word,size,white)


def torus(x, y, z, R, r, color, n=48, m=16):
    first = len(verts)
    for i in range(n):
        a = i*tau/n
        verts.extend((x+(R+r*cos(j*tau/m))*cos(a),y+(R+r*cos(j*tau/m))*sin(a),z+r*sin(j*tau/m)) for j in range(m))
    for i in range(n):
        for j in range(m):
            p, q = first+i*m, first+(i+1)%n*m
            face_ids((p+j,q+j,q+(j+1)%m,p+(j+1)%m),color,True)


def hazard(x0, y0, x1, y1, z, step=6):
    slanted(x0,y0,x1,y1,z,(yellow,shroud),step)


# --- Sheets and glareshield --------------------------------------------------------------------------
def lip_depth(y):
    """The lip leans: its crown is nearest to the pilot."""
    return 640+.22*(y-109)


def aim(x, y):
    """Point of the lip on the line of sight through a point 688 mm ahead."""
    z = (640-.22*109)/(1-.22*y/688)
    return x*z/688, y*z/688


LIP = [tuple(p) for p in smooth([Vector(aim(*p)) for p in [(0,118),(94,118),(150,121),(200,132),(246,154),(288,190),(317,232),(332,276),(336,330),(331,392)]],5)]


def behind(p, k=.985):
    z = lip_depth(p[1])
    return p[0]*BOARD/z*k, p[1]*BOARD/z*k


BACK = [behind(p) for p in LIP]


def structure():
    plate([(-x,y) for x,y in BACK[:0:-1]]+BACK,BOARD+4,3,shroud)
    for s in (-1,1):
        X = lambda pts: [(s*x,y) for x,y in pts]
        # Black side sheets that carry the narrow units, and the pale one under the displays.
        plate(X([(262,232)]+[(x,y) for x,y in BACK if x > 270]+[(336,400),(262,400)]),BOARD,4,panel)
        plate(X([(0,398),(335,398),(335,560),(0,560)]),BOARD,4,shell)
        # Rail with lightening holes, folded forward along both edges.
        rows = [(559,BOARD+12),(559,BOARD+1),(561,BOARD-1),(587,BOARD-1),(589,BOARD+1),(589,BOARD+16)]
        solid([[(s*x,y,z) for y,z in rows] for x in (101,335)],shell)
        for i in range(6):
            x = s*(121+i*38)
            disc(x,574,BOARD-1.2,7.6,shroud,.3)
            lathe(x,574,[(7.3,BOARD+1),(7.4,BOARD-1.6),(8.2,BOARD-2.3),(9.4,BOARD-1.6),(9.8,BOARD-.8)],shell,32)
        for x in (110,140,178,216,254,292,328):
            rivet(s*x,584,BOARD-1,1.9,shell)
            rivet(s*x,564.4,BOARD-1,1.9,shell)
        # Dark between the rail and the floor.
        plate(X([(100,589),(335,589),(335,600),(100,600)]),BOARD+18,3,shroud)


def cowl():
    """A thin sheet with a rolled edge."""
    n = len(LIP)
    out = []
    for i,p in enumerate(LIP):
        a, b = Vector(LIP[max(i-1,0)]), Vector(LIP[min(i+1,n-1)])
        d = (b-a).normalized()
        out.append(Vector((d.y,-d.x)) if i else Vector((0,-1)))
    path = [Vector((*p,lip_depth(p[1]))) for p in LIP]
    for s in (-1,1):
        first = len(verts)
        for i in range(10):
            a = tau*i/10
            verts.extend((s*(p.x+o.x*3.4*sin(a)),p.y+o.y*3.4*sin(a),p.z+3.4-3.4*cos(a)) for p,o in zip(path,out))
        for j in range(10):
            for i in range(n-1):
                a, b = first+j*n+i, first+((j+1)%10)*n+i
                face_ids((a,a+1,b+1,b) if s > 0 else (b,b+1,a+1,a),hood,True)
        sheet = []
        for z in (0,26,60,BOARD):
            row = []
            for p in path:
                depth = p.z+4+z if z != BOARD else BOARD
                k = depth/p.z*(1-.015*(depth-p.z)/(BOARD-p.z))
                row.append((p.x*k,p.y*k,depth))
            sheet.append(row)
        for lift in (2,-1.4): # Its upper side, and the one that the pilot sees.
            start = len(verts)
            for row in sheet:
                for (x,y,z),o in zip(row,out):
                    verts.append((s*(x+o.x*lift),y+o.y*lift,z))
            for j in range(len(sheet)-1):
                for i in range(n-1):
                    a, b = start+j*n+i, start+(j+1)*n+i
                    ids = (a,b,b+1,a+1)
                    p, q, r = (Vector(verts[k]) for k in (a,b,a+1))
                    if (q-p).cross(r-p).dot(Vector((s*out[i].x,out[i].y,0))*lift) < 0:
                        ids = ids[::-1]
                    face_ids(ids,hood,True)
        # Deck ahead of it, below every line of sight that passes over the lip.
        start = len(verts)
        for row in (sheet[-1],[(x*1.0,y*1.09,860) for x,y,z in sheet[-1]],[(x*.86,y*1.1+16,1010) for x,y,z in sheet[-1]]):
            verts.extend((s*x,y,z) for x,y,z in row)
        for j in range(2):
            for i in range(n-1):
                a, b = start+j*n+i, start+(j+1)*n+i
                ids = (a,b,b+1,a+1)
                face_ids(ids if s > 0 else ids[::-1],hood,True)
        # Screws along the bead, from the crown down.
        run, last = 0, path[5]
        for p,o in zip(path[5:],out[5:]):
            run += (p-last).length
            last = p
            if run > 64:
                run = 0
                rod((s*(p.x+o.x*1.4),p.y+o.y*1.4,p.z-1),(s*(p.x+o.x*1.4),p.y+o.y*1.4,p.z+4),2.2,screw,12)


# --- Head-up display --------------------------------------------------------------------------------------
def pane_z(y):
    return 784-(120-y)*.2414


def head_up():
    # Box of its controls: worn metal, its face tipped toward the pilot.
    F = 668
    side = [(119,F+7),(122,F),(150,F-1),(155,F+5),(156,BOARD),(119,BOARD+36)]
    solid([[(x,y,z) for y,z in side] for x in (-89,89)],housing)
    for s in (-1,1): # Flanges with their screws.
        solid([[(s*x,y,z) for y,z in [(124,F+16),(150,F+16),(152,F+20),(152,BOARD),(124,BOARD)]] for x in (88,95)],housing)
        head(s*83,127,F-.6,2)
        head(s*83,146,F-.8,2)
    casting(plain(0,125,82,147,9),F-2.4,5,housing,1)
    for x,y in ((8,136),(38,129),(38,143)):
        head(x,y,F-2.4,1.9)
    for y,name,rgb,word in ((131,'GO','6fe08a','GO'),(141.6,'NO GO','e8c23a','NO GO')):
        ring(56,y,F-5.4,4.4,1.3,alloy,3.4,28)
        lathe(56,y,[(.05,F-6),(1.8,F-5.6),(3.1,F-4)],bulb(name,rgb,.35,.6),24)
        label(47,y,F-2.4,word,3,boot)
    ring(71,133,F-6,5,1.6,alloy,4,24)
    rod((71,133,F-13),(71,133,F-3),3.2,pale,20,3.6)
    label(71,142.4,F-2.4,'BIT',3.4,boot)
    label(-46,136,F-.6,'F/A-18F',5.4,boot)

    # Window of the projector, dark and deep, between the arms.
    solid([[(-88,y,z),(88,y,z),(88,y+3,z),(-88,y+3,z)] for y,z in ((116,BOARD-10),(118,BOARD+60))],boot)
    disc_ = [(cos(a)*56,sin(a)*24) for a in [i*tau/40 for i in range(40)]]
    loft([[(u*k,116-d,BOARD+26+v*k) for u,v in disc_] for k,d in ((1.05,0),(1.05,2),(.96,2.4),(.92,.6))],gun,True,False)
    loft([[(u*.93,115.8-d,BOARD+26+v*.93) for u,v in disc_] for d in (0,.4)],crt)
    # Camera with its domed top at the foot of the glass.
    solid([[(-17,y,z),(17,y,z),(17,y,z+30),(-17,y,z+30)] for y,z in ((118,722),(104,722))],housing)
    rod((0,97,716),(0,97,760),12.6,housing,36)
    lathe(0,97,[(.05,717.4),(8,717.2),(9,714.4),(12,714),(12.8,717)],gun,36)
    disc(0,97,715.8,8,crt,1.4)
    for s in (-1,1):
        head(s*13,112,722,2.2)

    # The combiner: clear, its head cut to six sides, with a second glass behind it.
    pane = [(-88,116),(88,116),(96,10),(97,-52),(62,-113),(-62,-113),(-97,-52),(-96,10)]
    solid([[(x,y,pane_z(y)+d) for x,y in pane] for d in (0,2.4)],glass)
    back = lambda x, y: (x*1.10,y*1.08-17,pane_z(y)+66)
    def rail(points, w, color):
        rows = []
        for x,y,z in points:
            rows.append([(x,y-w*.5,z-1.6),(x,y+w*.5,z-1.6),(x,y+w*.5,z+2.4),(x,y-w*.5,z+2.4)])
        solid(rows,color)
    crown = [(-97,-52),(-62,-113),(62,-113),(97,-52)]
    rail([(x,y,pane_z(y)+1) for x,y in crown],2.6,seam)
    rail([back(x,y) for x,y in crown],3,seam)
    for s in (-1,1):
        for y0,y1 in ((-52,20),):
            a, b = back(s*97,y0), back(s*96,y1)
            rod(a,b,1.1,seam,8)
        # Arm beside the glass: a front bar, a thinner one behind, and struts between them.
        x_ = lambda y: 95+(116-y)*.052
        front, rear = [], []
        for y,w,d in [(118,15,30),(60,12.4,22),(0,10.4,17),(-50,9.4,14),(-62,9,12)]:
            x, z = x_(y), pane_z(y)
            front.append([(s*(x-1),y,z-10),(s*(x+.6),y,z-12),(s*(x+w-1.6),y,z-12),(s*(x+w),y,z-10),(s*(x+w),y,z-10+d*.6),(s*(x-1),y,z-10+d*.6)])
        solid(front,gun)
        for y,off in [(118,64),(40,50),(-30,36),(-58,20)]:
            x, z = x_(y)+4, pane_z(y)
            rear.append([(s*(x-1),y,z+off-4),(s*(x+7),y,z+off-4),(s*(x+7),y,z+off+4),(s*(x-1),y,z+off+4)])
        solid(rear,gun)
        for y0,y1 in ((96,60),(60,20),(20,-18),(-18,-46)):
            t = lambda y: 64-(118-y)*.235
            x = s*(x_(y0)+6)
            rod((x,y0,pane_z(y0)-2),(s*(x_(y1)+6),y1,pane_z(y1)+t(y1)-3),2.4,gun,8)
        for y in (92,34,-20): # Bright rubbed screws.
            head(s*(x_(y)+6.4),y,pane_z(y)-12,2.2)
        # Clamp and roller on top.
        z = pane_z(-60)
        rod((s*96,-66,z-4),(s*113,-66,z-4),6.4,gun,24)
        rod((s*113,-66,z-4),(s*115,-66,z-4),3.6,alloy,18)
        rod((s*94.6,-66,z-4),(s*96,-66,z-4),4,alloy,18)
        # Foot, bolted on the box.
        solid([[(s*x,y,z) for x,y in [(84,112),(118,112),(118,121),(84,121)]] for z in (736,800)],gun)
        for x in (90,112):
            head(s*x,117,736,2)


def indexer():
    """Angle of attack lights beside the left arm."""
    casting(plain(-131,45,-107,97,3),722,26,boot,1.6)
    rod((-113,97,735),(-106,122,742),5,boot,14)
    for y in (49,93):
        head(-119,y,722,1.7)
    ring(-119,71,721.2,5,1.4,paint('AoaOnSpeed','8b641f'),1,28)
    for v,mat in [(1,paint('AoaLow','832b25',.6)),(-1,paint('AoaHigh','2c6531',.34))]:
        # On top the green V asks for the nose down; below, the red one for the nose up.
        for u in (-1,1):
            for k in (0,4.4):
                line(-119+u*1.2,71+v*(9+k),-119+u*6,71+v*(14.6+k),721.4,mat,1.6)


# --- Warning lights under the glareshield ----------------------------------------------------------------
def warnings():
    Z = UNIT-2
    for s in (-1,1):
        unit(rounded([(s*x,y) for x,y in [(104,134),(200,138),(214,152),(208,188),(104,188)]],4,3),Z,panel,14,[(s*203,152),(s*110,138)],2.2)
        for i in range(8): # Grille beside the box of the head-up display.
            solid([[(s*x,141+i*5.4,Z-2.4),(s*x,143+i*5.4,Z-1.2),(s*x,143.6+i*5.4,Z+1),(s*x,141+i*5.4,Z+1)] for x in (106,112)],boot)
    for s,name in ((-1,'FIRE L'),(1,'FIRE R')):
        push_light(s*189,163,Z-1,24,24,name,'FIRE','PUSH')
    box(-162,163,Z-3,25,23,7,boot,1.4,bevel=1)
    box(-162,163,Z-4.4,21,19,3,shroud,.8)
    label(-162,163,Z-4.4,'MASTER\nCAUTION',4.6,caution)
    push_light(162,163,Z-1,24,23,'APU FIRE','APU','FIRE')
    columns = [(-1,[[('L BLEED',RED),('SPD BRK',GREEN),('L BAR',RED),('LAUNCH',GREEN),('',GREEN)],
                    [('R BLEED',RED),('RCDR ON',GREEN),('XMIT',GREEN),('STBY',GREEN),('',GREEN)]]),
               (1,[[('REC',GREEN),('JAM ON',GREEN),('DCOY ON',GREEN),('CW',RED),('MISSILE',RED)],
                   [('SAM',RED),('AI',RED),('AAA',RED),('DPLY',GREEN),('',GREEN)]])]
    for s,pair in columns:
        for i,column in enumerate(pair):
            x = -139+i*18.4 if s < 0 else 120.6+i*18.4
            for j,(word,rgb) in enumerate(column):
                if word:
                    sign(x,144+j*9,Z-1,16.4,7,'L BAR' if word == 'LAUNCH' else word,3.8,word,rgb)
                else:
                    blank(x,144+j*9,Z-1,16.4,7)


def push_light(x, y, z, w, h, name, up, low):
    """Push light split in four by a dark cross."""
    box(x,y,z-2,w,h,6,boot,1.4,bevel=1)
    glow = bulb(name,'d8351f',.12)
    for u in (-1,1):
        for v in (-1,1):
            box(x+u*w*.215,y+v*h*.215,z-4,w*.37,h*.37,4,dark_key,.8,bevel=.7)
    label(x,y-h*.215,z-4.2,up,5.4,glow)
    label(x,y+h*.215,z-4.2,low,5.4,glow)


# --- Displays --------------------------------------------------------------------------------------------------
def display(title, x, y, z, side, pitch, low):
    """Display with twenty keys. Its two knobs sit in the lower corners, or in the upper ones."""
    h, n = side/2, 5
    outer = ringed(x,y,side+40,side+40,(27,27,5,5) if low else (5,5,14,14),n,False)
    collar(outer,ringed(x,y,side+7,side+7,15,n),z,z+26,panel,black,z+2.8)
    lay = lambda t, r, d: [(*p,d) for p in ringed(x,y,side+t,side+t,r,n)]
    loft([lay(-.6,11,z+2),lay(.6,11.4,z+1.2),lay(4,13,z-.4),lay(7.4,15,z-1.6),lay(9.6,16,z-1),lay(10.4,16.4,z+1)],black,True,False)
    screen(title,x,y,z+2.4,side,side,crt)
    for i in (-1,1):
        for j in range(-2,3):
            tap(x+(h+12)*i,y+pitch*j,z,10,10,upright=False)
            tap(x+pitch*j,y+(h+12)*i,z,10,10,upright=True)
        for j in range(-3,3): # Ridges keep the finger off the next key.
            k = pitch*(j+.5)
            for a,b,w,v in ((x+(h+12)*i,y+k,9,2.4),(x+k,y+(h+12)*i,2.4,9)):
                if abs(k) < h-2:
                    casting(ringed(a,b,w,v,1.1,2),z-4.4,5,boot,.9)
    v = h+11 if low else -h-11
    for i,word in ((-1,'BRT'),(1,'CONT')):
        a, b = x+(h+11)*i, y+v
        lathe(a,b,[(8.2,z-1.4),(9.6,z-1.2),(10,z)],boot,32)
        milk(a,b,z,7.6,17)
        disc(a,b,z-17.4,4.4,alloy,1)
        label(x+(h-4.6 if low else h-4)*i,y+v+(5.2 if low else -5.2),z,word,4,white)
    for i in (-1,1):
        head(x+(h+16.4)*i,y-(v+(-31 if low else -3)),z,2)
        head(x+(h+16.4)*i,y+v+(-15 if low else 15),z,2)


def displays_():
    for s in (-1,1):
        x = s*187
        display('LEFT' if s < 0 else 'RIGHT',x,273,726,127,20,True)
        # Plate of the day and night knob above it.
        unit(rounded([(x+a,b) for a,b in [(-38,178),(38,178),(50,190),(50,193),(-50,193),(-50,190)]],2,2),728,panel,12)
        arrowed(x,185,728,5.6,14,-52 if s < 0 else 20,'DDI' if s < 0 else None)
        for a,word in ((-20,'NIGHT'),(20,'DAY')):
            label(x+a,183,728,word,4,white)
        # Rubber bosses that carry the unit, and the bar between them.
        solid([[(x+a,y,z) for a in (-70,70)][::1]+[(x+a,y+22,z) for a in (70,-70)] for y,z in ((358,734),(358,BOARD))],panel)
        for i in (-1,1):
            casting(ringed(x+i*56,367,26,18,3,3),726,14,boot,2)
            head(x+i*56,367,726,4)
        box(x,366,731,62,9,5,tin,1.4,bevel=1)
        label(x,366,731,'JACKSCREW  UNIT INSTALLATION',3.2,white)
    display('CENTRE',0,483,728,155,24,False)
    # The boss under the centre display with its three jacks.
    casting(plain(-60,582,60,600,3),736,30,tin,1.4)
    for i in range(-1,2):
        lathe(i*17,591,[(3,735),(3.4,731.6),(4.8,731.4),(5.4,736)],alloy,20)
        disc(i*17,591,735,3,shroud,1)
    for s in (-1,1):
        head(s*46,591,736,4)


# --- Touchscreen and the controls of the head-up display ----------------------------------------------------------
def touch():
    Z, n = 728, 3
    collar(ringed(0,233,180,150,4,n),ringed(9,220,142,112,3,n),Z,Z+24,panel,black,Z+2.6)
    lay = lambda t, d: [(*p,d) for p in ringed(9,220,136+t,106+t,2,n)]
    loft([lay(-1.4,Z+2),lay(0,Z+1),lay(6,Z-1.4),lay(8,Z-1),lay(8.6,Z+1)],black,False,False)
    screen('TOUCH',9,220,Z+2.4,134,104,crt)
    for y,word,r in [(176,'VOL',6.6),(203,'COMM 1',5.4),(231,'COMM 2',5.4),(259,'VOL',6.6)]:
        arrowed(-76,y,Z,r,15,40 if y < 200 else -36)
        label(-76,y+12.6,Z,word,3.9,white)
    dark(-75,288,Z,12,11,'ID',5)
    for x,left,right in [(-44,'OFF','BRT'),(-7,'','CONT'),(29,'','SYM')]:
        arrowed(x,290,Z,7.2,16,-34)
        label(x-15,299,Z,left,4,white)
        label(x+15,299,Z,right,4,white)
    dark(66,288,Z,15,14,'EM\nCON',4.6)
    for x,y in [(-85,163),(85,163),(-85,302.6),(85,302.6),(84,276),(-20,278)]:
        head(x,y,Z,2.2)


def glass_controls():
    Z = UNIT-2
    unit(rounded([(-89,311),(89,311),(89,353),(54,353),(49,384),(-49,384),(-54,353),(-89,353)],3,3),Z,panel,16,
        [(-84,316),(84,316),(-84,348),(84,348),(0,316)],2.2)
    for x,up,low,right in [(-73,'NORM','REJ 2','REJ 1'),(-14,'DAY','NIGHT',''),(43,'W/B','OFF','VID')]:
        ring(x,334,Z-.5,9.6,.8,white,1,40)
        snap(x,334,Z,1 if x < 0 else 0,.2)
        label(x,321.4,Z,up,3.9,white)
        label(x,347.6,Z,low,3.9,white)
        if right:
            label(x+13.4,334,Z,right,3.6,white,tau/4)
    for x,word,turn in [(-44,'BRT',34),(15,'BLK LVL',-24),(72,'BAL',12)]:
        arrowed(x,334,Z,8 if x < 60 else 9,17,turn)
        label(x,320.6,Z,word,3.9,white)
    arrowed(-37,368,Z,7,16,-40)
    label(-37,356.4,Z,'AOA',3.9,white)
    for x,word,right,up in [(-8,'ALT','BARO\n\nRDR',1),(24,'ATT','INS\nAUTO\nSTBY',0)]:
        ring(x,368,Z-.5,9,.8,white,1,40)
        snap(x,368,Z,up)
        label(x,356,Z,word,3.9,white)
        label(x+16,368,Z,right,3.5,white)
    for s in (-1,1): # Jackscrews at both sides of its foot.
        casting(ringed(s*71,368,28,26,4,3),Z+2,14,boot,2)
        lathe(s*71,368,[(3.4,Z-7),(4,Z-9.6),(7,Z-9.8),(8.2,Z-8),(8.6,Z+3)],pale,28)
        disc(s*71,368,Z-7.4,3.6,shroud,1)


# --- Left edge: master arm and emergency jettison ---------------------------------------------------------------------
def left_edge():
    Z = UNIT
    unit(rounded([(-322,254),(-298,226),(-275,226),(-275,351),(-322,351)],3,3),Z,panel,12,[(-281,232),(-317,346),(-280,346),(-316,262)],2)
    for y,word,rgb in [(240,'READY',GREEN),(250,'DISCH',AMBER)]:
        sign(-290,y,Z-1,20,8,word,4.4,word,rgb)
    hazard(-319,260,-277,276,Z-.6,4.8)
    casting(plain(-306,262.4,-280,273.6,1.4),Z-6,6,dark_key,1.2)
    label(-293,268,Z-6,'FIRE\nEXTGH',4.4,white)
    for y,word in [(286,'A/A'),(298,'A/G')]:
        sign(-298,y,Z-1,23,9.4,word,6.4,word,GREEN)
    label(-298,309,Z,'ARM',4.4,white)
    ring(-298,323,Z-.5,9.6,.8,white,1,40)
    snap(-298,323,Z,live='ARM',long=24)
    label(-298,337.6,Z,'SAFE',4.4,white)
    tall(-281,316,Z,'MASTER',4.4,6.4)
    unit(plain(-322,354,-274,394,4),Z,panel,12)
    label(-298,359,Z,'EMERG JETT',4.4,white)
    x, y = -298, 377.6
    disc(x,y,Z-1,17.4,shroud,1)
    torus(x,y,Z-10,14.4,2.9,yellow)
    rod((x,y,Z-9),(x,y,Z),13,yellow,40)
    disc(x,y,Z-9.6,12,shroud,1)
    for t in (-7.4,0,7.4):
        h, c, s = (11.6**2-t*t)**.5*.94, cos(-.8), sin(-.8)
        plate([(x+u*c-v*s,y+u*s+v*c) for u,v in [(-h,t-1.8),(h,t-1.8),(h,t+1.8),(-h,t+1.8)]],Z-9.9,.3,yellow)
    box(x,y,Z-10.6,17,9,1.2,shroud,.6)
    label(x,y,Z-10.6,'PUSH TO\nJETT',3.8,white)


# --- Right edge: seeker cooling, helmet and spin recovery ------------------------------------------------------------------
def right_edge():
    Z = UNIT
    unit(rounded([(322,254),(298,226),(275,226),(275,328),(322,328)],3,3),Z,panel,12,[(281,232),(317,323),(280,323),(316,264)],2)
    label(297,236,Z,'IR COOL',4.4,white)
    label(294,243,Z,'ORIDE',3.8,white)
    ring(294,257,Z-.5,9.6,.8,white,1,40)
    snap(294,257,Z,0)
    label(294,270.6,Z,'OFF',3.8,white)
    label(310,259,Z,'NORM',3.8,white,tau/4)
    label(297,281,Z,'HMD',4.8,white)
    arrowed(296,299,Z,8.6,17,-140)
    label(284,315,Z,'OFF',4.2,white)
    label(309,315,Z,'BRT',4.2,white)
    unit(plain(274,331,322,394,4),Z,panel,12)
    slanted(277,344,319,383,Z-.6,(yellow,shroud,snow,shroud),5.4)
    label(298,337.6,Z,'SPIN RCVY',4.4,white)
    casting(plain(281,350,299,377,2),Z-3,4,panel,1)
    snap(290,363,Z-3,-1)
    label(290,389,Z,'NORM',4.4,white)
    # Hinged cover, folded open beside the switch.
    solid([[(303,y,Z-1),(307,y,Z-17),(320,y,Z-19),(322,y,Z-15),(322,y,Z-1)] for y in (346,381)],yellow)
    for i in range(4):
        y = 349+i*8.4
        plate([(307.4,y+3),(319.6,y-1.4),(319.6,y+2.6),(307.4,y+7)],Z-19.4,.4,boot)
    rod((321,344,Z-6),(321,383,Z-6),2.6,alloy,12)


# --- Left lower: stores to jettison, gear lights and the engine display ----------------------------------------------------
def left_lower():
    Z = UNIT
    unit(plain(-329,402,-277,556,4),Z,panel,12,[(-324,407),(-282,407),(-324,551),(-282,551)],2)
    label(-303,413,Z,'SELECT JETT',4,white)
    dark(-303,424,Z,18,11,'CTR',5)
    for j,(a,b) in enumerate([('LI','RI'),('LM','RM'),('LO','RO')]):
        for x,word in ((-314,a),(-292,b)):
            dark(x,440+j*14.6,Z,17,11.4,word,5)
    label(-303,486,Z,'LDG GEAR',3.8,white)
    sign(-303,494,Z-1,19,7.4,'NOSE',4.6,'NOSE',GREEN)
    sign(-314,504.4,Z-1,19,7.4,'LEFT',4.6,'LEFT',GREEN)
    sign(-292,504.4,Z-1,19,7.4,'RIGHT',4.6,'RIGHT',GREEN)
    for j,(word,rgb) in enumerate([('FLAPS',AMBER),('HALF',GREEN),('FULL',GREEN)]):
        sign(-303,518+j*10.4,Z-1,20,7.6,word,4.8,word,rgb)

    Z, n = 730, 4
    collar(ringed(-191,462,162,120,5,n),ringed(-187,460,121,95,3,n),Z,Z+22,tin,black,Z+2.6)
    lay = lambda t, d: [(*p,d) for p in ringed(-187,460,115+t,89+t,2,n)]
    loft([lay(-1,Z+2),lay(0,Z+1),lay(6,Z-1.4),lay(8,Z-1),lay(8.6,Z+1)],black,False,False)
    screen('ENGINES',-187,460,Z+2.4,115,89,crt)
    for y,word in [(430,'BINGO'),(461,'MODE'),(492,'BRT')]:
        label(-261,y-12.4,Z,word,4.2,white)
        if word == 'BRT':
            arrowed(-261,y,Z,6.6,15,40)
        else:
            dark(-261,y,Z,13,13,'-  +' if word == 'BINGO' else '',5)
    for x,y in [(-267,407),(-115,407),(-267,517),(-115,517),(-120,462)]:
        head(x,y,Z,2.4)
    label(-187,407.6,Z,'L      ENGINE      R',4.4,white)
    unit(plain(-272,526,-106,558,3),UNIT,panel,12,[(-267,531),(-111,531),(-267,553),(-111,553)],2)
    label(-219,532,UNIT,'VIDEO  RECORD',4.2,white)
    for x,right in [(-251,'HMD\nLDDI\nRDDI'),(-213,'HUD\nRDDI\nMPCD'),(-175,'MAN\nOFF\nAUTO')]:
        snap(x,545,UNIT,1 if x < -200 else 0,long=17)
        label(x+16,545.6,UNIT,right,3.7,white)
    for x,word in ((-144,'HDG'),(-121,'CRS')):
        snap(x,546,UNIT,0,long=17)
        label(x,533,UNIT,word,4.2,white)


# --- Right lower: standby instruments ------------------------------------------------------------------------------------------
def knots(v):
    """Hundreds of knots, stretched at the slow end."""
    return v*.36 if v < 100 else 36+(v-100)*.54 if v < 400 else 198+(v-400)*.35


def dial(x, y, r, title, f, majors, minors, words_, size, texts=()):
    """Small square instrument with its face at the bottom of a turned bezel."""
    Z = UNIT
    unit(ringed(x,y,2*r+13,2*r+13,8,3),Z,panel,16,[(x+u*(r+2.4),y+v*(r+2.4)) for u in (-1,1) for v in (-1,1)],2.1)
    d = gauge(x,y,r,Z,False)
    scale_marks(x,y,d,r-.4,f,majors,minors,1,white,.2)
    words(x,y,d+.2,r*.64,f,words_,size)
    for v,word in texts:
        label(x,y+v,d+.2,word,3.2,white)
    return d


def standby():
    Z, n = UNIT, 9
    # Horizon and threat scope: round openings in square cases.
    for x,title,edge,r in ((159,'STANDBY',58,29),(252,'THREATS',62,31)):
        collar(ringed(x,442,86,84,6,n),ringed(x,442,2*r+3,2*r+3,r+1.5,n),Z,Z+16,panel,black,Z+2.6)
        lathe(x,442,[(r-.6,Z+2),(r-.2,Z-4),(r+.6,Z-6.4),(r+2.4,Z-7),(r+4.4,Z-6),(r+5,Z+1)],boot)
        screen(title,x,442,Z+2.2,edge,edge,crt)
        for u in (-1,1):
            head(x+u*37,442-36,Z,2.4)
        head(x-37,442+36,Z,2.4)
    lathe(195,476,[(3,Z-13),(7.4,Z-13.4),(8.2,Z-11),(8.2,Z-5),(6,Z-4),(6,Z)],dark_key,28) # Cage knob.
    label(195,476,Z-13.2,'PULL',3.4,white)
    line(159,418,159,414.6,Z-7.4,white,1.2)
    label(130,477,Z,'TEST',3.6,white)
    arrowed(288,476,Z,5.6,13,-30)
    label(270,480,Z,'INT',4,white)
    dial(138,524,24,'SPEED',knots,range(100,801,100),range(60,801,20),[(i*100,str(i)) for i in range(1,9)],6.4,[(-6,'KNOTS'),(8,'X 100')])
    d = dial(208,524,24,'ALTITUDE',lambda v:v*36,range(10),[i/5 for i in range(50)],[(i,str(i)) for i in range(10)],6)
    for v,w,h,title,m in ((-7.4,24,9,'HEIGHT',crt),(8.6,17,6,'BARO',crt)):
        bezel(208,524+v,d+.2,w,h,.8,1.2)
        screen(title,208,524+v,d-.2,w,h,m)
    rate = lambda v: 270+v*27.5
    dial(278,524,24,'CLIMB',rate,range(-6,7),[i/2 for i in range(-12,13)],[(i,str(abs(i))) for i in (-6,-4,-2,2,4,6)],6,[(-7,'UP'),(8,'DOWN')])
    for x,title in ((138,'SPEED'),(208,'ALTITUDE'),(278,'CLIMB')):
        needle(title,x,524,d-2.6,22.6,.24,2.6,white,.13)
    for x,y in ((106,402),(312,402),(312,486),(312,552),(243,552),(173,552),(106,490)):
        head(x,y,BOARD-.4,2.4)


def compass():
    """Magnetic compass on the right windscreen arch."""
    X, Y, D = 366, 392, 700
    casting(ringed(X,Y,62,64,9,4),D,46,boot,3)
    collar(ringed(X,Y,56,58,8,5),ringed(X,Y,46,38,6,5),D-2.4,D+2,boot,shroud,D+1.6)
    casting(ringed(X,Y,44,36,5,4),D+1.4,.6,shroud,.2)
    first = len(faces)
    compass_card(X,Y,D+15)
    for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        head(X+u*23.6,Y+v*24.4,D-2.4,2.4)
    line(X,Y-17,X,Y+17,D-1,yellow,1)
    box(X,Y+37,D+2,40,9,3,snow,1)
    label(X,Y+37,D+2,'STEER  000  002',3.4,boot)
    solid([[(X+x,Y+y,z) for x,y in [(24,-26),(82,-34),(82,-20),(24,-12)]] for z in (D+18,D+34)],boot)


# --- Quarter panels between the instruments and the consoles -----------------------------------------------------------------------
HINGE, SWING, WIDE = 335, .87, 190


def vent(s):
    """Louvred outlet of the cabin air in its pale frame."""
    x, P = s*361, BOARD
    outer = [(x-20,404),(x+20,404),(x+24,560),(x-24,560)]
    inner = [(x-14,412),(x+14,412),(x+18,552),(x-18,552)]
    collar(outer,inner,P-14,P,shell,shell,P-1)
    plate(inner,P-1.4,1,shroud)
    for i in range(5):
        k = -10+i*5
        slat = [(-1.7,P-12.4),(-.5,P-13),(2.7,P-2),(1.5,P-1.6)] # They turn the air to the pilot.
        solid([[(x+k*w-s*u,y,z) for u,z in (slat if s < 0 else slat[::-1])] for y,w in ((413,1.1),(551,1.5))],worn)
    for y in (480,):
        solid([[(x+u*15.4,y-1.4,P-9),(x+u*15.4,y+1.4,P-9),(x+u*15.4,y+1.4,P-7),(x+u*15.4,y-1.4,P-7)] for u in (-1,1)],worn)


def left_quarter():
    P = BOARD-4
    plate([(-HINGE,384),(-HINGE-WIDE,374),(-HINGE-WIDE,642),(-HINGE,642)],BOARD,14,shell)
    for x,y in ((-343,391),(-343,634),(-388,634),(-520,383),(-520,634),(-520,520)):
        rivet(x,y,BOARD,3,shell)
    vent(-1)
    # Landing gear: a red wheel with a lamp inside, on a striped plate.
    unit(plain(-432,391,-389,494,4),P,panel,10,[(-427,396),(-394,396),(-427,489),(-394,489)],2.2)
    hazard(-430,466,-419,484,P-.6,4)
    hazard(-402,466,-391,484,P-.6,4)
    label(-410.5,403,P,'LDG GEAR',4.8,white)
    label(-398,412,P,'UP',4.6,white)
    label(-410.5,480,P,'DN',4.6,white)
    box(-410,446,P-1,11,56,3,shroud,3)
    first = len(faces)
    rod((-410,446,P-48),(-410,446,P-1),3.6,alloy,16)
    glow = lamp('GEAR UNSAFE','a0281c')
    for i in range(9):
        a = (i-4)*2.7
        k = (1-(abs(a)/16)**2.8)**.5
        rod((-410+a-1.35,446,P-54),(-410+a+1.35,446,P-54),(14.4 if i%2 == 0 else 13.2)*k,glow if i in (3,5) else red,40)
    moving.append(('Handle GEAR',dial_frame(-410,446,P-1),first,len(faces)))
    # Launch bar, flaps, lights and brakes.
    unit(rounded([(-519,391),(-435,391),(-435,494),(-472,494),(-472,530),(-519,530)],4,3),P,panel,10,[(-514,396),(-440,396),(-440,489),(-514,525),(-477,525)],2.2)
    for x,y,up,mid,low,on in [(-452,416,'EXTEND','','L BAR',-1),(-498,416,'LDG LIGHT','','OFF',1),(-498,460,'ANTI SKID','','OFF',1),(-498,503,'FIELD','','CARRIER',1)]:
        label(x,y-15,P,up,4.4,white)
        label(x,y+14.6,P,low,4.4,white)
        snap(x,y,P,on)
    label(-498,483,P,'HOOK BYPASS',3.8,white)
    label(-458,445,P,'FLAP',5,white)
    for y,word in [(456,'AUTO'),(469,'HALF'),(482,'FULL')]:
        label(-470,y,P,word,4.2,white)
    first = len(faces) # Lever with a flat pale end, shaped like a flap.
    rod((-449,469,P-22),(-449,469,P-3),2.6,alloy,14)
    solid([[(x,y,z) for y,z in [(463,P-24),(466,P-34),(472,P-34),(475,P-24),(472,P-20),(466,P-20)]] for x in (-458,-440)],pale)
    moving.append(('Switch FLAP',dial_frame(-449,469,P-3),first,len(faces)))
    # Selective jettison: a dial around a red push button.
    unit(rounded([(-468,498),(-389,498),(-389,558),(-468,558)],4,3),P,panel,10,[(-463,553),(-394,553)],2.2)
    x, y = -428, 533
    label(x,505,P,'SELECT JETT',4.8,white)
    lathe(x,y,[(13,P-20),(14.6,P-20.6),(15.6,P-18),(16.4,P-3),(16.8,P)],pale,48)
    disc(x,y,P-19,13.4,pale,2)
    torus(x,y,P-21,10.6,1.6,alloy,40,10)
    lathe(x,y,[(.05,P-25),(8,P-25),(9.6,P-23.6),(9.8,P-18)],red,36)
    label(x,y,P-25,'JETT',5.6,white)
    for a,word in [(-78,'L FUS'),(-38,'SAFE'),(38,'RACK'),(78,'R FUS')]:
        u, v = way(a)
        label(x+u*28,y+v*22,P,word,4,white)
        line(x+u*17,y+v*17,x+u*19.6,y+v*19.6,P-.4,white,.8)
    # Emergency and parking brake: a yellow pull on its striped plate.
    unit(plain(-468,562,-389,616,4),P,panel,10,[(-463,611),(-394,611)],2.2)
    hazard(-466,564,-391,574,P-.6,5)
    hazard(-466,602,-458,612,P-.6,5)
    for q,word in ((-406,'EMERG\nBRK\nPULL'),(-406,'')):
        label(q,588,P,word,4.8,white)
    label(-438,609,P,'PARK BRK  TURN + PULL',3.9,white)
    first = len(faces)
    rod((-440,588,P-26),(-440,588,P-3),4.4,alloy,16)
    solid([[(-440+u*c-v*s,588+u*s+v*c,z) for u,v in [(-25,-5),(25,-5),(28,0),(25,5),(-25,5),(-28,0)]]
        for z,c,s in ((P-38,cos(.35)*.92,sin(.35)*.92),(P-35,cos(.35),sin(.35)),(P-28,cos(.35),sin(.35)),(P-25,cos(.35)*.9,sin(.35)*.9))],yellow)
    label(-440,588,P-38,'EMERG PARK',4.2,shroud,.35)
    moving.append(('Switch BRAKE',dial_frame(-440,588,P-3),first,len(faces)))
    # Brake pressure.
    x, y, r = -495, 556, 15
    unit(ringed(x,y,44,44,8,3),P,panel,10,[(x-17,y-17),(x+17,y+17),(x-17,y+17),(x+17,y-17)],2)
    d = gauge(x,y,r,P,False)
    scale_marks(x,y,d,r-.3,lambda v:-120+v*60,range(0,5),[i/2 for i in range(9)],1,white)
    label(x,y+7,d+.2,'BRAKE',3.4,white)
    needle('BRAKE PRESSURE',x,y,d-2,13.6,.2,2)


def right_quarter():
    P = BOARD-4
    plate([(HINGE,384),(HINGE+WIDE,374),(HINGE+WIDE,642),(HINGE,642)],BOARD,14,shell)
    for x,y in ((343,391),(343,634),(388,634),(520,383),(520,634)):
        rivet(x,y,BOARD,3,shell)
    vent(1)
    # Arresting hook: a pale worn grip in a slot, with a red light above it.
    unit(plain(392,391,430,506,4),P,panel,10,[(397,501),(425,501)],2.2)
    sign(411,400,P-1,26,10,'HOOK',6.2,'HOOK',RED)
    box(411,454,P-1,12,72,3,shroud,3)
    label(411,498,P,'DN',4.6,white)
    first = len(faces)
    rod((411,456,P-36),(411,456,P-1),4,alloy,16)
    casting(rounded([(400,424),(422,424),(422,478),(412,486),(400,478)],5,3),P-50,16,snow,2.4)
    tall(411,452,P-50,'HOOK',8,11.4,boot)
    moving.append(('Handle HOOK',dial_frame(411,456,P-1),first,len(faces)))
    # Landing checklist and the wing fold handle.
    unit(rounded([(436,391),(500,391),(519,430),(519,524),(436,524)],4,3),P,panel,10,[(441,396),(514,519),(441,519),(508,424)],2.4)
    for i,word in enumerate(['LANDING','WHEELS','FLAPS','HOOK','ANTISKID','HARNESS','DISPENSER']):
        label(471,403+i*8.6,P,word,5.4,white)
    label(471,466,P,'WING FOLD',5,white)
    label(471,473,P,'PULL TO REL',3.9,white)
    label(456,518,P,'SPREAD',3.9,white)
    label(496,518,P,'FOLD',3.9,white)
    lathe(474,496,[(.05,P-20),(10,P-20),(12.6,P-18),(13.4,P-2),(13.8,P)],tin,36)
    solid([[(474+a,496+b,z) for a,b in [(-9,-9),(4,-9),(38,-5),(40,0),(38,5),(4,9),(-9,9),(-12,0)]] for z in (P-30,P-20)],tin)
    line(486,496,504,496,P-30.4,white,1.6)
    plate([(502,492),(510,496),(502,500)],P-30.4,.4,white)
    # Hydraulic pressure, thousands of pounds per square inch.
    x, y, r = 412, 535, 20
    unit(ringed(x,y,53,53,9,3),P,panel,14,[(x+u*21,y+v*21) for u in (-1,1) for v in (-1,1)],2.2)
    d = gauge(x,y,r,P,False)
    psi = lambda v: 215+v*58
    scale_marks(x,y,d,r-.3,psi,range(6),[i/2 for i in range(11)],1,white)
    words(x,y,d+.2,r*.62,psi,[(i,str(i)) for i in range(6)],5.6)
    label(x,y+12.4,d+.2,'HYD PRESS',3.2,white)
    needle('HYD L',x,y,d-1.6,18.6,.25,2)
    needle('HYD R',x,y,d-2.8,18.6,.25,2)
    # Caution lights behind their frame.
    unit(plain(436,530,519,600,4),P-2,tin,12,[(441,535),(514,535),(441,595),(514,595)],2.4)
    collar(plain(438.6,537.6,516.4,592.4,2),ringed(477.5,565,74,52,1,3),P-5,P+1,tin,shroud,P-1.6)
    screen('CAUTION',477.5,565,P-2.4,74,52,crt)
    for i in range(1,3):
        box(477.5-37+i*74/3,565,P-4.6,1.2,52,2.4,tin,.2)
    for i in range(1,4):
        box(477.5,565-26+i*13,P-4.6,74,1.2,2.4,tin,.2)
    unit(plain(389,566,433,632,4),P,panel,10,[(394,571),(428,627)],2)
    label(411,575,P,'AV COOL',4.6,white)
    label(411,583,P,'NORM',4,white)
    snap(411,600,P,1)
    label(411,617,P,'EMERG',4.2,white)
    unit(plain(440,606,519,632,3),P,panel,8,[(445,611),(514,627)],2)
    label(479,614,P,'BUNO',4.6,white)
    label(479,624,P,'166620',6.4,white)


# --- Pedestal ------------------------------------------------------------------------------------------------------------------------
def pedestal():
    P = BOARD
    plate([(-101,592),(101,592),(101,820),(92,870),(-92,870),(-101,820)],P+2,3,shell)
    for s in (-1,1):
        solid([[(s*x,y,z) for x,y in [(101,592),(101,820),(92,870),(89,870),(98,820),(98,592)]] for z in (P+3,P+184)],shell)
        for y in (640,700,760,810):
            rivet(s*97,y,P+2,2.6,shell)
    unit(plain(-93,604,93,664,4),P-2,panel,10,[(-88,609),(88,609),(-88,659),(88,659)],2.4)
    hazard(-88,616,-42,654,P-2.6,6.4)
    casting(plain(-77,624,-52,646,2),P-9,8,dark_key,1.4)
    label(-64.5,635,P-9,'JETT\nSEL',6,white)
    label(-62,610,P-2,'ECM JETT',4.6,white)
    for x,word,mid in [(-18,'JAMMER','ON'),(22,'RWR','ON'),(64,'DISPENSER','ON')]:
        label(x,611,P-2,word,4.6,white)
        label(x-14,635,P-2,mid,4,white)
        label(x,655,P-2,'OFF',4.2,white)
        snap(x,635,P-2,1,live='DISPENSER' if word == 'DISPENSER' else None)
    # Clock, then the cabin altimeter.
    x, r, D = 54, 25, P-2
    for y in (702,770):
        unit(ringed(x,y,66,64,9,3),D,panel,14,[(x+u*28,y+v*26.6) for u in (-1,1) for v in (-1,1)],2.4)
        d = gauge(x,y,r,D,False)
        if y < 750:
            scale_marks(x,y,d,r-.4,lambda v:v*6,range(0,60,5),range(60),1,white)
            words(x,y,d+.2,r*.66,lambda v:v*30,[(i,str(i)) for i in range(1,13)],5.4)
            for name,q,w,z,color in [('HOUR',14,3,1.4,white),('MINUTE',21.6,2.2,2.6,white),('SECOND',23,1.1,3.8,yellow)]:
                needle(name,x,y,d-z,q,.2,w,color,.1)
        else:
            cabin = lambda v: 210+v*6
            scale_marks(x,y,d,r-.4,cabin,range(0,51,10),range(0,51,2),1,white)
            words(x,y,d+.2,r*.62,cabin,[(i,str(i)) for i in range(0,51,10)],6)
            label(x,y-6,d+.2,'CABIN',3.6,white)
            label(x,y+7,d+.2,'PRESS ALT',3.2,white)
            needle('CABIN',x,y,d-2,23,.24,2.6,white)
    unit(plain(-93,672,14,736,4),P-2,panel,10,[(-88,677),(9,677),(-88,731),(9,731)],2.2)
    for i,word in enumerate(['CATAPULT','T/O  44000','TRIM  4 - 19','FLAPS HALF','HARNESS']):
        label(-40,684+i*10,P-2,word,5.4,white)
    unit(plain(-93,742,14,804,4),P-2,panel,10,[(-88,747),(9,747),(-88,799),(9,799)],2.2)
    label(-70,752,P-2,'RUD PED\nADJ',4.6,white)
    rod((-70,778,P-14),(-70,778,P-2),4,alloy,16)
    lathe(-70,778,[(.05,P-24),(8,P-24),(10.6,P-22),(11,P-17),(8,P-13),(4,P-12)],dark_key,32)
    label(-18,752,P-2,'AUX REL',4.6,white)
    snap(-18,772,P-2,1)
    label(-18,792,P-2,'NORM',4.2,white)


def jettison():
    """Striped lever that throws the canopy off, on the left end of the glareshield."""
    W, D = 13, 640
    rows, n = [], 14
    top, low = Vector((-296,262,D-6)), Vector((-291,402,D+4))
    solid([[(p.x+u*W/2,p.y,p.z+v) for u,v in [(-.7,-5),(.7,-5),(1,-3),(1,6),(-1,6),(-1,-3)]] for p in (top,low)],yellow)
    for i in range(n):
        t = (i+.6)/n
        p = top.lerp(low,t)
        plate([(p.x-W*.36,p.y+2.6),(p.x+W*.36,p.y-3.4),(p.x+W*.36,p.y+.6),(p.x-W*.36,p.y+6.6)],p.z-5.3,.4,boot)
    casting(rounded([(-303,398),(-281,398),(-278,424),(-287,432),(-300,428)],5,3),D-6,16,yellow,2.4)
    lathe(-290,415,[(.05,D-10),(3.6,D-10),(5.6,D-8.6),(6,D-5)],alloy,24)
    box(top.x,top.y-5,top.z,9,10,8,alloy,2,bevel=1)
    rod((-290,415,D+8),(-300,424,BOARD),6,tin,16)


structure()
cowl()
head_up()
indexer()
warnings()
displays_()
touch()
glass_controls()
left_edge()
right_edge()
left_lower()
standby()
compass()
with turned(-HINGE,BOARD,-SWING):
    left_quarter()
with turned(HINGE,BOARD,SWING):
    right_quarter()
pedestal()
jettison()

build('Hornet instruments', 'models/interior/hornet_front.glb', 'Hornet', (-.512,-.96), lit=True)

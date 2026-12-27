"""YF-23 front: glareshield, up-front controller with the head-up display on top of it, two
displays, the turned side columns, vents and the pedestal with its flat screen.

Run from repo root in Blender. Places come from two photographs of the first prototype whose
cameras were solved. The panel leans 13.4 degrees: it is drawn in its own frame (millimetres
right, down and forward from the eye, forward being square to the panel) and then tipped. The
glareshield is drawn in the axes of the aircraft.
"""
from math import cos, sin, tau, radians, hypot, atan2, atan, tan
from contextlib import contextmanager
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'828d98'),(rim,'565a5d'),(screw,'777570'),(panel,'33373b'),(hood,'3b3c3d'),(boot,'262729'),(black,'1f2123'),(face,'15191b'),
        (key,'a6a8ac'),(alloy,'b9bab6'),(caution,'8a6a22'),(red,'b03a24'),(yellow,'d2a02a')]:
    recolor(coat,rgb)
grey = paint('Phosphate', '70757a', .11, .5, .42)
pale = paint('Knobs', '8c969c', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .0, .95)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)
caps = paint('Legend caps', '2b2d30', .1, .0, .5)
slate = paint('Unit frame', '3f464d', .1, .2, .55) # The dark plates of the centre column.
walls = paint('Inner wall', '566169', .1, .1, .6)
orange = paint('Orange band', 'b4532c', .1, .0, .5)
wine = paint('Maroon', '6e2824', .1, .05, .45)
hose = paint('Rubber', '1c1d1e', .1, .0, .7)
wax = paint('Engraving', 'dfe2dc', .3, .0, .6)
sheen = paint('Glass edge', '1a2524', .02, .0, .3)
GREEN, AMBER, RED = '3fae5e', 'd8902a', 'd8452c'

TILT = radians(13.4)
C, S = cos(TILT), sin(TILT)
BOARD = 760 # The sheet around the two displays,
SHEET = 788 # and the one of the centre column.
HINGE, SWING = 738, radians(20) # The side columns turn toward the pilot from x 335.


def curve(points):
    """Smooth enough interpolation between pairs."""
    def at(v):
        if v <= points[0][0]:
            return points[0][1]
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return at


@contextmanager
def scaled(y, z, k):
    """Enlarge what the block draws about a place in the middle."""
    first, parts = len(verts), len(moving)
    yield
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (a*k,y+(b-y)*k,z+(d-z)*k)
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        t = pivot.translation
        pivot.translation = (t.x*k,z*.001+(t.y-z*.001)*k,-y*.001+(t.z+y*.001)*k)


def brassy(x, y, z, r=2.4):
    """Silver cross-head screw."""
    phillips(x,y,z,r,screw)


def four(x, y, z, a, b, r=2.4):
    for i in (-a,a):
        for j in (-b,b):
            brassy(x+i,y+j,z,r)


def rocker(x, y, z, w=7.4, h=17):
    """Pale rocker with an arrow at each end."""
    box(x,y,z-.8,w+2.6,h+2.6,4,shroud,1.2,bevel=.4)
    rows = []
    for t,d in [(-1,3.6),(-.94,6.2),(-.5,5.4),(0,4),(.5,5.4),(.94,6.2),(1,3.6)]:
        rows.append([(x+v*w/2,y+t*h/2,z-d if q else z) for v,q in ((-1,0),(-1,1),(1,1),(1,0))])
    solid(rows,key)
    for s in (-1,1):
        for u in (-1,1):
            line(x+u*2.1,y+s*4.4,x,y+s*6.6,z-6.3,caps,.8)


# --- Glareshield, in the axes of the aircraft --------------------------------------------------
LIP = 608
PROFILE = [(108,172),(116,161),(130,152),(146,148),(175,146.6),(205,150),(232,158),(258,168),(284,184),(312,208),(345,247),(376,292),(400,325),(423,359),(445,397),(458,428),(465,456),(466,488),(462,500)]
NARROW = curve([(610,1),(650,1),(760,.955),(900,.84),(1000,.72),(1160,.5)])
FALL = curve([(610,0),(650,-3),(760,-12),(840,-6),(900,10),(1000,46),(1160,130)])
RIDGE = curve(PROFILE)


def shade(x, fwd):
    """How far down the glareshield lies."""
    return RIDGE(abs(x)/NARROW(fwd))+FALL(fwd)


def under(x, z):
    """The height in the panel's frame where a sheet at z meets the middle of the glareshield."""
    y = 0
    for _ in range(30):
        fwd = -y*S+z*C
        y = (shade(x,fwd)+2-z*S)/C
    return y


def cowl():
    fine = rounded(PROFILE,14,3,False)
    n = len(fine)
    for s in (-1,1):
        rows = []
        for depth,out,thick in [(0,-1.4,3),(.8,-.4,4.6),(2.2,0,5.6),(11,0,5.6),(12.6,-.8,4),(42,-.8,4)]:
            ring_ = shell(fine,thick)
            grown = shell(fine,-out)[n:][::-1] if out else ring_[:n]
            rows.append([(s*x,y,LIP+depth) for x,y in grown+ring_[n:]])
        for fwd in (700,760,840,900,1000,1160):
            ring_ = shell(fine,4)
            rows.append([(s*x*NARROW(fwd),y+FALL(fwd),fwd) for x,y in ring_])
        solid(rows,hood,True)
        # Rubber along its edge.
        for (x,y),(a,b) in zip(fine,fine[1:]):
            rod((s*x,y+2.4,LIP+.6),(s*a,b+2.4,LIP+.6),2.9,boot,10)
        for x in (140,196,250,300,352,398,438):
            y, slope = RIDGE(x), RIDGE(x+2)-RIDGE(x-2)
            u, v = -slope/hypot(4,slope), 4/hypot(4,slope) # Into the cowl.
            rod((s*(x-u),y-v,LIP+20),(s*(x+u*2),y+v*2,LIP+20),3,screw,12)
        # Dark sheet that ends the space between the column and the wall.
        plate([(s*x,y) for x,y in [(330,400),(436,424),(520,560),(690,700),(690,1110),(330,1110)]],800,4,shroud)
        # Under the vents, back to the bulkhead.
        solid([[(s*104,566,724),(s*340,566,724),(s*340,570,724),(s*104,570,724)],[(s*104,548,1140),(s*340,548,1140),(s*340,552,1140),(s*104,552,1140)]],walls)
    # Deck between the two halves, under the glass of the head-up display.
    rows = []
    for fwd in (640,700,760,840,900,1000,1160):
        y = 160+FALL(fwd)
        w = 118*max(NARROW(fwd),.7)
        rows.append([(-w,y+1.4,fwd),(-w*.8,y-3,fwd),(w*.8,y-3,fwd),(w,y+1.4,fwd),(w,y+22,fwd),(-w,y+22,fwd)])
    solid(rows,hood)


# --- Sheets of the panel -------------------------------------------------------------------------
def wall_of(y):
    """Where the turned column meets the wall of the cockpit, along the column."""
    u = 335
    while u < 760:
        x, z = 335+(u-335)*cos(SWING), HINGE-(u-335)*sin(SWING)
        down, fwd = y*C+z*S, -y*S+z*C
        t = (613-fwd)/271
        side, foot = 480+82*t, 592+48*t
        if x >= side+(.43*(down-foot) if down > foot else .15*(foot-down)):
            return u
        u += 1
    return u


def structure():
    # Behind the up-front controller all is dark.
    plate([(-129,-24),(129,-24),(129,300),(-129,300)],BOARD+22,3,shroud)
    for s in (-1,1):
        plate([(s*126.6,-16),(s*130,-16),(s*130,298),(s*126.6,298)],BOARD+.5,24,slate)
        # Sheet around the display, up to the glareshield.
        top = [(x,under(x,BOARD+1)) for x in (126,146,175,205,232,258,284,312,338)]
        plate([(s*x,y) for x,y in top+[(338,300),(126,300)]],BOARD,3,frame)
        rivet(s*300,60,BOARD,2.6,screw)
        rivet(s*180,30,BOARD,2.6,screw)
    # Centre column: dark plates above, the pale sheet at the knees, and its sides.
    outline = [(-107,264),(110,264),(110,560),(-107,560)]
    plate(outline,SHEET,3,slate)
    plate([(-107,560.4),(110,560.4),(110,950),(-107,950)],SHEET+.8,3,frame)
    line(-107,561,110,561,SHEET+.2,shroud,1.4)
    for x in (-107,110):
        box(x-(1 if x > 0 else -1),607,SHEET+1.4,2.8,686,430,walls)
    line(-106.4,268,-106.4,556,SHEET-.4,worn,.7)
    line(109.4,268,109.4,556,SHEET-.4,worn,.6)
    for x,y in [(-100,278),(-3,306),(70,306),(103,278),(-100,394),(103,394),(-100,470),(103,470),(-100,548),(103,548)]:
        disc(x,y,SHEET-.8,5,rim,1)
        brassy(x,y,SHEET-.8,3.6)
    for x,y in [(-101,583),(103,583),(-101,724),(103,724)]:
        disc(x,y,SHEET-.6,6,orange,2)
        brassy(x,y,SHEET-.8,4)
    # Rods and nuts in the dark gap beside the controller.
    for s in (-1,1):
        rod((s*122,36,BOARD-24),(s*108,180,BOARD-4),4.2,grey,14)
        rod((s*122,36,BOARD-40),(s*122,36,BOARD+20),6,rim,16)
        lathe(s*122,36,[(.05,BOARD-48),(4,BOARD-47),(6.6,BOARD-44),(7,BOARD-38)],alloy,20)
        rod((s*116,176,BOARD-12),(s*116,176,BOARD+20),5,rim,6)
        disc(s*116,176,BOARD-14,3.4,alloy,2)


def columns():
    """The bent sheets at both sides."""
    for s in (-1,1):
        with turned(s*335,HINGE,s*SWING):
            top = []
            for u in (332,*range(341,470,10)):
                x, z = 335+(u-335)*cos(SWING), HINGE-(u-335)*sin(SWING)
                y = under(x,z)
                if y < 293:
                    top.append((u,y))
            side = [(469,293),(470,350),(471,430)]
            low = [(max(wall_of(y)+16,471),y) for y in (446,470,500,540,580,620,672)]
            plate([(s*x,y) for x,y in top+side+low+[(332,672)]],HINGE,3,frame)
            # Folded edges.
            box(s*332.2,375,HINGE+1,2.6,592,34,frame)
            for (x,y),(a,b) in zip(side+low[:1],(side+low[:1])[1:]):
                plate([(s*x,y),(s*a,b),(s*(a-2.4),b),(s*(x-2.4),y)],HINGE+.6,26,frame)
            line(s*331.6,300,s*331.6,668,HINGE-.3,worn,.5)


# --- Vents under the displays -----------------------------------------------------------------------
def vents():
    Z, FALLS = 754, atan((838-754)/(387-285))
    for s in (-1,1):
        with leaned(285,Z,-FALLS):
            # Its lower edge is folded back.
            solid([[(s*113,418,Z+1),(s*333,418,Z+1),(s*333,421,Z+4),(s*113,421,Z+4)],[(s*113,414,Z+30),(s*333,414,Z+30),(s*333,417,Z+33),(s*113,417,Z+33)]],frame)
            x0, x1 = (-263,-151) if s < 0 else (152,264)
            y0, y1 = 318, 374
            cx, cy = (x0+x1)/2, (y0+y1)/2
            # The board with its opening, and the slats inside.
            collar(ringed(s*223,349,222,140,(2,2,7,7),3),ringed(cx,cy,110,54,2,3),Z,Z+5,frame,shroud,Z+12)
            border(ringed(cx,cy,113,57,2,1),Z-.3,shroud,.7)
            box(cx,cy,Z+11,112,56,2,shroud)
            for i in range(5):
                y = y0+7+i*10.6
                solid([[(q,y-4.4,Z+8.4),(q,y-3.4,Z+7.4),(q,y+4.4,Z+1.6),(q,y+3.6,Z+2.8)] for q in (x0+1.4,x1-1.4)],frame if s < 0 else pale)
            if s > 0:
                for i in range(6):
                    box(x0+10+i*18.4,cy,Z+.6,1.8,54,2,pale)
            # The lever that opens it, in a black slot.
            a = x1+15
            box(a+2,cy+4,Z-.8,20,17,2,boot,1.4)
            label(a+4,cy+15.4,Z,'MIN  MAX',2.8,shroud)
            rod((x1-4,cy+6,Z-2.4),(a-1,cy+3,Z-6),2.4,alloy,12)
            box(a+2,cy+2,Z-9,7,6,9,alloy,1,bevel=.8)
            for x,y in [(x0-10,y0-6),(x0-10,y1+6),(x1+26,y0-6),(x1+26,y1+6)]:
                rivet(x,y,Z,2.1,frame)
            four(s*223,302,Z,96,0,2.4)
    # Second duct under the left one.
    solid([[(-318,400,862),(-196,400,862),(-196,424,872),(-318,424,872)],[(-318,392,900),(-196,392,900),(-196,416,910),(-318,416,910)]],frame)
    line(-316,412,-198,412,866.4,shroud,.8)


# --- Head-up display --------------------------------------------------------------------------------
def pane_z(y):
    """The glass leans toward the pilot."""
    return 583+1.19*(y+190)


PANE = [(-108,-6),(108,-6),(162,-38),(168,-152),(98,-216),(-98,-216),(-168,-152),(-162,-38)]


def head_up():
    solid([[(x,y,pane_z(y)+d) for x,y in PANE] for d in (0,3)],glass)
    n = len(PANE)
    # A thin black rim all around, heavier where the arms hold it.
    for i in range(n):
        (x,y),(a,b) = PANE[i], PANE[(i+1)%n]
        thick = 2.7 if i in (0,1,7) else 1.9
        rod((x,y,pane_z(y)+1.5),(a,b,pane_z(b)+1.5),thick,boot,10)
        rod((x-.01,y,pane_z(y)+1.5-thick*.9),(x,y,pane_z(y)+1.5+thick*.9),thick,boot,10)
    for s in (-1,1):
        # Arms: from the housing out under the lower corner and up along the side.
        for shift,near,deep,color in [(0,-8,12,boot),(5.4,-3,14,grey)]:
            path = [(92,3+shift),(112,-4+shift),(163,-34+shift*.8),(166,-56)]
            rows = []
            for i,(x,y) in enumerate(path):
                z = pane_z(y)
                a, b = path[max(i-1,0)], path[min(i+1,3)]
                along = Vector((b[0]-a[0],b[1]-a[1])).normalized()
                w = Vector((-along.y,along.x))*(5.4 if i < 3 else 4)
                rows.append([(s*(x-w.x*.4),y-w.y*.4,z+near),(s*(x+w.x),y+w.y,z+near),(s*(x+w.x),y+w.y,z+near+deep),(s*(x-w.x*.4),y-w.y*.4,z+near+deep)])
            solid(rows,color)
        rows = []
        for x,y in [(165,-54),(167,-100)]:
            z = pane_z(y)
            rows.append([(s*(x-2),y,z-7),(s*(x+4),y,z-7),(s*(x+4),y,z+6),(s*(x-2),y,z+6)])
        solid(rows,boot)
        for x,y in [(166.6,-58),(168.4,-90),(146,-25),(118,-9)]:
            rod((s*x,y,pane_z(y)-9.4),(s*x,y,pane_z(y)-6),1.9,screw,10)
    # Housing of the projector: a box whose top is a dark window in a steel frame.
    side = [(12,524),(-7,640),(-9,716),(4,770),(56,790),(60,560)]
    solid([[(s*97,y,z) for y,z in side] for s in (-1,1)],hood)
    top = lambda t: (10.6-17.6*t, 524+116*t)
    y0, z0 = top(.04)
    y1, z1 = top(1)
    lay = lambda w,t,up: [(-w,top(t[0])[0]-up,top(t[0])[1]),(w,top(t[0])[0]-up,top(t[0])[1]),(w,top(t[1])[0]-up,top(t[1])[1]),(-w,top(t[1])[0]-up,top(t[1])[1])]
    solid([lay(95,(.0,1.02),-2),lay(95,(.0,1.02),1.6)],panel)
    solid([lay(83,(.11,.92),1),lay(83,(.11,.92),2)],rim)
    solid([lay(80,(.13,.89),1.6),lay(80,(.13,.89),2.6)],sheen)
    for s in (-1,1):
        for t in (.05,.5,.97):
            y, z = top(t)
            rod((s*89,y-2.2,z),(s*89,y+2,z),2.4,screw,12)
    # Case of the controller below it.
    solid([[(x,y,z) for y,z in [(14,534),(30,640),(60,784),(250,784),(243,676)]] for x in (-93,93)],black)
    # Lens at its far end, behind the window.
    rows = [[(46*cos(a)*k,-9-u*sin(a)*k if sin(a) > 0 else -7,712+v) for a in [i*tau/28 for i in range(28)]] for v,u,k in [(-14,18,.9),(-10,22,1),(24,22,1)]]
    solid(rows,boot,True)
    # Camera that films the symbols.
    box(0,-20,806,34,20,30,hood,2,bevel=1.4)
    rod((0,-20,800),(0,-20,808),7,boot,24)
    rod((0,-20,799),(0,-20,801),5,sheen,24)


# --- Up-front controller ------------------------------------------------------------------------------
def up_front():
    """Drawn flat at F, then leaned: `s` runs down its face from the hinge at y 28. The knobs of the
    head-up display are its last strip."""
    F, lean, TOP = 594, atan(.615), 28
    sy = lambda s: TOP+s
    with leaned(33,533.5,-lean):
        with scaled(33,533.5,1.07):
            shift = len(verts), len(moving)
            side = [(91,-24),(91,70),(94,79),(98,88),(98.6,113),(96,121),(91,130),(91,249)]
            outline = side+[(-x,y) for x,y in side[::-1]]
            casting([(x,sy(y)) for x,y in outline],F,18,black,1.3)
            line(-89,sy(-23.4),89,sy(-23.4),F+.2,worn,.5)
            for x in (-90.4,90.4):
                line(x,sy(-20),x,sy(68),F+.2,worn,.4)
            for s in (-1,1):
                brassy(s*48,sy(-16.6),F,3)
                disc(s*84,sy(-16),F-.6,5.4,rim,2)
                rod((s*84,sy(-16),F-7),(s*84,sy(-16),F),3.1,caps,16,3.6)
                for v in (22,143,206):
                    box(s*98,sy(v),F+7,14,18,10,panel,3,bevel=1)
                    brassy(s*99,sy(v),F+7,4)
                # Handles to pull the unit out: a pale ring on its lug.
                a, b = s*92, sy(102)
                lathe(a,b,[(4.6,F-12),(5,F-21),(6.2,F-23.4),(8,F-23.2),(9,F-20.6),(8.6,F-17),(6.2,F-14),(5.6,F-10),(6,F)],pale,32)
                disc(a,b,F-12.4,4.9,shroud,1)
                box(a-s*.6,b-9,F-17,9.6,15,8,pale,2.4,angle=-s*.1,bevel=1.4)
            # Six rows of text behind one dark glass, with a groove between them.
            box(0,sy(51),F-.6,150,124,3,boot,1.4,bevel=.6)
            rows_ = [1.5,21.5,41,61,81,101]
            for i,s in enumerate(rows_):
                collar(ringed(0,sy(s),147,19,1,1,False),ringed(0,sy(s),135.6,12.8,.8,1,False),F-2.2,F+2,boot,shroud,F+1)
                box(0,sy(s),F-.4,135.4,12.6,1.4,shroud)
                screen('ROW%d'%i,0,sy(s),F-1,134,11,crt)
                if i:
                    line(-73,sy(s-9.8),73,sy(s-9.8),F-2.5,shroud,.8)
            for s in (1,21,41,61,81):
                for k in (-1,1):
                    square_key(k*81,sy(s),F,11)
                    box(k*73.6,sy(s),F-2.9,2.2,1.6,3,wax,.3)
                    line(k*76,sy(s+10.1),k*87,sy(s+10.1),F-.4,caps,1)
            # Volume, brightness and the emission limit.
            for k,word in ((-1,'R1 ● ○ R3'),(1,'R2 ● ○ R4')):
                label(k*75,sy(113.4),F,'VOL',5,white)
                label(k*74,sy(119.4),F,word,3.6,white)
                disc(k*74,sy(134.5),F-1.4,12,boot,3)
                milled(k*74,sy(134.5),F-1,11,10.6,9,18,mark=False)
                milled(k*74,sy(134.5),F-10,7.4,6.6,14,12,angle=190 if k < 0 else 170)
            label(-70,sy(158.6),F,'BRT',4.2,white)
            disc(-74,sy(172),F-1.4,8.6,boot,3)
            tall(-86.6,sy(171),F,'MIN',3.4,4.4)
            milled(-74,sy(172),F-1,7.4,6.6,16,12,angle=205,name='UFC')
            box(77,sy(172),F-1,20.4,20,4,shroud,1.4,bevel=.6)
            box(77,sy(172),F-6,17.4,17,7,caps,1.2,bevel=1)
            label(77,sy(172),F-6,'EMIS\nLMT',4.6,white)
            # Keys in their grid.
            box(.5,sy(154.4),F-.6,110,82,3,boot,2,bevel=.6)
            cols, lines_ = (-42,-21,.5,22,43), (124,144.4,164.8,185)
            for a in (-52.8,-31.5,-10.3,11.2,32.5,53.8):
                box(a,sy(154.4),F-2.6,1.6,80,3,panel,.4)
            for b in (114,134.2,154.6,174.8,194.8):
                box(.5,sy(b),F-2.4,107,1.6,3,panel,.4)
            names = [['GREC\nC/M','A\n1','N\n2','B\n3','GREC\nC/M'],['MARK','W\n4','M\n5','E\n6','I/P'],['.',':\n7','S\n8','C\n9','SHF'],['A/P','CLR','-\n0','DATA','MENU']]
            for j,row in enumerate(names):
                for i,word in enumerate(row):
                    a, b = cols[i], sy(lines_[j])
                    box(a,b,F-6.6,16.8,16,8,caps,1.4,bevel=1.2)
                    label(a,b,F-6.6,word,4.2 if '\n' in word else 4.8,white)
            # The strip of the head-up display.
            line(-88,sy(198.6),88,sy(198.6),F-.3,shroud,1)
            label(0,sy(202.6),F,'HUD',5,white)
            for a,b,angle,word in [(-74,217,190,'BRT'),(49,217,205,'VID'),(75,217,215,'CONT')]:
                disc(a,sy(b),F-1.4,8.4,boot,3)
                milled(a,sy(b),F-1,7.2,6.4,15,12,angle=angle)
                label(a,sy(b-12.6),F,word,4,white)
                label(a-9,sy(b+10.6),F,'OFF',3.4,white)
            for a,t,names in [(-40,-.1,('NORM','REJ 1','REJ 2')),(-1,1,('DAY','AUTO','NIGHT'))]:
                switch(a,sy(217),F,t,long=16)
                for i,word in enumerate(names):
                    label(a-17.4,sy(210.4+i*6),F,word,3.6,white)
            tall(-26,sy(217),F,'SYM',3.6,5)
            border([(-30,sy(206)),(-26,sy(206)),(-26,sy(209.6))],F-.3,white,.6,False)
            border([(-30,sy(228.4)),(-26,sy(228.4)),(-26,sy(224.8))],F-.3,white,.6,False)
            label(21,sy(209),F,'BIT',3.8,white)
            disc(21,sy(218),F-.6,4,shroud,1)
            for a,word in [(-39,'A/A'),(-13,'A/G'),(13,'NAV'),(39,'INST')]:
                box(a,sy(237),F-3,21,9.6,6,boot,1,bevel=.8)
                box(a,sy(237),F-3.4,18.6,7.4,1,shroud,.5)
                label(a,sy(237),F-3.4,word,5.2,bulb(word,GREEN))
            for a,b in [(-84,200),(84,200),(-84,243),(84,243),(-60,243),(60,243)]:
                brassy(a,sy(b),F,2.3)
            # Bring the face from F and TOP to the hinge.
            for i in range(shift[0],len(verts)):
                a,b,d = verts[i]
                verts[i] = (a,b+5,d-60.5)
            for name,pivot,start,end in moving[shift[1]:]:
                pivot.translation += Vector((0,-.0605,-.005))


# --- Displays --------------------------------------------------------------------------------------------
def display(name, x, z, case, corners_, glass_, corner, sides, tops, side_x, top_y, bottom_y, a, edge=boot):
    """Display: a cast case, keys on its four sides and a deep glass."""
    x0, y0, x1, y1 = case
    gx, gy, gw, gh = glass_
    cx, cy, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    n = 5
    outer = ringed(cx,cy,w,h,corners_,n,False)
    middle = ringed(gx,gy,gw+7,gh+7,corner+2,n)
    collar(outer,middle,z,z+14,black,black,z+3)
    # The frame of the glass: a turned ring that falls in toward it.
    lay = lambda pts, d: [(*p,d) for p in pts]
    grow = lambda t: ringed(gx,gy,gw+t,gh+t,corner+t/2,n)
    loft([lay(grow(0),z+7),lay(grow(.6),z+2),lay(grow(2),z-.4),lay(grow(4),z-1.8),lay(grow(6.4),z-1.4),lay(grow(7.6),z+1)],edge,True,False)
    box(cx,cy,z+13,w-12,h-10,50,boot,4)
    box(gx,gy,z+6.8,gw+3,gh+3,3,shroud,corner)
    screen(name,gx,gy,z+6,gw,gh,crt)
    for i in range(5):
        v = sides[0]+(sides[1]-sides[0])*i/4
        u = tops[0]+(tops[1]-tops[0])*i/4
        for k in (-1,1):
            square_key(x+k*side_x,v,z,a)
        square_key(x+u,top_y,z,a)
        square_key(x+u,bottom_y,z,a)
    # Low walls between the keys keep the fingers apart.
    step, rise = (sides[1]-sides[0])/4, (tops[1]-tops[0])/4
    for i in range(6):
        v = sides[0]+(i-.5)*step
        u = tops[0]+(i-.5)*rise
        for k in (-1,1):
            if i or k < 0: # The rocker at the upper right has its name there.
                box(x+k*side_x,v,z-2.6,a-1,2.2,4,panel,.6,bevel=.5)
        box(x+u,top_y,z-2.6,2.2,a-1,4,panel,.6,bevel=.5)
        box(x+u,bottom_y,z-2.6,2.2,a-1,4,panel,.6,bevel=.5)


def displays():
    for s,name in ((-1,'LEFT'),(1,'RIGHT')):
        x, z = s*229, 749
        display(name,x,z,(x-102,80,x+102,285),(20,20,4,4),(x,181.5,153,155),16,(129,225),(-48,48),90.5,91,267.6,10.8)
        rocker(x+90,102,z,7.4,18)
        label(x+76,94,z,'ON',4.6,white)
        label(x+90,116.6,z,'OFF',4.6,white)
        rocker(x-90.5,257,z,7.4,18)
        label(x-75,262,z,'BRT',4.8,white)
        rocker(x+90.5,257,z,7.4,18)
        label(x+73,262,z,'CONT',4.8,white)
        label(x-76,95,z,'BIT',4.8,white)
        disc(x-87,99,z-.6,3.8,shroud,1)
        for a,b in [(-64,86),(64,86),(-96.4,280),(96.4,280),(-60,279.6),(60,279.6)]:
            brassy(x+a,b,z,2.2)
        # Bright worn line along its lower edge.
        line(x-80,284.4,x+80,284.4,z+.4,worn,.4)
        # Bracket below the case.
        box(x+52,288,z+2,70,10,20,boot,4,bevel=1)


def warnings():
    """Lights under the glareshield."""
    Z = BOARD
    box(-177,49,Z-6,34,27,8,boot,1.4,bevel=1)
    box(-177,49,Z-6.6,30,23,2,shroud,.8)
    label(-177,49,Z-6.6,'MASTER\nCAUTION',6,caution)
    for x,word,name in [(204,'SAM\nLAUNCH','SAM'),(229.6,'LOW\nALT','LOW ALT')]:
        sign(x,50,Z,21.6,21,word,5.2 if name == 'SAM' else 6.6,name,RED,True)
    sign(-216,50,Z,27,12,'SHOOT',6.4,'SHOOT',GREEN,True)
    for x,y in [(-198,40),(-156,50),(187,50),(247,50),(-236,50)]:
        brassy(x,y,Z,2)
    for s in (-1,1):
        # Reading lamps on their brackets, close to the glareshield.
        x, y = s*272, 46
        box(x,y,Z-4,16,14,6,boot,2,bevel=1)
        rod((x,y,Z-15),(x,y+2,Z-3),5.2,rim,18)
        rod((x,y-.4,Z-16),(x,y,Z-15),4.2,pale,18)


# --- Centre column ----------------------------------------------------------------------------------------
def pedestal():
    # Box that switches the flat screen on: an orange line around its face.
    Z = 706
    casting(ringed(2,347,189,36,3,3),Z,SHEET-Z+2,black,1.6)
    border([(-90.6,331),(94.6,331),(94.6,363),(-90.6,363)],Z-.3,orange,1.6)
    box(-68,347,Z-1.6,24,22,4,shroud,1.4)
    box(-68,347,Z-4.4,20,18,6,caps,1.4,bevel=1.2)
    label(-38,347,Z,'DATA\nON',9,white)
    label(26,347,Z,'CONTRAST\nCONTROL',8.6,white)
    for x in (56,86):
        disc(x,346,Z-1,2.6,pale,1)
    ring(71,347,Z-3,6,2,alloy,3,24)
    rod((71,347,Z-5),(71,347,Z),4,boot,20)
    rod((71,344.4,Z-17),(71,347,Z-4),2.4,pale,14,1.8)
    rod((71,344,Z-19),(71,344.4,Z-17),1.6,pale,14,2.4)
    # Flat screen.
    Z = 762
    collar(ringed(4,460.5,190,151,3,3,False),ringed(2,453.5,158,120,2.4,3,False),Z,SHEET+2,boot,boot,Z+3)
    collar(ringed(2,453.5,160,122,3,3),ringed(2,453.5,152,114,2,3),Z-1,Z+4,panel,shroud,Z+4)
    box(2,453.5,Z+3,152,114,2,shroud)
    screen('CENTRE',2,453.5,Z+2.4,151,113,crt)
    for x,y in [(-84,392),(92,392),(-84,529),(92,529),(4,529)]:
        brassy(x,y,Z,2.6)
    label(-46,524,Z,'BRT',4.4,white)
    label(52,524,Z,'NIGHT',4.4,white)
    disc(-60,524,Z-1,3.4,caps,1)
    disc(70,524,Z-1,3.4,caps,1)
    # The rocker that a pilot presses to widen or narrow the map.
    rocker(90,424,Z,8,20)
    label(90,408,Z,'RNG',4.6,white)
    tall(90,449,Z,'MAP',4.4,5.4)
    # Small label and switch below it.
    E = SHEET
    box(-82,589,E-1,26,11,3,boot,1)
    label(-82,589,E-1,'RUDDER PEDAL\nADJUST',2.9,white)
    box(-58,592,E-2,9,20,4,boot,1.4,bevel=.8)
    box(-58,589,E-6,5,8,6,rim,1,bevel=1)
    for y in (640,690):
        for x in (-92,-60,-28,4,36,68,94):
            rivet(x,y,E+.4,1.9,frame)


# --- Left column ----------------------------------------------------------------------------------------------
def left_column():
    with turned(-335,HINGE,-SWING):
        Z = HINGE-3
        # Discharge of the fire bottle on its striped plate.
        lead = [(341,188),(374,188),(416,254),(341,254)]
        casting([(-x,y) for x,y in lead],Z,5,boot,.8)
        hatch = lambda x0,y0,x1,y1,step: [([(x0+i*step,y1),(x0+i*step+step*.5,y1),(x0+i*step+step*.5+(y1-y0)*.8,y0),(x0+i*step+(y1-y0)*.8,y0)]) for i in range(-9,int((x1-x0)/step)+1)]
        for bar in hatch(-416,188,-341,254,15):
            clipped(bar,[(-x,y) for x,y in lead],Z-.3)
        box(-360,222,Z-1,27,30,1.4,boot,2)
        label(-360,208.6,Z-1,'DISCHARGE',4.2,white)
        label(-377.6,222,Z-1,'OFF',3.8,white)
        label(-360,240,Z-1,'TEST',4.2,white)
        switch(-360,224,Z-1,-.2,.5,long=20)
        disc(-361,178,HINGE-.6,4.4,rim,1)
        brassy(-361,178,HINGE-.6,3.4)
        # Fire lights.
        casting([(-341,257),(-341,318),(-420,318),(-420,284),(-413,257)],Z,5,black,1)
        def fire(x, y, name):
            """Push light split in four."""
            box(x,y,Z-3,27,24,7,boot,1.4,bevel=1)
            glow = bulb(name,'c8301c',.1)
            for u in (-1,1):
                for v in (-1,1):
                    box(x+u*5.6,y+v*5,Z-5,10,8.8,4,caps,.8,bevel=.7)
            label(x,y-5,Z-5.2,'FIRE',6,glow)
            label(x,y+5,Z-5.2,'PUSH',6,glow)
        label(-378,260.4,Z,'APU-EPU',4.4,white)
        fire(-378,275,'AMAD FIRE')
        label(-379,290.4,Z,'L    ENGINE    R',4.4,white)
        fire(-397,305,'FIRE L')
        fire(-361,305,'FIRE R')
        for x,y in [(-406,266),(-349,266),(-414.6,291),(-346,291),(-379,312)]:
            brassy(x,y,Z,2.2)
        # Landing gear.
        E = Z-1
        casting(ringed(-384.5,382,89,98,4,3),E,6,black,1.2)
        four(-384.5,382,E,38,42,3)
        for x,y,word in [(-385,346,'NOSE'),(-400,357.6,'LEFT'),(-370,357.6,'RIGHT')]:
            sign(x,y,E,26,9.6,word,6.4,word,GREEN)
        box(-409,394,E-1.4,24,38,3,pale,2,bevel=.8)
        switch(-409,394,E-1.4,.4,long=16)
        label(-409,418.6,E,'DN LOCK',3.8,white)
        box(-376,394,E-.6,10,52,2,shroud,3)
        label(-391,373,E,'UP',4.4,white)
        label(-391,418.6,E,'DN',4.4,white)
        label(-364,424.6,E,'LDG GR',5,white)
        disc(-353,372,E-3,5.4,boot,4)
        rod((-353,372,E-8),(-353,372,E-2),4.2,pale,20,4.6)
        label(-354,384.6,E,'WARN\nTONE SIL',3.2,white)
        first = len(faces)
        # A thick black arm, and a wheel whose clear rim has a lamp inside.
        rod((-376,379,E-20),(-376,379,E-1),4.6,alloy,18)
        rod((-376,379,E-46),(-376,379,E-14),8.4,boot,24,7.4)
        box(-366,379,E-58,34,15,17,boot,4,bevel=2)
        glow = lamp('GEAR UNSAFE','8d3a35')
        for i in range(9):
            a = (i-4)*2.9
            k = (1-(abs(a)/18)**2.8)**.5
            rod((-352+a-1.47,379,E-52),(-352+a+1.47,379,E-52),22.5*k,glow if i in (3,5) else wine,40)
        moving.append(('Handle GEAR',dial_frame(-376,379,E-1),first,len(faces)))
        # Master arm.
        E = Z
        casting(ringed(-393,467,107,44,2,3),E,5,black,1)
        label(-388,451.4,E,'MASTER ARM',6,white)
        label(-388,484.6,E,'SAFE',4.8,white)
        label(-409,466,E,'ARM',4.6,white)
        tall(-347,466,E,'ARMT',5,6.4)
        switch(-388,468,E,live='ARM',long=24)
        for x,y in [(-440,451),(-440,483),(-354,483)]:
            brassy(x,y,E,2.6)
        # Weapon bay doors, outlined in red.
        casting(ringed(-393.5,517.4,108,54,2,3),E-.4,5,black,1)
        border([(-445.6,492.6),(-341.4,492.6),(-341.4,542.4),(-445.6,542.4)],E-.8,red,4)
        label(-421,499.6,E-.4,'BAY DOORS',4.8,white)
        label(-421,505.4,E-.4,'AUTO',4,white)
        label(-421,536,E-.4,'CLOSE',4,white)
        switch(-421,521,E-.4,1,long=19)
        label(-369,499.6,E-.4,'BAY MODE',4.8,white)
        label(-369,505.4,E-.4,'NORM',4,white)
        label(-369,536,E-.4,'ALTN',4,white)
        switch(-369,521,E-.4,-1,long=19)
        for x,y in [(-396,498),(-396,537),(-349,538),(-438,538)]:
            brassy(x,y,E-.4,2.2)
        # Emergency gear and brake on stripes.
        tail = [(336,558),(464,562),(461,629),(334,619)]
        casting([(-x,y) for x,y in tail],E,5,boot,.8)
        for bar in hatch(-466,556,-332,632,14):
            clipped(bar,[(-x,y) for x,y in tail],E-.3)
        for x,word in [(-424,'EMERG LDG GEAR'),(-370,'EMERG BRAKE')]:
            box(x,567.6,E-.8,44,7,1,boot,1)
            label(x,567.6,E-.8,word,4,white)
        for x,y in [(-456,569),(-456,619),(-343,565),(-343,612)]:
            brassy(x,y,E-.4,2.6)
        x, y = -424, 584
        rod((x,y,E-6),(x,y,E+1),8,grey,6,9)
        rod((x,y,E-20),(x,y,E-6),4,yellow,16)
        solid([[(x+u*k,y+v,E-20-d) for u,v in [(-9,-8),(9,-8),(9,50),(5,54),(-5,54),(-9,50)]] for k,d in ((.86,8),(1,6),(1,2),(.86,0))],yellow)
        for i in range(4):
            v = y+4+i*12
            plate([(x-8.6,v+5),(x-8.6,v+9),(x+8.6,v+1),(x+8.6,v-3)],E-28.3,.5,boot)
        switch(-370,592,E-.6,-.6,long=26)
        # Placards further down, beside the wall.
        box(-512,646,HINGE-.6,46,15,1,orange,1)
        label(-512,646,HINGE-.6,'WARNING\nCANOPY JETTISON',4.2,white)
        for x,y in [(-452,340),(-458,520),(-500,622),(-560,655),(-350,650),(-430,652)]:
            rivet(x,y,HINGE,2.6,screw)


def clipped(poly, shape, z):
    """A yellow bar cut to the outline of its plate."""
    if sum(a*d-b*c for (a,b),(c,d) in zip(shape,shape[1:]+shape[:1])) < 0:
        shape = shape[::-1]
    for (a,b),(c,d) in zip(shape,shape[1:]+shape[:1]):
        out = []
        side = lambda p: (c-a)*(p[1]-b)-(d-b)*(p[0]-a)
        for p,q in zip(poly,poly[1:]+poly[:1]):
            m, n = side(p), side(q)
            if m >= 0:
                out.append(p)
            if (m < 0) != (n < 0):
                k = m/(m-n)
                out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
        poly = out
        if len(poly) < 3:
            return
    if abs(sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))) > 6:
        plate(poly,z,.5,yellow)


# --- Right column ----------------------------------------------------------------------------------------------
def right_column():
    with turned(335,HINGE,SWING):
        # Standby horizon in a housing of folded sheet.
        x, y = 408, 288
        near = HINGE-40
        back = [(344,232),(356,222),(446,222),(456,232),(456,330),(446,342),(372,342),(344,322)]
        front_ = [(360,246),(368,238),(444,238),(452,246),(452,326),(444,334),(374,334),(360,322)]
        solid([[(*p,HINGE+1) for p in back],[(*p,near+4) for p in front_],[(x+(a-x)*.985,y+(b-y)*.985,near) for a,b in front_]],frame)
        unit(ringed(x,y,80,82,5,3),near-5,boot,12)
        four(x,y,near-5,34,35,3)
        E = near-5
        lathe(x,y,[(25.4,E+2),(25.8,E-3),(27.4,E-5.4),(30,E-5),(31.6,E-2),(32,E+2)],caps,64)
        disc(x,y,E+.4,26,shroud,1)
        screen('STANDBY',x,y,E-.2,50,50,crt)
        a, b = x+32, y+37
        rod((a,b,E-5),(a,b,E),8,boot,24)
        milled(a,b,E-4,6.6,6,20,10,grey,angle=30)
        # Engine monitor.
        E = HINGE-10
        case = ringed(392.5,513,131,258,5,3)
        hole = ringed(394,501,90,190,5,3)
        collar(case,hole,E,E+11,boot,boot,E+6)
        collar(ringed(394,501,90,190,5,3),ringed(394,501,83,183,4,3),E+2,E+6,caps,shroud,E+6)
        box(394,501,E+5,86,186,2,shroud,4)
        screen('ENGINES',394,501,E+4.4,82,182,crt)
        for u,v in [(-57,-120),(57,-120),(-57,0),(57,0),(-57,118),(57,118)]:
            brassy(392.5+u,513+v,E,3.4)
        box(392,624,E-1.6,74,24,3,caps,2,bevel=.8)
        for u,word in ((-22,'SEL'),(22,'LIGHT')):
            milled(392+u,626,E-1.6,7,6,13,12,boot,angle=-40 if u < 0 else 60)
            label(392+u,615.4,E-1.6,word,4,white)
        label(392,626,E-1.6,'1 ○\n2 ○\n3 ○',3,white)
        # Clock.
        E = HINGE-5
        x, y, r = 518, 594, 29
        unit(ringed(x,y,75,77,5,3),E,boot,6)
        four(x,y,E,31,32,2.8)
        d = gauge(x,y,r,E,False)
        f = lambda v: v*6
        scale_marks(x,y,d,r-.3,f,range(0,60,5),range(60),1,white,.13)
        words(x,y,d+.2,r*.7,f,[(i*5,str(i)) for i in range(1,13)],5.8)
        for name,length,w,h,color in [('HOUR',.62,3.2,2.4,white),('MINUTE',.9,2.4,3.4,white),('SECOND',.95,.9,4.4,yellow)]:
            needle(name,x,y,d-h,r*length,.22,w,color,.1)
        ribbed(x-30,y+31,E,4,9)
        for x,y in [(352,212),(462,350),(474,470),(520,540),(575,560),(476,650),(590,650),(560,650)]:
            rivet(x,y,HINGE,2.6,screw)


cowl()
with leaned(0,0,TILT):
    structure()
    columns()
    vents()
    head_up()
    up_front()
    displays()
    warnings()
    pedestal()
    left_column()
    right_column()

build('Widow instruments', 'models/interior/widow_front.glb', 'Widow', (-.512,-.88), lit=True)

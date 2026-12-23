"""F-15E front: glareshield, up-front controller, three displays, instruments, pedestal and
head-up display.

Run from repo root in Blender. The panel leans 13.4 degrees, so that the pilot looks straight at
it. Everything is drawn in the frame of the panel (millimetres right, down and forward from the
eye, forward being square to the panel) and tipped to the axes of the aircraft as a whole. The
printed scales are the ones of strike.gd.
"""
from math import cos, sin, tau, radians, hypot, atan2, atan
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'6b767e'),(rim,'5b5d5e'),(screw,'6f6a61'),(panel,'3d4043'),(hood,'4a4742'),(boot,'262729'),(black,'202225'),(face,'15191b'),
        (key,'b6b2c0'),(alloy,'b6b5b0'),(caution,'8a6a22'),(red,'b5522c'),(yellow,'cf8a22')]:
    recolor(coat,rgb)
grey = paint('Phosphate', '707477', .11, .5, .42)
pale = paint('Knobs', 'a5a39b', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .0, .95)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)
dark_key = paint('Legend caps', '3a3d42', .1, .0, .5)
wine = paint('Maroon', '7c2f2c', .1, .05, .45)
olive = paint('Olive drab', '45453c', .1, .2, .55)
khaki = paint('Khaki', '5d594e', .1, .2, .55)
brown = paint('Side panels', '3b3936', .1, .1, .6)
pink = paint('Pink frame', 'ad8783', .1, .0, .55)
bronze = paint('Bronze rim', 'a2867b', .1, .3, .45)
brass = paint('Brass', '8f7a5b', .1, .6, .4)
orange = paint('Orange band', 'c4661f', .1, .0, .5)
lens_red = paint('Camera lens', '4b1a22', .1, .0, .2)
hose = paint('Rubber', '1c1d1e', .1, .0, .7)
GREEN, AMBER, RED = '3fae5e', 'd8902a', 'd8452c'

TILT = radians(13.4)
SHEET = 816.5 # The sheet that carries the instruments,
BOARD = 760 # and the one around the two large displays.


# --- Small parts ------------------------------------------------------------------------------------
def ringed(x, y, w, h, corner, n=5, arcs=True):
    """Outline of a rectangle whose corners (upper left, upper right, lower right, lower left) are
    turned or cut, always with the same number of points."""
    if not isinstance(corner,(tuple,list)):
        corner = (corner,)*4
    out = []
    for i,(u,v) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        r = max(corner[i],.05)
        a, b = x+u*(w/2-r), y+v*(h/2-r)
        first = tau/2+i*tau/4
        p, q = (a+r*cos(first),b+r*sin(first)), (a+r*cos(first+tau/4),b+r*sin(first+tau/4))
        for j in range(n+1):
            t = j/n
            out.append((a+r*cos(first+t*tau/4),b+r*sin(first+t*tau/4)) if arcs else (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out


def casting(points, z, depth, color, edge=1.2):
    """Plate of any outline with a turned front edge."""
    cx, cy = (sum(p[i] for p in points)/len(points) for i in (0,1))
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    def inset(t):
        out = []
        for x,y in points:
            d = hypot(x-cx,y-cy) or 1
            out.append((x-(x-cx)/d*t*1.3,y-(y-cy)/d*t*1.3))
        return out
    loft([[(*p,z+d) for p in inset(t)] for t,d in ((edge,0),(edge*.3,edge*.3),(0,edge),(0,depth))],color)


def brassy(x, y, z, r=2.4):
    """Worn cross-head screw."""
    phillips(x,y,z,r,brass)


def four(x, y, z, a, b, r=2.4):
    for i in (-a,a):
        for j in (-b,b):
            brassy(x+i,y+j,z,r)


def unit(x0, y0, x1, y1, z, color=panel, corner=4, inset=5, r=2.3, depth=24):
    """Instrument case, by its corners."""
    x, y, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    casting(ringed(x,y,w,h,corner,3),z,depth,color,1)
    if inset:
        four(x,y,z,w/2-inset,h/2-inset,r)
    return x, y


def rivet(x, y, z, r=3.4, color=None):
    """Domed head."""
    lathe(x,y,[(.05,z-2),(r*.5,z-1.7),(r*.85,z-.9),(r,z+.4)],alloy if color is None else color,16)


def milled(x, y, z, r0, r1, long, n=12, color=None, angle=0, name=None, mark=True):
    """Fluted knob, narrower toward the pilot, with a flat arrow on its end."""
    color = pale if color is None else color
    first = len(faces)
    rows = []
    for d,k,deep in [(long,.86,.0),(long-.8,.97,.03),(long*.55,1,.16),(1.4,1,.16),(0,1,0)]:
        r = r1+(r0-r1)*(1-d/long)
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows[::1],color)
    if mark:
        u, v = way(angle)
        a, b = -v, u
        e = z-long-.4
        box(x+u*r1*.42,y+v*r1*.42,e-1.2,r1*.62,r1*.98,2,color,.4,radians(angle),.4)
        for s in (-1,1):
            line(x+a*s*r1*.2-u*r1*.02,y+b*s*r1*.2-v*r1*.02,x+a*s*r1*.2+u*r1*.6,y+b*s*r1*.2+v*r1*.6,e-1.4,boot,.5)
            line(x+a*s*r1*.2+u*r1*.6,y+b*s*r1*.2+v*r1*.6,x+u*r1*.86,y+v*r1*.86,e-1.4,boot,.5)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def sign(x, y, z, w, h, word, size, name, rgb, whole=False):
    """Dark window whose words light up; `whole` lights the window behind dark words."""
    box(x,y,z-1.6,w+2,h+2,5,boot,1,bevel=.6)
    if whole:
        box(x,y,z-2.2,w,h,2,bulb(name,rgb,.02,.35),.6)
        label(x,y,z-2.3,word,size,shroud)
    else:
        box(x,y,z-2.2,w,h,2,shroud,.6)
        label(x,y,z-2.2,word,size,bulb(name,rgb))


def blank(x, y, z, w, h):
    box(x,y,z-1.6,w+2,h+2,5,boot,1,bevel=.6)
    box(x,y,z-2.2,w,h,2,shroud,.6)


def square_key(x, y, z, a=10.5, deep=6):
    """Lilac key of the displays in its dark well."""
    box(x,y,z-.8,a+2.6,a+2.6,4,shroud,1.4,bevel=.4)
    box(x,y,z-deep,a,a,deep,key,1,bevel=.8)


def rocker(x, y, z, w=7.4, h=17):
    """Lilac rocker with an arrow at each end."""
    box(x,y,z-.8,w+2.6,h+2.6,4,shroud,1.2,bevel=.4)
    rows = []
    for t,d in [(-1,3.6),(-.94,6.2),(-.5,5.4),(0,4),(.5,5.4),(.94,6.2),(1,3.6)]:
        rows.append([(x+v*w/2,y+t*h/2,z-d if q else z) for v,q in ((-1,0),(-1,1),(1,1),(1,0))])
    solid(rows,key)
    for s in (-1,1):
        for u in (-1,1):
            line(x+u*2.1,y+s*4.4,x,y+s*6.6,z-6.3,dark_key,.8)


def banded(x, y, z0, z1, r, n, twist, color):
    """Slanted stripes around a cylinder that points at the pilot."""
    for i in range(n):
        a = i*tau/n
        rows = []
        for j in range(5):
            t = j/4
            for b in (a+twist*t,a+twist*t+tau/n*.42):
                rows.append((x+(r+.6)*cos(b),y+(r+.6)*sin(b),z0+(z1-z0)*t))
        start = len(verts)
        verts.extend(rows)
        for j in range(4):
            q = start+2*j
            face_ids((q,q+1,q+3,q+2),color,True)


def leaf(x, y, z, a, b, thick, color, word, ink, upright=True, stripes_=False):
    """Pointed handle on a stem, seen from its flat side."""
    outline = []
    for i in range(20):
        t = i/20*tau
        k = abs(sin(t))**.72*(1 if sin(t) > 0 else -1)
        outline.append((b*cos(t),a*k*.92))
    pts = [(x+(v if upright else u),y+(u if upright else v)) for u,v in outline]
    if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1])) < 0:
        pts = pts[::-1]
    shrink = lambda k: [(x+(p-x)*k,y+(q-y)*k) for p,q in pts]
    loft([[(*p,z-d) for p in shrink(k)] for k,d in ((.74,thick),(.93,thick*.8),(1,thick*.45),(.9,0))],color,True)
    if stripes_:
        n = max(3,round(b/4.6))
        for i in range(n):
            t = -1+2*(i+.5)/n
            if abs(t) < .16:
                continue
            w = a*.92*(1-t*t)**.36*.80
            c = t*b
            q = [(c-1.9,w),(c+1.9,w),(c+3.9-1.9,-w),(c-1.9-1.9,-w)]
            plate([(x+(v if upright else u),y+(u if upright else v)) for u,v in q],z-thick-.35,.6,boot)
    if upright:
        tall(x,y,z-thick-.3,word,a*.62,a*.86,ink)
    else:
        label(x,y,z-thick-.3,word,a*.8,ink)


def pipe(points, r, color, n=10):
    """Bent tube through its points."""
    for p,q in zip(points,points[1:]):
        rod(p,q,r,color,n)
    for x,y,z in points[1:-1]:
        for k in (0,1):
            rod((x-r*.7,y,z),(x+r*.7,y,z),r*.96,color,n)


# =====================================================================================================
def structure():
    """Enamelled sheets, the arches over the legs and the pedestal."""
    for s in (-1,1):
        X = lambda pts: [(s*x,y) for x,y in pts]
        arch = [(272,600),(272,490),(269,482),(261,477.4),(116,477.4),(108,482),(105,490)]
        plate(X([(0,284),(389,284),(400,300),(400,600)]+arch+[(107,840),(0,840)]),SHEET,3,frame)
        # Its folded edge around the hole for the legs, and the dark behind.
        for (x,y),(a,b) in zip(arch,arch[1:]):
            m = Vector((a-x,b-y)).normalized()
            inside = Vector((m.y,-m.x))*2.4
            quad = [(x,y),(a,b),(a+inside.x,b+inside.y),(x+inside.x,y+inside.y)]
            plate(X(quad),SHEET+.4,34,frame)
        plate(X([(0,470),(420,470),(420,480),(0,480)]),SHEET+60,3,shroud)
        box(s*104.8,680,SHEET+1,3,330,150,panel)
        # Tube that carries the panel across the footwell.
        rod((s*106,510,860),(s*212,510,860),17,frame,28)
        rod((s*209,510,860),(s*213,510,860),19.4,frame,28)
        for i in range(3):
            disc(s*(128+i*34),484.6,SHEET+20,7,shroud,2)
        # Line of rivets at the outer edge.
        for y in ((397,427,456) if s < 0 else (387,416,445)):
            rivet(s*(399 if s < 0 else 385),y,SHEET,3.6)
    for x,y in [(-236,484),(-196,483.6),(-150,484),(150,484),(200,483.6),(246,484),(-277,560),(277,566)]:
        rivet(x,y,SHEET,2.2,screw)
    # Hoses beside the left pedal.
    lathe_y = lambda x, z, path, color, n=20: loft([[(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)] for r,y in path],color,True)
    lathe_y(-229,862,[(13,540),(15,544),(15,556),(12,560),(12,574),(17,578),(17,588),(12,592)],olive)
    for k,(x,z) in enumerate([(-236,858),(-226,870),(-217,858)]):
        pts = [(x,588,z),(x-3+k*3,640,z+6),(x-10+k*9,720,z+2),(x-6+k*13,860,z-20)]
        pipe(pts,5.2,hose,12)
        for (a,b,c),(d,e,f) in [(pts[0],pts[1]),(pts[1],pts[2])]:
            for t in (.46,.58):
                p, q = Vector((a,b,c)).lerp((d,e,f),t), Vector((a,b,c)).lerp((d,e,f),t+.07)
                rod(p,q,5.7,yellow,12)


HOOD = rounded([(100,-11),(162,1),(209,14),(243,25),(263,33),(279,57),(328,129),(341,139),(398,177),(407,189),(412,249),(412,287)],9,3,False)


def near_lip(y):
    return 611+.483*(y-33)


def cowl():
    """Glareshield: a bent sheet with a folded lip, open around the up-front controller."""
    for s in (-1,1):
        rows = []
        for depth,out,thick in [(0,-1.6,3.4),(1,-.5,5.2),(2.4,0,6.4),(13,0,6.4),(14.6,0,4.2),(60,0,4)]:
            ring_ = shell(HOOD,thick)
            n = len(HOOD)
            grown = shell(HOOD,-out)[n:][::-1] if out else ring_[:n]
            pts = grown+ring_[n:]
            rows.append([(s*x,y,near_lip(y if i < n else pts[2*n-1-i][1])+depth) for i,(x,y) in enumerate(pts)])
        for z,k,drop in [(790,1,0),(880,.94,6),(1010,.74,26)]:
            ring_ = shell(HOOD,4)
            rows.append([(s*(100+(x-100)*k),y+drop,z) for x,y in ring_])
        solid(rows,hood)
        # The board around the display, its rim inside the hood.
        inner = shell(HOOD,2.2)[len(HOOD):][::-1]
        edge_ = [(0,20)]+inner+[(412,300),(389,300),(389,284.5),(0,284.5)]
        plate([(s*x,y) for x,y in edge_],BOARD,3,frame)
        box(s*246,284,BOARD+1,290,3,58,frame)
        # Latch of the cover: a bright loop.
        x, y, z = s*97, -3, 598
        box(x,y,z+3,9,15,30,shroud,1)
        for a,b,c,d in [(x-4,y-7,x+4,y-7),(x+4,y-7,x+4,y+7),(x+4,y+7,x-4,y+7),(x-4,y+7,x-4,y-7)]:
            rod((a,b,z),(c,d,z),1.3,alloy,8)
    # Deck under the glass of the head-up display.
    rows = []
    for z,x1,y0 in [(640,108,4),(760,112,-2),(900,112,2),(1010,100,20)]:
        rows.append([(-x1,y0,z),(x1,y0,z),(x1,y0+20,z),(-x1,y0+20,z)])
    solid(rows,hood)


def pane_z(y):
    """The glass leans toward the pilot."""
    return 583+1.19*(y+190)


def head_up():
    rows = []
    corners_ = [(-63,-208),(63,-208),(145,-190),(159,-114),(165,-42),(84,-8),(-84,-8),(-165,-42),(-159,-114),(-145,-190)]
    solid([[(x,y,pane_z(y)+d) for x,y in corners_] for d in (0,3)],glass)
    n = len(corners_)
    # A dark seam along the free edges.
    for (x,y),(a,b) in [(corners_[i],corners_[(i+1)%n]) for i in (7,8,9,0,1,2,3)]:
        rod((x,y,pane_z(y)+1.5),(a,b,pane_z(b)+1.5),1.5,boot,8)
    for s in (-1,1):
        # Two bars on each side, one behind the other, and a foot that runs in under the glass.
        for shift,w,near,deep,color in [(0,4.2,-9,7,boot),(-5,3,-3,9,grey)]:
            rows = []
            for x,y in [(162+shift,-116),(168+shift,-44)]:
                z = pane_z(y)
                rows.append([(s*(x-w/2),y,z+near),(s*(x+w/2),y,z+near),(s*(x+w/2),y,z+near+deep),(s*(x-w/2),y,z+near+deep)])
            solid(rows,color)
        for shift,thick,near,deep,color in [(0,8,-9,7,boot),(-6,3,-3,10,grey)]:
            rows = []
            for x,y in [(169,-45),(120,-22),(78,-5)]:
                z = pane_z(y)
                rows.append([(s*x,y+shift,z+near),(s*x,y+shift+thick,z+near),(s*x,y+shift+thick,z+near+deep),(s*x,y+shift,z+near+deep)])
            solid(rows,color)
        disc(s*166.4,-42,pane_z(-42)-10,4.4,boot,8)
        for x,y in [(165,-92),(166.6,-62),(140,-31),(104,-15)]:
            rod((s*x,y,pane_z(y)-10.6),(s*x,y,pane_z(y)-9),1.7,grey,10)
    box(0,-4,772,168,9,52,boot,2,bevel=1.2)
    box(0,-9,790,74,5,30,hood,1.4,bevel=1)
    # Camera that films the symbols, with a red front.
    box(2,-16,858,38,22,34,hood,2,bevel=1.4)
    rows = []
    for y,w,near,far in [(-22,16.4,857,892),(-44,16.4,857,892),(-52,14.6,859,890),(-57,10,864,884),(-58.6,5,868,880)]:
        rows.append([(2+w*cos(a),y,(near+far)/2+(far-near)/2*sin(a)) for a in [i*tau/24 for i in range(24)]])
    solid(rows,lens_red,True)


# --- Up-front controller -------------------------------------------------------------------------------
def up_front():
    """Drawn flat at F, then leaned: `s` runs down its face from the hinge at y 28."""
    F, lean = 594, atan(.457)
    sy = lambda s: 28+s
    with leaned(28,F,-lean):
        side = [(90,-23.4),(90,70),(93,79),(98,88),(98.6,113),(96,121),(88.6,130),(88.6,205)]
        outline = side+[(-x,y) for x,y in side[::-1]]
        casting([(x,sy(y)) for x,y in outline],F,18,panel,1.3)
        box(0,sy(118),F+16,170,166,104,hood,3)
        # Its top is chamfered toward the pilot.
        rows = [[(s*90,sy(-23.2),F+.4),(s*90,sy(-28),F+8),(s*90,sy(-3),F+62),(s*90,sy(5),F+62),(s*90,sy(-15),F+16),(s*90,sy(-18),F+.4)] for s in (-1,1)]
        solid(rows,panel)
        line(-88,sy(-23),88,sy(-23),F+.2,worn,.5)
        for s in (-1,1):
            brassy(s*52,sy(-17.5),F,2.9)
            # Small lamps in the upper corners.
            disc(s*84,sy(-16.6),F-.6,5.6,brass,2)
            rod((s*84,sy(-16.6),F-9),(s*84,sy(-16.6),F),3.1,pale,16,3.6)
            lathe(s*84,sy(-16.6),[(.05,F-11),(1.8,F-10.6),(3.1,F-9)],pale,16)
            # Ears with the screws that hold the unit.
            for v in (22,143):
                box(s*98,sy(v),F+7,18,20,10,panel,4,bevel=1)
                brassy(s*99.6,sy(v),F+7,5)
            # Handles to pull the unit out.
            lathe(s*91,sy(103.5),[(4.9,F-12),(5.2,F-21.6),(6.4,F-23.8),(8,F-23.4),(8.8,F-20.6),(8.4,F-17),(6,F-14.6),(5.4,F-12),(5.6,F)],pale,32)
            disc(s*91,sy(103.5),F-12.4,5.2,shroud,1)
        # Six rows of text.
        box(0,sy(28.4),F-.6,150,74,3,brown,1.4,bevel=.6)
        rows_ = [1.5,22,40.5,60.5,80.5,100]
        for i,s in enumerate(rows_):
            coat = brown if i < 4 else pink
            w, h = (147,18.4) if i < 4 else (142,18.6)
            collar(ringed(0,sy(s),w,h,1,1,False),ringed(0,sy(s),134.6,11.2,.8,1,False),F-2.2-(i > 3)*1.4,F+2,coat,shroud,F+1)
            box(0,sy(s),F-.4,134.4,11,1.4,shroud)
            screen('ROW%d'%i,0,sy(s),F-.7,133,9.6,crt)
        for i,s in enumerate((1,21,41,61,81)):
            for k in (-1,1):
                square_key(k*81,sy(s),F)
                box(k*74.2,sy(s),F-2.8,2.6,2,3,pale,.4)
                if i < 4:
                    line(k*76,sy(s+10.2),k*87,sy(s+10.2),F-.4,boot,1)
        # Volume, brightness and the emission limit.
        for k,word in ((-1,'R1 ● ○ R3'),(1,'R2 ● ○ R4')):
            label(k*75,sy(116.4),F,'VOL',5,white)
            label(k*74,sy(122),F,word,3.6,white)
            disc(k*74,sy(136.5),F-1.4,12,boot,3)
            milled(k*74,sy(136.5),F-1,11,10.6,9,18,mark=False)
            milled(k*74,sy(136.5),F-10,7.4,6.6,14,12,angle=190 if k < 0 else 170)
        label(-70,sy(163),F,'BRT',4.4,white)
        tall(-87,sy(176),F,'MIN',3.6,4.6)
        disc(-74,sy(178),F-1.4,8.6,boot,3)
        milled(-74,sy(178),F-1,7.4,6.6,16,12,angle=205,name='UFC')
        box(78.5,sy(188),F-1,20.4,20,4,shroud,1.4,bevel=.6)
        box(78.5,sy(188),F-6,17.4,17,7,dark_key,1.2,bevel=1)
        label(78.5,sy(188),F-6,'EMIS\nLMT',4.6,white)
        brassy(-59,sy(178),F,2.4)
        brassy(58.6,sy(186),F,2.4)
        # Keys in their grid.
        box(.5,sy(155.4),F-.6,110,86,3,boot,2,bevel=.6)
        cols, lines_ = (-42,-21,.5,22,43), (123.5,144,166,187)
        for a in (-52.8,-31.5,-10.3,11.2,32.5,53.8):
            box(a,sy(155.4),F-2.6,1.8,84,3,panel,.4)
        for b in (113.6,133.8,155,176.6,197.2):
            box(.5,sy(b),F-2.4,107,1.8,3,panel,.4)
        names = [['GREC\nC/M','A\n1','N\n2','B\n3','GREC\nC/M'],['MARK','W\n4','M\n5','E\n6','I/P'],['.',':\n7','S\n8','C\n9','SHF'],['A/P','CLR','-\n0','DATA','MENU']]
        for j,row in enumerate(names):
            for i,word in enumerate(row):
                a, b = cols[i], sy(lines_[j])
                box(a,b,F-6.6,16.6,16.4,8,dark_key,1.4,bevel=1.2)
                label(a,b,F-6.6,word,4 if '\n' in word else 4.6,white)
        lathe(22,sy(200),[(.05,F-3.4),(2,F-3),(3.4,F-1.6),(3.8,F)],grey,16)


def head_up_controls():
    Z = 706
    x, y = unit(-95,214,92,262,Z,panel,3,0,depth=60)
    label(-4,219,Z,'HUD',5,white)
    for a,b,angle,word in [(-75,232,190,'BRT'),(47,232,205,'BRT'),(76,232,215,'CONT')]:
        disc(a,b,Z-1.4,8.4,boot,3)
        milled(a,b,Z-1,7.2,6.4,15,12,angle=angle)
        label(a+(1 if a > 50 else 0),220,Z,word,4,white)
    label(-89,240,Z,'OFF',3.6,white)
    label(61.6,240,Z,'OFF',3.6,white)
    tall(33,235,Z,'VID',3.6,5)
    for a,b,t,names in [(-42,235,-.1,('NORM','REJ 1','REJ 2')),(-2,235,1,('DAY','AUTO','NIGHT'))]:
        switch(a,b,Z,t,long=16)
        for i,word in enumerate(names):
            label(a-17,229.4+i*5.6,Z,word,3.6,white)
    tall(-28,235,Z,'SYM',3.6,5)
    border([(-32,225),(-28,225),(-28,228)],Z-.3,white,.6,False)
    border([(-32,245.4),(-28,245.4),(-28,242)],Z-.3,white,.6,False)
    label(20,228.6,Z,'BIT',3.8,white)
    disc(21,238,Z-.6,3.6,shroud,1)
    for a,b in [(-54,250),(56,253),(88,219)]:
        brassy(a,b,Z,2.3)
    for a,word in [(-38,'A/A'),(-12,'A/G'),(13,'NAV'),(38,'INST')]:
        label(a,249.8,Z,word,4.2,white)
        box(a,257,Z-3,19,8.6,14,boot,1,bevel=.8)
        box(a,257,Z-3.4,16.6,6.4,1,shroud,.5)
        label(a,257,Z-3.4,word,4.6,bulb(word,GREEN))


# --- Displays --------------------------------------------------------------------------------------------
def display(name, x, z, case, corners_, glass_, corner, sides, tops, side_x, top_y, bottom_y, a, edge=boot):
    """Colour display: a cast case, keys on its four sides and a deep glass."""
    x0, y0, x1, y1 = case
    gx, gy, gw, gh = glass_
    cx, cy, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    n = 5
    outer = ringed(cx,cy,w,h,corners_,n,False)
    middle = ringed(gx,gy,gw+7,gh+7,corner+2,n)
    inner = ringed(gx,gy,gw,gh,corner,n)
    collar(outer,middle,z,z+14,panel,panel,z+3)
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
        x, z = s*212, 750
        display(name,x,z,(x-102,80,x+102,285),(20,20,4,4),(x,181.5,153,155),14,(129,225),(-48,48),90.5,91,267.6,10.5)
        rocker(x+90,102,z,7.4,18)
        label(x+76,94,z,'ON',4.6,white)
        label(x+90,116.6,z,'OFF',4.6,white)
        rocker(x-90.5,257,z,7.4,18)
        label(x-75,262,z,'BRT',4.8,white)
        rocker(x+90.5,257,z,7.4,18)
        label(x+73,262,z,'CONT',4.8,white)
        label(x-76,95,z,'BIT',4.8,white)
        disc(x-87,99,z-.6,3.8,shroud,1)
        ring(x-87,99,z-.8,4.8,1,brown,1,24)
        for a,b in [(-64,86),(64,86),(-96.4,280),(96.4,280),(-60,279.6),(60,279.6)]:
            brassy(x+a,b,z,2.2)
    z = 754
    display('CENTRE',0,z,(-87,264,87,456),(14,14,6,6),(0,365.5,130,131),15,(323.6,404),(-40,40),78,288.7,444.8,9.6,bronze)
    rocker(76,295,z,6.6,16)
    label(63,286,z,'ON',4.2,white)
    label(77,307.6,z,'OFF',4.2,white)
    rocker(-77.4,429,z,6.6,16)
    label(-66,436,z,'BRT',4.4,white)
    rocker(77.4,429,z,6.6,16)
    label(63.6,436,z,'CONT',4.4,white)
    label(-64,287,z,'BIT',4.4,white)
    disc(-75,290,z-.6,3.4,shroud,1)
    for a,b in [(-55,280),(55,280),(-81,449),(81,449),(-54,452),(54,452)]:
        brassy(a,b,z,2.1)


# --- Lights under the hood ------------------------------------------------------------------------------------
def warnings():
    Z = BOARD-3
    for s,x,y in [(-1,-166,38),(1,173,39)]:
        # Reading lamps on their brackets.
        casting([(x-11,y-9),(x+11,y-9),(x+7,y+6),(x-7,y+6)],Z-6,12,panel,1)
        rod((x,y-2,Z-16),(x,y-2,Z-6),4.6,grey,16)
        rod((x,y-2,Z-19),(x,y-2,Z-16),3.4,pale,16)
    sign(-197.5,58,Z,27,11,'EMIS LMT',4.8,'EMIS LMT',GREEN)
    blank(-234.5,62,Z,27,10)
    box(-155,61.5,Z-5.4,31,24,8,boot,1.4,bevel=1)
    box(-155,61.5,Z-6,26.6,19.6,2,shroud,.8)
    label(-155,61.5,Z-6,'MASTER\nCAUTION',5.4,caution)
    for i,(word,name,rgb) in enumerate([('LOW\nALT','LOW ALT',RED),('TF\nFAIL','TF FAIL',RED),('SAM','SAM',RED),('AI','AI',RED),('CAN\nUNLKD','CAN UNLKD',AMBER)]):
        sign(142+i*19.4,61.5,Z,17,17,word,4.6 if '\n' in word else 6.4,name,rgb,name in ('LOW ALT','TF FAIL','CAN UNLKD'))
    blank(142,42,Z,17.6,17.6)
    for x,y in [(-216,57),(-176.4,58),(-248,61),(163,46),(234,63),(176,51)]:
        brassy(x,y,Z+1.4,2)


def left_column():
    """Fire lights and the discharge of the bottles."""
    Z = BOARD-3
    casting([(-321,124),(-320,282),(-388,282),(-388,196),(-366,150)],Z,6,panel,1)
    # The striped plate of the discharge switch.
    strip([(-363,160.4),(-319.6,160.4)],Z-.6,11,11)
    strip([(-363,187.8),(-319.6,187.8)],Z-.6,11,11)
    strip([(-358,166),(-358,182)],Z-.6,9.6,8)
    strip([(-324.4,166),(-324.4,182)],Z-.6,9.6,8)
    box(-341.2,174,Z-1.2,24,17,2,brown,2)
    label(-341.4,159.6,Z-1.2,'DISCHARGE',5,white)
    label(-341.4,189,Z-1.2,'TEST',5,white)
    label(-325,176,Z-1.2,'OFF',4.4,white)
    switch(-342,176,Z-1,-.2,.5,long=20)
    def fire(x, y, name):
        """Push light split in four."""
        box(x,y,Z-3,24,22,7,boot,1.4,bevel=1)
        glow = bulb(name,'c8301c',.1)
        for u in (-1,1):
            for v in (-1,1):
                box(x+u*4.9,y+v*4.5,Z-5,8.6,7.8,4,dark_key,.8,bevel=.7)
        label(x,y-4.5,Z-5.2,'FIRE',5.4,glow)
        label(x,y+4.5,Z-5.2,'PUSH',5.4,glow)
    label(-352,198.4,Z,'AMAD',4.4,white)
    fire(-352,211.6,'AMAD FIRE')
    label(-353,229.4,Z,'L ENGINE R',4.4,white)
    fire(-367,245.6,'FIRE L')
    fire(-339,245.6,'FIRE R')
    for x,side in ((-367,'L'),(-339,'R')):
        sign(x,266,Z,23,10.4,'BURN THRU',4,'BURN '+side,RED,True)
    for x,y in [(-331,146),(-352,152),(-327,207),(-382,204),(-381,277)]:
        brassy(x,y,Z,2.2)


def right_column():
    """Laser and autopilot lights, and the three hydraulic gauges."""
    Z = BOARD-3
    casting([(320,122),(350,150),(388,190),(388,284),(312,284),(312,122)],Z+1,5,frame,1)
    casting(ringed(334,152,31,66,3,3),Z-2,8,panel,1)
    for y in (133,150):
        blank(330,y,Z-2,17,14)
    sign(333.5,175.5,Z,25,14.6,'LASER\nARMED',5.2,'LASER ARMED',RED)
    sign(359,177.6,Z,16,14,'A/P',5.6,'AP',GREEN)
    casting([(347,128),(353,134),(353,164),(347,164)],Z-6,10,panel,.8)
    D = Z-1
    casting(ringed(346.5,212,60,50,9,3),D,8,frame,1.2)
    casting(ringed(345,253,70,50,8,3),D+.6,7,frame,1.2)
    psi = lambda v: 130+v*60
    for x,y,word,name in [(345,212,'UTIL','HYD UTIL'),(327,255,'PC1','HYD PC1'),(363,255,'PC2','HYD PC2')]:
        r = 12.4
        d = gauge(x,y,r,D+2,False)
        scale_marks(x,y,d,r-.2,psi,range(5),[i/2 for i in range(9)],.8,white,.2)
        words(x,y,d+.2,r*.6,psi,[(i,str(i)) for i in (0,1,2,3,4)],3.4)
        label(x,y+5,d+.2,'X1000',2.4,white)
        arc(x,y,d-.4,r-.3,1.8,psi(2.6),psi(3.4),glow_green)
        needle(name,x,y,d-2,r*.95,.3,2)
        label(x,y-(20.6 if word == 'UTIL' else 20),D,word,4.6,shroud)
    for a,b in [(322,192),(371,192),(322,232),(371,232),(316,273),(374,273),(345,240)]:
        rivet(a,b,D+(0 if b < 235 else .6),1.8,grey)


# --- Flight instruments --------------------------------------------------------------------------------------------
D = SHEET-7


def flight():
    knots = table([(0,0),(100,60),(150,105),(200,150),(300,205),(400,245),(500,275),(600,300),(700,322),(800,342)])
    r = 27
    # Airspeed.
    x, y = unit(-311,317.6,-248.6,382.4,D,corner=5)
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r-.3,knots,[100,150,200,300,400,500,600,700,800],range(60,800,20),1.1,white,.18)
    words(x,y,d+.2,r*.64,knots,[(100,'1'),(150,'1.5'),(200,'2'),(300,'3'),(400,'4'),(500,'5'),(600,'6'),(800,'8')],6.4)
    label(x+1,y+5.4,d+.2,'KNOTS',3.6,white)
    label(x+1,y+9.4,d+.2,'X 100',2.8,white)
    needle('SPEED',x,y,d-3,r*.97,.24,3.2,white,.12)
    # Standby horizon in its raised case, and the knob that cages it.
    E = D-3
    unit(-245.4,312,-173.6,384.6,E,corner=5,inset=5.4,depth=20)
    x, y = -210, 348
    lathe(x,y,[(25.4,E+2),(25.8,E-6),(27.4,E-8.4),(30,E-8),(31.6,E-5),(32,E+2)],boot,64)
    disc(x,y,E+.4,26,shroud,1)
    screen('STANDBY',x,y,E-.2,50,50,crt)
    a, b = -184.4, 375.4
    arc(a,b,E-.4,13.6,2.6,-70,60,grey)
    rod((a,b,E-5),(a,b,E),8,boot,24)
    milled(a,b,E-4,5.2,5,18,10,grey,angle=30)
    # Altimeter.
    x, y = unit(-170,317.6,-107.6,382.4,D,corner=5)
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r-.3,lambda v: v*36,range(10),[i/5 for i in range(50)],1.1,white,.15)
    words(x,y,d+.2,r*.7,lambda v: v*36,[(i,str(i)) for i in range(10)],6.6)
    box(x-1,y-6.6,d-.5,33,8.6,.9,shroud,.6)
    border([(x-17.6,y-11),(x+15.6,y-11),(x+15.6,y-2.2),(x-17.6,y-2.2)],d-.6,white,.6)
    screen('HEIGHT',x-1,y-6.6,d-.8,32,8,crt)
    label(x,y+6,d+.2,'ALT',4.6,white)
    box(x,y+13.4,d-.4,18,6.4,.8,shroud,.4)
    screen('BARO',x,y+13.4,d-.6,17,5.8,crt)
    needle('ALTITUDE',x,y,d-3,r*.97,.24,3.2,white,.12)
    ribbed(x-25.4,y+26,D,4.8,10)
    # Angle of attack, in a case of another colour.
    alpha = lambda v: 270-v*7.6
    x, y = unit(-311,385.4,-248.6,450.4,D-1,khaki,corner=5)
    d = gauge(x,y,r,D-1,False)
    scale_marks(x,y,d,r-.3,alpha,range(0,46,10),range(0,46,2),1.1,white,.18)
    words(x,y,d+.2,r*.68,alpha,[(i,str(i)) for i in range(0,41,10)],6.4)
    label(x+2,y-9.6,d+.2,'ANGLE OF\nATTACK',3.8,white)
    needle('ALPHA',x,y,d-3,r*.97,.24,3.2,white,.12)
    # Vertical speed.
    rate = lambda v: 270+v*27.5
    x, y = unit(-243.4,387.4,-177,450.4,D,corner=5)
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r-.3,rate,range(-6,7),[i/2 for i in range(-12,13)],1.1,white,.18)
    words(x,y,d+.2,r*.68,rate,[(i,str(abs(i))) for i in (-6,-4,-2,0,2,4)],6.6)
    label(x+4,y-8,d+.2,'1000 FT PER MIN',2.4,white)
    label(x-15.6,y-5.4,d+.2,'UP',3,white)
    label(x-13.8,y+5.4,d+.2,'DOWN',3,white)
    needle('CLIMB',x,y,d-3,r*.97,.24,3.2,white,.12)
    # Emergency jettison: a striped cup over its button.
    x, y = -136, 417
    casting(ringed(-139.6,440,66,31,3,3),D+1,14,panel,1)
    strip([(-172,430),(-107.4,430)],D+.4,14,12.6)
    label(-139.6,448.6,D+1,'EMERG JETT',5.4,white)
    for a in (-167,-112):
        brassy(a,430,D+.4,2.2)
    x, y = -127, 412
    rod((x,y,D-22),(x,y,D),15.4,orange,40,16)
    banded(x,y,D-21,D-1,15.6,7,1.3,boot)
    lathe(x,y,[(13,D-12),(13.2,D-24),(14,D-26.6),(16,D-27),(17.2,D-25),(17,D-22),(16,D-20)],yellow,48)
    disc(x,y,D-13,13.2,orange,2)
    for k in (-1.6,-.6,.5,1.5):
        u, v = cos(.8)*3, sin(.8)*3
        c = k*7
        line(x+c-5,y+7,x+c+5,y-7,D-13.4,boot,2.4)
    box(x,y,D-14.4,16,8.6,2,boot,.6)
    label(x,y,D-14.4,'PUSH TO\nJETT',3.4,white)


def timing():
    r = 26
    x, y = unit(109,327.4,174,390,D,corner=5)
    d = gauge(x,y,r,D,False)
    f = lambda v: v*6
    scale_marks(x,y,d,r-.3,f,range(0,60,5),range(60),1,white,.13)
    words(x,y,d+.2,r*.7,f,[(i*5,str(i)) for i in range(1,13)],5.4)
    for i in range(0,60,10):
        u, v = way(i*6)
    for name,length,w,h,color in [('HOUR',.62,3.2,2.4,white),('MINUTE',.9,2.4,3.4,white),('SECOND',.95,.9,4.4,yellow)]:
        needle(name,x,y,d-h,r*length,.22,w,color,.1)
    for a,b in [(x-25,y+26),(x+25,y-26)]:
        ring(a,b,D-3,4.6,1.4,alloy,4,24)
        rod((a,b,D-7),(a,b,D),3.4,boot,16)
    cabin = lambda v: 180+v*5.8
    x, y = unit(110,392.4,173,456.4,D,corner=5)
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r-.3,cabin,range(0,51,10),range(0,51,2),1.1,white,.18)
    words(x,y,d+.2,r*.68,cabin,[(i,str(i)) for i in range(0,51,10)],6.4)
    label(x,y+6.6,d+.2,'CABIN\nPRESS ALT',3.4,white)
    label(x,y+13,d+.2,'X 1000',2.8,white)
    needle('CABIN',x,y,d-3,r*.97,.24,3.2,white,.12)


def engine_group():
    """Data module, engine monitor and fuel."""
    casting(ringed(266.5,328.5,147,31,2,3),D-1,14,olive,1)
    for x in (198.6,334):
        brassy(x,331,D-1,2.3)
    box(220.5,331.6,D-6,28,15,6,frame,1.6,bevel=1.4)
    label(220.5,332,D-6,'PUSH REL',4.8,white)
    label(277,317.6,D-1,'DTM RECEPTACLE',4.6,white)
    collar(ringed(276.5,332,78,22,4,3),ringed(276.5,332,74,18,3,3),D-2.4,D+2,worn,brown,D+1.4)
    box(276.5,332,D-.4,74,18,2,shroud,2)
    # Engine monitor: a deep olive case held by four large screws.
    E = D-6
    collar(ringed(232,405,122,110,6,3),ringed(233.4,405.5,98,90,10,3,False),E+2,E+20,olive)
    outer, inner = ringed(233.4,405.5,102,93,10,3,False), ringed(234,405.5,87,78,9,3,False)
    collar(outer,inner,E,E+6,olive,shroud,E+5)
    box(234,405.5,E+4.6,90,80,2,shroud,8)
    screen('ENGINES',234,405.5,E+4,86,77,crt)
    for a in (-1,1):
        for b in (-1,1):
            casting(ringed(232+a*52.4,405+b*47.4,15,14,5,3),E-1,6,olive,1)
            brassy(232+a*52.6,405+b*47.4,E-1,4.8)
    for a,b in [(213,355),(256,355),(213,456),(256,456),(174.6,392),(289.6,392),(174.6,420),(289.6,420)]:
        brassy(a,b,E+2,1.8)
    # Fuel.
    E = D-4
    casting(ringed(334.5,407,87,110,(5,5,12,5),3),E,20,rim,1.3)
    for a,b in [(-38,-49.6),(38,-49.6),(-38,49),(30,49.6)]:
        brassy(334.5+a,407+b,E,2.3)
    label(334,357.4,E,'FUEL QTY',5.4,white)
    x, y, r = 334, 386, 24
    key_ = [(x+r*1.03*cos(a),y+r*1.03*sin(a)) for a in [radians(q) for q in range(152,389,12)]]+[(361,399),(361,432),(307,432),(307,399)]
    plate(key_,E-.6,2,shroud)
    border(key_,E-.8,rim,1.4)
    d = E-1
    fuel = lambda v: 240+v*17.142857
    scale_marks(x,y,d,r-.8,fuel,range(0,15,2),range(15),1.1,white,.2)
    words(x,y,d,r*.62,fuel,[(i,str(i)) for i in range(0,15,2)],5.6)
    label(x,y-6,d,'INTL',4,white)
    label(x,y-1.8,d,'LBS X 1000',2.6,white)
    needle('FUEL',x,y,d-2,r*.95,.16,2.8,white,.14)
    u, v = way(fuel(3))
    first = len(faces)
    plate([(x+u*(r+1)-v*2.6,y+v*(r+1)+u*2.6),(x+u*(r+1)+v*2.6,y+v*(r+1)-u*2.6),(x+u*(r-4),y+v*(r-4))],d-.8,.6,white)
    screen('COUNTERS',x,415,d-.4,50,20,crt)
    label(371,368.6,E,'BINGO',4.2,white)
    disc(371.6,381,E-1.4,6.2,boot,3)
    milled(371.6,381,E-1,5.4,5,9,14,mark=False)
    plate([(369,383),(374.4,383),(371.6,377)],E-10.3,.3,boot)
    label(334,436.6,E,'TANK 1',3.6,white)
    for a,b,word in [(308,440,'INTL\nWNG'),(311,449,'FEED'),(313,457,'BIT'),(359,439,'EXT WNG'),(361,446.6,'EXT CTR'),(359,455,'CONF\nTANK')]:
        label(a,b,E,word,3.4,white)
    disc(334,447,E-1.4,9.4,boot,3)
    milled(334,447,E-1,8.4,7.2,11,16,mark=False)
    rows = []
    turn = radians(165)
    c, s = sin(turn), -cos(turn)
    for q,w,z in [(-6,4.4,E-12),(-5,4.6,E-19),(8,4.2,E-19.4),(11,3.2,E-13)]:
        rows.append([(334+c*q-s*w,447+s*q+c*w,E-10),(334+c*q+s*w,447+s*q-c*w,E-10),(334+c*q+s*w*.85,447+s*q-c*w*.85,z),(334+c*q-s*w*.85,447+s*q+c*w*.85,z)])
    solid(rows,pale)
    line(334-c*3,447-s*3,334+c*8,447+s*8,E-19.6,boot,1)


def armament():
    E = D+1
    pts = [(-378,316),(-351,316),(-348,319),(-336,319),(-333,315),(-314,315),(-311,318),(-311,466),(-325,466),(-327,474),(-356,474),(-358,466),(-382,466),(-382,320)]
    casting(rounded(pts,2,2),E,14,panel,1)
    for x,y in [(-376,323),(-318,321),(-317,386),(-377,412),(-377,460),(-317,460)]:
        brassy(x,y,E,2.4)
    label(-346,323.4,E,'ARMT',5.2,white)
    x, y = -352, 357
    for a,word,k,size in [(-62,'OFF',1.02,4),(-34,'MAN\nRET',1.08,3.8),(2,'ALTN\nREL',1.02,3.8),(38,'OFF',1.08,4),(66,'SEL\nJETT\nCOMBAT',1.24,3.8),(96,'A/A',1.12,4),(122,'A/G',1.14,4)]:
        u, v = way(a)
        label(x+u*27*k,y+v*24.6*k,E,word,size,white)
        line(x+u*17.4,y+v*17.4,x+u*20.6,y+v*20.6,E-.4,white,.8)
    # Its knob: a wide grey dial with a red button at its end.
    disc(x,y,E-1.4,17,boot,3)
    lathe(x,y,[(15,E-7),(16.4,E-5),(16.4,E)],grey,40)
    disc(x,y,E-6.4,15.4,grey,2)
    milled(x,y,E-6,13.6,12.2,17,20,grey,mark=False)
    u, v = way(38)
    line(x+u*3,y+v*3,x+u*13.4,y+v*13.4,E-7.6,white,1.6)
    lathe(x,y,[(9.4,E-22.6),(9.8,E-25),(11,E-25.8),(12.2,E-25),(12.4,E-22)],pale,40)
    disc(x,y,E-23.6,9.6,wine,2)
    label(x,y,E-23.6,'JETT',5.4,pale)
    label(-341,390,E,'MASTER',5.2,white)
    label(-340,395.8,E,'ARM',4.4,white)
    label(-326,425,E,'SAFE',4.8,white)
    switch(-340,410,E,live='ARM',long=24)


def undercarriage():
    """Landing gear, pitch ratio and their lights."""
    E = D+1
    casting(ringed(-371,524,86,96,4,3),E,14,olive,1.2)
    for x,y in [(-408,482),(-334,482),(-408,566),(-334,566)]:
        brassy(x,y,E,2.4)
    casting(ringed(-346,532,34,50,2,3),E-1.6,4,panel,.8)
    label(-352,480.6,E,'WHEELS',3,white)
    for x,y,word in [(-361,487,'NOSE'),(-372,498,'LEFT'),(-349,498,'RIGHT')]:
        sign(x,y,E,18,7.4,word,4.8,word,GREEN)
    box(-372,523,E-.6,9,56,2,shroud,3)
    tall(-358.6,513,E-1.6,'UP',4.2,5)
    tall(-358.6,545,E-1.6,'DN',4.2,5)
    label(-353,564,E,'LDG GR',4.8,white)
    first = len(faces)
    rod((-372,505,E-46),(-372,505,E-1),3.4,alloy,16)
    box(-372,505,E-44,9,14,10,grey,3,bevel=1.4)
    # A clear red wheel with its lamp inside.
    glow = lamp('GEAR UNSAFE','8d3a35')
    for i in range(9):
        a = (i-4)*3.4
        k = (1-(abs(a)/20)**2.6)**.5
        rod((-372+a-1.72,505,E-54),(-372+a+1.72,505,E-54),21.4*k,glow if i in (3,5) else wine,36)
    moving.append(('Handle GEAR',dial_frame(-372,505,E-1),first,len(faces)))
    disc(-342,522,E-3,5.6,boot,4)
    rod((-342,522,E-8),(-342,522,E-2),4.4,frame,20,4.8)
    label(-342,538,E-1.6,'WARN\nTONE\nSIL',4.2,white)
    for x,y in [(-354,512),(-334,554)]:
        brassy(x,y,E-1.6,2)
    # Pitch ratio.
    x, y, r = -307, 497, 13.4
    d = gauge(x,y,r,SHEET,False)
    ratio = lambda v: 270+v*225
    scale_marks(x,y,d,r-.2,ratio,[i/5 for i in range(6)],[i/10 for i in range(11)],.8,white,.24)
    words(x,y,d+.2,r*.58,ratio,[(i/5,['0','.2','.4','.6','.8','1'][i]) for i in range(6)],3.4)
    needle('PITCH RATIO',x,y,d-2,r*.95,.25,2)
    brassy(-308,480,SHEET,1.9)
    casting(ringed(-308,543,41,52,3,3),E,14,panel,1)
    brassy(-324,522.6,E,2.2)
    brassy(-292,564,E,2.2)
    label(-307,522,E,'AUTO',4.6,white)
    label(-307,562,E,'EMERG',4.6,white)
    tall(-325,544,E,'PITCH',3.8,5)
    tall(-291,543,E,'RATIO',3.8,5)
    switch(-308,541,E,.5,-.7,long=20)


def starter():
    E = D+1
    casting(ringed(335,516,102,80,4,3),E,14,panel,1.2)
    for x,y in [(302,482),(364,482),(292,549),(380,549)]:
        brassy(x,y,E,2.4)
    tall(292,512,E,'JET FUEL',4,5.6)
    tall(300,514,E,'STARTER',4,6.4)
    x, y = 318, 513
    disc(x,y,E-.8,14,shroud,2)
    rod((x,y,E-7),(x,y,E),9.4,grey,6,10)
    rod((x,y,E-11),(x,y,E-7),6.4,alloy,24,7)
    first = len(faces)
    rod((x,y,E-34),(x,y,E-8),4,alloy,18)
    leaf(x,y,E-32,6.8,24,11,pale,'PULL',rim)
    moving.append(('Switch START',dial_frame(x,y,E-8),first,len(faces)))
    label(361,494,E,'BRAKEHOLD',5,white)
    label(360,501,E,'ON',4.4,white)
    label(348.6,526,E,'OFF',4.4,white)
    switch(361,514,E,live='BRAKE',long=24)


# --- Pedestal -----------------------------------------------------------------------------------------------------------
def breaker(x, y, z, word):
    rod((x,y,z-4),(x,y,z),5,boot,6,5.2)
    rod((x,y,z-13),(x,y,z-4),3.5,boot,18)
    lathe(x,y,[(2.6,z-13.4),(3.6,z-13.2),(3.9,z-11.6),(3.6,z-10.6)],grey,20)
    label(x,y,z-13.2,word,3.6,white)


def pedestal():
    E = SHEET-1.4
    # Emergency brake and steering.
    strip([(-96,496),(-48,496)],E,20,12)
    box(-73,496,E-.8,38,13,2,panel,.8)
    label(-73,496,E-.8,'EMERG BK\nSTEER',4.6,white)
    brassy(-91,498,E-.6,2.4)
    x, y = -69, 516
    disc(x,y,E-.8,13,shroud,2)
    rod((x,y,E-8),(x,y,E),8,grey,6,9)
    rod((x,y,E-30),(x,y,E-8),4.6,yellow,18)
    leaf(x,y+3,E-28,8,29,11,yellow,'PULL',white,False,True)
    # Breakers of the flight controls.
    casting(ringed(-.5,524,98,70,3,3),E-1,10,panel,1)
    for x,y in [(-43,553),(43,553),(-43,496),(43,496)]:
        brassy(x,y,E-1,2.2)
    box(1,526,E-1.4,42,52,2,shroud,2)
    for j,y in enumerate((508,526,543)):
        breaker(-10,y,E-1,'7.5')
        breaker(13,y,E-1,'4')
        label(-33,y,E-1,'AFCS\nESS DC',4,white)
        label(35.6,y,E-1,('AFCS\nESS AC','AFCS\nESS AC','FLAPS')[j],4,white)
    label(69,496,E,'RUD PED\nADJ',4.6,white)
    rod((70,530,E-5),(70,530,E),7,grey,6,8)
    rod((70,530,E-22),(70,530,E-5),4.4,alloy,16)
    lathe(70,530,[(.05,E-34),(8,E-34),(11,E-33),(12,E-30),(11.4,E-26),(8,E-23),(4,E-21)],frame,36)
    label(70,530,E-34.2,'PULL',5.6,white)
    for x0,x1,y0,y1,x,rows_ in [(-101,-69,562,703,-93,[(594,'LG'),(613,'NWS'),(631,'SPEED\nBK'),(650,'L PITOT\nHEAT'),(668,'R PITOT\nHEAT')]),
            (68,102,560,668,93,[(588,'AFCS\nDC'),(608,'AFCS\nDC'),(628,'AFCS\nDC')])]:
        casting(ringed((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,3,3),E-1,10,panel,1)
        brassy(x0+8 if x0 < 0 else x1-8,y0+9,E-1,2.4)
        brassy(x0+8 if x0 < 0 else x1-8,y1-9,E-1,2.4)
        box(x,(rows_[0][0]+rows_[-1][0])/2,E-1.4,13,rows_[-1][0]-rows_[0][0]+16,2,shroud,2)
        for y,word in rows_:
            breaker(x,y,E-1,'7.5' if x > 0 else '3')
            label(x+(17 if x0 < 0 else -16),y,E-1,word,3.7,white)
    # Air outlet with its slats.
    collar(ringed(2,627,130,132,5,3),ringed(.5,620,75,91,4,3),E-20,E-13,panel,shroud,E-3)
    box(.5,620,E-2,75,91,2,shroud)
    for a,b in [(-55,569),(57,569),(-55,686),(57,686)]:
        rivet(a,b,E-20,3,grey)
    for i in range(5):
        y = 583+i*18.6
        rows = [[(s*37+.5,y-8,E-14),(s*37+.5,y-6.4,E-15.4),(s*37+.5,y+8,E-4),(s*37+.5,y+6.4,E-2.6)] for s in (-1,1)]
        solid(rows,grey)
    for v in (-1,1):
        rod((-34,575,E-13),(-34,665,E-13),1.2,boot,8)
    box(-52,628,E-28,22,8,8,grey,1.4,bevel=1)
    casting([(-14,682),(10,682),(8,702),(-11,702)],E-25,22,panel,1)


# --- Quarter panels --------------------------------------------------------------------------------------------------------
def quarters():
    TURN = radians(14.5)
    for s in (-1,1):
        with turned(s*400,SHEET,s*TURN):
            plate([(s*x,y) for x,y in [(399,288),(440,288),(540,400),(610,620),(399,620)]],SHEET,4,frame)
    P = SHEET-3
    with turned(-400,SHEET,-TURN):
        # Hook, with the striped plate of the emergency gear beside it.
        casting(ringed(-461,441,112,74,4,3),P,8,panel,1.2)
        four(-461,441,P,50,31,2.4)
        strip([(-513,427),(-466,427)],P-.6,36,13)
        box(-490,451,P-.8,40,9,2,panel,1)
        label(-490,451,P-.8,'EMERG LG',5,white)
        label(-437,414,P,'UP',5,white)
        label(-437,454,P,'DOWN',5,white)
        tall(-417,434,P,'HOOK',5,7)
        switch(-437,433,P,live='HOOK',long=26)
        # Flap lights.
        box(-438,501,P-2,46,27,6,boot,2,bevel=1)
        sign(-438,494,P-2.4,38,9.4,'FLAP',7,'FLAP MOVING',AMBER)
        sign(-438,508.6,P-2.4,38,9.4,'FLAP',7,'FLAP',GREEN)
        casting(ringed(-434,545,62,46,2,3),P,8,panel,1)
        label(-434,532,P,'RADIO CALL',4.6,white)
        label(-434,543,P,'91-0318',8.4,white)
        label(-434,557,P,'TIRE LIMIT 217 KTS',4,white)
        # Emergency gear.
        x, y = -489, 530
        rod((x,y,P-7),(x,y,P+2),10,grey,6,11)
        rod((x,y,P-26),(x,y,P-7),5,yellow,18)
        leaf(x,y,P-24,9,31,12,yellow,'PULL',white,True,True)
        for y in (330,362,394):
            rivet(-410,y,SHEET,3.4)
    with turned(400,SHEET,TURN):
        # Caution lights: two columns of twelve.
        casting(ringed(441,479,64,140,4,3),P,8,olive,1.2)
        four(441,479,P,26.6,64,2.5)
        collar(ringed(441,479,54,122,2,3),ringed(441,479,50,118,1,3),P-3,P+3,panel,shroud,P+2)
        box(441,479,P-.6,50,118,2,shroud)
        screen('CAUTION',441,479,P-1,50,118,crt)
        # Emergency vent.
        casting(ringed(512,442,46,68,3,3),P,8,panel,1)
        strip([(490,424),(534,424)],P-.6,24,13)
        label(512,449,P,'TURN',5.6,white)
        label(512,468,P,'PULL',5.6,white)
        arc(505,458,P-.4,8,1.2,180,350,white)
        four(512,442,P,18.6,29.6,2.2)
        x, y = 528, 552
        rod((x,y,P-7),(x,y,P+2),10,grey,6,11)
        rod((x,y,P-26),(x,y,P-7),5,yellow,18)
        leaf(x,y,P-24,9,34,12,yellow,'VENT',white,True,True)
        for y in (330,362,394):
            rivet(411,y,SHEET,3.4)


glow_green = paint('Arc green', '1f7a3c', .3, .0)
with leaned(0,0,TILT):
    structure()
    cowl()
    head_up()
    up_front()
    head_up_controls()
    displays()
    warnings()
    left_column()
    right_column()
    flight()
    timing()
    engine_group()
    armament()
    undercarriage()
    starter()
    pedestal()
    quarters()

build('Strike instruments', 'models/interior/strike_front.glb', 'Strike', (-.512,-.88), lit=True)

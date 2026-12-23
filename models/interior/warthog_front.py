"""A-10C front: glareshield, keypad, two colour displays, flight and engine instruments, pedestal
and head-up display.

Run from repo root in Blender. The panel stands upright 752 mm ahead of the pilot. Places written
as two numbers above 100 inside `at` are half pixels of a picture taken with a lens of 831.5
pixels that looks 8.4 degrees down; the others are millimetres. The printed scales are the ones
of warthog.gd.
"""
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'7d848d'),(rim,'6b6863'),(screw,'5b5954'),(panel,'484340'),(hood,'393736'),(boot,'32302f'),(black,'393735'),(face,'2b3137'),
        (key,'7f838c'),(alloy,'b4b3ae'),(caution,'8a6a22'),(red,'b9281e'),(yellow,'d8a02c')]:
    recolor(coat,rgb)
grey = paint('Phosphate', '6d7072', .11, .5, .42)
pale = paint('Knobs', 'b0aea7', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .0, .95)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)
engraved = paint('Engraving', 'cfcdbf', .10, .0, .6)
dark_key = paint('Legend caps', '2d2d2d', .1, .0, .5)
cloth = paint('Padding', '3a3836', .1, .0, .8)
maroon = paint('Maroon', '594649', .1, .1, .5)
olive = paint('Olive knob', '6a6a4c', .1, .0, .6)
deck = paint('Side panels', '56524d', .1, .2, .6)
arc_green = paint('Arc green', '1f7a3c', .3, .0)
arc_amber = paint('Arc amber', 'd9b52a', .3, .0)
arc_red = paint('Arc red', 'c23322', .3, .0)
bars = paint('Steering bars', 'd8b02e', .4, .0)
brass = paint('Brass', '8a5a2c', .1, .6, .4)
camera = paint('Camera lens', '182238', .1, .0, .2)
band = paint('Orange band', 'c4622a', .1, .0, .5)
GREEN, AMBER, RED = '3fae5e', 'd8902a', 'c8402c'

PANEL, LENS, PITCH, OFF = 752, 831.5, radians(8.4), 35.7


def ray(X, Y):
    """Right, down and forward of the line of sight through a place of the picture."""
    a, b = (520+X/2-973.5)/LENS, (520+Y/2-540)/LENS
    return a, sin(PITCH)+b*cos(PITCH), cos(PITCH)-b*sin(PITCH)


def at(X, Y, h=0, hinge=0, z=PANEL, lean=0):
    """Where it meets a plane `h` mm behind `z`; a leaning plane is measured as drawn flat."""
    a, b, d = ray(X,Y)
    s, c = sin(lean), cos(lean)
    t = (h+hinge*s+z*c)/(b*s+d*c)
    return OFF+a*t, hinge+(b*t-hinge)*c-(d*t-z)*s


def collar(outer, inner, near, far, color, wall=None, floor=None):
    """Plate with an opening; both outlines have the same number of points."""
    if sum(a*d-b*c for (a,b),(c,d) in zip(outer,outer[1:]+outer[:1])) < 0:
        outer, inner = outer[::-1], inner[::-1]
    lay = lambda pts, z: [(*p,z) for p in pts]
    middle = [((a+c)/2,(b+d)/2) for (a,b),(c,d) in zip(outer,inner)]
    loft([lay(inner,near+.8),lay([(p[0]+(m[0]-p[0])*.05,p[1]+(m[1]-p[1])*.05) for p,m in zip(inner,middle)],near),
        lay([(p[0]+(m[0]-p[0])*.05,p[1]+(m[1]-p[1])*.05) for p,m in zip(outer,middle)],near),lay(outer,near+.8),lay(outer,far)],color,False,False)
    loft([lay(inner,far if floor is None else floor),lay(inner,near+.8)],color if wall is None else wall,False,False)


def cut(x, y, w, h, *corners_):
    """Rectangle with its four corners cut: upper left, upper right, lower right, lower left."""
    a, b, c, d = corners_ if len(corners_) == 4 else corners_*4
    l, r, t, u = x-w/2, x+w/2, y-h/2, y+h/2
    return [(l+a,t),(r-b,t),(r,t+b),(r,u-c),(r-c,u),(l+d,u),(l,u-d),(l,t+a)]


def strip(points, z, w, step=9.4):
    """Danger stripes along a line."""
    for (x,y),(a,b) in zip(points,points[1:]):
        n = max(1,round(hypot(a-x,b-y)/step))
        long, turn = hypot(a-x,b-y)/n, atan2(b-y,a-x)
        for i in range(n):
            t = (i+.5)/n
            box(x+(a-x)*t,y+(b-y)*t,z,long+.3,w,.5,boot,angle=turn)
            c, s = cos(turn), sin(turn)
            p = [(-long*.40,w/2),(long*.16,w/2),(long*.40,-w/2),(-long*.16,-w/2)]
            plate([(x+(a-x)*t+u*c-v*s,y+(b-y)*t+u*s+v*c) for u,v in p],z-.2,.4,yellow)


def lampshade(x, y, z, turn=2.2):
    """Black cap of a post light, its point toward the dial."""
    rod((x,y,z-9),(x,y,z),3.4,boot,16)
    pts = [(x+7.6*cos(turn+a),y+7.6*sin(turn+a)) for a in [radians(q) for q in range(62,300,14)]]+[(x+14*cos(turn),y+14*sin(turn))]
    loft([[(x+(p-x)*k,y+(q-y)*k,z-d) for p,q in pts[::-1]] for k,d in ((.55,17),(.86,16),(1,13.6),(.98,8))][::-1],hood)


def quarter(x, y, z, r=3.6):
    """Quarter-turn fastener with a dark slot."""
    disc(x,y,z-.3,r*1.3,boot,1)
    rod((x,y,z-1.6),(x,y,z),r*.84,grey,20,r)
    box(x,y,z-1.75,r*1.5,r*.3,.3,shroud,angle=x*3+y*7)


Z = PANEL

# --- Structure: a light grey sheet that shows between the units, and the dark behind it ----------
for s in (-1,1):
    edge_ = [(0,192),(322,192),(331,202),(362,288),(382,350),(398,430),(400,520),(400,560),(286,560),(272,556),(262,542),(238,520),(66,520),(66,534),(0,534)]
    plate([(s*x,y) for x,y in edge_],Z+3,9,frame)
    rod((s*331,203,Z+6),(s*362,288,Z+6),2.4,frame,8)
    rod((s*362,288,Z+6),(s*398,430,Z+6),2.4,frame,8)
    plate([(s*x,y) for x,y in [(0,188),(318,188),(356,290),(392,436),(392,556),(0,556)]],Z+26,4,shroud)
    # Louvers under the instruments, with their lip and slider.
    a, b = (-234,-69) if s < 0 else (69,226)
    m, w = (a+b)/2, b-a
    box(m,522.5,Z-6,w,9,26,panel,1.4,bevel=1)
    box(m,549,Z-2,w,4,24,panel,1,bevel=.8)
    for x in (a+2,b-2):
        box(x,536,Z-3,4,28,25,panel,.8,bevel=.6)
    box(m,536,Z+20,w,26,2,shroud)
    for i in range(1,5):
        box(a+w*i/5,536,Z+1,1.8,24,20,panel)
    box(m,541,Z+5,w-6,1.6,14,panel)
    label(a+w*.17,522.5,Z-6,'FACE' if s > 0 else 'FEET',4.8,white)
    label(b-w*.13,522.5,Z-6,'FEET' if s > 0 else 'FACE',4.8,white)
    x = a+w*(.24 if s < 0 else .72)
    disc(x,528,Z-14,4.6,boot,9)
    rod((x,528,Z-17),(x,528,Z-13),3.6,boot,16,4.6)
    for x in (a-3,b+3):
        rod((x,543,Z-6),(x,543,Z+4),4.4,frame,6)
        rod((x,543,Z-9),(x,543,Z-6),2.6,alloy,12)

# --- Glareshield ----------------------------------------------------------------------------------
def shell(points, thick):
    """Outline of a bent sheet from its upper side."""
    under = []
    for i,p in enumerate(points):
        a, b = Vector(points[max(i-1,0)]), Vector(points[min(i+1,len(points)-1)])
        along = (b-a).normalized()
        q = Vector(p)+Vector((-along.y,along.x))*thick
        under.append((q.x,q.y))
    return points+under[::-1]


for s in (-1,1):
    X = lambda pts: [(s*x,y) for x,y in pts]
    # Upper lip: a sheet that comes toward the pilot and turns down to a point.
    lip = rounded([(158,137.6),(262,137.6),(287,141),(305,153),(321,176)],16,5,False)
    rows = []
    for z,t,lower in [(0,.9,.8),(1.2,0,0),(60,0,0),(160,0,0)]:
        ring_ = shell(lip,5-lower)
        # Its tip reaches further out than the end beside the handles.
        rows.append([(s*x,y+t*(1 if i < len(lip) else 0),z+640+21*(1-max(0,min(1,(x-170)/130))**1.6)*(1-z/160)) for i,(x,y) in enumerate(ring_)])
    solid(rows,hood)
    # Lower lip, its end under the point of the upper one.
    rows = []
    for z,x1,y0 in [(653,318,174),(654.4,319,173.6),(680,312,179),(704,306,184)]:
        rows.append([(s*x,y,z+(9 if x < 200 else 0)*(704-z)/51) for x,y in [(158,y0),(x1-14,y0),(x1,y0-1),(x1+2,y0+3),(x1-12,y0+4),(158,y0+4)]])
    solid(rows,hood)
    # Black face at the bottom of the mouth, with stripes around it.
    plate(X([(158,139),(262,139),(286,143),(303,155),(316,172),(318,186),(158,186)]),699,5,black)
    plate(X([(309,160),(318.4,174),(320,184),(306,184)]),664,40,shroud)
    strip(X([(162,181.4),(302,181.4)]),698.6,5)
    strip(X([(303,179),(307,166),(296,154.4),(281,147.6),(262,145.4),(250,145)]),698.6,4.6)
    strip(X([(250,145),(162,145)]),698.6,4.6)
    # Wall beside the fire handles.
    rows = []
    for y,z in [(137,662),(142,661),(172,662),(178,665),(184,676),(188,700)]:
        rows.append([(s*156.6,y,z),(s*160.6,y,z),(s*160.6,y,Z),(s*156.6,y,Z)])
    solid(rows,hood)
    plate(X([(157,178),(300,178),(300,192),(157,192)]),722,20,shroud)
    phillips(s*292,163,699,2.4,grey)
    label(s*(276 if s < 0 else 268),168,699,'+',6,engraved)
    # Deck toward the windscreen, and its grey end.
    rows = []
    for z,x1,y0,y1 in [(790,288,146,190),(806,290,149,192),(880,284,160,196),(985,256,176,206)]:
        rows.append([(0,y0,z),(s*(x1-60),y0,z),(s*(x1-22),y0+5,z),(s*x1,y0+20,z),(s*x1,y1,z),(0,y1,z)])
    solid(rows,deck)
label(-238,162,699,'EXT\nSTORES\nJETT',6,white)
x, y = -207, 165
lathe(x,y,[(11.4,699),(11.6,690),(12.4,686.4),(13.8,685.4),(15.2,686.4),(15.6,690),(15.6,699)],alloy,48)
disc(x,y,697,11.6,black,2)
rod((x,y,690),(x,y,697),8.6,grey,6)
rod((x,y,684),(x,y,690),6.4,red,28,6.8)
label(238,163,699,'FIRE\nEXTING\nDISCH',6,white)
x, y = 191, 164
for i in (-1,1):
    line(x+i*4,150.6,x+i*13,150.6,698.4,engraved,.9)
    plate([(x+i*13,148.4),(x+i*13,152.8),(x+i*18,150.6)],698.4,.4,engraved)
disc(x,150.6,698.6,1.7,engraved,.4)
lathe(x,y,[(7.8,699),(8,693),(8.6,691.6),(9.8,692),(10.2,699)],alloy,40)
disc(x,y,696,8,black,2)
rod((x,y,690),(x,y,696),5.4,boot,20)
box(x,y,676,6.4,12,16,pale,2,bevel=1.4)

# Roof over the fire handles.
rows = []
for z,y in [(676,140.8),(677.4,140),(700,139.4),(800,141)]:
    rows.append([(-157,y,z),(157,y,z),(157,y+5,z),(-157,y+5,z)])
solid(rows,hood)
box(0,157,690,312,20,60,shroud)
for x in (-119,0,119):
    rod((x,140.6,684),(x,138.4,684),3.8,brass,16,3)

# Fire handles, and the scuffed covers between them.
for x,word,lit in [(-119,'L\nENG','FIRE L'),(0,'APU','FIRE APU'),(119,'R\nENG','FIRE R')]:
    rows = []
    for u,t in [(-36,1),(-35,0),(35,0),(36,1)]:
        rows.append([(x+u,142.6+t,672),(x+u,148+t*.5,664.6+t),(x+u,158.4-t*.5,664.6+t),(x+u,164-t,672),(x+u,164-t,686),(x+u,142.6+t,686)])
    solid(rows,black)
    with leaned(148,664.5,radians(53)):
        stripes(x,143.6,664,69,7.6,step=11)
    with leaned(158.4,664.5,radians(-53)):
        stripes(x,162.8,664,69,7.6,step=11)
    glow = lamp(lit,RED)
    small_ = 6.4 if len(word) > 3 else 8.4
    for z,ink in ((664.6,white),(664.4,glow)):
        label(x-23.6,153.2,z,'FIRE',8.4,ink)
        label(x+24,153.2,z,'PULL',8.4,ink)
        label(x,153.2,z,word,small_*.8 if len(word) > 3 else small_,ink)
        for i in (-1,1):
            label(x+i*(10.4 if len(word) > 3 else 11.6),153.2,z,'>' if i > 0 else '<',7.4,ink)
for x in (-59.5,59.5):
    rows = []
    for z,t in [(652.6,1.6),(654,.3),(656,0),(700,0)]:
        rows.append([(x+u,y,z) for u,y in [(-21.6+t,143.4+t),(21.6-t,143.4+t),(21.6-t,163.6-t),(-21.6+t,163.6-t)]])
    solid(rows,hood)

# Captions under them.
for s,words_ in [(-1,('GUN\nREADY','STEERING\nENGAGED')),(1,('MARKER\nBEACON','CANOPY\nUNLOCKED'))]:
    x = s*(110 if s < 0 else 107)
    box(x,190.6,Z-12,79,17,20,panel,1.4,bevel=1)
    for i,word in enumerate(words_):
        a = x+(i*2-1)*16.6
        box(a,190,Z-14,31,12,8,boot,1,bevel=.8)
        box(a,190,Z-14.6,28,10,2,shroud,.6)
        title = {'STEERING\nENGAGED':'NOSEWHEEL STEERING'}.get(word,word.replace('\n',' '))
        label(a,190,Z-14.6,word,4.4,lamp(title,'9be04a' if title == 'CANOPY UNLOCKED' else GREEN))
    for a in (-36,36):
        phillips(x+a,190,Z-12,1.9)

# --- Keypad on the coaming ----------------------------------------------------------------------------
LEAN, FOOT, NEAR = radians(25), 147, 712
def pad(X, Y, h=0):
    return at(X,Y,h,FOOT,NEAR,LEAN)
with leaned(FOOT,NEAR,LEAN):
    I = NEAR
    x0, y0 = pad(580,26)
    x1, y1 = pad(1068,134)
    x, y, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    box(x,y,I,w,h,16,panel,2.4,bevel=1.6)
    box(x,y+1,I+16,w-8,h-6,54,hood,3)
    heads(x,y,I,w/2-5.4,h/2-5.4,2.8)
    phillips(*pad(836,87),I,2.3)
    def raised(a, b, w_, h_, word='', sub='', size=3.4, round_=False):
        if round_:
            disc(a,b,I-1.6,6.6,shroud,3)
            rod((a,b,I-7),(a,b,I-1),5.6,key,28,5.9)
            lathe(a,b,[(5,I-7.2),(5.5,I-7.3),(5.8,I-6.4)],worn,28)
        else:
            box(a,b,I-1.6,w_+1.8,h_+1.8,3,shroud,1.2)
            box(a,b,I-6.6,w_,h_,6,worn,1.4,bevel=.9)
            box(a,b,I-7,w_-1.4,h_-1.4,2,key,1.1,bevel=.5)
        if word:
            label(a,b,I-7,word,size,white)
        if sub:
            label(a,b+8,I,sub,3.2,white)
    rows = [[('1\nABC','SYS'),('2\nDEF','NAV'),('3\nGHI','WP'),('HACK','POS'),('FUNC',''),('ENT','')],
            [('4\nJKL','OSET'),('5\nMNO','FPM'),('6\nPQR','PREV'),('0','STEER'),('LTR',''),('MK','UPDT')],
            [('7\nSTU','FPLAN'),('8\nVWX','MARK'),('9\nYZ','MSN'),('SPC','WAYPT'),('CLR','MALF'),('ALT\nALRT','')]]
    for j,row in enumerate(rows):
        for i,(word,sub) in enumerate(row):
            a, b = pad([636,671,705,739,774,812][i],[41,75,109][j])
            wide = 13.6 if word == 'ENT' else 10.4
            raised(a,b,wide,10.2,word,sub,4 if '\n' not in word else 3.4,word in ('FUNC','LTR'))
    for u in (855,889,923):
        for v in (80,113):
            raised(*pad(u,v),10.6,10.6)
    a, b = pad(888,43)
    box(a,b,I-3,29,15,6,boot,1.4,bevel=1)
    box(a,b,I-3.4,25,11.4,1,shroud,.6)
    label(a,b,I-3.5,'MASTER\nCAUTION',4.8,caution)
    MASTER = a, b
    def rocker_(a, b, w_=8.6, h_=19, word=''):
        flat = w_ > h_
        box(a,b,I-1.6,w_+2,h_+2,3,shroud,1.2)
        rows = []
        for t,d in [(-1,5.4),(-.96,7),(-.5,6.4),(0,4.6),(.5,6.4),(.96,7),(1,5.4)]:
            if flat:
                rows.append([(a+t*w_/2,b+v*h_/2,I-d if q else I) for v,q in ((-1,0),(-1,1),(1,1),(1,0))])
            else:
                rows.append([(a+v*w_/2,b+t*h_/2,I-d if q else I) for v,q in ((-1,0),(-1,1),(1,1),(1,0))])
        solid(rows,key)
        for i in (-1,1):
            pts = [(-2,3.4),(2,3.4),(0,7.4)]
            plate([(a+i*q,b+p) if flat else (a+p,b+i*q) for p,q in pts],I-6.9,.4,white)
        if word:
            label(a,b,I-5,word,3,white)
    for u,v,word in [(596,78,''),(960,58,'DATA'),(1009,58,'SEL'),(1052,75,'')]:
        rocker_(*pad(u,v),word=word)
    rocker_(*pad(985,110),19,8.6)
    ROCKER = pad(596,78)
    label(*pad(596,50),I,'+',5.4,white)
    label(*pad(596,104),I,'-',5.4,white)
    label(*pad(985,93),I,'INTEN',3.8,white)
    label(*pad(988,46),I,'+',5.4,white)
    label(*pad(988,72),I,'-',5.4,white)
    tall(*pad(615,78),I,'STEER',3.6,4.4)
    tall(*pad(941,59),I,'PG',3.6,5)
    tall(*pad(1032,76),I,'DEPR',3.6,4.4)
    for v in (45,74):
        a, b = pad(941,v)
        i = -1 if v < 60 else 1
        plate([(a-1.6,b),(a+1.6,b),(a,b+i*3.4)],I-.3,.3,white)

# --- Head-up display ------------------------------------------------------------------------------------
# The glass leans toward the pilot, from (y 104, z 752) to (y -64, z 722).
def rail(t):
    return 104-168*t, 752-30*t
for s in (-1,1):
    # A dark side plate, the strut along the edge of the glass, which leans in toward its foot,
    # and the web with its slots between both.
    rows = []
    for t,x,near,far in [(-.12,92,26,58),(.1,91.4,18,44),(.45,89.4,12,24),(.8,87,8,12),(1.0,85.6,6,7)]:
        y, z = rail(t)
        rows.append([(s*(x-1.6),y,z-near),(s*(x+1.6),y,z-near),(s*(x+1.6),y,z+far),(s*(x-1.6),y,z+far)])
    solid(rows,shroud)
    rows = []
    for t,x,w,near in [(-.12,67,7.4,16),(.1,70.6,6.8,14),(.5,77,5.8,11),(1.0,84.6,4.4,8)]:
        y, z = rail(t)
        rows.append([(s*(x-w/2),y,z-near),(s*(x+w/2),y,z-near),(s*(x+w/2),y,z-near+7),(s*(x-w/2),y,z-near+7)])
    solid(rows,boot)
    # Lattice of the plate.
    for t0,t1 in [(.1,.32),(.32,.5),(.5,.68)]:
        (y,z),(b,c) = rail(t0), rail(t1)
        rod((s*93.4,y,z-14+t0*8),(s*91.4,b,c+20-t1*14),1.8,boot,8)
    for t0,t1 in [(-.12,.02),(.20,.29),(.45,.54),(.70,1.0)]:
        rows = []
        for t in (t0,t1):
            y, z = rail(t)
            rows.append([(s*(67+(t+.12)*15.6),y,z-7),(s*89,y,z-7),(s*89,y,z-5),(s*(67+(t+.12)*15.6),y,z-5)])
        solid(rows,shroud)
    y, z = rail(.99)
    box(s*85,y-1,z-9,7,9,20,boot,1.4,bevel=1)
    rod((s*85,y-9,z-2),(s*85,y-5,z-2),2.4,grey,10)
    box(s*96,118,724,16,22,60,hood,2,bevel=1.4)
y, z = rail(1.0)
box(0,y-3,z-6,170,3.6,12,boot,1,bevel=.8)
pane = []
for t,x in [(-.02,68),(1,83.6)]:
    y, z = rail(t)
    pane.append((x,y,z))
near = [(-pane[0][0],*pane[0][1:]),pane[0],pane[1],(-pane[1][0],*pane[1][1:])]
solid([near,[(x,y,z+3) for x,y,z in near]],glass)
box(0,116,752,180,14,60,shroud,3) # What the glass stands on.
# Camera that films the symbols.
rod((3,79,704),(3,79,742),13.4,black,36)
for i in range(6):
    lathe(3,79,[(13.2,711+i*5),(14.6,711.8+i*5),(14.6,713.8+i*5),(13.2,714.6+i*5)],boot,36)
lathe(3,79,[(8,706),(10,703),(13,701.4),(14.8,703),(14.8,710),(13,711)],boot,36)
box(3,80,701.6,17,18,4,camera,3,bevel=1)
box(3,99,712,18,16,24,black,2,bevel=1)

# --- Colour displays ---------------------------------------------------------------------------------------
STEP = 18.3
def display(x, name):
    y = 272 # Of the glass; the housing hangs a little lower.
    z = Z-9
    w, h, g = 166, 160, 126
    box(x,y+4,z+10,w-4,h-2,16,panel,3)
    opening = cut(x,y,g+7,g+7,5)
    collar(cut(x,y+4,w,h,4),opening,z,z+12,panel,boot,z+5)
    collar(cut(x,y,g+7.4,g+7.4,5),cut(x,y,g,g,4),z+2.4,z+8,boot,shroud,z+7)
    box(x,y,z+7,g+4,g+4,3,shroud,4)
    screen(name,x,y,z+5.6,g,g,crt)
    def cap_(a, b, w_, h_, word='', lit=True):
        box(a,b,z-1.4,w_+2,h_+2,4,shroud,1,bevel=.6)
        box(a,b,z-6.4,w_,h_,6,key,1.4,bevel=1.2)
        if lit:
            # A pale square rim around the centre of the key.
            for u,v,p,q in ((0,-1,w_-2.6,1),(0,1,w_-2.6,1),(-1,0,1,h_-2.6),(1,0,1,h_-2.6)):
                box(a+u*(w_/2-1.9),b+v*(h_/2-1.9),z-6.8,p,q,.8,white)
        if word:
            label(a,b,z-6.4,word,3.8,white)
    for i in range(-2,3):
        for s in (-1,1):
            u, v = x+i*STEP+(-2 if s > 0 else 0), y+(76 if s > 0 else -69.6)
            cap_(u,v,9.8,9.8)
            line(u,v-s*6.6,x+i*STEP,y+s*(64.6 if s < 0 else 65),z-.4,white,1)
            cap_(x+s*75.4,y+i*STEP+1.4,9.8,9.8)
            line(x+s*69.4,y+i*STEP+1.4,x+s*65,y+i*STEP-1,z-.4,white,1)
            if i < 2:
                box(u+STEP/2,v,z-3.4,2.4,9,4,boot,1,bevel=.8)
            if i > -2:
                box(x+s*75.4,y+(i-.5)*STEP+1.4,z-3.4,9,2.4,4,boot,1,bevel=.8)
    for s,t,word in [(-1,-1,'ADJ'),(1,-1,'DSP'),(-1,1,'CON'),(1,1,'BRT')]:
        a, b = x+s*75.4, y+(-60 if t < 0 else 63)
        cap_(a,b,10,20,'',False)
        label(a,b,z-6.4,word,3.6,white)
        label(a,b-6.6,z-6.4,'+',4.4,white)
        label(a,b+6.6,z-6.4,'-',4.4,white)
    cap_(x+58,y+76,20,9.4,'',False)
    label(x+58,y+76,z-6.4,'- SYM +',3.8,white)
    a, b = x-64, y+80
    disc(a,b,z-2,8.6,boot,3)
    rod((a,b,z-16),(a,b,z-2),7,key,30,7.4)
    line(a,b,a+4.4,b-4.4,z-16.3,white,1.2)
    label(x-51.4,y+75,z,'DAY\nNT\nOFF',3.2,white)
    for u,v in [(-60,-71),(60,-71),(-79,76),(79,76)]:
        phillips(x+u,y+v+2,z,2)
display(-237,'LEFT')
display(237,'RIGHT')

# --- Flight instruments ---------------------------------------------------------------------------------------
def round_board(x0, y0, x1, y1, z=PANEL-2, r=3, color=panel, screws=2.8, pale_=False):
    x, y, w, h = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    box(x,y,z,w,h,16,color,5,bevel=1.6)
    if screws:
        (edges if pale_ else heads)(x,y,z,w/2-r*1.9,h/2-r*1.9,screws)
    return z

# Dark boards behind each column.
box(-110,280,Z,92,164,8,panel,2,bevel=1)
box(108,280,Z,92,164,8,panel,2,bevel=1)

# Threat scope.
D = round_board(-151.2,199.8,-69.6,284.6)
x, y = -110.4, 243.4
lathe(x,y,[(35.4,D),(35.8,D-3),(37,D-4),(38.6,D-3),(39,D+2)],boot)
disc(x,y,D-.4,36,face,2)
screen('THREATS',x,y,D-.8,71,71,crt)
label(x+2,203.4,D,'IP-1310/ALR',4.2,white)
ribbed(-143,210,D,5.4,10)
for u in (-142,-80):
    plate([(u-1.5,274),(u+4,278),(u+1,280)],D-.3,.3,white)

# Airspeed.
KNOTS = table([(0,0),(100,45),(200,116),(300,187),(400,246),(500,315),(550,340)])
D = round_board(-149.6,287.2,-70.6,360)
x, y, r = -110, 323.4, 34.6
d = gauge(x,y,r,D,False)
scale_marks(x,y,d,r-.4,KNOTS,list(range(50,551,50)),list(range(60,551,10)),1.3,white,.17)
words(x,y,d+.2,r*.7,KNOTS,[(i*100,str(i)) for i in range(1,6)],10.4)
label(x,y+7,d+.2,'100 KNOTS',4.2,white)
box(x-1,y-16,d-.4,22,8.4,.8,shroud,.6)
screen('KNOTS',x-1,y-16,d-.6,21,7.6,crt)
plate([(x-2.4,y-25.4),(x+2.4,y-25.4),(x,y-21.6)],d-.4,.3,white)
first = len(faces)
plate([(x-1.7,y),(x+1.7,y),(x+1.7,y-r*.9),(x-1.7,y-r*.9)],d-2,.6,pale)
for i in range(5):
    q = y-r*(.16+i*.15)
    plate([(x-1.7,q),(x+1.7,q-2.4),(x+1.7,q-4.6),(x-1.7,q-2.2)],d-2.2,.3,boot)
moving.append(('Needle SPEED LIMIT',dial_frame(x,y,d-2),first,len(faces)))
needle('SPEED',x,y,d-3.6,r*.98,.26,4.4,white,.13)

# Countermeasures status.
D = round_board(-64.6,192,63.6,235.6,Z-4,screws=0)
heads(-.5,214,D,60,18,2.4)
for X,Y,w,name in [(780,230,47,'JAMMER'),(780,260,47,'MISSILES'),(893,230,53,'DECOYS')]:
    x, y = at(X,Y,-6)
    x = -23 if X == 780 else 30
    box(x,y,D-.6,w,11.4,2,shroud,.6)
    screen(name,x,y,D-.8,w-1,10.6,crt)
label(-23,199.8,D,'— JMR —',3.8,white)
label(-23,214.4,D,'— MWS —',3.8,white)
label(19,199.8,D,'CHAFF',3.8,white)
label(42,199.8,D,'FLARE',3.8,white)
label(30,215,D,'— RWR —',3.8,white)
tall(-59,214,D,'EW',4.6,8)
for v in (207,221):
    box(-51.6,v,D-3,8.4,8.4,4,boot,1)
    box(-51.6,v,D-5,7,7,4,dark_key if v < 210 else key,.8,bevel=.6)
    label(-51.6,v,D-5,'>',6,white)
for i,word in enumerate(('PRI','SEP','UNK')):
    a = 14+i*17
    box(a,224.6,D-3,11.8,9.6,4,boot,1)
    box(a,224.6,D-5,10,8,4,dark_key,.8,bevel=.6)
    label(a,224.6,D-5,word,3.8,white)
    if i < 2:
        box(a+8.5,224.6,D-3,1.8,9,4,boot,.6)
for a in (-34,-15):
    ribbed(a,229,D,4.4,10,14)
label(-46,229.4,D,'BRT',3.4,white)
label(-3,228.6,D,'AUD',3.4,white)
for a in (14,48):
    box(a,216,D-.4,3.6,3.6,1,shroud)

# Attitude: a heavy plate with a cut-corner opening, the ball deep inside it.
x, y = 0, 301
collar(cut(x,y,131,136,4),cut(x,y+2,112,117,20,20,24,24),Z-17,Z+6,panel,boot,Z-6)
box(x,y,Z-6,126,130,8,boot,20)
for a in (-1,1):
    for b in (239.4,363):
        phillips(a*59,b,Z-17,3.6,black)
BALL = 283
lathe(0,BALL,[(39.4,Z-6),(39.8,Z-10),(41.4,Z-12.4),(44,Z-12.6),(50,Z-9),(53,Z-8.6),(54,Z-6)],panel,72)
screen('ATTITUDE',0,BALL,Z-8,80,80,crt)
for a in list(range(100,261,10)):
    u, v = way(a)
    big = (a-180)%30 == 0
    line(u*45,BALL+v*45,u*(52 if big else 49.4),BALL+v*(52 if big else 49.4),Z-11.6+(0 if big else .6),white,1.3 if big else .9)
for s in (-1,1):
    for v in (-19,0,19):
        line(s*46,BALL+v,s*53,BALL+v,Z-11,white,1.2)
    plate([(s*54.4,BALL+12),(s*54.4,BALL+18),(s*49.6,BALL+15)],Z-11.4,.5,white)
plate([(-3,BALL+54),(3,BALL+54),(0,BALL+47)],Z-11.4,.5,white)
plate([(36,342),(36,349),(41,346)],Z-6.6,.4,white)
# Slip and turn in their window.
box(0,349,Z-9,38,15.4,4,black,2,bevel=1.2)
box(0,349,Z-9.4,34,12.4,1,shroud,1)
for u in (-11.4,0,11.4):
    box(u,353,Z-9.8,8 if u else 5,3,.6,pale)
box(0,346,Z-9.8,1.2,7,.6,pale)
first = len(faces)
disc(0,346.4,Z-10.6,3.3,white,1)
moving.append(('Needle SLIP',dial_frame(0,270,Z-10.6),first,len(faces)))
first = len(faces)
rod((0,322,Z-14.4),(0,246,Z-14.4),.7,bars,8)
moving.append(('Needle STEER',dial_frame(0,359,Z-14.4),first,len(faces)))
first = len(faces)
rod((-38,BALL,Z-13.6),(38,BALL,Z-13.6),.7,bars,8)
moving.append(('Needle GLIDE',dial_frame(-90,BALL,Z-13.6),first,len(faces)))
x, y = 49.4, 352
disc(x,y,Z-19,10.6,boot,3)
rod((x,y,Z-45),(x,y,Z-18),8.6,key,30,9)
for i in range(16):
    a = tau*i/16
    box(x+8.8*cos(a),y+8.8*sin(a),Z-44,1.8,1.6,25,grey,angle=a)
line(x+3,y+4,x-3.4,y-4.6,Z-45.4,boot,1.3)
plate([(x-6,y-3.4),(x-1.6,y-6.4),(x-5.2,y-7.6)],Z-45.5,.4,boot)

# Course: the same plate, wider than tall, with the keys of the navigation under it.
x, y = 0, 449.6
collar(cut(x,420.6,133,93,3),cut(x,418.6,121,80,9,9,26,26),Z-15,Z+6,panel,boot,Z-6)
box(x,420,Z-6,128,86,8,boot,3)
box(x,499,Z-15,133,64,20,panel,3,bevel=1.4)
for a in (-1,1):
    for b in (380,461):
        phillips(a*60.6,b,Z-15,3.3,black)
CARD = 419.4
lathe(0,CARD,[(42,Z-6),(42.4,Z-9.4),(43.4,Z-10),(45,Z-9),(46,Z-6)],black,72)
disc(0,CARD,Z-6.6,42.4,face,1)
screen('COURSE',0,CARD,Z-7.2,84,84,crt)
for s,name,word in [(-1,'MILES','MILES'),(1,'TRACK','COURSE')]:
    box(s*46.6,386.6,Z-8,20,9.6,2,shroud,1)
    screen(name,s*46.6,386.6,Z-8.2,18.6,8.4,crt)
    label(s*46.6,394.4,Z-7,word,4,white)
for a in (45,90,135,225,270,315):
    u, v = way(a)
    line(u*44,CARD+v*44,u*49,CARD+v*49,Z-10.4,white,1)
for s,word in [(-1,'HEADING\nSET'),(1,'COURSE\nSET')]:
    a, b = s*49, 474
    disc(a,b,Z-17,10.6,boot,3)
    rod((a,b,Z-46),(a,b,Z-16),8.4,boot,32,8.8)
    for i in range(24):
        q = tau*i/24
        box(a+8.6*cos(q),b+8.6*sin(q),Z-45,1.2,1.3,28,black,angle=q)
    label(a,b,Z-46.2,word,3.4,white)
D = Z-15
def nav_key(x, y, word, lit=False):
    box(x,y,D-1.4,18.6,16,4,shroud,1)
    box(x,y,D-5,17,14.4,5,dark_key,1,bevel=.8)
    label(x,y-(2.6 if lit else 0),D-5,word,4.2,lamp({'STR PT':'STEERPT'}.get(word,word),GREEN) if lit else white)
    if lit:
        ink = next(i for i,m in enumerate(palette) if m.name == 'Lamp '+{'STR PT':'STEERPT'}.get(word,word))
        label(x,y+3.4,D-5,'△',6.4,ink)
nav_key(-37,492,'HARS')
nav_key(9,492,'EGI',True)
nav_key(29,492,'TISL')
nav_key(-28,512,'STR PT',True)
nav_key(-8,512,'ANCHR')
nav_key(12,512,'TCN')
nav_key(32,512,'ILS')
label(-14,483.6,D,'PTR',3.4,white)
tall(-22.6,492,D,'ABLE',3,3.8)
tall(-3.6,492,D,'STOW',3,3.8)
bat(-13,493,D,0,side=.8,long=14)
tall(44.8,506,D,'HOMING',3,4)
for v,word in [(499,'UHF'),(516,'FM')]:
    disc(54,v,D-2,7,boot,3)
    rod((54,v,D-9),(54,v,D-2),5.4,black,24,5.8)
    label(54,v,D-9,word,3.6,engraved)
for a in (-60,60):
    phillips(a,524,D,2.6,black)

# Vertical speed.
def climb(v):
    a = abs(v)
    turn = a*44 if a < 1 else 44+(a-1)*40 if a < 2 else 84+(a-2)*23 if a < 4 else 130+(a-4)*20
    return 270+turn*(1 if v >= 0 else -1)
D = round_board(66,200,149.6,282)
x, y, r = 107, 240.4, 35.4
d = gauge(x,y,r,D,False)
scale_marks(x,y,d,r-.4,climb,[-6,-4,-2,-1,0,1,2,4,6],[i/10*s for i in range(1,10) for s in (-1,1)]+[i/2*s for i in range(3,12) for s in (-1,1)],1.2,white,.17)
words(x,y,d+.2,r*.68,climb,[(0,'0'),(1,'1'),(-1,'1'),(2,'2'),(-2,'2'),(4,'4'),(-4,'4')],10)
label(x+r*.66,y,d+.2,'6',10,white)
border([(x+r*.84,y-6),(x+r*.92,y-6),(x+r*.92,y+6),(x+r*.84,y+6)],d-.3,white,.9,False)
line(x+r*.92,y,x+r*.99,y,d-.3,white,.9)
for a,word in [(.5,'.5'),(-.5,'.5')]:
    u, v = way(climb(a))
    label(x+u*r*.7,y+v*r*.7,d+.2,word,4.8,white)
label(x+2,y-12,d+.2,'CLIMB',5.4,white)
label(x+2,y-7.4,d+.2,'X1000 FT PER MIN',2.8,white)
label(x-19,y-5.6,d+.2,'UP',3.6,white)
label(x-17,y+5.8,d+.2,'DOWN',3.6,white)
needle('CLIMB',x,y,d-3.4,r*.98,.4,4,white,.13)

# Altimeter.
D = round_board(66,284.6,149.6,360.4)
x, y, r = 107, 321.6, 34.8
d = gauge(x,y,r,D,False)
scale_marks(x,y,d,r-.4,lambda v: v*36,range(10),[i/5 for i in range(50)],1.3,white,.15)
words(x,y,d+.2,r*.74,lambda v: v*36,[(i,str(i)) for i in range(10)],8.6)
label(x+8.6,y-13,d+.2,'ALT',5.4,white)
box(x-7,y-2.4,d-.5,43,10.6,.9,shroud,.6)
border([(x-28,y-7.4),(x+14,y-7.4),(x+14,y+2.6),(x-28,y+2.6)],d-.6,white,.6)
screen('HEIGHT',x-7,y-2.4,d-.8,41,9.6,crt)
label(x-14,y+6,d+.2,'1000 FT    100 FT',2.4,white)
box(x+15,y+11,d-.4,15.6,6.4,.8,shroud,.4)
screen('BARO',x+15,y+11,d-.6,14.8,5.8,crt)
needle('ALTITUDE',x,y,d-3.4,r*.97,.26,4.4,white,.13)
ribbed(74.6,352.4,D,5.6,14)
ribbed(134,352.4,D,4.4,18)
label(123,354.6,D,'ELECT',3.8,white)
tall(143.6,341,D,'PNEU',3.8,4.6)
plate([(140,356),(144.4,351.6),(145,356.4)],D-.3,.3,white)

# --- Standby group: horizon, radio repeater, clock and angle of attack ---------------------------------------
box(-129.6,439,Z-1,121,151,12,panel,2.4,bevel=1.2)
heads(-129.6,439,Z-1,56,71.4,2.4)
D = round_board(-187.6,378.4,-132,440.4,Z-5,r=2.6,screws=2.4)
x, y = -160.6, 407
lathe(x,y,[(20.4,D+2),(20.6,D-6),(21.6,D-7.6),(24,D-7),(26,D-4),(26.6,D+2)],black,56)
disc(x,y,D+.4,21,shroud,1)
screen('STANDBY',x,y,D-.2,41,41,crt)
box(x,379.4,D-3,11,4,4,boot,1)
arc(x+18,y+27,D-.4,9.4,3,-70,60,panel)
x, y = -140, 432
rod((x,y,D-30),(x,y,D),6.4,boot,26,6.8)
for i in range(18):
    a = tau*i/18
    box(x+6.6*cos(a),y+6.6*sin(a),D-29,1.2,1.2,20,black,angle=a)
label(x,y,D-30.2,'PULL\nTO\nCAGE',2.6,white)
D = round_board(-127,378.2,-69.4,437,Z-5,r=2.9,color=maroon,screws=2.8)
box(-98,404,D-1.6,36,11.4,3,boot,1.4,bevel=.8)
screen('RADIO',-98,404,D-1.8,33,9,crt)
label(-98,415.6,D,'UHF',4.6,white)
D = round_board(-189,449.4,-133.2,507.6,Z-5,color=maroon,screws=0)
x, y, r = -161, 476, 23.6
for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    phillips(x+a*23,y+b*22,D,2.2)
d = gauge(x,y,r,D+3,False)
words(x,y,d+.2,r*.85,lambda v: v*6,[(v,str(v)) for v in range(5,61,5)],3.2)
screen('CLOCK',x,y,d-.4,r*1.42,r*1.42,crt)
for s,word in [(-1,'SEL'),(1,'CTRL')]:
    ribbed(x+s*16,y+27.6,D,3.4,14,10)
    label(x+s*(25 if s < 0 else 7),y+28,D,word,3.6,white)
D = round_board(-128,449.4,-70.4,509,Z-5,r=2.9,screws=2.6)
ALPHA = lambda v: 270-v*9
x, y, r = -99, 478.6, 22.6
d = gauge(x,y,r,D+3,False)
scale_marks(x,y,d,r-.2,ALPHA,range(0,31,10),range(0,31),1.1,white,.2)
words(x,y,d+.2,r*.68,ALPHA,[(v,str(v)) for v in (0,10,20,30)],6.4)
arc(x,y,d-.4,r-.4,3,ALPHA(18.4),ALPHA(21),white)
for v in (15.4,22.6):
    u, w = way(ALPHA(v))
    label(x+u*r*.88,y+w*r*.88,d-.2,'◆',4.4,white)
box(x-r-5.4,y+1,D-3,4,9,4,boot,1,bevel=.6)
needle('ALPHA',x,y,d-2.6,r*.96,.36,3,white,.17)

# --- Armament panel ------------------------------------------------------------------------------------------------
x, y = -242, 443
box(x,y,Z-3,92,158,14,panel,3,bevel=1.4)
heads(x,y,Z-3,41.6,74,2.6)
for a in (-1,1):
    phillips(x+a*41.6,y-46,Z-3,2.4)
    phillips(x+a*41.6,y+56,Z-3,2.4)
D = Z-3
def post_switch(x, y, name=None, up=1, r=4.6):
    """White bat in a large steel nut."""
    disc(x,y,D-1,8.4,boot)
    rod((x,y,D-5),(x,y,D),6.4,grey,6,7)
    rod((x,y,D-7.4),(x,y,D-5),4.6,boot,18,5.4)
    first = len(faces)
    d = 0 if name else -6.4*up
    rod((x,y+d*.7,D-17),(x,y,D-5),2.6,grey,12,2.4)
    rod((x,y+d*1.3,D-27),(x,y+d*.7,D-17),r,pale,20,3)
    rod((x,y+d*1.36,D-28.4),(x,y+d*1.3,D-27),r*.72,pale,20,r)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,D-5),first,len(faces)))
for x,y,name,top,low,right in [(-266,387,'MASTER','MASTER\nARM','TRAIN','SAFE'),(-234,387,'GUN','GUN PAC\nARM','GUNARM','SAFE'),
        (-266,424,'LASER','LASER\nARM','TRAIN','SAFE'),(-228,424,'TGP','TGP\nON','OFF','')]:
    label(x,y-14.4,D,top,4.4,white)
    label(x,y+13,D,low,4.4,white)
    if right:
        label(x+14.6,y+2,D,right,4.4,white)
    post_switch(x,y,name)
def small_toggle(x, y, up):
    disc(x,y,D-1,4.8,boot,2)
    rod((x,y,D-3.4),(x,y,D),3.6,grey,6,4)
    rod((x,y-3.4*up,D-14),(x,y,D-3),1.6,alloy,10,1.3)
    rod((x,y-3.6*up,D-15.6),(x,y-3.4*up,D-14),1.8,alloy,10,1.6)
label(-274,447,D,'ALT SCE',4.2,white)
label(-261.6,457,D,'BARO\nDELTA\nRADAR',3.4,white)
small_toggle(-275,457,.2)
label(-226,447,D,'HUD MODE',4.2,white)
for x,a,b in [(-240,'DAY','NIGHT'),(-212,'NORM','STBY')]:
    label(x,451,D,a,3.4,white)
    label(x,465.4,D,b,3.4,white)
    small_toggle(x,458.4,1)
for x,name in [(-265,'CICU'),(-240,'JTRS'),(-216,None)]:
    label(x,476.4,D,(name or 'IFFCC')+'\nON',4.2,white)
    label(x,502,D,'OFF',4.2,white)
    post_switch(x,490,name)
label(-202,492,D,'TEST',4,white)
box(-263,530,Z-3,48,17,12,panel,2,bevel=1.2)
label(-263,525.6,Z-3,'HARS FAST ERECT',3.8,white)
ring(-263,543,Z-6,8,2,alloy,5,30)
box(-263,541,Z-2,30,24,8,panel,4)
disc(-263,543,Z-10,5.8,boot,10)

# --- Landing gear, lights and flaps -------------------------------------------------------------------------------------
pts = [(-296,361),(-330,361),(-346,350),(-362,350),(-374,392),(-388,452),(-388,548),(-296,548)]
plate(rounded(pts,4),Z-2,12,panel)
D = Z-2
for a,b in [(-301,368),(-340,366),(-380,468),(-301,540),(-380,540),(-372,410)]:
    phillips(a,b,D,2.6)
label(-355,362,D,'ANTI-\nSKID',4,white)
switch(-354,377,D,1,long=14)
label(-355,390,D,'OFF',3.8,white)
label(-326,366.6,D,'LIGHTS\nLAND',4,white)
label(-326,392,D,'TAXI',4,white)
tall(-307,378,D,'OFF',3.6,4.4)
disc(-326,379,D-1.4,8,boot,3)
rod((-326,379,D-15),(-326,379,D),3.4,grey,14)
box(-326,379,D-22,27,11,8,alloy,5.4,bevel=1.6)
for i in (-1,0,1):
    rod((-326+i*7.8,379,D-24.6),(-326+i*7.8,379,D-21),3.4,pale,18,3.8)
# Lights of the three legs in their black plate.
box(-361,420,D-3,33,34,6,boot,2,bevel=1)
gear_lock = paint('Gear locked','2f7d3c')
for a,b,word in [(-361,410,'N\nSAFE'),(-369.6,427,'L\nSAFE'),(-352.4,427,'R\nSAFE')]:
    box(a,b,D-5,14.6,14,3,shroud,1,bevel=.6)
    label(a,b,D-5,word,4,gear_lock)
plate([(-337,404),(-300,404),(-300,421),(-305,421),(-305,440),(-332,440),(-332,421),(-337,421)],D-.8,1,yellow)
for i in range(7):
    q = -338+i*7.4
    pts = [(q,440),(q+3.8,440),(q+3.8+17,404),(q+17,404)]
    pts = [(max(-332,min(-305,a)) if b > 421 else a,b) for a,b in pts]
    plate([(max(-337,min(-300,a)),b) for a,b in pts],D-1,.4,boot)
box(-318.6,412,D-1.6,29,12,1.4,panel,1)
label(-318.6,412,D-1.6,'DOWNLOCK\nOVERRIDE',3.8,white)
disc(-318.6,429,D-3,8,boot,3)
rod((-318.6,429,D-20),(-318.6,429,D-2),4.6,red,24,5)
rod((-318.6,429,D-22),(-318.6,429,D-20),3.6,red,24,4.6)
FLAP = lambda v: 90+v*3
x, y, r = -360, 465, 18.6
d = gauge(x,y,r,D,False)
scale_marks(x,y,d,r-.2,FLAP,range(0,31,10),range(0,31,5),1,white,.2)
words(x,y,d+.2,r*.62,FLAP,[(v,str(v)) for v in (0,10,20,30)],4.4)
label(x,y-9.6,d+.2,'FLAPS',4.2,white)
label(x,y-5.6,d+.2,'DEGREES',2.6,white)
needle('FLAPS',x,y,d-2.4,r*.92,.3,2.4)
box(-311,474,D-.4,11,66,2,shroud,2)
label(-327,488,D,'LDG GEAR\nDOWN',3.6,white)
first = len(faces)
rows = []
for z,w,t in [(D-2,4.4,9),(D-26,4,8),(D-52,3.6,7),(D-60,3.4,9)]:
    rows.append([(-311+u*w,460+v*t,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
solid(rows,grey)
for i in range(9):
    a = (i-4)*2.4
    k = (1-(abs(a)/14)**2.4)
    rod((-311+a-1.3,460,D-66),(-311+a+1.3,460,D-66),13*k**.5,lamp('GEAR UNSAFE','8d8a83') if not i else len(palette)-1,28)
moving.append(('Handle GEAR',dial_frame(-311,460,D-2),first,len(faces)))
border([(-374,496),(-350,496),(-350,509),(-374,509)],D-.3,white,.8)
label(-362,502.6,D,'TEMS\nDATA',4.2,white)
disc(-362,524,D-6,7,boot,7)
rod((-362,524,D-8),(-362,524,D-5),5,black,20)
# Clip and plate beside the left display.
rod((-346,300,Z-14),(-346,300,Z+2),8.6,boot,24)
rod((-346,300,Z-19),(-346,300,Z-14),6.6,alloy,6,7)
rows = []
for a,b,k in [(-338,268,3),(-343,276,7),(-347,288,8)]:
    rows.append([(a-k,b,Z-16),(a+k,b,Z-16),(a+k,b,Z-6),(a-k,b,Z-6)])
solid(rows,boot)
box(-345,327,Z-1,33,31,4,black,3,bevel=1)
label(-345,321,Z-1,'RADIO\nCALL',4.8,white)
label(-345,334,Z-1,'90171',6.6,white)

# --- Engine instruments ---------------------------------------------------------------------------------------------------
box(177.4,440.6,Z-2,218,154,14,panel,2.6,bevel=1.4)
D = Z-2
R = 21.4
ITT = table([(0,108),(100,122),(200,149),(300,177),(400,201),(500,229),(600,255),(700,279),(800,301),(900,323),(1000,360),(1100,386)])
CORE = table([(0,0),(10,23),(20,47),(30,74),(40,98),(50,124),(60,155),(70,188),(80,220),(90,249),(100,282),(110,310)])
FAN = table([(0,48),(25,86),(50,128),(75,167),(80,207),(85,248),(90,281),(95,319),(100,360),(105,374)])
FLOW = table([(0,147),(5,179),(10,215),(15,247),(20,276),(25,304),(30,330),(35,362),(40,390),(45,420),(50,444)])
OIL = table([(0,128),(20,180),(40,238),(60,303),(80,355),(100,400)])
APU = table([(0,88),(20,129),(40,176),(60,222),(80,254),(100,287),(120,325)])
HOT = table([(0,88),(100,129),(200,160),(300,185),(400,213),(500,235),(600,256),(700,275),(800,292),(900,307),(1000,331)])
def engine(name, x, y, f, majors, minors, words_, titles, arcs, fine=None):
    d = gauge(x,y,R,D,False)
    if arcs:
        # The coloured band lies on the bezel, all around but where the colours change.
        for a,b,color in arcs:
            steps = max(3,int((b-a)/6))
            circle = [way(a+(b-a)*i/steps) for i in range(steps+1)]
            for (r0,z0),(r1,z1) in [((R+1.4,D-13.8),(R+3.6,D-13.6)),((R+3.6,D-13.6),(R+4.7,D-11))]:
                start = len(verts)
                for u,v in circle:
                    verts.extend([(x+u*r0,y+v*r0,z0),(x+u*r1,y+v*r1,z1)])
                for i in range(steps):
                    q = start+2*i
                    face_ids((q,q+2,q+3,q+1),color,True)
    scale_marks(x,y,d,R-.2,f,majors,minors,1,white,.18)
    words(x,y,d+.2,R*.68,f,words_,4.9)
    for dx,dy,word,size in titles:
        label(x+dx,y+dy,d+.2,word,size,white)
    if fine:
        a, b, turn, count = x+fine[0], y+fine[1], fine[2], 10
        disc(a,b,d-.2,6.2,face,.4)
        for i in range(count):
            u, v = way(turn+i*36)
            line(a+u*5,b+v*5,a+u*6.2,b+v*6.2,d-.5,white,.6)
        needle(name+' FINE',a,b,d-1.4,6,.3,1.9,white,0)
    needle(name,x,y,d-2.8,R*.97,.12,4,white,.2)
    lampshade(x+R*.80+2,y-R*.80-2,D,2.2)
    phillips(x-R*.82-4,y-R*.82-4,D,2)
tens = lambda values, by=1: [(v,str(v//by)) for v in values]
G, A, V = arc_green, arc_amber, arc_red
for i,side in enumerate('LR'):
    engine('ITT '+side,97+i*51.2,390,ITT,range(0,1101,100),range(0,1101,20),[(v*100,str(v)) for v in (1,2,3,4,5,6,7,9,10)],
        [(-1,-8.4,'TEMP',3.6),(-1,-4.8,'°CX100',2.8)],[(150,310,G)],(11,-1,0))
    engine('FAN '+side,200+i*51.4,390,FAN,[0,25,50,75,80,85,90,95,100],[v for v in range(5,75,5)]+list(range(76,105)),tens((25,50,75,80,85,90,95,100)),
        [(0,-7,'FAN',5.4),(2,5.4,'PERCENT\nRPM',2.9)],[(90,346,G),(346,370,A)])
    engine('CORE '+side,97+i*51.2,440.4,CORE,range(0,111,10),range(0,111,2),tens(range(0,101,10)),
        [(6,4.6,'PERCENT\nRPM',2.9)],[(140,262,G),(262,284,A)],(-7.6,-7.6,0))
    engine('FLOW '+side,200+i*51.4,440.4,FLOW,range(0,51,5),range(0,51),tens(range(0,51,5)),
        [(0,-6.4,'FUEL\nFLOW',3.6),(0,6.4,'PPH X 100',2.9)],[(50,400,G)])
    engine('OIL '+side,97+i*51.2,490.8,OIL,range(0,101,20),range(0,101,5),tens(range(0,81,20)),
        [(5,-7,'PSI',4),(0,6.8,'OIL PRESS',3.2)],[(204,232,V),(232,278,A),(278,390,G)])
engine('APU RPM',200,490.8,APU,range(0,121,20),range(0,121,5),tens(range(20,121,20)),
    [(8,-4,'APU',3.4),(1,7.4,'% RPM',3.2)],[])
engine('APU TEMP',251.4,490.8,HOT,range(0,1001,100),range(0,1001,50),[(v*100,str(v)) for v in (1,2,3,4,5,6,7,8,10)],
    [(-2,-9,'APU',3.4),(9,-4,'EGT',3.4),(0,7,'°C X 100',2.9)],[(130,266,G),(266,286,A)])
for pts in [[(74,366),(70.6,366),(70.6,514),(80,514)],[(173.8,366),(173.8,514.6)],[(168,514.6),(179.6,514.6)],[(173.8,465.4),(279.6,465.4)],
        [(276,366),(283,366),(283,513),(274,513)]]:
    border(pts,D-.3,white,1,False)

# --- Hydraulics, fuel and its selector ---------------------------------------------------------------------------------------
x, y = 341, 453
box(x,y,Z-4,107,192,16,panel,3,bevel=1.6)
heads(x,y,Z-4,47.6,89.6,2.8)
D = Z-4
for u,v in [(296,394),(386,394),(297,473),(386,473)]:
    phillips(u,v,D,2.4)
PSI = lambda v: 215+v*.0725
for a,side in [(324,'L'),(358,'R')]:
    d = gauge(a,379,12.4,D+2,False)
    scale_marks(a,379,d,12.2,PSI,range(0,4001,1000),range(0,4001,500),.8,white,.24)
    words(a,379,d+.2,7.4,PSI,[(v*1000,str(v)) for v in (0,2,4)],3)
    label(a,373.4,d+.2,'HYD',2.6,white)
    label(a,385.4,d+.2,'X1000',2.2,white)
    needle('HYD '+side,a,379,d-2,11.6,.25,2.2)
for s,word in [(-1,'HYD\nSYS\nL'),(1,'HYD\nSYS\nR')]:
    label(341+s*41,380,D,word,4,white)
label(341,362.4,D,'HYD',4.6,white)
border([(301,369),(323,362.4),(334,362.4)],D-.3,white,1,False)
border([(381,369),(359,362.4),(348,362.4)],D-.3,white,1,False)
border([(301,391),(301,395.6),(381,395.6),(381,391)],D-.3,white,1,False)
x, y, r = 341, 433, 34.4
d = gauge(x,y,r,D,False)
for s in (-1,1):
    f = lambda v: 180-s*v*30
    scale_marks(x,y,d,r-.3,f,range(0,7),[i/5 for i in range(31)],1.3,white,.18)
    words(x,y,d+.2,r*.7,f,[(i,str(i)) for i in range(1,6)],7.6)
    label(x+s*17,y-7,d+.2,'R' if s > 0 else 'L',6,white)
label(x,y-r*.72,d+.2,'6',8,white)
label(x,y+r*.72,d+.2,'0',8,white)
label(x,y-18.6,d+.2,'TOTAL LBS',3.8,white)
label(x,y+8,d+.2,'FUEL',6.2,white)
label(x,y+13,d+.2,'LBS X1000',3.6,white)
box(x,y-12.4,d-.4,24,7.6,.8,shroud,.6)
screen('TOTAL',x,y-12.4,d-.6,23,7,crt)
needle('FUEL L',x,y,d-2.2,r*.98,.16,4.6,white,0)
needle('FUEL R',x,y,d-3.2,r*.98,.16,4.6,white,.15)
label(326,479.6,D,'FUEL DISPLAY SEL\nMAIN',4.2,white)
border([(301,490),(301,479.6),(305,479.6)],D-.3,white,.9,False)
border([(350,490),(350,479.6),(346,479.6)],D-.3,white,.9,False)
for u,v,word in [(306,492,'INT'),(347,492,'WING'),(353,507,'EXT\nWING'),(350,526,'EXT\nCTR')]:
    label(u,v,D,word,4.2,white)
x, y = 327, 512
for a in (-50,-4,38,82,126):
    u, v = way(a)
    line(x+u*18.6,y+v*18.6,x+u*22,y+v*22,D-.3,white,1)
disc(x,y,D-2,18,boot,3)
rod((x,y,D-9),(x,y,D-2),15.4,olive,40,16.8)
rows = []
turn = radians(-50)
c, s = sin(turn), -cos(turn)
for q,w,z in [(-15,5,D-15),(-13,6.4,D-22),(9,5.4,D-22),(16.6,2.2,D-19)]:
    rows.append([(x+c*q-s*w,y+s*q+c*w,D-8),(x+c*q+s*w,y+s*q-c*w,D-8),(x+c*q+s*w*.8,y+s*q-c*w*.8,z),(x+c*q-s*w*.8,y+s*q+c*w*.8,z)])
solid(rows,olive)
line(x-c*6,y-s*6,x+c*13,y+s*13,D-22.2,white,1.3)
label(375,490,D,'TEST\nIND',4.2,white)
ring(374,505,D-3,8,2,alloy,4,30)
disc(374,505,D-8,5.6,boot,8)
# Reading lamp on its joint beside the right display.
rod((345,306,Z-14),(345,306,Z+3),8,alloy,6)
rod((345,306,Z-18),(345,306,Z-14),5.6,grey,18)
rod((358,284,Z-16),(358,284,Z+3),8.6,boot,24)
rod((358,284,Z-22),(358,284,Z-16),10.4,black,24)
a, b = Vector((356,287,Z-26)), Vector((337,322,Z-30))
q = lambda t: tuple(a.lerp(b,t))
rod(q(-.1),q(.36),7,black,24)
rod(q(.36),q(.5),6,boot,24)
rod(q(.5),q(.58),6.8,band,24)
rod(q(.58),q(1),8.4,black,28)
rod(q(1),q(1.03),7.4,boot,28)

# --- Pedestal: it comes toward the pilot as it goes down ------------------------------------------------------------------------
TILT, TOP, FAR = radians(-24), 534, 746
with leaned(TOP,FAR,TILT):
    P = FAR
    box(0,TOP+116,P+6,206,250,60,frame,6,bevel=3)
    box(0,TOP+62,P,136,112,14,panel,2.4,bevel=1.4)
    for a in (-1,1):
        for b in (TOP+12,TOP+46,TOP+80,TOP+112):
            quarter(a*62.6,b,P,3)
    label(-32,TOP+10,P,'MODE',4.4,white)
    border([(-46,TOP+16),(-46,TOP+10),(-41,TOP+10)],P-.3,white,.8,False)
    label(11,TOP+10,P,'SLANT RNG — ALT',4.4,white)
    label(4,TOP+16,P,'MILES',3.4,white)
    label(39,TOP+10,P,'ABV',4.4,white)
    label(55,TOP+10,P,'TGT',4.4,white)
    for u,v,word in [(-20,20,'CAGE'),(-17,27,'DIVE'),(-17,36,'LVL\nNAR'),(-21,46,'LVL\nWIDE'),(-33,16,'OFF'),(7,21,'OVER 10'),(7,45,'UNDER 5'),(20,33,'10\n1\n5')]:
        label(u,TOP+v,P,word,3.2,white)
    x, y = -36, TOP+31
    disc(x,y,P-2,13,boot,3)
    rod((x,y,P-9),(x,y,P-2),10.6,key,32,11.6)
    box(x,y,P-19,8,23,11,key,2.4,angle=.05,bevel=1.8)
    line(x,y+2,x+.6,y-10,P-19.3,boot,1.2)
    switch(7,TOP+33,P,-.8,long=20)
    box(42,TOP+27,P-3,33,17,5,boot,2,bevel=1)
    for i in range(2):
        rod((34+i*14-4.4,TOP+27,P+2),(34+i*14+4.4,TOP+27,P+2),8.4,black,32)
        label(34+i*14,TOP+27,P-6.4,'0',7,white)
    label(57,TOP+43,P,'FT X\n1000',3.6,white)
    for i,word in enumerate(('TRK','ENTER','','BITE')):
        a = -36+i*22+(4 if i > 1 else 0)
        box(a,TOP+58,P-3,16,15,5,boot,1)
        box(a,TOP+58,P-6,14,13,5,dark_key,1,bevel=.8)
        if word:
            label(a,TOP+48.4,P,word,3.2,white)
    tall(-60,TOP+58,P,'TISL',4.6,6)
    label(-12,TOP+73,P,'CODE SELECT',4.4,white)
    box(-14,TOP+84,P-3,48,16,5,boot,2,bevel=1)
    for i in range(4):
        rod((-31+i*11.4-3.8,TOP+84,P+2),(-31+i*11.4+3.8,TOP+84,P+2),8,black,32)
        label(-31+i*11.4,TOP+84,P-6,'0171'[i],7,white)
    label(41,TOP+76,P,'TISL',4,white)
    label(41,TOP+104,P,'AUX',4,white)
    label(54,TOP+90,P,'BOTH',3.6,white)
    switch(41,TOP+90,P,1,long=20)
    # Emergency gear and pedal handles on their brackets.
    for s,word in [(-1,'AUX LG EXT'),(1,'PEDAL ADJ')]:
        box(s*84,TOP+58,P-4,24,120,12,frame,3,bevel=1.6)
        rows = []
        for y,z,w in [(TOP+4,P-10,8.4),(TOP+10,P-26,8.6),(TOP+78,P-26,8),(TOP+100,P-18,7),(TOP+108,P-6,6)]:
            rows.append([(s*84-w,y,z),(s*84+w,y,z),(s*84+w*.9,y,z+16),(s*84-w*.9,y,z+16)])
        solid(rows,frame)
        box(s*84,TOP+46,P-26.6,12.4,64,2,black,1.4,bevel=.6)
        tall(s*84,TOP+46,P-26.6,word.replace(' ',' '),5,6)
        rod((s*84,TOP+88,P-28),(s*84,TOP+88,P-18),4.4,alloy,16)
        for v in (TOP+22,TOP+112):
            phillips(s*(84 if v > TOP+100 else 71),v,P-4,3,alloy)
    # Breakers.
    box(0,TOP+176,P,136,112,14,panel,2.4,bevel=1.4)
    for j,row in enumerate([['AILERON\nL','DISC\nR','SPS','RUDDER','ELEV\nL','DISC\nR'],['AILERON\nL','TAB\nR','EMER\nFLAP','EMER\nTRIM','LG','ENG\nSTART'],['AIL\nDISC','GS','FLAP','MASTER\nCAUT','AN/APR','BATT'],['EXT\nSTORES','ALT','STBY','INV','GEN','AUX']]):
        for i,word in enumerate(row):
            a, b = -54+i*21.6, TOP+136+j*25
            rod((a,b,P-3),(a,b,P),5.6,alloy,20,6.2)
            rod((a,b,P-8),(a,b,P-3),4,black,18,4.4)
            label(a,b,P-8.1,'7½' if (i+j)%3 else '5',3.8,white)
            label(a,b-10.4,P,word,2.9,white)

print('# keypad rocker',ROCKER,'caution',MASTER)
build('Warthog instruments', 'models/interior/warthog_front.glb', 'Warthog', (-.512,-.88), lit=True)

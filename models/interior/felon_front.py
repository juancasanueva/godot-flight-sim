"""Su-57 front: the panoramic display in its frame of keys, the display with green keys above it, the
teal ears and quarter panels at both sides, the wide head-up display and the pedestal.

Run from repo root in Blender. Coordinates are those of front_kit.py. The panel leans back with the
display; places on it were solved from the user's picture, in mm from the middle of the glass.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth, skin, tube, dome, seated

front_kit.PRINTED = True

for coat,rgb in [(frame,'506b6f'),(rim,'4a4f51'),(screw,'8c9290'),(panel,'2e3032'),(hood,'2b2d2f'),(boot,'1f2122'),(black,'232527'),(face,'111213'),
        (key,'35383a'),(alloy,'c0c1bb'),(caution,'8a6a22'),(red,'a3201f'),(yellow,'cf961f'),(white,'e6e9e4'),(ivory,'c9cdcc')]:
    recolor(coat,rgb)
enamel = paint('Cockpit enamel', '506b6f', .10, .10, .5)
plate_ = paint('Side panels', '557277', .10, .10, .48)
steel = paint('Phosphate', '868c8b', .11, .5, .4)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
worn = paint('Machined edges', 'b4b6b0', .10, .5, .4)
brass = paint('Brass', 'b48a35', .4, .4, .36)
cream = paint('Knobs', 'd9d8ce', .14, .05, .42)
cap_ = paint('Legend caps', '2a2c2e', .08, .0, .4)
case_ = paint('Black enamel', '2d2f31', .08, .1, .48)
guard = paint('Guards', '98191c', .14, .1, .42)
amber = paint('Lens', 'a8782a', .3, .0, .2)
trim_ = paint('Seat castings', '3a3d3f', .05, .3, .5)
hose = paint('Rubber', '2c2e30', .05, .0, .66)
paint('Engraving', 'cfd2ca', .0, .0, .6)
paint('Unit frame', '3c4043', .10, .2, .55)
RED, AMBER = 'e0402c', 'ee9a2a'

LEAN = radians(14)
MID_Y, FAR = 336, 640
GLASS_W, GLASS_H = 556, 204


# --- Small parts --------------------------------------------------------------------------------
@contextmanager
def laid(plane):
    """What the block draws around depth 0 is laid on a slightly turned plane of the panel."""
    first, parts = len(verts), len(moving)
    yield
    for i in range(first,len(verts)):
        a, b, d = verts[i]
        verts[i] = (a,b+MID_Y,d+FAR+plane(a,b))
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        x, deep, b = pivot.translation.x*1000, pivot.translation.y, -pivot.translation.z*1000
        pivot = pivot.copy()
        if name.startswith('Screen'): # Godot lays its live face in this frame, so it leans with the plane.
            across, up = Vector((1,plane(x+1,b)-plane(x,b),0)).normalized(), Vector((0,plane(x,b-1)-plane(x,b),1)).normalized()
            pivot = Matrix((across,up,across.cross(up))).transposed().to_4x4()
        pivot.translation = (x*.001,(deep*1000+FAR+plane(x,b))*.001,-(b+MID_Y)*.001)
        moving[i] = (name,pivot,start,end)


GLASS = lambda x, y: 0
EARS = lambda x, y: -60
BESIDE = lambda x, y: -60-.12*max(abs(x)-318,0)
UPPER = lambda x, y: -96-.12*(y+207) # A little steeper than the panel.
UNDER = lambda x, y: -14-.10*(y-126)


def right_way(points):
    return points if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) > 0 else points[::-1]


def case(x, y, w, h, corner, near, far, color, edge=1.8, arcs=True, n=3):
    """Block with turned corners and a broken front edge."""
    rows = []
    for inset, z in ((edge,near),(edge*.3,near+edge*.3),(0,near+edge),(0,far)):
        c = [max(r-inset,.4) for r in (corner if isinstance(corner,(tuple,list)) else (corner,)*4)]
        rows.append([(*p,z) for p in right_way(ringed(x,y,w-2*inset,h-2*inset,c,n,arcs))])
    loft(rows,color)


def head(x, y, z, r=3.2, color=None):
    """Slotted screw in a shallow dish, its slot dark."""
    lathe(x,y,[(r*1.1,z-.4),(r*1.38,z-.3),(r*1.46,z+.5)],shroud,20)
    lathe(x,y,[(.05,z-1.8),(r*.7,z-1.6),(r*1.0,z-.8),(r*1.05,z)],screw if color is None else color,22)
    box(x,y,z-2,r*1.7,r*.3,.4,shroud,angle=x*7+y*13)


def scuffs(dice, n, where, z, color, size=(.2,.8)):
    """Flakes off an edge: `where` gives their places."""
    for _ in range(n):
        x, y, stretch, turn = where(dice)
        r = dice.uniform(*size)*dice.choice([.5,.7,1])
        k = dice.choice([4,5,6])
        blot = [(r*dice.uniform(.5,1.2)*cos(i*tau/k)*stretch,r*dice.uniform(.5,1.2)*sin(i*tau/k)) for i in range(k)]
        blot = right_way([(x+a*cos(turn)-b*sin(turn),y+a*sin(turn)+b*cos(turn)) for a,b in blot])
        start = len(verts)
        verts.extend([(*p,z) for p in blot])
        face_ids(range(start,start+k),color)


def rubbed(outline, z, n, seed, color=None, size=(.2,.8)):
    """Bright flakes along an outline."""
    dice = random.Random(seed)
    lengths = [hypot(c-a,d-b) for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1])]
    def place(d):
        i = d.choices(range(len(outline)),lengths)[0]
        (a,b), (c,e) = outline[i], outline[(i+1)%len(outline)]
        t = d.random()
        return a+(c-a)*t, b+(e-b)*t, d.uniform(1.4,4.4), atan2(e-b,c-a)
    scuffs(dice,n,place,z,worn if color is None else color,size)


def raised(points, z, holds=(), r=5, up=2.4, seed=1, flakes=26):
    """Enamelled plate that is screwed on the panel, with a dark seam around it."""
    middle = Vector([sum(p[i] for p in points)/len(points) for i in (0,1)])
    wide = [tuple(Vector(p)+(Vector(p)-middle).normalized()*1.5) for p in points]
    casting([tuple(p) for p in rounded(wide,r+1,3)],z-.4,1,shroud,.2)
    outline = [tuple(p) for p in rounded(points,r,3)]
    casting(outline,z-up,up+1,plate_,.8)
    rubbed(right_way(outline),z-up-.12,flakes,seed,None,(.15,.6))
    for x,y in holds:
        head(x,y,z-up,2.7)
    return z-up


def tog(x, y, z, lean=1, side=0, live=None, long=19):
    """Toggle of the panel: a steel nut on its washer and a brass lever that swells to its end."""
    disc(x,y,z-.8,7.4,steel,1)
    rod((x,y,z-4.4),(x,y,z-.6),5.6,alloy,6,6.2)
    rod((x,y,z-6.4),(x,y,z-4),3.9,alloy,20,4.3)
    disc(x,y,z-6.5,3,shroud,.5)
    first = len(faces)
    d, e = (0,0) if live else (-7*lean,7*side)
    at = lambda k: (x+e*k,y+d*k,z-5-long*k)
    path = ((0,1.9),(.35,2.0),(.6,2.6),(.85,3.2),(1.02,3.3),(1.12,2.8),(1.17,1.6))
    for (k,r),(q,s) in zip(path,path[1:]):
        rod(at(q),at(k),s,brass if q > .4 else worn,18,r)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-4),first,len(faces)))


def turned_knob(x, y, z, r, long, n=26, angle=30, color=None):
    """Black knob with a fine knurl, a worn rim and a white mark."""
    color = black if color is None else color
    lathe(x,y,[(r*.9,z-2.4),(r+1.2,z-1.8),(r+1.4,z+.6)],boot,32)
    rows = []
    for d,k,deep in [(long,.84,0),(long-1.2,.95,.03),(long-2.4,1,.07),(3,1,.07),(1.6,.94,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,color)
    lathe(x,y,[(.05,z-long+.6),(r*.6,z-long+.5),(r*.7,z-long-.3),(r*.8,z-long-.2)],color,30)
    u, v = way(angle)
    line(x+u*r*.3,y+v*r*.3,x+u*r*.78,y+v*r*.78,z-long-.7,white,.9)


def square(x, y, z, w=26, h=24, tall=6, color=None):
    """Flat black push key in its dark well."""
    collar(ringed(x,y,w+5,h+5,2.6,3),ringed(x,y,w+1.4,h+1.4,1.8,3),z-1.2,z+.4,case_,shroud)
    casting(ringed(x,y,w,h,1.8,3),z-tall,tall,cap_ if color is None else color,1.2)
    return z-tall


def lit(x, y, z, w, h, word, name, rgb=AMBER, size=5.4):
    """Black key whose words are hard to read until they burn."""
    top = square(x,y,z,w,h)
    label(x,y,top,word,size,caution if name == 'MasterCaution' else bulb(name,rgb,.2,.5))


def slotted(x, y, z, w, h):
    """Tall rocker in a deep black frame."""
    collar(ringed(x,y,w,h,2,3),ringed(x,y,w*.62,h*.84,1.2,3),z-5,z+.4,case_,shroud,z+2)
    solid([[(x+a,b,c) for b,c in ((y-h*.36,z-9.4),(y-h*.05,z-5.4),(y+h*.36,z-6.4),(y+h*.36,z),(y-h*.36,z))] for a in (-w*.24,w*.24)],cap_)
    for i in range(5):
        box(x,y-h*.31+i*h*.045,z-9.2+i*.5,w*.4,h*.018,.7,black)


def fire(x, y, z, words, spot, name):
    """Red guarded button of an extinguisher, and its placard."""
    box(x,y,z-1.6,31,28,3,guard,2.4,bevel=.6)
    glow = bulb(name,'8c1d12',.35,.4)
    for u in (-1,1):
        for v in (-1,1):
            casting(ringed(x+u*6.2,y+v*5.6,10.8,9.8,1,2),z-5,4,glow,1)
    for u in (-12.6,0,12.6):
        box(x+u,y,z-12,2.6,26.4,3.2,guard,1,bevel=.7)
    for v in (-11.8,0,11.8):
        box(x,y+v,z-12.4,27.8,2.6,3.2,guard,1,bevel=.7)
    for u in (-12.6,12.6):
        for v in (-11.8,11.8):
            box(x+u,y+v,z-11,2.8,2.8,11,guard,.8)
    rod((x-14,y+14.4,z-6),(x+14,y+14.4,z-6),2.2,guard,16)
    label(*spot,z,words,4.2,white)


def group(points, z, w=.9):
    """Thin white line around controls that belong together."""
    for a,b in zip(points,points[1:]):
        line(*a,*b,z-.1,white,w)


# --- Panoramic display --------------------------------------------------------------------------
def display():
    """The unit across the panel: a black frame with cut corners and its keys, and the glass."""
    with laid(GLASS):
        outline = cut(0,0,608,250,13)
        casting(outline,-9,9,case_,1.4)
        casting(cut(0,0,604,246,12),-1.6,60,trim_,.4)
        rubbed(right_way(outline),-9.15,170,11,size=(.2,.9))
        # The glass lies on the unit, behind a dark lip.
        collar(ringed(0,0,GLASS_W+9,GLASS_H+7,3,3),ringed(0,0,GLASS_W+1,GLASS_H+1,1.4,3),-11.6,-8.6,black,shroud)
        screen('PCD',0,0,-9.9,GLASS_W,GLASS_H,crt)
        soft = lambda x, y, w, h, turn: pressed(x,y,-9,w,h,turn)
        for i in range(11):
            for s in (-1,1):
                soft(s*(25+i*23.2),-114.8,18.4,11.6,0)
        for i in range(23): # Two knobs stand among the lower keys, left of the stick.
            x = -255.2+i*23.2
            if i in (7,9):
                turned_knob(x,114.8,-9,7.6,15,20,40)
            else:
                soft(x,114.8,18.4,11.6,180)
        for i in range(8):
            for s in (-1,1):
                soft(s*291,-84+i*24,11.6,18.4,-90*s)
        for s in (-1,1):
            for y in (-114,114):
                head(s*289,y*.985,-9,2.7,steel)
            turned_knob(s*291,102 if s > 0 else -101,-9,5.6,10,16,-20)
        # Air slits in the top of the unit.
        for i in range(24):
            box(-218+i*19,-125.6,14,12,1.2,20,shroud)


def pressed(x, y, z, w, h, turn):
    """Key of the frame with a short white mark that points at the glass."""
    collar(ringed(x,y,w+3.4,h+3.4,2.2,2),ringed(x,y,w+.8,h+.8,1.4,2),z-1,z+.4,trim_,shroud)
    casting(ringed(x,y,w,h,1.4,2),z-3,3.6,cap_,.9)
    u, v = way(turn+180)
    line(x-u*2.4,y-v*2.4,x+u*2.4,y+v*2.4,z-3.1,white,.8)


def joint():
    """What closes the slit between the unit and the panels before it."""
    at = lambda x, y, z: Vector((x,y+MID_Y,z+FAR))
    for s in (-1,1):
        # Inner cheek of the quarter panel, which the pilot sees beside the display.
        rows = [[at(s*x,y,z) for y in (top,-60,40,140,226)] for x,z,top in ((304.5,14,-126),(304.5,-6,-126),(306,-20,-122),(318,-57,-103),(320,-59.4,-100))]
        skin(rows,frame,True,Vector((-s,0,-.3)))
        for y in (-70,-20,30,80,120):
            p = at(s*311.4,y,-37)
            dome(p,Vector((-s*.95,0,-.31)),2.5,steel,.5,12)
        # Under the unit, back into the dark.
        skin([[at(s*304,126,-6),at(0,126,-6)],[at(s*304,150,40),at(0,150,40)],[at(s*300,170,130),at(0,170,130)]],hood,False,Vector((0,.2,-1)))
    # Ledge between the ears and the display.
    skin([[at(-304,-125.4,-58),at(304,-125.4,-58)],[at(-304,-126.4,12),at(304,-126.4,12)]],shroud,False,None)


# --- Upper display ------------------------------------------------------------------------------
def upper():
    """Black unit with green keys around its glass, and the blocks with the knobs at its sides."""
    X, Y = 0, -207
    with laid(UPPER):
        for s in (-1,1):
            # Side blocks, a step behind the face of the unit.
            solid([[(s*x,Y+y,z) for x,y in ((88,-70),(108,-68),(118,-60),(118,58),(110,66),(88,66))] for z in (22,100)],case_)
            for y in (-26,26):
                turned_knob(s*105.5,Y+y+(2 if y > 0 else -2),22,11.4,20,24,-30*s)
            head(s*112.6,Y,22,2.4,steel)
            head(s*98,Y-58,22,2.4,steel)
            head(s*98,Y+56,22,2.4,steel)
        outline = cut(X,Y,190,146,7)
        casting(outline,0,86,case_,2)
        rubbed(right_way(outline),-.15,90,17,size=(.2,.8))
        collar(cut(X,Y,184,140,6),cut(X,Y,178,134,5),-2.2,1,trim_,shroud)
        case(X,Y,177,133,3,-1.2,4,black,.6)
        # The glass, sunk a little; its page draws the white frame of its own.
        collar(ringed(X,Y,141,107,11,5),ringed(X,Y,136,102,9,5),-3.6,-1,trim_,shroud)
        screen('UPPER',X,Y,-2.4,136,102,crt)
        for i in range(5):
            for s in (-1,1):
                green(X-46+i*23,Y+s*59.6,-1.2)
                green(X+s*79.6,Y-31.2+i*15.6,-1.2)
        for s,t,word in ((-1,-1,'УСИЛ'),(1,-1,'ЗНАК'),(-1,1,'ЯРК'),(1,1,'КОНТ')):
            tilting(X+s*79.6,Y+t*53,-1.2,word)
        # Power lamp and light sensor beside the upper keys.
        lathe(X+66,Y-59.6,[(.05,-5),(2.6,-4.6),(3.8,-3),(4,-1)],light,20)
        lathe(X+66,Y-59.6,[(4,-3),(5,-2.6),(5.2,-1)],steel,20)
        for s in (-1,1):
            lathe(X+s*66,Y+59.6,[(.05,-1.6),(3,-1.7),(4,-2.4),(4.6,-1.2)],trim_,18)
        lathe(X-66,Y-59.6,[(.05,-1.8),(3,-1.9),(4,-2.6),(4.6,-1.2)],trim_,18)
        for s in (-1,1):
            for t in (-1,1):
                head(X+s*88.6,Y+t*66.4,-2.2,1.8,steel)
        # Rolled cover of the lens above it.
        rod((X-84,Y-80,20),(X+84,Y-80,20),8.4,case_,26)
        for s in (-1,1):
            rod((X+s*84,Y-80,20),(X+s*88,Y-80,20),9.6,black,26)
            solid([[(X+s*x,y,z) for y,z in ((Y-88,14),(Y-70,14),(Y-70,60),(Y-88,60))] for x in (80,86)],case_)


def green(x, y, z):
    """Black key with a green square that glows."""
    collar(ringed(x,y,17,13.4,1.6,2),ringed(x,y,15,11.4,1.2,2),z-1,z+.6,trim_,shroud)
    casting(ringed(x,y,14.4,10.8,1.2,2),z-4,5,cap_,1)
    border(right_way(ringed(x,y,9.6,6.6,.6,1)),z-4.2,light,1.4)


def tilting(x, y, z, word):
    """Rocker key with its name between two green arrows."""
    collar(ringed(x,y,17,21,1.6,2),ringed(x,y,15,19,1.2,2),z-1,z+.6,trim_,shroud)
    solid([[(x+a,b,c) for b,c in ((y-9,z-5),(y,z-3.4),(y+9,z-5),(y+9,z+1),(y-9,z+1))] for a in (-7.2,7.2)],cap_)
    label(x,y,z-4.3,word,3.1,light)
    for s in (-1,1):
        for a in (-1,1):
            line(x+a*2.6,y+s*4.6,x,y+s*7,z-5.4,light,.9)


# --- Ears and quarter panels ----------------------------------------------------------------------
# Outer edge of the panel at the right, from the upper display down to the console.
EDGE = [(92,-241,-60),(206,-241,-60),(277,-184,-60),(306,-122,-60),(322,-103,-60),(404,-8,-70),(409,84,-71),(400,230,-70)]


def ears():
    at = lambda x, y, z: Vector((x,y+MID_Y,z+FAR))
    for s in (-1,1):
        with laid(EARS):
            for sheet in ([(92,-240),(206,-240),(276,-184),(303.4,-124.6),(92,-124.6)],[(276,-184),(305,-122),(321,-103),(321,-96)]):
                slab_of(right_way([(s*x,y) for x,y in sheet]),0,8,frame)
            for x,y in ((106,-233),(196,-233),(262,-184),(290,-134),(124,-131),(210,-131)):
                head(s*x,y,0,2.7)
    with laid(EARS):
        # Left: the great caution key, a toggle, the rocker of the display, a knob, the fire button.
        lit(-250,-153,0,29,26,'СМОТРИ\nОТКАЗ','MasterCaution',AMBER,5.4)
        label(-250,-132.6,0,'ОТКАЗ',5.3,white)
        tog(-221,-155,0,-1)
        label(-223,-179,0,'КОМПАС\nГИРО',5.3,white)
        slotted(-188,-172,0,27,41)
        label(-188,-143.8,0,'ИНДИКАТОР\nУПРАВЛ',5.3,white)
        turned_knob(-155,-160,0,8.6,15,24,-40)
        label(-157,-184.6,0,'ДАТЧИК\nУГЛА',5.3,white)
        fire(-136,-214,0,'ПК+ОГНЕТУШ\nЛЕВ ДВИГ',(-179,-219),'FIRE L')
        # Right: four warning keys, the rocker of the trim, the other fire button.
        for x,y,word,name,rgb in ((176,-194,'ПОЖАР','FIRE',RED),(212,-194,'ГИДРО','HYDRAULIC',RED),(176,-158,'СДУ','FCS',RED),(212,-158,'ТОПЛИВО','BINGO',AMBER)):
            lit(x,y,0,25,23,word,name,rgb,5 if len(word) < 6 else 4.2)
        label(176,-212.6,0,'ДВИГ',5.0,white)
        label(212,-212.6,0,'НАСОС',5.0,white)
        label(176,-139.4,0,'УПРАВЛ',5.0,white)
        label(212,-139.4,0,'ОСТАТОК',5.0,white)
        slotted(253,-154,0,24,38)
        label(246,-180,0,'ТРИММЕР',4.6,white)
        fire(139,-204,0,'ПК+ОГНЕТУШ\nПРАВ ДВИГ',(139,-229),'FIRE R')
        turned_knob(139,-160,0,8,14,24,30)
        label(139,-143,0,'ЗВУК',5.0,white)


def edging():
    """Rolled edge of the ears and the quarter panels, its shell behind and the scuffs on it."""
    at = lambda s, p: (s*p[0],p[1]+MID_Y,p[2]+FAR)
    for s in (-1,1):
        path = [Vector(at(s,p)) for p in EDGE]
        run = []
        for i,p in enumerate(path):
            if i in (0,len(path)-1):
                run.append(p)
                continue
            u, v = (path[i-1]-p).normalized(), (path[i+1]-p).normalized()
            for k in range(5):
                t = k/4
                run.append(p+u*13*(1-t)**2+v*13*t*t)
        n = len(run)
        rows = [[] for _ in range(8)]
        for i,p in enumerate(run):
            d = (run[min(i+1,n-1)]-run[max(i-1,0)]).normalized()
            out = d.cross(Vector((0,0,1))).normalized()*s
            out = out if out.dot(p-Vector((0,MID_Y+40,p.z))) > 0 else -out
            for row,(o,z) in zip(rows,((-4.6,.6),(-4.4,-2.2),(-3,-3.6),(-1,-3.8),(1,-3),(1.8,-1),(1.4,10),(-3,64))):
                row.append(p+out*o+Vector((0,0,z)))
        skin(rows[:7],frame,True,None)
        skin(rows[6:],hood,False,None)
        dice = random.Random(8+s)
        for _ in range(60):
            i = dice.randrange(n-1)
            p = rows[3][i].lerp(rows[3][i+1],dice.random())
            d = (rows[3][i+1]-rows[3][i]).normalized()
            tube([p+Vector((0,0,-.05)),p+d*dice.uniform(.6,4)+Vector((0,0,-.05))],dice.uniform(.15,.4),worn,5)


def quarters():
    at = lambda x, y, z: Vector((x,y+MID_Y,z+FAR))
    for s in (-1,1):
        with laid(BESIDE):
            sheet = [(319,-105),(404,-7),(409,84),(400,229),(319,229)]
            slab_of(right_way([(s*x,y) for x,y in sheet]),0,8,frame)
        # From the outer edge to the wall of the cockpit, behind the lamps.
        skin([[at(s*x,y,z) for x,y,z in ((318,-110,-20),(402,-10,-30),(406,84,-30),(398,240,-34))],[at(s*x,y,z) for x,y,z in ((330,-90,60),(500,20,20),(500,90,0),(500,250,-40))]],hood,False,None)
    with laid(BESIDE):
        left_quarter()
        right_quarter()


def left_quarter():
    z = raised([(-327,-84),(-393,-8),(-398,38),(-327,38)],0,[(-331.6,-70),(-390,-3),(-393,32.6),(-332,32.6)],4,seed=2)
    label(-343,-26,z,'ГЛАВН\nОРУЖ',5.3,white)
    tog(-343,-46,z,1,0,'ARM')
    label(-343,14.6,z,'КРЕН',5.3,white)
    label(-374,14.6,z,'ФОРСАЖ',5.3,white)
    tog(-343,-2,z)
    tog(-374,-2,z,-1)
    group([(-386,-14),(-386,20),(-331,20),(-331,-14)],z,.7)
    # Eight-sided board of the landing gear.
    z = raised([(-343,46),(-386,46),(-402,62),(-401,136),(-387,150),(-343,150),(-328,136),(-328,62)],0,[(-336.6,62),(-393,62),(-392.6,135),(-336.6,135)],3,seed=3)
    label(-364,54,z,'УБРАНО',5.3,white)
    label(-364,143,z,'ВЫПУЩЕНО',5.3,white)
    for i,c in enumerate('ШАССИ'):
        label(-385,81+i*8,z,c,5.3,white)
    slot = ringed(-360,97,17,62,3,3)
    collar(ringed(-360,97,25,70,4,3),slot,z-3,z,steel,shroud,z+8)
    slab_of(right_way(slot),z+7,z+9,shroud)
    for u in (-10.4,10.4):
        rows = []
        for i in range(13):
            v = -31+i*62/12
            h = 11*(1-(v/33)**2)**.5
            rows.append([(-360+u-2,97+v,z-3-h),(-360+u+2,97+v,z-3-h),(-360+u+2,97+v,z),(-360+u-2,97+v,z)])
        solid(rows,black)
    first = len(faces)
    rod((-360,97,z-44),(-360,97,z-2),4.4,black,18,5.6)
    rod((-360,97,z-58),(-360,97,z-40),3.4,steel,16)
    # White wheel at its end.
    lathe(-360,97,[(.05,z-76),(6,z-75.6),(11.4,z-73.6),(14,z-70),(14.6,z-65),(13.6,z-60),(9,z-57),(3.4,z-56)],cream,40)
    for i in range(20):
        a = i*tau/20
        rod((-360+14.5*cos(a),97+14.5*sin(a),z-68.4),(-360+14.5*cos(a),97+14.5*sin(a),z-61.4),.9,cream,6)
    moving.append(('Handle GEAR',dial_frame(-360,97,z-2),first,len(faces)))
    square(-341,166,0,19,18,5,amber)
    label(-341,180.6,0,'ЛАМПЫ',4.8,white)
    tog(-374,167,0,-1)
    label(-374,183,0,'ФАРЫ',4.8,white)
    for x,y in ((-324,200),(-396,200),(-325,42),(-324,-88)):
        head(x,y,0,2.6)


def right_quarter():
    z = raised([(327,-84),(389,-13),(327,-13)],0,[(331.6,-70),(379,-18),(332,-18)],3,seed=5)
    tog(345,-38,z,0,1)
    label(342,-55,z,'ПВД',5.3,white)
    z = raised([(327,-6),(396,-6),(401,48),(327,48)],0,[(331.6,-1.4),(391.6,-1.4),(396,43),(332,43)],3,seed=6)
    for y,word in ((9,'ОБОГРЕВ'),(33,'ОБДУВ')):
        turned_knob(342,y,z,7.4,13,22,20+y)
        label(345,y-10.8,z,word,4,white)
    slotted(364,22,z,17,26)
    label(364,3.6,z,'НАВИГ',4.4,white)
    label(364,40,z,'РЕЗЕРВ',4.4,white)
    slotted(386,20,z,14,32)
    label(386,40,z,'СВЯЗЬ',4.1,white)
    z = raised([(327,55),(401,55),(399,130),(327,130)],0,[(331.6,59.6),(396,59.6),(394,125),(332,125)],3,seed=7)
    slotted(340,86,z,14,32)
    label(340,107.6,z,'ТОПЛИВО',4.3,white)
    for i in range(4):
        x, y = 362+i%2*22, 77+i//2*28
        tog(x,y,z,0,1)
        label(x,y-11,z,('НОС','ХВОСТ','ЛЕВЫЙ','ПРАВЫЙ')[i],4.3,white)
    label(373,119.4,z,'НАСОСЫ',4.8,white)
    # Guarded switch below.
    z = raised([(327,137),(398,137),(396,196),(327,196)],0,[(331.6,141.6),(393,141.6),(391,191),(332,191)],3,seed=9)
    flip_guard(344,167,z)
    label(345,187.4,z,'СЛИВ',4.6,white)
    tog(374,167,z)
    label(374,183,z,'ТАБЛО',4.6,white)
    label(374,151,z,'ДЕНЬ',4.6,white)
    for x,y in ((324,204),(394,204),(324,-88)):
        head(x,y,0,2.6)


def flip_guard(x, y, z):
    """Red cover over a switch, on its hinge."""
    box(x,y,z-1,17,30,2,trim_,1)
    side_ = [(-13,-1),(-12,-9),(-6,-13),(6,-14.4),(11,-13),(13,-7),(13.4,-1)]
    for a in (-7,5.6):
        solid([[(x+u,y+b,z+c) for b,c in side_] for u in (a,a+1.4)],guard)
    skin([[Vector((x+a,y+b,z+c-.2)) for b,c in side_] for a in (-6.6,6.6)],guard,False,Vector((0,0,-1)))
    rod((x-8,y-13,z-3),(x+8,y-13,z-3),2,steel,14)


# --- Pedestal --------------------------------------------------------------------------------------
def pedestal():
    """Board of the refuelling between the shins, on its straps."""
    with laid(UNDER):
        front = [(-90,132),(90,132),(80,268),(-80,268)]
        slab_of(right_way(front),0,64,frame)
        rubbed(right_way(front),-.15,40,44,size=(.2,.9))
        z = raised([(-84,138),(84,138),(79,206),(-79,206)],0,[(-78,144),(78,144),(-74,200),(74,200)],5,seed=12)
        label(-14,144.6,z,'ДОЗАПРАВКА',6.0,white)
        for x,top,low in ((-60,'ШТАНГА','УБР'),(-34,'ФАРА','ОТКЛ'),(-8,'КРАНЫ','ЗАКР')):
            label(x,156.6,z,top,4.7,white)
            tog(x,174,z,1 if x < -20 else -1)
            label(x,193,z,low,4.7,white)
        group([(-72,187),(-72,150),(6,150),(6,187)],z,.7)
        flip_guard(28,174,z)
        label(28,195,z,'АВАР',4.7,white)
        tog(56,174,z,-1)
        label(56,156.6,z,'НАДДУВ',4.7,white)
        label(56,193,z,'ОТКЛ',4.7,white)
        for x,y in ((-70,222),(70,222),(-66,258),(66,258)):
            head(x,y,0,3)
        # Recess with a socket in its lower half.
        case(0,236,76,40,4,-1.4,1,trim_,.6)
        for x in (-20,20):
            lathe(x,236,[(9,-3),(10.6,-9),(12.4,-9.6),(13.2,-8),(13.4,-1.4)],steel,32)
            disc(x,236,-3,9,shroud,1)
            for i in range(6):
                a = i*tau/6
                rod((x+5.4*cos(a),236+5.4*sin(a),-7),(x+5.4*cos(a),236+5.4*sin(a),-3),.9,brass,8)


def straps():
    """Straps of the board down to the floor, and the hoses beside them."""
    for s in (-1,1):
        solid([[(s*x,y,z) for x,z in ((60,z0),(74,z0),(74,z0+8),(60,z0+8))] for y,z0 in ((590,596),(700,650),(905,742))],frame)
        for y,z0 in ((640,621),(760,677),(860,722)):
            dome(Vector((s*67,y,z0)),Vector((0,-.4,-1)),3.4,steel,.5,12)
        for k in range(3):
            path = [Vector((s*(116+k*13),462,664+k*9)),Vector((s*(118+k*14),520,690+k*10)),Vector((s*(110+k*16),620,720+k*8)),Vector((s*(118+k*15),760,770)),Vector((s*(124+k*14),905,830))]
            tube(smooth(path,6),4.6-k*.7,hose if k != 1 else steel,12)
        for y in (560,680):
            box(s*132,y,694+(y-560)*.24,46,9,5,trim_,1.4)
    skin([[Vector((x,y,z)) for x in (-92,92)] for y,z in ((600,668),(905,790))],hood,False,Vector((0,0,-1)))


# --- Head-up display ---------------------------------------------------------------------------------
# These parts stand upright, in front of the pilot's eyes. The glass leans toward the pilot.
deep = lambda y: 753-(-4-y)*.2414
HALF, CROWN, FOOT = 150, -176, 66


def sight():
    pane = [(-HALF,FOOT),(-HALF,-70)]+[(-HALF+58*(1-cos(a)),CROWN+72-72*sin(a)) for a in [i*tau/40 for i in range(11)]]
    pane += [(-x,y) for x,y in pane[::-1]]
    loft([[(x,y,deep(y)+d) for x,y in pane] for d in (0,2.6)],glass)
    edge = paint('Glass edge', '232b2c', .06, .1, .3)
    bright = paint('Pane edge', '8fb3b0', .06, .1, .25)
    top = pane[1:-1]
    def rail(points, w, color, lift=0):
        solid([[(x-dx*w/2,y-dy*w/2,z-1.6+lift),(x+dx*w/2,y+dy*w/2,z-1.6+lift),(x+dx*w/2,y+dy*w/2,z+2.8+lift),(x-dx*w/2,y-dy*w/2,z+2.8+lift)] for (x,y,z),(dx,dy) in points],color)
    def edged(points):
        out = []
        for i,(x,y) in enumerate(points):
            a, b = points[max(i-1,0)], points[min(i+1,len(points)-1)]
            d = hypot(b[0]-a[0],b[1]-a[1])
            out.append(((x,y,deep(y)+1),(-(b[1]-a[1])/d,(b[0]-a[0])/d)))
        return out
    rail(edged(top),2,edge)
    rail(edged(top),.7,bright,-.4)
    for s in (-1,1):
        # Curved arm at each side: its inner edge follows the glass, its foot swings inward.
        path = [(151,-92,10),(156,-78,17),(159,-56,19),(160,-28,20),(158,0,21),(152,26,23),(141,48,26),(128,68,30)]
        rows, back = [], []
        for x,y,w in path:
            z = deep(y)-7
            far = (z+34)/z
            rows.append([(s*u,v,d) for u,v,d in ((x-w*.5+1,y,z),(x+w*.5-1.4,y,z),(x+w*.5,y,z+1.6),((x+w*.5)*far,y*far,z+34),((x-w*.5)*far,y*far,z+34),(x-w*.5,y,z+1.6))])
        solid(rows,hood)
        # A lighter rib and the bolts along it.
        rib = [Vector((s*(x+w*.18),y,deep(y)-7.6)) for x,y,w in path[1:-1]]
        tube(smooth(rib,3),1.3,trim_,8)
        for (x,y,w),r in zip(path[2:],(2.4,2.2,2.2,2.4,3.4,3.8)):
            lathe(s*(x-w*.12),y,[(.05,deep(y)-10),(r*.8,deep(y)-9.8),(r,deep(y)-8.6),(r,deep(y)-6.8)],steel,18)
        # Rear strut, up to the clamp of the glass.
        strut = [Vector((s*x,y,z)) for x,y,z in ((165,-62,762),(176,-20,800),(178,30,838),(168,74,860))]
        front_kit.sweep([tuple(p) for p in smooth(strut,4)],[(-6,-3),(6,-3),(6,3),(-6,3)],hood,lambda p,d: Vector((1,0,0)))
        solid([[(s*x,y,z) for y,z in ((-86,deep(-86)-9),(-62,deep(-62)-9),(-60,deep(-60)+14),(-84,deep(-84)+14))] for x in (146,170)],case_)
        head(s*158,-73,deep(-73)-10,3,steel)
        # Spring that carries its weight.
        coil = [Vector((s*(184+4.4*cos(k*.9)),-8+k*.62,806+k*.36+4.4*sin(k*.9))) for k in range(110)]
        tube(coil,1.1,steel,6)
        rod((s*184,-16,802),(s*184,-6,806),2.6,steel,12)
        rod((s*184,58,844),(s*184,72,850),2.6,steel,12)


def projector():
    """The housing under the glass: castings, the lens with its light bow, cables and plugs."""
    at = lambda x, y, z: Vector((x,y,z))
    outline = [(-176,86),(-160,70),(-70,66),(70,66),(160,70),(176,86),(180,140),(-180,140)]
    casting([tuple(p) for p in rounded(outline,5,3)],700,170,hood,2)
    for s in (-1,1):
        case(s*150,96,34,30,3,692,702,case_,1.4)
        for x,y in ((139,87),(161,87),(139,105),(161,105)):
            head(s*x,y,692,2.2,steel)
        lathe(s*150,96,[(.05,686),(5,686),(6.4,688),(6.8,692)],trim_,28)
        case(s*122,90,16,36,2,694,702,trim_,1)
        head(s*122,80,694,2.6)
        head(s*122,100,694,2.6)
        path = [at(s*170,84,716),at(s*190,92,704),at(s*200,112,700),at(s*196,150,712)]
        tube(smooth(path,6),4.6,hose,14)
        tube(smooth(path,6)[:4],6,steel,16)
    lens = paint('Projector', 'b9c98a', .5, .1, .12)
    rows = []
    for w,down,z in ((1,16,712),(1,7,718),(1,2,728),(.98,-1,752),(.96,1,800)):
        rows.append([Vector((x*w,62+down+6*(x/98)**2,z)) for x in [-98+i*196/36 for i in range(37)]])
    skin(rows,lens,True,Vector((0,-1,-.5)))
    rod((-104,80,706),(104,80,706),4,case_,16)


def deck():
    """Black cover ahead of the panel, down to the sills, and what closes the panel behind."""
    rows = [(652,206,97),(672,262,96),(740,300,100),(860,300,118),(1000,250,150),(1150,160,196)]
    top = []
    for z,w,y in rows:
        top.append([Vector((x*w,y+6*abs(x)**3,z)) for x in (-1,-.7,-.35,0,.35,.7,1)])
    skin(top,hood,True,Vector((0,-1,0)))
    for s in (-1,1):
        edge_ = [row[-1 if s > 0 else 0] for row in top]
        mid = [Vector((p.x+s*(74-(p.z-652)*.05),p.y+74+(p.z-652)*.02,p.z+6)) for p in edge_]
        low = [Vector((s*max(abs(p.x)+180-(p.z-652)*.1,330),p.y+260-(p.z-652)*.1,p.z+12)) for p in edge_]
        skin([edge_,mid,low],hood,True,Vector((s,-.4,0)))
        for x,z in ((120,672),(214,672),(236,760),(150,880)):
            y = 98 if z < 700 else 104 if z < 800 else 121
            dome(Vector((s*x,y,z)),Vector((0,-1,-.1)),3.6,steel,.5,12)
    # Vents along the windscreen.
    for i in range(14):
        x = -221+i*34
        solid([[Vector((x+a,y,z)) for y,z in ((97.4,776),(97.4,790),(103,790),(103,776))] for a in (-12,12)],shroud)


for part in (display,joint,upper,ears,edging,quarters,pedestal):
    with leaned(MID_Y,FAR,LEAN):
        part()
straps()
sight()
projector()
deck()

build('Felon instruments', 'models/interior/felon_front.glb', 'Felon', (-.55,-.95), lit=True)

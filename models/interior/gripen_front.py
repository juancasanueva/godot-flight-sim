"""Saab JAS 39C Gripen front: three tall displays with their pale keys in a light grey plate, the
up-front panel on the black body of the head-up display, the glass with cut corners on two slender
arms, and the leather shade that falls down at both sides of the panel.

Run from repo root in Blender. Coordinates are those of front_kit.py, measured from two photographs.
The displays are leaned toward the pilot; gripen_page.gd has the places of their keys too.
"""
from math import cos, sin, tau, radians, atan2, hypot
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth, skin, tube, dome

front_kit.PRINTED = True

for coat,rgb in [(frame,'a2a7a4'),(rim,'7b8183'),(screw,'8b8a85'),(panel,'575b5e'),(hood,'343432'),(boot,'26282a'),(black,'2a2c2f'),(face,'111213'),
        (key,'a7abab'),(alloy,'b7b7b2'),(caution,'d8321e'),(red,'b03a22'),(yellow,'d3a21d'),(white,'e2e3dd'),(ivory,'cdd2d2')]:
    recolor(coat,rgb)
steel = paint('Phosphate', '7d7f7e', .11, .5, .42)
pale = paint('Knobs', '7c8183', .14, .1, .5)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
worn = paint('Machined edges', 'b9bab6', .10, .5, .4)
dark_key = paint('Legend caps', '202225', .06, .0, .34)
charcoal = paint('Side panels', '5f6467', .08, .1, .55)
crest = paint('Unit frame', '7e8487', .11, .2, .5)
bezel_ = paint('Black enamel', '303236', .08, .1, .45)
posts = paint('Combiner posts', 'b3b09a', .08, .3, .4)
arms = paint('Seat castings', '8a8570', .05, .3, .45)
shade_ = paint('Padding', '363738', .05, .0, .8)
hem = paint('Braided sleeve', '2a2a2b', .05, .0, .9)
lens = paint('Flood lens', '2f4d6d', .1, .0, .2)
brass = paint('Brass', '9d8a55', .6, .35, .4)
pearl = paint('White keys', 'c9ccc4', .05, .0, .4)
print_ = paint('Stencils', '1a1b1d', .0, .0)
GREEN = '46d24a'

# The displays: middles and lean. All three are the same unit.
SIDE_X, SIDE_Y, SIDE_Z, SIDE_LEAN = 201, 270, 640, radians(26)
MID_Y, MID_Z, MID_LEAN = 375, 580, radians(31)
GLASS_W, GLASS_H = 157, 211
# Keys, from the middle of the glass: columns, first row, pitch, the tall key, the row below.
COLUMN, FIRST, PITCH, TALL, LOW, STEP = 87.8, -85.7, 22.4, 89.6, 113, 22.7
# The up-front panel.
UP_Y, UP_Z, UP_LEAN = 162, 612, radians(12)
# Middle of the combiner; its top leans toward the pilot.
EYE_Y, FAR, RAKE = 0, 640, radians(14)


# --- Small parts --------------------------------------------------------------------------------
def right_way(points):
    return points if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) > 0 else points[::-1]


def case(x, y, w, h, corner, near, far, color, edge=1.8, arcs=True, n=3):
    """Block with turned corners and a broken front edge."""
    rows = []
    for inset, z in ((edge,near),(edge*.3,near+edge*.3),(0,near+edge),(0,far)):
        c = [max(r-inset,.4) for r in (corner if isinstance(corner,(tuple,list)) else (corner,)*4)]
        rows.append([(*p,z) for p in right_way(ringed(x,y,w-2*inset,h-2*inset,c,n,arcs))])
    loft(rows,color)


def hoop(x, y, w, h, corner, wide, near, deep, color, n=3):
    """Raised line around a glass."""
    collar(ringed(x,y,w+2*wide,h+2*wide,corner+wide,n),ringed(x,y,w,h,corner,n),near,near+deep,color)


def head(x, y, z, r=2.1, color=None):
    phillips(x,y,z,r,screw if color is None else color)


def captive(x, y, z, r=5):
    """Bright quarter-turn screw in a dark ring."""
    disc(x,y,z-.4,r*1.25,shroud,1)
    lathe(x,y,[(.05,z-4.6),(r*.62,z-4.5),(r*.9,z-3.8),(r,z-2.6),(r,z)],alloy,24)
    lathe(x,y,[(.05,z-4.9),(r*.34,z-4.9),(r*.38,z-4.5)],steel,12)
    line(x-r*.5,y+r*.2,x+r*.5,y-r*.2,z-5.1,shroud,.9)


def pale_key(x, y, z, w, h, color=None):
    """Blank luminous key in its dark well."""
    case(x,y,w+4,h+4,1.6,z-.5,z+2,shroud,.4,n=2)
    case(x,y,w,h,1.3,z-3,z+1,pearl if color is None else color,.9,n=2)


def square_cap(x, y, z, words, a=15.6, cap=None, ink=None, size=None):
    """Key with a broad rim and its word near the lower edge."""
    case(x,y,a+3.6,a+3.6,2.2,z-1.2,z+2,boot,.8,n=2)
    case(x,y,a,a,1.6,z-3.4,z+1,pale if cap is None else cap,1.5,n=2)
    if words:
        label(x,y+(1.2 if '\n' in words else 2.4),z-3.5,words,size or (4.2 if '\n' in words else 4.6),white if ink is None else ink)


def scuffs(dice, n, where, z, color, size=(.3,1.3)):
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


def danger(x, y, z, w, h, step=11):
    """Yellow plate with black bars."""
    slanted(x-w/2,y-h/2,x+w/2,y+h/2,z,(yellow,boot),step*.5,1)


# --- Displays -----------------------------------------------------------------------------------
def display(name, x, y, near):
    """Black case with 22 blank keys around a tall glass."""
    outer = ringed(x,y+6,194,238,(7,7,9,9),4)
    inner = ringed(x,y,GLASS_W,GLASS_H,1.2,4)
    collar(outer,inner,near,near+46,bezel_)
    # The keys stand on a slightly raised step that ends in a fine bright line around the glass.
    hoop(x,y,GLASS_W+1,GLASS_H+1,1.6,1,near-1.1,3,boot,4)
    screen(name,x,y,near+1.2,GLASS_W,GLASS_H,crt)
    for s in (-1,1):
        u = x+s*COLUMN
        case(u,y+2,15.4,212,2.4,near-.8,near+2,black,.6,n=2)
        for i in range(7):
            v = y+FIRST+i*PITCH
            pale_key(u,v,near-.8,6.8,13.6,yellow if s < 0 and i == 0 else None)
            if i:
                case(u,v-PITCH/2,8.4,2.6,.8,near-2,near,bezel_,.6,n=1)
        # Light sensor and the tall rocker.
        v = y+FIRST+6*PITCH+14.6
        lathe(u,v,[(2.2,near-1),(3.2,near-1.8),(3.8,near-.8)],steel,20)
        disc(u,v,near-1.2,2.3,lens,.6)
        pale_key(u,y+TALL,near-.8,6.8,24)
        line(u-2.4,y+TALL,u+2.4,y+TALL,near-4,shroud,.5)
        for d in (-7,7):
            head(x+s*76,y+LOW+d*.55,near,1.5,boot)
        captive(x+s*91.5,y+118,near,4.6)
        head(x+s*91.5,y-106,near,1.9)
    case(x,y+LOW,141,13.6,2.4,near-.8,near+2,black,.6,n=2)
    for i in range(6):
        pale_key(x+(i-2.5)*STEP,y+LOW,near-.8,14.4,6.8)
        if i:
            case(x+(i-3)*STEP,y+LOW,2.6,8.4,.8,near-2,near,bezel_,.6,n=1)
    dice = random.Random(name)
    def rim_place(d):
        t = d.choice([0,1,2,3])
        if t < 2:
            return x+d.uniform(-88,88), y+(-112.4 if t else 124.4), d.uniform(1.4,4), 0
        s = -1 if t == 2 else 1
        return x+s*96.4, y+d.uniform(-100,116), d.uniform(1.4,4), tau/4
    scuffs(dice,34,rim_place,near-.1,worn,(.2,.7))


def side(s):
    """Pale plate of one side, with its display, the lights or the button above it, and a strip of keys."""
    x, y, z = s*SIDE_X, SIDE_Y, SIDE_Z
    plate_ = z+4
    half = [(94,-170),(246,-146),(292,-104),(317,-52),(322,-20),(322,112),(316,120),(94,120)]
    casting(rounded([(s*a,y+b) for a,b in half],5,3),plate_,12,frame,1.2)
    display('LEFT' if s < 0 else 'RIGHT',x,y,z)
    # Strip at the outer edge.
    u = s*309.5
    words = (('',-8.2),('AHRS\nRSET',31),('ALT',52.6),('ATT',70),('MAN',87.4)) if s < 0 else (('',-8.2),('DISP\nTEST',31),('',52.6),('CPY',70),('',87.4))
    case(u,y+59,17.6,76,1.6,plate_-.8,plate_+2,shroud,.4,n=2)
    for word,v in words:
        case(u,y+v,15,15,1.4,plate_-.6,plate_+2,shroud,.4,n=2)
        case(u,y+v,13.2,13.2,1.4,plate_-3.4,plate_+1,dark_key,1.1,n=2)
        if word:
            label(u,y+v,plate_-3.5,word,3.5 if '\n' in word else 3.9,white)
    for v,r in ((-30,2.6),(13,2.6),(104,2.6)):
        head(u,y+v,plate_,r,steel)
    if s < 0:
        # Main warning: two red lights with the push that tests them, and the setting of the altimeter.
        for a in (-5.5,28.6):
            lathe(x+a,y-126,[(5.4,plate_-3.4),(6.6,plate_-4.4),(7.6,plate_-3.6),(8,plate_)],boot,28)
            lathe(x+a,y-126,[(.05,plate_-8),(2.6,plate_-7.6),(4.6,plate_-6),(5.6,plate_-3)],caution,24)
        rod((x+11.5,y-129,plate_-3),(x+11.5,y-129,plate_),7.4,brass,6)
        lathe(x+11.5,y-129,[(.05,plate_-7),(3.6,plate_-7),(4.6,plate_-6),(5,plate_-3)],steel,24)
        disc(x+11.5,y-129,plate_-7.2,2.2,shroud,1)
        head(x+11.5,y-116.6,plate_,1.7)
        knob_ = (x+55.6,y-135)
        disc(*knob_,plate_-1,11.6,shroud,2)
        rows = []
        for d,k,deep in [(15,.72,0),(14.4,.86,0),(13,.92,.03),(3,1,.07),(0,1,.07)]:
            rows.append([(knob_[0]+9.8*k*(1-(deep if i%2 else 0))*cos(i*tau/44),knob_[1]+9.8*k*(1-(deep if i%2 else 0))*sin(i*tau/44),plate_-d) for i in range(44)])
        loft(rows,boot,True)
        a, b = way(-24)
        line(knob_[0]-a*2,knob_[1]-b*2,knob_[0]+a*7.4,knob_[1]+b*7.4,plate_-15.2,white,1.2)
        for d in (-15.4,15.4):
            head(knob_[0]+d,knob_[1]+1,plate_,2.6,brass)
        plaque(x+58,y-118,plate_,'BARO',18,6.4,4.4)
        plaque(x-26.5,y-127,plate_,'MAIN\nWARN',17,10.6,3.7)
    else:
        danger(x-46.5,y-130.5,plate_-.8,46,30)
        case(x-46.5,y-130.5,21,21,2,plate_-3,plate_,boot,1,n=2)
        case(x-46.5,y-131,16.6,17,1.6,plate_-10,plate_,dark_key,1.6,n=2)
        label(x-46.5,y-131,plate_-10.1,'FCS\nABU',4,white)
        lathe(x-7,y-128,[(4.4,plate_-3),(5.4,plate_-4),(6.4,plate_-3),(6.8,plate_)],boot,24)
        lathe(x-7,y-128,[(.05,plate_-6.4),(2.4,plate_-6),(3.8,plate_-4.6),(4.6,plate_-2.6)],lamp('AIR BRK',GREEN),20)
        plaque(x+13,y-128,plate_,'AIR\nBRK',15,10.6,3.7)
    dice = random.Random(39+s)
    def edge_place(d):
        return s*(321.4-d.random()*.8), y+d.uniform(-20,108), d.uniform(1.4,4), tau/4
    scuffs(dice,16,edge_place,plate_-.12,worn,(.2,.7))


def board():
    for s in (-1,1):
        with leaned(SIDE_Y,SIDE_Z,SIDE_LEAN):
            side(s)
    with leaned(MID_Y,MID_Z,MID_LEAN):
        y, z = MID_Y, MID_Z
        plate_ = z+4
        half = [(91,-122),(101,-117),(103,-104),(103,-6),(108,1),(121,7),(122,17),(113,34),(104,48),(101,64),(101,122),(95,133)]
        outline = [(-a,y+b) for a,b in half[::-1]]+[(a,y+b) for a,b in half]
        casting(rounded(outline,5,3),plate_,16,frame,1.6)
        display('CENTRE',0,y,z)
        # Steel lock at the left ear, a word on the right one, and the small lever above it.
        lx, ly = -110.6, y+15
        casting([(lx+6.4*cos(i*tau/20),ly+10.4*sin(i*tau/20)) for i in range(20)],plate_-1.6,4,steel,.8)
        lathe(lx,ly-3,[(.05,plate_-8),(3.6,plate_-7.4),(5,plate_-5.6),(5.4,plate_-1)],alloy,24)
        rod((lx,ly-5,plate_-6),(lx+5.4,ly-15,plate_-5),1.7,alloy,12,1.3)
        head(lx,ly+7,plate_-1.6,1.8)
        label(110.6,y+17,plate_,'DTU',4.6,print_,tau/4)
        solid([[(103.4+a,y-56+b,plate_-d) for a,b in ((-2.4,-13),(2.4,-13),(3,12),(-3,12))] for d in (2,9)],crest)
        rod((103.4,y-62,plate_-10),(103.4,y-62,plate_-2),2,steel,12)
        dice = random.Random(3)
        scuffs(dice,20,lambda d: (d.choice([-1,1])*(102.4-d.random()*.6),y+d.uniform(-96,-10),d.uniform(1.4,4),tau/4),plate_-.12,worn,(.2,.7))
    # What closes the panel behind them.
    back = [(0,150),(120,140),(250,150),(322,250),(340,330),(340,392),(108,392),(108,520),(0,520)]
    slab_of([(-x,y) for x,y in back[:0:-1]]+back,lambda p: 720-(p[1]-190)*.48,lambda p: 728-(p[1]-190)*.48,shroud)


# --- Up-front panel --------------------------------------------------------------------------------
KEYS = [['MEN','COM1\n1','T\n2','LP\n3','DAT\n+/-'],['','COM2\n4','M\n5','AV\n6','IFF\n0'],['ENT','CP\n7','L\n8','D\n9','CLR']]


def across(section, w, color, top=None, inset=3):
    """Body with one section from side to side; `top` paints its first faces."""
    cy, cz = (sum(p[i] for p in section)/len(section) for i in (0,1))
    shrink = [(cy+(y-cy)*.97,cz+(z-cz)*.97) for y,z in section]
    rows = [[(-w,*p) for p in shrink],[(-w+inset,*p) for p in section],[(w-inset,*p) for p in section],[(w,*p) for p in shrink]]
    solid(rows,color)


def upfront():
    with leaned(UP_Y,UP_Z,UP_LEAN):
        y, z = UP_Y, UP_Z
        # Its roof steps back over the face in two facets.
        across([(y-46,z+8),(y-49,z+9),(y-61,z+24),(y-62,z+90),(y-20,z+90)],107,crest)
        across([(y-60,z+24),(y-62,z+25),(y-73,z+38),(y-74,z+110),(y-30,z+110)],104,charcoal)
        body = rounded([(-107,y-45),(107,y-45),(102,y+44),(-102,y+44)],4,3)
        casting(body,z,80,panel,1.8)
        for r,row in enumerate(KEYS):
            for c,word in enumerate(row):
                u, v = -75.8+c*21.3, y-26+r*21.6
                square_cap(u,v,z,word)
                if r == 1 and c == 0:
                    plate([(u,v-6),(u+5,v-.6),(u+2.2,v-.6),(u+2.2,v+4),(u-2.2,v+4),(u-2.2,v-.6),(u-5,v-.6)],z-3.7,.3,white)
        hoop(54,y-5,52,61,2,2.4,z-2.4,4,boot)
        screen('UFC',54,y-5,z-.6,51,60,crt)
        for i in range(8):
            case((i-3.5)*20.2,y+34,18.4,8.6,1.6,z-.8,z+2,boot,.5,n=2)
            case((i-3.5)*20.2,y+34,16.6,6.8,1.2,z-2.6,z+1,charcoal,1,n=2)
        for a,b in ((-98,-31),(98,-31),(-95.6,38),(95.6,38)):
            disc(a,y+b,z-.6,5.6,shroud,1)
            phillips(a,y+b,z-.6,4.2,steel)
        disc(-96.6,y-6,z-.3,1.4,shroud,.6)
        dice = random.Random(5)
        scuffs(dice,26,lambda d: (d.uniform(-100,100),y+d.choice([-43.6,42.8]),d.uniform(1.4,5),0),z-.12,worn,(.2,.6))
        # Grey drums at both ends, on which the panel hangs.
        for s in (-1,1):
            rod((s*100,y+13,z+20),(s*119,y+13,z+20),8.4,rim,28)
            rod((s*119,y+13,z+20),(s*121,y+13,z+20),6.6,steel,28)
            for k in range(14):
                a = k*tau/14
                rod((s*107,y+13+8.2*cos(a),z+20+8.2*sin(a)),(s*117,y+13+8.2*cos(a),z+20+8.2*sin(a)),.9,boot,6)
    # Black body of the head-up display: it draws back below the panel, a small catch at its foot.
    slope = lambda a: (UP_Y+44*cos(UP_LEAN)+a*50,UP_Z-44*sin(UP_LEAN)+6+a*40)
    (y0,z0), (ym,zm), (y1,z1) = slope(0), slope(.66), slope(1.24)
    for (ya,za,wa),(yb,zb,wb),coat in (((y0,z0,101),(ym,zm,97),panel),((ym,zm,97),(y1,z1,94),boot)):
        solid([[(-wa,ya,za),(wa,ya,za),(wa,ya,za+60),(-wa,ya,za+60)],[(-wb,yb,zb),(wb,yb,zb),(wb,yb,zb+60),(-wb,yb,zb+60)]],coat)
    tube([Vector((-97,ym,zm-.4)),Vector((97,ym,zm-.4))],.8,shroud,6)
    box(0,(ym+y1)/2+2,zm+4,13,7,8,boot,1.4,bevel=1)
    box(0,(ym+y1)/2+3.4,zm+2.6,9,1.6,3,crest,.4)
    for s in (-1,1):
        solid([[(s*a,b,c) for b,c in ((UP_Y-20,UP_Z+40),(UP_Y-20,UP_Z+96),(y1,z1+70),(y1,z1+6),(y0,z0+12))] for a in (90,96)],boot)
    # Ball switch with its black box, between the head-up unit and the right display.
    box(107,226,628,13,34,26,bezel_,2,bevel=1.4)
    label(107,238,628,'EST',3.6,white)
    rod((107,219,628),(107,217,619),2.4,steel,12,1.9)
    lathe(107,216.6,[(.05,612.4),(3.4,613.4),(5.2,616),(5.2,619),(3,622)],alloy,24)


# --- Shade ---------------------------------------------------------------------------------------------
# Its outer and inner edge at the right, from the up-front panel out and down to its loose end.
OUTER = [(98,98,652),(142,101,650),(184,106,649),(222,113,648),(256,123,647),(280,136,644),(300,160,639),(317,193,633),(331,228,627),(346,264,619),(364,303,608),(386,342,594)]
INNER = [(98,119,644),(142,121,643),(184,126,643),(222,133,642),(252,143,641),(270,157,638),(287,182,633),(303,212,627),(317,244,621),(332,277,613),(350,313,603),(372,347,590)]


def shade():
    """Leather over foam: a soft roll toward the pilot, folds along it, stitches, and its roof."""
    dice = random.Random(2)
    outer, inner = (smooth([Vector(p) for p in line],5) for line in (OUTER,INNER))
    n = len(outer)
    waves = [(dice.uniform(.02,.12),dice.uniform(0,tau),dice.uniform(.2,.6)) for _ in range(6)]
    for s in (-1,1):
        rows = []
        for k in range(11):
            t = k/10
            row = []
            for i,(p,q) in enumerate(zip(outer,inner)):
                along = (outer[min(i+1,n-1)]-outer[max(i-1,0)]).normalized()
                w = p-q
                up = along.cross(w).normalized()
                up = up if up.z < 0 else -up
                a = tau/2*t
                # A flat roll; its folds are deepest where the shade bends down.
                bend = 1+1.4*(1 if 18 < i < 34 else .25)
                fold = sum(h*sin(i*f*4+ph+s) for f,ph,h in waves)*bend*sin(a)*.55
                c = q+w*(.5+.5*cos(a)*-1)+up*((5.4+fold)*sin(a)**.7)
                row.append(Vector((s*c.x,c.y,c.z)))
            rows.append(row)
        skin(rows,shade_,True,None)
        # Its lower side goes in to the plate.
        under = [[Vector((s*q.x,q.y,q.z)) for q in inner],[Vector((s*(q.x-6),q.y+3,q.z+62)) for q in inner]]
        skin(under,hem,False,None)
        tube([Vector((s*q.x,q.y,q.z-.8)) for q in inner],1.5,hem,8)
        for i in range(2,n-2):
            for t in (.2,.7):
                c = outer[i].lerp(inner[i],.86).lerp(outer[i+1].lerp(inner[i+1],.86),t)
                d = outer[i].lerp(inner[i],.86).lerp(outer[i+1].lerp(inner[i+1],.86),t+.22)
                off = Vector((0,-.4,-4.2))
                rod(tuple(Vector((s*c.x,c.y,c.z))+off),tuple(Vector((s*d.x,d.y,d.z))+off),.38,crest,5)
        # Roof: the outer edge moved on, drawn in and let down to the foot of the windscreen.
        top = outer[:n-14]
        roof = []
        for d,k,fall in ((0,1,0),(24,1.0,2),(110,.98,16),(210,.94,34),(320,.86,58),(420,.75,86),(510,.58,118),(560,.40,144)):
            line_ = [Vector((0,top[0].y,top[0].z))]+top
            roof.append([Vector((s*p.x*k,p.y+fall,p.z+d+(top[0].z-p.z)*min(1,d/160))) for p in line_])
        skin(roof,hood,True,Vector((0,-1,-.2)))
        for r in (2,4):
            seam = [p+Vector((0,-.8,0)) for p in roof[r][1:-1]]
            tube(seam,1.1,shroud,6)
            for p in seam[1::4]:
                dome(p+Vector((0,-.4,-6)),Vector((0,-1,0)),3.2,steel,.4,12)
        # Outer side of the leg, down to the cover of the sill.
        leg = outer[n-16:]
        skin([[Vector((s*p.x,p.y,p.z)) for p in leg],[Vector((s*(p.x+16),p.y+4,p.z+40)) for p in leg],[Vector((s*(p.x+22),p.y+30,p.z+130)) for p in leg]],hood,True,None)


# --- Head-up display ---------------------------------------------------------------------------------
# Right half of the glass, from the middle of its top to the middle of its foot.
PANE = [(0,-88),(30,-87),(60,-83.4),(98,-72.5),(103,-70),(124.6,-49),(127,-44.6),(131.6,-14),(136,22),(105,90),(0,90)]


def tipped(x, y, d=0):
    """A point of the glass, `d` behind it, in the frame of the panel."""
    c, s = cos(-RAKE), sin(-RAKE)
    return Vector((x,EYE_Y+y*c+d*s,FAR-y*s+d*c))


def combiner():
    half = [tuple(p)[:2] for p in smooth([Vector((*p,0)) for p in PANE[:3]],4)]+PANE[3:]
    outline = [(-x,y) for x,y in half[-2:0:-1]]+half
    with leaned(EYE_Y,FAR,-RAKE):
        Z, Y = FAR, EYE_Y
        slab_of([(x,Y+y) for x,y in outline],Z-1.6,Z+1.6,glass)
        top = [p for p in outline if p[1] < 23]
        n = len(top)
        out = []
        for i in range(n):
            a, b = Vector(top[max(i-1,0)]), Vector(top[min(i+1,n-1)])
            u = (b-a).normalized()
            out.append(Vector((u.y,-u.x)))
        # Thin pale strip over its edge.
        row = lambda grow, d: [(p[0]+o.x*grow,Y+p[1]+o.y*grow,Z+d) for p,o in zip(top,out)]
        shape = [row(-1.4,-1.7),row(-1.2,-3.2),row(1.4,-3.5),row(2.2,-2.7),row(2.2,3.4),row(-1.2,3.4),row(-1.4,1.7)]
        for a,b in zip(shape,shape[1:]):
            first = len(verts)
            verts.extend(a+b)
            for j in range(n-1):
                face_ids((first+n+j,first+n+j+1,first+j+1,first+j),posts,True)
    # Arms from the corners of the up-front panel to the clamps.
    for s in (-1,1):
        foot = Vector((s*106,96,UP_Z+30))
        path = [foot,tipped(s*108,84,3),tipped(s*122,56,2.4),tipped(s*137,24,1.4)]
        n = len(path)
        rings_ = []
        for i,p in enumerate(path):
            d = (path[min(i+1,n-1)]-path[max(i-1,0)]).normalized()
            u = (Vector((0,0,-1))-d*-d.z).normalized()
            v = d.cross(u)
            t = i/(n-1)
            rings_.append([p+u*(4.6-1.2*t)*cos(k*tau/14)+v*(3.8-1.1*t)*sin(k*tau/14) for k in range(14)])
        solid(rings_,arms,True)
        # Clamp with its screw, and the bracket at the foot.
        clamp = tipped(s*138,23)
        with leaned(clamp.y,clamp.z,-RAKE):
            case(clamp.x,clamp.y,8.6,13,2.4,clamp.z-6.4,clamp.z+6.4,arms,1.4)
            head(clamp.x+s*.6,clamp.y+1.6,clamp.z-6.4,2.3,alloy)
        rod((clamp.x+s*3,clamp.y+2,clamp.z),(clamp.x+s*8.4,clamp.y+2,clamp.z),2.8,steel,14)
        solid([[(s*x,y,z) for y,z in ((92,UP_Z+20),(90,UP_Z+42),(116,UP_Z+44),(116,UP_Z+16))] for x in (103,111)],panel)
        rod((s*110,103,UP_Z+30),(s*114,103,UP_Z+30),4.6,steel,6)
        rod((s*114,103,UP_Z+30),(s*117,103,UP_Z+30),2.6,alloy,14)


def projector():
    """What lies behind the up-front panel: the lens in its trough and the deck."""
    slab = lambda x0, x1, y0, y1, z0, z1, coat: solid([[(x,y,z) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))] for z in (z0,z1)],coat)
    slab(-100,100,124,200,722,830,boot)
    slab(-84,84,122.6,125,734,816,shroud)
    rod((0,121.4,775),(0,125,775),38,lens,48)
    for s in (-1,1):
        slab(min(s*88,s*98),max(s*88,s*98),118,125,726,826,charcoal)
        for z in (742,808):
            dome(Vector((s*93,118,z)),Vector((0,-1,0)),2.6,steel,.5,12)
    slab(-118,118,134,146,830,930,hood)


board()
upfront()
shade()
projector()
combiner()

build('Gripen instruments', 'models/interior/gripen_front.glb', 'Gripen', (-.55,-.95), lit=True)

"""F-22A front: black shield with its blue edge, keypad, two small and three large displays, a
fourth on the pedestal, warning lights, and the head-up display in its arch.

Run from repo root in Blender. Coordinates are those of front_kit.py. The board with the displays
is drawn flat and then leans back about HINGE; so do the keypad, the pedestal and the arch about
their own middles.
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

for coat,rgb in [(frame,'5b5e62'),(rim,'5c5f62'),(screw,'6e6c68'),(panel,'3a3b3e'),(hood,'343334'),(boot,'2b2c2e'),(black,'2c2d30'),(face,'131416'),
        (key,'8f9296'),(alloy,'b0b0ac'),(caution,'8b641f'),(red,'b5301f'),(yellow,'cf9a1e'),(white,'dfe0da')]:
    recolor(coat,rgb)
steel = paint('Phosphate', '6a6c6e', .11, .5, .42)
pale = paint('Knobs', 'b9b9b4', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0b0b0c', .02, .0, .95)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)
dark_key = paint('Legend caps', '2f3134', .1, .0, .5)
snow = paint('White keys', 'babbb7', .1, .0, .5)
line_ = paint('Pane edge', '8b8d8f', .08, .1, .5)
posts = paint('Combiner posts', '37383a', .05, .2, .5)
binding = paint('Trim', '181a1e', .05, .0, .9)
tan = paint('Primer', '9a8f72', .05, .0, .8)
lens = paint('Flood lens', '6b6f70', .1, .0, .3)
bay = paint('Unit frame', '45474a', .11, .2, .55)
wire = paint('Side panels', '26282a', .05, .0, .6)
plate_ = paint('Phosphor', '15201a', .05, .0, .3)
tape = paint('Canvas', '3b3b3a', .02, .0, .95)
RED, AMBER = 'd8452c', 'd8902a'

HINGE, PANEL, LEAN = 372, 640, radians(14)
KEYPAD, REACH, SLOPE = 173, 572, radians(14)
FOOT, NEAR, REST = 622, 500, radians(24)
GLASS, FAR, RAKE = -1, 606, radians(12) # Middle of the combiner; its top leans toward the pilot.


# --- Small parts --------------------------------------------------------------------------------
def right_way(points):
    return points if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) > 0 else points[::-1]


def case(x, y, w, h, corner, near, far, color, edge=1.8, arcs=True):
    """Block with turned corners and a broken front edge."""
    rows = []
    for inset, z in ((edge,near),(edge*.3,near+edge*.3),(0,near+edge),(0,far)):
        c = [max(r-inset,.4) for r in (corner if isinstance(corner,(tuple,list)) else (corner,)*4)]
        rows.append([(*p,z) for p in right_way(ringed(x,y,w-2*inset,h-2*inset,c,4,arcs))])
    loft(rows,color)


def hoop(x, y, w, h, corner, wide, near, deep, color):
    """Raised line around a glass."""
    outer, inner = ringed(x,y,w+2*wide,h+2*wide,corner+wide,5), ringed(x,y,w,h,corner,5)
    collar(outer,inner,near,near+deep,color)


def cap_(x, y, z, a=12.6, b=None, deep=3.4, color=None):
    """White key, a little dished, in its dark well."""
    b = b or a
    color = snow if color is None else color
    case(x,y,a+2.6,b+2.6,2,z-.35,z+2,shroud,.3)
    rows = []
    for t,d in ((0,-1),(0,deep-.9),(.5,deep-.25),(1.3,deep),(2.6,deep-.35)):
        rows.append([(*p,z-d) for p in right_way(ringed(x,y,a-2*t,b-2*t,max(1.6-t*.4,.4),3))])
    loft(rows[::-1],color)


def dial_knob(x, y, z, angle=0, r=6.4, long=13):
    """Black ribbed knob with a white cap and pointer."""
    disc(x,y,z-1,r+2,shroud,2)
    rows = []
    n = 18
    for d,k,deep in [(long,.80,0),(long-1,.90,.03),(long*.5,.97,.10),(1.5,1.06,.10),(0,1.10,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,boot)
    disc(x,y,z-long-.7,r*.72,snow,1.2)
    u, v = way(angle)
    a = Vector((x+u*r*.4,y+v*r*.4))
    b = Vector((x+u*r*1.02,y+v*r*1.02))
    line(*a,*b,z-long-.9,snow,1.7)
    rod((*b,z-long+.4),(x+u*r*1.14,y+v*r*1.14,z-2),.8,snow,6)


def head(x, y, z, r=2.1):
    phillips(x,y,z,r,screw)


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


# --- Displays -------------------------------------------------------------------------------------
KEY = 12.8


def leader(x0, y0, x1, y1, near):
    """White line from a key over the frame to the edge of the glass."""
    k = Vector((x0,y0)).lerp(Vector((x1,y1)),.42)
    line(x0,y0,*k,near-.35,snow,.85)
    line(*k,x1,y1,near-1.35,snow,.85)


def display(name, x, y, w, h, glass, near, corner=8, arcs=True, rows=(True,True), pitch=22.4, knobs=(-1,1), sides=None, words=('BRT','CON')):
    """Black case with a pale line around its glass and white keys on every side. Everything is
    flat on its front; `rows` tells the keys above and below, `sides` the middle of the others."""
    a, b = glass if isinstance(glass,tuple) else (glass,glass)
    case(x,y,w,h,corner,near,near+34,panel,2.2,arcs)
    hoop(x,y,a+3.4,b+3.4,7,1.9,near-1,2.4,line_)
    case(x,y,a+3.6,b+3.6,7,near-.2,near+1,shroud,.2)
    screen(name,x,y,near-.45,a,b,crt)
    u, v = (a+w)/4+.6, (b+h)/4+.4
    for i in range(-2,3):
        for t,wanted in zip((-1,1),rows):
            if wanted:
                cap_(x+i*pitch,y+t*v,near,KEY)
                leader(x+i*pitch,y+t*(v-7.6),x+i*pitch,y+t*(b/2+.5),near)
        if sides is not None:
            for t in (-1,1):
                cap_(x+t*u,y+sides+i*pitch,near,KEY)
                leader(x+t*(u-7.6),y+sides+i*pitch,x+t*(a/2+.5),y+sides+i*pitch-1.6,near)
    for t,word in zip(knobs,words):
        if t:
            dial_knob(x+t*(u-.4),y+(sides or 0)-3.45*pitch,near,-40*t if t < 0 else 38)
            label(x+t*(u-.4),y+(sides or 0)-3.45*pitch+13,near,word,2.6,white)
    return u, v


def board():
    with leaned(HINGE,PANEL,LEAN):
        Z, Y = PANEL, HINGE
        # Sheet behind the cases, with its ribs and what is screwed to it.
        slab_of([(-330,Y-262),(330,Y-262),(366,Y-236),(386,Y+128),(-386,Y+128),(-366,Y-236)],Z+20,Z+26,shroud)
        for s in (-1,1):
            slab_of([(s*134,Y-258),(s*330,Y-258),(s*364,Y-234),(s*380,Y+122),(s*134,Y+122)],Z+9,Z+20,bay)
            case(s*368,Y+4,8,234,1,Z-2,Z+12,panel,.8)
            for v in (-86,-30,26,84):
                head(s*368,Y+v,Z-2,2)
        # Main display: the lower corners of its case are cut.
        u, v = display('MAIN',0,Y,270,266,203.2,Z-18,(8,8,34,34),False,(True,True),27.6,sides=16)
        for s in (-1,1):
            for a,b in ((s*127,Y-126),(s*96,Y+126),(s*128,Y+88)):
                head(a,b,Z-18,2.2)
            head(s*41.4,Y+126,Z-18,1.9)
        # Left and right displays.
        for s,name in ((-1,'LEFT'),(1,'RIGHT')):
            x = s*249
            display(name,x,Y+2,226,232,158.8,Z,8,sides=14)
            for a in (-1,1):
                for b in (-1,1):
                    head(x+a*106,Y+2+b*109,Z,2.1)
            # Small display above, with three keys below its glass.
            y = Y-187
            case(x,y,226,132,(26,8,6,6) if s < 0 else (8,26,6,6),Z,Z+30,panel,2.2)
            g = x+s*7
            hoop(g,y-12,131.4,95.4,7,1.9,Z-1,2.4,line_)
            case(g,y-12,131.6,95.6,7,Z-.2,Z+1,shroud,.2)
            screen('UPPER '+name,g,y-12,Z-.45,128,92,crt)
            for i in (-1,0,1):
                cap_(g+i*23,y+51,Z,KEY)
                leader(g+i*23,y+43.4,g+i*23,y+34.4,Z)
            for t,word in ((-1,'BRT'),(1,'CON')):
                dial_knob(g+t*62,y+50,Z,-40 if t < 0 else 40)
                label(g+t*48,y+57,Z,word,2.6,white)
            for a,b in ((-96,-54),(100,-54),(-100,56),(102,56)):
                head(x+s*-a*.98,y+b,Z,2.1)


# --- Keypad ----------------------------------------------------------------------------------------
KEYS = ['COM1','COM2','NAV','STPT','IFF','ALT','HUD','OTHR','DVR']


def half(v):
    """Half width of the keypad at a height from its middle."""
    return 146-21*(v+67)/134


def wheel(x, y, z, h, turn):
    """Ivory thumbwheel in its slot."""
    with rolled(x,y,turn):
        case(x,y,13,h+5,2,z-.8,z+2,shroud,.4)
        R = h*.62
        deep = R*cos(.92)
        rod((x-4.6,y,z+deep-2),(x+4.6,y,z+deep-2),R*.95,pale,48)
        n = int(h/2.6)
        for j in range(n):
            a = (j-(n-1)/2)*1.7/n
            first = len(verts)
            box(0,0,-.4,9.6,1.45,3,snow,.3,bevel=.4)
            c, d = cos(a), sin(a)
            for q in range(first,len(verts)):
                p = verts[q]
                verts[q] = (x+p[0],y+R*sin(a)+p[1]*c-p[2]*d,z+deep-2-R*cos(a)+p[2]*c+p[1]*d)


def keypad():
    with leaned(KEYPAD,REACH,SLOPE):
        Z, Y = REACH, KEYPAD
        outline = rounded([(-half(-67),Y-67),(half(-67),Y-67),(half(67),Y+67),(-half(67),Y+67)],5,4)
        casting(outline,Z,62,panel,2.2)
        # The unit behind it, its mount and the cables that hang from it.
        slab_of([(-124,Y-60),(124,Y-60),(98,Y+52),(-98,Y+52)],Z+60,Z+104,bay)
        for s in (-1,1):
            rod((s*104,Y+34,Z+66),(s*104,Y+34,Z+100),13,black,24)
            rod((s*104,Y+34,Z+62),(s*104,Y+34,Z+68),9,steel,6)
            pipe([(s*88,Y+44,Z+92),(s*96,Y+66,Z+84),(s*120,Y+78,Z+98),(s*138,Y+64,Z+110)],4.4,wire)
            for v in (-59,59):
                head(s*(half(v)-6.4),Y+v,Z,2.3)
        top = Y-50
        for i,word in enumerate(KEYS):
            x = (i-3.65)*28.4
            cap_(x,top,Z,20.4,18.6,4)
            label(x,top,Z-4.05,word,5 if len(word) < 4 else 4.5,shroud)
        def rocker(x, y, words_, tall_=29):
            cap_(x,y,Z,12.8,tall_,4)
            for d,word in zip((-1,1),words_):
                if word:
                    label(x,y+d*tall_*.25,Z-4.05,word,4.2,shroud)
                else:
                    plate(right_way([(x-3,y+d*4),(x+3,y+d*4),(x,y+d*10)]),Z-4.2,.4,shroud)
        rocker(-126.5,Y-47,(None,None),25)
        rocker(98,Y-19,('A/P',''),18)
        rocker(98,Y+4,('MRK',''),18)
        rocker(95,Y+41,(None,None))
        # Scratch line, options with a round key each.
        def window(name, x, y, w):
            case(x,y,w+3.4,15.6,1.4,Z-1.2,Z+1,boot,.7)
            case(x,y,w+.6,12.8,.8,Z-1.4,Z,shroud,.2)
            screen(name,x,y,Z-1.7,w,12.2,crt)
        window('ROW0',-67,Y-26,84)
        for i in range(5):
            y = Y-27+i*20.3
            window('ROW%d' % (i+1),43,y,82)
            lathe(-13,y,[(9.4,Z+.4),(9.6,Z-1),(8.8,Z-1.6),(8.5,Z+.4)],line_,28)
            lathe(-13,y,[(.05,Z-3.8),(5.6,Z-4),(7.3,Z-3.4),(7.6,Z)],snow,28)
            plate(right_way([(-16,y-2.6),(-16,y+2.6),(-8.6,y)]),Z-4.3,.4,shroud)
        for i,word in enumerate(['1','2','3','4','5','6','7','8','9','CLR','0','UNDO']):
            x, y = (-93,-65.6,-38.4)[i%3]+(2 if i%3 == 0 else 0), Y-6+i//3*19.8
            cap_(x,y,Z,21.6,16.6,4)
            label(x,y,Z-4.05,word,9 if len(word) == 1 else 4.6,shroud)
        for s in (-1,1):
            lean_ = s*radians(8.9)
            for v,title,top_,low in ((-8,'COM1' if s < 0 else 'HUD','MAX','MIN' if s < 0 else 'OFF'),(35,'COM2' if s < 0 else 'ICP','MAX','MIN' if s < 0 else 'OFF')):
                x = s*(half(v)-9.6)
                wheel(x,Y+v,Z,33,lean_)
                label(x-s*11.6,Y+v-14,Z,top_,2.9,white)
                label(x-s*11.6,Y+v+14,Z,low,2.9,white)
                label(x-s*10,Y+v,Z,title,3,white,lean_-s*tau/4)
        for x in (-40,40):
            head(x,Y+63.4,Z,2)


# --- Shield --------------------------------------------------------------------------------------
LIP = [(150,97),(270,97),(296,108),(314,130),(334,190),(366,330),(380,400),(366,448)]


def lip(i, n):
    """How far the edge is: it goes away from the pilot at its foot."""
    return 585+17*(i/(n-1))**1.5


def shield():
    dice = random.Random(22)
    for s in (-1,1):
        path = rounded(LIP,26,7,False)
        n = len(path)
        rows, band = [], []
        for i,p in enumerate(path):
            a, b = Vector(path[max(i-1,0)]), Vector(path[min(i+1,n-1)])
            along = (b-a).normalized()
            out = Vector((along.y,-along.x))
            z = lip(i,n)
            q = Vector(p)
            put = lambda o,h: (s*(q+out*o).x,(q+out*o).y,z+h)
            back = 110-36*max(0,(i/(n-1)-.7)/.3)
            rows.append([put(o,h) for o,h in [(-7.4,back),(-7.4,6),(-6.8,2),(-5,.6),(-2,.6),(-.4,2),(0,6),(0,back)]])
            band.append([put(o,h) for o,h in [(-8.4,9),(-8.5,3),(-7.6,-.4),(-5.4,-1.9),(-2.4,-1.9),(-.2,-.4),(.9,3),(1,9.5)]])
        solid(rows,hood,True)
        solid(band,binding,True)
        # Hands wore the cloth of the edge down to black in places.
        def worn_place(d):
            i = min(n-2,int(abs(d.gauss(0,1))*n*.2)+d.choice([0,int(n*.3),int(n*.55)]))
            a, b = Vector(path[max(0,i)]), Vector(path[max(0,i)+1])
            along = (b-a).normalized()
            out = Vector((along.y,-along.x))
            p = a.lerp(b,d.random())-out*(3.9+d.uniform(-1.5,1.5))
            return s*p.x, p.y, d.uniform(1.2,3.4), atan2(along.y,s*along.x)
        first = len(verts)
        scuffs(dice,150,worn_place,0,hood,(.4,1.3))
        for q in range(first,len(verts)):
            x, y, _ = verts[q]
            near = min(range(n),key=lambda i: hypot(path[i][0]-abs(x),path[i][1]-y))
            verts[q] = (x,y,lip(near,n)-2.05)
        # Roof: it falls a little toward the nose, and its edge turns down to the rails.
        cross = [(0,-4),(150,-4)]+[(p[0]-3,p[1]-98) for p in path if p[0] > 160 and p[1] < 204][::3]
        stations = [(604,1,0),(690,1,8),(820,.97,30),(960,.80,56),(1080,.56,84),(1150,.36,112)]
        skin([[Vector((s*x*k,97+y+d,z)) for x,y in cross] for z,k,d in stations],hood,True,Vector((0,-1,-.2)))
        # Screws along it, and the louvre that lets warm air out.
        for z in range(630,1000,46):
            k = 1 if z < 690 else .985 if z < 820 else .97-.17*(z-820)/140
            d = 8*(z-604)/86 if z < 690 else 8+22*(z-690)/130 if z < 820 else 30+26*(z-820)/140
            dome(Vector((s*254*k,93.8+d,z)),Vector((0,-1,0)),3.4,screw,.4,12)
        # Two short louvres inside the wing of the shield.
        for v0,v1 in ((205,246),(254,295)):
            place = lambda v,h,o: (s*(334+(v-190)*.2286-7.4-o),v,592+h)
            for a,b in ((v0,v1),):
                rows = [[place(v,h,o) for v,h in ((a,8),(a,62),(b,62),(b,8))] for o in (0,3.4)]
                solid(rows,black)
                for k in range(3):
                    h0 = 14+k*16
                    solid([[place(v,h,o) for v,h in ((a+4,h0),(a+4,h0+11),(b-4,h0+11),(b-4,h0))] for o in (3.4,3.9)],shroud)
        # Map light on its stalk under the roof.
        x, y, z = s*262, 124, 606
        rod((x,102,z+6),(x,y-6,z+6),5,steel,14)
        ball_ = Vector((x,y,z+4))
        aim = Vector((s*-.10,.55,.83)).normalized()
        rod(tuple(ball_-aim*13),tuple(ball_+aim*7),10.6,black,28)
        for k in range(5):
            c = ball_-aim*(11-k*3.4)
            rod(tuple(c-aim*.7),tuple(c+aim*.7),11.4,boot,28)
        rod(tuple(ball_+aim*7),tuple(ball_+aim*15),10.6,black,28,8.6)
        rod(tuple(ball_+aim*15),tuple(ball_+aim*15.6),7.6,lens,24)
        ring(x,y,z-9.8,8,2.6,steel,1,24)
        disc(x,y,z-10,3,shroud,1)
        # Warning lights, two in a grey housing on their bracket.
        x, y, z = s*191, 117, 600
        case(x,y,68,23.4,4,z,z+22,frame,1.6)
        box(x,y-11,z+4,50,6,16,frame,1)
        box(x-s*38,y-2,z+6,10,16,12,tan,1.4,bevel=1)
        for t in (-1,1):
            head(x+t*31.2,y+8.6,z,1.4)
        pair = (('FIRE L','ENG FIRE\nLEFT'),('FIRE R','ENG FIRE\nRIGHT')) if s < 0 else (('AMAD FIRE','APU\nFIRE'),(None,'MASTER\nCAUTION'))
        for t,(name,words_) in zip((-1,1),pair):
            a = x+t*14.8
            case(a,y,27.6,19.6,1.4,z-3,z+2,red,1)
            case(a,y,23.6,15.6,.8,z-3.4,z,shroud,.3)
            case(a,y,22.2,14.2,.8,z-3.9,z,dark_key,.5)
            label(a,y,z-4,words_,4.2,lamp(name,RED) if name else caution)
    # What closes the gap between the wings, over the keypad.
    slab_of([(-162,103),(162,103),(162,113),(-162,113)],591,740,shroud)


# --- Pedestal ------------------------------------------------------------------------------------------
def pedestal():
    with leaned(FOOT,NEAR,REST):
        Z, Y = NEAR, FOOT
        display('CENTRE',0,Y,214,226,158.8,Z,8,sides=14)
        for a in (-1,1):
            for b in (-1,1):
                head(a*100,Y+b*106.6,Z,2.1)
        # Blank plate below it.
        case(0,Y+150,206,66,3,Z+6,Z+30,panel,1.6)
        heads(0,Y+150,Z+6,95,26,2.4)
        label(0,Y+146,Z+6,'CIRCUIT BREAKERS\nBEHIND THIS PANEL',4.4,ivory)
        tank = [(-107,Y-116),(107,Y-116),(107,Y+190),(-107,Y+190)]
        slab_of(tank,Z+16,Z+40,panel)
    # Column under it down to the floor, and the sloped shelf below the main display.
    foot = lambda y: NEAR-(y-FOOT)*sin(REST)/cos(REST)
    for s in (-1,1):
        side = [(foot(505)+14,505),(foot(800)+20,800),(foot(800)+40,1060),(760,1060),(700,500)]
        flat = [[(s*x,y,z) for z,y in side] for x in (107,101)]
        solid(flat,panel)
        for z,y in ((560,560),(536,640),(500,720),(640,540),(640,700)):
            dome(Vector((s*107,y,z)),Vector((s,0,0)),2.8,screw,.5,10)
        pipe([(s*112,530,628),(s*116,610,620),(s*112,760,640),(s*110,900,660)],4,wire)
        pipe([(s*114,524,650),(s*121,620,652),(s*114,760,668),(s*110,900,690)],5.6,wire)
        for y in (590,690):
            box(s*112,y,618,12,9,52,steel,1.4)
    solid([[(-107,y,z) for y,z in ((800,foot(800)+20),(800,foot(800)+30),(1060,foot(800)+50),(1060,foot(800)+40))],
        [(107,y,z) for y,z in ((800,foot(800)+20),(800,foot(800)+30),(1060,foot(800)+50),(1060,foot(800)+40))]],panel)
    shelf = [(497,602),(500,594),(517,548),(524,548),(540,600),(520,640)]
    solid([[(x,y,z) for y,z in shelf] for x in (-105,105)],panel)
    for x in (-88,-44,0,44,88):
        dome(Vector((x,508,572)),Vector((0,-.94,-.34)),2.4,screw,.5,10)


# --- Head-up display -----------------------------------------------------------------------------------
INNER = [(0,-99),(40,-99),(61,-92),(77,-77),(89,-57),(96.5,-35),(99,-12),(99,16),(96.5,42),(92,66),(86,84),(80,97)]
OUTER = [(0,-119),(38,-119),(71,-113),(93,-99),(107,-79),(116,-56),(121,-32),(124,-8),(126,20),(130,50),(136,78),(142,101)]


def arch():
    turn = lambda pts: [tuple(p) for p in smooth([Vector(p) for p in pts],4)]
    inner, outer = turn(INNER), turn(OUTER)
    both = lambda pts: [(-x,y) for x,y in pts[:0:-1]]+pts
    inner, outer = both(inner), both(outer)
    n = len(inner)
    with leaned(GLASS,FAR,-RAKE):
        Z, Y = FAR, GLASS
        def row(k, d, grow=0):
            """Points on the way from the inner edge to the outer one."""
            out = []
            for i in range(n):
                p, q = Vector(inner[i]), Vector(outer[i])
                c = p.lerp(q,k)+(q-p).normalized()*grow
                out.append((c.x,Y+c.y,Z+d))
            return out
        shape = [row(0,24),row(0,-10),row(0,-14,2),row(0,-15,4),row(1,-15,-4),row(1,-13.6,-1.2),row(1,-10,0),row(1,24,0)]
        for i in range(len(shape)-1):
            a, b = shape[i], shape[i+1]
            first = len(verts)
            verts.extend(a+b)
            for j in range(n-1):
                face_ids((first+j,first+j+1,first+n+j+1,first+n+j),posts,True)
        # Rubber strip around the glass, and the ends of the arch.
        tube([Vector(p) for p in row(0,-13.4,1.6)],2.1,boot,8)
        tube([Vector(p) for p in row(0,6,1)],2.4,shroud,8)
        for i in (0,n-1):
            solid([[r[i] for r in shape],[(x,y+6,z) for x,y,z in (r[i] for r in shape)]],posts)
        # Glass between them.
        pane = [(x,Y+y) for x,y in inner]
        slab_of(pane,Z+3,Z+5,glass)
        for s in (-1,1):
            # Hollow of the leg with its rib, screws and the step where the buffer ends.
            hollow = [(s*x,Y+y) for x,y in ((108,38),(120,42),(131,82),(133,95),(100,95),(104,70))]
            casting(hollow,Z-15.5,3,shroud,.3)
            for a,b in zip(hollow,hollow[1:]+hollow[:1]):
                rod((*a,Z-15.6),(*b,Z-15.6),1.4,posts,6)
            line(s*104,Y+70,s*131,Y+84,Z-15.9,posts,2.6)
            for x,y in ((110,-52),(112.6,-14),(113.6,20)):
                head(s*x,Y+y,Z-15,1.9)
            box(s*99.4,Y-31,Z-16.4,7,8,5,posts,1,bevel=.8)
            # Plate that carries the leg from behind.
            solid([[(s*x,Y+y,Z+d) for y,d in ((-34,20),(101,20),(101,128),(60,78))] for x in (118,126)],posts)
    # Foot: a bar across the front, the lens of the projector and the camera.
    case(0,103,284,9,2,FAR-44,FAR+30,posts,1.6)
    case(0,97,252,6,1.4,FAR-34,FAR+10,black,1.2)
    for x in (-128,-84,84,128):
        head(x,103,FAR-44,1.9)
    slab_of([(-84,99),(84,99),(84,103),(-84,103)],FAR+6,FAR+150,black)
    solid([[(-70,97.6,FAR+16),(70,97.6,FAR+16),(70,97.6,FAR+128),(-70,97.6,FAR+128)],[(-70,99,FAR+16),(70,99,FAR+16),(70,99,FAR+128),(-70,99,FAR+128)]],plate_)
    rod((0,99,FAR+14),(0,88,FAR+14),4.6,black,16)
    rod((0,86,FAR+4),(0,86,FAR+26),7.4,black,24)
    ring(0,86,FAR+3.4,6.4,2,steel,1,24)
    disc(0,86,FAR+3,3.6,shroud,1)


board()
keypad()
shield()
pedestal()
arch()

build('Raptor instruments', 'models/interior/raptor_front.glb', 'Raptor', (-.52,-.90), lit=True)

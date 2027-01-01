"""MiG-21bis front: the turquoise instrument panel in two boards with its white stripe, the scope deep in
its rubber hood, the two upper boards under their bent shields, the gunsight between them with its
leather pad and its glass, and the narrow pedestal between the legs.

Run from repo root in Blender. Coordinates are those of front_kit.py. Places on the panel were
solved from a picture whose dials had to come out round; see fishbed_shape.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Matrix

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import skin, tube
import canopy_kit
import viper_finish
import fishbed_shape as shape

front_kit.PRINTED = True
viper_finish.COATINGS.clear() # The game paints wear of its own: a grey sheet would only weigh.
def lean_bake(mesh, *finish):
    """Neighbours share their corners in the first UV set, which only the words need. The kit would
    give every face its own, and that doubles the file."""
    viper_finish.bake(mesh,*finish)
    layer = mesh.uv_layers['Surface'].data
    for loop_ in mesh.loops:
        p = mesh.vertices[loop_.vertex_index].co
        layer[loop_.index].uv = p.x+p.y*.31, p.z+p.y*.77


front_kit.bake = lean_bake

for coat,rgb in [(frame,'2a2c2e'),(rim,'5c5f63'),(screw,'5d5c57'),(panel,'2f3134'),(hood,'232527'),(boot,'1b1d1f'),(black,'1c1e20'),(face,'0d0f10'),
        (key,'35383a'),(alloy,'a9a8a2'),(red,'9c2018'),(yellow,'d09a18'),(white,'e4e4da'),(ivory,'cfd0c4'),(crt,'08130d')]:
    recolor(coat,rgb)
coat_ = paint('Cockpit enamel', shape.ENAMEL, .11, .06, .5) # The boards.
cap_ = paint('Side panels', shape.ENAMEL_LIGHT, .12, .05, .46) # Lamp caps, screws and newer plates.
deep_ = paint('Worn enamel', shape.ENAMEL_DEEP, .1, .06, .55)
unit_ = paint('Unit frame', '2c2e31', .09, .12, .46) # Black boxes and plates.
turned_ = paint('Turned bezel', '1b1d1f', .1, .15, .42)
pale = paint('Knobs', 'd9cfa8', .14, .05, .5)
chalk = paint('Ivory grips', 'e2e2d8', .16, .0, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
worn = paint('Machined edges', '9a9890', .10, .5, .4)
nickel = paint('Nickel', '8c8a82', .1, .5, .38)
brass = paint('Brass', '7d6a4c', .1, .6, .4)
guard = paint('Guards', shape.RED, .16, .05, .42)
seal = paint('Rubber', '191b1c', .05, .0, .7)
hide = paint('Leather', '34302c', .05, .0, .75)
gold = paint('Yellow tags', shape.YELLOW, .14, .05, .45)
dark = paint('Print on lights', '17191a', .02, .0, .6)
crimson = paint('Scale red', 'c02c22', .2, .0, .6)
amber_ = paint('Orange band', 'd8a81c', .2, .0, .6) # Yellow of the scales.
azure = paint('Scale blue', '2f8fd0', .2, .0, .6)
scratch = paint('Scuffs', shape.CHIP, .06, .2, .55)
graze = paint('Scuffs', '7d7f7b', .06, .3, .5) # On black.
cream = paint('White keys', 'd8d2ba', .16, .0, .5)
cord = paint('Braided sleeve', 'a3a294', .06, .0, .85)
wire = paint('Trim', '3d3128', .05, .0, .8)
orange = paint('Vermilion wheels', 'b5622a', .1, .05, .4)
paper = paint('White keys', 'c9c2a4', .1, .0, .8)
tape = paint('Scuffs', 'b3ab8c', .05, .0, .4)
mirror_ = paint('Lens', '5d7a52', .1, .2, .12)
pane = paint('Combiner', '6aa8a6', .04, .0, .2)
paint('Engraving', 'd6d6cc', .0, .0, .6)
paint('Padding', '26282a', .05, .0, .66)
line_ = named('Engraving')
GREEN, AMBER, RED, WHITE = '5ff08a', 'ffb03a', 'ff4a34', 'f4ead0'
Z = shape.PANEL
V = Vector


# --- Small parts ------------------------------------------------------------------------------------
def smooth(points, n=5):
    return canopy_kit.smooth([V((*p,0)) if len(p) == 2 else V(p) for p in points],n)


@contextmanager
def closer(k):
    """Draw at the distance of the panel, then bring it nearer along the lines of sight."""
    first, parts = len(verts), len(moving)
    yield
    verts[first:] = [tuple(c*k for c in v) for v in verts[first:]]
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        pivot = pivot.copy()
        pivot.translation *= k
        moving[i] = (name, pivot, start, end)


def domed(x, y, z=Z, r=2.7, color=None):
    """Slotted screw under the same paint as the board, its slot dark."""
    disc(x,y,z-.25,r*1.25,shroud,1)
    lathe(x,y,[(.05,z-1.7),(r*.6,z-1.6),(r*.92,z-1),(r,z+.2)],cap_ if color is None else color,16)
    box(x,y,z-1.8,r*1.5,r*.26,.3,shroud if color != screw else worn,angle=x*7+y*13)


def loop(points, z, w=.6, color=None):
    border(points,z,line_ if color is None else color,w)


def rub(points, z, n, seed, size=(.12,.42), closed=True, color=None):
    """Bright flakes along an outline."""
    dice = Random(seed)
    pairs = list(zip(points,points[1:]+(points[:1] if closed else [])))
    lengths = [hypot(c-a,d-b) for (a,b),(c,d) in pairs]
    for _ in range(n):
        (a,b), (c,d) = dice.choices(pairs,lengths)[0]
        t, turn = dice.random(), atan2(d-b,c-a)
        box(a+(c-a)*t,b+(d-b)*t,z-.05,dice.uniform(1,5),dice.uniform(*size),.08,scratch if color is None else color,angle=turn+dice.uniform(-.08,.08))


def scuffs(x0, y0, x1, y1, n, seed, z=Z, color=None):
    """Fine scratches that hands leave on a plate."""
    dice = Random(seed)
    for _ in range(n):
        box(dice.uniform(x0,x1),dice.uniform(y0,y1),z-.05,dice.uniform(.5,3.4),dice.uniform(.12,.4),.08,scratch if color is None else color,angle=dice.uniform(0,3))


def flakes(places, seed, z=Z, n=7):
    """Patches where the enamel has come off down to the primer."""
    dice = Random(seed)
    for x,y,r in places:
        for _ in range(n):
            a, d, k = dice.uniform(0,tau), dice.uniform(0,r), dice.uniform(.3,1)*r*.34
            m = 7
            ring_ = [(x+cos(a)*d*1.5+cos(i*tau/m)*k*dice.uniform(.6,1.4),y+sin(a)*d+sin(i*tau/m)*k*dice.uniform(.5,1.1)) for i in range(m)]
            plate(ring_,z-.07,.05,scratch if dice.random() < .7 else worn)


def plate_(points, z, deep=10, color=None, edge=1, chips=14, seed=1):
    color = unit_ if color is None else color
    casting(points,z,deep,color,edge)
    if chips:
        rub(points,z,chips,seed,color=graze if color == unit_ else scratch)


def tag(x, y, z, text, w, h, size, angle=0):
    """Engraved black plate, a little proud of the panel."""
    if angle:
        with rolled(x,y,angle):
            tag(x,y,z,text,w,h,size)
        return
    casting(ringed(x,y,w,h,.8,2),z-.8,1.4,black,.4)
    label(x,y,z-.8,text,size,white)


def cap(x, y, z=Z, long=15, r=5.4):
    """Edge lamp under its turquoise cap."""
    lathe(x,y,[(r*.3,z-long+.7),(r*.52,z-long+.6),(r*.58,z-long),(r*.86,z-long),(r,z-long+1),(r,z-5),(r*.9,z-4.4),(r*.9,z-3),(r*1.16,z-2.6),(r*1.2,z+.3)],cap_,22)
    disc(x,y,z-long+.9,r*.34,deep_,.4)
    arc(x,y,z-long-.05,r*.88,.3,-80+x,40+x,scratch)


def lampbar(x, y, r, z=Z, spread=46, long=15, screws=True):
    """Curved plate over a dial with a lamp at each end."""
    n = 14
    low = [(x+way(a)[0]*(r+1),y+way(a)[1]*(r+1)) for a in [-spread-9+(2*spread+18)*i/n for i in range(n+1)]]
    top = y-r-6
    wide = way(spread+9)[0]*(r+1)
    out = low+[(x+wide+5,low[-1][1]-3),(x+wide+4,top+4),(x+wide-2,top),(x-wide+2,top),(x-wide-4,top+4),(x-wide-5,low[0][1]-3)]
    plate(out[::-1] if sum(a*d-b*c for (a,b),(c,d) in zip(out,out[1:]+out[:1])) < 0 else out,z-2.2,2.6,cap_)
    rub(out[n+1:],z-2.2,9,round(x*3+y),(.12,.4),False)
    for s in (-1,1):
        cap(x+s*(wide-1),top+8.5,z-2.2,long)
    if screws:
        for s in (-1,1):
            domed(x+s*wide*.36,top+3.4,z-2.2,1.5)


def marks(x, y, R, z=Z, where=(0,90,180,270)):
    """Red strokes around a dial: they show when it has turned in its hole."""
    for a in where:
        u, v = way(a)
        line(x+u*(R+.6),y+v*(R+.6),x+u*(R+5.4),y+v*(R+5.4),z-.3,crimson,1)


def dial(x, y, r, z=Z, wide=5, bar=True, holes=True, rim_=None):
    """Round instrument: black flange with its screws, turned bezel, sunk face and glass."""
    if holes:
        for s,t in ((-1,1),(1,1)) if bar else ((-1,-1),(1,-1),(1,1),(-1,1)):
            domed(x+s*(r+wide)*.8,y+t*(r+wide)*.8,z)
    if bar:
        lampbar(x,y,r+wide,z)
    lathe(x,y,[(r+.4,z),(r+.7,z-5.6),(r+1.2,z-7.2),(r+wide*.5,z-7.6),(r+wide*.8,z-6.6),(r+wide,z-4),(r+wide+.2,z+1)],turned_ if rim_ is None else rim_,72)
    arc(x,y,z-7.7,r+wide*.55,.22,-70,60,graze)
    arc(x,y,z-7.7,r+wide*.6,.2,150,210,graze)
    disc(x,y,z-1,r+.8,face,1)
    disc(x,y,z-6.4,r+.8,clear,.2)
    return z-1.4


def pointer_(name, x, y, z, r, w=2.6, tail=.0, color=None, hub=.1, tip=.97):
    """Pointer with a sharp end and a black boss."""
    first = len(faces)
    plate([(x-w*.5,y+r*tail),(x+w*.5,y+r*tail),(x+w*.5,y-r*.76),(x,y-r*tip),(x-w*.5,y-r*.76)],z,.6,chalk if color is None else color)
    if hub:
        lathe(x,y,[(.05,z-1.2),(r*hub*.7,z-1.1),(r*hub,z-.5),(r*hub,z+.6)],turned_,20)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def tog(x, y, z=Z, lean=1, live=None, tip=None, long=19, side=0):
    """Steel toggle in its nut with a coloured sleeve."""
    lathe(x,y,[(2.4,z-2),(3.6,z-2.6),(4.3,z-1.8),(4.4,z+.2)],nickel,20)
    disc(x,y,z-1.5,2.8,shroud,1)
    first = len(faces)
    d, e = (0,0) if live else (-5*lean,5*side)
    tip = pale if tip is None else tip
    rod((x+e*.55,y+d*.55,z-long*.55),(x,y,z-1.2),1.5,nickel,12,1.7)
    rod((x+e,y+d,z-long),(x+e*.5,y+d*.5,z-long*.5),2.7,tip,16,2.3)
    lathe(x+e,y+d,[(.05,z-long-1.3),(1.5,z-long-1.1),(2.4,z-long-.4),(2.7,z-long+.3)],tip,16)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-2),first,len(faces)))


def flute(x, y, z, r, long, angle=0, n=16, color=None, mark=True, taper=.94, live=None):
    """Knurled knob, with a white mark on its end."""
    color = turned_ if color is None else color
    lathe(x,y,[(r*.8,z-1.4),(r*1.2,z-1),(r*1.28,z+.4)],boot,24)
    rows = []
    first = len(faces)
    if live:
        lathe(x,y,[(r*.5,z-.4),(r*.96,z-.4),(r*.98,z+.2)],color,24)
    for d,k,deep in [(long,.84*taper,0),(long-1,.96*taper,.03),(long-2,taper,.09),(2.4,1,.09),(1.2,.95,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,color)
    if mark:
        u, v = way(angle)
        line(x+u*r*.12,y+v*r*.12,x+u*r*.74,y+v*r*.74,z-long-.3,white,.9)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-long),first,len(faces)))


def lens(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.10,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


def jewel(x, y, z, r, color, tall=5, ring_=None):
    """Domed lamp in a ribbed black collar."""
    ring_ = turned_ if ring_ is None else ring_
    lathe(x,y,[(r*1.02,z-2),(r*1.1,z-4.4),(r*1.34,z-4.6),(r*1.5,z-3.6),(r*1.54,z+.3)],ring_,24)
    lathe(x,y,[(.05,z-tall-3),(r*.5,z-tall-2.7),(r*.86,z-tall-1.6),(r,z-3)],color,22)


def cased(x, y, z, r, color, long=16, sleeve=None):
    """Lamp at the end of a worn sleeve."""
    sleeve = turned_ if sleeve is None else sleeve
    lathe(x,y,[(r*.98,z-long+1),(r*1.06,z-long),(r*1.3,z-long),(r*1.36,z-long+1.4),(r*1.36,z-3),(r*1.6,z-2.6),(r*1.64,z+.3)],sleeve,24)
    for k in (4,6.4,8.8):
        if k < long-3:
            lathe(x,y,[(r*1.3,z-k-.5),(r*1.42,z-k),(r*1.3,z-k+.5)],sleeve,24)
    lathe(x,y,[(.05,z-long-2.6),(r*.5,z-long-2.4),(r*.86,z-long-1.2),(r,z-long+1)],color,22)


def mushroom(x, y, z, r, tall, color, word='', size=1.7):
    rod((x,y,z-tall),(x,y,z),r*.42,nickel,16)
    lathe(x,y,[(.05,z-tall-2.4),(r*.6,z-tall-2.3),(r*.92,z-tall-1.4),(r,z-tall-.2),(r*.94,z-tall+1.6),(r*.5,z-tall+2)],color,28)
    if word:
        label(x,y,z-tall-2.4,word,size,white)


def arched(w, h, n=9):
    """Outline with a round top."""
    return [(-w/2,h/2)]+[(-cos(i*tau/2/n)*w/2,-h/2+w/2-sin(i*tau/2/n)*w/2) for i in range(n+1)]+[(w/2,h/2)]


def cover(x, y, z, w, h, tall, color, angle=0):
    """Hinged cap over a button: round at its top, its lower end open."""
    with rolled(x,y,angle):
        pts = arched(w,h)
        rows = [[(x+a*k,y+(b-h/2)*q+h/2,z-d) for a,b in pts] for d,k,q in ((0,1,1),(tall*.55,.98,.97),(tall*.85,.88,.9),(tall,.66,.74))]
        loft(rows[::-1],color,True)
        rows = [[(x+a*k,y+(b-h/2)*q+h/2,z-d) for a,b in pts] for d,k,q in ((0,.9,.94),(tall*.5,.88,.9))]
        loft(rows[::-1],shroud,True,False)
        rod((x-w*.42,y-h*.5+2,z-2.4),(x+w*.42,y-h*.5+2,z-2.4),1.6,nickel,12)
        arc(x,y-h*.05,z-tall-.1,w*.2,.5,-60,60,chalk)


def letters(x, y, z, text, size, color):
    """Words that glow are drawn, not printed."""
    front_kit.PRINTED = False
    label(x,y,z,text,size,color)
    front_kit.PRINTED = True


def panes(x, y, z, items, w=27, h=11, gap=3.2):
    """A column of small windows: black glass whose words light up."""
    for i,(name,word,rgb) in enumerate(items):
        b = y+i*(h+gap)
        collar(ringed(x,b,w+4.4,h+3.4,1,2),ringed(x,b,w,h,.5,2),z-2.2,z,turned_,shroud,z-.6)
        box(x,b,z-.5,w+.4,h+.4,.4,black)
        letters(x,b,z-.7,word,3.3 if max(map(len,word.split('\n'))) < 9 else 2.8,lens(name,rgb,'2b332f'))
        rub(ringed(x,b,w+4,h+3,1,2),z-2.3,5,i*7+round(x),(.15,.5),color=graze)


def cable(points, r, color, n=6, sides=10):
    tube(smooth(points,n),r,color,sides)


# --- Boards ------------------------------------------------------------------------------------------
LEFT = [(-324,290),(-231,290),(-231,318),(-214,338),(-213,420),(-204,436),(-204,646),(-306,646),(-327,600)]
MAIN = [(-228.6,290),(326,290),(328,646),(-201.6,646),(-201.6,435),(-210.6,419),(-211.6,337),(-228.6,317)]


def boards():
    for i,(outline,n) in enumerate(((LEFT,80),(MAIN,110))):
        out = front_craft_rounded(outline,4)
        casting(out,Z,6,coat_,1)
        rub(out,Z,n,i+3,(.2,1))
    # Painted line that shows the pilot the middle of the panel.
    for y0,y1 in ((292,300),(330,361),(452,468),(553,566),(633,645)):
        box(-7,(y0+y1)/2,Z-.12,12,y1-y0,.1,cream)
    flakes([(-7,340,6),(-5,458,5),(-9,640,6),(-60,640,7),(150,641,9),(300,641,7),(-200,300,5),(-206,440,4),(-320,600,4),(206,300,5),(240,560,4),(30,600,6),(-320,520,4),(310,450,3)],5)
    for x,y in [(-318,340),(-222,352),(-318,430),(-218,470),(-318,532),(-214,548),(-318,612),(-214,620),(-262,640),(-196,334),(-196,372),(-200,420),(-196,470),(-92,352),(-86,430),(-84,470),
            (-190,620),(-92,620),(-74,470),(-78,556),(6,356),(20,395),(14,500),(20,560),(10,590),(196,362),(222,345),(232,438),(310,345),(314,438),(232,456),(316,545),(236,545),(224,640),(316,636),(156,598),(190,300),(206,300),(310,300),(52,610)]:
        domed(x,y,Z,2.5)
    scuffs(-322,294,324,642,170,12)
    # Braided cord around the lower edge.
    for a,b in ((-300,-205),(-198,-82),(82,326)):
        pts = [(a+(b-a)*i/8,649+(1.4 if i%2 else 0),Z-3) for i in range(9)]
        cable(pts,2.6,cord,3,8)
        for i in range(int((b-a)/7)):
            x = a+3.5+i*7
            box(x,649.4,Z-5.7,1.2,4.6,.3,dark,angle=.6 if i%2 else -.6)


def front_craft_rounded(outline, r):
    return rounded(outline,r,3)


# --- Flight instruments ------------------------------------------------------------------------------
# Every scale is a law from the reading to degrees clockwise from the top; flight/cockpit/fishbed.gd has the same.
MACH = table([(.6,8),(.8,42),(1,70),(1.2,95),(1.4,121),(1.6,149),(1.8,180),(2,207),(2.2,232),(2.4,258),(2.6,286),(2.8,315),(3,344)])
CLIMB = table([(-100,150),(-50,182),(-20,215),(0,270),(20,325),(50,358),(100,390)])
RADIO = table([(0,248),(20,275),(40,308),(60,338),(80,360),(100,380),(200,410),(300,432),(400,455),(600,478)])


def flight():
    # Airspeed: once round for a thousand kilometres an hour.
    x, y, r = -269, 386, 37.5
    d = dial(x,y,r)
    marks(x,y,42)
    speed = lambda v: v*36
    scale_marks(x,y,d,r-.4,speed,range(10),[i/10 for i in range(100) if i%10],1.1,white,.13)
    words(x,y,d,r*.72,speed,[(i,str(i)) for i in range(10)],6.6)
    label(x,y+11,d,'СКОРОСТЬ',3.6,white)
    label(x,y+17,d,'КМ/ЧАС ×100',2,ivory)
    pointer_('SPEED',x,y,d-2.4,r*.97,2.8,.24,None,.13)

    # Altimeter: hundreds of metres outside, kilometres inside.
    x, y, r = -266, 485, 37
    d = dial(x,y,r)
    marks(x,y,42)
    hundred = lambda v: v*36
    scale_marks(x,y,d,r-.4,hundred,range(10),[i/5 for i in range(50) if i%5],1.2,white,.14)
    words(x,y,d,r*.76,hundred,[(i,str(i)) for i in range(10)],6.4)
    high = lambda v: v*12
    ring(x,y,d-.1,r*.54,.5,ivory,.3,48)
    scale_marks(x,y,d-.1,r*.53,high,range(0,30,5),range(30),.7,ivory,.2)
    words(x,y,d-.1,r*.33,high,[(v,str(v)) for v in (5,10,15,20,25)],3.3,ivory)
    label(x,y-5,d-.1,'ВЫС',2,white)
    label(x,y+5,d-.1,'КМ',1.8,white)
    box(x,y+20.5,d-.2,17,4.6,.4,boot,.5)
    label(x,y+20.5,d-.3,'75 · 76 · 77',2.3,ivory)
    pointer_('KILOMETRES',x,y,d-1.6,r*.54,2.6,.2,ivory,0)
    pointer_('ALTITUDE',x,y,d-3,r*.97,2.6,.24,None,.12)
    flute(x-35,y+33,Z,5,12,0,16,None,False)

    # Height over the ground, with the mark of the dangerous one.
    x, y, r = -267, 582, 36
    d = dial(x,y,r)
    marks(x,y,41)
    scale_marks(x,y,d,r-.4,RADIO,[0,20,40,60,80,100,200,300,400,600],[5,10,15,25,30,35,50,70,90,120,140,160,180,250,350,500],1.1,white,.15)
    words(x,y,d,r*.66,RADIO,[(v,str(v)) for v in (0,20,40,60,100,200,300,400,600)],5)
    label(x,y+17,d,'МЕТРЫ',3,white)
    label(x,y+22.5,d,'ВЫСОТА',3,white)
    first = len(faces)
    plate([(x-2.4,y-r+1),(x+2.4,y-r+1),(x,y-r+6)],d-1,.5,amber_)
    moving.append(('Needle BUG',dial_frame(x,y,d-1),first,len(faces)))
    disc(x,y,d-.4,r*.3,shroud,.5)
    pointer_('RADIO',x,y,d-2.4,r*.96,2.8,.0,None,.2)

    attitude()
    compass()

    # Climb, turn and slip in one.
    x, y, r = -33, 407, 36
    d = dial(x,y,r)
    marks(x,y,41,Z,(90,270))
    scale_marks(x,y,d,r-.4,CLIMB,[-100,-50,-20,0,20,50,100],[s*v for s in (-1,1) for v in (4,8,12,16,26,32,38,44,60,70,80,90)],1.2,white,.13)
    words(x,y,d,r*.74,CLIMB,[(v,str(abs(v))) for v in (-100,-50,-20,0,20,50,100)],5)
    label(x-13,y-2,d,'ПОДЪЕМ',1.7,ivory)
    label(x-13,y+3.4,d,'СПУСК',1.7,ivory)
    label(x+17,y+1,d,'М/СЕК',2,ivory)
    arc(x,y+4,d-.2,r*.66,.9,-46,46,amber_)
    for a in (-46,-31,-15,0,15,31,46):
        u, v = way(a)
        line(x+u*r*.66,y+4+v*r*.66,x+u*r*.52,y+4+v*r*.52,d-.2,amber_,1)
    box(x,y+15,d-.4,28,6.6,.6,cream,3)
    first = len(faces)
    disc(x,y+15.4,d-1.4,2.7,shroud,.8)
    moving.append(('Needle BALL',dial_frame(x,y-30,d-1),first,len(faces)))
    for s in (-1,1):
        line(x+s*3.6,y+11.8,x+s*3.6,y+18.2,d-1.6,shroud,.5)
    pointer_('TURN',x,y+4,d-2.6,r*.68,3.4,.5,amber_,0)
    pointer_('CLIMB',x,y,d-4,r*.96,2.2,.34,None,.08)
    disc(x,y,d-5.4,3.4,chalk,.6)
    flute(x+1,y+r+9,Z,4.4,13,0,12,nickel,False)

    # Mach number.
    x, y, r = -35, 511, 35.5
    d = dial(x,y,r)
    marks(x,y,41,Z,(90,180,270))
    scale_marks(x,y,d,r-.4,MACH,[.6+.2*i for i in range(13)],[.6+.05*i for i in range(49) if i%4],1.1,white,.14)
    words(x,y,d,r*.72,MACH,[(.6+.2*i,'%g' % (.6+.2*i)) for i in range(13)],4.9)
    label(x,y-8,d,'М',5,white)
    label(x,y+12,d,'ЧИСЛО М',2.4,ivory)
    pointer_('MACH',x,y,d-2.4,r*.97,2.6,.24,None,.13)

    # Clock.
    x, y, r = -39, 609, 34
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.3,lambda v:v*6,range(0,60,5),range(60),1,white,.12)
    words(x,y,d,r*.74,lambda v:v*30,[(i,str(i)) for i in range(1,13) if i not in (6,12)]+[(12,'12'),(6,'6')],5)
    for k in (-1,1):
        ring(x,y+k*12.5,d-.1,8.6,.5,ivory,.3,30)
        scale_marks(x,y+k*12.5,d-.1,8.4,lambda v:v*6,range(0,60,15 if k > 0 else 10),range(0,60,5),.5,ivory,.24)
    label(x-15,y,d,'АЧС',2.4,ivory)
    pointer_('HOUR',x,y,d-1.6,r*.56,2.8,.16,None,0)
    pointer_('MINUTE',x,y,d-2.6,r*.88,2,.16,None,.12)
    needle('SECOND',x,y+12.5,d-1.2,7.6,.2,.8,ivory,.1)
    for s in (-1,1):
        rod((x+s*30,y+29,Z-12),(x+s*30,y+29,Z),4,guard if s < 0 else nickel,18,4.4)
        disc(x+s*30,y+29,Z-12.4,2.6,chalk,.4)

    # Volts.
    x, y, r = 19, 631, 12
    d = dial(x,y,r,Z,2.8,False,False)
    volt = lambda v: 238+v*6.2
    scale_marks(x,y,d,r-.2,volt,(0,10,20,30),(5,15,25),.7,white,.24)
    words(x,y,d,r*.56,volt,[(0,'0'),(10,'1'),(20,'2'),(30,'3')],3.4)
    label(x,y+7,d,'V×10',2,white)
    pointer_('BUS',x,y,d-1.6,r*.95,1.4,.2,None,.18)


def attitude():
    """Command and attitude indicator: the tape moves with the nose, and the aircraft on it banks."""
    x, y, R, r = -145, 397, 56, 46
    ears = [(x-52,y-10),(x-52,y-58),(x-47,y-63),(x+47,y-63),(x+52,y-58),(x+52,y-10)]
    n = 24
    ears += [(x+cos(i*tau/2/n)*(R+1),y+sin(i*tau/2/n)*(R+1)) for i in range(n+1)]
    plate_(ears,Z-2,4,unit_,.8,18,31)
    for s in (-1,1):
        for a,b in ((41,-45),(24,-56)):
            lathe(x+s*a,y+b,[(.05,Z-13),(3.6,Z-12.8),(4.8,Z-11.6),(5,Z-4),(5.6,Z-3.4),(5.8,Z-2)],turned_,20)
    lathe(x,y,[(R-6,Z-4),(R-5.4,Z-8),(R-4,Z-9.4),(R-1.6,Z-9.6),(R,Z-8),(R+.8,Z-5),(R+1,Z+1)],turned_,96)
    arc(x,y,Z-9.7,R-2.6,.3,-60,50,graze)
    screen('ATTITUDE',x,y-1,Z-2.6,50,78,shroud) # In front of the black plate.
    w, h = 46, 72
    hole = cut(x,y-1,w,h,7,7,3,3)
    k = len(hole)
    steps = 12 # Points between the corners, so that the ring around can be round.
    inner = []
    for (a,b),(c,d) in zip(hole,hole[1:]+hole[:1]):
        inner += [(a+(c-a)*i/steps,b+(d-b)*i/steps) for i in range(steps)]
    outer = []
    for a,b in inner:
        q = hypot(a-x,b-y+1)
        outer.append((x+(a-x)/q*(R-5.4),y+(b-y+1)/q*(R-5.4)))
    collar(outer,inner,Z-3.4,Z,black,shroud,Z-.6)
    q = Z-3.5
    for s in (-1,1): # Bank below the middle, as the shadow of the wing shows it.
        for a in range(0,61,5):
            u, v = way(s*(90+a))
            long = 5 if a%15 == 0 else 3
            line(x+u*(r+3-long),y+v*(r+3-long),x+u*(r+3),y+v*(r+3),q-.1,white,1 if a%15 == 0 else .7)
        for a in (15,30,45):
            u, v = way(s*(90+a))
            label(x+u*(r-7.6),y+v*(r-7.6),q,str(a),4.4,white)
        line(x+s*(R+1.6),y,x+s*(R+7),y,Z-.3,crimson,1.2)
    line(x,y-R+5,x,y-R+1,Z-9.8,crimson,1)
    for i in (-4,-3,-2,2,3,4): # Scales of the landing beams.
        disc(x+i*4.4,y-43,q-.1,.8,white,.2)
        disc(x-45.4,y+i*4.4,q-.1,.8,white,.2)
    ring(x,y-43,q-.1,2.6,.6,white,.2,20)
    ring(x-45.4,y,q-.1,2.6,.6,white,.2,20)
    for name,(a,b),(c,d),(e,f) in (('LOCALIZER',(x,y-43),(0,-70),(0,3.6)),('GLIDE',(x-45.4,y),(-70,0),(3.6,0))):
        first = len(faces)
        box(a,b,Z-4.6,1.4 if f else 7,7 if f else 1.4,.4,amber_)
        moving.append(('Needle '+name,dial_frame(a+c,b+d,Z-4.6),first,len(faces)))
    first = len(faces) # The aircraft seen from behind.
    for s in (-1,1):
        pts = [(x+s*a,y+b) for a,b in ((3.6,0),(13,4.4),(25,7.4),(36,3.4),(45,0))]
        for p,q_ in zip(pts,pts[1:]):
            line(*p,*q_,Z-5.2,chalk,1)
    ring(x,y,Z-5.4,4.4,.9,chalk,.4,30)
    moving.append(('Needle BANK',dial_frame(x,y,Z-5.2),first,len(faces)))
    for name,lay in (('COURSE',(x,y-90)),('SINK',(x-90,y))): # Needles of the director.
        first = len(faces)
        if name == 'COURSE':
            box(x,y+2,Z-6.2,1,62,.3,amber_)
        else:
            box(x+2,y,Z-6.4,62,1,.3,amber_)
        moving.append(('Needle '+name,dial_frame(*lay,Z-6.2),first,len(faces)))
    disc(x,y,Z-8,R-5.4,clear,.2)
    # Slip tube on its black bracket, and the caging button.
    b = y+63
    plate_(rounded([(x-58,y+44),(x-44,b-8),(x-26,b-9),(x+26,b-9),(x+34,b-4),(x+32,b+7),(x-34,b+7),(x-50,b+4),(x-60,b-6)],3,3),Z-1.6,3,unit_,.6,10,12)
    bend = [(x+a,b-1+a*a*.0032) for a in range(-23,24,2)]
    plate([(p,q-4.2) for p,q in bend]+[(p,q+4.2) for p,q in bend[::-1]],Z-3.4,2,cream)
    first = len(faces)
    disc(x,b-.6,Z-4,3.9,shroud,.6)
    moving.append(('Needle SLIP',dial_frame(x,b-58,Z-3.6),first,len(faces)))
    for s in (-1,1):
        line(x+s*5,b-5,x+s*5,b+3.6,Z-4.6,shroud,.6)
    cased(x-49,y+56,Z-1.6,4.6,lens('GYRO',RED,'6a1512'),9)
    label(x-45,y+45.6,Z-1.6,'АРРЕТИР',2.6,white,radians(38))
    # Setting knob of the pitch scale.
    lathe(-99,457,[(.05,Z-14),(4,Z-13.8),(5.4,Z-12.8),(6,Z-10),(6.4,Z-3),(8,Z-2.4),(8.2,Z)],turned_,28)
    arc(-99,457,Z-14.1,3.2,.8,-120,80,chalk)


def compass():
    """Course indicator: a card with the heading, the arrow to the beacon and the broad needle of the course set."""
    x, y, r, R = -145, 531, 47, 62
    lathe(x,y,[(r+8.6,Z),(r+9,Z-6),(r+9.8,Z-7.8),(R-3,Z-8.2),(R-.6,Z-6.8),(R,Z-4),(R+.2,Z+1)],turned_,96)
    arc(x,y,Z-8.3,R-4,.3,-70,40,graze)
    disc(x,y,Z-1,r+9.2,face,1)
    marks(x,y,R)
    d = Z-1.4
    for a in range(0,360,30): # Fixed marks around the card.
        u, v = way(a)
        plate([(x+u*(r+8)-v*-1.8,y+v*(r+8)-u*1.8),(x+u*(r+8)-v*1.8,y+v*(r+8)+u*1.8),(x+u*(r+3),y+v*(r+3))],d-.3,.2,white if a%90 else amber_ if a == 0 else white)
    first = len(faces)
    disc(x,y,d-.5,r+1.6,black,.4)
    turn = lambda v: v*10
    scale_marks(x,y,d-.7,r+1,turn,range(36),[i+.5 for i in range(36)],1,white,.13)
    for i in range(12):
        u, v = way(i*30)
        label(x+u*r*.74,y+v*r*.74,d-.7,str(i*3),5,white,radians(i*30))
    ring(x,y,d-.7,r*.56,.4,ivory,.1,60)
    for i in range(1,5):
        for a in (0,90,180,270):
            u, v = way(a)
            disc(x+u*i*5,y+v*i*5,d-.7,.75,white,.1)
    moving.append(('Needle CARD',dial_frame(x,y,d-.5),first,len(faces)))
    # Flags for the beams of course and glide.
    for s,word,a in ((-1,'К',-3),(1,'Г',6)):
        box(x+s*9,y+a*.9,d-1.2,5,7,.6,cream if s > 0 else boot,1)
        label(x+s*16,y+a*.9-3,d-1.2,word,3.6,white)
    first = len(faces) # Broad needle: the course that was set.
    for a in (-1,1):
        line(x+a*2,y-r*.5,x+a*2,y-r*.86,d-2,chalk,.8)
    plate([(x-4,y-r*.84),(x+4,y-r*.84),(x,y-r*1.0)],d-2.2,.3,chalk)
    for a in (-1,1):
        line(x+a*2,y+r*.5,x+a*2,y+r*.92,d-2,chalk,.8)
    line(x-2.4,y+r*.92,x+2.4,y+r*.92,d-2,chalk,.8)
    moving.append(('Needle FIELD',dial_frame(x,y,d-2),first,len(faces)))
    first = len(faces) # Thin one: the way to the next point.
    line(x,y+r*.9,x,y+r*.46,d-3,chalk,1)
    line(x,y-r*.46,x,y-r*.72,d-3,chalk,1)
    ring(x,y-r*.80,d-3.1,3.6,.8,chalk,.3,24)
    line(x,y-r*.88,x,y-r*.99,d-3,chalk,1)
    moving.append(('Needle ROUTE',dial_frame(x,y,d-3),first,len(faces)))
    ring(x,y,d-3.4,4,.8,chalk,.3,24)
    disc(x,y,Z-6.6,r+9,clear,.2)
    for a in (-43,46): # Its lamps stand on the corners.
        u, v = way(a)
        q = (x+u*(R+5),y+v*(R+5))
        with rolled(*q,radians(a)):
            plate_(ringed(*q,19,13,5,4),Z-1.4,2,cap_,.5,5,round(a)+50)
        cap(*q,Z-1.4,15)
    # Knob of the course.
    k = (x+50,y+56)
    plate_(ringed(*k,19,19,8,4),Z-2,4,unit_,.6,4,61)
    lathe(*k,[(.05,Z-24),(6,Z-23.8),(7.8,Z-22.4),(8.2,Z-20),(7.4,Z-8),(5,Z-6),(5,Z-2)],nickel,28)
    label(*k,Z-24,'ЗК',5,dark)


# --- Engine --------------------------------------------------------------------------------------------
TURNS = table([(0,60),(20,112),(40,168),(60,228),(80,290),(100,352),(110,385)])
HEAT = table([(3,238),(4,262),(5,292),(6,338),(7,388),(8,441),(9,474)])
LITRES = table([(0,205),(1,252),(2,305),(3,360),(4,412),(5,462),(6,512)])


def sector(x, y, r, wide, f, parts):
    """Coloured arcs on the rim of a dial."""
    for a,b,color in parts:
        arc(x,y,Z-7.9,r+wide*.84,wide*.56,f(a),f(b),color)


def engine():
    # Turns of both shafts.
    x, y, r = 271, 395, 39
    d = dial(x,y,r)
    for s in (90,180,270):
        marks(x,y,44,Z,(s,))
    sector(x,y,r,5,TURNS,((72,100,azure),(100,103,amber_),(103,110,crimson)))
    scale_marks(x,y,d,r-2,TURNS,range(0,101,10),[v for v in range(0,111,2) if v%10],1.1,white,.14)
    words(x,y,d,r*.68,TURNS,[(v,str(v)) for v in (0,20,40,60,80)]+[(100,'100%')],6)
    label(x,y-13,d,'ОБОРОТЫ',3,white)
    for j,name in enumerate(('RPM 1','RPM 2')):
        pointer_(name,x,y,d-1.8-j*1.6,r*.94,3.8,.0,ivory if j == 0 else chalk,0 if j == 0 else .13)
        first = moving.pop()
        label(x,y-r*.62,d-1.9-j*1.6,str(j+1),3,dark)
        moving.append((*first[:3],len(faces)))
    # Gases behind the turbine.
    x, y, r = 275, 496, 37
    d = dial(x,y,r)
    marks(x,y,42,Z,(90,180,270))
    sector(x,y,r,5,HEAT,((3.4,7.3,azure),(7.8,8.6,amber_),(8.6,9,crimson)))
    scale_marks(x,y,d,r-2,HEAT,range(3,10),[3+i*.2 for i in range(31) if i%5],1.1,white,.15)
    words(x,y,d,r*.67,HEAT,[(v,str(v)) for v in range(3,10)],6)
    label(x,y+16,d,'×100°С',3,white)
    disc(x,y,d-.4,r*.34,shroud,.5)
    pointer_('HEAT',x,y,d-2.2,r*.94,2.6,.0,None,.28)
    # Fuel, set by hand before the flight.
    x, y, r = 272, 588, 35
    d = dial(x,y,r)
    marks(x,y,40,Z,(90,270))
    scale_marks(x,y,d,r-.4,LITRES,range(7),[i/5 for i in range(31) if i%5],1.2,white,.15)
    words(x,y,d,r*.70,LITRES,[(i,str(i)) for i in range(7)],6.4)
    label(x,y-11.4,d,'×1000',2.5,white)
    label(x,y-15.6,d,'ЛИТРЫ',2.8,white)
    pointer_('FUEL',x,y,d-2,r*.95,2.6,.2,None,0)
    lathe(x,y,[(.05,d-3.4),(6,d-3.2),(7.2,d-2.4),(7.4,d)],gold,32)
    rod((x-2,y+r+9,Z-13),(x-2,y+r+9,Z),3.6,nickel,16,4)
    # Hydraulics: two short scales in one case.
    double(193,600,26,('HYDRAULIC 1','HYDRAULIC 2'),3,(1,2,3))
    for x,word in ((163,'БУСТЕРН'),(224,'ОСНОВН')):
        with rolled(x,604,-tau/4):
            tag(x,604,Z,word,28,6,2.9)
    tag(193,636,Z,'ГИДРОСИСТЕМЫ',34,6,2.8)
    # Oil, and the gyro of the horizon.
    plate_(ringed(208,376,30,44,2,2),Z-1,2,cap_,.5,10,71)
    tag(208,361,Z-1,'МАСЛО',16,6,3)
    cased(208,381,Z-1,5.8,lens('OIL',RED,'5c1a16'),20,nickel)
    tag(175,531,Z,'АРРЕТИР\nКПП · САУ',29,12,3.1)
    cased(177,553,Z,5.8,lens('CAGED',RED,'5c1a16'),20,nickel)
    strip_ = [('MARKER','МАРКЕР',RED),('CONE OUT','КОНУС\nВЫПУЩЕН',GREEN),('TAIL','СТАБИЛИЗ\nНА ПОСАДКУ',GREEN),('TRIM','ТРИММ ЭФ\nНЕЙТРАЛЬН',GREEN)]
    plate_(rounded([(193,462),(226,462),(226,532),(222,546),(197,546),(193,532)],2,2),Z-3,6,wire,.7,18,72)
    panes(209.5,472,Z-3,strip_,26,11,4)
    flute(210,537,Z-3,4.6,12,30,14)


def double(x, y, r, names, top, words_):
    """Their needles turn about the upper left and the lower right of the dial."""
    d = dial(x,y,r,Z,4.2,False,False)
    lampbar(x,y,r+3.4,Z,40)
    k, R = r*.6, r*.83
    for i,(name,(cx,cy),a0,sweep_) in enumerate(((names[0],(x-k,y-k),180,-90),(names[1],(x+k,y+k),270,90))):
        at = lambda v, a0=a0, sweep_=sweep_: a0+sweep_*v/top
        arc(cx,cy,d-.1-i*.1,R*1.02,1.3,min(at(0),at(top)),max(at(0),at(top)),azure)
        steps = 12
        for j in range(steps+1):
            u, v = way(at(top*j/steps))
            long = .2 if j%4 == 0 else .1
            line(cx+u*R*(1-long),cy+v*R*(1-long),cx+u*R,cy+v*R,d-.15-i*.1,white,.8)
        for value in words_:
            u, v = way(at(value))
            label(cx+u*R*.62,cy+v*R*.62,d-.1-i*.1,'%g' % value,4.4,white)
        pointer_(name,cx,cy,d-1.6-i,R,1.7,.0,None,.16)
    label(x+r*.58,y-r*.62,d-.1,'×100',2.2,white)
    label(x-r*.55,y+r*.5,d-.1,'КГ\nСМ²',2.1,white)
    return d


# --- Top of the board ------------------------------------------------------------------------------------
def spot(x, y, angle, long=30):
    """Small flood lamp: a ribbed socket and its folding shade, aimed at the dials."""
    with rolled(x,y,angle):
        solid([[(x+a,y+b,c) for a,b in ((-5,-8),(5,-8),(5,4),(-5,4))] for c in (Z-3,Z)],cap_)
        tip = V((x,y+long*.5,Z-34))
        base = V((x,y-4,Z-12))
        rod(tuple(base.lerp(tip,.1)),tuple(base),7.4,cap_,24)
        for t in (.14,.24,.34):
            a = base.lerp(tip,t)
            rod(tuple(a.lerp(tip,.06)),tuple(a),8.6,cap_,24)
        rod(tuple(base.lerp(tip,.62)),tuple(base.lerp(tip,.3)),6.4,cap_,20)
        rod((x,y-2,Z-12),(x,y-6,Z-2),3,nickel,12)
        # Shade: two flat leaves of sheet.
        g = base.lerp(tip,.5)
        leaf = lambda s: [(x+s*.6,g.y-3,g.z-7),(x+s*13,g.y-1,g.z-3),(x+s*13,g.y+22,g.z-15),(x+s*.6,g.y+24,g.z-21)]
        for s in (-1,1):
            near = leaf(s)
            solid([[(a,b,c+1.4) for a,b,c in near],near],cap_)
            rubbed = [(a,b) for a,b,_ in near]
        arc(x,g.y+11,g.z-12.4,4,.5,0,300,scratch)


def knurled(x, y, z, r, tall):
    """Silver button with an engraved top."""
    n = 26
    lathe(x,y,[(r*1.05,z-2),(r*1.25,z-1.4),(r*1.3,z)],boot,24)
    rows = [[(x+cos(i*tau/n)*r*k*(1-(.06 if i%2 else 0)*(k > .95)),y+sin(i*tau/n)*r*k*(1-(.06 if i%2 else 0)*(k > .95)),z-d) for i in range(n)] for d,k in ((tall,.8),(tall-.8,.94),(tall-1.6,1),(2,1))]
    loft(rows,nickel)
    for a in (0,tau/4):
        box(x,y,z-tall-.1,r*1.0,.7,.2,guard,angle=a+x)
    ring(x,y,z-tall-.1,r*.5,.5,dark,.2,20)


def top_row():
    tag(-311,297,Z,'ОПАСН\nВЫСОТА',22,9,2.7)
    cased(-315,313,Z,5.6,lens('LOW',RED,'6a1512'),18,nickel)
    cap(-291,307,Z,12,7.4)
    # Emergency brake: a red knob on its shaft in a black block.
    solid([[(x,y,z) for x,y in ((-275,322),(-246,322),(-242,334),(-254,346),(-272,340))] for z in (Z-22,Z)],unit_)
    rub([(-275,322),(-246,322),(-242,334),(-254,346),(-272,340)],Z-22,12,81,color=graze)
    rod((-258,300,Z-58),(-259,330,Z-12),5,nickel,18)
    with rolled(-258,300,.1):
        lathe(-258,298,[(.05,Z-71),(11,Z-70.6),(15.6,Z-69),(17,Z-66.6),(16.4,Z-62),(9,Z-58),(6,Z-54)],guard,40)
        label(-258,294.6,Z-70.9,'АВАР',6.4,chalk)
        label(-258,301.6,Z-70.9,'ТОРМОЖ',5.2,chalk)
    flakes([(-246,290,5)],82,Z-70,4)
    # Marker receiver: far or near beacon.
    tag(-212,297,Z,'ДАЛЬН',18,6,3)
    tag(-184,297,Z,'БЛИЖН',18,6,3)
    plate_(ringed(-199,310,44,13,5,4),Z-1,2,cap_,.5,5,83)
    lathe(-191,310,[(3,Z-2),(4.6,Z-4),(5.4,Z-2)],nickel,18)
    rod((-211,314,Z-15),(-191,310,Z-4),3.4,pale,16,1.8)
    # White lever of the brake of the nose wheel, hung from above.
    rod((-139,262,Z-30),(-132,284,Z-44),3,nickel,14)
    first = len(faces)
    arm = [(-172,287),(-146,280),(-137,272),(-126,274),(-120,283),(-122,292),(-132,295),(-142,290),(-171,292)]
    solid([[(a+(-.4 if k else 0),b,c) for a,b in arm] for k,c in ((0,Z-50),(1,Z-43))],chalk)
    rub(arm,Z-50.1,16,84,(.3,1.1),color=graze)
    domed(-131,284,Z-50,4.6,nickel)
    # It swings in the plane of the board: the axis of a switch is the x of its frame.
    moving.append(('Switch BRAKE',Matrix(((0,0,-1,-.131),(-1,0,0,(Z-47)*.001),(0,1,0,-.284),(0,0,0,1))),first,len(faces)))
    cap(-157,306,Z,11,7)
    tag(-137,298,Z,'АПС',12,6,3)
    cased(-136,312,Z,4.6,lens('BOOSTERS',GREEN,'24402e'),16,nickel)
    # Take-off boosters, wing tanks, course.
    lathe(-111,313,[(.05,Z-16),(8.4,Z-15.8),(11.2,Z-14.6),(12,Z-12.6),(11.6,Z-4),(13,Z-3),(13.4,Z)],guard,36)
    for a in range(0,360,60):
        u, v = way(a)
        line(-111+u*3,313+v*3,-111+u*8,313+v*8,Z-16,dark,1.4)
    cover(-81,312,Z,31,45,20,gold,0)
    for a,b,w,h in ((-81,309,5,17),(-81,321,11,2.4)): # A bomb in black on it.
        box(a,b,Z-20.2,w,h,.3,dark,min(w,h)*.45)
    for s in (-1,1):
        plate([(-81+s*2,313),(-81+s*6.4,320),(-81+s*2,319)][::s],Z-20.2,.2,dark)
    label(-81,328,Z-17,'СБРОС',3.4,dark)
    tag(-55,300,Z,'СБРОС\nКРЫЛ\nБАКОВ',17,14,3)
    tag(-55,321,Z,'КСИ',11,6,3.2)
    lathe(-56,342,[(5,Z-7),(6,Z-15),(8.6,Z-16),(10,Z-14),(10.4,Z-4),(11.6,Z-3),(12,Z)],turned_,32)
    lathe(-56,342,[(.05,Z-13),(4.4,Z-12.6),(5.4,Z-11)],chalk,24)
    spot(-25,304,.28)
    spot(24,310,-.34)
    cable([(-17,296,Z-3),(-8,300,Z-8),(-6,318,Z-9),(2,338,Z-7),(14,352,Z-4),(24,350,Z-2)],2.2,wire)
    # Buttons of the radar.
    x0, x1, y0, y1 = 40, 190, 291.5, 358
    plate_(ringed((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,2,2),Z-14,16,unit_,1.2,46,85)
    scuffs(x0+3,y0+3,x1-3,y1-3,26,86,Z-14,graze)
    for i,(a,top,low) in enumerate(((53,'НЕПР','ЗАПРОС'),(92,'ПРЕР','НИЗКО СК'),(137,'ПАСС','КОНТРОЛЬ'),(176,'МЕТЕО','СБРОС'))):
        label(a,302.4,Z-14,top,3.6,white)
        knurled(a,314.6,Z-14,8.6,8)
        knurled(a,338,Z-14,8.6,8)
        label(a,353.6,Z-14,low,3.2,white)
    label(115,296,Z-14,'П   О   М   Е   Х   И',4,white)
    for a in (72.5,114.5,156.5):
        lathe(a,326,[(.05,Z-16.4),(6.6,Z-16.2),(7.4,Z-15.2),(7.6,Z-14)],turned_,26)
    for a in (x0+5,x1-5):
        for b in (y0+5,y1-5):
            domed(a,b,Z-14,1.8,screw)
    # Distance to the beacon.
    plate_(ringed(275,317,74,36,2,2),Z-6,8,unit_,1,24,87)
    window_('DISTANCE',275,314,Z-6,42,16)
    label(275,302,Z-6,'ДАЛЬНОСТЬ КМ',3,white)
    label(275,330,Z-6,'УСТАН НАЧ С СОТЕН НЕ ПЕРЕХОДЯ 0 И 9',2.1,white)
    for s in (-1,1):
        for b in (307,314,322):
            domed(275+s*30,b,Z-6,1.9,screw)
    cap(221,318,Z,13)
    # White handle at the right corner.
    rod((331,270,Z-22),(336,284,Z-40),3.6,nickel,14)
    arm = [(324,284),(334,278),(344,286),(343,297),(350,330),(346,333),(333,300),(325,296)]
    solid([[(a,b,c) for a,b in arm] for c in (Z-48,Z-41)],chalk)
    rub(arm,Z-48.1,14,88,(.3,1),color=graze)
    domed(334,289,Z-48,5,nickel)


def window_(name, x, y, z, w, h, lip=1.2, color=None):
    """Live face in a thin frame."""
    collar(ringed(x,y,w+2*lip+.6,h+2*lip+.6,1,3),ringed(x,y,w,h,.5,3),z-1,z+1,turned_ if color is None else color,shroud,z)
    screen(name,x,y,z-.3,w+.3,h+.3,shroud)


def bottom_row():
    # Jettison of the outer and inner stores.
    tag(98,607,Z,'АВАР СБРОС ПОДВЕСОК\nВНЕШН          ВНУТР',66,11,3.2)
    cap(98,622,Z,12,7)
    for x in (72,126):
        cover(x,632,Z,24,30,19,guard)
    # Scope and missiles, below the compass.
    plate_(rounded([(-172,608),(-96,608),(-92,616),(-98,643),(-166,643),(-174,630)],3,2),Z-2,5,unit_,.8,18,89)
    domed(-165,614,Z-2,3,orange)
    lathe(-152,620,[(.05,Z-11),(5.6,Z-10.8),(6.8,Z-9.8),(7,Z-4),(8,Z-3.4),(8.2,Z-2)],turned_,26)
    cased(-137,618,Z-2,3.4,lens('FREQUENCY',RED,'5c1a16'),8)
    label(-136,629,Z-2,'ССС',3,white)
    cover(-152,634,Z-2,16,20,15,guard)
    rod((-152,640,Z-22),(-152,636,Z-12),2.2,nickel,12)
    with rolled(-118,622,.2):
        rod((-116,626,Z-26),(-118,618,Z-3),7.4,orange,24,6)
        lathe(-116,626,[(4.6,Z-25),(6,Z-27),(7.6,Z-25.4)],chalk,22)
    label(-118,639,Z-2,'КРУТИТЬ',2.7,white)
    cable([(-88,556,Z-3),(-76,554,Z-6),(-72,566,Z-4),(-82,572,Z-2)],1.6,wire)


# --- Radar -------------------------------------------------------------------------------------------
SCOPE = (98,447) # Of its rim, as seen on the board.


def scope():
    """The tube deep in its rubber hood, which looks at the pilot, and the black case under it."""
    X, Y = SCOPE
    n = 96
    at = lambda r, z, s=1.0, q=0: [(X*z/Z+cos(i*tau/n)*r,Y*z/Z+q+sin(i*tau/n)*r*s,z) for i in range(n)]
    front = 634 # Edge of the rubber.
    k = front/Z
    # Case behind it, cut off below.
    back = rounded([(36,392),(50,366),(76,356),(122,356),(146,366),(160,392),(166,450),(158,520),(150,574),(46,574),(40,520),(32,450)],8,4)
    plate_(back,Z-10,12,unit_,1.4,30,91)
    loft([at(66,668),at(69,672,.985),at(73,690),at(76,712),at(79,736)],seal,True,False)
    # Hood: its lip turned over and rubbed grey.
    R = 82*k
    loft([at(59,700,.96),at(61,690,.96),at(64,664,.965),at(R-4.6,front+3,.97),at(R-3,front,.97),at(R-1,front-.6,.97),at(R+.6,front+1.4,.97),at(R+1,front+6,.97),at(R-.6,front+12,.97),at(R-3,front+24,.975),at(68,668,.98)],seal,True,False)
    for a,b in ((-150,-96),(-70,-20),(8,40),(120,170)):
        pts = [(p[0],p[1],front-.7) for p in at(R-1.4,front,.97)]
        i, j = round(a/360*n)%n, round(b/360*n)%n
        run = [pts[q%n] for q in range(i,j if j > i else j+n)]
        tube(run,.5,graze,6)
    for z,r in ((front+15,R-.6),(front+28,R-3)): # Ribs around the rubber.
        pts = at(r,z,.975)
        tube(pts+pts[:1],1.3,seal,8)
    # The tube itself under its orange scale.
    z = 700
    c = (X*z/Z,Y*z/Z)
    screen('SCOPE',*c,z-.6,118,114,crt)
    loft([at(62,z-1.4,.97),at(57,z-2.6,.965),at(55.4,z-1,.965)],turned_,True,False)
    # Case under it with its drawer and handle.
    low = rounded([(36,512),(160,512),(158,560),(150,580),(46,580),(38,560)],4,3)
    plate_(low,Z-44,46,unit_,1.4,30,92)
    solid([[(x,y,z_) for y,z_ in ((530,Z-44),(533,Z-56),(560,Z-58),(566,Z-44))] for x in (46,150)],unit_)
    box(98,545,Z-59,40,3,1.4,nickel)
    for s in (-1,1):
        rod((98+s*48,552,Z-60),(98+s*48,552,Z-46),4,nickel,16)
        domed(98+s*52,522,Z-44,2.4,screw)
    box(98,574,Z-45,104,2,1,graze)
    lathe(98,586,[(.05,Z-26),(5,Z-25.6),(6.4,Z-24),(6.6,Z-12),(4,Z-10),(4,Z)],nickel,22)
    rub(ringed(98,546,104,30,2,2),Z-57,16,93,color=graze)


# --- Upper boards --------------------------------------------------------------------------------------
LEFT_WING = [(-345,199),(-172,99),(-130,99),(-128,284),(-345,278)]
RIGHT_WING = [(114,119),(240,119.6),(345,186),(347,283),(114,284)]
LOAD = table([(-5,272),(-4,285),(-2,322),(0,360),(2,400),(4,443),(6,490),(8,540),(10,584)])
ANGLE = table([(-10,155),(0,205),(10,262),(20,318),(30,365),(35,388)])


def shield(edge, seed):
    """Bent sheet over the top of a board; it reaches toward the pilot and back to the windscreen."""
    near, far = Z-62, Z+150
    lift = 5
    def side(points, d):
        return [(a,b-d) for a,b in points]
    low, high = side(edge,0), side(edge,2.2)
    solid([[(a,b,z) for a,b in high]+[(a,b,z) for a,b in low[::-1]] for z in (near,far)],deep_)
    tube([(a,b-1.1,near) for a,b in edge],1.7,coat_,8)
    dice = Random(seed)
    for (a,b),(c,d) in zip(edge,edge[1:]):
        for _ in range(int(hypot(c-a,d-b)/7)):
            t = dice.random()
            box(a+(c-a)*t,b+(d-b)*t-1.2,near-1.8,dice.uniform(1,6),dice.uniform(.3,1.3),.2,scratch,angle=atan2(d-b,c-a))


def upper():
    for outline,seed in ((LEFT_WING,101),(RIGHT_WING,102)):
        out = rounded(outline,4,3)
        casting(out,Z,70,coat_,1)
        rub(out,Z,60,seed,(.2,.9))
    shield([(-341,203),(-339,195),(-176,98),(-168,96.6),(-128,97)],103)
    shield([(110,117),(238,117),(246,119),(335,177),(339,182),(341,203)],104)
    for x,y in [(-300,188),(-214,142),(-136,112),(-136,196),(-212,274),(-292,276),(-340,212),(-340,272),(-205,186),
            (122,130),(232,128),(122,276),(164,278),(224,276),(296,278),(340,276),(338,206),(228,188),(246,196),(296,172),(168,186),(226,206)]:
        domed(x,y,Z,2.5)
    scuffs(-336,210,-132,276,60,105)
    scuffs(118,128,338,278,80,106)
    flakes([(-340,278,7),(-134,278,5),(-240,282,6),(118,282,5),(250,282,6),(342,280,6)],107)
    left_wing()
    right_wing()


def left_wing():
    # Position of the nose cone, in tenths of its way.
    x, y, r = -179, 160, 23.5
    d = dial(x,y,r,Z,4.4,False)
    marks(x,y,28,Z,(0,90,180,270))
    way_out = lambda v: 180+v*28.8
    scale_marks(x,y,d,r-.3,way_out,range(0,11,2),range(11),1.1,white,.2)
    words(x,y,d,r*.62,way_out,[(v,str(v)) for v in range(0,11,2)],5.2)
    label(x+8,y-7,d,'×10%',2.2,ivory)
    label(x,y+5,d,'КОНУС',2.2,ivory)
    pointer_('CONE',x,y,d-2,r*.95,2.2,.2,None,.14)
    cap(-150,126,Z,13,5.6)
    # Gearing of the tail: small at speed, full on landing.
    x, y = -174, 237
    d = dial(x,y,r,Z,4.4,False)
    marks(x,y,28,Z,(0,90,180,270))
    gear_ = lambda v: 240+v*26
    scale_marks(x,y,d,r-.3,gear_,range(0,9,2),range(9),1.1,white,.2)
    words(x,y,d,r*.62,gear_,[(0,'0'),(2,'2'),(4,'4'),(6,'6'),(8,'8')],4.8)
    label(x,y+14,d,'ВЫСОТА КМ',2.5,white)
    label(x,y-8,d,'СКОРОСТЬ',1.9,ivory)
    disc(x,y,d-.4,r*.3,shroud,.5)
    pointer_('GEARING',x,y,d-2,r*.95,2.2,.0,None,.24)
    tag(-184,272,Z,'ТОРМОЗ П.К.',44,7,3.4)
    tag(-150,272,Z,'ВКЛ.',16,7,3.4)
    # Selector of the weapon.
    x, y = -252, 206
    plate_(rounded([(-312,236),(-312,212),(-296,186),(-262,166),(-240,160),(-214,162),(-206,172),(-206,236)],5,3),Z-1.6,3,cap_,.6,22,111)
    for a0,a1,words_ in ((-98,-22,(('Б',-90),('8',-66),('16',-46),('4',-28))),(-14,46,(('1-2',-2),('3-4',18),('С-24',36))),(56,120,(('3-4',66),('1-2',86),('СС',106))),(132,206,(('1',142),('2',160),('3',180),('4',198)))):
        n = 12
        ring_ = [(x+way(a)[0]*k,y+way(a)[1]*k) for k,line_of in ((32.5,range(n+1)),(18,range(n,-1,-1))) for i in line_of for a in (a0+(a1-a0)*i/n,)]
        casting(ring_,Z-2.4,1.6,black,.4)
        for word,a in words_:
            u, v = way(a)
            label(x+u*25.6,y+v*25.6,Z-2.4,word,4,white)
    lathe(x,y,[(13,Z-2),(15.4,Z-4),(16,Z-3),(16.4,Z-1)],turned_,36)
    first = len(faces) # A bar with a pointed end and a red dot.
    bar = [(-7,16),(-9,6),(-8,-10),(0,-24),(8,-10),(9,6),(7,16)]
    solid([[(x+a*k,y+b*k,Z-h) for a,b in bar] for h,k in ((3,1),(15,1),(18,.86))],turned_)
    disc(x,y-12,Z-18,2.6,guard,.4)
    line(x,y-16,x,y-21,Z-18.2,white,.9)
    moving.append(('Switch WEAPON',dial_frame(x,y,Z-4),first,len(faces)))
    cap(-229,166,Z,12,7)
    # Ready lamp, the two switches and the three buttons for the gun.
    tag(-312,201,Z-1,'ГОТОВН',19,6,3)
    cased(-330,217,Z,5.4,lens('GUN',GREEN,'24402e'),20)
    cap(-307,217,Z,13,6.6)
    for a,up,low in ((-331,'ВОЗД','ЗЕМЛЯ'),(-306,'СС','РНС')):
        tag(a,231,Z,up,16,5.4,2.9)
        tag(a,270,Z,low,18,5.6,2.9)
        tog(a+1,252,Z,1 if a < -320 else -1,'GROUND' if a < -320 else None)
        for s in (-1,1): # Hoops that keep a sleeve from catching.
            tube(smooth([(a+1+s*7.4,241,Z),(a+1+s*8,243,Z-16),(a+1+s*8,252,Z-21),(a+1+s*8,261,Z-16),(a+1+s*7.4,263,Z)],4),1.2,cap_,8)
    with rolled(-318,252,-tau/4):
        tag(-318,252,Z,'НЕЙТР',18,5.4,2.7)
    tag(-249,244.4,Z,'ПЕРЕЗАРЯДКА',52,6.4,3.6)
    for i,a in enumerate((-277,-248,-218)):
        label(a-11,254,Z,str(i+1),4,white)
        lathe(a,262,[(.05,Z-12),(5.8,Z-11.8),(7,Z-10.8),(7.2,Z-5),(8.4,Z-4.4),(8.8,Z-1),(9,Z)],chalk if i == 1 else nickel,26)
        if i:
            b = a-14.6
            solid([[(b+s,c,z) for c,z in ((249,Z),(251,Z-13),(273,Z-13),(275,Z))] for s in (-1,1)],cap_)
    # Knob of the de-icing, far out on its shaft.
    rod((-146,208,Z-46),(-144,212,Z),3.6,nickel,16)
    with rolled(-143,207,-.06):
        lathe(-146,206,[(.05,Z-52),(10,Z-51.6),(14.4,Z-50),(15.2,Z-48),(14.4,Z-45),(5,Z-43)],paint('Vermilion','8f5348',.1,.1,.5),36)
        label(-146,202.4,Z-51.9,'АНТИ',5.6,chalk)
        label(-146,209.4,Z-51.9,'ОБЛЕД',5,chalk)
    # Small board at the right end: mode of the beacon receiver.
    small = [(-125,214),(-98,222),(-93,232),(-93,286),(-125,286)]
    plate_(rounded(small,3,3),Z-3,30,coat_,.8,14,112)
    cap(-112,234,Z-3,10,6.4)
    for b,word in ((249,'ПРОБИВ'),(261,'НАВИГ'),(276,'ПОСАДКА')):
        tag(-112,b,Z-3,word,22,5.6,2.8)
    tog(-97.6,262,Z-3,-.6,None,cap_)


def right_wing():
    # Warning receiver: an aircraft among its four lamps.
    x, y, r = 149, 158, 24
    lathe(x,y,[(r+.4,Z-8),(r+1,Z-13),(r+3,Z-14),(r+4.6,Z-12.6),(r+5,Z-9),(r+5,Z+1)],turned_,72)
    for i in range(36):
        a = i*tau/36
        rod((x+cos(a)*(r+5),y+sin(a)*(r+5),Z-12),(x+cos(a)*(r+5),y+sin(a)*(r+5),Z-5),.8,turned_,6)
    disc(x,y,Z-8,r+.8,unit_,1)
    for name,a,b in (('SPO FL',-13,-9),('SPO FR',13,-9),('SPO RL',-13,11),('SPO RR',13,11)):
        jewel(x+a,y+b,Z-8,2.6,lens(name,AMBER,'5c2a16'),1.6)
    jet = [(0,-16),(1.6,-11),(2,-5),(13,3),(13,5.4),(2,2.4),(1.8,9),(5.4,12),(5.4,13.6),(0,12.6)]
    plate([(x+a,y+b) for a,b in jet]+[(x-a,y+b) for a,b in jet[-2:0:-1]],Z-9,.4,ivory)
    for a,word in ((-4,'Н'),(5,'Д')):
        label(x+a,y-18,Z-9,word,3.6,white)
    label(x,y+18.6,Z-9,'ПРОВЕРКА',2.8,white)
    knurl = (x+2.6,y+4)
    rod((*knurl,Z-20),(*knurl,Z-9),2.3,nickel,14)
    # Its loudness, and the lamp of the transponder.
    tag(198,142,Z,'ГРОМК\nСПО',20,10,3.2)
    tag(241,142,Z,'ОТВЕТ\nСОД',20,10,3.2)
    cap(219,146,Z,14,7.4)
    flute(203,178,Z,10.6,22,-150,20)
    lathe(240,171,[(9,Z-3),(9.6,Z-15),(12.4,Z-16),(13,Z-14),(13.2,Z-3),(14,Z)],turned_,36)
    lathe(240,171,[(.05,Z-20),(5,Z-19.4),(8,Z-17.4),(9.2,Z-14)],lens('SQUAWK',AMBER,'b0661a'),28)
    # Load.
    x, y, r = 185, 231, 28.5
    d = dial(x,y,r,Z,4.6,False)
    marks(x,y,33.4)
    sector(x,y,r,4.6,LOAD,((7.9,10,crimson),(-4,-2.4,crimson)))
    scale_marks(x,y,d,r-.4,LOAD,range(-4,11,2),range(-4,11),1.1,white,.17)
    words(x,y,d,r*.64,LOAD,[(v,str(v)) for v in range(-4,11,2)],5.6)
    label(x,y-8,d,'УСКОРЕНИЕ',2,ivory)
    first = len(faces)
    line(x,y-r*.3,x,y-r*.9,d-1.2,crimson,1.2)
    moving.append(('Needle PEAK',dial_frame(x,y,d-1.2),first,len(faces)))
    pointer_('GFORCE',x,y,d-2.6,r*.96,2.4,.24,None,.12)
    plate_(ringed(x+29,y+29,15,15,6,4),Z-2,3,unit_,.6,3,113)
    rod((x+29,y+29,Z-15),(x+29,y+29,Z-2),4.2,nickel,18,4.6)
    cap(158,203,Z,15,5.8)
    # Angle of attack.
    x, y, r = 263, 231, 28
    d = dial(x,y,r,Z,4.6,False)
    marks(x,y,32.8)
    sector_ = lambda a, b, color: plate([(x+way(q)[0]*(r-.4),y+way(q)[1]*(r-.4)) for q in [ANGLE(a)+(ANGLE(b)-ANGLE(a))*i/10 for i in range(11)]]+[(x+way(q)[0]*r*.56,y+way(q)[1]*r*.56) for q in [ANGLE(b)+(ANGLE(a)-ANGLE(b))*i/10 for i in range(11)]],d-.05,.1,color)
    sector_(22,28,amber_)
    sector_(28,35,crimson)
    for i in range(9): # Hatched with black lines.
        q = ANGLE(22)+(ANGLE(35)-ANGLE(22))*(i+.5)/9
        u, v = way(q)
        line(x+u*r*.56,y+v*r*.56,x+u*r,y+v*r,d-.2,face,1.3)
    scale_marks(x,y,d,r-.4,ANGLE,(-10,0,10,20,30),[v for v in range(-10,36,2) if v%10],1.1,white,.17)
    words(x,y,d-.1,r*.62,ANGLE,[(-10,'-10'),(0,'0'),(10,'10'),(20,'20'),(30,'30')],5.2)
    with rolled(x+14,y+3,-.5):
        label(x+14,y+4,d,'УГОЛ\nАТАКИ',3.3,white)
    disc(x,y,d-.4,r*.32,shroud,.5)
    pointer_('ALPHA',x,y,d-2.4,r*.95,2.6,.0,None,.26)
    cap(290,196,Z,15,5.8)
    # Heating of the probes.
    plate_(rounded([(308,212),(336,212),(341,262),(303,262)],3,2),Z-1.2,2,cap_,.5,10,114)
    cap(322,230,Z-1.2,12,6.6)
    domed(322,217,Z-1.2,3)
    tag(322,256,Z-1.2,'ОСН   АВАР',34,7,3.1)
    label(322,245,Z-1.2,'ПВД',3.6,white)
    plate([(315,252),(322,247.6),(329,252),(322,250.4)],Z-1.4,.3,chalk)
    # Lamps of the missiles that hang ready.
    small = [(97,196),(112,196),(136,212),(136,287),(97,287)]
    plate_(rounded(small,3,3),Z-4,30,coat_,.8,14,115)
    cap(107,206,Z-4,13,5.6)
    plate_(ringed(106,250,13,66,2,2),Z-5,2,black,.5,4,116)
    for b,word,name in ((230,'1','STORE 1'),(252,'2','STORE 2'),(275,'62','STORE 3')):
        label(106,b,Z-5,word,4.4,white)
        cased(125,b,Z-4,6,lens(name,GREEN,'24402e'),15,nickel)


# --- Gunsight -------------------------------------------------------------------------------------------
NEAR = .93 # It stands nearer to the pilot than the boards.


def drum(side, x0, x1, y, r, numbers):
    """Knurled drum on a level axis, its scale on the near side."""
    rod((x0,y,Z-20),(x1,y,Z-20),r,turned_,48)
    for k in (0,1):
        a = x0+(x1-x0)*(.02 if k == 0 else .98)
        rod((a-.9,y,Z-20),(a+.9,y,Z-20),r+1,graze if k == 0 else turned_,48)
    for i in range(26): # Ribs of its outer half.
        t = i*tau/26
        a, b = x0+(x1-x0)*.04, x0+(x1-x0)*.42
        rod((a,y+sin(t)*r,Z-20+cos(t)*r),(b,y+sin(t)*r,Z-20+cos(t)*r),1.3,turned_,6)
    for i,word in enumerate(numbers):
        t = radians(-52+104*i/(len(numbers)-1))
        q = (y+sin(t)*(r+.2),Z-20-cos(t)*(r+.2))
        m = x0+(x1-x0)*.74
        label(m+side*1.5,q[0],q[1]-.3,word,3.4,white)
        box(m-side*7,q[0],q[1]-.3,4,.6,.2,white)


def sight():
    X = 5 # Its middle.
    # Mass of the case behind, and the black space between the boards.
    solid([[(a,b,z) for a,b in ((-128,70),(96,70),(96,350),(-128,350))] for z in (Z+66,Z+72)],shroud)
    plate_(ringed(X,196,134,140,6,3),Z-18,80,unit_,1.6,0)
    # Face with its leather pad, held by two clips.
    casting(rounded([(-59,129),(69,129),(69,200),(61,206),(61,262),(-51,262),(-51,206),(-59,200)],3,2),Z-34,20,unit_,1.4)
    rub([(-59,129),(69,129),(69,200),(61,206),(61,262),(-51,262),(-51,206),(-59,200)],Z-34,50,121,(.2,.8),color=graze)
    pad = [(-33,136),(43,136),(43,196),(58,201),(58,258),(-48,258),(-48,201),(-33,196)]
    def grown(d):
        return [(X+(a-X)*(1-d/56),197+(b-197)*(1-d/64)) for a,b in rounded(pad,7,4)]
    loft([[(a,b,z) for a,b in grown(d)] for d,z in ((0,Z-33),(0,Z-39),(1.4,Z-42),(4.4,Z-43.6),(22,Z-44.4),(46,Z-44.6))],hide,True)
    firing_table(X)
    pts = grown(4.6)
    tube([(a,b,Z-43.6) for a,b in pts+pts[:1]],.5,wire,6)
    for s in (-1,1):
        a = X+s*46
        solid([[(a+k,b,z) for b,z in ((121,Z-28),(121,Z-44),(125,Z-47),(137,Z-47),(137,Z-43),(127,Z-40),(127,Z-28))] for k in (-3.6,3.6)],unit_)
    # Red windows of the span and of the angles.
    for a,word,big in ((-47,'БАЗА (М)\nR КОЛЬЦА\n(ТЫС)',True),(57,'УГЛЫ',False)):
        casting(ringed(a,153,22,46,2,2),Z-35,2,black,.6)
        glow = lens('SIGHT SCALE',RED,'5c0f10') if big else GLOW['SIGHT SCALE']
        GLOW['SIGHT SCALE'] = glow
        collar(ringed(a,148,15,29,1,2),ringed(a,148,12,26,1,2),Z-36.4,Z-35,turned_,shroud,Z-35.2)
        box(a,148,Z-35.2,12.4,26.4,.2,glow)
        for i in range(8):
            box(a+(2.4 if i%2 else 1),137.6+i*3,Z-35.5,5 if i%2 else 8,.9,.1,black)
        plate([(a-6,148-1.6),(a-2.6,148),(a-6,148+1.6)],Z-35.7,.2,chalk)
        label(a,169.6,Z-35,word,2.9,white)
        for b in (132,177):
            domed(a-7,b,Z-35,1.7,screw)
            domed(a+7,b,Z-35,1.7,screw)
    drum(-1,-95,-61,151,25,('7','8','9','10','11','12'))
    drum(1,105,71,151,25,('0','100','200','300','12,7','30'))
    range_scale(X)
    # Housing of the lens, which throws the ring up on the glass.
    lid = lambda r, h, q=0: [(X+cos(i*tau/60)*r,h,Z+62+sin(i*tau/60)*r+q) for i in range(60)]
    loft([lid(62,122),lid(62,98),lid(64,96),lid(64,88),lid(61,86),lid(57,87),lid(56,90)],turned_,True,False)
    start = len(verts)
    verts.extend(lid(56.4,89.6))
    face_ids(range(start,start+60),mirror_)
    plate_(ringed(X,112,128,38,4,3),Z-8,40,unit_,1.4,10,123)
    # Meter, its two bulbs, and the block of switches at the left.
    plate_(ringed(-79,92,44,46,3,3),Z-26,40,unit_,1.4,16,124)
    pts = [(-79+a,b) for a,b in ((-16,104),(-16,90),(-10,80),(0,76),(10,80),(16,90),(16,104))]
    plate(pts,Z-26.6,.6,face)
    volts = lambda v: -50+v*100
    scale_marks(-79,106,Z-26.8,26,volts,(0,.25,.5,.75,1),[i/20 for i in range(21)],.7,white,.18)
    label(-79,94,Z-26.8,'V',4.4,white)
    pointer_('SIGHT',-79,106,Z-27.4,25,1.1,.0,None,0)
    plate_(rounded([(-102,70),(-98,56),(-60,56),(-56,70)],4,3),Z-28,30,unit_,1.4,8,125)
    for a in (-90,-68):
        lathe(a,62,[(.05,Z-44),(5,Z-43.4),(8,Z-41),(9,Z-37),(9,Z-30),(10.4,Z-29),(10.6,Z-28)],turned_,28)
        disc(a,62,Z-44.2,2.4,shroud,.3)
    block = [(-136,66),(-100,66),(-97,72),(-97,120),(-90,128),(-90,158),(-97,166),(-97,192),(-136,192)]
    plate_(rounded(block,3,2),Z-30,34,unit_,1.4,26,126)
    jewel(-121,84,Z-30,6.4,lens('LAUNCH',RED,'5c1214'),5)
    with rolled(-104,86,tau/4):
        label(-104,86,Z-30,'ПУСК',4.4,white)
    for b,up,low,live in ((112,'ПО','РС',None),(147,'С','Б',None),(178,'АВТ','РУЧ','RANGE')):
        lathe(-118,b,[(4,Z-32),(6.4,Z-33),(7.6,Z-31.6),(7.8,Z-30)],nickel,26)
        tog(-118,b,Z-31,1,live,chalk)
        label(-113,b-12.4,Z-30,up,3.4,white)
        label(-113,b+11.6,Z-30,low,3.4,white)
    lathe(-97,146,[(.05,Z-31.4),(6,Z-31.2),(7.4,Z-30.4),(7.6,Z-28)],turned_,24)
    # Left below: cream lever for the gyro, wheel of its brightness; the big knob at the right.
    label(-73,186,Z-22,'СС',5,white)
    label(-72,212,Z-22,'ГИРО',5,white)
    plate_(ringed(-72,204,40,56,3,2),Z-20,24,unit_,1,8,127)
    with rolled(-74,198,-.62):
        box(-78,198,Z-34,26,5.4,3,cream,1.4)
        lathe(-66,198,[(.05,Z-36),(4,Z-35),(5,Z-33),(5,Z-22)],turned_,22)
    for i in range(9):
        rod((-77+i*2,222,Z-26),(-75.6+i*2,222,Z-26),13 if i%2 else 12.4,turned_,36)
    with rolled(-46,232,-tau/4):
        label(-44,232,Z-34.4,'ЯРКО',4.6,white)
    plate([(-46,206),(-43.4,211),(-48.6,211)],Z-34.6,.2,chalk)
    flute(85,205,Z-20,17,34,0,22,turned_,False,.9)
    label(84,232,Z-16,'ЯРКО',5,white)
    for s in (-1,1): # Spring feet that carry the sight.
        a = X+s*92
        for i in range(7):
            pts = [(a+cos(t*tau/16)*8,246+i*5+t*5/16,Z+10+sin(t*tau/16)*8) for t in range(17)]
            tube(pts,1.6,nickel,6)
        rod((a,238,Z+10),(a,290,Z+10),4,brass,16)
    cable([(-50,264,Z-10),(-20,272,Z-24),(10,268,Z-20),(50,274,Z-22),(90,268,Z-6)],3.2,cord)
    cable([(-46,268,Z-2),(0,280,Z-16),(40,276,Z-18),(70,284,Z-8)],2.6,wire)
    lathe(-79,268,[(.05,Z-34),(8,Z-33.6),(9.4,Z-32),(9.6,Z-16),(6,Z-14)],nickel,24)
    glass(X)


def firing_table(X):
    """Typed table for the gunsight, taped on the leather."""
    dice = Random(122)
    x0, x1, y0, y1 = X-34, X+33, 141, 254
    n, m = 8, 12 # Paper that has been wet: no row lies quite flat.
    rows = []
    for j in range(m+1):
        y = y0+(y1-y0)*j/m
        rows.append([(x0+(x1-x0)*i/n+dice.uniform(-.7,.7)*(i in (0,n)),y+dice.uniform(-.8,.8)*(j in (0,m)),Z-45.6-dice.uniform(0,.9)) for i in range(n+1)])
    skin(rows,paper,True,V((0,0,-1)))
    at = lambda j: y0+7+(y1-y0-16)*j/17
    for c,(head,low,step) in enumerate((('М',.5,.3),('Д',1,1),('СЕК',1.9,1.1),('V',560,85),('Н',500,500),('ТЫС',112,46))):
        a = x0+6.4+c*(x1-x0-12)/5
        label(a,at(0),Z-46.9,head,3.3,dark)
        for j in range(1,18):
            label(a,at(j)-.7,Z-46.9,'%g' % round(low+step*(j-1)+dice.uniform(-.2,.2)*step,1 if step < 5 else None),3.05,dark)
    for j in range(18):
        box(X-.5,at(j)+3,Z-46.7,x1-x0-5,.22,.1,wire)
    for x,y,t in ((x0+7,y0+1,-.1),(x1-7,y0+1,.08),(x0+5,y1-3,.12),(x1-4,y1-20,1.3)):
        box(x,y,Z-46.9,20,8.6,.2,tape,angle=t)


GLOW = {}


def range_scale(X):
    """Curved scale of the range between its lamps, and the clear arc above it."""
    c = (X,214) # Centre of its arcs.
    at = lambda a, r: (c[0]+way(a)[0]*r,c[1]+way(a)[1]*r)
    n = 20
    outer = [at(-30+60*i/n,137) for i in range(n+1)]+[(64,128),(-54,128)]
    body = [at(-31+62*i/n,126) for i in range(n+1)]+[(72,128),(-62,128)]
    hole = [at(-25+50*i/n,121) for i in range(n+1)]+[at(25-50*i/n,90) for i in range(n+1)]
    # A frame around the dark window.
    casting(body,Z-24,26,unit_,1.2)
    plate(hole,Z-24.4,.4,face)
    run = [(a,b,Z-25) for a,b in hole]
    tube(run+run[:1],1.5,turned_,8)
    spread = lambda v: -22+44*v
    for r,words_,inward in ((112,(('1',.06),('3',.27),('5',.5),('7',.73),('9',.94)),-1),(103,(('.4',.05),('.8',.27),('1.2',.5),('1.6',.73),('2.0',.95)),1)):
        pts = [(*at(spread(i/24),r),Z-24.9) for i in range(25)]
        tube(pts,.35,white,5)
        for i in range(21):
            a = at(spread(i/20),r)
            b = at(spread(i/20),r+(3.4 if i%5 == 0 else 2)*-inward)
            line(*a,*b,Z-24.9,white,.6)
        for word,v in words_:
            label(*at(spread(v),r-6.6*inward if inward > 0 else r+6),Z-24.8,word,4,white)
    first = len(faces)
    line(*at(0,120),*at(0,92),Z-26,crimson,1)
    moving.append(('Needle DISTANCE',dial_frame(*c,Z-26),first,len(faces)))
    # Clear arc over it with a second row of numbers.
    rim_ = [at(-27+54*i/n,139) for i in range(n+1)]+[at(27-54*i/n,126) for i in range(n+1)]
    start = len(verts)
    verts.extend((a,b,Z-20) for a,b in rim_)
    face_ids(range(start,start+len(rim_)),clear)
    tube([(*at(-27+54*i/n,139.4),Z-20) for i in range(n+1)],.9,nickel,8)
    for word,v in (('50',.14),('40',.32),('30',.5),('20',.7),('15',.88)):
        label(*at(spread(v)*1.1,132),Z-20.4,word,4,dark)
    jewel(-48,120,Z-24,4.4,lens('CAPTURE',GREEN,'1d4a2c'),3)
    with rolled(-55,104,0):
        tall(-58,104,Z-24.4,'ЗАХВАТ',3,4.2)
        tall(67,104,Z-24.4,'ВЫХОД',3,4.4)
    lathe(70,84,[(9,Z-26),(9.6,Z-34),(12.6,Z-35),(13.6,Z-33),(14,Z-10)],turned_,36)
    red_ = lens('BREAK',RED,'6a1416')
    disc(70,84,Z-27,9.4,face,1)
    for a in (0,120,240):
        u, v = way(a)
        lathe(70+u*4,84+v*4,[(.05,Z-31),(2,Z-30.6),(3,Z-28.6),(3,Z-27)],red_,16)
    plate_(ringed(84,112,30,24,3,2),Z-18,30,unit_,1,6,131)
    lathe(86,112,[(.05,Z-26),(7,Z-25.6),(8.6,Z-24),(9,Z-18)],turned_,26)


def glass(X):
    """Reflector: a clear plate with a round top between two black arms, leaning over the lens toward the pilot."""
    def at(x, t, d=0.0):
        """Across it in mm, up it from 0 to 1, and in front of it."""
        z = Z+58-116*t
        return (x*z/Z+X*(1-z/Z),(74-138*t)*z/Z,z-d)
    n = 24
    w = 78
    pts = [(-w*.92,0),(-w,.1),(-w,.44)]+[(-cos(i*tau/2/n)*w,.44+sin(i*tau/2/n)*.56) for i in range(1,n)]+[(w,.44),(w,.1),(w*.92,0)]
    near, back = [at(X+a,t) for a,t in pts], [at(X+a,t,-5) for a,t in pts]
    skin([near+near[:1],back+back[:1]],pane,False,None)
    start = len(verts)
    verts.extend(near)
    face_ids(range(start,start+len(near)),pane)
    tube(near+near[:1],.55,scratch,6)
    for s in (-1,1):
        rows = []
        for t,a,b in ((-.34,0,22),(-.1,0,20),(.1,0,13),(.34,0,8),(.54,0,5)):
            p = at(X+s*(w+2),t)
            rows.append([(p[0]+s*q,p[1]+r,p[2]+r) for q,r in ((0,-b*.4),(7,-b*.4),(7,b*.6),(0,b*.6))])
        loft(rows,unit_)
        rubbed = [at(X+s*(w+2.4),t) for t in (-.3,-.1,.1,.34,.54)]
        tube([(a,b-4,c-4) for a,b,c in rubbed],.5,graze,6)
        for t in (.06,.3):
            p = at(X+s*(w-1),t)
            rod((p[0]-s*4,p[1],p[2]-3),(p[0]+s*6,p[1],p[2]-3),2.6,nickel,14)


# --- Pedestal --------------------------------------------------------------------------------------------
def pedestal():
    half, foot = 80, shape.PEDESTAL[1]
    with leaned(650,Z,radians(13)):
        out = rounded([(-half,652),(half,652),(half,foot),(-half,foot)],4,3)
        casting(out,Z,90,coat_,1)
        rub(out,Z,50,141,(.2,.9))
        scuffs(-half+4,656,half-4,foot-6,60,142)
        flakes([(-70,655,5),(60,900,6),(-74,800,5),(74,720,5)],143)
        # Missiles in an emergency, and the switches beside it.
        cover(-57,682,Z,27,30,19,guard,-.5)
        sub = [(-28,657),(76,657),(76,702),(12,702),(-6,690),(-28,690)]
        plate_(rounded(sub,2,2),Z-1.6,3,cap_,.6,20,144)
        plate_(ringed(-14,667,16,14,1,2),Z-2,2,guard,.4,0)
        label(-14,667,Z-2.4,'АВАР\nПУСК\nСС·РС',3,white)
        tag(2,682,Z-1.6,'ВЗРЫВ',16,6,3)
        rod((-2,671,Z-4),(4,671,Z-4),3,cap_,14)
        solid([[(a,b,c) for a,b in ((2,666),(28,668),(28,675),(2,677))] for c in (Z-15,Z-11)],guard)
        tog(14,684,Z-1.6,1,None,nickel)
        cap(27,690,Z-1.6,12,7)
        for a,b,word in ((44,666,'СБРОС\nТАКТ'),(64,664,'ОБОГРЕВ\nПВД ЧАСЫ')):
            label(a+1,b-4,Z-1.6,word,2.6,white)
            tog(a,b+13,Z-1.6,-1,None,nickel)
        tag(64,695,Z-1.6,'АВАР ПВД',18,6,2.6)
        cased(-5,702,Z,5,lens('EXPLODE',RED,'6a1512'),14,nickel)
        # Oil.
        x, y, r = -40, 715, 15
        oil = lambda v: 232+v*32
        d = dial(x,y,r,Z,3.6,False)
        sector(x,y,r,3.6,oil,((0,1,crimson),(1,3.4,amber_),(3.4,4,azure),(4,8,crimson)))
        scale_marks(x,y,d,r-1.6,oil,range(0,9,2),range(9),.9,white,.2)
        words(x,y,d,r*.52,oil,[(v,str(v)) for v in (0,2,4,6,8)],4)
        label(x,y+8.6,d,'КГ/СМ²',1.9,ivory)
        pointer_('OIL',x,y,d-1.8,r*.92,1.8,.2,None,.16)
        cap(-66,706,Z,13)
        # Lamps of what hangs under the wings.
        green_ = lambda items: [(a,b,GREEN) for a,b in items]
        plate_(ringed(8,739,33,70,2,2),Z-3,5,wire,.7,16,145)
        plate_(ringed(53,739,54,72,2,2),Z-3,5,wire,.7,20,146)
        panes(8,714,Z-3,green_((('POD 3','НУЛЕВ\nРС 3'),('POD 1','НУЛЕВ\nРС 1'),('POD 2','НУЛЕВ\nРС 2'),('POD 4','НУЛЕВ\nРС 4'))),23,9.6,3)
        panes(40,714,Z-3,green_((('WING TANKS','КРЫЛ БАКИ\nПУСТЫ'),('PYLON 1','1 ВНУТР'),('PYLON 3','3 ВНЕШН'),('BOOSTER L','УСКОР\nЛЕВЫЙ'))),22.6,9.6,3)
        panes(66,714,Z-3,green_((('BELLY TANK','ПОДВЕШ\nПТБ'),('PYLON 2','2 ВНУТР'),('PYLON 4','4 ВНЕШН'),('BOOSTER R','УСКОР\nПРАВЫЙ'))),22.6,9.6,3)
        for a in (8,53):
            flute(a,768,Z-3,4,10,20,12)
            label(a-10,768,Z-3,'ДЕНЬ',2.1,white)
            label(a+10,768,Z-3,'НОЧЬ',2.1,white)
        # Dangerous height, set by hand.
        x, y = -40, 785
        plate_(rounded([(-74,746),(-12,746),(-8,752),(-8,822),(-74,822)],4,3),Z-2,3,cap_,.7,18,147)
        disc(x,y,Z-3,25,face,3)
        for i,(word,a) in enumerate((('ВЫКЛ',-128),('50',-84),('100',-44),('150',-14),('200',16),('250',44),('300',72),('400',104))):
            u, v = way(a)
            label(x+u*20.4,y+v*20.4,Z-3,word,4 if i else 2.9,white)
        label(x,y+20.6,Z-3,'МЕТРЫ',2.7,white)
        flute(x,y,Z-3,13,16,-84,22,turned_,True)
        cap(-64,756,Z-2,13)
        cap(-22,756,Z-2,13)
        # Hours of current left in the battery.
        x, y, r = 36, 804, 21
        hours = lambda v: -130+v*26
        d = dial(x,y,r,Z,4)
        scale_marks(x,y,d,r-.3,hours,range(11),[i/2 for i in range(21) if i%2],.9,white,.16)
        words(x,y,d,r*.68,hours,[(i,str(i)) for i in range(11)],4)
        label(x,y+7,d,'АМПЕР·ЧАС',2.6,white)
        pointer_('AMPERE',x,y,d-1.8,r*.92,1.9,.2,None,.14)
        # Cabin: its height and the difference to the air outside.
        x, y, r = -38, 860, 23
        d = dial(x,y,r,Z,4.4)
        rise = lambda v: 230+v*13
        arc(x,y,d-.1,r*.5,4,290,430,azure)
        scale_marks(x,y,d,r-.3,rise,range(0,21,4),range(21),.9,white,.17)
        words(x,y,d,r*.66,rise,[(v,str(v)) for v in (0,4,8,12,16,20)],4)
        label(x,y+8,d,'ВЫСОТА\nВ КАБИНЕ',2.5,white)
        pointer_('CABIN',x,y,d-1.8,r*.92,1.9,.2,None,.14)
        # Brakes of both wheels.
        x, y, r = 36, 864, 21
        d = dial(x,y,r,Z,4)
        for s,side in ((-1,'L'),(1,'R')):
            press = lambda v, s=s: 180-s*-(10+v*9.4) if s > 0 else 180+10+v*9.4
            press = (lambda v: 190+v*9.4) if s < 0 else (lambda v: 170-v*9.4)
            arc(x,y,d-.1,r-.1,1.5,min(press(11),press(16)),max(press(11),press(16)),crimson)
            scale_marks(x,y,d,r-1,press,range(0,17,4),range(17),.9,white,.18)
            words(x,y,d,r*.62,press,[(v,str(v)) for v in (0,4,8,12,16)],3.7)
            pointer_('BRAKE '+side,x,y,d-1.6-(s+1)*.6,r*.9,1.8,.0,None,.14)
        label(x,y+2,d,'КГ/СМ²',2.2,white)
        for a,b in ((-74,660),(-72,740),(-6,836),(-72,898),(0,898),(72,898),(74,784),(6,786)):
            domed(a,b,Z,2.5)
        cable([(-88,656,Z-3),(-87,700,Z-4),(-88,760,Z-3),(-87,830,Z-4)],2.2,cord,4,8)
        # Red wheel of the spare air for the nose leg at its side.
        pts = [(half+6,712+cos(i*tau/40)*33,Z+22+sin(i*tau/40)*33) for i in range(41)]
        tube(pts,3.6,guard,10)
        for a in (0,tau/3,tau*2/3):
            rod((half+6,712,Z+22),(half+6,712+cos(a)*33,Z+22+sin(a)*33),2.2,guard,10)
        rod((half-2,712,Z+22),(half+12,712,Z+22),6,nickel,18)


def behind():
    """What closes the space between the boards and the windscreen."""
    edge = Z+13
    skin([[(-326,284,edge),(0,284,edge),(326,284,edge)],[(-326,650,edge),(0,650,edge),(326,650,edge)]],deep_,False,V((0,0,-1)))
    skin([[(-190,132,edge),(0,132,edge),(160,132,edge)],[(-190,286,edge),(0,286,edge),(160,286,edge)]],shroud,False,V((0,0,-1))) # Behind the sight.
    # Deck under the glass, from the shields to the foot of the windscreen.
    rows = []
    for z,lift,wide in ((Z+60,0,334),(Z+130,4,302),(Z+190,10,262),(Z+300,18,228)): # As wide as the hull there.
        rows.append([(a*wide/334,b-lift,z) for a,b in ((-334,214),(-290,170),(-176,104),(-128,104),(0,106),(110,120),(238,120),(290,160),(334,204))])
    skin(rows,deep_,False,V((0,-1,-.4)))


boards()
flight()
engine()
top_row()
bottom_row()
scope()
upper()
with closer(NEAR):
    sight()
pedestal()
behind()
build('Fishbed instruments', str(Path(__file__).with_suffix('.glb')), 'Fishbed', (-.5,-.95), lit=True, ahead=shape.EYES)

"""Su-15TM front: a black panel of round dials with their edge lamps, stepped up at its left for the
hooded compass, three panels of ten lamp windows, the radar scope in its rubber hood, the
box with the accelerometer and the warning receiver, the gear panel and the narrow pedestal.

Run from repo root in Blender. Coordinates are those of front_kit.py. The panel stands upright;
places on it were solved from photographs of a preserved aircraft.
"""
from contextlib import nullcontext
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import skin, tube
import canopy_kit
import viper_finish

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

for coat,rgb in [(frame,'6c807c'),(rim,'5c5f63'),(screw,'5d5c57'),(panel,'2f3134'),(hood,'2b2d30'),(boot,'1f2123'),(black,'222427'),(face,'0f1112'),
        (key,'35383a'),(alloy,'a9a8a2'),(red,'9c2018'),(yellow,'d09a18'),(white,'e4e4da'),(ivory,'cfd0c4'),(caution,'5a0f12'),(crt,'08130d')]:
    recolor(coat,rgb)
coat_ = paint('Black enamel', '3c3e42', .09, .12, .5) # The panels.
unit_ = paint('Unit frame', '34363a', .09, .12, .46) # Boxes and plates on them.
sage = paint('Cockpit enamel', '6f8480', .11, .08, .55)
deck_ = paint('Side panels', '5b6c68', .10, .10, .55)
moss = paint('Olive drab', '3f7038', .10, .08, .5)
sea = paint('Valve', '4d7377', .14, .05, .45)
turned_ = paint('Turned bezel', '1b1d1f', .1, .15, .42)
pale = paint('Knobs', 'd9cfa8', .14, .05, .5)
chalk = paint('Ivory grips', 'e2e2d8', .16, .0, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
worn = paint('Machined edges', '9a9890', .10, .5, .4)
nickel = paint('Nickel', '8c8a82', .1, .5, .38)
brass = paint('Brass', '7d6a4c', .1, .6, .4)
guard = paint('Guards', 'b3221c', .16, .05, .42)
lime = paint('Rescue', '3c8a44', .14, .05, .42)
seal = paint('Rubber', '1c1e20', .05, .0, .7)
hide = paint('Leather', '26272a', .05, .0, .75)
wheel = paint('Vermilion wheels', '6a4322', .1, .05, .4)
teal = paint('Yellow tags', '2f9a88', .14, .05, .45)
dark = paint('Print on lights', '17191a', .02, .0, .6)
crimson = paint('Scale red', 'c02c22', .2, .0, .6)
amber_ = paint('Orange band', 'd8921c', .2, .0, .6)
scratch = paint('Scuffs', '84857f', .06, .3, .5)
beige = paint('Worn enamel', 'a9a593', .1, .05, .5)
milk_ = paint('Lamp glass', '8d8f8b', .08, .0, .4)
paint('Phosphate', '8a908d', .11, .5, .4)
paint('Engraving', 'd6d6cc', .0, .0, .6)
paint('Padding', '26282a', .05, .0, .66)
line_ = named('Engraving')
GREEN, AMBER, RED, BLUE, WHITE = '5fe88a', 'f0a22c', 'f03a2c', '4a7cf0', 'f4ead0'
Z = 600
V = Vector


# --- Small parts ------------------------------------------------------------------------------------
def smooth(points, n=5):
    return canopy_kit.smooth([V((*p,0)) if len(p) == 2 else V(p) for p in points],n)


def domed(x, y, z=Z, r=2.7, color=None):
    """Black slotted screw, its slot worn bright."""
    disc(x,y,z-.25,r*1.25,shroud,1)
    lathe(x,y,[(.05,z-1.7),(r*.6,z-1.6),(r*.92,z-1),(r,z+.2)],screw if color is None else color,16)
    box(x,y,z-1.8,r*1.5,r*.26,.3,worn if color is None else shroud,angle=x*7+y*13)


def loop(points, z, w=.6, color=None):
    border(points,z,line_ if color is None else color,w)


def rub(points, z, n, seed, size=(.12,.42), closed=True):
    """Bright flakes along an outline."""
    dice = Random(seed)
    pairs = list(zip(points,points[1:]+(points[:1] if closed else [])))
    lengths = [hypot(c-a,d-b) for (a,b),(c,d) in pairs]
    for _ in range(n):
        (a,b), (c,d) = dice.choices(pairs,lengths)[0]
        t, turn = dice.random(), atan2(d-b,c-a)
        box(a+(c-a)*t,b+(d-b)*t,z-.05,dice.uniform(1,5),dice.uniform(*size),.08,scratch,angle=turn+dice.uniform(-.08,.08))


def scuffs(x0, y0, x1, y1, n, seed, z=Z):
    """Fine scratches that hands leave on a plate."""
    dice = Random(seed)
    for _ in range(n):
        box(dice.uniform(x0,x1),dice.uniform(y0,y1),z-.05,dice.uniform(.5,3.4),dice.uniform(.12,.4),.08,scratch,angle=dice.uniform(0,3))


def plate_(points, z, deep=10, color=None, edge=1, chips=14, seed=1):
    casting(points,z,deep,unit_ if color is None else color,edge)
    if chips:
        rub(points,z,chips,seed)


def tag(x, y, z, text, w, h, size, angle=0):
    """Engraved black plate, a little proud of the panel."""
    if angle:
        with rolled(x,y,angle):
            tag(x,y,z,text,w,h,size)
        return
    casting(ringed(x,y,w,h,.8,2),z-.8,1.4,black,.4)
    label(x,y,z-.8,text,size,white)


def post(x, y, z=Z, long=24, r=5):
    """Edge lamp: a black pillar with a slotted cap."""
    lathe(x,y,[(r*.5,z-long-.6),(r*.9,z-long),(r*1.06,z-long+1.4),(r*1.06,z-long+7),(r*.92,z-long+7.6),(r*.92,z-3.4),(r*1.3,z-3),(r*1.36,z+.3)],turned_,20)
    disc(x,y,z-long-.5,r*.55,turned_,.5)
    box(x,y,z-long-.8,r*.9,r*.2,.3,shroud,angle=x+y)
    arc(x,y,z-long-.05,r*.95,.3,-80,40,scratch)


def lampbar(x, y, r, z=Z, spread=46, long=24, held=True):
    """Curved plate over a dial with a pillar at each end."""
    n = 14
    low = [(x+way(a)[0]*(r+1),y+way(a)[1]*(r+1)) for a in [-spread-9+(2*spread+18)*i/n for i in range(n+1)]]
    top = y-r-9
    wide = way(spread+9)[0]*(r+1)
    out = low+[(x+wide+5,low[-1][1]-3),(x+wide+3,top+5),(x+wide-4,top),(x-wide+4,top),(x-wide-3,top+5),(x-wide-5,low[0][1]-3)]
    plate(out[::-1] if sum(a*d-b*c for (a,b),(c,d) in zip(out,out[1:]+out[:1])) < 0 else out,z-2.6,3,unit_)
    rub(out[n+1:],z-2.6,7,round(x*3+y),(.12,.4),False)
    for s in (-1,1):
        post(x+s*(wide-2),top+9.5,z-2.6,long)
    for s in (-1,1) if held else ():
        domed(x+s*wide*.36,top+4.2,z-2.6,1.5)


def dial(x, y, r, z=Z, wide=5, bar=True, holes=True, held=True):
    """Round instrument: black flange with its screws, turned bezel, sunk face and glass."""
    if holes:
        for s,t in ((-1,1),(1,1)) if bar else ((-1,-1),(1,-1),(1,1),(-1,1)):
            domed(x+s*(r+wide)*.8,y+t*(r+wide)*.8,z)
    if bar:
        lampbar(x,y,r+wide,z,held=held)
    lathe(x,y,[(r+.4,z),(r+.7,z-7.6),(r+1.2,z-9.2),(r+wide*.5,z-9.6),(r+wide*.8,z-8.6),(r+wide,z-6),(r+wide+.2,z+1)],turned_,72)
    arc(x,y,z-9.7,r+wide*.55,.22,-70,60,scratch)
    arc(x,y,z-9.7,r+wide*.6,.2,150,210,scratch)
    disc(x,y,z-1,r+.8,face,1)
    disc(x,y,z-8.4,r+.8,clear,.2)
    return z-1.4


def pointer_(name, x, y, z, r, w=2.6, tail=.0, color=None, hub=.1, tip=.97):
    """Pointer with a sharp end and a black boss."""
    first = len(faces)
    plate([(x-w*.5,y+r*tail),(x+w*.5,y+r*tail),(x+w*.5,y-r*.76),(x,y-r*tip),(x-w*.5,y-r*.76)],z,.6,chalk if color is None else color)
    if hub:
        lathe(x,y,[(.05,z-1.2),(r*hub*.7,z-1.1),(r*hub,z-.5),(r*hub,z+.6)],turned_,20)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def window(name, x, y, z, w, h, lip=1.2, color=None):
    """Live face in a thin frame."""
    collar(ringed(x,y,w+2*lip+.6,h+2*lip+.6,1,3),ringed(x,y,w,h,.5,3),z-1,z+1,turned_ if color is None else color,shroud,z)
    screen(name,x,y,z-.3,w+.3,h+.3,shroud)


def tog(x, y, z=Z, lean=1, live=None, tip=None, long=21, side=0):
    """Steel toggle in its nut with a coloured sleeve."""
    lathe(x,y,[(2.4,z-2),(3.6,z-2.6),(4.3,z-1.8),(4.4,z+.2)],nickel,20)
    disc(x,y,z-1.5,2.8,shroud,1)
    first = len(faces)
    d, e = (0,0) if live else (-5*lean,5*side)
    tip = yellow if tip is None else tip
    rod((x+e*.55,y+d*.55,z-long*.55),(x,y,z-1.2),1.5,nickel,12,1.7)
    rod((x+e*.78,y+d*.78,z-long*.78),(x+e*.5,y+d*.5,z-long*.5),2.7,pale,16,2.4)
    rod((x+e,y+d,z-long),(x+e*.77,y+d*.77,z-long*.77),2.9,tip,16,2.75)
    lathe(x+e,y+d,[(.05,z-long-1.3),(1.6,z-long-1.1),(2.6,z-long-.4),(2.9,z-long+.3)],tip,16)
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


def white_knob(x, y, z=Z, long=42, r=7.6, angle=0):
    """Long knurled knob with a white end and an arrow."""
    flute(x,y,z,r,long,0,20,None,False,.98)
    lathe(x,y,[(.05,z-long-1.6),(r*.62,z-long-1.5),(r*.82,z-long-.9),(r*.86,z-long+.4)],chalk,24)
    u, v = way(angle)
    a, b = -v, u
    plate([(x+u*r*.55,y+v*r*.55),(x-u*r*.1+a*r*.34,y-v*r*.1+b*r*.34),(x-u*r*.1-a*r*.34,y-v*r*.1-b*r*.34)][::1 if u*b-v*a > 0 else -1],z-long-1.75,.2,shroud)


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


def cased(x, y, z, r, color, long=16):
    """Lamp at the end of a black sleeve."""
    lathe(x,y,[(r*.98,z-long+1),(r*1.06,z-long),(r*1.3,z-long),(r*1.36,z-long+1.4),(r*1.36,z-3),(r*1.6,z-2.6),(r*1.64,z+.3)],turned_,24)
    lathe(x,y,[(.05,z-long-2.6),(r*.5,z-long-2.4),(r*.86,z-long-1.2),(r,z-long+1)],color,22)


def mushroom(x, y, z, r, tall, color, word=''):
    rod((x,y,z-tall),(x,y,z),r*.42,nickel,16)
    lathe(x,y,[(.05,z-tall-2.4),(r*.6,z-tall-2.3),(r*.92,z-tall-1.4),(r,z-tall-.2),(r*.94,z-tall+1.6),(r*.5,z-tall+2)],color,28)
    if word:
        label(x,y,z-tall-2.4,word,1.7,white)


def around(x, y, z, r, pairs, size, color=white):
    for a,word in pairs:
        u, v = way(a)
        label(x+u*r,y+v*r,z,word,size,color)


def striped_guard(x, y, z, w, h, word, band, angle=0, live=None):
    """Guard with a coloured stripe and a white word, wired shut."""
    with rolled(x,y,angle):
        plate_(ringed(x,y,w*.9,h*1.1,2,2),z-1,2,unit_,.5,4,round(x))
        solid([[(x+s*w*.5,y-h*.46,z-1),(x+s*w*.5,y-h*.4,z-10),(x+s*w*.5,y+h*.36,z-15),(x+s*w*.42,y+h*.5,z-12),(x+s*w*.42,y+h*.46,z-1)] for s in (-1,1)],turned_)
        solid([[(x+s*w*.17,y-h*.41,z-9.6),(x+s*w*.17,y+h*.36,z-15.4),(x+s*w*.17,y+h*.49,z-12.4),(x+s*w*.17,y+h*.36,z-14.4),(x+s*w*.17,y-h*.40,z-8.8)] for s in (-1,1)],band)
        casting(ringed(x,y+h*.05,w*.94,h*.34,.8,2),z-15.6,3.4,chalk,.5)
        label(x,y+h*.05,z-15.6,word,h*.2,dark)


# --- Panels ------------------------------------------------------------------------------------------
CENTRE = [(-256,96),(-244,80),(-142,80),(-130,94),(-130,126),(-118,140),(-78,140),(-69,149),(-69,203),(-56,217),(236,217),(259,228),
    (259,546),(250,556),(176,560),(128,574),(100,606),(93,640),(-97,640),(-103,606),(-128,576),(-170,560),(-248,560),(-257,551)]
RIGHT = [(262,222),(350,222),(364,232),(366,256),(404,274),(432,312),(454,386),(472,462),(486,540),(483,553),(262,558)]
LEFT = [(-440,381),(-262,381),(-262,566),(-440,548),(-448,538),(-447,470)]
SEARCH = [(-430,226),(-262,226),(-262,377),(-438,377),(-441,360)]
SWING = radians(7)
right_side = lambda: turned(262,Z,SWING) # Both side panels are swung toward the pilot.
left_side = lambda: turned(-262,Z,-SWING)


def sheets_():
    for i,(outline,r,n,place) in enumerate(((CENTRE,5,60,nullcontext),(RIGHT,8,30,right_side),(LEFT,6,20,left_side),(SEARCH,6,14,left_side))):
        out = rounded(outline,r,3)
        with place():
            casting(out,Z,6,coat_,1)
            rub(out,Z,n,i+3,(.2,.8))
    # Painted lines that show the pilot the middle of the panel.
    for y0,y1 in ((226,234),(272,298),(352,372),(427,434),(446,462),(500,520),(540,574),(604,632)):
        box(6,(y0+y1)/2,Z-.12,9,y1-y0,.1,chalk)
    for x,y in [(-240,222),(-150,228),(-70,232),(40,226),(110,232),(230,232),(-250,330),(-250,425),(-142,330),(-146,440),(-20,352),(118,370),(145,372),(250,360),(250,470),(-118,560),(-210,556),(140,556),(230,552),(-22,560),(-246,470),(-120,470),(134,462)]:
        domed(x,y,Z,2.3)
    with right_side():
        for x,y in [(278,232),(340,232),(272,372),(272,550),(404,440),(400,540),(436,412),(462,500),(470,545),(384,300),(420,330)]:
            domed(x,y,Z,2.3)
        scuffs(265,240,440,550,26,13)
    with left_side():
        for x,y in [(-430,390),(-270,392),(-270,480),(-270,556),(-366,462),(-440,530),(-372,548),(-426,234),(-270,234),(-270,368),(-432,368)]:
            domed(x,y,Z,2.3)
        scuffs(-435,385,-270,545,24,14)
    scuffs(-250,225,255,555,60,12)


# --- Flight instruments ------------------------------------------------------------------------------
KMH = table([(0,0),(200,25),(300,50),(400,80),(600,107),(800,134),(1000,162),(1200,192),(1400,222),(1600,247),(1800,272),(2000,296),(2200,322),(2500,360)])
MACH = table([(.4,211),(.6,247),(.8,273),(1,297),(1.2,321),(1.4,350),(1.6,375),(1.8,402),(2,430),(2.2,462),(2.5,513)])
CLIMB = table([(-200,130),(-100,160),(-50,190),(-20,218),(0,270),(20,322),(50,350),(100,380),(200,410)])
RADIO = table([(0,244),(20,278),(40,306),(60,340),(80,362),(100,384),(200,423),(300,450),(400,468),(500,480),(600,490)])


def flight():
    # Airspeed, hundreds of kilometres an hour.
    x, y, r = -195, 285, 37
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.4,KMH,[200,300,400,600,800,1000,1200,1400,1600,1800,2000,2200,2500],[250,350]+[v for v in range(450,2500,50) if v%200],1.1,white,.15)
    words(x,y,d,r*.70,KMH,[(v,str(v//100)) for v in (200,300,400,600,800,1000,1200,1400,1600,1800,2000,2200,2500)],6)
    label(x,y-8,d,'СКОРОСТЬ',3.1,white)
    label(x,y+9,d,'КМ/ЧАС ×100',1.9,ivory)
    pointer_('SPEED',x,y,d-2.4,r*.97,2.6,.24,None,.13)

    # Altimeter: hundreds of metres outside, kilometres inside.
    x, y = -196, 379
    d = dial(x,y,r)
    hundred = lambda v: v*36
    scale_marks(x,y,d,r-.4,hundred,range(10),[i/5 for i in range(50) if i%5],1.2,white,.14)
    words(x,y,d,r*.74,hundred,[(i,str(i)) for i in range(10)],6)
    high = lambda v: v*12
    scale_marks(x,y,d-.1,r*.53,high,range(0,30,5),range(30),.7,ivory,.2)
    words(x,y,d-.1,r*.34,high,[(v,str(v)) for v in (5,10,15,20,25)],3.1,ivory)
    label(x,y-4.6,d-.1,'ВЫСОТА',1.9,white)
    label(x,y+4.4,d-.1,'КМ',1.7,white)
    pointer_('KILOMETRES',x,y,d-1.6,r*.54,2.4,.2,ivory,0)
    pointer_('ALTITUDE',x,y,d-3,r*.97,2.6,.24,None,.12)
    flute(x-34,y+33,Z,5.4,13,0,16,None,False)

    # Artificial horizon: the tape moves with the nose, and the aircraft on it banks.
    x, y, r, R = -80, 296, 44, 58
    lathe(x,y,[(R-5,Z-4),(R-4.4,Z-9),(R-3,Z-10.4),(R-.6,Z-10.6),(R+1.6,Z-9),(R+2.6,Z-5),(R+2.8,Z+1)],turned_,96)
    arc(x,y,Z-10.7,R-1.4,.3,-60,50,scratch)
    screen('ATTITUDE',x,y-2,Z-1,92,88,shroud)
    n = 72 # The mask leaves a round window, cut off below over the slip tube.
    hole = []
    for i in range(n):
        a = i*tau/n
        u, v = cos(a)*r, sin(a)*r
        hole.append((x+u,y+min(v,30)))
    collar([(x+cos(i*tau/n)*(R-4.6),y+sin(i*tau/n)*(R-4.6)) for i in range(n)],hole,Z-3.4,Z,black,shroud,Z-.6)
    q = Z-3.5
    for s in (-1,1):
        for a in range(0,61,5):
            u, v = way(s*(90+a))
            long = 5.4 if a%15 == 0 else 3.4
            line(x+u*(r+1.2),y+v*(r+1.2),x+u*(r+1.2+long),y+v*(r+1.2+long),q-.1,white,.9 if a%15 == 0 else .6)
        for a in (15,30,45):
            u, v = way(s*(90+a))
            label(x+u*(r-6.4),y+v*(r-6.4),Z-4.4,str(a),4,white)
        line(x+s*(R+1),y,x+s*(R+7),y,Z-1.4,crimson,1.2)
        line(x+s*(r-3),y,x+s*(r-9),y,Z-4,chalk,1)
    line(x,y-R-2,x,y-R-7,Z-1.4,crimson,1.2)
    first = len(faces) # The aircraft seen from behind.
    for s in (-1,1):
        line(x+s*8,y,x+s*(r-4),y,Z-2.4,chalk,1.1)
        line(x+s*16,y,x+s*16,y+4.4,Z-2.4,chalk,.9)
    arc(x,y,Z-2.4,8.4,1.1,90,270,chalk)
    disc(x,y,Z-2.8,1.6,chalk,.6)
    moving.append(('Needle BANK',dial_frame(x,y,Z-2.4),first,len(faces)))
    # Slip tube.
    b = y+43
    slot_ = smooth([(x-22,b-6),(x-12,b-4.6),(x,b-4),(x+12,b-4.6),(x+22,b-6)],4)
    slot_ = [(p[0],p[1]) for p in slot_]
    tube_ = slot_+[(x+25,b-1),(x+23,b+4)]+[(x+12,b+5.4),(x,b+6),(x-12,b+5.4)]+[(x-23,b+4),(x-25,b-1)]
    plate(tube_,Z-4.8,1.2,chalk)
    first = len(faces)
    disc(x,b+.8,Z-5.4,4.1,shroud,.6)
    moving.append(('Needle SLIP',dial_frame(x,b-58,Z-5),first,len(faces)))
    for s in (-1,1):
        line(x+s*5.2,b-4.2,x+s*5.2,b+5.8,Z-5.9,shroud,.6)
    disc(x,y,Z-8.6,R-4.4,clear,.2)
    for a,c in ((-47,0),(47,0),(-133,1),(133,1)): # Its edge lamps stand around it.
        u, v = way(a)
        if not (a == 47):
            post(x+u*(R+11),y+v*(R+9),Z,26,5.2)
    domed(x+way(62)[0]*(R+8),y+way(62)[1]*(R+8),Z)
    mushroom(x+42,y-49,Z-3,7.4,15,guard,'АРРЕТИР')
    flute(x-47,y+45,Z-2,6,16,30,14)
    disc(x-47,y+45,Z-18.4,4,chalk,.4)

    # Climb, turn and slip in one.
    x, y, r = 64, 308, 42
    d = dial(x,y,r,Z,6)
    scale_marks(x,y,d,r-.4,CLIMB,[-200,-100,-50,-20,0,20,50,100,200],[s*v for s in (-1,1) for v in (5,10,15,30,40,60,70,80,90,120,140,160,180)],1.2,white,.13)
    words(x,y,d,r*.71,CLIMB,[(v,str(abs(v))) for v in (-200,-100,-50,-20,0,20,50,100,200)],5)
    label(x,y-14,d,'М/СЕК',2.2,white)
    label(x-15,y-5,d,'ПОДЪЕМ',1.8,ivory)
    label(x-15,y+6,d,'СПУСК',1.8,ivory)
    arc(x,y+6,d-.2,r*.64,1.1,-44,44,amber_)
    for a in (-44,-29,-15,0,15,29,44):
        u, v = way(a)
        line(x+u*r*.64,y+6+v*r*.64,x+u*r*.50,y+6+v*r*.50,d-.2,amber_,1.2)
    for s in (-1,1):
        label(x+s*13,y-11,d-.2,'45',2.6,amber_)
        line(x+s*(r+4),y+24,x+s*(r+10),y+27,Z-1.4,crimson,1.4)
    box(x,y+16,d-.4,30,7,.6,beige,3)
    first = len(faces)
    disc(x,y+16.4,d-1.4,2.9,shroud,.8)
    moving.append(('Needle BALL',dial_frame(x,y-30,d-1),first,len(faces)))
    for s in (-1,1):
        line(x+s*3.8,y+12.6,x+s*3.8,y+19.4,d-1.6,shroud,.5)
    pointer_('TURN',x,y+6,d-2.6,r*.70,3.4,.56,amber_,0)
    pointer_('CLIMB',x,y,d-4,r*.96,2.2,.3,None,.08)
    disc(x,y,d-5.4,3.4,chalk,.6)
    for s in (-1,1):
        domed(x+s*18,y+r+11,Z)

    # Mach number.
    x, y, r = -98, 411, 37
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.4,MACH,[.4,.6,.8,1,1.2,1.4,1.6,1.8,2,2.2,2.5],[.45,.5,.55]+[v/20 for v in range(13,50) if v%4],1.1,white,.15)
    words(x,y,d,r*.68,MACH,[(v,('%g' % v)) for v in (.4,.6,.8,1,1.2,1.4,1.6,1.8,2,2.2,2.5)],5.4)
    label(x-1,y-11,d,'ЧИСЛО М',3.4,white)
    pointer_('MACH',x,y,d-2.4,r*.97,2.6,.24,None,.13)

    # Radar altimeter with the mark of the dangerous height.
    x, y, r = -165, 504, 37
    d = dial(x,y,r)
    scale_marks(x,y,d,r-.4,RADIO,[0,20,40,60,80,100,200,300,400,500,600],[5,10,15,25,30,35,50,70,90,120,140,160,180,250,350,450,550],1.1,white,.15)
    words(x,y,d,r*.66,RADIO,[(v,str(v)) for v in (0,20,40,60,80,100,200,300,400,600)],5)
    label(x,y+12,d,'МЕТРЫ',3,white)
    label(x,y+18,d,'ВЫСОТА',2.6,white)
    label(x+24,y-25,d-.1,'КАЛИБР',2.2,white,radians(48))
    first = len(faces)
    u, v = way(0)
    plate([(x-2.4,y-r+1),(x+2.4,y-r+1),(x,y-r+6)],d-1,.5,amber_)
    moving.append(('Needle BUG',dial_frame(x,y,d-1),first,len(faces)))
    disc(x,y,d-.4,r*.26,shroud,.5)
    pointer_('RADIO',x,y,d-2.4,r*.96,2.8,.0,None,.2)
    tag(-240,522,Z,'ОПАСНАЯ\nВЫСОТА',28,10,3.2)
    cased(-240,540,Z,4.4,lens('LOW',RED,'3c1a14'),13)


def navigation():
    """Compass under its hood, the selector of weapons and what surrounds them."""
    z = Z-8
    casting(rounded([(-254,97),(-243,82),(-143,82),(-132,95),(-132,204),(-252,204)],5,3),z,9,coat_,1)
    x, y, r = -190, 152, 41
    d = dial(x,y,r,z,4.6,False,False)
    first = len(faces)
    disc(x,y,d-.5,r-1.6,black,.4)
    turn = lambda v: v*10
    scale_marks(x,y,d-.7,r-2,turn,range(0,36,3),[i for i in range(36) if i%3]+[i+.5 for i in range(36)],1,white,.14)
    for i in range(12):
        u, v = way(i*30)
        label(x+u*r*.68,y+v*r*.68,d-.7,'С' if i == 0 else str(i*3),5.2,white,radians(i*30))
        if i%3 == 0:
            plate([(x+u*(r-2.4)-v*-2,y+v*(r-2.4)-u*2),(x+u*(r-2.4)-v*2,y+v*(r-2.4)+u*2),(x+u*(r-8),y+v*(r-8))],d-.8,.2,amber_ if i == 0 else white)
    moving.append(('Needle CARD',dial_frame(x,y,d-.5),first,len(faces)))
    first = len(faces) # Thin pointer to the next point.
    line(x,y+r*.8,x,y+r*.24,d-2,chalk,1.2)
    line(x,y-r*.24,x,y-r*.8,d-2,chalk,1.2)
    plate([(x-2.6,y-r*.68),(x+2.6,y-r*.68),(x,y-r*.86)],d-2.2,.3,chalk)
    moving.append(('Needle ROUTE',dial_frame(x,y,d-2),first,len(faces)))
    first = len(faces) # Broad pointer to the airfield.
    for s in (-1,1):
        line(x+s*1.9,y+r*.72,x+s*1.9,y+r*.2,d-3,ivory,.8)
        line(x+s*1.9,y-r*.2,x+s*1.9,y-r*.66,d-3,ivory,.8)
    plate([(x-3.4,y-r*.62),(x+3.4,y-r*.62),(x,y-r*.80)],d-3.1,.3,ivory)
    moving.append(('Needle FIELD',dial_frame(x,y,d-3),first,len(faces)))
    lathe(x,y,[(.05,d-4.4),(6,d-4.2),(8,d-3.4),(8,d-1.8)],turned_,28)
    label(x+13,y-9,d-1,'КУРС',2.4,white,radians(38))
    plate([(x-2.4,y-r+.4),(x+2.4,y-r+.4),(x,y-r+5.4)],d-3.4,.3,amber_)
    for s,t in ((-1,-1),(1,-1),(1,1)):
        domed(x+s*(r+1),y+t*(r-1),z,2.2)
    mushroom(x-43,y+42,z,8.4,17,beige)
    for s in (-1,0,1):
        post(x+s*30,y-54+abs(s)*3,z,20,4.8)

    # The hood: a bent sheet over the top and down the left side.
    path = [(-126,100),(-130,86),(-142,75),(-190,71),(-240,72),(-259,80),(-269,97),(-272,128),(-268,152)]
    out = [(p[0],p[1]) for p in smooth([(a,b) for a,b in path],4)]
    far = lambda p: Z+12
    near = lambda p: 512 if p[0] > -240 else 512+(p[1]-72)*.36
    inner = [(a+(-190-a)*.035,b+(150-b)*.035) for a,b in out]
    solid([[(a,b,f((a,b))) for (a,b) in out+inner[::-1]] for f in (far,near)],hood)
    tube([(a,b,near((a,b))) for a,b in [((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in zip(out,inner)]],2,seal,10)
    for a in (-160,-205,-240):
        domed(a,84,Z-1,2)
    # Closed between the panel and the side of the hood.
    solid([[(a,b,c) for a,b in ((-240,74),(-258,82),(-268,98),(-271,128),(-270,164),(-240,164))] for c in (Z+2,Z+6)],hood)

    # Beside it: interrogator, weapon selector, unguided launch.
    q = Z
    jewel(-139,143,q,3.6,lens('IFF',WHITE,'6a9aa0'),3)
    label(-120,146,q-.1,'ЗАПРОС',3.2,white)
    label(-141,152.6,q-.1,'КСИ',2.8,white)
    disc(-141,163,q-1.2,6.6,turned_,2)
    box(-141,163,q-1.6,8,1.4,.3,shroud,angle=.9)
    tog(-118,162,q,.5)
    lathe(-94,153,[(3.4,q+2),(3.8,q-2),(5.4,q-3),(6.4,q-1.8),(6.6,q+.2)],brass,24)
    disc(-94,153,q+1,3.8,shroud,1)
    label(-93,166,q-.1,'НЕУПР\nПУСК 62',2.9,white)
    plate_(rounded([(-146,178),(-104,178),(-104,212),(-124,212),(-130,206),(-146,206)],2,2),q-1.6,3,unit_,.5,6,4)
    label(-125,181.6,q-1.6,'РОД ВООР',3,white)
    for a,word,at in ((42,'ПВ',(-116,190)),(80,'УРВ',(-112,197.6)),(118,'62',(-113,205))):
        label(*at,q-1.6,word,3,white)
        u, v = way(a)
        line(-131+u*8.4,199+v*8.4,-131+u*11.4,199+v*11.4,q-1.7,white,.7)
    flute(-131,199,q-1.6,6,15,0,16,nickel,True,.92,'WEAPON')
    striped_guard(-87,194,q,15,36,'НП',guard)
    tag(-172,205,q-8,'ГРОМК ЗГ',26,7,3)
    flute(-154,214,q,6.4,14,-40)
    # Lamp and plate on the strut left of the step.
    plate_(rounded([(-272,140),(-259,140),(-259,212),(-280,212),(-280,176),(-272,168)],2,2),q-4,8,coat_,.6,6,9)
    jewel(-266,122,q-6,6,lens('LOCK',RED,'5a1010'),6)
    plate_(ringed(-266,124,17,22,4,3),q-5,8,coat_,.6,4,8)
    tag(-291,196,q-4,'АВАР\nКСИ',18,12,3.2)
    disc(-291,210,q-5,5.4,turned_,3)


def warning():
    """Three panels of ten windows under their hoods, and the lamp that sends the eye to them."""
    names = (
        [('FIRE L','ПОЖАР\nЛЕВ',RED),('FIRE R','ПОЖАР\nПРАВ',RED),('OIL L','МАСЛО\nЛЕВ',AMBER),('OIL R','МАСЛО\nПРАВ',AMBER),('HYD 1','СИЛОВАЯ\nГИДРО',AMBER),
            ('HYD 2','БУСТЕРН\nГИДРО',AMBER),('GEN L','ГЕНЕР\nЛЕВ',AMBER),('GEN R','ГЕНЕР\nПРАВ',AMBER),('INVERTER','ПРЕОБРАЗ',AMBER),('CABIN','НАДДУВ\nКАБИНЫ',AMBER)],
        [('FUEL LOW','ОСТАЛОСЬ\n1000 КГ',RED),('OVERLOAD','ПЕРЕ-\nГРУЗКА',RED),('TANK 1','I БАК',WHITE),('HOT L','ПЕРЕГРЕВ\nЛЕВ',RED),('TANK 2','II БАК',WHITE),
            ('HOT R','ПЕРЕГРЕВ\nПРАВ',RED),('TANK 3','III БАК',WHITE),('SURGE','ПОМПАЖ',RED),('DROP','ПОДВЕСН\nБАКИ',WHITE),('CHUTE','ПАРАШЮТ',WHITE)],
        [('ENGINE L','ЛЕВЫЙ\nДВИГАТ',GREEN),('ENGINE R','ПРАВЫЙ\nДВИГАТ',GREEN),('AB L','ФОРСАЖ\nЛЕВ',GREEN),('AB R','ФОРСАЖ\nПРАВ',GREEN),('AUTOPILOT','АВТО-\nПИЛОТ',GREEN),
            ('TRIM','ТРИММЕР',GREEN),('RAMPS','КЛИН\nВЫПУЩЕН',GREEN),('AIRBRAKE','ТОРМОЗН\nЩИТКИ',AMBER),('COURSE','НА КУРСЕ',GREEN),('BRAKED','СТОЯН\nТОРМОЗ',AMBER)])
    for x,items,turn in zip((153,220,307),names,(140,-140,140)):
        with right_side() if x > 262 else nullcontext():
            plate_(ringed(x,299,62,92,2,2),Z-5,9,unit_,.7,8,round(x))
            for i,(name,word,rgb) in enumerate(items):
                a, b = x+(-1 if i%2 == 0 else 1)*15.4, 262+(i//2)*14.8
                box(a,b,Z-5.8,25.6,11.8,2,boot,.8)
                box(a,b,Z-6.6,23.6,9.8,2,lens(name,rgb,'85877f'),1.2)
                label(a,b,Z-6.7,word,3.1 if len(word) < 9 else 2.75,dark)
            domed(x,284.6,Z-5,1.7)
            label(x-19,331,Z-5,'НОЧЬ',2.6,white)
            label(x-18,340,Z-5,'ДЕНЬ',2.6,white)
            flute(x+4,336.6,Z-5,4.8,14,turn)
    # Hoods: one over two panels, one over the third.
    for x0,x1 in ((119,254),(273,341)):
        with right_side() if x0 > 262 else nullcontext():
            path = [(x0,300),(x0,262),(x0,249),(x0+4,244),((x0+x1)/2,243),(x1-4,244),(x1,249),(x1,262),(x1,300)]
            near = [594,580,575,574,574,574,575,580,594]
            outer = [(a,b,c) for (a,b),c in zip(path,near)]
            k = lambda a, b: (a+(1.8 if a < (x0+x1)/2-1 else -1.8 if a > (x0+x1)/2+1 else 0),b+(2 if b < 246 else 0))
            inner = [(*k(a,b),c) for (a,b),c in zip(path,near)]
            solid([[(a,b,Z+1) for a,b,_ in outer+inner[::-1]],outer+inner[::-1]],hood)
            tube(outer[1:-1],1.6,seal,8)
            for a,b,c in outer[2:7]:
                box(a,b,c-1.8,4,.5,.1,scratch,angle=.1)
    solid([[(186.4+s*.9,250,Z-4),(186.4+s*.9,250,578),(186.4+s*.9,300,590),(186.4+s*.9,352,593),(186.4+s*.9,352,Z-4)] for s in (-1,1)],hood)
    # Look at the windows!
    tag(12,238,Z,'СМОТРИ ТАБЛО',37,8,3.3)
    plate_(ringed(6,257,24,18,4,3),Z-2,3,unit_,.6,4,2)
    cased(6,257,Z-2,6.2,caution,16)
    mushroom(5,277,Z,3.4,9,guard)
    # Which horizon feeds the pointer.
    plate_(rounded([(-9,290),(18,290),(18,353),(4,362),(-9,353)],3,2),Z-2,3,unit_,.6,8,5)
    label(1,302,Z-2,'АГД-II',3,white)
    label(1,341,Z-2,'АГД-I',3,white)
    label(14.2,322,Z-2,'УКАЗАТЕЛЬ',2.8,white,tau/4)
    tog(2,322,Z-2,.7,None,teal)
    disc(4,354,Z-3,5.6,turned_,2)
    # Jettison of the tanks, the fuel counter, lighting.
    tag(-38,371,Z,'СБРОС\nБАКОВ',22,11,3.3)
    striped_guard(-37,403,Z,19,40,'Б',yellow)
    plate_(ringed(12,394,62,40,2,2),Z-2,3,unit_,.6,6,6)
    window('FUEL',12,396,Z-2,44,25,1.6)
    label(12,378.6,Z-2,'ОСТАТОК КГ',2.8,white)
    plate_(ringed(12,424,96,10,3,3),Z-1.4,2,black,.5,4,6)
    label(-14,424,Z-1.4,'ЛЕВЫЙ БОРТ',3,white)
    label(38,424,Z-1.4,'ПРАВЫЙ БОРТ',3,white)
    lathe(12,424,[(2.4,Z-3),(4.6,Z-4),(5.4,Z-3),(5.4,Z-1)],nickel,20)
    disc(12,424,Z-2,2.6,shroud,1)
    tag(12,440,Z,'ОСВЕЩЕНИЕ\nДОСКА ПРИБОР',42,11,3)
    white_knob(-24,456,Z,40,7,200)
    white_knob(46,456,Z,40,7,160)
    white_knob(10,482,Z,40,7,180)
    tag(8,518,Z,'ОСВЕЩЕНИЕ\nАВАРИЙН',34,10,2.9)
    tog(12,533,Z,1)
    disc(-6,533,Z-1.4,5,turned_,2)


def stores_():
    """Lamps of the pylons above the climb dial."""
    x, y = 77, 238
    plate_(ringed(x,y,86,26,2.4,3),Z-2,3,unit_,.6,8,17)
    label(x,y-9.6,Z-2,'ПОДВЕСКИ',3.2,white)
    for s in (-1,1):
        line(x+s*36,y-5,x+s*10,y-5,Z-2.1,white,.8)
        for k in (36,23,10):
            line(x+s*k,y-5,x+s*k,y-2.4,Z-2.1,white,.8)
    for i,(name,word,a) in enumerate((('STORE 1','I',-36),('STORE 2','II',-23),('STORE 3','III',-10),('STORE 4','III',10),('STORE 5','II',23),('STORE 6','I',36))):
        jewel(x+a,y+3,Z-2,3.3,lens(name,AMBER if abs(a) > 11 else GREEN,'5c4a22' if abs(a) > 11 else '27443a'),2.4)
        label(x+a,y+11,Z-2,word,2.3,white)


# --- Engines -----------------------------------------------------------------------------------------
turns = lambda v: 35+v*3.23
QUARTER = 90


def pair(x, y, r, names, top, words_, f0=9, note=None, wear=0):
    """Two short scales in one case: their needles turn about its upper left and lower right."""
    d = dial(x,y,r,Z,4.2,False,False)
    lampbar(x,y,r+3.4,Z,38,18)
    k = r*.6
    R = r*.83
    for i,(name,(cx,cy),a0,sweep_) in enumerate(((names[0],(x-k,y-k),180,-90),(names[1],(x+k,y+k),270,90))):
        at = lambda v, a0=a0, sweep_=sweep_: a0+sweep_*v/top
        arc(cx,cy,d-.1-i*.1,R*1.01,1,min(at(0),at(top)),max(at(0),at(top)),white if not wear else crimson)
        steps = 10
        for j in range(steps+1):
            u, v = way(at(top*j/steps))
            long = .2 if j%2 == 0 else .1
            line(cx+u*R*(1-long),cy+v*R*(1-long),cx+u*R,cy+v*R,d-.15-i*.1,white,.8)
        for value in words_:
            u, v = way(at(value))
            label(cx+u*R*.64,cy+v*R*.64,d-.1-i*.1,'%g' % value,3.7,white)
        pointer_(name,cx,cy,d-1.6-i,R,1.7,.0,None,.16)
    if note:
        label(x+r*.62,y-r*.56,d-.1,note,2.1,white)
        label(x-r*.62,y+r*.56,d-.1,note,2.1,white)
    return d


def engines():
    for i,(x,side) in enumerate(((99,'L'),(190,'R'))):
        y, r = 411, 37
        d = dial(x,y,r,held=False)
        arc(x,y,d,r-.2,1.5,turns(1),turns(38),crimson)
        for v in (98,100,102,104):
            u, w = way(turns(v))
            line(x+u*r*.98,y+w*r*.98,x+u*r*.86,y+w*r*.86,d-.1,crimson,.9)
        scale_marks(x,y,d,r-.4,turns,range(0,101,10),[v for v in range(0,101,2) if v%10],1.1,white,.14)
        words(x,y,d,r*.68,turns,[(v,str(v)) for v in (20,40,60,80)]+[(100,'100%')],5.8)
        label(x-2,y-10,d,'ОБОРОТЫ',2.7,white)
        label(x-11,y-r-9.8,Z-2.6,'1-РНД',2.7,white)
        label(x+11,y-r-9.8,Z-2.6,'2-РВД',2.7,white)
        for j,name in enumerate(('LOW ','HIGH ')):
            pointer_(name+side,x,y,d-1.8-j*1.6,r*.96,3.6,.0,ivory if j == 0 else chalk,0 if j == 0 else .13)
            first = moving.pop()
            label(x,y-r*.62,d-1.9-j*1.6,str(j+1),3,dark)
            moving.append((*first[:3],len(faces)))
    # Temperatures of both engines, back to back.
    x, y, r = 183, 498, 37
    d = dial(x,y,r)
    heat = lambda v: 186-(v-3)*37.3
    k = 12
    for s,side in ((-1,'L'),(1,'R')):
        at = lambda v, s=s: heat(v)*-s if s > 0 else heat(v)
        arc(x+s*k,y+3,d-(.1 if s > 0 else 0),24.4,1.3,*sorted((at(8.0),at(9.2))),crimson)
        for v in [3+i*.25 for i in range(25)]:
            u, w = way(at(v))
            whole = v == round(v)
            line(x+s*k+u*24,y+3+w*24,x+s*k+u*(19.6 if whole else 21.8),y+3+w*(19.6 if whole else 21.8),d-.15,white,.9 if whole else .5)
        for v in (3,4,5,6,7,8,9):
            u, w = way(at(v))
            if v in (5,6,7) and s > 0:
                continue
            label(x+s*k+u*(15.4 if v not in (5,6,7) else 16.8),y+3+w*(15.4 if v not in (5,6,7) else 16.8),d-.1,str(v),4.4,white)
        label(x+s*14,y-28,d-.1,'Л' if s < 0 else 'П',4,white)
        pointer_('HEAT '+side,x+s*k,y+3,d-1.8-(s+1)*.6,23.6,2.2,.0,None,.32)
    label(x,y-28,d-.1,'×100°С',2.7,white)


def right_panel():
    # Fuel pressure, oil and hydraulics.
    pair(352,394,23.4,('FUEL L','FUEL R'),10,(2,6,10),note='×10')
    d = pair(288,472,23.4,('OIL L','OIL R'),8,(2,4,6,8),note='КГ\nСМ²',wear=1)
    d = pair(353,471,23.4,('HYDRAULIC 1','HYDRAULIC 2'),3,(1,2,3),note='×100',wear=1)
    tag(286,513,Z,'ДАВЛЕНИЕ\nМАСЛА',28,10,2.9)
    plate_(rounded([(306,505),(395,500),(395,510),(350,517),(306,517)],2,2),Z-1,2,black,.5,4,3)
    label(328,511,Z-1,'ГИДРОСИСТЕМЫ\nСИЛОВЫЕ-БУСТЕРН',2.4,white)
    label(376,506,Z-1,'ГИДРОАККУМ.',2.5,white)
    tog(318,532,Z,1,None,None,16)
    # Volts.
    x, y, r = 406, 361, 13.4
    d = dial(x,y,r,Z,3.2,False,False)
    volt = lambda v: 245+v*6.2
    arc(x,y,d,r*.62,1.2,volt(4),volt(24),crimson)
    scale_marks(x,y,d,r-.2,volt,(0,10,20,30),(5,15,25),.8,white,.24)
    words(x,y,d,r*.56,volt,[(0,'0'),(10,'1'),(20,'2'),(30,'3')],3.6)
    label(x,y+7.6,d,'V×10',2.1,white)
    pointer_('BUS',x,y,d-1.6,r*.95,1.6,.2,None,.18)
    # Ramps of the inlets by hand.
    for a,name in ((328,'MANUAL L'),(381,'MANUAL R')):
        cased(a,341,Z,5,lens(name,AMBER,'7a4a12'),15)
    tag(354.5,345,Z,'РУЧНОЕ УПРАВЛ\nЛЕВОЕ ПРАВОЕ',37,11,2.7)
    disc(366,329,Z-1.4,6,turned_,2)
    # Hexagonal cap of the fire handle in its rubber plate.
    x, y = 305, 402
    drop = [(x+way(a)[0]*24,y+4+way(a)[1]*24) for a in range(50,311,20)]+[(x-7,y-30),(x+7,y-30)]
    plate_(drop,Z-1.6,3,boot,.8,8,3)
    lathe(x,y-23,[(1.8,Z-3),(4.6,Z-4),(5.4,Z-2)],nickel,20)
    disc(x,y-23,Z-2.4,2.2,shroud,1)
    hexa = lambda k, z, t=0: [(x+cos(i*tau/6+t)*k,y+4+sin(i*tau/6+t)*k,z) for i in range(6)]
    lathe(x,y+4,[(17,Z-4),(19,Z-6),(20,Z-4),(20,Z-1)],boot,40)
    loft([hexa(13.4,Z-37),hexa(16.6,Z-35),hexa(17.4,Z-31),hexa(17.4,Z-16),hexa(16.4,Z-13)],sea)
    lathe(x,y+4,[(16.6,Z-15),(17.6,Z-14),(17.6,Z-9),(16.8,Z-4)],sea,36)
    lathe(x,y+4,[(.05,Z-36.6),(5.4,Z-36.8),(6,Z-37.4),(7,Z-37)],brass,20)
    # Destruction circuit under its guards.
    destruction(-46)


def destruction(k):
    plate_(rounded([(a+k,b) for a,b in ((440,438),(502,438),(506,474),(504,506),(486,512),(440,512))],3,2),Z-1.6,3,unit_,.6,10,7)
    lathe(451+k,453,[(4.6,Z-2),(5,Z-8),(8,Z-9),(9.4,Z-7),(9.6,Z-1)],wheel,28)
    disc(451+k,453,Z-3,4.8,shroud,1)
    label(473+k,451,Z-1.6,'ВЫКЛ.\nЦЕПИ\nВЗРЫВ',2.7,white)
    mushroom(492+k,448,Z-1.6,4.4,9,guard)
    solid([[(a+k,b,c) for a,b,c in ((443,466,Z-2),(443,470,Z-17),(445,494,Z-19),(454,508,Z-15),(466,508,Z-15),(474,494,Z-19),(475,468,Z-17),(475,464,Z-2))],
        [(a+k,b,c) for a,b,c in ((443,466,Z-1),(443,470,Z-1),(445,494,Z-1),(454,508,Z-1),(466,508,Z-1),(474,494,Z-1),(475,468,Z-1),(475,464,Z-1))]],guard)
    label(459+k,480,Z-19,'ВЗРЫВ',5,white)
    solid([[(478+k+a,b,c) for b,c in ((462,Z-2),(466,Z-14),(492,Z-15),(496,Z-2))] for a in (0,18)],lime)
    jewel(487+k,481,Z-14,3.6,chalk,2,nickel)
    jewel(408,532,Z,3,lens('SELF',WHITE,'b9a878'),2,nickel)


# --- Radar -------------------------------------------------------------------------------------------
SCOPE = (24,134)


def scope():
    """The tube deep in its rubber hood, and the case behind it with its perforated roof."""
    x, y = SCOPE
    z = 552
    front = ringed(x,y,176,140,7,7)
    back = [(a,b+(14 if b < y else 0)) for a,b in front]
    collar(front,ringed(x,y-1,158,130,55,7),z,z+3,unit_,seal)
    loft([[(*p,z+2) for p in front],[(*p,z+150) for p in back]],unit_,False,False)
    face_ids(range(len(verts)-len(back),len(verts)),unit_)
    rub(front,z,26,21,(.2,.9))
    for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
        domed(x+s*80,y+t*62,z,3.4)
    n = 7
    R = lambda w, h, c: ringed(x,y-1,w,h,c,n)
    rows = [(100,96,12,584),(102,98,14,580),(120,108,34,564),(138,118,48,544),(146,122,52,534),(151,126,54,530),(157,130,56,529),(161,133,57,532),(162,134,57,538),(161,133,56,548),(161,133,56,z+2)]
    loft([[(*p,d) for p in R(w,h,c)] for w,h,c,d in rows],seal,True,False)
    pts = [(*p,528.9) for p in R(158,131,56)]
    for i in range(2,len(pts)-3,9):
        tube(pts[i:i+4],.35,scratch,6)
    # Folds of the rubber.
    pts = [(*p,543) for p in R(162.4,134.4,57)]
    tube(pts+pts[:1],1.5,seal,8)
    screen('SCOPE',x,y-1,585,100.4,96.4,crt)
    disc_ = [(*p,583) for p in R(97,93,13)]
    collar([p[:2] for p in [(*p,0) for p in R(101.6,97.6,12)]],[p[:2] for p in disc_],581,584.6,turned_,shroud,584.8)
    # Roof: round holes in staggered rows, seen at a flat angle.
    for i in range(12):
        c = z+10+i*11
        b = y-70+14*(c-z)/150-.35
        for j in range(15):
            a = x-77+j*11+(5.5 if i%2 else 0)
            if a > x+80:
                continue
            start = len(verts)
            for k in range(10):
                t = k*tau/10
                verts.append((a+cos(t)*3.5,b+14*sin(t)*3.9/150,c+sin(t)*3.9))
            face_ids(range(start,start+10),shroud)
    # Knobs at its lower corners and the plate under the hood.
    for s in (-1,1):
        flute(x+s*78,y+40,z,5.4,12,s*30,14)
        lathe(x+s*78,y+53,[(.05,z-4),(3,z-3.8),(4.4,z-2.4),(5,z)],nickel,18)
    label(x-79,y+30,z,'ЯРК',2.8,white)
    label(x+78,y+30,z,'ФОК',2.6,white)


def search():
    """Radar controls, left of the flight instruments."""
    q = Z-1.6
    plate_(rounded([(-426,240),(-268,240),(-268,371),(-432,371)],3,2),q,2.4,unit_,.6,20,18)
    label(-347,246.4,q,'ПУЛЬТ УПРАВЛЕНИЯ РАДИОЛОКАТОРА',3.3,white)
    loop([(-422,253),(-272,253),(-272,302),(-425,302)],q-.1,.7)
    # Power, with the state of the set beside it.
    label(-402,258.6,q,'РАДИОЛОКАТОР',3.5,white)
    lathe(-402,280,[(4,q-3),(6.4,q-4.4),(8.4,q-3.6),(8.8,q+.2)],nickel,28)
    disc(-402,280,q-2.6,4.4,shroud,1)
    first = len(faces)
    rod((-402,280,q-15),(-402,280,q-2),2.4,nickel,14,2.6)
    rod((-402,280,q-31),(-402,280,q-14),4.8,chalk,20,3.2)
    lathe(-402,280,[(.05,q-33.2),(2.8,q-32.8),(4.4,q-31.8),(4.8,q-30.4)],chalk,20)
    moving.append(('Switch RADAR',dial_frame(-402,280,q-3),first,len(faces)))
    label(-387,270,q,'ВКЛ',2.7,white)
    label(-386,291,q,'ВЫКЛ',2.7,white)
    label(-402,297,q,'РЕЗЕРВ',2.6,white)
    for i,(name,word,rgb,base) in enumerate((('SET','БРЛС',GREEN,'1f4a30'),('EMIT','ИЗЛУЧ',AMBER,'5c4212'),('SEARCH','ПОИСК\nЦЕЛИ',GREEN,'1f4a30'),('CAPTURE','ЗАХВАТ\nЦЕЛИ',AMBER,'5c4212'),('ILLUMINATE','ПОДСВЕТ\nЦЕЛИ',RED,'4c1512'))):
        a = -369+i*21.8
        jewel(a,270,q,5,lens(name,rgb,base),3.4)
        label(a,287,q,word,2.7,white)
    # Zone of search: a turned scale with its pointer.
    x, y = -400, 338
    for a in range(-80,81,20):
        u, v = way(a)
        line(x+u*17,y+v*17,x+u*(20.6 if a%40 == 0 else 19),y+v*(20.6 if a%40 == 0 else 19),q-.1,white,.8)
    around(x,y,q,24.6,[(-80,'-30'),(-40,'-15'),(0,'0'),(40,'15'),(80,'30')],2.8)
    label(x,y+22,q,'ЗОНА ОБЗОРА',3,white)
    flute(x,y,q,13,15,0,22,None,True,.92,'ZONE')
    loop([(-372,307),(-272,307),(-272,365),(-372,365)],q-.1,.7)
    for a,b,up,low,lean in ((-356,322,'ДОГОН','ВСТРЕЧА',1),(-331,322,'МЕТЕО','ПОМЕХИ',-1),(-306,322,'АВТОМ','РУЧН',1),(-283,322,'БВБ','ДВБ',1),
            (-343,350,'АППАР','ВЫКЛ',1),(-318,350,'СТРОБ','ВЫКЛ',-1),(-293,350,'ПОМЕХА','ВЫКЛ',1)):
        label(a,b-9.6,q,up,2.4,white)
        label(a,b+9,q,low,2.4,white)
        tog(a,b,q,lean,None,yellow if (a+b)%2 else None,17)
    for a,b in ((-421,245),(-273,245),(-273,367),(-427,367)):
        domed(a,b,q,1.9)


def right_box():
    """Accelerometer and warning receiver under one hood, and the box of switches below them."""
    z = 572
    plate_(rounded([(122,48),(284,46),(288,52),(288,126),(122,126)],3,2),z,30,unit_,1,16,23)
    # Warning receiver: an aircraft among four sectors.
    x, y, r = 164, 88, 30
    d = dial(x,y,r,z,4,False,False)
    ring(x,y,d-.1,r*.98,.5,ivory,.2,60)
    ring(x,y,d-.1,r*.50,.5,ivory,.2,40)
    for a in range(0,360,45):
        u, v = way(a+22.5)
        line(x+u*r*.52,y+v*r*.52,x+u*r*.96,y+v*r*.96,d-.1,ivory,.4)
    for name,a in (('SPO FL',-45),('SPO FR',45),('SPO RR',135),('SPO RL',-135)):
        lit = lens(name,AMBER,'3a2a10')
        n = 8
        pts = [(x+way(a-17+34*i/n)[0]*r*.92,y+way(a-17+34*i/n)[1]*r*.92) for i in range(n+1)]+[(x+way(a+17-34*i/n)[0]*r*.58,y+way(a+17-34*i/n)[1]*r*.58) for i in range(n+1)]
        plate(pts,d-.6,.5,lit)
    jet = [(0,-11),(1.6,-6),(2,-1),(9,5),(9,7),(2,5),(1.8,8.6),(4.6,11),(4.6,12.4),(0,11.6)]
    plate([(x+a,y+b) for a,b in jet]+[(x-a,y+b) for a,b in jet[-2:0:-1]],d-.5,.3,ivory)
    label(x,y-r*.76,d-.1,'СПО',3,white)
    # Accelerometer.
    x, r = 236, 30
    y = 90
    d = dial(x,y,r,z,4,False,False)
    load = lambda v: v*23.2
    arc(x,y,d,r-.2,1.4,load(8),load(10),crimson)
    arc(x,y,d,r-.2,1.4,load(-1),load(1),crimson)
    scale_marks(x,y,d,r-.4,load,range(-4,11,2),range(-5,11),1,white,.16)
    words(x,y,d,r*.64,load,[(v,str(abs(v))) for v in (-4,-2,0,2,4,6,8,10)],5.4)
    label(x,y-9,d,'УСКОР.',2.7,white)
    disc(x,y,d-.3,r*.26,boot,.4)
    first = len(faces)
    line(x,y-r*.3,x,y-r*.9,d-1.2,crimson,1.2)
    moving.append(('Needle PEAK',dial_frame(x,y,d-1.2),first,len(faces)))
    pointer_('LOAD',x,y,d-2.6,r*.96,2.4,.24,None,.12)
    flute(x+31,y+27,z,5.4,12,40,14)
    for a,b in ((131,56),(198,54),(279,54),(131,118),(200,119)):
        domed(a,b,z,2)
    # The hood is open at its left and hangs down at the right.
    path = [(122,54),(136,45),(205,41),(282,40),(295,50),(300,80),(298,134)]
    near = [522,500,470,462,464,474,512]
    inner = [(126,58),(138,49.4),(205,45.4),(279,44.4),(290.4,52.6),(295.4,80),(293.6,133)]
    far = Z-22
    solid([[(a,b,far) for a,b in path+inner[::-1]],[(a,b,c) for (a,b),c in zip(path+inner[::-1],near+near[::-1])]],hood)
    tube(smooth([((a+p)/2,(b+q)/2,c) for (a,b),(p,q),c in zip(path,inner,near)],3),2.2,seal,10)
    skin([[(295,46,far+2),(300,80,far+2),(298,134,far+2)],[(288,52,z+4),(288,90,z+4),(288,130,z+4)]],unit_,False)
    # Switch box.
    z -= 2
    plate_(rounded([(120,130),(292,130),(292,208),(120,208)],3,2),z,46,unit_,1,24,25)
    label(158,135.4,z,'УЧ.ПРОГР.',3.3,white)
    label(212,135.4,z,'ПИТАН.ОР',3.3,white)
    label(251,138,z,'ВЫКЛЮЧИ\nОР',3.2,white)
    jewel(133,144,z,5.6,lens('RECEIVER',AMBER,'b0761c'),4)
    jewel(160,149,z,5.6,lens('MISSILE',BLUE,'1a2a86'),4)
    lathe(184,147,[(3.4,z),(4,z-2.6),(6,z-3),(6.8,z-1.6),(6.8,z+.2)],turned_,24)
    disc(184,147,z-.6,3.8,shroud,1)
    tog(210,150,z,.8)
    flute(238,147,z,5.6,10,30,16,nickel)
    disc(279,144,z-1.4,8,turned_,2)
    for a in range(0,360,40):
        u, v = way(a)
        box(279+u*5,144+v*5,z-3.6,1.4,1.4,1,turned_)
    label(133,158,z,'ИЗЛУЧ.',3,white)
    label(160,163,z,'ППС',3,white)
    label(254,158,z,'НАКАЛ\nРУЧН',2.6,white)
    label(279,158,z,'ТОЧНО',2.6,white)
    # Range of the scope.
    plate_(ringed(136,183,26,40,2,2),z-1,2,unit_,.5,5,26)
    label(136,168,z-1,'ДАЛЬШЕ',3.1,white)
    label(136,199,z-1,'БЛИЖЕ',3.1,white)
    tog(136,184,z-1,1,'RANGE',chalk,24)
    lathe(161,180,[(.05,z-8),(4,z-7.6),(6,z-5.6),(6.4,z-3),(8,z-2.4),(8.2,z+.2)],pale,24)
    label(161,199,z,'ЗПС',3,white)
    label(177,183,z,'СТРОКИ',2.8,white,-tau/4)
    tog(188,178,z,.8)
    disc(233,183,z-1.2,8.4,turned_,2)
    box(233,183,z-1.6,12,1.4,.3,shroud,angle=.8)
    lathe(209,188,[(3,z),(3.6,z-2.4),(5.6,z-2.8),(6.4,z-1.4),(6.4,z+.2)],turned_,24)
    disc(209,188,z-.6,3.4,shroud,1)
    tog(258,182,z,.8)
    tog(279,182,z,.8)
    label(270,200,z,'ГРУБО',3,white)
    label(268,166,z,'ПРИЦЕЛ',2.6,white)
    for a,b in ((125,135),(287,135),(287,203),(208,166)):
        domed(a,b,z,2)


# --- Left: gear and flaps ------------------------------------------------------------------------------
def gear():
    q = Z
    plate_(ringed(-352,390,104,13,2,2),q-1.6,2,unit_,.5,8,31)
    label(-378,390,q-1.6,'ЗАКРЫЛКИ\nАВАР. ТЯНИ',3.4,white)
    disc(-345,390,q-3,6.6,turned_,3)
    label(-321,390,q-1.6,'УПС',3.4,white)
    cased(-303,388,q,5.2,lens('BLC',AMBER,'a8741c'),12)
    # Front view of the aircraft with its three wheels and four windows.
    x, y = -372, 424
    plate_(ringed(x,y,134,48,3,3),q-2,3,unit_,.7,12,32)
    outline = [(-56,-9),(-34,-9),(-30,-13),(-22,-13),(-17,-7),(-14,-7),(-10,-14),(-2,-14),(2,-7),(5,-7),(10,-13),(18,-13),(22,-9),(42,-9)]
    loop_ = [(x-8+a,y+b) for a,b in outline]
    border(loop_,q-2.1,line_,1,False)
    border([(x-8-56,y-9),(x-8-56,y-5),(x-8-36,y-3),(x-8-30,y+1),(x-8-22,y+1),(x-8-17,y-2),(x-8-11,y-1),(x-8-1,y-1),(x-8+5,y-2),(x-8+10,y+1),(x-8+18,y+1),(x-8+24,y-3),(x-8+42,y-5),(x-8+42,y-9)],q-2.1,line_,1,False)
    index = paint('Gear locked','2c4a38',.10,.0,.35)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = tuple((c/255)**2.2 for c in bytes.fromhex(GREEN))+(1,)
    for a,b in ((-26,7),(-6,5),(14,7)):
        box(x-8+a,y+b,q-3,10,8,2,boot,.8)
        box(x-8+a,y+b,q-3.6,8.4,6.4,1.6,index,.8)
    for a,b,name,word,rgb in ((50,-13,'GEAR UP','УБРАНО',WHITE),(50,1,'GEAR MOVES','ШАССИ',RED),(-51,9,'EXTEND','ВЫПУСТИ\nШАССИ',RED)):
        box(x+a,y+b,q-3,26,11,2,boot,.8)
        box(x+a,y+b,q-3.6,24,9,1.6,lens(name,rgb,'85877f'),1)
        label(x+a,y+b,q-3.7,word,2.8,dark)
    label(x-14,y+17,q-2,'НОЧЬ',2.8,white)
    label(x-34,y+19,q-2,'ДЕНЬ',2.8,white)
    label(x+20,y+19,q-2,'КОНТРОЛЬ ЛАМП',2.8,white)
    flute(x-22,y+19,q-2,4.6,13,60,14)
    # Flaps for take-off.
    cased(-291,413,q,5,lens('FLAPS 15',GREEN,'17402a'),12)
    tag(-291,429,q,'ВЗЛЕТ\nЗАКРЫЛ-\nКИ 15°',22,14,3)
    # Gear lever in its slot.
    plate_(ringed(-271.4,428,15,72,3,3),q-3,4,unit_,.6,8,33)
    collar(ringed(-271.4,432,8,48,2,3),ringed(-271.4,432,5,44,2,3),q-4,q-1,nickel,shroud,q+.4)
    box(-271.4,432,q+.2,6,46,1,shroud)
    tag(-275,391,q-3,'УБРАНО',21,6,3.1)
    tag(-276,470,q-3,'ВЫПУЩ.',21,6,3.1)
    p = V((-271.4,430,q-2))
    first = len(faces)
    rod(tuple(p+V((-3,0,-104))),tuple(p),3.4,turned_,18,2.7)
    rod(tuple(p+V((0,0,-10))),tuple(p),4.6,nickel,18)
    k = p+V((-7,0,-112))
    lathe_ = [[(k.x+h,k.y+cos(i*tau/36)*rr,k.z+sin(i*tau/36)*rr) for i in range(36)] for rr,h in ((.1,-8),(6,-8),(8,-6.6),(12,-7),(14.6,-5.4),(15.6,-2.6),(15.6,2.6),(14.6,5.4),(12,7),(8,6.6),(6,8),(.1,8))]
    solid(lathe_,wheel,True)
    for s in (-1,1):
        rod((k.x+s*7,k.y,k.z),(k.x+s*8.8,k.y,k.z),3.4,nickel,16)
    for i in range(9): # Tread worn into the wheel.
        a = i*tau/9
        box(k.x,k.y+cos(a)*15.5,k.z+sin(a)*15.5,9,.9,.9,scratch)
    moving.append(('Handle GEAR',Matrix.Translation((p.x*.001,p.z*.001,-p.y*.001)),first,len(faces)))
    # Emergency handles: red blades on black shafts.
    for (a,b),(c,d,e),word,tip in (((-430,394),(-441,402,494),'ЗАКРЫЛКИ',8),((-398,452),(-409,474,506),'ШАССИ',10)):
        rod((c,d,e),(a,b,q),4.4,turned_,18)
        lathe(a,b,[(5,q-5),(8,q-4),(9,q)],nickel,20)
        with rolled(c,d,radians(tip)):
            out = [(cos(i*tau/28)*(10 if abs(sin(i*tau/28)) < .9 else 9),sin(i*tau/28)*40) for i in range(28)]
            solid([[(c+u*k_,d+v*k_,e-h) for u,v in out] for k_,h in ((.8,-5),(1,-2.4),(1,2.4),(.84,5))],guard,True)
            label(c,d,e-5.1,word,6.4 if len(word) < 7 else 5.4,white,-tau/4)
            line(c-6.4,d-26,c-6.4,d+26,e-4.6,scratch,.4)
    tag(-392,456,q,'ШАССИ АВАР. ТЯНИ\nИ ПОВЕРНИ ВПРАВО',52,11,2.8)
    # Pressure in the cabin, and oxygen.
    x, y, r = -400, 500, 27
    d = dial(x,y,r,Z,4.4,False,False)
    lampbar(x,y,r+4,Z,40,18)
    drop = lambda v: 270+v*300
    scale_marks(x,y,d,r-.3,drop,[-.02*5,0,.2,.4,.6],[.05,.1,.15,.25,.3,.35,.45,.5,.55],1,white,.18)
    words(x,y,d,r*.62,drop,[(0,'0'),(.2,'0.2'),(.4,'0.4'),(.6,'0.6')],4.2)
    arc(x,y,d,r-.2,1.3,drop(.42),drop(.6),crimson)
    label(x,y+9,d,'ПЕРЕПАД\nДАВЛЕН',2.6,white)
    label(x+2,y+17,d,'КГ/СМ²',2,ivory)
    pointer_('PRESSURE',x,y,d-2,r*.95,2.2,.2,None,.14)
    x, y, r = -336, 506, 27
    d = dial(x,y,r,Z,4.4,False,False)
    lampbar(x,y,r+4,Z,40,18)
    store = lambda v: 292+v*136/150
    scale_marks(x,y,d,r-.3,store,(0,50,100,150),range(0,151,10),1,white,.18)
    words(x,y,d,r*.64,store,[(50,'50'),(100,'100'),(150,'150')],4.4)
    label(x,y-4,d,'КГ/СМ²',2.1,ivory)
    collar(ringed(x,y+9,30,17,5,4),ringed(x,y+9,26,13,4,4),d-1,d+.4,black,shroud,d-.2)
    screen('BREATH',x,y+9,d-.4,26,13,shroud)
    label(x,y+21,d,'КИСЛОРОД',2.8,white)
    pointer_('FLOW',x,y-1,d-2,r*.93,1.9,.12,None,.13)
    tag(-286,494,q,'МАЛАЯ\nВЫСОТА',22,10,2.7)
    tog(-286,512,q,1)
    tag(-286,528,q,'ВЫКЛ.',20,6,2.8)
    disc(-286,543,q-1.4,6,turned_,2)


# --- Below ------------------------------------------------------------------------------------------------
def lower():
    # Clock, and the distance to the airfield.
    x, y, r = -75, 509, 31
    d = dial(x,y,r,Z,4.6,False)
    scale_marks(x,y,d,r-.3,lambda v:v*6,range(0,60,5),range(60),1,white,.14)
    words(x,y,d,r*.70,lambda v:v*30,[(i,str(i)) for i in (1,2,4,5,7,8,10,11,3,9)]+[(12,'12'),(6,'6')],5)
    ring(x,y+10,d-.1,8,.5,ivory,.3,30)
    scale_marks(x,y+10,d-.1,8,lambda v:v*6,range(0,60,10),range(0,60,5),.5,ivory,.24)
    label(x,y-9,d,'АЧС',2.6,ivory)
    pointer_('HOUR',x,y,d-1.6,r*.56,2.8,.16,None,0)
    pointer_('MINUTE',x,y,d-2.6,r*.86,2,.16,None,.12)
    needle('SECOND',x,y+10,d-1.2,7,.2,.8,crimson,.1)
    for s in (-1,1):
        rod((x+s*25,y+31,Z-13),(x+s*25,y+31,Z),4.2,guard if s < 0 else nickel,18,4.6)
    x, y, r = 95, 511, 31
    d = dial(x,y,r,Z,4.6,False)
    label(x,y-16,d,'ДАЛЬНОСТЬ',3.6,white)
    collar(ringed(x,y,44,19,2,3),ringed(x,y,40,15,1,3),d-1.6,d+.4,black,shroud,d-.2)
    screen('DISTANCE',x,y,d-.4,40,15,shroud)
    label(x,y+15,d,'КМ',4.4,white)
    label(x,y+22,d,'РСБН',2.6,ivory)
    # Marker beacon, the test of the 62 and what lies between the dials.
    cased(-181,444,Z,5.6,lens('MARKER',GREEN,'164032'),17)
    tag(-160,434,Z,'МРП',18,6.4,3.3)
    tag(-236,437,Z,'62-\nЗЕМЛЯ',21,11,3.2)
    disc(-212,444,Z-1.4,6,nickel,2)
    disc(-212,444,Z-1.6,3.6,shroud,.4)
    post(-240,452,Z,18,4.6)
    post(-112,452,Z,24,4.8)
    # Pedestal, its foot nearer to the pilot.
    with leaned(640,Z,radians(19)):
        out = rounded([(-97,642),(93,642),(93,752),(82,764),(-86,764),(-97,752)],5,3)
        casting(out,Z,6,coat_,1)
        rub(out,Z,24,41,(.2,.8))
        scuffs(-90,650,88,755,16,42)
        for x,names,top,marks_,word in ((-52,('BRAKE L','BRAKE R'),24,(6,12,18,24),'ДАВЛЕНИЕ\nВ ТОРМОЗАХ'),(48,('AIR 1','AIR 2'),2,(.5,1,1.5,2),'БАЛЛОНЫ\nВОЗДУХА')):
            pair(x,697,25,names,top,marks_,note='КГ\nСМ²' if x < 0 else '×100',wear=1)
            tag(x,738,Z,word,44,12,3.2)
        tag(0,722,Z,'ПЕРЕДН\nКОЛЕСО',24,11,2.8)
        tog(0,743,Z,-1,None,None,18)
        for x,y in ((-90,650),(86,650),(-90,757),(86,757),(0,655)):
            domed(x,y,Z,2.4)
    tag(-52,622,Z,'ТОРМОЗ КОЛЕС',38,8,2.9)
    jewel(-14,602,Z,5.4,lens('NOSE WHEEL',BLUE,'14205c'),4)
    white_knob(8,588,Z,30,6.6,160)
    tag(56,614,Z,'ПОДВЕСКИ СБРОС',42,8,2.9)
    cased(38,596,Z,5,lens('JETTISON',AMBER,'a06a18'),12)
    mushroom(66,594,Z,6,9,guard)


def behind():
    """What closes the space between the panel and the windscreen."""
    # Upright plate behind the panel, from the deck to the walls; the deck rises to the foot of the windscreen.
    side = [(262,152),(330,205),(446,300),(474,400),(490,500)]
    skin([[(-x,y,Z+13) for x,y in side],[(0,y,Z+13) for x,y in side],[(x,y,Z+13) for x,y in side]],deck_,False,V((0,0,-1)))
    y = 131
    rows = [[(k*x,b,c) for k in (-1,-.6,-.2,.2,.6,1)] for x,b,c in ((262,152,613),(237,140,700),(207,130,800),(206,128,860))]
    skin(rows,sage,False,V((0,-1,0)))
    # A green box across the deck, with its row of bolts.
    solid([[(a,b,c) for b,c in ((136,740),(114,748),(110,756),(110,810),(136,810))] for a in (-158,176)],moss)
    for a in range(-146,170,29):
        lathe(a,124,[(.05,741.6),(3,741.8),(4,743),(4.4,745)],nickel,14)
    # Conduits and boxes on both sides of the scope.
    tube(smooth([(-200,136,640),(-150,126,690),(-96,124,724),(-92,128,746)],5),7,sage,14)
    tube(smooth([(206,132,640),(190,120,690),(150,122,724),(130,128,746)],5),9,sage,14)
    tube(smooth([(-96,144,625),(-92,126,650),(-110,120,690),(-140,126,732)],5),3.4,named('Rubber'),10)
    solid([[(a,b,c) for b,c in ((148,628),(100,632),(98,640),(98,700),(142,706))] for a in (-128,-74)],unit_)
    rod((-190,112,628),(-190,106,732),25,frame,28)
    for c in (650,718):
        rod((-190,112-(c-628)*.058,c),(-190,112-(c-621)*.058,c+7),26.2,nickel,28)
    # Struts of the right box down to the deck.
    for a in (150,262):
        rod((a,120,Z-6),(a-20,146,660),6,sage,14)


sheets_()
flight()
navigation()
warning()
stores_()
engines()
with right_side():
    right_panel()
scope()
with left_side():
    search()
    gear()
right_box()
lower()
behind()
build('Flagon instruments', str(Path(__file__).with_suffix('.glb')), 'Flagon', (-.5,-.92), lit=True)

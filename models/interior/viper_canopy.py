"""F-16 canopy sills: a black band with a row of large nuts, the woven seal of the canopy on top
of it, the grab bars, and the walls that turn outboard below, with their frames. The canopy is
one piece of glass: only its rear frame shows, behind the seat.

Run from repo root in Blender. Coordinates are those of front_kit.py.
"""
from math import cos, sin, tau, radians
from pathlib import Path
import random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *

front_kit.PRINTED = True

for coat,rgb in [(boot,'1c1e20'),(black,'222426'),(alloy,'b9bcbb')]:
    recolor(coat,rgb)
band = paint('Black enamel', '434649', .06, .2, .5)
nut = paint('Canopy nuts', '6d716e', .08, .5, .42)
cloth = paint('Seal cloth', '3a3c3e', .03, .0, .9)
wall = paint('Cockpit enamel', '43474a', .08, .1, .62)
frame_ = paint('Inner wall', '363a3d', .08, .1, .65)
bar = paint('Grab bars', '3b3f43', .1, .25, .45)
steel = paint('Nickel', 'a9aca9', .1, .55, .35)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pad = paint('Padding', '35373a', .05, .0, .8)
yellow_ = paint('Rescue', 'c79a22', .1, .1, .5)

FRONT, REAR = 900, -480
SIDE, OUT = 476, 572 # Face of the band, and the wall below it.
DECK = 706


def sill(z):
    """Height of the upper edge of the band: it falls a little toward the nose."""
    return 391+(z-268)*.036


def lines(s, places, stations):
    return [[Vector((s*x,sill(z)+y,z)) for z in stations] for x,y in places]


def hexagon(p, out, r, tall, color, turn=0, lip=.86):
    """Nut with a broken edge and the round end of its bolt."""
    out = out.normalized()
    u = Vector((0,0,1))
    v = out.cross(u).normalized()
    u = v.cross(out)
    def row(k, h):
        return [p+out*h+(u*cos(turn+i*tau/6)+v*sin(turn+i*tau/6))*r*k for i in range(6)]
    rod(p-out*2,p+out*1.2,r*1.14,band,28)
    loft([row(1,0),row(1,tall-1.2),row(lip,tall)],color)
    rod(p+out*(tall-.4),p+out*(tall+.7),r*.6,boot,20)
    rod(p+out*(tall-.2),p+out*(tall+1.5),r*.5,color,20,r*.44)


stations = [REAR+(FRONT-REAR)*i/46 for i in range(47)]
dice = random.Random(3)
for s in (-1,1):
    # --- Band, its rolled edges, and the seal on top ---------------------------------------------
    skin(lines(s,[(480,-3),(477.4,-1.6),(SIDE,1.6),(SIDE,80),(SIDE+1.6,84),(SIDE+7,86.4),(SIDE+16,87)],stations),band)
    # The seal is a woven strip that lies unevenly.
    wave = [dice.uniform(-1.2,1.2) for _ in stations]
    rows = []
    for k,(x,y) in enumerate([(478,-1),(478,-5),(481,-8.6),(488,-11),(496,-12.6),(503,-13),(506,-11.4),(507,-6)]):
        rows.append([Vector((s*(x+(w if k < 3 else 0)),sill(z)+y+w*.6*(1-abs(k-3)/5),z)) for z,w in zip(stations,wave)])
    skin(rows,cloth)
    # Black frame of the canopy outside it.
    skin(lines(s,[(506,-9),(508,-15),(514,-17.6),(522,-16),(526,-9),(528,30)],stations),boot,True,Vector((-s,-1,0)))
    skin([[p+Vector((0,.1,0)) for p in row] for row in lines(s,[(528,30),(530,120)],stations)],boot,False,Vector((s,0,0)))
    # Nuts along the band, dark slots between and below them.
    out = Vector((-s,0,0))
    for i in range(-15,8):
        z = 268+i*48-s*2
        if z < REAR+20:
            continue
        p = Vector((s*SIDE,sill(z)+20,z))
        hexagon(p,out,9.4,7,nut,dice.uniform(0,tau))
        q = Vector((s*SIDE,sill(z+24)+52,z+24))
        dome(q,out,2.8,band,.35,10)
    # --- Wall below: outboard under the band, then down to the deck -------------------------------
    steps_ = [(SIDE+16,87),(SIDE+30,92),(SIDE+58,108),(OUT-14,134),(OUT-3,170)]
    rows = lines(s,steps_,stations)+[[Vector((s*OUT,y,z)) for z in stations] for y in (600,DECK+230)]
    skin(rows,wall)
    # Skin of the fuselage. Nobody sees it, but the sun would shine through a wall this thin.
    skin(lines(s,[(530,118),(OUT+16,150)],stations)+[[Vector((s*(OUT+16),y,z)) for z in stations] for y in (600,DECK+230)],boot,False,Vector((s,0,0)))
    # Frames that carry the band.
    for z in (520,310,100,-110,-320):
        t = 11
        shape = [(SIDE+10,86),(SIDE+14,112),(SIDE+44,150),(OUT-26,210),(OUT-18,300),(OUT-14,DECK-sill(z)+6),(OUT+4,DECK-sill(z)+6),(OUT+4,120),(SIDE+60,90)]
        near, far = [[Vector((s*x,sill(z)+y,z+d)) for x,y in shape] for d in (-t,t)]
        loft([near,far] if s > 0 else [near[::-1],far[::-1]],frame_)
        edge = [Vector((s*x,sill(z)+y,z)) for x,y in shape[:6]]
        for a,b in zip(edge,edge[1:]): # Flange along its free edge.
            d = (b-a).normalized()
            n = Vector((-s*abs(d.y),-s*0-abs(d.x),0)).normalized()
            if n.dot(a) > 0:
                n = -n
            w = Vector((0,0,22))
            skin([[a-w,a+w],[b-w,b+w]],frame_,False)
        for k in (.35,.8):
            q = edge[2].lerp(edge[3],k)
            for e in (-16,16):
                dome(q+Vector((0,0,e)),Vector((-s,-.6,0)),3,nut,.5,10)
    # Stringer, wires in their clips along the wall.
    for y,r in ((560,4.6),(570,3.4),(578,4)):
        tube([Vector((s*(OUT-8-(y%3)),y+sin(z*.02)*1.4,z)) for z in range(-460,560,60)],r,boot,8)
    for z in range(-420,560,140):
        box(s*(OUT-8),569,z-7,16,32,14,nut,2)

    # --- Grab bar ------------------------------------------------------------------------------------
    path = [(474,444,574),(456,450,562),(441,459,537),(420,427,300),(415,414,150),(417,412,124),(430,418,104),(452,428,92)]
    pts = [Vector((s*x,y,z)) for x,y,z in path]
    smooth_ = [pts[0]]
    for a,p,b in zip(pts,pts[1:],pts[2:]):
        u, v = a-p, b-p
        d = min(26,u.length*.46,v.length*.46)
        for j in range(6):
            t = j/5
            smooth_.append(p+u.normalized()*d*(1-t)**2+v.normalized()*d*t*t)
    smooth_.append(pts[-1])
    tube(smooth_,12.4,bar,20)
    # Its feet: a dark casting behind, a flange in front.
    foot = [(s*(SIDE-34),426),(s*(SIDE-2),414),(s*(SIDE+3),418),(s*(SIDE+3),462),(s*(SIDE-14),470),(s*(SIDE-34),452)]
    if s < 0:
        foot = foot[::-1]
    loft([[(x,y,z) for x,y in foot] for z in (34,106)],boot)
    rod(Vector((s*(SIDE+2),443,575)),Vector((s*(SIDE-5),443.5,575)),21,bar,28)
    for a in (.8,2.4,4,5.5):
        q = Vector((s*(SIDE-5),443.5+15*sin(a),575+15*cos(a)))
        dome(q,out,2.8,steel,.5,10)

    # --- Latch plate on the band, behind the bar -------------------------------------------------------
    y = sill(-90)
    shape = [(-168,30),(-150,24),(-30,24),(-12,30),(-12,58),(-36,70),(-146,70),(-168,58)]
    near, far = [[Vector((s*(SIDE-h),y+v-6,z)) for z,v in shape] for h in (-1,7)]
    loft([near,far] if s < 0 else [near[::-1],far[::-1]],band)
    for z,v in ((-154,34),(-26,34),(-60,60),(-120,60)):
        dome(Vector((s*(SIDE-7),y+v-6,z)),out,3.4,steel,.5,12)
    rod(Vector((s*(SIDE-4),y+42,-90)),Vector((s*(SIDE-13),y+42,-90)),16,nut,32)
    rod(Vector((s*(SIDE-13),y+42,-90)),Vector((s*(SIDE-17),y+42,-90)),7,steel,20)
    if s < 0:
        # Lever of the canopy lock under it, with its yellow stripe.
        tube([Vector((-SIDE-8,496,-20)),Vector((-SIDE-16,492,30)),Vector((-SIDE-24,496,96)),Vector((-SIDE-30,506,190))],5,nut,12)
        loft([[(x,y_,z) for x,y_ in ((-540,508),(-540,522),(-512,506),(-512,492))][::-1] for z in (190,330)],yellow_)
    else:
        # Rest for the wrist, folded against the wall: a forked bracket and its pad.
        for z,r in ((118,30),(136,30),(154,28)):
            rod(Vector((528,560,z)),Vector((528,560,z+14)),r,nut if z != 136 else steel,36)
        loft([[(x,y_,z) for x,y_ in ((508,548),(540,548),(540,590),(508,590))] for z in (-40,120)],nut)
        for z in (40,86):
            rod(Vector((508,566,z)),Vector((501,566,z)),8,steel,6)
        box(520,540,-36,40,20,150,pad,6,bevel=4)
        tube([Vector((556,470,60)),Vector((544,520,52)),Vector((530,556,40))],9,nut,14)

    # Dark plate that shuts what shows past the ends of the panel.
    box(s*462,540,796,150,330,4,shroud)

# --- Rear frame of the canopy, and the shelf behind the seat -------------------------------------
arch = []
for i in range(41):
    a = tau/2*i/40
    c, d = cos(a), sin(a)
    arch.append((abs(c)**.72*(1 if c > 0 else -1)*508,sill(REAR)-8-(sill(REAR)+262)*d**.8))
arch = [(508,DECK)]+arch+[(-508,DECK)]
rows = [[Vector((x*k,(y-60)*k+60,REAR+h)) for x,y in arch] for h,k in ((8,1.03),(6,.985),(-4,.965),(-40,.955),(-50,.965),(-54,1.03))]
skin(rows,band)
for i in range(4,39,2):
    x, y = arch[i]
    p = Vector((x*.962,(y-60)*.962+60,REAR-20))
    dome(p,-Vector((x,y-60,0)),5,nut,.5,12)
skin([[Vector((x,y,z)) for x in (-OUT,-260,0,260,OUT)] for y,z in ((sill(REAR)+20,REAR-40),(sill(REAR)+26,REAR-6),(DECK+40,REAR+2))],frame_,False)

build('Viper canopy','models/interior/viper_canopy.glb','Viper_canopy',station='seat',lit=True)

"""MiG-29 canopy bow: a pale casting with worn paint and a band of pink sealant along its outer
edge, whose feet widen into the sills; its three unfolded mirrors, the magnetic compass, the
brackets of the head-up display, the windscreen frame and the cockpit walls.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes; see Bow
in canopy_kit.py.
"""
from math import cos, sin, tau, radians, atan2
from pathlib import Path
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'34755f'),(rim,'376554'),(panel,'343637'),(hood,'2c2e2f'),(boot,'242628'),(black,'282a2b'),(face,'1f2122'),(alloy,'b9b7ac'),(yellow,'b9a83e')]:
    recolor(coat,rgb)
casting = paint('Bow enamel', '34755f', .10, .10, .5)
dull = paint('Channel enamel', '2d6652', .09, .10, .55)
groove = paint('Groove', '254f41', .06, .05, .7)
reveal = paint('Anodized sill', '3a7d67', .10, .12, .55)
wall = paint('Cockpit enamel', '34755f', .10, .08, .6)
worn = paint('Machined edges', 'c3cac2', .12, .4, .4)
sealant = paint('Sealant', '7d4a45', .10, .0, .7)
faded = paint('Faded sealant', '935b54', .10, .0, .7)
steel = paint('Nickel', 'a9aca6', .10, .55, .35)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pale = paint('Knobs', 'cdd0c6', .16, .1, .45)
pad = paint('Padding', '2f3032', .05, .0, .8)
seal = paint('Rubber', '242628', .08, .05, .7)
case_ = paint('Map case', '9d987f', .08, .05, .7)
silver = paint('Mirror', '20282c', .1, .0, .2)

bow = Bow(.22,600,.3,-460)
place, on_bow, edge, behind = bow.place, bow.on, bow.edge, bow.behind
# The laws of its edges, and the angle in degrees where each leaves the bow for the sill.
GLASS = (.3777, .1181, -.1549, .1418, -.0344), 108 # Where the windscreen begins.
GROOVE = (.4325, .1264, -.0660, .0584, -.0109), 105 # Step between its two bands.
PINK = (.4766, .2333, -.2953, .2135, -.0447), 101 # Inner side of the sealant.
RIM = (.4996, .2958, -.4047, .3081, -.0730), 99 # Outer edge.


def at(law, degrees):
    return radius(law[0],radians(degrees))


def segment(s, a, b):
    """Outline of an unfolded mirror: a strip of even width along the bow, its ends rounded."""
    side = lambda d, k: on_bow(s,d,at(GLASS,abs(d))-.005+k*.108)
    steps_ = [a+2.6+(b-a-5.2)*i/8 for i in range(9)]
    return [side(d,0) for d in steps_]+[side(b-.5,.12),side(b,.32),side(b,.68),side(b-.5,.88)] \
        +[side(d,1) for d in steps_[::-1]]+[side(a+.5,.88),side(a,.68),side(a,.32),side(a+.5,.12)]


def slotted(p, out, r=5):
    """Large round screw with a slot."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    rod(p-out*1,p+out*.7,r*1.25,groove,18)
    rod(p+out*.7,p+out*2.4,r,steel,18,r*.82)
    a = p.x*.31+p.y*.17
    w = u*cos(a)+v*sin(a)
    rod(p-w*r*.72+out*2.3,p+w*r*.72+out*2.3,r*.13,boot,5)


def raised(s, a0, a1, near_, far_, lift, color):
    """Block that stands on the bow between two angles, with its corners off."""
    steps_ = [a0+(a1-a0)*i/6 for i in range(7)]
    ring_ = [(a,near_(a)) for a in steps_]+[(a,far_(a)-(.006 if a in (steps_[0],steps_[-1]) else 0)) for a in steps_[::-1]]
    rows = [[on_bow(s,a,r+k*(.003 if i < 7 else -.003),h) for i,(a,r) in enumerate(ring_)] for h,k in ((-14,0),(lift-1.5,0),(lift,1))]
    for p,q in zip(rows,rows[1:]):
        skin([p+p[:1],q+q[:1]],color,False)
    tile([verts.append(tuple(v)) or len(verts)-1 for v in rows[-1]],color,False)


def print_on(p, across, out, word, size, color=white):
    """Letters on any surface, read along `across`."""
    start = len(verts)
    label(0,0,0,word,size,color)
    down = across.cross(out).normalized()
    down = down if down.y > 0 else -down
    for i in range(start,len(verts)):
        a,b,_ = verts[i]
        verts[i] = tuple(p+across*a+down*b)


for s in (-1,1):
    glass, step, pink, rim_ = (flip(s,edge(law,rail)) for law,rail in
        ((GLASS,(396,256)),(GROOVE,(410,236)),(PINK,(424,220)),(RIM,(432,214))))
    # From the windscreen out: a dark return, a lip that stands proud, the sunk web, a rib and
    # a step down to the outer band, which turns towards the sealant.
    skin([behind(glass,90),behind(glass,20)],shroud,False)
    skin([behind(glass,20),deeper(glass,4)],casting)
    inner = [(.0,4),(.02,-3),(.05,-6),(.11,-7),(.15,-6),(.17,-2),(.19,7),(.24,9),(.74,9),(.79,7),(.81,-1),(.83,-5),(.88,-6.4),(.93,-5),(.96,0)]
    skin([deeper(blend(glass,step,k),d) for k,d in inner],casting)
    skin([deeper(blend(glass,step,.96),0),deeper(step,20)],dull)
    skin([deeper(step,20),deeper(blend(step,pink,.10),21),deeper(blend(step,pink,.16),17)],groove)
    skin([deeper(blend(step,pink,.16),17),deeper(blend(step,pink,.2),10),deeper(blend(step,pink,.28),8),deeper(blend(step,pink,.6),5),deeper(blend(step,pink,.88),2.6),deeper(pink,4)],casting)
    # Sealant, brighter where hands rub it, a black line and the bright edge of the frame.
    skin([deeper(pink,4),deeper(blend(pink,rim_,.06),.6),deeper(blend(pink,rim_,.3),-.6)],faded)
    skin([deeper(blend(pink,rim_,.3),-.6),deeper(blend(pink,rim_,.7),-.4),deeper(blend(pink,rim_,.86),1)],sealant)
    skin([deeper(blend(pink,rim_,.86),1),deeper(rim_,2)],seal)
    skin([deeper(rim_,2),behind(blend(pink,rim_,1.15),12),behind(blend(pink,rim_,1.2),70)],seal)

    for a in (8,33,45,70,92):
        slotted(on_bow(s,a,at(GLASS,a)*.52+at(GROOVE,a)*.48,-8.6),-on_bow(s,a,.6),4)

    # --- Mirror down the side of the bow, unfolded ---------------------------------------------
    framed_mirror('RIGHT' if s > 0 else 'LEFT',segment(s,42,84),30,boot,casting,silver,4.4)
    # Its two hinges, on lugs that reach over the step.
    for a in (52,74):
        raised(s,a-2.6,a+2.6,lambda d: at(GROOVE,d)-.012,lambda d: at(GROOVE,d)*.35+at(PINK,d)*.65,13,casting)
        slotted(on_bow(s,a,at(GROOVE,a)*.6+at(PINK,a)*.4,13),-on_bow(s,a,.6),3.4)
        rod(on_bow(s,a-2.2,at(GROOVE,a)-.012,17),on_bow(s,a+2.2,at(GROOVE,a)-.012,17),4.6,casting,16)

    # --- Bracket of the head-up display, bolted to the crown -----------------------------------
    corner = [(.190,-.236),(.228,-.222),(.214,-.186),(.198,-.150),(.180,-.150),(.174,-.190)]
    outline = [place(s*x,y,14) for x,y in corner]
    out = -(sum(outline,Vector())/6).normalized()
    rows = [[p-out*20 for p in outline],[p+out*2 for p in outline],[p.lerp(sum(outline,Vector())/6,.07)+out*3.4 for p in outline]]
    for p,q in zip(rows,rows[1:]):
        skin([p+p[:1],q+q[:1]],casting,False)
    tile([verts.append(tuple(v)) or len(verts)-1 for v in rows[-1]],casting,False)
    for x,y in ((.197,-.220),(.213,-.214),(.188,-.194),(.204,-.188)):
        slotted(place(s*x,y,17),out,3.2)
    rod(place(s*.176,-.166,16),place(s*.202,-.166,16),5.4,casting,16)

    # --- Grab plates at the foot of the windscreen ---------------------------------------
    for a0,a1,near_,far_,lift,color in ((97.4,108,-.006,.052,9,casting),(95.6,107,-.008,.026,20,reveal)):
        raised(s,a0,a1,lambda a: at(GLASS,a)+near_,lambda a: at(GLASS,a)+far_,lift+7,color)

    # --- Windscreen frame, from the foot of the bow, past the ends of the dash --------------------
    stations = (430,480,530,590,660,740,840)
    top = [(.800,.440),(.738,.436),(.716,.432),(.716,.428),(.712,.418),(.70,.40),(.66,.37)]
    low = [(.810,.57),(.750,.56),(.728,.55),(.722,.54),(.718,.53),(.70,.50),(.66,.46)]
    rows = [[Vector((s*x*z,y*z,z)) for (x,y),z in zip(row,stations)] for row in (top,low)]
    under = [[Vector((s*max(x,490 if y > 400 else 0),y,z)) for z,x in zip(stations,(440,452,466,478,490,520,560))] for y in (380,470,700,960)]
    band = [deeper(rows[0],20),rows[0],deeper(blend(*rows,.12),-1.5),deeper(blend(*rows,.86),-1.5),rows[1]]
    skin(band[:2],seal,False)
    skin(band[1:],casting)
    skin([rows[1],*under],wall,False)
    for p,way_ in spaced(blend(*rows,.5)[1:],46,30):
        dome(p-p.normalized()*1.5,-p,3.4,reveal,.45,10)

    # --- Walls under the sills ------------------------------------------------------------------
    aft = (470,330,200,80,-60,-200,-330,-460)
    lower = [(398,256),(404,270),(424,320),(452,372),(486,420),(490,480),(490,700),(490,960)]
    # Their upper edge follows the sill to the foot of the bow; the rows below it even that out.
    crest = glass[bow.steps-8:]
    sheet = [crest]
    for i,(x,y) in enumerate(lower[1:],1):
        k = max(0,1-i/4)
        sheet.append([Vector((s*x+(p.x-s*lower[0][0])*k,y+(p.y-lower[0][1])*k,p.z+min(i,3)*8*(p.z > 400))) for p in crest])
    skin(sheet,wall,False)
    out_ = rim_[bow.steps+7:]
    skin([out_]+[[p+Vector((s*x,y,0)) for p in out_] for x,y in ((26,30),(60,98),(76,196))],seal,False,Vector((s,-1,0)))
    def on_wall(k, z, lift=0):
        """A place on the wall: `k` runs down the rows of `lower`."""
        i = min(int(k),len(lower)-2)
        (x0,y0),(x1,y1) = lower[i],lower[i+1]
        t = k-i
        n_ = Vector((-(y1-y0),(x1-x0),0)).normalized()
        return Vector((s*(x0+(x1-x0)*t+n_.x*lift),y0+(y1-y0)*t+n_.y*lift,z)), Vector((s*n_.x,n_.y,0))
    # Smooth padded box along the sill, with rounded ends and its two holes.
    def on_box(u, z, k=1):
        p, n_ = on_wall(.5+1.75*u,z)
        return p+n_*(25*k*(1-abs(2*u-1)**4)**.5-3)
    rows = []
    for i in range(25):
        t = i/24
        k = min(1,(1-(1-min(1,min(t,1-t)*14))**2)**.5+.02)
        rows.append([on_box(j/12,344-t*700,k) for j in range(13)])
    skin(rows,casting)
    tube([row[2]+Vector((0,0,0)) for row in rows[1:-1]],.7,reveal,5)
    for z in (296,226,20,-60):
        p, n_ = on_box(3.5/12,z), on_wall(1,z)[1]
        n_ = (on_box(4/12,z)-on_box(3/12,z)).cross(Vector((0,0,1))).normalized()*(1 if s*n_.x < 0 else -1)
        rod(p-n_*2,p+n_*.8,3.6,shroud,16)
    # Rows of rivets and large screws below it.
    for z in range(-430,440,58):
        for k,shift in ((2.55,0),(3.25,26)):
            p, n_ = on_wall(k,z+shift)
            if z+shift < 455:
                dome(p,n_,6.5,reveal,.3,14)
    for k,z in ((2.35,380),(2.9,180),(2.9,-40),(2.4,60),(2.4,-240)):
        p, n_ = on_wall(k,z)
        slotted(p,n_,8)
    # Dark padded strip, and the hinge plate at its front.
    rows = []
    for i in range(9):
        z = 470-i*930/8
        rows.append([on_wall(4.02+.86*j/8,z)[0]+on_wall(4.4,z)[1]*(1+13*(1-abs(j/4-1)**3)) for j in range(9)])
    skin(rows,pad)
    for j in (0,8):
        tube([row[j] for row in rows],1.6,rim,6)
    p, n_ = on_wall(3.6,396)
    hinge = [(-26,-14),(10,-20),(26,-4),(24,12),(-14,18),(-28,6)]
    along, down = Vector((0,0,1)), n_.cross(Vector((0,0,1))).normalized()
    loft([[p+along*u+down*v+n_*h for u,v in hinge] for h in (-10,9)],sealant)
    rod(p+along*8+n_*8.6,p+along*8+n_*10,7,shroud,18)
    rod(p+along*-10+n_*9,p+along*-10+n_*10,3,shroud,12)

    if s < 0:
        # Stencil of a part number on the padding.
        spot, n_ = on_wall(4.44,250)
        print_on(spot+n_*15,Vector((0,0,1)),n_,'523-0702-9003',13)
    else:
        # Case of the maps on the right wall, with its hinges.
        rows = []
        facing = (on_wall(1.9,0)[1]+on_wall(3.9,0)[1]).normalized()
        for h in (6,34):
            rows.append([on_wall(k,z)[0]+facing*h for k,z in ((1.75,206),(1.75,-110),(3.86,-110),(3.86,206))])
        loft([row[::-1] for row in rows],case_)
        for k0,k1 in ((1.7,2.5),(2.9,3.7)):
            a_, b_ = on_wall(k0,210)[0]+facing*24, on_wall(k1,210)[0]+facing*24
            rod(a_,b_,6,case_,16)
        for k,z in ((2,100),(2,-60),(3.5,100),(3.5,-60)):
            p, n_ = on_wall(k,z)
            slotted(p+facing*34,facing,5)

# --- Mirror across the crown ------------------------------------------------------------------
framed_mirror('CROWN',segment(1,-28,28),30,boot,casting,silver,4.4)
for a in (-14,14):
    s = 1 if a > 0 else -1
    raised(s,abs(a)-2.6,abs(a)+2.6,lambda d: at(GROOVE,d)-.012,lambda d: at(GROOVE,d)*.35+at(PINK,d)*.65,13,casting)
    slotted(on_bow(s,14,at(GROOVE,14)*.6+at(PINK,14)*.4,13),-on_bow(s,14,.6),3.4)

# --- Magnetic compass, hanging from the right of the bow ----------------------------------------
c = place(.252,-.028,8)
with turned(c.x,c.z,-atan2(c.x,c.z)):
    x, y, z = c
    compass_card(x,y,z,'СВЮЗ')
    # Body: a dark sphere cut open in front of the card.
    n = 40
    rows = []
    for j in range(9):
        a = radians(38+j*142/8)
        rows.append([(x+29*sin(a)*cos(i*tau/n),y+29*sin(a)*sin(i*tau/n),z-29*cos(a)) for i in range(n+1)])
    skin([[Vector(p) for p in row] for row in rows],hood,True,Vector((0,0,-1)))
    face_z = z-29*cos(radians(38))
    r = 29*sin(radians(38))
    # Front plate with its window.
    for a,b,w,h in ((0,-13.6,38,9),(0,14.4,38,10),(-17.6,0,6,20),(17.6,0,6,20)):
        box(x+a,y+b,face_z-1,w,h,3,hood,1)
    ring(x,y,face_z-1.6,23.6,5,panel,8)
    rod((x,y-9,face_z-1.4),(x,y+9.4,face_z-1.4),.5,white,6)
    label(x,y+15,face_z-1.2,'КИ-13',4,white)
    box(x,y+27,z-6,38,10,26,hood,4,bevel=2)
    for u in (-1,1):
        for v in (-1,1):
            rod((x+u*17,y+v*19,face_z+3),(x+u*17,y+v*19,face_z+9),4.6,panel,16)
            dome(Vector((x+u*17,y+v*19,face_z+3)),Vector((0,0,-1)),3.4,steel,.5,12)
    # Arm up to the bow.
    plate([(x-13,y-24),(x+13,y-24),(x+2,y-88),(x-26,y-88)],z-6,16,hood)

build('Fulcrum canopy','models/interior/fulcrum_canopy.glb','Fulcrum_canopy',station='seat',lit=True)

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
from canopy_kit import *

for coat,rgb in [(frame,'27695d'),(rim,'2a5d53'),(panel,'2a2d2e'),(hood,'1d1f20'),(boot,'17181a'),(alloy,'b9b7ac'),(yellow,'b9a83e')]:
    recolor(coat,rgb)
casting = paint('Bow enamel', '27695d', .10, .10, .5) # Too smooth for the baked grain.
dull = paint('Channel enamel', '21574c', .09, .10, .55)
groove = paint('Groove', '1c443c', .06, .05, .7)
reveal = paint('Anodized sill', '347f71', .10, .12, .55)
wall = paint('Cockpit enamel', '2c7869', .10, .08, .6)
worn = paint('Machined edges', 'c3cac2', .12, .4, .4)
sealant = paint('Sealant', '633630', .10, .0, .7)
faded = paint('Faded sealant', '7a4a41', .10, .0, .7)
stain = paint('Primer', 'b7a23a', .08, .05, .7)
steel = paint('Nickel', 'a9aca6', .10, .55, .35)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pale = paint('Knobs', 'cdd0c6', .16, .1, .45)
pad = paint('Padding', '2b2c2f', .05, .0, .9)
seal = paint('Rubber', '1b1c1e', .08, .05, .7)
tint = paint('Tinted plate', '4f7d5c', .12, .0, .3)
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


def chip(points, grow, color=stain):
    """Flat patch of worn paint."""
    start = len(verts)
    middle = sum(points,Vector())/len(points)
    verts.extend(tuple(p-middle.normalized()*grow) for p in points)
    tile(list(range(start,len(verts))),color,False)


def scuff(s, law, degrees, k, long, wide, color=stain):
    """Ragged streak along the bow, a share `k` of the way from one edge to the next."""
    low, high = law
    points = []
    for i in range(12):
        a = i*tau/12
        d = degrees+long*cos(a)*(1+.25*sin(i*2.3+degrees))
        r = at(low,d)*(1-k)+at(high,d)*k+wide*sin(a)*(1+.4*cos(i*1.7+degrees))
        points.append(on_bow(s,d,r))
    chip(points,1.6,color)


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
    # From the windscreen out: a dark return, a rounded lip and the inner band.
    lip = blend(glass,step,.10)
    skin([behind(glass,90),behind(glass,20)],shroud,False)
    skin([behind(glass,20),deeper(glass,4)],casting)
    skin([deeper(glass,4),deeper(lip,-2.4),deeper(blend(glass,step,.3),-4),deeper(blend(glass,step,.72),-2.6),deeper(blend(glass,step,.93),1)],casting)
    for run in (slice(bow.steps-10),slice(bow.steps+bow.turn,None)): # Hands do not reach the corner between.
        tube(deeper(glass,3)[run],1.1,worn,6)
    # The step, then the outer band, which turns towards the sealant.
    skin([deeper(blend(glass,step,.93),1),deeper(step,6)],dull)
    skin([deeper(step,6),deeper(blend(step,pink,.14),6.4),deeper(blend(step,pink,.22),.6)],groove)
    skin([deeper(blend(step,pink,.22),.6),deeper(blend(step,pink,.5),-2.6),deeper(blend(step,pink,.82),-1.4),deeper(pink,1.6)],casting)
    tube(deeper(blend(step,pink,.22),.2),.7,worn,5)
    # Sealant, brighter where hands rub it, a black line and the bright edge of the frame.
    skin([deeper(pink,1.6),deeper(blend(pink,rim_,.3),.2)],faded)
    skin([deeper(blend(pink,rim_,.3),.2),deeper(blend(pink,rim_,.86),1)],sealant)
    skin([deeper(blend(pink,rim_,.86),1),deeper(rim_,2)],seal)
    tube(deeper(rim_,2),.9,worn,6)
    skin([deeper(rim_,2),behind(blend(pink,rim_,1.15),12),behind(blend(pink,rim_,1.2),70)],seal)

    # Paint worn down to the primer where the pilot climbs in and out.
    for law,a,k,long,wide,color in ((GLASS,GROOVE),24,.35,3.6,.006,stain),((GLASS,GROOVE),31,.7,1.2,.004,worn),((GLASS,GROOVE),82,.5,3,.009,stain),((GROOVE,PINK),50,.6,2.4,.005,worn),((GLASS,GROOVE),97,.7,2,.010,worn),((GROOVE,PINK),88,.4,3.4,.006,worn),((GLASS,GROOVE),66,.25,1.6,.006,stain):
        scuff(s,law,a+(3 if s > 0 else 0),k,long,wide,color)
    for a in (8,33,45,70,92):
        slotted(on_bow(s,a,at(GLASS,a)*.45+at(GROOVE,a)*.55,2),-on_bow(s,a,.6),4)

    # --- Mirror down the side of the bow, unfolded ---------------------------------------------
    framed_mirror('RIGHT' if s > 0 else 'LEFT',segment(s,42,84),22,boot,pale,silver)

    # --- Bracket of the head-up display: a clear tinted plate bolted to the crown -------------
    corner = [(.196,-.246),(.224,-.236),(.200,-.180),(.176,-.180)]
    top = [place(s*x,y,8) for x,y in corner]
    loft([[p+Vector((0,0,d)) for p in (top if s > 0 else top[::-1])] for d in (0,3)],tint)
    for x,y in ((.180,-.212),(.196,-.214),(.179,-.198),(.194,-.199)):
        p = place(s*x,y,9)
        dome(p,-p,4.6,panel,.8,14)
        dome(p-p.normalized()*3,-p,2,rim,.7,10)

    # --- Grab plates at the foot of the windscreen ---------------------------------------
    for a0,a1,near_,far_,lift,color in ((97.4,108,-.006,.052,9,casting),(95.6,107,-.008,.026,20,reveal)):
        steps_ = [a0+(a1-a0)*i/6 for i in range(7)]
        ring_ = [(a,at(GLASS,a)+near_) for a in steps_]+[(a,at(GLASS,a)+far_-(.006 if a in (steps_[0],steps_[-1]) else 0)) for a in steps_[::-1]]
        rows = [[on_bow(s,a,r,h) for a,r in ring_] for h in (-4,lift-1.5,lift)]
        for p,q in zip(rows,rows[1:]):
            skin([p+p[:1],q+q[:1]],color,False)
        tile([verts.append(tuple(v)) or len(verts)-1 for v in rows[-1]],color,False)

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
    tube(rows[0],1.2,worn,8)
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
    rows = []
    for i in range(25):
        t = i/24
        z = 344-t*700
        k = min(1,(1-(1-min(1,min(t,1-t)*14))**2)**.5+.02)
        ring_ = []
        for j in range(13):
            u = j/12
            p, n_ = on_wall(.5+1.75*u,z)
            h = 25*k*(1-abs(2*u-1)**4)**.5
            ring_.append(p+n_*(h-3))
        rows.append(ring_)
    skin(rows,casting)
    tube([row[2]+Vector((0,0,0)) for row in rows[1:-1]],.7,reveal,5)
    for z in (296,226,20,-60):
        p, n_ = on_wall(.95,z)
        rod(p+n_*18,p+n_*20.8,3.6,shroud,16)
    # Rows of rivets and large screws below it.
    for z in range(-430,440,58):
        for k,shift in ((2.55,0),(3.25,26)):
            p, n_ = on_wall(k,z+shift)
            if z+shift < 455:
                dome(p,n_,6.5,reveal,.3,14)
    for k,z in ((2.35,380),(2.9,180),(2.9,-40),(2.4,60),(2.4,-240)):
        p, n_ = on_wall(k,z)
        slotted(p,n_,8)
    for k,z,long,wide in ((2.3,330,34,3),(2.8,240,46,3.4),(3.4,300,60,4),(2.2,90,26,3),(3.3,60,40,3)):
        points = []
        for i in range(12):
            a = i*tau/12
            p, n_ = on_wall(k+wide*.018*sin(a)*(1+.5*cos(i*1.9)),z+long*cos(a)*(1+.3*sin(i*2.7)))
            points.append(p+n_*.6)
        start = len(verts)
        verts.extend(tuple(p) for p in points)
        tile(list(range(start,len(verts))),stain,False)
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
framed_mirror('CROWN',segment(1,-28,28),22,boot,pale,silver)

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

build('Fulcrum canopy','models/interior/fulcrum_canopy.glb','Fulcrum_canopy',station='seat')

"""Su-35S canopy bow: a round casting with a bolted channel, whose feet widen into the sills;
its three mirrors, the frame of the windscreen, the cockpit walls, two lamps, and the pipes of
the air that end in nozzles beside the pilot.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: every
edge is one smooth law of level tangents (right, down), and only then gets its distance.
"""
from functools import partial
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
import front_craft
from front_craft import lathe, casting as cast, ringed, phillips, collar, slanted, bat
from canopy_kit import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'557b83'),(rim,'5b5d55'),(screw,'7f8782'),(panel,'26282a'),(hood,'242626'),(boot,'1b1c1c'),(alloy,'b9b7ac'),(yellow,'e0b81e'),(black,'191a19')]:
    recolor(coat,rgb)
casting = paint('Bow enamel', '557b83', .10, .10, .46)
wall = paint('Cockpit enamel', '4b7084', .10, .08, .55)
fitting = paint('Side panels', '517784', .10, .1, .5)
worn = paint('Machined edges', 'b9c3c2', .12, .4, .42)
steel = paint('Nickel', 'a3a7a6', .10, .55, .35)
bronze = paint('Brass', '857a62', .1, .55, .42)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pale = paint('Knobs', 'd6d7d2', .16, .1, .4)
paint('Phosphate', '6c706a', .11, .2, .5)
seal = paint('Rubber', '2a2b2c', .08, .05, .7)
primer = paint('Primer', '9a7c62', .05, .05, .7)
cord = paint('Braided sleeve', '5a5650', .05, .0, .8)
lens_ = paint('Lamp glass', '6f7f7c', .0, .1, .15)
silver = paint('Mirror', '20282c', .1, .0, .2)
dice = Random(35)

HUB = .22 # The edges are measured as angles about this point, from the crown to the foot.
# Distance to the hub at the angle a: c0 + c2 a^2 + c3 a^3 + c4 a^4 + c5 a^5, and the angle in
# degrees where the edge leaves the bow for the sill.
GLASS = (.5076, -.0031, .0758, -.0110, -.0047), 110 # Where the windscreen begins.
LINE = (.5416, -.0039, .1363, -.0869, .0199), 114 # Worn edge of the return.
RIDGE = (.5630, -.0207, .1494, -.0853, .0181), 115 # Rounded edge of the bow.
NEAR_WALL = (.5800, -.0460, .2053, -.1198, .0248), 114 # The channel of the bolts, inner side.
FAR_WALL = (.6120, -.0786, .2784, -.1737, .0389), 112 # Its outer side.
RIM = (.6640, -.1427, .3590, -.1998, .0402), 111
BOLTS = (.5945, -.0960, .3268, -.2168, .0494)
NEAR, RAKE = 460, .3 # Distance of the bow at eye level; its crown sits forward of its feet.
STEPS, TURN, AFT = 150, 14, -460

bow = Bow(HUB,NEAR,RAKE,AFT,STEPS,TURN)
place, on_bow, edge, behind = bow.place, bow.on, bow.edge, bow.behind


def depth(i):
    """How open the channel is: whole, but for a bridge near the foot; it fades along the sill."""
    a = i/STEPS*113
    if i >= STEPS:
        return 1-ease((i-STEPS-6)/9)
    return max(1-ease((a-103.6)/1.5),ease((a-106.6)/1.5))


def rubbed(a, b, c, wide=1.3, share=.4, color=None, long=(3,9), gap=(2,10)):
    """Slivers where the enamel has gone from the edge `b` between the rows `a` and `c`."""
    i = dice.randint(1,8)
    while i < len(b)-10:
        n = dice.randint(*long)
        if dice.random() < share:
            k = [0]+[dice.uniform(.3,1)*wide for _ in range(n-1)]+[0]
            m = [q*dice.uniform(.5,1.1) for q in k]
            lift = lambda p: p-p.normalized()*.22
            piece = list(zip(a[i:i+n+1],b[i:i+n+1],c[i:i+n+1]))
            if len(piece) < n+1:
                break
            skin([[lift(q+(p-q).normalized()*u) for (p,q,r),u in zip(piece,k)],[lift(q) for p,q,r in piece],
                [lift(q+(r-q).normalized()*u) for (p,q,r),u in zip(piece,m)]],worn if color is None else color,False)
        i += n+dice.randint(*gap)


def nut(p, out, r, washer, tall=1, sink=0):
    """Painted nut on its washer with the end of the bolt standing out."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    def ring_(k, h, n, turn=0):
        return [p+out*(h-sink)+(u*cos(turn+i*tau/n)+v*sin(turn+i*tau/n))*k for i in range(n)]
    turn = p.x*.31+p.y*.17
    loft([ring_(washer,-3,24),ring_(washer,.8*tall,24),ring_(washer*.93,1.3*tall,24)],fitting,False)
    loft([ring_(r*1.08,1*tall,6,turn),ring_(r*1.08,4.4*tall,6,turn)],fitting,False)
    loft([ring_(r*1.09,4.3*tall,6,turn),ring_(r*.98,4.9*tall,6,turn)],worn,False) # Corners that the spanner has rubbed.
    loft([ring_(r*.92,4.8*tall,18),ring_(r*.74,5.6*tall,18)],fitting,True)
    loft([ring_(r*.52,4*tall,14),ring_(r*.52,8*tall,14),ring_(r*.40,9*tall,14)],worn,True)


def round_(p, axis, path, color, n=36):
    """Turned part: radii at distances along its axis, which points at the pilot. As with lathe(),
    the path runs from its middle or its bore over the near end and away."""
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    loft([[p+axis*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*max(r,.05) for i in range(n)] for r,h in path[::-1]],color,True,False)


for s in (-1,1):
    glass, line_, ridge, near, far, rim_ = (flip(s,edge(law,rail)) for law,rail in
        ((GLASS,(292,258)),(LINE,(292,251)),(RIDGE,(296,245)),(NEAR_WALL,(314,241.5)),(FAR_WALL,(336,240)),(RIM,(396,236))))
    n = len(glass)
    # From the windscreen out: the seal, the return, then the rounded edge of the bow.
    skin([behind(glass,84),behind(glass,26)],shroud,False)
    skin([behind(glass,26),behind(glass,22),deeper(blend(glass,line_,.12),19),deeper(blend(glass,line_,.55),13.4),deeper(line_,8.6)],casting)
    row = [deeper(line_,8.6)]+[deeper(blend(line_,ridge,k),d) for k,d in ((.16,6.6),(.45,3.4),(.75,1.2))]+[deeper(ridge,-.4)]
    row += [deeper(blend(ridge,near,k),d) for k,d in ((.28,-1.5),(.62,-1.7),(.90,-1.2))]+[deeper(near,-.4)]
    skin(row,casting)
    rubbed(behind(glass,22),deeper(line_,8.6),row[1],.6,.92,None,(10,40),(0,4))
    rubbed(row[-3],row[-1],deeper(near,3),.6,.7,None,(6,26),(1,6))
    # The strip of the bolts, a step below the ridge, and the round groove beside it. Both
    # come up to the surface at the bridge.
    open_ = [depth(i) for i in range(n)]
    at = lambda k, d: deeper(blend(near,far,k),[-1+(d+1)*q for q in open_])
    strip_ = [deeper(near,-.4),at(.03,3),at(.12,3.4),at(.84,3.4),at(.92,4)]
    skin(strip_[:2],casting,False)
    skin(strip_[1:],casting)
    groove = [at(.92,4),at(.985,6.4),at(1.06,8.8),at(1.17,9.8),at(1.29,8.4),at(1.40,4.8),at(1.48,1.2),at(1.56,-.8)]
    skin(groove,casting)
    rubbed(strip_[2],strip_[4],groove[1],.5,.5,None,(5,20),(1,8))
    rubbed(groove[1],groove[2],groove[3],1.5,.55,primer,(8,26),(1,8))
    rubbed(groove[5],groove[6],groove[7],.6,.4)
    # Outer flange, a low wave, and its worn edge.
    flange = [groove[-1]]+[deeper(blend(blend(near,far,1.56),rim_,k),d) for k,d in ((.12,-2),(.3,-3.2),(.52,-3),(.72,-1.6),(.88,-.6),(.97,0),(1,2.4))]
    skin(flange,casting)
    rubbed(flange[-3],flange[-2],flange[-1],.9,.7,None,(5,22),(1,6))
    # Rubber seal behind the outer edge.
    skin([deeper(rim_,2.2),behind(blend(far,rim_,1.02),12),behind(blend(far,rim_,1.03),60)],seal)

    # Nuts of the canopy glass: a dozen up to the hinge of the mirror, more below it.
    small = [2.6+4.95*k for k in range(13)]+[71.8,81.4,86.05,90.7,95.4,100.0,109.0,112.4]
    for a in small+[67.6,76.1]:
        big = a in (67.6,76.1)
        p = on_bow(s,a,radius(BOLTS,radians(a)))
        if a > 108:
            i = round(a/113*STEPS)
            p = blend(near,far,.5)[min(i,n-1)]
        p = p+p.normalized()*(-1 if big else 2.5 if a == 71.8 else 3.2)
        nut(p,-p,*((9.4,12.6,1.5) if big else (4.7,5.9,1)))
    # Hinge of the mirror: a bracket around the middle nut and an arm under the case.
    def patch(a0, a1, k0, k1, front, back, color):
        rows = []
        for lift,inset in ((back,0),(front+1.6,0),(front,.05)):
            ring_ = []
            for a,k in ((a0,k0),(a0,k1),(a1,k1),(a1,k0)):
                a += inset*(8 if a == a0 else -8)
                k += inset*(1 if k == k0 else -1)
                r = radius(NEAR_WALL[0],radians(a))*(1-k)+radius(FAR_WALL[0],radians(a))*k
                ring_.append(on_bow(s,a,r,-lift))
            rows.append(ring_)
        for p,q in zip(rows,rows[1:]):
            skin([p+p[:1],q+q[:1]],color,False)
        tile([verts.append(tuple(v)) or len(verts)-1 for v in rows[-1]],color,False)
    patch(68.6,75.0,.55,2.0,-2.4,9,fitting)
    patch(68.8,70.2,.02,.62,-2,9,fitting)
    patch(73.4,74.8,.02,.62,-2,9,fitting)
    for a in (69.5,74.1):
        p = on_bow(s,a,radius(NEAR_WALL[0],radians(a))*-.45+radius(FAR_WALL[0],radians(a))*1.45)
        button(p-p.normalized()*2.2,2.6,1.8,steel,-p.normalized(),16)
    arm = [on_bow(s,72,.742,1),on_bow(s,72,.756,5),on_bow(s,72,.772,14)]
    tube(arm,7,fitting,20)
    button(arm[0],8.4,7,steel,-arm[0].normalized(),24)

    # Mirror down the side of the bow, unfolded over its outer half.
    law = lambda a: radius(BOLTS,radians(a))
    outer_ = lambda a: radius(RIM[0],radians(a))
    outline = [on_bow(s,a,law(a)+.004) for a in range(55,91,5)]+[on_bow(s,92.2,law(92)+.018),on_bow(s,92.4,law(92)+.045),on_bow(s,91.4,law(91)+.082)]
    outline += [on_bow(s,a,outer_(a)+.034) for a in range(88,55,-5)]+[on_bow(s,52.2,outer_(52)+.024),on_bow(s,50.6,outer_(50)+.002),on_bow(s,51.2,law(51)+.018)]
    framed_mirror('RIGHT' if s > 0 else 'LEFT',outline,22,boot,casting,silver,3.2)

    # Screws along the flange of the sill.
    for i in range(6):
        z = 196-i*104
        with seated((s*372,235.4,z),(1,0,0),(0,1,0)):
            phillips(0,0,.6,4,screw)
    # Latches on the sill: a cast plate and a folded lever.
    for z in (262,20):
        tilt = Vector((0,0,1)) if z < 200 else Vector((s*.25,0,1)).normalized()
        c = Vector((s*338,236.4,z))
        across = Vector((0,-1,0)).cross(tilt).normalized()
        def on(u, v, up):
            return c+across*u+tilt*v+Vector((0,-up,0))
        def slab_(a, b, r, levels, color):
            shape = ringed(0,0,2*a,2*b,r,6)
            solid([[on(u*k,v*k,h) for u,v in shape] for h,k in levels],color)
        slab_(27,44,16,((-6,1),(2.2,1),(3.2,.96)),fitting)
        slab_(18,34,12,((2,1),(5.4,1),(6.4,.94)),casting)
        for u,v in ((-20,-33),(20,-33),(-20,33),(20,33)):
            with seated(on(u,v,3.2),across,(0,1,0)):
                phillips(0,0,.2,3,screw)
        solid([[on(u,v,6) for u,v in ((-8,-20),(8,-20),(8,24),(-8,24))],[on(u,v,5.8) for u,v in ((-8,-20),(8,-20),(8,24),(-8,24))]],shroud)
        rod(on(-13,-10,10),on(13,-10,10),5.4,steel,20)
        for u in (-13,13):
            solid([[on(u+w,v,h) for v,h in ((-17,5),(-4,5),(-5,14),(-9,16),(-14,15))] for w in (-1.6,1.6)],fitting)
        solid([[on(u*k,v,h) for u,v in ((-7,-8),(7,-8),(5.6,12),(6.4,34),(-6.4,34),(-5.6,12))] for h,k in ((7,.9),(8.4,1),(14.6,1),(16,.8))],pale)

    # --- Windscreen frame, from the foot of the bow to the hood --------------------------
    # Rows from the glass down to the consoles, drawn as tangents at their distances: they come
    # from under the foot of the bow, pass behind the hood's ear and end behind the displays.
    stations = (420,452,490,550,625,700,800)
    top = [(.800,.505),(.742,.472),(.695,.469),(.658,.466),(.631,.455),(.600,.432),(.545,.395)]
    low = [(.785,.600),(.714,.556),(.675,.518),(.643,.494),(.614,.474),(.588,.458),(.548,.436)]
    rows = [[Vector((s*x*z,y*z,z)) for (x,y),z in zip(row,stations)] for row in (top,low)]
    floor_ = [(s*x,y) for x,y in ((335,262),(352,285),(380,300),(413,318),(447,337),(470,350),(480,360))]
    under = [[Vector((x,y,z)) for (x,y),z in zip(floor_,stations)]]+[[Vector((s*480,y,z)) for z in stations] for y in (470,640)]
    band = [deeper(rows[0],14),deeper(rows[0],1.4),deeper(blend(*rows,.05),-.2),deeper(blend(*rows,.14),-1.8),deeper(blend(*rows,.84),-1.8),deeper(blend(*rows,.95),-.4),rows[1]]
    skin(band[:2],seal,False)
    skin(band[1:],casting)
    skin([rows[1],*under],wall,False)
    tube(rows[1],1.4,wall,8)
    for p,way_ in spaced(blend(*rows,.5)[1:],40,24):
        with seated(p-p.normalized()*2.4,way_,p):
            phillips(0,0,0,3,screw)

    # Behind the slit between the ear of the hood and the board under it.
    skin([[Vector((s*x,y,669)) for x,y in row] for row in (((330,240),(405,281)),((330,300),(405,318)))],wall,False)

    # Cheek below the foot of the bow, down to the wall.
    foot = [p for p in behind(glass,22)[STEPS-26:] if p.z < 425]
    skin([foot]+[[Vector((p.x+(s*x-p.x)*k,p.y+(y-p.y)*k,p.z)) for p in foot] for x,y,k in ((302,284,.34),(302,284,.7),(302,284,1),(313,302,1))],casting)

    # Wall under the sill, out and down to the consoles.
    places = (440,340,250,170,100,0,-100,-200,-300,AFT)
    profile = [(300,276),(312,300),(420,336),(486,372),(490,480),(490,640)]
    lower = [Vector((s*x,y,0)) for x,y in profile]
    skin([[p+Vector((0,0,z)) for z in places] for p in lower],wall,False)
    # Ribs that stand on the wall, and a doubler with its rivets below the fold.
    for z in (232,92,-60,-220,-380):
        outline = [(x-4,y+5) if i else (x+2,y+8) for i,(x,y) in enumerate(profile[:5])]
        solid([[Vector((s*x,y,z+d)) for x,y in outline+[(496,480),(492,368),(424,330),(316,292)]] for d in (-5,5)],wall)
    for i in range(24):
        z = 400-i*36
        dome(Vector((s*481.4,382,z)),Vector((-s,-.1,0)),2.8,fitting,.5,10)
    # What closes the sill on the outside.
    out = rim_[STEPS+7:]
    skin([out]+[[p+Vector((s*x,y,0)) for p in out] for x,y in ((26,30),(76,98),(106,186))],seal,False,Vector((s,-1,0)))
    for y,r,color in ((404,6,seal),(420,4.4,cord),(520,6,seal)):
        rod((s*(484-r),y,440),(s*(484-r),y,AFT),r,color,14)
    for z in (300,40,-160,-340): # Clips of these pipes.
        solid([[(s*x,y,z+d) for x,y in ((470,396),(490,394),(490,430),(473,428))] for d in (-7,7)],steel)

    # Air pipe under the inner edge of the sill. Its round end carries the nozzle.
    way_ = Vector((-s*.60,.20,-.77)).normalized()
    path = [Vector((s*x,y,z)) for x,y,z in ((320,278,AFT),(316,278,-300),(311,277,-120),(306,276,60),(301,275,200),(299,274,290),(299,273.4,322))]
    path = smooth(path,5)
    R = 22.5
    circle = lambda p, r: [p+Vector((s*cos(i*tau/40),sin(i*tau/40),0))*r for i in range(40)]
    rows = [circle(p,R) for p in path]
    head = path[-1]
    rows += [circle(head+Vector((0,0,R*.86*sin(a))),R*cos(a)) for a in (.3,.6,.9,1.15,1.35,1.5)]
    solid(rows,casting,True)
    for z in (168,-90,-330): # Clamps that hold it, each with its screw.
        p = min(path,key=lambda q: abs(q.z-z))
        solid([circle(Vector((p.x,p.y,z+d)),R+r) for d,r in ((-9,0),(-9,1.6),(-8,2.2),(8,2.2),(9,1.6),(9,0))],fitting,False)
        with seated(Vector((p.x,p.y,z))+Vector((-s*.62,-.78,0))*(R+2.2),(0,0,1),(s*.62,.78,0)):
            phillips(0,0,.4,3.4,screw)
    seat_ = head-way_*4
    round_(seat_,way_,[(23.6,22),(23.6,26.4),(22.4,27.6)][::-1],fitting,48)
    round_(seat_,way_,[(16.5,54.6),(18.2,55),(18.8,53.6),(18.2,52),(16.4,49.6),(16,44),(17,38),(19.6,33),(21.8,30.4),(22.6,28.6),(22.4,25)],bronze,48)
    round_(seat_,way_,[(16.5,54.6),(14.4,51),(12.4,40),(11.6,24)][::-1],bronze,48)
    round_(seat_,way_,[(.05,26),(12,26)],shroud,32)

    # Lamp: a plate with two round knobs at the foot of the bow, a clamp, the barrel, its cable.
    base = Vector((s*300,232,426))
    out = Vector((-s*.45,-.25,-.86)).normalized()
    side = Vector((0,1,0)).cross(out).normalized()
    up = out.cross(side).normalized()
    up = up if up.y < 0 else -up
    def at_(u, v, w):
        return base+side*(u*s)+up*v+out*w
    plate_ = [(17*cos(i*tau/40)*(1 if sin(i*tau/40) > 0 else .92),(37 if sin(i*tau/40) > 0 else 30)*sin(i*tau/40)) for i in range(40)]
    solid([[at_(u*k,v*k,w) for u,v in plate_] for k,w in ((1.05,-4),(1.05,-.6),(1.02,.2))],shroud)
    solid([[at_(u*k,v*k,w) for u,v in plate_] for k,w in ((1,-46),(1,1.6),(.96,2.8))],fitting)
    for v in (24,7):
        round_(at_(3,v,2),out,[(8.8,3.4),(9.2,2.4),(9.2,-1)],boot,28)
        button(at_(3,v,4),7.8,5,fitting,out,26)
        button(at_(3,v,8.6),2.2,.8,worn,out,12)
    block = ringed(0,-15,22,24,4,4)
    solid([[at_(u*k,-15+(v+15)*k,w) for u,v in block] for k,w in ((1,1),(1,11),(.93,12.4))],fitting)
    solid([[at_(u,v,w) for u,v in ringed(9,-15,7,14,2,3)] for w in (12,16)],fitting)
    rod(at_(9,-15,16),at_(9,-15,18),3.6,steel,6)
    axis = Vector((-s*.93,.12,-.30)).normalized()
    lens = at_(0,-13,24)+Vector((-s*15,-19,-8))
    joint = at_(0,-13,20)
    tube([at_(0,-13,10),joint],7,fitting,20)
    button(joint-out*8,9.4,15,fitting,out,28)
    lug = lens+Vector((-s*2,19,2))
    solid([[lug+axis*w+Vector((0,1,0)).cross(axis).normalized()*(9*k*cos(i*tau/24))+Vector((0,1,0))*(10*k*sin(i*tau/24)) for i in range(24)] for w,k in ((-6,.94),(-5,1),(5,1),(6,.94))],fitting)
    for w in (-6.2,6.2):
        button(lug+axis*w,4,1.2,steel,axis*(1 if w > 0 else -1),18)
    tube([joint+out*4,lug-axis*2],5.6,fitting,18)
    round_(lens,-axis,[(.05,30),(9,29.6),(14,27.6),(16.6,24)],casting) # Round end of the barrel.
    round_(lens,axis,[(16.8,39)]+[(17.2,38.4),(17.4,30)],boot,40)
    round_(lens,axis,[(14.4,35.4),(15,39.6),(16.8,39.6)],boot,40)
    round_(lens,axis,[(.05,36),(14.6,35.4)],lens_,36)
    u = axis.orthogonal().normalized()
    for i in range(30): # Milled ring around the glass.
        p = lens+(u*cos(i*tau/30)+axis.cross(u)*sin(i*tau/30))*17.4
        rod(p+axis*30.6,p+axis*38,1.3,rim,6)
    round_(lens,axis,[(17.6,30),(18.2,29.2),(18.2,8.4),(17.4,7.6),(17.4,7),(18.2,6.2),(18.2,-7),(17.4,-7.8),(17.4,-8.4),(18.2,-9.2),(18.2,-22),(16.6,-24)],casting,44)
    rope = [lens-axis*20+Vector((0,14,0)),lens+Vector((-s*6,38,-8)),lens+Vector((s*8,64,-6)),lens+Vector((s*32,92,2)),lens+Vector((s*52,120,10)),lens+Vector((s*60,150,12))]
    tube(smooth(rope,6),3.2,cord,12)
    tube(smooth(rope,6)[:4],4.6,seal,14)

    if s < 0:
        # Canopy handle: a white disk on a bronze stem beside the yellow button.
        stem = Vector((.35,-.6,-.7)).normalized()
        rod((-324,302,434),(-307,290.6,420),6,bronze,20)
        round_(Vector((-306,288,417)),stem,[(.05,9),(7,8),(11.6,4.6),(13,0),(12.4,-3),(8,-4.6)],pale,36)
        tilt = Vector((.62,-.70,-.34)).normalized()
        foot = Vector((-292,301,432))
        round_(foot,tilt,[(9.4,20.4),(12,20),(12.4,18),(12.4,-6)],fitting,36)
        round_(foot,tilt,[(.05,21.6),(2.4,21.4),(3.4,20.2),(8,20.8),(9.8,20)],yellow,32)
    # Drain pipe along the wall.
    tube([Vector((s*474,560,440)),Vector((s*474,560,100)),Vector((s*474,556,-200)),Vector((s*474,556,AFT))],7,fitting,16)

    # Fittings on the wall between the pipe and the console: it falls outward here.
    slope = Vector((s*108,36,0)).normalized()
    into = Vector((s*36,-108,0)).normalized()*-1
    for z,words in (((150,'НАДДУВ\nФОНАРЯ'),(-150,'ВЕНТИЛЯЦИЯ')) if s < 0 else ((160,'АВАР\nСЛИВ'),(-140,'ОБОГРЕВ'))):
        with seated(Vector((s*368,318.6,z)),Vector((0,0,-s)),into):
            cast(ringed(0,0,86,56,6,4),-2.4,4,frame,1)
            for x in (-37,37):
                for y in (-22,22):
                    phillips(x,y,-2.4,2.6,screw)
            if z > 0 and s < 0:
                collar(ringed(-14,0,18,40,3,4),ringed(-14,0,10,32,2,4),-4.4,-2.4,boot,shroud,6)
                box(-14,-6,-16,7,9,18,black,2,bevel=1)
                label(18,-10,-2.4,words,5,white)
                label(18,12,-2.4,'ОТКЛ',5,white)
            elif z > 0:
                box(0,-8,-9,64,10,8,boot,2,bevel=1)
                slanted(-31,-12,31,-4,-9.2,(yellow,shroud),7,.8)
                label(0,12,-2.4,words.replace('\n',' '),5,white)
            else:
                bat(-18,2,-2.4,1)
                bat(18,2,-2.4,-1)
                label(0,-19,-2.4,words,5,white)
                label(0,19,-2.4,'ВКЛ',4.4,white)

# Mirror across the crown.
half = [(0,-.309),(.10,-.310),(.19,-.312),(.226,-.316),(.240,-.330),(.244,-.352),(.242,-.378),(.234,-.396),(.216,-.404),(.12,-.409)]
framed_mirror('CROWN',[place(-x,y) for x,y in half[:0:-1]]+[place(x,y) for x,y in half]+[place(0,-.411)],24,boot,casting,silver,3.2)
for x in (-.05,.05):
    rod(place(x,-.36),place(x,-.36,16),6,fitting,20)

build('Flanker canopy','models/interior/flanker_canopy.glb','Flanker_canopy',station='seat',lit=True)

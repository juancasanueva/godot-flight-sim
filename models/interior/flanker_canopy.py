"""Su-35S canopy bow: a round casting with a bolted channel, whose feet widen into the sills;
its three mirrors, the frame of the windscreen, the cockpit walls, two lamps and two air vents.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: every
edge is one smooth law of level tangents (right, down), and only then gets its distance.
"""
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from canopy_kit import *

for coat,rgb in [(frame,'8097a0'),(rim,'5d666a'),(panel,'2a2e31'),(hood,'1d1f21'),(boot,'17181a'),(alloy,'b9b7ac')]:
    recolor(coat,rgb)
casting = paint('Bow enamel', '5a8597', .10, .10, .44) # Too smooth for the baked grain.
channel = paint('Channel enamel', '487282', .09, .10, .55)
groove = paint('Groove', '2f5262', .06, .05, .7)
reveal = paint('Anodized sill', '33606f', .10, .12, .55)
wall = paint('Cockpit enamel', '426f7f', .10, .08, .6)
worn = paint('Machined edges', 'b4c4c9', .12, .4, .4)
steel = paint('Nickel', 'a3a7a6', .10, .55, .35)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pale = paint('Knobs', 'd6d7d2', .16, .1, .45)
seal = paint('Rubber', '1b1c1e', .08, .05, .7)
silver = paint('Mirror', '20282c', .1, .0, .2)

HUB = .22 # The edges are measured as angles about this point, from the crown to the foot.
# Distance to the hub at the angle a: c0 + c2 a^2 + c3 a^3 + c4 a^4 + c5 a^5, and the angle in
# degrees where the edge leaves the bow for the sill.
GLASS = (.5076, -.0031, .0758, -.0110, -.0047), 110 # Where the windscreen begins.
LINE = (.5416, -.0039, .1363, -.0869, .0199), 114 # Machined line of the dark return.
RIDGE = (.5630, -.0207, .1494, -.0853, .0181), 115 # Rounded edge of the bow.
NEAR_WALL = (.5800, -.0460, .2053, -.1198, .0248), 114 # The channel of the bolts, inner side.
FAR_WALL = (.6120, -.0786, .2784, -.1737, .0389), 112 # Its outer side.
RIM = (.6640, -.1427, .3590, -.1998, .0402), 111
BOLTS = (.5960, -.0979, .3288, -.2168, .0494)
NEAR, RAKE = 460, .3 # Distance of the bow at eye level; its crown sits forward of its feet.
STEPS, TURN, AFT = 150, 14, -460


def radius(curve, a):
    c0,c2,c3,c4,c5 = curve
    return c0+a*a*(c2+a*(c3+a*(c4+a*c5)))


def place(x, y, lift=0):
    z = NEAR/(1+RAKE*y)-lift
    return Vector((x*z,y*z,z))


def on_bow(s, degrees, r, lift=0):
    a = radians(degrees)
    return place(s*r*sin(a),HUB-r*cos(a),lift)


def edge(law, rail, pull=(56,96)):
    """An edge from the crown to the foot, through its bend and along the sill at `rail`."""
    curve, foot = law
    points = [on_bow(1,foot*i/STEPS,radius(curve,radians(foot*i/STEPS))) for i in range(STEPS+1)]
    start, end = points[-1], Vector((*rail,150))
    way = (points[-1]-points[-4]).normalized()
    for i in range(1,TURN+1):
        t = i/TURN
        points.append(start*(1-t)**3+(start+way*pull[0])*3*t*(1-t)**2+(end+Vector((0,0,pull[1])))*3*t*t*(1-t)+end*t**3)
    return points+[Vector((*rail,z)) for z in (0,-150,-300,AFT)]


def blend(a, b, k):
    return [p.lerp(q,k) for p,q in zip(a,b)]


def deeper(points, d):
    """Away from the pilot, by one distance or by one for each point."""
    return [p+p.normalized()*(d[i] if isinstance(d,list) else d) for i,p in enumerate(points)]


def behind(points, d):
    """Away from the pilot on the bow, and down into the wall along the sill."""
    return [p+p.normalized()*(d*(1-k))+Vector((0,min(d,20)*k,0)) for p,k in
        ((p,ease((i-STEPS+20)/(TURN+20))) for i,p in enumerate(points))]


def ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)


def depth(i):
    """How open the channel is: whole, but for a bridge near the foot and its end on the sill."""
    a = i/STEPS*113
    if i > STEPS:
        return 0
    return max(1-ease((a-105.0)/1.6),ease((a-107.6)/1.6)*(1-ease((a-111.2)/1.8)))


def hexagon(p, out, r, washer, tall=1):
    """Nut on its washer with the end of the bolt standing out."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    def ring_(k, h, n, turn=0):
        return [p+out*h+(u*cos(turn+i*tau/n)+v*sin(turn+i*tau/n))*k for i in range(n)]
    turn = p.x*.31+p.y*.17
    loft([ring_(washer,-1.5,18),ring_(washer,1.2*tall,18)],channel)
    loft([ring_(r,1*tall,6,turn),ring_(r,4.2*tall,6,turn),ring_(r*.86,5*tall,6,turn)],steel)
    loft([ring_(r*.5,4*tall,12),ring_(r*.5,8*tall,12),ring_(r*.36,9*tall,12)],steel,True)


def mirror(title, outline, near):
    """Glass that Godot fills in a thick rubber frame, and its enamelled case behind."""
    ring_, middle, n_ = flat([p-p.normalized()*near for p in rounded(outline)])
    whole = ring_+ring_[:1]
    def case(grow, back):
        return [p+(p-middle).normalized()*grow-n_*back for p in whole]
    tube(ring_+ring_[:2],2.7,boot,10)
    skin([case(1.6,1),case(1,8),case(-7,13)],boot,True,None)
    tile([verts.append(tuple(v)) or len(verts)-1 for v in case(-7,13)[:-1]],casting,False,-n_)
    looking_glass(title,ring_,middle,n_,silver)


for s in (-1,1):
    glass, line, ridge, near, far, rim_ = (flip(s,edge(law,rail)) for law,rail in
        ((GLASS,(292,258)),(LINE,(292,251)),(RIDGE,(296,245)),(NEAR_WALL,(314,241.5)),(FAR_WALL,(336,240)),(RIM,(396,236))))
    n = len(glass)
    # From the windscreen out: the dark return, then the rounded edge of the bow.
    skin([behind(glass,84),behind(glass,24)],shroud,False)
    skin([behind(glass,24),deeper(line,9)],reveal)
    skin([deeper(line,9),deeper(blend(line,ridge,.55),4.4),deeper(ridge,1)],reveal)
    tube(deeper(line,8.6),.8,worn,6)
    skin([deeper(ridge,1),deeper(blend(ridge,near,.25),-1.6),deeper(blend(ridge,near,.6),-1.8),deeper(near,.6)],casting)
    tube(deeper(ridge,.9),.5,worn,5)
    # The channel, which closes at its bridge, and its shaded outer side.
    open_ = [depth(i) for i in range(n)]
    low = [.6+7.4*k for k in open_]
    skin([deeper(near,.6),deeper(blend(near,far,.10),low)],groove)
    skin([deeper(blend(near,far,.10),low),deeper(blend(near,far,.80),low)],channel)
    skin([deeper(blend(near,far,.80),low),deeper(blend(near,far,.93),[.6+5.5*k for k in open_]),deeper(far,[-.6+1.6*k for k in open_])],groove)
    # Outer flange, a low wave, and its bright edge.
    skin([deeper(far,[-.6+1.6*k for k in open_])]+[deeper(blend(far,rim_,k),d) for k,d in ((.12,-1.8),(.34,-2.4),(.58,-.6),(.8,-1.2),(.95,-.4),(1,2.4))],casting)
    tube(deeper(rim_,1.4),.7,worn,6)
    # Rubber seal behind the outer edge.
    skin([deeper(rim_,2),behind(blend(far,rim_,1.02),12),behind(blend(far,rim_,1.03),60)],seal)

    # Nuts of the canopy glass: a dozen up to the hinge of the mirror, more below it.
    small = [2.6+4.95*k for k in range(13)]+[71.8,81.4,86.05,90.7,95.4,99.8,104.0,109.4]
    for a in small+[67.6,76.1]:
        big = a in (67.6,76.1)
        p = on_bow(s,a,radius(BOLTS,radians(a)))
        p = p+p.normalized()*(-1 if big else 2.5 if a == 71.8 else 7.4)
        hexagon(p,-p,*((9.4,12.6,1.5) if big else (5.2,6.4,1)))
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
    patch(68.6,75.0,.55,2.0,-2.0,9,channel)
    patch(68.8,70.2,.02,.62,-1.6,9,channel)
    patch(73.4,74.8,.02,.62,-1.6,9,channel)
    rod(on_bow(s,72,.750,1),on_bow(s,72,.772,14),7,channel,16)

    # Mirror down the side of the bow, unfolded over its outer half.
    law = lambda a: radius(BOLTS,radians(a))
    outer_ = lambda a: radius(RIM[0],radians(a))
    outline = [on_bow(s,a,law(a)+.004) for a in range(55,91,5)]+[on_bow(s,92.2,law(92)+.018),on_bow(s,92.4,law(92)+.045),on_bow(s,91.4,law(91)+.082)]
    outline += [on_bow(s,a,outer_(a)+.034) for a in range(88,55,-5)]+[on_bow(s,52.2,outer_(52)+.024),on_bow(s,50.6,outer_(50)+.002),on_bow(s,51.2,law(51)+.018)]
    mirror('RIGHT' if s > 0 else 'LEFT',outline,22)
    for i in range(6):
        z = 130-i*100
        dome(Vector((s*368,237,z)),Vector((0,-1,0)),3,reveal,.4,10)

    # Latches on the sill: a cast plate and a folded lever.
    for z in (262,20):
        tilt = Vector((0,0,1)) if z < 200 else Vector((s*.25,0,1)).normalized()
        c = Vector((s*338,237.5,z))
        across = Vector((0,-1,0)).cross(tilt).normalized()
        def on(u, v, up):
            return c+across*u+tilt*v+Vector((0,-up,0))
        ring_ = [(26*cos(i*tau/24)*(1 if abs(cos(i*tau/24)) < .8 else .92),40*sin(i*tau/24)) for i in range(24)]
        for lift,k,color in ((3,1,casting),(5,.8,casting)):
            loft([[on(u*k,v*k,h) for u,v in ring_] for h in (-6,lift)],color)
        for u,v in ((-15,-26),(15,-26),(-15,26),(15,26)):
            dome(on(u,v,3),Vector((0,-1,0)),3,steel,.4,8)
        rod(on(-12,-6,9),on(12,-6,9),5,steel,14)
        loft([[on(u,v,h) for u,v in ((-8,-8),(8,-8),(6,30),(-6,30))] for h in (6,13)],pale)

    # --- Windscreen frame, from the foot of the bow to the hood --------------------------
    # Rows from the glass down to the consoles, drawn as tangents at their distances: they come
    # from under the foot of the bow, pass behind the hood's ear and end behind the displays.
    stations = (340,405,470,540,620,700,800)
    top = [(.790,.500),(.739,.472),(.700,.469),(.664,.466),(.634,.455),(.600,.432),(.545,.395)]
    low = [(.790,.590),(.716,.552),(.682,.523),(.648,.496),(.616,.474),(.588,.458),(.548,.436)]
    rows = [[Vector((s*x*z,y*z,z)) for (x,y),z in zip(row,stations)] for row in (top,low)]
    floor_ = [(s*x,y) for x,y in ((330,240),(345,262),(372,290),(410,316),(445,336),(470,350),(480,360))]
    under = [[Vector((x,y,z)) for (x,y),z in zip(floor_,stations)]]+[[Vector((s*480,y,z)) for z in stations] for y in (470,640)]
    band = [deeper(rows[0],14),rows[0],deeper(blend(*rows,.12),-1.5),deeper(blend(*rows,.86),-1.5),rows[1]]
    skin(band[:2],seal,False)
    skin(band[1:],casting)
    skin([rows[1],*under],wall,False)
    tube(rows[0],1.2,worn,8)
    tube(rows[1],1.4,wall,8)
    for p,way in spaced(blend(*rows,.5)[1:],40,24):
        dome(p-p.normalized()*1.5,-p,3.4,reveal,.45,10)

    # Wall under the sill, out and down to the consoles.
    lower = [Vector((s*x,y,0)) for x,y in ((294,276),(312,300),(420,336),(486,372),(490,480),(490,640))]
    skin([[p+Vector((0,0,z)) for z in (420,250,100,-100,-300,AFT)] for p in lower],wall,False)
    # What closes the sill on the outside.
    out = rim_[STEPS+7:]
    skin([out]+[[p+Vector((s*x,y,0)) for p in out] for x,y in ((26,30),(76,98),(106,186))],seal,False,Vector((s,-1,0)))
    for z in (330,240,150,60,-30):
        box(s*484,430,z,10,120,12,wall,2)
    for y in (404,520):
        rod((s*478,y,440),(s*478,y,AFT),6,seal,12)

    # Lamp: a plate with two milled knobs at the foot of the bow, a clamp, the barrel, its cable.
    base = Vector((s*300,232,426))
    out = Vector((-s*.45,-.25,-.86)).normalized()
    side = Vector((0,1,0)).cross(out).normalized()
    up = out.cross(side).normalized()
    up = up if up.y < 0 else -up
    def at(u, v, w):
        return base+side*(u*s)+up*v+out*w
    plate_ = [(15*cos(i*tau/28)*(1 if sin(i*tau/28) > 0 else .92),(34 if sin(i*tau/28) > 0 else 26)*sin(i*tau/28)) for i in range(28)]
    loft([[at(u*k,v*k,w) for u,v in plate_] for k,w in ((1,-14),(1,1),(.93,2.6))],wall)
    for v in (21,6):
        rod(at(4,v,2),at(4,v,5),7.6,boot,20)
        dome(at(4,v,5),out,6.6,casting,.7,18)
    for k,w0,w1 in ((1,1,9),(.8,9,11)):
        loft([[at(u*k,-14+v*k,w) for u,v in ((-7,-8),(7,-8),(9,-6),(9,6),(7,8),(-7,8),(-9,6),(-9,-6))] for w in (w0,w1)],wall)
    rod(at(0,-13,12),at(0,-13,24),7,wall,16)
    axis = Vector((-s*.93,.12,-.30)).normalized()
    lens = at(0,-13,24)+Vector((-s*15,-19,-8))
    rod(at(0,-13,24),lens+axis*4,5,wall,12)
    dome(at(0,-13,24),out,7,steel,.6,14)
    rod(lens-axis*24,lens-axis*17,16.2,boot,28)
    for i in range(22):
        u = axis.orthogonal().normalized()
        p = lens-axis*24+(u*cos(i*tau/22)+axis.cross(u)*sin(i*tau/22))*16
        rod(p,p+axis*7,1.5,rim,5)
    rod(lens-axis*17,lens+axis*6,18,casting,30)
    rod(lens+axis*6,lens+axis*7.4,16.8,groove,30)
    rod(lens+axis*7.4,lens+axis*36,18,casting,30)
    rod(lens+axis*36,lens+axis*38,18,casting,30,16.4)
    rod(lens+axis*38,lens+axis*38.4,14.6,panel,30)
    tube([lens-axis*8+Vector((0,17,0)),Vector((-s*8,40,-8))+lens,Vector((s*10,66,-6))+lens,Vector((s*34,92,2))+lens,Vector((s*50,118,10))+lens],3.4,boot,10)

    # Air vent at the start of the sill: a dark cone that points at the pilot.
    seat_ = Vector((s*300,266,338))
    way = Vector((-s*.52,.18,-.83)).normalized()
    rod(seat_-way*26,seat_+way*4,19,casting,32,17)
    for a0,a1,r0,r1,color in ((3,6,16,15.4,rim),(6,18,15.4,9.6,rim),(18,20.4,9.6,9.2,steel)):
        rod(seat_+way*a0,seat_+way*a1,r0,color,32,r1)
    rod(seat_+way*20.2,seat_+way*20.7,7.4,shroud,28)

    if s < 0:
        # Canopy handle: a white knob beside the yellow button.
        rod((-322,300,432),(-306,290,418),5,steel,14)
        dome(Vector((-306,288,416)),Vector((.35,-.6,-.7)),10.5,pale,1.1,20)
        rod((-292,300,432),(-284,291,415),11,wall,22)
        rod((-284,291,415),(-283.4,290.4,413.8),8,yellow,22)
    # Drain pipe along the wall.
    tube([Vector((s*474,560,440)),Vector((s*474,560,100)),Vector((s*474,556,-200)),Vector((s*474,556,AFT))],7,reveal,12)

# Mirror across the crown.
half = [(0,-.309),(.10,-.310),(.19,-.312),(.226,-.316),(.240,-.330),(.244,-.352),(.242,-.378),(.234,-.396),(.216,-.404),(.12,-.409)]
mirror('CROWN',[place(-x,y) for x,y in half[:0:-1]]+[place(x,y) for x,y in half]+[place(0,-.411)],24)
for x in (-.05,.05):
    rod(place(x,-.36),place(x,-.36,16),6,channel,16)

build('Flanker canopy','models/interior/flanker_canopy.glb','Flanker_canopy',station='seat')

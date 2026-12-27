"""Su-15TM canopy: the round bow with its green edge and ribbed rubber, which runs on into the
sills; the bolted ring of the sliding canopy behind it, with the riveted spine down the middle of
its glass and the arch at its end; the oval windscreen in a black frame; the sight that hangs from
the crown, the mirror before it, and the open tubes at both feet of the bow.

Run from repo root in Blender. Coordinates are those of front_kit.py: right, down and forward in
mm from the pilot's eyes. The bow was solved from photographs: it is a true circle in a plane that
leans 11 degrees forward at the top.
"""
from math import cos, sin, tau, radians, hypot, sqrt
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import lathe, casting, ringed, solid, border
from canopy_kit import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'6c807c'),(rim,'5c5f63'),(screw,'5d5c57'),(panel,'2f3134'),(hood,'2b2d30'),(boot,'1f2123'),(black,'222427'),(alloy,'a9a8a2'),(red,'9c2018'),(yellow,'d09a18'),(white,'e4e4da')]:
    recolor(coat,rgb)
bow_ = paint('Bow enamel', '2f3134', .08, .10, .42)
dark_ = paint('Black enamel', '323437', .09, .12, .46)
sage = paint('Cockpit enamel', '7d918b', .11, .08, .55)
skin_ = paint('Side panels', '3a403f', .10, .10, .55)
moss = paint('Rescue', '3a553d', .10, .08, .5)
rib_ = paint('Rubber', '55575a', .05, .0, .6)
seal = paint('Padding', '1b1d1f', .05, .0, .72)
bead = paint('Anodized sill', '8d8672', .09, .12, .5)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
steel = paint('Nickel', '8b8980', .10, .5, .4)
worn = paint('Machined edges', 'a3a196', .10, .4, .45)
scratch = paint('Scuffs', '84857f', .06, .3, .5)
pale = paint('Knobs', 'cfcdc2', .14, .05, .5)
wrap = paint('Cork grip', '8a5a2c', .1, .0, .6)
cord = paint('Braided sleeve', '3c3b38', .05, .0, .8)
brass = paint('Brass', '7d6a4c', .1, .6, .4)
ink = paint('Engraving', 'd6d6cc', .12, .0, .6)
silver = paint('Mirror', '20282c', .1, .0, .2)
clear = paint('Combiner', '6aa8a6', .04, .0, .21)
dice = Random(15)
V = Vector


def lens(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.10,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


# --- The bow and its frame of reference -------------------------------------------------------------
LEAN = radians(11)
UP = V((0,-cos(LEAN),sin(LEAN))) # In the plane of the bow.
AHEAD = V((0,sin(LEAN),cos(LEAN))) # Across it, away from the pilot.
MIDDLE = V((0,82,395))
REACH = 310
LAST = 100 # Degrees from the crown where the circle ends and the foot begins.
ROUND, FOOT, LONG = 100, 36, 14 # Steps of the circle, of its foot and of the sill.
SILL = 292 # Its upper face, below the eyes.


def on_circle(degrees, r=REACH, deep=0):
    a = radians(degrees)
    return MIDDLE+V((1,0,0))*r*sin(a)+UP*r*cos(a)+AHEAD*deep


def guide():
    """The line that every part of the bow keeps its distance from: from the crown round to the
    foot, out in a soft bend and aft along the sill. Every place comes with its directions
    outward and deep: forward on the bow, down on the sill."""
    path = [on_circle(LAST*i/ROUND) for i in range(ROUND+1)]
    bend = [path[-2],path[-1],V((302,184,374)),V((309,224,357)),V((323,256,329)),V((339,277,291)),V((350,288,240)),V((355,SILL,180)),V((356,SILL,110)),V((356,SILL,40))]
    foot = smooth(bend,30)[30:-60]
    # Even steps along it.
    walk = [0]
    for p,q in zip(foot,foot[1:]):
        walk.append(walk[-1]+(q-p).length)
    even = []
    for i in range(1,FOOT+1):
        d = walk[-1]*i/FOOT
        j = next(k for k in range(1,len(walk)) if walk[k] >= d-1e-6)
        even.append(foot[j-1].lerp(foot[j],(d-walk[j-1])/(walk[j]-walk[j-1])))
    path += even
    z0 = path[-1].z
    path += [V((356,SILL,z0+(-521-z0)*(i/LONG))) for i in range(1,LONG+1)]
    places = []
    for i,p in enumerate(path):
        t = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized() if i else V((1,0,0))
        k = max(0,min(1,(i-ROUND)/FOOT))
        turn = LEAN+(radians(90)-LEAN)*ease(k)
        d = V((0,sin(turn),cos(turn)))
        d = (d-t*d.dot(t)).normalized()
        n = d.cross(t)
        side = V((sin(radians(LAST*i/ROUND)),0,0))+UP*cos(radians(LAST*i/ROUND)) if i <= ROUND else V((1,0,0))
        places.append((p,n if n.dot(side) > 0 else -n,d,k))
    return places


PLACES = guide()


def row(s, out, deep, first=0, last=None):
    """One edge of the section along the whole guide; numbers, or laws of the way down the foot."""
    f = lambda q, k: q(k) if callable(q) else q
    return flip(s,[p+n*f(out,k)+d*f(deep,k) for p,n,d,k in PLACES[first:last]])


def mix(a, b):
    """From the value on the bow to the one on the sill."""
    return lambda k: a+(b-a)*ease(k)


def chip(a, across, along, long, wide, color=worn, lift=.4):
    """Flake of lost paint."""
    across, along, n = across.normalized(), along.normalized(), 6
    start = len(verts)
    for i in range(n):
        p = a+along*long*cos(i*tau/n)*dice.uniform(.6,1)+across*wide*sin(i*tau/n)*dice.uniform(.5,1)
        verts.append(tuple(p-p.normalized()*lift))
    tile(list(range(start,start+n)),color,False)


def rubbed(path, share, long=(1,5), wide=(.15,.6), color=None, gap=2.8):
    """Paint worn off along an edge, more in some places than in others."""
    phase = dice.uniform(0,9)
    for p,along in spaced(path,gap):
        if dice.random() < share*(1+.9*sin(p.y*.047+p.x*.033+phase)):
            across = along.cross(p.normalized())
            chip(p+across*dice.uniform(-.5,.5),across,along,dice.uniform(*long),dice.uniform(*wide),dice.choice((worn,worn,scratch)) if color is None else color)


def slotted(x, y, z, r=3, color=None):
    """Raised screw with a slot."""
    lathe(x,y,[(.05,z-1.5),(r*.7,z-1.4),(r*.96,z-.8),(r*1.04,z)],steel if color is None else color,18)
    box(x,y,z-1.7,r*1.7,r*.3,.4,shroud,angle=x*7+y*13+z)


def screw_on(p, out, r=2.8, color=None):
    up = V((0,0,1)) if abs(out.normalized().z) < .8 else V((0,1,0))
    with seated(p,up.lerp(V((1,0,0)),dice.random()*.6),-out):
        slotted(0,0,0,r,color)


def round_(p, axis, path, color, n=32):
    """Turned part: radii at distances along its axis, from the near end away."""
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    solid([[p+axis*h+(u*cos(i*tau/n)+w*sin(i*tau/n))*max(r,.05) for i in range(n)] for r,h in path],color,True)


# --- Bow and sills -------------------------------------------------------------------------------------
def bow(s):
    """Black angle of the bow, its green edge and the rubber with four ribs that the canopy closes on."""
    split = ROUND+FOOT//2 # The sills are painted like the rest of the hull.
    wall = mix(26,13)
    lines = [row(s,1.5,wall),row(s,.4,3),row(s,0,1),row(s,1,0),row(s,9,-.9),row(s,16,0)]
    for a,b,color in ((0,split+1,bow_),(split,None,sage)):
        skin([r[a:b] for r in lines],color)
    skin([row(s,16,0),row(s,16.4,-1.5),row(s,20.4,-1.5),row(s,20.8,.6)],moss,False)
    ribs = []
    for i in range(33):
        ribs.append(row(s,21+i*.78,1.2-2.6*abs(sin(i*tau/16))))
    skin(ribs,rib_)
    skin([row(s,20,2.2),row(s,34,2.2),row(s,48,2.2)],rib_) # Their flanks do not cover each other from every side.
    skin([row(s,46,1.2),row(s,46.2,-1.6),row(s,49,-1.6),row(s,mix(54,74),mix(3,1))],bead)
    # Behind the angle: the seat of the glass on the bow, and the closed box of the hull under the sill.
    skin([row(s,1.5,wall),row(s,9,mix(28,14)),row(s,40,mix(34,16))],seal)
    apron = ROUND-2
    skin([row(s,9,mix(28,14),apron),row(s,mix(12,88),mix(29,18),apron),row(s,mix(13,96),lambda k: 30+30*k+180*(k > .999),apron)],skin_,True,None)
    # Marks of thirty years of boots, straps and tools.
    rubbed(row(s,.6,.2),.34)
    rubbed(row(s,18.4,-1.7),.5,(2,9),(.3,1.4),dark_,3.4)
    rubbed(row(s,16.2,-.8),.22)
    rubbed(row(s,47.4,-1.8),.2)
    for _ in range(34):
        i = dice.randint(3,len(PLACES)-6)
        p, n, d, k = PLACES[i]
        along = PLACES[i+1][0]-p
        w = along.normalized()*dice.uniform(-1,1)+n*dice.uniform(-.7,.7)
        q = p+n*dice.uniform(3,14)-d*1
        chip(*flip(s,[q,w.cross(d),w]),dice.uniform(1.5,9),dice.uniform(.12,.4),scratch,.7)
    # Countersunk screws of the angle.
    for i in range(6,len(PLACES)-2,8):
        p, n, d, k = PLACES[i]
        if i < ROUND+4 or i > ROUND+FOOT:
            screw_on(*flip(s,[p+n*9-d*1,-d]),2.7,steel if i > split else screw)
    # Joint between the enamel of the bow and that of the sill.
    joint = [r[split] for r in lines[1:]]
    tube([p-p.normalized()*.4 for p in joint],.5,shroud,6)


def ring_of_canopy(s):
    """Angle of the sliding canopy, right behind the bow: bolted all round, with the edge of its
    glass; below it is the rail that lies on the rubber of the sill."""
    near = mix(-33,-38)
    lines = [row(s,46,-4),row(s,36,-4),row(s,34.4,-5.4),row(s,34,-8),row(s,34,near),row(s,35.6,lambda k: near(k)-1.6),row(s,42,lambda k: near(k)-1.6)]
    skin(lines,dark_)
    glass_ = [row(s,42,lambda k: near(k)-1.6),row(s,42,lambda k: near(k)-5),row(s,44,lambda k: near(k)-7),row(s,50,lambda k: near(k)-6),row(s,52,-2)]
    skin(glass_,seal,True,None)
    skin([row(s,40,-4.6),row(s,40,1.1)],seal) # Closes the slot over the rubber.
    rubbed(row(s,34.6,-5),.3)
    rubbed(row(s,34.2,lambda k: near(k)-.4),.42)
    bolts = [i for i in range(4,len(PLACES)-4,7) if i < ROUND+8]
    for i in bolts:
        p, n, d, k = PLACES[i]
        c, out = flip(s,[p+n*34-d*20,-n])
        with_washer(c,out,4.6)
    for z in range(150,-500,-46):
        p, n, d, k = PLACES[-1]
        for off in (17,34):
            c = V((s*(356+34),SILL-off,z+(23 if off > 20 else 0)))
            if off < 20:
                with_washer(c,V((-s,0,0)),4)
            else:
                dome(c,V((-s,0,0)),2,steel,.6,10)
    # Butt joints with their straps.
    for i in (38,84):
        p, n, d, k = PLACES[i]
        t = (PLACES[i+1][0]-p).normalized()
        q = [p+n*33.2-d*h+t*w for h,w in ((8,-10),(8,10),(31,10),(31,-10))]
        solid([flip(s,q),flip(s,[a+n*2 for a in q])],dark_)
        for h,w in ((13,-6),(13,6),(27,-6),(27,6)):
            dome(*flip(s,[p+n*33.2-d*h+t*w,-n]),1.7,steel,.6,10)


def with_washer(p, out, r):
    out = out.normalized()
    button(p-out*.4,r*1.34,1.2,steel,out,20)
    dome(p+out*.6,out,r,dark_,.72,16)
    for _ in range(2):
        u = out.orthogonal().normalized()
        w = out.cross(u)
        a = dice.uniform(0,tau)
        chip(p+out*(r*.62)+(u*cos(a)+w*sin(a))*r*.45,u,w,dice.uniform(.4,1.4),dice.uniform(.2,.5),worn,.7)


def spine():
    """Black strip between the two halves of the glass, from the crown to the arch at the rear, with
    two rows of rivets, and the grip that the pilot slides the canopy with."""
    front = on_circle(0,REACH+40,-46)
    zs = [front.z-i*(front.z+500)/22 for i in range(23)]
    def height(z):
        t = (front.z-z)/(front.z+500)
        return front.y+(-246-front.y)*t-26*sin(t*3.1416)
    half = lambda z: 46-14*(front.z-z)/(front.z+500)
    at = lambda x, z, lift=0: V((x,height(z)+lift+.0009*x*x,z))
    skin([[at(k*half(z),z,l) for z in zs] for k,l in ((-1,-5),(-1,0),(-.97,1.2),(-.5,1.4),(0,1.6),(.5,1.4),(.97,1.2),(1,0),(1,-5))],dark_)
    zl = [front.z+15]+zs
    skin([[at(k*(half(z)+8),z,-6) for z in zl] for k in (-1,1)],seal)
    skin([[at(k*(half(z)+8),z,-8) for z in zl] for k in (-1,1)],skin_,False,V((0,-1,0)))
    for s in (-1,1):
        for i in range(31):
            z = front.z-14-i*30
            p = at(s*(half(z)-9),z,1.2)
            dome(p,V((0,1,0)),3.1,dark_ if i%5 else steel,.6,12)
            q = at(s*(half(z)-21),z-15,1.3)
            dome(q,V((0,1,0)),2.4,steel,.5,10)
        rubbed([at(s*half(z)*.985,z,1.6) for z in zs],.5,(2,8),(.2,.7))
    # Grip: a flat cast plate on two posts.
    z = 150
    for q in (-1,1):
        rod(at(q*22,z,1),at(q*22,z,20),4.4,steel,16)
    grip = [(-52,-7),(-46,-12),(46,-12),(52,-7),(52,5),(44,11),(20,15),(-20,15),(-44,11),(-52,5)]
    solid([[at(x*k,z+y*k,h) for x,y in grip] for k,h in ((.94,19.4),(1,21),(1,25),(.94,26.6))],sage)
    for q in (-1,1):
        screw_on(at(q*22,z,26.6),V((0,1,0)),3.4)
    rubbed([at(x,z+y,26) for x,y in grip],.8,(1,5),(.3,1.2),scratch)


def rear_path(off=0, bend=100, foot=288, middle=75, r_=300):
    """The arch at the end of the canopy, `off` mm outside its inner edge: a circle down to 100 degrees, then
    straight on, and round a fillet out to the rail on the sill. The seat's rear wall follows the same line."""
    a = radians(10)
    down = (foot-bend*(1+sin(a))-middle-r_*sin(a))/cos(a) # Length of the straight part.
    x, y = r_*cos(a)-down*sin(a)+bend*cos(a), foot-bend
    places = [(r_*sin(t),middle-r_*cos(t),sin(t),-cos(t)) for t in (radians(2*i) for i in range(51))]
    places += [(r_*cos(a)-down*k*sin(a),middle+r_*sin(a)+down*k*cos(a),cos(a),sin(a)) for k in (.33,.67)]
    places += [(x-bend*cos(t),y+bend*sin(t),cos(t),-sin(t)) for t in (radians(-10+100*i/16) for i in range(17))]
    places.append((406,foot,0,-1)) # Under the edge of the rail.
    law = off if callable(off) else lambda k: off # Of the way down, for an edge that changes its distance.
    return [(px+nx*law(i/(len(places)-1)),py+ny*law(i/(len(places)-1))) for i,(px,py,nx,ny) in enumerate(places)]


def rear():
    """Arch at the end of the canopy, of one width down to the rails it is bolted to. The wall inside it
    belongs to the seat."""
    for s in (-1,1):
        line_ = lambda off, z: flip(s,[V((x,y,z)) for x,y in rear_path(off)])
        skin([line_(0,-523),line_(0,-500),line_(2,-497),line_(30,-496),line_(34,-499),line_(34,-523)],dark_)
        rubber = lambda k: 48-13*ease((k-.76)/.2) # It ends level with the rail.
        skin([line_(34,-499),line_(rubber,-506)],seal)
        skin([line_(0,-521),line_(rubber,-521)],seal,False,V((0,0,-1)))
        face_ = [p for p,_ in spaced(line_(16,-496),46,20 if s > 0 else 66)]
        for p in face_:
            if abs(p.x) < 318:
                with_washer(p,V((0,0,1)),4.6)
        rubbed(line_(1.4,-496.4),.36)
        rubbed(line_(31,-495.6),.3)
        # Corner: an angle bolted to the arch and to the rail.
        low, high = rear_path(5)[-10:], rear_path(29)[-10:]
        sheet_ = [(x,y) for x,y in low if x < 385]+[(386,low[-1][1]),(386,high[-1][1])]+[(x,y) for x,y in high[::-1] if x < 385]
        solid([flip(s,[V((x,y,z)) for x,y in sheet_]) for z in (-497,-492.6)],dark_)
        side_ = [(284,-494),(258.6,-494),(258.6,-424),(264,-414),(278,-414),(284,-424)]
        solid([flip(s,[V((x,y,z)) for y,z in side_]) for x in (391,386.4)],dark_)
        tube(flip(s,[V((386.6,y,-492.8)) for y in (258.8,271,283.8)]),1.8,dark_,8)
        rubbed(flip(s,[V((x,y,-492.2)) for x,y in sheet_]),.8,(1,5),(.2,.8))
        rubbed(flip(s,[V((386,y,z)) for y,z in side_]),.8,(1,5),(.2,.8))
        for x in (332,368):
            y = min(high,key=lambda p: abs(p[0]-x))[1]
            with_washer(V((s*x,y+12,-492.4)),V((0,0,1)),4.2)
        for z in (-474,-434):
            with_washer(V((s*386,271.3,z)),V((-s,0,0)),4.2)


# --- Windscreen ------------------------------------------------------------------------------------------------
PANE = V((0,-50,687.5))
RISE = V((0,-310,-225)).normalized() # Up the pane, which leans back over the panel.
OUT = RISE.cross(V((1,0,0)))
OUT = -OUT if OUT.z > 0 else OUT # Toward the pilot.
HALF, TALL = 185, 191


def oval(degrees, d=0, lift=0):
    """On the frame of the pane: `d` mm outside the glass, `lift` toward the pilot."""
    a = radians(degrees)
    n = V((sin(a)*TALL,cos(a)*HALF)).normalized()
    return PANE+V((1,0,0))*(HALF*sin(a)+d*n.x)+RISE*(TALL*cos(a)+d*n.y)+OUT*lift


BROAD = 68
EDGE = 3 # Degrees of every step.


def windscreen():
    turns = range(0,361,EDGE)
    band = lambda d, lift: [oval(a,d,lift) for a in turns]
    # The joint of the glass, a pale bead, the black flange in one piece with its rolled edges.
    skin([band(-3,-14),band(-2.4,-1),band(0,1.6),band(3,1.8),band(4.4,0)],bead)
    skin([band(4.4,0),band(6,3),band(9,4.4),band(24,5),band(BROAD-10,5),band(BROAD-3,4),band(BROAD,1),band(BROAD+1,-6)],bow_)
    skin([band(BROAD+1,-6),band(BROAD+2,-2),band(BROAD+5,-1),band(BROAD+8,-4),band(BROAD+9,-26)],rib_)
    skin([band(-3,-14),band(BROAD+20,-20)],seal,False,-OUT)
    rubbed([oval(a,7,4.4) for a in range(230,490,3)],.42)
    rubbed([oval(a,BROAD-3,4.6) for a in range(236,484,3)],.34)
    # Two rows of domed bolts, a pair at every place.
    for i in range(30):
        a = i*12+6
        if 138 < a < 222:
            continue
        for d,off in ((20,-2.4),(46,2.2)):
            dome(oval(a+off,d,5),OUT,4.3,bow_ if (i+d)%3 else dark_,.62,14)
            chip(oval(a+off,d+dice.uniform(-2,2),7.9),V((1,0,0)),RISE,dice.uniform(.5,1.6),dice.uniform(.2,.6),worn,.6)
    # Foot of the frame, in the colour of the hull, riveted over the flange.
    for s in (-1,1):
        rows = [[oval(180-s*a,d,l) for a in range(20,63,3)] for d,l in ((5,4),(7,6.4),(10,6.8),(BROAD-8,6.8),(BROAD-4,6),(BROAD-2,3))]
        skin(rows,sage)
        for k in (0,-1):
            skin([[r[k] for r in rows],[r[k]-OUT*4 for r in rows]],sage,False,V((0,-1,0)))
        for a in range(24,62,8):
            for d in (18,42,56):
                dome(oval(180-s*(a+(d%5)*.6),d,6.8),OUT,3.2,sage if d != 42 else steel,.6,12)
        rubbed(rows[1],.4,(1,5),(.2,.7),scratch)
        rubbed([r[-1] for r in rows],.5,(1,4),(.2,.8),scratch)
    # Bar across the foot of the glass, with the spring clip of the cover.
    tube(smooth([V((-128,99,770)),V((-60,109,781)),V((0,111,784)),V((60,109,781)),V((132,99,770))],8),6,sage,14)
    c = V((-30,96,772))
    solid([[c+V((x,y,z)) for x,y in ((-7,-22),(7,-22),(8,10),(-8,10))] for z in (-6,-3)],steel)
    box(-30,82,763.6,11,7,2.6,steel,1)
    with seated(V((-30,92,765.6)),(1,0,0),(0,0,1)):
        slotted(0,0,0,2)


def roof():
    """Skin between the pane and the crown of the bow, and the strips along both quarter windows."""
    n = 16
    for s in (-1,1):
        rows = []
        for j in range(9):
            t = j/8
            line_ = []
            for i in range(n+1):
                k = i/n
                p, q = oval(k*62,BROAD+4,-4), on_circle(k*36,REACH+6,28)
                m = p.lerp(q,t)
                # The hull is rounder than a straight line between them.
                out = V((m.x*.0014,-1,0)).normalized()
                pinch = 1-.20*sin(t*3.1416)*k**3
                line_.append(V((m.x*pinch,m.y,m.z))+out*10*sin(t*3.1416))
            rows.append(line_)
        rows = [flip(s,r) for r in rows]
        skin(rows,skin_)
        edge = [r[-1] for r in rows]
        tube(edge,4.6,rib_,12)
        tube([p+V((-s*7,.5,0)) for p in edge],2,bow_,10)
        for p,along in spaced([r[-2] for r in rows],24,12):
            dome(p,V((0,1,-.3)),2.4,steel,.6,10)


BASE = [V(p) for p in ((203,82,786),(230,105,740),(258,126,692),(280,146,640),(294,162,592),(302,176,540),(305,188,480),(306,197,430),(303,204,396),(299,205,372))]


def skirt(s):
    """Dark hull below the quarter window: from the foot of its glass out over the ends of the panel
    and down behind the walls."""
    top = smooth(BASE,3)
    rows = [top]
    for reach,fall,pinch in ((8,2,.22),(60,18,.22),(120,38,.22),(172,72,.22),(192,150,.12),(215,300,0)): # Behind the walls it stays wide.
        line_ = []
        for p in top:
            k = ease((790-p.z)/170) # Narrow at the front, full width over the panel.
            aft = ease((470-p.z)/110)
            w = reach*(.22+.78*k)*(1-pinch*aft)
            line_.append(V((p.x+w,p.y+fall+(14*aft if reach > 50 else 0),p.z)))
        rows.append(line_)
    rows = [flip(s,r) for r in rows]
    skin(rows,skin_)
    # Seat of the glass.
    tube(rows[0],4.6,rib_,12)
    skin([[p+V((0,-3,0)) for p in rows[0]],[p+V((s*16,-9,0)) for p in rows[0]]],seal)
    for p,along in spaced([a.lerp(b,.35)-V((0,.4,0)) for a,b in zip(rows[1],rows[2])],34,20):
        dome(p,V((0,-1,0)),2.6,steel,.6,10)
    # Closed behind the panel, from the deck out to the hull.
    skin([[V((s*200,120,628)),V((s*200,320,628))],[V((s*268,146,628)),V((s*268,320,628))],[V((s*480,196,628)),V((s*480,420,628))]],skin_,False,V((0,0,-1)))
    skin([[V((s*196,126,z)),V((s*250,132,z)),V((s*300,150,z))] for z in (870,740,624)],skin_,False,V((0,-1,0)))
    # Open tube at the foot of the bow, along the glass to the hood.
    a = (V((285,133,353)),V((291,138,420)),V((300,146,500)),V((306,150,580)),V((300,146,660))) if s > 0 else (V((272,116,349)),V((284,126,420)),V((296,138,500)),V((302,146,580)),V((296,142,660)))
    a = flip(s,a)
    path = smooth(a,8)
    start = (path[1]-path[0]).normalized()
    tube(path[2:],12.6,sage,20)
    round_(path[0],start,[(10.6,26),(10.6,1),(12,-.6),(13.4,-.6),(14.2,1),(14.2,20),(13,21),(13,30)],dark_,32)
    button(path[0]+start*24,10.6,.5,shroud,-start,24)
    for i in (16,26):
        d = (path[i+1]-path[i]).normalized()
        round_(path[i],d,[(12.6,-7),(14,-6.4),(14,6.4),(12.6,7)],steel,28)
        q = path[i]+V((s*4,13,0))
        solid([[q+V((x,y,z)) for x,y in ((-4,0),(4,0),(8,26),(-8,26))] for z in (-5,5)],steel)
        screw_on(path[i]+V((-s*13.6,2,0)),V((-s,.1,0)),2.6)
    for _ in range(26):
        i = dice.randint(3,len(path)-3)
        t = dice.uniform(-1.4,1)
        out = V((-s*cos(t),sin(t)*-1,-.1)).normalized()
        chip(path[i]+out*12.8,V((0,0,1)).cross(out),V((0,0,1)),dice.uniform(1,7),dice.uniform(.2,.9),scratch,.4)


# --- What hangs from the crown ------------------------------------------------------------------------------------
PLATE = V((0,-6,452))


def sight():
    """Optical sight: a black column on a cast bracket, its glass between two arms, the box of the
    seeker and of the missiles at its right."""
    top = on_circle(0,REACH,10)
    # Bracket, bolted to the angle of the bow.
    out = [(-58,-12),(58,-12),(60,0),(40,12),(30,34),(-30,34),(-40,12),(-60,0)]
    solid([[V((x*k,top.y+8+y,top.z+d)) for x,y in out] for d,k in ((-15,.97),(-13.6,1),(-8,1))],sage)
    for x,y in ((-48,0),(48,0),(-20,24),(20,24)):
        screw_on(V((x,top.y+8+y,top.z-15)),V((0,0,-1)),4)
    rubbed([V((x,top.y+8+y,top.z-15.2)) for x,y in out+out[:1]],.6,(1,5),(.2,.8),scratch)
    # Column, stepped where it turns.
    c = V((0,0,462))
    round_(V((0,top.y+14,462)),V((0,1,0)),[(17,-6),(17,20),(21,21),(21,38),(18.6,39),(18.6,58),(23,60),(24,62),(24,84),(22,87),(22,96),(18,99),(.05,99)],dark_,40)
    for h in (21.4,38,61.4,84.4):
        round_(V((0,top.y+14+h,462)),V((0,1,0)),[(21.6 if h < 50 else 24.4,-.5),(21.8 if h < 50 else 24.6,0),(21.6 if h < 50 else 24.4,.5)],scratch,40)
    for i in range(20): # Ribs of the housing of the lamp.
        a = i*tau/20
        rod(V((cos(a)*18.8,top.y+54,462+sin(a)*18.8)),V((cos(a)*18.8,top.y+71,462+sin(a)*18.8)),1.3,dark_,6)
    y = top.y+108
    solid([[V((x,y+h,z)) for x,z in ((-44,446),(44,446),(50,452),(50,474),(44,480),(-44,480),(-50,474),(-50,452))] for h in (0,2,12,14)],dark_)
    rod(V((-64,y+7,462)),V((64,y+7,462)),4.4,steel,20)
    for s in (-1,1):
        button(V((s*64,y+7,462)),7.6,4,dark_,V((s,0,0)),24)
        # Arm that carries the glass.
        arm = [(454,y+2),(470,y+2),(472,y+14),(468,y+44),(463,y+58),(452,y+58),(448,y+48),(452,y+16)]
        solid([[V((s*x,b,a)) for a,b in arm] for x in (54,60)],dark_)
        rubbed([V((s*54,b,a-.4)) for a,b in arm],.6,(1,4),(.2,.6))
        for h in (24,48):
            screw_on(V((s*53.8,y+h,460)),V((-s,0,0)),2.8)
            button(V((s*50,y+h,452)),4,8,dark_,V((0,0,-1)),18)
    # The glass: rounded below, with ground edges that catch the light.
    shape = [(-52,y+18),(52,y+18),(52,24)]+[(52*cos(radians(a)),24+18*sin(radians(a))) for a in range(12,169,12)]+[(-52,24)]
    ground = [V((a,b,456)) for a,b in shape]
    back = [p+V((0,0,6)) for p in ground]
    skin([ground+ground[:1],back+back[:1]],named_glass,False,None)
    tube(ground[2:-1]+[ground[-1]],.7,bead,6)
    first = len(verts)
    verts.extend(tuple(p) for p in ground)
    tile(list(range(first,len(verts))),clear,False)
    # Knob of the ring at its left: white, deeply fluted.
    axis = V((-.5,.35,-.8)).normalized()
    p = V((-22,top.y+58,446))
    round_(p,axis,[(9,0),(9,12)],dark_,24)
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    star = lambda r, h: [p+axis*h+(u*cos(i*tau/64)+w*sin(i*tau/64))*r*(1+.13*cos(i*tau/8)) for i in range(64)]
    solid([star(13,11),star(15,12.6),star(15,38),star(13.4,40.4)],pale,False)
    button(p+axis*40,7,.8,ink,axis,24)
    with seated(p+axis*41,(1,0,0),-axis):
        line(0,0,0,-5.6,0,shroud,1.2)
    # Box at its right.
    a = V((58,top.y+78,444))
    with seated(a,(1,0,-.10),(-.10,.16,1)):
        body = ringed(0,0,60,86,4,3)
        casting(body,0,44,dark_,1.4)
        casting(ringed(0,-6,51,52,3,3),-1.8,2.4,skin_,.5)
        for x,y_ in ((-24,-38),(24,-38),(-24,38),(24,38)):
            slotted(x,y_,0,2.8)
        label(0,-36.4,-.1,'ПРИЦЕЛ',4.4,ink)
        for x in (-14,0,14):
            lathe(x,-22,[(.05,-3.6),(2.2,-3.6),(2.4,-6.6),(4.4,-6.8),(5.4,-5.6),(5.8,-1)],steel if x else brass,22)
        label(0,-11.6,-1.9,'ЭФФЕКТ ДАЛЬН',3.4,ink)
        label(-13,-3.6,-1.9,'ППУ',5,ink)
        label(13,-3.6,-1.9,'УРВВ',5,ink)
        for x,name in ((-13,'PPU'),(13,'URVV')):
            lathe(x,11,[(9.4,-2),(10,-5.6),(11.4,-5.8),(12,-4.6),(12.2,-1.6)],steel,28)
            lathe(x,11,[(.05,-9.4),(4,-9),(7.6,-7),(9.2,-4)],LAMPS[name],26)
    solid([[V((x,b,z)) for x,z in ((20,452),(40,452),(40,466),(20,466))] for b in (top.y+40,top.y+80)],dark_)
    # Its cable, wrapped in tape, back up to the bow.
    tube(smooth([V((86,top.y+44,470)),V((104,top.y+38,466)),V((116,top.y+52,462)),V((110,top.y+70,464)),V((94,top.y+66,474)),V((92,top.y+40,484)),V((104,top.y+20,488)),V((124,top.y+18,482))],7),5,wrap,14)
    for t in (V((99,top.y+38.6,467)),V((93,top.y+58,478))):
        dome(t,V((0,0,-1)),6,cord,.8,14)


def mirror():
    """The mirror hangs before the bracket of the sight on two short arms."""
    c = V((0,-186,424))
    n_ = (-c).normalized().lerp(V((0,.02,-1)),.42).normalized()
    u = V((1,0,0))
    v = n_.cross(u)
    v = v if v.y > 0 else -v
    outline = ringed(0,0,176,42,13,5)
    ring_ = [c+u*x+v*y for x,y in outline]
    whole = ring_+ring_[:1]
    grown = lambda d, h: [p+(p-c).normalized()*d+n_*h for p in whole]
    skin([grown(-.4,1.4),grown(.5,2.4),grown(1.8,2.3)],worn)
    skin([grown(1.8,2.3),grown(3.2,.6),grown(3.4,-7),grown(1,-11),grown(-14,-14)],bow_,True,None)
    start = len(verts)
    verts.extend(tuple(p) for p in grown(-14,-14)[:-1])
    tile(list(range(start,len(verts))),bow_,False,-n_)
    looking_glass('CROWN',ring_,c,n_,silver)
    for s in (-1,1):
        a = V((s*66,c.y-8,c.z+10))
        b = on_circle(s*12.5,REACH+2,-1)
        rod(a,b,5,dark_,18)
        button(b-(b-a).normalized()*7,8,2.6,dark_,-(b-a).normalized(),20)
        button(a,8,5,dark_,(b-a).normalized(),20)


def fittings():
    """Small parts on the bow: the clips and leads of the photographed aircraft, the plate of the
    lock at the left foot."""
    # Lead along the crown with its clips.
    lead = [on_circle(a,REACH-3.4,12) for a in range(-64,-9,3)]
    tube(lead,3.2,cord,10)
    for a in range(-60,-14,11):
        p = on_circle(a,REACH-3.4,12)
        way_ = (on_circle(a+1,REACH-3.4,12)-p).normalized()
        round_(p,way_,[(3.2,-4),(4.2,-3.6),(4.2,3.6),(3.2,4)],steel,18)
    # Two small lamps on ball joints, turned to the panel.
    for s in (-1,1):
        p = on_circle(s*51,REACH-2,10)
        inward = (MIDDLE-p).normalized()
        button(p,9,5,dark_,inward,24)
        j = p+inward*13
        rod(p,j,3.4,steel,14)
        dome(j-inward*2,inward,5,dark_,1,14)
        aim = (V((s*120,330,600))-j).normalized()
        round_(j+aim*2,aim,[(5,0),(7.6,1),(8,3),(8,30),(9.4,31),(9.4,38),(8.4,38.6),(7.6,36),(.05,35)],dark_,28)
        round_(j+aim*37.4,aim,[(7.4,0),(6,1.2),(.05,1.8)],pale,24)
    # Plate at the left foot.
    p = on_circle(-92,REACH-1.2,10)
    inward = (MIDDLE-p).normalized()
    for off,text in ((0,'ФОНАРЬ'),):
        with seated(p+inward*1.5,V((0,1,-.2)),-inward):
            casting(ringed(0,0,46,13,1.4,3),0,1.6,shroud,.3)
            border(ringed(0,0,43.4,10.6,1,3),-.15,ink,.35)
            label(0,0,-.2,text,5.4,ink)


named_glass = clear
LAMPS = {'PPU':lens('PPU','f0b22c','8a6a24'),'URVV':lens('URVV','5fe88a','8d8f8b')}
for side_ in (-1,1):
    bow(side_)
    ring_of_canopy(side_)
    skirt(side_)
spine()
rear()
windscreen()
roof()
sight()
mirror()
fittings()

build('Flagon canopy','models/interior/flagon_canopy.glb','Flagon_canopy',station='seat',lit=True)

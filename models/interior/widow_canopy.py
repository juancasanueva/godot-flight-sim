"""YF-23 canopy: the bow of the windscreen, which runs on into the sills; the bolted frame of the
closed canopy behind it with its two mirrors and grab handles; the arch at the end of the canopy
and the frame along the foot of the windscreen.

Run from repo root in Blender. Coordinates are those of front_kit.py: right, down and forward in
mm from the pilot's eyes. The bow was solved from two photographs of the first prototype: a true
circle down to 65 degrees at both sides of the crown, then straight, in a plane that leans nine
degrees forward at the top (seven places, 1.5 mm root mean square).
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

for coat,rgb in [(boot,'1f2123'),(black,'222427'),(alloy,'a9a8a2'),(screw,'66676a'),(red,'b03a24'),(yellow,'d2a02a'),(white,'e4e4da')]:
    recolor(coat,rgb)
bow_ = paint('Bow enamel', '4d555e', .08, .10, .42)
dark_ = paint('Black enamel', '42474d', .09, .12, .46)
skin_ = paint('Side panels', '3b434b', .10, .10, .55)
wall_ = paint('Inner wall', '3f474f', .10, .10, .55)
seal = paint('Padding', '1b1d1f', .05, .0, .72)
rib_ = paint('Rubber', '2a2c2f', .05, .0, .6)
bead = paint('Anodized sill', '9a9280', .09, .12, .5)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
steel = paint('Nickel', '8f9092', .10, .5, .4)
worn = paint('Machined edges', '9aa0a5', .10, .4, .45)
scratch = paint('Scuffs', '7d858c', .06, .3, .5)
ink = paint('Engraving', 'd6d6cc', .12, .0, .6)
silver = paint('Mirror', '20282c', .1, .0, .2)
dice = Random(23)
V = Vector

# --- The bow and its frame of reference -------------------------------------------------------------
LEAN = radians(9.05)
UP = V((0,-cos(LEAN),sin(LEAN))) # In the plane of the bow.
AHEAD = V((0,sin(LEAN),cos(LEAN))) # Across it, away from the pilot.
REACH = 440
MIDDLE = V((0,0,493))-UP*310
LAST = 65 # Degrees from the crown where the circle ends.
STRAIGHT = 330 # Length of the side below it.
ROUND, SIDE, FOOT, LONG = 65, 22, 30, 16 # Steps of the circle, of the side, the foot and the sill.
END = -600


def on_circle(degrees, r=REACH, deep=0):
    a = radians(degrees)
    return MIDDLE+V((1,0,0))*r*sin(a)+UP*r*cos(a)+AHEAD*deep


def sill_at(z):
    return V((562-(339-z)/939*6,636-(339-z)*.038,z))


def even(path, n):
    """As many equal steps along a path."""
    walk = [0]
    for p,q in zip(path,path[1:]):
        walk.append(walk[-1]+(q-p).length)
    out = []
    for i in range(1,n+1):
        d = walk[-1]*i/n
        j = next(k for k in range(1,len(walk)) if walk[k] >= d-1e-6)
        out.append(path[j-1].lerp(path[j],(d-walk[j-1])/(walk[j]-walk[j-1])))
    return out


def guide():
    """The line that every part of the bow keeps its distance from: from the crown round to the side,
    straight down, round the foot and aft along the sill. Every place comes with its directions
    outward and deep: forward on the bow, down on the sill."""
    path = [on_circle(LAST*i/ROUND) for i in range(ROUND+1)]
    way_ = (on_circle(LAST+.01)-on_circle(LAST)).normalized()
    path += [path[-1]+way_*STRAIGHT*i/SIDE for i in range(1,SIDE+1)]
    turn = [path[-2],path[-1],V((549.5,471,411)),V((556.4,523,392)),V((560.6,567,363)),V((562.4,601,323)),V((562.8,622,272)),sill_at(212),sill_at(150),sill_at(90)]
    bend = smooth(turn,30)[30:-60]
    path += even(bend,FOOT)
    z0 = path[-1].z
    path += [sill_at(z0+(END-z0)*(i/LONG)) for i in range(1,LONG+1)]
    places = []
    foot = ROUND+SIDE
    for i,p in enumerate(path):
        t = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized() if i else V((1,0,0))
        k = max(0,min(1,(i-foot)/FOOT))
        turn = LEAN+(radians(90)-LEAN)*ease(k)
        d = V((0,sin(turn),cos(turn)))
        d = (d-t*d.dot(t)).normalized()
        n = d.cross(t)
        a = radians(LAST*min(i,ROUND)/ROUND)
        side = V((sin(a),0,0))+UP*cos(a) if i <= foot else V((1,0,0))
        places.append((p,n if n.dot(side) > 0 else -n,d,k))
    return places


PLACES = guide()
CORNER = ROUND+SIDE


def row(s, out, deep, first=0, last=None):
    """One edge of the section along the whole guide; numbers, or laws of the way down the foot."""
    f = lambda q, k: q(k) if callable(q) else q
    return flip(s,[p+n*f(out,k)+d*f(deep,k) for p,n,d,k in PLACES[first:last]])


def facets(rows, color):
    """Sheet whose bends stay sharp, though it is smooth along its length."""
    for a,b in zip(rows,rows[1:]):
        skin([a,b],color)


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
            chip(p+across*dice.uniform(-.5,.5),across,along,dice.uniform(*long),dice.uniform(*wide),dice.choice((worn,scratch,scratch)) if color is None else color)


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


def bolt_on(p, out, r):
    """Hexagonal bolt with its washer, sealed with a little paint."""
    out = out.normalized()
    button(p-out*.4,r*1.42,1.3,dark_,out,22)
    u = out.orthogonal().normalized()
    w = out.cross(u)
    turn = dice.uniform(0,tau)
    six = lambda k, h: [p+out*h+(u*cos(turn+i*tau/6)+w*sin(turn+i*tau/6))*r*k for i in range(6)]
    solid([six(1,.6),six(1,r*.78),six(.86,r*.95)],screw)
    button(p+out*(r*.93),r*.56,r*.34,steel,out,14)
    for _ in range(2):
        a = dice.uniform(0,tau)
        chip(p+out*(r*.98)+(u*cos(a)+w*sin(a))*r*.6,u,w,dice.uniform(.4,1.3),dice.uniform(.2,.5),worn,.6)


# --- Bow and sills -------------------------------------------------------------------------------------
STEP = 13 # From the edge of the bow to that of the canopy.


def bow(s):
    """Hollow casting of the bow: its inner face carries the windscreen, its rear face the seal that
    the canopy closes on. Below, it becomes the cap of the sill."""
    drop = lambda k: 50-4*ease(k*2.2) if k < .45 else 46-28*ease((k-.45)/.55)
    lines = [row(s,mix(7,1),drop),row(s,1.2,4),row(s,0,1.6),row(s,.5,.3),row(s,2,-.5),row(s,10,-.8)]
    facets(lines,bow_)
    skin([row(s,10,-.8),row(s,10.8,1.6),row(s,STEP+3,1.8)],shroud)
    # Behind its inner edge, where the glass is seated.
    skin([row(s,mix(7,1),drop),row(s,mix(12,14),drop),row(s,mix(20,22),mix(46,16))],seal)
    glass_ = row(s,mix(7.6,1),lambda k: drop(k)-.6,0,CORNER+8)
    tube(glass_,2.4,rib_,8)
    # Marks on the edge that every glove, strap and helmet passes.
    rubbed(row(s,.2,.4),.26)
    for _ in range(30):
        i = dice.randint(3,len(PLACES)-6)
        p, n, d, k = PLACES[i]
        along = PLACES[i+1][0]-p
        w = along.normalized()*dice.uniform(-1,1)+n*dice.uniform(-.7,.7)
        q = p+n*dice.uniform(1,3)+d*dice.uniform(6,34)
        chip(*flip(s,[q,w.cross(n),w]),dice.uniform(1.5,7),dice.uniform(.12,.35),scratch,.7)
    # Small bolts along the inner face, close together.
    face_ = [p+n*(1.2+5.8*.55*(1-k))+d*27 for p,n,d,k in PLACES[:CORNER+10]]
    outs = [n for p,n,d,k in PLACES[:CORNER+10]]
    want = 14
    for i,(p,q) in enumerate(zip(face_,face_[1:])):
        step = (q-p).length
        while want <= step:
            c, o = flip(s,[p.lerp(q,want/step),-outs[i]])
            dome(c,o,3.3,screw,.62,12)
            button(c-o.normalized()*.3,4.6,.8,dark_,o,14)
            want += 34
        want -= step
    # Flush screws of the sill.
    for i in range(CORNER+FOOT+1,len(PLACES)-1,2):
        p, n, d, k = PLACES[i]
        screw_on(*flip(s,[p+n*1+d*9,-n]),2.4,screw)


def ring_of_canopy(s):
    """Frame of the closed canopy, right behind the bow: a deep angle, bolted all round to the edge of
    its glass, which lies on the sill below."""
    near = mix(-35,-44)
    edge = lambda d: lambda k: near(k)+d
    lines = [row(s,STEP+4,3.8),row(s,STEP,-1),row(s,STEP,edge(3)),row(s,STEP+.7,edge(1)),row(s,STEP+2.6,near),row(s,mix(39,48),near),row(s,mix(41,50),edge(1.6))]
    facets(lines,dark_)
    # Clamping strip over the edge of the glass.
    facets([row(s,mix(26,31),edge(-.2)),row(s,mix(26.4,31.4),edge(-2.4)),row(s,mix(27.4,32.4),edge(-3)),row(s,mix(42,51),edge(-3)),row(s,mix(43,52),edge(-2)),row(s,mix(43,52),edge(4))],bow_)
    skin([row(s,mix(42.6,51.6),edge(-1)),row(s,mix(46,56),edge(.6)),row(s,mix(49,60),edge(7)),row(s,mix(50,62),4)],seal,True,None)
    skin([row(s,mix(50,62),4),row(s,mix(50,62),edge(6))],seal,False)
    rubbed(row(s,STEP+.5,edge(1.2)),.34)
    rubbed(row(s,mix(27,32),edge(-3)),.24)
    rubbed(row(s,mix(42.4,51.4),edge(-2.8)),.3)
    # Bolts through its inner face, and screws of the strip in between.
    line_ = [p for p,n,d,k in PLACES]
    want, n_ = 22, 0
    for i,(p,q) in enumerate(zip(line_,line_[1:])):
        step = (q-p).length
        while want <= step:
            t = want/step
            (pa,na,da,ka),(pb,nb,db,kb) = PLACES[i], PLACES[i+1]
            c, n, d, k = pa.lerp(pb,t), na.lerp(nb,t), da.lerp(db,t), ka+(kb-ka)*t
            if c.z > END+40:
                if n_%2 == 0:
                    bolt_on(*flip(s,[c+n*(STEP+.2)-d*(20+4*k),-n]),4.6)
                else:
                    screw_on(*flip(s,[c+n*mix(34.6,41.6)(k)+d*(near(k)-3),-d]),3,screw)
                    if c.z < 250:
                        dome(*flip(s,[c+n*(STEP+.2)-d*10,-n]),2.2,steel,.6,10)
            n_ += 1
            want += 31
        want -= step
    # Butt joints with their straps.
    for i in (30,CORNER+2,CORNER+FOOT+6):
        p, n, d, k = PLACES[i]
        t = (PLACES[i+1][0]-p).normalized()
        q = [p+n*(STEP-.6)-d*h+t*w for h,w in ((4,-9),(4,9),(33,9),(33,-9))]
        solid([flip(s,q),flip(s,[a+n*2 for a in q])],bow_)
        for h,w in ((9,-5.4),(9,5.4),(28,-5.4),(28,5.4)):
            dome(*flip(s,[p+n*(STEP-.6)-d*h+t*w,-n]),1.6,steel,.6,10)


def crown():
    """The plate where both halves of the frames meet, and the lead of its lamp."""
    p, d = on_circle(0,REACH+STEP-.8,-24), V((0,1,0))
    with seated(p,(1,0,0),AHEAD):
        pass
    q = [on_circle(a,REACH+STEP-1.4,-h) for h,a in ((4,-2.2),(4,2.2),(33,2.2),(33,-2.2))]
    solid([q,[c+UP*2 for c in q]],bow_)
    for h in (9,28):
        for a in (-1.5,1.5):
            dome(on_circle(a,REACH+STEP-1.4,-h),-UP,2.2,steel,.6,12)


# --- Mirrors and handles ----------------------------------------------------------------------------------
def mirror(s, title):
    """Kidney-shaped mirror that follows the bow, on a ball joint."""
    at_, half, wide, r_ = 42, 10.4, 23, REACH-31
    c = on_circle(at_,r_,-58)
    eye = (-c).normalized()
    n_ = (eye+V((0,.04,-1)).normalized()).normalized()
    # Outline in the plane of the bow: two arcs and round ends.
    outline = []
    for i in range(23):
        a = -half+2*half*i/22
        outline.append((a,wide))
    for i in range(1,16):
        t = i/16*radians(180)
        outline.append((half+wide*sin(t)/r_*57.3,wide*cos(t)))
    for i in range(23):
        a = half-2*half*i/22
        outline.append((a,-wide))
    for i in range(1,16):
        t = i/16*radians(180)
        outline.append((-half-wide*sin(t)/r_*57.3,-wide*cos(t)))
    ring_ = []
    for a,b in outline:
        q = on_circle(at_+a,r_+b,-58)
        # Tip it into the plane of the mirror along the view.
        q = q+AHEAD*((c-q).dot(n_)/AHEAD.dot(n_))
        ring_.append(q)
    ring_ = flip(s,ring_)
    c, n_ = flip(s,[c,n_])
    whole = ring_+ring_[:1]
    ways = []
    m = len(ring_)
    for i in range(m):
        t = (ring_[(i+1)%m]-ring_[i-1]).normalized()
        o = t.cross(n_).normalized()
        ways.append(o if o.dot(ring_[i]-ring_[(i+m//2)%m]) > 0 else -o)
    ways.append(ways[0])
    grown = lambda d, h: [p+o*d+n_*h for p,o in zip(whole,ways)]
    skin([grown(-.4,1.4),grown(.4,2.4),grown(1.8,2.6),grown(3,1.6)],worn)
    skin([grown(3,1.6),grown(3.6,-1),grown(3.2,-7),grown(-1,-12),grown(-9,-15)],boot,True,None)
    start = len(verts)
    verts.extend(tuple(p) for p in grown(-9,-15)[:-1])
    tile(list(range(start,len(verts))),boot,False,-n_)
    looking_glass(title,ring_,c,n_,silver)
    # Its joint: a boss on the frame of the canopy, a ball and a clamp.
    foot = flip(s,[on_circle(at_,REACH+STEP+4,-36.6)])[0]
    axis = (c-n_*15-foot).normalized()
    round_(foot,axis,[(17,-3),(17,3),(15,4.6),(9,6)],dark_,32)
    rod(foot+axis*4,c-n_*12,5.4,steel,20)
    dome(c-n_*18,-n_,10,dark_,.9,20)
    round_(foot,axis,[(7.4,9),(9,10),(9,17),(7.4,18)],bow_,24)
    for a in (-1,1):
        screw_on(foot+axis*3.4+axis.cross(n_).normalized()*a*12,-V((0,0,1)),2.4,steel)


def handle(s):
    """Bar that a pilot pulls the body round with, on two plates that are bolted to the frame."""
    def place(i, out, back):
        p, n, d, k = PLACES[i]
        return p+n*out-d*(36+back)
    first, last = ROUND-6, CORNER-3
    ends = []
    for i in (first,last):
        p, n, d, k = PLACES[i]
        t = (PLACES[i+1][0]-PLACES[i-1][0]).normalized()
        c = place(i,28,3)
        # Cast plate with a raised eye.
        with seated(flip(s,[c])[0],flip(s,[n])[0],flip(s,[d])[0]):
            casting(ringed(0,0,30,60,7,4),-3,6,bow_,1.4)
            casting(ringed(0,0,20,34,7,4),-9,7,dark_,1.6)
            for x,y in ((-9.5,-24),(9.5,-24),(-9.5,24),(9.5,24)):
                slotted(x,y,-3,3,steel)
        ends.append((place(i,30,8),place(i,16,40),t))
    (a,b,t0),(e,f,t1) = ends
    mid = [b.lerp(f,k)-V((3,0,0))*sin(k*3.1416) for k in (.12,.5,.88)]
    path = smooth([a,a.lerp(b,.7),b+t0*14]+mid+[f-t1*14,e.lerp(f,.7),e],7)
    tube(flip(s,path),5.8,dark_,18)
    rubbed([p-p.normalized()*5.6 for p in flip(s,path)[18:-18]],.5,(2,9),(.3,1.2),scratch,4)
    for k in (a,e):
        q = flip(s,[k])[0]
        d = flip(s,[AHEAD])[0]
        round_(q-d*6,d,[(7,0),(9.6,1.4),(9.6,9),(7,10)],bow_,24)


# --- Arch at the end ---------------------------------------------------------------------------------------
def arch(r_, corner):
    """Right half of the arch from its crown: a circle and, for the outer edge, a bend out to the rail."""
    places = [V((r_*sin(radians(a)),718-r_*cos(radians(a)),0)) for a in [i*2.4 for i in range(29)]]
    if corner:
        last, x1 = places[-1], 628
        turn = [places[-2],last,V((551,540,0)),V((572,566,0)),V((600,582,0)),V((x1,587,0)),V((x1+20,588,0))]
        return places[:-1]+[last]+even(smooth(turn,10)[10:-10],12)
    last = places[-1]
    return places+[last.lerp(V((520,652,0)),i/12) for i in range(1,13)]


def rear():
    """The arch that the canopy ends on; the wall inside it belongs to the seat."""
    inner, outer = arch(528,False), arch(572,True)
    for s in (-1,1):
        cut_ = lambda t, z: flip(s,[a.lerp(b,t)+V((0,0,z)) for a,b in zip(inner,outer)])
        lay = lambda pts, z: flip(s,[p+V((0,0,z)) for p in pts])
        skin([lay(inner,-599),cut_(0,-578),cut_(.03,-576),cut_(.96,-575),cut_(1,-577),lay(outer,-600),[p+V((0,3,-40)) for p in lay(outer,-600)]],dark_,True,None)
        # Strip that holds the glass, and its seal.
        up_ = lambda d, z: flip(s,[p+(p-V((0,718,0))).normalized()*d*(1 if p.y < 560 else .2)+V((0,-d*.8 if p.y >= 560 else 0,z)) for p in outer])
        skin([up_(-1,-576),up_(5,-578),up_(8,-586),up_(6,-604)],seal,True,None)
        rubbed(cut_(.02,-575.6),.4)
        rubbed(cut_(.97,-575),.3)
        for i,(p,along) in enumerate(spaced(cut_(.5,-575.4),44,22 if s > 0 else 22)):
            if abs(p.x) < 560 and p.y < 630:
                bolt_on(p,V((0,0,1)),4.8)
        # Angle that joins it to the rail.
        base = sill_at(-560)
        x = base.x+STEP-1
        side_ = [(590,-574),(590,-506),(600,-496),(626,-496),(632,-506),(632,-574)]
        solid([flip(s,[V((q,y,z)) for y,z in side_]) for q in (x,x-4)],dark_)
        for y,z in ((604,-556),(604,-516),(622,-556),(622,-516)):
            screw_on(V((s*(x-4),y,z)),V((-s,0,0)),3,steel)
        rubbed(flip(s,[V((x-4.2,y,z)) for y,z in side_]),.8,(1,5),(.2,.8))
    # Crown: the lug that the canopy is raised by.
    c = V((0,718-550,-575))
    with seated(c,(1,0,0),(0,0,-1)):
        casting(ringed(0,4,70,34,8,4),-5,8,bow_,1.6)
        for x in (-26,26):
            slotted(x,4,-5,4,steel)
        rod((0,4,-20),(0,4,-4),9,steel,24)
        lathe(0,4,[(.05,-22),(9,-22),(10,-21),(10,-18),(8.8,-17)],dark_,28)


# --- Foot of the windscreen ----------------------------------------------------------------------------------
GLASS = [V(p) for p in ((538,392,479),(546,424,476),(550,441,482),(546,447,496),(531,444,528),(514,436,579),(490,427,650),(444,413,770),(376,398,900),(292,384,1020),(190,372,1130),(84,365,1200),(0,363,1216))]


def windscreen():
    """Frame along the lower edge of the one-piece windscreen, from the bow round the nose, and the dark
    deck between it and the glareshield."""
    path = smooth(GLASS,7)
    n = len(path)
    ways = []
    for i,p in enumerate(path):
        t = (path[min(i+1,n-1)]-path[max(i-1,0)]).normalized()
        o = V((0,1,0)).cross(t)
        if i < 12: # Round the corner by the bow the frame lies flat against the side.
            o = o.lerp(V((1,0,0)),1-i/12) if o.x > 0 else (-o).lerp(V((1,0,0)),1-i/12)
        o = o if o.dot(V((1,0,.6))) > 0 else -o
        ways.append(o.normalized())
    for s in (-1,1):
        f = lambda o, y, a=0, b=None: flip(s,[p+w*o+V((0,y,0)) for p,w in list(zip(path,ways))[a:b]])
        skin([f(10,-1),f(3,-3),f(-2,-2.4),f(-4,0),f(-4.4,3)],bead,True,None)
        skin([f(-4.4,1),f(-9,0),f(-15,1.4),f(-17,4),f(-17.4,30),f(-12,34)],skin_,True,None)
        tube(f(-3.2,-2),2,rib_,8)
        rubbed(f(-14.8,1),.24)
        for q,along in spaced(f(-10.4,.2,14),30,12):
            dome(q,V((-s*.2,-1,0)),2.5,screw,.5,10)
        # Outside: the hull falls away.
        skin([f(9,0),f(40,34),f(90,130),f(120,330)],skin_,True,None)
        # Deck ahead of the panel, in under the glareshield.
        a = next(i for i,p in enumerate(path) if p.z > 640)
        deep = lambda x: flip(s,[V((p.x*x,p.y+(1-x)*150+24,p.z-(1-x)*60)) for p in path[a:]])
        skin([f(-13,8,a),deep(.92),deep(.80)],shroud,False,V((0,-1,-.3)))
        # Web that closes the corner between the frame and the bow.
        corner = [p for p,w in zip(path,ways) if p.z < 512][:22]
        web = [PLACES[CORNER-4+i] for i in range(len(corner))]
        skin([flip(s,[p+V((-3,3,0)) for p in corner]),flip(s,[p+n*3+d*44 for p,n,d,k in web])],skin_,True,None)


for side_ in (-1,1):
    bow(side_)
    ring_of_canopy(side_)
    handle(side_)
crown()
mirror(-1,'LEFT')
mirror(1,'RIGHT')
rear()
windscreen()

build('Widow canopy','models/interior/widow_canopy.glb','Widow_canopy',station='seat',lit=True)

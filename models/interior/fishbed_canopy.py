"""MiG-21bis canopy: the keyhole windscreen in its riveted frame, the two quarter windows, the ring where
the hood closes with its brown rubber, the lower rails of the hood with their slots and the arch at
its end.

Run from repo root in Blender. Coordinates are those of front_kit.py: right, down and forward in
mm from the pilot's eyes. See fishbed_shape.py for the measures shared with the other parts.
"""
from math import cos, sin, atan2, degrees, tau, radians, hypot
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
import viper_finish
import fishbed_shape as shape

front_kit.PRINTED = True
viper_finish.COATINGS.clear() # The game paints wear of its own.

for coat,rgb in [(frame,'2a2c2e'),(rim,'5c5f63'),(screw,'5d5c57'),(panel,'2f3134'),(hood,'232527'),(boot,'1b1d1f'),(black,'1c1e20'),(alloy,'a9a8a2'),(red,'9c2018'),(white,'e4e4da')]:
    recolor(coat,rgb)
coat_ = paint('Cockpit enamel', shape.ENAMEL, .11, .06, .5)
new_ = paint('Side panels', shape.ENAMEL_LIGHT, .12, .05, .46)
deep_ = paint('Worn enamel', shape.ENAMEL_DEEP, .1, .06, .55)
dark_ = paint('Black enamel', '2c2e31', .09, .12, .46)
edge_ = paint('Anodized sill', '739c9e', .09, .2, .42) # Rubbed edge of the hull where the hood closes.
brown = paint('Rubber', '3b2a21', .05, .0, .7) # Sealant round every glass.
ribs_ = paint('Padding', '1b1a19', .05, .0, .72)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
steel = paint('Nickel', '8b8980', .10, .5, .4)
worn = paint('Machined edges', 'a3a196', .10, .4, .45)
scratch = paint('Scuffs', shape.CHIP, .06, .2, .55)
wire = paint('Trim', '1f1e1d', .05, .0, .8)
dice = Random(21)
V = Vector


def lens(name, rgb, base):
    """Glass that glows in a colour of its own."""
    index = paint('Lamp '+name,base,.10,.0,.35)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    palette[index].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color
    return index


# --- Marks of use and fasteners ------------------------------------------------------------------------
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
        if dice.random() < share*(1+.9*sin(p.y*.047+p.x*.033+p.z*.021+phase)):
            across = along.cross(p.normalized())
            chip(p+across*dice.uniform(-.5,.5),across,along,dice.uniform(*long),dice.uniform(*wide),dice.choice((worn,scratch,scratch)) if color is None else color)


def slotted(x, y, z, r=3, color=None):
    """Raised screw with a slot."""
    lathe(x,y,[(.05,z-1.5),(r*.7,z-1.4),(r*.96,z-.8),(r*1.04,z)],new_ if color is None else color,18)
    box(x,y,z-1.7,r*1.7,r*.3,.4,shroud,angle=x*7+y*13+z)


def screw_on(p, out, r=2.8, color=None):
    up = V((0,0,1)) if abs(out.normalized().z) < .8 else V((0,1,0))
    with seated(p,up.lerp(V((1,0,0)),dice.random()*.6),-out):
        slotted(0,0,0,r,color)


def bolt_on(p, out, r=5, color=None):
    """Hexagon on a washer."""
    out = out.normalized()
    button(p-out*.4,r*1.3,1.2,steel,out,20)
    u = out.orthogonal().normalized()
    w = out.cross(u)
    t0 = dice.uniform(0,tau)
    solid([[p+out*h+(u*cos(i*tau/6+t0)+w*sin(i*tau/6+t0))*r*k for i in range(6)] for h,k in ((0,1),(3.4,1),(4.2,.86))],steel if color is None else color)


def round_(p, axis, path, color, n=32):
    """Turned part: radii at distances along its axis, from the near end away."""
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    solid([[p+axis*h+(u*cos(i*tau/n)+w*sin(i*tau/n))*max(r,.05) for i in range(n)] for r,h in path],color,True)


# --- Ring where the hood meets the hull ------------------------------------------------------------------
R = shape.RADIUS-20 # Edge of the hull seen through the ring.
FOOT = 330


def ring_at(angle, out=0, deep=0):
    a = radians(angle)
    return V(((R+out)*sin(a),shape.MIDDLE-(R+out)*cos(a),shape.BOW+deep))


def ring_row(s, out, deep):
    """Once round from the crown, then straight down."""
    path = [ring_at(3*i,out,deep) for i in range(31)]
    path += [V((R+out,shape.MIDDLE+(FOOT-shape.MIDDLE)*k,shape.BOW+deep)) for k in (.25,.5,.75,1)]
    return flip(s,path)


def bow(s):
    row = lambda out, deep: ring_row(s,out,deep)
    skin([row(0,30),row(0,3),row(.8,1),row(3,.2),row(8,0)],edge_) # Bright angle of the hull.
    skin([row(8,0),row(8.4,3),row(9.4,3),row(9.8,-1)],shroud)
    skin([row(9.8,2),row(9.8,-1),row(11,-3),row(28,-7),row(30.4,-9),row(31,-13)],coat_)
    skin([row(31,-11),row(32.4,-15),row(34,-14.6),row(35.4,-18),row(37,-17.6),row(38.4,-21),row(40,-20.6),row(41.4,-24),row(43,-23.6),row(45,-28),row(50,-26)],brown,True,None)
    skin([row(43,-26),row(46,-33),row(50,-33),row(52,-20)],ribs_,True,None)
    rubbed(row(.4,1.4),.5,(2,9),(.3,1))
    rubbed(row(10.6,-2.4),.34)
    rubbed(row(29.6,-8),.5,(1,6),(.2,.9))
    for i in range(1,24):
        a = i*4+1.5
        p = ring_at(a,20.5,-5.3) if a < 91 else None
        if p:
            q, out = flip(s,[p,V((0,-.0,-1))])
            (bolt_on if i%6 == 3 else screw_on)(q,out,4.4 if i%6 == 3 else 3.6)
    for b in (262,300):
        bolt_on(*flip(s,[V((R+20,b,shape.BOW-5)),V((0,0,-1))]),5)
    for a in (34,71): # Butt straps of the angle.
        with seated(*flip(s,[ring_at(a,4,-.2),V((cos(radians(a)),sin(radians(a)),0))]),V((0,0,1))):
            casting(ringed(0,0,24,7,1,2),0,1.6,edge_,.3)
            for x in (-8,8):
                slotted(x,0,0,1.6,steel)
    for _ in range(26):
        a = dice.uniform(4,88)
        chip(*flip(s,[ring_at(a,dice.uniform(12,27),-7),ring_at(a,1)-ring_at(a),V((cos(radians(a)),sin(radians(a)),0))]),dice.uniform(1,7),dice.uniform(.15,.5),scratch,.5)


def crown():
    """Catch for the strut of the open hood, in the middle of the ring."""
    p = ring_at(0)
    solid([[V((x,p.y+y,p.z+z)) for x,y in ((-34,-2),(34,-2),(24,10),(12,13),(-12,13),(-24,10))] for z in (4,8)],coat_)
    for x in (-24,-12,12,24):
        screw_on(V((x,p.y+5,p.z+4)),V((0,0,-1)),2.6)
    solid([[V((x,p.y+y,p.z+z)) for y,z in ((-18,-12),(-18,-16),(2,-20),(14,-26),(20,-22),(17,-12),(6,-8),(0,2))] for x in (-9,7)],dark_)
    solid([[V((x,p.y+y,p.z+z)) for y,z in ((4,-20),(20,-34),(26,-32),(24,-24),(12,-14))] for x in (-16,-9.4)],steel)
    solid([[V((x,p.y+y,p.z+z)) for y,z in ((4,-20),(16,-38),(23,-38),(22,-26),(12,-14))] for x in (7.4,14)],steel)
    rod(V((-19,p.y+10,p.z-18)),V((17,p.y+10,p.z-18)),3.4,steel,18)
    for s in (-1,1):
        button(V((s*18,p.y+10,p.z-18)),5.4,3,steel,V((s,0,0)),18)
    rubbed([V((x,p.y+12,p.z+3.6)) for x in (-24,-12,12,24)],.7)


# --- Windscreen ------------------------------------------------------------------------------------------
K = 973/shape.PANEL # Sight lines of the picture, at the distances of this cockpit.
TOP, BASE = V((0,-88,640)), V((0,116,980)) # Middle of the flat glass at its upper edge and at its foot.
RISE = (TOP-BASE).normalized()
OUT = RISE.cross(V((1,0,0)))
OUT = OUT if OUT.dot(BASE) < 0 else -OUT # Toward the pilot.


def onto(x, y, lift=0):
    """Where a sight line meets the flat glass."""
    d = V((x*K,y*K,1))
    return d*(TOP.dot(OUT)/d.dot(OUT))+OUT*lift


def even(path, n):
    walk = [0]
    for p,q in zip(path,path[1:]):
        walk.append(walk[-1]+(q-p).length)
    out = []
    for i in range(n+1):
        d = walk[-1]*i/n
        j = next((k for k in range(1,len(walk)) if walk[k] >= d-1e-6),len(walk)-1)
        out.append(path[j-1].lerp(path[j],(d-walk[j-1])/max(walk[j]-walk[j-1],1e-9)))
    return out


KEYHOLE = [(0,-.105),(.047,-.099),(.082,-.077),(.104,-.042),(.112,0),(.106,.036),(.094,.07),(.084,.105),(.08,.14)]
TIP = 24 # Degrees from the crown where the quarter window begins.
QUARTER = [tuple(ring_at(TIP,0,8)),(130,-52,560),(147,-31,680),(167,10,780),(183,56,850),(207,114,910),(236,172,975)]
def seen(u, v, z):
    """Point at a distance, from where the pilot sees it: to the right and down, as tangents."""
    return ((z-shape.EYES)*u,(z-shape.EYES)*v,z)


# Edge of the quarter window: from the strut in a round corner and down beside the ring, round the corner
# outside the upper board, and on behind that board to the foot of the windscreen frame.
WINDOW = [seen(.258,-.069,621),seen(.284,-.060,606),seen(.336,-.036,590),seen(.395,.010,581),seen(.466,.080,576),seen(.533,.168,582),
    seen(.566,.222,593),seen(.596,.28,614),seen(.603,.325,635),seen(.590,.358,656),seen(.566,.375,678),seen(.541,.380,700),
    seen(.520,.378,724),seen(.4985,.372,752),(338,249,800),(306,222,870),(266,193,930),(236,172,975)]
CORNER = 10 # The lowest point of its round corner.
DUCT = ((320,237,562),(342,271,765)) # Axis of the air duct below it.


def windscreen():
    n = 44
    inner = even(smooth([onto(*p) for p in KEYHOLE],8),n)
    crown_ = [ring_at(TIP*i/12,0,8) for i in range(13)]
    down = even(smooth([V(p) for p in QUARTER],8),n-12)
    outer = crown_+down[1:]
    for s in (-1,1):
        a, b = flip(s,inner), flip(s,outer)
        out = flip(s,[OUT])[0]
        at = lambda k, lift: [p.lerp(q,k)+out*lift*(1 if i > 8 else .4+.6*i/8) for i,(p,q) in enumerate(zip(a,b))]
        # Joint of the flat glass, the flange with its rolled edges, brown sealant at the quarter window.
        skin([[p-out*16 for p in a],[p-out*1 for p in a],at(.012,2.6),at(.05,3.4),at(.07,1.6)],brown)
        skin([at(.07,1.6),at(.10,5),at(.16,6.4),at(.5,8),at(.84,6.6),at(.90,4),at(.92,0)],coat_)
        skin([at(.90,4),at(.975,5),at(.99,3)],coat_)
        skin([at(.985,3.6),at(1,1.6),at(1.004,-3),[p-out*18 for p in b]],brown,True,None)
        rubbed(at(.12,6.2),.34)
        rubbed(at(.86,6.6),.4)
        # Lamp of the angle of attack, the strip that leads to it from above and the cable that leaves it.
        level = min(range(n),key=lambda i: abs(at(LAMP[0],8)[i].y/at(LAMP[0],8)[i].z-LAMP[1]*K))
        spot = at(LAMP[0],8)[level]
        first = 5
        rise = lambda i: max(0,min(1,(i-first)/1.5))
        strip = lambda k, low, high: [low_.lerp(high_,rise(i)) for i,(low_,high_) in enumerate(zip(at(k,low),at(k,high))) if first <= i <= level]
        skin([strip(.15,5.6,5.6),strip(.155,5.8,8.6),strip(.18,6,9.8),strip(.51,7.6,10.8),strip(.535,7.6,9.8),strip(.54,7.2,7.2)],coat_)
        for k in (.17,.52):
            rubbed(strip(k,6.6,10.4),.3,(1,4),(.15,.5))
        for p,_ in spaced(strip(.33,9,10.4),38,26):
            if (p-spot).length > 20:
                screw_on(p,out,4)
        for p,_ in spaced(at(.28,7.4)[level:34],46,34):
            screw_on(p,out,4)
        for p,_ in spaced(at(.72,7.4)[:34],46,36):
            if (p-spot).length > 26:
                screw_on(p,out,3.4)
        for _ in range(20):
            i = dice.randint(3,30)
            p = at(dice.uniform(.58,.8),8)
            chip(p[i],p[i+1]-p[i],out.cross(p[i+1]-p[i]),dice.uniform(.3,1.2),dice.uniform(1,5),scratch,.6)
        stall_lamp(spot,at(LAMP[0],8)[level+1]-at(LAMP[0],8)[level-1],b[level]-a[level])
        run = at(.46,11.4)
        loom([run[level]+V((0,6,10))]+[run[i]+V((s*w,0,0)) for i,w in ((level+3,0),(level+6,2.5),(level+10,-2),(level+15,2),(level+20,0),(n-2,0)) if i < n-1])


LAMP = (.34,-.004) # The lamps beside the glass: how far across the frame, and their height in the picture.


def stall_lamp(p, along, across):
    """Red lamp of the angle of attack, close to its limit: a black box that stands out from the sloping
    frame, straight aft, with a ribbed glass in a worn rim."""
    w, h = 33, 20.5
    right, ahead = V((1,0,0)), V((p.x*.25,p.y*.5,p.z)).normalized()
    right = (right-ahead*right.dot(ahead)).normalized()
    down = ahead.cross(right)
    n = along.cross(across)
    # How far the frame lies ahead of a place beside the middle of the lamp.
    depth = lambda x, y: -(right*x+down*y).dot(n)/ahead.dot(n)
    near = min(depth(x,y) for x in (-w/2,w/2) for y in (-h/2,h/2))-15 # Its upper edge, too, is clear of the frame.
    with seated(p+ahead*near,right,ahead):
        box(0,0,0,w,h,11,dark_,2.6,0,1)
        edge = ringed(0,0,w-3.4,h-3.4,1.6,3)
        solid([[(x,y,11) for x,y in edge],[(x*.5,y,max(11.5,depth(x*.5,y)-near+4)) for x,y in edge]],ribs_) # Its foot.
        casting(ringed(0,0,w*.8,h*.7,1,3),-1.5,1.7,worn,.5)
        # Glass with upright ribs.
        half, tall = w*.7/2, h*.56/2
        front = [(-half+half*i/10,-2.1-(.5 if i%2 else 0)) for i in range(21)]
        solid([[(x,y,z) for x,z in front]+[(half,y,-1),(-half,y,-1)] for y in (-tall,tall)],STALL)


def loom(points):
    """Taped bundle of wires."""
    path = smooth(points,8)
    tube(path,3.3,shroud,10)
    for turn,color in ((0,wire),(2.1,brown),(4.2,wire)):
        strand, far = [], 0
        for i,p in enumerate(path):
            far += (p-path[i-1]).length if i else 0
            d = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            u = d.cross(V((0,0,1))).normalized()
            strand.append(p+(u*cos(turn+far*.018)+d.cross(u)*sin(turn+far*.018))*2.3)
        tube(strand,1.7,color,6)
    for p,d in spaced(path,43,22): # Tape.
        long = dice.uniform(5,9)
        round_(p,d,[(3.4,-long),(4.3,.6-long),(4.5,0),(4.3,long-.6),(3.4,long)],ribs_,14)


def quarters():
    """Hull round the quarter windows, their sealant, and the air duct below each."""
    for s in (-1,1):
        fine = 10
        strut = [p for p in smooth([V(p) for p in QUARTER],fine) if p.z < 612] # The web begins along it.
        edge = strut[:-1]+smooth([strut[-1]]+[V(p) for p in WINDOW],fine)
        free = len(strut)-1
        turn = free+(CORNER+1)*fine
        # Away from the glass within the hull, and out through the hull.
        off, out = [], []
        for i,p in enumerate(edge):
            d = (edge[min(i+1,len(edge)-1)]-edge[max(i-1,0)]).normalized()
            o = V((p.x,min(0,p.y-120)*1.3,0)).normalized()
            n = d.cross(o).normalized()
            n = n if n.dot(V((300,110,760))-p) < 0 else -n # From the middle of the glass.
            off.append(n)
            out.append((o-n*o.dot(n)).normalized())
        ring_of = lambda k, h: [p+n*k+o*h for p,n,o in zip(edge,off,out)]
        rolled = [(9,0),(5,-1.6),(2,-1.2),(.4,.6),(0,3)]
        skin([flip(s,ring_of(k,h)[free:]) for k,h in rolled],coat_)
        skin([flip(s,ring_of(k,h)[free:]) for k,h in ((.2,2.4),(-1.6,4),(-2.4,7),(1,13))],brown,True,None) # Sealant on the glass.
        rubbed(flip(s,ring_of(5.6,-1.8)[free+fine:]),.22,(1,7),(.2,.7))
        brim = [p+n*9*max(0,min(1,(i-free)/fine)) for i,(p,n) in enumerate(zip(edge,off))]
        # Skin under the glass: a ledge, then down behind the side walls.
        def down(p):
            w = shape.wall_x(330,p.z)+22 if p.z < shape.PANEL+20 else 356
            return [p,V((p.x+(w-p.x)*.35,p.y+14,p.z)),V((w-4,p.y+38,p.z)),V((w,max(p.y+70,324),p.z)),V((w+4,430,p.z))]
        rows = list(zip(*[down(p) for p in brim[turn:]]))
        skin([flip(s,list(r)) for r in rows],coat_)
        # Hull between the ring and the window, and on down to the side wall.
        foot = smooth(down(brim[turn])[:4],4)+[down(brim[turn])[4]]
        rear_ = brim[:turn]+foot
        n = len(rear_)
        near, a = [], TIP
        for i in range(n):
            if i < turn: # The point of the ring beside it, as the pilot sees them.
                q = edge[i]/(edge[i].z-shape.EYES)
                a = max(a,min(90,degrees(atan2(q.x,.517-q.y))))
                k = max(0,min(1,(a-52)/24))
                near.append(ring_at(a,2.5+29*k*k*(3-2*k),18))
            else:
                k = (i-turn)/(n-1-turn)
                h, p = max(0,(k-.2)/.8), near[turn-1]
                near.append(V((p.x+(389-p.x)*h*h*(3-2*h),p.y+(430-p.y)*k,p.z)))
        skin([flip(s,near),flip(s,blend(near,rear_,.33)),flip(s,blend(near,rear_,.68)),flip(s,rear_)],deep_)
        inside = flip(s,blend(near,rear_,.62))
        for p,_ in spaced(inside[free+5*fine:turn+4],27,10):
            dome(p,V((-s*.5,0,-1)),2.4,new_,.6,10)
        duct(s)


def duct(s):
    """Square air duct with rows of small holes along its edges, from the foot of the ring to the upper board."""
    a, b = (V(p) for p in DUCT)
    along = (b-a).normalized()
    side = along.cross(V((0,1,0))).normalized()
    side = side if side.x > 0 else -side
    up = side.cross(along).normalized()
    up = up if up.y < 0 else -up
    half, turn = 11, 3.4
    section = []
    for x,y,first in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(4):
            w = radians(first+k*30)
            section.append((x*(half-turn)+turn*cos(w),y*(half-turn)+turn*sin(w)))
    at = lambda h, k=1: [p+side*x*k+up*y*k for x,y in section for p in (a+along*h,)]
    long = (b-a).length
    solid([flip(s,at(h,k)) for h,k in ((0,.86),(1.4,.97),(3,1),(long*.5,1),(long,1))],coat_,True)
    def hole(p, n, r):
        q = n.cross(along).normalized()
        start = len(verts)
        verts.extend(tuple(flip(s,[p+n*.12+along*cos(i*tau/8)*r+q*sin(i*tau/8)*r])[0]) for i in range(8))
        tile(list(range(start,start+8)),shroud,False,flip(s,[n])[0])
    for i in range(int((long-14)/10)):
        h = 9+i*10
        for x in (-5.4,5.4):
            hole(a+along*h+up*half+side*x,up,1.5)
        hole(a+along*(h+5)-side*half+up*5.2,-side,1.3)
    for x,y,share in ((-1,1,.7),(1,1,.4),(-1,-1,.45)): # Paint gone from its edges.
        line_ = [a+along*long*i/12+side*x*(half-.9)+up*y*(half-.9) for i in range(13)]
        rubbed(flip(s,line_),share,(2,9),(.3,1.1))
    for i in range(len(section)): # Bare rim of the open end.
        if i%3 == 0:
            p = a+along*1.2+side*section[i][0]*.95+up*section[i][1]*.95
            chip(flip(s,[p])[0],flip(s,[side])[0],flip(s,[up])[0],2.6,.7,scratch,.4)
    # Bracket that hangs it on the hull, with its bolt.
    c = a+along*13-up*(half+12)-side*1
    with seated(*flip(s,[c,V((.86,0,.5))]),flip(s,[V((.5,.1,.86))])[0]):
        casting([(-13,-15),(13,-15),(13,9),(7,16),(-7,16),(-13,9)],0,3,new_,.8)
    bolt_on(*flip(s,[c+V((0,3,-1)),V((-.5,-.1,-.86))]),6.4)
    strap = b.lerp(a,.3) # Clip halfway.
    solid([flip(s,[strap+along*h+side*x*k+up*y*k for x,y in section]) for h,k in ((-5,1.0),(-5,1.1),(5,1.1),(5,1.0))],edge_)


# --- Hood ----------------------------------------------------------------------------------------------------
AFT, FORE = shape.REAR, shape.BOW-14


def rails(s):
    """Lower rail of the hood: a rolled lip with small holes, a slot that shows the rubber, and the riveted band."""
    x, top = shape.RAIL
    low = shape.SILL[1]
    zs = [FORE-(FORE-AFT)*i/24 for i in range(25)]
    line_ = lambda a, b: flip(s,[V((a,b,z)) for z in zs])
    lip = [(x+22,top+4),(x+18,top-2),(x+12,top-5),(x+5,top-4.4),(x+.8,top-1),(x,top+4),(x,top+15),(x+1,top+17)]
    skin([line_(a,b) for a,b in lip],coat_)
    skin([line_(x+22,top+4),line_(x+26,top-3),line_(x+34,top+2),line_(x+36,top+20)],brown,True,None)
    skin([line_(x+1,top+17),line_(x+10,top+18),line_(x+10,top+38),line_(x+1,top+39)],ribs_,True,None)
    tube(line_(x+4,top+36.6),1.6,brown,8)
    band_ = [(x+1,top+37),(x,top+39),(x,low-10),(x+1,low-6),(x+7,low-4),(x+7,low)]
    skin([line_(a,b) for a,b in band_],coat_)
    # Seal on the sill, and the sill itself out to the hull.
    skin([line_(x+7,low-1),line_(x+4,low+2),line_(x+6,low+6),line_(x+11,low+7)],ribs_,True,None)
    a, b = shape.SILL
    skin([line_(a-6,b+22),line_(a-6,b+8),line_(a-4,b+6),line_(a+4,b+6),line_(a+60,b+6)],edge_,True,None)
    skin([line_(a-6,b+21),line_(a+70,b+30)],deep_,False,V((0,1,0)))
    for z in range(int(AFT)+12,int(FORE)-6,13): # Holes of the lip.
        p = V((s*(x+10),top-5.3,z))
        start = len(verts)
        for i in range(8):
            verts.append((p.x+cos(i*tau/8)*1.8,p.y,p.z+sin(i*tau/8)*1.8))
        tile(list(range(start,start+8)),shroud,False,V((0,-1,0)))
    side = V((-s,0,0))
    for i,z in enumerate(range(int(FORE)-40,int(AFT),-118)): # Posts across the slot.
        solid([flip(s,[V((x+k,b_,z+w)) for b_,w in ((top+13,-9),(top+13,9),(top+43,9),(top+43,-9))]) for k in (-1.4,2)],coat_)
        dome(V((s*(x-1.4),top+28,z)),side,7,new_,.5,18)
    for j,(b_,step,first) in enumerate(((top+52,59,20),(top+74,59,49))): # Round heads of the band.
        for z in range(int(FORE)-first,int(AFT)+10,-step):
            dome(V((s*x,b_,z)),side,7.4 if (z//step+j)%3 else 4.6,new_ if (z+j)%4 else coat_,.46,18)
    rubbed(line_(x+3,top-4.6),.62,(2,10),(.3,1.6))
    rubbed(line_(x-.2,top+14),.3)
    rubbed(line_(x-.2,top+40),.4,(1,7),(.2,1))
    rubbed(line_(x-.2,low-10),.3,(1,7),(.2,1))
    for _ in range(50):
        z, b_ = dice.uniform(AFT+10,FORE-10), dice.uniform(top+44,low-12)
        chip(V((s*x,b_,z)),V((0,1,0)),V((0,dice.uniform(-.4,.4),1)),dice.uniform(1,9),dice.uniform(.15,.5),scratch,.5)
    # Strap that ties the rail to the ring.
    strap = [(R+26,236,shape.BOW-10),(x-2,252,FORE-20)]
    solid([flip(s,[V((R+12,206,shape.BOW-11-k)),V((R+32,206,shape.BOW-11-k)),V((x+4,268,shape.BOW-18-k)),V((x+4,312,shape.BOW-18-k)),V((x-12,312,shape.BOW-18-k))]) for k in (0,3)],new_)
    for q in ((R+22,216,shape.BOW-14.4),(x-3,296,shape.BOW-21)):
        bolt_on(*flip(s,[V(q),V((0,0,-1))]),4.2)


def rear():
    """Arch at the end of the hood with its rubber; the wall inside it belongs to the seat."""
    for s in (-1,1):
        line_ = lambda off, z: flip(s,[V((x,min(y,shape.SILL[1]+4),z)) for x,y in shape.rear_path(off)])
        z = shape.REAR
        skin([line_(0,z-40),line_(0,z+2),line_(1,z+4),line_(14,z+5),line_(16,z+3)],coat_)
        rows = [line_(16+i*1.5,z+5+2.4*abs(sin(i*tau/8))) for i in range(17)]
        skin(rows,ribs_,True,None)
        skin([line_(40,z+5),line_(44,z-4),line_(44,z-40)],brown,True,None)
        skin([line_(0,z-38),line_(44,z-38)],ribs_,False,V((0,0,-1)))
        rubbed(line_(1,z+4.4),.34)
        for p,_ in spaced(line_(8,z+4.8),44,20):
            if p.y < shape.SILL[1]-10:
                screw_on(p,V((0,0,1)),3.2)


STALL = lens('STALL','ff4a34','4a1012')
crown()
windscreen()
for side_ in (-1,1):
    bow(side_)
    rails(side_)
quarters()
rear()

build('Fishbed canopy','models/interior/fishbed_canopy.glb','Fishbed_canopy',station='seat',lit=True,ahead=shape.EYES)

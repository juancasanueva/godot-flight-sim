"""Mirage 2000 canopy: the bolted front frame of the canopy, the grey arch of the windscreen
behind it with a dark channel between them, the kidney-shaped mirror and the jack in its crown;
the white sills with their round openings, the checklist, the levers and plates of the canopy,
the lattice under its rail and the walls of the cockpit.

Run from repo root in Blender. Coordinates are those of front_kit.py: right, down and forward in
mm from the pilot's eyes. The edges of the bow were measured in the picture from the pilot's
seat; they are drawn as circles around one centre in a leaning plane, each at its own depth.
"""
from math import cos, sin, tau, atan2, radians, hypot, sqrt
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

for coat,rgb in [(frame,'7a7c7d'),(rim,'6c6e6e'),(screw,'86847c'),(panel,'34373b'),(hood,'2c2e31'),(boot,'252729'),(black,'26282a'),(alloy,'a9a8a2'),(red,'9c3018'),(yellow,'c0901c'),(white,'d8dad2')]:
    recolor(coat,rgb)
bow_ = paint('Bow enamel', '6a6a68', .08, .10, .46)
rear_ = paint('Bow enamel', '5a5955', .08, .10, .5)
arch_ = paint('Side panels', '5f605f', .08, .10, .42)
enamel = paint('Cockpit enamel', '66717d', .11, .10, .5)
strip_ = paint('Black enamel', '363b42', .09, .12, .46)
pale = paint('Knobs', 'b9bab5', .14, .05, .5)
chalk = paint('Ivory grips', 'd6d5cb', .16, .0, .45)
channel = paint('Primer', '625c52', .05, .05, .62)
seal = paint('Rubber', '2a2c2e', .05, .0, .72)
lip_ = paint('Padding', '4a4c4d', .05, .0, .7)
shroud = paint('Shroud', '0a0a0b', .02, .0, .95)
steel = paint('Nickel', '8b8980', .10, .5, .4)
worn = paint('Machined edges', 'a8a69a', .10, .4, .45)
scratch = paint('Scuffs', 'b3aa82', .08, .1, .55)
wall = paint('Unit frame', '43484e', .1, .1, .55)
lattice = paint('Anodized sill', '7b7e7f', .09, .12, .5)
zinc = paint('Phosphate', '7f8381', .1, .15, .5)
ink = paint('Engraving', 'd2d5cf', .12, .0, .6)
orange = paint('Guards', 'bb5a35', .16, .05, .42)
tube_ = paint('Worn enamel', '5d5548', .1, .3, .46)
wrap = paint('Braided sleeve', '3c3b38', .05, .0, .8)
silver = paint('Mirror', '20282c', .1, .0, .2)
dice = Random(20)
V = Vector

# --- The plane of the bow ---------------------------------------------------------------------------
T, REACH = .14, 300 # It leans forward toward the crown and lies 300 mm ahead, 400 mm below the eyes.
FULL = REACH+400*T
SLOPE = sqrt(1+T*T)
AWAY = V((0,T,1))/SLOPE # Across the plane, away from the pilot.
STEPS, FOOT = 128, 90
CENTRE = 360 # Of all rings, below the eyes: they are true circles around one point of the plane.
# Radius of every ring, and its depth behind the plane.
RINGS = {'out':(477,0),'lip':(448,1.5),'step':(441,31),'groove':(431,42),'inner':(422,56)}


def at(name, degrees, out=0, deep=0):
    """Place on a ring of the right half: `out` mm away from the middle of the bow, `deep` mm
    further from the pilot."""
    r, depth = RINGS[name]
    a = radians(degrees)
    y = CENTRE-(r+out)*cos(a)/SLOPE
    return V(((r+out)*sin(a),y,FULL-T*y))+AWAY*(depth+deep)


def edge(name, out=0, deep=0, first=0, last=FOOT, foot=None, flare=0):
    """An edge from the crown to its foot, and straight down from there to `foot`. `out` and
    `deep` may be functions of the angle."""
    f = lambda q, a: q(a) if callable(q) else q
    n = max(2,round(STEPS*(last-first)/FOOT))
    path = [at(name,first+(last-first)*i/n,f(out,first+(last-first)*i/n),f(deep,first+(last-first)*i/n)) for i in range(n+1)]
    if foot:
        p = path[-1]
        path += [V((p.x+flare*k,p.y+(foot-p.y)*k,p.z-T*(foot-p.y)*k)) for k in (.25,.5,.75,1)]
    return path


def chip(a, across, way, long, wide, color=worn, lift=.4):
    """Flake of lost paint."""
    across, way, n = across.normalized(), way.normalized(), 6
    start = len(verts)
    for i in range(n):
        p = a+way*long*cos(i*tau/n)*dice.uniform(.6,1)+across*wide*sin(i*tau/n)*dice.uniform(.5,1)
        verts.append(tuple(p-p.normalized()*lift))
    tile(list(range(start,start+n)),color,False)


def rubbed(path, share, long=(1,5), wide=(.15,.6), color=None, gap=2.8):
    """Paint worn off along an edge, more in some places than in others."""
    phase = dice.uniform(0,9)
    for p,way_ in spaced(path,gap):
        if dice.random() < share*(1+.9*sin(p.y*.047+p.x*.033+phase)):
            across = way_.cross(p.normalized())
            chip(p+across*dice.uniform(-.5,.5),across,way_,dice.uniform(*long),dice.uniform(*wide),dice.choice((worn,worn,scratch)) if color is None else color)


def hexed(p, out, r=5, tall=4.6, turn=None):
    """Hexagonal bolt head on its washer, with a chamfer around its top."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    w = out.cross(u)
    t = dice.uniform(0,tau/6) if turn is None else turn
    ring_ = lambda q, h, n: [p+out*h+(u*cos(i*tau/n+t)+w*sin(i*tau/n+t))*q for i in range(n)]
    solid([ring_(r*1.26,-1,20),ring_(r*1.26,.8,20)],steel,False)
    solid([ring_(r,.7,6),ring_(r,.8+tall*.8,6),ring_(r*.84,.8+tall,6)],steel,False)


def slotted(x, y, z, r=3, color=None):
    """Raised screw with a slot."""
    lathe(x,y,[(.05,z-1.5),(r*.7,z-1.4),(r*.96,z-.8),(r*1.04,z)],steel if color is None else color,18)
    box(x,y,z-1.7,r*1.7,r*.3,.4,shroud,angle=x*7+y*13)


def screw_on(p, out, r=2.8, color=None):
    up = V((0,0,1)) if abs(out.normalized().z) < .8 else V((0,1,0))
    with seated(p,up,-out):
        slotted(0,0,0,r,color)


def round_(p, axis, path, color, n=32):
    """Turned part: radii at distances along its axis, from the near end away."""
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    solid([[p+axis*h+(u*cos(i*tau/n)+w*sin(i*tau/n))*max(r,.05) for i in range(n)] for r,h in path],color,True)


# --- The bow --------------------------------------------------------------------------------------------
def bend(s, path, deep, out=0):
    """The end of the frame of the canopy: from the foot of an edge through the corner into the
    rail that runs aft. What lay behind the plane of the bow comes to lie under the rail."""
    p = path[-1]
    out_ = []
    for i in range(1,13):
        t = i/12
        a = (1-cos(t*radians(180)))/2*radians(90-8)+radians(8) # From the lean of the bow to level.
        out_.append((t,a))
    points, y, z = [], p.y, p.z
    for t,a in out_:
        length = 7.6
        y += cos(a)*length
        z -= sin(a)*length
        points.append((y,z,a))
    end = points[-1]
    points += [(end[0],q,radians(90)) for q in (150,0,-150,-300,-446)]
    return points


def framework(s):
    """Frame of the canopy: the bolted flange, its rolled outer edge, the lip and the channel, then
    the rails along both sides."""
    # Every row: ring, mm outward, mm deep.
    rows = {'roll':('out',3,2),'face':('out',1,0),'mid':('lip',10,-1.2),
        'near':('lip',2.4,-.8),'edge':('lip',0,.8),'under':('lip',1.4,3.4),'wall':('lip',2.2,10),'deep':('lip',5,33)}
    lines = {}
    # The path of the lip's foot leads the bend; all others keep their distance from it.
    base = edge('lip',0,0)
    foot = base[-1]
    path = [V((foot.x,foot.y+d,foot.z-T*d)) for d in (0,7,14)]
    points = bend(s,path,0)
    for name,(e,out,deep) in rows.items():
        line_ = edge(e,out,deep)
        p = line_[-1]
        # Its place in the frame of the path: outward, and behind.
        rel = p-foot
        dx, dd = rel.x, rel.dot(AWAY)
        for q in path[1:]:
            line_.append(q+V((dx,0,0))+AWAY*dd)
        for y,z,a in points:
            line_.append(V((foot.x+dx,y,z))+V((0,sin(a),cos(a)))*dd)
        lines[name] = flip(s,line_)
    skin([lines['face'],[p.lerp(q,.5)-p.normalized()*1 for p,q in zip(lines['face'],lines['mid'])],lines['mid'],lines['near']],bow_)
    skin([lines['near'],lines['edge'],lines['under']],bow_)
    for a,b,color in ((0,STEPS+1,channel),(STEPS,None,wall)):
        skin([lines[name][a:b] for name in ('under','wall','deep')],color)
    # The rolled outer edge with its seal against the glass.
    tube(lines['roll'],5,arch_,12)
    skin([[p+p.normalized()*3+V((p.x*.004,0,0)) for p in lines['roll']],[p+p.normalized()*46+V((p.x*.012,0,0)) for p in lines['roll']]],seal,True,None)
    rubbed(lines['near'],.42)
    rubbed([p-p.normalized()*5 for p in lines['roll']],.12,(2,8),(.2,.6),scratch,5)
    # Long scratches where tools slipped off the bolts.
    for _ in range(46):
        i = dice.randint(4,STEPS+4)
        a, b = lines['mid'][i],lines['face'][i]
        p = a.lerp(b,dice.uniform(-.2,.9))
        along = (lines['mid'][i+1]-lines['mid'][i]).normalized()
        across = (b-a).normalized()
        w = (along*dice.uniform(-1,1)+across*dice.uniform(-.7,.7)).normalized()
        chip(p,w.cross(p.normalized()),w,dice.uniform(2,12),dice.uniform(.12,.4),scratch,1.4)
    # Bolts: on the right they stand closer than on the left.
    face_ = lambda i, k: lines['mid'][i].lerp(lines['face'][i],k)
    angles = [12.6+i*11.9 for i in range(7)] if s < 0 else [14.6+i*6.5 for i in range(12)]
    for a in angles:
        i = round(a*STEPS/FOOT)
        p = face_(i,.42)
        hexed(p-AWAY*1,-AWAY,5.2,4.8)
    rail = lines['mid'][-6:] # Along the rail they stand on both faces.
    for z in range(190,-430,-70):
        k = (rail[0].z-z)/(rail[0].z-rail[-1].z)
        x = rail[0].x+s*10
        hexed(V((x,rail[0].y-1.4,z)),V((0,-1,0)),5,4.4)
        hexed(V((s*(abs(lines['wall'][-1].x)-1.4),rail[0].y+18,z-34)),V((-s,0,0)),4.6,4)
    # Small domed screws inside the channel.
    for i in range(16):
        a = 7+i*5.2
        j = round(a*STEPS/FOOT)
        p = lines['wall'][j].lerp(lines['deep'][j],.5)
        dome(p,V((-p.x,-(p.y-352),0)),2.6,steel,.7,12)
    # Skin outside, and the closed bottom of the rail.
    tail = [lines[n][-5:] for n in ('wall','deep')]
    skin([tail[1],[p+V((s*70,3,0)) for p in tail[1]]],seal,False,V((0,1,0)))
    skin([[p+p.normalized()*46+V((p.x*.012,0,0)) for p in lines['roll'][-5:]],[V((s*560,480,p.z)) for p in lines['roll'][-5:]]],seal,False,V((s,-1,0)))
    return lines


def windscreen(s, frame_):
    """Arch of the windscreen: two flat bands with a groove between them."""
    e = {n:flip(s,edge(n,foot=478)) for n in ('step','groove','inner')}
    on = lambda a, b, k, lift: [p.lerp(q,k)-p.normalized()*lift for p,q in zip(e[a],e[b])]
    skin([[p+p.normalized()*0+V((s*10,0,0)) for p in on('step','groove',0,-9)],on('step','groove',0,-1.6),on('step','groove',.03,0)],arch_)
    skin([on('step','groove',.03,0),on('step','groove',.5,.7),on('step','groove',.95,0)],arch_)
    # The groove is a step deep, and its floor runs on under the second band.
    skin([on('step','groove',.95,0),on('step','groove',.97,-4),on('groove','inner',.08,-4)],shroud,False)
    skin([on('groove','inner',.045,.3),on('groove','inner',.07,0)],arch_)
    skin([on('groove','inner',.07,0),on('groove','inner',.5,.6),on('groove','inner',.94,0),on('groove','inner',1,-1.4)],arch_)
    # Its thickness toward the glass, seen at a flat angle.
    away = lambda i, out: V((s*out*sin(radians(min(90,i*FOOT/STEPS))),-out*cos(radians(min(90,i*FOOT/STEPS))),0))
    rim_ = on('groove','inner',1.01,-2)
    rows = [rim_]+[[p+p.normalized()*d+away(i,o) for i,p in enumerate(rim_)] for d,o in ((9,1),(24,3),(32,50))]
    skin(rows[:2],arch_)
    skin(rows[1:],seal,True,None)
    # Floor of the channel, up to the frame of the canopy, and what closes the corner below.
    n = STEPS+1
    skin([[p+p.normalized()*3+away(i,3) for i,p in enumerate(e['step'][:n])],[p+p.normalized()*7+away(i,16) for i,p in enumerate(e['step'][:n])],[p+p.normalized()*3+away(i,2) for i,p in enumerate(frame_['deep'][:n])]],channel)
    leg = frame_['deep'][n-4:-5]
    straight = e['step'][n-4:]
    pick = lambda pts, k: pts[min(int(k*(len(pts)-1)),len(pts)-2)].lerp(pts[min(int(k*(len(pts)-1)),len(pts)-2)+1],k*(len(pts)-1)-min(int(k*(len(pts)-1)),len(pts)-2))
    skin([[pick(straight,i/16)+V((s*(4+9*u),0,4-6*u)) for i in range(17)] for u in (0,1)]+[[pick(leg,i/16)+V((s*(8 if u else 1),2,0)) for i in range(17)] for u in (1,)],channel)
    rubbed(on('step','groove',.06,.3),.4,(1,5),(.1,.4))
    rubbed(on('groove','inner',.09,.2),.25)
    rubbed(on('groove','inner',.88,.8),.2,(1,4),(.1,.35))
    for _ in range(40):
        i = dice.randint(8,STEPS)
        a, b = e['step'][i],e['inner'][i]
        p = a.lerp(b,dice.uniform(.05,.95))
        along = (e['step'][i+1]-a).normalized()
        w = (along*dice.uniform(-1,1)+(b-a).normalized()*dice.uniform(-.8,.8)).normalized()
        chip(p,w.cross(p.normalized()),w,dice.uniform(2,11),dice.uniform(.12,.4),scratch,1.6)
    # Joints of its sheets: a seam across both bands.
    for a in (56,79):
        i = round(a*STEPS/FOOT)
        line_ = [on('step','groove',k,.9)[i] for k in (.04,.5,.94)]+[on('groove','inner',k,.8)[i] for k in (.1,.5,.96)]
        for p,q in zip(line_,line_[1:]):
            tube([p,q],.4,lattice if a > 60 else bow_,6)
    return e


def crown(lines):
    """Kidney mirror on its two arms, the jack of the canopy and the plate that holds it."""
    half = [(0,121),(70,125),(150,133),(210,150),(262,167),(294,178),(315,181),(338,172),(352,150),(357,122),(355,92),(342,60),(312,37),(262,14),(210,-8),(140,-24),(70,-31)]
    near = 326
    c, sn = cos(.2895), sin(.2895)
    def ray_(u, v):
        a, b = u/922,(v-540)/922
        k = 1/(c-sn*b)
        return V((a*k,(sn+c*b)*k,1))
    outline = [ray_(-u,v)*near for u,v in half[:0:-1]]+[ray_(0,half[0][1])*near]+[ray_(u,v)*near for u,v in half[1:]]+[ray_(0,-32)*near]
    ring_, middle, n_ = flat([p for p in rounded([tuple(p) for p in outline],4)])
    whole = ring_+ring_[:1]
    grown = lambda d, h: [p+(p-middle).normalized()*d+n_*h for p in whole]
    skin([grown(-.4,1.5),grown(.5,2.4),grown(1.6,2.3)],worn,True,None)
    skin([grown(1.6,2.3),grown(2.4,.8),grown(2.4,-5),grown(-3,-11),grown(-16,-14)],strip_,True,None)
    start = len(verts)
    verts.extend(tuple(p) for p in grown(-16,-14)[:-1])
    tile(list(range(start,len(verts))),strip_,False,-n_)
    looking_glass('CROWN',ring_,middle,n_,silver)
    for x in (-70,70):
        a = V((x,middle.y-6,middle.z+10))
        b = V((x*1.05,at('groove',8).y-2,at('groove',8).z))
        rod(a,b,6,strip_,18)
        button(b-(b-a).normalized()*9,9,3,strip_,-(b-a).normalized(),20)
    # Plate that hangs from the arch on the right, with its bolts and a strap.
    deep = lambda u, v, z: ray_(u-960,v)*z
    out = [(1105,60),(1112,120),(1135,143),(1145,172),(1156,181),(1215,203),(1268,228),(1300,231),(1326,226),(1352,214),(1330,150),(1290,90),(1200,50)]
    front = [deep(u,v,372) for u,v in out]
    solid([front,[p+V((0,0,7)) for p in front]],arch_)
    tube(front+front[:1],.8,worn,6)
    solid([[deep(u,v,z) for u,v in ((1268,228),(1283,235),(1322,186),(1308,150),(1296,150),(1300,184))] for z in (366,372)],arch_)
    for u,v in ((1228,195),(1290,197),(1283,222)):
        hexed(deep(u,v,366),V((0,-.1,-1)),5.4,4.8)
    # Cover of the channel beside it.
    rows = []
    for k in (0,.12,.5,.88,1):
        rows.append([lines['under'][i].lerp(EDGE_STEP[i],k)-lines['under'][i].normalized()*(1.4+2*sin(k*3.1416)) for i in range(round(23*STEPS/FOOT),round(31*STEPS/FOOT)+1)])
    skin(rows,arch_)
    for r in (rows[0],rows[-1],[q[0] for q in rows],[q[-1] for q in rows]):
        tube(r,.6,worn,6)
    # The jack: a black cylinder with two clamps and a striped collar.
    p, q = deep(1336,152,344), deep(1628,296,318)
    way_ = (q-p).normalized()
    long = (q-p).length
    along = lambda d: p+way_*d
    rod(along(0),along(long*.82),6.4,strip_,28)
    rod(along(long*.8),along(long*1.02),5.2,strip_,24)
    rod(along(long*.30),along(long*.72),7.3,strip_,28)
    for d in (.115,.19,.745):
        rod(along(long*d-1.6),along(long*d+1.6),8.4,strip_,28)
        rod(along(long*d-.5),along(long*d+.5),8.7,worn,28)
    for i in range(7): # Collar, wound in black and yellow.
        a, b = along(long*.205+i*2.6),along(long*.205+(i+1)*2.6)
        rod(a,b,8,yellow if i%2 else shroud,28)
    button(p,7.4,5,strip_,-way_,24)
    tube([p+way_*2,p+way_*2+V((-5,-3,14)),p+V((-9,-4,34))],8,strip_,16)
    # Fork at its lower end, in a bracket on the channel.
    j = along(long*1.04)
    solid([[j+V((x,y,z)) for x,y in ((-8,-9),(7,-12),(13,-2),(12,10),(2,13),(-7,8))] for z in (-7,7)],strip_)
    rod(j+V((2,0,-11)),j+V((2,0,11)),4.6,steel,18)
    hook = [deep(u,v,322) for u,v in ((1636,246),(1660,248),(1668,266),(1690,290),(1694,308),(1682,322),(1684,340),(1668,346),(1662,330),(1672,300),(1650,280),(1636,262))]
    solid([hook,[a+V((0,0,4)) for a in hook]],arch_)
    hexed(deep(1652,262,321),V((0,-.1,-1)),4.6,4)
    button(deep(1677,338,320),4,3,steel,V((0,-.1,-1)),16)
    # Its hose, tucked into the channel.
    tube(smooth([p+V((-6,-3,30)),deep(1240,60,372),deep(1100,20,380),deep(960,8,384)],6),4,wrap,12)


def handle(lines):
    """Grip on the left foot of the frame, on two drop-shaped plates, and the cast cover above."""
    x = -448
    top, low = V((x,236,322)), V((x,432,294))
    path = [top,top+V((18,0,-1)),top+V((30,3,-1)),top+V((38,14,-2)),low+V((38,-16,2)),low+V((30,-3,1)),low+V((18,0,1)),low]
    tube(smooth(path,5),11.5,tube_,20)
    for _ in range(60): # Bare metal where hands hold it.
        t = dice.uniform(.1,.9)
        p = (top+V((38,14,-2))).lerp(low+V((38,-16,2)),t)
        a = dice.uniform(-1.4,1.4)
        n_ = V((cos(a),0,-sin(a+.9))).normalized()
        chip(p+n_*11.4,V((0,1,0)).cross(n_),V((0,1,-.1)),dice.uniform(1,7),dice.uniform(.2,1.1),scratch,.3)
    for c,sign in ((top,1),(low,-1)):
        drop = [(cos(i*tau/16)*15,sin(i*tau/16)*15) for i in range(9)]+[(-9,-46*1),(0,-54),(9,-46)]
        solid([[c+V((d,-v*sign,u)) for u,v in drop] for d in (1,5)],steel)
        for v,r in ((-44,6),(0,0)):
            if r:
                hexed(c+V((5,-v*sign,0)),V((1,0,0)),5.4,4.4)
    # Cover on the flange, with four bolts.
    i0, i1 = round(57*STEPS/FOOT),round(71*STEPS/FOOT)
    rows = [[lines[n][i]-lines[n][i].normalized()*d+V((o,0,0)) for i in range(i0,i1+1,2)] for n,d,o in (('roll',2,-9),('roll',13,-7),('face',14,0),('mid',14,2),('near',13,3),('near',3,5),('wall',0,8))]
    skin(rows,zinc)
    for k in (0,-1):
        ends = [r[k] for r in rows]
        skin([ends,[p+p.normalized()*14 for p in ends]],zinc,False,V((0,-1 if k == 0 else 1,0)))
        tube(ends[1:-1],.7,worn,6)
    for j in (2,4):
        rubbed(rows[j],.5)
    for r in (2,-3):
        p = rows[4][r].lerp(rows[5][r],.6)
        hexed(p+V((1,0,0)),V((1,.1,-.4)),4.8,4)
    for r in (3,-4):
        hexed(rows[2][r].lerp(rows[3][r],.5),-AWAY,5,4.4)


# --- The sills -----------------------------------------------------------------------------------------------
STATIONS = (650,600,549,514,479,450,424,400,378)
edge_x = lambda z: 359+(549-z)*.343 if z > 479 else 383+(479-z)*.255 if z > 424 else 397+(424-z)*.15 # Rubber, 455 below.
top_x = lambda z: 356+(545-z)*.27
low_x = lambda z: 347+(549-z)*.242
rail_x = lambda z: 302+(579-z)*.154 if z > 300 else 345+(300-z)*.01
TOP, LOW = 463, 508


def sheet(s, z, k, d=0):
    """On the white sheet: `k` runs from its upper to its lower edge, `d` is toward the pilot."""
    a, b = V((top_x(z),TOP,z)), V((low_x(z),LOW,z))
    p = a.lerp(b,k)+V((-.97,-.22,0))*(d+1.6*sin(min(max(k,0),1)*3.1416))
    return V((s*p.x,p.y,p.z))


def sill(s):
    # Rubber along the windscreen, over the top edge of the sheet and out.
    rows = [[V((s*(top_x(z)-.6),TOP+1.6,z)) for z in STATIONS]]+[[V((s*(edge_x(z)+x),455+y,z)) for z in STATIONS] for x,y in ((-3.4,6),(-2,2),(1,.2),(5,0),(16,2),(26,9),(32,40),(36,100))]
    skin(rows,seal,True,V((0,-1,0)))
    # White sheet with round openings in pressed rims.
    holes = (525,452) if s > 0 else (548,486,424)
    cells = [(z-25,z+25) for z in holes]
    marks = sorted({384,650,*[q for c in cells for q in c]})
    for a,b in zip(marks,marks[1:]):
        if (a,b) in cells:
            z = (a+b)/2
            tall = 23
            square = []
            n = 36
            for i in range(n):
                q = i*tau/n
                u, v = cos(q), sin(q)
                m = max(abs(u)/25,abs(v)/tall)
                square.append((u/m,v/m))
            place = lambda u, v, d: sheet(s,z+u,.5+v/(2*tall),d)
            loop_ = [[place(u,v,0) for u,v in square+square[:1]]]
            for r,d in ((20.5,0),(18.4,-1.2),(16.8,-3.2),(14,-3.4),(13.4,-4.4),(13.2,-15)):
                loop_.append([place(cos(i*tau/n)*r,sin(i*tau/n)*r,d) for i in range(n+1)])
            skin(loop_[:6],pale)
            skin(loop_[5:],shroud)
            skin([loop_[-1],[place(0,0,-15)]*(n+1)],shroud)
            ring_ = loop_[4]
            tube([p+V((-s*.2,0,0)) for p in ring_],.45,worn,6)
        else:
            zs = [a+(b-a)*i/4 for i in range(5)]
            skin([[sheet(s,z,k) for z in zs] for k in (0,.25,.5,.75,1)],pale)
    span_ = [384+i*(650-384)/24 for i in range(25)]
    tube([sheet(s,z,0,.4) for z in span_],1.1,worn,8)
    tube([sheet(s,z,.52,-.2) for z in span_ if min(abs(z-h) for h in holes) > 22 or z < 384],.4,lattice,6)
    rubbed([sheet(s,z,.02,.8) for z in span_],.5,(2,9),(.3,1),scratch)
    for _ in range(30):
        z, k = dice.uniform(392,640),dice.uniform(.05,.95)
        chip(sheet(s,z,k,.6),V((0,1,0)),V((s*-.2,dice.uniform(-.5,.5),1)),dice.uniform(1,7),dice.uniform(.15,.7),dice.choice((lattice,worn,arch_)),.2)
    # Slanted end of the sheet, folded over.
    tip = [sheet(s,384,k) for k in (0,.25,.5,.75,1)]
    aft = [V((s*x,y,z)) for x,y,z in ((401,463,372),(400,473,362),(398,484,352),(395,495,343),(392,506,336))]
    skin([tip,aft],pale)
    tube(aft,.9,worn,6)
    # Thick rubber fairing from there to the foot of the windscreen arch.
    crest = [(402,455,382),(408,454.6,362),(416,453.6,346),(427,452,335),(440,450,327),(456,447,322)]
    root = [(392,508,350),(393,506,336),(399,496,322),(410,484,310),(426,474,302),(452,466,296)]
    a, b = [smooth([V((s*x,y,z)) for x,y,z in pts],4) for pts in (crest,root)]
    middle = V((s*300,380,250))
    fold = []
    for k,d in ((0,-6),(.03,-1),(.10,4),(.3,8),(.55,9),(.8,6),(1,0)):
        fold.append([p.lerp(q,k)+(middle-p.lerp(q,k)).normalized()*d for p,q in zip(a,b)])
    skin(fold,lip_)
    # Dark closure below it, to the front of the ledge.
    skin([[p+V((s*3,-3,0)) for p in b],[V((p.x+s*3,514,p.z)) for p in b]],channel)
    skin([[V((s*x,y,309)) for x in (394,430,472)] for y in (455,514)],channel,True,V((0,0,1)))
    skin([[p+V((s*26,8,4)) for p in a],[p+V((s*8,0,2)) for p in a],fold[0]],seal,True,V((0,-1,0)))
    # Rail: the dark flat strip inside the sheet and its inner side.
    zs = (650,579,500,420,395,390,340,300,200,50,-120,-290,-452)
    outer = lambda z: low_x(z)+1 if z > 392 else 406
    strip_rows = [[V((s*(outer(z)-1.5),LOW-(1.5 if z > 392 else -.5),z)) for z in zs],[V((s*(outer(z)-7),LOW,z)) for z in zs],[V((s*(rail_x(z)+5),500.4,z)) for z in zs],[V((s*(rail_x(z)+1.4),501.4,z)) for z in zs],[V((s*rail_x(z),505,z)) for z in zs]]
    skin(strip_rows,strip_)
    side = [[V((s*(rail_x(z)+x),y,z)) for z in zs] for x,y in ((0,505),(0,536),(1.6,540))]
    skin(side,enamel)
    skin([side[-1],[V((s*408,541,z)) for z in zs]],enamel,False,V((0,1,0)))
    for r in (strip_rows[-2],side[1]):
        rubbed([p+V((-s*.4,-.3,0)) for p in r[1:]],.42,(2,9),(.2,.8),None,5)
    for z in range(560,-440,-62): # Screws of the strip and of its side.
        with seated(V((s*(rail_x(z)+13),500.9,z)),(1,0,0),(0,1,0)):
            slotted(0,0,0,2.8)
        screw_on(V((s*(rail_x(z)),521,z-20)),V((-s,0,0)),2.8)


def lattice_(s):
    """Milled ledge under the canopy's rail: pockets between ribs, open toward the pilot's head."""
    near, far, top, low = 399, 470, 457, 503
    zs = [300,232,164,96,28,-40,-108,-176,-244,-312,-380,-444]
    bar = lambda x0, x1, y0, y1, z0, z1, color: solid([[V((s*x,y,z)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))] for z in (z0,z1)],color)
    bar(near,near+4.4,top,low+3,304,-448,lattice)
    bar(near-3,near+8,top-1,top+3.4,304,-448,lattice)
    bar(far-8,far,top-1,top+4,304,-448,lattice)
    # Floor and back of the pockets, darker with depth and dirt.
    skin([[V((s*x,y,z)) for z in (330,200,0,-220,-448)] for x,y in ((near+3,low),(far-14,low-3),(far-3,low-14),(far-2,top+2))],wall)
    skin([[V((s*x,y,z)) for z in (330,0,-448)] for x,y in ((near+1,low+7),(far+6,low+7),(far+6,top-2))],seal,False,V((s*.5,.8,0)))
    for i,z in enumerate(zs):
        bar(near+3,far-2,top+.6,low+1,z-2,z+2,lattice)
        if i < len(zs)-1: # Slanted ribs make triangles of them.
            a, b = (z,zs[i+1]) if i%2 == 0 else (zs[i+1],z)
            p, q = V((s*(near+4),0,a)), V((s*(far-6),0,b))
            w = (q-p).cross(V((0,1,0))).normalized()*2
            solid([[c+e+V((0,y,0)) for e,y in ((-w,top+1+i%2*.5),(w,top+1+i%2*.5),(w,low+1),(-w,low+1))] for c in (p,q)],lattice)
            for c in (p,q) if i%2 == 0 else (): # Two ribs share a post.
                rod(c+V((0,top+.4,0)),c+V((0,low+1,0)),4.6,lattice,16)
    rubbed([V((s*(near-3.2),top-.8,z)) for z in range(300,-446,-20)],.6,(2,10),(.2,.9),scratch)
    rubbed([V((s*(near+8),top-1.2,z)) for z in range(300,-446,-20)],.3,(2,8),(.2,.6),scratch)
    for z in zs[:-1]:
        screw_on(V((s*(near-.2),(top+low)/2,z-20)),V((-s,0,0)),2.6)
    # Strut from the end of the white sheet up to the ledge.
    p, q = V((s*381,501,352)), V((s*404,461,298))
    w = (q-p).normalized().cross(V((s,0,0))).normalized()
    solid([[c+w*a+V((s*b,0,0)) for a,b in ((-5,-3),(5,-3),(5,14),(-5,14))] for c in (p,q)],lattice)
    tube([p+w*5+V((-s*3,0,0)),q+w*5+V((-s*3,0,0))],.6,worn,6)


def walls(s):
    """Quilted lining under the rail, down to the consoles."""
    zs = [600,560,500,440,380,320,260,200,140,80,20,-40,-100,-160,-220,-280,-340,-400,-452]
    ys = [538,560,600,640,680,730]
    grid = [[V((s*(412-(1.2 if (i+j)%2 else 0)),y,z)) for j,z in enumerate(zs)] for i,y in enumerate(ys)]
    skin(grid,wall)
    for z in zs[1:-1]:
        tube([V((s*411.4,y,z)) for y in (542,600,660,726)],1.1,strip_,6)
    for y in ys[1:-1]:
        for z in range(585,-440,-15):
            dome(V((s*411.6,y,z)),V((-s,0,0)),1.5,lattice,.6,8)
    skin([[V((s*430,y,z)) for z in (604,300,0,-456)] for y in (512,740)],seal,False,V((s,0,0)))
    skin([[V((s*x,512,z)) for z in (604,300,0,-456)] for x in (400,430)],seal,False,V((0,-1,0)))


# --- What stands on the sills --------------------------------------------------------------------------------------
def checklist():
    """Black plate of the relight in flight on the left sheet, with the chart of its envelope."""
    a, b = sheet(-1,352,.02,12), sheet(-1,480,.02,12)
    way_ = (b-a).normalized()
    p = a.lerp(b,.5)+(sheet(-1,416,1.06,12)-sheet(-1,416,.02,12))*.5
    into = way_.cross(sheet(-1,416,1.06,12)-sheet(-1,416,.02,12))
    with seated(p,way_,into if into.x < 0 else -into):
        w, h = 65, 24.5
        out = [(-w+4,-h),(-34,-h),(-31,-h-5),(-12,-h-5),(-9,-h),(18,-h),(21,-h-5),(36,-h-5),(39,-h),(w-5,-h),(w,-h+5),(w,h-6),(w-6,h),(-w+6,h),(-w,h-6),(-w,-h+5)]
        casting(out,0,2,shroud,.5)
        border([(x*.985,y*.97) for x,y in out],-.15,worn,.35)
        label(-31,-19.4,-.2,'RALLUMAGE EN VOL',5,ink)
        label(-46,-12.2,-.2,'N > 13 %',4.4,ink)
        label(-14,-12.2,-.2,'Tt7 < 950°',4.4,ink)
        line(-63,-8.6,7,-8.6,-.2,ink,.45)
        line(-29,-8.6,-29,22,-.2,ink,.45)
        line(8,-23,8,22,-.2,ink,.45)
        label(-46,-5.2,-.2,'AVANT',3.6,ink)
        label(-10.5,-5.2,-.2,'MANETTE : STOP',3.5,ink)
        for i,(u,v) in enumerate([('NORMAL','RALLUMAGE VOL'),('PANNE CALC','MANETTE : RALENTI'),('SEC. CARB.','SEC. CARB. : MARCHE')]):
            label(-46,.8+i*5.4,-.2,u,3.5,ink)
            label(-10.5,.8+i*5.4,-.2,v,3.3,ink)
        line(-63,14.4,7,14.4,-.2,ink,.45)
        label(-46,18.2,-.2,'APRES',3.6,ink)
        label(-10.5,18.2,-.2,'RALLUMAGE VOL : COUPE',3,ink)
        # Chart: altitude over speed, with the three limits.
        label(24,-20,-.2,'NORMAL',3,ink); label(26,-15.6,-.2,'PANNE CALC',3,ink)
        line(40,-15.6,52,-15.6,-.2,ink,.5)
        line(18,18,18,-11,-.2,ink,.45); line(18,18,61,18,-.2,ink,.45)
        for y,t in ((-9,'30000'),(4.5,'10000')):
            label(12.8,y,-.2,t,2.6,ink)
        lines_ = [[(24,17),(27,2),(32,-8),(44,-11),(52,-2),(56,17)],[(30,17),(33,4),(38,-5),(45,-6),(50,2),(52,17)]]
        for pts,step in zip(lines_,(1,2)):
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                n = max(2,round(hypot(x1-x0,y1-y0)/2.4))
                for i in range(n):
                    if step == 1 or i%2 == 0:
                        k0, k1 = i/n,(i+.62)/n
                        line(x0+(x1-x0)*k0,y0+(y1-y0)*k0,x0+(x1-x0)*k1,y0+(y1-y0)*k1,-.2,ink,.6)
        for x,t in ((26,'200'),(39,'350'),(54,'500')):
            label(x,20.8,-.2,t,2.6,ink)
        label(47,-20,-.2,'Mi 0,9',2.8,ink)
        for x,y in ((-61,-20.6),(61,-20),(61,19),(-60,20.6)):
            slotted(x,y,0,1.9)
    for z,k in ((358,.2),(474,.2),(358,.85),(474,.85)):
        rod(sheet(-1,z,k,0),sheet(-1,z,k,10.2),4,steel,14)


def fan(s, words_, arrows):
    """Plate of a lever: part of a disc, black, with a cast rim."""
    r = 58
    p = V((s*329,524,258))
    with seated(p,(-s*0,0,1) if s < 0 else (0,0,-1),(s*.907,.42,0)):
        a0, a1 = -166,-22
        ring_ = [(r*cos(radians(a0+(a1-a0)*i/30)),r*sin(radians(a0+(a1-a0)*i/30))) for i in range(31)]
        out = ring_+[(r*.86,-6),(r*.8,14),(-r*.8,14),(-r*.95,-2)]
        casting(out,0,7,arch_,1.6)
        inner = [(x*.87,y*.87) for x,y in ring_]+[(r*.74,-5),(r*.68,8),(-r*.68,8),(-r*.8,-3)]
        casting(inner,-.9,2,shroud,.3)
        border(inner,-1.1,ink,.5)
        for i,(word,size,radius_) in enumerate(words_):
            # Letters follow the arc.
            step = size*.78/radius_
            for j,letter in enumerate(word):
                a = -tau/4+(j-(len(word)-1)/2)*step
                if letter != ' ':
                    label(radius_*cos(a),radius_*sin(a),-1.1,letter,size,ink,a+tau/4)
        for radius_,b0,b1,w in arrows:
            pts = [(radius_*cos(radians(b0+(b1-b0)*i/16)),radius_*sin(radians(b0+(b1-b0)*i/16))) for i in range(17)]
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                line(x0,y0,x1,y1,-1.1,ink,.6)
            (x0,y0),(x1,y1) = pts[-2:]
            d = V((x1-x0,y1-y0)).normalized()
            for q in (2.4,-2.4):
                line(x1,y1,x1-d.x*4-d.y*q,y1-d.y*4+d.x*q,-1.1,ink,.7)
        for x,y in ((-r*.9,-14),(r*.84,-22)):
            slotted(x,y,0,2.4)
        slotted(0,-6,-1,6,steel)


def left_side():
    checklist()
    fan(-1,[('SORTIE',5.6,48),('LARG. PARA',5,38),('CROSSE/PARACHUTE',3.9,28)],[(43.6,-112,-68,0),(33.4,-68,-114,0)])
    # White roller of the brake parachute on its bracket.
    p = V((-356,482,306))
    axis = V((.94,.24,-.24)).normalized()
    round_(p,axis,[(9,-4),(12.4,-2),(13.2,0),(13.2,33),(12.6,36),(11,37.4),(8.4,37.6),(8,34),(.05,34)],chalk,40)
    round_(p,axis,[(5.4,33.6),(5.4,38),(4.6,39),(.05,39.2)],steel,6)
    solid([[V((-358+d,y,z)) for y,z in ((468,296),(468,318),(504,326),(504,288))] for d in (0,4)],strip_)
    solid([[V((x,y,z)) for x,z in ((-366,286),(-346,286),(-346,328),(-366,328))] for y in (498.6,503)],strip_)
    # Striped tab that frees the canopy glass, in its black holder on the strip.
    q = V((-326,508,398))
    with seated(q,(.10,0,1),(-.80,.60,0)):
        out = [(15*cos(i*tau/28),(21 if sin(i*tau/28) < 0 else 17)*sin(i*tau/28)) for i in range(28)]
        casting([(x*1.14,y*1.1) for x,y in out],2,3,strip_,1)
        casting(out,-1,3,yellow,1)
        for y in (-13.5,-4.5,4.5,12.5): # Black bars across it.
            w = 14.6*sqrt(max(0,1-(y/(21 if y < 0 else 17))**2))
            box(0,y,-1.35,w*2-1.4,4.4,.3,shroud,angle=0)
    solid([[V((x,y,z)) for x,z in ((-348,404),(-322,412),(-316,440),(-330,452),(-344,446))] for y in (492,502)],strip_,False)
    with seated(V((-330,499.6,472)),(.154,0,1),(0,1,0)):
        casting(ringed(0,0,76,13,1.2,3),0,1.4,shroud,.3)
        border(ringed(0,0,73.6,10.6,1,3),-.15,ink,.35)
        label(0,0,-.2,'FRAGIL. VERRIERE',5.6,ink)
    # Pipe and cable that run back along the rail.
    tube(smooth([V((-352,505,280)),V((-366,498,262)),V((-380,500,200)),V((-384,500,0)),V((-384,500,-440))],5),4.4,wrap,12)


def right_side():
    fan(1,[('OUVERTURE',5.2,48),('VERROUILLAGE',4.6,38),('VERRIERE',4.8,28)],[(43.6,-70,-112,0),(33.4,-112,-66,0)])
    # Lever of the canopy: a bent black arm with a flat orange grip.
    path = [V((364,496,300)),V((370,492,322)),V((366,486,350)),V((360,470,366))]
    for a,b,w0,w1 in zip(path,path[1:],(12,12,11),(12,11,10)):
        d = (b-a).normalized()
        n_ = V((-.86,-.5,0))
        u = d.cross(n_).normalized()
        n_ = u.cross(d)
        solid([[c+u*w+n_*h for w,h in ((-k,-4),(k,-4),(k,3),(k*.7,5),(-k*.7,5),(-k,3))] for c,k in ((a-d*3,w0),(b+d*3,w1))],strip_)
    hexed(path[-1]+V((-5,-3,-4)),V((-.86,-.5,0)),4.6,3)
    hexed(path[0]+V((-5,-3,0)),V((-.86,-.5,0)),7,4)
    a, b = V((360,468,366)), V((358,436,398))
    d = (b-a).normalized()
    n_ = V((-.80,-.42,-.42)).normalized()
    u = d.cross(n_).normalized()
    n_ = u.cross(d)
    rings = []
    for k,w,h in ((0,10.4,6),(.05,11.6,7.4),(.5,14.2,8.4),(.92,17,8.8),(1,16,7.4)):
        c = a.lerp(b,k)
        rings.append([c+u*x+n_*y for x,y in ((-w,-h*.6),(-w*.86,-h),(w*.86,-h),(w,-h*.6),(w,h*.5),(w*.84,h),(-w*.84,h),(-w,h*.5))])
    solid(rings,orange)
    for r0 in (rings[-1],[q[5] for q in rings],[q[6] for q in rings]):
        for p,q in zip(r0,r0[1:]):
            if dice.random() < .8:
                m = p.lerp(q,dice.uniform(.2,.8))
                chip(m,u,q-p,dice.uniform(1,5),dice.uniform(.3,1.2),scratch,.5)
    # Rod that punches the dinghy: thin steel, then three black swells with bright bands.
    a, b = V((312,505,512)), V((331,491,288))
    axis = (b-a).normalized()
    long = (b-a).length
    round_(a,axis,[(2,-3),(4,0),(4,long*.47),(4.6,long*.47)],steel,20)
    swell = [(4.6,0),(8.6,1),(10.4,4),(10.8,22),(8.4,30),(7.8,34),(7.8,38),(10.4,44),(10.8,56),(8.2,63),(7.8,66),(7.8,70),(9.6,76),(11.2,86),(11.6,112),(10.8,115),(8,115.6),(8,112),(.05,112)]
    k = long*.53/116
    round_(a+axis*long*.47,axis,[(r,h*k) for r,h in swell],strip_,32)
    for h in (32,65):
        round_(a+axis*long*.47,axis,[(8.4,(h+1)*k),(8.6,(h+1.4)*k),(8.6,(h+4.6)*k),(8.4,(h+5)*k)],worn,32)
    round_(b,axis,[(8,-2),(8,-.6),(5,-.4),(4,-3),(.05,-3)],worn,28)
    for t in (.06,.40,.66,.87): # Clips to the rail.
        c = a.lerp(b,t)
        q = V((rail_x(c.z)+13,501,c.z))
        solid([[V((x,y,c.z+d)) for x,y in ((c.x-1,c.y-3),(c.x+3,c.y-6),(q.x+6,q.y-2.6),(q.x+6,q.y),(c.x+3,c.y))] for d in (-3,3)],steel)


def rear():
    """Rear ring of the canopy. The wall inside it belongs to the seat."""
    n = 75
    def hoop(r, z, x=1.0):
        return [V((x*r*sin(radians(-94+188*i/n)),372-(r+16)*cos(radians(-94+188*i/n)),z)) for i in range(n+1)]
    skin([hoop(500,-462),hoop(496,-448),hoop(470,-446),hoop(452,-450),hoop(446,-462)],rear_)
    skin([hoop(446,-462),hoop(452,-488.5)],channel)
    skin([hoop(500,-462),hoop(503,-490)],seal,True,V((0,-1,0)))
    skin([hoop(500,-488.5),hoop(448,-488.5)],seal,False,V((0,0,-1)))
    face_ = hoop(480,-447)
    for i in range(5,n-4,5):
        hexed(face_[i],V((0,0,1)),6.6,5.6)
    # Corner plates where the ring meets the rails.
    for s in (-1,1):
        solid([[V((s*x,y,z)) for x,y in ((430,350),(462,350),(470,470),(436,470),(400,390),(400,352))] for z in (-448,-480)],rear_)
        for x,y in ((446,370),(450,440),(415,362)):
            hexed(V((s*x,y,-448)),V((0,0,1)),5,4)
        skin([[V((s*x,y,-470)) for x in (250,440)] for y in (346,512)],wall,False,V((0,0,1)))
        skin([[V((s*x,y,-484)) for x in (250,470)] for y in (346,512)],seal,False,V((0,0,-1)))


for side_ in (-1,1):
    rows_ = framework(side_)
    EDGE_STEP = windscreen(side_,rows_)['step']
    if side_ > 0:
        crown(rows_)
    else:
        handle(rows_)
    sill(side_)
    lattice_(side_)
    walls(side_)
left_side()
right_side()
rear()

build('Mirage canopy','models/interior/mirage_canopy.glb','Mirage_canopy',station='seat',lit=True)

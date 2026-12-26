"""F-35 Lightning II canopy: the tall arch with its grab handles and the cord that cuts the glass, the
sills with their row of round openings, the release handle at the right and the closed rear.

Run from repo root in Blender. The arch was traced on a picture taken from the pilot's eye. It is a
strip as wide as a hand that faces inward: its near and its far edge have the same outline.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'8b9398'),(rim,'5d6063'),(screw,'77777a'),(panel,'3b3c3e'),(hood,'3d4144'),(boot,'26282a'),(black,'2a2b2d'),(alloy,'b9bab8'),
        (key,'8f9497'),(red,'b3301f'),(yellow,'cf9a1e'),(white,'dfe1dd')]:
    recolor(coat,rgb)
arch_ = paint('Rolled sill', '3b3d3f', .08, .25, .5)
band = paint('Inner wall', '37393a', .08, .1, .6)
sill_ = paint('Rolled sill', '3a3c3e', .08, .25, .5)
wall_ = paint('Side panels', '333537', .08, .15, .55)
worn = paint('Machined edges', '5d6165', .10, .5, .4)
steel = paint('Phosphate', '6a6d6f', .11, .5, .42)
seal = paint('Rubber', '1b1c1d', .04, .0, .85)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
cord = paint('Flood lens', 'ad9f7c', .06, .0, .5)
grip = paint('Seat castings', '2f3133', .05, .3, .45)
cable = paint('Braided sleeve', '2b2d30', .08, .0, .9)
dice = Random(35)

HALF_WIDTH, SPRING, RISE = 496, 440, 640 # The outline: half of an ellipse on straight legs.
NEAR, LEAN, WIDE = 432, .30, 74          # Near edge at the foot, its lean forward, width of the strip.
STEPS = 84
AFT = -600


def top(z):
    """Height of the rolled upper edge of the sill."""
    return 393+.213*z


FOOT = top(NEAR)+2


def outline():
    """Right half from the crown to the foot at even steps, with the way out of the arch."""
    line_ = [Vector((HALF_WIDTH*sin(a),SPRING-RISE*cos(a),0)) for a in [pi/2*i/400 for i in range(401)]]
    line_.append(Vector((HALF_WIDTH+1,FOOT+24,0)))
    gone = [0]
    for p,q in zip(line_,line_[1:]):
        gone.append(gone[-1]+(q-p).length)
    out, j = [], 0
    for i in range(STEPS+1):
        want = gone[-1]*i/STEPS
        while gone[j+1] < want-1e-6:
            j += 1
        p = line_[j].lerp(line_[j+1],(want-gone[j])/(gone[j+1]-gone[j]))
        way_ = (line_[j+1]-line_[j]).normalized()
        out.append((p,Vector((way_.y,-way_.x,0))))
    return out


LINE = outline()


def at(i, across, out, s=1):
    """A point of the arch: `across` runs from the near edge (0) to the far one (1), `out` in mm away from
    the pilot's side."""
    p, n = LINE[i]
    foot = ease((p.y-330)/170)
    near = NEAR+LEAN*(FOOT-p.y)-6*foot
    wide = WIDE+34*foot
    q = p+n*out
    return Vector((s*q.x,q.y,near+wide*across))


def run(across, out, first=0):
    """The same place on both halves, from the left foot over the crown to the right one."""
    half_ = [at(i,across,out) for i in range(first,STEPS+1)]
    return [Vector((-p.x,p.y,p.z)) for p in half_[:0:-1]]+half_ if not first else half_


def height(y):
    return min(range(STEPS+1),key=lambda i: abs(LINE[i][0].y-y))


def middle(i):
    """Toward the axis of the arch, where the strip can be seen from."""
    return -LINE[i][1]


# --- The arch ---------------------------------------------------------------------------------------------
def arch():
    n = 2*STEPS+1
    inward = [Vector((-Vector(p).x,140-p.y,-160)) for p in run(0,0)]
    def sheet(rows, color, away=None):
        """Strip whose faces look at the axis of the arch, or along `away`."""
        for a,b in zip(rows,rows[1:]):
            start = len(verts)
            verts.extend(tuple(p) for p in a+b)
            for i in range(n-1):
                tile([start+i,start+i+1,start+n+i+1,start+n+i],color,True,away or inward[i])
    # Flange that faces the pilot, its rolled edge, the hollow strip and the lip with the seal beyond it.
    sheet([run(.02,30),run(0,28),run(0,7)],arch_,Vector((0,0,-1)))
    sheet([run(0,7),run(-.02,3),run(0,-1),run(.05,-2.4),run(.11,-1.6),run(.14,2)],arch_)
    sheet([run(.14,2),run(.34,4),run(.60,4.6),run(.82,3)],band)
    sheet([run(.82,3),run(.86,-.6),run(.93,-1.4),run(.98,0),run(1,3)],arch_)
    sheet([run(1,3),run(1.02,9),run(1.03,24)],seal,Vector((0,0,-1)))
    # The glass side, for the sun.
    sheet([run(.02,30),run(.5,33),run(1.03,24)],seal,Vector((0,-1,0)))
    # Edges rubbed to the metal.
    for across,out,wide in ((-.015,1,.7),(.05,-2.5,.5),(.93,-1.5,.6)):
        for s in (-1,1):
            i = 20
            while i < STEPS-4:
                m = dice.randint(1,3)
                if dice.random() < .34:
                    a, b = at(i,across,out,s), at(i+m,across,out,s)
                    c = a.lerp(b,.5)-Vector((s*LINE[i][1].x,LINE[i][1].y,0))*.2
                    tube([a,c,b],wide*dice.uniform(.3,.8),worn,5)
                i += m+dice.randint(1,6)
    # Flush rivets on the hollow strip.
    for s in (-1,1):
        for i in range(3,STEPS-4,4):
            for across in (.24,.72):
                out_ = Vector((s*middle(i).x,middle(i).y,-.1))
                button(at(i,across,3.6,s),3,.7,steel,out_,12)


def cords():
    """The cord that cuts the glass runs around the arch in clips, then aft along the sills."""
    for s in (-1,1):
        # It hangs a little between the clips, which stand at every ninth step.
        path = [at(i,-.02,36+.9*sin(pi*((i-8)%9)/9)**2,s) for i in range(0,height(396)+1,3)]
        turn = path[-1]
        z0 = turn.z
        path += [Vector((s*546,top(z0-26)-24,z0-22)),Vector((s*552,top(z0-70)-26,z0-74))]
        path += [Vector((s*553,top(z)-27,z)) for z in range(int(z0)-140,AFT-1,-90)]
        tube(smooth(path,5),3,cord,12)
        for i in range(8,height(380),9):
            p = at(i,-.02,36,s)
            q = at(i,.02,26,s)
            tube([p,p.lerp(q,.6),q],2.2,grip,8)
            button(p+Vector((0,0,1)),5.4,2,grip,Vector((0,0,-1)),14)
        # A thinner cable leaves the foot, crosses the sill in a slack bow and dives into a block.
        slack = [at(STEPS-3,.2,-4,s),Vector((s*486,top(400)+4,392)),Vector((s*492,top(330)-4,330)),Vector((s*505,top(262)-3,262)),Vector((s*515,top(214)-5,214)),Vector((s*518,top(190)-6,190))]
        tube(smooth(slack,7),3,cable,10)
        solid([[Vector((s*x,top(z)+y,z)) for z,y in ((196,1),(196,-13),(150,-17),(132,-12),(132,1))] for x in (508,534)],grip)


def handles():
    """Bent bar on the near edge of each leg."""
    for s in (-1,1):
        i0, i1 = height(232), height(352)
        a, b = at(i0,.30,2,s), at(i1,.24,2,s)
        reach = lambda i, d, e: at(i,0,d,s)+Vector((0,0,-e))
        path = [a,a.lerp(reach(i0,-10,22),.55),reach(i0+1,-9,24),reach(i0+3,-9,31)]
        path += [reach(i,-9,32) for i in range(i0+6,i1-5,4)]
        path += [reach(i1-3,-9,31),reach(i1-1,-9,24),b.lerp(reach(i1,-10,22),.55),b]
        tube(smooth(path,4),6.4,grip,16)
        for p,i in ((a,i0),(b,i1)):
            button(p,13,3,arch_,Vector((s*middle(i).x,middle(i).y,-.1)),24)
        # Worn where hands take it.
        line_ = smooth(path,4)
        for k in range(12,len(line_)-14,3):
            if dice.random() < .5:
                q = (line_[k+1]-line_[k]).normalized()
                off = q.cross(Vector((s,0,0))).normalized()*6.3
                tube([line_[k]+off,line_[k+dice.randint(1,2)]+off],dice.uniform(.4,1.1),steel,5)


# --- Sills --------------------------------------------------------------------------------------------------
# Section at the right: sideways, and down from the rolled upper edge.
CAP = [(556,-34),(551,-33),(549,-5),(547,-1),(526,1),(505,4),(499,6),(495,10),(493.6,16)]
WEB = [(493.6,16),(491,34),(488.6,52),(486,68)]
STEP_ = [(486,68),(485,72),(487,75),(496,76)]
SKIRT = [(496,76),(490,88),(481,101)]
UNDER = [(481,101),(484,104),(562,106)]


def stations():
    return [AFT,-520,-440,-360,-280,-200,-120,-40,40,120,200,280,360,440,520,600,640]


def holes():
    """Places of the round openings: forward, radius."""
    return [(468,9),(372,10),(262,11.5),(150,12),(30,12.5),(-96,13),(-226,13),(-356,13),(-486,13)]


def sills():
    zs = stations()
    for s in (-1,1):
        row = lambda p: [Vector((s*p[0],top(z)+p[1],z)) for z in zs]
        away = Vector((-s,-.35,0))
        skin([row(p) for p in CAP[:3]],seal,True,Vector((-s,-.2,0)))
        skin([row(p) for p in CAP[2:]],sill_,True,Vector((-s*.7,-1,0)))
        web(s)
        skin([row(p) for p in STEP_],shroud,True,Vector((-s*.3,1,0)))
        skin([row(p) for p in SKIRT],wall_,True,away)
        skin([row(p) for p in UNDER],shroud,True,Vector((0,1,0)))
        skin([row((562,106)),row((566,30)),row((556,-34))],wall_,True,Vector((s,0,0))) # Toward the sun.
        dress(s)
    # Ahead of the panel the frame closes round the deck, out of the pilot's sight.
    curve = smooth([Vector(p) for p in ((552,top(640)-30,640),(520,540,760),(452,520,900),(340,480,1040),(190,440,1160),(60,418,1222),(0,414,1232))],5)
    for s in (-1,1):
        line_ = [Vector((s*p.x,p.y,p.z)) for p in curve]
        skin([line_,[p+Vector((-s*34*min(1,abs(p.x)/90),16,-20)) for p in line_],[Vector((p.x*.55,p.y+60,p.z-90 if p.z > 800 else p.z)) for p in line_]],wall_,True,Vector((0,-1,0)))
        skin([line_,[p+Vector((0,90,10)) for p in line_]],wall_,True,Vector((s,0,1)))


def web(s):
    """Upright side of the sill. Each opening is a turned-in ring cut out of the sheet."""
    lay = lambda z, t: Vector((s*(WEB[0][0]+(WEB[-1][0]-WEB[0][0])*t),top(z)+WEB[0][1]+(WEB[-1][1]-WEB[0][1])*t,z))
    away = Vector((-s,-.1,0))
    edges_ = sorted({AFT,640}|{z+d for z,r in holes() for d in (-26,26)})
    places = {z: r for z,r in holes()}
    for a,b in zip(edges_,edges_[1:]):
        mid = (a+b)/2
        if b-a < 53 and mid in places:
            r, m = places[mid], 40
            ring_, outer = [], []
            for k in range(m):
                u, v = cos(k*tau/m), sin(k*tau/m)
                ring_.append((mid+(r+3)*u,.5+(r+3)*v/52))
                q = max(abs(u),abs(v))
                outer.append((mid+26*u/q,.5+.5*v/q))
            loops = [[lay(*p) for p in outer],[lay(*p) for p in ring_]]
            deep = lambda k_, d: [lay(mid+(p[0]-mid)*k_,.5+(p[1]-.5)*k_)+Vector((s*d,0,0)) for p in ring_]
            loops += [deep(.93,1.2),deep(.84,3.4),deep(.80,7),deep(.80,24)]
            # Shared corners keep the sheet around an opening in one piece of the light map.
            first = len(verts)
            for loop in loops:
                verts.extend(tuple(w) for w in loop)
            centre = lay(mid,.5)
            for j,p in enumerate(loops[:-1]):
                for k in range(m):
                    l, a_ = (k+1)%m, first+j*m
                    tile([a_+k,a_+l,a_+m+l,a_+m+k],sill_ if j < 3 else shroud,j > 0,away if j < 2 else centre-p[k]+Vector((-s*8,0,0)))
            start = len(verts)
            verts.extend(tuple(w) for w in loops[-1])
            tile(list(range(start,start+m)),shroud,False,away)
        else:
            n = max(1,round((b-a)/70))
            skin([[lay(a+(b-a)*i/n,t) for i in range(n+1)] for t in (0,1)],sill_,True,away)


def dress(s):
    """Rivets, clips and joints of one sill."""
    up = Vector((0,-1,0))
    side_ = Vector((-s,-.06,0)).normalized()
    # Countersunk screws in washers along the top.
    z = 560
    while z > AFT:
        p = Vector((s*517,top(z)+2.2,z))
        button(p,6.8,1,sill_,up,20)
        button(p+up*.9,3.6,.6,steel,up,14)
        z -= 47
    # Clips under the edge of the glass.
    z = 330
    while z > AFT:
        if not 40 < z < 200:
            solid([[Vector((s*x,top(z+d)+y,z+d)) for x,y in ((549,-2),(549,-18),(540,-14),(532,-1))] for d in (-9,9)],sill_)
            button(Vector((s*541,top(z)-9,z)),2.4,1,steel,Vector((-s*.8,-.6,0)),10)
        z -= 78
    # Round heads on the web and the skirt.
    for z in range(540,AFT,-64):
        if all(abs(z-h) > r+12 for h,r in holes()):
            for y in (26,58):
                x = 493.6-(y-16)*.146
                button(Vector((s*x,top(z)+y,z)),3.4,1.6,steel if (z//64+y)%3 else sill_,side_,14)
    for z in range(520,AFT,-83):
        button(Vector((s*489.6,top(z)+88.4,z)),6.2,1.1,wall_,Vector((-s,-.5,0)),18)
    # Splice plate below the arch.
    solid([[Vector((s*(x-d),top(z)+y,z)) for z,y,x in ((522,12,494),(394,12,494),(394,74,486),(522,74,486))] for d in (-1,3)],sill_)
    for z in (512,404):
        for y in (22,42,64):
            button(Vector((s*(490.6-(y-16)*.146),top(z)+y,z)),3.6,1.8,steel,side_,14)
    solid([[Vector((s*x,top(z)+y,z)) for z,y in ((474,32),(438,32),(438,56),(474,56))] for x in (486.5,489)],shroud)
    # Bright scars along the rolled edge.
    for _ in range(60):
        z = dice.uniform(AFT,560)
        long = dice.uniform(4,30)
        tube([Vector((s*498.6,top(z)+5.9,z)),Vector((s*498.6,top(z-long)+5.9,z-long))],dice.uniform(.2,.7),worn,5)


def release():
    """T-handle that fires the cord, on its bracket at the right sill, with the wire that locks it."""
    z, y = 86, top(86)
    p = Vector((510,y-58,z))
    solid([[Vector((x,b,c)) for c,b in ((z+48,y+20),(z+30,y-46),(z+10,y-58),(z+14,y-36),(z+26,y+20))] for x in (492,497)],sill_)
    for b in (4,14):
        button(Vector((492,y+b,z+37-b*.2)),3.2,1.6,steel,Vector((-1,0,0)),12)
    fore = Vector((520,y-44,z+92))
    tube([p+Vector((0,0,-4)),p.lerp(fore,.25)],7,steel,18)
    tube([p.lerp(fore,.22),p.lerp(fore,.62)],11.4,grip,22)
    tube([p.lerp(fore,.60),fore],8,steel,18)
    tube([fore,fore+Vector((3,10,20)),fore+Vector((2,26,34)),Vector((516,top(z+150)+2,z+150))],3.4,cable,10)
    bar = Vector((-.08,-1,.04)).normalized()
    tube([p-bar*40,p+bar*40],8.6,grip,24)
    # Stripes at both ends: yellow sleeves with black bands.
    for a,b in ((-38,-18),(18,36)):
        tube([p+bar*a,p+bar*b],9.2,yellow,24)
        for k in range(3):
            c = a+(k+.5)*(b-a)/3
            ring_ = []
            u = bar.orthogonal().normalized()
            v = bar.cross(u)
            for i in range(25):
                t = i*tau/24
                ring_.append(p+bar*(c+3.4*cos(t))+(u*cos(t)+v*sin(t))*9.0)
            tube(ring_,1.7,seal,6)
    button(p+bar*40,8.4,9,grip,bar,20)
    button(p-bar*40,8.4,4,grip,-bar,20)
    wire = [p+Vector((-6,20,6)),Vector((500,y+4,z+60)),Vector((497,y-2,z+108)),Vector((500,top(z+150)+3,z+146)),Vector((500,top(z+230)+1,z+232))]
    tube(smooth(wire,6),1.1,steel,6)


def rear():
    """Hoop and closed wall behind the seat."""
    n = 40
    ring_ = lambda k, z, d=0: [Vector((-(552*k-d)*cos(pi*i/n),top(AFT)-34-(600*k-d)*sin(pi*i/n),z)) for i in range(n+1)]
    fore = Vector((0,0,1))
    skin([ring_(1,AFT+10),ring_(1,AFT+46)],arch_,True,None)
    skin([ring_(1,AFT+46),ring_(.985,AFT+52),ring_(.93,AFT+50),ring_(.92,AFT+40)],arch_,True,None)
    skin([ring_(.92,AFT+40),ring_(.90,AFT+8)],band,True,None)
    skin([ring_(.90,AFT+8),ring_(.45,AFT+2),ring_(.02,AFT)],wall_,True,fore)
    skin([ring_(1.02,AFT-8),ring_(.45,AFT-10),ring_(.02,AFT-10)],wall_,True,-fore)
    for k in (.32,.62):
        tube(ring_(k,AFT+10),9,arch_,10)
    for i in range(2,n,3):
        button(ring_(.957,AFT+52)[i],4,1.4,steel,fore,12)
    # From the hoop down to the shelf behind the seat.
    skin([[Vector((x,top(AFT)-40,AFT+4)) for x in (-560,0,560)],[Vector((x,760,AFT+4)) for x in (-560,0,560)]],wall_,False,fore)


arch()
cords()
handles()
sills()
release()
rear()

build('Lightning canopy', 'models/interior/lightning_canopy.glb', 'Lightning_canopy', station='seat', lit=True)

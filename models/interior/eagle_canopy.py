"""F-15EX canopy: the dark arch of the windscreen with its row of bolts and, around it, the grey
bow of the closed canopy with its mirrors, lights, compass and latches; the walls below the
windscreen, and the parts of f15_canopy.py.

Run from repo root in Blender. Places on the frame are given by the angle from the crown and by
how far out they lie: 0 on the inner edge of the arch, 1 on the outer edge of the F-15E's bow.
"""
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from f15_canopy import *
from front_craft import border

front_kit.PRINTED = True

for coat,rgb in [(boot,'282a2c'),(black,'313337'),(rim,'757679'),(panel,'3a3c40'),(cast,'404146'),(bolt_,'717175'),(wall,'393a3e'),(lip,'4b4d52'),(seal,'17181a'),
        (tin,'52545b'),(pad,'38383a'),(case,'707278'),(putty,'4d4e51'),(grey,'81858b'),(sleeve,'3a3b3e'),(strand,'1f2022')]:
    recolor(coat,rgb)
plate_ = paint('Gunmetal', '676c77', .09, .35, .45)
chip = paint('Primer', '8a6a4a', .12, .1, .6)
maroon = paint('Maroon', '7d1f1b', .16, .0, .7)
dark_glass = paint('Legend caps', '17181b', .08, .0, .35)
frost = paint('Knobs', '878d90', .14, .05, .5)
orange = paint('Orange band', 'd77a1e', .1, .0, .5)
RED = 'd8452c'
dice = Random(15)


# --- The two rings ------------------------------------------------------------------------------------
ARCH = [(0,562),(0,500),(.012,496.6),(.05,495),(.31,491),(.335,488.6),(.35,481),(.365,477.4),(.42,475.6),(.44,477)]
EDGE = [(.44,477),(.448,470.4)] # Where the canopy's bow begins its corner is worn to the metal.
PLATE = [(.462,468.6),(.80,466.4),(.815,468)]
TROUGH = [(.815,468),(.83,475),(1.02,474),(1.035,464)]
RIM_ = [(1.035,464),(1.05,461.4),(1.19,460.6),(1.21,463),(1.215,470),(1.215,562)]


def finer(line_, n=5):
    return [a.lerp(b,i/n) for a,b in zip(line_,line_[1:]) for i in range(n)]+[line_[-1]]


def rings():
    for rows,color in ((ARCH,cast),(PLATE,plate_),(TROUGH,seal),(RIM_,lip)):
        skin([run(*p) for p in rows],color)
    skin([run(1.215,562),run(0,562)],seal,False,Vector((0,0,1)))
    # Paint chipped off along the corner of the bow, in lengths of its own.
    a, b, c = (finer(run(*p)) for p in (EDGE[0],EDGE[1],PLATE[0]))
    skin([a,b],cast)
    start = len(verts)
    for p,q in zip(b,c):
        verts.extend((tuple(p),tuple(p.lerp(q,dice.uniform(.35,1))),tuple(q)))
    color, left = worn, 0
    for i in range(len(b)-1):
        if left <= 0:
            color = dice.choices((worn,chip,plate_,tin),(4,3,4,3))[0]
            left = dice.randint(2,9)
        left -= 1
        k = start+i*3
        tile([k,k+3,k+4,k+1],color,True)
        tile([k+1,k+4,k+5,k+2],plate_,True)
    # Gaps where the seal between the rings shows.
    path = run(.345,484)
    middle = len(path)//2
    for i in range(6,66,12):
        for j in (middle-i,middle+i):
            p, q = path[j], path[j+1]
            box(p.x,p.y,483,11,5,3,shroud,.6,angle=atan2(q.y-p.y,q.x-p.x))


def outward(p):
    return Vector((p.x,p.y-INNER[1]*p.z,0)).normalized()


def on(degrees, f, z):
    """Place on the frame: right of the crown when positive."""
    p = spot(f,radians(abs(degrees)))*z
    return Vector((p.x*(1 if degrees > 0 else -1),p.y,z))


def bolts():
    """One even row all around the arch, each leaning in."""
    path = run(.17,493.6)
    middle = len(path)//2
    for half in (path[middle:],path[middle::-1]):
        for p,way in spaced(half,41,20.5):
            if p.z*sin(TILT)+p.y*cos(TILT) > 455: # The sill begins.
                break
            stud(p,Vector((0,0,-cos(radians(38))))-outward(p)*sin(radians(38)),6.4,8.6)
    # Flat screws of the bow itself, and the nuts below the middle mirror.
    for k in (-1,1):
        for degrees in (86,97,108):
            p = on(k*degrees,.63,467.6)
            button(p,4.6,1.6,bolt_,TOWARD)
            box(p.x,p.y,p.z-1.7,6,1.1,.3,shroud,angle=degrees)
        for degrees in (5.4,9.6,17):
            stud(on(k*degrees,.40,476),TOWARD-outward(on(k*degrees,.4,476))*.5,5,6.4)


def banana(d0, d1, f0, f1, n=36, round_=.55):
    """Outline of a mirror that follows the frame, for the plane 474 mm away."""
    out = []
    for i in range(n):
        a = tau*i/n
        c, s = cos(a), sin(a)
        d = (d0+d1)/2+(d1-d0)/2*(abs(c)**round_*(1 if c > 0 else -1))
        f = (f0+f1)/2+(f1-f0)/2*(abs(s)**.58*(1 if s > 0 else -1))
        p = on(d,f,474)
        out.append((p.x,p.y))
    return out


def light(degrees, f=.69):
    """Square attack light in its deep box: dark glass in a pale frame."""
    p = on(degrees,f,430)
    turn = radians(degrees)
    with seated(p,Vector((cos(turn),sin(turn),0)),p*.5+Vector((0,0,p.z*.5))):
        # The box widens toward the pilot and hangs over at its lower edge.
        def outline(a, t, b, cut=5):
            return [(-a+cut,-t),(a-cut,-t),(a,-t+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-t+cut)]
        rows = [[(*q,d) for q in outline(*o)] for d,o in [(0,(35,33,35)),(1.6,(36.6,34.6,36.6)),(9,(37,35,37)),(16,(37,35,37)),(46,(31,33,24)),(64,(31,33,20))]]
        solid(rows,tin)
        for a,b,w,h in ((0,-21,46,4.4),(0,21,46,4.4),(-20.8,0,4.4,37.6),(20.8,0,4.4,37.6)):
            box(a,b,-1.3,w,h,1.6,frost,.6,bevel=.4)
        glow = bulb('SHOOT',AMBER,.006,.6)
        box(0,0,-.5,37.4,37.4,1.4,dark_glass)
        box(0,0,-.8,35,35,.4,glow)
        label(0,0,-1.1,'SHOOT',8,dark_glass)
        # Bent bracket on the side of the crown.
        s = -1 if degrees > 0 else 1
        solid([[(s*x,y,d) for x,y in [(38,-37),(42.4,-41),(47.6,-20),(47.6,22),(44,28),(40.4,22)]] for d in (12,54)],plate_)
        for y in (-22,12):
            button(Vector((s*44,y,12)),2.8,1.6,bolt_,TOWARD,14)


def latch_box(degrees, f=.62):
    """Low box with a sunken lid and the bright rail of its catch."""
    p = on(degrees,f,448)
    turn = radians(degrees)
    with seated(p,Vector((cos(turn),sin(turn),0)),p*.4+Vector((0,0,p.z*.6))):
        outline = lambda a, b, cut: [(-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut)]
        lay = lambda a, b, d, cut=4: [(*q,d) for q in outline(a,b,cut)]
        solid([lay(34,18,5),lay(36,20,5),lay(36,20,34)],shroud)
        loft([lay(41,25,36),lay(41,25,2),lay(39.6,23.6,0),lay(35.4,19.4,0,3),lay(34.6,18.6,5,3)][::-1],tin,False,False)
        box(0,-2,3.6,62,28,3,dark_glass,1.6,bevel=.8)
        for a,b,w,h in ((-14,11.4,38,2.2),(5.6,8.4,2.2,8),(18.6,5.4,28,2.2),(31.6,-1,2.2,14)):
            box(a,b,1,w,h,3,worn,.4,bevel=.5)
        for a in (-37.6,37.6):
            for b in (-21.4,21.4):
                button(Vector((a,b,0)),1.6,.9,steel,TOWARD,10)


def around(outline, n=48):
    """Points of a convex outline about the origin at even angles."""
    out = []
    for i in range(n):
        c, s = cos(i*tau/n), sin(i*tau/n)
        k = min((a*d-b*e)/q for (a,b),(e,d) in zip(outline,outline[1:]+outline[:1]) for q in [c*(d-b)-s*(e-a)] if q > 1e-6 and (a*d-b*e) > 0)
        out.append((c*k,s*k))
    return out


def boxed_compass(degrees, f=.50):
    """Magnetic compass in a square metal case with a round face plate."""
    p = on(degrees,f,418)
    with seated(p,Vector((cos(radians(3)),sin(radians(3)),0)),p*.55+Vector((0,0,p.z*.45))):
        n = 48
        def square(a, cut):
            return around([(a,-a+cut),(a,a-cut),(a-cut,a),(-a+cut,a),(-a,a-cut),(-a,-a+cut),(-a+cut,-a),(a-cut,-a)])
        circle = lambda r: [(r*cos(i*tau/n),r*sin(i*tau/n)) for i in range(n)]
        window = lambda a, b, cut: around([(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut),(-a+cut,-b),(a-cut,-b)])
        lay = lambda pts, d: [(*q,d) for q in pts]
        loft([lay(square(43,6),66),lay(square(43.4,6),3),lay(square(41.8,5.6),0),lay(circle(36.4),0)][::-1],grey,False,False)
        loft([lay(circle(q),d) for q,d in ((36.4,0),(36.4,-7),(35.4,-9),(33,-10),(30.6,-9.4),(30,-8.4))][::-1],plate_,True,False)
        loft([lay(circle(30),-8.4),lay(window(20.4,14.4,5),-8.4),lay(window(18.6,12.6,4.4),-5),lay(window(18.6,12.6,4.4),14)][::-1],case,False,False)
        box(0,0,40,50,40,2,shroud)
        compass_card(0,0,21)
        box(0,0,-3,.8,25,.5,white)
        for a in (-1,1):
            for b in (-1,1):
                q = Vector((a*34.6,b*34.6,0))
                rod(tuple(q),tuple(q-Vector((0,0,.8))),6.2,boot,24)
                button(q,5.2,2.4,bolt_,TOWARD,24)
                box(q.x,q.y,-2.5,8,1.3,.4,shroud,angle=.8*a*b)
        # Two small lamps let into the face plate.
        for a in (-1,1):
            button(Vector((a*25.4,0,-8.6)),2,1.2,steel,TOWARD,14)
    # Its bracket on the bow.
    a, b = on(degrees-7,.5,474), on(degrees+7,.5,474)
    solid([[tuple(q+outward(q)*k+Vector((0,0,z))) for q,k in ((a,-34),(a,40),(b,40),(b,-34))] for z in (-8,14)],cast)


def clamp(degrees, f=.62):
    """Small steel toggle clamp whose arm reaches outward."""
    p = on(degrees,f,467)
    turn = radians(degrees)
    s = 1 if degrees > 0 else -1
    with seated(p,Vector((cos(turn),sin(turn),0)),Vector((0,0,1))):
        # From here x runs along the bow and y inward.
        box(0,4,-2,22,20,3,steel,3,bevel=1)
        for a in (-7,7):
            for b in (0,9):
                button(Vector((a,b,-2)),2.2,1.4,bolt_,TOWARD,12)
        for a in (-5,5):
            solid([[(a+k,y,z) for y,z in [(-4,-2),(9,-2),(7,-11),(1,-16),(-3,-11)]] for k in (-1,1)],bare)
        rod((-7.6,2,-12),(7.6,2,-12),2.2,steel,12)
        rod((-6.4,5,-6),(6.4,5,-6),1.8,steel,12)
        rod((0,2,-12),(-3*s,-30,-15),2.6,bare,14,2)
        box(-3.6*s,-34,-15.6,7.4,13,2.6,bare,1.6,angle=.1*s,bevel=.8)
        rod((0,3,-11),(5*s,15,-7),1.9,steel,12)
        button(Vector((5*s,15,-8)),2.6,2.4,steel,TOWARD,12)


def grips():
    """Worn grab handle on either side, bent out of its two bosses."""
    for s in (-1,1):
        for degrees in (82,113):
            p = on(s*degrees,.66,466)
            with seated(p,Vector((cos(radians(s*degrees)),sin(radians(s*degrees)),0)),Vector((0,0,1))):
                solid([[(x*k,y*k,z) for x,y in [(-20,-13),(20,-13),(24,-8),(24,8),(20,13),(-20,13),(-24,8),(-24,-8)]] for z,k in ((3,1.06),(-5,1),(-8,.9))],cast)
                for a in (-15,15):
                    stud(Vector((a,0,-7)),TOWARD,4.8,5)
        path = [on(s*82,.66,464),on(s*82.4,.67,450),on(s*84,.72,440),on(s*87,.83,435),on(s*91,.90,434),on(s*98,.92,434),on(s*104,.90,434),on(s*108.6,.82,436),on(s*111.6,.72,441),on(s*113,.67,450),on(s*113,.66,464)]
        tube(smooth(path,5),5.4,grey,24)


def fittings():
    light(-43)
    light(45.5)
    latch_box(-29)
    boxed_compass(32)
    for degrees in (-53.4,-79.6,55.6,79.6):
        clamp(degrees)
    # Conduit that joins the lights, behind the rim.
    for s,a,b in ((-1,20,58),(1,22,58)):
        n = 16
        tube([on(s*(a+(b-a)*i/n),.93+.05*sin(i*pi/n),466) for i in range(n+1)],4.4,sleeve,14)
        for i in (3,8,13):
            p, q = (on(s*(a+(b-a)*(i+k)/n),.93+.05*sin((i+k)*pi/n),466) for k in (-.18,.18))
            rod(tuple(p),tuple(q),6.4,steel,18)
    a, b = on(-34.6,.66,455), on(-38.4,.70,452)
    rod(tuple(a),tuple(b),5,grey,18)


with leaned(0,0,TILT):
    rings()
    bolts()
    mirror('CROWN',banana(-22.6,22.6,.44,1.36),1,452)
    mirror('RIGHT',banana(53.5,77.5,.78,1.34),1,452)
    mirror('LEFT',banana(53.5,77.5,.78,1.34),-1,452)
    grips()
    fittings()


# --- Below the windscreen ---------------------------------------------------------------------------------
def corner(s):
    """The skin reaches higher at both ends of the window, which leaves it a blunt point."""
    top = [(z,rise(z)+d) for z,d in [(446,-34),(478,-30),(560,2),(584,7),(612,3),(700,-32),(760,-58)]]
    a, b = 427, 440
    skin([[Vector((s*a,y,z)) for z,y in top],[Vector((s*a,max(y,rise(z))+12,z)) for z,y in top]],wall,False,Vector((-s,-.1,-.3)))
    skin([[Vector((s*(a+.4),y-1.6,z)) for z,y in top],[Vector((s*(a-1.4),y+.6,z)) for z,y in top]],worn,False,Vector((-s,-1,0)))
    skin([[Vector((s*(a+.4),y-1.6,z)) for z,y in top],[Vector((s*b,y-3,z)) for z,y in top]],cast,False,Vector((0,-1,0)))
    for z,y in ((470,rise(470)-12),(510,rise(510)+1),(660,rise(660)-3),(716,rise(716)-20)):
        button(Vector((s*a,y,z)),3,1.8,bolt_,Vector((-s,0,0)),14)


def on_wall(s, x, y, z, w, h, word, size, tilt=0.0):
    """Red placard on a side wall."""
    with seated((s*x,y,z),(0,tilt,-s),(s,0,0)):
        box(0,0,0,w,h,1.4,maroon,1.4,bevel=.5)
        border([(-w/2+2,-h/2+2),(w/2-2,-h/2+2),(w/2-2,h/2-2),(-w/2+2,h/2-2)],-.3,white,.6)
        label(0,0,-.2,word,size,white)


def walls():
    flanks()
    for s in (-1,1):
        corner(s)
    out = Vector((1,0,0))
    for y,z in [(462,470),(478,462),(486,560),(462,628)]:
        stud(Vector((-428,y,z)),out,5)
    # Button of the canopy's lock in its orange ring, on a dark mount.
    at = Vector((-417,rise(566)+34,566))
    with seated(at,Vector((1,0,.35)),at*.8+Vector((0,0,60))):
        lathe(0,0,[(15.4,-5),(16.2,-7),(17.8,-7.4),(19.4,-5.4),(19.4,20)],orange,56)
        disc(0,0,-2,15.6,boot,2)
        solid([[(x*k,y*k,d) for x,y in [(-10,-10),(10,-10),(10,10),(-10,10)]] for d,k in ((0,1),(-7,1),(-8.4,.9))],frost)
        label(0,0,-8.5,'DRF',7,black)
        rod((0,0,2),(0,0,44),23,cast,24,26)
    on_wall(-1,427,rise(640)+54,640,64,15,'CANOPY\nEMERG JETT',5.2,-.13)
    # Three card holders with notched tops, one behind the other.
    right = Vector((-1,0,0))
    for i,(z0,z1) in enumerate([(700,648),(643,583),(578,520)]):
        zc, w = (z0+z1)/2, z0-z1
        with seated((427-i,rise(zc)+66,zc),(0,.13,-1),(1,0,0)):
            a, t, b, m = w/2, -38, 44, w/6
            solid([[(x,y,d) for x,y in [(-a,t+7),(-a+7,t),(-m,t),(-m+4,t+9),(m-4,t+9),(m,t),(a-7,t),(a,t+7),(a,b),(-a,b)]] for d in (-7,3)],cast)
            for u in (-a+3,a-3):
                box(u,6,-8,3,70,3,tin,.8,bevel=.6)
            box(0,8,-7.6,w-14,58,1,panel,1.4)
            for u in (-a+9,a-9):
                button(Vector((u,t+8,-7)),2.6,1.6,bolt_,TOWARD,14)

    jettison(Vector((-394,462,632)))


walls()
rails()
hindframe()

build('Eagle canopy','models/interior/eagle_canopy.glb','Eagle_canopy',station='seat',lit=True)

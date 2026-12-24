"""F-22A canopy rails: a black sill all around the cockpit, the web below it with its row of
lightening holes, grab bars, and the deck behind the seat. The canopy is one piece of glass
without any frame, so nothing stands above the rails.

Run from repo root in Blender. Coordinates are those of front_kit.py.
"""
from math import cos, sin, tau
from pathlib import Path
import random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import phillips

front_kit.PRINTED = True

for coat,rgb in [(boot,'1f2022'),(black,'2b2c2f'),(alloy,'b2b2ae'),(screw,'6e6c68'),(white,'dcddd7')]:
    recolor(coat,rgb)
rail = paint('Black enamel', '37383b', .06, .2, .5)
web = paint('Inner wall', '333538', .08, .1, .62)
seal = paint('Seal cloth', '2a2b2d', .03, .0, .9)
bar = paint('Grab bars', '303235', .1, .25, .45)
steel = paint('Nickel', 'a9aca9', .1, .55, .35)
shroud = paint('Shroud', '0b0b0c', .02, .0, .95)
primer = paint('Primer', '8d846a', .05, .0, .8)
deck = paint('Side panels', '3a3c40', .08, .1, .6)
loom = paint('Braided sleeve', '4a4a45', .03, .0, .9)
engraved = paint('Engraving', 'c9cbc6', .1, .0, .6)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)

TOP, UNDER, FOOT = 235, 300, 424 # Heights of the sill, of its lower edge and of the web.
PLAN = [(0,1175),(120,1130),(214,1030),(286,900),(336,760),(372,620),(412,420),(440,200),(452,0),(453,-240),(448,-480),(424,-700),(356,-890),(214,-1010),(0,-1050)]


def trace():
    """Inner edge of the sill from the nose to the tail along the right side, with the way out."""
    points = smooth([Vector((x,0,z)) for x,z in PLAN],9)
    out = []
    for i,p in enumerate(points):
        a, b = points[max(i-1,0)], points[min(i+1,len(points)-1)]
        d = (b-a).normalized()
        if i in (0,len(points)-1):
            d = Vector((1 if i == 0 else -1,0,0))
        out.append((p,Vector((-d.z,0,d.x))))
    return out


EDGE = trace()


def at(s, z, o, y):
    """A place beside the sill of one side: `o` counts outward from its inner edge."""
    for (p,n),(q,m) in zip(EDGE,EDGE[1:]):
        if q.z <= z <= p.z:
            t = (p.z-z)/(p.z-q.z)
            c, k = p.lerp(q,t), n.lerp(m,t).normalized()
            return Vector((s*(c.x+k.x*o),y,c.z+k.z*o))
    raise ValueError(z)


def row(s, o, y):
    return [Vector((s*(p.x+n.x*o),y,p.z+n.z*o)) for p,n in EDGE]


def inward(s, z):
    a, b = at(s,z,0,0), at(s,z,10,0)
    return (a-b).normalized()


def sill(s):
    # Face, broken edge and top; then the seal and the frame of the glass outside it.
    skin([row(s,o,y) for o,y in [(6,UNDER),(1,UNDER-1),(0,UNDER-5),(0,TOP+9),(1.4,TOP+4),(5,TOP+1),(11,TOP),(56,TOP-3),(58,TOP-1)]],rail)
    skin([row(s,o,y) for o,y in [(57,TOP),(58,TOP-8),(63,TOP-12),(70,TOP-11),(74,TOP-5),(76,TOP+4)]],seal)
    skin([row(s,o,y) for o,y in [(74,TOP),(78,TOP-7),(90,TOP-3),(98,TOP+22)]],rail)
    skin([row(s,6,UNDER),row(s,44,UNDER)],rail,False,Vector((0,1,0)))
    # Skin of the fuselage: nobody sees it, but the sun would shine through walls this thin.
    outer = [row(s,98,TOP+20),row(s,112,TOP+70),row(s,116,FOOT+60)]
    start = len(faces)
    skin(outer,boot,False,None)
    for f in range(start,len(faces)): # They look at the pilot; this one looks out.
        faces[f] = faces[f][::-1]
    # Screws of the sill, on its face and on its top.
    z = 1000
    while z > -900:
        n = inward(s,z)
        dome(at(s,z,0,UNDER-13),n,3.2,screw,.35,12)
        if int(z) % 96 < 48:
            dome(at(s,z,0,TOP+18),n,2.6,screw,.35,10)
        dome(at(s,z-20,46,TOP-2.6),Vector((0,-1,0)),3.2,screw,.3,12)
        z -= 48
    # Joints of its three pieces.
    for z in (520,-60,-560):
        a, b = at(s,z+.8,0,0), at(s,z-.8,0,0)
        n = inward(s,z)
        skin([[Vector((p.x,y,p.z))+n*.3 for p in (a,b)] for y in (UNDER-4,TOP+8)],shroud,False)
        skin([[at(s,z+d,o,TOP+(.6 if o < 12 else -2.2)-.4) for d in (.8,-.8)] for o in (8,56)],shroud,False,Vector((0,-1,0)))


def holes(s):
    """Web below the sill: round holes with turned lips, and dark space with a loom behind them."""
    PITCH, R, N = 94, 31, 32
    lean = lambda y: 8+20*(y-UNDER)/(FOOT-UNDER)
    middle = (UNDER+FOOT)/2+1
    z = 742
    while z > -560:
        a, b = z+PITCH/2, z-PITCH/2
        spot = lambda h,v,deep=0: at(s,z-h,lean(middle+v)+deep,middle+v)
        frame_, circle = [], []
        for i in range(N):
            t = i*tau/N
            c, d = cos(t), sin(t)
            k = 1/max(abs(c)/(PITCH/2),abs(d)/((FOOT-UNDER)/2))
            frame_.append((c*k,d*k))
            circle.append((c*R,d*R))
        for u,v in ((1,1),(-1,1),(-1,-1),(1,-1)): # Its corners belong to the cell too.
            corner = (u*PITCH/2,v*(FOOT-UNDER)/2)
            i = min(range(N),key=lambda i: (Vector(frame_[i])-Vector(corner)).length)
            frame_[i] = corner
        close = lambda pts: pts+pts[:1]
        n = inward(s,z)
        rows = [[spot(h,v) for h,v in close(frame_)],[spot(h*1.13,v*1.13) for h,v in close(circle)],
            [spot(h*1.06,v*1.06,-3.2) for h,v in close(circle)],[spot(h,v,-2.4) for h,v in close(circle)]]
        skin(rows,web,True,n)
        # Wall of the hole looks at its own middle.
        near, far = [spot(h,v,-2.4) for h,v in close(circle)], [spot(h,v,12) for h,v in close(circle)]
        for i in range(N):
            ids = []
            for p in (near[i],near[i+1],far[i+1],far[i]):
                ids.append(len(verts))
                verts.append(tuple(p))
            hub = spot(0,0,5)
            m = sum((Vector(verts[j]) for j in ids),Vector())/4
            tile(ids,web,False,hub-m)
        for h in (-PITCH/2+5,):
            for v in (-50,-17,17,50):
                dome(spot(h,v),n,2.3,screw,.4,8)
        z -= PITCH
    first, last = 742+PITCH/2, z+PITCH/2
    zs = [first-(first-last)*i/30 for i in range(31)]
    skin([[at(s,q,lean(y)+44,y) for q in zs] for y in (UNDER,FOOT)],shroud)
    for v,r,w in ((-10,6,loom),(4,4.4,boot),(13,5,loom)):
        tube([at(s,q,lean(middle+v)+22+3*sin(q*.021+v),middle+v+2.5*sin(q*.017)) for q in zs],r,w,8)
    # Angle strip along its foot, and what lies ahead of and behind the holes.
    skin([[at(s,q,o,y) for q in zs] for o,y in ((25,FOOT-7),(23.4,FOOT-6),(23.4,FOOT+9),(26,FOOT+11),(60,FOOT+12))],rail,False)
    for i,q in enumerate(zs[1:-1]):
        dome(at(s,q,23.4,FOOT+1.5),inward(s,q),2.4,screw,.4,8)
    ahead = [1172-(1172-first)*i/12 for i in range(13)]
    for span in (ahead,[last-(last+1040)*i/12 for i in range(13)]):
        skin([[at(s,q,o,y) for q in span] for o,y in ((8,UNDER),(28,FOOT),(28,FOOT+60))],web,False)


def grab_bar(s):
    pts = [at(s,566,12,330),at(s,560,-14,331),at(s,548,-34,333),at(s,520,-40,336),at(s,300,-40,350),at(s,80,-38,357),at(s,54,-32,357),at(s,42,-14,355),at(s,38,12,354)]
    tube(smooth(pts,5),12.6,bar,20)
    for z,y in ((566,330),(38,354)):
        n = inward(s,z)
        p = at(s,z,12,y)
        rod(p,p+n*7,22,bar,28,20)
        u = Vector((0,1,0))
        v = n.cross(u)
        for a in (.8,2.4,4,5.5):
            dome(p+n*5+(u*cos(a)+v*sin(a))*16.4,n,2.8,steel,.5,10)


def along(n):
    """Rightward for a pilot who looks at a face that looks along `n`."""
    return Vector((n.z,0,-n.x))*-1


def placard():
    """CANOPY SWITCH on the right sill, and the switch below it."""
    p = at(1,302,0,(TOP+UNDER)/2+2)
    n = inward(1,302)
    with seated(p+n*.6,along(n),-n):
        w, h = 92, 46
        plate(ring_(w,h,5),-1.2,1.4,engraved)
        plate(ring_(w-3.4,h-3.4,4),-1.5,.6,black)
        label(-22,0,-1.6,'CANOPY\nSWITCH',7.6,white)
        for y,word in ((-13,'UP'),(0,'HOLD'),(13,'DOWN')):
            label(31,y,-1.6,word,5.4,white)
            line(8,y,17,y,-1.7,white,.7)
        line(8,-13,8,13,-1.7,white,.7)
        line(3,0,8,0,-1.7,white,.7)
    p = at(1,300,2,UNDER+16)
    with seated(p+n*2,along(n),-n):
        box(0,0,-3,46,30,24,rail,3,bevel=1.4)
        phillips(-18,9,-3,2)
        phillips(18,-9,-3,2)
        disc(0,0,-4.5,8,boot)
        rod((0,0,-9),(0,0,-3),6,steel,6)
        rod((0,4,-27),(0,0,-8),2.8,screw,12,2.2)
        rod((0,5.4,-35),(0,4,-27),4.2,steel,16,2.6)


def ring_(w, h, r):
    out = []
    for u,v,first in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
        for i in range(5):
            a = (first+i/4)*tau/4
            out.append((u*(w/2-r)+r*cos(a),v*(h/2-r)+r*sin(a)))
    return out


def bare(s, dice):
    """Places on the edge of the sill where the enamel is gone."""
    for z0,z1,n in ((460,370,26),(140,-60,16),(700,-500,22)):
        for _ in range(n):
            z = dice.uniform(z1,z0)
            r = dice.uniform(.4,1.7)*dice.choice([.4,.7,1])
            y = TOP+9+abs(dice.gauss(0,2))
            p, m = at(s,z,0,y), inward(s,z)
            along = Vector((0,1,0)).cross(m)
            k = dice.choice([5,6,7])
            pts = [p+m*.25+along*(r*dice.uniform(.6,1.3)*1.8*cos(i*tau/k))+Vector((0,r*dice.uniform(.5,1.1)*sin(i*tau/k),0)) for i in range(k)]
            start = len(verts)
            verts.extend(tuple(q) for q in pts)
            tile(list(range(start,start+k)),primer if dice.random() < .6 else steel,False,m)


def decks():
    # Dark floor between the shield and the nose, with looms along its edges.
    zs = [640+i*44 for i in range(13)]
    skin([[Vector((at(1,z,4,0).x*u,TOP+14,z)) for u in (-1,-.5,0,.5,1)] for z in zs],shroud,False,Vector((0,-1,0)))
    for s in (-1,1):
        for o,r,w in ((-14,5,loom),(-26,6.5,boot),(-38,4,loom)):
            tube([at(s,z,o+3*sin(z*.03+o),TOP+9-r) for z in range(1080,640,-30)],r,w,8)
    # Shelf behind the seat: covers, the ram of the canopy and its locks.
    zs = [-500-i*41 for i in range(14)]
    skin([[Vector((at(1,z,4,0).x*u,TOP+26,z)) for u in (-1,-.6,-.2,.2,.6,1)] for z in zs],deck,False,Vector((0,-1,0)))
    skin([[Vector((x,y,-502)) for x in (-450,-150,150,450)] for y in (TOP+26,TOP+130)],deck,False,Vector((0,0,1)))
    def cover(x, z, w, h, tall, color, r=26):
        rows = []
        for inset,y in ((0,TOP+26),(0,TOP+26-tall+16),(5,TOP+26-tall+4),(16,TOP+26-tall)):
            rows.append([Vector((x+a,y,z+b)) for a,b in ring_(w-2*inset,h-2*inset,max(r-inset,6))])
        solid(rows,color,False)
        for a in (-w/2+24,w/2-24):
            for b in (-h/2+24,h/2-24):
                dome(Vector((x+a,TOP+26-tall,z+b)),Vector((0,-1,0)),4,screw,.4,12)
    cover(0,-760,330,260,74,rail)
    cover(-272,-690,120,200,48,web,16)
    cover(272,-690,120,200,48,web,16)
    for s in (-1,1):
        tube([Vector((s*60,TOP-74,-880)),Vector((s*60,TOP-74,-640))],13,steel,16)
        for z in (-880,-640):
            box(s*60,TOP-66,z-12,44,44,24,web,4)
        tube([at(s,z,-30,TOP+18) for z in range(-520,-860,-34)],7,loom,10)
        tube([at(s,z,-46,TOP+20) for z in range(-520,-860,-34)],5,boot,10)
        for z in (-560,-700,-830):
            p = at(s,z,-36,TOP+12)
            box(p.x,p.y,p.z-8,34,20,16,steel,3)


dice = random.Random(9)
for s in (-1,1):
    sill(s)
    holes(s)
    grab_bar(s)
    bare(s,dice)
placard()
decks()

build('Raptor canopy','models/interior/raptor_canopy.glb','Raptor_canopy',station='seat',lit=True)

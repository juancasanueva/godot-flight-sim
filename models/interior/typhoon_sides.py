"""Eurofighter Typhoon sides: the quarter panels that lean toward the pilot, the grey consoles with their
throttles and racks of switches, and the black walls with the hinges of the canopy.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import lettering
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'6c7376'),(rail,'3a3d40'),(rim,'5d6163'),(plate,'2d2f31'),(ivory,'9da1a2'),(grip,'2b2c2e'),(rubber,'242527'),(red,'b03a22'),(nickel,'b4b3ae'),(safety,'cf9a1e'),(ink,'dfe3e0'),(led,'8dff8a')]:
    recolor(coat,rgb)
quarter = paint('Cast magnesium', '747b7e', .12, .5)
bead = paint('Pane edge', '656d70', .14, .52)
rack_ = paint('Unit frame', '666c6f', .14, .5)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
bright = paint('Brushed steel', '94989a', .5, .4)
shroud = paint('Shroud', '0e0f10', .02, .95, .02)
throat = paint('Switch boots', '4a2a1e', .03, .7)
cream = paint('White keys', 'b9bbb6', .05, .45)
engraving = paint('Engraving', 'c3c8c5', .0, .6)
caps = paint('Legend caps', '2c2e30', .0, .5)
black = paint('Bakelite', '303234', .04, .48)
casting = paint('Seat castings', '4b4f52', .3, .5)
enamel = paint('Black enamel', '2c2e30', .12, .42)
wall_ = paint('Side panels', '383b3e', .1, .62)
inner = paint('Inner wall', '25272a', .1, .75)
worn = paint('Worn enamel', '868c8e', .2, .5)
twine = paint('Trim', '2a2b2b', .0, .9)
sleeve = paint('Braided sleeve', '6f6652', .0, .85)
bristle = paint('Bristles', '84725a', .0, .9)
tuft = paint('Cover seams', '75654f', .0, .9)
lift_ = paint('Primer', '6c7274', .12, .55)
yellow = paint('Yellow tags', 'cf9a1e', .0, .55)
orange = paint('Orange band', 'a8401f', .0, .6)
card_ = paint('Channel card', 'c4c6c2', .0, .7)
leather = paint('Padding', '3d3026', .0, .7)
brass = paint('Brass', '94703a', .6, .35)
filter_ = paint('Vermilion', '5b1713', .02, .65)
jett = paint('Lamp JETT', '58e24a', .0, .5)
rev = paint('Lamp REV', 'd8dc3c', .0, .5)
age = paint('Lamp AGE', 'd8dc3c', .0, .5)
apu = paint('Lamp APU', '58e24a', .0, .5)
unsafe = paint('Lamp GEAR UNSAFE', 'd23a22', .05, .5)

DECK, FLOOR = -663, -1080 # Faces of the panels are 3 mm above the bed.
EDGE, OUT = 245, 411 # Console tops, from the legs to the foot of the guard.
REAR, FRONT, BACK, NOSE = -330, 547, -560, 1010
dice = Random(2000)


# --- Shapes --------------------------------------------------------------------------------------------
def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def quad(points, coat, toward):
    """Flat face that looks the given way."""
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


def ccw(points):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    return points if area > 0 else points[::-1]


def holed(outline, holes, coat, z=0, deep=3, inside=None):
    """Sheet with openings and their cheeks."""
    outline = ccw(outline)
    holes = [ccw(h) for h in holes]
    pts = outline+[p for h in holes for p in h]
    first = len(vertices)
    vertices.extend(frame_() @ Vector((*p,z)) for p in pts)
    for a,b,c in tessellate_polygon([[Vector((*p,0)) for p in ring] for ring in [outline]+holes]):
        (x0,y0),(x1,y1),(x2,y2) = (pts[i] for i in (a,b,c))
        turn = (x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
        if abs(turn) > 1e-6:
            face((first+a,first+b,first+c) if turn > 0 else (first+a,first+c,first+b),coat)
    for ring,sign in [(outline,1)]+[(h,-1) for h in holes]:
        n, k = len(ring), len(vertices)
        for h in (z,z-deep):
            vertices.extend(frame_() @ Vector((*p,h)) for p in ring)
        for i in range(n):
            j = (i+1)%n
            four = (k+i,k+n+i,k+n+j,k+j)
            face(four if sign > 0 else four[::-1],coat if sign > 0 or inside is None else inside)


def pill(x, y, w, h, r=None, steps=5):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def rivet(x, y, z=0, r=3, coat=None, h=1, n=7):
    """Low head on a sheet."""
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    coat = wall_ if coat is None else coat
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def section(points, turns=0):
    """Frames along a path: (place, across, up)."""
    pts = [Vector(p) for p in points]
    out, u = [], None
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        a = turns*tau*i/max(1,len(pts)-1)
        v = d.cross(u)
        out.append((p,u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)))
    return out


def bundle(points, wires=7, r=2.2, coats=None, ties=3, steps=4, tie=None):
    """Wires that twist about each other, held by lacing."""
    path = section(arc(points,steps),.6)
    coats = coats or [rubber]
    rings = [(0,0)]+[(r*2*cos(i*tau/(wires-1)),r*2*sin(i*tau/(wires-1))) for i in range(wires-1)]
    for i,(a,b) in enumerate(rings):
        if i or wires < 5: # The middle one does not show.
            tube([p+u*a+v*b for p,u,v in path],r,coats[i%len(coats)],5)
    for k in range(ties):
        i = int((k+.5)*(len(path)-1)/ties)
        p, q = path[i][0], path[i+1][0]
        d = (q-p).normalized()
        tube([p,p+d*r*2.4],r*3.25,twine if tie is None else tie,9)


def corrugated(points, r, coat, n=6, step=8.2, sides=9):
    """Hose with rings all along it, in one body."""
    run = arc(points,n)
    rows, u = [], None
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        d = (b-a).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        for i in range(steps):
            for k,q in ((0,.88),(.2,1),(.64,1)):
                p = a.lerp(b,(i+k)/steps)
                rows.append([p+(u*cos(j*tau/sides)+v*sin(j*tau/sides))*r*q for j in range(sides)])
    loft(rows,coat)


def plug(a, d, r=9, coat=None, tail=26, band=None):
    """Round connector: a knurled ring, a body and the clamp of its cable."""
    a, d = Vector(a), Vector(d).normalized()
    coat = casting if coat is None else coat
    for k0,k1,q0,q1,c in ((0,5,1.15,1.15,bright),(5,7,.9,.9,shroud if band is None else band),(7,17,1.2,1.2,coat),(17,24,.98,.86,coat),(24,26,.95,.95,bright),(26,26+tail*.5,.74,.62,coat)):
        rod(a+d*k0,a+d*k1,r*q0,c,11,r*q1)
    u = d.orthogonal().normalized(); v = d.cross(u)
    for i in range(7):
        w = (u*cos(i*tau/7)+v*sin(i*tau/7))*r*1.21
        tube([a+d*8+w,a+d*16+w],r*.085,coat,4)
    return a+d*(24+tail*.5)


def solid(rows, coat, smooth=False):
    """Body through closed outlines that may be given in either sense, for parts drawn on both sides."""
    rows = [[Vector(p) for p in row] for row in rows]
    a, b = (sum(row,Vector())/len(row) for row in (rows[0],rows[-1]))
    row = max(rows,key=lambda r: sum((p-sum(r,Vector())/len(r)).length for p in r))
    n = sum(((p-row[0]).cross(q-row[0]) for p,q in zip(row[1:],row[2:])),Vector())
    loft(rows if n.dot(b-a) > 0 else [r[::-1] for r in rows],coat,smooth)


@contextmanager
def aimed(place, normal, up=(0,0,1)):
    """Frame whose third axis is the given normal, its second one as near as it can be to `up`."""
    base = tray_kit.frame
    n = Vector(normal).normalized()
    x = Vector(up).cross(n).normalized()
    turn = Matrix((x,n.cross(x),n)).transposed().to_4x4()
    turn.translation = Vector(place)
    tray_kit.frame = base @ turn
    yield
    tray_kit.frame = base


def swept(rows, coat, n=28, power=.72):
    """Bar that bends in the plane of the second and third axes: rows of (y, z, half width, half depth)."""
    out = []
    for i,(y,z,a,b) in enumerate(rows):
        p, q = rows[max(i-1,0)], rows[min(i+1,len(rows)-1)]
        dy, dz = q[0]-p[0], q[1]-p[1]
        long = hypot(dy,dz)
        out.append([(u,y-v*dz/long,z+v*dy/long) for u,v,_ in oval(0,0,0,a,b,n,power)])
    solid(out,coat,True)


def cross(x, y, r=3.5, z=3, coat=None):
    """Pale cross-head screw on its washer, dirt in the recess."""
    turned(x,y,[(r+1.6,z),(r+.1,z+.55)],rim if (x+y*3)%7 < 4 else bright,12)
    loft([oval(x,y,z+d,q,q,10) for d,q in ((.3,r*1.02),(1.3,r*.86))],coat or (nickel if (x*5+y)%4 > 1 else bright))
    with local(x,y,z+1.36,(x*.7+y*1.3)):
        for a in (0,tau/4):
            with local(0,0,0,a):
                stroke(-r*.6,0,r*.6,0,0,r*.27,shroud)


def tiny(x, y, r=1.7, z=3, coat=None):
    """Small screw of an instrument."""
    loft([oval(x,y,z+d,q,q,8) for d,q in ((0,r),(1,r*.8))],bright if coat is None else coat)
    with local(x,y,z+1.05,x*.9+y):
        stroke(-r*.6,0,r*.6,0,0,r*.35,shroud)


def flake(p, n, u, a, b, coat):
    """Small irregular spot where the paint came off; `u` is the way the scuff runs."""
    p, n = Vector(p), Vector(n).normalized()
    u = Vector(u); u = (u-n*u.dot(n)).normalized()
    v = n.cross(u)
    ring = []
    for i in range(6):
        t = i*tau/6+dice.uniform(-.3,.3)
        k = dice.uniform(.55,1.15)
        ring.append(p+u*a*k*cos(t)+v*b*k*sin(t))
    plank(ring,coat)


def frayed(points, ways, normals, low, high, coat, lift=.12, step=4):
    """Bare metal along an edge, its border ragged: `ways` lead from the edge into the painted face."""
    rows, depth = [], low
    for i in range(len(points)-1):
        p, q = Vector(points[i]), Vector(points[i+1])
        count = max(1,round((q-p).length/step))
        for j in range(count+(i == len(points)-2)):
            k = j/count
            target = low+(high-low)*dice.random()**4
            depth = depth*.35+target*.65
            way = Vector(ways[i]).lerp(Vector(ways[i+1]),k).normalized()
            n = Vector(normals[i]).lerp(Vector(normals[i+1]),k).normalized()
            c = p.lerp(q,k)+n*lift
            rows.append((c,c+way*depth,n))
    for (a,b,n),(c,d,_) in zip(rows,rows[1:]):
        quad([a,b,d,c],coat,n)


def hexed(x, y, r=5, z=0, coat=None):
    turned(x,y,[(r*1.42,z),(r*1.3,z+1),(r*.8,z+1.05)],bright,9)
    loft([[(u,v,z+d) for u,v,_ in oval(x,y,0,q,q,6)] for d,q in ((1,r),(4.4,r*.88))],steel if coat is None else coat,False)


def rule(*points, w=.75, z=3.12):
    """Thin white line that groups the controls."""
    for (a,b),(c,d) in zip(points,points[1:]):
        long = hypot(c-a,d-b)/w*2
        ex, ey = (c-a)/long, (d-b)/long
        stroke(a-ex*.4,b-ey*.4,c+ex*.4,d+ey*.4,z,w,engraving)


def bracket(x0, x1, y, title, size=2.1, drop=5, z=3.12):
    """Line with a word in its gap and its ends turned down."""
    gap = len(title)*size*.52+1.6
    m = (x0+x1)/2
    rule((x0,y-drop),(x0,y),(m-gap,y),z=z)
    rule((m+gap,y),(x1,y),(x1,y-drop),z=z)
    say(m,y,title,size,z+.18)


def chips(points, z, n, coat=None):
    """Bare metal along the corners of a panel, in short uneven pieces."""
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1][:2], points[i][:2]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 5:
            continue
        k, d = dice.random()*.8, dice.uniform(1,7)/long
        nx, ny = -(b[1]-a[1])/long*.55, (b[0]-a[0])/long*.55
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.07,dice.uniform(.25,.6),coat or dice.choice((steel,worn,worn,rim)))


def scratches(x0, x1, y0, y1, n, z=3):
    """Hairlines of buckles and boots, light where they are fresh and dark where dirt filled them."""
    for _ in range(n):
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.uniform(-.9,.9), dice.uniform(1.5,9)
        stroke(x,y,x+long*cos(a),y+long*sin(a),z+.05,dice.uniform(.1,.2),dice.choice((worn,worn,rim)))


def cut(x0, x1, y0, y1, r=2.4):
    return pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,r,2)


@contextmanager
def desk(x0, x1, y0, y1, coat=None, holds=None, wear=10, z=3, inset=7.5):
    """Panel of a console. What follows is drawn in the frame of the aircraft, 3 mm being its face."""
    coat = shell if coat is None else coat
    with local(0,0,DECK):
        pts = cut(x0,x1,y0,y1)
        slab(pts,coat,z,z+2)
        chips(ccw(pts),z,round(wear*1.3))
        scratches(x0,x1,y0,y1,wear,z)
        for x,y in holds if holds is not None else [(x,y) for x in (x0+inset,x1-inset) for y in (y0+inset,y1-inset)]:
            cross(x,y,3.4,z)
        yield


# --- Controls -------------------------------------------------------------------------------------------
def tog(x, y, lean=1, side=0, live=None, k=1, z=3, tip='bat', nut=None, over=False):
    """Dark bat switch in a steel collar and nut, with the reddish dirt of its boot."""
    black_, steel_ = (caps,worn) if over else (black,steel) # Coats without a mark on what lies below.
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u*k,v*k,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((-.5,8.8),(1.7,8.8),(2.4,8))],(bright if (x+y)%3 > 1 else rim) if nut is None else nut,False)
    turned(x,y,[(6.7*k,z+2),(6.7*k,z+4),(4.5*k,z+4.6)],nickel,13)
    disk(x,y,z+2.9,4.7*k,.6,throat,12)
    disk(x,y,z+3.3,3.1*k,.5,caps,8)
    def lever_():
        loft([oval(0,0,h*k,r*k,r*k,8) for h,r in ((-1,1.7),(10,2.1))],steel_)
        if tip == 'wedge': # Arrowhead of the switches that must be told apart by touch.
            loft([[(u*k,v*k,h*k) for u,v in pts] for h,pts in ((10,((-3,-3),(3,-3),(3,3),(-3,3))),(17,((-3,-3),(3,-3),(3,3),(-3,3))))],black_,False)
            loft([[(u*q*k,v*q*k,h*k) for u,v in ((-8,-5.4),(8,-5.4),(8,2),(0,9),(-8,2))] for h,q in ((16.6,.96),(18,1),(23,.96),(26,.42))],black_,False)
        elif tip == 'flat':
            box(0,0,25*k,10*k,4.4*k,15*k,black_,1.3)
            stroke(-3.4*k,0,3.4*k,0,25.05*k,.5,worn)
        else:
            loft([oval(0,0,h*k,r*k,r*k,11) for h,r in ((9.4,2.9),(24.6,3.8),(26.2,2.8))],black_)
            turned(0,0,[(3.6*k,25*k),(2.8*k,26.3*k)],rim,11)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.30,'X'), local(0,0,0,side*.30,'Y'):
            lever_()


def dialled(x, y, degrees=0, r=9, h=15, live=None, z=3, nut=False, crown=None, line=True, at=()):
    """Black knob: a ribbed skirt that narrows, a plain crown and a white line over both."""
    for a_ in at:
        a = radians(a_)
        mark(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.6),y+cos(a)*(r+4.6),.7,z+.15)
    if nut:
        with local(x,y,0,.4):
            loft([[(u,v,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((-.5,r+4.2),(1.8,r+4.2),(2.4,r+3.4))],bright,False)
    disk(x,y,z+.7,r+1.3,1,shroud,24)
    def body():
        n = 14
        def star(q, d, deep):
            out = []
            for i in range(n):
                for part_,k in ((0,1),(.46,1),(.60,1-deep),(.86,1-deep)):
                    a = (i+part_)*tau/n
                    out.append((q*k*cos(a),q*k*sin(a),d))
            return out
        disk(0,0,h*.12,r*1.07,h*.12,black,24)
        loft([star(r*1.02,h*.11,.09),star(r*.90,h*.80,.08)],black,False)
        loft([oval(0,0,d,q,q,24) for d,q in ((h*.80,r*.90),(h*.95,r*.87),(h,r*.78))],black)
        if crown is not None:
            disk(0,0,h+.25,r*.76,.4,crown,26)
        else:
            turned(0,0,[(r*.875,h*.945),(r*.79,h*1.002)],rim,24)
        if line:
            stroke(0,0,0,r*.80,h+.34,1.15,ink)
            quad([(-.6,r*.885,h*.84),(-.6,r*1.045,h*.12),(.6,r*1.045,h*.12),(.6,r*.885,h*.84)],ink,(0,1,.2))
    if live:
        with part('Switch '+live,x,y,z+.7):
            body()
    else:
        with local(x,y,z+.7,-radians(degrees)):
            body()


def pointer(x, y, degrees=0, r=11, h=16, z=3, at=()):
    """Round skirt under a high bar with a point."""
    for a_ in at:
        a = radians(a_)
        mark(x+sin(a)*(r+2),y+cos(a)*(r+2),x+sin(a)*(r+4.6),y+cos(a)*(r+4.6),.7,z+.15)
    disk(x,y,z+.7,r+1.2,1,shroud,26)
    with local(x,y,z+.7,-radians(degrees)):
        loft([oval(0,0,d,q,q,30) for d,q in ((0,r),(h*.36,r*.98),(h*.46,r*.86))],black)
        w = r*.42
        pts = [(-w*.8,-r*1.02),(w*.8,-r*1.02),(w,r*.4),(0,r*1.24),(-w,r*.4)]
        loft([[(u*k,v*q,d) for u,v in pts] for d,k,q in ((h*.34,1.12,1.02),(h-1.6,.95,.98),(h,.74,.88))],black,False)
        stroke(0,-r*.2,0,r*1.0,h+.1,1.2,ink)


def twin(x, y, degrees=0, inner_=0, z=3, live=None, nut=False):
    """Two knobs on one axis."""
    def crown_():
        with local(0,0,8.4):
            loft([oval(0,0,d,q,q,28) for d,q in ((0,8),(1,8.2),(12,7),(13.4,6.2))],black)
            for i in range(14):
                a = i*tau/14
                tube([(8.1*cos(a),8.1*sin(a),1.6),(7.2*cos(a),7.2*sin(a),11)],.5,black,4)
            stroke(0,0,0,6.2,13.5,1.1,ink)
    if live:
        dialled(x,y,0,11.6,8.6,live=None,z=z,nut=nut,line=False)
        with part('Switch '+live,x,y,z+.7):
            crown_()
            quad([(-.6,10.4,7.4),(-.6,12.2,1.2),(.6,12.2,1.2),(.6,10.4,7.4)],ink,(0,1,.2))
            stroke(0,8.4,0,10.4,8.8,1.1,ink)
    else:
        dialled(x,y,degrees,11.6,8.6,z=z,nut=nut)
        with local(x,y,z+.7,-radians(inner_)):
            crown_()


def square(x, y, words=(), size=18, z=3, coat=None, lens=None, ring=2.4):
    """Square key in a rounded collar: a dark cap, its lit words, a bevel that catches the light."""
    coat = casting if coat is None else coat
    rows = []
    for d,k,r in ((-.5,ring,4),(3,ring,4),(4.4,ring-1,3.4),(4.3,.6,2.4),(1,.2,2)):
        rows.append([(u,v,z+d) for u,v in pill(x,y,size+k*2,size+k*2,r,3)])
    for a,b in zip(rows,rows[1:]):
        first, n = len(vertices), len(a)
        vertices.extend(frame_() @ Vector(p) for p in a+b)
        for i in range(n):
            j = (i+1)%n
            face((first+i,first+j,first+n+j,first+n+i),coat)
    disk(x,y,z+1.2,size*.68,.4,shroud,4)
    loft([[(u,v,z+d) for u,v in pill(x,y,size-1.2-k*2,size-1.2-k*2,1.6,2)] for d,k in ((.6,0),(3.6,0),(4.2,.7))],caps if lens is None else lens,False)
    for i,(word,coat_,s) in enumerate(words):
        say(x,y+((len(words)-1)/2-i)*s*1.8,word,s,z+4.34,coat_)


def cover(x, y, w=15, h=30, coat=None, turn=0, z=3, tall=15, stripes=False):
    """Hinged guard shut over a switch: cheeks, a bent lid, a lip for the finger and its spring."""
    coat = yellow if coat is None else coat
    with local(x,y,0,turn):
        slab(pill(0,0,w+5,h+4,2,2),casting,z+.9,1.4)
        side = [(h/2-1,z),(h/2+1,z+tall*.72),(h/2-3,z+tall*.94),(h/2-9,z+tall),(-h/2+5,z+tall*.92),(-h/2,z+tall*.6),(-h/2,z)]
        solid([[(d,a,b) for a,b in side] for d in (-w/2,w/2)],coat)
        solid([[(d,a,b) for a,b in ((h/2-1,z+tall*.62),(h/2+4,z+tall*.70),(h/2+4,z+tall*.80),(h/2-2,z+tall*.93))] for d in (-w/2+1,w/2-1)],coat)
        rod((-w/2-2,-h/2+2,z+tall*.42),(w/2+2,-h/2+2,z+tall*.42),2,bright,12)
        for i in range(5):
            rod((-w*.3+i*w*.14,-h/2-.2,z+tall*.42),(-w*.3+i*w*.14+1.2,-h/2-.2,z+tall*.42),2.6,steel,8)
        if stripes:
            tilt = atan2(tall*.08,h-14)
            with local(0,-2,z+tall*.963,tilt,'X'):
                hazard(0,0,w-.4,h-15.4,0,7)
            for s in (-1,1):
                for i in range(3):
                    v = -h*.3+i*h*.27
                    quad([(s*(w/2+.06),v,z+1),(s*(w/2+.06),v+4,z+1),(s*(w/2+.06),v+9,z+tall*.88),(s*(w/2+.06),v+5,z+tall*.88)],rubber,(s,0,0))
        for s in (-1,1):
            tube([(s*(w/2-.1),a,b+.1) for a,b in side[1:5]],.35,worn if not stripes else card_,5)


def tag(x, y, w, h, rows, z=0, size=1.95, dark=False):
    """Data plate with its small print and two rivets."""
    slab(pill(x,y,w,h,1.4,2),card_,z+1,1)
    if dark:
        slab(pill(x,y,w-1.6,h-1.6,1,2),caps,z+1.3,1)
    for i,word in enumerate(rows):
        say(x,y+((len(rows)-1)/2-i)*size*1.9,word,size,z+1.45,ink if dark else plate)
    for u in (-1,1):
        rivet(x+u*(w/2-2.4),y+h/2-2.4,z+1.3,1.1,steel,.4,6)


def patch(x, y, word, size=2.1, z=3):
    """White stencil whose letters are the paint below."""
    w = len(word)*size*.98+3
    box(x,y,z+.12,w,size*1.75,.2,card_)
    for _ in range(3): # The paint flaked at its rim.
        u = dice.uniform(-w/2,w/2-2)
        stroke(x+u,y+dice.choice((-1,1))*size*.8,x+u+dice.uniform(1,3),y+dice.choice((-1,1))*size*.8,z+.16,.5,shell)
    say(x,y,word,size,z+.2,plate)


# --- Walls ------------------------------------------------------------------------------------------------
LINE = ((1010,462),(440,462),(0,475),(-560,475))
HIGH = -338


def reach(y):
    """How far out the wall is: it follows the sill of the canopy."""
    for (b,q),(a,p) in zip(LINE,LINE[1:]):
        if y >= a:
            return p+(q-p)*(y-a)/(b-a)
    return LINE[-1][1]


@contextmanager
def wall(s, y, z, off=0):
    """Frame on a wall, its third axis inboard; forward is to the right of a pilot who looks left."""
    turn = atan2(reach(y-20)-reach(y+20),40)
    with local(s*(reach(y)-off),y,z,-s*(tau/4-turn)), local(0,0,0,tau/4,'X'):
        yield


@contextmanager
def inboard(s, y=0, z=0):
    """Frame on the inner face of a console, seen from the seat."""
    with local(s*EDGE,y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


def top(y):
    """Upper edge of the inner face: console, quarter panel, and the box ahead of it."""
    return DECK if y <= 548 else -655+(y-548)*203/84 if y < 623 else -474


for s in (-1,1):
    stops = [NOSE,800,652,548,440,330,220,110,0,-110,-220,-330,-440,BACK]
    for a,b in zip(stops,stops[1:]):
        p, q = reach(a), reach(b)
        quad([(s*p,a,-700),(s*q,b,-700),(s*q,b,HIGH),(s*p,a,HIGH)],wall_ if a <= 652 else inner,(-s,0,0))
        quad([(s*p,a,-1096),(s*q,b,-1096),(s*q,b,-700),(s*p,a,-700)],inner,(-s,0,0)) # Behind the faces toward the legs, whose seams stay dark.
        quad([(s*(p+16),a,-1096),(s*(q+16),b,-1096),(s*(q+16),b,HIGH),(s*(p+16),a,HIGH)],wall_,(s,0,0))
        quad([(s*(p-34),a,HIGH),(s*(q-34),b,HIGH),(s*(q+16),b,HIGH),(s*(p+16),a,HIGH)],inner,(0,0,1))
        quad([(s*(p-34),a,HIGH-3),(s*(q-34),b,HIGH-3),(s*(q+16),b,HIGH-3),(s*(p+16),a,HIGH-3)],inner,(0,0,-1))
        quad([(s*EDGE,a,-1096),(s*EDGE,b,-1096),(s*(q+16),b,-1096),(s*(p+16),a,-1096)],inner,(0,0,-1))
    # Ends of the box, ahead of the feet and behind the seat, with two skins.
    for y,sign in ((NOSE,1),(BACK-14,-1)):
        quad([(s*EDGE,y,-1096),(s*(reach(y)+16),y,-1096),(s*(reach(y)+16),y,HIGH if y < 0 else -474),(s*EDGE,y,HIGH if y < 0 else -474)],inner,(0,sign,0))
    quad([(s*EDGE,BACK,-1096),(s*reach(BACK),BACK,-1096),(s*reach(BACK),BACK,HIGH),(s*EDGE,BACK,HIGH)],wall_,(0,1,0))
    quad([(s*EDGE,NOSE-2,-1094),(s*(reach(NOSE)+16),NOSE-2,-1094),(s*(reach(NOSE)+16),NOSE-2,-474),(s*EDGE,NOSE-2,-474)],inner,(0,-1,0))
    quad([(s*EDGE,BACK,-1094),(s*EDGE,NOSE,-1094),(s*427,NOSE,-1094),(s*427,BACK,-1094)],inner,(0,0,1))
    quad([(s*EDGE,BACK,HIGH),(s*(reach(BACK)+16),BACK,HIGH),(s*(reach(BACK)+16),BACK-14,HIGH),(s*EDGE,BACK-14,HIGH)],inner,(0,0,1))
    quad([(s*EDGE,BACK,-1096),(s*EDGE,BACK,HIGH),(s*EDGE,BACK-14,HIGH),(s*EDGE,BACK-14,-1096)],inner,(-s,0,0))

# --- Beds, and the faces toward the legs -------------------------------------------------------------------
for s in (-1,1):
    stops = [600,440,220,0,-165,REAR,BACK]
    for a,b in zip(stops,stops[1:]):
        quad([(s*EDGE,a,DECK),(s*EDGE,b,DECK),(s*reach(b),b,DECK),(s*reach(a),a,DECK)],shroud,(0,0,1))
    # Turned edge of the console, rubbed by legs and sleeves.
    lo, hi = sorted((s*EDGE,s*(EDGE+1.6)))
    box((lo+hi)/2,(REAR+548)/2,DECK+2.4,hi-lo,548-REAR,5,shell,.5)
    for _ in range(70):
        y = dice.uniform(REAR,FRONT-14)
        stroke(s*(EDGE+.7),y,s*(EDGE+.7),y+dice.uniform(1.5,16),DECK+2.46,dice.uniform(.3,1),dice.choice((worn,steel,worn,rim)))
    stops = [NOSE,850,700,623,590,548,440,330,250,110,0,-110,-220,REAR,-440,BACK]
    for a,b in zip(stops,stops[1:]):
        ta, tb = top(a), top(b)
        quad([(s*EDGE,a,FLOOR-16),(s*EDGE,b,FLOOR-16),(s*EDGE,b,tb),(s*EDGE,a,ta)],shell if b >= 250 else wall_,(-s,0,0))
    quad([(s*EDGE,650,-474),(s*EDGE,NOSE,-474),(s*(reach(NOSE)+16),NOSE,-474),(s*(reach(650)+16),650,-474)],inner,(0,0,1))
    quad([(s*EDGE,622.4,-474),(s*EDGE,650,-474),(s*478,650,-474),(s*478,622.4,-474)],quarter,(0,0,1))
    with inboard(s):
        g = lambda y: -s*y
        # Beads pressed into the sheet beside the shins, long and upright.
        for i in range(6):
            y = 600+i*66
            hi_, lo_ = -520, -1000
            row = []
            for k,q in ((0,.2),(.012,.75),(.03,1),(.97,1),(.988,.75),(1,.2)):
                row.append([(g(y)+9*q*cos(t*tau/10),lo_+(hi_-lo_)*k,4.6*q*sin(t*tau/10)) for t in range(6)])
            solid(row,bead,True)
        for y in (560,640,980):
            for i in range(11):
                rivet(g(y),-560-i*46 if y > 560 else -690-i*36,0,2.8,(bright,shell,rim)[i*3%5%3],1.2)
        for i in range(18):
            rivet(g(262+i*17),DECK-12,0,2.5,bright if i%3 else rim,1.1)
        for i in range(12):
            rivet(g(664+i*29),-488,0,2.6,bright if i%4 else shell,1.1)
        # Cover over the linkage of the throttles, or of the air valves, held by a dozen screws.
        slab(pill(g(402),-800,232,196,10,4),shell,2.6,3); chips(ccw(pill(g(402),-800,232,196,10,4)),2.6,40)
        for i in range(5):
            for q in (-708,-892):
                cross(g(298+i*52),q,3.2,2.6)
        for q in (-770,-830):
            for y in (298,506):
                cross(g(y),q,3.2,2.6)
        for i in range(4):
            for j in range(2):
                slab(pill(g(360+i*28),-770-j*42,8,34,3.6,3),shroud,3,.6)
        tag(g(402),-862,64,17,('ACCESS '+('LH' if s < 0 else 'RH')+' 214','TORQUE 4 NM'),2.6,2.1)
        slab(pill(g(330),-985,150,110,7,3),shell,2.2,2.4)
        for a in (-1,1):
            for b in (-1,1):
                cross(g(330)+a*66,-985+b*46,3.2,2.2)
        # Darker sheet beside the seat, with stiffeners and a loom.
        for y in (190,60,-70,-200,-330,-460):
            solid([[(g(y)+u,z,h) for u,h in ((-13,0),(-13,1.4),(-6,1.4),(-4,7),(4,7),(6,1.4),(13,1.4),(13,0))] for z in (FLOOR,DECK-26)],wall_)
            for i in range(8 if y > 0 else 3):
                for u in (-9.6,9.6):
                    rivet(g(y)+u,DECK-44-i*46,1.4,2.3,bright if (i*3+y)%7 == 0 else wall_,1)
        for i in range(24):
            rivet(g(236-i*33),DECK-13,0,2.5,bright if i%3 else rim,1.1,6)
        bundle([(g(244),-712,5),(g(120),-706,7),(g(-20),-714,7),(g(-170),-706,7),(g(-330),-712,7),(g(-540),-706,7)],5,1.9,[rubber,rubber,casting,rubber],10,3)
        for y in (150,20,-110,-240,-370):
            box(g(y),-710,9,10,24,8,casting,2)
    # Shoulder of the box: a rounded corner of bare, rubbed enamel.
    tube([(s*(EDGE+2.6),546.6,-660),(s*(EDGE+2.6),622,-477)],2.7,quarter,8)
    a, b = Vector((s*(EDGE+.4),547,-656)), Vector((s*(EDGE+.4),621.4,-477))
    for _ in range(22):
        k = dice.random()*.93
        tube([a.lerp(b,k),a.lerp(b,min(1,k+dice.uniform(.01,.07)))],dice.uniform(.5,.9),dice.choice((worn,steel,worn)),5)

# --- Quarter panels -------------------------------------------------------------------------------------------
TILT = atan2(84,203)


@contextmanager
def front(s):
    """Board that leans back under the instrument panel, 200 wide; it goes from -110 to 85 along the slope."""
    with local(s*345,590,-553.5), local(0,0,0,tau/4-TILT,'X'):
        yield


def vent(x, y):
    """Round air outlet: a cast ring with four ears, steps down to a disc with a half-moon flap."""
    R = 34
    for i in range(4):
        a = tau/8+i*tau/4
        c, d = cos(a), sin(a)
        ear = [(x+c*u-d*v,y+d*u+c*v) for u,v in rounded([(R-9,-13),(R+7,-7),(R+15,-4),(R+15,4),(R+7,7),(R-9,13)],4,3)]
        slab(ear,black,4.6,4.6)
        hexed(x+c*(R+8.6),y+d*(R+8.6),3.6,4.4,nickel)
    turned(x,y,[(R+3,-.5),(R+3,7),(R+2,8.6),(R-3,9),(R-4.4,6.4),(R-7.6,6),(R-8.2,7.2),(R-10,7.4),(R-11.2,3.6)],black,40)
    disk(x,y,3.6,R-11,.4,black,24)
    turned(x,y,[(R+2.9,7.2),(R+1.4,8.85)],rim,40)
    r = R-12.4
    pts = [(x+r*cos(t),y+r*sin(t)) for t in [-2.44+i*(tau/2)/20 for i in range(21)]]
    slab(pts,plate,6.2,3)
    pts = [(x+r*cos(t),y+r*sin(t)) for t in [.70+i*(tau/2)/20 for i in range(21)]]
    slab(pts,caps,4.6,1.4)
    tube([(x+(r+.6)*cos(-2.44),y+(r+.6)*sin(-2.44),6.4),(x+(r+.6)*cos(.70),y+(r+.6)*sin(.70),6.4)],.5,worn,5)
    with local(x,y,0,.70):
        say(2,-8.6,'OPEN',2.5,6.4,ivory)
    disk(x-3,y+12,5.6,2.2,1.6,rim,12)
    for _ in range(18): # Black rubbed off the ring.
        t = dice.random()*tau
        flake((x+(R+.6)*cos(t),y+(R+.6)*sin(t),8.95),(0,0,1),(-sin(t),cos(t),0),dice.uniform(.6,2.4),dice.uniform(.25,.5),dice.choice((worn,rim,rim)))


for s in (-1,1):
    with front(s):
        pts = pill(0,-12.4,200,195.2,1.5,2)
        slab(pts,quarter,0,5)
        chips(ccw(pts),0,40); scratches(-100,100,8,84,12,0)
        # Dark filler as far as the wall, held by its own bolts, and the fillet at the foot of the board.
        lo, hi = sorted((s*98,s*134))
        quad([(lo,-116,-2),(hi,-116,-2),(hi,85,-2),(lo,85,-2)],enamel,(0,0,1))
        for v in (-80,-20,40):
            hexed(s*107,v,3,-2,nickel)
        quad([(-100,-116.5,1.4),(100,-116.5,1.4),(100,-108,-.4),(-100,-108,-.4)],quarter,(0,0,1))
        for u,v in ((-s*93,79),(s*92,78),(s*92,17)):
            cross(u,v,3.2,0)
        tag(s*62,66,44,17,('PANEL ASSY '+('LH' if s < 0 else 'RH'),'SER 0'+('417' if s < 0 else '422')),0,2)
        for i in range(3): # Louvres outboard of the outlet.
            box(s*64,45-i*8,1.2,30,3.6,1.2,rim,1.6); stroke(s*64-13,43.4-i*8,s*64+13,43.4-i*8,1.25,1,shroud)

# Left: jettison, landing gear, landing light.
F = 4 # Face of the panels fixed on the boards.
with front(-1):
    vent(47,47)
    outline = [(-97,-106),(70,-106),(74,-97),(84,-92),(97,-92),(97,1),(-18,1),(-40,9),(-97,9)]
    well = rounded([(45,-90),(85,-90),(85,-4),(45,-4)],7,4)
    holed(outline,[well],shell,F,4.4)
    chips(ccw(outline),F,40); chips(ccw(well)[::-1],F,16); scratches(-97,40,-104,0,16,F)
    tube([(u,v,F) for u,v in ccw(outline)+ccw(outline)[:1]],.5,rim,5)
    for u,v in ((-90,1),(-90,-99),(38,-5),(38,-99),(-8,-99),(91,-6)):
        cross(u,v,3,F)
    cross(90,-101,3.8,0)

    hazard(-34,-16,44,29,F,8); chips(ccw(pill(-34,-16,44,29,1)),F+.8,12,shell)
    square(-34,-16,(('EMGY',ink,2),('JETT',ink,2)),15.4,F+.4,ivory)
    turned(-34,-16,[(7,F+4.62),(6.4,F+4.7)],orange,4)
    say(-73,-12,'EMGY\nJETT',2.3,F+.2)
    bracket(-44,24,-36.4,'SEL JETT',2.1,4,F+.1)
    say(-24,-42,'PROG',2,F+.2); say(-24,-67.6,'TANKS',2,F+.2)
    dialled(-24,-54.6,20,5.8,12,z=F,nut=True)
    square(9,-55,(('JETT',jett,3),),16,F,ivory)
    # Friction of the throttles, at the edge.
    say(-76,-30,'THROTTLE\nFRICTION',2,F+.2)
    pointer(-76,-51,-40,8,12,F,(-60,0,60)); say(-91,-45,'LOW',2,F+.2); say(-61,-45,'HIGH',2,F+.2)
    # Striped lever of the emergency lowering.
    say(-55,-71,'EMGY GEAR',2.1,F+.2)
    slab(pill(-55,-88,15,29,3,3),caps,F+.4,1); slab(pill(-55,-88,8,24,3,3),shroud,F+.6,1)
    for v,word in ((-79,'RSET'),(-88,'NORM'),(-97,'DOWN')):
        say(-36,v,word,2,F+.2); mark(-46,v,-43.4,v,.7,F+.1)
    with local(-55,-85,F-4), local(0,0,0,.30,'X'):
        rod((0,0,0),(0,0,22),2.8,worn,12)
        rows = [((-5.6,-3),(5.6,-3),(5.6,4),(-5.6,4),14),((-6.6,-4),(6.6,-4),(6.6,5),(-6.6,5),18),((-6.6,-4),(6.6,-4),(6.6,5),(-6.6,5),42),((-5.4,-3),(5.4,-3),(5.4,4),(-5.4,4),44)]
        loft([[(u,v,r[4]) for u,v in r[:4]] for r in rows],yellow,False)
        for side,at in ((1,-4.06),(-1,5.06)): # Bars that climb round the lever.
            for i in range(4):
                h = 17+i*7
                quad([(u,at,min(42,max(18,h+d))) for u,d in ((-6.6,0),(6.6,4.6),(6.6,8),(-6.6,3.4))],rubber,(0,-side,0))
        for i in range(4):
            h = 17+i*7
            for q in (-1,1):
                quad([(q*6.66,v,min(42,max(18,h+d+(4.6 if q > 0 else 0)))) for v,d in ((-4,0),(5,0),(5,3.4),(-4,3.4))],rubber,(q,0,0))
        quad([(-5.4,-3,44.06),(0,-3,44.06),(3,4,44.06),(-2.4,4,44.06)],rubber,(0,0,1))
    say(20,-71.6,'LAND',2,F+.2); say(35,-84.6,'OFF',2,F+.2); say(20,-101,'TAXI',2,F+.2)
    tog(20,-85,0,z=F,k=.92,over=True)

    # Landing gear: a board set into the panel, three lights, and the handle on its ball.
    for u,v in ((51,-26),(79,-26),(51,-82),(79,-82)):
        cross(u,v,2.6,0)
    slab(pill(65,-13,38,13.6,5,4),ivory,6.4,7)
    for i in (-1,1):
        mark(65+i*6.2,-18.8,65+i*6.2,-7.2,.6,6.5)
    for i in range(3):
        u = 53+i*12
        turned(u,-13,[(4.4,6.4),(4.2,7.3),(3.4,7.4)],worn,18)
        loft([oval(u,-13,d,q,q,18) for d,q in ((6,3.5),(7.6,3.4),(8.8,2.5),(9.3,1.1))],led)
    say(91.5,-35,'UP',2.1,F+.2); say(91.2,-66,'DOWN',2,F+.2)
    turned(65,-46,[(21,0),(21,2.6),(20,4),(18.8,4.2),(18,2)],casting,40)
    with part('Handle GEAR',65,-46,1):
        ball = [(18.4*cos(t),18.4*sin(t)) for t in [-.35+i*1.62/11 for i in range(12)]]
        loft([oval(0,0,d,q,q,36) for q,d in ball],casting)
        turned(0,0,[(12.4,13.8),(12.6,16),(11.4,18),(10,18.6)],rack_,30)
        # Arm that comes out of the ball and folds down into a flat paddle.
        rows = finer([(0,14,9,9),(0,24,7.4,7),(-1,33,7.6,6.6),(-7,41,8.8,6),(-17,45.6,10,5.6),(-30,47,10.6,5.2),(-42,46,10.4,4.8),(-47,45.4,8.6,3.4)],4)
        swept(rows,rack_,30,.62)
        with local(0,-25,52.0), local(0,0,0,.02,'X'):
            slab(pill(0,0,12,15,3,3),caps,.7,1.6)
            loft([[(u,v,d) for u,v in pill(0,0,9-q*2,12-q*2,2.4,3)] for d,q in ((.3,0),(1.1,0),(1.6,.8))],unsafe)
            tiny(0,-13.4,1.9,-.6)
        for _ in range(12):
            t = dice.choice((-1,1))
            v = dice.uniform(-40,-10)
            flake((t*dice.uniform(8.6,9.3),v,51.4),(t*.5,0,1),(0,1,0),dice.uniform(.6,2),dice.uniform(.3,.6),worn)

# Right: warning panel, its two keys, and two switches at the edge.
with front(1):
    vent(-48,47)
    outline = [(-97,-108),(97,-108),(97,-4),(74,10),(-97,10)]
    slab(outline,shell,3,3); chips(ccw(outline),3,30)
    for u,v in ((90,-100),(90,-9),(72,-101)):
        cross(u,v,3,3)
    W, H, X, Y = 128, 104, -28, -49.4
    frame_box = [(-96.4,-106.6),(66,-106.6),(66,8),(-96.4,8)]
    glass_ = pill(X,Y,W+1.6,H+1.6,1.4,2)
    holed(frame_box,[glass_],quarter,8.6,5.4,caps)
    chips(ccw(frame_box),8.6,34); tube([(u,v,8.5) for u,v in frame_box+frame_box[:1]],.6,rim,5)
    tube([(u,v,8.6) for u,v in glass_+glass_[:1]],.45,rim,5)
    screen('DWP',X,Y,5.2,W,H,shroud)
    for i in range(5):
        for v in (5.4,-104.4):
            tiny(-90+i*31,v,1.5,8.6)
    for v in (-20,-49,-78):
        tiny(-94.2,v,1.4,8.6); tiny(62.6,v+10,1.6,8.6)
    for v in (-10,-22): # Two blank rubber plugs above the keys.
        loft([oval(51,v,d,r,r,16) for d,r in ((8,3.4),(9.6,3.2),(10.2,2.2))],caps)
    square(51,-61,(('REV',rev,2.9),),14.6,8.2,caps,ring=1.8)
    square(51,-85,(('AGE',age,2.9),),14.6,8.2,caps,ring=1.8)
    say(51,-98.6,'DWP',2,8.8)
    say(82,-14,'HEA SBY\nAUTO',2,3.2); tog(80,-31,1,k=.86); say(91.6,-31,'RFI',2,3.2); say(80,-45,'OFF',2,3.2)
    say(82,-59,'ECS\nNORM',2,3.2); tog(80,-76,1,k=.86,over=True); say(80,-90,'LSP',2,3.2)

# --- Left console: quadrant and the strip beside it -------------------------------------------------------------
PIVOT, HUB = 330, -805 # The throttles turn far below the console.
SLOTS = {'L': -387, 'R': -330}
for name,x0,x1 in (('L',-411,-354),('R',-352,-299)):
    x = SLOTS[name]
    with local(0,0,DECK):
        hole = pill(x,334,17,224,1.6,2)
        pts = cut(x0,x1,192,545)
        holed(pts,[pill(x,334,24,232,2,2)],shell,3,5)
        chips(ccw(pts),3,34); scratches(x0,x1,200,540,12,3)
        tube([(u,v,2.8) for u,v in ccw(pts)+ccw(pts)[:1]],.5,rim,5)
        # Dark frame of the slot, let into the plate, and the bristles that close it.
        holed(pill(x,334,24,232,2,2),[hole],casting,3.6,3.6)
        chips(pill(x,334,24,232,2,2),3.6,22,rim); chips(ccw(hole)[::-1],3.6,14)
        quad([(x-10,220,.3),(x+10,220,.3),(x+10,448,.3),(x-10,448,.3)],sleeve,(0,0,1))
        for i in range(160):
            y = 222.6+i*1.4
            for side in (-1,1):
                a, b = x+side*8.4, x+side*dice.uniform(-1.4,.2)
                stroke(a,y,b,y+dice.uniform(-.7,.7),dice.uniform(.6,1.3),dice.uniform(1,1.4),dice.choice((bristle,bristle,bristle,tuft,tuft,sleeve)))
        for i in range(8):
            y = 236+i*28
            quad([(x-8.8,y,1.5),(x+8.8,y,1.5),(x+8.8,y+.9,1.5),(x-8.8,y+.9,1.5)],sleeve,(0,0,1))
        for u,v in ((x0+7,201),(x1-7,201),(x0+7,536),(x1-7,536)):
            cross(u,v,3.6,3)
        for v in (252,330,416):
            tiny(x-15.6,v,1.7,3)
        for v,word in ((421,'MAX RH'),(383,'MIN RH'),(376.4,'MAX DRY'),(262,'IDLE'),(236,'HP SHUT')):
            patch(x1-9.6 if name == 'R' else x1-11,v,word,2)
        stroke(x+12.6,379.7,x1-3,379.7,3.24,.5,card_)
        with local(x0+(6 if name == 'L' else 5.4),470,0,tau/4):
            say(0,0,'ENGINE '+name,2,3.2)

with desk(-297,-247,192,545,wear=14,holds=[(-289,537),(-255,537),(-289,200),(-255,200),(-283,424),(-261,372)]):
    hazard(-272,506,49,33,3,9)
    chips(ccw(cut(-296,-248,490,522)),3.8,16,shell)
    say(-258,514,'NORM',2.1,3.95,card_); say(-258,497,'REV',2.1,3.95,card_)
    say(-272,527,'HP COCK',2.1)
    tog(-275,505,.8,z=3.8,tip='wedge')
    say(-272,478,'ALT',2.1); tog(-272,460,1); say(-272,444,'REV',2.1)
    say(-272,421,'FCS',2.1); square(-274,403,(),13,3,casting,filter_,2); say(-256.6,403,'RSET',2)
    loft([[(u,v,7.4+d) for u,v in pill(-274,403,7,7,1,2)] for d in (0,.5)],filter_)
    say(-272,385,'PARK BRAKE',2.1); tog(-272,366,0,live='BRAKE'); say(-272,349.6,'OFF',2.1)
    rule((-294,340),(-250,340))
    # Rocker in its black box on the inner edge.
    loft([[(u,v,3+d) for u,v in ((-292,270),(-248,270),(-248,334),(-292,334))] for d in (-1,.8)],plate,False)
    loft([[(u,v,h) for u,v in rounded([(-268,272),(-248,272),(-248,332),(-268,332)],2,2)] for h in (3,12.4,13.4)],black,False)
    for i in range(9):
        a = -1+i*.25
        box(-258,316+i*2.6-10,18.6-abs(a)*2.4,15,1.7,4.6,caps,.3)
    box(-258,316.4,15.6,16.4,27,3,black,2)
    chips(ccw(cut(-268,-248,272,332)),13.4,20,worn)
    say(-280,323,'MAIN',2.1,4); say(-280,281,'REV',2.1,4)
    mark(-280,288,-280,316,1.2,4)
    for v,q in ((288,1),(316,-1)):
        quad([(-283,v+q*4,3.99),(-277,v+q*4,3.99),(-280,v-q*2,3.99)],engraving,(0,0,1))
    say(-272,260,'LIVE',2.1); tog(-272,241,0,live='ARM'); say(-257,241,'SAFE',2.1); say(-272,224.4,'TRAIN',2.1)
    say(-272,211,'MASTER ARM',2)

# --- Left console: fuel, data link, radios ---------------------------------------------------------------------------
SPLIT = -331
with desk(-411,-247,-62,189,wear=30,holds=[(-403,181),(SPLIT,182),(-290,182),(-254,182),(-254,82),(-403,86),(-403,-54),(SPLIT,-54),(-254,-54),(-254,-18)]):
    rule((SPLIT,172),(SPLIT,-44)); rule((-410,112),(SPLIT,112)); rule((-410,2),(SPLIT,2))
    rule((SPLIT,34),(-248,34)); rule((SPLIT,-24),(-248,-24))
    for u,v in ((-300,82),(-262,134),(-342,176),(-398,10),(-262,-44)):
        tiny(u,v,2.2,3)
    # Fuel cocks, the nearest one under a grey guard.
    cover(-397,146,14,32,rack_); say(-396,170,'EMGY',2)
    say(-370,170,'LOW\nFUEL',2); tog(-370,146,1); say(-370,128,'SHUT',2)
    say(-345,170,'HP\nFUEL',2); tog(-345,146,1,tip='wedge'); say(-345,128,'SHUT',2)
    # Data link and missile tone.
    bracket(-320,-280,172,'MIDS')
    say(-320,164,'A',2.1); dialled(-316,150,-125,7.8,15,nut=True,crown=rim); say(-285,164,'B',2.1); dialled(-289,150,-125,7.8,15,nut=True,crown=rim)
    say(-259,170,'MSSL',2.1); dialled(-261,150,15,9.4,16,crown=nickel,nut=True); say(-261,130,'TB',2.1)
    for u,v,w,word in ((-303,130,14,'TAC'),(-303,123,20,'MLS')):
        rule((u-w/2,v-3),(u+w/2,v-3),(u+w/2,v+3),(u-w/2,v+3),(u-w/2,v-3),w=.5); say(u,v,word,2,3.2)
    twin(-305,102,-20,-8,nut=True); say(-268,120,'I/C',2.1); dialled(-268,102,10,8.4,15,nut=True,crown=rim)
    say(-319,74,'PTT',2.1)
    box(-319,55,3.6,15,26,1,shroud,2)
    with local(-319,55,5), local(0,0,0,-.14,'X'):
        loft([[(u,v,d) for u,v in pill(0,0,12-q,21-q,2,3)] for d,q in ((0,0),(8,0),(9.6,1.6))],casting,False)
        for i in range(9):
            box(0,-8+i*2,10.7,10.4,1,1.4,rack_,.2)
    for v,word in ((64,'RAD 1'),(55,'BOTH'),(46,'RAD 2')):
        say(-300,v,word,2)
    bracket(-290,-250,77,'AMP')
    say(-282,71,'NORM',2); tog(-281,55,1); say(-281,39.6,'REV',2)
    say(-258,71,'PARK',2); tog(-257,55,.4,tip='wedge'); say(-257,39.6,'OFF',2)
    # Trim, intakes, canopy.
    say(-381,104,'YAW TRIM',2.1)
    slab(pill(-381,82,40,22,3,3),casting,4.4,2); slab(pill(-385,82,22,15,3,3),shroud,4.8,1)
    box(-385,82,9,18,12,5,casting)
    for i in range(8):
        box(-393+i*2.3,82,10.4,1.2,11,2,rack_,.2)
    hexed(-367,82,2.6,4.4); say(-404,82,'L',2); say(-357,82,'R',2)
    say(-345,104,'NWS',2.1); tog(-344,85,0,k=.92); say(-344,69,'OFF',2)
    rule((-410,62),(SPLIT,62)); say(-392,55,'INTAKE',2.1)
    tog(-396,33,1); say(-378,41,'AUTO',2.1); say(-378,26,'OPEN',2.1); mark(-386,41,-384,41); mark(-386,26,-384,26)
    cover(-349,33,16,34,yellow); say(-349,9,'EMGY',2)
    say(-394,-6,'CANOPY',2.1)
    box(-394,-28,4,19,28,1.4,shroud,2); tube([(u,v,4) for u,v in pill(-394,-28,20,29,3,3)+pill(-394,-28,20,29,3,3)[:1]],.8,rim,6)
    with local(-394,-28,3), local(0,0,0,.16,'X'):
        loft([[(u,v,d) for u,v in pill(0,0,14-q,23-q,2,3)] for d,q in ((0,0),(7,0),(8.4,1.4))],black,False)
        for v in (-7,7):
            for i in range(3):
                stroke(-4,v-2+i*2,4,v-2+i*2,8.5,.6,rim)
    say(-373,-18,'OPEN',2); say(-372,-38,'CLOSE',2)
    say(-347,-8,'SEAL',2.1); tog(-347,-27,1); say(-347,-44,'TEST',2)
    # Striped guard over the eraser of the secure data.
    say(-300,27,'SECURE DATA ERASE',2.1)
    hazard(-303,3,42,30,3,8); cover(-303,2,15,26,yellow,0,3.6,14,True)
    say(-264,20,'SEAT',2.1); tog(-264,2,0,tip='flat'); say(-264,-14,'DOWN',2)
    bracket(-322,-280,-30,'TEL MIC')
    for u in (-316,-296):
        turned(u,-44,[(7,3),(7,4.6),(5.6,5.4),(4,5.2),(3.8,2)],bright,22); disk(u,-44,3.5,3.9,.4,shroud,16)

with desk(-411,-247,-196,-65,wear=26,holds=[(-403,-73),(-331,-73),(-255,-73),(-403,-188),(-331,-188),(-255,-188)]):
    # Hinged door of the ground crew's connector, with two quarter-turn latches.
    slab(pill(-368,-130,76,92,5,3),rack_,5,2.4); chips(ccw(pill(-368,-130,76,92,5,3)),5,26)
    for v in (-100,-160):
        turned(-400,v,[(7,5),(6.6,6),(.1,6.2)],bright,20); box(-400,v,7.4,2.4,11,1.6,steel,.4)
    rod((-330.6,-172,6),(-330.6,-88,6),2.6,bright,12)
    for i in range(5):
        rod((-330.6,-168+i*17,6),(-330.6,-160+i*17,6),3.2,rack_,12)
    say(-364,-112,'EXT INTERCOM',2.4,5.2); say(-364,-120,'28 V DC - 115 V 400 HZ',2,5.2); tag(-362,-142,46,17,('CLOSE BEFORE FLIGHT','REF 214-11'),5,2)
    # Connector of the anti-g suit, with its spring flap.
    turned(-287,-128,[(29,3),(29,5),(27.4,6.4),(24,6.4),(23,4)],casting,44)
    for i in range(6):
        a = i*tau/6+.3
        hexed(-287+26*cos(a),-128+26*sin(a),2.2,6)
    turned(-287,-128,[(21,3),(21,14),(20,15.4),(17.4,15.4),(16.8,12),(16.6,4)],bright,40)
    loft([oval(-287,-128,d,r,r,32) for d,r in ((5,16.4),(11,16.4),(12,15.4))],black)
    box(-287,-128,13.6,5,24,2,rim,1); say(-287,-91,'ANTI-G',2.2); say(-287,-165,'PRESS TO TEST',2)
with desk(-411,-247,REAR,-199,wear=34,holds=[(-403,-207),(-331,-207),(-255,-207),(-403,-322),(-331,-322),(-255,-322)]):
    say(-329,-240,'NO STEP',3.6,3.2,card_)
    for _ in range(16):
        stroke(*(p := (dice.uniform(-380,-290),dice.uniform(-300,-230))),p[0]+dice.uniform(4,20),p[1]+dice.uniform(-6,6),3.08,dice.uniform(.2,.6),dice.choice((worn,rim)))
corrugated([(-287,-128,-644),(-289,-146,-618),(-300,-190,-612),(-322,-250,-630),(-340,-318,-628),(-352,-400,-640)],14,caps)
tube([(-288.6,-142,-622),(-289.6,-150,-617.4)],15.4,yellow,24)

# --- Throttles ----------------------------------------------------------------------------------------------------------
def shell_(x0, x1, rows, coat=None, n=44):
    """Moulded body across the hand. `rows` are (place from 0 to 1, size, shift fore and aft, shift up)."""
    out = []
    for k,q,dy,dz in rows:
        ring_ = []
        for i in range(n):
            t = i*tau/n
            c, s_ = cos(t), sin(t)
            # Fat drum toward the pilot, flatter ahead and cut nearly level below.
            y = (37 if c < 0 else 33)*abs(c)**.84*(1 if c > 0 else -1)
            z = (33 if s_ > 0 else 23)*abs(s_)**(.86 if s_ > 0 else .6)*(1 if s_ > 0 else -1)
            y -= 4*max(0,s_)**2
            ring_.append((x0+(x1-x0)*k,y*q+dy,z*q+dz))
        out.append(ring_)
    solid(out,caps if coat is None else coat,True)
    return out


def rubbed(rows, picks, coat=None):
    """Wear along an outline of a moulded body."""
    for row,first,count,r in picks:
        ring_ = rows[row]
        tube([Vector(ring_[(first+i)%len(ring_)]) for i in range(count)],r,coat or rim,5)


HAND = 230
for name,x0,x1 in (('L',-399,-347),('R',-345,-293)):
    mid = (x0+x1)/2
    with part('Throttle '+name,mid,PIVOT,HUB):
        to = SLOTS[name]-mid
        # Arm out of the slot, and the pale finger lift that hangs behind it.
        solid([[(to+u,v,h) for u,v in pill(0,0,9,l,2,3)] for h,l in ((128,26),(152,26),(196,20),(214,18))],rack_)
        for v in (-6,6):
            rod((to-5.4,v,176),(to+5.4,v,176),3,steel,10)
        with local(to+4,-36,HAND-26):
            loft([oval(0,0,d,a,b,24,.8) for d,a,b in ((-9,4.6,5.4),(-8,5.6,6.4),(3,6.4,7.4),(9,7,9),(12,6,8))],lift_)
            solid([[(u,v,d) for u,v in pill(-9,3,24-q,15-q,3,3)] for d,q in ((1.4,3),(2.6,0),(5.4,0),(6.6,2))],lift_)
            rod((0,0,-14),(0,0,-9),1.6,worn,10); tiny(-1,-1,2,12)
        with local(0,0,HAND):
            hw = (x1-x0)/2
            if name == 'L':
                rows = finer([(0,.60,2,1),(.03,.74,2,1),(.10,.84,1,0),(.35,.90,0,0),(.75,.985,0,0),(.96,1,0,0),(1,.975,0,0)],3)
            else:
                rows = finer([(0,.975,0,0),(.04,1,0,0),(.30,1.0,0,0),(.62,.985,0,0),(.84,.94,0,0),(.95,.83,1,0),(1,.64,2,1)],3)
            body = shell_(-hw,hw,rows)
            seam = len(body)-1 if name == 'L' else 0
            rubbed(body,[(seam,4,6,.5),(seam,13,4,.45),(seam,19,5,.55),(seam-3 if name == 'L' else 3,10,3,.4)])
            for _ in range(30): # Black worn through where the palm and the ring strike.
                j, i = dice.randrange(3,len(body)-4), dice.randrange(4,25)
                p, q, w = (Vector(v) for v in (body[j][i],body[j][i+1],body[j+1][i]))
                n = (q-p).cross(w-p)
                n = n if n.dot(p-Vector((0,0,-4))) > 0 else -n
                near = abs(j-seam) < 7
                flake(p.lerp(q,dice.random()).lerp(w,dice.random())+n.normalized()*.3,n,(1,dice.uniform(-.6,.6),0),dice.uniform(.4,1.6 if near else .9),dice.uniform(.25,.55),dice.choice((worn,rack_,rack_)))
            # Bar ahead of the drum, where the fingers curl.
            bar_ = [(-hw+(8 if name == 'L' else 0),9),(-hw+(9 if name == 'L' else 0),11.6),(-hw+14,13.4),(hw-14,13.4),(hw-(9 if name == 'R' else 0),12.6),(hw-(8 if name == 'R' else 0),10)]
            solid([[(u,38+r*1.15*cos(t),7+r*sin(t)) for t in [i*tau/30 for i in range(30)]] for u,r in bar_],caps,True)
            solid([[(u,v,h) for v,h in ((14,-15),(42,-7),(44,4),(18,14))] for u in (-hw+(12 if name == 'L' else .4),hw-(12 if name == 'R' else .4))],caps)
            for u in ((-hw+16,hw-8) if name == 'L' else (-hw+8,)):
                turned_ = [(u,38+15.6*cos(t),7+13.7*sin(t)) for t in [-.4+i*.24 for i in range(14)]]
                tube(turned_,.7,shroud,6)
            # Screws of the two halves.
            for u,v,h,tilt in ((-hw+15,-31,13,1.0),(hw-15,-31,13,1.0)):
                with local(u,v,h), local(0,0,0,tilt,'X'):
                    disk(0,0,.6,3.4,1,shroud,14); tiny(0,0,2.4,.3)
            if name == 'R':
                # Ribbed hat on the bar, its stem and the dome screw beside it.
                with local(8,37,17):
                    turned(0,0,[(12.6,-2),(12.4,3),(10.6,5),(8,5.4)],caps,30)
                    loft([oval(0,0,d,a,a*1.1,24,.8) for d,a in ((2,5),(9,4.6))],caps)
                    loft([[(u,v,d) for u,v in pill(0,0,17-q,20-q,3.4,3)] for d,q in ((8,3),(9.6,0),(15,0),(17,2.4))],caps,False)
                    for i in range(7):
                        box(0,-7+i*2.4,18.1,13,1.1,1.8,caps,.2)
                    rubbed([[(u,v,16.6) for u,v in pill(0,0,16,19,3.4,3)]],[(0,1,5,.4),(0,9,4,.4)],worn)
                with local(22,31,14):
                    loft([oval(0,0,d,q,q,18) for d,q in ((-4,6),(1,6),(4,4.6),(5.4,2))],caps)
                # Cheek toward the pilot's thumb: a raised pad with its controls.
                with local(hw-6,-2,0), local(0,0,0,tau/4,'Z'), local(0,0,0,tau/4,'X'):
                    pad = rounded([(-27,-15),(20,-15),(27,-6),(26,14),(8,23),(-18,20),(-29,6)],7,4)
                    solid([[(u*k,v*k,d) for u,v in pad] for d,k in ((-6,1.04),(3,1),(6,.94),(7.4,.84))],caps,False)
                    rim_ = [(u*.945,v*.945,5.9) for u,v in pad]
                    for i in (2,9,14,22,27):
                        tube(rim_[i:i+4],.42,rack_,5)
                    # Seen from the seat: x forward, y up. Ribbed slide of the speed brake.
                    with local(13,9,7):
                        slab(pill(0,0,19,11,4,4),caps,1.2,2)
                        solid([[(u,v,d) for u,v in pill(-1,0,12-q,8-q,2,2)] for d,q in ((1,0),(6,0),(7.4,1.6))],caps)
                        for i in range(4):
                            stroke(-5+i*2.6,-3,-5+i*2.6,3,7.5,.7,rack_)
                    # Star on its long stem.
                    with local(-3,2,7):
                        turned(0,0,[(9.6,-1),(9.4,2.4),(8,3.6),(5.6,3.8)],rack_,28)
                        loft([oval(0,0,d,q,q,18) for d,q in ((0,4.2),(9,3.6),(13,4.6))],caps)
                        star = [(q*cos(i*tau/16),q*sin(i*tau/16)) for i,q in enumerate([8.4,8.2,4.8,8.2]*4)]
                        loft([[(u*k,v*k,d) for u,v in star] for d,k in ((11,.86),(12.6,1),(18,1),(19.4,.88))],caps,False)
                        for i in range(4):
                            a = i*tau/4
                            tube([(8.2*cos(a),8.2*sin(a),13),(8.2*cos(a),8.2*sin(a),18)],.45,worn,4)
                        disk(0,0,19.8,2,.8,rack_,12)
                    # Two small hats and a pale button.
                    for u,v in ((-19,8),(14,-7)):
                        with local(u,v,6.8):
                            turned(0,0,[(6,-.6),(6,1.4),(4.8,2.2),(3,2)],caps,20)
                            loft([oval(0,0,d,q,q,18) for d,q in ((0,2.4),(5,2.4),(5.6,4.4),(8,4.4),(9,3.4))],caps)
                            for i in range(8):
                                a = i*tau/8
                                tube([(4.4*cos(a),4.4*sin(a),5.8),(4.4*cos(a),4.4*sin(a),8)],.4,caps,4)
                    with local(-17,-9,6.4):
                        turned(0,0,[(6.4,-.6),(6.4,1.8),(5.2,2.6),(4.6,1)],worn,22)
                        loft([oval(0,0,d,q,q,20) for d,q in ((0,4.4),(4,4.4),(5.2,3.4))],cream)
            else:
                with local(-hw+7,2,-2), local(0,0,0,-tau/4,'Y'):
                    disk(0,0,.4,5,2,caps,18); tiny(0,0,3,.4)

# --- Right console: air, lights --------------------------------------------------------------------------------------------
with desk(247,411,288,545,wear=26,holds=[(255,537),(318,538),(403,537),(255,490),(255,440),(255,338),(403,296),(255,296),(330,296)]):
    rule((263,491),(379,491),(379,440)); rule((379,491),(410,491)); rule((263,440),(410,440)); rule((263,338),(318,338),(324,334),(410,334)); rule((351,334),(351,290))
    for u,v in ((286,482),(320,430),(356,346),(392,430),(330,525),(296,302)):
        tiny(u,v,2,3)
    say(272,530,'ECS',2.1); hazard(272,506,22,14,3,7); tog(272,512,.4,z=3); say(256.4,512,'OFF',2); say(272,497.4,'RAM AIR',2)
    say(304,533,'DEMIST',2); say(304,527.4,'AUTO',2); tog(304,511,1); say(290.6,511,'OFF',2); say(304,496.4,'REV',2)
    bracket(332,400,534,'CABIN'); say(343,528,'TEMP',2); say(385,528,'FLOW',2)
    dialled(343,511,40,9.4,16,at=(-130,0,130)); dialled(385,511,-20,9.4,16,at=(-130,0,130))
    say(271,483,'EXT LIGHTS',2); square(270,464,(('OFF',amber,3.2),),14.4,3,caps,filter_,1.8)
    say(303,485,'NAV',2); say(303,479.4,'BRT',2); tog(303,463,0,-.6); say(288.6,457,'DIM',2); say(303,447.6,'OFF',2)
    say(334,485,'A-COLL',2); say(334,479.4,'WHITE',2); tog(334,463,0,.8); say(319.4,457,'RED',2); say(334,447.6,'OFF',2)
    say(363,483,'FORM',2); pointer(363,465,18,9.4,17,at=(-130,)); say(355,447.6,'OFF',2)
    say(395,484,'SUIT TEMP',2); dialled(395,465,15,9,16,at=(-130,0,130)); say(388,447.6,'OFF',2)
    say(270,432,'PANEL',2.1); dialled(270,413,-160,10,17)
    say(305,433,'X-FLASH',2); tog(305,413,.9,tip='wedge'); say(290.6,413,'OFF',2); say(305,397.4,'DIM',2)
    say(339,433,'DAY',2); tog(339,413,-.5,.5); say(323.6,413,'NIGHT',2); say(339,397.4,'REV',2)
    say(385,433,'NORM',2); pointer(385,408,-62,13,17,at=(-70,0,70)); say(362,415,'HIGH',2); say(385,387.6,'MED',2)
    rule((366,408),(366,380),(369,380)); say(387,380,'REV LIGHTS',2); rule((406,380),(409,380),(409,400))
    say(270,389,'GLSH',2.1); dialled(270,368,-160,10,17)
    say(300,389,'CONSOLE',2); dialled(300,368,-150,10,17)
    say(330,392.6,'FLOODS',2); rule((321,385.4),(339,385.4),w=.5); twin(330,368,live='FLOOD')
    for a_ in (-130,130):
        a = radians(a_); mark(330+sin(a)*14,368+cos(a)*14,330+sin(a)*17,368+cos(a)*17,.7)
    say(357,389,'NVG',2.1); dialled(357,368,r=8.4,h=15,live='NVG',at=(-130,0,130)); say(349,352,'OFF',2); say(366,352,'ON',2)
    say(391,368,'WARN\nBRT',2); dialled(392,352,-30,6.4,12)
    say(271,330,'AIR DRIVE',2); hazard(271,311,26,25,3,8); tog(271,311,.7,z=3.8); say(271,293.6,'OFF',2)
    say(306,331.6,'FUEL PROBE',2); cover(311,310,13,28,black); say(294,316,'EMGY',2); say(294,305,'OUT',2)
    say(337,329,'X FEED',2); tog(337,311,1); say(337,294.6,'OPEN',2)
    say(368,329,'PITOT',2); tog(368,311,1); say(368,294.6,'OFF',2)
    say(394,329,'ENG DEICE',2); tog(394,311,-1); say(394,294.6,'AUTO',2)


def rack(x0, x1, y0, y1, bar_y, pad=11):
    """Hinged frame over a row of switches: a rolled handle bar in front, arms at its sides, latches."""
    with local(0,0,DECK):
        base_ = cut(x0,x1,y0,y1,3)
        slab(base_,shell,3,5); chips(ccw(base_),3,16)
        for i in range(3):
            cross(x0+16+i*(x1-x0-32)/2,y0+5.2,2.8,3)
        # Plate of the switches, on a step.
        plate_ = pill((x0+x1)/2,(y0+11+bar_y-9)/2,x1-x0-pad*2,bar_y-9-y0-11,3,3)
        slab(pill((x0+x1)/2,(y0+11+bar_y-9)/2,x1-x0-pad*2+3,bar_y-9-y0-8,3,3),shroud,4,2)
        slab(plate_,rack_,8,5); chips(ccw(plate_),8,18); scratches(x0+pad,x1-pad,y0+12,bar_y-10,10,8)
        # Bar with its end fittings, springs and screws.
        rod((x0+9,bar_y,14),(x1-9,bar_y,14),5,rack_,20)
        rod((x0+20,bar_y+.2,14.2),(x1-20,bar_y+.2,14.2),5.12,casting,20)
        for s in (-1,1):
            x = x0+7 if s < 0 else x1-7
            loft([[(x+u,v,d) for u,v in rounded([(-4,bar_y-9),(4,bar_y-9),(4,bar_y+9),(-4,bar_y+9)],3,3)] for d in (3,18,20)],rack_,False)
            for i in range(5):
                rod((x+s*(-5-i*1.5),bar_y,14),(x+s*(-5.9-i*1.5),bar_y,14),6.2,brass,14)
            hexed(x,bar_y,2.8,20)
            # Arm along the side, down to its hinge.
            loft([[(x+u,v,d) for u,v in rounded([(-2.4,y0+16),(2.4,y0+16),(2.4,bar_y-7),(-2.4,bar_y-7)],1.6,2)] for d in (7,12,13)],casting,False)
            loft([[(x+u,y0+16+v,d) for u,v in rounded([(-5.6,-7),(5.6,-7),(5.6,8),(-5.6,8)],2.4,3)] for d in (3,15,16.4)],rack_,False)
            rod((x-7,y0+16,12),(x+7,y0+16,12),3.2,bright,14)
            tiny(x,y0+20,2,16.4)
            tube([(x+s*2.5,y0+26,12.8),(x+s*2.5,bar_y-14,12.8)],.4,worn,4)
        loft([oval(x0+15,(y0+bar_y)/2,d,a,b,20) for d,a,b in ((8,2.6,9),(14,3.2,10),(17,2,7))],black)


def rowed(y, items, z=8, k=.92):
    for x,word,live,lean,tip in items:
        with local(0,0,DECK):
            say(x,y+14.6,word,2,z+.18)
            box(x,y-8,z+.1,7.4,9,.4,casting,3) # Worn track that each lever leaves below its nut.
            tog(x,y,lean,live=live,k=k,z=z,tip=tip); say(x,y-15.4,'OFF',2,z+.18)


rack(247,357,178,285,271)
rowed(240,[(274,'FUEL PUMP',None,1,'bat'),(300,'BOOST L',None,1,'bat'),(326,'BOOST R',None,1,'bat')])
rowed(207,[(268,'BATT','BATT',0,'flat'),(291,'L GEN',None,1,'bat'),(312,'R GEN',None,1,'bat'),(335,'AVIONICS','POWER',0,'bat')])
with desk(359,411,178,285,wear=12,holds=[(367,278),(403,278),(367,185),(403,185)]):
    say(385,272,'VVR',2.1); cover(385,248,14,28,red)
    rule((361,229),(409,229)); say(376,223,'APU',2.1)
    square(374,209,(('APU',apu,3),),13,3,caps,ring=1.8)
    say(397,223,'START',2); tog(397,206,0,live='START'); say(397,190.6,'STOP',2)

with desk(247,411,116,175,wear=16,holds=[(255,167),(255,124),(403,167),(403,124)]):
    # Striped plate under the round cover of the emergency release, its T-handle chipped to the brass.
    with local(285,145.5,0):
        box(0,0,5,47,47,3,card_,3)
        for i in range(-4,5):
            t = i*13
            pts = clip([(t-3.4-23,-23),(t+3.4-23,-23),(t+3.4+23,23),(t-3.4+23,23)],22.6)
            if len(pts) > 2:
                plank([(u,v,5.1) for u,v in pts],orange)
        for a in (-1,1):
            for b in (-1,1):
                cross(a*18.6,b*18.6,2.9,5)
        turned(0,0,[(19.4,5),(19.4,8),(18.4,9.4),(15,9.6),(14.4,8)],black,44); disk(0,0,8.2,15,1,caps,36)
        with local(0,0,8,.32):
            loft([[(u*k,v*k,d) for u,v in rounded([(-6,-15),(4,-16),(8,-8),(7,2),(6,14),(-3,17),(-8,8),(-7,-4)],3,3)] for d,k in ((0,.9),(8,1),(12,.96),(13.6,.84))],black,False)
            rim_ = [(u*.965,v*.965,12.1) for u,v in rounded([(-6,-15),(4,-16),(8,-8),(7,2),(6,14),(-3,17),(-8,8),(-7,-4)],3,3)]
            for i in range(0,30,3):
                tube(rim_[i:i+dice.choice((2,3))],dice.uniform(.5,1),dice.choice((brass,orange,brass)),5)
    disk(321,146,3.1,2.6,.3,shroud,14); say(321,157,'CANOPY\nJETT',2)
    for u,v in ((323,130),(327,130),(323,126),(327,126)):
        disk(u,v,3.1,.7,.3,shroud,8)
    # Latched box beside it.
    slab(pill(369,145.5,66,50,5,3),rack_,5.4,2.6); chips(ccw(pill(369,145.5,66,50,5,3)),5.4,22)
    for a in (-1,1):
        for b in (-1,1):
            cross(369+a*27,145.5+b*19,3.2,5.4)
    loft([[(u,v,d) for u,v in pill(369,147,44-q,28-q,3,3)] for d,q in ((5,0),(18,0),(20,3))],rack_,False)
    box(369,152,21.4,24,10,2,casting,1.4); rod((345,133,10),(393,133,10),2.6,bright,12)
    turned(369,141,[(5,20),(5,21.4),(3.6,22),(2.8,20.6)],bright,18); disk(369,141,20.8,2.8,.4,brass,12)

rack(247,411,0,113,102)
rowed(72,[(272,'RAD 1',None,1,'bat'),(294,'RAD 2',None,1,'bat'),(316,'W/A HTR',None,-1,'bat'),(338,'RAD ALT',None,1,'wedge'),(360,'COM',None,1,'bat'),(383,'RADAR','RADAR',0,'bat')])
rowed(36,[(272,'MIDS',None,1,'bat'),(294,'INT',None,1,'bat'),(316,'XPDR',None,1,'bat'),(338,'FLIR',None,-1,'bat'),(360,'ECM',None,1,'bat'),(383,'HEA',None,1,'bat')])

# --- Right console: oxygen, maps ---------------------------------------------------------------------------------------------
with desk(247,411,-130,-3,wear=26,holds=[(255,-11),(403,-11),(255,-122),(403,-122),(329,-11)]):
    say(290,-20,'OXYGEN',2.6); say(290,-105,'PRESS TO TEST',2)
    turned(290,-62,[(33,3),(33,5.4),(31,7),(27,7),(26,4)],casting,48)
    for i in range(8):
        a = i*tau/8+.2
        hexed(290+29*cos(a),-62+29*sin(a),2.2,6.6)
    turned(290,-62,[(24,3),(24,18),(22.6,20),(19.6,20),(19,15)],bright,44)
    for i in range(20):
        a = i*tau/20
        tube([(290+24.1*cos(a),-62+24.1*sin(a),8),(290+24.1*cos(a),-62+24.1*sin(a),16)],.8,rim,4)
    disk(290,-62,16,19.4,2,shroud,36)
    say(366,-20,'FLOW',2.1); slab(pill(366,-34,34,14,4,3),caps,4.4,2); slab(pill(366,-34,28,8,3,3),shroud,4.8,1)
    for i in range(5):
        stroke(356+i*5,-37,356+i*5,-31,4.95,2,card_)
    say(350,-56,'100 PCT',2); tog(350,-73,1); say(350,-89,'NORM',2)
    say(383,-56,'EMGY OXY',2); cover(383,-76,15,30,yellow,stripes=True); say(383,-102,'PULL',2)
    tag(366,-116,44,10,('REGULATOR 214-35',),3,2)
corrugated([(290,-62,-648),(289,-66,-622),(284,-92,-598),(276,-150,-594),(272,-220,-612),(282,-300,-630),(300,-390,-644)],14.6,caps)
rod((289.6,-63,-640),(289,-67,-618),17,casting,30)
tube([(277,-146,-594.2),(276,-156,-594.2)],16,yellow,24); tube([(272,-226,-613.4),(272.6,-234,-615)],16,yellow,24)
with desk(247,411,REAR,-133,wear=30,holds=[(255,-141),(403,-141),(255,-322),(403,-322)]):
    # Stowage of the maps: a trough with folded sheets held by a strap.
    box_ = pill(352,-232,102,166,5,3)
    solid([[(352+(u-352)*k,-232+(v+232)*k,d) for u,v in box_] for d,k in ((3,1),(17,1),(18.6,.98))],rack_)
    slab(pill(352,-232,92,156,3,3),shroud,19,1); chips(ccw(box_),18.6,26)
    for i,(w,h,a,c) in enumerate(((84,146,0,card_),(80,140,.02,cream),(82,120,-.03,card_),(64,128,.015,cream))):
        with local(352,-230+i*2,0,a):
            box(0,0,21+i*2.4,w,h,2,c,1)
    with local(352,-228,0,.015):
        say(0,48,'EN ROUTE CHART',2.6,28.6,plate); say(0,40,'LOW ALTITUDE',2.1,28.6,plate)
        for i in range(9):
            stroke(-24,24-i*7,dice.uniform(2,24),24-i*7,28.5,.7,rim)
    ribbon([((300,-250,18),(0,1,0)),((302,-250,25),(0,1,0)),((330,-250,30.4),(0,1,0)),((374,-250,30.4),(0,1,0)),((402,-250,25),(0,1,0)),((404,-250,18),(0,1,0))],18,twine)
    box(352,-250,33,17,22,3,bright,2)

# --- Shelf behind the consoles -------------------------------------------------------------------------------------------------
for s in (-1,1):
    for x,y,w,l,h in ((302,-446,112,206,64),(416,-404,106,132,46),(416,-520,106,78,82)):
        with local(s*x,y,DECK):
            loft([[(a,b,d) for a,b in pill(0,0,w-q,l-q,6,3)] for d,q in ((-3,0),(h-4,0),(h,7))],caps,False)
            chips(ccw(pill(0,0,w-7,l-7,6,3)),h,16,rim)
            for a in (-1,1):
                for b in (-1,1):
                    cross(a*(w/2-12),b*(l/2-12),3.2,h)
            for i in range(int(l/22)):
                box(0,-l*.3+i*11,h+3,w*.5,4,4,plate,1)
            if l > 100:
                tag(0,l/2-22,54,15,('UNIT '+str(x%7)+' 28 V DC','P/N 214-'+str(1000+x)),h,2)
            for u in (-.3,.3):
                end = plug((w*u,l/2-2,h*.5),(0,1,0),8,casting,18)
    bundle([(s*276,-332,-620),(s*280,-342,-598),(s*292,-356,-592),(s*330,-420,-590),(s*380,-470,-586)],7,2.2,[rubber,twine,rubber],4)

# --- Guard along the outer edge, and the hinge of the canopy ------------------------------------------------------------------------
def crest(y):
    """Upper edge of the guard: high at the hinge, level along the console, cut down at its end."""
    marks = ((-150,-622),(-128,-576),(-60,-569),(250,-568),(330,-562),(392,-546),(424,-524))
    for (a,p),(b,q) in zip(marks,marks[1:]):
        if y <= b:
            return p+(q-p)*(y-a)/(b-a)
    return marks[-1][1]


for s in (-1,1):
    run = [424,392,360,330,290,250,190,120,60,0,-60,-128,-150]
    rows, lip = [], []
    for y in run:
        z = crest(y)
        k = (z+660)/90
        a, b = 413, 413+27*k # It leans out toward the wall.
        rows.append([(s*x,y,h) for x,h in ((a,-662),(b-1.4,z-5),(b,z),(b+9,z-1.4),(b+9.4,z-4),(b+3.4,z-5),(a+4,-662))])
        lip.append(Vector((s*(b-.2),y,z+.1)))
    solid(rows,enamel)
    # Its upper edge is bare metal, ragged where the paint still holds.
    down = Vector((-s*27,0,-90)).normalized()
    out_ = Vector((-s*90,0,27)).normalized()
    edge = [p+Vector((-s*.1,0,-.3)) for p in lip]
    frayed(edge,[down]*len(edge),[out_]*len(edge),.8,3.4,bright,.12,3.2)
    frayed([p+Vector((0,0,.1)) for p in lip],[Vector((s,0,-.12))]*len(lip),[Vector((0,0,1))]*len(lip),1.6,5,steel,.1,9)
    across = lambda y, h: s*(413+27*(h+660)/90)
    way = Vector((-s*90,0,27)).normalized()
    def on_guard(y, h):
        return Vector((across(y,h),y,h))+way*.25
    for i in range(84): # Flakes that came off below the edge, and scuffs of the sleeve.
        y = dice.uniform(-125,400)
        depth = dice.random()**2.6*62+2
        size = dice.uniform(.5,2.4 if depth < 14 else 1.5)
        flake(on_guard(y,crest(y)-depth),way,(0,1,dice.uniform(-.5,.5)),size*dice.uniform(.8,2),size*.5,dice.choice((worn,rack_,rack_,rim)))
    for i,y in enumerate((388,318,238,158,78,-2,-82)):
        with aimed(on_guard(y,-642),way):
            hexed(0,0,4,-.4,nickel if i%3 else bright)
    with aimed(on_guard(196,-618),way,(0,0,1)):
        tag(0,0,50,16,('ASSY GUARD '+('LH' if s < 0 else 'RH'),'REF 214-52-07'),0,2,True)
    with aimed(on_guard(40,-612),way):
        say(0,0,'NO HANDHOLD',3,.2,worn)
    for y in (280,115,-45): # Two sheets joined by an overlapping strip.
        z = crest(y)-7
        solid([[on_guard(y+u,h)+way*d for u,h in ((-7,-660),(7,-660),(7,z),(-7,z))] for d in (-.4,1.4)],enamel)
        for h in (-648,-628,-608,-588):
            with aimed(on_guard(y,h)+way*1.4,way):
                rivet(0,0,0,2.4,rim if (h+y)%3 else steel,1,8)
    # Trench behind the guard, with the loom that feeds the console.
    quad([(s*433,424,-604),(s*478,424,-604),(s*478,-150,-604),(s*433,-150,-604)],inner,(0,0,1))
    quad([(s*433,-150,-604),(s*478,-150,-604),(s*478,-150,DECK),(s*416,-150,DECK)],wall_,(0,-1,0))
    quad([(s*433,424,-604),(s*478,424,-604),(s*478,424,DECK),(s*416,424,DECK)],wall_,(0,1,0))
    bundle([(s*455,420,-590),(s*458,280,-586),(s*462,140,-590),(s*463,0,-586),(s*463,-140,-590),(s*464,-190,-606),(s*458,-260,-646)],6,2.7,[rubber,rubber,twine,rubber,casting],14,4)
    # Deck outboard of the panels, ahead of the guard and behind it.
    for y0,y1 in ((427,545),(REAR,-154)):
        with local(0,0,DECK):
            pts = [(s*413,y0),(s*(reach(y0)-3),y0),(s*(reach(y1)-3),y1),(s*413,y1)]
            slab(pts,enamel,3,5); chips(ccw(pts),3,16,rim)
            for i in range(3):
                hexed(s*432,y0+14+i*(y1-y0-28)/2,3.6,3,nickel)

# Black lug of the canopy with its bright bush, the clevis and the strut that goes up ahead of it.
LUG = Vector((424,430,-506))
for s in (-1,1):
    c = Vector((s*LUG.x,LUG.y,LUG.z))
    axis = Vector((-s*.40,-.62,.66)).normalized()
    with aimed(c,axis):
        # Up is y here; the outboard side is the one away from the pilot.
        d = [(27*cos(t),27*sin(t)) for t in [i*tau/36 for i in range(19)]]
        foot = [(-27,-34),(-31,-40),(-31,-46),(31,-46),(31,-40),(27,-34)]
        face_ = d+foot
        solid([[(u*k,v*k,h) for u,v in face_] for h,k in ((-20,1),(-1.6,1),(0,.95))],enamel)
        rim_ = [(28,-1.6),*((27*cos(t),27*sin(t)) for t in [i*tau/36 for i in range(19)]),(-28,-1.6)][1:-1]
        ways = [Vector((-u,-v,0)).normalized() for u,v in rim_]
        frayed([(u*.955,v*.955,0) for u,v in rim_],ways,[(0,0,1)]*19,.5,3.2,steel,.1,3)
        frayed([(u*.955,v*.955,.05) for u,v in rim_],[(-w+Vector((0,0,-1.1))).normalized() for w in ways],[(-w+Vector((0,0,.8))).normalized() for w in ways],.5,2,steel,.1,3)
        solid([oval(0,0,h,r,r,36) for h,r in ((-74,17),(-60,22),(-40,25.4),(-18,25.4))],enamel,True)
        turned(0,0,[(19,-1),(19,2),(18,3.4),(13.6,3.4),(12.6,2.6),(12.2,-22)],bright,44)
        turned(0,0,[(18.4,3.0),(17.6,3.6),(14.2,3.6)],steel,44)
        disk(0,0,-21.6,12.4,.4,shroud,30)
        for _ in range(16): # Chipped down to the metal round the face.
            a, r = dice.uniform(-.3,3.4), dice.uniform(21.5,24.6)
            flake((r*cos(a),r*sin(a),.12),(0,0,1),(-sin(a),cos(a),0),dice.uniform(.5,1.8),dice.uniform(.3,.8),dice.choice((steel,worn)))
    # Pedestal of the lug down to the deck and out to the wall.
    solid([[(s*x,y,h) for x,y in ((402,434),(456,434),(458,500),(404,500))] for h in (-662,-610)],enamel)
    solid([[(s*x,y,h) for x,y in pts] for h,pts in ((-611,((402,434),(458,434),(458,500),(404,500))),(-556,((406,440),(460,440),(460,496),(410,496))),(-520,((416,446),(460,446),(460,484),(420,484))))],enamel)
    for y in (452,482):
        with aimed((s*401.6,y,-640),(-s,0,0)):
            hexed(0,0,4.4,-1,nickel)
    quad([(s*402,434,-662),(s*402,500,-662),(s*404,500,-611),(s*402,434,-611)],enamel,(-s,0,0))
    # Clevis: a forked bracket with its bolt, and the tube behind it.
    a, b = Vector((s*428,462,-478)), Vector((s*441,640,-424))
    way = (b-a).normalized()
    side = way.cross(Vector((0,0,1))).normalized()
    tube([a+way*4,b],12.4,enamel,24); tube([a+way*2,a+way*20],14.6,black,24); tube([a+way*20,a+way*23],15.4,bright,24)
    tube([a+way*70,a+way*82],13.6,black,24)
    for _ in range(26):
        n = (Vector((0,-.55,.83))+side*dice.uniform(-.7,.7)).normalized()
        flake(a+way*dice.uniform(26,160)+n*12.6,n,way,dice.uniform(.6,2.6),dice.uniform(.3,.6),dice.choice((steel,worn,rim)))
    with aimed(a+Vector((-s*2,-6,6)),(-s*.36,-.56,.74)):
        solid([[(u,v,h) for u,v in rounded([(-13,-15),(13,-15),(13,12),(6,18),(-13,18)],4,3)] for h in (4,9.4,10.6)],black)
        solid([[(u,v,h) for u,v in rounded([(-13,-15),(13,-15),(13,18),(-13,18)],4,3)] for h in (-16,-9)],black)
        box(-10.6,1,5,5,30,16,black,1)
        hexed(1,-1,5.4,10.4,bright); rod((1,-1,15),(1,-1,18),2.6,steel,12)
        disk(1,-1,3.6,8,12,bright,24)
        tube([(u,v,10.5) for u,v in rounded([(-12.4,-14.4),(12.4,-14.4),(12.4,11.4),(5.6,17.4),(-12.4,17.4)],4,3)],.5,worn,5)

# --- Walls: castings under the sill, looms, small fittings -----------------------------------------------------------------------
for s in (-1,1):
    g = lambda y: y if s < 0 else -y # Forward is to the right on the left wall.
    # Two castings with lightening holes, one after the other, and a row of screws round each.
    for y0,y1,seed in ((-140,130,1),(134,404,2),(-420,-146,3)):
        mid, half = (y0+y1)/2, (y1-y0)/2
        with wall(s,mid,-452):
            holes = []
            for i in range(4):
                u = -half+34+i*(2*half-68)/3
                holes.append(pill(u,-44,46,58,12,4) if (i+seed)%2 else rounded([(u-24,-73),(u+24,-73),(u+24,-15),(u-10,-15)],9,4))
            outline = rounded([(-half,-116),(half,-116),(half,12),(-half,12)],6,3)
            holed(outline,holes,wall_,9,9,inner)
            for h in holes: # Rolled lip of each hole.
                tube([(u,v,9.2) for u,v in h+h[:1]],1.5,wall_,5)
                for i in (3,11,17):
                    i %= len(h)-3
                    tube([(u,v,10.5) for u,v in h[i:i+3]],.35,rim,4)
            chips(ccw(outline),9,24,rim)
            for i in range(9):
                u = -half+10+i*(2*half-20)/8
                for v in (3,-107):
                    cross(u,v,2.9,9,None if i%3 else rim)
            for i in range(3): # Webs of the casting.
                u = -half+34+(i+.5)*(2*half-68)/3
                box(u,-52,15,4,108,8,wall_,1)
            say(half-46,-94,'CAST 214-'+str(50+seed)+('L' if s < 0 else 'R'),2.4,9.2,rim)
            # What shows through the holes: lagging and wires on the skin.
            for i in range(5):
                tube([(-half+4,-22-i*11,2.6),(0,-24-i*11,3),(half-4,-20-i*11,2.6)],2.2+(i%2)*.8,(rubber,sleeve,twine,rubber,casting)[i],7)
    # Gussets that carry the sill.
    for y in (392,300,208,120,30,-60,-150,-240,-330,-420,-510):
        r = reach(y)
        web = [(r,HIGH-1),(r-33,HIGH-1),(r-33,HIGH-8),(r-10,HIGH-88),(r,HIGH-96)]
        solid([[(s*a,y+d,b) for a,b in web] for d in (-1.8,1.8)],enamel)
        tube([(s*(r-33.2),y,HIGH-9),(s*(r-10.4),y,HIGH-88)],2.4,enamel,6)
        tube([(s*(r-33.8),y-1.4,HIGH-12),(s*(r-24),y-1.4,HIGH-46)],.5,rim,5)
        with wall(s,y+13,HIGH-20):
            hexed(0,0,3.8,0,nickel)
        with wall(s,y-13,HIGH-20):
            hexed(0,0,3.8,0,nickel if y%60 else bright)
    # Rail under the sill with its bright studs.
    for i in range(24):
        y = 420-i*40
        if y > BACK+10:
            with aimed((s*(reach(y)-14),y,HIGH-3),(0,0,-1),(0,1,0)):
                hexed(0,0,3.4,-1,nickel)
    line = lambda y,z,off: (s*(reach(y)-off),y,z)
    bundle([line(y,-441+(i%2)*5,23) for i,y in enumerate((640,540,410,290,170,60,-50,-160,-280,-400,-540))],6,2.7,[rubber,rubber,twine,rubber,casting],24,3)
    tube(arc([line(y,-459-(i%2)*2,21) for i,y in enumerate((640,540,410,290,170,60,-50,-160,-280,-400,-540))],4),3.6,rail,9)
    tube(arc([line(y,-470,20) for y in (640,540,410,290,170,60,-50,-160,-280,-400,-540)],3),2.2,casting,7)
    for y in (446,344,252,164,76,-14,-104,-196,-284,-374,-466):
        with wall(s,y,-453,16):
            box(0,-1,13,9,40,5,casting,1.6); hexed(0,16,2.8,12.6,bright); hexed(0,-18,2.8,12.6,bright)
    # Folded black sheet between the hinge and the bow, with its three gussets.
    with wall(s,520,-430,4):
        pts = [(g(-64),-120),(g(116),-120),(g(116),88),(g(-26),88),(g(-64),40)]
        slab(ccw(pts),enamel,4,4); chips(ccw(pts),4,26,rim)
        for i in range(3):
            solid([[(g(-40+i*34)+d,v,h) for v,h in ((-70,4),(66,4),(66,22),(20,26))] for d in (-2,2)],enamel)
        for u,v in ((-50,-104),(4,-104),(60,-104),(104,-104),(104,-20),(104,70),(-46,30),(-22,72)):
            hexed(g(u),v,4,4,nickel if u%3 else bright)
# Data plate on the right, by the bow; another beside the pocket on the left.
with wall(1,452,-398):
    for v in (-22,22):
        box(0,v,28.6,12,9,26,casting,1)
    slab(pill(0,0,38,62,2,2),card_,30,1.4); slab(pill(0,0,36,60,1.4,2),caps,30.3,1)
    for i,(u,v,w,h) in enumerate(((-8,20,16,14),(9,20,12,14),(-8,3,16,14),(9,6,12,8),(9,-6,12,8),(0,-20,32,12))):
        box(u,v,30.6,w,h,.3,card_,.4)
    for u,v,word in ((-8,22,'TYPE'),(9,22,'NO'),(-8,5,'MOD'),(9,6,'214'),(9,-6,'28 V'),(0,-20,'HINGE ASSY RH')):
        say(u,v,word,2,30.8,plate)
with wall(-1,-196,-520):
    tag(0,0,58,24,('LIFE SUPPORT','CHECK AT 400 HR','REF 214-25'),14,2.2,True)

# Map light on its gooseneck, right.
with wall(1,96,-512):
    slab(pill(0,0,44,52,4,3),plate,18,18); chips(ccw(pill(0,0,44,52,4,3)),18,10)
    for a in (-1,1):
        for b in (-1,1):
            cross(a*16,b*20,2.8,18)
    turned(0,2,[(9,18),(9,24),(7,26)],bright,22)
neck = [(446,96,-510),(430,97,-508),(414,104,-494),(410,122,-478),(414,146,-470),(416,158,-474)]
corrugated(neck,4.6,caps,8,4.6)
with aimed((416,160,-475),(-.62,-.05,-.78),(0,1,0)):
    loft([oval(0,0,d,r,r,26) for d,r in ((-12,7),(-8,9.6),(4,10),(14,13.4),(24,14)) ],black)
    turned(0,0,[(14.2,22),(14.2,25),(12.8,25.6),(11.6,20)],rim,28); disk(0,0,24.2,11.8,.6,cream,24)
    for i in range(14):
        a = i*tau/14
        tube([(9.9*cos(a),9.9*sin(a),-7),(10.2*cos(a),10.2*sin(a),3)],.6,caps,4)
# Leather pocket, left: a sagging front, a folded flap with its stitches, papers.
with wall(-1,40,-520,12):
    def bag(k, n=26, w=74):
        """Outline of the pocket at a height from 0 to 1: flat at the back, full at the front."""
        out = 15*sin(min(1,k*1.25)*tau/4)*(1-.35*k)+2
        pts = [(w*(1-.03*(1-k))*cos(t),out*max(0,sin(t))**.7+1.3*sin(t*7+k*4)*sin(t)) for t in [i*(tau/2)/n for i in range(n+1)]]
        return pts
    rows = [[(u,-62+92*k+2.4*sin(u*.05+1),h) for u,h in bag(k)] for k in (0,.06,.15,.3,.45,.6,.75,.9,1)]
    solid(rows,leather,True)
    for i,(w,h,c) in enumerate(((112,26,card_),(96,34,cream),(58,20,yellow))):
        box(-10+i*16,14+h/2,4+i*2.8,w,h,1.6,c,1)
    flap_ = [[(u,34-46*k-3*sin((u/74)**2*2)*k,17.4-6*(u/76)**4+4.6*sin(k*tau/2)+k*1.2) for u in [-70+i*140/18 for i in range(19)]] for k in (0,.2,.45,.7,.9,1)]
    first = len(vertices)
    for row in flap_:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for i in range(len(flap_)-1):
        for j in range(18):
            a = first+i*19+j
            face((a,a+19,a+20,a+1),leather,True)
    tube(flap_[-1],1.2,leather,6); tube([r[0] for r in flap_],1.1,leather,6); tube([r[-1] for r in flap_],1.1,leather,6)
    for i in range(24):
        u = -64+i*5.4
        stroke(u,-6.6-3*sin((u/74)**2*2)*.87,u+3,-6.6-3*sin((u/74)**2*2)*.87,23.6-6*(u/76)**4,.5,sleeve)
    for u in (-44,44):
        with local(u,-2,19.6):
            turned(0,0,[(6,-1),(5.4,2),(3.4,2.8),(.1,3)],brass,20)



def drop_unseen(reach_=(100,120,90), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing."""
    eyes = [Vector((x,y,z)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole = set()
    for _,_,first,end in moving:
        whole.update(range(first,end))
    solid = [i for i,look in enumerate(surfaces) if i not in whole and look[0] != ink]
    tree = BVHTree.FromPolygons(vertices,[faces[i] for i in solid])

    def shown(ids):
        pts = [vertices[v] for v in ids]
        n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
        area = n.length
        if area < 1e-9 or area > keep*2:
            return True
        n /= area
        middle = sum(pts,Vector())/len(pts)
        facing = [e for e in eyes if n.dot((e-middle).normalized()) > -.06]
        if facing and max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36:
            return True # Too long to judge by a few points.
        spots = [middle+n*.05]+[middle.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]
        return any(tree.ray_cast(e,(spot-e).normalized(),(spot-e).length-.12)[0] is None for spot in spots for e in facing)

    place, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if i in whole or surfaces[i][0] == safety or shown(ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    moving[:] = [(title,pivot,place[first],place[end-1]+1) for title,pivot,first,end in moving]
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Typhoon side consoles', str(Path(__file__).with_suffix('.glb')), 'Typhoon', lit=True)

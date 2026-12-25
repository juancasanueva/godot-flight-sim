"""Saab JAS 39C Gripen sides: the quarter panels under the displays, the pale consoles with their black
word plates, the single throttle that grows out of the left wall, and the board above the right console.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from random import Random
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import lettering
import tray_kit
import viper_finish
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'a0a39d'),(rail,'3a3d40'),(rim,'686d6f'),(plate,'2d2f31'),(ivory,'a3a8aa'),(grip,'2b2c2e'),(rubber,'262729'),(red,'b03a22'),(nickel,'c0bdb3'),(safety,'cf9a1e'),(ink,'e6e8e4'),(led,'8dff8a')]:
    recolor(coat,rgb)
sheetmetal = paint('Cast magnesium', '999d97', .12, .5)
steel = paint('Machined edges', 'b2b3b0', .5, .38)
bright = paint('Brushed steel', 'a0a29d', .5, .4)
shroud = paint('Shroud', '0e0f10', .02, .95, .02)
throat = paint('Switch boots', '4a2a1e', .03, .7)
cream = paint('White keys', 'c6c8c3', .05, .45)
engraving = paint('Engraving', 'dfe2df', .0, .6)
caps = paint('Legend caps', '232527', .0, .5)
black = paint('Bakelite', '303234', .04, .48)
casting = paint('Seat castings', '4b4f52', .3, .5)
enamel = paint('Black enamel', '2f3134', .12, .42)
wall_ = paint('Side panels', '434749', .1, .62)
inner = paint('Inner wall', '2e3134', .1, .75)
worn = paint('Worn enamel', 'b0b5b6', .2, .5)
twine = paint('Trim', '2a2b2b', .0, .9)
sleeve = paint('Braided sleeve', '6d6a60', .0, .85)
primer = paint('Primer', 'b9bcb6', .05, .6)
yellow = paint('Yellow tags', 'cf9a1e', .0, .55)
card_ = paint('Channel card', 'c9cbc6', .0, .7)
rope = paint('Channel card', '85837a', .0, .8)
strand = paint('Channel card', '747268', .0, .8)
brass = paint('Brass', 'a98d48', .6, .35)
chromate = paint('Cadmium', '8d8b34', .2, .55)
olive = paint('Parkerized', '2f3a36', .2, .45)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
unsafe = paint('Lamp GEAR UNSAFE', 'd23a22', .05, .5)

DECK, FLOOR = -693, -1080 # Faces of the panels are 3 mm above the bed.
EDGE, WALL, TROUGH = 290, 457, 419
REAR, FRONT, BACK, NOSE = -330, 440, -560, 1010
HIGH = -340
dice = Random(39)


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


def hexed(x, y, r=5, z=0, coat=None):
    turned(x,y,[(r*1.42,z),(r*1.3,z+1),(r*.8,z+1.05)],bright,9)
    loft([[(u,v,z+d) for u,v,_ in oval(x,y,0,q,q,6)] for d,q in ((1,r),(4.4,r*.88))],steel if coat is None else coat,False)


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
        x, y, a, long = dice.uniform(x0+6,x1-6), dice.uniform(y0+6,y1-6), dice.uniform(-.9,.9), dice.uniform(1.5,7)
        stroke(x,y,x+long*cos(a),y+long*sin(a),z+.05,dice.uniform(.05,.11),dice.choice((worn,rim,rim)))


def cut(x0, x1, y0, y1, r=2.4):
    return pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,r,2)


def loop(points, w=.5, coat=None, z=3.1):
    """Closed thin line, engraved or painted."""
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
        if hypot(c-a,d-b) > .05:
            stroke(a,b,c,d,z,w,rim if coat is None else coat)


def sector(x, y, r0, r1, a0, a1, coat, z, n=14, taper=0):
    """Flat piece of a ring between two angles, clockwise from the top; `taper` narrows its start."""
    first = len(vertices)
    for i in range(n+1):
        a = radians(a0+(a1-a0)*i/n)
        q = r1-(r1-r0)*taper*(1-i/n)
        vertices.extend(frame_() @ Vector((x+r*sin(a),y+r*cos(a),z)) for r in (r0,q))
    for i in range(n):
        k = first+i*2
        face((k,k+2,k+3,k+1) if a1 > a0 else (k,k+1,k+3,k+2),coat)


@contextmanager
def tilted(place, across, up):
    """Frame given by two of its axes."""
    base = tray_kit.frame
    x = Vector(across).normalized()
    n = x.cross(Vector(up)).normalized()
    turn = Matrix((x,n.cross(x),n)).transposed().to_4x4()
    turn.translation = Vector(place)
    tray_kit.frame = base @ turn
    yield
    tray_kit.frame = base


# --- Words and fasteners -----------------------------------------------------------------------------------
def label(x, y, word, size=2.7, z=3, turn=0):
    """Black plate with white capitals, the way this cockpit names everything."""
    size *= 1.32
    lines, k = word.split('\n'), size*1.24
    with local(x,y,0,turn):
        w = max(lettering.card(part_,k*1.5,.84)[2][0] for part_ in lines)
        slab(pill(0,0,w+.9,len(lines)*k*1.36+1.5,.9,2),caps,z+.7,.8)
        say(0,0,word,size,z+.82)


def stacked(x, y, word, size=2.6, step=4.5, z=3):
    """Plate whose letters stand one under the other."""
    size, step = size*1.32, step*1.28
    k = size*1.24
    slab(pill(x,y,k+2.4,len(word)*step+1.4,.9,2),caps,z+.7,.8)
    for i,c in enumerate(word):
        say(x,y+((len(word)-1)/2-i)*step,c,size,z+.82)


def brassy(x, y, r=3.3, z=3):
    """Brass screw in a pale washer, dirt in its recess."""
    turned(x,y,[(r+1.9,z),(r+1.7,z+.6),(r+.2,z+.75)],bright if (x*3+y)%5 > 2 else rim,14)
    turned(x,y,[(r+.2,z+.75),(r*.92,z+1.15),(r*.5,z+.3)],brass,14)
    disk(x,y,z+.36,r*.52,.2,shroud,8)


def dull(x, y, r=2.2, z=3, coat=None):
    """Small dark screw."""
    turned(x,y,[(r+.9,z),(r+.8,z+.4),(r,z+.4)],rim,10)
    tiny(x,y,r,z,brass if coat is None else coat)


def dome(x, y, r=3.4, z=0, coat=None, h=2.2, n=10):
    """Round-head bolt of the walls."""
    turned(x,y,[(r*1.35,z),(r*1.3,z+.5),(r,z+.5)],rail,n)
    loft([oval(x,y,z+d,r*q,r*q,n) for d,q in ((.3,1),(h*.6,.86),(h,.45))],rim if coat is None else coat)
    with local(x,y,z+h+.06,(x+y)*.7):
        stroke(-r*.5,0,r*.5,0,0,r*.24,shroud)


@contextmanager
def tray(x0, x1, y0, y1, coat=None, holds=None, wear=10, z=3, inset=7.5):
    """Pale unit with a dark gap round it. What follows is drawn on the frame it was opened in."""
    pts = cut(x0,x1,y0,y1,1.6)
    slab(pts,shell if coat is None else coat,z,z+1.5)
    chips(ccw(pts),z,round(wear*1.4))
    scratches(x0,x1,y0,y1,wear//2,z)
    for x,y in holds if holds is not None else [(x,y) for x in (x0+inset,x1-inset) for y in (y0+inset,y1-inset)]:
        brassy(x,y,3.3,z)
    yield


@contextmanager
def desk(*size, **more):
    """Unit of a console, in the frame of the aircraft."""
    with local(0,0,DECK), tray(*size,**more):
        yield


# --- Controls -------------------------------------------------------------------------------------------
def tog(x, y, lean=1, side=0, live=None, k=1, z=3, tip=None):
    """Pale metal bat in a small nut, the reddish dirt of its boot below."""
    with local(x,y,0,(x*.31+y*.17)%1):
        loft([[(u*k,v*k,z+d) for u,v,_ in oval(0,0,0,q,q,6)] for d,q in ((-.5,8),(1.5,8),(2.1,7.2))],bright,False)
    turned(x,y,[(6.2*k,z+2),(6.2*k,z+3.6),(4.5*k,z+4.2)],nickel,14)
    disk(x,y,z+2.8,4.7*k,.6,throat,12)
    disk(x,y,z+3.2,3*k,.5,caps,8)
    def lever_():
        loft([oval(0,0,h*k,r*k,r*k,10) for h,r in ((-1,1.7),(8,2))],steel)
        loft([oval(0,0,h*k,r*k,r*k,14) for h,r in ((7,2),(8,2.7),(21,3.9),(23,3.7),(24.4,2.4),(24.8,1))],nickel)
        if tip is not None:
            loft([oval(0,0,h*k,r*k,r*k,14) for h,r in ((14,3.6),(14.4,3.9),(22.6,4.3),(24.6,3.2),(25.2,1.2))],tip)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.30,'X'), local(0,0,0,side*.30,'Y'):
            lever_()


def scale(x, y, r, a0=-140, a1=10, z=3, wide=5):
    """Black arc behind a knob, its white line growing with the value, a tick at each end."""
    sector(x,y,r,r+wide,a1,a0,caps,z+.18)
    sector(x,y,r+wide*.42,r+wide*.8,a1,a0,engraving,z+.3,taper=0)
    sector(x,y,r+wide*.42,r+wide*.74,a1-3,a0+24,caps,z+.42)
    for a_ in (a0,-a0):
        a = radians(a_)
        stroke(x+sin(a)*(r+.4),y+cos(a)*(r+.4),x+sin(a)*(r+wide),y+cos(a)*(r+wide),z+.2,2.4,caps)
        stroke(x+sin(a)*(r+.8),y+cos(a)*(r+.8),x+sin(a)*(r+wide-.4),y+cos(a)*(r+wide-.4),z+.34,1,engraving)


def skirt(r, h=3.4):
    """Foot of a knob with the white line that points at its place, between two dark ones."""
    loft([oval(0,0,d,q,q,36) for d,q in ((0,r),(h*.55,r),(h,r*.93))],ivory)
    for u,w,coat in ((0,2.8,caps),(0,1.1,ink)):
        quad([(u-w/2,r*.66,h+.05+(.1 if coat == ink else 0)),(u+w/2,r*.66,h+.05+(.1 if coat == ink else 0)),(u+w/2,r*.925,h+.05+(.1 if coat == ink else 0)),(u-w/2,r*.925,h+.05+(.1 if coat == ink else 0))],coat,(0,0,1))


def flute(x, y, degrees=0, r=13, h=17, live=None, z=3, n=16, deep=.09):
    """Large pale knob with shallow flutes on a wider skirt."""
    disk(x,y,z+.5,r*1.03,.9,shroud,28)
    def body():
        skirt(r)
        rows = []
        for d,k,cut_ in ((3,.74,deep),(h*.55,.71,deep),(h*.9,.68,deep*.7),(h,.60,0)):
            row = []
            for i in range(n*4):
                a = i*tau/(n*4)
                q = r*k*(1-cut_*(1 if i%4 == 0 else .45 if i%2 else 0))
                row.append((q*cos(a),q*sin(a),d))
            rows.append(row)
        loft(rows,ivory)
        loft([oval(0,0,d,q,q,24) for d,q in ((h-.2,r*.5),(h+.25,r*.47))],ivory)
    if live:
        with part('Switch '+live,x,y,z+.6):
            body()
    else:
        with local(x,y,z+.6,-radians(degrees)):
            body()


def facet(x, y, degrees=0, r=10, h=16, z=3, n=6):
    """Knob with flat sides, for numbers and channels."""
    disk(x,y,z+.5,r*1.02,.9,shroud,24)
    with local(x,y,z+.6,-radians(degrees)):
        loft([oval(0,0,d,q,q,28) for d,q in ((0,r),(2,r),(2.8,r*.92))],ivory)
        star = []
        for i in range(n):
            for t in (-.32,0,.32):
                a = (i+t*.5+.5)*tau/n
                star.append((cos(a),sin(a)))
        loft([[(u*r*k,v*r*k,d) for u,v in star] for d,k in ((2.4,.88),(h*.9,.82),(h,.74))],ivory,False)
        stroke(0,r*.1,0,r*.66,h+.08,1,caps)


def pointing(x, y, degrees=0, r=15, h=17, z=3):
    """Round skirt crossed by a high bar with a white line on it."""
    disk(x,y,z+.5,r*1.03,.9,shroud,28)
    with local(x,y,z+.6,-radians(degrees)):
        loft([oval(0,0,d,q,q,36) for d,q in ((0,r),(2.6,r),(3.8,r*.94))],ivory)
        w = r*.31
        pts = [(-w,-r*.96),(w,-r*.96),(w*1.06,r*.62),(w*.5,r*1.04),(-w*.5,r*1.04),(-w*1.06,r*.62)]
        loft([[(u*k,v*q,d) for u,v in pts] for d,k,q in ((3,1.22,1),(h*.5,1.04,1),(h-1.4,.98,.99),(h,.78,.95))],ivory,False)
        stroke(0,-r*.1,0,r*.93,h+.06,3,caps); stroke(0,-r*.05,0,r*.90,h+.16,1.1,ink)


def keyed(x, y, word='', w=14, h=13, size=2.2, z=3, low=.17, ring=True):
    """Black key with white letters, sunk in a dark frame."""
    if ring:
        slab(pill(x,y,w+2.6,h+2.6,2.2,2),shroud,z+.2,.6)
    loft([[(u,v,z+d) for u,v in pill(x,y,w-q,h-q,1.4,2)] for d,q in ((-.5,0),(2.8,0),(3.8,1.5))],caps,False)
    stroke(x-w*.36,y+h/2-.75,x+w*.36,y+h/2-.75,z+3.84,.22,rim)
    if word:
        say(x,y-h*low,word,size,z+3.95)


def lidded(x, y, w, h, d=9, z=3, hinge=1):
    """Hinged clear cover over a key."""
    holed(pill(x,y,w+5,h+5,2.4,2),[pill(x,y,w-1,h-1,1.4,2)],shell,z+1.6,1.8)
    a, b = w/2, h/2
    low = [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
    top_ = [(x+(u-x)*.88,y+(v-y)*.88) for u,v in low]
    plank([(u,v,z+d) for u,v in top_],clear)
    for i in range(4):
        j = (i+1)%4
        plank([(*low[i],z+1.4),(*low[j],z+1.4),(*top_[j],z+d),(*top_[i],z+d)],clear)
        tube([(*top_[i],z+d),(*top_[j],z+d)],.45,cream if i%2 else worn,5)
        tube([(*low[i],z+1.5),(*top_[i],z+d)],.4,worn,5)
        tube([(*low[i],z+1.7),(*low[j],z+1.7)],.4,cream,5)
    rod((x-a*.8,y+hinge*(b+1),z+2.6),(x+a*.8,y+hinge*(b+1),z+2.6),1.3,bright,8)


def bubble(x, y, r=17, z=3):
    """Button under a bulged clear cover."""
    turned(x,y,[(r+2.4,z),(r+2.2,z+1.4),(r+.6,z+2),(r-.4,z+1.2),(r-1.4,z+.2)],worn,32)
    disk(x,y,z+.3,r-1,.4,rim,28)
    loft([oval(x,y,z+d,q,q,24) for d,q in ((0,r*.62),(2.4,r*.6),(3,r*.5))],caps)
    loft([oval(x,y,z+d,q,q,20) for d,q in ((2.6,r*.36),(5.4,r*.36),(6,r*.28))],black)
    rows = [oval(x,y,z+1.4+r*.72*sin(t),(r-.2)*cos(t),(r-.2)*cos(t),24) for t in (0,.28,.56,.84,1.12,1.36)]
    loft(rows,clear)
    for t,a0,long in ((.5,2.0,1.1),(.5,5.0,.7),(.95,2.2,.8)): # Glints that show the moulding.
        tube([(x+(r)*cos(t)*cos(a0+long*i/6),y+(r)*cos(t)*sin(a0+long*i/6),z+1.4+r*.72*sin(t)) for i in range(7)],.35,cream,4)


def striped(pts, coat=None, step=7, wide=.5, lean=.8):
    """Black bars over a flat yellow face given by its corner and two sides."""
    o, u, v = (Vector(p) for p in pts)
    a, b = u.length, v.length
    u, v = u/a, v/b
    n = u.cross(v)*.12
    t = -b*lean
    while t < a+b*lean:
        poly = []
        for d,e in ((t,0),(t+step*wide,0),(t+step*wide+b*lean,b),(t+b*lean,b)):
            poly.append((d-a/2,e))
        poly = clip(poly,a/2)
        if len(poly) > 2:
            plank([o+u*(p+a/2)+v*q+n for p,q in poly],rubber if coat is None else coat)
        t += step


def guard(x, y, w=15, h=27, turn=0, z=3, lift=.2, nub=True, bed=True, tall=9):
    """Striped cover of an emergency switch, ajar, with the red of its base below it."""
    with local(x,y,0,turn):
        if bed:
            slab(pill(0,-2,w+4,h+3,1.6,2),red,z+1,1.4)
            chips(ccw(pill(0,-2,w+4,h+3,1.6,2)),z+1,8,worn)
        for s in (-1,1):
            box(s*(w/2+1.2),h/2-3,z+7,1.6,6,7,bright,.4)
        rod((-w/2-2.4,h/2-3,z+4.6),(w/2+2.4,h/2-3,z+4.6),1.5,steel,10)
        box(0,-h*.32,z+4,w*.55,h*.3,3,red,1)
        with local(0,h/2-1,z+2,-lift,'X'):
            side = [(0,0),(0,tall*.55),(-3,tall),(-h+5,tall),(-h+.6,tall*.66),(-h,tall*.2),(-h,0)]
            solid([[(d,a,b) for a,b in side] for d in (-w/2,w/2)],yellow)
            striped([(-w/2,-h+5,tall),(w,0,0),(0,h-8,0)],None,8.4,.46,.9)
            striped([(-w/2,-h+.6,tall*.66),(w,0,0),(0,4.4,tall*.34)],None,8.4,.46,.3)
            for s in (-1,1):
                for i in range(3):
                    v = -h+3+i*h*.31
                    quad([(s*(w/2+.1),v,.4),(s*(w/2+.1),v+3.8,.4),(s*(w/2+.1),v+6.6,tall-.2),(s*(w/2+.1),v+2.8,tall-.2)],rubber,(s,0,0))
                tube([(s*w/2,a,b) for a,b in side[1:5]],.3,worn,4)
            if nub:
                turned(0,-6.4,[(4.4,tall),(4.2,tall+.6),(3,tall+.7)],caps,14)
                loft([oval(0,-6.4,d,q,q,14) for d,q in ((tall-1,2),(tall+3,2.2),(tall+4,3.1),(tall+7,3.2),(tall+8.6,1.8))],nickel)


def cheeks(x, y, w=26, z=3, tall=9, gap=22):
    """Pair of pale fences beside a lever that must not be knocked."""
    for s in (-1,1):
        with local(x+s*gap/2,y,z):
            pts = rounded([(-w/2,0),(w/2,0),(w/2-3,tall),(-w/2+5,tall)],2.6,3)
            solid([[(d,u,h) for u,h in pts] for d in (-1.2,1.2)],shell)
            box(s*3,0,1.2,6,w-4,1.6,shell,1)
            dull(s*3.4,-w/2+5,1.3,1.2,bright)


# --- Walls, beds and the faces toward the legs --------------------------------------------------------------
@contextmanager
def wall(s, y, z, off=0):
    """Frame on a wall, its third axis inboard; forward is to the right of a pilot who looks left."""
    with local(s*(WALL-off),y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


@contextmanager
def inboard(s, y=0, z=0):
    """Frame on the inner face of a console, seen from the seat."""
    with local(s*EDGE,y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


for s in (-1,1):
    stops = [NOSE,820,640,540,440,330,220,110,0,-110,-220,-330,-440,BACK]
    for a,b in zip(stops,stops[1:]):
        quad([(s*WALL,a,-700),(s*WALL,b,-700),(s*WALL,b,HIGH),(s*WALL,a,HIGH)],wall_ if a <= 640 else inner,(-s,0,0))
        quad([(s*WALL,a,-1096),(s*WALL,b,-1096),(s*WALL,b,-700),(s*WALL,a,-700)],inner,(-s,0,0)) # Behind the faces toward the legs, whose seams stay dark.
        quad([(s*(WALL+16),a,-1096),(s*(WALL+16),b,-1096),(s*(WALL+16),b,HIGH),(s*(WALL+16),a,HIGH)],wall_,(s,0,0))
        quad([(s*(WALL-24),a,HIGH),(s*(WALL-24),b,HIGH),(s*(WALL+16),b,HIGH),(s*(WALL+16),a,HIGH)],inner,(0,0,1))
        quad([(s*(WALL-24),a,HIGH-3),(s*(WALL-24),b,HIGH-3),(s*(WALL+16),b,HIGH-3),(s*(WALL+16),a,HIGH-3)],inner,(0,0,-1))
        quad([(s*EDGE,a,-1096),(s*EDGE,b,-1096),(s*(WALL+16),b,-1096),(s*(WALL+16),a,-1096)],inner,(0,0,-1))
    # Ends of the box, ahead of the feet and behind the seat, with two skins.
    for y,sign,top_ in ((NOSE,1,-430),(BACK-14,-1,HIGH)):
        quad([(s*EDGE,y,-1096),(s*(WALL+16),y,-1096),(s*(WALL+16),y,top_),(s*EDGE,y,top_)],inner,(0,sign,0))
    quad([(s*EDGE,BACK,-1096),(s*WALL,BACK,-1096),(s*WALL,BACK,HIGH),(s*EDGE,BACK,HIGH)],wall_,(0,1,0))
    quad([(s*EDGE,NOSE-2,-1094),(s*WALL,NOSE-2,-1094),(s*WALL,NOSE-2,-430),(s*EDGE,NOSE-2,-430)],inner,(0,-1,0))
    quad([(s*EDGE,BACK,-1094),(s*EDGE,NOSE,-1094),(s*WALL,NOSE,-1094),(s*WALL,BACK,-1094)],inner,(0,0,1))
    quad([(s*EDGE,BACK,HIGH),(s*(WALL+16),BACK,HIGH),(s*(WALL+16),BACK-14,HIGH),(s*EDGE,BACK-14,HIGH)],inner,(0,0,1))
    quad([(s*EDGE,BACK,-1096),(s*EDGE,BACK,HIGH),(s*EDGE,BACK-14,HIGH),(s*EDGE,BACK-14,-1096)],inner,(-s,0,0))
    # Box ahead of the quarter panel: its lid, and a second skin that keeps the light out of it.
    for a,b in ((NOSE,820),(820,632)):
        quad([(s*EDGE,a,-430),(s*EDGE,b,-430),(s*(WALL+16),b,-430),(s*(WALL+16),a,-430)],enamel,(0,0,1))
        quad([(s*EDGE,a,-436),(s*EDGE,b,-436),(s*WALL,b,-436),(s*WALL,a,-436)],inner,(0,0,-1))
    for a,b in ((NOSE,820),(820,640),(640,440),(440,220),(220,0),(0,-200),(-200,REAR),(REAR,BACK)):
        quad([(s*(EDGE+12),a,-1094),(s*(EDGE+12),b,-1094),(s*(EDGE+12),b,-436 if b > 630 else -696),(s*(EDGE+12),a,-436 if b > 630 else -696)],inner,(s,0,0))

    # Beds of the units; on the left a trench stays open for the arm of the throttle.
    out = TROUGH if s < 0 else WALL
    for a,b in ((FRONT+8,220),(220,0),(0,-165),(-165,REAR),(REAR,BACK)):
        quad([(s*EDGE,a,DECK),(s*EDGE,b,DECK),(s*out,b,DECK),(s*out,a,DECK)],shroud,(0,0,1))
    if s < 0:
        for a,b in ((FRONT+8,356),(186,0),(0,REAR),(REAR,BACK)):
            quad([(-TROUGH,a,DECK),(-TROUGH,b,DECK),(-WALL,b,DECK),(-WALL,a,DECK)],shroud,(0,0,1))
        quad([(-TROUGH,186,-836),(-TROUGH,356,-836),(-WALL,356,-836),(-WALL,186,-836)],shroud,(0,0,1))
        quad([(-TROUGH,186,-836),(-TROUGH,356,-836),(-TROUGH,356,DECK),(-TROUGH,186,DECK)],inner,(-1,0,0))
        quad([(-TROUGH,356,-836),(-WALL,356,-836),(-WALL,356,DECK),(-TROUGH,356,DECK)],inner,(0,-1,0))
        quad([(-TROUGH,186,-836),(-WALL,186,-836),(-WALL,186,DECK),(-TROUGH,186,DECK)],inner,(0,1,0))
    # Turned edge of the console, rubbed by legs and sleeves.
    lo, hi = sorted((s*EDGE,s*(EDGE+1.6)))
    box((lo+hi)/2,(REAR+FRONT)/2,DECK+2.2,hi-lo,FRONT-REAR,5,sheetmetal,.5)
    for _ in range(50):
        y = dice.uniform(REAR,FRONT-14)
        stroke(s*(EDGE+.7),y,s*(EDGE+.7),y+dice.uniform(1.5,14),DECK+2.26,dice.uniform(.3,1),dice.choice((worn,steel,worn,rim)))
    # Faces beside the seat, and the rear of the box.
    stops = [440,330,220,110,0,-110,-220,REAR,-440,BACK]
    for a,b in zip(stops,stops[1:]):
        quad([(s*EDGE,a,FLOOR-16),(s*EDGE,b,FLOOR-16),(s*EDGE,b,DECK),(s*EDGE,a,DECK)],wall_,(-s,0,0))
    with inboard(s):
        g = lambda y: -s*y
        # Side of the footwell: one sheet with a large pressed field and a narrow one.
        outline = [(g(y),z) for y,z in ((440,-1096),(NOSE,-1096),(NOSE,-430),(632,-430),(460,-625),(440,-636))]
        fields = [((806,-716),(286,420),30),((616,-740),(44,250),15)]
        holes = [pill(g(c[0]),c[1],*d,r,5) for c,d,r in fields]
        holed(outline,holes,sheetmetal,0,8)
        for hole,((y,z),(w,h),r) in zip(holes,fields):
            tube([(u,v,.4) for u,v in hole+hole[:2]],2.4,sheetmetal,7)
            slab(pill(g(y),z,w+2,h+2,r,5),sheetmetal,-7.6,1)
            ring_ = pill(g(y),z,w-14,h-14,max(5,r-7),5)
            tube([(u,v,-7.6) for u,v in ring_+ring_[:2]],2,sheetmetal,6)
        slab(pill(g(806),-716,206,336,18,4),sheetmetal,-5,2.4)
        for i in range(3):
            slab(pill(g(746+i*60),-716,20,270,9,4),sheetmetal,-3.2,2)
        for u,v in [(g(806)+a*133,-716+b*66) for a in (-1,1) for b in (-2,-1,0,1,2)]:
            dull(u,v,2.6,-7.6,brass)
        for y in (650,962,990):
            for i in range(12 if y > 700 else 10):
                rivet(g(y),-470-i*52,0,2.6,bright if (i*3+y)%4 else rim,1.2)
        for i in range(14):
            rivet(g(662+i*25),-446,0,2.6,bright if i%4 else rim,1.2)
            rivet(g(664+i*25),-1000,0,2.6,bright if i%3 else rim,1.2)
        for y in (470,520,570):
            for i in range(6):
                rivet(g(y),-690-i*60,0,2.6,bright if (i+y)%3 else rim,1.2)
        say(g(806),-564,'ACCESS '+('L' if s < 0 else 'R')+' 39',3,-4.9,caps)
        chips(ccw(outline),0,40,worn)
        # Sheet beside the seat, with stiffeners.
        for y in (330,190,60,-70,-200,-330,-460):
            solid([[(g(y)+u,z,h) for u,h in ((-13,0),(-13,1.4),(-6,1.4),(-4,4),(4,4),(6,1.4),(13,1.4),(13,0))] for z in (FLOOR,DECK-26)],wall_)
        for i in range(30):
            rivet(g(430-i*32),DECK-13,0,2.5,bright if i%3 else rim,1.1,6)
    # Greenish primer that glows in the seams of the box.
    a, b = Vector((s*(EDGE-.6),461,-625.5)), Vector((s*(EDGE-.6),631,-431))
    tube([a,b],1.6,chromate,6); tube([b,(s*(EDGE-.6),NOSE,-431)],1.6,chromate,6)
    tube([a+Vector((s*2.2,-1,.9)),b+Vector((s*2.2,-1,.9))],1.7,sheetmetal,8)
    for _ in range(14):
        k = dice.random()*.95
        tube([(a+Vector((s*1.8,-2,1.9))).lerp(b+Vector((s*1.8,-2,1.9)),q) for q in (k,min(1,k+dice.uniform(.008,.03)))],dice.uniform(.2,.42),dice.choice((worn,rim,rim)),4)
    # Dark step between the quarter panel and the console, with its row of fasteners.
    for p,q,coat in (((464,-622),(452,-650),caps),((452,-650),(447,-698),shroud)):
        quad([(s*EDGE,*p),(s*WALL,*p),(s*WALL,*q),(s*EDGE,*q)],coat,(0,-1,.2))
    solid([[(s*x,y,z) for y,z in ((446,-693),(446,-676),(449,-668),(456,-668),(456,-693))] for x in (EDGE,WALL)],enamel)
    for i in range(7):
        with tilted((s*(304+i*23),445.9,-682),(1,0,0),(0,0,1)):
            dome(0,0,2.4,0,bright if i%3 else rim,1.4,8)

# --- Quarter panels -------------------------------------------------------------------------------------------
TILT = atan2(195,172)


@contextmanager
def front(s):
    """Board that leans back under the instrument panel: 165 wide, from -130 to 130 along the slope."""
    with local(s*372.5,546,-527.5), local(0,0,0,TILT,'X'), local(0,0,-3):
        yield


for s in (-1,1):
    with front(s):
        slab([(-84,-132),(84,-132),(84,132),(-84,132)],caps,-1.4,6)

# Left: emergency power, engine control, landing gear.
with front(-1), tray(-82.5,82.5,46,130,holds=[(72.6,113),(72.6,58),(-75,58)],wear=16):
    dull(73,94,2.2,3,rim); dull(73,76,2.2,3,rim)
    label(-10,124.4,'APU EMGY',2.5)
    hazard(-10,104.5,33,28,3,7.5); chips(ccw(pill(-10,104.5,33,28,1,2)),3.8,16,shell)
    guard(-9,105,14,21,0,3.7,.16,True,False,7)
    loop(pill(-37,104.5,12.6,27,2,3),.6,caps)
    for v in (98.4,110.6):
        turned(-37,v,[(5.2,3),(5,4),(4.2,4.2),(4,3.4)],caps,20)
        loft([oval(-37,v,d,q,q,18) for d,q in ((3,3.8),(5,3.8),(5.8,3))],black)
    label(-44,86,'ENG CTRL',2.5); label(-9,86,'START',2.5)
    quad([(-12,83.6,3.7),(-6,83.6,3.7),(-9,79.6,3.7)],caps,(0,0,1))
    stacked(-63.5,64,'EMGY'); stacked(-24.5,64,'NORM')
    slab(pill(-43,63,26,30,2,2),red,3.9,1.4); chips(ccw(pill(-43,63,26,30,2,2)),3.9,14,worn)
    guard(-45,65.5,17,22,-.18,3.8,.22,True,False,8)
    slab(pill(-9,65,13,22,3,3),shell,3.7,1); tog(-9,65,0,live='START',z=3.6,k=.86,tip=red)
    # Three lamps of the gear, their words on end.
    loop([(16.6,120.4),(27.6,120.4),(27.6,91.6),(33.6,91.6),(33.6,57),(8.4,57),(8.4,91.6),(16.6,91.6)],.7,caps)
    for u,v,word in ((22.1,106,'NOSE'),(14.6,74.4,'LEFT'),(27.4,74.4,'RIGHT')):
        slab(pill(u,v,9.6,28,1.4,2),caps,3.8,1)
        slab(pill(u,v,7.8,26,1,2),shroud,3.9,.4)
        for q in (-1,1):
            stroke(u+q*4.3,v-13.4,u+q*4.3,v+13.4,3.98,.5,led); stroke(u-4.3,v+q*13.5,u+4.3,v+q*13.5,3.98,.5,led)
        with local(u,v,0,-tau/4):
            say(0,0,word,3.1,4.05,led)
    label(63,122.6,'UP',2.5); label(60,51.4,'DOWN',2.3)
    # Slot of the handle, and the knurled wheel beside it.
    slab(pill(58.5,86,7.4,56,1.6,2),caps,3.4,.8); slab(pill(58.5,86,4,52,1.2,2),shroud,3.6,.4)
    with part('Handle GEAR',52,86,-36):
        solid([[(5.2+d,v*k,h) for d,v in ((0,-3.4),(2.6,-3.4),(2.6,3.4),(0,3.4))] for h,k in ((34,1),(56,.9),(61,.7))],casting)
        rod((8,0,55),(-3.4,0,55),2.4,steel,12)
        with local(0,0,55), local(0,0,0,-tau/4,'Y'):
            # Third axis outboard, away from the slot.
            R, n = 12.4, 30
            loft([oval(0,0,d,q,q,36) for d,q in ((-3.6,R*.84),(-2.6,R*.95),(2.8,R*.95),(4,R*.84),(4.2,R*.66),(3.2,R*.6))],caps)
            for i in range(n):
                a = i*tau/n
                solid([[(q*cos(a)-t*sin(a),q*sin(a)+t*cos(a),d) for q,t in ((R*.9,-.75),(R*1.02,-.5),(R*1.02,.5),(R*.9,.75))] for d in (-2.4,2.6)],black)
            loft([oval(0,0,d,q,q,20) for d,q in ((3,R*.42),(5,R*.40),(5.6,R*.3))],bright)
            for i in range(5):
                a = i*tau/5
                disk(R*.55*cos(a),R*.55*sin(a),3.5,1,.4,shroud,7)
        # Red lens on the end of the axle, where the pilot sees it from above and from the seat.
        with local(8.2,0,55), local(0,0,0,tau/4,'Y'):
            loft([oval(0,0,d,q,q,14) for d,q in ((0,5.2),(1,5.2),(1.6,4.4))],casting)
            loft([oval(0,0,d,q,q,14) for d,q in ((1,3.8),(2.8,3.4),(4.2,1.6))],unsafe)

# Left: the panel of the systems, with its screen.
KEYS = [-43,-22.7,-2.4,17.9,38.2]
SX, SY, SW, SH = -2.4,-23.4,108,82
with front(-1), tray(-82.5,82.5,-130,43.6,holds=[(73,31),(73,-108),(-75,32),(-75,-108)],wear=22):
    # Raised plate, its border and the rounded frames of the keys.
    plate_ = rounded([(-66,-126),(66,-126),(66,-86),(81,-86),(81,18),(66,18),(66,41),(-66,41),(-66,18),(-81,18),(-81,-86),(-66,-86)],3,3)
    slab(plate_,shell,4.2,1.6); chips(ccw(plate_),4.2,30); loop(plate_,.45,rim,4.26); scratches(-60,60,-124,38,14,4.2)
    loop(pill(-2.4,32,104,15,2.4,3),.5,rim,4.3)
    for u,word in zip(KEYS,('X','SYS','TAC','IFF','COM')):
        keyed(u,32,word,16.4,9.6,2.7,4.2,0)
    dull(59,31,1.6,4.2,rim)
    glass_ = pill(SX,SY,SW+1,SH+1,3,4)
    ring_ = pill(SX,SY,SW+9,SH+9,6,4)
    holed(ring_,[glass_],shell,5.8,3,shroud); chips(ccw(ring_),5.8,16,rim); loop(ring_,.5,rim,5.86); loop(glass_,.6,caps,5.86)
    slab(pill(SX,SY,SW+2,SH+2,3,4),shroud,3.9,.6)
    screen('SYSTEMS',SX,SY,4.5,SW,SH,shroud)
    for i in range(4):
        v = 7.6-i*20.6
        for q in (-1,1):
            keyed(q*73.4-1,v,'',6.2,16.4,z=4.2)
            stroke(q*73.4-2.4,v,q*73.4+.4,v,8.2,.9,ink)
            x = SX+q*(SW/2+4.9)
            for d in (-.9,.9):
                stroke(x,v+d,x+q*6,v+d*2.2,4.4,.5,caps)
    for u in KEYS:
        keyed(u,-77.6,'',16,6.6,z=4.2); stroke(u-1.6,-77.6,u+1.6,-77.6,8.2,.8,ink)
        for d in (-.9,.9):
            stroke(u+d*1.8-.6,-72.9,u+d*1.8+.8,-69.6,6,.5,ink)
    for u in (-66.4,61.6):
        turned(u,-77,[(8.4,4.2),(8.2,5),(7,5.2)],rim,22)
        loft([oval(u,-77,d,q,q,24) for d,q in ((4,6.8),(13,6.4),(14.2,5.2))],caps)
        for i in range(16):
            a = i*tau/16
            tube([(u+6.7*cos(a),-77+6.7*sin(a),5.4),(u+6.4*cos(a),-77+6.4*sin(a),13)],.45,black,4)
        stroke(u,-77,u+3,-73,14.3,1,ink)
    dull(74,-93,1.4,4.2,rim); label(74.6,-76,'+',2.2,4.2)
    for i,u in enumerate((-57.6,-36.4,-15.2,6,27.2)):
        keyed(u,-95.4,'12345'[i],15.6,13.4,3.4,4.2,0); keyed(u,-114,'67890'[i],15.6,13.4,3.4,4.2,0)
    keyed(52.4,-95.4,'CLR',16.6,13.4,2.8,4.2,0); keyed(52.4,-114,'ENT',16.6,13.4,2.8,4.2,0)

# Right: a plain cover, the captions, and the jettison of the canopy.
with front(1), tray(-82.5,82.5,44,130,holds=[(-72.6,121),(-72.6,54),(74,121),(74,54),(0,122)],wear=26):
    label(46,53,'PANEL R 2',2.2)
with front(1), tray(-82.5,82.5,-58,42.4,holds=[],wear=18):
    outline = pill(3,-7.6,130,98,3,3)
    glass_ = pill(3,-7.6,113,89,1.2,2)
    holed(outline,[glass_],shell,5.4,3.2,caps); chips(ccw(outline),5.4,22); loop(outline,.5,rim,5.46); loop(glass_,.6,caps,5.46)
    slab(pill(3,-7.6,114,90,1.2,2),shroud,3.2,.6)
    screen('CAPTIONS',3,-7.6,3.9,112,88,shroud)
    for u,v in ((-72,29),(75,-46),(-72,-46),(75,29)):
        turned(u,v,[(5.2,3),(5,3.8),(3.6,4),(3.4,3.2)],worn,16); tiny(u,v,2.6,3,steel)
    for u in (-59.4,65.4):
        for v in (-46,-7.6,31):
            tiny(u,v,1.5,5.4,rim)
with front(1), tray(-82.5,82.5,-130,-59.6,holds=[(-72.6,-122),(74,-122),(74,-68)],wear=18):
    label(-30,-66,'CANOPY JETT',2.5)
    turned(-30,-95,[(23,3),(22.6,3.8),(21,4)],rim,36); disk(-30,-95,3.9,21,.6,caps,32)
    turned(-30,-95,[(13,3.9),(12.6,7),(10,8.4),(7,8.6)],enamel,28); rod((-30,-95,6),(-30,-95,20),4.6,steel,14)
    # Handle across the stem: a square bar with black bands, a pale ball in its middle.
    for q in (-1,1):
        v0, v1 = (-95+q*8,-95+q*31)
        solid([[(-30+a*k,v,23+b*k) for a,b in ((-5,-5),(5,-5),(5,5),(-5,5))] for v,k in ((v0,.8),(v0+q*3,1),(v1-q*2,1),(v1,.8))],yellow)
        for i in range(3):
            v = v0+q*(2.4+i*7)
            solid([[(-30+a*1.02,v+(t+a*.35),23+b*1.02) for a,b in ((-5,-5),(5,-5),(5,5),(-5,5))] for t in (0,3.4)],rubber)
    with local(-30,-95,23):
        loft([oval(0,0,9.4*sin(t),9.4*cos(t),9.4*cos(t),24) for t in [-1.4+i*.28 for i in range(11)]],nickel)
    # Black tap of the oxygen.
    label(38,-68,'OXYGEN',2.5); label(62,-94,'ON',2.4); label(14,-94,'OFF',2.4)
    turned(38,-94,[(17,3),(16.6,4.2),(14.4,4.6)],rim,32)
    with local(38,-94,4,-.5):
        loft([oval(0,0,d,q,q,30) for d,q in ((0,14),(5,13.8),(6.4,12.4))],black)
        for i in range(18):
            a = i*tau/18
            tube([(13.9*cos(a),13.9*sin(a),1),(13.7*cos(a),13.7*sin(a),5)],.8,black,4)
        solid([[(u*k,v*k,d) for u,v in ((-4,-13),(4,-13),(4.4,10),(0,14),(-4.4,10))] for d,k in ((5.6,1.06),(17,.96),(18.6,.82))],black)
        stroke(0,0,0,11,18.7,1.2,ink)
    tiny(0,-118,1.6,3,rim)

# --- Left console ---------------------------------------------------------------------------------------------
OUTER, INNER = -418, -291.6
MID = (OUTER+INNER)/2
L = lambda *ys: [(x,y) for x in (OUTER+7,INNER-7) for y in ys]


with desk(OUTER,INNER,356,440,holds=L(433,363),wear=12):
    # Radio: a raised casting with its window, five knobs on a black strip.
    top_ = pill(MID,405,116,58,4,3)
    glass_ = pill(MID,409,83,30,1.6,2)
    holed(top_,[glass_],shell,8,5.2,shroud); chips(ccw(top_),8,24); loop(pill(MID,406,108,50,3,3),.5,rim,8.06); loop(glass_,.7,caps,8.06)
    slab(pill(MID,409,84,31,1.6,2),shroud,5,1)
    screen('RADIO',MID,409,6.4,80,27,shroud)
    slab(pill(MID,374.5,108,17,2,3),caps,4,1.4)
    for i in range(5):
        x = MID-43+i*21.5
        turned(x,374.5,[(7.4,4),(7.2,4.7),(6.5,4.8)],engraving,20)
        with local(x,374.5,4,-(.5,-.2,.1,.9,-.6)[i]):
            loft([oval(0,0,d,q,q,18) for d,q in ((0,6),(2,6))],caps)
            loft([[(u*k,v*k,d) for u,v in ((-4.6,-4.6),(-1.6,-6),(1.6,-6),(4.6,-4.6),(4.4,3),(1.2,7),(-1.2,7),(-4.4,3))] for d,k in ((2,1),(12,.86),(17,.8),(18,.64))],ivory,False)
            stroke(0,1,0,4.6,18.1,.9,caps)
    for i,word in enumerate(('VOL','SQL','CH','BRT')):
        say(MID-32.2+i*21.5,381,word,2,4.15)

with desk(OUTER,INNER,196,354.4,holds=[(OUTER+7,346),(INNER-7,346),(OUTER+7,276),(OUTER+7,204),(INNER-7,204)],wear=30):
    lidded(-399,332,17,15,9); keyed(-399,332,'',12,11)
    facet(-361,330,30,12.4,17); label(-361,311,'FREQ',2.5)
    for a_,word in ((-68,'AA'),(-28,''),(28,'CC'),(68,'DD'),(104,'EE')):
        a = radians(a_)
        disk(-361+sin(a)*15.6,330+cos(a)*15.6,3.3,.9,.3,shroud,8)
        if word:
            label(-361+sin(a)*22,330+cos(a)*21,word,2.2)
    facet(-311,329,-20,10,17,n=10); label(-311,311.6,'CONT',2.5)
    for a_ in (-130,-90,-45,0,45,90,130):
        a = radians(a_); disk(-311+sin(a)*13,329+cos(a)*13,3.3,.8,.3,shroud,8)
    dull(-334,344,2.2); dull(-404,312,2.2)
    words = ('T2','T3','INT','ADR','ECM','CMDS','TR','T1','XPDR','ID','INT','')
    loop(pill(-372,276,84,58,3,3),.55,rim)
    for i,word in enumerate(words):
        x, y = -403+(i%4)*20.6, 295-(i//4)*19.4
        keyed(x,y,word,14.6,13.2,2.1)
        slab(pill(x,y,17.6,16.2,2.4,2),shroud,3.1,.1)
    lidded(-341.2,256.2,17,16,9)
    facet(-309,283,10,10.6,17); label(-309,264,'THRS\nHOLD',2.2)
    label(-309,248,'GAIN',2.4); facet(-309,227,-30,10.6,17,n=10)
    for y in (283,227):
        for a_ in (-120,-60,0,60,120):
            a = radians(a_); disk(-309+sin(a)*13.6,y+cos(a)*13.6,3.3,.8,.3,shroud,8)
    label(-398,238,'IFF\nEMGY',2.3); tog(-398,221,-1,k=1.05); label(-398,203,'OFF',2.4)
    slab(pill(-356,221,24,22,3,3),shell,4,1); loop(pill(-356,221,24,22,3,3),.5,rim,4.06); keyed(-356,221,'T/A',15,13.6,2.3,4)
    dull(-376,204,2); dull(-330,206,2); dull(-378,236,1.6)

with desk(OUTER,INNER,136,194.4,holds=[(OUTER+7,187),(OUTER+7,143),(INNER-7,143),(INNER-7,187)],wear=20):
    label(-394,186,'LAND',2.4); label(-404.6,166,'TAXI',2.2); label(-394,145.8,'OFF',2.4); tog(-386,166,0)
    label(-359,186,'PARK BRK',2.3); tog(-359,166,0,live='BRAKE'); label(-359,145.8,'OFF',2.4)
    stacked(-336,166,'TRIM',2.6,4.8)
    # Black hat in a pale square dish.
    sq = pill(-312,166,31,34,4,3)
    holed(sq,[pill(-312,166,25,27,3,3)],ivory,6.4,4); chips(ccw(sq),6.4,12); slab(pill(-312,166,26,28,3,3),caps,3.6,.6)
    turned(-312,166,[(10.6,3.6),(10.4,6),(7,9),(4.6,9.4)],twine,26)
    loft([oval(-312,166,d,q,q,20) for d,q in ((6,4),(12,4),(13,8.4),(16,8.6),(17.4,7))],caps)
    for i in range(12):
        a = i*tau/12
        tube([(-312+8.6*cos(a),166+8.6*sin(a),13.4),(-312+8.6*cos(a),166+8.6*sin(a),16.4)],.7,black,4)
    for u,v in ((0,5),(0,-5),(5,0),(-5,0)):
        disk(-312+u,166+v,17.8,.9,.5,rim,6)
    for v in (186.6,146):
        dull(-312,v,1.7,3,bright)

with desk(OUTER,INNER,40,134.4,holds=[(OUTER+7,126),(OUTER+7,48),(INNER-7,48),(INNER-7,126)],wear=26):
    label(-390,126,'ANTI COLL',2.5); tog(-392,110,1); label(-396,95,'OFF',2.4)
    label(-393,80,'BRT',2.4); label(-404,66,'DIM',2.4); label(-393,51,'OFF',2.4); tog(-386,66,0); label(-371,82,'NAV',2.4)
    label(-333,126,'FORM',2.5); pointing(-334,86,-150,21,22)
    for a_,word in ((-128,'OFF'),(-62,'1'),(0,'2'),(62,'3'),(122,'4')):
        a = radians(a_)
        disk(-334+sin(a)*24,86+cos(a)*24,3.3,.9,.3,shroud,8)
        label(-334+sin(a)*(31 if len(word) > 1 else 29),86+cos(a)*29,word,2.4)

with desk(OUTER,INNER,-20,38.4,holds=[(OUTER+7,31),(OUTER+7,-12),(INNER-7,31),(INNER-7,-12)],wear=18):
    # Striped handle of the emergency lowering, let into a dark well.
    slab(pill(-385,9,22,50,3,3),caps,3.4,.8); slab(pill(-385,9,16,44,2,3),shroud,3.7,.4)
    with local(-385,30,4), local(0,0,0,-.13,'X'):
        side = [(1,0),(1,12),(-6,16),(-34,16),(-42,11),(-42,2),(-36,0)]
        solid([[(d,a,b) for a,b in side] for d in (-7.4,7.4)],yellow)
        striped([(-7.4,-34,16),(14.8,0,0),(0,28,0)],None,11,.46,.9)
        for q in (-1,1):
            for i in range(3):
                quad([(q*7.5,-36+i*13,.6),(q*7.5,-32+i*13,.6),(q*7.5,-26+i*13,15.6),(q*7.5,-30+i*13,15.6)],rubber,(q,0,0))
            tube([(q*7.4,a,b) for a,b in side[1:6]],.4,worn,5)
    label(-354,11,'EMGY\nGEAR',2.7); label(-318,24,'SEAT',2.4); tog(-318,7,0); label(-318,-9,'DOWN',2.3)

with desk(OUTER,INNER,-92,-21.6,holds=[(OUTER+7,-30),(OUTER+7,-84),(INNER-7,-30),(INNER-7,-84)],wear=20):
    raised = pill(MID+.6,-57,99,58,3,3)
    slab(raised,shell,5,2.4); chips(ccw(raised),5,20)
    hazard(-333.6,-57,50,52,5,15); chips(ccw(pill(-333.6,-57,50,52,1,2)),5.8,30,shell)
    label(-381.2,-35,'EMGY THROTTLE',2.1,5)
    for u,v in ((-386,-47),(-396,-60),(-382,-72)):
        turned(u,v,[(5,5),(4.6,5.6),(3.6,5.7)],rim,14); tiny(u,v,3,5,rim)
    # Its lever, shut away under a pale plate.
    with local(-333,-59,5.8,-.62):
        slab(pill(0,0,15,42,5,4),shell,6,6); chips(ccw(pill(0,0,15,42,5,4)),6,14)
        loft([[(u,v,d) for u,v in pill(0,2,8-q,30-q,3,3)] for d,q in ((6,0),(12,0),(13.4,2))],ivory,False)
        stroke(0,-6,0,12,13.5,1.4,caps); dull(0,-17,2,6)

with desk(OUTER,INNER,-168,-93.6,holds=[(OUTER+7,-101),(OUTER+7,-160),(INNER-7,-101),(INNER-7,-160)],wear=20):
    label(-389,-103,'ENG PERF',2.5); label(-393,-114,'COMBAT',2.5); label(-370,-133,'NORM',2.5); label(-393,-156,'ECON',2.5)
    slab(pill(-392,-134,25,26,2,2),red,3.9,1.4); chips(ccw(pill(-392,-134,25,26,2,2)),3.9,12,worn)
    guard(-394,-133,16,21,-.12,3.8,.2,True,False,8)
    slab(pill(-329,-131,28,52,3,3),caps,3.6,.8)
    guard(-329,-129,18,40,-.1,3.4,.14,False,True,11); label(-306,-131,'FUEL\nSHUT',2.2)

with desk(OUTER,INNER,REAR,-169.6,wear=30,holds=[(OUTER+7,-178),(INNER-7,-178),(OUTER+7,-250),(INNER-7,-250),(OUTER+7,REAR+8),(INNER-7,REAR+8)]):
    # Connector of the anti-g suit, and the door over the ground crew's plug.
    turned(-326,-212,[(26,3),(26,5),(24.4,6.4),(21,6.4),(20,4)],casting,40)
    for i in range(6):
        a = i*tau/6+.3
        hexed(-326+23*cos(a),-212+23*sin(a),2,6)
    turned(-326,-212,[(18.4,3),(18.4,14),(17.4,15.4),(15,15.4),(14.4,12),(14.2,4)],bright,36)
    loft([oval(-326,-212,d,r,r,28) for d,r in ((5,14.2),(11,14.2),(12,13.4))],black)
    label(-383,-181,'ANTI-G',2.5)
    slab(pill(-382,-218,54,56,4,3),shell,5,2.4); chips(ccw(pill(-382,-218,54,56,4,3)),5,20)
    for v in (-200,-236):
        turned(-402,v,[(5.4,5),(5,6),(.1,6.2)],bright,16); box(-402,v,7.2,2,8,1.4,steel,.4)
    label(-378,-212,'EXT INTERCOM',2.2,5); say(-378,-222,'28 V DC',2.2,5.1,caps)
    rod((-355,-242,6),(-355,-194,6),2.2,bright,10)
    slab(pill(-355,-292,96,58,5,3),sheetmetal,6,3.4); chips(ccw(pill(-355,-292,96,58,5,3)),6,24)
    for a in (-1,1):
        for b in (-1,1):
            brassy(-355+a*41,-292+b*22,2.8,6)
    say(-355,-292,'NO STEP',3.4,6.12,caps)
corrugated([(-326,-212,-672),(-327,-222,-646),(-332,-262,-632),(-344,-330,-640),(-352,-420,-650)],12,caps)

# --- Right console --------------------------------------------------------------------------------------------
IN, OUT = 291.6, 409.4
R = lambda *ys: [(x,y) for x in (IN+6.4,OUT-6.4) for y in ys]

with desk(IN,OUT,235,440,wear=44,holds=[*R(431,244),(OUT-6.4,369),(OUT-6.4,307),(IN+6.4,338)]):
    dull(316,424,1.4); dull(330,240,1.6)
    slab(pill(362,424,44,11,1.4,2),card_,3.6,.8); say(362,424,'STOWAGE 39 R',2.2,3.75,caps)
    for u in (342.6,381.4):
        rivet(u,424,3.6,1,steel,.4,6)
    # Rub marks of maps and of the sleeve.
    for _ in range(12):
        x, y = dice.uniform(300,390), dice.uniform(250,410)
        stroke(x,y,x+dice.uniform(3,16),y+dice.uniform(-7,7),3.06,dice.uniform(.06,.12),worn)

with desk(IN,OUT,136,233.4,holds=R(226,183,143),wear=24):
    label(322,226.6,'TEMP',2.5); label(376,226.6,'DEFOG',2.5)
    scale(322,200,16.6,-140,5); pointing(322,200,35,15.6,18)
    scale(376,200,16.6,-140,5); flute(376,200,-150,15.6,19)
    label(306,175,'+',2.8); label(306,146,'-',2.8); tog(306,160.6,0,k=.8)
    for x,word in ((328,'AUTO'),(351,'')):
        keyed(x,161,word,18,18,2.5,3,0)
        loop(pill(x,161,21.4,21.4,2.4,2),.5,rim)
    guard(377,160,14.4,25,0,3,.16,True,True,8)
    label(397,171,'NORM',2.1); label(397,156,'EMGY\nOFF',2.1)

with desk(IN,OUT,28,134.4,holds=R(127,82,36),wear=24):
    scale(319,108,15.8,-60,60,wide=4.6); flute(319,108,0,14.6,19,live='FLOOD'); label(317,85.6,'FLOOD LT',2.4)
    scale(379,108,15.8,-60,60,wide=4.6); flute(379,108,-150,14.6,19); label(381,85.6,'BACK LT',2.4)
    scale(349,75,11.4,-70,70,wide=3.6); flute(349,75,0,10.4,15,live='NVG',n=12); label(349,60,'NVG',2.4)
    scale(349,43,9,-70,70,wide=3); flute(349,43,-60,8.4,13,n=12)
    for x,word in ((314,'AUDIO\nTEST'),(384,'LAMP\nTEST')):
        turned(x,62,[(9.4,3),(9,4.6),(7,5.2),(6,4),(5.8,3.2)],worn,24); disk(x,62,3.4,5.8,.4,shroud,20)
        if x < 349:
            turned(x,62,[(4.4,3.4),(4.2,5.6),(3,6.2),(2.6,5),(2,4.8)],bright,18); disk(x,62,5,2,1,shroud,12)
        label(x,45,word,2.3)
    tog(384,62,-.8,k=.8,z=3.2)

with desk(IN,OUT,-72,26.4,holds=[*R(18,-64),(378,-52),(384,-22),(OUT-6.4,-22)],wear=22):
    # Large pale handle on a stem, with the forked levers that latch it.
    c = (346,-20)
    slab(pill(*c,44,52,4,3),shell,6,3); chips(ccw(pill(*c,44,52,4,3)),6,16)
    for a in (-1,1):
        for b in (-1,1):
            tiny(c[0]+a*17,c[1]+b*21,2.2,6,brass)
    turned(*c,[(12,6),(12,8),(10,10),(8,10.4)],bright,28)
    with local(*c,6,.62):
        for q in (-1,1): # Two bars of the fork, bent up at their ends.
            solid([[(q*7+u,v,h+d) for u,d in ((-2.6,0),(2.6,0),(2.6,4),(-2.6,4))] for v,h in ((-38,13),(-30,7),(-6,6),(6,6),(28,10),(40,17))],ivory)
            tube([(q*7+q*2.6,v,h+4) for v,h in ((-38,13),(-30,7),(-6,6),(6,6),(28,10),(40,17))],.4,worn,5)
            rod((q*4,0,8.4),(q*12,0,8.4),3,steel,10)
        solid([[(u,v,h) for u,v in pill(0,34,22,9,3,3)] for h in (14,19)],ivory)
        solid([[(u,v,h) for u,v in pill(0,-34,18,8,3,3)] for h in (11,15)],casting)
        for v in (-12,14):
            hexed(0,v,3,8,steel)
    rod((*c,8),(c[0]+4,c[1]+6,46),7,ivory,20,5.6)
    with local(c[0]+4,c[1]+6,46), local(0,0,0,-.16,'X'), local(0,0,0,.12,'Y'):
        loft([oval(0,0,d,q,q*1.08,40) for d,q in ((-3,7),(-1,15),(2,20.4),(6,22.6),(11,22.4),(15,19.6),(17.6,14.4),(18.8,7))],ivory)
        turned(0,0,[(22.5,6),(22.9,7.4),(22.5,8.8)],worn,40)
    label(388,6,'CANOPY',2.2)

with desk(IN,OUT,-196,-73.6,holds=R(-81,-188),wear=20):
    # Black box of the communication leads: two ribbed halves and the drum beside them.
    slab(pill(348,-134,78,92,3,3),enamel,8,5.6); chips(ccw(pill(348,-134,78,92,3,3)),8,16,rim)
    for v in (-112,-156):
        solid([[(348+u,v+b,h) for b,h in ((-18,8),(-18,22),(-14,27),(14,27),(18,22),(18,8))] for u in (-34,34)],black)
        for u in (-36,36):
            solid([[(348+u+d,v+b*1.08,h) for b,h in ((-18,8),(-18,23),(-14,29),(14,29),(18,23),(18,8))] for d in (-2,2)],enamel)
            tiny(348+u,v+11,1.2,28,steel)
        for i in range(5):
            box(348,v-10+i*5,28,60,1.6,1.4,caps,.3)
        box(348,v-19.4,14,58,1.4,3,red,.2)
        tube([(314,v-14,27.2),(382,v-14,27.2)],.35,rim,5); tube([(314,v+14,27.2),(382,v+14,27.2)],.35,rim,5)
    rod((311,-134,18),(299,-134,18),15,caps,22,13); rod((299,-134,18),(297,-134,18),10,rim,16)
    bundle([(299,-134,18),(294,-150,22),(293,-190,18),(296,-240,16),(300,-300,14)],5,2,[card_,card_,twine],4,3)
    slab(pill(392,-130,14,30,2,2),card_,3.8,.8)
    with local(392,-130,0,tau/4):
        say(0,1.8,'COMM 214',2.2,3.95,caps); say(0,-2.8,'28 V DC',2.2,3.95,caps)

with desk(IN,OUT,REAR,-197.6,holds=[*R(-206,REAR+8),(IN+6.4,-262),(OUT-6.4,-262)],wear=32):
    # Stowage of the charts: folded sheets under a strap.
    slab(pill(356,-264,84,108,4,3),sheetmetal,7,4.4); chips(ccw(pill(356,-264,84,108,4,3)),7,22)
    for i,(w,h,a,c) in enumerate(((74,98,0,card_),(70,94,.02,cream),(72,84,-.03,card_),(58,88,.015,cream))):
        with local(356,-264+i*2,0,a):
            box(0,0,9+i*2,w,h,1.8,c,1)
    with local(356,-262,0,.015):
        say(0,28,'EN ROUTE CHART',2.6,15.2,caps); say(0,20,'LOW ALTITUDE',2.3,15.2,caps)
        for i in range(6):
            stroke(-20,8-i*6,dice.uniform(2,20),8-i*6,15.12,.7,rim)
    ribbon([((314,-280,8),(0,1,0)),((316,-280,13),(0,1,0)),((330,-280,16.6),(0,1,0)),((382,-280,16.6),(0,1,0)),((396,-280,13),(0,1,0)),((398,-280,8),(0,1,0))],15,twine)
    box(352,-280,19,14,18,2.6,bright,2)

# --- Board above the right console ------------------------------------------------------------------------------
LEAN = atan2(66,86)


def lay(w, h=0):
    """Place across the board, from its inner edge outward, as right and up."""
    return 366+w*cos(LEAN)-h*sin(LEAN), -618+w*sin(LEAN)+h*cos(LEAN)


@contextmanager
def board():
    """Frame of the board: the first axis runs aft, the second one outboard and up."""
    x, z = lay(0,-3)
    with tilted((x,0,z),(0,-1,0),(cos(LEAN),0,sin(LEAN))):
        yield


a, b, c, d = lay(.6,-1.6), lay(61,-1.6), lay(108,-1.6), lay(50,-1.6)
solid([[(x,y,z) for x,z in (a,b,(b[0]-1,-604),(WALL,-610),(WALL,-692),(412,-692),(412,-642),(370,-630))] for y in (432,271)],enamel)
solid([[(x,y,z) for x,z in (a,c,(WALL,-552),(WALL,-692),(412,-692),(412,-642),(370,-630))] for y in (271,97)],enamel)
solid([[(x,y,z) for x,z in (d,c,(WALL,-552),(WALL,-692),(412,-692))] for y in (97,-60)],enamel)
for y in (84,20,-46): # Side of the box that carries the rear half.
    with tilted((411.4,y,-672),(0,-1,0),(0,0,1)):
        dome(0,0,2.8,0)

with board():
    with tray(-430,-374,1,61,holds=[(-424,7),(-380,55)],wear=14):
        label(-392,9.4,'JETTISON',2.4); label(-416,20,'WPN',2.3); label(-388,20,'TANK',2.3)
        bubble(-414,40,12.4); bubble(-387,40,12.4)
    with tray(-372.4,-309,1,61,holds=[],wear=14):
        # Pale knob over a plate with red bars.
        slab(pill(-340.6,31,58,54,5,3),card_,3.9,1.2)
        for i in range(-5,6):
            t = i*13.4
            pts = clip([(t-3.4-27,-26.6),(t+3.2-27,-26.6),(t+3.2+27,26.6),(t-3.4+27,26.6)],28.4)
            if len(pts) > 2:
                plank([(-340.6+u,31+v,4) for u,v in pts],red)
        chips(ccw(pill(-340.6,31,58,54,5,3)),3.9,12)
        for u,v in ((-363,52),(-318,52),(-318,10),(-363,10)):
            turned(u,v,[(3.4,3.9),(3.2,4.5),(1.6,4.7)],card_,12); tiny(u,v,2,3.9,brass)
        turned(-341,28,[(18,3.9),(17.6,6),(15,6.6)],ivory,36)
        rod((-341,28,5),(-341,25,20),8,ivory,24,9)
        with local(-341,23,19), local(0,0,0,.14,'X'):
            loft([oval(0,0,d,q,q,36) for d,q in ((0,14),(1.6,16.2),(9,16.2),(11,14.8))],ivory)
            for i in range(-3,4):
                box(i*4,0,12.4,2,2*(14.2**2-(i*4)**2)**.5,2.4,ivory,.5)
            for i in range(24):
                q = i*tau/24
                tube([(16.2*cos(q),16.2*sin(q),2),(16.2*cos(q),16.2*sin(q),9)],.6,ivory,4)
        label(-341,55,'AIR',2.4,4.1)
    with tray(-307.4,-272.6,1,61,holds=[(-301,55)],wear=12):
        slab(pill(-286,34,22,50,2,2),caps,3.6,.8)
        guard(-286,28,19,42,0,3.4,.14,True,False,11)
        turned(-286,52,[(3.4,3.6),(3.2,5),(2,5.4)],nickel,14)
        stacked(-302.2,28,'FUEL',2.2,4.2)

    # Narrow row of switches.
    with tray(-271,-98,1,48,holds=[(-265,7),(-104,7),(-104,42),(-265,42)],wear=20):
        for x in (-241,-215,-203,-169,-136):
            stroke(x,3,x,46,3.1,.6,caps); stroke(x+.5,3,x+.5,46,3.1,.3,worn)
        loft([[(u,v,d) for u,v in pill(-254,24,21-q,30-q,3,3)] for d,q in ((2.6,0),(9,0),(11,2.6))],black,False)
        for i in range(3):
            box(-254,16+i*8,11.6,13,4,2,caps,.8)
        def low(x, name, lean=1, fence=False):
            if fence:
                cheeks(x,26,34,3,10,20)
            tog(x,27,lean,k=.88); label(x,8.4,'OFF',2.2); label(x,43.2,name,2)
        low(-228,'SPARE',-1); low(-186,'OBOGS',1,True); low(-152.6,'RAIN',-1); low(-120,'PITOT',1)
        slab(pill(-209,24.6,10,24,2,2),caps,3.7,.8); loop(pill(-209,24.6,9,23,2,2),.4,ink,3.8)
        for v in (19,30):
            turned(-209,v,[(4.2,3.7),(4,4.4),(3.2,4.6)],rim,16); disk(-209,v,4,3.2,.4,shroud,14)

    # The wider half: four windows under a clear lid, then the switches that wake the aircraft.
    outline = [(-270,50),(40,50),(58,56),(58,92),(34,107.4),(-270,107.4)]
    pts = ccw(outline)
    slab(pts,shell,3,4.4); chips(pts,3,40); scratches(-262,40,54,104,26,3); loop(rounded([(-267,53),(36,53),(55,58),(55,90),(32,104.6),(-267,104.6)],2,2),.35,rim,3.06)
    for u,v in ((-264,56),(-264,101.6),(-60,56),(48,60),(48,88),(-8,101),(-8,56)):
        brassy(u,v,3)
    unit = pill(-222,79,80,42,2,2)
    slab(unit,rim,4.4,2); slab(pill(-222,79,76,38,2,2),caps,4.8,1); chips(ccw(unit),4.4,20,steel)
    for i,word in enumerate(('EMIT','SILENT','SPARE','ACP')):
        x = -249+i*18
        loft([[(u,v,d) for u,v in pill(x,76,16.4-q,24-q,1,2)] for d,q in ((4,0),(6.4,0),(7.2,1.2))],caps,False)
        loop(pill(x,76,14.6,22,1,2),.3,rim,7.26)
        with local(x,76,0):
            say(0,-6.4,word,2.1,7.3)
    ends = [(-261.6,58.4),(-182.4,58.4),(-182.4,99.6),(-261.6,99.6)]
    top_ = [(-259,61,15),(-185,61,15),(-185,97,15),(-259,97,15)]
    plank(top_,clear)
    for i in range(4):
        j = (i+1)%4
        plank([(*ends[i],4.6),(*ends[j],4.6),top_[j],top_[i]],clear)
        tube([top_[i],top_[j]],.55,cream if i%2 else worn,5); tube([(*ends[i],4.6),top_[i]],.5,cream,5)
        tube([(*ends[i],4.9),(*ends[j],4.9)],.7,worn,5)
    rod((-256,99.4,8),(-188,99.4,8),1.8,bright,10)
    for x,name,live in ((-164,'MAIN BATT','BATT'),(-134,'AVIONICS','POWER'),(-104,'RADAR','RADAR')):
        tog(x,79,0,live=live,k=1.08); label(x,59.6,'OFF',2.4); label(x,99.6,name,2.2)
        stroke(x+15,56,x+15,103,3.1,.3,rim)
    cheeks(-73,79,34,3,12,25)
    slab(pill(-73,79,16,22,3,3),red,3.5,.8)
    with local(-73,79,0,tau/2): # Turned round: the lever goes inboard, to WAR, when it is on.
        tog(0,0,0,live='ARM',k=1.08)
    label(-73,57.6,'WAR',2.5); label(-73,100.6,'PEACE',2.5)
    label(-34,101,'THRM BATT',2.4)
    slab(pill(-35,78,34,30,3,3),caps,3.7,.8); slab(pill(-35,78,13,22,3,3),red,4.2,.8); tog(-35,78,-1,k=.85,z=4)
    body = [[(u,v,h) for u,v in pill(-35,78,34-q,30-q,8,4)] for h,q in ((3.8,0),(15,2),(20,7),(22,14))]
    loft(body,clear)
    for h,q in ((4.4,-.4),(15.4,2.4)):
        ring_ = pill(-35,78,34-q,30-q,8,4)
        tube([(u,v,h) for u,v in ring_+ring_[:1]],.45,cream,5)
    for i in (2,7,12,17): # Its four corners.
        tube([body[k][i] for k in range(3)],.35,cream,4)
    turned(-56,66,[(3.4,3),(3.2,4.4),(2,5)],rim,12)
    say(16,79,'CAUTION',2.6,3.12,rim); say(16,73,'DISARM BEFORE OPENING',2.2,3.12,rim)

# Trench outboard of the front half: looms and a black strap.
bundle([(446,436,-590),(444,380,-592),(446,330,-588),(446,268,-594)],6,2.4,[rubber,twine,rubber,sleeve],5,3)
tube(arc([(430,436,-596),(432,360,-597),(430,300,-596),(428,266,-600)],4),3,caps,8)
for y in (410,346,296):
    box(438,y,-584,34,9,3,casting,1)
    with local(428,y,-584):
        dome(0,0,2.4,0)

# What feeds the board, behind it: white and yellow connectors, braided leads, a crumpled foil.
for (x,y,z),way,coat,band,ends in (((428,-62,-640),(-.10,-1,.10),cream,yellow,((424,-150,-636),(420,-200,-658),(424,-262,-676),(430,-330,-680))),
        ((444,-62,-606),(0,-1,-.16),card_,yellow,((444,-150,-634),(442,-220,-660),(440,-300,-676),(440,-350,-684))),
        ((428,-62,-672),(0,-1,.05),black,cream,((430,-130,-676),(440,-210,-682),(446,-330,-684)))):
    end = plug((x,y,z),way,8.4,coat,22,band)
    tube(arc([end,*[Vector(p) for p in ends]],5),4.4,sleeve,9)
    for i in range(8): # Lacing over the braid.
        p = Vector(ends[0]).lerp(Vector(ends[1]),i/8)
        tube([p+Vector((-4.8,0,0)),p+Vector((0,1,4.8)),p+Vector((4.8,2,0))],.5,card_ if i%2 else twine,4)
box(442,-64,-566,22,8,14,bright,1); box(436,-70,-574,10,14,10,card_,2)
tube([(424,-70,-592),(424,-84,-590),(434,-92,-588),(448,-88,-590)],2.4,yellow,8)
for i in range(9):
    flake((444+dice.uniform(-8,8),-72-i*3,-580+dice.uniform(-6,6)),(dice.uniform(-.8,.2),dice.uniform(-.9,-.1),dice.uniform(.3,1)),(1,0,0),dice.uniform(5,9),dice.uniform(3,6),dice.choice((bright,steel)))

# --- Throttle ---------------------------------------------------------------------------------------------------
PIVOT = Vector((-400,328,-805)) # It turns far below the console; the head is 260 mm above.


def limb(rows, coat, n=36, power=.92):
    """Cast body along a path: rows of (right, forward, up, half width, half depth)."""
    out = []
    for i,(x,y,z,a,b) in enumerate(rows):
        p, q = rows[max(i-1,0)], rows[min(i+1,len(rows)-1)]
        way = (Vector(q[:3])-Vector(p[:3])).normalized()
        u = Vector((1,0,0)); u = (u-way*u.dot(way)).normalized()
        v = way.cross(u)
        out.append([Vector((x,y,z))+u*s+v*t for s,t,_ in oval(0,0,0,a,b,n,power)])
    solid(out,coat,True)
    return out


def rub(rows, first, last, count, where, size=2.2):
    """Enamel gone from a cast body, mostly along the line that hands touch."""
    n = len(rows[0])
    for _ in range(count):
        j, i = dice.randrange(first,last), (where+round(dice.gauss(0,1.7)))%n
        p, q, r = rows[j][i], rows[j][(i+1)%n], rows[j+1][i]
        c = sum(rows[j],Vector())/n
        m = (q-p).cross(r-p).normalized()
        m = m if m.dot(p-c) > 0 else -m
        flake(p.lerp(q,dice.random()).lerp(r,dice.random())+m*.22,m,r-p,dice.uniform(.5,size),dice.uniform(.25,.6),dice.choice((rim,rim,rim,steel)))


def at(x, y, z):
    return tuple(Vector((x,y,z))-PIVOT)


with part('Throttle',*PIVOT):
    path = [(-438,214,-772,14,13),(-438,230,-738,14.4,15),(-438,252,-706,14.8,16.5),(-438,276,-676,15,18),(-434,299,-645,16.4,19.6),
        (-416,315,-615,20.4,21),(-402,324,-586,21.8,22.4),(-392,328,-560,23,24),(-386,329,-538,23.6,25),(-384,329,-520,22,24),(-383,329,-509,17,19),(-383,329,-503.6,9,10)]
    body = limb(finer([(*at(*r[:3]),*r[3:]) for r in path],4),caps)
    n = len(body[0])
    # Joints of the casting, its screws, and paint rubbed off by the glove.
    for j in (17,29):
        tube(body[j]+body[j][:1],.5,shroud,4)
        tube([p.lerp(sum(body[j],Vector())/n,-.012)+Vector((0,.2,.9)) for p in body[j][20:33]],.3,rim,4)
    rub(body,30,43,34,29,2.6); rub(body,14,30,16,27,1.6)
    for j,i in ((15,33),(20,28),(25,34),(32,27),(27,3),(19,5)):
        p, c = body[j][i], sum(body[j],Vector())/n
        with aimed(p-(p-c).normalized()*.8,p-c):
            dome(0,0,2.6,0,bright if i%2 else rim,1.6,8)
    # Drum across the top, toward the pilot: rings of bare metal round a hat.
    with aimed(at(-377,309,-517),(.46,-.80,.40)):
        loft([oval(0,0,d,q,q,32) for d,q in ((-16,13),(4,14.4),(9,14.4),(10.4,13.4))],caps)
        turned(0,0,[(13.6,10),(13.4,11.8),(11.4,12.2),(10.8,10.4)],nickel,32)
        turned(0,0,[(10.4,10.4),(10.2,11.4),(8,11.6),(7.6,9)],rim,28); disk(0,0,10,8,.4,shroud,24)
        loft([oval(0,0,d,q,q,20) for d,q in ((9,3.4),(13,3.4),(14,6.6),(17,6.8),(18.4,5))],black)
        for i in range(4):
            a = i*tau/4+.4
            disk(4*cos(a),4*sin(a),18.8,.9,.5,rim,6)
    # Block on the inner side, for the thumb: slide, pale buttons, a small hat.
    with aimed(at(-366,322,-548),(1,-.20,.10)):
        pad = rounded([(-17,-34),(12,-34),(17,-24),(17,24),(8,32),(-10,32),(-17,22)],5,4)
        solid([[(u*k,v*k,d) for u,v in pad] for d,k in ((-12,1.04),(4,1),(7,.95),(8,.88))],black)
        ring_ = [(u*.965,v*.965,6.4) for u,v in ccw(pad)]
        for i in (1,9,16,23,29):
            tube(ring_[i:i+4],.42,rim,4)
        with local(-3,6,8):
            slab(pill(0,0,13,26,3,3),shroud,.5,1)
            solid([[(u,v,d) for u,v in pill(0,2,10-q,16-q,2,2)] for d,q in ((.4,0),(4.4,0),(5.6,1.4))],caps)
            for i in range(6):
                box(0,-3.6+i*2.3,6.5,7.6,.9,1.2,rim,.2)
        for u,v,r in ((8,20,3.6),(9.4,8,3.2),(8.6,-6,3.6)):
            turned(u,v,[(r+1.6,7.6),(r+1.5,8.8),(r+.4,9.2),(r,8.2)],rim,16)
            loft([oval(u,v,d,q,q,16) for d,q in ((7.8,r*.92),(10.4,r*.92),(11.2,r*.7))],cream)
        with local(-3,-20,7.6):
            turned(0,0,[(8,0),(7.8,1.8),(6,2.8),(4,2.8)],caps,22)
            loft([oval(0,0,d,q,q,16) for d,q in ((1,2.6),(6,2.6),(7,5),(9.4,5),(10.4,3.8))],ivory)
        for u,v in ((-13,-28),(12,28)):
            tiny(u,v,1.5,7.7,bright)
    # Trigger ahead, and the finger rest.
    solid([[at(x,y,z) for y,z in ((349,-540),(360,-544),(364,-556),(359,-572),(350,-578))] for x in (-394,-376)],black,False)
    with aimed(at(-399,352,-530),(-.4,.8,.4)):
        loft([oval(0,0,d,q,q,16) for d,q in ((-4,5.6),(4,5.6),(5.4,4.2))],ivory)

# Slotted quadrant behind it: a black cheek on the wall, a cover plate, cables and brackets.
with local(0,0,DECK):
    for y0,y1 in ((358,438),(-330,184)): # Strip between the console and the wall.
        slab([(-TROUGH-1,y0),(-TROUGH-1,y1),(-WALL+.5,y1),(-WALL+.5,y0)],enamel,3,4)
        chips(ccw([(-TROUGH-1,y0),(-TROUGH-1,y1),(-WALL+.5,y1),(-WALL+.5,y0)]),3,24,rim)
    for y in (426,370,-60,-120,-180,-240,-310):
        brassy(-428,y,3)
    for s in (-1,1): # Lips of the trench, frayed by the arm.
        x = -438+s*17.6
        box(x,271,5,2.4,170,5,enamel,.6)
        for _ in range(12):
            y = dice.uniform(190,350); stroke(x,y,x,y+dice.uniform(2,9),5.05,dice.uniform(.4,1),dice.choice((rim,steel)))
    pts = [(411,-330),(411,-64),(WALL-.5,-64),(WALL-.5,-330)] # The same strip on the right, behind the board.
    slab(pts,enamel,3,4); chips(ccw(pts),3,20,rim)
    for y in (-110,-190,-318):
        brassy(419,y,3)
quad([(-TROUGH-1,190,-742),(-TROUGH-1,352,-742),(-TROUGH-1,352,-692),(-TROUGH-1,190,-692)],enamel,(-1,0,0))
with wall(-1,100,-640):
    cheek = rounded([(-74,-50),(86,-50),(100,-34),(96,-6),(60,22),(8,40),(-50,30),(-74,-6)],10,4)
    slab(ccw(cheek),enamel,9,9); chips(ccw(cheek),9,34,rim)
    tube([(u,v,9) for u,v in cheek+cheek[:1]],1.4,enamel,5)
    groove = rounded([(-40,-20),(66,-14),(66,-4),(-40,-10)],4,3)
    slab(ccw(groove),shroud,9.3,.6); loop(ccw(groove),.8,rim,9.4)
    for u,v in ((-62,-38),(-62,14),(6,28),(74,2),(86,-38),(12,-40)):
        dome(u,v,3.4,9,bright if u > 0 else nickel)
    # Plate on stand-offs, as in the real one, and the rounded lever that lies along it.
    lid = rounded([(-10,-12),(58,-6),(64,30),(40,42),(-6,34)],8,4)
    slab(ccw(lid),caps,24,3); chips(ccw(lid),24,14,rim)
    tube([(u,v,23) for u,v in lid+lid[:1]],1.2,caps,5)
    for u,v in ((0,-2),(48,2),(50,26),(4,26)):
        rod((u,v,8),(u,v,22),2.6,steel,8); tiny(u,v,2.2,24,bright)
    tube(arc([(70,16,14),(30,-14,22),(-20,-24,22),(-66,-30,18)],5),6.4,caps,12)
    loft([oval(-66,-30,d,q,q,16) for d,q in ((9,5),(12,7.4),(22,7.4),(25,5))],caps)
    for u0 in (0,10):
        tube(arc([(-74,2+u0*.6,12),(-40,8+u0*.4,16),(-14,14+u0,18),(20,16+u0,18)],5),2,(steel,rubber)[u0 > 0],7)
    rod((-36,8,16),(-30,9,16.6),4,brass,10); rod((-52,6,14),(-47,7,14.4),4,nickel,10)
    box(-34,-34,18,18,9,10,bright,1); box(-54,14,16,10,16,8,casting,1)

# --- Walls ----------------------------------------------------------------------------------------------------------
for s in (-1,1):
    g = lambda y: -s*y # Along the wall, in its own frame.
    low = -560 if s < 0 else -545
    # Long strips folded over the joints, and shallow beads pressed in between.
    with wall(s,0,0):
        for y0,y1,z,h in ((-300,250,-418,38),(262,430,-418,38)):
            strip = pill(g((y0+y1)/2),z,y1-y0,h,12,4)
            slab(strip,enamel,3,3); chips(ccw(strip),3,30,rim)
            for i in range(5 if y1-y0 > 300 else 3):
                k = 5 if y1-y0 > 300 else 3
                dome(g(y0+18+i*(y1-y0-36)/(k-1)),z,3.8,3,nickel if i%2 else bright)
        for y in (400,330,180,110,20,-50,-160,-230,-300,-420,-500):
            z0, z1 = -446, (low if y > -80 else -640)
            row = []
            for k,q in ((0,.2),(.02,.75),(.06,1),(.94,1),(.98,.75),(1,.2)):
                row.append([(g(y)+11*q*cos(t*tau/10),z1+(z0-z1)*k,4*q*sin(t*tau/10)) for t in range(6)])
            solid(row,wall_,True)
        for y in (437,365,290,215,145,60,-15,-105,-195,-265,-360,-460,-540):
            for i in range(5):
                z = -450-i*48
                if s < 0 or y < -80 or z > -548:
                    dome(g(y),z,2.8,0,(rim,bright,rim,steel)[(i+y)%4],1.8,8)
    # Fins that carry the sill.
    for y in (392,300,208,120,30,-60,-150,-240,-330,-420,-510):
        web = [(WALL,HIGH-1),(WALL-22,HIGH-1),(WALL-22,HIGH-7),(WALL-8,HIGH-46),(WALL,HIGH-52)]
        solid([[(s*a,y+d,b) for a,b in web] for d in (-1.6,1.6)],enamel)
        tube([(s*(WALL-22),y,HIGH-7),(s*(WALL-8.4),y,HIGH-46)],1.9,enamel,6)
        tube([(s*(WALL-22.8),y-1.2,HIGH-9),(s*(WALL-15),y-1.2,HIGH-30)],.4,rim,4)
    # Pale rope of the seal under the sill, looms in their clips, the lacing cord.
    line = lambda y,z,off: (s*(WALL-off),y,z)
    for q in range(3):
        tube([line(430-i*4,-378+1.6*sin(i*1.1+q*tau/3),9+1.6*cos(i*1.1+q*tau/3)) for i in range(246)],1.7,rope if q else strand,6)
    ys = (436,340,250,160,70,-20,-110,-200,-290,-380,-470,-552)
    bundle([line(y,-470+(i%2)*4,12) for i,y in enumerate(ys)],6,2.2,[rubber,rubber,twine,rubber,casting],22,3)
    tube(arc([line(y,-486-(i%2)*2,10) for i,y in enumerate(ys)],3),3.2,rail,8)
    tube(arc([line(y,-396,9) for y in ys],2),2,casting,6)
    for y in (416,318,232,140,52,-36,-128,-216,-306,-400,-490):
        with wall(s,y,-478,3):
            box(0,-1,14,8,32,4,casting,1.4); dome(0,12,2.4,14,bright); dome(0,-14,2.4,14,bright)
    # Vertical bracket by the instrument panel.
    with wall(s,448,-500):
        slab(pill(0,0,14,240,3,3),enamel,12,12)
        for i in range(6):
            dome(0,-100+i*40,2.8,12,bright if i%2 else rim)

# Curved fin on the left wall, a clip with papers, a data plate.
fin = [(-WALL,-4,-520),(-(WALL-20),-14,-545),(-(WALL-30),-34,-585),(-(WALL-30),-52,-625),(-(WALL-18),-66,-660),(-WALL,-70,-672)]
solid([[(x,y+d,z) for x,y,z in fin] for d in (-1.2,1.2)],enamel); tube([(x,y,z) for x,y,z in fin],1.1,rim,5)
with wall(-1,-128,-560):
    slab(pill(0,0,62,26,2,2),card_,4,1); slab(pill(0,0,59,23,1.4,2),caps,4.3,1)
    for i,word in enumerate(('THROTTLE LINK','CHECK AT 400 HR','REF 39-214-25')):
        say(0,6.4-i*6.4,word,2.3,4.45)
    for u in (-28,28):
        rivet(u,0,4.3,1.2,steel,.4,6)
# Paint worn through to the coat below along the lower rear edge.
with wall(-1,0,0):
    for y,z,r in ((-92,-590,4),(-120,-618,6),(-146,-642,7),(-182,-660,5),(-226,-668,4)):
        for _ in range(9):
            flake((y+dice.uniform(-r,r)*2.6,z+dice.uniform(-r,r)*1.4,.3),(0,0,1),(1,-.5,0),dice.uniform(.8,3.4),dice.uniform(.4,1.4),rim)
    for _ in range(60):
        flake((dice.uniform(-300,430),dice.uniform(-690,-350),.3),(0,0,1),(1,dice.uniform(-.6,.6),0),dice.uniform(.5,2.4),dice.uniform(.3,.8),dice.choice((rim,rim,primer)))
with wall(1,0,0):
    for _ in range(50):
        flake((dice.uniform(-430,300),dice.uniform(-540,-350),.3),(0,0,1),(1,dice.uniform(-.6,.6),0),dice.uniform(.5,2.4),dice.uniform(.3,.8),dice.choice((rim,rim,primer)))
# Braided cord with pale stitches that runs aft from the quadrant.
cord = arc([(-446,44,-650),(-441,0,-664),(-437,-60,-674),(-436,-140,-678),(-438,-230,-680),(-440,-330,-676)],8)
tube(cord,4.2,rubber,9)
for a,b in zip(cord,cord[1:]):
    for k in (.1,.35,.6,.85):
        p = a.lerp(b,k)
        for q in (-1,1):
            tube([p+Vector((q*4.1,-1,1)),p+Vector((q*1.6,1.2,4.2))],.42,card_,4)

# --- Guard plates beside the shins, and the flag --------------------------------------------------------------------------
for s in (-1,1):
    # Green one with a round tip, black finger behind it.
    for x0,x1,pts,coat in ((284.6,287.4,rounded([(480,-590),(472,-558),(458,-560),(398,-652),(204,-668),(196,-676),(196,-712),(480,-712)],14,6),olive),
            (289.2,291.4,rounded([(488,-560),(484,-534),(472,-536),(436,-640),(410,-700),(474,-700)],9,6),black)):
        solid([[(s*x,y,z) for y,z in pts] for x in (x0,x1)],coat)
        edge = [(s*(x0+x1)/2,y,z) for y,z in pts]
        for i in range(0,len(edge)-8,1):
            a, b = Vector(edge[i]), Vector(edge[i+1])
            if (b-a).length > 20:
                for _ in range(round((b-a).length/11)):
                    k, w = dice.random()*.94, Vector((dice.choice((-1,1))*(x1-x0)/2,0,.05))
                    tube([a.lerp(b,k)+w,a.lerp(b,min(1,k+dice.uniform(1,9)/(b-a).length))+w],dice.uniform(.2,.45),dice.choice((rim,worn,steel)),4)
    for y,z in ((464,-590),(436,-640),(390,-670),(330,-676),(270,-682),(214,-684)):
        with inboard(s,y,z), local(0,0,2.4):
            dome(0,0,2.8,3,bright if y%40 else rim)
    for y in (430,300,215): # Lugs that hold them to the console.
        box(s*294,y,DECK+9,10,14,9,casting,1); dull(s*294,y,1.8,DECK+9,bright)

# Flag of the safety pin, hung over the edge of the right plate.
flag = [((302,402,-634),(1,0,0)),((303,396,-641),(1,.1,0)),((303,383,-655),(1,.12,0)),((303,367,-667),(1,.1,0)),((302,349,-675),(1,.06,0)),((301,332,-680),(1,0,0))]
ribbon([(p,a) for p,a in flag],19,red,1.6,False)
pts = arc([p for p,_ in flag],4)
for i,c in enumerate('SAFE'):
    p, q = pts[4+i*4], pts[5+i*4]
    way = (p-q).normalized()
    with tilted(p,(1,.1,0),way), local(0,0,1.0):
        say(0,0,c,6.6,.25)
rod((302,404,-630),(288,412,-626),2,steel,10); tube([(292,408,-630),(297,418,-620),(306,410,-622),(302,402,-632)],1.1,steel,6)
box(302,406,-628,16,6,6,caps,1)

# --- Rear wall, and the shelf ahead of it --------------------------------------------------------------------------------------------
for s in (-1,1):
    for x,y,w,l,h in ((344,-446,100,206,64),(426,-404,56,132,46),(426,-520,56,78,82)):
        with local(s*x,y,DECK):
            loft([[(a,b,d) for a,b in pill(0,0,w-q,l-q,6,3)] for d,q in ((-3,0),(h-4,0),(h,7))],enamel,False)
            chips(ccw(pill(0,0,w-7,l-7,6,3)),h,16,rim)
            for a in (-1,1):
                for b in (-1,1):
                    dull(a*(w/2-11),b*(l/2-11),2.6,h,bright)
            for i in range(int(l/22)):
                box(0,-l*.3+i*11,h+3,w*.5,4,4,plate,1)
            if l > 100 and w > 60:
                slab(pill(0,l/2-22,54,15,1.4,2),card_,h+1,1)
                say(0,l/2-19,'UNIT '+str(x%7)+' 28 V DC',2.2,h+1.1,caps); say(0,l/2-25,'REF 39-'+str(1000+x),2.2,h+1.1,caps)
            for u in (-.25,.25):
                plug((w*u,l/2-2,h*.5),(0,1,0),7,casting,16)
    with tilted((s*373.5,BACK,-470),(1,0,0),(0,0,1)), local(0,0,0,tau/2,'Y'): # Stiffened bulkhead behind the shelf.
        for u in (-60,-20,20,60):
            solid([[(u+9*q*cos(t*tau/10),-96+206*k,4*q*sin(t*tau/10)) for t in range(6)] for k,q in ((0,.2),(.05,1),(.95,1),(1,.2))],wall_,True)
        for i in range(7):
            for v in (-104,118):
                dome(-72+i*24,v,2.8,0,(rim,bright)[i%2],1.8,8)
        slab(pill(0,20,92,58,4,3),enamel,7,7); chips(ccw(pill(0,20,92,58,4,3)),7,16,rim)
        for u in (-38,38):
            for v in (0,40):
                dome(u,v,2.8,7,bright)
    bundle([(s*304,-332,-630),(s*308,-342,-604),(s*320,-356,-596),(s*350,-420,-596),(s*390,-480,-590)],7,2.2,[rubber,twine,rubber],4)


def drop_unseen(reach_=(100,120,90), keep=3000):
    """Leave out small faces that no place of the head can see: the far sides of tubes, the undersides of
    knobs, what lies behind the panels. Parts that move stay whole and hide nothing."""
    eyes = [Vector((x,y,z)) for x in (-reach_[0],0,reach_[0]) for y in (-reach_[1],0,reach_[1]) for z in (-reach_[2],reach_[2])]
    whole = set()
    for _,_,first,end in moving:
        whole.update(range(first,end))
    solid = [i for i,look in enumerate(surfaces) if i not in whole and look[0] not in (ink,clear)]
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
        if i in whole or surfaces[i][0] in (safety,clear) or shown(ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    moving[:] = [(title,pivot,place[first],place[end-1]+1) for title,pivot,first,end in moving]
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


def plain_grain(mesh, station, size, *rest):
    """A quiet, even grain in place of the dirt that the kit projects from above: here the board and the
    throttle hang over the consoles, and would print their outlines on them."""
    rng = np.random.default_rng(39)
    return np.round((.44+.012*viper_finish.noise(rng,(256,256),2)+.008*viper_finish.noise(rng,(256,256),19))*96)/96


viper_finish.paint_map = plain_grain
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Gripen side consoles', str(Path(__file__).with_suffix('.glb')), 'Gripen', lit=True)

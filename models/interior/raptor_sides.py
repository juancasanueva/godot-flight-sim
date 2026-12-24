"""F-22A side consoles: rows of black panels with quarter-turn fasteners, the two boards that face the
pilot beside the pedestal, the throttles on their drum, the side stick, and the walls below the canopy.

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

for coat,rgb in [(shell,'5d6266'),(rail,'35383b'),(rim,'5b5f62'),(plate,'2d2f31'),(ivory,'a3a8ab'),(grip,'2c2d2f'),(rubber,'252628'),(red,'a92f1f'),(nickel,'b9bab7'),(safety,'cf9a1e'),(ink,'d9e4e2'),(lamp,'1f6b45')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
bright = paint('Brushed steel', '94989a', .5, .4)
shroud = paint('Shroud', '0e0f10', .02, .95, .02)
throat = paint('Switch boots', '3f231e', .03, .7)
cream = paint('White keys', 'a9aba7', .05, .45)
engraving = paint('Engraving', 'a9c4c0', .0, .6)
caps = paint('Legend caps', '262829', .0, .5)
casting = paint('Seat castings', '4b4f53', .3, .5)
wall_ = paint('Side panels', '34373a', .1, .65)
inner = paint('Inner wall', '232527', .1, .75)
worn = paint('Worn enamel', '6d7276', .15, .55)
twine = paint('Trim', '2a2b2b', .0, .9)
sleeve = paint('Braided sleeve', '8d8674', .0, .8)
yellow = paint('Yellow tags', 'c39a2c', .0, .6)
orange = paint('Orange band', '5b2a1c', .0, .6)
card_ = paint('Channel card', 'b3b6b4', .0, .7)
primer = paint('Primer', '8c8f72', .05, .7)
pad_ = paint('Padding', '2b2c2d', .0, .75)
brass = paint('Brass', '94703a', .6, .35)
tint = paint('Arc green', '23608c', .0, .45) # Blue band of a sealed connector.
ready = paint('Lamp READY', '49d95c', .05, .5)
unsafe = paint('Lamp GEAR UNSAFE', 'd23a22', .05, .5)

DECK, FLOOR = -608, -1050 # Faces of the panels are 3 mm above the bed.
EDGE = 238
REAR, FRONT = -330, 547
dice = Random(22)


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


def rivet(x, y, z=0, r=3, coat=None, h=1, n=8):
    """Low head on a sheet."""
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    coat = wall_ if coat is None else coat
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def hexed(x, y, r=5, z=0, coat=None):
    disk(x,y,z+1,r*1.35,1,bright,16)
    disk(x,y,z+4,r,3,steel if coat is None else coat,6)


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
        tube([p+u*a+v*b for p,u,v in path],r,coats[i%len(coats)],5)
    for k in range(ties):
        i = int((k+.5)*(len(path)-1)/ties)
        p, q = path[i][0], path[i+1][0]
        d = (q-p).normalized()
        tube([p,p+d*r*2.4],r*3.25,twine if tie is None else tie,12)


def corrugated(points, r, coat, n=6, step=7.4):
    """Hose with rings all along it."""
    run = arc(points,n)
    tube(run,r*.9,coat,12)
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,12)


def plug(a, d, r=9, coat=None, tail=26, band=None):
    """Round connector: a knurled ring, a body and the clamp of its cable."""
    a, d = Vector(a), Vector(d).normalized()
    coat = casting if coat is None else coat
    for k0,k1,q0,q1,c in ((0,5,1.15,1.15,bright),(5,7,.9,.9,shroud if band is None else band),(7,17,1.2,1.2,coat),(17,24,.98,.86,coat),(24,26,.95,.95,bright),(26,26+tail*.5,.74,.62,coat)):
        rod(a+d*k0,a+d*k1,r*q0,c,20,r*q1)
    u = d.orthogonal().normalized(); v = d.cross(u)
    for i in range(14):
        w = (u*cos(i*tau/14)+v*sin(i*tau/14))*r*1.21
        tube([a+d*8+w,a+d*16+w],r*.085,coat,4)
    return a+d*(24+tail*.5)


def swage(x, y, long, angle=0, r=11, h=7, coat=None, n=9, m=26):
    """Long bead pressed out of a sheet to stiffen it."""
    coat = shell if coat is None else coat
    with local(x,y,0,angle):
        first = len(vertices)
        for i in range(m+1):
            u = -long/2+long*i/m
            over = max(0,abs(u)-(long/2-r))/r
            wide = max(.02,(1-over*over))**.5
            for j in range(n):
                t = -1+2*j/(n-1)
                vertices.append(frame_() @ Vector((u,t*r*wide,h*wide*cos(t*tau/4)**.8 if abs(t) < 1 else 0)))
        for i in range(m):
            for j in range(n-1):
                a = first+i*n+j
                face((a,a+n,a+n+1,a+1),coat,True)


def fast(x, y, r=4.2, z=0):
    """Quarter-turn fastener: a pale screw, its slot filled with dirt, in a dark cup."""
    turned(x,y,[(r+1.7,z),(r+1.5,z+1.3),(r+.5,z+1.6),(r+.1,z+.5)],caps,14)
    loft([oval(x,y,z+d,q,q,12) for d,q in ((0,r),(1.5,r),(1.9,r*.8))],bright if (x*3+y)%5 > 1 else rim)
    with local(x,y,z+2,(x*.7+y*1.3)):
        stroke(-r*.74,0,r*.74,0,0,1.1,shroud)
        stroke(-r*.3,r*.45,r*.2,r*.6,0,.3,steel)


def chips(points, z, n, coat=None):
    """Bare metal where the black came off a corner of a panel."""
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1], points[i]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 5:
            continue
        k, d = dice.random()*.8, dice.uniform(1,6)/long
        nx, ny = -(b[1]-a[1])/long*.6, (b[0]-a[0])/long*.6
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.08,dice.uniform(.2,.55),rim if coat is None else coat)


def scratches(w, h, n, z=3):
    """Hairlines of boots, buckles and screwdrivers."""
    for _ in range(n):
        x, y, a, long = dice.uniform(-w,w)*.42, dice.uniform(-h,h)*.42, dice.uniform(-.7,.7), dice.uniform(2,11)
        stroke(x,y,x+long*cos(a),y+long*sin(a),z+.06,dice.uniform(.12,.24),rim)


def notched(corners, cut, c=12.5):
    """Outline whose named corners (1 to 4, from the lower left) make room for a fastener."""
    out = []
    mx, my = (sum(p[k] for p in corners)/4 for k in (0,1))
    for i,(x,y) in enumerate(corners):
        sx, sy = (1 if x < mx else -1), (1 if y < my else -1)
        other = corners[(3,2,1,0)[i]] # The corner above or below it.
        up = lambda d: x+(other[0]-x)*d/abs(other[1]-y)
        k = c if str(i+1) in cut else 1.6
        side, flat = (up(k),y+sy*k), (x+sx*k,y)
        turn_ = [(x+sx*(k-4),y+sy*k),(x+sx*k,y+sy*(k-4))] if k == c else []
        out += [side,*turn_,flat] if i%2 == 0 else [flat,*turn_[::-1],side]
    return out


@contextmanager
def unit(s, a, b0, b1, y0, y1, cut='1234', holds=(), wear=6, coat=None):
    """Black panel of a console from its inner edge to its outer one, which may slant. What follows is
    drawn from its middle, 3 mm being its face."""
    corners = [(a,y0),(b0,y0),(b1,y1),(a,y1)] if s > 0 else [(-b0,y0),(-a,y0),(-a,y1),(-b1,y1)]
    cx, cy = (sum(p[k] for p in corners)/4 for k in (0,1))
    corners = [(x-cx,y-cy) for x,y in corners]
    with local(cx,cy,DECK):
        pts = notched(corners,cut)
        slab(pts,plate if coat is None else coat,3,4)
        chips(pts,3,wear)
        scratches((b0+b1)/2-a,y1-y0,wear//2)
        for i,(x,y) in enumerate(corners):
            if str(i+1) in cut:
                fast(x+(6 if x < 0 else -6),y+(6 if y < 0 else -6))
        for u,v in holds:
            fast(u,v,3.8,3)
        yield


def ring(x, y, r, z=3.2, w=.7, a0=0, a1=360, n=28):
    """Glowing line around a switch, whole or in part; clockwise degrees from the top."""
    pts = [(x+r*sin(radians(a0+(a1-a0)*i/n)),y+r*cos(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    for (p,q),(u,v) in zip(pts,pts[1:]):
        stroke(p,q,u,v,z,w,engraving)


def tog(x, y, lean=1, side=0, live=None, k=1, z=3, halo=True, flat=False):
    """Bat switch, polished by the fingers, in a pale nut."""
    if halo:
        ring(x,y,7.6*k,z+.2)
    turned(x,y,[(6*k,z),(6*k,z+1.6),(5*k,z+2.2),(4.1*k,z+1.6),(4*k,z+.6)],nickel,18)
    disk(x,y,z+.9,4.3*k,.8,throat,14)
    def lever_():
        loft([oval(0,0,h*k,r*k,r*k,12) for h,r in ((-1,1.6),(6,1.7),(9,2)) ],steel)
        if flat:
            box(0,0,20*k,8*k,3.6*k,13*k,nickel,1.1)
        else:
            loft([oval(0,0,h*k,r*k,r*k,16) for h,r in ((8.4,2),(12,2.7),(17,3.4),(19.6,3.3),(21,2.4),(21.6,1))],nickel)
    if live:
        with part('Switch '+live,x,y,z+1):
            lever_()
    else:
        with local(x,y,z+1), local(0,0,0,-lean*.33,'X'), local(0,0,0,side*.33,'Y'):
            lever_()


def turn_knob(x, y, degrees=0, r=8.4, h=14, live=None, z=3, words=('OFF','BRT'), sweep=135, size=2, arc_=True, end=None):
    """Pale knob with flat flutes, a bevelled crown and a white line."""
    end = sweep if end is None else end
    if arc_:
        ring(x,y,r+3,z+.2,.6,-sweep,end,26)
    if words:
        for a_,word in zip((-sweep,end),words):
            a = radians(a_)
            mark(x+sin(a)*(r+3),y+cos(a)*(r+3),x+sin(a)*(r+5.4),y+cos(a)*(r+5.4),.6,z+.3)
            if word:
                say(x+sin(a)*(r+7)+(-1 if a_ < 0 else 1)*len(word)*size*.34,y+cos(a)*(r+6)-1.4,word,size,z+.3)
    disk(x,y,z+.8,r+1.5,1,shroud,26)
    def body():
        n = 12
        def star(q, d, deep):
            return [(q*(1-(deep if i%4 < 2 else 0))*cos(i*tau/(n*4)),q*(1-(deep if i%4 < 2 else 0))*sin(i*tau/(n*4)),d) for i in range(n*4)]
        loft([star(r*1.05,0,0),star(r*1.05,h*.14,0),star(r,h*.2,.07),star(r*.94,h*.84,.07),star(r*.90,h*.88,0),star(r*.76,h,0)],ivory,False)
        turned(0,0,[(r*.97,h*.855),(r*.985,h*.87),(r*.9,h*.89)],bright,28)
        stroke(0,r*.02,0,r*.74,h+.12,1.2,ink)
        stroke(0,r*1.03,0,r*1.07,h*.16,1.2,ink)
    if live:
        with part('Switch '+live,x,y,z+.8):
            body()
    else:
        with local(x,y,z+.8,-radians(degrees)):
            body()


def beak(x, y, degrees=0, r=9, h=15, marks=(), z=3, size=2):
    """Knob with a tall pointed bar across it."""
    for a_,word in marks:
        a = radians(a_)
        mark(x+sin(a)*(r+1.6),y+cos(a)*(r+1.6),x+sin(a)*(r+4.6),y+cos(a)*(r+4.6),.6,z+.3)
        if word:
            say(x+sin(a)*(r+7+len(word)*size*.36),y+cos(a)*(r+7.4),word,size,z+.3)
    if marks:
        ring(x,y,r+2,z+.2,.6,marks[0][0],marks[-1][0],22)
    disk(x,y,z+.8,r+1.2,1,shroud,26)
    with local(x,y,z+.8,-radians(degrees)):
        loft([oval(0,0,d,q,q,28) for d,q in ((0,r),(3,r),(4,r*.92))],ivory)
        w = r*.46
        pts = [(-w,-r*.9),(w,-r*.9),(w*1.1,r*.4),(0,r*1.16),(-w*1.1,r*.4)]
        loft([[(u*k,v*q,d) for u,v in pts] for d,k,q in ((3,1.08,1),(h-2,.94,.97),(h,.7,.86))],ivory,False)
        stroke(0,r*.1,0,r*.84,h+.12,1.1,ink)


def push(x, y, r=4, coat=None, h=5, z=3):
    turned(x,y,[(r+2,z),(r+2,z+2),(r+1.1,z+2.7),(r+.2,z+2)],rim,22)
    loft([oval(x,y,z+d,q,q,20) for d,q in ((0,r),(h-.8,r),(h,r*.84))],caps if coat is None else coat)


def guard(x, y, w=17, h=26, turn=0, z=3):
    """Red cover shut over a switch: cheeks, a folded lid, its hinge and the tip of the lever."""
    with local(x,y,0,turn):
        box(0,0,z+.8,w+3,h+3,1,shroud,1)
        for i in (-1,1):
            loft([[(i*(w/2-.7)+d,a,b) for a,b in ((h/2,z),(h/2,z+8),(h/2-5,z+12),(-h/2+3,z+14),(-h/2,z+10),(-h/2,z))] for d in (-.7,.7)],red,False)
        with local(0,-h/2+3,z+14.4,-.10,'X'):
            box(0,h/2-5,0,w+1,h-6,1.5,red,1)
            box(0,h-11,1.2,w*.7,4,2,red,1)
            stroke(-w*.42,h-9.4,w*.42,h-9.4,.06,.5,rim)
        rod((-w/2-1.6,-h/2+2.4,z+11),(w/2+1.6,-h/2+2.4,z+11),1.9,bright,10)
        with local(0,h/2-3,z), local(0,0,0,-.5,'X'):
            loft([oval(0,0,d,q,q,14) for d,q in ((0,2),(10,2.4),(17,3.3),(19.6,3),(20.6,1.6))],nickel)


def striped(x, y, w, h, t=4.4, z=3):
    """Yellow and black border."""
    for sx,sy,long,turn in ((0,-1,w,0),(0,1,w,0),(-1,0,h-t*2,tau/4),(1,0,h-t*2,tau/4)):
        with local(x+sx*(w-t)/2,y+sy*(h-t)/2,0,turn):
            hazard(0,0,long,t,z,6)


def window(name, x, y, w, h, z=3, edge=3.4, low=2.2):
    """Live face behind a black bezel."""
    first = len(vertices)
    outer = pill(x,y,w+edge*2,h+edge*2,2.4,3)
    rows = [(outer,z),(outer,z+low+.6),(pill(x,y,w+edge*2-1.4,h+edge*2-1.4,2.2,3),z+low+1.4),(pill(x,y,w+1.8,h+1.8,1.6,3),z+low+1.2),(pill(x,y,w+.4,h+.4,1,3),z+.5)]
    n = len(outer)
    for pts,d in rows:
        vertices.extend(frame_() @ Vector((*p,d)) for p in pts)
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            p = first+k*n
            face((p+i,p+j,p+n+j,p+n+i),caps)
    screen(name,x,y,z+.7,w,h,shroud)


def tag(x, y, w, h, rows, z=0, size=1.95, dark=False):
    """Data plate with its tiny print and two rivets."""
    slab(pill(x,y,w,h,1.4,2),card_,z+1,1)
    if dark:
        slab(pill(x,y,w-1.6,h-1.6,1,2),caps,z+1.3,1)
    for i,word in enumerate(rows):
        say(x,y+((len(rows)-1)/2-i)*size*1.9,word,size,z+1.45,ink if dark else plate)
    for u in (-1,1):
        rivet(x+u*(w/2-2.4),y+h/2-2.4,z+1.3,1.1,steel,.4,6)


# --- Walls ------------------------------------------------------------------------------------------------------
LINE = ((700,434),(500,434),(420,442),(200,470),(0,482),(-540,482))


def reach(y):
    """How far out the wall is, from the row of points above."""
    for (b,q),(a,p) in zip(LINE,LINE[1:]):
        if y >= a:
            return p+(q-p)*(y-a)/(b-a)
    return LINE[-1][1]


@contextmanager
def wall(s, y, z, off=0):
    """Upright frame on a wall: forward is to the right of a pilot who looks left, and the other way round;
    the third axis points inboard."""
    turn = atan2(reach(y-20)-reach(y+20),40)
    with local(s*(reach(y)-off),y,z,-s*(tau/4-turn)), local(0,0,0,tau/4,'X'):
        yield


@contextmanager
def inboard(s, y=0, z=0):
    """Frame on the inner face of a console: like that of a wall, seen from the seat."""
    with local(s*EDGE,y,z,-s*tau/4), local(0,0,0,tau/4,'X'):
        yield


LOW, HIGH = DECK, -398
for s in (-1,1):
    stops = [700,600,500,420,310,200,100,0,-110,-220,-330,-420,-526]
    for a,b in zip(stops,stops[1:]):
        p, q = reach(a), reach(b)
        quad([(s*p,a,LOW),(s*q,b,LOW),(s*q,b,HIGH),(s*p,a,HIGH)],wall_,(-s,0,0))
        quad([(s*(p+16),a,-1090),(s*(q+16),b,-1090),(s*(q+16),b,HIGH),(s*(p+16),a,HIGH)],wall_,(s,0,0))
        quad([(s*p,a,HIGH),(s*q,b,HIGH),(s*(q+60),b,HIGH),(s*(p+60),a,HIGH)],inner,(0,0,1)) # Under the backing of the holes.
    # Ribs: folded channels with a row of heads on both flanges.
    for y in (478,356,238,112,-20,-150,-268,-400):
        with wall(s,y,0):
            loft([[(u,z,h) for u,h in ((-15,0),(-15,1.6),(-7,1.6),(-5,11),(5,11),(7,1.6),(15,1.6),(15,0))][::-1] for z in (LOW+2,HIGH)],wall_,False)
            for i in range(6):
                for u in (-11,11):
                    rivet(u,LOW+20+i*34,1.6,2.6,wall_ if (i+y)%4 else steel)
            for i in range(3):
                turned(0,LOW+50+i*52,[(5.4,11),(4.8,11.5),(4,9.4)],wall_,16)
                disk(0,LOW+50+i*52,11.15,4.2,.1,shroud,16)
    # Angle where the wall meets the console, its flange held by pale screws.
    run = [(s*(reach(y)-1),y,DECK+4) for y in stops if y <= 500]
    tube(run,3.6,rail,8)
    for i in range(27):
        y = 530-i*32
        with local(s*(reach(y)-7.4),y,DECK):
            disk(0,0,4,3.4,1,bright if i%4 else rim,12)
            with local(0,0,4.1,i*.9):
                stroke(-2.6,0,2.6,0,0,.8,shroud)

# --- Beds and inner faces of the consoles ---------------------------------------------------------------------------
for s in (-1,1):
    stops = [FRONT,420,200,0,REAR]
    for a,b in zip(stops,stops[1:]):
        quad([(s*EDGE,a,DECK),(s*EDGE,b,DECK),(s*reach(b),b,DECK),(s*reach(a),a,DECK)],shroud,(0,0,1))
        # Strip of painted deck outboard of the panels.
        quad([(s*(reach(a)-15),a,DECK+3),(s*(reach(b)-15),b,DECK+3),(s*reach(b),b,DECK+3),(s*reach(a),a,DECK+3)],plate,(0,0,1))
    quad([(s*EDGE,FRONT,DECK),(s*434,FRONT,DECK),(s*434,694,DECK),(s*EDGE,694,DECK)],plate,(0,0,1))
    # Edge: a dark angle, rubbed to bare metal where legs and sleeves pass.
    lo, hi = sorted((s*(EDGE-1.4),s*(EDGE+5.4)))
    box((lo+hi)/2,(REAR+FRONT)/2,DECK+4.2,hi-lo,FRONT-REAR,7,rail,1)
    y = REAR+6
    while y < FRONT-24:
        long = dice.uniform(8,64)
        if dice.random() < .3:
            tube([(s*(EDGE-1),y,DECK+3.8),(s*(EDGE-1),min(FRONT-4,y+long),DECK+3.8)],dice.uniform(.3,.6),rim,6)
        y += long+dice.uniform(1,9)
    for _ in range(46):
        y, x = dice.uniform(REAR,FRONT-14), s*(EDGE+dice.uniform(0,4.6))
        stroke(x,y,x,y+dice.uniform(1.5,9),DECK+4.3,dice.uniform(.2,.6),dice.choice((worn,rim,rim)))
    # Face toward the legs: black aft, bare grey sheet ahead of the seat.
    stops = [692,600,547,440,330,220,110,0,-110,-220,-330,-420,-526]
    for a,b in zip(stops,stops[1:]):
        quad([(s*EDGE,a,FLOOR),(s*EDGE,b,FLOOR),(s*EDGE,b,DECK),(s*EDGE,a,DECK)],shell if b >= 330 else wall_,(-s,0,0))
    with inboard(s,0,0):
        g = lambda y: -s*y
        for y in (300,170,20,-130,-280,-430):
            loft([[(g(y)+u,z,h) for u,h in ((-13,0),(-13,1.4),(-6,1.4),(-4,8),(4,8),(6,1.4),(13,1.4),(13,0))][::-1] for z in (FLOOR,DECK-22)],wall_,False)
            for i in range(9):
                for u in (-9.6,9.6):
                    rivet(g(y)+u,DECK-40-i*46,1.4,2.4,bright if (i*3+y)%7 == 0 else wall_)
        for i in range(37):
            rivet(g(-480+i*28.4),DECK-12,0,2.7,bright if i%3 else rim)
        # Grey sheet with its pressed beads and screws.
        for i in range(5):
            swage(g(452),-672-i*40,178-i*4,-s*.42,8,3.4)
        for i in range(9):
            for q in (344,680):
                with local(g(q),DECK-34-i*48,0):
                    fast(0,0,4,-.4)
        for i in range(8):
            rivet(g(366+i*42),DECK-30,0,2.6,steel if i%2 else shell)
        for i in range(12):
            rivet(g(338),DECK-50-i*34,0,2.4,shell)
        for x,y,w,h in ((612,-820,110,150),(420,-930,120,90)):
            slab(pill(g(x),y,w,h,8,3),shell,2.2,2.2)
            for a in (-1,1):
                for b in (-1,1):
                    with local(g(x)+a*(w/2-9),y+b*(h/2-9),2.2):
                        fast(0,0,3.6,-.4)
        say(g(612),-790,'SKC 11604-107',2.6,2.5,plate); say(g(612),-798,'MFR 30981',2.3,2.5,plate)
        # Cables in clips along the black part.
        bundle([(g(320),-690,7),(g(200),-700,9),(g(60),-688,8),(g(-90),-702,9),(g(-260),-690,8),(g(-480),-698,8)],7,2.3,[rubber,rubber,casting,rubber],11,6)
        tube(arc([(g(326),-720,5),(g(160),-722,6),(g(0),-716,5),(g(-200),-722,6),(g(-480),-718,5)],6),3,casting,8)
        for y in (236,94,-60,-206,-350):
            box(g(y),-706,14,12,44,3,casting,2)
            box(g(y),-732,12,12,8,12,casting,1)
            hexed(g(y),-732,3.4,12)
    # The end of the console: a step of boxes with their latches.
    quad([(s*EDGE,REAR,DECK),(s*reach(REAR),REAR,DECK),(s*reach(REAR),-526,DECK),(s*EDGE,-526,DECK)],shroud,(0,0,1))
    for x,y,w,l,h in ((300,-418,118,160,58),(420,-398,112,122,44),(420,-484,112,40,26)):
        with local(s*x,y,DECK):
            loft([[(a,b,d) for a,b in pill(0,0,w-q,l-q,6,3)] for d,q in ((-3,0),(h-3,0),(h,5))],plate,False)
            for a in (-1,1):
                for b in (-1,1):
                    fast(a*(w/2-11),b*(l/2-11),3.8,h)
            if l > 100:
                for i in range(5):
                    box(0,-20+i*10,h+2.4,w*.5,4,3,caps,1)
                tag(0,l/2-20,46,12,('UNIT 3 28 V DC','P/N 41-2207'),h)
            rod((-w*.3,l/2,h*.5),(-w*.3,l/2+5,h*.5),4,bright,12)
            rod((w*.3,l/2,h*.5),(w*.3,l/2+5,h*.5),4,bright,12)

# --- Boxes behind the boards that face the pilot ------------------------------------------------------------------------
TILT = atan2(38,121)
OUT = 426


@contextmanager
def front(s):
    """Board on the front end of a console, 188 wide and 127 high; its middle is the origin."""
    with local(s*332,571,-544.5), local(0,0,0,tau/4-TILT,'X'):
        yield


for s in (-1,1):
    quad([(s*EDGE,590,-484),(s*436,590,-484),(s*436,694,-484),(s*EDGE,694,-484)],wall_,(0,0,1))
    quad([(s*EDGE,552,DECK),(s*EDGE,692,DECK),(s*EDGE,692,-484),(s*EDGE,590,-484)],wall_,(-s,0,0))
    quad([(s*OUT,552,DECK),(s*434,552,DECK),(s*434,692,-470),(s*OUT,592,-484)],inner,(-s*.3,-1,.3))
    quad([(s*374,692,-490),(s*438,692,-490),(s*438,692,-340),(s*374,692,-340)],inner,(0,-1,0))
    quad([(s*EDGE,692,FLOOR),(s*EDGE,692,-484),(s*300,692,-484),(s*300,692,FLOOR)],inner,(0,1,0))
    # Folded corner of the box, rubbed bright, and its rows of screws.
    tube([(s*EDGE,553,-603),(s*EDGE,590.6,-484.4),(s*EDGE,690,-484)],1.5,worn,8)
    tube([(s*EDGE,590.6,-483.8),(s*OUT,590.6,-483.8)],1.3,worn,8)
    for i in range(7):
        x = 250+i*27
        with local(s*x,606,-484):
            fast(0,0,3.4,-.6)
    for i in range(4):
        with local(s*248,622+i*20,-484):
            rivet(0,0,0,2.6,bright)
    with inboard(s,0,0):
        for i in range(6):
            k = i/5
            with local(-s*(564+k*37),-594+k*100,0):
                rivet(0,0,0,3,bright if i%2 else rim)
        for i in range(5):
            rivet(-s*(612+i*18),-493,0,2.8,bright if i%3 else rim)
            rivet(-s*(588+i*22),-598,0,2.8,bright if i%2 else rim)
            rivet(-s*684,-512-i*19,0,2.8,rim)
        with local(-s*650,-546,0,tau/4):
            say(0,0,'SKC 13561-103 X21C',2.3,.4,rim); say(0,-5,'MFR 98897 REV 7',2.3,.4,rim)
    with front(s):
        slab([(-94,-63.4),(94,-63.4),(94,63.4),(-94,63.4)],plate if s > 0 else inner,0,4)

# --- Left board: jettison, hook, lights and brake; the landing gear -------------------------------------------------------
def facing_plate(x0, x1, cut='1234'):
    pts = notched([(x0,-61),(x1,-61),(x1,61),(x0,61)],cut,13)
    slab(pts,plate,3,3.4)
    chips(pts,3,12)
    for i,(x,y) in enumerate(((x0,-61),(x1,-61),(x1,61),(x0,61))):
        if str(i+1) in cut:
            fast(x+(6.4 if x == x0 else -6.4),y+(6.4 if y < 0 else -6.4),4,.2)


with front(-1):
    facing_plate(-92,1)
    say(-40,52,'MASTER',3)
    # Ring with a tail that points at the kind of release, and the button that throws the stores off.
    x, y = -67, 26
    for a_,u,v,word in ((38,22,18,'AUX'),(112,24,-9,'SEL'),(168,6,-24,'MAN')):
        a = radians(a_)
        mark(x+sin(a)*17.4,y+cos(a)*17.4,x+sin(a)*22,y+cos(a)*22,.8)
        say(x+u+(2 if word != 'MAN' else 0),y+v+(1.6 if word == 'AUX' else 0),word,2.3)
    turned(x,y,[(16.6,3),(16.6,8),(15.8,17),(14.4,19),(12.4,19),(11.8,17.6),(11.4,8)],nickel,44)
    with local(x,y,0,-1.72):
        loft([[(u*k,v,d) for u,v in ((-6,12),(6,12),(2.4,22),(-2.4,22))] for d,k in ((6,1),(14,.9),(16,.6))],nickel,False)
        stroke(0,14,0,21,16.2,1,shroud)
    disk(x,y,10.4,11.6,6,shroud,36)
    loft([oval(x,y,d,r,r,36) for d,r in ((8,10.4),(14.4,10.4),(15.2,9.8))],safety)
    for i in range(-2,3): # Bars cut at the rim of the button.
        u = i*4.6
        half = (max(0,9.4**2-u*u))**.5
        c, d_ = cos(.75), sin(.75)
        stroke(x+u*c-half*d_,y+u*d_+half*c,x+u*c+half*d_,y+u*d_-half*c,15.35,1.8,rubber)
    box(x,y,15.8,15.6,4.6,.6,card_,.6)
    say(x,y,'EMER JETT',1.95,16,rubber)
    striped(-32,28,31,14,3)
    box(-32,28,3.6,24.6,7.6,.4,caps); say(-32,28,'EMER JETT',2.5,3.8)
    tog(-13,23,1,live='ARM'); say(-4.6,31,'ARM',2.2); say(-5,15,'SAFE',2.2)
    # Hook.
    say(-60,-7,'HOOK',2.3); say(-49,-19,'UP',2.2); say(-49,-32,'DW',2.2)
    slab(pill(-67,-26,15,33,7,5),caps,3.6,1); slab(pill(-67,-26,9,27,4.4,5),shroud,3.9,1)
    with part('Handle HOOK',-67,-26,-18):
        rod((0,0,0),(0,0,37),3.4,steel,14)
        # Bent pale handle: it leaves the shaft, turns outboard and ends in a blunt tip.
        path = section(bent([(0,0,30),(0,0,45),(-17,-5,48)],9,6))
        rows = [[p+(u*cos(t)+v*sin(t))*r for t in [i*tau/20 for i in range(20)]] for (p,u,v),r in zip(path,[5,5.4,5.8,6.2,6.6,6.8,7,6.6])]
        tip, u, v = path[-1]
        rows.append([tip+Vector((-2.2,-.6,.4))+(u*cos(t)+v*sin(t))*4 for t in [i*tau/20 for i in range(20)]])
        loft(rows,cream)
        turned(0,0,[(6,30),(6.6,31),(6.6,34),(5.6,35)],bright,20)
    # Brake and lights.
    say(-38,-27,'PARK\nBRAKE',2.2); tog(-38,-43,0,live='BRAKE'); say(-38,-55.6,'RELEASE',2.1)
    say(-17,-4,'LAND/\nTAXI LT',2.2)
    ring(-17,-23,8,3.2)
    turned(-17,-23,[(6,3),(6,5),(4.6,5.6),(4,4)],nickel,18)
    with local(-17,-23,5,.16,'X'):
        rod((0,0,-2),(0,0,9),2.2,steel,12)
        loft([oval(0,0,d,a,b,32,.55) for d,a,b in ((7,9,4),(8,10.4,5),(13,10.4,5),(14.4,9.4,4))],cream)
        for u in (-6.4,0,6.4):
            turned(u,0,[(2.8,14.4),(2.6,15.2),(1.8,14.8)],bright,14)
    for v,word in ((-15,'LDG'),(-23,'OFF'),(-31,'TAXI')):
        say(-4.8,v,word,2.1)

    facing_plate(4,92)
    # Three lights of the legs.
    for u,v,word in ((46,47,'NOSE'),(32,34.4,'LEFT'),(60,34.4,'RIGHT')):
        box(u,v,4.4,27,11.6,2,shroud,1)
        box(u,v,5.2,25.4,10,2,caps,1)
        say(u,v,word,2.7,5.45,led)
    for u,v in ((12,36),(84,30),(26,-55),(72,-53)):
        fast(u,v,3,3)
    push(16,14,4.4); say(16,4.6,'RESET',2.1)
    push(16,-29,4.4); say(17,-41,'DN LOW\nOVERRD',2.1)
    # Slot of the handle in its striped frame.
    striped(60,-10,58,62,4.6)
    slot = pill(48,-10,17,49,3,3)
    slab(slot,shroud,3.3,1)
    tube([(u,v,3.6) for u,v in slot+slot[:1]],1,worn,6)
    for v,word in ((11,'UP'),(1.5,'LDG GR'),(-13,'FULL\nRETRACT\nPULL'),(-31,'DOWN')):
        say(72,v,word,2.2)
    with part('Handle GEAR',48,-10,-46):
        # A plate that comes out of the slot, folded at its end into the fork of the wheel.
        loft([[(u,v,h) for u,v in ((1.6,-a),(6,-a),(6,a),(1.6,a))] for h,a in ((0,5),(40,6),(56,7.6),(76,12),(86,12.6),(93,9))],bright,False)
        loft([[(u,v,h) for u,v in rounded([(-8,-9),(7,-9),(7,9),(-8,9)],3,3)] for h in (50,57)],bright,False)
        n = 48
        rows = [(-11.6,13.4),(-11,16)]
        for i in range(5):
            q = -10.4+i*2.4
            rows += [(q,17.4),(q+1.3,17.4),(q+1.5,16),(q+2.2,16)]
        rows += [(1.7,14.4)]
        hub = Vector((0,0,80))
        loft([[hub+Vector((q,r*cos(i*tau/n),r*sin(i*tau/n))) for i in range(n)] for q,r in rows],rubber)
        rod(hub+Vector((-12.6,0,0)),hub+Vector((-11,0,0)),4.4,steel,18)
        rod(hub+Vector((5,0,0)),hub+Vector((8.6,0,0)),4.2,steel,6)
        loft([[(3.8+r*.7*cos(t),-4+r*sin(t),h) for t in [i*tau/18 for i in range(18)]] for h,r in ((92,3),(95.6,3),(97,2),(97.4,.6))],unsafe)

# --- Right board: vent, battery, capped connector -----------------------------------------------------------------------------
with front(1):
    chips([(-93,-62),(93,-62),(93,62),(-93,62)],0,14)
    scratches(170,110,16,0)
    # Round vent in a square flange: a ring, a ball with a throat and its cross vanes.
    with local(-58,8,0):
        slab([(-26,-22),(-22,-26),(22,-26),(26,-22),(26,22),(22,26),(-22,26),(-26,22)],casting,3,4)
        chips(ccw([(-26,-22),(26,-22),(26,22),(-26,22)]),3,9)
        for a in (-1,1):
            for b in (-1,1):
                fast(a*19.6,b*19.6,3.2,3)
        turned(0,0,[(19,3),(19,5),(17.4,7),(15.6,7.4),(15,6)],caps,40)
        turned(0,0,[(15,5),(14.6,12),(13.4,20),(12,21.4),(10.4,20.6),(9.8,16),(9.4,4)],worn,40)
        disk(0,0,4.6,9.6,.2,shroud,30)
        for a in (0,tau/4):
            with local(0,0,0,a+.3):
                box(0,0,13,18.4,1.4,8,caps)
        turned(0,0,[(13.2,20.3),(12.6,21.5),(11.8,21.5)],bright,36)
    # Narrow plate of the battery, cut away for two fasteners.
    pts = [(-20,-61),(16,-61),(16,-26),(22,-20),(22,61),(-14,61),(-14,30),(-20,24)]
    slab(pts,plate,3.4,3.6); chips(ccw(pts),3.4,10)
    fast(-17.4,37,3.6,.2); fast(19.4,-32,3.6,.2); fast(15,54,3.6,3.4); fast(-13,-54,3.6,3.4)
    say(3,30,'BATT',2.7,3.7); say(-9,19,'ON',2.2,3.7); say(-9,5,'OFF',2.2,3.7)
    tog(5,12,0,live='BATT',z=3.4)
    tag(0,-24,30,18,('MAIN BATTERY','28 V DC','LOT 7-114'),2.4,1.95,True)
    say(-1,-44,'INERTIAL\nHOLD',2.1,3.7)
    # Small green light, two pale switches.
    with local(39,36,0):
        turned(0,0,[(8,0),(8,2),(6.6,4),(6,8),(5,8.6),(4.4,7)],bright,26)
        loft([oval(0,0,d,r,r,20) for d,r in ((3,4.4),(8,4.4),(9.6,3.4),(10.2,1.4))],ready)
        say(0,-13,'READY',2.1,.3)
    for u in (32,46):
        tog(u,7,1 if u < 40 else -1,k=.9,z=0)
    say(39,-6,'CANOPY SEAL',2,.3); say(39,18,'ON',2,.3)
    # Capped connector and the lanyard of its cap.
    with local(71,20,0):
        slab([(-17,-13),(-13,-17),(13,-17),(17,-13),(17,13),(13,17),(-13,17),(-17,13)],casting,2.4,3)
        for a,b in ((-13,-13),(13,13),(-13,13),(13,-13)):
            rivet(a,b,2.4,2,bright)
        turned(0,0,[(15,2.4),(15,6),(14.4,7)],tint,36)
        loft([oval(0,0,d,r,r,36) for d,r in ((4,14),(16,14),(17.4,12.8))],casting)
        for i in range(26):
            a = i*tau/26
            tube([(14*cos(a),14*sin(a),8),(14*cos(a),14*sin(a),15.6)],.6,casting,4)
        turned(0,0,[(13,17.2),(12,17.8),(10.4,17)],bright,32)
        loft([oval(0,1,d,a,b,20,.7) for d,a,b in ((16,3.4,6),(20,3.2,5.6),(21,2.4,4.6))],cream)
        wire = arc([(0,-4,19),(-8,-16,16),(-13,-32,8),(-7,-46,4),(0,-42,4),(-1,-28,8),(0,-10,18)],7)
        tube(wire,.95,brass,7)
        rod((0,-6,17),(0,-6,21),1.8,bright,12)
    tag(59,-41,50,30,('AIRCRAFT INTERIOR ELEC','CONNECTOR ASSY J-2214','SERIAL 00417 - 04/06','INSPECT AT 400 HR'),0,1.95)
    for u,v in ((-86,54),(-86,-54),(-30,54),(86,54),(86,-54),(28,-54),(-32,-54),(54,54)):
        fast(u,v,3.6,0)

# --- What shows under the instrument panel --------------------------------------------------------------------------------------
for s in (-1,1):
    quad([(s*106,985,-474),(s*300,985,-474),(s*300,640,-474),(s*106,640,-474)],inner,(0,0,-1))
    quad([(s*106,985,-470),(s*300,985,-470),(s*300,640,-470),(s*106,640,-470)],inner,(0,0,1))
    # Bent grey bracket between the box and the pedestal, and the channel it is bolted to.
    sheet([(s*237,640,-498),(s*237,700,-498),(s*150,716,-512),(s*140,660,-512)],shell,3)
    sheet([(s*237,641,-498),(s*140,661,-512),(s*150,668,-566),(s*237,652,-590)],shell,3,True)
    for x,y,z in ((216,646,-530),(170,656,-530),(216,648,-566),(176,658,-552)):
        with local(s*x,y-2.4,z,0), local(0,0,0,tau/4,'X'):
            hexed(0,0,4.4)
    box(s*172,724,-486,132,20,44,casting,3)
    # Braided cables, sealed plugs with blue bands, one duct in red cloth.
    if s < 0:
        tube(arc([(-122,672,-480),(-124,664,-560),(-126,672,-680),(-130,700,-820),(-132,760,-960),(-132,800,-1056)],6),13,orange,20)
        for q in (-540,-640):
            tube([(-124.6,667,q),(-125.4,668,q-9)],13.8,twine,20)
    else:
        corrugated([(124,680,-480),(126,670,-570),(128,690,-700),(134,760,-880),(134,800,-1056)],12,rubber)
    ends = [((s*196,628,-512),(s*.1,-.3,-1),10,bright),((s*166,640,-520),(-s*.2,-.2,-1),9,bright),((s*214,640,-524),(s*.1,.1,-1),7.6,casting)]
    for i,(p,d,r,c) in enumerate(ends):
        end = plug(p,d,r,c,26,tint if i < 2 else None)
        w = Vector(d).normalized()
        x = end.x
        tube(arc([end-w*3,end+w*26,(x-s*8,690+i*8,-640),(x-s*12,740+i*10,-780),(x-s*6,830+i*12,-930),(x,960,-1000)],6),r*.62,sleeve if i != 1 else twine,12)
        tube([Vector(p)-w*2,Vector(p)+Vector((0,26,26))],r*.8,sleeve,12)
    bundle([(s*150,690,-484),(s*158,650,-540),(s*176,668,-620),(s*190,720,-700),(s*200,820,-860),(s*204,960,-960)],7,2.4,[rubber,twine,rubber,sleeve],7,6,yellow)
    bundle([(s*230,668,-520),(s*206,652,-556),(s*180,664,-572),(s*120,690,-560)],7,2,[rubber,rubber,cream],3)

# --- Left console ----------------------------------------------------------------------------------------------------------------------
A, B, C = 246, 355, 358 # Inner column from A to B, outer column from C.


def far(y):
    return reach(y)-17


def outer(s, y0, y1, **more):
    return unit(s,C,far(y0),far(y1),y0,y1,**more)


with unit(-1,A,B,B,480,545,cut='1234'):
    say(0,25,'ELECTRIC',2.8)
    tog(-37,3,1); tog(-19,3,1); say(-28,15,'GEN ON',2.1); say(-28,-10,'GEN RESET',2.1); say(-37,-17,'L',2.1); say(-19,-17,'R',2.1)
    guard(5,0,14,24); say(5,17,'AUX GEN',2.1); say(5,-18,'RESET',2.1)
    say(29,17,'APU',2.3); tog(26,3,0,live='START')
    for v,word in ((9,'START'),(3,'ARM'),(-3,'OFF')):
        say(41,v,word,2)
with outer(-1,475,545,cut='14',holds=((25,28),(25,-28))):
    pass
with outer(-1,407,472,cut='14',holds=((30,24),(30,-24)),wear=9):
    tag(-2,0,38,14,('CONSOLE LH FWD','P/N 5140-22'),2.2,1.95,True)
with outer(-1,334,404):
    say(8,27,'FUEL',2.8)
    tog(-27,4,1); say(-27,17,'DUMP\nON',2); say(-27,-9,'OFF',2)
    tog(-8,4,1); say(-8,-9,'EXT',2)
    loft([[(-8+u,8+v,h) for u,v in ((-6,-6),(6,-6),(7.6,3),(0,10),(-7.6,3))] for h in (18,29,31)],ivory,False)
    tog(11,4,1); say(11,17,'AAR\nOPEN',2); say(11,-9,'CLOSE',2)
    beak(29,1,-150,7,13); say(28,16,'AR LT',2); say(20,-14,'OFF',2); say(33,-14,'BRT',2)
    say(-6,-26,'MAX TRANSFER 90 S',2)
with outer(-1,268,331):
    say(6,25,'EXT LTS',2.8)
    beak(-19,-3,-12,8.4,15,((-125,'OFF'),(-70,'ANTICOL'),(-5,'POS ANTICOL'),(62,'POS\nFLASH'),(125,'POS')))
    turn_knob(29,-4,-30); say(29,13,'NORM',2)
with outer(-1,133,265,holds=((0,-58),),wear=9):
    say(4,57,'INTERIOR LTS',2.8)
    tog(-33,28,0,-1); say(-33,42,'MODE',2.2); say(-44,31,'N\nI\nT\nE',2); say(-20,28,'DAY\nNVG',2)
    turn_knob(2,28,-20); say(2,45,'CONSOLE',2.1)
    turn_knob(34,28,-10); say(34,45,'PANEL',2.1)
    turn_knob(-30,-14,-120); say(-30,4,'CONSOLE FLOOD',2.1)
    turn_knob(6,-14,live='FLOOD'); say(6,4,'PANEL FLOOD',2.1)
    tog(36,-12,-1,side=-.6); say(36,2,'LAMP TEST',2); say(36,-24,'NVG',2)
    turn_knob(-30,-46,r=6,h=11,live='NVG',words=('OFF','ON')); say(-12,-40,'NVG',2.3)
    say(20,-46,'FILTERS STOWED',2)
with unit(-1,A,B,B,204,259):
    say(0,20,'ENGINES',2.8)
    say(-22,10,'FADEC',2.2); say(-34,-3,'L',2.3); say(-10,-3,'R',2.3); tog(-22,-3,0,flat=True)
    say(24,14,'MOTOR',2.2)
    turned(24,-5,[(12.4,3),(12.4,5),(11,7),(9.8,7),(9.6,4)],red,36)
    loft([oval(24,-5,d,r,r,32) for d,r in ((3,9.2),(6,9.2),(7,8.2))],red)
with unit(-1,A,B,B,66,201,holds=((0,-62),),wear=9):
    with local(-44,4,0,tau/4):
        say(0,0,'FLCS',2.8)
    guard(-26,36,17,27,-tau/4); guard(-26,-14,17,27)
    for u,v,word in ((-32,53,'START'),(-15,53,'OFF'),(-8,-6,'START'),(-8,-17,'OFF'),(-10,-28,'HALF'),(-38,-22,'AT')):
        with local(u,v,0,tau/4 if v < 40 else 0):
            say(0,0,word,2.1)
    tog(13,36,1)
    with local(3,36,0,tau/4):
        say(0,0,'ALT FLAPS',2.1)
    say(13,49,'NORM',2.1); say(13,23,'EXTENDED',2.1)
    tog(36,36,0,flat=True); say(26,36,'L',2.2); say(46,36,'R',2.2); say(36,49,'YAW TRIM',2.1)
    for v in (-34,2): # Bows of wire beside the switch.
        hoop(24,v,24,11)
    tog(24,-16,-.6,-.6); say(9,-10,'AFT',2.1); say(8,-24,'AUTO',2.1); say(41,-16,'ON',2.1)
    say(12,-52,'REFUEL DOOR',2)
with outer(-1,18,130,holds=((0,48),(0,-48)),wear=9):
    tag(6,8,44,20,('STOWAGE COVER','DO NOT USE AS STEP','P/N 5140-31'),2.2,1.95,True)
with outer(-1,-120,15,holds=((-48,0),(48,0)),wear=8):
    # Valve of the suit in its round well, and its hose.
    disk(0,6,3.4,31,2,shroud,40); turned(0,6,[(33,3),(33,4.4),(31,4.8),(30,3.2)],worn,40)
    loft([[(a,6+b,h) for a,b in rounded([(-17,-20),(14,-20),(21,-8),(21,20),(-9,22),(-17,13)],4,3)] for h in (3,24,26)],casting,False)
    for u,v in ((-11,-12),(13,18),(-11,14),(13,-12)):
        fast(u,v,3,26)
    turned(1,8,[(9,26),(9,29),(7.4,30),(.1,30.2)],bright,26)
    say(0,-42,'ANTI-G SUIT',2.4); say(0,42,'PRESS TO TEST',2.1)
with outer(-1,-328,-123,holds=((-30,0),(30,0),(0,-92),(0,92)),wear=8):
    say(0,30,'NO STEP',3.4,3.3,worn)
with unit(-1,A,B,B,-60,63,holds=((0,0),),wear=7):
    pass
with unit(-1,A,B,B,-190,-63,wear=7):
    # Lid of a small locker with its finger latch.
    slab(pill(0,0,82,92,5,3),plate,5,2); slab(pill(0,-28,30,13,3,3),caps,5.4,1); box(0,-28,7.4,18,6,2,bright,1.4)
    say(0,20,'MAP - CHECKLIST',2.5,5.3); chips(pill(0,0,82,92,5,3),5,9)
with unit(-1,A,B,B,-328,-193,holds=((0,0),),wear=7):
    pass
corrugated([(-420,-88,-588),(-424,-130,-574),(-404,-190,-566),(-372,-250,-572),(-338,-310,-566),(-318,-340,-556)],11,twine)

# Quadrant: a raised plate with a drum that the two arms ride on.
X, Y, PIVOT = -300.5, 368, -706
with local(X,Y,DECK):
    pts = rounded([(-54.5,-106),(54.5,-106),(54.5,109),(-54.5,109)],7,4)
    well = pill(0,0,99,176,7,4)
    holed(pts,[well],plate,6,5,caps); chips(ccw(pts),6,16)
    tube([(u,v,6) for u,v in well+well[:1]],.9,worn,6)
    for u,v in ((-24,-98),(24,-98),(-24,100),(24,100),(-46,100),(46,-98)):
        fast(u,v,3.6,6)
    quad([(-50,-90,-30),(50,-90,-30),(50,90,-30),(-50,90,-30)],shroud,(0,0,1))
with local(X,Y,PIVOT):
    R = 134
    def skin(x0, x1, r, coat, a0=-.86, a1=.86, n=40):
        """Part of the drum between two angles from the top."""
        first = len(vertices)
        for i in range(n+1):
            a = a0+(a1-a0)*i/n
            for x in (x0,x1):
                vertices.append(frame_() @ Vector((x,r*sin(a),r*cos(a))))
        for i in range(n):
            p = first+i*2
            face((p,p+1,p+3,p+2),coat,True)
    SLOTS = (-26,24)
    edges = [(-48,-31),(-21,19),(29,48)]
    for x0,x1 in edges:
        skin(x0,x1,R,caps)
        for x,side in ((x0,-1),(x1,1)): # Cheeks of the slots and of the drum.
            for i in range(20):
                a, b = -.86+i*.086, -.86+(i+1)*.086
                quad([(x,q*sin(t),q*cos(t)) for q,t in ((R,a),(R,b),(R-16,b),(R-16,a))],caps if abs(x) < 40 else plate,(side,0,0))
            tube([(x,(R-.2)*sin(-.8+i*.08),(R-.2)*cos(-.8+i*.08)) for i in range(21)],.5,worn,5)
    skin(-48,48,R-12,shroud)
    # Graduations that show between the arms.
    for i in range(15):
        with local(0,0,0,-.5+i*.07,'X'):
            stroke(-18,0,-10 if i%4 else -3,0,R+.2,.6,engraving)
    for a,word in ((.44,'OFF'),(.30,'IDLE'),(-.16,'MIL'),(-.44,'MAX')):
        with local(0,0,0,a,'X'):
            say(8,1.4,word,2.4,R+.3)
    # Friction wheel on the aft end.
    with local(-1,0,0,.655,'X'):
        rows = []
        for d,r in ((R-4,16),(R+9,16),(R+11,14.4)):
            rows.append([(r*(1-(.05 if i%2 else 0))*cos(i*tau/56),r*(1-(.05 if i%2 else 0))*sin(i*tau/56),d) for i in range(56)])
        loft(rows,rubber,False)
        turned(0,0,[(12,R+11),(11.4,R+11.8),(10,R+11.2)],worn,30)
        say(0,0,'FRICT',2,R+11.3)


# --- Throttles ------------------------------------------------------------------------------------------------------------------------------
def cylinder_grip(w):
    """Moulded cylinder across the arm, flattened a little under the palm."""
    rows = finer([(-w,13),(-w+.8,18),(-w+3,21.6),(-w+8,23.4),(0,23.8),(w-8,23.4),(w-3,21.6),(w-.8,18),(w,13)],3)
    n = 48
    out = []
    for x,r in rows:
        ring_ = []
        for i in range(n):
            t = i*tau/n
            q = r*(1+.07*cos(t-2.5)-.05*max(0,cos((t-1.5)*2)))
            ring_.append((x,q*1.10*cos(t),q*sin(t)))
        out.append(ring_)
    loft(out,grip)
    for x in (-w+6,w-6): # Lines where its halves and caps meet.
        tube([(x,24.2*1.10*(1+.07*cos(t-2.5)-.05*max(0,cos((t-1.5)*2)))*cos(t)*.985,24.2*(1+.07*cos(t-2.5)-.05*max(0,cos((t-1.5)*2)))*sin(t)*.985) for t in [i*tau/40 for i in range(41)]],.55,shroud,5)
    for i in range(7): # Ribs under the fingers, on the far side.
        t = .1+i*.13
        tube([(-w+9,26*cos(t),24*sin(t)),(w-9,26*cos(t),24*sin(t))],.9,rubber,6)


def pale_button(r, h=5, dish=True):
    turned(0,0,[(r+1.8,-2),(r+1.8,1.6),(r+.8,2.4),(r+.1,1.4)],caps,24)
    loft([oval(0,0,d,q,q,24) for d,q in ((0,r),(h-1,r),(h,r*.82))],cream)
    if dish:
        turned(0,0,[(r*.7,h+.05),(r*.4,h-.3),(.1,h-.4)],ivory,20)


for name,x,slot,w in (('L',-343,-26,25),('R',-288.5,24,25)):
    with part('Throttle '+name,x,Y,PIVOT):
        to = X+slot-x
        # Arm through the slot, its cranked neck and the collar of the grip.
        loft([[(to+u,v,h) for u,v in pill(0,0,8,l,2,3)] for h,l in ((108,26),(140,24))],bright,False)
        rows = finer([(136,to,0,6,14),(146,to,0,8,15),(156,to*.5,0,13,17),(166,0,0,17,18)],3)
        loft([oval(u,v,h,a,b,28,.7) for h,u,v,a,b in rows],grip)
        with local(0,0,184):
            cylinder_grip(w)
            with local(-3 if name == 'L' else -6,-24,11), local(0,0,0,1.16,'X'):
                slab(pill(0,0,30 if name == 'L' else 26,16,4,4),caps,2.4,4)
                small(-10,0,2,2.4); small(10,0,2,2.4)
                say(0,0,name,3,2.8,worn)
            if name == 'L':
                for u,t in ((-12,.62),(6,.62)):
                    with local(u,-23,-6), local(0,0,0,tau/4+.2,'X'):
                        pale_button(5,5)
            else:
                # Head of the thumb: a block on the inboard end.
                loft([[(d,a*k-1,b*k-1) for a,b in pill(0,0,45,46,12,5)] for d,k in ((w-3,.94),(w+9,1),(w+13,.96),(w+15,.86))],grip,False)
                with local(w+15,-1,-1), local(0,0,0,tau/4,'Z'), local(0,0,0,tau/4,'X'):
                    # Seen from the seat: x forward, y up.
                    with local(-8,8,0):
                        turned(0,0,[(9,-1),(9,2),(7.6,3)],caps,28)
                        loft([oval(0,0,d,q,q,20) for d,q in ((0,3.4),(5,3.4))],steel)
                        for i in range(4):
                            with local(0,0,0,i*tau/4+.4):
                                box(4.2,0,10.6,5.6,6.4,6,cream,1)
                        disk(0,0,9.4,4,5,cream,16)
                    with local(-3,-11,0):
                        slab(pill(0,0,26,10,4,4),caps,1.4,3)
                        loft([[(u*k,v*k,d) for u,v in pill(0,0,13,7,2,3)] for d,k in ((1,1),(5,1),(6.4,.86))],cream,False)
                        for i in range(4):
                            stroke(-3.6+i*2.4,-2.6,-3.6+i*2.4,2.6,6.5,.6,shroud)
                    with local(11,9,0):
                        pale_button(4.4,5)
                # Two buttons under the thumb's root, toward the pilot.
                for u,v,a in ((33,10,1.0),(33,-9,1.62)):
                    with local(u,-21,v), local(0,0,0,a,'X'):
                        pale_button(5.4,6)
        tube([(to+4,-13,112),(to+4.2,-13,138)],.5,steel,5)

# --- Right console --------------------------------------------------------------------------------------------------------------------------------
with unit(1,A,322,322,468,545,holds=((0,0),),wear=7):
    pass
with unit(1,325,far(468),far(545),468,545,cut='1234'):
    say(-6,31,'ECS',2.8)
    striped(-32,6,20,34,3.4); say(-32,17,'PRESS',2); tog(-32,5,1,halo=False,k=.9); say(-32,-7,'DUMP',2)
    turn_knob(0,12,-50,7,13,words=('COLD','HOT')); turn_knob(32,12,40,7,13,words=('COLD','HOT')); say(29,27,'CABIN TEMP',2)
    say(-24,-15.4,'DEFOG',2); tog(-24,-25,-1,k=.8); say(-37,-22,'MAN',2); say(-38,-29,'AUTO',2)
    beak(14,-20,40,7.4,14,((-100,'L'),(-45,'BOTH'),(48,'R'),(130,'OFF')))
    say(32,-6,'AIR SOURCE',2)
# Narrow plates between the housing of the stick and the wall.
for y0,y1 in ((394,465),(318,391)):
    with unit(1,405,far(y0),far(y1),y0,y1,cut='',holds=((0,24),(0,-24)),wear=5):
        pass
with outer(1,212,315,wear=8):
    say(0,45,'RADIO VOL',2.8)
    for i,(word,a) in enumerate((('VOX',40),('ICS',50),('TCN',35),('MDS',-20),('RCN',25),('AUX',60))):
        u, v = -34+i%3*32, 21-i//3*42
        turn_knob(u,v,a-100,7.6,14,words=('OFF','INC'),sweep=125,end=90); say(u,v+13.6,word,2.1)
with outer(1,84,209,holds=((0,-55),),wear=9):
    say(-4,56,'AUX COMM',2.8)
    say(-42,37,'FREQ',2.1)
    window('COMM',-10,37,44,14)
    for u in (-28,-10,8):
        turn_knob(u,11,-40,4.6,10,words=None,arc_=False); mark(u,19,u*.72-2.8,25.4,.7)
    say(37,46,'BRT',2.1); turn_knob(36,31,100,8,14,words=('OFF',''),sweep=125)
    guard(-27,-28,17,27,tau/4); say(-27,-10,'ZEROIZE',2.2)
    beak(22,-26,70,8.4,15,((-125,'PRESET'),(-88,'MAN'),(-45,'KP'),(125,'GUARD')))
    say(22,-6,'MODE',2.2)
with outer(1,-34,81,wear=9):
    say(0,49,'OXYGEN',2.8)
    say(-24,34,'TEST',2.2); push(-24,24,4,cream); say(24,34,'FLOW',2.2)
    box(24,24,4,21,10,1.4,caps,3); box(24,24,4.3,18,7,.6,shroud,2.4)
    for i in range(4):
        stroke(17+i*4.6,21.4,17+i*4.6,26.6,4.5,1.5,cream)
    say(-34,8,'MIXTURE',2.1); tog(-34,-8,-1,flat=True); say(-20,-3,'FULL',2); say(-20,-13,'AUTO',2)
    tog(2,-8,-1,flat=True); say(17,-3,'NORMAL',2); say(17,-13,'BYPASS',2)
    say(39,8,'OBOGS',2.1); tog(38,-8,-1); say(38,-21,'OFF',2)
    mark(-46,-30,46,-30,.5); say(0,-38,'100 PCT ABOVE 25000 FT',2)
with outer(1,-190,-37,holds=((0,64),(0,-64)),wear=8):
    # Receptacle of the data cartridge, behind a hinged lid.
    slab(pill(0,0,86,104,4,3),caps,5,2); box(0,8,5.6,72,74,1,plate,2)
    for i in range(6):
        box(0,-16+i*9,7,58,3.4,2,caps,1)
    box(0,-40,8,34,9,4,bright,2); say(0,38,'DATA CARTRIDGE',2.5,6)
    rod((-40,52,6),(40,52,6),2.6,bright,10)
with outer(1,-328,-193,holds=((-30,0),(30,0)),wear=8):
    say(0,24,'NO STEP',3.4,3.3,worn)

with unit(1,A,B,B,244,315):
    for u,word,live,hi,lo in ((-34,'CNI','POWER','ON','OFF'),(0,'AUX/ACP',None,'ON','OFF'),(33,'RADAR','RADAR','XMIT','SIL')):
        say(u,22,word,2.4); tog(u,2,1,live=live)
        say(u,13.4,hi,2); say(u,-11.4,lo,2)
    mark(17,24,17,-14,.5)
with unit(1,A,B,B,118,241,wear=9,holds=((0,54),)):
    pass
with unit(1,A,B,B,-10,115,wear=8):
    tag(0,-36,48,16,('CONSOLE RH AFT','P/N 5140-47'),2.2,1.95,True)
with unit(1,A,B,B,-160,-13,holds=((0,0),),wear=7):
    for v in (-44,44):
        slab(pill(0,v,70,30,5,3),caps,3.6,1)
        for i in range(4):
            push(-24+i*16,v,3.4,caps,7,3.6); say(-24+i*16,v-9.4,('5','10','5','15')[i],2,3.9)
with unit(1,A,B,B,-328,-163,holds=((0,0),),wear=7):
    pass

# Angular housing at the foot of the stick: folded sheet with a sloping aft end that overhangs.
SX, SY = 350, 380
HOUSE = [(252,322),(400,322),(400,404),(374,464),(258,464)]
with local(0,0,DECK):
    mx, my = 326, 393
    def shrunk(k, h, back=0):
        return [(mx+(x-mx)*(1-k/74),my+(y-my)*(1-k/71)+(back if y < 330 else 0),h) for x,y in HOUSE]
    loft([shrunk(0,0,14),shrunk(0,5,12),shrunk(1,24),shrunk(3.4,28)],plate,False)
    rim_ = [Vector(p) for p in shrunk(1.4,26)]
    for a,b in zip(rim_,rim_[1:]+rim_[:1]):
        for k in range(3):
            t = dice.uniform(k/3,k/3+.18)
            tube([a.lerp(b,t),a.lerp(b,min(1,t+dice.uniform(.08,.2)))],.7,worn,5)
    for x,y in ((262,332),(262,398),(268,455),(330,455),(368,452),(390,402),(390,334),(300,331)):
        fast(x,y,3.6,28)
    chips([(p[0],p[1]) for p in shrunk(4,28)],28,14)
    with local(278,360,0,tau/4):
        tag(0,0,42,14,('SIDE STICK - FORCE','P/N 5140-60 A'),27.2,1.95,True)
    for i in range(3): # Slots for the air of the box, on its aft slope.
        box(284+i*22,326,16,14,6,8,shroud,2)
    # Collar of the boot.
    turned(SX,SY,[(47,28),(47,31),(45,32.6),(40,32.6),(39,30)],casting,56)
    for i in range(10):
        a = i*tau/10+.2
        disk(SX+43*cos(a),SY+43*sin(a),33.6,2.2,1.2,bright,10)


# --- Side stick -------------------------------------------------------------------------------------------------------------------------------------------
def dome(r, h, coat, rings=4):
    """Large pale hat with worn steps in its crown."""
    turned(0,0,[(r+2,-2),(r+2,1),(r+.8,2),(r-.6,1)],rubber,32)
    loft([oval(0,0,d,q,q,36) for d,q in ((0,r*.8),(h*.42,r*.84),(h*.48,r),(h*.8,r),(h*.95,r*.92))],coat)
    for i in range(rings):
        q = r*(.93-.2*i)
        turned(0,0,[(q,h*.94+i*.7),(q-.5,h*.94+i*.7+.8),(q-r*.16,h*.94+i*.7+.8)],coat,32)
        turned(0,0,[(q-r*.16,h*.94+i*.7+.8),(q-r*.18,h*.94+i*.7+.5),(q-r*.2,h*.94+i*.7+.5)],worn,32)
    disk(0,0,h*.94+rings*.7+.4,r*.93-r*.2*rings+.4,1,coat,20)


with part('Stick',SX,SY,-590):
    # Folded rubber boot: it hides the force sensor.
    rows = [(13,38)]
    for i in range(4):
        r = 36-i*4.2
        rows += [(14+i*4.4,r),(16+i*4.4,r+1),(17.6+i*4.4,r-1.6),(18.2+i*4.4,r-5)]
    rows += [(33,20),(38,19.4),(40,19)]
    loft([oval(0,0,z,r,r,40) for z,r in rows],rubber)
    with local(0,0,30,-.085,'Y'), local(0,0,-30,.04,'X'):
        turned(0,0,[(20,36),(22.6,37),(22.6,41),(20,42)],casting,36)
        # Foot with the ledge where the hand rests, waist, and neck of the grip.
        neck = [(38,0,0,16,18),(42,1,-2,19.6,22.6),(46,2,-4,22,26),(50,2,-4,22,25.6),(54,1,-2,18.6,22.6),(62,0,1,16,20.6),(76,-1,3,14.8,19.6),(90,-1,5,15,20),(102,-2,6,16.8,21),(114,-3,6,18.6,22),(124,-4,6,18,20)]
        body = finer(neck,3)
        loft([oval(x,y,z,a,b,40,.66) for z,x,y,a,b in body],grip)
        for i in range(3): # Steps between the fingers, on the far side.
            z = 68+i*13
            tube([(17.4*cos(t)-1,3+22*sin(t),z) for t in [.5+k*2.1/10 for k in range(11)]],1.7,grip,8)
        for z in (52,):
            tube([(2+22.4*cos(t),-4+26.2*sin(t),z-3.6) for t in [k*tau/40 for k in range(41)]],.5,worn,5)
        # Head: a faceted block whose face turns to the pilot.
        with local(-4,3,127,-.36), local(0,0,0,.84,'X'):
            pts = rounded([(-16,-33),(12,-34),(27,-20),(31,8),(23,31),(0,35),(-23,22),(-30,-4),(-26,-24)],5,3)
            loft([[(u*k+dx,v*k+dy,h) for u,v in pts] for h,k,dx,dy in ((-40,.52,0,-8),(-32,.74,0,-5),(-14,.97,0,0),(-1,1,0,0),(2.4,.95,0,0))],grip,False)
            rim_ = [(u*.985,v*.985,1) for u,v in pts]
            for k in (2,9,15,21,28,33):
                k %= len(rim_)-2
                tube(rim_[k:k+3],.5,worn,5)
            with local(12,14,2): dome(12.6,10,cream,4)
            with local(13,-15,2): dome(9.4,9,cream,3)
            with local(-11,-15,2):
                turned(0,0,[(11,-1),(11,1.6),(9.6,2.6)],rubber,30)
                loft([oval(0,0,d,q,q,24) for d,q in ((0,6),(6,6))],cream)
                for i in range(4):
                    with local(0,0,0,i*tau/4):
                        loft([[(u,v,d) for u,v in ((3,-5),(10-k,-3.4),(10-k,3.4),(3,5))] for d,k in ((5,0),(10,.4),(11.4,1.6))],cream,False)
                disk(0,0,10,4,5,cream,18)
            with local(-13,10,2):
                turned(0,0,[(7.4,-1),(7.4,2),(6.2,2.8),(5.6,1)],rubber,26)
                loft([oval(0,0,d,q,q,26) for d,q in ((0,5.4),(5,5.4),(6.4,4.6),(6.8,3))],red)
            for u,v in ((-20,-1),(0,30),(22,2),(1,-30)):
                small(u,v,1.7,2.4)
        # Pale paddle on the inboard side, with its red mark, under the thumb.
        with local(-16,-10,87,-.5), local(0,0,0,-.2,'Y'):
            rod((6,0,0),(-4,0,0),6.4,caps,20)
            loft([[(-4-d,a*k,b*k) for a,b in pill(0,0,13,19,5,4)][::-1] for d,k in ((0,.8),(2,1),(6,1),(8,.8))],cream,False)
            box(-10.2,0,5,1,6,5,red,.2)
        # Trigger ahead of the grip, and the little finger's lever.
        tr = finer([(114,26,3,3),(108,31,5,5),(98,33,5.4,5),(88,30,5,4.6),(80,25,3,3)],3)
        loft([[(a*cos(t)-2,y+b*sin(t),z) for t in [i*tau/16 for i in range(16)]] for z,y,a,b in tr[::-1]],red)
        with local(0,-21.4,58), local(0,0,0,tau/4,'X'):
            say(0,0,'52714-08',2.2,1.2,worn)
# Lead of the stick, clipped to the housing.
bundle([(388,430,-584),(396,440,-590),(404,452,-600),(412,460,-606)],7,1.7,[rubber,rubber,sleeve],2)

# --- Armrest ------------------------------------------------------------------------------------------------------------------------------------------------------
with local(296,0,DECK):
    # Hinge on the console, arm, and the pad with its sewn edge.
    box(0,62,14,44,30,14,casting,3)
    for u in (-13,13):
        hexed(u,54,3.4,14)
    rod((-26,74,16),(26,74,16),6,bright,20)
    for u in (-17,17):
        loft([[(u+d,a,b) for a,b in ((70,10),(80,10),(136,34),(136,42),(124,42),(70,22))][::-1] for d in (-2.4,2.4)],casting,False)
    box(0,150,42,40,84,4,casting,3)
    rod((22,86,30),(30,86,30),7,caps,18)
    N, M = 18, 34
    first = len(vertices)
    for j in range(M+1):
        v = j/M*2-1
        for i in range(N+1):
            u = i/N*2-1
            edge = (max(0,1-abs(u)**5)*max(0,1-abs(v)**11))**.4
            wide = 32*(1-.12*max(0,v)**2)
            crease = .8*sin(v*17+u*2)*(abs(u) > .5)+.7*sin(v*9-u*3)
            vertices.append(frame_() @ Vector((u*wide,142+v*76,44+edge*(20-5*(1-u*u))+crease*edge)))
    for j in range(M):
        for i in range(N):
            a = first+j*(N+1)+i
            face((a,a+1,a+N+2,a+N+1),pad_,True)
    edge = pill(0,142,64,152,13,5)
    loft([[(u*k,142+(v-142)*k,h) for u,v in edge] for h,k in ((40,.97),(44.6,1))],pad_)
    tube([(u,v,45) for u,v in edge+edge[:1]],1.7,twine,7)

# --- Fittings of the walls ---------------------------------------------------------------------------------------------------------------------------------------------
for s in (-1,1):
    g = -s
    # Wires that run the length of the wall, in clamps.
    line = lambda y,z,off: (s*(reach(y)-off),y,z)
    bundle([line(y,-470+(i%2)*5,15) for i,y in enumerate((590,470,356,238,112,-20,-150,-268,-400,-498))],7,2.4,[rubber,rubber,twine,rubber,casting],20,4)
    tube(arc([line(y,-500+(i%3)*2,14) for i,y in enumerate((590,470,356,238,112,-20,-150,-268,-400,-498))],4),3.4,rail,9)
    tube(arc([line(y,-511,14) for y in (590,470,356,238,112,-20,-150,-268,-400,-498)],4),2.4,casting,8)
    for y in (420,296,174,46,-86,-210,-334):
        with wall(s,y,-490):
            box(0,2,21,11,52,4,casting,2); hexed(0,22,3,21); hexed(0,-20,3,21)
    # Vent at the shoulder: a ball in a knurled ring.
    with wall(s,-84,-448,6):
        slab(pill(0,0,62,56,10,4),wall_,14,16)
        for a in (-1,1):
            for b in (-1,1):
                fast(a*24,b*21,3,14)
        turned(0,0,[(21,14),(21,20),(19,23),(16.6,23),(16,18)],caps,40)
        loft([oval(0,0,d,r,r,32) for d,r in ((14,16),(20,15.4),(25,12.4),(26,10.6))],casting)
        disk(0,0,26.2,9.6,.2,shroud,26)
        for i in range(3):
            box(-5+i*5,0,27.4,1.4,17,1.4,casting)

# Left wall: checklist case, spare lamps, plaque.
with wall(-1,300,-548,0):
    loft([[(u,v,h) for u,v in ((-52,-40),(52,-40),(56,26),(-56,26))] for h in (0,13)],pad_,False)
    tube(bent([(-55,26,13),(55,26,13)],2),1.6,twine,7)
    for i,(w,h,c) in enumerate(((84,34,card_),(78,41,cream),(70,30,yellow))):
        box(-6+i*6,18+h/2-10,4+i*2.8,w,h,1.6,c,1)
    ribbon([((-30,-38,14.4),(1,0,0)),((-30,0,15),(1,0,0)),((-30,30,12),(1,0,0))],16,twine)
    for u in (-46,46):
        turned(u,14,[(5,13),(4.4,15),(3,15.4),(.1,15.6)],bright,18)
    say(10,-20,'CHECKLIST',3,13.4,worn)
with wall(-1,175,-556):
    slab(pill(0,0,66,46,3,3),plate,5,5); chips(pill(0,0,66,46,3,3),5,9)
    say(0,14,'CANOPY JETTISON',2.3,5.3); say(0,6.6,'SEE FLIGHT MANUAL',2,5.3)
    hazard(0,-9,50,12,5,7); box(0,-9,6,34,6.4,.6,caps); say(0,-9,'ARMED IN FLIGHT',2,6.3)
with wall(-1,40,-556):
    slab(pill(0,0,92,56,3,3),plate,6,6); chips(pill(0,0,92,56,3,3),6,9)
    say(0,21,'CIRCUIT BREAKERS',2.3,6.3)
    for i in range(10):
        u, v = -34+i%5*17, 7-i//5*21
        turned(u,v,[(5,6),(5,8),(4,9)],bright,14); push(u,v,3.2,caps,8,6); say(u,v-9.4,('5','5','10','15','5','20','5','5','10','35')[i],2,6.3)
with wall(-1,430,-548):
    slab(pill(0,0,70,56,4,3),wall_,3,3)
    for a in (-1,1):
        for b in (-1,1):
            fast(a*27,b*20,3.2,3)
    tag(0,4,40,22,('LAMP SPARES','TYPE 327 - 28 V','QTY 6'),2)
# Right wall: map light on a coiled cord, canopy handle, plaque of its switch.
with wall(1,-10,-556):
    slab(pill(0,0,80,54,4,3),plate,5,5); chips(pill(0,0,80,54,4,3),5,9)
    say(-20,17,'MAP LT',2.3,5.3); turn_knob(-20,0,-60,7,12,z=5); fast(32,18,3.2,5); fast(32,-18,3.2,5)
    with local(17,1,9,.5):
        box(0,0,3,16,30,8,bright,3)
        rod((0,-25,12),(0,18,12),10,caps,24)
        for i in range(7):
            tube([(0,-22+i*4.4,12),(0,-20+i*4.4,12)],10.7,caps,20)
        rod((0,18,12),(0,29,12),12.6,casting,24); rod((0,29,12),(0,30,12),10,cream,24)
coil = []
for i in range(150):
    k = i/149
    y = -4+k*150
    a = i*tau/7
    coil.append((reach(y)-22-24*sin(k*tau/2)+5*cos(a),y,-566-20*sin(k*tau/2)+5*sin(a)))
tube(coil,1.5,rubber,6)
with wall(1,190,-556):
    slab(pill(0,0,84,46,3,3),caps,4,4)
    say(0,15,'GROUND TEST',2.4,4.3); stroke(-34,10.6,34,10.6,4.2,.4,ink)
    for u,word in ((-26,'J1'),(0,'J2'),(26,'J3')):
        # Capped sockets for the test set, used on the ground only.
        turned(u,-7,[(9,4),(9,6),(7.6,7),(7.6,11),(6.6,12),(5,12)],rim,22); disk(u,-7,11,5.2,.6,rubber,18)
        for k in range(12):
            box(u+7.6*cos(k*tau/12),-7+7.6*sin(k*tau/12),10.6,1,1,2.6,rim,.2)
        say(u,6,word,2.2,4.3)
    for u in (-38,38):
        rivet(u,19,4,1.8,steel); rivet(u,-19,4,1.8,steel)
with wall(1,300,-552):
    slab(pill(0,0,74,50,4,3),wall_,3,3)
    for a in (-1,1):
        for b in (-1,1):
            fast(a*29,b*17,3.2,3)
    swage(0,8,48,0,6,4,wall_); swage(0,-8,48,0,6,4,wall_)

def drop_unseen(reach_=(180,200,150), keep=3000):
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
        if i in whole or shown(ids):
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
build('Raptor side consoles', str(Path(__file__).with_suffix('.glb')), 'Raptor', lit=True)

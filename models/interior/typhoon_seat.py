"""Eurofighter Typhoon ejection seat, the pedestal with the control stick, and what is around them: the
floor, the wells of the feet with their pedals, and the bulkhead behind the seat.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, exp, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import geometry, noise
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
viper_finish.COATINGS.clear() # The game paints wear of its own: a grey sheet would only weigh.


def lean_bake(mesh, *finish):
    """Neighbours share their corners in the first UV set, which only the words need. The kit would
    give every face its own, and that doubles the file."""
    viper_finish.bake(mesh,*finish)
    layer = mesh.uv_layers['Surface'].data
    for loop in mesh.loops:
        p = mesh.vertices[loop.vertex_index].co
        layer[loop.index].uv = p.x+p.z*.31, p.y+p.z*.77


tray_kit.bake = lean_bake

for coat,rgb in [(shell,'757c7f'),(rail,'35383b'),(rim,'5b5f62'),(plate,'303336'),(rubber,'2a2c2e'),(nickel,'b9bab7'),(grip,'36393c'),(safety,'cf9a1e'),(ink,'d9e0de'),(red,'b03a22')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '121314', .02, .95, .02)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
cushion = paint('Satin nylon', '5b5733', .0, .95)
hem = paint('Cushion seam', '6a5f3a', .0, .9)
khaki = paint('Seat cover', '6a5c3b', .0, .85)
black_cloth = paint('Cover seams', '2a2b2d', .0, .9)
belt = paint('Blue webbing', '5c6b6b', .0, .85)
thread = paint('Trim', 'aeab98', .0, .9)
brown = paint('Braided sleeve', '5b4c3d', .0, .85)
leather = paint('Padding', '64402a', .0, .7)
pad = paint('Head pads', '3a3c3f', .02, .75)
casting = paint('Seat castings', '383b3e', .3, .5)
enamel = paint('Worn enamel', '7a8183', .15, .55)
caps = paint('Legend caps', '2b2d2f', .0, .5)
fitting = paint('Brushed steel', '94989a', .5, .4)
light_ = paint('Side panels', '7f8789', .15, .55)
ground = paint('Floor', '4c5256', .2, .6)
wall = paint('Inner wall', '33363a', .1, .75)
primer = paint('Primer', '6d7578', .05, .7)
orange = paint('Orange band', 'c25a2b', .0, .8)
white = paint('White keys', 'cfd1cd', .0, .6)
brass = paint('Brass', '94703a', .6, .35)
lit = paint('Lamp KEYS', 'd4dbcf', .05, .5)

FLOOR, FRONT, BACK, SIDE = -1080, 1010, -560, 245
dice = Random(11)


# --- Shapes ------------------------------------------------------------------------------------------------
def finer(rows, n=4):
    """More sections between those of a body, along a smooth curve."""
    out = []
    for i in range(len(rows)-1):
        a, b, c, d = (rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append(tuple((q*2+(r-p)*t+(p*2-q*5+r*4-w)*t*t+(q*3-p-r*3+w)*t**3)/2 for p,q,r,w in zip(a,b,c,d)))
    return out+[rows[-1]]


def closed(points, n=4):
    """Smooth outline through the points."""
    return [tuple(p) for p in finer([points[-1]]+points+points[:2],n)[n:-n]][:len(points)*n]


def ccw(points):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    return points if area > 0 else points[::-1]


def pill(x, y, w, h, r=None, steps=4):
    r = min(w,h)/2 if r is None else r
    return rounded([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,steps)


def inset(points, k):
    """The outline moved inward; it runs counterclockwise."""
    out, n = [], len(points)
    for i,(x,y) in enumerate(points):
        (a,b),(c,d) = points[i-1], points[(i+1)%n]
        u, v = Vector((x-a,y-b)), Vector((c-x,d-y))
        u = u.normalized() if u.length > 1e-6 else v.normalized()
        v = v.normalized() if v.length > 1e-6 else u
        m = Vector((-u.y-v.y,u.x+v.x))
        m = m.normalized() if m.length > 1e-6 else Vector((-u.y,u.x))
        reach = k/max(.5,m.dot(Vector((-u.y,u.x))))
        out.append((x+m.x*reach,y+m.y*reach))
    return out


def solid(points, low, high, coat, edge=.8):
    """Slab of any outline with a broken upper edge."""
    points = ccw(points)
    loft([[(x,y,h) for x,y in pts] for pts,h in ((points,low),(points,high-edge),(inset(points,edge),high))],coat,False)


def prism(points, x, w, coat, edge=1.2):
    """Plate that stands beside the pilot; its outline is (forward, up)."""
    points = ccw(points)
    small_ = inset(points,edge)
    loft([[(u,y,z) for y,z in pts] for pts,u in ((small_,x-w/2),(points,x-w/2+edge),(points,x+w/2-edge),(small_,x+w/2))],coat,False)


def quad(points, coat, toward):
    """Flat face that looks the given way."""
    pts = [Vector(p) for p in points]
    n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
    plank(pts if n.dot(Vector(toward)) > 0 else pts[::-1],coat)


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


def hoop_solid(outer, inner, thick, coat, edge=2.2):
    """Flat ring between two outlines with the same number of points, its edges broken."""
    n = len(outer)
    rows = [(outer,-thick/2+edge),(outer,thick/2-edge),(inset(outer,edge*.3),thick/2-edge*.3),(inset(outer,edge),thick/2),(inset(inner,-edge),thick/2),(inset(inner,-edge*.3),thick/2-edge*.3),(inner,thick/2-edge),(inner,-thick/2+edge),(inset(inner,-edge),-thick/2),(inset(outer,edge),-thick/2)]
    first = len(vertices)
    for pts,z in rows:
        vertices.extend(frame_() @ Vector((*p,z)) for p in pts)
    for k in range(len(rows)):
        m = (k+1)%len(rows)
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+k*n+j,first+m*n+j,first+m*n+i),coat,k not in (3,8))


def rivet(x, y, z=0, r=3, coat=None, h=1, n=8):
    first = len(vertices)
    for k,d in ((1,0),(.62,h)):
        vertices.extend(frame_() @ Vector((x+r*k*cos(i*tau/n),y+r*k*sin(i*tau/n),z+d)) for i in range(n))
    coat = casting if coat is None else coat
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+j,first+n+j,first+n+i),coat,True)
    face(range(first+n,first+n*2),coat)


def cap(x, y, z, r, coat, n=12):
    """Round face without sides."""
    first = len(vertices)
    vertices.extend(frame_() @ Vector(p) for p in oval(x,y,z,r,r,n))
    face(range(first,first+n),coat)


def fast(x, y, r=4.2, z=0, coat=None):
    """Flush screw, its slot filled with dirt."""
    turned(x,y,[(r+1.5,z),(r+1.1,z+1.1),(r,z+.7)],casting if coat is None else coat,12)
    cap(x,y,z+1.2,r,fitting,12)
    with local(x,y,z+1.35,(x*.7+y*1.3)):
        stroke(-r*.74,0,r*.74,0,0,1.1,shroud)


def hexbolt(x, y, r=5, z=0):
    """Pale bolt with a socket, on its washer."""
    n = 18 if r > 4.2 else 10
    turned(x,y,[(r*1.45,z-.5),(r*1.45,z+.8),(r*1.3,z+1.2),(r,z+1.2)],fitting,n)
    turned(x,y,[(r,z+1),(r,z+4),(r*.84,z+4.8)],nickel,n)
    cap(x,y,z+4.8,r*.84,nickel,n)
    with local(x,y,0,(x+y)*.37):
        cap(0,0,z+5,r*.5,shroud,6)


def worn(run, n, coat=None, r=(.25,.7), long_=(2,14)):
    """Paint knocked off an edge: bright slivers of uneven length along a path."""
    run = [Vector(p) for p in run]
    marks = [0]
    for a,b in zip(run,run[1:]):
        marks.append(marks[-1]+(b-a).length)
    def at(d):
        d = max(0,min(marks[-1]-1e-5,d))
        i = next(k for k in range(len(run)-1) if marks[k+1] > d)
        return run[i].lerp(run[i+1],(d-marks[i])/(marks[i+1]-marks[i]))
    spot = dice.uniform(0,marks[-1])
    for _ in range(n):
        # Knocks come in groups.
        spot = dice.uniform(0,marks[-1]) if dice.random() < .45 else spot+dice.uniform(-26,26)
        d = min(marks[-1]*.8,long_[0]+(long_[1]-long_[0])*dice.random()**2.2)
        lo = max(0,min(marks[-1]-d,spot))
        pts, thick = [at(lo+d*k/3) for k in range(4)], dice.uniform(*r)
        if (pts[3]-pts[0]).length < .3:
            continue
        way = (pts[3]-pts[0]).normalized()
        u = way.orthogonal().normalized(); v = way.cross(u)
        loft([[p+(u*c+v*e)*thick*k for c,e in ((1,0),(0,1),(-1,0),(0,-1))] for p,k in zip(pts,(.3,1,.8,.2))],steel if coat is None else coat)


def rub(a, b, n, coat=None, r=(.25,.7), long_=(1.5,12)):
    worn([a,b],n,coat,r,long_)


def chips(points, z, n, coat=None, w=(.25,.8), long_=(1,8)):
    """Bare metal along the edge of a flat part."""
    points = ccw(points)
    for _ in range(n):
        i = dice.randrange(len(points))
        a, b = points[i-1], points[i]
        long = hypot(b[0]-a[0],b[1]-a[1])
        if long < 2:
            continue
        k, d = dice.random()*.8, dice.uniform(*long_)/long
        nx, ny = -(b[1]-a[1])/long*.8, (b[0]-a[0])/long*.8
        p = [a[j]+(b[j]-a[j])*k for j in (0,1)]
        q = [a[j]+(b[j]-a[j])*min(.97,k+d) for j in (0,1)]
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.08,dice.uniform(*w),steel if coat is None else coat)


def flake(x, y, z, r, coat):
    """Irregular spot where the paint is gone."""
    n = dice.randint(5,8)
    first = len(vertices)
    vertices.extend(frame_() @ Vector((x+r*dice.uniform(.45,1.1)*cos(i*tau/n),y+r*dice.uniform(.45,1.1)*sin(i*tau/n),z)) for i in range(n))
    face(range(first,first+n),coat)


def corrugated(points, r, coat, n=6, step=7.4, sides=10):
    run = arc(points,n)
    tube(run,r*.88,coat,sides)
    for a,b in zip(run,run[1:]):
        steps = max(1,round((b-a).length/step))
        for i in range(steps):
            p, d = a.lerp(b,i/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,sides)


def strap(points, w, coat, across=(1,0,0), up=(0,0,1), thick=2.6, n=6, dashes=(0,), dash=None, bend=.7):
    """Woven strap along a smooth path. `across` is one direction, or one for each point. Each side has
    corners of its own, so that the light turns along the strap and not over its edges."""
    path = arc([Vector(p) for p in points],n)
    if isinstance(across[0],(int,float)):
        ways = [Vector(across)]*len(path)
    else:
        ways = []
        for i in range(len(points)-1):
            ways += [Vector(across[i]).lerp(Vector(across[i+1]),j/n) for j in range(n)]
        ways.append(Vector(across[-1]))
    rows, sign = [], None
    for i,p in enumerate(path):
        along = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        u = ways[i]; u = (u-along*u.dot(along)).normalized()
        m = along.cross(u)
        if sign is None:
            sign = 1 if m.dot(Vector(up)) > 0 else -1
        rows.append((p,u,m*sign))
    def strip(lines, outward):
        first, k = len(vertices), len(lines)
        for c,u,m in rows:
            vertices.extend(frame_() @ (c+u*(a*w/2)+m*b) for a,b in lines)
        for i in range(len(rows)-1):
            for j in range(k-1):
                ids = [first+i*k+j,first+i*k+j+1,first+(i+1)*k+j+1,first+(i+1)*k+j]
                a, b, d = (vertices[ids[q]] for q in (0,1,3))
                c,u,m = rows[i]
                look = frame_().to_3x3() @ (m*outward[1]+u*outward[0])
                face(ids if (b-a).cross(d-a).dot(look) > 0 else ids[::-1],coat,True)
    h = thick/2
    strip([(-.97,h-.3),(-.5,h+bend*.7),(0,h+bend),(.5,h+bend*.7),(.97,h-.3)],(0,1))
    strip([(-.97,-h),(.97,-h)],(0,-1))
    strip([(-.97,-h),(-1,0),(-.97,h-.3)],(-1,0))
    strip([(.97,-h),(1,0),(.97,h-.3)],(1,0))
    for off in dashes:
        rise = h+bend*(1-off*off)+.12
        for (c,u,m),(d,v,q) in zip(rows,rows[1:]):
            long = (d-c).length
            k = max(1,round(long/7))
            for i in range(k):
                a, b = c.lerp(d,(i+.15)/k)+u*(off*w/2)+m*rise, c.lerp(d,(i+.7)/k)+v*(off*w/2)+q*rise
                seam_dash(a,b,u,m,dash)
    return rows


def seam_dash(a, b, u, m, coat=None, w=.8):
    side = (b-a).normalized().cross(m)*(w/2)
    pts = [a-side,b-side,b+side,a+side]
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(m) < 0:
        pts = pts[::-1]
    first = len(vertices)
    vertices.extend(frame_() @ p for p in pts)
    face(range(first,first+4),thread if coat is None else coat)


def bar_tack(rows, i, w, thick=2.6, count=9, coat=None, slant=0):
    """Row of pale stitches across a strap."""
    c, u, m = rows[i]
    along = m.cross(u)
    for k in range(count):
        x = (k-(count-1)/2)/count*w*.92
        a = c+u*x+m*(thick/2+.95)+along*(sin(k*2.1)*.5)
        seam_dash(a,a+u*(w*.62/count)+along*slant,along,m,coat,1.2)


@contextmanager
def tilted(x, y, z, turn=0, tip=0, roll=0):
    with local(x,y,z,turn), local(0,0,0,tip,'X'), local(0,0,0,roll,'Y'):
        yield


# --- Cushions ------------------------------------------------------------------------------------------------
def border(outline):
    """Gives the distance of a place to the outline, -1 outside."""
    pts = [Vector(p) for p in outline]
    def off(x, y):
        p, near, hit = Vector((x,y)), 1e12, False
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if (a.y > y) != (b.y > y) and x < a.x+(y-a.y)/(b.y-a.y)*(b.x-a.x):
                hit = not hit
            d = b-a
            t = max(0,min(1,(p-a).dot(d)/max(1e-9,d.length_squared)))
            near = min(near,(p-a-d*t).length_squared)
        return near**.5 if hit else -1
    return off


def quilt(outline, top, base, roll=26, seam=0, covered=None):
    """Cloth over foam. `top` is its height away from the edge, `base` the height of the edge. The
    game lays the relief of waffle_map.py on it."""
    outline = ccw(outline)
    n, off, step = len(outline), border(outline), 7
    points, depths, sewn = [Vector(p) for p in outline], [0]*n, [0]*n
    if seam:
        ring = inset(outline,seam)
        points += [Vector(p) for p in ring]; depths += [seam]*n; sewn += [2]*n
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    for j in range(int(low[1]/step)-1,int(high[1]/step)+2):
        for i in range(int(low[0]/step)-1,int(high[0]/step)+2):
            x, y = i*step, j*step
            d = off(x,y)
            if d < step*.45 or seam and abs(d-seam) < step*.45:
                continue
            if covered and covered(x,y) > 14 and (i%4 or j%4):
                continue
            points.append(Vector((x,y))); depths.append(d); sewn.append(0)
    edges = [(i,(i+1)%n) for i in range(n)]
    if seam:
        edges += [(n+i,n+(i+1)%n) for i in range(n)]
    flat = geometry.delaunay_2d_cdt(points,edges,[],1,1e-4)
    first = len(vertices)
    for p,src in zip(flat[0],flat[3]):
        k = src[0] if src else 0
        d = depths[k] if src else max(0,off(p.x,p.y))
        b = base(p.x,p.y)
        rise = 1-(1-min(1,d/roll))**2.4
        z = b+(top(p.x,p.y)-b)*rise
        if src and sewn[k] == 2:
            z -= 1.3
        vertices.append(frame_() @ Vector((p.x,p.y,z)))
    for ids in flat[2]:
        face([first+i for i in ids],cushion,True)


def cord(outline, height, r, coat):
    """Piping along an outline."""
    run = [Vector((x,y,height(x,y))) for x,y in outline]
    run = run+run[:1]
    tube(run,r,coat,7)


def stitches(run, height, step=5.6, long_=3.4, coat=None, w=.8):
    """Thread along a path on a cushion."""
    pts = [Vector((*p,0)) for p in run]
    left = 0
    for a,b in zip(pts,pts[1:]):
        whole = (b-a).length
        if whole < 1e-6:
            continue
        way = (b-a)/whole
        s = left
        while s < whole:
            p, q = a+way*s, a+way*min(whole,s+long_)
            p.z, q.z = height(p.x,p.y), height(q.x,q.y)
            seam_dash(p,q,None,Vector((0,0,1)),coat,w)
            s += step
        left = s-whole


# --- Floor, bulkheads and the structure under the panel ------------------------------------------------------------
def floor_():
    quad([(-SIDE,BACK,FLOOR),(SIDE,BACK,FLOOR),(SIDE,FRONT,FLOOR),(-SIDE,FRONT,FLOOR)],ground,(0,0,1))
    quad([(-SIDE,BACK,FLOOR-6),(SIDE,BACK,FLOOR-6),(SIDE,FRONT,FLOOR-6),(-SIDE,FRONT,FLOOR-6)],ground,(0,0,-1))
    for s in (-1,1):
        a, b = sorted((s*114,s*240))
        m = (a+b)/2
        # Heel plate: a sheet with raised ribs, scuffed through to the primer and the metal.
        for y,l in ((452,150),(640,214),(830,154)):
            solid(pill(m,y,b-a,l,5,3),FLOOR,FLOOR+3.4,ground,1)
            for u in (a+9,b-9):
                for v in (-l/2+9,l/2-9):
                    fast(u,y+v,3.6,FLOOR+3.2,ground)
        for i in range(12):
            y = 556+i*15.4
            solid(pill(m,y,b-a-34,4.6,2,2),FLOOR+3,FLOOR+5.2,ground,.8)
            for _ in range(4):
                x, l = m+dice.gauss(0,24), dice.uniform(4,24)
                x = max(a+18,min(b-18-l,x))
                stroke(x,y,x+l,y+dice.uniform(-.5,.5),FLOOR+5.3,dice.uniform(.7,2.4),dice.choice((primer,primer,rim,fitting)))
        for _ in range(120):
            x, y = max(a+8,min(b-8,m+dice.gauss(0,30))), dice.gauss(690,96)
            if not 390 < y < 900 or 737 < y+dice.uniform(-1,1) < 753:
                continue
            lift = FLOOR+3.55
            if dice.random() < .55:
                flake(x,y,lift,dice.uniform(.8,5.5)*dice.random()**.4,primer)
            else:
                t, l = dice.uniform(1,2.1), dice.uniform(4,26)
                stroke(x,y,min(b-4,max(a+4,x+l*cos(t))),y+l*sin(t),lift+.1,dice.uniform(.25,.8),dice.choice((primer,rim,rim)))
    # Front bulkhead with its stiffeners, seen between the pedals.
    quad([(-SIDE,FRONT,FLOOR),(SIDE,FRONT,FLOOR),(SIDE,FRONT,-466),(-SIDE,FRONT,-466)],wall,(0,-1,0))
    quad([(-SIDE,FRONT+6,FLOOR),(SIDE,FRONT+6,FLOOR),(SIDE,FRONT+6,-466),(-SIDE,FRONT+6,-466)],wall,(0,1,0))
    for x in (-224,-172,-122,122,172,224):
        box(x,FRONT-5,-480,12,10,590,wall,1.5)
        for i in range(10):
            with tilted(x,FRONT-10,-520-i*56,0,tau/4):
                rivet(0,0,0,3,fitting if i%4 == 1 else wall)
    for z in (-760,-930):
        box(0,FRONT-4,z,SIDE*2-4,8,16,wall,1)
    # Lines that cross the bulkhead behind the pedals.
    for s in (-1,1):
        for k,(coat,r) in enumerate(((rubber,6),(casting,4.4),(brown,3.6))):
            x = s*(206-k*15)
            tube(arc([(x,990,-520),(x-s*4,982-k*4,-650),(x+s*5,986,-800),(x-s*2,976,-930),(x,984,FLOOR+2)],5),r,coat,10)
            for z in (-700,-880):
                box(x,988,z,r*3,18,7,fitting,1.5)


def under_panel():
    """Louvred ducts, brackets and wiring that close the space below the instrument panel."""
    quad([(-SIDE,662,-474),(SIDE,662,-474),(SIDE,FRONT,-474),(-SIDE,FRONT,-474)],shroud,(0,0,-1))
    for s in (-1,1):
        a, b = sorted((s*106,s*242))
        m, w = (a+b)/2, b-a
        # The duct behind its slats: its mouth looks at the knees.
        quad([(a,722,-478),(b,722,-478),(b,716,-560),(a,716,-560)],shroud,(0,-1,-.1))
        quad([(a,716,-560),(b,716,-560),(b,FRONT,-566),(a,FRONT,-566)],wall,(0,0,-1))
        for i in range(8):
            z = -484-i*9.4
            with tilted(m,694+i*.6,z,0,-.62):
                solid(pill(0,0,w-10,15,1.4,2),-1.1,1.1,casting,.5)
        for x in (a+3,b-3,m):
            prism([(682,-476),(716,-476),(716,-562),(692,-562)],x,3 if x == m else 5,rail,.6)
        box(m,698,-556,w,24,8,rail,1.5)
        for x in (a+14,m-16,m+16,b-14):
            with tilted(x,686,-560,0,tau/4):
                fast(0,0,3,-.2)
        # Hangers of the pedals and the bundle of wires that sags across.
        for x in (a+24,b-24):
            prism([(800,-566),(900,-566),(880,-606),(846,-624),(816,-606)],x,5,rail,.8)
            for y,z in ((822,-582),(872,-582)):
                with local(x-s*3,y,z), local(0,0,0,-s*tau/4,'Y'):
                    rivet(0,0,0,4,fitting)
        for k,(coat,r) in enumerate(((rubber,5.4),(brown,4),(rubber,3.4),(casting,3))):
            y, z = 752+k*9, -574-(k%2)*7
            tube(arc([(a,y,z+8),(a+w*.3,y+3,z-6-k),(a+w*.66,y-2,z-8+k),(b,y,z+6)],6),r,coat,10)
        for t in (.22,.5,.8):
            rod((a+w*t-3,766,-583),(a+w*t+3,766,-583),17,black_cloth,14)


# --- Rudder pedals -------------------------------------------------------------------------------------------------------
def pedals():
    """Cast plates with rounded windows and a broad toe, worn along their webs."""
    for s in (-1,1):
        x = s*156
        with tilted(x,862,-750,0,tau/4-.24):
            # Local up runs along the plate, and the third axis points at the pilot.
            out = rounded([(-38,-116),(38,-116),(57,-92),(57,-20),(53,2),(53,104),(40,117),(-40,117),(-53,104),(-53,2),(-57,-20),(-57,-92)],9,3)
            gaps = [pill(0,-66,60,50,11,3),pill(0,3,60,38,10,3),pill(0,66,60,38,10,3)]
            holed(out,gaps,casting,0,15,shroud)
            for ring in [out]+gaps: # Rolled rims.
                tube([(u,v,.4) for u,v in ring+ring[:1]],2.3,casting,6)
            for u,v in ((-45,-32),(45,-32),(-42,35),(42,35),(-42,100),(42,100),(-46,-98),(46,-98)):
                fast(u*.98,v*.98,3,.2)
            # Tread of the toe part.
            for i in range(4):
                solid(pill(0,-97.5-i*4.4,66-i*4,2.4,1.1,2),0,2.4,casting,.6)
            for v,k in ((-32,34),(35,34),(-96,26),(98,14)):
                for _ in range(k):
                    u, l, h = dice.gauss(0,18), dice.uniform(2,18), v+dice.gauss(0,2.6)
                    if abs(u) < 32:
                        stroke(u,h,u+l,h+dice.uniform(-.8,.8),.2,dice.uniform(.2,1),dice.choice((primer,rim,rim)))
                    if dice.random() < .5:
                        flake(max(-44,min(44,dice.gauss(0,18))),v+dice.gauss(0,2.4),.25,dice.uniform(.4,2),dice.choice((primer,rim)))
            for ring in [out]+gaps:
                worn([(u,v,2.2) for u,v in ring+ring[:1]],14,fitting,(.4,.9),(3,26))
        # Steel rods behind the windows, arms, tie bars and the adjuster.
        rod((x-64,884,-744),(x+64,884,-744),6,steel,18)
        rod((x-64,908,-800),(x+64,908,-800),5,fitting,14)
        for u in (-62,62):
            tube([(x+u,850,-590),(x+u,872,-660),(x+u,884,-744),(x+u,908,-800),(x+u,930,-846)],7,casting,12)
            with local(x+u*1.09,884,-744), local(0,0,0,tau/4,'Y'):
                disk(0,0,3,11,6,rail,20); disk(0,0,4,5,8,steel,6)
        tube(arc([(x,930,-860),(x,946,-930),(x,938,-1010),(x,930,FLOOR)],5),13,casting,16)
        solid(pill(x,930,96,70,8,3),FLOOR,FLOOR+14,casting,2)
        for u in (-38,38):
            for v in (-24,24):
                hexbolt(x+u,930+v,4,FLOOR+14)
        rod((x-20,922,-900),(x-20,1002,-880),9,rail,18)
        rod((x-20,936,-896),(x-20,966,-889),12,fitting,24)
        for i in range(5):
            rod((x-20,940+i*5,-895+i*1.2),(x-20,942+i*5,-894.5+i*1.2),13.4,rail,20)
        rod((x+24,924,-880),(x+24,1004,-846),5,fitting,14)


# --- Pedestal ---------------------------------------------------------------------------------------------------------------------
EDGE = 102 # Half of its width.
LEAN = atan2(120,124) # Of the switch panel, whose middle is at PANEL.
PANEL = (0,578,-608)
RIDGE = ((101,516,-668),(66,392,-786)) # Corners of the sloping top, right side.
SLOPE = atan2(118,124)
PIVOT = (0,470,-725)


def lamp_key(x, y, word, size=3.9):
    """Square key in a deep frame; its legend glows."""
    solid(pill(x,y,21.4,21.4,2.4,2),4,6.6,rail,.6)
    holed(pill(x,y,19.6,19.6,2,2),[pill(x,y,16.2,16.2,1.2,2)],caps,9.4,5,shroud)
    solid(pill(x,y,15.2,15.2,1.2,2),4,8.6,caps,.9)
    say(x,y,word,size,8.75,lit)
    chips(pill(x,y,19.6,19.6,2,2),9.4,3,rim,(.2,.5),(1,5))


def stud(x, y, word, r=8.4, angle=.5):
    """Dark knob with a pale line."""
    turned(x,y,[(r+3,4),(r+3,5.4),(r+1.6,6.2),(r+.6,5)],fitting,28)
    star = [(r*(1-.07*max(0,cos(12*a))**2),a) for a in [i*tau/72 for i in range(72)]]
    with local(x,y,4,angle):
        loft([[(q*k*cos(a),q*k*sin(a),h) for q,a in star] for h,k in ((0,1.04),(3,1.02),(15,.93),(16.6,.84))],caps)
        disk(0,0,16.9,r*.7,.6,rubber,24)
        stroke(0,r*.1,0,r*.8,17,1.2,ink)
    say(x,y+r+6.4,word,2.6,4.2,ink)


def fence(x, y, w, h, tall=13):
    solid(ccw([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]),4,tall,light_,.5)


def switch_panel():
    with tilted(*PANEL,0,LEAN):
        solid([(-EDGE,-86.3),(EDGE,-86.3),(EDGE,86.3),(-EDGE,86.3)],-8,0,enamel,1.2)
        # Two light plates, their joint cut on a slant.
        main = rounded([(-98,-84),(98,-84),(98,-11),(26,32),(26,84),(-98,84)],7,3)
        side = rounded([(28.6,84),(98,84),(98,-7.4),(28.6,34)],4,3)
        solid(main,0,4,light_,.9)
        solid(side,0,3.2,light_,.9)
        chips(main,4,46,steel,(.3,.9)); chips(side,3.2,22,steel,(.3,.8))
        for x,y in ((-89,74),(89,74),(-85,-72),(85,-72)):
            hexbolt(x,y,4.6,3.6)
        for i,word in enumerate(('NVE','FLIR','CHAN\nSEL','T/C')):
            lamp_key(-74,43-i*28,word,3.1 if '\n' in word else 3.9)
        for i in range(5):
            fence(-74,57-i*28,25,2)
        for i in range(4):
            fence(-61.4,43-i*28,1.6,16,8)
        for x,y,word in ((13,7,'T/O'),(41,-11,'A/A'),(69,-29,'NAV'),(41,-39.6,'LDG'),(13,-21.6,'A/S')):
            lamp_key(x,y,word)
        # Fences that step down with the keys.
        for x,y in ((13,7),(41,-11),(69,-29)):
            fence(x+1,y+13.4,26,2)
            fence(x+13.7,y-(8 if x < 60 else 0),1.8,42 if x < 60 else 28)
        fence(0,-7.4,1.8,54); fence(13,-35,26,2); fence(41,-53,26,2)
        for x,y,word,a in ((-42,46,'BRT',.6),(-10,46,'HUD',-.5),(-30,8,'CON',1.1)):
            stud(x,y,word,8.4,a)
        for x in (-42,-10):
            for i in range(9):
                t = 2.3-i*.575
                stroke(x-sin(t)*12.6,46+cos(t)*12.6,x-sin(t)*14.4,46+cos(t)*14.4,4.15,.5,engraving)
        mark_ = lambda *p: stroke(*p,4.15,.6,engraving)
        mark_(-54,68,2,68); mark_(-54,68,-54,64); mark_(2,68,2,64); say(-26,72.6,'LIGHTING',2.7,4.2,ink)
        # Round push button on a striped plate, sunk in a tall collar.
        with local(64,42,0):
            solid(pill(0,1,50,60,5,3),3,5,light_,.8)
            with local(0,-1,5):
                hazard(0,0,42,44,0,11.4)
            chips(pill(0,-1,42,44,.5,1),5.8,16,steel)
            turned(0,-1,[(17.6,5),(17.6,12.6),(16.8,14),(14.8,14),(14,12.6),(14,5.4)],fitting,44)
            disk(0,-1,6,15,1,shroud,32)
            solid(pill(0,-1,18,18,2,3),5,10.6,rim,1)
            solid(pill(0,-1,13,13,1.4,3),10,11.6,caps,.6)
            say(0,26.6,'SRP',2.8,5.2,ink)
            for u,v in ((-21,-26),(21,-26),(-21,27),(21,27)):
                small(u,v,1.9,5)
        for _ in range(38): # Hairline scratches and small knocks.
            x, y, t, l = dice.uniform(-94,94), dice.uniform(-80,-62), dice.uniform(-.7,.7), dice.uniform(3,18)
            stroke(x,y,min(96,x+l*cos(t)),max(-82,min(-58,y+l*sin(t))),4.1,dice.uniform(.12,.35),primer)
        for _ in range(26):
            flake(dice.uniform(-94,94),dice.uniform(-81,-60),4.1,dice.uniform(.3,1.3),steel)


def foot():
    """Faceted casting below the switches."""
    (bx,by,bz),(cx,cy,cz) = RIDGE
    dy, dz = 505, -772
    fy = 408
    with tilted(0,(by+cy)/2,(bz+cz)/2,0,SLOPE):
        long = hypot(by-cy,bz-cz)/2
        o = (PIVOT[1]-(by+cy)/2)/cos(SLOPE)
        # Opening for the stick, under its own plate.
        hole = [(43*cos(i*tau/44),o-1+58*sin(i*tau/44)) for i in range(44)]
        holed([(-bx,long),(-cx,-long),(cx,-long),(bx,long)],[hole],enamel,0,45,shroud)
        apron = rounded([(-47,-long+9),(47,-long+9),(60,long-1.4),(-60,long-1.4)],4,3)
        holed(apron,[[(u*1.02,o+(v-o)*1.012) for u,v in hole]],light_,2,2)
        chips(apron,2,22,steel,(.3,.8))
        for u,v in ((-41,-long+15),(41,-long+15),(-52,long-10),(52,long-10)):
            small(u,v,2.8,2)
        for _ in range(26):
            u, v = dice.uniform(-60,60), dice.uniform(-long+3,-long+30)
            flake(u,v,2.12 if abs(u) < 44 and v > -long+10 else .1,dice.uniform(.3,1.4),steel)
        ring = [(u,v,1.9) for u,v in hole]
        worn(ring+ring[:1],16,steel,(.3,.6),(3,18))
    for s in (-1,1):
        B, C = (s*bx,by,bz), (s*cx,cy,cz)
        D, E = (s*EDGE,dy,dz), (s*78,fy,-880)
        quad([B,D,C],enamel,(s,-1,.4))
        quad([C,D,E],enamel,(s,-1,.1))
        quad([D,(s*EDGE,dy+4,FLOOR),(s*78,fy+6,FLOOR),E],enamel,(s,-1,0))
        quad([(s*EDGE,640,-548),(s*EDGE,FRONT,-548),(s*EDGE,FRONT,FLOOR),(s*EDGE,dy+4,FLOOR),D,(s*EDGE,by,bz)],enamel,(s,0,0))
        # Rounded edges, rubbed through where hands and knees touch them.
        for p,q,k in ((B,C,16),(B,D,6),(D,C,5),(C,E,9),(D,E,3)):
            tube([p,q],1.4,enamel,8)
            rub(Vector(p)+Vector((0,-.6,.9)),Vector(q)+Vector((0,-.6,.9)),k,steel,(.4,.8))
        tube([(s*EDGE,dy,dz),(s*EDGE,dy+4,FLOOR)],1.4,enamel,8)
        # Cover on the side of the foot.
        with local(s*EDGE,690,-840), local(0,0,0,s*tau/4), local(0,0,0,tau/4,'X'):
            solid(pill(0,0,240,300,14,4),-1,2.6,light_,.9)
            for u in (-108,0,108):
                for v in (-138,138):
                    fast(u,v,3.8,2.4)
    quad([(-cx,cy,cz),(cx,cy,cz),(78,fy,-880),(-78,fy,-880)],enamel,(0,-1,-.2))
    quad([(-78,fy,-880),(78,fy,-880),(78,fy+6,FLOOR),(-78,fy+6,FLOOR)],enamel,(0,-1,0))
    tube([(-cx,cy,cz),(cx,cy,cz)],1.4,enamel,8)
    rub((-cx,cy-.6,cz+.9),(cx,cy-.6,cz+.9),14,steel,(.4,.9))
    with tilted(0,fy+3,-985,0,tau/4):
        solid(pill(0,26,112,84,6,3),-1,2.4,enamel,.9)
        for u in (-48,48):
            for v in (-8,60):
                fast(u,v,3.6,2.2)
        solid(pill(0,34,52,22,2,2),2,3,caps,.3)
        say(0,38.4,'STICK SENSOR',2.7,3.2,ink); say(0,30,'ACCESS',2.7,3.2,ink)
    quad([(-EDGE,640,-548),(EDGE,640,-548),(EDGE,FRONT,-548),(-EDGE,FRONT,-548)],wall,(0,0,1))
    # Flange on the floor.
    solid([(-118,FRONT-2),(-118,500),(-90,392),(90,392),(118,500),(118,FRONT-2)],FLOOR,FLOOR+8,enamel,2)
    for x,y in ((-84,400),(0,400),(84,400),(-109,520),(109,520),(-111,680),(111,680)):
        hexbolt(x,y,3.6,FLOOR+8)
    # Folds of the boot, sunk in the opening.
    px, py, pz = PIVOT
    rows = []
    for i in range(23):
        t = i/22
        rows.append((pz-34+t*21,40-6*t+1.8*cos(t*tau*4)))
    tip = lambda z,r,i: [(r*cos(a),py+r*1.06*sin(a),z+r*sin(a)*.82*(1-i/22)**3) for a in [k*tau/40 for k in range(40)]]
    loft([tip(z,r,i) for i,(z,r) in enumerate(rows)],rubber)
    disk(0,py+8,pz-46,72,2,shroud,24)


# --- Stick ------------------------------------------------------------------------------------------------------------------------------
HEAD = [(-50,-3),(-49,12),(-39,24),(-20,31),(2,34),(26,32),(43,24),(49,11),(48,-7),(42,-18),(32,-24),(27,-34),(24,-44),(-13,-43),(-20,-34),(-36,-28),(-46,-17)]


def ribbed(x, y, w, h, z, tall, coat, n=9, tip=0):
    """Block with grooves across, for the thumb."""
    with tilted(x,y,z,0,tip):
        solid(pill(0,0,w,h,2,2),0,tall,coat,1)
        for i in range(n):
            v = (i-(n-1)/2)*h*.86/n
            loft([[(u,v+d,q) for u,d,q in ((-w/2+.8,-.9,tall-.2),(w/2-.8,-.9,tall-.2),(w/2-.8,.9,tall-.2),(-w/2+.8,.9,tall-.2))],
                  [(u,v+d,q) for u,d,q in ((-w/2+1,-.4,tall+.9),(w/2-1,-.4,tall+.9),(w/2-1,.4,tall+.9),(-w/2+1,.4,tall+.9))]],coat,False)


def grip_head():
    """Broad head whose flat face looks at the pilot; the third axis leaves it."""
    outline = ccw(closed(HEAD,3))
    loft([[(u*k+dx,v*k+dy,h) for u,v in outline] for h,k,dx,dy in finer([(-47,.40,-1,8),(-43,.60,-1,7),(-32,.82,0,4),(-17,.95,0,1),(-5,1,0,0),(-1.6,.995,0,0),(0,.965,0,0)],2)],grip)
    edge = [(u*.982,v*.982,-.7) for u,v in outline]
    worn(edge+edge[:1],34,steel,(.25,.65),(2,22)) # Rubbed along its rim.
    for _ in range(26):
        a = dice.uniform(0,tau); k = dice.uniform(.55,.93)
        p = outline[int(a/tau*len(outline))%len(outline)]
        flake(p[0]*k,p[1]*k,.1,dice.uniform(.25,.9),steel)
    # Four-way hat in its raised collar.
    with local(-24,-10,0):
        turned(0,0,[(16,0),(15.6,3),(14.6,4),(13.2,4),(12.6,2.6),(12.6,.4)],grip,40)
        disk(0,0,.8,13,.6,shroud,28)
        loft([oval(0,0,h,r,r,32) for h,r in ((0,6),(4,6.4),(5.4,10),(8,10.8),(9.6,10.2))],rim)
        for i in range(4):
            with local(0,0,0,i*tau/4+.4):
                loft([[(u*k+7.2,v*k,h) for u,v in ((-3.6,-3.4),(3.6,-5.4),(3.6,5.4),(-3.6,3.4))] for h,k in ((9,1),(12.6,.96),(13.6,.78))],rim,False)
                stroke(10.4,-4,10.4,4,13,.5,steel)
        disk(0,0,10.2,4.4,1,casting,20)
    # Trim slide standing above the slot, and the slot with its red-marked arming bar.
    ribbed(9,16,19,31,-2,9,grip,9,.10)
    for v in (-15,15):
        stroke(1,16+v,17,16+v,8.4+v*.1,.5,steel)
    holed(pill(31,2,27,42,4,3),[pill(32,1,19,34,2.4,3)],grip,3.4,3.6,shroud)
    solid(pill(32,1,20,35,2,3),-.4,.4,shroud,.1)
    solid(pill(27.6,-4,9.6,20,1.4,2),0,8.4,rim,1)
    solid(pill(27.4,2.4,5.4,5.4,1,2),8,9.4,red,.4)
    solid(pill(36.4,-3,6.4,18,2.8,3),0,6.2,red,1)
    solid(pill(17.6,-12,10,14,2,2),0,6,rim,1.4)
    # Two pale buttons, a third below, and the round grey hat on the neck.
    for u,v,r in ((-17,17,3.6),(-14,8.4,2.5),(-1,-31,3.6)):
        turned(u,v,[(r+1.5,0),(r+1.4,1),(r+.5,1.4),(r,.6)],rim,22)
        loft([oval(u,v,h,q,q,22) for h,q in ((0,r),(2.4,r),(3.2,r*.7))],nickel)
    with tilted(9,-58,-6,0,.30):
        loft([oval(0,0,h,q,q*1.04,32) for h,q in ((-26,15),(-8,15.6),(0,15),(1.8,14))],grip)
        turned(0,0,[(12.4,1.6),(12.2,3.6),(11.2,4.2),(10.2,3.6),(10,1.8)],caps,32)
        loft([oval(0,0,h,q,q,28) for h,q in ((1,8.4),(5,8.6),(7,8),(7.6,6.4))],rim)
        for i in range(8):
            with local(0,0,0,i*tau/8):
                stroke(2,0,6.2,0,7.75,.8,casting)


def stick():
    with part('Stick',*PIVOT):
        # Stepped black base, knurled steel collar.
        rows = [(-4,25),(2,28.4)]
        for i in range(4):
            r = 33.2-i*.5
            rows += [(4+i*7,r-1.8),(5+i*7,r),(9+i*7,r),(10+i*7,r-1.8)]
        loft([oval(0,0,z,r,r,44) for z,r in rows+[(32,29)]],rubber)
        teeth = [(33.2 if i%4 < 2 else 31.6,i*tau/176) for i in range(176)]
        loft([oval(0,0,z,r,r,44) for z,r in ((30,30.6),(31,32.8),(41,32.8),(42,32))],nickel)
        loft([[(q*k*cos(a),q*k*sin(a),z) for q,a in teeth] for z,k in ((41,.97),(42,1),(50,1),(51,.95))],nickel,False)
        for z in (34.4,38):
            turned(0,0,[(32.82,z),(33.1,z+.3),(33.1,z+.9),(32.82,z+1.2)],fitting,44)
        with local(0,0,0,-.035,'X'):
            # Handle: it swells for the palm and ends in a shelf for the thumb at the left.
            body = [(49,0,0,28,28),(54,0,0,29.6,29.6),(68,-.5,0,31,31.2),(80,-1.5,1,31,32),(94,-4,2,33,34),(110,-7,3,37,36),(126,-10,3,40,36),(140,-12,3,41,35),(149,-12.6,3.4,39.6,33.4),(153.6,-12.6,3.6,36,30),(155,-12.6,3.6,31,26)]
            fine = finer(body,3)
            loft([oval(x,y,z,a,b,52,.88) for z,x,y,a,b in fine],grip)
            for z in (66,): # Joint of the two mouldings.
                tube([(31.1*cos(t)-.4,31.3*sin(t),z) for t in [k*tau/52 for k in range(53)]],.55,shroud,5)
            ring = lambda z,x,y,a,b,t: Vector((x+a*abs(cos(t))**.88*(1 if cos(t) > 0 else -1),y+b*abs(sin(t))**.88*(1 if sin(t) > 0 else -1),z))
            skin = lambda z,t,k=1.0: next(ring(*[p+(q-p)*(z-m[0])/(o[0]-m[0]) for p,q in zip(m,o)],t)*1 for m,o in zip(fine,fine[1:]) if z <= o[0]+1e-6)
            tube([skin(z,-1.05-(z-66)*.004)*1.0 for z in range(67,150,6)],.5,shroud,5)
            neck = [(138,6,4,23,25),(154,4,6,22.4,24.4),(166,1,10,20.6,22.6),(178,-3,17,20.4,21),(190,-7,28,22,19),(202,-10,42,23,17)]
            loft([oval(x,y,z,a,b,44,.86) for z,x,y,a,b in finer(neck,3)],grip)
            tube([(4+23*cos(t),5.4+25.6*sin(t),155+3*cos(t)) for t in [k*tau/44 for k in range(45)]],1,grip,6)
            # Chips where the hand knocks it.
            for _ in range(60):
                z, t = dice.uniform(52,150), dice.uniform(-tau/2,0) if dice.random() < .8 else dice.uniform(0,tau/2)
                p = skin(z,t)
                out = Vector((cos(t),sin(t),0))
                with local(p.x+out.x*.25,p.y+out.y*.25,p.z,atan2(out.y,out.x)+tau/4), local(0,0,0,tau/4,'X'):
                    flake(0,0,0,dice.uniform(.25,1.2),steel)
            lip = [skin(150.4,t) for t in [tau/2+k*.09 for k in range(-8,22)]]
            worn(lip,20,steel,(.3,.8),(1.5,16))
            # Thumb switch on the shelf, and the button before it.
            with tilted(-35,-3,152,0,.10,-.20):
                loft([oval(0,0,h,r,r,30) for h,r in ((-6,13),(2,13),(3.4,12))],grip)
                loft([oval(0,0,h,r,r,30) for h,r in ((3,10),(12,10),(13,9))],caps)
                loft([oval(0,0,h,r,r,24) for h,r in ((12,6),(17,6))],rim)
                with local(0,0,0,.6):
                    ribbed(0,0,17,15,16,6,rim,5)
                    box(-9,0,27,2.6,13,10,rim,.6); box(9,0,27,2.6,13,10,rim,.6)
            with tilted(-19,-20,152.6,0,.24):
                turned(0,0,[(7,0),(6.8,2),(5.6,2.6),(5,1)],caps,24)
                loft([oval(0,0,h,r,r,24) for h,r in ((0,4.8),(4,4.8),(5.2,3.4))],nickel)
            # Ledge for the hand at the right: a cast paddle on its lug, and the box under it.
            with tilted(37,-6,112,-.28,1.05,.10):
                solid(rounded([(-7,-22),(10,-24),(19,-12),(19,14),(10,26),(-7,22)],7,4),-4,4,rim,1.6)
                chips(rounded([(-7,-22),(10,-24),(19,-12),(19,14),(10,26),(-7,22)],7,4),3.9,16,steel,(.4,1.1))
            box(30,0,120,16,22,26,grip,3)
            with local(35,-8,0,-.12):
                solid(pill(2,0,20,24,3,3),64,96,caps,1.4)
                solid(pill(2,0,14,17,2,2),95,97.4,rail,.6)
                with tilted(2,-12,78,0,tau/4):
                    small(5,-7,1.8,0); solid(pill(-1,6,11,7,1,2),0,.8,rail,.3)
            # Printed bars on the flank, and two screws.
            for i in range(9):
                p = skin(90+i*3.4,-.62)
                with local(p.x+.5,p.y-.7,p.z,-.62+tau/4), local(0,0,0,tau/4,'X'):
                    stroke(-4.6,0,3.4,.8,.2,1.1,engraving)
            for z,t in ((100,-1.5),(74,-1.9)):
                p = skin(z,t)
                with local(p.x,p.y-.3,p.z,t+tau/4), local(0,0,0,tau/4,'X'):
                    disk(0,0,.7,2.6,1,nickel,14); disk(0,0,.9,1.2,.4,shroud,6)
            # Trigger ahead of the neck.
            tr = finer([(192,42,4,4),(184,47,6,5),(172,45,6,5),(160,40,5,4),(152,36,3,3)],3)
            loft([[(a*cos(t)-6,y+b*sin(t),z) for t in [i*tau/16 for i in range(16)]] for z,y,a,b in tr[::-1]],red)
            with local(-13,28,219,.05), local(0,0,0,radians(47),'X'):
                grip_head()


# --- Pan of the seat and its cushions -----------------------------------------------------------------------------------------------------
W = 192
FLAPS = rounded([(-W,-168),(W,-168),(W,297),(90,297),(47,150),(-47,150),(-90,297),(-W,297)],15,4)
CENTRE = rounded([(-186,-76),(186,-76),(183,96),(78,168),(-78,168),(-183,96)],9,3)
in_centre = border(ccw(CENTRE))


def flap_top(x, y):
    thigh = 7*sin(min(1,max(0,(abs(x)-40)/152))*pi)*max(0,min(1,(y+20)/200))
    dent = 11*exp(-((abs(x)-84)/72)**2-((y-10)/120)**2)
    front = -9*max(0,(y-215)/82)**2 # Rolls over its front.
    return -806+thigh-dent+front+noise.noise(Vector((x*.011,y*.012,4)))*6+noise.noise(Vector((x*.034,y*.03,9)))*2.2


def pad_top(x, y):
    return flap_top(x,y)+10+noise.noise(Vector((x*.02,y*.024,17)))*3.4+1.6*sin(x*.052+y*.017)*max(0,1-abs(y-40)/120)


def rest(x, y):
    """Height of the cloth under a thing that lies on the seat."""
    d = in_centre(x,y)
    if d < 0:
        return flap_top(x,y)
    return flap_top(x,y)+(pad_top(x,y)-flap_top(x,y))*(1-(1-min(1,d/13))**2.4)


def over(x, y, w=44):
    """Height that clears the cloth across the whole width of a strap."""
    return max(rest(x+k*w,y) for k in (-.5,-.25,0,.25,.5))


def pan():
    for s in (-1,1):
        quad([(s*198,-170,-842),(s*198,300,-842),(s*198,300,FLOOR),(s*198,-170,FLOOR)],casting,(s,0,0))
    quad([(-198,300,-842),(198,300,-842),(198,300,FLOOR),(-198,300,FLOOR)],casting,(0,1,0))
    quad([(-198,-170,-842),(198,-170,-842),(198,300,-842),(-198,300,-842)],shroud,(0,0,1))
    box(0,298,-838,396,8,10,rail,1.5)
    for x in range(-180,181,24):
        with local(x,302,-843), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
            rivet(0,0,0,2.6,fitting if x%5 else rail)


def cushions():
    base = lambda x,y: -840
    quilt(FLAPS,flap_top,base,24,0,in_centre)
    cord(FLAPS,lambda x,y: -839,2.6,hem)
    # Flat tape sewn over the outer edges.
    for s in (-1,1):
        run = [(s*(W-9),y,flap_top(s*(W-9),y)-2.4) for y in (285,240,190,140,90,40,-10)]
        strap(run,19,hem,(1,0,-s*.42),thick=1.6,dashes=(-s*.7,),bend=.3)
        run = [(s*(W-.5),y,-820) for y in (283,200,100,0)]
        strap(run,30,hem,(0,0,1),up=(s,0,0),thick=1.6,dashes=(.8,),bend=.3)
        # Inner edge beside the notch.
        inner = [(s*87,286),(s*76,250),(s*62,205),(s*50,166)]
        stitches([(x+s*5,y) for x,y in inner],lambda x,y: flap_top(x,y)-2.2,6,3.4,hem)
    quilt(CENTRE,pad_top,lambda x,y: flap_top(x,y)+1,12,6.4)
    cord(CENTRE,lambda x,y: flap_top(x,y)+2,2.2,hem)
    line = inset(ccw(CENTRE),6.4)
    lift = lambda x,y: rest(x,y)-.7
    stitches(line+line[:1],lift,5.4,3.5)
    # Bar tacks of the tapes under the pad.
    for s in (-1,1):
        for x in (s*160,s*62):
            for i in range(2):
                stitches([(x-13,-34+i*11),(x+13,-34+i*11)],lambda u,v: rest(u,v)+.5,3.2,2.4,None,1)
            stitches([(x-13,-34),(x+13,-23)],lambda u,v: rest(u,v)+.5,3.2,2.4,None,1)
            stitches([(x-13,-23),(x+13,-34)],lambda u,v: rest(u,v)+.5,3.2,2.4,None,1)
    # Khaki tape that ties the pads to the pan, on both sides.
    for s in (-1,1):
        run = [(s*197,-8,-838),(s*195,-7,-826),(s*189,-6,-814),(s*178,-5,-809)]
        strap(run,36,khaki,(0,1,0),dashes=(-.72,.72))


def firing_handle():
    """Striped loop on its black housing in the notch between the thighs."""
    y0 = 222
    solid(pill(0,205,92,126,8,4),-842,-822,casting,2)
    solid(pill(0,y0-4,72,54,7,4),-824,-800,caps,2.4)
    chips(pill(0,y0-4,68,50,7,4),-800,26,steel,(.3,1))
    for u in (-28,28):
        for v in (-20,18):
            small(u,y0-4+v,2.8,-800)
    # Loop of rope with a slanting band: rows of points run round it as a screw thread.
    path = arc([(-12,y0,-806),(-14,y0+3,-790),(-27,y0+11,-768),(-41,y0+18,-744),(-38,y0+25,-721),(-20,y0+29,-708),(0,y0+30,-704),(20,y0+29,-708),(38,y0+25,-721),(41,y0+18,-744),(27,y0+11,-768),(14,y0+3,-790),(12,y0,-806)],8)
    lengths = [0]
    for a,b in zip(path,path[1:]):
        lengths.append(lengths[-1]+(b-a).length)
    def at(s):
        s = max(0,min(lengths[-1]-1e-4,s))
        i = next(k for k in range(len(path)-1) if lengths[k+1] >= s)
        t = (s-lengths[i])/(lengths[i+1]-lengths[i])
        return path[i].lerp(path[i+1],t)
    n, m, pitch, r = 16, 3, 17.0, 6.2
    h = pitch/(2*m)
    count = int(lengths[-1]/h)
    first = len(vertices)
    for i in range(-2*m,count+1):
        for k in range(n):
            s = i*h+k/n*pitch
            p, d = at(s), (at(s+1)-at(s-1)).normalized()
            u = Vector((0,1,-.25)); u = (u-d*u.dot(d)).normalized(); v = d.cross(u)
            vertices.append(p+(u*cos(k*tau/n)+v*sin(k*tau/n))*r)
    ring_ = lambda i,k: first+(i+2*m)*n+k if k < n else first+(i+4*m)*n
    for i in range(-2*m,count-2*m):
        for k in range(n):
            face((ring_(i,k),ring_(i,k+1),ring_(i+1,k+1),ring_(i+1,k)),(safety,rubber)[(i//m)%2],True)
    for s in (-1,1):
        loft([oval(s*12,y0,z,q,q,24) for z,q in ((-802,11),(-796,11),(-795,9.6),(-788,9.4),(-786,7.4))],fitting)
    # Safety pin through the lugs, with its red tag.
    rod((-44,y0-1,-779),(36,y0-1,-779),2.6,steel,14)
    for x,q in ((-44,4.4),(-35,5.4),(35,5.4)):
        rod((x-3,y0-1,-779),(x+3,y0-1,-779),q,nickel,16)
    for s in (-1,1):
        solid(pill(s*25,y0-1,5,16,2,2),-802,-772,casting,1)
    with tilted(50,y0+14,-778,-.42,.7):
        solid(pill(0,0,20,34,2.4,2),-.8,.8,red,.4)
        for i,word in enumerate(('REMOVE','BEFORE','FLIGHT')):
            say(0,7-i*7,word,2.5,.95,ink)
    tube(arc([(34,y0-1,-779),(43,y0+2,-774),(49,y0+5,-779)],4),.9,steel,6)


def release_box():
    """Black quick-release box on the pad, with its words around the button."""
    x0, y0 = 0, 30
    z = rest(x0,y0)+1
    with tilted(x0,y0,z,0,.05):
        # Side guards, the clamp toward the handle and the tab at the back.
        for s in (-1,1):
            run = [(s*(46.5+1.6*k*.3)*cos(t),47.5*sin(t),9) for k,t in enumerate([-.75+j*.17 for j in range(10)])]
            for h in (5,10,14):
                tube([(x,y,h) for x,y,_ in run],3,caps,8)
        shape = [(47*cos(i*tau/56),47*sin(i*tau/56)) for i in range(56)]
        loft([[(u*k,v*k,h) for u,v in shape] for h,k in ((0,.88),(3,.93),(14,.93),(17,.91),(18.4,.88))],caps)
        turned(0,0,[(41.6,18.2),(41.4,19.4),(40.4,19.6),(39.6,18.6)],rim,56)
        solid(rounded([(-24,34),(24,34),(20,62),(17,74),(-17,74),(-20,62)],7,4),2,15,caps,2)
        solid(pill(0,60,32,10,2,2),14,17.4,rail,1)
        say(0,60,'P/N 41907',2.4,17.6,engraving)
        chips(rounded([(-22,36),(22,36),(18,62),(15,72),(-15,72),(-18,62)],7,4),15,18,steel,(.3,.9))
        solid(rounded([(-16,-40),(16,-40),(11,-58),(-11,-58)],5,4),2,13,caps,2)
        hexbolt(0,-50,3.8,12.6)
        # Button.
        turned(0,0,[(14.6,18.3),(14.4,20.6),(13,21.6),(11,21.2),(10,19)],rim,40)
        loft([oval(0,0,h,q,q,36) for h,q in ((17,9.4),(20.4,9.4),(21.4,8.4))],nickel)
        disk(0,0,21.6,3.4,.4,brass,20); disk(0,0,21.9,1.9,.4,shroud,14)
        for word,r,middle,step,way in (('PUSH BUTTON',27.6,tau/4,.195,-1),('TURN TO RELEASE',33,-tau/4,.170,1)):
            for i,c in enumerate(word):
                a = middle+way*(i-(len(word)-1)/2)*step
                if c != ' ':
                    with local(r*cos(a),r*sin(a),0,a-tau/4*(1 if way < 0 else -1)):
                        text(0,-3.4,18.7,c,6.6,ink)
        say(0,-21.4,'AND',5.4,18.7,ink)
        ring = [(43.2*cos(t),43.2*sin(t),17.3) for t in [k*tau/60 for k in range(61)]]
        worn(ring,30,steel,(.25,.6),(2,18))
        for _ in range(26):
            a, r = dice.uniform(0,tau), dice.uniform(15,40)
            t, l = dice.uniform(0,tau), dice.uniform(2,9)
            u, v = r*cos(a), r*sin(a)
            if hypot(u+l*cos(t),v+l*sin(t)) < 39:
                stroke(u,v,u+l*cos(t),v+l*sin(t),18.45,dice.uniform(.1,.25),rim)


def seat_straps():
    """What lies on the pad: two khaki straps with sewn ends, a dark strip, and the two brown lines
    that lead from the handle to the release box."""
    run = [(0,y,over(0,y,27)+2.4) for y in (164,140,115,90,72)]
    strap(run,27,black_cloth,(1,0,0),thick=2,dashes=(-.8,.8),dash=rim)
    for s in (-1,1):
        x = lambda y: s*(34+(158-y)*.20)
        run = [(s*31,176,rest(s*31,166)-10),(s*32,172,rest(s*32,166)+2)]+[(x(y),y,over(x(y),y)+3+(4*sin((150-y)/20) if y > 60 else 0)) for y in (156,126,90,50,10,-24)]
        run += [(x(-56),-56,over(x(-56),-56)+4),(x(-66),-67,over(x(-60),-60)+11),(x(-60),-58,over(x(-60),-58)+17),(x(-20)-s*2,-20,over(x(-20),-20)+9),(x(0)-s*2,2,over(x(0),0)+7)]
        rows = strap(run,44,khaki,[(1,-s*.2*min(1,i/4),0) for i in range(len(run))],n=7,dashes=(-.86,0,.86),dash=hem)
        for i in (-3,-9,-15):
            bar_tack(rows,i,44,2.6,9)
        # Brown lines, folded over at the handle.
        run = [(s*64,196,-828),(s*56,206,-800),(s*42,196,rest(s*42,166)+12),(s*31,166,rest(s*31,160)+13),(s*23,134,rest(s*23,134)+11),(s*20,108,rest(s*20,108)+9),(s*13,94,rest(s*13,94)+13)]
        strap(run,15,brown,(1,0,0),thick=3.4,dashes=(-.62,.62))
        for i in range(2):
            rod((s*13-8,95-i*4,rest(13,94)+13),(s*13+8,95-i*4,rest(13,94)+13),2.6,rim,12)


def lap_straps():
    """Folded blue-green belts that stand beside the cushion, held by a clasp, with their leather tabs."""
    for s in (-1,1):
        x = 216
        # Each fold rises to its own crown and comes back down to the clasp; they fan out.
        for k,(crown,high,back_,fan) in enumerate(((136,-650,64,.10),(112,-664,48,-.20),(84,-684,30,-.48))):
            d = k*4.5
            run = [(s*(x-8),-104,-812+d),(s*(x-6),-62,-790+d),(s*(x-4),-20,-757+d),(s*(x+k*2),crown*.45,(high-757)/2-14),(s*(x+5+k*2),crown-12,high),(s*(x+5+k*2),crown+4,high-14),
                   (s*(x+4+k*2),crown-14,high-36),(s*(x+2),back_-10,-724-d*.4),(s*(x-2),-14,-765-d*.6),(s*(x-5),-58,-801-d*.2)]
            rows = strap(run,42-k*2,belt,[(1,s*fan*min(1,max(0,1.4-abs(i-5)*.35)),0) for i in range(len(run))],up=(0,-1,1),n=5,dashes=(-.84,.84))
        # Clasp: steel frame and a dark keeper round the folds.
        with tilted(s*(x-2),-18,-752,0,.66):
            hoop_solid(pill(0,0,60,34,8,4),pill(0,0,46,20,4,4),6,fitting,1.8)
            chips(pill(0,0,60,34,8,4),2.6,12)
        with tilted(s*(x-2),6,-732,0,.66):
            solid(pill(0,0,48,24,3,3),-17,9,black_cloth,2)
            stitches([(-20,-8),(20,-8)],lambda u,v: 9.1,4,2.6,rim)
            stitches([(-20,8),(20,8)],lambda u,v: 9.1,4,2.6,rim)
        # Free end with its stitched leather tab.
        free = [(s*(x-3),-10,-744),(s*(x+2),34,-706),(s*(x+9),66,-672),(s*(x+19),88,-642)]
        ways = [(1,0,0),(1,-s*.1,.05*s),(1,-s*.35,.1*s),(1,-s*.5,.15*s)]
        strap(free,32,belt,ways,up=(0,-1,1),dashes=(-.8,.8),n=5)
        run = [(s*(x+13),77,-653),(s*(x+21),94,-636),(s*(x+30),111,-624),(s*(x+38),127,-620)]
        strap(run,25,leather,[(1,-s*.45,.12*s)]*4,up=(0,-1,1),thick=4,dashes=(-.74,.74),n=4,bend=1.2)
        # Inspection label sewn on it.
        lie = arc([Vector(p)+Vector((0,-1.8,1.8)) for p in free],5)[4:10]
        strap(lie[::1],25,white,(1,-s*.1,.05*s),up=(0,-1,1),thick=1,dashes=(-.88,.88),dash=rim,bend=.4,n=2)
        # Adjuster with its roller, where the belt leaves the pan.
        with tilted(s*(x-8),-78,-786,0,.6):
            hoop_solid(pill(0,0,56,44,7,4),pill(0,4,42,24,4,4),7,fitting,1.8)
            rod((-24,-2,2),(24,-2,2),5,steel,18)
            for u in (-20,-10,0,10,20):
                rod((u-1,-2,2),(u+1,-2,2),5.7,fitting,14)
            chips(pill(0,0,56,44,7,4),3,14)


# --- Beside the seat -----------------------------------------------------------------------------------------------------------------------------
def bow_(s, low, high, bow=9, x=226):
    """Line of a handle that bends over from the front to the pilot."""
    a, b = Vector((s*x,*low)), Vector((s*x,*high))
    n = Vector((0,-(b-a).z,(b-a).y)).normalized()
    pts = []
    for i in range(13):
        k = i/12
        pts.append(a.lerp(b,k)+n*(bow*sin(k*pi)))
    return pts


def handle(pts, w, thick, bands):
    """Bent bar of broad section in coloured lengths: (from, to, coat)."""
    for lo,hi,coat in bands:
        rows = []
        for j in range(9):
            k = (lo+(hi-lo)*j/8)*(len(pts)-1)
            i = min(len(pts)-2,int(k))
            p, d = pts[i].lerp(pts[i+1],k-i), (pts[i+1]-pts[i]).normalized()
            n = Vector((0,-d.z,d.y))
            rows.append([p+Vector((u*w/2,0,0))+n*v for u,v in ((-1,-1.6),(-.93,0),(.93,0),(1,-1.6),(1,-thick),(-1,-thick))])
        loft(rows,coat,False)


def slants(pts, places, w, wide=5):
    """Black bars that cross a bent handle on a slant."""
    for k in places:
        with on_handle(pts,k,.1):
            a = w/2-1
            solid([(-a,-a*.62-wide/2),(a,a*.62-wide/2),(a,a*.62+wide/2),(-a,-a*.62+wide/2)],-1,.5,rubber,.05)


def on_handle(pts, k, lift=.3):
    """Frame on the outer side of a bent bar, its second axis along it."""
    i = min(len(pts)-2,int(k*(len(pts)-1)))
    f = k*(len(pts)-1)-i
    p, d = pts[i].lerp(pts[i+1],f), (pts[i+1]-pts[i]).normalized()
    p = p+Vector((0,-d.z,d.y))*lift
    return tilted(p.x,p.y,p.z,0,atan2(d.z,d.y))


def side_frames():
    top = [(-172,-752),(150,-748),(196,-738),(238,-706),(276,-640),(302,-612),(330,-606),(352,-626),(356,-690),(344,-820),(330,FLOOR+4),(-172,FLOOR+4)]
    for s in (-1,1):
        outline = rounded(top,14,3)
        prism(outline,s*204,6,casting,1.4)
        # Folded rim, rubbed bright, with the bolts and lightening pockets of the frame.
        edge = [Vector((s*204,y,z)) for y,z in outline if z > -800]
        edge = sorted(edge,key=lambda p: (p.y+(p.z+750)*-.2 if p.y > 330 else p.y))
        run = [p for p in edge if p.y < 353]
        tube(run,3.4,rail,8)
        worn([p+Vector((-s*1.4,0,2.9)) for p in run],54,steel,(.3,.8),(2,34))
        for y,z in ((-140,-772),(-60,-772),(40,-768),(130,-766),(216,-744),(262,-692),(300,-640),(334,-650),(330,-720),(318,-780)):
            with local(s*201,y,z), local(0,0,0,-s*tau/4,'Y'):
                hexbolt(0,0,3.6,0)
            with local(s*207,y,z), local(0,0,0,s*tau/4,'Y'):
                rivet(0,0,0,3.6,fitting,2)
        # Channel between the seat and the console: dark, with rods, a hose and lines.
        lo, hi = sorted((s*207,s*244))
        quad([(lo,BACK,-812),(hi,BACK,-812),(hi,348,-812),(lo,348,-812)],shroud,(0,0,1))
        quad([(lo,348,-812),(hi,348,-812),(hi,348,FLOOR),(lo,348,FLOOR)],casting,(0,1,0))
        box((lo+hi)/2,-20,-786,hi-lo-4,660,14,rail,2)
        for i in range(12):
            small((lo+hi)/2-s*12,-320+i*54,2.6,-786); small((lo+hi)/2+s*12,-300+i*54,2.6,-786)
        rod((s*234,-300,-774),(s*234,330,-764),5,fitting,14)
        tube(arc([(s*217,-300,-778),(s*216,-160,-776),(s*220,0,-778),(s*217,160,-774),(s*218,300,-770)],5),4,rubber,9)
        for y in (-250,-150,170,318):
            box(s*232,y,-762,17,14,20,casting,2); small(s*232,y,2.6,-762)
        for y in (188,296):
            rod((s*207,y,-742),(s*229,y,-742),5,steel,14); rod((s*222,y,-742),(s*227,y,-742),9,fitting,6)
    # Left: supply handle with its words.
    pts = bow_(-1,(250,-694),(340,-602),10)
    handle(pts,31,5,((0,1,safety),))
    slants(pts,(.26,.335,.41,.485,.80,.875,.95),31)
    with on_handle(pts,.64,.5), local(0,0,0,-tau/4):
        say(0,0,'OXY',7.6,.1,rubber)
    with on_handle(pts,.13,.5):
        say(0,0,'OFF',7.8,.1,rubber)
        frame_box(0,0,25,12)
    for k in (.02,.98):
        with on_handle(pts,k):
            stroke(-14,0,12,0,.4,.6,steel)
    for u in (-1,1):
        worn([p+Vector((u*14.8,0,-.4)) for p in pts],12,steel,(.3,.7),(1.5,10))
    solid(pill(-226,342,34,22,5,3),-618,-600,nickel,3)
    # Bright latch under it, with its black knob.
    with tilted(-224,232,-712,0,.5):
        hoop_solid(pill(0,0,28,54,5,3),pill(2,0,16,38,3,3),12,nickel,1.6)
        for v in (-14,0,14):
            rod((-10,v,2),(12,v,2),2.6,steel,12)
        chips(pill(0,0,28,54,5,3),5.8,12,rim)
    tube(arc([(-216,226,-716),(-204,222,-704),(-192,216,-706)],4),8,rubber,14)
    loft([[(x,216+13*cos(t),-706+13*sin(t)*k) for t in [i*tau/20 for i in range(20)]] for x,k in ((-196,.8),(-190,1),(-180,1),(-176,.8))],rubber)
    # Right: arming lever with its white and yellow labels.
    pts = bow_(1,(262,-688),(346,-600))
    handle(pts,31,8,((0,.25,safety),(.25,.93,white),(.93,1,fitting)))
    with on_handle(pts,.60,.4):
        solid(pill(0,0,23,56,2,2),0,.5,light_,.1)
        with local(0,0,0,-tau/4):
            say(0,0,'SAFE',10.6,.7,rubber)
    with on_handle(pts,.125,.4):
        say(0,0,'EGRESS',5.2,.2,rubber)
    worn([p+Vector((-14.6,0,-.4)) for p in pts],10,rim,(.3,.6),(1.5,8))
    prism(rounded([(214,-752),(250,-748),(262,-716),(244,-698),(224,-704),(210,-728)],8,3),215,7,hem,1.2)
    tube(arc([(212,250,-716),(222,262,-708),(227,276,-690)],5),6,casting,12)
    with local(232,222,-728):
        hexbolt(0,0,6,0); disk(0,0,7,3.4,3,brass,14)
    # Boxes in the channels: seat height at the left, harness lock at the right.
    for s in (-1,1):
        solid(pill(s*225.6,172,35,62,3,3),-790,-722,rail,2)
        chips(pill(s*225.6,172,33,60,3,3),-722,12)
    with local(-225.6,172,-722):
        solid(pill(0,12,26,26,2,2),0,2,caps,.6)
        ribbed(1,12,18,17,1,9,rubber,5)
        say(2,-7,'UP',4,.2,ink); say(2,-25,'DOWN',3.4,.2,ink)
        stroke(2,-20,2,-12.6,.3,1.2,ink)
        for v,k in ((-20.6,1),(-12,-1)):
            stroke(2,v,-.6,v+k*2.6,.3,1,ink); stroke(2,v,4.6,v+k*2.6,.3,1,ink)
    with local(225.6,172,-722):
        holed(pill(0,0,28,54,3,3),[pill(-3,0,11,40,2,3)],rail,2.4,2.4,shroud)
        solid(pill(-3,8,10,14,1.6,2),0,11,caps,1.4); small(-3,8,2.8,11)
        for i in range(4):
            stroke(3.4,-16+i*10,6.2,-16+i*10,2.5,.7,ink)
        with local(10.4,0,0,-tau/4):
            say(0,0,'LOCK',2.9,2.5,ink)
    # Ribbed hose at the left hip, with yellow bands, and its connector.
    for k in range(2):
        run = [(-232+k*3,-322,-640-k*30),(-228+k*4,-240,-628-k*30),(-222+k*3,-170,-664-k*22),(-214,-128,-724-k*12),(-212,-100,-774)]
        corrugated(run,13.4-k*1.6,rubber,7,6.6)
        p, q = Vector(run[1]), Vector(run[2])
        for t in (.2,.42):
            a = arc(run,7)[8+int(t*10)]; b = arc(run,7)[9+int(t*10)]
            tube([a,b],15-k*1.6,safety,18)


def frame_box(x, y, w, h):
    for a,b,c,d in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        stroke(x+a*w/2,y+b*h/2,x+c*w/2,y+d*h/2,.2,1,rubber)


def cords():
    """Orange loops at the edges of the pads, and the lines that hold the legs."""
    for s,y,h in ((-1,272,1),(-1,46,.7),(1,262,.8),(1,70,.8)):
        x = s*(W+4)
        # Knot and two loose loops of thin cord.
        for k,(out,up,way) in enumerate(((7,34,-1),(4,24,.4),(9,18,1.4))):
            run = [(x-s*7,y+way*3,-812),(x+s*(out-2),y+way*9,-806+up*.5),(x+s*out,y+way*13,-806+up*h),(x+s*(out-5),y+way*13+9,-803+up*h),(x-s*1,y+way*10+10,-808+up*.5),(x-s*7,y+way*3+4,-812)]
            tube(arc(run,4),1.9,orange,7)
        for k in range(3):
            tube(arc([(x-s*5,y+k*3.4-4,-807),(x+s*3,y+k*3.4-7,-800),(x+s*4,y+k*3.4+1,-794),(x-s*4,y+k*3.4+3,-798)],4),2.4,orange,7)
    for s in (-1,1):
        run = [(s*136,290,-852),(s*138,322,-880),(s*146,372,-960),(s*150,420,-1050),(s*142,470,FLOOR+9),(s*160,560,FLOOR+7)]
        strap(run,22,black_cloth,(1,0,0),up=(0,1,1),thick=2.2,dashes=(-.7,.7),dash=rim)
        with local(s*161,572,FLOOR+9,.2):
            hoop_solid(pill(0,0,38,26,6,4),pill(0,0,26,14,3,4),5,fitting,1.4)
        run = [(s*112,300,-858),(s*116,344,-930),(s*122,392,-1030),(s*128,430,FLOOR+9)]
        tube(arc(run,6),3,khaki,9)
        box(s*129,434,FLOOR+17,20,22,17,rail,2); hexbolt(s*129,434,3.6,FLOOR+17)


# --- Back, head box and rails -----------------------------------------------------------------------------------------------------------------------------
TIP = atan2(.24,1)


def lean(z):
    """Depth of the back at a height."""
    return -204-(z+600)*.24


@contextmanager
def on_back(x, z, d=0):
    """Frame on the seat's back, seen by who looks aft: its first axis points left."""
    with local(x,lean(z)+d,z,tau/2), local(0,0,0,tau/4-TIP,'X'):
        yield


def slab_(x, z, w, h, front, depth, coat, r=6, edge=1.6):
    """Upright pressing that follows the lean of the seat."""
    with on_back(x,z,front):
        solid(pill(0,0,w,h,r,3),-depth,0,coat,edge)


def back_cushion(x, z, w, h, thick, r=20, tucks=(), cut=0):
    with on_back(x,z):
        a, b = w/2, h/2
        shape = [(-a,-b),(a,-b),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut)] if cut else [(-a,-b),(a,-b),(a,b),(-a,b)]
        outline = ccw(rounded(shape,r,4))
        def top(u, v):
            tuck = sum(exp(-((v-t)/5)**2) for t in tucks)
            hollow = 6*exp(-(u/70)**2)
            return thick-hollow-5*tuck+noise.noise(Vector((u*.013,v*.012,z*.01)))*6+1.8*sin(v*.06+u*.02)*min(1,abs(u)/a*1.3)
        quilt(outline,top,lambda u,v: 1,22,7)
        cord(outline,lambda u,v: 2.4,2.4,hem)
        near = border(outline)
        line = inset(outline,7)
        stitches(line+line[:1],lambda u,v: 1+(top(u,v)-1)*(1-(1-7/22)**2.4)-.8,6,3.8)
        for t in tucks:
            stitches([(-a+14,t),(a-14,t)],lambda u,v: top(u,v)+.5,6,3.8)


def seat_back():
    slab_(0,-420,372,760,-4,46,casting,14)
    back_cushion(0,-566,356,424,34,22,(-70,),40)
    # Two tubes of the catapult carry the seat; they show beside the cushion.
    for s in (-1,1):
        a, b = Vector((s*201,lean(-800)-40,-800)), Vector((s*201,lean(60)-40,60))
        rod(a,b,21,casting,24)
        for z in (-700,-560,-420,-280,-150,-20):
            p = a.lerp(b,(z+800)/860); d = (b-a).normalized()
            rod(p-d*9,p+d*9,23.6,rail,24); rod(p+d*9,p+d*11,22.4,steel,24)
        rod(b,b+(b-a).normalized()*10,17,fitting,28)
        rub(a+Vector((0,21,0)),b+Vector((0,21,0)),46,rim,(.3,.8),(4,30))
        slab_(s*178,-440,16,620,8,26,rail,3)
        for z in range(-700,-160,60):
            with on_back(s*178,z,8):
                fast(0,0,3.6,-.2)
        tube(arc([(s*182,lean(-720)+13,-720),(s*181,lean(-560)+15,-560),(s*183,lean(-380)+13,-380),(s*176,lean(-250)+16,-250)],6),3.6,fitting,10)
        tube(arc([(s*174,lean(-720)+12,-720),(s*173,lean(-540)+14,-540),(s*175,lean(-360)+12,-360),(s*164,lean(-240)+14,-240)],6),3,rubber,8)
    # Lumbar pad and the board between the cushion and the head box.
    slab_(0,-292,330,96,14,30,casting,8)
    for x in (-140,-92,92,140):
        for z in (-326,-258):
            with on_back(x,z,14):
                fast(0,0,4,-.2)
    with on_back(0,-300,14):
        solid(pill(0,0,118,40,3,3),0,1.6,caps,.4)
        say(0,11,'PARACHUTE AND DROGUE',3.6,1.8,safety); say(0,1.6,'CHECK PINS ARE STOWED',3,1.8,ink); say(0,-6.6,'BEFORE FLIGHT',3,1.8,ink)
        frame_y(0,2,112,34)
        for u in (-55,55):
            rivet(u,-15,1.6,1.7,steel)


def frame_y(x, y, w, h):
    for a,b,c,d in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        stroke(x+a*w/2,y+b*h/2,x+c*w/2,y+d*h/2,1.75,.5,safety)


def head_box():
    # Container of the parachute, its shoulders cut back, a soft cover laced in front of it.
    with on_back(0,-60,6):
        shell_ = rounded([(-168,-176),(168,-176),(168,60),(128,132),(-128,132),(-168,60)],14,4)
        solid(shell_,-120,0,casting,4)
        chips(inset(ccw(shell_),3),0,50,steel,(.4,1.3),(2,14))
        solid(rounded([(-150,-168),(150,-168),(150,-60),(-150,-60)],10,4),0,5,rail,1.6)
        for u in (-138,-70,0,70,138):
            for v in (-160,-68):
                fast(u,v,3.8,4.8)
        # Slots where the shoulder straps come out.
        for s in (-1,1):
            holed(pill(s*58,-112,72,34,6,4),[pill(s*58,-112,54,16,5,4)],fitting,8,4)
            solid(pill(s*58,-112,56,18,5,4),4.6,5.4,shroud,.2)
            for u in (-31,31):
                rivet(s*58+u,-112,8,2.2,steel)
            chips(pill(s*58,-112,72,34,6,4),8,10,rim)
        # Cloth cover laced over the container, held by press studs.
        solid(rounded([(-146,-52),(146,-52),(146,-8),(118,6),(-118,6),(-146,-8)],8,3),0,4,black_cloth,1.6)
        run = [(-140,-46),(140,-46),(140,-11),(116,0),(-116,0),(-140,-11),(-140,-46)]
        stitches(run,lambda u,v: 4.2,5.6,3.4,rim)
        for i in range(9):
            u = -124+i*31
            turned(u,-29,[(6,4),(5.6,5.6),(4,6.4),(2.4,5.4)],fitting,16); cap(u,-29,5.4,2.6,rim,10)
        tube(arc([(-124+i*15.5,-29+(9 if i%2 else -9),6.4) for i in range(17)],3),1.3,khaki,6)
        with local(0,-114,5):
            solid(pill(0,0,34,44,3,3),0,1.4,caps,.4)
            say(0,12,'LIFT',3,1.6,ink); say(0,4,'HERE',3,1.6,ink); disk(0,-10,2.2,6,1.4,fitting,20); disk(0,-10,2.6,3,1,shroud,14)
    # Head pads: two cushions that hold the helmet, with a tuck between.
    for s in (-1,1):
        with on_back(s*60,8,8), local(0,0,0,s*.16,'Y'):
            outline = ccw(pill(0,0,112,116,16,5))
            off = border(outline)
            first = len(vertices)
            n, m = 20, 22
            for j in range(m+1):
                for i in range(n+1):
                    u, v = i/n*2-1, j/m*2-1
                    k = (max(0,1-abs(u)**7)*max(0,1-abs(v)**7))**.42
                    fold = 3*exp(-((v-.36)/.05)**2)+3*exp(-((v+.36)/.05)**2)
                    vertices.append(frame_() @ Vector((u*56,v*58,1+k*(30-fold+noise.noise(Vector((u*3,v*3,s*5)))*3+noise.noise(Vector((u*9,v*9,s)))*.8))))
            for j in range(m):
                for i in range(n):
                    a = first+j*(n+1)+i
                    face((a,a+1,a+n+2,a+n+1),pad,True)
            tube([(u,v,2.4) for u,v in outline+outline[:1]],2.2,black_cloth,8)
            for t in (-.36,.36):
                stitches([(-46,t*58),(46,t*58)],lambda u,v: 28.4,5,3,rim)
    # Side plates with pockets, the folded pitot arms, and the canisters below.
    for s in (-1,1):
        outline = [(-300,-236),(-214,-236),(-222,-120),(-262,-20),(-290,40),(-330,72),(-392,72),(-380,-236)]
        prism(rounded(outline,12,4),s*174,8,casting,1.4)
        for y,z,r in ((-262,-190,15),(-270,-140,15),(-282,-90,15),(-300,-36,15),(-322,20,14)):
            for way in (-1,1):
                with local(s*174+way*4,y,z), local(0,0,0,way*tau/4,'Y'):
                    turned(0,0,[(r+3,0),(r+2.4,1.7),(r,.2)],casting,20); cap(0,0,.3,r+.2,shroud,20)
        run = [Vector((s*174,y,z)) for y,z in rounded(outline,12,4)]
        k = next(i for i,p in enumerate(run) if p.y > -240 and p.z < -150)
        front = [p for p in run[k:]+run[:k] if p.y > -335 and p.z > -230]
        for u in (-3.2,3.2):
            worn([p+Vector((u,.4,0)) for p in front],26,steel,(.4,.9),(2,40))
        tube(arc([(s*178,-338,20),(s*206,-330,30),(s*219,-306,38),(s*222,-276,40)],6),8.4,rail,16)
        p = Vector((s*222,-276,40))
        rod(p,p+Vector((0,60,4)),10,rail,24,8.6); rod(p+Vector((0,60,4)),p+Vector((0,92,6)),6.4,fitting,20,4)
        rod(p+Vector((0,91.6,6)),p+Vector((0,92.4,6)),2.4,shroud,12)
        for q in (6,46):
            rod(p+Vector((0,q,.4)),p+Vector((0,q+5,.8)),11,fitting,24)
        with on_back(s*209,-190,16):
            solid(pill(0,0,46,122,8,4),-40,0,rail,2.4)
            solid(pill(0,0,34,104,5,3),0,1.6,caps,.6)
            solid(pill(0,28,26,30,2,2),1.4,2.2,white,.2)
            for v,word in ((37,'DROGUE'),(29,'UNIT'),(21,'LOT 07')):
                say(0,v,word,2.7,2.4,plate)
            for i in range(5):
                solid(pill(0,-8-i*8,24,3.4,1.4,2),1.4,3.2,casting,.6)
            for v in (-47,47):
                fast(0,v,3.2,1.5)
    # Top of the box: canopy breakers and a grab handle.
    for s in (-1,1):
        with local(s*112,lean(66)-44,66):
            loft([[(u*k,v*k,h) for u,v in pill(0,0,34,46,6,3)] for h,k in ((0,1),(20,.9),(46,.4),(50,.2))],rail,False)
    tube(bent([(-52,lean(70)-30,66),(-52,lean(70)-30,92),(52,lean(70)-30,92),(52,lean(70)-30,66)],12,5),6,safety,14)


def shoulder_straps():
    for s in (-1,1):
        D = lambda z: lean(z)
        run = [(s*58,D(-172)+4,-168),(s*59,D(-184)+20,-180),(s*62,D(-230)+24,-232),(s*68,D(-300)+26,-300),(s*76,D(-370)+38,-370),(s*84,D(-440)+48,-440),(s*85,D(-456)+50,-456)]
        rows = strap(run,46,khaki,(1,0,0),up=(0,1,0),dashes=(-.84,0,.84),dash=hem,n=7)
        bar_tack(rows,20,46); bar_tack(rows,23,46)
        # White fitting with its three holes, and the roller buckle below.
        with on_back(s*86,-468,50):
            holed(rounded([(-31,-20),(31,-20),(26,22),(-26,22)],9,4),[pill(u,-1,12,16,5.6,4) for u in (-16,0,16)],white,5,7,black_cloth)
            solid(rounded([(-29,-19),(29,-19),(24,21),(-24,21)],9,4),-4,-1.8,black_cloth,.4)
            tube([(u,v,4.6) for u,v in rounded([(-31,-20),(31,-20),(26,22),(-26,22)],9,4)+[(-31+9,-20)]],1.1,white,6)
        with on_back(s*89,-510,50):
            hoop_solid(pill(0,0,64,44,8,4),pill(0,-2,48,24,4,4),7,fitting,1.8)
            rod((-26,2,3),(26,2,3),6,steel,20); chips(pill(0,0,64,44,8,4),3.2,14)
        run = [(s*89,D(-520)+50,-516),(s*93,D(-590)+44,-590),(s*99,D(-670)+42,-668),(s*104,D(-730)+56,-734),(s*108,-94,-776),(s*110,-58,over(s*110,-58)+5),(s*112,-26,over(s*112,-26)+4)]
        rows = strap(run,44,khaki,(1,0,0),up=(0,1,0),dashes=(-.84,0,.84),dash=hem,n=7)
        bar_tack(rows,-4,44); bar_tack(rows,-8,44)
        # Dark sleeve round the strap where it crosses the chest.
        with on_back(s*95,-616,47):
            solid(pill(0,0,56,52,6,4),-9,7,black_cloth,2.4)
            stitches([(-24,-20),(24,-20),(24,20),(-24,20),(-24,-20)],lambda u,v: 7.1,5,3,rim)
        with on_back(s*110,-690,48):
            solid(pill(0,0,26,16,3,3),4,7,leather,1)
    # Pale cord across the back, tied to both fittings.
    tube(arc([(-84,lean(-474)+58,-476),(-50,lean(-500)+52,-506),(0,lean(-512)+50,-518),(48,lean(-502)+52,-508),(84,lean(-474)+58,-476)],8),4,white,10)


def bulkhead():
    """What closes the cockpit behind the seat, between the shelves of the side consoles."""
    a = SIDE+3
    quad([(-a,BACK,FLOOR),(a,BACK,FLOOR),(a,BACK,-310),(-a,BACK,-310)],wall,(0,1,0))
    quad([(-a,BACK-8,FLOOR),(a,BACK-8,FLOOR),(a,BACK-8,-310),(-a,BACK-8,-310)],wall,(0,-1,0))
    quad([(-a,BACK,-310),(a,BACK,-310),(a,BACK-8,-310),(-a,BACK-8,-310)],wall,(0,0,1))
    for s in (-1,1):
        # Rails up which the seat runs, a stiffener, rivets, and the lines that climb to the head box.
        prism([(BACK,-900),(BACK+150,-900),(BACK+128,60),(BACK+60,84),(BACK,-240)],s*110,26,rail,2)
        box(s*226,BACK+5,-316,14,10,600,wall,1.5)
        for i in range(18):
            for u in (-12,12):
                with local(s*226+u,BACK,-330-i*32), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
                    rivet(0,0,0,2.6,fitting if i%5 == 2 else rail)
        for k in range(3):
            x = s*(236-k*10)
            tube(arc([(x,-520+k*8,-800),(x-s*5,-500,-660),(x+s*3,-506,-520),(x-s*4,-470,-400),(s*(206-k*8),-400,-330)],5),5-k*.8,(rubber,brown,casting)[k],9)
            box(x,-508,-590,16,30,8,fitting,1.5)


def drop_unseen(reach=(180,220,150), keep=3000):
    """Leave out small faces that no place of the head can see. The stick stays whole: it moves."""
    eyes = [Vector((x,y,z)) for x in (-reach[0],0,reach[0]) for y in (-reach[1],0,reach[1]) for z in (-reach[2],reach[2])]
    words = {i for i,_ in lettering._cards}
    opaque = [i for i in range(len(faces)) if i not in words]
    tree = BVHTree.FromPolygons(vertices,[faces[i] for i in opaque])
    fixed = {i for _,_,first,end in moving for i in range(first,end)}

    def shown(i, ids):
        if i in fixed:
            return True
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
        if shown(i,ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    for k,(name,pivot,first,end) in enumerate(moving):
        moving[k] = (name,pivot,place[first],place[end-1]+1)
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


for draw in (floor_,under_panel,pedals,switch_panel,foot,stick,pan,cushions,firing_handle,release_box,seat_straps,lap_straps,side_frames,cords,seat_back,head_box,shoulder_straps,bulkhead):
    before = sum(len(ids)-2 for ids in faces)
    draw()
    print('# %s: %d' % (draw.__name__,sum(len(ids)-2 for ids in faces)-before))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Typhoon seat', str(Path(__file__).with_suffix('.glb')), 'Typhoon', lit=True)

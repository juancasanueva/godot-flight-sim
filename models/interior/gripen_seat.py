"""Saab JAS 39C Gripen ejection seat, the pedestal with the control stick, and what is around them: the
floor, the wells of the feet with their pedals, and the bulkhead behind the seat.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, exp, hypot, log, sin, tau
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

for coat,rgb in [(shell,'868e91'),(rail,'35393a'),(rim,'5b5f62'),(plate,'3d4144'),(rubber,'2a2c2e'),(nickel,'b9bab7'),(grip,'3a3d40'),(safety,'cf9a1e'),(ink,'d9e0de'),(red,'b03a22'),(ivory,'aeb1ae')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '121314', .02, .95, .02)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
cushion = paint('Satin nylon', '7d8570', .0, .5) # The name keeps the light of its folds in one piece.
backrest = paint('Satin nylon', '474a3a', .0, .6)
hem = paint('Cushion seam', '454c42', .0, .9)
canvas = paint('Seat cover', '4c4a35', .0, .85)
black_cloth = paint('Cover seams', '2a2b2d', .0, .9)
belt = paint('Blue webbing', '4c5a35', .0, .7)
thread = paint('Trim', 'a3a294', .0, .9)
brown = paint('Braided sleeve', '86694c', .0, .8)
leather = paint('Padding', '463226', .0, .6)
pad = paint('Satin nylon', '3a3c3f', .02, .75)
casting = paint('Seat castings', '303635', .3, .5)
gloss = paint('Black enamel', '2c2e30', .05, .24)
caps = paint('Legend caps', '2b2d2f', .0, .5)
fitting = paint('Brushed steel', '94989a', .5, .4)
bright = paint('Side panels', 'a9adab', .15, .5)
ground = paint('Floor', '343230', .1, .8)
wall = paint('Inner wall', '33363a', .1, .75)
olive = paint('Worn enamel', '4b4c33', .05, .6)
primer = paint('Primer', '7c7836', .05, .65)
tag = paint('Yellow tags', 'c08f1c', .0, .7)
white = paint('White keys', 'cfd1cd', .0, .6)
brass = paint('Brass', '94703a', .6, .35)

FLOOR, FRONT, BACK, SIDE = -1080, 1010, -560, 296
dice = Random(39)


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

def dense(points, step=9):
    """The outline with no side longer than `step`."""
    out = []
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
        n = max(1,round(hypot(c-a,d-b)/step))
        out += [(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    return out


def quilt(outline, top, base, roll=16, seam=0, coat=None, step=7):
    """Cover over foam. `top` is its height away from the edge, `base` the height of the edge."""
    outline = ccw(outline)
    n, off = len(outline), border(outline)
    points, depths, sewn = [Vector(p) for p in outline], [0]*n, [0]*n
    ring = inset(outline,2.4)
    points += [Vector(p) for p in ring]; depths += [2.4]*n; sewn += [0]*n
    if seam:
        ring = inset(outline,seam)
        points += [Vector(p) for p in ring]; depths += [seam]*n; sewn += [2]*n
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    for j in range(int(low[1]/step)-1,int(high[1]/step)+2):
        for i in range(int(low[0]/step)-1,int(high[0]/step)+2):
            x, y = (i+(j%2)*.5)*step, j*step
            d = off(x,y)
            if d < 2.4+step*.4 or seam and abs(d-seam) < step*.4:
                continue
            points.append(Vector((x,y))); depths.append(d); sewn.append(0)
    edges = [(i,(i+1)%n) for i in range(n)]
    if seam:
        edges += [(2*n+i,2*n+(i+1)%n) for i in range(n)]
    flat = geometry.delaunay_2d_cdt(points,edges,[],1,1e-4)
    first = len(vertices)
    for p,src in zip(flat[0],flat[3]):
        k = src[0] if src else 0
        d = depths[k] if src else max(0,off(p.x,p.y))
        z = raised(p.x,p.y,d,top,base,roll)
        if src and sewn[k] == 2:
            z -= .9
        vertices.append(frame_() @ Vector((p.x,p.y,z)))
    for ids in flat[2]:
        face([first+i for i in ids],cushion if coat is None else coat,True)


def raised(x, y, d, top, base, roll):
    b = base(x,y)
    return b+(top(x,y)-b)*(1-(1-min(1,d/roll))**2.4)


def skirt(outline, height, deep, coat):
    """Upright band below an edge that is not level."""
    outline = ccw(outline)
    n, first = len(outline), len(vertices)
    for d in (0,-deep):
        vertices.extend(frame_() @ Vector((x,y,height(x,y)+d)) for x,y in outline)
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+n+i,first+n+j,first+j),coat,True)


def sweep(path, shape, up, bands):
    """Bar of any section along a path, in coloured lengths: (length, coat) taken in turn."""
    path = [Vector(p) for p in path]
    marks = [0]
    for a,b in zip(path,path[1:]):
        marks.append(marks[-1]+(b-a).length)
    def at(s):
        s = max(0,min(marks[-1]-1e-4,s))
        i = next(k for k in range(len(path)-1) if marks[k+1] > s)
        return path[i].lerp(path[i+1],(s-marks[i])/(marks[i+1]-marks[i]))
    s, k = 0, 0
    while s < marks[-1]-.5:
        long, coat = bands[k%len(bands)]
        e = min(marks[-1],s+long)
        rows = []
        n = max(2,round((e-s)/4))
        for j in range(n+1):
            q = s+(e-s)*j/n
            d = (at(q+1.5)-at(q-1.5)).normalized()
            v = Vector(up); v = (v-d*v.dot(d)).normalized(); u = v.cross(d)
            rows.append([at(q)+u*a+v*b for a,b in shape])
        loft(rows,coat)
        s, k = e, k+1


def dome(x, y, z, a, b, c, coat, n=32, m=9, power=1):
    """Smooth bulb that stands on its widest place."""
    loft([oval(x,y,z+c*sin(k/m*tau/4),max(.4,a*cos(k/m*tau/4)**.9),max(.4,b*cos(k/m*tau/4)**.9),n,power) for k in range(m+1)],coat)


def zigzag(a, b, w, n, up, coat=None, thick=.9):
    """Crossed thread between two places."""
    a, b, up = Vector(a), Vector(b), Vector(up).normalized()
    u = up.cross((b-a).normalized())*(w/2)
    p = [a.lerp(b,i/n)+u*(1 if i%2 else -1) for i in range(n+1)]
    for q,r in zip(p,p[1:]):
        seam_dash(q,r,None,up,coat,thick)


def cross_patch(rows, i, j, w, coat=None, lift=1.7):
    """Sewn end of a strap: a frame and its diagonals, between two sections of the strap."""
    def at(k, x):
        c,u,m = rows[k]
        return c+u*(x*w/2)+m*lift
    def line(k, x, l, y):
        n = max(1,abs(l-k))
        p = [at(round(k+(l-k)*t/n),x+(y-x)*t/n) for t in range(n+1)]
        for a,b in zip(p,p[1:]):
            cuts = max(1,round((b-a).length/4.6))
            for c in range(cuts):
                seam_dash(a.lerp(b,(c+.1)/cuts),a.lerp(b,(c+.8)/cuts),None,rows[k][2],coat,1)
    e = .84
    for x in (-e,e):
        line(i,x,j,x)
        line(i,x,j,-x)
    for k in (i,j):
        line(k,-e,k,e)
        a, b = at(k,-e), at(k,e)
        for c in range(9):
            seam_dash(a.lerp(b,(c+.1)/9),a.lerp(b,(c+.8)/9),None,rows[k][2],coat,1)


def comb(w, y0, y1, pitch, h, coat, z=0):
    """Sheet with fine ridges across it."""
    n = round((y1-y0)/pitch)
    first = len(vertices)
    for i in range(n):
        a = y0+(y1-y0)*i/n
        for d,q in ((0,0),(.18,h),(.58,h),(.76,0)):
            vertices.extend(frame_() @ Vector((s*w/2,a+d*pitch,z+q)) for s in (-1,1))
    for k in range(n*4-1):
        p = first+k*2
        face((p,p+1,p+3,p+2),coat)


def soft(t, s=9):
    """Zero below, a slope above, with a round bend between them."""
    return s*log(1+exp(max(-40,min(40,t/s)))) if t < 40*s else t


def bump(x, y, u, v, r):
    return exp(-((x-u)**2+(y-v)**2)/(r*r))


def fold(x, y, a, b, r):
    """One along a line on the cloth, fading out to its sides and ends."""
    (u,v),(p,q) = a, b
    dx, dy = p-u, q-v
    t = ((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)
    if not -.2 < t < 1.2:
        return 0
    side = ((x-u)*dy-(y-v)*dx)/hypot(dx,dy)
    return exp(-(side/r)**2)*max(0,min(1,(t+.2)*4))*max(0,min(1,(1.2-t)*3))


# --- Floor, bulkheads and the structure under the panel ------------------------------------------------------------
HEEL = ((330,-985),(662,-716)) # Lower and upper edge of the boards that lead up to the pedals.


def floor_():
    quad([(-SIDE,BACK,FLOOR),(SIDE,BACK,FLOOR),(SIDE,FRONT,FLOOR),(-SIDE,FRONT,FLOOR)],ground,(0,0,1))
    quad([(-SIDE,BACK,FLOOR-8),(SIDE,BACK,FLOOR-8),(SIDE,FRONT,FLOOR-8),(-SIDE,FRONT,FLOOR-8)],ground,(0,0,-1))
    (a,b),(c,d) = HEEL
    long, tip = hypot(c-a,d-b), atan2(d-b,c-a)
    for s in (-1,1):
        lo, hi = sorted((s*96,s*289))
        w = hi-lo
        with tilted((lo+hi)/2,(a+c)/2,(b+d)/2,0,tip):
            # Board of dark cloth-bonded sheet, its screws along the outer edge.
            solid(pill(0,0,w,long,3,2),-5,0,ground,1)
            solid(pill(-s*(w/2-12),0,20,long-8,3,2),-1,1.6,ground,.6)
            solid(pill(0,long/2-9,w-8,14,2,2),-1,2.2,casting,.8)
            for i in range(9):
                fast(s*(w/2-7),-long/2+18+i*(long-36)/8,3.4,.1)
            for i in range(6):
                fast(-s*(w/2-12),-long/2+24+i*(long-48)/5,3,1.7)
            for i in range(4):
                fast(-w/2+22+i*(w-44)/3,long/2-9,3,2.3)
            # Ribbed strip where the heels turn.
            for i in range(7):
                solid(pill(0,long*.12+i*11,w-62,4,1.8,2),-.5,1.7,ground,.6)
                for _ in range(3):
                    x, l = dice.gauss(0,26), dice.uniform(3,16)
                    stroke(x,long*.12+i*11,x+l,long*.12+i*11+dice.uniform(-.5,.5),1.8,dice.uniform(.5,1.6),dice.choice((wall,wall,rim)))
            # Dust and scuffs of many boots, thickest below the pedal.
            for _ in range(170):
                x, y = dice.gauss(0,30), dice.gauss(long*.18,72)
                if abs(x) > w/2-28 or abs(y) > long/2-24:
                    continue
                if dice.random() < .4:
                    flake(x,y,.2,dice.uniform(.8,4.5)*dice.random()**.5,dice.choice((rim,wall,wall)))
                else:
                    t, l = dice.gauss(tau/4,.5), dice.uniform(4,30)
                    stroke(x,y,max(-w/2+26,min(w/2-26,x+l*cos(t))),min(long/2-20,y+l*sin(t)),.25,dice.uniform(.2,.9),dice.choice((wall,wall,rim)))
            worn([(-w/2+4,long/2-.6,-.2),(w/2-4,long/2-.6,-.2)],14,rim,(.3,.7),(3,30))
        # Below the board the well stays closed.
        quad([(lo,c-3,d-6),(hi,c-3,d-6),(hi,c-3,FLOOR),(lo,c-3,FLOOR)],wall,(0,1,0))
        for i in range(4):
            box((lo+hi)/2,718+i*74,FLOOR+3,w-20,58,3,ground,3)
    # Front bulkhead with its stiffeners, seen between the pedals and the panel.
    top = -396
    quad([(-SIDE,FRONT,FLOOR),(SIDE,FRONT,FLOOR),(SIDE,FRONT,top),(-SIDE,FRONT,top)],olive,(0,-1,0))
    quad([(-SIDE,FRONT+8,FLOOR),(SIDE,FRONT+8,FLOOR),(SIDE,FRONT+8,top+8),(-SIDE,FRONT+8,top+8)],wall,(0,1,0))
    for x in (-270,-216,-160,-112,112,160,216,270):
        box(x,FRONT-6,top-6,12,12,660,olive if abs(x) != 216 else primer,1.5)
        for i in range(12):
            with tilted(x,FRONT-12,-440-i*42,0,tau/4):
                rivet(0,0,0,3,fitting if i%4 == 1 else primer)
    for z in (-560,-700,-840):
        box(0,FRONT-5,z,SIDE*2-4,10,18,primer if z == -700 else olive,1)
    for s in (-1,1):
        for k,(coat,r) in enumerate(((rubber,6),(casting,4.4),(brass,3.6),(rubber,3.4))):
            x = s*(248-k*13)
            tube(arc([(x,986,-420),(x-s*4,980-k*4,-560),(x+s*5,984,-700),(x-s*2,974,-880),(x,982,FLOOR+2)],5),r,coat,10)
            for z in (-520,-640,-780):
                box(x,986,z,r*3,18,7,fitting,1.5)


def rib(s, x, y0, y1, z, h, coat):
    """Upright web with lightening holes and a folded lower edge."""
    n = 4
    with local(x,0,0), local(0,0,0,tau/4,'Z'), local(0,0,0,tau/4,'X'):
        outline = rounded([(y0,z-h),(y1,z-h*.8),(y1,z),(y0,z)],5,2)
        holes = [[(y0+(y1-y0)*(i+.5)/n+(h*.25)*cos(k*tau/16),z-h*.48+(h*.25)*sin(k*tau/16)) for k in range(16)] for i in range(n)]
        holed(outline,holes,coat,1.4,2.8)
        with local(0,0,0,tau/2,'Y'):
            holed([(-u,v) for u,v in outline],[[(-u,v) for u,v in g] for g in holes],coat,1.4,.2)
        for g in holes:
            tube([(u,v,1.6) for u,v in g+g[:1]],1.5,coat,6)
    tube([(x,y0,z-h),(x,y1,z-h*.8)],2.6,coat,8)


def under_panel():
    """Primed structure, ducts, hoses and wiring that close the space below the instrument panel."""
    top = -396
    quad([(-SIDE,592,top),(SIDE,592,top),(SIDE,FRONT,top),(-SIDE,FRONT,top)],olive,(0,0,-1))
    quad([(-SIDE,592,top+8),(SIDE,592,top+8),(SIDE,FRONT+8,top+8),(-SIDE,FRONT+8,top+8)],wall,(0,0,1))
    quad([(-SIDE,592,top),(SIDE,592,top),(SIDE,592,top+8),(-SIDE,592,top+8)],wall,(0,-1,0))
    # Beam across the well with flanges, rivets and holes.
    for s in (-1,1):
        a, b = sorted((s*98,s*288))
        m, w = (a+b)/2, b-a
        with tilted(m,836,-548,0,tau/4):
            holes = [[(u+15*cos(k*tau/20),2+15*sin(k*tau/20)) for k in range(20)] for u in (-62,-18,26,68)]
            holed(pill(0,0,w,74,3,2),holes,primer,0,4,olive)
            for h in holes:
                tube([(u,v,.4) for u,v in h+h[:1]],2,primer,6)
            solid(pill(0,-36,w,9,1,2),-10,9,primer,.8)
            solid(pill(0,36,w,9,1,2),-10,9,olive,.8)
            for i in range(11):
                for v in (-26,27):
                    rivet(-w/2+12+i*(w-24)/10,v,.2,2.3,olive if i%3 else fitting)
        for x in (a+22,b-26):
            rib(s,x,640,832,top,86,olive if x*s > 180 else primer)
        # Conditioned air: a fat ribbed hose into a moulded elbow with its clamp.
        run = [(s*110,668,-428),(s*150,700,-452),(s*196,744,-468),(s*232,806,-470),(s*250,900,-474),(s*252,FRONT-6,-480)]
        corrugated(run,23,rubber,4,8,12)
        for k in (5,13):
            p = arc(run,4)
            tube([p[k],p[k].lerp(p[k+1],.35)],25,fitting,20)
        tube(arc([(s*276,632,-430),(s*268,700,-486),(s*240,770,-512),(s*170,800,-508),(s*104,790,-500)],6),13,olive,14)
        # Looms with lacing, sagging between clips.
        for k,(coat,r) in enumerate(((rubber,6.4),(caps,4.6),(brass,3),(rubber,4),(white,1.8),(casting,3.4))):
            y, z = 646+k*13, -462-(k%3)*9
            run = arc([(s*100,y,z+10),(s*146,y+6,z-10-k*2),(s*204,y-2,z-13+k),(s*252,y+4,z-4),(s*290,y,z+14)],6)
            tube(run,r,coat,10)
            if r > 4:
                for p,q in zip(run[2::3],run[3::3]):
                    tube([p,p.lerp(q,.25)],r+.7,thread if k == 0 else black_cloth,10)
        for x in (s*146,s*204,s*256):
            tube(bent([(x,634,-452),(x,634,-486),(x,716,-486),(x,716,-440)],10,3),2.4,fitting,8)
        # Black boxes on the beam with plugs and pale plates.
        box(s*206,812,-588,64,34,58,caps,4)
        for u in (-18,2,20):
            rod((s*206+u,796,-606),(s*206+u,774,-606),7,fitting,16)
            rod((s*206+u,774,-606),(s*206+u,762,-608),5.4,rubber,12)
            tube(arc([(s*206+u,764,-608),(s*206+u,744,-618),(s*206+u*1.6,760,-650),(s*206+u*2,830,-690),(s*206+u*2,960,-720)],5),3,rubber,8)
        with tilted(s*206,794.6,-632,0,tau/4):
            solid(pill(0,0,40,12,1,2),0,1,bright,.2)
            say(0,0,'YAW UNIT',3,1.2,plate)
        # Lower lip that the panel is bolted to.
        box(m,604,top,w,16,12,primer,1.5)
        for i in range(6):
            with local(a+16+i*(w-32)/5,596,-402), local(0,0,0,tau/4,'X'):
                hexbolt(0,0,3.4,0)


# --- Rudder pedals -------------------------------------------------------------------------------------------------------
def pedals():
    """Ribbed black plates between pale edge strips, with a worn metal bar across."""
    (y0,z0),(y1,z1) = (656,-656), (690,-513)
    half, tip = hypot(y1-y0,z1-z0)/2, atan2(z1-z0,y1-y0)
    for s in (-1,1):
        x = s*143
        with tilted(x,(y0+y1)/2,(z0+z1)/2,0,tip):
            solid(pill(0,0,154,half*2,5,3),-13,0,caps,1.6)
            bar = half-57
            comb(142,-half+3,bar-12.5,4.3,1.9,gloss,.1)
            comb(142,bar+12.5,half-3,4.3,1.9,gloss,.1)
            # The bar: bright metal, dented and rubbed, with traces of old paint.
            solid(pill(0,bar,146,24,1.6,2),0,4.2,ivory,1)
            for u in (-66,66):
                small(u,bar,2.6,4)
            for _ in range(46):
                u, v = dice.uniform(-68,68), bar+dice.uniform(-10,10)
                if dice.random() < .5:
                    flake(u,v,4.32,dice.uniform(.3,1.6),dice.choice((fitting,rim,white)))
                else:
                    stroke(u,v,min(71,u+dice.uniform(3,26)),v+dice.uniform(-1,1),4.32,dice.uniform(.15,.5),dice.choice((fitting,rim,white)))
            chips(pill(0,bar,144,22.6,1.6,2),4.2,26,rim,(.3,.9),(2,18))
            # Edge strips, bent over the top corners.
            for u in (-1,1):
                run = [(u*75.6,-half+1,1.4),(u*75.6,half-9,1.4),(u*73.4,half-3,1),(u*68,half-.6,0)]
                sweep(run,[(-2.4,-3),(2.4,-3),(2.4,2.2),(1.4,3),(-1.4,3),(-2.4,2.2)],(0,0,1),((999,ivory),))
                worn([(u*77.6,-half+4,3.6),(u*77.6,half-12,3.6)],10,rim,(.3,.7),(3,20))
            for u,v in ((-s*54,-half+19),(s*60,-half+19),(-s*60,half-16)):
                turned(u,v,[(6,1.8),(6,2.8),(4.6,3.2),(3.4,2.2)],brass,20); cap(u,v,2.4,3.6,shroud,12)
            # The ridges are polished where the soles press.
            for i in range(30):
                v = -half+3+4.3*i+4.3*.38
                if abs(v-bar) < 14 or v > half-5:
                    continue
                for _ in range(3):
                    u, l = dice.gauss(s*6,30), dice.uniform(4,26)
                    if abs(u) < 66:
                        stroke(max(-70,u-l/2),v,min(70,u+l/2),v,2.08,dice.uniform(.2,.8),wall if dice.random() < .8 else rim)
            box(0,-half+6,-13,120,10,16,casting,2)
        # Arms from the back of the plate, tie rods, the pivot below and the adjuster.
        for u in (-56,56):
            tube(arc([(x+u,706,-548),(x+u,724,-610),(x+u,716,-690),(x+u,742,-800),(x+u,772,-900)],5),8,casting,12)
            tube(arc([(x+u*.9,712,-540),(x+u*.9,760,-520),(x+u*.9,826,-520)],4),6,fitting,10)
        rod((x-70,718,-672),(x+70,718,-672),7,steel,18)
        rod((x-74,772,-900),(x+74,772,-900),13,casting,20)
        box(x,772,-900,150,46,180,casting,4)


# --- Pedestal ---------------------------------------------------------------------------------------------------------------------
# Height, half of the width, near edge, far edge and cut of the near corners.
BODY = [(-1080,108,350,760,34),(-900,104,330,752,34),(-760,100,314,740,34),(-660,95,304,720,33),(-600,89,307,680,30),(-562,82,315,610,26),(-534,76,324,540,23),(-516,72,332,506,20),(-508,68,337,500,18)]


def body_at(z):
    """Half width, near edge and cut at a height."""
    for p,q in zip(BODY,BODY[1:]):
        if z <= q[0]:
            t = (z-p[0])/(q[0]-p[0])
            return tuple(p[i]+(q[i]-p[i])*t for i in (1,2,4))
    return tuple(BODY[-1][i] for i in (1,2,4))


@contextmanager
def on_front(x, z):
    """Frame on the face of the pedestal that looks at the pilot: right, up along it, and out."""
    dy, dz = body_at(z+6)[1]-body_at(z-6)[1], 12
    with tilted(x,body_at(z)[1],z,0,atan2(dz,dy)):
        yield


def pedestal():
    """Moulded housing in glossy black, with the two bulbs that cover the pivots of the stick."""
    rows = []
    for z,w,y0,y1,c in finer(BODY,3):
        rows.append([(x,y,z) for x,y in rounded([(-w+c*.9,y0),(w-c*.9,y0),(w,y0+c*1.2),(w,y1),(-w,y1),(-w,y0+c*1.2)],11,4)])
    loft(rows,gloss)
    # Upper edge, rubbed grey by gloves.
    z,w,y0,y1,c = BODY[-1]
    lip = rounded([(-w+c*.9,y0),(w-c*.9,y0),(w,y0+c*1.2),(w,y1),(-w,y1),(-w,y0+c*1.2)],11,4)
    run = [(x,y,z-.4) for x,y in lip]
    tube(run+run[:1],1.6,gloss,8)
    worn([(x,y,z+.9) for x,y in lip+lip[:1]],50,rim,(.25,.7),(3,26))
    # Shell of the hump behind the bulbs, and the lip under it.
    rows = []
    for k in range(11):
        t = k/10*tau/4*.98
        rows.append(oval(0,368-7*(1-sin(t)),-512+17*sin(t),44*cos(t)**.75,31*cos(t)**.75,40,.94))
    loft(rows,gloss)
    tube(arc([(-55,345,-512),(-44,333,-515),(-22,329,-517),(0,328,-517.6),(22,329,-517),(44,333,-515),(55,345,-512)],6),1.8,gloss,8)
    worn(arc([(-44,331.4,-514),(-22,327.4,-516),(0,326.4,-516.6),(22,327.4,-516),(44,331.4,-514)],5),12,rim,(.2,.5),(4,20))
    # Dark tray, the bulbs in it, and the fork-shaped keeper between them.
    solid(rounded([(-58,372),(-44,356),(44,356),(58,372),(58,474),(-58,474)],8,3),-509,-506.4,shroud,.4)
    for s in (-1,1):
        rows = []
        for k in range(12):
            t = k/11*tau/4*.985
            rows.append(oval(s*(43-3*sin(t)),403,-506+27*sin(t),20.6*cos(t)**.62+.3,31*cos(t)**.62+.3,36,.86))
        loft(rows,gloss)
        tube([(s*41.4+20.4*cos(t),403+32*sin(t),-505) for t in [k*tau/36 for k in range(37)]],1.5,rubber,7)
        # Hinge of the cover: a pale block, its pin, and the rod along the edge of the tray.
        box(s*64,452,-488,13,18,22,rim,2)
        box(s*64,431,-491,9,22,14,fitting,1.6)
        rod((s*56,452,-494),(s*73,452,-494),4,fitting,14)
        tube(bent([(s*65,424,-496),(s*66.4,396,-499),(s*64,376,-502),(s*55,374,-503)],6,4),1.7,fitting,8)
        tube([(s*20,470,-493),(s*57,470,-493)],1.5,bright,8)
        solid(pill(s*38,482,42,22,2,2),-508,-489,gloss,2)
        box(s*30,466,-490,4,12,16,caps,.8)
        with tilted(s*22,458,-500,0,.6):
            turned(0,0,[(4.6,0),(4.6,1.6),(3.4,2),(2.6,.8)],nickel,18); cap(0,0,1,2.8,shroud,10)
    fork = [(-60,386),(-56,366),(-42,349),(-27,346),(-14,359),(14,359),(27,346),(42,349),(56,366),(60,386),(54,386),(45,370),(33,364),(24,368),(15,382),(10,401),(-10,401),(-15,382),(-24,368),(-33,364),(-45,370),(-54,386)]
    solid(rounded(fork,4,3),-507,-493,plate,1.4)
    chips(rounded(fork,4,3),-493,26,rim,(.25,.7),(1,9))
    with tilted(0,383,-488,0,.42):
        solid(rounded([(-11,14),(11,14),(16,-17),(-16,-17)],2,2),-6,1.6,plate,1)
        stroke(-14,-5,14,-5,1.75,.7,shroud)
        chips(rounded([(-11,14),(11,14),(16,-17),(-16,-17)],2,2),1.6,12,fitting,(.2,.5),(1,8))
    for x,y in ((-50,364),(50,364),(-30,353),(30,353)):
        small(x,y,2.3,-493)
    # Face toward the seat: seam of the two mouldings, sunk bolts, air slots in the corners.
    for s in (-1,1):
        with on_front(s*46,-556):
            turned(0,0,[(8.6,.2),(8,1.2),(6.6,.8),(6,-.4)],gloss,24); cap(0,0,.35,6.6,shroud,20)
            turned(0,0,[(4.6,.4),(4.6,2),(3.8,2.6)],fitting,16); cap(0,0,2.6,3.9,fitting,16); cap(0,0,2.75,2,shroud,6)
        for i in range(5):
            z = -572-i*13
            w,y0,c = body_at(z)
            p = lambda t,h: (s*(w-c*.9+c*.9*t),y0+c*1.2*t,z+h)
            n = Vector((s*.8,-.6,.1))*.3
            tube([Vector(p(t,7*(1-t)**2-2))+n for t in (-.16,.1,.36,.62,.88)],2,gloss,7)
            tube([Vector(p(t,7*(1-t)**2-4.6))+n*.6 for t in (-.12,.1,.36,.62,.84)],1.1,shroud,6)
    seam = []
    for x,z in ((-68,-592),(-56,-556),(-50,-545),(-42,-539),(0,-537),(42,-539),(50,-545),(56,-556),(68,-592)):
        w,y0,c = body_at(z)
        over = max(0,abs(x)-(w-c*.9))
        seam.append((x,y0+over*1.33-.2,z))
    tube(arc(seam,5),.8,canvas,6)
    for _ in range(46): # Hairlines and dull marks of knees and straps.
        z, x = dice.uniform(-650,-530), dice.uniform(-52,52)
        with on_front(x,z):
            t, l = dice.gauss(0,.8), dice.uniform(3,22)
            stroke(0,0,l*cos(t)*.7,l*sin(t)*.5,.3,dice.uniform(.12,.35),dice.choice((wall,rim,wall)))
    for s in (-1,1):
        for z0,z1,k in ((-690,-520,20),(-900,-690,6)):
            run = []
            for i in range(9):
                z = z0+(z1-z0)*i/8
                w,y0,c = body_at(z)
                run.append((s*(w-1.2),y0+c*1.2-1,z))
            worn(run,k,rim,(.25,.6),(3,24))
        # Side covers with their screws, seen past the thighs.
        with local(s*106,560,-790), local(0,0,0,s*tau/4), local(0,0,0,tau/4,'X'):
            solid(pill(0,0,260,170,10,3),-6,4,gloss,1.4)
            for u in (-120,-40,40,120):
                for v in (-76,76):
                    fast(u,v,3.6,4)
        # Tubes and the bracket that join the housing to the display.
        tube(arc([(s*58,484,-526),(s*64,498,-517),(s*67,512,-510),(s*68,530,-507)],5),6.4,casting,16)
        with local(s*66.4,508,-512,0), local(0,0,0,tau/4+.4,'X'):
            turned(0,0,[(6.6,-3),(8.4,-2),(8.4,4),(6.6,5)],fitting,24)
        solid(rounded([(s*44,546),(s*98,546),(s*92,519),(s*50,519)],3,2),-500,-496,primer,.8)
        with local(s*71,532,-495.9):
            solid(pill(0,2,13,9,1,2),0,.5,red,.1)
            for u in (-18,18):
                hexbolt(u,-3,3,0)
        tube(arc([(s*30,498,-512),(s*36,530,-520),(s*30,580,-530)],4),3.4,rubber,9)
    for x in (-10,2,12):
        tube(arc([(x,498,-506),(x*1.4,520,-512),(x*2,570,-532)],4),2.6,(rubber,caps,brass)[x%3],8)


# --- Stick ------------------------------------------------------------------------------------------------------------------------------
PIVOT = (0,415,-505)
LEAN = .855 # The handle leans away from the pilot; its frame has the third axis toward the eye.
FOOT = [(-8,0,21,0,18.5),(4,0,22.4,0,20),(16,0,23,0,21),(34,.6,23,0,21.4),(52,1.4,22.4,.4,20.6),(68,2,21.4,1,19.4),(84,3,19.6,1.4,17.6),(98,4.6,17.4,1.4,16),(112,6,15.2,1,14.4),(122,7,13.6,.6,13),(128,7.4,11.4,.2,10.6),(131,7.6,8,0,7)]


def limb(rows, coat, n=40, power=.92):
    """Body along the second axis: place, middle, half width, height of the middle, half depth."""
    curve = lambda t: abs(t)**power*(-1 if t < 0 else 1)
    loft([[(x+a*curve(sin(i*tau/n)),y,z+b*curve(cos(i*tau/n))) for i in range(n)] for y,x,a,z,b in rows],coat)


def skin(y, x, rows=FOOT):
    """Height of the handle's surface toward the pilot."""
    for p,q in zip(rows,rows[1:]):
        if y <= q[0]:
            t = (y-p[0])/(q[0]-p[0])
            break
    _,m,a,z,b = (u+(v-u)*t for u,v in zip(p,q))
    return z+b*max(0,1-abs((x-m)/a)**2.17)**.46


def hat(r, tall, teeth=20):
    """Round control on a short neck: knurled side, pale top."""
    turned(0,0,[(r+3.2,-1),(r+3.2,2),(r+2,3.2),(r+.8,2.6),(r+.6,0)],grip,36)
    cap(0,0,.6,r+1,shroud,28)
    loft([oval(0,0,h,q,q,24) for h,q in ((0,r*.56),(tall-4,r*.6))],rubber)
    star = [(r*(1 if i%4 < 2 else .94),i*tau/(teeth*4)) for i in range(teeth*4)]
    loft([[(q*k*cos(a),q*k*sin(a),h) for q,a in star] for h,k in ((tall-4.4,.9),(tall-3.4,1),(tall-.8,1),(tall,.93))],rim,False)
    turned(0,0,[(r*.94,tall-.2),(r*.9,tall+.7),(r*.7,tall+.9),(r*.6,tall+.3)],bright,32)
    cap(0,0,tall+.35,r*.62,ivory,24)
    for i in range(4):
        with local(0,0,0,i*tau/4+.5):
            stroke(r*.66,0,r*.88,0,tall+.98,.8,rubber)
    turned(0,0,[(r*.34,tall+.4),(r*.3,tall+1.2),(.1,tall+1.4)],fitting,16)


def stick():
    with part('Stick',*PIVOT):
        # Collar where the handle enters the housing.
        loft([oval(0,-6,z,a,a*.95,36) for z,a in ((-9,19),(-3,20.4),(1,19.8),(6,18))],rubber)
        with tilted(0,-8,2,0,LEAN):
            limb(finer(FOOT,3),grip)
            # Joint of the two half shells: a pale rubbed ridge that winds up the palm.
            run = [(16,4),(14,18),(9,38),(2,56),(-5,72),(-13,80)]
            wind = [(p.x,p.y,skin(p.y,p.x)+.15) for p in arc([(x,y,0) for x,y in run],7)]
            tube(wind,.75,rim,6)
            worn([(x,y,z+.7) for x,y,z in wind],34,steel,(.2,.45),(3,16))
            tube([(p.x,p.y,skin(p.y,p.x)-.3) for p in arc([(x+1.6,y-.6,0) for x,y in run],7)],.7,shroud,5)
            # Edge at the foot, and the sunk screw.
            ring = [(22.8*sin(t),9,21*cos(t)) for t in [k*tau/40 for k in range(41)]]
            tube(ring,.5,shroud,5)
            with tilted(-6,24,skin(24,-6)-.2,0,-.03,-.24):
                turned(0,0,[(5.2,0),(4.8,.9),(4,.7),(3.6,-.2)],grip,24); cap(0,0,.15,4.2,shroud,18); cap(0,0,.5,2.5,rim,6)
            for _ in range(34): # Knocks and rubbed places.
                y, x = dice.uniform(2,122), dice.gauss(0,9)
                if abs(x) < 15:
                    with tilted(x,y,skin(y,x)+.18,0,0,x*.035):
                        flake(0,0,0,dice.uniform(.2,.7),rim)
            for x0 in (-1,1):
                worn([(FOOT[k][1]+x0*FOOT[k][2]*.93,FOOT[k][0],FOOT[k][3]+FOOT[k][4]*.42) for k in range(1,10)],22,rim,(.2,.5),(2,18))
            head()
            keys_()


def head():
    """Forked head: a lobe at the left, a neck at the right, and the trigger between them."""
    lobe = ccw(closed([(20,96),(21,114),(16,128),(2,130),(-8,137),(-22,143),(-36,146),(-49,141),(-55,129),(-52,117),(-42,110),(-30,108),(-20,102),(-14,92),(0,86)],3))
    m = (-16,118)
    rows = finer([(-16,.5),(-14,.78),(-8,.95),(0,1),(8,.985),(12,.94),(14.4,.84),(15.2,.7)],2)
    loft([[(m[0]+(x-m[0])*k,m[1]+(y-m[1])*k,h) for x,y in lobe] for h,k in rows],grip)
    edge = [(m[0]+(x-m[0])*.965,m[1]+(y-m[1])*.965,11) for x,y in lobe]
    worn(edge+edge[:1],36,steel,(.2,.5),(2,20))
    # Neck at the right, its corners broken.
    block = pill(17,136,25,34,8,4)
    loft([[(17+(x-17)*k,136+(y-136)*k,h) for x,y in block] for h,k in finer([(-13,.7),(-10,.92),(0,1),(12,1),(17,.95),(19,.82)],2)],grip)
    worn([(17+(x-17)*.98,136+(y-136)*.98,16) for x,y in block+block[:1]],16,steel,(.2,.5),(2,14))
    with tilted(-35,127,13,0,.05,-.10):
        hat(9.6,11)
    with tilted(17.4,140,17,0,.05,.06):
        hat(8.4,11,18)
    # Gap between them: a dark slot, the ribbed slide, and the red-marked trigger.
    solid(pill(-4,136,20,24,3,3),6,15.8,rubber,1)
    solid(pill(-4,143,15,9,2,2),14,19,caps,1)
    solid(rounded([(-11,130),(3,130),(3,134),(-6,134),(-8,140),(-12,140)],1,2),14,18.6,bright,.8)
    for i in range(4):
        stroke(-9,139.8+i*2.2,1.4,139.8+i*2.2,19.1,.7,rim)
    solid(pill(-4,150,16,10,3,3),-12,9,caps,1.8)
    solid(pill(-4,150.6,9,3.6,1.2,2),8,9.8,red,.4)
    with tilted(-4,155,-3,0,-tau/4):
        solid(pill(0,0,12,16,3,3),-2,1.6,red,1)
    # Small hat for the thumb, turned out to the left.
    with tilted(-20.5,83,10,0,-.1,-.62):
        loft([oval(0,0,h,q,q,24) for h,q in ((-9,8),(1,7.4),(2.4,6.4))],grip)
        turned(0,0,[(5.6,2),(5.6,6),(5.2,6.8)],rim,24)
        cap(0,0,6.8,5.3,bright,22); turned(0,0,[(3.4,6.9),(3.2,7.6),(.1,7.8)],ivory,18)
        for i in range(8):
            with local(0,0,0,i*tau/8):
                stroke(4,0,5.1,0,6.95,.6,rubber)


def keys_():
    """Box with two keys beside the handle."""
    outline = rounded([(-80,58),(-46,58),(-46,70),(-30,70),(-28,96),(-80,96)],3,3)
    loft([[(-54+(x+54)*k,77+(y-77)*k,h) for x,y in ccw(outline)] for h,k in ((-20,.9),(-18,.97),(-12,1),(4,1),(6,.97),(7,.92))],plate,False)
    chips(inset(ccw(outline),1.6),7,34,steel,(.2,.7),(1,9))
    solid(pill(-30,82,24,18,3,2),-14,2,plate,1.4)
    rod((-46,84,-6),(-14,84,-4),6,casting,16)
    for y,h,word,size,w in ((87.6,13,'CAS',4.2,40),(68.6,16,'ALT FREEZE',2.7,29)):
        x = -58 if w == 40 else -63.4
        holed(pill(x,y,w,h,1.6,2),[pill(x,y,w-2.4,h-2.4,1,2)],caps,8,2,shroud)
        solid(pill(x,y,w-3,h-3,1,2),5,9.4,caps,.9)
        say(x,y,word,size,9.6,ink)
        chips(pill(x,y,w-3,h-3,1,2),9.4,5,rim,(.2,.4),(1,5))
    for x,y in ((-49.6,61.6),(-31.5,74)):
        small(x,y,1.7,6.6)
    tube(arc([(-70,60,-10),(-60,48,-12),(-36,40,-10),(-20,30,-6)],5),3,rubber,10)


# --- Seat cushions -----------------------------------------------------------------------------------------------------
HALF = [(28,206),(47,213),(64,236),(82,280),(97,322),(114,369),(124,379),(206,379)]
RIGHT_EDGE = [(221,369),(226,352),(225,300),(225,150),(224,40)]
LEFT_EDGE = [(-206,379),(-213,370),(-211,318),(-214,290),(-226,262),(-227,150),(-224,40)]
SEAT = dense(rounded([(-224,40),(224,40)]+RIGHT_EDGE[-2::-1]+[(x,y) for x,y in HALF[::-1]]+[(-x,y) for x,y in HALF[:-1]]+LEFT_EDGE[:-1],7,3))
FOLDS = [((-66,246),(-150,262),7,1.6),((-60,228),(-126,206),6,2.2),((-74,268),(-112,300),6,1.2),((62,232),(134,214),7,2.2),((74,262),(150,274),7,1.5),
    ((-186,150),(-184,66),4,1.8),((-128,120),(-124,60),5,1.8),((150,150),(154,70),6,1.5),((198,130),(190,60),5,1.3),((-210,268),(-160,300),7,1.4),((214,300),(168,316),8,1.2)]


def seat_top(x, y):
    slope = -704+soft((y-112)*.4289)
    thigh = 6*max(0,1-((abs(x)-158)/82)**2)*min(1,max(0,(y-110)/90))
    front = -7*max(0,(y-338)/41)**2
    soft_ = noise.noise(Vector((x*.012,y*.013,4)))*3.4+noise.noise(Vector((x*.035,y*.03,9)))*1.3
    creased = sum(d*fold(x,y,a,b,r) for a,b,r,d in FOLDS)
    return slope+thigh+front+soft_-creased*1.4


def seat_low(x, y):
    return -704+soft((y-112)*.4289)-17


in_seat = border(ccw(SEAT))


def resting(x, y):
    """Height of the cover at any place of the cushion."""
    d = in_seat(x,y)
    return -712 if d < 0 else raised(x,y,d,seat_top,seat_low,15)


def pan():
    """Bucket under the cushions."""
    under = inset(ccw(SEAT),3)
    skirt(under,lambda x,y: seat_low(x,y)+1,12,tag) # Edge of the yellow foam below the cover.
    skirt(inset(ccw(SEAT),1),lambda x,y: seat_low(x,y)-9,60,casting)
    quad([(-250,-190,-748),(250,-190,-748),(250,214,-748),(-250,214,-748)],shroud,(0,0,1))
    for s in (-1,1):
        quad([(s*228,-190,-720),(s*228,372,-640),(s*228,356,FLOOR),(s*228,-190,FLOOR)],casting,(s,0,0))
        quad([(s*100,372,-640),(s*228,372,-640),(s*228,356,FLOOR),(s*100,356,FLOOR)],casting,(0,1,0))
        quad([(s*62,214,-690),(s*112,372,-640),(s*112,372,-800),(s*62,214,-800)],casting,(-s,0,0))
    quad([(-120,214,-690),(120,214,-690),(120,214,FLOOR),(-120,214,FLOOR)],casting,(0,1,0))


def cushions():
    quilt(SEAT,seat_top,seat_low,15,6.2,None,7)
    outline = ccw(SEAT)
    cord(outline,lambda x,y: seat_low(x,y)+1.4,2.3,hem)
    line = inset(outline,6.2)
    stitches([p for p in line+line[:1] if p[1] > 86 or abs(p[0]) > 180],lambda x,y: raised(x,y,6.2,seat_top,seat_low,15)-.5,5,3.3,hem)
    # Second row on the outer face of the piping, as the photograph shows along the edge.
    line = inset(outline,2.2)
    stitches(line+line[:1],lambda x,y: raised(x,y,2.2,seat_top,seat_low,15)+.3,4.4,2.8,black_cloth,.7)


# Lobes of the inner pad: outline and the places of their tacks.
LOBES = [([(-30,214),(-60,218),(-80,212),(-94,190),(-104,150),(-111,112),(-109,92),(-114,76),(-124,54),(-104,42),(-82,38),(-66,58),(-46,78),(-34,94),(-26,126),(-17,166),(-14,204)],[(-60,206,9),(-103,116,9),(-52,99,9)]),
    ([(32,214),(62,218),(84,211),(98,188),(105,146),(107,118),(114,100),(105,82),(116,52),(98,38),(80,26),(58,54),(42,76),(33,98),(26,128),(18,166),(15,204)],[(60,204,9),(98,117,9),(49,90,9)])]


def lap_(x, y):
    """Height of what lies below the lobes: cushion, canvas and the brown straps."""
    return max(resting(x,y),-698+4*max(0,min(1,(84-y)/20))) if y < 100 else resting(x,y)


def lobes():
    for i,(outline,tacks) in enumerate(LOBES):
        outline = ccw(closed(outline,4))
        def top(x, y):
            pull = sum(6*bump(x,y,u,v,9) for u,v,_ in tacks)
            # Folds run out from every tack like rays.
            for u,v,_ in tacks:
                r = hypot(x-u,y-v)
                if 3 < r < 46:
                    pull += 2.4*exp(-(r/22)**2)*max(0,cos(atan2(y-v,x-u)*5+u))**3
            bend = 2.6*fold(x,y,(-118 if i == 0 else 44,70),(-60 if i == 0 else 108,86),4)+2*fold(x,y,(-90 if i == 0 else 60,196),(-60 if i == 0 else 92,168),6)
            return lap_(x,y)+11+noise.noise(Vector((x*.03,y*.03,i*7)))*3-pull-bend
        low = lambda x,y: lap_(x,y)+2
        quilt(outline,top,low,13,0,None,5)
        cord(outline,lambda x,y: low(x,y)+.4,1.7,hem)
        line = inset(outline,4.6)
        stitches(line+line[:1],lambda x,y: raised(x,y,4.6,top,low,13)+.2,4.6,3,hem,.6)
        for u,v,w in tacks:
            for j in range(5):
                zigzag((u-w*.7,v-w*.5+j*w*.25,top(u,v)+3+.1*j),(u+w*.7,v-w*.5+j*w*.25,top(u,v)+3+.1*j),w*.34,7,(0,0,1),engraving if j == 2 else None,.55)
        # Sewn end and its small white label.
        s = (-1,1)[i]
        end = outline[max(range(len(outline)),key=lambda k: -outline[k][1])]
        for d in (5,8.6):
            stitches([(s*112,52+d) if i == 0 else (112,46+d),(end[0],end[1]+d)],lambda x,y: top(x,y)+.3,3.6,2.4,None,.7)
        x, y = (-119,62) if i == 0 else (113,64)
        strap([(x-s*6,y+4,lap_(x,y)+8),(x+s*3,y-3,lap_(x,y)+7),(x+s*8,y-9,lap_(x,y)+5)],13,white,(.7,s*.7,0),thick=1,dashes=(-.7,),dash=rim,n=3,bend=.3)


def back_pad():
    """Flat pad under the hips, behind the crossing straps."""
    outline = dense(rounded([(-196,46),(-206,20),(-196,-96),(196,-96),(206,20),(196,46)],14,4))
    top = lambda x,y: hips(x,y)
    low = lambda x,y: -719
    quilt(outline,top,low,16,6,None,8)
    cord(ccw(outline),lambda x,y: -717.6,2.2,hem)


def hips(x, y):
    return -703+13*max(0,1-(x/196)**2)*max(0,min(1,(46-y)/52))+noise.noise(Vector((x*.013,y*.02,31)))*3-3*fold(x,y,(-80,-10),(60,2),9)


def under_strap(x, y):
    return max(hips(x,y) if y < 42 else -712,resting(x,y))+2


def lap_belts():
    """Olive canvas across the seat, and the two brown belts that cross on it."""
    run = [(x,64,max(resting(x,y) for y in (42,53,64,75,87))+2.2) for x in range(-216,217,24)]
    rows = strap(run,50,canvas,(0,1,0),thick=2.2,n=4,dashes=(-.86,.84,.06),dash=hem,bend=.3)
    for i in (17,18,19): # Zigzag that ties it down in the middle.
        c = rows[i*2][0]
        zigzag((c.x-9,48,c.z+2.4),(c.x+9,82,c.z+2.4),8,9,(0,0,1),None,.8)
    dark = black_cloth
    # The lower belt comes from the right hip, the upper one from the left.
    lay = lambda x,y,h: (x,y,max(under_strap(x+u,y+v) for u in (-14,0,14) for v in (-16,0,16))+h)
    low = strap([lay(214,8,0),lay(190,12,1),lay(150,22,1.6),lay(100,33,1),lay(50,46,1),lay(0,60,1),lay(-34,72,1),lay(-62,82,3)],46,brown,(.24,1,0),n=6,dashes=(0,),dash=dark)
    high = strap([lay(-214,-2,0),lay(-188,2,1),lay(-140,14,2),lay(-90,27,4),lay(-30,43,6),lay(20,56,6),lay(60,67,3),lay(88,75,2)],46,brown,(-.26,1,0),n=6,dashes=(0,),dash=dark)
    for s,rows in ((1,low),(-1,high)):
        # Second layer of the same belt, bunched up toward the hip.
        run = [lay(s*196,30,2),lay(s*170,40,7),lay(s*140,50,8),lay(s*112,56,6),lay(s*84,60,2)]
        strap(run,38,brown,(s*.34,1,0),n=5,dashes=(.1,),dash=dark)
        # Dark leather over the end, stitched on.
        end = rows[:7]
        strap([tuple(c+m*2.2) for c,_,m in end],48,leather,tuple(end[0][1]),n=1,dashes=(),thick=2)
        cross_patch(end,2,5,46,None,4.4)
        # Tail that turns down to the buckle in the dark beside the pad.
        c = end[0][0]
        strap([c+Vector((s*2,0,0)),c+Vector((s*14,2,-9)),c+Vector((s*17,4,-26)),c+Vector((s*12,6,-44))],40,brown,(0,1,0),up=(s,0,.4),n=4,dashes=(-.7,.7))
        strap([(s*196,34,-690),(s*208,38,-688),(s*216,42,-704),(s*216,42,-730)],34,brown,(.1,1,0),up=(s,0,.6),n=4,dashes=(-.7,.7))
        # Yellow tab of the kit under the seat.
        run = [(s*174,20,under_strap(s*174,20)+10),(s*192,38,-692),(s*206,50,-693),(s*214,58,-702)]
        strap(run,24,tag,(-s*.6,.8,0),thick=1.8,n=4,dashes=(-.8,.8),dash=canvas,bend=.3)
        tube(bent([(s*204,-14,-700),(s*214,-10,-684),(s*216,20,-684),(s*206,26,-700)],8,4),2.6,fitting,10)


def firing_handle():
    """Striped loop on a stack of steel rings, and the leather strap that hangs from it."""
    with tilted(0,222,-648,0,-.60):
        # Flange of the cover with its sewn edge.
        outline = [(72*cos(t)*(1+.03*cos(2*t)),3+42*sin(t)) for t in [k*tau/64 for k in range(64)]]
        solid(outline,-11,0,canvas,2)
        for d in (3.4,6.4):
            line = inset(ccw(outline),d)
            stitches(line+line[:1],lambda x,y: .2,3.8,2.6,hem if d > 4 else thread,.7)
        cord(ccw(outline),lambda x,y: -2,2.2,hem)
        # Rings, lathe-turned; the light runs round them.
        turned(0,0,[(46,0),(46.6,2),(46.6,18),(45.6,19.4),(41,19.6),(40,21),(40,24.4),(42.4,25),(43,26),(43,41),(42,42.4),(34,42.6)],fitting,72)
        for r_,z in ((46.6,4),(46.6,7),(46.6,14),(43,29),(43,32),(43,38)):
            turned(0,0,[(r_+.05,z),(r_+.4,z+.4),(r_+.05,z+.8)],steel,72)
        turned(0,0,[(40.1,20.6),(40.1,24.8)],shroud,72)
        star = [(47.5 if i%6 < 3 else 45.6,i*tau/132) for i in range(132)]
        loft([[(q*k*cos(a),q*k*sin(a),z) for q,a in star] for z,k in ((44,.97),(45,1),(48.4,1),(49.4,.97))],brass,False)
        loft([oval(0,0,z,q,q,40) for z,q in ((42.4,40),(51,38),(52.4,36))],olive)
        for a in range(12):
            q = a*tau/12+.1
            small(42.4*cos(q),42.4*sin(q),1.7,49.4)
        worn([(47*cos(q),47*sin(q),49) for q in [k*tau/60 for k in range(61)]],26,steel,(.2,.5),(2,12))
        # Index bolt and the yellow dot on the near side; pale lugs left and right.
        with tilted(0,-43,33.4,0,tau/4):
            turned(0,0,[(5.8,-1),(5.8,1.6),(4.8,2.6)],nickel,20); cap(0,0,2.6,4.9,bright,20)
            stroke(-3.4,0,3.4,0,2.75,.9,rim)
        with tilted(0,-46.4,19,0,tau/4):
            disk(0,0,1.6,2.6,2,safety,12)
        for s in (-1,1):
            with local(s*57,4,0,-s*.2):
                lug = rounded([(-10,-11),(7,-11),(11,-3),(11,12),(-10,12)],3,2)
                solid(lug,-4,19,ivory,2)
                chips(lug,19,12,rim)
                hexbolt(1,2,3.6,19)
                rod((-16,2,31),(4,2,31),4.4,ivory,16); rod((-20,2,31),(-14,2,31),6,fitting,20)
                solid(pill(4,2,7,13,1.4,2),17,37,ivory,1)
        # Neck of the handle.
        loft([[(x*k,2+y*k,z) for x,y in pill(0,0,32,20,5,3)] for z,k in ((51,1.25),(55,1.05),(66,1),(72,1))],casting,False)
        solid(pill(0,0,17,27,2,2),53,81.6,leather,1.4)
        # The loop: a flat bar bent like a bow, its lower limb nearer to the pilot.
        up = Vector((0,-.10,1))
        half = [(-34,-4,70),(-48,0,73),(-61,9,77),(-68.6,20,81),(-68.4,29,85),(-60,36,88),(-40,41,90.6),(0,43,91.6)]
        path = arc(half+[(-x,y,z) for x,y,z in half[-2::-1]],6)
        bar = rounded([(-9.6,-6),(9.6,-6),(9.6,6),(-9.6,6)],3.4,3)
        whole = sum((b-a).length for a,b in zip(path,path[1:]))
        sweep(path,[(v,-u) for u,v in bar],up,((whole/19,rubber),(whole/19,safety)))
        lower = arc([(-36,-4,70),(-20,-6,69),(0,-7,68.6),(20,-6,69),(36,-4,70)],5)
        whole = sum((b-a).length for a,b in zip(lower,lower[1:]))
        sweep(lower,rounded([(-5.4,-8.6),(5.4,-8.6),(5.4,8.6),(-5.4,8.6)],3,3),up,((whole/5,safety),(whole/5,rubber)))
        # Paint knocked off the bar.
        for v,u in ((9,-3.6),(9,3.6)):
            worn([p+up*v+Vector((0,u,0)) for p in path],26,rim,(.2,.5),(1.5,9))
    solid(pill(0,232,120,56,8,3),-748,-676,casting,2)
    # Folded leather strap: two loops with thread across, pale where it bends.
    for x0,x1,y1,w in ((-9,-24,128,33),(9,6,156,31)):
        z = lambda x,y: resting(x,y)+13
        run = [(x0,206,-652),(x0*1.1,192,-640),(x0+(x1-x0)*.4,180 if y1 < 140 else 186,z(x0,182)+6),(x0+(x1-x0)*.75,y1+34,z(x1,y1+34)),(x1,y1+8,z(x1,y1)+4),(x1,y1-2,z(x1,y1)),(x1,y1+3,z(x1,y1)-6),(x1+4,y1+18,z(x1,y1+18)-7),(x0,190,z(x0,190)-8)]
        rows = strap(run,w,leather,(1,(x0-x1)*.012,0),thick=3,n=6,dashes=(0,),dash=black_cloth,bend=.9)
        for k in (12,14,16):
            bar_tack(rows,k,w*.8,3,8)
        strap([tuple(c+m*.35) for c,_,m in rows[22:31]],w-.8,brown,tuple(rows[24][1]),thick=3,n=1,dashes=(),bend=.9)


# --- Webbing and what stands beside the seat -----------------------------------------------------------------------------------------------------
def webbing_loops():
    """Olive belts folded beside the thighs, each with its sewn patch, steel tongue and grey hook."""
    w = 44
    # Left: over the hook in front, then down to the lap.
    run = [(-260,44,-722),(-262,96,-694),(-261,146,-664),(-259,186,-636),(-256,207,-617),(-251,210,-599),(-245,192,-590),(-238,154,-600),(-223,108,-624),(-204,66,-652),(-189,36,-675),(-182,18,-690)]
    ways = [(1,.05,0),(1,.05,0),(1,.06,.04),(1,.08,.06),(1,.12,.08),(1,.17,.1),(1,.26,.14),(1,.42,.20),(1,.60,.18),(1,.72,.1),(1,.75,.05),(1,.75,0)]
    rows = strap(run,w,belt,ways,n=8,thick=3,up=(0,0,-1),dashes=(-.9,0,.9),dash=hem)
    strap([tuple(c-m*4+u*3) for c,u,m in rows[42:80]],w-2,belt,[tuple(u) for _,u,_ in rows[42:80]],n=1,thick=2.6,up=tuple(rows[42][2]),dashes=(-.9,.9),dash=hem,bend=.3)
    patch(rows,66,79,w)
    # Right: the crown looks forward, the long limb falls to the rear.
    run = [(192,18,-700),(190,48,-684),(191,84,-656),(197,116,-626),(206,134,-609),(217,136,-603),(228,122,-606),(238,84,-619),(246,34,-644),(251,-20,-676),(253,-62,-708)]
    ways = [(.25,1,0),(.3,1,.05),(.45,.9,.1),(.8,.6,.1),(1,.35,.05),(1,.2,-.05),(1,.12,-.08),(1,.08,-.1),(1,.06,-.1),(1,.05,-.05),(1,.05,0)]
    rows = strap(run,w+2,belt,ways,n=8,thick=3,up=(-1,0,.4),dashes=(-.9,0,.9),dash=hem)
    patch(rows,4,16,w)
    strap([(246,112,-621),(255,72,-634),(262,24,-662),(266,-20,-692),(267,-46,-712)],26,belt,(1,.05,-.1),n=7,thick=3,dashes=(-.8,.8),dash=hem)
    # Cloth label sewn on a leather tab beside it.
    with tilted(262,36,-634,-.5,.25,.12):
        solid(pill(4,0,26,20,1.4,2),-1,.6,leather,.3)
        solid(pill(0,0,20,18,.8,2),0,1.2,white,.2)
        say(0,4,'ISSUE',3.4,1.4,plate); say(0,-3,'DATE',3.4,1.4,plate)
        stitches([(12,-8),(12,8)],lambda x,y: .8,2.6,1.8,None,.6)
    # Grey hooks: pressed tongues at the crowns, plates with a slotted bolt at the ends.
    with tilted(-247,212,-612,.30,.62,.1):
        solid(rounded([(-15,-22),(13,-22),(8,14),(2,20),(-6,18)],4,3),-1.6,1.6,rim,.8)
        chips(rounded([(-15,-22),(13,-22),(8,14),(2,20),(-6,18)],4,3),1.6,12)
    with tilted(214,146,-616,-.25,.7,-.1):
        solid(rounded([(-15,-24),(15,-24),(4,16),(-6,14)],4,3),-1.6,1.6,white,.8)
    for s,x,y,z,turn in ((-1,-172,8,-690,-.7),(1,196,6,-690,.75)):
        with tilted(x,y,z,turn,.15):
            tongue = rounded([(-14,24),(14,24),(14,2),(6,-20),(-6,-20),(-14,2)],5,3)
            solid(tongue,-1.6,1.8,rim,.9)
            chips(tongue,1.8,18,steel,(.3,.9))
            turned(0,-8,[(7.4,1.6),(7.4,4),(6,5.6)],fitting,28); cap(0,-8,5.6,6.1,fitting,28)
            stroke(-5,-10,5,-6,5.75,1.6,shroud)
            rod((-18,24,1),(18,24,1),3.4,fitting,14)
        # Green sleeve and blue tie below the tongue.
        a = Vector((x+s*10,y-16,z-4))
        tube([a,a+Vector((s*8,-22,-14))],9,olive,16)
        tube([a+Vector((s*3,-3,-2)),a+Vector((s*5,-7,-5))],10,black_cloth,16)
    # Brown leather tab with crossed thread in the gap at the left.
    rows = strap([(-222,40,-706),(-226,18,-700),(-228,-8,-702),(-226,-34,-712)],32,leather,(1,.1,.5),n=5,dashes=())
    cross_patch(rows,2,13,30,None,1.9)
    rows = strap([(236,30,-712),(238,4,-704),(236,-24,-708),(232,-44,-718)],24,brown,(1,.1,-.4),n=5,dashes=(-.8,.8))


def patch(rows, i, j, w):
    """Dark lining sewn on with pale thread, a white tape at its edge."""
    strap([tuple(c+m*1.4) for c,_,m in rows[i:j+1]],w-6,leather,[tuple(u) for _,u,_ in rows[i:j+1]],n=1,thick=1.6,dashes=(),bend=.3,up=tuple(rows[i][2]))
    cross_patch(rows,i+1,j-1,w-8,None,3.1)
    k = (i+j)//2
    cross_patch(rows,i+1,k,w-8,None,3.2)
    cross_patch(rows,k,j-1,w-8,None,3.2)
    for e in (i,j):
        c,u,m = rows[e]
        tube([c+u*(q*(w-6)/2)+m*3 for q in (-1,-.5,0,.5,1)],1.1,white,6)


def side_frames():
    """Black plates, rails, rods and blocks that fill the gap between the seat and the consoles."""
    top = [(-190,-690),(-20,-690),(70,-684),(132,-664),(210,-634),(300,-600),(352,-578),(380,-590),(392,-640),(372,-760),(360,FLOOR+4),(-190,FLOOR+4)]
    for s in (-1,1):
        outline = rounded(top,16,3)
        prism(outline,s*243,6,casting,1.4)
        edge = [Vector((s*243,y,z)) for y,z in outline if z > -692]
        edge = sorted(edge,key=lambda p: p.y)
        tube(edge,3.2,rail,8)
        worn([p+Vector((-s*1.2,0,2.9)) for p in edge],44,rim,(.25,.7),(2,34))
        for y,z in ((-160,-706),(-90,-706),(-20,-706),(60,-702),(130,-684),(210,-652),(290,-622),(350,-606),(372,-650),(352,-720)):
            with local(s*240,y,z), local(0,0,0,-s*tau/4,'Y'):
                hexbolt(0,0,3.6,0)
            with local(s*246,y,z), local(0,0,0,s*tau/4,'Y'):
                rivet(0,0,0,3.4,fitting,2)
        # Channel: dark floor, a rail with screws, rods, a hose and wires.
        lo, hi = sorted((s*240,s*SIDE))
        quad([(lo,BACK,-778),(hi,BACK,-778),(hi,392,-778),(lo,392,-778)],shroud,(0,0,1))
        quad([(lo,392,-778),(hi,392,-778),(hi,392,FLOOR),(lo,392,FLOOR)],casting,(0,1,0))
        box(s*277,20,-700,12,740,20,rail,2)
        for i in range(14):
            small(s*277,-330+i*53,2.4,-700)
        worn([(s*271.4,-330,-700),(s*271.4,380,-700)],30,rim,(.25,.6),(3,30))
        rod((s*256,-330,-728),(s*256,384,-716),5.4,fitting,14)
        rod((s*264,-330,-742),(s*264,384,-734),4,steel,12)
        tube(arc([(s*252,-330,-752),(s*254,-160,-744),(s*250,0,-752),(s*254,180,-742),(s*252,380,-746)],5),4.4,rubber,9)
        for y in (-260,-150,-60,40,240,340):
            box(s*259,y,-712,24,16,34,casting,2); hexbolt(s*259,y,3.4,-712)
        for y in (180,300):
            rod((s*246,y,-676),(s*272,y,-676),5,steel,14); rod((s*256,y,-676),(s*262,y,-676),9,fitting,6)
        # Bent guard strip in front of the plate.
        prism(rounded([(352,-600),(396,-566),(408,-574),(404,-660),(384,-740),(360,-740)],7,3),s*266,5,casting,1.2)


@contextmanager
def arm(s, y0, y1):
    """Long black lever beside the thigh; gives half its length, in a frame on its upper face."""
    z = lambda y: -655+(y-y0)/(y1-y0)*27
    tip = atan2(27,y1-y0)
    with tilted(s*268,(y0+y1)/2,(z(y0)+z(y1))/2,0,tip):
        half = (y1-y0)/2/cos(tip)
        loft([[(x,y,h) for x,y in inset(pill(0,0,25,half*2,6,4),k)] for h,k in ((-24,1),(-22,0),(-1.6,0),(0,1.5))],casting,False)
        solid(pill(-s*14,-4,7,half*2-26,3,3),-20,-7,rail,1)
        edge = inset(ccw(pill(0,0,25,half*2,6,4)),.8)
        worn([(x,y,-.7) for x,y in edge+edge[:1]],60,rim,(.2,.6),(2,26))
        yield half


def arms():
    with arm(1,118,334) as half:
        # Pale button at the tip, then the yellow label with its hatched edges.
        turned(0,half-13,[(10.6,-.2),(10.4,1.6),(9.4,2.2)],rail,28)
        dome(0,half-13,1.4,8.6,8.6,6,white,28,7)
        a, b = -half+34, half-30
        solid(pill(0,(a+b)/2,20.4,b-a,1,2),0,.7,safety,.1)
        word = 'MANUAL SEPARATION'
        step = (b-a-8)/len(word)
        for i,c in enumerate(word):
            if c != ' ':
                say(0,b-4-step*(i+.5),c,5.6,.95,rubber)
        for s in (-1,1):
            for i in range(9):
                y = a+9+i*(b-a-14)/8
                quad([(s*10,y-3,.85),(s*10,y+3.4,.85),(s*7.4,y+1.2,.85),(s*7.4,y-5,.85)],rubber,(0,0,1))
        chips(pill(0,(a+b)/2,20.4,b-a,1,2),.75,20,rim,(.2,.8),(1,7))
        for y in (-half+10,-half+24):
            fast(0,y,3,.1)
        # Pin with its ring at the side of the arm.
        rod((-20,half-52,-9),(-12,half-52,-9),4.4,steel,14)
        tube([(-22,half-52+8*cos(t),-15+8*sin(t)) for t in [k*tau/24 for k in range(25)]],1,steel,6)
    with arm(-1,196,334) as half:
        # Striped block: supply handle with its two words.
        bar = rounded([(-9.4,-5),(9.4,-5),(9.4,5),(-9.4,5)],2.4,2)
        run = [(0,half-4,-3),(0,half-10,7),(0,half-24,13),(0,half-60,14),(0,half-88,13),(0,half-100,6),(0,half-106,-3)]
        sweep(arc(run,5),bar,(0,.1,1),((13,rubber),(13,safety)))
        with tilted(0,half-52,19.4,0,.0):
            solid(pill(0,0,19.4,50,1,2),-6,.4,safety,.2)
            for i,c in enumerate('IN'):
                say(0,18-i*7.4,c,5.2,.6,rubber)
            for i,c in enumerate('ON'):
                say(0,-7-i*7.4,c,5.2,.6,rubber)
            for y in (4,-24,24):
                solid(pill(0,y,19.4,3.4,.4,2),-.5,.62,rubber,.05)
        dome(0,-half+12,0,8,8,6,rim,24,6)
        for y in (-half+26,):
            fast(0,y,3,.1)


def sleeve():
    """Black cloth sleeve at the left with white thread, tied to a pale buckle."""
    run = [(-255,372,-566),(-252,344,-570),(-250,306,-582),(-252,268,-598),(-255,232,-618),(-258,204,-642)]
    w = 25
    rows = strap(run,w,black_cloth,(1,.1,-.25),n=8,thick=6,dashes=(-.9,.9),bend=2.4)
    for i in range(6,34):
        (c,u,m),(d,v,q) = rows[i], rows[i+1]
        seam_dash(c+u*((-.62 if i%2 else .1)*w/2)+m*5.6,d+v*((.1 if i%2 else -.62)*w/2)+q*5.6,None,m,white,1.3)
    tape = [tuple(c+m*4.6+u*(w*.22)) for c,u,m in rows[16:38]]
    strap(tape,8,white,tuple(rows[20][1]),n=1,thick=1.4,dashes=(-.6,.6),dash=rim,bend=.2)
    with tilted(-256,384,-562,.1,.5):
        hoop_solid(pill(0,0,28,24,5,4),pill(0,-1,18,13,3,4),5,white,1.4)


def works():
    """Machined blocks of the seat's release gear beside the left hip, and the harness reel at the right."""
    def block(x, y, z, w, l, h, coat=caps, r=2.4):
        solid(pill(x,y,w,l,r,2),z-h,z,coat,1.4)
        chips(inset(ccw(pill(x,y,w,l,r,2)),1),z,16,rim,(.2,.7),(2,14))
    s = -1
    block(-269,70,-648,24,50,60)
    for i in range(7): # Ribbed slide.
        solid(pill(-269,88-i*5,20,2.6,1,2),-649,-645.4,caps,.6)
    turned(-269,46,[(11,-648),(11,-641),(9.6,-639.4)],casting,28); cap(-269,46,-639.4,9.7,casting,28); small(-269,46,3,-639.6)
    block(-268,8,-638,27,56,64,casting,3)
    solid(pill(-268,12,20,34,3,3),-639,-630,caps,2)
    solid(pill(-268,16,14,16,2,2),-631,-628,wall,.8)
    for x,y in ((-279,32),(-257,32),(-279,-14),(-257,-14)):
        small(x,y,2.3,-638)
    block(-269,-52,-652,25,56,58)
    with tilted(-269,-52,-652,0,0):
        solid(pill(0,0,17,44,1.4,2),0,.8,wall,.2)
        with local(0,0,0,tau/4):
            say(0,3.4,'RELEASE UNIT',3,1,ink); say(0,-3,'TYPE 39',2.6,1,ink)
    for y in (-26,-78):
        small(-278,y,2.4,-652); small(-260,y,2.4,-652)
    rod((-280,-90,-664),(-280,104,-656),3.4,steel,12)
    tube(arc([(-262,-86,-664),(-254,-110,-668),(-256,-150,-690),(-260,-200,-716)],5),5,rubber,10)
    block(-268,-122,-660,24,50,60,casting)
    for y in (-104,-140):
        hexbolt(-268,y,4,-660)
    # Right: the reel's box, a yellow-banded cartridge and a pull lever.
    block(270,58,-690,22,40,40)
    block(270,-104,-664,23,70,60,casting,3)
    for y in (-78,-104,-130):
        small(270,y,2.6,-664)
    rod((262,-46,-676),(262,96,-668),7,casting,18); rod((262,60,-670),(262,72,-669.4),7.6,tag,18)
    with tilted(268,88,-672,0,.25):
        solid(rounded([(-7,-20),(7,-20),(9,20),(-9,20)],4,3),-3,3,rim,1.4)
        chips(rounded([(-7,-20),(7,-20),(9,20),(-9,20)],4,3),3,14)
        small(0,-12,2.4,3)


# --- Back, head box and rails -----------------------------------------------------------------------------------------------------------------------------
TIP = atan2(.22,1)


def lean(z):
    """Depth of the back at a height."""
    return -118-(z+690)*.22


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
        outline = dense(ccw(rounded(shape,r,4)),12)
        def top(u, v):
            tuck = sum(exp(-((v-t)/5)**2) for t in tucks)
            hollow = 6*exp(-(u/70)**2)
            return thick-hollow-5*tuck+noise.noise(Vector((u*.013,v*.012,z*.01)))*6+1.8*sin(v*.06+u*.02)*min(1,abs(u)/a*1.3)
        base = lambda u,v: 1
        quilt(outline,top,base,22,7,backrest,10)
        cord(outline,lambda u,v: 2.4,2.4,hem)
        line = inset(outline,7)
        stitches(line+line[:1],lambda u,v: raised(u,v,7,top,base,22)-.5,6,3.8,hem)
        for t in tucks:
            stitches([(-a+14,t),(a-14,t)],lambda u,v: top(u,v)+.5,6,3.8,hem)


def seat_back():
    slab_(0,-420,380,760,-4,46,casting,14)
    back_cushion(0,-500,360,392,40,24,(-70,64),34)
    # Two tubes of the catapult carry the seat; they show beside the cushion.
    for s in (-1,1):
        a, b = Vector((s*210,lean(-800)-40,-800)), Vector((s*210,lean(60)-40,60))
        rod(a,b,21,casting,24)
        for z in (-700,-560,-420,-280,-150,-20):
            p = a.lerp(b,(z+800)/860); d = (b-a).normalized()
            rod(p-d*9,p+d*9,23.6,rail,24); rod(p+d*9,p+d*11,22.4,steel,24)
        rod(b,b+(b-a).normalized()*10,17,fitting,28)
        rub_ = Vector((0,21,0))
        worn([a+rub_,b+rub_],46,rim,(.3,.8),(4,30))
        slab_(s*184,-440,16,620,8,26,rail,3)
        for z in range(-700,-160,60):
            with on_back(s*184,z,8):
                fast(0,0,3.6,-.2)
        tube(arc([(s*188,lean(-720)+13,-720),(s*187,lean(-560)+15,-560),(s*189,lean(-380)+13,-380),(s*182,lean(-250)+16,-250)],6),3.6,fitting,10)
        # Bolsters of dark hide at the hips, rubbed by the pilot's arms.
        with on_back(s*214,-590,26), local(0,0,0,s*.3,'Y'):
            outline = dense(ccw(pill(0,0,62,190,18,4)),12)
            quilt(outline,lambda u,v: 22+3*noise.noise(Vector((u*.04,v*.03,s*4))),lambda u,v: 0,16,0,pad,10)
            slab(outline,casting,0,22)
            cord(outline,lambda u,v: 1,2,black_cloth)
    # Board between the cushion and the head box.
    slab_(0,-262,330,70,14,30,casting,8)
    for x in (-140,-92,92,140):
        for z in (-282,-240):
            with on_back(x,z,14):
                fast(0,0,4,-.2)
    with on_back(0,-262,14):
        solid(pill(0,0,112,38,3,3),0,1.6,caps,.4)
        say(0,10,'PARACHUTE',3.8,1.8,safety); say(0,1,'CHECK PINS ARE STOWED',2.7,1.8,ink); say(0,-8,'BEFORE FLIGHT',2.7,1.8,ink)
        for u in (-52,52):
            rivet(u,-14,1.6,1.7,steel)


def cover_flap():
    """Olive cover with raised corners that folds from the back cushion over the hips."""
    outline = dense(closed([(-206,-56),(-188,-26),(-160,14),(-138,16),(-116,-8),(-66,-24),(0,-30),(66,-24),(116,-8),(138,18),(162,12),(190,-28),(206,-56),(110,-61),(0,-63),(-110,-61)],3),8)
    def top(x, y):
        k = abs(x)/200
        wing = 20*max(0,k-.5)*2-10*bump(abs(x),y,150,16,26)
        return -660+wing+(y+60)*-.18+noise.noise(Vector((x*.02,y*.04,3)))*5-2.2*fold(x,y,(-150,6),(-120,-50),5)-2.2*fold(x,y,(152,4),(118,-52),5)-1.6*fold(x,y,(-60,-30),(70,-56),5)
    low = lambda x,y: top(x,y)-9
    quilt(outline,top,low,9,0,canvas,6)
    skirt(outline,lambda x,y: low(x,y)+.3,22,canvas)
    cord(ccw(outline),lambda x,y: low(x,y)+1.2,2.2,canvas)
    line = inset(ccw(outline),5)
    stitches(line+line[:1],lambda x,y: raised(x,y,5,top,low,9)+.25,5,3.4,hem)
    over = lambda x,y: top(x,y)+.5
    for s in (-1,1):
        # Window edged with white thread, a tape through it, and white tabs beside it.
        frame = [(s*128-14,-43),(s*128+14,-43),(s*128+12,-26),(s*128-12,-26)]
        run = ccw(frame)
        stitches(run+run[:1],over,2.6,2.3,engraving,.9)
        for u in (-17,17): # Rows that hold the loop behind the window.
            stitches([(s*128+u*.8,-24),(s*128+u,-58)],over,2.6,2.3,engraving,.9)
        for u in (-22,22):
            x = s*128+u
            strap([(x-u*.1,-52,over(x,-52)),(x,-38,over(x,-38)+.8),(x+u*.12,-24,over(x,-24))],5.4,engraving,(1,u*.012,0),thick=1,dashes=(),n=4,bend=.3)
        rivet(s*188,-49,top(s*188,-49)+.6,4,fitting,2,14)
        rod((s*184,-66,-676),(s*200,-66,-676),4,steel,14)
    # Olive loop in the middle, at the edge of the dark gap behind.
    strap([(0,-54,-657),(0,-66,-655),(0,-76,-662),(0,-80,-684)],38,belt,(1,0,0),n=5,dashes=(-.8,.8),dash=hem)


def head_box():
    # Container of the parachute, its shoulders cut back.
    with on_back(0,-60,6):
        shell_ = rounded([(-160,-166),(160,-166),(160,40),(116,126),(-116,126),(-160,40)],16,4)
        solid(shell_,-120,0,casting,4)
        chips(inset(ccw(shell_),3),0,50,rim,(.4,1.2),(2,14))
        solid(rounded([(-146,-158),(146,-158),(146,-56),(-146,-56)],10,4),0,5,rail,1.6)
        for u in (-134,-66,0,66,134):
            for v in (-150,-64):
                fast(u,v,3.8,4.8)
        # Slots where the shoulder belts come out.
        for s in (-1,1):
            holed(pill(s*62,-106,80,34,6,4),[pill(s*62,-106,64,16,5,4)],fitting,8,4)
            solid(pill(s*62,-106,66,18,5,4),4.6,5.4,shroud,.2)
            for u in (-35,35):
                rivet(s*62+u,-106,8,2.2,steel)
            chips(pill(s*62,-106,80,34,6,4),8,10,rim)
        # Olive cover, laced down over press studs.
        solid(rounded([(-140,-50),(140,-50),(140,-6),(112,8),(-112,8),(-140,-6)],8,3),0,4,canvas,1.6)
        stitches([(-134,-44),(134,-44),(134,-9),(110,2),(-110,2),(-134,-9),(-134,-44)],lambda u,v: 4.2,5.6,3.4,hem)
        for i in range(9):
            u = -120+i*30
            turned(u,-27,[(6,4),(5.6,5.6),(4,6.4),(2.4,5.4)],fitting,16); cap(u,-27,5.4,2.6,rim,10)
        tube(arc([(-120+i*15,-27+(9 if i%2 else -9),6.4) for i in range(17)],3),1.3,brown,6)
    # Head pads: two cushions that hold the helmet, with tucks between.
    for s in (-1,1):
        with on_back(s*60,10,8), local(0,0,0,s*.16,'Y'):
            outline = ccw(pill(0,0,112,112,16,5))
            first = len(vertices)
            n, m = 20, 22
            def swell(u, v):
                k = sin(tau/4*min(1,(1-abs(u))/.34))*sin(tau/4*min(1,(1-abs(v))/.34))
                tuck = 3*exp(-((v-.36)/.05)**2)+3*exp(-((v+.36)/.05)**2)
                return 1+k*(30-tuck+noise.noise(Vector((u*3,v*3,s*5)))*3+noise.noise(Vector((u*9,v*9,s)))*.8)
            for j in range(m+1):
                for i in range(n+1):
                    u, v = i/n*2-1, j/m*2-1
                    vertices.append(frame_() @ Vector((u*56,v*56,swell(u,v))))
            for j in range(m):
                for i in range(n):
                    a = first+j*(n+1)+i
                    face((a,a+1,a+n+2,a+n+1),pad,True)
            tube([(u,v,2.4) for u,v in outline+outline[:1]],2.2,black_cloth,8)
            for t in (-.36,.36):
                stitches([(-46,t*56),(46,t*56)],lambda u,v: swell(u/56,v/56)+.4,5,3,rim)
    # Side plates with pockets, the folded airspeed arms, and the canisters below.
    for s in (-1,1):
        outline = [(-320,-226),(-222,-226),(-232,-120),(-270,-20),(-296,36),(-332,66),(-392,66),(-380,-226)]
        prism(rounded(outline,12,4),s*166,8,casting,1.4)
        for y,z,r in ((-272,-184,15),(-280,-134,15),(-292,-84,15),(-308,-34,14)):
            for way in (-1,1):
                with local(s*166+way*4,y,z), local(0,0,0,way*tau/4,'Y'):
                    turned(0,0,[(r+3,0),(r+2.4,1.7),(r,.2)],casting,20); cap(0,0,.3,r+.2,shroud,20)
        run = [Vector((s*166,y,z)) for y,z in rounded(outline,12,4)]
        k = next(i for i,p in enumerate(run) if p.y > -246 and p.z < -150)
        front = [p for p in run[k:]+run[:k] if p.y > -340 and p.z > -220]
        for u in (-3.2,3.2):
            worn([p+Vector((u,.4,0)) for p in front],26,steel,(.4,.9),(2,40))
        tube(arc([(s*170,-344,14),(s*198,-336,24),(s*211,-312,32),(s*214,-282,34)],6),8.4,rail,16)
        p = Vector((s*214,-282,34))
        rod(p,p+Vector((0,54,4)),10,rail,24,8.6); rod(p+Vector((0,54,4)),p+Vector((0,82,6)),6.4,fitting,20,4)
        rod(p+Vector((0,81.6,6)),p+Vector((0,82.4,6)),2.4,shroud,12)
        for q in (6,42):
            rod(p+Vector((0,q,.4)),p+Vector((0,q+5,.8)),11,fitting,24)
        with on_back(s*206,-190,16):
            solid(pill(0,0,48,122,8,4),-40,0,rail,2.4)
            solid(pill(0,0,34,104,5,3),0,1.6,caps,.6)
            solid(pill(0,28,26,30,2,2),1.4,2.2,white,.2)
            for v,word in ((37,'DROGUE'),(29,'UNIT'),(21,'LEFT' if s < 0 else 'RIGHT')):
                say(0,v,word,2.7,2.4,plate)
            for i in range(5):
                solid(pill(0,-8-i*8,24,3.4,1.4,2),1.4,3.2,casting,.6)
            for v in (-47,47):
                fast(0,v,3.2,1.5)
    # Top of the box: canopy breakers.
    for s in (-1,1):
        with local(s*104,lean(62)-44,60):
            loft([[(u*k,v*k,h) for u,v in pill(0,0,34,46,6,3)] for h,k in ((0,1),(20,.9),(46,.4),(50,.2))],rail,False)


def shoulder_belts():
    """Broad brown belts with an olive lining, out of the head box and down behind the flap."""
    for s in (-1,1):
        D = lean
        run = [(s*62,D(-166)+4,-164),(s*63,D(-180)+18,-176),(s*66,D(-230)+26,-230),(s*72,D(-290)+30,-290),(s*80,D(-350)+54,-350),(s*88,D(-430)+56,-430),(s*97,D(-510)+60,-510),(s*106,-76,-574),(s*111,-60,-612),(s*113,-55,-636),(s*113,-66,-656),(s*113,-80,-690)]
        rows = strap(run,56,brown,(1,0,0),up=(0,1,0),dashes=(-.86,.86),dash=black_cloth,n=6)
        strap([tuple(c-m*3) for c,_,m in rows[6:]],63,belt,(1,0,0),up=(0,1,0),n=1,thick=2.4,dashes=(-.93,.93),dash=hem,bend=.2)
        for i in (31,34):
            bar_tack(rows,i,56)
        strap([tuple(c+m*2) for c,_,m in rows[36:42]],58,leather,(1,0,0),up=(0,1,0),n=1,dashes=(),thick=1.6)
        cross_patch(rows,37,40,50,None,3.6)
        # Roller buckle, and a green loop for the parachute's riser beside it.
        with on_back(s*84,-392,60):
            hoop_solid(pill(0,0,74,46,8,4),pill(0,-2,58,26,4,4),7,fitting,1.8)
            rod((-32,2,3),(32,2,3),6,steel,20); chips(pill(0,0,74,46,8,4),3.2,14)
        run = [(s*118,D(-300)+38,-300),(s*126,D(-360)+48,-360),(s*132,D(-420)+46,-420),(s*130,D(-470)+44,-470)]
        rows = strap(run,30,belt,(1,0,s*.15),up=(0,1,0),n=6,dashes=(-.8,.8),dash=hem)
        cross_patch(rows,10,16,26)
        with on_back(s*131,-486,46):
            hoop_solid(pill(0,0,42,30,7,4),pill(0,2,30,15,4,4),6,fitting,1.6)
    tube(arc([(-62,lean(-396)+52,-398),(-40,lean(-426)+48,-430),(0,lean(-440)+46,-444),(40,lean(-428)+48,-432),(62,lean(-396)+52,-398)],8),3.4,black_cloth,10)


def bulkhead():
    """What closes the cockpit behind the seat, between the shelves of the side consoles."""
    a, top = SIDE, -290
    quad([(-a,BACK,FLOOR),(a,BACK,FLOOR),(a,BACK,top),(-a,BACK,top)],wall,(0,1,0))
    quad([(-a,BACK-10,FLOOR),(a,BACK-10,FLOOR),(a,BACK-10,top),(-a,BACK-10,top)],wall,(0,-1,0))
    quad([(-a,BACK,top),(a,BACK,top),(a,BACK-10,top),(-a,BACK-10,top)],wall,(0,0,1))
    for z in (-330,-470,-610):
        box(0,BACK+5,z,a*2-8,10,18,wall,1.5)
    for s in (-1,1):
        # Rails up which the seat runs, stiffeners, rivets, and the lines that climb to the head box.
        prism([(BACK,-900),(BACK+150,-900),(BACK+128,60),(BACK+60,84),(BACK,-240)],s*110,26,rail,2)
        for u in (-9,9):
            worn([(s*110+u,BACK+150,-900),(s*110+u,BACK+128,56)],26,rim,(.3,.8),(4,40))
        for x in (170,234,280):
            box(s*x,BACK+6,top-6,14,12,620,wall,1.5)
            for i in range(18):
                with local(s*x,BACK+12,-316-i*32), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
                    rivet(0,0,0,2.8,fitting if i%5 == 2 else rail)
        box(s*206,BACK+30,-356,52,46,96,caps,4)
        with local(s*206,BACK+53.4,-404), local(0,0,0,tau/2), local(0,0,0,tau/4,'X'):
            solid(pill(0,8,38,24,2,2),0,1,bright,.2)
            say(0,12,'SEAT POWER',3,1.2,plate); say(0,3,'28 V',3,1.2,plate)
            for u in (-20,20):
                for v in (-38,38):
                    fast(u,v,3,-.1)
        for k in range(4):
            x = s*(262-k*11)
            tube(arc([(x,-516+k*8,-800),(x-s*5,-500,-660),(x+s*3,-506,-520),(x-s*4,-486,-420),(s*(226-k*9),-420,-330)],5),5-k*.8,(rubber,brown,casting,rubber)[k],9)
        for z in (-580,-700):
            box(s*246,-508,z,46,26,8,fitting,1.5)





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


for draw in (floor_,under_panel,pedals,pedestal,stick,pan,cushions,back_pad,lap_belts,lobes,firing_handle,webbing_loops,side_frames,arms,sleeve,works,seat_back,cover_flap,head_box,shoulder_belts,bulkhead):
    before = sum(len(ids)-2 for ids in faces)
    draw()
    print('# %s: %d' % (draw.__name__,sum(len(ids)-2 for ids in faces)-before))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Gripen seat', str(Path(__file__).with_suffix('.glb')), 'Gripen', lit=True)

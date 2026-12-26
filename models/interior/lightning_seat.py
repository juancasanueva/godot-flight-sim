"""F-35 Lightning II ejection seat and what is around it: the floor, the bulkheads in front and behind,
the space under the display and the rudder pedals.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, exp, hypot, sin, tau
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

for coat,rgb in [(shell,'8a9297'),(rail,'34383b'),(rim,'62696d'),(plate,'3a3c3f'),(rubber,'2a2c2e'),(nickel,'b9bab7'),(grip,'3a3d40'),(safety,'cf9a1e'),(ink,'d9e0de'),(red,'b03a22'),(ivory,'aeb1ae')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '141516', .02, .95, .02)
engraving = paint('Engraving', 'b4b9bc', .0, .6)
cushion = paint('Satin nylon', '3a3c3e', .0, .8) # The name keeps the light of its folds in one piece.
cover = paint('Seat cover', '3a3c3e', .0, .85) # Same cloth, on the steep sides.
hem = paint('Cushion seam', '2b2d30', .0, .9)
black_cloth = paint('Cover seams', '2d2f32', .0, .9)
belt = paint('Blue webbing', '3d4348', .0, .7)
belt_pale = paint('Blue webbing', '41474c', .0, .65)
belt_dark = paint('Blue webbing', '393f43', .0, .75)
thread = paint('Trim', 'b9bcba', .0, .9)
cable = paint('Braided sleeve', '2c3a50', .0, .8)
ribbon_red = paint('Braided sleeve', '9c2b20', .0, .8)
casting = paint('Seat castings', '36393c', .3, .5)
gloss = paint('Black enamel', '2c2e30', .05, .3)
caps = paint('Legend caps', '2e3032', .0, .5)
cast_grey = paint('Phosphate', '737a7d', .3, .55)
fitting = paint('Brushed steel', '94989a', .5, .4)
bright = paint('Side panels', 'a4a9aa', .15, .5)
pale = paint('Side panels', '7d858a', .15, .5)
ground = paint('Floor', '4b5053', .1, .8)
scuff = paint('Floor', '585e61', .1, .75)
ground_low = paint('Floor', '33373a', .1, .85)
wall = paint('Inner wall', '2f3235', .1, .75)
buckle_grey = paint('Worn enamel', '5f6973', .1, .55)
primer = paint('Primer', '8a7a45', .05, .7)
bottle = paint('Cadmium', '59633a', .1, .5)
green = paint('Pane edge', '1f7a35', .0, .3)
red_knob = paint('Vermilion', '9e2c1f', .0, .3)
white = paint('White keys', 'cfd1cd', .0, .6)
brass = paint('Brass', '94703a', .6, .35)

FLOOR, FRONT, BACK, SIDE = -1050, 1120, -600, 300
dice = Random(35)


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
            p, d = a.lerp(b,(i+.1)/steps), (b-a).normalized()
            tube([p,p+d*step*.45],r,coat,sides)


def seam_dash(a, b, u, m, coat=None, w=.8):
    side = (b-a).normalized().cross(m)*(w/2)
    pts = [a-side,b-side,b+side,a+side]
    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(m) < 0:
        pts = pts[::-1]
    first = len(vertices)
    vertices.extend(frame_() @ p for p in pts)
    face(range(first,first+4),thread if coat is None else coat)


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
    pts, marks = [Vector((*p,0)) for p in run], [0]
    for a,b in zip(pts,pts[1:]):
        marks.append(marks[-1]+(b-a).length)
    def at(s):
        i = next((k for k in range(len(pts)-1) if marks[k+1] > s),len(pts)-2)
        p = pts[i].lerp(pts[i+1],min(1,(s-marks[i])/max(1e-6,marks[i+1]-marks[i])))
        return Vector((p.x,p.y,height(p.x,p.y)))
    for k in range(int(marks[-1]/step)):
        seam_dash(at(k*step),at(k*step+long_),None,Vector((0,0,1)),coat,w)


def dense(points, step=9):
    """The outline with no side longer than `step`."""
    out = []
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
        n = max(1,round(hypot(c-a,d-b)/step))
        out += [(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    return out


def quilt(outline, top, base, roll=16, seam=0, coat=None, step=7, lines=()):
    """Cover over foam. `top` is its height away from the edge, `base` the height of the edge. The
    triangles follow the seams in `lines`."""
    outline = ccw(outline)
    n, off = len(outline), border(outline)
    points, depths, sewn = [Vector(p) for p in outline], [0]*n, [0]*n
    ring = inset(outline,2.4)
    points += [Vector(p) for p in ring]; depths += [2.4]*n; sewn += [0]*n
    if seam:
        ring = inset(outline,seam)
        points += [Vector(p) for p in ring]; depths += [seam]*n; sewn += [2]*n
    sewn_down = [p for line in lines for p in line]
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    for j in range(int(low[1]/step)-1,int(high[1]/step)+2):
        for i in range(int(low[0]/step)-1,int(high[0]/step)+2):
            x, y = (i+(j%2)*.5)*step, j*step
            d = off(x,y)
            if d < 2.4+step*.4 or seam and abs(d-seam) < step*.4 or any(hypot(x-u,y-v) < step*.62 for u,v in sewn_down):
                continue
            points.append(Vector((x,y))); depths.append(d); sewn.append(0)
    edges = [(i,(i+1)%n) for i in range(n)]
    for line in lines:
        first = len(points)
        points += [Vector(p) for p in line]; depths += [max(0,off(*p)) for p in line]; sewn += [3]*len(line)
        edges += [(first+i,first+i+1) for i in range(len(line)-1)]
    if seam:
        edges += [(2*n+i,2*n+(i+1)%n) for i in range(n)]
    flat = geometry.delaunay_2d_cdt(points,edges,[],1,1e-4)
    first = len(vertices)
    for p,src in zip(flat[0],flat[3]):
        k = src[0] if src else 0
        d = depths[k] if src else max(0,off(p.x,p.y))
        z = raised(p.x,p.y,d,top,base,roll)
        if src and sewn[k] == 2:
            z -= 1.6
        elif src and sewn[k] == 3:
            z -= 3.4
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


def fold(x, y, a, b, r):
    """One along a line on the cloth, fading out to its sides and ends."""
    (u,v),(p,q) = a, b
    dx, dy = p-u, q-v
    t = ((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)
    if not -.2 < t < 1.2:
        return 0
    side = ((x-u)*dy-(y-v)*dx)/hypot(dx,dy)
    return exp(-(side/r)**2)*max(0,min(1,(t+.2)*4))*max(0,min(1,(1.2-t)*3))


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


def beside(s, x, y, z):
    """Frame on an upright plate beside the pilot that faces inboard: along the seat, up, and out of it."""
    return tilted(x,y,z,-s*tau/4,tau/4)


def ring(outline, r, z, coat, n=8):
    """Rolled edge along a closed outline."""
    tube([(u,v,z) for u,v in outline+outline[:1]],r,coat,n)


def web(points, w, across, up=(0,0,1), thick=2.4, rib=3.7, n=8, tones=None, bend=.8, wave=.9, seed=0, both=False, edges=True):
    """Ribbed webbing along a smooth path, streaked by wear. `across` is one direction, or one for each
    point. Each side has corners of its own, so that the light turns along the strap and not over its edges."""
    dark, mid, light = tones or (belt_dark,belt,belt_pale)
    path = arc([Vector(p) for p in points],n)
    if isinstance(across[0],(int,float)):
        ways = [Vector(across)]*len(path)
    else:
        ways = []
        for i in range(len(points)-1):
            ways += [Vector(across[i]).lerp(Vector(across[i+1]),j/n) for j in range(n)]
        ways.append(Vector(across[-1]))
    marks = [0]
    for a,b in zip(path,path[1:]):
        marks.append(marks[-1]+(b-a).length)
    count = max(4,round(marks[-1]/rib*2))
    line, k = [], 0
    for i in range(count+1):
        s = marks[-1]*i/count
        while k < len(path)-2 and marks[k+1] < s:
            k += 1
        t = (s-marks[k])/max(1e-6,marks[k+1]-marks[k])
        line.append((path[k].lerp(path[k+1],t),ways[k].lerp(ways[k+1],t),s))
    rows, sign = [], None
    for i,(p,u,s) in enumerate(line):
        along = (line[min(i+2,count)][0]-line[max(i-2,0)][0]).normalized()
        u = (u-along*u.dot(along)).normalized()
        m = along.cross(u)
        if sign is None:
            sign = 1 if m.dot(Vector(up)) > 0 else -1
        m = m*sign
        rows.append((p+m*(noise.noise(Vector((s*.028,seed,1)))*wave),u,m))
    def tone(i, a):
        s = line[i][2]
        # Rubbed threads run across the strap, one or two ribs wide.
        t = .7*noise.noise(Vector((s*.018,a*.5,seed+3)))+noise.noise(Vector((s*.47,a*.28,seed+7)))
        return light if t > .24 else dark if t < -.24 else mid
    def strip(lines, outward, step=1, ribbed=False, coat=None):
        first, k = len(vertices), len(lines)
        picked = list(range(0,count+1,step))
        if picked[-1] != count:
            picked.append(count)
        for i in picked:
            c,u,m = rows[i]
            h = .24*outward[1]*(1 if i%2 else -1) if ribbed else 0
            vertices.extend(frame_() @ (c+u*(a*w/2)+m*(b+(h if abs(a) < .93 else 0))) for a,b in lines)
        for q in range(len(picked)-1):
            for j in range(k-1):
                ids = [first+q*k+j,first+q*k+j+1,first+(q+1)*k+j+1,first+(q+1)*k+j]
                a, b, d = (vertices[ids[e]] for e in (0,1,3))
                c,u,m = rows[picked[q]]
                look = frame_().to_3x3() @ (m*outward[1]+u*outward[0])
                face(ids if (b-a).cross(d-a).dot(look) > 0 else ids[::-1],tone(picked[q],(lines[j][0]+lines[j+1][0])/2) if coat is None else coat,True)
    h = thick/2
    top = [(-.98,h-.2),(-.9,h+.1),(-.34,h+bend*.9),(.34,h+bend*.9),(.9,h+.1),(.98,h-.2)]
    strip(top,(0,1),1,True)
    if both:
        strip([(a,bend*1.2-b) for a,b in top],(0,-1),1,True)
    else:
        strip([(-.98,-h),(.98,-h)],(0,-1),5)
    strip([(-.98,-h),(-1,0),(-.98,h-.2)],(-1,0),3,coat=dark)
    strip([(.98,-h),(1,0),(.98,h-.2)],(1,0),3,coat=dark)
    if edges:
        for off in (-.86,.86):
            for i in range(0,count-2,4):
                (c,u,m), (d,v,q) = rows[i], rows[i+2]
                seam_dash(c+u*(off*w/2)+m*(h+.52),d+v*(off*w/2)+q*(h+.52),u,m,belt_pale,.7)
    return rows


def span(rows, a, b):
    """Part of a strap between two shares of its length."""
    n = len(rows)-1
    return rows[round(a*n):round(b*n)+1]


def over(rows, a, b, w, lift, coat, thick=1.8, every=3, **more):
    """Second layer on a strap: a keeper, a lining or a sewn end."""
    part_ = span(rows,a,b)
    part_ = part_[:-1:every]+part_[-1:]
    tones = (coat,coat,coat)
    return web([tuple(c+m*lift) for c,_,m in part_],w,[tuple(u) for _,u,_ in part_],tuple(part_[0][2]),n=2,thick=thick,tones=tones,wave=0,**more)


WIDE = {'I':.42,'J':.62,'L':.80,'E':.86,'F':.82,'M':1.26,'W':1.40,' ':.52,'N':1.08,'O':1.10,'G':1.08,'U':1.05}


def ring_word(word, r, middle, size, z, coat=ink, below=False):
    """Word around a middle; `middle` is its angle, clockwise from the top. `below` turns the feet outward."""
    steps = [WIDE.get(c,1)*size*.80 for c in word]
    way = -1 if below else 1
    s = -sum(steps)/2
    for c,step in zip(word,steps):
        a = middle+way*(s+step/2)/r
        s += step
        if c != ' ':
            with local(r*sin(a),r*cos(a),0,-a+(tau/2 if below else 0)):
                text(0,-size*.5,z,c,size,coat)


def letters_on(rows, word, start, size, coat, lift=1.6, side=1):
    """Letters printed along one side of a strap from a place in millimetres; gives where they end."""
    marks = [0]
    for (a,_,_),(b,_,_) in zip(rows,rows[1:]):
        marks.append(marks[-1]+(b-a).length)
    s = start
    for c in word:
        step = WIDE.get(c,1)*size*.86
        k = next((i for i in range(len(marks)-1) if marks[i+1] > s+step/2),None)
        s += step
        if k is None:
            return s
        if c == ' ':
            continue
        p,u,m = rows[k]
        d = (rows[min(k+2,len(rows)-1)][0]-rows[max(k-2,0)][0]).normalized()
        m = m*side
        up = m.cross(d).normalized()
        with laid(p+m*lift,d,up):
            text(0,-size*.5,0,c,size,coat)
    return s


@contextmanager
def laid(place, x, y):
    """Frame at a place from its first two directions."""
    base = tray_kit.frame
    x, y = Vector(x).normalized(), Vector(y).normalized()
    turn = Matrix((x,y,x.cross(y))).transposed().to_4x4()
    tray_kit.frame = base @ Matrix.Translation(Vector(place)) @ turn
    yield
    tray_kit.frame = base


def twisted(path, r, pick, n=20, pitch=34, step=1.7):
    """Rope-like bar whose stripes wind around it; `pick` gives the paint of a stripe and place."""
    path = [Vector(p) for p in path]
    marks = [0]
    for a,b in zip(path,path[1:]):
        marks.append(marks[-1]+(b-a).length)
    count = round(marks[-1]/step)
    line, k = [], 0
    for i in range(count+1):
        s = marks[-1]*i/count
        while k < len(path)-2 and marks[k+1] < s:
            k += 1
        line.append(path[k].lerp(path[k+1],(s-marks[k])/(marks[k+1]-marks[k])))
    first, u = len(vertices), None
    for i,p in enumerate(line):
        d = (line[min(i+1,count)]-line[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v, turn = d.cross(u), tau*marks[-1]*i/count/pitch
        for j in range(n):
            a = j*tau/n+turn
            # The tape stands a little higher than the bar.
            q = r+(.45 if j < n*.45 else 0)
            vertices.append(frame_() @ (p+(u*cos(a)+v*sin(a))*q))
    for i in range(count):
        for j in range(n):
            m = (j+1)%n
            face((first+i*n+j,first+i*n+m,first+(i+1)*n+m,first+(i+1)*n+j),pick(j/n,i/count),True)


def speckle(x0, x1, y0, y1, z, n, coats, r=(.5,3), streak=.4, way=tau/4, spread=.6, middle=None, inside=None, long_=(2,16)):
    """Scuffs and spots on a sheet, thicker around a middle when it is given. `inside` is the outline of
    a sheet that is not square."""
    off = border(inside) if inside else None
    for _ in range(n):
        if middle:
            x, y = dice.gauss(middle[0],middle[2]), dice.gauss(middle[1],middle[3])
        else:
            x, y = dice.uniform(x0,x1), dice.uniform(y0,y1)
        if not (x0 < x < x1 and y0 < y < y1) or off and off(x,y) < 4:
            continue
        coat = dice.choice(coats)
        if dice.random() < streak:
            t, l = dice.gauss(way,spread), long_[0]+(long_[1]-long_[0])*dice.random()**2
            u, v = max(x0,min(x1,x+l*cos(t))), max(y0,min(y1,y+l*sin(t)))
            if hypot(u-x,v-y) > 1 and not (off and off(u,v) < 2):
                stroke(x,y,u,v,z,dice.uniform(.15,.5),coat)
        else:
            flake(x,y,z,r[0]+(r[1]-r[0])*dice.random()**2.4,coat)


# --- Floor, bulkheads and what fills the space under the display ----------------------------------------------------
def floor_():
    quad([(-SIDE-3,BACK,FLOOR-3),(SIDE+3,BACK,FLOOR-3),(SIDE+3,FRONT,FLOOR-3),(-SIDE-3,FRONT,FLOOR-3)],shroud,(0,0,1))
    quad([(-SIDE-3,BACK-12,FLOOR-14),(SIDE+3,BACK-12,FLOOR-14),(SIDE+3,FRONT+12,FLOOR-14),(-SIDE-3,FRONT+12,FLOOR-14)],ground_low,(0,0,-1))
    # Sheets with open joints between them; a raised doubler where the heels rest.
    for x0,x1,y0,y1 in ((-300,-104,214,560),(-300,-104,563,1120),(104,300,214,560),(104,300,563,1120),(-101,101,214,486),(-101,101,489,1120),(-300,300,-600,211)):
        solid(pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,3,2),FLOOR-4,FLOOR,ground if y1 > 212 else ground_low,.8)
        if y1 < 212:
            continue
        for x in (x0+13,x1-13):
            for i in range(max(3,round((y1-y0)/52))):
                rivet(x,y0+22+i*(y1-y0-44)/max(2,round((y1-y0)/52)-1),FLOOR,3.1,dice.choice((ground,ground,rim)),.9,10)
        for i in range(3):
            rivet(x0+(x1-x0)*(i+1)/4,y1-12,FLOOR,3.1,ground,.9,10)
    for s in (-1,1):
        # Bend where the sheet runs up into the wall, with its row of rivets.
        rows, m = [], 9
        first = len(vertices)
        for y in (212,470,740,FRONT):
            for i in range(m+1):
                t = i/m*tau/4
                vertices.append(frame_() @ Vector((s*(SIDE-38+38*sin(t)),y,FLOOR+.4+38*(1-cos(t)))))
        for j in range(3):
            for i in range(m):
                a = first+j*(m+1)+i
                ids = (a,a+1,a+m+2,a+m+1)
                face(ids if s > 0 else ids[::-1],ground,True)
        for i in range(15):
            y = 236+i*60
            with tilted(s*(SIDE-37.4),y,FLOOR+.4):
                fast(-s*14,0,3.2,.1)
        # Heel plate with pressed ridges, polished by boots.
        solid(pill(s*204,664,150,176,7,3),FLOOR-1,FLOOR+2,ground,1)
        for i in range(9):
            solid(pill(s*204,596+i*17,126,6,2.8,2),FLOOR+1,FLOOR+3.6,ground,1)
            for _ in range(4):
                x, l = dice.gauss(s*204,30), dice.uniform(4,26)
                if abs(x-s*204)+l < 60:
                    stroke(x,596+i*17+dice.uniform(-1,1),x+l,596+i*17+dice.uniform(-1,1),FLOOR+3.7,dice.uniform(.3,1.1),dice.choice((scuff,scuff,rim)))
        for x in (-66,66):
            for y in (586,664,742):
                fast(s*204+x,y,3.4,FLOOR+1.9)
        worn([(s*204-74,577,FLOOR+1.8),(s*204+74,577,FLOOR+1.8)],22,fitting,(.3,.7),(3,24))
        speckle(s*204-72,s*204+72,580,748,FLOOR+2.1,150,(scuff,scuff,ground_low),(.6,4),.45,0,1.2)
        lo, hi = sorted((s*108,s*262))
        speckle(lo,hi,218,574,FLOOR+.12,260,(scuff,scuff,scuff,ground_low,ground_low),(.6,5.4),.4,middle=(s*190,440,60,110))
        # Primer that shows where the paint is worn through.
        for x,y in ((s*150,392),(s*214,300),(s*236,512),(s*138,540)):
            speckle(lo,hi,218,574,FLOOR+.2,26,(primer,),(.6,5),.12,middle=(x,y,17,13))
    speckle(-98,98,218,480,FLOOR+.12,120,(scuff,scuff,ground_low),(.6,5),.4)
    speckle(-98,98,218,480,FLOOR+.2,40,(primer,),(.6,4),.1,middle=(-52,392,16,16))
    # Pale tube that lies across from the foot of the pedestal to the seat.
    a, b = Vector((103,474,-1008)), Vector((66,216,-1008))
    way = (b-a).normalized()
    rod(a,b,14.5,pale,30)
    for q,l in ((0,13),(118,16),(236,12)):
        rod(a+way*q,a+way*(q+l),16.8,rim if q else fitting,30)
        rod(a+way*(q+l),a+way*(q+l+1.6),16,steel,30)
    for q in (62,190):
        p = a+way*q
        box(p.x,p.y,-1026,44,22,26,ground,3)
        for u in (-16,16):
            hexbolt(p.x+u,p.y,3,-1026)
    for _ in range(26):
        q, t = dice.uniform(14,250), dice.uniform(.2,2.6)
        side = way.cross(Vector((0,0,1)))
        c = side*cos(t)+Vector((0,0,1))*sin(t)
        tube([a+way*q+c*14.5,a+way*(q+dice.uniform(3,20))+c*14.5],dice.uniform(.15,.4),dice.choice((white,rim,ground_low)),5)
    # Blue-black braided leads across the floor, held by clips.
    for run in ([(-104,520,-960),(-108,496,-1022),(-98,450,-1045),(-66,372,-1045),(-34,300,-1045),(-12,240,-1040),(0,206,-1010)],
            [(118,560,-1000),(130,520,-1041),(134,452,-1045),(122,380,-1045),(130,300,-1045),(122,240,-1044),(104,206,-1020)]):
        run = arc(run,7)
        tube(run,3.6,cable,10)
        for i in range(2,len(run)-2,2):
            tube([run[i],run[i].lerp(run[i+1],.35)],3.95,belt_pale if i%4 else belt_dark,10)
        for i in (13,27):
            p = run[i]
            box(p.x,p.y,p.z+5,16,9,9,fitting,1.5)
            small(p.x+5.4,p.y,1.8,p.z+4.6)


def front_wall():
    """Bulkhead beyond the pedals with its stiffeners."""
    top = -400
    quad([(-SIDE-3,FRONT,FLOOR-4),(SIDE+3,FRONT,FLOOR-4),(SIDE+3,FRONT,top),(-SIDE-3,FRONT,top)],wall,(0,-1,0))
    quad([(-SIDE-3,FRONT+12,FLOOR-14),(SIDE+3,FRONT+12,FLOOR-14),(SIDE+3,FRONT+12,top+8),(-SIDE-3,FRONT+12,top+8)],wall,(0,1,0))
    for x in (-276,-226,-176,-128,-40,40,128,176,226,276):
        box(x,FRONT-7,top-6,12,14,650,wall,1.5)
        for i in range(12):
            with tilted(x,FRONT-14,-440-i*46,0,tau/4):
                rivet(0,0,0,3,rim if i%4 == 1 else casting)
    for z in (-560,-700,-860):
        box(0,FRONT-5,z,SIDE*2-4,10,18,casting,1)
    for s in (-1,1):
        with tilted(s*202,FRONT-14,-790,0,tau/4): # Access cover between the stiffeners.
            solid(pill(0,0,82,118,8,3),-4,3,casting,1.2)
            for u in (-34,34):
                for v in (-52,0,52):
                    fast(u,v,3.6,2.9)
        for k,(coat,r) in enumerate(((rubber,7),(casting,4.6),(cable,3.8),(rubber,3.4))):
            x = s*(262-k*15)
            tube(arc([(x,1092,-430),(x-s*4,1086-k*4,-560),(x+s*5,1090,-700),(x-s*2,1080,-880),(x,1088,FLOOR+2)],5),r,coat,10)
            for z in (-520,-640,-780):
                box(x,1096,z-k*.4,r*3,18,7,fitting if k%2 else casting,1.5)


def under_panel():
    """Dark structure, ducts, hoses and wiring that close the space below the display."""
    top, near = -437, 634
    quad([(-SIDE-3,near,top),(SIDE+3,near,top),(SIDE+3,FRONT,top),(-SIDE-3,FRONT,top)],wall,(0,0,-1))
    quad([(-SIDE-3,near,top+8),(SIDE+3,near,top+8),(SIDE+3,FRONT+12,top+8),(-SIDE-3,FRONT+12,top+8)],wall,(0,0,1))
    quad([(-SIDE-3,near,top),(SIDE+3,near,top),(SIDE+3,near,top+8),(-SIDE-3,near,top+8)],wall,(0,-1,0))
    for s in (-1,1):
        a, b = sorted((s*114,s*294))
        m, w = (a+b)/2, b-a
        # Beam across the well with flanges, rivets and holes.
        with tilted(m,900,-588,0,tau/4):
            holes = [[(u+15*cos(k*tau/20),2+15*sin(k*tau/20)) for k in range(20)] for u in (-64,-22,22,64)]
            holed(pill(0,0,w,74,3,2),holes,casting,0,4,wall)
            for h in holes:
                ring(h,2,.4,casting,6)
            solid(pill(0,-36,w,9,1,2),-10,9,casting,.8)
            solid(pill(0,36,w,9,1,2),-10,9,wall,.8)
            for i in range(11):
                for v in (-26,27):
                    rivet(-w/2+10+i*(w-20)/10,v,.2,2.3,rim if i%3 == 0 else wall)
        for x in (a+20,b-22):
            rib(s,x,690,896,top,92,casting if x*s > 200 else wall)
        # Conditioned air: a fat ribbed hose into its clamp.
        run = [(s*122,700,-470),(s*158,724,-494),(s*202,772,-508),(s*236,840,-508),(s*252,940,-512),(s*254,FRONT-6,-520)]
        corrugated(run,24,rubber,4,8,12)
        for k in (5,13):
            p = arc(run,4)
            tube([p[k].lerp(p[k+1],.17),p[k].lerp(p[k+1],.52)],26,fitting,20)
        tube(arc([(s*288,664,-470),(s*276,740,-530),(s*246,820,-556),(s*178,860,-552),(s*118,846,-540)],6),13,casting,14)
        # Looms with lacing, sagging between clips.
        for k,(coat,r) in enumerate(((rubber,7),(caps,5),(cable,3.6),(rubber,4.2),(casting,2.6),(cable,3.4),(caps,3))):
            y, z = 668+k*13, -494-(k%3)*11
            run = arc([(s*108,y,z+14),(s*148,y+6,z-10-k*2),(s*204,y-2,z-14+k),(s*252,y+4,z-4),(s*298,y,z+16)],6)
            tube(run,r,coat,10)
            if r > 4:
                for p,q in zip(run[2::3],run[3::3]):
                    tube([p,p.lerp(q,.25)],r+.7,belt_pale if k == 0 else black_cloth,10)
        for x in (s*148,s*204,s*258):
            tube(bent([(x,654,-470),(x,654,-528),(x,756,-528),(x,756,-470)],10,3),2.6,rim,8)
        # Black boxes on the beam with plugs and plates.
        box(s*206,876,-628,74,40,64,caps,4)
        for u in (-22,0,22):
            rod((s*206+u,858,-650),(s*206+u,834,-650),7.4,rim,16)
            rod((s*206+u,834,-650),(s*206+u,822,-652),5.6,rubber,12)
            tube(arc([(s*206+u,824,-652),(s*206+u,800,-664),(s*206+u*1.6,820,-700),(s*206+u*2,900,-740),(s*206+u*2,1040,-770)],5),3.2,rubber,8)
        with tilted(s*206,855.6,-676,0,tau/4):
            solid(pill(0,0,46,13,1,2),0,1,pale,.2)
            say(0,0,'YAW UNIT',3.2,1.2,plate)
        box(s*254,742,-476,58,86,46,caps,4)
        for v in (712,742,772):
            rod((s*224,v,-500),(s*204,v,-502),6,rim,14)
            tube(arc([(s*206,v,-502),(s*184,v+4,-512),(s*162,v+18,-532),(s*146,v+50,-560)],4),2.8,cable if v == 742 else rubber,8)


# --- Rudder pedals -------------------------------------------------------------------------------------------------------
def pedals():
    """Cast plates with three tall openings and a ribbed bar for the toes."""
    y0, z0, y1, z1 = 797, -917, 850, -776 # Lower and upper edge.
    half, tip = hypot(y1-y0,z1-z0)/2, atan2(z1-z0,y1-y0)
    metal = cast_grey
    for s in (-1,1):
        x = s*207
        with tilted(x,(y0+y1)/2,(z0+z1)/2,-s*.10,tip):
            w = 118
            outline = rounded([(-w/2-3,-half),(w/2+3,-half),(w/2,half),(-w/2,half)],9,4)
            tall = 26
            holes = [rounded([(u-a,-half+tall+17),(u+a,-half+tall+17),(u+b,half-12),(u-b,half-12)],9,4) for u,a,b in ((-39,13.6,12.4),(0,18,17),(39,13.6,12.4))]
            holed(outline,holes,metal,0,13,casting)
            ring(ccw(outline),1.9,-1.2,metal)
            for h in holes:
                ring(ccw(h),1.7,-.7,metal)
                worn([(u,v,1) for u,v in h+h[:1]],12,fitting,(.2,.55),(2,16))
            # Ribs along the bars between the openings.
            for u in (-21.6,21.6):
                solid(pill(u,17,3.6,half*2-66,2,3),-1,2.4,metal,1.1)
            # The toe bar: a thick lip with seven ridges, polished by the soles.
            solid(rounded([(-w/2-4,-half-3),(w/2+4,-half-3),(w/2+3,-half+tall+9),(-w/2-3,-half+tall+9)],3,3),-15,3.4,metal,1.6)
            for i in range(7):
                v = -half+1+i*4.9
                solid(pill(0,v,w,2.9,.8,1),3,6,metal,.7)
                quad([(-w/2,v+1.6,3.45),(w/2,v+1.6,3.45),(w/2,v+3.3,3.45),(-w/2,v+3.3,3.45)],ground_low,(0,0,1))
                for _ in range(6):
                    u, l = dice.gauss(0,30), dice.uniform(3,24)
                    if abs(u) < 54:
                        stroke(max(-57,u-l/2),v+dice.uniform(-.4,.4),min(57,u+l/2),v+dice.uniform(-.4,.4),6.1,dice.uniform(.2,.8),dice.choice((pale,pale,fitting,ground_low)))
            for u in (-50,50):
                fast(u,-half+tall+6,2.9,3.4)
            for _ in range(16): # Yellowish primer where the paint is gone.
                flake(dice.gauss(s*26,16),-half+dice.uniform(2,30),6.15,dice.uniform(.4,1.7),primer)
            for _ in range(20):
                u = dice.choice((-56,-21.6,21.6,56))
                v = dice.uniform(-half+38,half-5)
                flake(u+dice.uniform(-2,2),v,.25 if abs(u) > 40 else 2.5,dice.uniform(.3,1.4),dice.choice((fitting,ground_low,primer)))
            chips(ccw(outline),.1,34,fitting,(.3,.9),(2,18))
            # Web and hub behind the plate.
            for u in (-46,46):
                solid(pill(u,-10,9,half*2-34,3,2),-46,-12,casting,1)
        # Arms down to the cross shaft, which ends in the pedestal.
        for u in (-44,44):
            tube(arc([(x+u,846,-812),(x+u,862,-860),(x+u,872,-930),(x+u,880,-985)],5),8.4,casting,14)
            rod((x+u-9,880,-985),(x+u+9,880,-985),19,rim,24)
        rod((s*96,880,-985),(s*296,880,-985),12.5,casting,24)
        for u in (126,204,284):
            box(s*u,882,-966,15,48,84,ground_low,3)
            hexbolt(s*u,868,3.4,-966); hexbolt(s*u,896,3.4,-966)
        rod((s*96,842,-886),(s*160,842,-884),10,rim,20) # Link to the pedestal.
        rod((s*118,842,-886),(s*130,842,-886),12.6,fitting,20)
        tube(arc([(x-30,852,-880),(x-22,900,-860),(x-26,980,-850),(x-20,FRONT-6,-846)],5),5.4,fitting,12)
        tube(arc([(x+20,850,-830),(x+34,890,-880),(x+20,930,-990),(x+44,1000,FLOOR+6)],6),4.2,rubber,10)


# --- Seat cushions ---------------------------------------------------------------------------------------------------------
# Two thigh cushions, seen from above, with the gap for the firing handle between their front ends.
THIGHS = [dense(ccw(rounded([(-206,-112),(9,-112),(9,104),(-14,140),(-32,176),(-37,214),(-66,246),(-168,248),(-206,204)],24,6)),8),
    dense(ccw(rounded([(13,-112),(221,-112),(221,204),(186,248),(114,246),(86,214),(81,176),(62,140),(13,104)],24,6)),8)]
CREASES = [((-186,30),(-120,58),8,2.4),((-176,86),(-96,70),7,1.8),((-60,10),(-20,46),8,2.2),((-196,150),(-150,132),6,1.4),((-92,196),(-60,150),7,1.6),((-130,-10),(-60,-34),9,2.4),
    ((196,26),(130,52),8,2.4),((186,96),(120,76),7,1.6),((70,6),(30,40),8,2),((206,156),(160,136),6,1.4),((112,200),(98,150),6,1.5),((150,-16),(70,-34),9,2.2)]
DEEP = 30 # Of the rounded edge of the cushions.


def seat_top(x, y):
    slope = -692+72*max(0,min(1,(y+20)/262))**1.12
    u = (x+99)/104 if x < 11 else (x-117)/104
    crown = 9*max(0,1-u*u)
    front = -9*max(0,(y-204)/44)**2
    slack = noise.noise(Vector((x*.012,y*.013,4)))*4+noise.noise(Vector((x*.034,y*.03,9)))*2.2+noise.noise(Vector((x*.07,y*.05,1)))*.9
    return slope+crown-9+front+slack-sum(d*fold(x,y,a,b,r) for a,b,r,d in CREASES)*1.7


def seat_low(x, y):
    return seat_top(x,y)-DEEP


BORDERS = [border(o) for o in THIGHS]


def resting(x, y):
    """Height of the cover at any place of the seat."""
    d = max(b(x,y) for b in BORDERS)
    return raised(x,y,d,seat_top,seat_low,26) if d > 0 else -708 if y > 100 else -690


def cushions():
    for i,outline in enumerate(THIGHS):
        quilt(outline,seat_top,seat_low,26,21,None,6.5)
        height = lambda x,y,d=21: raised(x,y,d,seat_top,seat_low,26)
        line = inset(outline,21)
        stitches(line+line[:1],lambda x,y: height(x,y)+.35,7.2,4.4,None,.9)
        # Steep sides, the welt around them, and the shell of ribbed black resin below.
        skirt(outline,seat_low,34,cover)
        cord(outline,lambda x,y: seat_low(x,y)-1,1.7,hem)
        cord(outline,lambda x,y: seat_low(x,y)-33,2.2,hem)
        line = inset(outline,-.5)
        stitches(line+line[:1],lambda x,y: seat_low(x,y)-28,7.2,4.4,None,.9)
        under = inset(outline,3)
        ribs(under,lambda x,y: seat_low(x,y)-34,5,5,caps)
        skirt(under,lambda x,y: seat_low(x,y)-58,10,casting)


def ribs(outline, height, count, pitch, coat):
    """Upright band with rolled ridges along it."""
    rows = [(k*pitch+t*pitch,h) for k in range(count) for t,h in ((0,0),(.2,1.7),(.5,2.3),(.8,1.7))]
    n, first = len(outline), len(vertices)
    for d,h in rows:
        vertices.extend(frame_() @ Vector((x,y,height(x,y)-d)) for x,y in inset(outline,-h))
    for k in range(len(rows)-1):
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+(k+1)*n+i,first+(k+1)*n+j,first+k*n+j),coat,True)


def pan():
    """Bucket that carries the cushions."""
    quad([(-222,-190,-744),(222,-190,-744),(222,196,-744),(-222,196,-744)],shroud,(0,0,1))
    for s in (-1,1):
        quad([(s*220,-190,-716),(s*220,206,-690),(s*220,206,FLOOR),(s*220,-190,FLOOR)],casting,(s,0,0))
    quad([(-222,206,-690),(222,206,-690),(222,206,FLOOR),(-222,206,FLOOR)],casting,(0,1,0))
    for x in (-180,-90,120,190):
        box(x,209,-742,14,8,300,rail,1.5)


def firing_handle():
    """Black and yellow loop in its block, with a printed plate ahead of it."""
    X = 27
    # Plate toward the feet: it hangs from the block and carries the words.
    outline = rounded([(X-46,198),(X+46,198),(X+46,276),(X+28,300),(X-28,300),(X-46,276)],9,4)
    with tilted(0,196,-692,0,-.16), local(0,-196,0):
        solid(outline,-7,0,caps,1.6)
        chips(inset(ccw(outline),1.4),0,40,fitting,(.25,.8),(2,14))
        say(X,280,'PULL TO EJECT',6.2,.35,ink)
        say(X,270,'BOTH HANDS - HEAD BACK',2.8,.35,ink)
        for u in (-38,38):
            fast(X+u,234,3.2,0)
        speckle(X-42,X+42,202,292,.2,60,(rail,rail,rim),(.3,1.4),.5,inside=ccw(outline))
    # Block, stepped, with a clamp bolt in its side.
    def lump(x, y, w, h, low, high, coat, r=4, edge=1.8, n=24):
        solid(pill(x,y,w,h,r,3),low,high,coat,edge)
        chips(inset(ccw(pill(x,y,w,h,r,3)),edge*.8),high-.2,n,fitting,(.25,.8),(2,12))
    lump(X,184,98,50,-760,-690,casting,5)
    lump(X,182,90,40,-692,-664,gloss)
    lump(X,180,82,29,-666,-655,casting,3)
    solid(pill(X,205,34,10,2,2),-692,-672,caps,1.4)
    for s in (-1,1):
        with tilted(X+s*45,182,-678,s*tau/4,tau/4):
            turned(0,0,[(8,-.5),(8,1.6),(6.8,2.4)],rail,24); cap(0,0,2.4,6.9,fitting,22); cap(0,0,2.55,3.6,shroud,6)
        turned(X+s*25,180,[(8.6,-656),(8.6,-650),(7.6,-647),(5.4,-646)],rail,24)
        small(X+s*37,171,2.1,-655)
        small(X+s*37,189,2.1,-655)
    # The loop leans a little away from the pilot; its tape is worn where hands go.
    half = [(-25,0,-660),(-25.6,0,-644),(-29,2,-624),(-35,5,-606),(-39.4,8,-588),(-36,12,-572),(-24,15,-562),(-10,16.6,-558.6),(0,17,-558)]
    path = arc([(X+x,180+y,z) for x,y,z in half+[(-x,y,z) for x,y,z in half[-2::-1]]],7)
    def tape(a, t):
        high = 1-abs(t-.5)*2 # One at the top.
        if a > .45:
            return rubber
        worn_ = noise.noise(Vector((a*4.5,t*26,2)))+.35*noise.noise(Vector((a*19,t*110,5)))
        return primer if worn_ > .24-.1*(1-high) else rubber if worn_ < -.34+.34*(1-high) else safety
    twisted(path,6,tape,22,33,1.5)
    worn([p+Vector((0,-6.3,1)) for p in path[14:-14]],30,rim,(.2,.5),(1.5,8))
    # Leather-dark sleeve at each foot.
    for p,q in ((path[0],path[8]),(path[-1],path[-9])):
        tube([p,p.lerp(q,.6),q],7.3,rubber,18)


# --- Harness --------------------------------------------------------------------------------------------------------------------
def frame_buckle(place, x, y, w=62, h=40, coat=bright, bar=7):
    """Pale steel frame that joins two straps; the rounded slot leaves room for the webbing."""
    with laid(place,x,y):
        outer = pill(0,0,w,h,7,4)
        inner = pill(0,0,w-bar*2,h-bar*2.1,4,4)
        hoop_solid(outer,inner,4.6,coat,1.4)
        chips(ccw(outer),2.3,16,fitting,(.25,.7),(2,12))
        rod((-w/2+3,h/2-bar*.6,2.6),(w/2-3,h/2-bar*.6,2.6),2.4,fitting,12)


def release():
    """Round buckle that lets go of all straps."""
    with tilted(21,86,-637,.02,.27,.03):
        # Body below the wheel and the lug that leads to the lower strap.
        loft([oval(0,0,z,r,r,48) for z,r in ((-20,36),(-18,40),(-7,42),(-5,41))],rail)
        solid(rounded([(-23,20),(23,20),(20,64),(-20,64)],5,3),-17,-3,buckle_grey,2)
        chips(inset(ccw(rounded([(-23,20),(23,20),(20,64),(-20,64)],5,3)),1.8),-3,22,fitting,(.3,.8),(2,12))
        solid(pill(0,54,30,8,2,2),-4,-2.4,shroud,.2)
        for a in (2.35,-2.35,.95,-.95):
            with local(0,0,0,a):
                solid(pill(0,45,22,18,4,3),-16,-8,fitting,1.4)
        # Wheel with twelve hollows in its rim, the face a little dished.
        n = 144
        def rim_(k):
            return [((47.5-3.1*max(0,cos(12*i*tau/n))**1.4)*k*cos(i*tau/n),(47.5-3.1*max(0,cos(12*i*tau/n))**1.4)*k*sin(i*tau/n)) for i in range(n)]
        loft([[(x,y,z) for x,y in rim_(k)] for z,k in ((-6,.955),(-5,.98),(3.4,1),(5,.985),(6,.945),(6.2,.9),(5.7,.6),(5.6,.3))],buckle_grey)
        edge = [(x,y,5.3) for x,y in rim_(.978)]
        worn(edge+edge[:1],110,fitting,(.25,.7),(1.5,9))
        # The middle button in its rings.
        turned(0,0,[(15,5.6),(14.6,6.5),(13.2,6.7),(12.6,5.4)],fitting,40)
        cap(0,0,5.75,12.8,shroud,32)
        turned(0,0,[(10.6,5.7),(10.6,8),(9.6,8.8),(6.4,8.9),(5.8,8.2)],buckle_grey,36)
        cap(0,0,8.25,6,rail,24)
        turned(0,0,[(4,8.2),(3.6,9),(1.8,9.1),(1.4,8.5)],fitting,20); cap(0,0,8.6,1.6,shroud,10)
        ring_word('PUSH BUTTON',32.6,0,8.6,6.35,ink)
        ring_word('AND',23.4,tau/2,8.2,6.35,ink,True)
        ring_word('TURN TO RELEASE',37,tau/2,8.6,6.35,ink,True)
        for _ in range(120): # Fine wear of the printed face.
            a, r = dice.uniform(0,tau), 46*dice.random()**.6
            if r > 16:
                x, y = r*cos(a), r*sin(a)
                if dice.random() < .5:
                    flake(x,y,6.3,dice.uniform(.2,.8),dice.choice((rim,fitting,rail)))
                else:
                    t, l = dice.uniform(0,tau), dice.uniform(1,7)
                    u, v = x+l*cos(t), y+l*sin(t)
                    if 16 < hypot(u,v) < 43:
                        stroke(x,y,u,v,6.3,dice.uniform(.1,.35),dice.choice((rim,fitting,rail)))


def lap(x, y, h):
    """Place of a strap whose middle is `h` above the cushions."""
    return x, y, max(resting(x+u,y+v) for u in (-9,0,9) for v in (-9,0,9))+h


def lap_straps():
    """Straps that stand on their edge around the thighs, from the buckle to the sides of the seat."""
    w = 45
    left = [lap(-6,46,9),lap(-34,62,9),lap(-47,96,11),lap(-47,136,16),lap(-52,172,21),lap(-70,200,24),(-101,215,lap(-101,208,24)[2]),lap(-132,203,23),lap(-153,172,20),lap(-166,128,16),lap(-178,78,13),lap(-191,28,11),lap(-204,-18,8),(-216,-60,-694),(-224,-104,-716)]
    ways = [(.55,.8,-.15),(.9,.4,-.2),(1,.1,-.28),(.9,.05,-.5),(.72,.18,-.8),(.38,.42,-1),(-.1,.5,-1),(-.5,.3,-.95),(-.85,.12,-.72),(-1,.1,-.42),(-1,.18,-.3),(-1,.2,-.3),(-1,.25,-.42),(-1,.3,-.6),(-1,.3,-.7)]
    rows = web(left,w,ways,(0,0,1),n=8,both=True,seed=3,wave=1.6)
    over(rows,.02,.10,w+2.4,1.5,black_cloth)
    right = [lap(47,50,9),lap(76,62,9),lap(98,92,11),lap(108,130,16),lap(116,166,21),lap(134,193,24),(161,205,lap(161,199,24)[2]),lap(188,192,22),lap(202,158,18),lap(207,112,14),lap(210,62,11),lap(213,12,8),(222,-32,-692),(230,-80,-716)]
    ways = [(-.4,.9,-.15),(-.6,.8,-.2),(-.9,.45,-.28),(-1,.2,-.5),(-.8,.15,-.8),(-.42,.4,-1),(.1,.5,-1),(.55,.25,-.95),(.88,.05,-.7),(1,.05,-.45),(1,.1,-.4),(1,.15,-.4),(1,.2,-.55),(1,.25,-.7)]
    rows = web(right,w,ways,(0,0,1),n=8,both=True,seed=8,wave=1.6)
    over(rows,.02,.10,w+2.4,1.5,black_cloth)
    # Lower strap from the block of the handle, doubled and loose.
    web([(26,164,-676),(26,158,-662),(25,146,-660),(24,130,-655),(23,118,-650)],50,(1,0,0),n=8,seed=12,tones=(hem,black_cloth,belt_dark))
    web([(26,160,-672),(27,152,-656),(26,140,-652),(25,126,-652),(24,112,-657)],44,(1,.05,.05),n=8,seed=15)


# --- Back, head box and rails ---------------------------------------------------------------------------------------------------------
LEAN = .29
TIP = atan2(LEAN,1)
ORIGIN = Vector((0,-176,-500))
UP, OUT = Vector((0,-sin(TIP),cos(TIP))), Vector((0,cos(TIP),sin(TIP)))


def on_back(x=0, v=0, h=0):
    """Frame on the back of the seat, seen by who looks aft: its first axis points left."""
    return laid(ORIGIN+Vector((x,0,0))+UP*v+OUT*h,(-1,0,0),UP)


def back_at(x, v, h):
    """Place at a height along the back, `h` before its board."""
    return tuple(ORIGIN+Vector((x,0,0))+UP*v+OUT*h)


UPPER = dense(ccw(rounded([(-150,118),(150,118),(196,176),(198,312),(150,398),(-150,398),(-198,312),(-196,176)],46,6)),9)
LOWER = dense(ccw(rounded([(-152,-206),(152,-206),(176,-120),(174,70),(150,176),(96,212),(-96,212),(-150,176),(-174,70),(-176,-120)],36,6)),9)
# Seam of each side bolster, from the edge of the cushion down to the hips.
BOLSTER = [(173,24),(146,18),(120,-6),(105,-52),(100,-110),(102,-170),(106,-194)]


def upper_top(u, v):
    slack = noise.noise(Vector((u*.013,v*.012,21)))*5+noise.noise(Vector((u*.04,v*.035,5)))*2.4+noise.noise(Vector((u*.08,v*.06,3)))*.9
    return 34-6*exp(-(u/70)**2)+slack


def lower_top(u, v):
    a = abs(u)
    seam_ = max(fold(a,v,p,q,11) for p,q in zip(BOLSTER,BOLSTER[1:]))
    bolster = 17*max(0,min(1,(a-104)/26))*max(0,min(1,(34-v)/60))
    slack = noise.noise(Vector((u*.012,v*.011,33)))*6+noise.noise(Vector((u*.035,v*.03,8)))*2.6+noise.noise(Vector((u*.08,v*.05,3)))*.9
    pulled = 2.4*fold(u,v,(-70,-150),(40,-176),9)+2*fold(u,v,(60,-120),(-30,-140),8)+1.6*fold(u,v,(-80,-60),(-30,-90),8)
    return 57-10*exp(-(u/62)**2)+bolster+slack-5*seam_-1.6*pulled


def back_top(x, v):
    """Height of the back cushions before their board, the highest below a strap."""
    return max(swell(x+a,v+b) for a in (-20,0,20) for b in (-9,0,9))


def swell(x, v):
    d = LOWER_IN(-x,v)
    e = UPPER_IN(-x,v)
    return max(raised(-x,v,d,lower_top,lambda *_: 26,24) if d > 0 else 0, raised(-x,v,e,upper_top,lambda *_: 6,24) if e > 0 else 0)


LOWER_IN, UPPER_IN = border(LOWER), border(UPPER)
WELTS = [[(p.x,p.y) for p in arc([(s*u,v,0) for u,v in BOLSTER[1:-1]],5)] for s in (-1,1)]


def back_cushions():
    with on_back():
        for outline,top,low,deep,lines in ((UPPER,upper_top,6,20,()),(LOWER,lower_top,26,34,WELTS)):
            base = lambda u,v: low
            quilt(outline,top,base,24,16,None,8,lines)
            skirt(outline,lambda u,v: low,deep,cover)
            cord(outline,lambda u,v: low-1,1.8,hem)
            for d in (13.4,18.8): # Twin rows of white thread along the welted seam.
                line = inset(outline,d)
                stitches(line+line[:1],lambda u,v: raised(u,v,d,top,base,24)+.6,7,4.4,None,.9)
        for s in (-1,1):
            for d in (-6,6):
                run = [(p.x,p.y) for p in arc([(s*(u+d*.8),v+d*.6,0) for u,v in BOLSTER[1:-1]],5)]
                stitches(run,lambda u,v: lower_top(u,v)+.5,7,4.4,None,.9)
        # Board behind them.
        solid(rounded([(-190,-230),(190,-230),(206,120),(206,410),(-206,410),(-206,120)],20,4),-30,1,casting,2)
        # Upright behind the shoulders, with the slots of the straps.
        solid(pill(0,440,404,130,4,3),-80,-34,casting,2)
        for s in (-1,1):
            holed(pill(s*70,452,84,30,8,4),[pill(s*70,452,68,17,6,4)],rail,-30,4)
            solid(pill(s*70,452,70,19,6,4),-34,-33,shroud,.2)
            for u in (-37,37):
                rivet(s*70+u,452,-30,2.2,fitting)
        for u in (-184,-130,0,130,184):
            fast(u,428,3.6,-34)
        for u in (-20,20):
            tube(arc([(u*6,400,-26),(u*5,424,-14),(u*4,448,-22),(u*3,480,-26)],5),5,rubber,10)


def shoulder_straps():
    """Broad straps on dark backings, with their adjusters, that bend over the hips to the buckle."""
    for s in (-1,1):
        near = lambda x,v,h: back_at(x,v,back_top(x,v)+h)
        X = lambda v: s*(74+(396-v)*.034)
        # Backing pad, wider toward the middle of the back.
        run = [near(X(v)-s*7,v,3) for v in (392,360,300,240,190,120,50,-20,-90,-128)]
        rows = web(run,57,(1,0,0),(0,1,.3),n=6,seed=20+s,tones=(hem,black_cloth,black_cloth),thick=3.4,wave=1.6)
        # Upper strap down to the adjuster, tape sewn over its lower end.
        run = [back_at(s*70,452,-36),back_at(s*70,430,-12),near(X(396),398,11)]+[near(X(v),v,9) for v in (350,300,262,236)]+[near(X(222),222,13)]
        rows = web(run,47,(1,0,0),(0,1,.3),n=8,seed=30+s,wave=1.4)
        over(rows,.74,.84,49.6,1.6,black_cloth,2.4)
        adjuster(near(X(206),206,16),s)
        # Lower strap, then the bend over the hip to the frame beside the buckle.
        hip = [near(X(v),v,h) for v,h in ((214,17),(196,10),(160,9),(110,10),(50,10),(-10,10),(-70,10),(-116,11))]
        path = hip+[(s*97,-86,-668),(s*90,-56,-676),(s*(72 if s < 0 else 88),-24,-672)]
        end = (-46,6,-668) if s < 0 else (86,2,-668)
        path += [end]
        ways = [(1,0,0)]*(len(hip)+1)+[(1,-.3,0),(.9,-.6,0),(.75,-.65,0)] if s < 0 else [(1,0,0)]*(len(hip)+1)+[(1,.1,0),(1,.05,0),(1,-.15,0)]
        rows = web(path,46,ways,(0,1,.3),n=8,seed=40+s,wave=1.5)
        # Loose tail over the strap, its end sewn; the keeper that holds both.
        tail = [near(X(v),v,h) for v,h in ((200,14),(170,15),(120,15.5),(70,16),(20,15),(-24,17))]
        web([(x+s*3,y,z) for x,y,z in tail],43,(1,s*.02,0),(0,1,.3),n=8,seed=50+s,wave=2.4)
        over(rows,.62,.665,52,6.4,black_cloth,2.8)
        over(rows,.86,.905,49,2,black_cloth,2.6)
        p, q = Vector(path[-2]), Vector(path[-1])
        way = (q-p).normalized()
        side = Vector((0,0,1)).cross(way)
        frame_buckle(q+way*15+Vector((0,0,2.4)),-side,way,64,42)
        # Link from the frame to the round buckle.
        hub = Vector((21,86,-650))
        a = q+way*28+Vector((0,0,0))
        web([tuple(a-way*2),tuple(a.lerp(hub,.4)+Vector((0,0,3))),tuple(a.lerp(hub,.75))],38,tuple(side),(0,0,1),n=8,seed=60+s,tones=(hem,black_cloth,belt_dark))


def adjuster(place, s):
    """Black roller buckle: two cheeks, the strap around its roller, and the lip that loosens it."""
    with laid(place,(-1,0,0),UP):
        for u in (-1,1):
            with local(u*27,0,0), local(0,0,0,tau/4,'Y'):
                # The cheek stands on the strap; its first axis points down into the seat.
                cheek = rounded([(9,-20),(9,20),(-5,24),(-13,12),(-10,-16),(0,-25)],4,3)
                solid(cheek,-1.6,1.6,gloss,.7)
            worn([(u*27,-24,1),(u*27,-14,11),(u*27,12,13.6),(u*27,24,6)],7,fitting,(.2,.5),(1.5,8))
        rows = []
        first = len(vertices)
        for i in range(25): # Webbing around the roller.
            for k in range(13):
                a = tau*(.02+k/12*.62)
                r = 9.2+(.25 if i%2 else -.25)
                vertices.append(frame_() @ Vector((-22+i*44/24,8+r*cos(a),2+r*sin(a))))
        for i in range(24):
            for k in range(12):
                p = first+i*13+k
                face((p,p+1,p+14,p+13),belt_pale if noise.noise(Vector((i*.4,k*.1,s))) > .1 else belt,True)
        rod((-27,8,2),(27,8,2),5,fitting,16)
        # Lip, bent up, and the slot in it.
        loft([[(-25.5,y,z) for y,z in ((-25,7.5),(-9,1.5),(-8,3.6),(-23,10.6),(-27,10.4))],[(25.5,y,z) for y,z in ((-25,7.5),(-9,1.5),(-8,3.6),(-23,10.6),(-27,10.4))]],gloss,False)
        solid(pill(0,-16,34,5,2.4,3),4,7.6,shroud,.2)
        worn([(-25,-26.6,10.7),(25,-26.6,10.7)],12,fitting,(.25,.6),(2,14))
        rod((-26,-21,3),(26,-21,3),2.6,fitting,12)


PAD = dense(ccw(rounded([(-150,-92),(150,-92),(192,-46),(196,70),(170,96),(-170,96),(-196,70),(-192,-46)],26,5)),9)


def head_box():
    """Padded head rest on the parachute's box, with pale brackets beside it."""
    def top(u, v):
        slack = noise.noise(Vector((u*.014,v*.02,51)))*5+noise.noise(Vector((u*.04,v*.05,2)))*1.8
        tuck = max(fold(u,v,(p,-100),(q,104),5) for p,q in ((-74,-66),(74,66)))
        return 42-7*exp(-(u/58)**2-(v/90)**2)+slack-6*tuck-3*fold(u,v,(-140,-80),(-110,-30),9)-3*fold(u,v,(24,-88),(10,-40),9)-3*fold(u,v,(130,60),(96,10),10)-2.6*fold(u,v,(-30,70),(-20,20),8)
    base = lambda u,v: 12
    with laid((0,-331,30),(-1,0,0),(0,-.12,1)):
        quilt(PAD,top,base,26,17,None,8,[[(p+(q-p)*t/10,-76+15.2*t) for t in range(11)] for p,q in ((-74,-66),(74,66))])
        skirt(PAD,base,30,cover)
        cord(PAD,lambda u,v: 11,1.9,hem)
        cord(PAD,lambda u,v: -17,2.4,hem)
        line = inset(PAD,17)
        stitches(line+line[:1],lambda u,v: raised(u,v,17,top,base,26)+.3,7.2,4.4,None,.9)
        for p,q in ((-74,-66),(74,66)):
            for d in (-4,4):
                stitches([(p+(q-p)*t+d*1.4,-80+160*t) for t in (.02,.3,.6,.98)],lambda u,v: top(u,v)+.4,7.2,4.4,None,.9)
        # Box of the parachute behind the pad, its lid and screws.
        solid(rounded([(-206,-104),(206,-104),(206,112),(170,140),(-170,140),(-206,112)],12,4),-186,-16,casting,4)
        shell_ = inset(ccw(rounded([(-206,-104),(206,-104),(206,112),(170,140),(-170,140),(-206,112)],12,4)),3)
        chips(shell_,-16,60,rim,(.4,1.2),(2,14))
        for u in (-150,-90,-30,30,90,150):
            fast(u,124,3.6,-16)
        for u in (-198,198):
            for v in (-80,-20,40,96):
                fast(u,v,3.2,-16)
        with local(0,112,-15.6):
            say(0,0,'DO NOT STOW ITEMS ON SEAT',3.4,.2,ink)
    for s in (-1,1):
        # Bent pale sheet that shields the end of the box, open below.
        with laid((s*232,-352,20),(-1,0,0),(0,-.12,1)):
            outline = ccw(rounded([(-s*-26,-96),(-s*22,-70),(-s*26,104),(-s*-26,118)],8,3))
            loft([[(u,v,h) for u,v in inset(outline,k)] for h,k in ((-150,0),(4,0),(9,1.4),(11,4))],pale)
            edge = [(u,v,9.6) for u,v in inset(outline,2)]
            worn(edge+edge[:1],34,ivory,(.25,.8),(2,22))
            # Pressed panel, its screws, and a dark strap hook below it.
            inner = [(u*.62,14+(v-14)*.58) for u,v in outline]
            solid(inner,10,12.4,pale,1.4)
            tube([(u,v,11.2) for u,v in inner+inner[:1]],.8,ground_low,5)
            for v in (-66,-40,88,104):
                fast(0,v+4,3.6,10.8)
            for v in (-14,2,18):
                solid(pill(0,v,17,5,2.4,3),11,14,pale,1)
            solid(pill(0,-84,22,16,3,3),9,15,casting,1)
            rod((-8,-84,17),(8,-84,17),3,fitting,14)
            speckle(-20,20,-76,100,11.1,40,(ivory,ground_low),(.3,1.5),.4,inside=outline)
        # Rail post of the seat, its strips and the red line of the release cable.
        a, b = Vector((s*226,ORIGIN.y-44,-500))+UP*-250, Vector((s*226,ORIGIN.y-44,-500))+UP*640
        with laid(a.lerp(b,.5),(-1,0,0),UP):
            long = (b-a).length
            solid(pill(0,0,30,long,3,2),-60,0,rail,1.6)
            solid(pill(s*9,0,6,long-40,1.4,2),-1,2.4,casting,.6)
            for i in range(16):
                fast(-s*5,-long/2+30+i*(long-60)/15,3,.1)
            tube([(s*15.4,-80,-6),(s*15.4,120,-6),(s*15.4,220,-8)],1.2,ribbon_red,6)
        worn([a+Vector((s*14,.4,0)),b+Vector((s*14,.4,0))],40,rim,(.3,.8),(3,34))
        worn([a+Vector((-s*14,.4,0)),b+Vector((-s*14,.4,0))],40,rim,(.3,.8),(3,34))


def hoses():
    """Breathing hoses from the head box down to the bottles, and the lines at the other side."""
    x = -240
    # Upper hose into its connector.
    run = [(-206,-330,-60),(-214,-296,-96),(-236,-262,-120),(-250,-236,-170),(-250,-224,-230),(-250,-214,-286)]
    tube(arc(run,8),8.6,rubber,16)
    a, b = Vector((-250,-214,-280)), Vector((-252,-200,-372))
    d = (b-a).normalized()
    for q0,q1,r,coat,end in ((0,26,10,rubber,16),(26,44,18,gloss,18),(44,50,20.4,rail,20.4),(50,70,16.4,gloss,16.4),(70,74,21,fitting,21),(74,94,14,rubber,10)):
        rod(a+d*q0,a+d*q1,r,coat,28,end)
    # Two hoses with moulded sleeves, side by side down to the bottles.
    for k,(dx,dy) in enumerate(((0,0),(13,-34))):
        run = [(-250+dx*.2,-202+dy*.2,-368),(-246+dx,-196+dy,-430),(-242+dx*.8,-176+dy,-500),(-250+dx*.4,-172+dy,-566),(-262,-178+dy,-612)]
        path = arc(run,8)
        tube(path,6.6,rubber,14)
        for i in (6,16):
            p, q = path[i], path[i+1]
            tube([p-(q-p)*.8,p-(q-p)*.4,p+(q-p)*.4,p+(q-p)*.8],8.8,caps,14)
        for i in range(17,len(path)-2):
            tube([path[i],path[i].lerp(path[i+1],.4)],7.1,casting,12)
        X, Y = -262, -178+dy
        rod((X,Y,-606),(X,Y,-634),7.4,rubber,24,11.6)
        loft([oval(X,Y,z,r,r,32) for z,r in ((-664,17),(-661,18),(-646,18),(-642,17.4),(-634,13.4))],bright)
        loft([oval(X,Y,z,r,r,32) for z,r in ((-790,14),(-700,15),(-684,19.6),(-668,20),(-663,18))],bottle)
        turned(X,Y,[(20.3,-676),(20.8,-675),(20.8,-672),(20.3,-671)],brass,32)
    box(-262,-196,-690,56,92,12,bottle,3)
    # The right side has leads and a cartridge in place of the hoses.
    for k,(r,coat) in enumerate(((5.6,rubber),(3.6,cable),(3,casting))):
        tube(arc([(206+k*9,-318,-80),(222+k*8,-262,-150),(246+k*3,-224,-260),(250+k*5,-196,-400),(256+k*5,-176,-540),(258+k*6,-160,-690),(256+k*6,-150,-812)],8),r,coat,10)
    a, b = Vector((262,-214,-420)), Vector((262,-172,-566))
    d = (b-a).normalized()
    rod(a,b,15,casting,26); rod(a-d*8,a,10,fitting,20,14); rod(b,b+d*8,14,fitting,20,9)
    for q in (20,120):
        rod(a+d*q,a+d*(q+10),17,rim,26)
    rod(a+d*56,a+d*66,15.4,safety,26)


def bulkhead():
    """What closes the cockpit behind the seat, between the side consoles."""
    a, top = SIDE+3, -100
    quad([(-a,BACK,FLOOR-4),(a,BACK,FLOOR-4),(a,BACK,top),(-a,BACK,top)],wall,(0,1,0))
    quad([(-a,BACK-12,FLOOR-14),(a,BACK-12,FLOOR-14),(a,BACK-12,top),(-a,BACK-12,top)],wall,(0,-1,0))
    quad([(-a,BACK,top),(a,BACK,top),(a,BACK-12,top),(-a,BACK-12,top)],wall,(0,0,1))
    box(0,BACK+9,top+4,a*2,20,16,casting,2)
    for i in range(12):
        fast(-286+i*52,BACK+9,3.4,top+4)
    for z in (-180,-290,-400,-520,-640,-780):
        box(0,BACK+5,z,a*2-8,10,18,wall,1.5)
    for s in (-1,1):
        for x in (60,150,206,286):
            box(s*x,BACK+7,top-14,14,14,900,wall,1.5)
            for i in range(22):
                with tilted(s*x,BACK+14,-136-i*36,tau/2,tau/4):
                    rivet(0,0,0,2.8,rim if i%5 == 2 else casting)
        # Guide rails of the seat.
        prism([(BACK,-900),(BACK+120,-900),(BACK+70,150),(BACK+24,170),(BACK,-240)],s*112,26,rail,2)
        for u in (-9,9):
            worn([(s*112+u,BACK+120,-900),(s*112+u,BACK+70,146)],26,rim,(.3,.8),(4,40))
        box(s*246,BACK+32,-420,56,50,104,caps,4)
        with tilted(s*246,BACK+57.4,-472,tau/2,tau/4):
            solid(pill(0,8,42,26,2,2),0,1,pale,.2)
            say(0,13,'SEAT POWER',3.1,1.2,plate); say(0,3.6,'28 V',3.1,1.2,plate)
            for u in (-22,22):
                for v in (-42,42):
                    fast(u,v,3,-.1)
        for k in range(4):
            x = s*(282-k*11)
            tube(arc([(x,-556+k*8,-800),(x-s*5,-540,-700),(x+s*3,-546,-620),(s*(262-k*11),-560,-526)],5),5-k*.8,(rubber,cable,casting,rubber)[k],9)


# --- What stands beside the seat -----------------------------------------------------------------------------------------------------------
def side_frames():
    """Black plates, rails and rods that fill the gap between the seat and the consoles."""
    side = [(-196,-700),(30,-700),(130,-678),(206,-664),(224,-700),(214,-900),(208,FLOOR+3),(-196,FLOOR+3)]
    for s in (-1,1):
        outline = rounded(side,14,3)
        prism(outline,s*226,6,casting,1.4)
        edge = sorted([Vector((s*226,y,z)) for y,z in outline if z > -704],key=lambda p: p.y)
        tube(edge,3,rail,8)
        worn([p+Vector((s*1.2,0,2.7)) for p in edge],40,rim,(.25,.7),(2,34))
        for y in range(-170,200,46):
            z = -712 if y < 60 else -712+(y-60)*.22
            with local(s*229,y,z), local(0,0,0,s*tau/4,'Y'):
                rivet(0,0,0,3.4,fitting,2)
        lo, hi = sorted((s*222,s*(SIDE+3)))
        quad([(lo,BACK,-812),(hi,BACK,-812),(hi,232,-812),(lo,232,-812)],shroud,(0,0,1))
        quad([(lo,232,-812),(hi,232,-812),(hi,232,FLOOR),(lo,232,FLOOR)],casting,(0,1,0))
        box((lo+hi)/2,234,-816,hi-lo-8,8,14,rail,1)
        rod((s*244,-330,-752),(s*244,224,-744),5.4,rim,14)
        rod((s*256,-330,-770),(s*256,224,-764),4,casting,12)
        # Dark lining on the foot of the console, so that the gap stays black.
        strip = rounded([(BACK,-814),(231,-814),(150,-728),(BACK,-728)],9,3)
        prism(strip,s*295.5,4,casting,.9)
        worn([(s*293.6,y,-728.6) for y in (-330,-100,146)],24,rim,(.25,.6),(3,30))
        for y in range(-300,150,64):
            with local(s*293.4,y,-740), local(0,0,0,-s*tau/4,'Y'):
                rivet(0,0,0,3,fitting,1.4)
        tube(arc([(s*276,-330,-776),(s*280,-160,-768),(s*274,0,-778),(s*282,120,-766),(s*276,226,-772)],5),4.6,rubber,9)
        tube(arc([(s*286,-330,-762),(s*284,-120,-756),(s*288,60,-762),(s*284,226,-756)],5),3.2,cable,9)
        for y in (-260,-140,-30,80,190):
            box(s*262,y,-746,64,14,36,casting,2); hexbolt(s*250,y,3,-746); hexbolt(s*276,y,3,-746)


def hexed(x, y, z, r, coat, high=5):
    """Six-sided plate or nut with broken edges."""
    outline = [(x+r*cos(i*tau/6+.12),y+r*sin(i*tau/6+.12)) for i in range(6)]
    solid(outline,z-3,z+high,coat,1.2)
    chips(inset(ccw(outline),1),z+high,9,fitting,(.25,.6),(2,8))


def ball(x, y, z, r, coat):
    """Round button on its stem."""
    rows = [(r*max(.06,sin(.42+(tau/2-.46)*k/11)),-r*cos(.42+(tau/2-.46)*k/11)) for k in range(12)]
    loft([oval(x,y,z+h,q,q,28) for q,h in rows],coat)


def left_works():
    """Row of controls between the left thigh and the console: connectors, the red and the green button
    and the perforated plate."""
    X, Z = -264, -660
    body = [(-292,-132),(-236,-132),(-236,142),(-244,152),(-292,152)]
    solid(rounded(body,5,3),-752,Z,casting,2)
    solid(pill(-265,176,52,46,4,3),-770,-690,caps,2.4)
    chips(inset(ccw(rounded(body,5,3)),1.6),Z,50,rim,(.25,.7),(2,18))
    speckle(-290,-238,-128,148,Z+.12,70,(rim,rail,shroud),(.3,1.6),.5)
    # Square flange with a flat red button.
    y = -112
    solid(pill(X,y,34,34,3,2),Z-2,Z+3,rim,1)
    for u in (-13,13):
        for v in (-13,13):
            small(X+u,y+v,1.7,Z+3)
    turned(X,y,[(13,Z+3),(13,Z+5.4),(11.6,Z+6),(11,Z+4.6)],fitting,30)
    dome(X,y,Z+4.4,11,11,3,red_knob,28,5)
    # Hexagon with a black knob, twice; a blank one between them.
    for y in (-74,14):
        hexed(X,y,Z,20,rim,3.4)
        turned(X,y,[(13.6,Z+3.4),(13.6,Z+6.4),(12,Z+7.6)],casting,28)
        star = [(11.6 if i%4 < 2 else 10.7,i*tau/64) for i in range(64)]
        loft([[(X+q*k*cos(a),y+q*k*sin(a),Z+h) for q,a in star] for h,k in ((5,1),(15,1),(17,.92))],caps,False)
        cap(X,y,Z+17.1,8.4,casting,20)
        turned(X,y,[(8.6,Z+17),(8,Z+18),(6.8,Z+17.2)],caps,24)
    hexed(X,-15,Z,19,rim,2.2)
    # Red button on its round flange, with a wire guard.
    y = -43
    turned(X+1,y,[(18,Z),(18,Z+2.6),(16.6,Z+3.6),(9,Z+3.8),(8,Z+7),(5.4,Z+8)],rim,32)
    for i in range(4):
        a = i*tau/4+.5
        small(X+1+13*cos(a),y+13*sin(a),1.7,Z+3.5)
    rod((X+1,y,Z+6),(X+1,y,Z+18),4.6,fitting,18)
    ball(X+1,y,Z+26,10.6,red_knob)
    # The forward block with its words, a chromed ball and the green button.
    solid(pill(X,87,52,112,5,3),Z-1,Z+9,caps,1.6)
    chips(inset(ccw(pill(X,87,52,112,5,3)),1.4),Z+9,40,rim,(.25,.7),(2,12))
    T = Z+9
    for u,v in ((-20,38),(18,38),(-20,136)):
        small(X+u,v,3,T)
    rod((X-5,56,T),(X-5,56,T+8),3,fitting,16); ball(X-5,56,T+13,6.4,nickel)
    arc_ = [(X-5+15*sin(a),56+15*cos(a)) for a in [-.9+k*.2 for k in range(10)]]
    for p,q in zip(arc_,arc_[1:]):
        stroke(*p,*q,T+.2,.8,ink)
    with local(X-19,66,0,tau/4):
        say(0,0,'EMER',3.4,T+.25,ink)
    turned(X+1,96,[(14.6,T),(14.6,T+2),(12.6,T+3.2),(8,T+3.4),(7,T+6)],rim,30)
    rod((X+1,96,T+3),(X+1,96,T+13),5,fitting,18); ball(X+1,96,T+20.4,10,green)
    say(X+1,122,'BOS',7,T+.25,ink)
    speckle(X-24,X+24,34,140,T+.12,40,(rail,rim),(.3,1.2),.5)
    say(X+1,132,'PULL',3.2,T+.25,ink)
    # Wire loop over the green button.
    tube(arc([(X-15,84,T),(X-17,84,T+14),(X-10,88,T+25),(X+4,92,T+28),(X+14,96,T+22),(X+16,100,T)],6),1.4,steel,8)
    # Plate with holes and a rolled edge, standing beside the block toward the thigh.
    with beside(-1,-233,84,Z+22):
        outline = rounded([(-46,-26),(46,-26),(50,4),(44,19),(-40,19),(-48,8)],6,4)
        holes = [[(u+4.6*cos(k*tau/14),v+4.6*sin(k*tau/14)) for k in range(14)] for i in range(7) for j in range(3) for u,v in [(-36+i*12+(j%2)*5,-12+j*10.6)] if abs(u) < 42]
        holed(outline,holes,casting,2.4,4.8,shroud)
        with local(0,0,0,tau/2,'Y'):
            holed([(-u,v) for u,v in outline],[[(-u,v) for u,v in h] for h in holes],casting,2.4,.2)
        ring(ccw(outline),2.4,0,gloss)
        worn([(u,v,2.6) for u,v in ccw(outline)],44,fitting,(.25,.7),(2,14))
    for y in (52,116):
        box(-240,y,Z+10,12,16,12,casting,1.5); hexbolt(-240,y,2.6,Z+10)


def left_guard():
    """Oval plate at the front corner of the seat, with its pivot and a printed label."""
    with beside(-1,-287,300,-690):
        # Along the seat, up: narrow and round at the top, broad below.
        outline = ccw(closed([(-62,-112),(-58,-40),(-34,30),(-14,86),(10,122),(36,126),(56,104),(62,50),(66,-20),(68,-112)],5))
        solid(outline,-3,2.6,caps,1.4)
        run = [(u,v,2) for u,v in inset(outline,1)]
        worn(run+run[:1],70,fitting,(.25,.75),(2,22))
        ring(outline,1.7,-.4,rail)
        for u,v in ((22,104),(44,92),(4,72),(46,56),(-14,40),(50,14)):
            turned(u,v,[(6.6,2.4),(6.2,3.2),(5.2,3.4)],shroud,18)
            turned(u,v,[(4.8,2.6),(4.6,4.4),(3.4,5)],fitting,16); cap(u,v,5,3.5,fitting,14)
            with local(u,v,5.15,u+v):
                stroke(-2.6,0,2.6,0,0,.8,shroud); stroke(0,-2.6,0,2.6,0,.8,shroud)
        solid(pill(16,-12,64,34,2,2),2.4,3,plate,.2)
        for i,line_ in enumerate(('LEG GUARD LEFT','KEEP CLEAR WHEN','SEAT IS ARMED','INSPECT EVERY 90 DAYS')):
            say(16,0-i*7.2,line_,3.1,3.15,ink)
        speckle(-60,66,-110,120,2.75,120,(rail,rail,rim),(.3,1.8),.5,.8,1,inside=ccw(outline))
        # Pivot: a broad black knob on its boss.
        turned(-34,-62,[(27,2.4),(26.6,6),(23,8)],rail,36)
        star = [(20 if i%6 < 3 else 18.6,i*tau/96) for i in range(96)]
        loft([[(-34+q*k*cos(a),-62+q*k*sin(a),h) for q,a in star] for h,k in ((7,1),(20,1),(23,.93),(24,.8))],gloss,False)
        cap(-34,-62,24.1,13,casting,24)
        turned(-34,-62,[(6,24),(5.6,25.4),(4,25.6)],fitting,16); cap(-34,-62,25.6,4.1,shroud,6)
    # Block that carries it, down to the frame of the seat.
    box(-268,232,-712,44,34,330,casting,4)
    for z in (-730,-790):
        with tilted(-268,215,z,0,tau/4):
            hexbolt(0,0,4,0)
    rod((-284,236,-744),(-240,236,-744),9,rim,20)


GUARD = [(-64,-14),(-52,46),(-12,64),(2,52),(36,50),(64,-10),(62,-40),(40,-60),(-26,-60),(-52,-42)]


def right_guard():
    """Plate at the right front corner with the arming lever, and the long arm that leads aft from it."""
    X, Y, Z = 262, 316, -622
    # Arm: one thin plate from below the guard to the hip.
    with beside(1,X+4,Y,Z):
        arm_ = rounded([(-26,-40),(58,-18),(84,-62),(128,-76),(330,-92),(520,-98),(520,-122),(330,-122),(170,-128),(140,-190),(128,-262),(58,-266),(16,-170),(-34,-74)],9,3)
        solid(arm_,-3,2.4,casting,1.2)
        run = [(u,v,2) for u,v in inset(ccw(arm_),1)]
        worn(run+run[:1],110,rim,(.25,.8),(2,34))
        speckle(-30,520,-260,-20,2.5,150,(rail,rail,rim),(.3,1.8),.5,inside=ccw(arm_))
        for u,v in ((108,-90),(200,-98),(300,-108),(420,-110),(70,-240),(112,-240),(60,-120)):
            turned(u,v,[(5.6,2.2),(5.4,3.2),(4.2,3.6)],rail,16); cap(u,v,3.6,4.3,fitting,14); cap(u,v,3.75,2,shroud,6)
        solid(rounded([(66,-196),(92,-196),(96,-226),(118,-230),(118,-250),(66,-250)],4,3),2.2,4.4,rail,.8)
    rod((X+12,-196,Z-116),(X+12,Y-70,Z-96),4.6,fitting,14)
    # Three layers with a spacer between them, as thick as a finger.
    with beside(1,X,Y,Z):
        front = rounded(GUARD,5,3)
        window = rounded([(6,30),(42,18),(50,-14),(6,4)],2,2)
        slot_ = [(-32+8.6*cos(a),-4+15*sin(a)) for a in [k*tau/28 for k in range(28)]]
        holed(front,[window,slot_],casting,7,5.5,shroud)
        chips(inset(ccw(front),.8),7,60,fitting,(.25,.85),(2,16))
        ring(ccw(front),1.2,6,casting)
        speckle(-60,2,-50,50,7.12,50,(rail,rail,rim),(.3,1.6),.5,inside=ccw(front))
        solid(inset(ccw(front),5),-3,1.5,shroud,.6)
        solid(front,-9,-4,casting,1.2)
        solid(rounded([(-60,-10),(-50,40),(-16,56),(-4,46),(30,44),(20,20),(-44,-30)],4,3),-15,-9,gloss,1.4)
        # The white card in its window, turned like the window.
        with tilted(26,9.6,5.6,-.34):
            solid(pill(0,0,40,21,1,2),-1,.4,white,.2)
            say(0,0,'SAFE',10.4,.6,plate)
        # Slot with a steel edge, where the pin goes in.
        ring(slot_,1.7,7.2,steel)
        # Round push button in its polished ring.
        turned(36,-34,[(14,6.8),(13.6,9),(12,9.8),(10.6,8),(10.2,6)],steel,36)
        cap(36,-34,7.4,10.4,shroud,30)
        turned(36,-34,[(8.4,7.4),(8.4,11),(7,12),(3.6,11.4)],gloss,30); cap(36,-34,11.3,3.8,casting,20)
        for u,v in ((-4,38),(56,-38),(-46,-34),(-18,-50)):
            turned(u,v,[(5.8,6.8),(5.4,8.4),(4.4,9)],fitting,18); cap(u,v,9,4.5,fitting,16)
            with local(u,v,9.15,u):
                stroke(-3.4,0,3.4,0,0,1,shroud); stroke(0,-3.4,0,3.4,0,1,shroud)
        solid(pill(8,-48,40,9,1,2),6.8,7.5,plate,.2)
        say(8,-48,'SAFE - ARMED',3.4,7.65,ink)
        # Bent handle of the arming lever around the aft side.
        hold = arc([(4,56,-4),(26,66,-4),(52,60,-4),(72,36,-4),(80,6,-4),(72,-20,-4),(60,-30,-4)],7)
        sweep(hold,rounded([(-4,-7),(4,-7),(4,7),(-4,7)],2,2),(0,0,1),((999,gloss),))
        worn([p+Vector((0,0,7.4)) for p in hold],26,fitting,(.25,.7),(2,14))
        for i in range(6): # Grooves where the fingers pull.
            p, q = hold[14+i*2], hold[15+i*2]
            tube([p,p.lerp(q,.45)],7.4,rubber,10)
        # Green tag under the button.
        tag_ = ccw([(-2,-56),(66,-50),(22,-104),(4,-96)])
        solid(tag_,2.6,3.4,green,.1)
        with local(25,-73,3.6,.42):
            say(0,0,'EGRESS',6.6,0,ink)
        rod((-32,-4,6),(-32,-4,26),2.4,steel,12)
    # Red cross on the safety pin, and its ring.
    p = Vector((X-26,Y+32,Z-4))
    with laid(p,(0,1,0),(.35,0,1)):
        solid(rounded([(-7,-22),(7,-22),(7,-6),(20,-6),(20,7),(7,7),(7,20),(-7,20),(-7,7),(-20,7),(-20,-6),(-7,-6)],2,2),-2.4,2.4,red_knob,.8)
        chips(ccw(rounded([(-6,-21),(6,-21),(6,-6),(19,-6),(19,6),(6,6),(6,19),(-6,19),(-6,6),(-19,6),(-19,-6),(-6,-6)],2,2)),2.4,12,rail,(.2,.5),(1,6))
        cap(0,0,2.5,2.6,cable,12)
        tube([(0,-24+9*cos(a),9*sin(a)) for a in [k*tau/26 for k in range(27)]],1,steel,7)


def streamer():
    """Red ribbon that hangs from the safety pin and slips under the arm."""
    run = [(234,344,-648),(222,340,-668),(207,328,-704),(203,308,-742),(212,284,-778),(232,262,-806),(256,240,-812),(276,214,-800),(284,176,-790),(283,134,-792),(279,98,-806),(280,60,-822)]
    ways = [(.5,.85,.2),(.55,.8,.25),(.7,.6,.35),(.8,.4,.45),(.8,.5,.35),(.6,.8,.1),(.45,.9,0),(.75,.6,-.1),(.95,.2,-.1),(1,.05,.1),(1,-.05,.2),(1,0,.1)]
    rows = web(run,30,ways,(0,-.4,1),n=8,thick=1.2,rib=6.4,tones=(ribbon_red,)*3,wave=1.4,both=True,edges=False,bend=.2)
    for side in (1,-1):
        s = letters_on(rows,'REMOVE BEFORE FLIGHT',47,14.5,ink,1.35,side)
        letters_on(rows,'REMOVE BEFORE',s+26,14.5,ink,1.35,side)
    c,u,m = rows[2]
    with laid(c+m*.9,u,m.cross(u)):
        turned(0,0,[(5,0),(4.6,1),(3,1)],brass,18)


def drop_unseen(reach=(180,220,150), keep=3000):
    """Leave out small faces that no place of the head can see."""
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


for draw in (floor_,front_wall,under_panel,pedals,pan,cushions,back_cushions,head_box,hoses,bulkhead,side_frames,left_works,left_guard,right_guard,streamer,firing_handle,release,lap_straps,shoulder_straps):
    before = sum(len(ids)-2 for ids in faces)
    draw()
    print('# %s: %d' % (draw.__name__,sum(len(ids)-2 for ids in faces)-before))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Lightning seat', str(Path(__file__).with_suffix('.glb')), 'Lightning', lit=True)

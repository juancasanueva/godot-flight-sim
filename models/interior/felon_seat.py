"""Su-57 ejection seat and what is around it: the floor, the bulkheads in front and behind, the
rudder pedals and the castings that carry them.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, exp, hypot, sin, tau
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

for coat,rgb in [(shell,'506b6f'),(rail,'34373a'),(rim,'666b6c'),(plate,'3a3c3f'),(rubber,'2a2c2e'),(nickel,'b9bab7'),(grip,'3a3d40'),(ink,'e4e4da'),(red,'a3201f')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '141516', .02, .95, .02)
cloth_mid = paint('Satin nylon', '6d6a48', .0, .9) # The name keeps the light of its folds in one piece.
cloth_pale = paint('Satin nylon', '716e4c', .0, .9)
cloth_deep = paint('Satin nylon', '696644', .0, .9)
cover = paint('Seat cover', '615e40', .0, .9) # Same cloth, on the steep sides.
hem = paint('Cushion seam', '4c4a32', .0, .9)
cell = paint('Cushion seam', '5d5a3b', .0, .95)
tape = paint('Cover seams', '2f3133', .0, .9)
olive_tape = paint('Cover seams', '5d5839', .0, .9)
belt = paint('Blue webbing', '8f9496', .0, .8)
belt_pale = paint('Blue webbing', '939899', .0, .8)
belt_dark = paint('Blue webbing', '8b9092', .0, .85)
padding = paint('Canvas seal', '858d91', .0, .85)
padding_deep = paint('Canvas seal', '616c76', .0, .85)
sack_cloth = paint('Canvas seal', '8c8a74', .0, .9)
sewn_end = paint('Trim', 'b3ab95', .0, .9)
thread = paint('Trim', 'b39347', .0, .9)
thread_pale = paint('Trim', '9b976f', .0, .9)
cable = paint('Braided sleeve', '2c3a50', .0, .8)
cord_white = paint('Braided sleeve', 'c9c7bd', .0, .8)
hide = paint('Head pads', '2f3134', .02, .6)
casting = paint('Seat castings', '3a3d40', .3, .5)
gloss = paint('Black enamel', '2c2e30', .05, .35)
caps = paint('Legend caps', '2f3133', .0, .5)
cast_grey = paint('Phosphate', '8b9294', .25, .55)
cast_deep = paint('Phosphate', '727a7c', .25, .6)
fitting = paint('Brushed steel', '94989a', .5, .4)
pale = paint('Side panels', '9da19f', .15, .5)
teal = paint('Side panels', '557277', .15, .6)
ground = paint('Floor', '46483c', .1, .8)
scuff = paint('Floor', '56584a', .1, .75)
ground_low = paint('Floor', '313329', .1, .85)
wall = paint('Unit frame', '303436', .1, .75)
primer = paint('Primer', '8a7a45', .05, .7)
bottle = paint('Cadmium', '59633a', .1, .5)
orange = paint('Vermilion', 'b8602a', .0, .45)
blue = paint('Blue caps', '2f4f86', .0, .45)
brass = paint('Brass', '94703a', .6, .35)

FLOOR, FRONT, BACK, SIDE = -908, 1000, -456, 277
dice = Random(57)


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
        loft([[p+(u*c+v*e)*thick*k for c,e in ((1,0),(-.5,.87),(-.5,-.87))] for p,k in zip((pts[0],pts[1],pts[3]),(.3,1,.25))],steel if coat is None else coat)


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
    face(range(first,first+4),thread_pale if coat is None else coat)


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


def stitches(run, height, step=6.6, long_=4, coat=None, w=.8):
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


def quilt(outline, top, base, roll=16, seam=0, coat=None, step=7, lines=(), pits=0, holes=0):
    """Cover over foam. `top` is its height away from the edge, `base` the height of the edge. The
    triangles follow the seams in `lines`. With `pits` it is a mesh of six-sided cells that deep,
    their floors darker from `holes` inside the edge."""
    outline = ccw(outline)
    n, off = len(outline), border(outline)
    points, depths, sewn = [Vector(p) for p in outline], [0]*n, [0]*n
    ring = inset(outline,2.4)
    points += [Vector(p) for p in ring]; depths += [2.4]*n; sewn += [0]*n
    if seam:
        ring = inset(outline,seam)
        points += [Vector(p) for p in ring]; depths += [seam]*n; sewn += [2]*n
    sewn_down = [Vector(p) for line in lines for p in line]
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    wide, long_ = step*1.18, step*.866
    for j in range(int(low[1]/long_)-1,int(high[1]/long_)+2):
        for i in range(int(low[0]/wide)-1,int(high[0]/wide)+2):
            x, y = (i+(j%2)*.5)*wide, j*long_
            if not (low[0] < x < high[0] and low[1] < y < high[1]):
                continue
            d = off(x,y)
            if d < 2.4+step*.4 or seam and abs(d-seam) < step*.4 or any(abs(p.y-y) < step and hypot(x-p.x,y-p.y) < step*.62 for p in sewn_down):
                continue
            # Every third place of the net is the bottom of a cell.
            pit = pits and (i-(j-j%2)//2-j)%3 == 0
            points.append(Vector((x,y))); depths.append(d); sewn.append(4 if pit else 0)
    edges = [(i,(i+1)%n) for i in range(n)]
    for line in lines:
        first = len(points)
        points += [Vector(p) for p in line]; depths += [max(0,off(*p)) for p in line]; sewn += [3]*len(line)
        edges += [(first+i,first+i+1) for i in range(len(line)-1)]
    if seam:
        edges += [(2*n+i,2*n+(i+1)%n) for i in range(n)]
    flat = geometry.delaunay_2d_cdt(points,edges,[],1,1e-4)
    first, tones, dark = len(vertices), {}, []
    for i,(p,src) in enumerate(zip(flat[0],flat[3])):
        k = src[0] if src else 0
        d = depths[k] if src else max(0,off(p.x,p.y))
        z = raised(p.x,p.y,d,top,base,roll)
        if src and sewn[k]:
            z -= {2:1.6,3:3.2,4:pits*min(1,d/12)}[sewn[k]]
            if sewn[k] == 4: # The threads of a cell have one tone, by wear and by chance.
                t = noise.noise(Vector((p.x*.021,p.y*.017,5)))+dice.gauss(0,.22)
                tones[i] = cloth_pale if t > .26 else cloth_deep if t < -.26 else cloth_mid
        vertices.append(frame_() @ Vector((p.x,p.y,z)))
        if i in tones and holes and d > holes:
            dark.append((p.x,p.y))
    for ids in flat[2]:
        face([first+i for i in ids],next((tones[i] for i in ids if i in tones),cloth_mid) if coat is None else coat,True)
    for x,y in dark: # The darker floor of each cell, between the raised threads.
        i, k = len(vertices), .56
        for u,v in ((1,0),(.5,1),(-.5,1),(-1,0),(-.5,-1),(.5,-1)):
            u, v = x+u*wide*k, y+v*long_*k
            vertices.append(frame_() @ Vector((u,v,raised(u,v,off(u,v),top,base,roll)-pits*(1-k)+.16)))
        face(range(i,i+6),cell)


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


@contextmanager
def laid(place, x, y):
    """Frame at a place from its first two directions."""
    base = tray_kit.frame
    x, y = Vector(x).normalized(), Vector(y).normalized()
    turn = Matrix((x,y,x.cross(y))).transposed().to_4x4()
    tray_kit.frame = base @ Matrix.Translation(Vector(place)) @ turn
    yield
    tray_kit.frame = base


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


def spring(a, b, r, wire, turns, coat):
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    u = d.orthogonal().normalized(); v = d.cross(u)
    n = turns*9
    tube([a.lerp(b,i/n)+u*(r*cos(i*tau/9))+v*(r*sin(i*tau/9)) for i in range(n+1)],wire,coat,5)


def smooth(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)


def along(path, word, size, middle, z, coat=ink):
    """Letters along a flat path; `middle` is the place of the middle of the word on it."""
    marks = [0]
    for (a,b),(c,d) in zip(path,path[1:]):
        marks.append(marks[-1]+hypot(c-a,d-b))
    wide = {'Ь':.78,'Л':.98,'А':1.0,'Ю':1.36,'О':1.1,' ':.55,'Т':.92,'К':.96,'У':.92}
    steps = [wide.get(c,1.02)*size*.86 for c in word]
    s = middle*marks[-1]-sum(steps)/2
    for c,step in zip(word,steps):
        q = s+step/2
        s += step
        if c == ' ':
            continue
        i = next((k for k in range(len(path)-1) if marks[k+1] > q),len(path)-2)
        t = (q-marks[i])/(marks[i+1]-marks[i])
        a, b = Vector(path[i]), Vector(path[i+1])
        p, d = a.lerp(b,t), (Vector(path[min(i+2,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        # The clear margins of neighbours cross each other, so they take turns in height.
        with laid((p.x,p.y,z+.12*(len(lettering._cards)%2)),(d.x,d.y,0),(-d.y,d.x,0)):
            text(0,-size*.5,0,c,size,coat)


def disc_word(word, r, size, z, coat=ink, below=False):
    """Word around a middle, at the top or, with its feet outward, at the bottom."""
    steps = [size*(.5 if c == ' ' else .84) for c in word]
    way, s = -1 if below else 1, -sum(steps)/2
    for c,step in zip(word,steps):
        a = (tau/2 if below else 0)+way*(s+step/2)/r
        s += step
        if c != ' ':
            with local(r*sin(a),r*cos(a),.12*(len(lettering._cards)%2),-a+(tau/2 if below else 0)):
                text(0,-size*.5,z,c,size,coat)


def collar(a, b, bands):
    """Round connector along a line: (from, to, radius, paint) in millimetres."""
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    for lo,hi,r,coat in bands:
        rod(a+d*lo,a+d*hi,r,coat,20)


# --- Floor, bulkheads and what fills the space under the display ----------------------------------------------------
def floor_():
    quad([(-SIDE,BACK,FLOOR-3),(SIDE,BACK,FLOOR-3),(SIDE,FRONT,FLOOR-3),(-SIDE,FRONT,FLOOR-3)],shroud,(0,0,1))
    quad([(-SIDE,BACK-12,FLOOR-14),(SIDE,BACK-12,FLOOR-14),(SIDE,FRONT+12,FLOOR-14),(-SIDE,FRONT+12,FLOOR-14)],ground_low,(0,0,-1))
    # Sheets with open joints between them.
    for x0,x1,y0,y1 in ((-275,-112,232,548),(-275,-112,551,770),(-275,-112,773,998),(112,275,232,548),(112,275,551,770),(112,275,773,998),(-109,109,232,636),(-109,109,639,998),(-275,275,-454,229)):
        solid(pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,3,2),FLOOR-4,FLOOR,ground if y1 > 230 else ground_low,.8)
        if y1 < 230:
            continue
        for x in (x0+10,x1-10):
            n = max(2,round((y1-y0)/64))
            for i in range(n+1):
                fast(x,y0+12+i*(y1-y0-24)/n,3,FLOOR)
        chips(inset(ccw(pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,3,2)),.8),FLOOR,22,rim,(.3,.9),(3,20))
    for s in (-1,1):
        # Bend where the sheet runs up into the wall.
        first, m = len(vertices), 6
        for y in (232,520,770,FRONT):
            for i in range(m+1):
                a = i/m*tau/4
                vertices.append(Vector((s*(SIDE-20+16*sin(a)),y,FLOOR+1.6+18*(1-cos(a)))))
        for j in range(3):
            for i in range(m):
                a = first+j*(m+1)+i
                ids = (a,a+1,a+m+2,a+m+1)
                face(ids if s > 0 else ids[::-1],ground_low,True)
        # Raised grips with a slot in each, in rows that take turns.
        for j in range(9):
            for i in range(3+j%2):
                x, y = s*(193+(i-(2+j%2)/2)*36), 262+j*31
                solid(pill(x,y,24,8,4,3),FLOOR-1,FLOOR+2.6,ground,1)
                solid(pill(x,y,15,2.6,1.3,2),FLOOR+2,FLOOR+2.75,shroud,.1)
                if dice.random() < .8:
                    u = dice.uniform(-8,2)
                    stroke(x+u,y+dice.choice((-2.6,2.6)),x+u+dice.uniform(3,8),y+dice.choice((-2.6,2.6)),FLOOR+2.8,dice.uniform(.3,.9),dice.choice((scuff,rim,fitting)))
        lo, hi = sorted((s*124,s*258))
        speckle(lo,hi,240,545,FLOOR+.15,170,(scuff,scuff,scuff,ground_low),(.6,5),.45,middle=(s*190,430,46,90))
        # Foot plate below the pedal: it slopes up to the toes.
        with tilted(s*191,660,FLOOR+9,0,.07):
            plate_ = ccw(pill(0,0,128,196,10,4))
            solid(plate_,-14,0,cast_deep,1.6)
            chips(inset(plate_,1.4),0,60,fitting,(.3,1),(2,22))
            for i in range(11):
                v = -80+i*15.6
                solid(pill(0,v,104,6.4,3,2),-1,2.6,rubber,1)
                for _ in range(3):
                    u, l = dice.gauss(0,26), dice.uniform(4,24)
                    if abs(u)+l < 50:
                        stroke(u,v+dice.uniform(-1.4,1.4),u+l,v+dice.uniform(-1.4,1.4),2.75,dice.uniform(.3,1),dice.choice((rim,rail,scuff)))
            for u in (-57,57):
                for v in (-86,0,86):
                    fast(u,v,3.2,0)
            speckle(-55,55,-90,90,.15,70,(cast_grey,ground_low,ground_low),(.5,3),.5,0,1)
        # Dust that gathers along the wall and before the seat.
        for i in range(70):
            flake(s*(252-abs(dice.gauss(0,7))),240+i*10.6+dice.uniform(-1,1),FLOOR+.3,dice.uniform(1,5),dice.choice((scuff,ground_low)))
    speckle(-104,104,560,990,FLOOR+.15,120,(scuff,scuff,ground_low),(.6,4),.4)
    # Leads across the floor, held by clips.
    for s,r,coat in ((-1,4.4,rubber),(1,3.6,cable)):
        run = arc([(s*116,FRONT-30,FLOOR+40),(s*113,900,FLOOR+7),(s*114,760,FLOOR+6),(s*112,560,FLOOR+6),(s*115,400,FLOOR+6),(s*114,262,FLOOR+7),(s*116,232,FLOOR+40)],6)
        tube(run,r,coat,8)
        for y in (860,640,480,330):
            box(s*110,y,FLOOR+11,22,9,11,rim,1.5)
            small(s*104,y,2,FLOOR+11)


def front_wall():
    """Bulkhead beyond the pedals with its stiffeners, boxes and looms."""
    top = -400
    quad([(-SIDE,FRONT,FLOOR-4),(SIDE,FRONT,FLOOR-4),(SIDE,FRONT,top),(-SIDE,FRONT,top)],wall,(0,-1,0))
    quad([(-SIDE,FRONT+12,FLOOR-14),(SIDE,FRONT+12,FLOOR-14),(SIDE,FRONT+12,top+4),(-SIDE,FRONT+12,top+4)],wall,(0,1,0))
    for x in (-262,-212,-112,-40,40,112,212,262):
        box(x,FRONT-7,top-6,12,16,500,wall,1.5)
        for i in range(9):
            with tilted(x,FRONT-15,-450-i*50,0,tau/4):
                rivet(0,0,0,3,rim if i%4 == 1 else casting)
    for z in (-540,-690,-840):
        box(0,FRONT-5,z,SIDE*2-6,13,18,casting,1)
    for s in (-1,1):
        box(s*162,FRONT-24,-706,78,46,110,caps,4)
        with tilted(s*162,FRONT-47,-760,0,tau/4):
            solid(pill(0,16,56,22,2,2),-1,1,pale,.2)
            say(0,16,'БЛОК 2' if s < 0 else 'БЛОК 3',5,1.15,plate)
            for u in (-33,33):
                for v in (-48,48):
                    fast(u,v,3.2,0)
            for u in (-20,0,20):
                turned(u,-24,[(8,0),(8,9),(6.6,10)],rim,16)
                tube(arc([(u,-24,4),(u,-26,22),(u*1.3,-60,26),(u*1.5,-120,10)],4),3.4,rubber,8)
        for k,(coat,r) in enumerate(((rubber,6),(casting,4.4),(cable,3.8))):
            x = s*(250-k*13)
            tube(arc([(x,980,-430),(x-s*4,976-k*4,-560),(x+s*5,980,-700),(x,978,FLOOR+4)],5),r,coat,8)


def under_panel():
    """Dark lid, looms, hoses and straps below the display."""
    top, near = -398, 660
    quad([(-SIDE,near,top-4),(SIDE,near,top-4),(SIDE,FRONT+12,top-4),(-SIDE,FRONT+12,top-4)],shroud,(0,0,-1))
    quad([(-SIDE,near,top),(SIDE,near,top),(SIDE,FRONT+12,top),(-SIDE,FRONT+12,top)],shroud,(0,0,1))
    quad([(-SIDE,near,top-4),(SIDE,near,top-4),(SIDE,near,top),(-SIDE,near,top)],shroud,(0,-1,0))
    for s in (-1,1):
        # Beam that carries the castings.
        box(s*184,770,-446,170,150,16,casting,3)
        for k,(coat,r) in enumerate(((rubber,8),(caps,5),(cable,4),(rubber,5),(casting,3.2),(orange,1.8),(rubber,3.6))):
            y, z = 700+k*22, -506-(k%3)*13
            run = arc([(s*104,y,z+22),(s*146,y+6,z-6-k*3),(s*200,y-2,z-14+k),(s*240,y+4,z-2),(s*268,y+10,z+24)],5)
            tube(run,r,coat,8)
            if r > 4.5:
                for p,q in zip(run[2::3],run[3::3]):
                    tube([p,p.lerp(q,.3)],r+.8,tape if k else belt_dark,8)
        corrugated([(s*262,690,-468),(s*266,712,-560),(s*258,760,-640),(s*262,850,-700),(s*258,FRONT-10,-730)],13,rubber,4,8,10)
        # Bundle that hangs beside the pedestal, tied every hand's width.
        for k in range(4):
            tube(arc([(s*(108+k*4),690+k*5,-470),(s*(104+k*5),700+k*6,-590),(s*(110+k*3),716+k*7,-720),(s*(106+k*4),752+k*6,-840),(s*(112+k*3),800+k*5,FLOOR+4)],5),(4.6,3.2,3.8,2.6)[k],(rubber,cable,casting,rubber)[k],8)
        for x,y,z in ((111,708,-592),(115,727,-722)):
            box(s*x,y,z+4,25,30,8,tape,5)
        # Narrow olive strap from the beam down to the floor.
        web([(s*250,668,-470),(s*247,662,-560),(s*250,680,-700),(s*262,750,-830),(s*264,775,FLOOR+3)],17,(1,0,0),(0,-1,.4),n=5,thick=1.8,rib=8,tones=(olive_tape,)*3,edges=False,wave=2,seed=s)


# --- Rudder pedals -------------------------------------------------------------------------------------------------------
def pedals():
    """Ribbed black treads in pale cast frames."""
    for s in (-1,1):
        x = s*168
        with tilted(x,764,-776,-s*.05,.95):
            w, half = 112, 80
            outline = ccw(rounded([(-w/2-3,-half),(w/2+3,-half),(w/2-2,half),(-w/2+2,half)],14,5))
            window = ccw(rounded([(-44,-half+24),(44,-half+24),(42,half-12),(-42,half-12)],8,5))
            holed(outline,[window],cast_grey,6,15.6,cast_deep)
            with local(0,0,0,tau/2,'Y'):
                holed([(-u,v) for u,v in outline],[[(-u,v) for u,v in window]],cast_deep,10,.2)
            ring(outline,2.2,4.6,cast_grey)
            ring(window,1.5,6,cast_grey,6)
            worn([(u,v,7.2) for u,v in window+window[:1]],36,fitting,(.25,.6),(2,18))
            worn([(u,v,6.6) for u,v in outline+outline[:1]],50,fitting,(.25,.8),(2,20))
            # The tread, with ribs worn at the middle.
            solid(inset(window,-1),-8,3.4,rubber,.8)
            for i in range(10):
                v = -half+33+i*11.2
                solid(pill(0,v,82,5.6,1.6,2),3,8.6,rubber,1.4)
                for _ in range(5):
                    u, l = dice.gauss(0,18), dice.uniform(3,20)
                    if abs(u)+l < 39:
                        stroke(u,v+dice.uniform(-1.2,1.2),u+l,v+dice.uniform(-1.2,1.2),8.75,dice.uniform(.3,.9),dice.choice((rail,rim,plate)))
            # Rest for the heel: a ledge toward the pilot with cheeks.
            solid(pill(0,-half+9,w+2,15,3,3),0,26,cast_grey,2)
            solid(pill(0,-half+9,w-18,7,2,3),25,28,rubber,1)
            for u in (-w/2+3.4,w/2-3.4):
                prism_ = rounded([(-half+4,4),(-half+4,25),(-half+18,25),(-half+64,5)],4,3)
                prism(prism_,u,5,cast_grey,1.2)
            chips(inset(ccw(pill(0,-half+9,w+2,15,3,3)),1.6),26,26,fitting,(.3,.9),(3,20))
            for u in (-49.5,49.5):
                fast(u,half-12,2.6,6)
                fast(u,-half+28,2.6,6)
            for _ in range(26):
                flake(dice.choice((-50,50))+dice.uniform(-4,4),dice.uniform(-half+24,half-4),6.2,dice.uniform(.3,1.6),dice.choice((fitting,cast_deep,primer,cast_deep)))
        # Arms behind the plate, up to the carriage and down to the brake cylinder.
        for u in (-36,36):
            tube(arc([(x+u,772,-812),(x+u,800,-770),(x+u,806,-720),(x+u,792,-676)],5),8,cast_deep,12)
            rod((x+u-8,792,-676),(x+u+8,792,-676),15,cast_grey,20)
        rod((x-46,792,-676),(x+46,792,-676),7,steel,14)
        rod((x,784,-820),(x,860,-876),11,casting,18); rod((x,770,-808),(x,784,-820),5,steel,12)
        rod((x,860,-876),(x,890,FLOOR),7,fitting,12)
        tube(arc([(x+12,846,-862),(x+30,850,-820),(x+34,900,-760),(x+20,FRONT-6,-780)],5),3.6,rubber,8)


def hangers():
    """Pale castings under the display that hold the pedals: cheeks, a drum, guide rods with their
    springs and the carriage that the crank moves."""
    for s in (-1,1):
        X = lambda u: s*u
        cheek = [(636,-484),(742,-476),(776,-560),(806,-640),(812,-690),(782,-706),(764,-676),(742,-612),(694,-572),(648,-556),(630,-520)]
        for u,inner in ((126,1),(232,-1)):
            prism(rounded(cheek,9,3),X(u),9,cast_grey,1.6)
            # Ribs and bosses on the face that looks at the middle.
            side = X(u)-s*5.4
            pts = inset(ccw(rounded(cheek,9,3)),5)
            tube([(side,y,z) for y,z in pts+pts[:1]],2.6,cast_grey,7)
            for a,b in (((660,-500),(730,-590)),((736,-490),(672,-556)),((752,-600),(796,-690))):
                tube([(side,*a),(side,*b)],2.8,cast_grey,7)
            for y,z,r in ((662,-520,15),(792,-676,17),(738,-556,8)):
                with laid((X(u)-s*4,y,z),(0,-s,0),(0,0,1)):
                    turned(0,0,[(r,-1),(r,4),(r-2,5.6),(r*.5,5.8)],cast_grey,24)
                    hexbolt(0,0,r*.36,5.6)
            for y,z in ((650,-536),(700,-486),(752,-530),(786,-610),(752,-628)):
                with laid((side,y,z),(0,-s,0),(0,0,1)):
                    fast(0,0,3.4,.4)
            run = [(X(u),y,z) for y,z in ccw(rounded(cheek,9,3))]
            worn([p for p in run if p[2] > -570],22,fitting,(.4,1),(2,16))
        # Drum between the cheeks, with bands and an oil cap.
        rod((X(122),662,-520),(X(240),662,-520),21,cast_deep,36)
        for a,b,r,coat in ((132,142,24,cast_grey),(214,226,24,cast_grey),(160,164,22,cast_grey),(194,198,22,cast_grey),(142,144,22,shroud),(212,214,22,shroud)):
            rod((X(a),662,-520),(X(b),662,-520),r,coat,36)
        rod((X(240),662,-520),(X(250),662,-520),13,steel,24)
        with tilted(X(179),648,-504,0,.75):
            turned(0,0,[(9,0),(9,6),(7.6,7.6),(5,8)],fitting,20); cap(0,0,7.8,5.4,brass,16)
        for _ in range(12): # Knocks and dirt on the drum.
            q, u = dice.uniform(2.2,4.4), dice.uniform(146,206)
            c = Vector((X(u),662+21.1*cos(q),-520+21.1*abs(sin(q))))
            tube([c,c+Vector((dice.uniform(1,7),0,0))],dice.uniform(.15,.4),dice.choice((fitting,fitting,casting)),5)
        # Web with openings behind the rods.
        with tilted(X(179),716,-626,0,-.98):
            wide, high = 100, 128
            slots = [ccw(pill(u,v,30,42,7,4)) for u in (-24,24) for v in (-30,26)]
            holed(ccw(pill(0,0,wide,high,4,2)),slots,cast_grey,0,7,cast_deep)
            for h in slots:
                ring(h,1.5,.2,cast_grey,6)
            solid(pill(0,-2,6,high-14,2,2),-1,5,cast_grey,1)
            solid(pill(0,-2,wide-6,6,2,2),-1,5,cast_grey,1)
            speckle(-46,46,-60,60,.15,40,(cast_deep,fitting,primer),(.4,2),.4)
        # Guide rods; the upper half of each is inside its spring.
        for u in (154,204):
            a, b = Vector((X(u),650,-548)), Vector((X(u),772,-712))
            d = (b-a).normalized()
            rod(a,b,5,rail,16)
            spring(a+d*8,a+d*112,10.6,1.7,7,fitting)
            collar(a,b,((-2,9,12.5,cast_deep),(110,120,12.5,cast_grey),(120,126,9,brass)))
        # Carriage and the toothed bar of the adjuster.
        box(X(179),776,-694,104,40,26,cast_grey,5)
        for u in (142,216):
            with local(X(u),770,-694):
                hexbolt(0,0,4.6,0)
        with tilted(X(179),700,-606,0,-.93):
            solid(pill(0,-26,13,118,2,2),2,9,fitting,1)
            for i in range(17):
                quad([(-5,-80+i*6.6,9.2),(5,-80+i*6.6,9.2),(5,-77.4+i*6.6,9.2),(-5,-77.4+i*6.6,9.2)],shroud,(0,0,1))
        # Motor of the adjuster at the outer side, and its lead.
        a, b = (X(236),700,-576), (X(236),782,-640)
        collar(a,b,((-6,8,17,cast_grey),(8,74,15,caps),(74,84,17,cast_grey),(84,92,8,steel)))
        tube(arc([(X(238),690,-566),(X(250),676,-540),(X(246),690,-500),(X(236),710,-474)],5),3.4,orange,8)
        tube(arc([(X(120),648,-540),(X(116),636,-520),(X(118),650,-492),(X(128),690,-474)],5),2.4,teal,8)
        # Crank toward the pilot.
        rod((X(222),640,-552),(X(222),612,-572),6,fitting,16)
        with laid((X(222),612,-572),(1,0,0),(0,.58,.81)):
            solid(pill(0,0,30,14,6,4),0,6,cast_deep,1.4)
            rod((-9,0,5),(-9,0,26),4.6,caps,16)


# --- Pan and cushion -------------------------------------------------------------------------------------------------
LEAN = .24
CUSHION = dense(ccw(rounded([(-204,-128),(204,-128),(208,40),(204,266),(72,266),(60,204),(-60,204),(-72,266),(-204,266),(-208,40)],30,6)),8)
FALL = 30 # Of the rounded edge.
PADS = [dense(ccw(rounded([(s*78,288),(s*198,288),(s*192,324),(s*90,324)],14,4)),7) for s in (-1,1)]


def seat_top(x, y):
    """Two ridges under the thighs with a valley between them, rising to the knees."""
    ramp = smooth((y+50)/250)
    ridge = 36*exp(-((abs(x)-108)/50)**2)*(.6+.4*ramp)
    front = -20*max(0,(y-222)/44)**2
    slack = noise.noise(Vector((x*.010,y*.012,4)))*6+noise.noise(Vector((x*.022,y*.034,9)))*3.4+noise.noise(Vector((x*.06,y*.05,1)))*1.2
    worn_ = 9*exp(-((abs(x)-100)/60)**2-((y-60)/52)**2) # Where the pilot sits.
    folds = sum(d*fold(x,y,a,b,r) for a,b,r,d in FOLDS)
    return -674+ridge+30*ramp+front+slack-worn_-folds


FOLDS = [((-30,150),(-150,196),10,4),((-24,96),(-120,120),9,3),((26,140),(140,176),10,4),((22,60),(110,84),9,3),((-196,120),(-140,150),9,3),((196,90),(140,110),9,3),((-60,20),(-14,60),8,3),((60,10),(16,40),8,3),((190,220),(150,190),8,3)]


def seat_low(x, y):
    return seat_top(x,y)-FALL


IN_CUSHION = border(CUSHION)


def resting(x, y):
    """Height of the cover at any place of the seat."""
    d = IN_CUSHION(x,y)
    return raised(x,y,d,seat_top,seat_low,28) if d > 0 else -712


def pan():
    solid(ccw(rounded([(-196,-150),(196,-150),(196,240),(-196,240)],14,4)),FLOOR+1,-752,casting,2)
    tray = ccw(rounded([(-209,-150),(209,-150),(209,270),(-209,270)],20,5))
    solid(tray,-756,-711,casting,2.4)
    tube([(x,y,-722) for x,y in tray+tray[:1]],3,rail,8)
    chips(inset(tray,2),-711,50,fitting,(.3,.9),(2,20))
    # Front of the box under the cushion, with fasteners and a lid.
    with tilted(0,240,-826,0,tau/4), local(0,0,0,tau/2,'Y'):
        solid(pill(0,0,300,120,8,3),-1,3,casting,1.4)
        for u in (-138,-70,70,138):
            for v in (-50,50):
                fast(u,v,4,2.8)
        say(0,8,'АВАРИЙНЫЙ ЗАПАС',7,3.1)
    seam_ = [(0,y) for y in range(-116,196,7)]
    side = [[(p.x,p.y) for p in arc([(s*u,v,0) for u,v in ((172,-100),(176,0),(172,110),(166,226))],10)] for s in (-1,1)]
    quilt(CUSHION,seat_top,seat_low,28,20,None,4.7,[seam_]+side,2.2,12)
    height = lambda x,y: resting(x,y)+.4
    for line in [seam_]+side:
        for d in (-4.4,4.4):
            stitches([(x+d,y) for x,y in line],height,6.4,3.8,thread_pale)
    line = inset(CUSHION,24)
    stitches(line+line[:1],height,6.4,3.8,thread_pale)
    skirt(CUSHION,seat_low,30,cover)
    cord(CUSHION,lambda x,y: seat_low(x,y)-.6,2.4,hem)
    cord(CUSHION,lambda x,y: seat_low(x,y)-26,2.4,hem)
    # Small pads before the knees, on a bracket.
    for s,outline in zip((-1,1),PADS):
        top = lambda x,y: -646+noise.noise(Vector((x*.03,y*.04,6)))*5-((y-300)/26)**2*4
        quilt(outline,top,lambda x,y: -676,15,0,None,4.7,(),2,9)
        skirt(outline,lambda x,y: -676,22,cover)
        cord(outline,lambda x,y: -676.6,2.2,hem)
        box(s*138,300,-698.5,96,58,8,casting,3)
        # Garter that hangs before it.
        web([(s*138,326,-690),(s*140,334,-730),(s*136,330,-790),(s*128,300,-830),(s*126,252,-846)],38,(1,0,0),(0,1,0),n=6,tones=(olive_tape,)*3,rib=6,edges=False,seed=s)


# --- Firing handles -------------------------------------------------------------------------------------------------------
LOOP = [(12,62),(3,88),(0,124),(3,156),(17,179),(46,187),(74,179),(90,156),(91,126),(77,90),(64,64),(40,54)]


@contextmanager
def grips(s):
    """Frame of one handle: outward, up along it, and toward the pilot."""
    with tilted(s*5,222,-698,0,tau/4-.36), local(0,0,0,-s*.07), local(0,0,0,s*.10,'Y'):
        yield


def handles():
    box(0,252,-712,128,84,60,casting,6)
    box(0,248,-700,118,68,14,rubber,8)
    for s in (-1,1):
        with grips(s):
            outer = ccw(closed([(s*u,v) for u,v in LOOP],6))
            inner = inset(outer,17)
            hoop_solid(outer,inner,12.5,red,3.4)
            z = 6.55
            # Words on the arch, read from left to right.
            line = lambda k: sorted([p for p in inset(outer,k) if p[1] > 132],key=lambda p: p[0])
            along(line(5.9),'ТЯНУТЬ ТОЛЬКО ПРИ',4.5,.46 if s > 0 else .54,z)
            along(line(11.9),'КАТАПУЛЬТИРОВАНИИ',4.1,.46 if s > 0 else .54,z)
            for v in (152,140,128,116): # Holes in the outer leg.
                u = max(s*p[0] for p in inset(outer,8.5) if abs(p[1]-v) < 9)
                turned(s*u,v,[(3.4,z-.3),(3,z+.25),(2.5,z-.1)],red,14)
                cap(s*u,v,z,2.6,shroud,14)
            worn([(u,v,5.2) for u,v in inset(outer,.6) if v > 90],26,orange,(.2,.45),(1,7))
            worn([(u,v,5.4) for u,v in inset(inner,-.8) if v > 90],16,rail,(.2,.5),(1,8))
            sheath(s)
    # White cord that ties the two loops.
    ends = []
    for s in (-1,1):
        with grips(s):
            for v in (130,134.6,139):
                tube([Vector((s*(9+11.4*cos(a)),v+1.4*sin(a),8.4*sin(a))) for a in [k*tau/18 for k in range(19)]],1.9,cord_white,7)
            ends.append(frame_() @ Vector((s*1,134,7.6)))
    a, b = ends
    m = (a+b)/2+Vector((0,-3,2))
    for d in (-2,1.6):
        tube(arc([a+Vector((0,0,d)),m+Vector((0,-2,d*1.8)),b+Vector((0,0,-d))],6),1.9,cord_white,7)
    loft([oval(m.x,m.y-1,m.z+h,r,r*.9,16) for h,r in ((-5,2),(-3.4,5),(0,6.2),(3.4,5),(5,2))],cord_white)
    tube(arc([m,m+Vector((9,-9,4)),m+Vector((22,-16,-1)),m+Vector((33,-18,-10))],6),1.8,cord_white,7)
    tube(arc([m,m+Vector((-7,-10,3)),m+Vector((-13,-19,-5)),m+Vector((-12,-24,-18))],6),1.8,cord_white,7)


def sheath(s):
    """Tall sleeve of black hide around the lower part of a loop, with stitched edges."""
    n, m = 48, 12
    middle, half, deep = (lambda t: s*(33+13*t)), (lambda t: 30+23*t**.7), (lambda t: 14+5*t)
    def spot(t, a, k=1, down=0):
        """Around the sleeve from the side of the pilot; the edges are drawn out flat."""
        u, w = sin(a), cos(a)
        x = middle(t)+half(t)*u*k
        crease = noise.noise(Vector((x*.045,t*4.5,s*5+(3 if w > 0 else 9))))*3.6*min(1,t*2)+noise.noise(Vector((x*.11,t*11,s*3)))*1.2
        h = (deep(t)*abs(w)**1.35+crease*abs(w))*k*(1 if w > 0 else -1)
        return x, t*(112+s*x*.24)-down, h
    ring_ = lambda t,k=1,down=0: [spot(t,i*tau/n,k,down) for i in range(n)]
    loft([ring_(j/m) for j in range(m+1)]+[ring_(1,.965,-.6),ring_(1,.93,.4),ring_(1,.91,26)],hide)
    rim_ = ring_(1,1,3)
    tube([(x,y,h) for x,y,h in rim_+rim_[:1]],1.5,hide,7)
    front = lambda t,q: Vector(spot(t,q))
    def sewn(run):
        for a,b in zip(run[::2],run[1::2]):
            seam_dash(a+Vector((0,0,.5)),b+Vector((0,0,.5)),None,Vector((0,0,1)),belt_dark,.8)
    for q in (-1.16,1.16): # Along both edges, and below the hem.
        sewn([front(.04+i*.0235,q) for i in range(40)])
    sewn([front(.93,-1.2+i*.052) for i in range(47)])
    # Strap of the same hide across the foot, with a stud.
    run = [spot(.22,-1.45+i*.29,1.09) for i in range(11)]
    web(run,15,(0,1,0),(0,0,1),n=3,thick=2,rib=9,tones=(hide,)*3,edges=False,wave=0)
    x, y, h = spot(.22,0,1.09)
    with local(x,y,h+1):
        turned(0,0,[(5,0),(4.6,1.8),(3,2.6)],fitting,18); cap(0,0,2.4,3.2,rim,12)


# --- Harness --------------------------------------------------------------------------------------------------------------------
def lap(x, y, h):
    """Place of a strap whose middle is `h` above the cushion."""
    return x, y, max(resting(x+u,y+v) for u in (-14,0,14) for v in (-8,0,8))+h


def frame_buckle(place, x, y, w=62, h=34, coat=None, bar=7, thick=4.6):
    """Flat frame that a strap passes through."""
    with laid(place,x,y):
        outer = ccw(pill(0,0,w,h,6,4))
        hoop_solid(outer,ccw(pill(0,0,w-bar*2,h-bar*2,3,4)),thick,fitting if coat is None else coat,1.3)
        chips(outer,thick/2,14,steel,(.25,.7),(2,12))


def thigh_straps():
    """Broad webbing over both thighs, sewn to a dark bar at the rear, with a pad before the knee."""
    for s in (-1,1):
        X = lambda y: s*(116-(y+30)*.115)
        path = [lap(X(-26),-26,9),lap(X(-6),-6,5)]+[lap(X(y),y,3.4) for y in (20,50,85,120,160,200,228)]+[(X(250),252,-652),(X(270),277,-682),(X(272),280,-716),(X(272),274,-750)]
        rows = web(path,50,(1,s*.115,0),(0,.3,1),n=8,seed=3+s,rib=3.4,wave=1.2)
        # Sewn end in five rows of thick thread.
        over(rows,.012,.15,52.5,1.8,sewn_end,1.8)
        part_ = span(rows,.02,.145)
        for k in range(1,6):
            c,u,m = part_[round((len(part_)-1)*k/6)]
            d = u.cross(m).normalized()
            for i in range(7):
                p = c+u*(-20+i*6.4)+m*4.9
                seam_dash(p-d*.8,p+u*5+d*.9,None,m,thread,1.7)
        c,u,m = rows[0]
        d = m.cross(u) if m.cross(u).y > 0 else u.cross(m)
        frame_buckle(c-d*7+m*3,u,d,68,30,gloss,6.5,4.4)
        rod(c-d*3-u*29+m*3,c-d*3+u*29+m*3,2.6,fitting,12)
        # The pad: grey body with a pocket, and a darker flap at its front.
        way, side = Vector((-s*.115,1)).normalized(), Vector((1,s*.115)).normalized()
        middle = Vector((X(152),152))
        def outline(a, b, w, r):
            return ccw([tuple(middle+side*u+way*v) for u,v in rounded([(-w,a),(w,a),(w,b),(-w,b)],r,4)])
        def strap_height(x, y):
            p = Vector((x,y))-middle
            t = p.dot(way)
            q = middle+way*t
            return lap(q.x,q.y,0)[2]*.65+max(resting(x,y),lap(q.x,q.y,0)[2]-9)*.35
        puff = lambda x,y: strap_height(x,y)+13+noise.noise(Vector((x*.05,y*.05,s)))*2.2
        body = dense(outline(-66,48,37,5),6)
        pocket = dense(outline(-38,40,17,2),6)
        quilt(body,puff,lambda x,y: strap_height(x,y)+4.6,8,6,padding,6,[pocket+pocket[:1]])
        skirt(body,lambda x,y: strap_height(x,y)+4.6,6,padding_deep)
        cord(body,lambda x,y: strap_height(x,y)+4.8,1.4,padding_deep)
        flap_ = dense(outline(26,82,36,8),6)
        quilt(flap_,lambda x,y: puff(x,y)+3.8,lambda x,y: strap_height(x,y)+9.4,6,5,padding_deep,6)
        skirt(flap_,lambda x,y: strap_height(x,y)+9.4,8,padding_deep)
        cord(flap_,lambda x,y: strap_height(x,y)+9.4,1.4,padding_deep)
        for line,h in ((inset(body,8.4),12.5),(inset(pocket,-3),11.9),(inset(flap_,7.4),16.3)):
            stitches(line+line[:1],lambda x,y,h=h: strap_height(x,y)+h+noise.noise(Vector((x*.05,y*.05,s)))*2.2,5.6,3.4,belt_pale,.7)


def lock():
    """Dark buckle in the middle, the lap belts that lead to it and the lower ends of the shoulder straps."""
    place = Vector(lap(0,-8,17))
    for s in (-1,1):
        run = [(s*216,-66,-706),(s*208,-60,-676),lap(s*186,-56,4),lap(s*150,-50,4),lap(s*116,-43,4),lap(s*84,-32,4),lap(s*58,-20,8)]
        rows = web(run,44,(-s*.18,1,0),(0,0,1),n=8,seed=12+s,rib=3.4)
        over(rows,.80,.97,46.4,1.7,tape,1.8)
        c,u,m = rows[-1]
        frame_buckle(c+Vector((-s*10,1,2)),(0,1,0),(-s,0,.1),54,24,None,6)
        # Tongue that goes into the buckle.
        a, b = place+Vector((s*30,0,-7)), c+Vector((-s*20,2,2))
        with laid((a+b)/2,(b-a),(0,1,0) if s > 0 else (0,-1,0)):
            solid(pill(0,0,(b-a).length+6,30,3,3),-2,2,fitting,1)
    with laid(place,(1,0,0),(0,1,.12)):
        body = ccw(rounded([(-34,-30),(34,-30),(40,0),(34,30),(-34,30),(-40,0)],9,4))
        solid(body,-17,-1,casting,2)
        solid(inset(body,3),-2,5,gloss,2)
        chips(inset(body,5),5,46,fitting,(.25,.7),(2,14))
        turned(0,-2,[(21,4.8),(21,8),(19.6,9.4),(17,9.6),(16,7)],fitting,40)
        loft([oval(0,-2,z,r,r,40) for z,r in ((5,15.4),(11,15.4),(12.4,14.2),(12.6,11))],caps)
        say(0,-2,'НАЖАТЬ',4.4,12.9)
        speckle(-32,32,-26,26,5.15,60,(rim,rail,fitting),(.2,.9),.6,inside=inset(body,6))
        for u in (-28,28):
            for v in (-18,18):
                fast(u,v,2.8,4.9)


# --- Back, head box and rails ---------------------------------------------------------------------------------------------------
UP = Vector((0,-LEAN,1)).normalized()
OUT = Vector((0,1,LEAN)).normalized()
ORIGIN = Vector((0,-152.4,-440))


def back_at(x, v, h):
    """Place at a height along the back, `h` before its board."""
    return tuple(ORIGIN+Vector((x,0,0))+UP*v+OUT*h)


def on_back(x=0, v=0, h=0):
    """Frame on the back of the seat, seen by who looks aft: its first axis points left."""
    return laid(back_at(x,v,h),(-1,0,0),UP)


HALVES = [dense(ccw(rounded([(s*3,-226),(s*160,-226),(s*180,-60),(s*176,130),(s*150,262),(s*3,262)],22,5)),9) for s in (-1,1)]
IN_HALVES = [border(o) for o in HALVES]


def back_top(u, v):
    a = abs(u)
    pillow = 9*exp(-((a-92)/52)**2)+8*max(0,min(1,(a-128)/30))
    channels = sum(4*exp(-((v-c)/9)**2) for c in (-120,10,140))
    slack = noise.noise(Vector((u*.013,v*.012,21)))*5+noise.noise(Vector((u*.04,v*.035,5)))*2.4
    return 30+pillow-channels+slack+10*exp(-((v+90)/90)**2)


def before_back(x, v, h):
    """Place before the cushions of the back."""
    def swell(u, w):
        d = max(f(u,w) for f in IN_HALVES)
        return raised(u,w,d,back_top,lambda *_: 8,24) if d > 0 else 14
    return back_at(x,v,h+max(swell(-x+a,v+b) for a in (-20,0,20) for b in (-12,0,12)))


def back():
    with on_back():
        solid(ccw(rounded([(-188,-262),(188,-262),(196,60),(180,300),(-180,300),(-196,60)],18,4)),-34,0,casting,2)
        for outline in HALVES:
            quilt(outline,back_top,lambda *_: 8,24,18,None,6.2,(),2.2,23)
            skirt(outline,lambda *_: 8,7,cover)
            cord(outline,lambda *_: 7.6,2.4,hem)
            line = inset(outline,21.6)
            stitches(line+line[:1],lambda u,v: raised(u,v,21,back_top,lambda *_: 8,24)+.5,7,4.2,thread_pale)
        # Box behind the shoulders with the slots of the straps.
        solid(ccw(rounded([(-184,274),(184,274),(176,372),(-176,372)],10,3)),-90,10,casting,3)
        for s in (-1,1):
            holed(ccw(pill(s*70,312,86,32,8,4)),[ccw(pill(s*70,312,66,16,6,4))],rail,13,4)
            solid(pill(s*70,312,70,20,6,4),9,11.5,shroud,.2)
            for u in (-38,38):
                fast(s*70+u,312,2.6,13)
        for u in (-164,-16,16,164):
            for v in (288,358):
                fast(u,v,3.8,10)
        with local(0,346,10.4):
            say(0,0,'НЕ СТАВИТЬ ПРЕДМЕТЫ',5,.2)
        for u in (-10,10): # Lines of the inertia reel.
            tube(arc([(u*13,372,-4),(u*12.8,356,18),(u*12.6,320,17),(u*12.8,284,12),(u*13,268,-20)],5),4.6,rubber,8)


def shoulder_straps():
    for s in (-1,1):
        X = lambda v: s*(70+(312-v)*.045)
        run = [back_at(s*70,312,4),back_at(s*70,300,20)]+[before_back(X(v),v,h) for v,h in ((262,9),(220,6),(170,5),(110,5),(60,6),(14,8))]
        rows = web(run,47,(1,0,0),(0,1,.3),n=8,seed=30+s,rib=3.4)
        over(rows,.80,.985,49.4,1.8,sewn_end,1.8)
        part_ = span(rows,.82,.97)
        for k in range(1,5):
            c,u,m = part_[round((len(part_)-1)*k/5)]
            d = u.cross(m).normalized()
            for i in range(6):
                p = c+u*(-18+i*6.4)+m*4.9
                seam_dash(p-d*.8,p+u*5+d*.9,None,m,thread,1.6)
        # Steel adjuster, then the lower strap over the hip to the middle.
        place = before_back(X(-4),-4,13)
        frame_buckle(place,(-1,0,0),UP,64,46,None,7,5)
        with laid(place,(-1,0,0),UP):
            for v in (-8,8):
                rod((-27,v,2),(27,v,2),3.6,steel,14)
            solid(pill(0,-21,50,10,3,3),2,8,rail,1.4)
        run = [before_back(X(v),v,h) for v,h in ((-10,12),(-34,7),(-80,5),(-130,6),(-168,9))]+[(s*76,-74,-618),lap(s*74,-54,14),lap(s*73,-34,13),lap(s*72,-16,5)]
        rows = web(run,40,(1,0,0),(0,.6,.6),n=8,seed=40+s,rib=3.4)
        over(rows,.84,.985,42.4,1.7,tape,1.8)
        # Bar tack where it closes around the lap belt.
        c,u,m = rows[-4]
        d = u.cross(m).normalized()
        for k in (-3,3):
            for i in range(5):
                p = c+u*(-15+i*6.4)+m*3.6+d*k
                seam_dash(p-d*.8,p+u*5+d*.9,None,m,thread,1.5)


HEAD = dense(ccw(rounded([(-122,-84),(122,-84),(132,40),(112,92),(-112,92),(-132,40)],24,5)),8)


def head_box():
    """Black box of the parachute with its padded front, and the guards beside the head."""
    tip = Vector((0,-.14,1)).normalized()
    with laid((0,-292,34),(-1,0,0),tip):
        def top(u, v):
            return 34-7*exp(-(u/50)**2-(v/80)**2)+noise.noise(Vector((u*.016,v*.02,51)))*4-5*fold(u,v,(-100,14),(100,14),7)
        quilt(HEAD,top,lambda *_: 10,24,16,hide,7.4)
        skirt(HEAD,lambda *_: 10,24,hide)
        cord(HEAD,lambda *_: 9.4,2.2,tape)
        line = inset(HEAD,19)
        stitches(line+line[:1],lambda u,v: raised(u,v,19,top,lambda *_: 10,24)+.4,7,4.2,belt_dark,.8)
        shape = ccw(rounded([(-172,-116),(172,-116),(172,90),(140,138),(-140,138),(-172,90)],14,4))
        solid(shape,-170,-12,casting,4)
        chips(inset(shape,3),-12,50,rim,(.4,1.1),(2,14))
        for u in (-156,156):
            for v in (-98,-36,26,84):
                fast(u,v,3.8,-12)
        for u in (-90,-30,30,90):
            fast(u,120,3.8,-12)
        with local(0,108,-11.8):
            say(0,0,'ПАРАШЮТ',5,.2)
        for s in (-1,1):
            # Guard: a bent plate that comes forward beside the head, padded inside.
            wing = [(-96,0),(-96,58),(-70,92),(40,92),(86,52),(86,0)]
            with local(s*158,0,-12), local(0,0,0,tau/4,'Z'), local(0,0,0,tau/4,'X'):
                outline = ccw(rounded(wing,14,4))
                solid(outline,-5,5,casting,1.6)
            side = [(u,h) for u,h in ccw(rounded([(-84,8),(-84,54),(-62,80),(34,80),(74,46),(74,8)],12,4))]
            with laid((s*152.4,0,-12),(0,-s,0),(0,0,1)):
                shape_ = dense(ccw([(-s*u,h) for u,h in side]),8)
                quilt(shape_,lambda u,v: 11+noise.noise(Vector((u*.03,v*.03,s)))*2,lambda *_: 2,9,7,hide,7.4)
                cord(shape_,lambda *_: 2,1.6,tape)


def rails():
    """Tubes of the seat that steady it after it has left, and the guide rails behind it."""
    for s in (-1,1):
        a, b = Vector((s*206,-100,-706)), Vector((s*206,-322,190))
        way = (b-a).normalized()
        rod(a,b,23,casting,32)
        for t in (.06,.30,.56,.80):
            p = a.lerp(b,t)
            rod(p-way*8,p+way*8,25.4,rim,32)
            worn([p+way*8.2+Vector((25*cos(q),25*sin(q),0)) for q in [k*.4 for k in range(9)]],5,fitting,(.2,.5),(2,10))
        rod(b,b+way*18,20,fitting,32); rod(b+way*18,b+way*28,14,shroud,24)
        with laid(a.lerp(b,.45),(-1,0,0),way):
            solid(pill(0,0,15,130,3,3),22,25,pale,.4)
        # The guide rails, wide apart from the tubes.
        prism([(BACK+1,-890),(BACK+190,-890),(BACK+92,170),(BACK+30,190),(BACK+1,-240)],s*112,26,rail,2)
        tube(arc([(s*232,-150,-700),(s*236,-190,-540),(s*238,-230,-380),(s*236,-270,-200),(s*222,-300,-60),(s*180,-330,20)],7),5.4,rubber,10)
        tube(arc([(s*244,-150,-700),(s*247,-196,-520),(s*246,-240,-340),(s*240,-290,-160),(s*220,-330,-50)],7),3.6,cable if s > 0 else casting,8)
        for t in (.2,.42,.66):
            p = a.lerp(b,t)
            box(s*236,p.y-4,p.z,26,22,12,rail,3)


# --- What stands beside the seat -----------------------------------------------------------------------------------------------------------
def side_frames():
    """Dark plates, rods and pipes that fill the gap between the seat and the consoles."""
    side = [(-180,FLOOR+2),(262,FLOOR+2),(280,-760),(268,-706),(232,-694),(60,-690),(-180,-684)]
    for s in (-1,1):
        outline = ccw(rounded(side,14,3))
        prism(outline,s*214,6,casting,1.4)
        edge = sorted([Vector((s*214,y,z)) for y,z in outline if z > -712],key=lambda p: p.y)
        tube(edge,3,rail,8)
        worn([p+Vector((s*1.2,0,2.7)) for p in edge],36,rim,(.25,.7),(2,34))
        for y in range(-160,250,41):
            with local(s*217,y,-706), local(0,0,0,s*tau/4,'Y'):
                rivet(0,0,0,3.2,fitting,1.8)
        lo, hi = sorted((s*211,s*265))
        quad([(lo,BACK+2,-800),(hi,BACK+2,-800),(hi,282,-800),(lo,282,-800)],shroud,(0,0,1))
        quad([(lo,282,-800),(hi,282,-800),(hi,282,FLOOR),(lo,282,FLOOR)],casting,(0,1,0))
        # Dark strip along the console, or the gap shows the far floor.
        prism(rounded([(BACK+2,-802),(281,-802),(281,-770),(230,-742),(BACK+2,-742)],7,3),s*262,3,casting,.9)
        worn([(s*260.6,y,-742.4) for y in (-300,-60,226)],20,rim,(.25,.6),(3,30))
        for k,(r,coat,x,z) in enumerate(((5.4,rim,226,-748),(4,casting,238,-762),(4.6,rubber,250,-752),(3,cable,232,-776),(3.4,steel,246,-778))):
            run = [(s*x,-330,z)]+[(s*(x+dice.uniform(-2.4,2.4)),y,z+dice.uniform(-3,3)) for y in (-160,0,140)]+[(s*x,278,z)]
            tube(arc(run,4),r,coat,8)
        for y in (-240,-110,20,150,246):
            box(s*239,y,-738,46,12,34,casting,2); hexbolt(s*229,y,2.8,-738); hexbolt(s*250,y,2.8,-738)


def lever_plate(s, y0, y1, z):
    """Black block that carries controls beside the cushion."""
    body = ccw(rounded([(s*216,y0),(s*262,y0),(s*262,y1),(s*216,y1)],5,3))
    solid(body,-736,z,casting,2)
    chips(inset(body,1.8),z,34,fitting,(.25,.8),(2,16))
    lo, hi = sorted((s*219,s*259))
    speckle(lo,hi,y0+3,y1-3,z+.15,50,(rim,rail,shroud),(.3,1.6),.5)
    for y in (y0+8,y1-8):
        for x in (223,255):
            fast(s*x,y,2.8,z)


def right_works():
    """Red knob of the emergency oxygen, a pale lever, a black one in an olive cover, and their rods."""
    lever_plate(1,-60,66,-684)
    x, y, z = 238, 36, -684
    turned(x,y,[(17,z),(17,z+4),(14,z+6),(9,z+7),(8,z+20),(6.4,z+21)],rim,30)
    rod((x,y,z+6),(x,y,z+40),5,fitting,18)
    top = z+56
    loft([oval(x,y,h,r,r,44) for h,r in ((top-16,9),(top-13,17),(top-10,21.4),(top-6,22.6),(top-2,22),(top,20.4),(top+.6,17))],red)
    with local(x,y,top+.8,.25):
        disc_word('КИСЛОРОД',14.4,5,.1)
        disc_word('АВАРИЙНЫЙ',14.4,4.4,.1,ink,True)
        cap(0,0,.1,6.6,orange,24); cap(0,0,.2,5.4,red,24)
    worn([(x+22.2*cos(q),y+22.2*sin(q),top-3) for q in [k*tau/30 for k in range(31)]],24,orange,(.2,.5),(1,7))
    # Pale paddle that leans outward.
    x, y = 240, -20
    turned(x,y,[(12,z),(12,z+5),(9,z+8)],rail,24)
    sweep_ = arc([(x,y,z+2),(x+3,y+3,z+20),(x+6,y+8,z+36)],6)
    tube(sweep_,5,fitting,14)
    with laid((x+6,y+9,z+42),(1,0,-.2),(0,.9,.45)):
        body = ccw(rounded([(-15,-15),(15,-15),(12,26),(-12,26)],7,4))
        solid(body,-8,8,pale,3.4)
        chips(inset(body,3),8,14,rim,(.2,.6),(1,8))
        for i in range(5):
            solid(pill(0,-4+i*5.4,17,2,1,2),7,9,pale,.7)
    # Mechanism between the two blocks: cylinders, springs and forks.
    lever_plate(1,98,232,-692)
    rod((228,72,-676),(228,150,-676),9,cast_deep,24); rod((228,150,-676),(228,196,-674),4,steel,14)
    collar((228,72,-676),(228,150,-676),((-5,3,11,rim),(34,39,10,rim),(74,82,11,fitting)))
    spring((247,104,-680),(247,176,-680),7,1.5,11,fitting)
    rod((247,98,-680),(247,206,-680),3.2,steel,12)
    for yy,h,r in ((112,20,5),(190,26,6),(214,16,5)):
        rod((236,yy,-692),(236,yy,-692+h),r,fitting,18)
        loft([oval(236,yy,-692+h+q,k,k,20) for q,k in ((-1,r+3),(3,r+3.6),(6,r+2),(7,r-1))],nickel if r == 5 else caps)
    box(252,214,-676,14,28,18,rail,2)
    # Black lever: its cloth cover is sewn along one side.
    a, b, c = Vector((242,236,-700)), Vector((244,268,-636)), Vector((248,300,-572))
    rod(a,b,7,rail,18)
    turned(242,232,[(15,-692),(15,-686),(11,-682)],rim,26)
    rows, way = [], (c-b).normalized()
    side, out_ = Vector((1,0,0)), Vector((1,0,0)).cross((c-a).normalized())
    for i in range(15):
        t = i/14
        p = a.lerp(c,.22+.60*t)
        k = 1+.03*sin(t*19)+.03*sin(t*41+1)
        flat = 1-.35*max(0,abs(t-.5)*2)**5
        rows.append([p+side*(15*k*flat*cos(q*tau/20)+noise.noise(Vector((q*.9,t*7,3)))*1.6)-out_*(9.5*k*flat*sin(q*tau/20)) for q in range(20)])
    loft(rows,olive_tape)
    for i in range(16):
        t = .04+i*.058
        p = a.lerp(c,.22+.60*t)+out_*(10.8 if out_.z > 0 else -10.8)
        seam_dash(p-side*4,p-side*4+(c-a).normalized()*3.6,None,out_,thread_pale,.8)
    tip = a.lerp(c,.80)
    loft([[p+side*(w*cos(q*tau/20))-out_*(d*sin(q*tau/20)) for q in range(20)] for p,w,d in ((tip,9,6),(tip+way*6,11,7.4),(tip+way*26,11.6,8),(tip+way*36,10,7),(tip+way*41,5,3.6))],caps)
    # Hoses that come up from the rear.
    corrugated([(250,-300,-560),(254,-200,-610),(250,-120,-640),(236,-74,-668)],11,rubber,6,7,12)
    collar((250,-300,-556),(248,-330,-520),((0,20,14,rim),(20,28,16,orange),(28,44,13,casting)))
    tube(arc([(222,-150,-676),(224,-100,-664),(226,-70,-666),(224,-40,-690)],6),4.4,rubber,10)


def left_works():
    """Connectors of the oxygen and of the suit, the seat's height switch, a pale lever and an olive flap."""
    lever_plate(-1,88,226,-690)
    # Corrugated hose from the rear, under the bag, into its connector.
    corrugated([(-240,-330,-430),(-247,-250,-540),(-244,-170,-620),(-238,-90,-664),(-236,0,-676),(-238,80,-664)],14,rubber,6,7.6,14)
    collar((-238,80,-664),(-238,150,-656),((-6,10,17,casting),(10,20,19,blue),(20,38,16,fitting),(38,46,18.6,orange),(46,62,15,rim),(62,70,17,casting)))
    tube(arc([(-238,146,-656),(-240,172,-652),(-242,190,-664),(-242,196,-690)],6),9,rubber,14)
    # Thin lines with coloured collars.
    for k,(x,r,coat,band) in enumerate(((-222,5,cable,orange),(-252,4.4,cord_white,blue),(-230,3.4,rubber,brass))):
        run = arc([(x,-300,-560-k*8),(x-3,-190,-640),(x+4,-70,-676+k*2),(x,40,-680),(x+2,120+k*18,-668),(x,150+k*18,-690)],6)
        tube(run,r,coat,10)
        p, q = run[25], run[26]
        d = (q-p).normalized()
        rod(p-d*9,p+d*9,r+4,fitting,18); rod(p+d*9,p+d*15,r+5,band,18); rod(p-d*15,p-d*9,r+5,band,18)
    # Pale ring that frees the hoses.
    ringed = [Vector((-226+cos(a)*4,-66+22*cos(a),-640+22*sin(a))) for a in [k*tau/30 for k in range(31)]]
    tube(ringed,3.6,cord_white,10)
    rod((-228,-64,-690),(-228,-66,-662),4.6,fitting,14)
    # Switch for the height of the seat.
    with local(-240,206,-690):
        solid(pill(0,0,36,30,3,3),-1,4,rim,1)
        rod((0,2,3),(0,8,24),3.4,fitting,14)
        loft([oval(0,8+h*.25,22+h,r,r,20) for h,r in ((0,3.4),(3,6),(10,6.6),(13,5),(14,2))],red)
        say(0,-9.6,'ВЫШЕ',3,4.2)
    # Pale lever, a cast bar with a rounded end, beside the flap.
    with laid((-250,236,-700),(1,0,0),(-.01,.16,1)):
        bar_ = ccw(rounded([(-7,0),(7,0),(8.4,128),(12,146),(10,158),(-10,158),(-12,146),(-8.4,128)],5,3))
        solid(bar_,-6,6,pale,2)
        solid(pill(0,62,7,92,3,3),5,7.6,pale,.8)
        chips(inset(bar_,1.8),6,20,fitting,(.25,.8),(2,12))
        fast(0,146,3.4,6)
    # Olive flap that stands up, with its black clip.
    with laid((-229,258,-700),(1,0,0),(.02,.13,1)):
        flap_ = dense(ccw(rounded([(-26,0),(26,0),(29,198),(-29,198)],4,3)),6)
        relief = lambda u,v: 7+noise.noise(Vector((u*.05,v*.03,8)))*2-2.4*exp(-((v-66)/4)**2)-2.4*exp(-((v-132)/4)**2)
        quilt(flap_,relief,lambda *_: 2,7,6,olive_tape,5)
        solid(flap_,-7,2.2,olive_tape,1)
        line = inset(flap_,7.4)
        stitches(line+line[:1],lambda u,v: relief(u,v)+.4,5.6,3.4,thread_pale,.7)
        for v in (62,70,128,136):
            stitches([(-22,v),(22,v)],lambda u,w: relief(u,w)+.4,5.6,3.4,thread_pale,.7)
        clip_ = ccw(rounded([(-31,174),(31,174),(31,206),(-31,206)],4,3))
        solid(clip_,-11,13,caps,2)
        chips(inset(clip_,1.8),13,16,rim,(.25,.7),(2,10))
        for u in (-18,-6,6,18):
            solid(pill(u,190,8,14,2,2),12.6,14.4,rail,.6)
        solid(pill(0,14,60,24,4,3),2,11,caps,1.6)
        for u in (-20,20):
            fast(u,14,3.4,11)
    web([(-229,250,-706),(-214,236,-700),(-196,226,-704)],30,(.5,1,0),(0,0,1),n=6,tones=(tape,)*3,rib=6,edges=False)


def bag():
    """Folded khaki bag that lies against the console at the left rear."""
    n, m = 56, 20
    c = Vector((-212,26,-672))
    def spot(a, b):
        """Around, and from the foot to the crown."""
        k, h = cos(b)**.62, sin(b)
        x, y = 50*k*cos(a), 78*k*sin(a)
        slack = noise.noise(Vector((x*.028,y*.028,h*1.6)))*9+noise.noise(Vector((x*.07,y*.06,h*4)))*4
        fold_ = 6*exp(-((y+x*.5-26)/6)**2)*h+5*exp(-((y-x*.4+30)/7)**2)*h
        return c+Vector((x*(1+slack*.007),y*(1+slack*.007),88*h+slack*h-fold_))
    loft([[spot(i*tau/n,j/m*tau/4*.985) for i in range(n)] for j in range(m+1)],sack_cloth)
    # Bound seam across the crown and the flap that closes it.
    for q in (0,.5):
        run = [spot(-tau/4+q,b) for b in [k*tau/4/16 for k in range(17)]]+[spot(tau/4-q*.4,tau/4-b) for b in [k*tau/4/16 for k in range(1,17)]]
        tube([p+Vector((0,0,.6)) for p in run],1.8 if q else 2.4,sack_cloth,8)
        for a,b in zip(run[2:-2:1],run[3:-1:1]):
            seam_dash(a+Vector((4.6,0,1.4)),a.lerp(b,.6)+Vector((4.6,0,1.4)),None,Vector((.3,0,1)),thread_pale,.8)
    with laid(spot(-.5,.75)+Vector((3,-1,1)),(.3,1,0),(-.75,.2,.62)):
        solid(pill(0,0,22,16,3,3),-2,2,sack_cloth,.8)
        turned(0,0,[(4.6,2),(4.2,3.4),(2.4,4)],fitting,18); cap(0,0,3.7,2.6,rim,12)


# --- Bulkhead behind ------------------------------------------------------------------------------------------------------
def behind():
    arch = [(472*cos(i*tau/80),-196+96*sin(i*tau/80)) for i in range(41)]
    outline = [(-492,FLOOR-14),(492,FLOOR-14),(492,-262),(472,-256)]+arch+[(-472,-256),(-492,-262)]
    loft([[(x,y,z) for x,z in outline][::-1] for y in (BACK-18,BACK)],shell,False)
    tube([(x,BACK+3,z) for x,z in arch],7,teal,12)
    for z in (-330,-470,-620):
        for s in (-1,1):
            box(s*378,BACK+7,z,218,17,16,teal,1.5)
    for x in (-476,-268,-60,60,268,476):
        box(x,BACK+10,-234,18,23,660,shell,2)
        for i in range(17):
            with tilted(x,BACK+21.5,-252-i*38,tau/2,tau/4):
                rivet(0,0,0,3,fitting if i%5 == 2 else teal,1.2)
    for s in (-1,1):
        # Dark box with plugs, over a louvred plate.
        box(s*392,BACK+30,-492,112,58,118,caps,5)
        with tilted(s*392,BACK+59.2,-550,tau/2,tau/4):
            for u in (-46,46):
                for v in (-48,48):
                    fast(u,v,3.6,0)
            solid(pill(0,32,66,26,2,2),-1,1,pale,.2)
            say(0,32,'БЛОК 7' if s < 0 else 'БЛОК 9',6,1.2,plate)
            for u in (-26,2,30):
                turned(u,-20,[(12,0),(12,9),(10,11)],rim,20)
                tube(arc([(u,-20,6),(u,-24,17),(u,-44,16),(u*1.1,-70,-8),(u*1.2,-110,-30),(u*1.3,-240,-40)],5),4.6,rubber,9)
        with tilted(s*392,BACK+3,-400,tau/2,tau/4):
            solid(pill(0,0,140,104,6,3),-1,3,casting,1.2)
            for i in range(7):
                with local(0,-36+i*12,3,.55,'X'):
                    box(0,0,2,112,11,2,rim,1)
            for u in (-62,62):
                for v in (-44,44):
                    fast(u,v,3.6,2.9)
        # Bottles in their bands.
        for k,(x,r,z0,z1) in enumerate(((316,27,-800,-500),(300,19,-470,-330))):
            loft([oval(s*x,BACK+44,z,q,q,32) for z,q in ((z0,r*.7),(z0+10,r),(z1-26,r),(z1-10,r*.78),(z1,r*.4),(z1+16,r*.4))],bottle if k == 0 else pale)
            for z in (z0+40,z1-60):
                turned(s*x,BACK+44,[(r+.4,z),(r+2.4,z+1),(r+2.4,z+11),(r+.4,z+12)],fitting,32)
            tube(arc([(s*x,BACK+44,z1+12),(s*x,BACK+50,z1+34),(s*(x-24),BACK+40,z1+44),(s*(x-60),BACK+30,z1+20),(s*(x-80),BACK+30,z1-120)],6),4,steel,9)
        for k in range(4): # Pipes along the wall.
            x = s*(452-k*12)
            tube(arc([(x,BACK+24,-880),(x-s*3,BACK+26,-700),(x+s*2,BACK+24,-480),(x-s*20,BACK+26,-300),(s*(330-k*10),BACK+22,-222+k*4)],6),(5.4,4,3.4,4.4)[k],(steel,rubber,cable,casting)[k],9)
            for z in (-820,-620,-460):
                if k == 1:
                    box(x-s*6,BACK+34,z,54,30,10,rim,2)
    # Hood over the bay behind the shoulders, under the canopy.
    rows = [[(x*k,y,h+z) for x,h in arch] for y,k,z in ((BACK-14,1,0),(BACK-60,1,12),(BACK-240,1,14),(BACK-420,.98,-6))]
    loft(rows+[[(x*.9,BACK-430,h-60) for x,h in arch]],shell,False)
    for s in (-1,1):
        box(s*150,BACK-150,-54,120,170,60,caps,8)
        for y in (-200,-100):
            rod((s*90,BACK+y,-64),(s*210,BACK+y,-64),5,steel,14)
    tube(arc([(-90,BACK-150,-70),(-40,BACK-120,-66),(40,BACK-180,-66),(90,BACK-150,-70)],8),9,rubber,14)


for draw in (floor_,front_wall,under_panel,pedals,hangers,pan,handles,thigh_straps,lock,back,shoulder_straps,head_box,rails,side_frames,right_works,left_works,bag,behind):
    before = sum(len(ids)-2 for ids in faces)
    draw()
    print('# %s: %d' % (draw.__name__,sum(len(ids)-2 for ids in faces)-before))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
build('Felon seat', str(Path(__file__).with_suffix('.glb')), 'Felon', lit=True)

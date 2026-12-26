"""Mirage 2000 ejection seat and what is around it: the floor, the bulkheads in front and behind,
the rudder pedals and the space under the instrument panel.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import atan2, cos, exp, hypot, radians, sin, tau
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

for coat,rgb in [(shell,'66707b'),(rail,'34373a'),(rim,'666b6c'),(plate,'34373a'),(rubber,'2a2c2e'),(nickel,'b9bab7'),(grip,'3a3d40'),(ink,'e4e4da'),(red,'b8382a'),(safety,'c9a22a')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a9aaa8', .5, .38)
shroud = paint('Shroud', '18191b', .02, .95, .02)
# Coated canvas of the thighs. The name keeps the light of its folds in one piece.
canvas = paint('Satin nylon', '74733a', .0, .78)
canvas_side = paint('Seat cover', '65642f', .0, .85) # Same cloth, on the steep sides.
canvas_seam = paint('Cushion seam', '4d4c26', .0, .9)
# Mesh of the survival pack and of the back.
cloth_mid = paint('Satin nylon', '4f4f2a', .0, .9)
cloth_pale = paint('Satin nylon', '56562e', .0, .9)
cloth_deep = paint('Satin nylon', '494926', .0, .9)
cover = paint('Seat cover', '43431f', .0, .9)
hem = paint('Cushion seam', '3a3a20', .0, .9)
cell = paint('Cushion seam', '424222', .0, .95)
belt = paint('Cover seams', '34363b', .0, .8)
belt_pale = paint('Cover seams', '35373c', .0, .8)
belt_dark = paint('Cover seams', '33353a', .0, .85)
lining = paint('Boot cloth', '6d6c33', .0, .95)
sage = paint('Canvas seal', '5e6b5f', .0, .85)
sage_pale = paint('Canvas seal', '626e61', .0, .85)
sage_dark = paint('Canvas seal', '5a665b', .0, .85)
garter = paint('Canvas seal', '84898a', .0, .85)
scarlet = paint('Canvas piping', 'b0423a', .0, .8)
scarlet_pale = paint('Canvas piping', 'b3463e', .0, .8)
scarlet_dark = paint('Canvas piping', 'ad4038', .0, .8)
azure = paint('Blue webbing', '3b6680', .0, .8)
tag_cloth = paint('Trim', '7d6448', .0, .9)
satin = paint('Trim', 'aeb0ac', .0, .7)
thread = paint('Trim', 'c4c4b8', .0, .9)
thread_pale = paint('Trim', 'aaa874', .0, .9)
cable = paint('Braided sleeve', '33404e', .0, .8)
cord_white = paint('Braided sleeve', 'b9b7ab', .0, .8)
hide = paint('Head pads', '2d2f32', .02, .75)
pillow = paint('Padding', '8a8752', .0, .8)
casting = paint('Seat castings', '3a3e43', .3, .55)
gloss = paint('Powder coat', '2f3134', .05, .4)
caps = paint('Legend caps', '313437', .0, .5)
sheet_grey = paint('Side panels', '5c6671', .16, .6)
edge_grey = paint('Side panels', '97a1ac', .3, .45)
cast_grey = paint('Phosphate', '868d91', .3, .5)
cast_deep = paint('Phosphate', '62696d', .3, .55)
cast_mid = paint('Phosphate', '666d71', .3, .52)
cast_low = paint('Phosphate', '5e6569', .25, .6)
fitting = paint('Brushed steel', '8f9496', .5, .4)
fork = paint('Brushed steel', '737c86', .4, .42)
tray_pale = paint('Worn enamel', 'a59f91', .12, .55)
tray_worn = paint('Worn enamel', 'ada798', .2, .45)
tray_mid = paint('Worn enamel', '9f998a', .1, .6)
tray_dirt = paint('Worn enamel', '968f80', .08, .7)
ground = paint('Floor', '45443a', .12, .8)
ground_low = paint('Floor', '3e3d33', .08, .88)
ground_deep = paint('Floor', '414036', .1, .85)
ground_worn = paint('Floor', '4a493f', .16, .7)
earth = paint('Floor', '484336', .04, .92)
earth_pale = paint('Floor', '4d4739', .04, .9)
bare = paint('Floor', '75746c', .35, .5)
wall = paint('Inner wall', '313539', .1, .75)
wall_pale = paint('Inner wall', '3b4045', .1, .7)
bulkhead = paint('Inner wall', '51504b', .1, .7)
doubler = paint('Inner wall', '595853', .1, .66)
bottle = paint('Cadmium', '59633a', .1, .5)
orange = paint('Vermilion wheels', 'c8602c', .0, .5)
brass = paint('Brass', '94703a', .6, .35)

FLOOR, FRONT, BACK, SIDE = -940, 1000, -456, 257
dice = Random(2000)


# --- Shapes ------------------------------------------------------------------------------------------------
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


def rivet(x, y, z=0, r=3, coat=None, h=1, n=6):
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
    n = 12 if r > 3.3 else 9
    turned(x,y,[(r+1.5,z),(r+1.1,z+1.1),(r,z+.7)],casting if coat is None else coat,n)
    cap(x,y,z+1.2,r,fitting,n)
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


def ring(outline, r, z, coat, n=8):
    """Rolled edge along a closed outline."""
    tube([(u,v,z) for u,v in outline+outline[:1]],r,coat,n)


def web(points, w, across, up=(0,0,1), thick=2.4, rib=4.3, n=8, tones=None, bend=.8, wave=.9, seed=0, both=False, edges=True):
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
        t = .3*noise.noise(Vector((s*.018,a*.5,seed+3)))+noise.noise(Vector((s*.47,a*1.9,seed+7)))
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


def collar(a, b, bands):
    """Round connector along a line: (from, to, radius, paint) in millimetres."""
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    for lo,hi,r,coat in bands:
        rod(a+d*lo,a+d*hi,r,coat,20)


def band(rows, coat, closed=False):
    """Skin between outlines with the same number of points, without ends."""
    n, first = len(rows[0]), len(vertices)
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-(0 if closed else 1)):
        a, b = first+k*n, first+(k+1)%len(rows)*n
        for i in range(n):
            j = (i+1)%n
            face((a+i,a+j,b+j,b+i),coat,True)


def mottled(outline, height, tone, step=7):
    """Sheet of small facets with close tones: `tone` picks the paint at a place. `height` is that of the sheet."""
    outline = ccw(outline)
    off = border(outline)
    points = [Vector(p) for p in outline]
    n = len(points)
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    for j in range(int((high[1]-low[1])/step)+2):
        for i in range(int((high[0]-low[0])/step)+2):
            x = low[0]+(i+(j%2)*.5+dice.uniform(-.3,.3))*step
            y = low[1]+(j+dice.uniform(-.3,.3))*step
            if off(x,y) > step*.45:
                points.append(Vector((x,y)))
    flat = geometry.delaunay_2d_cdt(points,[(i,(i+1)%n) for i in range(n)],[],1,1e-4)
    first = len(vertices)
    vertices.extend(frame_() @ Vector((p.x,p.y,height(p.x,p.y))) for p in flat[0])
    for ids in flat[2]:
        c = sum((flat[0][i] for i in ids),Vector((0,0)))/len(ids)
        face([first+i for i in ids],tone(c.x,c.y),True)


def blade(points, x, w, coat, edge_coat, edge=1):
    """Plate that stands beside the pilot, its rubbed edges of another paint; (forward, up)."""
    points = ccw(points)
    small_ = inset(points,edge)
    n = len(points)
    first = len(vertices)
    for pts,u in ((small_,x-w/2),(points,x-w/2+edge),(points,x+w/2-edge),(small_,x+w/2)):
        vertices.extend(frame_() @ Vector((u,y,z)) for y,z in pts)
    face(range(first+n-1,first-1,-1),coat)
    face(range(first+3*n,first+4*n),coat)
    for k in range(3):
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+k*n+j,first+(k+1)*n+j,first+(k+1)*n+i),edge_coat)


def twist(points, r, step=2.6, n=20, pitch=66):
    """Rope in two colours: the net turns with the stripes, so that their edges stay clean."""
    run, marks = arc(points,8), [0]
    for a,b in zip(run,run[1:]):
        marks.append(marks[-1]+(b-a).length)
    count = round(marks[-1]/step)
    first, k, u = len(vertices), 0, None
    for i in range(count+1):
        s = marks[-1]*i/count
        while k < len(run)-2 and marks[k+1] < s:
            k += 1
        p = run[k].lerp(run[k+1],(s-marks[k])/max(1e-6,marks[k+1]-marks[k]))
        d = (run[min(k+2,len(run)-1)]-run[max(k-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        q = 1+.018*sin(s*.8)
        vertices.extend(frame_() @ (p+(u*cos(a)+v*sin(a))*r*q) for a in [(j/n+s/pitch)*tau for j in range(n)])
    for i in range(count):
        for j in range(n):
            a, b = first+i*n+j, first+i*n+(j+1)%n
            face((a,b,b+n,a+n),safety if j < n/2 else rubber,True)


def sew(rows, places, coat=None, w=.85, lift=2.5, gap=.32):
    """Thread on a strap through (share of its length, share of its half width)."""
    n = len(rows)-1
    def at(t, off):
        i = max(0,min(n-1e-4,t*n)); k = int(i)
        (c,u,m), (d,v,q) = rows[k], rows[k+1]
        f = i-k
        side = u.lerp(v,f)
        return c.lerp(d,f)+side*off+m.lerp(q,f)*lift, m
    for (t0,a),(t1,b) in zip(places,places[1:]):
        p, q = at(t0,a)[0], at(t1,b)[0]
        count = max(1,round((q-p).length/5.4))
        for k in range(count):
            g, h = (k+gap/2)/count, (k+1-gap/2)/count
            s, m = at(t0+(t1-t0)*g,a+(b-a)*g)
            e, _ = at(t0+(t1-t0)*h,a+(b-a)*h)
            seam_dash(s,e,None,m,thread if coat is None else coat,w)


def crossed(rows, a, b, half, coat=None):
    """Sewn box with a cross in it."""
    sew(rows,[(a,-half),(a,half),(b,half),(b,-half),(a,-half)],coat)
    sew(rows,[(a,-half),(b,half)],coat)
    sew(rows,[(a,half),(b,-half)],coat)


def zigzag(rows, a, b, half, turns, strands=2, coat=None):
    for k in range(strands):
        shift = k/strands
        path = []
        for i in range(turns*2+1):
            if i+shift <= turns*2:
                path.append((a+(b-a)*(i+shift)/(turns*2),half if i%2 else -half))
        sew(rows,path,coat)


def steel_loop(w, h, bar, thick, coat=None, r=7):
    """Steel ring of a strap."""
    outer = ccw(pill(0,0,w,h,r,5))
    hoop_solid(outer,ccw(pill(0,0,w-bar*2,h-bar*2,max(2,r-bar*.6),5)),thick,fork if coat is None else coat,1.2)
    chips(outer,thick/2,12,steel,(.25,.7),(2,12))


def cloth_label(place, x, y, w=62, h=26, seed=0):
    """Brown patch with a satin label; its print is worn to grey lines."""
    with laid(place,x,y):
        sheet_ = dense(ccw(pill(0,0,w,h,2,2)),7)
        relief = lambda u,v: 1.6+noise.noise(Vector((u*.05,v*.06,seed)))*1.6
        quilt(sheet_,relief,lambda *_: .6,3,0,tag_cloth,6)
        skirt(sheet_,lambda *_: .6,3,tag_cloth)
        with local(-w*.13,0,3.1):
            quad([(-w*.32,-h*.38,0),(w*.32,-h*.38,0),(w*.32,h*.38,0),(-w*.32,h*.38,0)],satin,(0,0,1))
            for i in range(4):
                u = -w*.28
                while u < w*.24:
                    l = dice.uniform(2,7)
                    stroke(u,h*(.26-.17*i),min(w*.29,u+l),h*(.26-.17*i),.12,1.1,belt_pale)
                    u += l+1.6
        for k in (-1,1):
            for i in range(3):
                a, b = w*.24+i*4, h*.4*k
                stroke(a,b,a+5,-b,3.2,.6,thread_pale)


# --- Floor, bulkheads and what fills the space under the panel ------------------------------------------------------
def grime(x, y):
    """Paint of the floor: earth in drifts, darker toward the walls, worn where the heels rest."""
    mass = noise.noise(Vector((x*.012,y*.009,3)))+.55*noise.noise(Vector((x*.036,y*.028,8)))+.4*noise.noise(Vector((x*.09,y*.07,5)))+dice.gauss(0,.025)
    foot = exp(-((abs(x)-165)/46)**2)*(.5+.5*exp(-((y-470)/150)**2))
    if mass > .42:
        return earth_pale
    if mass > .17:
        return earth
    if foot+mass*.8+.5*noise.noise(Vector((x*.05,y*.017,14))) > .62:
        return ground_worn
    return ground_low if mass < -.42 else ground_deep if mass < -.14 else ground


def heels(x0, x1, y0, y1, n, middle):
    """Scratches, most of them along the way of the feet."""
    for _ in range(n):
        x, y = dice.gauss(middle,36), dice.uniform(y0+4,y1-4)
        l, a = 4+44*dice.random()**2.4, dice.gauss(tau/4,.34)
        u, v = x+l*cos(a), y+l*sin(a)
        if x0+2 < min(x,u) and max(x,u) < x1-2 and v < y1-2:
            stroke(x,y,u,v,FLOOR+.4,dice.uniform(.2,.7),dice.choice((bare,ground_worn,earth_pale,ground_low)))


def floor_():
    quad([(-436,BACK-16,FLOOR-4),(436,BACK-16,FLOOR-4),(436,FRONT+16,FLOOR-4),(-436,FRONT+16,FLOOR-4)],ground_low,(0,0,1))
    quad([(-436,BACK-16,FLOOR-20),(436,BACK-16,FLOOR-20),(436,FRONT+16,FLOOR-20),(-436,FRONT+16,FLOOR-20)],ground_low,(0,0,-1))
    for x0,x1,y0,y1 in ((-256,-90,310,612),(-256,-90,615,820),(-256,-90,823,998),(90,256,310,612),(90,256,615,820),(90,256,823,998),(-87,87,310,512),(-87,87,515,998),(-256,256,-452,307)):
        outline = ccw(pill((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,3,2))
        if y1 < 310:
            solid(outline,FLOOR-5,FLOOR,ground_low,.8)
            continue
        solid(outline,FLOOR-5,FLOOR-1.6,ground_deep,.6)
        mottled(dense(inset(outline,.5),14),lambda x,y: FLOOR,grime,8.4 if y0 < 600 else 12)
        for x in (x0+9,x1-9):
            n = max(2,round((y1-y0)/58))
            for i in range(n+1):
                fast(x,y0+11+i*(y1-y0-22)/n,2.9,FLOOR)
        chips(inset(outline,.8),FLOOR,26,bare,(.3,.9),(3,24))
    for s in (-1,1):
        lo, hi = sorted((s*106,s*238))
        heels(lo,hi,322,606,170,s*165)
        heels(lo,hi,622,814,60,s*165)
        # Sheet that runs up into the wall.
        first, m = len(vertices), 5
        for y in (312,520,770,FRONT-2):
            for i in range(m+1):
                a = i/m*tau/4
                vertices.append(Vector((s*(SIDE-15+13*sin(a)),y,FLOOR+1.8+15*(1-cos(a)))))
        for j in range(3):
            for i in range(m):
                a = first+j*(m+1)+i
                ids = (a,a+1,a+m+2,a+m+1)
                face(ids if s > 0 else ids[::-1],ground_deep,True)
        # Heel strips: worn ribbed metal on a dark plate.
        with local(s*165,556,FLOOR):
            plate_ = ccw(pill(0,0,124,86,5,3))
            solid(plate_,-1,3,cast_deep,1.2)
            chips(inset(plate_,1.2),3,30,fitting,(.3,.9),(2,18))
            for i in range(9):
                v = -32+i*8
                solid(pill(0,v,108,4.6,1.4,2),2,5.6,casting,1.1)
                for _ in range(6):
                    u, l = dice.gauss(0,24), dice.uniform(4,30)
                    a, b = max(-52,u-l/2), min(52,u+l/2)
                    if b-a > 1:
                        stroke(a,v+dice.uniform(-.9,.9),b,v+dice.uniform(-.9,.9),5.75,dice.uniform(.3,1.1),dice.choice((bare,fitting,cast_grey)))
            for u in (-57,57):
                for v in (-36,36):
                    fast(u,v,2.7,3)
        # Raised guide of the adjuster on the floor, with its rod and forks.
        box(s*165,730,FLOOR+9,66,150,12,casting,3)
        rod((s*165,650,FLOOR+20),(s*165,850,FLOOR+20),5.4,fitting,16)
        for y in (668,792):
            box(s*165,y,FLOOR+30,34,16,24,cast_deep,3)
            hexbolt(s*165,y,4,FLOOR+30)
        for u in (-26,26):
            for y in (664,730,796):
                fast(s*165+u,y,2.8,FLOOR+9)
        # Dust along the wall.
        for i in range(40):
            flake(s*(236-abs(dice.gauss(0,8))),318+i*16.6+dice.uniform(-3,3),FLOOR+.42,dice.uniform(1,4),dice.choice((earth,earth_pale,ground_low)))
        # Leads that follow the wall, in clips.
        for k,(r,coat) in enumerate(((4.2,rubber),(3,cable),(2.4,casting))):
            x = s*(248-k*8)
            tube(arc([(x,300,FLOOR+24+k),(x,470,FLOOR+22+k),(x-s*2,640,FLOOR+23+k),(x,820,FLOOR+22+k),(x+s*2,990,FLOOR+60)],5),r,coat,8)
        for y in (380,520,660,800,930):
            box(s*241,y,FLOOR+30,28,9,24,rail,1.5)
    speckle(-84,84,320,990,FLOOR+.3,60,(ground_low,ground_worn,earth),(.6,3),.6)


LID, EAVES = 284, -566 # The lid slopes down beside the middle, or it would show beyond the glare shield.


def front_wall():
    """Bulkhead beyond the pedals with its stiffeners, boxes and looms."""
    top = -400
    quad([(-428,FRONT,FLOOR-8),(428,FRONT,FLOOR-8),(428,FRONT,EAVES-2),(LID,FRONT,top+6),(-LID,FRONT,top+6),(-428,FRONT,EAVES-2)],wall,(0,-1,0))
    quad([(-436,FRONT+16,FLOOR-20),(436,FRONT+16,FLOOR-20),(436,FRONT+16,EAVES),(LID,FRONT+16,top+6),(-LID,FRONT+16,top+6),(-436,FRONT+16,EAVES)],wall,(0,1,0))
    for x in (-244,-196,-108,-36,36,108,196,244):
        box(x,FRONT-7,top-6,12,16,520,wall_pale,1.5)
        for i in range(10):
            with tilted(x,FRONT-15,-450-i*50,0,tau/4):
                rivet(0,0,0,3,rim if i%4 == 1 else casting)
    for z in (-520,-670,-820):
        box(0,FRONT-5,z,506,13,18,casting,1)
    for s in (-1,1):
        box(s*152,FRONT-26,-700,72,44,104,gloss,4)
        with tilted(s*152,FRONT-48,-752,0,tau/4):
            solid(pill(0,16,54,20,2,2),-1,1,edge_grey,.2)
            say(0,16,'BOITIER G' if s < 0 else 'BOITIER D',4.4,1.15,plate)
            for u in (-30,30):
                for v in (-45,45):
                    fast(u,v,3,0)
            for u in (-19,0,19):
                turned(u,-22,[(8,0),(8,9),(6.6,10)],rim,16)
                tube(arc([(u,-22,4),(u,-24,22),(u*1.3,-56,26),(u*1.5,-116,10)],4),3.2,rubber,8)
        for k,(coat,r) in enumerate(((rubber,6),(casting,4.4),(cable,3.8))):
            x = s*(232-k*12)
            tube(arc([(x,974,-430),(x-s*4,970-k*4,-560),(x+s*5,974,-700),(x,972,FLOOR+4)],5),r,coat,8)


def under_panel():
    """Dark lid, side closures, beam and looms behind the panel."""
    top, near, front_ = -398, 680, 640
    quad([(-LID,near,top-5),(LID,near,top-5),(LID,FRONT+2,top-5),(-LID,FRONT+2,top-5)],shroud,(0,0,-1))
    quad([(-LID,near,top+4),(LID,near,top+4),(LID,FRONT+16,top+4),(-LID,FRONT+16,top+4)],shroud,(0,0,1))
    quad([(-LID,near,top-5),(LID,near,top-5),(LID,near,top+4),(-LID,near,top+4)],shroud,(0,-1,0))
    for s in (-1,1):
        quad([(s*LID,near,top-5),(s*430,near,EAVES-9),(s*430,FRONT+2,EAVES-9),(s*LID,FRONT+2,top-5)],shroud,(-s*.7,0,-.7))
        quad([(s*LID,near,top+4),(s*436,near,EAVES),(s*436,FRONT+16,EAVES),(s*LID,FRONT+16,top+4)],shroud,(s*.7,0,.7))
        quad([(s*LID,near,top-5),(s*430,near,EAVES-9),(s*436,near,EAVES),(s*LID,near,top+4)],shroud,(0,-1,0))
        quad([(s*420,front_,FLOOR-8),(s*420,FRONT+2,FLOOR-8),(s*420,FRONT+2,EAVES-3),(s*420,front_,EAVES-3)],wall,(-s,0,0))
        quad([(s*436,front_,FLOOR-20),(s*436,FRONT+16,FLOOR-20),(s*436,FRONT+16,EAVES),(s*436,front_,EAVES)],wall,(s,0,0))
        quad([(s*420,front_,FLOOR-20),(s*436,front_,FLOOR-20),(s*436,front_,EAVES),(s*420,front_,EAVES)],shroud,(0,-1,0))
        quad([(s*420,front_,EAVES),(s*436,front_,EAVES),(s*436,near+4,EAVES),(s*420,near+4,EAVES)],shroud,(0,0,1))
        # Beam that carries the shaft of the pedals.
        box(s*165,800,-430,196,74,20,casting,3)
        for u in (-84,84):
            box(s*165+u,800,-446,12,60,56,cast_deep,3)
        for k,(coat,r) in enumerate(((rubber,8),(caps,5),(cable,4),(rubber,5),(casting,3.2),(orange,1.8),(rubber,3.6))):
            y, z = 706+k*21, -462-(k%3)*13
            run = arc([(s*92,y,z+22),(s*134,y+6,z-6-k*3),(s*184,y-2,z-14+k),(s*222,y+4,z-2),(s*246,y+10,z+24)],5)
            tube(run,r,coat,8)
            if r > 4.5:
                for p,q in zip(run[2::3],run[3::3]):
                    tube([p,p.lerp(q,.3)],r+.8,belt if k else belt_dark,8)
        corrugated([(s*238,700,-440),(s*242,716,-560),(s*234,770,-640),(s*238,850,-700),(s*236,FRONT-10,-730)],10,rubber,4,11,9)
        # Bundle beside the pedestal, laced every hand's width.
        for k in range(4):
            tube(arc([(s*(86+k*4),712+k*5,-440),(s*(84+k*5),716+k*6,-590),(s*(88+k*3),730+k*7,-720),(s*(85+k*4),760+k*6,-840),(s*(90+k*3),806+k*5,FLOOR+4)],5),(4.6,3.2,3.8,2.6)[k],(rubber,cable,casting,rubber)[k],8)
        for x,y,z in ((91,728,-592),(94,744,-722)):
            box(s*x,y,z+4,25,30,8,belt,5)


# --- Rudder pedals -------------------------------------------------------------------------------------------------------
PEDAL = ((650,-800),(760,-590)) # Lower and upper end: (forward, up).


def pedals():
    """Long pale channels, bent up toward the toes of the shoe at their lower end."""
    (y0,z0),(y1,z1) = PEDAL
    half, tip = hypot(y1-y0,z1-z0)/2, atan2(z1-z0,y1-y0)
    outline = dense(ccw([p for u,v,r in ((-49,-half,34),(49,-half,34),(49,half,9),(-49,half,9)) for p in corner(u,v,r)]),7)
    curl = lambda v: 15*max(0,(-v-half*.35)/(half*.65))**2
    for s in (-1,1):
        x = s*165
        with tilted(x,(y0+y1)/2,(z0+z1)/2,-s*.03,tip):
            at = lambda k,h: [(u,v,h+curl(v)) for u,v in inset(outline,k)]
            # Skin of the back, the rolled rim and the inner side of it.
            band([at(2,-3.4),at(.5,-2.6),at(0,-1),at(0,8),at(.5,9.7),at(1.5,10.5),at(2.6,10.3),at(3.4,9),at(4,5.6),at(5.4,2.4),at(8,.6),at(11.5,0)],tray_pale)
            inner = inset(outline,11.5)
            off = border(inner)
            sole = lambda u,v: curl(v)-.8*exp(-(u/22)**2)
            def rubbed(u, v):
                t = .62*exp(-(u/19)**2)*(.6+.4*exp(-((v+10)/60)**2))+.45*noise.noise(Vector((u*.05,v*.018,s*7)))+.3*noise.noise(Vector((u*.15,v*.09,s*3)))+dice.gauss(0,.03)
                return tray_worn if t > .52 else tray_pale if t > .16 else tray_mid if t > -.14 else tray_dirt
            mottled(inner,lambda u,v: curl(v)-.8*exp(-(u/22)**2)*min(1,off(u,v)/6),rubbed,4.6)
            band([[(u,v,h) for u,v,h in at(2,-3.4)][::-1],[(u,v,h+.01) for u,v,h in at(24,-3.4)][::-1]],cast_deep)
            quad([(-30,-half+30,-3.2),(30,-half+30,-3.2),(30,half-20,-3.2),(-30,half-20,-3.2)],cast_deep,(0,0,-1))
            # Rubbed rim, the bright middle and the dust in the corners.
            rim_ = [Vector((u,v,h)) for u,v,h in at(1.7,10.4)]
            worn(rim_+rim_[:1],70,steel,(.25,.7),(3,26))
            h = lambda u,v: sole(u,v)+.3
            def patch(u, v, r, coat, lift=0):
                n, first = dice.randint(5,8), len(vertices)
                for i in range(n):
                    a, k = i*tau/n, r*dice.uniform(.45,1.1)
                    p, q = u+k*cos(a), v+k*1.3*sin(a)
                    vertices.append(frame_() @ Vector((p,q,h(p,q)+lift)))
                face(range(first,first+n),coat)
            for _ in range(46):
                u, v = dice.gauss(0,20), dice.gauss(-6,56)
                d = off(u,v)
                if d > 7:
                    patch(u,v,min(d*.5,.4+1.4*dice.random()**2),dice.choice((tray_worn,cast_grey,tray_dirt)),dice.random()*.12)
            for _ in range(90):
                u, v = dice.choice((-1,1))*(38-abs(dice.gauss(0,5))), dice.uniform(-half+12,half-12)
                d = off(u,v)
                if d > 1:
                    patch(u,v,min(d*.7,.4+1.6*dice.random()**2),dice.choice((tray_dirt,tray_dirt,cast_grey)),.14+dice.random()*.1)
            for _ in range(130): # Scratches run along the sole.
                u, v, l = dice.gauss(0,18), dice.uniform(-half+18,half-30), 5+44*dice.random()**2
                w = u+dice.gauss(0,.10)*l
                if off(u,v) > 2 and off(w,v+l) > 2:
                    n = max(1,round(l/12))
                    for i in range(n):
                        a, b = i/n, (i+1)/n
                        p = Vector((u+(w-u)*a,v+l*a,0)); q = Vector((u+(w-u)*b,v+l*b,0))
                        p.z, q.z = h(p.x,p.y)+.3, h(q.x,q.y)+.3
                        seam_dash(p,q,None,Vector((0,0,1)),dice.choice((tray_worn,tray_worn,steel,tray_dirt,cast_grey)),dice.uniform(.15,.5))
            with local(0,-half*.12,h(0,-half*.12)):
                turned(0,0,[(7.6,-.2),(7.2,1),(6.2,1.2)],tray_dirt,24)
                turned(0,0,[(6,.4),(5.8,2),(4.8,2.6)],fitting,24); cap(0,0,2.6,4.8,fitting,24)
                with local(0,0,2.75,.5+s*.6):
                    stroke(-4.4,0,4.4,0,0,1.3,shroud)
            back = frame_().copy()
        # Arms from the shaft above to the back of the channel.
        shaft = Vector((x,800,-474))
        rod(shaft-Vector((78,0,0)),shaft+Vector((78,0,0)),9,cast_deep,20)
        for u in (-40,40):
            rod(shaft+Vector((u-7,0,0)),shaft+Vector((u+7,0,0)),17,cast_grey,24)
            low, high = back @ Vector((u*.8,-half*.35,-9)), back @ Vector((u*.8,half*.72,-9))
            tube(arc([shaft+Vector((u,0,-6)),shaft+Vector((u,14,-70)),high+Vector((0,16,-24)),low+Vector((0,20,8)),low],6),6.4,cast_grey,12)
            rod(high+Vector((-4,0,0)),high+Vector((-4,16,-20)),6,cast_deep,12)
        spring(shaft+Vector((-20,14,-14)),back @ Vector((-16,half*.4,-15)),7.5,1.4,15,fitting)
        # Brake cylinder with its lines, and the rod to the bellcrank on the floor.
        a, b = back @ Vector((18,half*.5,-15)), Vector((x+20,860,-760))
        rod(a,a.lerp(b,.42),5,steel,14); rod(a.lerp(b,.40),b,11,cast_deep,20); rod(a.lerp(b,.38),a.lerp(b,.46),13,brass,20)
        rod(b,Vector((x+20,890,-806)),6,fitting,14)
        for k in (0,1):
            tube(arc([a.lerp(b,.6+.25*k)+Vector((10,0,0)),a.lerp(b,.6)+Vector((30,16+k*8,16)),Vector((x+46+k*9,900,-700)),Vector((x+44+k*9,FRONT-8,-640))],6),3,(rubber,steel)[k],8)
        rod(Vector((x,880,-816)),Vector((x,880,FLOOR+4)),10,cast_deep,18)
        rod(Vector((x-34,884,-812)),Vector((x+34,884,-812)),12,cast_grey,20)
        low = back @ Vector((-20,-half*.5,-14))
        rod(low,Vector((x-20,880,-812)),5.4,fitting,14)
        for p in (low,Vector((x-20,880,-812))):
            rod(p-Vector((9,0,0)),p+Vector((9,0,0)),8.4,cast_deep,16)


def corner(u, v, r, n=7):
    """Round corner of an upright outline, counterclockwise from below."""
    su, sv = (1 if u > 0 else -1), (1 if v > 0 else -1)
    first = {(1,-1):-tau/4,(1,1):0,(-1,1):tau/4,(-1,-1):tau/2}[su,sv]
    return [(u-su*r+r*cos(first+i/n*tau/4),v-sv*r+r*sin(first+i/n*tau/4)) for i in range(n+1)]


# --- Pan and cushions -------------------------------------------------------------------------------------------------
LEAN = .24
THIGHS = [dense(ccw([(s*x,y) for x,y in rounded([(86,-96),(214,-96),(217,40),(207,282),(94,282)],24,6)]),7) for s in (-1,1)]
PACK = dense(ccw(rounded([(-196,-148),(196,-148),(202,-30),(128,130),(106,222),(34,222),(38,50),(-26,50),(-28,222),(-106,222),(-128,130),(-202,-30)],8,4)),6)
ON_THIGH = [border(o) for o in THIGHS]
ON_PACK = border(PACK)
DEEP = 32 # Of the rounded edge of a thigh cushion.


def thigh_top(x, y):
    """Gently domed, a little lower where the leg lies and round toward the knee."""
    a = abs(x)
    slack = noise.noise(Vector((x*.013,y*.010,4)))*4+noise.noise(Vector((x*.034,y*.022,9)))*1.6
    crease = 2.6*exp(-((y-168+(a-150)*.35+4*sin(a*.05))/7)**2)+2*exp(-((y-62-(a-150)*.3)/8)**2)
    return -655-5*((a-150)/62)**2-16*max(0,(y-222)/60)**2+slack-crease


def thigh_low(x, y):
    return thigh_top(x,y)-DEEP


def rest(x, y):
    """Height of the thigh cushions, far below beside them."""
    d = max(f(x,y) for f in ON_THIGH)
    return raised(x,y,d,thigh_top,thigh_low,24) if d > 0 else -720


def pack_top(x, y):
    t = max(0,min(1,(abs(x)-90)/34))
    t = t*t*(3-2*t)
    level = -665+noise.noise(Vector((x*.02,y*.02,31)))*3+7*exp(-((y+60)/70)**2)
    over_ = rest(x,y)+7 if t else level
    return max(level+(over_-level)*t,rest(x,y)+4.6)


def pack_low(x, y):
    return pack_top(x,y)-3.4


def resting(x, y):
    """Height of the upper cloth at any place of the seat."""
    d = ON_PACK(x,y)
    return max(rest(x,y),raised(x,y,d,pack_top,pack_low,8) if d > 0 else -720)


def lap(x, y, h):
    """Place of a strap whose middle is `h` above the cloth."""
    return x, y, max(resting(x+u,y+v) for u in (-14,0,14) for v in (-8,0,8))+h


def pan():
    solid(ccw(rounded([(-222,-150),(222,-150),(222,290),(-222,290)],10,4)),FLOOR+1,-760,casting,2)
    tray = ccw(rounded([(-226,-154),(226,-154),(226,296),(-226,296)],12,5))
    solid(tray,-764,-742,gloss,2.4)
    chips(inset(tray,2),-742,60,fitting,(.3,.9),(2,20))
    speckle(-88,88,225,292,-741.8,60,(rim,ground_low,fitting),(.4,2),.5)
    for outline in THIGHS:
        s = 1 if outline[0][0] > 0 else -1
        quilt(outline,thigh_top,thigh_low,24,9,canvas,7.4)
        skirt(outline,thigh_low,DEEP+24,canvas_side)
        cord(outline,lambda x,y: thigh_low(x,y)+.4,1.8,canvas_seam)
        height = lambda x,y: rest(x,y)+.5
        for k in (5.6,9):
            line = inset(outline,k)
            stitches(line+line[:1],height,5.4,3.4,thread_pale,.8)
        # Seam down the front corners.
        for u in (100,200):
            for i in range(9):
                z = thigh_low(s*u,281)-4-i*5.4
                seam_dash(Vector((s*u,282.9,z)),Vector((s*u,282.9,z-3.4)),None,Vector((0,1,0)),thread_pale,.8)
    # The pack between and behind them: mesh with a notch for the strap of the lock.
    quilt(PACK,pack_top,pack_low,8,7,None,5.3,(),1.6,9)
    skirt(PACK,pack_low,8,cover)
    cord(PACK,lambda x,y: pack_low(x,y)-.6,1.9,hem)
    line = inset(PACK,5)
    stitches(line+line[:1],lambda x,y: resting(x,y)+.5,5.6,3.4,thread_pale,.7)
    # Its front falls to the pan on both sides of the handle; plain canvas lies in the notch.
    for s in (-1,1):
        first, m = len(vertices), 8
        for j in range(6):
            t = j/5
            for i in range(m+1):
                x = s*(32+72*i/m)
                vertices.append(Vector((x,223+7*sin(t*tau/4)+noise.noise(Vector((x*.05,t*3,6)))*2,-668-73*t)))
        for j in range(5):
            for i in range(m):
                a = first+j*(m+1)+i
                ids = (a,a+1,a+m+2,a+m+1)
                face(ids[::-1] if s > 0 else ids,cover,True)
    under = dense(ccw(pill(4,136,72,186,4,3)),8)
    quilt(under,lambda x,y: -678+noise.noise(Vector((x*.03,y*.02,2)))*4,lambda *_: -684,8,0,canvas_side,8)
    skirt(under,lambda *_: -684,50,canvas_side)
    # Little sewn crosses that hold the mesh along the notch.
    for x in (-34,-34,44):
        for y in (70,132,196):
            for a,b,c,d in ((-5,-5,5,5),(-5,5,5,-5),(-5,-5,5,-5),(5,-5,5,5),(5,5,-5,5),(-5,5,-5,-5)):
                p, q = (Vector((x+u,y+v,resting(x+u,y+v)+.9)) for u,v in ((a,b),(c,d)))
                seam_dash(p,q,None,Vector((0,0,1)),thread_pale,.6)


def handle():
    """Striped loop between the thighs on its black base."""
    box(0,252,-714,118,52,30,casting,6)
    box(0,250,-700,104,42,16,rubber,8)
    for u in (-44,44):
        fast(u,268,3.4,-714)
    run = [(-40,250,-704),(-49,247,-672),(-57,242,-636),(-46,237,-610),(-20,235,-600),(0,235,-599),(20,235,-600),(46,237,-610),(57,242,-636),(49,247,-672),(40,250,-704)]
    twist(run,9)
    for s in (-1,1):
        turned(s*41,250,[(15,-701),(14.6,-692),(12.6,-686),(10,-685)],caps,24)
    # Seam of the cover along the inner side of the loop.
    path = arc(run,8)
    middle = Vector((0,244,-655))
    for a,b in zip(path[6:-6:1],path[7:-5:1]):
        d = (b-a).normalized()
        m = (middle-a); m = (m-d*m.dot(d)).normalized()
        seam_dash(a+m*9.25,a.lerp(b,.62)+m*9.25,None,m,thread_pale,.7)


# --- Harness --------------------------------------------------------------------------------------------------------------------
def hook_plate(place, x, y, mirror=1):
    """Flat steel hook with a hole at its end and a bar for the webbing at its foot."""
    shape = [(-29,-4),(-29,20),(-8,28),(-3,38),(-24,60),(-26,70),(-21,79),(-12,83),(-2,79),(3,70),(5,54),(27,28),(29,-4)]
    with laid(place,x,y):
        outline = ccw([(mirror*u,v) for u,v in rounded(shape,6,4)])
        hole = ccw([(mirror*(-12)+7.4*cos(i*tau/24),70+7.4*sin(i*tau/24)) for i in range(24)])
        holed(outline,[hole],fork,1.4,3.2,cast_deep)
        ring(outline,.8,.9,fork,6); ring(hole,.8,.9,fork,6)
        chips(inset(outline,.6),1.5,30,steel,(.25,.7),(2,14))
        speckle(-27,27,-2,80,1.5,30,(cast_deep,steel),(.3,1.2),.7,inside=outline)


def lap_buckle(s):
    """Black case at the hip with two bolts; the web runs through its frame."""
    place = Vector(lap(s*172,-34,15))
    out = Vector((s*.96,-.20,-.18)).normalized()
    side = Vector((s*.2,1,0))
    side = (side-out*side.dot(out)).normalized()
    x, y = (out,side) if s > 0 else (-out,side)
    with laid(place,x,y):
        body = ccw(pill(0,0,62,56,4,3))
        solid(body,-12,4,gloss,2.4)
        chips(inset(body,2.4),4,34,fitting,(.25,.7),(2,12))
        for v in (-16,16):
            hexbolt(s*-17,v,4.2,3.6)
        say(s*8,9,'SERRER',3.6,4.2)
        for i in range(3):
            stroke(s*8-12,1-i*6,s*8+dice.uniform(4,13),1-i*6,4.2,.8,satin)
        speckle(-28,28,-25,25,4.12,40,(rim,rail),(.2,.8),.6)
        # Steel frame that turns on the outer edge.
        with local(s*36,0,1):
            outer = ccw(pill(0,0,16,72,5,4))
            hoop_solid(outer,ccw(pill(0,0,6,60,2,4)),6,fork,1.4)
            chips(outer,3,12,steel,(.25,.7),(2,12))
        rod((s*31,-33,0),(s*31,33,0),3.4,steel,14)
        # Tongue toward the middle.
        solid(ccw(pill(s*-42,0,28,24,4,3)),-3,1,fork,1)
        solid(ccw(pill(s*-55,0,14,30,5,3)),-4,3,fork,1.4)
    # Web from the pan up to the frame, and its loose end back over it.
    a = place+out*38
    web([(s*222,-70,-706),(s*220,-60,-672),(s*217,-52,-650),tuple(a+Vector((0,0,-1)))],44,(0,1,0),(s*.4,0,1),n=8,seed=12+s)
    rows = web([tuple(a+Vector((s*2,0,4))),(s*219,-48,-634),(s*214,-82,-622),(s*196,-116,-628),(s*180,-138,-640)],40,(s*.35,1,0),(0,0,1),n=8,seed=22+s,both=True)
    sew(rows,[(.62,-15),(.62,15)]); sew(rows,[(.9,-15),(.9,15)])
    corrugated([(s*222,-60,-690),(s*226,-34,-640),(s*222,-14,-618),(s*216,2,-622),(s*210,8,-650)],5,rubber,6,4.6,10)


def lap_buckles():
    for s in (-1,1):
        lap_buckle(s)


def straps():
    """What lies on the cushions, from the lowest layer up."""
    red_tones = (scarlet_dark,scarlet,scarlet_pale)
    # Red strap across the left thigh into its plastic buckle.
    run = [(-219,132,-700),(-216,131,-676),lap(-204,128,3),lap(-176,121,3),lap(-146,110,2.6),lap(-116,94,2.6),lap(-84,74,2.6),lap(-52,58,3),lap(-26,48,6)]
    web(run,23,(.35,1,0),(0,0,1),n=8,seed=3,thick=1.4,rib=2.6,tones=red_tones,wave=2.6,edges=False)
    way = Vector((.86,-.42,0)).normalized()
    with laid(Vector(lap(2,34,7)),way,(-way.y,way.x,0)):
        body = ccw(rounded([(-27,-15),(20,-18),(28,-12),(28,12),(20,18),(-27,15)],5,3))
        solid(body,-5,3,red,1.8)
        solid(ccw(pill(4,0,30,22,3,3)),2,5,red,1.2)
        for i in range(4):
            solid(ccw(pill(-6+i*6.6,0,2.6,18,1,2)),4.4,6,red,.5)
        solid(ccw(pill(30,0,16,30,5,3)),-4,1.4,fork,1)
        chips(inset(body,1.6),3,20,scarlet_pale,(.25,.6),(2,9))
        for v in (-12,12):
            small(-20,v,2.4,2.6)
    # Straps that come over the front edge of the pack and run back over the thighs.
    for s in (-1,1):
        over_red = 7 if s < 0 else 0
        run = [(s*66,238,-712),(s*68,236,-684),lap(s*72,222,4),lap(s*78,204,3),lap(s*92,176,3),lap(s*108,146,3),lap(s*124,116,3+over_red),lap(s*140,84,3+over_red*.8),lap(s*156,50,3),lap(s*168,22,3)]
        rows = web(run,42,(1,s*.3,0),(0,.2,1),n=8,seed=40+s)
        crossed(rows,.62,.84,16)
        sew(rows,[(.56,-17),(.56,17)]); sew(rows,[(.885,-17),(.885,17)]); sew(rows,[(.91,-17),(.91,17)])
        over(rows,.94,.99,43,1.3,belt_pale,1.4)
    # Steel ring in the red strap, and the broad sage strap that starts from it.
    place = Vector(lap(-108,70,8))
    with laid(place,(.80,.60,.0),(-.60,.80,.1)):
        steel_loop(48,62,6.5,4.4)
    run = [lap(-112,76,5),lap(-96,54,11),lap(-72,34,7),lap(-40,8,5),lap(0,-18,4),lap(40,-36,4),lap(78,-44,4),lap(104,-46,4)]
    tones = (sage_dark,sage,sage_pale)
    rows = web(run,38,(.5,1,0),(0,0,1),n=8,seed=61,tones=tones)
    sew(rows,[(.20,-16),(.20,16)],sage_dark); sew(rows,[(.03,0),(.97,0)],sage_dark,.7)
    # The second one lies under the right hip.
    run = [lap(24,-74,4),lap(52,-84,4),lap(90,-88,4),lap(130,-86,4),lap(158,-80,5)]
    rows = web(run,38,(-.05,1,0),(0,0,1),n=8,seed=64,tones=tones)
    crossed(rows,.62,.92,14,sage_pale)
    with laid(Vector(lap(16,-73,8)),(1,-.3,0),(.3,1,.05)):
        steel_loop(30,56,6,4.4)
    # Hooks with the black webs that hold them.
    for place,x,mirror,s in ((lap(134,2,5),(1,.02,0),1,1),(lap(-116,-26,6),(1,-.28,0),-1,-1)):
        x = Vector(x).normalized()
        y = Vector((-x.y,x.x,.06)).normalized()
        hook_plate(place,x,y,mirror)
        c = Vector(place)
        rows = web([tuple(c+y*5+Vector((0,0,4))),tuple(c-y*8+Vector((0,0,4.4))),lap(*(c-y*34)[:2],4),lap(*(c-y*62)[:2],4),lap(*(c-y*84)[:2],4)],44,tuple(x),(0,0,1),n=8,seed=70+s)
        zigzag(rows,.22,.94,15,3,2)
    cloth_label(lap(76,-8,4.4),(.95,-.30,0),(.30,.95,.02),60,24,1)
    cloth_label(lap(-74,-66,4.6),(1,-.05,0),(.05,1,.02),76,26,2)


def lock():
    """Round release box behind the handle, on an olive flap that comes out of the notch."""
    rows = web([(0,196,-690),(-3,176,-676),(-6,152,-660),(-9,132,-645),(-11,120,-636)],34,(1,0,0),(0,-.4,1),n=8,seed=81,both=True)
    sew(rows,[(.1,-12),(.9,-12)]); sew(rows,[(.1,12),(.9,12)])
    normal = Vector((.42,-.34,.84)).normalized()
    side = Vector((1,0,0)); side = (side-normal*side.dot(normal)).normalized()
    with laid((-14,112,-624),side,normal.cross(side)):
        with local(0,0,0):
            flap_ = dense(ccw(rounded([(-26,-46),(34,-50),(46,-6),(38,52),(-6,62),(-34,20)],10,4)),7)
            relief = lambda u,v: -3+noise.noise(Vector((u*.05,v*.05,8)))*3
            quilt(flap_,relief,lambda *_: -5,6,5,lining,6)
            skirt(flap_,lambda *_: -5,3,lining)
            quad([(u,v,-8) for u,v in ((-22,-40),(32,-44),(40,-6),(30,46),(-20,18))],lining,(0,0,-1))
            for u,v in ((34,-34),(36,34)):
                turned(u,v,[(6,-3),(6,-.6),(4,.6)],fitting,20); cap(u,v,.4,4.4,steel,16)
        turned(0,0,[(36,-4),(42,-2),(43,0)],cast_deep,48)
        # Ribbed ring, a groove, the pale ring and the dark dome.
        n = 60
        star = lambda k: [((43+(.9 if i%2 else -.7))*k*cos(i*tau/(n*2)),(43+(.9 if i%2 else -.7))*k*sin(i*tau/(n*2))) for i in range(n*2)]
        band([[(x,y,z) for x,y in star(k)] for k,z in ((.97,0),(1,1),(1,8),(.96,9))],tray_mid)
        turned(0,0,[(41.4,9),(38,9.4),(37,11.4),(37.4,12)],cast_deep,48)
        turned(0,0,[(37.4,11.6),(40,12.6),(40.4,14.6),(40,18.8),(38.6,20.2),(36,20.4),(34.6,19.4)],tray_pale,56)
        loft([oval(0,0,z,r,r,48) for z,r in ((18,34.6),(21,34.4),(23.6,32.6),(25.6,28.6),(26.6,22),(27,14))],hide)
        worn([(40*cos(q),40*sin(q),19) for q in [k*tau/40 for k in range(41)]],26,steel,(.25,.7),(2,14))
        with local(0,0,27.15,0):
            text(0,2,0,'TOURNER',4.6,ink); text(0,-7,0,'PRESSER',4.6,ink)
        for a in (.8,2.9,5.0): # Fittings that hold the lugs of the harness.
            with local(0,0,4,a):
                solid(ccw(pill(48,0,18,18,3,3)),-4,4,cast_grey,1.2)
                fast(50,0,3,4)


# --- Back and head ---------------------------------------------------------------------------------------------------------------
UP = Vector((0,-LEAN,1)).normalized()
OUT = Vector((0,1,LEAN)).normalized()
ORIGIN = Vector((0,-152.4,-440))
PAD = dense(ccw(rounded([(-158,-232),(158,-232),(172,-120),(166,80),(142,206),(-142,206),(-166,80),(-172,-120)],24,5)),8)
ON_PAD = border(PAD)


def back_at(x, v, h):
    """Place at a height along the back, `h` before its board."""
    return tuple(ORIGIN+Vector((x,0,0))+UP*v+OUT*h)


def on_back(x=0, v=0, h=0):
    """Frame on the back of the seat, seen by who looks aft: its first axis points left."""
    return laid(back_at(x,v,h),(-1,0,0),UP)


def pad_top(u, v):
    a = abs(u)
    return 34+8*exp(-((a-108)/44)**2)-5*exp(-(u/22)**2)+9*exp(-((v+80)/90)**2)-4*exp(-((v-40)/10)**2)+noise.noise(Vector((u*.012,v*.012,21)))*5+noise.noise(Vector((u*.035,v*.03,5)))*2.4


def before_back(x, v, h):
    """Place before the cushion of the back."""
    def swell(u, w):
        d = ON_PAD(u,w)
        return raised(u,w,d,pad_top,lambda *_: 10,24) if d > 0 else 10
    return back_at(x,v,h+max(swell(-x+a,v+b) for a in (-18,0,18) for b in (-12,0,12)))


def back():
    with on_back():
        solid(ccw(rounded([(-206,-250),(206,-250),(204,120),(178,352),(-178,352),(-204,120)],14,4)),-26,0,sheet_grey,2)
        quilt(PAD,pad_top,lambda *_: 10,24,14,None,6.4,(),1.8,19)
        skirt(PAD,lambda *_: 10,9,cover)
        cord(PAD,lambda *_: 9.6,2.2,hem)
        line = inset(PAD,17)
        stitches(line+line[:1],lambda u,v: raised(u,v,17,pad_top,lambda *_: 10,24)+.5,6.4,4,thread_pale)
        # Black foam beside it.
        for s in (-1,1):
            wing = dense(ccw(rounded([(s*176,-226),(s*203,-226),(s*200,110),(s*184,200),(s*156,200),(s*174,90)],9,4)),8)
            quilt(wing,lambda u,v: 24+noise.noise(Vector((u*.03,v*.03,s)))*2,lambda *_: 6,11,0,hide,7)
            skirt(wing,lambda *_: 6,6,hide)
        # The bare plate above the pad: scuffed enamel with traces of yellow.
        plate_ = ccw(rounded([(-112,214),(112,214),(104,344),(-104,344)],5,3))
        solid(plate_,-1,2.4,cast_deep,1.4)
        mottled(dense(inset(plate_,1.4),12),lambda *_: 4,lambda u,v: (cast_low,cast_deep,cast_mid,cast_mid)[max(0,min(3,int(1.6+2.6*(noise.noise(Vector((u*.03,v*.03,2)))+.6*noise.noise(Vector((u*.1,v*.09,6)))))))],7)
        chips(inset(plate_,1.4),4,50,steel,(.3,.9),(2,18))
        for u in (-98,-34,34,98):
            for v in (224,334):
                fast(u*(1 if v < 300 else .95),v,3.2,4)
        speckle(-104,104,218,340,4.2,90,(sheet_grey,cast_grey,steel,casting),(.4,1.8),.7,0)
        speckle(-80,80,240,330,4.3,9,(safety,),(.6,2),.8,0)
        with local(0,300,4.3):
            say(0,0,'NE RIEN POSER ICI',5,.2)


def keeper(rows, t, w):
    """Flat keeper around a strap."""
    c,u,m = rows[round(t*(len(rows)-1))]
    with laid(c+m*.6,u,m.cross(u)):
        solid(ccw(pill(0,0,w,11,2.4,3)),1.6,5.4,gloss,1.2)


def shoulder_straps():
    """From the reels at the shoulders over the pad down to the hips."""
    for s in (-1,1):
        X = lambda v: s*(126+(150-v)*.03)
        run = [back_at(s*138,338,6),back_at(s*137,322,26),back_at(s*134,284,30),back_at(s*131,244,28)]+[before_back(X(v),v,h) for v,h in ((206,14),(176,9),(130,7),(86,7),(56,11),(42,19),(32,13))]
        # Sage lining with a round edge, wider than the web.
        lined = [Vector(p)-OUT*5 for p in run[2:-3]]
        web([tuple(p) for p in lined],58,(1,0,0),(0,1,.3),n=6,seed=90+s,thick=5,rib=5,tones=(lining,lining,canvas_side),edges=False,bend=2)
        rows = web(run,46,(1,0,0),(0,1,.3),n=8,seed=30+s)
        zigzag(rows,.28,.74,17,5,3)
        for t in (.26,.755):
            sew(rows,[(t,-19),(t,19)])
        keeper(rows,.80,54)
        # Black three-bar buckle, then the lower strap.
        place = Vector(before_back(X(24),24,14))
        with laid(place,(-1,0,0),UP):
            outer = ccw(pill(0,0,64,56,6,4))
            hoop_solid(outer,ccw(pill(0,0,50,42,3,4)),8,gloss,1.6)
            chips(outer,4,20,fitting,(.25,.7),(2,12))
            for v in (-12,8):
                rod((-27,v,2),(27,v,2),5,gloss,16)
            solid(ccw(pill(0,-34,58,18,4,3)),-2,7,gloss,2)
            for i in range(6):
                stroke(-22+i*8.8,-40,-22+i*8.8,-28,7.1,1.2,rail)
        run = [before_back(X(v),v,h) for v,h in ((20,10),(10,18),(-4,14),(-24,8),(-64,5),(-120,5),(-168,8))]+[(s*142,-76,-626),lap(s*150,-60,16)]
        rows = web(run,42,(1,0,0),(0,.6,.6),n=8,seed=44+s)
        crossed(rows,.20,.36,16)
        sew(rows,[(.40,-16),(.40,16)])


TIP = Vector((0,-.16,1)).normalized()
HEAD = (0,-290,16)
FLEECE = dense(ccw(rounded([(-126,-112),(126,-112),(130,40),(122,82),(-122,82),(-130,40)],16,5)),8)


def head_box():
    """Case of the parachute: black pad with the two lift webs, a tube across, ears at the top."""
    with laid(HEAD,(-1,0,0),TIP):
        shape = ccw(rounded([(-146,-124),(146,-124),(150,126),(-150,126)],8,4))
        solid(shape,-164,-10,casting,3)
        chips(inset(shape,3),-10,50,rim,(.4,1),(2,14))
        top = lambda u,v: 17-5*exp(-(u/46)**2-(v/70)**2)+noise.noise(Vector((u*.016,v*.02,51)))*3
        quilt(FLEECE,top,lambda *_: -2,18,0,hide,8)
        skirt(FLEECE,lambda *_: -2,9,hide)
        cord(FLEECE,lambda *_: -2.4,2,belt_dark)
        line = inset(FLEECE,11)
        stitches(line+line[:1],lambda u,v: raised(u,v,11,top,lambda *_: -2,18)+.4,6,3.8,belt_pale,.7)
        # Rail and tube above the pad.
        solid(ccw(pill(0,94,296,14,2,2)),-11,2,cast_deep,1.4)
        rod((-150,112,8),(150,112,8),9,fitting,24)
        for _ in range(40):
            q, u = dice.uniform(0,2.6), dice.uniform(-140,130)
            c = Vector((u,112+9.1*sin(q-.4),8+9.1*cos(q-.4)))
            tube([c,c+Vector((dice.uniform(2,16),0,0))],dice.uniform(.12,.35),dice.choice((steel,cast_deep,casting)),5)
        # Olive canvas over the top.
        n, m = 40, 8
        roof = lambda t: 127.6+19*max(0,sin(t*tau/2))**.6
        rows = [[(-151+302*i/n,roof(j/m)+noise.noise(Vector((i*.22,j*.4,4)))*2.6*sin(j/m*tau/2),-6-160*j/m) for i in range(n+1)] for j in range(m+1)]
        first = len(vertices)
        for row in rows:
            vertices.extend(frame_() @ Vector(p) for p in row)
        for j in range(m):
            for i in range(n):
                a = first+j*(n+1)+i
                face((a,a+1,a+n+2,a+n+1),pillow,True)
        for u in (-1,1):
            side = [first+j*(n+1)+(0 if u < 0 else n) for j in range(m+1)]
            face(side if u < 0 else side[::-1],pillow)
        for s in (-1,1):
            # Ear: a grey bracket that rises over the corner and runs down the side.
            ear = [(-30,-44),(-10,-60),(2,20),(16,90),(22,150),(10,160),(-24,158),(-40,120),(-120,60),(-120,20)]
            with laid((s*155,0,0),(0,0,1),(0,1,0)) if s < 0 else laid((s*155,0,0),(0,0,-1),(0,1,0)):
                o = ccw([(u*(1 if s < 0 else -1),v) for u,v in rounded(ear,8,4)])
                solid(o,-3,3,cast_grey,1.4)
                chips(inset(o,1.4),3,30,steel,(.3,.9),(2,16))
                for u,v in ((-12,-40),(-6,0),(0,40),(4,76),(-30,96),(-60,72),(-90,54),(-28,20),(-58,38)):
                    rivet(u*(1 if s < 0 else -1),v,3,3.4,cast_deep,1.6)
                turned(0,138,[(8,3),(7.6,4.6),(5,4.8)],fitting,20); cap(0,138,3.2,5,shroud,16)
            # Side sheet with rivets, a red band and a data card.
            with laid((s*151,0,0),(0,0,-1) if s > 0 else (0,0,1),(0,1,0)):
                k = 1 if s > 0 else -1
                for v in (-112,-76,-40,-4):
                    for u in (22,150):
                        rivet(k*u,v,0,3,rim,1.4)
                solid(ccw(pill(k*80,-54,52,64,3,2)),-1,1,edge_grey,.3)
                with local(k*80,-34,1.1):
                    say(0,0,'SIEGE',5.4,.1,plate); say(0,-11,'PARACHUTE',4.4,.1,plate)
                    for i in range(4):
                        stroke(-20,-22-i*6,dice.uniform(2,20),-22-i*6,.1,.9,rail)
                solid(ccw(pill(k*80,-4,62,17,2,2)),-1,1,red,.3)
                say(k*80,-4,'DANGER',7,1.2)
        # Lift webs: over the top, round the tube, down the pad and on behind the back.
        for s in (-1,1):
            run = [(s*94,roof((-z-6)/160)+4.4,z) for z in (-158,-140,-110,-70,-40,-16)]+[(s*94,132,12),(s*93,108,24),(s*92,82,20),(s*91,40,22.4),(s*90,-20,22),(s*89,-80,22),(s*88,-116,19),(s*87,-150,8),(s*86,-190,-4),(s*85,-230,-22),(s*84,-262,-40)]
            rows = web(run,48,(1,0,0),(0,.2,1),n=6,seed=100+s,thick=2.8,rib=4.6)
            crossed(rows,.725,.775,15); crossed(rows,.82,.87,15)
        # Web that keeps them together at the neck.
        run = [(-150,-140,-24),(-128,-146,2),(-100,-150,17),(-60,-152,14),(0,-155,10),(60,-152,14),(100,-150,17),(128,-146,2),(150,-140,-24)]
        rows = web(run,21,(0,1,0),(0,0,1),n=6,seed=120)
        sew(rows,[(.04,-6),(.96,-6)]); sew(rows,[(.04,6),(.96,6)])


def reels():
    """Pale castings at the shoulders: the reel of the harness on the right, a lever box on the left,
    with tubes that run up beside the head."""
    for s in (-1,1):
        base = Vector(back_at(s*158,330,-14))
        box(s*158,base.y-6,base.z+22,58,56,92,cast_deep,5)
        for z in (base.z+8,base.z-34):
            with laid((s*158,base.y+22.5,z),(-1,0,0),(0,0,1)):
                for u in (-20,20):
                    hexbolt(u,0,3.6,0)
        if s > 0: # Dark case of the reel that fills the neck behind the plate.
            box(0,-392,-62,284,96,190,casting,6)
            for u in (-96,-32,32,96):
                hexbolt(u,-372,4,-62)
        # Stepped drum that looks outboard.
        a, b = Vector((s*180,base.y-2,base.z+6)), Vector((s*238,base.y-2,base.z+6))
        collar(a,b,((-4,16,27,cast_grey),(16,20,24,shroud),(20,38,25.4,edge_grey if s > 0 else cast_grey),(38,46,20,cast_grey),(46,54,13,fitting)))
        with laid((s*160,base.y+4,base.z+24),(1,0,0),(0,1,0)):
            solid(ccw(pill(0,0,46,42,4,3)),-2,6,cast_grey,1.6)
            hexbolt(-14,-10,4,6); hexbolt(14,10,4,6)
            turned(0,0,[(9,6),(9,12),(7,14)],fitting,24); cap(0,0,13.6,7.2,brass,20)
        # Guide roller of the shoulder web.
        rod((s*112,base.y+20,base.z+16),(s*162,base.y+20,base.z+16),6,steel,18)
        # Tube beside the head: gun on the right, rod with a red band on the left.
        x = s*186
        lo, hi = Vector((x,-330,-150)), Vector((x,-352,96))
        if s > 0:
            collar(lo,hi,((-90,60,12,casting),(60,70,17,rim),(70,190,16,cast_deep),(190,200,18,rim),(200,238,10,fitting),(238,246,13,casting),(112,132,17.8,red),(140,146,17.8,safety)))
        else:
            collar(lo,hi,((-90,40,8,fitting),(40,64,14,cast_grey),(64,150,11,edge_grey),(90,118,12.8,red),(150,170,14,cast_grey),(170,236,6,steel),(230,244,10,casting)))
        for t in (.2,.62):
            p = lo.lerp(hi,t)
            box(s*170,p.y+2,p.z,34,20,12,cast_deep,2)
        tube(arc([(s*214,base.y+16,base.z-10),(s*222,base.y+22,base.z-60),(s*216,-176,-330),(s*222,-160,-420)],6),4,safety if s < 0 else rubber,10)
        tube(arc([(s*186,-334,-92),(s*206,-316,-96),(s*216,-280,-120),(s*208,-244,-170),(s*202,-234,-240)],6),3.4,steel,9)


def seat_frame():
    """Side beams of the seat behind the guards and the rails that carry it."""
    for s in (-1,1):
        beam = rounded([(-100,-650),(-150,-448),(-214,-190),(-236,-176),(-318,-190),(-318,-660),(-300,-720),(-130,-720)],14,4)
        blade(beam,s*217,8,shell,edge_grey,1.4)
        inner = inset(ccw(beam),16)
        tube([(s*221.4,y,z) for y,z in inner+inner[:1]],2.6,shell,6)
        front = [Vector((s*217,y,z)) for y,z in ((-101,-640),(-151,-446),(-213,-196))]
        worn([p+Vector((s*2.8,1,0)) for p in front],36,steel,(.3,.8),(3,30))
        for i in range(11):
            t = i/10
            p = front[0].lerp(front[2],t)
            with laid((s*221.2,p.y-15,p.z),(0,1,0) if s > 0 else (0,-1,0),(0,0,1)):
                rivet(0,0,0,2.8,cast_deep,1.6)
        prism([(BACK+1,FLOOR+3),(BACK+128,FLOOR+3),(BACK+128,-60),(BACK+90,96),(BACK+1,110)],s*78,24,rail,2)
        for z in (-560,-360):
            box(s*150,-330,z,150,40,24,casting,3)


# --- What stands beside the cushions ---------------------------------------------------------------------------------------------------------
GUARD = [(-150,-932),(236,-932),(262,-884),(294,-800),(301,-734),(292,-716),(262,-698),(214,-672),(158,-649),(96,-640),(-150,-640)]


def guards():
    """Blue-grey shells along the thighs, rubbed bright along their edges."""
    shape = rounded(GUARD,16,5)
    for s in (-1,1):
        blade(shape,s*230.5,5,shell,edge_grey,1.2)
        top_ = [Vector((s*230.5,y,z)) for y,z in ((-150,-639.6),(96,-639.6),(158,-648.6),(214,-671.6),(262,-697.6),(290,-715))]
        worn([p+Vector((dice.uniform(-1,1),0,0)) for p in top_],60,steel,(.3,.9),(3,40))
        worn([(s*230.5,300.6,z) for z in (-740,-800)],10,steel,(.3,.8),(3,20))
        # Stiffener below the edge, on both faces, with its rivets.
        for side in (-1,1):
            x = s*230.5+side*2.4
            for y,z in ((-120,-640),(-70,-640),(-20,-640),(30,-640),(80,-641),(130,-645),(176,-656),(214,-672),(250,-692),(278,-712)):
                with laid((x,y,z-10),(0,side,0),(0,0,1)):
                    rivet(0,0,0,2.6,sheet_grey,1.3)
            for _ in range(70): # Scratches on the enamel.
                y, z = dice.uniform(-130,280), dice.uniform(-760,-650)
                if z > -646-max(0,y-90)*.36-6:
                    continue
                l, a = 3+30*dice.random()**2, dice.gauss(-.1,.5)
                p, q = Vector((x+side*.15,y,z)), Vector((x+side*.15,min(290,y+l*cos(a)),z+l*sin(a)))
                if q.z < -646-max(0,q.y-90)*.36-4:
                    seam_dash(p,q,None,Vector((side,0,0)),dice.choice((edge_grey,edge_grey,steel,casting)),dice.uniform(.2,.7))
        # Between the shell and the console: rods, a lead and brackets over a dark floor.
        lo, hi = sorted((s*234,s*258))
        quad([(lo,BACK+2,-800),(hi,BACK+2,-800),(hi,300,-800),(lo,300,-800)],shroud,(0,0,1))
        quad([(lo,300,-800),(hi,300,-800),(hi,300,FLOOR),(lo,300,FLOOR)],casting,(0,1,0))
        for k,(r,coat,x,z) in enumerate(((3.6,rim,238,-742),(3.2,casting,246,-756),(3.4,rubber,250,-738),(2.4,cable,240,-764))):
            run = [(s*x,-330,z)]+[(s*(x+dice.uniform(-1.4,1.4)),y,z+dice.uniform(-3,3)) for y in (-160,0,140)]+[(s*x,296,z)]
            tube(arc(run,4),r,coat,8)
        for y in (-200,-96,12,120,228):
            box(s*243,y,-731,21,10,36,casting,1.5); hexbolt(s*243,y,2.6,-731)


def lever_left():
    """Shoulder lock lever with a white grip in its fork, a second lever, the connector tray and its hoses."""
    # Fork on the shell with the white roller.
    for x in (-234.5,-248):
        plate_ = rounded([(206,-712),(286,-712),(280,-680),(258,-644),(244,-644),(226,-672)],7,4)
        blade(plate_,x,2.6,sheet_grey,edge_grey,.8)
        for y in (218,270):
            with laid((x-1.4,y,-700),(0,-1,0),(0,0,1)):
                hexbolt(0,0,2.6,0)
    rod((-236,251,-653),(-246.8,251,-653),9.4,cord_white,28)
    rod((-233,251,-653),(-249.6,251,-653),3.4,steel,16)
    tube([(-241,251,-660),(-241,262,-690),(-241,268,-730)],3.2,fitting,12)
    # Lever that lies along the shell, its end black and ribbed.
    blade(rounded([(118,-668),(196,-690),(198,-700),(116,-680)],4,3),-242,4,edge_grey,steel,.8)
    rod((-236,122,-674),(-249,122,-674),7.4,caps,24)
    for i in range(12):
        a = i*tau/12
        tube([(-237,122+7.4*cos(a),-674+7.4*sin(a)),(-248,122+7.4*cos(a),-674+7.4*sin(a))],.8,rail,5)
    # Tray of the connectors.
    box(-241.5,-24,-664,17,150,60,caps,2)
    for y in (-88,-52,-16,20):
        with laid((-250.2,y,-690),(0,-1,0),(0,0,1)):
            fast(0,0,3,0)
    for y,r,coat in ((-72,7.4,fitting),(-46,6,brass),(14,7,fitting),(36,5,fitting)):
        turned(-241.5,y,[(r+.8,-664),(r+.8,-659),(r-.6,-657.6)],rim,20)
        rod((-241.5,y,-660),(-241.5,y,-650),r-1.4,coat,18)
    with local(-241.5,-16,-663.8,-tau/4):
        say(0,0,'OXYGENE',4.2,.2)
    # Corrugated oxygen hose with orange collars, and two thinner lines.
    a, b = (-241,-72,-650), (-240,-84,-620)
    collar(a,b,((-2,8,8.4,casting),(8,15,9,orange),(15,26,7.6,fitting),(26,33,9,orange)))
    corrugated([(-240,-85,-619),(-239,-112,-580),(-236,-160,-520),(-238,-230,-430),(-246,-320,-380),(-262,BACK+34,-420)],10.5,rubber,6,6.4,14)
    for k,(y,r,coat,band_) in enumerate(((-46,3.6,cable,orange),(14,4,cord_white,azure),(36,3,rubber,brass))):
        run = arc([(-241.5,y,-652),(-242,y-6,-630),(-243,y-40,-622+k*4),(-243,-150,-600+k*8),(-240,-240,-540+k*10),(-246,-330,-520+k*12)],6)
        tube(run,r,coat,10)
        p, q = run[4], run[5]
        d = (q-p).normalized()
        rod(p-d*6,p+d*6,r+2.4,fitting,16); rod(p+d*6,p+d*10,r+3,band_,16)


def lever_right():
    """Knurled pin, the switch for the height of the seat in its cup, and the lever of the manual separation."""
    blade(rounded([(206,-712),(286,-712),(276,-684),(222,-676)],6,3),235.4,2.6,sheet_grey,edge_grey,.8)
    rod((236,264,-692),(249,264,-692),4,fitting,16)
    rod((234,232,-672),(234,232,-690),4.6,steel,14)
    # Knurled pin.
    loft([oval(243,216,z,r,r,24) for z,r in ((-700,4),(-684,4),(-683,6.6),(-664,6.6),(-662,5.4))],caps)
    for i in range(16):
        a = i*tau/16
        tube([(243+6.7*cos(a),216+6.7*sin(a),-682),(243+6.7*cos(a),216+6.7*sin(a),-665)],.6,rail,4)
    # Cup with the switch.
    cup = ccw(pill(242,166,17,40,7,4))
    solid(cup,-706,-690,casting,1.4)
    ring(cup,1.2,-690,gloss,6)
    turned(242,166,[(6.4,-690),(6.4,-686.6),(4.6,-685.4)],orange,22)
    rod((242,166,-690),(243,163,-668),2.6,nickel,14,3.4)
    say(242,184,'HAUT',2.4,-689.6); say(242,149,'BAS',2.4,-689.6)
    # Lever with the yellow card, and its striped foot.
    bar = ccw(pill(242.5,58,15.6,132,3,3))
    solid(bar,-668,-655,sheet_grey,1.4)
    chips(inset(bar,1.4),-655,26,steel,(.3,.8),(2,18))
    with local(242.5,112,-655):
        turned(0,0,[(6.4,0),(6.2,2.2),(5,3)],edge_grey,24); cap(0,0,3,5,edge_grey,20)
    solid(ccw(pill(242.5,46,13.2,96,2,2)),-656,-654,safety,.2)
    with local(242.5,46,-653.8,-tau/4):
        say(0,.6,'SEPARATION MANUELLE',6.2,.1,plate)
    for y in (2,116):
        rod((242.5,y,-668),(242.5,y,-716),4,fitting,14)
        box(242.5,y,-706,16,18,14,casting,2)
    # Hoses from the rear on this side.
    corrugated([(240,-30,-676),(240,-90,-640),(238,-170,-560),(240,-250,-470),(252,-340,-430),(270,BACK+30,-450)],8.6,rubber,6,6,12)
    collar((240,-30,-676),(240,-14,-694),((-4,6,10,fitting),(6,12,9,orange)))
    tube(arc([(247,-40,-700),(247,-120,-640),(246,-220,-560),(252,-330,-520),(276,BACK+26,-520)],6),3.6,cable,9)


def leg_lines():
    """Blue lines of the leg restraint with grey garters at the front edge of the pan."""
    for s in (-1,1):
        tones = (azure,)*3
        web([(s*120,262,-752),(s*122,292,-736),(s*126,316,-744),(s*132,330,-800),(s*134,322,-870),(s*130,304,-922),(s*128,306,FLOOR+6)],12,(1,0,0),(0,.6,.8),n=7,tones=tones,rib=11,edges=False,wave=3,seed=5+s,both=True,thick=1.6)
        web([(s*186,264,-752),(s*188,294,-737),(s*194,320,-752),(s*200,344,-822),(s*196,340,-900),(s*180,352,FLOOR+3),(s*150,372,FLOOR+3),(s*128,352,FLOOR+3)],12,(s*.6,.5,0),(0,.4,1),n=7,tones=tones,rib=11,edges=False,wave=3,seed=9+s,both=True,thick=1.6)
        # Garter with its buckle.
        rows = web([(s*150,262,-744),(s*151,288,-732),(s*153,308,-738),(s*156,316,-770),(s*157,310,-812),(s*154,300,-838)],36,(1,0,0),(0,.7,.7),n=7,tones=(garter,)*3,rib=8,seed=13+s,both=True)
        sew(rows,[(.6,-14),(.6,14)],belt); sew(rows,[(.66,-14),(.66,14)],belt)
        with laid((s*152,300,-729),(1,0,0),(0,.94,-.34)):
            steel_loop(46,24,5,4)
        for x in (120,186):
            with laid((s*x,274,-744),(1,0,0),(0,1,0)):
                steel_loop(24,18,4,5)
        box(s*128,306,FLOOR+8,34,26,9,cast_deep,3); fast(s*128+11,306,2.6,FLOOR+8); fast(s*128-11,306,2.6,FLOOR+8)


# --- Bulkhead behind ------------------------------------------------------------------------------------------------------
TOP = -330
AXIS = -372 # Height of the centre of the canopy's rear ring. Its inner edge is a circle of 449 mm, set 16 mm up.


def arch(r, y, far=90, n=60):
    """Points of a circle about the canopy's rear ring, from the left to the right."""
    return [(r*sin(radians(-far+2*far*i/n)),y,AXIS+(r+16)*cos(radians(-far+2*far*i/n))) for i in range(n+1)]


def bulkhead_():
    """The wall that closes the whole arch behind the seat, its edge inside the ring of the canopy."""
    rim_ = arch(474,BACK,84)
    for a,b in zip(rim_,rim_[1:]):
        quad([(a[0],BACK,TOP),(b[0],BACK,TOP),b,a],bulkhead,(0,1,0))
        quad([(a[0],BACK-16,TOP),(b[0],BACK-16,TOP),(b[0],BACK-16,b[2]),(a[0],BACK-16,a[2])],wall,(0,-1,0))
    # Doubler along the ring with two rows of rivets.
    for (r0,y0),(r1,y1) in zip(((456,BACK+2.4),(412.6,BACK+2.4),(412,BACK+1.8)),((412.6,BACK+2.4),(412,BACK+1.8),(412,BACK-1))):
        outer, inner = arch(r0,y0,86), arch(r1,y1,86)
        for i in range(len(outer)-1):
            quad([outer[i],outer[i+1],inner[i+1],inner[i]],doubler,(0,1,0) if y0 == y1 else (-inner[i][0],240,AXIS-inner[i][2]))
    for r,step,off in ((437,20,0),(420,20,.5)):
        n = round(r*radians(166)/step)
        for i in range(n):
            a = radians(-83+166*(i+off+.25)/n)
            if abs(r*sin(a)) > 170:
                with tilted(r*sin(a),BACK+2.4,AXIS+(r+16)*cos(a),tau/2,tau/4):
                    rivet(0,0,0,3.4,rim if (i*7)%11 == 3 else doubler,1.6)
    for s in (-1,1):
        # Frame beside the seat's head, bent from sheet: a foot with rivets and the web.
        box(s*196,BACK+1,-141,40,4,398,doubler,1)
        box(s*182,BACK+11,-141,3,22,398,doubler,.8)
        for i in range(15):
            with tilted(s*204,BACK+3,48-i*27,tau/2,tau/4):
                rivet(0,0,0,3.2,rim if i%6 == 2 else doubler,1.5)
        # Strip above the shelf and one above the deck.
        for z,x0,x1 in ((-226,218,406),(-338,218,396)):
            box(s*(x0+x1)/2,BACK+1,z+9,x1-x0,4,18,doubler,1)
            for i in range(round((x1-x0)/19)):
                with tilted(s*(x0+10+i*19),BACK+3,z,tau/2,tau/4):
                    rivet(0,0,0,3.2,rim if (i*5)%9 == 4 else doubler,1.5)
        # Grille of the loudspeaker: wire mesh in a round-cornered frame.
        with tilted(s*290,BACK,-128,tau/2,tau/4):
            frame = dense(ccw(pill(0,0,108,112,22,6)),9)
            hoop_solid(frame,inset(frame,14),9,casting,1.6)
            for i in range(20):
                x, y = frame[round(i*len(frame)/20)%len(frame)]
                k = 1-7/hypot(x,y)
                rivet(x*k,y*k,4.5,2.6,rim if i%6 == 1 else sheet_grey,1.5)
            hole = inset(frame,13)
            inside = border(hole)
            solid(hole,-1,2.2,shroud,.2)
            for i in range(-13,14):
                q = i*3.3
                for along in (True,False):
                    edge = max((p for p in range(0,60) if (inside(q,p) if along else inside(p,q)) > 0),default=0)
                    if edge and along:
                        stroke(q,-edge,q,edge,3.6,1.3,rim)
                    elif edge:
                        stroke(-edge,q,edge,q,4.4,1.3,cast_deep)
        # Pipe of the canopy's seal: union, elbow and clip.
        x, z = 226, -12
        with tilted(s*x,BACK,z,tau/2,tau/4):
            solid(ccw(pill(0,0,30,24,5,3)),-1,4,casting,1)
            fast(-10,0,2.4,4); fast(10,0,2.4,4)
        tube(arc([(s*(x-34),BACK+26,z+6),(s*(x-10),BACK+26,z+6),(s*(x+22),BACK+25,z+4),(s*(x+31),BACK+22,z-4),(s*(x+32),BACK+20,z-22),(s*(x+32),BACK+12,z-34),(s*(x+32),BACK-2,z-36)],6),4,steel,12)
        with laid((s*(x-8),BACK+26,z+6),(0,1,0),(0,0,1)) if s > 0 else laid((s*(x-8),BACK+26,z+6),(0,1,0),(0,0,-1)):
            turned(0,0,[(6.4,-12),(8.6,-11),(8.6,-3),(7,-2.4),(7,1),(8.8,1.6),(8.8,10),(6.4,11)],brass,6)
        box(s*x,BACK+13,z+10,14,26,3,cast_grey,1)
        # Shelf: a channel with a worn front edge.
        box(s*306,BACK+27,-250,196,54,3.4,sheet_grey,2)
        box(s*306,BACK+53,-242,196,3.4,20,sheet_grey,1)
        worn([(s*306-97,BACK+54.8,-242.2),(s*306+97,BACK+54.8,-242.2)],26,steel,(.3,.9),(3,22))
        worn([(s*306-97,BACK+54.8,-261.6),(s*306+97,BACK+54.8,-261.6)],12,steel,(.2,.6),(3,16))
        for i in range(5):
            with tilted(s*(228+i*38),BACK+54.7,-252,tau/2,tau/4):
                rivet(0,0,0,2.8,rim if i == 1 else sheet_grey,1.3)
        # Mount under it on a ribbed bracket.
        turned(s*318,BACK+30,[(17,-306),(17,-300),(25,-298),(26,-296),(26,-290),(24,-288),(21,-287),(21,-268),(23,-266),(23,-261),(21,-259),(21,-253)],cast_deep,32)
        turned(s*318,BACK+30,[(21.3,-284),(22,-283.4),(22,-279),(21.3,-278.4)],steel,32)
        box(s*318,BACK+3,-303,76,6,46,cast_deep,2)
        box(s*318,BACK+17,-304,5,32,42,cast_deep,1)
        box(s*318,BACK+18,-304,50,34,4,cast_deep,1)
        for u in (-28,28):
            for v in (-314,-338):
                with tilted(s*318+u,BACK+6,v,tau/2,tau/4):
                    hexbolt(0,0,3.6,0)
        # Deck under it: an angle with a worn lip over the hollow beside the seat.
        box(s*300,BACK+21,-351,262,42,4,sheet_grey,1.4)
        box(s*300,BACK+41,-350.2,262,3.4,16,sheet_grey,1)
        worn([(s*300-130,BACK+42.8,-350.6),(s*300+130,BACK+42.8,-350.6)],30,steel,(.3,.9),(3,24))
        for i in range(9):
            with tilted(s*(188+i*28),BACK+42.7,-359,tau/2,tau/4):
                rivet(0,0,0,2.6,rim if i%4 == 2 else sheet_grey,1.2)
        # Tube across the hollow in its two sockets.
        with laid((s*196,BACK+40,-470),(0,1,0),(0,0,1)) if s > 0 else laid((s*196,BACK+40,-470),(0,1,0),(0,0,-1)):
            turned(0,0,[(12,0),(12,226)],cast_grey,28)
            for w in (0,214):
                turned(0,0,[(12.2,w),(17,w+1),(17,w+11),(12.2,w+12)],casting,28)


def behind():
    bulkhead_()
    quad([(-430,BACK,FLOOR-8),(430,BACK,FLOOR-8),(430,BACK,TOP),(-430,BACK,TOP)],wall_pale,(0,1,0))
    quad([(-436,BACK-16,FLOOR-20),(436,BACK-16,FLOOR-20),(436,BACK-16,TOP),(-436,BACK-16,TOP)],wall,(0,-1,0))
    for s in (-1,1):
        quad([(s*436,BACK-16,FLOOR-20),(s*436,BACK+6,FLOOR-20),(s*436,BACK+6,TOP),(s*436,BACK-16,TOP)],wall,(s,0,0))
        quad([(s*430,BACK+6,FLOOR-8),(s*436,BACK+6,FLOOR-8),(s*436,BACK+6,TOP),(s*430,BACK+6,TOP)],casting,(0,1,0))
        quad([(s*430,BACK,FLOOR-8),(s*430,BACK+6,FLOOR-8),(s*430,BACK+6,TOP),(s*430,BACK,TOP)],casting,(-s,0,0))
    # Ribs and doublers with their rivets.
    for x in (-420,-256,-150,150,256,420):
        box(x,BACK+8,-356,18,18,578,casting,2)
        for i in range(12):
            with tilted(x,BACK+17,-374-i*28,tau/2,tau/4):
                rivet(0,0,0,3,rim if i%5 == 2 else sheet_grey,1.4)
    for z in (-372,-566):
        for s in (-1,1):
            box(s*338,BACK+6,z,146,13,16,casting,1.5)
    for s in (-1,1):
        # Dark box with plugs.
        box(s*378,BACK+34,-590,92,58,96,gloss,5)
        with tilted(s*378,BACK+63.4,-638,tau/2,tau/4):
            for u in (-38,38):
                for v in (-38,38):
                    fast(u,v,3.2,0)
            solid(ccw(pill(0,26,58,16,2,2)),-1,1,edge_grey,.2)
            say(0,26,'RELAIS G' if s < 0 else 'RELAIS D',4.6,1.2,plate)
            for u in (-22,2,26):
                turned(u,-8,[(10,0),(10,9),(8,11)],rim,20)
                tube(arc([(u,-8,6),(u,-12,17),(u,-34,14),(u*1.1,-60,-6),(u*1.2,-110,-24)],5),4.2,rubber,9)
        # Bottle in its bands.
        x, r, z0, z1 = 288, 21, -800, -528
        loft([oval(s*x,BACK+38,z,q,q,32) for z,q in ((z0,r*.7),(z0+10,r),(z1-26,r),(z1-10,r*.78),(z1,r*.4),(z1+16,r*.4))],bottle if s < 0 else edge_grey)
        for z in (-690,-600):
            turned(s*x,BACK+38,[(r+.4,z),(r+2.4,z+1),(r+2.4,z+11),(r+.4,z+12)],fitting,32)
        tube(arc([(s*x,BACK+38,z1+12),(s*x,BACK+30,z1+40),(s*(x-14),BACK+24,z1+110),(s*(x-20),BACK+22,-354)],6),4,steel,9)
        for k in range(4):
            x = s*(412-k*11)
            tube(arc([(x,BACK+22,-860),(x-s*3,BACK+24,-700),(x+s*2,BACK+20,-540),(x-s*2,BACK+22,-440),(x,BACK+20,-354)],6),(4.6,3.4,3,3.8)[k],(cast_deep,rubber,cable,casting)[k],9)
        for z in (-380,-530,-700):
            box(s*396,BACK+28,z,54,24,9,rim,2); hexbolt(s*376,BACK+28,2.6,z); hexbolt(s*416,BACK+28,2.6,z)


for draw in (floor_,front_wall,under_panel,pedals,pan,handle,straps,lap_buckles,lock,back,shoulder_straps,head_box,reels,seat_frame,guards,lever_left,lever_right,leg_lines,behind):
    before = sum(len(ids)-2 for ids in faces)
    draw()
    print('# %s: %d' % (draw.__name__,sum(len(ids)-2 for ids in faces)-before))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
for axis,far in zip('XYZ',range(3)):
    print('# %s: %.0f to %.0f' % (axis,min(v[far] for v in vertices),max(v[far] for v in vertices)))
build('Mirage seat', str(Path(__file__).with_suffix('.glb')), 'Mirage', lit=True)

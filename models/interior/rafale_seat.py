"""Rafale M ejection seat and what is around it: the Mk16F with its woven cushions, striped loop, arms,
harness and head box, the floor, the footwells with the rudder pedals, and the bulkhead and deck behind.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places were measured in a photograph
taken from the pilot's eye whose camera is known; what it hides follows other pictures of the seat.
"""
from contextlib import contextmanager
from math import atan2, cos, exp, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys
import bpy
import numpy as np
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

for coat,rgb in [(shell,'615a4f'),(rim,'6d6a64'),(plate,'2c2c2d'),(rubber,'232324'),(nickel,'bdbbb4'),(ink,'e6e5da'),(red,'b03a24'),(safety,'d6ac30')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'b4b2ab', .5, .38)
shroud = paint('Shroud', '151515', .02, .95, .02)
# Warm grey enamel of the footwells, from the soiled corners to where boots rub it.
well_low = paint('Inner wall', '45403a', .1, .7)
well = paint('Inner wall', '4b4640', .1, .62)
well_pale = paint('Inner wall', '504b44', .1, .58)
well_rub = paint('Scuffs', '7d776c', .15, .5)
bared = paint('Scuffs', 'a39f96', .45, .42)
soil = paint('Scuffs', '3a3631', .04, .9)
scuff = paint('Scuffs', '2f2c29', .03, .85)
ground_low = paint('Floor', '3d3a35', .1, .7)
ground = paint('Floor', '433f39', .12, .6)
ground_pale = paint('Floor', '49453e', .14, .55)
# Bulkhead and deck behind the seat.
dark = paint('Side panels', '433f39', .1, .62)
dark_low = paint('Side panels', '3f3b35', .1, .7)
dark_pale = paint('Side panels', '48443d', .1, .58)
dark_worn = paint('Side panels', '555047', .15, .55)
# Seat: black sheet metal, castings and carbon.
black = paint('Powder coat', '282725', .05, .5)
black_pale = paint('Powder coat', '2e2c2a', .06, .45)
black_worn = paint('Powder coat', '403e3a', .2, .45)
carbon = paint('Parkerized', '2a2927', .1, .38)
carbon_pale = paint('Parkerized', '373532', .12, .34)
bakelite = paint('Bakelite', '1f1e1d', .05, .35)
casting = paint('Seat castings', '3a3a3a', .3, .55)
cast_low = paint('Seat castings', '5a5a58', .3, .5)
cast_grey = paint('Phosphate', '85847f', .3, .5)
fitting = paint('Brushed steel', '9c9a94', .5, .4)
brass = paint('Brass', '94753f', .6, .35)
tube_grey = paint('Worn enamel', '4f4c47', .15, .5)
tube_low = paint('Worn enamel', '45423e', .15, .55)
olive_grey = paint('Unit frame', '4f4b42', .12, .55)
olive_low = paint('Unit frame', '474339', .12, .6)
olive_pale = paint('Unit frame', '5b574d', .12, .5)
boxed = paint('Black enamel', '2a2826', .08, .5)
boxed_pale = paint('Black enamel', '2f2d2b', .08, .48)
blue = paint('Navy enamel', '2c5590', .1, .5)
green = paint('Arc green', '2fae92', .0, .4)
yellow_low = paint('Rescue', 'c4952a', .05, .6)
amber_ = paint('Orange band', 'd0882c', .05, .6)
tag_red = paint('Vermilion', 'a83828', .0, .7)
tag_low = paint('Vermilion', '8f3024', .0, .75)
# Cloth.
cloth = paint('Satin nylon', '4f4c47', .0, .88)
cloth_low = paint('Satin nylon', '4d4a45', .0, .9)
cloth_pale = paint('Satin nylon', '514e49', .0, .86)
cloth_hem = paint('Satin nylon', '3b3936', .0, .9)
flat_cloth = paint('Seat cover', '333230', .0, .88)
flat_low = paint('Seat cover', '2d2c2b', .0, .9)
piping = paint('Cover seams', '434d56', .0, .8)
piping_dark = paint('Cover seams', '2a2a2a', .0, .9)
belt = paint('Blue webbing', '302e2d', .0, .85)
belt_pale = paint('Blue webbing', '323030', .0, .85)
belt_dark = paint('Blue webbing', '2d2b2b', .0, .88)
elastic = paint('Blue webbing', '66625b', .0, .85)
elastic_low = paint('Blue webbing', '625e57', .0, .88)
belt_thread = paint('Trim', '7f7c75', .0, .9)
thread = paint('Trim', 'a5a297', .0, .9)
cable = paint('Braided sleeve', '303031', .0, .8)
cable_grey = paint('Braided sleeve', '5a5852', .0, .8)
cable_olive = paint('Braided sleeve', '565a3c', .0, .85)
hose_green = paint('Braided sleeve', '6c7148', .0, .8)
card_ = paint('Channel card', 'b9b7ae', .0, .7)
white = paint('White keys', 'd3d1c8', .0, .5)
bottle = paint('Olive drab', '4c4e40', .1, .5)

FLOOR, FRONT, BACK, DECK = -900, 1050, -480, -335
dice = Random(16)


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
    rows = [(outer,-thick/2+edge),(outer,thick/2-edge),(inset(outer,edge),thick/2),(inset(inner,-edge),thick/2),(inner,thick/2-edge),(inner,-thick/2+edge),(inset(inner,-edge),-thick/2),(inset(outer,edge),-thick/2)]
    first = len(vertices)
    for pts,z in rows:
        vertices.extend(frame_() @ Vector((*p,z)) for p in pts)
    for k in range(len(rows)):
        m = (k+1)%len(rows)
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+k*n+j,first+m*n+j,first+m*n+i),coat,k not in (2,6))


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


def fast(x, y, r=4.2, z=0, coat=None, top=None):
    """Slotted screw, its slot filled with dirt."""
    n = 12 if r > 3.3 else 9
    turned(x,y,[(r+1.5,z),(r+1.1,z+1.1),(r,z+.7)],casting if coat is None else coat,n)
    cap(x,y,z+1.2,r,fitting if top is None else top,n)
    with local(x,y,z+1.35,(x*.7+y*1.3)):
        stroke(-r*.74,0,r*.74,0,0,1.1,shroud)


def hexbolt(x, y, r=5, z=0, coat=None):
    """Bolt with six sides on its washer."""
    coat = fitting if coat is None else coat
    turned(x,y,[(r*1.5,z-.5),(r*1.5,z+.8),(r*1.3,z+1.2),(r*.9,z+1.2)],coat,14)
    with local(x,y,z,(x+y)*.37):
        loft([oval(0,0,h,q,q,6) for h,q in ((.8,r),(4,r),(4.8,r*.86))],coat,False)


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
        first, coat_ = len(vertices), steel if coat is None else coat
        middle = pts[1] if dice.random() < .5 else pts[2]
        vertices.extend(frame_() @ p for p in [pts[0]]+[middle+(u*c+v*e)*thick for c,e in ((1,0),(-.5,.87),(-.5,-.87))]+[pts[3]])
        for a,b in ((1,2),(2,3),(3,1)):
            face((first,first+b,first+a),coat_); face((first+4,first+a,first+b),coat_)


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
        stroke(p[0]+nx,p[1]+ny,q[0]+nx,q[1]+ny,z+.3+.2*dice.random(),dice.uniform(*w),steel if coat is None else coat)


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
def laid(place, x, y):
    """Frame at a place from its first two directions."""
    base = tray_kit.frame
    x, y = Vector(x).normalized(), Vector(y).normalized()
    turn = Matrix((x,y,x.cross(y))).transposed().to_4x4()
    tray_kit.frame = base @ Matrix.Translation(Vector(place)) @ turn
    yield
    tray_kit.frame = base


def ahead(x, y, z):
    """Frame of an upright face that looks forward; its first axis points to the left."""
    return laid((x,y,z),(-1,0,0),(0,0,1))


def aft(x, y, z):
    """Frame of an upright face that looks at the pilot from the front."""
    return laid((x,y,z),(1,0,0),(0,0,1))


def beside(x, y, z, s):
    """Frame of an upright face that looks to one side."""
    return laid((x,y,z),(0,1,0) if s > 0 else (0,-1,0),(0,0,1))


def border(outline):
    """Gives the distance of a place to the outline, -1 outside."""
    a = np.array([p[:2] for p in outline],float)
    b = np.roll(a,-1,0)
    (ax,ay), (bx,by) = a.T, b.T
    dx, dy = bx-ax, by-ay
    long, slope = np.maximum(1e-9,dx*dx+dy*dy), dx/np.where(dy == 0,1,dy)
    def off(x, y):
        ex, ey = x-ax, y-ay
        if not np.count_nonzero(((ay > y) != (by > y)) & (ex < ey*slope)) % 2:
            return -1
        t = np.minimum(1,np.maximum(0,(ex*dx+ey*dy)/long))
        ex, ey = ex-dx*t, ey-dy*t
        return float((ex*ex+ey*ey).min())**.5
    return off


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


def fbm(x, y, scale, seed, n=3):
    """Uneven field between about -1 and 1."""
    total, k = 0, 1
    for i in range(n):
        total += noise.noise(Vector((x*scale,y*scale,seed+i*7.3)))*k
        scale *= 2.17; k *= .55
    return total


def patched(outline, field, coats, levels, step=7, place=None, flat=False):
    """Sheet whose paints meet along uneven lines, like worn enamel. `field` gives the wear at a place
    (x, y, distance to the edge); at each of the `levels` the next of the `coats` shows. All of them lie in
    one surface, so nothing can flicker. `place` puts a point of the sheet into the frame."""
    outline = ccw(dense(outline,step*1.25))
    off, n = border(outline), len(outline)
    points = [Vector(p) for p in outline]
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    for j in range(int((high[1]-low[1])/step/.866)+2):
        for i in range(int((high[0]-low[0])/step)+2):
            x = low[0]+(i+(j%2)*.5+dice.uniform(-.2,.2))*step
            y = low[1]+(j+dice.uniform(-.2,.2))*step*.866
            if off(x,y) > step*.45:
                points.append(Vector((x,y)))
    net = geometry.delaunay_2d_cdt(points,[(i,(i+1)%n) for i in range(n)],[],1,1e-4)
    spots, values, ids = [], [], []
    def add(x, y, value):
        spots.append((x,y)); values.append(value); ids.append(len(vertices))
        vertices.append(frame_() @ Vector(place(x,y) if place else (x,y,0)))
        return len(ids)-1
    for p in net[0]:
        value = field(p.x,p.y,max(0,off(p.x,p.y)))
        for level in levels: # Keep the lines clear of the corners, or slivers would come out.
            if abs(value-level) < .012:
                value = level+(.012 if value >= level else -.012)
        add(p.x,p.y,value)
    cuts = {}
    def split(poly, level):
        under, over = [], []
        for i,a in enumerate(poly):
            b = poly[(i+1)%len(poly)]
            (over if values[a] >= level else under).append(a)
            if (values[a] >= level) != (values[b] >= level):
                p, q = min(a,b), max(a,b)
                if (p,q,level) not in cuts:
                    t = (level-values[p])/(values[q]-values[p])
                    cuts[p,q,level] = add(*(spots[p][k]+(spots[q][k]-spots[p][k])*t for k in (0,1)),level)
                under.append(cuts[p,q,level]); over.append(cuts[p,q,level])
        return under, over
    for poly in net[2]:
        poly = list(poly)
        for level,coat in zip(levels,coats):
            under, poly = split(poly,level)
            if len(under) > 2:
                face([ids[i] for i in under],coat,not flat)
            if len(poly) < 3:
                break
        if len(poly) > 2:
            face([ids[i] for i in poly],coats[-1],not flat)


def chipped(scale, seed, edge=.9, reach=5, base=0.):
    """Wear of a painted part: some in drifts, most of it along the edges."""
    return lambda x,y,d: base+fbm(x,y,scale,seed)+edge*exp(-d/reach)*(.45+.55*noise.noise(Vector((x*.06,y*.06,seed+40))))


def carved(outline, x0, x1, field, coats, levels, step, rim_coat, edge=1.4, sides=(-1,1), coarse=0):
    """Plate that stands beside the pilot with worn paint on its faces; its outline is (forward, up).
    `field` works in the same (forward, up) on both faces; the `coarse` one is plain."""
    outline = ccw(outline)
    small_ = inset(outline,edge)
    n, first = len(outline), len(vertices)
    for pts,x in ((small_,x0),(outline,x0+edge),(outline,x1-edge),(small_,x1)):
        vertices.extend(frame_() @ Vector((x,y,z)) for y,z in pts)
    for k in range(3):
        for i in range(n):
            j = (i+1)%n
            face((first+k*n+i,first+k*n+j,first+(k+1)*n+j,first+(k+1)*n+i),rim_coat)
    for s in sides:
        with beside(x1 if s > 0 else x0,0,0,s):
            if s == coarse:
                patched([(s*y,z) for y,z in small_],lambda u,v,d: 0,coats[:1],(),step*2.4,flat=True)
            else:
                patched([(s*y,z) for y,z in small_],lambda u,v,d: field(s*u,v,d),coats,levels,step,flat=True)


def skirt(outline, height, deep, coat):
    """Upright band below an edge that is not level."""
    outline = ccw(outline)
    n, first = len(outline), len(vertices)
    for d in (0,-deep):
        vertices.extend(frame_() @ Vector((x,y,height(x,y)+d)) for x,y in outline)
    for i in range(n):
        j = (i+1)%n
        face((first+i,first+n+i,first+n+j,first+j),coat,True)


def web(points, w, across, up=(0,0,1), thick=2.4, rib=5, n=8, tones=None, bend=.8, wave=.9, seed=0, both=False, edges=True):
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
                seam_dash(c+u*(off*w/2)+m*(h+.52),d+v*(off*w/2)+q*(h+.52),u,m,belt_thread,.7)
    return rows


def sew(rows, places, coat=None, w=.85, lift=2.5, gap=.32):
    """Thread on a strap through (share of its length, distance from its middle)."""
    n = len(rows)-1
    def at(t, off):
        i = max(0,min(n-1e-4,t*n)); k = int(i)
        (c,u,m), (d,v,q) = rows[k], rows[k+1]
        f = i-k
        return c.lerp(d,f)+u.lerp(v,f)*off+m.lerp(q,f)*lift, m
    for (t0,a),(t1,b) in zip(places,places[1:]):
        p, q = at(t0,a)[0], at(t1,b)[0]
        count = max(1,round((q-p).length/5.4))
        for k in range(count):
            g, h = (k+gap/2)/count, (k+1-gap/2)/count
            s, m = at(t0+(t1-t0)*g,a+(b-a)*g)
            e, _ = at(t0+(t1-t0)*h,a+(b-a)*h)
            seam_dash(s,e,None,m,belt_thread if coat is None else coat,w)


def crossed(rows, a, b, half, coat=None):
    """Sewn box with a cross in it."""
    sew(rows,[(a,-half),(a,half),(b,half),(b,-half),(a,-half)],coat)
    sew(rows,[(a,-half),(b,half)],coat)
    sew(rows,[(a,half),(b,-half)],coat)


def steel_loop(w, h, bar, thick, coat=None, r=7):
    """Steel ring of a strap."""
    outer = ccw(pill(0,0,w,h,r,5))
    hoop_solid(outer,ccw(pill(0,0,w-bar*2,h-bar*2,max(2,r-bar*.6),5)),thick,fitting if coat is None else coat,1.2)
    chips(outer,thick/2,12,steel,(.25,.7),(2,12))


def collar(a, b, bands):
    """Round connector along a line: (from, to, radius, paint) in millimetres."""
    a, b = Vector(a), Vector(b)
    d = (b-a).normalized()
    for lo,hi,r,coat in bands:
        rod(a+d*lo,a+d*hi,r,coat,20)


def band(rows, coat, closed=False, open_=False):
    """Skin between outlines with the same number of points, without ends. `open_` outlines do not close."""
    n, first = len(rows[0]), len(vertices)
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-(0 if closed else 1)):
        a, b = first+k*n, first+(k+1)%len(rows)*n
        for i in range(n-1 if open_ else n):
            j = (i+1)%n
            face((a+i,a+j,b+j,b+i),coat,True)


def placard(w, h, lines, coat=None, rivets=True):
    """Black engraved plate with a pale edge: lines are (x, y, words, size)."""
    outline = ccw(pill(0,0,w,h,1.6,2))
    solid(outline,-.6,1.1,plate if coat is None else coat,.4)
    for a,b,c,d in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        stroke(a*(w/2-1),b*(h/2-1),c*(w/2-1),d*(h/2-1),1.3,.35,cast_grey)
    for x,y,words,size in lines:
        say(x,y,words,size,1.4)
    if rivets:
        for a in (-1,1):
            for b in (-1,1):
                rivet(a*(w/2-3),b*(h/2-3),1.1,1.5,fitting,.8,8)


def corners(places, steps=5):
    """Closed outline whose corners have radii of their own: (x, y, radius)."""
    pts, out = [Vector((x,y,0)) for x,y,_ in places], []
    for i,p in enumerate(pts):
        a, b = pts[i-1]-p, pts[(i+1)%len(pts)]-p
        d = min(places[i][2],a.length*.48,b.length*.48)
        for j in range(steps+1):
            t = j/steps
            q = p+a.normalized()*d*(1-t)**2+b.normalized()*d*t*t
            out.append((q.x,q.y))
    return ccw(out)


def smooth(a, b, x):
    t = max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)


def draped(outline, place, seed, wear=None, step=7.6):
    """Cloth over foam in one sheet. `place` puts (x, y) into the frame, `wear` gives how pale it is there;
    the game lays the relief of the weave on it."""
    patched(outline,lambda x,y,d: .5*fbm(x,y,.012,seed,2)+.3*fbm(x,y,.07,seed+5,2)-.3*exp(-d/6)+(wear(x,y) if wear else 0),(cloth_low,cloth,cloth_pale),(-.22,.3),step,place)


def twill(rows, coat_a, coat_b, flip=False):
    """Skin of carbon cloth over rows of places: slanted ribs in two tones, their edges on the diagonals."""
    n, first = len(rows[0]), len(vertices)
    for row in rows:
        vertices.extend(frame_() @ Vector(p) for p in row)
    for k in range(len(rows)-1):
        for i in range(n-1):
            a, b, c, d = (first+k*n+i,first+k*n+i+1,first+(k+1)*n+i+1,first+(k+1)*n+i)
            one, two = (coat_a,coat_b) if (i+k)%2 else (coat_b,coat_a)
            face((a,d,b) if flip else (a,b,d),one,True); face((b,d,c) if flip else (b,c,d),two,True)


def even(path, n):
    """The same path with n places at even distances."""
    pts, marks = [Vector(p) for p in path], [0]
    for a,b in zip(pts,pts[1:]):
        marks.append(marks[-1]+(b-a).length)
    out, k = [], 0
    for i in range(n):
        s = marks[-1]*i/(n-1)
        while k < len(pts)-2 and marks[k+1] < s:
            k += 1
        out.append(pts[k].lerp(pts[k+1],(s-marks[k])/max(1e-6,marks[k+1]-marks[k])))
    return out


def rope(points, r, step=2.6, n=18, pitch=36):
    """Rope in two colours: the net turns with the stripes, so that their edges stay clean."""
    run, u = arc(points,8), None
    run = even(run,round(sum((b-a).length for a,b in zip(run,run[1:]))/step)+1)
    first = len(vertices)
    for i,p in enumerate(run):
        d = (run[min(i+1,len(run)-1)]-run[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        for j in range(n):
            a = (j/n+i*step/pitch)*tau
            q = r*(1+.03*sin(a*9)) # Threads of the sleeve.
            vertices.append(frame_() @ (p+(u*cos(a)+v*sin(a))*q))
    for i in range(len(run)-1):
        for j in range(n):
            a, b = first+i*n+j, first+i*n+(j+1)%n
            t = noise.noise(vertices[a]*.09)
            face((a,b,b+n,a+n),(yellow_low if t < -.28 else safety) if j < n*.5 else rubber,True)


def bolts(places, r=3.4, h=2.4, coat=None):
    """Dark round heads in a row of places (x, y), on the plane of the frame."""
    for x,y in places:
        turned(x,y,[(r,-.2),(r,h*.7),(r*.8,h)],black_pale if coat is None else coat,10)
        cap(x,y,h,r*.8,black_pale if coat is None else coat,10)
        with local(x,y,h+.3,(x*.7+y*1.3)):
            stroke(-r*.55,0,r*.55,0,0,.8,shroud)


# Panel, pedestal, consoles and walls of the other scripts, drawn about 15 mm behind their faces: they
# hide what lies beyond.
SCREENS = [(-260,488,-345),(260,488,-345),(255,480,-170),(-255,480,-170)]
SCREENS += [(-60,360,-515),(60,360,-515),(95,420,-365),(-95,420,-365), (-60,388,-890),(60,388,-890),(60,388,-515),(-60,388,-515)]
for x in (-1,1):
    SCREENS += [(x*315,-475,-682),(x*430,-475,-682),(x*430,200,-682),(x*315,200,-682)]
    SCREENS += [(x*315,-475,-890),(x*315,200,-890),(x*315,200,-682),(x*315,-475,-682)]
    SCREENS += [(x*305,217,-890),(x*305,458,-890),(x*305,458,-520),(x*305,217,-650)]
    SCREENS += [(x*305,232,-645),(x*395,232,-645),(x*395,352,-502),(x*305,352,-502)]
    SCREENS += [(x*312,352,-500),(x*390,352,-500),(x*262,478,-190),(x*275,478,-190)]
    SCREENS += [(x*460,-475,-680),(x*460,380,-680),(x*460,380,-350),(x*460,-475,-350)]


always, parts = [], [] # Faces that stay although the pilot cannot see them, and those of each part: (first, end).


@contextmanager
def kept():
    first = len(faces)
    yield
    always.append((first,len(faces)))


def drop_unseen(reach=(125,125,120), keep=3000):
    """Leave out small faces that no place of the head can see, but nothing drawn under kept()."""
    # The place of rest and as far as the head sways in the game, then the corners and sides of the box it can reach.
    eyes = [Vector()]+[Vector((x,y,z)) for x in (-18,18) for y in (-18,18) for z in (-18,18)]
    eyes += [Vector((x*reach[0],y*reach[1]*(1 if y > 0 else .6),z*reach[2])) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if abs(x)+abs(y)+abs(z) in (1,3)]
    words = {i for i,_ in lettering._cards}
    opaque = [i for i in range(len(faces)) if i not in words]
    tree = BVHTree.FromPolygons(vertices+[Vector(p) for p in SCREENS],[faces[i] for i in opaque]+[tuple(range(len(vertices)+k,len(vertices)+k+4)) for k in range(0,len(SCREENS),4)])
    fixed = {i for first,end in always for i in range(first,end)}

    def shown(i, ids):
        if i in fixed:
            return True
        pts = [vertices[v] for v in ids]
        n = sum(((p-pts[0]).cross(q-pts[0]) for p,q in zip(pts[1:],pts[2:])),Vector())
        area = n.length
        if area < 1e-9:
            return True
        n /= area
        middle_ = sum(pts,Vector())/len(pts)
        facing = [e for e in eyes if n.dot((e-middle_).normalized()) > -.06]
        if facing and (area > keep*2 or max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36):
            return True # Too long to judge by a few points.
        spots = [middle_+n*.05]+[middle_.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]
        return any(tree.ray_cast(e,(spot-e).normalized(),(spot-e).length-.12)[0] is None for spot in spots for e in facing)

    place, faces_, surfaces_ = {}, [], []
    for i,(ids,look) in enumerate(zip(faces,surfaces)):
        if shown(i,ids):
            place[i] = len(faces_)
            faces_.append(ids); surfaces_.append(look)
    for name,first,end in parts:
        print('# %s: %d of %d triangles' % (name,sum(len(faces[i])-2 for i in range(first,end) if i in place),sum(len(faces[i])-2 for i in range(first,end))))
    used = sorted({v for ids in faces_ for v in ids})
    new = {v:i for i,v in enumerate(used)}
    vertices[:] = [vertices[v] for v in used]
    faces[:] = [tuple(new[v] for v in ids) for ids in faces_]
    surfaces[:] = surfaces_
    lettering._cards[:] = [(place[i],key) for i,key in lettering._cards if i in place]


# --- Floor -----------------------------------------------------------------------------------------------------------
def wall_x(y):
    """Half the width between the walls of the footwells."""
    return 262 if y < 700 else 262-27*(y-700)/350


def scrape(x, y, z, turn, long, wide, coat, bend=0):
    """Mark of a shoe on a level plate, pointed at both ends."""
    n, left, right = max(2,round(long/9)), [], []
    for i in range(n+1):
        t = i/n
        a = turn+bend*(t-.5)
        c = Vector((x+cos(turn)*long*(t-.5)-sin(turn)*bend*long*(t-.5)**2,y+sin(turn)*long*(t-.5)+cos(turn)*bend*long*(t-.5)**2,z+.35+.25*dice.random()))
        w = wide/2*(max(0,1-abs(2*t-1)**2.4))**.5+.05
        for run,e in ((left,1),(right,-1)):
            run.append(c+Vector((-sin(a)*w*e,cos(a)*w*e,0)))
    first = len(vertices)
    for p,q in zip(right,left):
        vertices.extend((frame_() @ p,frame_() @ q))
    for i in range(n):
        q = first+i*2
        face((q,q+2,q+3,q+1),coat)


def floor_():
    with kept():
        plank([(-345,BACK-6,FLOOR-1.5),(345,BACK-6,FLOOR-1.5),(345,FRONT+4,FLOOR-1.5),(-345,FRONT+4,FLOOR-1.5)],ground_low)
    dirty = lambda seed: lambda x,y,d: .42*fbm(x,y,.012,seed)+.3*fbm(x,y,.05,seed+4)
    patched([(-338,BACK+1),(338,BACK+1),(338,-150),(-338,-150)],dirty(3),(soil,ground_low,ground),(-.55,.15),19,lambda x,y: (x,y,FLOOR))
    for s in (-1,1):
        patched([(s*276,-150),(s*338,-150),(s*338,340),(s*276,340)],dirty(8+s),(soil,ground_low,ground),(-.6,.15),21,lambda x,y: (x,y,FLOOR))
        for y in range(-430,330,95):
            with local(s*291,y,FLOOR):
                fast(0,0,3,0,ground_low,cast_low)
    for y in (-420,-330,-240): # Beams across the floor behind the seat.
        solid(ccw(pill(0,y,640,24,3,2)),FLOOR-1,FLOOR+11,ground_low,2)
        for x in range(-300,301,50):
            rivet(x,y,FLOOR+11,2.8,ground,1.3)
    patched([(-296,340),(296,340),(296,459),(262,459),(262,FRONT),(-262,FRONT),(-262,459),(-296,459)],dirty(6),(soil,ground_low,ground),(-.3,.35),24,lambda x,y: (x,y,FLOOR))
    for s in (-1,1):
        # Raised plate for each foot, its lip toward the seat rubbed bright by heels.
        z = FLOOR+9
        outline = [(s*66,434),(s*257,434),(s*257,700),(s*(wall_x(FRONT)-5),FRONT-3),(s*66,FRONT-3)]
        def used(x, y, d, s=s):
            heel = .75*exp(-((abs(x)-176)/46)**2-((y-520)/60)**2)+.4*exp(-((abs(x)-190)/44)**2-((y-650)/70)**2)
            return .26*fbm(x,y,.010,s*5)+.36*fbm(x*1.5,y*.55,.055,s*7)+heel*(.45+.9*noise.noise(Vector((x*.09,y*.035,s))))+.9*exp(-(y-434)/6)*(.55+.6*noise.noise(Vector((x*.05,3,s))))
        patched(outline,used,(ground_low,ground,ground_pale,well_rub),(-.3,.32,.8),8.6,lambda x,y: (x,y,z))
        quad([(s*66,434,FLOOR),(s*257,434,FLOOR),(s*257,434,z),(s*66,434,z)],ground_pale,(0,-1,0))
        worn([(s*70,434,z),(s*160,434,z),(s*254,434,z)],46,bared,(.5,1.7),(4,46))
        # Second plate, a hand nearer to the seat.
        with local(0,0,FLOOR):
            solid(ccw([(s*70,372),(s*284,372),(s*284,414),(s*70,414)]),-1,4,ground,1)
            worn([(s*74,372,3.6),(s*180,372,3.6),(s*280,372,3.6)],34,bared,(.4,1.5),(4,50)); worn([(s*74,414,3.6),(s*280,414,3.6)],12,well_rub,(.4,1.1),(4,30))
            for x in (92,150,208,266):
                fast(s*x,393,3,4,ground_low,well_rub)
        with local(0,0,z):
            for x,y in ((80,450),(162,450),(244,450),(80,600),(244,600),(80,760),(240,760),(80,940),(226,940)):
                fast(s*x,y,3.4,0,ground,well_rub)
            stroke(s*72,690,s*254,690,.4,1.1,soil)
        for _ in range(15):
            x, y = s*dice.gauss(172,36), dice.gauss(545,70)
            if 82 < abs(x) < 246 and 446 < y < 900:
                scrape(x,y,z,dice.gauss(1.57,.25),dice.uniform(12,50),dice.uniform(1.4,5),scuff if dice.random() < .3 else ground_low,dice.uniform(-.2,.2))
        for _ in range(52):
            x, y = s*dice.gauss(172,44), dice.gauss(550,90)
            if 78 < abs(x) < 250 and 440 < y < 980:
                scrape(x,y,z,dice.gauss(1.5,.4),dice.uniform(6,42),dice.uniform(.3,.9),dice.choice((well_rub,well_rub,ground_pale,bared)),dice.uniform(-.2,.2))
        for _ in range(30): # Grit in the corners.
            with local(s*dice.uniform(75,280),dice.choice((420,432))-abs(dice.gauss(0,5)),FLOOR+.5):
                cap(0,0,0,.6+1.8*dice.random()**2,dice.choice((soil,scuff,well_rub)),5)


# --- Walls of the footwells ----------------------------------------------------------------------------------------------
def on_wall(s, y, z, out=0):
    """Frame on a wall of the footwell, looking into it; its first axis runs along the wall."""
    way = Vector((0,1,0)) if y < 700 else Vector((-s*27,350,0)).normalized()
    look = Vector((-s*way.y,way.x*s,0))
    return laid(Vector((s*wall_x(y),y,z))+look*out,way*-s,(0,0,1))


def wells():
    top = -330
    for s in (-1,1):
        for y0,y1 in ((460,700),(700,FRONT)):
            long = hypot(y1-y0,wall_x(y0)-wall_x(y1))
            with on_wall(s,y0,0) if y0 == 700 else laid((s*262,460,0),(0,-s,0),(0,0,1)):
                g = lambda v: -s*v
                wear = lambda u,w,d: .36*fbm(u,w,.011,s*4+y0)+.26*fbm(u,w,.05,s*6)+.45*exp(-((w+850)/50)**2)*fbm(u,w,.06,3)
                with kept():
                    patched([(g(0),FLOOR-3),(g(long),FLOOR-3),(g(long),top),(g(0),top)],wear,(well_low,well,well_pale),(-.26,.36),16,flat=True)
                # Riveted skins with their seams.
                for lo,hi in ((-884,-742),(-706,-586),(-550,-346)):
                    a, b = 16, long-(10 if y0 == 460 else 12)
                    shape = ccw([(g(a),lo),(g(b),lo),(g(b),hi),(g(a),hi)])
                    solid(shape,-.5,1.8,well,.7)
                    chips(inset(shape,.7),1.8,14,well_rub,(.4,1),(4,30)); chips(inset(shape,.7),1.8,5,bared,(.3,.6),(3,12))
                    for i in range(int((b-a)/16)):
                        for w in (lo+7,hi-7):
                            rivet(g(a+9+i*16),w,1.8,2,well_pale if (i*3+int(w))%5 else well_rub,.9,5)
                # Long stiffeners between them.
                for w in (-724,-568):
                    foot = ccw([(g(2),w-15),(g(long-2),w-15),(g(long-2),w+15),(g(2),w+15)])
                    solid(foot,-.5,2.6,well_low,.7)
                    solid(ccw([(g(4),w-4.5),(g(long-4),w-4.5),(g(long-4),w+4.5),(g(4),w+4.5)]),2,17,well,1.6)
                    solid(ccw([(g(4),w-4.5),(g(long-4),w-4.5),(g(long-4),w+13),(g(4),w+13)]),14.6,17.4,well_pale,.8)
                    worn([(g(6),w-4.5,17.2),(g(long/2),w-4.5,17.2),(g(long-6),w-4.5,17.2)],16,well_rub,(.4,1),(5,34))
                    for i in range(int(long/22)):
                        rivet(g(14+i*22),w-10.5,2.6,2.2,well_pale if i%4 else well_rub,1,6)
        # Post at the wall's rear edge with its screws, as the photograph shows its seams.
        with laid((s*262,460,0),(0,-s,0),(0,0,1)):
            post = ccw([(0,FLOOR+2),(-s*13,FLOOR+2),(-s*13,top),(0,top)])
            solid(post,-.4,5,well_pale,1.4); worn([(-s*12.4,FLOOR+20,4.6),(-s*12.4,-600,4.6),(-s*12.4,top-10,4.6)],24,well_rub,(.4,1),(6,44))
            for w in range(-870,-340,44):
                fast(-s*6.5,w,2.6,5,well_pale,cast_grey)
        with on_wall(s,700,0): # Rib at the bend.
            solid(ccw([(-9,FLOOR+2),(9,FLOOR+2),(9,top),(-9,top)]),-3,19,well_low,2); worn([(s*8.4,FLOOR+20,18),(s*8.4,top-10,18)],14,well_rub,(.4,1),(6,40))
        # Loom along the wall, in clips.
        for k,(w,h,r,coat) in enumerate(((0,10,6,cable),(-14,9,4.4,rubber),(-25,8,3.4,cable_grey),(-33,7,2.6,cable_olive))):
            pts = []
            for y,z in ((474,-452),(496,-456),(530,-463),(600,-470),(690,-474),(780,-470),(900,-462),(1040,-452)):
                pts.append((s*(wall_x(y)+(9 if y < 480 else -h-3-1.5*sin(y*.03+k)-(9 if abs(y-700) < 20 else 0))),y,z+w))
            tube(arc(pts,5),r,coat,8)
        with on_wall(s,484,-470):
            solid(ccw(pill(0,0,24,66,9,4)),1.6,6,rubber,1.6)
        for y,z in ((524,-461),(600,-470),(790,-470),(910,-461)):
            with on_wall(s,y,z-14):
                solid(ccw(pill(0,0,12,58,3,2)),18,20.4,cast_low,.8)
                for v in (-25,25):
                    box(0,v,18.4,12,6,18,cast_low); hexbolt(0,v,2.8,20.4)
        # Junction box with a plug, low on the wall ahead of the pedal.
        with on_wall(s,812,-646):
            solid(ccw(pill(0,0,92,64,4,3)),1,30,casting,2.4)
            for u in (-39,39):
                for v in (-25,25):
                    fast(u,v,3,30,casting,cast_grey)
            chips(inset(ccw(pill(0,0,92,64,4,3)),2.4),30,14,cast_grey,(.4,1),(3,18))
            solid(ccw(pill(0,8,54,20,1.6,2)),29.6,31,card_,.2); say(0,8,'BRAKE\nPRESSURE',4.6,31.3,plate)
            turned(0,-16,[(11,30),(11,34),(8.6,35),(8.6,48),(7,50)],cast_grey,18); cap(0,-16,50,7,rubber,12)
        with kept(): # Returns between the wells and the consoles, down to the floor and up behind the panel.
            quad([(s*261.6,461,FLOOR-4),(s*500,461,FLOOR-4),(s*500,461,-430),(s*420,461,top),(s*261.6,461,top)],well_low,(0,-1,0))
            quad([(s*268,460,FLOOR-4),(s*268,700,FLOOR-4),(s*268,700,top),(s*268,460,top)],well_low,(s,0,0))
            quad([(s*268,700,FLOOR-4),(s*241,FRONT+4,FLOOR-4),(s*241,FRONT+4,top),(s*268,700,top)],well_low,(s,0,0))
    with aft(0,FRONT,0): # Bulkhead that closes the wells in front.
        with kept():
            patched([(-240,FLOOR-3),(240,FLOOR-3),(240,top),(-240,top)],lambda u,w,d: .5*fbm(u,w,.01,9)+.3*fbm(u,w,.05,4),(well_low,well),(.12,),22,flat=True)
        for x in (-190,-95,0,95,190):
            solid(ccw([(x-15,FLOOR+2),(x+15,FLOOR+2),(x+15,top),(x-15,top)]),-.5,2.4,well_low,.7); solid(ccw([(x-5,FLOOR+2),(x+5,FLOOR+2),(x+5,top),(x-5,top)]),2,17,well,1.6)
            for k in range(23):
                for u in (-10,10):
                    rivet(x+u,FLOOR+18+k*24,2.4,2.2,well_pale,1,5)
        for w in (-760,-560,-400):
            solid(ccw([(-236,w-17),(236,w-17),(236,w+17),(-236,w+17)]),-.5,11,well,2)
            for k in range(20):
                rivet(-228+k*24,w+9,11,2.4,well_pale,1.1,6)
    with kept():
        quad([(-240,FRONT+6,FLOOR-4),(240,FRONT+6,FLOOR-4),(240,FRONT+6,top),(-240,FRONT+6,top)],well_low,(0,1,0))
        quad([(-262,468,top),(262,468,top),(262,700,top),(-262,700,top)],well_low,(0,0,-1))
        quad([(-262,700,top),(262,700,top),(236,FRONT,top),(-236,FRONT,top)],well_low,(0,0,-1))


# --- Pedals --------------------------------------------------------------------------------------------------------------
def pedals():
    """Hanging plates with two bolts each, their lower corners rubbed through to the metal."""
    up = Vector((0,.521,.854))
    for s in (-1,1):
        with laid((s*199.5,572,-619),(1,0,0),up):
            shape = corners([(-50.5,0,7),(50.5,0,7),(47,214,16),(-47,214,16)],5)
            def used(u, v, d):
                return .5*fbm(u,v,.02,s*3)+.35*fbm(u,v,.09,s*4)+.55*exp(-((u*u)/46**2)-((v-52)/44)**2)+.75*exp(-d/2.4)*(.4+noise.noise(Vector((u*.08,v*.08,s))))+(.9*exp(-(50-abs(u))/8-v/7))
            patched(shape,used,(ground_low,ground,ground_pale,well_rub,bared),(-.2,.42,.9,1.25),6.4,flat=True)
            solid(inset(shape,-.8),-7,-.3,ground_low,1)
            worn([(-48,.6,-.6),(0,.6,-.6),(48,.6,-.6)],30,bared,(.5,1.6),(3,24))
            for q in (-1,1):
                worn([(q*30,.4,-.4),(q*46,1.6,-.4),(q*50.4,10,-.4),(q*50,34,-.4)],16,bared,(.6,1.8),(3,14))
            for u,v in ((-s*2.5,26),(-s*2.5,97),(-s*2.5,176)): # Bolt holes.
                turned(u,v,[(7.6,.1),(7.2,1.2),(5.6,1)],ground_pale,18); cap(u,v,.6,5.8,shroud,14)
            for v in (52,70,124,142): # Ribs under the sole.
                solid(ccw(pill(0,v,74,5,2.4,3)),-.2,1.6,ground,.9)
                worn([(-34,v,1.8),(34,v,1.8)],6,well_rub,(.4,1),(4,18))
            for u in (-36,36):
                tube(arc([(u,20,-8),(u,110,-20),(u*.9,190,-44),(u*.7,262,-110)],5),6,cast_low,10)
                hexbolt(u,206,4,0,cast_low)
            rod((-44,34,-14),(44,34,-14),6,cast_low,12); box(0,120,-9,40,60,14,casting,3)
        # Bar and rod that carry it, up behind the panel.
        rod((s*140,742,-428),(s*255,742,-428),11,casting,16)
        tube(arc([(s*199,700,-500),(s*196,800,-520),(s*190,1040,-560)],5),7.4,fitting,12)
        with laid((s*199,716,-492),(1,0,0),(0,.4,1)):
            box(0,0,4,50,44,30,casting,5); hexbolt(-14,0,4,4); hexbolt(14,0,4,4)


# --- Cushion --------------------------------------------------------------------------------------------------------------
SEATING = corners([(-250,-74,24),(250,-74,24),(262,70,60),(275,232,40),(281,331,6),(205,317,60),(127,337,6),(58,232,20),(43,184,22),
    (-43,184,22),(-58,232,20),(-127,337,6),(-205,317,60),(-281,331,6),(-275,232,40),(-262,70,60)],7)
seat_edge = border(SEATING)
crumple = {}


def fold_lines():
    """Soft creases that the pilot's weight has left: across under the thighs, and out of the corners."""
    out = []
    for _ in range(22):
        s = dice.choice((-1,1))
        if dice.random() < .5:
            x, y, turn, long = s*dice.uniform(100,220), dice.uniform(80,290), dice.gauss(0,.3), dice.uniform(60,140)
        else:
            x, y, turn, long = s*dice.uniform(30,220), dice.uniform(-60,80), dice.uniform(0,pi), dice.uniform(50,120)
        bend = dice.uniform(-.8,.8)
        pts = [(x+cos(turn+q*bend)*long*q,y+sin(turn+q*bend)*long*q) for q in (-.5,-.25,0,.25,.5)]
        out.append((pts,dice.uniform(1.6,3.8),dice.uniform(9,15)))
    return out


folds = fold_lines()


def creased(x, y):
    """Depth of the creases at a place."""
    total = 0
    for pts,deep,wide in folds:
        near, at = 1e9, 0
        for j,((ax,ay),(bx,by)) in enumerate(zip(pts,pts[1:])):
            dx, dy = bx-ax, by-ay
            t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
            d = hypot(x-ax-dx*t,y-ay-dy*t)
            if d < near:
                near, at = d, (j+t)/4
        if near < wide*3:
            total += sin(pi*at)**.7*deep*(-exp(-(near/(wide*.6))**2)+.5*exp(-((near-wide*1.5)/wide)**2))
    return total


def cushion(x, y):
    """Height of the seat cushion: high under the knees, hollow where the pilot sits, soft at its edges."""
    key = (round(x,1),round(y,1))
    if key not in crumple:
        front = smooth(15,380,y)
        z = -800+102*front+24*min(1.1,(x/262)**2)*(1-front)+10*exp(-(y+74)/30)
        z += 7*smooth(150,260,y)*(1-min(1,(abs(abs(x)-(170+(y-200)*.27))/86)**2))
        z += creased(x,y)+2*fbm(x,y,.010,3,2)
        z += 8*sum(exp(-((abs(x)-a)**2+(y-b)**2)/(2*13**2)) for a,b in ((281,331),(127,337))) # Its corners stand up.
        d = max(0,seat_edge(x,y))
        crumple[key] = z-17*(1-(1-(1-min(1,d/20))**2.3)**.6)
    return crumple[key]


def rest(x, y):
    """Height of a strap that lies on the cushion: it spans the creases."""
    return max(cushion(x+r*cos(i*tau/8),y+r*sin(i*tau/8)) for r in (0,12,22) for i in range(8 if r else 1))+2.2


def cushion_():
    used = lambda x,y: .3*exp(-((abs(x)-190)/60)**2-((y-300)/40)**2)-.22*exp(-(x/120)**2-((y-20)/90)**2)
    draped(SEATING,lambda x,y: (x,y,cushion(x,y)),3,used)
    skirt(SEATING,cushion,46,cloth_hem)
    n, runs = len(SEATING), []
    pale = lambda p: abs(p[0]) < 134 and p[1] > 170 or p[1] > 312
    for i,p in enumerate(SEATING+SEATING[:1]): # Blue piping in front and around the gap, dark along the sides.
        if not runs or pale(p) != runs[-1][0]:
            runs.append((pale(p),[runs[-1][1][-1]] if runs else []))
        runs[-1][1].append((*p,cushion(*p)+1.2))
    for light,run in runs:
        if len(run) > 1:
            tube(run,2.1,piping if light else piping_dark,7)
    for _ in range(30): # Lint and loose threads.
        x, y, a, l = dice.uniform(-250,250), dice.uniform(-40,310), dice.uniform(0,pi), dice.uniform(3,11)
        p, q = (x,y), (x+l*cos(a),y+l*sin(a))
        if seat_edge(*p) > 12 and seat_edge(*q) > 12:
            seam_dash(Vector((*p,cushion(*p)+2.2)),Vector((*q,cushion(*q)+2.2)),None,Vector((0,0,1)),dice.choice((cloth_pale,thread,belt_thread)),.35)


def pads():
    """Smooth flap in the middle and the two woven pads of the leg straps on top of the cushion."""
    flap = corners([(-46,180,10),(46,180,10),(54,30,30),(74,-66,10),(-74,-66,10),(-54,30,30)],5)
    edge_ = border(flap)
    top = lambda x,y: rest(x,y)+1+2.4*(1-(1-min(1,max(0,edge_(x,y))/9))**2)
    patched(flap,lambda x,y,d: .5*fbm(x,y,.02,4)+.3*fbm(x,y,.08,5),(flat_low,flat_cloth),(.05,),8,lambda x,y: (x,y,top(x,y)))
    skirt(flap,top,6,flat_low)
    stitches([(x*.9,y) for x,y in flap+flap[:1]],lambda x,y: top(x,y)+.4,6,3.8,thread,.7)
    tab = [(-21,176),(21,176),(21,144),(-21,144)] # Sewn tab at the gap.
    solid_top = lambda x,y: top(0,160)+1.6
    first = len(vertices)
    vertices.extend(Vector((x,y,solid_top(x,y))) for x,y in tab); face(range(first+3,first-1,-1),belt)
    for a,b in ((0,1),(1,2),(2,3),(3,0),(0,2),(1,3)):
        run = [tuple(Vector(tab[a]).lerp(Vector(tab[b]),.12+.76*k/8)) for k in range(9)]
        stitches(run,lambda x,y: solid_top(x,y)+.4,4.6,3,thread,.7)
    for s in (-1,1):
        shape = corners([(s*x,y,r) for x,y,r in ((62,190,8),(100,206,8),(116,150,40),(136,88,40),(166,36,30),(174,-30,30),(124,-66,20),(72,-62,12),(60,20,40),(58,110,40))],5)
        off = border(shape)
        over = lambda x,y,h=0: (x,y,rest(x,y)+1.6+4.4*(1-(1-min(1,max(0,off(x,y))/10))**2.2)+h)
        draped(shape,over,11+s)
        skirt(shape,lambda x,y: over(x,y)[2],7,piping_dark)
        tube([(x,y,over(x,y)[2]+.4) for x,y in shape+shape[:1]],1.7,piping_dark,6)
        run = inset(shape,7.5)
        stitches(run+run[:1],lambda x,y: over(x,y)[2]+1.5,7,4.6,thread,.95)
        rows = web([over(s*90,172,2.6),over(s*87,188,2.8),over(s*83,204,3),(s*74,222,rest(s*74,222)+4),(s*60,240,rest(s*66,232)-6),(s*52,247,-772),(s*50,247,-806)],30,(1,0,0),(0,.4,1),2.2,5.4,7,seed=s*23)
        crossed(rows,.03,.15,10)


# --- Pan ------------------------------------------------------------------------------------------------------------------
GUARD = [(-180,-822),(-180,-768),(60,-760),(130,-744),(205,-695),(250,-651),(294,-586),(310,-573),(327,-574),(341,-592),(364,-638),(362,-700),(342,-775),(300,-822)]
PLATE = -738 # Top of the plate between the halves of the cushion, which carries the loop.


def pan():
    for s in (-1,1):
        carved(GUARD,s*284.8-1.6,s*284.8+1.6,chipped(.03,s*7,.8,3),(black,black_pale,black_worn),(.45,.86),13,black_pale,.6,coarse=s)
        lip = [Vector((s*284.8,y,z)) for y,z in GUARD[1:11]]
        worn(lip[3:8],40,steel,(.4,1.1),(3,30)); worn(lip,44,cast_grey,(.3,.9),(4,34))
        for y,z,r in ((341,-637,4.6),(319,-692,3.4),(300,-640,3),(262,-700,3),(180,-745,3),(40,-775,3),(-60,-775,3)):
            with beside(s*283,y,z,-s):
                hexbolt(0,0,r,0,fitting if r > 4 else cast_low)
        with beside(s*283,336,-608,-s): # Clip of the leg line at the top of the guard.
            solid(ccw(pill(0,0,20,34,5,4)),-.4,3.4,cast_grey,1); worn([(-8,-12,3.4),(-8,12,3.4)],8,steel,(.3,.8),(3,14)); rivet(0,9,3.4,3.4,fitting,2,10)
            turned(0,-6,[(6.4,3.4),(6.4,8),(4.6,9.4),(3.2,8)],nickel,18)
        # Boards that close the pan to the outside, in front and beside the gap.
        with kept():
            quad([(s*287.4,-182,FLOOR+1),(s*287.4,345,FLOOR+1),(s*287.4,345,-800),(s*287.4,-182,-800)],black,(s,0,0))
            quad([(s*112,347,FLOOR+1),(s*287,347,FLOOR+1),(s*287,347,-742),(s*112,347,-742)],black,(0,1,0))
            quad([(s*112,316,FLOOR+1),(s*112,347,FLOOR+1),(s*112,347,-742),(s*112,316,-742)],black,(-s,0,0))
        # Dark lip in front of the cushion with its standing corners, their paint worn off.
        rows = [[],[],[],[]]
        for k in range(27):
            t = k/26
            x, y = 286-165*t, 330+7*t-15*sin(pi*t)**.8
            z = -716+17*abs(2*t-1)**3+1.4*noise.noise(Vector((k*.4,s,2)))
            for row,(a,b) in zip(rows,((-5,-14),(6,-2),(13,-1),(17,-34))):
                row.append((s*x,y+a,z+b))
        band(rows if s > 0 else rows[::-1],black,open_=True)
        worn(rows[2][:5],9,steel,(.3,.8),(2,9)); worn(rows[2][-5:],22,steel,(.4,1.2),(2,12)); worn(rows[2],16,cast_low,(.4,1.1),(4,30))
        # Lugs of the frame beyond the plate.
        with local(s*106,331,PLATE-8):
            solid(ccw(pill(0,0,27,15,2,2)),-34,6,olive_pale,1.4); chips(inset(ccw(pill(0,0,27,15,2,2)),1.4),6,8,cast_grey,(.3,.9),(2,12)); rivet(0,0,6,3,cast_low,1.4,8)
        # Leg lines from the front of the pan down into the well.
        web([(s*170,349,-770),(s*171,356,-800),(s*176,372,-850),(s*184,410,-884),(s*204,470,-887),(s*216,520,-880)],19,(1,0,0),(0,1,.4),2,6,6,seed=s*31)
    with kept():
        quad([(-287,-180,-832),(287,-180,-832),(287,346,-832),(-287,346,-832)],shroud,(0,0,1))
        quad([(-287,-181,FLOOR+1),(287,-181,FLOOR+1),(287,-181,-770),(-287,-181,-770)],black,(0,-1,0))
        quad([(-113,316,FLOOR+1),(113,316,FLOOR+1),(113,316,PLATE-4),(-113,316,PLATE-4)],black,(0,1,0))
    # Plate that carries the firing loop, its rear edge rubbed, over a dark recess with two slots.
    shape = [(-72,248),(72,248),(119,315),(-119,315)]
    solid(shape,PLATE-4,PLATE-.6,olive_low,.8)
    patched(inset(ccw(shape),.8),lambda x,y,d: .4*fbm(x,y,.02,5)+.3*fbm(x,y,.09,3)+.55*exp(-(y-248)/7)-.35*exp(-(((x+6)/40)**2+((y-290)/20)**2)),(olive_low,olive_grey,olive_pale,cast_grey),(-.22,.36,.95),6.4,lambda x,y: (x,y,PLATE))
    worn([(-70,248.4,PLATE-.4),(0,248.4,PLATE-.4),(70,248.4,PLATE-.4)],44,bared,(.4,1.1),(3,34))
    with laid((0,249,PLATE-4),(1,0,0),(0,0,1)):
        solid(ccw([(-74,-62),(74,-62),(74,0),(-74,0)]),-2,0,black,.4)
        for x in (-34,34):
            solid(ccw(pill(x,-19,30,8,4,4)),-.4,.5,shroud,.1); hoop_solid(ccw(pill(x,-19,35,13,6,4)),ccw(pill(x,-19,30,8,4,4)),1.8,casting,.5)
            rivet(x,-19,.5,2.6,fitting,2,8)
        for x in range(-60,61,20):
            rivet(x,-6,0,1.7,cast_low,.9,6)
    quad([(-80,166,-801),(80,166,-801),(80,249,-801),(-80,249,-801)],shroud,(0,0,1))
    for x,y in ((-84,304),(84,304),(-58,258),(58,258)):
        with local(x,y,PLATE):
            fast(0,0,3,0,olive_low,cast_grey)


def loop():
    """Firing loop: a striped rope that stands in steel sleeves on a dark block."""
    with local(-6,284,PLATE):
        shape = ccw(pill(0,0,62,25,4,4))
        solid(shape,-1,18,bakelite,3.4); chips(inset(shape,3.4),18,16,cast_low,(.3,.9),(2,12))
        rod((-37,0,8),(37,0,8),4.6,fitting,14); rod((-33.4,0,8),(33.4,0,8),7,casting,14)
        solid(ccw(pill(0,-14,46,5,1.4,2)),0,5,casting,1); stroke(-17,-15,17,-15,5.2,1,cast_grey)
    up = Vector((0,.566,.825))
    at = lambda x,t: Vector((x-4,284,-721))+up*t*.955
    line = [(-17.4,6),(-19,12),(-24,21),(-32,38),(-45,58),(-54,78),(-53,98),(-40,113),(-20,120),(4,121),(28,118),(47,107),(56,89),(54,66),(43,44),(30,25),(20,12),(17.4,6)]
    rope([at(x,t) for x,t in line],9.4)
    for x in (-16,16):
        a, b = at(x*1.02,-6), at(x*1.17,11)
        d = (b-a).normalized()
        rod(a,b,10.4,fitting,18); rod(b-d*1.4,b+d*.8,11,blue,18); rod(a,a+d*4,12,casting,18)


def buckle_():
    """Round buckle of the harness on the cushion: steel plate, red disk and the black wing that turns."""
    strap = [(0,212,-800),(0,204,-782),(0,190,rest(0,176)+7),(0,160,rest(0,160)+7),(0,130,rest(0,130)+7),(0,104,rest(0,104)+8)]
    rows = web(strap,46,(1,0,0),(0,0,1),2.8,5.4,8,seed=5)
    crossed(rows,.8,.92,16)
    for s in (-1,1): # Cords beside the strap.
        tube(arc([(s*30,206,-792),(s*31,188,rest(30,176)+4),(s*33,150,rest(33,150)+6),(s*36,110,rest(36,110)+6)],6),3.4,piping_dark,8)
    z = max(rest(x,y) for x in (-34,0,34) for y in (30,60,90))+6
    with local(0,60,z), local(0,0,0,.05,'X'):
        base = ccw(corners([(-41,22,8),(-46,46,8),(-28,58,6),(28,58,6),(46,46,8),(41,22,8),(34,-34,20),(-34,-34,20)],4))
        solid(base,-2,5,fitting,1.4); chips(inset(base,1.4),5,30,steel,(.3,1),(3,16))
        solid(ccw(pill(0,45,46,26,3,3)),4,11,casting,1.8); cap(0,45,11.4,4,shroud,12); turned(0,45,[(5.6,11),(5,12),(4,11.4)],cast_low,14)
        for s in (-1,1):
            turned(s*35,39,[(7,4.8),(7,8),(5.8,9.4)],nickel,16); cap(s*35,39,9.4,5.8,nickel,16)
            with local(s*35,39,9.6,.6*s):
                stroke(-4.6,0,4.6,0,0,1.2,shroud)
        loft([oval(0,0,h,r,r,48) for h,r in ((4,40),(13,40),(15.4,38.4),(16,36))],red); turned(0,0,[(42.4,4.8),(42.4,9),(40.4,10)],casting,48)
        for _ in range(16):
            a, r = dice.uniform(0,tau), dice.uniform(28,36)
            with local(r*cos(a),r*sin(a),16.2,a+pi/2+dice.uniform(-.4,.4)):
                stroke(-dice.uniform(1,4),0,dice.uniform(1,4),0,0,.4,tag_low)
        fan = [(35.4*sin(a),35.4*cos(a)) for a in [radians(-50+10*i) for i in range(11)]]
        wing = ccw(fan+[(17,10),(12.6,0),(17,-10)]+[(-x,-y) for x,y in fan]+[(-17,-10),(-12.6,0),(-17,10)])
        loft([[(x,y,h) for x,y in pts] for pts,h in ((wing,15.6),(wing,23),(inset(wing,2.6),25.6))],black_pale,False)
        chips(inset(wing,2.6),25.6,20,cast_low,(.3,.9),(2,12))
        for k in range(4): # White strokes on the wing.
            stroke(-13+k*5,14,-13+k*5,25,25.9,1.7,ink)
        stroke(7,25,10.5,14.4,25.9,1.7,ink); stroke(10.5,14.4,14,25,25.95,1.7,ink)


def lap_belts():
    """Lap straps: from a ring at each side up to a steel bar, and from the bar over the cushion."""
    brown = (belt_dark,belt,belt_pale)
    for s in (-1,1):
        z = rest(s*240,20)
        with local(s*258,-3,z+4): # Reel of the strap with its ring.
            shape = ccw(corners([(-15,-26,5),(12,-26,5),(16,-6,5),(12,24,6),(-13,26,8)],4))
            solid([(s*x,y) for x,y in shape],-14,17,cast_grey,2.4); chips(inset(ccw([(s*x,y) for x,y in shape]),2.4),17,16,steel,(.4,1.2),(3,14)); hexbolt(0,-6,4.6,17)
        with laid((s*253,34,z+14),(1,0,0),(0,.5,.86)):
            hoop_solid(ccw(pill(0,0,46,30,14,6)),ccw(pill(0,0,34,18,9,6)),5,nickel,1.8)
        bar = Vector((s*230,140,rest(s*230,136)+17))
        way = Vector((s*.93,.36,0)).normalized()
        a = [Vector((s*253,38,z+18)),Vector((s*253,56,z+20)),Vector((s*248,90,rest(s*238,90)+24)),Vector((s*238,122,bar.z+4)),bar+Vector((0,0,2))]
        rows = web(a,40,[Vector((s,0,.1)),Vector((s,.1,.1)),Vector((s,.2,.1)),way,way],(0,0,1),2.6,5.4,8,brown,seed=s*41)
        tail = [bar+Vector((0,0,1)),bar+Vector((-s*4,-8,-7)),Vector((s*214,110,rest(s*214,108)+3)),Vector((s*188,86,rest(s*188,86)+1)),Vector((s*160,66,rest(s*160,66)-1.4)),Vector((s*126,46,rest(s*126,46)-5))]
        rows = web(tail,40,way,(0,0,1),2.6,5.4,8,brown,seed=s*43)
        sew(rows,[(.3,-7),(.95,-7)]); sew(rows,[(.3,7),(.95,7)])
        with laid(bar+Vector((0,2,1)),way,Vector((0,0,1)).cross(way)):
            steel_loop(56,17,3.6,4.6,cast_grey,4); worn([(-26,8,2),(26,8,2)],12,steel,(.4,1),(3,16))


# --- Arms and fittings beside the cushion ------------------------------------------------------------------------------------
def on_arm(x, a, b, lift=0):
    """Frame on a bar beside the cushion between two places (forward, up); its second axis runs from a to b
    and its third toward the pilot."""
    d = Vector((0,b[0]-a[0],b[1]-a[1])).normalized()
    return laid(Vector((x,(a[0]+b[0])/2,(a[1]+b[1])/2))+Vector((0,-d.z,d.y))*lift,(1,0,0),d)


def length(a, b):
    return hypot(b[0]-a[0],b[1]-a[1])


def link(x, a, b, w=9, thick=7, coat=None, lift=0):
    """Bar with round ends and a bolt at both."""
    long = length(a,b)+w
    with on_arm(x,a,b,lift):
        shape = ccw(pill(0,0,w,long,w/2,4))
        solid(shape,-thick,0,black_pale if coat is None else coat,1.2)
        chips(inset(shape,1.2),0,round(long/7),steel,(.3,.9),(2,14))
        for v in (-(long-w)/2,(long-w)/2):
            hexbolt(0,v,w*.3,0,cast_low)


def arms():
    # Left: the long arm with the handle for a quick way out.
    x, a, b, c = -276.5, (144,-717), (229,-654), (256,-626)
    with on_arm(x,a,b):
        long = length(a,b)
        shape = ccw(pill(0,0,19,long,3,3))
        solid(shape,-11,-.6,casting,1.6)
        hazard(0,0,17.6,long-1,0,19)
        chips(pill(0,0,17.4,long-2,2,2),.8,30,bared,(.4,1.2),(2,12))
        with local(0,0,1,tau/4):
            say(0,.6,'EGRESS',13,.4)
    with on_arm(x,b,c):
        shape = ccw(corners([(-9,-8,3),(9,-8,3),(8,30,7),(-6,34,7)],4))
        solid(shape,-10,1,black_pale,1.6); chips(inset(shape,1.6),1,14,steel,(.4,1.1),(2,12))
        turned(0,8,[(7,1),(7,7),(5.6,8.6)],nickel,20); cap(0,8,8.6,5.6,nickel,20)
    rod((x-6,252,-638),(x-6,303,-572),2.9,nickel,10); worn([(x-6,256,-631.6),(x-6,303,-569.6)],16,steel,(.5,1.2),(4,20))
    link(x+1,(66,-746),(158,-711),12,9,casting); link(x+4,(118,-735),(146,-708),8,6,fitting,8)
    with beside(x+10,140,-722,1): # Knob at the end of the handle.
        turned(0,0,[(8,-6),(8,4),(6,6)],casting,18); cap(0,0,6,6,black_pale,18)
    # Right: the arming lever, black with its word, its plate and its steel rod.
    x, a, b = 274, (256,-660), (336,-591)
    with on_arm(x,a,b):
        long = length(a,b)
        shape = ccw(corners([(-12,-long/2,4),(12,-long/2,4),(12,long/2-6,6),(7,long/2+2,5),(-8,long/2+2,5),(-12,long/2-8,6)],4))
        solid(shape,-13,0,black,2); chips(inset(shape,2),0,26,cast_low,(.3,1),(2,14))
        solid(ccw(pill(0,long/2-3,17,6,1.4,2)),-.4,1,tag_red,.4)
        for u,lo,hi in ((-10.6,-30,46),):
            stroke(u,lo,u,hi,.4,1.6,tag_red)
        with local(5.6,18,0,-tau/4):
            say(0,.2,'ARMED',11.5,.4)
        solid(ccw(pill(8.4,-32,6.6,38,1.4,2)),-.4,1.6,card_,.5); chips(pill(8.4,-32,6,36,1,2),1.6,8,steel,(.2,.6),(2,8))
        solid(ccw(pill(-3,-34,8,34,3,3)),-.4,.5,shroud,.1); turned(-7,-26,[(6.6,0),(6.6,4),(5,5.4),(3,4.6)],nickel,18)
        rod((-1,-20,4),(-1,-76,6),3,nickel,12); rod((-1,-30,4.6),(-1,-42,5),4.4,brass,12)
    link(x-1,(190,-712),(262,-660),9,7,casting,-3)
    with laid((x-6,206,-698),(1,0,0),(0,.82,.57)): # Bracket with a white knob.
        shape = ccw(corners([(-10,-24,5),(12,-24,5),(14,8,6),(4,24,6),(-10,20,5)],4))
        solid(shape,-14,4,casting,2); chips(inset(shape,2),4,14,steel,(.4,1.1),(2,12))
        turned(1,-9,[(7.4,4),(7.4,8),(5.6,9)],cast_low,18); loft([oval(1,-9,h,r,r,18) for h,r in ((8,4.6),(13,4.6),(15,3))],white); hexbolt(1,11,3.4,4)
    with on_arm(x,(74,-742),(168,-716)):
        shape = ccw(pill(0,0,17,98,3,3))
        solid(shape,-10,-.6,casting,1.6); hazard(0,0,15.6,97,0,13); chips(pill(0,0,15.4,96,2,2),.8,22,bared,(.4,1.1),(2,12))
        with local(0,0,1,-tau/4):
            say(0,.4,'MANUAL SEP',9,.4)
    link(x,(168,-717),(192,-711),10,8,casting)
    for s in (-1,1): # Rails with their sliders, aft along the guards.
        with local(s*276,-52,-752):
            solid(ccw(pill(0,0,9,216,2,2)),-16,0,cast_low,1.4); worn([(-s*4,-104,0),(-s*4,104,0)],40,steel,(.5,1.5),(4,40)); worn([(s*4,-104,0),(s*4,104,0)],14,steel,(.4,1),(4,30))
            for v,long in ((82,30),(36,22),(-64,26)):
                box(0,v,5,15,long,18,casting,2.4); fast(0,v,3,5,casting,cast_grey)


def left_panel():
    """Small panel of the suit's supply with its green button, the hose, the red ribbon and a grey strap."""
    with local(-262,30,-751), local(0,0,0,.16,'Y'):
        shape = ccw(corners([(-16,-62,4),(15,-62,4),(15,50,4),(4,62,6),(-16,62,4)],4))
        solid(shape,-44,0,casting,1.4); chips(inset(shape,1.4),0,24,cast_grey,(.4,1.2),(3,20))
        with local(-9,0,0,-tau/4):
            for v,words in ((44,'TEST'),(18,'G SUPP'),(-16,'NORM'),(-44,'EMGY')):
                say(-v,.4,words,5,.3)
        for v in (-54,2,54):
            fast(-11,v,2.4,0,casting,cast_grey)
        turned(6,28,[(7,0),(7,3),(5.8,4)],casting,18); loft([oval(6,28,h,r,r,20) for h,r in ((1,6),(8,6),(10.6,4.8),(11.6,2.4))],green)
        solid(ccw(pill(6,-20,9,50,3,3)),-.4,.5,shroud,.1); box(6,-30,13,4,12,15,black_pale,1.2); box(6,-10,8,4,9,9,fitting,1)
        turned(7,48,[(5.4,0),(5.4,4),(4,5)],nickel,16); cap(7,48,5,4,shroud,12)
    # Hose from its elbow beside the cushion over the edge of the shell and down behind it.
    collar((-268,-92,-772),(-268,-96,-690),((0,16,17,casting),(16,40,13.6,cast_low),(40,46,16,fitting),(46,58,14.4,casting),(58,64,16,fitting),(64,82,13.4,cast_grey)))
    corrugated([(-268,-96,-694),(-269,-102,-640),(-271,-128,-580),(-272,-176,-548),(-271,-232,-556),(-268,-282,-606),(-266,-306,-668)],11.4,hose_green,9,5.2,12)
    collar((-266,-303,-660),(-264,-318,-724),((0,14,13.4,cast_grey),(14,20,15,fitting),(20,46,12.8,casting),(46,66,15,cast_low)))
    rod((-253,-96,-716),(-240,-96,-712),4,fitting,10)
    tube(arc([(-256,-94,-744),(-246,-104,-720),(-244,-136,-700),(-254,-170,-740),(-262,-190,-790)],6),3.6,cable,8)
    # Elastic strap in a loop around the end of the rail.
    grey = (elastic_low,elastic,elastic)
    web([(-292,-50,-752),(-289,-52,-728),(-272,-54,-716),(-254,-56,-724),(-247,-58,-744),(-246,-60,-768)],33,(0,1,0),(0,0,1),2.2,4.6,8,grey,seed=61)
    # Crumpled red ribbon of the safety pin.
    ribbon_ = [(-290,96,-738),(-284,116,-722),(-268,122,-712),(-262,104,-722),(-272,78,-736),(-276,50,-738),(-270,20,-739),(-277,-8,-736),(-272,-30,-738)]
    across = [Vector((0,.3,1)),Vector((0,.2,1)),Vector((.2,.3,1)),Vector((.6,.2,.8)),Vector((1,0,.4)),Vector((1,.1,.1)),Vector((1,-.2,.2)),Vector((1,.2,.1)),Vector((1,0,.2))]
    web(ribbon_,17,across,(.3,0,1),.9,6,6,(tag_low,tag_red,tag_red),.3,2.4,seed=9,both=True,edges=False)
    turned(-262,112,[(3,-712),(5,-710),(3,-708)],fitting,12)


def right_panel():
    """Orange button, supply elbow and leads at the right of the cushion."""
    with local(263,28,-752), local(0,0,0,-.16,'Y'):
        shape = ccw(corners([(-15,-56,4),(16,-56,4),(16,36,4),(-6,44,6),(-15,36,4)],4))
        solid(shape,-44,0,casting,1.4); chips(inset(shape,1.4),0,22,cast_grey,(.4,1.2),(3,20))
        turned(-4,20,[(7,0),(7,3),(5.8,4)],casting,18); loft([oval(-4,20,h,r,r,20) for h,r in ((1,5.8),(7,5.8),(9.4,4.4),(10,2.2))],amber_)
        with local(8,0,0,tau/4):
            say(20,.4,'BEACON',4.6,.3); say(-26,.4,'KIT  AUTO',4.6,.3)
        solid(ccw(pill(-5,-26,8,34,3,3)),-.4,.5,shroud,.1); box(-5,-20,12,4,10,14,black_pale,1.2)
        for v in (-49,31):
            fast(11,v,2.4,0,casting,cast_grey)
    collar((268,-92,-772),(268,-98,-700),((0,16,16,casting),(16,38,12.6,cast_low),(38,44,15,fitting),(44,72,11,casting)))
    corrugated([(268,-98,-702),(269,-108,-640),(272,-140,-590),(274,-196,-584),(272,-250,-630),(270,-290,-700),(268,-330,-800)],10.4,rubber,8,5.6,12)
    for k,(r,coat) in enumerate(((4,cable),(3.2,cable_olive),(3.4,cable_grey))):
        tube(arc([(258-k*4,-80,-762),(254-k*3,-100,-722+k*5),(256-k*3,-140,-700+k*8),(262-k*3,-200,-716+k*8),(264-k*3,-280,-790),(266-k*4,-340,-890)],6),r,coat,8)


# --- Back --------------------------------------------------------------------------------------------------------------------
LEAN = radians(29)
FOOT = Vector((0,-75,-800))
AXIS_UP, OUT = Vector((0,-sin(LEAN),cos(LEAN))), Vector((0,cos(LEAN),sin(LEAN)))


def back_at(x, w, h=0):
    """Place on the leaning back: to the pilot's right, up along it, out of it."""
    return FOOT+Vector((x,0,0))+AXIS_UP*w+OUT*h


def on_back(x=0, w=0, h=0):
    """Frame on the back; its first axis points to the pilot's left."""
    return laid(back_at(x,w,h),(-1,0,0),AXIS_UP)


def wing(w):
    """Half width of the shell at a height, and how far its side stands out."""
    k = max(0,min(1,(w-4)/430))
    return 236+7*smooth(200,400,w)-22*smooth(430,480,w), 58+58*sin(pi*k**.85)**.8-14*smooth(430,480,w)


BACKREST = corners([(-146,18,22),(146,18,22),(170,120,60),(162,236,60),(142,310,50),(158,404,40),(138,466,22),(46,474,20),(-46,474,20),(-138,466,22),(-158,404,40),(-142,310,50),(-162,236,60),(-170,120,60)],6)
backrest_edge = border(BACKREST)


def padded(u, w):
    """Height of the back's cushion, drawn in by two seams along it."""
    d = max(0,backrest_edge(u,w))
    h = 34+7*exp(-((w-110)/80)**2)*(1-(u/170)**2)+3*fbm(u,w,.012,5)
    h -= 5*exp(-((abs(u)-58)/6)**2)*smooth(4,24,d)
    h += 3*exp(-((w-(190+.12*abs(u)))/9)**2)-4*exp(-((w-(206+.12*abs(u)))/10)**2) # Fold where the pilot bends.
    return 4+h*(1-(1-min(1,d/26))**2.4)**.66


def spanned(u, w):
    """Height of a strap on the back."""
    return max(padded(u+r*cos(i*tau/6),w+r*sin(i*tau/6)) for r in (0,14) for i in range(6 if r else 1))+2


def back():
    for s in (-1,1):
        rows = []
        for w in range(4,481,7):
            x, h = wing(w)
            path = [(x+1,-44),(x+2,h*.4),(x,h-9),(x-4,h-2),(x-11,h),(x-18,h-5),(x-27,h*.62),(x-42,h*.24),(x-60,8),(x-84,3),(128,2)]
            rows.append([back_at(s*p.x,w,p.y) for p in even(arc([(a,b,0) for a,b in path],5),42)])
        twill(rows,carbon,carbon_pale,flip=s < 0)
        worn([back_at(s*(wing(w)[0]-10),w,wing(w)[1]+.3) for w in range(10,476,30)],40,cast_low,(.4,1.2),(4,40))
        # Cap on the top edge of the shell and its bolts.
        x, h = wing(480)
        with on_back():
            loft([[(-s*x_,480+e,h_) for x_,h_ in ((x+2,-44),(x,h-8),(x-14,h),(x-30,h*.5),(128,4),(128,-44))] for e in ((-1,5) if s > 0 else (5,-1))],black,False)
        # Cloth sleeve around the wing low beside the hips.
        x, h = wing(96)
        ring = [(x+4,-20),(x+5,h*.6),(x,h-2),(x-11,h+5),(x-22,h-4),(x-33,h*.52),(x-56,14),(x-86,8)]
        web([back_at(s*a,96+4*sin(i),b) for i,(a,b) in enumerate(ring)],44,AXIS_UP,OUT,3,6.4,6,seed=s*71)
        # Side plate of the seat behind the wing, with its row of bolts.
        plate_ = [(back_at(0,w,h_).y,back_at(0,w,h_).z) for w,h_ in ((-6,20),(120,30),(400,20),(486,-4),(486,-96),(-6,-96))]
        carved(plate_,s*243-1.6,s*243+1.6,chipped(.03,s*5,.8,3),(casting,cast_low),(.75,),18,casting,.8,coarse=-s)
        for w in range(20,480,46):
            with laid(back_at(s*241.2,w,2),(0,s,0),(0,0,1)):
                fast(0,0,3,0,casting,cast_low)
    with on_back():
        solid(ccw([(-238,-20),(238,-20),(238,484),(-238,484)]),-60,-30,black,1.6)
        quad([(-132,-10,1),(132,-10,1),(132,484,1),(-132,484,1)],black,(0,0,1))
        draped(BACKREST,lambda u,w: (u,w,padded(u,w)),31,lambda u,w: -.2+.3*exp(-((abs(u)-84)/22)**2)*fbm(u*2,w*.4,.03,12),9)
        tube([(u,w,5) for u,w in BACKREST+BACKREST[:1]],2.6,piping_dark,7)
        for s in (-1,1):
            stitches([(s*58,w) for w in range(44,450,12)],lambda a,b: padded(a,b)+1.6,6.6,4,thread,.7)
        for u,w in ((-84,496),(84,496),(-150,496),(150,496),(-206,470),(206,470)):
            fast(u,w,3.4,2,black,cast_low)


def shoulders():
    """Beam between the back and the headrest: reel of the straps, gas lines, cartridges and the dark sheet over them."""
    with on_back():
        solid(ccw(pill(0,598,334,240,8,3)),-34,-6,black,2)
        # Sheet that hangs from the headrest.
        sheet_ = ccw(corners([(-86,508,6),(86,508,6),(90,690,4),(-90,690,4)],4))
        solid(sheet_,42,50,black_pale,1.2); chips(inset(sheet_,1.2),50,24,cast_low,(.4,1.1),(3,26))
        bolts([(-72,520),(72,520),(-30,520),(30,520),(-78,590),(78,590)],3.4,1.8)
        for u,w in ((-72,520),(72,520),(-30,520),(30,520),(-78,590),(78,590)):
            rivet(u,w,50,3,cast_grey,1.6,10)
        with local(0,556,50):
            placard(64,30,((0,8,'POWER RETRACTION',3.4),(0,1,'INERTIA REEL',3.4),(0,-7,'NO STEP  NO LIFT',2.6)),boxed)
        # Reel with its spring.
        rod((-112,488,22),(112,488,22),19,casting,22); rod((-118,488,22),(-96,488,22),23,black,20); rod((96,488,22),(118,488,22),23,black,20)
        for u in (-30,-20,-10,0,10,20,30):
            rod((u-2.4,488,22),(u+2.4,488,22),21.4,fitting if u%20 else cast_low,20)
        rod((34,488,22),(56,488,22),20.6,black_pale,20)
        for s in (-1,1):
            # Cartridges and lines beside the sheet.
            for w,h,r,coat,x0,x1 in ((522,6,11,tube_grey,92,160),(548,14,8,cast_low,92,156),(570,2,12,casting,92,162),(598,12,9,tube_low,92,154),(622,4,10,black_pale,92,160),(645,14,6,cast_low,92,156)):
                rod((s*x0,w,h),(s*x1,w,h),r,coat,16); rod((s*(x1-16),w,h),(s*(x1-9),w,h),r+1.6,cast_grey if r < 10 else black_pale,16)
                if r > 9:
                    rod((s*(x0+22),w,h),(s*(x0+25),w,h),r+1.2,fitting,16)
            for k,(r,coat) in enumerate(((3.4,fitting),(3,cable),(2.6,cast_low),(3.6,rubber))):
                tube(arc([(s*(100+k*13),658,16+k*3),(s*(104+k*12),624,24+k*2),(s*(118+k*10),580,27),(s*(108+k*14),536,24+k*3),(s*(128+k*8),500,16),(s*(150+k*7),468,-6)],6),r,coat,8)
            with local(s*138,498,10):
                solid(ccw(pill(0,0,36,42,4,3)),-20,22,black,2.4); bolts([(-11,-14),(11,14),(-11,14),(11,-14)],2.8,1.6,cast_low)
            with local(s*138,498,32):
                rivet(0,0,0,6,nickel,4,12)
            # Cross tubes that end beside the shoulders.
            rod((s*160,506,-14),(s*246,506,-14),26,casting,26); rod((s*222,506,-14),(s*225,506,-14),27.4,black,26); rod((s*246,506,-14),(s*248,506,-14),24.4,safety,26)
            tube(bent([(s*196,506,12),(s*196,512,34),(s*196,560,40),(s*188,592,34)],9,4),3.6,fitting,10); hexbolt(s*196,508,6,13,cast_grey)


def tubes():
    """Catapult tubes at both sides of the headrest with their blue rings, eyes and brackets."""
    for s in (-1,1):
        with on_back():
            with local(-s*205,0,-66), local(0,0,0,-tau/4,'X'): # The third axis runs up along the back.
                turned(0,0,[(30,150),(30,470),(37,472),(37,486),(33.6,488),(33.6,498),(31,500),(31,716),(33,718),(33,742),(29,748)],tube_grey,34)
                turned(0,0,[(37.6,487),(38.6,489),(38.6,497),(37.6,499),(33,499)],blue,34); cap(0,0,748,29,black_pale,30)
                turned(0,0,[(12,747.6),(12,752),(9,753)],fitting,20); cap(0,0,752.6,9,shroud,16); loft([oval(0,0,h,r,r,14) for h,r in ((752,5),(762,5),(765,3))],nickel)
            with local(-s*205,0,-4), local(0,0,0,-tau/4,'X'):
                turned(0,0,[(26,530),(27,534),(27,700),(24,708),(16,712)],tube_low,30); cap(0,0,712,16,casting,20)
                for z in (560,676):
                    turned(0,0,[(27.2,z-6),(29.4,z-5),(29.4,z+5),(27.2,z+6)],black_pale,30)
            # Bracket between both tubes, with a bolt and its yellow mark.
            with local(-s*205,600,20):
                solid(ccw(pill(0,0,40,60,4,3)),-8,10,casting,2); hexbolt(0,20,5,10); hexbolt(0,-20,5,10); box(0,0,10.6,20,14,1,safety,.6)
            with local(-s*205,704,-30):
                shape = ccw(corners([(-22,-22,6),(22,-22,6),(26,20,8),(0,44,16),(-26,20,8)],4))
                solid(shape,-40,34,casting,3); chips(inset(shape,3),34,20,cast_grey,(.4,1.3),(3,18)); turned(0,12,[(14,34),(14,38),(11,40),(8,38)],cast_grey,24); cap(0,12,37,8.4,shroud,16); rivet(0,12,37,4.6,nickel,8,12)
                fast(-12,-12,3.2,34,casting,cast_grey); fast(12,-12,3.2,34,casting,cast_grey)
            # Red plate that warns of the handle, small, on the front of the tube.
            with local(-s*205,655,24):
                danger_plate(.6)
        # Line from the cross tube up to the bracket, and the foot of the tubes on the bulkhead.
        tube(arc([back_at(s*236,500,8),back_at(s*244,540,14),back_at(s*243,600,4),back_at(s*238,660,-20),back_at(s*226,700,-24)],6),4,fitting,9)
        tube(arc([back_at(s*176,480,-20),back_at(s*180,440,-60),back_at(s*240,410,-80),back_at(s*252,330,-90),back_at(s*254,150,-96)],6),5,cable,9)
        with on_back(s*205,452,-60):
            solid(ccw(pill(0,0,96,44,8,4)),-44,38,casting,3); hexbolt(-38,0,7,38,cast_grey); hexbolt(38,0,7,38,cast_grey)
            chips(inset(ccw(pill(0,0,96,44,8,4)),3),38,22,cast_grey,(.4,1.2),(3,24))


def danger_plate(k=1.):
    """Red plate with its striped field."""
    solid(ccw(pill(0,0,64*k,86*k,2,2)),-.5,1,red,.3)
    with local(5*k,0,1):
        hazard(0,2*k,24*k,34*k,0,9*k)
        say(0,30*k,'DO NOT PULL',5*k,.4); say(0,-26*k,'HANDLE',5*k,.4)
    for i,c in enumerate('DANGER'):
        text(-22*k,(25-i*11)*k-4*k,1.4,c,9.4*k)


# --- Head box -------------------------------------------------------------------------------------------------------------------
HEAD = 652 # Lower edge of the head pad along the back.
TURN, FACE = 208, 150 # Where the pad bends over the box, and how far the box stands out.


def head_edge():
    over = TURN+62+96
    return corners([(-150,34,16),(-122,2,26),(-62,16,40),(0,-8,40),(62,16,40),(122,2,26),(150,34,16),(150,over,10),(-150,over,10)],6)


PADDING = head_edge()
padding_edge = border(PADDING)


def head_pad(u, q, lift=0):
    """Place on the wavy pad: across, and along it from its lower edge up and over the box."""
    d = max(0,padding_edge(u,q))
    t = 34+7.5*cos(u*tau/138)+1.6*fbm(u,q,.02,3)-3*exp(-((q-96)/34)**2)*(1-(u/150)**2)
    t = 3+t*(1-(1-min(1,d/22))**2.4)**.6+lift
    r = 40
    if q < TURN:
        return u, HEAD+q, FACE+t
    if q < TURN+r*pi/2:
        a = (q-TURN)/r
        return u, HEAD+TURN+t*sin(a), FACE+t*cos(a)
    return u, HEAD+TURN+t, FACE-(q-TURN-r*pi/2)


def headrest():
    with on_back():
        draped(PADDING,head_pad,51,lambda u,q: -.12+.3*exp(-((q-120)/50)**2-(u/70)**2))
        solid([(u,HEAD+q) for u,q in inset(PADDING,1.4) if q < TURN-10]+[(148,HEAD+TURN-10),(-148,HEAD+TURN-10)],FACE-18,FACE+2.2,black,2)
        rim_ = PADDING+PADDING[:1]
        tube([head_pad(u,q,.4) for u,q in rim_],2.4,piping_dark,7)
        run = inset(PADDING,9)
        for (a,b),(c,d) in zip(run,run[1:]+run[:1]): # White stitches along its hem.
            if min(b,d) < TURN:
                n = max(1,round(hypot(c-a,d-b)/7))
                for k in range(n):
                    p, q = Vector(head_pad(a+(c-a)*k/n,b+(d-b)*k/n,1.7)), Vector(head_pad(a+(c-a)*(k+.6)/n,b+(d-b)*(k+.6)/n,1.7))
                    seam_dash(p,q,None,Vector((0,0,1)),thread,.8)
    # Box behind it: a long folded sheet with rows of rivets, open in the middle for the parachute's drogue.
    profile = [(HEAD+30,-40),(HEAD+30,FACE),(HEAD+TURN,FACE),(HEAD+TURN,-96),(HEAD+TURN-70,-168),(HEAD+20,-168)]
    carved([(back_at(0,w,h).y,back_at(0,w,h).z) for w,h in profile],-162,162,chipped(.02,5,.7,4),(boxed,boxed_pale,cast_low),(.3,.9),26,boxed,2)
    with laid(back_at(0,HEAD+TURN,-30),(-1,0,0),-OUT): # Its top, which a raised head sees.
        solid(ccw(pill(0,14,86,98,8,4)),-.5,3,black,1); chips(pill(0,14,84,96,7,4),3,20,cast_grey,(.4,1.2),(3,20))
        for s in (-1,1):
            for v in range(-12,62,14):
                rivet(s*56,v,0,2.4,cast_low,1.2,6); rivet(s*150,v,0,2.4,cast_low,1.2,6)
            for u in (76,96,116,136):
                rivet(s*u,60,0,2.4,cast_low,1.2,6)
            hook = ccw(corners([(s*82,-8,3),(s*126,-8,3),(s*124,16,6),(s*108,26,6),(s*112,46,8),(s*96,52,8),(s*86,30,8)],4))
            holed(hook,[[(s*100+5*cos(i*tau/12),42+5*sin(i*tau/12)) for i in range(12)]],card_,4,3.4,cast_grey); chips(hook,4,10,cast_low,(.3,.8),(2,10))
    for s in (-1,1): # Straps from the hooks over the pad.
        with on_back():
            pts = [Vector(head_pad(s*104,q,5)) for q in (120,150,TURN-22,TURN,TURN+22,TURN+44,TURN+66,TURN+110)]
            pts += [Vector((s*104,HEAD+TURN+30,FACE-150)),Vector((s*104,HEAD+TURN+7,FACE-176))]
            web(pts,24,(1,0,0),(0,.5,1),2,5.2,6,seed=s*81)
            web([Vector((s*150,HEAD+118,FACE+30)),Vector((s*138,HEAD+121,FACE+40)),Vector((s*122,HEAD+121,FACE+44)),pts[0]],24,(0,1,0),(0,0,1),2,5.2,6,seed=s*83)
            with local(s*105,HEAD+121,pts[0].z+1):
                solid(ccw(pill(0,0,36,34,5,4)),-6,3.4,black,1.4); chips(inset(ccw(pill(0,0,36,34,5,4)),1.4),3.4,8,cast_low,(.3,.9),(2,10))
                solid(ccw(pill(0,-5,25,5,2,3)),3,3.9,shroud,.1); solid(ccw(pill(0,6,25,5,2,3)),3,3.9,shroud,.1)
        with beside(s*162.6,0,0,s):
            place = back_at(0,HEAD+118,10)
            with kept(), local(s*place.y,place.z,.6,s*LEAN):
                danger_plate()
                for w in (-92,86):
                    for u in range(-90,120,20):
                        rivet(u,w,-.4,2.4,cast_low,1.2,6)
    # Strap that sags below the pad, its two rolled ends.
    with on_back():
        web([(-156,HEAD+8,120),(-120,HEAD-6,138),(-60,HEAD-22,146),(0,HEAD-27,148),(60,HEAD-22,146),(120,HEAD-6,138),(156,HEAD+8,120)],26,(0,1,0),(0,0,1),2.4,5.4,8,seed=91)
        for s in (-1,1):
            rod((s*96,HEAD+6,136),(s*134,HEAD+10,132),14,black,20); rod((s*108,HEAD+7,136),(s*113,HEAD+7.6,135),15,belt_pale,20)
            hung = [(s*44,HEAD-18,150),(s*58,HEAD-54,136),(s*88,HEAD-92,108),(s*112,HEAD-124,86),(s*110,HEAD-150,70),(s*92,HEAD-164,58),(s*84,HEAD-176,30)]
            web(hung,25,[(1,.1,0),(1,.5,0),(.8,.6,.2),(1,.4,.3),(1,0,.3),(1,-.2,.2),(1,0,0)],(0,.2,1),2,5.4,6,seed=s*87,both=True)


def frames():
    """High black plates at both sides of the head, their front edges rubbed, with the folded pitot arms."""
    front = [(500,64),(560,96),(640,146),(720,186),(800,206),(862,216),(900,230)]
    shape = [(470,-30),(470,52)]+front+[(922,226),(926,208),(900,190),(862,170),(840,60),(700,30),(640,-34)]
    flat = rounded([(back_at(0,w,h).y,back_at(0,w,h).z) for w,h in shape],14,4)
    for s in (-1,1):
        carved(flat,s*168.6-2.6,s*168.6+2.6,chipped(.025,s*13,.9,4),(black,black_pale,black_worn),(.42,.84),12,black_pale,1)
        lip = [back_at(s*168.6,w,h+.2) for w,h in front]
        tube(arc(lip,5),2.7,black_pale,8)
        worn([p+OUT*2.4 for p in lip],46,steel,(.3,.85),(3,30)); worn([p+OUT*1.6-Vector((s*2,0,0)) for p in lip],36,cast_grey,(.3,1),(4,34))
        for w,h in ((520,40),(560,60),(600,80),(520,-6),(690,120),(860,196)):
            with laid(back_at(s*165.8,w,h),(0,-s,0),(0,0,1)):
                fast(0,0,3.6,0,black,cast_grey)
        with laid(back_at(s*171.4,640,60),(0,s,0),(0,0,1)):
            solid(ccw(pill(0,0,70,40,6,4)),-1,8,black_pale,2); hexbolt(-22,0,5,8); hexbolt(22,0,5,8)
        # Pitot arm: a head with its knob above, a thin rod, and the block at its foot.
        with on_back(s*190,806,118):
            solid(ccw(pill(0,0,34,46,6,4)),-20,18,black_pale,3); chips(ccw(pill(0,0,28,40,5,4)),18,12,cast_grey,(.4,1.2),(3,14))
            box(0,26,14,40,14,24,black,3); hexbolt(0,4,5.4,18,cast_grey)
        rod(back_at(s*192,786,112),back_at(s*204,600,64),7,black_pale,16,8.4); rod(back_at(s*194,762,106),back_at(s*195,748,102),10,casting,16)
        a = back_at(s*206,806,122); rod(a,a+Vector((s*15,0,0)),15,black,22); rod(a+Vector((s*15,0,0)),a+Vector((s*17,0,0)),6,nickel,14)
        with on_back(s*206,574,58):
            solid(ccw(pill(0,0,34,58,5,4)),-26,16,black,3); chips(ccw(pill(0,0,28,52,4,4)),16,16,cast_grey,(.4,1.2),(3,16)); turned(4,-10,[(6,16),(6,18),(4,18.6)],cast_low,14); cap(4,-10,18,4.4,shroud,10); rivet(-8,18,16,3,safety,1.6,10)


# --- Harness ----------------------------------------------------------------------------------------------------------------------
def shoulder_straps():
    for s in (-1,1):
        def down(w, x, lift=2.4):
            return back_at(s*x,w,spanned(-s*x,w)+lift)
        # Steel ring under the reel, sewn end, black buckle, then the long strap down to the cushion.
        with on_back(s*62,498,66), local(0,0,0,-.25,'X'):
            hoop_solid(ccw(pill(0,0,60,44,16,6)),ccw(pill(0,2,46,28,10,6)),5,nickel,1.8); worn([(-27,-8,2.4),(27,-8,2.4)],8,steel,(.4,1),(3,14))
            solid(ccw(pill(0,26,40,30,4,3)),-3,5,fitting,1.2); solid(ccw(pill(0,28,26,16,2,3)),4.4,5.8,card_,.4); say(0,28,'LOCK',5,6.1,plate)
        web([back_at(s*62,560,30),back_at(s*62,545,54),back_at(s*62,526,68),back_at(s*62,512,68)],38,(1,0,0),OUT,2.6,5.4,6,seed=s*93)
        top_ = [back_at(s*62,480,64),back_at(s*63,470,60),down(446,64,10),down(416,66,8),down(392,68,8)]
        rows = web(top_,42,(1,0,0),OUT,3,5,8,seed=s*95)
        zig = [(.18+.1*k,(-13 if k%2 else 13)) for k in range(7)]
        sew(rows,zig,thread,1.1); sew(rows,[(t+.03,a) for t,a in zig],thread,1.1)
        path = [down(404,67,3),down(340,72),down(262,77),down(180,82),down(110,85),down(56,86,4)]
        x, y = s*84, -36
        path += [Vector((x,-52,rest(x,-44)+24)),Vector((x-s*2,-24,rest(x,-24)+6)),Vector((x-s*8,8,rest(x-s*8,8)+6))]
        rows = web(path,42,(1,0,0),AXIS_UP,2.6,5.4,9,seed=s*97)
        crossed(rows,.60,.68,15,thread); sew(rows,[(.745,-14),(.775,-4),(.745,2),(.775,10),(.745,16)],thread,1)
        near = min(range(len(rows)),key=lambda i: (rows[i][0]-down(388,68)).length)
        c,u,m = rows[near]
        with laid(c+m*7,-u,(rows[near-2][0]-rows[near+2][0])):
            shape = ccw(pill(0,0,58,31,5,4))
            holed(shape,[pill(0,-6.5,44,6,2.6,3)],black_pale,5,9,shroud); chips(shape,5,22,cast_low,(.4,1.2),(3,18))
            rod((-31,7,1),(31,7,1),5.4,black,14); rod((-34,7,1),(34,7,1),2.6,fitting,10); worn([(-26,-15,4.6),(26,-15,4.6)],10,steel,(.4,1),(3,14))
        # Grey claw at the end, which goes into the buckle.
        c,u,m = rows[-1]
        d = Vector((-s*.5,.86,0)).normalized()
        with laid((c.x,c.y+6,c.z+3),d.cross(Vector((0,0,-1))),-d):
            shape = ccw(corners([(-28,20,6),(28,20,6),(30,-6,8),(12,-20,8),(4,-46,8),(26,-58,6),(22,-70,6),(-4,-70,10),(-16,-44,10),(-20,-16,8),(-30,-4,8)],4))
            holed(shape,[pill(0,11,42,6.4,2.5,3)],fitting,2,4); chips(inset(shape,.6),2,30,steel,(.3,1),(3,18)); rivet(4,-58,2,3.4,cast_low,1.4,10)


# --- Bulkhead and deck behind the seat --------------------------------------------------------------------------------------------
def bulkhead_():
    grime = lambda u,w,d: .5*fbm(u,w,.008,3)+.34*fbm(u,w,.035,5)-.35*exp(-max(0,w-DECK+8)/9)-.3*exp(-d/20)
    with ahead(0,BACK,0):
        with kept():
            patched([(-534,FLOOR-4),(534,FLOOR-4),(534,DECK),(-534,DECK)],grime,(dark_low,dark,dark_pale),(-.28,.34),17,flat=True)
        solid(ccw([(-528,DECK-34),(528,DECK-34),(528,DECK-2),(-528,DECK-2)]),-.5,2.4,dark,.8) # Doubled edge under the deck.
        for k in range(58):
            for w in (-10,-27):
                rivet(-513+k*18,DECK+w,2.4,2.4,dark_pale if (k*5+w)%6 else bared,1.2,6)
        for w,deep in ((-520,13),(-690,12)): # Beams across.
            solid(ccw([(-528,w-18),(528,w-18),(528,w+18),(-528,w+18)]),-1,deep,dark,2.6)
            for k in range(38):
                rivet(-520+k*28,w+9,deep,2.8,dark_pale if k%5 else bared,1.4,6); rivet(-506+k*28,w-9,deep,2.8,dark_pale,1.4,6)
            chips(ccw([(-526,w-15.4),(526,w-15.4),(526,w+15.4),(-526,w+15.4)]),deep,70,dark_worn,(.5,1.4),(6,34))
        for x in (-430,-300,-150,0,150,300,430): # Upright ribs.
            for lo,hi in ((-886,-710),(-670,-540),(-500,-371)):
                solid(ccw([(x-17,lo),(x+17,lo),(x+17,hi),(x-17,hi)]),-.5,2.4,dark_low,.8); solid(ccw([(x-6,lo),(x+6,lo),(x+6,hi),(x-6,hi)]),2,12,dark,2)
                worn([(x-5,lo+6,11.6),(x-5,hi-6,11.6)],5,dark_worn,(.5,1.1),(5,26))
                for k in range(int((hi-lo)/20)):
                    for u in (-12,12):
                        rivet(x+u,lo+10+k*20,2.4,2.4,dark_pale if (k*3+u)%7 else bared,1.2,6)
        for s in (-1,1): # What the pilot sees over the consoles beside the seat.
            with local(-s*366,-438,0):
                shape = ccw(pill(0,0,86,96,5,4))
                solid(shape,2,30,boxed,3); chips(inset(shape,3),30,24,cast_low,(.4,1.2),(3,20))
                for u in (-35,35):
                    for v in (-40,40):
                        fast(u,v,3,30,boxed,cast_grey)
                solid(ccw(pill(0,24,58,26,2,2)),29.6,31,card_ if s > 0 else tag_red,.2)
                say(0,24,'SEAT SUPPLY\nOXYGEN  AIR' if s > 0 else 'DANGER\nCANOPY JETTISON',5 if s > 0 else 4.4,31.3,plate if s > 0 else ink)
                for u,r in ((-24,10),(4,8),(27,8)):
                    turned(u,-20,[(r+3,30),(r+3,33),(r,34),(r,46),(r-2,48)],cast_grey,20); cap(u,-20,48,r-2,rubber,14)
            for k,(u,r,coat) in enumerate(((-24,6.4,cable),(4,5,cable_grey),(27,5,cable_olive))): # Leads that leave its plugs.
                x = -s*366+u
                tube(arc([(x,-458,46),(x+2,-462,66),(x+s*6,-484,74),(x+s*(10-k*3),-540,50-k*5),(x+s*12,-610,34-k*4),(x+s*14,-720,26),(x+s*14,-896,22)],6),r,coat,9)
            with local(-s*362,-604,0):
                solid(ccw(pill(0,0,96,13,3,2)),40,43,cast_low,.8)
                for u in (-42,42):
                    hexbolt(u,0,3.2,43); box(u,0,41,9,9,40,cast_low)
            # Bottle in clips beside it.
            with local(-s*276,0,34), local(0,0,0,-tau/4,'X'):
                r = 24
                turned(0,0,[(r*.3,-660),(r*.8,-656),(r,-640),(r,-470),(r*.86,-456),(r*.5,-446),(r*.42,-436)],bottle if s > 0 else cast_low,28)
                for z in (-610,-500):
                    turned(0,0,[(r+.3,z-8),(r+2.2,z-7),(r+2.2,z+7),(r+.3,z+8)],black_pale,28)
                turned(0,0,[(10,-438),(13,-436),(13,-424),(9,-422),(5,-416)],brass,6); cap(0,0,-416,5,brass,12)
            with local(-s*276,-556,58.6):
                solid(ccw(pill(0,0,24,66,1,2)),-1.6,.2,card_,.1)
                with local(0,0,.2,tau/4):
                    say(0,4,'OXYGEN' if s > 0 else 'NITROGEN',6,.3,plate); say(0,-6,'200 BAR',4,.3,plate)
            tube(arc([(-s*276,-418,34),(-s*276,-404,36),(-s*292,-388,34),(-s*312,-392,26),(-s*318,-420,20),(-s*318,-560,18),(-s*318,-896,18)],6),3.6,steel,9)
    with kept():
        plank([(-534,BACK-8,FLOOR-4),(-534,BACK-8,DECK-3),(534,BACK-8,DECK-3),(534,BACK-8,FLOOR-4)],dark_low)


END, TOP = -1000, -170 # Rear edge of the deck, and the top of the wall that closes it.


def deck():
    grime = lambda seed: lambda x,y,d: .5*fbm(x,y,.007,seed)+.34*fbm(x,y,.03,seed+3)+.5*exp(-((abs(x)-420)/70)**2-((y+700)/120)**2)*(.4+fbm(x,y,.05,seed+6))
    with kept():
        patched([(-532,BACK+3),(532,BACK+3),(532,END),(-532,END)],grime(6),(dark_low,dark,dark_pale,dark_worn),(-.24,.36,.86),15,lambda x,y: (x,y,DECK),flat=True)
        plank([(-534,END,DECK-6),(534,END,DECK-6),(534,BACK+3,DECK-6),(-534,BACK+3,DECK-6)][::-1],dark_low)
        band([[(-532,BACK+3,DECK),(532,BACK+3,DECK)],[(-532,BACK+3,DECK-6),(532,BACK+3,DECK-6)]],dark,open_=True)
    tube([(-528,BACK+2,DECK-1.6),(528,BACK+2,DECK-1.6)],3,dark_pale,8)
    for s in (-1,1):
        worn([(s*180,BACK+3,DECK+1),(s*330,BACK+3,DECK+1),(s*526,BACK+3,DECK+1)],90,bared,(.5,1.9),(4,50))
        # Pale side sheet with a rounded inner corner, screwed down.
        shape = ccw(corners([(s*412,-492,8),(s*465,-492,4),(s*465,-985,4),(s*346,-985,8),(s*346,-880,30),(s*396,-800,30),(s*396,-560,20)],6))
        with local(0,0,DECK):
            solid(shape,-.5,2.2,dark,.8)
        patched(inset(shape,.8),grime(9+s),(dark_low,dark,dark_pale,dark_worn),(-.36,.2,.8),11,lambda x,y: (x,y,DECK+2.6),flat=True)
        with local(0,0,DECK+2.6):
            chips(inset(shape,1.6),0,60,bared,(.5,1.7),(4,40))
            bolts([(s*406,-520-k*46) for k in range(6)]+[(s*455,-505-k*48) for k in range(10)]+[(s*357,-900-k*36) for k in range(3)],3.6,1.8)
        # Low wall along the side, with holes and a rolled edge.
        with laid((s*530,-740,0),(0,-s,0),(0,0,1)):
            with kept():
                solid(ccw([(-262,DECK-4),(262,DECK-4),(262,-300),(-262,-300)]),-3,0,dark,.8)
            for k in range(20):
                rivet(-250+k*26,-308,0,2.4,dark_pale if k%4 else bared,1.2,6)
        tube([(s*529,BACK,-300),(s*529,END,-300)],2.6,dark_pale,8); worn([(s*527,-490,-298.6),(s*527,END+8,-298.6)],30,bared,(.4,1.5),(5,40))
        # Tie-down ring and latch of the hatch.
        with local(s*446,-640,DECK+2.6):
            solid(ccw(pill(0,0,34,64,8,4)),-.4,5,black,1.6); tube(bent([(-9,20,4),(-9,20,20),(-9,-20,20),(-9,-20,4)],9,4),4.4,black_pale,10); hexbolt(8,22,4,5); hexbolt(8,-22,4,5)
            solid(ccw(pill(0,-48,34,17,1.4,2)),0,1,card_,.2); say(0,-48,'HATCH',4.6,1.3,plate)
        for k,y in enumerate((-712,-826,-940)):
            with local(s*430,y,DECK+2.6):
                turned(0,0,[(11,0),(10.6,2),(7.6,2.6)],dark_pale,20); fast(0,0,6.4,1,casting,cast_grey)
    end_wall()


def end_wall():
    """Wall behind the deck: it slopes back, with ribs and round holes in its lower half."""
    back_, up_ = Vector((0,-64,TOP-DECK)), Vector((0,-64,TOP-DECK)).normalized()
    with laid((0,END,DECK),(-1,0,0),up_):
        tall = back_.length
        with kept():
            patched([(-534,-3),(534,-3),(534,tall),(-534,tall)],lambda u,v,d: .5*fbm(u,v,.009,14)+.3*fbm(u,v,.04,15)-.3*exp(-v/18),(dark_low,dark,dark_pale),(-.26,.4),18,flat=True)
        for u in range(-480,481,120):
            solid(ccw([(u-18,4),(u+18,4),(u+18,tall-6),(u-18,tall-6)]),-.5,2.4,dark_low,.8); solid(ccw([(u-6,4),(u+6,4),(u+6,tall-6),(u-6,tall-6)]),2,16,dark,2.4)
            worn([(u-5,8,15.6),(u-5,tall-10,15.6)],7,dark_worn,(.5,1.4),(5,30))
            for k in range(8):
                for e in (-12.6,12.6):
                    rivet(u+e,14+k*20,2.4,2.5,dark_pale if (k+u)%5 else bared,1.3,6)
        for u in range(-420,421,120):
            turned(u,62,[(29,0),(28,3.4),(25,3.8),(22,.6)],dark_pale,28); cap(u,62,.5,22.4,shroud,24)
            turned(u,132,[(17,0),(16,3),(14,3.2),(12,.6)],dark_pale,22); cap(u,132,.5,12.4,shroud,18)
        solid(ccw([(-532,tall-26),(532,tall-26),(532,tall),(-532,tall)]),-.5,4,dark,1.4)
        for k in range(44):
            rivet(-516+k*24,tall-13,4,2.6,dark_pale if k%6 else bared,1.3,6)
        worn([(-530,tall,3),(0,tall,3),(530,tall,3)],70,bared,(.5,1.6),(5,46))


def unit(x, y, w, d, h, title, seed, turn=0):
    """Black box of the avionics on its tray, with feet, plugs and a round window in its front."""
    with local(x,y,DECK,turn):
        body = ccw(pill(0,0,w,d,5,3))
        tray = ccw(corners([(-w/2-24,-d/2+8,5),(w/2+24,-d/2+8,5),(w/2+24,d/2-8,5),(-w/2-24,d/2-8,5)],3))
        solid(tray,4,9,black_pale,1); chips(inset(tray,1),9,34,cast_grey,(.4,1.4),(4,30))
        loft([[(a,b,z) for a,b in pts] for pts,z in ((body,8),(body,h-12))],boxed,False)
        lid = inset(body,-2)
        loft([[(a,b,z) for a,b in pts] for pts,z in ((lid,h-22),(lid,h-3))],boxed,False)
        patched(inset(lid,2.4),lambda a,b,q: .45*fbm(a,b,.016,seed)+.3*fbm(a,b,.07,seed+3)+.5*exp(-q/3)*(.4+noise.noise(Vector((a*.06,b*.06,seed)))),(boxed,boxed_pale,cast_low),(.3,.9),9,lambda a,b: (a,b,h),flat=True)
        band([[(*p,h-3) for p in lid],[(*p,h) for p in inset(lid,2.4)]],boxed_pale)
        chips(inset(lid,2.4),h,46,cast_grey,(.4,1.5),(3,26))
        for a in (-1,1):
            for b in (-1,1):
                with local(a*(w/2+12),b*(d/2-24),9): # Knurled feet.
                    box(0,0,2,26,26,3,black,2); turned(0,0,[(10,2),(10,11),(8.6,12.6)],cast_grey,22); cap(0,0,12.6,8.6,cast_grey,18); fast(0,0,3,12.6,cast_grey,cast_low)
                fast(a*(w/2-9),b*(d/2-9),3,h,boxed,cast_grey)
        with ahead(0,d/2,h/2-6):
            solid(ccw(pill(0,h*.2,w*.5,24,2,2)),-.6,1,card_,.2)
            say(0,h*.2+5,title,5.4,1.3,plate); say(0,h*.2-5,'S/N %04d' % (212+int(abs(x))*7%900),3.8,1.3,plate)
            turned(-w*.33,-6,[(19,0),(19,5),(13,7),(11,3)],cast_grey,28); cap(-w*.33,-6,3,11.4,shroud,20)
            for u in (w*.08,w*.3):
                turned(u,-h*.24,[(15,0),(15,4),(11,5),(11,15),(9,17)],cast_grey,22); cap(u,-h*.24,17,9,rubber,16)
            solid(ccw(pill(w*.4,h*.18,9,26,2,2)),0,9,black_pale,1.4)


def deck_boxes():
    unit(316,-790,176,190,124,'MISSION COMPUTER',4,.05)
    unit(-330,-742,136,170,92,'SEAT SEQUENCER',7,-.07)
    unit(24,-820,220,170,110,'RADIO RELAY',9)
    # Steel cylinder with its red clip on the left unit's tray, and a dark bottle across the deck.
    a, b = Vector((-452,-868,DECK+44)), Vector((-268,-896,DECK+44))
    rod(a,b,26,cast_low,28); d = (b-a).normalized(); rod(a-d*12,a,15,casting,20); rod(b,b+d*16,12,brass,18)
    for k in (.2,.8):
        p = a.lerp(b,k); rod(p-d*7,p+d*7,28.4,black_pale,28); box(p.x,p.y,DECK+20,22,62,20,black,3)
    with local(-410,-662,DECK):
        solid(ccw(pill(0,0,34,46,4,3)),2,22,casting,2); box(0,10,34,20,8,14,tag_red,1.4); tube(bent([(-9,10,30),(-9,10,48),(9,10,48),(9,10,30)],6,4),2.6,tag_red,8); hexbolt(0,-12,4,22)
    # Braided cables with their backshells: from the right box in a wide curve, from the left one toward the seat.
    def plug(p, d, r):
        p, d = Vector(p), Vector(d).normalized()
        collar(p,p+d,((0,12,r+6,cast_grey),(12,16,r+7.4,cable_grey),(16,28,r+4,bottle),(28,34,r+5,cable_grey)))
    runs = [
        (11,cable,[(400,-836,DECK+82),(436,-842,DECK+80),(468,-810,DECK+60),(474,-740,DECK+30),(462,-660,DECK+16),(420,-600,DECK+13),(330,-560,DECK+13),(262,-520,DECK+13)]),
        (9,cable,[(402,-772,DECK+66),(438,-766,DECK+60),(452,-716,DECK+34),(436,-650,DECK+13),(384,-618,DECK+11),(300,-590,DECK+11),(228,-560,DECK+11),(200,-500,DECK+11)]),
        (6,cable_olive,[(330,-690,DECK+40),(334,-664,DECK+30),(350,-630,DECK+8),(412,-576,DECK+8),(430,-520,DECK+8),(434,-486,DECK+7),(436,-470,DECK-8),(436,-466,DECK-60),(436,-462,DECK-200)]),
        (10,cable,[(-404,-790,DECK+50),(-436,-792,DECK+44),(-456,-748,DECK+20),(-448,-690,DECK+13),(-400,-618,DECK+13),(-320,-590,DECK+13),(-240,-560,DECK+13),(-206,-500,DECK+13)]),
        (7,hose_green,[(-300,-650,DECK+34),(-302,-626,DECK+28),(-322,-590,DECK+9),(-396,-566,DECK+9),(-440,-600,DECK+11),(-462,-700,DECK+9),(-466,-850,DECK+9),(-440,-990,DECK+9)]),
        (5,rubber,[(-340,-650,DECK+30),(-342,-630,DECK+22),(-362,-590,DECK+7),(-404,-530,DECK+7),(-416,-488,DECK+7),(-418,-468,DECK-10),(-418,-464,DECK-70),(-418,-460,DECK-210)])]
    for r,coat,pts in runs:
        run = arc(pts,8); tube(run,r,coat,12)
        for a,b in zip(run[2::7],run[3::7]): # Ties and sleeves.
            rod(a,a+(b-a).normalized()*5,r+1.1,black_pale if coat is not hose_green else cast_low,14)
    plug((404,-836,DECK+82),(1,-.1,0),11); plug((404,-772,DECK+66),(1,.1,0),9); plug((-398,-790,DECK+50),(-1,0,0),10)
    for x,y,t in ((420,-600,.3),(384,-618,.4),(-400,-618,-.3)): # Clamps on the deck.
        with local(x,y,DECK,t):
            solid(ccw(pill(0,0,16,54,4,3)),24,27,cast_low,.8)
            for v in (-22,22):
                box(0,v,25,14,8,25,cast_low); hexbolt(0,v,3,27)
    # Boxes on the bare deck near the shoulders, small.
    for s in (-1,1):
        with local(s*300,-520,DECK):
            solid(ccw(pill(0,0,70,44,4,3)),1,26,casting,2.4); chips(ccw(pill(0,0,65,39,3,3)),26,18,cast_grey,(.4,1.3),(3,20))
            for u in (-28,28):
                fast(u,14,2.8,26,casting,cast_grey); fast(u,-14,2.8,26,casting,cast_grey)
            solid(ccw(pill(0,0,40,18,1.4,2)),25.6,27,card_,.2); say(0,.4,'BONDING' if s > 0 else 'STATIC LINE',4.6,27.3,plate)


for draw in (floor_,wells,pedals,cushion_,pads,pan,loop,buckle_,lap_belts,arms,left_panel,right_panel,back,shoulders,tubes,headrest,frames,shoulder_straps,bulkhead_,deck,deck_boxes):
    first = len(faces)
    draw()
    parts.append((draw.__name__,first,len(faces)))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
for axis,far in zip('XYZ',range(3)):
    print('# %s: %.0f to %.0f' % (axis,min(v[far] for v in vertices),max(v[far] for v in vertices)))
build('Rafale seat', str(Path(__file__).with_suffix('.glb')), 'Rafale', lit=True)

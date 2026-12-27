"""YF-23 ejection seat and what is around it: the ACES II with its side firing handles, cushions, harness
and head box, the floor, the wells of the feet with their sloping plates and pedals, and the wall behind.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places were measured in two
photographs of the first prototype whose cameras are known; what they hide follows other ACES II seats.
"""
from contextlib import contextmanager
from math import asin, cos, exp, hypot, pi, radians, sin, tau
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

for coat,rgb in [(shell,'94a0ab'),(rail,'3a3f45'),(rim,'6a7076'),(plate,'30353b'),(rubber,'232527'),(nickel,'bdbdb8'),(ink,'e6e5da'),(red,'b03a24'),(safety,'d2a02a')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'b4b5b1', .5, .38)
shroud = paint('Shroud', '141618', .02, .95, .02)
# Blue-grey enamel of the wells, from the soiled corners to where boots rub it.
well_low = paint('Inner wall', '4b555e', .1, .7)
well = paint('Inner wall', '56616a', .1, .62)
well_pale = paint('Inner wall', '5f6b75', .1, .58)
well_rub = paint('Scuffs', '84909a', .15, .5)
bared = paint('Scuffs', 'a3a8a9', .45, .42)
soil = paint('Scuffs', '4c5358', .04, .9)
scuff = paint('Scuffs', '444b52', .03, .85)
# Pale enamel of the pan and the pedals.
strip = paint('Unit frame', '748089', .12, .5)
strip_low = paint('Unit frame', '68737d', .12, .6)
strip_pale = paint('Unit frame', '808b95', .12, .5)
# Dark walls behind the seat.
dark = paint('Side panels', '3f4851', .1, .62)
dark_low = paint('Side panels', '363e46', .1, .7)
dark_pale = paint('Side panels', '4a545e', .1, .58)
dark_worn = paint('Side panels', '6a757f', .15, .55)
# Seat: black sheet metal and castings.
black = paint('Powder coat', '232527', .05, .5)
black_pale = paint('Powder coat', '2f3235', .06, .45)
black_worn = paint('Powder coat', '4b4f52', .2, .45)
bakelite = paint('Bakelite', '1d1e20', .05, .35)
casting = paint('Seat castings', '3f444a', .3, .55)
cast_low = paint('Seat castings', '5c6268', .3, .5)
cast_grey = paint('Phosphate', '858b8f', .3, .5)
fitting = paint('Brushed steel', '9a9d9c', .5, .4)
brass = paint('Brass', '94753f', .6, .35)
gun = paint('Gunmetal', '4a4d50', .5, .4)
# Yellow of the handles.
yellow_low = paint('Rescue', 'c99828', .05, .6)
yellow_pale = paint('Rescue', 'd7a732', .05, .5)
orange = paint('Orange band', 'bd7c3c', .05, .6)
# Cloth.
sage = paint('Satin nylon', '98958a', .0, .85)
sage_low = paint('Satin nylon', '949186', .0, .88)
sage_pale = paint('Satin nylon', '9c998e', .0, .85)
sage_soil = paint('Satin nylon', '959083', .0, .9)
sage_tan = paint('Satin nylon', '918b7e', .0, .92)
seam_cloth = paint('Cushion seam', '807d73', .0, .9)
side_cloth = paint('Seat cover', '565c5c', .0, .88)
side_cloth_low = paint('Seat cover', '525858', .0, .9)
piping = paint('Cover seams', '43494a', .0, .9)
belt = paint('Blue webbing', '5a6d80', .0, .85)
belt_pale = paint('Blue webbing', '5d7083', .0, .85)
belt_dark = paint('Blue webbing', '576a7d', .0, .88)
belt_thread = paint('Trim', '8b9aa8', .0, .9)
thread = paint('Trim', '7f8273', .0, .9)
cable = paint('Braided sleeve', '33383d', .0, .8)
cable_grey = paint('Braided sleeve', '6a7176', .0, .8)
cable_olive = paint('Braided sleeve', '565b45', .0, .85)
head = paint('Head pads', '33363a', .02, .6)
head_pale = paint('Head pads', '36393d', .02, .6)
head_low = paint('Head pads', '303337', .02, .65)
card_ = paint('Channel card', 'b9bcb8', .0, .7)
bottle = paint('Olive drab', '55624a', .1, .5)
tag_red = paint('Vermilion', 'a1402f', .05, .6)

FLOOR, FRONT, BACK = -1100, 1120, -600
SLOPE = .55 # Of the plates under the feet, as the photographs show them.
dice = Random(23)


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
    pts = [(*a,*b) for a,b in zip(outline,outline[1:]+outline[:1])]
    def off(x, y):
        near, hit = 1e12, False
        for ax,ay,bx,by in pts:
            dx, dy = bx-ax, by-ay
            if (ay > y) != (by > y) and x < ax+(y-ay)/dy*dx:
                hit = not hit
            t = ((x-ax)*dx+(y-ay)*dy)/max(1e-9,dx*dx+dy*dy)
            t = 0 if t < 0 else 1 if t > 1 else t
            ex, ey = x-ax-dx*t, y-ay-dy*t
            near = min(near,ex*ex+ey*ey)
        return near**.5 if hit else -1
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


class Bow:
    """Rounded bar along a closed or open path in the plane of the frame. A place on it is given by its
    share of the length and by the angle around the bar: 0 is the outer side, a quarter turn the face."""
    def __init__(self, path, reach, thick, closed=True, step=6, power=.55):
        pts = [Vector((*p,0)) for p in path]
        run = arc(pts[-2:]+pts+pts[:2],8)[16:(2+len(pts))*8] if closed else arc(pts,8)
        marks = [0]
        for a,b in zip(run,run[1:]+(run[:1] if closed else [])):
            marks.append(marks[-1]+(b-a).length)
        n = round(marks[-1]/step)
        self.long, self.closed, self.power, self.reach, self.thick, self.line = marks[-1], closed, power, reach, thick, []
        k = 0
        for i in range(n+(0 if closed else 1)):
            s = marks[-1]*i/n
            while k < len(marks)-2 and marks[k+1] <= s:
                k += 1
            self.line.append(run[k%len(run)].lerp(run[(k+1)%len(run)],(s-marks[k])/max(1e-6,marks[k+1]-marks[k])))

    def at(self, t, a, lift=0):
        n = len(self.line)
        i = t*n if self.closed else min(n-1.001,t*(n-1))
        k = int(i//1); f = i-k
        pick = (lambda j: self.line[j%n]) if self.closed else (lambda j: self.line[max(0,min(n-1,j))])
        p = pick(k).lerp(pick(k+1),f)
        d = (pick(k+1)-pick(k)).lerp(pick(k+2)-pick(k-1),.5).normalized()
        out = Vector((d.y,-d.x,0))
        reach = self.reach(t) if callable(self.reach) else self.reach
        thick = self.thick(t) if callable(self.thick) else self.thick
        c, s = cos(a), sin(a)
        u, v = abs(c)**self.power*(1 if c > 0 else -1), abs(s)**self.power*(1 if s > 0 else -1)
        m = (out*c*abs(c)**.3+Vector((0,0,1))*s*abs(s)**.3).normalized()
        return p+out*(reach/2*u)+Vector((0,0,thick/2*v))+m*lift

    def draw(self, tone, sides=16):
        n, first = len(self.line), len(vertices)
        for i in range(n):
            vertices.extend(frame_() @ self.at(i/n if self.closed else i/(n-1),k*tau/sides) for k in range(sides))
        for i in range(n if self.closed else n-1):
            j = (i+1)%n
            for k in range(sides):
                m = (k+1)%sides
                face((first+i*sides+k,first+j*sides+k,first+j*sides+m,first+i*sides+m),tone((i+.5)/n,(k+.5)*tau/sides),True)
        if not self.closed:
            face(range(first,first+sides),tone(0,0)); face(range(first+n*sides-1,first+(n-1)*sides-1,-1),tone(1,0))

    def bar(self, t, a0, a1, wide, slant, coat, lift=.4, steps=9):
        """Stripe across the bar from one angle to another, its slant even over the rounded edges."""
        turns = [a0+(a1-a0)*i/48 for i in range(49)]
        spots, marks = [self.at(t,a) for a in turns], [0]
        for a,b in zip(spots,spots[1:]):
            marks.append(marks[-1]+(b-a).length)
        way = [m/max(1e-6,marks[-1]) for m in marks]
        # Corners where the path turns: half of them by length, half by angle.
        picks = sorted({min(range(49),key=lambda j: abs(way[j]-i/steps)) for i in range(steps+1)}|{round(48*i/steps) for i in range(steps+1)})
        steps, first = len(picks)-1, len(vertices)
        for j in picks:
            f = way[j]
            for e in (-1,1):
                vertices.append(frame_() @ self.at(t+(slant*(f-.5)+e*wide/2)/self.long,turns[j],lift))
        for i in range(steps):
            q = first+i*2
            ids = (q,q+1,q+3,q+2)
            face(ids if (a1 > a0) else ids[::-1],coat,True)


# Panel, pedestal, consoles and walls of the other scripts, drawn about 20 mm behind their faces: they
# hide what lies beyond.
SCREENS = [(-345,765,-585),(345,765,-585),(345,700,-300),(-345,700,-300)]
SCREENS += [(-97,716,-480),(97,716,-480),(97,570,-1090),(-97,570,-1090)]
for x in (-97,97):
    SCREENS += [(x,716,-480),(x,1110,-480),(x,1110,-1090),(x,570,-1090)]
for x in (-1,1):
    SCREENS += [(x*350,-595,-875),(x*640,-595,-875),(x*640,430,-875),(x*350,430,-875)]
    SCREENS += [(x*350,-595,-875),(x*350,540,-875),(x*350,540,-1095),(x*350,-595,-1095)]
    SCREENS += [(x*345,585,-815),(x*615,487,-790),(x*600,560,-500),(x*345,660,-500)]
    SCREENS += [(x*590,335,-640),(x*590,-595,-640),(x*680,-595,-875),(x*680,335,-875)]


def drop_unseen(reach=(130,160,120), keep=3000):
    """Leave out small faces that no place of the head can see, but nothing drawn under kept()."""
    eyes = [Vector((x,y,z)) for x in (-reach[0],0,reach[0]) for y in (-reach[1],0,reach[1]) for z in (-reach[2],0,reach[2])]
    eyes += [Vector((x,y,z)) for x in (-18,18) for y in (-18,18) for z in (-18,18)] # As far as the head sways in the game.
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
        if facing and area > keep*2 or facing and max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36:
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


always, parts = [], [] # Faces that stay although the pilot cannot see them, and those of each part: (first, end).


@contextmanager
def kept():
    first = len(faces)
    yield
    always.append((first,len(faces)))


# --- Floor and the sloping plates under the feet -------------------------------------------------------------------
def ramp(y):
    """Height of the floor: level under the seat, then up toward the pedals."""
    return FLOOR+(0 if y < 470 else SLOPE*(y-470)**2/80 if y < 510 else SLOPE*(y-490))


TILT = Vector((0,1,SLOPE)).normalized()
RISE = Vector((0,-SLOPE,1)).normalized()


def on_ramp(x, y, h=0):
    """Frame on the slope: x to the right, y up along it."""
    return laid(Vector((x,y,ramp(y)))+RISE*h,(1,0,0),TILT)


def side_x(y):
    """Half the width between the walls of the wells."""
    return 330-(y-560)*.074


def scrape(x, y, turn, long, wide, coat, bend=0):
    """Mark of a shoe on the slope, pointed at both ends."""
    n = max(2,round(long/9))
    left, right = [], []
    for i in range(n+1):
        t = i/n
        a = turn+bend*(t-.5)
        c = Vector((x+cos(turn)*long*(t-.5)-sin(turn)*bend*long*(t-.5)**2,y+sin(turn)*long*(t-.5)+cos(turn)*bend*long*(t-.5)**2))
        w = wide/2*(max(0,1-abs(2*t-1)**2.4))**.5+.05
        for run,e in ((left,1),(right,-1)):
            q = Vector((c.x-sin(a)*w*e,c.y+cos(a)*w*e))
            run.append(Vector((q.x,q.y,ramp(q.y)))+RISE*(.35+.25*dice.random()))
    first = len(vertices)
    for p,q in zip(right,left):
        vertices.extend((frame_() @ p,frame_() @ q))
    for i in range(n):
        q = first+i*2
        face((q,q+2,q+3,q+1),coat)


def floor_():
    with kept():
        plank([(-345,BACK-6,FLOOR-1.5),(345,BACK-6,FLOOR-1.5),(345,FRONT+4,FLOOR-1.5),(-345,FRONT+4,FLOOR-1.5)],well_low)
    dirty = lambda seed: lambda x,y,d: .42*fbm(x,y,.012,seed)+.3*fbm(x,y,.05,seed+4)
    # Behind the seat and along its sides.
    patched([(-340,BACK+2),(340,BACK+2),(340,-130),(-340,-130)],dirty(3),(soil,well_low,well),(-.62,.1),17,lambda x,y: (x,y,FLOOR))
    for s in (-1,1):
        patched([(s*292,-130),(s*340,-130),(s*340,436),(s*292,436)],dirty(8+s),(soil,well_low,well),(-.7,.1),19,lambda x,y: (x,y,FLOOR))
        for y in range(-560,430,90):
            with local(s*326,y,FLOOR):
                fast(0,0,3.2,0,well_low,cast_low)
    for y in (-520,-420,-320,-220): # Beams across the floor behind the seat.
        solid(ccw(pill(0,y,650,26,3,2)),FLOOR-1,FLOOR+12,well_low,2)
        for x in range(-300,301,50):
            rivet(x,y,FLOOR+12,3,well,1.4)
    # One bent sheet for each foot, up to the pedals.
    for s in (-1,1):
        outline = [(s*72,436),(s*340,436),(s*340,556),(s*(side_x(FRONT)+8),FRONT+2),(s*72,FRONT+2)]
        def used(x, y, d, s=s):
            heel = .8*exp(-((abs(x)-196)/44)**2-((y-650)/66)**2)+.5*exp(-((abs(x)-190)/50)**2-((y-850)/60)**2)
            return .26*fbm(x,y,.010,s*5)+.36*fbm(x*1.5,y*.55,.055,s*7)+heel*(.5+.8*noise.noise(Vector((x*.09,y*.035,s))))-.3*smooth(560,455,y)
        patched(outline,used,(well_low,well,well_pale,well_rub),(-.34,.3,.86),8.4,lambda x,y: (x,y,ramp(y)))
        # Doubled edge along the wall, with its two rows of small rivets.
        def t(y): return (y-734)*(1+SLOPE**2)**.5
        with on_ramp(0,734):
            edge = [(s*(side_x(y)-q),t(y)) for y,q in ((516,1),(FRONT-4,1),(FRONT-4,25),(516,25))]
            solid(ccw(edge),-.5,1.3,well,.5)
            for i in range(66):
                y = 522+i*8.9
                rivet(s*(side_x(y)-(8 if i%2 else 17)),t(y),1.3,1.9,well_pale if (i*7)%5 else well_rub,.8,5)
            chips(edge,1.3,12,bared,(.3,.8),(4,26))
            for x,y in ((112,540),(190,540),(276,540),(112,1010),(200,1010),(276,1010)): # Screws, painted over.
                with local(s*x,t(y),0):
                    fast(0,0,3.6,0,well,well_rub)
        # What the soles left: a few black streaks of rubber, scratches in the paint.
        for _ in range(17):
            x, y = s*dice.gauss(192,38), dice.gauss(700,90)
            if 116 < abs(x) < 282 and 530 < y < 1000:
                scrape(x,y,dice.gauss(1.57,.2),dice.uniform(12,54),dice.uniform(1.4,5.5),scuff if dice.random() < .1 else well_low,dice.uniform(-.2,.2))
        for _ in range(46):
            x, y = s*dice.gauss(196,46), dice.gauss(720,120)
            if 112 < abs(x) < 284 and 525 < y < 1030:
                scrape(x,y,dice.gauss(1.5,.34),dice.uniform(6,40),dice.uniform(.3,.9),dice.choice((well_rub,well_rub,well_pale,bared)),dice.uniform(-.2,.2))
        for _ in range(26): # Grit in the corner behind the slope.
            x, y = s*dice.uniform(110,326), 486+abs(dice.gauss(0,15))
            with laid((x,y,ramp(y)+.5),(1,0,0),TILT if y > 510 else (0,1,0)):
                cap(0,0,0,.6+1.8*dice.random()**2,dice.choice((soil,scuff,well_rub)),5)
    for y0,y1 in ((436,470),(470,490),(490,510),(510,FRONT+2)): # Under the block of the stick.
        plank([(-72,y0,ramp(y0)),(72,y0,ramp(y0)),(72,y1,ramp(y1)),(-72,y1,ramp(y1))],well_low)
        with kept(): # A whole sheet below the worn ones, for slits that `drop_unseen` may leave.
            plank([(-344,y0,ramp(y0)-2),(344,y0,ramp(y0)-2),(344,y1,ramp(y1)-2),(-344,y1,ramp(y1)-2)],well_low)


# --- Walls of the wells, and what closes them behind the panel ---------------------------------------------------------
def aft_edge(z):
    """Where the wall of a well ends behind the column of the panel, which leans."""
    return max(566,765+z*.238)


def ceiling(y):
    """The panel's script closes the wells from above; the walls reach a little into that sheet."""
    return -560 if y < 740 else -563+(y-725)*.0434


def vents(z):
    """Lower face of the panel with the vents, which leans toward the pilot."""
    return 715-(z+550)*.4875


def wells():
    top, high = -560, -456 # Between the column and the vents the wall goes on up.
    for s in (-1,1):
        way = Vector((-s*.074,1,0)).normalized()
        g = lambda y: -s*(y-560)*1.0027
        with laid((s*330,560,0),way*-s,(0,0,1)):
            wear = lambda u,w,d: .36*fbm(u,w,.011,s*4)+.26*fbm(u,w,.05,s*6)+.3*exp(-((w+905)/70)**2-((abs(u)-120)/90)**2)
            outline = [(g(566),ramp(566)-14),(g(566),-834),(g(aft_edge(high)),high),(g(vents(high)+3),high),(g(vents(top)+3),top),(g(740),top),(g(FRONT+2),ceiling(FRONT)),(g(FRONT+2),ramp(FRONT)-14)]
            with kept():
                patched(outline,wear,(well_low,well,well_pale),(-.3,.4),15,flat=True)
            low = lambda y: ramp(y)+15
            # Panel with its hinge on the edge toward the pilot, or a riveted skin on the left.
            skin = [(728,low(728)),(728,-572),(1096,-566),(1096,low(1096))]
            shape = ccw([(g(y),w) for y,w in skin])
            solid(shape,-.5,2.4,well,.8)
            chips(inset(shape,.8),2.4,26,well_rub,(.4,1),(4,30)); chips(inset(shape,.8),2.4,9,bared,(.3,.6),(3,14))
            rows = [((728,-760),(1096,-668)),((728,-908),(1096,-790)),((728,-650),(1096,-592))]
            for k,((y0,w0),(y1,w1)) in enumerate(rows):
                n = 25
                for i in range(n):
                    y = y0+14+(y1-y0-28)*i/(n-1); w = w0+(w1-w0)*(y-y0)/(y1-y0)
                    for e in (-8,8):
                        if w+e > low(y)+6:
                            rivet(g(y),w+e,2.4,2.5,well_pale if (i*3+k+e)%4 else well_rub,1.1,6)
            for i in range(24): # Along the edges of the skin.
                y = 740+i*15
                rivet(g(y),low(y)+9,2.4,2,well_pale,.9,5); rivet(g(y),-580,2.4,2,well_pale,.9,5)
            if s > 0:
                z0 = low(716)-2
                k = int((-568-z0)/24)
                for i in range(k):
                    a, b = z0+i*(-568-z0)/k, z0+(i+1)*(-568-z0)/k
                    rod((g(721),a+.5,2.6),(g(721),b-.5,2.6),3.6,well if i%2 else well_pale,10)
                solid(ccw([(g(y),w) for y,w in ((698,low(698)),(698,-568),(717,-568),(717,low(717)))]),-.5,1.5,well,.5)
                for i in range(11):
                    rivet(g(706),-586-i*32,1.5,2.4,well_pale,1,6)
                for y,w in ((759,-684),(742,-838),(1080,-610),(1080,-700)): # Quarter-turn fasteners.
                    with local(g(y),w,2.4):
                        turned(0,0,[(9.4,-.2),(9.2,.9),(6.6,1.3)],well_pale,18); fast(0,0,5.4,.5,casting,cast_low)
            else:
                for i in range(20):
                    w = low(735)+10+i*20
                    if w < -590:
                        rivet(g(736),w,2.4,2.2,well_pale,1,6)
                for y,w in ((742,-838),(759,-690)):
                    with local(g(y),w,2.4):
                        hexbolt(0,0,4,0,cast_low)
            # Fold that runs from the hinge to the lower corner of the column.
            a, b = Vector((g(716),-743,0)), Vector((g(598),-795,0))
            d = (b-a).normalized()
            with laid((a+b)/2,d*(1 if s < 0 else -1),Vector((0,0,1)).cross(d*(1 if s < 0 else -1))):
                long = (b-a).length
                solid(ccw(pill(0,0,long,11,2,2)),-1,5,well_pale,1.6); worn([(-long/2,4,5),(long/2,4,5)],10,well_rub,(.4,.9),(4,24))
            for y,w in ((640,-742),(610,-836),(650,-900),(690,-960),(590,-960)):
                fast(g(y),w,3.4,0,well,well_rub)
            for z in range(-548,-470,19): # Up beside the vents.
                rivet(g(aft_edge(z)+9),z,0,2,well_pale,1,6)
            # Gusset under the lip of the panel.
            solid(ccw([(g(y),w) for y,w in ((748,-606),(826,-606),(826,-634),(790,-640),(748,-668))]),2,5.4,well_pale,1)
            for y,w in ((760,-620),(812,-620),(760,-650)):
                hexbolt(g(y),w,3.4,5.4,cast_low)
            # Loom on the wall, in clips.
            for k,(w,h,r,coat) in enumerate(((0,9,5.4,cable),(-13,8,4.2,rubber),(-23,7,3,cable_grey))):
                pts = [(g(y),z+w,h+3+1.5*sin(y*.03+k)) for y,z in ((752,-552),(764,-582),(800,-604),(880,-616),(980,-620),(1112,-612))]
                tube(arc(pts,6),r,coat,8)
            for y,z in ((812,-605),(905,-617),(1010,-619)):
                with local(g(y),z,2.4,-s*.2):
                    solid(ccw(pill(0,0,12,46,3,2)),13,15.6,cast_low,.8); box(0,20,13.4,12,5,12,cast_low); box(0,-20,13.4,12,5,12,cast_low)
                    hexbolt(0,20,3,15.6)
        # Behind the column: a return that closes the corner between it, the wall and the console.
        with kept():
            for a,b in ((FLOOR-4,-834),(-834,top),(top,high)):
                y0, y1 = aft_edge(a)+1, aft_edge(b)+1
                quad([(s*side_x(y0)+s*.4,y0,a),(s*side_x(y1)+s*.4,y1,b),(s*396,y1,b),(s*396,y0,a)],well_low,(0,-1,0))
            quad([(s*(side_x(566)+12),566,FLOOR-4),(s*(side_x(FRONT)+12),FRONT+4,FLOOR-4),(s*(side_x(FRONT)+12),FRONT+4,top),(s*(side_x(566)+12),566,-834)],well_low,(s,0,0))
    with kept():
        quad([(-300,FRONT,ramp(FRONT)-20),(300,FRONT,ramp(FRONT)-20),(300,FRONT,-552),(-300,FRONT,-552)],well_low,(0,-1,0))
        quad([(-345,FRONT+6,FLOOR-4),(345,FRONT+6,FLOOR-4),(345,FRONT+6,-552),(-345,FRONT+6,-552)],dark_low,(0,1,0))


# --- Pedals ----------------------------------------------------------------------------------------------------------
def pedals():
    """Cast frames with windows, hung on two arms that come out of the slope. The photographs show no more
    than their lower ends below the vents, so they stand far ahead, and dim."""
    y_, z_ = 985, -728
    for s in (-1,1):
        x = s*197
        with laid((x,y_,z_),(1,0,0),(0,.27,1)):
            shape = ccw(pill(0,0,132,120,13,5))
            windows = [pill(u,v,36,20,4,3) for u in (-42,0,42) for v in (-29,-3,23)]
            holed(shape,windows,well,0,14,well_low)
            tube([(a,b,-1) for a,b in shape+shape[:1]],3.2,well_low,8)
            for v,h in ((47,13),(-51,10)): # Two heavy bars across, rubbed bright where the soles press.
                patched([(-64,v-h),(64,v-h),(64,v+h),(-64,v+h)],lambda a,b,d: .55*fbm(a*.5,b*2,.05,s*3)+.55*exp(-((a-s*6)/36)**2)-.3*exp(-d/4),(well_low,well,cast_low,cast_grey),(-.1,.5,.9),6,lambda a,b: (a,b,7))
                solid(ccw(pill(0,v,130,h*2+2,3,2)),-1,6.4,well_low,1)
                worn([(-62,v+h,7),(62,v+h,7)],14,cast_grey,(.3,.9),(4,26)); worn([(-62,v-h,7),(62,v-h,7)],14,cast_grey,(.3,.9),(4,26))
                for q in (-.45,0,.45):
                    stroke(-58,v+q*h,58,v+q*h,7.3,1.4,soil)
            for v in (-16,10):
                worn([(-60,v,.4),(60,v,.4)],10,well_rub,(.4,1.2),(4,24))
            for u in (-57,57):
                for v in (-16,10):
                    hexbolt(u,v,3,0,cast_low)
            rod((-74,-52,-15),(74,-52,-15),8,cast_low,18)
        for u in (-72,72):
            y0, z0 = y_-.27*52+8, z_-52
            tube(arc([(x+u,y0+4,z0+8),(x+u,y0+12,z0-14),(x+u,y0+26,ramp(y0+26)-10)],5),7.6,cast_low,12)
            with on_ramp(x+u,y0+24):
                outer = ccw(pill(0,0,34,58,8,4))
                solid(outer,-.5,2.6,well,.8); solid(ccw(pill(0,0,24,46,8,4)),2,5,rubber,1.6)
                for q in (-24,24):
                    fast(0,q,2.6,2.6,well,well_rub)
        tube(arc([(x,y_+10,z_-18),(x,y_+54,z_+10),(x,1100,z_+16)],5),7,fitting,12)
        with laid((x,y_+44,z_+4),(1,0,0),(0,.4,1)):
            box(0,0,4,54,40,30,casting,5)


# --- Pan with the firing handles -----------------------------------------------------------------------------------
RIM = -806 # Top of the folded edges of the pan, beside the cushion.


def enamel(seed, rub=0.):
    """Paint of a part that is stepped on and brushed by sleeves."""
    return lambda x,y,d: rub+.42*fbm(x,y,.03,seed)+.3*fbm(x,y,.12,seed+9)+.75*exp(-d/2.6)*(.5+noise.noise(Vector((x*.07,y*.07,seed))))


def pan():
    for s in (-1,1):
        # Folded edge, pale, with its screws and slots.
        lo, hi = 273, 304
        edge = [(s*lo,-188),(s*hi,-188),(s*hi,322),(s*lo,322)]
        solid(ccw(edge),RIM-14,RIM-1,strip_low,1)
        patched(inset(ccw(edge),.8),enamel(s*3+5),(strip_low,strip,strip_pale,cast_grey),(-.32,.3,.78),8,lambda x,y: (x,y,RIM))
        worn([(s*lo+s*.6,y,RIM) for y in (-180,60,316)],44,steel,(.3,.9),(3,34)); worn([(s*hi-s*.6,y,RIM) for y in (-180,60,316)],26,steel,(.3,.8),(3,24))
        quad([(s*306,-190,FLOOR+2),(s*306,440,FLOOR+2),(s*306,440,RIM-12),(s*306,-190,RIM-12)],black,(s,0,0))
        # Thin black guard between the cushion and the handle, its upper edge rubbed bright.
        guard = [(-190,-900),(-190,-797),(258,-797),(284,-790),(486,-721),(504,-720),(512,-732),(508,-800),(470,-870),(440,-900)]
        carved(guard,s*271-1.7,s*271+1.7,chipped(.03,s*7,.8,3),(black,black_pale,black_worn),(.5,.86),16,black_pale,.6,coarse=s)
        lip = [Vector((s*271,y,z)) for y,z in ((-180,-796.8),(256,-796.8),(284,-789.8),(486,-720.8),(503,-719.8))]
        tube(lip,1.5,cast_low,6); worn([p+Vector((-s*.6,0,1.1)) for p in lip],60,steel,(.4,1),(4,40))
        # Trough of the handle, and its outer cheek.
        quad([(s*273,322,-822),(s*305,322,-822),(s*305,508,-838),(s*273,508,-838)],black,(0,0,1))
        carved([(318,-900),(318,-818),(350,-812),(470,-772),(502,-764),(508,-800),(470,-870),(440,-900)],s*305-1.5,s*305+1.5,chipped(.03,s*9,.8,3),(black,black_pale,black_worn),(.5,.86),16,black_pale,.6,coarse=s)
        for y,z in ((330,-835),(480,-745)):
            with beside(s*269.2,y,z,-s):
                fast(0,0,3,0,black,cast_low)
        handle(s)
    # Boards that close the pan in front and around the stick.
    for s in (-1,1):
        quad([(s*108,438,FLOOR+1),(s*306,438,FLOOR+1),(s*306,438,-786),(s*108,438,-786)],black,(0,1,0))
        quad([(s*108,284,FLOOR+1),(s*108,438,FLOOR+1),(s*108,438,-778),(s*108,284,-778)],black,(-s,0,0))
        for y,z in ((300,-800),(360,-800),(420,-800),(300,-880),(420,-880)):
            with beside(s*107.8,y,z,-s):
                fast(0,0,3,0,black,cast_low)
    quad([(-108,286,FLOOR+1),(108,286,FLOOR+1),(108,286,-778),(-108,286,-778)],black,(0,1,0))
    quad([(-306,-186,-816),(306,-186,-816),(306,286,-816),(-306,286,-816)],shroud,(0,0,1))
    quad([(-306,-188,FLOOR+1),(306,-188,FLOOR+1),(306,-188,-800),(-306,-188,-800)],black,(0,-1,0))
    # A connector on the wall of the notch, as the photograph shows it at the right.
    with beside(107.6,344,-812,-1):
        turned(0,0,[(13,0),(13,3),(10,4),(10,13),(8,14)],cast_low,22); cap(0,0,14,8,shroud,16)
        for i in range(5):
            cap(4.4*cos(i*tau/5),4.4*sin(i*tau/5),14.4,1,steel,6)
    tube(arc([(94,344,-812),(84,340,-830),(88,330,-880),(98,322,-960)],5),4,cable,8)


HANDLE = [(341,-806),(350,-766),(377,-718),(417,-684),(462,-666),(488,-673),(499,-700),(496,-742),(452,-778),(392,-804),(352,-822)]


def on_handle(s):
    """Upright frame of a firing handle that leans out to its foot; its third axis points to the pilot."""
    return laid((s*286,0,-690),(0,-s,0),(-s*.13,0,1))


def handle(s):
    """Thick yellow loop with slanted black bars, its front end high beside the knee."""
    flat = lambda run: ccw([(-s*y,(z+690)*1.008) for y,z in run])
    with on_handle(s):
        bow = Bow(flat(HANDLE),23,17)
        def tone(t, a):
            p = bow.at(t,a)
            y, z = -s*p.x, p.y/1.008-690
            if z < -745+(y-480)*.5 and y > 366: # The lower leg is part of the black guard.
                return black
            v = .5*fbm(p.x+a*9,p.y,.03,s*6)+.4*fbm(p.x,p.y+a*12,.12,s*8)
            return yellow_pale if v > .3 else yellow_low if v < -.34 else safety
        bow.draw(tone,18)
        solid(inset(flat([(y,z) for y,z in HANDLE]),6),-3,4,black,.6) # Sheet that fills the loop.
        def share(y, z):
            q = Vector((-s*y,z+690,0))
            return min(range(len(bow.line)),key=lambda i: (bow.line[i]-q).length)/len(bow.line)
        way = 1 if (share(417,-684)-share(462,-666))%1 < .5 else -1
        start = share(478,-667)
        for k,(off,wide) in enumerate(((14,3.4),(34,2.6),(62,3.6),(74,2.4),(101,3.4),(129,3.6),(140,2.4),(-22,3.4),(-48,3.4))):
            t = start+way*off/bow.long
            bow.bar(t,-.75,2.5,wide,-way*(15 if k%3 else 21),rubber)
        for _ in range(34): # Knocks on the edges, down to the primer.
            t, a = start+way*dice.uniform(-60,170)/bow.long, dice.choice((.72,.78,2.36,2.42,-.74))
            bow.bar(t,a-dice.uniform(.03,.12),a+dice.uniform(.03,.12),dice.uniform(2,13),0,dice.choice((bared,bared,orange,cast_low)),.3,2)
        # Broad foot of the loop on the edge of the pan.
        with local(-s*334,-120,0,-s*.62):
            box(0,0,14,27,11.6,28,safety,2)
            patched([(-12,-12),(12,-12),(12,12),(-12,12)],enamel(s*2),(safety,yellow_pale,orange),(.3,.95),5,lambda u,v: (u,6.2,-v))
    # Cross bolt at the foot.
    rod((s*268,352,-816),(s*303,352,-816),5,cast_low,14)


def arming_lever():
    """Lever at the left that arms the seat: its chequered plate lies along the handle."""
    top, low = Vector((-306.5,365,-691)), Vector((-307,288,-778))
    up = (top-low).normalized()
    with laid((top+low)/2,(1,0,0),up):
        solid(ccw(pill(0,0,31,116,3,3)),-6,0,black,.8)
        solid(ccw(pill(0,0,29.4,114,2,3)),-.4,.7,safety,.3)
        for j in range(16):
            v = -52.6+j*7.01
            for u in (-11.4,-6.2,6.2,11.4) if 1 < j < 14 else (-11.4,-5.7,0,5.7,11.4):
                solid(ccw([(u-1.75,v-2),(u+1.75,v-2),(u+1.75,v+2),(u-1.75,v+2)]),.6,1.05,rubber,.1)
        solid(ccw(pill(0,0,7.6,84,1,2)),.6,1.05,black,.1)
        with local(0,0,1.1,tau/4):
            say(0,0,'CAUTION  SEAT NOT ARMED',4.3,.3,ink)
        chips(pill(0,0,29,113,2,3),.7,14,bared,(.3,.8),(2,9))
        box(10,-64,3,9,30,10,black,2)
    # Pivot on the edge of the pan with its catch.
    with local(-291,262,RIM):
        solid(ccw(pill(0,0,27,58,5,3)),-1,9,black,1.6)
        chips(pill(0,0,25,56,4,3),9,12,steel,(.3,.8),(2,9))
        turned(0,-12,[(8.4,9),(8.4,13),(6.4,15),(4,15)],nickel,20); cap(0,-12,15,4,shroud,12)
        fast(0,16,3.6,9)
    rod((-304,276,-790),(-279,276,-790),5.6,cast_low,16)
    # Small plates on the pale edge.
    with local(-288.5,196,RIM):
        solid(ccw(pill(0,0,21,48,1.4,2)),-.4,.9,plate,.2)
        with local(0,0,.9,tau/4):
            say(0,4.6,'ARMED  FWD',3.2,.4); say(0,-4.6,'SAFE  AFT',3.2,.4)
        for v in (-21,21):
            rivet(0,v,.9,1.4,fitting,.8,8)


def pan_left():
    """Lock of the shoulder harness and the slots of the pale edge."""
    for y in (148,-150):
        with local(-298,y,RIM):
            solid(ccw(pill(0,0,7,36,3,3)),-.4,.5,shroud,.1)
    with local(-289,40,RIM):
        solid(ccw(pill(0,0,28,146,5,4)),-1,10,black,1.8)
        solid(ccw(pill(5.4,0,6,104,3,3)),9.4,10.4,shroud,.1)
        chips(pill(0,0,26,144,4,4),10,22,steel,(.3,.8),(2,12))
        for v in (-65,65):
            fast(5,v,3,10)
        with local(-6,0,10.2,tau/4):
            say(0,-.4,'SHOULDER HARNESS',4.3,.3); say(-55,-.4,'UNLOCK',2.7,.3); say(55,-.4,'LOCK',2.7,.3)
        with local(5.4,30,10,-.36,'X'):
            box(0,0,20,5,11,26,cast_low,1.6)
            loft([oval(0,0,h,r,r,24) for h,r in ((17,5),(20,9),(25,12),(31,13),(37,12),(41.5,8.6),(44,3))],bakelite)
    for y in (-60,-110,110): # Screws of the edge.
        with local(-289,y-18,RIM):
            fast(9,0,2.8,.2,strip,cast_grey)
    # Pressure hose of the suit: up from beside the seat, across the edge, its end on the cushion.
    ends = [(-321,-8,-960),(-320,-34,-846),(-312,-66,-772),(-282,-92,-738)]
    inner = [(-240,-92,rest(-240,-92)+20),(-206,-72,rest(-206,-72)+15),(-176,-38,rest(-176,-38)+14)]
    corrugated(ends+inner,12,rubber,7,6.4,12)
    p, q = Vector((-178,-41,rest(-178,-41)+14)), Vector((-156,-6,rest(-156,-6)+13))
    collar(p,q,((-9,8,13.4,black),(8,20,12,cast_grey),(20,25,14,cast_low),(25,36,11,fitting)))
    for k in (.35,.62):
        a = Vector((-316,-54,-790)).lerp(Vector((-282,-92,-738)),k)
        rod(a+Vector((-3,3,-5)),a+Vector((3,-3,5)),13.6,cable_olive,14)


def pan_right():
    """Yellow loop of the emergency release, the lever of the survival kit, hose and cables of the seat."""
    with local(287,192,RIM): # Pale eye ahead of the loop.
        turned(0,0,[(9.5,0),(9.5,5),(8,7.4),(4.6,8),(4.2,2)],nickel,24); cap(0,0,2,4.6,shroud,16)
    with laid((294,84,RIM+2),(0,1,0),(0,0,1)): # Its third axis points outboard.
        path = [(-96,2),(-92,22),(-60,32),(30,33),(68,29),(86,16),(84,0),(40,-6),(-60,-6)]
        bow = Bow(ccw(path),15,27,power=.5)
        def tone(t, a):
            p = bow.at(t,a)
            v = .5*fbm(p.x,p.y+a*9,.035,3)+.4*fbm(p.x,p.y+a*12,.12,5)
            return orange if p.x > 69 else yellow_low if p.x > 57 else yellow_pale if v > .36 else safety
        bow.draw(tone,18)
        share = lambda x: min((i for i in range(len(bow.line)) if bow.line[i].y > 10),key=lambda i: abs(bow.line[i].x-x))/len(bow.line)
        for k in range(9):
            bow.bar(share(58-k*17),-1.5,1.5,3.4 if k%2 else 2.6,-19,rubber)
        for _ in range(26):
            a = dice.choice((.8,-.94))+dice.uniform(-.1,.1)
            bow.bar(share(dice.uniform(-80,84)),a,a+.14,dice.uniform(2,10),0,dice.choice((bared,orange)),.3,2)
    with local(288.5,238,RIM):
        solid(ccw(pill(0,0,24,54,1.4,2)),-.4,.9,plate,.2)
        with local(0,0,.9,tau/4):
            say(0,5.4,'EMERGENCY',3.8,.4); say(0,-.6,'RELEASE',3.8,.4); say(0,-6.4,'PULL UP AND AFT',2.5,.4)
        for u in (-9,9):
            for v in (-24,24):
                rivet(u,v,.9,1.3,fitting,.8,8)
    for y in (292,216,-150):
        with local(281 if y > 0 else 296,y,RIM):
            fast(0,0,2.8,.2,strip,cast_grey)
    # Lever of the survival kit.
    with local(289,-66,RIM):
        solid(ccw(pill(0,0,28,84,5,4)),-1,9,black,1.8)
        solid(ccw(pill(5,0,6,56,3,3)),8.4,9.4,shroud,.1)
        with local(-7,0,9.2,tau/4):
            say(0,0,'SURVIVAL KIT',3.6,.3)
        with local(5,-10,9,.42,'X'):
            box(0,0,22,4.6,9,26,cast_low,1.4); solid(ccw(pill(0,0,11,26,4,4)),18,30,safety,2.6)
            for v in (-6,0,6):
                stroke(-5,v-2,5,v+2,30.4,2.2,rubber)
        chips(pill(0,0,26,82,4,4),9,14,steel,(.3,.8),(2,12))
    # Oxygen hose and the leads that run with it down to the right console.
    run = [(238,-196,-600),(252,-168,-648),(282,-138,-716),(312,-112,-790),(321,-92,-880),(321,-84,-980)]
    corrugated(run,14,cable_grey,7,6.6,12)
    collar((236,-200,-592),(222,-224,-548),((-6,14,16,black),(14,34,14.4,cast_grey),(34,46,17,cast_low)))
    for k,(d,r,coat) in enumerate(((17,3.6,cable),(23,3,rubber),(28,2.4,cable_olive))):
        tube(arc([Vector(p)+Vector((d*.35,d*.75+3*sin(i*1.7+k),d*.4)) for i,p in enumerate(run)],7),r,coat,8)
    for i in (1,2,3):
        p, d = Vector(run[i]), (Vector(run[i+1])-Vector(run[i-1])).normalized()
        rod(p-d*5,p+d*5,16.4,black,16)


# --- Cushion -------------------------------------------------------------------------------------------------------
SEATING = corners([(-256,-140,26),(256,-140,26),(262,40,30),(263,436,36),(114,434,20),(107,297,24),(-107,297,24),(-114,434,20),(-263,436,36),(-262,40,30)],7)
seat_edge = border(SEATING)
NOTCH = [(-114,430),(-109,340),(-104,306),(-84,297),(0,297),(84,297),(104,306),(109,340),(114,430)]


def fold_lines():
    """Soft creases that the pilot's weight has left: across under the thighs, and out of the corners."""
    out = []
    for _ in range(26):
        s = dice.choice((-1,1))
        if dice.random() < .45:
            x, y, turn, long = s*dice.uniform(110,210), dice.uniform(60,330), dice.gauss(0,.28), dice.uniform(60,130)
        else:
            x, y, turn, long = s*dice.uniform(20,230), dice.uniform(-120,60), dice.uniform(0,pi), dice.uniform(50,120)
        bend = dice.uniform(-.8,.8)
        pts = [(x+cos(turn+q*bend)*long*q,y+sin(turn+q*bend)*long*q) for q in (-.5,-.25,0,.25,.5)]
        out.append((pts,dice.uniform(1.4,3.6),dice.uniform(7,13)))
    return [([(*a,*b,j/(len(pts)-1),1/(len(pts)-1)) for j,(a,b) in enumerate(zip(pts,pts[1:]))],deep,wide,
        (min(p[0] for p in pts)-34,max(p[0] for p in pts)+34,min(p[1] for p in pts)-34,max(p[1] for p in pts)+34)) for pts,deep,wide in out]


folds, crumple = fold_lines(), {}


def creased(x, y):
    """Depth of the creases at a place."""
    total = 0
    for legs,deep,wide,(x0,x1,y0,y1) in folds:
        if not (x0 < x < x1 and y0 < y < y1):
            continue
        near, at = 1e9, 0
        for ax,ay,bx,by,t0,dt in legs:
            dx, dy = bx-ax, by-ay
            t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
            d = (x-ax-dx*t)**2+(y-ay-dy*t)**2
            if d < near:
                near, at = d, t0+dt*t
        d, k = near**.5, sin(pi*min(1,max(0,at)))**.7
        total += k*deep*(-exp(-(d/(wide*.6))**2)+.5*exp(-((d-wide*1.5)/wide)**2))
    return total


def notch_way(x, y):
    """Distance to the notch of the stick and the place along it."""
    near, along, walked = 1e9, 0, 0
    for (ax,ay),(bx,by) in zip(NOTCH,NOTCH[1:]):
        dx, dy = bx-ax, by-ay
        long = hypot(dx,dy)
        t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/long**2))
        d = hypot(x-ax-dx*t,y-ay-dy*t)
        if d < near:
            near, along = d, walked+long*t
        walked += long
    return near, along


def cushion(x, y):
    """Height of the seat cushion: high under the knees, hollow where the pilot sits."""
    key = (round(x,2),round(y,2))
    if key not in crumple:
        front = smooth(-10,350,y)
        across = min(1,(x/262)**2)
        z = -796+56*front+27*across*(1-front)+9*exp(-(y+140)/36)-4*front*exp(-((abs(x)-186)/44)**2)
        z += creased(x,y)+2.2*fbm(x,y,.010,3,2)+.7*fbm(x,y,.045,6,2)
        q = abs((x+21)%42-21) # Quilting: shallow channels from front to back.
        z -= 2.3*exp(-(q/5)**2)*smooth(6,40,seat_edge(x,y))
        n, along = notch_way(x,y)
        z += 1.25*sin(along*tau/11.5+1.4*noise.noise(Vector((along*.05,1,1))))*exp(-((n-9)/9)**2) # Gathers around the notch.
        d = max(0,seat_edge(x,y))
        z -= 2*exp(-((d-31)/3.4)**2) # Seam where the top meets the sides.
        crumple[key] = z-34*(1-(1-(1-min(1,d/29))**2.3)**.6)
    return crumple[key]


def rest(x, y):
    """Height of a strap that lies on the cushion: it spans the creases."""
    return max(cushion(x+r*cos(i*tau/8),y+r*sin(i*tau/8)) for r in (0,12,23) for i in range(8 if r else 1))+1.8


def cushion_():
    def soiled(x, y, d):
        n, _ = notch_way(x,y)
        lip = .95*exp(-((y-436)/20)**2)*(.75+.5*fbm(x,y,.03,4))+.55*exp(-n/16)*(.7+.6*fbm(x,y,.05,2))
        sat = .34*exp(-((x/170)**2+((y+10)/110)**2)**2)
        return .5*fbm(x,y,.0085,21,2)+.2*fbm(x,y,.04,23)+lip+sat-.1+.3*exp(-d/7)
    patched(SEATING,soiled,(sage_pale,sage,sage_low,sage_soil,sage_tan),(-.26,.28,.62,.96),6.6,lambda x,y: (x,y,cushion(x,y)))
    skirt(SEATING,cushion,34,sage_low)
    run = inset(SEATING,33)
    stitches(run+run[:1],lambda x,y: cushion(x,y)+.35,5.8,3.7,thread,.6)
    # Loose threads and lint.
    for _ in range(26):
        x, y, a, l = dice.uniform(-240,240), dice.uniform(-60,420), dice.uniform(0,pi), dice.uniform(3,12)
        p, q = (x,y), (x+l*cos(a),y+l*sin(a))
        if seat_edge(*p) > 12 and seat_edge(*q) > 12:
            seam_dash(Vector((*p,cushion(*p)+.5)),Vector((*q,cushion(*q)+.5)),None,Vector((0,0,1)),dice.choice((sage_pale,thread,seam_cloth)),.35)


# --- Back ----------------------------------------------------------------------------------------------------------
LEAN = .24
AXIS_UP, OUT = Vector((0,-LEAN,1)).normalized(), Vector((0,1,LEAN)).normalized()
MIDDLE = Vector((0,-164,-560))


def back_at(x, w, h=0):
    """Place on the leaning back: to the pilot's right, up along it, out of it."""
    return MIDDLE+Vector((x,0,0))+AXIS_UP*w+OUT*h


def on_back(x=0, w=0, h=0):
    """Frame on the back; its first axis points to the pilot's left."""
    return laid(back_at(x,w,h),(-1,0,0),AXIS_UP)


LUMBAR = corners([(-178,-212,26),(178,-212,26),(184,-26,18),(-184,-26,18)],6)
UPPER = corners([(-184,-18,18),(184,-18,18),(176,170,30),(146,268,34),(-146,268,34),(-176,170,30)],6)
lumbar_edge, upper_edge = border(LUMBAR), border(UPPER)


def padded(u, w):
    """Height of the back's two cushions, drawn in by the seams across them."""
    low = w < -22
    d = max(0,(lumbar_edge if low else upper_edge)(u,w))
    h = 34 if low else 29
    h += 5*exp(-((w+120)/70)**2)*(1-(u/190)**2)+2.2*fbm(u,w,.012,5)+.6*fbm(u,w,.05,8)
    q = abs((w+18)%60-30)
    h -= 4.4*exp(-(q/5.4)**2)*smooth(4,22,d)
    h += 1.2*sin(u*.21+2*noise.noise(Vector((u*.03,w*.03,4))))*exp(-(q/15)**2)*smooth(8,30,d) # Puckers along the seams.
    return h*(1-(1-min(1,d/30))**2.4)**.66


def spanned(u, w):
    """Height of a strap on the back."""
    return max(padded(u+r*cos(i*tau/6),w+r*sin(i*tau/6)) for r in (0,14) for i in range(6 if r else 1))+1.6


def back():
    with on_back():
        solid(ccw(rounded([(-214,-236),(214,-236),(214,210),(178,300),(-178,300),(-214,210)],12,4)),-26,-3,black,1.6)
        for shape in (LUMBAR,UPPER):
            def rubbed(u, w, d):
                return .5*fbm(u,w,.010,12,2)+.22*fbm(u,w,.05,7)+.34*exp(-d/8)+.4*exp(-((abs(u)-92)/26)**2)*(.4+fbm(u*2,w*.3,.03,12))
            patched(shape,rubbed,(sage_pale,sage,sage_low,sage_soil),(-.26,.32,.78),7.6,lambda u,w: (u,w,padded(u,w)))
            tube([(u,w,.6) for u,w in shape[::2]+shape[:1]],2.6,seam_cloth,7)
        for k in range(-3,5):
            w = 12+k*60
            run = [(u,w) for u in range(-168,169,8) if (lumbar_edge if w < -22 else upper_edge)(u,w) > 9]
            for off in (-3.4,3.4):
                stitches([(u,v+off) for u,v in run],lambda a,b: padded(a,b)+.4,5.6,3.6,thread,.6)
        # Bolsters at both sides, of darker cloth.
        for s in (-1,1):
            shape = corners([(s*184,-206,14),(s*221,-206,16),(s*221,150,18),(s*206,222,20),(s*184,214,12)],5)
            edge = border(shape)
            def bulge(u, w):
                d = max(0,edge(u,w))
                return (31+1.8*fbm(u,w,.02,s*3)+1.3*sin(w*.16+fbm(u,w,.03,s))*exp(-d/12))*(1-(1-min(1,d/17))**2.2)**.6
            patched(shape,lambda u,w,d: .6*fbm(u,w,.03,s*9)+.3*exp(-d/5),(side_cloth,side_cloth_low),(.18,),6.4,lambda u,w: (u,w,bulge(u,w)))
            tube([(u,w,.4) for u,w in shape[::2]+shape[:1]],2.2,piping,6)
        # Plate between the cushion and the headrest, with the eyes of the harness.
        solid(ccw(pill(0,320,330,92,6,3)),-24,2,black,1.4)
        chips(pill(0,320,326,88,6,3),2,26,cast_low,(.4,1.1),(3,22))
        for u in (-148,-98,98,148):
            for w in (288,352):
                fast(u,w,3.4,2,black,cast_low)
        solid(ccw(pill(0,318,76,30,2,2)),1.6,2.8,plate,.3)
        say(0,324.5,'INERTIA REEL',4,3); say(0,315,'INSPECT STRAPS FOR WEAR',2.5,3); say(0,309.6,'BEFORE EACH FLIGHT',2.5,3)
    for s in (-1,1): # Sides of the back, their edges, and quilted ducts beside the bolsters.
        carved([(back_at(0,w,h).y,back_at(0,w,h).z) for w,h in ((-250,8),(214,8),(300,2),(300,-92),(-250,-92))],s*224-(3 if s > 0 else -0),s*224+(3 if s < 0 else 0),chipped(.03,s*5,.8,3),(black,black_pale,black_worn),(.5,.86),18,black_pale,.8,coarse=-s)
        worn([back_at(s*224,w,8.4) for w in (-236,0,212)],40,cast_low,(.4,1.1),(4,30))
        for w in (-190,-90,10,110,200):
            with laid(back_at(s*224,w,-40),(0,-1,0) if s < 0 else (0,1,0),(0,0,1)):
                fast(0,0,3.6,0,black,cast_low)


# --- Head box --------------------------------------------------------------------------------------------------------
def headrest():
    with on_back():
        # Box of the inertia reel, with the openings of the shoulder straps.
        holes = [pill(s*62,366,66,20,5,3) for s in (-1,1)]
        body = ccw(pill(0,410,300,112,9,4))
        solid(body,-92,8,casting,1)
        holed(inset(body,1),holes,casting,12,4,shroud)
        solid(inset(body,2),7,8.6,shroud,.1)
        chips(inset(body,1),12,34,steel,(.4,1.2),(3,24))
        for s in (-1,1):
            hoop_solid(ccw(pill(s*62,366,76,30,7,4)),ccw(pill(s*62,366,64,18,4,4)),5,fitting,1.2)
            for u in (-34,34):
                rivet(s*62+u,366,13.4,2,steel,1,8)
            with local(s*62,366,14):
                rod((-31,8,-2),(31,8,-2),3,steel,12)
        for u in (-138,-46,46,138):
            for w in (384 if abs(u) > 100 else 396,452):
                fast(u,w,3.8,12,casting,cast_grey)
        with local(0,428,12):
            solid(ccw(pill(0,0,104,38,2,2)),-.4,1.2,plate,.3)
            solid(ccw(pill(0,11,100,11,1,2)),1,1.8,tag_red,.2); say(0,11,'DANGER',6.4,2,ink)
            say(0,-1,'THIS SEAT CAN BE FIRED',3.8,1.5); say(0,-7,'CHECK SAFETY PINS BEFORE',3,1.5); say(0,-12,'ENTERING THE COCKPIT',3,1.5)
            for u in (-49,49):
                rivet(u,-15,1.2,1.4,fitting,.8,8)
        # Black drum of the headrest.
        drum = ccw(rounded([(-132,470),(132,470),(136,500),(136,606),(118,640),(-118,640),(-136,606),(-136,500)],12,4))
        solid(drum,-108,16,black,3)
        chips(inset(drum,3),16,30,cast_low,(.4,1.1),(3,22))
        for s in (-1,1): # Two pads that meet in a shallow valley.
            shape = corners([(s*5,482,8),(s*122,482,18),(s*126,600,22),(s*106,628,18),(s*5,628,8)],6)
            edge = border(shape)
            def puffed(u, w):
                d = max(0,edge(u,w))
                h = 17+.11*abs(u)+1.6*fbm(u,w,.02,s*4)
                h -= 3.4*exp(-((w-555)/3.6)**2)*smooth(3,16,d)
                h += .8*sin(u*.3+fbm(u,w,.03,2))*exp(-((w-555)/12)**2)
                return 16+h*(1-(1-min(1,d/19))**2.3)**.6
            def greasy(u, w, d):
                return .5*fbm(u,w,.02,s*8)+.3*fbm(u,w,.08,s*3)+.5*exp(-((abs(u)-44)/36)**2-((w-566)/40)**2)
            patched(shape,greasy,(head_low,head,head_pale),(-.1,.5),6,lambda u,w: (u,w,puffed(u,w)))
            tube([(u,w,16.8) for u,w in shape[::2]+shape[:1]],2.2,piping,7)
            for off in (-4.6,4.6):
                stitches([(s*u,555+off) for u in range(12,118,6)],lambda a,b: puffed(a,b)+.3,5,3.2,thread,.55)
        solid(ccw(pill(0,632,150,14,3,2)),15,19,black_pale,.8); say(0,632.4,'HEADREST  DO NOT PAINT',3.6,19.3)
    for s in (-1,1):
        # Wings beside the head with their lightening holes.
        def wing(w, h): return back_at(0,w,h).y, back_at(0,w,h).z
        shape = rounded([wing(*p) for p in ((468,-96),(468,34),(498,54),(596,52),(640,22),(640,-96))],8,4)
        with beside(s*141,0,0,-s):
            flat = ccw([(-s*y,z) for y,z in shape])
            holes = [[(-s*wing(w,-34)[0]+11*cos(i*tau/22),wing(w,-34)[1]+11*sin(i*tau/22)) for i in range(22)] for w in (500,540,580)]
            holed(flat,holes,black,0,4)
            for c in holes:
                m = sum((Vector((*p,0)) for p in c),Vector())/len(c)
                turned(m.x,m.y,[(14,0),(12.6,1.6),(11,.6)],black_pale,22)
            chips(inset(flat,.8),0,22,cast_low,(.4,1.1),(3,18))
        with beside(s*145,0,0,s):
            solid(inset(ccw([(s*y,z) for y,z in shape]),.6),-1,.4,black,.2)
            for w,h in ((484,20),(484,-80),(620,10),(620,-80)):
                y, z = wing(w,h)
                fast(s*y,z,3.6,.4,black,cast_low)
            y, z = wing(606,-36)
            solid(ccw(pill(s*y,z,64,20,2,2)),0,1.4,plate,.3); say(s*y,z+4,'DROGUE GUN',4,1.7); say(s*y,z-4,'ARMED WHEN PIN IS OUT',2.6,1.7)
        pitot(s)
        canisters(s)


def pitot(s):
    """Folding pitot tube at the side of the headrest."""
    a, b = back_at(s*146,604,-30), back_at(s*184,612,-14)
    tube(arc([a,a+Vector((s*20,3,2)),b],5),8,black_pale,14)
    with laid(a,(0,s,0),(0,0,1)):
        solid(ccw(pill(0,0,40,30,5,3)),-1,6,casting,1.6)
        for u in (-14,14):
            hexbolt(u,0,3.4,6)
    d = Vector((0,1,.05)).normalized()
    p = b-d*30
    collar(p,p+d*10,((0,22,11,casting),(22,58,8.6,black_pale),(58,64,10,cast_grey),(64,96,7.4,fitting)))
    rod(p+d*96,p+d*112,7.4,fitting,18,3.8); cap_ = p+d*112.3
    with laid(cap_,(-1,0,0),(0,0,1)):
        cap(0,0,0,2.4,shroud,10)
    for q in (34,48):
        rod(p+d*q,p+d*(q+3),9.4,tag_red if q == 34 else casting,18)
    tube(arc([p+Vector((0,0,-4)),p+Vector((-s*4,-14,-26)),back_at(s*170,530,-46),back_at(s*166,470,-52)],6),3.2,fitting,8)


def canisters(s):
    """What stands beside the reel: the sequencer on the left, the gas cylinders on the right."""
    with on_back():
        if s < 0:
            with local(186,404,-26):
                solid(ccw(pill(0,0,56,124,5,3)),-54,26,black,2.4)
                for v in (-54,54):
                    for u in (-20,20):
                        fast(u,v,3,26,black,cast_low)
                solid(ccw(pill(0,16,42,52,2,2)),25.6,26.8,card_,.3)
                for v,words,size in ((34,'RECOVERY',4.6),(26,'SEQUENCER',4.6),(16,'S/N  0087',3.2),(9,'DATE  6-90',3.2),(1,'NO FIELD REPAIR',2.7)):
                    say(0,v,words,size,27.1,plate)
                turned(-12,-28,[(10,26),(10,33),(8,34),(8,42),(6,43)],cast_grey,20); turned(13,-28,[(8,26),(8,32),(6.4,33),(6.4,40)],cast_grey,18)
                cap(-12,-28,43,6,shroud,14); cap(13,-28,40,6.4,shroud,14)
            tube(arc([back_at(-174,376,12),back_at(-172,356,20),back_at(-186,318,-14),back_at(-196,250,-46),back_at(-236,150,-60)],6),4.6,cable,9)
            tube(arc([back_at(-199,376,10),back_at(-203,350,14),back_at(-214,316,-20),back_at(-240,230,-50),back_at(-246,120,-66)],6),3.6,cable_olive,8)
        else:
            for u,r,lo,hi,coat in ((-174,19,346,466,cast_grey),(-207,12.5,340,448,gun)):
                turned_up = [(r*.4,lo-14),(r*.86,lo-10),(r,lo-2),(r,hi),(r*.8,hi+6),(r*.4,hi+8),(r*.4,hi+16)]
                with local(u,0,-24), local(0,0,0,-tau/4,'X'):
                    turned(0,0,turned_up,coat,24); cap(0,0,hi+16,r*.4,shroud,12)
                for w in (lo+18,hi-22):
                    with local(u,w,-24), local(0,0,0,-tau/4,'X'):
                        turned(0,0,[(r,-7),(r+2,-6),(r+2,6),(r,7)],black_pale,24)
                    box(u,w,-24+r+7,12,13,8,black_pale,1.6); fast(u,w,2.8,-24+r+7,black,cast_grey)
            with local(-174,404,-4.6):
                solid(ccw(pill(0,0,20,34,2,2)),-1.4,.5,safety,.2); say(0,8,'GAS',4,.8,plate); say(0,0,'CARTRIDGE',2.2,.8,plate); say(0,-8,'LOT 14',2.4,.8,plate)
            tube(arc([back_at(174,330,-24),back_at(178,300,-20),back_at(200,250,-48),back_at(236,140,-58)],6),4.2,fitting,9)


def beside_back():
    """Emergency oxygen on the left, lines and leads on the right, between the seat and the consoles."""
    with on_back(-252,0,-34), local(0,0,0,-tau/4,'X'): # Its third axis points up along the back.
        r = 25
        turned(0,0,[(r*.3,-196),(r*.75,-190),(r,-172),(r,60),(r*.9,78),(r*.55,92),(r*.4,98),(r*.4,112)],bottle,30)
        for z in (-140,28):
            turned(0,0,[(r+.3,z-9),(r+2.4,z-8),(r+2.4,z+8),(r+.3,z+9)],black_pale,30)
        turned(0,0,[(13,110),(15,112),(15,128),(12,130),(7,140)],brass,6); cap(0,0,140,7,brass,14)
    with on_back(-252,-46,-34+25.4):
        solid(ccw(pill(0,0,22,96,1,2)),-1.4,.3,card_,.1)
        with local(0,0,.3,tau/4):
            say(0,3,'BREATHING OXYGEN',4.4,.3,plate); say(0,-4,'EMERGENCY  1800 PSI',3.4,.3,plate)
    tube(arc([back_at(-252,142,-34),back_at(-250,170,-30),back_at(-238,186,-34),back_at(-232,120,-20),back_at(-234,-60,-14),back_at(-240,-190,-24)],7),4,steel,9)
    for k,(x,r,coat) in enumerate(((236,5.4,rubber),(248,4.4,cable),(258,3.6,cable_grey),(243,3,cable_olive))):
        run = [back_at(x-8,250-k*14,-52),back_at(x,170,-40+k*3),back_at(x+2,40,-36+k*4),back_at(x-2,-90,-40+k*4),back_at(x+6,-210,-58),Vector((x+30,-236,-880)),Vector((x+34,-300,-1090))]
        tube(arc(run,6),r,coat,9)
    for w in (130,-20,-150):
        with laid(back_at(247,w,-30),(-1,0,0),AXIS_UP):
            solid(ccw(pill(0,0,44,12,3,2)),4,6.4,cast_low,.6); hexbolt(17,0,2.8,6.4)


# --- Harness -----------------------------------------------------------------------------------------------------------
def buckle(rows, t, w, coat=None):
    """Three-bar steel buckle on a strap."""
    c,u,m = rows[int(t*(len(rows)-1))]
    d = u.cross(m)
    with laid(c+m*3.4,-u,d if d.dot(rows[0][0]-rows[-1][0]) > 0 else -d):
        steel_loop(w+13,34,5,3.4,coat,6)
        box(0,0,2.6,w+4,5,3,casting,1)
        for k in range(9):
            stroke(-w/2+k*w/8,-2,-w/2+k*w/8,2,2.9,.7,fitting)


def shoulder_straps():
    for s in (-1,1):
        def down(w, x, lift=2.4):
            return back_at(s*x,w,spanned(-s*x,w)+lift)
        path = [back_at(s*62,366,-20),back_at(s*62,366,14),back_at(s*63,352,25),back_at(s*65,320,27),back_at(s*68,284,30),down(236,74),down(150,86),down(40,102),down(-60,112),down(-150,116)]
        x, y = s*118, -122
        path += [Vector((x,y+8,cushion(x,y+30)+30)),Vector((x+s*2,-76,rest(x,-76)+4)),Vector((x-s*4,-22,rest(x,-22)+1.4))]
        rows = web(path,44,(1,0,0),AXIS_UP,2.6,5.4,8,seed=s*11)
        # Doubled end with its adjuster.
        tail = [down(w,x_,h) for w,x_,h in ((176,83,5.4),(130,89.4,6),(66,98.6,6),(20,104.6,7.6))]
        doubled = web(tail,43,(1,0,-.04*s),OUT,2.4,4.6,6,seed=s*17)
        sew(doubled,[(.94,-18),(.94,18)])
        at = down(170,84)
        near = min(range(len(rows)),key=lambda i: (rows[i][0]-at).length)
        buckle([(c+m*2.6,u,m) for c,u,m in rows],near/(len(rows)-1),44)
        crossed(rows,.945,.985,16)
        # Fitting that clips into the torso harness.
        c,u,m = rows[-1]
        d = (rows[-1][0]-rows[-4][0]); d = Vector((d.x,d.y,0)).normalized()
        e = c+d*20
        with laid((e.x,e.y,max(c.z+1.6,rest(e.x+d.x*8,e.y+d.y*8)+2)),d.cross(Vector((0,0,-1))),-d):
            outer = ccw(rounded([(-27,16),(27,16),(27,-14),(17,-30),(-17,-30),(-27,-14)],7,4))
            holed(outer,[pill(0,8,42,6,2,3)],fitting,4,6)
            solid(ccw(pill(0,-10,30,20,4,3)),3,8,cast_low,1.2); solid(ccw(pill(0,-10,20,9,3,3)),7,10.4,steel,1)
            for q in (-6,-2,2,6):
                stroke(q,-13.4,q,-6.6,10.7,.7,shroud)
            chips(inset(outer,.6),4,18,steel,(.3,.8),(3,14))


def lap_belts():
    """Two straps from the sides of the pan over the cushion, the left with its buckle, as they fall when
    the pilot gets out."""
    left = [(-271,-104,-802),(-268,-98,-770),(-250,-84,None,7),(-214,-46,None,3),(-184,14,None,9),(-152,64,None,12),(-108,98,None,5),(-62,112,None,2)]
    right = [(271,-112,-802),(268,-106,-772),(250,-92,None,7),(214,-62,None,2),(172,-14,None,6),(128,20,None,8),(84,38,None,2)]
    for s,places in ((-1,left),(1,right)):
        path = [Vector(p) if len(p) == 3 else Vector((p[0],p[1],rest(p[0],p[1])+p[3])) for p in places]
        across = []
        for i in range(len(path)):
            d = path[min(i+1,len(path)-1)]-path[max(i-1,0)]
            across.append(Vector((-d.y,d.x,0)).normalized())
        # It leaves the wall of the pan on edge and turns flat over the side of the cushion.
        across[0] = across[1] = Vector((0,s,0))
        across[2] = (across[1]*.5+across[3]).normalized() if across[3].dot(across[1]) > 0 else (across[1]*.5-across[3]).normalized()
        across = [across[0]]+[a if a.dot(across[2]) > 0 else -a for a in across[1:]]
        rows = web(path,46,across,(s,0,.3),2.6,5,8,seed=s*23)
        near = .62 if s < 0 else .7
        c,u,m = rows[int(near*(len(rows)-1))]
        buckle(rows,near,46)
        crossed(rows,.9,.965,16)
        c,u,m = rows[-1]
        d = rows[-1][0]-rows[-5][0]; d = Vector((d.x,d.y,0)).normalized()
        e = c+d*(34 if s < 0 else 22)
        z = max(rest(e.x+q*d.x*26,e.y+q*d.y*26) for q in (-1,0,1))+3
        with laid((e.x,e.y,z),d.cross(Vector((0,0,-1))),-d):
            if s < 0:
                latch()
            else:
                tongue()
        # Bracket on the inner side of the pan.
        with laid((s*269,places[0][1],-793),(0,-1,0) if s > 0 else (0,1,0),(0,0,1)):
            solid(ccw(pill(0,0,60,26,6,4)),-1,4,fitting,1); hexbolt(0,-2,5.4,4,cast_low)


def latch():
    """Steel buckle with two windows and a round release."""
    outer = ccw(rounded([(-37,38),(37,38),(37,-30),(27,-40),(-27,-40),(-37,-30)],9,5))
    solid(inset(outer,3),-4,3,casting,1)
    holed(outer,[pill(0,29,50,7,2.5,3),pill(-20,6,16,24,4,3),pill(20,6,16,24,4,3),pill(0,-31,44,7,2.5,3)],fitting,7.4,9)
    solid(ccw(pill(0,0,22,62,5,4)),6,11.6,cast_grey,1.8)
    turned(0,2,[(14,11),(14,13.4),(12.4,15),(10,15.4),(9,13.6)],steel,28)
    solid(ccw(pill(0,2,16.4,16.4,8.2,6)),12,14.6,cast_low,1)
    for v in (-22,23):
        rivet(0,v,11.6,3,steel,1.6,10)
    for u in (-31,31):
        for v in (16,-4,-20):
            rivet(u,v,7.4,2,steel,1,8)
    chips(inset(outer,.6),7.4,26,steel,(.3,.9),(3,16)); chips(pill(0,0,20,60,4,4),11.6,10,steel,(.3,.7),(2,9))


def tongue():
    """Plate that goes into the buckle."""
    outer = ccw(rounded([(-28,18),(28,18),(28,-8),(16,-16),(15,-54),(-15,-54),(-16,-16),(-28,-8)],5,4))
    holed(outer,[pill(0,9,44,6.4,2.5,3),pill(0,-40,17,11,3,3)],fitting,3,4)
    chips(inset(outer,.6),3,26,steel,(.3,.9),(3,16))
    worn([(-13,-52,3.1),(13,-52,3.1)],8,steel,(.4,1),(3,12))


# --- Wall behind the seat --------------------------------------------------------------------------------------------
HUB, CROWN = -718, 568 # Middle and radius of its upper edge; the arch of the canopy stands before it on the same circle.
ROOM = CROWN-50 # Nothing stands out beyond this circle, or it would touch the arch.
SHELF = -474


def crown(r, n=72, low=-600):
    """Upper edge of the wall from the pilot's right to the left, `r` from its middle: (across, up)."""
    a = pi/2-asin(min(1,(low-HUB)/r))
    return [(r*sin(a-2*a*i/n),HUB+r*cos(a-2*a*i/n)) for i in range(n+1)]


def bulkhead_():
    rim_ = crown(CROWN)
    outline = [(-672,FLOOR-6),(672,FLOOR-6),(672,-880),(584,-606)]+rim_+[(-584,-606),(-672,-880)]
    # It follows the lean of the side walls a little outside them.
    with ahead(0,BACK,0):
        with kept():
            grime = lambda u,w,d: .5*fbm(u,w,.006,3)+.34*fbm(u,w,.03,5)-.5*exp(-max(0,w-SHELF)/50 if w > SHELF else -9)*(.4+fbm(u,w,.02,8))-.3*exp(-d/22)
            patched(outline,grime,(dark_low,dark,dark_pale),(-.3,.36),24,flat=True)
    with kept():
        plank([(-u,BACK-9,w) for u,w in ccw(outline)][::-1],dark_low)
        band([[(-u,BACK-.2,w) for u,w in ccw(outline)],[(-u,BACK-9,w) for u,w in ccw(outline)]],dark_low)
    with ahead(0,BACK,0):
        # Rivets along the crown, doubled skin below them.
        inner, outer = crown(ROOM-46,60,-560), crown(ROOM-2,60,-560)
        solid(ccw(outer+inner[::-1]),-1,2.2,dark,.8)
        n = 74
        for r,q in ((ROOM-12,0),(ROOM-35,.5)):
            a = 1.24
            for i in range(n):
                t = -a+2*a*(i+q)/n
                rivet(r*sin(t),HUB+r*cos(t),2.2,2.7,dark_pale if (i*5+int(r))%6 else bared,1.4,6)
        # Ribs that run out to the crown, each on a riveted foot.
        for degrees in (-68,-55,-42,-29,-10,10,29,42,55,68):
            t = radians(degrees)
            d = Vector((sin(t),cos(t),0))
            lo = max(150,(SHELF+14-HUB)/cos(t)); hi = ROOM-50
            long, mid = hi-lo, (hi+lo)/2
            if long < 60:
                continue
            with laid((d.x*mid,HUB+d.y*mid,0),(d.y,-d.x,0),d):
                solid(ccw(pill(0,0,42,long,3,2)),-1,3.4,dark_low,.8)
                rib = [(-9,0),(-9,17),(-5,21),(5,21),(9,17),(9,0)]
                loft([[(x,(long/2-3)*e,z+.4) for x,z in rib] for e in (-1,1)],dark_pale,False)
                for i in range(int(long/23)):
                    for u in (-15,15):
                        rivet(u,-long/2+14+i*23,3.4,2.7,dark_pale if (i*3+u)%7 else bared,1.4,6)
                worn([(-6,-long/2+6,20.6),(-6,long/2-6,20.6)],7,dark_worn,(.5,1.2),(5,30)); worn([(6,-long/2+6,20.6),(6,long/2-6,20.6)],7,dark_worn,(.5,1.2),(5,30))
        # Two beams across.
        for w,deep,half in ((-612,17,548),(-866,15,640)):
            solid(ccw(pill(0,w,half*2,42,3,2)),-1,deep,dark,3)
            for k in range(int(half/16)):
                u = -half+14+k*32
                rivet(u,w+10,deep,3.2,dark_pale if k%5 else bared,1.6,8); rivet(u+14,w-10,deep,3.2,dark_pale if k%4 else bared,1.6,8)
            chips(pill(0,w,half*2-6,36,3,2),deep,34,dark_worn,(.5,1.4),(6,30))
        for x in (-588,-500,-412,-330,330,412,500,588): # Upright ribs between them.
            solid(ccw(pill(x,-739,46,208,3,2)),-1,2.6,dark_low,.8); solid(ccw(pill(x,-739,18,208,3,2)),1,15,dark,2.6)
            for k in range(8):
                for u in (-16.5,16.5):
                    rivet(x+u,-822+k*24,2.6,2.8,dark_pale if (k*5+x)%7 else bared,1.5,6)
        for x in (-250,-125,0,125,250):
            solid(ccw(pill(x,-840,24,500,3,2)),-1,12.6,dark_low,2.6)


def shelf():
    """Shelf before the upper wall with the boxes that stand on it."""
    front, half = -446, 452
    with kept():
        quad([(-half,BACK+.5,SHELF),(half,BACK+.5,SHELF),(half,front,SHELF),(-half,front,SHELF)],dark,(0,0,1))
        quad([(-half,BACK+.5,SHELF-3),(half,BACK+.5,SHELF-3),(half,front,SHELF-3),(-half,front,SHELF-3)],dark_low,(0,0,-1))
    with ahead(0,front,0): # Bent lip with lightening holes at both ends.
        holes = [[(u+10*cos(i*tau/18),SHELF-15+10*sin(i*tau/18)) for i in range(18)] for u in (-420,-380,-340,-300,300,340,380,420)]
        holed([(-half,SHELF+.6),(half,SHELF+.6),(half,SHELF-34),(-half,SHELF-34)],holes,dark,3,3,dark_low)
        tube([(-half,SHELF,1.6),(half,SHELF,1.6)],2.8,dark_pale,8)
        worn([(-half,SHELF+1.8,3.8),(-190,SHELF+1.8,3.8)],22,bared,(.4,1.2),(4,34)); worn([(190,SHELF+1.8,3.8),(half,SHELF+1.8,3.8)],22,bared,(.4,1.2),(4,34))
    for s in (-1,1):
        # Gussets under the shelf.
        for x in (252,444):
            with beside(s*x,0,0,-1):
                solid(ccw([(-BACK,SHELF-3),(-front+4,SHELF-3),(-front+4,SHELF-34),(-BACK,SHELF-128)]),-1.6,1.6,dark,.6)
        for x in range(200,450,26):
            rivet(s*x,front-9,SHELF,2.8,dark_pale if x%4 else bared,1.5,8)
        unit(s*346,-520,118,96,72,'AIR DATA' if s > 0 else 'SEAT ADAPTER',s)
        unit(s*226,-516,98,104,112,'FLIGHT TEST' if s > 0 else 'INTERCOM',s+3)
        # Leads that drop over the edge of the shelf and go down behind the seat.
        for k,(r,coat) in enumerate(((5.6,rubber),(4.4,cable),(3.6,cable_olive),(5,cable_grey))):
            x = s*(318+k*17)
            tube(arc([(x,-470,SHELF+26),(x+s*2,-449,SHELF+21),(x+s*3,front+9+k,SHELF-6),(x-s*4,front+3,SHELF-44),(x-s*6,-476,SHELF-110),(x-s*(10-k*3),BACK+26+k*2,-640),(x-s*4,BACK+24+k*2,-760),(x,BACK+22+k*2,-1090)],6),r,coat,9)
        with ahead(s*338,BACK,-700):
            solid(ccw(pill(0,0,86,13,3,2)),30,33,cast_low,.8)
            for u in (-37,37):
                hexbolt(u,0,3.2,33); box(u,0,31,9,9,30,cast_low)


def unit(x, y, w, d, h, title, seed):
    """Black box with a handle, plugs and its plate, seen from the front and from above."""
    with local(x,y,SHELF):
        body = ccw(pill(0,0,w,d,5,3))
        loft([[(a,b,z) for a,b in pts] for pts,z in ((body,4),(body,h-3),(inset(body,2.4),h))],black,False)
        solid(ccw(pill(0,0,w+12,d+8,3,2)),.2,4,cast_low,1)
        for a in (-1,1):
            for b in (-1,1):
                fast(a*(w/2-8),b*(d/2-8),3,h,black,cast_grey)
        for k in range(6): # Cooling fins on top.
            box(0,-d/2+20+k*(d-40)/5,h+3,w-34,3,4,black_pale,.8)
        chips(inset(body,2.6),h,20,cast_low,(.4,1.2),(3,20))
        with ahead(0,d/2,h/2):
            solid(ccw(pill(0,h*.2,w*.62,19,2,2)),-.6,1,card_,.2)
            say(0,h*.2+4,title,4.6 if len(title) < 10 else 3.8,1.3,plate); say(0,h*.2-4,'S/N %04d' % (212+int(abs(x))*7%900),3,1.3,plate)
            for u in (-w/2+8,w/2-8):
                for v in (-h/2+12,h/2-8):
                    fast(u,v,2.8,0,black,cast_grey)
            tube(bent([(-w*.3,-h*.12,0),(-w*.3,-h*.12,17),(w*.3,-h*.12,17),(w*.3,-h*.12,0)],8,4),2.8,fitting,9)
            for u,r in ((-w*.24,9),(w*.02,7.4),(w*.25,9)):
                v = -h/2+17
                turned(u,v,[(r+3,0),(r+3,3),(r,4),(r,13),(r-2,15)],cast_grey,20); cap(u,v,15,r-2,rubber,14)


def rails():
    """The two rails of the seat, the gun between them, and what else climbs up the wall."""
    with on_back():
        for s in (-1,1):
            solid(ccw(pill(s*116,40,38,1130,2,2)),-128,-102,cast_low,2)
            solid(ccw(pill(s*116,40,16,1130,2,2)),-103,-96,fitting,.8)
        with local(0,0,-122), local(0,0,0,-tau/4,'X'):
            turned(0,0,[(34,-540),(34,420),(30,430),(30,560),(12,570)],casting,26)
    # Bottle on its side at the foot of the wall, and lines.
    for s in (-1,1):
        x = s*470
        with local(x,BACK+44,0):
            r = 27
            turned(0,0,[(r*.3,-846),(r*.8,-842),(r,-826),(r,-676),(r*.86,-660),(r*.45,-650),(r*.4,-636)],bottle if s > 0 else cast_low,30)
            for z in (-802,-700):
                turned(0,0,[(r+.3,z-8),(r+2.2,z-7),(r+2.2,z+7),(r+.3,z+8)],black_pale,30); box(0,r+6,z+5,16,10,10,fitting,1.4)
            turned(0,0,[(11,-638),(14,-636),(14,-622),(10,-620),(6,-612)],brass,6); cap(0,0,-612,6,brass,12)
        with ahead(x,BACK+44+r+.8,-750):
            solid(ccw(pill(0,0,26,62,1,2)),-1.6,.2,card_,.1)
            with local(0,0,.2,tau/4):
                say(0,4,'NITROGEN' if s < 0 else 'OXYGEN',6,.3,plate); say(0,-6,'3000 PSI',4,.3,plate)
        tube(arc([(x,BACK+44,-616),(x,BACK+42,-596),(x-s*16,BACK+36,-574),(x-s*50,BACK+30,-570),(x-s*70,BACK+26,-600),(x-s*72,BACK+22,-700),(x-s*72,BACK+22,-1090)],6),4,steel,9)
        # Conduit that follows the crown inside its rivets, held by clips.
        run = [(s*(ROOM-62-k*13)*sin(t),HUB+(ROOM-62-k*13)*cos(t)) for k in (0,) for t in [radians(12+i*5.4) for i in range(12)]]
        for k,(r,coat) in enumerate(((5,cable),(3.6,cable_olive),(4.2,rubber))):
            pts = []
            for i,(u,w) in enumerate(run):
                m = Vector((u,0,w-HUB)).normalized()
                pts.append(Vector((u,BACK+27+k*1.5+1.5*sin(i+k),w))-m*(k*11))
            end = pts[-1]
            pts += [Vector((end.x-s*4,BACK+30,end.z-40)),Vector((end.x-s*14,BACK+30,-660)),Vector((end.x-s*16,BACK+26,-880))]
            tube(arc(pts,4),r,coat,9)
        for i in (2,5,8,10):
            u, w = run[i]
            m = Vector((u,0,w-HUB)).normalized()
            with laid(Vector((u,BACK,w))-m*11,(-m.z,0,m.x),m):
                solid(ccw(pill(0,0,11,46,3,2)),33,35.6,cast_grey,.7)
                for v in (-20,20):
                    box(0,v,34,9,6,34,cast_grey); hexbolt(0,v,2.8,35.6)
        # Small junction box and a warning plate in the corner beside the head.
        with ahead(s*404,BACK,-566):
            solid(ccw(pill(0,0,64,58,4,3)),-1,24,black,2.4)
            for u in (-25,25):
                for v in (-22,22):
                    fast(u,v,3,24,black,cast_grey)
            solid(ccw(pill(0,4,40,20,1.6,2)),23.6,24.8,tag_red if s < 0 else card_,.2)
            say(0,8,'DANGER' if s < 0 else 'JUNCTION',4,25,ink if s < 0 else plate); say(0,0,'115 V AC' if s < 0 else 'BOX  J-14',4,25,ink if s < 0 else plate)


for draw in (floor_,wells,pedals,pan,arming_lever,pan_left,pan_right,cushion_,back,headrest,beside_back,shoulder_straps,lap_belts,bulkhead_,shelf,rails):
    first = len(faces)
    draw()
    parts.append((draw.__name__,first,len(faces)))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
for axis,far in zip('XYZ',range(3)):
    print('# %s: %.0f to %.0f' % (axis,min(v[far] for v in vertices),max(v[far] for v in vertices)))
build('Widow seat', str(Path(__file__).with_suffix('.glb')), 'Widow', lit=True)

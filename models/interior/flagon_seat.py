"""Su-15TM ejection seat and what is around it: the floor, the rudder pedals, the space under the
instrument panel and the bulkheads in front and behind.

Run from repo root in Blender. Dimensions are those of tray_kit.py. Places were measured by fitting
five photographs of the real cockpit together; see `HEAD` for the one that depends on the view.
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

for coat,rgb in [(shell,'52757e'),(rail,'3a3f42'),(rim,'6a6f6e'),(plate,'2b2d2f'),(rubber,'242526'),(nickel,'bdbdb8'),(ink,'e6e5da'),(red,'a8241c'),(safety,'d2a021')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'b4b5b1', .5, .38)
shroud = paint('Shroud', '141617', .02, .95, .02)
# Turquoise enamel, from fresh to worn through.
turq_deep = paint('Cockpit enamel', '4e707a', .1, .55)
turq_pale = paint('Cockpit enamel', '587c86', .1, .55)
primer = paint('Primer', 'a3b39c', .1, .7)
primer_low = paint('Primer', '7f9c86', .1, .7)
slate = paint('Scuffs', '3a444b', .3, .55)
bared = paint('Scuffs', '8d938f', .45, .45)
soil = paint('Scuffs', '5a5a4f', .04, .92)
soil_low = paint('Scuffs', '524f43', .04, .95)
soil_blue = paint('Scuffs', '4e6669', .06, .85)
moss = paint('Cadmium', '3b5a3d', .1, .6)
# Grey-green enamel of the seat.
sage = paint('Side panels', '6b7d76', .12, .6)
sage_pale = paint('Side panels', '788b83', .12, .55)
sage_deep = paint('Side panels', '596a63', .12, .65)
# Castings.
green = paint('Cadmium', '4b6a45', .1, .45)
green_pale = paint('Cadmium', '5f7f56', .1, .42)
green_deep = paint('Cadmium', '3a5636', .1, .5)
tread = paint('Cadmium', '6f8f6b', .3, .42)
tread_pale = paint('Cadmium', '9ab596', .4, .36)
red_deep = paint('Guards', '8a1c17', .1, .5)
cream = paint('Primer', 'aaa988', .1, .6)
# Leather.
black = paint('Leather', '222324', .02, .42)
black_pale = paint('Leather', '2d2e30', .02, .45)
black_rub = paint('Leather', '45433f', .02, .7)
black_bare = paint('Leather', '6b645a', .0, .9)
shoe_strap = paint('Leather', '342a25', .02, .6)
crackle = paint('Trim', '6a655c', .0, .9)
brown = paint('Padding', '3e3027', .02, .55)
brown_deep = paint('Padding', '372922', .02, .6)
brown_mid = paint('Padding', '44352a', .02, .55)
brown_worn = paint('Padding', '6b4f42', .02, .75)
brown_bare = paint('Padding', 'a58266', .0, .9)
head = paint('Head pads', '47382e', .02, .5)
head_pale = paint('Head pads', '4d3d32', .02, .5)
head_deep = paint('Head pads', '43342b', .02, .55)
head_worn = paint('Head pads', '7d6455', .02, .7)
thread = paint('Trim', 'b3967a', .0, .9)
thread_low = paint('Trim', '8d6d57', .0, .9)
fray = paint('Trim', 'ad8e6d', .0, .95)
# Cloth.
belt = paint('Canvas seal', '6d6353', .0, .85)
belt_pale = paint('Canvas seal', '716757', .0, .85)
belt_dark = paint('Canvas seal', '695f50', .0, .88)
belt_thread = paint('Trim', '94897a', .0, .9)
khaki = paint('Boot cloth', '7a6a4e', .0, .95)
khaki_low = paint('Boot cloth', '746549', .0, .95)
cable = paint('Braided sleeve', '2d3a40', .0, .8)
olive_sleeve = paint('Braided sleeve', '4c5a38', .0, .85)
tan_sleeve = paint('Braided sleeve', '7b6647', .0, .85)
blue_line = paint('Braided sleeve', '4b7482', .05, .6)
# Metal and black parts.
casting = paint('Seat castings', '3a3e40', .3, .55)
cast_grey = paint('Phosphate', '8a908f', .3, .5)
cast_low = paint('Phosphate', '5f6564', .25, .6)
gloss = paint('Powder coat', '232526', .05, .4)
fitting = paint('Brushed steel', '9a9d99', .5, .4)
brass = paint('Brass', '9a7b3f', .6, .35)
brass_low = paint('Brass', '7a6238', .5, .45)
bakelite = paint('Bakelite', '1d1b1a', .05, .35)
mat_ = paint('Instrument rubber', '3b3b3a', .02, .9)
mat_pale = paint('Instrument rubber', '474643', .02, .9)
dial = paint('Instrument dial', 'd9cda8', .0, .7)
# Walls in the dark.
wall = paint('Inner wall', '2f4140', .1, .75)
wall_pale = paint('Inner wall', '364a48', .1, .7)
wall_deep = paint('Inner wall', '2a3b3a', .1, .8)
wall_worn = paint('Inner wall', '4b605b', .12, .65)
hoop = paint('Bow enamel', '1f2422', .2, .5)
hoop_worn = paint('Bow enamel', '4a5550', .25, .5)
bottle = paint('Olive drab', '4d5a3c', .1, .5)
tag_red = paint('Unlit red', '8e3a30', .05, .6)

FLOOR, FRONT, BACK = -900, 960, -520
HEAD = -290 # Front edge of the headrest. The photographs give -290 to -330; the parts behind it follow.
dice = Random(15)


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


def cord(outline, height, r, coat):
    """Piping along an outline."""
    run = [Vector((x,y,height(x,y))) for x,y in outline]
    tube(run+run[:1],r,coat,7)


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


def rope(points, r, coat, n=5):
    """Steel cable: strands that turn about its middle."""
    run, marks = arc([Vector(p) for p in points],n), [0]
    tube(run,r*.8,casting,7)
    for a,b in zip(run,run[1:]):
        marks.append(marks[-1]+(b-a).length)
    k, count, u, lines = 0, max(4,round(marks[-1]/4.6)), None, [[],[],[]]
    for i in range(count+1):
        s = marks[-1]*i/count
        while k < len(run)-2 and marks[k+1] < s:
            k += 1
        p = run[k].lerp(run[k+1],(s-marks[k])/max(1e-6,marks[k+1]-marks[k]))
        d = (run[min(k+2,len(run)-1)]-run[max(k-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        for j,line in enumerate(lines):
            a = s/(r*7)*tau+j*tau/3
            line.append(p+(u*cos(a)+v*sin(a))*r*.52)
    for line in lines:
        tube(line,r*.5,coat,4)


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


# Panel and consoles of the other scripts, drawn 20 to 30 mm behind their faces: they hide what lies beyond.
SCREENS = [(-460,625,-535),(530,625,-535),(530,625,-60),(-460,625,-60)]
for x0,x1 in ((-440,-318),(308,440)):
    SCREENS += [(x0,-420,-668),(x1,-420,-668),(x1,320,-668),(x0,320,-668)]
for x in (-318,308):
    SCREENS += [(x,-420,-668),(x,320,-668),(x,320,-890),(x,-420,-890)]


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
        middle = sum(pts,Vector())/len(pts)
        facing = [e for e in eyes if n.dot((e-middle).normalized()) > -.06]
        if facing and area > keep*2 or facing and max((p-q).length for p,q in zip(pts,pts[1:]+pts[:1])) > 36:
            return True # Too long to judge by a few points.
        spots = [middle+n*.05]+[middle.lerp(p,.94)+n*.05 for p in pts[::max(1,len(pts)//4)]]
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


# --- Floor -----------------------------------------------------------------------------------------------------
def floor_():
    outline = [(-464,-536),(464,-536),(464,290),(512,300),(512,FRONT+16),(-512,FRONT+16),(-512,300),(-464,290)]
    plank([(x,y,FLOOR-1.5) for x,y in outline],turq_deep)
    # Bare floor behind the heels: blue under trodden earth.
    def trodden(x, y, d):
        return .78+.35*fbm(x,y,.012,3)+.75*fbm(x*1.8,y*.55,.06,9,4)-.75*exp(-d/10)+.2*exp(-((y-352)/50)**2)
    for x0,x1 in ((-297,-115),(93,291)):
        patched([(x0,250),(x1,250),(x1,500),(x0,500)],trodden,(shell,soil_blue,soil,soil_low),(.12,.42,1.5),8.6,lambda x,y: (x,y,FLOOR))
    patched([(-109,250),(87,250),(87,500),(-109,500)],lambda x,y,d: trodden(x,y,d)+.12,(soil_blue,soil,soil_low),(.42,1.5),11,lambda x,y: (x,y,FLOOR))
    patched([(-420,502),(420,502),(420,FRONT-1),(-420,FRONT-1)],lambda x,y,d: fbm(x,y,.012,17),(shell,soil_blue),(.4,),24,lambda x,y: (x,y,FLOOR))
    for s,x0,x1 in ((-1,-292,-186),(1,118,258)):
        # Plate on which the shoes slide: worn through to the primer and the dark metal.
        streak = -207 if s < 0 else 139
        def slid(x, y, d):
            drift = 1.15*exp(-((x-streak-9*sin(y*.021))/17)**2-((y-628)/86)**2)
            lip = 1.05*exp(-((x-(-226 if s < 0 else 190))/34)**2-((y-516)/24)**2)
            return drift+lip+.52*fbm(x,y,.02,s*5)+.42*fbm(x,y,.075,s*8)+.55*exp(-d/4)
        outline = ccw([(x0,501),(x1,501),(x1+4,830),(x0-6,830)])
        solid(outline,FLOOR-1,FLOOR+6,turq_deep,.8)
        patched(inset(outline,.8),slid,(shell,turq_pale,primer_low,primer,bared,slate),(.5,.66,.74,1.18,1.3),8.4,lambda x,y: (x,y,FLOOR+6.4))
        worn([(x0+2,500.6,FLOOR+5.6),(x1-2,500.6,FLOOR+5.6)],30,steel,(.4,1.1),(3,34))
        for x in (x0+10,x1-10):
            for y in (512,590,668,746):
                fast(x,y,3,FLOOR+6.4,turq_deep,bared)
        # Ribbed pad under the heel.
        cx = -191 if s < 0 else 152
        with local(cx,438,FLOOR):
            solid(ccw(pill(0,0,126,110,3,2)),-1,5.4,mat_,1)
            for i in range(18):
                for j in range(13):
                    u, v = -57.4+i*6.75, -48+j*8
                    used = noise.noise(Vector((u*.035,v*.04,s*3)))+dice.gauss(0,.12) > .22
                    first = len(vertices)
                    for k,h in ((1,5.2),(.72,8.2)):
                        vertices.extend(frame_() @ Vector((u+a*2.6*k,v+b*3.1*k,h)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
                    for a in range(4):
                        b = (a+1)%4
                        face((first+a,first+b,first+4+b,first+4+a),mat_)
                    face(range(first+4,first+8),mat_pale if used else mat_)
            chips(pill(0,0,124,108,3,2),5.5,16,cast_low,(.3,.9),(3,20))
        # Frame in front of the pad, with its opening.
        solid(ccw(pill(cx,497,128,9,2,2)),FLOOR-1,FLOOR+3,soil_blue,.6)
        # Grit in the corners.
        for _ in range(60):
            x, y = dice.gauss(cx+s*20,48), dice.uniform(266,372)
            if (x0 if s < 0 else 96) < x < (-118 if s < 0 else 284):
                with local(x,y,FLOOR+.35,dice.uniform(0,6)):
                    cap(0,0,0,.5+1.6*dice.random()**2,dice.choice((soil,soil_low,bared)),5)
    # Two upright guides at the sides of the stick.
    for x in (-112,90):
        carved([(262,FLOOR-1),(488,FLOOR-1),(500,FLOOR+10),(500,FLOOR+44),(488,FLOOR+56),(262,FLOOR+56)],x-2.6,x+2.6,chipped(.022,x*.1,1.1,5,.0),(shell,primer,bared),(.74,1.12),12,turq_pale,.8)
        worn([(x,262,FLOOR+56),(x,488,FLOOR+56),(x,500,FLOOR+44)],44,steel,(.4,1.1),(3,36))
    # A spill of green paint beside the left plate, as mechanics leave it.
    blob = [(-152+27*cos(a)*(1+.5*noise.noise(Vector((cos(a)*2,sin(a)*2,1)))+.5*noise.noise(Vector((cos(a)*7,sin(a)*7,3)))),606+88*sin(a)*(1+.3*noise.noise(Vector((cos(a)*3,sin(a)*3,4)))+.2*noise.noise(Vector((cos(a)*9,sin(a)*9,6))))) for a in [i*tau/60 for i in range(60)]]
    patched(blob,lambda x,y,d: fbm(x,y,.05,2)-.5*exp(-d/5),(moss,green_deep),(.1,),7,lambda x,y: (x,y,FLOOR+.5))


def middle():
    """What lies between the feet before the stick: tubes, a small transformer and a brass rocker."""
    solid(ccw(pill(-9,770,172,372,6,3)),FLOOR-1,FLOOR+16,sage_deep,2)
    for y in (600,680,760,840,930):
        for x in (-86,68):
            hexbolt(x,y,3.4,FLOOR+16,sage_pale)
    for k,(r,coat,x) in enumerate(((6,blue_line,-93),(4.6,blue_line,-80),(3.4,cable,-70))):
        run = [(x,256,FLOOR+14+k*3),(x+2,380,FLOOR+15+k*3),(x-2,470,FLOOR+17+k*2),(x+4,560,FLOOR+30),(x+3,700,FLOOR+28),(x,FRONT-6,FLOOR+44)]
        tube(arc(run,5),r,coat,10)
        if k < 2:
            collar((x-1,430+k*24,FLOOR+16+k*3),(x-1,470+k*24,FLOOR+17+k*3),((0,7,r+2.6,fitting),(7,17,r+4,cast_low),(17,24,r+2.6,fitting)))
    tube(arc([(78,300,FLOOR+10),(76,430,FLOOR+12),(70,500,FLOOR+18),(94,560,FLOOR+24)],5),3.6,cable,8)
    # Cast box with fins and a round sector.
    with local(0,498,FLOOR):
        loft([[(x*k,y*k,z) for x,y in ccw(pill(0,0,112,86,9,4))] for z,k in ((0,1.02),(8,1),(84,.95),(90,.9),(92,.82))],cast_grey,False)
        with aft(0,-42.4,40):
            for i in range(7):
                box(0,-14+i*5.4,2.4,62,2.2,3,cast_low,.6)
            say(30,34,'20 С',9,.8,plate)
            for u in (-46,46):
                for v in (-28,40):
                    rivet(u,v,-.4,3,fitting,1.6,8)
        with aft(-6,-16,92):
            sector = [(30*cos(a),30*sin(a)*.95) for a in [i*tau/2/14 for i in range(15)]]
            solid(ccw(sector+[(-30,-6),(30,-6)]),-5,5,cast_grey,1.4)
            turned(0,10,[(14,5),(13,7),(9,7.4),(8,5.6)],cast_low,24); cap(0,10,5.7,8,cast_low,18)
        turned(30,-22,[(7,91),(7,96),(5.6,98)],brass_low,14); cap(30,-22,98,5.6,brass_low,14)
    # Rocker of the rudder linkage.
    with local(92,592,FLOOR+20,.9):
        body = ccw([(x,y) for x,y in rounded([(-70,-15),(20,-24),(58,-26),(66,0),(58,26),(20,24),(-70,15)],14,5)])
        solid(body,-8,16,brass,4)
        solid(ccw(pill(-14,0,58,20,8,4)),15,16.6,brass_low,.4)
        turned(42,0,[(20,16),(19.4,18),(17,18.6)],casting,28); cap(42,0,18,17,cast_low,24)
        cap(-54,0,16.6,8,casting,12)
        tube(arc([(-10,0,17),(-6,-10,34),(10,-40,30),(26,-70,12)],5),3,steel,8)
        with local(-14,0,16.8):
            patched([(-15,-8),(14,-6),(16,6),(-12,8)],lambda x,y,d: fbm(x,y,.12,4),(red_deep,red),(0,),4)


def canopy_cloth():
    """Khaki cover drawn along the inner side of the right wall."""
    def hang(u, t):
        y = -u
        deep = (1-t)**.8
        fold = 5.5*sin(y*.24+2.6*noise.noise(Vector((y*.03,t*2,2))))+7*noise.noise(Vector((y*.045,t*1.7,8)))
        return (241.4-9*sin(min(1,(1-t)*1.25)*pi/2)-20*deep*sin(deep*pi*.8)-fold*(.25+.75*deep),y,-764-120*(1-t)-6*sin(y*.05))
    cloth_grid(hang)
    tube([(238,302+i*7.4,-763.4-2.2*sin((302+i*7.4)*.05*1)+1.4*sin(i*1.9)) for i in range(21)],2.8,khaki,7)


def cloth_grid(hang, n=46, m=11):
    first = len(vertices)
    for j in range(m+1):
        for i in range(n+1):
            vertices.append(frame_() @ Vector(hang(-450+148*i/n,1-j/m)))
    for j in range(m):
        for i in range(n):
            a = first+j*(n+1)+i
            tone = khaki_low if noise.noise(Vector((i*.16,j*.3,4))) < -.08 else khaki
            face((a,a+n+1,a+n+2,a+1),tone,True)


# --- Pan with the firing handles -----------------------------------------------------------------------------------
SIDE = 245
WALL = [(474,FLOOR-1),(468,-812),(452,-790),(352,-624),(338,-606),(327,-605),(320,-640),(303,-684),(276,-716),(248,-726),(222,-719),(150,-670),(116,-652),(96,-656),(70,-668),(40,-652),(30,-613),(-64,-609),(-92,-600),(-150,-592),(-196,-572),(-250,-530),(-300,-530),(-300,FLOOR-1)]


def pan_wear(s):
    def wear(y, z, d):
        value = .5*fbm(y,z,.017,s*4+6)+.35*fbm(y,z,.06,s*6)+.75*exp(-d/4.5)*(.6+noise.noise(Vector((y*.05,z*.05,s))))
        if s > 0: # Where the harness rubbed the right side down to the metal.
            q = ((y+138)/64)**2+((z+650)/38)**2
            value += 1.7*exp(-q*q)
        return value+.5*exp(-((y-40)/60)**2-((z+640)/30)**2)
    return wear


def pan():
    """Blue shells beside the thighs with their red handles."""
    coats, levels = (shell,turq_pale,primer_low,primer,moss,slate), (.4,.62,.8,.92,1.08)
    for s in (-1,1):
        carved(rounded(WALL,7,3),s*SIDE-3.4,s*SIDE+3.4,pan_wear(s),coats,levels,13,turq_pale,1,coarse=s)
        edge = [Vector((s*SIDE,y,z)) for y,z in ((470,-815),(352,-624),(338,-606))]
        worn([p+Vector((dice.uniform(-2,2),0,0)) for p in edge],40,steel,(.4,1),(4,40))
        worn([(s*SIDE,-66,-608.4),(s*SIDE,-92,-599.4),(s*SIDE,-150,-591.4),(s*SIDE,-196,-571.4)],20,bared,(.3,.9),(4,30))
        for y,z in ((440,-840),(440,-760),(380,-700),(210,-740),(120,-690),(0,-660),(-40,-640),(-240,-620),(-210,-580)):
            for side in (-1,1):
                with beside(s*SIDE+side*3.4,y,z,side):
                    fast(0,0,3,0,turq_deep,bared)
        # Steel lip where the handle rests.
        with local(s*SIDE,0,0):
            carved([(334,-606),(320,-606),(316,-632),(323,-640),(332,-622)],-12,12,chipped(.09,s,1,4),(cream,cast_grey,steel),(.1,.5),6,steel,1.4)
        # Lugs of the pan at the front corners of the cushion.
        with local(s*212,281,-774,-s*.35):
            solid(ccw(pill(0,0,56,30,13,5)),-9,4,shell,2)
            turned(s*-10,0,[(9.6,4),(9.6,5.4),(6.4,5.4),(6.4,2)],bared,20); cap(s*-10,0,2.4,6.4,shroud,14)
            chips(pill(0,0,52,26,11,5),4,10,primer,(.4,1),(3,14))
        # Guard beside the shin: a black blade on a steel hinge.
        carved(rounded([(442,-806),(456,-808),(476,-628),(472,-614),(462,-618)],3,3),s*220-8,s*220+8,chipped(.06,s*2,1,4),(gloss,casting,bared),(.35,.95),7,gloss,1.6)
        worn([(s*212.4,444,-790),(s*212.4,464,-620)],26,steel,(.3,.8),(3,24))
        rod((s*206,450,-806),(s*241,450,-806),6.4,fitting,14)
        box(s*224,452,-800,26,26,24,cast_low,3)
        with beside(s*210.8,452,-812,-s):
            hexbolt(0,0,3.6,0)
        handle(s)
    # Floor of the pan and its front board.
    quad([(-243,-262,-806),(243,-262,-806),(243,264,-806),(-243,264,-806)],soil_blue,(0,0,1))
    with ahead(0,263,0):
        patched([(-242,FLOOR-1),(242,FLOOR-1),(242,-778),(-242,-778)],chipped(.014,31,.8,8),(shell,soil_blue,soil),(.4,.8),13,flat=True)
        for u in (-190,-64,64,190):
            for v in (-885,-800):
                fast(u,v,3.4,.4,turq_deep,bared)
    # Hole in the right shell, its rubber torn.
    with beside(SIDE-3.5,-196,-690,-1):
        ring_ = [(k*cos(a),.86*k*sin(a)) for a,k in [(i*tau/28,31+3*noise.noise(Vector((i*.9,2,2)))) for i in range(28)]]
        hoop_solid(ccw([(x*1.13,y*1.13) for x,y in ring_]),ccw(ring_),3.4,rubber,1.2)
        solid(ccw(ring_),0,.8,shroud,.2)


def handle(s):
    """Red firing handle: a ribbed grip above a trigger, cream paint near its pivot, a black sector."""
    paints = (red_deep,red,cream,bared)
    def used(y, z, d):
        return .42*fbm(y,z,.035,s*9)+.55*fbm(y,z,.12,s*3)+1.1*exp(-d/3.2)*(.55+noise.noise(Vector((y*.07,z*.07,s*7))))+1.6/(1+exp((y-126-7*noise.noise(Vector((z*.12,3,s))))/2.2))
    with local(s*SIDE,0,0):
        bar = rounded([(321,-601),(322,-616),(314,-637),(236,-643),(172,-645),(140,-655),(112,-651),(74,-640),(74,-606),(306,-599)],5,3)
        carved(bar,-11.4,11.4,used,paints,(-.4,.5,1.45),6,red,2)
        trigger = rounded([(314,-634),(303,-682),(280,-716),(262,-710),(272,-684),(286,-644)],3,3)
        carved(trigger,-13,13,lambda y,z,d: used(y,z,d)-.1,paints[1:3],(.76,),8,red,1.6)
        # Web below the grip: worn grey inside a red frame, ribbed toward the thigh.
        web_ = rounded([(290,-641),(276,-686),(262,-706),(216,-684),(146,-654),(170,-642)],3,3)
        carved(web_,-6,6,lambda y,z,d: 1.5-d*.11+.5*fbm(y,z,.06,s*5),(slate,bared,red_deep,red),(.2,.55,.95),8,red_deep,1)
        with beside(-s*6.2,0,0,-s):
            for i in range(8):
                y = 266-i*11.4
                low = -688+i*4.6 if y < 262 else -676
                stroke(-s*y,-650,-s*(y+4),low,1.2,2.6,gloss)
        # Top of the grip.
        def top(x, y, d):
            return used(y,0,99)+1.1*exp(-d/1.9)*(.35+noise.noise(Vector((y*.09,x*.2,s*2))))
        patched([(-9.2,78),(9.2,78),(9.2,302),(-9.2,302)],top,paints,(-.4,.55,1.45),4.2,lambda x,y: (x,y,-598.4-(306-y)*.0302))
        with laid((0,306,-598),(1,0,0),(0,1,.0302)):
            for i in range(21): # Teeth on both sides of the finger ridge.
                y = -10-i*5.5
                for e in (-1,1):
                    first = len(vertices)
                    for k,h in ((1,-.4),(.7,3.2)):
                        vertices.extend(frame_() @ Vector((e*7.6+a*3.4*k,y+b*1.7*k,h)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
                    coat = cream if dice.random() < .16 else red
                    for a in range(4):
                        b = (a+1)%4
                        face((first+a,first+b,first+4+b,first+4+a),red_deep)
                    face(range(first+4,first+8),coat)
            ridge = lambda k: ccw(pill(0,-66,7.4*k,122-7.4*(1-k),3.6*k,4))
            loft([[(x,y,z) for x,y in ridge(k)] for k,z in ((1,-1),(1,4.6),(.84,6.8),(.5,8))],red)
            for y,l in ((-30,34),(-72,30),(-108,22)):
                solid(ccw(pill(.2,y,2.4,l,1.2,3)),7.6,8.4,steel,.3)
        worn([(-11.2,306,-601),(-11.2,130,-606)],30,cream,(.3,.8),(2,16)); worn([(11.2,306,-601),(11.2,130,-606)],30,cream,(.3,.8),(2,16))
        # Sector and shaft of the pivot, on the inner side and beyond the shell.
        with beside(-s*12.4,62,-622,-s):
            arc_ = [(s*60*cos(a),60*sin(a)) for a in [-pi/2+i*(pi/2+.12)/12 for i in range(13)]]
            sector = ccw([(-s*18,18),(-s*18,-58)]+arc_+[(s*56,18)])
            holed(sector,[[(13*cos(i*tau/20),13*sin(i*tau/20)) for i in range(20)]],gloss,3,6)
            cap(0,0,-1,13,fitting,20)
            stroke(-13,-1,13,-1,-.6,9,shroud)
            for a in (-1.36,-.86,-.36):
                fast(s*51*cos(a),51*sin(a),3.2,3,gloss,cast_low)
            for i in range(12): # Raised rim along the arc.
                (x0,y0), (x1,y1) = arc_[i], arc_[i+1]
                k = .72
                quad([(x0,y0,4.6),(x1,y1,4.6),(x1*k,y1*k,4.6),(x0*k,y0*k,4.6)],casting,(0,0,1))
                quad([(x0*k,y0*k,4.6),(x1*k,y1*k,4.6),(x1*k,y1*k,3),(x0*k,y0*k,3)],casting,(-x0,-y0,0))
        rod((s*4,62,-622),(s*32,62,-622),15,casting,24)
        rod((s*32,62,-622),(s*35,62,-622),12,cast_low,20)
        # Block behind the pivot, rubbed to the metal.
        block = rounded([(58,-601),(58,-613),(-20,-616),(-66,-611),(-70,-606),(-30,-600)],2,2)
        carved(block,-8.6,8.6,lambda y,z,d: .3+fbm(y,z,.05,s*3),(turq_pale,primer,bared,steel),(.0,.3,.6),7,bared,1)
        patched([(-7.4,-26),(7.4,-26),(7.4,56),(-7.4,56)],lambda x,y,d: .1+.8*fbm(x,y,.05,s*11)+.6*exp(-d/2.4),(turq_pale,primer,bared,steel),(-.1,.3,.62),4.6,lambda x,y: (x,y,-600.4+(y+30)*-.011))
        with beside(0,0,0,1): # Bent end of the block.
            solid(ccw(pill(-46,-604.8,44,5,2,2)),-6,6,turq_pale,1)


def beside_pan():
    """Yellow lever of the emergency release on the right; the lever block and its hoses on the left."""
    with laid((267,142,-634),(-.12,1,.03),(-1,-.12,.0)):
        shape = ccw(rounded([(-66,-6.4),(66,-5.2),(68,0),(66,5.2),(-66,6.4),(-70,0)],2.4,3))
        solid(shape,-9,0,safety,1)
        patched(inset(shape,1),lambda x,y,d: .5*fbm(x,y,.07,3)+.9*exp(-d/2)*(.5+noise.noise(Vector((x*.1,y*.1,3)))),(safety,cream,bared),(.42,.8),3.6,lambda x,y: (x,y,.4))
        with local(8,0,.9):
            solid(ccw(pill(0,0,112,8,1,2)),-.3,.2,ink,.1)
            say(0,.2,'АВАРИЙНАЯ ОТЦЕПКА ОТ КРЕСЛА',4.3,.6,plate)
        turned(-62,0,[(3.4,.6),(3.2,1.8),(2.4,2)],cast_low,14); cap(-62,0,1.9,2.4,shroud,10)
    rod((258,74,-640),(276,74,-640),8,cast_low,18)
    box(267,66,-648,14,26,60,turq_deep,2)
    # Holed channel and the block of the hoses.
    x = -268
    holes = [[(q+r*cos(i*tau/18),r*sin(i*tau/18)) for i in range(18)] for q,r in ((-52,9),(-24,10.4),(2,7.6),(24,7.6))]+[pill(52,0,22,18,3,3)]
    with laid((x,50,-646),(0,-1,0),(1,0,0)):
        holed(ccw(pill(0,0,142,28,3,3)),holes,cast_grey,0,4,cast_low)
        solid(ccw(pill(0,0,140,26,3,3)),-24,-20,shroud,.4)
        for u in (-67,67):
            fast(u,8,2.4,0)
        chips(pill(0,0,138,24,3,3),0,16,steel,(.3,.8),(2,16))
    for k,(px,r,coat) in enumerate(((-256.4,5.8,tan_sleeve),(-268.8,6.4,tan_sleeve),(-281,5.6,olive_sleeve))):
        run = [(px,40-k*6,-700),(px-1,8,-684),(px,-28,-662),(px+1,-70,-640),(px,-108,-622)]
        corrugated(run,r,coat,6,4.4,12)
        collar((px,-104,-624),(px,-128,-613),((-4-k*1.5,8+k*1.5,r+.3,rubber),(8+k*1.5,22,r+.1,fitting)))
    with laid((-268,-142,-604),(1,.0,0),(0,.90,-.42)):
        solid(ccw(pill(0,0,40,48,5,3)),-14,6,cast_grey,2)
        for u,v,r in ((-10,12,6.6),(8,13,7.6),(-9,-9,7.2),(10,-9,5.6)):
            turned(u,v,[(r+2,6),(r+1.6,7.8),(r,7.8),(r-.4,4)],fitting,20); cap(u,v,4.6,r,shroud,16)
        solid(ccw(pill(0,-32,36,14,2,2)),-12,3,tag_red,1.2)
        rod((-14,24,-4),(14,24,-4),5,steel,14)
        chips(pill(0,0,36,44,4,3),6,14,steel,(.3,.8),(2,10))
    tube(arc([(-272,-160,-616),(-280,-230,-640),(-290,-320,-640),(-330,-430,-600),(-352,BACK+30,-520)],6),8,olive_sleeve,12)
    tube(arc([(-262,-164,-616),(-264,-240,-660),(-272,-340,-690),(-300,-440,-690),(-318,BACK+24,-640)],6),5,rubber,9)


# --- Cushion -------------------------------------------------------------------------------------------------------
def loop(points, n=7):
    """Smooth closed outline through a few places."""
    pts = [Vector((*p,0)) for p in points]
    run = arc(pts[-2:]+pts+pts[:2],n)[2*n:(2+len(pts))*n]
    return [(p.x,p.y) for p in run]


HALF = [(92,249),(152,231),(188,186),(205,110),(216,10),(226,-100),(234,-178),(222,-226),(176,-242)]
SEATING = ccw(loop([(0,252)]+HALF+[(0,-241)]+[(-x,y) for x,y in HALF[::-1]]))
seat_edge = border(SEATING)


def fold_lines():
    """Creases of the cover: they run from the button-like middle to the edges, a few across."""
    out = []
    for i in range(17):
        a, bend = i*tau/17+dice.uniform(-.16,.16), dice.uniform(-.55,.55)
        r0, r1 = dice.uniform(6,84), dice.uniform(120,238)
        pts = []
        for k in range(7):
            t = k/6
            r, b = r0+(r1-r0)*t, a+bend*t**1.5+.1*noise.noise(Vector((i*3.1,t*3,2)))
            pts.append((r*cos(b)*.95,8+r*sin(b)*1.06))
        out.append((pts,dice.uniform(6,12.5),dice.uniform(5.5,10.5)))
    for i in range(30):
        a, r = i*tau/30+dice.uniform(-.1,.1), dice.uniform(105,212)
        x, y, turn = r*cos(a)*.95, 8+r*sin(a)*1.05, a+pi/2+dice.uniform(-.8,.8)
        long = dice.uniform(30,76)
        pts = [(x+cos(turn+q*.5)*long*q,y+sin(turn+q*.5)*long*q) for q in (-1,-.5,0,.5,1)]
        out.append((pts,dice.uniform(3,7.5),dice.uniform(4.6,8.5)))
    return [([(*a,*b,j/(len(pts)-1),1/(len(pts)-1)) for j,(a,b) in enumerate(zip(pts,pts[1:]))],deep,wide,
        (min(p[0] for p in pts)-26,max(p[0] for p in pts)+26,min(p[1] for p in pts)-26,max(p[1] for p in pts)+26)) for pts,deep,wide in out]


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
        d, k = near**.5, sin(pi*min(1,max(0,at*.86+.14)))**.6
        total += k*deep*(-exp(-d/(wide*.62))+.55*exp(-((d-wide*1.7)/(wide*1.1))**2))
    return total


def cushion(x, y):
    key = (round(x,2),round(y,2))
    if key not in crumple:
        r = hypot(x,y-8)
        z = -748+y*.058+7*(1-exp(-(r/64)**2))-6*exp(-(r/26)**2)
        z += creased(x,y)+4.4*fbm(x,y,.0125,3,2)+1.5*(.4-abs(noise.noise(Vector((x*.03,y*.03,5)))))
        z -= 2.6*exp(-(abs(x-3*sin(y*.03))/3.2)**2)+2.6*exp(-(abs(y-8-3*sin(x*.028))/3.2)**2)
        d = max(0,seat_edge(x,y))
        base = -790+y*.03
        crumple[key] = base+(z-base)*(1-(1-min(1,d/40))**2.6)
    return crumple[key]


def rest(x, y):
    """Height of a strap that lies on the cushion: it spans the creases."""
    return max(cushion(x+r*cos(i*tau/8),y+r*sin(i*tau/8)) for r in (0,12,23) for i in range(8 if r else 1))+1.8


def cushion_():
    def rubbed(x, y, d):
        crest = cushion(x,y)-(cushion(x-9,y)+cushion(x+9,y)+cushion(x,y-9)+cushion(x,y+9))/4
        front = exp(-((y-262)/60)**2)
        return .36*fbm(x,y,.05,21)+.17*crest+.5*front*(.5+fbm(x,y,.09,4))+.6*exp(-d/11)*(.35+noise.noise(Vector((x*.05,y*.05,9))))
    patched(SEATING,rubbed,(black,black_pale,black_rub),(.42,1.2),7,lambda x,y: (x,y,cushion(x,y)))
    skirt(SEATING,cushion,26,black)
    cord(inset(SEATING,3)[::2],lambda x,y: cushion(x,y)+.4,2.4,black_pale)
    # The four pieces of the cover meet in a cross.
    for run in ([(3*sin(y*.03),y) for y in range(-228,236,7)],[(x,8+3*sin(x*.028)) for x in range(-205,206,7)]):
        tube([(x,y,cushion(x,y)+.1) for x,y in run],1.5,black_pale,6)
    # Dry cracks along the front and the seams.
    for _ in range(220):
        a = dice.gauss(2.35,.3) if dice.random() < .5 else dice.gauss(.8,.3) if dice.random() < .6 else dice.uniform(0,tau)
        x, y = 212*cos(a)*dice.uniform(.8,1.1), 8+238*sin(a)*dice.uniform(.8,1.06)
        turn = dice.uniform(0,pi)
        pts = [(x,y)]
        for _ in range(dice.randint(1,3)):
            turn += dice.uniform(-.9,.9); l = dice.uniform(2,6)
            pts.append((pts[-1][0]+l*cos(turn),pts[-1][1]+l*sin(turn)))
        if all(seat_edge(*p) > 9 for p in pts):
            for p,q in zip(pts,pts[1:]):
                a_, b_ = (Vector((*k,cushion(*k)+.35)) for k in (p,q))
                seam_dash(a_,b_,None,Vector((0,0,1)),dice.choice((crackle,black_bare,black_rub)),dice.uniform(.22,.5))
    # Crumbs that gather in the creases.
    for _ in range(70):
        legs, *_ = folds[dice.randrange(len(folds))]
        x, y = legs[dice.randrange(len(legs))][:2]
        x += dice.gauss(0,3); y += dice.gauss(0,3)
        if seat_edge(x,y) > 14:
            with local(x,y,cushion(x,y)+.5):
                cap(0,0,0,dice.uniform(.4,1),dice.choice((crackle,soil,black_bare)),5)


# --- Back ----------------------------------------------------------------------------------------------------------
LEAN = .3
AXIS_UP, OUT = Vector((0,-LEAN,1)).normalized(), Vector((0,1,LEAN)).normalized()
SCREWS = Vector((0,-308,-543))


def back_at(x, w, h=0):
    """Place on the leaning back: to the pilot's right, up along it, out of it."""
    return SCREWS+Vector((x,0,0))+AXIS_UP*w+OUT*h


def on_back(x=0, w=0, h=0):
    """Frame on the back; its first axis points to the pilot's left."""
    return laid(back_at(x,w,h),(-1,0,0),AXIS_UP)


PANEL = ccw(rounded([(-207,-242),(207,-242),(206,-80),(198,110),(184,262),(178,334),(-178,334),(-184,262),(-198,110),(-206,-80)],14,4))
panel_edge = border(PANEL)


def padded(u, w):
    d = max(0,panel_edge(u,w))
    h = 15*(1-(1-min(1,d/26))**2.5)+1.8*fbm(u,w,.009,5)+.5*fbm(u,w,.05,8)
    h -= 1.9*exp(-((d-15)/2.2)**2)+1.6*exp(-((w-238)/2.4)**2)
    # A few long wrinkles where the cover is pulled to its lower corners.
    for s in (-1,1):
        for k in range(4):
            q = (u*s-150+k*17)*.86+(w+150)*.5
            h += 1.1*sin(q*.14)*exp(-(q/26)**2)*exp(-((w+165)/52)**2)
    return h


def back():
    with on_back(0,0,-1):
        def rubbed(u, w, d):
            lip = 1.25*exp(-((w-329)/9)**2)*(1.05 if abs(u+4) < 86+10*noise.noise(Vector((w*.1,2,2))) else .3)
            edge = 1.0*exp(-d/8)*(.4+1.1*noise.noise(Vector((u*.035,w*.035,6))))
            slide = .5*exp(-((abs(u)-158)/22)**2)*(.3+fbm(u*2.4,w*.35,.03,12))
            return .34*fbm(u,w,.011,2)+.2*fbm(u,w,.09,7)+lip+edge+slide
        patched(PANEL,rubbed,(brown,brown_mid,brown_worn,brown_bare),(.26,.78,1.16),9.4,lambda u,w: (u,w,padded(u,w)))
        skirt(PANEL,padded,16,brown_deep)
        cord(inset(PANEL,1.6),lambda u,w: padded(u,w)-.2,2.3,brown_deep)
        seam = dense(inset(PANEL,15),12)
        stitches(seam+seam[:1],lambda u,w: padded(u,w)+.5,5.6,3.4,thread_low,.6)
        stitches([(u,241.6) for u in range(-168,169,8)],lambda u,w: padded(u,w)+.5,5.6,3.4,thread_low,.6)
        # Board behind the leather.
        solid(ccw(rounded([(-228,-262),(228,-262),(214,120),(186,340),(-186,340),(-214,120)],10,3)),-20,-9,sage_deep,1)
        for u in (-119,119):
            fast(u,0,5,padded(u,0)-.4,brown_deep,steel)
        # Opening for the crotch strap, in its green frame.
        with local(0,-172,padded(0,-172)):
            outer = ccw(pill(0,0,84,100,13,5))
            hoop_solid(outer,ccw(pill(0,0,70,86,8,5)),7,green_deep,1.4)
            hoop_solid(ccw(pill(0,0,70,86,8,5)),ccw(pill(0,0,64,80,6,5)),3,sage,.8)
            patched(pill(0,0,69,85,7,4),lambda u,w,d: .5*fbm(u,w,.06,3)+1.1*exp(-d/5)-(w-8)*.006,(sage_deep,soil,soil_low,shroud),(.28,.5,.8),6,lambda u,w: (u,w,.9))
            chips(outer,3.5,18,green_pale,(.4,1.1),(4,22)); chips(outer,3.5,10,steel,(.3,.7),(2,10))
        # Short straps that hold the cover, with their hooks.
        for s in (-1,1):
            for w in (250,306):
                u = s*166
                with local(u,w,padded(s*158,w)+.6,s*-.05):
                    solid(ccw(pill(0,0,40,15,3,3)),-6,2.4,brown_mid,1)
                    stitches([(-16,5),(16,5)],lambda a,b: 2.7,4.4,2.6,thread,.7); stitches([(-16,-5),(16,-5)],lambda a,b: 2.7,4.4,2.6,thread,.7)
                    solid(ccw([(-s*4,-7),(-s*4,7),(-s*24,0)]),2.2,3.6,steel,.5)
                    turned(-s*8,0,[(4,3.4),(3.8,5),(2.4,6)],nickel,14); cap(-s*8,0,6,2.4,nickel,12)
        for u,w,a in ((-196,-120,1.52),(-190,40,1.5),(193,-20,1.62),(188,160,1.66)): # Long scuffs of the harness.
            for k in range(7):
                l = dice.uniform(12,44)
                p = [(u+dice.uniform(-7,7)*(1 if abs(u)<190 else .6)-(9 if u > 0 else -9),w+dice.uniform(-40,40))]
                p.append((p[0][0]+cos(a)*l,p[0][1]+sin(a)*l))
                if all(panel_edge(*q) > 5 for q in p):
                    seam_dash(*(Vector((*q,padded(*q)+.4)) for q in p),None,Vector((0,0,1)),dice.choice((brown_worn,brown_bare)),dice.uniform(.5,1.3))


def shoulder_pads():
    """Two leather boxes at the shoulders with the steel clamps of the headrest's straps."""
    for s in (-1,1):
        with on_back(s*133,318,0):
            size = lambda k: ccw(pill(0,0,97*k,122*k,9,4))
            loft([[(x,y,h) for x,y in size(k)] for k,h in ((1,-14),(1,22),(.985,27))],brown_deep,False)
            wear = lambda u,w,d: .4*fbm(u,w,.03,s*7)+1.25*exp(-d/4)*(.35+1.2*noise.noise(Vector((u*.05,w*.05,s*4))))+.3*exp(-((w+30)/20)**2)
            swell = lambda u,w: 27+4.6*(1-exp(-max(0,48-abs(u))/7))*(1-exp(-max(0,60-abs(w))/7))+.6*fbm(u,w,.04,s)-1.5*exp(-((w-6)/2)**2)
            patched(size(.985),wear,(brown,brown_mid,brown_worn,brown_bare),(.2,.72,1.12),7.4,lambda u,w: (u,w,swell(u,w)))
            for h in (12,24): # Seams on the narrow sides.
                worn([(x,y,h) for x,y in size(1.0)],16,brown_worn,(.3,.7),(4,20))
            stitches([(-42,10),(42,10)],lambda u,w: swell(u,w)+.4,4.8,3,thread_low,.6)
            stitches([(-42,2),(42,2)],lambda u,w: swell(u,w)+.4,4.8,3,thread_low,.6)
            # The torn upper edge shows its lining.
            for _ in range(46):
                u = dice.uniform(-46,46)
                with local(u,60+dice.gauss(0,.8),24+dice.uniform(-3,5),dice.uniform(-.4,.4)):
                    tube([(0,0,0),(dice.uniform(-2,2),dice.uniform(1,4),dice.uniform(0,2)),(dice.uniform(-3,3),dice.uniform(2,6),dice.uniform(0,4))],.32,dice.choice((fray,thread,brown_bare)),4)
            box(0,-22,34,26,9,4,cast_low,1.4); fast(0,-22,3,34)
        with on_back(s*126,367.5,16):
            solid(ccw(pill(0,0,46,26,3,3)),-4,14,cast_grey,1.6)
            chips(pill(0,0,44,24,3,3),14,16,steel,(.3,.9),(2,10))
            for u in (-18,18):
                fast(u,-7,2.4,14)
            say(0,-6,'14-60',4.4,14.3,plate)
        # Strap from the clamp to the lower corner of the headrest.
        a = back_at(s*126,372,22)
        rows = web([a,a+Vector((s*3,12,30)),Vector((s*139,HEAD-58,-122)),Vector((s*146,HEAD-30,-90)),Vector((s*146,HEAD-24,-66))],38,(1,0,0),(0,1,.2),5,9,8,(brown_deep,brown,brown_mid),1.2,.5,s,edges=False)
        for off in (-15,15):
            sew(rows,[(.02,off),(.98,off)],thread_low,.6,3.9)


# --- Belts -----------------------------------------------------------------------------------------------------------
def buckle(rows, t, w, coat=None):
    """Three-bar steel buckle on a strap."""
    c,u,m = rows[int(t*(len(rows)-1))]
    d = u.cross(m)
    with laid(c+m*3.4,-u,d if d.dot(rows[0][0]-rows[-1][0]) > 0 else -d):
        steel_loop(w+13,34,5,3.4,coat,6)
        box(0,0,2.6,w+4,5,3,casting,1)
        for k in range(9):
            stroke(-w/2+k*w/8,-2,-w/2+k*w/8,2,2.9,.7,fitting)


def belts():
    """Webbing that the museum's seat has lost: over the shoulders down the back, and from the hips onto the cushion."""
    def down(s, w, x, h=3.4):
        return back_at(x,w,padded(-x,min(320,w))+h-1)
    for s in (-1,1):
        path = [back_at(s*60,346,-52),back_at(s*61,352,-22),back_at(s*62,342,14),down(s,318,s*63,4.4),down(s,262,s*66),down(s,170,s*76),down(s,60,s*92),down(s,-60,s*(112 if s > 0 else 104)),down(s,-150,s*(120 if s > 0 else 98))]
        end = back_at(path[-1].x,-214,padded(0,-190)+9)
        if s > 0:
            path += [end,Vector((122,-196,rest(122,-196)+3)),Vector((126,-150,rest(126,-150)+1)),Vector((120,-96,rest(120,-96)+.6))]
        else:
            path += [end+Vector((-2,-3,2)),Vector((-92,-200,rest(-92,-200)+2)),Vector((-94,-150,rest(-94,-150)+1)),Vector((-104,-104,rest(-104,-104)+.6))]
        rows = web(path,44,(1,0,0),AXIS_UP,2.6,5.8,8,seed=s*11)
        # Doubled end below the buckle.
        low = 128 if s > 0 else 158
        at = down(s,low,s*82)
        near = min(range(len(rows)),key=lambda i: (rows[i][0]-at).length)
        slope = lambda w: rows[min(range(len(rows)),key=lambda i: (rows[i][0]-down(s,w,s*90)).length)][0].x
        tail = [down(s,low-q,slope(low-q),h) for q,h in ((-4,5.4),(40,6.2),(92,6.2),(126,7.4))]
        rows_ = web(tail,43,(1,0,-.04*s),OUT,2.4,4.3,6,seed=s*17)
        sew(rows_,[(.94,-18),(.94,18)])
        buckle([(c+m*2.6,u,m) for c,u,m in rows],near/(len(rows)-1),44)
        # Steel lug at the end.
        c,u,m = rows[-1]
        d = (rows[-1][0]-rows[-4][0]).normalized()
        d = Vector((d.x,d.y,0)).normalized()
        end = c+d*16
        with laid((end.x,end.y,max(c.z+1.4,rest(end.x+d.x*8,end.y+d.y*8)+1)),d.cross(Vector((0,0,-1))),-d):
            holed(ccw(rounded([(-25,14),(25,14),(20,-24),(8,-40),(-8,-40),(-20,-24)],7,4)),[pill(0,8,40,5,2,3),[(6.4*cos(i*tau/18),-26+6.4*sin(i*tau/18)) for i in range(18)]],fitting,2.2,4)
            chips(rounded([(-24,13),(24,13),(19,-23),(8,-39),(-8,-39),(-19,-23)],7,4),2.2,14,steel,(.3,.8),(3,14))
        crossed(rows,.945,.985,16)
    # Lap belts.
    left = [Vector((-236,-206,-742)),Vector((-226,-186,-738)),Vector((-206,-150,rest(-206,-150)+3)),Vector((-172,-84,rest(-172,-84)+1)),Vector((-140,-10,rest(-140,-10))),Vector((-104,52,rest(-104,52)))]
    right = [Vector((236,-206,-744)),Vector((226,-184,-738)),Vector((210,-138,rest(210,-138)+3)),Vector((192,-62,rest(192,-62)+1)),Vector((160,14,rest(160,14))),Vector((116,66,rest(116,66))),Vector((74,86,rest(74,86)+1))]
    ways = lambda path: [Vector((-(b-a).y,(b-a).x,0)).normalized() if (b-a).length else Vector((1,0,0)) for a,b in zip(path,path[1:]+[path[-1]*2-path[-2]])]
    for s,path in ((-1,left),(1,right)):
        across = ways(path)
        # It leaves the wall of the pan on edge and turns flat over the side of the cushion.
        across[0] = Vector((0,0,-s)); across[1] = (across[0]*.6+across[2]).normalized()
        rows = web(path,46,across,(-s,0,.3),2.7,5.8,8,seed=s*23)
        buckle(rows,.42,46)
        crossed(rows,.5,.6,18)
        crossed(rows,.86,.95,18)
        c,u,m = rows[-1]
        d = (rows[-1][0]-rows[-4][0]).normalized()
        if s < 0: # Round lock with its slots.
            d = Vector((d.x,d.y,0)).normalized()
            end = c+d*30
            with laid((end.x,end.y,max(c.z+2,rest(end.x,end.y)+4)),d.cross(Vector((0,0,1))),d):
                solid(ccw(pill(0,-20,50,26,4,3)),-3,3,fitting,1)
                turned(0,6,[(33,-5),(33.6,-3),(33.6,7),(31.6,9),(26,9.6),(25,8.8),(24,9.6),(17,11.4),(15,14.6),(6,15.4)],fitting,40)
                cap(0,6,15.4,6,casting,20)
                for i in range(20):
                    a = i*tau/20
                    stroke(27*cos(a),6+27*sin(a),30.6*cos(a),6+30.6*sin(a),9.9,1.1,casting)
                for a in (.5,pi/2+.35,pi-.5):
                    with local(33.6*cos(a),6+33.6*sin(a),2,a+pi/2):
                        box(0,0,.6,15,1,2.2,shroud)
                tag = ccw(pill(0,6,9,19,2,3)); solid(tag,15.2,16.4,red_deep,.4)
                worn([(33.4*cos(i*tau/24),6+33.4*sin(i*tau/24),7.6) for i in range(25)],24,steel,(.3,.8),(3,14))
        else:
            d = Vector((d.x,d.y,0)).normalized()
            end = c+d*22
            with laid((end.x,end.y,max(c.z+1.4,rest(end.x+d.x*10,end.y+d.y*10)+1.4)),d.cross(Vector((0,0,1))),d):
                holed(ccw(rounded([(-27,-22),(27,-22),(25,2),(11,14),(9,42),(-9,42),(-11,14),(-25,2)],5,3)),[pill(0,-13,44,6,2,3),pill(0,28,8,14,3,3)],nickel,2.4,4,casting)
                chips(rounded([(-26,-21),(26,-21),(24,2),(10,14),(8,41),(-8,41),(-10,14),(-24,2)],5,3),2.4,12,casting,(.3,.6),(2,12))
        # Root at the hip.
        with beside(s*238.6,-212,-744,-s):
            solid(ccw(pill(0,0,54,34,6,4)),-2,4,fitting,1); hexbolt(0,0,6,4)


# --- Around the neck -----------------------------------------------------------------------------------------------
def bolster(x0, x1, y, z, outline, coat, soft=((0,.72),(5,.9),(12,1))):
    """Long block across the seat with rounded ends; its section is (forward, up)."""
    rows = [(x0+d,k) for d,k in soft]+[(x1-d,k) for d,k in soft[::-1]]
    with laid((0,y,z),(0,1,0),(0,0,1)):
        loft([[(a*k,b*k,x) for a,b in ccw(outline)] for x,k in rows],coat)


def neck():
    back_y = -474
    with ahead(0,back_y,0):
        patched([(-150,-330),(150,-330),(150,-70),(-150,-70)],chipped(.03,9,.6,8),(sage,sage_deep,soil),(.5,.95),8,flat=True)
        for u,w in ((-128,-100),(128,-100),(-128,-190),(128,-190),(-128,-262),(128,-262),(-30,-196),(30,-196)):
            hexbolt(u,w,3.6,.2,sage_pale)
        for s in (-1,1): # Bushings with their small levers.
            with local(s*52,-215,0):
                solid(ccw(pill(0,0,44,44,10,4)),0,9,sage,1.6)
                turned(0,0,[(15,9),(15,17),(13.6,18.6),(9.6,18.6),(8.6,16),(8.6,8)],nickel,26); cap(0,0,9.2,8.8,shroud,20)
                solid(ccw(rounded([(s*8,-8),(s*36,-26),(s*42,-16),(s*22,14),(s*10,14)],4,3)),12,16,cast_low,1)
                hexbolt(s*34,-19,3.4,16); hexbolt(s*18,8,2.8,16)
                chips(pill(0,0,42,42,9,4),9,10,bared,(.4,1.1),(3,12))
    # Shelf behind the upper edge of the back.
    quad([(-150,back_y,-272),(150,back_y,-272),(150,-396,-272),(-150,-396,-272)],sage_deep,(0,0,1))
    quad([(-186,-398,-330),(186,-398,-330),(186,-398,-240),(-186,-398,-240)],sage_deep,(0,-1,0))
    solid(ccw(pill(0,-438,78,52,3,3)),-272,-229,sage,2)
    for x in (-30,30):
        for y in (-456,-420):
            fast(x,y,3,-229,sage,cast_low)
    worn([(-37,-412.6,-230),(37,-412.6,-230)],14,sage_pale,(.4,1.1),(3,18))
    # Grey bar under the headrest and the green bumper.
    bolster(-141,141,HEAD-98,-93,rounded([(-68,-14),(58,-14),(66,-4),(62,10),(44,15),(-68,15)],8,4),sage)
    worn([(-132,HEAD-36,-103),(132,HEAD-36,-103)],22,sage_pale,(.6,1.6),(6,30))
    shape = rounded([(-70,-19),(40,-21),(62,-13),(68,2),(54,17),(20,22),(-70,22)],10,4)
    bolster(-98,98,-412,-131,shape,green,((0,.5),(5,.66),(18,.9),(34,1)))
    with laid((0,-412,-131),(0,1,0),(0,0,1)):
        for _ in range(26): # Paint knocked off its lower edge.
            x = dice.gauss(dice.choice((-52,30,66)),16)
            a, r = dice.choice(((55,-16.2),(62.4,-12.6),(62.4,-12.6),(65.6,-5))), dice.uniform(.7,2.2)
            with laid((a[0],a[1],x),(0,0,1),(.55,.83,0)):
                solid(ccw([(r*q*cos(t),r*sin(t)) for t,q in [(i*tau/9,dice.uniform(.8,3.4)) for i in range(9)]]),-1.6,.2,dice.choice((moss,green_deep,green_deep,green_deep)),.1)
    # Reel across, its bracket and shaft.
    rod((-66,-425,-170),(66,-425,-170),4.6,brass_low,14)
    with laid((0,-425,-170),(0,1,0),(0,0,1)):
        turned(0,0,[(4,-27),(14,-26),(14.6,-25),(14.6,-22),(10.4,-21),(10,-10),(10.4,21),(14.6,22),(14.6,25),(14,26),(4,27)],fitting,24)
        for x in (-33,33):
            solid([(q,w) for q,w in rounded([(-22,-44),(4,-44),(17,-20),(18,6),(8,15),(-8,15),(-18,6)],6,4)],x-2.4,x+2.4,sage,.8)
            turned(0,0,[(9,x+2.4),(9,x+6),(6,x+7)],brass,18); turned(0,0,[(6,x-7),(9,x-6),(9,x-2.4)],brass,18)
        for x in (-66,66):
            loft([oval(0,0,h,q,q,6) for h,q in ((x-5,7),(x+5,7))],brass,False)
    bracket = [(-46,-425,-150),(-40,-425,-143),(40,-425,-143),(46,-425,-150)]
    bracket = [(x*.76,y,z) for x,y,z in bracket]
    for a,b in zip(bracket,bracket[1:]):
        quad([(a[0],-406,a[2]),(b[0],-406,b[2]),(b[0],-444,b[2]),(a[0],-444,a[2])],cast_low,(0,0,1))
        quad([(a[0],-406,a[2]),(b[0],-406,b[2]),(b[0],-406,b[2]-3),(a[0],-406,a[2]-3)],cast_grey,(0,1,0))
    # Brass union at the pilot's right.
    with local(78,-428,0):
        turned(0,0,[(7,-222),(11,-221),(11,-204),(8,-202),(8,-190),(12,-189),(12,-176),(9,-174),(9,-160),(6,-158),(6,-153)],brass,20); cap(0,0,-153,6,brass_low,16)
        turned(0,0,[(12.2,-186),(12.6,-185),(12.6,-180),(12.2,-179)],brass_low,6)
    # Steel cable from the reel, hanging in loops over the lip.
    lip = back_at(-20,332,11)
    rope([(16,-416,-164),(30,-402,-168),(64,-386,-186),(84,-388,-212),(70,-398,-236),(30,-404,-232),(-4,-402,-224),lip,back_at(-20,300,17.6),back_at(-6,236,16.8),back_at(-24,150,17.4),back_at(-10,60,17),back_at(-34,-20,17.4),back_at(-28,-52,17)],1.5,steel,7)
    rope([(-10,-416,-164),(-18,-404,-176),(-60,-392,-196),(-52,-396,-226),(-20,-402,-236),(10,-404,-228),back_at(24,330,11),back_at(30,296,18),back_at(18,250,18)],1.3,cast_grey,6)
    with laid(back_at(18,238,18),(-1,0,0),AXIS_UP):
        rod((0,14,1),(0,-10,1),3,brass,12); hoop_solid(ccw(pill(0,-20,14,22,7,5)),ccw(pill(0,-20,9,17,4.5,5)),2.6,steel,.6)


def seat_frame():
    """Channels up both sides of the back, the plates at the neck and what is bolted to them."""
    x_, y_ = (lambda z: 239-49*(z+560)/480), (lambda z: -313-71*(z+560)/480)
    for s in (-1,1):
        def fade(u, w, d):
            """Blue below, grey-green above, the old paint between them."""
            return (w+318)/26+1.2*fbm(u,w,.02,s*3) if abs(w+318) < 60 else 3 if w > -318 else -3
        def at(q, z, h):
            return (s*(x_(z)+q),y_(z)+h,z)
        # Front, inner and outer face, each laid so that it looks away from the channel.
        for wide,flip,place in ((24,s > 0,lambda u,w: at(u-12,w,0)),(62,s < 0,lambda u,w: at(-12,w,u-62)),(62,s > 0,lambda u,w: at(12,w,u-62))):
            turn = (lambda u,w,f=place,k=wide: f(k-u,w)) if flip else place
            patched([(0,-640),(wide,-640),(wide,-80),(0,-80)],fade,(shell,soil_blue,sage),(-.8,.3),14,turn)
        for q in (-12,12):
            edge = [Vector(at(q,z,.3)) for z in (-640,-80)]
            worn(edge,26,bared,(.25,.7),(4,30))
            worn(edge,8,steel,(.2,.5),(3,16))
        quad([at(-12,-80,-62),at(12,-80,-62),at(12,-80,0),at(-12,-80,0)],sage_pale,(0,0,1))
        for z in range(-600,-90,38):
            with laid(at(0,z,.1),(-1,0,0),(0,-.148,1)):
                rivet(0,0,0,3.2,sage_pale if z > -318 else turq_pale,1.6,8)
        # Bolted plate beside the neck.
        with ahead(s*182,-428,0):
            plate_ = ccw(rounded([(-42,-352),(42,-352),(42,-88),(30,-76),(-30,-76),(-42,-88)],4,3))
            solid(plate_,-44,5,sage_deep,2)
            patched(inset(plate_,2),chipped(.03,s*13,.8,3),(sage,sage_deep,primer),(.55,.95),5,lambda u,w: (u,w,5.2))
            for u in (-25,25):
                for w in (-110,-178,-246):
                    hexbolt(u,w,4.4,5.2,sage_pale)
            stroke(s*-2,-96,s*-2,-330,5.5,2.4,sage_pale)
        # Casting with two dials.
        with kept():
            dials(s)
    with kept():
        drum()


def dials(s):
    x = s*(214 if s < 0 else 212)
    with ahead(x,-424,-24):
        body = ccw(rounded([(-36,-42),(36,-42),(40,-26),(40,24),(24,40),(-24,40),(-36,28)],7,4))
        loft([[(u*k,w*k,h) for u,w in body] for k,h in ((1,-46),(1,8),(.94,13),(.9,14))],green,False)
        chips([(u*.94,w*.94) for u,w in body],13.2,18,green_deep,(.6,1.8),(4,18)); chips([(u*.96,w*.96) for u,w in body],12,8,steel,(.3,.8),(2,9))
        for (u,w,r) in ((2,-12,17),(6,20,9)):
            turned(u,w,[(r+4,13.6),(r+4,17),(r+2.6,18.4),(r,18.4),(r-.6,15)],fitting,30)
            cap(u,w,15,r,dial,26)
            for i in range(9):
                a = -.7+i*(pi+1.4)/8
                stroke(u+r*.72*cos(a),w+r*.72*sin(a),u+r*.9*cos(a),w+r*.9*sin(a),15.3,.6,plate)
            a = 2.1 if s < 0 else .9
            stroke(u-r*.2*cos(a),w-r*.2*sin(a),u+r*.66*cos(a),w+r*.66*sin(a),15.7,1.2,plate); cap(u,w,16,1.8,plate,10)
        if s < 0:
            say(2,-19.5,'КГ/СМ²',2.6,15.4,plate)
        for u,w in ((-28,32),(-28,-34),(30,-34)):
            hexbolt(u,w,3.2,14,green_pale)


def drum():
    """Silver drum with its lever at the pilot's right shoulder."""
    x = 218
    rod((x-28,-416,-104),(x+28,-416,-104),36,cast_grey,36)
    for k in (-28,-20,20,26):
        with laid((x+k,-416,-104),(0,1,0),(0,0,1)):
            turned(0,0,[(36,0),(39,.6),(39,3.4),(36,4)],fitting,36)
    solid(ccw(pill(x,-416,74,74,6,3)),-156,-139,cast_grey,2)
    for a,b in ((-30,30),(30,30),(-30,-30),(30,-30)):
        hexbolt(x+a,-416+b,4,-139,brass)
    with laid((x-7,-416+36.6,-101),(0,-.06,-1),(-1,0,0)): # The words run downward.
        placard(62,24,[(0,8,'ВНИМАНИЕ!',4.2),(0,2.4,'ТОЛЬКО С ПРИСТЕГ-',3.4),(0,-3,'НУТЫМИ ЗАМКАМИ',3.4),(0,-8.2,'РЕМНЕЙ',3.4)])
    # Lever: a cast arm with a black grip.
    root = Vector((x+20,-392,-78))
    with laid(root,(0,1,0),(0,.05,1)):
        solid(ccw(rounded([(-9,-36),(9,-36),(11,0),(7,34),(4,96),(-4,96),(-8,34),(-12,0)],4,3)),-5,5,cast_low,1.6)
        solid(ccw(pill(0,2,26,30,5,3)),-9,9,cast_grey,2); hexbolt(0,2,5,9)
        chips(rounded([(-8,-35),(8,-35),(10,0),(6,34),(3,95),(-3,95),(-7,34),(-11,0)],4,3),5,14,brass,(.4,1.2),(3,16))
    top = root+Vector((0,4.8,96))
    with laid(top,(1,0,0),(0,1,-.05)):
        turned(0,0,[(6,-3),(13,-2),(14,1),(14,6),(12,9),(12.6,16),(15.4,40),(16.4,66),(15,92),(12.6,106),(14.4,112),(15,120),(11,127),(5,129)],bakelite,28); cap(0,0,129,5,bakelite,20)
        for h in (8.4,109):
            turned(0,0,[(12.8,h),(13.4,h+.8),(12.8,h+1.6)],black_bare,28)


# --- Headrest ------------------------------------------------------------------------------------------------------
WIDE = 167


def hollow(x):
    return -42*(1-abs(x/WIDE)**2.1)


def headrest():
    outline = ccw(dense([(-WIDE,-80)]+[(x,-80-3*(1-(x/WIDE)**2)) for x in range(-150,151,30)]+[(WIDE,-80),(WIDE,84)]+[(x,70+14*abs(x/WIDE)**5) for x in range(150,-151,-30)]+[(-WIDE,84)],10))
    off = border(outline)
    def swell(u, w):
        d = max(0,off(u,w))
        h = hollow(u)-9*(1-min(1,d/17))**2.3
        for s in (-1,1): # Puckers beside the side seams.
            q = WIDE-13-s*u
            h += 1.2*sin(w*.21+2*noise.noise(Vector((w*.03,s*5,1))))*exp(-(max(0,q)/13)**2)
        return h+.7*fbm(u,w,.02,6)
    with ahead(0,HEAD,0):
        def rubbed(u, w, d):
            edge = 1.35*exp(-max(0,WIDE-abs(u))/7)*(.42+1.1*noise.noise(Vector((w*.05,u*.01,3))))
            return .3*fbm(u,w,.014,4)+.24*fbm(u,w,.08,5)+edge+.5*exp(-d/4)*(.3+noise.noise(Vector((u*.04,w*.04,8))))-.2*exp(-((u/90)**2+(w/50)**2))
        patched(outline,rubbed,(head,head_pale,head_worn,brown_bare),(.2,.66,1.02),7.6,lambda u,w: (u,w,swell(u,w)))
        # Upper and lower side of the cushion, drawn back over the box.
        for sign in (1,-1):
            rows = []
            for deep,lift in ((0,0),(-6,3.2),(-15,4.6),(-60,4.6),(-150,3)):
                row = []
                for i in range(25):
                    u = -WIDE+2*WIDE*i/24
                    w = 70+14*abs(u/WIDE)**5 if sign > 0 else -80-3*(1-(u/WIDE)**2)
                    row.append((u,w+sign*lift,max(-190,swell(u,w)+deep)))
                rows.append(row if sign > 0 else row[::-1])
            band(rows,head_deep if sign < 0 else head,open_=True)
        run = [(u,-73-3*(1-(u/WIDE)**2)) for u in range(-150,151,10)]
        stitches(run,lambda u,w: swell(u,w)+.4,4.4,2.8,thread_low,.55)
        run = [(u,63+9*abs(u/WIDE)**5) for u in range(-150,151,10)]
        stitches(run,lambda u,w: swell(u,w)+.4,4.4,2.8,thread_low,.55)
        for s in (-1,1):
            # Coarse seams at the sides: two runs of thread, the outer one frayed.
            stitches([(s*(WIDE-15),w) for w in range(-72,77,8)],lambda u,w: swell(u,w)+.6,5.4,3.6,thread,.75)
            for k in range(34):
                w = -74+k*4.5+dice.uniform(-1,1)
                a, b = (WIDE-3.5+dice.uniform(-1.5,1), WIDE-9.5+dice.uniform(-2,2))
                pts = [(s*a,w,swell(s*a,w)+.7),(s*(a+b)/2,w+1.2,swell(s*(a+b)/2,w)+2),(s*b,w+2.4,swell(s*b,w+2.4)+.7)]
                tube(pts,.6,dice.choice((thread,fray,brown_bare)),5)
            for k in range(40):
                w = dice.gauss(38,26) if k%2 else dice.uniform(-76,78)
                w = max(-78,min(80,w))
                p = Vector((s*(WIDE-2),w,swell(s*(WIDE-2),w)+.6))
                tube([p,p+Vector((s*dice.uniform(-2,4),dice.uniform(-3,3),dice.uniform(1,3))),p+Vector((s*dice.uniform(-4,6),dice.uniform(-7,5),dice.uniform(1,6)))],.3,dice.choice((fray,thread)),4)
            tube([(s*(WIDE+2.4),w,hollow(WIDE)-6+.8*noise.noise(Vector((w*.12,s,4)))) for w in range(-82,87,6)],4.2,head_deep,8)
        # Box behind the cushion.
        for sign,w in ((1,64),(-1,-76)):
            quad([(-172,w,-60),(172,w,-60),(172,w,-206),(-172,w,-206)],sage_deep,(0,sign,0))
        quad([(-172,-86,-206),(172,-86,-206),(172,88,-206),(-172,88,-206)],sage_deep,(0,0,-1))


SIDE_PLATE = [(-4,-60),(6,-20),(8,28),(2,66),(-14,88),(-40,97),(-150,97),(-186,88),(-228,84),(-228,-104),(-206,-108),(-150,-106),(-116,-84),(-84,-62),(-52,-66),(-20,-78)]


def side_plates():
    """Two grey-green plates that hold the headrest, their front edges rolled."""
    outline = ccw(rounded([(HEAD+4+y,z) for y,z in SIDE_PLATE],9,4))
    for s in (-1,1):
        inner, outer = s*173.4, s*182.6
        lo, hi = min(inner,outer), max(inner,outer)
        with kept():
            carved(outline,lo,hi,chipped(.02,s*21,.7,3),(sage,sage_pale,primer),(.6,1.1),8,sage_pale,2.6)
        front = [(y,z) for y,z in outline if y > HEAD-50 and z > -70]
        front.sort(key=lambda p: atan2(p[1]-10,p[0]-(HEAD-80)))
        tube([(s*178,y,z) for y,z in front],5.2,sage,10)
        worn([(s*178+dice.uniform(-2,2),y+6.2,z) for y,z in front if abs(z) < 62],14,primer,(.4,1),(4,20))
        # Bead pressed into the outer side.
        with kept():
            run = [(-150,72),(-70,72),(-48,62),(-44,40),(-44,-22),(-52,-46),(-92,-64),(-150,-88),(-206,-92)]
            tube(arc([(outer+s*.6,HEAD+4+y,z) for y,z in run],4),4.4,sage,8)
            with beside(outer,HEAD-83,4,s):
                solid(ccw(pill(0,0,86,116,8,4)),-1,3.4,sage,1.4)
                worn([(-42,-56,3.4),(42,-56,3.4)],8,sage_pale,(.4,1),(4,20))
            for y,z in ((HEAD-120,80),(HEAD-30,80),(HEAD-190,60),(HEAD-196,-40),(HEAD-196,-92),(HEAD-20,-52)):
                with beside(outer,y,z,s):
                    fast(0,0,3.4,0,sage,cast_low)
        if s < 0:
            words(outer)
        else:
            with kept(), beside(outer,HEAD-83,6,s):
                with local(0,14,3.6):
                    placard(60,26,[(0,4,'ОСТОРОЖНО!',4.6),(0,-4,'КРЕСЛО СНАРЯЖЕНО',3.8)])


def words(x):
    """Black placards on the outer side of the left plate, its latch and rod."""
    with kept():
        with beside(x,HEAD-14,-6,-1):
            with local(0,0,.4):
                placard(33,47,[(0,17,'УРОВЕНЬ ГЛАЗ',2.9),(0,11,'ДОЛЖЕН БЫТЬ',2.9),(0,5,'НА ЛИНИИ',2.9),(0,-1,'ВИЗИРОВАНИЯ',2.9)])
                stroke(-13,-9,13,-9,1.4,1,cast_grey); say(0,-14,'ЛИНИЯ ВИЗИРОВАНИЯ',1.9,1.4)
        with beside(x,HEAD-83,24,-1):
            with local(0,0,3.8):
                rows = [(0,14,'ППК-2П УСТАНАВЛИВАТЬ',4)]
                for w,name,values in ((6,'Н РЕЛЬЕФА',('ДО1000','2000','3000','4000','5000')),(-2.4,'Н ПРИБОРА',('3000','3000','4000','5000','6000')),(-10.8,'T ПРИБОРА',('4.0','4.0','4.0','4.5','5'))):
                    rows.append((-22.6,w,name,2.5))
                    rows += [((-8.7,.9,9.4,17.9,26.4)[k],w,v,2.2) for k,v in enumerate(values)]
                placard(68,40,rows)
                for w in (10,1.8,-6.6,-15):
                    stroke(-31,w,31,w,1.4,.35,cast_grey)
                for u in (-31,-14.2,-3.3,5.1,13.6,22.1,31):
                    stroke(u,10,u,-15,1.42,.35,cast_grey)
        with beside(x,HEAD-88,-26,-1):
            with local(0,0,3.8):
                placard(58,32,[(0,11,'НЕ ЗАБУДЬ!',3.6),(0,5.4,'КАРАБИН ТРОСА ГИБКОЙ',2.8),(0,.6,'ШПИЛЬКИ АВТОМАТА',2.8),(0,-4.2,'ПОДСОЕДИНИТЬ К КОЛЬЦУ',2.8),(0,-9,'НА БОРТУ ФЮЗЕЛЯЖА',2.8)])
        # Latch and its rod; the casting stands behind them.
        with beside(x,HEAD-144,-4,-1):
            solid(ccw(pill(0,14,13,46,3,3)),-.8,9,cast_grey,1.4); solid(ccw(pill(0,14,7,22,2,3)),8.6,11,fitting,.6)
            box(0,42,12,22,14,12,sage_pale,2); hexbolt(0,42,3.4,12)
            rod((0,-8,5),(0,-26,5),4.4,fitting,14); rod((0,-26,5),(0,-92,5),2.4,steel,10)
            chips(pill(0,14,12,45,3,3),9,10,steel,(.3,.8),(2,9))
        with beside(x,HEAD-190,-30,-1):
            loft([[(u*k,w*k,h) for u,w in ccw(rounded([(-30,-30),(26,-36),(34,-10),(30,34),(-18,38),(-32,16)],6,3))] for k,h in ((1,0),(1,15),(.93,19))],green,False)
            for u,w,r in ((-4,-8,13),(8,20,8)):
                turned(u,w,[(r+3,19),(r+3,21),(r,21.6),(r-1,19)],brass,24); cap(u,w,19.4,r,casting,20)
            chips([(-28,-28),(25,-34),(31,-9),(28,32),(-17,35),(-30,15)],19,14,steel,(.3,.9),(3,12))


# --- Behind the seat -----------------------------------------------------------------------------------------------
def arch_line(off, y=0, end=None):
    """The arch of the canopy, `off` mm inside its inner edge, from the pilot's left to the right: a circle down to
    100 degrees, straight on, then a fillet out to the sills. The same line as rear_path() of flagon_canopy.py.
    With an `end` it leaves out the fillet and goes down to that height."""
    a, r, bend, foot = radians(10), 300, 100, -288
    down = (-foot-bend*(1+sin(a))-75-r*sin(a))/cos(a)
    x, z = r*cos(a)-down*sin(a)+bend*cos(a), foot+bend
    places = [(r*sin(t),-75+r*cos(t),sin(t),cos(t)) for t in (radians(2*i) for i in range(51))]
    places += [(r*cos(a)-down*k*sin(a),-75-r*sin(a)-down*k*cos(a),cos(a),-sin(a)) for k in (.33,.67)]
    if end is None:
        places += [(x-bend*cos(t),z-bend*sin(t),cos(t),sin(t)) for t in (radians(-10+100*i/16) for i in range(17))]
        places.append((396,foot,0,1))
    half = [Vector((px-nx*off,y,pz-nz*off)) for px,pz,nx,nz in places]
    if end is not None:
        half += [Vector((half[-1].x-2,y,w)) for w in (-200,-240,-290,end) if w >= end]
    return [Vector((-p.x,p.y,p.z)) for p in half[:0:-1]]+half


def bulkhead_():
    arch = [(-p.x,p.z) for p in arch_line(-16)]
    outline = [(-486,FLOOR-6),(486,FLOOR-6),(486,-302),(402,-302)]+arch+[(-402,-302),(-486,-302)] # Outside the sills it stays below them.
    with ahead(0,BACK,0):
        with kept():
            patched(outline,lambda u,w,d: .5*fbm(u,w,.007,3)+.4*fbm(u,w,.035,5)+.5*exp(-abs(w+610)/60)*fbm(u,w,.02,8),(wall,wall_worn),(.62,),34,flat=True)
    with kept():
        plank([(-u,BACK-9,w) for u,w in ccw(outline)][::-1],wall_deep)
    # Ring of the arch: an angle with a bright inner edge and its bolts. Its feet run out to the sills.
    with kept():
        band([arch_line(off,y) for off,y in ((-2,BACK),(-2,BACK+13),(1,BACK+16),(32,BACK+16),(35,BACK+13),(35,BACK+5),(42,BACK+3),(43,BACK))],hoop,open_=True)
        tube(arch_line(-3.5,BACK+8),5.4,rubber,8)
    lip_, middle_ = arch_line(33,BACK+15.4), arch_line(17,BACK+16)
    n = len(lip_)
    for lo,hi in ((0,18),(22,50),(54,82),(88,108),(113,n)):
        worn(lip_[lo:hi],26,hoop_worn,(.4,1.2),(6,30)); worn(lip_[lo:hi],8,bared,(.3,.7),(3,14))
    marks = [0]
    for p,q in zip(middle_,middle_[1:]):
        marks.append(marks[-1]+(q-p).length)
    count = 41
    for i in range(count):
        d = 12+(marks[-1]-24)*i/(count-1)
        k = next(k for k in range(1,n) if marks[k] >= d)
        p = middle_[k-1].lerp(middle_[k],(d-marks[k-1])/(marks[k]-marks[k-1]))
        with laid(p,(-1,0,0),(0,0,1)):
            if i%2:
                hexbolt(0,0,5.2,0,cast_low)
            else:
                turned(0,0,[(7.6,-.2),(7.6,1.4),(5,3.6)],hoop_worn,16); cap(0,0,3.6,5,cast_low,14)
    # Beam on which the feet of the ring stand.
    with ahead(0,BACK,0):
        with kept():
            solid(ccw(pill(0,-353,972,38,3,2)),-1,15,hoop,3)
        for k in range(30):
            rivet(-464+k*32,-344,15,4.2,hoop_worn,2,10); rivet(-448+k*32,-363,15,3,hoop_worn,1.6,8)
        chips(pill(0,-353,966,32,3,2),15,40,hoop_worn,(.5,1.4),(6,30))
    for s in (-1,1):
        # Ribs of the wall below.
        for x in (246,330,398,462):
            with ahead(s*x,BACK,0):
                solid(ccw(pill(0,-633,44,522,3,2)),-1,2.4,wall_deep,.8)
                solid(ccw(pill(0,-633,20,522,3,2)),1,17,wall,2.6)
                for k in range(12):
                    for u in (-16,16):
                        rivet(u,-390-k*42,2.4,3,wall_pale if (k*5+u)%7 else bared,1.6)
        for w in (-452,-664):
            with ahead(s*356,BACK,0):
                solid(ccw(pill(0,w,262,30,3,2)),-1,9,wall_deep,3)
                for k in range(10):
                    rivet(-118+k*26,w,9,3.2,wall_pale,1.6,8)
    # Upper part, in sight above the headrest: stiffeners that run to the ring.
    for a in (-74,-46,46,74):
        d = Vector((sin(radians(a)),0,cos(radians(a))))
        with laid(Vector((0,BACK,-75))+d*176,Vector((-d.z,0,d.x)),d):
            solid(ccw(pill(0,0,40,172,3,2)),-1,2.4,wall_deep,.8)
            solid(ccw(pill(0,0,17,170,3,2)),1,14,wall,2.6)
            for k in range(6):
                for u in (-14,14):
                    rivet(u,-68+k*27,2.4,3,wall_pale if (k+u)%5 else bared,1.6,8)
    with ahead(0,BACK,0):
        solid(ccw(pill(0,166,330,22,3,2)),-1,6,wall_deep,2)
        for k in range(13):
            rivet(-150+k*25,166,6,3.2,wall_pale if k%4 else bared,1.6,8)


def rails():
    """The two guide rails of the seat and what is fixed to the wall around them."""
    for s in (-1,1):
        with ahead(s*95,-497,0):
            solid(ccw(pill(0,-372,46,1056,2,2)),-20,-13,sage_deep,1)
            for u in (-19,19):
                solid(ccw(pill(u,-372,7,1054,1.4,2)),-14,8,sage,1.6)
                worn([(u,z,8) for z in (-880,-600,-300,0,154)],30,steel,(.5,1.4),(10,60))
            for k in range(10):
                hexbolt(0,140-k*62,4.2,-13,cast_low)
        # Rollers of the crossbeam.
        with laid((s*95,-486,143),(0,1,0),(0,0,1)):
            turned(0,0,[(5,-15),(15,-13),(16,-11),(16,11),(15,13),(5,15)],cast_grey,28)
            turned(0,0,[(16.2,-5),(16.2,5)],steel,28)
    with ahead(0,-488,0):
        solid(ccw(rounded([(-122,128),(122,128),(122,152),(78,170),(-78,170),(-122,152)],5,3)),-12,2,sage,3)
        holed(ccw(pill(0,148,120,24,4,3)),[[(q+7*cos(i*tau/16),148+7*sin(i*tau/16)) for i in range(16)] for q in (-42,-14,14,42)],sage_pale,4.6,3,sage_deep)
        solid(ccw(pill(0,148,116,20,3,3)),1.4,2.6,shroud,.1)
        for u in (-68,68):
            hexbolt(u,150,4.6,2)
        chips(rounded([(-120,130),(120,130),(120,151),(77,168),(-77,168),(-120,151)],5,3),2,24,primer,(.5,1.4),(4,24))
    # Loom that follows the ring and goes down over the beam; its clips.
    for k,(off,q,coat) in enumerate(((57,5.4,rubber),(67,3.8,olive_sleeve),(74,3,cable))):
        run = arch_line(off,BACK+8+k,-290)
        run = [p+Vector((0,0,1.6*sin(i*.4+k))) for i,p in enumerate(run)][::3]
        for s,i in ((-1,0),(1,len(run))): # Behind the lower wall's pipes it ends in the dark.
            x = abs(run[0 if s < 0 else -1].x)
            tail = [Vector((s*x,BACK+22,-332)),Vector((s*x,BACK+22,-376)),Vector((s*(x-4),BACK+12,-420)),Vector((s*(x-6),BACK+10,-640))]
            run[i:i] = tail[::-1] if s < 0 else tail
        tube(run,q,coat,9)
    for s in (-1,1):
        with ahead(s*232,BACK+15,-353):
            box(0,0,13,44,11,3,cast_grey,1); hexbolt(-17,0,3,14.4); hexbolt(17,0,3,14.4)
    for a in (-84,-60,-31,-10,14,33,58,86):
        d = Vector((sin(radians(a)),0,cos(radians(a))))
        with laid(Vector((0,BACK+12,-75))+d*235,Vector((-d.z,0,d.x)),d):
            box(0,0,4.6,11,34,3,cast_grey,1); hexbolt(0,20,3,2.6)
    # Boxes in the upper corners.
    with ahead(-152,BACK+4,118):
        with local(0,0,0,.0):
            solid(ccw(pill(0,0,58,44,4,3)),-2,26,gloss,2.4)
            for u in (-23,23):
                for w in (-16,16):
                    fast(u,w,2.8,26)
            with local(0,4,26.2):
                solid(ccw(pill(0,0,38,17,1.4,2)),-.4,1,tag_red,.3); say(0,0,'НЕ ТРОГАТЬ',4.2,1.3,ink)
    with ahead(150,BACK+4,122):
        solid(ccw(pill(0,0,50,50,25,8)),-2,16,cast_grey,2.4); turned(0,0,[(19,16),(19,22),(17,24),(8,24)],casting,28); cap(0,0,24,8,fitting,18)
        for i in range(6):
            hexbolt(21.6*cos(i*tau/6),21.6*sin(i*tau/6),2.4,15.6)
    tube(arc([(150,BACK+22,96),(152,BACK+20,60),(178,BACK+16,10),(196,BACK+14,-60),(214,BACK+16,-200),(300,BACK+22,-290),(330,BACK+24,-420),(322,BACK+20,-640)],7),5,blue_line,10)


def hollow_beside():
    """What fills the corners between the seat and the rear wall."""
    # Black relay box with plugs, at the pilot's left.
    box(-404,BACK+46,-470,120,76,104,gloss,5)
    with ahead(-404,BACK+84.2,-522):
        for u in (-50,50):
            for w in (-42,42):
                fast(u,w,3.4,0)
        solid(ccw(pill(0,32,66,17,2,2)),-1,1,cast_grey,.2); say(0,32,'РК-15Т  27В',5,1.2,plate)
        for u,r in ((-34,13),(0,15),(34,13)):
            turned(u,-10,[(r+3,0),(r+3,5),(r,6),(r,16),(r-3,18)],fitting,24); cap(u,-10,18,r-3,rubber,16)
            tube(arc([(u,-10,14),(u,-14,30),(u*1.02,-44,30),(u*1.05,-84,8),(u*1.1,-160,-16)],5),6.4,rubber,10)
    # Green bottle in its bands at the right.
    x, r, z0, z1 = 412, 38, -820, -486
    with local(x,BACK+48,0):
        loft([oval(0,0,z,q,q,36) for z,q in ((z0,r*.6),(z0+8,r*.9),(z0+20,r),(z1-40,r),(z1-20,r*.88),(z1-6,r*.5),(z1+10,r*.34),(z1+18,r*.34))],bottle)
        for z in (-728,-588):
            turned(0,0,[(r+.4,z),(r+2.6,z+1),(r+2.6,z+17),(r+.4,z+18)],cast_grey,36)
            box(0,r+7,z+13,20,12,8,fitting,1.6)
        turned(0,0,[(12,z1+14),(17,z1+15),(17,z1+34),(12,z1+36),(8,z1+48)],brass,6); cap(0,0,z1+48,8,brass,14)
        with ahead(0,r+.5,-650):
            say(0,0,'ВОЗДУХ',12,.4,ink); say(0,-17,'150 КГ/СМ²',7,.2,ink)
    tube(arc([(x,BACK+48,z1+44),(x-6,BACK+48,z1+78),(x-30,BACK+38,z1+110),(x-62,BACK+30,z1+120),(x-90,BACK+20,z1+90),(x-94,BACK+12,z1-20)],6),4.4,steel,10)
    # Thick wrapped hose from the console down to the wall, and the plugs where the others end.
    run = [(-440,-270,-690),(-439,-300,-590),(-431,-366,-505),(-414,-430,-450),(-384,-480,-400),(-350,-500,-392),(-316,-506,-430),(-306,-506,-560),(-300,-506,-760)]
    corrugated(run,23,olive_sleeve,6,11,12)
    for p,q,r in (((-352,BACK+34,-520),(-352,BACK-1,-520),14),((-318,BACK+28,-640),(-318,BACK-1,-640),11)):
        collar(p,q,((-6,6,r*.8,rubber),(6,18,r,fitting),(18,40,r+4,cast_low)))
    for k in range(6): # Loom along the right wall.
        x = 300-k*9
        tube(arc([(x,BACK+16,-880),(x+4,BACK+20,-720),(x-3,BACK+17,-560),(x+5,BACK+19,-430),(x-k*3,BACK+8,-368)],6),(5,3.4,4.2,3,4.6,2.8)[k],(rubber,cable,tan_sleeve,blue_line,rubber,olive_sleeve)[k],9)
    for z in (-400,-560,-760):
        with ahead(278,BACK+20,z):
            box(0,0,6,70,12,3,cast_grey,2); hexbolt(-30,0,3,6); hexbolt(30,0,3,6)


# --- Pedals ----------------------------------------------------------------------------------------------------------
def pedals():
    for x in (-235,203):
        pedal(x,1 if x > 0 else -1)
    # Cross tube with its middle post.
    rod((-150,722,-760),(118,722,-760),15,cast_grey,26)
    for x0,x1 in ((-158,-138),(104,126),(-34,4)):
        rod((x0,722,-760),(x1,722,-760),18.4,cast_low,26)
    worn([(x,707.4,-757) for x in (-130,-90,-50,-34)],10,steel,(.4,1.2),(5,30))
    with local(-15,722,0):
        turned(0,0,[(44,FLOOR+12),(44,FLOOR+22),(26,FLOOR+30),(19,FLOOR+44),(19,-776)],sage_deep,30)
        for i in range(6):
            hexbolt(36*cos(i*tau/6),36*sin(i*tau/6),4,FLOOR+22)
    for s,x in ((-1,-168),(1,136)): # Rods back to the rocker and into the nose.
        rod((x,734,-770),(x*.8,930,-800),7,sage_pale,14)
        collar((x,734,-770),(x*.8,930,-800),((20,46,10,fitting),(46,60,8.4,casting)))


def pedal(x, s):
    half, r = 80, 33
    # Tread: half a drum with square studs, seen on edge from above.
    with laid((x,700,-745),(0,-1,0),(0,0,1)): # Local z runs along x.
        # laid() gives z = x cross y = (-1,0,0); lengths count to the pilot's left.
        n = 13
        sweep = [radians(-62+i*150/n) for i in range(n+1)]
        ring = lambda k: [(k*cos(a)-8,k*sin(a)) for a in sweep]+[(-30,k*.86),(-30,-k*.8)]
        loft([[(a,b,h) for a,b in ring(r)] for h in (-half,half)],tread,False)
        rows, cols = 15, 34
        for i in range(rows):
            a0 = radians(-56+i*138/rows); a1 = a0+radians(138/rows*.8)
            for j in range(cols):
                h0 = -half+4+j*(2*half-8)/cols; h1 = h0+(2*half-8)/cols*.8
                first = len(vertices)
                for a,h in ((a0,h0),(a1,h0),(a1,h1),(a0,h1)):
                    vertices.append(frame_() @ Vector((r*cos(a)-8,r*sin(a),h)))
                a, h = (a0+a1)/2, (h0+h1)/2
                vertices.append(frame_() @ Vector(((r+2.7)*cos(a)-8,(r+2.7)*sin(a),h)))
                for k in range(4):
                    face((first+k,first+(k+1)%4,first+4),tread_pale if k == 1 else tread)
        # Cheeks with the ears of the strap.
        cheek = ccw(rounded([(-34,-40),(20,-40),(33,-20),(34,14),(20,40),(-8,48),(-34,40)],9,4))
        for h in (-half-6,half):
            solid(cheek,h,h+6,green,1.4)
            chips(inset(cheek,1),h+6,10,steel,(.4,1.1),(3,14))
        for h in (-half-8,half+6):
            turned(-4,34,[(8,h),(8,h+2.4),(5,h+3.4)],fitting,16); cap(-4,34,h+3.4,5,steel,12)
        # Lug under the tread.
        solid(ccw(rounded([(-20,-20),(20,-20),(12,-52),(-6,-56),(-18,-46)],7,4)),-26,26,sage,2.4)
        # Bolts through the lower edge.
        for h in (-60,-20,20,60):
            rod((20,-27,h),(28,-34,h),4,fitting,8)
    # Leather strap over the shoe with its clamp.
    pts = [Vector((x+a,y,z)) for a,y,z in ((-88,706,-744),(-90,698,-712),(-78,690,-676),(-42,683,-652),(0,680,-646),(42,683,-652),(78,690,-676),(90,698,-712),(88,706,-744))]
    rows = web(pts,38,(0,1,.16),(0,0,1),4.6,9,8,(shoe_strap,shoe_strap,black_rub),.7,.8,s,both=True,edges=False)
    for off in (-14,14):
        sew(rows,[(.03,off),(.97,off)],thread,.8,3.2)
    top = Vector((x,680,-641))
    with laid(top,(1,0,0),(0,1,.16)):
        solid(ccw(pill(0,0,78,46,3,3)),-1,3,casting,1)
        for u in (-28,28):
            fast(u,-12,3.6,3); fast(u,12,3.6,3)
        chips(pill(0,0,76,44,3,3),3,10,steel,(.4,1),(3,14))
    # Arm to the cross tube.
    inner = x-s*(half+12)
    rod((inner,712,-752),(inner-s*24,722,-760),13,cast_low,20)
    with beside(x-s*(half+14),708,-750,-s):
        turned(0,0,[(20,-4),(20,6),(17,9),(8,9)],sage_deep,26); hexbolt(0,0,7,9)


# --- Under and behind the panel --------------------------------------------------------------------------------------
def under_panel():
    top = -428
    front = FRONT
    with aft(0,front,0):
        with kept():
            patched([(-338,FLOOR-4),(338,FLOOR-4),(338,top+2),(-338,top+2)],lambda u,w,d: fbm(u,w,.009,3)+.4*fbm(u,w,.04,6),(wall_deep,wall),(.05,),50,flat=True)
        for w in (-560,-700,-840):
            solid(ccw(pill(0,w,640,24,3,2)),-1,8,wall_deep,3)
            for k in range(10):
                rivet(-300+k*66,w,8,3.2,wall_pale,1.6)
        for u in (-210,-70,70,210):
            solid(ccw(pill(u,(FLOOR+top)/2,20,FLOOR*-1+top,3,2)),-1,14,wall,2.6)
    for s in (-1,1):
        # Oblique walls. They start behind the edge of the side walls and lean with them.
        a, b = Vector((s*503,626,0)), Vector((s*334,front+4,0))
        way = (b-a).normalized()
        long = (b-a).length
        lean = lambda t, w: s*max(0,(w+600)/300)*62*(1-t)
        def place(u, w, s=s, a=a, way=way, long=long):
            p = a+way*(u if s < 0 else long-u)
            return (p.x-lean((u if s < 0 else long-u)/long,w),p.y,w)
        with kept():
            patched([(0,FLOOR-4),(long,FLOOR-4),(long,top+2),(0,top+2)],lambda u,w,d: fbm(u,w,.01,s*5)+.4*fbm(u,w,.045,s*2)+.3*exp(-(w-FLOOR)/40),(wall_deep,wall,wall_worn),(.05,.85),42,place)
        across = Vector((way.y,-way.x,0))*(1 if s < 0 else -1)
        if across.x*s > 0:
            across = -across
        def along(t, w, h):
            p = a+way*long*t+across*h
            return Vector((p.x-lean(t,w),p.y,w))
        # Longerons with rivets.
        for w in (-566,-716,-862):
            pts = [along(t,w,6) for t in (.02,.98)]
            with laid(along(.5,w,0),way*(1 if s < 0 else -1),(0,0,1)):
                solid(ccw(pill(0,0,long*.96,22,3,2)),-6,9,wall_deep,3)
                for k in range(6):
                    rivet(-long*.42+k*long*.168,0,9,3.2,wall_pale,1.6)
        # Blue box with round plugs, beside each pedal.
        with laid(along(.42,-800,42),way*(1 if s < 0 else -1),(0,0,1)):
            solid(ccw(pill(0,-26,210,120,5,3)),-60,22,turq_deep,3)
            chips(pill(0,-26,204,114,4,3),22,22,primer,(.5,1.4),(4,24))
            for u in (-88,88):
                for w in (-74,22):
                    hexbolt(u,w,4.4,22)
        for k,(t,r) in enumerate(((.26,17),(.42,22),(.6,15))):
            p = along(t,-766,36)
            with local(p.x,p.y,-766):
                turned(0,0,[(r+6,0),(r+6,6),(r,7),(r,12),(r+3,13),(r+3,24),(r-1,26),(r-1,33),(r-4,40)],cast_grey,26)
            q, e = along(t+.03,-640,30+k*8), along(t+.1,-520,24)
            tube(arc([p+Vector((0,0,34)),p+Vector((0,0,70)),q,e,along(t+.16,top+4,30)],6),r*.62,(cable,rubber,olive_sleeve)[k],11)
        # Wrapped bundles, tied every hand's breadth.
        for k,(w,h,r,coat) in enumerate(((-520,54,34,cable),(-586,40,24,olive_sleeve),(-476,86,26,rubber))):
            pts = [along(t,w+14*sin(t*7+k*2),h+12*sin(t*5+k)) for t in (-.02,.2,.4,.6,.8,1.02)]
            run = arc(pts,4)
            tube(run,r,coat,10)
            for i in range(3,len(run)-2,6):
                d = (run[i+1]-run[i]).normalized()
                rod(run[i]-d*5,run[i]+d*5,r+1.6,khaki_low if k != 1 else casting,12)
    # Lid under the instruments, and black cases that hang from it.
    quad([(-510,606,top),(560,606,top),(560,front+4,top),(-510,front+4,top)],wall_deep,(0,0,-1))
    quad([(-510,606,top+6),(560,606,top+6),(560,front+4,top+6),(-510,front+4,top+6)],wall_deep,(0,0,1))
    for x,y,w,d,h,coat in ((-176,790,170,190,120,gloss),(24,850,150,130,150,casting),(196,780,150,190,104,gloss),(-20,690,110,90,70,gloss)):
        box(x,y,top-1,w,d,h,coat,6)
        with aft(x,y-d/2-.2,top-h/2):
            for u in (-w/2+10,w/2-10):
                for v in (-h/2+10,h/2-10):
                    fast(u,v,3.4,0)
            solid(ccw(pill(0,h*.14,w*.46,18,2,2)),-1,1,cast_low,.2)
    # Nickel couplings on dark cables, and cloth-wrapped bundles, as they hang behind the pedals.
    for x in (-250,214):
        for k,q in enumerate((-17,17)):
            y = 770+k*8
            tube(arc([(x+q*1.5,y+20,top-2),(x+q*1.3,y+6,-500),(x+q,y,-560)],5),8,rubber,10)
            collar((x+q,y,-556),(x+q,y,-640),((0,16,12,nickel),(16,24,10,fitting),(24,34,12.6,tag_red if (k+x)%3 == 0 else casting),(34,50,12.6,nickel),(50,58,9,fitting)))
            tube(arc([(x+q,y,-610),(x+q*1.2,y+10,-690),(x+q*2,y+60,-780),(x+q*2,y+130,FLOOR+20)],5),5,cable,9)
    for x0,x1,y,z,r,coat in ((-330,-90,846,-548,30,khaki_low),(60,310,850,-560,28,cable),(-300,-60,812,-640,20,rubber),(70,290,820,-650,18,olive_sleeve)):
        run = arc([(x0,y+30,z+20),(x0+(x1-x0)*.25,y,z),(x0+(x1-x0)*.5,y+6,z-12),(x0+(x1-x0)*.75,y-4,z+4),(x1,y+30,z+18)],6)
        tube([p+Vector((0,0,2*noise.noise(p*.03))) for p in run],r,coat,10)
        for i in range(2,len(run)-2,6):
            d = (run[i+1]-run[i]).normalized()
            rod(run[i]-d*6,run[i]+d*6,r+1.8,shoe_strap,12)


for draw in (floor_,middle,pan,canopy_cloth,beside_pan,cushion_,back,shoulder_pads,belts,neck,seat_frame,headrest,side_plates,bulkhead_,rails,hollow_beside,pedals,under_panel):
    first = len(faces)
    draw()
    parts.append((draw.__name__,first,len(faces)))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
for axis,far in zip('XYZ',range(3)):
    print('# %s: %.0f to %.0f' % (axis,min(v[far] for v in vertices),max(v[far] for v in vertices)))
build('Flagon seat', str(Path(__file__).with_suffix('.glb')), 'Flagon', lit=True)

"""MiG-21bis ejection seat and what is around it: the floor, the rudder pedals, the bays of the legs, the
space under the instrument panel and the wall behind the seat.

Run from repo root in Blender; a path after `--` writes the model there instead of beside this script.
Dimensions are those of tray_kit.py, millimetres from the origin of fishbed_shape.py, which holds the measures
that the other parts of the cockpit share; down is positive there.
"""
from contextlib import contextmanager
from math import acos, atan2, cos, exp, hypot, pi, radians, sin, tau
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
import fishbed_shape as shape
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


def shades(title, colours, metal=.05, rough=.7):
    return [paint(title,rgb,metal,rough) for rgb in colours.split()]


def ramp(title, low, high, n, metal=.0, rough=.7):
    """Paints in even steps, too close to each other for the eye to see where they meet."""
    a, b = bytes.fromhex(low), bytes.fromhex(high)
    return [paint(title,''.join('%02x' % round(p+(q-p)*k/(n-1)) for p,q in zip(a,b)),metal,rough) for k in range(n)]


def even(low, high, n):
    """Levels between `n` paints of a ramp."""
    return tuple(low+(high-low)*(k+.5)/(n-1) for k in range(n-1))


for coat,rgb in [(shell,shape.ENAMEL),(rail,'3a3f42'),(rim,'6a6f6e'),(plate,shape.BLACK),(rubber,'242526'),(nickel,'bdbdb8'),(ink,'e6e5da'),(red,shape.RED),(safety,shape.YELLOW)]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'b4b5b1', .5, .38)
shroud = paint('Shroud', '141617', .02, .95, .02)
# Turquoise enamel, from old to fresh, and what shows where it has gone.
turq = shades('Cockpit enamel',' '.join((shape.ENAMEL_DEEP,'42898c',shape.ENAMEL,'569c9c',shape.ENAMEL_LIGHT)),.1,.55)
primer = paint('Primer', shape.CHIP, .1, .7)
primer_low = paint('Primer', '7f9f98', .1, .7)
bared = paint('Scuffs', '8d938f', .45, .45)
soil = paint('Scuffs', '565a50', .04, .92)
dusk = shades('Inner wall','1f3335 2a4244 365254 46686a',.1,.78)
# Blue-grey enamel of the seat.
sage = shades('Side panels','566870 64787f 71868c 80959a 93a6a8',.14,.55)
# Aluminium that boots have scraped.
alloy = ramp('Phosphate','717777','b0b3ac',6,.35,.48)
# Grey-khaki leather of the cushion, from grime to rubbed.
hide = ramp('Leather','595547','9c9582',9,.0,.68)
# Cover of the back, and the softer one of the headrest.
quilt = ramp('Padding','6f6a56','a09b82',8,.0,.72)
plush = ramp('Head pads','959080','bdb8a9',9,.0,.75)
pod = ramp('Padding','302d2a','4e4941',7,.02,.6)
tongue = ramp('Padding','6c6962','97948b',5,.0,.7)
saddle = shades('Leather','5d3d27 674429 724c2e 946a43',.0,.7)
canvas = ramp('Boot cloth','744d29','99703f',5,.0,.9)
lining = paint('Boot cloth', '9a7c48', .0, .95)
# Cloth.
olive = shades('Canvas seal','5a5c40 5f6143 646647 74755a',.0,.88)
rust = paint('Trim', '8a4630', .0, .9)
cotton = paint('Trim', 'bdb599', .0, .9)
twine = paint('Trim', '8f8768', .0, .9)
dirt = paint('Trim', '3d392f', .0, .95)
felt = ramp('Boot cloth','39452f','566142',4,.0,.95)
grey_sleeve = paint('Braided sleeve', '56554c', .0, .85)
tan_sleeve = paint('Braided sleeve', '8a6b3c', .0, .85)
olive_sleeve = paint('Braided sleeve', '4c5a38', .0, .85)
blue_line = paint('Braided sleeve', '4b7482', .05, .6)
# Firing handles.
orange = shades('Orange band','7e4220 9a5226 '+shape.ORANGE+' c37a42',.05,.55)
ruby = shades('Guards','5e1619 7a1e22 93292b b24a45',.05,.5)
scarlet = shades('Guards','7f1a15 951f18 '+shape.RED+' c05246',.05,.5)
# Metal and black parts.
gloss = paint('Powder coat', '202224', .05, .42)
gloss_pale = paint('Powder coat', '2f3234', .05, .5)
casting = paint('Seat castings', '3a3e40', .3, .55)
cast_low = paint('Seat castings', '575c5c', .25, .6)
cast_grey = paint('Seat castings', '8a908f', .3, .5)
fitting = paint('Brushed steel', '9a9d99', .5, .4)
brass = paint('Brass', '9a7b3f', .6, .35)
brass_low = paint('Brass', '7a6238', .5, .45)
bakelite = paint('Bakelite', '3a211a', .05, .4)
bottle = shades('Olive drab','3c4a34 4a5a3e 5b6b4c',.1,.5)
bottle_blue = shades('Navy enamel','274a63 31597a 40698a',.1,.45)
blue_ink = paint('Scale blue', '5b7d97', .0, .8)
red_ink = paint('Scale red', 'b0543f', .0, .8)
black_ink = paint('Scale', '23282a', .0, .8)
dim_ink = paint('Scale', '8d9080', .0, .8)

FLOOR, BACK = -shape.FLOOR, shape.REAR
FRONT = 1010 # Bulkhead ahead of the pedals.
HEAD = -228 # Front edge of the headrest.
WIDE = 130 # Half its width.
dice = Random(21)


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
    face(range(first,first+4),twine if coat is None else coat)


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


def border(outline, holes=()):
    """Gives the distance of a place to the outline or to a hole, -1 outside."""
    pts = [(*a,*b) for ring in (outline,*holes) for a,b in zip(ring,ring[1:]+ring[:1])]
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


def patched(outline, field, coats, levels, step=7, place=None, flat=False, holes=(), soft=0, seams=()):
    """Sheet whose paints meet along uneven lines, like worn enamel. `field` gives the wear at a place
    (x, y, distance to the edge); at each of the `levels` the next of the `coats` shows. All of them lie in
    one surface, so nothing can flicker. `place` puts a point of the sheet into the frame. The first `soft`
    levels are not cut: each face takes its paint whole, which is enough between tones that are close. The net has corners along the `seams`, so that they come out sharp."""
    outline = ccw(dense(outline,step*1.25))
    holes = [dense(h,step*.8) for h in holes]
    off, points, sides = border(outline,holes), [], []
    for ring in (outline,*holes):
        k, n = len(points), len(ring)
        points += [Vector(p) for p in ring]
        sides += [(k+i,k+(i+1)%n) for i in range(n)]
    low = [min(p[i] for p in outline) for i in (0,1)]
    high = [max(p[i] for p in outline) for i in (0,1)]
    taken = set()
    for (x0,y0),(x1,y1) in seams:
        n, last = max(1,round(hypot(x1-x0,y1-y0)/step)), None
        for k in range(n+1):
            p = Vector((x0+(x1-x0)*k/n,y0+(y1-y0)*k/n))
            if off(*p) > step*.5:
                sides += [(last,len(points))] if last else []
                last = len(points)
                points.append(p)
                taken |= {(round(p.x/step+a*.5),round(p.y/step+b*.5)) for a in (-1,0,1) for b in (-1,0,1)}
            else:
                last = None
    for j in range(int((high[1]-low[1])/step/.866)+2):
        for i in range(int((high[0]-low[0])/step)+2):
            x = low[0]+(i+(j%2)*.5+dice.uniform(-.2,.2))*step
            y = low[1]+(j+dice.uniform(-.2,.2))*step*.866
            if (round(x/step),round(y/step)) not in taken and off(x,y) > step*.45:
                points.append(Vector((x,y)))
    net = geometry.delaunay_2d_cdt(points,sides,[],1,1e-4)
    spots, values, ids = [], [], []
    def add(x, y, value):
        spots.append((x,y)); values.append(value); ids.append(len(vertices))
        vertices.append(frame_() @ Vector(place(x,y) if place else (x,y,0)))
        return len(ids)-1
    for p in net[0]:
        value = field(p.x,p.y,max(0,off(p.x,p.y)))
        for level in levels[soft:]: # Keep the lines clear of the corners, or slivers would come out.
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
        if holes:
            x, y = (sum(net[0][i][k] for i in poly)/len(poly) for k in (0,1))
            if off(x,y) < 0:
                continue
        tone = sum(values[i] for i in poly)/len(poly)+dice.uniform(-.05,.05)
        low_ = sum(tone >= level for level in levels[:soft])
        for k,level in enumerate(levels[soft:]):
            under, poly = split(poly,level)
            if len(under) > 2:
                face([ids[i] for i in under],coats[soft+k if k else low_],not flat)
            if len(poly) < 3:
                break
        if len(poly) > 2:
            face([ids[i] for i in poly],coats[-1 if len(levels) > soft else low_],not flat)


def chipped(scale, seed, edge=.9, reach=5, base=0.):
    """Wear of a painted part: some in drifts, most of it along the edges."""
    return lambda x,y,d: base+fbm(x,y,scale,seed)+edge*exp(-d/reach)*(.45+.55*noise.noise(Vector((x*.06,y*.06,seed+40))))


def carved(outline, x0, x1, field, coats, levels, step, rim_coat, edge=1.4, sides=(-1,1), coarse=0, soft=0):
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
                patched([(s*y,z) for y,z in small_],lambda u,v,d: field(s*u,v,d),coats,levels,step,flat=True,soft=soft)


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
    dark, mid, light = tones or olive[:3]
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
        return light if t > .42 else dark if t < -.42 else mid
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
        strip([(-.98,-h),(.98,-h)],(0,-1),2)
    strip([(-.98,-h),(-1,0),(-.98,h-.2)],(-1,0),3,coat=dark)
    strip([(.98,-h),(1,0),(.98,h-.2)],(1,0),3,coat=dark)
    if edges:
        for off in (-.86,.86):
            for i in range(0,count-2,4):
                (c,u,m), (d,v,q) = rows[i], rows[i+2]
                seam_dash(c+u*(off*w/2)+m*(h+.52),d+v*(off*w/2)+q*(h+.52),u,m,rust,.7)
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
            seam_dash(s,e,None,m,rust if coat is None else coat,w)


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
SCREENS = [(-350,765,-630),(350,765,-630),(350,765,-250),(-350,765,-250)]
for s in (-1,1):
    SCREENS += [(s*308,-420,-676),(s*430,-420,-676),(s*430,740,-676),(s*308,740,-676)]
    SCREENS += [(s*308,-420,-676),(s*308,440,-676),(s*308,440,-890),(s*308,-420,-890)]


def drop_unseen(reach=(130,160,120), keep=3000):
    """Leave out small faces that no place of the head can see, but nothing drawn under kept()."""
    eyes = [Vector((x,y+shape.EYES,z)) for x in (-reach[0],-reach[0]/2,0,reach[0]/2,reach[0]) for y in (-reach[1],-reach[1]/2,0,reach[1]/2,reach[1]) for z in (-reach[2],0,reach[2])]
    eyes += [Vector((x,y+shape.EYES,z)) for x in (-18,18) for y in (-18,18) for z in (-18,18)] # As far as the head sways in the game.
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


# --- Floor and bays of the legs --------------------------------------------------------------------------------
def enamelled(scale, seed, edge=.55, reach=4, base=0.):
    """Wear of turquoise paint for the levels ENAMELLED: old and fresh paint in drifts, chips along the edges."""
    return lambda x,y,d: base+.5*fbm(x,y,scale,seed)+.3*fbm(x,y,scale*5.3,seed+9)+edge*exp(-d/reach)*(.55+1.1*noise.noise(Vector((x*.07,y*.07,seed+40))))


ENAMELLED = (*turq[:4],primer_low,primer,bared)
LEVELS = (-.36,-.1,.3,.62,.7,.9)


def soft_step(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)


SKIN = [(0,330),(-560,330),(-646,327),(-700,327),(-760,321),(-820,305),(-862,283),(-900,250)]


def skin(y, z):
    """Half the distance between the walls of the two bays. They take over from the sides of the consoles under
    the panel, turn to the round hull and run in toward the nose."""
    z = max(z,FLOOR)
    for (a,p),(b,q) in zip(SKIN,SKIN[1:]):
        if z >= b:
            x = p+(q-p)*(z-a)/(b-a)
            break
    x = max(x,232)
    x += (326-x)*(1-soft_step((y-742)/50))
    return x*(1-.27*max(0,(y-740)/(FRONT-740)))


def floor_():
    plank([(x,y,FLOOR-3) for x,y in ((-446,BACK-4),(446,BACK-4),(446,FRONT+12),(-446,FRONT+12))],dusk[0])
    rows = (246,318,456,618,796,FRONT-3)
    for s in (-1,1):
        def trodden(x, y, d):
            """Heels slide here: down to the primer and the metal before the pedals, dirt toward the seat."""
            slide = exp(-((x-s*174-10*sin(y*.03))/44)**2-((y-596)/96)**2)+.7*exp(-((x-s*146)/50)**2-((y-440)/60)**2)
            fleck = max(0,fbm(x*1.3,y*.5,.11,s*8+20,2)+.1)
            return slide*(.16+1.5*fleck)+.4*fbm(x,y,.016,s*5+30)+.26*fbm(x,y,.1,s*3+30)+.42*exp(-d/4)*(.4+1.2*noise.noise(Vector((x*.05,y*.05,s))))
        for y0,y1 in zip(rows,rows[1:]):
            x0, x1 = (101,278) if y0 < 700 else (101,262)
            plate_ = ccw([(s*x,y) for x,y in ((x0,y0+1.4),(x1,y0+1.4),(x1,y1-1.4),(x0,y1-1.4))])
            patched(plate_,trodden,(*turq[:4],primer_low,primer,bared,soil),(-.3,-.02,.34,.6,.72,1.0,1.5),6.6 if 318 <= y0 < 700 else 13,lambda x,y: (x,y,FLOOR),soft=3)
            skirt(plate_,lambda x,y: FLOOR,4,turq[0])
            for x in (x0+9,(x0+x1)/2,x1-26):
                for y in (y0+10,y1-10):
                    if y < 800:
                        fast(s*x,y,3.6,FLOOR,turq[1],fitting if dice.random() < .5 else turq[3])
            if y0 < 700:
                worn([(s*x0,y0+1.4,FLOOR+.2),(s*x1,y0+1.4,FLOOR+.2)],12,steel,(.3,.8),(3,22))
        for _ in range(110): # Scratches, most of them along the way of the shoe.
            x, y = dice.gauss(176,34), dice.gauss(560,90)
            a, l = pi/2+dice.gauss(0,.35), dice.uniform(5,44)*dice.random()
            if 108 < x < 236 and 330 < y < 740:
                stroke(s*x,y,s*(x+cos(a)*l),y+sin(a)*l,FLOOR+.3,dice.uniform(.25,.8),dice.choice((primer,bared,turq[4],turq[3],soil)))
        for _ in range(80): # Grit under the heels and in the corners.
            x, y = dice.gauss(190,44), dice.uniform(330,720)
            if 104 < x < 262:
                with local(s*x,y,FLOOR+.4,dice.uniform(0,6)):
                    cap(0,0,0,.5+1.7*dice.random()**2,dice.choice((soil,soil,bared,primer)),5)
        # Two lines along the wall of the bay, under their clips.
        for x,r,z,coat in ((252,6.5,9,turq[2]),(238,4.4,7,alloy[2])):
            tube([(s*(x+1.2*sin(y*.03)-(y > 740)*(y-740)*.2),y,FLOOR+z) for y in range(300,FRONT,32)],r,coat,10)
        for y in (352,496,664):
            box(s*245,y,FLOOR+16,36,12,16,alloy[1],2); hexbolt(s*245,y,3.2,FLOOR+16)
        collar((s*252,560,FLOOR+9),(s*252,600,FLOOR+9),((0,8,9,fitting),(8,22,11,alloy[3]),(22,30,9,fitting)))
    plate_ = ccw([(-98.5,319),(98.5,319),(98.5,FRONT-3),(-98.5,FRONT-3)])
    patched(plate_,lambda x,y,d: .1+.5*fbm(x,y,.02,77)+.3*fbm(x,y,.08,78)+.3*exp(-d/5),(turq[0],turq[1],turq[2],primer_low,soil),(-.2,.14,.56,.7),8.4,lambda x,y: (x,y,FLOOR),soft=2)
    for x in (-88,88):
        for y in range(336,760,70):
            rivet(x,y,FLOOR,3.4,turq[3] if y%3 else bared,1.4,8)


def along_skin(s, y, z, h=0):
    """Place on the wall of a bay, `h` inward."""
    return (s*(skin(y,z)-h),y,z)


def bays():
    """Round walls beside the feet: turquoise frames with quilted covers between them."""
    top, low = -560, FLOOR-3
    for s in (-1,1):
        def sheet_(y0, y1, z0, z1, field, coats, levels, step, lift):
            patched([(-s*y0,z0),(-s*y1,z0),(-s*y1,z1),(-s*y0,z1)],lambda u,z,d: field(-s*u,z,d),coats,levels,step,lambda u,z: along_skin(s,-s*u,z,lift(-s*u,z)),soft=3)
        with kept():
            sheet_(742,800,low,top,enamelled(.014,s*3+50),ENAMELLED[:4],LEVELS[:3],16,lambda y,z: 0)
            sheet_(800,FRONT+2,low,top,enamelled(.014,s*3+50),dusk[:3],(-.2,.2),26,lambda y,z: 0)
        frames = (792,872,952)
        for y in frames:
            # Hat section: two flanges on the skin and the web between them.
            section = [(-17,.6),(-17,2.4),(-9,3.4),(-7.4,15),(7.4,15),(9,3.4),(17,2.4),(17,.6)]
            heights = [low+2+(top-low-4)*i/22 for i in range(23)]
            rows = [[along_skin(s,y+a,z,h) for a,h in (section if s < 0 else section[::-1])] for z in heights]
            first, n = len(vertices), len(section)
            for row in rows:
                vertices.extend(frame_() @ Vector(p) for p in row)
            for k in range(len(rows)-1):
                for i in range(n-1):
                    a = first+k*n+i
                    face((a,a+1,a+n+1,a+n),turq[2] if 2 <= i <= 4 else turq[1],False)
            for z in range(-884,-600,24):
                for a in (-13,13):
                    with laid(along_skin(s,y+a,z,2.9),(0,-s,0),(0,0,1)):
                        rivet(0,0,0,2.9,turq[3] if (z+a)%5 else bared,1.5,8)
            worn([along_skin(s,y-7.4,z,15.2) for z in range(-890,-640,20)],16,primer,(.3,.9),(3,24))
        for y0,y1 in zip(frames,frames[1:]):
            a, b = y0+18, y1-18
            outline = ccw(pill((a+b)/2,-752,b-a,262,9,4))
            off = border(outline)
            def puffed(y, z):
                d = max(0,off(y,z))
                ruffle = 2.2*sin(z*.34+2.4*noise.noise(Vector((z*.05,y0,s))))*exp(-d/5)
                return 1.5+10*(1-exp(-d/7))-3.4*exp(-((d-7)/1.7)**2)+ruffle+1.6*fbm(y,z,.03,y0)+3*noise.noise(Vector((z*.03,y0*.1,3)))
            sheet_2 = [(-s*y,z) for y,z in outline]
            patched(sheet_2,lambda u,z,d: .6*fbm(-s*u,z,.03,y0+2)+.3*fbm(-s*u,z,.14,y0+3)+.35*exp(-d/4)-.2,felt,even(-.4,.4,4),7,lambda u,z: along_skin(s,-s*u,z,puffed(-s*u,z)),soft=9)
            run = [(y,z) for y,z in inset(outline,7.4)]
            line = [Vector(along_skin(s,y,z,puffed(y,z)+.5)) for y,z in dense(run,5)]
            for p,q in zip(line[::2],line[1::2]): # White thread around each cover.
                seam_dash(p,q,None,Vector((-s,0,0)),cotton,.95)
            if y0 == frames[0]: # Part number on the first one.
                with laid(along_skin(s,(a+b)/2,-700,puffed((a+b)/2,-700)+2.4),(0,0,1),(0,s,0)):
                    say(0,0,'5-1036' if s < 0 else '5-1037',11,.4,red_ink)


def under_panel():
    """The dark behind and under the instruments, closed on every side."""
    top = -560
    wide = skin(FRONT,-700)+34
    with kept():
        with aft(0,FRONT,0):
            patched([(-wide,FLOOR-4),(wide,FLOOR-4),(wide,top+2),(-wide,top+2)],lambda u,w,d: fbm(u,w,.01,3)+.4*fbm(u,w,.05,6),dusk[:3],(-.1,.36),40,flat=True,soft=9)
        for z,way in ((top,-1),(top+4,1)):
            quad([(-336,742,z),(336,742,z),(wide+4,FRONT+4,z),(-wide-4,FRONT+4,z)],dusk[0],(0,0,way))
        for s in (-1,1): # Outside of the bays, which daylight would pass.
            quad([(s*336,742,FLOOR-4),(s*336,800,FLOOR-4),(s*336,800,top+4),(s*336,742,top+4)],dusk[0],(s,0,0))
            quad([(s*336,800,FLOOR-4),(s*(wide+4),FRONT+4,FLOOR-4),(s*(wide+4),FRONT+4,top+4),(s*336,742,top+4)],dusk[0],(s,0,0))
        quad([(-wide,FRONT+4,FLOOR-4),(wide,FRONT+4,FLOOR-4),(wide,FRONT+4,top+4),(-wide,FRONT+4,top+4)],dusk[0],(0,1,0))
    with aft(0,FRONT-.4,0):
        for w in (-700,-820):
            solid(ccw(pill(0,w,420,22,3,2)),0,9,dusk[1],3)
            for k in range(8):
                rivet(-180+k*52,w,9,3.2,dusk[3],1.6)
        for u in (-130,0,130):
            solid(ccw(pill(u,-740,18,300,3,2)),0,14,dusk[1],2.6)
    # Cable looms and a hose that cross above the feet.
    for x0,x1,y,z,r,coat in ((-300,-70,868,-640,17,olive_sleeve),(70,300,872,-644,16,grey_sleeve),(-290,-110,930,-690,11,rubber),(110,290,925,-700,12,tan_sleeve)):
        run = arc([(x0,y+30,z+30),(x0+(x1-x0)*.3,y,z),(x0+(x1-x0)*.7,y-4,z-8),(x1,y+30,z+22)],6)
        tube(run,r,coat,10)
        for i in range(2,len(run)-2,5):
            d = (run[i+1]-run[i]).normalized()
            rod(run[i]-d*5,run[i]+d*5,r+1.6,saddle[0],12)
    for s in (-1,1): # Rod from each pedal into the nose, past a boxed gearbox.
        rod((s*120,850,-690),(s*104,FRONT,-716),8,alloy[2],14)
        collar((s*120,850,-690),(s*104,FRONT,-716),((26,52,11,fitting),(52,64,9.6,cast_low)))


def pedals():
    for s in (-1,1):
        pedal(s)
    for x0,x1 in ((-258,-100),(100,258)): # Shaft on which they swing.
        rod((x0,842,-668),(x1,842,-668),13,alloy[1],22)


def pedal(s):
    """Drum with sharp pyramids that grip the shoe, between two cheeks; leather loops over it."""
    x, half, r = s*172, 62, 27
    spot = (x,776,-752)
    with laid(spot,(0,-1,0),(0,0,1)): # Local z runs along x, and x toward the pilot.
        loft([oval(0,0,h,q,q,30) for h,q in ((-half,r),(half,r))],casting)
        rows, cols = 26, 30
        for i in range(rows):
            a0 = tau*i/rows
            if -.8 < cos(a0+.1) and sin(a0) > -.95:
                for j in range(cols):
                    a = a0+(j%2)*pi/rows
                    h0, w = -half+2+(j+.5)*(2*half-4)/cols, (2*half-4)/cols
                    first = len(vertices)
                    for da,dh in ((-pi/rows,0),(0,-w),(pi/rows,0),(0,w)):
                        vertices.append(frame_() @ Vector(((r-.1)*cos(a+da),(r-.1)*sin(a+da),h0+dh)))
                    vertices.append(frame_() @ Vector(((r+2.5)*cos(a),(r+2.5)*sin(a),h0)))
                    bright = noise.noise(Vector((i*.35,j*.3,s*4)))+dice.gauss(0,.18)
                    for k in range(4):
                        face((first+k,first+(k+1)%4,first+4),alloy[4] if k == 1 and bright > -.1 else alloy[3] if bright > .1 and k in (0,2) else alloy[1] if bright > -.25 else cast_low)
        cheek = ccw(rounded([(-38,-30),(8,-34),(31,-16),(33,16),(14,36),(-22,42),(-46,18)],9,4))
        for h in (-half-5,half):
            solid(cheek,h,h+5,cast_low,1.4)
            chips(inset(cheek,1),h+5,14,steel,(.4,1.1),(3,14))
        for e in (-1,1):
            turned(0,0,[(11,e*(half+5)),(11,e*(half+8)),(7,e*(half+9))][::e],fitting,18)
            cap(0,0,half+9,7,steel,14) if e > 0 else None
    # Carrier behind the drum, with its adjusting screw and the arm up to the shaft.
    for e in (-1,1):
        u = x+e*(half+3)
        beam = [(0,-9),(0,9)]
        rod((u,790,-748),(u,838,-672),8,cast_low,12)
        box(u,838,-652,16,34,34,cast_low,4)
    rod((x-half,806,-742),(x+half,806,-742),7,alloy[2],14)
    with laid((x,812,-742),(1,0,0),(0,0,1)):
        solid(ccw(pill(0,0,44,26,4,3)),-6,10,turq[1],2)
    # Brown loop over the shoe, thick hide with pale edges, and the heel strap behind it.
    for (rise,out,y,w) in ((70,half+3,744,30),):
        pts = [Vector((x+a,y_,z)) for a,y_,z in ((-out,772,-752),(-out-5,y+12,-722),(-out+2,y+2,-752+rise*.82),(-out*.5,y-4,-752+rise+4),(0,y-6,-752+rise+8),(out*.5,y-4,-752+rise+4),(out-2,y+2,-752+rise*.82),(out+5,y+12,-722),(out,772,-752))]
        rows = web(pts,w,(0,1,.34),(0,0,1),4.4,8,7,(saddle[1],saddle[1],saddle[2]),.5,.9,s*3,both=True,edges=False)
        for off in (-11.5,11.5):
            sew(rows,[(.04,off),(.96,off)],cotton,.8,2.9)
        for e in (0,-1):
            c,u,m = rows[e]
            with laid((c.x+(-1 if e == 0 else 1)*3.4,c.y,c.z+8),(0,1 if e else -1,0),(0,0,1)):
                solid(ccw(pill(0,0,30,20,3,3)),-1,2.6,alloy[2],.8); fast(-8,0,2.8,2.6); fast(8,0,2.8,2.6)


# --- Pan of the seat ----------------------------------------------------------------------------------------------
PAN = [(326,-800),(326,-744),(306,-732),(214,-728),(150,-741),(40,-745),(-60,-728),(-150,-706),(-206,-650),(-262,-560),(-300,-560),(-300,FLOOR+3),(300,FLOOR+3)]


def scraped(scale, seed, edge=.6, reach=4, base=0.):
    """Wear of the blue-grey enamel for the levels SCRAPED."""
    return lambda x,y,d: base+.5*fbm(x,y,scale,seed)+.3*fbm(x,y,scale*6,seed+5)+edge*exp(-d/reach)*(.5+1.1*noise.noise(Vector((x*.06,y*.06,seed+20))))


SCRAPED = (*sage[:4],primer,bared)
MARKS = (-.34,-.04,.34,.66,.86)


def pan():
    for s in (-1,1):
        outline = rounded(PAN,8,3)
        carved(outline,s*217-1.8,s*217+1.8,scraped(.018,s*4+6),SCRAPED,MARKS,11,sage[3],.8,coarse=s,soft=3)
        lip = [Vector((s*217,y,z)) for y,z in outline if z > -746 and y > -210]
        lip.sort(key=lambda p: -p.y)
        tube(lip,3,sage[3],8)
        worn([p+Vector((0,0,2.6)) for p in lip],40,steel,(.3,.9),(4,34))
        worn([p+Vector((-s*2,0,1.8)) for p in lip],20,bared,(.3,.9),(4,30))
        for y in (300,232,120,20,-70):
            with beside(s*215.2,y,-766,-s):
                hexbolt(0,0,3.2,0,alloy[2])
        # Bare angle at the front corner, polished by the calves.
        plate_ = rounded([(232,-806),(338,-806),(338,-716),(322,-704),(240,-713)],5,3)
        carved(plate_,s*224-1.6,s*224+1.6,lambda y,z,d: .5*fbm(y,z,.03,s*2)+.3*fbm(y,z,.14,7)+.5*exp(-d/5)*(z+770)/50,alloy,even(-.5,.6,6),6.5,alloy[3],.7,soft=9)
        rod((s*219,262,-728),(s*229,262,-728),5,fitting,14)
        rod((s*219,318,-728),(s*229,318,-728),5,fitting,14)
    # Floor of the pan, its front board and the well of the firing handles.
    with kept():
        quad([(-215,-262,-790),(215,-262,-790),(215,320,-790),(-215,320,-790)],sage[0],(0,0,1))
    for x0,x1 in ((-216,-80),(80,216)):
        with ahead(0,322,0):
            patched([(-x1,FLOOR+1),(-x0,FLOOR+1),(-x0,-786),(-x1,-786)],scraped(.02,x0*.1,.6),SCRAPED,MARKS,12,flat=True,soft=3)
            for u in (x0+16,x1-16):
                for v in (-884,-800):
                    fast(-u,v,3.2,.4,sage[1],fitting)
    for s in (-1,1):
        quad([(s*80,322,FLOOR+1),(s*80,246,FLOOR+1),(s*80,246,-778),(s*80,322,-778)],sage[0],(-s,0,0))
    quad([(-80,246,FLOOR+1),(80,246,FLOOR+1),(80,246,-778),(-80,246,-778)],sage[0],(0,1,0))


def shins():
    """Before the seat: scraped steps of alloy, black deflectors with their leather tongues, cords to the consoles."""
    for s in (-1,1):
        with laid((s*141,375,-803),(1,0,0),(0,1,-.16)):
            step_ = ccw(rounded([(-48,-46),(48,-46),(43,45),(-43,45)],5,3))
            solid(step_,-3,0,alloy[2],.6)
            patched(inset(step_,.6),lambda x,y,d: .1+.34*fbm(x,y,.02,s*3+2)+.3*fbm(x*2.2,y*.7,.13,s*6)+.35*exp(-d/4)-.4*exp(-((y+40)/12)**2),alloy,even(-.55,.6,6),4.4,lambda x,y: (x,y,.3),flat=True,soft=9)
            worn([(-43,45,0),(43,45,0)],14,steel,(.4,1),(4,26))
            for u in (-36,36):
                fast(u,-34,3,.3,alloy[1],fitting)
            rod((-46,-49,-2),(46,-49,-2),4.4,fitting,12)
            for h in (-30,0,30):
                rod((h-9,-49,-2),(h+9,-49,-2),6,cast_low,12)
            box(0,-10,-3,70,60,70,sage[0],3)
        # Deflector of the calf.
        a, b, c = Vector((s*196,342,-816)), Vector((s*256,352,-808)), Vector((s*206,462,-712))
        with laid((a+b)/2+(c-a)/2,(b-a)*s,c-a):
            plate_ = ccw(rounded([(-33,-76),(33,-76),(36,58),(24,76),(-26,76),(-36,62)],9,4))
            solid(plate_,-4,0,gloss,1)
            patched(inset(plate_,1),lambda x,y,d: .4*fbm(x,y,.03,s*9)+.25*fbm(x,y,.13,s*5)+.72*exp(-d/2.6)*(.4+1.3*noise.noise(Vector((x*.07,y*.07,s*4)))),(gloss,gloss_pale,cast_low,bared),(.18,.5,.8),5,lambda x,y: (x,y,.25),flat=True)
            chips(plate_,.3,26,steel,(.3,1),(2,14))
            for x,y in ((-22,-60),(22,-60),(0,60)):
                hexbolt(x,y,3.4,.2,cast_low)
            rod((-36,-80,-3),(36,-80,-3),5,fitting,12)
        rod((s*212,336,-822),(s*212,336,-790),7,sage[2],12)
        # Tongue: a leather paddle sewn around, hung forward on a cord.
        foot, tip = Vector((s*238,470,-712)), Vector((s*256,640,-632))
        d = (tip-foot).normalized()
        look = -(foot+tip)/2
        n = (look-d*look.dot(d)).normalized()+Vector((-s*.45,0,0))
        n = (n-d*n.dot(d)).normalized()
        long = (tip-foot).length
        with laid(foot,d.cross(n),d):
            half = [(13,-12),(14,10),(23,34),(31,74),(33,110),(29,146),(17,178),(7,196),(5,long)]
            outline = ccw(loop([(w,t) for w,t in half]+[(-w,t) for w,t in half[::-1]],4))
            off = border(outline)
            swell = lambda x,y: 1+5*(1-exp(-max(0,off(x,y))/5))-1.8*exp(-((off(x,y)-5.4)/1.4)**2)+1.6*fbm(x,y,.03,s*7)+2.4*sin(y*.035+s)
            patched(outline,lambda x,y,d: .5*fbm(x,y,.026,s*4)+.3*fbm(x,y,.12,s*8)+.3*exp(-d/4)*(.3+noise.noise(Vector((x*.05,y*.05,2)))),tongue,even(-.5,.5,5),5,lambda x,y: (x,y,swell(x,y)),soft=9)
            skirt(outline,swell,5,tongue[0])
            run = inset(outline,5.4)
            stitches(run+run[:1],lambda x,y: swell(x,y)+.5,4.6,2.7,cotton,.6)
            with local(0,-6,4):
                solid(ccw(pill(0,0,30,20,3,3)),0,2.4,alloy[2],.6)
                for u in (-9,9):
                    fast(u,0,2.8,2.4)
        rope([tip+d*-6,tip+Vector((s*3,40,-1)),Vector((s*264,741,-638))],2.3,cotton,6)


# --- Cushion -----------------------------------------------------------------------------------------------------
def loop(points, n=7):
    """Smooth closed outline through a few places."""
    pts = [Vector((*p,0)) for p in points]
    run = arc(pts[-2:]+pts+pts[:2],n)[2*n:(2+len(pts))*n]
    return [(p.x,p.y) for p in run]


def slit(points, w, n=7):
    """Narrow opening along a path, pointed at both ends."""
    run = [Vector((p.x,p.y)) for p in arc([(*p,0) for p in points],n)]
    left, right = [], []
    for i,p in enumerate(run):
        d = (run[min(i+1,len(run)-1)]-run[max(i-1,0)]).normalized()
        q = Vector((-d.y,d.x))*w*(.12+.88*sin(pi*i/(len(run)-1))**.6)
        left.append(tuple(p+q)); right.append(tuple(p-q))
    return ccw(left+right[::-1])


SEATING = ccw(rounded([(-206,-232),(206,-232),(206,96),(184,100),(184,164),(205,168),(200,300),(84,302),(68,250),(-68,250),(-84,320),(-199,318)],15,5))
GROMMET = ccw([(139+15*cos(i*tau/22),258+10.5*sin(i*tau/22)) for i in range(22)])
TEAR = ccw([(-52+(13+5*noise.noise(Vector((i*.8,1,3))))*cos(i*tau/18),-38+(8+5*noise.noise(Vector((i*.9,4,1))))*sin(i*tau/18)) for i in range(18)])
SLITS = [slit([(-7,226),(-3,190),(-8,140),(-5,96),(-7,52)],3.6),slit([(-194,232),(-168,238),(-136,260)],2.6),slit([(138,20),(141,74),(139,108),(150,121),(176,123)],2.8,5),GROMMET,TEAR]
seat_edge, slit_edge = border(SEATING), border(SEATING,SLITS)
crumple = {}


def fold_lines():
    """Creases of the leather: across the lap, out of the front corners and from the ends of the slits."""
    out = []
    def add(x, y, turn, long, deep, wide, bend=0):
        pts = []
        for k in range(6):
            t = k/5-.5
            pts.append((x+cos(turn)*long*t-sin(turn)*bend*long*(t*t-.25),y+sin(turn)*long*t+cos(turn)*bend*long*(t*t-.25)))
        out.append((pts,deep,wide))
    for s in (-1,1):
        for k in range(5):
            add(s*(150-k*9),270-k*30+dice.uniform(-8,8),s*(-.5+.16*k)+dice.uniform(-.12,.12),dice.uniform(56,108),dice.uniform(2.2,4),dice.uniform(6,10),dice.uniform(-.3,.3))
        for k in range(7):
            add(s*dice.uniform(70,170),dice.uniform(-205,40),dice.uniform(-.5,.5)+(pi/2 if k%3 == 0 else 0),dice.uniform(50,130),dice.uniform(1.4,3.2),dice.uniform(6,13),dice.uniform(-.4,.4))
    for k in range(9):
        add(dice.uniform(-60,60),dice.uniform(-200,180),dice.uniform(-.9,.9),dice.uniform(40,120),dice.uniform(1.2,2.8),dice.uniform(6,11),dice.uniform(-.4,.4))
    return [([(*a,*b,j/(len(pts)-1),1/(len(pts)-1)) for j,(a,b) in enumerate(zip(pts,pts[1:]))],deep,wide,
        (min(p[0] for p in pts)-30,max(p[0] for p in pts)+30,min(p[1] for p in pts)-30,max(p[1] for p in pts)+30)) for pts,deep,wide in out]


folds = fold_lines()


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
        total += k*deep*(-exp(-(d/(wide*.5))**2)+.6*exp(-((d-wide*1.5)/wide)**2))
    return total


def cushion(x, y):
    key = (round(x,2),round(y,2))
    if key not in crumple:
        z = -754+y*.03
        z -= 7*(exp(-((x-98)/56)**2)+exp(-((x+98)/56)**2))*soft_step((y+220)/130) # Where the thighs lie.
        z += creased(x,y)+2.6*fbm(x,y,.011,3,2)+.5*fbm(x,y,.06,8,2)
        z -= 15*exp(-(322-y)/16) if y > 200 else 0 # Drawn over the front of the pan.
        d = max(0,slit_edge(x,y))
        z -= 2.4*exp(-((max(0,seat_edge(x,y))-10)/2.2)**2) # Seam around it.
        base = -784+y*.03
        crumple[key] = base+(z-base)*(1-(1-min(1,d/15))**2.4*.72)
    return crumple[key]


def rest(x, y):
    """Height of what lies on the cushion: it spans the creases and slits."""
    return max(cushion(x+r*cos(i*tau/8),y+r*sin(i*tau/8)) for r in (0,10,20) for i in range(8 if r else 1))+1.4


def cushion_():
    def rubbed(x, y, d):
        crest = cushion(x,y)-(cushion(x-8,y)+cushion(x+8,y)+cushion(x,y-8)+cushion(x,y+8))/4
        stain = -.55*exp(-((x-60)/52)**2-((y-90)/46)**2)-.6*exp(-((x+120)/40)**2-((y-190)/60)**2)-.4*exp(-((x-150)/50)**2-((y+120)/70)**2)
        shine = .42*exp(-((abs(x)-112)/50)**2-((y-262)/46)**2)+.3*exp(-((x+40)/60)**2-((y+20)/50)**2)
        return .1+.62*fbm(x,y,.012,21)+.42*fbm(x,y,.045,22)+.24*fbm(x,y,.17,23)+.17*crest+stain+shine-.5*exp(-d/4)+.34*exp(-((d-16)/7)**2)
    patched(SEATING,rubbed,hide,even(-.95,1.05,9),4.6,lambda x,y: (x,y,cushion(x,y)),holes=SLITS,soft=9)
    skirt(SEATING,cushion,30,hide[1])
    for hole in SLITS: # Thickness of the leather and the stuffing that shows below.
        skirt(hole[::-1] if False else hole,cushion,9,lining)
    for hole in SLITS[:1]+SLITS[4:]:
        x0, x1, y0, y1 = (f(p[i] for p in hole)+k for i in (0,1) for f,k in ((min,-6),(max,6)))
        patched([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda x,y,d: fbm(x,y,.07,3),(canvas[1],lining,twine),(-.2,.3),5,lambda x,y: (x,y,cushion(x0-8,y)-11+2*fbm(x,y,.1,6)))
        for _ in range(40): # Torn threads along the slit.
            a, b = hole[dice.randrange(len(hole))]
            p = Vector((a,b,cushion(a,b)-1))
            tube([p,p+Vector((dice.uniform(-3,3),dice.uniform(-3,3),dice.uniform(-1,2.6))),p+Vector((dice.uniform(-6,6),dice.uniform(-6,6),dice.uniform(-3,3)))],.3,dice.choice((lining,twine,cotton)),4)
    # Oval eye with its screw, sewn in cloth.
    with local(139,258,cushion(139,284)-6):
        solid(ccw(pill(0,0,40,30,10,4)),-1,0,canvas[1],.2)
        turned(0,0,[(8,0),(8,2),(6.6,3),(3,3.2)],brass_low,20); cap(0,0,3.1,3.4,cast_low,12); stroke(-3,-1,3,1,3.4,.9,shroud)
    run = [(139+21*cos(i*tau/30),258+16*sin(i*tau/30)) for i in range(31)]
    tube([(x,y,cushion(x,y)+.3) for x,y in run],1.3,hide[1],6)
    cord(inset(SEATING,2)[::2],lambda x,y: cushion(x,y)+.2,2.2,hide[3])
    seam = dense(inset(SEATING,10),10)
    stitches(seam+seam[:1],lambda x,y: cushion(x,y)+.5,5.8,3.5,twine,.7)
    for hole in SLITS[:3]:
        ring_ = ccw(inset(hole,-4.6))
        stitches(ring_+ring_[:1],lambda x,y: cushion(x,y)+.5,5,3,twine,.6)
    # Dry cracks and scuffs.
    for _ in range(190):
        x, y = (dice.choice((-1,1))*dice.gauss(120,40),dice.gauss(262,30)) if dice.random() < .55 else (dice.uniform(-195,195),dice.uniform(-220,300))
        turn, pts = dice.uniform(0,pi), [(x,y)]
        for _ in range(dice.randint(1,3)):
            turn += dice.uniform(-.9,.9); l = dice.uniform(2,8)
            pts.append((pts[-1][0]+l*cos(turn),pts[-1][1]+l*sin(turn)))
        if all(slit_edge(*p) > 8 for p in pts):
            tone = dice.choice((hide[0],hide[1],hide[8],hide[7]))
            for p,q in zip(pts,pts[1:]):
                a_, b_ = (Vector((*k,cushion(*k)+.35)) for k in (p,q))
                seam_dash(a_,b_,None,Vector((0,0,1)),tone,dice.uniform(.2,.45))
    # Press studs at the corners.
    for x,y in ((-180,294),(182,278),(-184,-206),(184,-206),(-186,60),(186,-60)):
        with local(x,y,cushion(x,y)-.4):
            turned(0,0,[(6.4,0),(6.2,1.6),(4.6,2.6)],brass,18); cap(0,0,2.6,4.6,brass_low,14); cap(0,0,2.8,1.8,shroud,8)


def leads():
    """Two black leads with plugs that lie over the front of the cushion."""
    on = lambda pts,r: [Vector((x,y,rest(x,y)+r*(.9 if h == 0 else 1)+h)) for x,y,h in pts]
    main = [Vector((-224,-52,-700)),Vector((-225,-40,-664)),Vector((-214,-8,-646)),Vector((-192,26,-672)),Vector((-166,50,-716))]+on([(-132,68,0),(-92,88,0),(-54,122,0),(-8,146,0),(44,160,0),(92,184,0),(122,206,0)],4.6)
    run = arc(main,7)
    tube(run,4.6,rubber,10)
    for i in (26,46,62):
        d = (run[i+1]-run[i]).normalized(); rod(run[i]-d*6,run[i]+d*6,5.2,shroud,12)
    a, b = run[-1], run[-1]+Vector((42,26,1.5))
    collar(a,b,((-8,3,6.4,rubber),(3,8,7.4,cast_low),(8,31,8.4,olive[0]),(31,35,9.2,cast_grey),(35,49,7.8,alloy[3])))
    second = arc([run[52]+Vector((0,-1,-1))]+on([(40,138,0),(82,142,0),(112,150,0)],4.2),7)
    tube(second,4.2,rubber,10)
    a, b = second[-1], second[-1]+Vector((40,13,.8))
    collar(a,b,((-8,2,5.8,rubber),(2,7,8,fitting),(7,20,7.2,nickel),(20,30,9.4,nickel),(30,41,7.6,alloy[3])))
    d = (b-a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
    for i in range(18): # Knurled ring.
        q = u*cos(i*tau/18)+v*sin(i*tau/18)
        rod(a+d*20.5+q*9.2,a+d*29.5+q*9.2,1,alloy[4],5)
    # A thin grey wire beside them.
    tube(arc([Vector((-226,-84,-704)),Vector((-222,-78,-676)),Vector((-208,-52,-672)),Vector((-194,-20,-716))]+on([(-172,20,0),(-150,72,0),(-164,120,0),(-190,150,0)],2)+[Vector((-212,166,-742))],7),2,grey_sleeve,8)


# --- Firing handles ------------------------------------------------------------------------------------------------
def handles():
    """Two flat loops between the thighs that open in a V: orange frames around dark red grips."""
    for s in (-1,1):
        foot, top = Vector((s*15,288,-786)), Vector((s*96,376,-642))
        d = (top-foot).normalized()
        look = -(foot+top)/2
        m = (look-d*look.dot(d)).normalized()+Vector((-s*.3,0,0))
        m = (m-d*m.dot(d)).normalized()
        long = (top-foot).length
        used = lambda q: (lambda x,y,e: .45*fbm(x,y,.05,s*6+q)+.3*fbm(x,y,.2,s*3+q)+.7*exp(-e/1.8)*(.35+1.2*noise.noise(Vector((x*.1,y*.1,s*5+q)))))
        with laid(foot,d.cross(m),d): # Local y along the grip, z toward the pilot.
            outer, inner = ccw(pill(0,long/2,27,long,5,4)), ccw(pill(0,long/2+4,17,long-26,3.4,4))
            hoop_solid(outer,inner,9,orange[2],1.2)
            with local(0,0,4.5):
                n = len(outer)
                patched(inset(outer,1.2),used(0),orange,(-.34,.3,.62),4,lambda x,y: (x,y,.12),flat=True,holes=[inset(inner,-1.2)])
            solid(ccw(pill(0,long/2+4,17.4,long-25.6,3.4,4)),-5,2,ruby[1],.8)
            patched(inset(ccw(pill(0,long/2+4,17,long-26,3.4,4)),.8),used(3),ruby,(-.2,.34,.7),4,lambda x,y: (x,y,2.2),flat=True)
            chips(outer,4.6,26,lining,(.3,.8),(2,14)); chips(outer,4.6,12,steel,(.25,.6),(2,8))
            with local(0,long/2+4,2.5,pi/2 if s < 0 else -pi/2):
                say(-30*(1 if s < 0 else -1),0,'НЕ НАЖИМАТЬ!',5.6,.1,orange[3]); say(36*(1 if s < 0 else -1),0,'КАТАПУЛЬТА',5,.1,orange[3])
        # Second bar of the loop, seen behind the first.
        with laid(foot,d,m): # x along the grip, y toward the pilot, z across.
            outer = rounded([(-4,-4),(-4,-16),(40,-30),(long-30,-58),(long-8,-56),(long,-36),(long,-4)],7,4)
            inner = rounded([(16,-11),(20,-14),(42,-21.5),(long-32,-49),(long-13,-47.5),(long-8,-36),(long-8,-11)],3,4)
            hoop_solid(ccw(outer),ccw(inner),17,orange[1],1.6)
            worn([(20,-20.4,8.5),(long-30,-56,8.5)],16,lining,(.3,.8),(3,18)); worn([(20,-20.4,-8.5),(long-30,-56,-8.5)],16,lining,(.3,.8),(3,18))
            for h in (-7.4,7.4):
                hexbolt(long-16,-28,3.2,h+1) if h > 0 else None
    # Gear box on which they stand, its cable and the brown couplings beside it.
    box(0,288,-792,84,58,70,cast_low,6)
    box(0,288,-784,52,40,16,casting,5)
    for x in (-34,34):
        for y in (268,308):
            hexbolt(x,y,3.6,-792,fitting)
    rod((-30,288,-781),(30,288,-781),8,fitting,18)
    for x in (-24,24):
        rod((x-3,288,-781),(x+3,288,-781),12,cast_grey,18)
    corrugated([(-52,262,-772),(-62,290,-776),(-62,320,-800),(-55,332,-846),(-58,328,-890)],11,rubber,5,6,12)
    corrugated([(-66,254,-790),(-74,284,-800),(-77,314,-828),(-78,320,-884)],8,shroud,5,5,10)
    collar((50,262,-784),(66,322,-772),((0,14,8,brass_low),(14,24,11,saddle[2]),(24,40,9.4,lining),(40,48,11.4,brass_low),(48,60,7.4,cast_low)))
    tube(arc([(64,316,-774),(70,336,-784),(70,344,-830),(68,338,-892)],5),5,tan_sleeve,10)
    collar((34,258,-778),(48,310,-768),((0,20,6,cast_low),(20,34,8,saddle[3]),(34,44,6.6,brass_low)))
    rope([(8,300,-776),(20,320,-790),(15,333,-838),(12,330,-892)],2,alloy[3],6)


# --- Plates beside the arms ------------------------------------------------------------------------------------------
def drop_shape(a, r, b, q, n=18):
    """Outline around two circles."""
    (x0,y0), (x1,y1) = a, b
    way, bend = atan2(y1-y0,x1-x0), acos((r-q)/hypot(x1-x0,y1-y0))
    out = [(x0+r*cos(way+bend+(2*pi-2*bend)*i/n),y0+r*sin(way+bend+(2*pi-2*bend)*i/n)) for i in range(n+1)]
    return ccw(out+[(x1+q*cos(way-bend+2*bend*i/n),y1+q*sin(way-bend+2*bend*i/n)) for i in range(n+1)])


AXIS = (Vector((316,-672)),Vector((62,-768))) # Middles of the round ends: forward, up.
GUARD = drop_shape(AXIS[0],55,AXIS[1],30)


def guards():
    """Hinged black plates that keep the arms in; the right one carries the red instruction."""
    turn = atan2(AXIS[0].y-AXIS[1].y,AXIS[0].x-AXIS[1].x)
    for s in (-1,1):
        def used(y, z, d):
            return .42*fbm(y,z,.018,s*12)+.3*fbm(y,z,.11,s*5)+.78*exp(-d/2.2)*(.4+1.3*noise.noise(Vector((y*.06,z*.06,s*6))))
        with local(s*233,0,-790), local(0,0,0,s*.075,'Y'), local(0,0,790):
            lo, hi = (-4.5,3.5) if s > 0 else (-3.5,4.5)
            carved(GUARD,lo,hi,used,(gloss,gloss_pale,cast_low,bared),(.24,.56,.84),6.4,gloss_pale,1.4,coarse=s)
            inside = lo if s > 0 else hi
            edge = [Vector((inside+s*1.2,y,z)) for y,z in GUARD]
            worn(edge,80,steel,(.25,.8),(2,20)); worn(edge,40,cast_grey,(.3,.9),(3,26))
            with beside(inside,0,0,-s):
                flip = lambda y: -s*y
                place = lambda t, off=0: (flip(AXIS[1].x+(AXIS[0].x-AXIS[1].x)*t-sin(turn)*off),AXIS[1].y+(AXIS[0].y-AXIS[1].y)*t+cos(turn)*off)
                tilt = turn if s < 0 else -turn
                if s < 0:
                    with local(*place(.34,26),.4,tilt):
                        say(0,0,'НЕ НАСТУПАТЬ!',13,.3,dim_ink)
                    with local(*place(.56),0):
                        turned(0,0,[(17,0),(16,2),(12,2.6)],gloss_pale,26); hexbolt(0,0,7,2.4,alloy[3])
                    for t,off in ((.05,0),(.93,26),(.93,-26)):
                        with local(*place(t,off),0):
                            fast(0,0,4,0,casting,cast_grey)
                else:
                    with local(*place(.1,2),.4,tilt):
                        say(0,7,'НЕ НА-',10,.3,dim_ink); say(0,-7,'СТУПАТЬ!',10,.3,dim_ink)
                    instruct(place,tilt)
        # Arm of the hinge down to the pan.
        rod((s*219,188,-748),(s*233,188,-748),9,cast_low,20)
        rod((s*219,188,-748),(s*236,188,-748),5,fitting,14)
        rod((s*219,70,-768),(s*233,70,-768),8,cast_low,18)
    # Folding pin of the right plate: a steel tongue and a ribbed brass one.
    with laid((231,352,-614),(0,-1,0),(0,.16,1)):
        solid(ccw(rounded([(-4,-16),(12,-16),(14,26),(-2,30)],2.4,3)),-2,1,alloy[4],.6)
        solid(ccw(rounded([(-17,-16),(-5,-16),(-4,27),(-15,24)],2.4,3)),-3,3,brass,.6)
        for k in range(10):
            stroke(-15.5,-9+k*3.4,-5.4,-9+k*3.5,3.3,1,brass_low)


def instruct(place, tilt):
    """Red plate with the words about the emergency handle."""
    (x0,y0), (x1,y1) = place(.28), place(1)
    red_ = drop_shape((x1,y1),46,(x0,y0),36)
    off = border(red_)
    used = lambda x,y,d: .1+.4*fbm(x,y,.02,4)+.34*fbm(x,y,.1,8)+.5*exp(-d/2.4)*(.3+1.1*noise.noise(Vector((x*.08,y*.08,6))))
    solid(red_,-.4,1,scarlet[0],.5)
    patched(inset(red_,.5),used,scarlet,(-.24,.2,.72),4.6,lambda x,y: (x,y,1.15),flat=True)
    chips(red_,1.2,26,alloy[3],(.3,.9),(2,12))
    with local((x0+x1)/2,(y0+y1)/2,1.4,tilt):
        for k,(words,size) in enumerate((('ОСТОРОЖНО!',7.4),('РУЧКА АВАРИЙНОГО ОТКРЫТИЯ ЗАМКОВ',6),('ПЛОМБИРОВАТЬ СТАЛЬНОЙ ПРОВОЛОКОЙ 0,3 ММ',5.4),('ВНИМАНИЕ!',7.4),('ПРИ ОБРЫВЕ ПЛОМБЫ НЕМЕДЛЕННО',6),('ПРОВЕРЬ ЗАКРЫТИЕ ЗАМКОВ',6),('ПРИВЯЗНОЙ СИСТЕМЫ',6))):
            say(-4,32-k*10.8,words,size,.2,ink)
    for t,off_ in ((.3,26),(.3,-26),(.98,0)):
        x, y = place(t,off_)
        if off(x,y) > 5:
            fast(x,y,3.4,1.2,scarlet[0],alloy[2])


def oxygen():
    """Block of the hoses at the pilot's left, and the channel of the suit's handle at the right."""
    with local(-223,-20,-712):
        solid(ccw(pill(0,0,29,152,4,3)),-40,0,alloy[2],1.6)
        patched(inset(ccw(pill(0,0,29,152,4,3)),1.6),lambda x,y,d: .1+.5*fbm(x,y,.05,5)+.35*fbm(x,y,.2,6)+.4*exp(-d/2),alloy,even(-.45,.6,6),4,lambda x,y: (x,y,.2),flat=True,soft=9)
        for y in (-70,70):
            fast(0,y,3.2,.2,alloy[1])
        # Silver union of the thin wire, two sockets, a red tap.
        turned(0,-60,[(9,0),(9,5),(7,6),(7,10)],nickel,6); collar((0,-60,8),(0,-60,22),((0,6,6.4,alloy[4]),(6,14,4,grey_sleeve)))
        turned(0,-32,[(11,0),(11,8),(9,9),(9,14),(7,15)],rubber,24)
        turned(1,26,[(13,0),(13,7),(11.4,9),(11.4,24),(13,25),(13,31),(10,31),(9.4,12)],casting,26); cap(1,26,12,9.6,brass,18)
        rod((0,52,-4),(-2,62,64),8.6,bakelite,20,8); turned(-2,62,[(8,62),(10,63),(10,76),(8,76.6),(7,66)],gloss_pale,22); cap(-2,62,66,7.4,shroud,16)
        for k in range(5):
            rod((-.3*k,53+k*1.8,4+k*12),(-.3*k,53.2+k*1.8,5.4+k*12),9,gloss,18)
        with local(-13,-44,16,.5,'X'):
            turned(0,0,[(5,-16),(5,0),(13,1),(14,4),(13,8),(5,9)],red,20); cap(0,0,9,5,scarlet[1],14)
        box(18,0,-16,7,120,14,sage[2],2)
    # Cloth hoses over the edge of the cushion.
    for k,(y,r,coat,way) in enumerate(((-34,8.4,grey_sleeve,((-196,-44),(-158,-58),(-112,-84),(-66,-118))),(-8,8,tan_sleeve,((-196,-14),(-154,-24),(-104,-44),(-52,-84),(-34,-116))))):
        run = [Vector((-222,y,-712)),Vector((-221,y-1,-690)),Vector((-212,y-4,-680))]+[Vector((a,b,rest(a,b)+r+(3 if i == 0 else 0))) for i,(a,b) in enumerate(way)]
        line = arc(run,6)
        tube(line,r*.94,coat,14)
        for i in range(0,len(line)-1): # Braid of the sleeve, a turn every few millimetres.
            a, b = line[i], line[i+1]
            for j in range(max(1,round((b-a).length/5))):
                p, d = a.lerp(b,j/max(1,round((b-a).length/5))), (b-a).normalized()
                tube([p,p+d*1.7],r,coat,14)
        rod(Vector((-222,y,-713)),Vector((-222,y,-702)),r+3,gloss_pale,20)
        i = len(line)//2
        d = (line[i+1]-line[i]).normalized(); rod(line[i]-d*4,line[i]+d*4,r+.9,red if k == 0 else olive[0],18)
        a = line[-1]; b = a+(line[-1]-line[-3]).normalized()*46
        b.z = max(b.z,rest(b.x,b.y)+r)
        collar(a,b,((-9,3,r+1.4,rubber),(3,11,r+2.6,fitting),(11,27,r+1,cast_low),(27,33,r+3,alloy[3]),(33,44,r-.6,nickel)))
    # Channel with the suit's lines drawn on it.
    with laid((236,-74,-722),(0,-1,0),(-.5,0,1)):
        solid(ccw(pill(0,0,232,46,4,3)),-16,0,gloss,1.4)
        patched(inset(ccw(pill(0,0,232,46,4,3)),1.4),lambda x,y,d: .42*fbm(x,y,.02,8)+.3*fbm(x,y,.12,9)+.6*exp(-d/2.4)*(.3+noise.noise(Vector((x*.07,y*.07,3)))),(gloss,gloss_pale,cast_low,bared),(.24,.56,.84),5.4,lambda x,y: (x,y,.2),flat=True)
        say(-58,8,'НЕ НАСТУПАТЬ!',9,.5,dim_ink)
        for k,words in enumerate(('РУЧКА','ППК-1У','ШЛЕМ')):
            y = 13-k*13
            say(22,y,words,6.4,.5,dim_ink); stroke(44,y,78,y,.5,1,dim_ink)
            for a,b in ((78,86),(86,94)):
                for e in (-1,1):
                    stroke(a,y+e*2.6,b,y+e*2.6,.5,.7,dim_ink)
        for u in (-108,108):
            for v in (-15,15):
                fast(u,v,2.8,.2,casting,cast_grey)
    rod((236,-196,-720),(236,-214,-700),6,alloy[2],14)


# --- Back ----------------------------------------------------------------------------------------------------------
LEAN = .17
AXIS_UP, OUT = Vector((0,-LEAN,1)).normalized(), Vector((0,1,LEAN)).normalized()
HIP = Vector((0,-232,-744))


def back_at(x, w, h=0):
    """Place on the leaning back: to the pilot's right, up along it, out of it."""
    return HIP+Vector((x,0,0))+AXIS_UP*w+OUT*h


def on_back(x=0, w=0, h=0):
    """Frame on the back; its first axis points to the pilot's left."""
    return laid(back_at(x,w,h),(-1,0,0),AXIS_UP)


PANEL = ccw(rounded([(-204,-8),(204,-8),(214,70),(232,300),(235,520),(226,590),(186,626),(122,628),(108,584),(-108,584),(-122,628),(-186,626),(-226,590),(-235,520),(-232,300),(-214,70)],15,4))
panel_edge = border(PANEL)
STEP_U, STEP_W = 64, 82 # Diamonds of the quilting.


def padded(u, w):
    d = max(0,panel_edge(u,w))
    a, b = u/STEP_U+w/STEP_W, u/STEP_U-w/STEP_W
    puff = (abs(sin(pi*a))*abs(sin(pi*b)))**.5
    firm = soft_step((d-10)/16)
    h = 9*(1-(1-min(1,d/12))**2.4)+firm*(11.5*puff-4.6)-2.2*(1-firm)*exp(-((d-9)/1.8)**2)
    pull = firm*(1-puff)*1.1*sin(u*.31+w*.17+3*noise.noise(Vector((u*.03,w*.03,2)))) # Puckers along the seams.
    return h+pull+1.5*fbm(u,w,.008,5)+.5*fbm(u,w,.05,8)


def quilting(run, height, tone, step=6.2, long_=3.7):
    """Stitches along straight seams, where they lie inside the panel."""
    for (x0,y0),(x1,y1) in run:
        n = int(hypot(x1-x0,y1-y0)/step)
        for k in range(n):
            a, b = k/n, (k+long_/step)/n
            p, q = ((x0+(x1-x0)*t,y0+(y1-y0)*t) for t in (a,b))
            if panel_edge(*p) > 11 and panel_edge(*q) > 11:
                seam_dash(Vector((*p,height(*p)+.45)),Vector((*q,height(*q)+.45)),None,Vector((0,0,1)),tone,.7)


def back():
    """Quilted cover on its turquoise board."""
    with on_back():
        def rubbed(u, w, d):
            a, b = u/STEP_U+w/STEP_W, u/STEP_U-w/STEP_W
            puff = (abs(sin(pi*a))*abs(sin(pi*b)))**.42
            grime = -.5*exp(-((u-60)/80)**2-((w-120)/120)**2)*(1+fbm(u,w,.03,5))-.4*exp(-d/6)
            slide = .4*exp(-((abs(u)-178)/24)**2)*(.4+fbm(u*2,w*.4,.03,12))
            return .02+.4*fbm(u,w,.01,2)+.24*fbm(u,w,.05,3)+.2*fbm(u,w,.19,7)+.8*(puff-.6)+grime+slide
        slope = STEP_W/STEP_U
        lines = [((-240,k*STEP_W+e*240*slope),(240,k*STEP_W-e*240*slope)) for k in range(-5,13) for e in (-1,1)]
        patched(PANEL,rubbed,quilt,even(-.85,.85,8),5.8,lambda u,w: (u,w,padded(u,w)),soft=9,seams=lines)
        skirt(PANEL,padded,12,quilt[0])
        cord(inset(PANEL,1.6),lambda u,w: padded(u,w)-.3,2.4,quilt[1])
        seam = dense(inset(PANEL,9),10)
        stitches(seam+seam[:1],lambda u,w: padded(u,w)+.5,5.6,3.4,cotton,.65)
        quilting(lines,padded,cotton)
        # Board behind the cover, its upper edge in sight.
        board = ccw(rounded([(-210,-14),(210,-14),(220,70),(239,300),(242,524),(233,598),(190,635),(117,636),(102,592),(-102,592),(-117,636),(-190,635),(-233,598),(-242,524),(-239,300),(-220,70)],15,4))
        solid(board,-16,-3,turq[1],1.4)
        chips(board,-2.8,70,primer,(.4,1.5),(3,20)); chips(board,-2.7,30,bared,(.3,.8),(3,12))
        # Brass eyelets that hold the cover.
        for u,w in [(s*u,w) for s in (-1,1) for u,w in ((212,590),(220,500),(220,390),(216,270),(207,150),(196,40))]:
            with local(u,w,padded(u,w)-.6):
                turned(0,0,[(8.4,0),(8.2,1.6),(6.6,2.5),(4.6,2),(4,.4)],brass,22); cap(0,0,.6,4.2,brass_low,14); turned(0,0,[(2.4,.6),(2.2,1.6),(.4,1.9)],cast_grey,12)
        # Scuffs of the harness.
        for _ in range(44):
            u, w = dice.choice((-1,1))*dice.gauss(120,46), dice.uniform(30,560)
            a, l = dice.gauss(1.5,.3), dice.uniform(5,26)
            p = [(u,w),(u+cos(a)*l,w+sin(a)*l)]
            if all(panel_edge(*q) > 12 for q in p):
                seam_dash(*(Vector((*q,padded(*q)+.45)) for q in p),None,Vector((0,0,1)),dice.choice((quilt[1],quilt[6],quilt[6])),dice.uniform(.2,.45))


def pods():
    """Dark leather wings at both sides of the back, with what is stencilled on them."""
    for s in (-1,1):
        outline = ccw([(s*x,y) for x,y in loop([(-40,-196),(0,-208),(38,-180),(48,-100),(46,20),(34,110),(6,156),(-28,160),(-48,110),(-52,-60)],5)])
        off = border(outline)
        height = lambda x,y: 2+13*(1-(1-min(1,max(0,off(x,y))/20))**2.2)-2.4*exp(-((off(x,y)-9)/2)**2)+1.4*fbm(x,y,.02,s*9)+1.1*sin(y*.12+2*noise.noise(Vector((x*.04,y*.02,s))))*exp(-off(x,y)/16)
        # Its broad face looks forward and inward, toward the pilot.
        with laid((s*262,-277,-424),(-1,-s*.42,0),(0,-.12,1)):
            patched(outline,lambda x,y,d: .46*fbm(x,y,.02,s*3)+.3*fbm(x,y,.12,s*8)+.5*exp(-d/5)*(.3+noise.noise(Vector((x*.05,y*.05,s)))),pod,even(-.6,.8,7),5.6,lambda x,y: (x,y,height(x,y)),soft=9)
            skirt(outline,height,34,pod[0])
            cord(inset(outline,1.4),lambda x,y: height(x,y)-.2,2.2,pod[0])
            seam = dense(inset(outline,9),10)
            stitches(seam+seam[:1],lambda x,y: height(x,y)+.5,5.4,3.3,twine,.65)
            with local(-s*6,10,height(-s*6,10)+1.4,pi/2*s):
                for k,words in enumerate(('ШЛАНГИ КИСЛОРОДА','ПРОЛОЖИТЬ СЗАДИ','ТРОСА РАЗБЛОКИРОВКИ')):
                    say(0,12-k*12,words,7,.2,blue_ink)


# --- Belts -----------------------------------------------------------------------------------------------------------
def buckle(rows, t, w, coat=None, horns=False):
    """Three-bar steel buckle on a strap; the older ones end in two hooks."""
    c,u,m = rows[int(t*(len(rows)-1))]
    d = u.cross(m)
    with laid(c+m*3.4,-u,d if d.dot(rows[0][0]-rows[-1][0]) > 0 else -d):
        steel_loop(w+13,34,5,3.4,coat,6)
        box(0,0,2.6,w+4,5,3,casting,1)
        for k in range(9):
            stroke(-w/2+k*w/8,-2,-w/2+k*w/8,2,2.9,.7,fitting)
        if horns:
            for s in (-1,1):
                solid(ccw(rounded([(s*(w/2+7),6),(s*(w/2+2),8),(s*(w/2+3),28),(s*(w/2+9),33),(s*(w/2+8),18)],2,2)),-1.6,1.7,fitting,.6)


def latch(rows, t, w, words):
    """Steel lock between red cheeks."""
    c,u,m = rows[int(t*(len(rows)-1))]
    d = u.cross(m)
    with laid(c+m*3,-u,d if d.dot(rows[0][0]-rows[-1][0]) > 0 else -d):
        solid(ccw(pill(0,0,w+3,52,4,3)),-1,11,alloy[2],2.4)
        patched(inset(ccw(pill(0,0,w+3,52,4,3)),2.4),lambda x,y,e: .1+.5*fbm(x,y,.06,4)+.3*fbm(x,y,.24,5)+.3*exp(-e/2),alloy,even(-.45,.6,6),4,lambda x,y: (x,y,11.2),flat=True,soft=9)
        for s in (-1,1):
            solid(ccw(rounded([(s*(w/2+1),-22),(s*(w/2+8),-18),(s*(w/2+8),20),(s*(w/2+1),24)],2.4,3)),0,9,red,1.2)
            solid(ccw(rounded([(s*(w/2+1),-32),(s*(w/2+5),-34),(s*(w/2+6),34),(s*(w/2+1),36)],1.6,2)),-1,3,alloy[3],.6)
        chips(pill(0,0,w,48,3,3),11.2,16,steel,(.3,.8),(2,12))
        say(0,0,words,17,11.5,red_ink)


def number(rows, t, words, size, coat):
    """Digits stamped on a strap."""
    c,u,m = rows[int(t*(len(rows)-1))]
    d = u.cross(m)
    with laid(c+m*3,-u,d if d.dot(rows[0][0]-rows[-1][0]) > 0 else -d):
        say(0,0,words,size,.4,coat)


def belts():
    """Olive webbing with red thread over the shoulders, a canvas star that joins it, and the lap straps."""
    def down(w, x, h=3.4):
        return back_at(x,w,max(padded(-x+q,min(600,w)) for q in (-14,0,14))+h)
    pale = (olive[1],olive[2],olive[3])
    for s in (-1,1):
        # Inner strap: brown above, from the reel under the headrest to the star.
        top = [back_at(s*70,612,-28),back_at(s*70,606,2),down(592,s*70,6),down(560,s*71,5)]
        rows = web(top,30,(1,0,0),OUT,2.8,5,8,(saddle[1],saddle[1],saddle[2]),seed=s*5)
        crossed(rows,.62,.96,11)
        inner = [down(560,s*71,6),down(530,s*72),down(470,s*76),down(390,s*80),down(310,s*76),down(244,s*58,4),down(214,s*44,6)]
        rows = web(inner,44,(1,0,0),OUT,2.6,5.8,8,seed=s*11)
        buckle(rows,.05,44,cast_low,True)
        for off in (-17,17):
            sew(rows,[(.1,off),(.96,off)],rust,.8,3)
        crossed(rows,.2,.3,15)
        number(rows,.48,'4' if s < 0 else '7',26,dim_ink)
        # Outer strap: doubled over the edge of the board, with a sleeve and the lock.
        outer = [back_at(s*152,600,-44),back_at(s*152,644,-26),back_at(s*151,650,0),down(634,s*150,9),down(600,s*148,6),down(520,s*142),down(430,s*132),down(340,s*126),down(250,s*132),down(150,s*146),down(60,s*164),down(6,s*178)]
        rows = web(outer,42,(1,0,0),OUT,2.6,5.8,8,seed=s*17)
        for off in (-16,16):
            sew(rows,[(.1,off),(.97,off)],rust,.8,3)
        buckle(rows,.245,42,fitting,True)
        tail = [down(w,x*s,h) for w,x,h in ((596,160,7),(540,156,6.4),(480,150,6.4),(452,146,7.6))]
        rows_ = web(tail,41,(1,0,0),OUT,2.4,5,6,pale,seed=s*19); sew(rows_,[(.95,-17),(.95,17)],rust)
        sleeve = [down(w,x*s,7) for w,x in ((452,134),(420,131),(380,127.6))]
        rows_ = web(sleeve,47,(1,0,0),OUT,5,6,7,(hide[2],hide[3],hide[4]),seed=s*23); crossed(rows_,.08,.92,18,rust)
        latch(rows,.585,40,'52' if s < 0 else '61')
        number(rows,.78,'6' if s > 0 else '3',24,dim_ink)
    star()
    # Lap straps, folded as the last pilot left them.
    left = [Vector((-213,-206,-726)),Vector((-205,-196,-728)),Vector((-184,-184,rest(-184,-184)+4)),Vector((-146,-164,rest(-146,-164)+1)),Vector((-92,-146,rest(-92,-146))),Vector((-30,-134,rest(-30,-134)))]
    right = [Vector((213,-206,-726)),Vector((205,-194,-728)),Vector((188,-176,rest(188,-176)+4)),Vector((160,-130,rest(160,-130)+1)),Vector((126,-72,rest(126,-72))),Vector((84,-30,rest(84,-30))),Vector((36,-12,rest(36,-12)))]
    ways = lambda path: [Vector((-(b-a).y,(b-a).x,0)).normalized() for a,b in zip(path,path[1:]+[path[-1]*2-path[-2]])]
    for s,path in ((-1,left),(1,right)):
        across = ways(path)
        across[0] = Vector((0,0,-s)); across[1] = (across[0]*.6+across[2]).normalized()
        rows = web(path,45,across,(-s,0,.3),2.7,5.8,8,seed=s*29)
        for off in (-17,17):
            sew(rows,[(.12,off),(.97,off)],rust,.8,2.8)
        buckle(rows,.56,45,fitting,True)
        crossed(rows,.84,.95,17)
        c,u,m = rows[-1]
        d = (rows[-1][0]-rows[-4][0]).normalized()
        d = Vector((d.x,d.y,0)).normalized()
        end = c+d*20
        with laid((end.x,end.y,max(c.z+1.6,rest(end.x+d.x*10,end.y+d.y*10)+1.6)),d.cross(Vector((0,0,1))),d):
            if s < 0: # Tongue with its hooks.
                holed(ccw(rounded([(-28,-22),(28,-22),(28,4),(20,16),(20,40),(10,46),(-10,46),(-20,40),(-20,16),(-28,4)],5,3)),[pill(0,-13,44,6,2,3),pill(0,24,20,24,5,4)],fitting,2.4,5,casting)
                for e in (-1,1):
                    rod((e*26,-6,2),(e*26,20,2),4.6,alloy[3],14)
                chips(pill(0,0,40,30,5,3),2.5,10,steel,(.3,.7),(2,12))
            else: # Round lock.
                solid(ccw(pill(0,-14,48,26,4,3)),-2,3,fitting,1)
                turned(0,14,[(30,-4),(30.6,-2),(30.6,6),(28.6,8),(23,8.6),(22,7.8),(21,8.6),(15,10.4),(13,13.6),(5,14.4)],fitting,36); cap(0,14,14.4,5,casting,18)
                for i in range(18):
                    a = i*tau/18
                    stroke(24*cos(a),14+24*sin(a),27.6*cos(a),14+27.6*sin(a),9,1.1,casting)
                tag = ccw(pill(0,14,8,17,2,3)); solid(tag,14.2,15.4,scarlet[1],.4)
        with beside(s*214.6,-208,-728,-s):
            solid(ccw(pill(0,0,50,32,6,4)),-2,4,fitting,1); hexbolt(0,0,6,4)


def star():
    """Eight-cornered canvas pad over the small of the back, folded to a cross and sewn."""
    w0 = 128
    outline = ccw(rounded([(-44,-92),(44,-92),(94,-40),(96,42),(46,94),(-46,94),(-96,42),(-94,-40)],8,3))
    off = border(outline)
    def height(u, w):
        d = max(0,off(u,w))
        fold = -2.4*exp(-((abs(abs(u)-abs(w)*1.02))/3.4)**2)*soft_step((hypot(u,w)-24)/20)
        return 13+6*(1-exp(-d/7))+fold+2.2*fbm(u,w,.02,9)+1.2*sin((u+w)*.13+2*noise.noise(Vector((u*.03,w*.03,6))))*exp(-d/18)
    with on_back(0,w0):
        patched(outline,lambda u,w,d: .5*fbm(u,w,.016,3)+.34*fbm(u,w,.07,4)+.2*fbm(u,w,.24,5)+.3*exp(-d/5)-.5*exp(-((abs(abs(u)-abs(w)*1.02))/5)**2),canvas,even(-.6,.6,5),4.6,lambda u,w: (u,w,height(u,w)),soft=9)
        skirt(outline,height,14,canvas[0])
        run = inset(outline,6)
        stitches(run+run[:1],lambda u,w: height(u,w)+.5,5,3.2,rust,.75)
        for e in (-1,1):
            for f in (-1,1):
                stitches([(e*18,f*18),(e*66,f*64)],lambda u,w: height(u,w)+.5,5,3,rust,.7)
        with local(-26,26,0,-.1):
            say(0,0,'С-М',11,height(-26,26)+1.6,black_ink); say(0,-15,'1976',11,height(-26,10)+2.2,black_ink)
        with local(26,0,0,.12):
            say(0,0,'№ 20417',10,height(26,0)+2,black_ink)
        # Lower strap to the lap.
    rows = web([back_at(0,40,padded(0,40)+11),back_at(0,16,padded(0,24)+8),Vector((0,-205,-724)),Vector((2,-176,rest(2,-176)+2)),Vector((4,-140,rest(4,-140)+1))],52,(1,0,0),(0,1,.6),2.8,5.8,8,seed=31)
    for off_ in (-20,20):
        sew(rows,[(.04,off_),(.96,off_)],rust,.8,3)


# --- Frame of the seat ----------------------------------------------------------------------------------------------
def seat_frame():
    """Cheeks of the seat, the reel under the headrest, the drogue gun and the lines that go up beside it."""
    for s in (-1,1):
        cheek = rounded([(-226,-748),(-262,-560),(-336,-122),(-352,-100),(-398,-100),(-398,-430),(-340,-748)],9,3)
        with kept():
            carved(cheek,s*246-1.8,s*246+1.8,scraped(.016,s*3+2),SCRAPED,MARKS,11,sage[3],1,coarse=-s,soft=3)
        worn([(s*246,-228,-744),(s*246,-262,-560),(s*246,-336,-124)],46,steel,(.3,.9),(4,36))
        for z in range(-710,-130,46):
            with beside(s*247.8,-250-(z+720)*.168,z,s):
                rivet(0,0,0,3.2,sage[4],1.6,8)
            with beside(s*247.8,-384,z,s):
                rivet(0,0,0,3.2,sage[4],1.6,8)
        # Pressed stiffener and two tubes along its outer side.
        with beside(s*247.8,-330,-420,s):
            with kept():
                solid(ccw(rounded([(s*40,-170),(s*-20,-170),(s*-52,190),(s*-20,200)],10,3)),-.5,4,sage[2],2)
        tube(arc([(s*258,-262,-742),(s*258,-276,-600),(s*257,-318,-360),(s*256,-356,-170),(s*236,-372,-96),(s*182,-380,-66)],6),5,alloy[2],10)
        tube(arc([(s*271,-276,-748),(s*270,-292,-600),(s*268,-334,-360),(s*268,-372,-200),(s*284,-404,-130),(s*288,-426,-116)],6),3.6,rubber,9)
        for t,z in ((-296,-560),(-330,-372),(-360,-200)):
            with beside(s*248,t+26,z,s):
                box(0,0,14,44,13,3,alloy[1],2); hexbolt(s*-16,0,3,14.2)
    # Cross plate at the neck with the reel of the inner straps.
    with ahead(0,-366,0):
        patched([(-122,-300),(122,-300),(122,-74),(-122,-74)],scraped(.03,9,.5),SCRAPED,MARKS,8,flat=True,soft=3)
        for u,w in ((-108,-100),(108,-100),(-108,-180),(108,-180),(-30,-120),(30,-120)):
            hexbolt(u,w,3.8,.2,alloy[2])
    rod((-112,-350,-148),(112,-350,-148),6.5,alloy[3],18)
    for s in (-1,1):
        with laid((s*70,-350,-148),(0,1,0),(0,0,1)):
            turned(0,0,[(6,-24),(21,-23),(22,-21),(22,-17),(15,-16),(14.4,0),(15,16),(22,17),(22,21),(21,23),(6,24)],gloss_pale,30)
        for e in (-26,26):
            with laid((s*70+e,-350,-148),(0,1,0),(0,0,1)):
                solid(ccw(rounded([(-16,-34),(12,-34),(24,-8),(20,16),(4,24),(-16,20)],7,4)),-2,2,casting,.6)
        box(s*70,-360,-172,62,22,8,casting,2)
        with laid((s*112,-350,-148),(0,-s,0),(0,0,1)):
            hexbolt(0,0,7,0,alloy[3])
    solid(ccw(pill(0,-356,70,24,3,3)),-176,-112,sage[1],1.6)
    with ahead(0,-343.8,-144):
        placard(58,34,[(0,9,'ЗАМОК ПЛЕЧЕВЫХ',3.6),(0,1.4,'РЕМНЕЙ',3.6),(0,-8,'ПРОВЕРЬ НАТЯЖЕНИЕ',2.9)])
    with kept():
        gun()
        container()


def gun():
    """Barrel that fires the first parachute, at the pilot's right, with its cable; an oxygen bottle on the other side."""
    x, y = 190, -392
    with local(x,y,0):
        turned(0,0,[(13,-392),(17,-388),(17,-120),(20.5,-119),(20.5,-88),(17,-87),(17,24),(21,25),(21,48),(18,51),(14,51)],alloy[3],30); cap(0,0,50,15,ruby[2],22)
        for z in (-330,-214,-40):
            turned(0,0,[(17.2,z),(19.6,z+.8),(19.6,z+15),(17.2,z+16)],cast_low,28)
            box(-16,0,z+12,20,22,9,cast_low,2)
        with ahead(0,17.2,-270):
            with local(0,0,0,pi/2):
                say(0,0,'НЕ НАЖИМАТЬ',8,.3,red_ink)
    rope([(x,y,48),(x-6,y+8,72),(x-34,y+14,70),(x-56,y+8,44)],2.2,alloy[3],6)
    x = -190
    with local(x,y,0):
        turned(0,0,[(6,-330),(16,-324),(22,-312),(23,-300),(23,-70),(21,-56),(14,-44),(8,-40),(8,-26),(12,-25),(12,-12),(7,-10),(7,0)],bottle_blue[1],32); cap(0,0,0,7,brass,14)
        for z in (-286,-110):
            turned(0,0,[(23.2,z),(25.4,z+.8),(25.4,z+14),(23.2,z+15)],cast_grey,30)
            box(17,0,z+11,20,20,9,cast_grey,2)
        with ahead(0,23.2,-190):
            with local(0,0,0,-pi/2):
                say(0,0,'КИСЛОРОД',11,.5,ink)
    tube(arc([(x,y,-6),(x+4,y+4,16),(x+30,y+8,22),(x+54,y+2,4)],5),3.4,alloy[3],8)


def container():
    """Box of the parachute behind the headrest: canvas over alloy, laced and strapped."""
    with laid((0,-336,0),(-1,0,0),(0,0,1)):
        body = rounded([(-118,-86),(118,-86),(122,40),(104,74),(-104,74),(-122,40)],12,4)
        rows = [[(u*k,w*k,h) for u,w in ccw(body)] for k,h in ((1,-76),(1.02,-40),(1.03,-10),(1.02,16),(.98,32))]
        loft(rows,tongue[1])
        for h in (-52,-4):
            band([[(u*k,w*k,h+a) for u,w in ccw(body)] for k,a in ((1.03,-15),(1.05,-14),(1.05,14),(1.03,15))],tongue[0])
    for s in (-1,1):
        # Side plate that carries the headrest.
        cheek = rounded([(-262,-52),(-262,30),(-286,62),(-352,70),(-404,40),(-404,-118),(-352,-118),(-300,-84)],12,4)
        carved(cheek,s*134-2,s*134+2,scraped(.03,s*7),SCRAPED,MARKS,7.5,sage[3],1,coarse=-s,soft=3)
        for y,z in ((-284,20),(-284,-40),(-340,50),(-388,20),(-388,-90)):
            with beside(s*136,y,z,s):
                fast(0,0,4,0,sage[1],alloy[2])
        with beside(s*136,-334,-10,s):
            with local(0,0,.4):
                placard(66,36,[(0,10,'ВНИМАНИЕ!',5),(0,1,'ПОДСОЕДИНИ ПРУЖИНУ',3.6),(0,-7,'ЧЕХЛА ЗАГОЛОВНИКА',3.6)])


# --- Headrest ------------------------------------------------------------------------------------------------------
def headrest():
    """Two soft lobes with a hollow between them, grey-white and greasy where the helmet rubs."""
    outline = ccw(dense(rounded([(-WIDE+6,-92),(-40,-96),(40,-96),(WIDE-6,-92),(WIDE,-30),(WIDE-4,58),(WIDE-22,82),(44,80),(0,74),(-44,80),(-WIDE+22,82),(-WIDE+4,58),(-WIDE,-30)],17,4),8))
    off = border(outline)
    def swell(u, w):
        d = max(0,off(u,w))
        h = -36*(1-soft_step((abs(u)-10)/78))-7*soft_step((abs(u)-98)/34)-.0012*(w+6)**2
        h -= 17*(1-min(1,d/24))**2.5
        seam_ = abs(abs(u)-106-.03*w)
        h -= 1.8*exp(-(seam_/2)**2)*soft_step((d-8)/10)
        h += 1.1*sin(w*.2+2*noise.noise(Vector((w*.03,u*.02,1))))*exp(-(seam_/11)**2)
        h += 1.3*sin(u*.11+1.5*noise.noise(Vector((u*.02,w*.05,7))))*exp(-(abs(u)/30)**2)*noise.noise(Vector((w*.03,2,2)))*2
        return h+1.6*fbm(u,w,.014,6)+.32*fbm(u,w,.09,4)
    with ahead(0,HEAD,0):
        def rubbed(u, w, d):
            grease = -.62*exp(-(u/56)**2-((w+4)/44)**2)*(.9+.9*fbm(u,w,.03,2))
            edge = -.55*exp(-d/7)*(.3+.9*noise.noise(Vector((u*.04,w*.04,8))))+.34*exp(-((d-13)/7)**2)
            return .2+.3*fbm(u,w,.012,4)+.08*fbm(u,w,.06,5)+.14*fbm(u,w,.3,6)+grease+edge-.34*exp(-((abs(u)-106-.03*w)/2.6)**2)
        patched(outline,rubbed,plush,even(-.75,.8,9),3.8,lambda u,w: (u,w,swell(u,w)),soft=9)
        # Sides drawn back over the box.
        rows = [[(u*k,w*k,min(-4,swell(u,w))-deep) for u,w in outline] for k,deep in ((1,0),(1.022,7),(1.034,20),(1.03,52),(.99,96))]
        first, n = len(vertices), len(outline)
        for row in rows:
            vertices.extend(frame_() @ Vector(p) for p in row)
        for k in range(len(rows)-1):
            for i in range(n):
                j = (i+1)%n
                tone = plush[int(max(0,min(4,2.2+3.4*noise.noise(Vector((i*.16,k*.5,3)))-.5*(k > 1))))]
                face((first+k*n+j,first+k*n+i,first+(k+1)*n+i,first+(k+1)*n+j),tone,True)
        tube([(u*1.026,w*1.026,min(-4,swell(u,w))-11) for u,w in outline]+[(outline[0][0]*1.026,outline[0][1]*1.026,min(-4,swell(*outline[0]))-11)],1.9,plush[1],6)
        for e in (-1,1):
            for q in (-3.4,3.4): # Double seam down each lobe.
                stitches([(e*(106+.03*w+q),w) for w in range(-80,73,8)],lambda u,w: swell(u,w)+.35,4.6,2.8,twine,.6)
        run = inset(outline,9)
        stitches(run+run[:1],lambda u,w: swell(u,w)+.35,4.6,2.8,twine,.55)
        for _ in range(44): # Fine cracks.
            u, w = dice.gauss(0,80), dice.gauss(-6,46)
            a, run = dice.uniform(0,pi), [(u,w)]
            for _ in range(3):
                a += dice.uniform(-.7,.7); l = dice.uniform(1.5,4)
                run.append((run[-1][0]+cos(a)*l,run[-1][1]+sin(a)*l))
            if all(off(*q) > 10 for q in run):
                tone = dice.choice((plush[0],plush[1],plush[6]))
                for p,q in zip(run,run[1:]):
                    seam_dash(*(Vector((*k,swell(*k)+.3)) for k in (p,q)),None,Vector((0,0,1)),tone,dice.uniform(.15,.3))
        # Words in blue, letter by letter over the round of the lobe.
        for k,words in enumerate(('ОБЕРЕГАЙ','ТЕКСТИЛЬНЫЕ','МАТЕРИА-','ЛЫ ОТ ВЛАГИ','И ЗАГРЯЗ-','НЕНИЯ. ХРАНИ','В ЧЕХЛЕ')):
            stencil(words,-96,46-k*14.4,7.4,swell,blue_ink)
        for k,(words,coat) in enumerate((('ВНИМАНИЕ!',red_ink),('ПРОВЕРЬ,',red_ink),('ЗАКРЫТ ЛИ',red_ink),('ЗАМОК',red_ink),('РЕМНЕЙ',red_ink))):
            stencil(words,34,36-k*14.4,7.4,swell,coat)
    # Words on the outer side of the lobes.
    for s in (-1,1):
        with beside(s*(WIDE*1.03+2.4),HEAD-58,-2,s):
            for k,(words,coat) in enumerate((('ПОДЪЕМ КРЕСЛА',blue_ink),('СПЕЦСТРОПАМИ',blue_ink),('ВНИМАНИЕ!',red_ink),('НЕ РАБОТАЙ,',blue_ink),('ПЕРЕГНУВШИСЬ',blue_ink),('ЧЕРЕЗ ЗАГОЛОВНИК',blue_ink))):
                say(0,40-k*14,words,6,.3,coat)


def stencil(words, u, w, size, height, coat):
    """Letters one by one on a round surface; the line starts at `u`."""
    tall = size*1.24
    for c in words:
        if c == ' ':
            u += size*.5
            continue
        wide = lettering.card(c,tall*1.5,.84)[2][0]-2*lettering.MARGIN*tall*1.5
        m = u+wide/2
        p, q = (Vector((m+e*3,w,height(m+e*3,w))) for e in (-1,1))
        g, h = (Vector((m,w+e*3,height(m,w+e*3))) for e in (-1,1))
        x, y = (q-p).normalized(), (h-g).normalized()
        top = max((Vector((m+a*wide*.5,w+b*tall*.5,height(m+a*wide*.5,w+b*tall*.5)))-Vector((m,w,height(m,w)))).dot(x.cross(y)) for a in (-1,0,1) for b in (-1,0,1))
        with laid(Vector((m,w,height(m,w)))+x.cross(y)*(max(0,top)+.35),x,y):
            card(0,-tall*.5,0,c,tall,coat)
        u += wide/max(.6,x.x)*1 if False else wide*x.x+size*.17


# --- Behind the seat -----------------------------------------------------------------------------------------------
def arch(off, y):
    """Line `off` outside the inner edge of the rear arch, from the pilot's left round to the right."""
    half = [Vector((x,y,-z)) for x,z in shape.rear_path(off)]
    return [Vector((-p.x,p.y,p.z)) for p in half[:0:-1]]+half


def rear_wall():
    """Closes the cockpit behind the seat: up to the frame of the hood, and below the sills out to the side walls."""
    foot = -shape.SILL[1]-31
    ring_ = [(p.x,p.z) for p in arch(6,0)]
    hips = [(shape.wall_x(-z,BACK)+7,z) for z in (foot,-420,-600)]+[(shape.wall_x(600,BACK)+7,FLOOR-3)]
    lower = [(x,z) for x,z in hips[::-1]]+[(-x,z) for x,z in hips]
    with kept(), ahead(0,BACK,0):
        patched([(-x,z) for x,z in ring_],lambda u,w,d: .5*fbm(u,w,.01,3)+.3*fbm(u,w,.05,5),dusk[:3],(-.1,.35),17,flat=True,soft=9)
        patched([(-x,z) for x,z in lower],enamelled(.012,61,base=-.16),ENAMELLED,LEVELS,15,flat=True,soft=3)
    with kept():
        back_ = ccw(lower[::-1])
        plank([(x,BACK-5,z) for x,z in ccw(lower)],dusk[0])
        plank([(x,BACK-5,z) for x,z in ccw(ring_)],dusk[0])
    # Raised plate inside the arch, its rolled edge riveted.
    r, c = 300, -shape.REAR_MIDDLE
    rim_ = [(r*sin(radians(a)),c+r*cos(radians(a))) for a in range(-90,91,3)]
    dome = ccw([(-x,z) for x,z in rim_]+[(-r,c-60),(-r,foot+4),(r,foot+4),(r,c-60)])
    with ahead(0,BACK,0):
        with kept():
            solid(dome,0,9,turq[1],3)
            patched(inset(dome,3),enamelled(.013,71,base=-.04),ENAMELLED,LEVELS,10,lambda x,y: (x,y,9.3),flat=True,soft=3)
        for a in range(-88,89,4):
            rivet(-(r-11)*sin(radians(a)),c+(r-11)*cos(radians(a)),9.3,3.3,turq[3] if a%3 else bared,1.7,8)
        chips([(-x*.988,(z-c)*.988+c) for x,z in rim_],9.4,40,primer,(.4,1.3),(3,18))
        # Ribs pressed into it, and plates over them.
        for u in (-212,-106,106,212):
            solid(ccw(pill(u,-170,18,260,7,4)),9,17,turq[2],3.4)
            for k in range(8):
                for e in (-15,15):
                    rivet(u+e,-284+k*32,9.3,2.9,turq[3],1.5,8)
        solid(ccw(pill(0,-292,560,18,7,4)),9,16,turq[2],3)
    # Seal that the hood presses on, and hooks of the hood.
    for off,z in ((-8,7),(-15,8),(-22,7)):
        tube([p+Vector((0,z,0)) for p in arch(off,BACK)],3.4,rubber,7)
    signs()
    for s in (-1,1): # Foot of the arch, where the rails of the hood and of the sill end.
        with kept(), ahead(s*347,BACK,0):
            solid(ccw(pill(0,-313,40,50,3,2)),-5,.8,turq[1],.6)
        with ahead(s*347,BACK,0):
            hexbolt(-8,-312,3.4,.8,alloy[2])
    # Ribs of the lower wall.
    for s in (-1,1):
        for x in (262,318,392):
            with ahead(s*x,BACK,0):
                high = -346 if x < 380 else -424
                solid(ccw(pill(0,(high+FLOOR)/2,42,high-FLOOR-8,3,2)),0,2.4,turq[1],.8)
                solid(ccw(pill(0,(high+FLOOR)/2,18,high-FLOOR-8,3,2)),1,15,turq[2],2.6)
                for k in range(12):
                    for e in (-15,15):
                        rivet(e,high-16-k*42,2.4,2.9,turq[3] if (k*5+e)%7 else bared,1.5,8)
        for w in (-470,-690):
            with ahead(s*340,BACK,0):
                solid(ccw(pill(0,w,186,26,3,2)),0,9,turq[1],3)
                for k in range(7):
                    rivet(-78+k*26,w,9,3.1,turq[3],1.6,8)
    with ahead(0,BACK,0):
        solid(ccw(pill(0,foot-10,2*hips[0][0]-16,16,3,2)),0,12,turq[2],3)
        for k in range(26):
            rivet(-350+k*28,foot-10,12,3.1,turq[3] if k%4 else bared,1.6,8)


def signs():
    """Number of the airframe by brush, and the plates on the wall."""
    z = BACK+9.6
    with ahead(280,z,-152):
        with local(0,0,0,.09):
            say(0,0,'4182',14,.5,red_ink)
    with ahead(-268,z,-140):
        solid(ccw(pill(0,0,56,34,2,2)),-.4,1,scarlet[1],.4)
        for k,words in enumerate(('ВЫНИМАЯ','СТОПОРНЫЕ ШПИЛЬКИ,','ПРОВЕРЬ ИХ','ЦЕЛОСТНОСТЬ')):
            say(0,10.6-k*7,words,3.7,1.2,ink)
        for u in (-25,25):
            fast(u,14,1.9,1,scarlet[0],alloy[3]); fast(u,-14,1.9,1,scarlet[0],alloy[3])
    with ahead(158,z,24):
        placard(74,36,[(0,10,'ОСТОРОЖНО!',5.4),(0,1,'КРЕСЛО СНАРЯЖЕНО',4.4),(0,-8,'ПИРОПАТРОНАМИ',4.4)])
    with ahead(-158,z,24):
        placard(74,36,[(0,10,'ПЕРЕД ПОЛЕТОМ',4.4),(0,1,'СНЯТЬ ЧЕКИ',5.4),(0,-9,'5 ШТУК',4.4)],ruby[0])
    with ahead(-268,z,-236):
        placard(46,24,[(0,5,'ВОЗДУХ',4.6),(0,-4,'150 КГ/СМ²',4)])


def behind():
    """Rails of the seat, bottles, boxes and lines in the corners of the rear wall."""
    for s in (-1,1):
        with ahead(s*160,BACK+9,0):
            solid(ccw(pill(0,-430,44,930,2,2)),0,5,sage[1],1)
            for u in (-18,18):
                solid(ccw(pill(u,-430,7,928,1.4,2)),4,24,sage[3],1.6)
                worn([(u,z,24) for z in (-880,-600,-300,20)],26,steel,(.5,1.3),(10,60))
            for k in range(9):
                hexbolt(0,-30-k*62,4.2,5,cast_low)
        # Roller of the seat in its rail.
        with laid((s*160,BACK+25,-96),(0,1,0),(0,0,1)):
            turned(0,0,[(4,-10),(13,-9),(14,-7),(14,7),(13,9),(4,10)],alloy[3],24)
        rod((s*160-14,BACK+25,-96),(s*160+14,BACK+25,-96),4,casting,12)
        # Two lines that follow the arch under clips.
        for off,r,coat,up in ((-40,4.2,alloy[3],18),(-51,5.4,rubber,19)):
            half = [p for p in arch(off,BACK+up) if p.x*s >= 90 and p.z > -250]
            half.sort(key=lambda p: -p.z)
            tail = [Vector((s*(324 if r < 5 else 312),BACK+24,-318)),Vector((s*(336 if r < 5 else 322),BACK+20,-372)),Vector((s*(330 if r < 5 else 316),BACK+18,-470))]
            tube(half+tail,r,coat,9)
        for a in (28,46,64,82,98):
            d = Vector((s*sin(radians(a)),0,cos(radians(a))))
            with laid(Vector((0,BACK+14,-shape.REAR_MIDDLE))+d*284,Vector((-d.z,0,d.x)),d):
                box(0,0,12,11,30,4,alloy[2],1); hexbolt(0,-11,3,12)
    bottles()
    relay()
    # Thick pipe from wall to wall under the sills, and a wrapped loom.
    tube(arc([(-338,BACK-4,-353),(-335,BACK+15,-352),(-318,BACK+27,-351),(-250,BACK+28,-350),(-120,BACK+26,-352),(0,BACK+26,-350),(120,BACK+26,-352),(250,BACK+28,-350),(318,BACK+27,-351),(335,BACK+15,-352),(338,BACK-4,-353)],6),8.5,turq[3],14)
    for x in (-300,-226,226,300):
        with laid((x,BACK+27,-350.5),(0,0,1),(0,1,0)):
            turned(0,0,[(8.6,-5),(10.6,-4.4),(10.6,4.4),(8.6,5)],alloy[2],20)
    for s in (-1,1):
        for k,(r,coat) in enumerate(((5,rubber),(3.4,olive_sleeve),(4.4,grey_sleeve),(3,blue_line),(4,rubber))):
            x = 302-k*9.4
            tube(arc([(s*x,BACK+20,-886),(s*(x+4),BACK+24,-740),(s*(x-3),BACK+21,-580),(s*(x+4),BACK+23,-470),(s*(x-k*2),BACK+20,-396),(s*(x-4),BACK+10,-356)],6),r,coat,9)
        for z in (-430,-560,-720,-840):
            with ahead(s*283,BACK+22,z):
                box(0,0,7,62,12,3,alloy[2],2); hexbolt(-26,0,3,7); hexbolt(26,0,3,7)


def bottles():
    """Steel bottles that stand in the corners: air at the right, oxygen at the left."""
    for s,tones,words in ((1,bottle,'ВОЗДУХ'),(-1,bottle_blue,'КИСЛОРОД')):
        x, y, r, z0, z1 = s*352, BACK+47, 34, -872, -462
        with local(x,y,0):
            turned(0,0,[(r*.3,z0),(r*.7,z0+3),(r*.93,z0+12),(r,z0+24)],tones[0],36)
            turned(0,0,[(r,z1-26),(r*.95,z1-12),(r*.72,z1),(r*.42,z1+8),(r*.34,z1+10),(r*.34,z1+20)],tones[1],36)
            # Its skin, scratched where tools passed.
            long = tau*r
            patched([(0,z0+24),(long,z0+24),(long,z1-26),(0,z1-26)],lambda u,w,d: .5*fbm(u,w,.02,s*8)+.34*fbm(u,w,.1,s*9),(*tones,bared),(-.2,.3,.68),8,lambda u,w: (r*cos(u/r),r*sin(u/r),w),soft=2)
            for z in (-800,-560):
                turned(0,0,[(r+.4,z),(r+2.6,z+1),(r+2.6,z+17),(r+.4,z+18)],cast_grey,36)
                box(0,r+7,z+13,20,12,8,fitting,1.6); rod((-14,r+8,z+9),(14,r+8,z+9),2.6,fitting,8)
            turned(0,0,[(13,z1+16),(18,z1+17),(18,z1+38),(13,z1+40)],brass,6)
            turned(0,0,[(8,z1+38),(8,z1+50),(14,z1+51),(15,z1+54),(15,z1+62),(12,z1+64)],red,20); cap(0,0,z1+64,12,scarlet[1],18)
            with ahead(0,r+.8,-690):
                with local(0,0,0,pi/2):
                    say(0,8,words,13,.5,ink); say(0,-9,'150 КГ/СМ²' if s > 0 else '30 КГ/СМ²',8,.3,ink)
            rod((-s*16,0,z1+27),(-s*34,0,z1+27),6,brass_low,6)
        run = [(x-s*34,y,z1+27),(x-s*50,y+2,z1+30),(x-s*56,y+4,z1+54),(x-s*50,y-8,z1+84),(x-s*20,y-16,z1+96),(x+s*6,y-20,z1+104)]
        tube(arc(run,6),4.2,alloy[3],10)
        # Gauge on its pipe.
        with laid((x-s*4,BACK+58,z1+88),(-1,0,0),(0,-.55,1)):
            turned(0,0,[(17,-14),(17,0),(15.6,1.4),(14,.6),(13.4,-1)],rubber,28); cap(0,0,-.6,13.6,plate,24)
            for i in range(11):
                a = radians(-130+26*i)
                stroke(sin(a)*9.6,cos(a)*9.6,sin(a)*12.4,cos(a)*12.4,-.3,.8,ink)
            stroke(-2.4,-1.8,7.2,5.4,-.1,1.1,ink); cap(0,0,0,1.8,ink,10)


def relay():
    """Black box with round plugs high in the left corner, a junction box in the right one."""
    with ahead(-262,BACK+9,-292):
        solid(ccw(pill(0,0,70,46,4,3)),0,30,gloss,2.4)
        for u in (-28,28):
            for w in (-16,16):
                fast(u,w,2.8,30)
        with local(0,12,30):
            solid(ccw(pill(0,0,42,10,1.4,2)),-.4,.8,cast_grey,.2); say(0,0,'РП-27  27 В',4,1,plate)
        for u in (-17,0,17):
            turned(u,-7,[(8,30),(8,34),(6.4,35),(6.4,43),(5,45)],fitting,18); cap(u,-7,45,5.4,rubber,12)
            tube(arc([(u,-7,42),(u,-11,54),(u*1.1,-34,52),(u*1.3,-70,26),(u*1.4,-150,16)],5),4,rubber,8)
    with ahead(262,BACK+9,-292):
        solid(ccw(pill(0,0,58,52,6,3)),0,22,alloy[2],2.4)
        turned(0,0,[(17,22),(17,28),(15,30),(8,30)],casting,26); cap(0,0,30,8.4,fitting,18)
        for i in range(6):
            hexbolt(22*cos(i*tau/6),22*sin(i*tau/6),2.6,22)


DRAWN = (floor_,bays,under_panel,pedals,pan,shins,cushion_,leads,handles,guards,oxygen,back,pods,belts,seat_frame,headrest,rear_wall,behind)
for draw in DRAWN:
    first = len(faces)
    draw()
    parts.append((draw.__name__,first,len(faces)))
drop_unseen()
print('# triangles:',sum(len(ids)-2 for ids in faces))
for axis,far in zip('XYZ',range(3)):
    print('# %s: %.0f to %.0f' % (axis,min(v[far] for v in vertices),max(v[far] for v in vertices)))
target = Path(sys.argv[-1]).resolve() if '--' in sys.argv else Path(__file__).with_suffix('.glb')
build('Fishbed seat', str(target), 'Fishbed', lit=True, ahead=shape.EYES)

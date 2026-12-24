"""Sheets, tubes and rivets of the canopy frames. Used by the later *_canopy.py scripts.

Coordinates are those of front_kit.py: right, down and forward in mm from the pilot's eyes.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians

from mathutils import Matrix, Vector

from front_kit import *
from front_craft import solid


def tile(ids, color, smooth, away=None):
    """A face that looks at the pilot, or along `away`."""
    a, b, c = (Vector(verts[i]) for i in (ids[0],ids[1],ids[-1]))
    middle = sum((Vector(verts[i]) for i in ids),Vector())/len(ids)
    if (b-a).cross(c-a).dot(away if away else -middle) < 0:
        ids = ids[::-1]
    face_ids(ids,color,smooth)


def skin(rows, color, smooth=True, away=None):
    """Sheet through rows of points of equal length."""
    n, start = len(rows[0]), len(verts)
    for row in rows:
        verts.extend(tuple(p) for p in row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            p = start+j*n+i
            tile([p,p+1,p+n+1,p+n],color,smooth,away)


def flip(s, points):
    return [Vector((s*p[0],p[1],p[2])) for p in points]


def tube(points, r, color, n=10):
    """Bent rod without gaps at its corners."""
    circle = [(r*cos(i*tau/n),r*sin(i*tau/n)) for i in range(n)]
    sweep([tuple(p) for p in points],circle,color,lambda p,d: p.cross(d) if p.cross(d).length > 1e-3 else d.orthogonal())


def dome(p, out, r, color, tall=.5, n=12):
    """Round rivet head standing out from a surface."""
    out = out.normalized()
    u = out.orthogonal().normalized()
    v = out.cross(u)
    rings = [[p+out*(r*tall*sin(a))+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*cos(a) for i in range(n)] for a in (0,tau/12,tau/6,tau/4.3)]
    loft(rings,color,True)


def spaced(points, gap, first=0):
    """Places at equal distances along a path, with the way it goes."""
    want = first
    for p,q in zip(points,points[1:]):
        step = (q-p).length
        while want <= step:
            yield p.lerp(q,want/step), (q-p).normalized()
            want += gap
        want -= step


def normal(p, way, across):
    """Out of the bow, towards the pilot."""
    n = way.cross(across).normalized()
    return n if n.dot(p) < 0 else -n


def rounded(outline, steps=5):
    """Smooth closed curve through the corners of an outline."""
    points, n = [], len(outline)
    for i in range(n):
        p0,p1,p2,p3 = (Vector(outline[(i+d)%n]) for d in (-1,0,1,2))
        for j in range(steps):
            t = j/steps
            points.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return points


def flat(ring_):
    """Move points along their sight lines into one plane. Returns them, its middle and its way out."""
    middle = sum(ring_,Vector())/len(ring_)
    n_ = sum((p.cross(q) for p,q in zip([r-middle for r in ring_],[r-middle for r in ring_[1:]+ring_[:1]])),Vector()).normalized()
    n_ = n_ if n_.dot(middle) < 0 else -n_
    return [p*(middle.dot(n_)/p.dot(n_)) for p in ring_], middle, n_


def looking_glass(title, ring_, middle, n_, color):
    """Mirror glass that Godot fills."""
    first, start = len(faces), len(verts)
    verts.extend(tuple(p+n_*1) for p in ring_)
    tile(list(range(start,len(verts))),color,False)
    moving.append(('Pane '+title,dial_frame(*middle),first,len(faces)))


def ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)


def blend(a, b, k):
    return [p.lerp(q,k) for p,q in zip(a,b)]


def deeper(points, d):
    """Away from the pilot, by one distance or by one for each point."""
    return [p+p.normalized()*(d[i] if isinstance(d,list) else d) for i,p in enumerate(points)]


def radius(curve, a):
    """Law of an edge: c0 + c2 a^2 + c3 a^3 + c4 a^4 + c5 a^5."""
    c0,c2,c3,c4,c5 = curve
    return c0+a*a*(c2+a*(c3+a*(c4+a*c5)))


class Bow:
    """A bow drawn as it appears from the pilot's eyes. Its edges are smooth laws of level
    tangents, measured as angles about `hub` from the crown to the foot; `near` is its distance
    at eye level, and `rake` puts the crown forward of the feet. The sills end at `aft`."""
    def __init__(self, hub, near, rake, aft, steps=150, turn=14):
        self.hub, self.near, self.rake, self.aft, self.steps, self.turn = hub, near, rake, aft, steps, turn

    def place(self, x, y, lift=0):
        z = self.near/(1+self.rake*y)-lift
        return Vector((x*z,y*z,z))

    def on(self, s, degrees, r, lift=0):
        a = radians(degrees)
        return self.place(s*r*sin(a),self.hub-r*cos(a),lift)

    def edge(self, law, rail, pull=(56,96)):
        """An edge from the crown to the foot, through its bend and along the sill at `rail`."""
        curve, foot = law
        points = [self.on(1,foot*i/self.steps,radius(curve,radians(foot*i/self.steps))) for i in range(self.steps+1)]
        start, end = points[-1], Vector((*rail,150))
        way = (points[-1]-points[-4]).normalized()
        for i in range(1,self.turn+1):
            t = i/self.turn
            points.append(start*(1-t)**3+(start+way*pull[0])*3*t*(1-t)**2+(end+Vector((0,0,pull[1])))*3*t*t*(1-t)+end*t**3)
        return points+[Vector((*rail,z)) for z in (0,-150,-300,self.aft)]

    def behind(self, points, d):
        """Away from the pilot on the bow, and down into the wall along the sill."""
        return [p+p.normalized()*(d*(1-k))+Vector((0,min(d,20)*k,0)) for p,k in
            ((p,ease((i-self.steps+20)/(self.turn+20))) for i,p in enumerate(points))]


def framed_mirror(title, outline, near, rubber, enamel, silver, thick=2.7):
    """Glass that Godot fills in a thick rubber frame, and its enamelled case behind."""
    ring_, middle, n_ = flat([p-p.normalized()*near for p in rounded(outline)])
    whole = ring_+ring_[:1]
    def case(grow, back):
        return [p+(p-middle).normalized()*grow-n_*back for p in whole]
    tube(ring_+ring_[:2],thick,rubber,10)
    skin([case(1.6,1),case(1,8),case(-7,13)],rubber,True,None)
    tile([verts.append(tuple(v)) or len(verts)-1 for v in case(-7,13)[:-1]],enamel,False,-n_)
    looking_glass(title,ring_,middle,n_,silver)


def button(p, r, tall, color, out, n=20):
    """Smooth round head."""
    u = out.orthogonal().normalized()
    v = out.cross(u)
    solid([[p+out*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*k for i in range(n)] for h,k in
        [(0,1),(tall*.4,1)]+[(tall*(.4+.6*sin(a)),cos(a)) for a in [radians(q) for q in (18,38,58,78)]]],color,True)


@contextmanager
def seated(p, right, forward):
    """What the block draws around its own origin is set at `p`: x runs along `right`, z along
    `forward`."""
    first, parts = len(verts), len(moving)
    yield
    f = Vector(forward).normalized()
    r = Vector(right)
    r = (r-f*r.dot(f)).normalized()
    d = f.cross(r) # Down: the kit's axes are right, down and forward.
    p = Vector(p)
    for i in range(first,len(verts)):
        a,b,c = verts[i]
        verts[i] = tuple(p+r*a+d*b+f*c)
    # The same turn in the axes of the file, which are right, forward and up.
    bl = lambda v: Vector((v[0],v[2],-v[1]))
    turn = Matrix((bl(r),bl(f),-bl(d))).transposed().to_4x4()
    turn.translation = bl(p)*.001
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        moving[i] = (name, turn @ pivot, start, end)


def smooth(pts, n=5):
    """Curve through the points."""
    out = []
    for i in range(len(pts)-1):
        p0,p1,p2,p3 = (pts[max(0,min(len(pts)-1,k))] for k in (i-1,i,i+1,i+2))
        for t in (j/n for j in range(n)):
            out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return out+[pts[-1]]

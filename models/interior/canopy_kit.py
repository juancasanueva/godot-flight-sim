"""Sheets, tubes and rivets of the canopy frames. Used by the later *_canopy.py scripts.

Coordinates are those of front_kit.py: right, down and forward in mm from the pilot's eyes.
"""
from math import cos, sin, tau

from mathutils import Vector

from front_kit import *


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

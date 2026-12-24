"""More tools for front panels in baked light: turned bezels, pale screws, bat switches,
milled knobs, castings, plates with openings. Used with front_kit.py by the scripts that build with `lit=True`.

A paint that front_kit.py does not have is looked up by its name, so the script has to mix it first.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot

from front_kit import *


def named(title):
    """Paint of the script that runs."""
    return next(i for i,mat in enumerate(palette) if mat.name == title)


def cross(x, y, z, r=2.8):
    """Pale slotted screw."""
    disc(x,y,z-.3,r*1.18,boot)
    rod((x,y,z-1.9),(x,y,z),r*.86,alloy,16,r*1.04)
    box(x,y,z-2,r*1.5,r*.26,.2,boot,angle=x*7+y*13)


def edges(x, y, z, a, b, r=2.4):
    for i in (-a,a):
        for j in (-b,b):
            cross(x+i,y+j,z,r)


def border(points, z, color=None, w=1.1, closed=True):
    for (x,y),(a,b) in zip(points,points[1:]+points[:1] if closed else points[1:]):
        line(x,y,a,b,z,named('Engraving') if color is None else color,w)


def plaque(x, y, z, word, w, h, size, color=black):
    """Black name plate riveted on the enamel."""
    box(x,y,z-1,w,h,2,color,1.2)
    label(x,y,z-1,word,size,white)


def bat(x, y, z, way=1, live=None, long=20, side=0, tip=None):
    """Bat switch with a pale handle in a steel nut."""
    disc(x,y,z-1,6.6,boot)
    rod((x,y,z-4),(x,y,z),5.2,alloy,6,5.6)
    first = len(faces)
    d, e = (0,0) if live else (-6*way,6*side)
    rod((x+e*.75,y+d*.75,z-long+4),(x,y,z-3),2.2,named('Phosphate'),12,1.9)
    rod((x+e*1.4,y+d*1.4,z-long-8),(x+e*.75,y+d*.75,z-long+4),4,named('Knobs') if tip is None else tip,16,2.6)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def ribbed(x, y, z, r, long, n=20, name=None, angle=0, color=panel):
    """Knob with a deeply milled edge and a white mark."""
    disc(x,y,z-2,r+1.4,boot,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.84,color,24,r*.84)
    for i in range(n):
        a = tau*i/n
        box(x+r*.88*cos(a),y+r*.88*sin(a),z-long+1.4,r*.26,1.6,long-3,rim,angle=a)
    rod((x,y,z-long-1.4),(x,y,z-long),r*.64,boot,24,r*.74)
    u, v = sin(angle), -cos(angle)
    line(x+u*r*.1,y+v*r*.1,x+u*r*.62,y+v*r*.62,z-long-1.7,white,1.1)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def push(x, y, z, r=6, color=None):
    """Round push button in a steel collar."""
    ring(x,y,z-2,r+1.8,1.8,alloy,3,24)
    rod((x,y,z-5),(x,y,z),r*.86,named('Knobs') if color is None else color,24,r*.9)


def table(points):
    def turn(v):
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return turn


def lathe(x, y, path, color, n=64):
    """Ring turned about an axis that points at the pilot, from (radius, depth) pairs."""
    loft([[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for r,z in path],color,True,False)


def gauge(x, y, r, z, screws=True):
    """Round instrument: a turned bezel, the face at its bottom and a glass over the needles."""
    if screws:
        edges(x,y,z,r*.88+2,r*.88+2)
    lathe(x,y,[(r+.7,z-5),(r+1,z-12.4),(r+1.8,z-13.4),(r+3.2,z-13.2),(r+4.3,z-11.6),(r+4.6,z+3)],boot)
    disc(x,y,z-5.2,r+.9,face,2)
    disc(x,y,z-12.2,r+1.1,named('Gauge glass'),.2)
    return z-5.8


def bezel(x, y, z, w, h, wide=3, tall=5, color=boot):
    """Raised frame around a window."""
    for a,b,c,d in ((x,y-h/2-wide/2,w+2*wide,wide),(x,y+h/2+wide/2,w+2*wide,wide),(x-w/2-wide/2,y,wide,h),(x+w/2+wide/2,y,wide,h)):
        box(a,b,z-tall,c,d,tall+1,color,bevel=.7)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z,word,size,color)


def cushion(x, y, z, w, h, deep, corner, r, color=None, n=9):
    """Padded block with a round edge of radius `r` toward the pilot."""
    def section(d, t):
        a, b, c = w/2-t, h/2-t, max(corner-t,4)
        return [(x+u*(a-c)+c*cos(k),y+v*(b-c)+c*sin(k),d) for u,v,first in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3))
            for k in [(first+i/n)*tau/4 for i in range(n+1)]]
    loft([section(z+r*(1-sin(a)),r*(1-cos(a))) for a in [tau/4*(1-i/8) for i in range(9)]]+[section(z+deep,0)],named('Padding') if color is None else color,True)


def octagon(x, y, z, w, h, cut, deep=14, color=panel):
    box(x,y,z-6,w,h,deep,color,cut,bevel=1.6)


def solid(profiles, color, smooth=False):
    """Loft whose outside faces out, whichever way its sections run."""
    n = len(profiles[0])
    volume = 0
    middle = Vector([sum(p[i] for ring_ in profiles for p in ring_)/(n*len(profiles)) for i in range(3)])
    for a,b in zip(profiles,profiles[1:]):
        for i in range(n):
            j = (i+1)%n
            p,q,r,s = (Vector(k)-middle for k in (a[i],a[j],b[j],b[i]))
            volume += p.dot(q.cross(r))+p.dot(r.cross(s))
    if volume < 0:
        profiles = [ring_[::-1] for ring_ in profiles]
    loft(profiles,color,smooth)


def slab_of(points, near, far, color):
    """Prism over a flat outline; `near` and `far` may change along it as functions of the point."""
    f = lambda d: (lambda p: d) if not callable(d) else d
    near, far = f(near), f(far)
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    loft([[(*p,near(p)) for p in points],[(*p,far(p)) for p in points]],color)


def rounded(points, r, steps=4, closed=True):
    """Outline with its corners turned."""
    out = []
    n = len(points)
    for i,p in enumerate(points):
        if not closed and i in (0,n-1):
            out.append(tuple(p))
            continue
        p, a, b = Vector(p), Vector(points[i-1]), Vector(points[(i+1)%n])
        u, v = a-p, b-p
        d = min(r,u.length*.48,v.length*.48)
        for j in range(steps+1):
            t = j/steps
            out.append(tuple(p+u.normalized()*d*(1-t)**2+v.normalized()*d*t*t))
    return out


def phillips(x, y, z, r=3.4, color=boot):
    """Dark cross-head screw, its slots named('Machined edges') bright."""
    disc(x,y,z-.2,r*1.2,named('Shroud'),1)
    rod((x,y,z-1.8),(x,y,z),r*.8,color,16,r)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-1.95,r*1.15,r*.24,.25,named('Machined edges'),angle=b)


def heads(x, y, z, a, b, r=2.6):
    for i in (-a,a):
        for j in (-b,b):
            phillips(x+i,y+j,z,r)


def switch(x, y, z, way=1, lean=0, long=22, live=None, r=3.6):
    """Steel toggle in a pale collar with a red throat."""
    disc(x,y,z-1,8,boot)
    ring(x,y,z-5,6.8,2.6,alloy,5,20)
    disc(x,y,z-3,4.6,red)
    first = len(faces)
    d, e = (0,0) if live else (-7*way,7*lean)
    rod((x+e*.8,y+d*.8,z-long+4),(x,y,z-3),2.7,named('Phosphate'),14,2.2)
    rod((x+e*1.5,y+d*1.5,z-long-9),(x+e*.8,y+d*.8,z-long+4),4.3,alloy,18,2.9)
    rod((x+e*1.62,y+d*1.62,z-long-11),(x+e*1.5,y+d*1.5,z-long-9),2.6,alloy,18,4.3)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def tall(x, y, z, word, size, step, color=white):
    """Letters one under the other."""
    for i,c in enumerate(word):
        label(x,y+(i-(len(word)-1)/2)*step,z,c,size,color)


def flat_needle(name, x, y, z, r, w=5.4, tail=0, color=None, tip=.95):
    """Short broad pointer with its boss."""
    first = len(faces)
    plate([(x-w*.32,y+r*tail),(x+w*.32,y+r*tail),(x+w*.5,y-r*.34),(x+w*.5,y-r*.68),(x,y-r*tip),(x-w*.5,y-r*.68),(x-w*.5,y-r*.34)],z,.9,named('Knobs') if color is None else color)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def collar(outer, inner, near, far, color, wall=None, floor=None):
    """Plate with an opening; both outlines have the same number of points."""
    if sum(a*d-b*c for (a,b),(c,d) in zip(outer,outer[1:]+outer[:1])) < 0:
        outer, inner = outer[::-1], inner[::-1]
    lay = lambda pts, z: [(*p,z) for p in pts]
    middle = [((a+c)/2,(b+d)/2) for (a,b),(c,d) in zip(outer,inner)]
    loft([lay(inner,near+.8),lay([(p[0]+(m[0]-p[0])*.05,p[1]+(m[1]-p[1])*.05) for p,m in zip(inner,middle)],near),
        lay([(p[0]+(m[0]-p[0])*.05,p[1]+(m[1]-p[1])*.05) for p,m in zip(outer,middle)],near),lay(outer,near+.8),lay(outer,far)],color,False,False)
    loft([lay(inner,far if floor is None else floor),lay(inner,near+.8)],color if wall is None else wall,False,False)


def cut(x, y, w, h, *corners_):
    """Rectangle with its four corners cut: upper left, upper right, lower right, lower left."""
    a, b, c, d = corners_ if len(corners_) == 4 else corners_*4
    l, r, t, u = x-w/2, x+w/2, y-h/2, y+h/2
    return [(l+a,t),(r-b,t),(r,t+b),(r,u-c),(r-c,u),(l+d,u),(l,u-d),(l,t+a)]


def strip(points, z, w, step=9.4):
    """Danger stripes along a line."""
    for (x,y),(a,b) in zip(points,points[1:]):
        n = max(1,round(hypot(a-x,b-y)/step))
        long, turn = hypot(a-x,b-y)/n, atan2(b-y,a-x)
        for i in range(n):
            t = (i+.5)/n
            box(x+(a-x)*t,y+(b-y)*t,z,long+.3,w,.5,boot,angle=turn)
            c, s = cos(turn), sin(turn)
            p = [(-long*.40,w/2),(long*.16,w/2),(long*.40,-w/2),(-long*.16,-w/2)]
            plate([(x+(a-x)*t+u*c-v*s,y+(b-y)*t+u*s+v*c) for u,v in p],z-.2,.4,yellow)


def shell(points, thick):
    """Outline of a bent sheet from its upper side."""
    under = []
    for i,p in enumerate(points):
        a, b = Vector(points[max(i-1,0)]), Vector(points[min(i+1,len(points)-1)])
        along = (b-a).normalized()
        q = Vector(p)+Vector((-along.y,along.x))*thick
        under.append((q.x,q.y))
    return points+under[::-1]


def ringed(x, y, w, h, corner, n=5, arcs=True):
    """Outline of a rectangle whose corners (upper left, upper right, lower right, lower left) are
    turned or cut, always with the same number of points."""
    if not isinstance(corner,(tuple,list)):
        corner = (corner,)*4
    out = []
    for i,(u,v) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        r = max(corner[i],.05)
        a, b = x+u*(w/2-r), y+v*(h/2-r)
        first = tau/2+i*tau/4
        p, q = (a+r*cos(first),b+r*sin(first)), (a+r*cos(first+tau/4),b+r*sin(first+tau/4))
        for j in range(n+1):
            t = j/n
            out.append((a+r*cos(first+t*tau/4),b+r*sin(first+t*tau/4)) if arcs else (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out


def casting(points, z, depth, color, edge=1.2):
    """Plate of any outline with a turned front edge."""
    cx, cy = (sum(p[i] for p in points)/len(points) for i in (0,1))
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    def inset(t):
        out = []
        for x,y in points:
            d = hypot(x-cx,y-cy) or 1
            out.append((x-(x-cx)/d*t*1.3,y-(y-cy)/d*t*1.3))
        return out
    loft([[(*p,z+d) for p in inset(t)] for t,d in ((edge,0),(edge*.3,edge*.3),(0,edge),(0,depth))],color)


def rivet(x, y, z, r=3.4, color=None):
    """Domed head."""
    lathe(x,y,[(.05,z-2),(r*.5,z-1.7),(r*.85,z-.9),(r,z+.4)],alloy if color is None else color,16)


def milled(x, y, z, r0, r1, long, n=12, color=None, angle=0, name=None, mark=True):
    """Fluted knob, narrower toward the pilot, with a flat arrow on its end."""
    color = named('Knobs') if color is None else color
    first = len(faces)
    rows = []
    for d,k,deep in [(long,.86,.0),(long-.8,.97,.03),(long*.55,1,.16),(1.4,1,.16),(0,1,0)]:
        r = r1+(r0-r1)*(1-d/long)
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows[::1],color)
    if mark:
        u, v = way(angle)
        a, b = -v, u
        e = z-long-.4
        box(x+u*r1*.42,y+v*r1*.42,e-1.2,r1*.62,r1*.98,2,color,.4,radians(angle),.4)
        for s in (-1,1):
            line(x+a*s*r1*.2-u*r1*.02,y+b*s*r1*.2-v*r1*.02,x+a*s*r1*.2+u*r1*.6,y+b*s*r1*.2+v*r1*.6,e-1.4,boot,.5)
            line(x+a*s*r1*.2+u*r1*.6,y+b*s*r1*.2+v*r1*.6,x+u*r1*.86,y+v*r1*.86,e-1.4,boot,.5)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def bulb(name, rgb, dim=.15, bright=.5):
    """Lamp that is all but black until it burns."""
    mat = lamp(name,rgb)
    args = palette[mat].node_tree.nodes['Principled BSDF'].inputs
    colour = args['Base Color'].default_value[:3]
    args['Base Color'].default_value = [c*dim for c in colour]+[1]
    args['Emission Color'].default_value = [c*bright for c in colour]+[1]
    return mat


def sign(x, y, z, w, h, word, size, name, rgb, whole=False):
    """Dark window whose words light up; `whole` lights the window behind dark words."""
    box(x,y,z-1.6,w+2,h+2,5,boot,1,bevel=.6)
    if whole:
        box(x,y,z-2.2,w,h,2,bulb(name,rgb,.02,.35),.6)
        label(x,y,z-2.3,word,size,named('Shroud'))
    else:
        box(x,y,z-2.2,w,h,2,named('Shroud'),.6)
        label(x,y,z-2.2,word,size,bulb(name,rgb))


def blank(x, y, z, w, h):
    box(x,y,z-1.6,w+2,h+2,5,boot,1,bevel=.6)
    box(x,y,z-2.2,w,h,2,named('Shroud'),.6)


def square_key(x, y, z, a=10.5, deep=6):
    """Lilac key of the displays in its dark well."""
    box(x,y,z-.8,a+2.6,a+2.6,4,named('Shroud'),1.4,bevel=.4)
    box(x,y,z-deep,a,a,deep,key,1,bevel=.8)


def banded(x, y, z0, z1, r, n, twist, color):
    """Slanted stripes around a cylinder that points at the pilot."""
    for i in range(n):
        a = i*tau/n
        rows = []
        for j in range(5):
            t = j/4
            for b in (a+twist*t,a+twist*t+tau/n*.42):
                rows.append((x+(r+.6)*cos(b),y+(r+.6)*sin(b),z0+(z1-z0)*t))
        start = len(verts)
        verts.extend(rows)
        for j in range(4):
            q = start+2*j
            face_ids((q,q+1,q+3,q+2),color,True)


def leaf(x, y, z, a, b, thick, color, word, ink, upright=True, stripes_=False):
    """Pointed handle on a stem, seen from its flat side."""
    outline = []
    for i in range(20):
        t = i/20*tau
        k = abs(sin(t))**.72*(1 if sin(t) > 0 else -1)
        outline.append((b*cos(t),a*k*.92))
    pts = [(x+(v if upright else u),y+(u if upright else v)) for u,v in outline]
    if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1])) < 0:
        pts = pts[::-1]
    shrink = lambda k: [(x+(p-x)*k,y+(q-y)*k) for p,q in pts]
    loft([[(*p,z-d) for p in shrink(k)] for k,d in ((.74,thick),(.93,thick*.8),(1,thick*.45),(.9,0))],color,True)
    if stripes_:
        n = max(3,round(b/4.6))
        for i in range(n):
            t = -1+2*(i+.5)/n
            if abs(t) < .16:
                continue
            w = a*.92*(1-t*t)**.36*.80
            c = t*b
            q = [(c-1.9,w),(c+1.9,w),(c+3.9-1.9,-w),(c-1.9-1.9,-w)]
            plate([(x+(v if upright else u),y+(u if upright else v)) for u,v in q],z-thick-.35,.6,boot)
    if upright:
        tall(x,y,z-thick-.3,word,a*.62,a*.86,ink)
    else:
        label(x,y,z-thick-.3,word,a*.8,ink)


def pipe(points, r, color, n=10):
    """Bent tube through its points."""
    for p,q in zip(points,points[1:]):
        rod(p,q,r,color,n)
    for x,y,z in points[1:-1]:
        for k in (0,1):
            rod((x-r*.7,y,z),(x+r*.7,y,z),r*.96,color,n)


def breaker(x, y, z, word):
    rod((x,y,z-4),(x,y,z),5,boot,6,5.2)
    rod((x,y,z-13),(x,y,z-4),3.5,boot,18)
    lathe(x,y,[(2.6,z-13.4),(3.6,z-13.2),(3.9,z-11.6),(3.6,z-10.6)],named('Phosphate'),20)
    label(x,y,z-13.2,word,3.6,white)


def unit(points, z, color=panel, depth=16, holds=(), r=2.5):
    """Case of any outline with the screws that hold it."""
    casting(points,z,depth,color,1.1)
    for x,y in holds:
        phillips(x,y,z,r,screw)


def plain(x0, y0, x1, y1, corner=3):
    return ringed((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,corner,3)


def dome(x, y, z, r=3.6):
    """Black round head on a sheet."""
    disc(x,y,z-.5,r*1.3,boot,1)
    lathe(x,y,[(.05,z-3),(r*.5,z-2.8),(r*.86,z-2),(r,z)],screw,16)


def arrowed(x, y, z, r, long, angle, name=None, color=None):
    """Grey fluted knob with a bright pointer along its top."""
    disc(x,y,z-1.2,r+1.8,boot,3)
    first = len(faces)
    color = named('Knobs') if color is None else color
    rows = []
    n = 11
    for d,k,deep in [(long,.80,.02),(long-1.2,.93,.06),(long*.5,1,.12),(3,1.02,.12),(2.6,1.16,0),(0,1.18,0)]:
        rows.append([(x+r*k*(1-deep*(.5-.5*cos(n*a)))*cos(a),y+r*k*(1-deep*(.5-.5*cos(n*a)))*sin(a),z-d) for a in [i*tau/(4*n) for i in range(4*n)]])
    loft(rows,color,True)
    u, v = way(angle)
    a, b = -v, u
    top = z-long
    bar = [(x+a*p+u*q,y+b*p+v*q) for p,q in [(-r*.30,-r*.62),(r*.30,-r*.62),(r*.34,r*.62),(0,r*1.04),(-r*.34,r*.62)]]
    solid([[(*p,top-3) for p in bar],[(*p,top+2) for p in bar]],color)
    line(x-u*r*.2,y-v*r*.2,x+u*r*.86,y+v*r*.86,top-3.4,named('Shroud'),1.5)
    line(x-u*r*.1,y-v*r*.1,x+u*r*.84,y+v*r*.84,top-3.6,white,.7)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def milk(x, y, z, r, long):
    """Pale round knob with fine flutes."""
    disc(x,y,z-1.2,r+1.6,boot,3)
    n = 30
    rows = []
    for d,k,deep in [(long,.86,0),(long-1,.97,.02),(long*.6,1,.05),(1,1,.05),(0,1,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,named('Knobs'))


def block_tip(x, y, z, way_=1):
    """Toggle with a square grey end."""
    disc(x,y,z-1,8,boot)
    ring(x,y,z-5,6.8,2.4,alloy,5,24)
    disc(x,y,z-3,4.4,named('Shroud'))
    d = -7*way_
    rod((x,y+d*.8,z-22),(x,y,z-3),2.6,alloy,14,2.2)
    box(x,y+d*1.3,z-36,9,9,15,named('Knobs'),1.4,bevel=1)


def slanted(x0, y0, x1, y1, z, colors, step=9, lean=.8):
    """Diagonal bars over a plate, in turn of the given colours."""
    box((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,1,colors[0])
    h = y1-y0
    u, i = x0-h*lean-step, 0
    while u < x1:
        i += 1
        color = colors[i%len(colors)]
        poly = [(u,y1),(u+step,y1),(u+step+h*lean,y0),(u+h*lean,y0)]
        u += step
        if color == colors[0]:
            continue
        for s,edge in ((1,x0),(-1,x1)):
            out = []
            for p,q in zip(poly,poly[1:]+poly[:1]):
                a, b = s*(p[0]-edge), s*(q[0]-edge)
                if a >= 0:
                    out.append(p)
                if (a < 0) != (b < 0):
                    k = a/(a-b)
                    out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
            poly = out
            if not poly:
                break
        if len(poly) > 2 and abs(sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))) > 1:
            plate(poly,z-.2,.3,color)


@contextmanager
def rolled(x, y, angle):
    """Turn what the block draws about an axis that points at the pilot."""
    first = len(verts)
    yield
    c, s = cos(angle), sin(angle)
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (x+(a-x)*c-(b-y)*s,y+(a-x)*s+(b-y)*c,d)

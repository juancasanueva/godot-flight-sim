"""More tools for side consoles in baked light: bent sheets, quarter-turn fasteners, bat switches,
fluted knobs, round dials. Used with tray_kit.py by the scripts that build with `lit=True`.

A paint that tray_kit.py does not have is looked up by its name, so the script has to mix it first.
"""
from math import cos, sin, tau, radians

import tray_kit
from tray_kit import *


def named(title):
    """Paint of the script that runs."""
    return next(i for i,mat in enumerate(palette) if mat.name == title)


def sheet(points, mat, thick=3, away=False):
    """Flat piece of metal of any outline, its upper side at the given points."""
    a, b, c = (Vector(p) for p in points[:3])
    n = sum(((Vector(p)-a).cross(Vector(q)-a) for p,q in zip(points[1:],points[2:])),Vector()).normalized()
    if (n.z < 0) != away:
        n, points = -n, points[::-1]
    loft([[Vector(p)-n*thick for p in points],[Vector(p) for p in points]],mat,False)


def tube(points, r, mat, n=12):
    """Bent rod with closed corners."""
    pts = [Vector(p) for p in points]
    rows = []
    u = None
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u = d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rows.append([p+(u*cos(k*tau/n)+v*sin(k*tau/n))*r for k in range(n)])
    loft(rows,mat)


def turned(x, y, path, mat, n=48):
    """Ring turned about an upright axis from (radius, height) pairs, without ends."""
    first = len(vertices)
    for r,z in path:
        vertices.extend(frame_() @ Vector((x+r*cos(i*tau/n),y+r*sin(i*tau/n),z)) for i in range(n))
    for k in range(len(path)-1):
        for i in range(n):
            j = (i+1)%n
            p = first+k*n
            face((p+i,p+j,p+n+j,p+n+i),mat,True)


def frame_():
    return tray_kit.frame


def bent(points, r, steps=5):
    """Path with round corners."""
    out = [Vector(points[0])]
    for a,p,b in zip(points,points[1:],points[2:]):
        a, p, b = Vector(a), Vector(p), Vector(b)
        u, v = a-p, b-p
        d = min(r,u.length*.48,v.length*.48)
        for j in range(steps+1):
            t = j/steps
            out.append(p+u.normalized()*d*(1-t)**2+v.normalized()*d*t*t)
    return out+[Vector(points[-1])]


# --- Fittings ---------------------------------------------------------------------------------------
def say(x, y, title, size=3.3, z=3.3, mat=ink):
    size *= 1.24
    lines = title.split('\n')
    for i,line_ in enumerate(lines):
        text(x,y-size*.5+((len(lines)-1)/2-i)*size*1.36,z,line_,size,mat)


def down_(x, y, title, size=4.2, step=6.4):
    """Letters one under the other."""
    for i,c in enumerate(title):
        text(x,y-size*.5+((len(title)-1)/2-i)*step,3.3,c,size)


def mark(x, y, u, v, w=.6, z=3.3):
    stroke(x,y,u,v,z,w,named('Engraving'))


def fastener(x, y, r=4.6, z=3):
    """Quarter-turn fastener, its slot worn bright."""
    disk(x,y,z+.5,r*1.12,1,named('Shroud'),20)
    disk(x,y,z+1.1,r,1,rim,20)
    with local(x,y,z+1.3,(x*.7+y*1.3)):
        stroke(-r*.8,0,r*.8,0,0,1.1,named('Machined edges'))


def small(x, y, r=2.5, z=3):
    """Cross-head screw."""
    disk(x,y,z+.3,r*1.2,1,named('Shroud'),14)
    disk(x,y,z+.9,r,1,rubber,14)
    with local(x,y,z+1.1,(x+y)*.46):
        stroke(-r*.7,0,r*.7,0,0,.6,named('Machined edges'))
        stroke(0,-r*.7,0,r*.7,0,.6,named('Machined edges'))


def slab(points, mat=plate, z=3, thick=5):
    """Panel of any outline with a broken edge."""
    middle = sum((Vector((*p,0)) for p in points),Vector())/len(points)
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    points = points if area > 0 else points[::-1]
    def grown(k, h):
        return [((p[0]-middle.x)*(1-k/max(20,abs(p[0]-middle.x)))+middle.x,(p[1]-middle.y)*(1-k/max(20,abs(p[1]-middle.y)))+middle.y,h) for p in points]
    loft([grown(0,z-thick),grown(0,z-.8),grown(.8,z)],mat,False)


def panel_(x, y, w, h, r=2, holds=None, inset=(8,7)):
    """Black panel held by fasteners, in its corners or at the given places."""
    a, b = w/2, h/2
    slab([(x-a+r,y-b),(x+a-r,y-b),(x+a,y-b+r),(x+a,y+b-r),(x+a-r,y+b),(x-a+r,y+b),(x-a,y+b-r),(x-a,y-b+r)])
    for u,v in holds or [(i*(a-inset[0]),j*(b-inset[1])) for i in (-1,1) for j in (-1,1)]:
        fastener(x+u,y+v)


def bat(x, y, lean=1, live=None, long=20, side=0, z=3, tip=None, flat=False):
    """Steel switch in a pale nut with a dark red boot."""
    disk(x,y,z+.6,7,1,rubber,20)
    turned(x,y,[(6.2,z),(6.4,z+3.4),(5.4,z+4),(4,z+3.6),(3.8,z+1.5)],nickel,20)
    disk(x,y,z+3,4.1,2,named('Switch boots'),16)
    def lever_():
        rod((0,0,0),(0,0,long*.34),2.1,rim,12,2.3)
        if flat:
            box(0,0,long+4,8.4,4.4,long*.72,nickel,1.2)
            return
        paint_ = nickel if tip is None else tip
        loft([oval(0,0,h,r,r,16) for h,r in ((long*.3,2.2),(long*.36,2.8),(long*.98,3.7),(long+1.4,3.5),(long+2.6,2.5),(long+3,1.2))],paint_)
    if live:
        with part('Switch '+live,x,y,z+2):
            lever_()
    else:
        with local(x,y,z+2), local(0,0,0,-lean*.33,'X'), local(0,0,0,side*.33,'Y'):
            lever_()


def fluted(x, y, angle=0, r=9, live=None, h=13, n=9, z=3, ticks=0):
    """Grey knob with deep flutes and a white line; clockwise `angle` from the top."""
    for i in range(ticks):
        with local(x,y,z+.3,2.3-i*4.6/(ticks-1)):
            stroke(0,r+3,0,r+6,0,.6,named('Engraving'))
    disk(x,y,z+1,r+1.6,2,rubber,28)
    def body():
        star = [(r*(1-.17*(max(0,cos(n*a))**3)),a) for a in [i*tau/(n*6) for i in range(n*6)]]
        rows = [[(q*k*sin(a),q*k*cos(a),d) for q,a in star[::-1]] for d,k in ((0,1.06),(h*.2,1.02),(h*.86,.95),(h,.88))]
        loft(rows,ivory)
        disk(0,0,h+.3,r*.66,.6,rubber,24)
        stroke(0,r*.05,0,r*.86,h+.5,1.3,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-angle):
            body()


def selector(x, y, angle=0, r=10, live=None, h=13, z=3, marks=()):
    """Round skirt with a raised bar that points at its place; `marks` are (degrees, word)."""
    for degrees,word in marks:
        a = radians(degrees)
        u, v = sin(a), cos(a)
        mark(x+u*(r+1.6),y+v*(r+1.6),x+u*(r+4.4),y+v*(r+4.4))
        if word:
            say(x+u*(r+6+len(word)*1.15),y+v*(r+8),word,2.7)
    disk(x,y,z+1,r+1.4,2,rubber,28)
    def body():
        loft([oval(0,0,d,q,q,32) for d,q in ((0,r),(h*.4,r*.98),(h*.48,r*.9))],ivory)
        w = r*.36
        pts = [(-w,-r*.92),(w,-r*.92),(w*1.05,r*.55),(0,r*1.12),(-w*1.05,r*.55)]
        loft([[(u*k,v*k,d) for u,v in pts] for d,k in ((h*.4,1),(h*.94,.96),(h,.86))],ivory,False)
        stroke(0,-r*.1,0,r*.88,h+.2,1.2,ink)
    if live:
        with part('Switch '+live,x,y,z+1):
            body()
    else:
        with local(x,y,z+1,-radians(angle)):
            body()


def button(x, y, r=6, mat=None, z=3, h=4):
    turned(x,y,[(r+1.6,z),(r+1.6,z+2.4),(r+.6,z+2.8),(r,z+1)],rim,24)
    loft([oval(x,y,d,q,q,24) for d,q in ((z,r*.94),(z+h-1,r*.94),(z+h,r*.8))],named('White keys') if mat is None else mat)


def hoop(x, y, w, h=15, along=False, z=3):
    """Wire guard beside a switch."""
    pts = bent([(-w/2,0,0),(-w/2,0,h),(w/2,0,h),(w/2,0,0)],7,6)
    with local(x,y,z,tau/4 if along else 0):
        tube(pts,1.5,nickel,10)


def flap(x, y, w=15, h=27, z=3, open_=False):
    """Red guard folded over a switch."""
    for i in (-1,1):
        box(x+i*(w/2-.8),y,z+9,1.6,h,9,red,.4)
    with local(x,y-h/2,z+9,.1,'X'):
        box(0,h/2,1.4,w,h,1.6,red,1)
        box(0,h-3,3,w*.7,5,3,red,1)
    rod((x-w/2-1,y-h/2+1,z+4),(x+w/2+1,y-h/2+1,z+4),2,rim,10)


def key(x, y, title='', w=18, h=16, size=3, mat=None, z=3, face_=None):
    box(x,y,z+2,w+2,h+2,3,named('Shroud'),1)
    box(x,y,z+3.4,w,h,3,named('Engraving'),1)
    box(x,y,z+3.8,w-1.3,h-1.3,3,plate if face_ is None else face_,.8)
    if title:
        say(x,y,title,size,z+4.1,ink if mat is None else mat)


def hazard(x, y, w, h, z=3, step=9):
    """Yellow plate with black diagonal bars."""
    box(x,y,z+.5,w,h,1,safety)
    t = -(w+h)/2
    while t < (w+h)/2:
        pts = [(t-step*.26,-h/2),(t+step*.26,-h/2),(t+step*.26+h,h/2),(t-step*.26+h,h/2)]
        t += step
        poly = clip([(p[0]-h/2,p[1]) for p in pts],w/2)
        if len(poly) > 2:
            first = len(vertices)
            vertices.extend(frame_() @ Vector((x+u,y+v,z+.75)) for u,v in poly)
            face(range(first,first+len(poly)),rubber)


def clip(poly, a):
    """Cut a polygon at x = -a and x = a."""
    for s in (-1,1):
        out = []
        for p,q in zip(poly,poly[1:]+poly[:1]):
            d, e = a-s*p[0], a-s*q[0]
            if d >= 0:
                out.append(p)
            if (d < 0) != (e < 0):
                k = d/(d-e)
                out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
        poly = out
    return poly


def instrument(x, y, r, square=0, z=0, screws=True):
    """Bezel, black face and glass of a round dial. Gives the height of its face."""
    if square:
        box(x,y,z+7,square,square,8,rubber,5)
        box(x,y,z+8,square-2,square-2,2,rubber,5)
        z += 8
        if screws:
            for i in (-1,1):
                for j in (-1,1):
                    small(x+i*(square/2-6),y+j*(square/2-6),2.6,z)
    elif screws:
        for i in (-1,1):
            for j in (-1,1):
                small(x+i*(r*.8+4),y+j*(r*.8+4),2.4,z)
    turned(x,y,[(r+4.4,z-2),(r+4,z+4.4),(r+2.8,z+5.6),(r+1.4,z+5.2),(r+.8,z+3.6),(r+.6,z)],rubber,56)
    disk(x,y,z+.5,r+1,2,named('Instrument dial'),56)
    disk(x,y,z+4.6,r+1,.2,named('Gauge glass'),56)
    return z+.8


def ticks(x, y, z, r, places, long=4, w=.8):
    for degrees in places:
        a = radians(degrees)
        stroke(x+sin(a)*(r-long),y+cos(a)*(r-long),x+sin(a)*r,y+cos(a)*r,z,w,ink)


def ring_of(x, y, z, r, pairs, size):
    for degrees,word in pairs:
        a = radians(degrees)
        say(x+sin(a)*r,y+cos(a)*r,str(word),size,z)


def hand(name, x, y, z, r, w=3, tail=.2, tip=.95, mat=ink):
    """Needle that Godot turns."""
    with part('Needle '+name,x,y,z):
        pts = [(-w*.3,-r*tail),(w*.3,-r*tail),(w*.5,r*.3),(w*.4,r*.66),(0,r*tip),(-w*.4,r*.66),(-w*.5,r*.3)]
        loft([[(u,v,d) for u,v in pts] for d in (0,.5)],mat,False)


def between(table):
    def turn(v):
        for (a,p),(b,q) in zip(table,table[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return table[-1][1]
    return turn


# --- Seats and floors ---------------------------------------------------------------------------------
def rounded(points, r, steps=5):
    """Closed outline with round corners."""
    pts = [Vector((*p,0)) for p in points]
    out = []
    for i,p in enumerate(pts):
        a, b = pts[i-1]-p, pts[(i+1)%len(pts)]-p
        d = min(r,a.length*.48,b.length*.48)
        for j in range(steps+1):
            t = j/steps
            q = p+a.normalized()*d*(1-t)**2+b.normalized()*d*t*t
            out.append((q.x,q.y))
    return out


def ribbon(points, w, mat, thick=2.4, stitched=True):
    """Strap along a path; `points` are (place, direction across)."""
    rows, path = [], [Vector(p) for p,_ in points]
    for i,(p,across) in enumerate(points):
        along = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        u = Vector(across); u = (u-along*u.dot(along)).normalized()
        n = along.cross(u)
        n = n if n.z+n.y*.8 > 0 else -n
        c = path[i]
        rows.append((c,u,n,along))
    thread = named('Trim')
    ring_ = lambda c,u,n: [c+u*(a*w/2)+n*(b*thick/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    order = rows[0][1].cross(rows[0][2]).dot(rows[0][3]) > 0
    loft([ring_(c,u,n) if order else ring_(c,u,n)[::-1] for c,u,n,_ in rows],mat)
    if stitched:
        for (c,u,n,_),(d,v,m,_) in zip(rows,rows[1:]):
            long = (d-c).length
            k = max(1,round(long/8))
            for i in range(k):
                for side in (-1,1):
                    a, b = c.lerp(d,(i+.2)/k), c.lerp(d,(i+.75)/k)
                    o, q = u*(side*(w/2-4)), n*(thick/2+.25)
                    way = (b-a).normalized(); cross = way.cross(n)*.5
                    first = len(vertices)
                    pts = [a+o+q-cross,b+o+q-cross,b+o+q+cross,a+o+q+cross]
                    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(n) < 0:
                        pts = pts[::-1]
                    vertices.extend(tray_kit.frame @ p for p in pts)
                    face(range(first,first+4),thread)


def arc(points, n=6):
    """More points between the corners of a strap."""
    out = []
    for i in range(len(points)-1):
        a, b, c, d = (Vector(points[max(0,min(len(points)-1,k))]) for k in (i-1,i,i+1,i+2))
        for j in range(n):
            t = j/n
            out.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)/2)
    return out+[Vector(points[-1])]


def plank(points, coat):
    """One flat face, seen from the side where its corners run counterclockwise."""
    first = len(vertices)
    vertices.extend(tray_kit.frame @ Vector(p) for p in points)
    face(range(first,first+len(points)),coat)

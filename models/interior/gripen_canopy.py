"""Saab JAS 39C Gripen canopy: the broad bow with its two mirrors, slotted handles, bolts and laced
cables, the black covers and the gutters of the sills, the foot of the windscreen with its studs and
the hoop behind the seat. Run from repo root in Blender.

The edges of the bow were traced on a photograph; it stands 20 mm higher than there.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import casting, lathe, phillips, solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'7d8488'),(rim,'5d6063'),(screw,'8b8a85'),(panel,'3c3e41'),(hood,'343432'),(boot,'2a2c2e'),(black,'2a2b2d'),(alloy,'c0c0ba'),
        (key,'94999b'),(red,'b03a22'),(yellow,'cf9a1e'),(white,'e2e3dd')]:
    recolor(coat,rgb)
tube_ = paint('Anodized sill', '5f625c', .08, .3, .45)
sill_ = paint('Rolled sill', '5f625c', .08, .3, .45)
plate_ = paint('Rolled sill', '484a48', .08, .25, .5)
arch_ = paint('Seat castings', '484a48', .08, .25, .5)
band = paint('Inner wall', '424442', .08, .1, .65)
worn = paint('Machined edges', 'a9a79e', .10, .5, .4)
steel = paint('Nickel', 'c2c1bb', .10, .55, .32)
seal = paint('Rubber', '1b1c1d', .04, .0, .85)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
tin = paint('Unit frame', '62655f', .11, .2, .55)
lip = paint('Pane edge', '83867f', .08, .1, .45)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
sleeve = paint('Braided sleeve', '3a3a36', .08, .0, .9)
strap = paint('Trim', '565750', .08, .0, .7)
stone = paint('Primer', '8b8b72', .08, .05, .8)
cover_ = paint('Side panels', '3a3d3f', .08, .15, .55)
roll_ = paint('Rolled sill', '3a3d3f', .08, .15, .55)
rubbed = paint('Worn enamel', '8b897f', .10, .3, .45)
glassy = paint('Flood lens', 'c9cfc6', .1, .0, .2)
TOWARD = Vector((0,0,-1))
dice = Random(39)

# Right half of both edges of the bow, from the crown to the foot, as measured.
INNER = [(0,-112),(80,-99),(138,-80),(176,-59),(205,-35),(233,-3),(260,31),(281,64),(305,106),(331,157),(359,214),(386,272),(405,310),(421,350)]
OUTER = [(0,-157),(100,-147),(200,-118),(245,-95),(287,-63),(324,-26),(357,8),(386,43),(418,87),(446,133),(472,185),(497,238),(520,283),(538,330)]
HALF = 96 # Stations on each half.
AFT = -600


def depth(y):
    """The bow leans: its crown sits forward of its feet."""
    return 492-.2*y


def edge(points):
    """Smooth curve through an edge at even steps, raised at the crown."""
    line_ = smooth([Vector((-points[1][0],points[1][1],0))]+[Vector((x,y,0)) for x,y in points],8)[8:]
    gone = [0]
    for p,q in zip(line_,line_[1:]):
        gone.append(gone[-1]+(q-p).length)
    out, j = [], 0
    for i in range(HALF+1):
        want = gone[-1]*i/HALF
        while gone[j+1] < want-1e-6:
            j += 1
        p = line_[j].lerp(line_[j+1],(want-gone[j])/(gone[j+1]-gone[j]))
        y = p.y-20*(1-ease((p.y-40)/240))
        out.append(Vector((max(p.x,0),y,depth(y))))
    return out


INSIDE, OUTSIDE = edge(INNER), edge(OUTER)
NEAR = Vector((0,-.2,-1)).normalized() # Out of the bow, toward the pilot.


def station(i, off, near):
    """A point of the bow. `off` counts in mm from the inner edge, or back from the outer one when it is
    negative; a fraction in a tuple lies between lip and tube."""
    p, q = INSIDE[i], OUTSIDE[i]
    w = (q-p).length
    u = (q-p)/w
    if isinstance(off,tuple):
        off = 7+(w-28)*off[0]+(off[1] if len(off) > 1 else 0)
    elif off < 0:
        off += w
    return p+u*off+NEAR*near


def run(off, near, first=0, last=HALF):
    """The same place on both halves, from the left foot over the crown to the right one."""
    half_ = [station(i,off,near) for i in range(first,last+1)]
    if first:
        return half_
    return [Vector((-p.x,p.y,p.z)) for p in half_[:0:-1]]+half_


def out_of(i):
    return (OUTSIDE[i]-INSIDE[i]).normalized()


def at_height(y, off, near, s=1):
    """Place of the right half where its inner edge passes a height."""
    i = min(range(HALF+1),key=lambda k: abs(INSIDE[k].y-y))
    p = station(i,off,near)
    return Vector((s*p.x,p.y,p.z)), i


def mirrored(s, v):
    return Vector((s*v.x,v.y,v.z))


# --- The bow --------------------------------------------------------------------------------------------
STEP_ = (.52,) # Where the wide inner band steps down to the channel of the bolts.


def bow():
    # Lip of the windscreen, a rolled edge with a rubbed corner.
    skin([run(2,-46),run(0,-40),run(0,-2),run(1,3)],arch_)
    skin([run(1,3),run(3.4,5.6),run(6,5.4),run(7,3)],lip)
    skin([run(7,3),run(8,1.6),run((.02,),2.4)],seal)
    # The band the pilot sees most, a little hollow.
    skin([run((.02,),2.4),run((.14,),5),run((.30,),7),run((.46,),9.6)],band)
    skin([run((.46,),9.6),run((.49,),11.6),run((.52,),12)],arch_)
    skin([run((.52,),12),run((.55,),10.8),run((.56,),7),run((.57,),2)],arch_)
    # Channel of the bolts and cables.
    skin([run((.57,),2),run((.80,),2.6),run((.97,),4)],band)
    skin([run((.97,),4),run(-21,8),run(-20,13)],seal)
    # Round outer tube.
    ring_ = [(-20,13),(-18.4,17.4),(-15.4,20.4),(-11.6,21.8),(-7.6,21),(-4,18.2),(-1.4,13.6),(-.2,8),(0,0),(-1,-30)]
    skin([run(a,b) for a,b in ring_],tube_)
    # Rubbed to the metal along the step and the lip.
    for off,near,wide in ((STEP_,12.1,1.1),(3.4,5.7,.8)):
        for s in (-1,1):
            i = 3
            while i < HALF-8:
                n = dice.randint(2,6)
                if dice.random() < .42:
                    rows = []
                    for k in (-1,0,1):
                        rows.append([mirrored(s,station(j,off,near)+out_of(j)*k*wide*sin(pi*(j-i)/n)*.5+NEAR*.08) for j in range(i,i+n+1)])
                    skin(rows,worn,False,None)
                i += n+dice.randint(2,9)
    # Joint of the tube.
    for s in (-1,1):
        i = at_height(66,0,0)[1]
        tube([mirrored(s,station(i,a,b)+NEAR*.15) for a,b in ring_[:9]],.6,shroud,6)


def bolts():
    path = [station(i,(.84,),3) for i in range(HALF+1)]
    for s in (-1,1):
        for p,_ in spaced(path,52,30):
            i = min(range(HALF+1),key=lambda k: (path[k]-p).length)
            if (path[i].x > 212 and path[i].y < 48) or path[i].x < 30:
                continue
            a = mirrored(s,p)
            button(a,8.4,1.2,seal,NEAR,20)
            button(a+NEAR*1,5.6,4.4,arch_,NEAR,18)
            button(a+NEAR*4.8,2.4,1,steel,NEAR,10)
        # Two screws with broad washers low on the band.
        for y,off in ((196,(.62,)),(240,(.66,))):
            p,_ = at_height(y,off,5,s)
            button(p,13,2,tin,NEAR,28)
            button(p+NEAR*1.6,8,3,arch_,NEAR,24)
            q = p+NEAR*4.9
            for a,b in ((4.6,.9),(.9,4.6)):
                box_at(q,a,b,shroud)
        # Smaller ones on the band beside the crown.
        for y,off in ((-86,(.22,)),(-60,(.24,)),(96,(.16,)),(284,(.24,))):
            p,_ = at_height(y,off,5,s)
            button(p,5.6,1.8,tin,NEAR,18)
            button(p+NEAR*1.4,3.2,1,shroud,NEAR,10)


def box_at(p, a, b, color):
    """Small flat mark that faces the pilot on the bow."""
    first = len(verts)
    u, v = Vector((1,0,0)), NEAR.cross(Vector((1,0,0))).normalized()
    verts.extend(tuple(p+u*x*a+v*y*b) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)))
    tile(range(first,first+4),color,False,NEAR)


def handles():
    """A slot with a steel rim on each side, its folding handle, and the raised edge around both."""
    for s in (-1,1):
        i0, i1 = at_height(76,0,0)[1], at_height(176,0,0)[1]
        n = i1-i0
        def slot(k, w, near):
            """Point of an outline that runs down one side of the slot and up the other."""
            t = k/40
            down = t < .5
            a = (t*2 if down else 2-t*2)
            i = i0+a*n
            j = min(int(i),HALF-1)
            p = station(j,(.31,),near).lerp(station(j+1,(.31,),near),i-j)
            u = out_of(j)
            r = min(1,min(a,1-a)*n*3.4/w)
            return mirrored(s,p+u*(1 if down else -1)*w*(1-(1-r)**2)**.5)
        for w,near,coat,r in ((9.4,8.6,lip,1.9),(7,7,shroud,1.2)):
            tube([slot(k,w,near) for k in range(41)],r,coat,8)
        first = len(verts)
        pts = [slot(k,8.6,8) for k in range(40)]
        verts.extend(tuple(p) for p in pts)
        tile(list(range(first,first+40)),shroud,False,NEAR)
        # Bar of the handle, and the catch at its lower end.
        a, b = station(i0+2,(.31,),11), station(i1-2,(.31,),11)
        way_ = (b-a).normalized()
        bar = [mirrored(s,a+way_*3),mirrored(s,a+way_*5+NEAR*5),mirrored(s,a.lerp(b,.5)+NEAR*7),mirrored(s,b-way_*20+NEAR*5),mirrored(s,b-way_*17)]
        tube(smooth(bar,5),3.3,steel,12)
        solid([[mirrored(s,b+way_*x+out_of(i1)*y+NEAR*h) for x,y in ((-14,-6),(-14,6),(10,8),(16,3),(12,-7))] for h in (-2,6)],tin)
        button(mirrored(s,b+way_*2+NEAR*6),3.4,2,shroud,NEAR,14)
        # Raised edge in the shape of a drop.
        ring_ = []
        for k in range(49):
            t = k/48
            down = t < .5
            v = t*2 if down else 2-t*2
            i = at_height(56,0,0)[1]+v*(at_height(262,0,0)[1]-at_height(56,0,0)[1])
            j = min(int(i),HALF-1)
            wide = .24*sin(pi*min(1,v*1.02))**.45
            off = (.30+(wide if down else -wide*.86),)
            ring_.append(mirrored(s,station(j,off,7.4).lerp(station(j+1,off,7.4),i-j)))
        tube(ring_,2.6,arch_,8)


def mirror(title, s, y, length, width, round_):
    """Glass that follows the outer half of the bow, in a thick dark frame."""
    path = [station(i,(.74,),21) for i in range(HALF+1)]
    mid = min(range(HALF+1),key=lambda k: abs(path[k].y-y))
    middle = path[mid]
    way_ = (path[mid+4]-path[mid-4]).normalized()
    out = (out_of(mid)-way_*out_of(mid).dot(way_)).normalized()
    n_ = way_.cross(out).normalized()
    n_ = n_ if n_.z < 0 else -n_
    bend, m = 460.0, 26
    ring_ = []
    for side_ in (1,-1):
        for k in range(m+1):
            a = -cos(pi*k/m)*side_*length/2
            rest = min(1,max(0,(length/2-abs(a))/round_))
            h = side_*(width/2-round_*(1-(1-(1-rest)**2.2)**.5 if rest < 1 else 0))
            wide = 1+.10*a/length # A little broader at its lower end.
            sag = -(a*a)/(2*bend)
            ring_.append(middle+way_*a+out*(h*wide+sag))
    centre = sum(ring_,Vector())/len(ring_)
    n = len(ring_)
    away = []
    for i in range(n):
        d = (ring_[(i+1)%n]-ring_[i-1]).normalized()
        v = d.cross(n_).normalized()
        away.append(v if v.dot(ring_[i]-centre) > 0 else -v)
    row = lambda grow, near: [mirrored(s,p+o*grow+n_*near) for p,o in zip(ring_,away)]
    loops = [row(5.4,-20),row(7,-12),row(7.2,-3),row(6.4,1.2),row(4.6,2.6),row(2.2,2.8),row(.8,1.8),row(-.5,-1.8)]
    face_ = mirrored(s,n_)
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            o = mirrored(s,away[i])
            tile([start,start+1,start+2,start+3],(arch_,arch_,arch_,lip,arch_,arch_,seal)[j],True,[o-face_,o,o+face_*.6,o+face_*2,face_,face_*2-o,face_*.6-o][j])
    looking_glass(title,row(-.4,-1.4),mirrored(s,centre-n_*1.4),face_,silver)


def crown():
    """Two black clips beside the crown, and the plate in its middle."""
    for s in (-1,1):
        i = min(range(HALF+1),key=lambda k: abs(INSIDE[k].x-112))
        u, p = out_of(i), station(i,16,4)
        d = u.cross(NEAR)
        block = lambda c, a, b, h0, h1, coat: solid([[mirrored(s,c+d*x*a+u*y*b+NEAR*h) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for h in (h0,h1)],coat)
        block(p,19,9,0,9,arch_)
        block(p+d*3,9,6.4,9,17,cover_)
        block(p-d*11,3.4,8,9,14,steel)
        tube([mirrored(s,p-d*15+u*6+NEAR*10),mirrored(s,p-d*6+u*9+NEAR*17),mirrored(s,p+d*9+u*7+NEAR*19)],1.8,steel,10)
        for x in (-14,14):
            button(mirrored(s,p+d*x-u*3+NEAR*9),2.6,1.6,steel,NEAR,12)
        # Pale rub strip next to it.
        strip_ = [mirrored(s,station(k,(.10,),6.4)) for k in range(i+5,i+14)]
        tube(strip_,2.6,strap,8)


def looms():
    """Cables that run down the channel, laced together, and the pale pipe beside them."""
    top = at_height(78,0,0)[1]
    for s in (-1,1):
        for (f,near,r,coat),ph in zip((((.74,),7,4,sleeve),((.80,),8.4,2.6,seal),((.88,),8,3.2,strap),((.69,),6,2,stone)),(0,1.4,2.6,4)):
            path = []
            for i in range(top,HALF+1,2):
                w = (i-top)/(HALF-top)
                k = f[0]+.035*sin(i*.33+ph)*w
                path.append(mirrored(s,station(i,(k,),near+1.6*sin(i*.21+ph))))
            tube(smooth(path,3),r,coat,10)
        for i in range(top+4,HALF-1,6):
            a, b = station(i,(.66,),4), station(i,(.92,),4)
            tube([mirrored(s,a),mirrored(s,a.lerp(b,.2)+NEAR*9),mirrored(s,a.lerp(b,.8)+NEAR*10),mirrored(s,b)],1.3,tin if i%12 else shroud,8)
        for y in (120,214):
            p,i = at_height(y,(.79,),6,s)
            q,_ = at_height(y+16,(.79,),6,s)
            rod(tuple(p+NEAR*3),tuple(q+NEAR*3),7.4,boot,18)
            rod(tuple(p.lerp(q,.3)+NEAR*3),tuple(p.lerp(q,.6)+NEAR*3),8.2,tin,18)
        pipe_ = [mirrored(s,station(i,(.60,),6)) for i in range(at_height(262,0,0)[1],HALF+1,2)]
        tube(pipe_,3.6,silver,12)


# --- Sills ---------------------------------------------------------------------------------------------------
# Upper edge of the right cover, from the panel aft.
COVER = [(330,268,646),(352,280,590),(378,290,520),(402,298,440),(424,303,366),(439,305,290),(446,305,180),(446,305,-120),(446,305,AFT)]
TUBE = [(528,300,452),(530,292,420),(531,288,360),(532,284,240),(534,280,0),(536,278,-300),(538,278,AFT)]


def sills():
    for s in (-1,1):
        line_ = [mirrored(s,p) for p in smooth([Vector(p) for p in COVER],6)]
        n = len(line_)
        side_ = []
        for i in range(n):
            d = line_[min(i+1,n-1)]-line_[max(i-1,0)]
            v = Vector((-s*abs(d.z),0,-d.x*s*(1 if d.z < 0 else -1)*s)).normalized()
            v = Vector((d.z,0,-d.x)).normalized()
            side_.append(v if v.x*s < 0 else -v)
        row = lambda in_, down: [p+v*in_+Vector((0,down,0)) for p,v in zip(line_,side_)]
        up = Vector((0,-1,0))
        inward = Vector((-s,0,-.2))
        # Rolled upper edge, the plate with a pressed step, and its turned foot. The widest facet of a
        # roll lies on top: light_map.py starts there, and reaches both sides.
        skin([row(-14,1),row(-9,-2.4),row(-2,-3.5),row(1.2,-2.4),row(3.2,-.4),row(4.4,3)],roll_,True,up+inward*.3)
        skin([row(4.4,3),row(4.6,22),row(2.6,25),row(2.6,58),row(4.4,61),row(4.4,68),row(1,72),row(-10,73)],roll_,True,inward)
        for i in range(4,n-3,3):
            p = line_[i]+side_[i]*2.8+Vector((0,42,0))
            button(p,5.2,2.6,tin,side_[i],16)
            button(p+side_[i]*2.2,2.6,.9,shroud,side_[i],8)
        i = 3
        while i < n-6:
            k = dice.randint(2,4)
            if dice.random() < .4:
                a = [line_[j]+side_[j]*2.4+Vector((0,-1.25,0)) for j in range(i,i+k+1)]
                b = [p+(Vector((0,-1.25,0))-side_[j]*1.2)*sin(pi*q/k) for q,(p,j) in enumerate(zip(a,range(i,i+k+1)))]
                c = [p+side_[j]*.3+Vector((0,1.4*sin(pi*q/k),0)) for q,(p,j) in enumerate(zip(a,range(i,i+k+1)))]
                skin([b,a,c],rubbed,False,None)
            i += k+dice.randint(1,5)
        # Back of the plate, and the gutter out to the tube.
        gutter = [mirrored(s,p) for p in smooth([Vector(p) for p in COVER[3:]],6)]
        deep = [[p+Vector((s*a,b,0)) for p in gutter] for a,b in ((12,0),(14,34),(20,42),(58,42),(66,34))]
        skin(deep,seal,True,None)
        outer = [mirrored(s,Vector(p)) for p in TUBE]
        outer = smooth(outer,6)
        skin([[p+Vector((-s*20,46,0)) for p in outer],[p+Vector((-s*19,8,0)) for p in outer],[p+Vector((-s*17,-4.6,0)) for p in outer]],plate_,True,Vector((-s,-.4,0)))
        ring_ = [(-17,-4.6),(-14,-11),(-9,-16.6),(-2,-19),(7,-17),(12,-12)]
        skin([[p+Vector((s*a,b,0)) for p in outer] for a,b in ring_],sill_,True,None)
        skin([[p+Vector((s*a,b,0)) for p in outer] for a,b in ((12,-12),(15,-4),(16,6),(14,60))],tube_,True,Vector((s,0,0)))
        for p,_ in spaced(outer,34,40):
            a = p+Vector((-s*15.4,-5.6,0))
            button(a,3.4,1.4,tin,Vector((-s*.7,-.7,0)),12)
        # Floor between the gutter and the tube: nothing outside shows over the cover.
        def abeam(points, z):
            for p,q in zip(points,points[1:]):
                if p.z >= z >= q.z:
                    return p.lerp(q,(p.z-z)/max(p.z-q.z,1e-6))
            return points[0] if z > points[0].z else points[-1]
        floor_ = [[abeam(gutter,z)+Vector((s*a,b,0)) for a,b in ((56,43),(65,36))]+[abeam(outer,z)+Vector((-s*a,b,0)) for a,b in ((17,40),(12,20))] for z in range(440,AFT,-20)]
        skin(floor_,seal,True,Vector((-s,-1,0)))
        mechanism(s)
        # Leads along the gutter.
        for a,b,r,coat,ph in ((26,34,4,sleeve,0),(34,36,3,seal,1.2),(41,33,2.6,strap,2.1),(50,36,4.4,boot,3),(46,28,2,stone,4)):
            path = [Vector((p.x+s*(a+2.4*sin(i*.5+ph)),p.y+b+1.6*sin(i*.37+ph),p.z)) for i,p in enumerate(gutter)]
            tube(path[3:],r,coat,9)
        # Its closed front, below the foot of the bow.
        plates = [[Vector((s*x,y,z)) for x in (402,470,556)] for y,z in ((284,436),(330,440),(400,446))]
        skin(plates,band,False,None)


def mechanism(s):
    """Locks of the canopy in the gutter: forks, levers, springs and their bolts."""
    for z in (300,60,-190,-420):
        x, y = 484, 316
        solid([[(s*(x+a),y+b,z+d) for a,b in ((-18,22),(-18,-6),(-8,-17),(8,-17),(16,-4),(16,22))] for d in (-9,-3)],tin)
        solid([[(s*(x+a),y+b,z+d) for a,b in ((-18,22),(-18,-6),(-8,-17),(8,-17),(16,-4),(16,22))] for d in (6,12)],tin)
        rod((s*x,y-7,z-16),(s*x,y-7,z+19),5,steel,16)
        rod((s*x,y-7,z-18),(s*x,y-7,z-14),7.6,steel,6)
        solid([[(s*(x+a),y+b,z+d) for a,b in ((-5,-12),(5,-12),(9,14),(-9,14))] for d in (-3,6)],arch_)
        # Rod with a spring to the next one.
        rod((s*(x+4),y+4,z-20),(s*(x+4),y+4,z-150),3.6,steel,12)
        turns = [Vector((s*(x+4+7*cos(i*tau/9)),y+4+7*sin(i*tau/9),z-34-i*.86)) for i in range(82)]
        tube(turns,1.1,tin,6)
        rod((s*(x+4),y+4,z-24),(s*(x+4),y+4,z-32),8.4,boot,18)
        rod((s*(x+4),y+4,z-105),(s*(x+4),y+4,z-112),8.4,boot,18)
        for d in (-52,-88,34):
            button(Vector((s*(x-24),y-1,z+d)),5,3,steel,Vector((0,-1,0)),6)
    # Dark round housings that stand up beside the foot of the bow.
    for z,r,h in ((372,13,16),(346,9,10)):
        rod((s*470,330,z),(s*470,318-h,z),r,boot,24)
        rod((s*470,318-h,z),(s*470,314-h,z),r*.7,tin,20)
        button(Vector((s*470,314-h,z)),r*.4,2,steel,Vector((0,-1,0)),12)


def signal():
    """The clear lamp with its yellow guard at the left cover, and its name plate."""
    c = Vector((-392,284,512))
    rod(tuple(c+Vector((0,14,0))),tuple(c+Vector((0,-2,0))),17,boot,30)
    solid([[tuple(c+Vector((x,-2-h,z))) for x,z in ((-19,-15),(19,-15),(19,17),(-19,17))] for h in (0,7)],yellow)
    solid([[tuple(c+Vector((x*k,-9-h,1+z*k))) for x,z in ((-13,-11),(13,-11),(13,11),(-13,11))] for h,k in ((0,1),(7,.96),(10,.78))],glassy,True)
    for x in (-15.6,15.6):
        solid([[tuple(c+Vector((x+a,-9-h,1+z))) for a,z in ((-2.6,-13),(2.6,-13),(2.6,13),(-2.6,13))] for h in (0,9)],yellow)
    with seated(c+Vector((26,16,-26)),(.8,0,.6),(-.42,.62,.55)):
        front_kit.box(0,0,0,30,9,3,black,1.4)
        label(0,0,-.1,'CRAB',6,white)


# Lower edge of the windscreen, from the right foot of the bow to the middle of the nose.
SCREEN_FOOT = [(414,306,440),(410,310,500),(406,317,580),(400,325,670),(388,334,770),(356,342,880),(300,349,990),(220,355,1090),(120,359,1160),(0,360,1190)]


def nose():
    """Foot of the windscreen with its row of studs, and what lies below it beside the shade."""
    for s in (-1,1):
        path = smooth([Vector((s*x,y,z)) for x,y,z in SCREEN_FOOT],4)
        n = len(path)
        ways = [(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized() for i in range(n)]
        ins = [Vector((-s*abs(w.z),0,-abs(w.x))).normalized() for w in ways]
        row = lambda in_, down: [p+v*in_+Vector((0,down,0)) for p,v in zip(path,ins)]
        skin([row(-10,-13),row(-4,-17),row(2,-15),row(6,-10)],arch_,True,Vector((0,-1,0)))
        skin([row(6,-10),row(20,10),row(24,16),row(25,60)],band,True,None)
        for i,(p,w) in enumerate(spaced(path,27,14)):
            if p.z < 1000:
                v = Vector((-s*abs(w.z),0,-abs(w.x))).normalized()
                a = p+v*13.4+Vector((0,.6,0))
                o = (v*.75+Vector((0,-.66,0))).normalized()
                button(a,6.4,1.4,seal,o,16)
                button(a+o*1.2,4.6,3.8,tin,o,14)
        rows = [row(-10,-13),row(-50,12),[Vector((s*max(abs(p.x)+48,470 if p.z < 760 else 0),p.y+300,p.z+20)) for p in path]]
        skin(rows,band,False,None)
        inner = [Vector((s*max(0,abs(p.x)-22-46*ease((p.z-740)/60)),p.y+30,p.z)) for p in path]
        skin([row(20,10),inner],band,False,Vector((0,-1,0)))
        # Leads that come up behind the shade.
        for r,off in ((5,0),(3.4,12),(4.2,23)):
            lead = [Vector((s*x,y+off,z)) for x,y,z in [(424,372,470),(420,352,530),(410,338,600),(396,330,690),(370,330,780)]]
            tube(smooth(lead,5),r,sleeve if r > 4.5 else seal,10)


def hoop():
    """Frame of the canopy behind the seat."""
    pts = [(560,560)]
    for i in range(49):
        a = pi*i/48
        c, d = cos(a), sin(a)
        pts.append(((abs(c)**.92*(1 if c > 0 else -1))*548,360-(360+290)*d**.95))
    pts.append((-560,560))
    rows = [[Vector((x*k,(y-80)*k+80,AFT+h)) for x,y in pts] for h,k in ((30,1.0),(28,.95),(22,.94),(-18,.94),(-22,.95),(-22,1.0))]
    skin(rows,tube_)
    for i in range(3,48,3):
        x, y = pts[i]
        dome(Vector((x*.94,(y-80)*.94+80,AFT+2)),-Vector((x,y-80,0)),4,steel,.5,10)


bow()
bolts()
handles()
for side_,name_ in ((1,'RIGHT'),(-1,'LEFT')):
    mirror(name_,side_,-46,182,45,15)
crown()
looms()
sills()
signal()
nose()
hoop()

build('Gripen canopy', 'models/interior/gripen_canopy.glb', 'Gripen_canopy', station='seat', lit=True)

"""F/A-18F canopy: the bow with the windscreen's dark arch inside it, three mirrors, handles and
lights, the sills with their seal, and the hoop behind the seat. Run from repo root in Blender.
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
from front_craft import bulb, casting, lathe, phillips, ringed, rolled, sign, solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'7c8794'),(rim,'6d7176'),(screw,'85878a'),(panel,'45484d'),(hood,'434446'),(boot,'2a2c2f'),(black,'26282c'),(alloy,'bab9b4'),
        (key,'a9afb9'),(red,'b32a20'),(yellow,'dca21f')]:
    recolor(coat,rgb)
band = paint('Anodized sill', '6b6e72', .08, .35, .45)
arch_ = paint('Seat castings', '3a3c40', .08, .25, .55)
worn = paint('Machined edges', 'b2b3b2', .10, .5, .4)
steel = paint('Nickel', 'b3b2ad', .10, .55, .35)
seal = paint('Rubber', '1b1c1e', .04, .0, .85)
shroud = paint('Shroud', '0b0b0c', .02, .0, .95)
bare = paint('Phosphate', '909dac', .10, .1, .55)
wall = paint('Inner wall', '3c3f44', .08, .1, .65)
tin = paint('Unit frame', '53565b', .11, .2, .55)
lip = paint('Pane edge', '8b9094', .08, .1, .45)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
sleeve = paint('Braided sleeve', '35373a', .08, .0, .9)
strap = paint('Trim', '5a5d60', .08, .0, .7)
GREEN = '3fae5e'
TOWARD = Vector((0,0,-1))
dice = Random(18)

WIDE, WAIST, HIGH = 392, 90, -236 # Half width, height where the arch is widest, and crown.
NARROW, KNEE, CORNER = 385, 259, 93.5 # It draws in down to the knee and curls aft onto the sill.
RAIL = [(388,337.3,612),(430,364,-460)] # The right sill runs straight aft from the foot of the arch.
AFT = -600
FACE = -26 # How far the face of the bow stands out toward the pilot from its middle line.


def lean(y):
    """The arch is not upright: its crown sits forward of its feet."""
    return 612-.13*y


def on_rail(z):
    """Middle of the right sill at that distance ahead of the eye."""
    a,b = RAIL
    return Vector(a).lerp(Vector(b),(a[2]-z)/(a[2]-b[2]))


LANDING = lean(KNEE)-CORNER # Here the arch lies flat on the sill, its edge in line with the sill's.


def half_bow():
    """Right half, from the sill to the crown."""
    landing = on_rail(LANDING)+Vector((-8,12,0))
    run = on_rail(LANDING-1)-on_rail(LANDING)
    # Past it the end sinks into the sill, so that only the sill's own edge goes on.
    path = [tuple(landing+run*32+Vector((3,4,0))), tuple(landing+run*8)]
    for i in range(20):
        k = 1-i/20
        a = tau/4*k
        # It arrives along the sill, without a corner.
        ease_ = (k-1)*k*k*CORNER*tau/4
        path.append((NARROW+(landing.x-NARROW)*k*k*(3-2*k)+run.x*ease_, KNEE+(landing.y-KNEE)*sin(a)+run.y*ease_,
            lean(KNEE)-CORNER*(1-cos(a))))
    for i in range(18):
        y = KNEE+(WAIST-KNEE)*i/18
        path.append((WIDE-(WIDE-NARROW)*sin((y-WAIST)/(KNEE-WAIST)*tau/4)**2, y, lean(y)))
    for i in range(41):
        a = tau/4*i/40
        y = WAIST-(WAIST-HIGH)*sin(a)**(2/2.1)
        path.append((WIDE*max(0,cos(a))**(2/2.1), y, lean(y)))
    return path


half = half_bow()
bow = half+[(-x,y,z) for x,y,z in half[-2::-1]]


def frames(path):
    """Each point with the ways out of the arch and away from the pilot."""
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = Vector((p.x, p.y-WAIST if p.y < WAIST else 0, 0))
        u = (u-d*u.dot(d)).normalized()
        yield p,u,d.cross(u)


WAYS = list(frames(bow))


def at(way_, off, deep):
    p,u,n = way_
    return p+u*off+n*deep


def level(y):
    """Place of the right half of the bow at that height."""
    j = next(i for i in range(1,len(half)) if half[i][1] <= y)
    a, b = WAYS[j-1], WAYS[j]
    t = (a[0].y-y)/(a[0].y-b[0].y)
    return tuple(q.lerp(r,t) for q,r in zip(a,b))


# --- The two rings ------------------------------------------------------------------------------------
def rings():
    def foot(p):
        """0 on the arch and 1 where it lies on the sill."""
        return ease((p.y-KNEE)/(on_rail(LANDING).y+12-KNEE))
    def run(off, deep, draw=0):
        return [at(w,off+draw*foot(w[0]),deep) for w in WAYS]
    # Dark arch of the windscreen, farther away and a little narrower.
    skin([run(-18,108),run(-36,98,9),run(-39,93,12),run(-39,37,12),run(-36.6,33,9),run(-26,32)],arch_)
    skin([run(-26,32),run(-24,24),run(-27.4,18)],seal)
    # The bow itself: its corners are rubbed to the metal.
    skin([run(-27.4,18),run(-29,14),run(-29,-14)],band)
    skin([run(-29,-14),run(-27.8,-19.4),run(-24.6,FACE+2.4)],band)
    skin([run(-24.6,FACE+2.4),run(-20,FACE+.4),run(0,FACE-.6),run(21,FACE)],band)
    skin([run(21,FACE),run(25,FACE+1),run(28.6,FACE+5)],band)
    skin([run(28.6,FACE+5),run(29.4,-8)],band)
    skin([run(29.4,-8),run(33,-7.4),run(34.4,-4),run(34.4,46)],bare)
    skin([run(34.4,46),run(-18,108)],seal,False,TOWARD*-1)
    # Corners rubbed to the metal here and there, in slivers that taper to nothing.
    for corner,(u,v),(p,q) in (((-27.8,-19.4),(.217,-.976),(.606,-.795)),((28.6,FACE+5),(.669,.743),(.061,.998))):
        side = 1 if corner[0] > 0 else -1
        i = 4
        while i < len(WAYS)-6:
            n = dice.randint(3,8)
            if dice.random() < .4:
                piece = WAYS[i:i+n+1]
                wide = [0]+[dice.uniform(.3,1)*1.5 for _ in piece[2:]]+[0]
                x, y = corner
                skin([[at(w,x-u*k+side*abs(v)*.1,y-v*k-abs(u)*.1) for w,k in zip(piece,wide)],
                      [at(w,x+side*.14,y-.08) for w in piece],
                      [at(w,x+p*k+side*abs(q)*.1,y+q*k-abs(p)*.1) for w,k in zip(piece,wide)]],worn,False,None)
            i += n+dice.randint(3,12)


def outline_of(first, last, a, b, steps=26, power=.5):
    """Closed outline on the bow between two heights and two offsets, its ends rounded."""
    side = [(first+(last-first)*i/steps) for i in range(steps+1)]
    out = []
    for sign_ in (1,-1):
        for i,y in enumerate(side if sign_ > 0 else side[::-1]):
            t = abs(2*i/steps-1)
            k = (1-max(0,(t-.78)/.22)**2)**power
            m, h = (a+b)/2, (b-a)/2
            out.append((y,m+sign_*h*max(k,.02)))
    return out


def fasteners():
    """Flush screws on the face of the bow and the pins of the windscreen's seal."""
    path = [w[0] for w in WAYS]
    def near(p):
        i = min(range(len(WAYS)),key=lambda j: (WAYS[j][0]-p).length)
        return p, WAYS[i][1], WAYS[i][2]
    for i,(p,_) in enumerate(spaced(path,46,40)):
        if p.z < LANDING+4:
            continue
        w = near(p)
        if not (-62 < p.y < 164 or (p.y < 0 and abs(p.x) < 215) or -205 < p.y < -66): # Behind mirrors, handles and lights.
            q = at(w,15,FACE-.3)
            button(q,6.4,.7,arch_,-w[2],22)
            button(q-w[2]*.4,4.6,1.7,steel,-w[2],20)
            d = w[1].cross(w[2])
            first = len(verts)
            c = q-w[2]*2.2
            verts.extend(tuple(c+w[1]*x*3.2+d*y*.5) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)))
            tile(range(first,first+4),shroud,False,-w[2])
        # Pins stand in from the dark arch, on their washers.
        if p.y < KNEE+20:
            a = at(w,-39,58)
            rod(tuple(a),tuple(a-w[1]*1.6),7.4,seal,20)
            rod(tuple(a),tuple(a-w[1]*7),4.6,tin,14,4.2)
            button(a-w[1]*6.8,3.2,2.4,steel,-w[1],14)
    # Slotted cells at the root of the arch.
    for s in (-1,1):
        root = [WAYS[i] for i in range(len(half)) if 196 < half[i][1] < 345][::-1]
        reach = [0]
        for a,b in zip(root,root[1:]):
            reach.append(reach[-1]+(b[0]-a[0]).length)
        for i in range(int((reach[-1]-20)//36)+1):
            cell = [w for w,t in zip(root,reach) if i*36 <= t <= i*36+27]
            if len(cell) < 2:
                continue
            for off in (-9,8):
                rows = [[at(w,off+k,FACE-.9) for w in cell] for k in (-5.2,5.2)]
                skin([flip(s,row) for row in rows],shroud,False,None)
                edge = [at(w,off+5.7,FACE-1.1) for w in cell]
                tube(flip(s,edge),.7,worn,6)


def handles():
    """Long grab handle on either shoulder: a plate along the bow with a raised grip."""
    for s in (-1,1):
        marks = outline_of(-74,-196,-19,15)
        lay = lambda k, deep: [Vector((s*q.x,q.y,q.z)) for q in [at(level(y),-2+(o+2)*k,FACE-deep) for y,o in marks]]
        rows = [lay(1.05,-3),lay(1,4),lay(.93,6.4),lay(.78,7)]
        skin([r+r[:1] for r in rows],arch_,True,None)
        start = len(verts)
        verts.extend(tuple(p) for p in rows[-1])
        n = len(marks)//2
        for i in range(n-1):
            tile([start+i,start+i+1,start+2*n-2-i,start+2*n-1-i],arch_,True,None)
        path = []
        for i in range(29):
            t = i/28
            y = -84-102*t
            lift = 7+21*min(1,sin(pi*t)*2.4)**.7
            q = at(level(y),-2,FACE-lift)
            path.append(Vector((s*q.x,q.y,q.z)))
        tube(path,8.4,wall,18)
        for y in (-80,-190):
            p,u,n_ = level(y)
            q = at((p,u,n_),-2,FACE-6.6)
            button(Vector((s*q.x,q.y,q.z)),5.4,2.6,steel,Vector((-s*n_.x,-n_.y,-n_.z)),20)


# --- Mirrors ----------------------------------------------------------------------------------------------
def mirror(title, x, y, z, angle, radius_, length, width, round_=22):
    """Glass bent along the arch, its middle pointing out at `angle` above the right."""
    middle = Vector((x-radius_*cos(angle), y+radius_*sin(angle)))
    turn, m = length/2/radius_, 30
    outer, inner = [], []
    for i in range(m+1):
        a = angle-turn*cos(pi*i/m)
        rest = min(1,max(0,1-length/2*(1-abs(a-angle)/turn)/round_))
        h = width/2-round_*(1-(1-rest**2.4)**.5)
        for off,side in ((h,outer),(-h,inner)):
            v = middle.y-(radius_+off)*sin(a)
            side.append(Vector((middle.x+(radius_+off)*cos(a), v, z-.13*(v-y))))
    ring_ = outer+inner[::-1]
    n = len(ring_)
    centre = sum(ring_,Vector())/n
    area = sum(a.x*b.y-a.y*b.x for a,b in zip(ring_,ring_[1:]+ring_[:1]))
    out = []
    for i,p in enumerate(ring_):
        d = ring_[(i+1)%n]-ring_[i-1]
        out.append(Vector((d.y,-d.x,0)).normalized()*(1 if area > 0 else -1))
    row = lambda grow, deep: [p+o*grow+Vector((0,0,deep)) for p,o in zip(ring_,out)]
    loops = [row(4,30),row(5.4,24),row(5.4,3),row(4.8,0),row(3.6,-1.4),row(1.4,-1.6),row(.5,-.6),row(-.4,2.6)]
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            o = out[i]
            tile([start,start+1,start+2,start+3],(arch_,arch_,lip,lip,lip,lip,seal)[j],True,[o-TOWARD,o,o+TOWARD*.6,o+TOWARD*2,TOWARD,TOWARD*2-o,TOWARD*.6-o][j])
    looking_glass(title,row(-.3,2.2),centre+Vector((0,0,2.2)),TOWARD,silver)
    # Dark back, and the stems that carry it on the bow.
    back = row(4,30)
    start = len(verts)
    verts.extend(tuple(p) for p in back)
    tile(list(range(start,start+n)),arch_,False,-TOWARD)
    for k in (m//4,3*m//4):
        p = (outer[k]+inner[k])/2
        rod(tuple(p+Vector((0,0,28))),tuple(p+Vector((0,0,48))),7,steel,14)


def mirrors():
    mirror('RIGHT',389,52,566,.135,250,200,68)
    mirror('LEFT',-389,52,566,pi-.135,250,200,68)
    mirror('CROWN',0,-230,601,pi/2,480,216,54,18)


# --- Lights and boxes --------------------------------------------------------------------------------------
def fittings():
    x, y, z = 163, -203, 584
    with rolled(x,y,.36):
        casting(ringed(x,y,46,62,4,3),z,38,wall,2)
        for a in (-19,19):
            for b in (-27,27):
                phillips(x+a,y+b,z,1.9)
        for i,(name,word,rgb) in enumerate((('LOCK','LOCK',GREEN),('SHOOT','SHOOT',GREEN))):
            sign(x,y-16+i*16,z,32,12.6,word,7.4,name,rgb)
        sign(x,y+16,z,32,12.6,'',7,'STROBE',GREEN,True)
        box(x,y+16,z-2.5,32,12.6,.3,bulb('STROBE',GREEN,.05,.6),.6)
    # Box of the utility light with its two milled knobs.
    x, y, z = -165, -202, 590
    with rolled(x,y,-.36):
        solid([[(x+a,y+b,q) for a,b in [(-24*k,-22*k),(24*k,-22*k),(24*k,20*k),(-24*k,20*k)]] for q,k in ((z,.94),(z+2.4,1),(z+34,1))],wall)
        for a,r in ((-11,8.4),(11,8.4)):
            lathe(x+a,y-2,[(.05,z-15),(r*.7,z-15),(r*.9,z-14),(r,z-11),(r,z-3),(r*1.16,z-2.4),(r*1.16,z+1)],tin,28)
            for i in range(14):
                q = tau*i/14
                rod((x+a+r*cos(q),y-2+r*sin(q),z-12.6),(x+a+r*cos(q),y-2+r*sin(q),z-3.4),.8,wall,6)
            box(x+a,y-2,z-15.6,1.6,r*1.4,.8,white)
        for a in (-20,20):
            phillips(x+a,y+15,z,1.9)
        label(x,y+13.4,z,'UTILITY',4,white)
    # Its lead runs down along the bow, held by clips.
    lead = [at(level(q),21.6,FACE-1.6) for q in (-206,-196,-180,-160,-140,-120,-100,-84,-68,-54)]
    lead = flip(-1,lead)
    tube(smooth(lead,4),2.4,sleeve,10)
    for i in (2,5,8):
        d = (lead[i]-lead[i-1]).normalized()
        rod(tuple(lead[i]-d*2.6),tuple(lead[i]+d*2.6),3.7,steel,12)
    # Magnetic holder of checklists on the other side.
    q = [at(level(v),0,FACE-1.4) for v in (-60,-66)]


# --- Sills ---------------------------------------------------------------------------------------------------
# Sections, from the middle of the sill outwards and down.
EDGE = [(12,-8),(27,-13),(33,-12.4),(37,-9)] # Its first line stays under the face of the bow.
DECK = [(37,-9),(40,4),(56,5)]
GASKET = [(56,5),(58,-6),(64,-10),(74,-10),(80,-6),(82,5)]
LIP = [(82,5),(96,5),(98,-20),(104,-24)]
FLANK = [(104,-24),(108,60)]
TIP = 112 # Height where the outer frame has run into the bow.


def corner(s):
    """The outer frame of the canopy curls up with the bow and tapers into its edge."""
    ways = [w for w in WAYS[2:len(half)] if w[0].y >= TIP]
    gone = [0]
    for (p,_,_),(q,_,_) in zip(ways,ways[1:]):
        gone.append(gone[-1]+(q-p).length)
    p, u, n = ways[0]
    def along(a, b):
        d = on_rail(LANDING)+Vector((a,b,0))-p
        off, deep, on = d.dot(u), d.dot(n), d.dot(u.cross(n))
        line = []
        for (q,v,m),l in zip(ways,gone):
            k = ease(l/gone[-1])
            c = q+v*(off+(min(off,31)-off)*k)+m*(deep+(12-deep*.8)*k)+v.cross(m)*on*(1-k)
            line.append(Vector((s*c.x,c.y,c.z)))
        return line
    for line,coat in ((EDGE,band),(DECK,arch_),(GASKET,seal),(LIP,band),(FLANK,seal)):
        skin([along(a,b) for a,b in line],coat,line != FLANK)


def sills():
    front = LANDING+22
    zs = [front-12*i for i in range(3)]+[front-36-(front-36-AFT)*i/22 for i in range(1,23)]
    for s in (-1,1):
        def run(a, b, z=None):
            return [Vector((s*(on_rail(q).x+a),on_rail(q).y+b,q)) for q in (zs if z is None else z)]
        side = Vector((-s,0,0))
        up = Vector((0,-1,0))
        # Dark rail with a rolled edge, rubbed along its corner.
        skin([run(37,-9),run(33,-12.4),run(27,-13),run(-27,-13),run(-33,-12)],band,True,up)
        skin([run(-33,-12),run(-36.4,-9.6),run(-37.4,-5)],band,True,side+up)
        skin([run(-37.4,-5),run(-38,4),run(-38,48),run(-36,50)],band,True,side)
        i = 0.0
        while i < front-AFT-40:
            n = dice.uniform(20,110)
            if dice.random() < .42:
                z = [front-i-n*j/6 for j in range(7)]
                w = [0]+[dice.uniform(.3,1) for _ in range(5)]+[0]
                a = run(-36.7,-9.8,z)
                b = [p+Vector((s*1.6*k,-1.1*k-.1,0)) for p,k in zip(a,w)]
                c = [p+Vector((-s*.35*k-s*.1,1.7*k,0)) for p,k in zip(a,w[::-1])]
                skin([c,a,b],worn,False,side+up)
            i += n+dice.uniform(20,90)
        # Pale rail below it, and its underside, which reaches out to the wall of the consoles.
        skin([run(-36,50),run(-41,51.6),run(-43,54)],bare,True,side+up)
        skin([run(-43,54),run(-43,78),run(-41,81)],bare,True,side)
        skin([run(-41,81),run(-34,83),run(6,83.6)],bare,True,side-up)
        # Lower deck out to the seal of the canopy.
        aft = [LANDING]+zs[3:]
        for line,coat,away in ((DECK,arch_,side+up),(GASKET,seal,side+up),(LIP,band,side+up),(FLANK,seal,-side)):
            skin([run(a,b,aft) for a,b in line],coat,line != FLANK,away)
        corner(s)
        # Front end, below the foot of the bow.
        skin([[Vector((s*(on_rail(front).x+a),on_rail(front).y+b,front)) for a in (-38,104)] for b in (2,60,140)],arch_,False,Vector((0,0,1)))
        for i in range(16):
            z = 470-i*66
            p = on_rail(z)
            c = Vector((s*(p.x-38),p.y+28,z))
            # Lightening hole with a pressed rim.
            with seated(c,(0,0,1),(s,0,0)):
                lathe(0,0,[(10.4,3),(10.6,-.6),(12,-1.6),(13.6,-.8),(14.2,.4)],band,28)
                disc(0,0,-.5,10.7,shroud,.3)
            for d in (-26,26):
                button(Vector((s*(p.x-38),p.y+9,z+d)),2.8,1.3,steel,side,12)
                button(Vector((s*(p.x-38),p.y+43,z+d)),2.8,1.3,steel,side,12)
            button(Vector((s*(p.x-43),p.y+66,z+20)),2.6,1.2,bare,side,12)
            q = Vector((s*(p.x+8),p.y-13,z+10))
            if i: # The bow lies where the first one would be.
                button(q,4.6,1.2,steel,up,16)
                box(q.x,q.y-1.3,q.z,6,.3,.9,shroud,angle=0)


def nose():
    """Foot of the windscreen and what lies below it on both sides of the glareshield."""
    for s in (-1,1):
        foot = [(s*x,y,z) for x,y,z in [(0,142,1016),(150,146,990),(250,168,920),(330,220,820),(372,290,712),(392,336,626),(396,345,590)]]
        tube([Vector(p) for p in foot],11,arch_,14)
        tube([Vector((x-s*8,y+9,z-4)) for x,y,z in foot],4,strap,10)
        rows = []
        for a,b,c in ((0,0,0),(1,45,25),(1,520,25)):
            rows.append([Vector((s*max(abs(x),480 if z < 900 else 0) if a else x,y+b,z+c)) for x,y,z in foot])
        skin(rows,wall,False,None)
        # Ribs and cables in the corner.
        for i,(x,y,z) in enumerate([(384,322,650),(368,300,700),(350,268,752)]):
            solid([[(s*(x+u),y+v,z+w) for u,v in [(-3,6),(40,10),(60,90),(6,60)]] for w in (-3,3)],arch_)
        for k,(r,off) in enumerate(((5.4,0),(3.6,13),(4.4,24))):
            path = [Vector((s*x,y+off,z)) for x,y,z in [(404,392,560),(400,372,610),(388,350,660),(372,322,720),(350,284,790),(318,240,860)]]
            tube(smooth(path,5),r,(sleeve,seal,strap)[k],12)
        for x,y,z in ((396,366,630),(376,330,710)):
            box(s*x,y+12,z-7,18,40,5,steel,2,angle=-s*.4,bevel=.8)
            phillips(s*x,y+14,z-7,2.6)


def button_of_flares():
    """Red mushroom on the left sill that throws out flares and chaff."""
    p = Vector((-332,372,520))
    with seated(p,(1,0,.12),p*.5+Vector((0,20,p.z*.5))):
        solid([[(x,y,z) for x,y in [(-24,-15),(18,-15),(18,15),(-24,15)]] for z in (20,26)],band)
        rod((0,0,2),(0,0,20),10,tin,24)
        lathe(0,0,[(.05,-13),(12,-13),(16.4,-12),(18.4,-9),(18.8,-3),(17.6,0),(12,2)],red,44)
        label(0,0,-13,'DISP',9,white)
    solid([[(x,y,z) for x,y in [(-372,374),(-340,376),(-340,384),(-372,386)]] for z in (524,556)],band)


def hoop():
    """Frame of the canopy between the two seats."""
    pts = [(560,560)]
    for i in range(49):
        a = pi*i/48
        c, d = cos(a), sin(a)
        pts.append(((abs(c)**.86*(1 if c > 0 else -1))*540,400-(400+290)*d**.9))
    pts.append((-560,560))
    rows = [[Vector((x*k,(y-80)*k+80,AFT+h)) for x,y in pts] for h,k in ((30,1.0),(28,.95),(22,.94),(-18,.94),(-22,.95),(-22,1.0))]
    skin(rows,band)
    for i in range(3,48,3):
        x, y = pts[i]
        dome(Vector((x*.94,(y-80)*.94+80,AFT+2)),-Vector((x,y-80,0)),4,steel,.5,10)


rings()
fasteners()
handles()
mirrors()
fittings()
sills()
nose()
button_of_flares()
hoop()

build('Hornet canopy', 'models/interior/hornet_canopy.glb', 'Hornet_canopy', station='seat', lit=True)

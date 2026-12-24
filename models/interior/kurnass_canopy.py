"""F-4E canopy bow with its three mirrors, windscreen frame, gunsight, standby compass, sills and
the two handles of the canopy.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: its edges
are smooth laws of level tangents (right, down), and only then get their distance.
"""
from math import cos, sin, tau, atan2, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import bulb, casting, collar, lathe, phillips, ringed, solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'4a4845'),(rim,'55534e'),(panel,'37383a'),(hood,'323335'),(boot,'232324'),(black,'29292b'),(yellow,'b98c2c'),(alloy,'b4b3ad')]:
    recolor(coat,rgb)
nickel = paint('Nickel', '8f8d86', .10, .6, .36)
bow_ = paint('Anodized sill', '55514b', .08, .12, .40)
band = paint('Bow enamel', '44413c', .08, .08, .44)
sheet = paint('Phosphate', '56544f', .10, .1, .44)
worn = paint('Machined edges', '9a968c', .10, .4, .45)
block = paint('Worn enamel', '56544f', .10, .25, .5)
shroud = paint('Shroud', '08090a', .02, .0, .95)
ragged = paint('Canvas seal', '201f1e', .05, .0, .95)
wrap = paint('Orange band', '643a2d', .08, .0, .85)
tag = paint('Yellow tags', '8a662f', .08, .0, .6)
pale = paint('Cockpit enamel', '8d959e', .11, .05, .5)
pad = paint('Padding', '3a3a3b', .05, .0, .66)
piping = paint('Canvas piping', '6d655a', .08, .0, .85)
sleeve = paint('Rubber', '212223', .05, .0, .82)
cord = paint('Olive drab', '2c4336', .06, .0, .85)
strip_ = paint('Window seal', '7e969b', .08, .0, .55)
brass = paint('Brass', '94794a', .1, .6, .4)
silver = paint('Mirror', '20282c', .1, .0, .2)
wire = paint('Trim', 'c9c6bb', .08, .0, .7)
paper = paint('Engraving', 'b7b5aa', .1, .0, .6)
milky = paint('White keys', 'b4b6ac', .12, .0, .4)
guard = paint('Guards', '84291f', .16, .05, .42)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
edge_ = paint('Glass edge', '9aa29d', .25, .0, .3)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'd2402c'
dice = Random(4)

# Edges of the bow from the outside in: law, degrees at the foot, distance at eye level, sill
# (right, down) and the pull of the bend at both ends. Its inner face is a hoop, so the outer
# edge is the nearest one.
HUB, RAKE, AFT, STEPS, TURN = .55, .28, -460, 120, 18
EDGES = {
    'out': ((.8546,.0676,-.0285,.0423,0),88,396,(390,257),(30,110)),
    'rim': ((.8449,-.0459,.2150,-.0848,0),84,400,(383,262),(60,110)),
    'fold': ((.7692,-.0030,.0515,-.0055,0),80,440,(365,330),(140,110)),
    'lip': ((.7317,.0101,.0102,.0082,0),88,460,(363,346),(120,110)),
}


def edge(name):
    """An edge from the crown to its foot, through the bend and along the sill."""
    law, foot, near, rail, pull = EDGES[name]
    out = Bow(HUB,near,RAKE,AFT,STEPS,TURN).edge((law,foot),rail,pull)
    return out


BENT = STEPS+TURN+1
rows_ = {name: edge(name) for name in EDGES}


def between(a, b, k, out=0):
    """Line at a share of the way between two edges, `out` mm away from the middle of the
    cockpit: one number, or one for each point."""
    line_ = []
    for i,(p,q) in enumerate(zip(rows_[a],rows_[b])):
        m = p.lerp(q,k)
        away = Vector((max(m.x,1),m.y-HUB*max(m.z,0),0)).normalized()
        line_.append(m+away*(out[i] if isinstance(out,list) else out))
    return line_


def degree(d):
    """Row of the edges at an angle from the crown."""
    return round(STEPS*d/84)


def chip(a, b, way, long, wide, color=worn):
    """Flake of lost paint: an uneven patch from `a` along `way`, wide towards `b`."""
    across = (b-a).normalized()
    n = 6
    pts = [a+way*long*cos(i*tau/n)*dice.uniform(.6,1)+across*wide*sin(i*tau/n)*dice.uniform(.5,1) for i in range(n)]
    start = len(verts)
    verts.extend(tuple(p-p.normalized()*.5) for p in pts)
    tile(list(range(start,start+n)),color,False)


def stud(p, out, r=6.4, long=17, color=None, nut=None):
    """Threaded end of a bolt in its nut and washer."""
    out = out.normalized()
    color, nut = sheet if color is None else color, sheet if nut is None else nut
    rod(p-out*2,p+out*1.6,r*1.42,nut,20)
    rod(p+out*1.6,p+out*r*1.15,r,nut,6,r*.97)
    rod(p+out*r*1.15,p+out*(long-1.4),r*.5,color,12)
    for i in range(4):
        q = p+out*(r*1.2+(long-r*1.3-2)*(i+.5)/4)
        rod(q-out*.35,q+out*.35,r*.56,color,12)
    rod(p+out*(long-1.4),p+out*long,r*.5,color,12,r*.34)


def written(text, size, color, place_, spacing=None):
    """Words laid on a surface: `place_` turns their flat (u, v) into a point."""
    first = len(verts)
    label(0,0,0,text,size,color)
    for i in range(first,len(verts)):
        u,v,_ = verts[i]
        verts[i] = tuple(place_(u,v))


def hose(points, r, color, n=5, sides=10):
    path = smooth([Vector(p) for p in points],n)
    tube(path,r,color,sides)
    return path


def ties(path, r, color, gap, first=6, wide=.9):
    """Cord wound around a bundle."""
    for p,way in spaced(path,gap,first):
        rod(p-way*wide,p+way*wide,r,color,14)


# --- The bow ---------------------------------------------------------------------------------------------
for s in (-1,1):
    side = lambda pts: flip(s,pts)
    inward = lambda p, k=.45: Vector((-p.x,-(p.y-HUB*p.z),0)).normalized()*(1-k)-p.normalized()*k
    # Torn paint and sealant along the outside, against the sky.
    uneven = [.6*sin(i*.83+s)+.5*sin(i*2.1)+dice.uniform(-.4,.4) for i in range(len(rows_['out']))]
    wide = [min(1,7/max(1,(p-q).length)) for p,q in zip(rows_['out'],rows_['rim'])] # Share of 7 mm.
    seal = lambda mm, d: side([a+(q-p)*(k*mm/7) for a,p,q,k in zip(between('out','rim',0,d),rows_['out'],rows_['rim'],wide)])
    folds = [seal(-2,[u+1.6 for u in uneven]),seal(-1,[u*.6 for u in uneven]),seal(1.5,-1.4),seal(5,[-u*.3-1 for u in uneven]),side(between('out','rim',.6,-.6)),side(between('out','rim',1,0))]
    skin(folds,ragged)
    for p,way in spaced(folds[0][:BENT+2],3.1): # Frayed here and there, in tufts.
        thick = max(0,sin(p.x*.071+p.y*.043)+.5*sin(p.x*.23+s))
        out = Vector((p.x,p.y-HUB*max(p.z,0),0)).normalized()
        q = p+out*dice.uniform(.2,.6+1.5*thick)+way*dice.uniform(-6,6)
        verts.extend([tuple(p-way*1.8),tuple(p+way*1.8),tuple(q)])
        tile([len(verts)-3,len(verts)-2,len(verts)-1],ragged,False)
    for row in (folds[1],folds[2],folds[3]):
        for p,way in spaced(row[2:BENT],2.7):
            if dice.random() < .10+.34*max(0,sin(p.x*.052-p.y*.031+s)):
                i = dice.uniform(-1.6,1.6)
                out = Vector((p.x,p.y-HUB*max(p.z,0),0)).normalized()
                chip(p+out*i,p+out*(i+4),way,dice.uniform(1,5),dice.uniform(.15,.6),worn if dice.random() < .3 else block)
    # Its rolled rim, then the pan where the big bolts stand, up to the fold.
    skin([side(between('rim','fold',k,d)) for k,d in [(0,0),(.03,-1.2),(.06,.6),(.10,8),(.2,12.5),(.45,14),(.68,11.5),(.86,5),(.97,.6),(1,0)]],band)
    for p,way in spaced(side(between('rim','fold',.026,-1.7))[4:BENT],3.4):
        if dice.random() < .42:
            chip(p,p+way.cross(p.normalized()),way,dice.uniform(1,4),dice.uniform(.15,.55),block)
    skin([side(between('fold','lip',k,d)) for k,d in [(0,0),(.12,-.6),(.5,-.2),(.94,-.2),(1.02,1.4),(1.05,6)]],bow_)
    for k in (.015,.21):
        line_ = side(between('fold','lip',k,-1))[4:degree(77)]
        for p,way in spaced(line_,2.6):
            if dice.random() < .5+.45*sin(p.y*.045+p.x*.03+k*30):
                q = p+way.cross(p.normalized())*dice.uniform(-.8,.8)
                chip(q,q+way.cross(p.normalized()),way,dice.uniform(1,3.6),dice.uniform(.14,.5),worn if dice.random() < .7 else block)
    # Seal of the side window, inside the lip.
    skin([side(between('fold','lip',k,d)) for k,d in [(1.05,5),(1.2,7),(1.55,8.5),(1.6,14)]],shroud)
    skin([side(between('fold','lip',k,d)) for k,d in [(1.18,5.6),(1.5,7.4)]],sleeve)
    pan = side(between('rim','fold',.44,13.6))
    for i,d in enumerate([11.4,16.6,21.8,27,32.2,37.4,42.6,47.8,53,58.2,63.4,68.6,73.8]):
        p = pan[degree(d)]
        bright = d > 68
        stud(p,inward(p),6.2,18,nickel if bright else None,block if bright else None)
        if d > 60: # Dust worn off around them.
            for _ in range(2):
                q = p.lerp(pan[degree(d)+3],dice.uniform(.3,1))
                chip(q,q+Vector((0,1,.2)),(pan[degree(d)+3]-p).normalized(),dice.uniform(1.5,4),.8,block)
    # Small bolts that hold the frame of the side window.
    ring_ = side(between('fold','lip',1.12,4))
    for i in range(12):
        d = 38+i*4.3
        p = ring_[min(STEPS,degree(d))]
        stud(p,inward(p,.3),3.6,13,nickel if dice.random() < .4 else None)
    # Flat rivets of the strip at its foot, under a seam.
    foot = [side(between('fold','lip',k,-2.6)) for k in (.06,.98)]
    i0, i1 = degree(79),BENT+6
    skin([r[i0:i1] for r in foot],sheet,True)
    skin([[foot[0][i0],foot[1][i0]],[side(between('fold','lip',k,0))[i0-1] for k in (.06,.98)]],worn,False)
    middle = side(between('fold','lip',.55,-2.6))
    for p,way in spaced(middle[degree(81.5):BENT+3],24):
        n_ = inward(p)
        button(p,6.2,1.5,sheet,n_,22)
        for a in (0,1.6,3.3):
            q = p+n_*1.7
            chip(q,q+n_.orthogonal(),n_.cross(way).normalized(),2.4,.35,block)
    # Fairing over the foot: a smooth sheet with two folds and a notch at its top.
    n = 34
    end = BENT+3
    def run(k, d, begin):
        line_ = side(between('rim','fold',1-k,d))
        i0 = begin*STEPS/84
        out = []
        for j in range(n+1):
            i = i0+(end-1-i0)*j/n
            q = int(i)
            out.append(line_[q].lerp(line_[min(q+1,len(line_)-1)],i-q))
        return out
    cover = [(-.02,-4,78.2),(.0,-7.4,77.6),(.10,-9,77.2),(.34,-9.6,77.0),(.46,-8,76.9),(.66,-7,76.6),(.68,-7,77.4),(.70,-7,81.6),(.84,-6.4,81.8),(.98,-5.4,82.6),(1.06,-4.6,84.6),(1.10,-2,85.6)]
    lines = [run(k,d,b) for k,d,b in cover]
    skin(lines,sheet)
    # Thickness of its edge, rubbed bright.
    top = [r[0] for r in lines]
    skin([top,[p+p.normalized()*5 for p in top]],block,False)
    tube([p-p.normalized()*.3 for p in top],.8,worn,6)
    tube(lines[-1][:n-2],.8,worn,6)
    for r in (lines[1],lines[4]):
        for p,way in spaced(r[1:],13,4):
            if dice.random() < .5:
                chip(p,p+way.orthogonal(),way,dice.uniform(1.5,7),dice.uniform(.2,.5),block)
    for _ in range(26):
        r, j = dice.choice(lines[2:10]), dice.randint(2,n-3)
        chip(r[j],r[j]+Vector((0,1,0)),(r[j+1]-r[j]).normalized(),dice.uniform(.5,1.6),dice.uniform(.2,.6),block)
    # Lower edge of the frame along the sill, and the fixed black sill under it.
    skirt = side(rows_['lip'])[BENT-8:]
    skin([skirt,[p+Vector((s*2,7,0)) for p in skirt]],shroud,False)
    base = [Vector((s*x,y,z)) for x,y,z in [(341,300,446),(352,304,410),(357,304,340),(357,304,150),(357,304,-150),(357,304,AFT)]]
    low = [Vector((p.x,376,p.z)) for p in base]
    skin([base,low],bow_,False)
    skin([low,[p+Vector((s*24,2,0)) for p in low]],bow_,False,Vector((0,1,0)))
    tube(low,.7,worn,6)
    for z,y in [(428,330),(398,358),(368,330),(330,358),(290,330),(200,358),(110,330),(0,358),(-120,330),(-260,358)]:
        x = 357 if z < 340 else 341+(446-z)*.16 if z < 446 else 341
        p = Vector((s*(min(357,x)-.6),y,z))
        button(p,6.6,2,sheet,Vector((-s,0,-.05)),22)
        u = Vector((0,cos(z),sin(z)))
        q = p+Vector((-s*2.3,0,0))
        solid([[tuple(q+u*a+Vector((0,-u.z,u.y))*b+Vector((s*d,0,0))) for a,b in ((-5,-.7),(5,-.7),(5,.7),(-5,.7))] for d in (0,.6)],shroud)
    # Plates of the sill, one over the other, in half worn paint.
    for z0,z1,y0,y1 in [(440,402,312,372),(396,352,308,374)]:
        f = lambda y,z: Vector((s*(min(357,341+(446-z)*.16)-1.4),y,z))
        skin([[f(y0,z0),f(y0+4,z1)],[f(y1,z0),f(y1,z1)]],sheet,False)
        tube([f(y0,z0),f(y0+4,z1),f(y1,z1),f(y1,z0),f(y0,z0)],.45,block,5)

    # --- Sill of the windscreen ---
    way_ = lambda pts: [Vector((s*x,y,z)) for x,y,z in pts]
    outer = way_([(365,262,436),(367,274,470),(365,285,510),(358,300,580),(347,316,664),(336,326,740)])
    glass_low = way_([(351,284,430),(354,291,470),(352,299,510),(344,312,580),(332,326,660),(321,336,740)])
    groove = way_([(347,297,430),(348,304,470),(345,312,510),(337,325,580),(325,338,660),(315,347,740)])
    top_in = way_([(342,291,430),(338,298,470),(332,306,510),(323,317,570),(312,330,640),(302,340,720)])
    low_in = way_([(339,335,430),(338,346,470),(336,356,510),(328,370,570),(318,386,640),(308,396,720)])
    skin([outer,glass_low],strip_)
    skin([[p+Vector((s*3,-3,0)) for p in outer],outer],band)
    tube([p+Vector((0,-1.5,0)) for p in outer],1.6,sleeve,8)
    for p,way in spaced(glass_low,6):
        if dice.random() < .5:
            chip(p+Vector((s*1,-1.6,0)),p,way,dice.uniform(1,3.4),dice.uniform(.6,2),ragged)
    skin([glass_low,groove],shroud)
    ridge = [p.lerp(q,.5)+Vector((0,-3,0)) for p,q in zip(groove,top_in)]
    skin([groove,ridge,top_in,[p.lerp(q,.14)+Vector((-s*1.4,0,0)) for p,q in zip(top_in,low_in)]],bow_)
    face_row = [[p.lerp(q,k)+Vector((-s*d,0,0)) for p,q in zip(top_in,low_in)] for k,d in ((.14,1.4),(.5,2),(.9,1.4),(1,0))]
    skin(face_row,bow_)
    skin([low_in,[p+Vector((s*20,2,0)) for p in low_in]],shroud,False,Vector((0,1,0)))
    tube([p.lerp(q,.06)+Vector((-s*1.2,0,0)) for p,q in zip(top_in,low_in)],.5,block,5)
    for k in (.18,.42,.66,.88):
        i = int(k*5)
        p = face_row[1][i].lerp(face_row[1][i+1],k*5-i)
        dome(p,Vector((-s,-.1,-.2)),3.4,sheet,.4,14)
    for i in (1,3): # Seams of the cover.
        tube([r[i]+Vector((-s*.3,0,0)) for r in face_row],.5,block,5)
    # Ear at the corner, padded and piped.
    ear = way_([(318,236,398),(334,242,392),(346,258,382),(355,277,370),(361,292,358),(360,300,357),(352,302,368),(330,303,398),(316,299,420),(313,296,428),(312,284,430),(311,274,429),(316,268,422),(318,262,414),(317,248,404)])
    middle = sum(ear,Vector())/len(ear)
    n_ = sum(((p-middle).cross(q-middle) for p,q in zip(ear,ear[1:]+ear[:1])),Vector()).normalized()
    n_ = n_ if n_.dot(middle) < 0 else -n_
    whole = ear+ear[:1]
    def pillow(k, h):
        return [middle.lerp(p,k)+n_*h for p in whole]
    skin([pillow(1,-13),pillow(1.02,-8),pillow(1.02,-1),pillow(.97,1.6),pillow(.86,3.4),pillow(.6,4.6),pillow(.25,5),pillow(.02,5)],pad,True,n_)
    for h in (.6,-9):
        arc_ = [p+n_*h for p in ear[:7]]
        tube(smooth(arc_,4),1.5,pad,8)
        for p,way in spaced(smooth(arc_,4),4.5):
            if dice.random() < .7:
                chip(p+n_*1.4,p+n_*1.4+way.cross(n_),way,dice.uniform(1,3),.8,piping)
    # Back of it, towards the window.
    skin([pillow(1,-13),pillow(.02,-13)],pad,True,-n_)


# --- Placard of the checks, on the left strip ---------------------------------------------------------------
def on_strip(k, i, d=-2.2):
    """Point of the left strip: share across and place along."""
    a, b = (between('fold','lip',k,d)[int(i)+j] for j in (0,1))
    p = a.lerp(b,i-int(i))
    return Vector((-p.x,p.y,p.z))


cells = {k: flip(-1,between('fold','lip',k,-1.9)) for k in (.24,.32,.54,.58,.62,.66,.95,1.0)}
i0, i1 = degree(38),degree(78)
skin([cells[.24][i0:i1],cells[1.0][i0:i1]],shroud,False)
marks = [('TAKEOFF',38.5,42,True),('HARNESS        LOCKED',42.6,49,False),('FLT CONTROLS   CHECK',49.4,55.6,False),('LAND',56,59.4,True),('HOOK      AS REQ',59.8,65.4,False),('GEAR      DOWN',65.8,71.2,False),('FLAPS     DOWN',71.5,77.2,False)]
for text,a,b,title in marks:
    a, b = degree(a),degree(b)
    for k0,k1,word in ((.32,.62,text),(.66,.95,{'TAKEOFF':'CHECK','LAND':'CHECK','HARNESS        LOCKED':'TRIM         SET','FLT CONTROLS   CHECK':'FLAPS       1/2','HOOK      AS REQ':'ANTI SKID    ON','GEAR      DOWN':'BRAKES    CHECK','FLAPS     DOWN':'HARNESS  LOCKED'}[text])):
        if not title:
            skin([[p-p.normalized()*.4 for p in cells[k][a:b+1]] for k in (k0,k1)],paper,False)
        p, q = cells[k0][(a+b)//2],cells[k1][(a+b)//2]
        m = p.lerp(q,.5)
        way = (cells[k0][b]-cells[k0][a]).normalized()
        across = (q-p).normalized()
        written(word,3.4 if not title else 4.4,shroud if not title else paper,lambda u,v: m-m.normalized()*.9+way*u-across*v)

# --- Mirrors ----------------------------------------------------------------------------------------------
def glazing(title, outline, near, thick=2.4):
    """Mirror drawn by its outline: a thin dark frame and a pane that Godot fills."""
    ring_, middle, n_ = flat([Vector((x,y,1))*near for x,y,*_ in rounded([(*p,0) for p in outline])])
    whole = ring_+ring_[:1]
    grown = lambda d, h: [p+(p-middle).normalized()*d+n_*h for p in whole]
    skin([grown(-.6,1.4),grown(.8,2.6),grown(2.4,2.4),grown(3.4,.6),grown(3.2,-7),grown(-2,-11)],band,True,None)
    tube([p for p in grown(2.2,2.3)],.7,block,6)
    back = grown(-2,-11)[:-1]
    start = len(verts)
    verts.extend(tuple(p) for p in back)
    tile(list(range(start,len(verts))),bow_,False,-n_)
    looking_glass(title,ring_,middle,n_,silver)
    return middle, n_


CROWN = [(-0.006,-0.298),(0.145,-0.286),(0.182,-0.271),(0.200,-0.250),(0.207,-0.219),(0.203,-0.187),(0.188,-0.166),(0.165,-0.154),(-0.063,-0.151)]
half = [(x,y) for x,y in CROWN if x > .02]
glazing('CROWN',[(-x,y) for x,y in half[::-1]]+[(0,CROWN[0][1])]+half+[(0,CROWN[-1][1])],378)
SIDE = [(0.361,-0.116),(0.366,-0.144),(0.386,-0.166),(0.419,-0.179),(0.464,-0.182),(0.516,-0.168),(0.578,-0.139),(0.692,-0.067),(0.776,0.013),(0.814,0.065),(0.822,0.089),(0.814,0.125),(0.783,0.156),(0.749,0.174),(0.719,0.173),(0.685,0.150),(0.598,0.096),(0.500,0.030),(0.442,-0.021),(0.396,-0.067),(0.367,-0.095)]
glazing('RIGHT',SIDE,362)
glazing('LEFT',[(-x,y) for x,y in SIDE],362)
# Arms that hold them on the bow.
for s in (-1,1):
    for d in (44,58):
        p = flip(s,between('rim','fold',.5,12))[degree(d)]
        q = p*.93
        rod(p,q,7,bow_,16)
for x in (-60,60):
    rod((x,-78,428),(x,-72,386),6,bow_,16)

# --- Windscreen --------------------------------------------------------------------------------------------
# Plate that closes the crown between the bow and the flat glass.
def arch(k, d, a0=-27, a1=27, n=28):
    line_ = between('fold','lip',k,d)
    out = []
    for j in range(n+1):
        a = a0+(a1-a0)*j/n
        i = abs(a)*STEPS/84
        p = line_[int(i)].lerp(line_[int(i)+1],i-int(i))
        out.append(Vector((p.x if a > 0 else -p.x,p.y,p.z)))
    return out


over = arch(1.02,4)
under = [Vector((p.x*.80,-58+(p.x/210)**2*20,472)) for p in over]
skin([over,[p.lerp(q,.5) for p,q in zip(over,under)],under],bow_)
skin([under,[Vector((p.x,p.y-2,p.z+60)) for p in under]],shroud,True,Vector((0,1,0)))
for s in (-1,1): # The larger bolts under the crown.
    for x,y in ([(0.212,-0.143),(0.255,-0.124),(0.318,-0.097)] if s > 0 else [(-0.288,-0.118),(-0.245,-0.138)]):
        p = Vector((x,y,1))*444
        stud(p,Vector((-s*.25,.9,-.55)),5.6,17)
    # Gusset that carries them.
    pts = [Vector((s*x,y,1))*452 for x,y in [(0.177,-0.149),(0.257,-0.145),(0.336,-0.118),(0.352,-0.090),(0.363,-0.060),(0.351,-0.048),(0.294,-0.079),(0.205,-0.118)]]
    start = len(verts)
    verts.extend(tuple(p) for p in pts)
    tile(list(range(start,len(verts))),bow_,False)
    tube(pts+pts[:1],1,block,6)

# Frame of the flat glass: it leans forward from the crown to the glareshield.
def pane_at(x, y, d=0):
    z = 520+(y+.09)*1500
    return Vector((x*z,y*z,z))+Vector((x,y,1)).normalized()*d


OPEN = [(-.093,.160),(-.108,.135),(-.123,.090),(-.137,.030),(-.146,-.030),(-.147,-.066),(-.140,-.084),(-.118,-.094),(-.06,-.099)]
WIDE = [(-.150,.176),(-.150,.140),(-.158,.090),(-.168,.030),(-.178,-.030),(-.182,-.080),(-.172,-.108),(-.140,-.122),(-.06,-.128)]
mirrored = lambda pts: pts+[(-x,y) for x,y in pts[::-1]]
inner = smooth([Vector((x,y,0)) for x,y in mirrored(OPEN)],4)
wide = smooth([Vector((x,y,0)) for x,y in mirrored(WIDE)],4)
rows = [[pane_at(p.x*(1-k)+q.x*k,p.y*(1-k)+q.y*k,d) for p,q in zip(inner,wide)] for k,d in ((0,40),(0,6),(.12,-2),(.5,-6),(.86,-2),(1,4),(1.05,60))]
skin(rows,band)
skin([[pane_at(p.x*(1-k)+q.x*k,p.y*(1-k)+q.y*k,d) for p,q in zip(inner,wide)] for k,d in ((.02,2),(.10,-1.8))],sleeve)
tube([pane_at(p.x*.72+q.x*.28,p.y*.72+q.y*.28,-7) for p,q in zip(inner[2:34],wide[2:34])],7,sleeve,12)
# Its foot on the glareshield, and the deck forward of the hood.
skin([[Vector((x*z,.172*z if z > 700 else 112,z)) for x in (-.25,-.13,0,.13,.25)] for z in (575,640,700,900)],bow_,True,Vector((0,-1,0)))
skin([[pane_at(x,.160,6) for x in (-.10,0,.10)],[pane_at(x,.178,2) for x in (-.10,0,.10)]],band)
for x in (-.075,-.045,.05,.08):
    p = pane_at(x,.163,-6)
    box(p.x,p.y-3,p.z,14,6,8,band,1)

# --- Gunsight -----------------------------------------------------------------------------------------------------
glass_ = [(-0.170,-0.007),(-0.085,-0.053),(0.035,-0.053),(0.120,-0.005),(0.095,0.118),(0.030,0.138),(-0.099,0.138),(-0.153,0.118)]
even = [((a[0]-b[0])/2,(a[1]+b[1])/2) for a,b in zip(glass_,[glass_[i] for i in (3,2,1,0,7,6,5,4)])]
lens_at = lambda x, y, d=0: Vector((x,y,1))*(612+(y+.016)*430+d)
pane = [lens_at(x,y) for x,y in even]
start = len(verts)
verts.extend(tuple(p) for p in pane)
face_ids(range(len(verts)-1,start-1,-1),glass)
a, b, c = (Vector(verts[i]) for i in (len(verts)-1,len(verts)-2,len(verts)-3))
assert (b-a).cross(c-b).dot(a) < 0, 'The glass looks away from the pilot'
for i,j in ((0,1),(1,2),(2,3),(4,5),(5,6),(6,7)):
    p, q = pane[i], pane[j]
    n_ = Vector((0,-.36,-.93))
    solid([[tuple(e+o) for o in (Vector((0,-1.7,0)),Vector((0,1.7,0)),Vector((0,1.7,5)),Vector((0,-1.7,5)))] for e in (p,q)],edge_)
for s in (-1,1):
    # Its arms: a clamp at the top, a black casting down to the deck.
    p, q = Vector((s*.150,.028,1))*640, Vector((s*.128,.128,1))*676
    solid([[tuple(c+Vector((s*u,v,w))) for u,v,w in ((-3,-9,-6),(9,-9,-6),(9,-9,10),(-3,-9,10))] for c in (p,p.lerp(q,.35)+Vector((s*4,0,0)),q+Vector((s*3,0,0)),q+Vector((s*2,26,0)))],band)
    rod(p+Vector((s*8,-14,2)),p+Vector((s*8,12,2)),7.4,block,20)
    rod(p+Vector((s*8,-17,2)),p+Vector((s*8,-14,2)),5.4,worn,20)
    rod(p+Vector((s*8,20,-6)),p+Vector((s*8,46,-2)),6,bow_,16)
    chip(p+Vector((s*8,28,-13)),p+Vector((s*9,28,-13)),Vector((0,1,0)),9,3,worn)
    chip(p+Vector((s*2,40,-13)),p+Vector((s*3,40,-13)),Vector((s*.2,1,0)),7,2,worn)
    for v in (56,64,72):
        rod(p+Vector((s*8,v,-10)),p+Vector((s*8,v,2)),3.4,worn,14)
        rod(p+Vector((s*8,v,-10.6)),p+Vector((s*8,v,-10)),1.8,shroud,10)
    box(p.x+s*8,p.y+64,p.z+2,18,30,12,band,2)
    hose([p+Vector((s*20,60,10)),p+Vector((s*26,40,-4)),p+Vector((s*22,10,0)),p+Vector((s*30,-20,6))],2.6,sleeve)
def upright(p, path, color, n=48):
    """Turned part that stands up: (radius, height) pairs."""
    p = Vector(p)
    rings = [[p+Vector((r*cos(i*tau/n),-h,r*sin(i*tau/n))) for i in range(n)] for r,h in path]
    loft([[tuple(q) for q in r] for r in rings],color,True)
upright((2,111,648),[(82,-1),(82,.6),(80,1.6),(66,2.4),(64,4),(60,5.4),(49,6),(47,8),(43,8.6),(40,8.2),(38,6),(10,5.6),(.05,5.6)],bow_)
upright((2,111,648),[(38.4,6),(30,7),(16,8.2),(.05,8.8)],clear)
for a in (-1.2,-.7,-.25,.25,.7,1.2):
    x, z = 2+73*sin(a), 648-73*cos(a)
    box(x,109.4,z-3,9,2.6,6,band,.6,0)
box(2,104.4,603,16,3.4,3,shroud)

# --- Lamps and plates around the glass ------------------------------------------------------------------------------
def lamp_box(p, w, h, deep, right, forward, word, name, lens_=(26,12), at=(0,4)):
    """Black case on a sheet metal arm, with the white glass of a lamp and its word."""
    with seated(p,right,forward):
        casting(ringed(0,0,w,h,3,3),0,deep,bow_,1.4)
        casting(ringed(*at,lens_[0]+5,lens_[1]+5,1.4,2),-1.4,3,band,.8)
        index = paint('Lamp '+name,'cfd3cc',.10,.0,.35) if 'Lamp '+name not in {m.name for m in palette} else [m.name for m in palette].index('Lamp '+name)
        args = palette[index].node_tree.nodes['Principled BSDF'].inputs
        args['Emission Color'].default_value = (.95,.75,.35,1)
        casting(ringed(*at,*lens_,1,2),-2.2,3,index,.6)
        label(0,at[1]+(lens_[1]/2+7)*(1 if at[1] >= 0 else -1),0,word,5.6,paper)
        for u in (-w/2+4,w/2-4):
            phillips(u,at[1],0,1.6,sheet)


lamp_box((-10, -49, 440),41,37,14,(1,0,0),(0,0,1),'SHOOT','SHOOT',(25,10),(0,5))
for s in (-1,1):
    x, y, z = (274, 105, 398)
    lamp_box((s*x,y,z),32,50,12,(1,s*.32,-.1*s),(s*.4,.2,1),'SHOOT','SHOOT',(10,25),(3*s,-3))
    # Arm of the case to the bow.
    p, q = Vector((s*(x+18),y+16,z+6)), flip(s,between('fold','lip',1.05,4))[degree(72)]
    solid([[tuple(c+Vector((0,v,w))) for v,w in ((-6,0),(6,0),(6,2.4),(-6,2.4))] for c in (p,q)],bow_)
    p, q = Vector((s*(x+14),y-20,z+6)), flip(s,between('fold','lip',1.05,4))[degree(64)]
    solid([[tuple(c+Vector((0,v,w))) for v,w in ((-5,0),(5,0),(5,2.4),(-5,2.4))] for c in (p,q)],bow_)

# External tanks, upper left.
Z = 448
out = [(x*Z,y*Z) for x,y in [(-0.313,-0.141),(-0.105,-0.145),(-0.099,-0.118),(-0.122,-0.097),(-0.165,-0.079),(-0.193,-0.058),(-0.284,-0.042),(-0.312,-0.060)]]
casting(out,Z,7,bow_,1.2)
turned = -.24
for (x,y),word in zip([(-0.211,-0.112),(-0.170,-0.124),(-0.130,-0.129)],('LH','CTR','RH')):
    rod((x*Z,y*Z,Z-7),(x*Z,y*Z,Z),7.6,band,28)
    rod((x*Z,y*Z,Z-8.4),(x*Z,y*Z,Z-7),6.4,boot,28)
    label(x*Z-10,y*Z-5,Z,word,3.4,paper,turned)
x, y = (-0.173,-0.093)
label(x*Z,y*Z,Z,'EXT TANKS',7.6,paper,turned)
x, y = (-0.273,-0.079)
box(x*Z,y*Z,Z-12,34,17,14,band,1.6,turned,1.2)
# Ready and disengaged lights of the refuelling, and the note of the compass, upper right.
x, y = (0.066,-0.129)
casting(ringed(x*Z,y*Z,36,14,1.4,3),Z-8,14,band,1)
label(x*Z,y*Z,Z-8,'DISENGAGED',5,bulb('DISENGAGED',AMBER,.10,.9))
x, y = (0.137,-0.117)
box(x*Z,y*Z,Z-3,30,15,4,block,.6,.16,.6)
label(x*Z,y*Z,Z-3,'USE ONLY\nAS STANDBY\nCOMPASS',3.2,paper,.16)

# Standby compass in its bracket.
Z = 470
out = [(x*Z,y*Z) for x,y in [(0.087,-0.118),(0.171,-0.112),(0.294,-0.079),(0.307,-0.066),(0.294,-0.027),(0.272,0.035),(0.128,0.035),(0.116,-0.060),(0.095,-0.077)]]
casting(out,Z,9,bow_,1.4)
tube([Vector((x,y,Z-.4)) for x,y in out+out[:1]],.7,block,6)
x, y = (0.197,-0.033)
X, Y = x*Z, y*Z
collar(ringed(X,Y,57,59,5,4),ringed(X,Y,33,25,2,4),Z-14,Z+46,bow_,shroud,Z+26)
box(X,Y,Z+26,40,32,2,shroud)
lathe(X,Y,[(25.6,Z-14),(26,Z-15.4),(27.4,Z-15.6),(28,Z-14)],band,56)
collar(ringed(X,Y,40,32,3,3),ringed(X,Y,33,25,2,3),Z-17,Z-13,band)
for u in (-22,22):
    for v in (-23,23):
        phillips(X+u,Y+v,Z-14,2.9,sheet)
compass_card(X,Y,Z+6)
line(X,Y-12,X,Y+12,Z-13.6,paper,.7)
box(X,Y+18,Z-16,31,7,3,band,.8)
for u in (-11,11):
    phillips(X+u,Y+18,Z-16,2,worn)
box(X+1,Y-22,Z-17,20,8,4,band,1)
rod((X+2,Y-24,Z-19),(X+2,Y-24,Z-16),2.6,worn,14)
phillips((0.117,-0.083)[0]*Z,(0.117,-0.083)[1]*Z,Z,5,sheet)
# Brace on its right.
a, b, c = (Vector((u*Z,v*Z,Z-4)) for u,v in ((0.351,-0.079),(0.317,-0.016),(0.288,0.043)))
solid([[tuple(p+Vector((e*k,e*.4*k,d))) for e,d in ((-1,0),(1,0),(1,22),(-1,22))] for p,k in ((a,9),(b,11),(c,7))],bow_)

# "Pull up", on its tab, and the loose hoses beside it.
Z = 470
out = [(x*Z,y*Z) for x,y in [(-0.254,-0.013),(-0.224,-0.018),(-0.215,0.018),(-0.208,0.049),(-0.216,0.060),(-0.245,0.060),(-0.252,0.049)]]
casting(out,Z,4,sheet,.8)
x, y = (-0.233,0.030)
lathe(x*Z,y*Z,[(5.2,Z-1),(6.2,Z-3),(7,Z-2.4),(7.4,Z+.4)],worn,28)
dome(Vector((x*Z,y*Z,Z-1)),Vector((0,0,-1)),5,bulb('PULL UP',RED,.2,1),.6,20)
x, y = (-0.234,0.052)
label(x*Z,y*Z,Z,'PULL UP',4,paper)
for k,(r,c) in enumerate([(3.4,sleeve),(3,sleeve),(2.6,sleeve),(1.6,wrap)]):
    hose([(-109, -22, 466),(-116, -11, 462),(-122, -1, 460),(-123, 12, 462),(-118, 25, 468),(-116, 39, 474)] if k < 2 else [(-104, -20, 470),(-112, -7, 464),(-119, 4, 458),(-118, 17, 460),(-116, 33, 470)] if k == 2 else [(-118, 4, 456),(-115, 12, 457),(-117, 25, 460),(-116, 39, 466)],r,c)
for v in (376,381):
    x, y, z = (-122, 1, 460) if v == 376 else (-121, 3, 460)
    rod((x-6,y-1,z),(x+7,y+2,z),5.6,wire,16)
hose([(-170, -35, 440),(-156, -38, 444),(-141, -36, 450)],2,sleeve)
hose([(-268, 44, 420),(-274, 63, 418),(-272, 80, 412)],2,sleeve)
hose([(-44, -58, 446),(-34, -52, 440),(-27, -50, 446)],4,sleeve)
hose([(-76, -35, 452),(-53, -40, 444),(-34, -49, 440),(-27, -53, 446)],4.6,sleeve)
hose([(10, -40, 446),(23, -34, 442),(44, -37, 452)],3.4,sleeve)

# Approach lights on both sides of the sight.
high, on, low_ = paint('AoaHigh','3fd06a',.5), paint('AoaOnSpeed','f0a531',.5), paint('AoaLow','e8402f',.5)
for s in (-1,1):
    x, y, z = 114, 54, 560
    with seated((s*x,y,z),(1,0,s*.25),(-s*.25,0,1)):
        casting(ringed(s*8,0,25,46,2,3),0,18,band,1.4)
        casting(ringed(-s*14,0,18,40,2,3),4,20,bow_,1.4)
        for i,(mark,glow) in enumerate([('v',high),('o',on),('^',low_)]):
            cy = -14+i*14
            casting(ringed(s*8,cy,19,12.4,1.6,3),-1.4,3,shroud,.5)
            if mark == 'o':
                ring(s*8,cy,-1.8,4.4,1.5,glow)
            else:
                d = 3.6 if mark == 'v' else -3.6
                line(s*8-5.4,cy-d,s*8-1.2,cy+d,-1.8,glow,1.9)
                line(s*8+5.4,cy-d,s*8+1.2,cy+d,-1.8,glow,1.9)
        for i in range(5):
            box(-s*14,-13+i*6.4,3.4,12,2,2,band,.5)
        solid([[(s*21,v,d) for v,d in ((-26,-4),(23,-4),(27,10),(-22,10))],[(s*22.6,v,d) for v,d in ((-26,-4),(23,-4),(27,10),(-22,10))]],band)
    rod((s*(x-24),y+4,z+6),(s*(.165*640),y+10,640),4.4,bow_,14)

# --- Wiring down the right side of the bow --------------------------------------------------------------------------------
trunk = [(153, -24, 432),(174, -9, 424),(189, 8, 416),(207, 27, 412),(224, 53, 406),(239, 78, 402),(251, 105, 398),(270, 135, 394),(289, 158, 390),(301, 181, 390),(304, 204, 394),(303, 226, 402),(303, 253, 414),(305, 272, 424)]
path = hose(trunk,9.4,sleeve,6,16)
for i,(a,b,r) in enumerate([(26,44,11.5),(44,52,12.6)]):
    tube(path[a:b],r,sleeve,16)
ties(path[30:58],12.75,cord,11,4,.3)
ties(path[66:],9.7,cord,17,8,.3)
for a,b,r in ((8,14,11.4),(25,33,13.8)): # Wound with red tape.
    turns = path[a:b]
    for p,way in spaced(turns,3.4,0):
        t = way.orthogonal().normalized()
        rod(p-way*2.1,p+way*2.1,r+dice.uniform(-.5,.7),wrap,16,r+dice.uniform(-.7,.4))
for i,c in ((17,band),(54,band),(57,band)): # Clamps.
    way = (path[i+1]-path[i]).normalized()
    rod(path[i]-way*3,path[i]+way*3,13.4,c,20)
p = path[48]
way = (path[49]-path[48]).normalized()
rod(p-way*5,p+way*5,10.4,milky,20)
for off,r,c in [((14,-6,-2),3.2,sleeve),((-10,8,-4),2.6,sleeve),((18,2,0),1.6,tag)]:
    hose([Vector(q)+Vector(off)*(1+.35*sin(i*2.1)) for i,q in enumerate(trunk[1:9])],r,c)
hose([path[27]+Vector((-10,0,-6)),path[29]+Vector((-24,6,-8)),path[32]+Vector((-14,16,-10)),path[35]+Vector((4,8,-12)),path[38]+Vector((14,0,-8))],1.3,block)
end = [Vector(q) for q in trunk[-2:]]
for off,c in ((-7,tag),(0,sleeve),(7,tag)):
    hose([end[0]+Vector((off*.6,0,0)),end[1]+Vector((off,6,2)),end[1]+Vector((off*1.4,22,12))],2.4,c)
rod(end[1]+Vector((-9,-4,0)),end[1]+Vector((-6,10,6)),5,tag,14)
# A cable on the left side too, thinner.
left_ = hose([(-151, -35, 446),(-168, -25, 434),(-195, -1, 424),(-230, 29, 414),(-252, 56, 408),(-266, 84, 404)],2.6,sleeve)

# --- Handles ------------------------------------------------------------------------------------------------------------------------
def slab(outline, thick, right, forward, p, color):
    with seated(p,right,forward):
        casting(outline,0,thick,color,1.2)


def frame_of(p, q, look):
    """Axes of a strap from `p` to `q` that looks towards the pilot."""
    way = (q-p).normalized()
    n_ = -(look-way*look.dot(way)).normalized()
    return way, n_, way.cross(n_).normalized()


# Jettison, on the left: a striped strap with a broad head.
p, q = Vector((-358, 442, 470)), Vector((-298, 295, 506))
way, n_, across = frame_of(p,q,(p+q)/2)
if across.x < 0:
    across = -across
spot = lambda u, v, d=0: tuple(p+way*u+across*v+n_*d)
long = (q-p).length
width = [(0,13),(20,13.4),(long*.5,12),(long*.82,10),(long,12)]
for d0,d1,color in ((-3,3,yellow),):
    solid([[spot(u,-w,d0),spot(u,w,d0),spot(u,w*.94,d1),spot(u,-w*.94,d1)] for u,w in width],color)
for v in (-.86,-.62,.62,.86):
    solid([[spot(u,w*v-1,3),spot(u,w*v+1,3),spot(u,w*v+1,3.5),spot(u,w*v-1,3.5)] for u,w in width],boot)
solid([[spot(u,-5.4,3),spot(u,5.4,3),spot(u,5.4,3.6),spot(u,-5.4,3.6)] for u in (22,long-14)],boot)
written('PULL TO JETT',9,yellow,lambda u,v: spot(long*.5+u*1.35,v,4.0))
head = Vector((-277, 270, 512))
side_ = Vector((-259, 263, 520))-Vector((-297, 280, 500))
side_.normalize()
up_ = (Vector((0,-1,0))-side_*Vector((0,-1,0)).dot(side_)).normalized()
toward = side_.cross(up_)
toward = toward if toward.dot(head) < 0 else -toward
grip = lambda u, v, d: tuple(head+side_*u+up_*v+toward*d)
profile = [(-15,-8),(-13,5),(-7,12),(3,14),(12,10),(16,1),(14,-9),(5,-14),(-7,-14)]
solid([[grip(u,v*k,d*k) for v,d in profile] for u,k in ((-37,.72),(-34,.94),(-28,1),(28,1),(35,.95),(38,.74))],yellow)
for u in (-29,29): # Black lines along its edges and across its ends.
    solid([[grip(e,v*1.02,d*1.02) for v,d in profile] for e in (u-.8,u+.8)],boot)
for (v0,d0),(v1,d1),k in [((3,14),(12,10),.5),((14,-9),(5,-14),.2),((12,10),(16,1),.75),((-7,12),(3,14),.4)]:
    v, d = (v0+(v1-v0)*k)*1.015, (d0+(d1-d0)*k)*1.015
    a, b = Vector(grip(-29,v,d)), Vector(grip(29,v,d))
    rod(a,b,.9,boot,8)
for _ in range(14): # Rubbed at its corners.
    v, d = dice.choice(profile[3:7])
    p = Vector(grip(dice.uniform(-32,32),v*1.02,d*1.02))
    chip(p,p+up_,side_,dice.uniform(.8,3),dice.uniform(.3,.9),block)
rod(Vector(spot(8,0,3)),Vector(spot(8,0,7)),5,nickel,6)
rod(Vector(spot(8,0,-20)),Vector(spot(8,0,3)),7,nickel,20)

# Unlocking, on the right: a black arm under a bare cap.
p, q = Vector((358, 434, 456)), Vector((275, 317, 508))
way, n_, across = frame_of(p,q,(p+q)/2)
long = (q-p).length
solid([[spot(u,-w,-4),spot(u,w,-4),spot(u,w*.9,3),spot(u,-w*.9,3)] for u,w in [(0,11),(16,11.5),(long*.6,10),(long,13)]],bow_)
solid([[spot(u,-w*.62,3),spot(u,w*.62,3),spot(u,w*.6,3.4),spot(u,-w*.6,3.4)] for u,w in [(10,11.5),(long*.6,10),(long-8,11)]],shroud)
for v in (-1,1):
    solid([[spot(u,v*w-.7,3),spot(u,v*w+.7,3),spot(u,v*w+.7,3.6),spot(u,v*w-.7,3.6)] for u,w in [(4,9.4),(long*.6,8.2),(long,10.6)]],worn)
written('PULL TO UNLOCK',7.6,paper,lambda u,v: spot(long*.5-u*1.4,-v,4) if across.x > 0 else spot(long*.5+u*1.4,v,4))
rod(Vector(spot(8,0,-20)),Vector(spot(8,0,6)),6.4,nickel,20)
head = Vector((264, 296, 510))
side_ = (Vector((283, 314, 498))-Vector((246, 287, 524))).normalized()
up_ = (Vector((0,-1,0))-side_*Vector((0,-1,0)).dot(side_)).normalized()
toward = side_.cross(up_)
toward = toward if toward.dot(head) < 0 else -toward
cap_ = [(-13,-10),(-12,4),(-5,11),(5,12),(12,6),(14,-4),(8,-12),(-6,-13)]
solid([[grip(u,v*k+dv,d*k) for v,d in cap_] for u,k,dv in ((-32,.55,-3),(-28,.82,-1),(-12,1,1),(8,1,1),(24,.86,-2),(33,.6,-7),(36,.34,-9))],alloy,True)
solid([[grip(u,-13+v,d) for v,d in ((0,-12),(0,12),(-5,11),(-5,-11))] for u in (-30,34)],band)
# Louvred box under it.
with seated((295, 382, 560),(1,.32,-.2),(.45,.1,1)):
    casting(ringed(0,0,54,42,2,3),0,50,band,1.4)
    casting(ringed(2,1,32,28,1,3),-1,2,shroud,.4)
    for i in range(4):
        box(2,-9+i*6.4,-2,30,4.6,2,band,.6)
    for u in (-21,22):
        for v in (-15,15):
            phillips(u,v,0,2.4,sheet)
# Hydraulic pipes and a braided hose below the right sill.
hose([(336,414,590),(342,398,560),(342,378,536),(346,352,518)],4,sleeve)
hose([(304, 421, 580),(307, 439, 560),(314, 443, 540),(329, 430, 520)],6,sleeve)

build('Kurnass canopy','models/interior/kurnass_canopy.glb','Kurnass_canopy',station='seat',lit=True)

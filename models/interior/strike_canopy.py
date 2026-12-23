"""F-15E canopy: the bow with the three mirrors let into it and everything that hangs on it, the
walls below the windscreen, the canopy rails with their air outlets, and the frame behind.

Run from repo root in Blender. Coordinates are those of front_kit.py. The bow was measured in the
frame of the panel (see strike_front.py) and is tipped to the axes of the aircraft as a whole; the
walls and rails are drawn in those axes.
"""
from contextlib import contextmanager
from math import atan2, cos, sin, tau, radians, pi, hypot
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import bulb, lathe, solid

front_kit.PRINTED = True

for coat,rgb in [(boot,'232322'),(black,'302e2b'),(alloy,'b4b2ac'),(yellow,'d9921e'),(rim,'5c5a55'),(panel,'383836'),(frame,'727d85')]:
    recolor(coat,rgb)
cast = paint('Anodized sill', '34322e', .06, .25, .5)
bolt_ = paint('Canopy nuts', '4d4a45', .08, .3, .45)
wall = paint('Inner wall', '2e2c29', .08, .1, .65)
lip = paint('Pane edge', '45423c', .08, .0, .65)
seal = paint('Rubber', '191918', .04, .0, .85)
steel = paint('Nickel', 'b3b2ad', .1, .55, .35)
worn = paint('Machined edges', '9b9a95', .1, .5, .4)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pad = paint('Padding', '2f2d2a', .05, .0, .8)
bare = paint('Brushed steel', '8f8d86', .1, .85, .3)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
tin = paint('Unit frame', '4d4c49', .08, .15, .55)
grey = paint('Phosphate', '73787a', .1, .4, .45)
sleeve = paint('Braided sleeve', '625d5c', .08, .0, .9)
strand = paint('Dark strands', '232122', .08, .0, .9)
case = paint('Compass case', '3d3e40', .08, .15, .5)
wire = paint('Trim', '4d423e', .08, .0, .7)
putty = paint('Pink frame', 'a0736f', .08, .0, .8)
paper = paint('Channel card', 'e6e3da', .15, .0, .8)
engraved = paint('Engraving', 'b9b7ac', .10, .0, .6)
AMBER, GREEN = 'f0a020', '3fae5e'
TILT = radians(13.4)


def button(p, r, tall, color, out, n=20):
    """Smooth round head."""
    u = out.orthogonal().normalized()
    v = out.cross(u)
    solid([[p+out*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*r*k for i in range(n)] for h,k in
        [(0,1),(tall*.4,1)]+[(tall*(.4+.6*sin(a)),cos(a)) for a in [radians(q) for q in (18,38,58,78)]]],color,True)


def stud(p, out, r=6, tall=7, first=0):
    """Hexagon nut with the round end of its bolt."""
    out = out.normalized()
    rod(tuple(p),tuple(p+out*.8),r*1.45,boot,20)
    rod(tuple(p+out*.6),tuple(p+out*tall),r*1.12,bolt_,6,r)
    button(p+out*(tall-.4),r*.62,r*1.15,steel,out)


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


# --- The bow ------------------------------------------------------------------------------------------
# Its two edges in polar form about a hub, per millimetre of depth: even polynomials in the angle.
OUTER = [c/480 for c in (342.121,0,39.979,36.693,-36.476,13.608,-1.863)], .125
INNER = [c/490 for c in (264.61,0,25.833,66.964,-78.689,37.742,-6.758)], 60/490
LAST = radians(114)


def edge(law, t):
    """Slope to the right and down at an angle from the crown."""
    k, hub = law
    r = sum(c*abs(t)**p for p,c in enumerate(k))
    return Vector((r*sin(t),hub-r*cos(t)))


def spot(f, t):
    """Between the inner edge (0) and the outer one (1)."""
    return edge(INNER,t).lerp(edge(OUTER,t),f)


TURNS = [LAST*i/72 for i in range(73)]


def run(f, z):
    """One side of the bow from the crown to the foot, which goes on straight into the sill."""
    half = [spot(f,t) for t in TURNS]
    half[0].x = 0
    # Down on to the sill; the inner edge draws back to the side of it.
    p, foot = half[-1], (497/z-sin(TILT))/cos(TILT)
    side = max(p.x,.868+.07*f)
    for i in range(1,15):
        k = i/14
        half.append(Vector((p.x+(side-p.x)*k*k*(3-2*k),p.y+(foot-p.y)*k)))
    half = [p*z for p in half]
    return [Vector((-p.x,p.y,z)) for p in half[::-1]]+[Vector((p.x,p.y,z)) for p in half[1:]]


RIM = [(1,548),(1,466),(.985,463),(.945,462.6),(.932,464.6),(.93,470)]
WEB = [(.93,470),(.50,492)]
HOOP = [(.50,492),(.475,484),(.45,480),(.40,479),(.05,494),(.015,497.6),(0,502),(0,548)]
JOINT = radians(89)


def bow():
    skin([run(*p) for p in RIM],lip)
    skin([run(*p) for p in WEB],cast)
    skin([run(*p) for p in HOOP],cast)
    skin([run(1,548),run(0,548)],seal,False,Vector((0,0,1)))
    # The upper casting laps over the lower ones.
    turns = [JOINT*i/40 for i in range(-40,41)]
    def arch(f, z):
        out = []
        for t in turns:
            p = spot(f,abs(t))*z
            out.append(Vector((p.x*(1 if t > 0 else -1),p.y,z)))
        return out
    lap = [(f,z-3) for f,z in HOOP[1:-1]]
    rows = [arch(*p) for p in lap]
    skin(rows,cast)
    under = [arch(f,z+4) for f,z in lap]
    for end in (0,-1):
        skin([[r[end] for r in rows],[r[end] for r in under]],worn,False,Vector((0,1,0)))


def depth(x, y):
    """How far away the bow is where it is seen at (x, y) on the plane 480 mm away."""
    x, y = abs(x)/480, y/480
    t = min(LAST,atan2(x,INNER[1]-y))
    a, b = (edge(q,t)-Vector((0,q[1])) for q in (INNER,OUTER))
    f = (hypot(x,INNER[1]-y)-a.length)/(b.length-a.length)
    for (f1,z1),(f0,z0) in zip(WEB+HOOP[:-1],(WEB+HOOP[:-1])[1:]):
        if f0 <= f <= f1 and f1 > f0:
            return z0+(z1-z0)*(f-f0)/(f1-f0)
    return WEB[0][1]


def on_bow(x, y, z):
    """A place seen at (x, y) on the plane 480 mm away, moved to another depth."""
    return Vector((x*z/480,y*z/480,z))


TOWARD = Vector((0,0,-1))


def bolts():
    def set_(x, y, steep, r=6):
        inward = Vector((-x,28-y,0)).normalized()
        stud(on_bow(x,y,depth(x,y)+1),inward*sin(steep)-Vector((0,0,cos(steep))),r)
    outer_ = [(-430,37),(-439,67),(-444,91),(-450,121),(-455,151),(-455,182),(-457,207)]
    low = [(-441,221),(-453,238),(-436,246),(-445,262),(-430,273),(-431,290)]
    inner_ = [(-375,56),(-382,86),(-388,116),(-392,147),(-393,178),(-393,208),(-387,237)]
    for s in (-1,1):
        for x,y in outer_:
            if s > 0 and y in (37,91,207): # The clamps of the cable sit there.
                continue
            set_(-s*x,y,radians(62),5.6)
        for x,y in low:
            set_(-s*x,y,radians(56),5.2)
        for x,y in inner_:
            set_(-s*x,y,radians(50),4.6)
    for x,y in [(-307,-148),(-200,-218)]:
        set_(x,y,radians(50),5)


CROWN = [(-86,-230),(-85.5,-244),(-82,-253),(-72,-260),(-52,-266),(-20,-271.6),(16,-273),(52,-270.4),(84,-265),(99,-259.6),(107,-249),(109,-236),(108,-221),(102.6,-211.4),
    (92,-208.4),(72,-212.6),(43,-219),(14,-221.4),(-12,-220.6),(-38,-216.6),(-62,-210.6),(-73,-209),(-82,-213.6)]
SIDE = [(313,-143),(299,-140.6),(287,-133),(279.6,-122),(280,-111),(289,-102),(307,-87),(325,-69),(345,-48.6),(361,-25),(373.4,-3),(380,16),(388,33),(398,40),(409,39.6),(421,31),
    (430,19),(432.4,5),(425.6,-14),(414,-36),(400,-60),(383,-83),(364,-107),(344,-126),(328,-138)]


def mirror(title, outline, s, z):
    """Glass let into the bow behind a thin turned lip."""
    pts = [Vector((s*x*z/474,y*z/474,0)) for x,y in outline]
    ring_ = [Vector((p.x,p.y,0)) for p in rounded(pts,4)]
    middle = sum(ring_,Vector())/len(ring_)
    n = len(ring_)
    turn = sum((a-middle).cross(b-middle).z for a,b in zip(ring_,ring_[1:]+ring_[:1]))
    out = []
    for i,p in enumerate(ring_):
        d = (ring_[(i+1)%n]-ring_[i-1]).normalized()
        out.append(Vector((d.y,-d.x,0))*(1 if turn > 0 else -1))
    row = lambda grow, depth: [p+o*grow+Vector((0,0,depth)) for p,o in zip(ring_,out)]
    loops = [row(4.4,z+24),row(4,z+2),row(3.4,z-1),row(2.2,z-2.2),row(.8,z-2),row(0,z-.4),row(-.4,z+3)]
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        for i in range(n):
            k = (i+1)%n
            start = len(verts)
            verts.extend(tuple(p) for p in (a[i],a[k],b[k],b[i]))
            o = out[i]
            tile([start,start+1,start+2,start+3],(cast,cast,cast,worn,seal,seal)[j],True,[o,o+TOWARD*.6,o+TOWARD*2,TOWARD,TOWARD*2-o,TOWARD*.6-o][j])
    glass_ = row(-.3,z+2.4)
    looking_glass(title,glass_,sum(glass_,Vector())/n,TOWARD,silver)


def smooth(pts, n=5):
    """Curve through the points."""
    out = []
    for i in range(len(pts)-1):
        p0,p1,p2,p3 = (pts[max(0,min(len(pts)-1,k))] for k in (i-1,i,i+1,i+2))
        for t in (j/n for j in range(n)):
            out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return out+[pts[-1]]


def grips():
    """Bright worn handles, and the bosses that carry them."""
    for s in (-1,1):
        a, b = on_bow(s*410,76,450), on_bow(s*431,200,450)
        way = (b-a).normalized()
        path = [on_bow(s*430,72,486),on_bow(s*417,68,466),on_bow(s*411,71,453),a+way*4,a.lerp(b,.25),a.lerp(b,.5),a.lerp(b,.75),b-way*4,on_bow(s*432,206,453),on_bow(s*437,209,466),on_bow(s*450,206,486)]
        tube(smooth(path,4),5.6,bare,24)
        for points in ([(-461,104),(-458,82),(-452,64),(-440,60),(-416,63),(-416,69),(-440,67),(-448,72),(-452,86),(-455,104)],
                [(-452,72),(-418,80),(-418,85),(-453,77)],
                [(-472,172),(-466,168),(-438,160),(-438,165),(-464,174),(-467,182),(-466,198),(-436,193),(-436,200),(-466,204),(-468,218),(-473,218)]):
            solid([[tuple(on_bow(-s*x,y,depth(x,y)-10)) for x,y in points],[tuple(on_bow(-s*x,y,496)) for x,y in points]],cast)
        # Foot of the casting: a rib that sweeps from the outer edge down to the inner one.
        rib = smooth([Vector(p) for p in [(474,214),(474,232),(468,254),(455,276),(439,296),(427,318),(421,342),(418,366)]],4)
        rows = []
        for i,p in enumerate(rib):
            way = (rib[min(i+1,len(rib)-1)]-rib[max(i-1,0)]).normalized()
            side = Vector((way.y,-way.x))
            near = depth(p.x,min(p.y,300))-13*min(1,i/6)
            rows.append([tuple(on_bow(s*(p.x+side.x*w),p.y+side.y*w,z)) for w,z in ((-6.4,498),(-4.4,near+2.4),(-2.2,near),(2.2,near),(4.4,near+2.4),(6.4,498))])
        solid(rows,cast)


def light_box(x, y, name, word, rgb, wide, roll, z=440, big=True):
    """Shade with a square window, on a bracket that reaches down to the bow."""
    p = Vector((x*z/440,y*z/440,z))
    right = Vector((cos(roll),sin(roll),0))
    with seated(p,right,p):
        w, h = wide/2, (24 if big else 11.6)
        rows = []
        for d,k,drop in [(-1.4,.96,.6),(0,1,0),(12,1.0,0),(40,.90,4),(58,.84,6)]:
            hb = h*1.04
            rows.append([(-w*k,-h+drop+1.6,d),(-w*k+1.6,-h+drop,d),(w*k-1.6,-h+drop,d),(w*k,-h+drop+1.6,d),(w*k*.80,hb-drop*.4-1.6,d),(w*k*.80-1.6,hb-drop*.4,d),(-w*k*.80+1.6,hb-drop*.4,d),(-w*k*.80,hb-drop*.4-1.6,d)])
        solid(rows,tin)
        a = 13 if big else 15
        b = 11.6 if big else 6.6
        for u,v,p_,q in ((0,-b-1.4,2*a+5.6,2.8),(0,b+1.4,2*a+5.6,2.8),(-a-1.4,0,2.8,2*b),(a+1.4,0,2.8,2*b)):
            box(u,v+1.6,-3.6,p_,q,4,panel,bevel=.8)
        glow = bulb(name,rgb,.008,.6)
        box(0,1.6,-2,2*a,2*b,2,glow if big else shroud)
        label(0,1.6,-2.1,word,7.4 if big else 8,boot if big else glow)
        if big:
            for s in (-1,1):
                box(s*(a+7.4),1.6,-3.2,4,15,4,tin,1.6,bevel=.8)
            box(0,-b-4.4,-3.4,20,5,5,tin,1,bevel=.8)
            # The open top with its flange.
            for u,v,p_,q in ((0,-h-1,2*w,1.6),):
                box(u,v,2,p_,q,40,cast,.4)
            for s in (-1,1):
                box(s*(w-1),-h-4,2,1.8,7,40,cast,.4)
        else:
            for s in (-1,1):
                button(Vector((s*(w-5),6,-1)),2,1.6,steel,TOWARD,12)


def equipment():
    light_box(-227,-148,'SHOOT','SHOOT',AMBER,63,radians(-31))
    light_box(227,-148,'SHOOT','SHOOT',AMBER,63,radians(31))
    light_box(-142,-206,'READY','READY',GREEN,56,radians(-17),450,False)
    for s in (-1,1): # Brackets behind the lights.
        solid([[tuple(on_bow(s*x,y,z)) for x,y in [(196,-196),(214,-206),(250,-186),(276,-160),(262,-138),(214,-160)]] for z in (472,500)],tin)
    # Perforated cover over the leads of the light on the left.
    a, b = on_bow(-213,-196,462), on_bow(-186,-160,466)
    tube([a,a.lerp(b,.5),b],10,grey,20)
    for k in (.26,.5,.74):
        p = a.lerp(b,k)
        button(p-p.normalized()*9.4+Vector((2,-1.4,0)),2.4,1.4,shroud,-p.normalized(),12)
    # Lock post of the canopy.
    a, b = Vector((-108,-252,436)), Vector((-92.4,-187,437))
    way = (a-b).normalized()
    rod(tuple(b),tuple(a),14,tin,32)
    button(a,14,13,tin,way,32)
    lathe_ = [b-way*2,b]
    rod(tuple(lathe_[0]),tuple(lathe_[1]),13,shroud,32)
    # Magnetic compass on its bracket.
    solid([[tuple(on_bow(x,y,z)) for x,y in q] for z,q in ((446,[(106,-246),(134,-236),(130,-164),(120,-160),(103,-206)]),(496,[(100,-250),(190,-222),(190,-170),(120,-168),(100,-206)]))],cast)
    z = 438
    p = Vector((154.4,-184.6,z))
    with seated(p,Vector((cos(radians(2.4)),sin(radians(2.4)),0)),p*.35+Vector((0,0,z*.65))):
        # The face has a hole for the window, so it is drawn as a frame.
        def outline(w, r, n=6):
            return [(u*(w/2-r)+r*cos(k),v*(w/2-r)+r*sin(k)) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/n)*tau/4 for i in range(n+1)]]
        def window(w, h, r, n=6):
            return [(u*(w/2-r)+r*cos(k),v*(h/2-r)+r*sin(k)) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/n)*tau/4 for i in range(n+1)]]
        lay = lambda pts, d: [(*q,d) for q in pts]
        loft([lay(outline(69,6),44),lay(outline(69,6),7.8),lay(outline(68.2,5.6),6.5),lay(outline(66,5),6),lay(outline(48,5),6),lay(outline(48,5),44)][::-1],tin,False,False)
        loft([lay(outline(64,11),7),lay(outline(64,11),-6),lay(outline(62.4,10.4),-7.4),lay(outline(58,9),-8),lay(window(41,29,4),-8),lay(window(38,26,3),-6),lay(window(36,24,2),6),lay(window(36,24,2),22)][::-1],case,False,False)
        lathe(0,0,[(26,-7.6),(26.4,-9),(27.6,-9.4),(28.8,-9),(29.2,-7.6)],case,56)
        for a_ in (-1,1):
            for b_ in (-1,1):
                button(Vector((a_*22.4,b_*22.4,-8)),2.6,1.2,bolt_,TOWARD,14)
                box(a_*22.4,b_*22.4,-9.4,3.4,.7,.3,shroud,angle=.7)
                button(Vector((a_*15,b_*18.6,-8)),1.7,.9,steel,TOWARD,12)
        compass_card(0,0,24)
        box(0,0,3,.7,24,.5,white)
        box(0,0,32,40,30,2,shroud)


def wiring():
    """Braided cable along the right side with its clamps, and the thin leads on the crown."""
    def path(points, z0, z1):
        pts = [on_bow(x*480/466,y*480/466,z0+(z1-z0)*i/(len(points)-1)) for i,(x,y) in enumerate(points)]
        return pts
    top = [(100,-250),(121,-255),(157,-246),(194,-232),(217,-211),(245,-196),(263,-186),(279,-172),(298,-154),(325,-134),(351,-111),(380,-79),(404,-39),(421,-1)]
    foot = [(434,38),(449,94),(451,137),(456,186),(451,237),(441,290)]
    cable = smooth(path(top,453,456)+[on_bow(x*480/466,y*480/466,456) for x,y in foot])
    braid(cable,5.4)
    for i,(x,y,turn) in enumerate([(434,41,.32),(449,97,.13),(456,188,-.02),(450,237,-.2)]):
        p = on_bow(x*480/466,y*480/466,456)
        d = Vector((sin(turn),cos(turn),0))
        for k in (-5.4,5.4):
            rod(tuple(p+d*(k-1.4)),tuple(p+d*(k+1.4)),7.6,grey,20)
        rod(tuple(p-d*4.2),tuple(p+d*4.2),7.1,steel,20)
        q = p-Vector((d.y,-d.x,0))*20+Vector((0,0,3))
        with seated(q,Vector((d.y,-d.x,0)),Vector((0,0,1))):
            box(5,0,-1,25,16,3,steel,1.4,bevel=.6)
            rod((-1,0,-6.4),(-1,0,-1),6.4,bolt_,6)
            button(Vector((-1,0,-6)),4,2,steel,TOWARD,14)
    lead = lambda pts, z, r=2: tube(smooth([on_bow(x*480/455,y*480/455,z) for x,y in pts],4),r,wire,8)
    lead([(-174,-213),(-150,-236),(-120,-250),(-96,-243),(-82,-252),(-68,-257),(-46,-261)],450,2.2)
    lead([(-46,-262),(0,-266),(49,-263)],450,1.8)
    lead([(49,-262),(82,-253),(94,-248),(102,-245),(108,-237),(106,-216),(101,-195),(94,-160),(94,-150),(104,-146),(120,-151)],444,2.3)
    lead([(100,-248),(103,-255),(110,-262),(121,-264),(131,-258),(146,-241),(162,-232),(186,-225),(208,-211),(223,-202),(250,-195),(258,-188),(259,-181),(253,-175)],446,2.3)
    lead([(-254,-177),(-257,-184),(-253,-191),(-236,-197),(-224,-205),(-207,-214),(-195,-217),(-174,-213)],446,2.3)
    lead([(-164,-194),(-180,-191),(-184,-175),(-194,-166),(-202,-168)],458,1.8)
    for x,y,a_ in [(-59,-259.6,.3),(80,-254,.4),(-228,-203,-.6),(218,-207,.6)]:
        p = on_bow(x*480/455,y*480/455,448)
        d = Vector((cos(a_ if x > 0 else -abs(a_)),sin(a_ if x > 0 else -abs(a_)),0))
        rod(tuple(p-d*6),tuple(p+d*6),4.4,steel,16)
        rod(tuple(p-d*7.4),tuple(p-d*5.4),5.2,grey,16)


def braid(path, r):
    """Cable in a woven sleeve: light and dark strands that cross on the slant."""
    n = 22
    rows, fine = [], []
    for p,q in zip(path,path[1:]):
        steps = max(1,round((q-p).length/1.7))
        fine += [p.lerp(q,i/steps) for i in range(steps)]
    fine.append(path[-1])
    for i,p in enumerate(fine):
        d = (fine[min(i+1,len(fine)-1)]-fine[max(i-1,0)]).normalized()
        u = p.cross(d)
        u = (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rows.append([p+(u*cos(a)+v*sin(a))*r for a in [(k+.5*(i%2))*tau/n for k in range(n)]])
    first = len(verts)
    for row in rows:
        verts.extend(tuple(p) for p in row)
    for i,(row,p) in enumerate(zip(rows[:-1],fine)):
        a, b = first+i*n, first+(i+1)*n
        for k in range(n):
            # Two triangles for each step of the slant, so that the strands come out as lozenges.
            h = (k+1)%n
            low, high = (([a+k,a+h,b+k],[a+h,b+h,b+k]) if i%2 == 0 else ([a+k,b+h,b+k],[a+k,a+h,b+h]))
            for tri in (low,high):
                c = sum((Vector(verts[q]) for q in tri),Vector())/3
                tile(tri,sleeve if (tri is low) == (i%2 == 0) else strand,True,c-p)


with leaned(0,0,TILT):
    bow()
    bolts()
    mirror('CROWN',CROWN,1,457)
    mirror('RIGHT',SIDE,1,457)
    mirror('LEFT',SIDE,-1,457)
    grips()
    equipment()
    wiring()


# --- Below the windscreen: walls between the bow and the hood ---------------------------------------------
def rise(z):
    """Lower edge of the windscreen's side."""
    return 384+(z-475)*.122


def walls():
    for s in (-1,1):
        P = lambda x,y,z: Vector((s*x,y,z))
        zs = [412]+[440+i*20 for i in range(16)]
        inside = Vector((-s,-.2,-.3))
        # Its rear edge follows the slanting bow.
        skin([[P(428,y,406-(y-400)*.24-10),P(428,y,442)] for y in (390,430,470,510,552)],wall,False,inside)
        # Rail of the glass, a strip of old sealant and the wall.
        tube([P(431,rise(z)+3,z) for z in zs],4.4,seal,10)
        skin([[P(430,rise(z)+4,z) for z in zs],[P(428,rise(z)+15,z) for z in zs]],wall,False,inside)
        fine = [452+i*5 for i in range(45)]
        rows = []
        for a,b in [(13,0),(14.6,2.6),(18,3.2),(21.6,2.4),(23,0)]:
            rows.append([P(428-b*(.7+.45*sin(z*.31)+.3*sin(z*.83+a)),rise(z)+a+1.6*sin(z*.17)*(a > 14),z) for z in fine])
        skin(rows,putty,True,inside)
        skin([[P(428,rise(z)+12,z) for z in zs],[P(428,rise(z)+80,z) for z in zs],[P(430,rise(z)+170,z) for z in zs]],wall,False,inside)
        # The glass ends in the nose: its frame and the deck ahead of the hood.
        far = [P(431,rise(700)+3,700),P(420,430,780),P(380,440,880),P(300,440,980),P(150,436,1060),P(0,434,1080)]
        tube(far,6,seal,10)
        skin([far,[p+Vector((0,160,-10)) for p in far]],wall,False)
        # Shoe that covers the foot of the bow and the seam between the wall and the sill.
        solid([[(s*x,y,z) for x,y in [(434,470),(426,472),(423,476),(421,488),(418,492),(414,493.4),(412.4,495),(412.4,504),(434,504)]] for z in (366,543)],cast)
    left = lambda y,z: Vector((-428,y,z))
    out = Vector((1,0,0))
    for y,z in [(414,475),(419,515),(424,556),(429,594),(432,627),(462,470),(478,462)]:
        stud(left(y,z),out,5)
    for y,z in [(470,500),(476,545),(488,612),(446,640)]:
        button(left(y,z),2.6,1.6,bolt_,out,12)
    # Plate with the numbers of the part.
    with seated((-427.4,460,545),(0,.13,1),(-1,0,0)):
        box(0,0,0,58,25,1,wall,1,bevel=.4)
        for u in (-26,26):
            for v in (-9.4,9.4):
                button(Vector((u,v,0)),1.4,.8,steel,TOWARD,10)
        label(0,0,0,'SILL ASSY  L/H FWD\nSERIAL 0318-15\nINSPECT SEAL EACH 400 HR',4.4,engraved)
    # Holders for cards on the right.
    right = Vector((-1,0,0))
    for i,(z0,z1) in enumerate([(646,600),(597,543),(540,488)]):
        zc, w = (z0+z1)/2, z0-z1
        y0 = rise(zc)+27
        with seated((427,y0+41,zc),(0,.13,-1),(1,0,0)):
            box(0,0,0,w,84,2,tin,2,bevel=.5)
            box(0,4,-1.2,w-9,70,2,paper if i == 1 else cast,1,bevel=.4)
            for u,v,p,q in ((-w/2+2.4,0,3.4,84),(w/2-2.4,0,3.4,84),(0,40,w,3.4)):
                box(u,v,-4.4,p,q,6,tin,.8,bevel=.8)
            for u in ((-w/2+10,w/2-10) if i != 1 else (0,)):
                box(u,-39,-4.4,13,5,6,tin,1.6,bevel=.8)
            if i != 1:
                stud(Vector((4,2,-1.2)),TOWARD,5)
    for y,z in [(409,468),(406,448),(462,464)]:
        stud(Vector((428,y+4,z)),right,5)
    # Handle that throws the canopy off: a striped egg on its dark arm.
    egg = Vector((-393,474,590))
    long = Vector((-.22,.28,-1)).normalized()
    u = long.orthogonal().normalized()
    v = long.cross(u)
    n, m = 36, 40
    first = len(verts) # The rings share their points, which keeps the shell smooth.
    for j in range(m+1):
        r = 16.4*sin(j*pi/m)**.8
        verts.extend(tuple(egg+long*(-24*cos(j*pi/m))+(u*cos(i*tau/n)+v*sin(i*tau/n))*max(r,.05)) for i in range(n))
    for j in range(m):
        for i in range(n):
            ids = [first+j*n+i,first+j*n+(i+1)%n,first+(j+1)*n+(i+1)%n,first+(j+1)*n+i]
            tile(ids,boot if j//2%5 == 3 else yellow,True,sum((Vector(verts[k]) for k in ids),Vector())/4-egg)
    box(-404,512,588,20,66,24,boot,3,bevel=2)
    box(-372,470,604,9,14,2,white,1)
    rod((-384,474,602),(-372,472,605),1.6,steel,8)


# --- Rails of the canopy -----------------------------------------------------------------------------------
def glass_line(z):
    return 474+max(0,min(360,300-z))*.092


def inner_line(z):
    return 418+max(-60,min(420,350-z))*.13


AFT = -640


def rails():
    for s in (-1,1):
        P = lambda x,y,z: Vector((s*x,y,z))
        side = Vector((-s,-.25,0))
        zs = [404,392,380]+[360-i*20 for i in range(int((360-AFT)/20)+1)]
        # Padded roll under the glass, with its row of screws.
        roll = [(7,436),(4,427),(-2,422.6),(-10,421),(-20,421.6),(-27,425),(-29.6,431)]
        skin([[P(glass_line(z)+a,b,z) for z in zs] for a,b in roll],pad,True,None)
        skin([[P(glass_line(z)+a,b,z) for z in zs] for a,b in ((7,436),(9,470),(9,560))],seal,False,Vector((s,0,0)))
        for i,z in enumerate(range(262,AFT,-88)):
            p = P(glass_line(z)-11,421.4,z)
            rod(tuple(p),tuple(p-Vector((0,3,0))),5,bolt_,6)
        front = 384
        def lean(z, k, deep=0):
            """On the face of the casting, `k` from its top to its bottom."""
            a, b = glass_line(z)-29.6, inner_line(z)+4
            return P(a+(b-a)*k+deep,431+(488-431)*k,z)
        # Forward part: an open casting with ribs. Behind the outlet a plain cloth.
        cells = [(front,330),(324,262)]
        for z0,z1 in cells:
            n = 6
            line_ = [z0+(z1-z0)*i/n for i in range(n+1)]
            skin([[lean(z,k,34) for z in line_] for k in (.12,.90)],shroud,False,side)
            for k,d in ((.12,Vector((0,1,0))),(.90,Vector((0,-1,0)))):
                skin([[lean(z,k) for z in line_],[lean(z,k,34) for z in line_]],cast,False,d)
            for z,d in ((z0,Vector((0,0,-1))),(z1,Vector((0,0,1)))):
                skin([[lean(z,k) for k in (.12,.5,.90)],[lean(z,k,34) for k in (.12,.5,.90)]],cast,False,d)
        for k0,k1 in ((0,.12),(.90,1)):
            skin([[lean(z,k) for z in [420]+[front-i*20 for i in range(7)]] for k in (k0,k1)],cast,False,side)
        for z0,z1 in ((420,front),(330,324),(262,246)):
            skin([[lean(z0,k),lean(z1,k)] for k in (.12,.5,.90)],cast,False,side)
        for z in (352,300,280):
            p = lean(z,.62,33)
            stud(p,Vector((-s,-.2,0)),5,9)
        back = [z for z in zs if z <= 180]
        skin([[lean(z,k,-3*sin(k*pi)) for z in back] for k in (0,.25,.5,.75,1)],pad,True,side)
        for z in (-60,-330):
            skin([[lean(q,k,-4.4*sin(k*pi)-.6) for q in (z-9,z+9)] for k in (0,.25,.5,.75,1)],boot,True,side)
        # Corner of the casting between the bow and the rail, turned about the end of the glass.
        c = Vector((s*468,366,340))
        for x0,x1,r,color in ((468,432,64,cast),):
            arc_ = [radians(q) for q in range(0,91,10)]
            rows = []
            for x,g in ((x0+4,0),(x0,-2),(x1+8,-1),(x1+4,2),(x1+4,12)):
                rows.append([Vector((s*x,c.y+(r+g)*sin(a),c.z+(r+g)*cos(a))) for a in arc_])
            skin(rows,color,True,None)
            fan = [Vector((s*(x1+4),c.y+(r+12)*sin(a),c.z+(r+12)*cos(a))) for a in arc_]
            start = len(verts)
            corner = Vector((s*(x1+4),c.y+r+40,c.z+r+34))
            verts.extend(tuple(p) for p in fan+[corner])
            for i in range(len(fan)-1):
                tile([start+i,start+i+1,start+len(fan)],cast,False,Vector((-s,0,-.4)))
        outlet(s)
    # The cable goes on along the right rail.
    path = [Vector((x,y,z)) for x,y,z in ((431.2,374,380),(433.4,392,376),(442,407,371),(459,415,361),(479,416,341),(490,416,300),(497,416,246),(506,416,160),(520,416,60),(530,416,-60),(538,416,-300),(538,416,AFT))]
    path = smooth(path[:6],4)+path[6:]
    braid(path[:26],5.4)
    tube(path[25:],5.2,sleeve,12)
    for z in (330,226,40):
        x = 484+(330-z)*.12
        for k in (-5.4,5.4):
            rod((x,416,z+k-1.4),(x,416,z+k+1.4),7.6,grey,20)
        rod((x,416,z-4.2),(x,416,z+4.2),7.1,steel,20)
        box(x-14,419,z-7,16,3,14,steel,1)


def outlet(s):
    """Air outlet that lies on the rail and looks at the pilot."""
    p = Vector((s*430,452,212))
    face_ = Vector((s*.70,.66,.24)) # Into the wall, away from the pilot.
    with seated(p,Vector((0,0,-1)) if s > 0 else Vector((0,0,1)),face_):
        w, h = 96, 74
        def sec(t, d, r=9):
            a, b, c = w/2-t, h/2-t, max(r-t,2)
            return [(u*(a-c)+c*cos(k),v*(b-c)+c*sin(k),d) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/5)*tau/4 for i in range(6)]]
        def hole(a, b, d, r=3, x=0, y=0):
            return [(x+u*(a-r)+r*cos(k),y+v*(b-r)+r*sin(k),d) for u,v,f in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for k in [(f+i/5)*tau/4 for i in range(6)]]
        x, y = -2, -5
        loft([sec(-3,34),sec(0,2),sec(1,0),sec(3,-1.4),hole(35,22,-1.4,4,x,y),hole(33.6,20.6,0,3,x,y),hole(33,20,16,3,x,y)][::-1],boot,True,False)
        box(x,y,14,70,44,2,shroud)
        for i in range(5):
            v = y-15.6+i*7.8
            solid([[(x+u*32.4,v-1.4,0.6),(x+u*32.4,v+.2,-.2),(x+u*32.4,v+4,10),(x+u*32.4,v+2.6,11)] for u in (-1,1)],pad)
        for u in (-1,1):
            box(x+u*20,y,4,1.6,40,3,pad)
        for i in range(12): # Milled wheel that opens it.
            box(x-39,y-16+i*2.9,-3,5,1.6,4,pad)
        lathe(16,28,[(.05,-3.4),(4.6,-3.2),(6,-1.4)],steel,24)
        box(16,28,-3.7,10,1.4,.5,shroud,angle=.5)


def hindframe():
    """Hoop at the rear end of the canopy."""
    pts = []
    for i in range(49):
        a = pi*i/48
        c, d = cos(a), sin(a)
        pts.append(((abs(c)**.86*(1 if c > 0 else -1))*540,430-(430+300)*d**.9))
    pts = [(540,560)]+pts+[(-540,560)]
    rows = [[Vector((x*k,(y-80)*k+80,AFT+h)) for x,y in pts] for h,k in ((16,1.0),(14,.96),(0,.945),(-26,.945),(-30,1.0))]
    skin(rows,cast)
    for i in range(3,48,3):
        x, y = pts[i]
        dome(Vector((x*.945,(y-80)*.945+80,AFT-13)),-Vector((x,y-80,0)),4,bolt_,.5,10)


walls()
rails()
hindframe()

build('Strike canopy','models/interior/strike_canopy.glb','Strike_canopy',station='seat',lit=True)

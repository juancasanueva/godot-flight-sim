"""F-35 Lightning II front: the wide touch display under its hood, the grey frames at both sides with
the landing gear, jettison and recovery panels, and the pedestal with the helmet controls, the radio
knobs, the standby instrument, the keypad and the air outlet.

Run from repo root in Blender. Coordinates are those of front_kit.py. The whole panel leans back with
the display; places on it were solved from five pictures, in mm from the middle of the glass.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians, hypot, atan2
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *
from canopy_kit import smooth, skin, tube, dome

front_kit.PRINTED = True

for coat,rgb in [(frame,'8b9398'),(rim,'6d7275'),(screw,'77777a'),(panel,'3b3c3e'),(hood,'3d4144'),(boot,'26282a'),(black,'2a2c2f'),(face,'111213'),
        (key,'8f9497'),(alloy,'b9bab8'),(caution,'d9921e'),(red,'b3301f'),(yellow,'d09f1c'),(white,'dfe1dd'),(ivory,'c9cdcc')]:
    recolor(coat,rgb)
steel = paint('Phosphate', '6f7274', .11, .5, .42)
pale = paint('Knobs', 'b4b7b6', .14, .1, .5)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
worn = paint('Machined edges', 'b4b6b5', .10, .5, .4)
dark_key = paint('Legend caps', '2b2d30', .06, .0, .34)
case_ = paint('Black enamel', '35373a', .08, .1, .5)
coat_ = paint('Side panels', '7f878c', .08, .1, .55)
deep_ = paint('Unit frame', '4c5154', .11, .2, .55)
trim_ = paint('Seat castings', '2f3133', .05, .3, .5)
lens = paint('Flood lens', '2f4d6d', .1, .0, .2)
brass = paint('Brass', '9d8a55', .6, .35, .4)
plate_ = paint('White keys', 'c4c7c6', .05, .0, .5)
print_ = paint('Stencils', '1a1b1d', .0, .0)

LEAN = radians(13.5) # Of the glass; the panels beside and below it lean seven degrees more.
MID_Y, FAR = 300, 640
GLASS_W, GLASS_H = 508, 203.2


# --- Small parts --------------------------------------------------------------------------------
@contextmanager
def laid(plane):
    """What the block draws around depth 0 is laid on a slightly turned plane of the panel."""
    first, parts = len(verts), len(moving)
    yield
    for i in range(first,len(verts)):
        a, b, d = verts[i]
        verts[i] = (a,b+MID_Y,d+FAR+plane(a,b))
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        x, b = pivot.translation.x*1000, -pivot.translation.z*1000
        pivot = pivot.copy()
        pivot.translation = (x*.001,(pivot.translation.y*1000+FAR+plane(x,b))*.001,-(b+MID_Y)*.001)
        moving[i] = (name,pivot,start,end)


GLASS = lambda x, y: 0
BESIDE = lambda x, y: -18-.115*y-.10*max(abs(x)-309,0)
BELOW = lambda x, y: -4-.115*(y-123)


def right_way(points):
    return points if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) > 0 else points[::-1]


def case(x, y, w, h, corner, near, far, color, edge=1.8, arcs=True, n=3):
    """Block with turned corners and a broken front edge."""
    rows = []
    for inset, z in ((edge,near),(edge*.3,near+edge*.3),(0,near+edge),(0,far)):
        c = [max(r-inset,.4) for r in (corner if isinstance(corner,(tuple,list)) else (corner,)*4)]
        rows.append([(*p,z) for p in right_way(ringed(x,y,w-2*inset,h-2*inset,c,n,arcs))])
    loft(rows,color)


def hoop(x, y, w, h, corner, wide, near, deep, color, n=3):
    """Raised line around a glass."""
    collar(ringed(x,y,w+2*wide,h+2*wide,corner+wide,n),ringed(x,y,w,h,corner,n),near,near+deep,color)


def head(x, y, z, r=3.6, color=None):
    """Captive screw: a dark cross in a domed head on its washer."""
    lathe(x,y,[(r*1.12,z-.5),(r*1.45,z-.4),(r*1.5,z+.6)],steel,24)
    lathe(x,y,[(.05,z-2.4),(r*.6,z-2.2),(r*.95,z-1.3),(r*1.05,z)],screw if color is None else color,24)
    turn = x*7+y*13
    for a in (turn,turn+tau/4):
        box(x,y,z-2.5,r*1.2,r*.26,.3,shroud,angle=a)


def scuffs(dice, n, where, z, color, size=(.2,.8)):
    """Flakes off an edge: `where` gives their places."""
    for _ in range(n):
        x, y, stretch, turn = where(dice)
        r = dice.uniform(*size)*dice.choice([.5,.7,1])
        k = dice.choice([4,5,6])
        blot = [(r*dice.uniform(.5,1.2)*cos(i*tau/k)*stretch,r*dice.uniform(.5,1.2)*sin(i*tau/k)) for i in range(k)]
        blot = right_way([(x+a*cos(turn)-b*sin(turn),y+a*sin(turn)+b*cos(turn)) for a,b in blot])
        start = len(verts)
        verts.extend([(*p,z) for p in blot])
        face_ids(range(start,start+k),color)


def rubbed(outline, z, n, seed, color=None, size=(.2,.8)):
    """Bright flakes along an outline."""
    dice = random.Random(seed)
    lengths = [hypot(c-a,d-b) for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1])]
    def place(d):
        i = d.choices(range(len(outline)),lengths)[0]
        (a,b), (c,e) = outline[i], outline[(i+1)%len(outline)]
        t = d.random()
        return a+(c-a)*t, b+(e-b)*t, d.uniform(1.4,4.4), atan2(e-b,c-a)
    scuffs(dice,n,place,z,worn if color is None else color,size)


def notched(points, holds, r):
    """Outline whose edge draws back round the screws that stand on it. `points` run clockwise as seen by
    the pilot."""
    points = right_way([tuple(p) for p in points])
    out = []
    n = len(points)
    for i,p in enumerate(points):
        corner = next((h for h in holds if hypot(h[0]-p[0],h[1]-p[1]) < r),None)
        before, after = Vector(points[i-1]), Vector(points[(i+1)%n])
        p = Vector(p)
        if corner:
            c = Vector(corner)
            a, b = crossing(p,before,c,r), crossing(p,after,c,r)
            out += bay(a,b,c,r,p)
        else:
            out.append(tuple(p))
        # Screws along the side that begins here.
        q = after
        way_ = (q-p).normalized()
        along = []
        for h in holds:
            v = Vector(h)-p
            t = v.dot(way_)
            if r < t < (q-p).length-r and abs(v.cross(way_)) < r*.9 and h is not corner:
                along.append((t,Vector(h),abs(v.cross(way_))))
        for t,h,off in sorted(along,key=lambda k: k[0]):
            half = (r*r-off*off)**.5
            foot = p+way_*t
            out += bay(foot-way_*half,foot+way_*half,h,r,foot)
    return out


def crossing(p, q, c, r):
    """Where the way from p to q leaves the circle."""
    d = (q-p).normalized()
    v = p-c
    b = v.dot(d)
    return p+d*(-b+max(b*b-v.dot(v)+r*r,0)**.5)


def bay(a, b, c, r, outer, n=7):
    """Arc round a screw from a to b that keeps away from the outer corner."""
    t0, t1 = atan2(a.y-c.y,a.x-c.x), atan2(b.y-c.y,b.x-c.x)
    best = None
    for turn in (0,tau,-tau):
        s = t1+turn-t0
        if abs(s) > tau:
            continue
        m = c+Vector((cos(t0+s/2),sin(t0+s/2)))*r
        far = (m-outer).length
        if best is None or far > best[0]:
            best = (far,s)
    return [tuple(c+Vector((cos(t0+best[1]*k/n),sin(t0+best[1]*k/n)))*r) for k in range(n+1)]


def cover(points, holds, z, seed, r=7.4, color=None, flakes=60):
    """Dark panel in its shallow bed, cut back round the screws."""
    grown = [(x,y) for x,y in points]
    cx, cy = (sum(p[i] for p in grown)/len(grown) for i in (0,1))
    bed = [(x+(1.8 if x > cx else -1.8),y+(1.8 if y > cy else -1.8)) for x,y in grown]
    casting(bed,z-.5,4,shroud,.2)
    outline = notched(points,holds,r)
    casting(outline,z-3.4,3.2,panel if color is None else color,.8)
    rubbed(outline,z-3.52,flakes,seed)
    for x,y in holds:
        head(x,y,z-.7)
    return z-3.4


def danger(x, y, z, w, h, step=9, light=None):
    """Yellow plate with black and white bars that lean."""
    slanted(x-w/2,y-h/2,x+w/2,y+h/2,z,(yellow,boot,plate_ if light is None else light,boot),step*.5,1)


def rocker(x, y, z, w=11, h=19):
    """Grey rocker with an arrow at each end."""
    case(x,y,w+2.4,h+2.4,1.4,z-.8,z+2,shroud,.4,n=2)
    solid([[(x+a,b,c) for b,c in ((y-h/2,z-4.4),(y,z-2.6),(y+h/2,z-4.4),(y+h/2,z+1),(y-h/2,z+1))] for a in (-w/2,w/2)],key)
    for s in (-1,1):
        for a in (-1,1):
            line(x+a*2.8,y+s*4,x,y+s*6.8,z-4.6,print_,.8)


def pointed(x, y, z, r, long, angle, name=None, color=None):
    """Knob with a round skirt and a tapered bar that points."""
    color = pale if color is None else color
    disc(x,y,z-1,r*1.28,boot,2)
    first = len(faces)
    lathe(x,y,[(.05,z-long*.44),(r*.9,z-long*.42),(r*1.02,z-long*.30),(r*1.12,z-1.6),(r*1.12,z)],color,36)
    u, v = way(angle)
    p = lambda a, b: (x+u*a-v*b,y+v*a+u*b)
    foot = [p(*q) for q in ((-r*.98,-r*.46),(r*1.02,-r*.36),(r*1.02,r*.36),(-r*.98,r*.46))]
    top = [p(*q) for q in ((-r*.80,-r*.30),(r*.86,-r*.20),(r*.86,r*.20),(-r*.80,r*.30))]
    solid([[(*q,z-long*.36) for q in foot],[(*q,z-long*.92) for q in top],[((q[0]-x)*.9+x,(q[1]-y)*.9+y,z-long) for q in top]],color)
    a, b = p(r*.1,0), p(r*.8,0)
    line(*a,*b,z-long-.3,print_,.9)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def dual(x, y, z, r=9.4):
    """Radio knob: a fluted ring with a smooth white one on top."""
    disc(x,y,z-1,r*1.1,boot,2)
    n = 9
    rows = []
    for d,k,deep in [(10.6,.86,.0),(9.6,.98,.10),(5,1,.16),(1,1,.16),(0,1.02,.1)]:
        rows.append([(x+r*k*(1-deep*(.5-.5*cos(n*a)))*cos(a),y+r*k*(1-deep*(.5-.5*cos(n*a)))*sin(a),z-d) for a in [i*tau/(6*n) for i in range(6*n)]])
    loft(rows,key,True)
    lathe(x,y,[(.05,z-25),(r*.42,z-25),(r*.55,z-24),(r*.6,z-10)],plate_,28)


# --- Display -------------------------------------------------------------------------------------
# Edge of the hood and of the frames beside it, at the right: from the crown down to the foot.
EDGE = [(278,-139,-53),(309,-101,-53),(309,-44,-41),(460,95,-46),(452,376,-78)]


def display():
    """The unit under the hood: a black frame with screws in bays, the glass, the ledge below it."""
    with laid(GLASS):
        outline = [(-291,-139),(291,-139),(293,138),(-293,138)]
        holds = [(x,-134.5) for x in (-222,-111,0,111,222)]+[(s*287,y) for s in (-1,1) for y in (-52,62)]+[(x,133.6) for x in (-204,204)]
        body = notched(rounded(outline,5,3),holds,8.4)
        casting(body,-9,8,case_,1.4)
        casting(rounded(outline,5,3),-1.6,60,trim_,.4)
        # The glass lies on the unit, sunk in a raised edge.
        collar(ringed(0,0,GLASS_W+22,GLASS_H+22,3,3),ringed(0,0,GLASS_W+4,GLASS_H+4,1.6,3),-12.6,-8.6,case_,trim_)
        hoop(0,0,GLASS_W+1,GLASS_H+1,1.4,2,-10.7,2,shroud)
        screen('PCD',0,0,-9.8,GLASS_W,GLASS_H,crt)
        for x,y in holds:
            disc(x,y,-1.9,8.2,shroud,.4)
            head(x,y,-2,4)
        # Ledge on which a finger rests.
        solid([[(x,b,c) for b,c in ((108,-9),(109,-17),(113,-19),(116,-17.6),(118,-9))] for x in (-228,228)],trim_)
        for s in (-1,1):
            rod((s*228,112.6,-10),(s*228,112.6,-18.4),4.6,trim_,18,3.6)
        rubbed(body,-9.15,150,11,size=(.2,.9))
        rubbed([(-228,109),(228,109)],-17.4,24,12)
    # Hood: its roof and cheeks go in from the edge to the unit.
    at = lambda x, y, z: Vector((x,y+MID_Y,z+FAR))
    skin([[at(-278,-139,-53),at(278,-139,-53)],[at(-289,-137.4,2),at(289,-137.4,2)]],trim_,False,None)
    for s in (-1,1):
        rows = [[at(s*x,y,z) for x,y,z in EDGE[:3]]+[at(s*318,-20,-38)],[at(s*290,-137,2),at(s*291,-98,2),at(s*292,-40,2),at(s*293,20,2)]]
        skin(rows,frame,False,Vector((-s,0,-.6)))
        # Reading lamps in the upper corners, on their swivels.
        a = at(s*266,-131,-30)
        way_ = Vector((-s*.22,.42,-.88)).normalized()
        rod(tuple(a-way_*16),tuple(a+way_*12),6.2,trim_,20)
        rod(tuple(a+way_*12),tuple(a+way_*15),6.8,steel,20)
        rod(tuple(a+way_*15),tuple(a+way_*20),4.8,alloy,20,3.4)
        dome(a+way_*20,way_,3.4,alloy,.9,16)
    # Light sensor in the right cheek.
    c = at(300,-74,-28)
    out = Vector((-.84,0,-.54))
    rod(tuple(c-out*6),tuple(c+out*3),9,trim_,24)
    rod(tuple(c+out*3),tuple(c+out*4.4),7.6,caution,24)


def edging():
    """Dark trim that runs round the hood and both frames."""
    at = lambda s, p: (s*p[0],p[1]+MID_Y,p[2]+FAR)
    path = [at(-1,p) for p in EDGE[::-1]]+[at(1,p) for p in EDGE]
    turned_ = []
    for i,p in enumerate(path):
        if i in (0,len(path)-1):
            turned_.append(Vector(p))
            continue
        p, a, b = Vector(p), Vector(path[i-1]), Vector(path[i+1])
        u, v = (a-p).normalized(), (b-p).normalized()
        for k in range(5):
            t = k/4
            turned_.append(p+u*11*(1-t)**2+v*11*t*t)
    n = len(turned_)
    for lo,hi,coat in ((-2.2,2.2,trim_),):
        rows = [[],[],[],[],[]]
        for i,p in enumerate(turned_):
            d = (turned_[min(i+1,n-1)]-turned_[max(i-1,0)]).normalized()
            out = d.cross(Vector((0,0,1))).normalized()
            out = out if out.dot(p-Vector((0,MID_Y+90,p.z))) > 0 else -out
            for row,(o,z) in zip(rows,((-1.6,16),(-1.6,-1),(0,-2.6),(1.6,-1),(2,60))):
                row.append(p+out*o+Vector((0,0,z)))
        skin(rows[:4],coat,False,None)
        skin(rows[3:],coat,False,Vector((0,-1,0)))
    dice = random.Random(8)
    for _ in range(70):
        i = dice.randrange(n-1)
        t, long = dice.random(), dice.uniform(.6,4)
        p = turned_[i].lerp(turned_[i+1],t)
        d = (turned_[i+1]-turned_[i]).normalized()
        tube([p+Vector((0,0,-2.5)),p+d*long+Vector((0,0,-2.5))],dice.uniform(.15,.4),worn,5)


def deck():
    """Cover ahead of the hood, its raised middle with the sight unit, and the sides down to the sills."""
    # Right half: forward, half width of the top, its height, then the foot of the side.
    rows = [(619,278,152),(676,262,147),(760,222,147),(860,176,156),(980,124,180),(1100,76,214),(1200,30,250)]
    top = []
    for z,w,y in rows:
        top.append([Vector((x*w,y+3*abs(x)**3,z)) for x in (-1,-.6,-.2,.2,.6,1)])
    skin(top[:2],hood,False,Vector((0,-1,0)))
    skin(top[1:],hood,True,Vector((0,-1,0)))
    for s in (-1,1):
        edge_ = [row[-1 if s > 0 else 0] for row in top]
        mid = [Vector((p.x+s*(24+(p.z-619)*.05),p.y+50+(p.z-619)*.02,p.z+4)) for p in edge_]
        low = [Vector((p.x+s*(52+(p.z-619)*.10),p.y+330-(p.z-619)*.24,p.z+8)) for p in edge_]
        skin([edge_,mid,low],hood,True,Vector((s,-.4,0)))
    tube([Vector((x*262,146.4+3*abs(x)**3,676)) for x in (-1,-.6,-.2,.2,.6,1)],1.3,shroud,6)
    for x in (-236,-118,118,236):
        dome(Vector((x,150,650)),Vector((0,-1,-.1)),3.4,steel,.5,12)
    for s in (-1,1):
        # From the frames out to the sills, below the canopy.
        skin([[Vector((s*448,430,596)),Vector((s*448,700,520))],[Vector((s*600,500,640)),Vector((s*600,700,560))]],deep_,False,None)
    # Sight unit: a rounded grey housing with its lens toward the pilot, and the clear plate beside it.
    case_rows = []
    for z,w,h in ((748,19,8),(752,21,17),(770,22,21),(800,21,19),(826,18,9)):
        case_rows.append([Vector((w*cos(a)*1.0,149-h*max(sin(a),0)**.7,z)) for a in [tau/2*k/14 for k in range(15)]])
    skin(case_rows,key,True,Vector((0,-1,-.4)))
    tile_ = [tuple(p) for p in case_rows[0]]
    first = len(verts)
    verts.extend(tile_[::-1])
    face_ids(range(first,first+len(tile_)),trim_)
    rod((0,141.4,746),(0,141.4,752),4.2,lens,20)
    rod((0,141.4,745),(0,141.4,747),5.6,steel,20,5.2)
    solid([[(x,y,z) for x,y in ((-34,150),(34,150),(34,144.6),(-34,144.6))] for z in (742,834)],trim_)
    solid([[(x,y,z) for x,y in ((30,150),(52,150),(52,141),(30,141))] for z in (772,812)],trim_)


# --- Frames beside the display ---------------------------------------------------------------------------
def frames():
    """Grey sheet at both sides, its outer half a step nearer to the pilot, closed behind."""
    for s in (-1,1):
        with laid(BESIDE):
            sheet = [(292,-20),(318,-34),(456,96),(449,376),(302,376),(296,140)]
            slab_of(right_way([(s*x,y) for x,y in sheet]),-1,24,frame)
            step = [(380,30),(448,95),(453,104),(447,374),(381,374)]
            casting(rounded([(s*x,y) for x,y in step],4,3),-8,10,frame,1.6)
        at = lambda x, y, z: Vector((s*x,y+MID_Y,z+FAR))
        # Inner cheek, turned away from the pilot, toward the footwell.
        inner = [(300,-20),(297,138),(302,250),(304,376)]
        front = [at(x,y,BESIDE(x,y)-1) for x,y in inner]
        bend = [at(x-5,y,BESIDE(x,y)+5) for x,y in inner]
        back = [at(x-6,y,BESIDE(x,y)+150) for x,y in inner]
        skin([front,bend,back],frame,True,Vector((-s,0,-.4)))
        # Behind the frame, toward the sun.
        rear = [(300,-20),(316,-36),(454,94),(447,376),(302,376)]
        skin([[at(292,-20,60),at(292,376,20)],[at(470,70,60),at(470,376,20)]],deep_,False,Vector((0,0,1)))
        skin([[at(309,-44,-20),at(460,95,-40),at(452,376,-60)],[at(312,-44,60),at(470,95,60),at(470,376,20)]],deep_,False,Vector((s,-.3,0)))


def left_panels():
    with laid(BESIDE):
        # Landing gear.
        points = [(-374,37),(-343,6),(-320,6),(-317,338),(-370,338)]
        holds = [(-327,13.5),(-368.6,40),(-369,117),(-324,118),(-367,227),(-323,227),(-364,331),(-323,331)]
        z = cover(points,holds,-1,21,flakes=80)
        label(-338,24,z,'HOOK/STOVL',4.2,white)
        box(-337,36,z-1,15,15,3,dark_key,.8,bevel=.5)
        for x,y in ((-362,59),(-333,59),(-347,116)):
            head(x,y,z,1.9,steel)
        # Slot of the lever.
        slot = ringed(-347,163,18,86,9,4)
        collar(ringed(-347,163,22,90,11,4),slot,z-1.2,z+2,panel,shroud,z+30)
        slab_of(slot,z-.25,z+.2,shroud)
        label(-332,125,z,'UP',4.4,white)
        for i,c in enumerate('LDG GEAR'):
            if c != ' ':
                label(-327.5,137+i*6.4,z,c,4,white)
        label(-330,205,z,'DN',4.4,white)
        gear_lever(z)
        label(-347,247,z,'ALT GEAR\nEXTENSION',4,white)
        # Push button under a red wire guard.
        box(-347,272,z-.6,23,24,2,shroud,1)
        lathe(-347,272,[(.05,z-6),(5.4,z-6),(6.4,z-5),(8.6,z-4),(9,z)],steel,28)
        for a in (-11,11):
            rod((-347+a,262,z-9),(-347+a,282,z-9),1.1,red,8)
            rod((-347+a,283,z),(-347+a,282,z-9),1.1,red,8)
        for b in (262,270,282):
            rod((-358,b,z-9),(-336,b,z-9),1.1,red,8)
        rod((-347,261,z-9.4),(-347,283,z-9.4),1.1,red,8)
        rod((-359,284,z-3),(-335,284,z-3),2.6,red,12)
        label(-347,300,z,'LAND/TAXI\nLIGHTS',4,white)
        for a in (-15,15):
            head(-347+a,312,z,2.1,steel)
        disc(-347,314,z-1,5.4,boot,1)
        rod((-347,314,z-3),(-347,314,z),4.2,alloy,18,4.6)
        rod((-347,317.4,z-19),(-347,314.6,z-3),2.2,steel,12,2)
        case(-347,318,22,7.4,3.6,z-26,z-18,pale,1.6,n=4)
        label(-347,327,z,'OFF',3.6,white)
        # Jettison, brakes.
        points = [(-441,134),(-381,134),(-381,312),(-440,312)]
        holds = [(-436,139),(-386,139),(-435,307),(-386,307)]
        z = cover(points,holds,-9,22,8)
        label(-411,157,z,'JETTISON',4.4,white)
        label(-411,164.6,z,'EXT',4.2,white)
        label(-427,169.6,z,'ALL',4.2,white)
        label(-395,169.6,z,'SEL',4.2,white)
        for a in (-38,0,38):
            u, v = way(a)
            line(-411+u*18,195+v*18,-411+u*24,195+v*24,z-.1,white,.9)
        danger(-411,199,z-.5,43,40,8)
        lathe(-411,195,[(12.8,z-9),(14.6,z-7),(15.4,z-1)],pale,40)
        rows = []
        for d,k,deep in [(33,.86,0),(32.2,.94,.0),(30,.98,.05),(9,1.06,.07),(8,1.08,0)]:
            rows.append([(-411+12.6*k*(1-(deep if i%4 in (1,2) else 0))*cos(i*tau/40),195+12.6*k*(1-(deep if i%4 in (1,2) else 0))*sin(i*tau/40),z-d) for i in range(40)])
        loft(rows,pale)
        disc(-411,195,z-33.4,8.8,yellow,.6)
        for i in range(-2,3):
            half = (8.6**2-(i*3.7)**2)**.5*.96
            c = .7071
            line(-411+i*3.7*c-half*c,195+i*3.7*c+half*c,-411+i*3.7*c+half*c,195+i*3.7*c-half*c,z-33.6,boot,1.7)
        box(-411,195,z-34.2,12.4,4.6,.8,plate_,.4)
        label(-411,195,z-34.3,'PUSH',3.2,print_)
        label(-411,230,z,'REMAINING\nBRK APPL',4,white)
        hoop(-411,243.6,19,10.6,.8,1.4,z-1.6,3,boot,2)
        screen('BRAKES',-411,243.6,z-.4,19,10.6,crt)
        label(-411,259.4,z,'PARKING\nBRAKE',4,white)
        lever('BRAKE',-411,276,z,15)
        label(-411,292,z,'OFF',4,white)


def gear_lever(z):
    """The handle: an arm that comes out of the slot and a ribbed block at its end."""
    x, y = -347, 163
    pivot = z+78
    first = len(faces)
    solid([[(x-3.4,y-7,d),(x+3.4,y-7,d),(x+3.4,y+7,d),(x-3.4,y+7,d)] for d in (pivot-6,z-14)],boot)
    solid([[(x+a,b,d) for b,d in ((y-15,z-15),(y-13,z-35),(y-9,z-40),(y+9,z-40),(y+14,z-34),(y+15,z-15),(y+9,z-10),(y-9,z-10))] for a in (-12,12)],key)
    # Fine teeth on the face that the hand pushes.
    for i in range(7):
        for j in range(5):
            u, v = x+(j-2)*3.5, y-7+i*2.4
            solid([[(u-1.4,v-.9,z-40),(u+1.4,v-.9,z-40),(u+1.4,v+.9,z-40),(u-1.4,v+.9,z-40)],[(u-.6,v-.3,z-41.4),(u+.6,v-.3,z-41.4),(u+.6,v+.3,z-41.4),(u-.6,v+.3,z-41.4)]],pale)
    for a in (-12.2,12.2):
        rod((x+a-.4,y+4,z-27),(x+a+.4,y+4,z-27),3,steel,16)
    # The wheel lamp in its end.
    disc(x,y+13.6,z-33,.6,shroud,.2)
    moving.append(('Handle GEAR',dial_frame(x,y,pivot),first,len(faces)))


def right_panels():
    with laid(BESIDE):
        points = [(374,37),(343,6),(320,6),(322,350),(376,350)]
        holds = [(327,13.5),(368.6,40),(370,118),(325,117),(371,227),(325,226),(369,343),(329,343)]
        z = cover(points,holds,-1,31,flakes=80)
        for x,y in ((362,30),(334,62),(362,100),(332,196),(364,198),(348,322),(347,186)):
            head(x,y,z,1.9,steel)
        label(348,115.4,z,'AUTO RECOVERY',4.3,white)
        danger(348.5,150,z-.5,50,44,8)
        guard(348.5,148,z-1.4)
        points = [(388,136),(446,136),(445,322),(388,322)]
        holds = [(393,141),(440,141),(439,317),(393,317)]
        z = cover(points,holds,-9,32,8)
        label(417,151.6,z,'AIRCRAFT ZEROIZE',3.7,white)
        label(417,158,z,'NORM',3.6,white)
        label(400,164.6,z,'BYPASS',3.4,white)
        label(434.6,164.6,z,'ZEROIZE',3.4,white)
        for a in (-42,0,42):
            u, v = way(a)
            line(417+u*17,183+v*17,417+u*21,183+v*21,z-.1,white,.9)
        pointed(417,183,z,12.4,24,0)
        for x,y in ((401,232),(432,232),(417,300)):
            head(x,y,z,1.9,steel)


def guard(x, y, z):
    """Red flip guard over a switch."""
    box(x,y,z-1,20,40,2,trim_,1)
    side_ = [(-19,-2),(-17,-12),(-8,-17),(8,-19),(15,-17),(17,-9),(18,-2)]
    solid([[(x+a,y+b,z+c) for b,c in side_] for a in (-8,-6.4)],red)
    solid([[(x+a,y+b,z+c) for b,c in side_] for a in (6.4,8)],red)
    ridge = [Vector((0,b,c)) for b,c in side_]
    skin([[p+Vector((x+a,y,z-.2)) for p in ridge] for a in (-7.6,7.6)],red,False,Vector((0,0,-1)))
    rod((x-10,y-17,z-4),(x+10,y-17,z-4),2.4,steel,14)
    box(x,y+15,z-20.6,15,5,3,red,1,bevel=.6)
    box(x,y-7,z-18.6,8,3,.6,boot)


# --- Pedestal --------------------------------------------------------------------------------------------
def pedestal():
    with laid(BELOW):
        # Body: a wide head and a tapered foot, open to nobody.
        front = rounded([(-100,120),(100,120),(100,366),(56,494),(-50,494),(-100,366)],4,3)
        loft([[(x,y,0) for x,y in right_way(front)],[(x*.98,y,210) for x,y in right_way(front)]],frame)
        # Helmet and display controls.
        z = cover([(-97,122),(94,122),(94,168),(-97,168)],[(-91,128),(88,128),(-91,162),(88,162)],-7,41,6)
        for x,word in ((-73,'BRT'),(-7.6,'VIDEO\nBRT'),(8.6,'VIDEO\nCONT'),(73,'BRT')):
            rocker(x,149,z)
            label(x,134 if '\n' not in word else 131.8,z,word,3.7,white)
        for x,name,marks in ((-40,'NVG',(('OFF',-66),('NIGHT',-28),('AUTO',28),('DAY',66))),(40.6,'FLOOD',(('NIGHT',-34),('DAY',34)))):
            for word,a in marks:
                u, v = way(a)
                line(x+u*11,149+v*11,x+u*14,149+v*14,z-.1,white,.8)
                label(x+u*(20.4 if abs(a) > 50 else 21),149+v*(17 if abs(a) > 50 else 18.6),z,word,3.5,white)
            pointed(x,149,z,8.4,19,-28 if name == 'NVG' else 0,name,key)
        for a,b,word in ((-80,20,'HMD'),(29,81,'MFD')):
            m = (a+b)/2
            line(a,164.6,m-9,164.6,z-.1,white,.7)
            line(m+9,164.6,b,164.6,z-.1,white,.7)
            for u in (a,b):
                line(u,164.6,u,161.4,z-.1,white,.7)
            label(m,164.6,z,word,4.6,white)
        # Radios and the master arm.
        z = cover([(-97,172),(3,172),(3,279),(-97,279)],[(-91.6,177.6),(-2.4,177.6),(-91.6,273.6),(-2.4,273.6)],-2,42,6.4)
        for x,y,word in ((-54,200,'A'),(-80,232,'B'),(-53,264,'C/BUR')):
            dual(x,y,z)
            label(x,y-15.4,z,word,4,white)
            for s in (0,1):
                arc(x,y,z-.1,13.4,.8,20+s*36,50+s*40,white)
        label(-27,206,z,'MASTER\nARM',4.2,white)
        lever('ARM',-27,231,z,20)
        label(-27,250,z,'OFF',4,white)
        for x,y in ((-14,264),(-80,190)):
            head(x,y,z,1.8,steel)
        # Standby instrument.
        case(52,226,86,106,3,-8,2,case_,1.6)
        hoop(52,226.6,67,74,3,2.6,-10.4,4,boot,4)
        screen('STANDBY',52,226.6,-8.6,67,74,crt)
        for x,word,coat in ((38,'ALIGN',key),(62,'BRT',deep_)):
            case(x,272,19,8,1,-9,-6,boot,.4,n=2)
            case(x,272,17.4,6.6,.8,-12,-6,coat,.8,n=2)
            label(x,272,-12.1,word,3.6,print_ if coat == key else white)
        lathe(84,271,[(.05,-25),(5,-25),(6,-24),(6.2,-12),(7.4,-11),(7.6,-8)],plate_,32)
        for x,y in ((13,178),(91,178),(13,274)):
            head(x,y,-8,2.4)
        rubbed(right_way(ringed(52,226,86,106,3,3)),-8.1,40,43)
        keypad()
        # Pull handle of the pedals in its trough.
        case(-76,324,30,86,4,-.6,1,trim_,.3)
        first = [(-76+7.6*cos(a),324+37*sin(a)) for a in [i*tau/32 for i in range(32)]]
        solid([[(*p,-4) for p in first],[(*p,-9) for p in first],[(-76+(p[0]+76)*.72,324+(p[1]-324)*.93,-14) for p in first]],plate_)
        label(-76,324,-14.1,'PEDAL ADJ',6,print_,-tau/4)
        for d in (-26,26):
            rod((-76,324+d,-6),(-76,324+d,0),3,steel,12)
        # Data connector and air outlet on the foot.
        lathe(-46,440,[(9.6,-6),(10.8,-15),(12.4,-15.6),(13.4,-14),(13.6,-3),(16,-2.6),(16,0)],steel,36)
        disc(-46,440,-7,9.8,shroud,2)
        for r,n in ((2.6,3),(7,9)):
            for i in range(n):
                a = i*tau/n
                rod((-46+r*cos(a),440+r*sin(a),-13),(-46+r*cos(a),440+r*sin(a),-7),.9,brass,8)
        for a in (-14,14):
            for b in (-14,14):
                head(-46+a,440+b,-.4,2.4)
        case(12,462,52,54,4,-4,1,plate_,1.2)
        lathe(12,460,[(13,2),(14,-10),(16,-13.4),(18.4,-13),(20,-9),(20.6,-4)],pale,40)
        disc(12,460,1,14,shroud,1)
        lathe(12,461,[(.05,-9),(9.4,-7),(12.4,-3),(12.8,0)],plate_,32)
        head(12,461,-9,2.2,steel)
        for a in (-20,20):
            for b in (-21,21):
                head(12+a,462+b,-4.4,2.4)
        rubbed(right_way(front),-.15,60,44,size=(.3,1.1))


def column():
    """Foot of the pedestal, down to the floor."""
    foot = [[(x,y,z) for x,z in ((-w,z0),(w,z0),(w,z0+190),(-w,z0+190))] for y,w,z0 in ((742,84,490),(800,92,508),(1052,98,590))]
    solid(foot,deep_)
    for s in (-1,1):
        for y in (820,900,980):
            dome(Vector((s*80,y,508+(y-800)*.325-1)),Vector((0,-.3,-1)),3.6,steel,.5,12)
    tube([Vector((-94,770,520)),Vector((94,770,520))],2,shroud,6)


def keypad():
    """Grey unit of the backup controls: blank keys, a selector and its small red light."""
    points = [(-52,284),(97,284),(97,388),(-52,388)]
    casting([(x+(1.4 if x > 0 else -1.4),y+(1.4 if y > 330 else -1.4)) for x,y in points],-.7,3,shroud,.2)
    casting(rounded(points,3,3),-5,5,coat_,1.2)
    z = -5
    for x in (-46.6,91.6):
        for y in (290,336,382):
            head(x,y,z,3,alloy)
    for r in range(3):
        for c in range(4):
            if r == 2 and c > 1:
                continue
            u, v = -28+c*20.6, 301+r*22.6
            case(u,v,18.6,18.6,1.4,z-.6,z+1,shroud,.3,n=2)
            case(u,v,16.8,16.8,1.4,z-3.2,z+1,dark_key,1,n=2)
    case(23.6,346.2,39.2,18.6,1.4,z-.6,z+1,shroud,.3,n=2)
    case(23.6,346.2,37.4,16.8,1.4,z-3.2,z+1,dark_key,1,n=2)
    case(70,324,30,74,3,z-1,z+1,deep_,.5)
    pointed(70,304,z-1,7.6,15,-30,None,pale)
    lathe(70,330,[(.05,z-6),(3,z-5.6),(4.4,z-3.6),(4.8,z-1)],red,20)
    lathe(60.4,330,[(.05,z-3),(1.6,z-2.8),(2.4,z-1)],steel,14)
    case(70,350,16,10,1.2,z-2.6,z,shroud,.6,n=2)
    label(70,316.6,z-1.1,'B/U',3.6,white)
    line(-40,372,58,372,z-.1,deep_,1.6)
    line(-40,378,58,378,z-.1,deep_,1.6)
    rubbed(right_way(rounded(points,3,3)),z-.12,50,45,size=(.2,.9))


for part in (display,edging,frames,left_panels,right_panels,pedestal):
    with leaned(MID_Y,FAR,LEAN):
        part()
deck()
column()

build('Lightning instruments', 'models/interior/lightning_front.glb', 'Lightning', (-.55,-.95), lit=True)

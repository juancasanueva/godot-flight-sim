"""Dassault Rafale M canopy: the milled frame that opens with the glass, one piece from the rails
over the arch, with its row of pockets, three mirrors set into it and two grab handles; the fixed
frame of the windscreen, its foot, the nose with the two sensor heads and the refuelling probe, and
the hoop behind the seat. Run from repo root in Blender.
"""
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from canopy_kit import *
from front_craft import solid

front_kit.PRINTED = True

for coat,rgb in [(frame,'5b544b'),(rim,'4b4a46'),(screw,'8c867a'),(panel,'38342f'),(hood,'37342f'),(boot,'222224'),(black,'26262a'),(alloy,'b7b3aa'),
        (red,'b03a24'),(yellow,'d2a02a')]:
    recolor(coat,rgb)
band = paint('Bow enamel', '46443f', .08, .2, .5)
pocket = paint('Anodized sill', '34322f', .06, .2, .55)
worn = paint('Machined edges', 'b9b2a4', .10, .5, .4)
steel = paint('Nickel', 'c2c1bb', .10, .55, .32)
seal = paint('Rubber', '1b1c1e', .04, .0, .85)
shroud = paint('Shroud', '0c0c0d', .02, .0, .95)
wall = paint('Inner wall', '4a4640', .08, .1, .6)
grip = paint('Phosphate', '6a675f', .10, .3, .45)
lip = paint('Pane edge', '8b9094', .08, .1, .45)
silver = paint('Mirror backing', '9fa6aa', .1, .5, .3)
skin_ = paint('Side panels', '868c90', .06, .1, .5)
probe_ = paint('Primer', '98a59b', .06, .1, .45)
lens = paint('Lamp glass', '15171a', .02, .0, .2)
TOWARD = Vector((0,0,-1))
dice = Random(2004)

# The arch is an ellipse in a plane whose crown sits forward of its feet. These are for the middle
# of its band, which is 70 mm wide.
WAIST, WIDE, HIGH = 330, 471, 480
HALF = 35
RAIL_X, RAIL_Y, BEND, AFT = 481, 312, 70, -560
DEEP = 27 # Of the pockets.
# Where the windscreen stands, as in rafale_front.py: from the middle of the nose to the right sill.
FOOT = [(0,262,905),(120,262,890),(230,268,840),(330,284,745),(404,304,630),(446,327,520),(462,339,440),(468,344,372)]


def lean(y):
    return 462-.2*(y+148)


def ellipse(a):
    """Point of the arch, from its waist at the right (0) to the crown."""
    y = WAIST-HIGH*sin(a)
    return WIDE*cos(a), y, lean(y)


def half_frame():
    """Right half from the aft end of the rail to the crown, with how much each place belongs to the arch."""
    path = []
    turn_ = pi/2-.1974 # The arch leans, so the bend is a little less than a right angle.
    middle = (RAIL_Y-BEND, 0)
    start = lean(middle[0]+BEND*cos(turn_))-BEND*sin(turn_) # Distance at which the rail begins to rise.
    low = middle[0]+BEND*cos(turn_)
    first = math_asin((WAIST-low)/HIGH)
    x1 = WIDE*cos(first)
    for i in range(41):
        path.append((RAIL_X,RAIL_Y,AFT+(start-100-AFT)*i/40))
    ease_from = len(path)
    for i in range(1,8):
        path.append([None,RAIL_Y,start-100+100*i/7])
    for i in range(1,19):
        a = turn_*i/18
        path.append([None,middle[0]+BEND*cos(a),start+BEND*sin(a)])
    # Between them the frame draws in from the width of the rail to the ellipse.
    gone = [0]
    for p,q in zip(path[ease_from-1:],path[ease_from:]):
        gone.append(gone[-1]+((q[1]-p[1])**2+(q[2]-p[2])**2)**.5)
    slope = -(WIDE/HIGH)**2*(WAIST-low)/x1*.98
    for k in range(ease_from,len(path)):
        t, l = gone[k-ease_from+1]/gone[-1], gone[-1]
        path[k] = (RAIL_X*(2*t**3-3*t**2+1)+x1*(3*t**2-2*t**3)+slope*l*(t**3-t**2),path[k][1],path[k][2])
    n = 84
    for i in range(1,n+1):
        path.append(ellipse(first+(pi/2-first)*i/n))
    path[-1] = (0,WAIST-HIGH,lean(WAIST-HIGH))
    return path


def math_asin(v):
    from math import asin
    return asin(v)


def ways(path):
    """Each place with the ways out of the frame and away from the pilot's side of it."""
    out = []
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        rise = ease((290-p.y)/50)
        u = Vector((p.x/WIDE**2,(p.y-WAIST)/HIGH**2*rise,0))
        u = (u-d*u.dot(d)).normalized()
        out.append((p,u,d.cross(u)))
    return out


HALF_PATH = half_frame()
PATH = HALF_PATH+[(-x,y,z) for x,y,z in HALF_PATH[-2::-1]]
WAYS = ways(PATH)
ALONG = [0.0]
for (p_,_,_),(q_,_,_) in zip(WAYS,WAYS[1:]):
    ALONG.append(ALONG[-1]+(q_-p_).length)
CROWN = ALONG[-1]/2


def at(s, off, deep):
    """Place on the frame: `s` millimetres from the crown along it, positive to the right."""
    s = min(ALONG[-1],max(0,CROWN-s))
    j = min(len(ALONG)-2,max(0,bisect(ALONG,s)-1))
    t = (s-ALONG[j])/(ALONG[j+1]-ALONG[j])
    p, u, n = (a.lerp(b,t) for a,b in zip(WAYS[j],WAYS[j+1]))
    return p+u.normalized()*off+n.normalized()*deep


def bisect(values, v):
    from bisect import bisect_right
    return bisect_right(values,v)


def axes(s):
    p = at(s,0,0)
    return p, (at(s,1,0)-p).normalized(), (at(s,0,1)-p).normalized()


def fine(a, b, step=11):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def belt(section, color, places, smooth_=True):
    """Sweep a line of (out, deep) along the frame. It is seen from the side on which the frame's face lies
    when the line runs outward."""
    rows = [[at(s,off,deep) for s in places] for off,deep in section]
    n = len(places)
    for (o0,d0),(o1,d1),a,b in zip(section,section[1:],rows,rows[1:]):
        first = len(verts)
        verts.extend(tuple(p) for p in a+b)
        for i in range(n-1):
            _, u, m = axes((places[i]+places[i+1])/2)
            tile([first+i,first+i+1,first+n+i+1,first+n+i],color,smooth_,u*(d1-d0)-m*(o1-o0))


END = ALONG[-1]/2
FACE_IN, FACE_OUT = -HALF+1.6, HALF-1.6
MARGIN = 5.4 # Of metal beside the pockets.


def edges_():
    """What runs along the whole frame: its inner and outer sides, the seal and the edge of the skin."""
    whole = fine(-END,END,9)
    belt([(-HALF+1.4,60),(-HALF,56),(-HALF,1.8),(-HALF+.5,.6),(FACE_IN,0)],band,whole)
    belt([(FACE_OUT,0),(HALF-.5,.6),(HALF,1.8),(HALF,9)],band,whole)
    belt([(HALF,9),(HALF+2,6.4),(HALF+6,5.6),(HALF+9.4,7.6),(HALF+10.4,11)],seal,whole)
    belt([(HALF+10.4,11),(HALF+11,4.6),(HALF+13,3.4),(HALF+18,4),(HALF+20,8),(HALF+20,52)],skin_,whole)


def pockets(a, b, r=11):
    """A milled hollow with round corners between two places of the frame."""
    h = FACE_OUT-MARGIN
    turned_ = [r*(1-cos(pi/2*i/5)) for i in range(6)]
    inside = [a+t for t in turned_]+fine(a+r,b-r)[1:-1]+[b-t for t in turned_[::-1]]
    reach = [h-r+sqrt(max(0,r*r-(r-min(s-a,b-s,r))**2)) for s in inside]
    # The face beside it.
    for side in (-1,1):
        rows = [[at(s,side*k,0) for s,k in zip(inside,reach)],[at(s,side*FACE_OUT,0) for s in inside]]
        strip_(rows,band,inside,lambda u,n: -n)
        # The wall goes down with a small round at its foot.
        path = [(0,0),(0,DEEP-5),(-1.4,DEEP-1.6),(-4.6,DEEP)]
        rows = [[at(s,side*(k+o),d) for s,k in zip(inside,reach)] for o,d in path]
        for x,y in zip(rows,rows[1:]):
            strip_([x,y],pocket,inside,lambda u,n: u*-side-n*.3)
    rows = [[at(s,k*(q-4.6*(1 if q > 0 else -1 if q < 0 else 0)/max(k,1)),DEEP) for s,k in zip(inside,reach)] for q in (-1,-.4,.4,1)]
    for x,y in zip(rows,rows[1:]):
        strip_([x,y],pocket,inside,lambda u,n: -n)
    # Its two ends.
    for s,way_ in ((a,1),(b,-1)):
        k = h-r
        first = len(verts)
        verts.extend(tuple(p) for p in (at(s,-k,0),at(s,k,0),at(s,k,DEEP),at(s,-k,DEEP)))
        tile([first,first+1,first+2,first+3],pocket,False,(at(s+way_,0,0)-at(s,0,0)))
    chips(a,b,reach,inside)


def strip_(rows, color, places, look):
    n, first = len(places), len(verts)
    for row in rows:
        verts.extend(tuple(p) for p in row)
    for i in range(n-1):
        _, u, m = axes((places[i]+places[i+1])/2)
        tile([first+i,first+i+1,first+n+i+1,first+n+i],color,True,look(u,m))


def flake(s, off, long, wide, coat=None):
    """Sliver of bare metal on the face."""
    ends = [(-1,-.2),(-.4,-1),(.5,-.8),(1,.1),(.3,.9),(-.5,.7)]
    first = len(verts)
    verts.extend(tuple(at(s+long*a,off+wide*b,-.14)) for a,b in ends)
    tile(list(range(first,first+6)),worn if coat is None else coat,False,-axes(s)[2])


def chips(a, b, reach, inside):
    """Where boots and gloves have rubbed the enamel away: at the webs and along the inner edge."""
    for s,way_ in ((a,-1),(b,1)):
        for _ in range(dice.randint(3,9)):
            flake(s+way_*dice.uniform(.6,1.6),dice.uniform(-20,20),dice.uniform(.25,.7),dice.uniform(1,5))
    for _ in range(round((b-a)/26)):
        i = dice.randrange(1,len(inside)-1)
        side = dice.choice([-1,-1,1])
        flake(inside[i],side*(reach[i]+dice.uniform(.5,1)),dice.uniform(1.5,7),dice.uniform(.2,.5))
    for _ in range(round((b-a)/18)):
        side = dice.choice([-1,-1,-1,1])
        flake(dice.uniform(a,b),side*(FACE_OUT-dice.uniform(.2,.5)),dice.uniform(2,9),dice.uniform(.15,.5))


def web(a, b):
    """Full face between two pockets."""
    places = fine(a,b,6)
    belt([(-FACE_OUT,0),(0,0),(FACE_OUT,0)],band,places)


def mirror(title, a, b, round_=20):
    """Glass that fills a pocket, bent along the arch, in a frame of rubber."""
    h = FACE_OUT-3.4
    steps = [round_*(1-cos(pi/2*i/6)) for i in range(7)]
    inside = [a+t for t in steps]+fine(a+round_,b-round_,14)[1:-1]+[b-t for t in steps[::-1]]
    reach = [h-round_+sqrt(max(0,round_**2-(round_-min(s-a,b-s,round_))**2)) for s in inside]
    ring_ = [(s,k) for s,k in zip(inside,reach)]+[(s,-k) for s,k in zip(inside[::-1],reach[::-1])]
    n = len(ring_)
    middle_s = (a+b)/2
    def loop(grow, deep):
        out = []
        for s,k in ring_:
            t = 1-grow*2/(b-a)
            out.append(at(middle_s+(s-middle_s)*t,k*(1-grow/h),deep))
        return out
    # The face around it.
    for side in (-1,1):
        strip_([[at(s,side*k,0) for s,k in zip(inside,reach)],[at(s,side*FACE_OUT,0) for s in inside]],band,inside,lambda u,m: -m)
    loops = [loop(0,0),loop(.4,-2.4),loop(1.4,-3.4),loop(3,-3.2),loop(3.8,-2),loop(4.2,.4)]
    centre = at(middle_s,0,0)
    for j,(x,y) in enumerate(zip(loops,loops[1:])):
        first = len(verts)
        verts.extend(tuple(p) for p in x+y)
        for i in range(n):
            k = (i+1)%n
            s, off = ring_[i]
            _, u, m = axes(s)
            out = u*(1 if off > 0 else -1)*.7+(at(s,off,0)-at(middle_s,off,0)).normalized()*.3
            tile([first+i,first+k,first+n+k,first+n+i],(seal,seal,seal,lip,seal)[j],True,(out,out-m*.7,-m,-m-out,-out)[j])
    looking_glass(title,loop(4,.2),centre,TOWARD,silver)


def handle(side):
    """Bent rod from the foot of the arch to the rail."""
    a, b = 698, 872
    corners_ = [at(side*a,-4,0),at(side*a,-7,-46),at(side*(a+b)/2,-9,-66),at(side*b,-7,-46),at(side*b,-4,0)]
    path = [corners_[0]]
    for p,q,r in zip(corners_,corners_[1:],corners_[2:]):
        u, v = (p-q).normalized(), (r-q).normalized()
        d = min(24,(p-q).length*.48,(r-q).length*.48) if q != corners_[2] else 60
        path += [q+u*d*(1-t)**2+v*d*t*t for t in [i/8 for i in range(9)]]
    tube(path+[corners_[-1]],8.6,grip,18)
    for s in (a,b):
        p, u, n = axes(side*s)
        q = at(side*s,-4,.2)
        button(q,14.5,4,grip,-n,28)
        for t in (-1,1):
            button(at(side*(s+t*19),-4,0),3.4,2,steel,-n,14)


def fittings():
    """Screws, the hook under the crown and the locks on the rails."""
    for side in (-1,1):
        for s in PINS:
            p, u, n = axes(side*s)
            for off in (-20,20):
                button(at(side*s,off,0),2.2,1,steel,-n,12)
        for z in (170,-70,-300,-490):
            s = CROWN-(z-AFT)
            p, u, n = axes(side*s)
            c = at(side*s,-HALF-.4,24)
            along_ = (at(side*(s-1),0,0)-p).normalized()
            solid([[c+along_*a+n*b-u*d for a,b in ((-24,-13),(24,-13),(24,13),(-24,13))] for d in (0,2.6)],grip)
            solid([[c+along_*a+n*b-u*d for a,b in ((-14,-8),(9,-8),(15,-2),(11,6),(3,1),(-14,3))] for d in (2.6,7.4)],steel)
            for a in (-20,20):
                button(c+along_*a-u*2.6,2.2,1.2,screw,-u,12)
    y = WAIST-HIGH+HALF
    z = lean(y)
    solid([[(a,b,c) for a,b in ((-9,y-1),(9,y-1),(6,y+7),(-6,y+7))] for c in (z+14,z+26)],rim)
    rod((0,y+4,z+12),(0,y+4,z+28),2.6,steel,14)


def windscreen():
    """The fixed frame ahead of the arch, down to the sill, and what closes the corner below the bend."""
    path = [ellipse(a) for a in [-.034+(pi/2+.034)*i/70 for i in range(71)]]
    path[-1] = (0,WAIST-HIGH,lean(WAIST-HIGH))
    whole = path+[(-x,y,z) for x,y,z in path[-2::-1]]
    line_ = []
    for i,p in enumerate(whole):
        p = Vector(p)
        d = (Vector(whole[min(i+1,len(whole)-1)])-Vector(whole[max(i-1,0)])).normalized()
        u = Vector((p.x/WIDE**2,(p.y-WAIST)/HIGH**2,0))
        u = (u-d*u.dot(d)).normalized()
        line_.append((p,u,d.cross(u)))
    run = lambda off, deep: [p+u*off+n*deep for p,u,n in line_]
    skin([run(-HALF+8,40),run(-HALF+1.6,41),run(-HALF+.8,45)],seal)
    skin([run(-HALF+.8,45),run(-HALF+1,47),run(-HALF+2.4,70),run(-HALF+4,73)],band)
    skin([run(-HALF+4,73),run(-HALF+9,78),run(HALF+16,86)],seal)
    skin([run(HALF+16,86),run(HALF+16,48)],seal,True,Vector((0,-1,0)))
    places = [w[0] for w in line_]
    for i,(p,_) in enumerate(spaced(places,58,30)):
        k = min(range(len(line_)),key=lambda j: (line_[j][0]-p).length)
        _, u, n = line_[k]
        if p.y < 300:
            button(p+u*(-HALF+1.8)+n*58,2.6,1.1,steel,-u,14)
    for s in (-1,1):
        bend = [at(s*l,-HALF+.6,54) for l in fine(CORNER[0],CORNER[1],8)]
        n = len(bend)
        rest = [Vector((s*(438+6*t),268+94*min(1,t*1.7),lean(268+94*min(1,t*1.7))+46-120*max(0,t-.588)/.412)) for t in [i/(n-1) for i in range(n)]]
        skin([bend,rest],wall,False,Vector((-s,-.3,0)))
        # Deck between the rail, the foot of the windscreen and the edge of the skin.
        skin([[Vector((s*440,358,300)),Vector((s*440,358,440))],[Vector((s*540,350,300)),Vector((s*540,350,440))]],wall,False,Vector((0,-1,0)))


def nose():
    """Foot of the windscreen, the skin ahead of it and the two heads of the optical sensor."""
    whole = [(-x,y,z) for x,y,z in FOOT[:0:-1]]+FOOT
    path = smooth([Vector(p) for p in whole],4)
    tube(path,8,band,14)
    tube([p+Vector((0,-6,-4)) for p in path],3,seal,8)
    for i,(p,_) in enumerate(spaced(path,52,30)):
        button(p+Vector((-7*(1 if p.x > 0 else -1),-4,-4)),3.4,1.6,steel,Vector((-.4*(1 if p.x > 0 else -1),-1,-.3)),12)
    rows = [path]
    for out,down,ahead in ((1.06,14,30),(1.13,46,130),(1.12,96,330),(1.02,170,680),(.80,300,1200),(.55,470,1800)):
        rows.append([Vector((p.x*out+(24 if p.x > 0 else -24)*min(1,abs(p.x)/200),p.y+down+max(0,abs(p.x)-250)*.45,p.z+ahead*max(.12,(p.z-330)/575))) for p in path])
    skin(rows,skin_,True,Vector((0,-1,-.2)))
    for r in (2,3):
        tube([p+Vector((0,-.6,0)) for p in rows[r][6:-6]],1,shroud,6)
    for x,r,z in ((-70,58,1290),(78,64,1310)):
        c = Vector((x,372,z))
        rod(tuple(c+Vector((0,60,0))),tuple(c),r,skin_,40)
        dome(c,Vector((0,-1,0)),r,lens,1,40)


def probe():
    """Fixed refuelling probe at the right of the nose: a thick bent tube that reaches the height of the eyes."""
    line_ = [(560,520,1290),(548,400,1300),(536,280,1305),(522,165,1305),(505,75,1300),(478,22,1290),(436,2,1275),(404,2,1262)]
    path = smooth([Vector(p) for p in line_],8)
    n, count = len(path), 30
    rings_ = []
    for i,p in enumerate(path):
        d = (path[min(i+1,n-1)]-path[max(i-1,0)]).normalized()
        u = Vector((0,0,1))
        u = (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        r = 50-6*i/(n-1)
        rings_.append([p+(u*cos(k*tau/count)*1.08+v*sin(k*tau/count))*r for k in range(count)])
    solid(rings_,probe_,True)
    d = (path[-1]-path[-3]).normalized()
    rod(tuple(path[-1]),tuple(path[-1]+d*7),44,shroud,30)
    rod(tuple(path[-1]+d*7),tuple(path[-1]+d*24),38,lens,30,24)
    rod(tuple(path[-10]+Vector((0,-36,0))),tuple(path[-10]+Vector((0,-56,-4))),11,shroud,16,7)


def hoop():
    """Frame at the aft end of the canopy."""
    wide, high, waist = 503, 585, 335
    pts = [(wide,RAIL_Y+70)]+[(wide*cos(a),waist-high*sin(a)) for a in [pi*i/60 for i in range(61)]]+[(-wide,RAIL_Y+70)]
    def row(grow, z):
        return [Vector((x*(1+grow/wide),(y-waist)*(1+grow/high)+waist if y < waist else y,z)) for x,y in pts]
    skin([row(28,AFT+12),row(20,AFT+12),row(-22,AFT+10),row(-26,AFT+6),row(-27,AFT),row(-27,AFT-34),row(-24,AFT-40)],band)
    skin([row(-24,AFT-40),row(28,AFT-40)],band,True,Vector((0,0,-1)))
    skin([row(28,AFT-40),row(28,AFT+12)],seal)
    for i in range(3,60,4):
        x, y = pts[i]
        button(Vector((x*.985,(y-waist)*.985+waist,AFT+10.6)),4.4,1.4,steel,Vector((0,0,1)),14)
    # Blocks in which it stands on the rails.
    for s in (-1,1):
        solid([[(s*x,y,z) for x,y in ((440,318),(536,318),(536,372),(440,372))] for z in (AFT-52,AFT+4)],band)
        for z in (AFT-38,AFT-12):
            button(Vector((s*462,318,z)),5,2.4,steel,Vector((0,-1,0)),18)


def skirts():
    """Outer skin below the rails, for a look over the side."""
    for s in (-1,1):
        zs = [(CORNER[1]-START)*0+z for z in (372,300,200,60,-120,-320,AFT-40)]
        skin([[Vector((s*x,y,z)) for z in zs] for x,y in ((534,330),(560,356),(600,412),(640,520))],skin_,True,Vector((s*.5,-1,0)))


# Layout along one side, from the crown: mirror, two pockets, mirror, the pocket of the bend, the rail.
CORNER = (672, 775)
START = 775
MIRRORS = {'CROWN': (-182,182), 'RIGHT': (446,652)}
HOLLOWS = [(194,313),(323,436)]
RAIL_FROM = 884
count_ = 8
length = (END-14-RAIL_FROM)/count_
HOLLOWS += [(RAIL_FROM+length*i+5,RAIL_FROM+length*(i+1)-5) for i in range(count_)]
PINS = [188,318,441,660,732,800]

edges_()
taken = sorted([(a,b) for a,b in HOLLOWS]+[MIRRORS['RIGHT']])
last = MIRRORS['CROWN'][1]
for a,b in taken+[(END,END)]:
    for side in (-1,1):
        web(side*last,side*a)
    last = b
for a,b in HOLLOWS:
    pockets(a,b)
    pockets(-b,-a)
mirror('CROWN',*MIRRORS['CROWN'],26)
mirror('RIGHT',*MIRRORS['RIGHT'])
mirror('LEFT',-MIRRORS['RIGHT'][1],-MIRRORS['RIGHT'][0])
for side in (-1,1):
    handle(side)
fittings()
windscreen()
nose()
probe()
hoop()
skirts()
print('frame', round(END), 'mm a side; the bend starts at', round(CROWN-ALONG[47]), 'and ends at', round(CROWN-ALONG[65]))

build('Rafale canopy', 'models/interior/rafale_canopy.glb', 'Rafale_canopy', station='seat', lit=True)

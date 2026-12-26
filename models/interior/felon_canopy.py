"""Su-57 canopy bow: a tall teal arch with a black rubber lip inside, whose feet widen into the
sills; the wide mirror under its crown and the two at its sides, the control box that hangs on
its left leg, two lamps on their cables, the frame of the windscreen and the cockpit walls.

Run from repo root in Blender. The bow is drawn as it appears from the pilot's eyes: every
edge is one smooth law of level tangents (right, down), and only then gets its distance.
"""
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import lathe, casting as cast, ringed, collar, slanted, border
from canopy_kit import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'3a7783'),(rim,'4a4f51'),(screw,'8c9290'),(panel,'2e3032'),(hood,'2b2d2f'),(boot,'1f2122'),(alloy,'c0c1bb'),(yellow,'cf961f'),(black,'232527'),(red,'a3201f'),(white,'e6e9e4')]:
    recolor(coat,rgb)
casting = paint('Bow enamel', '55757b', .10, .10, .46)
wall = paint('Cockpit enamel', '506b6f', .10, .08, .52)
fitting = paint('Side panels', '557277', .10, .1, .48)
worn = paint('Machined edges', 'b9c3c2', .12, .4, .42)
steel = paint('Nickel', 'a3a7a6', .10, .55, .35)
bronze = paint('Brass', 'a8843c', .1, .5, .4)
shroud = paint('Shroud', '08090a', .02, .0, .95)
pale = paint('Knobs', 'd6d7d2', .16, .1, .4)
grey = paint('Phosphate', '6c706a', .11, .2, .5)
seal = paint('Rubber', '26282a', .08, .02, .72)
primer = paint('Primer', '8f8a6a', .05, .05, .7)
cord = paint('Braided sleeve', '3a3a38', .05, .0, .8)
lens_ = paint('Lamp glass', '6f7f7c', .0, .1, .15)
key_ = paint('Legend caps', '232527', .08, .0, .4)
trim = paint('Seat castings', '3a3d3f', .05, .3, .5)
silver = paint('Mirror', '20282c', .1, .0, .2)
dice = Random(57)

HUB = .22 # The edges are measured as angles about this point, from the crown to the foot.
ARCH = (.6069, .0216, -.2029, .2071, -.0478) # Law of the inner edge of the metal, as in canopy_kit.py.
NEAR, RAKE = 455, .3
STEPS, TURN, AFT = 150, 14, -460
bow = Bow(HUB,NEAR,RAKE,AFT,STEPS,TURN)
place, on_bow, behind = bow.place, bow.on, bow.behind


def law(d):
    """Edge that runs beside the arch; the band widens toward its feet."""
    return (ARCH[0]+d,ARCH[1]+d*.13,*ARCH[2:])


# Offset from the arch, angle where the edge leaves the bow for the sill, and its line there.
EDGES = {'glass':(-.052,110,(292,262)),'lip':(-.030,113,(292,256)),'line':(-.014,114,(293,250)),'arch':(0,115,(297,245)),'near':(.014,114.6,(303,243.6)),
    'groove':(.064,113,(338,241.4)),'step':(.070,112.8,(343,241.4)),'far':(.112,111.4,(382,238.4)),'rim':(.128,111,(396,240))}


def rubbed(a, b, c, wide=1.3, share=.4, color=None, long=(3,9), gap=(2,10)):
    """Slivers where the enamel has gone from the edge `b` between the rows `a` and `c`."""
    i = dice.randint(1,8)
    while i < len(b)-10:
        n = dice.randint(*long)
        if dice.random() < share:
            k = [0]+[dice.uniform(.3,1)*wide for _ in range(n-1)]+[0]
            m = [q*dice.uniform(.5,1.1) for q in k]
            lift = lambda p: p-p.normalized()*.22
            piece = list(zip(a[i:i+n+1],b[i:i+n+1],c[i:i+n+1]))
            if len(piece) < n+1:
                break
            skin([[lift(q+(p-q).normalized()*u) for (p,q,r),u in zip(piece,k)],[lift(q) for p,q,r in piece],
                [lift(q+(r-q).normalized()*u) for (p,q,r),u in zip(piece,m)]],worn if color is None else color,False)
        i += n+dice.randint(*gap)


def round_(p, axis, path, color, n=36):
    """Turned part: radii at distances along its axis, which points at the pilot. As with lathe(),
    the path runs from its middle or its bore over the near end and away."""
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    loft([[p+axis*h+(u*cos(i*tau/n)+v*sin(i*tau/n))*max(r,.05) for i in range(n)] for r,h in path[::-1]],color,True,False)


def slotted(x, y, z, r=3, color=None):
    """Flush screw with a dark slot."""
    lathe(x,y,[(r*1.05,z-.5),(r*1.3,z-.4),(r*1.36,z+.5)],shroud,18)
    lathe(x,y,[(.05,z-1.4),(r*.75,z-1.3),(r,z-.7),(r*1.02,z)],steel if color is None else color,20)
    box(x,y,z-1.6,r*1.6,r*.28,.3,shroud,angle=x*7+y*13)


def tog(x, y, z, lean=1, side=0):
    """Toggle in a steel nut, its brass lever swollen at the end."""
    disc(x,y,z-.8,6.4,steel,1)
    rod((x,y,z-4),(x,y,z-.6),4.8,alloy,6,5.4)
    path = ((0,1.8),(.35,1.9),(.6,2.4),(.85,3),(1.02,3),(1.12,2.4),(1.17,1.3))
    at = lambda k: (x+6*side*k,y-6*lean*k,z-4-16*k)
    for (k,r),(q,s) in zip(path,path[1:]):
        rod(at(q),at(k),s,bronze if q > .4 else worn,16,r)


def coil(points, r, turns, thick, color, n=9):
    """Coiled cable along a path."""
    path = smooth([Vector(p) for p in points],12)
    spots, m = [], turns*n
    for i in range(m+1):
        t = i/m*(len(path)-1)
        a, b = path[int(t)], path[min(int(t)+1,len(path)-1)]
        p = a.lerp(b,t-int(t))
        d = (path[min(int(t)+2,len(path)-1)]-path[max(int(t)-1,0)]).normalized()
        u = d.cross(Vector((.31,.9,.29))).normalized()
        v = d.cross(u)
        spots.append(p+(u*cos(i*tau/n)+v*sin(i*tau/n))*r)
    tube(spots,thick,color,6)


def arch(s):
    """One half of the bow and the sill behind it."""
    e = {name:flip(s,bow.edge((law(d),foot),rail)) for name,(d,foot,rail) in EDGES.items()}
    n = len(e['arch'])
    skin([behind(e['glass'],90),behind(e['glass'],24)],shroud,False)
    # Rubber lip between the windscreen and the metal: a flap and a round bead.
    skin([behind(e['glass'],24),behind(e['glass'],17),deeper(blend(e['glass'],e['lip'],.3),12),deeper(blend(e['glass'],e['lip'],.7),10),deeper(e['lip'],12),
        deeper(blend(e['lip'],e['line'],.35),14),deeper(blend(e['lip'],e['line'],.7),11),deeper(e['line'],9)],seal)
    row = [deeper(e['line'],9.4)]+[deeper(blend(e['line'],e['arch'],k),d) for k,d in ((.2,5.6),(.5,2.4),(.8,.5))]+[deeper(e['arch'],-.3)]
    row += [deeper(blend(e['arch'],e['near'],k),d) for k,d in ((.4,-.8),(1,-1.0))]
    skin(row,casting)
    rubbed(row[0],row[1],row[2],.7,.8,None,(8,30),(0,6))
    rubbed(row[3],row[4],row[5],.6,.55,None,(4,18),(2,12))
    # The broad face, a fine groove along it, and the raised outer half.
    face_ = [deeper(e['near'],-1.0),deeper(blend(e['near'],e['groove'],.5),-.4),deeper(e['groove'],0),deeper(e['groove'],2.6)]
    skin(face_[:3],casting)
    skin(face_[2:]+[deeper(e['step'],2.6)],shroud,False)
    outer = [deeper(e['step'],2.6),deeper(e['step'],-.8),deeper(blend(e['step'],e['far'],.1),-2),deeper(blend(e['step'],e['far'],.5),-2.6),deeper(e['far'],-2)]
    outer += [deeper(blend(e['far'],e['rim'],k),d) for k,d in ((.4,-1.2),(.75,.8),(1,4))]
    skin(outer,casting)
    rubbed(outer[0],outer[1],outer[2],.6,.5,None,(5,22),(1,9))
    rubbed(outer[4],outer[5],outer[6],.9,.6,None,(5,24),(1,8))
    rubbed(outer[5],outer[6],outer[7],1.2,.3,primer,(6,20),(3,14))
    skin([deeper(e['rim'],3.6),behind(blend(e['far'],e['rim'],1.1),14),behind(blend(e['far'],e['rim'],1.12),70)],seal)
    # Flush screws along both halves of the face.
    for i in range(12):
        a = 6+i*9.4
        for d,k in ((.038,0),(.092,3)):
            if (d < .05 and i%2) or a+k > 108:
                continue
            p = on_bow(s,a+k,radius(law(d),radians(a+k)))
            with seated(p-p.normalized()*(.6 if d < .05 else 2.4),(1,0,0),p):
                slotted(0,0,0,2.7)
    return e


def sill(s, e):
    """What stands on the sill: the rail with its rubber, the hooks of the canopy and their screws."""
    for z0,z1 in ((176,-150),(-162,-452)):
        solid([[(s*x,y,z) for x,y in ((352,238.6),(374,237.4),(374,232.4),(371,231),(355,232),(352,233.6))] for z in (z0,z1)],hood)
        for i in range(int((z0-z1)/46)):
            with seated((s*363,231.6,z0-22-i*46),(1,0,0),(0,1,0)):
                slotted(0,0,0,2.6)
    for i in range(8):
        with seated((s*320,242.2,186-i*78),(1,0,0),(0,1,0)):
            slotted(0,0,.2,3)
    for z in (232,-60):
        # Hook: two steel cheeks on a plate, the bolt between them and its spring.
        with seated((s*330,241.6 if z < 200 else 243,z),(1,0,0),(0,1,-.02)):
            cast(ringed(0,0,40,62,7,4),-3,6,fitting,1)
            for x in (-14,14):
                for y in (-25,25):
                    slotted(x,y,-3,2.7)
            cast(ringed(0,0,17,40,3,3),-3.6,2,shroud,.2)
            for x in (-7.4,7.4):
                solid([[(x+w,y,d) for y,d in ((-17,-3),(-15,-13),(-8,-18),(0,-17),(5,-9),(16,-8),(17,-3))] for w in (-1.7,1.7)],steel)
            rod((-10.4,-9,-12),(10.4,-9,-12),3.2,alloy,18)
            rod((-7,9,-6),(7,9,-6),4,bronze,18)
            for k in range(6):
                rod((-5+k*2,9,-6),(-4+k*2,9,-6),5,steel,14)


def windscreen(s):
    """Frame of the windscreen from the foot of the bow to the panel, and the cheek below the foot."""
    stations = (420,452,490,550,625,700,800)
    top = [(.800,.505),(.742,.472),(.695,.469),(.658,.466),(.631,.455),(.600,.432),(.545,.395)]
    low = [(.785,.600),(.714,.556),(.675,.518),(.643,.494),(.614,.474),(.588,.458),(.548,.436)]
    rows = [[Vector((s*x*z,y*z,z)) for (x,y),z in zip(row,stations)] for row in (top,low)]
    floor_ = [(s*x,y) for x,y in ((335,262),(352,285),(380,300),(413,318),(447,337),(470,350),(480,360))]
    under = [[Vector((x,y,z)) for (x,y),z in zip(floor_,stations)]]+[[Vector((s*480,y,z)) for z in stations] for y in (470,660)]
    band = [deeper(rows[0],14),deeper(rows[0],1.4),deeper(blend(*rows,.05),-.2),deeper(blend(*rows,.14),-1.8),deeper(blend(*rows,.84),-1.8),deeper(blend(*rows,.95),-.4),rows[1]]
    skin(band[:2],seal,False)
    skin(band[1:],casting)
    skin([rows[1],*under],wall,False)
    tube(rows[1],1.4,wall,8)
    for p,way_ in spaced(blend(*rows,.5)[1:],40,24):
        with seated(p-p.normalized()*2.4,way_,p):
            slotted(0,0,0,2.8)


def walls(s, e):
    foot = [p for p in behind(e['glass'],24)[STEPS-26:] if p.z < 425]
    skin([foot]+[[Vector((p.x+(s*x-p.x)*k,p.y+(y-p.y)*k,p.z)) for p in foot] for x,y,k in ((302,288,.34),(302,288,.7),(302,288,1),(313,304,1))],casting)
    places = (440,340,250,170,100,0,-100,-200,-300,AFT)
    profile = [(300,280),(312,302),(420,336),(486,372),(490,480),(490,640)]
    skin([[Vector((s*x,y,z)) for z in places] for x,y in profile],wall,False)
    for z in (232,92,-60,-220,-380):
        outline = [(x-4,y+5) if i else (x+2,y+8) for i,(x,y) in enumerate(profile[:5])]
        solid([[Vector((s*x,y,z+d)) for x,y in outline+[(496,480),(492,368),(424,330),(316,296)]] for d in (-5,5)],wall)
    for i in range(24):
        dome(Vector((s*481.4,382,400-i*36)),Vector((-s,-.1,0)),2.8,fitting,.5,10)
    # What closes the sill on the outside.
    out = e['rim'][STEPS+7:]
    skin([out]+[[p+Vector((s*x,y,0)) for p in out] for x,y in ((26,30),(76,98),(106,186))],seal,False,Vector((s,-1,0)))
    # Bundle of corrugated hoses under the sill, with their steel couplings and clips.
    for k,(x,y,r,color) in enumerate(((338,322,8.4,seal),(356,331,6.4,cord),(374,337,8,seal),(448,370,5,steel))):
        path = [Vector((s*(x+3*sin(z*.013+k)),y+2*sin(z*.021+k*2),z)) for z in range(430,AFT-1,-30)]
        if color == steel:
            tube(path,r*.7,steel,12)
            continue
        rows, m = [], 0
        fine = smooth(path,7)
        for i,p in enumerate(fine):
            q = r*(1 if i%2 else .84)
            rows.append([p+Vector((s*cos(j*tau/14),sin(j*tau/14),0))*q for j in range(14)])
        solid(rows,color,True)
        for z in (330-k*50,60+k*24,-190-k*40):
            p = min(fine,key=lambda q: abs(q.z-z))
            for a,b,w in ((-24,-14,1.3),(-14,8,1.12),(8,16,1.36)):
                rod((p.x,p.y,z+a),(p.x,p.y,z+b),r*w,steel if w > 1.2 else fitting,18)
    for z in (380,180,-20,-240,-400):
        solid([[(s*x,y,z+d) for x,y in ((324,306),(386,326),(392,340),(380,352),(330,336),(322,318))] for d in (-5,5)],trim)
        with seated((s*354,315.4,z),(0,0,1),(s*.3,.95,0)):
            slotted(0,0,0,2.6)
    tube([Vector((s*474,560,440)),Vector((s*474,560,100)),Vector((s*474,556,-200)),Vector((s*474,556,AFT))],7,fitting,16)


def lamp_(s):
    """Lamp on its joint at the foot of the bow, with a coiled cable."""
    base = Vector((s*318,196,384))
    axis = Vector((-s*.72,.42,.10)).normalized() # Toward the panel and the knees.
    lens = base+Vector((-s*20,4,4))
    round_(lens,-axis,[(.05,40),(10,39.4),(15.6,37),(18,33),(18,20)],casting)
    round_(lens,axis,[(18,-22),(18,4),(18.8,5),(18.8,12),(18,13),(18,16)][::-1],casting,44)
    round_(lens,axis,[(15.4,27),(16.4,30.6),(18.6,30.6),(19.2,29),(19.2,16)],boot,40)
    round_(lens,axis,[(.05,27),(15.8,26.4)],lens_,36)
    u = axis.orthogonal().normalized()
    for i in range(32):
        p = lens+(u*cos(i*tau/32)+axis.cross(u)*sin(i*tau/32))*19.2
        rod(p+axis*17,p+axis*29,1.2,rim,6)
    # Joint with its two round cheeks and the clamp on the bow.
    joint = lens-axis*14+Vector((s*8,-22,2))
    for w in (-10,10):
        button(joint+Vector((0,0,w)),11,4 if w > 0 else 5,fitting,Vector((0,0,1 if w > 0 else -1)),26)
        button(joint+Vector((0,0,w*1.5)),3.4,1.6,steel,Vector((0,0,1 if w > 0 else -1)),14)
    rod(joint+Vector((0,0,-10)),joint+Vector((0,0,10)),10,casting,26)
    tube([joint+Vector((0,6,0)),lens-axis*14],7,fitting,18)
    tube([joint,joint+Vector((s*16,-8,8)),joint+Vector((s*30,-12,14))],8,fitting,18)
    with seated(joint+Vector((s*24,-10,2)),(0,1,0),(s*.8,.1,.6)):
        cast(ringed(0,0,34,24,5,4),-3,10,fitting,1.2)
        for y in (-11,11):
            slotted(y,0,-3,2.6)
    back = lens-axis*40
    coil([back,back+Vector((s*7,-13,-10)),back+Vector((s*8,-4,-24)),back+Vector((s*3,28,-30)),back+Vector((s*-3,64,-26))],6.6,15,1.9,cord)


def hanging():
    """Control box on the left leg of the bow: digit keys, a selector and toggles."""
    p = on_bow(-1,83,radius(law(.052),radians(83)))
    p = p*(1-50/p.length) # Its face stands nearer than the bow.
    first = len(verts)
    with seated(p,(.80,-.16,.58),(-.56,.10,.82)):
        outline = [(-46,-64),(38,-64),(50,-50),(50,38),(32,66),(-40,66),(-52,52),(-52,-52)]
        loft([[(x*k,y*k,z) for x,y in outline] for z,k in ((0,.965),(1.4,.99),(3,1),(40,1),(47,.97))],fitting)
        inner = [(x*.93,y*.94) for x,y in outline]
        cast(inner,-1.6,3,casting,.8)
        border(inner,-1.8,shroud,.6)
        for x,y in ((-41,-56),(34,-56),(-46,48),(42,34),(30,55),(-36,56)):
            slotted(x,y,-1.6,2.7)
        # Digit switches in a black window.
        collar(ringed(2,-33,58,32,3,3),ringed(2,-33,50,24,2,3),-4,-1,trim,shroud,2)
        for r in range(2):
            for c in range(3):
                cast(ringed(-14+c*16,-39+r*12,13.6,10,1,2),-3.4,3,key_,.7)
                label(-14+c*16,-39+r*12,-3.5,str(r*3+c+1),4.6,white)
        label(2,-55,-1.6,'КОД СВЯЗИ',5,white)
        # Selector with its scale.
        for i,word in enumerate(('ОТКЛ','УКВ','КВ','СПУ')):
            u, v = way(-75+i*50)
            line(-22+u*15,14+v*15,-22+u*18,14+v*18,-1.8,white,.8)
            label(-22+u*24,14+v*22,-1.6,word,4,white)
        lathe(-22,14,[(9.6,-6),(11.6,-5),(12.6,-2)],boot,30)
        bar = [(-22+a*cos(.6)-b*sin(.6),14+a*sin(.6)+b*cos(.6)) for a,b in ((-11,-4),(9,-5),(13,0),(9,5),(-11,4))]
        solid([[(*q,-2) for q in bar],[(*q,-15) for q in bar],[((q[0]+22)*.86-22,(q[1]-14)*.86+14,-17) for q in bar]],black)
        tog(24,2,-1.6,1)
        tog(24,30,-1.6,-1)
        label(24,-13,-1.6,'ШЛЕМ',4.3,white)
        label(24,45,-1.6,'МИК',4.3,white)
        lathe(-22,46,[(.05,-6),(4,-5.6),(5.4,-3.6),(7,-3.2),(7.4,-1.6)],pale,24)
        label(-2,48,-1.6,'ВЫЗОВ',4.3,white)
    for i in range(first,len(verts)):
        verts[i] = tuple(p+(Vector(verts[i])-p)*.8)
    # Its bracket and the bound cable down to the sill.
    a = on_bow(-1,79,radius(law(.05),radians(79)),2)
    b = on_bow(-1,88,radius(law(.05),radians(88)),2)
    for q in (a,b):
        tube([q,q.lerp(p,.6)],8,fitting,16)
    rope = [p+Vector((-16,40,30)),p+Vector((-22,66,26)),Vector((-352,170,372)),Vector((-352,240,352))]
    path = smooth(rope,8)
    tube(path,6.4,cord,14)
    for q in path[2:-2:5]:
        tube([q-Vector((0,2.4,0)),q+Vector((0,2.4,0))],7.4,trim,14)


def signal():
    """Teal box with the yellow button and the dimmer, on the left sill before the bow."""
    with seated((-352,214,470),(.86,0,.5),(-.5,.10,.86)):
        solid([[(x,y,z) for x,y in ((-34,-22),(30,-22),(36,-14),(36,22),(-34,22))] for z in (0,52)],fitting)
        cast(ringed(1,0,62,37,3,3),-1.4,3,casting,.7)
        lathe(-18,-6,[(.05,-9),(6.4,-8.4),(8.6,-6),(9.4,-2),(9.6,0)],yellow,30)
        lathe(-18,-6,[(9.8,-3),(11.6,-2.6),(12,-1)],steel,30)
        label(12,-11,-1.4,'ОТКРЫТО',4,white)
        label(12,0,-1.4,'ФОНАРЬ',4,white)
        label(12,11,-1.4,'ЗАКРЫТО',4,white)
        for x,y in ((-27,14),(30,14)):
            slotted(x,y,-1.4,2.2)
    axis = Vector((.80,.10,-.58)).normalized()
    p = Vector((-318,226,438))
    round_(p,axis,[(13,18),(15.4,18.6),(17.4,18),(18,16),(18,-20)],fitting,40)
    round_(p,axis,[(13,18),(12.4,8),(12,-6)],shroud,34)


def mirrors():
    """Wide mirror with cut corners under the crown, and one on each leg of the bow."""
    half = [(0,-.304),(.12,-.305),(.196,-.307),(.226,-.324),(.236,-.348),(.228,-.376),(.206,-.392),(.11,-.398)]
    framed_mirror('CROWN',[place(-x,y) for x,y in half[:0:-1]]+[place(x,y) for x,y in half]+[place(0,-.400)],30,boot,casting,silver,3)
    # Brow over it, and its two arms.
    rows = []
    for y,lift in ((-.396,-34),(-.408,-36),(-.420,-30),(-.426,2)):
        rows.append([place(x,y+.05*x*x,-lift) for x in (-.232,-.12,0,.12,.232)])
    skin(rows,hood,True,None)
    for x in (-.075,.075):
        rod(place(x,-.385,14),place(x,-.405,-6),6,fitting,20)
        button(place(x,-.413,33),4,2,steel,-place(x,-.413).normalized(),18)
    for s in (-1,1):
        r = lambda a, d: radius(law(d),radians(a))
        outline = [on_bow(s,a,r(a,.022)) for a in (41,45,49,53,57)]+[on_bow(s,59.4,r(59,.036))]
        outline += [on_bow(s,59.8,r(59,.120)),on_bow(s,57.6,r(57,.142))]+[on_bow(s,a,r(a,.146)) for a in (53,49,45)]+[on_bow(s,40.6,r(41,.138)),on_bow(s,38.8,r(39,.118)),on_bow(s,39,r(39,.036))]
        outline = outline[8:]+outline[:8] # Begins on its outer edge, which bulges.
        framed_mirror('RIGHT' if s > 0 else 'LEFT',outline,24,boot,casting,silver,2.8)
        for a in (44.5,54):
            rod(on_bow(s,a,r(a,.084),10),on_bow(s,a,r(a,.084),-4),5.4,fitting,18)


for side in (-1,1):
    edges = arch(side)
    sill(side,edges)
    windscreen(side)
    walls(side,edges)
    lamp_(side)
hanging()
signal()
mirrors()

build('Felon canopy','models/interior/felon_canopy.glb','Felon_canopy',station='seat',lit=True)

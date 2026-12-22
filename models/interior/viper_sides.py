"""Bake the F-16 side consoles. Dimensions are mm from pilot eye, Y forward."""
from contextlib import contextmanager
from math import atan, cos, sin, tau
from pathlib import Path

import sys
import bpy
from mathutils import Matrix, Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from viper_finish import bake, export

vertices, faces, surfaces, palette = [], [], [], []
moving = []  # Parts that Godot turns: name, frame, first face, end face.
frame = Matrix.Identity(4)


def paint(name, rgb, metal=.16, rough=.53, light=.1):
    mat = bpy.data.materials.new(name)
    inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    inputs['Base Color'].default_value = inputs['Emission Color'].default_value = color
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    inputs['Emission Strength'].default_value = light
    palette.append(mat)
    return len(palette)-1


shell = paint('Cockpit enamel', '747d87', .16, .77)
rail = paint('Anodized sill', '40454d', .32, .68)
rim = paint('Phosphate', '555c66', .38, .68)
plate = paint('Console', '30343b', .09, .83)
rubber = paint('Rubber', '13151a', .04, .8)
glass = paint('Smoked glass', '0a1216', .11, .65)
nickel = paint('Nickel', 'd4cfc5', .62, .31)
grip = paint('Molded resin', '343638', .04, .74)
ivory = paint('Knobs', 'c5c6cb', .08, .68)
ink = paint('Stencils', 'f1f0df', light=.37)
safety = paint('Rescue', 'ffc439', light=.2)
amber = paint('Cautions', 'c59953', light=.2)
red = paint('Guards', 'cb1921')
lamp = paint('Green filter', '0c663b', light=.52)
led = paint('Gear locked', '72ffa0', light=1.6)


# Captions that light up in flight; the rest of the matrix is decoration.
lamps = {title: paint('Lamp '+title,'c59953',light=.2) for title in ('FLCS','ENGINE','OVERHEAT','FUEL LOW','EQUIP')}


@contextmanager
def local(x, y, z, angle=0, axis='Z'):
    global frame
    base = frame
    frame = frame @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(angle, 4, axis)
    yield
    frame = base


def face(indices, mat, smooth=False):
    faces.append(tuple(indices))
    surfaces.append((mat, smooth))


def loft(sections, mat, smooth=True):
    start, n = len(vertices), len(sections[0])
    face(reversed(range(start, start+n)), mat)
    for k, ring in enumerate(sections):
        off = len(vertices)
        vertices.extend(frame @ Vector(p) for p in ring)
        if k:
            for i in range(n):
                p, q = off+i, off+(i+1) % n
                face((p-n, q-n, q, p), mat, smooth)
    face(range(off, off+n), mat)


def oval(x, y, z, a, b, n=16, power=1):
    def curve(t):
        return abs(t)**power * (-1 if t < 0 else 1)
    return [(x+a*curve(cos(i*tau/n)), y+b*curve(sin(i*tau/n)), z) for i in range(n)]


def box(x, y, z, w, h, depth, mat, r=0):
    a, b = w/2, h/2
    pts = [(-a,-b),(a,-b),(a,b),(-a,b)]
    if r:
        pts = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    loft([[(x+u,y+v,d) for u,v in pts] for d in (z-depth,z)], mat, False)


def rod(a, b, r, mat, n=12, end=None):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()
    v = axis.normalized().cross(u)
    ring = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([[Vector(p)+d*q for q in ring] for p,d in [(a,r),(b,end or r)]], mat, n>6)


def disk(x, y, z, r, depth, mat, n=16):
    loft([oval(x,y,d,r,r,n) for d in (z-depth,z)], mat, n>6)


# Single-stroke engraved lettering on a 3 x 5 grid, shared by gauges and placards.
letters = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./+", [
    "MDBFO GI", "MABFHLOM GH", "CBDJNO", "MABFLNM", "CAMO GI", "CAM GI",
    "CBDJNOLIH", "AM CO GI", "AC BN MO", "AC CLNJ", "AM GC GO", "AMO",
    "MAHCO", "MAOC", "BFLNJDB", "MABFIG", "BFLNJDB HO", "MABFIG HO",
    "CBDGILNM", "AC BN", "AJNLC", "ANC", "AMHOC", "AO CM", "AHC HN", "ACMO",
    "BFLNJDB JC", "DBN MO", "DBFIGMO", "ACOM GI", "AGI CO", "CAGILNM",
    "CBDJNLIG", "ACN", "BFIGDB GJNLI", "IGDBFLNM", "GI", "KN", "MC", "GI EK"]))


def stroke(x, y, u, v, z, width, mat):
    a, b = Vector((x,y,z)), Vector((u,v,z))
    d = (b-a).normalized() * (width/2)
    n = Vector((-d.y,d.x,0))
    i = len(vertices)
    vertices.extend(frame @ p for p in (a-d-n, b+d-n, b+d+n, a-d+n))
    face(range(i, i+4), mat)


def text(x, y, z, label, size=4.5, mat=ink):
    for i, char in enumerate(label):
        cx = x+(i-(len(label)-1)/2)*size*.79
        for line in letters.get(char,'').split():
            last = None
            for point in line:
                j,k = divmod(ord(point)-65,3)
                pt = cx+(k-1)*size*.25, y+(2-j)*size*.25
                if last:
                    stroke(*last,*pt,z,size*.127,mat)
                last = pt


def screw(x, y, z):
    disk(x,y,z+.35,4,1,rubber,10)
    disk(x,y,z+1,3.2,1,rim,10)
    with local(x,y,z+1.15,(x+y)*.46):
        stroke(-2,0,2,0,0,.8,rubber)
        stroke(0,-2,0,2,0,.8,rubber)


def panel(x, y, w, h, title=''):
    box(x,y,5,w,h,7,rubber,4)
    box(x,y,6,w-2,h-2,2,plate,3)
    for a in (-1,1):
        for b in (-1,1):
            screw(x+a*(w/2-6),y+b*(h/2-6),6)
    if title:
        text(x,y+h/2-8,6.35,title)
        stroke(x-w/2+3,y+h/2-14,x+w/2-3,y+h/2-14,6.3,.7,ink)


def lever(x, y, z, lean):
    rod((x,y,z+9),(x,y+lean,z+27),1.8,nickel,8,2.4)
    loft([oval(x,y+lean,z+h,r,r,10) for h,r in ((24,2.6),(26,4),(29,4),(31,2))], nickel)


def toggle(x, y, title, direction=1, guard=False, live=None):
    # A live lever is its own node, drawn upright; Godot leans it either way.
    text(x,y+15,6.4,title,3.8)
    text(x,y-13,6.4,'OFF',3.3)
    disk(x,y,7,6,2,rubber)
    disk(x,y,9,5,2,nickel,6)
    disk(x,y,10,3.8,2,rubber,8)
    if live:
        with part('Switch '+live,x,y,9):
            lever(0,0,-9,0)
    else:
        lever(x,y,0,direction*5)
    if guard:
        for i in (-8,8):
            box(x+i,y,17,4,20,11,red,1)
        box(x,y-10,23,20,7,16,red,1.5)


def knob(x, y, title, angle=0, r=10, mat=ivory, live=None):
    text(x,y+r+7,6.4,title,4)
    for i in range(-4,5):
        with local(x,y,6.45,.53*i):
            stroke(0,r+1,0,r+3,0,1,ink)
    disk(x,y,8,r+1,3,rubber)
    with part('Switch '+live,x,y,18) if live else local(x,y,18,angle):
        disk(0,0,0,r,10,mat,20)
        box(0,0,6,r,1.96*r,7,mat,2)
        box(0,2,6.4,1.6,r,1,plate if mat==ivory else ink)


def caution(x,y,size):
    box(x,y,7,size,size,2,safety)
    for k in range(-2,3):
        q = k*size*.34
        a, b = -size/2+1, size/2-1
        stroke(x+a+max(q,0),y+a-min(q,0),x+b+min(q,0),y+b-max(q,0),7.4,2.6,rubber)


@contextmanager
def part(name, x=0, y=0, z=0):
    # Frames keep the local Z axis as the pivot; positions convert to metres.
    first = len(faces)
    with local(x,y,z):
        pivot = frame.copy()
        yield
    moving.append((name,pivot,first,len(faces)))


def needle(name, x, y, r):
    with part('Needle '+name,x,y,7.3):
        stroke(0,-5,0,r-4,0,1.2,ink)
        stroke(0,0,0,r*.58,.15,3,ink)


def clock(x,y,r):
    disk(x,y,4,r+2,6,rim,40)
    disk(x,y,6,r,3,rubber,40)
    disk(x,y,6.35,r-2,1,glass,40)
    for i in range(60):
        with local(x,y,6.7,-i*tau/60):
            stroke(0,r-4,0,r-(8 if i%5==0 else 5.5),0,1 if i%5==0 else .6,ink)
    for i in range(12):
        a = -i*tau/12
        text(x-sin(a)*(r-11.5),y+cos(a)*(r-11.5),6.8,str(i or 12),3.6)
    with part('Needle HOUR',x,y,7.2):
        stroke(0,-3,0,r*.48,0,2.6,ink)
    with part('Needle MINUTE',x,y,7.5):
        stroke(0,-4,0,r*.76,0,1.7,ink)
    with part('Needle SECOND',x,y,7.8):
        stroke(0,-7,0,r*.8,0,.7,safety)
    disk(x,y,9,2.6,2,rim)


def gauge(x,y,r,name,step,angle):
    disk(x,y,4,r+2,6,rim,40)
    disk(x,y,6,r,3,rubber,40)
    disk(x,y,6.35,r-2,1,glass,40)
    for i in range(41):
        a = 2.26-i*.113
        with local(x,y,6.7,a):
            stroke(0,r-4,0,r-(8 if i%5==0 else 5.5),0,1 if i%5==0 else .6,ink)
        if i%5==0:
            text(x-sin(a)*(r-11),y+cos(a)*(r-11),6.8,str(i//5*step),3.4)
    text(x,y-r*.38,6.8,name,r*.106)
    if angle is None:
        needle(name,x,y,r)
    else:
        with local(x,y,7.3,angle):
            stroke(0,-5,0,r-4,0,1.2,ink)
            stroke(0,0,0,r*.58,.15,3,ink)
    disk(x,y,16.3,3.3,2,rim)


# Sidewall skins, structural channel, weatherstrips, bolted sills and grab bars.
for s in (-1,1):
    # Taper around the pilot's knees, not across the whole MFD. Both
    # consoles terminate under the outer instrument posts, at unequal heights.
    rise = 98 if s < 0 else 49
    deck = -684 + rise
    stations = [(-460,225,-684),(380,225,-684),(740,332,deck),(967,332,deck)]
    sections = []
    for y,x,z in stations:
        sections.append([(s*u,y,v) for u,v in [(x,-921),(x,z),(501,z),(501,-921)][::s]])
    loft(sections,plate,False)
    rod((s*225,380,-684),(s*332,740,deck),4,rim)
    # Molded shoulders fill the corners behind the glareshield.
    box(s*455,870,-370,110,188,270,rubber,8)
    box(s*478,722,-512,42,115,10,rim,8)
    box(s*478,722,-510,39,111,5,shell,7)
    wall_start = len(vertices)
    box(s*511,225,-189,35,1450,735,shell)
    box(s*492,225,-181,47,1450,102,rail)
    box(s*488,225,-278,44,1450,8,rubber)
    box(s*487,225,-178,44,1450,6,rim)
    for x,r,mat in [(474,6,rubber),(487,7,rail),(508,9,rubber)]:
        rod((s*x,-500,-177),(s*x,950,-177),r,mat)
    for i in range(22):
        y = -465+i*66
        rod((s*470,y,-204),(s*466,y,-204),10,rubber)
        rod((s*466,y,-204),(s*459,y,-204),9,rim,6)
        rod((s*459,y,-204),(s*458,y,-204),6,rail)
        disk(s*497,y,-176,4,4,nickel,6)
    for y in range(-420,930,195):
        box(s*490,y,-280,15,28,296,rim,3)
        box(s*487,y,-294,15,19,270,shell,3)
        for z in (-320,-445):
            rod((s*482,y,z),(s*477,y,z),6,rim,6)
    for z in (-385,-401):
        rod((s*474,-460,z),(s*474,800,z),7,rubber)
    for y in (-186,80,330,600):
        box(s*479,y,-372,27,19,44,rail,3)
    path = [(s*x,y,-257) for x,y in [(470,150),(434,164),(420,181),(420,650),(434,665),(470,677)]]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        rod(a,b,11,rail,20)
        if i:
            rod((a[0],a[1],-265),(a[0],a[1],-249),11,rail,20)
    for y in (150,677):
        rod((s*473,y,-257),(s*457,y,-257),17,plate)
    # Scan sections show a nearly level sill about 400 mm below the eye.
    # Only the instrument trays incline sharply.
    for p in vertices[wall_start:]:
        p.z -= 195 + (p.y+500)*.026
        p.y = -500+(p.y+500)*.887
    box(s*233,-33,-677,10,826,9,rim,3)
    for i in range(10):
        screw(s*233,-395+i*80,-677)

# Sloping auxiliary instrument bays. Local longitudinal range: 0 to 364.
# Preserve round gauges on the upper right ledge. The lower warning
# matrix sits on a narrower face than the rectangular aft switch banks.
@contextmanager
def inclined_bay(rise):
    start, first = len(vertices), len(moving)
    yield
    pivots = [entry[1].translation for entry in moving[first:]]
    for point in vertices[start:]+pivots:
        x, y, z = point
        inset = 107*min(1, max(0,y/360))
        point.x = (1 if x>0 else -1)*(abs(x)+(500-abs(x))*inset/275)
        point.y = 380+y
        point.z = -684+rise*y/360+z
    for entry, pivot in zip(moving[first:], pivots):
        entry[1].translation = pivot

with local(0,380,-684,atan(49/360),'X'):
    gauge(449,311,35,'FUEL',1,None)
    with local(83,0,0):
        panel(286,311,78,84)
        box(286,311,14,72,72,9,rubber,8)
        box(286,311,15,62,43,2,glass,8)
        text(286,314,15.4,'33   N   3',6)
        for i in range(-9,10):
            stroke(286+i*3,300,286+i*3,304 if i%3 else 307,15.5,.9,ink)
        stroke(286,299,286,328,16,1.3,ink)
    gauge(445,218,19,'A',1,None)
    gauge(462,174,19,'B',1,None)
    gauge(443,115,31,'OXYGEN',2,.91)
    gauge(447,43,30,'EPU FUEL',10,-1.82)
    panel(368,47,73,73)
    with local(368,47,6):
        gauge(0,0,32,'CABIN',5,1.74)
    panel(287,47,73,73)
    with local(287,47,6):
        clock(0,0,32)

with inclined_bay(49):
    panel(310,238,140,45)
    box(310,238,9,131,36,4,rubber,3)
    box(310,238,10,125,30,1,glass,2)
    box(425,248,5,71,22,6,plate,3)
    text(425,248,5.4,'HYD PRESS',5)
    panel(306,151,134,116)
    for j,row in enumerate([
        'FLCS|ENGINE|AVIONICS|SEAT','ELEC SYS|SEC|EQUIP|NWS','PROBE|FUEL|RADAR|SKID',
        'ADC|ICING|IFF|HOOK','STORES|OVERHEAT|NUCLEAR|OXY LOW','ATF|EEC|---|CABIN',
        'FWD LOW|BUC|---|---','FUEL LOW|---|---|---']):
        for i,title in enumerate(row.split('|')):
            x, y = 261+i*30, 196.5-j*13
            box(x,y,8,29,12,2,rubber,1)
            text(x,y,8.35,title,3.8,lamps.get(title,amber))

with inclined_bay(98):
    panel(-354,264,238,182)
    caution(-404,299,46)
    text(-404,335,6.45,'EMER STORES',5)
    text(-404,326,6.45,'JETTISON',5)
    disk(-404,299,11,17,5,rubber)
    disk(-404,299,13,12,3,rim)
    disk(-404,299,15,8,2,nickel)
    caution(-264,324,26)
    toggle(-264,305,'HOOK')
    box(-264,310,35,12,15,13,amber,3)
    text(-264,281,6.5,'ON')
    for s in (-1,1):
        outline = [(0,347),(9,321),(10,310),(33,290),(33,286),(10,286),
                   (10,274),(20,265),(20,261),(0,261)]
        for (x,y),(u,v) in zip(outline,outline[1:]):
            stroke(-332+s*x,y,-332+s*u,v,6.4,.84,ink)
    for i,c in enumerate('WHEELS'):
        text(-332,313-i*8,6.4,c)
    for x,y in [(-332,329),(-350,303),(-314,303)]:
        disk(x,y,9,8,3,rubber)
        disk(x,y,10,6,2,lamp)
        disk(x,y,11,4.4,1,led)
    toggle(-443,237,'PARKING',live='BRAKE')  # Outboard, clear of the gear handle.
    for x,title in [(-400,'BRAKES'),(-355,'GND JETT')]:
        toggle(x,237,title)
    toggle(-443,193,'STORES')
    toggle(-354,193,'LANDING')
    box(-354,198,33,23,7,10,nickel,2)
    text(-400,206,6.5,'HORN')
    disk(-400,193,12,6,6,ivory)
    caution(-305,202,36)
    disk(-305,202,10,14,4,rubber)
    disk(-305,202,20,10,10,safety)
    text(-305,230,6.45,'DN LOCK')
    # Gear selector: tracked linkage, pivot, rubber tire and hub.
    box(-260,225,8,30,89,3,rubber,5)
    box(-260,225,9,15,80,2,glass,3)
    box(-260,209,59,12,26,54,rail,3)
    rod((-260,209,51),(-329,209,72),8,rim,8)
    rod((-329,209,57),(-329,209,94),9,nickel)
    with local(-329,209,91,tau/4,'Y'):
        loft([oval(0,0,z,r,r,28) for z,r in [(-13,19),(-11,25),(-6,27),(6,27),(11,25),(13,19)]],rubber)
        for z in (-12,15):
            disk(0,0,z,12,3,rim)

    panel(-321,85,170,165)
    box(-321,148,7,144,15,1,glass,2)
    text(-321,148,7.4,'STATUS   GO     DISPENSE   RDY',5,led)
    box(-312,130,7,121,13,1,glass,2)
    with part('Screen CMDS',-312,130,7.5):
        face(range(len(vertices),len(vertices)+4),glass)
        vertices.extend(frame @ Vector((x,y,0)) for x,y in ((-59,-6),(59,-6),(59,6),(-59,6)))
    text(-389,131,6.4,'CMDS',5)
    for j,label in enumerate(('RWR','01','02','CHAFF','FLARE')):
        toggle(-387+j*32,101,label,-1 if j in (1,2) else 1)
    toggle(-387,61,'JMR')
    toggle(-387,22,'MWS')
    toggle(-351,61,'JETT')
    knob(-311,59,'PROG',.7)
    knob(-264,59,'MODE',-.33)
    stroke(-366,38,-245,38,6.45,1,ink)
    text(-297,25,6.45,'STANDBY GAIN')
    panel(-446,64,69,123,'THREAT WARN')
    for i,label in enumerate(('SEARCH','ACT','LOW','PWR')):
        x,y = -461+i%2*30,93-i//2*30
        box(x,y,10,28,27,5,rubber,1)
        text(x,y,10.45,label,4,lamp)
    for x in (-461,-431):
        disk(x,29,15,8,10,rim)
    box(-446,150,9,26,26,11,rubber)
    for i in range(9):
        disk(-453+i%3*7,143+i//3*7,9.5,1.4,1,nickel,8)


# Equipment on the horizontal trays.
with local(0,0,-684):
    panel(-307,284,136,182,'UHF')
    box(-331,332,7,74,40,2,ink,1)
    for j in range(6):
        text(-331,347-j*6,7.4,f'{j+1}  {284+j*6}.00   {j+7}  {336+j*5}.50',3.65,plate)
    box(-275,329,8,24,16,2,glass)
    text(-275,329,8.45,'15',8,led)
    text(-275,345,6.3,'CHAN')
    box(-307,299,8,81,18,3,glass,2)
    text(-307,299,8.4,'340.150',10,led)
    for i in range(5):
        knob(-355+i*24,269,'',i*.66,7,rim)
    knob(-351,221,'MAIN',.3)
    knob(-262,221,'PRESET',-.25)
    toggle(-306,221,'SQUELCH')
    panel(-413,335,73,80,'MANUAL PITCH')
    toggle(-413,328,'OVRD')
    for y in (307,353):
        for x in (-431,-395):
            rod((x,y,6),(x,y,20),2,nickel)
        rod((-431,y,20),(-395,y,20),2,nickel)

    panel(-413,159,73,268,'JET FUEL')
    for i,label in enumerate(['START','ENG CONT','AB RESET','MAX PWR','ENG DATA']):
        toggle(-409,247-i*49,label,1 if i%2 else -1,i==1,None if i else 'START')
    panel(-307,125,136,134,'AUDIO 1')
    for i,title in enumerate(('COMM 1','COMM 2','VOICE','MSL','UHF','VHF','TF','THREAT')):
        knob(-354+i%4*31,145-i//4*56,title,i*.77,8)
    panel(-307,26,136,62)
    for i,title in enumerate(('INTERCOM','TACAN','ILS')):
        knob(-355+i*34,19,title,i*2.7,8)
    toggle(-258,22,'MIC')
    panel(-307,-56,136,99,'ECM')
    toggle(-353,-56,'XMIT')
    for i,title in enumerate(('1','2','3','4','5','6','FRM','SPL')):
        x,y = -322+i%4*21,-46-i//4*24
        box(x,y,9,20,23,4,rim)
        box(x,y,11,17,20,2,rubber)
        text(x,y,11.4,title,4)
    panel(-415,-41,77,127,'ELEC')
    toggle(-415,-17,'MAIN PWR',live='BATT')
    for i,title in enumerate(('FLCS','STBY','MAIN','EPU','PMG','BATT')):
        x,y = -436+i%3*21,-60-i//3*15
        box(x,y,8,20,14,3,rubber)
        text(x,y,8.4,title,4,amber)
    panel(-307,-147,136,80,'AVTR')
    knob(-272,-159,'DISPLAY',.4,13)
    toggle(-315,-155,'EVENT')
    disk(-349,-155,11,8,6,lamp)
    panel(-415,-146,77,79,'EPU')
    toggle(-429,-152,'NORM',1,True)
    disk(-393,-152,10,7,4,lamp)
    # Right console: sensor power, HUD, lighting and air conditioning.
    panel(383,339,180,69,'SENSOR POWER')
    for i,name in enumerate(('LEFT','RIGHT','ST STA','RDR ALT')):
        toggle(319+i*42,329,name)
    panel(381,247,143,113,'HUD')
    for i,name in enumerate(('VAH','ATT','DED DATA','DEPR RET','CAS','ALT','DAY','TEST')):
        toggle(329+i%4*34,256-i//4*43,name,(-1)**i)
    panel(381,123,143,133,'LIGHTING')
    for i,name in enumerate(('CONSOLES','INST PNL','DATA','FLOOD','MAIN','NVIS')):
        knob(335+i%3*46,145-i//3*56,name,.65*i,11,live={'FLOOD':'FLOOD','NVIS':'NVG'}.get(name))
    # Behind the side stick, where the pilot can see the start-up switch.
    panel(381,16,143,78,'AVIONICS POWER')
    for i,name in enumerate(('UFC','MFD','FCR')):
        toggle(336+i*45,5,name,live={'MFD':'AVIO','FCR':'RADAR'}.get(name))
    panel(272,62,63,182,'DATA')
    toggle(272,109,'ZEROIZE',-1,True)
    toggle(272,1,'VOICE')
    box(272,56,11,24,29,6,ivory,2)
    panel(471,207,36,194)
    toggle(471,264,'REL',1,True)
    toggle(471,156,'C RAD')
    panel(359,-106,214,162,'OXYGEN')
    gauge(380,-135,27,'PRESS',5,.3)
    for i in range(3):
        box(289+i*61,-72,9,46,9,4,ivory,2)
    toggle(284,-135,'MASK',1,True)
    toggle(323,-135,'FLOW')
    disk(436,-135,13,9,9,lamp)

    for s,title,rows in [(-1,'FUEL / IFF / EXT LIGHTING',[
        ('MASTER','TANK','FEED','REFUEL'),('IFF','MODE','CNI','CHAN'),
        ('FLASH','WING','TAIL','FUSELAGE')]),(1,'AIR COND / NAV',[
        ('TEMP','MAN','COOL','DEFOG'),('GPS','DL','MAP','INS'),
        ('ANTI ICE','ANT SEL','LIGHTS','AUDIO')])]:
        for j,row in enumerate(rows):
            y = -231-j*88
            panel(s*353,y,226,86,title if not j else '')
            for i,name in enumerate(row):
                x = s*353-78+i*52
                if name in ('FEED','IFF','CNI','INS','AUDIO'):
                    knob(x,y-8,name,i-.5,13)
                else:
                    toggle(x,y-8,name,(-1)**j,name=='MASTER')

# Side stick pedestal, rubber gaiter, palm shelf and continuously molded grip.
with local(340,215,-631):
    loft([oval(0,dy,z,w,h,24,.65) for z,dy,w,h in [
        (-76,61,37,106),(6,61,37,106),(72,61,36,105),(80,61,32,101)]],shell)
    disk(0,0,85,36,7,rim,32)
    for i in range(8):
        disk(31*cos(i*tau/8),31*sin(i*tau/8),88,2.8,3,nickel,6)
    for z,r,h,mat in [(89,26,4,rail),(106,24,17,grip),(109,25,3,rail),(125,21,16,rubber)]:
        disk(0,0,z,r,h,mat,32)
    with part('Stick',0,0,112), local(0,0,-112):
        loft([oval(0,0,z,r,r*.94,32,.8) for z,r in
              [(118,23),(121,35),(125,39),(131,39),(135,35),(136,27)]],grip)
        rings = [(126,0,0,21,22),(138,0,0,19,21),(149,1,1,18,21),(166,3,5,17,20),
                 (181,5,9,17,20),(198,4,11,19,21),(207,1,11,22,22),(214,-4,11,28,25),
                 (224,-5,13,35,27),(241,-6,19,38,28),(249,-6,23,37,25),
                 (257,-6,28,34,19),(262,-6,29,30,12),(264,-6,29,25,7)]
        loft([oval(x,y,z,a,b,32,.66) for z,x,y,a,b in rings],grip)
        rod((0,27,217),(0,40,198),10,red)
        rod((-14,6,171),(-29,4,184),11,grip)
        rod((-28,4,183),(-35,3,187),10,rubber)
        rod((-35,3,187),(-41,2,190),8,ivory)
        with local(-7,-5,237,.99,'X'):
            loft([oval(0,0,z,a,b,32,.41) for z,a,b in
                  [(-19,38,32),(-5,38,32),(0,35,30)]],grip)
            for x,y,mat in [(-17,15,red),(-15,-12,rim),(15,-12,rubber),(14,15,ivory)]:
                disk(x,y,3,12,4,rubber,24)
                disk(x,y,5,10,3,rim,24)
                loft([oval(x,y,z,r,r,24) for z,r in
                      [(4,9),(10,9),(13,8),(14,6)]],mat)
                if mat==ivory:
                    for i in range(5):
                        disk(x,y,14+i,9-i*1.35,1,mat,24)
                elif mat==rim:
                    box(x,y,17,6,12,4,grip,1)
                elif mat==rubber:
                    for i in range(6):
                        with local(x,y,9,i*tau/6):
                            box(0,9,4,4,3,7,rubber,.7)
            text(14,28,.5,'NOSE DN',2.4)

# Port throttle travels in its own outboard quadrant. The buttons face the pilot.
with local(-465,137,-684):
    box(0,0,10,34,223,13,rail,5)
    box(0,0,12,24,200,2,rubber,4)
    rod((-22,0,-12),(13,0,-12),76,rim,32)
    for i in range(-10,11):
        with local(0,0,-12,i*.123,'X'):
            box(8,0,78,8,4,4,plate)
    with part('Throttle',0,0,-12), local(0,0,12):
        box(0,0,138,26,46,99,rail,5)
        with local(0,0,102,-.67):
            loft([oval(x,y,z,w,h,32,.78) for z,x,y,w,h in [
                (-7,0,0,15,37),(0,0,0,23,54),(11,5,0,30,57),(29,10,0,31,53),
                (38,11,0,29,43),(44,12,0,21,36),(47,13,0,10,28)]],grip)
            with local(10,0,19,tau/4,'Y'):
                loft([oval(0,y,z,w,h,32,.65) for z,y,w,h in [
                    (0,0,26,32),(22,-1,24,27),(56,-3,19,20),(72,-3,19,23),
                    (96,-2,19,26),(107,-2,16,24),(110,-2,12,19)]],grip)
                for y,mat in [(-11,rim),(10,ivory)]:
                    disk(0,y,114,10,6,rubber)
                    disk(0,y,121,8,7,mat)
                    box(0,y,125,12,4,5,mat,1)
            for x,y in [(47,-4),(90,1)]:
                disk(x,y,45,11,18,rubber)
                disk(x,y,54,10,10,rim)
                for i in range(12):
                    with local(x,y,54,i*tau/12):
                        box(0,10,0,2,2,8,ivory)
            for x in (45,72):
                rod((x,-8,17),(x,-27,17),9,rubber)
                rod((x,-27,17),(x,-33,17),8,ivory)
            box(7,50,24,32,24,21,rubber,3)
            box(7,51,27,25,22,6,shell,3)

with local(-456,-131,-684,tau/4):
    box(0,0,50,20,19,50,rim)
    rod((-63,0,50),(63,0,50),6,nickel)
    box(0,0,62,107,21,23,safety,4)
    for i in range(-4,5):
        stroke(i*10-5,-10,i*10+5,10,62.2,3,rubber)
    box(0,0,62.6,96,10,1,safety)
    text(0,0,63,'CANOPY JETTISON',6,rubber)

bpy.ops.object.select_all(action='DESELECT')
mesh = bpy.data.meshes.new('Viper side consoles')
mesh.from_pydata([v*.001 for v in vertices], [], faces)
for mat in palette:
    mesh.materials.append(mat)
for polygon,(mat,smooth) in zip(mesh.polygons,surfaces):
    polygon.material_index = mat
    polygon.use_smooth = smooth
assert not mesh.validate(), 'Invalid geometry'
bake(mesh, 'sides')
for i, (name, pivot, first, end) in enumerate(moving):
    if name.startswith('Screen'):
        # The sloping bay bends its contents, so take the frame from the corners.
        a, b, _, d = [mesh.vertices[v].co for v in mesh.polygons[first].vertices]
        across, up = (b-a).normalized(), (d-a).normalized()
        normal = across.cross(up).normalized()
        pivot = Matrix((across, normal.cross(across), normal)).transposed().to_4x4()
        pivot.translation = sum((mesh.vertices[v].co for v in mesh.polygons[first].vertices), Vector())/4
    else:
        pivot.translation *= .001
    moving[i] = (name, pivot, first, end)
export(mesh, 'Viper side consoles', moving, str(Path(__file__).with_suffix('.glb')))

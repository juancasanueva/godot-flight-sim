"""F-16C center stack, eyebrow annunciators and HUD. Run from repo root in Blender."""
from math import cos, sin, tau, radians, atan2, hypot
from mathutils import Vector
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from viper_finish import bake

# Draw in panel coordinates (right, down, forward), in mm from the pilot's eyes.
verts, faces, finishes, palette = [], [], [], []


def paint(name, rgb, glow=.11, metal=.16, rough=.54):
    mat = bpy.data.materials.new(name)
    args = mat.node_tree.nodes.get('Principled BSDF').inputs
    col = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    args['Base Color'].default_value = args['Emission Color'].default_value = col
    args['Metallic'].default_value = metal
    args['Roughness'].default_value = rough
    args['Emission Strength'].default_value = glow
    palette.append(mat)
    return len(palette)-1


frame = paint('Cast magnesium', '656e77')
rim = paint('Parkerized', '515659', .10, .45, .32)
screw = paint('Gunmetal', '727570', .10, .60, .33)
alloy = paint('Brushed steel', 'c5c6bf', .17, .55, .28)
boot = paint('Instrument rubber', '1d2022', .12, .02, .75)
panel = paint('Powder coat', '383d44')
hood = paint('Glare shield', '303336', .10, .08, .63)
black = paint('Bakelite', '111415')
face = paint('Instrument dial', '151d1d', .11, .0, .74)
crt = paint('Phosphor', '071315', .12, .0, .29)
key = paint('Opal', '838b92', .28, .04)
white = paint('Stencil', 'f5f6e8', .49, .0)
ivory = paint('Scale', 'd4d8c6', .32)
yellow = paint('Cadmium', 'efbc32', .4)
red = paint('Vermilion', 'd63926', .5)
light = paint('MFD green', '5df04a', 1.4)
warn = paint('WarningRed', '592520')
caution = paint('MasterCaution', '8b641f')
glass = paint('Combiner', '6aa8a6', .04, .0, .21)


def face_ids(ids, color, smooth=False):
    faces.append(tuple(ids))
    finishes.append((color, smooth))


def loft(profiles, color, smooth=False, closed=True):
    """Successive cross sections, counterclockwise when viewed from the far end."""
    start, count = len(verts), len(profiles[0])
    for j, profile in enumerate(profiles):
        assert len(profile) == count
        if j:
            for i in range(count):
                p, q = len(verts)-count+i, len(verts)-count+(i+1)%count
                face_ids((p, q, q+count, p+count), color, smooth)
        verts.extend(profile)
    if closed:
        face_ids(reversed(range(start, start+count)), color)
        face_ids(range(len(verts)-count, len(verts)), color)


def plate(points, z, depth, color):
    if sum(a*d-b*c for (a,b),(c,d) in zip(points, points[1:]+points[:1])) < 0:
        points = list(reversed(points))
    loft([[(x,y,h) for x,y in points] for h in (z,z+depth)], color)


def box(x, y, z, w, h, depth, color, corner=0, angle=0, bevel=0):
    def section(d, t):
        a,b = w/2-t, h/2-t
        r = min(a*.95, b*.95, max(.05, corner-t*.4))
        path = [(-a,-b),(a,-b),(a,b),(-a,b)]
        if corner:
            path = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
        return [(x+u*cos(angle)-v*sin(angle), y+u*sin(angle)+v*cos(angle), d) for u,v in path]
    profiles = [section(z+bevel,0), section(z+depth,0)]
    if bevel:
        profiles.insert(0,section(z,bevel))
    loft(profiles,color)


def rod(a, b, r, color, n=12, end=None):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()
    v = axis.normalized().cross(u)
    path = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([[Vector(p)+d*q for q in path] for p,d in [(a,r),(b,end or r)]], color, n>8)


def disc(x,y,z,r,color,depth=2):
    rod((x,y,z),(x,y,z+depth),r,color,64 if r>15 else 24 if r>4 else 12)


def ring(x,y,z,r,w,color,depth=1,n=60):
    circle = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    loft([[(x+a*d, y+b*d, k) for a,b in circle]
          for d,k in [(r-w,z+depth),(r-w,z),(r-w*.6,z-.35),(r,z),(r,z+depth)]], color, closed=False)


def line(x,y,a,b,z,color=ivory,w=.7):
    box((x+a)/2,(y+b)/2,z,hypot(a-x,b-y),w,.45,color,angle=atan2(b-y,a-x))


def label(x,y,z,text,size=5,color=ivory,angle=0):
    font = bpy.data.curves.new('Stencil', 'FONT')
    font.body, font.size, font.align_x, font.align_y = text, size, 'CENTER', 'CENTER'
    font.resolution_u, font.offset, font.fill_mode = 2, .009*size, 'FRONT'
    obj = bpy.data.objects.new('Legend',font)
    bpy.context.collection.objects.link(obj)
    geo = obj.to_mesh()
    start = len(verts)
    for vertex in geo.vertices:
        a,b = vertex.co.x, -vertex.co.y
        verts.append((x+a*cos(angle)-b*sin(angle), y+a*sin(angle)+b*cos(angle), z-.28))
    for poly in geo.polygons:
        face_ids((start+i for i in poly.vertices),color)
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(font)


def bolt(x,y,z,r=3):
    a = x*7+y*13
    disc(x,y,z-.4,r*1.25,black)
    rod((x,y,z-1.6),(x,y,z),r*.78,screw,10,r)
    for b in (a,a+tau/4):
        box(x,y,z-1.77,r*1.22,r*.22,.25,boot,angle=b)


def corners(x,y,z,a,b,r=3):
    for i in (-a,a):
        for j in (-b,b):
            bolt(x+i,y+j,z,r)


def toggle(x,y,z,offset):
    disc(x,y,z-1,9,boot)
    rod((x,y,z-4),(x,y,z),6.5,alloy,8,8)
    disc(x,y,z-5,4,black)
    rod((x,y+offset,z-23),(x,y,z-4),3.7,screw,14,2.4)
    rod((x,y+offset,z-24),(x,y+offset*.72,z-18),5,alloy,16,5.5)


def knob(x,y,z,r):
    disc(x,y,z-2,r+1,black,4)
    disc(x,y,z-15,r,boot,14)
    for j in range(18):
        a = tau*j/18
        box(x+r*cos(a),y+r*sin(a),z-14,1.1,1.3,11,rim,angle=a)
    disc(x,y,z-16,r-.6,panel)


# Hood follows the dogleg of the actual annunciator strips, then blends into the sill.
for s in (-1,1):
    start = len(verts)
    plate([(s*x,y) for x,y in [(0,151),(298,151),(450,325),(470,490),(395,499),
                               (335,494),(312,480),(0,480)]],770,205,frame)
    path = [(0,147),(289,147),(300,148),(310,154),(449,317),(458,332),(461,345),(470,489)]
    for (x,y),(a,b) in zip(path,path[1:]):
        box(s*(x+a)/2,(y+b)/2,703,hypot(a-x,b-y)+2,9,270,hood,angle=atan2(b-y,s*(a-x)))
        rod((s*x,y,702),(s*a,b,702),5.2,hood)
        rod((s*x,y-3,699),(s*a,b-3,699),.9,rim)
    # Roll away under the windscreen; keep the outer lip uppermost from the eye.
    for k in range(start,len(verts)):
        x,y,z = verts[k]
        verts[k] = (x,y+max(0,z-710)*.235*max(0,(490-y)/340),z)
    # HUD rails: a tapered rib, retaining channel, feet and exposed fasteners.
    box(s*116,141,707,26,22,150,boot,3,bevel=2)
    for x,y,z,d in [(113,125,730,12),(137,-123,840,9)]:
        rod((s*(x+d),y,z-22),(s*(x+d),y,z+18),9,rim)
    for offset,depth,r,mat in [(0,0,6,boot),(9,2,9,hood),(13,-7,4,rim)]:
        rod((s*(113+offset),128,730+depth),(s*(137+offset),-123,840+depth),r,mat,8)
    rod((s*122,145,708),(s*142,-23,783),9,rim,8,5)
    rod((s*127,140,740),(s*165,131,737),2,black)
    for v in range(3):
        bolt(s*(123+v*11),117-v*110,710+v*49)
    # AoA / refueling indexers.
    x = s*167
    box(x,139,710,35,15,51,panel,3,bevel=2)
    box(x,94,716,27,84,34,black,3,bevel=1)
    box(x,53,698,29,5,45,hood,1)
    for u in (-13,13):
        box(x+u,91,701,3,75,31,hood,1)
    for y in (70,94,118):
        box(x,y,715,21,21,2,panel,2)
    if s == -1:
        ring(x,94,714,7,1.6,paint('AoaOnSpeed','2c6531'))
        for v,mat in [(1,paint('AoaLow','ffd761',1.8)),(-1,paint('AoaHigh','832b25'))]:
            for u in (-1,1):
                line(x,94+v*17,x+u*6,94+v*31,713,mat,1.8)
    else:
        for i,(name,word,col) in enumerate([('Ready','RDY','786f96'),('Air','AR','397b55'),
                                           ('Disconnect','DISC','92322a')]):
            label(x,70+i*24,715,word,6,paint('Refuel'+name,col))

# Clear combiner; the simulation supplies its transmissive material.
arc = [(137*cos(i*tau/48), -123-12*sin(i*tau/48)) for i in range(25)]
outline = [(113,125)]+arc+[(-113,125)]
loft([[(x,y,730+(125-y)*110/248+d) for x,y in reversed(outline)] for d in (0,3)],glass)


def mfd(x):
    y = 396
    # Raised option select buttons along all four rails.
    for s in (-1,1):
        for i in range(-2,3):
            for a,b in [(x+87*s,y+23*i),(x+23*i,y+87*s)]:
                box(a,b,729,21,21,5,boot,1.5,bevel=1)
                box(a,b,726,14,14,5,rim,1,bevel=.8)
                box(a,b,725,11,11,2,key,1,bevel=.6)
                box(a,b,724.7,8,8,.5,ivory,.8)
        for t in (-1,1):
            a,b = x+86*s,y+72*t
            box(a,b,727,16,24,7,rim,2,bevel=1)
            label(a,b,727,('GAIN' if s<0 else 'SYM') if t<0 else ('BRT' if s<0 else 'CON'),4.5)
            for u in (-1,1):
                plate([(a-3,b+5*u),(a+3,b+5*u),(a,b+9*u)],726.5,.7,ivory)
        disc(x+s*65,y-90,731,5,black)
        disc(x+s*65,y-90,730,3.3,light)
    corners(x,y,732,90,90,3.7)


for s in (-1,1):
    x = 235*s
    # Solid backplate and stepped, open bezel.
    box(x,396,739,190,190,33,crt,6)
    for i in (-1,1):
        box(x,396+86*i,732,196,24,12,panel,4,bevel=1.5)
        box(x+86*i,396,732,24,149,12,panel,1,bevel=1)
    mfd(x)


# Integrated control panel: opal keys in recessed square wells.
plate([(-125,343),(-125,144),(-38,126),(38,126),(125,144),(125,343)],692,61,hood)
box(0,239,690,247,202,9,panel,6,bevel=2)
box(0,239,688,242,196,6,boot,5,bevel=1)
corners(0,239,688,113,89,5)
for j,legend in enumerate(['COM\n1','COM\n2','IFF','LIST','A-A','A-G']):
    x = -83+j*33
    disc(x,158,685,12,black,5)
    disc(x,158,681,10.5,alloy,5)
    disc(x,158,680,9.3,black)
    label(x,158,680,legend,6,white)
for s in (-1,1):
    x = 112*s
    for i,y in enumerate((197,272)):
        box(x,y,686,18,58,4,black,2)
        rod((x-8,y,730),(x+8,y,730),55,rim,48)
        for j in range(-5,6):
            a = j*.09
            d = 730-55*cos(a)
            rod((x-8,y+55*sin(a),d),(x+8,y+55*sin(a),d),1.75,alloy,8)
        text = (('SYM','BRT') if s<0 else ('DEPR','CONT'))[i]
        label(x-s*14,y,688,'\n'.join(text),6)
        if s<0:
            label(x,y+34,688,'OFF',6)
label(-98,234,688,'I\nC\nP',6)
label(61,235,688,'F\nL\nI\nR',6)
line(58,177,58,324,687.5)
for i,word in enumerate(['T-ILS','ALOW','','RCL','STPT','CRUS','TIME','ENTR','MARK','FIX','A-CAL','M-SEL']):
    x, y = -76+i%4*35, 194+i//4*35
    box(x,y,685,30,30,6,black,2,bevel=2)
    box(x,y,681,23,23,7,rim,2,bevel=1)
    box(x,y,679,21,21,4,key,2,bevel=1)
    if i%4==3 and i!=11:
        label(x,y,679,word,6.6,white)
    else:
        n = (i-i//4+1)%10
        label(x,y-5,679,word,6,white)
        label(x,y+3,679,str(n),11,white)
        if n in (2,4,6,8):
            label(x+6,y+5,679,'NWES'[n//2-1],5,white)
disc(78,195,682,10,rim,7)
disc(78,195,680,9,key,4)
label(78,195,680,'WX',7,white)
for x,y in [(-76,301),(78,234)]:
    box(x,y,684,20,37,7,black,2)
    box(x,y,679,16,34,6,key,2,bevel=1)
    for d in (-1,1):
        plate([(x-3,y+d*4),(x+3,y+d*4),(x,y+d*12)],678,.5,white)
for x,y,word in [(-48,302,'RTN'),(-8,302,'SEQ'),(22,287,'DRIFT C/O'),(22,318,'WARN RESET'),
                 (44,302,'NORM'),(78,265,'GAIN'),(78,304,'AUTO'),(94,291,'LVL')]:
    label(x,y,688,word,5.4)
for x,y,v in [(-28,302,0),(22,302,6),(78,285,-9)]:
    toggle(x,y,688,v)

# Receiver scope: bullseye and radial strobe marks.
box(-196,235,758,117,118,18,panel,6,bevel=2)
corners(-196,235,758,51,51)
disc(-196,235,756,54,black,4)
disc(-196,235,755,50,face)
phosphor = paint('Dormant scope','93844b',.18)
for radius in (10,28,50):
    ring(-196,235,754,radius,.52,phosphor)
for i in range(24):
    a = tau*i/24
    r = 10 if i%6==0 else 41 if i%3==0 else 45
    line(-196+r*cos(a),235+r*sin(a),-196+50*cos(a),235+50*sin(a),754.45,phosphor,.58)
knob(-245,189,758,6)
label(-245,203,758,'INT',5.5)

# Data entry display, standby attitude indicator and flow counter.
box(211,186,749,138,52,30,boot,4,bevel=2)
box(211,186,744,129,46,7,crt,1)
for s in (-1,1):
    box(211,186+s*24.5,742,134,4,10,rim,1,bevel=.6)
    box(211+s*66.5,186,742,4,46,10,rim,1,bevel=.6)
box(198,254,758,86,83,20,panel,5,bevel=2)
corners(198,254,758,36,35)
disc(198,254,755,36,black,4)
disc(198,254,754,30,paint('Standby earth','765348'))
sky = [(198+30*cos(tau*i/64),254-30*sin(tau*i/64)) for i in range(33)]
plate(sky,753,.75,paint('Standby sky','869dab'))
for i in range(-3,4):
    size = 23 if i==0 else 13 if i%2==0 else 6
    line(198-size,254+i*6,198+size,254+i*6,752,white if i>=0 else boot)
line(198,232,198,276,751)
for s in (-1,1):
    line(198,259,198+s*6,254,750,yellow,1)
    line(198+s*6,254,198+s*25,254,750,yellow,1)
knob(232,286,758,7)
label(232,286,742,'PULL',4)
box(276,270,758,63,51,18,panel,5,bevel=2)
corners(276,270,758,25,19)
box(276,270,757,42,19,3,black,2)
label(276,255,758,'FUEL FLOW',5.6)
label(276,269,757,'0 3 7 0 0',8,white)
label(276,284,758,'PPH',5)

# Eyebrow lights are angled around the coaming.
def annunciator(x,y,z,angle,w,h,legend,ink):
    a = radians(angle)
    box(x,y,z,w,h,31,black,1.4,a,1.5)
    box(x,y,z-1,w-4,h-4,2,rim,1,a)
    box(x,y,z-2,w-6,h-6,2,boot,1,a)
    label(x,y,z-2,legend,7 if w>40 else 4.7,ink,a)


annunciator(-323,206,733,-49,55,33,'MASTER\nCAUTION\nPUSH',caution)
for i,word in enumerate(['ENG FIRE','ENGINE','HYD OIL','FLCS','CANOPY']):
    annunciator(324+i*18,220+i*21,738,49,27,26,word,warn)
for i,word in enumerate(['TF FAIL','OBST','IFF','FAULT']):
    annunciator(-380-i*19,266+i*22,739,-49,28,26,word,warn if i<2 else ivory)
for i,word in enumerate(['F-ACK','IFF IDENT']):
    annunciator(-434,346+i*26,739,-86,25,25,word,ivory)
plate([(-340,295),(-340,560),(-362,573),(-453,573),(-430,351),(-385,295)],753,135,frame)
plate([(-345,301),(-345,550),(-365,570),(-448,570),(-425,355),(-383,301)],747,8,boot)
box(-388,345,745,34,52,10,black,4,bevel=2)
box(-388,345,738,27,41,16,red,4,bevel=3)
rod((-405,326,735),(-371,326,735),4,rim)
label(-388,311,747,'RF NORM',6)
label(-388,372,747,'SILENT',5.5)
for x,y,t,u,v in [(-410,401,'LASER ARM','OFF',-6),
                  (-395,472,'MASTER ARM','SIMULATE',0),(-427,550,'ROLL','STRG SEL',7),
                  (-383,550,'PITCH','ATT HOLD',7)]:
    label(x,y-14,747,t,5.3)
    label(x,y+14,747,u,5.3)
    toggle(x,y,747,v)
for i,(word,col) in enumerate([('ECM',paint('ECM green','235234')),('ALT REL',red)]):
    y = 383+i*41
    disc(-366,y,745,9,rim,3)
    disc(-366,y,743,7,col,4)
    label(-366,y-13,747,word,6)
line(-437,494,-352,494,746)
annunciator(-404,514,735,0,35,27,'ACTIVE\nSTBY',ivory)
label(-370,514,747,'ADV\nMODE',6)
box(-304,254,759,94,83,17,panel,5,bevel=2)
corners(-304,254,759,40,35)
for i,title in enumerate(['HANDOFF','MODE','PRIORITY','UNKNOWN','TEST','TGT SEP']):
    x,y = -331+i%3*27,246+i//3*24
    box(x,y,753,26,23,9,black,1,bevel=1)
    box(x,y,752,23,20,2,panel,1)
    line(x-11,y,x+11,y,751,boot,1)
    label(x,y-5,752,title,4)
    label(x,y+5,752,['U','ON','PRI','LAUNCH','SYS','SEP'][i],4,phosphor)
label(-304,286,759,'THREAT WARNING PRIME',5.2)

# A narrow row of engine instruments on the starboard leg.
plate([(337,305),(434,305),(472,626),(380,626),(343,495)],757,123,frame)


def engine(x,y,r,name,numbers,needle):
    disc(x,y,754,r+4,rim,5)
    disc(x,y,752,r+3,black,4)
    disc(x,y,751,r,face)
    ring(x,y,750,r+2,1.5,panel)
    count = (len(numbers)-1)*5
    start, sweep = 135, 267
    for i in range(count+1):
        a = radians(start+sweep*i/count)
        d = r*(.82 if i%5==0 else .92)
        line(x+d*cos(a),y+d*sin(a),x+r*cos(a),y+r*sin(a),750.35,
             red if i==count else ivory,1.3 if i%5==0 else .65)
        if i%5==0:
            label(x+.69*r*cos(a),y+.69*r*sin(a),751,str(numbers[i//5]),r*.19,white)
    label(x,y+r*.31,751,name,r*.175)
    a = radians(start+sweep*needle)
    box(x+cos(a)*r*.35,y+sin(a)*r*.35,749,r,2.1,1.5,white,angle=a)
    disc(x,y,748,r*.13,rim)
    disc(x,y,747,r*.07,panel)


engine(383,352,19,'OIL',[0,20,40,60,80],.61)
engine(391,412,27,'NOZ POS',[0,20,40,60,80,100],.49)
engine(402,486,35,'RPM\nPERCENT',range(0,111,10),.69)
engine(420,573,35,'FTIT\nC x100',range(0,13,2),.53)

# Central sunshade and pedestal; side rails clear the inboard MFD switches.
box(0,348,681,261,8,94,hood,3,bevel=2)
rod((-127,348,682),(127,348,682),4,boot)
for s in (-1,1):
    plate([(s*124,347),(s*131,347),(s*130,518),(s*123,518)],685,91,hood)
    rod((s*128,348,684),(s*127,516,684),3.7,boot)
plate([(-125,365),(125,365),(131,758),(103,814),(-103,814),(-131,758)],752,144,frame)
box(0,866,780,170,192,103,frame,10,bevel=6)


def instrument(x,y,r,height):
    box(x,y,747,117,height,12,rim,6,bevel=2)
    corners(x,y,747,52,height/2-7,3)
    disc(x,y,742,r+5,boot,6)
    disc(x,y,739,r+1.6,face,5)
    ring(x,y,737,r+5,3.3,black,6)
    ring(x,y,736.8,r+2.25,.65,screw,2)


for x in (-60,60):
    instrument(x,460,51,117)
    knob(x+(-1 if x>0 else 1)*46,507,743,8)
label(-14,507,727,'SET\nINDEX',4.3)
label(91,513,747,'ELECT',5)
instrument(0,580,44,114)
knob(49,612,744,7)
line(46,608,52,616,727,white,1.4)
for x in (-11,0,11):
    for y in (628,633):
        box(x,y,740,9,3,8,ivory)
instrument(0,701,43,119)
for s in (-1,1):
    x = s*46
    label(x*.83,657,747,'019\nMILES' if s<0 else '000\nCOURSE',5.6)
    knob(x,744,745,8)
    label(x,744,729,'HDG' if s<0 else 'CRS',5.5)

# Adjacent mechanical AoA and vertical speed tapes.
for s in (-1,1):
    x = s*93
    box(x,580,747,53,112,8,rim,6,bevel=1.5)
    box(x,580,745,41,82,3,face,3)
    for y in (532,628):
        for d in (-17,0,17):
            bolt(x+d,y,747,2.3)
    if s>0:
        box(x+3,562,744,21,36,2,key)
    for j in range(-10,11):
        y = 580+j*3.6
        ink = boot if j<0 and s>0 else ivory
        length = 11 if j%5==0 else 7
        line(x-8,y,x-8+length,y,743,ink,.65)
        if j%5==0:
            value = {0:'0', 5:'.5', 10:'1'}[abs(j)] if s>0 else str(abs(j))
            label(x+8,y,743,value,7,ink)
    label(x-14,565,745,'A\nO\nA' if s<0 else 'V\nV\nI',6)
    label(x-14,598,745,'D\nE\nG' if s<0 else 'F\nP\nM',5)
    for d in (-1,1):
        plate([(x+d*20,577),(x+d*20,583),(x+d*14,580)],742,1,yellow if s>0 else white)
    line(x-13,580,x+14,580,742.5)
box(-94,701,747,62,117,10,panel,5,bevel=1)
corners(-94,701,747,25,52,2.5)
label(-94,654,747,'MODE\nTCN NAV',6)
label(-94,727,747,'HDG',6)
label(-94,753,747,'PUSH',6)
knob(-94,739,747,10)
plate([(64,665),(89,665),(95,642),(124,642),(126,758),(99,803),(63,803)],747,7,panel)
disc(76,653,745,11,black,4)
disc(76,653,744,9,phosphor)
label(76,653,744,'MRK\nBCN',5)
label(96,672,747,'TEST   NORM',6)
label(70,719,747,'F\nU\nE\nL\n\nQ\nT\nY\n\nS\nE\nL',6)
label(97,733,747,'EXT FUEL TRANS',5.5)
label(97,781,747,'WING FIRST',6)
toggle(96,757,747,-8)
for x,y,a in [(-94,682,0),(95,698,.46)]:
    disc(x,y,743,19,black,6)
    rod((x,y,727),(x,y,744),14,key,24,17)
    box(x-6*sin(a),y+6*cos(a),721,15,34,11,alloy,3,a,2)
    line(x,y,x+10*sin(a),y-10*cos(a),720,black,2)
box(0,802,733,78,79,31,frame,8,bevel=3)
disc(0,802,727,31,rim,9)
disc(0,802,718,23,screw,12)
disc(0,802,717,19,alloy)
disc(0,802,716,4,rim)
box(-80,783,741,73,19,14,key,8,bevel=2)
label(-80,783,741,'PEDAL ADJ',8,boot)

bpy.ops.object.select_all(action='DESELECT')
mesh = bpy.data.meshes.new('Falcon instruments')
mesh.from_pydata([(x*.001,z*.001,-y*.001) for x,y,z in verts], [], faces)
for mat in palette:
    mesh.materials.append(mat)
for poly,(mat,smooth) in zip(mesh.polygons,finishes):
    poly.material_index = mat
    poly.use_smooth = smooth
assert not mesh.validate(), 'Invalid geometry'
obj = bpy.data.objects.new('Falcon instruments',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bake(mesh, 'front')
result = bpy.ops.export_scene.gltf(filepath='models/interior/viper_front.glb',
    export_format='GLB', use_selection=True, export_yup=True)
assert 'FINISHED' in result

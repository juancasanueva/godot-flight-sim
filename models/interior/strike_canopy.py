"""F-15E canopy: the bow with the three mirrors let into it and everything that hangs on it, the
walls below the windscreen, and the parts of f15_canopy.py.

Run from repo root in Blender.
"""
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from f15_canopy import *

front_kit.PRINTED = True


# --- The bow ------------------------------------------------------------------------------------------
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
    compass(Vector((154.4,-184.6,438)))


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


walls()
rails()
hindframe()

build('Strike canopy','models/interior/strike_canopy.glb','Strike_canopy',station='seat',lit=True)

"""F-16C front: glareshield, keypad, two displays, pedestal, engine dials and head-up display.

Run from repo root in Blender. Places are pixels of a picture of the whole panel (2000 x 1125, a
lens of 1380 pixels that looks 28.5 degrees down), and `at` finds them on the panel, which is
drawn flat and then leans back. The printed scales are the ones of viper.gd.
"""
from math import cos, sin, tau, radians, atan2, hypot
from pathlib import Path
import random
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

for coat,rgb in [(frame,'8b9196'),(rim,'6f706f'),(screw,'5a5a56'),(panel,'54524f'),(hood,'494743'),(boot,'393938'),(black,'444443'),(face,'2c363c'),
        (key,'767a7f'),(alloy,'b4b3ae'),(caution,'3a3630'),(red,'b9281e'),(yellow,'d8a92c')]:
    recolor(coat,rgb)
grey = paint('Phosphate', '6d7072', .11, .5, .42)
pale = paint('Knobs', 'cfccc2', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0d0d0e', .02, .0, .95)
worn = paint('Machined edges', '8f8f8a', .10, .5, .4)
engraved = paint('Engraving', 'b9b8a8', .10, .0, .6)
keypad = paint('Keypad', '7f8386', .1, .0, .5)
dark_key = paint('Legend caps', '4c4b48', .1, .0, .5)
wheel = paint('Thumbwheels', 'cdcdca', .1, .15, .5)
lens = paint('Flood lens', '5c4c50', .1, .0, .4)
canvas = paint('Trim', '6b5b43', .05, .0, .9)
chip = paint('Primer', 'a89a66', .05, .0, .8)
side = paint('Side panels', '51585f', .1, .2, .5)
bay = paint('Vent', '42484e', .1, .2, .55)
dim = paint('Dim legend', '7f7c70', .1)
posts = paint('Combiner posts', '5b5f66', .1, .15, .5)
GREEN, AMBER, RED, WHITE = '3fae5e', 'd8902a', 'c8402c', 'd8d2b4'

PITCH, LENS = radians(28.5), 1380
LEAN, HINGE, PANEL = radians(20), 408, 740


def ray(u, v, pitch=PITCH, focal=LENS, middle=(1000,562)):
    """Right, down and forward of the line of sight through a pixel."""
    a, b = (u-middle[0])/focal, (v-middle[1])/focal
    return a, sin(pitch)+b*cos(pitch), cos(pitch)-b*sin(pitch)


def lay(way, h):
    """Where a line of sight meets the plane `h` mm behind the panel, as drawn flat."""
    a, b, d = way
    s, c = sin(LEAN), cos(LEAN)
    t = (h+HINGE*s+PANEL*c)/(b*s+d*c)
    return a*t, HINGE+(b*t-HINGE)*c-(d*t-PANEL)*s


def at(u, v, h=0):
    return lay(ray(u,v),h)


def low(u, v, h=0):
    """The same for the picture that shows the foot of the pedestal."""
    return lay(ray(u,v,radians(24.46),491.4,(577,324)),h)


def scale(h):
    """Millimetres of a pixel."""
    return .613+h*.00087


def solid(profiles, color, smooth=False):
    """Loft whose outside faces out, whichever way its sections run."""
    n = len(profiles[0])
    volume = 0
    middle = Vector([sum(p[i] for ring_ in profiles for p in ring_)/(n*len(profiles)) for i in range(3)])
    for a,b in zip(profiles,profiles[1:]):
        for i in range(n):
            j = (i+1)%n
            p,q,r,s = (Vector(k)-middle for k in (a[i],a[j],b[j],b[i]))
            volume += p.dot(q.cross(r))+p.dot(r.cross(s))
    if volume < 0:
        profiles = [ring_[::-1] for ring_ in profiles]
    loft(profiles,color,smooth)


def slab_of(points, near, far, color):
    """Prism over a flat outline; `near` and `far` may change along it as functions of the point."""
    f = lambda d: (lambda p: d) if not callable(d) else d
    near, far = f(near), f(far)
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    loft([[(*p,near(p)) for p in points],[(*p,far(p)) for p in points]],color)


def rounded(points, r, steps=4, closed=True):
    """Outline with its corners turned."""
    out = []
    n = len(points)
    for i,p in enumerate(points):
        if not closed and i in (0,n-1):
            out.append(tuple(p))
            continue
        p, a, b = Vector(p), Vector(points[i-1]), Vector(points[(i+1)%n])
        u, v = a-p, b-p
        d = min(r,u.length*.48,v.length*.48)
        for j in range(steps+1):
            t = j/steps
            out.append(tuple(p+u.normalized()*d*(1-t)**2+v.normalized()*d*t*t))
    return out


def phillips(x, y, z, r=3.4, color=boot):
    """Dark cross-head screw, its slots worn bright."""
    disc(x,y,z-.2,r*1.2,shroud,1)
    rod((x,y,z-1.8),(x,y,z),r*.8,color,16,r)
    a = x*7+y*13
    for b in (a,a+tau/4):
        box(x,y,z-1.95,r*1.15,r*.24,.25,worn,angle=b)


def heads(x, y, z, a, b, r=2.6):
    for i in (-a,a):
        for j in (-b,b):
            phillips(x+i,y+j,z,r)


def switch(x, y, z, way=1, lean=0, long=22, live=None, r=3.6):
    """Steel toggle in a pale collar with a red throat."""
    disc(x,y,z-1,8,boot)
    ring(x,y,z-5,6.8,2.6,alloy,5,20)
    disc(x,y,z-3,4.6,red)
    first = len(faces)
    d, e = (0,0) if live else (-7*way,7*lean)
    rod((x+e*.8,y+d*.8,z-long+4),(x,y,z-3),2.7,grey,14,2.2)
    rod((x+e*1.5,y+d*1.5,z-long-9),(x+e*.8,y+d*.8,z-long+4),4.3,alloy,18,2.9)
    rod((x+e*1.62,y+d*1.62,z-long-11),(x+e*1.5,y+d*1.5,z-long-9),2.6,alloy,18,4.3)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def tall(x, y, z, word, size, step, color=white):
    """Letters one under the other."""
    for i,c in enumerate(word):
        label(x,y+(i-(len(word)-1)/2)*step,z,c,size,color)


def flat_needle(name, x, y, z, r, w=5.4, tail=0, color=pale, tip=.95):
    """Short broad pointer with its boss."""
    first = len(faces)
    plate([(x-w*.32,y+r*tail),(x+w*.32,y+r*tail),(x+w*.5,y-r*.34),(x+w*.5,y-r*.68),(x,y-r*tip),(x-w*.5,y-r*.68),(x-w*.5,y-r*.34)],z,.9,color)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


with leaned(HINGE,PANEL,LEAN):
    Z = PANEL
    K = scale(0)

    # --- Structure: a light grey sheet with an arch over each leg -------------------------------
    for s in (-1,1):
        sheet = [(1000+s*(u-1000),v) for u,v in [(1000,250),(720,196),(420,196),(380,300),(366,428),(372,600),(376,840),(395,905),(412,900),(424,840),(430,785),(446,757),(480,742),(560,738),(780,738),(1000,738)]]
        plate([at(*p,2) for p in sheet],Z+2,12,frame)
    slab_of([at(u,v,16) for u,v in [(440,206),(1560,206),(1680,420),(1700,560),(1690,740),(310,740),(300,560),(320,420)]],Z+18,Z+22,shroud)

    # Dark plates close what shows between the shield and the posts, and behind its slope.
    for s in (-1,1):
        slab_of([at(1000+s*(u-1000),v,-8) for u,v in [(1590,236),(1660,236),(1905,520),(1898,700),(1812,740),(1800,850),(1742,850),(1706,640),(1688,470),(1626,420)]],Z-8,Z-2,shroud)
        slab_of([at(1000+s*(u-1000),v,-119) for u,v in [(1560,172),(1600,172),(1640,200),(1888,498),(1898,520),(1882,690),(1860,850),(1744,850),(1710,700),(1560,700)]],Z+16,Z+20,shroud)

    # --- Glareshield ------------------------------------------------------------------------------
    # One bent shell on each side: its lip, the roof behind it and the round hollow at its foot.
    LIP = -119
    trace = [(724,166),(404,165),(374,178),(356,196),(106,493),(95,514),(99,560),(110,640),(117,702),(124,722),(143,735),(186,742),(202,752),(208,784),(204,820),(187,848),(154,859),(116,861)]
    for s in (-1,1):
        path = rounded([at(1000+s*(u-1000),v,LIP) for u,v in trace],11,5,False)
        rows = []
        for i,p in enumerate(path):
            a, b = Vector(path[max(i-1,0)]), Vector(path[min(i+1,len(path)-1)])
            along = (b-a).normalized()
            inward = Vector((along.y,-along.x))*s*-1
            share = i/(len(path)-1)
            deep = 190-150*max(0,min(1,(share-.55)/.25)) # The hollow at the foot is a thin edge.
            thick = 13-4*max(0,min(1,(share-.6)/.2))
            p = Vector(p)
            rows.append([(*(p+inward*o),Z+LIP+h) for o,h in [(-.6,deep),(-.4,14),(0,6),(1.6,2),(thick*.36,0),(thick*.64,0),(thick-1.6,2),(thick,6),(thick,60 if deep > 100 else deep-8),(thick,deep)]])
        solid(rows,hood,True)
        # Paint has gone from the bend in flakes.
        dice = random.Random(5+s)
        for _ in range(330):
            i = min(len(path)-2,int(abs(dice.gauss(0,1))*3)+dice.choice([4,9,15,22,30,36,44,52]))
            a, b = Vector(path[i]), Vector(path[i+1])
            along = (b-a).normalized()
            inward = Vector((along.y,-along.x))*s*-1
            p = a.lerp(b,dice.random())+inward*(dice.uniform(1.0,3.4) if dice.random() < .7 else dice.uniform(1,10))
            r = dice.uniform(.35,1.5)*dice.choice([.5,.7,1])
            turn = dice.uniform(0,tau)
            n = dice.choice([4,5,6])
            blot = [(p.x+r*dice.uniform(.5,1.2)*cos(turn+k*tau/n)*(1+.8*abs(along.x)),p.y+r*dice.uniform(.5,1.2)*sin(turn+k*tau/n)*(1+.8*abs(along.y))) for k in range(n)]
            off = (p-a).dot(inward)
            rise = max(0,3.4-off)*.9 if off < 3.4 else 0
            start = len(verts)
            verts.extend([(x,y,Z+LIP-.16+rise) for x,y in blot])
            face_ids(range(start,start+n),chip)
            area = sum(a_*d_-b_*c_ for (a_,b_),(c_,d_) in zip(blot,blot[1:]+blot[:1]))
            if area < 0:
                faces[-1] = faces[-1][::-1]
        # Strip that carries the warning lights, bolted along the slope.
        inner = [(1000+s*(u-1000),v) for u,v in [(560,186),(420,186),(382,200),(116,500),(112,600),(124,712),(200,712),(236,500),(262,440),(330,424),(416,300),(446,222),(560,222)]]
        slab_of([at(u,v,-44) for u,v in inner],Z-44,Z-38,hood)
        slab_of([at(1000+s*(u-1000),v,-74) for u,v in [(440,178),(404,178),(372,196),(120,494),(150,520),(404,226),(440,214)]],Z-74,Z-36,hood)
        for u,v in [(429,201),(340,303),(211,424)]:
            phillips(*at(1000+s*(u-1000),v,-74),Z-74,3)
        # Reading lamp on its hinge.
        x, y = at(1000+s*(1000-489),236,-84)
        rod((x,y-12,Z-84),(x,y+2,Z-84),9.5,boot,20)
        for k,(r_,c_) in enumerate([(6.4,alloy),(7.4,grey),(6.6,pale),(7.4,alloy),(5.4,grey)]):
            rod((x-11+k*4.4,y+4,Z-86),(x-7.6+k*4.4,y+4,Z-86),r_,c_,18)
        rod((x-15,y+4,Z-86),(x+15,y+4,Z-86),2.4,alloy,10)
        rod((x+s*-4,y+7,Z-84),(x-s*26,y+13,Z-62),9,black,20)

    # --- Warning lights under the slope ------------------------------------------------------------
    def light_box(corners_, cells, h, deep=70, side_=1):
        """Box seen as four pixels: two along the slope, two across; `cells` splits it along."""
        pts = [Vector(at(*p,h)) for p in corners_]
        middle = sum(pts,Vector((0,0)))/4
        along = (pts[1]-pts[0]+pts[2]-pts[3])/2
        across = (pts[3]-pts[0]+pts[2]-pts[1])/2
        angle = atan2(along.y,along.x)
        w, t = along.length, across.length
        box(*middle,Z+h+1.5,w,t,deep,black,1.2,angle,1.2)
        n = len(cells)
        for i,(word,paint_,ink,size) in enumerate(cells):
            c = middle+along*((i+.5)/n-.5)
            box(*c,Z+h-3.5,w/n-2.2,t-2.4,6,black,1,angle,.8)
            ring_ = w/n-4.4
            box(*c,Z+h-3.9,ring_,t-4.6,2,worn if ink == white else dark_key,.8,angle)
            box(*c,Z+h-4.4,ring_-1.6,t-6.2,2,paint_,.6,angle,.4)
            if word:
                turn = angle if abs(angle) < tau/4 else angle+tau/2
                if t > w/n*1.5:
                    turn += tau/4
                while turn > tau/4: turn -= tau/2
                while turn < -tau/4: turn += tau/2
                label(*c,Z+h-4.5,word,size,ink,turn)

    light_box([(322,279),(394,193),(447,228),(376,316)],[('MASTER\nCAUTION',dark_key,caution,7.4)],-88)
    light_box([(236,394),(300,320),(341,354),(276,430)],[('TF-FAIL',dark_key,lamp('TF FAIL',AMBER),4.6),('OBST',dark_key,lamp('OBST',AMBER),5)],-84)
    # Keys below it, each on its own angle.
    for (u,v,turn),word,name in [((197,457,-52),'F-ACK',None),((157,497,-33),'FAULT','FAULT'),((139,560,-4),'IFF','IFF'),((140,615,-2),'IFF\nIDENT',None)]:
        x, y = at(u,v,-108)
        a = radians(turn)
        box(x,y,Z-107,23.4,23.4,60,black,1.4,a,1.4)
        box(x,y,Z-111,20,20,8,worn,1.6,a,1)
        box(x,y,Z-111.6,17.4,17.4,2,dark_key,1.2,a,.5)
        label(x,y,Z-111.8,word,6.4 if len(word) < 6 else 5.4,lamp(name,AMBER) if name else white,a if turn > -45 else a+.12)
    rows = [('ENG FIRE',('ENG\nFIRE','ENGINE')),('HYD OIL',('HYD\nOIL','PRESS')),('FLCS',('FLCS','DBU\nON')),('CANOPY',('TO/LDG\nCONFIG','CANOPY')),('OXY',('OXY\nLOW',''))]
    a = radians(49.8)
    for i,(name,words_) in enumerate(rows):
        x, y = at(1657+i*31,298+i*38.4,-86)
        box(x,y,Z-85,24.4,28.4,64,black,1.2,a,1)
        for j,word in enumerate(words_):
            v = -1 if j == 0 else 1
            cx, cy = x-sin(a)*v*6.6, y+cos(a)*v*6.6
            box(cx,cy,Z-88,21.6,12.8,5,dark_key,.8,a,.7)
            if word:
                title = name if j == 0 else {'ENGINE':'ENGINE','CANOPY':'CANOPY'}.get(word)
                if name == 'CANOPY' and j == 0:
                    title = None
                label(cx,cy,Z-88,word,4.2,lamp(title,RED) if title and title != 'OXY' else dim,a)

    # --- Threat warning: six keys and the round scope ---------------------------------------------
    pts = [at(u,v,-14) for u,v in [(420,398),(428,330),(470,236),(500,206),(566,206),(566,404),(424,404)]]
    slab_of(rounded(pts,4),Z-14,Z,panel)
    plate(rounded([at(u,v,-12) for u,v in [(571,206),(790,206),(790,404),(571,404)]],4),Z-12,14,panel)
    for u,v in [(424,391),(557,391)]:
        phillips(*at(u,v,-14),Z-14,2.7)
    for u,v in [(583,394),(584,222)]:
        phillips(*at(u,v,-12),Z-12,2.7)
    phosphor = paint('Dormant scope', '3f7a50', .18)
    for (u,v),top_,low_ in [((531,282),'HANDOFF','H'),((492,322),'LAUNCH',''),((532,322),'MODE','OPEN'),((453,364),'U','UNKNOWN'),((493,364),'SYS TEST','ON'),((533,364),'T','TGT SEP')]:
        x, y = at(u,v,-16)
        w = 35.5*scale(-16)
        box(x,y,Z-16,w,w,8,boot,1,bevel=.6)
        box(x,y,Z-18.4,w-2,w-2,4,dark_key,1,bevel=.8)
        label(x,y-4 if low_ else y,Z-18.4,top_,4.4 if len(top_) < 8 else 3.9,white)
        if low_:
            label(x,y+4.4,Z-18.4,low_,3.8,phosphor)
    x, y = at(674,306,-12)
    r = 92*scale(-12)
    lathe(x,y,[(r-2,Z-12),(r-1,Z-17),(r+.6,Z-18.4),(r+2.6,Z-18),(r+4,Z-16),(r+4.4,Z-10)],boot)
    disc(x,y,Z-13.4,r-1.4,face,2)
    screen('THREATS',x,y,Z-13.9,2*r-4,2*r-4,crt)
    disc(x,y,Z-17,r-1,clear,.2)
    ribbed(*at(596,232,-12),Z-12,6,12)
    # Floodlight over the scope.
    x, y = at(588,216,-96)
    box(x,y+1,Z-94,66,20,34,boot,1,bevel=1)
    box(x-1,y+1,Z-95,58,15,3,lens,.8)

    # --- The two displays -------------------------------------------------------------------------
    def display(u0, s, name, corners_):
        """Housing with twenty keys and four rockers around a square glass."""
        k = K*.985
        x, y = at(u0,577)
        w, h = 344*k, 330*k
        box(x,y,Z-7,w,h,22,panel,7,bevel=2)
        inner = 262*k
        # Raised frame with round inner corners around the glass.
        steps = 28
        def square(size, r):
            pts = []
            for i in range(steps*4):
                a = tau*i/(steps*4)+tau/8
                c, d = cos(a), sin(a)
                m = (abs(c)**r+abs(d)**r)**(-1/r)
                pts.append((x+c*m*size/2,y+d*m*size/2))
            return pts
        for p,q,color in [((inner+10,9,Z-9),(inner+4,10,Z-13),panel),((inner+4,10,Z-13),(inner,11,Z-12.6),boot),((inner,11,Z-12.6),(inner-5,14,Z-3),shroud)]:
            first = len(verts)
            for size,r,z in (p,q):
                verts.extend([(*c,z) for c in square(size,r)])
            n = steps*4
            for i in range(n):
                j = (i+1)%n
                face_ids((first+i,first+n+i,first+n+j,first+j),color,True)
        box(x,y,Z-7.6,inner-4,inner-4,2,shroud,6)
        screen(name,x,y,Z-8.4,148,148,crt)
        def option(a, b):
            box(a,b,Z-10,21.4,19,5,boot,1.4,bevel=1)
            box(a,b,Z-13.5,15.6,14.4,6,black,1.4,bevel=.8)
            box(a,b,Z-15,13.4,12.4,3,worn,1.2,bevel=.6)
            box(a,b,Z-15.6,11.4,10.4,2,dark_key,.8,bevel=.3)
        for i in range(-2,3):
            option(x+i*39.6*k,y-141*k)
            option(x+i*38.6*k,y+140*k)
            for t in (-1,1):
                option(x+t*152*k,y+i*38.4*k+1)
                if i < 2:
                    box(x+t*152*k,y+(i+.5)*38.4*k+1,Z-9,24,2.2,3,black,.4)
            if i < 2:
                box(x+(i+.5)*39.6*k,y-141*k,Z-9,2.2,22,3,black,.4)
                box(x+(i+.5)*38.6*k,y+140*k,Z-9,2.2,22,3,black,.4)
        for (t,v),word in zip([(-1,-1),(-1,1),(1,-1),(1,1)],corners_):
            a, b = x+t*154*k, y+v*117*k
            box(a,b,Z-9,17,24,4,boot,1.4,bevel=.8)
            box(a,b,Z-14,13.4,20,7,keypad,1.6,bevel=1)
            label(a,b,Z-14,word,4.2,white)
            for up in (-1,1):
                plate([(a-2,b+up*5),(a+2,b+up*5),(a,b+up*8.4)],Z-14.4,.5,white)
        for t in (-1,1):
            disc(x+t*151*k,y+148*k,Z-8,3.2,panel,2)
        return x, y

    display(603,-1,'RADAR',('GAIN','BRT','SYM','CON'))
    display(1396,1,'MAP',('BRT','CON','SYM','CON'))

    # --- Data entry display, standby horizon, fuel flow -------------------------------------------
    H = -96
    x, y = at(1411,236,H)
    k = scale(H)
    box(x,y,Z+H,262*k,92*k,40,boot,2.4,bevel=1.4)
    box(x,y,Z+H-1,246*k,80*k,3,shroud,2)
    for a,b,c,d in [(0,-43.5,262,5),(0,43.5,262,5),(-128,0,6,92),(128,0,6,92)]:
        box(x+a*k,y+b*k,Z+H-3.4,c*k,d*k,5,rim,.6,bevel=.7)
    screen('DATA',x,y,Z+H-1.4,234*k,80*k,crt)
    H = -10
    x, y = at(1347,342,H)
    a, b = at(1270,282,H), at(1426,412,H)
    plate(rounded([(a[0],a[1]-20),(b[0],a[1]-20),b,(a[0],b[1])],4),Z+H,14,panel)
    r = 58*scale(H)
    lathe(x,y,[(r*.78,Z+H-2),(r*.8,Z+H-9),(r*.86,Z+H-12),(r*.97,Z+H-13),(r*1.06,Z+H-11),(r*1.12,Z+H-4),(r*1.14,Z+H+2)],boot)
    disc(x,y,Z+H-2,r*.82,shroud,2)
    screen('STANDBY',x,y-1,Z+H-2.4,65,65,crt)
    disc(x,y,Z+H-10,r*.82,clear,.2)
    for u,v in [(1281,404),(1417,404)]:
        phillips(*at(u,v,H),Z+H,2.6)
    x, y = at(1413,403,-30)
    rod((x,y,Z-32),(x,y,Z-14),9.6,boot,30,10.4)
    for i in range(20):
        a = tau*i/20
        box(x+9.9*cos(a),y+9.9*sin(a),Z-31,1.6,1.6,15,black,angle=a)
    label(x,y,Z-32,'PULL\nTO\nCAGE',3.6,white)
    x, y = at(1490,368,-8)
    k = scale(-8)
    box(x,y,Z-8,122*k,94*k,14,panel,3,bevel=1.6)
    heads(x,y,Z-8,52*k,38*k,2.7)
    box(x,y,Z-9,88*k,60*k,3,boot,3,bevel=1)
    box(x,y+1,Z-9.6,82*k,54*k,2,face,2)
    label(x,y-15*k,Z-9.6,'FUEL   FLOW',5.6,white)
    screen('FLOW',x,y+4*k,Z-9.9,60*k,24*k,crt)
    label(x,y+23*k,Z-9.6,'PPH',4.4,white)
    box(x,y+1,Z-12.4,82*k,54*k,.2,clear,2)

    # --- Integrated control panel, on the deep box of the head-up display --------------------------
    H = -100
    k = scale(H)
    cap_ = [(728,184),(736,167),(880,127),(1120,127),(1262,167),(1272,184),(1272,552),(728,552)]
    slab_of([at(*p,H+4) for p in cap_],Z+H+4,Z-6,hood)
    top_ = [at(*p,H) for p in cap_[:6]]
    # Sewn canvas over the edge.
    for (x,y),(a,b) in zip([at(728,192,H)]+top_,top_+[at(1272,192,H)]):
        rod((x,y,Z+H+2),(a,b,Z+H+2),2.5,canvas,10)
        n = max(2,int(hypot(a-x,b-y)/2.4))
        for i in range(n):
            t = (i+.5)/n
            box(x+(a-x)*t,y+(b-y)*t,Z+H-.9,.8,3.4,1,shroud,angle=atan2(b-y,a-x)+.4)
    slab_of([at(u,v,H+1) for u,v in [(738,178),(746,170),(882,133),(1118,133),(1254,170),(1262,178)]],Z+H+1,Z+H+8,rim)
    x, y = at(1000,362,H)
    box(x,y,Z+H-2,532*k,366*k,12,panel,5,bevel=2.4)
    for a,b in [(757,196),(1241,198),(771,524),(1221,524)]:
        phillips(*at(a,b,H),Z+H-2,7,rim)
    a, b = at(998,218,H)
    box(a,b,Z+H-6,452*k,68*k,6,panel,2,bevel=1.4)
    box(a,b-32*k,Z+H-6.6,446*k,1.6,1,worn,.4)
    def spot(u, v):
        return at(u,v,H)
    I = Z+H-2
    for u,word in [(809,'COM\n1'),(886,'COM\n2'),(961,'IFF'),(1037,'LIST'),(1112,'A-A'),(1187,'A-G')]:
        x, y = spot(u,222)
        disc(x,y,I-6,15,shroud,4)
        rod((x,y,I-17),(x,y,I-4),13.4,black,36,13.8)
        lathe(x,y,[(11.6,I-17.6),(12.6,I-18.4),(13.5,I-17.6),(13.6,I-13)],worn,48)
        disc(x,y,I-17.5,11.8,dark_key,1)
        label(x,y,I-17.6,word,8.4,white)
    keys = [('T-ILS','1'),('ALOW','2'),('','3'),('RCL',''),('STPT','4'),('CRUS','5'),('TIME','6'),('ENTR',''),('MARK','7'),('FIX','8'),('A-CAL','9'),('M-SEL','0')]
    for i,(word,n) in enumerate(keys):
        u, v = [834,905,975,1067][i%4]+(3 if i//4 == 2 else 1 if i//4 else 0), [293,363,430][i//4]
        if word == 'M-SEL':
            u = 1044
        x, y = spot(u,v)
        box(x,y,I-2,31,32,3,shroud,2,bevel=.8)
        box(x,y,I-14,26.4,27.4,12,worn,2.4,bevel=1.4)
        box(x,y,I-14.8,24.4,25.4,2,keypad,2,bevel=.8)
        if n:
            label(x,y-6.4,I-14.9,word,6.4,white)
            label(x,y+4.6,I-14.9,n,13,white)
            if n in '2468':
                label(x+9,y+6.4,I-14.9,'NWES'[int(n)//2-1],5,white)
        else:
            label(x,y,I-14.9,word,7,white)
    for u in (871,941,1010):
        for v in (293,363,430):
            x, y = spot(u,v)
            box(x,y,I-6,2.6,24,6,boot,.8)
    for u,v,h in [(758,283,130),(766,445,106),(1241,285,130),(1228,447,106)]:
        x, y = spot(u,v)
        h *= k
        box(x,y,I-1,19,h+7,4,shroud,1.6,bevel=.8)
        R = h*.62
        deep = R*cos(.92)
        rod((x-6.6,y,I+deep-3),(x+6.6,y,I+deep-3),R*.955,dim,64)
        n = int(h/3.1)
        for j in range(n):
            a = (j-(n-1)/2)*1.76/n
            box_y, box_z = y+R*sin(a), I+deep-3-R*cos(a)
            first = len(verts)
            box(0,0,-.2,14.6,1.75,4,wheel,.4,bevel=.4)
            c, d = cos(a), sin(a)
            for q in range(first,len(verts)):
                p = verts[q]
                verts[q] = (x+p[0],box_y+p[1]*c-p[2]*d*-1*-1,box_z+p[2]*c+p[1]*d)
    L = I
    tall(*spot(788,288),L,'SYM',9,11)
    label(*spot(764,363),L,'OFF',6.4,white)
    tall(*spot(800,367),L,'ICP',12.5,13.4)
    tall(*spot(794,438),L,'BRT',9,9.4)
    label(*spot(802,495),L,'OFF',6.4,white)
    tall(*spot(1210,290),L,'DEPR',8.4,9.4)
    tall(*spot(1198,291),L,'RET',8.4,9.4)
    tall(*spot(1132,383),L,'FLIR',8.6,10)
    tall(*spot(1203,422),L,'CONT',8.4,9)
    for a,b,c,d in [(1136,262,1133,342),(1131,426,1129,512)]:
        line(*spot(a,b),*spot(c,d),L-.3,white,1)
    x, y = spot(1166,305)
    disc(x,y,I-3,11.4,boot,3)
    rod((x,y,I-12),(x,y,I-2),9.4,keypad,30,9.8)
    label(x,y,I-12,'WX',6.8,white)
    for u,v in [(1165,385),(840,504)]:
        x, y = spot(u,v)
        box(x,y,I-2,22,41,3,shroud,2,bevel=.8)
        box(x,y,I-13,18,36,12,worn,2,bevel=1.4)
        box(x,y,I-13.6,16.4,34.4,2,keypad,1.6,bevel=.6)
        for d in (-1,1):
            plate([(x-3.4,y+d*4.4),(x+3.4,y+d*4.4),(x,y+d*12)],I-14,.5,white)
    # Four-way switch, and the two toggles.
    x, y = spot(942,498)
    disc(x,y,I-2,12,boot,2)
    disc(x,y,I-4,9.6,black,3)
    rod((x,y+9,I-32),(x,y,I-3),3.2,alloy,16,2.6)
    box(x,y+9.6,I-38,8,13,9,alloy,2,bevel=1.4)
    for d in (-1,1):
        plate([(x-3,y+d*15),(x+3,y+d*15),(x,y+d*20.4)],I-.3,.4,white)
    label(*spot(902,497),L,'RTN',7,white)
    label(*spot(984,497),L,'SEQ',7,white)
    label(*spot(1042,465),L,'DRIFT C/O',7,white)
    label(*spot(1088,497),L,'NORM',7,white)
    label(*spot(1042,531),L,'WARN RESET',7,white)
    label(*spot(1160,441),L,'GAIN',7,white)
    label(*spot(1195,476),L,'LVL',7,white)
    label(*spot(1157,508),L,'AUTO',7,white)
    for u,v in [(1041,492),(1157,470)]:
        switch(*spot(u,v),I,-.9,long=24)

    # --- Brow over the pedestal, with a cheek on each side ------------------------------------------
    B = -98
    slab_of(rounded([at(u,v,B) for u,v in [(748,640),(748,560),(1250,560),(1250,640),(1222,640),(1206,592),(792,592),(776,640)]],7),Z+B,Z+B+12,hood)
    slab_of([at(u,v,B) for u,v in [(752,560),(1248,560),(1240,592),(760,592)]],Z+B+6,Z+10,hood)
    for s in (-1,1):
        X = lambda u, v, h: at(1000+s*(u-1000),v,h)
        front = [X(1244,574,B),X(1250,640,B),X(1222,936,-3)]
        inner = [X(1216,592,B),X(1222,640,B),X(1206,936,-3)]
        slope = [Z+B,Z+B,Z-3]
        rows = []
        for (a,b,z) in zip(front,inner,slope):
            rows.append([(a[0],a[1],z+3),(a[0]-s*3,a[1],z),(b[0]+s*2,b[1],z),(b[0],b[1],z+3),(b[0],b[1],Z+12),(a[0],a[1],Z+12)])
        solid(rows,hood)
        for (a,_),(b,_) in zip(zip(front,slope),zip(front[1:],slope[1:])):
            pass
    x, y = at(1009,610,-90)
    box(x,y,Z-90,64,24,30,boot,1,bevel=1)
    box(x,y,Z-91,60,19,3,lens,.8)

    # --- Pedestal --------------------------------------------------------------------------------------
    pts = [at(768,560),at(1232,560),at(1218,930)]+[low(660,520),low(655,634),low(628,644),low(528,644),low(502,612),low(497,520)]+[at(780,930)]
    slab_of(pts,Z,Z+90,frame)
    def unit(u0, v0, u1, v1, h=-6, color=panel, f=at, r=2.6, screws=True, corner=3):
        a, b = f(u0,v0,h), f(u1,v1,h)
        x, y, w, t = (a[0]+b[0])/2, (a[1]+b[1])/2, abs(b[0]-a[0]), abs(b[1]-a[1])
        box(x,y,Z+h,w,t,12,color,corner,bevel=1.4)
        if screws:
            heads(x,y,Z+h,w/2-r*1.9,t/2-r*1.9,r)
        return x, y, w, t

    # Airspeed and altitude.
    unit(795,607,991,803)
    unit(1000,607,1198,803)
    KNOTS = table([(80,20),(150,91),(200,139),(300,193),(400,228),(500,262),(600,290),(700,314),(800,340),(850,352)])
    x, y = at(891,702,-6)
    r = 84*K*.985
    d = gauge(x,y,r,Z-6,False)
    scale_marks(x,y,d,r,KNOTS,[80,100,150,200,300,400,500,600,700,800],list(range(80,200,10))+list(range(200,850,10)),1.5,white,.15)
    words(x,y,d+.3,r*.72,KNOTS,[(150,'1.5')]+[(v*100,str(v)) for v in range(2,9)],9.6)
    label(x+3,y-r*.74,d+.3,'KNOTS\nx100',3.8,white)
    disc(x,y,d-.3,r*.58,panel,.6)
    scale_marks(x,y,d-.5,r*.57,lambda v: 190+(v-.5)*78,[.5,1,1.5,2],[.6,.7,.8,.9,1.1,1.2,1.3,1.4,1.6,1.7,1.8,1.9],.9,ivory,.2)
    words(x,y,d-.2,r*.38,lambda v: 190+(v-.5)*78,[(.5,'.5'),(1,'1.0'),(1.5,'1.5')],4.6,ivory)
    needle('MACH',x,y,d-1.6,r*.56,.1,3,ivory,0)
    needle('KNOTS',x,y,d-3.4,r*.96,.24,5,white,.12)
    label(*at(963,781,-6),Z-6,'SET\nINDEX',4.2,white)
    ribbed(*at(812,787,-6),Z-6,6.4,14)
    x, y = at(1099,702,-6)
    d = gauge(x,y,r,Z-6,False)
    scale_marks(x,y,d,r,lambda v: v*.36,range(0,1000,100),range(0,1000,20),1.6,white,.15)
    words(x,y,d+.3,r*.72,lambda v: v*36,[(i,str(i)) for i in range(10)],10.4)
    label(x+11,y-r*.34,d+.3,'ALT',9,white)
    box(x-9,y-1,d-.6,52,15.4,1,shroud,.6)
    screen('DRUM',x-9,y-1,d-.9,50,13.4,crt)
    label(x+24,y+13,d+.3,'IN.HG',2.8,white)
    box(x+22,y+19,d-.4,20,8,.8,shroud,.4)
    label(x+22,y+19,d-.5,'2992',6,white)
    label(x-13,y+13,d+.3,'1000 FT   100 FT',2.4,white)
    needle('ALTITUDE',x,y,d-3.2,r*.96,.26,4.6,white,.12)
    ribbed(*at(1026,782,-6),Z-6,9,15)
    switch(*at(1180,777,-6),Z-6,1,long=12)
    tall(*at(1193,768,-6),Z-6,'PNEU',3.8,5)
    label(*at(1164,798,-6),Z-6,'ELEC',4.6,white)

    # Angle of attack, attitude, vertical speed.
    for u0,u1,name,title,unit_ in [(795,886,'ALPHA','AOA','DEG'),(1104,1195,'CLIMB','VVI','1000 FPM')]:
        a = unit(u0,812,u1,1011,r=2.4)
        x, y = at((u0+u1)/2+(4 if name == 'CLIMB' else 0),912,-6)
        x += 0 if name == 'CLIMB' else 2
        w, t = 36*K, 124*K
        if name == 'ALPHA':
            tall(*at(815,877,-6),Z-6,'AOA',6.4,8)
            tall(*at(815,939,-6),Z-6,'DEG',4.4,5.4)
        else:
            tall(*at(1124,881,-6),Z-6,'VVI',6.4,8)
            tall(*at(1124,945,-6),Z-6,'1000FPM',3.6,4.6)
            x += 6
        box(x,y,Z-7,w+7,t+6,3,boot,2,bevel=1)
        screen(name,x,y,Z-7.4,w,t,crt)
        bezel(x,y,Z-7,w,t,1.6,4)
        box(x,y,Z-11.4,w,t,.2,clear)
        phillips(*at((u0+u1)/2,824,-6),Z-6,1.8)
    unit(895,812,1096,1011,r=3)
    x, y = at(995,908,-6)
    case = [(x+a*K,y+b*K) for a,b in [(-48,-78),(48,-78),(86,-44),(86,44),(52,92),(-52,92),(-86,44),(-86,-44)]]
    slab_of(case,Z-10,Z-4,boot)
    r = 63*K
    lathe(x,y,[(r-1,Z-9),(r,Z-16),(r+1,Z-17.4),(r+3.4,Z-17),(r+5,Z-14),(r+5.4,Z-8)],black)
    disc(x,y,Z-11,r,shroud,2)
    screen('ATTITUDE',x,y,Z-11.6,2*r-1,2*r-1,crt)
    disc(x,y,Z-16.4,r-.4,clear,.2)
    a, b = x, y+82*K
    box(a,b,Z-11.4,33,13,3,shroud,2)
    box(a,b-1,Z-12,29,5.6,1,pale,2.4)
    first = len(faces)
    disc(a,b-1,Z-12.6,2.3,boot,.8)
    moving.append(('Needle SLIP',dial_frame(a,b-31,Z-12),first,len(faces)))
    for v in (-1,1):
        line(a+v*4,b-4,a+v*4,b+2,Z-12.8,boot,.8)
    for q in range(3):
        box(a+(q-1)*9,b+4,Z-12,7,2.6,1,pale)
    ribbed(*at(1068,990,-6),Z-6,9.6,16)

    # Horizontal situation, the blank panel beside it and the fuel selector.
    x, y, w, t = unit(538.4,529.5,612.6,609.6,f=low,corner=3,r=3.2)
    a, b = low(576,567.5,-6)
    g = 58*1.42
    box(a,b,Z-8,g+12,g+8,4,boot,8,bevel=1.4)
    screen('COMPASS',a,b,Z-8.6,g,g,crt)
    bezel(a,b,Z-8,g+4,g+2,2.2,5)
    box(a,b,Z-13,g+4,g+2,.2,clear)
    for v,word in [(-1,'HDG'),(1,'CRS')]:
        ribbed(x+v*(w/2-10),y+t/2-10,Z-6,8.4,15)
    box(x,y+t/2-6,Z-8,10,8,4,keypad,1,bevel=.6)
    label(x,y+t/2-6,Z-8,'M',5,white)
    unit(501,529.5,536.6,605,f=low,r=3)
    pts = [low(u,v,-6) for u,v in [(614.4,529.5),(660,529.5),(656,628),(640,641),(616,641)]]
    slab_of(pts,Z-6,Z+4,panel)
    f = lambda u, v: low(u,v,-6)
    x, y = f(621,537)
    disc(x,y,Z-10,8,boot,5)
    rod((x,y,Z-17),(x,y,Z-9),5.4,phosphor,20,5.8)
    for u,v in [(645,536),(622,634),(645,625)]:
        phillips(*f(u,v),Z-6,2.8)
    tall(*f(619.6,583),Z-6,'FUEL QTY SEL',6,7.6)
    x, y = f(639,563)
    for i,word in enumerate(['RSVR','INT\nWING','EXT\nWING','EXT\nCTR','TEST','NORM']):
        a = [64,100,146,206,-34,28][i]
        u, v = way(a)
        label(x+u*26,y+v*21,Z-6,word,4.2,white)
        line(x+u*15,y+v*15,x+u*18,y+v*18,Z-6.3,white,1)
    first = len(faces)
    disc(x,y,Z-8,14,boot,3)
    rod((x,y,Z-15),(x,y,Z-8),11.6,grey,28,12.4)
    box(x,y,Z-25,8,24,10,grey,2.6,angle=.5,bevel=1.6)
    line(x,y,x+10*sin(.5),y-10*cos(.5),Z-25.4,white,1.4)
    label(*f(637,594),Z-6,'EXT\nFUEL TRANS\nNORM',4.4,white)
    switch(*f(636,609),Z-6,.8,long=18)
    label(*f(636,623),Z-6,'WING FIRST',4.4,white)
    # Pedal adjustment.
    a = low(527,630,-14)
    first = len(faces)
    box(a[0],a[1],Z-14,64,21,8,pale,9,angle=.10,bevel=2.4)
    label(a[0],a[1],Z-14,'PEDAL ADJ',10,boot,.10)
    x, y = low(578,630,-10)
    slab_of(rounded([(x-36,y-32),(x+36,y-32),(x+36,y+20),(x+24,y+36),(x-24,y+36),(x-36,y+20)],4),Z-10,Z+40,side)
    lathe(x,y,[(6,Z-37),(15,Z-37.6),(18,Z-36),(21,Z-31),(26,Z-28),(28.4,Z-25),(28.4,Z-19),(25,Z-14),(20,Z-9)],grey,56)
    disc(x,y,Z-37.4,7,alloy,2)

    # --- Vents behind the pedestal -----------------------------------------------------------------------
    for s in (-1,1):
        V = 70
        X = lambda u, v, h=V: at(1000+s*(u-1000),v,h)
        a, b = X(1216,742), X(1404,900)
        x0, x1 = sorted((a[0],b[0]))
        y0, y1 = a[1], b[1]
        slab_of([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],Z+V+44,Z+V+48,shroud)
        for i in range(4):
            y = y0+(y1-y0)*i/3
            solid([[(x0,y-3,Z+V+3),(x0,y+3,Z+V+3),(x0,y+3,Z+V+44),(x0,y-3,Z+V+44)],[(x1,y-3,Z+V+3),(x1,y+3,Z+V+3),(x1,y+3,Z+V+44),(x1,y-3,Z+V+44)]],bay)
        for i in range(4):
            u = x0+(x1-x0)*i/3
            solid([[(u-3,y0,Z+V),(u+3,y0,Z+V),(u+3,y0,Z+V+44),(u-3,y0,Z+V+44)],[(u-3,y1,Z+V),(u+3,y1,Z+V),(u+3,y1,Z+V+44),(u-3,y1,Z+V+44)]],bay)
        for i in range(4):
            y = y1+4+i*6.4
            rod((x0-2,y,Z+V-3-i*2.5),(x1+2,y,Z+V-3-i*2.5),4.4,bay,14)

    # --- Miscellaneous panel on its post, to the left ------------------------------------------------------
    M = -60
    post = [(232,650),(238,500),(262,440),(280,422),(354,422),(370,430),(378,560),(394,806),(382,905),(206,905),(203,840),(224,792)]
    slab_of([at(*p,M) for p in post],Z+M,Z+6,frame)
    sheet = [(238,652),(243,506),(266,448),(282,430),(350,430),(359,438),(365,560),(383,812),(376,840),(374,903),(214,903),(210,838),(230,794)]
    slab_of([at(*p,M-3) for p in sheet],Z+M-3,Z+M+2,panel)
    border([at(*p,M-3) for p in [(241,652),(246,508),(268,451),(283,433),(349,433),(356,440)]],Z+M-3.2,worn,.6,False)
    f = lambda u, v: at(u,v,M-3)
    D = Z+M-3
    def tag(u, v, word, size=5.6):
        label(*f(u,v),D,word,size,white)
    tag(313,469,'RF\nNORM')
    tall(*f(340,503),D,'QUIET',5.2,6.6)
    tag(317,529,'SILENT',5)
    tag(321,555,'ECM')
    border([f(299,534),f(303,611),f(349,612)],D-.3,white,.7,False)
    tag(277,578,'LASER\nARM')
    tag(280,636,'OFF',5)
    tag(327,626,'ALT REL')
    tag(306,699,'MASTER ARM')
    tag(341,729,'OFF',5)
    tag(309,753,'SIMULATE',5)
    line(*f(243,761),*f(366,761),D-.3,white,.8)
    tag(339,794,'ADV\nMODE',5.6)
    tag(246,840,'ROLL\nHDG SEL',5.2)
    tag(277,873,'ATT\nHOLD',5.2)
    tag(251,897,'STRG SEL',5.2)
    tag(317,840,'PITCH\nALT HOLD',5.2)
    tag(347,873,'A/P\nOFF',5.2)
    tag(322,897,'ATT HOLD',5.2)
    tall(*f(217,875),D,'MISC',6.4,8.4)
    for (u,v),w,l in [((317,502),-.2,-.8),((280,607),-1,-.3),((309,727),0,-1),((249,872),-1,-.4),((321,872),-1,-.4)]:
        switch(*f(u,v),D,w,l,long=22)
    x, y = f(321,581)
    disc(x,y,D-2,9.6,boot,3)
    rod((x,y,D-7),(x,y,D-2),7.4,paint('ECM green','2c3b31'),24,8)
    lathe(x,y,[(7,D-6),(7.6,D-7.4),(8.8,D-7),(9.4,D-1)],rim,32)
    x, y = f(330,652)
    disc(x,y,D-2,9,boot,3)
    rod((x,y,D-8),(x,y,D-2),7,red,28,7.4)
    x, y = f(297,793)
    box(x,y,D-3,27,24,4,boot,1,bevel=.8)
    for v,word in [(-5.4,'ACTIVE'),(5.4,'STBY')]:
        box(x,y+v,D-5,23,9.8,3,dark_key,.8,bevel=.5)
        label(x,y+v,D-5,word,4.4,dim)
    for u,v in [(255,515),(361,816),(352,445),(222,826)]:
        phillips(*f(u,v),D,3)

    # --- Engine instruments on the right post -----------------------------------------------------------------
    E = -22
    post = [(1582,414),(1644,414),(1697,462),(1720,625),(1744,765),(1777,808),(1783,916),(1610,916),(1608,868),(1587,831)]
    slab_of([at(*p,E) for p in post],Z+E,Z+8,frame)
    f = lambda u, v: at(u,v,E)
    D = Z+E
    k = scale(E)
    OIL = lambda v: 120+v*3
    NOZ = lambda v: 70+v*2.22
    RPM = table([(0,-10),(20,24),(40,66),(60,112),(70,149),(80,184),(90,228),(100,274),(110,314)])
    HEAT = table([(200,108),(300,129),(400,151),(500,171),(600,194),(700,216),(800,274),(900,325),(1000,380),(1100,402),(1200,423)])
    x, y = f(1632,475)
    r = 34*k
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r,OIL,range(0,101,20),range(0,101,5),1.2,white,.2)
    words(x,y,d+.3,r*.62,OIL,[(v,str(v)) for v in range(0,101,20)],4.8)
    label(x,y+5.4,d+.3,'OIL',3,white)
    flat_needle('OIL',x,y,d-2.4,r*.9,4)
    disc(x,y,d-3.6,3.4,boot,2)
    x, y = f(1646,567)
    r = 45.5*k
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r,NOZ,range(0,101,20),range(0,101,10),1.3,white,.17)
    words(x,y,d+.3,r*.66,NOZ,[(v,str(v)) for v in range(0,101,20)],5.6)
    label(x,y-r*.56,d+.3,'NOZ POS',5.4,white)
    label(x,y-r*.36,d+.3,'% OPEN',3.8,white)
    flat_needle('NOZ',x,y,d-2.4,r*.92,5)
    disc(x,y,d-3.8,4.6,boot,2.4)
    x, y = f(1658,691)
    r = 57*k
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r,RPM,range(0,111,10),list(range(0,61,5))+list(range(60,111,1)),1.3,white,.17)
    words(x,y,d+.3,r*.68,RPM,[(v,str(v)) for v in (0,20,40,60,70,80,90,100,110)],6)
    label(x,y-r*.42,d+.3,'RPM',5,white)
    label(x,y-r*.27,d+.3,'PERCENT',3.6,white)
    flat_needle('RPM',x,y,d-2.6,r*.94,5.4)
    disc(x,y,d-4,5,boot,2.4)
    x, y = f(1683,825)
    r = 60*k
    d = gauge(x,y,r,D,False)
    scale_marks(x,y,d,r,HEAT,range(200,1201,100),list(range(200,700,50))+list(range(700,1001,10))+list(range(1000,1201,20)),1.3,white,.16)
    words(x,y,d+.3,r*.69,HEAT,[(v*100,str(v)) for v in range(2,13)],6)
    label(x,y-r*.43,d+.3,'FTIT',6.4,white)
    label(x,y-r*.26,d+.3,'°C×100',3.8,white)
    flat_needle('FTIT',x,y,d-2.6,r*.94,5.4)
    disc(x,y,d-4,5.2,boot,2.4)
    for u,v in [(1592,428),(1772,905)]:
        phillips(*f(u,v),D,2.4)

# --- Head-up display: two posts, its glass and the lens under it ----------------------------------------
# The glass leans toward the pilot, from (y 158, z 762) to (y -84, z 716).
FOOT, HEAD = (158,762), (-84,716)
def rail(t):
    """Height and depth of the glass, from 0 at its foot to 1 at the top of the posts."""
    return FOOT[0]+(HEAD[0]-FOOT[0])*t, FOOT[1]+(HEAD[1]-FOOT[1])*t
for s in (-1,1):
    # Post: a tapered plate, deeper at its foot, that carries an inner channel for the glass.
    rows = []
    for t,x,wide,ahead,behind in [(-.12,138.5,16,30,66),(.02,140.5,15,30,62),(.3,143,14,27,48),(.62,146.5,13,24,36),(.98,150,12,20,27),(1.0,150,10,18,25)]:
        y, z = rail(t)
        rows.append([(s*(x-wide/2),y,z-ahead),(s*(x+wide/2-3),y,z-ahead),(s*(x+wide/2),y,z-ahead+3),(s*(x+wide/2),y,z+behind),(s*(x-wide/2),y,z+behind)])
    solid(rows,posts)
    rows = []
    for t,x in [(0,130),(.5,134.6),(.97,139)]:
        y, z = rail(t)
        rows.append([(s*(x-3.4),y,z-13),(s*(x+4),y,z-13),(s*(x+4),y,z+16),(s*(x-3.4),y,z+16)])
    solid(rows,boot)
    for t in (.12,.42,.72,.93):
        y, z = rail(t)
        x = 139+t*11
        rod((s*(x+5),y,z-2),(s*(x+8.4),y,z-2),4.6,rim,6)
        rod((s*(x-9.6),y,z-9),(s*(x-8),y,z-9),2.6,worn,10)
        box(s*x,y,z-30+t*10,5,5,3,rim,2.4)
    # Clamp at the middle, and the bracket of the foot.
    y, z = rail(.55)
    box(s*146,y,z-27,14,26,30,posts,2,bevel=1)
    box(s*138,176,716,22,42,70,boot,3,bevel=2)
    # Cable of the indexer.
    path = [(s*(150+12*i),y_,z_) for i,(y_,z_) in enumerate([(128,752),(136,750),(141,744),(140,736),(134,730)])]
    for p,q in zip(path,path[1:]):
        rod(p,q,2.2,boot,8)

    # Angle of attack or refuelling indexer: a deep box turned to the pilot.
    X = s*186
    with turned(X,718,s*radians(9)):
        box(X,160,714,33,20,46,hood,2,bevel=1.4)
        box(X,147,719,28,10,38,hood,1,bevel=1)
        box(X,112,722,35,66,34,black,2,bevel=1.4)
        for a,b,c,d in [(-17,111,3,68),(17,111,3,68),(0,77.5,37,3)]:
            box(X+a,b,690,c,d,36,hood,.6,bevel=.6)
        box(X,112,721,31,62,2,shroud,1)
        rod((X+s*17,107,708),(X+s*27,107,708),2.4,grey,10)
        rod((X+s*25,107,708),(X+s*29,107,708),4,rim,8)
        for y in (92,112,132):
            box(X,y,719.6,22,17,2,dark_key,1)
        if s < 0:
            ring(X,112,718.8,6.4,1.8,paint('AoaOnSpeed','2c6531'),.8,36)
            for v,mat in [(1,paint('AoaLow','ffd761',1.8)),(-1,paint('AoaHigh','832b25'))]:
                for u in (-1,1):
                    line(X+u*1.8,112+v*(14 if v > 0 else 26),X+u*6.4,112+v*(26 if v > 0 else 14),718.8,mat,2.2)
        else:
            for i,(name,word,col) in enumerate([('Ready','RDY','46505e'),('Air','AR','38503f'),('Disconnect','DISC','5a3a34')]):
                label(X,92+i*20,719.6,word,7 if len(word) < 4 else 5.6,paint('Refuel'+name,col))

# Clear glass with a round top.
def pane(d, grow=0):
    pts = []
    for t,x in [(0,127),(.5,131.6),(1,136)]:
        y, z = rail(t)
        pts.append((x+grow,y,z+d))
    n = 24
    for i in range(n+1):
        a = tau/4*(1-2*i/n)
        x = (136+grow)*sin(a)
        t = 1+(.112+grow*.004)*(1-(x/(136+grow))**2)**.8
        y, z = rail(t)
        pts.append((x,y,z+d))
    for t,x in [(1,136),(.5,131.6),(0,127)]:
        y, z = rail(t)
        pts.append((-x-grow,y,z+d))
    return pts
near, far = pane(0), pane(3.2)
solid([near,far],glass)
edge_paint = paint('Glass edge', '5f7f74', .1, .0, .3)
for a,b in zip(near[3:27],near[4:28]):
    p, q = Vector(a)+Vector((0,0,1.6)), Vector(b)+Vector((0,0,1.6))
    rod(p,q,1.3,edge_paint,6)
# What the glass mirrors: the round lens in the deck, with its strut camera before it.
rod((0,176,826),(0,186,826),70,shroud,64) # Clear of the keypad, which leans over it.
lathe_z = [(70,176),(74,172),(80,172),(84,178),(86,188)]
loft([[(r*cos(i*tau/64),y,826+r*sin(i*tau/64)) for i in range(64)] for r,y in lathe_z],black,True,False)
box(0,146,700,26,26,40,hood,3,bevel=2)
box(0,140,699,18,8,4,shroud,2)
box(0,190,706,276,20,210,hood,4)

build('Falcon instruments', 'models/interior/viper_front.glb', lit=True)

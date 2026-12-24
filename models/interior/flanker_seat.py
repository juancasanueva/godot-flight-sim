"""Su-35S seat: quilted canvas, twin red handles, straps, frame, and the bulkhead behind it.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from math import cos, exp, floor, pi, sin, tau, radians
from pathlib import Path
import sys
import bpy
from mathutils import noise

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import tray_kit
from tray_craft import *

tray_kit.PRINTED = True

for coat,rgb in [(shell,'4b7084'),(rail,'26282a'),(rim,'5f625c'),(rubber,'1b1c1c'),(nickel,'b9b6ac'),(red,'96161a'),(ink,'e9e8de')]:
    recolor(coat,rgb)
steel = paint('Machined edges', 'a3a49a', .4, .45)
shroud = paint('Shroud', '0b0b0b', .02, .95, .02)
canvas = paint('Satin nylon', '4c412b', .0, .95)
hem = paint('Cushion seam', '40361f', .0, .9)
piping = paint('Cover seams', '3a3120', .0, .85)
green = paint('Seat cover', '4d5a34', .0, .9)
webbing = paint('Blue webbing', '55564f', .0, .85)
paint('Trim', '665a40', .0, .9) # The stitches.
pad = paint('Head pads', '232422', .02, .75)
casting = paint('Seat castings', '3a3f43', .3, .5)
fitting = paint('Brushed steel', '9fa3a6', .5, .38)
sheet_ = paint('Side panels', '52788c', .15, .6)
olive = paint('Unit frame', '4a4b41', .15, .55)
brass = paint('Brass', 'a87a32', .6, .35)
stitch = named('Trim')

FLOOR, BACK = -908, -456


# --- Quilted canvas ----------------------------------------------------------------------------------------
def quilt(place, w, l, thick, mat, cell, roll=44, step=3.8, corner=26, valley=0):
    """Padded cloth sewn in diamonds. `place(x, y, h)` lays a point of it, h above its base."""
    a, b = w/2, l/2
    du, dv = cell
    norm = 1/(1/du**2+1/dv**2)**.5
    sewn = du < w # A pad smaller than a diamond has no seams.
    def height(x, y):
        # Distance to the rounded outline.
        p, q = max(0,abs(x)-(a-corner)), max(0,abs(y)-(b-corner))
        d = corner-(p*p+q*q)**.5 if p and q else min(a-abs(x),b-abs(y))
        rise = 1-(1-max(0,min(1,d/roll)))**2.6
        u, v = x/du+y/dv, x/du-y/dv
        near = min(abs(u-round(u)),abs(v-round(v)))*norm if sewn else 99
        puff = 1-(1-min(1,near/30))**2.2
        # Cloth drawn in by the thread, and slack between its lines.
        pucker = noise.noise(Vector((x*.16,y*.16,7)))*exp(-(near/9)**2)*1.7
        slack = noise.noise(Vector((x*.012,y*.014,3)))*5+noise.noise(Vector((x*.04,y*.036,9)))*1.8
        dip = valley*exp(-(x/36)**2)*min(1,max(0,(y+b*.6)/90))
        return rise*(thick-9+9*puff+pucker+slack-dip)
    n, m = round(w/step), round(l/step)
    first = len(vertices)
    def outline_(x, y):
        """Draw the corners of the grid in."""
        p, q = abs(x)-(a-corner), abs(y)-(b-corner)
        if p > 0 and q > 0:
            k = max(p,q)/(p*p+q*q)**.5
            x, y = (a-corner+p*k)*(1 if x > 0 else -1), (b-corner+q*k)*(1 if y > 0 else -1)
        return x, y
    grid = [[outline_(-a+w*i/n,-b+l*j/m) for i in range(n+1)] for j in range(m+1)]
    for row in grid:
        vertices.extend(Vector(place(x,y,height(x,y))) for x,y in row)
    o, r, u = [Vector(place(*p)) for p in ((0,0,0),(1,0,0),(0,1,0))]
    up = Vector(place(0,0,1))-o
    turn = (r-o).cross(u-o).dot(up) < 0
    for j in range(m):
        for i in range(n):
            p = first+j*(n+1)+i
            ids = (p,p+1,p+n+2,p+n+1)
            face(ids[::-1] if turn else ids,mat,True)
    # Thread along the seams.
    for s in (-1,1) if sewn else ():
        for k in range(-9,10):
            way = Vector((s*du,dv)).normalized(); side = Vector((-way.y,way.x))*.55
            start = Vector((k*du,0))
            t = -(a+b)
            while t < a+b:
                c, t = start+way*t, t+7.4
                if abs(c.x) > a-14 or abs(c.y) > b-14 or abs(c.x)+abs(c.y) > a+b-corner*1.4:
                    continue
                pts = [c-way*2.1-side,c+way*2.1-side,c+way*2.1+side,c-way*2.1+side]
                f = len(vertices)
                vertices.extend(Vector(place(p.x,p.y,height(p.x,p.y)+1)) for p in pts)
                face(tuple(range(f,f+4))[::-1] if turn else tuple(range(f,f+4)),stitch)
    # Bound edge.
    around = [Vector(place(x,y,1.4)) for x,y in rounded([(-a,-b),(a,-b),(a,b),(-a,b)],corner,6)]
    tube(around+around[:1],3,piping,8)
    return height


# --- Pan and cushion ------------------------------------------------------------------------------------------
W, L, MID, LOW = 392, 396, 62, -702


def on_pan(x, y, h):
    """The cushion rises toward the knees and gives way where the pilot sits."""
    seat = 15*exp(-((abs(x)-84)/76)**2-((y+34)/110)**2)*min(1,h/30)
    return x, MID+y, LOW+h+10*max(0,y/198)**2*min(1,h/30)-seat


def pan():
    loft([[(x,y,z) for x,y in rounded([(-184,-150),(184,-150),(184,250),(-184,250)],14,4)] for z in (FLOOR,-722)],casting,False)
    loft([[(x*k,y,z) for x,y in rounded([(-200,-150),(200,-150),(200,264),(-200,264)],20,5)] for z,k in ((-730,1),(-703,1),(-701,.985))],casting,False)
    # Lid of the box that goes with the pilot, seen under the front of the cushion.
    box(0,254,-742,330,8,120,olive,3)
    for x in (-140,-70,70,140):
        with local(x,258,-800), local(0,0,0,-tau/4,'X'):
            turned(0,0,[(11,0),(11,3),(9,4.4),(6,4)],steel,24)
            small(0,0,4.6,4)


def top(x, y):
    """Height of the canvas at a place."""
    return on_pan(x,y-MID,cushion(x,y-MID))[2]


# --- Twin handles ---------------------------------------------------------------------------------------------
def handles():
    box(0,298,-712,150,72,196,casting,8)
    box(0,298,-706,138,60,8,rubber,8)
    for s in (-1,1):
        rod((s*52,298,-707),(s*52,298,-703),8,steel,20)
        small(s*52,298,4.4,-702)
    # They lean away, so that their legends face the pilot.
    with local(0,284,-706), local(0,0,0,1.02,'X'):
        for s in (-1,1):
            path = rounded([(s*8,-14),(s*8,40),(s*13,56),(s*86,78),(s*95,60),(s*36,4),(s*27,-14)],15,7)[7:-7]
            path = [(s*8,-14)]+[(p[0],p[1]) for p in path]+[(s*27,-14)]
            tube([(x,y,0) for x,y in path],5.6,red,20)
            # Flat web across the top with the words.
            tilt = s*.292
            with local(s*49,68.4,0,tilt):
                loft([[(u,v,z) for u,v in rounded([(-34,-9),(33,-9),(35,8),(-33,8)],5,4)] for z in (-4.4,4.6,5.8)],red,False)
                say(0,3,'ТЯНУТЬ ТОЛЬКО',4.4,6)
                say(0,-3.8,'ПРИ КАТАПУЛЬТИРОВАНИИ',3.6,6)
            turned(s*17.5,0,[(15,-9),(15,-3),(13,0),(10,1)],rubber,28)
            for u in (8,27):
                rod((s*u,-16,0),(s*u,-4,0),7.6,fitting,20)


# --- Sides of the seat ------------------------------------------------------------------------------------------
def sides():
    for s in (-1,1):
        loft([[(s*x,y,z) for y,z in rounded([(-230,FLOOR+20),(262,FLOOR+20),(270,-730),(236,-672),(-230,-650)],16,5)][::s] for x in (199,226)],casting,False)
        tube([(s*226,-220,-656),(s*226,228,-676),(s*226,262,-730)],3,steel,10)
        for i in range(7):
            with local(s*226,-190+i*66,-690), local(0,0,0,s*tau/4,'Y'):
                small(0,0,4,0)
        for i,y in enumerate((-150,-20,110)): # Pressed stiffeners.
            loft([[(s*x,y+v*k,-790+z*k) for v,z in rounded([(-46,-60),(46,-60),(46,60),(-46,60)],16,5)][::s] for x,k in ((226,1),(229,.94),(229.6,.8))],casting,False)
    # Right: lever that locks the shoulders. Left: height of the seat.
    with local(214,204,-672):
        box(0,0,6,18,64,10,rail,3)
        tube([(0,-14,4),(1,-6,34),(3,16,70)],5,fitting,16)
        loft([oval(3+t*2,18+t*8,70+t*34,a,b,26,.8) for t,a,b in ((-.1,4,4),(0,9,7),(.3,10,8),(.8,10,8),(1,7,6),(1.05,2,2))],rim)
    with local(-214,196,-674):
        box(0,0,8,18,56,12,rail,3)
        turned(0,6,[(8,8),(8,11),(6.6,12),(5,11.4)],steel,24)
        loft([oval(0,6+(z-10)*.3,z,r,r,18) for z,r in ((10,2.4),(20,2.8),(28,4),(31,3),(32,1.2))],red)
    box(-214,96,-660,20,90,12,rail,3)
    say(-214,96,'ВЫСОТА СИДЕНЬЯ',3,-659.6)


# --- Back, head box, booms ------------------------------------------------------------------------------------
def lean(z):
    """Depth of the back at a height."""
    return -196-(z+225)*.30


def slab_(x, y, z, w, h, depth, coat, r=6):
    """Upright pressing that follows the lean of the seat."""
    pts = rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,4)
    loft([[(x+u,lean(z+v)+y+d,z+v) for u,v in pts][::-1] for d in (-depth/2,depth/2)],coat,False)


def on_back(x, z, y=0):
    return lambda u,v,h: (x+u,lean(z+v)+y+h,z+v)


def back():
    slab_(0,-44,-330,384,820,60,casting,16)
    quilt(on_back(0,-486,-16),344,396,40,canvas,(108,150),40,4.6)
    quilt(on_back(0,-224,-16),344,110,34,canvas,(108,150),34,4.6)
    # Head box between the two booms that steady the seat after it has left.
    slab_(0,-20,28,300,300,120,casting,34)
    slab_(0,42,36,264,236,14,rail,26)
    quilt(on_back(0,34,48),236,206,30,pad,(400,900),40,5)
    for s in (-1,1):
        a, b = Vector((s*188,lean(-690)-30,-690)), Vector((s*188,lean(196)-30,196))
        way = (b-a).normalized()
        rod(a,b,29,casting,36)
        for t,r in ((.10,31.5),(.36,31.5),(.62,31.5),(.84,31.5)):
            p = a.lerp(b,t)
            rod(p-way*8,p+way*8,r,rim,36)
        rod(b,b+way*18,25,fitting,36); rod(b+way*18,b+way*30,18,shroud,30)
        # Cheeks beside the head.
        slab_(s*140,52,24,34,190,64,casting,10)
        slab_(s*140,86,24,26,170,8,pad,8)
        box(s*188,lean(-250)+6,-160,26,20,120,rail,4)


def straps():
    for s in (-1,1):
        # Lap belt, its buckle and tab, on the canvas.
        lay = [(168,96),(148,104),(128,112),(106,120),(88,126)]
        run = arc([(s*222,70,-742),(s*214,78,-694),(s*194,88,-660)]+[(s*x,y,top(s*x,y)+4) for x,y in lay])
        ribbon([(p,(0,1,0)) for p in run],46,webbing)
        with local(s*84,128,top(s*84,128)+8,(0 if s < 0 else tau/2)+s*.3):
            loft([[(u,v,d) for u,v in rounded([(-34,-23),(18,-28),(36,-18),(36,18),(18,28),(-34,23)],8)] for d in (-2.6,2.6)],fitting,False)
            box(-14,0,3.4,24,36,2,rail,3)
            rod((-14,-21,5),(-14,21,5),5,steel,16); rod((4,-24,4),(4,24,4),4,steel,14)
            box(22,0,4,16,26,3,red,3)
        # Shoulder strap from the head box down to the lap.
        run = arc([(s*58,lean(-110)+44,-112),(s*62,lean(-150)+52,-150),(s*72,lean(-240)+38,-240),(s*82,lean(-330)+38,-330),(s*88,lean(-392)+34,-388)])
        ribbon([(p,(1,0,0)) for p in run],44,webbing)
        x, z = s*90, -414
        slab_(x,36,z,54,58,10,fitting,8)
        y = lean(z)+38
        for h in (-18,16):
            rod((x-26,y+10,z+h),(x+26,y+10,z+h),7,steel,28)
        run = arc([(s*91,lean(-440)+36,-438),(s*95,lean(-520)+36,-520),(s*100,lean(-600)+38,-596),(s*106,lean(-650)+58,-640),(s*110,24,top(s*110,24)+5)])
        ribbon([(p,(1,0,0)) for p in run],44,webbing)
        # Quilted garters for the legs, stowed before the cushion.
        quilt(lambda u,v,h: (s*128+u,300+v-h*.3,-742+h-v*.5),92,74,26,green,(26,38),16,3)
        tube(arc([(s*128,322,-744),(s*132,340,-800),(s*120,330,-880)],6),6,rubber,14)


# --- Bulkhead and what stands behind --------------------------------------------------------------------------
def behind():
    arch = [(505*cos(i*pi/40),-190+92*sin(i*pi/40)) for i in range(41)]
    wall = [(-560,FLOOR-20),(560,FLOOR-20),(560,-268),(505,-262)]+arch+[(-505,-262),(-560,-268)]
    loft([[(x,y,z) for x,z in wall][::-1] for y in (BACK-14,BACK)],shell,False)
    tube([(x,BACK+2,z) for x,z in arch],7,sheet_,12)
    for x in (-430,-300,300,430):
        box(x,BACK+10,-215,20,20,680,shell,2)
        for i in range(16):
            for u in (-15,15):
                with local(x+u,BACK,-240-i*40), local(0,0,0,-tau/4,'X'):
                    small(0,0,3,0)
    for s in (-1,1): # Louvres over the equipment bay, and its boxes.
        box(s*365,BACK+8,-300,104,10,150,rail,3)
        for i in range(7):
            with local(s*365,BACK+9,-318-i*19), local(0,0,0,.5,'X'):
                box(0,0,0,92,14,2,rim)
        box(s*365,BACK+40,-520,108,64,150,olive,5)
        for u in (-42,42):
            for z in (-532,-658):
                with local(s*365+u,BACK+72,z), local(0,0,0,-tau/4,'X'):
                    small(0,0,4,0)
        with local(s*365,BACK+72,-600), local(0,0,0,-tau/4,'X'):
            turned(-18,0,[(15,0),(15,8),(12,10),(9,9)],steel,28)
            turned(20,0,[(12,0),(12,8),(10,10),(7,9)],steel,28)
        tube(arc([(s*347,BACK+80,-600),(s*330,BACK+110,-640),(s*310,BACK+90,-760),(s*300,BACK+30,-880)],8),8,rubber,14)
        tube(arc([(s*385,BACK+80,-600),(s*400,BACK+104,-650),(s*404,BACK+70,-780),(s*400,BACK+30,-890)],8),6,rubber,14)
    # Top of the bay under the canopy.
    rows = []
    for y,k,z in ((BACK-14,1,0),(BACK-60,1,12),(BACK-240,1,14),(BACK-420,.98,-6)):
        rows.append([(x*k,y,h+z) for x,h in arch])
    loft(rows+[[(x*.9,BACK-430,h-60) for x,h in arch]],sheet_,False)
    for s in (-1,1):
        box(s*150,BACK-150,-52,120,170,60,olive,8)
        for y in (-200,-100):
            rod((s*90,BACK+y,-62),(s*210,BACK+y,-62),5,steel,14)
    tube(arc([(-90,BACK-150,-70),(-40,BACK-120,-64),(40,BACK-180,-64),(90,BACK-150,-70)],8),9,rubber,16)


pan()
cushion = quilt(on_pan,W,L,62,canvas,(108,150),valley=9)
handles()
sides()
back()
straps()
behind()

build('Flanker seat', str(Path(__file__).with_suffix('.glb')), 'Flanker', lit=True)

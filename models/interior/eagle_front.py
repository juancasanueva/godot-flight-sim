"""F-15EX front: glareshield, keypad unit, the large display between its keys, the units around
it, pedestal and the narrow head-up display.

Run from repo root in Blender. As on the F-15E the panel leans 13.4 degrees: everything but the
head-up display is drawn in the frame of the panel (millimetres right, down and forward from the
eye, forward being square to the panel) and tipped to the axes of the aircraft as a whole. Places
come from a photograph of the maker, taken from about the pilot's eye.
"""
from contextlib import contextmanager
from math import cos, sin, tau, radians
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
import front_kit
from front_craft import *

front_kit.PRINTED = True

# Charcoal all over; only the keys beside the display are lilac.
for coat,rgb in [(frame,'585a5e'),(rim,'707275'),(screw,'757471'),(panel,'424448'),(hood,'464544'),(boot,'2e3033'),(black,'27282c'),(face,'121416'),
        (key,'868ba6'),(alloy,'b6b5b0'),(caution,'8a6a22'),(red,'a9291f'),(yellow,'d8901c')]:
    recolor(coat,rgb)
grey = paint('Phosphate', '8a8d92', .11, .5, .42)
pale = paint('Knobs', '9a9b9d', .16, .05, .5)
clear = paint('Gauge glass', '9fb0b0', .0, .0, .1)
shroud = paint('Shroud', '0b0b0c', .02, .0, .95)
worn = paint('Machined edges', '9b9a95', .10, .5, .4)
dark_key = paint('Legend caps', '2f3134', .1, .0, .5)
tin = paint('Unit frame', '525458', .11, .2, .55)
olive = paint('Olive drab', '505146', .1, .2, .6)
brass = paint('Brass', '8f7a5b', .1, .6, .4)
orange = paint('Orange band', 'd77a1e', .1, .0, .5)
snow = paint('White keys', 'c9c7bf', .1, .0, .5)
seam = paint('Glass edge', '152023', .06, .1, .3)
bronze = paint('Bronze rim', '6d665b', .1, .4, .45)
GREEN, AMBER, RED = '3fae5e', 'd8902a', 'd8452c'

TILT = radians(13.4)
BOARD = 800 # The sheets beside the display.
MIDDLE = 171 # Height of the display's middle.


# --- Small parts ------------------------------------------------------------------------------------
def head(x, y, z, r=2.6):
    phillips(x,y,z,r,screw)


def unit(points, z, color=panel, depth=16, holds=(), r=2.5):
    """Case of any outline with the screws that hold it."""
    casting(points,z,depth,color,1.1)
    for x,y in holds:
        head(x,y,z,r)


def plain(x0, y0, x1, y1, corner=3):
    return ringed((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,corner,3)


def dome(x, y, z, r=3.6):
    """Black round head on a sheet."""
    disc(x,y,z-.5,r*1.3,boot,1)
    lathe(x,y,[(.05,z-3),(r*.5,z-2.8),(r*.86,z-2),(r,z)],screw,16)


def arrowed(x, y, z, r, long, angle, name=None, color=None):
    """Grey fluted knob with a bright pointer along its top."""
    disc(x,y,z-1.2,r+1.8,boot,3)
    first = len(faces)
    color = pale if color is None else color
    rows = []
    n = 11
    for d,k,deep in [(long,.80,.02),(long-1.2,.93,.06),(long*.5,1,.12),(3,1.02,.12),(2.6,1.16,0),(0,1.18,0)]:
        rows.append([(x+r*k*(1-deep*(.5-.5*cos(n*a)))*cos(a),y+r*k*(1-deep*(.5-.5*cos(n*a)))*sin(a),z-d) for a in [i*tau/(4*n) for i in range(4*n)]])
    loft(rows,color,True)
    u, v = way(angle)
    a, b = -v, u
    top = z-long
    bar = [(x+a*p+u*q,y+b*p+v*q) for p,q in [(-r*.30,-r*.62),(r*.30,-r*.62),(r*.34,r*.62),(0,r*1.04),(-r*.34,r*.62)]]
    solid([[(*p,top-3) for p in bar],[(*p,top+2) for p in bar]],color)
    line(x-u*r*.2,y-v*r*.2,x+u*r*.86,y+v*r*.86,top-3.4,shroud,1.5)
    line(x-u*r*.1,y-v*r*.1,x+u*r*.84,y+v*r*.84,top-3.6,white,.7)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def milk(x, y, z, r, long):
    """Pale round knob with fine flutes."""
    disc(x,y,z-1.2,r+1.6,boot,3)
    n = 30
    rows = []
    for d,k,deep in [(long,.86,0),(long-1,.97,.02),(long*.6,1,.05),(1,1,.05),(0,1,0)]:
        rows.append([(x+r*k*(1-(deep if i%2 else 0))*cos(i*tau/(2*n)),y+r*k*(1-(deep if i%2 else 0))*sin(i*tau/(2*n)),z-d) for i in range(2*n)])
    loft(rows,pale)


def block_tip(x, y, z, way_=1):
    """Toggle with a square grey end."""
    disc(x,y,z-1,8,boot)
    ring(x,y,z-5,6.8,2.4,alloy,5,24)
    disc(x,y,z-3,4.4,shroud)
    d = -7*way_
    rod((x,y+d*.8,z-22),(x,y,z-3),2.6,alloy,14,2.2)
    box(x,y+d*1.3,z-36,9,9,15,pale,1.4,bevel=1)


def slanted(x0, y0, x1, y1, z, colors, step=9, lean=.8):
    """Diagonal bars over a plate, in turn of the given colours."""
    box((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,1,colors[0])
    h = y1-y0
    u, i = x0-h*lean-step, 0
    while u < x1:
        i += 1
        color = colors[i%len(colors)]
        poly = [(u,y1),(u+step,y1),(u+step+h*lean,y0),(u+h*lean,y0)]
        u += step
        if color == colors[0]:
            continue
        for s,edge in ((1,x0),(-1,x1)):
            out = []
            for p,q in zip(poly,poly[1:]+poly[:1]):
                a, b = s*(p[0]-edge), s*(q[0]-edge)
                if a >= 0:
                    out.append(p)
                if (a < 0) != (b < 0):
                    k = a/(a-b)
                    out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
            poly = out
            if not poly:
                break
        if len(poly) > 2 and abs(sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))) > 1:
            plate(poly,z-.2,.3,color)


@contextmanager
def rolled(x, y, angle):
    """Turn what the block draws about an axis that points at the pilot."""
    first = len(verts)
    yield
    c, s = cos(angle), sin(angle)
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (x+(a-x)*c-(b-y)*s,y+(a-x)*s+(b-y)*c,d)


# --- Sheets, glareshield and pedestal ----------------------------------------------------------------
# Lip of the glareshield, from the keypad outward: right and down. How far it is follows below.
LIP = rounded([(103,-26),(106,-36),(113,-47),(122,-45),(160,-34),(198,-22),(212,-10),(249,40),(279,84),(338,116),(352,126),(355,160),(353,226)],8,3,False)


def lip_depth(y):
    return 615+.483*(y-40)


def behind(p, k=.985):
    """Where the lip hides a point of the sheets."""
    z = lip_depth(p[1])
    return p[0]*BOARD/z*k, p[1]*BOARD/z*k


BACK = [behind(p) for p in LIP]


def structure():
    # The dark under the glareshield, and the sheets on either side of the display.
    top = [(-x,y) for x,y in BACK[::-1]]+BACK
    plate([(-262,310)]+[(-262,30)]+[(-x,y) for x,y in BACK if y < 20][::-1]+[(x,y) for x,y in BACK if y < 20]+[(262,30),(262,310)],BOARD+8,3,shroud)
    for s in (-1,1):
        X = lambda pts: [(s*x,y) for x,y in pts]
        side = [(x,y) for x,y in BACK if y > -8 and x > 262]
        sheet = [(262,8)]+side+[(393,300),(393,620),(292,620),(292,484),(276,482),(264,470),(262,460)]
        plate(X(sheet),BOARD,4,frame)
        # Its edge around the hole for the legs.
        for (x,y),(a,b) in zip([(262,372),(262,460),(264,470),(276,482),(292,484)],[(262,460),(264,470),(276,482),(292,484),(292,620)]):
            m = Vector((a-x,b-y)).normalized()
            inside = Vector((m.y,-m.x))*2.4
            plate(X([(x,y),(a,b),(a+inside.x,b+inside.y),(x+inside.x,y+inside.y)]),BOARD+.4,60,frame)
    # Beam below the display.
    solid([[(x,y,z) for y,z in [(300,BOARD-1),(360,BOARD-1),(368,BOARD+3),(372,BOARD+12),(372,BOARD+70),(300,BOARD+70)]] for x in (-264,264)],frame)
    for x in (-232,-190,-110,118,196,238):
        head(x,366,BOARD,1.6)
    plate([(-264,372),(264,372),(264,380),(-264,380)],BOARD+66,3,shroud)
    # Pedestal, back to the bulkhead.
    E = BOARD+16
    plate([(-98,366),(98,366),(103,580),(107,840),(-107,840),(-103,580)],E,3,frame)
    for s in (-1,1):
        solid([[(s*(x-d),y,z) for x,y in [(99,366),(104,580),(108,840)] for d in (0,)]+[(s*(x-4),y,z) for x,y in [(108,840),(104,580),(99,366)]] for z in (E+1,E+160)],frame)
        for y in (600,650,700,750):
            dome(s*96,y,E,2.6)


def cowl():
    """Glareshield: a thin sheet with a rolled edge, open around the keypad."""
    for s in (-1,1):
        n = len(LIP)
        rows = []
        # A round bead along the lip, then the sheet runs away from the eye.
        out = []
        for i,p in enumerate(LIP):
            a, b = Vector(LIP[max(i-1,0)]), Vector(LIP[min(i+1,n-1)])
            d = (b-a).normalized()
            out.append(Vector((d.y,-d.x)))
        path = [Vector((*p,lip_depth(p[1]))) for p in LIP]
        ring_ = []
        for i in range(11):
            a = tau*i/10
            ring_.append([p+Vector((o.x,o.y,0))*(2.6*sin(a))+Vector((0,0,2.8-2.8*cos(a))) for p,o in zip(path,out)])
        first = len(verts)
        for row in ring_[:-1]:
            verts.extend((s*p.x,p.y,p.z) for p in row)
        for j in range(10):
            for i in range(n-1):
                a, b = first+j*n+i, first+((j+1)%10)*n+i
                face_ids((a,a+1,b+1,b) if s > 0 else (b,b+1,a+1,a),hood,True)
        sheet = []
        for z,k,lift in [(0,1,0),(40,None,0),(90,None,-2),(BOARD,None,-3)]:
            row = []
            for p,o in zip(path,out):
                depth = p.z+3+z if z != BOARD else BOARD
                q = Vector((p.x,p.y))*(depth/p.z)*(1-.015*(depth-p.z)/(BOARD-p.z))
                row.append((q.x,q.y,depth))
            sheet.append(row)
        for lift in (1.6,-1.0): # Its upper side, and the one that the pilot sees.
            start = len(verts)
            for row in sheet:
                for (x,y,z),o in zip(row,out):
                    verts.append((s*(x+o.x*lift),y+o.y*lift,z))
            for j in range(len(sheet)-1):
                for i in range(n-1):
                    a, b = start+j*n+i, start+(j+1)*n+i
                    ids = (a,b,b+1,a+1)
                    p, q, r = (Vector(verts[k]) for k in (a,b,a+1))
                    if (q-p).cross(r-p).dot(Vector((s*out[i].x,out[i].y,0))*lift) < 0:
                        ids = ids[::-1]
                    face_ids(ids,hood,True)
        # Deck ahead of it, below every line of sight that passes over the lip.
        start = len(verts)
        for row in (sheet[-1],[(x*1.12,y*1.1+6,960) for x,y,z in sheet[-1]],[(x*1.05,y*1.0+40,1080) for x,y,z in sheet[-1]]):
            verts.extend((s*x,y,z) for x,y,z in row)
        for j in range(2):
            for i in range(n-1):
                a, b = start+j*n+i, start+(j+1)*n+i
                ids = (a,b,b+1,a+1)
                face_ids(ids if s > 0 else ids[::-1],hood,True)
    # Deck between the two halves.
    solid([[(-x,y,z),(x,y,z),(x,y+14,z),(-x,y+14,z)] for z,x,y in [(700,104,-40),(790,140,-52),(960,170,-58),(1080,160,-20)]],hood)


# --- Keypad unit ----------------------------------------------------------------------------------------
KEYS = [['GREC\nC/M','A\n1','N\n2','B\n3','GREC\nC/M'],['MARK','W\n4','M\n5','E\n6','I/P'],
        ['.',':\n7','S\n8','C\n9','SHF'],['AP','CLR','-\n0','DATA','MENU']]


def keypad():
    Z = 690
    body = rounded([(-127,-68),(105,-68),(105,8),(-106,8),(-106,-25),(-127,-25)],3,3)
    casting(body,Z,20,tin,1.4)
    box(-10,-30,Z+18,226,74,60,boot,3)
    casting(plain(-127,-24,-107,8,2),Z+9,16,boot,1)
    # Raised box of the text window.
    casting(plain(-47,-77,67,-57,3),Z-4,30,tin,1.4)
    collar(plain(-42,-73.4,62,-60.6,1.6),plain(-40,-72,60,-62.6,1),Z-5,Z-2,boot,shroud,Z-3)
    screen('KEYPAD',10,-67.3,Z-4.4,99,8.25,crt)
    for x,y in [(-85,-58),(-96,-16),(-80,-1.4),(98,-41),(100,-16),(73,-1.4)]:
        disc(x,y,Z-.3,4.6,shroud,1)
        head(x,y,Z+.2,3.4)
    # Keys in shallow pockets.
    for j,row in enumerate(KEYS):
        for i,word in enumerate(row):
            a, b = -27.4+i*20, -50.4+j*14.9
            box(a,b,Z-.7,17.6,13.4,3,shroud,2.6)
            casting(ringed(a,b,15.4,11.6,2.6,3),Z-4.6,6,dark_key,1.2)
            label(a,b,Z-4.7,word,3.9 if '\n' in word else 4.3,white)
    for i in range(4): # Low walls between the columns.
        box(-17.4+i*20,-28,Z-1.8,1.1,56,2,boot,.3)
    label(-111,-61.6,Z,'DISP BRT',4.6,white)
    label(-120.4,-38.6,Z,'OFF',4.4,white)
    arrowed(-112,-50.4,Z,6.8,17,232,name='UFC')
    label(-84,-47.4,Z,'HUD BRT',4.6,white)
    label(-92,-22.6,Z,'OFF',4.4,white)
    arrowed(-84,-34.6,Z,6.8,17,-10)
    for x,word,low,turn in ((-57,'●R1○R3','R1/R3\nCHAN',38),(84,'●R2○R4','R2/R4\nCHAN',8)):
        label(x,-66 if x > 0 else -65.4,Z,word,4.4,white)
        arrowed(x,-51.6,Z,9.6,18,turn)
        label(x,-32,Z,low,4.4,white)
        milk(x,-16.6,Z,8.2,25)
    # Shelf under the unit.
    solid([[(-104,10,z),(98,10,z),(98,15,z),(-104,15,z)] for z in (Z+4,Z+60)],boot)


def under_hood():
    """Lights in the shadow above the display."""
    Z = BOARD+1
    box(-158,8,Z-4.4,32,21,8,boot,1.4,bevel=1)
    box(-158,8,Z-5,27,16.4,2,shroud,.8)
    label(-158,8,Z-5,'MASTER\nCAUTION',4.8,caution)
    for i,(word,name,rgb) in enumerate([('LOW\nALT','LOW ALT',RED),('SAM','SAM',RED),('AI','AI',RED),('CAN\nUNLKD','CAN UNLKD',RED)]):
        sign(142+i*22.6,6,Z-2,18,15,word,4.6 if '\n' in word else 6.4,name,rgb)
    for x,y in [(-184,10),(-132,22),(131,24),(176,24),(222,22)]:
        head(x,y,Z+6,2)


# --- Large display -------------------------------------------------------------------------------------------
def display():
    W, H, Z = 483, 254, 790
    n = 3
    outer = ringed(0,MIDDLE+2,W+22,H+26,(3,3,8,8),n)
    collar(outer,ringed(0,MIDDLE,W+5,H+5,2,n),Z-7,Z+30,boot,shroud,Z+1)
    # The glass lies at the bottom of a chamfer.
    lay = lambda t, d: [(*p,d) for p in ringed(0,MIDDLE,W+t,H+t,2,n)]
    loft([lay(0,Z+1),lay(1.4,Z-1),lay(5,Z-6.6)],black,False,False)
    screen('LARGE',0,MIDDLE,Z,W,H,crt)
    # Ledge below it.
    casting(plain(-256,301,256,314,2),Z-9,24,tin,1.6)
    for x in (-226,-120,-14,92,204):
        head(x,308,Z-9,2)
    for s in (-1,1):
        # Ten keys a side, which repeat the touch, between dark scallops with a line to the glass.
        casting(plain(s*259-13,54,s*259+13,293,3),Z-3,20,boot,1)
        for i in range(10):
            y = 70+i*23
            x = s*261.4
            box(x,y,Z-4,10.6,17.4,3,shroud,1)
            casting(ringed(x,y,8.4,14.6,1,2),Z-12,12,key,1)
            line(x-2.3,y,x+2.3,y,Z-12.2,white,1)
            # Scallop: a hollow between two walls that rise toward the key.
            rows = []
            for k in range(7):
                t = -1+k/3
                rows.append([(s*245.4,y+t*9.6,Z-4.2-1.2*abs(t)),(s*254.6,y+t*9.6,Z-5.6-5.4*abs(t)**1.6),(s*254.6,y+t*9.6,Z+2),(s*245.4,y+t*9.6,Z+2)])
            solid(rows,tin,True)
            box(s*250,y-11.5,Z-11,9.4,1.6,12,boot,.3)
            line(s*244.8,y+1.2,s*254.6,y,Z-6.2,white,.9)
        head(s*268.6,58,Z-3,1.8)
        head(s*268.6,289,Z-3,1.8)


# --- Left column ------------------------------------------------------------------------------------------------
def fire(x, y, z, name):
    """Push light split in four."""
    box(x,y,z-3,23,20,7,boot,1.4,bevel=1)
    glow = bulb(name,'c8301c',.1)
    for u in (-1,1):
        for v in (-1,1):
            box(x+u*4.8,y+v*4.1,z-5,8.4,7,4,dark_key,.8,bevel=.7)
    label(x,y-4.1,z-5.2,'FIRE',5,glow)
    label(x,y+4.1,z-5.2,'PUSH',5,glow)


def left_column():
    E = BOARD-6
    unit([(-276,34),(-298,34),(-346,112),(-352,160),(-276,160)],E,holds=[(-284,90),(-332,104),(-284,152),(-344,152)],r=2.2)
    # Switch that empties the fire bottles, on its striped plate.
    first = len(verts)
    slanted(-318,40,-280,82,E-1,(orange,snow,shroud),6.5)
    for i in range(first,len(verts)): # The plate slants with the glareshield.
        x,y,z = verts[i]
        verts[i] = (x+(82-y)*.30-6,y,z)
    box(-298,61,E-2,18,18,2,panel,2)
    label(-292,45,E-1.6,'DISCHARGE',4,white)
    switch(-298,62,E-2,0,.5,long=18)
    label(-300,86,E,'AMAD',3.8,white)
    fire(-304,99,E,'AMAD FIRE')
    label(-314,115,E,'L  ENGINE  R',3.8,white)
    fire(-328,131,E,'FIRE L')
    fire(-300,131,E,'FIRE R')

    # Armament.
    E = BOARD-7
    unit(rounded([(-355,172),(-272,172),(-272,281),(-355,281)],3,3),E,holds=[(-349,178),(-278,178),(-349,253),(-278,275),(-349,275)],r=2.3)
    label(-304,180,E,'ARMT',5,white)
    x, y = -315, 214
    for a,word,k in [(-74,'OFF',1.12),(-34,'MAN\nRET',1.2),(4,'ALTN\nREL',1.02)]:
        u, v = way(a)
        label(x+u*25*k,y+v*24*k,E,word,3.8,white)
        line(x+u*17,y+v*17,x+u*20,y+v*20,E-.4,white,.8)
    border([(-287,197),(-276.4,197),(-276.4,235),(-285,235)],E-.4,white,.8,False)
    for v,word in ((203,'COMBAT'),(216,'A/A'),(230,'A/G')):
        label(-288 if v > 210 else -290,v,E,word,3.9,white)
    line(-279.4,216,-276.4,216,E-.4,white,.8)
    disc(x,y,E-1.4,17.6,boot,3)
    lathe(x,y,[(15.4,E-8),(16.8,E-6),(16.8,E)],grey,48)
    milled(x,y,E-6,14.4,13.2,26,22,grey,mark=False)
    u, v = way(52)
    rod((x+u*9,y+v*9,E-33),(x+u*16,y+v*16,E-12),2.2,pale,10)
    lathe(x,y,[(10,E-31.6),(10.6,E-34.4),(12,E-35.4),(13.4,E-34.6),(13.8,E-31)],alloy,48)
    disc(x,y,E-33,10.2,red,2)
    label(x,y,E-33,'JETT',5.4,white)
    label(-326,240,E,'GUN',4.8,white)
    label(-326,245.6,E,'ARM',4,white)
    label(-290,239,E,'MASTER',4.8,white)
    label(-290,244.6,E,'ARM',4,white)
    for q in (-326,-290):
        label(q+14,268,E,'SAFE',3.9,white)
    block_tip(-326,259,E,-1)
    switch(-290,259,E,live='ARM',long=24)

    # Standby display in its own case.
    E = BOARD-13
    casting(rounded([(-346,292),(-260,292),(-260,372),(-268,380),(-346,380)],4,3),E+4,18,tin,1.4)
    n = 4
    collar(plain(-339,296,-265,358,4),ringed(-303,325,55,55,2,3),E-2,E+6,boot,shroud,E+3)
    screen('STANDBY',-303,325,E+2.6,53,53,crt)
    casting(plain(-326,360,-300,373,1.4),E+1,6,dark_key,1)
    label(-313,366.4,E+1,'M',5,white)
    arc(-283,366,E+3.6,12.6,1.5,-60,70,white)
    milled(-283,366,E+4,8,7.2,16,14,boot,mark=False)
    label(-283,366,E-12.2,'PUSH\nBARO\nSET',3.2,white)
    for x,y in [(-341,297),(-341,374),(-265,297),(-333,367)]:
        head(x,y,E+4,2.3)
    for y in (302,322,342,376):
        dome(-357,y,BOARD,3.6)

    # Landing gear.
    E = BOARD-5
    unit(plain(-370,386,-272,472,4),E+2,frame,10,[(-364,392),(-278,392),(-364,466),(-278,466)])
    unit(plain(-364,390,-306,468,3),E-3,panel,12,[(-359,395),(-311,395),(-359,463),(-311,463)],2)
    for x,y,word in [(-337,398,'NOSE'),(-350.6,409.6,'LEFT'),(-323.6,409.6,'RIGHT')]:
        sign(x,y,E-3,17,8.6,word,5,word,GREEN)
    box(-343,440,E-3.8,10,50,2,shroud,3)
    first = len(faces)
    rod((-343,436,E-50),(-343,436,E-4),3.6,alloy,16)
    glow = lamp('GEAR UNSAFE','6d2a26')
    for i in range(11): # A wheel of thin ribs, with a lamp inside.
        a = (i-5)*2.5
        k = (1-(abs(a)/17)**2.8)**.5
        rod((-343+a-1.25,436,E-58),(-343+a+1.25,436,E-58),(18.6 if i%2 == 0 else 17.2)*k,glow if i in (3,7) else dark_key,40)
    moving.append(('Handle GEAR',dial_frame(-343,436,E-4),first,len(faces)))
    unit(plain(-320,416,-290,464,3),E-5,panel,10,[(-316,460),(-294,460)],2)
    arc(-305,425,E-5.4,5.4,1.1,-150,150,white)
    disc(-305,425,E-8,3.4,boot,4)
    label(-305,444,E-5,'WARN\nTONE\nSIL',5,white)


# --- Below the display --------------------------------------------------------------------------------------------
def below():
    E = BOARD-6
    # Stores to drop one by one.
    unit(plain(-250,316,-166,368,3),E,holds=[(-243,361),(-228,361),(-172,361)],r=2.4)
    box(-208,334,E-.8,80,24,2,shroud,2)
    for i,word in enumerate(('2','LC','5','RC','8')):
        x = -240.4+i*16.2
        box(x,334,E-1.6,14.6,19,2,boot,1)
        casting(ringed(x,334,12.4,16.4,1.2,2),E-5,5,dark_key,1)
        label(x,350,E,word,4,white)
    label(-200,361,E,'SEL JETT',5.2,white)
    # Everything at once: a yellow ring on a striped plate.
    unit(plain(-163,316,-117,368,2),E,shroud)
    slanted(-161,317,-119,356,E-.8,(orange,shroud,snow,shroud),5.6)
    x, y = -140, 337
    disc(x,y,E-2,17,shroud,2)
    ring_, m = [], 20
    first = len(verts)
    for i in range(48): # Torus.
        a = i*tau/48
        verts.extend((x+(15.4+3.2*cos(j*tau/m))*cos(a),y+(15.4+3.2*cos(j*tau/m))*sin(a),E-13+3.2*sin(j*tau/m)) for j in range(m))
    for i in range(48):
        for j in range(m):
            p, q = first+i*m, first+(i+1)%48*m
            face_ids((p+j,q+j,q+(j+1)%m,p+(j+1)%m),yellow,True)
    rod((x,y,E-11),(x,y,E),14.6,yellow,40)
    disc(x,y,E-11.4,12.8,shroud,2)
    for t in (-7.4,0,7.4): # Diagonal bars on the button.
        h = (12.4**2-t*t)**.5*.94
        c, s = cos(-.8), sin(-.8)
        plate([(x+u*c-v*s,y+u*s+v*c) for u,v in [(-h,t-1.8),(h,t-1.8),(h,t+1.8),(-h,t+1.8)]],E-11.7,.3,orange)
    box(x,y,E-12.4,17,8.6,1.2,shroud,.6)
    label(x,y,E-12.4,'PUSH TO\nJETT',3.4,white)
    label(x,362,E,'EMERG JETT',5,white)

    # Video of the head-up display, ahead of the stick.
    V = BOARD-20
    unit(plain(41,318,79,333,2),V+6,panel,20)
    box(52,325,V+4,11,8,3,shroud,1)
    label(67,325.6,V+6,'ON',4.4,white)
    unit(plain(-102,331,106,399,4),V,tin,26,[(-95,338),(-95,392),(99,338),(99,392)],2.8)
    label(41,350,V,'VIDEO',5.2,white)
    border([(30,350),(17.4,350),(17.4,356)],V-.4,white,.8,False)
    border([(52,350),(66,350),(66,356)],V-.4,white,.8,False)
    for q,word,low,turn in ((18,'BAL',('NVM','VID'),28),(66,'FLIR',('OFF','BRT'),232)):
        label(q,360.4,V,word,5,white)
        arrowed(q,373,V,6.6,15,turn)
        label(q-10.6,387,V,low[0],4.8,white)
        label(q+11.4,387,V,low[1],4.8,white)
    box(83,347,V-1,17,17,3,shroud,1.4)
    casting(ringed(83,347,14.4,14.4,1.4,2),V-5,6,dark_key,1)
    label(83,347,V-5.1,'EMIS\nLMT',4.6,white)
    for q,lean in ((-81,1),(-37,-.2)):
        ring(q,373,V-.5,10.4,1,white,1,40)
        switch(q,373,V,lean,long=17)
    border([(-70,373),(-66,373)],V-.4,white,.8,False)
    label(-54,373.4,V,'DECL 1',5,white)
    label(-57,386,V,'DECL 2',5,white)
    label(-34,388.6,V,'NIGHT',4.6,white)

    # Height of the cabin.
    x, y, r = 159, 344, 21.4
    unit(ringed(x,y,58,49,9,3),E-1,panel,16,[(x-23.4,y+18.6),(x+23.4,y+18.6),(x-23.4,y-18.6),(x+23.4,y-18.6)],2.3)
    cabin = lambda v: 180+v*5.8
    d = gauge(x,y,r,E-1,False)
    scale_marks(x,y,d,r-.3,cabin,range(0,51,10),range(0,51,2),1,white,.2)
    words(x,y,d+.2,r*.64,cabin,[(i,str(i)) for i in range(0,51,10)],5.4)
    label(x,y-1.6,d+.2,'PRESS ALT',3.2,white)
    label(x,y+2.6,d+.2,'X 1000',2.6,white)
    needle('CABIN',x,y,d-2.4,r*.95,.24,2.6,white,.13)


# --- Right column ----------------------------------------------------------------------------------------------------
def right_column():
    E = BOARD-6
    casting([(274,96),(322,96),(348,114),(361,124),(361,160),(274,160)],E+2,10,frame,1.2)
    unit([(278,96),(320,96),(344,113),(357,122),(357,149),(306,149),(303,146),(303,137),(278,137)],E-2,panel,10,[(286,130),(313,143),(350,143)],2.3)
    label(292,107,E-2,'A/A',5.2,white)
    label(292,127,E-2,'A/G',5.2,white)
    for x,y,word in ((311,107,'A/A'),(311,126,'A/G'),(332,111,'NAV')):
        sign(x,y,E-2,17,15.6,word,6.4,word,GREEN)
    blank(332,130,E-2,17,15.6)

    # Engines, hydraulics and fuel, in a heavy case.
    E = BOARD-14
    casting(rounded([(269,168),(374,168),(386,182),(386,360),(372,380),(280,380),(269,368)],4,3),E+6,18,frame,1.6)
    collar(plain(273,172,356,348,4),ringed(313.5,260.5,72,170,2,3),E-3,E+8,tin,shroud,E+4)
    screen('ENGINES',313.5,260.5,E+3.4,70,167.4,crt)
    casting(plain(288,350,353,375,3),E-1,10,panel,1.2)
    casting(plain(292,354,314,371,1.4),E-4,6,dark_key,1)
    label(303,363,E-4,'M',5.4,white)
    arc(345,362,E-1.4,13.4,1.7,-150,-30,white)
    milled(345,362,E-1,9.4,8.6,20,16,boot,mark=False)
    for x,y in [(278,372),(364,372),(362,176),(362,262)]:
        head(x,y,E+6,2.6)
    for y in (306,330,356):
        dome(380,y,E+6,3)

    # Starter handle and brakes.
    E = BOARD-5
    unit(plain(266,386,388,480,4),E+2,frame,10)
    unit(plain(270,388,384,470,3),E-2,panel,12,[(288,394),(350,392),(288,463),(328,457),(376,463)],2.6)
    tall(277.4,424,E-2,'JET FUEL',4.4,6.6)
    tall(285.6,428,E-2,'STARTER',4.4,6.8)
    x, y = 306, 418
    disc(x,y,E-3,17,shroud,2)
    lathe(x,y,[(9,E-15),(12.6,E-14),(15,E-10),(15.6,E-2)],grey,40)
    first = len(faces)
    rod((x,y,E-34),(x,y,E-12),5,alloy,18)
    with rolled(x,y,.16):
        leaf(x+2,y+2,E-32,8.4,29,12,bronze,'PULL',white)
    moving.append(('Switch START',dial_frame(x,y,E-12),first,len(faces)))
    label(349,402,E-2,'BRAKE HOLD',5,white)
    label(349,408.6,E-2,'ON',4.6,white)
    label(340,433,E-2,'OFF',4.6,white)
    switch(349,421,E-2,live='BRAKE',long=26,r=4)
    box(322,476,E-1,42,7,2,olive,.8)
    label(322,476,E-1,'CARRY-ON CARGO  NONE',3.2,white)


# --- Pedestal ----------------------------------------------------------------------------------------------------------
def pedestal():
    E = BOARD+15
    # Brakes and steering in an emergency.
    unit(plain(-95,418,-52,474,2),E-1,panel,8)
    slanted(-94,419,-53,429,E-1.6,(orange,shroud,snow,shroud),4.6)
    slanted(-94,455,-53,473,E-1.6,(orange,shroud,snow,shroud),4.6)
    label(-78,442,E-1,'EMERG\nBRAKE\nSTEER',5,white)
    x, y = -60, 456
    rod((x,y,E-8),(x,y,E),9,grey,24,10)
    rod((x,y,E-30),(x,y,E-8),4.6,alloy,18)
    leaf(x,y+4,E-28,8,27,11,yellow,'PULL',shroud,False,True)
    label(38,436,E,'FCCB\nCH 4',4.8,white)
    unit(plain(66,414,99,446,2),E-1,panel,8)
    label(83,430,E-1,'RUD\nPED\nADJ',5,white)
    rod((62,456,E-5),(62,456,E),8,grey,6,9)
    rod((62,456,E-22),(62,456,E-5),4.4,alloy,16)
    lathe(62,456,[(.05,E-34),(9,E-34),(12.4,E-33),(13.4,E-29),(12.6,E-25),(8,E-22),(4,E-21)],dark_key,40)
    label(62,456,E-34.2,'PULL',6.2,white)
    for x0,x1,x,side,rows_ in [(-96,-58,-86,1,[(496,'LG'),(516,'NWS'),(537,'L\nPITOT\nHEAT')]),(62,100,91,-1,[(496,'FLAP'),(516,'SPD\nBRK'),(537,'R\nPITOT\nHEAT')])]:
        unit(plain(x0,478,x1,572,2),E-1,panel,8,[(x,484),(x,564)],2.6)
        box(x,517,E-1.6,14,60,2,shroud,2)
        for i,(y,word) in enumerate(rows_):
            breaker(x,y,E-1,('7.5','4','5')[i])
            label(x+side*17,y,E-1,word,4.2,white)
    # Bracket of the stick's lock.
    solid([[(x,y,z) for x,y in [(-40,566),(40,566),(44,572),(44,584),(-44,584),(-44,572)]] for z in (E-3,E)],tin)
    for q in (-36,36):
        dome(q,576,E-3,5)
    box(-28,552,E-4,20,11,5,snow,1)
    label(-28,552,E-4,'LOCK',4.8,shroud)


# --- Quarter panels ------------------------------------------------------------------------------------------------------
HINGE, TURN = 390, radians(27)


def quarters():
    P = BOARD-3
    for s in (-1,1):
        with turned(s*HINGE,BOARD,s*TURN):
            plate([(s*x,y) for x,y in [(389,214),(410,236),(470,320),(560,420),(610,640),(389,640)]],BOARD,4,frame)
    with turned(-HINGE,BOARD,-TURN):
        # Hook, and the lights of the flaps under it.
        unit(plain(-432,318,-394,384,3),P,panel,8,[(-427,324),(-399,378)],2.2)
        tall(-400,346,P,'HOOK',5.2,7.6)
        label(-416,326,P,'UP',4.4,white)
        label(-416,378,P,'DOWN',4.4,white)
        switch(-416,350,P,live='HOOK',long=28)
        unit(plain(-436,392,-394,430,2),P,panel,8)
        sign(-415,402,P,34,12,'FLAP',7,'FLAP MOVING',AMBER)
        sign(-415,419,P,34,12,'FLAP',7,'FLAP',GREEN)
        # Undercarriage in an emergency.
        unit(plain(-486,392,-442,446,2),P,panel,8)
        slanted(-485,393,-443,424,P-.6,(orange,shroud,snow,shroud),5.6)
        label(-464,436,P,'EMERG LG',5,white)
        x, y = -464, 470
        rod((x,y,P-7),(x,y,P+2),10,grey,6,11)
        rod((x,y,P-26),(x,y,P-7),5,alloy,18)
        with rolled(x,y,-.2):
            leaf(x,y+6,P-24,9,33,12,yellow,'PULL',shroud,True,True)
        unit(plain(-436,440,-394,486,2),P,panel,8)
        label(-415,450,P,'RADIO CALL',4.4,white)
        label(-415,461,P,'20-0001',8,white)
        label(-415,475,P,'TIRE LIMIT 217 KTS',3.6,white)
        for q,w in ((-404,300),(-404,500),(-450,360),(-500,480)):
            dome(q,w,BOARD,3)
    with turned(HINGE,BOARD,TURN):
        # Caution lights behind louvres.
        unit(plain(398,330,470,458,3),P-2,olive,12,[(403,335),(465,335),(403,453),(465,453)],2.4)
        collar(plain(402,341,466,447,2),ringed(434,394,59.4,103,1,3),P-6,P+1,olive,shroud,P-1)
        screen('CAUTION',434,394,P-2.4,58,102,crt)
        for i in range(11):
            y = 343+i*10.2
            for q in (419.4,448.6):
                solid([[(q+u*14.4,y-1,P-5.6),(q+u*14.4,y+.5,P-6),(q+u*14.4,y+.9,P-2.6),(q+u*14.4,y-.5,P-2.6)] for u in (-1,1)],olive)
        box(434,394,P-5.6,2.4,102,3,olive,.3)
        # Emergency vent.
        unit(plain(478,400,524,470,3),P,panel,8,[(483,405),(519,405),(483,465),(519,465)],2.2)
        slanted(486,411,516,434,P-.6,(orange,shroud,snow,shroud),5.6)
        label(501,443,P,'TURN',5.4,white)
        label(501,456,P,'PULL',5.4,white)
        x, y = 500, 506
        rod((x,y,P-7),(x,y,P+2),10,grey,6,11)
        rod((x,y,P-26),(x,y,P-7),5,alloy,18)
        with rolled(x,y,.2):
            leaf(x,y,P-24,9.4,35,12,yellow,'VENT',shroud,True,True)
        for q,w in ((404,300),(404,480),(434,480),(470,390)):
            dome(q,w,BOARD,3)


# --- Head-up display: upright, in the axes of the aircraft ----------------------------------------------------------------------
SIDE, SHOULDER, CROWN, FOOT = 100, -86, -114, 118


def pane_z(y):
    return 784-(120-y)*.2414


def head_up():
    crown = [(SIDE*i/16, CROWN+(SHOULDER-CROWN)*(i/16)**2) for i in range(-16,17)]
    pane = crown+[(SIDE,FOOT),(-SIDE,FOOT)]
    solid([[(x,y,pane_z(y)+d) for x,y in pane] for d in (0,2.4)],glass)
    back = lambda x, y: (x*1.075,y*1.075-15,pane_z(y)+62) # The second glass, behind the first.
    def rail(points, w, color):
        """Dark ground edge of a glass: a flat strip that shows its thickness."""
        rows = []
        for x,y,z in points:
            rows.append([(x,y-w*.5,z-1.6),(x,y+w*.5,z-1.6),(x,y+w*.5,z+2.4),(x,y-w*.5,z+2.4)])
        solid(rows,color)
    rail([(x,y,pane_z(y)+1) for x,y in crown],3.4,seam)
    rail([back(x,y) for x,y in crown],4.4,seam)
    for s in (-1,1):
        x, y, z = back(s*SIDE,SHOULDER)
        rod((x,y,z),(x,SHOULDER+4,pane_z(SHOULDER)+34),1.1,seam,8)
        # Post beside the glass: its face, and a side that runs away along the line of sight.
        rows = []
        for y,a,b in [(SHOULDER-1,97,114),(SHOULDER+3,96,115.6),(20,97,115.6),(66,97,116),(82,96,119),(92,94,127),(98,92,133),(FOOT+4,92,134)]:
            z = pane_z(y)
            far = (z+52)/(z-9)
            rows.append([(s*a,y,z-7.6),(s*(a+1.4),y,z-9),(s*(b-1.4),y,z-9),(s*b,y,z-7.6),(s*b*far,y,z+52),(s*a*far*.985,y,z+52)])
        solid(rows,tin)
        rows = [] # A second, darker bar outside it.
        for y in (SHOULDER+8,76):
            z = pane_z(y)
            rows.append([(s*115.4,y,z-3),(s*119,y,z-3),(s*125,y,z+40),(s*121,y,z+40)])
        solid(rows,boot)
        # Clamp on top.
        z = pane_z(SHOULDER)
        box(s*104.6,SHOULDER-4,z-8,14,7,18,tin,1.4,bevel=1)
        rod((s*99,SHOULDER-5,z-9.4),(s*111,SHOULDER-5,z-9.4),3,brass,16)
        rod((s*104,SHOULDER-9,z-6),(s*104,SHOULDER-3,z-6),2.4,alloy,12)
        for y in (-44,30):
            head(s*106.4,y,pane_z(y)-8.8,1.8)
        # Foot, bolted on the unit below.
        head(s*122,104,pane_z(104)-8.6,3.2)
    solid([[(-126,y,z),(126,y,z),(126,y+10,z),(-126,y+10,z)] for y,z in ((FOOT-2,740),(FOOT-4,850))],boot)


with leaned(0,0,TILT):
    structure()
    cowl()
    keypad()
    under_hood()
    display()
    left_column()
    below()
    right_column()
    pedestal()
    quarters()
head_up()

build('Eagle instruments', 'models/interior/eagle_front.glb', 'Eagle', (-.512,-.88), lit=True)

"""F-14A side consoles, the sloping boards beside the knees, floor, throttles and stick.

Run from repo root in Blender. Dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot
from pathlib import Path
import sys
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from tray_kit import *
from f15_trays import switch, dial, star, button, guard, blank, rule, hose, jade

for coat,rgb in [(shell,'9aa5ad'),(rail,'33383d'),(rim,'565a5c'),(plate,'25282c'),(ivory,'c6c6be'),(grip,'2c2e30'),(red,'a5201b'),(nickel,'b9b6ac')]:
    recolor(coat,rgb)
floor = paint('Floor', '767c7c', .15, .75)
metal = paint('Throttle enamel', 'a9aaa6', .2, .5)
white = paint('Knobs', 'dcdcd6', .05, .5)
shroud = paint('Shroud', '08090a', .02, .95, .02)

DECK = -690 # Top of the consoles beside the seat.
NEAR, FAR = (236,429,-681), (290,690,-518) # Inboard edge of the boards beside the knees.
TURN = atan2(FAR[0]-NEAR[0],FAR[1]-NEAR[1])
LONG = hypot(FAR[0]-NEAR[0],FAR[1]-NEAR[1],FAR[2]-NEAR[2])
TILT = atan2(FAR[2]-NEAR[2],hypot(FAR[0]-NEAR[0],FAR[1]-NEAR[1]))
WIDE = 152


@contextmanager
def knee(s):
    """The board beside a knee: 0 across is its inboard edge, 0 along its middle."""
    x,y,z = ((a+b)/2 for a,b in zip(NEAR,FAR))
    with local(s*x,y,z,-s*TURN), local(0,0,0,TILT,'X'):
        yield


def slab(u, v, w, h, title='', at=None):
    """Dark plate with a screw in each corner."""
    box(u,v,5,w,h,7,rubber,3)
    box(u,v,6,w-1.6,h-1.6,2,plate,3)
    for a in (-1,1):
        for b in (-1,1):
            screw(u+a*(w/2-6),v+b*(h/2-6),6)
    if title:
        text(u if at is None else at,v+h/2-7,6.35,title,4.6)


def bat(u, v, lean=1, tall=26, mat=white, live=None, square=False):
    """White-tipped switch of this cockpit."""
    disk(u,v,7.4,7.4,2,rubber,18)
    disk(u,v,9,6,2,nickel,6)
    def lever_():
        rod((0,0,0),(0,0,tall-10),2,nickel,8,2.4)
        if square:
            box(0,0,tall+2,9,9,12,mat,1.4)
        else:
            rod((0,0,tall-11),(0,0,tall),4.2,mat,14,4.8)
            rod((0,0,tall),(0,0,tall+3),4.8,mat,14,3)
    if live:
        with part('Switch '+live,u,v,8):
            lever_()
    else:
        with local(u,v,8,-lean*.34,'X'):
            lever_()


def push(u, v, name, turned=False):
    """Square button with a dished face; the chosen one stands on its corner."""
    box(u,v,7.4,19,19,3,rubber,2)
    with part('Key '+name,u,v,8), local(0,0,0,tau/8 if turned else 0):
        box(0,0,7,15.6,15.6,10,ivory,3)
        disk(0,0,7.3,6.6,1,nickel,20)
        disk(0,0,7.6,5.2,1,ivory,20)


def bars(u, v, w, h, sides='tblr', t=5):
    """Striped border: top, bottom, left and right."""
    for side in sides:
        level = side in 'tb'
        long = w if level else h
        a, b = (u, v+(h/2 if side == 't' else -h/2)) if level else (u+(w/2 if side == 'r' else -w/2), v)
        box(a,b,6.5,long if level else t,t if level else long,1,safety)
        n = max(2,int(long/9))
        for i in range(n):
            q = -long/2+(i+.5)*long/n
            if level:
                stroke(a+q-1.6,b-t/2+.6,a+q+1.6,b+t/2-.6,6.7,2.8,rubber)
            else:
                stroke(a-t/2+.6,b+q-1.6,a+t/2-.6,b+q+1.6,6.7,2.8,rubber)


def gap(u, v, w, h, name, deep=0):
    """Window of a live instrument in its case."""
    box(u,v,12,w+14,h+12,12,rubber,4)
    box(u,v,12.6,w+3,h+3,2,glass,4)
    screen(name,u,v,13,w,h)
    for a in (-1,1):
        for b in (-1,1):
            screw(u+a*(w/2+3),v+b*(h/2+2),12)


# --- Beside the knees ---------------------------------------------------------------------
for s in (-1,1):
    with knee(s):
        # Pale tray under the units, a little wider than they are.
        x0, x1 = s*-5, s*(WIDE+8)
        loft([[(u,v,h) for u,v in [(min(x0,x1),-LONG/2-6),(max(x0,x1),-LONG/2-6),(max(x0,x1),LONG/2),(min(x0,x1),LONG/2)]] for h in (-16,-1)],shell,False)
        box(s*(WIDE/2),-LONG/2-3,9,WIDE+18,10,16,shell,2)
        for i in range(9):
            disk(s*-2,-LONG/2+16+i*34,.4,1.8,1.4,nickel,10)
    # Cap between the board and the instrument panel.
    pts = [(s*(FAR[0]-5),FAR[1]-2,FAR[2]),(s*(FAR[0]+158),FAR[1]-34,FAR[2]+2),(s*(FAR[0]+158),764,FAR[2]+8),(s*313,764,FAR[2]-8)]
    start = len(vertices)
    vertices.extend(frame @ Vector(p) for p in pts)
    face(range(start,start+4) if s > 0 else range(start+3,start-1,-1),shell)
    for x,y in ((302,724),(392,716)):
        disk(s*x,y,FAR[2]+3,3.4,6,nickel,12)

    # Wall between the feet and the knee, leaning in with the board, down to the floor.
    a, b = Vector((s*(NEAR[0]-5),NEAR[1]-10,NEAR[2])), Vector((s*313,764,FAR[2]-10))
    out = Vector((s*26,0,0))
    ring = lambda p, z: [(p.x,p.y,z),((p+out).x,p.y,z),((p+out).x,p.y,-930),(p.x,p.y,-930)]
    loft([ring(p,z-4) if s > 0 else ring(p,z-4)[::-1] for p,z in ((a,NEAR[2]),(Vector((s*(FAR[0]-5),FAR[1],0)),FAR[2]-6),(b,FAR[2]))],shell,False)
    way = (b-a).normalized()
    way.z = 0
    way.normalize()
    # Recess full of circuit breakers, with their collars and white plungers.
    def on(k, z, off=0):
        p = a.lerp(b,k)
        return Vector((p.x-s*off,p.y,z))
    hole = [(.30,-682),(.60,-618),(.74,-650),(.74,-760),(.46,-836),(.30,-780)]
    start = len(vertices)
    vertices.extend(on(k,z,.6) for k,z in hole)
    face(range(start,start+6) if s > 0 else range(start+5,start-1,-1),shroud)
    for (k,z),(l,w) in zip(hole,hole[1:]+hole[:1]):
        rod(on(k,z,1),on(l,w,1),2.4,shell,8)
    for i in range(5):
        for j in range(8):
            k, z = .34+i*.078, -688+i*12-j*17
            if z < -786+abs(i-2)*10:
                continue
            p = on(k,z,1)
            rod(p,p+Vector((-s*7,0,0)),6,rubber,12)
            rod(p+Vector((-s*7,0,0)),p+Vector((-s*13,0,0)),3.6,safety if (i*3+j*5)%7 == 0 else ivory if (i+j)%3 else rim,10)
    # Hinged door, left open against it.
    leaf = [on(.10,-706,3),on(.27,-672,3),on(.29,-790,16),on(.27,-852,16),on(.10,-880,5)]
    start = len(vertices)
    vertices.extend(leaf)
    face(range(start,start+5) if s > 0 else range(start+4,start-1,-1),shell)
    for p,q in zip(leaf,leaf[1:]+leaf[:1]):
        rod(p,q,1.8,white,8)
    for i in range(12):
        p = on(.04+i*.082,-905,0)
        rod(p,p+Vector((-s*2,0,0)),2.6,nickel,10)

with knee(-1):
    # Landing gear, flaps and slats at a glance.
    slab(-76,112,WIDE,82)
    gap(-46,112,80,60,'GEAR STATE')
    disk(-126,100,9,14,4,rim,28)
    disk(-126,100,20,12,14,rubber,28)
    disk(-126,100,22,8,3,red,24)
    bars(-122,108,56,72,'tlb')
    text(-122,128,6.4,'EMERG',4)
    text(-122,120,6.4,'STORES',4)
    # Gear handle in its slot, with its emergency patch.
    slab(-76,24,WIDE,92)
    text(-56,62,6.4,'LDG GEAR',4)
    text(-46,52,6.4,'UP',3.6)
    text(-46,-14,6.4,'DN',3.6)
    box(-60,18,6.6,16,72,2,shroud,6)
    disk(-34,56,9,5,4,glass,16)
    with part('Handle GEAR',-60,20,2):
        rod((0,0,4),(0,-4,72),5,rim,16)
        rod((0,-3.2,58),(0,-4,74),6.6,nickel,16)
        # Tear of white plastic with a lamp in its end.
        loft([[(r*cos(i*tau/20),-4-long+r*.72*sin(i*tau/20)*(1 if long > 0 else 1),84+h+r*.8*sin(i*tau/20)*0) for i in range(20)] for long,r,h in
            [(-13,2,-3),(-11,7,-3),(-5,10.6,0),(6,11.6,3),(18,11,5),(27,8,5),(32,3,4)]],white)
        rod((0,-6,76),(0,-14,97),11,white,20,10)
        rod((0,-14,97),(0,-15,99),6,white,16,3)
        rod((0,-26,92),(0,-27,98),3.4,shroud,12)
    bars(-22,38,34,34,'trb')
    text(-22,46,6.4,'EMERG',3.2)
    text(-22,40,6.4,'DOWN',3.2)
    disk(-28,30,8,3.4,3,nickel,12)
    text(-17,30,6.4,'PULL',2.8)
    text(-22,14,6.4,'HYD ISOL',3.2)
    bat(-22,0,-1)
    text(-124,60,6.4,'NOSE',3.6)
    text(-124,54,6.4,'STRUT',3.6)
    text(-106,42,6.4,'EXTD',2.6)
    text(-106,30,6.4,'KNEEL',2.6)
    bat(-126,36,0)
    text(-124,8,6.4,'EJECT CMD',3)
    box(-124,-4,9,15,15,4,rim,2)
    box(-124,-4,9.6,12,12,1,ink)
    for i in range(3):
        stroke(-129+i*3.4,-9,-125+i*3.4,1,9.8,1.6,rubber)
    # Fuel, control surfaces and brakes.
    slab(-76,-86,WIDE,126)
    gap(-108,-58,70,56,'SURFACES')
    text(-22,-31,6.4,'FUEL',4.4)
    text(-46,-38,6.4,'FEED',3)
    for v,word in ((-47,'FWD'),(-56,'NORM'),(-65,'AFT')):
        text(-44,v,6.4,word,2.8)
    box(-60,-54,16,14,52,10,shroud,2)
    box(-60,-52,19,11,44,12,red,2)
    box(-60,-72,24,11,8,14,red,2)
    rule(-37,-34,-37,-66)
    text(-20,-41,6.4,'WING/EXT',3)
    text(-20,-46.4,6.4,'TRANS',3)
    bat(-20,-58,-1)
    text(-122,-93,6.4,'QTY SEL',3)
    box(-126,-116,20,25,40,16,white,3)
    box(-126,-100,21,16,5,2,shroud,2)
    for v,word in ((-104,'WING'),(-116,'FEED'),(-128,'EXT')):
        text(-100,v,6.4,word,3)
    text(-64,-92,6.4,'REFUEL PROBE',3)
    bat(-68,-106,1)
    text(-48,-100,6.4,'EXTD',2.6)
    text(-48,-110,6.4,'RET',2.6)
    text(-20,-74,6.4,'DUMP',3)
    bat(-20,-86,-1,square=True)
    rule(-90,-118,-8,-118)
    text(-68,-123,6.4,'ANTI SKID',3)
    bat(-70,-135,1,square=True)
    text(-20,-104,6.4,'MASTER',3)
    text(-20,-109.6,6.4,'RESET',3)
    disk(-20,-128,10,7,4,rubber,18)
    disk(-20,-128,22,6,12,white,20)
    # Parking brake: a striped arm that swings over the board.
    disk(-140,-10,12,9,8,rim,20)
    with part('Switch BRAKE',-140,-10,12):
        rod((0,0,0),(20,-22,30),4.6,rubber,14)
        a, b = Vector((20,-22,30)), Vector((66,-46,34))
        rod(a,b,5,rubber,16)
        for i in range(6):
            rod(a.lerp(b,.04+i*.165),a.lerp(b,.04+i*.165+.08),5.4,safety,16)
        rod(b,b+(b-a).normalized()*3,5,rubber,16,3)
    text(-114,-14,6.4,'PARK',3)

with knee(1):
    # Arresting hook and rounds left.
    slab(76,110,WIDE,86)
    text(72,143,6.4,'HOOK',4.6)
    text(36,140,6.4,'UP',4)
    text(36,76,6.4,'DN',4)
    box(48,108,6.8,17,66,2,shroud,2)
    with part('Handle HOOK',48,118,0):
        loft([[(u*w,v*h-z*.10,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w,h in ((4,5.6,7),(62,5.6,7),(72,5,6))],rim,False)
        rod((-4,-7,70),(20,-7,72),5,rim,14)
        loft([oval(24,y-7,72,7,z,20,.8) if False else [(22+8*cos(i*tau/20),-7+y+0*z,72+z*sin(i*tau/20)) for i in range(20)] for y,z in ((-24,3),(-21,8),(-10,10),(6,10),(15,8),(18,3))][::-1],white)
    bars(20,108,28,54,'tlb')
    for v,word in ((124,'EMERG'),(117,'DOWN'),(110,'PULL'),(103,'TURN')):
        text(21,v,6.4,word,3.2)
    stroke(14,92,22,96,6.4,1,ink)
    stroke(22,96,28,91,6.4,1,ink)
    box(100,106,11,56,34,8,rubber,2)
    text(88,118,11.4,'ROUNDS',3.4)
    box(88,103,11.6,24,13,2,glass,1)
    screen('ROUNDS',88,103,12,22,10)
    box(116,106,12,18,28,4,ivory,1)
    disk(116,106,17,5,6,nickel,16)
    disk(82,142,9,5,4,rubber,16)

    # Displays: what the glass, the VDI and the HSD show.
    slab(76,-20,WIDE,166)
    text(84,56,6.4,'DISPLAYS',4.8)
    text(38,50,6.4,'MODE',3.6)
    for i,(word,name) in enumerate((('T.O.','TO'),('CRUISE','CRUISE'),('A/A','AA'),('A/G','AG'),('LDG','LDG'))):
        v = 36-i*21
        text(14,v,6.4,word,3)
        push(38,v,name)
    for v,title,a,b in ((38,'HUD','DECLUTTER','AWL'),(6,'VDI','MODE','AWL'),(-26,'HSD','MODE','ECM')):
        rule(68,v+10,92,v+10)
        rule(108,v+10,130,v+10)
        text(100,v+10,6.4,title,3.6)
        text(76,v+5,6.4,a,3)
        text(124,v+5,6.4,b,3)
        up,low = (('ON','OFF'),('TV','NORM'),('NAV','ECM'))[(38-v)//32]
        text(57,v-4,6.4,up,2.8)
        text(57,v-13,6.4,low,2.8)
        bat(76,v-9,1 if v == 6 else -1,square=v < 0)
        bat(124,v-9,-1)
    rule(28,-55,62,-55)
    rule(86,-55,128,-55)
    text(74,-55,6.4,'POWER',3.6)
    for u,word in ((32,'VDI'),(76,'HUD'),(122,'HSD/ECM')):
        text(u,-60,6.4,word,3)
        text(u-17,-68,6.4,'ON',2.8)
        text(u-17,-76,6.4,'OFF',2.8)
        bat(u,-72,1,live='POWER' if u == 32 else None)
    text(66,-83,6.4,'STEER CMD',3.4)
    for i,word in enumerate(('TACAN','DEST','AWL','VEC','MAN')):
        text(24+i*20.5,-88,6.4,word,2.4)
    text(136,-68,6.4,'PITCH LAD',2.6)
    disk(138,-84,10,9,4,rubber,20)
    with local(138,-84,10,-.5):
        box(0,0,14,8,16,14,nickel,2)
    for i,name in enumerate(('TACAN','DEST','AWL','VEC','MAN')):
        push(24+i*20.5,-97 if False else -98,name+' STEER')

    slab(76,-128,WIDE,46)
    text(44,-110,6.4,'ELEV LEAD',3.4)
    box(44,-121,8,30,14,3,glass,1)
    screen('LEAD',44,-121,8.6,27,11)
    text(72,-121,6.4,'MILS',3)
    star(44,-141,'',.3,6)
    text(110,-128,6.4,'F-14A',6)

# --- Floor and pedals --------------------------------------------------------------------------
loft([[(-300,y,z),(300,y,z),(300,y,z-14),(-300,y,z-14)][::-1] for y,z in ((-460,-930),(620,-930),(900,-880))],floor,False)
for s in (-1,1):
    for i in range(9):
        disk(s*(116+i%3*40),452+i//3*70,-928.6,4,3,nickel,12)
    # Rudder pedal with its ribs, on its arm.
    with local(s*172,836,-812,.95,'X'):
        box(0,0,6,96,120,12,rail,8)
        for i in range(7):
            box(0,-46+i*15,9,84,5,4,rim,1)
        box(0,64,30,96,8,34,rail,3)
    rod((s*172,870,-820),(s*150,900,-700),9,rim,14)
    # Guard rail of the pedestal, a white strap bent around it.
    strap = [(s*116,700,-690),(s*126,672,-760),(s*132,640,-820),(s*104,560,-926)]
    for p,q in zip(strap,strap[1:]):
        rod(p,q,3.4,white,10)
    for p,q in zip(strap,strap[1:]):
        rod(Vector(p)+Vector((0,34,0)),Vector(q)+Vector((0,34,0)),2,shell,8)

box(0,912,-620,900,6,600,shroud)
box(0,908,-700,640,6,10,rim)
# --- Consoles beside the seat -------------------------------------------------------------------
for s in (-1,1):
    loft([[(s*u,y,v) for u,v in [(228,-930),(228,DECK),(404,DECK),(404,-930)][::s]] for y in (-460,NEAR[1]+2)],shell,False)
    for i in range(22):
        rod((s*228,-440+i*39,DECK-14),(s*226.4,-440+i*39,DECK-14),2.6,nickel,8)
    # Dark wall between the console and the beam of the canopy.
    wall = [[(s*404,y,DECK-6),(s*430,y,DECK+60),(s*424,y,-468),(s*460,y,-468),(s*460,y,DECK-6)] for y in (-460,770)]
    loft(wall if s < 0 else [r[::-1] for r in wall],rail,False)
    for y in (-320,-120,80,280,470,640):
        box(s*424,y,-480,16,18,180,rubber,3)
        for z in (-500,-560,-620):
            rod((s*416,y,z),(s*413,y,z),3.4,nickel,8)
    for z,r,mat in ((-520,5,rubber),(-534,4,rim),(-610,6,rubber)):
        rod((s*418,-460,z),(s*420,560,z),r,mat,12)
    # Hydraulic lines that dive behind the board.
    for i in range(3):
        rod((s*(406+i*7),380,-560+i*9),(s*(444+i*4),640,-470+i*9),3,white if i == 1 else rim,10)
    box(s*414,250,-560,8,120,44,rubber,2)
    with local(s*409.6,250,-582,-s*tau/4,'Y'), local(0,0,0,-s*tau/4):
        for i,word in enumerate(('LIMIT SPEED','GEAR 280','PROBE 400','CANOPY 60')):
            text(0,14-i*9,.6,word,5.4)


def deck(s):
    return local(s*314,0,DECK)


with deck(-1):
    # Throttles, inlet ramps, flaps and engine start.
    slab(-41,338,80,170,'INLET RAMPS')
    for x in (-60,-22):
        bat(x,396,1)
    text(-41,398,6.4,'STOW',2.8)
    text(-41,390,6.4,'AUTO',2.8)
    rule(-74,376,-8,376)
    text(-41,366,6.4,'THROTTLE',3.6)
    text(-60,358,6.4,'MODE',3)
    bat(-60,340,-1)
    for y,word in ((348,'AUTO'),(340,'BOOST'),(332,'MAN')):
        text(-38,y,6.4,word,2.8)
    text(-12,358,6.4,'TEMP',3)
    bat(-12,340,0,square=True)
    text(-56,308,6.4,'ENG CRANK',3)
    text(-56,266,6.4,'L     R',3)
    bars(-56,288,38,50,'lrb')
    bat(-56,284,0,live='START')
    text(-16,308,6.4,'RUD TRIM',3)
    box(-16,288,11,22,14,6,white,2)
    stroke(-16,281,-16,295,11.4,1,plate)
    # Quadrant: arched slots, and the pale guard of the wing sweep handle.
    for x0,x1,h,mat in ((4,62,34,rubber),(8,17,35.4,glass),(24,33,35.4,glass),(40,49,35.4,glass),(62,78,40,shell)):
        profile = [(338+84*cos(tau/2*i/20),6+h*sin(tau/2*i/20)) for i in range(21)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    for y,word,z in ((398,'MAX',32),(364,'MIL',39.4),(300,'IDLE',38),(272,'OFF',30)):
        with local(56,y,z,-(y-338)/190,'X'):
            text(0,0,2,word,3.4)
    # Flap lever: a curved white paddle outboard of the throttles.
    with local(2,372,34):
        rod((0,0,-20),(-10,0,22),3,nickel,10)
        with local(-22,0,24,.22,'Y'):
            box(0,0,6,28,30,9,white,4)
            for i,c in enumerate('FLAP'):
                text(0,9-i*6.2,6.4,c,4.4,plate)
    # Emergency wing sweep handle under its guard.
    with local(70,372,42):
        rod((0,0,-10),(0,0,30),3.4,nickel,10)
        box(0,0,40,12,26,12,safety,3)

    slab(0,190,170,110,'AFCS')
    text(0,226,6.4,'STAB AUG',3.4)
    for x,word in ((-52,'PITCH'),(0,'ROLL'),(52,'YAW')):
        text(x,216,6.4,word,3)
        text(x+16,204,6.4,'ON',2.6)
        text(x+16,192,6.4,'OFF',2.6)
        bat(x,200,1)
    rule(-70,180,-26,180)
    rule(26,180,70,180)
    text(0,180,6.4,'AUTOPILOT',3.4)
    for x,word in ((-60,'VEC/PCD'),(-20,'ALT'),(20,'HDG'),(60,'ENGAGE')):
        text(x,171,6.4,word,2.8)
        bat(x,154,-1,square=x < 60)

    # Radio, with its channel window.
    slab(0,68,170,126)
    text(-74,94,6.4,'UHF',4.6)
    box(0,112,12,72,22,8,rubber,2)
    box(0,112,12.6,62,13,2,glass,1)
    screen('UHF SET',0,112,13,60,12)
    star(-54,110,'VOL',.6,6)
    star(58,110,'BRT',-.4,6)
    dial(-50,56,'',[(1.1,'GUARD'),(0,'MANUAL'),(-1.1,'PRESET')],-1.1,11)
    dial(50,56,'',[(1.1,'ADF'),(0,'BOTH'),(-1.1,'MAIN')],0,11)
    star(0,56,'CHAN SEL',.2,10)
    box(0,20,9,150,22,4,ivory,2)
    for i in range(4):
        stroke(-70,12+i*5.4,70,12+i*5.4,9.3,.6,plate)
    for i in range(5):
        stroke(-70+i*35,12,-70+i*35,29,9.3,.6,plate)

    slab(0,-46,170,96,'TACAN')
    dial(-46,-46,'',[(1.1,'REC'),(0,'T/R'),(-1.1,'A/A')],0,11)
    dial(40,-46,'CHANNEL',[],.7,13)
    counter(40,-78,'029',9,13)
    # What the pilot turns on for the back seat: coolant and transmitter of the AWG-9.
    slab(0,-146,170,98,'AWG-9')
    text(-44,-116,6.4,'RADAR',3.6)
    for a,word in ((1.05,'STBY'),(-1.05,'XMT')):
        text(-44-sin(a)*25,-138+cos(a)*20,6.4,word,3)
    knob(-44,-140,'',0,12,ivory,live='RADAR')
    switch(36,-140,'LIQ COOL','AWG-9','OFF',1)
    blank(0,-250,170,102)
    blank(0,-380,170,150)

with deck(1):
    # Caution and advisory lights: a live face, four columns of twelve.
    slab(0,356,174,132)
    gap(0,356,138,108,'CAUTION')
    slab(0,258,170,58,'MASTER GEN')
    for x,word in ((-58,'L'),(-22,'R')):
        text(x,272,6.4,word,3.6)
        text(x+17,262,6.4,'NORM',2.6)
        text(x+17,248,6.4,'OFF',2.6)
        bat(x,252,1,live='BATT' if x < -50 else None)
    text(30,276,6.4,'EMERG',3.6)
    bars(24,256,30,30,'tl')
    text(26,256,6.4,'NORM',3)
    guard(62,256,'',red)
    # Lights: thumb wheels and floods.
    slab(0,156,170,138,'MASTER LIGHT')
    for i,word in enumerate(('ACM','INDEXER','INSTRUMENT','CONSOLE','FORMATION')):
        y = 204-i*22
        text(-8,y+8,6.4,word,2.8)
        box(-8,y,10,34,9,6,rubber,2)
        for j in range(5):
            box(-20+j*6,y,11,5,8,4,ivory if j%2 else white,1)
    for y,word in ((196,'WING'),(166,'TAIL'),(130,'ANTI COL')):
        text(-60,y+12,6.4,word,3)
        bat(-60,y-4,1,square=y > 140)
    for y,word,live in ((190,'WHITE FLOOD','FLOOD'),(134,'NIGHT VISION','NVG')):
        text(52,y+22,6.4,word,2.8)
        knob(52,y,'',0,11,ivory,live=live)

    slab(0,26,170,116,'AIR CONDITION')
    for x,word in ((-66,'TEMP'),(-34,'PRESS'),(-4,'RAM')):
        text(x,62,6.4,word,2.8)
        bat(x,46,1,square=x > -10)
    text(48,72,6.4,'AIR SOURCE',3)
    for i,word in enumerate(('RAM','L ENG','R ENG','BOTH','OFF')):
        y = 60-i*20
        text(34,y,6.4,word,2.8)
        with local(64,y,8,tau/8 if i == 3 else 0):
            box(0,0,7,15,15,10,ivory,3)
            disk(0,0,7.4,6,1,nickel,20)
    for j in range(5):
        box(-60+j*7,-2,11,6,10,5,ivory if j%2 else white,1)
    text(-46,10,6.4,'COOL  WARM',2.8)
    slab(0,-66,170,62,'EXT ENVIRONMENT')
    bat(-40,-72,-1)
    bat(36,-72,0,square=True)
    text(-40,-54,6.4,'WSHLD',2.8)
    text(36,-54,6.4,'ANTI ICE',2.8)
    slab(0,-150,170,100,'MASTER TEST')
    dial(-40,-154,'',[(1.6,'INST'),(.8,'OBC'),(0,'GEN'),(-.8,'FLT'),(-1.6,'OFF')],-1.6,13)
    text(-16,-116,6.4,'GO   NO GO',3)
    guard(50,-150,'EMERG HYD',red)
    blank(0,-250,170,96)
    blank(0,-380,170,156)


def throttles():
    """White metal grips: a plain outboard one, and one full of switches inboard."""
    for name,x in (('L',-286),('R',-262)):
        with part('Throttle '+name,x,338,DECK-6):
            rod((0,0,30),(0,4,92),4,nickel,12)
            rod((0,4,86),(0,4,96),7,rim,14)
            if name == 'L':
                loft([oval(-8,y,z,a,b,28,.62) for z,y,a,b in ((92,4,8,20),(97,4,11,28),(108,4,12.5,33),(122,2,12.5,32),(131,-2,10,26),(135,-4,6,16))],metal)
            else:
                loft([oval(10,y,z,a,b,28,.62) for z,y,a,b in ((92,4,8,18),(97,4,13,28),(110,4,16,33),(128,1,16,32),(138,-4,12,26),(142,-6,7,15))],metal)
                with local(26,0,114,tau/4,'Y'):
                    disk(4,8,3,9,6,rim,20)
                    disk(4,8,8,6,6,rubber,20)
                    disk(-14,-10,3,6,5,rubber,16)
                    box(-14,12,5,8,14,6,rubber,2)
                    disk(12,-14,7,8,9,rubber,20)
                text(10,14,142.6,'CADC',3,plate)


def stick():
    """The grip of the F-14: a drum with the weapon selector on the left of its head."""
    with local(0,470,-905):
        loft([oval(0,0,z,r,r,28) for z,r in ((-24,70),(4,70),(12,58))],shell)
        loft([oval(0,0,z,r,r,28) for z,r in ((12,50),(22,44),(28,50),(36,40),(42,45),(50,34),(56,39),(64,29))],rubber)
        with part('Stick',0,0,20), local(0,0,-20):
            loft([oval(0,y,z,r,r,24) for z,r,y in ((60,24,0),(76,21,0),(150,20,3),(214,19,8))],white)
            loft([oval(0,y,z,r,r,24) for z,r,y in ((206,23,8),(212,27,8),(250,27,10),(256,22,10))],rubber)
            with local(0,8,132), local(0,0,0,-.10,'X'):
                rings = [(120,0,0,21,23),(134,0,0,19,23),(152,1,1,18,23),(172,2,4,18,22),
                    (190,3,8,18,22),(208,2,11,21,24),(222,2,13,27,28),(238,2,15,31,30),(252,2,19,31,28),(264,2,24,27,21),(270,2,27,18,11)]
                loft([oval(x,y,z,a,b,32,.7) for z,x,y,a,b in rings],grip)
                # Ribs on the back of the handle.
                for i in range(9):
                    box(8,-20.4+i*.5,146+i*7,15,4,3,rubber,1)
                rod((0,30,232),(0,44,212),9,red)
                # Drum of the selector, with its red button.
                rod((-18,4,240),(-52,0,238),25,rubber,30)
                rod((-26,3.4,239.6),(-30,3,239.4),26.4,rim,30)
                rod((-52,0,238),(-55,-.4,237.8),24,grip,30,18)
                with local(-36,-22,232,1.5,'X'):
                    disk(0,0,5,6.6,6,red,18)
                    box(6,12,3.4,12,3,2,ink)
                    box(6,-2,3.4,3,8,2,ink)
                # Trim hat on the face, bomb release and its guard on the right.
                with local(4,-12,244,1.02,'X'):
                    disk(0,0,4,15,8,rubber,30)
                    disk(0,0,7,12,5,rim,30)
                    loft([oval(0,0,z,r,r,24) for z,r in ((6,8),(13,9),(16,6))],rubber)
                    disk(0,0,17,2,2,safety,12)
                rod((30,6,254),(44,2,260),8,rubber,18)
                rod((44,2,260),(50,.4,262.6),6.6,red,18)
                # Two white keys on the left of the handle.
                for z in (196,170):
                    with local(-17,-12,z,-.8,'Y'), local(0,0,0,.6,'X'):
                        box(0,0,5,12,14,9,white,2)


throttles()
stick()
with local(-14,0,DECK+640):
    hose()

build('Tomcat side consoles', str(Path(__file__).with_suffix('.glb')), 'Tomcat')

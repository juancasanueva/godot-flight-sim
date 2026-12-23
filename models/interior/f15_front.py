"""What the instrument panels of the F-15E and the F-15EX share: paints, small controls, the
glareshield with its boards, landing gear, starter and quarter panels.

Used by strike_front.py and eagle_front.py; coordinates are those of front_kit.py.
"""
from math import cos, sin, tau

from front_kit import *

# Black units on pale grey boards, with lavender keys.
for coat,rgb in [(frame,'4c5257'),(rim,'4a4c4c'),(panel,'2a2c2d'),(hood,'222324'),(key,'b4b4c2'),(black,'0f1011'),(boot,'18191a')]:
    recolor(coat,rgb)
shell = paint('Phosphate', '848d95', .10, .10, .68)
pale = paint('Knobs', 'c3c5c8', .16, .1, .5)
tin = paint('Unit frame', '3a3c38', .11, .15, .6)
orange = paint('Danger orange', 'd98a26', .4)
wine = paint('Handle plastic', '53201f', .10, .05, .5)
GREEN, AMBER, RED = '3fae5e', 'd9922c', 'd2402c'
PANEL = 742  # Front of the instrument boards.


HOOD = [(0,118),(122,120),(216,134),(286,156),(324,184),(348,224),(368,262),(398,304),(404,332),(386,402)]


def sign(x, y, z, w, h, word, size, name, rgb, back=black):
    """Dark light whose legend burns in its own colour."""
    cap(x,y,z,w,h,'',3,back,white,4)
    label(x,y,z-4,word,size,lamp(name,rgb))


def danger(x, y, z, w, h, angle=0, color=yellow):
    """Broad diagonal stripes, as on every emergency control."""
    c, s = cos(angle), sin(angle)
    box(x,y,z,w,h,1,color,angle=angle)
    step, u = 15, -w/2-h*.7
    while u < w/2:
        points = [(max(-w/2,min(w/2,a)),b) for a,b in [(u,h/2),(u+7,h/2),(u+7+h*.7,-h/2),(u+h*.7,-h/2)]]
        # Cut the ends so that a stripe never leaves the plate.
        whole = u >= -w/2 and u+7+h*.7 <= w/2
        if whole:
            plate([(x+a*c-b*s,y+a*s+b*c) for a,b in points],z-.25,.3,boot)
        else:
            low, high = -w/2, w/2
            cut = []
            for k in range(9):
                b = h/2-h*k/8
                left = u+h*.7*k/8
                cut.append((max(low,min(high,left)),max(low,min(high,left+7)),b))
            for (l0,r0,b0),(l1,r1,b1) in zip(cut,cut[1:]):
                if r0-l0 > .3 or r1-l1 > .3:
                    quad = [(l0,b0),(max(r0,l0+.01),b0),(max(r1,l1+.01),b1),(l1,b1)]
                    plate([(x+a*c-b*s,y+a*s+b*c) for a,b in quad],z-.25,.3,boot)
        u += step


def grip(x, y, z, r, long, color=pale, name=None, angle=0):
    """Tall ribbed knob with its index line."""
    disc(x,y,z-2,r+1.8,black,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.86,color,28,r)
    for i in range(14):
        a = tau*(i+.5)/14
        box(x+r*.93*cos(a),y+r*.93*sin(a),z-long*.62,1.5,2,long*.55,color,angle=a)
    u, v = way(angle)
    line(x,y,x+u*r*.78,y+v*r*.78,z-long-.4,boot,1.3)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def fire(x, y, name):
    """Guarded push light split in four."""
    glow = lamp(name,'5c1a14')
    cap(x,y,PANEL-3,18,15,'',3,black,white,4)
    for u in (-1,1):
        for v in (-1,1):
            box(x+u*4.3,y+v*3.5,PANEL-7.8,7.4,6,1,glow,.6)
    label(x,y-3.5,PANEL-7.9,'FIRE',5,white)
    label(x,y+3.5,PANEL-7.9,'PUSH',5,white)


def cowl(foot=514):
    """Glareshield and the pale boards below it, open for the legs under `foot`."""
    half = [(0,126),(120,128),(212,142),(281,163),(317,190),(341,229),(361,266),(389,308),(394,332),(376,400),(366,400),(366,650),(242,650),(242,foot),(0,foot)]
    for s in (-1,1):
        plate([(s*x,y) for x,y in half],PANEL,24,shell)
        # Return of the board into the footwell, and rivets along its edges.
        box(s*171,foot+3,PANEL+2,142,6,60,shell)
        box(s*239,(foot+3+650)/2,PANEL+2,6,647-foot-1,60,shell)
        for i in range(9):
            disc(s*(108+i*15.5),foot-5,PANEL-.8,1.9,rim,2)
        for i in range(8):
            disc(s*361,416+i*32,PANEL-.8,2.6,rim,2)

    arch = [(-x,y) for x,y in HOOD[:0:-1]]+HOOD
    profiles = []
    for z,k,drop in [(676,1.01,0),(700,1.0,0),(742,1,-2),(840,.93,-7),(920,.82,-10),(1000,.68,-13)]:
        lower = [(x-max(-1,min(1,x/300))*8,y+(8 if abs(x) < 300 else 4)) for x,y in reversed(arch)]
        profiles.append([(x*k,y+drop,z) for x,y in arch+lower])
    loft(profiles,hood,True)
    for s in (-1,1):
        # Rolled rubber edge that catches the light.
        for (x,y),(a,b) in zip(HOOD,HOOD[1:]):
            rod((s*x,y+4,675),(s*a,b+4,675),4.4,hood,12)


def gear():
    """Landing gear handle with its lights."""
    Z = PANEL-4
    box(-331,584,Z,66,128,18,panel,3,bevel=1.5)
    corners(-331,584,Z,28.4,59.4,2.2)
    label(-331,524,Z,'WHEELS',3.2,white)
    for x,y,word in [(-331,532,'NOSE'),(-343,543,'LEFT'),(-319,543,'RIGHT')]:
        sign(x,y,Z,22,9,word,5,word,GREEN)
    label(-352,558,Z,'U\nP',4.4,white)
    label(-352,618,Z,'D\nN',4.4,white)
    label(-344,640,Z,'LDG GR',4.4,white)
    box(-342,586,Z-1,11,62,3,black,3)
    first = len(faces)
    rod((-342,586,Z-56),(-342,586,Z-1),3.6,alloy,14)
    rod((-351,586,Z-62),(-333,586,Z-62),14.6,lamp('GEAR UNSAFE','7c2a26'),32)
    for x in (-352.4,-332.8):
        rod((x,586,Z-62),(x+1.2,586,Z-62),10.4,wine,24)
    for x in (-346,-342,-338):
        rod((x-.5,586,Z-62),(x+.5,586,Z-62),14.9,wine,32)
    moving.append(('Handle GEAR',dial_frame(-342,586,Z-1),first,len(faces)))
    disc(-314,574,Z-6,5,pale,7)
    label(-314,592,Z,'WARN\nTONE\nSIL',3.4,white)


def starter():
    """Handle of the jet fuel starter, and the parking brake."""
    Z = PANEL-4
    box(305,584,Z,116,116,18,panel,3,bevel=1.5)
    corners(305,584,Z,52.4,52.4,2.6)
    label(256,584,Z,'J\nE\nT\n\nF\nU\nE\nL',4,white)
    label(263,588,Z,'S\nT\nA\nR\nT\nE\nR',4,white)
    rod((285,570,Z-4),(285,570,Z),14,screw,6)
    rod((285,570,Z-10),(285,570,Z-4),9,rim,24)
    first = len(faces)
    rod((285,570,Z-30),(285,570,Z-6),4.6,alloy,16)
    loft([[(285+u*w,570+v*h,Z-30-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,6,24),(6,9,30),(0,9,30)]],pale)
    label(285,570,Z-39,'P\nU\nL\nL',5,boot)
    moving.append(('Switch START',dial_frame(285,570,Z-6),first,len(faces)))
    label(335,544,Z,'BRAKEHOLD',4.4,white)
    label(335,552,Z,'ON',4,white)
    label(335,592,Z,'OFF',4,white)
    lever('BRAKE',335,572,Z,26)
    label(305,628,Z,'CARRY-ON CARGO: NONE',2.6,ivory)


def quarters(number='91-0318', limit='TIRE LIMIT\n217 KTS'):
    """Boards between the instruments and the consoles: hook, flaps, cautions and vent."""
    HINGE, SWING, WIDE = 366, .87, 176
    with turned(-HINGE,PANEL,-SWING):
        plate([(-HINGE,404),(-HINGE-WIDE,404),(-HINGE-WIDE,650),(-HINGE,650)],PANEL,14,shell)
        for i in range(8):
            disc(-HINGE-8,418+i*31,PANEL-1,3.4,rim,2)
            disc(-HINGE-WIDE+8,418+i*31,PANEL-1,3.4,rim,2)
        # Arresting hook beside the stripes of the emergency gear.
        box(-448,446,PANEL-4,136,54,14,panel,4,bevel=1.5)
        corners(-448,446,PANEL-4,62,21,2.6)
        danger(-476,440,PANEL-4.6,62,22,0,orange)
        label(-476,459,PANEL-4,'EMERG LG',5,white)
        label(-412,427,PANEL-4,'UP',4,white)
        label(-412,465,PANEL-4,'DOWN',4,white)
        label(-394,446,PANEL-4,'H\nO\nO\nK',4.4,white)
        lever('HOOK',-412,446,PANEL-4)
        # Flaps: on the way above, down below.
        box(-404,508,PANEL-3,36,40,5,boot,2,bevel=1)
        sign(-404,498,PANEL-3,31,16,'FLAP',8,'FLAP MOVING',AMBER)
        sign(-404,517,PANEL-3,31,16,'FLAP',8,'FLAP',GREEN)
        box(-404,560,PANEL-2,44,48,4,panel,2,bevel=1)
        # Emergency gear: a striped tee handle.
        rod((-462,530,PANEL-5),(-462,530,PANEL),15,screw,6)
        rod((-462,530,PANEL-34),(-462,530,PANEL-5),5,rim,16)
        loft([[(-462+u*w,530+v*h,PANEL-34-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,8,27),(6,11,33),(0,11,33)]],yellow)
        for v in (-24,-12,12,24):
            line(-471,530+v+3,-453,530+v-3,PANEL-43.4,boot,3.4)
        box(-462,530,PANEL-43.6,8,26,.6,boot,1)
        label(-462,530,PANEL-43.8,'P\nU\nL\nL',5.4,yellow)
        box(-504,560,PANEL-2,44,74,4,panel,2,bevel=1)
        label(-504,536,PANEL-2,'RADIO CALL',4,white)
        label(-504,552,PANEL-2,number,7.4,white)
        label(-504,576,PANEL-2,limit,4,white)

    with turned(HINGE,PANEL,SWING):
        plate([(HINGE,404),(HINGE+WIDE,404),(HINGE+WIDE,650),(HINGE,650)],PANEL,14,shell)
        for i in range(8):
            disc(HINGE+8,418+i*31,PANEL-1,3.4,rim,2)
            disc(HINGE+WIDE-8,418+i*31,PANEL-1,3.4,rim,2)
        # Caution lights: a live face, two columns of ten.
        box(416,492,PANEL-6,72,124,14,panel,4,bevel=1.5)
        corners(416,492,PANEL-6,31,57,2.4)
        box(416,492,PANEL-7,60,107,3,black,1)
        screen('CAUTION',416,492,PANEL-7.6,58,104,crt)
        label(416,549.6,PANEL-6,'CAUTION',3.6,white)
        # Emergency vent.
        box(494,468,PANEL-3,50,58,8,panel,3,bevel=1)
        danger(494,457,PANEL-3.4,46,32)
        label(494,479,PANEL-3,'TURN',4.4,white)
        label(494,490,PANEL-3,'PULL',4.4,white)
        rod((494,532,PANEL-5),(494,532,PANEL),13,screw,6)
        rod((494,532,PANEL-28),(494,532,PANEL-5),5,rim,16)
        loft([[(494+u*w,532+v*h,PANEL-28-d) for u,v in [(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]] for d,w,h in [(9,7,27),(6,10,33),(0,10,33)]],yellow)
        box(494,532,PANEL-37.6,8,46,.6,boot,1)
        label(494,532,PANEL-37.8,'E\nM\nE\nR\nG\n\nV\nE\nN\nT',3.6,yellow)
        # Louvred outlet of the cabin air.
        box(416,602,PANEL-3,76,62,8,panel,4,bevel=1)
        for i in range(6):
            for s in (-1,1):
                box(416+s*16,580+i*8.6,PANEL-4,28,5.4,3,black,1)
                box(416+s*16,582.6+i*8.6,PANEL-6,28,1.4,5,rim)

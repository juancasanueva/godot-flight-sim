"""What the side consoles of the F-15E and the F-15EX share: the tub, small controls, the
throttle quadrant, the oxygen hose, the throttles and the centre stick.

Used by strike_sides.py and eagle_sides.py; dimensions are those of tray_kit.py.
"""
from contextlib import contextmanager
from math import cos, sin, tau

from tray_kit import *

wall = paint('Side wall', '4d565f', .12, .7)
collar = paint('Switch collar', 'b0532c', .1, .6)
jade = paint('Guard green', '2f6b45', .1, .6)

DECK = -640
WIDE = 148 # Of the panels beside the seat.
SLOPE = 98 # Of the panels at the wall.
TILT = .14


@contextmanager
def inner(s):
    with local(s*300,0,DECK):
        yield


@contextmanager
def outer(s):
    with local(s*376,0,DECK,-s*TILT,'Y'), local(s*51,0,0):
        yield


def switch(x, y, title, up='ON', low='OFF', way=1, live=None, mid=''):
    """Bat switch in its orange collar, with a word at each end."""
    text(x,y+22,6.4,title,3.7)
    text(x,y+14.6,6.4,up,3)
    text(x,y-14.6,6.4,low,3)
    if mid:
        text(x+15,y,6.4,mid,3)
    disk(x,y,7.4,8.6,2,nickel,20)
    disk(x,y,7.8,6.8,2,collar,20)
    disk(x,y,9.4,4.6,3,rubber,14)
    if live:
        with part('Switch '+live,x,y,9):
            lever(0,0,-9,0)
    else:
        lever(x,y,0,way*5)


def dial(x, y, title, words, angle, r=11, live=None):
    """Rotary switch with its positions around it."""
    knob(x,y,'',angle,r,ivory,live)
    text(x,y+r+13,6.4,title,3.8)
    for a,word in words:
        text(x-sin(a)*(r+9),y+cos(a)*(r+6),6.4,word,2.9)


def star(x, y, title, angle, r=9):
    """Fluted knob, bright at the clockwise end."""
    disk(x,y,8,r+2,3,rubber,24)
    for i in range(6):
        with local(x,y,8,angle+i*tau/6):
            box(0,r*.55,13,r*.72,r*.9,13,ivory,2)
    disk(x,y,20,r*.72,12,ivory,20)
    with local(x,y,20.6,angle):
        stroke(0,0,0,r*.9,0,1.4,plate)
    text(x,y+r+8,6.4,title,3.6)


def button(x, y, title, r=6, mat=rim):
    text(x,y+r+7,6.4,title,3.4)
    disk(x,y,8,r+2,3,rubber,20)
    disk(x,y,11,r,4,mat,20)


def guard(x, y, title, mat=red, low=''):
    """A lever under its hinged cover."""
    text(x,y+27,6.4,title,3.6)
    box(x,y,7,25,42,2,rubber,1)
    for i in (-9,9):
        box(x+i,y,17,3,38,11,mat,1)
    with local(x,y-2,19,.12,'X'):
        box(0,0,3,21,36,4,mat,1.5)
        box(0,-18,2,21,5,10,mat,1)
    if low:
        text(x,y-27,6.4,low,3.2)


def blank(x, y, w, h):
    box(x,y,5,w,h,7,rubber,3)
    box(x,y,6,w-2,h-2,2,plate,3)
    for a in (-1,1):
        for b in (-1,1):
            screw(x+a*(w/2-6),y+b*(h/2-6),6)


def rule(x, y, u, v):
    stroke(x,y,u,v,6.4,.8,ink)


def hanging(s, y, word, z=-500):
    box(s*452,y,z+36,14,34,14,rubber,2)
    box(s*448,y,z+26,20,24,62,red,3)
    box(s*443,y,z-32,14,24,12,red,2)
    with local(s*437.6,y,z,-s*tau/4,'Y'), local(0,0,0,-tau/4*s):
        box(0,0,.5,15,42,1,rubber,1)
        for i,c in enumerate(word):
            text(0,15-i*10,.9,c,7)


def tub():
    """Boxes under the panels and the walls beside them, open where the legs go."""
    for s in (-1,1):
        # Boxes under the panels, open where the legs go.
        loft([[(s*u,y,v) for u,v in [(224,-921),(224,DECK),(376,DECK),(472,DECK+13.5),(472,-921)][::s]] for y in (-460,752)],shell,False)
        box(s*224,146,DECK+3,7,1212,34,shell,2)
        for i in range(30):
            rod((s*221,-440+i*40,DECK-14),(s*219.4,-440+i*40,DECK-14),2.6,rim,8)
        # Dark wall between pale frames, with a duct along its foot.
        box(s*492,146,-420,44,1212,300,wall,3)
        for y in (-330,-70,190,428,640):
            box(s*464,y,-420,22,46,210,shell if y in (190,640) else wall,3)
            for z in (-446,-560):
                for d in (-12,12):
                    rod((s*453,y+d,z),(s*450.6,y+d,z),4.6,nickel if d > 0 else rim,6)
        for y in range(-440,740,60):
            rod((s*470,y,-604),(s*468,y,-604),2.6,rim,8)
        rod((s*463,-460,-592),(s*463,752,-592),6,rubber,16)
        rod((s*464,-460,-576),(s*464,752,-576),4,wall,14)
        box(s*468,310,-452,6,150,26,rail,2)


def quadrant(marks=True):
    """Arched drum with its brushed slots, friction lever and rudder trim."""
    def drum(x0, x1, h, reach, mat):
        profile = [(462+reach*cos(tau/2*i/20),6+h*sin(tau/2*i/20)) for i in range(21)]
        loft([[(x,y,z) for y,z in profile] for x in (x0,x1)],mat,False)
    drum(-64,70,30,146,rail)
    for x in (-34,22):
        drum(x-7,x+7,31.4,146,glass)
    for y,word,z in ((566,'MAX',30.2),(512,'MIL',36),(404,'IDLE',36),(352,'OFF',28)) if marks else ():
        with local(-6,y,z,-(y-462)/330,'X'):
            box(0,0,1,38,12,1.4,plate,1)
            text(0,0,1.4,word,5)
    # Friction lever on the inboard face.
    rod((70,462,14),(74,462,14),11,rim,24)
    box(75,430,24,7,64,9,rim,3)
    disk(75,398,30,8,14,rubber,20)
    text(56,330,6.4,'FRICTION',3.4)
    switch(56,302,'RUD ADJ','','',0)


def hose():
    """Hose of the oxygen mask, from the console to the pilot."""
    curve = [(236,-80,DECK+34),(238,20,DECK+66),(222,96,DECK+58),(196,130,DECK+10),(176,90,DECK-20)]
    for p,q in zip(curve,curve[1:]):
        n = 9
        for i in range(n):
            a = Vector(p).lerp(Vector(q),i/n)
            b = Vector(p).lerp(Vector(q),(i+.62)/n)
            c = Vector(p).lerp(Vector(q),(i+1)/n)
            rod(a,b,14,rubber,16)
            rod(b,c,12,rim,16)


def throttles():
    """Two tall rounded grips side by side."""
    for name,at in (('L',-34),('R',22)):
        with inner(-1):
            with part('Throttle '+name,at,462,-10), local(0,0,10):
                box(0,0,96,8,30,90,rail,2)
                wide = 26.4
                loft([oval(0,y,z,a,b,32,.62) for z,y,a,b in
                      [(84,2,wide*.7,26),(90,2,wide*.92,34),(104,2,wide,41),(130,3,wide,45),(156,0,wide,44),(172,-6,wide*.97,38),(183,-12,wide*.86,28),(188,-15,wide*.6,18)]],grip)
                # Seam across the top and the finger lift ahead of it.
                loft([oval(0,y,z,a,b,32,.62) for z,y,a,b in [(141,2,wide+.5,45.6),(143.4,2,wide+.5,45.6)]],rubber)
                box(0,50,122,30,9,34,nickel,3)
                if name == 'R':
                    # Controls under the thumb, on the inboard face.
                    with local(wide-1,0,132,tau/4,'Y'):
                        disk(-26,10,7,11,8,rim,24)
                        disk(-26,10,14,7,8,ivory,24)
                        for i in range(3):
                            disk(-26,10,15+i,7-i*1.6,1,ivory,24)
                        disk(0,2,7,10,8,rim,6)
                        loft([oval(0,2,z,r,r,20) for z,r in ((7,8),(12,8),(16,5))],nickel)
                        box(24,-4,12,15,22,12,ivory,3)
                        disk(26,20,8,6,8,red,20)
                else:
                    # Wheel for the elevation of the antenna.
                    with local(-6,-22,182,tau/4,'Y'):
                        disk(0,0,8,12,16,rim,32)
                        for i in range(16):
                            with local(0,0,0,i*tau/16):
                                box(0,12,8,2,2,16,rubber)
                    box(12,-40,150,16,8,18,ivory,3)


def stick():
    with local(0,452,-905):
        loft([oval(0,0,z,r,r,28) for z,r in ((-10,70),(4,70),(12,58))],shell)
        loft([oval(0,0,z,r,r,28) for z,r in ((12,54),(20,49),(26,55),(34,45),(40,50),(48,39),(54,44),(62,33),(68,37),(78,27))],rubber)
        with part('Stick',0,0,20), local(0,0,-20):
            loft([oval(0,y,z,r,r,24) for z,r,y in ((60,25,0),(76,22,0),(130,19,2),(210,17,6))],shell)
            loft([oval(0,y,z,r,r,24) for z,r,y in ((204,21,6),(209,24,6),(226,24,7),(231,20,7))],rim)
            disk(0,7,238,14,10,rubber,24)
            with local(0,6,112):
                stick_grip()

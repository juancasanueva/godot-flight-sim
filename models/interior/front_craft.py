"""More tools for front panels in baked light: turned bezels, pale screws, bat switches,
milled knobs. Used with front_kit.py by the scripts that build with `lit=True`.

A paint that front_kit.py does not have is looked up by its name, so the script has to mix it first.
"""
from math import cos, sin, tau

from front_kit import *


def named(title):
    """Paint of the script that runs."""
    return next(i for i,mat in enumerate(palette) if mat.name == title)


def cross(x, y, z, r=2.8):
    """Pale slotted screw."""
    disc(x,y,z-.3,r*1.18,boot)
    rod((x,y,z-1.9),(x,y,z),r*.86,alloy,16,r*1.04)
    box(x,y,z-2,r*1.5,r*.26,.2,boot,angle=x*7+y*13)


def edges(x, y, z, a, b, r=2.4):
    for i in (-a,a):
        for j in (-b,b):
            cross(x+i,y+j,z,r)


def border(points, z, color=None, w=1.1, closed=True):
    for (x,y),(a,b) in zip(points,points[1:]+points[:1] if closed else points[1:]):
        line(x,y,a,b,z,named('Engraving') if color is None else color,w)


def plaque(x, y, z, word, w, h, size, color=black):
    """Black name plate riveted on the enamel."""
    box(x,y,z-1,w,h,2,color,1.2)
    label(x,y,z-1,word,size,white)


def bat(x, y, z, way=1, live=None, long=20, side=0, tip=None):
    """Bat switch with a pale handle in a steel nut."""
    disc(x,y,z-1,6.6,boot)
    rod((x,y,z-4),(x,y,z),5.2,alloy,6,5.6)
    first = len(faces)
    d, e = (0,0) if live else (-6*way,6*side)
    rod((x+e*.75,y+d*.75,z-long+4),(x,y,z-3),2.2,named('Phosphate'),12,1.9)
    rod((x+e*1.4,y+d*1.4,z-long-8),(x+e*.75,y+d*.75,z-long+4),4,named('Knobs') if tip is None else tip,16,2.6)
    if live:
        moving.append(('Switch '+live,dial_frame(x,y,z-3),first,len(faces)))


def ribbed(x, y, z, r, long, n=20, name=None, angle=0, color=panel):
    """Knob with a deeply milled edge and a white mark."""
    disc(x,y,z-2,r+1.4,boot,4)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-2),r*.84,color,24,r*.84)
    for i in range(n):
        a = tau*i/n
        box(x+r*.88*cos(a),y+r*.88*sin(a),z-long+1.4,r*.26,1.6,long-3,rim,angle=a)
    rod((x,y,z-long-1.4),(x,y,z-long),r*.64,boot,24,r*.74)
    u, v = sin(angle), -cos(angle)
    line(x+u*r*.1,y+v*r*.1,x+u*r*.62,y+v*r*.62,z-long-1.7,white,1.1)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-long*.5),first,len(faces)))


def push(x, y, z, r=6, color=None):
    """Round push button in a steel collar."""
    ring(x,y,z-2,r+1.8,1.8,alloy,3,24)
    rod((x,y,z-5),(x,y,z),r*.86,named('Knobs') if color is None else color,24,r*.9)


def table(points):
    def turn(v):
        for (a,p),(b,q) in zip(points,points[1:]):
            if v <= b:
                return p+(q-p)*(v-a)/(b-a)
        return points[-1][1]
    return turn


def lathe(x, y, path, color, n=64):
    """Ring turned about an axis that points at the pilot, from (radius, depth) pairs."""
    loft([[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for r,z in path],color,True,False)


def gauge(x, y, r, z, screws=True):
    """Round instrument: a turned bezel, the face at its bottom and a glass over the needles."""
    if screws:
        edges(x,y,z,r*.88+2,r*.88+2)
    lathe(x,y,[(r+.7,z-5),(r+1,z-12.4),(r+1.8,z-13.4),(r+3.2,z-13.2),(r+4.3,z-11.6),(r+4.6,z+3)],boot)
    disc(x,y,z-5.2,r+.9,face,2)
    disc(x,y,z-12.2,r+1.1,named('Gauge glass'),.2)
    return z-5.8


def bezel(x, y, z, w, h, wide=3, tall=5, color=boot):
    """Raised frame around a window."""
    for a,b,c,d in ((x,y-h/2-wide/2,w+2*wide,wide),(x,y+h/2+wide/2,w+2*wide,wide),(x-w/2-wide/2,y,wide,h),(x+w/2+wide/2,y,wide,h)):
        box(a,b,z-tall,c,d,tall+1,color,bevel=.7)


def words(x, y, z, r, f, pairs, size, color=white):
    for value,word in pairs:
        u,v = way(f(value))
        label(x+u*r,y+v*r,z,word,size,color)


def cushion(x, y, z, w, h, deep, corner, r, color=None, n=9):
    """Padded block with a round edge of radius `r` toward the pilot."""
    def section(d, t):
        a, b, c = w/2-t, h/2-t, max(corner-t,4)
        return [(x+u*(a-c)+c*cos(k),y+v*(b-c)+c*sin(k),d) for u,v,first in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3))
            for k in [(first+i/n)*tau/4 for i in range(n+1)]]
    loft([section(z+r*(1-sin(a)),r*(1-cos(a))) for a in [tau/4*(1-i/8) for i in range(9)]]+[section(z+deep,0)],named('Padding') if color is None else color,True)


def octagon(x, y, z, w, h, cut, deep=14, color=panel):
    box(x,y,z-6,w,h,deep,color,cut,bevel=1.6)

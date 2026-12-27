"""Rockets, SupplyTruck and FuelTruck: three bodies on the same lorry with a bonnet."""
import random
from math import cos, pi, radians, sin, tau

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import door, hatch, ladder, line, number, raised, seam, star, wheel
from red_trucks import bonnet_truck, crushed


def sunk(seed, back=-3.34, sill=1.95, sag=.18, at=-5.4):
    """How a burnt lorry bends: roof of the cab down, tyres gone, frame sagging."""
    dent = crumple(.09, 1.3, seed)
    return lambda p: crushed(p+dent(p)*min(1, p.z), back, sill, .30)-Vector((0, 0, min(p.z*.5, .27)+sag*min(1,
            p.z)*max(0, 1-abs(p.y-at)/2.4)))


def markings(v, digits):
    number(v, digits, (0, .0, .90), -X, Z, (.40, .18), .05)
    for s in SIDES:
        v.draw(star(260), (s*1.05, -2.60, 1.52), Y*s, Z, (.26, .26), .08)


# -- rocket launcher --------------------------------------------------------------------------------

def rocket_block(v, wreck, dice):
    """Forty tubes in four rows, their cage and cradle. The pivot is at 0, the tubes point along y."""
    pitch, rise = .150, .158
    v.box('green', (0, .52, .52), (1.64, 2.04, .70), .02, 1)
    for s in SIDES:
        v.relief(''.join(raised(120+i*300, 20, 60, 660, 10, '#d8d8d8') for i in range(7))+line((0, 210), (2040, 210),
                wide=14)+line((0, 470), (2040, 470), wide=14), (s*.82, .52, .52), Y*s, Z, (2.04, .70), .018, .04)
    v.relief(''.join(raised(40, 120+i*300, 1560, 60, 10, '#d8d8d8') for i in range(7)), (0, .52, .87), X, Y,
            (1.64, 2.04), .018, .04)
    for y in (-.48, .55, 1.50):
        v.box('deep', (0, y, .52), (1.70, .07, .76), density=.7, twin='clamp frame')
    for i in range(10):
        for j in range(4):
            if wreck and dice.random() < .40:
                continue
            x, z = (i-4.5)*pitch, .28+j*rise
            with v.placed(Matrix.Translation((x, 0, z))):
                with v.twinned('rocket mouth'):
                    v.lathe('green', [(.066, 1.52)]+[(.066, 2.20)]*wreck+[(.066, 2.44), (.056, 2.44), (.056, 2.20),
                            (0, 2.20)], axis=Y, n=8, density=.8)
                if not wreck:
                    with v.twinned('rocket tail'):
                        v.lathe('green', [(0, -.44), (.056, -.44), (.056, -.60), (.066, -.60), (.066, -.50)], axis=Y,
                                n=8, density=.8)
    v.box('green', (0, .45, .10), (1.20, 1.90, .14), .01, 1, density=.8) # Cradle.


def rockets(v, wreck=False):
    v.model('RocketsWreck' if wreck else 'Rockets', 0, wreck, sunk(101) if wreck else None)
    v.centre(v.now['name'], -7.30, 0)
    bonnet_truck(v, -7.25)
    dice = random.Random(5)
    v.box('green', (0, -5.45, 1.32), (1.9, 3.5, .12), .01, 1, density=.8)
    for s in v.pair('rocket guards'):
        v.sheet('green', [(-4.02, 1.02), (-4.12, 1.32), (-4.40, 1.46), (-6.70, 1.46), (-7.04, 1.32), (-7.24, .90)],
                .025, .70, 1.25, density=.9)
        v.box('green', (.98, -3.82, 1.28), (.52, .40, .50), .02, 1)
        v.relief(line((20, 20), (380, 480), wide=24, tone='#d0d0d0')+line((380, 20), (20, 480), wide=24,
                tone='#d0d0d0'), (1.24, -3.82, 1.28), Y, Z, (.40, .50), .012, .03)
    v.lathe('green', [(.62, 1.38), (.62, 1.50), (.52, 1.54), (.52, 1.70), (0, 1.70)], (0, -5.95, 0), Z, 18, density=.8)
    foot = Vector((0, -6.35, 1.98))
    if wreck:
        with v.placed(Matrix.Translation(foot+Vector((.16, -.10, -.18)))@Matrix.Rotation(radians(13), 4, 'Y')
                @Matrix.Rotation(radians(7), 4, 'X')@Matrix.Rotation(radians(6), 4, 'Z')):
            rocket_block(v, True, dice)
            v.gash((-.2, .4, .88), Z, .50, 3)
            v.gash((.82, .9, .5), X, .30, 8)
        with v.straight(): # Tubes thrown out.
            for x, y, a, b in ((1.9, -4.6, .5, 0), (2.3, -5.4, -.7, .4), (-1.8, -5.2, 1.9, .9), (-2.3, -3.6, .25, .2),
                    (1.7, -7.6, 1.2, .7), (-1.5, -8.0, -.4, .3)):
                with v.placed(Matrix.Translation((x, y, .075))@Matrix.Rotation(a, 4, 'Z')@Matrix.Rotation(b, 4,
                        'Y')), v.twinned('loose tube'):
                    v.lathe('green', [(0, -1.2), (.066, -1.2), (.066, 1.45), (.054, 1.45), (.054, 1.2), (0, 1.2)],
                            axis=Y, n=10, density=.7)
        v.spot('ash', (0, -5.8, 2.2), 1.5, .9)
        v.spot('soot', (0, -1.0, 1.6), 1.3, .9)
        v.spot('ash', (0, -2.6, 2.3), .9, .6)
        return
    wheel(v, 'ural', 1, 0, place=Matrix.Translation((.42, -3.62, 1.98))@Matrix.Rotation(-pi/2, 4, 'Z'))
    v.box('green', (-.72, -3.66, 1.60), (.62, .50, .64), .02, 1) # Locker beside the spare wheel.
    for s in v.pair('cradle arms'):
        v.prism('green', [(-6.72, 1.62), (-5.55, 1.62), (-5.45, 1.78), (-6.10, 2.10), (-6.62, 2.10)], .60, .68, 'x',
                density=.8)
        v.tube('steel', [(.40, -5.62, 1.70), (.40, -5.30, 2.30)], .045, 6, density=.7)
    v.box('green', (-.98, -5.35, 1.70), (.34, .62, .42), .02, 1) # Laying gear and seat on the left.
    v.lathe('steel', [(.13, -.012), (.15, -.012), (.15, .012), (.13, .012), (.13, -.012)], (-1.17, -5.32, 1.80), X, 10, density=.6)
    with v.placed(turned(foot, radians(25))):
        rocket_block(v, False, dice)
        v.spot('soot', (0, 2.4, .5), 1.0, .55)
    v.spot('soot', (0, -6.9, 1.6), 1.1, .7)
    markings(v, '385')


# -- lorry with a canvas cover ----------------------------------------------------------------------

def hoop(k=1., drop=0.):
    """Outline of the cover across the lorry."""
    half = [(1.23, 1.84), (1.225, 2.30), (1.17, 2.66), (1.0, 2.88), (.62, 3.0), (.22, 3.04)]
    return [(x*(1-(1-k)*min(1, max(0, z-1.9)*2)), z-drop*max(0, z-1.9))
            for x, z in half]+[(-x*(1-(1-k)*min(1, max(0, z-1.9)*2)), z-drop*max(0, z-1.9)) for x, z in half[::-1]]


def supply_truck(v, wreck=False):
    v.model('SupplyTruckWreck' if wreck else 'SupplyTruck', 0 if wreck else 1, wreck, sunk(113) if wreck else None)
    v.centre(v.now['name'], -7.42, 0)
    bonnet_truck(v, -7.34)
    y0, y1 = -3.42, -7.32
    middle, long = (y0+y1)/2, y0-y1
    v.box('deep' if not wreck else 'soot', (0, middle, 1.36), (2.40, long, .10), density=.8)
    for y in (-3.8, -4.7, -5.6, -6.5, -7.1):
        v.box('under', (0, y, 1.25), (2.3, .10, .12), density=.5, twin='bed beam')
    planks = ''.join(line((0, 170*i), (3900, 170*i), wide=14) for i in range(1, 4))+''.join(raised(60+i*620, 0, 70, 640,
            5, '#d8d8d8') for i in range(7))
    for s in SIDES:
        if wreck and s > 0: # This side fell down.
            v.box('green', (1.62, middle+.3, .32), (.05, 2.6, .60), density=.9, place=None)
            continue
        v.box('green', (s*1.215, middle, 1.71), (.05, long, .64), .01, 1)
        v.relief(planks, (s*1.24, middle, 1.71), Y*s, Z, (3.9, .64), .012, .03)
    for y, way in ((y0, Y), (y1, -Y)):
        if wreck and y == y1:
            v.box('green', (.1, y1-.42, .52), (2.3, .05, .60), density=.9)
            continue
        v.box('green', (0, y, 1.71), (2.38, .05, .64), .01, 1)
    v.relief(''.join(line((0, 170*i), (2400, 170*i), wide=14) for i in range(1, 4))+''.join(raised(120+i*700, 0, 70,
            640, 5, '#d8d8d8') for i in range(4)), (0, y1-.025, 1.71), X, Z, (2.4, .64), .012, .03)
    stays = [y0+.06-i*(long-.12)/4 for i in range(5)]
    if wreck: # Bare hoops, and what the fire left of the load.
        stays[0] = y0-.12
        for i, y in enumerate(stays):
            if i == 3:
                continue
            v.tube('steel', [(x, y+.12*i*(z-1.8)*.5, z) for x, z in [(1.23, 1.42)]+hoop()+[(-1.23, 1.42)]], .022, 5,
                    density=.7)
        v.tube('steel', [(1.17, stays[0], 2.66), (1.17, stays[2]+.2, 2.5)], .018, 4, density=.6)
        v.tube('steel', [(0, stays[0], 3.04), (0, stays[2], 3.1)], .018, 4, density=.6)
        dice = random.Random(9)
        for i in range(7):
            size = [dice.uniform(.4, .8), dice.uniform(.5, .9), dice.uniform(.18, .55)]
            v.box('wood', (dice.uniform(-.75, .75), -3.9-i*.46, 1.41+size[2]/2), size, density=.6, place=None)
        v.spot('ash', (0, -5.2, 1.5), 1.9, .95)
        v.spot('soot', (0, -1.0, 1.6), 1.3, .9)
        v.spot('ash', (0, -2.6, 2.3), .9, .6)
        return
    rings = []
    for i, y in enumerate(stays):
        rings.append([(x, y, z) for x, z in hoop()])
        if i < 4:
            rings.append([(x, (y+stays[i+1])/2, z) for x, z in hoop(.965, .035)])
    v.loft('canvas', rings, density=1.)
    straps = ''.join(line((120+i*470, 0), (120+i*470, 420), wide=20, tone='#c8c8c8') for i in range(9))
    for s in SIDES:
        v.relief(straps+line((0, 420), (3900, 420), wide=30, tone='#c0c0c0')+seam(700, 460, 420, 300, 40)+seam(2700,
                460, 420, 300, 40), (s*1.22, middle, 2.10), Y*s, Z, (3.9, .84), .008, .16)
    v.relief(line((1200, 0), (1200, 1150), wide=26)+line((1230, 0), (1230, 1150), wide=16, tone='#d0d0d0')
            +line((60, 1130), (2340, 1130), wide=24, tone='#c0c0c0'), (0, y1+.06, 2.42), X, Z, (2.4, 1.2), .010, .06)
    for s in v.pair('ties'): # Ropes of the canvas on their hooks, hinges and latches of the boards.
        for i in range(9):
            y = y0-.22-i*.43
            v.tube('canvas', [(1.243, y+.10, 2.14), (1.262, y, 1.90)], .011, 4, density=.6)
            v.tube('canvas', [(1.243, y-.10, 2.14), (1.262, y, 1.90)], .011, 4, density=.6)
            v.box('steel', (1.255, y, 1.885), (.035, .05, .03), density=.6)
        for y in (y0-.35, middle, y1+.35):
            v.box('steel', (1.247, y, 1.43), (.03, .09, .16), density=.6)
        v.box('steel', (1.225, y1-.035, 1.90), (.07, .05, .12), density=.6)
        v.tube('steel', [(1.10, y1-.05, 1.98), (1.10, y1-.075, 1.62), (1.10, y1-.05, 1.44)], .012, 4, density=.6)
        v.tube('under', [(.52, y1-.02, 1.33), (.52, y1-.10, .98), (.92, y1-.10, .98), (.92, y1-.02, 1.33)], .02, 5,
                density=.6)
    v.box('green', (-.9, -3.36, 1.10), (.5, .10, .30), density=.7)
    markings(v, '509')


# -- fuel truck -------------------------------------------------------------------------------------

def oval(y, k, n=20, a=1.13, b=.66, z=2.02):
    return [(a*k*cos(tau*i/n), y, z+b*k*sin(tau*i/n)) for i in range(n)]


def fuel_truck(v, wreck=False):
    v.model('FuelTruckWreck' if wreck else 'FuelTruck', 0, wreck, sunk(127, sag=.24) if wreck else None)
    v.centre(v.now['name'], -7.42, 0)
    bonnet_truck(v, -7.34)
    y0, y1 = -3.52, -7.0
    for y in (-4.1, -5.25, -6.4): # Saddles.
        v.hull('deep', [(s*x, y+q, z) for s in SIDES for q in (-.06, .06) for x, z in ((.50, 1.16), (.98, 1.62),
                (.60, 1.66))], density=.6, twin='saddle')
    for s in v.pair('fuel lockers'):
        v.box('green', (.99, -5.52, 1.12), (.46, .34, .40), .02, 1)
        v.sheet('green', [(-4.06, 1.18), (-4.20, 1.36), (-6.86, 1.36), (-6.98, 1.16)], .02, .74, 1.24, density=.8)
        # Cases of the hoses.
        v.lathe('deep', [(0, -1.45), (.085, -1.45), (.095, -1.40), (.095, 1.40), (.085, 1.45), (0, 1.45)],
                (1.14, -5.25, 1.52), Y, 10, density=.8)
    if wreck: # The tank burst along its top; its rear end was blown out.
        arc = [(1.13*cos(radians(a)), 2.02+.66*sin(radians(a))) for a in range(148, 398, 25)]
        v.sheet('green', arc, .03, y1, y0, axis='y', density=.9)
        torn = [(1.13*cos(radians(a)), 2.02+.70*sin(radians(a))) for a in (22, 40, 62)]
        v.sheet('green', torn, .03, y0-1.5, y0, axis='y', density=.9)
        v.hull('green', oval(y0+.03, .98, 14)+oval(y0-.03, .98, 14), density=.8)
        with v.placed(Matrix.Translation((.5, -8.55, .22))@Matrix.Rotation(radians(78), 4, 'X')
                @Matrix.Rotation(radians(20), 4, 'Y')@Matrix.Translation((0, 0, -2.02))):
            v.hull('green', oval(.0, 1., 14)+oval(-.14, .8, 14)+oval(-.18, .4, 14), density=.8)
        v.box('green', (-1.9, -5.4, .10), (.9, 2.2, .04), density=.9, place=None) # A sheet of the roof.
        v.spot('ash', (0, -5.2, 1.5), 1.8, .9)
        v.spot('soot', (0, -1.0, 1.6), 1.3, .9)
        v.spot('ash', (0, -2.6, 2.3), .9, .6)
        return
    rings = [oval(y, k) for y, k in ((y0+.15, .45), (y0+.11, .80), (y0+.04, .95), (y0-.04, 1.), (y1+.04, 1.),
            (y1-.04, .95), (y1-.11, .80), (y1-.15, .45))]
    v.loft('green', rings)
    for y in (y0-.45, -5.25, y1+.45):
        v.loft('green', [oval(y-.045, 1.012), oval(y+.045, 1.012)], density=.7, twin='tank strap')
    v.relief(hatch(1130, 660, 330)+bolts_round(1130, 660, 480), (0, y1-.15, 2.02), X, Z, (2.26, 1.32), .016, .16)
    # Walkway with rails, manholes.
    v.box('deep', (0, -5.25, 2.71), (.62, 3.0, .035), density=.7)
    for y in (-4.4, -6.0):
        v.lathe('green', [(.25, 2.70), (.25, 2.84), (.28, 2.85), (.28, 2.89), (.10, 2.93), (0, 2.93)], (0, y, 0), Z, 14,
                density=.8)
    v.tube('green', [(.34, -3.85, 2.70), (.34, -3.85, 3.02), (.34, -6.7, 3.02), (.34, -6.7, 2.70)], .018, 4, density=.6)
    v.box('green', (0, -7.24, 1.42), (1.8, .30, .50), .02, 1) # Valves in their box.
    v.relief(door(40, 40, 840, 420)+door(920, 40, 840, 420, -1), (0, -7.39, 1.42), X, Z, (1.8, .50), .014, .03)
    ladder(v, .62, -7.18, 1.68, 2.78, .36, -Y, 4)
    for s in SIDES:
        v.draw("<text x='580' y='140' font-size='150' fill='#c9c8bc' text-anchor='middle' font-family='Liberation Sans Narrow' font-weight='700' letter-spacing='9'>ОГНЕОПАСНО</text>",
               (s*1.10, -5.9, 2.10), Y*s, Z, (1.16, .18), .12)
    markings(v, '742')
    v.spot('grease', (0, -7.3, 1.3), .7, .6)
    v.spot('grease', (.2, -4.5, 2.7), .5, .5)


def bolts_round(x, y, r, n=16):
    return ''.join(f"<circle cx='{x+r*cos(tau*i/n):.0f}' cy='{y+r*.62*sin(tau*i/n):.0f}' r='15' fill='#d8d8d8'/>"
            for i in range(n))


VEHICLES = (('Rockets', rockets), ('SupplyTruck', supply_truck), ('FuelTruck', fuel_truck))

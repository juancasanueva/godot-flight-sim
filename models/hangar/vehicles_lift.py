"""Self-propelled electric scissor lift, two stages. An own design in the usual build: battery
trays between the wheels, links of box section with bushed pins, folding rails, a slide-out deck."""
from math import cos, pi, sin, tau

from mathutils import Matrix, Vector
from vehicles_shapes import X, Y, Z, arc, fillet, slab, turned
from vehicles_tractor import links

WHEEL = (.669, .798, .198)
HALF = .86 # From the middle pin of a link to its ends.
BASE_TRACK, BASKET_TRACK = .514, .086
SIDES = (-1, 1)


def build(v):
    v.node('Lift')
    base(v)
    v.node('DriveFrontLeft', (-WHEEL[0], WHEEL[1], WHEEL[2]), 'Lift', Matrix.Rotation(pi, 4, 'Z'))
    wheel(v)
    # Links of the lift at rest half way up; the game turns and raises them.
    for i, stage in enumerate(('Lower', 'Upper')):
        for s, name in ((-1, 'Inner'), (1, 'Outer')):
            v.node(stage+name, (0, 0, .7815+i*.535), 'Lift', Matrix.Rotation(s*.316, 4, 'X'))
            frame(v, i, s < 0)
    v.node('Barrel', (0, 0, .8), 'Lift')
    barrel(v)
    v.node('Piston', (0, 0, 1.1), 'Lift')
    piston(v)
    v.node('Basket', (0, 0, 1.67), 'Lift')
    basket(v)


# Quarter turns: the bolts differ and the bounds of a wheel still end at the floor.
INSTANCES = [('DriveFrontRight', 'DriveFrontLeft', (WHEEL[0], WHEEL[1], WHEEL[2]), Matrix()),
             ('DriveRearLeft', 'DriveFrontLeft', (-WHEEL[0], -WHEEL[1], WHEEL[2]), Matrix.Rotation(pi, 4, 'Z')@Matrix.Rotation(pi/2, 4, 'X')),
             ('DriveRearRight', 'DriveFrontLeft', (WHEEL[0], -WHEEL[1], WHEEL[2]), Matrix.Rotation(pi, 4, 'X'))]


def wheel(v):
    """Solid grey tyre that leaves no marks, moulded on a steel hub."""
    R = WHEEL[2]
    line = [(.118, .052), (.124, .060), (.150, .064), (.176, .063), (.190, .057), (.1965, .046), (R, .034), (R, 0)]
    line += [(r, -h) for r, h in reversed(line[:-1])]
    v.lathe('grey rubber', line, n=28, density=1.)
    v.lathe('yellow', [(.120, .050), (.112, .052), (.106, .040), (.096, .020), (.070, .016), (.052, .020), (.048, .034), (.0, .034)], n=20, density=1.1)
    v.lathe('grime', [(0, -.05), (.118, -.05)], n=16, density=.3)
    v.lathe('steel', [(.028, .034), (.028, .050), (.018, .054), (.0, .054)], n=12)
    v.box('steel', (.057, 0, 0), (.006, .052, .008), .002, 1, density=.8)
    for k in range(5):
        a = tau*k/5
        v.bolt((.017, .072*cos(a), .072*sin(a)), X, .0095)
    v.print('lifttyre', (.06, 0, 0), Y, Z, (.36, .36), .03, only='grey rubber', relief=.0010)


def base(v):
    # Welded chassis: a deep channel, the wheel boxes at its ends, trays between the wheels.
    v.box('yellow', (0, 0, .255), (1.13, 2.02, .24), .016, 2, density=.8)
    v.box('black', (0, 0, .384), (.98, 1.90, .022), .004, 1, density=.8)
    for s in SIDES:
        # Track for the sliding blocks: a channel open to the inside, bolted on spacers.
        channel = [(.612, .466), (.692, .466), (.692, .562), (.612, .562)]
        v.sheet('black', [(s*a, b) for a, b in channel], .008, -.96, .96, 'y', density=.9)
        for y in (-.90, -.45, 0, .45, .90):
            v.box('black', (s*.585, y, .447), (.20, .07, .032), .004, 1, density=.6, twin='track foot')
            v.box('black', (s*.505, y, .415), (.03, .07, .07), .004, 1, density=.6, twin='track foot web')
            v.bolt((s*.696, y, .514), X*s, .0085)
        for y in (-.955, .955):
            v.box('black', (s*.652, y, .514), (.085, .010, .104), .002, 1, density=.8, twin='track stop')
        v.spot('grease', (s*.64, .78, .48), .22, .9)
        v.spot('grease', (s*.64, -.78, .48), .22, .9)
        tray(v, s)
        # Pothole guard: a plate that swings down below the tray.
        v.box('hazard', (s*.700, 0, .072), (.012, 1.10, .072), .003, 1)
        for y in (-.46, .46):
            v.box('black', (s*.685, y, .112), (.018, .035, .09), .003, 1, density=.6, twin='guard link')
        # Mudguard over each wheel, axle boss and tie-down eye.
        for y in (-WHEEL[1], WHEEL[1]):
            v.prism('yellow', arcs(y), *sorted((s*.560, s*.585)), r=.004, n=1, density=.8)
            v.lathe('grime', [(0, .035), (.045, .035), (.055, 0)], (s*.585, y, WHEEL[2]), X*s, 16, .5, 'boss')
            v.box('grime', (s*.60, y, WHEEL[2]), (.04, .10, .10), .01, 1, density=.4)
    # Ends: hazard strip, tie-down eyes, tow lugs; the rear has steps, charger plug and valve.
    for e in SIDES:
        v.box('yellow', (0, e*1.018, .27), (1.16, .024, .25), .006, 1)
        v.box('hazard', (0, e*1.033, .205), (1.10, .006, .10), .002, 1)
        for x in (-.44, .44):
            v.tube('steel', [(x-.028, e*1.030, .315), (x-.028, e*1.062, .30), (x+.028, e*1.062, .30), (x+.028, e*1.030, .315)], .008, 8, .02, density=.8, twin=f'eye {e}')
            v.box('black', (x, e*1.032, .318), (.10, .008, .04), .002, 1, density=.8, twin=f'eye plate {e}')
        for x in (-.52, .52):
            for z in (.29, .36):
                v.bolt((x, e*1.030, z), Y*e, .008)
    # Forklift pockets, dark openings with a frame.
    for x in (-.22, .22):
        v.box('dark', (x, -1.0335, .215), (.17, .004, .062), density=.6)
        v.frame('black', slab(x-.095, x+.095, .176, .254), slab(x-.080, x+.080, .188, .242), -1.042, -1.028, 'y')
    # Machinery in the chassis, seen through the links: pump, motor, valves, control box and hoses.
    v.lathe('black', [(0, 0), (.062, 0), (.066, .01), (.066, .20), (.055, .215), (.03, .22), (0, .22)], (-.24, .19, .47), Y, 16)
    v.box('cast', (-.24, .13, .455), (.10, .12, .10), .010, 2)
    v.lathe('white', [(0, 0), (.075, .0), (.080, .01), (.080, .29), (.075, .30), (0, .30)], (.22, .08, .478), Y, 18, .8)
    v.lathe('dark', [(.022, 0), (.024, .016), (.010, .022), (0, .022)], (.22, .28, .556), Z, 12)
    v.box('aluminium', (-.02, .09, .445), (.12, .08, .09), .004, 1)
    for i in range(3):
        v.lathe('dark', [(.016, 0), (.016, .045), (.006, .048), (.006, .055), (0, .055)], (-.06+i*.04, .09, .49), Z, 10, .8, 'coil')
    v.box('grey', (.18, -.42, .460), (.34, .28, .13), .012, 2)
    v.box('grey', (.18, -.42, .528), (.35, .29, .012), .004, 1)
    for i in range(7):
        v.box('aluminium', (.18, -.52+i*.032, .540), (.28, .006, .022), density=.6, twin='fin')
    for i in range(4):
        x = -.16+.02*i
        v.tube('hose', [(x+.10, .10+.012*i, .45), (x-.02, .06, .44+.012*i), (x-.08, -.16, .43+.008*i), (x-.14, -.44+.05*i, .42+.012*i)], .0095, 6, .09, density=.7)
    v.tube('cable red', [(.05, -.40, .44), (-.10, -.30, .425), (-.21, .0, .42), (-.24, .17, .52)], .007, 6, .08, density=.7)
    v.tube('dark', [(.05, -.44, .44), (-.13, -.33, .425), (-.25, .0, .42), (-.255, .17, .53)], .007, 6, .08, density=.7)
    v.box('zinc', (0, .15, .41), (.20, .24, .03), .003, 1, density=.6)
    # Foot of the cylinder on the fixed cross member.
    v.spot('grease', (-.02, .36, .44), .16, .8)
    # Ladder on the rear end, charger plug, level and emergency pull.
    for z in (.42,):
        v.tube('yellow', [(-.17, -1.02, .36), (-.17, -1.055, z), (.17, -1.055, z), (.17, -1.02, .36)], .011, 8, .03)
    v.box('dark', (.33, -1.036, .335), (.075, .014, .060), .008, 2)
    v.box('red', (-.36, -1.036, .335), (.030, .020, .030), .006, 2)
    v.plate('ground', (.0, -1.0302, .325), X, Z, (.12, .055))
    v.plate('lift_plate', (0, 1.0302, .325), -X, Z, (.12, .055))
    for s in SIDES:
        v.print('stencil_lift', (s*.746, -.20, .385), Y*s, Z, (.30, .075), .02, only='yellow')


def arcs(y):
    return arc((y, WHEEL[2]), .232, .5, 0, 14)+[(y+.20, .18), (y-.20, .18)]


def tray(v, s):
    """Swing-out tray with a pressed door."""
    v.box('yellow', (s*.655, 0, .285), (.165, 1.06, .335), .012, 2)
    door = s*.739
    v.box('yellow', (door, .0, .290), (.010, 1.00, .270), .004, 2)
    v.box('dark', (s*.735, 0, .290), (.008, 1.012, .282), density=.5)
    for i in range(7):
        y = .22+i*.034
        v.box('dark', (s*.7442, y, .275), (.002, .014, .13), density=.5, twin='tray slot')
        v.prism('yellow', [(0, 0), (.007, .006), (.007, .016), (0, .020)], .205, .345, 'z', density=.7, twin='tray louvre',
                place=Matrix.Translation((s*.744, y+.006, 0))@Matrix.Scale(s, 4, X))
    for y in (-.44, .44):
        v.box('black', (s*.747, y, .385), (.010, .060, .035), .003, 1, density=.9, twin='tray latch')
        v.box('zinc', (s*.754, y, .380), (.008, .020, .048), .003, 1, density=.9, twin='tray lever')
    for z in (.20, .37):
        v.tube('zinc', [(s*.742, -.505, z-.03), (s*.742, -.505, z+.03)], .008, 8, density=.7, twin='tray hinge')
    v.plate('dc24', (s*.7445, -.33, .235), Y*s, Z, (.13, .055), .001)
    v.plate('crush', (s*.7445, -.12, .235), Y*s, Z, (.10, .055), .001)
    v.spot('wear', (s*.745, .0, .14), .4, .8)


def frame(v, stage, inner):
    """One link frame: two box sections with bushes and the bars that join them."""
    x = .492 if inner else .560
    wide, high = .050, .104
    for s in SIDES:
        v.box('yellow', (s*x, 0, 0), (wide, 2*HALF+.03, high), .009, 2)
        # Round ends and collars welded on the sides, with the pin through them.
        for y in (-HALF, 0, HALF):
            v.lathe('yellow', [(.058, 0), (.058, wide+.008), (.050, wide+.012), (.030, wide+.012)], (s*(x-wide/2-.004), y, 0), X*s, 18, .9)
            v.tube('yellow', [Vector((s*(x+wide/2+.0008), y+.0585*cos(tau*k/16), .0585*sin(tau*k/16))) for k in range(17)], .0032, 3, caps=False, density=.6, twin=f'weld {inner}')
            pin = .0245
            if not inner:
                v.lathe('steel', [(pin, 0), (pin, .012), (.020, .016), (0, .016)], (s*(x+wide/2+.007), y, 0), X*s, 14, 1.)
                v.lathe('zinc', [(.0335, 0), (.0335, .004), (pin, .004)], (s*(x+wide/2+.007), y, 0), X*s, 14, .8, 'collar')
                v.lathe('brass', [(.0045, 0), (.0045, .006), (.003, .011), (0, .012)], (s*(x+wide/2+.023), y, 0), X*s, 6, .5, 'nipple')
            else:
                v.lathe('steel', [(pin, 0), (pin, .078)], (s*(x+wide/2-.004), y, 0), X*s, 12, .6)
                v.lathe('dark', [(.034, 0), (.034, .012), (pin, .012)], (s*(x+wide/2+.002), y, 0), X*s, 14, .6, 'thrust washer')
            v.spot('grease', (s*(x+wide/2), y, 0), .105, 1.)
        # Gussets between the bars and the link.
        if inner:
            for y in (-.62, .62):
                v.prism('yellow', [(s*(x-.02), -.008+y), (s*(x-.02), .10*-(1 if y > 0 else -1)+y), (s*(x-.12), y)], -.006, .006, 'z', density=.7)
    if inner:
        for y in (-.62, .62):
            v.tube('yellow', [(-x+.02, y, 0), (x-.02, y, 0)], .030, 14)
            for s in SIDES:
                v.tube('yellow', [Vector((s*(x-wide/2-.0025), y+.031*cos(tau*k/12), .031*sin(tau*k/12))) for k in range(13)], .0035, 3, caps=False, density=.6, twin='bar weld')
        # Clevis for the cylinder.
        y = .62 if stage == 0 else -.62
        for s in SIDES:
            v.prism('yellow', fillet([(y-.055, -.02), (y+.055, -.02), (y+.035, .085), (y-.035, .085)] if stage == 0 else
                                     [(y+.055, .02), (y-.055, .02), (y-.035, -.085), (y+.035, -.085)], [0, 0, .02, .02], 3), s*.055-.006, s*.055+.006, density=.8)
        v.tube('steel', [(-.075, y, .060 if stage == 0 else -.060), (.075, y, .060 if stage == 0 else -.060)], .016, 14)
        v.spot('grease', (0, y, 0), .12, .9)
        # Hoses and the lead to the basket run along the link, held by clips.
        for i, m in enumerate(('hose', 'hose', 'dark')):
            line = [(-.40-.022*i, t*.8, .062+.006*(1 if k % 2 else 0)) for k, t in enumerate((-1, -.6, -.2, .2, .6, 1))]
            v.tube(m, [(-.40-.022*i, -.8, .03)]+line+[(-.40-.022*i, .8, .03)], .008, 6, .04, steps=2, density=.6)
        for y in (-.55, 0, .55):
            v.box('zinc', (-.43, y, .058), (.10, .022, .028), .003, 1, density=.6)
    else:
        for y in (-.74, .74):
            v.tube('yellow', [(-x+.02, y, 0), (x-.02, y, 0)], .024, 12, density=.8)
        for s in SIDES:
            v.print('crush_text', (s*(x+wide/2), .42, 0), Y*s, Z, (.42, .05), .01, only='yellow')
    # Sliding blocks on longer pins at the end that runs in a track.
    end = HALF*(1 if inner else -1)*(1 if stage == 0 else -1)
    for s in SIDES:
        v.tube('steel', [(s*x, end, 0), (s*.655, end, 0)], .0235, 16, density=.8)
        v.box('nylon', (s*.652, end, 0), (.046, .085, .080), .006, 1, density=.8)


def barrel(v):
    """Cylinder; it points along +y from its foot."""
    v.lathe('black', [(0, .02), (.050, .02), (.054, .026), (.054, 1.09), (.060, 1.095), (.060, 1.135), (.044, 1.142), (.024, 1.142)], (0, 0, 0), Y, 22)
    v.tube('black', [(-.045, 0, 0), (.045, 0, 0)], .034, 16)
    v.box('cast', (0, .10, .062), (.05, .07, .035), .006, 1)
    v.tube('zinc', [(0, .12, .075), (0, .20, .070), (0, 1.02, .070), (0, 1.09, .055)], .006, 8, .03, density=.7)
    v.tube('hose', [(0, .085, .078), (0, .06, .115), (-.06, .0, .12), (-.16, -.02, .07), (-.30, -.01, .03)], .009, 8, .05, density=.7)
    v.spot('grease', (0, 1.14, 0), .12, 1.)


def piston(v):
    """Rod; it points along +y from its eye down into the barrel."""
    v.tube('chrome', [(0, .02, 0), (0, .95, 0)], .024, 16)
    v.tube('steel', [(-.045, 0, 0), (.045, 0, 0)], .034, 16)
    v.lathe('steel', [(.036, 0), (.036, .03), (.024, .034)], (0, .02, 0), Y, 18)


def basket(v):
    # Folded side channels, cross members and the tracks for the upper links.
    for s in SIDES:
        v.sheet('yellow', [(s*.725, -.035), (s*.765, -.035), (s*.765, .088), (s*.725, .088)], .006, -1.08, 1.08, 'y')
        channel = [(.612, -.038), (.692, -.038), (.692, -.134), (.612, -.134)]
        v.sheet('black', [(s*a, b) for a, b in channel], .008, -.96, .96, 'y', density=.9)
        v.spot('grease', (s*.64, .78, -.1), .22, .8)
        v.spot('grease', (s*.64, -.78, -.1), .22, .8)
        # Toe boards.
        v.sheet('yellow', [(s*.757, .09), (s*.757, .255), (s*.745, .262)], .003, -1.075, 1.075, 'y')
        for y in (-.96, .96):
            v.box('black', (s*.652, y, -.086), (.085, .010, .104), .002, 1, density=.8, twin='basket stop')
    for e in SIDES:
        v.sheet('yellow', [(e*1.045, -.035), (e*1.080, -.035), (e*1.080, .088), (e*1.045, .088)], .006, -.765, .765, 'x')
        v.box('hazard', (0, e*1.0845, .027), (1.50, .004, .095), .001, 1)
        if e > 0:
            v.sheet('yellow', [(e*1.074, .09), (e*1.074, .255), (e*1.062, .262)], .003, -.755, .755, 'x')
    for y in (-.90, -.60, -.30, 0, .30, .60, .90):
        v.box('yellow', (0, y, .030), (1.50, .045, .075), .006, 1, density=.55)
    v.box('tread', (0, -.05, .0925), (1.505, 2.02, .006), .001, 1, density=1.1)
    # The slide-out part: a second plate, its rail and rollers.
    v.box('tread', (0, .58, .100), (1.40, .94, .007), .002, 1, density=1.1)
    v.box('zinc', (0, .105, .101), (1.40, .012, .009), .002, 1, density=.8)
    rails(v)
    controls(v)
    for s in SIDES:
        v.plate('sign', (s*.7285+s*.0, -.20, .90), Y*s, Z, (.62, .22), .003, density=1.3)
        for dy in (-.27, .27):
            for z in (.665, 1.13):
                v.tube('zinc', [(s*.70, -.20+dy, z+.0), (s*.735, -.20+dy, z)], .004, 6, density=.4, twin='sign tie')
        v.plate('capacity_lift', (s*.7588, .55, .172), Y*s, Z, (.18, .075), .0006)
        v.plate('harness', (s*.7588, -.62, .172), Y*s, Z, (.12, .075), .0006)
    v.plate('crush', (.52, -1.0868, .03), X, Z, (.12, .06), .0005)
    v.spot('wear', (0, -1.0, .1), .6, 1.)
    v.spot('wear', (0, 0, 1.19), 1.2, .25)


def rails(v):
    r, x = .0195, .706
    for s in SIDES:
        # Fixed rear half and the narrower front half that slides with the deck.
        for y0, y1, inset, m in ((-1.02, .06, 0, 'yellow'), (.12, 1.02, .0, 'yellow')):
            a = s*(x-inset)
            v.tube(m, [(a, y0, .10), (a, y0, 1.190), (a, y1, 1.190), (a, y1, .10)], r, 10, .07, 4)
            v.tube(m, [(a, y0, .663), (a, y1, .663)], .0165, 8)
            middle = (y0+y1)/2
            v.tube(m, [(a, middle, .10), (a, middle, 1.185)], .0165, 8)
            for y in (y0, y1, middle):
                # Sockets with a drop pin on a cord: the rails fold after these are pulled.
                v.box('black', (a, y, .165), (.054, .054, .15), .004, 1, density=.8, twin='socket')
                v.tube('zinc', [(a-s*.034, y, .20), (a+s*.036, y, .20)], .006, 8, density=.8, twin='pin')
                v.tube('zinc', [Vector((a+s*.040, y+.014*cos(tau*k/8), .186+.014*sin(tau*k/8))) for k in range(9)], .002, 3, caps=False, density=.4, twin='pin ring')
                v.tube('dark', [(a+s*.037, y, .175), (a+s*.044, y+.02, .13), (a+s*.030, y+.045, .15), (a+s*.027, y+.026, .22)], .0017, 3, .02, steps=2, density=.4, twin='cord')
    # Front end, and the rear with a gate: a chain and a bar that swings.
    v.tube('yellow', [(-.64, 1.02, .10), (-.64, 1.02, 1.190), (.64, 1.02, 1.190), (.64, 1.02, .10)], r, 10, .07, 4)
    v.tube('yellow', [(-.64, 1.02, .663), (.64, 1.02, .663)], .0165, 8)
    v.tube('yellow', [(0, 1.02, .10), (0, 1.02, 1.185)], .0165, 8)
    for a in (-.64, 0, .64):
        v.box('black', (a, 1.02, .165), (.054, .054, .15), .004, 1, density=.8, twin='socket')
    for s in SIDES:
        a = s*.36
        v.tube('yellow', [(s*x, -1.02, 1.190), (a, -1.02, 1.190), (a, -1.02, .10)], r, 10, .07, 4)
        v.tube('yellow', [(s*x, -1.02, .663), (a, -1.02, .663)], .0165, 8)
        v.box('black', (a, -1.02, .165), (.054, .054, .15), .004, 1, density=.8, twin='socket')
        v.sheet('yellow', [(-1.074, .09), (-1.074, .255), (-1.062, .262)], .003, *sorted((s*.34, s*.755)), 'x')
    for z in (.663, 1.15):
        line = [(-.342+.684*t, -1.02, z-.05*(1-(2*t-1)**2)) for t in [i/10 for i in range(11)]]
        links(v, line, None, .0026, .020)
        for s in SIDES:
            v.box('zinc', (s*.348, -1.02, z), (.03, .012, .03), .003, 1, density=.6)


def controls(v):
    # Box on the right front rail: joystick with a guard, stop button, switches, lead to the deck.
    at = Matrix.Translation((.58, .60, 1.175))@Matrix.Rotation(pi/2, 4, 'Z')
    v.sheet('zinc', [(.635, 1.215), (.720, 1.215), (.732, 1.200), (.732, 1.140)], .004, .50, .53, 'y', density=.7)
    v.sheet('zinc', [(.635, 1.215), (.720, 1.215), (.732, 1.200), (.732, 1.140)], .004, .67, .70, 'y', density=.7)
    v.prism('grey', fillet([(-.105, -.075), (.085, -.075), (.085, .060), (-.035, .085), (-.105, .030)], .014, 3), -.125, .125, r=.008, n=2, place=at, density=1.2)
    top = at@turned((0, .025, .0735), -.205)
    v.box('dark', (0, 0, .002), (.225, .105, .004), .001, 1, place=top, density=1.6)
    v.print('panel', top@Vector((0, 0, .004)), (top.to_3x3()@X), (top.to_3x3()@Y), (.22, .10), .004)
    v.lathe('rubber', [(.030, 0), (.026, .010), (.028, .014), (.020, .024), (.021, .028), (.010, .040)], top@Vector((-.065, 0, .004)), top.to_3x3()@Z, 16)
    v.tube('dark', [top@Vector((-.065, 0, .03)), top@Vector((-.065, .004, .115))], .011, 12, taper=.014)
    v.lathe('dark', [(.014, 0), (.0175, .008), (.0175, .022), (.010, .030), (0, .031)], top@Vector((-.065, .004, .110)), top.to_3x3()@Z, 14)
    v.box('red', top@Vector((-.065, .020, .128)), (.008, .008, .012), .002, 1)
    v.lathe('yellow', [(.024, 0), (.024, .006), (.016, .006)], top@Vector((.072, .012, .004)), top.to_3x3()@Z, 18)
    v.lathe('red', [(.012, 0), (.012, .012), (.021, .016), (.021, .026), (.012, .031), (0, .032)], top@Vector((.072, .012, .006)), top.to_3x3()@Z, 18, 1.3)
    for i in range(3):
        v.box('dark', top@Vector((-.015+i*.024, -.022, .010)), (.016, .020, .012), .003, 1, density=1., twin='panel switch')
    guard = [top@Vector(p) for p in ((-.112, -.05, 0), (-.112, -.05, .075), (-.112, .05, .075), (-.112, .05, 0))]
    v.tube('zinc', guard, .005, 8, .02)
    # Coiled lead.
    lead = [(.60, .66, 1.10)]
    for i in range(88):
        a = tau*i/9.7
        t = i/87
        lead.append((.625+.020*cos(a)+.05*t, .66+.020*sin(a), 1.02-.60*t-.03*sin(pi*t)))
    lead += [(.70, .66, .30), (.72, .64, .12)]
    v.tube('dark', lead, .0045, 4, density=.6)
    # Socket, box with the handbook, lanyard points.
    v.box('grey', (-.665, .56, .42), (.055, .09, .12), .008, 2)
    v.box('dark', (-.634, .56, .43), (.012, .06, .07), .005, 1)
    v.box('plastic', (.650, -.45, .43), (.075, .27, .24), .010, 2)
    v.box('plastic', (.648, -.45, .555), (.083, .28, .020), .006, 1)
    v.plate('handbook', (.6120, -.45, .44), -Y, Z, (.13, .09), .0008)
    for s in SIDES:
        for y in (-.75, .75):
            v.tube('steel', [(s*.70, y-.03, .30), (s*.675, y-.03, .27), (s*.675, y+.03, .27), (s*.70, y+.03, .30)], .006, 6, .02, density=.7, twin='lanyard')
            v.box('black', (s*.725, y, .30), (.055, .10, .05), .003, 1, density=.6, twin='lanyard plate')
    # A rag over the rail and a tool bag make it look used.
    v.box('canvas', (-.42, -.62, .205), (.36, .20, .20), .05, 2, cuts=(5, 2, 3), warp=sag)
    v.tube('canvas', [(-.52, -.62, .30), (-.50, -.62, .37), (-.34, -.62, .37), (-.32, -.62, .30)], .012, 8, .05)


def sag(p):
    p.z -= .018*cos(p.x*17)*max(0, p.z/.1)+.012*sin(p.y*23+p.x*9)*max(0, p.z/.1)
    p.x += .010*sin(p.z*31+p.y*11)
    p.y += .010*sin(p.x*19+p.z*17)
    return p

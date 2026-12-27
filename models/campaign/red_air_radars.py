"""LongRadar, WatchRadar and CommandPost: the eyes and the head of the long-range battery."""
from math import cos, pi, radians, sin, tau

from mathutils import Matrix, Vector
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import (axle, bolted, door, hatch, jack, ladder, lamp, line, number, raised, ribs, ruined_box, seam,
    star, wheel, whip)
from red_trucks import crushed, flat_truck, wide_truck


def container(v, y0, y1, z0, z1, width, plan, r=.05):
    """A box cabin. plan: drawing for each side, in millimetres of its length and height."""
    v.box('green', (0, (y0+y1)/2, (z0+z1)/2), (width, abs(y1-y0), z1-z0), r, 1)
    long, high = abs(y1-y0), z1-z0
    for s in SIDES:
        v.relief(plan(long*1000, high*1000, s), (s*width/2, (y0+y1)/2, (z0+z1)/2), Y*s, Z, (long, high), .014)
    v.relief(''.join(seam(70+i*(long*1000-140)/3, 70, (long*1000-140)/3-50, width*1000-140, 30) for i in range(3))
            +bolted(60, 60, long*1000-120, width*1000-120, 320),
             (0, (y0+y1)/2, z1), Y, -X, (long, width), .012)
    v.relief(door(width*180, 110, width*300, high*1000-200)+raised(width*560, 200, width*300, high*420, 20, '#666666')
             + ''.join(raised(width*580, 230+i*80, width*260, 42, 8, '#121212')
                     for i in range(int(high*420/80)))+bolted(50, 50, width*1000-100, high*1000-100, 260),
             (0, min(y0, y1), (z0+z1)/2), X, Z, (width, high), .014)


# -- engagement radar -------------------------------------------------------------------------------

def long_dish(v, wreck):
    """Turntable and the flat array, leaning back; the pivot stands at y = -5.95."""
    y = -5.95
    if not wreck:
        v.lathe('green', [(.95, 1.62), (.95, 1.74), (.72, 1.80), (.62, 2.30), (.62, 2.62), (0, 2.62)], (0, y, 0), Z, 20)
        v.box('green', (0, y, 2.72), (1.7, .95, .34), .05, 1)
    tilt = radians(27) if not wreck else radians(74)
    base = turned((0, y+.10, 2.98) if not wreck else (.35, y-.55, 2.35), tilt)
    if wreck:
        base = base@Matrix.Rotation(radians(16), 4, 'Y')
    with v.placed(base): # The face looks ahead, its foot is at 0.
        w, h = 1.36, 3.95
        plate = [(-w, 0), (w, 0), (w, h-.42), (w-.30, h), (-w+.30, h), (-w, h-.42)]
        v.prism('green', plate, -.36, .0, 'y', r=.03, n=1)
        v.prism('array', [(-w+.09, .30), (w-.09, .30), (w-.09, h-.46), (w-.36, h-.09), (-w+.36, h-.09),
                (-w+.09, h-.46)], .0, .05, 'y')
        v.relief(ribs(2700, 3900, 6, 90, False)+line((200, 200), (2500, 3700), wide=60, tone='#c0c0c0')
                +line((2500, 200), (200, 3700), wide=60, tone='#c0c0c0')
                 + bolted(70, 70, 2560, 3760, 260), (0, -.36, h/2), X, Z, (2.7, 3.9), .018)
        for s in SIDES:
            v.box('deep', (s*.72, -.50, 1.35), (.22, .34, 2.5), .03, 1, density=.8)
        if not wreck:
            for k in range(9): # Cables under the foot of the array.
                v.tube('rubber', [(-1.1+k*.275, -.16, .04), (-1.05+k*.262, -.30, -.30), (-.80+k*.2, -.55, -.42)], .035,
                        4, density=.5, twin='cable')
            v.box('green', (0, -.12, h+.05), (1.5, .16, .12), .02, 1)
            for x in (-.6, 0, .6):
                v.box('deep', (x, -.12, h+.15), (.16, .14, .12), density=.8, twin='top box')
    if not wreck:
        for s in v.pair('dish ram'):
            v.tube('green', [(.52, y-.35, 2.80), (.52, y-.95, 3.60)], .075, 6, density=.7)
            v.tube('steel', [(.52, y-.95, 3.60), (.52, y-1.38, 4.20)], .045, 6, density=.7)
    else:
        v.gash((-.3, y-1.6, 2.98), Vector((0, .3, 1)), .55, 3)


def radar_plan(w, h, s):
    return (door(180, 140, 760, h-300, s)+seam(1120, 140, w-1340, h*.52, 40)+bolted(1120, 140, w-1340, h*.52, 280)
            + raised(1240, h*.68, w*.32, h*.20, 20, '#5a5a5a')+''.join(raised(1260, h*.70+i*70, w*.30, 34, 6,
                    '#141414') for i in range(int(h*.18/70)))
            + bolted(40, 40, w-80, h-80, 330, 13))


def long_radar(v, wreck=False):
    if wreck:
        dent = crumple(.10, 1.4, 11)
        v.model('LongRadarWreck', 0, True, lambda p: crushed(p+dent(p)*min(1, p.z), -2.5,
                1.85)-Vector((0, 0, min(p.z*.5, .27)+.22*min(1, p.z)*max(0, 1-abs(p.y+6.2)/3))))
    else:
        v.model('LongRadar', 0)
    v.centre(v.now['name'], -12.55, .16)
    wide_truck(v, -12.3)
    v.box('green', (0, -8.4, 1.36), (2.9, 8.1, .16), .02, 1, density=.8) # Deck.
    for s in v.pair('radar lockers'):
        v.box('green', (1.10, -7.85, 1.88), (.76, 1.55, .84), .03, 1)
        v.relief(door(40, 50, 690, 740)+door(790, 50, 690, 740, -1), (1.48, -7.85, 1.88), Y, Z, (1.55, .84), .014)
        v.box('red lens', (1.15, -12.56, 1.36), (.32, .04, .12))
    if wreck:
        ruined_box(v, 1.48, -8.85, -12.5, 1.46, 3.55, 4, .34)
        long_dish(v, True)
        v.gash((1.51, -3.2, 2.0), X, .34, 5)
        v.spot('ash', (0, -10.5, 1.6), 1.7, .9)
        v.spot('soot', (0, -1.5, 1.8), 1.4, .9)
        v.spot('ash', (0, -6, 2.4), 1.4, .7)
        return
    container(v, -8.85, -12.5, 1.46, 3.58, 2.98, radar_plan)
    ladder(v, 1.48, -9.45, .62, 1.46, .46, X, 3)
    ladder(v, -.95, -12.52, .62, 3.5, .46, -Y, 9)
    for x, y in ((1.40, -5.0), (-1.40, -5.0), (1.40, -10.95), (-1.40, -10.95)):
        jack(v, x, y, 1.30)
    # Data link on a slim mast, whips.
    v.tube('grey', [(-1.30, -8.62, 1.5), (-1.30, -8.62, 7.6)], .055, 6, density=.6, taper=.03)
    for k in range(3):
        a = tau*k/3
        v.tube('grey', [(-1.30, -8.62, 7.5), (-1.30+.55*cos(a), -8.62+.55*sin(a), 6.95)], .012, 3, density=.4)
    v.lathe('black', [(0, 7.6), (.10, 7.6), (.10, 7.72), (0, 7.72)], (-1.30, -8.62, 0), Z, 8, density=.6)
    whip(v, 1.30, -4.2, 2.80, 2.6)
    whip(v, 1.2, -12.2, 3.58, 2.2)
    number(v, '231', (0, 0, 1.30), -X, Z, (.46, .23))
    number(v, '63', (1.51, -2.75, 2.35), Y, Z, (.42, .26))
    v.draw(star(300), (1.49, -1.75, 2.15), Y, Z, (.30, .30), .10)
    v.draw(star(300), (-1.49, -1.75, 2.15), -Y, Z, (.30, .30), .10)
    v.spot('soot', (-1.2, -2.8, 3.3), .5, .9)
    v.child('LongRadarDish', (0, -5.95, 1.62), 'LongRadar')
    long_dish(v, False)


# -- acquisition radar ------------------------------------------------------------------------------

def watch_dish(v, wreck):
    """The house that turns, the array with two faces and its feeds on long arms; pivot at y = -13.6."""
    y = -13.6
    w, z0, z1 = 2.42, 3.85, 8.15
    array = [(-w, z0+.55), (-w+.45, z0), (w-.45, z0), (w, z0+.55), (w, z1-.95), (w-.32, z1-.95), (w-.32, z1-.38),
            (w-.75, z1), (-w+.75, z1), (-w+.32, z1-.38), (-w+.32, z1-.95), (-w, z1-.95)]
    if wreck: # Its lower half leans on the trailer, the upper one lies torn off beside it.
        tear = [(-w, 6.15), (-1.5, 6.55), (-.7, 6.2), (.2, 6.6), (.9, 6.1), (1.6, 6.5), (w, 6.2)]
        lower = [(x, z) for x, z in array if z < 6][:4]+tear[::-1]
        upper = tear+[(x, z) for x, z in array if z > 6]
        for part, place in ((lower, Matrix.Translation((3.15, y+.7, .20))@Matrix.Rotation(radians(-27), 4, 'Y')
                @Matrix.Rotation(radians(94), 4, 'Z')@Matrix.Translation((0, 0, -z0))),
                            (upper, Matrix.Translation((5.9, y+1.9, .36))@Matrix.Rotation(radians(24), 4, 'Z')
                                    @Matrix.Rotation(radians(86), 4, 'X')@Matrix.Rotation(radians(3), 4, 'Y')
                                    @Matrix.Translation((0, 0, -7.1)))):
            with v.placed(place):
                v.prism('green', part, -.34, .34, 'y', density=.9)
                for s in SIDES:
                    v.prism('slats', [(a*.95, (b-6)*.95+6) for a, b in part], *sorted((s*.34, s*.42)), 'y', density=.9)
        v.tube('scorched', [(3.0, y+3.4, .10), (4.4, y+5.6, .22), (4.7, y+7.4, .08)], .07, 6, density=.6)
        return
    v.lathe('green', [(1.30, 1.36), (1.30, 1.56), (1.05, 1.62), (1.05, 1.86), (0, 1.86)], (0, y, 0), Z, 24)
    v.box('green', (0, y, 2.62), (2.70, 2.30, 1.52), .06, 1)
    for s in SIDES:
        v.relief(door(120, 160, 720, 1200, s)+raised(1000, 240, 1100, 900, 30, '#666666')+''.join(raised(1030, 280+i*90,
                1040, 46, 8, '#121212') for i in range(9))
                 + bolted(50, 50, 2200, 1420, 270), (s*1.35, y, 2.62), Y*s, Z, (2.30, 1.52), .016)
        v.relief(seam(100, 100, 1200, 1300, 50)+seam(1400, 100, 1200, 1300, 50)+raised(300, 300, 700, 500, 20,
                '#b0b0b0')+bolted(50, 50, 2600, 1420, 270),
                 (0, y+s*1.15, 2.62), -X*s, Z, (2.70, 1.52), .016)
    v.box('green', (0, y, 3.58), (2.1, 1.3, .44), .05, 1)
    with v.placed(Matrix.Translation((0, y, 0))):
        v.prism('green', array, -.36, .36, 'y', r=.03, n=1)
        inner = [(a*.955, (b-6)*.955+6) for a, b in array]
        for s in SIDES:
            v.prism('slats', inner, *sorted((s*.36, s*.44)), 'y')
            for x in (-1.2, 0, 1.2): # Stiffeners across the slats.
                v.box('green', (x, s*.45, 6.0), (.07, .05, 4.0), density=.7, twin='stiffener')
        for s in SIDES: # Arms with the feed horns, ahead and behind.
            tip = Vector((0, s*4.55, 8.42))
            v.tube('green', [(0, s*.2, 8.30), tip], .07, 6, density=.6)
            for x in SIDES:
                v.tube('green', [(x*.95, s*.30, 8.05), tip-Vector((0, s*.5, 0))], .035, 4, density=.5)
                v.tube('green', [(x*.5, s*.36, 7.3), Vector((0, s*2.6, 8.36))], .028, 4, density=.5)
            v.hull('grey', [tip+Vector((a, s*b, c)) for a, b, c in ((-.10, .12, .10), (.10, .12, .10),
                    (-.10, .12, -.12), (.10, .12, -.12), (-.30, -.22, -.18), (.30, -.22, -.18), (-.30, -.12, -.50),
                    (.30, -.12, -.50))])
        v.box('green', (0, 0, 8.24), (1.5, .5, .18), .03, 1)
        v.tube('grey', [(-.6, 0, 8.3), (-.6, 0, 8.75), (.6, 0, 8.75), (.6, 0, 8.3)], .025, 4, density=.5)
        for s in v.pair('array side'):
            v.box('deep', (w+.05, 0, 6.0), (.12, .46, 1.7), .02, 1, density=.8)


def watch_plan(w, h, s):
    return (door(200, 200, 780, h-420, s)+seam(1180, 160, w-1400, h-340, 40)+raised(1320, 300, w-1700, h*.34, 20, '#5a5a5a')
            + ''.join(raised(1350, 330+i*84, w-1760, 42, 6, '#131313') for i in range(int(h*.30/84)))+bolted(40, 40,
                    w-80, h-80, 330, 13)+hatch(w*.60, h*.70, 230))


def watch_radar(v, wreck=False):
    if wreck:
        dent = crumple(.10, 1.5, 17)
        v.model('WatchRadarWreck', 0, True, lambda p: crushed(p+dent(p)*min(1, p.z), -2.5,
                1.85)-Vector((0, 0, min(p.z*.5, .27)+.18*min(1, p.z)*max(0, 1-abs(p.y+13)/3))))
    else:
        v.model('WatchRadar', 0)
    v.centre(v.now['name'], -20.3, .16)
    wide_truck(v, -10.3)
    v.lathe('under', [(.62, 1.24), (.62, 1.36), (0, 1.36)], (0, -8.3, 0), Z, 14, density=.6)
    v.box('green', (0, -5.1, 1.62), (2.5, 1.1, .74), .04, 1)
    v.relief(door(40, 40, 480, 640)+door(560, 40, 480, 640, -1), (1.25, -5.1, 1.62), Y, Z, (1.1, .74), .014)
    # Trailer: neck over the tractor, low bed, bogie under the rear cabin.
    neck = [(-6.6, 1.38), (-6.6, 1.62), (-9.6, 1.86), (-10.5, 1.62), (-11.1, 1.36), (-20.2, 1.36), (-20.2, 1.02),
            (-16.6, .98), (-16.2, .72), (-11.3, .72), (-10.4, 1.16), (-9.6, 1.44)]
    v.prism('green', neck, -.66, .66, 'x', r=.02, n=1, density=.8)
    for s in v.pair('bed'):
        v.box('green', (1.04, -13.6, 1.04), (.78, 4.9, .62), .03, 1)
        v.relief(''.join(door(60+i*960, 50, 900, 500, 1 if i % 2 else -1) for i in range(5)), (1.43, -13.6, 1.04), Y, Z,
                (4.9, .62), .014)
        v.box('green', (1.06, -18.25, 1.42), (.80, 3.9, .10), .01, 1, density=.7)
        v.box('red lens', (1.15, -20.22, 1.20), (.32, .05, .12))
        v.lathe('green', [(0, 0), (.20, .02), (.22, .06), (.22, .62), (.18, .66), (0, .68)], (.42, -9.3, 2.02), Y, 12,
                density=.7)
    for k, y in enumerate((-17.55, -19.05)):
        axle(v, y, .655, 1.0)
        for s in SIDES:
            wheel(v, 'mzkt', s*1.17, y, lost=(k, s) == (1, 1), turn=k+s*.6)
    if wreck:
        ruined_box(v, 1.42, -16.75, -20.2, 1.46, 3.5, 9, .3)
        # The house, its roof torn.
        v.box('green', (.12, -13.5, 2.35), (2.70, 2.30, 1.7), place=turned((0, 0, 0), radians(4), 'Y'))
        v.gash((.05, -13.5, 3.20), Z, .72, 6)
        v.gash((-1.28, -13.2, 2.6), -X, .42, 2)
        watch_dish(v, True)
        v.tube('steel', [(-1.4, -12.6, 3.0), (-2.3, -11.2, 1.9), (-3.2, -9.6, .12)], .07, 6, density=.6)
        v.spot('ash', (0, -13.5, 3.3), 1.6, .9)
        v.spot('soot', (0, -1.5, 1.8), 1.4, .9)
        v.spot('ash', (0, -18.5, 1.6), 1.5, .8)
        return
    container(v, -16.75, -20.2, 1.47, 3.42, 2.86, watch_plan)
    ladder(v, -.9, -20.22, .7, 3.3, .46, -Y, 8)
    for x, y in ((1.28, -11.5), (-1.28, -11.5), (1.28, -16.35), (-1.28, -16.35)):
        jack(v, x*1.28, y, 1.15, .08, .28)
        v.box('green', (x*1.12, y, 1.04), (.55, .20, .20), density=.7, twin='jack arm')
    whip(v, 1.2, -4.2, 2.80, 2.6)
    for i in range(4):
        v.tube('rubber', [(-.3+i*.15, -7.0, 1.65), (-.3+i*.17, -5.9, 1.95), (-.2+i*.13, -5.6, 1.9)], .03, 4, density=.5,
                twin='neck cable')
    number(v, '208', (0, 0, 1.30), -X, Z, (.46, .23))
    v.draw(star(300), (1.49, -1.75, 2.15), Y, Z, (.30, .30), .10)
    v.child('WatchRadarDish', (0, -13.6, 1.36), 'WatchRadar')
    watch_dish(v, False)


# -- command post -----------------------------------------------------------------------------------

def post_plan(w, h, s):
    return (door(1550 if s > 0 else 3900, 170, 900, h-330, s)+''.join(raised(x-22, 40, 44, h-80, 6, '#b4b4b4')
            for x in (700, 1300, 2750, 3500, 5200, 6100))
            + raised(5400 if s > 0 else 400, 260, 560, 420, 20, '#606060')+''.join(raised(5430 if s > 0 else 430,
                    285+i*78, 500, 40, 6, '#121212') for i in range(5))
            + bolted(40, 40, w-80, h-80, 330, 13)+raised(60, h-190, w-120, 26, 4, '#101010'))


def command_post(v, wreck=False):
    if wreck:
        dent = crumple(.09, 1.4, 23)
        v.model('CommandPostWreck', 0, True, lambda p: crushed(p+dent(p)*min(1, p.z), -2.2, 1.95,
                .26)-Vector((0, 0, min(p.z*.5, .26)+.20*min(1, p.z)*max(0, 1-abs(p.y+5.6)/3))))
    else:
        v.model('CommandPost', 1)
    v.centre(v.now['name'], -10.4, .07)
    flat_truck(v, -10.1, (-1.42, -3.42, -7.35, -8.80), 2.48, 2.86, 'ural', 1.95)
    v.box('green', (0, -6.85, 1.32), (2.44, 6.9, .16), .01, 1, density=.8)
    for s in v.pair('post lockers'):
        v.box('green', (.92, -5.35, 1.02), (.60, 1.25, .46), .02, 1)
        v.relief(door(40, 30, 1170, 400), (1.22, -5.35, 1.02), Y, Z, (1.25, .46), .014)
        v.box('red lens', (1.0, -10.31, 1.30), (.32, .04, .12))
    if wreck:
        ruined_box(v, 1.24, -3.45, -10.3, 1.42, 3.72, 21, .36)
        # The mast folded.
        v.tube('steel', [(-.95, -3.1, 1.6), (-1.6, -3.5, 3.4), (-2.6, -4.6, 3.1), (-3.5, -6.0, .1)], .06, 6, bend=.8,
                steps=3, density=.6)
        v.gash((.2, .02, 1.55), Y, .38, 4)
        v.spot('ash', (0, -7, 1.6), 2.0, .9)
        v.spot('soot', (0, -1.0, 2.0), 1.3, .9)
        return
    container(v, -3.45, -10.3, 1.42, 3.80, 2.48, post_plan)
    wheel(v, 'ural', 1, 0, place=Matrix.Translation((.72, -2.62, 1.95))@Matrix.Rotation(-pi/2, 4, 'Z'))
    v.box('green', (-.62, -2.70, 1.72), (1.05, .95, .86), .03, 1)
    v.relief(door(60, 60, 830, 740), (-1.145, -2.70, 1.72), -Y, Z, (.95, .86), .014)
    v.box('deep', (0, -2.68, 1.24), (2.3, 1.2, .10), density=.6)
    ladder(v, 1.24, -5.45, .55, 1.45, .60, X, 3)
    ladder(v, 1.24, -4.45, 1.5, 3.75, .42, X, 7)
    # Telescopic mast with a crown of rods, stayed; whips; a dish on the roof; a cooler.
    x, y = -.95, -3.18
    for k, (a, b, r) in enumerate(((1.3, 4.2, .085), (4.2, 6.4, .065), (6.4, 8.4, .048), (8.4, 10.1, .032))):
        v.tube('grey', [(x, y, a), (x, y, b)], r, 7, density=.7)
        v.lathe('grey', [(r, -.05), (r+.025, -.05), (r+.025, .05), (r, .05)], (x, y, b), Z, 8, density=.5)
    for k in range(6):
        a = tau*k/6
        v.tube('grey', [(x, y, 10.05), (x+.75*cos(a), y+.75*sin(a), 9.35)], .012, 3, density=.4)
    v.lathe('black', [(0, 10.1), (.16, 10.12), (.16, 10.20), (0, 10.24)], (x, y, 0), Z, 8, density=.6)
    for a, b in ((1.1, -9.9), (-1.1, -9.9), (1.1, -6.0)):
        whip(v, a, b, 3.80, 2.7)
    with v.placed(Matrix.Translation((.45, -8.9, 3.80))):
        v.tube('green', [(0, 0, 0), (0, 0, .45)], .05, 6, density=.6)
        v.lathe('grey', [(0, -.06), (.30, .02), (.50, .16), (.52, .16), (.50, .18), (.28, .05), (0, .0)], (0, .05, .72),
                Vector((0, .75, .65)), 16)
        v.tube('grey', [(0, .02, .45), (0, .32, .98)], .015, 4, density=.5)
    v.box('green', (0, -4.6, 3.96), (1.3, .9, .32), .04, 1)
    v.relief(''.join(raised(60, 60+i*90, 1180, 46, 8, '#121212') for i in range(9)), (0, -4.6, 4.12), X, Y, (1.3, .9), .016)
    for s in v.pair('floodlight'):
        lamp(v, (1.12, -3.42, 3.62), Vector((.3, 1, -.3)), .10)
    number(v, '520', (0, .07, 1.02), -X, Z, (.40, .16))
    v.draw(star(280), (1.24, -1.62, 2.30), Y, Z, (.28, .28), .10)


VEHICLES = (('LongRadar', long_radar), ('WatchRadar', watch_radar), ('CommandPost', command_post))

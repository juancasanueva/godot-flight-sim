"""Carrier and Howitzer: the infantry's vehicle with a low round turret, and a gun of 152 mm in a tall one."""
from math import radians

from mathutils import Matrix, Vector
from red_army_tank import gun
from red_model import SIDES, X, Y, Z, crumple, turned
from red_parts import bolted, door, hatch, lamp, line, number, raised, seam, tracks, whip


# -- infantry fighting vehicle ----------------------------------------------------------------------

def carrier_hull(v, wreck):
    v.hull('under', [(s*1.10, y, z) for s in SIDES for y, z in ((3.05, 1.02), (2.66, .46), (-3.05, .46), (-3.30, .74),
            (-3.28, 1.12), (2.6, 1.12))], density=.6)
    v.hull('green', [(s*a, y, z) for s in SIDES for a, y, z in ((1.57, -3.34, 1.04), (1.57, -3.34, 1.60),
            (1.50, -3.28, 1.72), (1.50, .95, 1.72), (1.57, 1.02, 1.62),
                                                               (1.57, 2.60, 1.30), (1.57, 2.60, 1.04), (1.36, 3.42,
                                                                       1.14), (1.36, 3.40, 1.04))], r=.015)
    v.hull('green', [(s*1.12, y, z) for s in SIDES for y, z in ((3.40, 1.08), (3.34, .98), (2.84, .49), (2.62, .47),
            (2.6, 1.08))])
    slope = Vector((0, -2.45, .57)).normalized()
    v.relief(seam(120, 260, 2460, 1750, 70)+raised(200, 340, 2300, 60, 20, '#d0d0d0')+raised(200, 1880, 2300, 60, 20,
            '#d0d0d0')+''.join(raised(420+i*560, 420, 50, 1420, 10, '#c0c0c0') for i in range(4))
             + bolted(120, 260, 2460, 1750, 300), (0, 2.22, 1.43), -X, slope, (2.7, 2.4), .016, .16)
    v.relief(hatch(1350, 1560, 260)+hatch(560, 1500, 230)+hatch(2140, 1500, 230)+''.join(raised(1200+i*150, 1210, 110,
            50, 8, '#181818') for i in range(3)),
             (0, 1.30, 1.70), -X, Vector((0, -1, .06)), (2.7, 2.0), .016, .07)
    v.relief(''.join(raised(180+i*860, 90, 760, 780, 20, '#4a4a4a')+''.join(raised(205+i*860, 125+k*82, 710, 42, 6,
            '#121212') for k in range(9)) for i in range(3))
             + seam(180, 960, 1180, 520, 40)+seam(1480, 960, 1180, 520, 40)+bolted(60, 40, 2720, 1480, 300), (0, -2.40,
                     1.72), X, Y, (2.84, 1.62), .016, .04)
    for s in SIDES:
        v.relief(line((30, 40), (5570, 40), wide=16)+hatch(2550, 270, 95)+hatch(3650, 270, 95)+raised(80 if s > 0
                else 4900, 120, 620, 240, 20, '#5a5a5a')
                 + ''.join(raised(100 if s > 0 else 4920, 140+k*54, 580, 26, 5, '#131313') for k in range(4))+bolted(30,
                         480, 5540, 40, 330), (s*1.57, -.55, 1.33), Y*s, Z, (5.6, .56), .014, .05)
    v.relief(door(560, 60, 700, 480)+door(1340, 60, 700, 480, -1)+raised(120, 100, 300, 380, 20, '#606060')+raised(2180,
            100, 300, 380, 20, '#606060')+bolted(40, 40, 2540, 500, 260),
             (0, -3.34, 1.33), X, Z, (2.6, .58), .016, .05)
    for s in v.pair('carrier hull'):
        # Rounded guard over the track, drawn down ahead.
        rings = []
        for y, drop, wide in ((-3.40, .02, 0), (-1.6, 0, 0), (.4, 0, 0), (1.9, .0, 0), (2.45, .05, .0),
                (2.90, .16, -.02), (3.22, .33, -.06), (3.38, .50, -.10)):
            rings.append([(a+(wide if a > 1.55 else 0), y, b-drop) for a, b in ((1.50, 1.15), (1.62, 1.14),
                    (1.70, 1.05), (1.71, .95), (1.66, .90), (1.50, .93))])
        v.loft('green', rings, density=.9)
        v.box('green', (1.20, 2.35, 1.42), (.30, .52, .14), .03, 1) # Bow machine gun.
        v.lathe('gun', [(.03, 0), (.03, .32), (0, .32)], (1.20, 2.60, 1.42), Y, 6, density=.8)
        v.tube('steel', [(.66, 3.36, .84), (.66, 3.52, .84), (.66, 3.52, .98), (.66, 3.42, 1.02)], .032, 5, density=.7)
        v.box('rubber', (1.36, -3.40, .78), (.50, .02, .36), density=.6)
        v.box('red lens', (1.42, -3.355, 1.50), (.12, .04, .14))
        if not wreck:
            lamp(v, (1.05, 2.98, 1.31), Vector((0, 1, .05)), .085)
            v.tube('black', [(.92, 2.94, 1.24), (.92, 3.10, 1.42), (1.18, 3.10, 1.42), (1.18, 2.94, 1.24)], .012, 4,
                    density=.5)
            v.tube('green', [(1.44, -2.9, 1.80), (1.44, .3, 1.80)], .028, 5, density=.6) # Grab rail.
    if not wreck:
        # Air pipe for swimming.
        v.lathe('green', [(0, 0), (.09, .01), (.10, .04), (.10, 2.9), (.09, 2.93), (0, 2.94)], (-1.20, -2.55, 1.82), Y,
                10, density=.8)
        for y in (-2.1, -.1):
            v.box('deep', (-1.20, y, 1.77), (.24, .06, .14), density=.7, twin='pipe foot')
        v.box('green', (1.12, -1.35, 1.79), (.62, .80, .15), .02, 1)


def carrier_turret(v, wreck, lift=6):
    """Round and low, 100 and 30 mm side by side. The pivot stands at y = .02."""
    y = .02
    with v.placed(Matrix.Translation((0, y, 0))):
        v.lathe('green', [(1.10, 1.735), (1.10, 1.78), (1.03, 1.84), (.84, 2.13), (.76, 2.19), (0, 2.21)], axis=Z, n=24)
        v.relief(hatch(620, 1180, 250)+seam(860, 1500, 520, 300, 30)
                 + bolted(860, 1500, 520, 300, 170), (0, 0, 2.20), X, Y, (2.2, 2.2), .016, .08)
        # Mantlet.
        v.hull('green', [(s*a, b, z) for s in SIDES for a, b, z in ((.42, .60, 1.80), (.42, .60, 2.17),
                (.34, 1.16, 1.84), (.34, 1.14, 2.08), (.38, .9, 2.16))], r=.02)
        v.lathe('green', [(.31, 2.12), (.31, 2.32), (.25, 2.38), (0, 2.40)], (.42, -.18, 0), Z, 14) # Commander's cupola.
        v.box('green', (-.52, .38, 2.25), (.30, .36, .24), .02, 1)
        v.box('green', (.84, .42, 1.98), (.22, .40, .24), .02, 1)
        for s in v.pair(f'carrier smoke {wreck}'):
            if wreck and s > 0:
                continue
            for i in range(3):
                v.tube('deep', [(.93, .16-i*.19, 1.92), (1.16, .30-i*.19, 2.10)], .046, 7, density=.7)
        if not wreck:
            v.box('glass', (-.52, .565, 2.27), (.20, .012, .13))
            lamp(v, (.42, .16, 2.44), Vector((0, 1, 0)), .10)
            v.box('glass', (.42, .125, 2.27), (.26, .02, .08))
            whip(v, -.62, -.66, 2.13, 2.4)
            v.box('canvas', (0, -1.02, 1.97), (1.1, .30, .26), .08, 2, density=.8) # Rolled canvas behind.
        with v.placed(turned((0, .98, 1.97), radians(lift))):
            gun(v, [(.115, .10), (.115, .42), (.082, .50), (.078, 2.10), (.074, 3.08), (.050, 3.08), (.050, 2.9),
                    (0, 2.9)], ((1.2, .080),))
            with v.placed(Matrix.Translation((.19, 0, .01))):
                v.lathe('gun', [(.050, .10), (.045, .60), (.026, .64), (.024, 2.30), (.036, 2.32), (.036, 2.52),
                        (.018, 2.52), (.018, 2.44), (0, 2.44)], axis=Y, n=8, density=.9)
            v.lathe('gun', [(.024, .1), (.024, .52), (0, .52)], (-.20, 0, .03), Y, 6, density=.8)
            v.box('deep', (.09, 1.55, .0), (.34, .05, .20), density=.7)


def carrier(v, wreck=False):
    if wreck:
        dent = crumple(.085, 1.2, 71)
        v.model('CarrierWreck', 0, True, lambda p: p+dent(p)*min(1, p.z)-Vector((0, 0, .10*min(1, p.z)+.22*max(0,
                1-abs(p.y+1.6)/1.5)*max(0, min(1, p.z-1.3))*max(0, 1-abs(p.x)/1.7)*2)))
    else:
        v.model('Carrier', 0)
    v.centre(v.now['name'], -3.40, 3.42)
    carrier_hull(v, wreck)
    tracks(v, 'carrier', 1.385, .38, [2.05, 1.20, .35, -.50, -1.35, -2.20], .305, (-2.92, .70, .27), (2.84, .66, .24),
            lost=-1 if wreck else None, disc='holes')
    if not wreck:
        v.child('CarrierTurret', (0, .02, 1.735), 'Carrier')
        carrier_turret(v, False)
        v.back('Carrier')
        for s in SIDES:
            number(v, '528', (s*1.57, -1.15, 1.38), Y*s, Z, (.50, .25), .05)
        return
    with v.straight():
        v.lathe('void', [(1.0, 1.70), (0, 1.70)], (0, .02, 0), Z, 20)
        v.lathe('scorched', [(1.14, 1.66), (1.12, 1.77), (1.03, 1.77), (1.0, 1.66)], (0, .02, 0), Z, 20)
    with v.placed(Matrix.Translation((.62, -.95, .12))@Matrix.Translation((0, 0, 1.75))@Matrix.Rotation(radians(16), 4,
            'Y')@Matrix.Rotation(radians(-9), 4, 'X')@Matrix.Rotation(radians(-52), 4, 'Z')@Matrix.Translation((0, 0,
            -1.75))):
        carrier_turret(v, True, -7) # Thrown up, it came down across the ring.
    v.gash((1.57, .85, 1.36), X, .36, 4)
    v.gash((-.55, 1.72, 1.56), Vector((0, .25, 1)), .34, 7)
    v.box('burnt', (-.9, -3.72, .98), (.72, .05, .62), place=None) # A rear door hangs, the other one lies on the ground.
    v.box('burnt', (.95, -4.35, .05), (.70, .60, .05), place=None)
    v.spot('ash', (0, -2.2, 1.7), 1.5, .9)
    v.spot('ash', (0, .1, 1.75), 1.2, .8)
    v.spot('soot', (0, 2.2, 1.45), 1.2, .8)


# -- self-propelled howitzer ------------------------------------------------------------------------

def howitzer_hull(v, wreck):
    v.hull('under', [(s*1.03, y, z) for s in SIDES for y, z in ((2.90, .90), (2.55, .46), (-3.05, .46), (-3.32, .80),
            (-3.32, 1.08), (2.4, 1.10))], density=.6)
    v.hull('green', [(s*1.66, y, z) for s in SIDES for y, z in ((2.10, 1.08), (1.95, 1.34), (-3.22, 1.36),
            (-3.32, 1.26), (-3.32, 1.08))])
    v.hull('green', [(s*1.045, y, z) for s in SIDES for y, z in ((3.36, .92), (3.32, 1.0), (1.98, 1.37), (1.80, 1.37),
            (1.80, .60), (2.86, .49))])
    slope = Vector((0, -1.32, .37)).normalized()
    v.relief(raised(300, 130, 1400, 240, 20, '#a8a8a8')+hatch(1000, 1020, 230)+raised(780, 700, 440, 60, 10, '#202020')
            +seam(100, 480, 560, 760, 50)+seam(1400, 480, 560, 760, 50)
             + bolted(40, 40, 2000, 1300, 260), (0, 2.66, 1.19), -X, slope, (2.08, 1.38), .016, .10)
    v.relief(''.join(raised(140+i*790, 60, 700, 660, 20, '#4a4a4a')+''.join(raised(160+i*790, 90+k*74, 660, 40, 6,
            '#121212') for k in range(8)) for i in range(4))
             +bolted(60, 40, 3180, 720, 260), (0, -2.85, 1.355), X, Y, (3.3, .82), .016, .04)
    v.relief(door(140, 40, 860, 420)+seam(1130, 40, 800, 420)+bolted(60, 30, 1960, 440, 220), (0, -3.32, .92), X, Z,
            (2.06, .50), .014, .06)
    for s in v.pair('howitzer hull'):
        v.box('green', (1.70, -.62, 1.11), (.06, 5.36, .52), .015, 1) # Side screens, rubber below.
        v.relief(''.join(line((i*1072, 0), (i*1072, 520), wide=18) for i in range(1, 5))+''.join(raised(60+i*1072, 40,
                120, 60, 10, '#e0e0e0')+raised(890+i*1072, 40, 120, 60, 10, '#e0e0e0') for i in range(5))
                 + line((0, 330), (5360, 330), wide=12), (1.73, -.62, 1.11), Y, Z, (5.36, .52), .014, .03)
        v.sheet('green', [(2.04, 1.33), (2.70, 1.24), (3.18, 1.06), (3.42, .76)], .02, 1.05, 1.73, density=.8)
        v.prism('green', [(2.03, .88), (2.03, 1.32), (2.70, 1.23), (3.05, 1.10), (3.05, 1.02)], 1.70, 1.73, 'x', density=.8)
        v.box('rubber', (1.39, 3.43, .62), (.62, .02, .30), density=.6)
        v.sheet('green', [(-3.30, 1.24), (-3.56, 1.12), (-3.64, .86)], .02, 1.05, 1.72, density=.8)
        v.tube('steel', [(.66, 3.26, .74), (.66, 3.42, .74), (.66, 3.42, .88), (.66, 3.32, .92)], .032, 5, density=.7)
        v.box('red lens', (1.48, -3.335, 1.26), (.16, .04, .08))
        v.tube('green', [(.62, 2.42, 1.30), (.20, 3.24, 1.10)], .045, 6, density=.7) # Travel lock, folded forward.
        if not wreck:
            lamp(v, (.90, 2.58, 1.34), Vector((0, 1, .05)), .09)
            v.tube('black', [(.76, 2.48, 1.25), (.76, 2.68, 1.43), (1.04, 2.68, 1.43), (1.04, 2.48, 1.25)], .012, 4,
                    density=.5)
    for s in SIDES[wreck:]: # Fire took one of the rubber flaps.
        v.box('rubber', (s*1.70, -.62, .77), (.025, 5.30, .18), density=.7)
    v.lathe('steel', [(.12, .09), (.12, -.09), (.17, -.09), (.17, .09), (.12, .09)], (0, 3.24, 1.13), X, 10, density=.6)
    v.tube('wood', [(-1.42, -3.52, .98), (1.42, -3.52, .98)], .13, 8, density=.8)
    v.box('scorched', (-1.76, -1.9, 1.24), (.10, .60, .16), density=.8)


def howitzer_turret(v, wreck, lift=25):
    """Tall box with sloping cheeks. The pivot stands at y = -.55."""
    y, ring = -.55, 1.36
    with v.placed(Matrix.Translation((0, y, 0))):
        v.lathe('under', [(1.36, ring+.01), (1.36, 1.46), (0, 1.46)], axis=Z, n=22, density=.6)
        half = [(-1.96, 1.45), (1.62, 1.45), (1.80, 1.72), (1.18, 2.66), (.82, 2.86), (-1.80, 2.86), (-2.02, 2.70)]
        def lean(p):
            p.x *= 1-max(0, p.z-1.75)*.17/1.4
            return p
        v.prism('green', half, -1.43, 1.43, 'x', r=.05, n=1, warp=lean)
        for s in SIDES:
            tilt = Vector((-s*.17, 0, 1)).normalized()
            v.relief(door(1950 if s > 0 else 760, 420, 700, 760, s)+seam(180 if s > 0 else 2640, 520, 620, 560, 40)
                    +raised(900 if s > 0 else 1700, 800, 420, 340, 20, '#c8c8c8')
                     + line((60, 260), (3400, 260), wide=16)+bolted(60, 60, 3340, 1220, 320), (s*1.35, -.20,
                             2.16), Y*s, tilt, (3.46, 1.36), .016, .16)
        v.relief(hatch(700, 1050, 300)+hatch(1860, 1000, 270)+seam(300, 1700, 900, 700, 40)+bolted(300, 1700, 900, 700,
                220)+bolted(60, 60, 2320, 2480, 300)+raised(1500, 1800, 560, 420, 30),
                 (0, -.50, 2.86), X, Y, (2.44, 2.6), .016, .05)
        v.relief(door(860, 260, 760, 860)+seam(140, 300, 560, 760, 40)+seam(1780, 300, 560, 760, 40)+bolted(60, 60,
                2360, 1180, 280), (0, -2.0, 2.10), X, Z, (2.48, 1.30), .016, .10)
        slope = Vector((0, -.62, .94)).normalized()
        for s in SIDES:
            v.relief(seam(60, 60, 700, 900, 50)+bolted(60, 60, 700, 900, 190), (s*.92, 1.49, 2.19), -X, slope,
                    (.82, 1.05), .014, .10)
        # Hatches, sight, machine gun, ventilator, boxes on the roof.
        v.lathe('green', [(.37, 2.84), (.37, 3.02), (.30, 3.09), (0, 3.11)], (.56, .05, 0), Z, 16)
        v.lathe('green', [(.30, 2.84), (.30, 2.92), (.26, 2.95), (0, 2.96)], (-.52, .05, 0), Z, 14)
        v.lathe('green', [(.17, 2.84), (.17, 3.0), (.22, 3.02), (.22, 3.08), (0, 3.12)], (-.62, -1.0, 0), Z, 12)
        v.box('green', (-.66, .62, 2.92), (.34, .40, .26), .02, 1)
        v.box('green', (.30, -1.35, 2.92), (.86, .52, .16), .02, 1)
        v.box('green', (-.95, -2.18, 2.02), (.66, .36, .90), .03, 1) # Power unit on the rear wall.
        for s in v.pair(f'howitzer smoke {wreck}'):
            if wreck and s > 0:
                continue
            for i in range(3):
                v.tube('deep', [(1.18+i*.02, 1.42-i*.15, 2.42+i*.02), (1.30+i*.02, 1.66-i*.15, 2.56+i*.02)], .048, 7,
                        density=.7)
        if not wreck:
            v.box('glass', (-.66, .825, 2.95), (.22, .012, .14))
            with v.placed(turned((.56, .22, 3.26), radians(8))):
                v.box('gun', (0, .02, 0), (.12, .52, .15), .01, 1)
                v.lathe('gun', [(.032, .26), (.032, .62), (.022, .64), (.022, 1.20), (.034, 1.22), (.034, 1.30),
                        (0, 1.30)], axis=Y, n=7, density=.9)
                v.box('green', (.15, .06, -.02), (.14, .28, .20), .01, 1)
            v.tube('green', [(.56, .10, 3.06), (.56, .22, 3.22)], .055, 6, density=.7)
            whip(v, -1.05, -1.6, 2.84, 2.6)
            # Chute for the shells.
            v.prism('green', [(-2.0, 1.66), (-2.0, 1.86), (-2.72, 1.44), (-2.72, 1.32)], -.22, .22, 'x', density=.8)
            v.tube('steel', [(1.02, -2.02, 1.7), (1.02, -2.10, 2.1), (1.02, -2.10, 2.7), (1.02, -1.95, 2.88)], .02, 4,
                    density=.6)
        # Cradle, recoil cylinders and the barrel.
        v.box('deep', (0, 1.44, 2.12), (.70, .55, .72), .06, 1)
        with v.placed(turned((0, 1.20, 2.10), radians(lift))):
            v.box('green', (0, .62, .0), (.56, .86, .52), .06, 1)
            for x in (-.15, .15):
                v.lathe('green', [(0, .9), (.085, .9), (.085, 2.02), (.06, 2.06), (0, 2.06)], (x, 0, .24), Y, 9,
                        density=.8, twin=f'recoil {wreck}')
            gun(v, [(.20, .95), (.20, 1.55), (.155, 1.65), (.150, 3.10), (.195, 3.22), (.195, 4.10), (.140, 4.22),
                    (.120, 6.10), (.165, 6.14), (.165, 6.32), (.120, 6.36), (.120, 6.44),
                    (.165, 6.48), (.165, 6.68), (.078, 6.68), (.078, 6.45), (0, 6.45)], ((2.3, .153),))
            if not wreck:
                v.spot('soot', (0, 6.6, 0), .6, .8)


def howitzer(v, wreck=False):
    if wreck:
        dent = crumple(.10, 1.4, 83)
        def bend(p):
            q = p+dent(p)*min(1, p.z)-Vector((0, 0, .08*min(1, p.z)))
            if p.z > 1.9 and p.y > -4: # The walls of the turret were blown apart, its roof sank in.
                k = p.z-1.9
                q += Vector((.16*k*(1 if p.x > 0 else -1)*min(1, abs(p.x)*2), -.10*k, -.34*k*max(0, 1-abs(p.x)/1.3)))
            return q
        v.model('HowitzerWreck', 0, True, bend)
    else:
        v.model('Howitzer', 1)
    v.centre(v.now['name'], -3.64, 3.44)
    howitzer_hull(v, wreck)
    tracks(v, 'howitzer', 1.36, .56, [2.02, 1.12, .22, -.68, -1.58, -2.42], .335, (-3.05, .70, .31), (2.82, .66, .28),
            lost=-1 if wreck else None)
    if not wreck:
        v.child('HowitzerTurret', (0, -.55, 1.36), 'Howitzer')
        howitzer_turret(v, False)
        for s in SIDES:
            number(v, '642', (s*1.36, -1.95, 2.35), Y*s, Z, (.56, .28), .12)
        return
    with v.placed(Matrix.Translation((.10, -.60, 1.40))@Matrix.Rotation(radians(5), 4, 'Y')@Matrix.Rotation(radians(-4),
            4, 'X')@Matrix.Rotation(radians(17), 4, 'Z')@Matrix.Translation((0, .55, -1.40))):
        howitzer_turret(v, True, -13) # The gun fell on the bow.
        v.gash((1.36, -.9, 2.15), X, .62, 5)
        v.gash((-.05, -.35, 2.88), Z, .70, 2)
    v.box('burnt', (-1.95, -1.6, .45), (.05, .80, .86), place=None) # A door leans on the track.
    v.box('burnt', (2.55, .4, .06), (.95, 1.2, .05), place=None)
    v.spot('ash', (0, -.8, 2.8), 1.7, .95)
    v.spot('ash', (0, -2.9, 1.4), 1.2, .7)
    v.spot('soot', (0, 1.6, 2.0), 1.5, .7)


VEHICLES = (('Carrier', carrier), ('Howitzer', howitzer))

"""Surfaces and stencils of the defenders' vehicles, on top of site_paint.py: matt armour paint, tracks, tyres,
the face of the radar, and steel that burnt. 's.flat' holds places on the unrolled shape, in metres."""
import numpy as np

from site_paint import ASH, KINDS, SOOT, burnt, cloth, colour_of, joint, mix
from vehicles_art import text
from vehicles_surface import smooth

TAN, GREEN = colour_of(.36, .265, .150), colour_of(.066, .078, .043)


def armour(s):
    """Matt paint against infrared light: chalky, bleached on top, scratched by boots and branches, dust in it."""
    chips = .6*s.scan('chips', 1.1)+.4*s.scan('chips', .45, turn=True)
    want = s.wear*(.75+.25*np.clip(s.cloud(.7, 1), -1, 1))
    bare = s.edge*(.50+.55*want)*(.55+.75*chips)+chips*(.45+.50*want)
    prime, steel = smooth(bare, .78, .86), smooth(bare, .92, 1.02)
    c = s.base*(1+.20*(s.dice-.5)+.09*np.clip(s.cloud(1.3, 2), -1.5,
                                              1.5)+.05*np.clip(s.cloud(.4, 5), -1.5, 1.5))[:, None]
    grey = c.mean(1, keepdims=True)
    c = mix(c, grey*.35+c*.72+.012, .5*s.up+.10*smooth(s.cloud(.8, 3), 0, 1))
    c *= (1+.10*(s.scan('metal', .8)-.35)+.16*s.edge*(1-prime))[:, None] # Rubbed bright along the edges.
    scuff = smooth(s.scan('hairs', 1.1)+.25*s.scan('dust', .8), .55, .95)*(.35+.65*s.up)
    c = mix(c, grey*1.25+.02, scuff*.35*np.minimum(1, s.wear))
    drips = smooth(s.scan('streaks', .6, 1.9)+.25*s.cloud(.9, 4)+.15*s.edge, .62, 1.)*s.side
    c = mix(c, c*colour_of(.55, .48, .40), drips*.75*np.minimum(1, s.wear))
    # Old dirt in every corner, earth thrown up from the ground, and the prints of boots and hands.
    grime = smooth(1-s.near, .06, .50)*(.55+.45*smooth(s.cloud(.5, 6), -.8, .8))
    c = mix(c, c*.35+colour_of(.022, .017, .012), grime*.80)
    earth = colour_of(.190, .145, .095)*(.75+.5*s.scan('dust', .6))[:, None]
    spray = np.exp(-np.clip(s.p[:, 2]-.35, 0, None)/.55)*smooth(s.scan('dust', .9)+.35*s.scan('dirt relief', .8)+.14*
                                                                s.cloud(.8, 7), .22, .75)
    c = mix(c, earth, np.clip(spray*.95, 0, .85))
    smudge = smooth(s.scan('smear', 1.3)+.20*s.cloud(.9, 9), .34, .62)
    c *= (1-.20*smudge*np.minimum(1, 2*s.wear))[:, None]
    dark = colour_of(.055, .040, .030)*(.7+.8*s.scan('metal', .4))[:, None]
    c = mix(c, colour_of(.12, .085, .055), prime*.7)
    c = mix(c, dark, steel*.9)
    s.base, s.metal = c, s.metal+.35*steel
    s.rough = np.clip(s.rough+.07*(s.scan('smear', .7)-.25)-.12*scuff-.2*steel, .3, 1)
    grain = (s.scan('coarse relief', .25)-.5)*smooth(s.up, .8, .95) # Sand in the paint, so that nobody slips.
    s.height += -prime*.0008+.0009*s.cloud(.6, 8)+grain*.0016


def camouflage(s):
    """Green, brown and black in large soft patches."""
    a = s.cloud(2.0, 31)+.35*s.cloud(.7, 32)
    b = s.cloud(2.3, 33)+.35*s.cloud(.8, 34)
    c = np.where((a > .28)[:, None], colour_of(.088, .058, .037), GREEN)
    c = np.where((b > .55)[:, None], colour_of(.021, .021, .020), c)
    s.base = c.astype(np.float32)
    armour(s)


def burnt_steel(s):
    """Fresh rust the colour of brick, black where the smoke came out, white ash on whatever lies flat."""
    burnt(s)
    fine = s.scan('flakes', .5)
    red = s.scan('streaky', .7)*colour_of(.36, .265, .215)
    s.base = mix(s.base, red, smooth(.50*s.cloud(2.2, 15)+.18*s.cloud(.5, 16)+.8*(fine-.3)+.30*s.edge, -.10, .85)*.55)
    s.base = mix(s.base, SOOT*1.9, smooth(.75*s.cloud(2.6, 17)+.8*(1-s.near)+.4*s.runs(.9, 9)+.5*(fine-.3), .05,
                                          .85)*.88)
    # Ash is dust: thin, grey, and only where nothing blew it away.
    s.base = mix(s.base, ASH*.42*(.6+.7*fine)[:, None], smooth(s.up*.55+.16*s.cloud(1.6, 18)+.55*fine, .62, 1.20)*.42)
    s.height += .004*s.cloud(.35, 9)+.002*s.cloud(.12, 10)


def charred(s):
    """Where the fire was not everywhere: blistered paint, soot, and bare rusty steel between them."""
    metal = s.metal.copy()
    armour(s)
    old, rough = s.base*colour_of(.30, .26, .22), s.rough.copy()
    fine = s.scan('flakes', .7)+.5*s.scan('dust', .5)
    black = np.clip(.50+.22*s.cloud(1.5, 11)+.5*(fine-.35)+.25*s.runs(1., 6)+.25*(1-s.near), .10, .97)
    old = mix(old, SOOT*1.6, black)
    s.base, s.metal = np.ones_like(old), metal
    burnt_steel(s)
    gone = smooth(.80*s.cloud(2.6, 12)+.20*s.cloud(.45, 13)+.9*(fine-.3)+.40*s.up+.35*s.edge, -.62, -.18)
    s.base, s.rough, s.metal = mix(old, s.base, gone), mix(rough, s.rough, gone), s.metal*gone
    s.height += -.0015*gone+.003*s.cloud(.3, 9)


def track(s):
    """Links of cast steel: worn bright where they touch, earth in every gap. The unrolled belt gives the pitch."""
    u = s.flat[:, 0]
    gap = joint(u, .19, .035)
    pin = joint(u+.095, .19, .05)
    c = colour_of(.085, .070, .056)*(.6+.9*s.scan('metal', .5))[:, None]
    c = mix(c, s.scan('streaky', .5)*colour_of(.42, .34, .30), smooth(s.cloud(.5, 1)+.5*s.dice, .1, 1.)*.6)
    c = mix(c, colour_of(.24, .22, .20), s.edge*.55)
    mud = smooth(.35+.6*gap+.45*(1-s.near)+.3*s.cloud(.35, 2)+.35*(s.scan('dirt relief', .5)-.5), .45, .95)
    c = mix(c*(1-.6*gap)[:, None], s.scan('dirt', .7)*.62, mud*.8)
    s.base, s.metal, s.rough = c, s.metal*(1-mud), mix(np.full_like(s.rough, .5), .95, mud)
    s.height += -gap*.018+pin*.006+mud*.006*(s.scan('dirt relief', .5)-.3)


def pad(s):
    """Rubber blocks of the track, cracked and full of dust."""
    grain = s.scan('rubber', .3)
    c = colour_of(.030, .028, .026)*(.8+.5*grain)[:, None]
    worn = smooth(s.scan('chips', .5)+.5*s.edge, .5, 1.1)
    c = mix(c, colour_of(.075, .066, .056), worn*.7)
    c = mix(c, s.scan('dirt', .6)*.72, np.clip(.05+.6*(1-s.near)+.3*s.cloud(.3, 3), 0, .7))
    s.base, s.rough[:], s.metal[:] = c, .93, 0
    s.height += (grain-.5)*.002-worn*.002


def tyre(s):
    """Cross-country tread: strong lugs, staggered left and right of the middle; u runs round the wheel."""
    u, w = s.flat[:, 0], s.flat[:, 1]
    band = np.zeros(len(u), np.float32)
    # The width of the tread differs from tyre to tyre, so it is taken from the shape itself.
    for one in np.unique(s.part):
        here = np.flatnonzero(s.part == one)
        band[here] = max(float(w[here].max()), 1e-3)
    t = w/band*2-1
    left = t < 0
    lug = (u+np.where(left, 0, .055)+np.abs(t)*.045) % .11
    body = smooth(np.abs(lug-.055), .038, .030)*smooth(np.abs(t), .06, .11)
    body = np.maximum(body, smooth(np.abs(t), .10, .06))
    rubber_ = colour_of(.026, .0255, .025)*(.85+.4*s.scan('rubber', .3))[:, None]
    earth = s.scan('dirt', .7)*.85
    s.base = mix(mix(rubber_, earth, .35+.2*s.cloud(.5, 1)), mix(earth*.6, SOOT*1.5, .4), 1-body)
    s.rough[:] = .92
    s.height += body*.016


def sidewall(s):
    """Rings and dust; the flat place is the disc itself, so its radius draws them."""
    grain = s.scan('rubber', .4)
    c = colour_of(.030, .029, .028)*(.85+.35*grain)[:, None]
    dusty = np.clip(.22+.7*(1-s.near)+.4*s.scan('dust', .5)+.22*s.cloud(.4, 2), 0, .8)
    s.base, s.rough[:] = mix(c, colour_of(.17, .135, .095), dusty*.8), .9
    r = np.hypot(s.flat[:, 0], s.flat[:, 1])
    s.height += .0015*np.sin(r/.012*2*np.pi)*(s.wear > .5)


def grille(s):
    """Slats over a dark hole."""
    v = (s.flat[:, 1]/.055) % 1
    slat = smooth(np.abs(v-.4), .32, .24)
    armour(s)
    s.base = s.base*(.06+.94*slat)[:, None]
    s.height += slat*.012


def perforated(s):
    """Sheet with round holes."""
    a, b = (s.flat[:, 0]/.045) % 1-.5, (s.flat[:, 1]/.045) % 1-.5
    hole = smooth(np.hypot(a, b), .36, .28)
    armour(s)
    s.base = s.base*(1-.93*hole)[:, None]
    s.height -= hole*.006


def array(s):
    """Thousands of elements behind a thin cover: a round field of dots with a frame of bolts."""
    armour(s)
    u, w = s.flat[:, 0], s.flat[:, 1]
    row = np.floor(w/.036)
    a, b = ((u+.018*(row % 2))/.042) % 1-.5, (w/.036) % 1-.5
    dot = smooth(np.hypot(a, b), .40, .26)
    s.base = s.base*(.62+.5*dot)[:, None]
    s.height += dot*.007


def pane(s):
    """Armoured glass: nearly black, wiped now and then, dust along the frame."""
    dusty = np.clip(.05+.30*s.scan('dust', 1.1)+.25*s.scan('streaks', .8, 2.)+.7*(1-s.near), 0, .6)
    s.base = mix(s.base, colour_of(.115, .100, .078), dusty*.45)
    s.rough = np.clip(s.rough+.45*dusty, 0, 1)


def prism(s):
    """Coated glass of periscopes and sights, red and violet against lasers."""
    c = np.where((s.dice > .5)[:, None], colour_of(.055, .010, .016), colour_of(.030, .012, .050))
    dusty = np.clip(.12+.6*s.scan('dust', .4)+.3*(1-s.near), 0, .7)
    s.base, s.rough = mix(c, colour_of(.18, .15, .11), dusty*.55), np.clip(.08+.6*dusty, 0, 1)


def bags(s):
    """Rucksacks and rolled covers in several greens and tans."""
    s.base = s.base*np.where((s.dice > .62)[:, None], colour_of(2.1, 1.75, 1.5), 1)*(.75+.5*((s.dice*7) % 1))[:, None]
    cloth(s)
    s.height += .010*s.cloud(.22, 12)
    s.base = s.base*(.86+.14*np.clip(s.cloud(.22, 12), -1, 1))[:, None]


def scale_tyre(s):
    """What is left of a tyre: wires and white ash."""
    fine = s.scan('flakes', .3)
    s.base = mix(colour_of(.05, .038, .032), ASH*.85, smooth(fine+.4*s.cloud(.3, 2)+.35*s.up, .3, .9))
    s.rough[:] = .96
    s.height += (fine-.3)*.008


KINDS.update(armour=armour, camouflage=camouflage, **{'burnt steel': burnt_steel}, charred=charred, track=track,
             pad=pad,
             tyre=tyre, sidewall=sidewall, grille=grille, perforated=perforated, array=array, pane=pane, prism=prism,
             bags=bags, **{'burnt tyre': scale_tyre})


# -- stencils, in millimetres -----------------------------------------------------------------

def pictures():
    black, white = '#1d1c19', '#b9b4a2'
    word = lambda w, h, t, size, fill: (w, h, text(t, w/2, h*.5+size*.36, size, fill))
    star = ' '.join(f"{500+r*np.sin(k*np.pi/5):.0f},{500-r*np.cos(k*np.pi/5):.0f}" for k in range(10)
                    for r in [480 if k % 2 == 0 else 183])
    bolts = lambda w, h, n, m: ''.join(f"<circle cx='{w*(i+.5)/n:.0f}' cy='{h*(j+.5)/m:.0f}' r='13' "
                                       "fill='#000' fill-opacity='.75'/>"
                                       for i in range(n) for j in range(m) if i in (0, n-1) or j in (0, m-1))
    seams = lambda w, h, *lines: (w, h, ''.join(
        f"<path d='{d}' fill='none' stroke='#000' stroke-width='9' stroke-opacity='.8'/>" for d in lines))
    chevron = lambda way: (420, 620, f"<path d='{way}' fill='none' stroke='{black}' stroke-width='70'/>")
    return {
        'star black': (1000, 1000, f"<polygon points='{star}' fill='{black}'/>"),
        'chevron': chevron('M330 50 L90 310 L330 570'), 'chevron up': chevron('M40 480 L210 150 L380 480'),
        'unit abrams': word(1300, 130, '3Δ 1-12 CAV', 120, black), 'bumper abrams': word(700, 130, 'C-21', 120, black),
        'unit bradley': word(1300, 130, '3Δ 2-8 INF', 120, black), 'bumper bradley': word(700, 130, 'B-13', 120, black),
        'unit paladin': word(1300, 130, '4F 3-16 FA', 120, white), 'bumper paladin': word(700, 130, 'A-24', 120, white),
        'gun number': (900, 520, f"<rect width='900' height='520' fill='#8d8564'/>{text('A24', 450, 390, 380, black)}"),
        'unit humvee': word(700, 90, '3Δ 1-12 CAV', 84, black), 'bumper humvee': word(400, 90, 'HQ-7', 84, black),
        'unit truck': word(700, 90, '64 BSB', 84, white), 'bumper truck': word(400, 90, 'D-318', 84, white),
        'unit avenger': word(700, 90, '5-52 ADA', 84, white), 'bumper avenger': word(400, 90, 'A-31', 84, white),
        'unit patriot': word(900, 110, '1-43 ADA', 100, black), 'bumper patriot': word(500, 110, 'LS-4', 100, black),
        'round': (900, 340, f"{text('GUIDED MISSILE', 450, 130, 92, black)}{text('NO STEP', 450, 290, 92, black)}"),
        'explosive': (320, 320,
                      f"<path d='M160 8 L312 160 L160 312 L8 160 z' fill='#b4581d'/>{text('1.1', 160, 200, 100)}"),
        'no step': word(420, 80, 'NO STEP', 76, black), 'pressure': word(420, 80, 'T.P. 55', 76, black),
        'bolts 8 2': (1000, 400, bolts(1000, 400, 8, 3)), 'bolts 5 5': (1000, 1000, bolts(1000, 1000, 6, 6)),
        'bolts round': (1000, 1000, ''.join(
            f"<circle cx='{500+450*np.cos(k*np.pi/9):.0f}' cy='{500+450*np.sin(k*np.pi/9):.0f}' r='16'/>"
            for k in range(18))),
        'door': seams(1000, 1000, 'M30 60 Q30 30 60 30 H940 Q970 30 970 60 V940 Q970 970 940 970 H60 Q30 970 30 940 z'),
        'lids': seams(2000, 1000, 'M30 30 H1970 V970 H30 z', 'M1000 30 V970', 'M30 500 H1970'),
        'plates': seams(3000, 1000, 'M750 0 V1000', 'M1500 0 V1000', 'M2250 0 V1000', 'M0 500 H3000'),
    }

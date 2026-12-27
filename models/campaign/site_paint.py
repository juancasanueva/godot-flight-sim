"""Paints the sheets of the campaign models from what Cycles measured: every kind of surface has a function of its own
here, then dirt, soot and dust go over all of them. Colours in here are linear, lengths are metres.

Scans, all CC0 from ambientCG at 1K: those of vehicles_surface.py, and COLOURS (with their relief) below.
"""
import json
import subprocess

import bpy
import numpy as np

import vehicles_art
import vehicles_surface as surface
from vehicles_surface import fill, smooth, srgb, write

COLOURS = {
    'stained': 'Concrete036', 'boards': 'Concrete041A', 'coarse': 'Concrete044D', 'rock': 'Rock030',
           'dirt': 'Ground103', 'debris': 'Ground110',
    'moss': 'Ground037', 'grass': 'Grass004', 'gravel': 'Gravel023', 'streaky': 'Rust009', 'flaky': 'Metal064',
           'planks': 'Planks012',
}
SOOT = np.array([.012, .0115, .011], np.float32)
ASH = np.array([.34, .325, .30], np.float32)


def mix(a, b, t):
    """From a to b; either may be a single colour while t has a value for every texel."""
    a, b, t = np.asarray(a, np.float32), np.asarray(b, np.float32), np.asarray(t, np.float32)
    colour = 2 in (a.ndim, b.ndim) or (a.shape or b.shape) == (3,)
    return a+(b-a)*(t[:, None] if colour and t.ndim == 1 else t)


def colour_of(*rgb):
    return np.array(rgb, np.float32)


def scans_of(folder):
    out = {k: surface.Scan(next(folder.glob(f'*/{f}'))) for k, f in surface.SCANS.items()}
    for key, name in COLOURS.items():
        out[key+' relief'] = surface.Scan(next(folder.glob(f'*/{name}_1K-JPG_Displacement.jpg')))
        image = surface.Scan(next(folder.glob(f'*/{name}_1K-JPG_Color.jpg')), wrap=False)
        image.wrap = True
        image.levels = [np.where(px[..., :3] <= .04045, px[..., :3]/12.92,
                                 ((px[..., :3]+.055)/1.055)**2.4).astype(np.float32) for px in image.levels[:1]]
        while min(image.levels[-1].shape[:2]) >= 8:
            px = image.levels[-1]
            h, w = px.shape[0]//2*2, px.shape[1]//2*2
            image.levels.append((px[:h:2, :w:2]+px[1:h:2, :w:2]+px[:h:2, 1:w:2]+px[1:h:2, 1:w:2])/4)
        image.mean = image.levels[-1].mean((0, 1))
        out[key] = image
    return out


class Spots:
    """Texels of one kind: places, directions, depths."""

    def __init__(self, sheet, here, scans, table):
        self.scans, self.here, self.size = scans, here, sheet['size']
        for key in ('p', 'n', 'near', 'far', 'edge', 'part', 'node', 'finish', 'dice', 'shift', 'texel', 'flat'):
            setattr(self, key, sheet[key][here] if key in sheet else None)
        self.up, self.down = np.clip(self.n[:, 2], 0, 1), np.clip(-self.n[:, 2], 0, 1)
        self.side = 1-np.abs(self.n[:, 2])
        weight = np.abs(self.n)**5
        self.weight = weight/weight.sum(1, keepdims=True)
        self.base = np.array([t[0] for t in table], np.float32)[self.finish]
        self.rough = np.array([t[1] for t in table], np.float32)[self.finish]
        self.metal = np.array([t[2] for t in table], np.float32)[self.finish]
        self.wear = np.array([t[4] for t in table], np.float32)[self.finish]
        self.height = np.zeros(len(self.p), np.float32)
        self.kept = {}

    def scan(self, key, wide, tall=None, own=True, turn=False):
        """A scan projected along the axes, wide metres to the picture, tall along the height."""
        tall = tall or wide
        first = self.scans[key].levels[0]
        out = np.zeros((len(self.p),)+(first.shape[2:] if first.shape[2] > 1 else ()), np.float32)
        p = self.p+(self.shift*wide if own else 0)
        for axis, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))):
            here = np.flatnonzero(self.weight[:, axis] > .06)
            if not len(here):
                continue
            if turn:
                a, b = b, a
            long = tall if b == 2 else wide
            got = self.scans[key].at(p[here, a]/wide, p[here, b]/long, self.size/wide)
            if out.ndim == 1:
                out[here] += got[:, 0]*self.weight[here, axis]
            else:
                out[here] += got*self.weight[here, axis][:, None]
        return out

    def tone(self, key, wide, **more):
        """Only what a colour scan changes: 1 is its mean."""
        return self.scan(key, wide, **more)/self.scans[key].mean

    def cloud(self, wide, seed=0):
        """Soft noise in space, around 0 with a spread of about 1."""
        if (wide, seed) in self.kept:
            return self.kept[wide, seed]
        rng, out = np.random.default_rng(seed+100), np.zeros(len(self.p), np.float32)
        for octave in range(3):
            for _ in range(5):
                k = rng.normal(size=3)
                k *= 2**octave/wide*2*np.pi/np.linalg.norm(k)*rng.uniform(.7, 1.3)
                out += np.sin(self.p@k.astype(np.float32)+np.float32(rng.uniform(0, 6.3)))*np.float32(.63/2**octave)
        self.kept[wide, seed] = out*np.float32(.6)
        return self.kept[wide, seed]

    def runs(self, wide=1.6, seed=0):
        """Traces of water that ran down, 0 to 1, on walls and slopes alike."""
        steep = np.abs(self.n[:, 0]) > np.abs(self.n[:, 1])
        a, out = np.where(steep, self.p[:, 1], self.p[:, 0])+seed*3.1, np.where(steep, self.p[:, 0], self.p[:, 1])
        down = self.p[:, 2]-np.abs(out)*(self.up > .12)
        take = lambda w, h: self.scans['streaks'].at(a/w, down/h, self.size/w)[:, 0]
        return np.clip(take(wide, wide*3.6)*1.3+take(wide*.43, wide*2.4)*.8-.12+.10*self.cloud(3., seed+40), 0,
                       1)*smooth(1-self.up, .015, .3)*(self.down < .5)

    def across(self):
        """The coordinate that runs along a wall."""
        return np.where(np.abs(self.n[:, 1]) > np.abs(self.n[:, 0]), self.p[:, 0], self.p[:, 1])


def joint(x, gap, wide):
    """1 in the joints of a row of plates."""
    return smooth(np.abs((x/gap) % 1-.5), .5-wide/gap, .5-wide/gap*.3)


def dice_of(*cells):
    """A steady random number for every plate of a pattern."""
    h = np.zeros(len(cells[0]))
    for i, c in enumerate(cells):
        h = h+np.floor(c)*(12.9898, 78.233, 37.719)[i]
    return ((np.sin(h)*43758.5453) % 1).astype(np.float32)


# -- kinds of surface -------------------------------------------------------------------------
# Each gets the texels and changes base, rough, metal and height; soot and dirt come later.

def concrete(s):
    big = s.tone('stained', 6.).mean(1)
    fine = s.tone('coarse', 2.3)
    boards = s.tone('boards', 3.6).mean(1)
    wall = s.side > .55
    c = s.base*(.62+.38*big[:, None])*(.35+.65*fine)*np.where(wall, .5+.5*boards, 1)[:, None]
    c *= (1+.07*np.clip(s.cloud(5., 1), -1.4, 1.4)+.12*(s.dice-.5))[:, None]
    # Formwork: joints every 1.2 by 2.4 metres; a vault is cast in strips.
    across, formed = s.across(), (s.wear > .5)
    vault = (s.up > .12)*(np.abs(s.n[:, 0]) > .10)*formed
    lines = np.maximum(joint(across, 2.4, .03), joint(s.p[:, 2]+.3, 1.2, .024))*wall*formed
    lines = np.maximum(lines, joint(s.p[:, 1]+.35, 3.2, .05)*vault)
    plate = np.where(vault > 0, dice_of((s.p[:, 1]+.35)/3.2, s.n[:, 0] > 0),
                     dice_of(across/2.4, (s.p[:, 2]+.3)/1.2, s.n[:, 0]*2))
    c *= (1+.13*(plate-.5)*np.maximum(wall, vault))[:, None]*(1-.42*lines)[:, None]
    run = s.runs(2.1)
    c = mix(c, c*colour_of(.40, .37, .33), np.clip(run*1.35-.08, 0, .85))
    lime = smooth(s.scan('streaks', 2.7, 9.), .42, .75)*s.side
    c = mix(c, np.full_like(c, .42), lime*.25)
    crack = smooth(s.scan('hairs', 5.), .45, .8)
    c *= (1-.35*crack)[:, None]
    growth = np.clip(np.exp(-np.clip(s.p[:, 2], 0, None)/.45)*.7+.35*s.cloud(2.2, 3)-.15, 0, .7)*s.side
    c = mix(c, c*colour_of(.52, .50, .36), growth)
    flat = smooth(s.up, .8, .97)
    pool = smooth(s.cloud(3.1, 5)+1.4*(big-1), -.2, 1.3)
    c = mix(c, c*colour_of(.66, .64, .60), flat*pool) # Water stands on roofs.
    chip = s.edge*smooth(s.scan('coarse relief', 1.7)+.25*s.cloud(.7, 6), .35, .75)
    s.base = mix(c, colour_of(.36, .335, .29)*fine, chip*.65)
    s.rough = np.clip(s.rough+.08*(fine[:, 0]-1)+.05*run, .55, 1)
    s.height += (s.scan('coarse relief', 2.3)-.5)*.006-lines*.014-crack*.002-chip*.02*s.scan('rock relief', .8)


def broken(s):
    """The inside of concrete, where it broke."""
    rock = s.tone('rock', 1.3)
    bits = s.tone('debris', .9)
    c = colour_of(.33, .31, .275)*(.35+.65*rock)*(.55+.45*bits)
    c *= (1+.16*np.clip(s.cloud(.8, 2), -1.4, 1.4)+.16*(s.dice-.5))[:, None]
    s.base = mix(c, colour_of(.46, .44, .40), np.clip(s.edge*.8, 0, .6))*s.base
    s.rough[:] = .95
    s.height += (s.scan('rock relief', 1.3)-.5)*.05+(s.scan('debris relief', .9)-.5)*.015


def sheet_steel(s):
    """Corrugated sheet, painted once: ribs, overlapping sheets with screws, chalky paint and rust that runs."""
    roof = s.up > .35
    x = np.where(roof, s.p[:, 1], s.across())
    along = np.where(roof, s.p[:, 0], s.p[:, 2])
    gap = .30
    t = np.abs((x/gap) % 1-.5)*2
    s.height += smooth(t, .42, .72)*.035
    sheet, course = x/.9, along/3.4+.37
    lap = np.maximum(joint(x, .9, .02), joint(along+.37*3.4, 3.4, .03))
    own = dice_of(sheet, course, s.n[:, 0]*2)
    c = s.base*(1+.24*(own-.5)+.07*np.clip(s.cloud(6., 1), -1.4, 1.4))[:, None]
    c = np.where((own > .955)[:, None], c*.55+.16, c) # A few sheets are new.
    grey = c.mean(1, keepdims=True)
    c = mix(c, grey*.5+c*.5+.03, .35*s.up+.15)
    c *= (1-.42*lap-.18*smooth(-t, -.4, -.1))[:, None]
    foot = np.exp(-(((along/3.4+.37) % 1)*3.4)/.7)
    old = smooth(own, .35, 1)
    rust = smooth(s.scan('streaks', 1.4, 5., own=False)*.8+.35*foot*old+.30*s.cloud(4.2, 7)+.25*lap+.22*
                  s.scan('flakes', 2.)+.16*s.wear, .62, 1.02)
    bad = np.clip(rust*s.wear, 0, 1)
    c = mix(c, s.scan('streaky', 2.2)*colour_of(.52, .42, .36), bad*.92)
    c = mix(c, c*colour_of(.50, .45, .40), np.clip(s.runs(1.1, 3)*1.1, 0, .75))
    s.base, s.metal = c, s.metal*(1-bad)
    s.rough = mix(s.rough, .86, bad)+.08*(s.scan('smear', 1.8)-.25)


def paint(s):
    """Painted steel of buildings and gear: chips on edges, rust below them, chalk above."""
    chips = .6*s.scan('chips', 1.7)+.4*s.scan('chips', .7, turn=True)
    want = s.wear*(.72+.28*np.clip(s.cloud(.9, 1), -1, 1))
    bare = s.edge*(.55+.6*want)*(.70+.7*chips)+chips*(.62+.62*want)
    prime, steel = smooth(bare, .74, .84), smooth(bare, .88, .98)
    c = s.base*(1+.14*(s.dice-.5)+.05*np.clip(s.cloud(1.6, 2), -1.5, 1.5))[:, None]
    grey = c.mean(1, keepdims=True)
    c = mix(c, grey*.4+c*.62+.022, .45*s.up+.12)
    rusty = s.scan('streaky', 1.1)
    drips = smooth(s.scan('streaks', .8, 2.6)+.30*s.cloud(1.3, 4)+.25*s.edge, .62, 1.)*np.minimum(s.wear, 1)*s.side
    c = mix(c, rusty*colour_of(.50, .40, .34), np.maximum(prime*.8, drips*.75))
    c = mix(c, mix(rusty*colour_of(.42, .33, .28), np.full_like(c, .20), .35), steel)
    s.base, s.rough = c, mix(s.rough+.10*s.up+.10*(s.scan('smear', .9)-.25), .85, np.maximum(prime, drips*.8))
    s.metal = s.metal*(1-prime)
    s.height += -prime*.0012-steel*.0008+.0012*s.cloud(.5, 8)


def drum(s):
    paint(s)
    z = s.p[:, 2] % .89
    s.height += (np.exp(-((z-.42)/.018)**2)+np.exp(-((z-.72)/.018)**2))*.016*s.side


def zinc(s):
    raw = s.scan('metal', .7)
    c = s.base*(.70+.75*raw)[:, None]*(1+.18*(s.dice-.5))[:, None]
    rust = smooth(s.scan('streaks', .9, 2.8)*.9+.3*s.cloud(1.1, 3)+.3*(1-s.near)+.25*s.scan('flakes', .9), .55,
                  .95)*np.minimum(1, s.wear)
    s.base = mix(c, s.scan('streaky', 1.2)*colour_of(.42, .33, .28), rust*.9)
    s.metal, s.rough = s.metal*(1-rust*.9), mix(s.rough+.25*(raw-.35), .85, rust)


def rust(s):
    c = s.scan('streaky', .9)*colour_of(.33, .26, .225)
    dark = smooth(s.scan('flakes', .8)*.5+.35*s.cloud(.5, 2), -.2, .5)
    s.base = mix(c, colour_of(.05, .034, .026), dark*.6)*s.base
    s.rough[:] = .9
    s.height += (s.scan('streaky relief', .9)-.5)*.004


def burnt(s):
    """Steel after a fire: black scale, then dull red rust that spreads from the bare places, grey ash on top."""
    fine = s.scan('flakes', .9)+.55*s.scan('dust', .6)+.35*(s.scan('metal', .8)-.2)
    zone = .5+.30*s.cloud(3.6, 1)+.10*s.cloud(.7, 6)+.45*(s.dice-.5)+.15*s.up
    old = smooth(zone+.55*(fine-.3), .30, .95)
    red = s.scan('streaky', .9)*colour_of(.30, .215, .18)
    brown = mix(red, colour_of(.105, .080, .064), .45+.2*np.clip(s.cloud(.9, 7), -1, 1))
    c = mix(colour_of(.036, .033, .031)*(.7+.9*s.scan('metal', .8))[:, None], brown, old*.88)
    c = mix(c, c*colour_of(.45, .42, .40), np.clip(s.runs(1.2, 8), 0, .7))
    ash = smooth(.55*s.up+.8*s.scan('dust', .55)+.16*s.cloud(1.4, 2)-.3*s.down+.35*(s.dice-.5), .72, 1.25)
    c = mix(c, ASH*.8*(.5+.6*fine)[:, None], ash*.7)
    s.base, s.metal = c*s.base, s.metal*(1-.8*old)*(1-ash)
    s.rough = np.clip(.70+.22*old+.3*ash, 0, .97)
    s.height += (s.scan('streaky relief', 1.)-.5)*.003+(fine-.3)*.002


def burnt_sheet(s):
    burnt(s)
    x = np.where(s.up > .35, s.p[:, 1], s.across())
    t = np.abs((x/.30) % 1-.5)*2
    s.height += smooth(t, .42, .72)*.035
    s.base = s.base*(1-.35*smooth(-t, -.45, -.1)-.4*joint(x, .9, .02))[:, None]


def plates(s):
    """The wall of a tank: courses of welded plates under old paint."""
    paint(s)
    a = np.arctan2(s.p[:, 1], s.p[:, 0])*9
    z = s.p[:, 2]
    course = np.floor(z/2.)
    weld = np.maximum(joint(z, 2., .035), joint(a+course*2.6, 7.07, .035))*(s.side > .5)
    own = dice_of(a/7.07+course*.37, course)
    s.base = s.base*(1+.13*(own-.5))[:, None]*(1-.25*weld)[:, None]
    s.height += weld*.008+.006*s.cloud(2.2, 9)*(1-weld)
    run = s.runs(1.5, 2)
    s.base = mix(s.base, colour_of(.17, .11, .07)*(.6+.8*s.scan('streaks', 1.5, 6.))[:, None],
                 np.clip(run*.9-.10, 0, .6))


def scorched(s):
    """Concrete in a fire: soot, thickest above, scaled off in places to pale pink."""
    concrete(s)
    fine = s.scan('dust', 1.6)+.5*s.scan('flakes', 1.1)
    soot = .40+.20*s.cloud(6., 11)+.06*s.cloud(1.2, 14)+.25*np.clip(fine-.3, -.4, .6)+.20*s.runs(2.4, 5)+.12*(s.dice-.5)
    s.base = mix(s.base, SOOT*1.8, np.clip(soot, 0, .86))
    spall = smooth(s.cloud(1.1, 12)*.5+.9*s.scan('rock relief', 2.4), 1.0, 1.22)
    s.base = mix(s.base, colour_of(.30, .25, .21)*s.tone('rock', 1.1), spall*.7)
    s.height -= spall*.02*(.5+s.scan('rock relief', 1.1))
    s.base = mix(s.base, ASH*.8, smooth(s.up*.7+fine*.6, 1.0, 1.6)*.45)


def turf(s):
    """Rough grass, dry in places, with the earth showing on the steep parts."""
    c = .5*s.scan('grass', 2.4)+.5*s.scan('moss', 3.7)*colour_of(.62, .60, .55)
    c = mix(c, c.mean(1, keepdims=True)*colour_of(1.02, 1., .74), .45)*s.base
    c = mix(c, colour_of(.175, .145, .078)*s.tone('grass', 1.7), smooth(s.cloud(3.8, 1)+.5*s.cloud(.8, 2), .0, 1.8)*.65)
    bare = smooth(s.scan('dirt relief', 2.2)+.22*s.cloud(1.7, 3)+.35*s.scan('dust', 1.)+.45*s.side-.3*(s.near-.8), .95,
                  1.35)
    s.base, s.rough[:] = mix(c, s.scan('dirt', 2.2)*.70, bare*.85), .96
    s.height += (s.scan('grass relief', 1.4)-.5)*.07+(s.scan('moss relief', 3.7)-.5)*.05


def ground(key, wide, relief, other=None):
    def paint_(s):
        c = s.scan(key, wide)*(1-.35)+.35*s.scan(key, wide*2.7)
        c = c*s.base*(1+.22*np.clip(s.cloud(3.2, 1), -1.4, 1.4))[:, None]
        if other:
            t = smooth(s.cloud(2.4, 2)+.6*s.scan(other+' relief', wide*1.3)-.8*(1-s.near)+1.1*s.side, .55, 1.15)
            c = mix(c, s.scan(other, wide*.8)*.75, t*.6)
            s.height += t*(s.scan(other+' relief', wide*.8)-.5)*relief
        s.base = c
        s.rough[:] = .96
        s.height += (s.scan(key+' relief', wide)-.5)*relief
    return paint_


def crater(s):
    """Soil thrown over concrete: black and wet in the middle, powdered concrete outside."""
    r = np.hypot(s.p[:, 0], s.p[:, 1])/np.where(s.wear > .5, 7., 4.)
    a = np.arctan2(s.p[:, 1], s.p[:, 0])
    rays = np.sin(a*5+1.3)*.4+np.sin(a*11+.4)*.35+np.sin(a*23)*.25
    r = r+.07*rays+.05*s.cloud(1.2, 1)
    soil = s.scan('dirt', 2.2)*.8+.2*s.scan('debris', 1.4)
    outer = np.where((s.wear > .5)[:, None], s.scan('debris', 1.7)*1.05+.03, s.scan('dirt', 3.)*.9)
    c = mix(soil*colour_of(.80, .74, .68), outer, smooth(r, .40, .80))
    c = mix(soil*.16, c, smooth(r, .13, .42)[:, None]*np.ones(3, np.float32))
    c = mix(c, SOOT, smooth(.45+.35*rays-r+.18*s.cloud(.9, 3), .10, .55)*.72)
    s.base, s.rough = c*s.base, np.full_like(s.rough, .96)
    s.height += (s.scan('dirt relief', 2.2)-.5)*.05+(s.scan('debris relief', 1.4)-.5)*.05


def cloth(s):
    weave = s.scan('cloth', .5)
    folds = s.cloud(.8, 1)+.7*s.cloud(.35, 2)
    c = s.base*(.80+.45*weave)[:, None]*(1+.13*np.clip(s.cloud(2.2, 3), -1.4,
                                                       1.4)+.12*(s.dice-.5)+.05*np.clip(folds, -1, 1))[:, None]
    seam = joint(np.where(s.side > .5, s.across(), s.p[:, 1]), 1.55, .02)
    c = mix(c, c.mean(1, keepdims=True)*.6+c*.5+.02, .5*s.up) # The sun bleaches it on top.
    stain = smooth(s.cloud(1.1, 4)+.8*s.scan('dust', 1.6), .5, 1.2)
    c = mix(c, c*colour_of(.55, .50, .42), np.maximum(stain*.5, np.clip(s.runs(1.2, 5), 0, .7)*.6))
    s.base, s.rough = c*(1-.25*seam)[:, None], np.clip(s.rough+.05*weave, 0, 1)
    s.height += folds*.012+(weave-.5)*.002+seam*.004


def sandbags(s):
    """Courses of filled bags, laid like bricks."""
    high, long = .20, .60
    x, z = s.across(), s.p[:, 2]+.02*s.cloud(1.5, 1)
    flat = s.up > .75
    a = np.where(flat, s.p[:, 0], x)/long
    b = np.where(flat, s.p[:, 1]/.30, z/high)
    a = a+.5*(np.floor(b) % 2)+.08*np.sin(np.floor(b)*3.7)
    u, w = np.abs((a % 1)-.5)*2, np.abs((b % 1)-.5)*2
    body = np.sqrt(np.clip(1-u**5, 0, 1))*np.sqrt(np.clip(1-w**3, 0, 1))
    own = dice_of(a, b, s.n[:, 0]*2)
    weave = s.scan('cloth', .35)
    c = s.base*(1+.42*(own-.5))[:, None]*(.8+.4*weave)[:, None]*(.22+.78*smooth(body, .05, .75))[:, None]
    c = mix(c, s.tone('dirt', 1.5)*s.base*.7, smooth(s.cloud(1.2, 2)+.5*s.up, .5, 1.3)*.6)
    s.base, s.rough[:] = c, .95
    s.height += body*.09+(weave-.5)*.003


def gabion(s):
    """Baskets of welded wire, lined with cloth and filled with earth."""
    x, z = s.across(), s.p[:, 2]
    flat = s.up > .6
    cloth(s)
    grid = np.maximum(joint(np.where(flat, s.p[:, 0], x), .10, .011),
                      joint(np.where(flat, s.p[:, 1], z), .10, .011))*~flat
    bulge = np.sin(x/.10*np.pi)**2*np.sin(z/.10*np.pi)**2*~flat
    s.base = mix(s.base*(1-.22*(1-bulge))[:, None], colour_of(.30, .29, .27), grid*.75)
    low = smooth(.5-s.p[:, 2]+.3*s.cloud(1.3, 9), 0, .6)
    s.base = mix(s.base, s.tone('dirt', 1.5)*colour_of(.21, .165, .115),
                 np.maximum(low*.55, smooth(s.cloud(.9, 5), .4, 1.2)*.4))
    s.height += bulge*.012+grid*.006


def net(s):
    """Camouflage net: leaves of cloth in patches, dark holes between them."""
    leaf = s.scan('flaky relief', .9)+.35*s.scan('flakes', .5)+.12*s.cloud(.35, 6)
    hole = smooth(-leaf, -.42, -.26)
    zone, zone2 = s.cloud(2.6, 1), s.cloud(1.9, 2)
    c = np.where((zone > .15)[:, None], colour_of(.058, .066, .036), colour_of(.110, .098, .058))
    c = np.where((zone2 > .75)[:, None], colour_of(.075, .050, .028), c)
    c = c*s.base*(.62+.9*leaf)[:, None]
    s.base, s.rough[:] = mix(c, colour_of(.012, .013, .010), hole*.88), .95
    s.height += leaf*.05


def glass(s):
    """Dark panes: the sheet has no transparency, and by day a cabin looks black from outside."""
    dusty = np.clip(.10+.5*s.scan('dust', 1.1)+.45*s.scan('streaks', .8, 2.)+.5*(1-s.near), 0, .7)
    s.base = mix(s.base, colour_of(.16, .15, .13), dusty*.5)
    s.rough = np.clip(s.rough+.5*dusty, 0, 1)


def rubber(s):
    grain = s.scan('rubber', .4)
    c = s.base*(1+.5*np.clip(.3+.5*s.cloud(.4, 1), 0, 1))[:, None]*(.85+.3*grain)[:, None]
    s.base = mix(c, colour_of(.075, .066, .054), np.clip(.15+.7*(1-s.near)+.3*s.scan('dust', .7)+.15*s.cloud(.6, 2), 0,
                                                         .75)*np.minimum(s.wear, 1))
    s.height += (grain-.5)*.001


def wood(s):
    """Sawn boards of about 14 cm."""
    x, z = s.across(), np.where(s.up > .6, s.p[:, 0], s.p[:, 2])
    gap = joint(z, .145, .010)
    own = dice_of(z/.145, x/2.1, s.dice*50)
    c = s.tone('planks', 1.6)*s.base*(1+.45*(own-.5))[:, None]
    c = mix(c, c.mean(1, keepdims=True)*np.ones(3, np.float32), .45)
    s.base = c*(1-.75*gap)[:, None]
    s.height += -gap*.012+(s.scan('planks relief', 1.6)-.5)*.004


def charcoal(s):
    grain = s.scan('planks relief', 1.1)
    c = colour_of(.020, .019, .018)*(.6+1.1*grain)[:, None]
    ash = smooth(s.cloud(.8, 2)+.9*s.up+.6*s.scan('dust', .7)+.8*(s.dice-.5), .75, 1.5)
    s.base, s.rough[:] = mix(c, ASH*.9, ash*.8)*s.base, .97
    s.height += (grain-.5)*.012


def ash(s):
    """What a fire leaves on the ground: black crumbs, grey powder, trodden out toward the edge."""
    fine = s.scan('debris', 1.5)
    t = np.clip(.40+.16*s.cloud(2.2, 1)+.7*(s.scan('dust', 1.1)-.22)+.5*(s.scan('debris relief', 1.5)-.5), 0, 1)
    c = mix(SOOT*2., ASH*.62, smooth(t, .30, .95))*(.55+.45*fine/s.scans['debris'].mean)
    rim = smooth(.13-s.p[:, 2]+.035*s.cloud(.7, 4), .0, .12)
    s.base, s.rough[:] = mix(c, s.scan('dirt', 2.1)*.42, rim*.85)*s.base, .97
    s.height += (s.scan('debris relief', 1.5)-.5)*.05


def dust(s):
    """Powdered and crumbled concrete."""
    c = s.tone('debris', 1.6)*colour_of(.235, .22, .195)*(.8+.2*s.tone('rock', 2.1))
    s.base = c*(1+.14*np.clip(s.cloud(1.8, 1), -1.4, 1.4))[:, None]*s.base
    s.rough[:] = .97
    s.height += (s.scan('debris relief', 1.6)-.5)*.06


def plain(s):
    s.base = s.base*(1+.12*(s.dice-.5)+.06*np.clip(s.cloud(.7, 1), -1.4, 1.4))[:, None]
    s.rough = np.clip(s.rough+.12*(s.scan('smear', .8)-.25), .04, 1)


KINDS = dict(plates=plates, **{'burnt sheet': burnt_sheet}, concrete=concrete, broken=broken, sheet=sheet_steel,
             paint=paint, drum=drum, zinc=zinc, rust=rust, burnt=burnt, scorched=scorched,
             soil=ground('dirt', 2.6, .05, 'debris'), grass=ground('grass', 2.1, .06, 'dirt'), turf=turf, dust=dust,
             gravel=ground('gravel', 1.7, .05, 'dirt'), crater=crater, cloth=cloth, sandbags=sandbags, gabion=gabion,
             net=net, glass=glass,
             rubber=rubber, wood=wood, charcoal=charcoal, ash=ash, plain=plain)


# -- the whole sheet --------------------------------------------------------------------------

def pattern_art(sheet, text, colour, rough, height, pictures, work, finishes):
    """Letters, signs and stripes on the paint; they flake and get dirty with it."""
    files, cache = vehicles_art.draw(dict.fromkeys(a['picture'] for a in text['art']), work, 900, pictures), {}
    done = set()
    for k, a in enumerate(text['art']):
        at, right, up = (np.array(a[i], np.float32) for i in ('at', 'right', 'up'))
        out = np.cross(right, up)
        here = np.flatnonzero(sheet['node'] == text['nodes'].index(a['node']))
        q = sheet['p'][here]-at
        u, v, w = q@right/a['size'][0]+.5, q@up/a['size'][1]+.5, q@out
        ok = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (np.abs(w) < a['depth']) & (sheet['n'][here]@out > .45)
        if a.get('only'):
            ok &= np.isin(sheet['finish'][here], [finishes.index(f) for f in np.atleast_1d(a['only'])])
        here, u, v = here[ok], u[ok], v[ok]
        if not len(here):
            continue
        done.add(k)
        picture = cache.setdefault(a['picture'], surface.Scan(files[a['picture']], wrap=False, alpha=True))
        got = picture.at(u, v, float(np.median(sheet['texel'][here]))/max(a['size'])*.8)
        alpha = got[:, 3]*a.get('strength', .85)
        ink = got[:, :3]/np.maximum(got[:, 3], 1e-3)[:, None]
        shade = np.clip(colour[here].mean(1)/max(float(np.median(colour[here].mean(1))), 1e-3), .5, 1.3)
        alpha = alpha*smooth(shade, .45, .75)
        colour[here] = mix(colour[here], ink*shade[:, None]*.92+.004, alpha)
        height[here] += alpha*a.get('relief', 0)
        rough[here] = mix(rough[here], .6, alpha*.5)
    return done


def weather(s, dirt, dust, soot, grease):
    """The last coats, the same for everything: soil in the corners and at the foot, soot, dust that settles."""
    corner, deep = smooth(1-s.near, .12, .65), smooth(1-s.far, .4, .95)
    foot = np.exp(-np.clip(s.p[:, 2]-.08, 0, None)/.42)
    spray = smooth(s.scan('dust', 1.5)+.35*s.scan('streaks', 1.3, 3.), .15, .8)
    film = np.clip(dirt*(.62*corner*(.6+.6*spray)+.26*deep+foot*(.28+.62*spray)), 0, .85)
    s.base = mix(s.base, mix(colour_of(.040, .033, .026), dust, np.clip(.25+.75*foot+.3*spray-.3*corner, 0, 1)), film)
    settled = np.clip(dirt*s.up*(.13+.36*smooth(s.scan('dust', 1.9), .08,
                                                .6)+.22*corner+.10*np.clip(s.cloud(1.4, 21), -1, 1)), 0, .62)
    s.base = mix(s.base, dust*1.25, settled)
    dull = np.maximum(film, settled)
    s.rough, s.metal = mix(s.rough, .92, dull*.9), s.metal*(1-dull*.9)
    wet = smooth(grease+.3*(s.scan('smear', .5)-.2)+.12*s.cloud(.3, 22), .40, .85)*(grease > 0)
    s.base = mix(s.base, colour_of(.018, .014, .010), wet*.8)
    s.rough = mix(s.rough, .45, wet*.7)
    black = np.clip(soot*(1.15+.5*s.scan('streaks', 1.7, 5.))-.18+.16*s.cloud(1.1, 23), 0, .96)*(soot > 0)
    s.base, s.rough, s.metal = mix(s.base, SOOT, black), mix(s.rough, .96, black), s.metal*(1-black)


def look(family, out, work, scans, side, tiles, finishes, pictures, dust=(.205, .175, .135), shade=None):
    """Tile by tile, so that memory stays small; the relief is joined at the end, for its slopes cross the tiles."""
    whole = {k: np.zeros((side, side)+c, t) for k, c, t in (('colour', (3,), np.float16), ('orm', (3,), np.float16),
                                                            ('bend', (2,), np.float16),
                                                           ('height', (), np.float32), ('texel', (), np.float32),
                                                            ('used', (), bool))}
    cover(whole, family, work, scans_of(scans), side, tiles, finishes, pictures, colour_of(*dust), shade or {})
    used = whole['used']
    for ending, quality in (('', 92), ('_orm', 88), ('_normal', 93)): # One after the other, for the memory.
        image = slopes(whole, used) if ending == '_normal' else whole.pop(ending[1:] or 'colour')
        write(out/f'{family}{ending}.webp', filled(image, used), quality)


def cover(whole, family, work, scans, side, tiles, finishes, pictures, dust, shade):
    names, table = list(finishes), list(finishes.values())
    kinds, part = [t[3] for t in table], side//tiles
    text = json.loads((work/f'{family}.json').read_text())
    inside = np.array([shade.get(n, 1) for n in names], np.float32)
    drawn = set()
    for row in range(tiles):
        for column in range(tiles):
            take = lambda label: np.load(work/f'{family}_{row}{column}_{label}.npy', mmap_mode='r')
            info = np.asarray(take('info'))
            used = info[..., 2] > 0
            info = info[used]
            code = np.round(info[:, 0]).astype(np.int32)
            normal, depth = np.asarray(take('normal'))[used]*2-1, np.nan_to_num(take('depth')[used], nan=1)
            sheet = dict(finish=code % 64, node=code//64, part=np.round(info[:, 1]).astype(np.int32),
                         texel=info[:, 2]/side,
                         p=np.asarray(take('place'))[used], n=np.asarray(take('facing'))[used], near=depth[:, 0],
                         far=depth[:, 1])
            if (work/f'{family}_{row}{column}_flat.npy').exists():
                sheet['flat'] = np.asarray(take('flat'))[used]
            sheet['n'] = np.nan_to_num(sheet['n'])+np.float32(1e-6)
            sheet['n'] /= np.linalg.norm(sheet['n'], axis=1, keepdims=True)
            sheet['edge'] = smooth(1-depth[:, 2], .012, .10)*smooth(sheet['near'], .72, .93)
            rng = np.random.default_rng(7)
            count = 200000
            sheet['dice'] = rng.random(count).astype(np.float32)[sheet['part']]
            sheet['shift'] = rng.random((count, 3)).astype(np.float32)[sheet['part']]
            sheet['size'] = float(np.median(sheet['texel'])) if len(code) else 1.
            total = len(code)
            soot, grease = np.zeros(total, np.float32), np.zeros(total, np.float32)
            for node, kind, at, size, strength in text['spots']:
                here = np.flatnonzero(sheet['node'] == text['nodes'].index(node))
                d = np.linalg.norm(sheet['p'][here]-np.array(at, np.float32), axis=1)/size
                field = soot if kind == 'soot' else grease
                field[here] = np.maximum(field[here], strength*np.clip(1.25-d, 0, 1))
            colour, rough, metal, height = np.zeros((total, 3),
                                                    np.float32), *(np.zeros(total, np.float32) for _ in range(3))
            groups = []
            for kind in dict.fromkeys(kinds):
                here = np.flatnonzero(np.isin(sheet['finish'], [i for i, k in enumerate(kinds) if k == kind]))
                for piece in np.array_split(here, max(1, -(-len(here)//900000))): # Small helpings, for the memory.
                    if len(piece):
                        s = Spots(sheet, piece, scans, table)
                        KINDS[kind](s)
                        colour[piece], rough[piece], metal[piece], height[piece] = s.base, s.rough, s.metal, s.height
                        groups.append(piece)
            drawn |= pattern_art(sheet, text, colour, rough, height, pictures, work, names)
            dirt = np.array([t[5] for t in table], np.float32)[sheet['finish']]
            for piece in groups:
                s = Spots(sheet, piece, scans, table)
                s.base, s.rough, s.metal = colour[piece], rough[piece], metal[piece]
                weather(s, dirt[piece], dust, soot[piece], grease[piece])
                colour[piece], rough[piece], metal[piece] = s.base, s.rough, s.metal
            ao = np.clip(.22+.78*np.maximum(sheet['far'], 0)**.8, 0,
                         1)*np.clip(.42+.58*sheet['near'], 0, 1)*inside[sheet['finish']]
            spot = np.s_[row*part:(row+1)*part, column*part:(column+1)*part]
            for key, values in (('colour', srgb(colour)), ('orm',
                                                           np.stack([ao, np.clip(rough, .04, 1), np.clip(metal, 0, 1)],
                                                                    1)),
                                ('bend', normal[:, :2]), ('height', height), ('texel', sheet['texel']), ('used', True)):
                whole[key][spot][used] = values
            print('# painted tile', row, column, f'{total/part**2*100:.0f} % used', flush=True)
    for k, a in enumerate(text['art']):
        if k not in drawn:
            print('# nothing under', a['picture'], a['node'], a['at'])


def slopes(whole, used, band=512):
    """Tangent space normals from the baked ones and the relief, a few rows at a time."""
    side = len(used)
    height, texel, bend = (whole.pop(k) for k in ('height', 'texel', 'bend'))
    out = np.zeros((side, side, 3), np.float16)
    for y in range(0, side, band):
        rows = np.arange(y-1, min(y+band, side)+1) % side
        h, u = height[rows], used[rows]
        n = np.zeros(h.shape+(3,), np.float32)
        for axis, k in ((1, 0), (0, 1)):
            a, b = np.roll(u, -1, axis) & u, np.roll(u, 1, axis) & u
            rise = np.where(a, np.roll(h, -1, axis)-h, 0)+np.where(b, h-np.roll(h, 1, axis), 0)
            n[..., k] = -np.clip(rise/np.maximum(a.astype(np.int8)+b, 1)/np.where(u, texel[rows], 1), -1.6, 1.6)
        baked = bend[rows].astype(np.float32)
        n[..., 2] = np.sqrt(np.clip(1-(baked**2).sum(-1), .06, 1))
        n[..., :2] = n[..., :2]*n[..., 2:]+baked
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        out[y:y+band] = (n*.5+.5)[1:-1]
    return out


def filled(image, used):
    """fill() of one colour after the other needs a third of the memory."""
    out = np.zeros(image.shape, np.float32)
    for k in range(image.shape[2]):
        out[..., k] = fill(image[..., k:k+1].astype(np.float32), used)[..., 0]
    return out

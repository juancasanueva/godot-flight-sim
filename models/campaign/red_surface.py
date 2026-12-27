"""Paint, dust and fire on the vehicles of the invader.

Cycles measures the finished shapes tile by tile, as for the hangar vehicles; the paint is worked out
in numpy band by band, so that sheets of 4096 stay below 2.5 GB. A texel is about a centimetre wide.
Colours are linear. The scans are those of vehicles_surface.py, CC0 from ambientCG.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1]/'hangar'))
import vehicles_surface as base # noqa: E402
from vehicles_surface import SCANS, Scan, mix, smooth, srgb # noqa: E402

# colour, roughness, metal, what it is, how worn, how dusty.
FINISHES = {
    'green': ((.084, .096, .052), .66, 0, 'paint', 1., 1.), 'deep': ((.040, .050, .030), .62, 0, 'paint', .9, .9),
    'grey': ((.150, .165, .135), .60, 0, 'paint', .8, .8), 'missile': ((.060, .085, .045), .50, 0, 'paint', .4, .5),
    'white': ((.50, .50, .46), .58, 0, 'paint', .4, .6), 'radome': ((.150, .150, .098), .55, 0, 'paint', .3, .6),
    'ochre': ((.300, .190, .078), .55, 0, 'paint', .2, .5), 'under': ((.024, .025, .022), .72, 0, 'paint', .7, 1.5),
    'black': ((.016, .016, .016), .55, 0, 'paint', .8, .8), 'steel': ((.16, .155, .145), .45, 1, 'metal', .6, .8),
    'gun': ((.050, .050, .050), .42, 1, 'metal', .6, .5), 'tyre': ((.021, .020, .019), .86, 0, 'tyre', .3, 1.2),
    'tread': ((.020, .019, .018), .84, 0, 'tread', .3, 1.2), 'track': ((.085, .066, .048), .62, .55, 'track', .6, 1.3),
    'rubber': ((.020, .020, .020), .80, 0, 'rubber', .4, 1.2), 'canvas': ((.120, .118, .068), .93, 0, 'cloth', 0, 1.),
    'glass': ((.012, .016, .017), .07, 0, 'glass', 0, .5), 'lens': ((.50, .50, .47), .14, 0, 'lens', 0, .6),
    'amber': ((.52, .15, .012), .18, 0, 'lens', 0, .6), 'red lens': ((.34, .012, .008), .18, 0, 'lens', 0, .6),
    'array': ((.105, .112, .062), .62, 0, 'array', .3, .6), 'slats': ((.090, .100, .056), .62, 0, 'slats', .3, .6),
    'mesh': ((.074, .086, .047), .66, 0, 'mesh', .8, 1.), 'louvre': ((.074, .086, .047), .66, 0, 'louvre', .8, 1.),
    'wood': ((.145, .100, .060), .90, 0, 'wood', .3, .8), 'void': ((.0035, .0035, .0035), .97, 0, 'void', 0, .1),
    'burnt': ((.06, .03, .02), .90, 0, 'burnt', 0, .5), 'scorched': ((.10, .05, .03), .82, .15, 'burnt', 0, .5),
    'cinder': ((.03, .028, .026), .95, 0, 'burnt', 0, .5), 'soot': ((.012, .012, .011), .95, 0, 'burnt', 0, .6),
    'ash': ((.34, .32, .29), .96, 0, 'burnt', 0, .4), 'mesh burnt': ((.06, .03, .02), .90, 0, 'burnt', 0, .5),
    'louvre burnt': ((.06, .03, .02), .90, 0, 'burnt', 0, .5), 'array burnt': ((.06, .03, .02), .90, 0, 'burnt', 0, .5),
    'slats burnt': ((.06, .03, .02), .90, 0, 'burnt', 0, .5),
}
NAMES = list(FINISHES)
SAND, DARK = (.270, .215, .118), (.017, .018, .016) # The other two colours of the pattern.
DUST, MUD = (.230, .185, .125), (.085, .066, .045)


# -- measuring --------------------------------------------------------------------------------

def bake(family, work, side, tile):
    """The sheet in tiles of a size that fits into memory."""
    base.SIDE = tile
    uv = bpy.data.objects['_target'].data.uv_layers[0].data
    whole = np.zeros(len(uv)*2, np.float32)
    uv.foreach_get('uv', whole)
    count = side//tile
    for k in range(count*count):
        uv.foreach_set('uv', (whole.reshape(-1, 2)*count-(k % count, k//count)).astype(np.float32).ravel())
        base.bake(family+f'_{k}', work, reach=(.10, 1.5), edges=(.022, .010), more=('own',))
        for image in list(bpy.data.images):
            bpy.data.images.remove(image)
    uv.foreach_set('uv', whole)


# -- painting ---------------------------------------------------------------------------------

class Band(base.Sheet):
    """Some rows of one tile."""

    def __init__(self, text, scans, work, name, rows, side):
        info = np.asarray(np.load(work/f'{name}_info.npy', mmap_mode='r')[rows])
        self.text, self.scans = text, scans
        self.used = info[..., 2] > 0
        self.any = bool(self.used.any())
        if not self.any:
            return
        def take(label):
            return np.asarray(np.load(work/f'{name}_{label}.npy', mmap_mode='r')[rows])[self.used].astype(np.float32)
        info = info[self.used]
        code = np.round(info[:, 0]).astype(np.int32)
        self.finish, self.node, self.part = code % 64, code//64, np.round(info[:, 1]).astype(np.int32)
        self.texel = info[:, 2]/side
        self.p, self.n, depth, self.normal = take('place'), take('facing'), take('depth'), take('normal')*2-1
        self.u, self.v = take('own')[:, :2].T
        self.n /= np.maximum(np.linalg.norm(self.n, axis=1, keepdims=True), 1e-6)
        self.near, self.far = depth[:, 0], depth[:, 1]
        self.edge = smooth(1-depth[:, 2], .012, .10)*smooth(self.near, .60, .90)
        weight = np.abs(self.n)**6
        self.weight = weight/np.maximum(weight.sum(1, keepdims=True), 1e-9)
        rng = np.random.default_rng(7)
        self.shift = rng.random((text['parts'], 3)).astype(np.float32)*7
        self.dice = rng.random(text['parts']).astype(np.float32)
        self.size = text['texel']

    def of(self, *kinds):
        return np.isin(self.finish, [i for i, n in enumerate(NAMES) if FINISHES[n][3] in kinds])

    def named(self, *names):
        return np.isin(self.finish, [NAMES.index(n) for n in names])

    def runs(self, wide, long):
        """Streaks that run down the sides."""
        keep = self.p
        self.p = keep*np.array([1, 1, wide/long], np.float32)
        out = self.scan('streaks', wide, own=False)
        self.p = keep
        return out

    def slopes(self, height):
        def image(values, empty=0.):
            out = np.full(self.used.shape, empty, np.float32)
            out[self.used] = values
            return out
        h, m, out = image(height), image(self.texel, 1.), []
        for axis in (1, 0):
            ahead, behind = np.roll(h, -1, axis), np.roll(h, 1, axis)
            a, b = np.roll(self.used, -1, axis) & self.used, np.roll(self.used, 1, axis) & self.used
            if axis:
                a[:, -1] = b[:, 0] = False
            else:
                a[-1] = b[0] = False
            rise = np.where(a, ahead-h, 0)+np.where(b, h-behind, 0)
            out.append((rise/np.maximum(a.astype(np.int8)+b, 1)/m)[self.used])
        return out


def wave(x):
    """A triangle between 0 and 1 with a period of 1."""
    return np.abs((x % 1)-.5)*2


def paint(s):
    table = [FINISHES[n] for n in NAMES]
    colour, rough, metal, wear, dusty = [np.array([t[k] for t in table], np.float32)[s.finish] for k in (0, 1, 2, 4, 5)]
    p, n, up = s.p, s.n, np.clip(s.n[:, 2], 0, 1)
    height = np.zeros(len(p), np.float32)
    side = 1-np.abs(n[:, 2])
    clouds, fine = s.cloud(1.5, 1), s.cloud(.35, 2)
    chips, flakes, dust = s.scan('chips', 2.6), s.scan('flakes', 2.2), s.scan('dust', 2.4)
    streaks = s.runs(1.6, 6.)
    coat = s.of('paint', 'mesh', 'louvre', 'array', 'slats')

    # The sprayed pattern of three colours, soft at its edges, on the vehicles that wear one.
    pattern = np.array(s.text['schemes'], np.float32)[s.node]*s.named('green', 'louvre', 'mesh')
    wide = np.array([1, 1.25, .8], np.float32)
    keep = s.p
    s.p = keep*wide
    a, b = s.cloud(3.3, 31), s.cloud(3.9, 47)
    s.p = keep
    colour = mix(colour, np.array(SAND, np.float32), pattern*smooth(a, .30, .36))
    colour = mix(colour, np.array(DARK, np.float32), pattern*smooth(b, .46, .52))

    shape(s, colour, rough, metal, height)

    # Paint bleaches on top, and differs a little from part to part.
    tone = 1+.12*(s.dice[s.part]-.5)+.07*np.clip(clouds, -1.4, 1.4)+.05*np.clip(fine, -1.4, 1.4)
    colour = colour*np.where(s.of('glass', 'void', 'burnt'), 1, tone)[:, None]
    grey = colour.mean(1, keepdims=True)
    colour = mix(colour, grey*.35+colour*.75+.018, coat*(up*.42+.10+.08*np.clip(clouds, 0, 1)))
    # Where boots, tools and branches rub, the paint is gone.
    low = np.exp(-np.clip(p[:, 2]-.6, 0, None)/.8)
    bare = s.edge*(.52+.5*np.clip(flakes*1.6+chips, 0, 1))*(.65+.35*low)+chips*(.42+.35*low)+.10*np.clip(fine, -1, 1)
    primer = coat*smooth(bare*wear, .40, .52)
    naked = coat*smooth(bare*wear, .56, .68)
    colour = mix(colour, colour*1.45+np.array([.03, .028, .02], np.float32), primer*.55)
    rusty = s.scan('rust', 1.6)
    brown = np.stack([.10+.30*rusty, .050+.12*rusty, .026+.045*rusty], 1)
    colour = mix(colour, mix(np.full_like(colour, .10), brown, np.clip(.4+rusty, 0, 1)), naked*.85)
    metal, rough = mix(metal, .45, naked), mix(rough, .6, naked)
    metals = s.of('metal')
    colour = mix(colour, brown*.8, metals*smooth(rusty+.4*(1-s.near)+.25*np.clip(clouds, -1, 1), .30,
            .62)*np.clip(dusty, 0, 1)*.7)

    dark = prints(s, colour, rough, height, naked)

    # Dust of the road: thrown up at the sides, lying on top, packed into the corners.
    corner = smooth(1-s.near, .08, .62)
    deep = smooth(1-s.far, .35, .95)
    burnt = s.of('burnt')
    runs = np.clip(streaks-.06, 0, 1)
    splash = np.exp(-np.clip(p[:, 2]-.35, 0, None)/.62)*(.35+.75*smooth(dust+.25*np.clip(fine, -1, 1), .05, .5))
    film = dusty*(splash*.95+corner*(.36+.40*dust)+side*runs*.50+.10+.05*np.clip(clouds, -1, 1))
    film = np.clip(film, 0, .86)*np.where(s.of('glass', 'lens'), .30, 1)*np.where(burnt, .55, 1)*np.where(s.of('void'),
            .12, 1)
    settled = dusty*up*np.clip(.26+.36*smooth(s.scan('dust', 3.1), .06, .5)+.14*np.clip(clouds, -1, 1)+.22*corner, 0,
            .62)*np.where(burnt, .5, 1)*np.where(s.of('void'), .1, 1)
    soil = mix(np.broadcast_to(np.array(MUD, np.float32), colour.shape), np.array(DUST, np.float32),
            np.clip(.55+.5*dust+.2*clouds-.45*deep, 0, 1))
    colour = mix(colour, np.array([.012, .011, .009], np.float32), (corner*.35+deep*.22)*np.where(burnt | s.of('void'),
            .4, 1)*np.clip(dusty, 0, 1))
    colour = mix(colour, soil, film)
    colour = mix(colour, np.array(DUST, np.float32), settled)
    rough, metal = mix(rough, .92, np.clip(film+settled, 0, 1)*.9), metal*(1-np.clip(film+settled, 0, 1)*.8)
    colour = colour*(1-dark*.78)[:, None]

    spots(s, colour, rough, metal, streaks)
    height += coat*(.0011*s.cloud(.9, 8)+.00030*s.cloud(.16, 9)) # Sheet metal is never flat.
    return colour, np.clip(rough, .05, 1), np.clip(metal, 0, 1), height


def shape(s, colour, rough, metal, height):
    """Relief that repeats: treads, track links, ribs, grilles, cloth; and what fire leaves."""
    p, up, u, v = s.p, np.clip(s.n[:, 2], 0, 1), s.u, s.v
    extent = np.ones(len(p), np.float32)
    for k, w in s.text['extent'].items():
        extent[s.part == int(k)] = w
    across = v/extent-.5
    # Tyres: coarse lugs that meet in the middle, half a step apart.
    tread = s.of('tread')|s.named('cinder')*(extent != 1)
    lug = smooth(wave(u/.152+.5*(across > 0)+np.abs(across)*.55), .38, .56)*smooth(np.abs(across), .03, .07)
    height += tread*lug*.020
    colour *= (1-tread*(1-lug)*.45)[:, None]
    grain = s.scan('rubber', .5)
    height += s.of('tyre', 'rubber')*(grain-.5)*.002
    # Links: two shoes with a gap in the middle, bright where they roll on the ground.
    track = (s.of('track')|s.named('scorched')) & (extent != 1)
    step = u/.142
    shoe = smooth(wave(step), .30, .46)*smooth(.47-np.abs(across), 0, .03)*np.maximum(smooth(np.abs(across), .05, .08), .35)
    height += track*shoe*.020
    link = track*(1-shoe)
    colour *= (1-link*.62)[:, None]
    shine = s.of('track')*(extent != 1)*shoe*smooth(s.edge+.55*s.scan('smear', .8), .20, .55)
    colour[:] = mix(colour, np.array([.23, .215, .195], np.float32), shine*.55)
    rough[:] = mix(rough, .38, shine*.7)
    # Radar faces, grilles.
    array = s.named('array', 'array burnt')
    height += array*.005*wave(v/.058)
    colour *= (1-array*.38*smooth(wave(v/.058), .45, .05))[:, None]
    slats = s.named('slats', 'slats burnt')
    height += slats*.016*wave(v/.105)
    colour *= (1-slats*.70*smooth(wave(v/.105), .50, .15))[:, None]
    louvre = s.named('louvre', 'louvre burnt')
    saw = (v/.085) % 1
    height += louvre*.018*saw
    colour *= (1-louvre*.85*smooth(saw, .42, .08))[:, None]
    mesh = s.named('mesh', 'mesh burnt')
    hole = mesh*np.minimum(smooth(wave(u/.095), .30, .48), smooth(wave(v/.095), .30, .48))
    height -= hole*.018
    colour[:] = mix(colour, np.array([.004, .004, .004], np.float32), hole*.96)
    # Cloth hangs in folds between its bows.
    cloth = s.of('cloth')
    fold = np.sin(p[:, 1]*7+s.cloud(.9, 14)*1.6)*np.clip(1-up, .25, 1)
    height += cloth*(.007*fold+.0045*s.cloud(.42, 15)+.0008*(s.scan('cloth', .35)-.5))
    colour *= (1+cloth*(.16*np.clip(fold, -1, 1)+.10*s.cloud(1.2, 16)))[:, None]
    grainy = s.of('wood')
    colour *= (1+grainy*(1.1*(s.runs(.5, .5)-.3)))[:, None]

    # Fire: scale of rust where it was hot, white ash where hottest, soot, and charred paint low down.
    burnt = s.of('burnt')
    if burnt.any():
        rusty = s.scan('rust', 1.3)
        peel = s.scan('flakes', 1.7)
        cool = s.named('cinder', 'soot')
        grit, fine = s.scan('rust', .47)-.35, s.scan('flakes', .60)-.22 # Edges between scale, rust and soot are ragged.
        tone = .40*s.cloud(2.8, 51)+.24*s.cloud(.55, 52)+1.2*(rusty-.35)+.6*(peel-.25)+1.5*grit+.5*fine-.55*cool
        old, mid, new = (np.array(c, np.float32) for c in ((.034, .024, .019), (.082, .046, .031), (.185, .092, .050)))
        rust = mix(mix(np.broadcast_to(old, colour.shape), mid, smooth(tone, -.75, .10)), new, smooth(tone, .12, 1.05))
        scale = np.array([.088, .083, .078], np.float32)*(.7+.9*peel)[:, None]
        soot = np.array([.0105, .0098, .0092], np.float32)
        pale = np.array([.30, .28, .25], np.float32)*(.70+.6*peel)[:, None]
        here = burnt & ~s.named('ash')
        fire = mix(rust, scale, np.clip(smooth(s.cloud(1.1, 56)+1.1*(peel-.3)+1.3*fine-.8*grit, .10, .75)*.62
                +s.named('scorched')*.25, 0, .8))
        fire = mix(fire, np.broadcast_to(soot, fire.shape), smooth(s.cloud(2.1, 54)+.35*s.cloud(.4, 58)+1.1*cool+.35
                *(1-s.far)-1.4*grit+.9*fine, .25, 1.15)*.85)
        fire = mix(fire, pale, smooth(s.cloud(1.5, 57)+1.4*(peel-.2)+1.6*fine+.30*np.clip(s.n[:, 2], 0, 1)-1.2*cool,
                .90, 1.7)*.58)
        ruined = array|slats|louvre|mesh
        shade = np.where(ruined, np.clip(colour.mean(1)/.0366, 0, 1), 1)
        colour[:] = np.where(here[:, None], fire*shade[:, None], colour)
        colour[:] = np.where(s.named('ash')[:, None], mix(pale, rust, smooth(-tone, -.05, .7)*.85), colour)
        rough[:] = np.where(burnt, .93-.12*s.named('scorched')*peel, rough)
        runs = smooth(s.runs(.9, 4.)-.12, 0, .5)*(1-np.abs(s.n[:, 2])) # Rain draws rust down the sides.
        colour[:] = mix(colour, new*.8, runs*here*(1-cool)*.35)
        height += burnt*(.0045*(rusty-.35)+.0035*peel+.0030*grit+.0022*fine+.0045*s.cloud(.30, 55))


def prints(s, colour, rough, height, gone):
    """What red_model.py had drawn. Seams of a relief come back, for the shade in them."""
    dark = np.zeros(len(s.p), np.float32)
    rows = [np.flatnonzero(s.node == i) for i in range(len(s.text['nodes']))]
    reach = [(s.p[r].min(0), s.p[r].max(0)) if len(r) else None for r in rows]
    index = {n: i for i, n in enumerate(s.text['nodes'])}
    for a in s.text['art']:
        i = index[a['node']]
        if reach[i] is None:
            continue
        at, right, up = (np.array(a[k], np.float32) for k in ('at', 'right', 'up'))
        far = np.hypot(*a['size'])/2+a['depth']
        if (reach[i][0] > at+far).any() or (reach[i][1] < at-far).any():
            continue
        out = np.cross(right, up)
        q = s.p[rows[i]]-at
        x, y, w = q@right/a['size'][0]+.5, q@up/a['size'][1]+.5, q@out
        ok = (x > 0) & (x < 1) & (y > 0) & (y < 1) & (np.abs(w) < a['depth'])
        if not ok.any():
            continue
        here, x, y = rows[i][ok], x[ok], y[ok]
        ok = s.n[here]@out > a.get('level', .55)
        here, x, y = here[ok], x[ok], y[ok]
        picture = s.text['scans'][a['picture']]
        got = picture.at(x, y, s.size/max(a['size'])*.7)
        if 'relief' in a:
            value = got[:, 0]*2-1
            height[here] += value*a['relief']*1.5
            dark[here] = np.maximum(dark[here], np.clip(-value, 0, 1))
            continue
        ink = np.maximum(got[:, :3], 0)/np.maximum(got[:, 3:], 1e-3)
        alpha = got[:, 3]*(1 if a.get('glass') else (1-gone[here])*(1-.25*(s.dice[s.part[here]] > .5)))
        colour[here] = mix(colour[here], ink, alpha*a.get('alpha', 1))
        rough[here] = mix(rough[here], a.get('rough', .6), alpha)
    return dark


def spots(s, colour, rough, metal, streaks):
    """Soot, oil and fire round places."""
    index = {n: i for i, n in enumerate(s.text['nodes'])}
    cloud, chalk = s.cloud(.45, 71), smooth(.7*s.scan('flakes', 1.1)+.6*s.scan('flakes', .43)+.4*s.scan('dust', .6),
            .18, .70)
    for node, kind, at, size, strength in s.text['spots']:
        here = np.flatnonzero(s.node == index[node])
        d = np.linalg.norm(s.p[here]-np.array(at, np.float32), axis=1)/size
        here, d = here[d < 1.4], d[d < 1.4]
        if not len(here):
            continue
        t = np.clip(strength*smooth(1.25-d+.28*cloud[here]+.35*(streaks[here]-.2), 0, .9), 0, 1)
        if kind == 'ash': # Lies in flakes, thin over the scale.
            t = t*np.clip(.10+.80*chalk[here]+.25*cloud[here], .02, .78)
        t = t*np.where(s.of('void')[here], .10, 1) # A hole stays black.
        ink = {'soot': (.0085, .0080, .0076), 'grease': (.014, .011, .008), 'ash': (.36, .34, .31)}[kind]
        colour[here] = mix(colour[here], np.array(ink, np.float32), t*.93)
        rough[here] = mix(rough[here], {'grease': .34}.get(kind, .96), t)
        metal[here] *= 1-t


def look(family, out, work, scans, side, tile, workers=3):
    text = json.loads((work/f'{family}.json').read_text())
    info = [np.load(work/f'{family}_{k}_info.npy', mmap_mode='r') for k in range((side//tile)**2)]
    text['parts'] = int(max(np.asarray(i[..., 1]).max() for i in info))+2
    text['texel'] = float(np.median(np.concatenate([np.asarray(i[::8, ::8, 2])[np.asarray(i[::8, ::8, 2]) > 0]
            for i in info])))/side
    print(f"# a texel is {text['texel']*1000:.1f} mm wide")
    text['scans'] = draw(text, work)
    pictures = {k: Scan(next(scans.glob(f'*/{f}'))) for k, f in SCANS.items()}
    sheets = [np.zeros((side, side, 3), np.uint8) for _ in range(3)]
    used = np.zeros((side, side), bool)
    count, band = side//tile, min(512, tile)

    def work_on(job):
        k, row = job
        s = Band(text, pictures, work, f'{family}_{k}', slice(row, row+band), side)
        if not s.any:
            return
        colour, rough, metal, height = paint(s)
        du, dv = s.slopes(height)
        z = np.maximum(s.normal[:, 2], .25)
        normal = np.stack([s.normal[:, 0]-du*z, s.normal[:, 1]-dv*z, z], 1)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        ao = np.clip(.28+.72*s.far**.8, 0, 1)*np.clip(.45+.55*s.near, 0, 1)
        y, x = k//count*tile+row, k % count*tile
        here = (slice(y, y+band), slice(x, x+tile))
        used[here] = s.used
        for sheet, values in zip(sheets, (srgb(colour), normal*.5+.5, np.stack([ao, rough, metal], 1))):
            sheet[here][s.used] = (np.clip(values, 0, 1)*255+.5).astype(np.uint8)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(work_on, [(k, r) for k in range(count*count) for r in range(0, tile, band)]))
    for sheet, name, quality in zip(sheets, ('', '_normal', '_orm'), (92, 92, 86)):
        filled = np.stack([base.fill(sheet[..., c:c+1].astype(np.float32)/255, used)[..., 0] for c in range(3)], 2)
        base.write(out/f'{family}{name}.webp', filled, quality)


def draw(text, work):
    """The drawings as pictures, about two pixels to a texel."""
    def one(item):
        name, (wide, high, body) = item
        scale = min(max(.55/text['texel']/1000*2, .02), 1600/max(wide, high))
        svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {wide} {high}' width='{wide}' height='{high}'>{body}</svg>"
        subprocess.run(['rsvg-convert', '-w', str(max(8, round(wide*scale))), '-h', str(max(8, round(high*scale))),
                '-o', str(work/f'art_{name}.png')],
                       input=svg.encode(), check=True)
        return name
    with ThreadPoolExecutor(6) as pool:
        names = list(pool.map(one, text['pictures'].items()))
    reliefs = {a['picture'] for a in text['art'] if 'relief' in a}
    out = {}
    for name in names:
        out[name] = Relief(work/f'art_{name}.png') if name in reliefs else Scan(work/f'art_{name}.png', wrap=False,
                alpha=True)
    return out


class Relief(Scan):
    """Values as they are drawn: middle grey is level."""

    def __init__(self, path):
        super().__init__(path, wrap=False)
        self.levels = [x[..., :1] for x in self.levels]

"""Weapons of the MiG-21bis, drawn from scratch: R-60M on one rail and on the launcher for two, R-3S, R-3R, R-13M,
UB-16 and UB-32, S-24, FAB-250 and FAB-500, the 800 l tank and the inner pylon. See models/README.md.

Run in Blender: blender -b -P models/fishbed_stores.py
Lengths in metres, forward at Blender +Y (Godot -Z). Every store has its origin where the pylon ends, and
brings the rail that it hangs from, so the game only puts it under a pylon.
"""
from math import cos, hypot, pi, radians, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rafale_stores as kit # The sheet, its stencils and the shapes are made the same way.
from rafale_stores import STRIP, WIDTH, Shape, cloud, ogive, rounded, swatch

OUTPUT = kit.MODELS / "local" / "fishbed_stores.glb"
STRIPS = ["R3S", "R3R", "R13M", "R60M", "UB16", "UB32", "S24", "FAB250", "FAB500", "Tank", "Rail", "Pylon", "Fins"]
WHITE, GREY, BOMB, SLATE = (.80, .80, .77), (.58, .60, .60), (.43, .46, .46), (.27, .32, .35)
METAL, DARK, RED, BLACK = (.56, .56, .54), (.10, .105, .11), (.50, .045, .035), (.03, .03, .035)
SWATCHES = {"white": WHITE, "grey": GREY, "bomb": BOMB, "slate": SLATE, "metal": METAL, "black": BLACK, "steel": (.46, .45, .43), "red": RED}
SHINE = {"metal": .75, "steel": .7} # How much of it is bare metal.
kit.STRIPS = STRIPS
kit.FIN = {name: k for k, name in enumerate(SWATCHES)}
kit.sheet = np.ones((STRIP * len(STRIPS), WIDTH, 4), dtype=np.float32)
kit.sheet[..., 3] = 0 # Bare metal, from 0 to 1.
kit.dice = np.random.default_rng(21)


# --- The sheet

class Skin(kit.Skin):
    def metal(self, a, b, share=.75, start=-.5, end=.5):
        self.area[int((start + .5) * STRIP):int((end + .5) * STRIP), self.x(a):self.x(b), 3] = share

    def hole(self, s, turn, long, wide, colour=(.05, .05, .05)):
        """The slanting mouth of a tube: dark in front, its far wall in the light."""
        y, x = np.mgrid[0:STRIP, 0:WIDTH].astype(np.float32)
        across = (y / STRIP - .5 - turn) / wide * 2
        along = (x / (WIDTH - 1) * self.length - s) / long * 2
        far = np.hypot(across, along)
        inside, rim = far < 1, (far >= 1) & (far < 1.14)
        depth = np.clip(.5 + .5 * along, 0, 1)[..., None]
        wall = np.array(colour) * (1 - depth ** 3) + np.array((.34, .32, .22)) * depth ** 3
        self.area[..., :3] = np.where(inside[..., None], wall, np.where(rim[..., None], self.area[..., :3] * .72, self.area[..., :3]))
        self.area[..., 3] = np.where(inside, .2, self.area[..., 3])

    def cover(self, s, turn, size):
        """A round or square cover with its screws, on both sides."""
        for side in (-1, 1):
            y, x = np.mgrid[0:STRIP, 0:WIDTH].astype(np.float32)
            across, along = (y / STRIP - .5 - side * turn) * STRIP, (x - self.x(s)) / self.stretch
            far = np.hypot(across, along)
            edge = np.abs(far - size) < .9
            self.area[edge, :3] *= .55
            for k in range(4):
                a = pi / 4 + k * pi / 2
                screw = np.hypot(across - size * .68 * sin(a), along - size * .68 * cos(a)) < 1.1
                self.area[screw, :3] *= .5

    def rivets(self, a, b, turn, count):
        for side in (-1, 1):
            y = int((.5 + side * turn) * STRIP)
            for x in np.linspace(self.x(a), self.x(b), count).astype(int):
                self.area[y - 1:y + 1, x - 1:x + 2, :3] *= .62

    def soot(self, a, b, strength=.6):
        """Darker towards b."""
        x0, x1 = self.x(a), self.x(b)
        fade = np.linspace(0, strength, x1 - x0)[None, :, None] * (1 + .4 * cloud(STRIP, x1 - x0, 24))[..., None]
        self.area[:, x0:x1, :3] *= 1 - np.clip(fade, 0, .9)


def paint_missiles():
    body = Skin("R3S", 2.84, .40, WHITE)
    body.band(0, .075, BLACK)
    body.band(.075, .10, METAL)
    body.metal(.075, .10)
    body.band(2.72, 2.84, (.30, .29, .28))
    body.metal(2.72, 2.84)
    body.band(1.00, 1.03, RED)
    body.band(1.52, 1.545, (.32, .17, .08))
    body.seam(.10, .30, .62, .98, 1.50, 2.70)
    body.text(.66, .24, "Р-3С", 24, DARK)
    body.text(1.12, .24, "0147", 20, DARK)
    body.text(1.62, .22, "НЕ КАНТОВАТЬ", 11, RED)
    body.text(1.62, .29, "ЗАРЯЖЕНО", 11, DARK)
    body.soot(2.30, 2.84, .35)
    body.age(.08)

    body = Skin("R3R", 3.42, .40, WHITE)
    body.band(0, .62, (.60, .57, .49)) # The cap of its aerial lets radar through.
    body.band(0, .03, METAL)
    body.band(3.30, 3.42, (.30, .29, .28))
    body.metal(3.30, 3.42)
    body.band(1.50, 1.53, RED)
    body.band(2.05, 2.075, (.32, .17, .08))
    body.seam(.62, .84, 1.16, 1.48, 2.03, 3.28)
    body.text(1.20, .24, "Р-3Р", 24, DARK)
    body.text(1.62, .24, "2031", 20, DARK)
    body.text(2.14, .22, "НЕ КАНТОВАТЬ", 11, RED)
    body.soot(2.86, 3.42, .35)
    body.age(.08)

    body = Skin("R13M", 2.875, .40, WHITE)
    body.band(0, .055, BLACK)
    body.band(.055, .16, (.36, .37, .37))
    body.metal(.055, .16, .5)
    body.band(2.76, 2.875, (.30, .29, .28))
    body.metal(2.76, 2.875)
    body.band(1.04, 1.07, RED)
    body.band(1.50, 1.525, (.32, .17, .08))
    body.seam(.16, .34, .70, 1.02, 1.48, 2.74)
    body.text(.74, .24, "Р-13М", 22, DARK)
    body.text(1.16, .24, "1136", 20, DARK)
    body.text(1.60, .22, "ЗАРЯЖЕНО", 11, RED)
    body.soot(2.34, 2.875, .35)
    body.age(.08)

    body = Skin("R60M", 2.095, .377, WHITE)
    body.band(0, .05, (.10, .07, .06))
    body.band(.05, .085, METAL)
    body.metal(.05, .085)
    for a, b in ((1.30, 1.44), (1.53, 1.67), (1.76, 1.90)):
        body.band(a, b, BLACK)
    body.band(.70, .725, RED)
    body.band(2.03, 2.095, (.30, .29, .28))
    body.metal(2.03, 2.095)
    body.seam(.085, .28, .68, 1.26, 2.02)
    body.text(.80, .24, "Р-60М", 24, DARK)
    body.text(.34, .24, "0032", 20, DARK)
    body.text(1.05, .22, "ЧЕКА", 11, RED)
    body.soot(1.80, 2.095, .3)
    body.age(.08)


def paint_ground():
    for name, length, girth, label, ring, rows in (("UB16", 1.88, 1.05, "УБ-16", 10, ((.45, .19),)),
                                                   ("UB32", 2.08, 1.51, "УБ-32", 14, ((.46, .14), (.67, .17)))):
        body = Skin(name, length, girth, METAL if name == "UB32" else (.62, .63, .61))
        body.metal(0, length, .7 if name == "UB32" else .25)
        front = rows[-1][0] + .16
        if name == "UB16":
            body.band(0, front, (.55, .53, .42))
        for j, (s, long) in enumerate(rows):
            for k in range(ring):
                body.hole(s, (k + .5 * (j % 2)) / ring - .5 + .25 / ring, long, .72 / ring)
        body.seam(front, front + .42, length - .42, length - .12)
        body.rivets(front + .02, length - .44, .16, 26)
        body.text(front + .06, .24, label, 22, RED)
        body.text(front + .50, .21, "СНИМИ ФЛАЖОК", 11, RED)
        body.text(front + .50, .28, "ПРОВЕРЬ СТОПОР", 11, RED)
        body.lid(front + .10, front + .30, .05, .13)
        body.soot(length - .30, length, .45)
        body.age(.10)

    body = Skin("S24", 2.33, .754, (.30, .33, .30))
    body.band(0, .12, METAL)
    body.metal(0, .12)
    for a in (.70, 1.76):
        body.band(a, a + .10, (.20, .21, .20))
    body.band(2.20, 2.33, (.27, .26, .25))
    body.metal(2.20, 2.33, .5)
    body.seam(.12, .70, .80, 1.76, 1.86, 2.04)
    body.text(.88, .24, "С-24", 26, WHITE)
    body.text(1.22, .24, "61-3-70", 13, WHITE)
    body.text(.42, .22, "ТГАФ", 12, WHITE)
    body.soot(1.9, 2.33, .4)
    body.age(.12)

    for name, length, girth, label, seams in (("FAB250", 1.924, .942, "ФАБ-250", (.07, .74, 1.02, 1.30)),
                                              ("FAB500", 2.43, 1.257, "ФАБ-500", (.09, .78, 1.26, 1.62))):
        body = Skin(name, length, girth, BOMB)
        body.band(0, seams[0], METAL)
        body.metal(0, seams[0])
        body.seam(*seams)
        body.text(seams[1] - .46, .24, label, 19, BLACK)
        body.text(seams[1] + .05, .24, "М-62", 13, BLACK)
        body.text(seams[1] + .05, .29, "ТГ  15-68", 10, BLACK)
        body.age(.13)

    body = Skin("Tank", 5.5, 1.73, (.66, .68, .68))
    body.band(0, .22, RED)
    body.metal(.22, 5.5, .2)
    body.seam(.22, 1.05, 1.95, 3.35, 4.35, 5.25)
    for turn in (.12, .38):
        body.rivets(.3, 5.2, turn, 90)
    body.text(2.15, .25, "800 Л", 30, DARK)
    body.text(2.10, .33, "ТОПЛИВО Т-1  ТС", 9, RED)
    body.text(3.5, .25, "НЕ СТАНОВИТЬСЯ", 9, RED)
    body.lid(2.55, 2.75, -.05, .05)
    body.age(.10)


def paint_hangers():
    body = Skin("Rail", 2.4, .47, SLATE)
    body.band(0, .36, (.40, .46, .50))
    body.seam(.36, 2.28)
    body.rivets(.42, 2.24, .10, 30)
    body.rivets(.42, 2.24, .36, 30)
    body.text(.50, .22, "0034", 20, WHITE)
    body.text(1.10, .17, "ПЕРЕД ПОДВЕСКОЙ ВЫВЕРНИ", 8, RED)
    body.text(1.10, .28, "ЗАЩЕЛКА ЗАМКА", 8, WHITE)
    body.text(1.95, .22, "ЧЕКА", 9, RED)
    for s in (.92, 1.62):
        body.cover(s, .22, 7)
    body.age(.10)

    body = Skin("Pylon", 1.76, .58, (.56, .58, .58))
    body.seam(.50, 1.60)
    for s, turn, size in ((.66, .17, 13), (.62, .29, 8), (.86, .27, 8), (1.20, .22, 9), (1.48, .25, 7)):
        body.cover(s, turn, size)
    body.rivets(.54, 1.72, .11, 22)
    body.rivets(.54, 1.72, .36, 26)
    body.lid(.30, .42, .14, .26)
    body.lid(.30, .42, -.26, -.14)
    body.text(.95, .17, "НЕ СТАНОВИТЬСЯ", 9, RED)
    body.text(1.28, .31, "БД3-60-21", 9, DARK)
    body.age(.10)

    row = STRIPS.index("Fins")
    for name, colour in SWATCHES.items():
        k = kit.FIN[name]
        patch = kit.sheet[row * STRIP:(row + 1) * STRIP, k * STRIP:(k + 1) * STRIP]
        patch[..., :3] = np.array(colour) * (1 + .05 * cloud(STRIP, STRIP, 30))[..., None]
        patch[..., 3] = SHINE.get(name, 0)


# --- Shapes. Stations run aft from the nose; `hang` puts a shape under the foot of a pylon.

def hang(front, drop, x=0.0):
    """Nose so far ahead of the pylon's middle, axis so far below its foot."""
    return Matrix.Translation((x, front, -drop))


def cross(shape, outline, thick, colour, turns=(45, 135, 225, 315)):
    for turn in turns:
        shape.fin(outline, thick, radians(turn), colour)


def plain(shape, colour, rings):
    """Rings in one colour, open at both ends."""
    shape.loft("Fins", 100, rings, -100 * (kit.FIN[colour] + .5) * STRIP / WIDTH, closed=False)


def r3s():
    shape, r = Shape(), .0635
    shape.body("R3S", [(0, .008), (.010, .030), (.03, .047), (.055, .057), (.085, .0615), (.10, r), (2.74, r), (2.838, .058), (2.838, .042), (2.78, .036)], 28)
    cross(shape, [(.30, .05), (.56, .205), (.60, .205), (.62, .05)], .010, "white")
    cross(shape, [(2.14, .05), (2.50, .264), (2.80, .264), (2.80, .05)], .011, "white")
    for turn in (45, 135, 225, 315): # The little wheels that steady it.
        a = radians(turn)
        block = Shape()
        block.block((-.011, -2.83, .222), (.011, -2.765, .264), "steel")
        shape.add(block, Matrix.Rotation(a, 4, 'Y'))
    return shape


def r3r():
    shape, r = Shape(), .0635
    shape.body("R3R", ogive(.62, r, 12, .004) + [(3.32, r), (3.417, .058), (3.417, .042), (3.36, .036)], 28)
    cross(shape, [(.88, .05), (1.13, .205), (1.17, .205), (1.19, .05)], .010, "white")
    cross(shape, [(2.72, .05), (3.08, .264), (3.38, .264), (3.38, .05)], .011, "white")
    return shape


def r13m():
    shape, r = Shape(), .0635
    shape.body("R13M", [(0, .006), (.008, .024), (.025, .036), (.055, .043), (.16, r), (2.77, r), (2.875, .058), (2.875, .042), (2.81, .036)], 28)
    cross(shape, [(.34, .05), (.46, .12), (.54, .225), (.64, .225), (.66, .05)], .010, "white")
    cross(shape, [(2.08, .05), (2.46, .316), (2.84, .316), (2.84, .05)], .011, "white")
    return shape


def r60m():
    shape, r = Shape(), .060
    shape.body("R60M", [(0, .006), (.010, .024), (.030, .037), (.05, .043), (.085, .050), (.20, r), (2.03, r), (2.095, .055), (2.095, .042), (2.05, .036)], 24)
    cross(shape, [(.10, .035), (.11, .098), (.25, .098), (.26, .05)], .008, "white")
    cross(shape, [(.40, .05), (.50, .125), (.535, .125), (.53, .05)], .009, "white")
    cross(shape, [(1.34, .05), (1.80, .195), (2.07, .195), (2.07, .05)], .010, "white")
    for s in (.62, 1.22):
        shape.block((-.018, -s - .03, r - .01), (.018, -s + .03, r + .020), "steel")
    return shape


def rail(length, high, half, nose, blunt=False):
    """A launcher: a box with a cap in front, its top at the origin and its nose at station 0."""
    shape = Shape()
    ring = lambda w, h, z: rounded(w, h, min(w, h) * .25, 3, 0, z)
    mid = -high / 2
    if blunt: # Like a bent sheet: the underside comes up to meet the top.
        front = [(0, ring(.001, .001, -high * .36)), (0, ring(half * .7, high * .30, -high * .36)), (.03, ring(half, high * .42, -high * .44)), (.09, ring(half, high / 2, mid))]
    else:
        front = [(0, ring(.006, .006, -high * .62)), (nose * .18, ring(half * .34, high * .16, -high * .58)),
                 (nose * .55, ring(half * .78, high * .36, -high * .52)), (nose, ring(half, high / 2, mid))]
    shape.loft("Rail", 2.4, front + [(length - .03, ring(half, high / 2, mid)), (length, ring(half * .8, high * .42, mid))])
    return shape


def railed(missile, front, ahead, axis, length, high=.150, half=.038, blunt=False, lugs=()):
    """A missile on its rail; `ahead` is how far it reaches before the rail, `axis` the gap from rail to axis."""
    shape = Shape()
    shape.add(rail(length, high, half, .34, blunt), hang(front, .014))
    shape.add(missile(), hang(front + ahead, .014 + high + axis))
    for s in lugs: # Shoes between rail and missile, and the bolts to the pylon.
        shape.block((-.020, front - s - .04, -.014 - high - .022), (.020, front - s + .04, -.010 - high), "steel")
    for y in (-.34, .30):
        shape.block((-.026, y - .05, -.020), (.026, y + .05, .004), "steel")
    return shape


def pair(side):
    """Two R-60M: one below the launcher, one beside it, outboard and higher."""
    shape = Shape()
    shape.add(rail(1.72, .135, .040, .30), hang(.86, .014))
    for x, drop in ((0, .305), (side * .215, .045)):
        shape.add(r60m(), hang(1.20, drop, x))
    # The rail of each. The upper one stands out from the flank of the launcher.
    shape.block((-.022, -.62, -.245), (.022, .62, -.145), "slate")
    low, high = sorted((side * .035, side * .120))
    shape.block((low, -.50, -.092), (high, .50, -.040), "slate")
    low, high = sorted((side * .115, side * .158))
    shape.block((low, -.62, -.075), (high, .62, -.015), "slate")
    for y in (-.34, .30):
        shape.block((-.026, y - .05, -.020), (.026, y + .05, .004), "steel")
    return shape


def pod(name, r, length, cluster, tubes, rows):
    """A rocket pod. The tubes in the middle stand out in front, the rings of mouths are painted."""
    shape = Shape()
    front = rows + .16
    core = cluster + tubes
    shape.body(name, [(.16, core * .80), (.24, core * .92), (front - .02, r * .985), (front, r), (length - .45, r), (length - .18, r * .82),
                      (length, r * .66), (length, r * .58), (length - .10, r * .5)], 32)
    count = 4 if name == "UB32" else 6
    for k in range(count):
        a = 2 * pi * (k + .5) / count
        tube = Shape()
        ring = lambda q: [(-q * sin(2 * pi * i / 12), -q * cos(2 * pi * i / 12)) for i in range(12)]
        colour = "metal" if name == "UB32" else "grey"
        plain(tube, colour, [(0, ring(tubes)), (.34, ring(tubes))])
        plain(tube, "black", [(0, ring(tubes * .86)), (.12, ring(tubes * .84))])
        plain(tube, colour, [(0, ring(tubes)), (0, ring(tubes * .86))])
        shape.add(tube, Matrix.Translation((cluster * cos(a), -.04, cluster * sin(a))))
    spike = Shape()
    spike.body(name, [(0, 0), (.12, cluster * .5), (.30, cluster * .5)], 12)
    shape.add(spike, Matrix())
    for s in (length * .5 - .125, length * .5 + .125):
        shape.block((-.018, -s - .03, r - .01), (.018, -s + .03, r + .035), "steel")
    return shape


def s24():
    shape, r = Shape(), .120
    shape.body("S24", [(0, .010), (.01, .018), (.10, .036)] + [(.10 + s, q) for s, q in ogive(.44, r, 9, .036)] +
               [(.70, r), (.70, r + .004), (.80, r + .004), (.80, r), (1.76, r), (1.76, r + .004), (1.86, r + .004), (1.86, r), (2.04, r),
                (2.20, r), (2.20, .108), (2.33, .108), (2.33, .085), (2.24, .08)], 32)
    cross(shape, [(2.06, .09), (2.06, .285), (2.085, .30), (2.285, .30), (2.31, .285), (2.31, .09)], .016, "bomb")
    return shape


def bomb(name, r, profile, root, span, ring, length):
    shape = Shape()
    shape.body(name, profile, 32)
    start, out, back = root
    cross(shape, [(start, .05), (out, span), (length - .01, span), (length - .01, .03)], .010, "bomb")
    # A hoop around the tail holds the fins together.
    circle = lambda q: [(-q * sin(2 * pi * i / 28), -q * cos(2 * pi * i / 28)) for i in range(28)]
    end = length - .02
    plain(shape, "bomb", [(back, circle(ring - .006)), (back, circle(ring)), (end, circle(ring)), (end, circle(ring - .006)), (back, circle(ring - .006))])
    middle = .44 * length
    for s in (middle - .125, middle + .125):
        shape.block((-.014, -s - .022, r - .012), (.014, -s + .022, r + .036), "steel")
    return shape


def fab250():
    return bomb("FAB250", .150, [(0, .035), (.01, .045), (.07, .062), (.14, .092), (.24, .122), (.34, .141), (.44, .150), (.74, .150), (.745, .153),
                                 (.755, .150), (.90, .147), (1.02, .137), (1.30, .096), (1.60, .060), (1.90, .040), (1.90, .01)],
                (1.28, 1.46, 1.72), .187, .150, 1.924)


def fab500():
    return bomb("FAB500", .200, [(0, .045), (.012, .058), (.09, .076), (.18, .112), (.32, .150), (.50, .181), (.68, .196), (.80, .200), (1.24, .200),
                                 (1.245, .203), (1.258, .200), (1.44, .190), (1.62, .168), (1.90, .112), (2.14, .070), (2.40, .045), (2.40, .01)],
                (1.66, 1.90, 2.20), .2555, .186, 2.43)


def tank():
    """800 litres for the centreline."""
    shape, r = Shape(), .275
    shape.body("Tank", [(0, 0), (.04, .022), (.22, .078), (.50, .140), (.85, .199), (1.25, .243), (1.70, .268), (2.10, r), (3.20, r), (3.70, .262),
                        (4.20, .228), (4.70, .168), (5.15, .096), (5.42, .045), (5.5, .012)], 40)
    for turn in (90, 270, 180):
        shape.fin([(4.62, .12), (5.02, .30), (5.34, .30), (5.38, .05)], .012, radians(turn), "grey")
    return shape


def plate():
    """The inner pylon: a flat plate with a swept, sharp front. Its foot at the origin, its top in the wing."""
    shape, long, high, sweep, half = Shape(), 1.76, .262, .50, .036
    def ring(s):
        top = high * min(1, .05 + .95 * s / sweep)
        sharp = lambda z: max(.0015, min(half, .22 * (s - sweep * max(0, z / high - .05) / .95)))
        if s > long - .10:
            sharp = lambda z: half * (1 - .55 * (s - long + .10) / .10)
        levels = [top * f for f in (0, .03, .2, .4, .6, .8, .97, 1)]
        side = [(sharp(z) * (.72 if k in (0, 7) else 1), z) for k, z in enumerate(levels)]
        return [(0, 0)] + [(-w, z) for w, z in side] + [(0, top)] + [(w, z) for w, z in side[::-1]]
    shape.loft("Pylon", long, [(s, ring(s)) for s in (0, .06, .12, .18, .25, .33, .41, sweep, .58, .72, 1.2, long - .10, long)])
    for s in (.58, 1.22): # Braces that steady the store.
        shape.block((-.060, -s - .035, -.010), (.060, -s + .035, .022), "steel")
    out = Shape()
    out.add(shape, Matrix.Translation((0, long / 2, 0)))
    return out


def under(shape, front, drop):
    out = Shape()
    out.add(shape, hang(front, drop))
    return out


def material():
    sheet = np.clip(kit.sheet, 0, 1)
    metal = sheet[..., 3]
    rough = np.clip(.52 - .20 * metal + .05 * cloud(*metal.shape, 40), .2, .9)
    paint = bpy.data.materials.new("Fishbed stores")
    paint.use_nodes = True
    nodes, links = paint.node_tree.nodes, paint.node_tree.links
    shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    def picture(name, pixels, data):
        image = bpy.data.images.new(name, WIDTH, STRIP * len(STRIPS))
        image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        full = np.ones((*metal.shape, 4), dtype=np.float32)
        full[..., :3] = pixels
        image.pixels.foreach_set(full.ravel())
        if data: # Nothing so fine in it: half the size will do.
            image.scale(WIDTH // 2, STRIP * len(STRIPS) // 2)
        image.pack()
        node = nodes.new('ShaderNodeTexImage')
        node.image = image
        return node.outputs["Color"]
    links.new(picture("Fishbed stores", sheet[..., :3], False), shader.inputs["Base Color"])
    parts = nodes.new('ShaderNodeSeparateColor')
    links.new(picture("Fishbed stores metal", np.stack([np.ones_like(rough), rough, metal], -1), True), parts.inputs[0])
    links.new(parts.outputs[1], shader.inputs["Roughness"])
    links.new(parts.outputs[2], shader.inputs["Metallic"])
    return paint


def draw():
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError("Run in a fresh background session")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint_missiles()
    paint_ground()
    paint_hangers()
    paint = material()
    shoes = (.52, 1.20, 1.70)
    shapes = {
        "R60M": railed(r60m, .92, .34, .088, 1.62, .125, .034, False, (.50, 1.05)),
        "R60MPort": pair(-1), "R60MStarboard": pair(1),
        "R3S": railed(r3s, 1.02, .36, .084, 2.02, .150, .038, True, shoes),
        "R3R": railed(r3r, 1.12, .62, .084, 2.16, .150, .038, False, shoes),
        "R13M": railed(r13m, 1.12, .28, .084, 2.16, .150, .038, False, shoes),
        "UB16": under(pod("UB16", .1675, 1.88, .078, .033, .42), 1.18, .200),
        "UB32": under(pod("UB32", .2405, 2.08, .066, .034, .68), 1.27, .272),
        "S24": under(s24(), 1.28, .258),
        "FAB250": under(fab250(), .96, .183), "FAB500": under(fab500(), 1.20, .233),
        "Tank800": under(tank(), 2.75, .275), "InnerPylon": plate(),
    }
    launcher = rail(1.66, .104, .036, .26)
    shapes["S24"].add(launcher, hang(.92, .014))
    for y in (-.34, .30, .58):
        shapes["S24"].block((-.026, y - .05, -.140 if y != .30 else -.020), (.026, y + .05, -.112 if y != .30 else .004), "steel")
    for name, shape in shapes.items():
        shape.build(name, paint, 0)
        print("#", name, sum(len(f) - 2 for f in shape.faces))
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder) / OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', export_animations=False,
                                  export_cameras=False, export_lights=False)
        staged.replace(OUTPUT)


if __name__ == "__main__":
    draw()

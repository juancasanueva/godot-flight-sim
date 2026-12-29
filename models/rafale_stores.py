"""Weapons of the Rafale M, drawn from scratch: Meteor, a rack of three AASM, AM39 and SCALP EG,
with the pylons that the supplied aircraft lacks. See models/README.md.

Run in Blender: blender -b -P models/rafale_stores.py
Lengths in metres, the nose of a store at Blender +Y (Godot -Z), its axis and middle at the origin.
"""
from math import cos, hypot, pi, radians, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import blf
import bpy
import imbuf
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS

OUTPUT = MODELS / "local" / "rafale_stores.glb"
WIDTH, STRIP = 2048, 256  # Pixels of the sheet: one strip per body, nose left, its belly at the edges.
STRIPS = ["Meteor", "Hammer", "Exocet", "Scalp", "Pylon", "Fins"]
LIGHT, PALE, DARK, STEEL = (.60, .62, .63), (.68, .69, .68), (.13, .14, .15), (.34, .33, .32)
OLIVE, YELLOW, BROWN, BLACK = (.235, .255, .19), (.72, .53, .08), (.25, .13, .07), (.035, .035, .04)
FIN = {"light": 0, "pale": 1, "dark": 2, "olive": 3, "steel": 4, "black": 5}
sheet = np.ones((STRIP * len(STRIPS), WIDTH, 4), dtype=np.float32)
dice = np.random.default_rng(39)


# --- The sheet

def cloud(high, wide, cells):
    """Soft stains, from -1 to 1."""
    coarse = dice.uniform(-1, 1, (max(2, high // cells) + 2, wide // cells + 2))
    y, x = np.linspace(0, coarse.shape[0] - 1.001, high), np.linspace(0, coarse.shape[1] - 1.001, wide)
    j, i = y.astype(int), x.astype(int)
    b, a = (y - j)[:, None], (x - i)[None, :]
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return ((coarse[j][:, i] * (1 - a) + coarse[j][:, i + 1] * a) * (1 - b)
            + (coarse[j + 1][:, i] * (1 - a) + coarse[j + 1][:, i + 1] * a) * b)


class Skin:
    """Paint for one body: `s` runs from the nose in metres, `turn` around it, 0 on top, 1 all round."""
    def __init__(self, name, length, girth, colour):
        row = STRIPS.index(name)
        self.area, self.length = sheet[row * STRIP:(row + 1) * STRIP], length
        self.stretch = (WIDTH / length) / (STRIP / girth)
        self.area[..., :3] = colour

    def x(self, s):
        return int(round(s / self.length * (WIDTH - 1)))

    def band(self, a, b, colour, start=-.5, end=.5):
        self.area[int((start + .5) * STRIP):int((end + .5) * STRIP), self.x(a):self.x(b), :3] = colour

    def seam(self, *stations):
        for s in stations:
            x = self.x(s)
            self.area[:, x:x + 2, :3] *= .45
            self.area[:, x + 2:x + 3, :3] = np.minimum(1, self.area[:, x + 2:x + 3, :3] * 1.25)
            for k in range(12):
                y = int((k + .5) / 12 * STRIP)
                self.area[y - 1:y + 2, x + 8:x + 11, :3] *= .5

    def lid(self, a, b, start, end):
        y0, y1, x0, x1 = int((start + .5) * STRIP), int((end + .5) * STRIP), self.x(a), self.x(b)
        for part in (self.area[y0:y0 + 1, x0:x1], self.area[y1:y1 + 1, x0:x1], self.area[y0:y1, x0:x0 + 2], self.area[y0:y1, x1:x1 + 2]):
            part[..., :3] *= .5

    def text(self, s, turn, words, size, colour):
        """Read from the side, with the nose to the left; `size` in pixels of the sheet."""
        canvas = imbuf.new((1024, 128))
        blf.size(0, 64)
        blf.color(0, 1, 1, 1, 1)
        with blf.bind_imbuf(0, canvas):
            blf.position(0, 8, 40, 0)
            blf.draw_buffer(0, words)
        with canvas.with_buffer() as pixels:
            ink = np.array(pixels)[..., 3].astype(np.float32) / 255
        wide = int(np.nonzero(ink.max(0))[0].max()) + 8
        high, long = max(8, int(size * 2)), max(8, int(wide * size / 64 * self.stretch))
        rows = np.linspace(0, 127, high * 3).astype(int)
        columns = np.linspace(0, wide - 1, long * 3).astype(int)
        ink = ink[rows][:, columns].reshape(high, 3, long, 3).mean((1, 3))[..., None]
        x = self.x(s)
        for side in (-1, 1):
            # The strip climbs the left flank and comes down the right one.
            letters = ink if side < 0 else ink[::-1, ::-1]
            y = int((.5 + side * turn) * STRIP - high / 2)
            part = self.area[y:y + high, x:x + long, :3]
            part[:] = part * (1 - letters) + np.array(colour, dtype=np.float32) * letters

    def age(self, strength=.07):
        stain = cloud(STRIP, WIDTH, 48) * .6 + cloud(STRIP, WIDTH, 12) * .4
        streaks = np.repeat(cloud(STRIP, 64, 6), WIDTH // 64, 1)
        self.area[..., :3] *= (1 + strength * stain + strength * .6 * streaks)[..., None]


def paint_sheet():
    body = Skin("Meteor", 3.67, .56, LIGHT)
    body.band(0, .50, (.80, .79, .74))
    body.band(3.52, 3.67, STEEL)
    for s, colour in ((.98, YELLOW), (2.02, BROWN)):
        body.band(s, s + .05, colour)
    body.seam(.50, .92, 1.42, 1.98, 3.50)
    body.lid(1.05, 1.25, .18, .30)
    body.lid(1.05, 1.25, -.30, -.18)
    body.text(.60, .22, "METEOR", 26, DARK)
    body.text(1.10, .27, "NO STEP", 11, DARK)
    body.age()

    body = Skin("Hammer", 3.10, .78, OLIVE)
    body.band(0, .92, LIGHT)
    body.band(0, .10, DARK)
    body.band(2.16, 3.10, LIGHT)
    body.band(3.02, 3.10, STEEL)
    body.band(1.02, 1.07, YELLOW)
    body.seam(.10, .34, .92, 1.50, 2.16, 2.52, 3.0)
    body.text(1.22, .22, "BLU 111", 20, YELLOW)
    body.text(.46, .22, "AASM", 20, DARK)
    body.lid(2.24, 2.44, .20, .32)
    body.lid(2.24, 2.44, -.32, -.20)
    body.age(.09)

    body = Skin("Exocet", 4.69, 1.09, PALE)
    body.band(0, .72, (.42, .44, .44))
    body.band(4.52, 4.69, STEEL)
    body.band(1.22, 1.29, BROWN)
    body.band(1.05, 1.12, YELLOW)
    body.seam(.72, 1.40, 2.10, 3.36, 4.04, 4.50)
    body.text(1.56, .22, "AM39", 34, BLACK)
    body.text(2.30, .22, "LEVAGE", 13, (.55, .06, .05))
    body.text(3.46, .22, "NE PAS PEINDRE", 10, (.55, .06, .05))
    body.lid(.86, 1.0, .16, .30)
    body.lid(3.56, 3.86, .16, .32)
    body.lid(3.56, 3.86, -.32, -.16)
    body.age()

    body = Skin("Scalp", 5.10, 1.75, (.44, .46, .47))
    body.band(0, .30, (.30, .31, .32))
    body.band(1.72, 1.80, YELLOW)
    body.seam(.30, 1.05, 1.66, 3.10, 4.10, 4.72)
    body.text(1.15, .25, "SCALP EG", 17, BLACK)
    body.text(3.30, .25, "LEVAGE ICI", 9, (.55, .06, .05))
    body.lid(2.30, 2.90, .20, .34)
    body.lid(2.30, 2.90, -.34, -.20)
    body.lid(3.4, 3.9, -.12, .12)
    body.age()

    body = Skin("Pylon", 2.6, .45, (.40, .41, .42))
    body.seam(.4, 1.0, 1.7, 2.3)
    body.lid(.55, .85, .15, .32)
    body.lid(1.2, 1.55, .15, .32)
    body.age(.09)

    row = STRIPS.index("Fins")
    for name, colour in (("light", LIGHT), ("pale", PALE), ("dark", DARK), ("olive", OLIVE), ("steel", STEEL), ("black", BLACK)):
        k = FIN[name]
        patch = sheet[row * STRIP:(row + 1) * STRIP, k * STRIP:(k + 1) * STRIP]
        patch[..., :3] = np.array(colour) * (1 + .035 * cloud(STRIP, STRIP, 40))[..., None]
        patch[118:138, :, :3] *= .93


# --- Shapes: faces of points with their places on the sheet

class Shape:
    def __init__(self):
        self.points, self.faces, self.places = [], [], []

    def face(self, corners, uv):
        start = len(self.points)
        self.points += [tuple(c) for c in corners]
        self.faces.append(tuple(range(start, start + len(corners))))
        self.places += uv

    def loft(self, name, length, rings, start=0.0, closed=True):
        """Rings of points (x, z) at stations s from the nose, painted with the strip of a body."""
        row = STRIPS.index(name)
        count = len(rings[0][1])
        wide = max((ring for _, ring in rings), key=lambda ring: ring[count // 2][1] - ring[0][1])
        steps = [hypot(wide[i][0] - wide[i - 1][0], wide[i][1] - wide[i - 1][1]) for i in [*range(1, count), 0]]
        around = [sum(steps[:i]) / sum(steps) for i in range(count + 1)]
        def corner(j, i):
            s, ring = rings[j]
            x, z = ring[i % count]
            return (x, -s, z), ((s - start) / length, (row + .004 + .992 * around[i]) / len(STRIPS))
        for j in range(len(rings) - 1):
            for i in range(count):
                quad = [corner(j, i), corner(j + 1, i), corner(j + 1, i + 1), corner(j, i + 1)]
                # Tips have no area on one side.
                kept = [q for k, q in enumerate(quad) if (Vector(q[0]) - Vector(quad[k - 1][0])).length > 1e-5]
                if len(kept) > 2:
                    self.face([q[0] for q in kept], [q[1] for q in kept])
        if closed:
            for j, order in ((0, 1), (len(rings) - 1, -1)):
                s, ring = rings[j]
                if hypot(ring[0][0] - ring[count // 2][0], ring[0][1] - ring[count // 2][1]) > .004:
                    cap = [(x, -s, z) for x, z in ring][::order]
                    self.face(cap, [swatch("black", .5, .5)] * count)

    def body(self, name, profile, sides=40):
        """A turned body from pairs of station and radius."""
        def ring(r):
            # Starts below and goes up on the pilot's left, so the middle of a strip is the top.
            return [(-r * sin(2 * pi * i / sides), -r * cos(2 * pi * i / sides)) for i in range(sides)]
        self.loft(name, max(s for s, _ in profile), [(s, ring(r)) for s, r in profile])

    def fin(self, outline, thick, turn, colour, foot=(0, 0)):
        """A wing from its outline in station and reach; it is thick in the middle and sharp around."""
        middle = (sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline))
        out, side = (sin(turn), cos(turn)), (cos(turn), -sin(turn))
        def at(p, lift):
            return (foot[0] + out[0] * p[1] + side[0] * lift, -p[0], foot[1] + out[1] * p[1] + side[1] * lift)
        s0, s1 = min(p[0] for p in outline), max(p[0] for p in outline)
        r0, r1 = min(p[1] for p in outline), max(p[1] for p in outline)
        def uv(p):
            return swatch(colour, .1 + .8 * (p[0] - s0) / (s1 - s0), .1 + .8 * (p[1] - r0) / (r1 - r0))
        crown = [(middle[0] + (p[0] - middle[0]) * .74, p[1] if p[1] < r0 + .02 else middle[1] + (p[1] - middle[1]) * .92) for p in outline]
        count = len(outline)
        for sign in (-1, 1):
            order = 1 if sign < 0 else -1
            self.face([at(p, sign * thick / 2) for p in crown][::order], [uv(p) for p in crown][::order])
            for i in range(count):
                k = (i + 1) % count
                quad = [(outline[i], 0), (outline[k], 0), (crown[k], sign * thick / 2), (crown[i], sign * thick / 2)][::order]
                self.face([at(p, lift) for p, lift in quad], [uv(p) for p, _ in quad])

    def block(self, low, high, colour):
        (x0, y0, z0), (x1, y1, z1) = low, high
        c = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        for quad in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.face([c[i] for i in quad], [swatch(colour, u, v) for u, v in ((.1, .1), (.9, .1), (.9, .9), (.1, .9))])

    def add(self, other, move):
        start = len(self.points)
        self.points += [tuple(move @ Vector(p)) for p in other.points]
        self.faces += [tuple(start + i for i in f) for f in other.faces]
        self.places += other.places

    def build(self, name, materials, middle):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x, y + middle, z) for x, y, z in self.points], [], self.faces)
        layer = mesh.uv_layers.new(name="Sheet")
        layer.data.foreach_set("uv", [c for uv in self.places for c in uv])
        mesh.materials.append(materials)
        part = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(part)
        bpy.context.view_layer.objects.active = part
        weld = part.modifiers.new("weld", 'WELD')
        weld.merge_threshold = .0002
        mesh = bpy.data.meshes.new_from_object(part.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        part.modifiers.clear()
        part.data = mesh
        mesh.name = name
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=radians(32))
        return part


def swatch(colour, u, v):
    return ((FIN[colour] + u) * STRIP / WIDTH, (STRIPS.index("Fins") + v) / len(STRIPS))


def ogive(length, radius, steps=12, tip=0.0):
    """The rounded nose of a missile, from its tip to its full width."""
    return [(length * t, tip + (radius - tip) * (1 - (1 - t) ** 1.85)) for t in (k / steps for k in range(steps + 1))]


def rounded(half_x, half_z, corner, steps=5, x=0.0, z=0.0):
    """A box with round corners as a ring that starts in the middle of its underside."""
    ring = [(x, z - half_z)]
    for cx, cz, start in ((-1, -1, 270), (-1, 1, 180), (1, 1, 90), (1, -1, 0)):
        for k in range(steps):
            a = radians(start - 90 * k / (steps - 1))
            ring.append((x + cx * (half_x - corner) + corner * cos(a), z + cz * (half_z - corner) + corner * sin(a)))
    return ring


def meteor():
    shape, r = Shape(), .089
    shape.body("Meteor", ogive(.62, r) + [(3.42, r), (3.55, .080), (3.67, .066), (3.67, .052), (3.60, .040)])
    for side in (-1, 1):
        # A square intake on each lower flank; it turns into the fairing that carries a fin.
        roll = Matrix.Rotation(side * radians(45), 4, 'Y')
        duct = Shape()
        ring = lambda w, h, c: rounded(w, h, c, x=0, z=-(r + h) + .012)
        duct.loft("Meteor", 3.67, [(1.60, ring(.040, .034, .006)), (1.66, ring(.043, .040, .008)), (2.02, ring(.043, .040, .008)),
                                  (3.20, ring(.040, .036, .010)), (3.48, ring(.022, .014, .006))])
        shape.add(duct, roll)
    for turn in (45, 135, 225, 315):
        low = 90 < turn < 270
        shape.fin([(3.10, r - .01), (3.42, r + (.24 if low else .22)), (3.60, r + (.24 if low else .22)), (3.56, r - .01)],
                  .014, radians(turn), "light")
    for s in (1.30, 2.36):
        shape.block((-.022, -s - .05, r - .01), (.022, -s + .05, r + .016), "steel")
    return shape, 3.67


def hammer():
    shape = Shape()
    shape.body("Hammer", [(0, 0), (.02, .040), (.10, .062), (.34, .084), (.58, .092), (.92, .104), (1.06, .121), (1.24, .134), (1.42, .1365),
                          (1.72, .134), (1.98, .121), (2.16, .106), (2.52, .104), (3.0, .100), (3.02, .078), (3.10, .070), (3.10, .055), (3.02, .045)])
    for turn in (45, 135, 225, 315):
        shape.fin([(.40, .075), (.60, .205), (.70, .205), (.72, .075)], .010, radians(turn), "light")
        shape.fin([(2.34, .095), (2.74, .285), (2.94, .285), (2.98, .095)], .012, radians(turn), "light")
    for s in (1.42, 1.78):
        shape.block((-.016, -s - .02, .12), (.016, -s + .02, .158), "steel")
    return shape, 3.10


def rack():
    """Three of them on one beam: a pair on its flanks and one below."""
    shape = Shape()
    one, length = hammer()
    beam = [(.42, rounded(.012, .02, .008)), (.62, rounded(.05, .07, .02)), (2.44, rounded(.05, .07, .02)), (2.66, rounded(.012, .02, .008))]
    shape.loft("Pylon", 2.6, beam, .3)
    for turn, reach in ((radians(180), .245), (radians(-62), .235), (radians(62), .235)):
        # Each hangs with its lugs towards the beam.
        shape.add(one, Matrix.Translation((sin(turn) * reach, 0, cos(turn) * reach)) @ Matrix.Rotation(turn + pi, 4, 'Y'))
        for s in (1.28, 1.92):
            foot = Matrix.Translation((sin(turn) * .085, 0, cos(turn) * .085)) @ Matrix.Rotation(turn, 4, 'Y')
            block = Shape()
            block.block((-.032, -s - .035, -.02), (.032, -s + .035, .025), "steel")
            shape.add(block, foot)
    return shape, length


def exocet():
    shape, r = Shape(), .174
    shape.body("Exocet", ogive(.78, r, 14) + [(4.42, r), (4.56, .160), (4.69, .150), (4.69, .105), (4.60, .085)], 48)
    for turn in (45, 135, 225, 315):
        shape.fin([(2.02, r - .01), (2.62, r + .33), (3.02, r + .33), (3.10, r - .01)], .022, radians(turn), "pale")
        shape.fin([(4.06, r - .01), (4.22, r + .20), (4.40, r + .20), (4.42, r - .01)], .018, radians(turn), "pale")
    for s in (1.96, 2.72):
        shape.block((-.03, -s - .04, r - .01), (.03, -s + .04, r + .02), "steel")
    return shape, 4.69


def scalp():
    shape = Shape()
    ring = lambda w, h, c, z=0.0: rounded(w, h, c, 6, 0, z)
    shape.loft("Scalp", 5.10, [(0, ring(.035, .012, .008, -.10)), (.10, ring(.10, .05, .03, -.09)), (.36, ring(.17, .115, .06, -.05)),
                              (.80, ring(.235, .19, .09, -.015)), (1.30, ring(.262, .235, .10)), (3.60, ring(.262, .235, .10)),
                              (4.40, ring(.235, .20, .09, .015)), (4.90, ring(.17, .15, .07, .03)), (5.10, ring(.12, .10, .05, .035))])
    # The inlet below, the wings folded back along the shoulders, and the tail.
    shape.loft("Pylon", 2.6, [(2.95, ring(.15, .055, .03, -.27)), (3.05, ring(.155, .06, .03, -.265)), (3.90, ring(.12, .05, .03, -.22)),
                              (4.30, ring(.05, .02, .015, -.16))], 2.9)
    for side in (-1, 1):
        shape.fin([(1.72, 0), (1.80, .13), (3.30, .15), (3.36, 0)], .035, side * radians(90), "dark", (side * .16, .215))
        shape.fin([(4.18, 0), (4.44, .40), (4.74, .40), (4.80, 0)], .026, side * radians(104), "light", (side * .20, .05))
        shape.fin([(4.22, 0), (4.44, .30), (4.72, .30), (4.78, 0)], .024, side * radians(24), "light", (side * .13, .14))
    for s in (2.10, 2.86):
        shape.block((-.03, -s - .05, .22), (.03, -s + .05, .255), "steel")
    return shape, 5.10


def pylon(length, half, deep):
    """A beam with a swept nose and a raised tail; its top at the origin."""
    shape = Shape()
    ring = lambda w, h: rounded(w, h, min(w, h) * .6, 4, 0, -h)
    shape.loft("Pylon", length, [(0, ring(.006, deep * .18)), (length * .12, ring(half * .8, deep * .42)), (length * .22, ring(half, deep / 2)),
                                (length * .78, ring(half, deep / 2)), (length, ring(.008, deep * .26))])
    return shape, length


def material():
    picture = bpy.data.images.new("Rafale stores", WIDTH, STRIP * len(STRIPS))
    picture.pixels.foreach_set(np.clip(sheet, 0, 1).ravel())
    picture.pack()
    paint = bpy.data.materials.new("Rafale stores")
    paint.use_nodes = True
    nodes = paint.node_tree.nodes
    shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    image = nodes.new('ShaderNodeTexImage')
    image.image = picture
    paint.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = .46
    shader.inputs["Metallic"].default_value = 0
    return paint


def draw():
    if not bpy.app.background or bpy.data.filepath:
        raise ValueError("Run in a fresh background session")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint_sheet()
    paint = material()
    for name, (shape, length) in {"Meteor": meteor(), "Hammers": rack(), "Exocet": exocet(), "Scalp": scalp(),
                                  "WingPylon": pylon(2.5, .06, .33), "CentrePylon": pylon(2.3, .06, .26),
                                  "ChinPylon": pylon(1.5, .055, .16)}.items():
        shape.build(name, paint, length / 2)
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder) / OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', export_animations=False,
                                  export_cameras=False, export_lights=False)
        staged.replace(OUTPUT)


if __name__ == "__main__":
    draw()

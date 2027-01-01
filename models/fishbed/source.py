"""The supplied MiG-21bis, taken apart. Metres; x right, y forward, z up; the origin is that of the file.

Its skin is one picture over many loose pieces. The landing gear lies folded inside as pieces of its
own, and the walls of the wells are those faces near the bays that the picture leaves almost black."""
import sys
from copy import copy
from math import pi
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent/'hangar')]
from import_falcon import islands # noqa: E402

SKIN = 'fa929243'


def load(path):
    """All meshes in place, nose to +Y."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    turn = Matrix.Rotation(pi, 4, 'Z')
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if len(meshes) != 25:
        raise ValueError('Expected the MiG-21bis GLB described in models/README.md')
    for o in meshes:
        o.data.transform(turn@o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    return meshes


def skin(o):
    return o.data.materials[0].name.startswith(SKIN)


class Piece:
    """One loose piece: its size in triangles tells it from its neighbours."""

    def __init__(self, name, group, uv, number):
        faces = sorted({f for v in group for f in v.link_faces}, key=lambda f: f.index)
        index = {v: i for i, v in enumerate(group)}
        self.name, self.count = name, len(faces)
        self.v = [v.co.copy() for v in group]
        self.f = [[index[v] for v in f.verts] for f in faces]
        self.uv = [tuple(sum(loop[uv].uv[k] for loop in f.loops)/len(f.loops) for k in (0, 1)) for f in faces]
        self.source = [f[number] for f in faces] # Of the polygons in the mesh it comes from.
        axes = list(zip(*self.v))
        self.low, self.high = [min(a) for a in axes], [max(a) for a in axes]

    def __repr__(self):
        return f'{self.name} {self.count} {[round(a, 3) for a in self.low]} {[round(a, 3) for a in self.high]}'


def pieces(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    number = bm.faces.layers.int.new('number')
    for f in bm.faces:
        f[number] = f.index
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.verts.index_update()
    bm.faces.index_update()
    uv = bm.loops.layers.uv[0]
    found = [Piece(o.name, sorted(g, key=lambda v: v.index), uv, number) for g in islands(bm)]
    bm.free()
    return found


def mirrored(p):
    """The same piece as seen on the other side."""
    twin = copy(p)
    twin.v = [Vector((-v.x, v.y, v.z)) for v in p.v]
    twin.f = [f[::-1] for f in p.f]
    twin.low, twin.high = [-p.high[0], *p.low[1:]], [-p.low[0], *p.high[1:]]
    twin.count = {965: 939}.get(p.count, p.count)
    return twin


def zone(p):
    """Which bay a piece belongs to."""
    (x0, y0, z0), (x1, y1, z1) = p.low, p.high
    if max(abs(x0), abs(x1)) < .3 and y0 > 4.2 and y1 < 5.75 and z1 < .1:
        return 'Nose'
    if y0 > -.7 and y1 < 1.2 and z1 < .3:
        return 'Starboard' if x0 > .15 and x1 < 1.8 else 'Port' if x1 < -.15 and x0 > -1.8 else None
    return None


class Picture:
    def __init__(self, material):
        shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        node = shader.inputs['Base Color'].links[0].from_node
        while node.type != 'TEX_IMAGE':
            node = next(i for i in node.inputs if i.links).links[0].from_node
        w, h = node.image.size
        px = np.zeros(w*h*4, np.float32)
        node.image.pixels.foreach_get(px)
        self.px = px.reshape(h, w, 4)[..., :3]

    def at(self, uv):
        h, w = self.px.shape[:2]
        return self.px[int(uv[1] % 1*h) % h, int(uv[0] % 1*w) % w]

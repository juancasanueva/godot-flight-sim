"""Words of a cockpit as flat cards that show a printed sheet. Letters a few pixels tall break
up when they are drawn as polygons; a sheet with smaller copies of itself keeps them readable.

A kit asks card() for the size of a word, draws its four corners and gives the polygon to
place(). finish() packs the words, renders the sheet and lays the cards on it.
"""
from pathlib import Path
import tempfile

import bpy
import numpy as np

from light_map import SIDE, pack

FINEST = 16 # Pixels per millimetre.
MARGIN = .12 # Of the size of the letters, around a word.
_words = {} # Mesh, corner and size by text, size of the letters and width.
_cards = [] # Polygon and word.


def typeface():
    """Inter comes with Blender and has the Russian letters."""
    found = next((f for f in bpy.data.fonts if f.name.startswith('Inter')), None)
    return found or bpy.data.fonts.load(str(Path(bpy.utils.system_resource('DATAFILES',path='fonts'))/'Inter.woff2'))


def card(text, size, narrow=1.0):
    """Middle offset and extent of a word in millimetres, x to the right and y up."""
    key = (text, round(size,2), narrow)
    if key not in _words:
        font = bpy.data.curves.new('Word','FONT')
        font.font = typeface()
        font.body, font.size, font.align_x, font.align_y = text, size, 'CENTER', 'CENTER'
        font.resolution_u, font.offset, font.fill_mode = 4, .012*size, 'FRONT'
        obj = bpy.data.objects.new('Word',font)
        bpy.context.collection.objects.link(obj)
        mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(font)
        for v in mesh.vertices:
            v.co.x *= narrow
        points = np.array([v.co[:2] for v in mesh.vertices]) if mesh.vertices else np.zeros((1,2))
        edge = MARGIN*size
        low, high = points.min(0)-edge, points.max(0)+edge
        _words[key] = mesh, low, high-low
    _, low, extent = _words[key]
    return key, low+extent/2, extent


def place(polygon, key):
    """The corners of the polygon go lower left, lower right, upper right, upper left."""
    _cards.append((polygon,key))


def finish(mesh, path):
    """Print the sheet, and turn the cards of a finished mesh into pieces of it. Their paints
    get names that start with 'Print'."""
    if not _cards:
        return
    keys = sorted({key for _,key in _cards})
    sizes = np.array([_words[key][2] for key in keys])
    low, high = 1.0, float(FINEST)
    if pack(sizes, high) is None:
        for _ in range(10):
            middle = (low+high)/2
            low, high = (low,middle) if pack(sizes, middle) is None else (middle,high)
    else:
        low = high
    corners = dict(zip(keys,pack(sizes, low)))
    layer = mesh.uv_layers['Surface'].data
    prints = {}
    for polygon,key in _cards:
        x, y = corners[key]
        w, h = _words[key][2]*low
        poly = mesh.polygons[polygon]
        for loop,(a,b) in zip(poly.loop_indices,((0,0),(1,0),(1,1),(0,1))):
            layer[loop].uv = (x+a*w)/SIDE, (y+b*h)/SIDE
        i = poly.material_index
        if i not in prints:
            twin = mesh.materials[i].copy()
            twin.name = 'Print '+mesh.materials[i].name
            mesh.materials.append(twin)
            prints[i] = len(mesh.materials)-1
        poly.material_index = prints[i]
    render(corners, low, path)
    print('# print: %d words, %d cards, %.1f pixels a millimetre' % (len(keys),len(_cards),low))


def render(corners, scale, path):
    """White words on a clear sheet, seen straight from above."""
    scene = bpy.data.scenes.new('Print')
    glow = bpy.data.materials.new('Ink')
    nodes = glow.node_tree.nodes
    nodes.clear()
    light, out = nodes.new('ShaderNodeEmission'), nodes.new('ShaderNodeOutputMaterial')
    glow.node_tree.links.new(light.outputs[0],out.inputs[0])
    for key,(x,y) in corners.items():
        word, low, _ = _words[key]
        word.materials.clear()
        word.materials.append(glow)
        for poly in word.polygons:
            poly.material_index = 0
        obj = bpy.data.objects.new('Word',word)
        obj.location = (x/scale-low[0],y/scale-low[1],0)
        scene.collection.objects.link(obj)
    lens = bpy.data.cameras.new('Print')
    lens.type, lens.ortho_scale = 'ORTHO', SIDE/scale
    eye = bpy.data.objects.new('Print',lens)
    eye.location = (SIDE/scale/2,SIDE/scale/2,10)
    scene.collection.objects.link(eye)
    scene.camera = eye
    scene.render.engine = 'CYCLES'
    scene.cycles.device, scene.cycles.samples, scene.cycles.max_bounces = 'CPU', 24, 0
    scene.cycles.use_denoising = scene.cycles.use_adaptive_sampling = False
    scene.render.resolution_x = scene.render.resolution_y = SIDE
    scene.view_settings.view_transform = 'Raw'
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    scene.render.image_settings.quality = 92
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True,scene=scene.name)
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj)
    bpy.data.scenes.remove(scene)

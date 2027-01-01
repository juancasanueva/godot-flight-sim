"""Bake how light travels in a finished cockpit: skylight from five sides, the light that
surfaces pass on to each other, and the lamps under the hood.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/cockpit_light.py -- fulcrum [samples[@pixels]] [part ...]

Reads the four <jet>_<part>.glb with their UV set 'Light' and writes models/interior/light/:
  <jet>_<part>_sky.webp    light of an even sky; alpha: the share that comes from above
  <jet>_<part>_sky_sides.webp  shares that come from the left, right, front; alpha: rear
  <jet>_<part>_bounce.webp, _bounce_sides.webp  the same for light that surfaces pass on
  <jet>_<part>_lamps.webp  the lamps under the hood and along the walls; alpha: open, not in a corner
  <jet>_<part>_edges.webp  normals with rounded edges; alpha: the edges themselves
Colours are stored as square roots. <jet>_shade.glb is what casts shadows, without its small pieces.
"""
import json
import struct
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).parent
argv = sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0, str(HERE))
from light_map import CARDS
JET = argv[0]
SAMPLES, SIDE = [int(v) for v in ((argv[1] if len(argv) > 1 else '48')+'@2048').split('@')[:2]] # A quarter of the pixels do for a look.
PARTS = ('front','sides','canopy','seat')
WANTED = argv[2:] or PARTS
# Lobes of the sky, squared cosines about each axis: x right, y forward, z up.
LOBES = {'up': (0,0,1), 'left': (-1,0,0), 'right': (1,0,0), 'front': (0,1,0), 'rear': (0,-1,0)}
# For each jet: the top of its dark skin, which is the height of its sills, and its floodlights:
# right, forward, up, what each points at, and its power. Every light has a twin on the left,
# which may point at a place of its own.
RIMS = {'fulcrum': -.262, 'viper': -.42, 'warthog': -.365, 'strike': -.47, 'tomcat': -.42, 'eagle': -.47, 'hornet': -.35, 'flanker': -.262, 'kurnass': -.355, 'raptor': -.25, 'typhoon': -.30, 'gripen': -.30, 'lightning': -.42, 'felon': -.262, 'mirage': -.49, 'flagon': -.30, 'widow': -.56, 'rafale': -.31, 'fishbed': -.30}
FLOODS = {
    'fulcrum': [((.17,.60,-.115),(.12,.70,-.42),1.,(-.10,.70,-.42)),((.40,.20,-.24),(.36,.02,-.5),.8),((.40,-.15,-.24),(.36,-.2,-.5),.6)],
    'viper': [((.27,.59,-.15),(.20,.74,-.40),1.),((.10,.64,-.36),(.0,.72,-.60),.35),((.43,.33,-.41),(.42,.40,-.66),.8),((.45,-.02,-.42),(.40,.02,-.70),.8)],
    'warthog': [((.20,.62,-.15),(.17,.75,-.36),1.),((.12,.62,-.40),(.0,.74,-.58),.35),((.39,.45,-.40),(.40,.56,-.64),.8),((.40,.04,-.42),(.40,.04,-.70),.8)],
    'strike': [((.25,.62,-.20),(.20,.75,-.38),1.),((.13,.62,-.40),(.0,.70,-.56),.35),((.395,.45,-.53),(.46,.55,-.76),.8),((.395,.05,-.53),(.46,.05,-.78),.8)],
    'tomcat': [((.27,.60,-.33),(.20,.76,-.46),1.),((.13,.62,-.42),(.0,.72,-.60),.35),((.38,.46,-.50),(.36,.56,-.64),.8),((.38,.05,-.50),(.31,.05,-.70),.8)],
    'eagle': [((.27,.62,-.21),(.22,.75,-.38),1.),((.13,.64,-.40),(.0,.72,-.56),.35),((.395,.45,-.53),(.46,.55,-.76),.8),((.395,.05,-.53),(.46,.05,-.78),.8)],
    'hornet': [((.235,.64,-.165),(.19,.74,-.36),1.),((.12,.62,-.39),(.0,.74,-.60),.35),((.372,.42,-.437),(.30,.50,-.66),.8),((.385,.03,-.447),(.31,.04,-.66),.8)],
    'flanker': [((.226,.385,-.225),(-.08,.60,-.44),.8),((.24,.50,-.085),(.20,.66,-.30),1.),((.41,.30,-.285),(.37,.36,-.56),.8),((.41,-.02,-.285),(.36,-.06,-.59),.8)],
    'kurnass': [((.215,.585,-.115),(.16,.70,-.40),1.),((.12,.63,-.33),(.0,.70,-.56),.4),((.352,.46,-.375),(.30,.56,-.62),.8),((.365,.02,-.375),(.32,.04,-.64),.8)],
    'raptor': [((.262,.60,-.135),(.20,.72,-.40),1.),((.12,.59,-.33),(.0,.66,-.60),.4),((.43,.42,-.34),(.35,.48,-.61),.8),((.43,.02,-.34),(.35,.02,-.61),.8)],
    'typhoon': [((.235,.585,-.14),(.20,.72,-.40),1.),((.12,.565,-.31),(.0,.66,-.56),.4),((.405,.42,-.37),(.33,.50,-.62),.8),((.415,.02,-.385),(.35,.04,-.66),.8)],
    'gripen': [((.215,.60,-.155),(.20,.68,-.38),1.),((.10,.57,-.262),(.0,.58,-.46),.4),((.42,.42,-.375),(.36,.50,-.62),.8),((.425,.02,-.38),(.37,.04,-.68),.8)],
    'lightning': [((.22,.57,-.185),(.20,.70,-.42),1.),((.12,.50,-.40),(.0,.63,-.60),.4),((.44,.42,-.50),(.38,.50,-.66),.8),((.445,.02,-.43),(.38,.06,-.68),.8)],
    'felon': [((.27,.385,-.225),(-.06,.62,-.42),.8),((.24,.50,-.085),(.20,.66,-.30),1.),((.43,.30,-.285),(.37,.36,-.56),.8),((.43,-.02,-.285),(.36,-.06,-.59),.8)],
    'mirage': [((.255,.50,-.30),(.17,.64,-.42),1.),((.10,.50,-.40),(.0,.60,-.62),.35),((.385,.42,-.565),(.33,.50,-.66),.8),((.392,.04,-.555),(.33,.04,-.69),.8)],
    'widow': [((.26,.63,-.19),(.22,.72,-.35),1.),((.13,.60,-.42),(.0,.68,-.62),.35),((.50,.42,-.67),(.42,.50,-.85),.8),((.51,.02,-.66),(.42,.04,-.85),.8)],
    'flagon': [((.255,.47,-.08),(.18,.60,-.32),1.),((.13,.47,-.40),(.04,.60,-.62),.35),((.345,.44,-.36),(.35,.54,-.62),.8),((.345,.04,-.36),(.36,.06,-.62),.8)],
    'fishbed': [((.26,.46,-.09),(.18,.62,-.34),1.),((.14,.46,-.40),(.04,.60,-.60),.35),((.29,.42,-.25),(.42,.48,-.58),1.1),((.29,.10,-.25),(.42,.12,-.58),1.1)],
    'rafale': [((.20,.455,-.150),(.20,.51,-.27),1.),((.31,.385,-.185),(.33,.42,-.35),.7),((.105,.385,-.385),(.02,.43,-.52),.35),((.41,.20,-.345),(.35,.24,-.60),.8),((.425,-.10,-.365),(.36,-.06,-.66),.8)],
}
# Handles that spend the flight away from where they are modelled, and how far they turn.
TURNED = {'viper': {'Handle GEAR': -.34}, 'warthog': {'Handle GEAR': -.34}, 'strike': {'Handle GEAR': -.34}, 'tomcat': {'Handle GEAR': -.34}, 'eagle': {'Handle GEAR': -.34},
    'hornet': {'Handle GEAR': -.34, 'Handle HOOK': -.34}, 'flanker': {'Handle GEAR': -.34}, 'kurnass': {'Handle GEAR': -.34},
    'raptor': {'Handle GEAR': -.34, 'Handle HOOK': -.34}, 'typhoon': {'Handle GEAR': -.34}, 'gripen': {'Handle GEAR': -.34},
    'lightning': {'Handle GEAR': -.34}, 'felon': {'Handle GEAR': -.34}, 'mirage': {'Handle GEAR': -.34}, 'flagon': {'Handle GEAR': -.34}, 'widow': {'Handle GEAR': -.34}, 'rafale': {'Handle GEAR': -.34}, 'fishbed': {'Handle GEAR': -.34}}
# The brightest place of a part under the lamps counts as 1. Little of their light falls on the
# floor of the F-14 and the cushions of the Gripen, whose pale color would shine: how far below 1 its brightest place stays.
FAINT = {('tomcat','seat'): .25, ('gripen','seat'): .5}
# Thick pipes overhang the consoles of the Su-35 and its deep blue passes little light on, where
# photographs still show the paint: how much its darkest places gain, and the light up to which they do.
LIFT = {('flanker','front'): (4,.12), ('flanker','sides'): (6.5,.16), ('flanker','seat'): (6,.12), ('flanker','canopy'): (2.2,.12),
        ('kurnass','front'): (5.5,.15), ('kurnass','sides'): (5,.15), ('kurnass','seat'): (5,.13), ('kurnass','canopy'): (6.5,.16),
        ('raptor','front'): (4,.12), ('raptor','sides'): (4.5,.15), ('raptor','seat'): (4.5,.13), ('raptor','canopy'): (5,.15),
        ('typhoon','front'): (4,.12), ('typhoon','sides'): (4.5,.15), ('typhoon','seat'): (4.5,.13), ('typhoon','canopy'): (5,.15),
        ('gripen','front'): (5.5,.14), ('gripen','sides'): (6,.17), ('gripen','seat'): (5.5,.15), ('gripen','canopy'): (6.5,.17),
        ('lightning','front'): (5,.14), ('lightning','sides'): (5.5,.16), ('lightning','seat'): (5.5,.15), ('lightning','canopy'): (6,.16),
        ('felon','front'): (5,.14), ('felon','sides'): (5.5,.16), ('felon','seat'): (5.5,.15), ('felon','canopy'): (3.5,.13),
        ('mirage','front'): (5,.14), ('mirage','sides'): (5.5,.16), ('mirage','seat'): (5.5,.15), ('mirage','canopy'): (5,.15),
        ('flagon','front'): (8,.17), ('flagon','sides'): (5.5,.16), ('flagon','seat'): (5.5,.15), ('flagon','canopy'): (6.5,.16),
        ('widow','front'): (5,.14), ('widow','sides'): (5.5,.16), ('widow','seat'): (5.5,.15), ('widow','canopy'): (5,.15),
        ('rafale','front'): (5,.14), ('rafale','sides'): (5.5,.16), ('rafale','seat'): (5.5,.15), ('rafale','canopy'): (5,.15),
        ('fishbed','front'): (3,.11), ('fishbed','sides'): (2.5,.10), ('fishbed','seat'): (2.5,.10), ('fishbed','canopy'): (2.5,.10)}
CLEAR = {'Combiner', 'Glass edge', 'Clear lid', 'Smoked glass'}
ROUND = .0013 # Radius of the edges, metres.
BASE = .44 # Mean of the paint textures that multiply a tint.


def colours(path):
    data = path.read_bytes()
    size, = struct.unpack('<I', data[12:16])
    found = {}
    for mat in json.loads(data[20:20+size])['materials']:
        look = mat.get('pbrMetallicRoughness', {})
        k = BASE if 'baseColorTexture' in look else 1
        found[mat['name']] = [c*k for c in look.get('baseColorFactor',[1,1,1,1])[:3]]
    return found


def load(part):
    """One object with the paints of a part as plain diffuse surfaces."""
    path = HERE/f'{JET}_{part}.glb'
    tints = colours(path)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    fresh = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.select_all(action='DESELECT')
    meshes = [o for o in fresh if o.type == 'MESH']
    for o in meshes:
        o.select_set(True)
        o.data = o.data.copy()
        if o.name in TURNED.get(JET,{}):
            o.rotation_mode = 'XYZ'
            o.rotation_euler.rotate_axis('X',TURNED[JET][o.name])
            bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.join()
    whole = bpy.context.view_layer.objects.active
    whole.name = part
    whole.data.uv_layers.active_index = 1
    clear = []
    for slot in whole.material_slots:
        source = slot.material
        name = source.name.split('.')[0]
        if name in CLEAR or name.startswith(CARDS):
            clear.append(slot.slot_index)
        rgb = tints.get(name) or next((c for n,c in tints.items() if n.split('.')[0] == name), (.2,.2,.2))
        plain = bpy.data.materials.new('Bake '+name)
        nodes = plain.node_tree.nodes
        nodes.clear()
        out, coat = nodes.new('ShaderNodeOutputMaterial'), nodes.new('ShaderNodeBsdfDiffuse')
        coat.inputs[0].default_value = (*rgb,1)
        plain.node_tree.links.new(coat.outputs[0],out.inputs[0])
        slot.material = plain
    import bmesh
    cut = bmesh.new()
    cut.from_mesh(whole.data)
    # Screws and such share one point of the sheet with what carries them, which has to stay clear.
    spot = cut.loops.layers.uv[1]
    small = [f for f in cut.faces if all((loop[spot].uv-f.loops[0][spot].uv).length < 1e-6 for loop in f.loops)]
    bmesh.ops.delete(cut, geom=list({f for f in cut.faces if f.material_index in clear} | set(small)), context='FACES')
    cut.to_mesh(whole.data)
    cut.free()
    return whole


def hull():
    """The dark skin of the aircraft below the sills, so that light only enters by the canopy."""
    corners = [(x,y,z) for z in (-1.2,RIMS[JET]) for x,y in ((-.62,-1),(.62,-1),(.62,1.12),(-.62,1.12))]
    mesh = bpy.data.meshes.new('Hull')
    mesh.from_pydata(corners, [], [(0,1,2,3)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    mesh.materials.append(bpy.data.materials.new('Hull'))
    mesh.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02,.02,.02,1)
    bpy.context.collection.objects.link(bpy.data.objects.new('Hull',mesh))


def sky():
    world = bpy.data.worlds.new('Lobe')
    bpy.context.scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    where = nodes.new('ShaderNodeTexCoord')
    dot = nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    top = nodes.new('ShaderNodeMath')
    top.operation = 'MAXIMUM'
    top.inputs[1].default_value = 0
    square = nodes.new('ShaderNodeMath')
    square.operation = 'POWER'
    square.inputs[1].default_value = 2
    back, out = nodes.new('ShaderNodeBackground'), nodes.new('ShaderNodeOutputWorld')
    links.new(where.outputs['Generated'],dot.inputs[0])
    links.new(dot.outputs['Value'],top.inputs[0])
    links.new(top.outputs[0],square.inputs[0])
    links.new(square.outputs[0],back.inputs['Strength'])
    links.new(back.outputs[0],out.inputs[0])
    return dot.inputs[1], back


def lamps():
    """Small floodlights under the hood and along the walls."""
    found = []
    pairs = []
    for place,aim,power,*other in FLOODS[JET]:
        pairs.append(((-place[0],*place[1:]),other[0] if other else (-aim[0],*aim[1:]),power))
        pairs.append((place,aim,power))
    for (x,y,z),aim,power in pairs:
        light = bpy.data.lights.new('Flood','AREA')
        light.shape = 'DISK'
        light.size = .03
        light.energy = power
        light.spread = 2.6
        o = bpy.data.objects.new('Flood',light)
        o.location = (x,y,z)
        o.rotation_euler = (Vector(aim)-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler()
        bpy.context.collection.objects.link(o)
        found.append(o)
    return found


def bake(whole, passes=None):
    """Bake one kind of light on a part, or what its materials glow with, as floats."""
    image = bpy.data.images.new('Bake', SIDE, SIDE, alpha=False, float_buffer=True, is_data=True)
    for slot in whole.material_slots:
        nodes = slot.material.node_tree.nodes
        node = nodes.get('Target') or nodes.new('ShaderNodeTexImage')
        node.name = 'Target'
        node.image = image
        nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    whole.select_set(True)
    bpy.context.view_layer.objects.active = whole
    kind = {'type': 'DIFFUSE', 'pass_filter': passes} if passes else {'type': 'EMIT'}
    bpy.ops.object.bake(**kind, margin=6, margin_type='EXTEND', use_clear=True)
    values = np.empty(SIDE*SIDE*4, np.float32)
    image.pixels.foreach_get(values)
    bpy.data.images.remove(image)
    return clean(values.reshape(SIDE,SIDE,4)[:,:,:3])


def clean(values):
    """Take the grain out of a bake."""
    source = bpy.data.images.new('Grain', SIDE, SIDE, alpha=False, float_buffer=True, is_data=True)
    source.pixels.foreach_set(np.dstack([values,np.ones((SIDE,SIDE),np.float32)]).ravel())
    tree = bpy.data.node_groups.new('Clean','CompositorNodeTree')
    tree.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    look, smooth, out = (tree.nodes.new(k) for k in ('CompositorNodeImage','CompositorNodeDenoise','NodeGroupOutput'))
    look.image = source
    tree.links.new(look.outputs[0],smooth.inputs[0])
    tree.links.new(smooth.outputs[0],out.inputs[0])
    scene.compositing_node_group = tree
    with tempfile.TemporaryDirectory() as folder:
        scene.render.filepath = folder+'/clean.exr'
        bpy.ops.render.render(write_still=True)
        done = bpy.data.images.load(scene.render.filepath)
        done.colorspace_settings.name = 'Non-Color'
        result = np.empty(SIDE*SIDE*4, np.float32)
        done.pixels.foreach_get(result)
    scene.compositing_node_group = None
    for thing in (done,source):
        bpy.data.images.remove(thing)
    bpy.data.node_groups.remove(tree)
    return np.maximum(result.reshape(SIDE,SIDE,4)[:,:,:3],0)


def shapes(whole):
    """Normals that round off the edges, where the edges are, and how open each place is."""
    outs = []
    for slot in whole.material_slots:
        nodes, links = slot.material.node_tree.nodes, slot.material.node_tree.links
        glow = nodes.new('ShaderNodeEmission')
        out = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
        outs.append((links, out, out.inputs[0].links[0].from_socket))
        links.new(glow.outputs[0],out.inputs[0])
        bevel = nodes.new('ShaderNodeBevel')
        bevel.samples = 8
        bevel.inputs['Radius'].default_value = ROUND
        half = nodes.new('ShaderNodeVectorMath')
        half.operation = 'MULTIPLY_ADD'
        half.inputs[1].default_value = half.inputs[2].default_value = (.5,.5,.5)
        links.new(bevel.outputs[0],half.inputs[0])
        links.new(half.outputs[0],glow.inputs[0])
        near, inner = nodes.new('ShaderNodeAmbientOcclusion'), nodes.new('ShaderNodeAmbientOcclusion')
        near.inputs['Distance'].default_value = .022
        inner.inside = True
        inner.inputs['Distance'].default_value = .0035
        both = nodes.new('ShaderNodeCombineXYZ')
        links.new(near.outputs['AO'],both.inputs[0])
        links.new(inner.outputs['AO'],both.inputs[1])
        slot.material['both'] = both.name
        slot.material['glow'] = glow.name
    turned = bake(whole)
    for slot in whole.material_slots:
        tree = slot.material.node_tree
        tree.links.new(tree.nodes[slot.material['both']].outputs[0],tree.nodes[slot.material['glow']].inputs[0])
    both = bake(whole)
    for links, out, socket in outs:
        links.new(socket,out.inputs[0])
    return np.dstack([turned[:,:,0],turned[:,:,2],1-turned[:,:,1]]), np.clip((1-both[:,:,1])*1.6-.12,0,1)*(turned.sum(2) > 0), both[:,:,0]


def casters(wholes):
    """One mesh of everything that throws a shadow worth seeing."""
    import bmesh
    from light_map import pieces
    bpy.ops.object.select_all(action='DESELECT')
    copies = []
    for whole in wholes.values():
        mesh = whole.data.copy()
        cut = bmesh.new()
        cut.from_mesh(mesh)
        bmesh.ops.remove_doubles(cut, verts=cut.verts, dist=1e-6) # The file splits them.
        cut.to_mesh(mesh)
        group = pieces(mesh)
        low, high = {}, {}
        for poly,key in zip(mesh.polygons,group):
            for v in poly.vertices:
                p = mesh.vertices[v].co
                low[key] = [min(a,b) for a,b in zip(low.get(key,p),p)]
                high[key] = [max(a,b) for a,b in zip(high.get(key,p),p)]
        cut.faces.ensure_lookup_table()
        bmesh.ops.delete(cut, geom=[f for f,key in zip(cut.faces,group) if max(b-a for a,b in zip(low[key],high[key])) < .016], context='FACES')
        cut.to_mesh(mesh)
        cut.free()
        while mesh.uv_layers:
            mesh.uv_layers.remove(mesh.uv_layers[0])
        copy = bpy.data.objects.new('Shade',mesh)
        bpy.context.collection.objects.link(copy)
        copy.select_set(True)
        copies.append(copy)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    shade = bpy.context.view_layer.objects.active
    shade.data.materials.clear()
    print('# shade: %d triangles' % sum(len(p.vertices)-2 for p in shade.data.polygons))
    bpy.ops.export_scene.gltf(filepath=str(HERE/f'{JET}_shade.glb'), export_format='GLB', use_selection=True, export_yup=True, export_normals=False)
    bpy.data.objects.remove(shade)


def store(title, rgb, alpha):
    image = bpy.data.images.new(title, SIDE, SIDE, alpha=True, is_data=True)
    # The format drops the colour of clear pixels.
    whole = np.dstack([rgb,np.maximum(alpha,.02)]).astype(np.float32).clip(0,1)
    image.alpha_mode = 'CHANNEL_PACKED'
    image.pixels.foreach_set(whole.ravel())
    folder = HERE/'light'
    folder.mkdir(exist_ok=True)
    image.filepath_raw = str(folder/f'{JET}_{title}.webp')
    image.file_format = 'WEBP'
    image.save(quality=92)
    bpy.data.images.remove(image)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = False
scene.cycles.max_bounces = scene.cycles.diffuse_bounces = 5
scene.cycles.sample_clamp_indirect = 4
scene.render.bake.use_pass_color = False
scene.render.resolution_x = scene.render.resolution_y = SIDE
scene.render.image_settings.file_format = 'OPEN_EXR'
scene.view_settings.view_transform = 'Raw'
scene.camera = bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye'))
scene.collection.objects.link(scene.camera)
wholes = {part: load(part) for part in PARTS}
casters(wholes)
hull()
axis, background = sky()
floods = lamps()
GREY = np.array([.2126,.7152,.0722], np.float32)
for part in WANTED:
    whole = wholes[part]
    for flood in floods:
        flood.hide_render = True
    clock = time.time()
    direct, passed = {}, {}
    for name,way in LOBES.items():
        axis.default_value = way
        direct[name] = bake(whole,{'DIRECT'})
        passed[name] = bake(whole,{'INDIRECT'})
        print('# %s %s %.0f s, mean %.3f + %.3f' % (part,name,time.time()-clock,direct[name].mean(),passed[name].mean()), flush=True)
    for title,lobes in (('sky',{k: direct[k]+passed[k] for k in LOBES}),('bounce',passed)):
        total = sum(lobes.values())
        shares = {k: (v@GREY)/np.maximum(total@GREY,1e-4) for k,v in lobes.items()}
        if (JET,part) in LIFT:
            gain, reach = LIFT[JET,part]
            total = total*(1+gain*np.exp(-(total@GREY)/reach))[:,:,None]
        store(f'{part}_{title}', np.sqrt(total), shares['up'])
        store(f'{part}_{title}_sides', np.dstack([shares['left'],shares['right'],shares['front']]), shares['rear'])
    for flood in floods:
        flood.hide_render = False
    background.inputs['Color'].default_value = (0,0,0,1)
    glow = bake(whole,{'DIRECT','INDIRECT'})
    background.inputs['Color'].default_value = (1,1,1,1)
    print('# %s lamps, 99%% %.3f' % (part,np.percentile(glow,99)))
    normals, edges, spaces = shapes(whole)
    store(f'{part}_edges', normals, edges)
    store(f'{part}_lamps', np.sqrt(glow/max(1e-6,np.percentile(glow,99.7))*FAINT.get((JET,part),1)), spaces)

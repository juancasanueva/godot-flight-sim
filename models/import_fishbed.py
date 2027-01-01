"""Rig OUTPISTON's MiG-21bis for Skyline Flight. See models/README.md.

WORK names the directory where models/fishbed/gear.py left the landing gear and its texture sheets."""
import os
import sys
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent/'fishbed')]
import finish # noqa: E402
import source # noqa: E402
import gear # noqa: E402
import wells # noqa: E402
from import_falcon import MODELS # noqa: E402
from import_raptor import extract # noqa: E402
from import_typhoon import join # noqa: E402

OUTPUT = MODELS/'local'/'fishbed.glb'
# The middle between probe and fin at zero, the wheels on the floor.
SHIFT = Vector((0, -.85, -2-gear.GROUND))
FLIP = Matrix.Diagonal((-1, 1, 1, 1))
HINGES = {
    'Rudder': (0, -4.735, .778),
    'Stabilator': (.47, -5.00, .08), 'Aileron': (1.992, -1.850, -.109), 'Flap': (.640, -1.577, -.067),
    'FrontBrake': (.271, 3.040, -.515), 'BellyBrake': (0, -.420, -.600),
}


def moving(p):
    """Control surface that a loose piece of the skin belongs to, on the starboard side or in the middle."""
    (x0, y0, z0), (x1, y1, z1), n = p.low, p.high, p.count
    if n == 132 and y1 < -4.6 and z1 > 2:
        return 'Rudder'
    if n == 884 and x0 > 0 or n == 152 and x0 > 1.7 and y1 < -6:
        return 'Stabilator'
    if n == 144 and x0 > 1.9 and y1 < -1.7 or n == 24 and x0 > 1.95 and -2.1 < y0 < -1.8:
        return 'Aileron'
    if n in (98, 180) and x0 > 0 and y1 < -1.5 and y0 > -2.3 or n == 24 and .6 < x0 < 1.92 and -1.6 < y0 < -1.5:
        return 'Flap'
    if n == 992 and x0 > 0:
        return 'FrontBrake'
    if n == 2265 or n == 312 and y1 < -.8 and z1 < -.6 and x0 > -.05:
        return 'BellyBrake'
    return None


def take_apart(meshes, picture):
    """Faces of every skin mesh, sorted into nodes. Those of the folded gear go, but for the outsides of its doors."""
    groups = {}
    for o in meshes:
        sorted_ = {}
        for p in source.pieces(o):
            for side, twin in (('Starboard', p), ('Port', source.mirrored(p))):
                node = gear.classify(twin)
                if node:
                    name = node.replace('Starboard', side) if side == 'Port' else node
                    if node == 'NoseDoor' and side == 'Port':
                        name = 'NoseDoorPort'
                    keep = gear.outer(twin, picture)
                    sorted_.setdefault(name if keep else None, set()).update(p.source[i] for i in keep)
                    sorted_.setdefault(None, set()).update(set(p.source)-{p.source[i] for i in keep})
                    break
                kind = moving(twin)
                if kind:
                    name = kind if kind in ('Rudder', 'BellyBrake') else side+kind
                    sorted_.setdefault('Fishbed'+name, set()).update(p.source)
                    break
            else:
                walls = wells.dark(p, picture) if not source.zone(p) else set()
                frame = p.count in (222, 464)
                sorted_.setdefault(None, set()).update(p.source[i] for i in walls)
                sorted_.setdefault('FishbedFrame' if frame else 'FishbedBody', set()).update(
                    s for i, s in enumerate(p.source) if i not in walls)
        for name, faces in sorted_.items():
            if name and faces:
                groups.setdefault(name, []).append(extract(o, name+'Part', faces))
    return groups


def one(name, parts):
    part = join(parts[0], *parts[1:]) if len(parts) > 1 else parts[0]
    part.name = name
    part.data.name = name
    return part


def sheet(material, work, name):
    """Colour, relief and the sheet of occlusion, roughness and metal."""
    material.name = 'Fishbed'+name.capitalize()
    material.use_nodes = True
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def picture(suffix, data):
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load(str(work/f'{name}{suffix}.webp'))
        node.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        return node.outputs['Color']
    tree.links.new(picture('', False), shader.inputs['Base Color'])
    relief = tree.nodes.new('ShaderNodeNormalMap')
    tree.links.new(picture('_normal', True), relief.inputs['Color'])
    tree.links.new(relief.outputs[0], shader.inputs['Normal'])
    parts = tree.nodes.new('ShaderNodeSeparateColor')
    tree.links.new(picture('_orm', True), parts.inputs[0])
    tree.links.new(parts.outputs[1], shader.inputs['Roughness'])
    tree.links.new(parts.outputs[2], shader.inputs['Metallic'])
    group = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    group.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    settings = tree.nodes.new('ShaderNodeGroup')
    settings.node_tree = group
    tree.links.new(parts.outputs[0], settings.inputs['Occlusion'])


def mirror(mesh, name, signs=False):
    """The port twin of a mesh. signs: every loose plate turns instead, so that its lettering stays readable."""
    count = len(mesh.polygons)
    co = np.zeros(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)*(-1, 1, 1)
    corner = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', corner)
    normal = np.zeros(len(mesh.loops)*3, np.float32)
    mesh.corner_normals.foreach_get('vector', normal)
    uv = np.zeros(len(mesh.loops)*2, np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', uv)
    assert len(mesh.loops) == count*3
    back = lambda a, n: a.reshape(-1, 3, n)[:, ::-1].reshape(-1, n)
    corner, normal, uv = back(corner, 1).ravel(), back(normal, 3)*(-1, 1, 1), back(uv, 2)
    if signs: # Turned round in its own plane, a plate keeps its outline and reads the right way again.
        for plate in np.unique(np.round(co[:, 1]*4)):
            here = np.round(co[:, 1]*4) == plate
            co[here, 1] = co[here, 1].min()+co[here, 1].max()-co[here, 1]
        corner, normal, uv = back(corner, 1).ravel(), back(normal, 3)*(1, -1, 1), back(uv, 2)
    twin = bpy.data.meshes.new(name)
    twin.from_pydata(co.tolist(), [], corner.reshape(-1, 3).tolist())
    twin.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
    twin.polygons.foreach_set('use_smooth', [True]*count)
    twin.normals_split_custom_set(normal.tolist())
    for material in mesh.materials:
        twin.materials.append(material)
    return twin


def landing_gear(work, skins):
    """The painted gear with the outsides of its doors, and its twin on the port side."""
    scene, nodes = bpy.context.scene, {}
    for name in ('gear', 'wells'):
        before = set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(work/f'{name}.glb'))
        new = [o for o in scene.objects if o not in before]
        sheet(new[0].data.materials[0], work, name)
        for o in new:
            o.data.materials[0] = new[0].data.materials[0]
            o.data.uv_layers[0].name = 'UVMap'
        nodes.update({o.name: o for o in new})
    world = {name: gear.NODES[name][0] for name in nodes}
    twins = [n for n in nodes if n.startswith('Starboard')]+['NoseDoor', 'Marks']
    for name in twins:
        new = name.replace('Starboard', 'Port') if name.startswith('Starboard') else name+'Port'
        twin = bpy.data.objects.new(new, mirror(nodes[name].data, new, name == 'Marks'))
        scene.collection.objects.link(twin)
        nodes[new], world[new] = twin, FLIP@world[name]
    wheel_wells(nodes, world, scene)
    parents = {name: parent for name, (_, parent) in gear.NODES.items()}
    for name, o in nodes.items():
        key = name.replace('Port', 'Starboard') if name.startswith('Port') else name.removesuffix('Port')
        parent = parents.get(key)
        if name.startswith('Port') and parent and parent.startswith('Starboard'):
            parent = parent.replace('Starboard', 'Port')
        o.parent = nodes[parent] if parent else None
        o.matrix_parent_inverse = Matrix()
        o.matrix_local = Matrix.Translation(world[name]-(world[parent] if parent else Vector())+(Vector() if parent else SHIFT))
    bpy.context.view_layer.update()
    for name, parts in skins.items():
        node = name.removesuffix('Port') if name == 'NoseDoorPort' else name
        pose = gear.POSES[node.replace('Port', 'Starboard') if node.startswith('Port') else node]
        if name.endswith('Port') or name.startswith('Port'):
            pose = FLIP@pose@FLIP
        part = one(name+'Skin', parts)
        part.data.transform(Matrix.Translation(-world[name])@pose)
        part.parent = nodes[name].parent
        part.matrix_parent_inverse = Matrix()
        part.matrix_local = nodes[name].matrix_local
        bpy.context.view_layer.update()
        join(nodes[name], part)
    return [o for o in nodes.values()]


def wheel_wells(nodes, world, scene):
    """Both sides in one mesh. The nose bay lies in the middle and stays single."""
    whole = []
    for name in ('Walls', 'Wells'):
        mesh = nodes[name].data
        side = extract(nodes[name], name+'Side', {f.index for f in mesh.polygons if f.center.y < 3})
        twin = bpy.data.objects.new(name+'Twin', mirror(side.data, name+'Twin'))
        scene.collection.objects.link(twin)
        bpy.data.objects.remove(side)
        whole += [nodes.pop(name), twin]
    whole += [nodes.pop('Marks'), nodes.pop('MarksPort')]
    bpy.context.view_layer.update()
    for o in whole:
        o.parent = None
        o.matrix_world = Matrix()
    nodes['FishbedWells'] = one('FishbedWells', whole)
    world['FishbedWells'] = Vector()


def surfaces(groups):
    for name, parts in groups.items():
        part = one(name, parts)
        key = name.removeprefix('Fishbed')
        side = -1 if key.startswith('Port') else 1
        at = Vector(HINGES.get(key.removeprefix('Port').removeprefix('Starboard'), (0, 0, 0)))*1
        at.x *= side
        part.data.transform(Matrix.Translation(-at))
        part.location = at+SHIFT
        yield part


def pane(material, name, colour, alpha):
    material.name = name
    shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for key, value in (('Base Color', (*colour, 1)), ('Alpha', alpha), ('Metallic', 0), ('Roughness', .1)):
        for link in shader.inputs[key].links:
            material.node_tree.links.remove(link)
        shader.inputs[key].default_value = value


def crew(scene):
    bpy.ops.import_scene.gltf(filepath=str(MODELS/'jet.glb'))
    offset = Vector((0, 3.36, .47))+SHIFT-scene.objects['Pilot'].location
    for name in ('Pilot', 'Helmet'):
        scene.objects[name].location += offset
        yield scene.objects[name]


def convert(path, work):
    if not bpy.app.background or bpy.data.filepath or path == OUTPUT.resolve():
        raise ValueError('Run in a fresh background session with the original MiG-21bis GLB')
    meshes = {int(o.name.split('_')[1].split('.')[0]): o for o in source.load(path)}
    scene = bpy.context.scene
    for o in meshes.values():
        while len(o.data.uv_layers) > 1:
            o.data.uv_layers.remove(o.data.uv_layers[-1])
        o.data.uv_layers[0].name = 'UVMap'
    skins = [o for o in meshes.values() if source.skin(o)]
    picture = source.Picture(skins[0].data.materials[0])
    groups = take_apart(skins, picture)
    outsides = {n: groups.pop(n) for n in list(groups) if not n.startswith('Fishbed')}
    # Glass: the hood and its periscope, the windscreen, and the panes of the sight.
    glass = meshes[24]
    sorted_ = {}
    for p in source.pieces(glass):
        name = {166: 'FishbedCanopy', 6: 'FishbedCanopy', 127: 'FishbedWindscreen', 46: 'FishbedWindscreen', 30: 'FishbedLamps'}.get(p.count, 'Sight')
        sorted_.setdefault(name, set()).update(p.source)
    panes = {name: extract(glass, name, faces) for name, faces in sorted_.items()}
    pane(glass.data.materials[0], 'Glass', (.055, .12, .15), .3)
    lamps = bpy.data.materials['Glass'].copy()
    pane(lamps, 'Lamps', (.72, .79, .84), .35)
    panes['FishbedLamps'].data.materials[0] = lamps
    groups['FishbedBody'] += [meshes[16], meshes[22]]
    groups['FishbedFrame'].append(meshes[18])
    groups['FishbedDeck'] = [meshes[20], meshes[8], panes.pop('Sight')]
    for name, part in panes.items():
        groups[name] = [part]
    # Hangers and a tank, each at a point of its own. The game puts them where the player wants them.
    for name, o, at in (('FishbedCenterPylon', meshes[12], (0, .78, -.62)), ('FishbedTank', meshes[30], (2.653, -.65, -.585)),
                        ('FishbedPylon', meshes[54], (2.65, -.90, -.13))):
        part = extract(o, name, {f.index for f in o.data.polygons if name != 'FishbedPylon' or o.data.vertices[f.vertices[0]].co.x > 0})
        part.data.transform(Matrix.Translation(-Vector(at)))
        groups[name] = [part]
    parts = [*landing_gear(work, outsides), *surfaces(groups), *crew(scene)]
    for o in parts:
        if o.name in ('FishbedCenterPylon', 'FishbedTank', 'FishbedPylon'):
            o.location = (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
        for a in [a.name for a in o.data.attributes if a.name == 'number']:
            o.data.attributes.remove(o.data.attributes[a])
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder)/OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', use_selection=True, export_animations=False,
                                  export_tangents=True, export_cameras=False, export_lights=False)
        finish.treat(staged)
        staged.replace(OUTPUT)
    for o in sorted(parts, key=lambda o: o.name):
        low = [min(c) for c in zip(*(o.matrix_world@Vector(b) for b in o.bound_box))]
        high = [max(c) for c in zip(*(o.matrix_world@Vector(b) for b in o.bound_box))]
        print('#', o.name, len(o.data.polygons), [round(x, 2) for x in low], [round(x, 2) for x in high])
    if os.environ.get('SCENE'):
        for o in [o for o in scene.objects if o not in parts]:
            bpy.data.objects.remove(o)
        bpy.ops.wm.save_as_mainfile(filepath=os.environ['SCENE'])


if __name__ == '__main__':
    convert(Path(sys.argv[sys.argv.index('--')+1]).resolve(), Path(os.environ['WORK']))

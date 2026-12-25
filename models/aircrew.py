"""The pilots: a scanned person in flight suit, G-suit, vest, harness, helmet and mask.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/aircrew.py -- ROCKETBOX SCANS [step ...]

ROCKETBOX is a folder with the needed files of the Microsoft Rocketbox avatars (MIT licence) in
the layout of that repository: Construction_Male_03, Construction_Male_07 and the clip named in
models/pilot/figure.py. SCANS holds the CC0 surfaces of ambientCG listed in
models/hangar/vehicles_surface.py. Steps: mesh, bake, look (all by default); what comes between
the steps is kept in WORK, a directory of the environment.

Writes models/aircrew.glb with FlightSuit and FlightHelmet, whose origins are the two pivots of
the original aircraft exports, the textures in models/pilot, and models/source/Aircrew.blend with
the same person on full legs for models/ejection.py.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE/'pilot'), str(HERE/'hangar')]
ROCKETBOX, SCANS, *STEPS = sys.argv[sys.argv.index('--')+1:]
sys.argv = [*sys.argv[:sys.argv.index('--')+1], ROCKETBOX] # crew.py reads its folder from here.

import bmesh # noqa: E402
import bpy # noqa: E402
import numpy as np # noqa: E402
from mathutils import Matrix, Vector # noqa: E402

import crew # noqa: E402
import figure # noqa: E402
import gear # noqa: E402
import helmet # noqa: E402
import sheet # noqa: E402
from kit import Ground, Kit # noqa: E402

STEPS = STEPS or ['mesh', 'bake', 'look']
WORK = Path(os.environ.get('WORK', '.'))
CUT = -.455 # Below this the seat hides the legs.
BODY = dict(scan='Male_03', cloth=(.084, .089, .062), shirt=(.020, .021, .022), boots=.1, polish=(.075, .073, .070), grease=.10, gloves=((.040, .043, .034), (.118, .114, .102)))
FACE = dict(scan='Male_07', forehead=.7825)
CLIP, MOMENT = 'm_sit_chair_idle_neutral_01', 10


def only(body, slot):
    """Keep the faces of one material."""
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.material_index != slot], context='FACES')
    for f in mesh.faces:
        f.material_index = 0
    mesh.to_mesh(body.data)
    mesh.free()
    while len(body.data.materials) > 1:
        body.data.materials.pop(index=len(body.data.materials)-1)


def scanned(look, slot):
    """A figure with one material on its skeleton; charts keep the coarse mesh for painting."""
    skeleton, body, slots = figure.load(look['scan'])
    only(body, slots.index(slot))
    charts = body.data.copy()
    crew.refine(body)
    return skeleton, body, charts


def link(name, mesh):
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def shade(ob, slot):
    """Occlusion of cloth or skin with all the gear in place."""
    return crew.occlusion(ob, [slot])[slot]


def material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_backface_culling = True
    return m


def dressed(name, parts, at=Vector()):
    """Join parts, given as (object, material), to one mesh around a pivot."""
    copies = []
    for ob, look in parts:
        copy = link(name, ob.data.copy())
        copy.vertex_groups.clear()
        mesh = copy.data
        n = len(mesh.loops)
        uv, bend = np.empty(n*2, np.float32), np.zeros((n, 2), np.float32)
        source = mesh.uv_layers['Sheet'] if 'Sheet' in mesh.uv_layers else mesh.uv_layers[0] if mesh.uv_layers else None
        if source:
            source.data.foreach_get('uv', uv)
        else:
            uv[:] = .5
        if 'bend' in mesh.attributes:
            index = np.empty(n, np.int32)
            mesh.loops.foreach_get('vertex_index', index)
            bend[:, 0] = sheet.read(mesh, 'bend', len(mesh.vertices), 1)[index]
        while mesh.uv_layers:
            mesh.uv_layers.remove(mesh.uv_layers[0])
        for key, data in (('UVMap', uv), ('Bend', bend)):
            mesh.uv_layers.new(name=key).data.foreach_set('uv', data.ravel())
        for key in [a.name for a in mesh.attributes if a.name in ('finish', 'part', 'group', 'bend')]:
            mesh.attributes.remove(mesh.attributes[key])
        mesh.materials.clear()
        mesh.materials.append(material(look))
        mesh.polygons.foreach_set('material_index', [0]*len(mesh.polygons))
        mesh.transform(Matrix.Translation(-at))
        copies.append(copy)
    crew.select(*copies)
    if len(copies) > 1:
        bpy.ops.object.join()
    copies[0].name = copies[0].data.name = name
    return copies[0]


def trimmed(ob, name):
    """Without what lies below the seat, and without flaps too small to see."""
    copy = link(name, ob.data.copy())
    mesh = bmesh.new()
    mesh.from_mesh(copy.data)
    bmesh.ops.bisect_plane(mesh, geom=mesh.verts[:]+mesh.edges[:]+mesh.faces[:], plane_co=(0, 0, CUT), plane_no=(0, 0, -1), clear_outer=True)
    mesh.to_mesh(copy.data)
    mesh.free()
    return copy


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    crew.OUT = HERE/'pilot'
    skeleton, body, face_charts = scanned(FACE, 'head')
    head_mesh = figure.upright(body, skeleton)
    for ob in (skeleton, body):
        bpy.data.objects.remove(ob)
    skeleton, body, charts = scanned(BODY, 'body')
    figure.rest_frame(skeleton, CLIP, MOMENT)
    figure.pose(skeleton, figure.SEATED)
    seat = figure.to_seat(skeleton)
    joints = {b.name[6:]: seat@b.head for b in skeleton.pose.bones}
    seated = figure.freeze(body, skeleton)
    head = link('Head', head_mesh)

    kit = Kit(sheet.NAMES)
    kit.node('Suit')
    ground = gear.grounds(seated, 0)
    skin = Ground([v.co.copy() for v in head_mesh.vertices], [tuple(p.vertices) for p in head_mesh.polygons])
    gear.build(kit, ground, joints)
    gear.scarf(kit, skin)
    kit.node('Helmet')
    shell = helmet.shell(kit)
    pane, faces = helmet.visor(kit, shell)
    helmet.mask(kit, skin, shell, *gear.plug(ground['torso']))
    room = min(helmet.radius((v.co-helmet.CENTRE).normalized())-(v.co-helmet.CENTRE).length for v in head_mesh.vertices if helmet.inside(v.co))
    assert room > .010, 'the shell needs room for its padding'
    parts = sheet.meshes(kit)
    mesh = bpy.data.meshes.new('Visor')
    mesh.from_pydata([tuple(p) for p in pane], [], faces)
    mesh.shade_smooth()
    layer = mesh.uv_layers.new(name='Sheet') # Across and up the pane.
    for loop in mesh.loops:
        layer.data[loop.index].uv = helmet.across(loop.vertex_index)
    visor = link('Visor', mesh)

    others = [seated, head, visor]
    if 'bake' in STEPS:
        sheet.bake(kit, list(parts.values()), others, WORK, 'gear')
        np.save(WORK/'body_ao.npy', shade(seated, 'body'))
        np.save(WORK/'head_ao.npy', shade(head, 'head'))
        for key, ob in parts.items():
            uv = np.empty(len(ob.data.loops)*2, np.float32)
            ob.data.uv_layers['Sheet'].data.foreach_get('uv', uv)
            np.save(WORK/f'{key}_uv.npy', uv)
    else: # The places on the sheet as they were baked.
        for key, ob in parts.items():
            ob.data.uv_layers['Sheet'].data.foreach_set('uv', np.load(WORK/f'{key}_uv.npy'))
    if 'look' in STEPS:
        looks(skeleton, charts, face_charts)
    if 'mesh' in STEPS:
        export(kit, skeleton, body, seated, head, visor, parts, seat)


def looks(skeleton, charts, face_charts):
    body = link('charts', charts)
    prefix, source = crew.dress('pilot', BODY, body, ['body'], skeleton, {'body': .42+.58*np.load(WORK/'body_ao.npy')})
    scans = crew.PEOPLE/f"Construction_{FACE['scan']}/Textures"
    crew.face('pilot', FACE, 'm107', scans, link('face', face_charts), ['head'], {'head': .35+.65*np.load(WORK/'head_ao.npy')})
    sheet.paint(HERE/'pilot', WORK, Path(SCANS), 'gear')
    for name in ('charts', 'face'):
        bpy.data.objects.remove(bpy.data.objects[name])


def export(kit, skeleton, body, seated, head, visor, parts, seat):
    mesh = bmesh.new() # Nothing of the head shows under the shell; the scan keeps bits of skin elsewhere.
    mesh.from_mesh(head.data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if helmet.inside(f.calc_center_median()) or f.calc_center_median().z < .10], context='FACES')
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if not v.link_faces], context='VERTS')
    mesh.to_mesh(head.data)
    mesh.free()
    crown = [(head, 'Face'), (parts['Helmet'], 'Gear'), (visor, 'Visor')]
    helm = dressed('FlightHelmet', crown, figure.NECK)
    helm.location = figure.NECK
    suit = dressed('FlightSuit', [(trimmed(seated, 'legs'), 'Suit'), (trimmed(parts['Suit'], 'wear'), 'Gear')])
    dressed('Seated', [(seated, 'Suit'), (parts['Suit'], 'Gear'), *crown])
    hang(skeleton, body, seated, parts, crown, seat)
    for ob in [o for o in bpy.data.objects if o.name not in ('FlightSuit', 'FlightHelmet', 'Seated', 'Hanging')]:
        bpy.data.objects.remove(ob)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for ob in bpy.data.objects:
        ob.data.validate()
        print(f'# {ob.name}: {sum(len(p.vertices)-2 for p in ob.data.polygons)} triangles', [round(v, 3) for v in ob.dimensions])
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'source/Aircrew.blend'), compress=True, copy=True)
    crew.select(suit, helm)
    bpy.ops.export_scene.gltf(filepath=str(HERE/'aircrew.glb'), export_format='GLB', export_yup=True, use_selection=True,
        export_image_format='NONE', export_animations=False, export_tangents=True)


def hang(skeleton, body, seated, parts, crown, seat):
    """The same person hanging from the parachute. The gear follows the nearest cloth."""
    before = {b.name: seat@b.matrix for b in skeleton.pose.bones}
    figure.rest_frame(skeleton, CLIP, MOMENT)
    figure.pose(skeleton, figure.HANGING)
    moves = {b.name: np.array(seat@b.matrix@before[b.name].inverted()) for b in skeleton.pose.bones}
    loose = figure.freeze(body, skeleton)
    mesh = parts['Suit'].data
    badge = sheet.NAMES.index('badge')
    sewn = {v for p, f in zip(mesh.polygons, mesh.attributes['finish'].data) if f.value == badge for v in p.vertices}
    wear = figure.carry(parts['Suit'], seated, loose, moves, sewn)
    dressed('Hanging', [(loose, 'Suit'), (wear, 'Gear'), *crown])


main()

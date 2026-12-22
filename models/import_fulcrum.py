"""Fit the original MiG-29 GLB to Skyline Flight's local presentation rig."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS, split_gear

OUTPUT = MODELS / "local" / "fulcrum.glb"
# Turn +X to Blender +Y (Godot -Z), centre the airframe and set the
# main tires on the studio floor. Apply this same transform to all pylons.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -3.39785),
                (0, 0, .1, -.132), (0, 0, 0, 1)))
PARTS = {
    "airframe_0": "Body",
    "canopy_1": "Canopy",
    "cockpit_2": "Deck",
    "hud_3": "Hud",
    "instrGlass_4": "Lenses",
    "landingOff_5": "Closed",
    "landingOn_6": "Open",
    "landingOnLight_7": "Lamps",
    "rails_8": "Rails",
}


def gear_part(group):
    x, y, z = zip(*(v.co for v in group))
    center = (min(x) + max(x)) / 2
    if min(y) > 0:
        # Compress the nose oleo without shifting its upper mount, lamp
        # or doors. Both tires share one axle; the mudguard stays fixed.
        for v in group:
            v.co.z += .103 * max(0, min(1, (-v.co.z - 1.0) / .5))
        if min(z) < -2.09:
            return "NoseWheel", Vector((0, 1.475, -1.722))
        if abs(center) > .23 and min(z) > -.8:
            return "NoseDoor", Vector((.24, 1, -.29))
        return "NoseGear", Vector((0, 1.7, -.18))

    side = 1 if center > 0 else -1
    label = "Starboard" if side > 0 else "Port"
    if min(z) < -1.95:
        return label + "Wheel", Vector((side * 1.648, -2.189, -1.624))
    if max(y) > -1 or abs(center) > 1.58 or min(y) < -2.88:
        return label + "Door", Vector((side * 1.68, -1.9, -.08))
    return label + "Gear", Vector((side * 1.45, -2.50, -.12))


def landing_gear(source, lamps):
    # glTF splits vertices along UV and normal seams. Reconnect only the
    # deployed assembly so the Falcon splitter can identify whole tires.
    mesh = bmesh.new()
    mesh.from_mesh(source.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=.00001)
    mesh.to_mesh(source.data)
    mesh.free()
    yield from split_gear(source, gear_part)

    # The donor batches the three clear lenses separately from their mounts.
    bpy.ops.object.select_all(action='DESELECT')
    lamps.select_set(True)
    bpy.context.view_layer.objects.active = lamps
    bpy.ops.mesh.separate(type='LOOSE')
    for lamp in bpy.context.selected_objects:
        x = lamp.data.vertices[0].co.x
        leg = "Nose" if abs(x) < .5 else ("Port" if x < 0 else "Starboard")
        lamp.name = leg + "Lamp"
        mount = "Gear" if leg == "Nose" else "Door"
        lamp.parent = bpy.context.scene.objects[leg + mount]
        lamp.location = -lamp.parent.location
        yield lamp


def convert(source):
    if source == OUTPUT.resolve():
        raise ValueError("Supply the original MiG-29 GLB, not the converted aircraft")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != {
            "MiG-29-" + key for key in PARTS}:
        raise ValueError("Expected the nine-part MiG-29 GLB described in models/README.md")
    for obj in meshes:
        obj.name = "Fulcrum" + PARTS[obj.parent.name.removeprefix("MiG-29-")]
        # All three texture maps use UV0. Extra donor UVs become custom
        # vertex channels that Godot cannot replay when splitting panels.
        layers = obj.data.uv_layers
        while len(layers) > 1:
            layers.remove(layers[-1])
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)

    # The source HUD exports as an opaque green rectangle in front of the pilot.
    hud = objects["FulcrumHud"].active_material
    hud.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .27
    hud.surface_render_method = 'BLENDED'
    gear = objects["FulcrumOpen"]
    lamps = objects["FulcrumLamps"]
    parts = [obj for obj in meshes if obj not in (gear, lamps)]
    parts.extend(landing_gear(gear, lamps))

    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    for name in ("Pilot", "Helmet"):
        crew = objects[name]
        crew.location += Vector((0, -.49, .19))
        parts.append(crew)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    OUTPUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder) / OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', use_selection=True,
                                  export_animations=False, export_tangents=True,
                                  export_cameras=False, export_lights=False)
        staged.replace(OUTPUT)


if __name__ == "__main__":
    convert(Path(sys.argv[sys.argv.index("--") + 1]).resolve())

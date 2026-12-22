"""Fit bohmerang's Saab JAS 39 Gripen to Skyline Flight. See models/README.md."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_lightning import split
from import_raptor import extract

OUTPUT = MODELS / "local" / "gripen.glb"
# Turn +X into Blender +Y (Godot -Z). Keep all fixed pylons in body space.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -3.112),
                (0, 0, .1, .01322), (0, 0, 0, 1)))
PARTS = {
    "Gripen-airframe_0": "Skin",
    "Gripen-canopy_1": "Glass",
    "Gripen-cockpit_2": "Cockpit",
    "Gripen-hud_3": "Hud",
    "Gripen-landingOff_4": "GripenClosed",
    "Gripen-landingOn_5": "Open",
}
HINGES = {
    "NoseGear": (0, 3.24, -.47), "NoseDoor": (0, 3.41, -.71),
    "PortGear": (-1.20, -1.99, -.33), "PortDoor": (-1.47, -1.32, -.29),
    "StarboardGear": (1.20, -1.99, -.33), "StarboardDoor": (1.47, -1.32, -.29),
}


def gear_part(x, y, z):
    if min(y) > 0:
        if min(z) < -1.9:
            return "NoseWheel"
        # Forward leaf and the two panels behind the strut.
        if max(y) < 3.1 or (min(y) > 3.41 and max(x) - min(x) > .4):
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.95 or (min(map(abs, x)) > 1.42 and max(z) < -1.6):
        return leg + "Wheel"  # Tire and outboard hubcap
    if min(map(abs, x)) < .83 or max(map(abs, x)) > 1.4:
        return leg + "Door"
    return leg + "Gear"


def landing_gear(objects):
    parts = split(objects["Open"], gear_part)
    if set(parts) != set(HINGES) | {"NoseWheel", "PortWheel", "StarboardWheel"}:
        raise ValueError("Unexpected Gripen undercarriage")
    # The donor has 68 mm of nose-up rake. Extend the oleo, leaving
    # its upper mount, lamp and doors in place.
    shift = -2 - min(v.co.z for v in parts["NoseWheel"].data.vertices)
    parts["NoseWheel"].data.transform(Matrix.Translation((0, 0, shift)))
    for v in parts["NoseGear"].data.vertices:
        v.co.z += shift * min(1, max(0, (-v.co.z - 1.0) / .4))
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(a) + max(a)) / 2 for a in axes]
        else:
            part.location = HINGES[name]
        part.data.transform(Matrix.Translation(-part.location))
        yield part
    lamps = split(objects["Lamps"], lambda x, y, z: (
        "NoseLamp" if min(y) > 0 else "PortLamp" if max(x) < 0 else "StarboardLamp"))
    for name, lamp in lamps.items():
        lamp.parent = parts[name.removesuffix("Lamp") + "Gear"]
        lamp.location = -lamp.parent.location
        yield lamp


def cockpit_part(x, y, z):
    # The inner surround, front bow, handles and mirrors move with the glass.
    surround = max(x) - min(x) > .79 and min(z) > .17
    fittings = min(y) > 3.29 and max(y) < 3.58 and min(z) > .23
    return "GripenFrame" if surround or fittings else "GripenDeck"


def cockpit(objects):
    glass = split(objects["Glass"], lambda x, y, z: (
        "GripenWindscreen" if max(y) > 4 else "GripenCanopy"))
    yield from glass.values()
    parts = split(objects["Cockpit"], cockpit_part)
    # The painted sill, outer bows and narrow strip over the pilot's head
    # belong to the airframe material, not the inner cockpit batch.
    skin = objects["Skin"]
    rim = {v.index for v in skin.data.vertices
           if abs(v.co.x) < .401 and 1.817 < v.co.y < 3.629 and v.co.z > .22}
    faces = {f.index for f in skin.data.polygons if rim.issuperset(f.vertices)}
    if len(faces) != 114:
        raise ValueError("Unexpected Gripen canopy seam")
    yield extract(skin, "GripenBody", set(range(len(skin.data.polygons))) - faces)
    frame = extract(skin, "OuterFrame", faces)
    hud = objects["Hud"]
    # The source exports an opaque white HUD in front of the pilot.
    hud.active_material.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .25
    hud.active_material.surface_render_method = 'BLENDED'
    for part, detail in ((parts["GripenFrame"], frame), (parts["GripenDeck"], hud)):
        bpy.ops.object.select_all(action='DESELECT')
        part.select_set(True)
        detail.select_set(True)
        bpy.context.view_layer.objects.active = part
        bpy.ops.object.join()
        yield part
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 3.015, .255)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        objects[name].location += offset
        yield objects[name]


def convert(source):
    if not bpy.app.background or bpy.data.filepath or source == OUTPUT.resolve():
        raise ValueError("Run in a fresh background session with the original Gripen GLB")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != 7 or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the Gripen GLB described in models/README.md")
    for obj in meshes:
        # The deployed assembly has two materials under the same source node.
        obj.name = "Lamps" if obj.active_material.name == "Gripen-landinglights" else PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["GripenClosed"], *landing_gear(objects), *cockpit(objects)]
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

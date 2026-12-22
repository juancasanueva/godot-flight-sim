"""Rig bohmerang's Eurofighter Typhoon for Skyline Flight. See models/README.md."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_lightning import split
from import_raptor import extract

OUTPUT = MODELS / "local" / "typhoon.glb"
# Nose +X to Blender +Y (Godot -Z), midpoint at zero, nose tire on the floor.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.73825),
                (0, 0, .1, .4099), (0, 0, 0, 1)))
PARTS = {
    "Airframe_0": "Skin", "Canopy_1": "Glass", "Cockpit_2": "Cockpit",
    "HUD_3": "Hud", "InstrGlass_4": "Lenses", "LandingOff_5": "TyphoonClosed",
    "LandingOn_6": "Open", "LandingLight_7": "Lamps", "WeaponRails_8": "Rails",
}
HINGES = {
    "NoseGear": (0, 2.445, -.43), "NoseDoor": (-.186, 1.72, -.50),
    "TyphoonBrake": (0, 1.648, 1.31), "TyphoonRudder": (0, -5.753, 1.235),
}
for side, sign in (("Port", -1), ("Starboard", 1)):
    HINGES[side + "Gear"] = (sign * 1.86, -1.57, -.04)
    HINGES[side + "Door"] = (sign * .204, -1.43, -.397)
    HINGES["Typhoon" + side + "Canard"] = (sign * .55, 4.97, .50)
    HINGES["Typhoon" + side + "Elevon"] = (sign * 1.216, -4.286, .066)


def pivot(part):
    part.location = HINGES[part.name]
    part.data.transform(Matrix.Translation(-part.location))
    return part


def join(part, *details):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in (part, *details):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = part
    bpy.ops.object.join()
    return part


def gear_part(x, y, z):
    if min(y) > 0:
        if min(z) < -1.95:
            return "NoseWheel"
        if max(x) < -.10:
            return "NoseDoor"
        return "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if min(z) < -1.9 or (min(map(abs, x)) > 2 and max(z) < -1.4):
        return leg + "Wheel"  # Tire and outer hub
    # Inboard leaf pivots separately; the outer cover and lamp follow the strut.
    return leg + ("Door" if max(map(abs, x)) < .6 else "Gear")


def landing_gear(objects):
    parts = split(objects["Open"], gear_part)
    for leg in ("Nose", "Port", "Starboard"):
        wheel = parts[leg + "Wheel"]
        # Extend the mains by 81 mm below the lights, not the whole aircraft:
        # the supplied rails must retain their five-degree nose-down incidence.
        shift = -2 - min(v.co.z for v in wheel.data.vertices)
        wheel.data.transform(Matrix.Translation((0, 0, shift)))
        for v in parts[leg + "Gear"].data.vertices:
            v.co.z += shift * min(1, max(0, (-v.co.z - .95) / .37))
        axes = zip(*(v.co for v in wheel.data.vertices))
        wheel.location = [(min(a) + max(a)) / 2 for a in axes]
        wheel.data.transform(Matrix.Translation(-wheel.location))
    for name, part in parts.items():
        if name in HINGES:
            pivot(part)
        yield part
    lamps = split(objects["Lamps"], lambda x, y, z: "PortLamp" if max(x) < 0 else "StarboardLamp")
    for name, lamp in lamps.items():
        lamp.parent = parts[name.removesuffix("Lamp") + "Gear"]
        lamp.location = -lamp.parent.location
        yield lamp


def flight_part(x, y, z):
    side = "Port" if max(x) < 0 else "Starboard"
    if min(y) > 3.8 and max(map(abs, x)) > 1.8:
        return "Typhoon" + side + "Canard"
    if min(z) > 1 and max(z) > 3.4 and max(y) < -5.7 and min(y) < -7.7 and max(y) > -6:
        return "TyphoonRudder"
    if min(z) > 1 and max(x) > .39 and max(y) < 1.73 and min(y) < -.35:
        return "TyphoonBrake"
    # Moving halves of the two actuator fairings under each wing.
    if max(y) < -4.24 and min(y) < -4.86 and 1.96 < min(map(abs, x)) < 3.6:
        return "Typhoon" + side + "Elevon"
    return "Fixed"


def airframe(objects):
    surfaces = split(objects["Skin"], flight_part)
    fixed = surfaces.pop("Fixed")
    # The elevon skins and painted canopy bows share vertices with the body.
    # Split the former at the three spanwise ribs, excluding the wingtip pods.
    faces = set(range(len(fixed.data.polygons)))
    for side, sign in (("Port", -1), ("Starboard", 1)):
        ribs = {v.index for v in fixed.data.vertices
                if 1.215 < sign * v.co.x < 5.135 and -5.19 < v.co.y < -4.28 and v.co.z > .01}
        panels = {f.index for f in fixed.data.polygons if ribs.issuperset(f.vertices)
                  and any(fixed.data.vertices[i].co.y < -4.97 for i in f.vertices)}
        if len(panels) != 16:
            raise ValueError(f"Unexpected {side} elevon seam: {len(panels)} faces")
        join(surfaces["Typhoon" + side + "Elevon"], extract(fixed, side + "Panels", panels))
        faces -= panels
    rim = {v.index for v in fixed.data.vertices
           if 1.75 < v.co.y < 4.49 and abs(v.co.x) < .45 and v.co.z > 1.145}
    bows = {f.index for f in fixed.data.polygons if rim.issuperset(f.vertices)}
    frame = extract(fixed, "OuterFrame", bows)
    body = extract(fixed, "TyphoonBody", faces - bows)

    # The donor omits the second station of each wing. Copy its adjacent rail
    # and keep the original pylon, fittings, UVs and cant together.
    rails = objects["Rails"]
    middle = []
    for side, sign in (("Port", -1), ("Starboard", 1)):
        outer = {f.index for f in rails.data.polygons if sign * f.center.x > 3}
        rail = extract(rails, side + "Rail", outer)
        rail.data.transform(Matrix.Translation((-sign * 1.006, 1.16, -.041)))
        middle.append(rail)
    yield join(body, rails, *middle)
    for part in surfaces.values():
        yield pivot(part)
    yield from cockpit(objects, frame)


def cockpit_part(x, y, z):
    surround = max(x) - min(x) > .89 and max(y) < 4.7
    fittings = min(y) > 4.25 and max(y) < 4.45 and min(z) > 1.2
    handles = min(map(abs, x)) > .36 and min(z) > 1.11 and max(y) < 4.25
    return "TyphoonFrame" if surround or fittings or handles else "TyphoonDeck"


def cockpit(objects, frame):
    glass = split(objects["Glass"], lambda x, y, z: (
        "TyphoonWindscreen" if max(y) > 5 else "TyphoonCanopy"))
    yield from glass.values()
    parts = split(objects["Cockpit"], cockpit_part)
    hud = objects["Hud"]
    hud.active_material.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .25
    hud.active_material.surface_render_method = 'BLENDED'
    yield join(parts["TyphoonDeck"], hud, objects["Lenses"])
    yield join(parts["TyphoonFrame"], frame)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 3.895, 1.30)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        objects[name].location += offset
        yield objects[name]


def convert(source):
    if not bpy.app.background or bpy.data.filepath or source == OUTPUT.resolve():
        raise ValueError("Run in a fresh background session with the original Typhoon GLB")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the Typhoon GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["TyphoonClosed"], *landing_gear(objects), *airframe(objects)]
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

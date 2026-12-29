"""Rig bohmerang's Rafale M for Skyline Flight. See models/README.md."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_lightning import split
from import_raptor import extract
from import_typhoon import join

OUTPUT = MODELS / "local" / "rafale.glb"
# Nose +X to Blender +Y (Godot -Z), midpoint at zero, the main wheels on the floor.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.8835),
                (0, 0, .1, .1999), (0, 0, 0, 1)))
PARTS = {
    "Rafale-airframe_0": "Skin", "Rafale-canopy_1": "Glass", "Rafale-cockpit_2": "Cockpit",
    "Rafale-hud_3": "Hud", "Rafale-instrGlass_4": "Lenses", "Rafale-landingOff_5": "RafaleClosed",
    "Rafale-landingOn_6": "Open", "Rafale-landingOnLight_7": "NoseLamp",
    "Rafale-Rails_8": "Rails", "Rafale-Pods_9": "Tanks",
}
HINGES = {
    "NoseGear": (0, 3.49, -.22), "NoseDoor": (0, 3.27, -.24), "RafaleNoseCover": (.32, 4.26, -.25),
    "RafaleRudder": (0, -5.575, 1.151), "RafaleHook": (0, -4.285, -.598),
}
for side, sign in (("Port", -1), ("Starboard", 1)):
    HINGES[side + "Gear"] = (sign * .97, -1.975, .10)
    HINGES[side + "Door"] = (sign * .90, -2.30, -.36)
    HINGES["Rafale" + side + "Cover"] = (sign * .09, -.85, -.30)
    HINGES["Rafale" + side + "Canard"] = (sign * 1.17, 1.46, .64)
    HINGES["Rafale" + side + "Elevon"] = (sign * 1.335, -4.302, .10)
SEAM = 1.335  # Where the paint ends the elevon beside the fuselage.
SINK = .3324  # The nose wheels hang this much below the main ones; its piston slides in.


def pivot(part):
    part.location = HINGES[part.name]
    part.data.transform(Matrix.Translation(-part.location))
    return part


def gear_part(x, y, z):
    near = min(map(abs, x))
    if min(y) > 1.5:
        if min(z) < -2 and max(y) - min(y) > .4 or near > .2 and max(z) < -1.9:
            return "NoseWheel"  # Twin tires and outboard hubs
        if min(z) > -.42 and max(y) > 4.4:
            return "RafaleNoseCover"  # Shut again below the lowered leg
        return "NoseDoor" if near > .2 and min(z) > -.62 else "NoseGear"
    leg = "Port" if max(x) < 0 else "Starboard"
    if max(y) - min(y) > .75 and min(z) < -1.9 or near > 1.48:
        return leg + "Wheel"
    if max(y) > -.4 or (min(y) > -1.0 and min(z) > -.6 and near < .75):
        return "Rafale" + leg + "Cover"
    return leg + ("Door" if max(y) < -2.18 else "Gear")


def landing_gear(objects):
    parts = split(objects["Open"], gear_part)
    # Slide the piston and all it carries into the leg. The links between both fold.
    for name in ("NoseWheel", "NoseGear"):
        for v in parts[name].data.vertices:
            reach = 1 if name == "NoseWheel" else min(1, max(0, (-v.co.z - 1.42) / .42))
            v.co.z += SINK * reach
    for name, part in parts.items():
        if name.endswith("Wheel"):
            axes = zip(*(v.co for v in part.data.vertices))
            part.location = [(min(a) + max(a)) / 2 for a in axes]
            part.data.transform(Matrix.Translation(-part.location))
        else:
            pivot(part)
        yield part
    lamp = objects["NoseLamp"]
    lamp.parent = parts["NoseGear"]
    lamp.location = -lamp.parent.location
    yield lamp


def flight_part(x, y, z):
    side = "Port" if max(x) < 0 else "Starboard"
    if .39 < max(y) - min(y) - 1.37 < .41 and max(map(abs, x)) > 2.3 and min(z) > .5:
        return "Rafale" + side + "Canard"
    if min(y) < -7.4 and -5.6 < max(y) < -5.5 and max(z) > 3.2 and min(z) < 1.2:
        return "RafaleRudder"
    if max(y) < -4.2 and min(y) < -5.7 and max(z) < -.05 and max(map(abs, x)) < .07:
        return "RafaleHook"
    # The moving half of the actuator fairing beneath each wing.
    if max(y) < -4.2 and min(y) < -5.05 and min(map(abs, x)) > 3.8 and max(map(abs, x)) < 4.1:
        return "Rafale" + side + "Elevon"
    return "Fixed"


def cut(part, side):
    """An edge through the skin along the inner end of one elevon."""
    mesh = bmesh.new()
    mesh.from_mesh(part.data)
    near = [f for f in mesh.faces if any(1.2 < side * v.co.x < 1.6 and v.co.y < -4.29 for v in f.verts)
            and all(.9 < side * v.co.x and v.co.y > -6 for v in f.verts)]
    around = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
    bmesh.ops.bisect_plane(mesh, geom=around, plane_co=(side * SEAM, 0, 0), plane_no=(1, 0, 0), dist=.0005)
    mesh.to_mesh(part.data)
    mesh.free()


def airframe(objects):
    surfaces = split(objects["Skin"], flight_part)
    fixed = surfaces.pop("Fixed")
    # The elevon skins share vertices with the wing. Follow the hinge to the tip launcher.
    for side in (-1, 1):
        cut(fixed, side)
    vertices = fixed.data.vertices
    faces = set(range(len(fixed.data.polygons)))
    for side, sign in (("Port", -1), ("Starboard", 1)):
        area = {v.index for v in vertices if SEAM - .001 < sign * v.co.x < 5.13
                and -5.40 < v.co.y < -4.29 and -.02 < v.co.z < .36}
        panels = {f.index for f in fixed.data.polygons if area.issuperset(f.vertices)}
        if len(panels) != 83:
            raise ValueError(f"Unexpected {side} elevon seam: {len(panels)} faces")
        join(surfaces["Rafale" + side + "Elevon"], extract(fixed, side + "Panels", panels))
        faces -= panels
    for part in surfaces.values():
        yield pivot(part)

    # The painted bows stand on the sill of the cockpit.
    rim = {v.index for v in vertices if abs(v.co.x) < .447 and v.co.z > .916 and 2.70 < v.co.y < 4.23}
    bows = {f.index for f in fixed.data.polygons if rim.issuperset(f.vertices)}
    if len(bows) != 152:
        raise ValueError(f"Unexpected Rafale canopy bows: {len(bows)} faces")
    lenses = split(objects["Lenses"], lambda x, y, z: "Pane" if min(z) > .9 and max(y) < 3 and min(y) > 2 else "Lamps")
    body = extract(fixed, "RafaleBody", faces - bows)
    yield join(body, objects["Rails"], lenses["Lamps"])
    yield from cockpit(objects, extract(fixed, "OuterFrame", bows), lenses["Pane"])


def cockpit_part(x, y, z):
    cord = min(z) > 1.35 and max(y) - min(y) > 1
    mirrors = 3.9 < min(y) and max(y) < 4.2 and min(z) > 1.0 and (min(map(abs, x)) > .3 or min(z) > 1.36)
    seal = max(x) - min(x) > .8 and 2.7 < min(y) and max(y) < 3.0 and max(z) > 1.4
    return "RafaleFrame" if cord or mirrors or seal else "Tub"


def cockpit(objects, frame, pane):
    glass = split(objects["Glass"], lambda x, y, z: (
        "RafaleWindscreen" if min(y) > 4 else "RafaleCanopy" if min(y) > 2.7 else "RafaleRearGlass"))
    yield from glass.values()
    parts = split(objects["Cockpit"], cockpit_part)
    tub = parts["Tub"]
    # The arches grow out of the coaming and the sills in one piece. They follow the glass.
    ring = {v.index for v in tub.data.vertices if v.co.z > .901 and 2.70 < v.co.y < 4.23
            and (v.co.x / .447) ** 2 + (max(0, v.co.z - .866) / .58) ** 2 > .72}
    arches = {f.index for f in tub.data.polygons if ring.issuperset(f.vertices)}
    if len(arches) != 676:
        raise ValueError(f"Unexpected Rafale arches: {len(arches)} faces")
    deck = extract(tub, "RafaleDeck", set(range(len(tub.data.polygons))) - arches)
    hud = objects["Hud"]
    hud.active_material.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .25
    hud.active_material.surface_render_method = 'BLENDED'
    yield join(deck, hud)
    yield join(parts["RafaleFrame"], extract(tub, "Arches", arches), frame, pane)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    offset = Vector((0, 3.52, .86)) - objects["Pilot"].location
    for name in ("Pilot", "Helmet"):
        objects[name].location += offset
        yield objects[name]


def tank(obj):
    """One drop tank, its axis and middle at the origin. The game hangs it where the player wants it."""
    x = [v.co.x for v in obj.data.vertices]
    part = extract(obj, "RafaleTank", {f.index for f in obj.data.polygons if x[f.vertices[0]] > 0})
    axes = zip(*(v.co for v in part.data.vertices))
    x, y, _ = ((min(a) + max(a)) / 2 for a in axes)
    part.data.transform(Matrix.Translation((-x, -y, .4407)))
    return part


def convert(source):
    if not bpy.app.background or bpy.data.filepath or source == OUTPUT.resolve():
        raise ValueError("Run in a fresh background session with the original Rafale GLB")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = bpy.context.scene.objects
    meshes = [obj for obj in objects if obj.type == 'MESH']
    if len(meshes) != len(PARTS) or {obj.parent.name for obj in meshes if obj.parent} != set(PARTS):
        raise ValueError("Expected the Rafale GLB described in models/README.md")
    for obj in meshes:
        obj.name = PARTS[obj.parent.name]
        obj.data.transform(ALIGN @ obj.matrix_world)
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        while len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[-1])

    parts = [objects["RafaleClosed"], *landing_gear(objects), *airframe(objects), tank(objects["Tanks"])]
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

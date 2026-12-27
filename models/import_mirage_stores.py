"""One SAMP Type 25, one MICA, one Magic 2 and the centre pylon for the Mirage 2000. See models/README.md."""
from math import atan2, pi, radians
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_falcon import MODELS
from import_raptor import extract
from import_typhoon import join

OUTPUT = MODELS / "local" / "mirage_stores.glb"
# Mesh of the donor: triangles expected there.
BOMBS = {"Object_4": 2236, "Object_37": 7192}
MISSILES = {"Object_14": 21845, "Object_16": 5262, "Object_34": 8526, "Object_50": 660}
TURN = Matrix.Rotation(pi, 4, 'Z')  # Both donors face Blender -Y; Godot's nose is Blender +Y.


def load(source, parts):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(source))
    found = {}
    for obj in list(bpy.context.selected_objects):
        if obj.type == 'MESH' and obj.name.split('.')[0] in parts:
            obj.data.transform(TURN @ obj.matrix_world)
            obj.parent = None
            obj.matrix_world = Matrix.Identity(4)
            found[obj.name.split('.')[0]] = obj
        else:
            bpy.data.objects.remove(obj)
    count = {name: len(obj.data.polygons) for name, obj in found.items()}
    if count != parts:
        raise ValueError(f"Expected the models described in models/README.md, not {count}")
    return found


def side(obj, name):
    """The half to the pilot's right of a mesh that holds a pair."""
    x = [v.co.x for v in obj.data.vertices]
    return extract(obj, name, {f.index for f in obj.data.polygons if x[f.vertices[0]] > 0})


def seat(obj, name, x, z, roll=0.0, pitch=0.0):
    """Origin on the axis, half way between nose and tail."""
    y = [v.co.y for v in obj.data.vertices]
    middle = Vector((x, (min(y) + max(y)) / 2, z))
    obj.data.transform(Matrix.Rotation(roll, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Translation(-middle))
    obj.name = obj.data.name = name
    return obj


def paint(obj, name, rough=None):
    """Drop the light the donor adds to its bombs, and its older kind of gloss."""
    for slot in obj.material_slots:
        material = slot.material
        material.name = name if material.blend_method != 'BLEND' else name + " seeker"
        shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for link in list(shader.inputs["Emission Color"].links):
            material.node_tree.links.remove(link)
        shader.inputs["Emission Strength"].default_value = 0
        if rough is None:
            continue
        for label in ("Roughness", "Metallic", "Specular IOR Level", "Specular Tint"):
            for link in list(shader.inputs[label].links):
                material.node_tree.links.remove(link)
        shader.inputs["Metallic"].default_value = 0
        shader.inputs["Specular IOR Level"].default_value = .5
        shader.inputs["Specular Tint"].default_value = (1, 1, 1, 1)
        shader.inputs["Roughness"].default_value = rough if "seeker" not in material.name else .08


def convert(bombs, missiles):
    if not bpy.app.background or bpy.data.filepath or OUTPUT.resolve() in (bombs, missiles):
        raise ValueError("Run in a fresh background session with the two original GLBs")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    found = load(bombs, BOMBS)
    # The outer bomb hangs level and upright, so its attitude needs no change.
    bomb = seat(found["Object_37"], "Samp25", -3.302, -.972)
    pylon = seat(found["Object_4"], "CentrePylon", 0, -1.04)
    paint(bomb, "SAMP Type 25")
    paint(pylon, "Centre pylon")
    found = load(missiles, MISSILES)
    # The forward pair hangs level, but leans with the flank of the fuselage.
    lean = atan2(.063, .082) - radians(45)
    mica = seat(join(found["Object_14"], found["Object_16"]), "Mica", -.733, -.955, lean)
    # Seeker and fins show that the wing pair follows its rails, nose down.
    droop = atan2(.0915, 2.583)
    magic = seat(join(side(found["Object_34"], "Magic"), side(found["Object_50"], "Seeker")), "Magic2", 3.304, -.918, 0, droop)
    paint(mica, "MICA", .42)
    paint(magic, "Magic 2", .38)
    parts = (bomb, pylon, mica, magic)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        while len(part.data.uv_layers) > 1:
            part.data.uv_layers.remove(part.data.uv_layers[-1])
        part.select_set(True)
    with TemporaryDirectory(dir=OUTPUT.parent) as folder:
        staged = Path(folder) / OUTPUT.name
        bpy.ops.export_scene.gltf(filepath=str(staged), export_format='GLB', use_selection=True,
                                  export_animations=False, export_tangents=True,
                                  export_cameras=False, export_lights=False)
        staged.replace(OUTPUT)


if __name__ == "__main__":
    convert(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:][:2]))

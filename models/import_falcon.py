"""Convert the downloaded F-16.blend to Skyline Flight's local presentation rig.

Run from Blender as documented in models/README.md. Never save the input scene.
"""
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

MODELS = Path(__file__).resolve().parent
OUTPUT = MODELS / "local" / "falcon.glb"
# Map the artist's +X nose to Blender +Y (glTF -Z), and align the tires
# with the studio floor and the exhaust with the game's plume.
ALIGN = Matrix(((0, -.1, 0, 0), (.1, 0, 0, -2.036),
                (0, 0, .1, -.1125), (0, 0, 0, 1)))


def islands(mesh):
    """Keep connected components intact, independent of vertex numbering."""
    pending = set(mesh.verts)
    while pending:
        stack = [pending.pop()]
        group = []
        while stack:
            v = stack.pop()
            group.append(v)
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in pending:
                    pending.remove(other)
                    stack.append(other)
        yield group


def gear_part(group):
    # The source has a single deployed mesh with loose wheels, doors,
    # trim and braces. Classify them in normalized, Z-up Blender space.
    x, y, z = zip(*(v.co for v in group))
    center = Vector([(min(axis) + max(axis)) / 2 for axis in (x, y, z)])
    nose = center.y > 1
    side = 1 if center.x > 0 else -1
    label = "Nose" if nose else ("Starboard" if side > 0 else "Port")
    if min(z) < -1.95:
        return label + "Wheel", center
    if nose:
        if center.x > .17:
            return "NoseDoor", Vector((.24, 2.76, -.94))
        return "NoseGear", Vector((0, 2.45, -.89))
    if abs(center.x) > .67 and min(z) > -1.2:
        return label + "Door", Vector((.69 * side, -.54, -.55))
    return label + "Gear", Vector((.31 * side, -.84, -.83))


def split_gear(source, classify=gear_part):
    mesh = bmesh.new()
    mesh.from_mesh(source.data)
    groups = {}
    pivots = {}
    for group in islands(mesh):
        name, pivot = classify(group)
        groups.setdefault(name, set()).update(v.index for v in group)
        pivots[name] = pivot
    # Keep any pose corrections made on the islands in the mesh we split.
    mesh.to_mesh(source.data)
    mesh.free()
    assert len(groups) == 9, "Unexpected landing assembly in source file"
    for name, indices in groups.items():
        part = source.copy()
        part.data = source.data.copy()
        bpy.context.scene.collection.objects.link(part)
        mesh = bmesh.new()
        mesh.from_mesh(part.data)
        bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v.index not in indices], context='VERTS')
        mesh.to_mesh(part.data)
        mesh.free()
        part.name = name
        part.location = pivots[name]
        part.data.transform(Matrix.Translation(-part.location))
        yield part


def export_aircraft(source, prefix, alignment, output, classify, seats):
    scene = bpy.context.scene
    names = {"airframe": "Body", "cockpit": "Deck", "canopy": "Canopy",
             "hud": "Hud", "landingOff": "Closed", "landingOn": "Open",
             "landingOnLight": "Lamps"}
    if source + "instrGlass" in scene.objects:
        names["instrGlass"] = "Lenses"
    export = []
    for key, suffix in names.items():
        obj = scene.objects[source + key]
        obj.hide_set(False)
        obj.data.transform(alignment @ obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        obj.name = prefix + suffix
        if key == "landingOn":
            export.extend(split_gear(obj, classify))
        else:
            export.append(obj)

    # Glass BSDFs don't survive glTF. The simulator shades the bubble itself.
    for suffix in ("Canopy", "Hud", "Lenses", "Lamps"):
        name = prefix + suffix
        if name not in scene.objects:
            continue
        mat = bpy.data.materials.new(name)
        if not mat.node_tree:
            mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        color = (.72, .79, .84, 1) if suffix == "Lamps" else (.055, .12, .15, 1)
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = .14
        if suffix == "Hud":
            shader.inputs["Alpha"].default_value = .27
            mat.surface_render_method = 'BLENDED'
        scene.objects[name].data.materials[0] = mat
    lamp = scene.objects[prefix + "Lamps"]
    lamp.parent = scene.objects["NoseDoor"]
    lamp.location = -lamp.parent.location

    # Keep the animated crew from the bundled artwork in the empty seats.
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "jet.glb"))
    for name in ("Pilot", "Helmet"):
        original = scene.objects[name]
        origin = original.location.copy()
        for index, (forward, up) in enumerate(seats):
            crew = original
            if index:
                crew = original.copy()
                crew.name = "Rear" + name
                scene.collection.objects.link(crew)
            crew.location = origin + Vector((0, forward, up))
            export.append(crew)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in export:
        obj.select_set(True)
    output.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                              export_apply=True, export_animations=False, export_tangents=True,
                              export_cameras=False, export_lights=False)


if __name__ == "__main__":
    export_aircraft("F-16-", "Falcon", ALIGN, OUTPUT, gear_part, [(-.25, -.025)])

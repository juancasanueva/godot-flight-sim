"""Light of Hangar 07, in four parts that the game mixes: lamps, daylight, sun and open doors.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/hangar/hall_light.py -- /path/hall.blend JOB [ARGS]

look NAME x,y,z x,y,z lens [weights]   a quick picture, for the eye only
bake PART SET samples                  light on the sheet (Floor, Shell) or at the corners of the meshes, kept beside the .blend
view PART samples                      the panorama seen from the place of the aircraft
pack                                   everything together: hall.glb, the sheets and the panoramas of the game
"""
import os
import sys
from math import pi, radians

import bpy
import numpy as np
from mathutils import Matrix, Vector

BLEND, JOB, *ARGS = sys.argv[sys.argv.index("--") + 1:]
WORK = os.path.dirname(BLEND)
HOME = "models/hangar/hall/"
PARTS = ("lamps", "day", "sun", "door")
SHEETS = ("Floor", "Shell")
SIDE = 1024
GLOW = {"lamps": 420.0, "day": 1.0, "sun": 3.0, "door": 1.0}
REACH = {"lamps": 2.0, "day": .6, "sun": .6, "door": .5}       # What a full channel stands for.
SUN = Vector((.85, -.36, .39)).normalized()          # Golden light through the port windows.
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
cy.use_adaptive_sampling = False
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 7, 7, 2, 2
cy.sample_clamp_indirect = 12
cy.caustics_reflective = cy.caustics_refractive = False
scene.world = bpy.data.worlds.new("World")
scene.world.color = (0, 0, 0)
for node in scene.world.node_tree.nodes if scene.world.node_tree else ():       # Black, or its default grey would leak in.
    if node.type == "BACKGROUND":
        node.inputs[1].default_value = 0

TONES = {
    "Floor": (.30, .30, .29), "Apron": (.27, .27, .26), "Masonry": (.16, .19, .22), "Cladding": (.56, .57, .55), "Roof sheet": (.60, .60, .58),
    "Door sheet": (.40, .43, .45), "Door frame": (.36, .39, .41), "Structure": (.45, .46, .45), "Window frame": (.16, .18, .19), "Coping": (.35, .36, .36),
    "Hazard": (.35, .24, .05), "Rail yellow": (.60, .38, .04), "Rubber": (.03, .03, .03), "Bare steel": (.4, .4, .4), "Galvanized": (.45, .46, .46),
    "Duct": (.5, .5, .5), "Sprinkler": (.42, .06, .04), "Brass": (.5, .38, .15), "Cable": (.03, .03, .03), "Plinth": (.32, .31, .3), "Grating": (.2, .2, .2),
    "Door grey": (.28, .33, .36), "Air line": (.08, .18, .4), "Bench top": (.34, .24, .14), "Bench green": (.12, .19, .16), "Board": (.3, .3, .29),
    "Sign white": (.8, .8, .78), "Sign blue": (.05, .09, .16), "Sign red": (.55, .05, .04), "Exit sign": (.02, .25, .1), "Shutter": (.45, .47, .47), "Cabinet red": (.33, .025, .018), "Cabinet blue": (.03, .08, .17), "Locker": (.21, .25, .28),
    "Rack blue": (.03, .07, .17), "Rack orange": (.55, .1, .015), "Sign yellow": (.7, .45, .03), "Sign green": (.02, .2, .08), "Paper": (.75, .74, .7),
    "Pallet": (.36, .27, .17), "Glass": (.05, .05, .05), "Roof light": (.5, .5, .5), "Lens": (.8, .8, .8),
}


def surface(m, colour):
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    diffuse = tree.nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs[0].default_value = (*colour, 1)
    tree.links.new(diffuse.outputs[0], out.inputs[0])


for m in bpy.data.materials:
    surface(m, TONES.get(m.name, (.2, .17, .14)))


def shine(name, strength, ground=None):
    """A pane that lights the hall. With ground: brighter towards the sky than towards the ground outside."""
    m = bpy.data.materials[name]
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    emit = tree.nodes.new("ShaderNodeEmission")
    emit.inputs[1].default_value = strength
    if ground is not None:
        where, split, step, mix = [tree.nodes.new("ShaderNode" + n) for n in ("NewGeometry", "SeparateXYZ", "Math", "MapRange")]
        step.operation = "LESS_THAN"
        tree.links.new(where.outputs["Incoming"], split.inputs[0])
        tree.links.new(split.outputs[2], step.inputs[0])
        step.inputs[1].default_value = 0       # The ray comes down from the sky.
        tree.links.new(step.outputs[0], mix.inputs["Value"])
        mix.inputs["To Min"].default_value, mix.inputs["To Max"].default_value = strength * ground, strength
        tree.links.new(mix.outputs[0], emit.inputs[1])
    tree.links.new(emit.outputs[0], out.inputs[0])


def light(part, scale=1.0):
    if part == "lamps":
        shine("Lens", GLOW[part] * scale)
    elif part == "day":
        shine("Glass", GLOW[part] * scale, .3)
        shine("Roof light", GLOW[part] * scale * .8)
    elif part == "sun":
        lamp = bpy.data.lights.new("Sun", "SUN")
        lamp.energy, lamp.angle = GLOW[part] * scale * pi, radians(.6)
        ob = bpy.data.objects.new("Sun", lamp)
        scene.collection.objects.link(ob)
        way = Vector((SUN.x, -SUN.z, SUN.y))
        ob.rotation_euler = way.to_track_quat("-Z", "Y").to_euler()
        for name in ("Glass",):       # Clear panes, and roof sheets that keep the sun out.
            bpy.data.materials[name].node_tree.nodes.clear()
            tree = bpy.data.materials[name].node_tree
            clear, out = tree.nodes.new("ShaderNodeBsdfTransparent"), tree.nodes.new("ShaderNodeOutputMaterial")
            clear.inputs[0].default_value = (.8, .8, .8, 1)
            tree.links.new(clear.outputs[0], out.inputs[0])
    elif part == "door":
        for name, way in (("DoorPort", -1), ("DoorStarboard", 1)):
            scene.objects[name].location.x += way * 9.7
        mesh = bpy.data.meshes.new("Opening")
        mesh.from_pydata([(-9.7, 23.45, -2), (9.7, 23.45, -2), (9.7, 23.45, 8.3), (-9.7, 23.45, 8.3)], [], [(0, 1, 2, 3)])
        bpy.data.materials.new("Opening")
        mesh.materials.append(bpy.data.materials["Opening"])
        scene.collection.objects.link(bpy.data.objects.new("Opening", mesh))
        shine("Opening", GLOW[part] * scale, .3)


def white(a):
    return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722


def store(kind, part, name):
    return os.path.join(WORK, "%s_%s_%s.npy" % (kind, part, name))


def settle(value, mesh):
    """One light for corners that meet in a plane. Those hidden under a fitting do not count."""
    n = len(value)
    index, face = np.empty(n, np.int32), np.empty(len(mesh.polygons) * 3, np.float32)
    mesh.loops.foreach_get("vertex_index", index)
    mesh.polygons.foreach_get("normal", face)
    co, total = np.empty(len(mesh.vertices) * 3, np.float32), np.empty(len(mesh.polygons), np.int32)
    mesh.vertices.foreach_get("co", co)
    mesh.polygons.foreach_get("loop_total", total)
    slot = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("material_index", slot)
    owner = np.repeat(np.arange(len(total)), total)
    places = np.column_stack([np.round(co.reshape(-1, 3)[index] * 500), np.round(face.reshape(-1, 3)[owner] * 4), slot[owner]]).astype(np.int32)
    _, group = np.unique(places, axis=0, return_inverse=True)
    group = group.ravel()
    order = np.lexsort((value, group))
    size = np.bincount(group)
    end = np.cumsum(size)
    rank = np.empty(n, np.int64)
    rank[order] = np.arange(n) - np.repeat(end - size, size)
    upper = rank >= size[group] // 2
    return (np.bincount(group, value * upper) / np.bincount(group, upper))[group].astype(np.float32)


def calm(value, mesh, rounds=2):
    """The grain of the samples spread over the neighbours that face the same way."""
    n = len(value)
    co, normal, edges = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32), np.empty(len(mesh.edges) * 2, np.int32)
    mesh.vertices.foreach_get("co", co)
    mesh.vertices.foreach_get("normal", normal)
    mesh.edges.foreach_get("vertices", edges)
    normal, edges = normal.reshape(-1, 3), edges.reshape(-1, 2)
    # Scans are cut open along the seams of their pictures: both sides of a cut are one place.
    places = np.column_stack([np.round(co.reshape(-1, 3) * 2000), np.round(normal * 2)]).astype(np.int32)
    _, group = np.unique(places, axis=0, return_inverse=True)
    group = group.ravel()
    size = np.bincount(group)
    a, b = edges.T
    along = np.clip((normal[a] * normal[b]).sum(1) - .5, 0, None)
    for _ in range(rounds):
        value = (np.bincount(group, value) / size)[group]
        total = value + np.bincount(a, along * value[b], n) + np.bincount(b, along * value[a], n)
        value = total / (1 + np.bincount(a, along, n) + np.bincount(b, along, n))
    return value.astype(np.float32)


if JOB == "look":
    name, at, to, lens, *mix = ARGS
    for part, w in zip(PARTS, map(float, (mix or ["1,1,0,0"])[0].split(","))):
        if w:
            light(part, w)
    cam = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    scene.collection.objects.link(cam)
    p, q = [Vector((v[0], -v[2], v[1])) for v in ([float(c) for c in t.split(",")] for t in (at, to))]
    cam.location, cam.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.clip_start = float(lens), .05
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    cy.samples, cy.use_denoising = 24, True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 1.0
    scene.render.image_settings.file_format = "JPEG"
    scene.render.filepath = os.path.join(WORK, name + ".jpg")
    bpy.ops.render.render(write_still=True)

elif JOB == "bake":
    part, names, samples = ARGS
    light(part)
    cy.samples = int(samples)
    bake = scene.render.bake
    bake.use_pass_direct, bake.use_pass_indirect, bake.use_pass_color = part != "sun", True, False
    objects = [o for o in scene.objects if o.type == "MESH" and o.data.materials] if names == "ALL" else [scene.objects[n] for n in names.split(",")]
    for ob in objects:
        if ob.name in ("Glass", "Lenses", "Opening"):
            continue
        bpy.ops.object.select_all(action="DESELECT")
        if ob.name in SHEETS:
            size = SIDE
            cy.samples = int(samples) * 5       # Grain shows most on the large faces.
            image = bpy.data.images.new("Sheet", size, size, float_buffer=True)
            image.colorspace_settings.name = "Non-Color"
            for m in ob.data.materials:
                node = m.node_tree.nodes.new("ShaderNodeTexImage")
                node.image = image
                m.node_tree.nodes.active = node
            ob.data.uv_layers.active = ob.data.uv_layers["Light"]
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bake.target, bake.margin = "IMAGE_TEXTURES", 12
            bpy.ops.object.bake(type="DIFFUSE")
            px = np.empty(size * size * 4, np.float32)
            image.pixels.foreach_get(px)
            np.save(store("sheet", part, ob.name), white(px.reshape(size, size, 4)).astype(np.float32))
        else:
            cy.samples = int(samples)
            # Faces of flat parts drawn in a little, so that no sample lies inside the neighbour they stand on.
            scans = any(m.name.startswith("Scan") for m in ob.data.materials)
            mesh = ob.data.copy()
            if not scans:
                n = len(mesh.loops)
                index = np.empty(n, np.int32)
                mesh.loops.foreach_get("vertex_index", index)
                co = np.empty(len(mesh.vertices) * 3, np.float32)
                mesh.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3)[index]
                start, total = np.empty(len(mesh.polygons), np.int32), np.empty(len(mesh.polygons), np.int32)
                mesh.polygons.foreach_get("loop_start", start)
                mesh.polygons.foreach_get("loop_total", total)
                owner = np.repeat(np.arange(len(start)), total)
                centre = np.stack([np.bincount(owner, co[:, k]) / total for k in range(3)], 1)[owner]
                away = centre - co
                far = np.maximum(np.linalg.norm(away, axis=1, keepdims=True), 1e-6)
                co += away * np.minimum(.18, .06 / far)
                fresh = bpy.data.meshes.new("Drawn in")
                cut = np.split(np.arange(n), start[1:])
                fresh.from_pydata(co.tolist(), [], [c.tolist() for c in cut])
                slots = np.empty(len(start), np.int32)
                mesh.polygons.foreach_get("material_index", slots)
                fresh.polygons.foreach_set("material_index", slots)
                for m in mesh.materials:
                    fresh.materials.append(m)
                mesh = fresh
            twin = bpy.data.objects.new("Twin", mesh)
            twin.matrix_world = ob.matrix_world
            scene.collection.objects.link(twin)
            ob.hide_render = True
            tone = mesh.color_attributes.new("Bake", "FLOAT_COLOR", "POINT")
            mesh.color_attributes.active_color = tone
            twin.select_set(True)
            bpy.context.view_layer.objects.active = twin
            bake.target = "VERTEX_COLORS"
            bpy.ops.object.bake(type="DIFFUSE")
            px = np.empty(len(mesh.vertices) * 4, np.float32)
            mesh.color_attributes["Bake"].data.foreach_get("color", px)
            value = white(px.reshape(-1, 4)).astype(np.float32)
            value = calm(value, ob.data) if scans else settle(value, ob.data)
            np.save(store("points", part, ob.name), value)
            ob.hide_render = False
            bpy.data.objects.remove(twin, do_unlink=True)
        print("#", part, ob.name)

elif JOB == "view":
    part, samples = ARGS
    light(part)
    cam = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    scene.collection.objects.link(cam)
    cam.location, cam.rotation_euler = (0, 0, .4), (pi / 2, 0, 0)       # The middle of the picture is the door.
    cam.data.type, cam.data.panorama_type = "PANO", "EQUIRECTANGULAR"
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    cy.samples, cy.use_denoising = int(samples), True
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_depth = "16"
    scene.render.filepath = os.path.join(WORK, "view_%s.exr" % part)
    bpy.ops.render.render(write_still=True)

elif JOB == "pack":
    os.makedirs(HOME, exist_ok=True)

    def load(kind, name, blank):
        """The four parts side by side, stored as roots so that dark places keep their steps."""
        out = []
        for part in PARTS:
            path = store(kind, part, name)
            a = np.load(path) if os.path.exists(path) else np.zeros(blank, np.float32)
            if kind == "sheet":
                seen = a > 0
                for axis in (0, 1):       # Smooth away the grain of the samples.
                    total, weight = np.zeros_like(a), np.zeros_like(a)
                    for d, w in ((-2, .1), (-1, .24), (0, .32), (1, .24), (2, .1)):
                        total += np.roll(a * seen, d, axis) * w
                        weight += np.roll(seen, d, axis) * w
                    a = np.where(weight > .05, total / np.maximum(weight, 1e-3), 0)
                    seen = weight > .05
            print("# %s %s %s mean %.3f 99.5%% %.3f" % (kind, name, part, a.mean(), np.percentile(a, 99.5)))
            out.append(np.sqrt(np.clip(a / REACH[part], 0, 1)))
        return np.stack(out, -1)

    for ob in list(scene.objects):
        if ob.type != "MESH" or ob.name in ("Glass", "Lenses"):
            continue
        mesh = ob.data
        if ob.name in SHEETS:
            size = SIDE
            sheet = load("sheet", ob.name, (size, size))
            sheet[..., 3] = np.maximum(sheet[..., 3], 1.5 / 255)       # Alpha of zero would drop the colours of a WebP.
            image = bpy.data.images.new("Light", size, size, alpha=True)
            image.colorspace_settings.name = "Non-Color"
            image.alpha_mode = "CHANNEL_PACKED"
            image.pixels.foreach_set(sheet.astype(np.float32).ravel())
            image.file_format = "WEBP"
            image.filepath_raw = HOME + "light_%s.webp" % ob.name.lower()
            image.save(quality=100)
            continue
        scans = any(m.name.startswith("Scan") for m in mesh.materials)
        domain, n = ("POINT", len(mesh.vertices)) if scans else ("CORNER", len(mesh.loops))
        tone = mesh.color_attributes.new("Light", "FLOAT_COLOR", domain)
        tone.data.foreach_set("color", load("points", ob.name, n).astype(np.float32).ravel())
        mesh.color_attributes.active_color = tone
        mesh.color_attributes.render_color_index = mesh.color_attributes.find("Light")
    bpy.ops.export_scene.gltf(filepath=HOME + "hall.glb", export_format="GLB", export_yup=True, export_materials="EXPORT",
                              export_vertex_color="NAME", export_vertex_color_name="Light", export_all_vertex_colors=False)
    # The four panoramas side by side in the channels of one picture, half floats.
    import OpenImageIO as oiio
    seen = np.zeros((512, 1024, 4), np.float32)
    for i, part in enumerate(PARTS):
        path = os.path.join(WORK, "view_%s.exr" % part)
        if os.path.exists(path):
            seen[..., i] = np.minimum(white(oiio.ImageBuf(path).get_pixels(oiio.FLOAT)), 400)
            print("# view %s mean %.3f max %.1f" % (part, seen[..., i].mean(), seen[..., i].max()))
    spec = oiio.ImageSpec(1024, 512, 4, "half")
    spec.channelnames = ("R", "G", "B", "A")
    spec.attribute("compression", "zip")
    out = oiio.ImageOutput.create(HOME + "views.exr")
    out.open(HOME + "views.exr", spec)
    out.write_image(seen)
    out.close()

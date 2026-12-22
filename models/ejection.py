"""Run from the project root: blender -b --factory-startup -P models/ejection.py

The escape system: the flight suit of aircrew.glb given full legs, seated and
hanging from its harness, an ACES II style seat and a 28-gore round parachute.
Native axes: +Y forward, Z up. All four meshes share the pilot's chest as origin.
"""
from math import cos, sin, pi, tau, radians, copysign
import bpy
import bmesh
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")
bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.ops.import_scene.gltf(filepath="models/aircrew.glb")
crew = {o.name: o for o in scene.objects if o.type == 'MESH'}


def material(name, color, rough=.62, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(color)) + (1,)
    inputs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    inputs["Base Color"].default_value = m.diffuse_color
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    return m


sage = bpy.data.materials["Sage Nomex"]
olive = bpy.data.materials["Survival vest"]
boot = material("Boot leather", "1b1a19", .58)
sole = material("Boot sole", "0d0d0e", .9)
frame = material("Seat frame", "3c4246", .5, .45)
shellgrey = material("Seat shell", "4d5458", .62, .2)
cushion = material("Seat cushion", "39402f", .92)
steel = material("Rail steel", "9ea5a8", .35, .8)
yellow = material("Handle yellow", "f2c21a", .5)
black = material("Handle black", "121314", .6)
red = material("Seat warning red", "b0281c", .5)
webbing = material("Riser webbing", "7b7a5c", .85)
cord = material("Suspension line", "d9d8cd", .8)
gores = [material("Canopy orange", "e8641b", .86), material("Canopy white", "e9e6db", .86),
         material("Canopy green", "4f6240", .86), material("Canopy sand", "b59a6c", .86)]
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
sides = (-1, 1)
verts, faces, slots = [], [], []


def loft(m, rings, smooth=True, caps=True, closed=True):
    start, n = len(verts), len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for i in range(start, len(verts)-n, n):
        for j in range(n if closed else n-1):
            k = i+(j+1) % n
            faces.append((i+j, k, k+n, i+j+n))
            slots.append((m, smooth))
    if caps:
        faces.extend((tuple(range(start, start+n)), tuple(range(len(verts)-n, len(verts)))))
        slots.extend([(m, False)]*2)


def section(center, u, v, power=1.0, n=16):
    def curve(t):
        return copysign(abs(t)**power, t)
    return [Vector(center)+u*curve(cos(i*tau/n))+v*curve(sin(i*tau/n)) for i in range(n)]


def box(m, p, w, d, h):
    loft(m, [section(Vector(p)+Z*h*t, X*w*k, Y*d*k, .2, 16)
             for t, k in [(-1, .92), (-.94, 1), (.94, 1), (1, .92)]])


def tube(m, path, r, n=10):
    pts = list(map(Vector, path))
    rings = []
    u = X if abs((pts[1]-pts[0]).normalized().x) < .9 else Y
    for i, p in enumerate(pts):
        axis = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
        v = axis.cross(u).normalized()
        u = v.cross(axis)
        radius = r[i] if isinstance(r, list) else r
        rings.append(section(p, u*radius, v*radius, n=n))
    loft(m, rings)


def emit(name, extra=()):
    """Join what was drawn with copies of imported meshes: (object, vertex function)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    palette = list(dict.fromkeys(m for m, smooth in slots))
    for m in palette:
        mesh.materials.append(m)
    for poly, (m, smooth) in zip(mesh.polygons, slots):
        poly.material_index = palette.index(m)
        poly.use_smooth = smooth
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    parts = [obj]
    for source, bend in extra:
        copy = source.copy()
        copy.data = source.data.copy()
        scene.collection.objects.link(copy)
        bend(copy)
        parts.append(copy)
    if len(parts) > 1:
        bpy.context.view_layer.update()
        with bpy.context.temp_override(active_object=obj, object=obj, selected_objects=parts,
                                       selected_editable_objects=parts):
            bpy.ops.object.join()
    verts.clear()
    faces.clear()
    slots.clear()


HIP = Vector((0, .04, -.26))


def swing(p, angle):
    """Rotate a point about the hips: positive lowers the knees."""
    d = p-HIP
    return Vector((p.x, HIP.y+d.y*cos(angle)+d.z*sin(angle), HIP.z-d.y*sin(angle)+d.z*cos(angle)))


def lower_legs(angle):
    """Only the thighs move, found as connected islands in front of the pelvis."""
    def bend(obj):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        world = obj.matrix_world.copy()
        back = world.inverted()
        # The export splits vertices along hard edges; join them to find whole parts.
        spots = {}
        for v in bm.verts:
            spots.setdefault(tuple(round(c, 4) for c in v.co), []).append(v)
        seen = set()
        for first in bm.verts:
            if first in seen:
                continue
            island, queue = [], [first]
            seen.add(first)
            while queue:
                v = queue.pop()
                island.append(v)
                near = [e.other_vert(v) for e in v.link_edges]
                near += spots[tuple(round(c, 4) for c in v.co)]
                for other in near:
                    if other not in seen:
                        seen.add(other)
                        queue.append(other)
            points = [world @ v.co for v in island]
            if max(p.y for p in points) < .3 or max(p.z for p in points) > -.09:
                continue
            for v, p in zip(island, points):
                t = min(1, max(0, (p.y-.0)/.17))
                v.co = back @ swing(p, angle*t*t*(3-2*t))
        bm.to_mesh(obj.data)
        bm.free()
    return bend


def shins(angle, toe):
    """Shin, laced boot and sole for each leg, from the cut end of the suit's knee."""
    for s in sides:
        top = swing(Vector((s*.155, .515, -.33)), angle)
        end = swing(Vector((s*.156, .541, -.419)), angle)
        down = (end-top).normalized()
        ankle = end+down*.24
        tube(sage, [top, end, end+down*.1, ankle], [.081, .075, .077, .058], 18)
        tube(boot, [ankle-down*.07, ankle+down*.02, ankle+down*.09], [.063, .058, .062], 18)
        ahead = (Y*cos(toe)-Z*sin(toe)).normalized()
        up = X.cross(ahead).normalized()
        heel = ankle+down*.09
        rows = [(-.075, .036, .03, 0), (-.05, .044, .05, 0), (.02, .045, .058, 0),
                (.1, .05, .044, -.008), (.17, .049, .034, -.016), (.212, .034, .022, -.024)]
        loft(boot, [section(heel+ahead*a+up*c, X*w, up*h, .75, 18) for a, w, h, c in rows])
        loft(sole, [section(heel+ahead*a-up*.052, X*w*1.06, up*.014, .4, 18) for a, w, h, c in rows])
        for i in range(4):
            p = heel+ahead*(.03+.022*i)+up*(.055-.006*i)
            tube(webbing, [p-X*.026, p+X*.026], .0035, 6)


def crewman(name, angle, toe):
    shins(angle, toe)
    emit(name, [(crew["FlightSuit"], lower_legs(angle)), (crew["FlightHelmet"], lambda o: None)])


def seat():
    # Bucket, cushions and survival kit.
    box(shellgrey, (0, .1, -.53), .235, .27, .1)
    box(cushion, (0, .1, -.415), .205, .25, .02)
    box(shellgrey, (0, -.24, -.08), .225, .05, .5)
    box(cushion, (0, -.182, -.09), .165, .016, .3)
    for s in sides:
        loft(shellgrey, [section((s*x, y, z), X*.014, Y*d, .25, 16) for x, y, z, d in
                         [(.262, .02, -.6, .2), (.266, .02, -.42, .22), (.266, -.03, -.24, .19), (.258, -.15, -.02, .09)]])
        # Guide rails, their rollers and the braces that tie them together.
        box(steel, (s*.185, -.335, .02), .022, .03, .62)
        for z in (-.45, -.05, .4):
            tube(black, [(s*.15, -.375, z), (s*.22, -.375, z)], .024, 14)
        # Side handles: a loop of black and yellow tape.
        loop = [(s*.262, .175+.055*cos(a), -.375+.05*sin(a)) for a in [i*tau/12 for i in range(13)]]
        for i in range(12):
            tube(yellow if i % 2 else black, loop[i:i+2], .012, 8)
        box(red, (s*.281, -.02, -.44), .003, .05, .022)
        # Pitot arms beside the headrest, and the harness take-up.
        tube(steel, [(s*.2, -.27, .5), (s*.26, -.25, .6), (s*.26, -.17, .62)], .011, 10)
        box(black, (s*.1, -.2, .26), .035, .03, .02)
        tube(frame, [(s*.15, -.31, -.64), (s*.15, -.31, -.55)], [.05, .036], 18)
    # Headrest box with the drogue and the main parachute.
    loft(frame, [section((0, y, z), X*w, Y*d, .3, 20) for y, z, w, d in
                 [(-.3, .24, .17, .07), (-.29, .34, .2, .1), (-.29, .55, .2, .1), (-.31, .64, .17, .075)]])
    box(cushion, (0, -.185, .42), .13, .018, .09)
    box(red, (0, -.186, .59), .09, .004, .012)
    tube(steel, [(0, -.4, .3), (0, -.4, .62)], .042, 18)
    # Catapult tube and rocket motor under the bucket.
    tube(steel, [(0, -.345, -.62), (0, -.345, .3)], .045, 20)
    tube(frame, [(-.2, -.08, -.65), (.2, -.08, -.65)], .052, 20)
    for z in (-.3, .12):
        box(frame, (0, -.325, z), .19, .012, .035)
    emit("Seat")


GORES = 28
SKIRT, CREST, RADIUS = 6.3, 8.35, 2.95


def canopy_point(gore, t, up):
    """t runs across one gore; up goes from the skirt (0) to the vent (1)."""
    # The cloth bulges between the radial tapes and is gathered at the skirt.
    a = tau*(gore+t)/GORES
    bulge = sin(pi*t)
    lat = up*pi*.47
    r = RADIUS*cos(lat)**.86*(1+.055*bulge*cos(lat)) - .16*max(0, .22-up)/.22
    z = SKIRT+(CREST-SKIRT)*sin(lat)**.92
    if up == 0:
        z += .13*bulge  # Scalloped hem.
    return Vector((r*cos(a), r*sin(a), z))


def parachute():
    cols, rows = 6, 14
    for g in range(GORES):
        m = gores[(g*4//GORES)]
        loft(m, [[canopy_point(g, j/cols, i/rows*.955) for j in range(cols+1)] for i in range(rows+1)],
             caps=False, closed=False)
        tube(cord, [canopy_point(g, 0, i/rows*.955)*1.0015 for i in range(rows+1)], .011, 5)
        # Four risers gather seven lines each.
        hem = canopy_point(g, 0, 0)
        riser = Vector((copysign(.2, hem.x if abs(hem.x) > .01 else 1), copysign(.07, hem.y if abs(hem.y) > .01 else 1), .98))
        mid = riser.lerp(hem, .5)+Vector((hem.x, hem.y, 0))*.012
        tube(cord, [riser, mid, hem], .0065, 4)
    vent = [canopy_point(g, 0, .955) for g in range(GORES)]
    tube(cord, vent+vent[:1], .014, 6)
    for g in range(GORES//2):
        tube(cord, [vent[g], vent[g+GORES//2]], .005, 4)
    hem = [canopy_point(g, j/3, 0) for g in range(GORES) for j in range(3)]
    tube(cord, hem+hem[:1], .009, 5)
    for sx in sides:
        for sy in sides:
            path = [(sx*.15, sy*.05-.02, .24), (sx*.18, sy*.06, .55), (sx*.2, sy*.07, .99)]
            loft(webbing, [[Vector(p)+Y*a*.022+X*b*.004 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                           for p in path], False)
            tube(steel, [(sx*.2, sy*.07-.03, .98), (sx*.2, sy*.07+.03, .98)], .01, 8)
    emit("Parachute")


crewman("Seated", 0, 0)
crewman("Hanging", radians(50), radians(38))
seat()
parachute()
for obj in crew.values():
    bpy.data.objects.remove(obj)
for obj in list(scene.objects):
    if obj.type != 'MESH':
        bpy.data.objects.remove(obj)
bpy.ops.wm.save_as_mainfile(filepath="models/source/Ejection.blend", compress=True, copy=True)
bpy.ops.export_scene.gltf(filepath="models/ejection.glb", export_format="GLB", export_yup=True)
print({o.name: (len(o.data.polygons), [round(v, 2) for v in o.dimensions]) for o in scene.objects})

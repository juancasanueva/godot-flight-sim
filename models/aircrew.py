"""Run from the project root: blender -b --factory-startup -P models/aircrew.py"""
from math import cos, sin, pi, tau, copysign
import bpy
import bmesh
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")
bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def material(name, color, rough=.62, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(color)) + (1,)
    inputs = m.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = m.diffuse_color
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    return m


sage = material("Sage Nomex", "697663", .84)
olive = material("Survival vest", "434f43", .87)
khaki = material("Woven harness", "b19e75", .79)
edge = material("Binding", "716445", .84)
black = material("Seal", "13171c", .49)
rubber = material("Respirator", "384140", .55)
leather = material("Goatskin", "36322c", .55)
alloy = material("Brushed aluminium", "b2b9b9", .32, .77)
white = material("Pearl shell", "e3e5e0", .27, .16)
navy = material("Midnight", "162945", .32, .26)
orange = material("Rescue orange", "ff642a", .38)
visor = material("Iridium", "3e5366", .105, .82)
brass = material("Gold wings", "ffc967", .35, .43)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
sides = (-1, 1)

# Native Blender axes: +Y forward, Z up. Geometry is local to the two pivots
# used in the original aircraft exports; only these meshes are swapped at runtime.
verts, faces, slots = [], [], []


def emit(name, origin):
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
    obj.location = origin
    verts.clear()
    faces.clear()
    slots.clear()


def loft(m, rings, smooth=True):
    start, n = len(verts), len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for i in range(start, len(verts)-n, n):
        for j in range(n):
            k = i+(j+1) % n
            faces.append((i+j, k, k+n, i+j+n))
            slots.append((m, smooth))
    faces.extend((tuple(range(start, start+n)), tuple(range(len(verts)-n, len(verts)))))
    slots.extend([(m, False)]*2)


def section(center, u, v, power=1, n=16):
    def curve(t):
        return copysign(abs(t)**power, t)
    return [Vector(center)+u*curve(cos(i*tau/n))+v*curve(sin(i*tau/n)) for i in range(n)]


def shell(m, rows, power=1, n=24):
    loft(m, [section((x, y, z), X*w, Y*d, power, n) for x, y, z, w, d in rows])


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


def pad(m, p, w, d, h):
    # Three half-axis vectors, so pockets and hardware can follow the fabric.
    loft(m, [section(Vector(p)+d*t, w*k, h*k, .25, 12)
             for t, k in [(-1, .9), (-.75, 1), (.75, 1), (1, .9)]])


def strap(m, path, half_width, thickness):
    loft(m, [[Vector(p)+half_width*a+thickness*b for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
             for p in path], False)


def sleeve(s):
    # An elbow at the side of the seat, forearm sloping up towards the controls.
    rows = [(.249, .103, -.125, .043, .048), (.25, .102, -.1, .063, .072),
            (.251, .107, -.066, .069, .077), (.253, .118, -.037, .076, .081),
            (.258, .114, -.021, .073, .079), (.256, .112, -.012, .078, .086),
            (.254, .097, .019, .073, .082), (.253, .096, .036, .079, .091),
            (.245, .079, .046, .074, .085), (.238, .063, .105, .081, .092),
            (.225, .028, .179, .086, .105), (.208, .015, .212, .081, .099),
            (.191, .003, .233, .065, .08), (.18, 0, .246, .029, .036)]
    shell(sage, [(s*x, y, z, w, d) for x, y, z, w, d in rows])
    wrist = len(verts)
    tube(sage, [(s*x, y, z) for x, y, z in
                [(.252, .092, .019), (.255, .156, .001), (.25, .181, .004),
                 (.248, .194, .008), (.248, .203, .01), (.215, .312, .048),
                 (.214, .327, .051), (.211, .332, .052)]],
         [.059, .076, .067, .071, .066, .057, .061, .052], 18)
    tube(olive, [(s*.215, .321, .05), (s*.202, .362, .063)], .056, 18)
    tube(khaki, [(s*.21, .337, .056), (s*.208, .345, .059)], .059, 18)
    pad(leather, (s*.19, .386, .075), X*.047, Y*.046, Z*.04)
    pad(olive, (s*.19, .385, .111), X*.039, Y*.022, Z*.008)
    for i in range(4):
        x = s*(.159+i*.021)
        tube(leather, [(x, .405, .099), (x, .439, .095), (x, .456, .074),
                       (x, .451, .043), (x, .43, .033)], [.013, .014, .013, .012, .008])
        tube(edge, [(x, .391, .118), (x, .406, .114), (x, .429, .105)], .0018, 6)
    tube(leather, [(s*.161, .383, .065), (s*.13, .411, .069), (s*.142, .435, .083)],
         [.026, .019, .013])
    # Lower the wrists towards the side consoles, leaving the palms curled.
    for i in range(wrist, len(verts)):
        x, y, z = verts[i]
        bend = min(1, max(0, (y-.1)/.26))
        verts[i] = (x+s*bend*.021, y-.049*bend, z-.066-bend*(.092 if s < 0 else .069))
    # Embroidered squadron roundel: split sky, rising sun and swept wings.
    center = Vector((s*.31, .043, .152))
    normal = Vector((s, .06, .236)).normalized()
    up = Vector((-.236*s, 0, 1)).normalized()
    for i, (m, r) in enumerate([(olive, .055), (khaki, .052), (navy, .048)]):
        tube(m, [center+normal*(i*.003-.018), center+normal*(i*.003)], r, 36)
    face = center+normal*.007
    tube(orange, [face, face+normal*.001], .026, 32)
    for j in sides:
        strap(white, [face+normal*.002+up*h+Y*j*y for y, h in
                      [(0, .022), (.008, .002), (.037, -.015)]], up*.005, normal*.001)
    tube(white, [face+normal*.002-up*.029, face+normal*.002+up*.032], [.003, .005])
    # Zipped upper-arm service pocket and cuff folds.
    pad(olive, (s*.309, .075, .059), X*.008, Y*.061, Z*.035)
    pad(sage, (s*.318, .075, .059), X*.004, Y*.056, Z*.03)
    pad(black, (s*.323, .075, .078), X*.001, Y*.054, Z*.003)
    pad(alloy, (s*.326, .108, .069), X*.002, Y*.004, Z*.012)


def harness(s):
    path = [Vector((x*s, y, z)) for x, y, z in
            [(.121, -.035, -.119), (.156, -.089, -.021), (.157, -.12, .13), (.158, -.076, .224), (.156, -.018, .249),
             (.153, .058, .251), (.141, .116, .231), (.131, .154, .19),
             (.108, .185, .091), (.078, .198, .019), (.044, .214, -.057)]]
    # Follow the shoulder around to the lap buckle, including bound edges.
    for _ in range(2):
        path = [path[0]] + [a.lerp(b, t) for a, b in zip(path, path[1:])
                            for t in (.25, .75)] + [path[-1]]
    tube(edge, path, .021, 12)
    def web(offset, width, material):
        sections = []
        for i, p in enumerate(path):
            tangent = path[min(i+1, len(path)-1)]-path[max(0, i-1)]
            out = X.cross(tangent).normalized()
            sections.append(section(p+X*offset+out*.018, X*width, out*.012, .22, 12))
        loft(material, sections)
    web(0, .033, khaki)
    for j in sides:
        web(j*.029, .002, edge)
    # Double-pass metal adjuster, black latch and red quick release.
    p = Vector((s*.126, .198, .154))
    v = Vector((s*.2, -.29, 1))
    pad(alloy, p, X*.041, Y*.011, v*.033)
    pad(black, p+Y*.011, X*.033, Y*.003, v*.022)
    pad(khaki, p+Y*.016, X*.027, Y*.003, v*.024)
    pad(alloy, p+Y*.02, X*.034, Y*.005, v*.005)
    pad(orange, p+v*.046-Y*.004, X*.019, Y*.008, v*.009)
    for j in sides:
        tube(alloy, [p+X*j*.035+Y*.01, p+X*j*.035+Y*.016], .004, 8)
    pad(olive, (s*.17, .144, .033), X*.046, Y*.026, Z*.065)
    pad(sage, (s*.17, .17, .064), X*.047, Y*.009, Z*.028)
    tube(black, [(s*.17, .177, .059), (s*.17, .184, .059)], .009)


def suit():
    shell(sage, [(0, .023, -.367, .175, .117), (0, .037, -.293, .197, .174),
                 (0, .048, -.157, .184, .163), (0, .043, -.07, .194, .146),
                 (0, .034, .032, .183, .134), (0, .013, .16, .218, .148),
                 (0, -.006, .216, .214, .135), (0, -.015, .243, .145, .112),
                 (0, .002, .253, .089, .09)], .81)
    shell(olive, [(0, .038, -.075, .201, .16), (0, .039, -.058, .207, .167),
                  (0, .031, 0, .191, .165), (0, .02, .112, .203, .159),
                  (0, .008, .182, .191, .146), (0, 0, .216, .135, .139)], .77)
    shell(black, [(0, .014, .199, .086, .093), (0, .014, .308, .077, .081)])
    shell(sage, [(0, .006, .207, .119, .108), (0, .009, .263, .114, .116),
                 (0, .006, .271, .102, .103)])
    for s in sides:
        # Thighs and knee pads extend below the sill instead of ending at the belt.
        tube(sage, [(s*.099, .034, -.258), (s*.126, .175, -.269),
                    (s*.146, .351, -.223), (s*.153, .47, -.219), (s*.154, .508, -.272),
                    (s*.156, .541, -.419)], [.108, .114, .102, .097, .082, .071], 20)
        tube(olive, [(s*.143, .301, -.237), (s*.144, .342, -.226)], .109, 20)
        pad(olive, (s*.145, .394, -.134), X*.075, Y*.078, Z*.021)
        pad(sage, (s*.145, .394, -.114), X*.064, Y*.068, Z*.009)
        strap(edge, [(s*.042, .209, -.066), (s*.163, .166, -.107),
                      (s*.203, .027, -.237)], Z*.026, Y*.009)
        sleeve(s)
        harness(s)
        tube(edge, [(s*.012, .207, -.064), (s*.012, .187, .094), (s*.012, .149, .202)], .005)
        # Winged qualification badge.
        for i in range(3):
            tube(brass, [(s*.012, .189, .13-i*.006), (s*(.071-i*.014), .181, .15-i*.009)],
                 [.004, .002], 7)
    pad(brass, (0, .19, .126), X*.014, Y*.005, Z*.016)
    tube(black, [(0, .203, -.048), (0, .237, -.048)], .044, 24)
    tube(alloy, [(0, .235, -.048), (0, .245, -.048)], .035, 24)
    pad(black, (0, .246, -.048), X*.026, Y*.005, Z*.009)
    emit("FlightSuit", (0, 0, 0))


def dome():
    # The lower edge drops behind the ears but clears the bridge of the mask.
    def point(a, t, lift=0):
        brow = max(cos(a), 0)**3
        latitude = (-.94+.81*brow)*(1-t) + t*1.562
        return Vector(((.138+lift)*cos(latitude)*sin(a),
                       (.152+lift)*cos(latitude)*cos(a)-.009,
                       .086+(.151+lift)*sin(latitude)))
    loft(white, [[point(tau*j/56, i/18) for j in range(56)] for i in range(19)])
    tube(black, [point(tau*j/56, 0) for j in range(57)], .009)
    # Painted racing stripes wrap over the crown. Follow the actual dome
    # rather than stacking a second helmet shell.
    for offset, width, m in [(0, .027, navy), (-.036, .005, orange), (.036, .005, orange)]:
        rings = []
        for i in range(41):
            t = -.06 + i*4.05/40
            ring = []
            for step in range(10):
                # Subdivide across the arch so even the wide stripe follows the crown.
                side = (step if step < 5 else 9-step)*.5-1
                r = .996 if step < 5 else 1.009
                x = offset+width*side
                k = (r*r-(x/.138)**2)**.5
                ring.append((x, .152*cos(t)*k-.009, .086+.151*sin(t)*k))
            rings.append(ring)
        loft(m, rings)
    for s in sides:
        # Ear seals, visor pivot discs, retaining screws and mask bayonets.
        for m, r, a, b in [(black, .066, .087, .13), (white, .058, .126, .141),
                           (navy, .046, .14, .146), (alloy, .028, .146, .149),
                           (black, .019, .149, .151)]:
            tube(m, [(s*a, -.006, .056), (s*b, -.006, .056)], r, 28)
        for i in range(6):
            a = tau*i/6
            p = Vector((s*.146, -.006+.036*cos(a), .056+.036*sin(a)))
            tube(alloy, [p, p+X*s*.003], .0035, 8)
        pad(black, (s*.131, .043, .096), X*.013, Y*.031, Z*.022)
        tube(alloy, [(s*.144, .047, .097), (s*.15, .047, .097)], .013, 16)
        pad(navy, (s*.151, .047, .097), X*.002, Y*.009, Z*.002)
        pad(black, (s*.124, .045, .023), X*.016, Y*.028, Z*.035)
        pad(alloy, (s*.141, .045, .028), X*.005, Y*.022, Z*.019)
        for i in range(3):
            pad(black, (s*.147, .039+i*.008, .028), X*.002, Y*.002, Z*.014)


def shield():
    # Compound curvature, a peaked top seal and nose relief along the lower edge.
    def lens(a, t, depth=0):
        y = cos(a)
        z = .059+.025*(1-y)+.029*max(y, 0)**28+t*(.082+.014*y-.023*y**28)
        r = 1.002-.146*((t-.36)*1.58)**2+depth
        return Vector((.154*sin(a)*r, .175*y*r+.006, z))
    samples = [-1.34+2.68*i/44 for i in range(45)]
    for m, inset, start, end in [(black, -.033, -.09, 1.075), (visor, 0, 0, 1)]:
        rings = []
        for a in samples:
            points = [lens(a, start+(end-start)*i/12, inset) for i in range(13)]
            rings.append(points+[p-Vector((sin(a), cos(a), 0))*.012 for p in reversed(points)])
        loft(m, rings)
    for t in (0, 1):
        tube(black, [lens(a, t) for a in samples], .004, 8)
    for s in sides:
        tube(black, [lens(s*1.34, i/12) for i in range(13)], .005)
        strap(navy, [(s*.143, .033, .109), (s*.154, .059, .108),
                     (s*.148, .084, .106)], Z*.017, X*.004)


def oxygen():
    # Moulded respirator with a soft face seal, ridged regulator and harness.
    for m, shift, scale in [(black, -.018, 1.13), (rubber, 0, 1)]:
        shell(m, [(0, y+shift, z, w*scale, d) for y, z, w, d in
                  [(.122, -.044, .044, .023), (.135, -.023, .074, .048),
                   (.141, .015, .078, .058), (.153, .044, .051, .046),
                   (.163, .075, .029, .028), (.164, .092, .011, .015)]], .83)
    for s in sides:
        for i in range(2):
            path = [(s*.14, .044, .036-.025*i), (s*.124, .092, .033-.029*i),
                    (s*.071, .153, .026-.041*i), (s*.044, .179, .018-.035*i)]
            strap(black, path, Z*.011, Y*.006)
            strap(olive, [(x+s*.004, y+.005, z) for x, y, z in path], Z*.008, Y*.005)
        tube(alloy, [(s*.061, .165, .011), (s*.073, .181, .011)], .009)
    for m, r, y in [(black, .035, .189), (alloy, .03, .202), (rubber, .026, .208)]:
        tube(m, [(0, y-.014, .014), (0, y+.005, .014)], r, 24)
    for j in range(-2, 3):
        pad(black, (0, .214, .014+j*.008), X*(.021-.003*abs(j)), Y*.001, Z*.002)
    tube(black, [(0, .158, -.008), (0, .187, -.047), (0, .21, -.071)], [.037, .031, .025], 20)
    tube(alloy, [(0, .189, -.048), (0, .202, -.062)], .03, 20)
    # The hose turns in under the harness near the neck axis to follow head turns.
    points, radii = [], []
    for i in range(101):
        t = i/100
        points.append((.061*t*t, .201+.094*sin(pi*t)-.202*t**4, -.061-.215*t))
        radii.append(.019+.0022*cos(i*pi/2))
    tube(black, points, radii, 14)
    emit("FlightHelmet", (0, .03, .243))


suit()
dome()
shield()
oxygen()
bpy.ops.wm.save_as_mainfile(filepath="models/source/Aircrew.blend", compress=True, copy=True)
bpy.ops.export_scene.gltf(filepath="models/aircrew.glb", export_format="GLB", export_yup=True)

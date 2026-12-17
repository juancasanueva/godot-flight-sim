"""Hangar 07 service set. From project root: blender -b --factory-startup -P models/service.py"""
import bpy
import bmesh
from math import cos, sin, tau, pi
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0


def paint(name, rgb, rough=.42, metal=0, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    rgba = tuple((v / 255)**2.2 for v in bytes.fromhex(rgb)) + (1,)
    m.diffuse_color = rgba
    bs = m.node_tree.nodes.get("Principled BSDF").inputs
    bs["Base Color"].default_value = rgba
    bs["Metallic"].default_value = metal
    bs["Roughness"].default_value = rough
    if glow:
        bs["Emission Color"].default_value = rgba
        bs["Emission Strength"].default_value = glow
    return m


gold = paint("Ramp yellow", "ffad19", .31, .19)
red = paint("Signal red", "c32b20", .28, .23)
white = paint("Ivory", "e2e5df", .28, .16)
steel = paint("Satin alloy", "a6b0bd", .29, .72)
charcoal = paint("Powder coat", "303841", .34, .34)
rubber = paint("Graphite rubber", "141721", .73)
glass = paint("Smoked blue", "234359", .14, .45)
amber = paint("Beacon", "ff7907", .24, 0, 3)
led = paint("Running light", "c9ecff", .2, 0, 2)
tail = paint("Red lens", "ff3017", .24, 0, 1.6)
orange = paint("Dayglow", "ff5c0b", .57, 0, .13)
lime = paint("Citron", "d5ef2f", .61, 0, .1)
silver = paint("Reflective tape", "e7efe4", .36, .12, .23)
navy = paint("Ripstop", "2c4059", .8)
cloth = paint("Pocket trim", "405774", .73)
leather = paint("Gloves", "704f38", .68)
sides = (-1, 1)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# Work in metres: lateral, depth, height. Each rigid part gets one mesh,
# with its own local pivot and material slots shared across the kit.
verts, faces, finish = [], [], []


def part(name, at=(0, 0, 0), parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -d, h) for x, d, h in verts], [], faces)
    materials = list(dict.fromkeys(m for m, smooth in finish))
    for m in materials:
        mesh.materials.append(m)
    for p, (m, smooth) in zip(mesh.polygons, finish):
        p.material_index = materials.index(m)
        p.use_smooth = smooth
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    verts.clear()
    faces.clear()
    finish.clear()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = (at[0], -at[1], at[2])
    return ob


def loft(m, rings, smooth=True):
    start, n = len(verts), len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for i in range(start, len(verts)-n, n):
        for j in range(n):
            k = i+(j+1) % n
            faces.append((i+j, k, k+n, i+j+n))
            finish.append((m, smooth))
    faces.extend([tuple(range(start, start+n)), tuple(range(len(verts)-n, len(verts)))])
    finish.extend([(m, False)]*2)


def box(m, center, size, bevel=0, angle=0):
    a, b, c = (i/2 for i in size)
    r = min(bevel, a*.5, b*.5, c*.87)
    rings = []
    levels = [(-c, r), (-c+r, 0), (c-r, 0), (c, r)] if r else [(-c, 0), (c, 0)]
    for h, inset in levels:
        ring = []
        for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            for j in range(2 if r else 1):
                x = u*(a-inset-r*(j == (u == v))*.78)
                y = v*(b-inset-r*(j != (u == v))*.78)
                ring.append((center[0]+x, center[1]+y*cos(angle)-h*sin(angle),
                             center[2]+h*cos(angle)+y*sin(angle)))
        rings.append(ring)
    loft(m, rings, False)


def ellipse(center, u, v, count=16):
    return [Vector(center)+u*cos(tau*i/count)+v*sin(tau*i/count) for i in range(count)]


def form(m, sections):
    loft(m, [ellipse((x, d, h), X*w, Y*b, 24) for x, d, h, w, b in sections])


def rod(m, a, b, r, end=None, n=12):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Z if abs(axis.z) < .9 else Y).normalized()
    v = axis.cross(u)
    e = end if end is not None else r
    loft(m, [ellipse(a, u*r, v*r, n), ellipse(b, u*e, v*e, n)])


def pipe(m, r, *points):
    for a, b in zip(points, points[1:]):
        rod(m, a, b, r)


def label(text, at, size, m, right=X):
    font = bpy.data.curves.new("Stencil", "FONT")
    font.body, font.size, font.align_x, font.align_y = text, size, 'CENTER', 'CENTER'
    font.offset = .012*size
    font.fill_mode = 'FRONT'
    ob = bpy.data.objects.new("Type", font)
    scene.collection.objects.link(ob)
    geo = ob.to_mesh()
    start = len(verts)
    verts.extend(Vector(at)+right*v.co.x+Z*v.co.y for v in geo.vertices)
    for p in geo.polygons:
        faces.append(tuple(start+i for i in p.vertices))
        finish.append((m, False))
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(font)


def four_wheels(parent, name, x, d, radius, width, bolts, hub):
    wheel(radius, width, bolts, hub)
    template = part(name, (x, d, radius), parent)
    for s, j in [(-1, 1), (1, -1), (-1, -1)]:
        other = template.copy()
        scene.collection.objects.link(other)
        other.location = (s*x, -j*d, radius)


def wheel(radius, width, bolts, hub):
    def disc(m, x, end, size):
        rod(m, (x, 0, 0), (end, 0, 0), radius*size, n=32)
    loft(rubber, [ellipse((x*width, 0, 0), Y*radius*r, Z*radius*r, 40)
                  for x, r in [(-.5, .76), (-.46, .92), (-.32, .982), (.32, .982), (.46, .92), (.5, .76)]])
    for i in range(32):
        a = i*tau/32
        box(charcoal, (0, -sin(a)*.98*radius, cos(a)*.98*radius), (width*.72, radius*.13, radius*.04), angle=a)
    disc(hub, -.52*width, .52*width, .63)
    for s in sides:
        x = s*width
        disc(charcoal, x*.52, x*.54, .51)
        disc(hub, x*.54, x*.57, .39)
        disc(steel, x*.57, x*.64, .19)
        for i in range(bolts):
            a = tau*i/bolts
            y, z = radius*.3*cos(a), radius*.3*sin(a)
            rod(steel, (x*.57, y, z), (x*.63, y, z), radius*.052, n=6)


def stripes(d, h, width, count):
    pitch = width/count
    box(rubber, (0, d, h), (width, .018, .15))
    for j in range(count):
        x = (j-count/2)*pitch
        loft(gold, [[(x+u*pitch, d+e, h+v) for u, v in ((0, -.074), (.5, -.074), (1, .074), (.5, .074))]
                    for e in (-.011, .011)], False)


def tractor():
    box(charcoal, (0, 0, .412), (1.38, 3.24, .38), .07)
    box(gold, (0, 0, .79), (1.79, 3.26, .32), .064)
    box(gold, (0, 1, .992), (1.68, 1.17, .18), .044)
    box(white, (0, -.386, 1.88), (1.76, 1.79, .115), .045)
    # Raked windshield, rubber glazing channels and opposing wiper arms.
    tint = paint("Cab tint", "335473", .19, .23)
    tint.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = .38
    tint.surface_render_method = 'BLENDED'
    loft(tint, [[(s*.773, d, h) for s, d in ((-1, front), (1, front), (1, .39), (-1, .39))]
                 for h, front in ((.918, -1.32), (1.85, -1.13))], False)
    for s in sides:
        x = s*.779
        pipe(white, .048, (x, -1.32, .924), (x, -1.13, 1.85), (x, .39, 1.85), (x, .39, .924))
        rod(charcoal, (x, -.93, .93), (x, -.93, 1.84), .032)
        rod(charcoal, (x, .18, .93), (x, .18, 1.84), .025)
        rod(rubber, (s*.52, -1.332, .975), (s*.32, -1.256, 1.37), .014)
        rod(rubber, (s*.61, -1.221, 1.54), (s*.055, -1.293, 1.19), .018)
        pipe(charcoal, .023, (x, -1.06, 1.71), (s*1.011, -1.06, 1.76), (s*1.011, -1.06, 1.54))
        box(rubber, (s*1.011, -1.06, 1.49), (.158, .098, .266), .027)
        box(steel, (s*1.011, -1.006, 1.49), (.127, .011, .213))
        box(gold, (.817*s, -.08, .561), (.173, 1.19, .517), .04)
        box(charcoal, (.9*s, -.035, .335), (.184, 1.17, .09), .022)
        for i in range(12):
            box(steel, (.964*s, -.54+i*.09, .38), (.055, .029, .01))
        for d in (-.578, .411):
            box(charcoal, (.907*s, d, .676), (.011, .014, .438))
        box(white, (.909*s, -.1, .704), (.017, .72, .265), .006)
        label("SFO  07", (.922*s, -.1, .706), .168, charcoal, -s*Y)
        box(charcoal, (.923*s, .26, .887), (.066, .18, .053), .014)
        pipe(steel, .019, (.892*s, .49, .86), (.962*s, .49, .86), (.962*s, .49, 1.36), (x, .49, 1.36), (x, .39, 1.36))
        for i in range(7):
            box(charcoal, (.9*s, .77+i*.093, .799), (.014, .048, .181), angle=.22)
        box(amber, (s*.681, -1.22, 1.889), (.182, .148, .065), .018)
        box(charcoal, (s*.65, -1.628, .786), (.39, .058, .2), .022)
        for j in (-1, 1):
            rod(steel, (.65*s+j*.083, -1.65, .783), (.65*s+j*.083, -1.69, .783), .074, n=20)
            rod(led, (.65*s+j*.083, -1.69, .783), (.65*s+j*.083, -1.702, .783), .057, n=20)
        box(tail, (s*.69, 1.629, .8), (.23, .052, .114), .015)
        box(rubber, (0, 1.629*s, .419), (1.872, .19, .264), .06)
        stripes(1.73*s, .425, 1.65, 10)
    box(charcoal, (0, -1.637, .779), (.778, .034, .267), .012)
    for i in range(5):
        box(steel, (0, -1.66, .694+.042*i), (.704, .014, .012))
    for h in (.279, .472):
        box(steel, (0, 1.797, h), (.252, .26, .061), .02)
    rod(gold, (0, 1.84, .211), (0, 1.84, .593), .036)
    label("TOW  07", (0, 1.637, .785), .193, charcoal)
    rod(rubber, (0, -.42, 1.94), (0, -.42, 2.003), .125, n=24)
    rod(charcoal, (.52, .32, 1.93), (.52, .46, 2.392), .017, .006)
    # Roof intake, dashboard and bucket seats behind tinted safety glass.
    box(charcoal, (0, .038, 1.954), (1.041, .46, .06), .023)
    for i in range(10):
        box(steel, (-.44+i*.096, .038, 1.986), (.043, .431, .017))
    box(charcoal, (0, -1.008, 1.009), (1.545, .421, .185), .058)
    for s in sides:
        x = .344*s
        box(rubber, (x, -.043, 1.213), (.525, .175, .589), .073, -.156)
        box(charcoal, (x, .024, 1.565), (.335, .155, .171), .052)
        for j in sides:
            for i in range(3):
                box(white if i == 1 else red, (.902*s, j*1.253+i*.081, .743), (.012, .074, .059))
            rod(steel, (s*.79, -.431*j, .558), (s*.922, -.431*j, .558), .019, n=6)
    rod(charcoal, (0, -1.324, .946), (0, -1.147, 1.838), .016)
    for h in (.95, 1.827):
        rod(rubber, (-.79, -1.33+(h-.95)*.2, h), (.79, -1.33+(h-.95)*.2, h), .026)
    rod(rubber, (-.344, -1, 1.001), (-.344, -.732, 1.186), .044)
    rim = ellipse((-.344, -.732, 1.186), X*.191, (Z-Y)*.135, 24)
    pipe(rubber, .017, *rim, rim[0])
    body = part("Tractor", (11.85, 2.4, 0))
    rod(amber, (0, 0, 0), (0, 0, .154), .098, .082, 24)
    box(led, (0, .087, .08), (.06, .021, .109))
    part("Beacon", (0, -.42, 2), body)
    torso(True)
    for s in sides:
        sleeve((.222*s, 0, 1.363), (.263*s, .186, 1.127), .085, orange)
        sleeve((.263*s, .186, 1.127), (.19*s, .445, 1.326), .068, silver)
        glove((.19*s, .445, 1.326))
    part("Operator", (-.344, -.287, -.14), body).rotation_euler.z = pi
    four_wheels(body, "Wheel", .79, 1.034, .317, .263, 8, white)


def lift():
    box(charcoal, (0, 0, .233), (1.21, 2.035, .254), .047)
    box(gold, (0, 0, .412), (1.38, 2.08, .177), .036)
    for s in sides:
        box(charcoal, (.56*s, 0, .514), (.16, 1.975, .072), .012)
        box(gold, (.674*s, 0, .307), (.103, 1.087, .309), .03)
        for i in range(6):
            box(rubber, (.73*s, .153+i*.055, .323), (.012, .032, .139))
        label("DC  24", (.731*s, -.231, .308), .126, charcoal, -s*Y)
        stripes(1.05*s, .384, 1.236, 9)
    base = part("Lift", (-11.85, 6, 0))
    four_wheels(base, "Drive", .669, .798, .198, .166, 5, gold)
    # Paired scissor frames share a centre pivot. Keep the end pins 1.72 m apart.
    for i in range(2):
        for s in sides:
            for j in sides:
                x = j*(.55+s*.047)
                box(gold, (x, 0, 0), (.077, 1.824, .112), .019)
                for d in (-.86, 0, .86):
                    rod(charcoal, (x-.046, d, 0), (x+.046, d, 0), .064)
                    rod(steel, (x-.057, d, 0), (x+.057, d, 0), .038, n=8)
            rod(steel, (-.55, .86, 0), (.55, .86, 0), .036)
            name = ("Lower", "Upper")[i] + ("Inner" if s < 0 else "Outer")
            part(name, (0, 0, .7815+i*.535), base).rotation_euler.x = s*.316
    box(charcoal, (0, 0, 0), (1.53, 2.163, .174), .036)
    box(steel, (0, 0, .093), (1.45, 2.08, .027))
    for s in sides:
        box(gold, (.746*s, 0, .18), (.035, 2.088, .174), .01)
        stripes(1.088*s, 0, 1.43, 9)
        box(gold, (0, 1.031*s, .18), (1.49, .043, .174))
        for d in (-1, 0, 1):
            rod(gold, (.708*s, d, .107), (.708*s, d, 1.197), .029)
            rod(charcoal, (.708*s, d, .1), (.708*s, d, .263), .044)
        for h in (.663, 1.19):
            rod(gold, (.708*s, -1.02, h), (.708*s, 1.02, h), .029)
            rod(gold, (-.708, s, h), (.708, s, h), .029)
        box(white, (.714*s, -.52, .923), (.034, .818, .34), .01)
        label("SFO  /  LIFT", (.734*s, -.52, .931), .142, charcoal, -s*Y)
    box(charcoal, (.4, .908, 1.145), (.496, .307, .194), .036)
    box(steel, (.4, .904, 1.245), (.452, .259, .014))
    for i, m in enumerate((red, gold, lime)):
        rod(m, (.345+.09*i, .907, 1.245), (.345+.09*i, .907, 1.289), .034)
    rod(rubber, (.242, .913, 1.247), (.242, .883, 1.413), .021)
    rod(rubber, (.242, .883, 1.397), (.242, .874, 1.447), .042)
    part("Basket", (0, 0, 1.67), base)


def bench():
    brushed = paint("Brushed aluminium", "9da6af", .53, .59)
    box(charcoal, (0, 0, .203), (2.12, .838, .115), .03)
    box(red, (0, 0, .665), (2.116, .825, .877), .046)
    for s in sides:
        box(rubber, (.508*s, .411, .666), (.981, .019, .764))
        for i in range(6):
            h = .36 + i*.13
            box(red, (.508*s, .431, h), (.95, .042, .118), .01)
            box(brushed, (.508*s, .467, h+.036), (.895, .044, .026), .01)
            box(white, (.508*s-.33, .456, h-.014), (.143, .01, .046))
        pipe(steel, .024, (s*1.04, -.276, .966), (s*1.169, -.276, .966),
             (s*1.169, .276, .966), (s*1.04, .276, .966))
        for j in sides:
            x, d = .893*s, .295*j
            box(steel, (x, d, .135), (.114, .14, .061), .009)
            rod(rubber, (x-.042, d, .079), (x+.042, d, .079), .079, n=20)
            rod(steel, (x-.051, d, .079), (x+.051, d, .079), .041)
    box(steel, (0, 0, 1.132), (2.155, .857, .08), .023)
    box(rubber, (0, 0, 1.172), (2.062, .79, .019))
    table = part("ToolChest", (-16, -14, 0))
    table.rotation_euler.z = pi/2
    box(charcoal, (-.56, 0, 1.314), (.643, .385, .269), .039)
    box(red, (-.56, 0, 1.388), (.655, .399, .08), .018)
    pipe(steel, .016, (-.692, 0, 1.42), (-.692, 0, 1.51), (-.428, 0, 1.51), (-.428, 0, 1.42))
    for x in (-.773, -.347):
        box(steel, (x, .205, 1.36), (.055, .027, .09))
    for i in range(8):
        x = i*.056
        rod(steel, (x, .22, 1.174), (x, .22, 1.222+i*.007), .019, n=10)
    for x, m in ((.682, red), (.813, white), (.913, charcoal)):
        rod(m, (x, -.208, 1.18), (x, -.208, 1.393), .047)
        rod(steel, (x, -.208, 1.389), (x, -.208, 1.413), .047, .026)
        rod(rubber, (x, -.208, 1.41), (x, -.208, 1.44), .017)
    tools = part("Sockets", parent=table)
    # A second station with a hose spool, inline regulator and steel gas bottle.
    for s in sides:
        x = .41*s
        box(charcoal, (x, 0, 1.225), (.155, .604, .084), .026)
        pipe(steel, .032, (x, -.225, 1.23), (x, 0, 1.58), (x, .225, 1.23))
        rod(charcoal, (.321*s, 0, 1.58), (.353*s, 0, 1.58), .338, n=36)
        rod(gold, (.353*s, 0, 1.58), (.364*s, 0, 1.58), .301, n=36)
    rod(steel, (-.485, 0, 1.58), (.485, 0, 1.58), .069)
    for i in range(15):
        x = -.296+i*.042
        rod(rubber, (x-.019, 0, 1.58), (x+.019, 0, 1.58), .264, n=32)
    pipe(rubber, .021, (.226, .25, 1.61), (.29, .385, 1.34), (.373, .465, 1.187),
         (.571, .52, .995), (.815, .521, 1.048), (.852, .421, 1.208))
    rod(gold, (.852, .421, 1.208), (.852, .264, 1.257), .036)
    form(steel, [(-.779, 0, h, r, r) for h, r in [(1.18, .133), (1.216, .15), (1.76, .15),
                                                  (1.809, .129), (1.855, .064), (1.92, .047)]])
    rod(red, (-.779, 0, 1.9), (-.779, 0, 1.946), .071)
    rod(charcoal, (-.779, .027, 1.89), (-.779, .132, 1.89), .064)
    rod(white, (-.779, .132, 1.89), (-.779, .141, 1.89), .055)
    rod(rubber, (-.779, .143, 1.89), (-.809, .143, 1.927), .005)
    spool = part("AirLine")
    # Linked cabinets share geometry. Keep both worktop variants editable in place.
    for side in sides:
        for d in (-14, -11, 6, 9, 13):
            if side == -1 and d == -14:
                continue
            station = table.copy()
            scene.collection.objects.link(station)
            station.location = (side*16, -d, 0)
            station.rotation_euler.z = -side*pi/2
            if d != 13:
                equipment = spool if d in (-11, 9) else tools
                if equipment.parent:
                    equipment = equipment.copy()
                    scene.collection.objects.link(equipment)
                equipment.parent = station


def sleeve(a, b, width, cuff):
    start = Vector(a)
    direction = Vector(b)-start
    u = direction.cross(X).normalized()
    v = direction.normalized().cross(u)
    rings = []
    for t, r in [(-.12, .48), (-.053, .88), (.08, 1), (.31, .97), (.65, .81),
                 (.7, .86), (.74, .79), (.84, .83), (.9, .71), (1.04, .68)]:
        rings.append(ellipse(start+t*direction, u*r*width, v*r*width))
    loft(navy, rings)
    rod(cuff, start+.425*direction, start+.541*direction, .97*width)


def torso(marshal):
    vest = orange if marshal else lime
    skin = paint("Complexion", "995738" if marshal else "c68662", .68)
    form(navy, [(0, 0, .803, .127, .099), (0, 0, .883, .205, .142), (0, 0, 1, .185, .129)])
    form(rubber, [(0, 0, h, .197, .151) for h in (.936, .99)])
    box(steel, (0, .158, .963), (.088, .018, .046))
    box(charcoal, (-.193, .056, .933), (.085, .115, .112), .011)
    form(vest, [(0, 0, .982, .203, .148), (0, 0, 1.019, .208, .15),
                (0, 0, 1.107, .184, .133), (0, .004, 1.242, .209, .152),
                (0, 0, 1.36, .234, .143), (0, 0, 1.413, .211, .118), (0, 0, 1.461, .092, .089)])
    for h, w, depth in ((1.046, .207, .15), (1.139, .2, .147)):
        form(silver, [(0, 0, h, w, depth), (0, 0, h+.046, w, depth)])
    for s in sides:
        for j in sides:
            loft(silver, [[(s*x+u, j*(d-.44*s*u+v), h)
                           for u, v in ((-.023, 0), (.023, 0), (.023, .008), (-.023, .008))]
                          for x, d, h in ((.108, .117, 1.18), (.117, .137, 1.25), (.138, .122, 1.36),
                                          (.138, .098, 1.415), (.12, .061, 1.446), (.117, .001, 1.457))], False)
    pipe(charcoal, .007, (0, .152, 1), (0, .144, 1.117), (0, .166, 1.238), (0, .149, 1.36), (0, .099, 1.44))
    box(navy, (0, -.151, 1.298), (.182, .021, .1), .008)
    label("RAMP", (0, -.164, 1.298), .054, silver, -X)
    for s in sides:
        box(navy, (s*.113, .118, 1.073), (.116, .047, .092), .012)
        box(vest, (s*.113, .144, 1.095), (.119, .009, .039))
        rod(charcoal, (s*.113, .15, 1.095), (s*.113, .154, 1.095), .008)
    box(charcoal, (.108, .143, 1.28), (.074, .04, .11), .008)
    rod(rubber, (.134, .148, 1.32), (.143, .143, 1.438), .005)
    for i in range(4):
        box(steel, (.108, .165, 1.281+i*.009), (.049, .005, .003))
    box(white, (-.113, .145, 1.263), (.067, .009, .082))
    box(glass, (-.113, .153, 1.272), (.042, .009, .042))
    rod(skin, (0, 0, 1.422), (0, .015, 1.55), .067)
    rod(navy, (0, 0, 1.433), (0, 0, 1.482), .098, .088)
    start = len(verts)
    form(skin, [(0, .067, 1.484, .041, .052), (0, .043, 1.524, .079, .083),
                (0, .019, 1.581, .092, .11), (0, .012, 1.669, .095, .113), (0, 0, 1.729, .068, .083)])
    form(skin, [(0, .123, 1.561, .019, .018), (0, .136, 1.575, .016, .019), (0, .124, 1.608, .009, .009)])
    rod(leather, (-.027, .127, 1.538), (.027, .127, 1.538), .003)
    form(glass, [(0, .062, 1.588, .091, .077), (0, .056, 1.635, .105, .093)])
    rod(rubber, (-.092, .095, 1.635), (.092, .095, 1.635), .009)
    for s in sides:
        rod(rubber, (.084*s, 0, 1.586), (.136*s, 0, 1.586), .069, n=20)
        rod(gold, (.134*s, 0, 1.586), (.153*s, 0, 1.586), .053, .047, 20)
        pipe(charcoal, .009, (.151*s, 0, 1.584), (.138*s, -.017, 1.693), (.1*s, -.017, 1.724))
    pipe(rubber, .005, (-.14, .01, 1.565), (-.101, .093, 1.508), (-.034, .152, 1.533))
    rod(rubber, (-.05, .152, 1.533), (-.022, .152, 1.533), .012)
    hat = white if marshal else gold
    form(hat, [(0, 0, 1.656, .12, .144), (0, 0, 1.711, .117, .139),
               (0, 0, 1.756, .091, .11), (0, 0, 1.781, .046, .067)])
    form(hat, [(0, .03, h, .139, .181) for h in (1.652, 1.667)])
    pipe(hat, .014, (0, -.129, 1.711), (0, -.062, 1.779), (0, .064, 1.779), (0, .133, 1.703))
    label("07", (0, .146, 1.693), .044, navy)
    if not marshal:
        # Tilt the inspector's head toward the tablet, pivoting at the neck.
        for i in range(start, len(verts)):
            x, d, z = verts[i]
            verts[i] = (x, d*cos(.37)+(z-1.48)*sin(.37), 1.48+(z-1.48)*cos(.37)-d*sin(.37))


def crew(marshal):
    vest = orange if marshal else lime
    for s in sides:
        x, d = .19*s, (.122 if marshal else -.09)*s
        # Boot sole, asymmetric toe and laces.
        box(rubber, (x, d+.046, .026), (.151, .308, .052), .023)
        form(rubber, [(x, d+.049, .041, .077, .155), (x, d+.048, .096, .075, .152),
                      (x, d+.026, .128, .071, .108), (x, d, .209, .068, .081)])
        for i in range(4):
            rod(cloth, (x-.04, d+.122-.011*i, .134+i*.012), (x+.04, d+.122-.011*i, .134+i*.012), .005)
        form(navy, [(x, d, .158, .081, .092), (x, d, .206, .089, .098),
                    (x, d, .228, .079, .091), (x, d*.89, .353, .085, .092),
                    (.179*s, d*.77, .39, .091, .098), (.18*s, d*.72, .407, .083, .091),
                    (.171*s, d*.67, .452, .087, .09), (.17*s, d*.63, .49, .086, .102),
                    (.166*s, d*.6, .514, .092, .107), (.159*s, d*.54, .546, .084, .096),
                    (.153*s, d*.53, .577, .094, .106), (.15*s, d*.51, .591, .09, .101),
                    (.142*s, d*.49, .654, .095, .111), (.112*s, d*.22, .82, .111, .123),
                    (.098*s, 0, .961, .11, .131)])
        form(silver, [(x, d*.95, .253, .087, .096), (x, d*.92, .291, .088, .096)])
        box(cloth, (.225*s, d*.39, .679), (.052, .148, .186), .021)
        box(navy, (.251*s, d*.39, .731), (.022, .153, .058), .007)
        box(charcoal, (.165*s, d*.61+.092, .492), (.125, .044, .154), .02)
        for k in range(3):
            box(rubber, (.165*s, d*.61+.115, .46+k*.034), (.093, .009, .015), .004)
    torso(marshal)
    # Bent arms, individually modelled glove fingers and equipment.
    for s in sides:
        if marshal and s == 1:
            continue
        shoulder = (.222*s, 0, 1.363)
        elbow = (.299*s, .042, 1.07)
        wrist = (-.285, .23, .849) if marshal else (.158*s, .334, 1.18)
        sleeve(shoulder, elbow, .089, vest)
        sleeve(elbow, wrist, .072, silver)
        glove(wrist)
    if marshal:
        baton((-.285, .23, .849), (-.392, .524, .58))
    else:
        box(rubber, (0, .352, 1.241), (.316, .038, .223), .017, -.59)
        box(glass, (0, .335, 1.253), (.281, .012, .194), angle=-.59)
        for i in range(4):
            box(led, (-.04, .305+i*.014, 1.23+i*.02), (.122, .007, .005))
        label("07", (0, .38, 1.23), .059, steel)
    if marshal:
        worker = part("Marshaller", (-6.4, -3.9, 0))
        worker.rotation_euler.z = 1.65
        sleeve((0, 0, 0), (.038, .013, -.313), .089, vest)
        sleeve((.038, .013, -.313), (.104, .124, -.56), .07, silver)
        glove((.104, .124, -.56))
        baton((.104, .124, -.56), (.176, .208, -.944))
        part("SignalArm", (.222, 0, 1.363), worker).rotation_euler.y = -2.45
    else:
        part("Inspector", (5, 4.1, 0)).rotation_euler.z = -1.9


def glove(at):
    x, d, h = at
    box(leather, at, (.092, .112, .109), .033)
    for i in range(4):
        rod(rubber, (x-.042, d+.045, h-.037+i*.025), (x+.031, d+.053, h-.037+i*.025), .013)
    rod(leather, (x-.035, d, h+.031), (x-.047, d+.062, h+.011), .021)


def baton(at, tip):
    def point(t):
        return Vector(at).lerp(Vector(tip), t)
    rod(rubber, point(-.23), point(.22), .023)
    rod(silver, point(.18), point(.25), .033)
    rod(tail, point(.25), tip, .031, .025)
    rod(white, point(.97), tip, .026)


if globals().get("__name__", "__main__") == "__main__":
    tractor()
    lift()
    bench()
    crew(True)
    crew(False)
    bpy.ops.wm.save_as_mainfile(filepath="models/source/Service.blend", compress=True, copy=True)
    bpy.ops.export_scene.gltf(filepath="models/service.glb", export_format="GLB", export_yup=True)

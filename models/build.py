"""Original exterior studies, measured in metres; run in a fresh Blender scene."""
from math import cos, sin, tau
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process, not an open project.")

# Draw sections along the aft axis. Convert to Blender's +Y forward at export.
verts, faces, paint, palette = [], [], [], []


def material(name, color, metal=0.1, rough=0.45, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgb = tuple((channel / 255)**2.2 for channel in bytes.fromhex(color)) + (1,)
    mat.diffuse_color = rgb
    bs = mat.node_tree.nodes.get('Principled BSDF').inputs
    bs['Base Color'].default_value = rgb
    bs['Metallic'].default_value = metal
    bs['Roughness'].default_value = rough
    bs['Emission Color'].default_value = rgb
    bs['Emission Strength'].default_value = glow
    palette.append(mat)
    return len(palette) - 1


def loft(rows, color, smooth=False):
    """Connect successive contour rings; allow per-strip and per-facet finishes."""
    n = len(rows[0])
    start = len(verts)
    for i, row in enumerate(rows):
        offset = len(verts)
        verts.extend(row)
        if i:
            for j in range(n):
                a, b = offset + j, offset + (j + 1) % n
                faces.append((a-n, b-n, b, a))
                paint.append((color(i-1, j) if callable(color) else color, smooth))
    for k, ids in ((0, reversed(range(start, start+n))), (len(rows)-2, range(offset, offset+n))):
        faces.append(tuple(ids))
        paint.append((color(k, 0) if callable(color) else color, False))


def beam(a, b, radius, color, sides=8):
    axis = Vector(b) - Vector(a)
    u = axis.orthogonal().normalized() * radius
    v = axis.normalized().cross(u)
    ring = [u*cos(i*tau/sides) + v*sin(i*tau/sides) for i in range(sides)]
    loft([[Vector(p) + d for d in ring] for p in (a, b)], color, sides > 6)


def plate(points, depth, color):
    loft([points, [Vector(p) + Vector(depth) for p in points]], color)


def box(x, y, z, w, length, h, color):
    plate([(x+i*w/2, y+j*length/2, z-h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
          (0,0,h), color)


def export(name):
    bpy.ops.object.select_all(action='DESELECT')
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, -y, z) for x,y,z in verts], [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    for face, (color, smooth) in zip(mesh.polygons, paint):
        face.material_index = color
        face.use_smooth = smooth
    assert not mesh.validate(), 'Invalid geometry'
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh.calc_loop_triangles()
    print(name, len(mesh.loop_triangles), "triangles; bounds", obj.bound_box[0][:], obj.bound_box[6][:])
    result = bpy.ops.export_scene.gltf(filepath='models/'+name+'.glb', export_format='GLB',
                                       use_selection=True, export_yup=True)
    assert 'FINISHED' in result
    for batch in (verts, faces, paint, palette):
        batch.clear()


def shell(sections, color, x=0, n=48, power=1, smooth=True):
    def curve(t):
        return abs(t)**power * (-1 if t < 0 else 1)
    loft([[(x + w*curve(cos(t*tau/n)), y, z + h*curve(sin(t*tau/n))) for t in range(n)]
          for y,z,w,h in sections], color, smooth)


def jet():
    grey = material('Storm grey', '8995a2', .27)
    silver = material('Mist', 'b5bfc6', .32)
    panel = material('Slate', '74818f', .26)
    seam = material('Joints', '505968')
    black = material('Carbon', '1d2834', .3)
    dark = material('Night blue', '19334d', .38)
    glass = material('Smoked glass', '334c5f', .75, .12)
    ivory = material('Ivory', 'eef3ea')
    orange = material('Marigold', 'ff9d27')
    metal = material('Titanium', '928c85', .72, .29)
    ash = material('Pewter', '544d4c', .55)
    hot = material('Amber', 'ff7b32', .2, .5, 2.8)
    red = material('Ruby', 'ff180a', glow=5)
    green = material('Jade', '22ffbb', glow=5)

    # Body, chin fairing and raised spine
    shell([(-7.65,-.13,.01,.01),(-7.3,-.1,.135,.13),(-6.9,-.08,.24,.23),
           (-6.2,-.04,.39,.39),(-5.65,0,.49,.5),(-5.58,0,.5,.51),
           (-5,0,.54,.56),(-4,0,.58,.59),(-3,.01,.63,.61),(-2,0,.73,.66),
           (-1,-.04,.8,.76),(0,-.055,.84,.83),(1.6,-.05,.86,.86),
           (3.3,-.04,.84,.84),(4.5,-.05,.795,.795),(5.45,-.04,.7,.7),
           (5.62,-.04,.67,.67)],
          lambda i,j: panel if i < 4 else seam if i == 4 else silver if i < 8 or j>=24 else grey)
    shell([(-3.52,-.65,.53,.31),(-3.48,-.65,.58,.36),(-3.28,-.65,.61,.41),
           (-2.7,-.63,.65,.445),(-1.7,-.55,.7,.48),(-.5,-.4,.74,.54),
           (1,-.2,.72,.56)], lambda i,j: seam if i==0 else silver, power=.76)
    shell([(-3.525,-.65,.49,.28),(-3.51,-.65,.49,.28)], black, power=.76)
    shell([(-3,.43,.38,.26),(-2,.46,.48,.355),(-1,.52,.52,.39),
           (.5,.53,.48,.395),(2,.6,.35,.27),(3,.62,.22,.21)],grey)
    # Blue bubble canopy, bow and rubber gasket
    canopy = [(-5.31,.45,.12,.1),(-5.02,.52,.32,.28),(-4.52,.62,.405,.45),
              (-4.2,.66,.432,.495),(-3.72,.68,.44,.495),(-3.15,.665,.427,.435),
              (-2.89,.65,.41,.38),(-2.39,.62,.39,.29),(-2.1,.59,.36,.19)]
    shell([(y,z-.11,w+.044,h*.8) for y,z,w,h in canopy],black)
    shell(canopy, glass)
    y,z,w,h = canopy[6]
    shell([(y-.04,z,w+.02,h+.02),(y+.04,z,w+.02,h+.02)],black)
    # Thin circumferential panel breaks
    for y,z,r in [(1.6,-.05,.86),(3.3,-.04,.84),(4.5,-.05,.795)]:
        shell([(y-.014,z,r+.003,r+.003),(y+.014,z,r+.003,r+.003)],seam)
    shell([(5.56,-.04,.67,.67),(5.77,-.04,.69,.69),(5.85,-.04,.68,.68),
           (6.1,-.04,.655,.655),(6.18,-.04,.64,.64),(6.97,-.04,.51,.51)],
          lambda i,j: [ash,metal,black,metal,ash if j%3==0 else metal][i],smooth=False)
    shell([(6.969,-.04,.484,.484),(6.98,-.04,.48,.48)],black)
    for i in range(16):
        t = i*tau/16
        def radial(y, r):
            return (r*cos(t), y, r*sin(t)-.04)
        beam(radial(6.18,.641), radial(6.96,.513), .012, black)
        beam(radial(6.983,.305), radial(6.983,.435), .015, ash)
    shell([(6.98,-.04,.32,.32),(6.987,-.04,.32,.32)],hot)
    shell([(6.988,-.04,.277,.277),(6.99,-.04,.277,.277)],black)
    shell([(6.99,-.04,.184,.184),(6.993,-.04,.184,.184)],ash)

    for s in (-1,1):
        # Contoured wing planform: convex top, narrow bevel along leading edge
        def foil(stations, color):
            rows = []
            for x,y,end,z,h in stations:
                rows.append([(s*x, y+(end-y)*u, z+h*v) for u,v in
                             [(0,0),(.02,.68),(.18,1),(.8,1),(.996,.18),(1,-.15),
                              (.8,-.72),(.22,-.9),(.02,-.58)]])
            loft(rows,color)
        foil([(.45,-4.55,5.45,.02,.165),(.78,-3.72,5.61,.045,.15),
              (1.14,-1.69,5.98,.02,.139),(1.39,-.73,6.12,0,.095)],
             lambda i,j: silver if j>=5 or i==0 else grey)
        foil([(1,-1.59,3.54,.02,.144),(1.53,-1.12,3.54,.02,.135),
              (4.72,1.58,3.54,.02,.055),(4.88,1.75,3.54,.02,.044)],
             lambda i,j: silver if j in (0,1,6,7,8) else panel if j==3 else grey)
        foil([(.46,3.88,6.84,-.035,.10),(1.31,4.36,7.12,-.1,.087),
              (2.79,5.68,6.89,-.29,.047)],
             lambda i,j: silver if j in (0,1) else grey)
        # Wing accents sit on the constant-slope center strip.
        def top(x,y):
            return (s*x, y, .159-(x-1.53)*.0251)
        def band(a,b,color):
            plate([top(x,y) for x,y in [(a, .69*a-1.10),(b,.69*b-1.10),
                   (b,2.54+.17*b),(a,2.54+.17*a)]], (0,0,-.02), color)
        band(4.09,4.14,ivory)
        band(4.15,4.31,orange)
        band(4.32,4.71,dark)
        for a,b in [((1.57,-.16),(4.7,1.98)),((1.57,2.62),(4.7,3.16)),
                    ((1.73,.02),(1.73,2.66)),((3.45,1.13),(3.45,2.96))]:
            beam(top(*a),top(*b),.011,seam)
        for j in range(8):
            beam(top(1.81+j*.05,.59),top(1.81+j*.05,.97),.017,panel)
        # Low-contrast wing roundels with a high-contrast compass needle.
        center = Vector(top(2.84,1.8))
        normal = Vector((s*.0251,0,1))
        for r,h,color in [(.41,.002,seam),(.355,.004,silver),(.30,.006,dark)]:
            beam(center-.018*normal,center+h*normal,r,color,36)
        plate([Vector(top(2.84+dx,1.8+dy))+.009*normal
               for dx,dy in [(0,-.28),(.18,.21),(0,.105),(-.18,.21)]],(0,0,-.02),ivory)
        for j in range(16):
            x = 1.83 + .135*j
            p = Vector(top(x,2.52+.17*x))
            beam(p-normal*.009,p+normal*.001,.015,seam,6)
        for j in range(7):
            y = -.83+j*.21
            beam((s*.308,y,.82),(s*.342,y,.79),.017,seam)
        beam((s*.181,3.8,.85),(s*.181,4.52,.85),.033,ivory)
        for y in (3.3,4.85):
            beam((s*.19,y,.62),(s*.19,y,.97),.011,seam)
        # Matching tailplane panels
        def tail(x,y):
            return (s*x, y, -.01-(x-1.31)*.156)
        for a,b in [((1.36,4.93),(2.71,5.86)), ((1.36,6.52),(2.71,6.63)),
                    ((2.34,5.62),(2.34,6.6))]:
            beam(tail(*a),tail(*b),.012,seam)
        beam((4.84*s,1.82,.02),(4.84*s,2.14,.02),.07,green if s>0 else red)
        for i in range(4):
            beam((s*.48,-4.9+i*.11,.3),(s*.54,-4.86+i*.11,.19),.018,seam)
        plate([(s*.67,3.05,-.36),(s*.95,4.05,-1.07),(s*.97,4.75,-1.07),
               (s*.67,4.49,-.36)],(.06*s,0,0),panel)
        beam((s*1.05,3.7,.164),(s*1.05,5.58,.087),.025,seam)
        for i in range(3):
            y=4.2+i*.37
            beam((s*1.07,y,.15-(y-4.2)*.04),(s*1.25,y,.12-(y-4.2)*.035),.016,panel)
    # Swept fin and original Pacific Sun livery
    shell([(1.28,.73,.105,.14),(2.81,.75,.19,.4),(4.99,.735,.17,.415),
           (5.68,.78,.136,.235),(5.94,.76,.116,.14)],grey,power=.65)
    def fin(points, width, color):
        plate([(-width,y,z) for y,z in points],(2*width,0,0),color)
    fin([(2.57,.96),(3.12,1.48),(4.78,3.32),(5.78,3.32),(5.11,1.01)],.076,grey)
    fin([(3.2,1.51),(4.77,3.34),(5.77,3.34),(5.24,1.51)],.078,dark)
    fin([(4.55,3.06),(4.69,3.22),(5.75,3.22),(5.71,3.06)],.08,orange)
    fin([(3.23,1.53),(3.48,1.82),(5.32,1.82),(5.24,1.53)],.08,orange)
    fin([(4.68+.37*cos(t*tau/32),2.42+.37*sin(t*tau/32)) for t in range(32)],.082,orange)
    fin([(3.94,1.96),(4.46,2.54),(4.66,2.31),(4.92,2.56),(5.33,1.96)],.084,ivory)
    for s in (-1,1):
        beam((s*.079,4.85,1.12),(s*.079,5.34,3.04),.011,black)
    beam((0,4.81,3.33),(0,5.8,3.33),.081,dark)
    beam((0,5.76,3.33),(0,5.86,3.33),.075,red)
    export('jet')



def gate():
    paint = material('International orange', 'd64925', .25)
    edge = material('Sunlit steel', 'ec602e', .28)
    inner = material('Oxide red', '9f311b', .28)
    deck = material('Roadway', '585457')
    concrete = material('Marine concrete', '999189')
    beacon = material('Beacon', 'ff3416', glow=6)
    lamp = material('Streetlamp', 'ffe3bb', glow=1.5)
    stripe = material('Lane stripe', 'fff2c9')
    # The southern approach reaches farther inland than the northern one.
    mid, length = 150, 3100
    box(0,mid,72,28,length,2,deck)
    box(0,mid,73.35,.72,length,.76,concrete)
    for s in (-1,1):
        for x in (4,7.5):
            for y in range(-1395,1700,12):
                box(s*x,y,73.02,.16,5,.05,stripe)
        for x in (11,13.8):
            box(s*x,mid,73.55,.38,length,1.3,paint)
        box(s*12.3,mid,73,2.4,length,.18,concrete)
        # Warren truss, street lamps and walkway rails
        x = s*13.4
        for z in (64,70.8):
            box(x,mid,z,1.1,length,.94,paint)
        for y in range(-1400,1700,20):
            for a,b in [(0,10),(20,10)]:
                beam((x,y+a,64),(x,y+b,71),.45,paint,4)
            box(x,y,67,.62,.65,7,inner)
            if y%40 == 0:
                box(0,y,64,27,.64,.78,inner)
                box(s*11,y,77,.24,.24,10,paint)
                beam((s*11,y,82),(s*8.9,y,82.6),.14,paint)
                box(s*8.8,y,82.52,1.05,.42,.3,lamp)
        # Continuous main cables and paired suspension lines
        def sag(y):
            d = abs(y)
            if d <= 640:
                return 82 + 140*(d/640)**2
            t = (984-d)/344
            return 74 + 148*(.34*t + .66*t*t)
        for y in range(-984,984,8):
            z = sag(y)
            beam((x,y,z),(x,y+8,sag(y+8)),.96,edge,10)
            if y%16 == 0 and abs(y)!=640:
                beam((x,y,71),(x,y,z),.32,paint)
                box(x,y,z,2.06,1.2,2.08,inner)

    for sign in (-1,1):
        y = 640*sign
        box(0,y,2,54,30,12,concrete)
        box(0,y,9,47,24,4,concrete)
        box(0,y,15,45,21,10,paint)
        for s in (-1,1):
            # Recessed faces and stepped art-deco ribs catch the low sun.
            x = 16*s
            box(x,y,120,7,12,202,paint)
            for i in (-1,1):
                for dx in (-2.85,0,2.85):
                    box(x+dx,y+i*6,117,1.25,1.5,209,edge)
                box(x+i*3.5,y,118,.95,6.3,207,inner)
            box(x,y,222,8.8,14,2,edge)
            box(x,y,224,6.5,10,2.5,paint)
            box(x,y,226,2.2,2.2,1.8,beacon)
        for z in (28,58,98,133,164,191,215):
            box(0,y,z,26,10,6,paint)
            for dz in (-3,3):
                box(0,y,z+dz,27,11,.88,edge)
            for s in (-1,1):
                plate([(s*12.75,y-4,z-3),(s*6,y-4,z-3),(s*12.75,y-4,z-9)],(0,8,0),inner)
        # Landward anchorages and elevated approach spans
        piers = [984,1120,1260,1390]
        if sign == 1:
            piers.extend([1540,1690])
        for d in piers:
            box(0,sign*d,61,30,13,6,concrete)
            for s in (-1,1):
                box(s*10,sign*d,27,5,8,66,concrete)
                if d == 984:
                    box(s*14,sign*d,67,7,26,22,concrete)
    export('gate')


jet()
gate()

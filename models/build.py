"""Original exterior studies, measured in metres; run in a fresh Blender scene."""
from math import cos, sin, tau
import sys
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


def export(name, uv=None):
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
    if uv:
        layer = mesh.uv_layers.new(name='Paint')
        for face in mesh.polygons:
            for i in face.loop_indices:
                u,v = uv(mesh.loops[i].vertex_index,face.normal.x)
                layer.data[i].uv = (u/2048,v/2048)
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
    sys.path.insert(0, 'models')
    sys.dont_write_bytecode = True
    from jet_art.skin import belly, enamel, projection
    skin = material('Pacific haze', 'ffffff', .24)
    enamel(palette[skin])
    mist = material('Underside', 'a4aeb5', .19)
    panel = material('Slate', '657789', .27)
    seam = material('Joints', '414e5c')
    black = material('Carbon', '131a23', .2)
    glass = material('Amber smoke', 'a98149', .28, .105)
    canopy_mat = palette[glass]
    canopy_mat.surface_render_method = 'BLENDED'
    canopy_mat.use_backface_culling = True
    canopy_mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .26
    ivory = material('Porcelain', 'e2e5df')
    steel = material('Titanium', '837c75', .78, .29)
    ash = material('Heat staining', '514c50', .66, .39)
    liner = material('Ceramic', '393438', .34, .57)
    red = material('Ruby', 'ff180a', glow=4)
    green = material('Jade', '22ffbb', glow=4)

    # A single loft from the nose through the chine into the wing roots.
    # The shoulders widen independently of the crown and taper into the tail.
    rows = []
    for y,z,r,h,shoulder,ridge in [
        (-7.6,-.119,.014,.013,0,0),(-7.38,-.11,.105,.10,0,0),
        (-6.94,-.073,.261,.24,0,0),(-6.43,-.045,.398,.369,0,0),
        (-5.75,-.02,.496,.474,0,0),(-5.14,0,.529,.49,.015,0),
        (-4.65,.015,.555,.49,.055,0),(-4.2,.015,.572,.51,.12,0),
        (-3.65,.02,.585,.52,.205,0),(-2.87,.02,.584,.562,.35,.04),
        (-2.32,.025,.61,.59,.444,.12),(-1.85,.024,.65,.63,.509,.16),
        (-1.38,.021,.67,.67,.616,.16),(-1.15,.02,.68,.69,.66,.15),
        (-.54,0,.71,.76,.675,.123),(.38,-.015,.735,.81,.65,.104),
        (1.33,-.02,.752,.827,.62,.077),(2.32,-.022,.76,.827,.586,.04),
        (3.45,-.03,.754,.804,.573,0),(4.18,-.034,.744,.77,.57,0),
        (4.76,-.04,.728,.735,.554,0),(5.16,-.04,.719,.72,.428,0),
        (5.46,-.04,.705,.705,.074,0),(5.6,-.04,.68,.68,0,0)
    ]:
        ring = []
        for j in range(96):
            s,c = sin(j*tau/96),cos(j*tau/96)
            x = r*c + shoulder*c**7
            ring.append((x,y,z+h*s+ridge*max(0,s)**7))
        rows.append(ring)
    loft(rows,skin,True)
    hull_end = len(verts)

    from jet_art.details import chin, cockpit, travel_tank, undercarriage
    alloy = material('Satin alloy', 'b2b6b9', .66, .32)
    harness = material('Webbing', 'c5b98d', .06)
    suit = material('Flight suit', '555c48', .04)
    visor = material('Visor', '211c29', .53, .125)
    vermilion = material('Lacquer', 'bf4635', .21)
    chin(loft, beam, skin, alloy, black, material('Deep shade', '080b10', .0, .93))
    chin_end = len(verts)
    def mark():
        return len(verts)
    moving = cockpit(mark, shell, loft, beam, box, black, seam, mist, ivory, glass, harness, suit, visor)
    beam((0,-7.99,-.119),(0,-7.58,-.119),.012,steel)
    for s in (-1,1):
        for x,z in [(.084,.485),(.231,.434)]:
            shell([(-5.59,z,.014,.006),(-5.49,z,.037,.045),(-5.30,z,.036,.034),
                   (-5.254,z,.024,.004)],panel,x=s*x,n=12,power=.67)
        shell([(-5.55,.058,.02,.026),(-5.34,.067,.067,.055),(-5.29,.067,.058,.04)],
              panel,x=s*.501,n=16)
        beam((s*.661,-3.22,-.77),(s*.71,-3.22,-.77),.036,green if s>0 else red)

    # Short metallic collar and individual faceted, heat-darkened petals.
    shell([(5.54,-.04,.686,.686),(5.63,-.04,.692,.692),(5.7,-.04,.7,.7),
           (5.92,-.04,.692,.692),(5.97,-.04,.67,.67),(6.09,-.04,.664,.664)],
          lambda i,j:[ash,alloy,steel,black,ash][i])
    # Overlapping tinted scales and a recessed, shaded inner liner.
    for i in range(18):
        def arc(y,r,u):
            t = (i+u)*tau/18
            return r*cos(t),y,r*sin(t)-.04
        rim = [(-.51,-.018),(-.406,.006),(0,.018),(.406,.006),(.51,-.018),
               (.495,-.046),(0,-.041),(-.495,-.046)]
        loft([[arc(y,r+v,u) for u,v in rim] for y,r in
              [(6.016,.677),(6.127,.672),(6.195,.67),(6.782,.587),(6.923,.559),(6.96,.554)]],
             lambda k,j: liner if j>=4 else ash if j in (0,3) or k in (0,3) else
             alloy if k==1 else (steel,steel,ash,steel)[i%4])
        for u in (-.35,.35):
            beam(arc(6.145,.684,u),arc(6.81,.591,u),.009,ash)
        beam(arc(6.15,.585,0),arc(6.908,.51,0),.012,liner)
        beam(arc(6.813,.594,0),arc(6.888,.575,0),.023,steel)
    for y,r,finish in [(6.10,.607,black),(6.116,.476,liner),(6.121,.439,black),
                       (6.136,.273,ash),(6.14,.239,black)]:
        shell([(y,-.04,r,r),(y+.004,-.04,r,r)],finish,n=64)

    def foil(stations,point,finish):
        # A rounded nose and a narrow, bevelled trailing edge; keep the
        # pressure and suction surfaces separate at the sharpest return.
        profile = [(0,0),(.004,.28),(.018,.53),(.06,.77),(.17,.95),(.33,1),
                   (.55,.92),(.74,.736),(.96,.27),(1,.10),(1,-.10),(.96,-.24),
                   (.74,-.61),(.55,-.77),(.33,-.82),(.17,-.76),(.06,-.6),
                   (.018,-.43),(.004,-.22)]
        loft([[point(x,y+(end-y)*u,z+h*v) for u,v in profile]
              for x,y,end,z,h in stations],finish,True)

    for side, label in [(0,"Nose"),(-1,"Port"),(1,"Starboard")]:
        parts = undercarriage(side, mark, loft, beam, black, ivory, alloy, seam, mist)
        moving.extend((label+name, ids, origin) for name,ids,origin in parts)

    for s in (-1,1):
        side = "Port" if s < 0 else "Starboard"
        def span(x,y,z):
            return s*x,y,z
        def upper(i,j):
            return skin if j<10 else mist
        start = len(verts)
        travel_tank(s, shell, loft, beam, mist, seam, panel, alloy, vermilion)
        moving.append((side+"Tank",range(start,len(verts)),(0,0,0)))
        foil([(.688,-1.64,3.54,.009,.404),(1.02,-1.47,3.54,.013,.253),
              (1.17,-1.34,3.54,.021,.205),(1.33,-1.23,3.54,.027,.151),
              (1.54,-1.066,3.54,.031,.127)],span,upper)
        stations = [(1.54,-1.066,.127),(2.42,-.33,.105),(4.68,1.56,.058),(4.86,1.72,.044)]
        pivot = span(1.54,2.835,.03)
        start = len(verts)
        foil([(x,y,2.83,.03,h) for x,y,h in stations],span,upper)
        wing = list(range(start,len(verts)))
        start = len(verts)
        foil([(x,2.835,3.54,.03,h*.55) for x,y,h in stations],span,upper)
        for x in (4.11,4.39,4.68):
            beam(span(x,3.478,.031),span(x,3.718,.031),.009,seam)
        moving.append((side+"Tab",range(start,len(verts)),pivot))
        start = len(verts)
        foil([(.767,3.89,6.58,-.021,.098),(.972,4.04,6.56,-.044,.092),
              (1.01,4.079,7.093,-.055,.091),(1.29,4.32,7.12,-.086,.092),
              (2.79,5.63,6.92,-.31,.048),(2.85,5.74,6.85,-.32,.019)],span,upper)
        for x in (2.12,2.41,2.70):
            y,z = 7.12-.13*(x-1.29),-.086-.144*(x-1.29)
            beam(span(x,y-.05,z),span(x,y+.164,z),.009,seam)
        moving.append((side+"Tail",range(start,len(verts)),span(.767,5.45,-.021)))
        foil([(-.38,3.07,4.47,.66,.061),(-1.11,4.09,4.79,.96,.024)],
             lambda z,y,x:(s*x,y,z),panel)
        # Rounded wingtip caps with inset navigation lenses.
        start = len(verts)
        shell([(.91,.03,.008,.01),(1.05,.03,.061,.061),(1.29,.03,.084,.085),
               (1.382,.03,.084,.085),(1.75,.03,.082,.084),(1.88,.03,.084,.084),
               (3.32,.03,.078,.079),(3.4,.03,.077,.077),(3.69,.03,.068,.07),(3.75,.03,.031,.034)],
              lambda i,j:[ivory,ivory,panel,mist,green if s>0 else red,mist,panel,mist,alloy][i],
              x=s*4.889,n=24)
        foil([(4.62,1.57,3.47,.03,.056),(4.79,1.365,3.57,.03,.064),
              (4.86,1.327,3.59,.03,.067)],span,panel)
        wing.extend(range(start,len(verts)))
        moving.append((side+"Wing",wing,pivot))
        # Fairings alongside the exhaust; inset overlapping upper covers.
        shell([(3.13,.002,.209,.081),(3.55,-.01,.257,.16),(4.82,-.04,.251,.147),
               (5.17,-.05,.249,.129),(5.41,-.059,.227,.098),(5.91,-.085,.14,.037)],
              lambda i,j: skin if j<24 else panel,x=s*1.022,power=.68)
        for t in (0,.16):
            beam(span(.90+t,5.1,.079),span(.933+t,5.82,-.026),.019,seam)

    # Tall swept fin with a rounded fillet and narrow crown.
    shell([(1.48,.73,.084,.093),(2.23,.756,.174,.259),(2.79,.75,.215,.372),
           (3.69,.739,.224,.421),(4.86,.705,.206,.409),(5.44,.703,.156,.309),
           (5.79,.722,.136,.185),(5.94,.732,.092,.115)],skin,power=.68)
    fin_start = len(verts)
    foil([(.9,2.38,5.16,0,.14),(1.15,2.76,5.16,0,.128),(1.45,3.04,5.23,0,.105),
          (2.36,3.89,5.48,0,.082),(3.29,4.805,5.79,0,.047)],
         lambda z,y,x:(x,y,z),skin)
    fin_end = len(verts)
    shell([(4.7,3.295,.025,.019),(4.82,3.304,.063,.059),
           (5.79,3.304,.066,.059),(5.87,3.304,.029,.031)],panel,n=24)
    beam((0,5.81,3.304),(0,5.9,3.304),.047,red)
    for z in (2.62,2.956,3.178):
        y = 5.48+.33*(z-2.36)
        beam((0,y-.045,z),(0,y+.151,z),.009,seam)
    def paint_uv(i, normal, forward):
        x,y,z = verts[i]
        if i < chin_end and (i >= hull_end or (normal.z < 0 and forward < 5.75)):
            aft, span = belly(y,x)
            return projection(span,aft,.85)
        u,v = projection(x,y,z,fin_start<=i<fin_end)
        if fin_start<=i<fin_end:
            # Keep the registration readable on both sides.
            u = u*.5 + (1024 if normal.x>0 else 0)
        return u,v
    from jet_art.assembly import export_jet
    export_jet(verts, faces, paint, palette, paint_uv, moving)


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
if sys.argv[-2:] != ["--", "jet"]:
    gate()

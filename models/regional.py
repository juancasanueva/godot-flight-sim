"""Bay Air's short-haul twin. Build in a fresh background Blender from the project root."""
import sys
from math import cos, pi, sin, sqrt, tau

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (X, Y, Z, box, charcoal, ellipse, finish, glass, label, loft,
                     paint, part, rod, rubber, sides, steel, verts)

white = paint("Pearl", "f7f9f8", .25, .17)
wing = paint("Dove grey", "d2dbe1", .28, .23)
flap = paint("Flight surfaces", "b6c4ce", .34, .3)
groove = paint("Panel joint", "516372")
blue = paint("Bay midnight", "123568", .24, .24)
marine = paint("Deep water", "075495")
aqua = paint("Surf", "01c3c6")
coral = paint("Vermilion", "ff512d")
sun = paint("Sunrise", "ffab20")
windshield = paint("Flight deck", "113045", .13, .52)
sky = paint("Sky reflection", "46788f", .11, .58)
port = paint("Port", "ff2900", glow=3)
starboard = paint("Starboard", "00ff30", glow=3)
light = paint("Strobe", "fff7dc", glow=2)


def skin(rings, paints, smooth=True):
    """Loft with one paint per interval, keeping normals continuous across stripes."""
    start = len(finish)
    loft(paints[0], rings, smooth)
    n = len(rings[0])
    for i, m in enumerate(paints):
        finish[start+i*n:start+(i+1)*n] = [(m, smooth)]*n


# Depth, beam radius, vertical radius, waterline, angle of the blue belly seam.
body = [
    (-12.6,.06,.06,-.39,-.64), (-12.56,.23,.21,-.39,-.64),
    (-12.44,.42,.36,-.38,-.64), (-12.21,.61,.49,-.36,-.63),
    (-11.91,.78,.61,-.35,-.61), (-11.88,.79,.62,-.35,-.61),
    (-11.42,.96,.74,-.34,-.6), (-11.18,1.04,.81,-.31,-.59),
    (-10.88,1.13,.97,-.21,-.58), (-10.54,1.21,1.14,-.12,-.57),
    (-10.2,1.27,1.31,-.06,-.56), (-9.8,1.33,1.42,-.02,-.55),
    (-9.25,1.37,1.49,0,-.55), (-8.8,1.38,1.5,0,-.56),
    (-6,1.38,1.5,0,-.68), (-3,1.38,1.5,0,-.81),
    (0,1.38,1.5,0,-.88), (2,1.38,1.5,0,-.8),
    (3.8,1.38,1.5,0,-.62), (5.4,1.37,1.49,0,-.32),
    (6.6,1.32,1.4,.04,.12), (7.7,1.19,1.25,.12,.59),
    (8.7,.98,1.03,.22,.98), (9.7,.76,.79,.35,1.22),
    (10.6,.54,.56,.49,1.31), (11.4,.32,.34,.63,1.33),
    (11.91,.17,.18,.7,1.34)
]


def fuselage():
    # Build the ribbons into the skin itself, so no decals flicker in the distance.
    rings = []
    for d, w, r, h, a in body:
        edges = [-pi/2, a, a+.077, a+.103, a+.196, pi/2]
        angles = [u+(v-u)*i/n for u,v,n in zip(edges, edges[1:], (17,2,1,2,16))
                  for i in range(n)] + [pi/2]
        right = [(w*cos(t), d, h+r*sin(t)) for t in angles]
        rings.append(right + [(-x,y,z) for x,y,z in right[-2:0:-1]])
    stripe = [blue]*17 + [coral]*2 + [white] + [aqua]*2 + [white]*16
    start = len(finish)
    loft(white, rings)
    for i in range(len(rings)-1):
        for j, m in enumerate(stripe + stripe[::-1]):
            finish[start+i*len(rings[0])+j] = (steel if i == 4 else m, True)
    rod(steel,(0,11.86,.7),(0,12.08,.7),.18,.15)
    rod(rubber,(0,12.07,.7),(0,12.09,.7),.119)
    # Belly canoe and the closed main gear doors.
    loft(blue, [ellipse((0,d,h),X*w,Z*r,24) for d,w,r,h in [
        (-3.5,.4,.19,-1.23),(-2.2,1.27,.53,-1.01),(-1.3,1.49,.62,-1),
        (2,1.5,.64,-.98),(3,1.26,.55,-.96),(4.9,.45,.2,-1.26)]])
    for s in sides:
        for m, off, inset in [(marine,.013,0),(blue,.019,.023)]:
            rings = []
            for i in range(7):
                x = .04+inset+(.82-2*inset)*i/6
                z = -.982-.637*sqrt(1-(x/1.49)**2)-off
                rings.append([(s*x,d,z+h) for d,h in [
                    (-.05+inset,0),(1.92-inset,0),(1.92-inset,.05),(-.05+inset,.05)]])
            loft(m,rings)
    box(wing,(0,-4,1.51),(.065,.48,.08),.03)
    box(white,(0,-3.93,1.65),(.045,.23,.23),.02,.37)
    rod(steel,(0,-.52,1.47),(0,-.52,1.55),.14)
    rod(coral,(0,-.52,1.55),(0,-.52,1.64),.106,.084)


def canopy(s):
    # Wrap the forward pair of windscreens into two side panes on each side.
    # Each mullion has a low and high intersection (depth, angle from the crown).
    def point(low, high, t, offset):
        d, a = Vector(low).lerp(Vector(high), t)
        for (u,w,r,h,_), (v,b,c,z,_) in zip(body,body[1:]):
            if u <= d <= v:
                f = (d-u)/(v-u)
                return (s*(w+(b-w)*f+offset)*sin(a), d,
                        h+(z-h)*f+(r+(c-r)*f+offset)*cos(a))

    posts = [((-11.21,.015),(-10.52,.013)), ((-10.6,1.12),(-10.05,.81)),
             ((-9.86,1.358),(-9.57,.984)), ((-9.25,1.365),(-9.18,1.05))]
    for (a,b), (c,d) in zip(posts, posts[1:]):
        for i in range(6):
            def section(f):
                low, high = Vector(a).lerp(Vector(c),f), Vector(b).lerp(Vector(d),f)
                return [point(low,high,t,r) for t,r in [
                    (0,.002),(0,.037),(.07,.04),(.43,.043),(.8,.041),
                    (.92,.04),(1,.037),(1,.002)]]
            start = len(finish)
            loft(rubber,[section((i+.14)/6 if i == 0 else i/6),
                         section((i+.86)/6 if i == 5 else (i+1)/6)],False)
            for k, m in enumerate([rubber,rubber,windshield,windshield,sky,rubber]):
                finish[start+k] = (m,False)
    rod(steel,(s*.88,-11.51,-.47),(s*.96,-11.96,-.52),.034,.018,n=8)


def panel(s, d, z, points, offset):
    return [(s*(1.38*sqrt(1-((z+h)/1.5)**2)+offset),d+y,z+h) for y,h in points]


def window(s, d, z=.34):
    outline = [(cos(tau*i/16),sin(tau*i/16)) for i in range(16)]
    rings = [panel(s,d,z,[(y*w,h*r) for y,h in outline],off) for w,r,off in [
        (.186,.254,-.015),(.186,.254,.014),(.166,.23,.02),(.144,.206,.023)]]
    skin(rings,[steel,groove,rubber])
    finish[-1] = (glass,False)


def door(s, d, z, w, h):
    # Four corner radii with intermediate points along the curved sides.
    def outline(r):
        points = []
        for j,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for i in range(5):
                a = pi/2*(j+i/4)
                points.append(((w-.13)*u+r*cos(a),(h-.13)*v+r*sin(a)))
            if j in (1,3):
                points.extend([((w-.13+r)*u,v*(h-.13)*(1-i/6)) for i in range(1,12)])
        return panel(s,d,z,points,.015)
    outer, inner = outline(.13), outline(.104)
    for i in range(len(outer)):
        edge = [outer[i-1],outer[i],inner[i],inner[i-1]]
        loft(groove,[edge,[Vector(p)-s*X*.033 for p in edge]],False)
    handle = z-h*.41
    x = 1.38*sqrt(1-(handle/1.5)**2)
    box(steel,((x+.01)*s,d,handle),(.04,.27,.078),.016)
    box(charcoal,((x+.034)*s,d,handle),(.017,.19,.034))


def cabin(s):
    for i in range(16):
        window(s,-7.16+i*.735)
    door(s,-8.15,.077,.489,.945)
    door(s,-.545,.28,.331,.592)
    window(s,-8.15,.52)
    # Fit the titles to the curvature rather than floating a flat sign above it.
    for title,d,h,size,m in [("BAY AIR",-5.57,.955,.68,blue),
                             ("N412BA",2.57,.826,.224,groove)]:
        start = len(verts)
        label(title,(0,d,h),size,m,-s*Y)
        for i in range(start,len(verts)):
            _,y,z = verts[i]
            verts[i] = panel(s,y-s*(z-h)*.16,z,[(0,0)],.041)[0]


def airfoil(s, sections, trim=None):
    # A rounded leading edge and asymmetric section taper out to the tips.
    foil = [(0,0),(.012,.39),(.038,.68),(.11,.88),(.119,.9),(.29,1),
            (.48,.89),(.7,.57),(.71,.55),(.8,.42),(.987,.076),(1,.05)]
    loop = foil + [(u,-v*.68) for u,v in foil[:0:-1]]
    bands = [steel,steel,wing,groove,wing,wing,wing,groove,flap,flap,steel]
    edge = bands + [groove] + bands[::-1]
    rings = [[(s*x,d+c*u,z+r*v) for u,v in loop] for x,d,c,z,r in sections]
    start = len(finish)
    loft(wing,rings)
    for i in range(len(rings)-1):
        for j,m in enumerate(edge):
            if trim and i in trim:
                m = trim[i]
            elif sections[i+1][0]-sections[i][0] < .05 and .7 <= loop[j][0] < .98:
                m = groove
            finish[start+i*len(loop)+j] = (m,True)


def wing_set(s):
    sections = [(1,-2.16,5.34,-.94,.39),(2.3,-1.54,4.81,-.831,.33),
                (4.39,-.55,3.98,-.66,.25),(4.43,-.53,3.96,-.657,.25),
                (7.55,.95,2.95,-.391,.181),(7.59,.97,2.93,-.388,.18),
                (10.08,2.15,2.21,-.179,.122),(10.12,2.17,2.19,-.176,.121),
                (10.91,2.54,1.95,-.106,.1),(11.04,2.6,1.91,-.094,.097),
                (11.4,2.77,1.79,-.063,.09),(11.58,2.9,1.64,.01,.084)]
    airfoil(s,sections,{8:aqua,9:blue,10:blue})
    airfoil(s,[(0,8.85,2.97,4.61,.19),(1.72,9.78,2.15,4.79,.138),
               (3.97,11.02,1.01,5.02,.068),(4.13,11.16,.83,5.04,.043)])
    # Flap track fairings behind the trailing edge.
    for x,d,z in [(2.69,3.14,-1.01),(5.7,3.35,-.707),(8.64,3.86,-.428)]:
        loft(wing,[ellipse((s*x,d+y,z),X*r,Z*r,12) for y,r in [
            (-1.64,.04),(-1.3,.135),(-.77,.151),(.27,.076),(.52,.018)]])
    box(groove,(s*1.98,-1.66,-.827),(.54,.26,.252),.097,-.445)
    for x in (1.87,2.091):
        p = Vector((s*x,-2.766+x*.476,-.827))
        rod(light,p,p-Y*.11,.091)
    # Canted, swept winglets carry both navigation and white recognition lamps.
    rings = [ellipse((s*x,d,z),X*w,Y*c,16) for x,d,z,w,c in [
        (11.49,3.74,-.034,.112,.837),(11.62,3.77,.086,.091,.764),
        (11.72,3.88,.41,.069,.621),(11.8,4.153,.94,.055,.447),
        (11.82,4.248,1.08,.046,.388),(11.86,4.433,1.36,.033,.272)]]
    skin(rings,[blue,blue,blue,aqua,coral])
    rod(port if s < 0 else starboard,(s*11.57,2.795,.037),
        (s*11.57,3.18,.037),.089,.125)
    rod(light,(s*11.57,4.42,.021),(s*11.57,4.64,.021),.084,.062)


def fin():
    # Keep a flat field for the painted sunrise. The rudder moves aft with height.
    profile = [(0,0),(.024,.53),(.09,.87),(.19,1),(.72,1),(.74,.97),(.97,.28),(1,.18)]
    outline = profile + [(u,-v) for u,v in profile[:0:-1]]
    rings = [[(x*w,d+c*u,z) for u,x in outline] for z,d,c,w in [
        (.61,4.81,6.6,.24),(1.42,5.88,5.61,.218),(1.71,6.64,4.88,.205),
        (4.49,9.14,2.63,.127),(4.81,9.49,2.29,.118)]]
    start = len(finish)
    loft(blue,rings)
    for i in range(len(rings)-1):
        bands = [steel,blue,blue,blue,rubber,marine,marine]
        for j,m in enumerate(bands+[steel]+bands[::-1]):
            finish[start+i*len(outline)+j] = (m,True)
    for s in sides:
        # Gold upper disk, orange lower disk, and a white gull in silhouette.
        def emblem(m, points, offset):
            def face(dx):
                return [(s*(.205-(z-1.71)*.028+dx),d,z) for d,z in points]
            loft(m,[face(-.022),face(offset)],False)
        for k,m in [(1,sun),(-1,coral)]:
            emblem(m,[(9.53+.822*cos(i*pi/20),3.12+k*.822*sin(i*pi/20))
                      for i in range(21)],.018)
        emblem(white,[(8.42,3.24),(8.77,3.32),(9.13,3.29),(9.48,3.12),
                      (9.81,3.48),(10.1,3.61),(10.61,3.68),(10.16,3.46),
                      (9.91,3.24),(9.55,2.75),(9.12,3.08),(8.77,3.19)],.033)
    rod(light,(0,11.72,4.665),(0,11.95,4.665),.096,.076)


def nacelle(s):
    x, z = 2.37*s,.44
    airfoil(s,[(.99,5.24,2.64,.18,.19),(2.2,5.94,1.91,.37,.164)])

    def barrel(sections, paints):
        skin([ellipse((x,d,z),X*r,Z*r,32) for d,r in sections],paints)
    # Double back through the intake to the fan face. The aft cap sits inside the nozzle.
    barrel([(8.17,.54),(7.72,.651),(7.54,.668),(7.515,.67),(6.47,.727),
            (6.42,.73),(5.72,.76),(5.59,.765),(5.48,.766),(4.93,.75),
            (4.79,.74),(4.63,.704),(4.58,.669),(4.58,.626),(4.65,.593),
            (4.93,.592),(5.095,.621)],
           [steel,groove,steel,white,groove,blue,aqua,coral,white,white,
            steel,steel,steel,steel,charcoal,rubber])
    finish[-1] = (rubber,False)
    for i in range(21):
        a = i*tau/21

        def blade(d):
            return [(x+cos(t+a)*r,d+pitch,z+sin(t+a)*r) for r,t,pitch in
                    [(.146,0,.03),(.392,-.085,.024),(.6,-.031,0),
                     (.6,.194,.074),(.392,.15,.082),(.146,.239,.072)]]
        loft(groove,[blade(4.966),blade(4.991)],False)
    barrel([(5.06,.186),(4.93,.169),(4.804,.096),(4.757,.035)],
           [charcoal,charcoal,steel])
    barrel([(8.13,.53),(8.36,.473),(8.38,.421),(8.206,.412)],
           [charcoal,steel,rubber])
    finish[-1] = (rubber,False)
    rod(groove,(x,8.16,z),(x,8.54,z),.267,.067,n=24)


fuselage()
fin()
for side in sides:
    canopy(side)
    cabin(side)
    wing_set(side)
    nacelle(side)

jet = part("Regional")
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 31
        area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath="models/source/Regional.blend", compress=True, copy=True)

# The harbor shader reads position lights and cabin illumination from vertex alpha.
mesh = jet.data
tags = {port:0, starboard:0, light:0, glass:.5}
colors = mesh.color_attributes.new(name="Finish",type="FLOAT_COLOR",domain="CORNER")
for face in mesh.polygons:
    material = mesh.materials[face.material_index]
    rgba = (*material.diffuse_color[:3], tags.get(material,1))
    for i in face.loop_indices:
        colors.data[i].color = rgba
mesh.materials.clear()
print(jet.name, sum(len(p.vertices)-2 for p in mesh.polygons), "triangles")
bpy.ops.export_scene.gltf(filepath="models/regional.glb", export_format="GLB",
                          export_materials='NONE', export_vertex_color='ACTIVE')

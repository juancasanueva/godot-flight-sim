"""BayLink high-speed catamaran. Run in background Blender from the project root."""
import sys
from math import ceil, cos, sin, tau

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (X, Y, Z, box, charcoal, ellipse, finish, form, glass, label, loft,
                     orange, paint, part, rod, rubber, sides, steel, white)

navy = paint("Midnight blue", "103061")
blue = paint("Channel blue", "0364af")
aqua = paint("Lagoon", "0ebccb")
coral = paint("Poppy", "ea3925")
deck = paint("Nonskid", "637687")
black = paint("Glazing seal", "0a1e2b")
shade = paint("Polarized glass", "164058")
seat = paint("Seat vinyl", "0d6094")
port = paint("Port", "ff2800", glow=3)
starboard = paint("Starboard", "00ff33", glow=3)
light = paint("Running light", "ffedbf", glow=2)


def rail(a, b):
    a, b = Vector(a), Vector(b)
    spans = ceil((b-a).length / 1.65)
    for h in (.34, .68, 1.02):
        rod(white, a+Z*h, b+Z*h, .035 if h < 1 else .054, n=5)
    for i in range(spans+1):
        p = a.lerp(b, i/spans)
        rod(white, p, p+Z*1.04, .044, n=5)


def hull(s):
    # Fine wave-piercing entry, flared shoulders and a shallow transom.
    stations = [(-26,.055),(-24,.54),(-21,1.14),(-17,1.65),(-12,1.98),
                (-6,2.1),(14,2.1),(21,2.06),(24.8,1.99)]
    rings = []
    for h, width in [(-2.3,.32),(-1.6,.72),(-.42,.89),(.36,.95),
                     (1.42,.99),(1.60,1),(2.72,1),(2.92,1)]:
        edge = []
        for d, w in stations:
            bow = max(0, (-d-13)/13)**2
            x = w*width
            z = h + bow * (1.12 + h*.10)
            y = d + bow * (2.92-h)*.27
            edge.append((x, y, z))
        outline = edge + [(-x,d,z) for x,d,z in reversed(edge)]
        rings.append([(s*5.25+x,d,z) for x,d,z in outline])
    start = len(finish)
    loft(navy, rings)
    count = len(outline)
    for i, m in enumerate((coral, coral, rubber, navy, aqua, navy, rubber)):
        finish[start+i*count:start+(i+1)*count] = [(m,True)]*count
    finish[-1] = (deck, False)
    for a,b in zip(rings[-1],rings[-1][1:]):
        if min(a[1],b[1]) < -16:
            rail(a,b)
    for d in (-19.5, 21.8):
        x = s*5.3
        h = 3.34 if d < 0 else 3.16
        box(navy,(x,d,h),(1.3,.66,.15))
        for j in sides:
            rod(steel,(x+j*.39,d,h),(x+j*.39,d,h+.46),.13,n=8)
            rod(white,(x+j*.39,d,h+.46),(x+j*.39,d,h+.53),.19,n=8)
    for offset in (-.81,.81):
        x = s*5.25+offset
        rod(charcoal,(x,24.7,.26),(x,25.86,.26),.64,.52)
        rod(rubber,(x,25.86,.26),(x,25.98,.26),.43)
    for d in (-12, -9, 6, 9, 18, 21):
        box(rubber,(s*7.37,d,2.44),(.26,.41,1.49),.11)
    label("TIDELINE",(s*7.365,-5,2.13),.79,white,-s*Y)


def outline(w, bow, aft, h):
    # The six facets of the forward screen wrap into straight saloon sides.
    right = [(0,bow,h),(.54*w,bow+.32,h),(.86*w,bow+1.36,h),
             (w,bow+3.18,h),(w,aft-.64,h),(w-.64,aft,h)]
    return right + [(-x,d,z) for x,d,z in right[:0:-1]]


def floor(w, bow, aft, h, color):
    loft(color,[outline(w,bow,aft,h-.29),outline(w,bow,aft,h-.035),
                outline(w-.04,bow+.04,aft-.04,h)],False)
    finish[-1] = (deck,False)


def cabin(w, bow, aft, h, rake, bridge=False):
    def rim(z):
        return outline(w,bow+rake*z/3,aft,h+z)
    loft(white, [rim(0), rim(1.02)],False)
    loft(black, [rim(1.02),rim(2.62)],False)
    loft(white, [rim(2.62),rim(2.92)],False)
    bottom, top = rim(1.12), rim(2.51)
    for i in range(len(bottom)):
        a,b = Vector(bottom[i-1]),Vector(bottom[i])
        c,d = Vector(top[i-1]),Vector(top[i])
        # Each pane follows the local rake. Leave the dark gasket visible.
        normal = (b-a).cross(c-a).normalized()
        count = round((b-a).length/(1.58 if bridge else 2.03)) or 1
        for j in range(count):
            u,v = (j+.045)/count, (j+.955)/count
            pane = (a.lerp(b,u),a.lerp(b,v),c.lerp(d,v),c.lerp(d,u))
            tint = shade if bridge or (j+i)%7 in (1,5) else glass
            loft(tint, [[p+normal*k for p in pane] for k in (0,.035)],False)
            # Backlit seat backs break up the windows on the night crossing.
            if tint == glass and abs(normal.x) > .99:
                for t in (.26,.73):
                    p = pane[0].lerp(pane[1],t)+normal*.047
                    box(shade, p+Z*.13, (.024,.42,.29),angle=.12)
                    box(shade, p+Z*.31-Y*.04, (.023,.32,.11))
            if bridge and min(a.y,b.y) < bow+2:
                p = pane[0]+normal*.065
                rod(rubber,p,p+X*.32+Z*.65,.024,n=5)
                rod(rubber,p+X*.32+Z*.24,p+X*.32+Z*1.13,.027,n=5)
    for s in sides:
        x = s*(w+.07)
        door = aft-1.6
        box(steel,(x,door,h+1.19),(.12,1.28,2.38))
        box(white,(x+s*.08,door,h+1.18),(.08,1.14,2.29))
        box(shade,(x+s*.14,door,h+1.61),(.06,.77,1.05),.025)
        box(navy,(x+s*.2,door+.34,h+.93),(.075,.26,.061))
        for z in (.14,2.79):
            box(blue,(x,door,h+z),(.12,1.25,.076))
    for x in (-.68,.68):
        box(white,(x,aft+.08,h+1.21),(1.34,.14,2.42))
        box(shade,(x,aft+.17,h+1.6),(1,.06,1.28))
        box(steel,(x*.23,aft+.21,h+1),(.06,.08,.54))


def lifering(x, d, z):
    p = Vector((x,d,z))
    for i in range(16):
        a,b = tau*i/16, tau*(i+1)/16
        rod(orange if i%4 else white, p+(Y*cos(a)+Z*sin(a))*.39,
            p+(Y*cos(b)+Z*sin(b))*.39,.105,n=7)


def aft_decks(s):
    # Exterior stairs lead from the boarding gate to the observation deck.
    for j in range(12):
        box(steel,(s*5.25,22.94-j*.32,3.31+j*.25),(1.46,.36,.13))
    for x in (4.52,5.98):
        rail((s*x,23.1,3.2),(s*x,19.26,6.2))
        rod(white,(s*x,23.1,3.08),(s*x,19.26,6.08),.11,n=6)
    rail((s*4.48,19.4,6.2),(0,19.4,6.2))
    rail((s*7.17,24.2,3.2),(0,24.2,3.2))
    for z, x, a, b in [(3.2,7.19,-16.2,23.9),(6.2,6.87,-13,18.86),(9.2,6.25,-10,11.4)]:
        rail((s*x,a,z),(s*x,b,z))
    for d,z,x in [(15,6.76,6.93),(19.9,3.77,7.27),(-14,3.77,7.27)]:
        lifering(s*x,d,z)
    for d in (11,13,15,17):
        for x in (1.42,3.56,5.68):
            box(navy,(s*x,d,6.41),(1.57,.32,.42))
            box(seat,(s*x,d,6.68),(1.86,.63,.17),.07)
            box(blue,(s*x,d+.29,7.06),(1.86,.16,.75),.06,-.14)
    for x in (2.3,4.2):
        box(deck,(s*x,21.64,3.66),(1.32,2.48,.91),.1)
        for k in range(4):
            box(charcoal,(s*x,20.94+.46*k,4.13),(1.12,.19,.05))


def funnel(s):
    x = s*5.16
    def rim(h):
        d = 8.29+(h-9.2)*.39
        return [(x+u,d+v,h) for u,v in [(-.86,-1.34),(0,-1.72),(.86,-1.34),
                                        (.86,1.19),(.61,1.46),(-.61,1.46),(-.86,1.19)]]
    for a,b,m in [(9.2,9.66,navy),(9.66,12.33,coral),(12.33,12.54,white),(12.54,13.07,charcoal)]:
        loft(m,[rim(a),rim(b)],False)
    for d in (9.17,10.48):
        rod(steel,(x,d,13.07),(x,d,13.32),.47)
        rod(rubber,(x,d,13.32),(x,d,13.35),.39)
    for j in range(6):
        box(black,(x+s*.89,8.48+j*.073,9.98+j*.186),(.08,1.84,.086))
    label("B",(x+s*.89,9.55,11.68),1.44,white,-s*Y)


def roof(s):
    # Paired life raft capsules, air handling units and satellite domes.
    for d in (-2.4,.04,2.48,4.92):
        x = s*5.37
        loft(white,[ellipse((x,d+k,9.8),X*r,Z*r,12)
                    for k,r in [(-1,.29),(-.82,.47),(.82,.47),(1,.29)]])
        for k in (-.56,.56):
            rod(steel,(x,d+k,9.8),(x,d+k+.1,9.8),.486)
            box(charcoal,(x,d+k,9.36),(1.06,.12,.32))
    for d in (-.88,2.06,5):
        x = s*2.15
        box(white,(x,d,9.63),(2.28,2.66,.86),.13)
        rod(charcoal,(x,d,10.04),(x,d,10.12),.85,n=20)
        for i in range(-4,5):
            box(steel,(x+i*.167,d,10.134),(.06,1.62,.038))
    x = s*3
    rod(white,(x,-4.8,12.24),(x,-4.8,12.78),.41)
    form(white,[(x,-4.8,h,r,r) for h,r in [(12.7,.55),(13.36,.62),(13.67,.51),(13.85,.26),(13.91,.04)]])
    box(navy,(s*5.52,-8,12.35),(.46,1.5,.34))
    box(port if s < 0 else starboard,(s*5.66,-8.32,12.64),(.32,.68,.28),.07)
    for d in (-11,-5.7):
        rod(steel,(s*4.76,d,12.2),(s*4.99,d+.24,14.4),.05,.022,n=6)


def mast():
    rod(white,(0,-7,12.2),(0,-5.66,17.92),.28,.078)
    for s in sides:
        rod(white,(s*1.46,-5.63,12.2),(0,-6.27,15.46),.11)
        rod(steel,(s*1.46,-9.5,12.2),(0,-5.66,17.92),.024,n=5)
    for h,w,d in [(14.3,4.2,-6.55),(16.47,2.3,-6.04)]:
        box(white,(0,d,h),(w,.44,.17))
        box(steel,(0,d-.61,h),(.81,1.36,.18))
        rod(white,(0,d-1,h),(0,d-1,h+.39),.28)
        box(white,(0,d-1,h+.47),(w*.81,.32,.23),.065)
        for s in sides:
            rod(white,(s*w*.45,d,h),(s*w*.45,d,h+.84),.043,n=6)
    rod(light,(0,-5.66,17.92),(0,-5.66,18.26),.16)


for side in sides:
    hull(side)
    aft_decks(side)
    funnel(side)
    roof(side)
    # Continuous sill stripe and swept twin ribbons across the white belt.
    x = side*6.66
    box(navy,(x,1.24,3.42),(.1,33.2,.36))
    for j,m in enumerate((blue,aqua)):
        path = [(-15.38,3.96),(-11,3.76),(-6,3.69),(-3,3.73),(0,3.88),(3,3.96)]
        for (d,a),(e,b) in zip(path,path[1:]):
            loft(m,[[(x+side*u,y,h+j*.14+offset) for y,h,offset in
                     ((d,a,0),(e,b,0),(e,b,.11),(d,a,.11))] for u in (0,.04)],False)
    box(white,(side*7.26,5.52,3.76),(.085,8.2,.98))
    label("B A Y L I N K",(side*7.32,5.52,3.76),1.12,navy,-side*Y)
    for z, m in [(6.43,blue),(6.64,aqua)]:
        box(m,(side*6.045,-2.14,z),(.054,18.86,.13))
    for d in (-8.7,4.7):
        box(navy,(side*6.08,d,6.96),(.07,1.52,.38))
        label("EXIT",(side*6.13,d,6.96),.33,white,-side*Y)
    for d in range(-11,17,4):
        box(navy,(side*6.83,d,5.89),(.36,.67,.11))
        box(light,(side*6.83,d,5.79),(.34,.48,.1))
    for d in (-13,12,17):
        rod(white,(side*6.7,d,3.2),(side*6.7,d+.6,6),.112,n=7)

floor(7.43,-20.4,24.56,3.2,navy)
floor(7.08,-17.95,19.55,6.2,blue)
floor(6.43,-14.58,12.12,9.2,navy)
floor(5.58,-13.89,-3.14,12.2,navy)
cabin(6.58,-18.68,18.12,3.2,1.71)
cabin(6.02,-15.64,9.12,6.2,1.66)
cabin(5.07,-12.57,-3.72,9.2,-.89,True)
mast()
for side in sides:
    # Searchlights and a pair of roof horns.
    x = side*2.7
    rod(steel,(x,-11.6,12.2),(x,-11.6,12.58),.09)
    rod(white,(x,-11.31,12.68),(x,-11.97,12.68),.21,.32)
    rod(black,(x,-11.97,12.68),(x,-12.01,12.68),.26)
    rod(steel,(x,-12.01,12.68),(x,-12.04,12.68),.21)
    rod(steel,(side*.46,-9.6,12.2),(side*.46,-9.6,12.45),.07)
    rod(white,(side*.46,-9.23,12.46),(side*.46,-10.65,12.46),.08,.22)
    rod(charcoal,(side*.46,-10.65,12.46),(side*.46,-10.67,12.46),.19)
rail((-5.7,12.02,9.2),(5.7,12.02,9.2))
box(navy,(0,19.58,6.61),(6.18,.1,.79))
label("B A Y L I N K",(0,19.65,6.61),.83,white)
box(light,(0,12.1,10.24),(.48,.21,.23))
ferry = part("Tideline")
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 46
        area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath="models/source/Ferry.blend", compress=True, copy=True)

# Bake the existing harbor paint shader's light and window tags into one surface.
mesh = ferry.data
tags = {port:0, starboard:0, light:0, glass:.5}
colors = mesh.color_attributes.new(name="Finish",type="FLOAT_COLOR",domain="CORNER")
for face in mesh.polygons:
    material = mesh.materials[face.material_index]
    rgba = (*material.diffuse_color[:3], tags.get(material,1))
    for i in face.loop_indices:
        colors.data[i].color = rgba
mesh.materials.clear()
print(ferry.name, sum(len(p.vertices)-2 for p in mesh.polygons), "triangles")
bpy.ops.export_scene.gltf(filepath="models/ferry.glb", export_format="GLB",
                          export_materials='NONE', export_vertex_color='ACTIVE')

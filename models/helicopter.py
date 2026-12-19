"""Bay Rescue 27. Run in background Blender from the project root."""
import sys
from math import cos, radians, sin, tau

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (X, Y, Z, box, charcoal, ellipse, finish, form, gold, label, loft,
                     paint, part, pipe, rod, rubber, sides, steel)

shell = paint("Rescue white", "f7f5eb", .27, .12)
red = paint("Vermilion", "fa3e16", .28, .15)
dark = paint("Deep orange", "bf250c", .3)
navy = paint("Atlantic", "102f4b", .36)
seal = paint("Window channel", "0e1c2a", .51)
glass = paint("Horizon", "27506a", .16, .42)
shade = paint("Sun strip", "163044", .16, .4)
alloy = paint("Titanium", "63707c", .3, .71)
port = paint("Port", "ff2900", glow=3)
starboard = paint("Starboard", "00ff30", glow=3)
light = paint("Searchlight", "fffaf3", glow=2)


def bands(rings, paints, smooth=True):
    """Wrap contiguous paint bands around one shell without coincident end caps."""
    index = len(finish)
    loft(paints[0], rings, smooth)
    n = len(rings[0])
    for m in paints:
        finish[index:index+n] = [(m, smooth)]*n
        index += n
    finish[-1] = (paints[-1], False)


# Waterlines: height, beam radius, nose, windscreen post, stern, paint to next line.
# The shallow ogee under the chin turns into a much steeper wraparound windshield.
lines = [
    (-1.25, .65, -2.29, -1.78, 1.16, navy),
    (-1.19, .93, -2.76, -1.98, 1.42, navy),
    (-1.04, 1.11, -3.25, -2.11, 1.65, navy),
    (-.87, 1.21, -3.58, -2.15, 1.88, gold),
    (-.81, 1.23, -3.65, -2.15, 1.94, red),
    (-.72, 1.26, -3.72, -2.14, 2.04, red),
    (-.61, 1.28, -3.76, -2.13, 2.17, red),
    (-.38, 1.31, -3.75, -2.12, 2.39, red),
    (-.33, 1.31, -3.74, -2.12, 2.44, red),
    (-.22, 1.32, -3.69, -2.1, 2.56, shell),
    (-.17, 1.32, -3.66, -2.09, 2.61, shell),
    (-.10, 1.32, -3.61, -2.08, 2.68, shell),
    (.04, 1.32, -3.51, -2.04, 2.77, shell),
    (.11, 1.32, -3.45, -2.02, 2.81, shell),
    (.18, 1.32, -3.39, -2.00, 2.83, shell),
    (.49, 1.30, -3.09, -1.91, 2.85, shell),
    (.73, 1.25, -2.77, -1.83, 2.74, shell),
    (.82, 1.22, -2.62, -1.8, 2.67, shell),
    (.87, 1.2, -2.52, -1.78, 2.61, shell),
    (.93, 1.16, -2.38, -1.76, 2.53, shell),
    (1.03, 1.06, -2.17, -1.7, 2.31, red),
    (1.14, .87, -1.91, -1.64, 2.07, red),
    (1.2, .54, -1.66, -1.53, 1.68, red),
]


def nose(line, angle, offset=0):
    h, w, front, post, _, _ = line
    return ((w+offset)*sin(radians(angle)), post-(post-front+offset)*cos(radians(angle)), h)


def cabin():
    # Build glazing into the skin itself. The extra samples at each edge let the
    # rubber channels and radiused corners follow the compound windscreen curve.
    rings = []
    for line in lines:
        h, w, _, post, stern, _ = line
        edge = [nose(line, a) for a in (0, 2, 4, 9, 18, 27, 36, 45, 54, 63, 69, 72, 75, 82)]
        edge += [(w, d, h) for d in (post, post+.044, post+.11, -.96, -.9, -.86,
                                      -.66, -.61, -.54, -.005, .065, .11,
                                      .21, .26, .33, .85, .92, .97, 1.05)]
        sweep = max(0, h+.22)*20
        edge += [(w*cos(radians(a)), 1.05+(stern-1.05)*sin(radians(a)), h)
                 for a in (5+sweep, 9+sweep, 11+sweep, 24+sweep, 26+sweep, 29+sweep,
                           40+.75*sweep, 55+.5*sweep, 68+.25*sweep, 80, 90)]
        rings.append(edge + [(-x, d, h) for x, d, h in edge[-2:0:-1]])
    start = len(finish)
    bands(rings, [line[-1] for line in lines[:-1]])
    n = len(rings[0])
    # Swept rescue stripes climb the taper on both sides of the aft cabin.
    for i in range(9,20):
        for j, m in [(33,navy), (35,red), (37,gold)]:
            for index in (j, n-1-j):
                finish[start+i*n+index] = (m, True)
    # Column and waterline limits: chin, windscreen, pilot door, two cabin panes.
    for left, right, bottom, top in [(4,12,4,8), (1,12,9,19), (14,19,10,19),
                                     (20,25,12,19), (26,31,12,19)]:
        for i in range(bottom, top):
            for j in range(left, right):
                row, col = min(i-bottom, top-i-1), min(j-left, right-j-1)
                if row == col == 0:
                    continue
                m = shade if i == top-2 else glass
                if min(row, col) == 0 or row == col == 1 and top == 19:
                    m = seal
                for index in (j, n-1-j):
                    finish[start+i*n+index] = (m, True)


def doors(s):
    # Wiper, pitot, twin door outlines, slide rails, hinges and grab handles.
    pipe(rubber, .019, nose(lines[9], s*26, .037), nose(lines[12], s*18, .045),
         nose(lines[14], s*25, .05))
    pipe(charcoal, .026, *(nose(lines[i], s*a, .049)
                          for i, a in [(11,11), (14,25), (15,38), (16,53)]))
    pipe(alloy, .021, (1.12*s,-2.62,-.52), (1.28*s,-2.67,-.55), (1.28*s,-3.11,-.55))
    for d in (-.77, 1.075):
        for a, b in zip(lines[4:19:3], lines[7:22:3]):
            rod(dark, (s*a[1],d,a[0]), (s*b[1],d,b[0]), .016, n=5)
    for d in (-1.06, -.46, .82):
        box(navy, (s*1.325,d,-.055), (.032,.22,.077), .01)
        box(steel, (s*1.36,d,-.045), (.055,.164,.035), .01)
    for h, w in [(-.797,1.245), (.952,1.164)]:
        box(alloy, (s*w,.33,h), (.073,2.28,.053), .014)
    for h, w in [(-.7,1.267), (-.34,1.309)]:
        box(steel, (s*w,-2.09,h), (.063,.071,.11), .015)
    label("27", (s*1.322,-1.45,-.494), .51, shell, -s*Y)
    label("BAY RESCUE", (s*1.322,.153,-.494), .266, shell, -s*Y)


def engine(s):
    x = s*.722
    ducts = [(-1.04,1.29,.29,.232), (-.86,1.31,.354,.31), (-.46,1.31,.413,.382),
             (.2,1.34,.455,.4), (.94,1.35,.453,.38), (1.47,1.32,.39,.33),
             (1.79,1.28,.324,.268), (2.12,1.22,.205,.157)]
    loft(red, [ellipse((x,d,h), X*w, Z*r, 20) for d,h,w,r in ducts])
    for m, d, w, r in [(alloy,-1.066,.262,.218), (rubber,-1.078,.231,.193)]:
        loft(m, [ellipse((x,y,1.29), X*w, Z*r) for y in (d,-1.03)])
    for i in range(-3,4):
        h = .18*(1-(i/4)**2)**.5
        rod(alloy, (x+.055*i,-1.09,1.29-h), (x+.055*i,-1.09,1.29+h), .009, n=5)
    for i in range(7):
        box(seal, (s*1.169,.21+.096*i,1.36), (.024,.053,.215), angle=-.31)
    # Exhausts angle outward, with a bright rolled lip and a sooty interior.
    start, axis = Vector((x,1.49,1.38)), Vector((s*.35,.7,.095))
    for m, a, b, r in [(charcoal,0,.63,.257), (alloy,.6,1,.223),
                       (steel,.92,1.02,.235), (rubber,1.01,1.031,.197)]:
        rod(m, start+axis*a, start+axis*b, r, n=20)


def skids(s):
    x = s*1.32
    loft(charcoal, [ellipse((x,d,h), X*.077, Z*.077, 12) for d,h in
                    [(-2.87,-1.56),(-2.68,-1.77),(-2.5,-1.858),(-2.19,-1.89),(2,-1.89)]])
    rod(gold, (x,-2.87,-1.56), (x,-2.724,-1.721), .081)
    for d in (-1.56, 1.22):
        pipe(alloy, .082, (.43*s,d,-1.13), (1.01*s,d,-1.26), (x,d,-1.89))
        rod(charcoal, (x,d-.21,-1.89), (x,d+.21,-1.89), .101)
        # Packed emergency floats with webbing ties and canister end caps.
        rod(navy, (x,d-.52,-1.739), (x,d+.52,-1.739), .143)
        for k in sides:
            rod(gold, (x,d+k*.328,-1.739), (x,d+k*.398,-1.739), .149)
        rod(steel, (1.08*s,d,-1.446), (1.57*s,d,-1.446), .041)
    box(alloy, (s*1.51,-.17,-1.414), (.242,3.05,.062), .018)
    box(rubber, (s*1.51,-.17,-1.38), (.198,3,.011))


def rescue_kit():
    # Starboard winch with a short stowed cable, yellow hook and hand rail.
    for d in (-.53,.28):
        pipe(steel, .052, (.86,d,1.02), (1.29,d,1.21), (1.65,-.13,1.25))
    rod(shell, (1.37,-.13,1.25), (1.82,-.13,1.25), .182, n=20)
    rod(alloy, (1.816,-.13,1.25), (1.878,-.13,1.25), .148)
    rod(navy, (1.875,-.13,1.25), (1.89,-.13,1.25), .112)
    rod(rubber, (1.761,-.13,1.18), (1.761,-.13,.818), .018)
    rod(gold, (1.761,-.13,.953), (1.761,-.13,.823), .062)
    pipe(gold, .021, (1.761,-.13,.83), (1.761,-.13,.725), (1.761,-.044,.68), (1.761,.01,.77))
    pipe(steel, .028, (1.28,1.16,.362), (1.46,1.16,.362), (1.46,1.16,-.6), (1.24,1.16,-.6))
    # Gimballed nose searchlight and underside radios.
    rod(navy, (0,-2.884,-.91), (0,-2.884,-1.34), .18)
    form(shell, [(0,-2.884,h,r,r) for h,r in [(-1.62,.12),(-1.53,.249),(-1.36,.3),
                                               (-1.25,.25),(-1.2,.15)]])
    for m, d, r in [(charcoal,-3.17,.221), (steel,-3.204,.187), (light,-3.22,.166)]:
        rod(m, (0,-3.074,-1.399), (0,d,-1.459), r, n=20)
    for x, d, h in [(0,1.58,-.74), (-.48,-1.78,-1.15), (.48,-1.78,-1.15)]:
        rod(shell, (x,d,h), (x,d+.28,h-.475), .049, .012)
    box(alloy, (0,-.283,-1.256), (.72,.874,.18), .07)
    label("27", (0,-3.78,-.549), .383, shell, -X)


def tail():
    boom = [(1.71,.32,.71,.623), (2.43,.414,.537,.504), (2.96,.513,.454,.43),
            (3.17,.542,.421,.416), (3.38,.565,.407,.407), (5.64,.844,.321,.328),
            (5.81,.864,.316,.32), (6.14,.904,.298,.301), (6.31,.926,.291,.294),
            (6.64,.968,.281,.284), (8.18,1.164,.202,.216), (8.91,1.274,.108,.125)]
    bands([ellipse((0,d,h), X*w, Z*r, 24) for d,h,w,r in boom],
          [shell,shell,navy,gold,red,shell,red,shell,red,red,red])
    rod(red, (0,2.1,.941), (0,8.35,1.423), .121, .068)
    rod(alloy, (0,4.7,.578), (0,5.08,-.08), .042, .016)
    # Swept dorsal fin and ventral tail bumper.
    fin = [(.293,8.81,.21,.057), (.923,8.35,.578,.119), (1.63,8.342,.691,.154),
           (2.106,8.477,.55,.124), (2.39,8.578,.497,.107), (2.98,8.8,.389,.088),
           (3.07,8.834,.38,.081), (3.32,8.928,.337,.071)]
    bands([ellipse((0,d,h), X*w, Y*b, 20) for h,d,b,w in fin],
          [navy,red,red,red,shell,navy,red])
    for s in sides:
        label("27", (s*.119,8.694,2.692), .522, navy, -s*Y)
        # Anhedral stabilizer with swept, upturned navigation light endplates.
        wing = [(.01,6.961,1.06,.522,.086), (1.503,7.23,.942,.28,.05),
                (1.66,7.266,.936,.256,.048)]
        bands([ellipse((s*x,d,h), Y*b, Z*r, 12) for x,d,h,b,r in wing], [shell,red])
        form(red, [(s*1.66,7.267,.832,.047,.237),(s*1.66,7.267,.94,.062,.28),
                   (s*1.68,7.45,1.35,.037,.14)])
        box(port if s < 0 else starboard, (s*1.706,7.402,1.311), (.124,.185,.12), .034)
    rod(light, (0,8.91,3.31), (0,8.91,3.454), .083)
    rod(light, (0,8.89,1.279), (0,9.047,1.279), .096)
    rod(alloy, (-.179,8.506,2.075), (.404,8.506,2.075), .134)
    rod(charcoal, (.17,8.506,2.075), (.295,8.506,2.075), .163, .136)


def rotor(main):
    # Same pitch bearings and swept airfoil section on both hubs, in local space.
    axis, span = (Z, X) if main else (X, Y)
    scale = 1 if main else .394
    for m, a, b, r in [(alloy,-.42,-.33,.312), (steel,-.33,-.08,.14),
                       (charcoal,-.09,.075,.29), (red,.075,.159,.265), (shell,.159,.193,.18)]:
        rod(m, axis*a*scale, axis*b*scale, r*scale, n=20)
    count = 4 if main else 3
    for i in range(count):
        theta = tau*(i+.22)/count
        u = span*cos(theta) + axis.cross(span)*sin(theta)
        v = axis.cross(u)
        for m, a, b, r in [(alloy,.147,.566,.114), (steel,.443,.618,.137), (navy,.6,.87,.105)]:
            rod(m, u*a*scale, u*b*scale, r*scale)
        rod(steel, (u*.244-axis*.395)*scale, (u*.565+v*.097)*scale, .024*scale, n=8)
        rod(gold, (u*.498-axis*.14)*scale, (u*.498+axis*.14)*scale, .041*scale, n=8)
        tip = 6.53 if main else 3.04
        path = [(.69,.09,0), (.97,.178,0), (tip-.636,.171,0),
                (tip-.503,.17,.011), (tip-.33,.164,.039), (tip-.12,.151,.093), (tip,.113,.155)]
        bands([ellipse((u*r+v*sweep)*scale, (v+axis*.104)*w*scale, axis*.034*scale, 10)
               for r,w,sweep in path], [alloy,charcoal,shell,red,shell,gold])
    return part("MainRotor", (0,0,2.398)) if main else part("TailRotor", (.422,8.506,2.075))


cabin()
for side in sides:
    doors(side)
    engine(side)
    skids(side)
rescue_kit()
tail()
form(red, [(0,0,1.07,.883,1.52), (0,0,1.59,.685,1.311), (0,0,1.76,.417,.774)])
rod(navy, (0,0,1.73), (0,0,1.86), .399, .28)
rod(steel, (0,0,1.82), (0,0,2.035), .167)
parts = [part("Body"), rotor(True), rotor(False)]
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 13
        area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath="models/source/Helicopter.blend", compress=True, copy=True)

# Keep both rotor axes independent; harbor paint reads the baked tags.
tags = {port:0, starboard:0, light:0, glass:.5, shade:.5}
for obj in parts:
    mesh = obj.data
    colors = mesh.color_attributes.new(name="Finish", type="FLOAT_COLOR", domain="CORNER")
    for face in mesh.polygons:
        material = mesh.materials[face.material_index]
        rgba = (*material.diffuse_color[:3], tags.get(material,1))
        for i in face.loop_indices:
            colors.data[i].color = rgba
    mesh.materials.clear()
    print(obj.name, sum(len(p.vertices)-2 for p in mesh.polygons), "triangles")
bpy.ops.export_scene.gltf(filepath="models/helicopter.glb", export_format="GLB",
                          export_materials='NONE', export_vertex_color='ACTIVE')

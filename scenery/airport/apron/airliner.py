"""Generate the shared, gate-ready airliner in an empty Blender session."""
from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")

# Godot space, centered on the pavement, nose along -Z. UV.x selects
# the finish in livery.gdshader, keeping the entire model in one surface.
WHITE, PAINT, STRIPE, GLASS, ALLOY, RUBBER, SILVER, WINDOW, SEAM = range(9)
LANDING, PORT, STARBOARD, STRUT, TIRE, HUB = range(9,15)
vertices, faces, finishes, curved = [], [], [], []


def loft(rows, finish, smooth=False):
    base = len(vertices)
    n = len(rows[0])
    for i, row in enumerate(rows):
        offset = len(vertices)
        vertices.extend((x, -z, y) for x, y, z in row)
        if i:
            for j in range(n):
                a, b = offset + j, offset + (j + 1) % n
                faces.append((a - n, b - n, b, a))
                finishes.append(finish(i, j) if callable(finish) else finish)
                curved.append(smooth)
    faces.extend([tuple(reversed(range(base, base+n))), tuple(range(offset, offset+n))])
    finishes.extend([finishes[-1]] * 2)
    curved.extend([False, False])


def box(x, y, z, w, h, d, finish):
    loft([[(x+i*w, y+j*h, z+k*d) for i, j in [(-.5,-.5), (.5,-.5), (.5,.5), (-.5,.5)]]
          for k in (-.5,.5)], finish)


def tube(x, sections, finish, count=20):
    loft([[(x+r*cos(a*tau/count), y+r*sin(a*tau/count), z) for a in range(count)]
          for z, y, r in sections], finish, True)


# Swept cabin band, upswept rear fuselage and a wraparound windshield.
body = [(-18,3.52,.13), (-17.84,3.54,.56), (-17.35,3.62,1.05), (-16.45,3.76,1.47),
        (-15.7,3.99,1.74), (-14.4,4.11,1.94), (-12.7,4.15,2.01), (8.9,4.15,2.01),
        (11.8,4.21,1.92), (14.2,4.42,1.52), (16.1,4.77,.96), (18.7,5.08,.29)]


def enamel(i, j):
    if i == 4 and 3 <= j <= 12:
        return GLASS
    if i > 2 and (j in (32, 63) or 38 <= j <= 57):
        return PAINT
    if i > 2 and j in (37, 58):
        return STRIPE
    return WHITE


tube(0, body, enamel, 64)
tube(0, [(18.71,5.08,.22), (18.79,5.08,.21)], RUBBER, 12)

for s in (-1, 1):
    for j in range(36):
        z = -12.1 + j*.65
        if abs(z-1.55) < .57:
            continue
        loft([[(s*x,4.53+h,z+d) for h,d in [(-.20,-.08),(-.13,-.145),(.13,-.145),(.20,-.08),
                                              (.20,.08),(.13,.145),(-.13,.145),(-.2,.08)]]
              for x in (1.92,1.998)], WINDOW)
    for z in (-13.55, 1.55, 11.6):
        x = 1.944 if z < -10 else 1.95 if z > 10 else 2.013
        box(s*x,4.15,z,.05,1.88,1.02,SEAM)
        box(s*(x+.03),4.15,z,.034,1.78,.93,WHITE)
        box(s*(x+.06),4.51,z,.04,.32,.23,GLASS)
        box(s*(x+.06),4.07,z,.04,.06,.36,ALLOY)

    # Wing loft: leading edge, wing box, flap seams and upturned tips.
    def foil(x, y, leading, trailing, h):
        chord = trailing-leading
        return [(s*x,y+v*h,leading+u*chord) for u,v in
                [(0,0),(.05,.65),(.30,1),(.75,.56),(.77,.53),(1,.03),(.69,-.39),(.12,-.51)]]

    loft([foil(*section) for section in [(1.2,3.14,-4.6,6.6,.65), (5.5,3.3,-2.62,5.49,.47),
         (14.9,4.21,2.63,5.97,.19), (16.6,4.55,3.55,6.06,.13), (17,4.99,3.9,6.09,.1),
         (17.46,6.62,5.23,6.35,.06)]],
         lambda i,j: PAINT if i>=4 else (SEAM if j==3 else SILVER if j==0 else ALLOY))
    loft([foil(0,5.03,12.34,17.42,.24), foil(6.7,5.93,16.9,18.42,.10)], ALLOY)
    for x in (4.4,7.3,10.6,13.2):
        y = 2.94+(x-4.4)*.105
        tube(x*s, [(3,y,.08),(5,y,.21),(6.56,y,.06)], WHITE, 8)

    # Underslung nacelle, polished inlet, dark fan and exhaust cone.
    x = s*5.94
    box(x,2.93,-1.77,.52,1.18,3.96,ALLOY)
    tube(x, [(-4.82,1.91,1.11),(-4.59,1.91,1.25),(-3.67,1.91,1.29),
             (-1.89,1.94,1.16),(-1.68,1.95,1.09)],
         lambda i,j: SILVER if i==1 else PAINT)
    tube(x, [(-4.84,1.91,.99),(-4.8,1.91,1)], RUBBER)
    tube(x, [(-5.07,1.91,.04),(-4.86,1.91,.21)], ALLOY, 12)
    tube(x, [(-1.72,1.96,.81),(-.59,1.98,.61),(-.14,1.98,.27)], SEAM)

    for x,z,r in [(3.21,2.57,.51),(.22,-12.99,.39)]:
        box(s*x,1.65,z,.19,2.54,.23,STRUT)
        for width, radius, finish in [(.2,r,TIRE),(.218,r*.5,HUB)]:
            loft([[(s*x+k*width, r+radius*cos(i*tau/14), z+radius*sin(i*tau/14))
                   for i in range(14)] for k in (-1,1)],finish,True)
    box(s*17.41,6.54,5.84,.14,.18,.51,PORT if s<0 else STARBOARD)
    box(s*2.85,3.35,-3.93,.44,.28,.22,LANDING)

# A swept, two-colour fin with an ivory pinstripe.
loft([[(x*w,y,z) for x,z in [(-1,front),(1,front),(1,back),(-1,back)]]
      for y,w,front,back in [(5.3,.28,8.48,17.33),(7.7,.21,11.67,17.53),
      (10,.14,13.64,17.75),(10.23,.14,13.84,17.77),(11.8,.11,15.2,17.9)]],
     lambda i,j: [PAINT, PAINT, PAINT, WHITE, STRIPE][i])



def export(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    uv = mesh.uv_layers.new()
    for face, color, smooth in zip(mesh.polygons, finishes, curved):
        face.use_smooth = smooth
        for loop in face.loop_indices:
            uv.data[loop].uv = (color, .5)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(Path(__file__).with_name(name.lower()+".glb")), use_selection=True,
                              export_format="GLB", export_yup=True)
    for data in (vertices, faces, finishes, curved):
        data.clear()


export("Airliner")

# Fixed service equipment shares the jetway frame, not the stretched aircraft.
# The crossing lane below the gallery stays clear up to the cab at z=25.
GOLD, LIGHT = 15, 16
box(0,9.12,25,7.23,.29,6.23,WHITE)
box(0,9.41,24.6,2.1,.4,1.63,ALLOY)
box(0,8.05,28.02,6.85,.54,.11,ALLOY)
box(0,4.87,28.05,6.84,.32,.13,STRIPE)
box(0,8.01,28.13,3.8,.24,.14,LIGHT)
box(0,1.14,25,3.5,.52,1.2,SEAM)
for side in (-1,1):
    box(side*1.04,2.21,25,.54,2.6,.6,ALLOY)
    for z in (24.47,25.53):
        box(side*1.47,.56,z,.72,1.03,.86,RUBBER)
    box(side*2.08,7.17,11.4,.15,1.44,20.8,GLASS)
    for z in range(2,22,3):
        box(side*2.18,7.17,z,.18,1.59,.18,SILVER)
    box(side*2.08,5.48,11.4,.2,.26,20.8,SEAM)
    box(side*2.09,8.18,11.4,.2,.12,20.8,LIGHT)
for z in (21.5, 28.5):
    box(11,.18,z,.59,.19,.59,RUBBER)
    loft([[(11+r*cos(i*tau/8),y,z+r*sin(i*tau/8)) for i in range(8)]
          for r,y in [(.24,.25),(.13,.63),(.10,.74),(.04,.99)]],
         lambda i,j: WHITE if i == 2 else GOLD)
# Two wheeled container dollies staged outside the service road.
for z in (24,27.5):
    box(-4.81,.61,z,2.36,.34,3.33,GOLD)
    for s in (-1,1):
        for d in (-1,1):
            box(-4.81+s,.35,z+d,.34,.58,.67,RUBBER)
    box(-4.81,1.51,z,2.16,1.53,2.88,ALLOY)
    box(-4.81,1.49,z+1.46,1.94,1.23,.08,SEAM)
    box(-4.81,2.3,z,2.22,.13,2.97,WHITE)
    for d in (-1,1):
        box(-4.81+.7*d,1.5,z+1.53,.1,1.33,.06,SILVER)
export("Jetway")

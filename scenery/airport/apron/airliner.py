"""Generate the runway airliner and jetway, or the SFO transfer jet."""
import sys
from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")

bpy.ops.wm.read_homefile(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
commuter = globals().get("BUILD_COMMUTER", False) or "--commuter" in sys.argv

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


# The two airframes share a pressure shell. The last column changes the
# latitude of the cheatline, sweeping it up into the fin at the tail.
body = [
    (-18, 3.52, .11, -.30), (-17.9, 3.53, .43, -.32),
    (-17.52, 3.57, .89, -.34), (-17, 3.61, 1.17, -.38),
    (-16.45, 3.71, 1.4, -.41), (-15.73, 3.95, 1.73, -.48),
    (-15.14, 4.07, 1.88, -.53), (-14.4, 4.12, 1.94, -.55),
    (-12.7, 4.15, 2.01, -.57), (-6, 4.15, 2.01, -.60),
    (3, 4.15, 2.01, -.62), (7.5, 4.15, 2.01, -.57),
    (9.5, 4.15, 2, -.47), (11.8, 4.21, 1.92, -.23),
    (13.5, 4.37, 1.65, .21), (14.7, 4.5, 1.42, .69),
    (16.1, 4.77, .96, .97), (18.7, 5.08, .29, 1.01),
]


def shell(z, y, r, belt):
    angles = [-tau/4 + (belt+tau/4)*i/11 for i in range(11)] + [belt, belt+.07]
    angles += [belt+.15 + (tau/4-belt-.15)*i/19 for i in range(20)]
    half = [(r*cos(a), y+r*sin(a), z) for a in angles]
    return half + [(-x, h, z) for x, h, z in half[-2:0:-1]]


def enamel(i, j):
    if i < 4:
        return WHITE
    band = min(j, 63-j)
    if band < 11 or band == 13:
        return PAINT
    return STRIPE if band == 11 else WHITE


loft([shell(*station) for station in body], enamel, True)
finishes[-2] = WHITE
tube(0, [(18.66, 5.08, .28), (18.77, 5.08, .26)], SEAM)
tube(0, [(18.75, 5.08, .22), (18.79, 5.08, .22)], RUBBER)


def skin(z):
    for (a, y, r, _), (b, h, t, _) in zip(body, body[1:]):
        if a <= z <= b:
            u = (z-a)/(b-a)
            return y+(h-y)*u, r+(t-r)*u
    raise ValueError(z)


# Bevels are part of the window, not a row of floating flat boxes.
def window(s, z, y, w=.16, h=.225, finish=WINDOW, offset=0):
    cy, r = skin(z)
    rows = []
    for scale, depth in [(1, -.055), (1, .018), (.81, .033)]:
        row = []
        for i in range(8):
            dy = y-cy + h*scale*sin((i+.5)*tau/8)
            dz = w*scale*cos((i+.5)*tau/8)
            row.append((s*((r*r-dy*dy)**.5 + depth+offset), cy+dy, z+dz))
        rows.append(row)
    loft(rows, lambda i, j: SEAM if i == 1 else SILVER)
    finishes[-1] = finish


def crest(s):
    # Swept pennants follow the curvature of the fuselage over the windows.
    highlight = GLASS if commuter else STRIPE
    for level, length, color in [(4.98, 3.2, PAINT), (5.26, 2.45, highlight)]:
        rows = []
        for u, h in [(0, .04), (.21, .22), (.63, .16), (1, .014)]:
            z = (-10.75 if commuter else -11.94) + length*u
            y = level + .25*(u-.3)**2
            rows.append([(s*((2.01**2-(v-4.15)**2)**.5+d), v, z) for v, d in
                         [(y,-.06), (y,.024), (y+h,.024), (y+h,-.06)]])
        loft(rows, color)


def cabin(s):
    # Flight deck glazing wraps around the nose. Interpolate each frame
    # edge in polar coordinates to follow the changing nose radius.
    for left, right in [((.025, -16.78, -15.96), (.68, -16.53, -15.78)),
                        ((.74, -16.47, -15.74), (1.01, -15.83, -15.41)),
                        ((1.05, -15.76, -15.36), (1.15, -14.91, -14.84))]:
        rows = []
        for i in range(5):
            angle, lower, upper = [a+(b-a)*i/4 for a, b in zip(left, right)]
            row = []
            for t, d in [(0, -.07), (0, .055), (1, .055), (1, -.07)]:
                z = lower + (upper-lower)*t
                y, r = skin(z)
                # The outer panes sit lower on the side of the crown.
                a = angle + (.19*(1-t))*sin(angle)
                row.append((s*(r+d)*sin(a), y+(r+d)*cos(a), z))
            rows.append(row)
        loft(rows, GLASS, True)

    front = -12 if commuter else -13.55
    for i in range(36):
        z = -12.1 + i*.65
        if z > front+.72 and abs(z-1.55) > .72 and abs(z-11.6) > .76:
            window(s, z, 4.53)
    for z in (front, 1.55, 11.6):
        _, r = skin(z)
        for width, h, depth, finish in [(.53, .96, .026, SEAM), (.48, .91, .043, WHITE)]:
            rows = []
            for i in range(-4, 5):
                y = 4.15 + i*h/4
                w = width - (.10 if abs(i) == 4 else 0)
                row = []
                for d, u in [(-.09,-1), (0,-1), (0,1), (-.09,1)]:
                    cy, radius = skin(z+u*w)
                    x = (radius**2-(y-cy)**2)**.5 + depth
                    row.append((s*(x+d), y, z+u*w))
                rows.append(row)
            loft(rows, finish, True)
        window(s, z, 4.53, .135, .175, GLASS, .06)
        box(s*(r+.05), 4.07, z, .045, .075, .38, SEAM)
        box(s*(r+.06), 3.91, z, .03, .04, .27, STRIPE)


# Airfoil stations expose the slat, spoiler and flap breaks on both wings.
def foil(s, x, y, front, rear, h):
    return [(s*x, y+v*h, front+u*(rear-front)) for u, v in [
        (0,0), (.025,.53), (.13,.89), (.14,.90), (.32,1),
        (.57,.80), (.58,.79), (.74,.56), (.754,.54), (.998,.04),
        (1,-.04), (.75,-.29), (.738,-.30), (.32,-.54), (.06,-.47)]]


def wing(s):
    stations = [(1.2,3.14,-4.6,6.6,.65), (5.5,3.3,-2.62,5.49,.47),
                (10.4,3.71,.14,5.74,.34), (14.9,4.21,2.63,5.97,.19),
                (16.6,4.55,3.55,6.06,.13)]
    if commuter:
        stations += [(16.82,4.78,3.85,6.09,.1), (16.98,5.51,4.45,6.19,.06)]
    else:
        stations += [(16.88,4.75,3.77,6.08,.12), (17.08,5.13,4.05,6.12,.1),
                     (17.38,6.29,5.01,6.32,.07), (17.46,6.62,5.23,6.35,.06)]

    sections = []
    for index, station in enumerate(stations):
        if 1 <= index <= 3:
            x, y, a, b, h = station
            sections.append((x-.045, y, a-.022, b, h))
        sections.append(station)

    def panel(i, j):
        if i in (2, 4, 6):
            return SEAM
        if i >= 8:
            return STRIPE if i == len(sections)-1 else PAINT
        if j in (2, 5, 7, 11):
            return SEAM
        return SILVER if j in (0, 1, 9, 14) else ALLOY

    loft([foil(s, *section) for section in sections], panel)
    loft([foil(s, 0, 5.03, 12.34, 17.42, .24),
          foil(s, 6.7, 5.93, 16.9, 18.42, .10)],
         lambda i, j: SEAM if j == 7 else SILVER if j < 2 else ALLOY)
    for x in (4.4, 7.3, 10.6, 13.2):
        y = 2.94+(x-4.4)*.105
        tube(x*s, [(2.6,y,.05), (3.68,y,.21), (5.23,y,.18), (6.56,y,.052)], WHITE, 10)
    x, y, front, rear, _ = stations[-1]
    box(s*(x-.05), y-.09, (front+rear)/2, .14, .18, .47, PORT if s < 0 else STARBOARD)
    box(s*2.85, 3.35, -3.93, .44, .28, .22, LANDING)


def nacelle(x):
    # Faired pylon and a rolled inlet with a recessed fan face.
    loft([[(x+i*w, y, z) for i, z in [(-1, a), (1, a), (1, b), (-1, b)]]
          for y, w, a, b in [(2.31,.29,-3.94,.13), (3,.21,-3.48,.88),
                             (3.57,.14,-2.23,1.96)]], ALLOY)
    cy = 1.91
    radii = [(-4.23,.93), (-4.65,.99), (-4.81,1.035), (-4.84,1.10),
             (-4.78,1.17), (-4.59,1.25), (-4.28,1.28), (-4.19,1.29),
             (-3.67,1.29), (-2.58,1.22), (-2.54,1.21), (-1.88,1.16),
             (-1.71,1.11), (-1.68,1.02), (-1.85,.94)]
    colors = [RUBBER, SEAM, SEAM, SILVER, SILVER, SILVER, PAINT, STRIPE,
              PAINT, PAINT, SEAM, PAINT, SILVER, SEAM, RUBBER]
    tube(x, [(z, cy, r) for z, r in radii], lambda i, j: colors[i], 32)
    finishes[-2] = RUBBER
    for i in range(22):
        blade = []
        for r, twist, z in [(.18,0,-4.34), (.62,.09,-4.32), (.94,.24,-4.29)]:
            blade.append([(x+r*cos(a), cy+r*sin(a), z+d)
                          for u, d in [(0,0), (.04,-.011), (.24,.04), (0,.05)]
                          for a in [tau*i/22+twist+u]])
        loft(blade, lambda i, j: ALLOY if j == 0 else SEAM if j == 1 else RUBBER)
    tube(x, [(-4.63,cy,.025), (-4.59,cy,.09), (-4.41,cy,.22), (-4.21,cy,.27)],
         lambda i, j: WHITE if i == 1 else SEAM, 16)
    tube(x, [(-1.92,cy,.83), (-1.2,cy,.76), (-.68,cy,.58), (-.67,cy,.49)],
         lambda i, j: ALLOY if i == 1 else SEAM, 24)
    finishes[-1] = RUBBER
    tube(x, [(-.79,cy,.36), (-.35,cy,.30), (-.08,cy,.11)], SEAM, 16)


def gear(x, z, radius, gap):
    # Every part of the truck carries a retractable finish (12–14).
    loft([[(x+d, radius+.12*cos(i*tau/10), z+.12*sin(i*tau/10)) for i in range(10)]
          for d in (-gap, gap)], HUB, True)
    for y, top, r, finish in [(radius,1.58,.11,STRUT), (1.3,3.15,.152,HUB),
                              (1.27,1.43,.178,STRUT)]:
        loft([[(x+r*cos(i*tau/10), h, z+r*sin(i*tau/10)) for i in range(10)]
              for h in (y,top)], finish, True)
    loft([[(x+w,y,z+d+u) for w,u in [(-.08,-.08), (.08,-.08), (.08,.08), (-.08,.08)]]
          for y,d in [(.86,0), (3.13,1.25)]], STRUT)
    for side in (-1, 1):
        for profile, finish in [
            ([(-.39,.76), (-.32,.96), (-.22,1), (.22,1), (.32,.96), (.39,.76)], TIRE),
            ([(-.4,.51), (.4,.51)], HUB), ([(.4,.36), (.42,.36)], STRUT),
            ([(.41,.2), (.46,.2)], HUB)]:
            loft([[(x+side*(gap+d*radius), radius+r*radius*cos(i*tau/16),
                    z+r*radius*sin(i*tau/16)) for i in range(16)] for d,r in profile],
                 finish, True)


for side in (-1, 1):
    cabin(side)
    crest(side)
    wing(side)
    nacelle(side*5.94)

gear_start = len(vertices)
for side in (-1, 1):
    gear(side*3.21, 2.57, .51, .32)
gear(0, -12.99, .39, .21)
gear_vertices = range(gear_start, len(vertices))

# Belly fairing and dorsal antennae.
loft([[(w*cos(i*tau/20), 2.93+h*sin(i*tau/20), z) for i in range(20)]
      for z,w,h in [(-6,.66,.54), (-3.3,2.04,.84), (2.7,2.31,.93), (7.4,.83,.49)]],
     PAINT, True)
for z in (-8.4, 4.65):
    box(0, 6.31, z, .06, .41, .36, WHITE)
tube(0, [(-3,6.08,.13), (-2.55,6.08,.31), (-1.49,6.08,.28), (-1.1,6.08,.10)], WHITE)

# Swept vertical stabilizer with inset rudder and a gull motif.
def fin(y, a, b):
    w = .29 - .028*(y-5.3)
    side = [(w*v, y, a+(b-a)*u) for u, v in [(0,.2), (.13,1), (.72,1), (.735,.97), (1,.15)]]
    return side + [(-x, y, z) for x, y, z in reversed(side)]


loft([fin(*section) for section in [(5.3,8.48,17.33), (6.54,10.82,17.42),
      (7.7,11.67,17.53), (11.36,14.84,17.86), (11.53,14.97,17.88), (11.8,15.2,17.9)]],
     lambda i,j: SEAM if j in (2,6) else STRIPE if i == 4 else PAINT)
for s in (-1, 1):
    for y, color in [(8.58, WHITE), (8.06, STRIPE)]:
        loft([[(s*(.29-.028*(h-5.3)+d), h, z) for h,d in
               [(a,-.06), (a,.025), (b,.025), (b,-.06)]]
              for z, a, b in [(13.49,y+.27,y+.42), (14.63,y-.29,y+.15),
                              (15.74,y+1.23,y+1.49), (16.56,y+1.7,y+1.76)]], color)


def paint(mesh):
    # Six PBR paints on the transfer jet. The runway jet exports only UV
    # finish IDs, with a sample blue and gold livery in the .blend.
    palette = ["c4cbd0", "375266", "e2e2df", "747f88", "2d3740", "008999"]
    slots = [2, 5, 2, 1, 0, 4, 0, 1, 3, 2, 5, 5, 0, 4, 3]
    if not commuter:
        palette = ["c4cbd0", "162d40", "edf3fc", "747f88", "1a1b22", "174794",
                   "ffab14", "ff1717", "17ff4c"]
        slots[STRIPE], slots[PORT], slots[STARBOARD] = 6, 7, 8
    for i, color in enumerate(palette):
        mat = bpy.data.materials.new("SFO " + color)
        if mat.node_tree is None:
            mat.use_nodes = True
        mat.diffuse_color = tuple((c/255)**2.2 for c in bytes.fromhex(color)) + (1,)
        inputs = mat.node_tree.nodes.get("Principled BSDF").inputs
        inputs["Base Color"].default_value = mat.diffuse_color
        inputs["Metallic"].default_value = .43 if i in (0,1,3) else .08
        inputs["Roughness"].default_value = .18 if i == 1 else .56
        mesh.materials.append(mat)
    for face, color in zip(mesh.polygons, finishes):
        face.material_index = slots[color]


def export(name):
    mesh = bpy.data.meshes.new(name)
    if commuter:
        # The transfer jet's origin is at the cabin centre, 3.57 m above
        # the tires. Retain the old span, tail height and overall length.
        for i, (x, y, z) in enumerate(vertices):
            height = (z-4.15)*7/7.65
            if i in gear_vertices and z <= 1.05:
                height = z-3.57
            vertices[i] = (x, y if y > 0 else y*18.4/18.79, height)
    mesh.from_pydata(vertices, [], faces)
    if not commuter:
        uv = mesh.uv_layers.new()
        for face, color in zip(mesh.polygons, finishes):
            for loop in face.loop_indices:
                uv.data[loop].uv = (color, .5)
    for face, smooth in zip(mesh.polygons, curved):
        face.use_smooth = smooth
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
    path = Path(__file__).parent
    if commuter:
        paint(mesh)
        path = path.parent
    bpy.ops.export_scene.gltf(filepath=str(path / (name.lower()+".glb")), use_selection=True,
                              export_format="GLB", export_yup=True)
    if name != "Jetway":
        if not commuter:
            paint(mesh)
        bpy.ops.wm.save_as_mainfile(filepath="models/source/"+name.title()+".blend", compress=True, copy=True)
    for data in (vertices, faces, finishes, curved):
        data.clear()


export("commuter" if commuter else "Airliner")

if not commuter and "--airliner" not in sys.argv:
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

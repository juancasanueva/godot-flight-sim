"""Blender 5.3: generate the Falcon seat, aft wall and rudder bay in pilot space."""
from pathlib import Path
from math import cos, sin, tau

import sys
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

sys.path.insert(0, str(Path(__file__).parent))
from viper_finish import bake

# `-- warthog` builds the A-10 seat: handles beside the thighs, none in front of the stick.
# `-- hornet` builds the F/A-18 seat: a round striped loop, steel pedals and a pale footwell.
# `-- strike` builds the F-15E seat: handles beside the thighs in a pale footwell.
# `-- eagle` builds the F-15EX seat: the same handles, an olive cushion and a dark footwell.
# `-- tomcat` builds the F-14A seat: the round loop, brown cushions and no footwell.
# `-- flanker` builds the Su-35S seat: twin red loops, an olive cushion and a blue footwell.
# `-- fulcrum` builds the MiG-29 seat: the same one in brown leather and grey.
STATION = sys.argv[-1] if '--' in sys.argv else 'viper'
WARTHOG, HORNET, STRIKE, EAGLE, TOMCAT, FLANKER, FULCRUM = [STATION == name for name in ('warthog','hornet','strike','eagle','tomcat','flanker','fulcrum')]
FLANKER = FLANKER or FULCRUM # The same seat, but for its colours.
VIPER = STATION == 'viper'
assert STATION in ('viper','warthog','hornet','strike','eagle','tomcat','flanker','fulcrum')

# Model in millimetres. Keep all components in one mesh, split only by finish.
vertices, faces, surfaces, palette = [], [], [], []


def paint(name, hex_rgb, metal=.16, rough=.53):
    mat = bpy.data.materials.new(name)
    rgb = tuple((c / 255)**2.2 for c in bytes.fromhex(hex_rgb)) + (1,)
    inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
    inputs['Base Color'].default_value = inputs['Emission Color'].default_value = rgb
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    inputs['Emission Strength'].default_value = .10
    palette.append(mat)
    return len(palette) - 1


leather = paint('Sage cushion', '4a3f33' if TOMCAT else '6a6d4d' if HORNET else '3b3632' if STRIKE else '625b26' if EAGLE else '4a3b2c' if FULCRUM else '4c5230' if FLANKER else '2e2f31' if VIPER else '798379', .02, .93)
piping = paint('Rolled cushion edge', '5b4d3e' if TOMCAT else '7b7e5c' if HORNET else '4a4440' if STRIKE else '736b34' if EAGLE else '5a4937' if FULCRUM else '5b6239' if FLANKER else '3f4042' if VIPER else 'a6afa2', .02, .81)
seam = paint('Cushion crease', '2a231c' if TOMCAT else '3c3e2c' if HORNET else '221f1d' if STRIKE else '37331a' if EAGLE else '2a2119' if FULCRUM else '2b2f1b' if FLANKER else '1b1c1e' if VIPER else '484c45', .02, .84)
webbing = paint('Harness webbing', '62644f' if WARTHOG else '555a48' if HORNET else '3f4a36' if STRIKE or EAGLE or TOMCAT or FLANKER else '6f7257' if VIPER else '607c82', .04, .89)
alloy = paint('Seat castings', '86817a' if WARTHOG else '5b5f60' if STRIKE else '4a4e51' if EAGLE or TOMCAT or FLANKER else '5d6163' if VIPER else '9499a7', .33)
rim = paint('Machined edges', 'b4aea4' if WARTHOG else 'b9bfcc', .48, .34)
slate = paint('Seat frame', '5d5953' if WARTHOG else '3a3f46' if HORNET else '34383b' if STRIKE or EAGLE or TOMCAT or FLANKER else '3c4043' if VIPER else '616876', .31)
pad = paint('Headrest', '323436' if VIPER else '484f56', .02, .75)
dark = paint('Floor', '211f1d' if WARTHOG else '191b1d' if STRIKE or EAGLE or TOMCAT or FLANKER else '34383b' if VIPER else '1d2027', .04, .93)
black = paint('Black enamel', '13151a')
yellow = paint('Rescue red', 'b5182a', .06, .42) if FLANKER else paint('Rescue yellow', 'dd9a22' if VIPER else 'ffb91e', .12, .38)
green = paint('Oxygen green', '34452b' if FULCRUM else '414d33' if VIPER else '679237', .27, .39)
brass = paint('Valve', 'c5a779', .55, .28)
white = paint('Rescue stencil', 'fff8df', .01)
well = paint('Cockpit enamel', '848d95' if STRIKE else '34383c' if EAGLE else '34755f' if FULCRUM else '456f80' if FLANKER else '6f7e91', .10, .68) if HORNET or STRIKE or EAGLE or FLANKER else dark
steel = paint('Brushed steel', '8f979f', .5, .42) if HORNET else slate


def face(indices, color, smooth=False):
    faces.append(tuple(indices))
    surfaces.append((color, smooth))


def ring(points):
    start = len(vertices)
    vertices.extend(points)
    return list(range(start, len(vertices)))


def bridge(a, b, color, smooth=False):
    for i in range(len(a)):
        face([a[i-1], a[i], b[i], b[i-1]], color, smooth)


def rounded(points, r, steps=4):
    """Quadratic corners, including inside corners of the pan cutout."""
    path = list(map(Vector, points))
    result = []
    for i, p in enumerate(path):
        a, b = path[i-1]-p, path[(i+1) % len(path)]-p
        d = min(r, .49*a.length, .49*b.length)
        for j in range(steps+1):
            t = j/steps
            result.append(p + d*(a.normalized()*(1-t)**2 + b.normalized()*t*t))
    return result


def rect(x, y, w, h, r):
    p = [(x+u*w/2, y+v*h/2) for u, v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return rounded(p, r) if r else p


def plate(profile, point, depth, color, holes=()):
    """Extrude a flat pressing, with open through-holes rather than painted slots."""
    paths = [profile] + [path[::-1] for path in holes]
    caps = tessellate_polygon(paths)
    sides = []
    for d in (-depth/2, depth/2):
        section = [ring(point(x, y, d) for x, y in path) for path in paths]
        ids = sum(section, [])
        for tri in caps:
            face([ids[k] for k in tri], color)
        sides.append(section)
    for a, b in zip(*sides):
        bridge(a, b, color, True)


def box(x, y, z, w, h, depth, color, r=2, tilt=0):
    # Positive tilt sends the top of a pressing away from the pilot.
    plate(rect(0, 0, w, depth, r), lambda u,v,d: (x+u, y+d+v*tilt, z+v), h, color)


def rod(a, b, r, color, n=12):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()*r
    v = axis.normalized().cross(u)
    circle = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    start, end = [ring(Vector(p)+q for q in circle) for p in (a, b)]
    bridge(start, end, color, n > 6)
    face(start, color)
    face(end, color)


def pan(inset):
    x, w = 190-inset, 78+inset
    back, front, cut = -81+inset, 321-inset, 236-inset
    return rounded([(-x,back),(x,back),(x,front),(w,front),
                    (w,cut),(-w,cut),(-w,front),(-x,front)], 24)


# Upholstery layers turn under the rim, then rise into two concentric welts.
box(0, 82, -807, 370, 419, 204, dark, 20)
plate(pan(-5), lambda x,y,d: (x,y,-701+d), 38, slate)
last = None
for inset, z, color in [(11,-686,seam),(3,-683,seam),(0,-674,leather),
                        (0,-652,leather),(2,-646,leather),(5,-642,leather),
                        (7,-641,piping),(8,-642,seam),(9,-641,piping),
                        (10,-641,piping),(11,-642,seam),(13,-640,leather)]:
    path = ring((x,y,z) for x,y in pan(inset))
    if last:
        bridge(last, path, color, True)
    else:
        face(path, color)
    last = path
face(last, leather)

for s in (-1, 1):
    # Webbing folds over the front bolster and returns through a steel keeper.
    last = None
    for y,z,x in [(-42,-637,172),(110,-633,158),(269,-633,141),
                  (305,-628,137),(324,-637,136),(329,-656,136),(327,-680,136)]:
        path = ring((s*x+u,y,z+v) for u,v in [(-19,-2),(19,-2),(19,2),(-19,2)])
        if last:
            bridge(last,path,webbing,True)
        else:
            face(path,webbing)
        last = path
    face(last,webbing)
    plate(rect(0,0,54,24,5),lambda u,v,d:(s*137+u,306+v,-626+d),5,rim,
          [rect(0,0,42,13,3)])
    rod((s*137-23,306,-625),(s*137+23,306,-625),3,alloy)


def rail(z):
    return -185 - (z+225)*.32


def casting(x, y, z, w, h, depth, mat, radius=5):
    box(x, rail(z)+y, z, w, h, depth, mat, radius, -.32)


# Curved lower lumbar support and shorter upper pad. Ribs fade into a single
# padded bolster, with a tucked seam at both ends of each channel.
casting(0,-29,-265,338,59,852,slate,12)
for bottom, height, bow in [(-645,328,28),(-314,158,9)]:
    casting(0,9,bottom+height/2,322,24,height,leather,17)
    last = None
    for j in range(41):
        v = j/40
        f = min(v,1-v)
        z = bottom+height*v
        row = []
        for i in range(73):
            u = (i-36)/36
            edge = min((1-abs(u))*159, f*height)
            rib = (1-cos(u*tau*3.5))*2.2
            hem = min(1, max(0,(edge-19)/10))
            y = rail(z)+24+bow*sin(v*tau/2)+17*u*u
            y += 14*min(1,edge/10)**.45 + hem*(rib+6)
            x = u*(159-10*max(0,1-f*height/16)**2)
            row.append((x,y,z))
        # Return the hide around the sides to the seat frame. A closed
        # volume keeps its ribbed face outward after normal recalculation.
        ids = ring(row + [(row[k][0],rail(z)+12,z) for k in (-1,0)])
        if last:
            bridge(last,ids,leather,True)
        last = ids
        if j in (0,40):
            face(ids,leather)
        if j:
            for k in (0,-1):
                rod(previous[k], row[k], 2.1, piping, 6)
        previous = row
        if j in (0,40):
            for a,b in zip(row,row[1:]):
                rod(a,b,1.8,piping,6)

# Recessed headbox, cheek pads, twin pitot booms and launch rails.
casting(0,25,-105,348,103,92,alloy,16)
casting(0,15,37,206,113,219,alloy,10)
casting(0,56,145,214,78,14,rim)
for s in (-1,1):
    casting(s*161,-62,-272,28,66,850,alloy)
    casting(s*161,-93,-263,15,11,811,rim)
    casting(s*160,12,-360,8,90,553,alloy)
    casting(s*67,86,39,68,31,201,pad,6)
    casting(s*136,13,-23,60,78,84,pad)
    casting(s*164,3,7,10,89,145,alloy)
    plate([(s*94,145),(s*109,145),(s*192,84),(s*185,73),(s*94,112)],
          lambda x,z,d: (x,rail(z)+60+d,z), 34, alloy)
    x, y = s*190, rail(80)
    rod((x,y+30,80),(x,y+115,80),12,rim,24)
    rod((x,y+114,80),(x,y+116,80),10,black,24)

# Port emergency oxygen bottle with rounded shoulders and a retaining strap.
casting(-191,11,-139,48,76,77,alloy)
last = None
for z,r in [(-474,8),(-467,18),(-458,23),(-449,24),(-245,24),(-237,21),
            (-231,16),(-228,9),(-227,2)]:
    path = ring((-196+r*cos(a*tau/24),rail(z)+21+r*sin(a*tau/24),z) for a in range(24))
    if last:
        bridge(last,path,green,True)
    last = path
face(last,green)
for a,b,r,mat in [(-420,-382,26,alloy),(-488,-467,9,green),(-505,-486,7,brass)]:
    rod((-196,rail(a)+21,a),(-196,rail(b)+21,b),r,mat,24)
casting(-172,21,-401,23,48,37,alloy)
rod((-196,rail(-505)+6,-505),(-196,rail(-505)+44,-505),12,brass,24)

def side_handles():
    """Striped ejection handles on both edges of the seat pan."""
    for s in (-1,1):
        outer = rounded([(150,-650),(168,-520),(204,-488),(262,-488),(300,-522),(318,-650)],22)
        inner = rounded([(176,-640),(190,-532),(212,-512),(256,-512),(278,-534),(292,-640)],16)
        plate(outer,lambda y,z,d:(s*196+d,y,z),17,yellow,[inner])
        for x in (-9.2,9.2):
            for y,z in [(163,-590),(172,-540),(206,-499),(236,-500),(266,-499),(296,-545),(305,-600)]:
                plate([(y-6,z-7),(y+1,z-7),(y+8,z+7),(y+1,z+7)],lambda u,v,d:(s*196+x+d,u,v),.5,black)
        box(s*196,234,-655,34,190,40,slate)


def centre_loop():
    # Flat stock eject loop, its central web and painted pull legend.
    box(0,268,-687,44,69,57,slate,6)
    loop = [(-50,0),(-50,-61),(-14,-95),(-14,-80),(-38,-57),(-38,-14),
            (-7,-14),(-7,-92),(7,-92),(7,-14),(38,-14),(38,-57),(14,-80),
            (14,-95),(50,-61),(50,0)]
    plate(rounded(loop,10),lambda x,z,d:(x,274+d,z-570),24,yellow)
    for i in range(-4,5):
        x = i*9
        plate([(x-5,-11),(x-2,-11),(x+5,11),(x+2,11)],
              lambda u,v,d:(u,274+v,-569.9+d),.5,black)
    box(0,274,-569,78,14,1,black,0)
    font = bpy.data.curves.new('Pull tab', 'FONT')
    font.body = 'PULL TO EJECT'
    font.align_x = font.align_y = 'CENTER'
    font.resolution_u = 3
    font.offset = .022
    label = bpy.data.objects.new('Pull tab',font)
    bpy.context.collection.objects.link(label)
    bpy.context.view_layer.update()
    scale = 74/label.dimensions.x
    letters = label.to_mesh()
    text = ring((v.co.x*scale,274+v.co.y*scale,-568) for v in letters.vertices)
    for poly in letters.polygons:
        face([text[i] for i in poly.vertices],white)
    label.to_mesh_clear()
    bpy.data.objects.remove(label,do_unlink=True)


def round_loop():
    """Thick striped loop on two ribbed stalks at the front of the cushion."""
    base, top, lean = -690, -596, .20
    box(0,296,-700,92,74,40,slate,8)
    plate(rect(0,0,30,24,11),lambda x,y,d:(x,292+y,-679+d),5,rim,[rect(0,0,17,12,5)])
    last, count = None, 72
    for i in range(count+1):
        a = .42+i/count*(tau-.84)
        out = Vector((-sin(a),0,-cos(a)))
        middle = Vector((0,300+(top-base)*lean,top))+Vector((out.x*39,out.z*39*lean,out.z*39))
        path = ring(middle+(out*cos(b*tau/14)+Vector((0,1,0))*sin(b*tau/14))*10.5 for b in range(14))
        if last:
            bridge(last,path,(yellow,black)[i//6%2],True)
        else:
            face(path,black)
        last = path
    face(last,black)
    for s in (-1,1):
        a, b = Vector((s*20,296,base+4)), Vector((s*16.5,300+(top-36-base)*lean,top-36))
        rod(a,b,8,black,16)
        for i in range(9):
            p = a+(b-a)*(i+.5)/9
            rod(p-(b-a)/60,p+(b-a)/60,9.6,black,16)


def twin_loops():
    """Two red loops side by side between the legs, each with its white legend."""
    box(0,300,-694,150,62,44,slate,8)
    font = bpy.data.curves.new('Pull tab', 'FONT')
    font.body = 'ТЯНУТЬ ТОЛЬКО\nПРИ КАТАПУЛЬТИРОВАНИИ'
    font.align_x, font.align_y, font.resolution_u, font.offset = 'CENTER', 'CENTER', 3, .012
    label = bpy.data.objects.new('Pull tab',font)
    bpy.context.collection.objects.link(label)
    bpy.context.view_layer.update()
    scale = 58/label.dimensions.x
    letters = label.to_mesh()
    for s in (-1,1):
        lean = Vector((0,.18,1)).normalized()
        def at(x, up, out=0):
            return Vector((s*56+x,302,-672))+lean*up+Vector((0,-out,0))
        path = [(-20,-8),(-25,14),(-37,34),(-44,52),(-42,68),(-32,80),(-14,86),(14,86),(32,80),(42,68),(44,52),(37,34),(25,14),(20,-8)]
        last = None
        for i,(x,up) in enumerate(path):
            a, b = path[max(i-1,0)], path[min(i+1,len(path)-1)]
            way = Vector((b[0]-a[0],0,b[1]-a[1])).normalized()
            across = Vector((way.z,0,-way.x))
            section = ring(at(x,up)+across*(8.4*cos(j*tau/16))+Vector((0,6.6*sin(j*tau/16),0)) for j in range(16))
            if last:
                bridge(last,section,yellow,True)
            else:
                face(section,yellow)
            last = section
        face(last,yellow)
        # Flat web across the top of the loop carries the words.
        plate(rounded([(-36,58),(36,58),(34,82),(-34,82)],6),lambda x,up,d:at(x,up,d),7,yellow)
        text = ring(at(v.co.x*scale,70+v.co.y*scale,4.4) for v in letters.vertices)
        for poly in letters.polygons:
            face([text[i] for i in poly.vertices],white)
    label.to_mesh_clear()
    bpy.data.objects.remove(label,do_unlink=True)


twin_loops() if FLANKER else side_handles() if WARTHOG or STRIKE or EAGLE else round_loop() if HORNET or TOMCAT else centre_loop()

# Side guards and the two different safety handles.
for s in (-1,1):
    box(s*200,92,-697,11,478,116,alloy,3)
    plate(rounded([(106,-645),(154,-546),(201,-546),(268,-645)],12),
          lambda y,z,d: (s*200+d,y,z), 15, alloy,
          [rounded([(130,-633),(162,-561),(172,-561),(172,-633)],7),
           rounded([(185,-633),(185,-561),(195,-561),(243,-633)],7)])
    for y in (-83,66,184,294):
        rod((s*202,y,-670),(s*208,y,-670),6,rim,6)
if STATION in ('viper','hornet'):
    plate(rect(14,-612,131,65,11),lambda y,z,d:(206+d,y,z),18,yellow,
          [rect(y,-612,49,44,6) for y in (-16,44)])
    for y in range(-32,57,21):
        plate([(197,y),(215,y+11),(215,y+15),(197,y+4)],
              lambda x,y,d:(x,y,-579+d),.4,black)
    plate(rounded([(99,-626),(134,-537),(151,-537),(169,-595)],8),
          lambda y,z,d:(-203+d,y,z),25,yellow,
          [rounded([(111,-616),(138,-545),(146,-545),(161,-591)],4)])
    box(-203,123,-637,21,29,60,slate)
    for col in (-1,0,1):
        for j in range(7):
            x,z = -203+col*8, -550-j*9
            plate([(x-3.5,z),(x,z-4),(x+3.5,z),(x,z+4)],
                  lambda x,z,d:(x,99+(z+626)*35/89-.5+d,z),.4,black)

# Dark curved rear bulkhead and twin seven-blade ventilation grilles.
wall = [(-505,-918),(505,-918)] + [(505*cos(i*tau/64),-180+82*sin(i*tau/64))
                                   for i in range(33)]
plate(wall,lambda x,z,d:(x,-481+d,z),47,dark)
for s in (-1,1):
    x = s*360
    box(s*351,-440,-366,267,52,295,slate,7)
    box(x,-396,-321,210,47,146,alloy,6)
    box(x,-372,-321,203,5,138,black,4)
    for j in range(-3,4):
        box(x,-363,-321+j*19,202,20,4,rim,1)
    for u in (-1,1):
        for v in (-1,1):
            rod((x+u*95,-378,-321+v*67),(x+u*95,-368,-321+v*67),3,rim,6)

# Footwell; that of the F-14 comes with its consoles. Perforations are open all the way
# through the sloping pedals.
if not TOMCAT:
    span = 1160 if VIPER else 1020
    box(0,252,-922,span,1450,24,dark,0)
    box(0,972,-625,span,24,578,dark,0)
    box(0,865,-350,1020,212,24,dark,0)
    box(0,825,-845,141,136,127,well if HORNET or STRIKE or EAGLE or FLANKER else slate)
for s in () if TOMCAT else (-1,1):
    low = 50 if EAGLE or FLANKER else 0 # Below the sill of its canopy frame.
    if not VIPER: # Its canopy sills bring the walls.
        box(s*502,244,-623-low/2,20,1440,580-low,well,0)
    x = s*140
    if not FLANKER: # Its floor comes with the consoles.
        box(x,641,-907,145,419,7,well if HORNET or STRIKE or EAGLE else slate)
        box(x,641,-902,123,397,5,dark)
    rod((s*47,834,-812),(s*205,834,-812),13,slate,24)
    rod((s*204,834,-812),(s*209,834,-812),8,rim,6)
    box(x,847,-829,104,61,9,alloy)
    for u in (-1,1):
        rod((x+u*44,834,-812),(x+u*44,917,-886),8,slate)
    if HORNET:
        # Plain steel pedals with three round holes across the top and a turned edge.
        holes = [rounded([(u+15*cos(k*tau/8),38+15*sin(k*tau/8)) for k in range(8)],8) for u in (-40,0,40)]
        plate(rect(0,0,132,150,10),lambda u,v,d:(x+u,860+.37*v+d,-742+v),9,steel,holes)
        for v in (-52,-36,-20):
            rod((x-54,860+.37*v-7,-742+v),(x+54,860+.37*v-7,-742+v),3,rim,8)
        rod((x-62,834,-810),(x+62,834,-810),11,alloy,24)
        continue
    holes = [rect(u,v,w,h,4) for u in (-30,30) for v,w,h in [(57,49,28),(14,49,33)]]
    holes.extend(rect(s*u,-36,25,30,4) for u in (11,43))
    plate(rect(0,0,127,157,14),lambda u,v,d:(x+u,860+.37*v+d,-742+v),19,slate,holes)
    rod((x-62,834,-810),(x+62,834,-810),11,alloy,24)

bpy.ops.object.select_all(action='DESELECT')
mesh = bpy.data.meshes.new('Falcon seat')
mesh.from_pydata([(x*.001,y*.001,z*.001) for x,y,z in vertices], [], faces)
for mat in palette:
    mesh.materials.append(mat)
for poly,(mat,smooth) in zip(mesh.polygons,surfaces):
    poly.material_index = mat
    poly.use_smooth = smooth
assert not mesh.validate(), 'Invalid geometry'
obj = bpy.data.objects.new('Falcon seat',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
# Unlike the solid castings the flat stencil has no intrinsic outside.
for poly in mesh.polygons:
    if poly.material_index == white and (poly.normal.y > 0 if FLANKER else poly.normal.z < 0):
        poly.flip()
mesh.update()
bake(mesh, 'seat', STATION.capitalize())
if FULCRUM or VIPER:
    from light_map import unwrap
    obj.select_set(False)
    unwrap(mesh)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
target = Path(__file__).with_name(STATION+'_seat.glb')
result = bpy.ops.export_scene.gltf(filepath=str(target),
    export_format='GLB', use_selection=True, export_yup=True)
assert 'FINISHED' in result

"""Generate the original arcade cockpit. Run in an empty background Blender."""
import bpy
from math import cos, sin, tau
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process.")

vertices, faces, surfaces, palette = [], [], [], []
atlas = {}


def paint(name, hex_rgb, metal=.16, rough=.53, light=.06):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgb = tuple((c/255)**2.2 for c in bytes.fromhex(hex_rgb)) + (1,)
    inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
    inputs['Base Color'].default_value = inputs['Emission Color'].default_value = rgb
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    inputs['Emission Strength'].default_value = light
    palette.append(mat)
    return len(palette)-1


carbon = paint('Carbon', '151c26')
slate = paint('Ceramic', '384451')
steel = paint('Chamfer', '94a1aa', .72, .29)
rubber = paint('Seals', '090f17', .04, .8)
bronze = paint('Copper', 'ba8850', .61, .32)
amber = paint('Caution', 'ff9d24', light=.36)
mint = paint('Signal', '76ffce', light=1.5)
display = paint('Instruments', 'ffffff')
leather = paint('Indigo leather', '243043', .04, .81)
thread = paint('Waxed linen', 'bea879', .04, .72)
alloy = paint('Black nickel', '556777', .84, .24)
cerulean = paint('Ice blue', '77caff', .42, .24, .45)


def loft(a, b, color, smooth=False):
    first, n = len(vertices), len(a)
    vertices.extend(a)
    vertices.extend(b)
    for i in range(n):
        p, q = first+i, first+(i+1) % n
        faces.append((p, q, q+n, p+n))
        surfaces.append((color, smooth))
    faces.extend((tuple(reversed(range(first, first+n))), tuple(range(first+n, first+2*n))))
    surfaces.extend([(color, False)]*2)


def slab(profile, z, depth, color):
    loft(*[[(x,y,d) for x,y in profile] for d in (z-depth, z)], color)


def box(x, y, z, w, h, depth, color, bevel=0):
    a,b = w/2,h/2
    pts = [(-a,-b),(a,-b),(a,b),(-a,b)]
    if bevel:
        r = bevel
        pts = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    slab([(x+u,y+v) for u,v in pts], z, depth, color)


def rod(a, b, r, color, n=10):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()*r
    v = axis.normalized().cross(u)
    ring = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft(*[[Vector(end)+p for p in ring] for end in (a,b)], color, n>6)


def knob(x, y, z, r, color):
    rod((x,y,z-.012), (x,y,z), r, color, 64 if r>.04 else 12)


def screen(x, y, z, cx, cy, w, h):
    # One atlas from panel.gd; each instrument has a separate physical face.
    ids = []
    for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        ids.append(len(vertices))
        vertices.append((x+u*w*.00042,y+v*h*.00042,z))
        atlas[ids[-1]] = ((512+cx+u*w/2)/1024,(-cy+v*h/2)/268)
    faces.append(tuple(ids))
    surfaces.append((display,False))


# Two-level coaming, overhanging sun hood and padded lip.
for s in (-1,1):
    for inset, z, mat in [(0,-.669,slate),(.008,-.647,carbon)]:
        slab([(s*x,y-inset) for x,y in [(0,-.16),(.101,-.16),(.137,-.196),
              (.265,-.213),(.305,-.238),(.433,-.258),(.476,-.32),(.476,-.68),(0,-.68)]],
             z, .054, mat)
    crest = [(0,-.16),(.101,-.16),(.137,-.196),(.265,-.213),(.305,-.238),(.433,-.258),(.476,-.32)]
    for a,b in zip(crest,crest[1:]):
        for d,r,mat in [(-.642,.01,rubber),(-.639,.006,slate),(-.633,.0018,steel)]:
            rod((s*a[0],a[1],d),(s*b[0],b[1],d),r,mat)
    for i in range(10):
        box(s*(.143+i*.011),-.213-i*.00135,-.645,.005,.014,.006,rubber,.002)
    box(s*.355,-.325,-.638,.147,.13,.021,slate,.012)
    box(s*.355,-.325,-.632,.135,.118,.007,rubber,.009)
    screen(s*.355,-.325,-.626,s*430,-74,148,125)
    for i in range(6):
        x = s*(.301+i*.021)
        box(x,-.398,-.632,.017,.013,.024,slate,.003)
        box(x,-.396,-.631,.009,.002,.001,mint if i==1 else steel)
    for i in range(3):
        knob(s*.448,-.316-i*.036,-.641,.014,steel)
        knob(s*.448,-.316-i*.036,-.627,.012,carbon)
        box(s*.448,-.309-i*.036,-.626,.002,.008,.003,amber)

box(0,-.194,-.637,.199,.055,.021,rubber,.005)
screen(0,-.194,-.63,0,-234,226,52)

for s in (-1,0,1):
    x,y = s*.186,-.307
    box(x,y,-.643,.181,.18,.018,slate,.024)
    for u in (-1,1):
        for v in (-1,1):
            knob(x+.075*u,y+.067*v,-.641,.0045,steel)
            rod((x+.073*u,y+.065*v,-.64),(x+.077*u,y+.069*v,-.64),.0008,carbon)
    for z,r,mat in [(-.639,.086,rubber),(-.634,.084,steel),(-.63,.082,carbon)]:
        knob(x,y,z,r,mat)
    screen(x,y,-.625,s*240,-106,190,196)
    # Machined rings with an inset minute track, outside the live atlas.
    for i in range(60):
        a = tau*i/60
        dx,dy = cos(a),sin(a)
        p = x+.084*dx,y+.084*dy,-.623
        q = x+.084*cos(a+tau/60),y+.084*sin(a+tau/60),-.623
        rod(p,q,.0026,alloy,6)
        r = .079 if i%5 == 0 else .082
        rod((x+r*dx,y+r*dy,-.620),(x+.085*dx,y+.085*dy,-.620),
            .00085,cerulean if i%5 == 0 else steel,5)

# Lower console, side trays, rails and the forward bow visible when looking up.
box(0,-.55,-.606,.86,.265,.12,slate,.04)
for s in (-1,1):
    # Quilted brows and fine double stitching catch the side light.
    a = (s*.14,-.207,-.635)
    b = (s*.268,-.223,-.635)
    rod(a,b,.011,leather,12)
    for i in range(16):
        for offset in (-.003,.003):
            x,y = s*(.142+.0078*i),-.207-.00097*i+offset
            rod((x,y,-.624),(x+.004*s,y-.0005,-.624),.00062,thread,5)
    # Recessed circular air grilles and a brushed surround.
    x,y = .516*s,-.257
    box(x,y,-.664,.101,.092,.032,leather,.019)
    knob(x,y,-.652,.04,steel)
    knob(x,y,-.646,.037,alloy)
    knob(x,y,-.64,.033,rubber)
    for i in range(-4,5):
        dx = (.032**2-(i*.007)**2)**.5
        rod((x-dx,y+i*.007,-.636),(x+dx,y+i*.007,-.636),.0017,slate,6)
    for side in (-1,1):
        knob(x+.044*side,y-.03,-.659,.003,bronze)
    rod((x,-.21,-.677),(s*.575,-.204,-.53),.011,alloy)
    for i in range(7):
        x = s*(.031+i*.055)
        box(x,-.468,-.599,.049,.075,.016,carbon,.004)
        box(x,-.447,-.598,.031,.006,.003,mint if i%3==0 else bronze)
        knob(x,-.479,-.584,.017,steel)
        knob(x,-.479,-.579,.015,rubber)
        box(x,-.47,-.578,.003,.009,.002,amber)
    box(s*.5,-.563,.32,.23,.33,.978,carbon,.025)
    box(s*.5,-.39,.32,.195,.019,.968,slate,.007)
    for i in range(11):
        z = -.52+i*.06
        rod((s*.48,-.391,z),(s*.48,-.379,z),.023,rubber)
        rod((s*.48,-.381,z),(s*.48,-.365,z),.018,steel)
        box(s*.48,-.361,z+.006,.032,.01,.012,amber if i%4==0 else carbon)
    box(s*.51,-.387,-.65,.18,.19,.076,carbon,.016)
    for i in range(7):
        box(s*.512,-.315-i*.009,-.647,.063,.005,.006,slate,.002)
    box(s*.59,-.34,.31,.053,.255,.96,slate,.015)
    for x,y,r,mat in [(.577,-.202,.023,rubber),(.57,-.216,.017,slate),(.571,-.21,.012,steel)]:
        rod((s*x,y,.36),(s*x,y,-.647),r,mat)
    for i in range(6):
        z = -.474+i*.029
        rod((s*.552,-.19,z),(s*.587,-.19,z+.019),.008,amber)
    def bow(t, r, z):
        return s*(.575+r)*cos(t),-.204+(.66+r)*sin(t),z-.149*sin(t)
    for i in range(32):
        a,b = i*tau/128,(i+1)*tau/128
        for r,z,w,mat in [(0,-.475,.018,carbon),(-.014,-.469,.006,rubber),
                          (.014,-.47,.006,steel),(0,-.456,.004,bronze)]:
            rod(bow(a,r,z),bow(b,r,z),w,mat)
        if i%3 == 1:
            rod(bow(a,0,-.46),bow(a,0,-.45),.006,steel,6)
    rod((s*.574,-.208,.19),(s*.574,.35,.19),.022,carbon)
box(0,-.71,.32,1.08,.1,1.0,carbon)
rod((0,-.71,-.34),(0,-.45,-.26),.023,slate)
rod((0,-.56,-.305),(0,-.447,-.26),.038,rubber)
box(0,-.439,-.224,.095,.073,.075,slate,.015)
knob(-.02,-.422,-.218,.014,rubber)
knob(.019,-.422,-.218,.01,amber)

bpy.ops.object.select_all(action='DESELECT')
mesh = bpy.data.meshes.new('Binnacle')
mesh.from_pydata([(x,-z,y) for x,y,z in vertices], [], faces)
for mat in palette:
    mesh.materials.append(mat)
for face,(mat,smooth) in zip(mesh.polygons,surfaces):
    face.material_index = mat
    face.use_smooth = smooth
assert not mesh.validate(), 'Invalid geometry'
obj = bpy.data.objects.new('Binnacle',mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
uv = mesh.uv_layers.new(name='Atlas')
for i,loop in enumerate(mesh.loops):
    uv.data[i].uv = atlas.get(loop.vertex_index,(0,0))
result = bpy.ops.export_scene.gltf(filepath='models/interior/binnacle.glb',
    export_format='GLB', use_selection=True, export_yup=True)
assert 'FINISHED' in result

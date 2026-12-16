"""Generate original airport art in an empty Blender session via Blender MCP."""
import bpy
import math
from math import sin, cos, pi

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a fresh background session")
verts, faces, finishes = [], [], []
colors = ["c4cbd0","375266","e2e2df","747f88","2d3740","008999","eb7151","273950","a2aab2","ebbf68"]
mats = []
for i, color in enumerate(colors):
    mat = bpy.data.materials.new("SFO " + color)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF").inputs
    shader["Base Color"].default_value = tuple((c/255)**2.2 for c in bytes.fromhex(color)) + (1,)
    shader["Metallic"].default_value = 0.43 if i in (0,1,3) else 0.08
    shader["Roughness"].default_value = 0.18 if i==1 else 0.56
    mats.append(mat)


def solid(rings, material):
    size = len(rings[0])
    start = len(verts)
    for k, ring in enumerate(rings):
        offset = len(verts)
        verts.extend((x,-z,y) for x,y,z in ring)
        if k:
            for j in range(size):
                a, b = offset+j, offset+(j+1)%size
                faces.append((a-size,b-size,b,a))
    faces.extend((tuple(reversed(range(start,start+size))), tuple(range(offset,offset+size))))
    finishes.extend([material] * ((len(rings)-1)*size + 2))


def box(x,z,y,w,d,h,angle,paint):
    solid([[(x+i*w*cos(angle)-j*d*sin(angle),y+k*h,z+i*w*sin(angle)+j*d*cos(angle))
            for i,j in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]] for k in (-.5,.5)], paint)


def column(x,z,y,r,t,h,m,n=16):
    solid([[(x+s*cos(i*2*pi/n),b,z-s*sin(i*2*pi/n)) for i in range(n)]
           for s,b in ((r,y),(t,y+h))],m)


def export(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in mats:
        mesh.materials.append(m)
    for poly, index in zip(mesh.polygons,finishes):
        poly.material_index = index
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=bpy.path.abspath("//scenery/airport/"+name+".glb"),
                              use_selection=True,export_format="GLB",export_yup=True)
    verts.clear()
    faces.clear()
    finishes.clear()


# Plan traced in the bundled 800-unit square aerial reference.
def apron(u,v):
    return 6035.21+u*7.2457,18998.73+v*7.2457


def concourse(a,b,width,h,gates):
    x,z = apron(*a)
    u,v = apron(*b)
    angle = math.atan2(v-z,u-x)
    length = math.hypot(u-x,v-z)
    def part(f,k,y,w,d,r,paint):
        box(x+(u-x)*f-k*sin(angle),z+(v-z)*f+k*cos(angle),y,w,d,r,angle,paint)
    part(.5,0,h*.5,length,width,h,3)
    part(.5,0,h*.73,length+1,width+1,h*.34,1)
    part(.5,0,h,length+5,width+6,3,2)
    part(.5,0,h+2,length-7,width*.22,2,8)
    for i in range(int(length/12)):
        part((i+.5)*12/length,0,h*.74,.52,width+2,h*.41,0)
        part((i+.5)*12/length,0,h+1.65,.43,width+4,.4,8)
    for i in range(gates):
        f = (i+.5)/gates
        for sign in (-1,1):
            part(f,sign*(width/2+12),7,4,26,4,0)
            part(f,sign*(width/2+25),6,7,6,6,1)
        part(f,width*.25,h+2.6,8,6,3,3)


for i in range(12):
    def hub(a):
        return 284 + 37*cos(a),500 + 37*sin(a)
    concourse(hub(i*pi/6),hub((i+1)*pi/6),57,21,0)
column(*apron(284,500),0,146,146,12,3,32)
for a,b,w in [((275,461),(294,416),43),((248,489),(193,460),41),((261,526),(232,579),54),
              ((303,532),(279,590),55),((311,520),(337,533),38),((316,481),(348,469),45),
              ((250,523),(308,553),64)]:
    concourse(a,b,w,15,round(math.dist(a,b)/7))
for u,v,angle in [(158,202,-.44),(208,183,-.4),(265,166,-.25),(143,256,-.42),
                  (177,403,.49),(396,344,.49),(164,368,.49),(170,229,-.42)]:
    x,z = apron(u,v)
    box(x,z,12,156,115,31,angle,3)
    box(x,z,28,160,119,3,angle,2)
    for j in range(-4,5):
        box(x+15*j*cos(angle),z+15*j*sin(angle),30,4,110,1.4,angle,8)
x,z = apron(276,448)
for y,r,t,h,m in [(0,13,6,48,2),(48,6,11,12,2),(60,12,16,6,1),(66,17,17,2,0),(68,5,4,4,3),(72,.6,.35,9,0)]:
    column(x,z,y,r,t,h,m)
export("terminal")

# Small fictional civil twin, local nose -Z.
def tube(x,y,rows,paint):
    solid([[(x+r*cos(a*pi/10),y+r*sin(a*pi/10),z) for a in range(20)] for z,r in rows],paint)


tube(0,0,[(-18,.12),(-17,1.03),(-15,1.85),(-12,2),(9,2),(14,1.35),(18,.45)],2)
tube(0,0,[(-16.65,1.29),(-15.8,1.61)],1)
for s in [-1,1]:
    for j in range(31):
        box(s*1.976,-11+j*.63,.36,.09,.28,.4,0,1)
    for span,z,y,w in [(17,6,-.6,6),(6,16,.55,2.4)]:
        solid([[(s*x,y+k,z+t) for k,t in [(-.2,-b),(.27,-b),(.2,b),(-.18,b)]]
               for x,y,b,z in [(1,y,w,z-w*.9),(span,y+1,w*.15,z)]],0)
    tube(s*6,-1.7,[(-4,.92),(-3.6,1.14),(.32,.82)],5)
    tube(s*6,-1.7,[(-4.05,.8),(-4,.8)],4)
    for x,z in [(3,2),(.26,-13)]:
        column(s*x,z,-3.1,.13,.13,2.6,3)
        box(s*x,z,-3.15,.42,.88,.84,0,4)
solid([[(x,y,z+t) for x,t in [(-.3,-b),(-.3,b),(.3,b),(.3,-b)]]
       for y,z,b in [(1,13,4),(7,17,1.4)]],5)
export("commuter")

"""Generate original airport art in an empty Blender session via Blender MCP."""
import bpy
import math
import runpy
from math import sin, cos, pi
from pathlib import Path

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


def piece(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in mats:
        mesh.materials.append(m)
    for poly, index in zip(mesh.polygons,finishes):
        poly.material_index = index
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    verts.clear()
    faces.clear()
    finishes.clear()
    return obj


def export(name, parts=None):
    if parts is None:
        parts = [piece(name)]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.export_scene.gltf(filepath=bpy.path.abspath("//scenery/airport/"+name+".glb"),
                              use_selection=True,export_format="GLB",export_yup=True)


# Plan traced in the bundled 800-unit square aerial reference.
def apron(u,v):
    return 6035.21+u*7.2457,18998.73+v*7.2457


# Only the two operating concourses have transparent lounge walls.
glass = mats[1].copy()
glass.name = "Tinted curtain wall"
glass.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.32
mats.append(glass)
active_gates = {(275,461): (-1,2,5), (248,489): (1,3,7)}


terminal = []
exec(Path("scenery/airport/sfo_terminal.py").read_text())


def concourse(a,b,width,h,gates):
    x,z = apron(*a)
    u,v = apron(*b)
    angle = math.atan2(v-z,u-x)
    length = math.hypot(u-x,v-z)
    def part(f,k,y,w,d,r,paint):
        box(x+(u-x)*f-k*sin(angle),z+(v-z)*f+k*cos(angle),y,w,d,r,angle,paint)
    if a in active_gates:
        part(.5,0,2.4,length,width,4.8,3)
        part(.5,0,4.8,length+1,width+1,.32,8)
        for side in (-1, 1):
            part(.5,side*width*.5,9.3,length,.12,8.8,10)
            part(.5,side*width*.5,11.4,length,.45,.32,0)
        part(1,0,9,.5,width,9,1)
    else:
        part(.5,0,h*.5,length,width,h,3)
        part(.5,0,h*.73,length+1,width+1,h*.34,1)
    part(.5,0,h,length+5,width+6,3,roof)
    part(.5,0,h+2,length-7,width*.27,2,8)
    for side in (-1, 1):
        part(.5,side*(width*.5+2),h-.96,length+4,2,.48,5)
    for i in range(int(length/12)):
        if a in active_gates:
            for side in (-1,1):
                part((i+.5)*12/length,side*width*.5,9.3,.52,1.1,9,0)
        else:
            part((i+.5)*12/length,0,h*.74,.52,width+2,h*.41,0)
        f = (i+.5)*12/length
        part(f,0,h+1.65,.43,width+4,.4,8)
        if i < int(length/12)-1:
            part(f,0,h+3,8.5,width*.22,.6,sky if i%5 else 4)
        for side in (-1,1):
            if i%3:
                part(f,side*(width*.5+.35),12.4,10,.62,.65,lamp)
    for i in range(gates):
        f = (i+.5)/gates
        for sign in (-1,1):
            if a in active_gates and sign == active_gates[a][0] and i in active_gates[a][1:]:
                # Stand axes and painted wing-clearance corners.
                axis = f + 4*sign/length
                part(axis,sign*(width/2+68),.05,.34,90,.06,9)
                for k in (-19,19):
                    part(axis+k/length,sign*(width/2+40.105),.05,.42,39.79,.06,2)
                    part(axis+k*.87/length,sign*(width/2+20),.05,5,.42,.06,2)
                continue
            # Inner bays terminate in the common lobby, not on the apron.
            if i == 0 or (a == (303,532) and i < 3):
                continue
            part(f,sign*(width/2+12),7,4,26,3.8,0)
            part(f,sign*(width/2+25),6,7,6,6,1)
            part(f,sign*(width/2+25),1.6,2,2,3.2,3)
            part(f,sign*(width/2+25),9,7.2,6.2,.3,2)
            part(f,sign*(width/2+12),7,4.1,22,1.3,1)
            part(f,sign*(width/2+28),7.8,5,.3,.43,lamp)
            for k in range(3,22,4):
                part(f,sign*(width/2+k),7,4.24,.2,4.15,8)
        part(f,width*.28,h+2.6,8,6,3,3)
        part(f,width*.28,h+4.1,6,4,.4,4)


for a,b,w in [((275,461),(294,416),43),((248,489),(193,460),41),((261,526),(232,579),54),
              ((303,532),(279,590),55),((311,520),(337,533),38),((316,481),(348,469),45)]:
    concourse(a,b,w,15,round(math.dist(a,b)/7))
terminal.append(piece("Piers"))

hangars = [(158,202,-.44),(208,183,-.4),(265,166,-.25),(143,256,-.42),
                  (177,403,.49),(396,344,.49),(164,368,.49),(170,229,-.42)]
for u,v,angle in hangars:
    x,z = apron(u,v)
    def wall(dx,dz,y,w,d,h,paint):
        box(x+dx*cos(angle)-dz*sin(angle),z+dx*sin(angle)+dz*cos(angle),y,w,d,h,angle,paint)
    wall(0,0,.1,156,115,.4,8)
    wall(0,-56,12,156,3,31,3)
    wall(0,56,25,156,2,4,0)
    for sign in (-1,1):
        wall(77*sign,0,12,2,115,30.6,3)
        wall(61*sign,56,11.5,34,2,23,8)
        wall(61*sign,57,15,34,1,3,1)
        for j in range(5):
            wall((45+7*j)*sign,57.5,11.5,.4,.7,23,2)
            wall(sign*78,20*j-40,13,1.8,1.7,27,0)
            wall(sign*78,20*j-40,19,1,18,3.7,1)
            wall(sign*78,20*j-38,19,1.4,11,1.2,lamp)
    wall(0,57,25,156,1.3,2,5)
    wall(0,58,26,91,5,.44,0)
    wall(0,58,24.7,86,.5,.5,lamp)
    wall(0,0,28,160,119,3,roof)
    for j in range(-4,5):
        box(x+15*j*cos(angle),z+15*j*sin(angle),30,4,110,1.4,angle,8)
        wall(15*j,0,30.85,3.5,91,.58,sky)
        wall(15*j,-50,31,5,6,2,3)
        wall(15*j,-50,32,4,4,.4,4)
        for k in range(-2,3):
            wall(15*j,19*k,31.12,4,.55,.44,2)
terminal.append(piece("Hangars"))
export("terminal",terminal)
del mats[11:]  # The shared kit keeps its original material slots.

# Shared apron kit. Large interiors are culled separately from the shells.
kit = []
for a,b in [((275,461),(294,416)), ((248,489),(193,460))]:
    x,z = apron(*a)
    u,v = apron(*b)
    angle = math.atan2(v-z,u-x)
    def lounge(dx,dz,y,w,d,h,paint):
        box(x+dx*cos(angle)-dz*sin(angle),z+dx*sin(angle)+dz*cos(angle),y,w,d,h,angle,paint)
    for i in range(8, int(math.hypot(u-x,v-z))-18, 24):
        for side in [-1,1]:
            lounge(i,side*7,9,.8,.8,9,0)
            lounge(i,side*11,12.9,18,.75,.22,2)
            lounge(i,side*14,6,6,1.3,2,3)  # check-in island
            lounge(i,side*14,7,6.3,1.6,.2,9)
            lounge(i,side*14,10,6,.25,2.3,7)
            for line in range(3):
                lounge(i-.55,side*14,10.48-.48*line,3.6,.3,.13,2)
                lounge(i+1.98,side*14,10.48-.48*line,.85,.3,.27,5 if line else 9)
            # Flight boards hang from twin brackets. A monitor and a
            # small queue of carry-ons break up each boarding counter.
            for k in (-2,2):
                lounge(i+k,side*14,12.4,.09,.09,2.7,3)
            lounge(i+1,side*14,7.5,1,.25,.68,1)
            for bag in range(3):
                lounge(i-2+bag,side*16,5.38,.55,.44,.85,(6,7,9)[bag])
                lounge(i-2+bag,side*16,5.96,.07,.07,.45,3)
            for row in [9,15]:
                lounge(i+12,side*row,5.3,9,.6,.7,4)
                for seat in range(-4,5):
                    lounge(i+12+seat,side*row,5.8,.87,1.4,.28,7)
                    lounge(i+12+seat,side*row,6.4,.87,.27,1.2,5)
kit.append(piece("Lounges"))

for u,v,angle in hangars:
    x,z = apron(u,v)
    for j in range(-4,5):
        wall(j*16,0,25,1.4,110,2,4)
        wall(j*16,0,23.8,.7,75,.35,2)
        wall(j*16,-49,3,12,5,6,7)
        wall(j*16,-49,6,12,6,.32,9)
    for sign in (-1,1):
        for j in range(-2,3):
            wall(sign*71,20*j,12,2,1.5,25,0)
            wall(sign*65,20*j,4,7,12,8,3)
            wall(sign*65,20*j,8,7.3,12.3,.5,6)
        wall(sign*39,0,.34,.42,110,.06,9)
        wall(sign*34,0,19,3,105,2,9)
    wall(0,-14,18,80,3,2,9)  # overhead maintenance crane
    wall(0,-14,14,.32,.32,8,4)
    for dx in (-38,38):
        wall(dx,-14,17,3.6,4,3.4,6)
        for z_offset in (-24,18):
            wall(dx,z_offset,1.4,4,3,2.1,6)
            for drawer in range(4):
                wall(dx,z_offset+1.54,.8+.43*drawer,3.5,.12,.1,2)
            wall(dx,z_offset,2.54,4.2,3.2,.18,4)
kit.append(piece("Workshops"))


def wheels(width,length,radius):
    for side in (-1,1):
        for z in (-length/2,length/2):
            for x,r,paint in [(width/2,radius,4),(width/2+.11,radius*.46,8)]:
                solid([[(side*x+offset,radius+r*cos(j*pi/6),z+r*sin(j*pi/6))
                        for j in range(12)] for offset in (-.11,.11)],paint)


for truck in (False,True):
    length = 6.7 if truck else 3.2
    width = 2.4 if truck else 1.8
    wheels(width,length*.66,.41 if truck else .31)
    box(0,0,.7,width,length,.56,0,9)
    box(0,1.1,1.72 if truck else 1.02,width,length-2,1.9 if truck else .7,0,2)
    box(0,-length*.5+1,1.32,width,2,.81,0,2)
    box(0,-length*.5+1,2,width*.9,1.8,.85,0,1)
    box(0,-length*.5+1,2.48,width,2,.13,0,2)
    column(0,-length*.5+1,2.56,.14,.12,.19,6,8)
    for side in (-1,1):
        box(side*width*.35,-length*.5,.92,.3,.14,.25,0,2)
        box(side*width*.5,1.1,1.1,.07,length-2,.35,0,5)
    kit.append(piece("Service" if truck else "Tug"))

wheels(1.46,1.72,.23)
box(0,0,.52,1.6,2.6,.32,0,8)
box(0,-1.7,.45,.16,1.3,.15,0,4)
for j in range(3):
    for side in (-1,1):
        box(side*.4,(j-1)*.75,.97,.74,.68,.59,.09*j,(6,7,5)[(j+side)%3])
        box(side*.78,(j-1)*1.2,1.15,.06,.06,1.45,0,3)
box(0,0,1.89,1.7,2.65,.16,0,0)
kit.append(piece("Cart"))

# The outer sleeve and cab slide along the inner walkway's local +Z.
for outer in (False, True):
    w = 3.65 if outer else 3.34
    box(0,0,0,w,15,3.55 if outer else 3.3,0,0)
    box(0,0,.4,w+.06,14.8,1.15,0,1)
    for j in range(-7,8,2):
        box(0,j,0,w+.12,.14,3.65,0,2)
    kit.append(piece("Sleeve" if outer else "Walkway"))
box(0,0,0,4.1,4.8,3.9,0,2)
box(0,0,.48,4.15,4.9,1.18,0,1)
box(1.98,0,0,.56,3,3.8,0,4)
box(0,0,-2.61,1.1,1.3,2.7,0,3)
for side in (-1,1):
    box(side*.74,0,-4.05,.44,1.3,.94,0,4)
kit.append(piece("Cab"))
export("apron/kit",kit)

# The shared aircraft builder starts a fresh scene, so run it last.
runpy.run_path(str(Path(__file__).parent / "apron/airliner.py"),
               init_globals={"BUILD_COMMUTER": True})

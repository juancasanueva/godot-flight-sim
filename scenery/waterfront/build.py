"""Original harbor miniatures, with coordinates in east/south/elevation metres."""
from math import cos, sin, tau, atan2, hypot
from random import Random
import json
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process")
bpy.ops.object.select_all(action="DESELECT")
rng = Random(53)
vertices, faces, colors, solids = [], [], [], []
sand, cream, iron, slate, sea = "b69d79", "eee0c1", "27333a", "566369", "59887f"
gray, white, glass, red, lamp = "a39d91", "eef3eb", "243847", "bd3826", "fff0bb"
steel, shade = "a6b0ad", "738183"


def frame(x, y, angle):
    global origin, u, v
    origin = Vector((x, y, 0))
    u = Vector((cos(angle), sin(angle), 0))
    v = Vector((-sin(angle), cos(angle), 0))


def world(x, y, z):
    return origin + u*x + v*y + Vector((0, 0, z))


def loft(rows, paint):
    start, n = len(vertices), len(rows[0])
    color = tuple((c/255)**2.2 for c in bytes.fromhex(paint)) + (0.0 if paint == lamp else 1.0,)
    for row in rows:
        vertices.extend(world(*p) for p in row)
        colors.extend([color]*n)
    for j in range(n):
        a, b = start+j, start+(j+1)%n
        faces.append((a, b, b+n, a+n))
    faces.extend([tuple(reversed(range(start, start+n))), tuple(range(start+n, start+2*n))])


def box(x, y, z, w, d, h, paint, top=1, solid=False, flow=0):
    loft([[(x+i*w*s/2, y+j*d*s/2, z+k*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
          for k,s in [(-1,1),(1,top)]], paint)
    if solid:
        solids.append([*world(x,y,z), w,d,h,atan2(u.y,u.x),flow])


def beam(a, b, r, paint, sides=4, tip=1):
    axis = (Vector(b)-Vector(a)).normalized()
    p = axis.orthogonal().normalized()*r
    q = axis.cross(p)
    ring = [p*cos(tau*i/sides) + q*sin(tau*i/sides) for i in range(sides)]
    loft([[Vector(c)+t*s for t in ring] for c,s in [(a,1),(b,tip)]], paint)


def finish(name):
    mesh = bpy.data.meshes.new(name)
    center = sum(vertices, Vector()) / len(vertices)
    # Reflecting south to Blender north reverses winding.
    mesh.from_pydata([(x,-y,z) for x,y,z in (p-center for p in vertices)], [], [face[::-1] for face in faces])
    assert not mesh.validate(), name
    color = mesh.color_attributes.new(name="Finish", type="FLOAT_COLOR", domain="POINT")
    color.data.foreach_set("color", [c for rgba in colors for c in rgba])
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center.x, -center.y, center.z
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    if solids:
        obj["solids"] = json.dumps([[round(c,4) for c in row] for row in solids])
    bpy.context.view_layer.objects.active = obj
    print(name, len(vertices), "vertices")
    for data in vertices, faces, colors, solids:
        data.clear()


def deck(length, y, level, width):
    box(length/2,y,level-2,length+.4,width,4,shade,solid=True,flow=-1 if y<=0 else 1)
    box(length/2,y,level,length+.3,width-1,.24,"474747")
    for edge in (-1,1):
        box(length/2,y+edge*(width/2-.4),level+.4,length,.8,1.4,steel)
    for x in range(4,int(length),12):
        for lane in (-1,0,1):
            box(x,y+lane*4,level+.16,5,.23,.09,cream)


def west():
    frame(7740,3700,-.863)
    length = 3290
    deck(length,0,72,29)
    box(length/2,0,60,length,28,2,shade,solid=True)
    for y in (-14,14):
        for i in range(235):
            beam((i*14,y,61),((i+1)*14,y,69),.65,steel)
            beam((i*14,y,69),((i+1)*14,y,61),.65,steel)
            box(i*14,y,65,1,1,10,shade)
    for x in (85,251,1700,3170):
        box(x,0,39,28,36,82,gray,.72,True)
    for x in (580,1300,2100,2820):
        box(x,0,7,28,54,20,gray,.83,True)
        for side in (-1,1):
            y = side*17
            box(x,y,98,9,6,168,shade,.78,True)
            box(x,y+3*side,98,4,1,168,steel)
            box(x,y,183,2,2,2,lamp)
        for z in [19,42,65,91,114,137,160]:
            box(x,0,z,7,35,3,steel)
            if z == 65:
                continue
            for s in (-1,1):
                beam((x,-15*s,z),(x,15*s,z+21),1.55,steel)
        box(x,0,179,8,36,4,steel)
    for y in (-15,15):
        for a,b,h1,h2,sag in [(100,580,73,180,35),(580,1300,180,180,94),
                               (1300,1700,180,80,25),(1700,2100,80,180,25),
                               (2100,2820,180,180,94),(2820,3290,180,75,17)]:
            last = (a,y,h1)
            n = round((b-a)/13)
            for i in range(1,n+1):
                f = i/n
                x,z = a+(b-a)*f,h1+(h2-h1)*f-4*sag*f*(1-f)
                beam(last,(x,y,z),1.05,steel,6)
                beam((x,y,70),(x,y,z),.31,shade)
                box(x,y,z+1,1.08,1.08,1.08,lamp)
                last = (x,y,z)
    # Rising approach from Rincon Hill.
    loft([[(-385,y,z) for y,z in [(-14,28),(14,28),(14,32),(-14,32)]],
          [(0,y,z) for y,z in [(-14,68),(14,68),(14,72),(-14,72)]]], shade)
    for x in range(-360,0,60):
        h = 68+x*.104
        box(x,0,h/2,7,23,h,gray)
    finish("WestSpan")


def east():
    # The central tower and asymmetric fan meet the sweeping approach viaduct.
    points = [(9930,1110),(10040,880),(10230,760),(10790,370),(10931,280),
              (11080,214),(11290,161),(13050,-145)]
    for j,((x,y),(a,b)) in enumerate(zip(points,points[1:])):
        frame(x,y,atan2(b-y,a-x))
        length = hypot(a-x,b-y)
        for side in (-1,1):
            k = side*19
            deck(length,k,65,26)
            if j != 2:
                for i in range(40,int(length),138):
                    box(i,k,29,9,13,68,cream,.8,True)
                    box(i,k,54,11,15,13,white,1.56)
                    box(i,k,4,22,21,11,gray,.78)
        if j == 2:
            for side in (-1,1):
                for dx in (-6,6):
                    box(251+dx,side*5,94,6,6,188,white,.58,True)
                for i in range(0,660,17):
                    t = i/251 if i<251 else (660-i)/409
                    z = 67+119*t**2
                    p = (i,side*(32-26*t*t),z)
                    if i:
                        beam(prev,p,1.2,white,6)
                        beam(p,(i,side*32,65),.37,white)
                    prev = p
            box(251,0,7,40,47,19,gray,.77,True)
            for z in range(30,190,20):
                box(251,0,z,12,10,3,steel)
    # Low causeway descending to Oakland.
    frame(13050,-145,-.143)
    for k in (-19,19):
        profile = [(k-13,-4),(k+13,-4),(k+13,0),(k-13,0)]
        loft([[(0,y,65+z) for y,z in profile],[(800,y,5+z) for y,z in profile]], steel)
        for x in range(60,775,100):
            h = 61-.075*x
            box(x,k,h/2,9,16,h,gray)
    finish("EastSpan")


def docks():
    for x,y,a,length,width in [(5455,1156,-2.445,380,103),(5386,1216,-3.11,254,36),
                               (6030,1255,-1.89,327,68),(6324,1410,-1.64,320,61)]:
        frame(x,y,a)
        box(length/2,0,1,length,width,4,gray)
        for side in (-1,1):
            for i in range(7,length,15):
                box(i,side*width/2,1.3,1.6,1.6,5,iron)
                if i%3 == 1:
                    box(i,side*width/2,5,.9,.9,4,white)
                    box(i,side*width/2,7,1,1,1,lamp)
    # Pier 45 roof monitors and Pier 39's end pavilion.
    frame(5460,1166,-2.445)
    for y,h in [(-44,11.3),(14,13)]:
        box(189,y,h,320,32,1,gray)
        for i in range(40,350,18):
            box(i,y,h+1,12,8,2,slate,.75)
    frame(5947,986,-1.89)
    box(0,0,18,53,43,6,red,.18)
    for j in range(7):
        x = -32-j*27
        for y in (-18,14):
            z = rng.uniform(16.6,18.3)
            box(x,y,z,26,24,3,rng.choice([sea,"a8644d",slate]),.57)
            box(x,y,z+1.55,14,8,.6,cream)
    # A waterfront ferris wheel with radial spokes, passenger gondolas and A-frames.
    frame(5675,1191,-.4)
    for y in (-4,4):
        for x in (-12,12):
            beam((x,y*1.5,2),(0,y,26),.8,cream)
        for i in range(28):
            a = tau*i/28
            b = tau*(i+1)/28
            rim = (22*cos(a),y,26+22*sin(a))
            beam(rim,(22*cos(b),y,26+22*sin(b)),.51,white)
            beam((0,y,26),rim,.19,white)
            if y == 4:
                box(rim[0],0,rim[2],2.7,7,3,red if i%2 else white)
    frame(5947,986,-1.89)
    for i in range(-23,25,6):
        box(i,25,12,4,6,3,cream if i%4 else red,.7)
    finish("FishermansWharf")
    for x,y,a,length in [(6003,998,.155,131),(6010,1045,.155,138),(6024,1096,.155,140),
                         (6040,1149,.155,131),(6051,1196,.155,125),(5060,1170,-2.45,127),
                         (5100,1120,-2.45,126),(5922,1060,2.77,78)]:
        frame(x,y,a)
        box(length/2,0,.4,length,3,.8,sand)
        for i in range(6,length-6,9):
            for s in (-1,1):
                if rng.random()<.12:
                    continue
                box(i+4,s*8,.42,1,14,.62,sand)
                box(i,s*10,.42,5,15,2.6,white,.84)
                box(i,s*9,2,3.8,6,1.7,rng.choice([sea,cream,white,"46516a"]),.73)
                beam((i,s*11,2),(i,s*11,rng.uniform(11,23)),.23,white)
    finish("YachtHarbor")
    for x,y,a,d,w in [(6443,1430,-1.24,222,47),(6530,1469,-1.06,180,51),
                      (6620,1510,-.8,222,54),(6845,1840,-.61,220,48),
                      (6903,1938,-.61,220,44),(6962,2028,-.61,222,50),
                      (7050,2190,-.61,250,51),(7212,2410,-.61,237,50),
                      (7295,2525,-.61,237,45),(7516,2791,-.61,166,11)]:
        frame(x,y,a)
        box(d/2,0,1,d,w,3.4,gray)
        for s in (-1,1):
            for j in range(8,d,12):
                box(j,s*w/2,1,1.6,1.6,5,iron)
        if w>20:
            box(d*.5,0,14,d*.92,w-7,1.7,steel,.96)
            box(d*.5,0,15,d*.91,7,1.6,gray,.94)
    finish("Piers")


def cranes():
    for x,y,a,n in [(12615,1053,2.50,8),(13750,2400,.31,5),(14776,2770,.03,4)]:
        frame(x,y,a)
        box((n-1)*51.5,-104,.8,n*103,242,4,gray)
        box((n-1)*51.5,16,2.8,n*103,2,1.5,slate)
        for i in range(n):
            x = i*103
            for line in range(-175,-55,16):
                box(x,line,2.9,98,.51,.1,sand)
            paint = rng.choice([white,steel,"e87b41"])
            length = rng.choice([96,86,52])
            for s in (-1,1):
                xx = x+12*s
                for d in (-30,0):
                    box(xx,d,5,6,14,9,slate)
                    beam((xx,d,7),(xx,-7,77),2.6,paint)
                beam((xx,-7,77),(xx,-70,50),.9,steel)
                beam((xx,-7,77),(xx,length,50),.9,steel)
                beam((xx,-7,77),(xx,length*.51,50),.8,steel)
                box(xx,0,50,3,2*length,4,paint)
                box(xx,-7,79,1.6,1.6,2,lamp)
            for d in range(-42,length,15):
                box(x,d,50,25,2,2,paint)
            box(x,-40,53,24,24,10,white,solid=True)
            box(x,25,47,10,13,6,red)
            for j in range(12):
                for k in range(8):
                    h = 3*rng.randint(1,4)
                    box(x-41+j*7,-55-k*16,h/2+3,6,14,h,
                        rng.choice([shade,red,"8b431f","285579","a3624e",sea]))
    finish("PortCranes")


docks()
cranes()
west()
east()
result = bpy.ops.export_scene.gltf(filepath="scenery/waterfront/landmarks.glb",
    export_format="GLB", use_selection=True, export_yup=True, export_extras=True,
    export_normals=False, export_vertex_color="ACTIVE", export_materials="NONE")
assert "FINISHED" in result

"""Original city miniatures in metres: Blender X east, Y north, Z elevation."""
from math import cos, sin, tau
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run in a new background Blender process")
bpy.ops.object.select_all(action="DESELECT")
points, polygons, colors = [], [], []
stone, cream, iron, glass = "c9baa1", "f8efdc", "3e454d", "294553"
copper, gold, tile, zinc = "5c746f", "ffc049", "8e5141", "939797"


def prism(a, b, r, paint, tip=1, sides=16, depth=None, ring=None):
    """Sweep a rectangular or circular profile between endpoints."""
    normal = (Vector(b) - Vector(a)).normalized()
    if ring is not None:
        ring = list(map(Vector, ring))
    elif depth is None:
        u = normal.orthogonal().normalized() * r
        v = normal.cross(u)
        ring = [u*cos(tau*i/sides) + v*sin(tau*i/sides) for i in range(sides)]
    else:
        ring = [Vector((x*r, y*depth, 0)) for x, y in [(-1,-1), (1,-1), (1,1), (-1,1)]]
    start, n = len(points), len(ring)
    color = tuple((c/255)**2.2 for c in bytes.fromhex(paint)) + (1.0,)
    for center, scale in [(a, 1), (b, tip)]:
        points.extend(Vector(center) + p*scale for p in ring)
        colors.extend([color]*n)
    for i in range(n):
        j, k = start+i, start+(i+1)%n
        polygons.append((j, k, k+n, j+n))
    polygons.extend([tuple(reversed(range(start, start+n))), tuple(range(start+n, start+2*n))])


def box(x, y, z, width, depth, height, paint):
    prism((x,y,z-height/2), (x,y,z+height/2), width/2, paint, depth=depth/2)


def finish(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], polygons)
    assert not mesh.validate(), name
    color = mesh.color_attributes.new(name="Finish", type="FLOAT_COLOR", domain="POINT")
    color.data.foreach_set("color", [c for rgba in colors for c in rgba])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for data in points, polygons, colors:
        data.clear()


def lathe(profile):
    for (z, r, paint), (end, radius, _) in zip(profile, profile[1:]):
        if end > z:
            prism((0,0,z), (0,0,end), r, paint, radius/r, 48)


def civic_center():
    # The lantern rises from the survey's broad, flat roof. Double colonnade,
    # copper ribs and gold finials break up the silhouette in grazing light.
    lathe([(24,24,stone),(30,24,cream),(32,21,glass),(46,21,stone),(46,25,cream),
           (48,25,stone),(51,23,iron),(53,21,copper),(59,21,copper),(66,20,copper),
           (72,17,copper),(77,13,copper),(81,7,gold),(82,6,stone),(84,5,glass),
           (89,5,cream),(90,6,copper),(93,4,gold),(95,1,gold),(96,.2,gold)])
    for i in range(24):
        x, y = cos(tau*i/24), sin(tau*i/24)
        for offset in (-.033, .033):
            a = tau*i/24+offset
            p = (22*cos(a), 22*sin(a))
            prism((*p,31), (*p,47), .56, cream, sides=8)
        prism((5*x,5*y,83), (5*x,5*y,90), .4, stone, sides=6)
        prism((24*x,24*y,48), (24*x,24*y,53), .7, gold, .26)
        arc = [(21,53),(21,59),(20,66),(17,72),(13,77),(7,81)]
        for (r,z), (s,h) in zip(arc, arc[1:]):
            prism((x*r,y*r,z), (x*s,y*s,h), .35, "97ac9a", sides=6)
    # Raised roof wings and paired pediments above the east and west steps.
    for sign in (-1,1):
        box(0,sign*45,26.8,76,23,2,stone)
        box(0,sign*45,28,69,18,1.3,iron)
        box(sign*32,0,27,29,30,3,cream)
        box(sign*44,0,26,10,31,2,stone)
        box(sign*46,0,1.4,6,31,3,stone)
        for i in range(-12,13,3):
            prism((sign*47,i,2), (sign*47,i,25), .88, cream)
        prism((sign*44-4,0,28), (sign*44+4,0,28), 1, stone,
              ring=[(0,-15,0),(0,15,0),(0,0,4)])
    finish("CityHall")

    # Coit Tower's scalloped shaft and open parapet.
    lathe([(4,8,stone),(9,8,cream),(12,6,stone),(47,5.6,cream),(49,7,stone),
           (51,7,glass),(59,7,cream),(60,8,cream),(61,8,iron)])
    for i in range(16):
        x, y = cos(tau*i/16), sin(tau*i/16)
        prism((6*x,6*y,10), (5.6*x,5.6*y,48), .72, cream, sides=8)
        prism((7*x,7*y,50), (7*x,7*y,59), .8, cream)
        prism((7*x,7*y,57), (7*x,7*y,59), .8, cream, 1.8)
        prism((7.5*x,7.5*y,60), (7.5*x,7.5*y,64), .31, cream)
    lathe([(63,8,cream),(64,8,cream)])
    finish("CoitTower")


def rowhouse(gable):
    # Local -X faces the street. Fit over an 18 x 7 x 11 m surveyed shell.
    box(-9,0,5,1.1,6.85,12,"e5d7b6")
    for level in (1.8,5.3,8.8):
        for y in (-2.15, .12, 2.15):
            bay = y > -1
            x = -10.05 if bay else -9.5
            box(x,y,level,1.1 if bay else .3,1.93,3.55,cream)
            pane = x - (.57 if bay else .17)
            box(pane,y,level,.10,1.47,2.4,glass if bay or level>2 else tile)
            box(pane-.08,y,level,.13,.11,2.4,cream)
            box(pane-.08,y,level+.25,.13,1.47,.12,cream)
            box(pane,y,level-1.26,.33,1.93,.19,stone)
        box(-10,1.14,level+1.53,1.62,4.18,.25,"845748")
    for y in (-3.29,-1.07,3.29):
        box(-9.67,y,5.5,.38,.26,11,cream)
    box(-9.6,0,10.8,2.7,7,.37,cream)
    if gable:
        # Sloped roof, contrasting verge boards and a small attic light.
        prism((-10.82,0,10.94), (9.1,0,10.94), 1, cream,
              ring=[(0,-3.47,0),(0,3.47,0),(0,0,2.95)])
        for side in (-1,1):
            y = side*3.51
            start = [(0,0,13.85),(0,y,10.86),(0,y,11.14),(0,0,14.13)]
            ring = start if side == 1 else start[::-1]
            prism((-11,0,0), (9.17,0,0), 1, iron, ring=ring)
            prism((-11.08,0,0), (-11,0,0), 1, tile, ring=ring)
            for i in range(1,6):
                box(-10.9,.54*i*side,13.62-.46*i,.14,.12,.63,cream)
        prism((-10.8,0,12.15), (-11,0,12.15), .63, tile)
        prism((-11,0,12.15), (-11.1,0,12.15), .48, glass)
        box(4,2,13,.83,.72,2.4,tile)
    else:
        box(-9.6,0,11.67,2.6,7,.66,stone)
        for y in range(-3,4):
            box(-10.85,y,11.13,.53,.27,.68,cream)
        box(-9.6,0,12,2.94,7.1,.24,iron)
    finish("QueenAnne" if gable else "Italianate")


def fittings():
    box(0,0,.1,4,1.7,.22,cream)
    for x in (-1.9,1.9):
        box(x,0,.64,.12,1.64,1.1,iron)
    for i in range(15):
        box((i-7)*.25,-.77,.64,.058,.07,1.1,iron)
    box(0,-.77,1.19,3.94,.13,.12,iron)
    finish("Balcony")
    box(0,0,.1,7,7,.25,"b6825c")
    for y in (-3.2,3.2):
        box(0,y,.5,7,.6,.81,stone)
        box(0,y,1,6.8,.55,.57,"54683b")
        box(0,y*.5,.53,4,.83,.5,cream)
    prism((0,0,0), (0,0,3), .09, iron)
    prism((0,0,2.41), (0,0,3.14), 2, "c65535", .07, 8)
    finish("Terrace")
    box(0,0,.11,2,3,.24,zinc)
    for y in (-.72,.72):
        prism((0,y,.2), (0,y,.45), .7, cream)
        prism((0,y,.45), (0,y,.5), .64, iron)
        for i in range(4):
            x, z = .63*cos(tau*i/8), .63*sin(tau*i/8)
            prism((-x,y-z,.54), (x,y+z,.54), .045, zinc, sides=4)
    finish("Condenser")


civic_center()
rowhouse(True)
rowhouse(False)
fittings()
result = bpy.ops.export_scene.gltf(filepath="scenery/buildings/districts/kit.glb",
    export_format="GLB", use_selection=True, export_yup=True, export_normals=False,
    export_vertex_color="ACTIVE", export_materials="NONE")
assert "FINISHED" in result

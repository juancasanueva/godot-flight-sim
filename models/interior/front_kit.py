"""Drawing kit for the panels that face the pilot. Used by the *_front.py scripts.

Panel coordinates are (right, down, forward) in mm from the pilot's eyes.
"""
from math import cos, sin, tau, atan2, hypot
from mathutils import Matrix, Vector
import bpy

from viper_finish import bake, export

verts, faces, finishes, palette = [], [], [], []
moving = []  # Parts that Godot turns: name, frame, first face, end face.


def paint(name, rgb, glow=.11, metal=.16, rough=.54):
    mat = bpy.data.materials.new(name)
    args = mat.node_tree.nodes.get('Principled BSDF').inputs
    col = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    args['Base Color'].default_value = args['Emission Color'].default_value = col
    args['Metallic'].default_value = metal
    args['Roughness'].default_value = rough
    args['Emission Strength'].default_value = glow
    palette.append(mat)
    return len(palette)-1


def recolor(index, rgb):
    """Give a paint of the kit another colour for one aircraft."""
    args = palette[index].node_tree.nodes['Principled BSDF'].inputs
    col = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    args['Base Color'].default_value = args['Emission Color'].default_value = col


frame = paint('Cast magnesium', '656e77')
rim = paint('Parkerized', '515659', .10, .45, .32)
screw = paint('Gunmetal', '727570', .10, .60, .33)
alloy = paint('Brushed steel', 'c5c6bf', .17, .55, .28)
boot = paint('Instrument rubber', '1d2022', .12, .02, .75)
panel = paint('Powder coat', '383d44')
hood = paint('Glare shield', '303336', .10, .08, .63)
black = paint('Bakelite', '111415')
face = paint('Instrument dial', '151d1d', .11, .0, .74)
crt = paint('Phosphor', '071315', .12, .0, .29)
key = paint('Opal', '838b92', .28, .04)
white = paint('Stencil', 'f5f6e8', .49, .0)
ivory = paint('Scale', 'd4d8c6', .32)
yellow = paint('Cadmium', 'efbc32', .4)
red = paint('Vermilion', 'd63926', .5)
light = paint('MFD green', '5df04a', 1.4)
caution = paint('MasterCaution', '8b641f')
glass = paint('Combiner', '6aa8a6', .04, .0, .21)


def face_ids(ids, color, smooth=False):
    faces.append(tuple(ids))
    finishes.append((color, smooth))


def loft(profiles, color, smooth=False, closed=True):
    """Successive cross sections, counterclockwise when viewed from the far end."""
    start, count = len(verts), len(profiles[0])
    for j, profile in enumerate(profiles):
        assert len(profile) == count
        if j:
            for i in range(count):
                p, q = len(verts)-count+i, len(verts)-count+(i+1)%count
                face_ids((p, q, q+count, p+count), color, smooth)
        verts.extend(profile)
    if closed:
        face_ids(reversed(range(start, start+count)), color)
        face_ids(range(len(verts)-count, len(verts)), color)


def plate(points, z, depth, color):
    if sum(a*d-b*c for (a,b),(c,d) in zip(points, points[1:]+points[:1])) < 0:
        points = list(reversed(points))
    loft([[(x,y,h) for x,y in points] for h in (z,z+depth)], color)


def box(x, y, z, w, h, depth, color, corner=0, angle=0, bevel=0):
    def section(d, t):
        a,b = w/2-t, h/2-t
        r = min(a*.95, b*.95, max(.05, corner-t*.4))
        path = [(-a,-b),(a,-b),(a,b),(-a,b)]
        if corner:
            path = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
        return [(x+u*cos(angle)-v*sin(angle), y+u*sin(angle)+v*cos(angle), d) for u,v in path]
    profiles = [section(z+bevel,0), section(z+depth,0)]
    if bevel:
        profiles.insert(0,section(z,bevel))
    loft(profiles,color)


def rod(a, b, r, color, n=12, end=None):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()
    v = axis.normalized().cross(u)
    path = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([[Vector(p)+d*q for q in path] for p,d in [(a,r),(b,end or r)]], color, n>8)


def disc(x,y,z,r,color,depth=2):
    rod((x,y,z),(x,y,z+depth),r,color,64 if r>15 else 24 if r>4 else 12)


def ring(x,y,z,r,w,color,depth=1,n=60):
    circle = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    loft([[(x+a*d, y+b*d, k) for a,b in circle]
          for d,k in [(r-w,z+depth),(r-w,z),(r-w*.6,z-.35),(r,z),(r,z+depth)]], color, closed=False)


def line(x,y,a,b,z,color=ivory,w=.7):
    box((x+a)/2,(y+b)/2,z,hypot(a-x,b-y),w,.45,color,angle=atan2(b-y,a-x))


def dial_frame(x,y,z):
    # Local Z faces the pilot and local Y points up the dial.
    return Matrix(((1,0,0,x*.001),(0,0,-1,z*.001),(0,1,0,-y*.001),(0,0,0,1)))


def lamp(name, rgb):
    return paint('Lamp '+name, rgb)


def label(x,y,z,text,size=5,color=ivory,angle=0):
    font = bpy.data.curves.new('Stencil', 'FONT')
    font.body, font.size, font.align_x, font.align_y = text, size, 'CENTER', 'CENTER'
    font.resolution_u, font.offset, font.fill_mode = 2, .009*size, 'FRONT'
    obj = bpy.data.objects.new('Legend',font)
    bpy.context.collection.objects.link(obj)
    geo = obj.to_mesh()
    start = len(verts)
    for vertex in geo.vertices:
        a,b = vertex.co.x, -vertex.co.y
        verts.append((x+a*cos(angle)-b*sin(angle), y+a*sin(angle)+b*cos(angle), z-.28))
    for poly in geo.polygons:
        face_ids((start+i for i in poly.vertices),color)
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(font)


def bolt(x,y,z,r=3):
    a = x*7+y*13
    disc(x,y,z-.4,r*1.25,black)
    rod((x,y,z-1.6),(x,y,z),r*.78,screw,10,r)
    for b in (a,a+tau/4):
        box(x,y,z-1.77,r*1.22,r*.22,.25,boot,angle=b)


def corners(x,y,z,a,b,r=3):
    for i in (-a,a):
        for j in (-b,b):
            bolt(x+i,y+j,z,r)


def toggle(x,y,z,offset):
    disc(x,y,z-1,9,boot)
    rod((x,y,z-4),(x,y,z),6.5,alloy,8,8)
    disc(x,y,z-5,4,black)
    rod((x,y+offset,z-23),(x,y,z-4),3.7,screw,14,2.4)
    rod((x,y+offset,z-24),(x,y+offset*.72,z-18),5,alloy,16,5.5)


def knob(x,y,z,r):
    disc(x,y,z-2,r+1,black,4)
    disc(x,y,z-15,r,boot,14)
    for j in range(18):
        a = tau*j/18
        box(x+r*cos(a),y+r*sin(a),z-14,1.1,1.3,11,rim,angle=a)
    disc(x,y,z-16,r-.6,panel)


def build(name, path, *finish, station='front'):
    """Join everything drawn so far, bake its paint and write the GLB."""
    bpy.ops.object.select_all(action='DESELECT')
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x*.001,z*.001,-y*.001) for x,y,z in verts], [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    for poly,(mat,smooth) in zip(mesh.polygons,finishes):
        poly.material_index = mat
        poly.use_smooth = smooth
    assert not mesh.validate(), 'Invalid geometry'
    bake(mesh, station, *finish)
    export(mesh, name, moving, path)

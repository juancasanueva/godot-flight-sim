"""Drawing kit for the panels that face the pilot. Used by the *_front.py scripts.

Panel coordinates are (right, down, forward) in mm from the pilot's eyes.
"""
from contextlib import contextmanager
from math import cos, sin, tau, atan2, hypot, radians
from pathlib import Path
from mathutils import Matrix, Vector
import bpy

import lettering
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


PRINTED = False # Set by a script whose words come from a sheet, see lettering.py.


def card(x, y, z, text, size, color, angle=0):
    """One word of the printed sheet."""
    key, middle, extent = lettering.card(text,size*(1.24 if size < 5.4 else 1.08),.86)
    start = len(verts)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        a, b = middle[0]+u*extent[0]/2, -(middle[1]+v*extent[1]/2)
        verts.append((x+a*cos(angle)-b*sin(angle), y+a*sin(angle)+b*cos(angle), z-.28))
    face_ids(range(start,start+4),color)
    lettering.place(len(faces)-1,key)


def label(x,y,z,text,size=5,color=ivory,angle=0):
    if PRINTED:
        return card(x,y,z,text,size,color,angle)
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


def way(degrees):
    """Clockwise from the top of a dial."""
    return sin(radians(degrees)), -cos(radians(degrees))


def arc(x, y, z, r, w, a, b, color):
    steps = max(2, int(abs(b-a)/6))
    start = len(verts)
    for i in range(steps+1):
        u, v = way(a+(b-a)*i/steps)
        verts.extend([(x+u*r,y+v*r,z), (x+u*(r-w),y+v*(r-w),z)])
    for i in range(0, 2*steps, 2):
        face_ids((start+i,start+i+1,start+i+3,start+i+2), color)


def stripes(x, y, z, w, h, angle=0, step=9):
    """Yellow and black danger border."""
    box(x,y,z,w,h,1,yellow,angle=angle)
    c, s = cos(angle), sin(angle)
    u = -w/2
    while u+step*.5+h*.7 < w/2:
        corners_ = [(u,h/2),(u+step*.5,h/2),(u+step*.5+h*.7,-h/2),(u+h*.7,-h/2)]
        plate([(x+a*c-b*s,y+a*s+b*c) for a,b in corners_],z-.25,.3,boot)
        u += step


def lever(name, x, y, z, long=22):
    """A lever that Godot leans: up is on."""
    disc(x,y,z-1,7.5,boot)
    rod((x,y,z-4),(x,y,z),5.6,alloy,6,6.6)
    disc(x,y,z-5,3.6,black)
    first = len(faces)
    rod((x,y,z-long),(x,y,z-4),3.2,screw,14,2.0)
    rod((x,y,z-long-7),(x,y,z-long),4.1,alloy,16,4.1)
    disc(x,y,z-long-8,3.3,alloy,1)
    moving.append(('Switch '+name,dial_frame(x,y,z-4),first,len(faces)))


def still(x, y, z, up):
    disc(x,y,z-1,7.5,boot)
    rod((x,y,z-4),(x,y,z),5.6,alloy,6,6.6)
    d = -6*up
    rod((x,y+d,z-24),(x,y,z-4),3.2,screw,14,2.0)
    rod((x,y+d*1.3,z-30),(x,y+d,z-24),4.1,alloy,16)


def needle(name, x, y, z, r, tail=.24, w=2.4, color=white, hub=.15):
    first = len(faces)
    plate([(x-w*.55,y+r*tail),(x+w*.55,y+r*tail),(x+w*.5,y-r*.62),(x,y-r*.94),(x-w*.5,y-r*.62)],z,.8,color)
    if hub:
        disc(x,y,z-1.2,r*hub,rim,2)
    moving.append(('Needle '+name,dial_frame(x,y,z),first,len(faces)))


def scale_marks(x, y, z, r, f, majors, minors, w=.95, color=ivory, long=.17):
    for value in minors:
        u, v = way(f(value))
        line(x+u*r*.92,y+v*r*.92,x+u*r,y+v*r,z,color,w*.55)
    for value in majors:
        u, v = way(f(value))
        line(x+u*r*(1-long),y+v*r*(1-long),x+u*r,y+v*r,z,color,w)


def well(x, y, z, r, collar=rim):
    """Bezel, wall and black face of a round instrument."""
    disc(x,y,z,r+3.4,collar,5)
    ring(x,y,z-1.6,r+3.4,2.6,boot,3)
    disc(x,y,z-.7,r+.9,face,4)


def sweep(path, section, color, across):
    """Run a closed section along a path. `across(p, tangent)` gives its first axis."""
    rings = []
    for i,p in enumerate(path):
        p = Vector(p)
        d = (Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        u = across(p,d)
        u = (u-d*u.dot(d)).normalized()
        v = d.cross(u)
        rings.append([p+u*a+v*b for a,b in section])
    loft(rings,color,len(section) > 6)


def slab(w, h, r):
    a,b = w/2, h/2
    return [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]


@contextmanager
def turned(x, z, angle):
    """Swing what the block draws about a vertical hinge; a positive angle brings the right side nearer."""
    first, parts = len(verts), len(moving)
    yield
    c, s = cos(angle), sin(angle)
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (x+(a-x)*c+(d-z)*s, b, z-(a-x)*s+(d-z)*c)
    hinge = Matrix.Translation((x*.001,z*.001,0))
    swing = hinge @ Matrix.Rotation(-angle,4,'Z') @ hinge.inverted()
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        moving[i] = (name, swing @ pivot, start, end)


@contextmanager
def leaned(y, z, angle):
    """Tip what the block draws about a level hinge, its top away from the pilot."""
    first, parts = len(verts), len(moving)
    yield
    c, s = cos(angle), sin(angle)
    for i in range(first,len(verts)):
        a,b,d = verts[i]
        verts[i] = (a, y+(b-y)*c+(d-z)*s, z-(b-y)*s+(d-z)*c)
    hinge = Matrix.Translation((0,z*.001,-y*.001))
    tip = hinge @ Matrix.Rotation(-angle,4,'X') @ hinge.inverted()
    for i in range(parts,len(moving)):
        name, pivot, start, end = moving[i]
        moving[i] = (name, tip @ pivot, start, end)


def screen(name, x, y, z, w, h, color):
    """A window that keeps its own frame, so that Godot can lay a live face on it."""
    first, i = len(faces), len(verts)
    verts.extend([(x+u*w/2,y+v*h/2,z) for u,v in ((-1,1),(1,1),(1,-1),(-1,-1))])
    face_ids(range(i,i+4),color)
    moving.append(('Screen '+name,dial_frame(x,y,z),first,len(faces)))


def board(x, y, w, h, z, color=panel, inset=6, r=2.6):
    """Flat unit with a screw in each corner."""
    box(x,y,z,w,h,14,color,4,bevel=1.5)
    if inset:
        corners(x,y,z,w/2-inset,h/2-inset,r)


def pointer(x, y, z, r=8, angle=0, name=None, color=key):
    """Pale knob with a raised bar and a white line that shows where it points."""
    disc(x,y,z-2,r+1.6,black,4)
    first = len(faces)
    rod((x,y,z-9),(x,y,z-2),r*.94,color,28,r)
    for i in range(12):
        a = tau*(i+.5)/12
        box(x+r*.93*cos(a),y+r*.93*sin(a),z-8,1.4,2.2,6,color,angle=a)
    u, v = sin(angle), -cos(angle)
    box(x,y,z-15,r*.62,r*1.84,7,color,1.4,angle,1)
    line(x+u*r*.1,y+v*r*.1,x+u*r*.86,y+v*r*.86,z-15.4,white,1.3)
    if name:
        moving.append(('Switch '+name,dial_frame(x,y,z-9),first,len(faces)))


def cap(x, y, z, w, h, word='', size=3, color=None, ink=white, deep=5):
    """Square key or light in its dark frame."""
    box(x,y,z-1.4,w+1.6,h+1.6,4,boot,1)
    box(x,y,z-deep,w,h,deep,key if color is None else color,1,bevel=.7)
    if word:
        label(x,y,z-deep,word,size,ink)


def compass_card(x, y, z, names='NESW'):
    """Drum of a magnetic compass, read through its window. Its axis stands at z."""
    first = len(faces)
    for a in (-9.5,9.5):
        rod((x,y+a-.6,z),(x,y+a+.6,z),17.6,black,36)
    rod((x,y-9,z),(x,y+9,z),17,face,36)
    for i in range(36):
        start = len(verts)
        if i%3 == 0:
            label(0,-2.4,0,dict(zip((0,9,18,27),names)).get(i,str(i)),7,white)
        box(0,5.4,0,.8,5 if i%3 == 0 else 3,.3,white)
        for j in range(start,len(verts)):
            a,b,_ = verts[j]
            turn = i*tau/36-a/17.3
            verts[j] = (x-17.4*sin(turn),y+b,z-17.4*cos(turn))
    moving.append(('Needle COMPASS',Matrix.Translation((x*.001,z*.001,-y*.001)),first,len(faces)))


def build(name, path, *finish, station='front', lit=False, ahead=0):
    """Join everything drawn so far, bake its paint and write the GLB. `lit` adds the UV set for
    cockpit_light.py. The eyes of the pilot stand `ahead` mm in front of the origin of the drawing."""
    bpy.ops.object.select_all(action='DESELECT')
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x*.001,(z-ahead)*.001,-y*.001) for x,y,z in verts], [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    for poly,(mat,smooth) in zip(mesh.polygons,finishes):
        poly.material_index = mat
        poly.use_smooth = smooth
    assert not mesh.validate(), 'Invalid geometry'
    bake(mesh, station, *finish)
    if lit:
        from light_map import unwrap
        lettering.finish(mesh, Path(path).parent/'light'/(Path(path).stem+'_print.webp'))
        unwrap(mesh)
    nearer = Matrix.Translation((0,-ahead*.001,0))
    export(mesh, name, [(title,nearer @ frame,first,end) for title,frame,first,end in moving], path)

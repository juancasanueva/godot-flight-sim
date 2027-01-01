"""Drawing kit for the side consoles. Used by the *_sides.py scripts.

Dimensions are mm from the pilot's eyes: X right, Y forward, Z up.
"""
from contextlib import contextmanager
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

import lettering
from viper_finish import bake, export

vertices, faces, surfaces, palette = [], [], [], []
moving = []  # Parts that Godot turns: name, frame, first face, end face.
frame = Matrix.Identity(4)


def paint(name, rgb, metal=.16, rough=.53, light=.1):
    mat = bpy.data.materials.new(name)
    inputs = mat.node_tree.nodes.get('Principled BSDF').inputs
    color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    inputs['Base Color'].default_value = inputs['Emission Color'].default_value = color
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    inputs['Emission Strength'].default_value = light
    palette.append(mat)
    return len(palette)-1


def recolor(index, rgb):
    """Give a paint of the kit another colour for one aircraft."""
    args = palette[index].node_tree.nodes['Principled BSDF'].inputs
    col = tuple((c/255)**2.2 for c in bytes.fromhex(rgb)) + (1,)
    args['Base Color'].default_value = args['Emission Color'].default_value = col


shell = paint('Cockpit enamel', '747d87', .16, .77)
rail = paint('Anodized sill', '40454d', .32, .68)
rim = paint('Phosphate', '555c66', .38, .68)
plate = paint('Console', '30343b', .09, .83)
rubber = paint('Rubber', '13151a', .04, .8)
glass = paint('Smoked glass', '0a1216', .11, .65)
nickel = paint('Nickel', 'd4cfc5', .62, .31)
grip = paint('Molded resin', '343638', .04, .74)
ivory = paint('Knobs', 'c5c6cb', .08, .68)
ink = paint('Stencils', 'f1f0df', light=.37)
safety = paint('Rescue', 'ffc439', light=.2)
amber = paint('Cautions', 'c59953', light=.2)
red = paint('Guards', 'cb1921')
lamp = paint('Green filter', '0c663b', light=.52)
led = paint('Gear locked', '72ffa0', light=1.6)


@contextmanager
def local(x, y, z, angle=0, axis='Z'):
    global frame
    base = frame
    frame = frame @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(angle, 4, axis)
    yield
    frame = base


def face(indices, mat, smooth=False):
    faces.append(tuple(indices))
    surfaces.append((mat, smooth))


def loft(sections, mat, smooth=True):
    start, n = len(vertices), len(sections[0])
    face(reversed(range(start, start+n)), mat)
    for k, ring in enumerate(sections):
        off = len(vertices)
        vertices.extend(frame @ Vector(p) for p in ring)
        if k:
            for i in range(n):
                p, q = off+i, off+(i+1) % n
                face((p-n, q-n, q, p), mat, smooth)
    face(range(off, off+n), mat)


def oval(x, y, z, a, b, n=16, power=1):
    def curve(t):
        return abs(t)**power * (-1 if t < 0 else 1)
    return [(x+a*curve(cos(i*tau/n)), y+b*curve(sin(i*tau/n)), z) for i in range(n)]


def box(x, y, z, w, h, depth, mat, r=0):
    a, b = w/2, h/2
    pts = [(-a,-b),(a,-b),(a,b),(-a,b)]
    if r:
        pts = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    loft([[(x+u,y+v,d) for u,v in pts] for d in (z-depth,z)], mat, False)


def rod(a, b, r, mat, n=12, end=None):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()
    v = axis.normalized().cross(u)
    ring = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([[Vector(p)+d*q for q in ring] for p,d in [(a,r),(b,end or r)]], mat, n>6)


def disk(x, y, z, r, depth, mat, n=16):
    loft([oval(x,y,d,r,r,n) for d in (z-depth,z)], mat, n>6)


# Single-stroke engraved lettering on a 3 x 5 grid, shared by gauges and placards.
letters = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./+", [
    "MDBFO GI", "MABFHLOM GH", "CBDJNO", "MABFLNM", "CAMO GI", "CAM GI",
    "CBDJNOLIH", "AM CO GI", "AC BN MO", "AC CLNJ", "AM GC GO", "AMO",
    "MAHCO", "MAOC", "BFLNJDB", "MABFIG", "BFLNJDB HO", "MABFIG HO",
    "CBDGILNM", "AC BN", "AJNLC", "ANC", "AMHOC", "AO CM", "AHC HN", "ACMO",
    "BFLNJDB JC", "DBN MO", "DBFIGMO", "ACOM GI", "AGI CO", "CAGILNM",
    "CBDJNLIG", "ACN", "BFIGDB GJNLI", "IGDBFLNM", "GI", "KN", "MC", "GI EK"]))

# The Russian letters that no Latin one can stand for; the others share a drawing.
letters |= dict(zip("БГДЖЗИЙЛПУФЦЧШЩЪЫЬЭЮЯ", [
    "CAMNLHG", "CAM", "MJLO JBCL", "AO CM BN", "DBFHLNJ", "AMCO", "AMCO", "MBCO", "MACO",
    "AGI CLNM", "BN DFLJD", "AMO CO", "AGI CO", "AMO CO BN", "AMO CO BN", "ABNLH", "AMNKG CO",
    "AMNLHG", "ABFLNM HI", "AM GH BCONB", "OCBDHI HM"]))
letters |= {there: letters[here] for there,here in zip("АВЕКМНОРСТХЁ", "ABEKMHOPCTXE")}


def stroke(x, y, u, v, z, width, mat):
    a, b = Vector((x,y,z)), Vector((u,v,z))
    d = (b-a).normalized() * (width/2)
    n = Vector((-d.y,d.x,0))
    i = len(vertices)
    vertices.extend(frame @ p for p in (a-d-n, b+d-n, b+d+n, a-d+n))
    face(range(i, i+4), mat)


PRINTED = False # Set by a script whose words come from a sheet, see lettering.py.


def card(x, y, z, label, size, mat):
    """One word of the printed sheet, its capitals about `size` tall."""
    key, middle, extent = lettering.card(label,size*1.5,.84)
    i = len(vertices)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        vertices.append(frame @ Vector((x+middle[0]+u*extent[0]/2,y+size*.5+middle[1]+v*extent[1]/2,z)))
    face(range(i,i+4), mat)
    lettering.place(len(faces)-1,key)


def text(x, y, z, label, size=4.5, mat=ink):
    if PRINTED:
        return card(x,y,z,label,size,mat)
    for i, char in enumerate(label):
        cx = x+(i-(len(label)-1)/2)*size*.79
        for line in letters.get(char,'').split():
            last = None
            for point in line:
                j,k = divmod(ord(point)-65,3)
                pt = cx+(k-1)*size*.25, y+(2-j)*size*.25
                if last:
                    stroke(*last,*pt,z,size*.127,mat)
                last = pt


def screw(x, y, z):
    disk(x,y,z+.35,4,1,rubber,10)
    disk(x,y,z+1,3.2,1,rim,10)
    with local(x,y,z+1.15,(x+y)*.46):
        stroke(-2,0,2,0,0,.8,rubber)
        stroke(0,-2,0,2,0,.8,rubber)


def panel(x, y, w, h, title=''):
    box(x,y,5,w,h,7,rubber,4)
    box(x,y,6,w-2,h-2,2,plate,3)
    for a in (-1,1):
        for b in (-1,1):
            screw(x+a*(w/2-6),y+b*(h/2-6),6)
    if title:
        text(x,y+h/2-8,6.35,title)
        stroke(x-w/2+3,y+h/2-14,x+w/2-3,y+h/2-14,6.3,.7,ink)


def lever(x, y, z, lean):
    rod((x,y,z+9),(x,y+lean,z+27),1.8,nickel,8,2.4)
    loft([oval(x,y+lean,z+h,r,r,10) for h,r in ((24,2.6),(26,4),(29,4),(31,2))], nickel)


def toggle(x, y, title, direction=1, guard=False, live=None):
    # A live lever is its own node, drawn upright; Godot leans it either way.
    text(x,y+15,6.4,title,3.8)
    text(x,y-13,6.4,'OFF',3.3)
    disk(x,y,7,6,2,rubber)
    disk(x,y,9,5,2,nickel,6)
    disk(x,y,10,3.8,2,rubber,8)
    if live:
        with part('Switch '+live,x,y,9):
            lever(0,0,-9,0)
    else:
        lever(x,y,0,direction*5)
    if guard:
        for i in (-8,8):
            box(x+i,y,17,4,20,11,red,1)
        box(x,y-10,23,20,7,16,red,1.5)


def knob(x, y, title, angle=0, r=10, mat=ivory, live=None):
    text(x,y+r+7,6.4,title,4)
    for i in range(-4,5):
        with local(x,y,6.45,.53*i):
            stroke(0,r+1,0,r+3,0,1,ink)
    disk(x,y,8,r+1,3,rubber)
    with part('Switch '+live,x,y,18) if live else local(x,y,18,angle):
        disk(0,0,0,r,10,mat,20)
        box(0,0,6,r,1.96*r,7,mat,2)
        box(0,2,6.4,1.6,r,1,plate if mat==ivory else ink)


def caution(x,y,size):
    box(x,y,7,size,size,2,safety)
    for k in range(-2,3):
        q = k*size*.34
        a, b = -size/2+1, size/2-1
        stroke(x+a+max(q,0),y+a-min(q,0),x+b+min(q,0),y+b-max(q,0),7.4,2.6,rubber)


@contextmanager
def part(name, x=0, y=0, z=0):
    # Frames keep the local Z axis as the pivot; positions convert to metres.
    first = len(faces)
    with local(x,y,z):
        pivot = frame.copy()
        yield
    moving.append((name,pivot,first,len(faces)))


def needle(name, x, y, r):
    with part('Needle '+name,x,y,7.3):
        stroke(0,-5,0,r-4,0,1.2,ink)
        stroke(0,0,0,r*.58,.15,3,ink)


def clock(x,y,r):
    disk(x,y,4,r+2,6,rim,40)
    disk(x,y,6,r,3,rubber,40)
    disk(x,y,6.35,r-2,1,glass,40)
    for i in range(60):
        with local(x,y,6.7,-i*tau/60):
            stroke(0,r-4,0,r-(8 if i%5==0 else 5.5),0,1 if i%5==0 else .6,ink)
    for i in range(12):
        a = -i*tau/12
        text(x-sin(a)*(r-11.5),y+cos(a)*(r-11.5),6.8,str(i or 12),3.6)
    with part('Needle HOUR',x,y,7.2):
        stroke(0,-3,0,r*.48,0,2.6,ink)
    with part('Needle MINUTE',x,y,7.5):
        stroke(0,-4,0,r*.76,0,1.7,ink)
    with part('Needle SECOND',x,y,7.8):
        stroke(0,-7,0,r*.8,0,.7,safety)
    disk(x,y,9,2.6,2,rim)


def gauge(x,y,r,name,step,angle):
    disk(x,y,4,r+2,6,rim,40)
    disk(x,y,6,r,3,rubber,40)
    disk(x,y,6.35,r-2,1,glass,40)
    for i in range(41):
        a = 2.26-i*.113
        with local(x,y,6.7,a):
            stroke(0,r-4,0,r-(8 if i%5==0 else 5.5),0,1 if i%5==0 else .6,ink)
        if i%5==0:
            text(x-sin(a)*(r-11),y+cos(a)*(r-11),6.8,str(i//5*step),3.4)
    text(x,y-r*.38,6.8,name,r*.106)
    if angle is None:
        needle(name,x,y,r)
    else:
        with local(x,y,7.3,angle):
            stroke(0,-5,0,r-4,0,1.2,ink)
            stroke(0,0,0,r*.58,.15,3,ink)
    disk(x,y,16.3,3.3,2,rim)


def stick_grip():
    """Moulded grip with its hats, trigger and buttons; its foot is at a height of 126 mm."""
    rings = [(126,0,0,21,22),(138,0,0,19,21),(149,1,1,18,21),(166,3,5,17,20),
             (181,5,9,17,20),(198,4,11,19,21),(207,1,11,22,22),(214,-4,11,28,25),
             (224,-5,13,35,27),(241,-6,19,38,28),(249,-6,23,37,25),
             (257,-6,28,34,19),(262,-6,29,30,12),(264,-6,29,25,7)]
    loft([oval(x,y,z,a,b,32,.66) for z,x,y,a,b in rings],grip)
    rod((0,27,217),(0,40,198),10,red)
    rod((-14,6,171),(-29,4,184),11,grip)
    rod((-28,4,183),(-35,3,187),10,rubber)
    rod((-35,3,187),(-41,2,190),8,ivory)
    with local(-7,-5,237,.99,'X'):
        loft([oval(0,0,z,a,b,32,.41) for z,a,b in
              [(-19,38,32),(-5,38,32),(0,35,30)]],grip)
        for x,y,mat in [(-17,15,red),(-15,-12,rim),(15,-12,rubber),(14,15,ivory)]:
            disk(x,y,3,12,4,rubber,24)
            disk(x,y,5,10,3,rim,24)
            loft([oval(x,y,z,r,r,24) for z,r in
                  [(4,9),(10,9),(13,8),(14,6)]],mat)
            if mat==ivory:
                for i in range(5):
                    disk(x,y,14+i,9-i*1.35,1,mat,24)
            elif mat==rim:
                box(x,y,17,6,12,4,grip,1)
            elif mat==rubber:
                for i in range(6):
                    with local(x,y,9,i*tau/6):
                        box(0,9,4,4,3,7,rubber,.7)
        text(14,28,.5,'NOSE DN',2.4)


def screen(name, x, y, z, w, h, mat=glass):
    """A window that keeps its own frame, so that Godot can lay a live face on it."""
    with part('Screen '+name,x,y,z):
        i = len(vertices)
        face(range(i,i+4),mat)
        vertices.extend(frame @ Vector((u*w/2,v*h/2,0)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)))


def keycap(x, y, w, h, title='', size=4, mat=ivory, ink_=None):
    box(x,y,8,w+2,h+2,4,rubber,1)
    box(x,y,11.4,w,h,4,mat,1)
    if title:
        text(x,y,11.8,title,size,plate if ink_ is None else ink_)


def counter(x, y, digits, w=11, h=16):
    for i,c in enumerate(digits):
        u = x+(i-(len(digits)-1)/2)*(w+1.5)
        box(u,y,7.4,w,h,2,glass,1)
        text(u,y,7.8,c,h*.72)


def frame_lines(x, y, w, h):
    for a,b,c,d in [(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)]:
        stroke(x+a*w/2,y+b*h/2,x+c*w/2,y+d*h/2,6.4,.8,ink)


def danger(x, y, w, h, t=6):
    """Striped border around the emergency controls."""
    for horizontal,at in [(True,y-h/2),(True,y+h/2),(False,x-w/2),(False,x+w/2)]:
        long = w if horizontal else h
        box(x if horizontal else at, at if horizontal else y, 6.5, long if horizontal else t, t if horizontal else long, 1, safety)
        n = int(long/11)
        for i in range(n):
            q = -long/2+(i+.5)*long/n
            if horizontal:
                stroke(x+q-2,at-t/2+.6,x+q+2,at+t/2-.6,6.7,3.4,rubber)
            else:
                stroke(at-t/2+.6,y+q-2,at+t/2-.6,y+q+2,6.7,3.4,rubber)


def build(name, path, *finish, lit=False, ahead=0):
    """Join everything drawn so far, bake its paint and write the GLB. `lit` adds the UV set for
    cockpit_light.py. The eyes of the pilot stand `ahead` mm in front of the origin of the drawing."""
    bpy.ops.object.select_all(action='DESELECT')
    nearer = Vector((0,-ahead,0))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(v+nearer)*.001 for v in vertices], [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    for polygon,(mat,smooth) in zip(mesh.polygons,surfaces):
        polygon.material_index = mat
        polygon.use_smooth = smooth
    assert not mesh.validate(), 'Invalid geometry'
    bake(mesh, 'sides', *finish)
    if lit:
        from light_map import unwrap
        lettering.finish(mesh, Path(path).parent/'light'/(Path(path).stem+'_print.webp'))
        unwrap(mesh)
    for i, (title, pivot, first, end) in enumerate(moving):
        if title.startswith('Screen'):
            # The sloping bay bends its contents, so take the frame from the corners.
            a, b, _, d = [mesh.vertices[v].co for v in mesh.polygons[first].vertices]
            across, up = (b-a).normalized(), (d-a).normalized()
            normal = across.cross(up).normalized()
            pivot = Matrix((across, normal.cross(across), normal)).transposed().to_4x4()
            pivot.translation = sum((mesh.vertices[v].co for v in mesh.polygons[first].vertices), Vector())/4
        else:
            pivot.translation = (pivot.translation+nearer)*.001
        moving[i] = (title, pivot, first, end)
    export(mesh, name, moving, path)

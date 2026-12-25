"""Second UV set of a cockpit, where cockpit_light.py stores the light that reaches each place.

Surfaces the pilot can see get most of the sheet. Letters, screws and other small pieces take
the light of the surface that carries them.
"""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

LAYER = 'Light'
EYES = [Vector(p) for p in ((0,0,0),(.07,0,0),(-.07,0,0),(0,.07,.03),(0,-.06,.05),(0,.03,-.06))]
PRINT = {'Stencil', 'Scale', 'Stencils', 'Engraving', 'Rescue stencil'} # Thin lines.
CARDS = ('Print ', 'Gauge glass') # Words and clear glass, which catch no light of their own.
SMALL = .0095 # Metres across.
UNSEEN = .22 # Share of the detail for what no eye sees.
SIDE, GAP = 2048, 4 # Pixels of the sheet, and between charts.
REACH = .16 # Metres from the middle of a chart to its last polygon; long bent ones waste the sheet.
SPREAD, CREASE = .57, .68 # Cosines of the turn from the middle of a chart, and between neighbours.
# Folded cloth stays in one chart: a seam across a fold shows as a tear. So do long
# sills, which are seen or hidden polygon by polygon.
DRAPED = {'Satin nylon', 'Rolled sill'}


def pieces(mesh):
    """Number of the connected piece of each polygon."""
    parent = list(range(len(mesh.vertices)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for poly in mesh.polygons:
        a = find(poly.vertices[0])
        for v in poly.vertices[1:]:
            parent[find(v)] = a
    return [find(poly.vertices[0]) for poly in mesh.polygons]


def seen(mesh, tree):
    """Whether some eye reaches each polygon."""
    found = np.zeros(len(mesh.polygons), bool)
    for poly in mesh.polygons:
        n, c = poly.normal, poly.center
        spots = [c] + [c.lerp(mesh.vertices[v].co, .8) for v in list(poly.vertices)[:8]]
        for eye in EYES:
            if (eye-c).dot(n) <= 0:
                continue
            for p in spots:
                way = p+n*.0004-eye
                hit = tree.ray_cast(eye, way.normalized(), way.length-.0006)
                if hit[0] is None:
                    found[poly.index] = True
                    break
            if found[poly.index]:
                break
    return found


def charts(mesh, usable):
    """Groups of neighbouring polygons that face about the same way, the largest first."""
    edges = {}
    for poly in mesh.polygons:
        if usable[poly.index]:
            for key in poly.edge_keys:
                edges.setdefault(key, []).append(poly.index)
    order = sorted((p.index for p in mesh.polygons if usable[p.index]), key=lambda i: -mesh.polygons[i].area)
    draped = [mesh.materials[p.material_index].name.split('.')[0] in DRAPED for p in mesh.polygons]
    taken = set()
    for seed in order:
        if seed in taken:
            continue
        taken.add(seed)
        chart, wave = [seed], [seed]
        total = mesh.polygons[seed].normal*mesh.polygons[seed].area
        reach, spread, crease = (.7,.12,.0) if draped[seed] else (REACH,SPREAD,CREASE)
        while wave:
            ahead = []
            for i in wave:
                for key in mesh.polygons[i].edge_keys:
                    for j in edges[key]:
                        other = mesh.polygons[j]
                        if j not in taken and (other.center-mesh.polygons[seed].center).length < reach and other.normal.dot(total.normalized()) > spread \
                                and other.normal.dot(mesh.polygons[i].normal) > crease and draped[j] == draped[seed]:
                            taken.add(j)
                            chart.append(j)
                            ahead.append(j)
                            total += other.normal*other.area
            wave = ahead
        yield chart, total.normalized()


def flatten(mesh, chart, n, density):
    """Lay a chart on its own plane, its long side along the sheet: loops, places and size."""
    u = n.orthogonal().normalized()
    v = n.cross(u)
    loops = [i for f in chart for i in mesh.polygons[f].loop_indices]
    points = np.array([mesh.vertices[mesh.loops[i].vertex_index].co for i in loops])
    flat = points @ np.array([u,v]).T
    values, axes = np.linalg.eigh(np.cov(flat.T)+np.eye(2)*1e-12)
    flat = flat @ axes[:,::-1]*density
    if np.linalg.det(axes[:,::-1]) < 0:
        flat[:,1] *= -1
    flat -= flat.min(0)
    return loops, flat, flat.max(0)


def pack(sizes, scale):
    """Corners of the charts in pixels, or None when they do not fit. The tallest go first,
    each to the lowest place of the skyline."""
    cells = np.ceil(sizes*scale).astype(int)+GAP
    if cells.max() > SIDE:
        return None
    sky = np.zeros(SIDE, int)
    places = np.zeros((len(sizes),2))
    for i in np.lexsort((-cells[:,0],-cells[:,1])):
        w, h = cells[i]
        tops = np.lib.stride_tricks.sliding_window_view(sky, w)[::max(1,w//6)].max(1)
        k = int(tops.argmin())
        x, y = k*max(1,w//6), tops[k]
        if y+h > SIDE:
            return None
        sky[x:x+w] = y+h
        places[i] = x+GAP/2, y+GAP/2
    return places


def unwrap(mesh):
    """Add the layer to a finished mesh that is still in one piece."""
    group = pieces(mesh)
    low, high = {}, {}
    for poly, key in zip(mesh.polygons, group):
        for v in poly.vertices:
            p = mesh.vertices[v].co
            low[key] = [min(a,b) for a,b in zip(low.get(key,p),p)]
            high[key] = [max(a,b) for a,b in zip(high.get(key,p),p)]
    names = [m.name.split('.')[0] for m in mesh.materials]
    tiny = np.array([names[p.material_index] in PRINT or names[p.material_index].startswith(CARDS) or
        max(b-a for a,b in zip(low[key],high[key])) < SMALL for p,key in zip(mesh.polygons,group)])
    points = [v.co.copy() for v in mesh.vertices]
    large = [p.index for p in mesh.polygons if not tiny[p.index]]
    tree = BVHTree.FromPolygons(points, [list(mesh.polygons[i].vertices) for i in large])
    draped = np.array([names[p.material_index] in DRAPED for p in mesh.polygons])
    visible = (seen(mesh, tree) | draped) & ~tiny
    hidden = ~visible & ~tiny

    mesh.uv_layers.new(name=LAYER)
    mesh.uv_layers.active = mesh.uv_layers[LAYER]
    layer = mesh.uv_layers[LAYER].data
    found = [flatten(mesh, chart, n, density) for chosen,density in ((visible,1.0),(hidden,UNSEEN))
        for chart,n in charts(mesh, chosen)]
    sizes = np.array([size for _,_,size in found])
    low_, high_ = 10.0, 9000.0 # Pixels per metre.
    for _ in range(12):
        middle = (low_*high_)**.5
        if pack(sizes, middle) is None:
            high_ = middle
        else:
            low_ = middle
    for (loops,flat,_), place in zip(found, pack(sizes, low_)):
        for i,p in zip(loops,flat):
            layer[i].uv = (place+p*low_)/SIDE

    first = {}
    for poly, key in zip(mesh.polygons, group):
        if tiny[poly.index]:
            first.setdefault(key, []).append(poly.index)
    for members in first.values():
        middle = sum((mesh.polygons[i].center for i in members), Vector())/len(members)
        place, _, index, _ = tree.find_nearest(middle)
        host = mesh.polygons[large[index]]
        ids = list(host.loop_indices)
        best = None
        for a,b in zip(ids[1:],ids[2:]): # The triangle of the fan that holds the point.
            corners = [points[mesh.loops[i].vertex_index] for i in (ids[0],a,b)]
            if (corners[1]-corners[0]).cross(corners[2]-corners[0]).length < 1e-10:
                continue
            uv = barycentric_transform(place, *corners, *(layer[i].uv.to_3d() for i in (ids[0],a,b)))
            centre = sum((layer[i].uv for i in (ids[0],a,b)), Vector((0,0)))/3
            off = (uv.to_2d()-centre).length
            if best is None or off < best[0]:
                best = off, uv.to_2d()
        for i in members:
            for loop in mesh.polygons[i].loop_indices:
                layer[loop].uv = best[1] if best else layer[ids[0]].uv
    area = sum(p.area for p in mesh.polygons if visible[p.index])
    print('# light map: %d of %d polygons seen, %.2f m2, %d charts, %.2f mm a pixel' % (visible.sum(), len(visible), area, len(found), 1000/low_))
    mesh.uv_layers.active = mesh.uv_layers['Surface']

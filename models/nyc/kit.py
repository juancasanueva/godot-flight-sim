# Shared by the New York and San Francisco kits; each payload.sh puts it after
# the mesh builders.
# Model frames are metres: X across town towards the East River, Y down town.
# The site and heading of each model live in scenery/nyc/landmarks/reserves.gd.


def wall(frame, storey, bay, w, h, mirror, pane, spandrel, office):
    """A facade the game draws window by window (see facade.gdshader).

    Storey and bay are metres, w and h the glazed share of each; pane and
    spandrel are colours and office the share of rooms lit by offices.
    """
    return paint(f"NY wall|{storey}|{bay}|{w}|{h}|{mirror}|{pane}|{spandrel}|{office}", frame)


def glow(color, energy, day="20262c"):
    """Dark by day, lit at night."""
    return paint(f"NY glow|{color}|{energy}", day, .1)


def stand(name, dx=0, dy=0, **extras):
    for i, p in enumerate(points):
        points[i] = (p[0]+dx, p[1]+dy, p[2])
    for shape in range(0, len(solids), 6):
        solids[shape:shape+4] = [solids[shape]+dx, solids[shape+1]+dx, solids[shape+2]+dy, solids[shape+3]+dy]
    for shape in range(0, len(drums), 7):
        drums[shape:shape+2] = [drums[shape]+dx, drums[shape+1]+dy]
    mesh(name, solids=[float(v) for v in solids], drums=[float(v) for v in drums], **extras)
    solids.clear()
    drums.clear()


def rect(x0, x1, y0, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def solid(x0, x1, y0, y1, z0, z1):
    solids.extend([min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1])


def drum(x, y, r, z0, z1, hole=0.):
    """A round contact shape; hole is the open share of the radius."""
    drums.extend([x, y, r, r, hole, z0, z1])


def rise(m, stages, cap=None, low=-5., coping=1.):
    """Stacked boxes: west, east, north, south and top of each stage."""
    for x0, x1, y0, y1, top in stages:
        block(m, x0, x1, y0, y1, low, top, True)
        if cap:
            block(cap, x0-.5, x1+.5, y0-.5, y1+.5, top-coping, top+.4)
        low = top


def notched(x0, x1, y0, y1, n, z):
    """A rectangle with a square bite out of every corner."""
    return [(x0+n, y0, z), (x1-n, y0, z), (x1-n, y0+n, z), (x1, y0+n, z), (x1, y1-n, z), (x1-n, y1-n, z),
            (x1-n, y1, z), (x0+n, y1, z), (x0+n, y1-n, z), (x0, y1-n, z), (x0, y0+n, z), (x0+n, y0+n, z)]


def plant(x0, x1, y0, y1, z, h=5.):
    """Cooling towers and lift housings behind the parapet."""
    block(gear, x0, x1, y0, y1, z, z+h)
    n = max(1, int((x1-x0)/7))
    for i in range(n):
        x = x0+(i+.5)*(x1-x0)/n
        tube(gear, (x, (y0+y1)/2, z+h), (x, (y0+y1)/2, z+h+1.6), 2.2, 2.4, 12)


def pyramid(m, x0, x1, y0, y1, z, height, share=.02):
    cx, cy = (x0+x1)/2, (y0+y1)/2
    loft(m, [rect(x0, x1, y0, y1, z), rect(cx+(x0-cx)*share, cx+(x1-cx)*share, cy+(y0-cy)*share, cy+(y1-cy)*share, z+height)])


def export(kit, city="nyc"):
    bpy.ops.export_scene.gltf(filepath=f"models/{city}/{kit}.glb", use_selection=True,
                              export_extras=True, export_animations=False)
    print(kit, "kit:", len(objects), "objects;", sum(len(o.data.vertices) for o in objects), "vertices")


gear = paint("NY plant", "7d8183", .15)
steel = paint("NY steel", "b9c0c4", .6)
chrome = paint("NY bright steel", "d3d8da", .85)
dark = paint("NY bronze", "3b352d", .4)
granite = paint("NY granite", "8c8579")
limestone = paint("NY limestone", "c3b69c")
marble = paint("NY marble", "d6d0c2")
terracotta = paint("NY terracotta", "cfc7b3")
concrete = paint("NY concrete", "c9c6bd")
brick = paint("NY brick", "8d5642")
copper = paint("NY copper", "6fa089", .1)
gilding = paint("NY gilding", "e3ad3f", .6)
void = paint("NY void", "14181c")
paving = paint("NY paving", "9b968c")
grass = paint("NY lawn", "4f6f35")
asphalt = paint("NY asphalt", "3e4144")
white = paint("NY white", "e6e5df")
beacon = paint("NY red lamp", "ff3a26", light=6)
warm = glow("ffd08a", 3.2, "3a3a36")
cool = glow("dbeaff", 3.4, "46525a")
clear = wall("b8c2c6", 4.2, 1.5, .94, .92, .46, "3f5a66", "8fa0a8", 1)

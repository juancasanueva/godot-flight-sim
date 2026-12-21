# Blender MCP payload. See README for the shared mesh builders.
# Plan axes: X from the Grand Stand to the Railway Stand, Y from the Jan
# Pickard Stand to the Danie Craven Stand, origin at the centre spot.
cream = paint("Newlands roof sheeting", "b5b0a0")
wall = paint("Newlands precast", "a39d8e")
concrete = paint("Newlands terrace", "85827c")
trim = paint("Newlands white trim", "c9c7bf")
glass = paint("Newlands glazing", "2a3b49", .3)
dark = paint("Newlands undercroft", "36373a")
steel = paint("Newlands roof steel", "c6cbd0", .4)
blue = paint("Province blue", "1d4c92")
maroon = paint("Railway seats", "84303a")
orange = paint("End seats", "da6430")
turf = [paint("Newlands turf", "356b2b"), paint("Newlands turf stripe", "427c35")]
gold = paint("Newlands gold", "e8b92e")
lamp = paint("Newlands floodlights", "fff6e0", light=6)

# Each stand is the direction away from the pitch and the one along it.
west, east, south, north = (-X, Y), (X, Y), (Y, X), (-Y, X)


def spot(at, d, s, z):
    return at[0]*d + at[1]*s + Z*z


def sweep(color, at, a, b, profile):
    loft(color, [[spot(at, d, s, z) for d, z in profile] for s in (a, b)])


def slab(color, at, a, b, d, e, z, top):
    sweep(color, at, a, b, [(d, z), (e, z), (e, top), (d, top)])


def bays(a, b, size):
    n = max(1, round((b-a)/size))
    return [a+(b-a)*i/n for i in range(n+1)]


def tier(at, a, b, d, z, rows, run, rise, seat):
    # One stepped raker, seat rows broken by aisles, and a front parapet.
    steps = [(d, z-1.1)]
    for i in range(rows):
        steps += [(d+i*run, z+i*rise), (d+(i+1)*run, z+i*rise)]
    steps.append((d+rows*run, z+rows*rise-1.6))
    sweep(concrete, at, a, b, steps)
    slab(trim, at, a, b, d-.25, d, z-1.1, z+.9)
    aisles = bays(a, b, 14)
    for i in range(rows):
        x, y = d+i*run+run*.45, z+i*rise
        for p, q in zip(aisles, aisles[1:]):
            slab(seat, at, p+.6, q-.6, x, x+run*.45, y+.05, y+.62)


def boxes(at, a, b, front, back, z, levels, height, setback):
    # Suites with a balcony, recessed glazing and dividing walls.
    for i in range(levels):
        f, h = front+i*setback, z+i*height
        slab(trim, at, a, b, f, back, h, h+.45)
        slab(trim, at, a, b, f, f+.25, h, h+1.35)
        slab(glass, at, a, b, f+3.4, f+3.7, h+.45, h+height)
        slab(orange if i % 2 else maroon, at, a+.5, b-.5, f+1, f+1.5, h+.5, h+1.2)
        for s in bays(a, b, 7.5):
            slab(wall, at, s-.15, s+.15, f+1.7, f+3.5, h+.4, h+height)


def roof(at, a, b, front, back, low, high):
    # The free edge is the higher one, above the pitch.
    sweep(cream, at, a, b, [(front, high), (back, low), (back, low-1.5), (front, high-.7)])
    slab(blue, at, a, b, front-.35, front, high-1.3, high+.35)
    slope = (low-high)/(back-front)
    for s in bays(a, b, 7.4):
        beam(trim, spot(at, front, s, high+.1), spot(at, back, s, low+.1), .35, .4)
    for s, t in zip(bays(a, b, 24), bays(a, b, 24)[1:]):
        slab(lamp, at, s+4, t-4, front+2, front+2.9, high-1.5+2*slope, high-.85+2*slope)


def facade(at, a, b, d, top, base=6):
    # Horizontal window strips between spandrels and vertical columns.
    slab(dark, at, a, b, d-1.2, d-.5, -3, top)
    z = base
    while z < top-1:
        slab(wall, at, a, b, d-.6, d, z, min(top, z+1.7))
        z += 3.5
    for s in bays(a, b, 6.2):
        slab(wall, at, s-.35, s+.35, d-.7, d+.35, -3, top)


def prism(color, plan, z, top, grow=0.):
    center = sum((Vector((*p, 0)) for p in plan), Vector())/len(plan)
    ring = [Vector((*p, 0)) for p in plan]
    ring = [p+(p-center).normalized()*grow for p in ring]
    loft(color, [[p+Z*h for p in ring] for h in (z, top)])


def corner(plan, top):
    prism(dark, plan, -3, top)
    z = 2.6
    while z < top-1:
        prism(wall, plan, z, z+1.7, .3)
        z += 3.5
    prism(cream, plan, top-.2, top+.9, 1)


def lettering(text, size, origin, right, up, color, depth=.12):
    # Turn a font curve into plain faces of the current mesh.
    curve = bpy.data.curves.new(text, "FONT")
    curve.body, curve.size, curve.resolution_u = text, size, 2
    curve.align_x = curve.align_y = "CENTER"
    curve.extrude = depth
    label = bpy.data.objects.new(text, curve)
    bpy.context.scene.collection.objects.link(label)
    bpy.context.view_layer.update()
    data = bpy.data.meshes.new_from_object(label)
    start, origin, normal = len(points), Vector(origin), right.cross(up)
    points.extend(origin+right*v.co.x+up*v.co.y+normal*v.co.z for v in data.vertices)
    for polygon in data.polygons:
        faces.append(tuple(start+i for i in polygon.vertices))
        colors.append(color)
    bpy.data.objects.remove(label)
    bpy.data.curves.remove(curve)
    bpy.data.meshes.remove(data)


def field():
    box(concrete, 0, 0, -1.4, 92, 143, 3)
    for i in range(12):
        box(turf[i % 2], 0, (i-5.5)*10.93, .15, 79.6, 10.93, .3)

    def line(x, y, w, d):
        box(trim, x, y, .33, w, d, .06)

    for s in sides:
        for y in (28, 50, 60):
            line(0, s*y, 68, .3)
        line(s*34, 0, .3, 120)
        for x in range(-30, 31, 6):
            line(x, s*10, 3, .25)
        for y in range(-47, 48, 6):
            line(s*29, y, .22, 2.5)
        for x in sides:
            tube(trim, (x*2.8, s*50, .2), (x*2.8, s*50, 16), .13)
            tube(blue, (x*2.8, s*50, .2), (x*2.8, s*50, 2), .32, n=8)
        beam(trim, (-2.8, s*50, 3), (2.8, s*50, 3), .2, .2)
    line(0, 0, 68, .3)
    # Pitch-side boards.
    for at, half, d in [(west, 62, 41), (east, 62, 41), (south, 36, 67), (north, 36, 67)]:
        marks = bays(-half, half, 10)
        for i, (p, q) in enumerate(zip(marks, marks[1:])):
            slab([blue, trim, maroon, gold][i % 4], at, p+.1, q-.1, d, d+.25, .1, 1.15)


def newlands():
    field()
    # Railway Stand: a deep lower bank, an upper deck and roof trusses.
    a, b = -74, 79
    tier(east, a, b, 43, 1.5, 24, 1.05, .52, maroon)
    tier(east, a+1, b-1, 58, 18, 19, .98, .66, maroon)
    facade(east, a, b, 85, 32)
    roof(east, a, b, 49, 86, 33, 37)
    for s in bays(a+2, b-2, 9.4):
        foot, tip = spot(east, 84, s, 33.3), spot(east, 77, s, 38.3)
        beam(steel, foot, tip, .4, .4)
        beam(steel, tip, spot(east, 66, s, 35.3), .4, .4)
        beam(steel, foot, spot(east, 66, s, 35.3), .3, .3)
    beam(steel, spot(east, 77, a+2, 38.3), spot(east, 77, b-2, 38.3), .45, .45)
    for i, s in enumerate(bays(a+12, b-12, 14)):
        tube(steel, spot(east, 49.5, s, 37), spot(east, 49.5, s, 43), .09)
        slab(gold if i % 2 else blue, east, s, s+2.6, 49.45, 49.55, 41.2, 42.9)
    # Grand Stand: three banks, a windowed parapet band and stair towers.
    a, b = -69, 77
    tier(west, a, b, 43, 1.5, 15, 1.05, .42, maroon)
    tier(west, a+1, b-1, 52, 10.4, 15, .98, .6, maroon)
    tier(west, a+1, b-1, 61, 21, 10, .95, .62, maroon)
    slab(dark, west, a, b, 72, 78, -3, 27)
    slab(wall, west, a, b, 76, 79, 20.5, 28)
    slab(trim, west, a, b, 76, 80, 15.6, 16.6)
    slab(wall, west, a, b, 77, 79, -3, 4.5)
    for s in bays(a+3, b-3, 5):
        slab(glass, west, s-.9, s+.9, 78.9, 79.15, 23.7, 25.7)
        slab(glass, west, s-1.5, s+1.5, 77.9, 78.15, 17.6, 19.6)
        slab(wall, west, s-.35, s+.35, 77.5, 79.2, -3, 16)
    roof(west, a, b, 47, 80, 28, 33)
    for s in (a-2, -5, b+2):
        slab(wall, west, s-3.4, s+3.4, 74, 82.5, -3, 30.5)
        for z in range(4, 29, 4):
            slab(glass, west, s-1.1, s+1.1, 82.45, 82.65, z, z+1.6)
    # Danie Craven Stand: terrace, orange bank and five floors of suites.
    tier(south, -42, 42, 69, 1.2, 9, .95, .4, concrete)
    tier(south, -44, 44, 75.5, 6.6, 13, .98, .56, orange)
    boxes(south, -56, 56, 87, 112, 13.6, 5, 3.6, .9)
    facade(south, -56, 56, 116, 31)
    roof(south, -57, 57, 75, 117, 32, 38.5)
    # Signs read from the pitch, so each one runs to the viewer's right.
    lettering("NEWLANDS", 11, (0, 103, 34.42), -X, Y-Z*.155, blue)
    # Jan Pickard Stand: lower, with three floors and the big screen.
    tier(north, -42, 36, 69, 1.2, 15, .95, .5, orange)
    boxes(north, -45, 36, 83, 101, 9.4, 3, 3.6, .9)
    facade(north, -45, 36, 103.5, 21)
    roof(north, -46, 37, 73, 104.5, 21.5, 25)
    slab(dark, north, -12, 2, 77, 79.5, 26.5, 34.5)
    slab(blue, north, -11.2, 1.2, 76.8, 77, 27.4, 33.7)
    for s in (-11, 1):
        beam(steel, spot(north, 79.4, s, 34), spot(north, 88, s, 23.4), .35, .35)
        slab(steel, north, s-.3, s+.3, 77.5, 79, 23, 27)
    lettering("DANIE CRAVEN", 1.5, (40, 74.6, 38.05), -X, Z, trim, .05)
    lettering("JAN PICKARD", 1.5, (26, -72.6, 24.55), X, Z, trim, .05)
    # End walls close each cantilevered section above its terraces.
    for at, a, b, d, back, low, high in [(east, -74, 79, 62, 85, 32, 34), (west, -69, 77, 60, 79, 27, 29.5),
                                         (south, -56.5, 56.5, 91, 116, 31, 34.5), (north, -45.5, 36.5, 86, 103, 20.5, 22)]:
        for s in (a, b):
            sweep(wall, at, s-.4, s+.4, [(d, -3), (back, -3), (back, low), (d, high)])
    # Offices, ramps and suites that fill the four corners.
    corner([(-79, 78), (-73, 91), (-63, 100), (-57, 100), (-57, 84), (-62, 78)], 24)
    corner([(57, 80), (57, 101), (68, 91), (85, 86), (85, 80)], 21)
    corner([(-76, -70), (-71, -86), (-46, -103), (-46, -80), (-56, -70)], 18)
    corner([(37, -82), (37, -100), (58, -98), (72, -84), (85, -75), (52, -75)], 20.5)
    # Advertising screens fold around the two diagonal openings.
    slab(blue, south, -56, -47, 79, 79.5, 22, 31)
    beam(blue, (-56, 79, 26.5), (-62, 72, 26.5), .5, 9)
    slab(maroon, north, 50, 61, 74.5, 75, 23, 34)
    outline = [(-79, 78), (-73, 91), (-57, 116), (57, 116), (68, 91), (85, 86),
               (85, -75), (58, -98), (37, -104), (-46, -104), (-71, -86), (-79, -70)]
    # Per side: terrace foot, back wall, terrace top, roof edge, edge and eave heights.
    mesh("NewlandsStadium", site=4, outline=[v for p in outline for v in p],
         stands=[43, 80, 28, 47, 33, 28, 43, 86, 31, 49, 37, 33,
                 69, 117, 31, 75, 38.5, 32, 69, 104.5, 21, 73, 25, 21.5])


newlands()
bpy.ops.export_scene.gltf(filepath="models/cape/newlands.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Newlands:", len(objects[0].data.vertices), "vertices", list(objects[0].dimensions))

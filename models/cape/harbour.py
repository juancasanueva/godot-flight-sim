# Blender MCP payload. See README for the shared mesh builders.
# Each mesh has its own frame, in metres, and a heading that turns its X axis
# from east towards south. `solids` are contact boxes in that frame:
# west, east, north, south, bottom, top.
white = paint("Harbour crane white", "aaa9a4")
rust = paint("Harbour crane red", "8a3227")
navy = paint("Harbour crane blue", "2d4a6b")
steel = paint("Harbour steel", "7c7f80", .2)
slate = paint("Harbour slate", "3d4246")
concrete = paint("Harbour concrete", "8f8a7f")
brick = paint("Clock Tower red", "76352a")
trim = paint("Clock Tower white", "b3afa4")
glass = paint("Harbour window", "2c4350", .3)
dial = paint("Harbour dial lamp", "e8e2cf", light=1)
lamp = paint("Harbour mast lamp", "ffe6b8", light=5)


def crane(x, raised, color):
    """Ship-to-shore gantry: 30 m rail gauge, boom over the berth."""
    for i in sides:
        for y in (-34, -4):
            box(slate, x+i*9, y, 1.2, 7, 1.6, 2.4)
            beam(color, (x+i*9, y, 2), (x+i*7, y, 43), 1.5, 1.7)
        beam(color, (x+i*8.6, -34, 13), (x+i*8.6, -4, 13), 1.3, 1.6)
        beam(color, (x+i*8, -34, 13), (x+i*7.4, -4, 41), .8, .8)
        beam(color, (x+i*7, -4, 43), (x+i*2.6, -7, 70), 1.2, 1.3)
        beam(color, (x+i*7, -34, 43), (x+i*2.6, -7, 70), .8, .8)
        beam(color, (x+i*3, -54, 43.5), (x+i*3, -2, 43.5), 1.3, 2.4)
        beam(steel, (x+i*2.6, -7, 70), (x+i*3, -50, 45), .35, .35)
        tip = (x+i*3, 9, 100) if raised else (x+i*3, 56, 44)
        beam(color, (x+i*3, -2, 43.5), tip, 1.2, 2.2)
        middle = Vector((x+i*3, -2, 43.5)).lerp(Vector(tip), .62)
        beam(steel, (x+i*2.6, -7, 70), middle, .35, .35)
        if not raised:
            beam(steel, (x+i*2.6, -7, 70), (x+i*3, 52, 45), .35, .35)
    for y in (-34, -4):
        beam(color, (x-8, y, 43), (x+8, y, 43), 1.4, 1.8)
        beam(color, (x-8.8, y, 13), (x+8.8, y, 13), 1.2, 1.4)
    if not raised:
        for y in range(4, 56, 8):
            beam(color, (x-3, y, 44), (x+3, y, 44), .7, .9)
        box(rust, x, 55.5, 44, 7.6, 1.6, 2.6)
        box(slate, x, 24, 41, 5, 4, 2.4)
        for i in sides:
            tube(steel, (x+i, 24, 40), (x+i, 24, 22), .12, n=3)
        box(rust, x, 24, 21.4, 12.4, 2.6, .8)
    box(white, x, -42, 47.4, 9, 17, 5.4)
    box(navy, x, -33.4, 47.4, 9.1, .3, 1.4)
    box(lamp, x, -7, 70.8, 1, 1, 1)
    solids.extend([x-9, x+9, -36, -2, 40, 50, x-3, x+3, -10, -4, 50, 71])
    solids.extend([x-10, x+10, -36, -32, 0, 40, x-10, x+10, -6, -2, 0, 40])
    if raised:
        solids.extend([x-4, x+4, -2, 9, 42, 100])
    else:
        solids.extend([x-4, x+4, -2, 57, 41, 46])


def terminal():
    """The outer quay of the Ben Schoeman Dock. Containers are instanced in game."""
    for x, raised, color in [(-392, False, white), (-318, False, rust), (-205, True, white), (-96, False, navy),
                             (18, False, white), (104, False, rust), (236, True, navy), (352, False, white)]:
        crane(x, raised, color)
    for y in (-34, -4):
        box(steel, 0, y, .15, 940, .5, .3)
    box(slate, 0, .4, -.6, 950, .9, 3)
    # Rubber-tyred gantries straddle the stacks.
    for x, y in [(-380, -62), (-250, -88), (-130, -114), (-30, -62), (75, -140), (190, -88), (300, -114), (395, -166)]:
        for i in sides:
            for j in sides:
                box(slate, x+i*5, y+j*11.6, 1, 3, 1.3, 2)
                beam(navy, (x+i*5, y+j*11.6, 1.6), (x+i*4, y+j*11.6, 20), .8, .8)
            beam(white, (x+i*4, y-11.8, 20.6), (x+i*4, y+11.8, 20.6), 1.1, 1.7)
        box(white, x, y+3, 22, 5, 5, 2.4)
    for x in range(-420, 421, 120):
        for y in (-48.5, -178.5):
            tube(steel, (x, y, 0), (x, y, 34), .42, .22)
            tube(lamp, (x, y, 33.4), (x, y, 34.1), 1.7, n=8)
    # Container yard, then the ship that the game berths below the cranes.
    solids.extend([-446, 446, -176, -50, 0, 8, -172, 52, 3, 38, -8, 22])
    mesh("ContainerTerminal", site=6, heading=45.65, solids=list(solids))
    solids.clear()


def wheel():
    for s in sides:
        for i in sides:
            beam(white, (i*11, s*7, 0), (0, s*2.2, 21), .75, .95)
        beam(white, (-6, s*4.8, 9.6), (6, s*4.8, 9.6), .45, .45)
    tube(steel, (0, -3, 21), (0, 3, 21), 1.1, n=14)
    box(concrete, 0, 0, .7, 30, 17, 1.4)
    box(white, 0, 6, 2.6, 12, 4, 2.6)
    box(navy, 0, 8.1, 3.1, 11, .2, .8)
    mesh("CapeWheel", site=7, heading=20, solids=[-19.5, 19.5, -2, 2, 2.5, 40.5, -12, 12, -7, 7, 0, 4])
    # A separate rim about its own axle, so the game can turn it.
    for s in sides:
        for radius, width in [(18, .42), (15.4, .22)]:
            rim = [(radius*cos(tau*k/60), s*1.3, radius*sin(tau*k/60)) for k in range(60)]
            for k in range(60):
                beam(white, rim[k-1], rim[k], width, width)
        for k in range(30):
            a = tau*k/30
            beam(white, (cos(a), s*1.6, sin(a)), (18*cos(a), s*1.3, 18*sin(a)), .11, .11)
    for k in range(30):
        a = tau*k/30
        x, z = 18.9*cos(a), 18.9*sin(a)
        beam(white, (x, -1.5, z), (x, 1.5, z), .16, .16)
        loft(glass if k % 5 else rust, [ring(x, 0, z+h, r, r, 8) for h, r in [(-1.15, .7), (-.6, 1.1), (.5, 1.1), (1.1, .6)]])
        if k % 2:
            box(lamp, 17.6*cos(a), 0, 17.6*sin(a), .25, 2.8, .25)
    mesh("CapeWheelRim")


def octagon(color, r0, r1, z0, z1):
    loft(color, [ring(0, 0, z, r, r, 8, pi/8) for z, r in [(z0, r0), (z1, r1)]])


def clock_tower():
    octagon(concrete, 5.2, 5.2, -4, .8)
    octagon(brick, 4.6, 4.45, .8, 13.6)
    for z in (4.6, 8.7, 13.2):
        octagon(trim, 4.95, 4.95, z, z+.45)
    octagon(trim, 5.3, 5.3, 13.6, 14)
    octagon(slate, 5.2, .35, 14, 19.4)
    tube(trim, (0, 0, 19), (0, 0, 21.6), .16, .04)
    for k in range(8):
        a = tau*k/8
        out, along = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        corner = tau*k/8+pi/8
        tube(trim, (4.62*cos(corner), 4.62*sin(corner), .8), (4.5*cos(corner), 4.5*sin(corner), 13.6), .24)
        for z, w, h in [(1.8, .55, 2), (5.8, .5, 2.1)]:
            for size, color, reach in [(.22, trim, 4.24), (0, glass, 4.34)]:
                p = out*reach+Z*z
                arch = [p+along*((w+size)*cos(pi*j/6))+Z*(h+(w+size)*sin(pi*j/6)) for j in range(7)]
                loft(color, [[q+out*d for q in [p-along*(w+size)-Z*size, p+along*(w+size)-Z*size, *arch]] for d in (-.3, 0)])
        for color, r, reach in [(trim, 1.3, 4.28), (dial, 1.08, 4.36)]:
            disc = [out*reach+Z*11+along*(r*cos(tau*j/20))+Z*(r*sin(tau*j/20)) for j in range(20)]
            loft(color, [[q-out*.3 for q in disc], disc])
        for turn_by, length in [(1.2, .85), (2.9, .6)]:
            c = out*4.4+Z*11
            beam(slate, c, c+along*(length*cos(turn_by))+Z*(length*sin(turn_by)), .09, .12)
    mesh("ClockTower", site=8, heading=0, solids=[-4.6, 4.6, -4.6, 4.6, -1, 15.5, -2, 2, -2, 2, 15.5, 20])


def silo():
    """Zeitz MOCAA: grain elevator with pillowed glazing, beside its silos."""
    box(concrete, 9, 0, 13, 34, 29, 36)
    box(concrete, 9, 0, 0, 38.5, 33.8, 9)
    # Forty-two tubes; the outer ones shape the walls.
    for i in range(7):
        for j in range(6):
            if i in (0, 6) or j in (0, 5):
                x, y = -6.9+i*5.3, -13.6+j*5.44
                tube(concrete, (x, y, -5), (x, y, 31), 2.95, n=14)
    box(concrete, 9, 0, 32, 38.5, 33.5, 2.2)
    for x in (-2, 8, 18):
        for y in (-8, 0, 8):
            tube(glass, (x, y, 33), (x, y, 33.5), 2.2, n=16)
    box(concrete, 9, 0, 34.4, 37.5, .25, 1.4)
    tower = -20.4
    box(concrete, tower, 0, 27, 20.4, 33, 58)
    for s in sides:
        for k in range(5):
            y = -13.2+k*6.6
            box(concrete, tower+s*10.4, y+3.3, 28, .7, 1, 54)
        for k in range(4):
            box(concrete, tower-7.6+k*5.1-2.5, s*16.7, 28, 1, .7, 54)
    # Each pane bulges into a faceted pillow.
    def pillow(c, u, v, out, w, h):
        rings = []
        for scale, reach in [(1, 0), (.72, .75), (.3, 1.15)]:
            rings.append([c+out*reach+u*(i*w*scale)+v*(j*h*scale) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
        loft(glass, rings)
    for level in range(3):
        z = 38.5+level*6.2
        for s in sides:
            for k in range(5):
                pillow(Vector((tower+s*10.3, -13.2+k*6.6, z)), Y, Z, X*s, 2.7, 2.75)
            for k in range(3):
                pillow(Vector((tower-5+k*5.1, s*16.6, z)), X, Z, Y*s, 2, 2.75)
    for z in (35, 41.6, 47.8, 54.4):
        box(concrete, tower, 0, z, 21.6, 34.2, .9)
    box(slate, tower, 0, 56.6, 14, 20, 2.6)
    for s in sides:
        for k in range(8):
            box(glass, -5+k*4.2, s*16.8, 1.9, 2.6, .5, 3.6)
    mesh("SiloMuseum", site=9, heading=-6.5, solids=[-31, 31, -17, 17, -6, 35, -32, -9, -18, 18, 35, 58])


solids = []
terminal()
wheel()
clock_tower()
silo()
bpy.ops.export_scene.gltf(filepath="models/cape/harbour.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Harbour:", [(o.name, len(o.data.vertices)) for o in objects])

# Blender MCP payload. See README for the shared mesh builders.
# Small parts that the game repeats along the beaches and above São Conrado.
# Materials named "cloth" take the colour of each instance.
cloth = paint("Rio cloth", "ffffff")
canvas = paint("Rio canvas white", "e6e2d8")
pole = paint("Rio aluminium", "b4b6b5", .3)
skin = paint("Rio skin", "8a5a3c")
hair = paint("Rio hair", "2a211c")
suit = paint("Rio flying suit", "2b3340")
roofing = paint("Rio kiosk roof", "d9d6cd")
glazing = paint("Rio kiosk window", "39565c", .3)
timber = paint("Rio kiosk deck", "7f6248")
cement = paint("Rio lifeguard post", "c5bfb2")
orange = paint("Rio lifeguard orange", "c65a1e")
bulb = paint("Rio kiosk lamp", "ffe2b0", light=4)


def umbrella():
    tube(pole, (0, 0, -.2), (0, 0, 2.25), .035, n=4)
    for k in range(8):
        a, b = tau*k/8, tau*(k+1)/8
        rim = [(1.25*cos(q), 1.25*sin(q), 1.82) for q in (a, b)]
        loft(cloth if k % 2 else canvas, [[(0, 0, 2.3), *rim], [(0, 0, 2.22), *[(x, y, z-.07) for x, y, z in rim]]])
    for x, y in [(.7, 1.35), (-.75, 1.2)]:
        box(cloth, x, y, .05, .75, 1.8, .06)
        beam(canvas, (x, y-.55, .1), (x, y-1.0, .62), .6, .05)
    mesh("BeachUmbrella")


def bather():
    for s in sides:
        beam(skin, (s*.1, 0, 0), (s*.09, 0, .82), .13, .14)
        beam(skin, (s*.25, 0, 1.38), (s*.33, .05, .85), .08, .09)
    box(cloth, 0, 0, .92, .34, .2, .26)
    box(skin, 0, 0, 1.22, .38, .2, .38)
    box(skin, 0, 0, 1.54, .17, .18, .24)
    box(hair, 0, -.02, 1.67, .19, .2, .1)
    mesh("Bather")


def hang_glider():
    # Nose to the north; wing span of ten metres.
    nose, tail = (0, -1.7, .12), (0, 1.5, .1)
    for s in sides:
        tip, trail, root = (s*5, .95, .36), (s*4.5, 1.45, .3), (0, 1.1, .28)
        loft(cloth, [[nose, tip, trail, root], [(x, y, z-.05) for x, y, z in (nose, tip, trail, root)]])
        stripe_a, stripe_b = (s*1.5, -.90, .24), (s*2.5, -.38, .29)
        loft(canvas, [[stripe_a, stripe_b, (s*2.3, 1.28, .33), (s*1.4, 1.2, .32)],
                      [(x, y, z-.09) for x, y, z in (stripe_a, stripe_b, (s*2.3, 1.28, .33), (s*1.4, 1.2, .32))]])
        tube(pole, nose, tip, .05, n=4)
        tube(pole, (0, -.1, .1), (s*.75, -.35, -1.55), .025, n=3)
        tube(pole, (s*.75, -.35, -1.55), (s*3.2, .1, .2), .012, n=3)
    tube(pole, nose, tail, .04, n=4)
    tube(pole, (-.75, -.35, -1.55), (.75, -.35, -1.55), .025, n=3)
    beam(suit, (0, -.7, -1.05), (0, 1.15, -1.0), .42, .36)
    box(orange, 0, -.95, -1.02, .25, .28, .26)
    for s in sides:
        beam(suit, (s*.2, -.6, -1.05), (s*.35, -.4, -1.5), .1, .1)
    mesh("HangGlider")


def paraglider():
    # The canopy arches over the pilot, who hangs at the origin.
    cells = 14
    for k in range(cells):
        rings = []
        for j in (k, k+1):
            t = 2*j/cells-1
            a = t*1.02
            chord = 1.35*(1-.62*t**4)
            x, z = 5.6*sin(a), 1.2+5.6*cos(a)
            rings.append([(x, -chord, z), (x*1.03, -chord*.4, z+.28), (x, chord, z+.05), (x*.985, -chord*.4, z-.06)])
        loft(cloth if k % 4 < 2 else canvas, rings)
    for t in (-.9, -.55, -.2, .2, .55, .9):
        a = t*1.02
        for y in (-.8, .6):
            tube(pole, (5.6*sin(a), y, 1.2+5.6*cos(a)), ((.25 if t > 0 else -.25), 0, .25), .014, n=3)
    beam(suit, (0, .2, .3), (0, .1, -.4), .42, .34)
    beam(suit, (0, .1, -.4), (0, -.85, -.45), .36, .22)
    box(orange, 0, .16, .46, .24, .25, .26)
    mesh("Paraglider")


def kiosk():
    """One of the glass kiosks along the Copacabana promenade."""
    box(timber, 0, 0, .1, 15, 6.6, .3)
    for s in sides:
        box(glazing, s*4.4, 0, 1.6, 4.2, 3.4, 2.7)
        box(roofing, s*4.4, 0, 3.15, 5.4, 5, .26)
        for y in (-2.1, 2.1):
            tube(pole, (s*6.6, y, .2), (s*6.6, y, 3.1), .06, n=5)
        for x in (1.2, 6.9):
            loft(cloth, [ring(s*x, 2.6, z, r, r, 6) for z, r in [(2.3, 1.3), (2.75, .08)]])
            tube(pole, (s*x, 2.6, .2), (s*x, 2.6, 2.6), .03, n=4)
        box(bulb, s*4.4, 1.8, 2.94, 3.6, .12, .1)
    box(cement, 0, 0, 1.4, 3, 2.4, 2.6)
    box(roofing, 0, 0, 2.85, 4, 3.2, .2)
    mesh("Kiosk")


def lifeguard():
    box(cement, 0, 0, 1.6, 4.6, 3.4, 3.4)
    box(cement, 0, 0, 5.2, 3, 3, 4)
    box(cement, 0, 0, 7.4, 5.4, 4.6, .4)
    box(glazing, 0, 0, 8.5, 3.6, 3, 1.8)
    box(cement, 0, 0, 9.6, 5, 4.2, .35)
    box(orange, 0, 1.55, 5, 1.6, .12, 1.8)
    for s in sides:
        beam(pole, (s*2.6, -2.2, 8.3), (s*2.6, 2.2, 8.3), .06, .06)
    tube(pole, (1.8, 0, 9.7), (1.8, 0, 13), .05, n=4)
    box(orange, 1.2, 0, 12.6, 1.2, .05, .7)
    mesh("LifeguardPost")


umbrella()
bather()
hang_glider()
paraglider()
kiosk()
lifeguard()
bpy.ops.export_scene.gltf(filepath="models/rio/shore.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Shore:", [(o.name, len(o.data.vertices)) for o in objects])

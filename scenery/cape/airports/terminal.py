"""FACT in the shared Blender MCP terminal kit. See README.md for the loader.

Layout adapted from © OpenStreetMap contributors (ODbL), relation 8083063.
Coordinates are metres east and south of (18.604, -33.974).
"""
from pathlib import Path

output = Path("scenery/cape/airports")
runway = radians(-14.7)


def central():
    # The central processing hall links both concourses. Curved clerestories
    # alternate with shallow steel valleys on top of the glazed facade.
    with frame(-501, -673):
        gallery(0, 0, 118, 180, 18)
        for bay in range(5):
            y = (bay - 2) * 36
            section = [(i * 3, 20 + 6 * (1 - (i/6)**2)) for i in range(-6, 7)]
            for x, width, material in [(-34, 55, ivory), (0, 12, sky), (34, 55, ivory)]:
                loft(material, [[(x + side*width/2, y + v, z)
                                 for v, z in section]
                                + [(x + side*width/2, y + v, z - .6)
                                   for v, z in reversed(section)] for side in sides])
            for side in sides:
                for x in (6, 61):
                    for (a, h), (b, k) in zip(section, section[1:]):
                        beam(silver, (side*x, y+a, h), (side*x, y+b, k), .85, .9)
                for end in (-16, 16):
                    beam(white, (side*59, y+end, .5), (side*61, y+end, 21), 1.6, 1.2)
        bounds[-1][4] = 26


def parkade(x, y, w, d, floors):
    with frame(x, y):
        bounds.append([0, 0, w, d, floors*3.4, 0])
        box(shadow, 0, 0, floors*1.65, w-3, d-3, floors*3.3)
        for i in range(floors):
            box(cement, 0, 0, (i+1)*3.4-.5, w, d, 1)
        for side in sides:
            for i in range(5, d, 11):
                box(white, side*(w/2-.6), i-d/2, floors*1.7, 1, 1, floors*3.4+.2)
                if i % 4:
                    box(lamp, side*(w/2-1.3), i-d/2+3, 5, .6, 4, .45)
            for i in range(6, d-5, 6):
                if i % 30:
                    box([white, ocean, silver, shadow][(i//6) % 4],
                        side*(w/2-5), i-d/2, floors*3.4+.65, 4.3, 2, 1.4)


def control():
    with frame(-562, 178):
        bounds.append([0, 0, 19, 19, 49, 0])
        tube(cement, (0, 0, 0), (0, 0, 37), 6, 4.5, 12)
        for i in range(12):
            with frame(0, 0, i*pi/6):
                beam(white, (6, 0, .1), (4.5, 0, 36), 1, 1)
                beam(silver, (7, 0, 40), (9, 0, 45), .52, .5)
                if i % 3 == 0:
                    tube(red, (9, 0, 46), (9, 0, 47), .44)
        tube(ocean, (0, 0, 36), (0, 0, 39), 5, 9.4, 12)
        tube(white, (0, 0, 39), (0, 0, 40), 9.6, 9.6, 12)
        tube(teal, (0, 0, 40), (0, 0, 45), 7, 9, 12)
        tube(white, (0, 0, 45), (0, 0, 46), 10, 10, 12)
        tube(navy, (0, 0, 46), (0, 0, 49), 7, 5.5, 12)
        tube(silver, (0, 0, 49), (0, 0, 56), .35)
        tube(red, (0, 0, 56), (0, 0, 57), .5)
    mesh("CapeControlTower")


with frame(0, 0, runway):
    central()
mesh("CentralTerminal")
with frame(0, 0, runway):
    gallery(-479, -916, 63, 311, 14)
    gallery(-485, -473, 76, 207, 15)
    gallery(-462, -323, 28, 93, 10)
mesh("InternationalAndDomestic")
with frame(0, 0, runway):
    parkade(-594, -949, 72, 388, 5)
    parkade(-575, -480, 59, 202, 6)
mesh("Parkades")
with frame(0, 0, runway):
    for x, y, width, depth in [
            (-448, 944, 138, 108), (-414, 1101, 116, 56), (-507, 149, 45, 37),
            (-578, 206, 47, 42), (-810, 250, 58, 31), (-789, 490, 65, 36)]:
        with frame(x, y, pi/2):
            works(width, depth, width*.09 + 6, hangar=True)
    with frame(-524, -1302, pi/2):
        works(152, 100, 14)
mesh("HangarsAndFreight")
control()

bpy.ops.export_scene.gltf(filepath=str(output / "fact.glb"), use_selection=True,
                          export_animations=False)
with (output / "fact_bounds.json").open("w") as f:
    json.dump([[round(v, 2) for v in b[:5]]+[round(b[5], 6)] for b in bounds],
              f, separators=(",", ":"))
    f.write("\n")
print("FACT:", len(objects), "objects;", len(bounds), "bounds;",
      sum(len(obj.data.vertices) for obj in objects), "vertices")

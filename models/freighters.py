"""Bay shipping lane. Build in a fresh background Blender from the project root."""
import random
import sys
from math import ceil

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, "models")
from service import (X, Y, Z, box, charcoal, ellipse, finish, form, glass, label, led,
                     loft, orange, paint, part, pipe, rod, rubber, sides, steel,
                     tail, white)

ocean = paint("Pacific blue", "174263")
oxide = paint("Iron oxide", "97352a")
boot = paint("Boot topping", "202d34")
red = paint("Antifouling", "bb4430")
teal = paint("Deck enamel", "397365")
sand = paint("Deck ochre", "dfa033")
umber = paint("Hatch primer", "793b30")
green = paint("Starboard light", "00ff33", glow=2)
lamp = paint("Floodlight", "ffdc99", glow=2)
unlit = paint("Dark glass", "213543", .2)
cream = paint("House trim", "b6c1bd")
containers = [paint("Intermodal " + c, c) for c in (
    "aa3929", "8f3326", "de692c", "286190", "20425e", "19847f", "b44831",
    "e2dfcd", "487367", "993d31", "c49237", "5885a1", "3e5964", "e6e5d9")]


def rail(a, b, color=white):
    a, b = Vector(a), Vector(b)
    count = ceil((b-a).length / 3.6)
    for h in (.48, 1.05):
        rod(color, a+Z*h, b+Z*h, .055, n=5)
    for i in range(count+1):
        p = a.lerp(b, i/count)
        rod(color, p, p+Z*1.07, .065, n=5)


def walkway(s):
    x = s*16.5
    for offset in (-.58,.58):
        box(sand,(x+offset,2,12.035),(.11,144,.055))
    for d in range(-60,61,24):
        rod(cream,(x,d,12),(x,d,15.8),.085,n=6)
        box(boot,(x,d,15.8),(.65,1.1,.22))
        box(lamp,(x,d,15.61),(.62,1.02,.18))
        for side in sides:
            box(white,(x,d+side*1.4,12.06),(1.2,.16,.08))
    for d in (-45,0,45):
        for i in range(6):
            box(sand,(x,d+i*.38,12.045),(1.12,.15,.07))


# Longitudinal stations: aft coordinate, half-beam on deck and at the waterline.
# The knuckle flares above a much finer entry, and the transom overhangs the keel.
frames = [(-112,.18,.05), (-110,3.8,.65), (-105,7.6,2.4), (-98,11.4,6.3),
          (-88,14.9,11.5), (-78,16.9,15.2), (-67,17.5,17.1), (-56,17.5,17.5),
          (71,17.5,17.5), (86,17.5,16.8), (98,17.3,14), (107,16.7,10),
          (111,15.5,6), (112,13.4,3)]


def section(h):
    side = []
    for d, deck, wl in frames:
        x = wl + (deck-wl) * max(0, h/12)**.82
        x *= 1 - .25 * max(0, -h/8)**3
        rake = max(0, (d-91)/21)**2 * max(0, 5-h) * 1.3
        sheer = max(0, (-d-76)/36)**2 * max(0, h/12) * 3.6
        side.append((x, d-rake, h+sheer))
    return side + [(-x, d, z) for x, d, z in reversed(side)]


def hull(paintwork, deck, line, name):
    # A single closed skin; material changes occur only along station rings.
    heights = [-8, -5, -2, .95, 1.65, 5, 9.5, 11.6, 12]
    start = len(finish)
    loft(paintwork, [section(h) for h in heights])
    count = 2*len(frames)
    for i, material in enumerate([red, red, red, boot, paintwork, paintwork, paintwork, boot]):
        finish[start+i*count:start+(i+1)*count] = [(material, True)]*count
    finish[-1] = (deck, False)
    loft(red, [ellipse((0,d,-3.6),X*w,Z*h) for d,w,h in [
        (-112,.38,.55),(-111,1.8,2),(-108,2.7,2.9),(-103,3.45,3.3),(-97,4,3.6)]])
    edge = section(12)[:len(frames)]
    for s in sides:
        walkway(s)
        for a,b in zip(edge, edge[1:]):
            rail((s*a[0], a[1], a[2]), (s*b[0], b[1], b[2]), cream)
        label(line, (s*17.54, 2, 6.9), 6.9, white, -s*Y)
        label(name, (s*17.54, -59, 9), 1.65, white, -s*Y)
        for d in (-54, 54):
            for i in range(13):
                box(white, (s*17.53, d, 1.9+i*.42), (.055, .75 if i%2 else .38, .11))
        for d in (-67,-49,-31,31,49,67):
            box(charcoal, (s*17.5,d,11), (.12,1.7,.58))
        # Anchors, hawse lips, crown and twin flukes.
        p = Vector((s*10.4,-98,11.55))
        axis = Vector((s,-.45,-.28))
        rod(steel, p-axis*.6, p+axis*.4, 1.04)
        rod(rubber, p+axis*.4, p+axis*.5, .82)
        rod(boot, p+axis*.52, p-Z*2.35, .29)
        for end in sides:
            pipe(boot,.24,p-Z*2.35,p+Y*end-Z*2.1,p+Y*end*1.42-Z*1.35)
        for d in (-92, 102):
            h = 12.94 if d < 0 else 12
            x = s*7
            box(boot, (x,d,h+.22), (4.4,3.6,.45))
            for k in (-1.6,0,1.6):
                rod(cream,(x+k-.12,d,h+1.3),(x+k+.12,d,h+1.3),1.16)
            rod(charcoal, (x-2.1,d,h+1.3),(x+2.1,d,h+1.3),.81)
            for k in (-1,1):
                rod(boot, (x+k,d+4,h-1),(x+k,d+4,h+1.1),.35)
                rod(steel,(x+k,d+4,h+1.1),(x+k,d+4,h+1.25),.48)
        rod(charcoal,(x,-92,14),(s*8.6,-99,13.93),.23)
        rod(boot,(s*8.6,-99,13.7),(s*8.6,-99,14.18),.68)
    box(cream,(0,-86,13.06),(6.1,4.7,1.7),.26)
    box(boot,(0,-86,14),(6.28,4.9,.26))
    for i in range(5):
        box(steel,(0,-87.8+i*.87,14.18),(5.9,.14,.12))
    rail((-13.4,112,12),(13.4,112,12))
    label(name,(0,112.08,9.3),2.1,white)
    label("SAN FRANCISCO",(0,112.08,7.3),1.15,white)


def mast(d, h, height):
    rod(white,(0,d,h),(0,d,h+height),.46,.13)
    for s in sides:
        rod(white,(2.3*s,d+1,h),(0,d,h+height*.63),.14)
    for fraction, width in ((.46, 9), (.77, 5)):
        z = h + height*fraction
        box(cream,(0,d,z),(width,.66,.23))
        for s in sides:
            rod(white,(s*width*.43,d,z),(s*width*.43,d,z+1.47),.064)
    box(led,(0,d-.4,h+height*.64),(.58,.68,.71))
    rod(tail,(0,d,h+height),(0,d,h+height+.6),.32)


def house(d, accent, name):
    rng = random.Random(name)
    for i in range(5):
        h = 12 + i*3.1
        box(white,(0,d,h+1.55),(21,15,3.1))
        box(cream,(0,d,h+3.03),(23,16.8,.24))
        for s in sides:
            rail((s*11.37,d-8.3,h+3.1),(s*11.37,d+8.3,h+3.1))
            for k in range(-2,3):
                box(rng.choice([glass,unlit]),(s*10.54,d+k*2.68,h+1.9),(.14,1.3,.96))
            for k in range(-4,5):
                box(rng.choice([glass,unlit]),(k*2.24,d+s*7.52,h+1.9),(1.23,.12,.95))
            # Exposed stairs behind the accommodation block.
            for k in range(9):
                box(steel,(s*(10.3-k*.36),d+8.48,h+k*.34+.24),(.42,1.46,.14))
            rod(white,(s*10.3,d+9.14,h+1.2),(s*7.42,d+9.14,h+4.3),.055)
    h = 27.5
    box(teal,(0,d-2,h),(34.5,11,.46))
    for z, w, length in [(h+.7,27,9),(h+2.1,28,10)]:
        loft(white if w==27 else glass, [[(s*(w*.5+r),d-2+t*(length*.5+r),z+k)
              for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]] for r,k in [(-.45,-.78),(.45,.78)]],False)
    for i in range(-8,9):
        for s in sides:
            rod(white,(1.64*i,d-2+s*4.55,h+1.32),(1.64*i,d-2+s*5.45,h+2.88),.09,n=5)
    box(white,(0,d-2,h+3),(29.7,11.45,.42))
    for s in sides:
        box(white,(s*15.25,d-7,h+.69),(4,.32,1.45))
        box(cream,(s*17,d-2,h+.72),(.32,10,1.4))
        box(tail if s < 0 else green,(s*17.21,d-6,h+1.65),(.55,.95,.62))
        rail((s*14.55,d-7.5,h+3.2),(s*14.55,d+3.5,h+3.2))
        rod(steel,(s*9,d-2,h+3),(s*9,d-2,h+4.7),.68)
        form(white,[(s*9,d-2,h+z,r,r) for z,r in [(4,.8),(5,1.37),(5.8,1.27),(6.5,.75),(6.7,.2)]])
        for k in range(3):
            rod(white,(s*(4+k),d+2,h+3.2),(s*(4+k),d+2,h+7-k*.7),.07)
        x = s*13.4
        for offset in (-3,3):
            pipe(cream,.23,(s*11,d+offset,18),(s*12,d+offset,22),(x,d+offset,22),(x,d+offset,19))
        loft(orange,[ellipse((x,d+y,18.3),X*w,Z*z) for y,w,z in
                     [(-4.6,.12,.3),(-2.8,1.4,1.26),(2.8,1.4,1.26),(4.5,.5,.75)]])
        box(unlit,(x,d+.9,19.5),(2.37,2,.75),.18)
        box(orange,(x,d+.9,19.95),(2.4,2.1,.24))
        for y in (d-6,d+6):
            box(white,(s*12.1,y,14.5),(1.8,1.8,5.1))
            for k in range(4):
                box(charcoal,(s*13.05,y,15+k*.46),(.15,1.53,.24))
    rail((-14.5,d-7.6,h+3.2),(14.5,d-7.6,h+3.2))
    mast(d-2,h+3,13)
    box(white,(0,d-4,36),(5.7,1.1,.38))
    rod(steel,(0,d-2,35.9),(0,d-4,35.9),.24)
    box(white,(0,d+13,17),(13,9,10),.3)
    for s in sides:
        for i in range(9):
            box(charcoal,(s*6.53,d+13,17+i*.43),(.12,6.6,.22))
            box(charcoal,(s*3.48,d+17.52,17+i*.43),(4.35,.13,.22))
        rail((s*6.36,d+8.7,22),(s*6.36,d+17.36,22))
        box(lamp,(s*5.2,d+17.61,21.6),(1,.32,.38))
    rail((-6.36,d+17.36,22),(6.36,d+17.36,22))
    for i in range(24):
        box(steel,(0,d+17.76,12.4+i*.42),(.91,.16,.09))
    for s in sides:
        rod(boot,(s*.4,d+17.76,12),(s*.4,d+17.76,23),.064)
    box(accent,(0,d+13,26),(8,6.5,10),.6)
    box(boot,(0,d+13,31),(8.2,6.7,2.5),.44)
    for s in sides:
        label(name,(s*4.06,d+13,26),3.7,white,-s*Y)
        for k in range(3):
            x = s*(1.07+k*1.1)
            rod(charcoal,(x,d+13,32),(x,d+13,34.4-k*.55),.53)
            rod(rubber,(x,d+13,34.4-k*.55),(x,d+13,34.47-k*.55),.42)


def liner():
    hull(ocean, teal, "P A C I F I C    T R A D E", "MARIN STAR")
    house(71, oxide, "PT")
    mast(-102,13,13)
    rng = random.Random(1701)
    # Forty-foot units on hatch covers. Detail only the exposed faces.
    for bay in range(11):
        d = -75 + 12.85*bay
        rows = 10 if bay == 0 else 12
        box(boot,(0,d,12.45),(rows*2.52,12.45,.9))
        height = rng.choice([3,4,4,5]) if bay else 2
        for row in range(rows):
            x = (row-(rows-1)/2)*2.52
            levels = height - int(row in (0,rows-1) and height>=4)
            if row in (2,3,7,8) and bay in (1,5,7,8,10):
                levels -= 1
            for level in range(levels):
                h = 14.24+level*2.69
                color = rng.choice(containers)
                box(color,(x,d,h),(2.44,12.17,2.59))
                if row in (0,rows-1):
                    s = 1 if x > 0 else -1
                    for y in (-5.91,5.91):
                        box(boot,(x+s*1.22,d+y,h),(.09,.17,2.59))
                    if rng.random() < .32:
                        label(rng.choice(["PACIFIC","BAY","SEAWAY"]),(x+s*1.26,d,h),.9,white,-s*Y)
                if bay in (0,10) or level == levels-1:
                    end = d + (-6.1 if bay == 0 else 6.1)
                    for dx in (-.81,-.14,.14,.81):
                        box(cream,(x+dx,end,h),(.061,.08,2.3))
                    box(white,(x+.53,end,h+.67),(.34,.1,.4))
        for s in sides:
            for k in (-5.6,5.6):
                rod(steel,(s*16.36,d+k,12.1),(s*15.09,d+k,16.3),.085)
    for s in sides:
        for i in range(3):
            box(teal,(s*(3+4*i),92,13.4),(3.8,12,2.78))
            box(cream,(s*(3+4*i),92,14.86),(3.9,12,.18))
    part("MarinStar")


def crane(d):
    rod(white,(0,d,12),(0,d,21.5),2.95,2.32,20)
    rod(boot,(0,d,21.5),(0,d,22.2),2.66,n=20)
    box(sand,(0,d+1,25.9),(5.6,6.6,7.8),.29)
    box(cream,(2.81,d-1,26),(2.1,3.8,3.1),.2)
    box(unlit,(2.81,d-1.42,26.4),(2.2,3.1,1.56))
    box(sand,(2.81,d-1,27.7),(2.34,4,.28))
    for s in sides:
        for i in range(20):
            box(steel,(s*2.85,d,12.54+i*.47),(.11,1,.1))
        for k in (-.5,.5):
            rod(cream,(s*2.85,d+k,12),(s*2.85,d+k,22.4),.065)
        rail((s*3.4,d-3,22.4),(s*3.4,d+4.4,22.4),sand)
        box(sand,(s*3.05,d+.67,22.28),(1,8,.22))
        for k in range(6):
            box(boot,(s*2.81,d+2,24.7+k*.47),(.1,2.4,.22))
        for y in (-1.68,3.7):
            rod(sand,(s*2,d+y,29),(s*1.1,d+1.4,34),.37)
        for y in (1,1.7):
            rod(boot,(s*1.06,d+y,34),(s*.59,d-25,24.6),.077,n=5)
    rod(charcoal,(-1.6,d+1.4,34),(1.6,d+1.4,34),.71)
    loft(sand, [[(s*w,d+y,z+t*r) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]]
                for y,z,w,r in [(-1.7,23,1.8,.78),(-7,23.4,1.4,1.27),(-25,24.6,.67,.67)]],False)
    rod(boot,(-.84,d-25,24.6),(.84,d-25,24.6),.69)
    for s in sides:
        rod(charcoal,(s*.56,d-25,24.6),(s*.24,d-25,20),.065,n=6)
    box(sand,(0,d-25,20),(.88,.9,1.4),.15)
    rod(steel,(0,d-25,19.5),(0,d-25,15.2),.12)


def bulker():
    hull(oxide, umber, "G O L D E N    B U L K", "POINT REYES")
    house(80, ocean, "GB")
    mast(-102,13,11)
    for i in range(5):
        d = -68 + 30*i
        box(boot,(0,d,13.26),(24.8,24,2.52))
        for s in sides:
            box(oxide,(s*6,d,14.77),(11.87,23.9,.86),.18)
            for k in range(14):
                box(umber,(s*6,d-11.24+k*1.73,15.2),(11.7,.23,.18))
            for k in range(6):
                box(sand,(s*12.44,d-10+k*4,14.1),(.62,.44,1.15))
        label(str(i+1),(0,d-12.06,13.45),2.4,white)
        if i < 4:
            crane(d+15)
    for s in sides:
        for k in range(3):
            x = s*(13.54+k*.64)
            rod(cream if k else sand,(x,-84,12.76),(x,70,12.76),.22,n=8)
        for d in range(-80,71,5):
            box(boot,(s*14.1,d,12.34),(2.6,.24,.68))
        for d in (-90,69,96):
            box(cream,(s*10.4,d,13.4),(2.1,2.3,3.4))
            box(sand,(s*10.4,d,15.16),(2.4,2.6,.35))
    part("PointReyes")


def bake(ship):
    # Keep editable materials in the .blend but ship a single draw surface.
    # Vertex alpha is a finish code, never transparency (see freighter.gdshader).
    mesh = ship.data
    finishes = {tail:0, green:0, led:0, lamp:.15, glass:.5, oxide:.8, ocean:.8, red:.8}
    finishes.update(dict.fromkeys(containers,.9))
    colors = mesh.color_attributes.new(name="Finish",type="FLOAT_COLOR",domain="CORNER")
    for face in mesh.polygons:
        material = mesh.materials[face.material_index]
        rgba = (*material.diffuse_color[:3], finishes.get(material,1))
        for i in face.loop_indices:
            colors.data[i].color = rgba
    mesh.materials.clear()
    print(ship.name, sum(len(p.vertices)-2 for p in mesh.polygons), "triangles")


liner()
bulker()
# Lay them side by side for editing, then centre each mesh for the route pivot.
for ship, x in zip(bpy.context.scene.objects, (-32,32)):
    ship.location.x = x
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 185
        area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath="models/source/Freighters.blend", compress=True, copy=True)
for ship in bpy.context.scene.objects:
    ship.location.x = 0
    bake(ship)
bpy.ops.export_scene.gltf(filepath="models/freighters.glb", export_format="GLB",
                          export_materials='NONE', export_vertex_color='ACTIVE')

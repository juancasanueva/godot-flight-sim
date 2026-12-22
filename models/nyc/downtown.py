# Blender payload: Lower Manhattan, the Jersey City shore and Downtown Brooklyn.
blue = wall("8d9ca6", 4.05, 1.5, .94, .80, .50, "2f4f66", "567084", 1)
silver_ = wall("aebac0", 4.05, 1.5, .95, .84, .54, "55717f", "8da0aa", 1)
piers = wall("c0b396", 3.7, 2.5, .46, .56, .08, "1b2228", "7a7260", .7)


def one_world():
    """A cube that turns through 45 degrees into its own parapet."""
    fins = wall("aeb8bc", 6., 1.2, .62, .96, .40, "6f8791", "c4cdd0", .4)
    block(fins, -32, 32, -32, 32, -5, 57, True)
    top = 417.
    # Eight tall triangles: the corners of the base become the roof's midpoints.
    base = [(-32, -32), (32, -32), (32, 32), (-32, 32)]
    roof = [(0, -32), (32, 0), (0, 32), (-32, 0)]
    crystal = wall("9fb2be", 4.05, 1.52, .97, .90, .60, "4a6c84", "6f8b9c", 1)
    for k in range(4):
        a, b, t, nxt = base[k], base[(k+1) % 4], roof[k], roof[(k+1) % 4]
        start = len(points)
        points.extend([(*a, 57), (*b, 57), (*t, top), (*nxt, top)])
        faces.extend([(start, start+1, start+2), (start+1, start+3, start+2)])
        colors.extend([crystal, crystal])
        beam(chrome, (*a, 57), (*t, top), .9, .9)
        beam(chrome, (*b, 57), (*t, top), .9, .9)
    prism(gear, [(x*.995, y*.995) for x, y in roof], top-1, top)
    for z in (57, 414.6):
        ring_ = base if z < 100 else roof
        for p, q in zip(ring_, ring_[1:]+ring_[:1]):
            beam(chrome, (*p, z+.6), (*q, z+.6), .8, 1.6)
    for z0, z1, w in [(57, 180, 31), (180, 300, 27), (300, 417, 23)]:
        solid(-w, w, -w, w, z0, z1)
    # Broadcast rings, stays and the mast with its beacon.
    block(gear, -9, 9, -9, 9, 417, 422)
    for z in (421, 427, 433):
        tube(gear, (0, 0, z), (0, 0, z+.7), 19, 19, 28)
        tube(void, (0, 0, z+.7), (0, 0, z+.8), 17, 17, 28)
        for k in range(14):
            a = tau*k/14
            beam(steel, (18.6*cos(a), 18.6*sin(a), 417), (18.6*cos(a), 18.6*sin(a), 434), .35, .35)
    for z0, z1, r0, r1 in [(417, 445, 2.4, 2.2), (445, 480, 2.0, 1.7), (480, 512, 1.5, 1.2), (512, 536, 1., .5)]:
        tube(white, (0, 0, z0), (0, 0, z1), r0, r1, 10)
        tube(steel, (0, 0, z1-.6), (0, 0, z1), r0+.7, r0+.7, 10)
    for k in range(6):
        a = tau*k/6
        tube(steel, (18*cos(a), 18*sin(a), 434), (0, 0, 478), .16, n=4)
    tube(cool, (0, 0, 536), (0, 0, 540), .9, .6, 8)
    tube(beacon, (0, 0, 540), (0, 0, 541.4), .8)
    solid(-3, 3, -3, 3, 417, 541)
    stand("OneWorld")


def seven_wtc():
    plan = [(-24, 23), (-25, -41), (25, -23), (25, 41)]
    prism(silver_, plan, -5, 222)
    prism(clear, [(x*.99, y*.99) for x, y in plan], 222, 226)
    solid(-24, 24, -26, 26, -5, 226)
    solid(-24, -4, -38, -26, -5, 226)
    solid(4, 24, 26, 38, -5, 226)
    stand("SevenWTC")


def three_wtc():
    """Stepped glass with the load carried outside as K-braces."""
    block(blue, -47, 47, -29, 29, -5, 58, True)
    for x0, x1, y0, y1, z0, z1 in [(-14, 45, -24, 14, 58, 268), (-12, 40, -20, 24, 58, 300), (-10, 38, -19, 13, 268, 326)]:
        block(blue, x0, x1, y0, y1, z0, z1, True)
        block(steel, x0-.2, x1+.2, y0-.2, y1+.2, z1-1.6, z1+.3)
    for y in (-24.6, 24.6):
        z, x0, x1 = 58, -12, 40
        while z < 296:
            m = (x0+x1)/2
            high = min(z+38, 300 if y > 0 else 268)
            for a, b in (((x0, z), (m, high)), ((x1, z), (m, high))):
                beam(chrome, (a[0], y, a[1]), (b[0], y, b[1]), 1.2, .7)
            beam(chrome, (x0, y, high), (x1, y, high), .8, .7)
            z = high
            if high in (268, 300):
                break
    for x in (-13, 41):
        for y in (-23, 23):
            beam(steel, (x, y, 300), (x, y, 318), .7, .7)
    plant(-4, 30, -12, 6, 326, 3)
    stand("ThreeWTC")


def four_wtc():
    """Fumihiko Maki's mirror: a parallelogram below, a trapezoid above."""
    block(silver_, -40, 40, -30, 30, -5, 22, True)
    low = [(-30, -28), (18, -26), (32, 28), (-24, 28)]
    high = [(-26, -28), (18, -26), (31, 28), (4, 28)]
    prism(silver_, low, 22, 210)
    prism(silver_, high, 210, 295)
    prism(steel, [(x*.99, y*.99) for x, y in high], 295, 298)
    solid(-26, 19, -27, 27, 22, 210)
    solid(-14, 19, -27, 8, 210, 297)
    solid(2, 28, 8, 28, 210, 297)
    stand("FourWTC")


def oculus():
    """Calatrava's ribbed bird: two rows of steel ribs around a glass spine."""
    skin = paint("NY oculus white", "eeeeea")
    n = 46
    last = {}
    for i in range(n):
        s = (i+.5)/n*2-1
        x = s*54
        reach = 18.5*max(0, 1-s*s)**.5+.6
        ridge = 7+23*max(0, 1-(s*.96)**2)**.6
        lift = 14*(1-abs(s)**2.6)
        for side in sides:
            foot = Vector((x, side*reach, 0))
            hip_ = Vector((x, side*reach*.86, ridge*.55))
            top = Vector((x*.99, side*1.6, ridge))
            tip = Vector((x*1.05+(3 if s > 0 else -3)*abs(s), side*(12+16*(1-s*s)), ridge+lift))
            beam(skin, foot, hip_, .62, 1.3)
            beam(skin, hip_, top, .62, 1.3)
            beam(skin, top, tip, .55, .95)
            if i:
                q = last[side]
                for pane in ((q[0], q[1], hip_, foot), (q[1], q[2], top, hip_)):
                    start = len(points)
                    points.extend(pane)
                    faces.append((start, start+1, start+2, start+3))
                    colors.append(clearglass)
            last[side] = (foot, hip_, top)
    for i in range(n-1):
        s0, s1 = (i+.5)/n*2-1, (i+1.5)/n*2-1
        z0, z1 = (7+23*max(0, 1-(s*.96)**2)**.6 for s in (s0, s1))
        for side in sides:
            beam(skin, (s0*53.5, side*1.6, z0), (s1*53.5, side*1.6, z1), 1, .9)
        beam(clearglass, (s0*53.5, 0, z0-.2), (s1*53.5, 0, z1-.2), 2.6, .2)
    for a, b, d in [(-46, -26, 11), (-26, 26, 17), (26, 46, 11)]:
        solid(a, b, -d*.8, d*.8, 0, 22)
    solid(-30, 30, -3, 3, 22, 31)
    stand("Oculus")


def memorial():
    """The two pools: bronze parapets around water falling into the dark."""
    for cx, cy in ((-24.6, -67), (41, 36.5)):
        h = 28.
        for z, w, m in [(.35, h+6, granite), (.42, h+.6, void)]:
            block(m, cx-w, cx+w, cy-w, cy+w, -1, z)
        for s in sides:
            block(dark, cx-h-1, cx+h+1, cy+s*h-.9, cy+s*h+.9, .4, 1.5)
            block(dark, cx+s*h-.9, cx+s*h+.9, cy-h, cy+h, .4, 1.5)
            block(falls, cx-h+1, cx+h-1, cy+s*(h-1.6)-.7, cy+s*(h-1.6)+.7, .42, .6)
            block(falls, cx+s*(h-1.6)-.7, cx+s*(h-1.6)+.7, cy-h+1, cy+h-1, .42, .6)
        block(paint("NY pool", "24363e", .3), cx-h+3, cx+h-3, cy-h+3, cy+h-3, .42, .5)
        block(void, cx-7, cx+7, cy-7, cy+7, .5, .56)
        for s in sides:
            block(falls, cx-7, cx+7, cy+s*7-.4, cy+s*7+.4, .5, .62)
            block(falls, cx+s*7-.4, cx+s*7+.4, cy-7, cy+7, .5, .62)
    stand("Memorial")


def woolworth():
    """The Cathedral of Commerce: terracotta piers and a copper crown."""
    faced = wall("d3ccb7", 3.7, 1.95, .52, .62, .08, "1b2228", "8d8a78", .7)
    block(faced, -29, 29, -22, 22, -5, 14, True)
    for y0, y1 in ((-22, -7), (7, 22)):
        rise(faced, [(-29, 29, y0, y1, 108)], terracotta)
        gable(copper, -29, 29, y0, y1, 108.4, 7)
    block(faced, -2, 29, -8, 8, 14, 112, True)
    rise(faced, [(-1, 29, -15, 15, 168), (1.6, 26.4, -12.4, 12.4, 192)], terracotta, 108)
    for i in (-1, 1):
        for j in sides:
            for h, r, base in [(168, 1.9, 150), (194, 1.7, 178)]:
                w = 14 if h < 180 else 11.8
                x, y = 14+i*w, j*w
                tube(terracotta, (x, y, base), (x, y, h+8), r, r*.9, 8)
                tube(copper, (x, y, h+8), (x, y, h+16), r*1.05, .08, 8)
    for s in sides:
        for k in range(4):
            x = 14-9.3+k*6.2
            for q in (((x-1.6, s*12.7), (x+1.6, s*12.7)), ((14+s*12.7, -9.3+k*6.2-1.6), (14+s*12.7, -9.3+k*6.2+1.6))):
                plate(terracotta, *q, [(0, 188), (3.2, 188), (3.2, 194), (1.6, 199), (0, 194)], -.4, .4)
    loft(copper, [rect(14-w, 14+w, -w, w, z) for z, w in [(192, 11), (199, 9.6), (217, 4.6), (218, 5)]])
    solid(5, 23, -9, 9, 192, 208)
    solid(9, 19, -5, 5, 208, 238)
    for z in (200, 205, 210):
        w = 9.6-(z-199)*.278
        for s in sides:
            for k in (-1, 0, 1):
                box(warm, 14+k*w*.5, s*w, z, 1.2, .7, 1.9)
                box(warm, 14+s*w, k*w*.5, z, .7, 1.2, 1.9)
    tube(terracotta, (14, 0, 218), (14, 0, 226), 3.6, 3.4, 8)
    around(warm, 14, 0, 8, 3.4, 219, 224.6, .5, lancet, 0)
    tube(copper, (14, 0, 226), (14, 0, 238), 3.6, .2, 8)
    tube(gilding, (14, 0, 238), (14, 0, 241), .25, .08)
    stand("Woolworth")


def beekman():
    """8 Spruce Street: a T-shaped tower in rippling stainless steel."""
    skin = wall("aab3b8", 3.2, 2.3, .58, .60, .50, "66767f", "a4aeb3", .15)
    base = wall("9c6a4f", 4.2, 3., .5, .5, .08, "20262b", "9c6a4f", .5)
    block(base, -27, 27, -29, 29, -5, 24, True)
    plan = [(-23, -14), (-9, -14), (-9, -24), (9, -24), (9, -14), (23, -14), (23, 9), (9, 9), (9, 15), (-9, 15), (-9, 9), (-23, 9)]
    # Resample the outline finely, then fold it in and out as it climbs.
    path, total = [], 0
    for p, q in zip(plan, plan[1:]+plan[:1]):
        p, q = Vector(p), Vector(q)
        length = (q-p).length
        steps = max(2, round(length/2.6))
        out = Vector(((q-p).y, -(q-p).x)).normalized()
        for k in range(steps):
            path.append((p.lerp(q, k/steps), out, total+length*k/steps, min(k, steps-k)/steps))
        total += length
    # Lower stages are wider; three setbacks thin the T towards the top.
    for z0, z1, scale in [(24, 88, 1.08), (88, 176, 1.), (176, 262, .9)]:
        rings = []
        rows = round((z1-z0)/6.4)
        for r in range(rows+1):
            z = z0+(z1-z0)*r/rows
            rings.append([])
            for p, out, s, inner in path:
                fold_ = sin(s*tau/9.4+1.7*sin(z/31+s/21))*sin(z/43+s*.13+1.1)
                d = 1.35*fold_*min(1, inner*5)
                rings[-1].append((p.x*scale+out.x*d, p.y*scale+out.y*d, z))
        loft(skin, rings)
        solid(-23*scale, 23*scale, -14*scale, 9*scale, z0, z1)
        solid(-9*scale, 9*scale, -24*scale, 15*scale, z0, z1)
    plant(-10, 10, -10, 4, 262, 4)
    stand("Beekman")


def wall_street():
    """40 Wall Street's green pyramid."""
    rise(piers, [(-34, 34, -30, 30, 62), (-27, 27, -25, 25, 88), (-20, 20, -19, 19, 118)], limestone)
    rise(piers, [(-14.6, 14.6, -14.4, 14.4, 206), (-13.2, 13.2, -13, 13, 222), (-12, 12, -12, 12, 231)], limestone, 118)
    for i in sides:
        for j in sides:
            pyramid(limestone, i*13-1.4, i*13+1.4, j*12.8-1.4, j*12.8+1.4, 222, 8)
    loft(copper, [rect(-w, w, -w, w, z) for z, w in [(231, 12), (238, 10.4), (262, 3.4)]])
    solid(-9, 9, -9, 9, 231, 246)
    solid(-4, 4, -4, 4, 246, 270)
    for z in (236, 242, 248):
        w = 12-(z-231)*.28
        for s in sides:
            for k in (-1, 0, 1):
                box(void, k*w*.45, s*w, z, 1.3, 1, 2)
                box(void, s*w, k*w*.45, z, 1, 1.3, 2)
    tube(copper, (0, 0, 262), (0, 0, 268), 2.8, 2.4, 8)
    tube(copper, (0, 0, 268), (0, 0, 283), 2.2, .1, 8)
    stand("WallStreet40")


def pine_street():
    """70 Pine Street: a Gothic telescope of brick and limestone."""
    faced = wall("b59f7f", 3.6, 2.1, .46, .58, .08, "1b2228", "8a785e", .3)
    rise(faced, [(-38, 38, -18, 18, 52), (-33, 33, -16, 16, 82), (-26, 26, -14.5, 14.5, 112)], limestone)
    rise(faced, [(-11.6, 11.6, -10.6, 10.6, 214), (-10, 10, -9.2, 9.2, 232), (-8, 8, -7.4, 7.4, 246)], limestone, 112)
    for z0, z1, r in [(246, 254, 5.8), (254, 260, 4.4)]:
        tube(limestone, (0, 0, z0), (0, 0, z1), r, r*.94, 8)
        around(warm, 0, 0, 8, r*.9, z0+1, z1-.6, .5, lancet, 0)
    tube(cool, (0, 0, 260), (0, 0, 265), 3, 2.6, 8)
    tube(steel, (0, 0, 265), (0, 0, 290), 1.6, .1, 8)
    for i in sides:
        for j in sides:
            for h, w, d in [(214, 10.6, 9.6), (232, 9, 8.2), (246, 7, 6.4)]:
                pyramid(limestone, i*w-.9, i*w+.9, j*d-.9, j*d+.9, h, 6)
    solid(-5, 5, -5, 5, 246, 268)
    stand("PineStreet70")


def leonard():
    """56 Leonard: a stack of glass houses, loosest at its foot and head."""
    glassy = wall("cdd0cf", 4.1, 3.2, .93, .84, .42, "38505e", "cdd0cf", .1)
    slab = paint("NY white slab", "dcdcd8")
    seed = 7
    def dice():
        nonlocal seed
        seed = (seed*1103515245+12345) % 2**31
        return seed/2**31*2-1
    z = -4.
    block(glassy, -18, 18, -16, 16, -5, 10, True)
    for k in range(59):
        z = 10+k*4.08
        loose = 2.9 if k > 48 else (1.9 if k < 8 else .9)
        w, d = (14.6, 13) if k < 49 else (13-.35*(k-48), 11.6-.3*(k-48))
        a, b, c, e = (loose*dice() for _ in range(4))
        block(glassy, -w+a, w+b, -d+c, d+e, z, z+3.7)
        block(slab, -w+a-1.3*(dice() > 0), w+b+1.3*(dice() > 0), -d+c-1.3*(dice() > .2), d+e+1.3*(dice() > .2), z+3.7, z+4.08)
    solid(-15.5, 15.5, -14, 14, 10, 250)
    stand("Leonard56")


def municipal():
    """The Municipal Building: a U of columns under a gilded Civic Fame."""
    faced = wall("bdb39e", 4., 2.6, .44, .56, .08, "1b2228", "a39a86", .6)
    for x0, x1, y0, y1 in [(-24, 4, -54, 54), (-24, 22, -54, -30), (-24, 24, 28, 54)]:
        block(faced, x0, x1, y0, y1, 12, 92, True)
        block(limestone, x0-.8, x1+.8, y0-.8, y1+.8, 91, 93.6)
    block(limestone, -24, 4, -54, -12, -5, 12, True)
    block(limestone, -24, 4, 12, 54, -5, 12, True)
    for y in (-11, -5, 5, 11):
        columns(limestone, (-25.4, y), (-25.4, y), 1, 0, 12.6, 1, 10)
    for s in range(-9, 10):
        columns(limestone, (-24.8, s*5.6), (-24.8, s*5.6), 1, 78, 90, .6, 6)
    block(faced, -20, 0, -11, 11, 93, 124, True)
    block(limestone, -20.8, .8, -11.8, 11.8, 123, 125)
    for i in (-18, -2):
        for j in (-9, 9):
            tube(limestone, (i, j, 125), (i, j, 134), 2, 1.8, 10)
            dome(limestone, i, j, 134, 2, 2.4, 10, k=3)
    for z0, z1, r in [(125, 142, 7), (143, 153, 5), (154, 161, 3.4)]:
        tube(limestone, (-10, 0, z0), (-10, 0, z1), r-1.4, r-1.4, 16)
        rotunda(limestone, -10, 0, 12, r-.5, z0, z1, .5)
        tube(limestone, (-10, 0, z1), (-10, 0, z1+1), r+.3, r+.3, 16)
    dome(limestone, -10, 0, 162, 3, 4, 16, k=4)
    statue(gilding, -10, 0, 166, 9.5)
    solid(-17, -3, -7, 7, 125, 153)
    solid(-13, -7, -3, 3, 153, 175)
    stand("Municipal")


def hudson_street():
    """30 Hudson Street, the tall curved face of the Jersey City shore."""
    def plan(k, y):
        w = 28*k
        return [(x, y_) for x, y_ in [(-w, 27*k), (-w, -26*k), (w*.5, -27*k), (w*.82, -23*k), (w, -12*k), (w*1.04, 0), (w, 12*k), (w*.82, 22*k), (w*.5, 27*k)]]
    for k, z0, z1 in [(1.1, -5, 52), (1.05, 52, 146), (1.01, 146, 182), (.96, 182, 212), (.88, 212, 230)]:
        prism(blue, [(x+20, y) for x, y in plan(k, 0)], z0, z1)
        prism(steel, [(20+x*1.01, y*1.01) for x, y in plan(k, 0)], z1-1, z1+.4)
        solid(20-27*k, 20+27*k, -20*k, 20*k, z0, z1)
    prism(clear, [(x*1+20, y) for x, y in plan(.8, 0)], 230, 238)
    block(blue, -48, -10, -30, 30, -5, 34, True)
    stand("HudsonStreet30")


def brooklyn_tower():
    """Black and bronze flutes above the old Dime Savings Bank."""
    skin = wall("2f2a26", 3.6, 1.45, .56, .84, .30, "20262b", "4a3b2c", .15)
    bronze_ = paint("NY warm bronze", "7a5a38", .6)
    prism(skin, [(-31, -50), (-25, -54), (32, -13), (16, 0), (30, 24), (-19, 54), (-32, 46)], -5, 28)
    solid(-28, 14, -34, 40, -5, 28)
    # Six interlocking hexagonal bundles drop away at different heights.
    bundles = [(-8, -10, 13, 325), (-20, -2, 10.5, 262), (4, 2, 10.5, 290), (-9, 11, 11, 236), (-20, 13, 8.4, 174), (6, 14, 8, 196)]
    for x, y, r, top in bundles:
        tube(skin, (x, y, 24), (x, y, top), r, r*.94, 6)
        solid(x-r*.8, x+r*.8, y-r*.8, y+r*.8, 24, top)
        for k in range(6):
            a = tau*k/6
            for h0, h1, w in [(28, top-10, .5), (top-26, top+3, .8)]:
                p = Vector((x+(r+.15)*cos(a), y+(r+.15)*sin(a), h0))
                q = Vector((x+(r*.94+.15)*cos(a), y+(r*.94+.15)*sin(a), h1))
                tube(bronze_, p, q, w, w*.6, 6)
    dome(copper, -26, -36, 28, 9, 6, 20, k=4)
    stand("BrooklynTower")


def barclays():
    """Weathered-steel lattice swept over a sidewalk oculus."""
    rust = paint("NY weathered steel", "6b3f2a", .25)
    lattice = wall("6b3f2a", 1.6, 5.2, .80, .52, .20, "2a2320", "7d4b32", .5)
    def oval(k, z, w=88, d=66, n=48):
        out = []
        for i in range(n):
            a = tau*i/n
            c, s = cos(a), sin(a)
            p = 2.7
            out.append((w*k*abs(c)**(2/p)*(1 if c > 0 else -1), d*k*abs(s)**(2/p)*(1 if s > 0 else -1), z+4*c*k))
        return out
    loft(void, [oval(.96, z) for z in (-6, 7)])
    loft(lattice, [oval(k, z) for z, k in [(4, .97), (9, 1.02), (17, 1.03), (24, .99)]])
    loft(clear, [oval(.93, z) for z in (23, 27)])
    loft(rust, [oval(k, z) for z, k in [(26, .98), (31, .96), (35, .80), (37, .5), (37.6, .06)]])
    loft(paint("NY sedum roof", "6f7a48"), [oval(k, z) for z, k in [(35.3, .79), (37.3, .5), (37.9, .06)]])
    drums.extend([0, 0, 86, 64, 0, -4, 36])
    # The canopy reaches out to the corner and frames the sky.
    n = 24
    inner = [(-92+9*cos(tau*k/n), -58+15*sin(tau*k/n)) for k in range(n)]
    outer = [(-92+18*cos(tau*k/n), -58+25*sin(tau*k/n)) for k in range(n)]
    for k in range(n):
        j = (k+1) % n
        loft(rust, [[(*outer[k], z), (*outer[j], z), (*inner[j], z), (*inner[k], z)] for z in (12, 17)])
        a = (inner[k][0], inner[k][1], 14.4)
        b = (inner[j][0], inner[j][1], 14.4)
        beam(coolstrip, a, b, .3, 2)
    stand("Barclays")


def williamsburgh():
    """The Williamsburgh Savings Bank and Brooklyn's four-faced clock."""
    faced = wall("bf9f7d", 3.6, 2.4, .44, .56, .08, "1b2228", "a48666", .1)
    rise(faced, [(-14.4, 14.4, -29, 29, 62), (-13, 13, -21, 21, 92), (-9, 9, -14, 14, 116)], limestone)
    block(limestone, -8, 8, -8, 8, 116, 134, True)
    for p, q in (((-8.1, -8), (-8.1, 8)), ((8.1, -8), (8.1, 8)), ((-8, -8.1), (8, -8.1)), ((-8, 8.1), (8, 8.1))):
        disc(void, p, q, 8, 125, 4.6, -.4, .4, 28)
        disc(redface, p, q, 8, 125, 4.1, -.6, .6, 28)
        for k in range(12):
            a = tau*k/12
            u, v = Vector(p), Vector(q)
            along = (v-u).normalized()
            c = u+along*(8+3.5*cos(a))
            out = Vector((c.x if abs(p[0]) == abs(q[0]) and p[0] == q[0] else 0, c.y if p[1] == q[1] else 0)).normalized()*.7
            box(white, c.x+out.x, c.y+out.y, 125+3.5*sin(a), .5, .5, .5)
    tube(limestone, (0, 0, 134), (0, 0, 142), 6, 5.6, 12)
    around(void, 0, 0, 12, 5.6, 135, 141, .45, arch)
    dome(gilding, 0, 0, 142, 5.6, 7.4, 20, k=6)
    tube(limestone, (0, 0, 149), (0, 0, 152), 1.4, 1.2, 8)
    tube(gilding, (0, 0, 152), (0, 0, 156), 1.2, .1, 8)
    solid(-5, 5, -5, 5, 134, 150)
    stand("Williamsburgh")


clearglass = paint("NY pale glass", "a9bcc4", .3)
coolstrip = glow("9fc4ff", 4.5, "40474c")
redface = glow("ff5a3a", 3., "e6e0d0")
falls = paint("NY falling water", "cfdde0")

for build in (one_world, seven_wtc, three_wtc, four_wtc, oculus, memorial, woolworth, beekman, wall_street, pine_street,
              leonard, municipal, hudson_street, brooklyn_tower, barclays, williamsburgh):
    build()
export("downtown")

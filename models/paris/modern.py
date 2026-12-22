# Blender MCP payload: the modern landmarks. See README; it follows the shared
# mesh builders and the helpers at the start of monuments.py.
marble = paint("Paris white marble", "c6c7c4")
curtain = paint("Paris tower window", "4a5f6d", .4)
cloud = paint("Paris canvas", "c2c4c0")
frame = paint("Paris white steel", "bfc2c1", .2)
duct_blue = paint("Paris duct blue", "2563a8")
duct_green = paint("Paris duct green", "2f8a52")
duct_yellow = paint("Paris duct yellow", "d9a51d")
duct_red = paint("Paris duct red", "bd2e26")
mirror = paint("Paris mirror steel", "c3ccd2", .92)
sail = paint("Paris sail glass", "b9cdd4", .35)
timber = paint("Paris larch beam", "9a7650")
fibre = paint("Paris white concrete", "c4c4c0")
concrete = paint("Paris board concrete", "918e86")
deck = paint("Paris paving", "837e75")
disc_top = paint("Paris stadium roof", "aeb2b3")
disc_low = paint("Paris stadium soffit", "7d868b")
turf = paint("Paris turf", "3b6c2b")
stripe = paint("Paris turf stripe", "467c34")
line = paint("Paris pitch line", "cdd2c6")
seats = paint("Paris seats grey", "8d9296")
seats_blue = paint("Paris seats blue", "24417e")
seats_red = paint("Paris seats red", "a92b2b")
seats_gold = paint("Paris seats gold", "b89a55")
metal_dark = paint("Paris dark cladding", "565b60", .4)
metal_mid = paint("Paris grey cladding", "85898c", .45)
metal_pale = paint("Paris pale cladding", "b1b4b4", .45)
pool = paint("Paris pool", "2c4d56", .3)
for shiny in (mirror,):
    next(n for n in shiny.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = .08


def grande_arche():
    """A hollow cube of 110 m on the historical axis, which runs along X."""
    block(deck, -78, 74, -70, 70, -3, 1.2)
    for i in range(12):
        block(steps_, 34+i*2.2, 36.2+i*2.2, -36, 36, 1, 9.6-i*.72)
    for s in sides:
        y0, y1 = sorted((s*36, s*54))
        block(marble, -54, 54, y0, y1, 1, 101, True)
        # Office windows on both faces of each wing, in a square grid.
        for y in (s*36, s*54):
            for i in range(5):
                for j in range(4):
                    plate(curtain, (-52+i*21, y), (-33+i*21, y), [(0, 6+j*23.6), (19, 6+j*23.6), (19, 26.6+j*23.6), (0, 26.6+j*23.6)], -.35, .35)
                    for k in range(1, 6):
                        beam(marble, (-52+i*21+k*19/6, y, 6+j*23.6), (-52+i*21+k*19/6, y, 26.6+j*23.6), .34, 1)
                        beam(marble, (-52+i*21, y, 6+j*23.6+k*20.6/6), (-33+i*21, y, 6+j*23.6+k*20.6/6), 1, .34)
        for x in (-54, 54):
            # Bevelled marble ends.
            loft(marble, [[(x, y0, 1), (x, y1, 1), (x, y1, 101), (x, y0, 101)],
                          [(x*1.05, y0+(3 if s > 0 else 0), 1), (x*1.05, y1-(3 if s < 0 else 0), 1), (x*1.05, y1-(3 if s < 0 else 0), 101), (x*1.05, y0+(3 if s > 0 else 0), 101)]])
            for j in range(8):
                plate(curtain, (x*1.052, s*45-6.4), (x*1.052, s*45+6.4), [(0, 7+j*12), (12.8, 7+j*12), (12.8, 8+j*12), (0, 8+j*12)], -.2, .2)
    block(marble, -56.6, 56.6, -54, 54, 90, 110, True)
    for x in (-56.7, 56.7):
        for j in range(3):
            plate(curtain, (x, -46), (x, 46), [(0, 93+j*5.4), (92, 93+j*5.4), (92, 96.4+j*5.4), (0, 96.4+j*5.4)], -.2, .2)
    for i in range(4):
        for j in range(4):
            block(deck, -50+i*26, -28+i*26, -49+j*25.5, -28+j*25.5, 109, 110.5)
    # The canvas cloud hangs between the wings beside the lift towers.
    for k in range(6):
        for j in range(4):
            x, y = -26+k*8.4, -21+j*14
            z = 25+3.4*sin(k*1.4)+2.4*cos(j*2.1)
            loft(cloud, [[(x-4.6, y-7.4, z+a+2), (x+4.6, y-7.4, z+a-1), (x+4.6, y+7.4, z+a+1.4), (x-4.6, y+7.4, z+a-.6)] for a in (0, .4)])
            beam(frame, (x, y, z), (x, y+(9 if j > 1 else -9), z+14), .18, .18)
    for x in (30, 35):
        for y in (4, 12):
            tube(frame, (x, y, 1), (x, y, 91), .45)
    for z in range(8, 90, 9):
        for y in (4, 12):
            beam(frame, (30, y, z), (35, y, z+8), .3, .3)
        for x in (30, 35):
            beam(frame, (x, 4, z), (x, 12, z), .3, .3)
    for i, z in enumerate((22, 48, 71)):
        box(curtain, 32.5, 6+i*2, z, 3.4, 2.4, 4)
    for x in (-57, 57):
        for y in range(-50, 51, 10):
            box(lamp, x, y, 90.6, .5, 5, .4)
    place("GrandeArche", 8, 32)


def pompidou():
    """Services outside, galleries inside: colour codes for air, water, power
    and people. The piazza lies to the west."""
    block(deck, -100, -24, -84, 84, -3, .6)
    block(curtain, -22, 20, -80, 80, 0, 40, True)
    for z in range(0, 43, 7):
        block(frame, -24, 22, -81.5, 81.5, z-.5, z+.5)
    # Thirteen bays of cast steel frame with crossed ties.
    for k in range(14):
        y = -83+k*12.77
        for x in (-24, 22):
            tube(frame, (x, y, 0), (x, y, 42.6), .5, n=8)
            tube(frame, (x*1.24, y, 0), (x*1.24, y, 41.6), .13, n=4)
            for z in range(7, 43, 7):
                beam(frame, (x, y, z), (x*1.24, y, z), .4, .6)
                if k < 13:
                    beam(frame, (x*1.2, y, z), (x*1.2, y+12.77, z), .24, .24)
                    if (k+z//7) % 2:
                        beam(frame, (x*1.2, y, z-7), (x*1.2, y+12.77, z), .14, .14)
                        beam(frame, (x*1.2, y+12.77, z-7), (x*1.2, y, z), .14, .14)
    # The caterpillar climbs the west front in red and clear tube.
    path = [(-31, 66, 6)]
    for i in range(5):
        path += [(-31, 66-i*26-20, 13+i*7), (-31, 66-i*26-26, 13+i*7)]
    for a, b in zip(path, path[1:]):
        tube(glazing, a, b, 1.75, n=10)
        beam(duct_red, (a[0], a[1], a[2]-1.6), (b[0], b[1], b[2]-1.6), 2.6, .5)
        steps = max(1, int((Vector(b)-Vector(a)).length/3))
        for j in range(steps):
            p = Vector(a).lerp(Vector(b), j/steps)
            tube(frame, p, p+(Vector(b)-Vector(a)).normalized()*.3, 1.95, n=10)
    for z in range(13, 42, 7):
        block(frame, -30, -24, -80, 80, z-1.5, z-1.2)
    # Rue Beaubourg: a wall of pipes.
    for k in range(26):
        y = -78+k*6.24
        m, r = [(duct_blue, 1.45), (duct_green, .8), (duct_blue, 1.1), (duct_yellow, .6), (duct_blue, 1.5), (duct_green, .7), (duct_red, .7)][k % 7]
        top = 40+2.4*(k % 3)
        tube(m, (25.4+(k % 2)*1.4, y, 3), (25.4+(k % 2)*1.4, y, top), r, n=10)
        if m == duct_blue:
            tube(m, (25.4, y, top-.6), (14, y, top+1.6), r, n=10)
    for k in range(5):
        block(duct_red if k % 2 else duct_blue, 23.6, 28.6, -70+k*32, -64+k*32, 0, 46)
        box(frame, 26, -67+k*32, 46.4, 5.4, 6.6, .8)
    for k in range(9):
        y = -70+k*17
        block(duct_blue, -10, 12, y-2, y+2, 41.8, 45.6)
        for x in (-8, -2, 4, 10):
            tube(cloud, (x, y+5, 41), (x, y+5, 46.4), 1.4, n=10)
        block(metal_mid, 2, 14, y+3, y+6, 41, 44)
    block(duct_blue, -20, 18, -80, 80, 39.4, 41.6)
    # White air intakes stand on the piazza like ships' ventilators.
    for k in range(5):
        x, y = -44-(k % 2)*7, 50+k*6
        tube(marble, (x, y, 0), (x, y, 5.6), 1.1, n=10)
        tube(marble, (x, y, 5.2), (x-2.2, y, 7), 1.1, 1.9, 10)
    for k in range(12):
        box(lamp, -30.6, -72+k*12.6, 3.4, .5, 3, .4)
    solids.extend([-33, -22, -82, 82, 4, 42, 20, 29, -82, 82, 0, 46])
    place("Pompidou", 11, 20, -3)


def geode():
    tube(deck, (0, 0, -3), (0, 0, .4), 40, n=48)
    tube(pool, (0, 0, .3), (0, 0, .7), 33, n=48)
    tube(deck, (0, 0, .4), (0, 0, 3.4), 13, 11, 32)
    # 6,433 triangles in reality; a finer sphere keeps the reflection whole.
    n, k = 64, 30
    first = len(points)
    for i in range(k+1):
        a = pi*(i+.35)/(k+.7)
        for j in range(n):
            b = tau*(j+(i % 2)*.5)/n
            points.append((18*sin(a)*cos(b), 18*sin(a)*sin(b), 18.6-18*cos(a)))
    for i in range(k):
        for j in range(n):
            p, q = first+i*n+j, first+i*n+(j+1) % n
            r, s = p+n, q+n
            for f in (((p, q, r), (q, s, r)) if i % 2 == 0 else ((p, q, s), (p, s, r))):
                faces.append(f)
                colors.append(mirror)
    for z in (0, k):
        faces.append(tuple(first+z*n+j for j in range(n)))
        colors.append(mirror)
    for j in range(16):
        box(lamp, 36*cos(tau*j/16), 36*sin(tau*j/16), .7, .6, .6, .5)
    drums.extend([0, 0, 13, 13, 0, 0, 6, 0, 0, 18, 18, 0, 6, 31, 0, 0, 12, 12, 0, 31, 36.4])
    place("Geode", 15, 0)


def vuitton():
    """Gehry's twelve sails of printed glass around white concrete icebergs."""
    block(pool, -66, 66, -34, 34, -3, .5)
    block(deck, -52, 52, -20, 20, -3, 2)
    for x, y, w, d, h, a in [(-36, 0, 20, 17, 21, .2), (-17, 6, 18, 19, 29, -.25), (-13, -9, 15, 14, 24, .4), (4, -4, 19, 20, 33, .1),
                             (9, 9, 16, 13, 25, -.35), (25, 2, 18, 18, 28, .3), (40, -5, 17, 14, 19, -.2), (43, 8, 13, 11, 15, .35)]:
        rings = []
        for z, s in ((-1, 1), (h*.45, 1.06), (h, .78)):
            c, t = cos(a+z*.006), sin(a+z*.006)
            rings.append([(x+(i*w*c-j*d*t)*s/2, y+(i*w*t+j*d*c)*s/2, z+(i+j)*h*.045*(z > 0)) for i, j in ((-1, -1), (0, -1.12), (1, -1), (1.12, 0), (1, 1), (0, 1.1), (-1, 1), (-1.1, 0))])
        loft(fibre, rings)
        solids.extend([x-w*.5, x+w*.5, y-d*.5, y+d*.5, -1, h])
    # A sail is a swept sheet: foot, reach, height, belly and lean.
    for x, y, turn, wide, low, high, belly, lean in [
            (-46, -9, 200, 30, 7, 27, 7, 9), (-33, 13, 120, 34, 9, 35, 8, 8), (-24, -15, 250, 32, 10, 38, 9, 7),
            (-6, 17, 95, 36, 12, 44, 9, 8), (-2, -17, 268, 34, 13, 46, 9, 8), (14, 15, 70, 34, 14, 47, 9, 9),
            (18, -15, 292, 34, 12, 44, 9, 8), (33, 14, 58, 32, 9, 38, 8, 8), (38, -12, 310, 30, 9, 33, 8, 8),
            (52, 2, 5, 34, 6, 28, 9, 10), (-54, 6, 165, 26, 5, 21, 7, 9), (4, 0, 20, 40, 26, 50, 8, 11)]:
        a = radians(turn)
        out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        nu, nv = 12, 7
        base = Vector((x, y, 0))

        def at(i, j):
            u, v = 2*i/nu-1, j/nv
            span = wide/2*(1-.22*v*v)
            r = belly*(1-u*u)*(.45+.55*sin(pi*v*.8))-lean*v*v
            return base+side*(u*span)+out*r+Z*(low+(high-low)*v*(1-.17*u*u)+2.6*u*(1-v))
        first = len(points)
        for d in (0, .5):
            for i in range(nu+1):
                for j in range(nv+1):
                    points.append(at(i, j)+out*d)
        size = (nu+1)*(nv+1)
        for d in (0, 1):
            for i in range(nu):
                for j in range(nv):
                    p = first+d*size+i*(nv+1)+j
                    faces.append((p, p+nv+1, p+nv+2, p+1))
                    colors.append(sail)
        for i in range(0, nu+1, 2):
            for j in range(nv):
                beam(frame, at(i, j)+out*.2, at(i, j+1)+out*.2, .34, .8)
        for j in (0, 2, 4, 7):
            for i in range(nu):
                beam(timber if j in (2, 4) else frame, at(i, j)-out*.2, at(i+1, j)-out*.2, .36, .6)
        for i in (3, 9):
            beam(timber, at(i, 5), base-out*5+side*(i-6)*1.6+Z*(low*.8), .7, .9)
    for k in range(10):
        box(lamp, -48+k*10.6, 19 if k % 2 else -19, 2.4, .6, .6, .5)
    solids.extend([-52, 54, -20, 20, 8, 30, -20, 26, -16, 16, 30, 45])
    place("LouisVuitton", 19, 18)


def sweep(palette, inner, outer, profile, n, group=1, power=1.):
    """Turn a closed section round a rounded ring. Its first coordinate runs
    from the inner outline (0) to the outer one (1), the second is the height."""
    def at(a, b, k):
        c, s = cos(tau*k/n), sin(tau*k/n)
        return (a*abs(c)**power*(1 if c >= 0 else -1), b*abs(s)**power*(1 if s >= 0 else -1))
    first, m = len(points), len(profile)
    for t, z in profile:
        a, b = inner[0]+(outer[0]-inner[0])*t, inner[1]+(outer[1]-inner[1])*t
        points.extend((*at(a, b, k), z) for k in range(n))
    for i in range(m):
        for k in range(n):
            p, q = first+i*n+k, first+(i+1) % m*n+k
            r = (k+1) % n
            faces.append((p, first+i*n+r, first+(i+1) % m*n+r, q))
            colors.append(palette[(k//group+i*3) % len(palette)])


def pitch(half, wide, z):
    for k in range(14):
        block(stripe if k % 2 else turf, -half+k*half/7, -half+(k+1)*half/7, -wide, wide, z-.1, z+.1)
    for s in sides:
        box(line, 0, s*wide, z+.12, 2*half, .35, .06)
        box(line, s*half, 0, z+.12, .35, 2*wide, .06)
        box(line, s*(half-16.5), 0, z+.12, .3, 40, .06)
        for j in sides:
            box(line, s*(half-8.2), j*20, z+.12, 16.5, .3, .06)
        beam(frame, (s*half, -3.7, z+2.5), (s*half, 3.7, z+2.5), .2, .2)
    box(line, 0, 0, z+.12, .35, 2*wide, .06)
    rim = [(9.15*cos(tau*k/24), 9.15*sin(tau*k/24), z+.13) for k in range(24)]
    for k in range(24):
        beam(line, rim[k-1], rim[k], .3, .05)


def stade_de_france():
    """A thirteen-thousand-tonne disc floats 42 m over the stands, hung from
    eighteen needles."""
    outer, eye = (163, 147.5), (84, 58.4)
    sweep([deck], (0, 0), outer, [(0, -4), (1.06, -4), (1.06, .2), (0, .2)], 72)
    pitch(59, 38, .5)
    sweep([seats_blue, seats, seats, seats_blue, seats], (68, 46), (150, 134), [(0, .3), (0, 2), (.24, 7.6), (.24, .3)], 120, 4)
    sweep([seats, seats_blue, seats], (68, 46), (150, 134), [(.28, 8), (.28, 10.6), (.58, 21), (.58, 18), (.34, 8)], 120, 5)
    sweep([curtain], (68, 46), (150, 134), [(.59, 18), (.59, 22.4), (.64, 22.4), (.64, 18)], 72)
    sweep([seats, seats, seats_blue], (68, 46), (150, 134), [(.62, 23), (.62, 25), (.97, 37), (1, 37), (1, 34), (.68, 22)], 120, 4)
    sweep([metal_mid], (68, 46), (150, 134), [(.6, 0), (.6, 17), (.9, 14), (.9, 0)], 72)
    # Elliptical roof with a glazed inner ring.
    sweep([disc_top], eye, outer, [(.24, 44.2), (.24, 46.6), (.62, 47.4), (1, 44.4), (1, 43.2)], 144)
    sweep([disc_low], eye, outer, [(.24, 42.6), (.24, 44), (1, 43.2), (1, 42.4)], 144)
    sweep([glazing], eye, outer, [(0, 43.4), (0, 44.4), (.24, 46), (.24, 44.4)], 144)
    sweep([frame], eye, outer, [(0, 43), (0, 45), (.015, 45), (.015, 43)], 96)
    for k in range(18):
        a = tau*(k+.5)/18
        c, s = cos(a), sin(a)
        foot, top = (150*c, 134*s), (152*c, 136*s)
        tube(metal_dark, (*foot, 0), (*foot, 40), .8, .8, 8)
        tube(frame, (*top, 40), (*top, 70), 1.1, .16, 8)
        for t in (.12, .45, .8):
            r = eye[0]+(outer[0]-eye[0])*t, eye[1]+(outer[1]-eye[1])*t
            beam(frame, (*top, 66), (r[0]*c, r[1]*s, 46.4), .28, .28)
        beam(frame, (*top, 66), (170*c, 154*s, 0), .3, .3)
        # Eighteen stairways between the needles.
        b = tau*k/18
        c, s = cos(b), sin(b)
        beam(concrete, (166*c, 150*s, .4), (134*c, 118*s, 18), 5, 1)
    for k in range(48):
        a = tau*k/48
        beam(frame, (92*cos(a), 66*sin(a), 45.4), (162*cos(a), 146.5*sin(a), 45.2), .5, .8)
        if k % 2:
            box(lamp, 90*cos(a), 64.4*sin(a), 42.6, 2.4, 2.4, .5)
            box(lamp, 160*cos(a), 144.5*sin(a), 42, 1.6, 1.6, .4)
    drums.extend([0, 0, 125, 108, .60, 0, 9, 0, 0, 140, 124, .82, 9, 22, 0, 0, 150, 134, .86, 22, 38,
                  0, 0, 163, 147.5, .52, 42, 48, 0, 0, 170, 154, 0, -4, .4])
    place("StadeDeFrance", 22, 79, 3, 0)


def parc_des_princes():
    """Taillibert's fifty concrete ribs carry both the stands and the roof."""
    inner, outer, p = (75, 58), (116, 98), .72
    sweep([deck], (0, 0), outer, [(0, -4), (1.06, -4), (1.06, .2), (0, .2)], 72, 1, p)
    pitch(52.5, 34, .5)
    sweep([seats_blue, seats_blue, seats_blue, seats_red, seats_red], (60, 41), outer, [(0, .3), (0, 1.8), (.38, 9), (.38, .3)], 100, 3, p)
    sweep([curtain], (60, 41), outer, [(.39, 8), (.39, 12), (.44, 12), (.44, 8)], 72, 1, p)
    sweep([seats_blue, seats_blue, seats_red, seats_blue, seats_gold], (60, 41), outer, [(.4, 12.4), (.4, 13.8), (.86, 28), (.9, 28), (.9, 25), (.5, 12)], 100, 4, p)
    sweep([concrete], (60, 41), outer, [(.88, 0), (.88, 30), (.93, 30), (.93, 0)], 100, 1, p)
    # The roof is a continuous smooth ring.
    sweep([concrete], inner, outer, [(0, 30.6), (0, 31.6), (.5, 34.4), (.94, 33.4), (1.02, 29.6), (1.0, 28), (.92, 31), (.5, 32.6)], 144, 1, p)
    for k in range(50):
        a = tau*(k+.5)/50
        c, s = cos(a), sin(a)
        c, s = abs(c)**p*(1 if c >= 0 else -1), abs(s)**p*(1 if s >= 0 else -1)
        path = [(1.0, 0), (.985, 10), (1.02, 24), (1.0, 32.6), (.93, 35.4), (.80, 35.8), (.655, 32.4)]
        for (r0, z0), (r1, z1) in zip(path, path[1:]):
            beam(concrete, (117*c*r0, 99*s*r0, z0), (117*c*r1, 99*s*r1, z1), 1.5, 2.1)
        if k % 2:
            box(lamp, 77*c, 60*s, 30.4, 1.6, 1.6, .5)
    drums.extend([0, 0, 96, 78, .66, 0, 9, 0, 0, 110, 92, .78, 9, 24, 0, 0, 118, 100, .84, 24, 31, 0, 0, 118, 100, .64, 31, 36.5, 0, 0, 118, 100, 0, -4, .4])
    place("ParcDesPrinces", 23, 125, 3, 1)


def philharmonie():
    """Nouvel's folded hill of aluminium birds under a tilted slab."""
    plan = [(-42, -36), (8, -44), (40, -30), (47, 4), (34, 38), (-6, 46), (-44, 34), (-50, -4)]
    levels = [(0, 1.14, 0, 0), (7, 1.05, 1, -1), (15, .92, -2, 2), (24, .80, 2, 1), (33, .62, 4, -2), (37, .40, 6, -3)]
    rings = [[(x*s+dx, y*s+dy, z+.06*x*(z > 0)*(z < 34)) for x, y in plan] for z, s, dx, dy in levels]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        loft([metal_mid, metal_pale, metal_dark, metal_pale, metal_mid][i], [a, b])
    loft(metal_dark, [[(x, y, -3) for x, y, z in rings[0]], rings[0]])
    # Interlocking tiles in four greys cover the slopes.
    greys = [metal_dark, metal_mid, metal_pale, metal_mid]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(8):
            p, q = Vector(a[j]), Vector(a[(j+1) % 8])
            r, s = Vector(b[(j+1) % 8]), Vector(b[j])
            normal = (q-p).cross(s-p).normalized()
            if normal.dot(p-Vector((0, 0, p.z))) < 0:
                normal = -normal
            for u in range(7):
                for v in range(3):
                    if (u*3+v*5+i+j) % 4 == 0:
                        continue
                    def on(m, n):
                        return p.lerp(q, m).lerp(s.lerp(r, m), n)
                    quad = [on((u+.06)/7, (v+.5)/3), on((u+.5)/7, (v+.08)/3), on((u+.94)/7, (v+.5)/3), on((u+.5)/7, (v+.92)/3)]
                    loft(greys[(u+2*v+i*3+j) % 4], [[c-normal*.1 for c in quad], [c+normal*.24 for c in quad]])
    # The slab leans over the ring road, 52 m up.
    slab = [(-36, -40, 34), (30, -52, 40), (50, -20, 52), (20, 12, 46), (-30, 2, 36)]
    loft(metal_pale, [[(x, y, z) for x, y, z in slab], [(x, y, z+2.4) for x, y, z in slab]])
    loft(metal_dark, [[(x*.62, y*.62-6, 28) for x, y, z in slab], [(x*.86, y*.86-3, z) for x, y, z in slab]])
    for k in range(5):
        loft(metal_mid, [[(-46+k*7, -52+k*2, 6+k*5+d), (30+k*3, -56+k*3, 7+k*5+d), (26+k*3, -40+k*3, 9+k*5+d), (-40+k*6, -38+k*2, 8+k*5+d)] for d in (0, .7)])
        plate(curtain, (-38+k*6, -45+k*4), (26+k*2, -49+k*4), [(0, 7+k*5), (62-k*4, 8+k*5), (62-k*4, 11+k*5), (0, 10+k*5)], -.3, .3)
    for k in range(9):
        box(lamp, -36+k*8, -50+k*.6, 1.4, .6, .6, .5)
    solids.extend([-46, 46, -42, 40, -3, 16, -34, 38, -32, 30, 16, 32, -34, 46, -44, 8, 32, 48])
    place("Philharmonie", 24, 82)


grande_arche()
pompidou()
geode()
vuitton()
stade_de_france()
parc_des_princes()
philharmonie()
bpy.ops.export_scene.gltf(filepath="models/paris/modern.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("Modern:", [(o.name, len(o.data.vertices)) for o in objects])

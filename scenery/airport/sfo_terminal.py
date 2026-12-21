"""Landside SFO architecture. Executed by build.py with its apron frame and materials."""
from math import radians, tau

cx, cz = apron(284, 500)


def finish(name, hex_rgb, energy=0):
    mat = mats[2].copy()
    mat.name = "SFO " + name
    shader = mat.node_tree.nodes.get("Principled BSDF").inputs
    color = tuple((c/255)**2.2 for c in bytes.fromhex(hex_rgb)) + (1,)
    shader["Base Color"].default_value = color
    if energy:
        shader["Emission Color"].default_value = color
        shader["Emission Strength"].default_value = energy
    mats.append(mat)
    return len(mats)-1


roof = finish("Roof", "efece2")
sky = finish("Skylight", "7dbbc5")
lamp = finish("Departures", "ffdc9e", 1.7)
blue = finish("Skyway", "42caff", 1.8)
red = finish("Beacon", "ff3821", 6)


def radial(a, r, offset, y, w, d, h, m):
    box(cx+r*cos(a)-offset*sin(a), cz+r*sin(a)+offset*cos(a), y, w, d, h, a, m)


def sweep(path, start, end, low, high, paint):
    solid([[(cx+r*cos(a), y, cz+r*sin(a))
            for r, y in ((start, low), (end, low), (end, high), (start, high))]
           for a in path], paint)


def international():
    # Road under the International Terminal: continuous upper storey and
    # two independent check-in halls flanking a 44 m wide portal.
    for sign in (-1, 1):
        radial(0, -256, sign*99, 5.7, 88, 154, 11.4, 3)
        radial(0, -256, sign*99, 7.6, 89, 153, 4.8, 1)
        radial(0, -256, sign*99, 8, 89.4, 151, .86, lamp)
    radial(0, -256, 0, 11.8, 93, 355, 1.8, 2)
    radial(0, -256, 0, 20, 88, 352, 15, 1)
    radial(0, -256, 0, 24.7, 90, 354, 1.8, 5)
    radial(0, -256, 0, 27, 96, 357, 2, 0)
    for i in range(-14, 15):
        for r in (-300, -212):
            radial(0, r, 12*i, 19, 1.9, .88, 14, 2)
            if abs(i) >= 2:
                radial(0, r, 12*i, 6, 2, 1.2, 12, 0)
            if i%4 and abs(i) > 2:
                radial(0, r, 12*i-6, 19.6, .88, 10.8, 2.4, lamp)

    # Six barrel vaults. Span a panel along the road axis, with raised
    # lanterns down the crown and exposed silver trusses at each end.
    for bay in range(6):
        def panel(t, u, x, width, lift, depth, paint):
            def edge(v):
                return cz+(bay+v-3)*60, 28+6*sin(v*pi)+lift
            z0, h0 = edge(t)
            z1, h1 = edge(u)
            solid([[(cx+r, h, z) for h, z in
                    ((h0-depth,z0), (h0,z0), (h1,z1), (h1-depth,z1))]
                   for r in (x-width/2, x+width/2)], paint)
        for k in range(10):
            t, u = k/10, (k+1)/10
            panel(t, u, -256, 108, 0, 1.4, roof)
            for x in (-310, -292, -274, -238, -220, -202):
                panel(t, u, x, 1.25, .6, 2.5, 0)
            if 1 <= k <= 8:
                panel(t, u, -256, 22, .9, 1.4, sky)
                panel(t, t+.014, -256, 23, 1.15, .55, 2)
        for x in (-312, -200):
            for dz in (-20, 0, 20):
                radial(0, x, (bay-2.5)*60+dz, 27.1, 5, 1.4, 1.6, 3)

    # The west façade doubles as a landmark from the access road.
    radial(0, -301, 0, 19, 1.5, 54, 13, 7)
    for i, strokes in enumerate(("abged", "abgc", "adoO")):
        for stroke, dx, dy, w, h in (
            ("a", 0, 5, 9, 1.55), ("g", 0, 0, 9, 1.55), ("d", 0, -5, 9, 1.55),
            ("b", -3.72, 2.5, 1.55, 3.5), ("c", -3.72, -2.5, 1.55, 3.5),
            ("e", 3.72, -2.5, 1.55, 3.5), ("o", -3.72, 0, 1.55, 8.45),
            ("O", 3.72, 0, 1.55, 8.45)):
            if stroke in strokes:
                radial(0, -302, (i-1)*14+dx, 19+dy, .8, w, h, blue)
    terminal.append(piece("International"))


def domestic():
    # Continuous façades follow the crescent. Alternate stepped roof heights
    # distinguish terminal entrances without overlapping adjacent eaves.
    for sector, h in enumerate((21, 24, 20, 22, 24.5, 21.5)):
        path = [radians(-141+47*(sector+i/18)) for i in range(19)]
        sweep(path, 230, 288, 0, 5.35, 3)
        sweep(path, 230.5, 287.5, 5, h-1, 1)
        sweep(path, 228, 290, 5.2, 6, 0)
        sweep(path, 227, 289, 10.2, 11, 2)
        sweep(path, 229, 289, h-4, h-3, (5, 7, 9)[sector//2])
        sweep(path, 226, 291, h-1.6, h, roof)
        sweep(path[1:-1], 243, 275, h-.25, h+2, 1)
        sweep(path[1:-1], 241, 277, h+1.6, h+2.6, 0)
        sweep(path[2:-2], 252, 266, h+2.4, h+3.4, sky)
        for j, a in enumerate(path[:-1]):
            for r in (230, 288):
                radial(a, r, 0, h*.46, 2.4, .94, h*.92, 2)
                if j%4:
                    sweep([a+.003, path[j+1]-.003], r-.85, r+.85, 7.4, 9, lamp)
                if j%5 != 3:
                    sweep([a+.003, path[j+1]-.003], r-.76, r+.76, 12, 13, lamp)
            if j:
                radial(a, 258, 0, h+.21, 65, .72, .68, 0)
                radial(a, 259, 0, h+3.4, 16, .6, .63, 2)
            if j%3 == 1:
                radial(a, 229, 0, 2.25, 4, 7, 4.4, 4)
                radial(a, 227, 0, 4.5, 7, 10, .63, 0)
                radial(a, 282, 0, h+.85, 6, 7, 1.85, 3)
                radial(a, 282, 0, h+1.85, 4.4, 5, .45, 4)

    # South cross-hall: bridge over both service lanes and their gate arms.
    x, z = apron(250, 523)
    u, v = apron(308, 553)
    for y, h, d, m in ((11.6, 2, 65, 8), (17, 10, 64, 1), (17.4, 1, 64.5, lamp),
                        (22, 2, 67, roof), (24, 2.5, 34, 3), (25.5, .8, 23, sky)):
        box((x+u)/2, (z+v)/2, y, math.hypot(u-x,v-z), d, h, math.atan2(v-z,u-x), m)
    for i in range(1, 39):
        box(x+(u-x)*i/40, z+(v-z)*i/40, 25.8, .71, 27, .7, math.atan2(v-z,u-x), 2)
    # Connect the near end of the north pier to the baggage hall.
    radial(radians(-103), 282, 0, 7, 42, 43, 14, 3)
    terminal.append(piece("Domestic"))


def garage():
    # Six open decks with an octagonal plan and central light well.
    path = [(i+.5)*tau/8 for i in range(9)]
    sweep(path, 34, 146, 0, 18.3, 4)
    for floor in range(6):
        y = 3.1*(floor+1)
        sweep(path, 32, 150, y-.7, y+.18, 8 if floor < 5 else 0)
    sweep(path, 147, 149, 18.6, 19.6, 2)
    sweep(path, 32, 34, 18.6, 20, 2)
    for i in range(8):
        a = i*tau/8
        for j in range(-4, 5):
            radial(a, 136, 12*j, 9.3, 2, 1.5, 18.5, 0)
            if j%3:
                radial(a, 135, 12*j+5, 13.9, 1, 8, .6, lamp)
        # Glazed elevator cores and covered pedestrian routes to the well.
        radial(a, 125, 0, 21.55, 17, 17, 6, 1)
        radial(a, 125, 0, 24.55, 19, 19, .8, roof)
        radial(a, 125, 0, 24.95, 10, 10, .7, 3)
        radial(a, 77, 0, 20, 80, 5.8, 2.6, 1)
        radial(a, 77, 0, 21.45, 81, 7, .55, roof)
        radial(a, 77, 0, 21.8, 78, 4, .5, sky)
        # A reproducible mix of occupied and vacant parking bays.
        for r in (57, 78, 99, 120):
            for j in range(-int(r/9), int(r/9)+1):
                if abs(j) < 3:
                    continue
                radial(a, r, 3.2*j-1.6, 18.83, 5.6, .17, .13, 2)
                pick = (r*13+j*23+i*19) % 17
                if pick < 9:
                    radial(a, r, 3.2*j, 19.24, 4.6, 2, 1, (7,2,3,6,8)[pick%5])
                    radial(a, r, 3.2*j, 19.95, 2.65, 1.83, .67, 1)
    terminal.append(piece("Garage"))


def airtrain():
    path = [tau*i/120 for i in range(121)]
    sweep(path, 203, 213, 11.4, 12.6, 0)
    for r in (204, 207, 209, 212):
        sweep(path, r-.28, r+.28, 12.58, 12.95, 4)
    for i, a in enumerate(path[:-1]):
        if i%3 == 0 and i != 60:
            radial(a, 208, 0, 5.8, 2.4, 2, 11.6, 8)
            radial(a, 208, 0, 11, 8, 2.7, 1.35, 2)
        if i in (30, 45, 90):
            radial(a, 180, 0, 15, 98, 9, 6, 1)
            radial(a, 180, 0, 14, 98.4, 9.5, .8, lamp)
            radial(a, 180, 0, 18, 98, 10, .8, 0)
            radial(a, 213, 0, 12, 18, 53, 2.3, 3)
            radial(a, 212, 0, 16, 16, 48, 6, 1)
            radial(a, 212, 0, 17, 16.4, 48.4, .54, blue)
            radial(a, 212, 0, 19.25, 18, 51, 1, roof)
            radial(a, 212, 0, 19.8, 7, 47, .72, sky)
    for i in (5, 39, 78, 104):
        for a in path[i:i+3]:
            radial(a, 206, 0, 14.5, 3.4, 10.4, 3.2, 2)
            radial(a, 206, 0, 14.97, 3.48, 10.48, 1.2, 1)
            radial(a, 206, 0, 14, 3.58, 10.52, .48, 5)
    terminal.append(piece("AirTrain"))


def tower():
    # Split ivory shells expose a blue spine. The shaft narrows at its
    # waist and leans towards the airfield before flaring under the cab.
    x, z = 8309, 22677
    sections = [(0, 11, 13), (18, 8, 10), (40, 6, 7), (54, 7, 8), (61, 10, 11), (64, 13, 13)]
    for sign in (-1, 1):
        solid([[(x+y*.045+w*cos(a), y, z-sign*1.35-d*sin(a))
                for a in (sign*pi*i/18 for i in range(19))][::sign]
               for y, w, d in sections], roof)
    for w0, depth, m in ((.22, 3, 1), (.48, .85, blue)):
        solid([[(x+y*.045+s*(w+w0), y, z+t*depth/2)
                for s,t in ((-1,-1),(-1,1),(1,1),(1,-1))]
               for y,w,d in sections[:-1]+[(63.5-w0,13,13)]], m)
    x += 64*.045
    for y,r,t,h,m in ((63,14,15,1.5,0), (64.5,13,16,6.6,7), (71.1,17,17,.92,2),
                       (72,12,10,1.7,3), (73.7,5,4,2,0), (75.7,.52,.33,7,3),
                       (82.7,.72,.72,1.2,red)):
        column(x,z,y,r,t,h,m,24)
    for i in range(24):
        a = i*tau/24
        solid([[(x+r*cos(a)+u, y, z+r*sin(a)+v)
                for u,v in ((-.2,-.2),(-.2,.2),(.2,.2),(.2,-.2))]
               for r,y in ((13,64.4),(16,71.3))], 0)
        if i%4 == 0:
            column(x+14*cos(a),z+14*sin(a),72,.18,.18,4,3,8)
            column(x+14*cos(a),z+14*sin(a),76,.42,.42,.75,red,8)
    terminal.append(piece("Tower"))


international()
domestic()
garage()
airtrain()
tower()

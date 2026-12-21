# Blender MCP payload. See README for the shared mesh builders.
# Plan axes: X east, Y south, in metres from the middle of Sarah Baartman
# Hall; heights are relative to the ground there. Footprints, courtyards and
# ground levels are mapped (OpenStreetMap, ODbL; the game's terrain bake).
# Storeys, roofs and colours are estimates.
#
# Each plot: T tiled hall, F modern flat roof or C covered walk; storeys;
# ground level; roof heading; outline; courtyards; roof wings along the heading.
PLOTS = [
    # UCT Sports Centre
    ('F', 2, -28.6, 0.1055, [(201.9, -223.1), (203.8, -237.1), (206.5, -237.1), (207.6, -239.3), (210.1, -237.3), (213.5, -273.5), (219.5, -273), (219.1, -268.7), (227.2, -268.1), (229.2, -292.3), (247.9, -290.7), (247.8, -289.7), (256.4, -289.2), (253.9, -258.7), (254.8, -258.7), (251.4, -212.5), (254.1, -212.1), (252.9, -196.3), (250.9, -185.2), (242, -174.8), (237.3, -175.1), (238.5, -190.5), (232.3, -190.9), (219.1, -186.5), (209.5, -179.7), (202.2, -170.2), (197.8, -155.5), (197.5, -150.5), (194.7, -151.5), (196.3, -169.8), (189.3, -170.4), (188.3, -167.5), (186.5, -168), (187, -173.8), (188, -173.8), (189.4, -188.9), (191.8, -192.8), (193.7, -193.2), (196.4, -197.6), (198.3, -218.6)],
     [], []),
    # Fuller Hall
    ('T', 3, -15, 0.2793, [(137.6, 79.1), (107.2, 185.9), (95.6, 182.9), (96, 180.9), (77.5, 175.6), (76.9, 177.2), (65.3, 173.9), (77.6, 135.4), (74.7, 133.2), (74.7, 129.6), (80.7, 108.6), (83.4, 107), (85.2, 107.2), (96, 67.6), (107.4, 70.8), (106.7, 72.9), (125.9, 78.5), (126.6, 76)],
     [[(89.3, 134.5), (80.2, 167.4), (99.1, 172.5), (108.1, 140.2)], [(104.7, 84.2), (96.1, 113.9), (114.4, 119.2), (122.5, 89.7)]], [(143.1, 38.1, 154.3, 149.4), (112.4, 38.1, 122.7, 149.4), (107.3, 83.2, 154.3, 104.3), (111.4, 41.1, 154.3, 52.1), (111.4, 138.4, 154.3, 147.4)]),
    # Upper Campus Residence
    ('T', 3, -13.7, 0.0904, [(166.5, -133), (156.5, -22.4), (145.1, -23.5), (145.1, -25.9), (125.7, -27.5), (125.4, -25.5), (114.1, -26.4), (117.9, -67.5), (115.3, -68.8), (114.2, -71.8), (116.6, -94.3), (119.4, -96.3), (121.3, -96.4), (124.7, -137.4), (135.7, -136.4), (135.6, -134.6), (138.8, -134.3), (139, -137.2), (152.9, -135.7), (152.7, -132.6), (155.4, -132.2), (155.5, -134.2)],
     [[(149.7, -68.2), (130, -70.1), (126.7, -36.3), (146.6, -34.7)], [(153.7, -121.2), (134.7, -122.7), (132.1, -91.5), (151.5, -89.6)]], [(142.7, -147.2, 153.8, -36.5), (112.3, -148.2, 122.4, -36.5), (107.2, -102.9, 153.8, -81.8), (112.3, -146.2, 153.8, -134.1), (111.3, -47.5, 153.8, -38.5)]),
    # PD Hahn Building
    ('F', 6, 12.8, 0.0032, [(5.5, -160.4), (-12.9, -160.8), (-12.9, -148.6), (5, -148.3), (4.9, -134.2), (-62, -136), (-61.8, -149.7), (-43.4, -149.2), (-43, -161.3), (-56.1, -161.4), (-55.9, -175), (-29.5, -175), (-29.4, -179.2), (-22.8, -179.4), (-22.8, -187.3), (-40.8, -187.2), (-41, -199.1), (-42.9, -199.1), (-43, -204.3), (-41.1, -204.5), (-41.2, -213.3), (-23.4, -213.3), (-25.4, -224.6), (-24.3, -229.2), (-23.2, -229.4), (-23.1, -236.1), (-24.2, -236.2), (-24.5, -245.8), (-13.1, -246.1), (-12.9, -229.5), (-11.8, -229.6), (-10.5, -221.2), (-11.6, -217.5), (-14.7, -217.5), (-14.4, -213.2), (3.6, -213.5), (3.8, -205.1), (6.6, -204.9), (6.9, -199.4), (3.9, -199.2), (4.1, -187.9), (-14, -187.3), (-14, -175.4), (5.9, -174.5)],
     [[(-19.8, -148.6), (-19.5, -159.9), (-32.9, -160.2), (-33.2, -148.9)]], []),
    # Leslie Social Sciences Building
    ('F', 6, -2, 0.3823, [(-8.9, 177.2), (-33.2, 238.1), (-80, 219.7), (-70.9, 198), (-65.2, 200.1), (-57.9, 182.1), (-63.6, 179.6), (-54.9, 158.2), (-43.8, 162.2), (-41.1, 155.7), (-40.3, 157.6), (-33.8, 159.7), (-33, 161.4), (-29.7, 162.7), (-27.5, 167), (-25.5, 168), (-26.4, 170)],
     [], []),
    # Menzies Building
    ('F', 5, 2.5, 0.2862, [(-57.6, 58.2), (-51.5, 60.1), (-49.1, 52.4), (-11.8, 62.5), (-15.5, 75.1), (-17.8, 74.4), (-30.8, 121), (-48.5, 115.6), (-56.7, 143.4), (-73, 138.7), (-72.6, 137.6), (-78.3, 135.9), (-79.6, 133.8), (-70, 101.5), (-62.8, 103.6), (-59.1, 89.9), (-66, 87.8), (-66.6, 84.8), (-63.5, 79), (-64.5, 78.7)],
     [[(-37.6, 76.2), (-31.1, 78.1), (-38.5, 105), (-45.2, 103.1)]], []),
    # Molecular Biology Building
    ('T', 4, 1.3, -0.0225, [(32.5, -282.5), (32.3, -291.6), (44.7, -291.8), (44.5, -298.9), (58.1, -299.2), (59.4, -241.6), (46.9, -241.4), (47.1, -233.3), (35.4, -233), (35.6, -225.3), (12.4, -224.8), (11.1, -282.1)],
     [], [(17.4, -281.7, 64.8, -240.5), (17.4, -281.7, 40.6, -224.4), (38.6, -290.8, 64.8, -240.5), (17.4, -281.7, 52.7, -232.5)]),
    # New Engineering Building
    ('F', 4, 10.5, 0.2568, [(-135.8, 67.9), (-149.2, 112.2), (-142.5, 114.6), (-144.2, 121.4), (-152.1, 122.2), (-158.7, 142.6), (-150.8, 142), (-152.8, 146.5), (-145.1, 144.9), (-146.3, 149.3), (-136.4, 145.1), (-137.6, 149), (-129.3, 145.3), (-123.6, 131.8), (-121, 117.9), (-109.4, 79.4), (-112, 78.5), (-111.3, 75.5)],
     [], []),
    # R W James Building
    ('T', 4, -7.8, -0.0175, [(81.4, -265.2), (107, -265.4), (108.6, -187.2), (82.4, -186.3)],
     [[(92, -219.3), (99.2, -219.6), (99.4, -213.2), (92.3, -212.9)]], [(85.6, -263.8, 111.9, -218.2), (85.6, -211.1, 111.9, -184.8), (85.6, -263.8, 95.7, -184.8)]),
    # Computer Science Building
    ('T', 3, -1.1, 0.0967, [(55.3, -118.2), (53.9, -105), (51.9, -105.2), (48.6, -70.8), (50.7, -70.5), (49.2, -56.7), (17.2, -60.2), (22.8, -120.9)],
     [], [(10.9, -123, 41.6, -61.2)]),
    # Jagger Library
    ('T', 3, -0.1, 0.2355, [(-42.6, 20.9), (-49, 45.8), (-5.2, 56.6), (-5, 55.7), (-0.4, 56.8), (-0.5, 57.8), (26.4, 63.8), (27.8, 58), (27.1, 57.8), (29.7, 46.8), (30.4, 46.9), (31.9, 40.9), (-0.9, 32.9), (-0.4, 30.7)],
     [], [(-36.9, 32.9, 39.6, 55.3), (-36.9, 29.9, 6.4, 56.3)]),
    # Electrical & Mechanical Engineering Building
    ('T', 3, -4.8, 0.2791, [(-23.4, 123.4), (-6.5, 64.3), (24.6, 72.9), (21.4, 85.6), (18.9, 85), (9, 119.2), (11.9, 120.3), (8, 132.6)],
     [], [(11.2, 63.3, 41.5, 125.2)]),
    # Beattie Building
    ('T', 3, -11.8, 0.3025, [(16.9, 179.1), (25.6, 151.7), (24.5, 151.2), (26.7, 144.4), (27.8, 144.8), (36.4, 117.7), (62.7, 125.6), (43.7, 187.5)],
     [], [(69.4, 101.2, 97.5, 165.9)]),
    # John Day Zoology Building
    ('T', 4, 1.8, 0.0324, [(56.7, -186.5), (57, -160.7), (47.4, -161), (47.2, -162.9), (41.7, -163), (41.3, -150.2), (55.8, -149.5), (55, -126.6), (39.9, -127.4), (39.9, -125), (23.2, -125.7), (25.5, -190), (41.9, -189.2), (41.9, -185.1), (47.3, -184.6), (47.5, -186.9)],
     [], [(19.1, -190.8, 35.5, -126.2), (19.1, -151.4, 50.8, -128.2), (19.1, -185.7, 50.8, -164.5)]),
    # Centlivres Building
    ('T', 4, -13.4, 0.4045, [(7.3, 275), (-17.9, 264.6), (-13.9, 255.1), (-7.3, 257.9), (-3.8, 249.7), (-10.4, 246.7), (3.6, 213.7), (10.5, 216.5), (13.9, 208.3), (7.1, 205.4), (11, 196.8), (36.3, 207.8), (32.8, 216), (26.1, 213.4), (23, 221.4), (29.3, 224.5), (14.9, 257.5), (8.6, 255.1), (5.2, 262.8), (11.7, 265.8)],
     [[(9.8, 246.3), (1.6, 242.9), (9.3, 224.9), (17, 228.3)]], [(94.4, 223.1, 108.4, 250.3), (94.4, 176.6, 108.4, 202.9), (87.4, 194.8, 97.4, 231.2), (106.4, 194.8, 115.4, 231.2), (87.4, 240.2, 115.4, 250.3), (87.4, 176.6, 115.4, 185.7)]),
    # H W Pearson Building
    ('T', 4, -6.8, 0.0458, [(102.6, -94.2), (93, -94.9), (92.9, -94.1), (86, -94.6), (86.1, -95.4), (77.1, -95.9), (80, -149), (88.2, -148.6), (88.3, -150.2), (84.8, -150.5), (85, -155.5), (88.5, -155.5), (88.6, -157.8), (80.6, -158), (80.7, -168.5), (107.8, -167.9), (107.4, -157.1), (96.8, -157.4), (96.6, -148.2), (105.7, -147.6)],
     [[(88.8, -113.4), (88.5, -110), (92.4, -109.7), (92.6, -113.1)], [(90.6, -137.9), (90.5, -134.1), (94.3, -134), (94.4, -137.7)]], [(72.6, -152.6, 83.8, -99.3), (87.9, -152.6, 98.1, -99.3), (73.6, -171.7, 100.1, -161.6), (81.8, -172.7, 89.9, -141.5), (72.6, -138.5, 98.1, -117.4), (81.8, -113.4, 88.9, -98.3)]),
    # Chemical Engineering Building
    ('F', 4, 12, 0.3157, [(-135.8, 67.9), (-107.6, 76.6), (-95.9, 35.4), (-92.2, 27.3), (-95, 24.9), (-92.6, 16.6), (-115.4, 10.1)],
     [], []),
    # Snape Building
    ('F', 3, 6.4, 0.3064, [(-91.8, 82.8), (-108.1, 78.2), (-103.5, 62.9), (-74.5, 71.9), (-77.8, 84), (-82.2, 82.5), (-86.2, 96.6), (-80.4, 98.1), (-94, 143.2), (-103.2, 157.3), (-116.2, 162.6), (-114.6, 157.4), (-116.2, 157.6)],
     [], []),
    # Mathematics Building
    ('T', 4, -10, 0.1239, [(93.8, -15), (65.9, -18.4), (72.9, -74.9), (100.8, -71.4)],
     [], [(63.1, -83.3, 91.2, -26.4)]),
    # Environmental & Geographical Science Building
    ('F', 4, 11.6, 0.1363, [(-40, -61.8), (-44.1, -31.3), (-69.7, -34.9), (-70.2, -32.2), (-89.7, -34.8), (-88.3, -44.6), (-91.8, -45.1), (-89.2, -64.8), (-86.1, -64.4), (-85.2, -70.6), (-64.7, -67.8), (-65.1, -65.2)],
     [[(-66.1, -56.4), (-68.1, -43.1), (-59, -41.7), (-57, -55)]], []),
    # A C Jordan
    ('T', 4, -8.8, 0.2319, [(68.1, 104.9), (41.8, 98.4), (54.5, 43), (81.3, 49.3)],
     [[(62.1, 79.8), (58.5, 79), (57.6, 82.8), (61.2, 83.6)], [(65.3, 64.9), (61.7, 64.1), (60.8, 67.9), (64.4, 68.7)]], [(63, 29.2, 75.2, 86.5), (79.2, 29.2, 90.4, 86.5), (63, 29.2, 90.4, 48.3), (63, 67.4, 90.4, 86.5)]),
    # Leslie Commerce Building
    ('F', 4, 2.4, 0.3876, [(-108.8, 207.5), (-83.9, 146.5), (-62.4, 155.4), (-87.1, 216.4)],
     [], []),
    # Humanities Building
    ('F', 4, -4.5, 0.4324, [(-40.1, 253.5), (-43.6, 261.2), (-45.7, 260.3), (-54.7, 279.6), (-53.1, 280.4), (-56.8, 288.4), (-63.8, 285.2), (-63.2, 283.9), (-76.7, 277.7), (-77.2, 278.8), (-85.5, 275), (-81.2, 265.8), (-83.5, 264.7), (-84.4, 266.7), (-94.8, 261.9), (-93.8, 259.9), (-95.3, 259.2), (-87.5, 242.4), (-85.7, 243.3), (-84.6, 241), (-74.1, 245.9), (-75.1, 248.1), (-73.4, 248.9), (-69.2, 240), (-60.7, 243.9), (-61.3, 245.4), (-48.3, 251.4), (-47.7, 250)],
     [], []),
    # Chancellor Oppenheimer Library
    ('T', 3, 3.7, 0.1936, [(-48.8, 19.3), (-38.5, -35.3), (-32.1, -34.3), (-32.5, -32.3), (-16, -29.1), (-16.5, -26.3), (-15.8, -26.2), (-24.5, 20.4), (-25.1, 20.3), (-25.3, 21.3), (-22.5, 21.9), (-23.2, 25.3)],
     [], [(-44.6, -25.5, -20.9, 28.3)]),
    # Hlanganani
    ('T', 3, 2.9, 0.1552, [(16.6, -51.4), (-27.4, -58.1), (-32.5, -32.3), (-16, -29.1), (13.3, -25.1)],
     [], [(-36.1, -53.4, 8.2, -27.2)]),
    # Huri oaxa
    ('F', 4, 12.5, 0.1022, [(-46.6, -119.9), (-46, -126.6), (-32.5, -124.9), (-36.4, -85.8), (-57.8, -87.5), (-58, -85.8), (-70, -87.3), (-68.5, -102.6), (-62.7, -101.9), (-61.7, -115.1), (-70.7, -116.1), (-70.1, -122.8)],
     [], []),
    # Steve Biko Students' Union
    ('T', 3, 5.6, 0.0939, [(-23.1, -64.5), (-19.1, -108.6), (-6.2, -107.8), (-6.6, -100.7), (3.2, -99.9), (-0.6, -62.7), (-6.4, -63.3), (-6.5, -62.4)],
     [], [(-29.2, -99.7, -6.2, -62.5), (-28.1, -106.8, -16.6, -61.5)]),
    # Geological Sciences Building
    ('T', 3, -3.9, 0.3216, [(-36.6, 150.2), (-29.7, 128.8), (5.5, 139.3), (-2.5, 162.5), (-26.9, 153.2), (-27.6, 155.5), (-34, 153.2), (-33.2, 151.1)],
     [], [(12.5, 131.5, 49.3, 154.2)]),
    # Chris Hani Lecture Theatre
    ('F', 2, 3, -0.0241, [(59.4, -195.6), (33, -194.9), (32.9, -198.7), (25.9, -198.6), (25.4, -218.5), (58.8, -219.3)],
     [], []),
    # Otto Beit Building
    ('T', 3, -3, 0.1308, [(13.7, -29.2), (16.6, -51.4), (47.5, -47.7), (46.9, -41.4), (45.9, -41.5), (44.5, -30.3), (45.3, -30.2), (44.5, -24.4)],
     [], [(9.7, -53.5, 40.1, -31)]),
    # Immelman Building
    ('F', 3, 6.6, 0.1758, [(-61.8, 7.7), (-64.2, 7.1), (-66.6, 21.9), (-65.1, 22.7), (-61.2, 19), (-53.4, 17.8), (-52.1, 10), (-47.1, 11), (-40.2, -25.2), (-46.4, -26.7), (-47.3, -22.1), (-56.3, -23.5)],
     [], []),
    # Unnamed
    ('F', 1, -25.6, 0.0958, [(180.6, -131.4), (179, -97.5), (173, -39.2), (169.9, -20.3), (175.8, -19.4), (186.4, -131.2)],
     [], []),
    # Unnamed
    ('F', 1, -25.6, 0.2714, [(120.5, 190.6), (135, 145.7), (150.8, 82.6), (155.6, 83.8), (132.3, 170.4), (125.6, 192)],
     [], []),
    # Oppenheimer Institute
    ('F', 2, 1.2, 0.3851, [(-119.1, 238), (-110.3, 216.1), (-95.5, 222.1), (-96.2, 223.9), (-92.1, 225.5), (-99.3, 243.1), (-103.1, 241.5), (-104.1, 243.9)],
     [], []),
    # Kaplan Centre
    ('F', 2, 1.1, 0.3559, [(-109.1, 260.1), (-113.1, 258.6), (-107.5, 242.7), (-114.2, 240), (-116.9, 246.4), (-122, 244.2), (-128.5, 262.4), (-123.5, 264.2), (-124.7, 267.6), (-113.7, 271.4)],
     [], []),
    # Unnamed
    ('F', 2, 4.6, 0.2887, [(-59.1, 89.9), (-82.2, 82.5), (-86.2, 96.6), (-62.8, 103.6)],
     [], []),
    # Unnamed
    ('F', 2, 9.8, -0.0158, [(6.7, -226.8), (7.7, -204.9), (3.8, -205.1), (3.6, -213.5), (-14.4, -213.2), (-14.7, -217.5), (-11.6, -217.5), (-10.7, -226.4)],
     [], []),
    # Unnamed
    ('C', 1, 3.3, 0.0977, [(5.7, -95.7), (6.7, -95.6), (7, -98.6), (3.1, -99), (-0.6, -63.5), (17.3, -61.7), (20.4, -97), (17.2, -97.3), (17, -94.7), (17.9, -94.6), (15, -64.8), (2.7, -66)],
     [], []),
    # Unnamed
    ('F', 2, 10, 0.0226, [(5.5, -160.4), (5, -148.3), (-12.9, -148.6), (-12.9, -160.8)],
     [], []),
    # Unnamed
    ('C', 1, -1.4, 0.1575, [(41.5, -24.9), (40.9, -21.1), (17.2, -24.8), (14.9, -10.1), (10.8, -10.9), (13.7, -29.2)],
     [], []),
    # Unnamed
    ('C', 1, -1, 0.2274, [(6.5, 15.9), (2.3, 33.7), (28.9, 40.1), (29.5, 36.7), (7, 31.2), (10.1, 16.6)],
     [], []),
]

wall = paint("UCT plaster", "948a73")
trim = paint("UCT cornice", "aea896")
stone = paint("UCT granite", "827d75")
paving = paint("UCT paving", "7d6a5e")
tile = paint("UCT clay tile", "6f4030")
modern = paint("UCT concrete", "8c877c")
deck = paint("UCT flat roof", "75726b")
glass = paint("UCT window", "26343c", .25)
vacant = paint("UCT unlit glazing", "222f37", .25)
portico = paint("UCT portico", "b4ac9d")
door = paint("UCT teak", "4d3322")
creeper = paint("UCT creeper", "35482a")
hedge = paint("UCT hedge", "2d4326")
STOREY = 3.9
plots, courts = [], []


def face(color, corners):
    start = len(points)
    points.extend([Vector(p) for p in corners])
    faces.append(tuple(range(start, len(points))))
    colors.append(color)


def turn(x, y, angle):
    return x*cos(angle)-y*sin(angle), x*sin(angle)+y*cos(angle)


def signed(path):
    return sum(path[i-1][0]*path[i][1]-path[i][0]*path[i-1][1] for i in range(len(path)))/2


def noise(*seed):
    v = sin(sum(s*k for s, k in zip(seed, (12.9898, 78.233, 37.719))))*43758.5453
    return v-int(v) if v > 0 else 1+v-int(v)


def facade(path, low, high, storeys, old, inward=False):
    """Walls with one bay grid per straight side. Openings face away from the solid."""
    flip = -1 if (signed(path) < 0) != inward else 1
    for i in range(len(path)):
        a, b = Vector((*path[i-1], 0)), Vector((*path[i], 0))
        length = (b-a).length
        if length < .3:
            continue
        along = (b-a)/length
        out = Vector((along.y, -along.x, 0))*flip
        face(wall if old else modern, [a+Z*low, b+Z*low, b+Z*high, a+Z*high])
        bay = 4.1 if old else 3.4
        count = int((length-1.2)/bay)
        if count < 1:
            continue
        start = (length-count*bay)/2
        for j in range(count):
            mid = a+along*(start+(j+.5)*bay)
            # Virginia creeper climbs to a different height in each bay.
            climb = noise(mid.x, mid.y, 3)
            if old and climb > .38:
                left = high-(high+1)*(1-climb)*.9*noise(mid.x, mid.y, 5)
                right = high-(high+1)*(1-climb)*.9*noise(mid.x, mid.y, 7)
                face(creeper, [mid+out*.06+along*(s*bay/2)+Z*h
                               for s, h in [(-1, low), (1, low), (1, right-.6), (0, max(left, right)-.5), (-1, left-.6)]])
            for level in range(-2, storeys):
                sill = level*STOREY+1.1
                if sill < low+1 and level < 0:
                    continue
                w, h = (.75, 2.1) if old else (1.45, 1.75)
                if old:
                    face(trim, [mid+out*.12+along*(s*(w+.2))+Z*z for s, z in
                                [(-1, sill-.25), (1, sill-.25), (1, sill+h+.2), (-1, sill+h+.2)]])
                pane = glass if noise(mid.x, mid.y, level) > .45 else vacant
                face(pane, [mid+out*.2+along*(s*w)+Z*z for s, z in
                             [(-1, sill), (1, sill), (1, sill+h), (-1, sill+h)]])


def band(color, path, z, height, reach):
    """A cornice or coping: one beam along each side."""
    for i in range(len(path)):
        a, b = path[i-1], path[i]
        if hypot(a[0]-b[0], a[1]-b[1]) > .5:
            beam(color, (*a, z), (*b, z), reach, height)


def cap(color, path, holes, z):
    """Triangulated roof with its courtyards left open."""
    bm = bmesh.new()
    edges = []
    for loop in [path]+holes:
        verts = [bm.verts.new((x, y, z)) for x, y in loop]
        edges.extend([bm.edges.new((verts[i-1], verts[i])) for i in range(len(verts))])
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    for f in bm.faces:
        face(color, [v.co.copy() for v in f.verts])
    bm.free()


def hip(rect, angle, z, slope=.52, eave=.8, limit=9.5):
    x0, y0, x1, y1 = rect
    x0, y0, x1, y1 = x0-eave, y0-eave, x1+eave, y1+eave
    run = min(x1-x0, y1-y0)/2
    run = min(run-.02, limit)
    rings = []
    for d, h in [(.25, -.35), (0, -.05), (run, run*slope)]:
        rings.append([(*turn(x, y, angle), z+h) for x, y in
                      [(x0+d, y0+d), (x1-d, y0+d), (x1-d, y1-d), (x0+d, y1-d)]])
    loft(tile, rings)
    return run*slope


def building(kind, storeys, base, angle, path, holes, rects):
    drop = -13
    high = storeys*STOREY+.6
    if kind == "C":
        # Covered walks beside the hall, open between plain piers.
        cap(deck, path, holes, base+4.5)
        cap(trim, path, holes, base+3.9)
        for i in range(len(path)):
            a, b = Vector((*path[i-1], base)), Vector((*path[i], base))
            face(trim, [a+Z*3.9, b+Z*3.9, b+Z*4.5, a+Z*4.5])
            count = max(1, round((b-a).length/3.4))
            for j in range(count):
                p = a.lerp(b, j/count)
                box(trim, p.x, p.y, base+.4, .55, .55, 7)
        plots.extend([base, base+4.5, len(path)])
        plots.extend([v for p in path for v in p])
        return
    first = len(points)
    facade(path, drop, high, storeys, kind == "T")
    for court in holes:
        facade(court, drop, high, storeys, kind == "T", True)
    top = high
    if kind == "T":
        cap(deck, path, holes, high)
        for rect in rects:
            top = max(top, high+hip(rect, angle, high))
            # A chimney or vent near one end of each longer wing.
            x0, y0, x1, y1 = rect
            if max(x1-x0, y1-y0) > 24:
                t = .22 if noise(x0, y0) > .5 else .78
                cx = x0+(x1-x0)*(t if x1-x0 > y1-y0 else .5)
                cy = y0+(y1-y0)*(.5 if x1-x0 > y1-y0 else t)
                rise = min(x1-x0, y1-y0)/2*.52
                box(wall, *turn(cx, cy, angle), high+min(rise, 5.2)+.4, 1.3, 1.3, 2.6)
    else:
        cap(deck, path, holes, high-.7)
        for loop in [path]+holes:
            band(trim, loop, high, .5, .5)
        for level in range(1, storeys):
            band(trim, path, level*STOREY+.1, .3, .7)
        cx = sum(p[0] for p in path)/len(path)
        cy = sum(p[1] for p in path)/len(path)
        for k in range(5):
            x, y = cx+(noise(cx, k)-.5)*16, cy+(noise(cy, k)-.5)*16
            box(modern if k % 2 else stone, x, y, high+.2, 3+3*noise(x, k), 2.5+2*noise(y, k), 1.9)
    for i in range(first, len(points)):
        p = points[i]
        points[i] = (p[0], p[1], p[2]+base)
    plots.extend([base, base+top, len(path)])
    plots.extend([v for p in path for v in p])
    for court in holes:
        courts.append(len(court))
        courts.extend([v for p in court for v in p])


def hall():
    """Sarah Baartman Hall: six columns above the steps, on the campus axis."""
    a = .1935
    def at(x, y, z):
        return (*turn(x, y, a), z)
    def block(color, x0, y0, x1, y1, z0, z1):
        loft(color, [[at(x, y, z) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]] for z in (z0, z1)])
    mid = 1.2
    # Wings and the taller auditorium behind the portico.
    for x0, y0, x1, y1, z in [(-18.4, -9.5, 13.8, 11.9, 13.6), (-13, -14.6, 5, 17, 8.8), (8, -10.5, 14.8, 12.9, 11.6)]:
        block(wall, x0, y0, x1, y1, -10, z)
        block(trim, x0-.5, y0-.5, x1+.5, y1+.5, z-.9, z-.25)
    top = 13.6+hip((-18.4, -9.5, 13.8, 11.9), a, 13.6, .5)
    hip((-13, -14.6, 5, 17), a, 8.8, .4, .7, 5)
    hip((8, -10.5, 14.8, 12.9), a, 11.6, .45, .7, 3)
    # Tall round-headed windows between pilasters on both long sides.
    for side, wall_y in [(-1, -9.5), (1, 11.9)]:
        for x in (-15.6, 7):
            for w, reach, color in [(1.25, .1, trim), (.95, .18, glass)]:
                arch = [at(x+w*cos(pi*k/8), wall_y+side*reach, 10+w*sin(pi*k/8)) for k in range(9)]
                face(color, [at(x+w, wall_y+side*reach, 4), *arch, at(x-w, wall_y+side*reach, 4)])
        for x in (-17.8, -13.4, 5.3, 8.9, 13.3):
            block(trim, x-.45, wall_y-.3, x+.45, wall_y+.3, -4, 12.8)
    for side, wall_y in [(-1, -14.6), (1, 17)]:
        for x in (-10.5, -7.2, -4, -.8, 2.4):
            for z in (-.4, 4):
                face(trim, [at(x+i, wall_y+side*.1, z+j) for i, j in [(-1, -.2), (1, -.2), (1, 2.9), (-1, 2.9)]])
                face(glass, [at(x+i, wall_y+side*.18, z+j) for i, j in [(-.75, 0), (.75, 0), (.75, 2.7), (-.75, 2.7)]])
    # Rear windows look onto the mountain.
    for y in (-6, -1.2, 3.6, 8.4):
        face(trim, [at(-18.5, y+i, j) for i, j in [(-1.1, 2), (1.1, 2), (1.1, 9), (-1.1, 9)]])
        face(glass, [at(-18.58, y+i, j) for i, j in [(-.85, 2.3), (.85, 2.3), (.85, 8.7), (-.85, 8.7)]])
    # Portico: stylobate, six fluted columns, entablature and pediment.
    half = 8.1
    block(stone, 13, mid-half-.8, 20.3, mid+half+.8, -10, 1.6)
    for k in range(6):
        y = mid-half+.95+k*(2*half-1.9)/5
        x, w = turn(18.9, y, a)
        box(portico, x, w, 1.85, 1.75, 1.75, .5)
        for z0, z1, r0, r1 in [(2.1, 2.45, .82, .78), (2.45, 10.2, .68, .57), (10.2, 10.6, .6, .85)]:
            loft(portico, [ring(x, w, z, r, r, 20, 0, .025 if z0 == 2.45 else 0) for z, r in [(z0, r0), (z1, r1)]])
        box(portico, x, w, 10.8, 1.75, 1.75, .4)
        if k in (1, 2, 3):
            m = y+(2*half-1.9)/10
            block(door, 14.8, m-.95, 15, m+.95, 1.6, 6.2)
            block(glass, 14.8, m-.95, 14.95, m+.95, 6.6, 8.6)
    block(portico, 13.4, mid-half, 20, mid+half, 11, 12.1)
    block(wall, 13.4, mid-half+.15, 19.85, mid+half-.15, 12.1, 13)
    block(portico, 13.4, mid-half-.5, 20.5, mid+half+.5, 13, 13.5)
    peak = 16.9
    loft(wall, [[at(x, mid-half+.1, 13.5), at(x, mid+half-.1, 13.5), at(x, mid, peak-.35)] for x in (13.4, 19.6)])
    for side in sides:
        loft(portico, [[at(x, mid+side*(half+.6), 13.5), at(x, mid, peak), at(x, mid, peak-.6), at(x, mid+side*(half-1.1), 13.5)]
                    for x in (19.5, 20.5)])
        loft(tile, [[at(x, mid+side*(half+.7), 13.55), at(x, mid, peak+.12), at(x, mid, peak-.1), at(x, mid+side*(half+.1), 13.5)]
                    for x in (5, 20.3)])
    disc = [at(19.72, mid+1.05*cos(tau*k/20), 14.85+1.05*sin(tau*k/20)) for k in range(20)]
    face(stone, disc)
    path = [turn(x, y, a) for x, y in [(-18.6, -9.8), (-13, -14.8), (5, -14.8), (13, -9.8), (20.4, mid-half-.8),
                                      (20.4, mid+half+.8), (13, 12.2), (5, 17.2), (-13, 17.2), (-18.6, 12.2)]]
    plots.extend([0, round(top, 1), len(path)])
    plots.extend([round(v, 1) for p in path for v in p])
    # Granite steps run down to the plaza, University Avenue and the lower road.
    def flight(x0, x1, z0, z1, width, count):
        for k in range(count):
            x, z = x0+(x1-x0)*k/count, z0+(z1-z0)*(k+1)/count
            block(stone if k % 2 else trim, x, mid-width/2, x0+(x1-x0)*(k+1)/count, mid+width/2, z-7, z)
        for side in sides:
            block(stone, x0, mid+side*(width/2+.6)-.6, x1, mid+side*(width/2+.6)+.6, min(z0, z1)-8, max(z0, z1)+.15)
    flight(20.3, 25.5, 1.6, -.6, 17, 10)
    block(paving, 25.5, mid-17, 29, mid+17, -9, -.6)
    flight(29, 36.5, -.6, -3, 32, 12)
    block(paving, 36.5, mid-23, 58, mid+23, -14, -3)
    for y in (-17, 17):
        for x in (41, 47, 53):
            block(hedge, x-1.8, mid+y-1.2, x+1.8, mid+y+1.2, -3, -1.7)
    for x0, x1, z0, z1 in [(58, 63, -3, -5.8), (67, 72, -5.8, -7.8), (76, 81, -7.8, -10.2), (86, 92, -10.2, -12.6), (96, 101, -12.6, -15)]:
        flight(x0, x1, z0, z1, 11, 12)
    for x0, x1, z in [(63, 67, -5.8), (72, 76, -7.8), (81, 86, -10.2), (92, 96, -12.6)]:
        block(paving, x0, mid-7, x1, mid+7, z-8, z)
        for side in sides:
            block(hedge, x0-3, mid+side*8.4-1, x1+3, mid+side*8.4+1, z-6, z+1.3)


hall()
for plot in PLOTS:
    building(*plot)
mesh("UCTUpperCampus", site=5, plots=[round(v, 1) for v in plots], courts=courts)
bpy.ops.export_scene.gltf(filepath="models/cape/uct.glb", use_selection=True,
                          export_extras=True, export_animations=False)
print("UCT:", len(objects[0].data.vertices), "vertices", list(objects[0].dimensions))

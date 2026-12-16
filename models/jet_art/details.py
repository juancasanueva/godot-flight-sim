"""Small-scale exterior artwork, using the same aft-facing coordinates as the hull."""
from math import sin, cos, tau


def chin(loft, beam, paint, lip, shadow, black):
    # Return the surface around the rim, so the opening has visible depth
    # and parallax even in a low, nearly side-on view.
    rings = []
    for y, z, width, height, rake in [
        (-2.94,-.77,.47,.216,0), (-3.15,-.79,.55,.286,.03),
        (-3.38,-.79,.614,.318,.09), (-3.56,-.79,.645,.342,.102),
        (-3.60,-.79,.66,.355,.107), (-3.596,-.79,.676,.367,.107),
        (-3.54,-.79,.69,.379,.10), (-3.29,-.77,.705,.395,.07),
        (-2.61,-.706,.72,.454,.02), (-1.88,-.604,.737,.514,0),
        (-.55,-.406,.747,.58,0), (.76,-.28,.732,.576,0), (1.84,-.16,.65,.55,0)
    ]:
        ring = []
        for j in range(64):
            c, s = cos(j*tau/64), sin(j*tau/64)
            top = .59 * (1-(1-s)**3) if s > 0 else s
            ring.append((width*c, y-rake*s, z+height*top))
        rings.append(ring)
    loft(rings, lambda i,j: [black,black,black,shadow,lip,lip][i] if i<6 else paint, True)
    beam((0,-3.56,-.577),(0,-3.36,-1.15),.015,lip)
    beam((0,-3.56,-.54),(0,-2.36,-.45),.06,shadow)


def cockpit(mark, shell, loft, beam, box, black, seam, silver, ivory, glass, harness, suit, visor):
    # The arch starts below the fuselage crown. A sloping sill blends it
    # into the shoulders rather than balancing a full bubble on a plinth.
    canopy = [(-5.13,.442,.065,.028),(-5.04,.42,.202,.132),
              (-4.83,.396,.309,.302),(-4.51,.382,.387,.5),
              (-4.13,.39,.426,.637),(-3.81,.405,.444,.687),
              (-3.49,.429,.444,.667),(-3.17,.458,.439,.617),
              (-2.94,.486,.431,.556),(-2.78,.503,.418,.511),
              (-2.44,.55,.386,.402),(-2.10,.616,.302,.251),
              (-1.81,.691,.195,.112),(-1.61,.763,.047,.021)]

    def arch(row, offset=0):
        y,z,w,h = row
        return [((w+offset)*cos(j*tau/64),y,z+(h+offset)*sin(j*tau/64))
                for j in range(33)]

    loft([arch(row) for row in canopy], glass, True)
    # Thin rear bow, dark rubber edging, paired flush canopy rails.
    y,z,w,h = canopy[8]
    # Follow the change in arch height along the bow with a continuous
    # moulding, avoiding a row of visible cylindrical joints.
    def band(offset, thickness):
        outer = arch((y+offset,z,w,h-.21*offset),thickness)
        return outer + list(reversed(arch((y+offset,z,w,h-.21*offset),-.014)))
    loft([band(delta,r) for delta,r in [(-.075,.008),(-.064,.019),(-.052,.024),
          (.018,.024),(.031,.018),(.044,.009)]],
         lambda i,j: silver if i in (1,2,3) else black,True)
    for s in (-1,1):
        for (y,z,w,h),(yy,zz,ww,hh) in zip(canopy,canopy[1:]):
            beam((s*w,y,z),(s*ww,yy,zz),.021,black)
            beam((s*w,y,z-.024),(s*ww,yy,zz-.024),.028,silver)
        beam((s*.291,-4.58,.463),(s*.32,-3.15,.502),.065,black)
    shell([(y,z+.037,w*.95,.082) for y,z,w,h in canopy[1:-1]],black,power=.55,n=24)
    shell([(-5,.46,.165,.062),(-4.63,.536,.292,.142),(-4.35,.564,.292,.137),
           (-4.28,.534,.258,.081)],black,power=.59,n=24)
    shell([(-3.55,.69,.201,.217),(-3.32,.706,.238,.253),(-3.18,.726,.216,.213),
           (-3.02,.71,.302,.139),(-2.34,.73,.239,.102),(-1.91,.735,.165,.062)],black,power=.45,n=24)
    box(0,-3.39,.86,.27,.15,.22,seam)
    for i in range(5):
        beam((-.117,-3.466,.843+i*.022),(.117,-3.466,.843+i*.022),.007,black)
    for i in range(4):
        beam((-.19,-4.58+i*.052,.68),(.19,-4.58+i*.052,.68),.009,seam)
    for side in (-1,1):
        beam((side*.15,-4.45,.658),(side*.131,-4.52,.823),.015,seam)
        beam((side*.146,-4.44,.672),(side*.131,-4.33,.606),.012,black)
    loft([[(-.143,y,z),(.143,y,z),(.14,y+.012,z),(-.14,y+.012,z)]
          for y,z in [(-4.45,.658),(-4.52,.823)]],glass)

    # Seated pilot: flight suit, sleeves, webbing, visor, ear cups and hose.
    body = mark()
    shell([(-4.01,.578,.163,.087),(-3.82,.642,.227,.162),
           (-3.63,.66,.241,.15),(-3.48,.67,.154,.118)],suit,n=24)
    for s in (-1,1):
        beam((s*.19,-3.63,.69),(s*.266,-3.868,.535),.079,suit,12)
        beam((s*.266,-3.868,.535),(s*.187,-4.14,.596),.055,suit,12)
        beam((s*.187,-4.14,.596),(s*.18,-4.20,.617),.042,black)
        beam((s*.165,-3.49,.802),(s*.132,-3.835,.762),.027,harness)
        beam((s*.132,-3.835,.762),(s*.098,-3.953,.609),.028,harness)
        box(s*.138,-3.81,.77,.063,.071,.034,silver)
        beam((s*.207,-3.47,.727),(s*.202,-3.41,.84),.015,harness)
    head = mark()
    shell([(-3.922,.894,.071,.099),(-3.873,.896,.129,.143),
           (-3.761,.898,.149,.153),(-3.671,.895,.128,.129),
           (-3.62,.894,.067,.067),(-3.61,.89,.018,.024)],ivory,n=32)
    shell([(-3.963,.904,.046,.039),(-3.944,.905,.119,.06),
           (-3.888,.906,.148,.066),(-3.791,.909,.151,.044)],visor,n=24,power=.68)
    for s in (-1,1):
        beam((s*.126,-3.763,.866),(s*.152,-3.763,.866),.062,seam,16)
    for s in (-1,1):
        beam((s*.135,-3.763,.866),(s*.07,-3.928,.81),.014,seam)
    beam((0,-3.926,.855),(0,-3.976,.807),.068,seam)
    path = [(0,-3.969,.81),(.029,-4.015,.747),(.083,-4.043,.68),(.15,-4.052,.584)]
    for a,b in zip(path,path[1:]):
        beam(a,b,.024,black)
    return [("Pilot",range(body,head),(0,-3.74,.56)),
            ("Helmet",range(head,mark()),(0,-3.77,.803))]


def travel_tank(s, shell, loft, beam, mist, seam, panel, silver, vermilion):
    x = s*2.14
    # Tapered saddle and a pair of small painted filler circles.
    loft([[(x-w,a,z),(x+w,a,z),(x+w,b,z),(x-w,b,z)]
          for z,w,a,b in [(-.014,.13,-.05,2.52),(-.13,.098,.03,2.42),
                          (-.404,.083,.32,2.17),(-.49,.098,.19,2.28)]],panel)
    sections = [(-2.50,.009),(-2.39,.067),(-2.10,.162),(-1.71,.26),
                (-1.35,.321),(-1.31,.325),(-.81,.377),(-.62,.391),(-.59,.393),
                (-.28,.407),(.25,.419),(1.04,.423),(1.07,.423),(1.73,.411),
                (2.16,.389),(2.19,.388),(2.57,.356),(2.91,.307),(3.36,.231),
                (3.69,.2),(3.79,.197),(3.83,.188)]
    shell([(y,-.803,r,r) for y,r in sections],
          lambda i,j: seam if i in (4,7,11,14,20) else mist,x=x,n=40)
    shell([(3.831,-.803,.175,.175),(3.847,-.803,.172,.172)],panel,x=x,n=32)
    for y in (-.166,.216):
        for r,z,finish in [(.089,-.425,silver),(.076,-.416,vermilion),(.053,-.413,seam)]:
            beam((x+s*.143,y,-.492),(x+s*.179,y,z),r,finish,20)


def undercarriage(side, mark, loft, beam, black, ivory, alloy, shadow, mist):
    main = side != 0
    x,y,r = (1.205*side,1.30,.321) if main else (0,-2.73,.231)
    z = -2+r
    # Tire shoulder, double grooves, inset hub and contrasting rim.
    tire = mark()
    def disc(contour, material, smooth=True):
        loft([[(x+r*w,y+r*size*cos(t*tau/40),z+r*size*sin(t*tau/40))
               for t in range(40)] for w,size in contour],material,smooth)
    disc([(-.35,.6),(-.36,.764),(-.33,.877),(-.26,.961),(-.163,.993),
          (-.115,1),(-.094,.972),(-.076,1),(.076,1),(.094,.972),(.115,1),
          (.163,.993),(.26,.961),(.33,.877),(.36,.764),(.35,.6)],black)
    disc([(-.369,.6),(-.347,.637),(.347,.637),(.369,.6)],ivory)
    disc([(-.373,.524),(.373,.524)],shadow)
    disc([(-.425,.203),(-.383,.285),(.383,.285),(.425,.203)],alloy)
    for s in (-1,1):
        for j in range(12):
            t = j*tau/12
            def spoke(k):
                return x+s*.374*r,y+k*r*cos(t),z+k*r*sin(t)
            beam(spoke(.23),spoke(.57),.048*r,ivory,6)
    leg = mark()
    if main:
        start, end = (.38*side,.71,-.515), (side*1.059,y,z)
        brace = (side*.762,1.014,-1.176)
        beam((.585*side,1.94,-.402),brace,.038,ivory)
        beam((.32*side,1.44,-.591),brace,.033,alloy)
        beam((side*1.07,y,z),(x,y,z),.065,alloy)
        door = [(side*.886,.37,-.198),(side*.913,2.13,-.237),
                (side*1.21,2.04,-.888),(side*1.22,.58,-.928),(side*1.162,.36,-.736)]
    else:
        start, end = (0,-2.29,-1.045), (0,-2.674,-1.524)
        for s in (-1,1):
            beam((s*.115,y,z),end,.028,ivory)
            beam((s*.115,y,z),(0,y,z),.039,alloy)
        beam((0,-1.78,-.946),(0,-2.53,-1.311),.033,ivory)
        door = [(.286,-3.04,-1.084),(.286,-1.86,-1.012),(.343,-1.90,-1.583),
                (.354,-3.02,-1.621),(.34,-3.04,-1.52)]
    def at(t):
        return tuple(a+(b-a)*t for a,b in zip(start,end))
    beam(start,end,.049,alloy,16)
    for a,b,radius,finish in [(0,.46,.074,ivory),(.12,.17,.086,shadow),(.4,.48,.088,alloy),
                              (.66,.76,.072,shadow),(.72,.975,.061,ivory),(.9,1,.071,alloy)]:
        beam(at(a),at(b),radius,finish,16)
    for t in (.23,.49,.79):
        p = at(t)
        beam((p[0]-.094,p[1],p[2]),(p[0]+.094,p[1],p[2]),.034,alloy)
    for a,b in [(.5,.53),(.55,.58),(.6,.63)]:
        beam(at(a),at(b),.058,shadow,12)
    panel = mark()
    inner = [(u-.033*(side or 1),v,w) for u,v,w in door]
    loft([door,inner],mist)
    for a,b in zip(inner,inner[1:]+inner[:1]):
        beam(a,b,.023,ivory)
    for t in (.14,.47,.86):
        def along(a,b):
            return tuple(i+(j-i)*t for i,j in zip(inner[a],inner[b]))
        beam(along(0,1),along(3,2),.019,ivory)
    return [("Wheel",range(tire,leg),(x,y,z)),
            ("Gear",range(leg,panel),start),
            ("Door",range(panel,mark()),door[0])]

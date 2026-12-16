"""Paint in projected skin coordinates (aft, outboard), then pack four UV islands."""
from math import tau
import bpy
import numpy as np


def projection(x, y, z, fin=False):
    if fin:
        return 80 + (y-2)*420, 1040 + (z-.8)*350
    # Flatten the curved shoulders, giving the sides more paint area.
    return 1024 + y*129, 65 + (abs(x) + (.85-z)*.48)*165


def belly(aft, span):
    # The long strip below the nose in the atlas is free of wing UVs.
    return -7.46 + .455*(aft+5.75), 3.73 + span*1.03


def airbrush():
    rng = np.random.default_rng(72)
    # Keep projection and hull UVs in the original 2048-unit design space.
    size = 4096
    half = size // 2
    pixels = np.empty((size, size, 3), dtype=np.float32)
    pixels[:] = [109, 123, 139]
    relief = np.zeros((size, size), dtype=np.float32)
    coal, silver = (37,45,54), (199,208,211)
    fin = False

    def uv(p):
        a,b = p
        return projection(0,a,b,True) if fin else projection(b,a,.85)

    def stripe(a,b,width=2,color=coal,strength=.75,dots=0,depth=0):
        """Draw anti-aliased strokes, optional regularly spaced fasteners."""
        x,y = uv(a)
        u,v = uv(b)
        x,y,u,v = 2*x,2*y,2*u,2*v
        dx,dy = u-x,v-y
        length = max(.01, (dx*dx + dy*dy)**.5)
        r = width
        i,j = max(0,int(min(x,u)-r-2)), max(0,int(min(y,v)-r-2))
        block = pixels[j:int(max(y,v)+r+2), i:int(max(x,u)+r+2)]
        yy,xx = np.ogrid[:block.shape[0], :block.shape[1]]
        t = np.clip(((xx+i-x)*dx + (yy+j-y)*dy)/length**2, 0, 1)
        if dots:
            n = max(1, round(length/(2*dots)))
            t = np.round(t*n)/n
        dist = np.hypot(xx+i-x-dx*t, yy+j-y-dy*t)
        alpha = (np.clip(r+.5-dist,0,1)*strength)[...,None]
        block += (color-block)*alpha
        if depth:
            groove = relief[j:j+block.shape[0], i:i+block.shape[1]]
            groove += (depth-groove)*alpha[:,:,0]

    def joint(a,b,w=2,dots=True):
        # A soft grime halo and a worn bright lip border each recessed gap.
        dx,dy = b[0]-a[0], b[1]-a[1]
        k = (.009 if fin else .018)/max(.01,(dx*dx+dy*dy)**.5)
        def shift(p,n):
            return p[0]+dy*k*n,p[1]-dx*k*n
        stripe(a,b,w*4,coal,.068)
        stripe(shift(a,.7),shift(b,.7),w*.7,silver,.34,depth=.34)
        stripe(a,b,w*.71,coal,.59,depth=-1.24)
        if dots:
            stripe(shift(a,1.8),shift(b,1.8),w*.62,coal,.54,12 if fin else 9,-.65)

    def hatch(x,y,w,h):
        pts = [(x-w,y-h*.65),(x-w*.77,y-h),(x+w*.77,y-h),(x+w,y-h*.65),
               (x+w,y+h*.65),(x+w*.77,y+h),(x-w*.77,y+h),(x-w,y+h*.65)]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            joint(a,b,1.6,False)
        stripe((x-.04,y),(x+.04,y),3,coal)

    def stencil(x,y):
        for i,width in enumerate([.17,.13,.16]):
            stripe((x,y+.027*i),(x+width,y+.027*i),1.9,coal,.8)
        stripe((x-.06,y),(x-.06,y+.05),3,(188,178,146))

    def badge(u,v,scale):
        # A low-visibility star in a gray disc with split, outlined bars.
        cx,cy = uv((u,v))
        x,y = int(cx*2),int(cy*2)
        r = int(63*scale)
        tile = pixels[y-r:y+r+1,x-3*r:x+3*r+1]
        yy,xx = np.mgrid[-r:r+1,-3*r:3*r+1]/r
        bars = (abs(xx)<2.13) & (abs(yy)<.35)
        tile[bars] = silver
        tile[(abs(xx)<2.04) & (abs(yy)<.27)] = (107,122,136)
        tile[(abs(xx)<2.04) & (abs(yy)<.059)] = silver
        tile[xx**2+yy**2<1] = silver
        # Intersect rays from the centre with the five pairs of star edges.
        angle = np.abs((np.arctan2(-xx,yy)+np.pi/5)%(tau/5)-np.pi/5)
        edge = .954*np.sin(np.pi/10)/np.sin(angle+np.pi/10)
        tile[np.hypot(xx,yy)<edge] = (86,102,118)

    def cover(u,v,w,h):
        # Signed distance to an inset rounded rectangle, including a softer
        # oxidised ring, sun-bleached rim and an offset row of fasteners.
        x,y = (round(k*2) for k in uv((u,v)))
        i,j = int(w*258)+26,int(h*330)+26
        yy,xx = np.ogrid[-j:j+1,-i:i+1]
        radius = min(.064,w*.46,h*.56)
        dx,dy = abs(xx)/258-w+radius,abs(yy)/330-h+radius
        dist = (np.hypot(dx.clip(0),dy.clip(0))+np.minimum(np.maximum(dx,dy),0)-radius)*297
        tile = pixels[y-j:y+j+1,x-i:x+i+1]
        tile += (6*np.clip(-dist/12,0,1)-24*np.exp(-abs(dist)/8)
                 -31*np.exp(-dist**2/1.82)+19*np.exp(-(dist+3)**2/2.5))[...,None]
        for side in (-1,1):
            stripe((u-w*.66,v+side*(h-.019)),(u+w*.66,v+side*(h-.019)),1.08,coal,.60,7)

    # A slate saddle feathered into the paler cheeks and wings.
    y,x = np.ogrid[:half,:size]
    d = (y*.5-65)/165
    a = (x*.5-1024)/129
    top = pixels[:half]
    top[a < -2.96 + d*.42 + .12*np.cos(5*d+a)] = (157,168,177)
    top[:, :int(2*(1024-5.73*129))] = (89,94,102)
    top[(d>1.68) & (a>-1.46)] = (135,147,158)
    top[(a < -.94 + .84*(d-1.6)) & (d>1.73)] = (151,162,171)
    top[(a > 2.71 + .048*(d-1.6)) & (a < 3.68) & (d>1.7)] = (128,141,154)
    top[(a > 4.12) & (d>1.56)] = (125,138,150)
    for edge,color in [(5.08,silver),(5.12,(102,119,135))]:
        top[int(2*(65+edge*165)):] = color
    for p,q in [((-1.12,1.57),(1.85,5.25)),((2.72,1.68),(2.93,5.33)),
                ((3.39,1.7),(3.39,5.33)),((4.53,1.72),(5.91,3.54)),
                ((5.99,1.69),(6.32,3.59))]:
        joint(p,q,3)
    for v in [1.71,1.82,2.52,3.22,4.14,4.81]:
        start = -1.12+.806*(v-1.57)
        joint((start,v),(3.53,v))
        if v<4:
            joint((4.36+.77*(v-1.8),v),(7.13,v))
    for f in [.27,.63]:
        joint((-.98+3.68*f,1.82),(1.50+1.40*f,4.81),1.7)
    for i in range(10):
        v = 1.94+i*.31
        if i%2 == 0:
            hatch(2.44+.012*i,v,.105,.085)
        stripe((2.66+.015*i,v),(2.68+.015*i,v+.1),6,coal)
    for v in (1.91,2.93,4.24,4.55):
        stencil(3.06,v)
    for u,v in ((.09,2.14),(.52,2.86),(1.11,3.67),(1.87,4.46)):
        hatch(u,v,.094,.084)
    for u,v in ((.96,2.2),(1.14,2.94),(1.8,3.95)):
        stencil(u,v)
    for i in range(108):
        u,v = rng.uniform(-1,6),rng.uniform(.5,4.8)
        stripe((u,v),(u+rng.uniform(.08,.47),v+.012),rng.uniform(1,6),coal,.085)
    for v in (2.18,2.66,3.03):
        hatch(5.78+.29*(v-2),v,.14,.08)
    # Nested spine covers and white registration lines.
    for u in (-5.73,-5.24,-4.58,-3.37,-2.62,-1.89,-1.16,-.55,1.88,3.41,3.87,4.83,5.42):
        joint((u,0),(u,1.07 if u<-3 else 1.71),1.6)
    for v in (.73,1.07,1.41):
        joint((-5.73 if v<1 else -3.37,v),(5.53,v),1.45)
    for u in (-.30,.19,.68,1.17,1.66):
        cover(u,.97,.184,.307)
        cover(u,.457,.172,.143)
        cover(u,1.446,.166,.097)
    for u in (2.43,3.38):
        cover(u,.99,.415,.245)
        cover(u,.553,.407,.132)
    for u in (-1.52,2.24,4.39):
        hatch(u,.55,.18,.132)
        stencil(u,.86)
    for u in (-1.07,2.61):
        for i in range(6):
            stripe((u+.066*i,1.19),(u+.066*i,1.36),4,coal)
    for u in (-.62,-.31,-.02):
        stripe((u,0),(u,.246),4,silver,.83)
        stripe((u,.246),(u+.087,.246),4,silver,.83)
    for p,q in [((.29,0),(.29,.194)),((.29,.194),(.842,.128)),((.842,.128),(.94,0))]:
        stripe(p,q,3,silver)
    badge(2.148,4.09,.88)
    badge(3.47,1.003,.81)
    # Cheek markings: a rescue arrow, safety triangle and tiny stencils.
    for p,q in [((-5.047,.79),(-4.913,.714)),((-5.047,.79),(-4.913,.86)),
                ((-4.913,.714),(-4.913,.86)),((-4.913,.748),(-4.59,.748)),
                ((-4.59,.748),(-4.59,.832)),((-4.59,.832),(-4.913,.832))]:
        stripe(p,q,1.35,coal,.86)
    for i in range(6):
        stripe((-4.864+i*.042,.779),(-4.864+i*.042,.805),2,coal,.88)
    for i in range(4):
        stripe((-4.42,.78+i*.021),(-3.92-.043*i,.78+i*.021),1.65,coal,.86,2)
    for t in np.linspace(0,1,39):
        stripe((-3.54+.104*t,.731+.156*t),(-3.332-.104*t,.731+.156*t),1.8,(202,85,49))
    for v in (1.91,2.22,2.49):
        stencil(6.51,v)
    # Soft contact darkening where the wing meets the hull and along the
    # cockpit sill. The strips run parallel to the projected joints.
    for u,v,end in ((-4.92,.56,-2.16),(-.83,1.52,3.44),(4.13,1.75,5.75)):
        for w in (12,26,54):
            stripe((u,v),(end,v),w,coal,.075)

    # Short clusters of exposed primer and polished scratches along the
    # access paths; vary the angle within each cluster, not across the atlas.
    wear = np.random.default_rng(116)
    for u,v in [(-4.3,.73),(-3.1,.69),(-1.6,.89),(.6,1.67),(2.51,1.72),
                (3.04,2.4),(2.85,3.86),(2.82,4.52),(5.12,.52)]:
        for _ in range(14):
            x,y = wear.normal((u,v),(.18,.085))
            slope = wear.uniform(-.45,.45)
            for _ in range(3):
                ax,ay = wear.normal((x,y),(.017,.014))
                length = wear.uniform(.008,.113)
                end = ax+length,ay+length*(slope+wear.normal(0,.09))
                stripe((ax,ay),end,1.8,coal,.28)
                stripe((ax,ay),end,wear.uniform(.38,.95),silver,.67,depth=-.47)

    # Reverse side of the hull and the visible outside of the chin scoop.
    top[(a < -2.05) & (d > 2.013)] = (161,170,178)
    for u in (-4.65,-4.14,-3.27,-1.47,-1.39,-.74,.19,2.18,3.05,4.15,5.33):
        joint(belly(u,-1.42),belly(u,1.42),1.3)
    for s in (-1,1):
        for v in (.23,.62,.85):
            joint(belly(-3.1,s*v),belly(5.41,s*v),1.22)
        for u,w in [(-2.425,.665),(.678,.361),(1.517,.402),(3.548,.351),(4.805,.417)]:
            cover(*belly(u,.423*s),w*.455,.142)
        for k in range(8):
            stripe(belly(2.46+k*.05,s*.14),belly(2.46+k*.05,s*.277),1.5,coal,.75)
        for k in range(26):
            u,v = rng.uniform(-3,4.9),rng.uniform(.28,.785)
            stripe(belly(u,s*v),belly(u+.524,s*v),rng.uniform(1,6),coal,.085)
        stripe(belly(-3.07,s*.27),belly(-1.68,s*.27),1.8,coal,.86)
    for u in (-1.085,.84,3.79):
        hatch(*belly(u,0),.089,.116)
    for v in (.22,.374,.548):
        stripe((-7.466,.077),(-5.86,v),1.1,coal,.64)

    # Fin island. A small broken-stroke fleet number, no external fonts or badges.
    fin = True
    pixels[half:] = (151,162,170)
    pixels[3736:3776] = (120,134,144)
    pixels[3796:3808] = silver
    joint((4.65,.96),(5.43,3.31),6)
    for h in (1.22,1.61,1.75,2.37,2.84,3.04):
        joint((2.33,h),(5.91,h),3)
    for i in range(4):
        joint((2.6+i*.48,1.08),(4.77+i*.19,3.3),2)
    stripe((4.07,1.85),(4.82,1.85),4,silver)
    stencil(4.23,1.47)
    plain = pixels[half:].copy()
    relief[half:] = np.tile(relief[half:,::2], (1,2))
    sides = []
    for sign in (1,-1):
        pixels[half:] = plain
        for k,segments in enumerate(('abcdef','abc','abged')):
            coords = [(0,1),(1,1),(1,.5),(1,0),(0,0),(0,.5),(0,1)]
            def digit(pt):
                u,v = pt
                return 4.43+sign*((k-1)*.227+.157*(u-.5))+.078*v,1.89+.31*v
            for key,p,q in zip('abcdefg',coords[:6]+[coords[5]],coords[1:]+[coords[2]]):
                if key in segments:
                    stripe(digit(p),digit(q),10,coal,.49)
        sides.append(pixels[half:,::2].copy())
    pixels[half:] = np.hstack(sides)

    # Deep seams and slight raised lips, before adding the pigment grain.
    height = np.clip((pixels[:,:,1]-130)/110,-.85,.45)*.55 + relief
    dy, dx = np.gradient(height)
    normal = np.stack((-dx,-dy,np.ones_like(dy)),axis=2)
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    normal = normal*.5+.5

    # Multi-scale paint fading and fine grain; quantize the variation so that
    # the exported PNG still compresses well.
    noise = rng.normal(0,.95,(size,size)).astype(np.float32)
    for scale,amp in [(16,3),(48,3),(160,2)]:
        knots = np.linspace(0,size,scale+1)
        rows = [np.interp(np.arange(size),knots,row) for row in rng.normal(0,amp,(scale+1,scale+1))]
        for i,row in enumerate(np.transpose(rows)):
            noise[:,i] += np.interp(np.arange(size),knots,row)
    pixels += (3*np.round(noise/3))[...,None]
    rough = np.clip(.46+np.round(noise/4)*.036-height*.19,.28,.8)
    return np.clip(pixels,0,255)/255, rough, normal


def enamel(mat):
    rgb,rough,normal = airbrush()
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    for name,data in [('Base Color',rgb),('Roughness',rough[...,None]),('Normal',normal)]:
        h,w = data.shape[:2]
        rgba = np.ones((h,w,4),dtype=np.float32)
        image = bpy.data.images.new('Pacific '+name,w,h,alpha=False)
        if name != 'Base Color':
            image.colorspace_settings.name = 'Non-Color'
        rgba[:,:,:3] = data
        image.pixels.foreach_set(rgba.ravel())
        image.pack()
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = image
        if name == 'Normal':
            tangent = tree.nodes.new('ShaderNodeNormalMap')
            tree.links.new(node.outputs['Color'],tangent.inputs['Color'])
            tree.links.new(tangent.outputs['Normal'],bs.inputs[name])
        else:
            tree.links.new(node.outputs['Color'],bs.inputs[name])

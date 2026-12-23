"""Relief and wear of the cockpit surfaces, from public domain scans of ambientCG.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/surface_maps.py -- <folder>

The folder holds one unpacked "1K-JPG" download for each scan named below. Writes, in
models/interior/light/:
  relief.webp  a column of tiles: normal in red and green, gloss in blue, tone in alpha
  wear.webp    smudges, scratches, chips and blotches
"""
import sys
from pathlib import Path

import bpy
import numpy as np

SCANS = Path(sys.argv[sys.argv.index('--')+1])
HERE = Path(__file__).parent/'light'
SIDE = 512


def scan(name, kind, side):
    image = bpy.data.images.load(str(next((SCANS/name).glob(f'*_{kind}.jpg'))))
    image.colorspace_settings.name = 'Non-Color'
    image.scale(side,side)
    values = np.empty(side*side*4, np.float32)
    image.pixels.foreach_get(values)
    return values.reshape(side,side,4)[:,:,:3]


def level(field, spread=.16, middle=.5):
    """The same picture around one mean and contrast."""
    return np.clip((field-field.mean())/max(field.std(),1e-5)*spread+middle,0,1)


def blur(field, times):
    for _ in range(times):
        for axis in (0,1):
            field = (field+np.roll(field,1,axis)+np.roll(field,-1,axis))/3
    return field


def slopes(height, strength):
    """Normal of a seamless height field. Rows of a Blender image go up."""
    x = (np.roll(height,1,1)-np.roll(height,-1,1))*strength
    y = (np.roll(height,1,0)-np.roll(height,-1,0))*strength
    size = np.sqrt(x*x+y*y+1)
    return x/size*.5+.5, y/size*.5+.5


def tile(name, kind='Color', gloss='Roughness', bump=1.0):
    n = scan(name,'NormalGL',SIDE)-.5
    return [n[:,:,0]*bump+.5, n[:,:,1]*bump+.5, level(scan(name,gloss,SIDE)[:,:,0]), level(scan(name,kind,SIDE).mean(2))]


rng = np.random.default_rng(29)
noise = lambda times, amount: level(blur(rng.standard_normal((SIDE,SIDE)).astype(np.float32),times),1,0)*amount
# 0 Sprayed enamel: shallow waves, dust under the paint.
skin = noise(9,.5)+noise(30,1.0)
dust = np.clip(noise(2,1)-2.6,0,3)
enamel = [*slopes(skin+dust*1.5,.09), level(noise(14,1)+noise(3,.4),.10), level(noise(20,1)+noise(1,.5),.07)]
# 1 Wrinkle finish: a net of rounded grains.
crackle = tile('Leather037',bump=1.5)
crackle[2], crackle[3] = level(scan('Leather037','Roughness',SIDE)[:,:,0],.14), level(scan('Leather037','Displacement',SIDE)[:,:,0],.17)
# 2 Moulded rubber and plastic.
grit = noise(1,1)+noise(4,.6)
rubber = [*slopes(grit,.10), level(scan('Plastic018B','Roughness',SIDE)[:,:,0],.15), level(scan('Plastic018B','Color',SIDE).mean(2),.09)]
# 3 Leather. 4 Woven cloth. 5 Machined metal.
hide = tile('Leather026',bump=1.7)
hide[3] = level(scan('Leather026','Displacement',SIDE)[:,:,0],.13)
cloth = tile('Fabric061',bump=1.2)
metal = tile('Metal009',bump=.8)
column = np.concatenate([np.dstack(t) for t in (enamel,crackle,rubber,hide,cloth,metal)][::-1])

big = 1024
smudge = level(scan('Fingerprints009','Roughness',big)[:,:,0]*.8+scan('SurfaceImperfections015','Color',big)[:,:,0]*.35,.17,.36)
scratch = np.clip(scan('Scratches003','Color',big)[:,:,0]*1.9+scan('Scratches005','Color',big)[:,:,0]*.9,0,1)
chip = np.clip(scan('PaintedMetal002','Color',big)[:,:,0]*1.4-.25,0,1)
blotch = level(scan('SurfaceImperfections001','Color',big)[:,:,0]+scan('Metal048B','Roughness',big)[:,:,0]*.6,.17)
wear = np.dstack([smudge,scratch,chip,blotch])

HERE.mkdir(exist_ok=True)
for title,values in (('relief',column),('wear',wear)):
    h, w = values.shape[:2]
    image = bpy.data.images.new(title,w,h,alpha=True,is_data=True)
    image.alpha_mode = 'CHANNEL_PACKED'
    values = values.astype(np.float32).clip(.004,1)
    values[:,:,3] = np.maximum(values[:,:,3],.02) # The format drops the colour of clear pixels.
    image.pixels.foreach_set(values.ravel())
    image.filepath_raw = str(HERE/f'{title}.webp')
    image.file_format = 'WEBP'
    image.save(quality=95)
    print('#',title,w,h,[round(float(values[:,:,i].mean()),2) for i in range(4)])

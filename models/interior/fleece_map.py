"""Relief of a sheepskin seat cover, drawn from noise: curled locks with fine strands.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/fleece_map.py

Writes models/interior/light/fleece.webp, one tile in the channels of relief.webp: normal in red
and green, gloss in blue, tone in alpha.
"""
from pathlib import Path

import bpy
import numpy as np

SIDE = 512
LOCKS = 19 # Along each edge of the tile.
rng = np.random.default_rng(16)


def blur(field, times):
    for _ in range(times):
        for axis in (0,1):
            field = (field+np.roll(field,1,axis)+np.roll(field,-1,axis))/3
    return field


def even(field, spread, middle):
    return np.clip((field-field.mean())/max(field.std(),1e-6)*spread+middle,0,1)


# Locks: each pixel belongs to the nearest of the scattered middles, which bend it their own way.
grid = np.stack(np.meshgrid(np.arange(LOCKS),np.arange(LOCKS),indexing='ij'),-1).reshape(-1,2)
middles = (grid+.5+rng.uniform(-.46,.46,grid.shape))/LOCKS*SIDE
rows, columns = np.mgrid[0:SIDE,0:SIDE].astype(np.float32)
warp = [blur(rng.standard_normal((SIDE,SIDE)).astype(np.float32),8) for _ in range(2)]
warp = [w/w.std()*4.5 for w in warp]
near = np.full((SIDE,SIDE),1e9,np.float32)
owner = np.zeros((SIDE,SIDE),int)
for i,(a,b) in enumerate(middles):
    x = (rows+warp[0]-a+SIDE/2)%SIDE-SIDE/2
    y = (columns+warp[1]-b+SIDE/2)%SIDE-SIDE/2
    d = np.hypot(x,y)
    closer = d < near
    near[closer], owner[closer] = d[closer], i
size = SIDE/LOCKS
round_ = np.sqrt(np.clip(1-(near/(size*.86))**2,0,1))*rng.uniform(.65,1.15,len(middles))[owner]
# Strands: noise drawn out along a field that turns within each lock.
turn = rng.uniform(0,2*np.pi,len(middles))[owner]+near/size*2.6*rng.choice([-1,1],len(middles))[owner]
dx, dy = np.cos(turn), np.sin(turn)
seed = rng.standard_normal((SIDE,SIDE)).astype(np.float32)
strands = seed.copy()
for way in (-1,1):
    a, b = rows.copy(), columns.copy()
    for _ in range(9):
        i, j = np.rint(a).astype(int)%SIDE, np.rint(b).astype(int)%SIDE
        a, b = a+dx[i,j]*way, b+dy[i,j]*way
        strands += seed[np.rint(a).astype(int)%SIDE,np.rint(b).astype(int)%SIDE]
strands = strands/strands.std()
height = blur(round_,2)*5.5+strands*.32
x = (np.roll(height,1,1)-np.roll(height,-1,1))*.85
y = (np.roll(height,1,0)-np.roll(height,-1,0))*.85
long = np.sqrt(x*x+y*y+1)
tone = even(blur(round_,1)*1.6+strands*.22,.27,.5)
values = np.dstack([x/long*.5+.5,y/long*.5+.5,even(-strands,.1,.5),np.maximum(tone,.02)]).astype(np.float32).clip(.004,1)
image = bpy.data.images.new('fleece',SIDE,SIDE,alpha=True,is_data=True)
image.alpha_mode = 'CHANNEL_PACKED'
image.pixels.foreach_set(values.ravel())
image.filepath_raw = str(Path(__file__).parent/'light'/'fleece.webp')
image.file_format = 'WEBP'
image.save(quality=95)
print('# fleece',[round(float(values[:,:,i].mean()),2) for i in range(4)])

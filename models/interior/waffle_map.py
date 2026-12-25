"""Relief of the waffle cloth on the Typhoon's seat, drawn from its weave: square pits between
thick threads.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/interior/waffle_map.py

Writes models/interior/light/waffle.webp, one tile of eight by eight pits in the channels of
relief.webp: normal in red and green, gloss in blue, tone in alpha.
"""
from pathlib import Path

import bpy
import numpy as np

SIDE = 512
PITS = 8 # Along each edge of the tile.
rng = np.random.default_rng(8)


def blur(field, times):
    for _ in range(times):
        for axis in (0,1):
            field = (field+np.roll(field,1,axis)+np.roll(field,-1,axis))/3
    return field


def spread(times, much):
    field = blur(rng.standard_normal((SIDE,SIDE)).astype(np.float32),times)
    return field/field.std()*much


rows, columns = np.mgrid[0:SIDE,0:SIDE].astype(np.float32)
u = (columns+spread(30,2.2))/SIDE*PITS
v = (rows+spread(30,2.2))/SIDE*PITS
# 1 on the threads between the pits, 0 in the middle of a pit.
across, along = np.abs(np.cos(np.pi*u))**1.5, np.abs(np.cos(np.pi*v))**1.5
wall = np.maximum(across,along)
# Fibres run along the threads.
fibre = .5+.5*np.sin(np.where(across > along,v,u)*2*np.pi*7+spread(2,.6))
cell = rng.uniform(.8,1.15,(PITS,PITS))[(v%PITS).astype(int)%PITS,(u%PITS).astype(int)%PITS]
height = blur(wall*cell,2)*9+blur(fibre*wall,1)*1.1+spread(1,.25)
x = (np.roll(height,1,1)-np.roll(height,-1,1))*.8
y = (np.roll(height,1,0)-np.roll(height,-1,0))*.8
long = np.sqrt(x*x+y*y+1)
tone = np.clip(.24+.38*blur(wall,2)+.05*fibre*wall+spread(14,.05),.02,1)
gloss = np.clip(.5+spread(1,.06),0,1)
values = np.dstack([x/long*.5+.5,y/long*.5+.5,gloss,tone]).astype(np.float32).clip(.004,1)
image = bpy.data.images.new('waffle',SIDE,SIDE,alpha=True,is_data=True)
image.alpha_mode = 'CHANNEL_PACKED'
image.pixels.foreach_set(values.ravel())
image.filepath_raw = str(Path(__file__).parent/'light'/'waffle.webp')
image.file_format = 'WEBP'
image.save(quality=95)
print('# waffle',[round(float(values[:,:,i].mean()),2) for i in range(4)])

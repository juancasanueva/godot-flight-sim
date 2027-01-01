"""Give the skin of the supplied MiG-21bis a surface. Its sheets say what is metal, but call everything a mirror:
their roughness is zero. Lacquered aluminium is dull, paint is duller, and soot and grime are the dullest.

blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P models/fishbed/finish.py

treats models/local/fishbed.glb in place, without the download. import_fishbed.py does the same at its end. Sheets
that have a roughness are left as they are."""
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
import numpy as np

ALUMINIUM, PAINT = .31, .50
CLEAN = .80 # Brightness of a spotless plate; what is darker is dirty.


def pixels(data, folder, suffix):
    path = Path(folder)/f'sheet{suffix}'
    path.write_bytes(data)
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = 'Non-Color'
    out = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(out)
    out = out.reshape(image.size[1], image.size[0], -1)
    bpy.data.images.remove(image)
    return out


def written(values, folder):
    high, wide = values.shape[:2]
    image = bpy.data.images.new('finish', wide, high, alpha=False)
    image.colorspace_settings.name = 'Non-Color'
    image.pixels.foreach_set(np.dstack([values[..., :3], np.ones((high, wide), np.float32)]).astype(np.float32).ravel())
    image.filepath_raw, image.file_format = str(Path(folder)/'finish.png'), 'PNG'
    image.save()
    bpy.data.images.remove(image)
    return (Path(folder)/'finish.png').read_bytes()


def dull(colour, sheet):
    """The sheet of occlusion, roughness and metal, with its roughness drawn from the colour and the metal."""
    bright = colour[..., :3]@np.array([.30, .59, .11], np.float32)
    rows, columns = (np.arange(n)*m//n for n, m in zip(sheet.shape, bright.shape))
    bright = bright[rows][:, columns]
    metal = np.clip(sheet[..., 2]/.74, 0, 1)
    grime = np.clip(CLEAN-bright, 0, .8)
    out = sheet.copy()
    out[..., 1] = np.clip(metal*(ALUMINIUM+.38*grime)+(1-metal)*(PAINT+.16*grime), .25, .9)
    return out


def treat(path):
    data = path.read_bytes()
    size = struct.unpack('<I', data[12:16])[0]
    scene, start = json.loads(data[20:20+size]), 20+size+8
    views = [data[start+v.get('byteOffset', 0):start+v.get('byteOffset', 0)+v['byteLength']] for v in scene['bufferViews']]
    def view_of(texture):
        texture = scene['textures'][texture['index']]
        source = texture['source'] if 'source' in texture else texture['extensions']['EXT_texture_webp']['source']
        return scene['images'][source]['bufferView'], '.'+scene['images'][source]['mimeType'].split('/')[1]
    done = 0
    with TemporaryDirectory() as folder:
        for material in scene['materials']:
            paint = material.get('pbrMetallicRoughness', {})
            if 'metallicRoughnessTexture' not in paint:
                continue
            at, suffix = view_of(paint['metallicRoughnessTexture'])
            sheet = pixels(views[at], folder, suffix)
            if sheet[..., 1].max() > 0:
                continue
            colour, kind = view_of(paint['baseColorTexture'])
            sheet = dull(pixels(views[colour], folder, kind), sheet)
            views[at] = written(sheet, folder)
            done += 1
            print('# finish', material['name'][:8], sheet.shape[:2], f'roughness {sheet[..., 1].mean():.2f}')
    if not done:
        print('# finish: every sheet has its roughness')
        return
    body = bytearray()
    for view, part in zip(scene['bufferViews'], views):
        body += b'\0'*(-len(body) % 4)
        view['byteOffset'], view['byteLength'] = len(body), len(part)
        body += part
    body += b'\0'*(-len(body) % 4)
    scene['buffers'][0]['byteLength'] = len(body)
    text = json.dumps(scene, separators=(',', ':'), ensure_ascii=False).encode()
    text += b' '*(-len(text) % 4)
    staged = path.with_suffix('.staged')
    staged.write_bytes(struct.pack('<4sII', b'glTF', 2, 28+len(text)+len(body))+struct.pack('<I4s', len(text), b'JSON')+text
                       + struct.pack('<I4s', len(body), b'BIN\0')+body)
    staged.replace(path)


if __name__ == '__main__':
    treat(Path(__file__).resolve().parents[1]/'local'/'fishbed.glb')

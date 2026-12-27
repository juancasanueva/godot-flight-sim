"""Runs the steps of one family of vehicles; see red_air.py and red_army.py."""
import importlib
import os
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).parent


def run(family, modules):
    words = sys.argv[sys.argv.index('--')+1:]
    more = dict(w.split('=') for w in words if '=' in w)
    steps = [w for w in words if '=' not in w]
    side = int(more.get('side', 4096))
    work = Path(os.environ['WORK'])
    draft = 'only' in more or 'side' in more
    out = work if draft else HERE
    import red_mesh
    import red_surface as surface
    from red_model import Model
    tile = min(side, 2048)
    start = time.time()
    if 'mesh' in steps or 'bake' in steps:
        bpy.ops.wm.read_homefile(use_empty=True)
        v = Model(list(surface.FINISHES))
        only = more['only'].split(',') if 'only' in more else None
        for module in modules:
            if not (HERE/f'{module}.py').exists():
                continue
            for name, build in importlib.import_module(module).VEHICLES:
                if not only or name in only:
                    build(v)
                    build(v, True)
        # The cutting of bodies is not the same twice, so what is measured is always what is written.
        red_mesh.assemble(v, family, out, work, side)
        print(f'# mesh after {time.time()-start:.0f} s')
        if 'bake' in steps:
            surface.bake(family, work, side, tile)
            print(f'# bake after {time.time()-start:.0f} s')
    if 'look' in steps:
        surface.look(family, out, work, Path(os.environ['SCANS']), side, tile)
        print(f'# look after {time.time()-start:.0f} s')

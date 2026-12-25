"""Tow tractor, scissor lift and the parts of the boarding equipment for Hangar 07.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/hangar/vehicles.py -- tractor|lift|boarding step ...
Steps: mesh    models/hangar/vehicles/<name>.glb, and <work>/<name>.npz with what the surfaces need
       bake    places, normals, corners and edges of the texture sheet, into <work>
       look    paints the sheet: <name>.webp (colour), _normal.webp, _orm.webp, and the glass
SCANS names the directory with the scans of ambientCG that vehicles_surface.py lists, WORK one for
what comes between. The parent process imports the files into the game with its own settings.
"""
import importlib
import os
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import vehicles_surface as surface # noqa: E402
from vehicles_shapes import Vehicle # noqa: E402

name, *steps = sys.argv[sys.argv.index('--')+1:]
OUT = HERE/'vehicles'
WORK = Path(os.environ['WORK'])

if 'mesh' in steps or 'bake' in steps:
    bpy.ops.wm.read_homefile(use_empty=True)
    model = importlib.import_module('vehicles_'+name)
    vehicle = Vehicle(list(surface.FINISHES))
    model.build(vehicle)
    surface.assemble(vehicle, model.INSTANCES, name, OUT, WORK, export='mesh' in steps)
    if 'bake' in steps:
        surface.bake(name, WORK)
if 'look' in steps:
    surface.look(name, OUT, WORK, Path(os.environ['SCANS']))

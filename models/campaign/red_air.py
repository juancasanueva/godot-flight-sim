"""Air defence vehicles of the invader for the campaign: launchers, radars, guns and their burnt wrecks.

blender -b --factory-startup --offline-mode --python-exit-code 1 -P models/campaign/red_air.py -- step ... [only=Name,Name] [side=4096]
Steps: mesh    models/campaign/red_air.glb, and <WORK>/red_air.json with what the surfaces need
       bake    measures places, corners and edges of the sheet into <WORK>
       look    paints red_air.webp, _normal.webp and _orm.webp
WORK names a directory for what comes between, SCANS one with the scans of ambientCG that
models/hangar/vehicles_surface.py lists. only= and side= are for drafts, which go to <WORK> as a whole.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import red_family # noqa: E402

red_family.run('red_air', ('red_air_launchers', 'red_air_radars', 'red_air_guns'))
